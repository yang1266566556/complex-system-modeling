"""Recompute the results of the two traffic lab studies from their existing repo CSVs."""
import argparse, csv, json, statistics
from pathlib import Path
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--course-dir',type=Path,default=Path(__file__).resolve().parents[3]/'课设')
    a=p.parse_args()
    rows=read(a.course_dir/'05_报告修订_20261102'/'replicate_runs.csv')
    assert all(float(r['time_s'])==2000 and int(r['sample_count'])==int(r['completed']) for r in rows)
    t={}
    for scheme in ('30/20','5/90'):
        group=[r for r in rows if r['scheme']==scheme]
        assert sorted(int(r['seed']) for r in group)==[1,2,3,4,5]
        t[scheme]={'mean_s':statistics.mean(float(r['mean_s']) for r in group),
                   'completed':statistics.mean(int(r['completed']) for r in group)}
    t['drop_percent']={k:100*(1-t['5/90'][k]/t['30/20'][k]) for k in ('mean_s','completed')}
    d=a.course_dir/'07_第三层次结果_20261103'
    rows=read(d/'trips_combined.csv')
    m={}
    for scenario in ('基准','候选复跑'):
        durations=[float(r['time_s']) for r in rows if r['scheme']==scenario and r['kind'] in ('0','1')]
        assert durations
        m[scenario]={'n':len(durations),'mean_s':statistics.mean(durations)}
    m['drop_percent']=100*(1-m['候选复跑']['mean_s']/m['基准']['mean_s'])
    print(json.dumps({'t_junction':t,'flyover':m},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
