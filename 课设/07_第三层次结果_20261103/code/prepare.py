from pathlib import Path
import csv,json,shutil,hashlib,statistics
from lxml import etree as E
ROOT=Path(r'D:\yangz\大三上\虚实系统仿真与可视化')
DATA=ROOT/'第三层次结果资料_20261103'
DATA.mkdir(exist_ok=True)
for d in ['raw','figures','screenshots','code']:(DATA/d).mkdir(exist_ok=True)
src=Path(r'D:\Anylogic\flyover\flyover\results')
schemes={'基准':'baseline_seed1_1793700847892','候选复跑':'baseline_seed1_1793702457932'}
op=sorted(src.glob('optimization_i*_metadata.txt'),key=lambda f:f.name)
prefixes=list(schemes.values())+[x.name.removesuffix('_metadata.txt') for x in op]
manifest=[]
for pre in prefixes:
 for ext in ['metadata.txt','summary.csv','trips.csv','queues.csv']:
  f=src/(pre+'_'+ext);shutil.copy2(f,DATA/'raw'/f.name)
  manifest.append({'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
shots={'baseline_stats':'56d18467-9c4c-4ae9-b8d6-218cc792ca0b','baseline_curves':'05165aaa-bb19-40b9-aba8-f9e06d45b231','optimization':'b2cca2a0-82f3-46bc-8149-099abe2fcbb2','candidate_stats':'9f5a07a7-9a51-4086-94ad-892f899d6fad','candidate_curves':'459e7a8a-d449-4683-a40a-9bdbbcda092a','overview':'95155047-493c-446a-9fb3-0b68ff8bcf67','three_d':'7c104e4c-e284-49ec-a708-afb33773eda3'}
for name,id in shots.items():shutil.copy2(Path(r'C:\Users\yang\AppData\Local\Temp')/('codex-clipboard-'+id+'.png'),DATA/'screenshots'/(name+'.png'))
shutil.copy2(Path(r'D:\Anylogic\flyover\flyover\flyover.alp'),DATA/'raw'/'flyover_at_analysis.alp')
report=ROOT/'T型交叉口交通仿真实验报告_刘阳_多种子修订.docx'
backup=DATA/'结果整合前原稿.docx'
if not backup.exists():shutil.copy2(report,backup)
def read(pre,kind):return list(csv.DictReader((DATA/'raw'/(pre+'_'+kind+'.csv')).open(encoding='utf-8-sig')))
def write(name,rows):
 with (DATA/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
alltrips=[];allsumm=[];allqueues=[];stats={}
for label,pre in schemes.items():
 summary=read(pre,'summary');trips=read(pre,'trips');queues=read(pre,'queues')
 met={(r['metric'],r['group']):r for r in summary}
 def val(m,g='all'):return float(met[m,g]['value'])
 ts=[float(r['time_s']) for r in trips]
 assert all(600<=float(r['entered_s'])<float(r['exited_s'])<4200 for r in trips)
 assert all(abs(float(r['exited_s'])-float(r['entered_s'])-float(r['time_s']))<1e-8 for r in trips)
 assert len(queues)==8640
 for kind in ['0','1']:
  xs=[float(r['time_s']) for r in trips if r['kind']==kind]
  assert len(xs)==int(met['TimeInSystem',kind]['n'])
  assert abs(statistics.mean(xs)-val('TimeInSystem',kind))<1e-8
 objective=statistics.mean(ts)+300*val('Unfinished')/(len(ts)+val('Unfinished'))+10000*val('RouteFailures')
 assert abs(objective-val('Objective'))<1e-8
 stats[label]={'n':len(ts),'mean':statistics.mean(ts),'median':statistics.median(ts),'p90':statistics.quantiles(ts,n=10,method='inclusive')[8],'objective':objective,'entered':sum(float(r['value']) for r in summary if r['metric']=='Entered'),'departed':sum(float(r['value']) for r in summary if r['metric']=='Departed'),'unfinished':val('Unfinished'),'car_mean':val('TimeInSystem','0'),'bus_mean':val('TimeInSystem','1'),'car_n':int(met['TimeInSystem','0']['n']),'bus_n':int(met['TimeInSystem','1']['n']),'ped_wait':val('PedWait'),'bike_wait':val('BikeWait'),'ped_n':int(met['PedWait','all']['n']),'bike_n':int(met['BikeWait','all']['n'])}
 for rows,target in [(trips,alltrips),(summary,allsumm),(queues,allqueues)]:
  for r in rows:target.append({'scheme':label,**r})
write('trips_combined.csv',alltrips);write('summary_combined.csv',allsumm);write('queues_combined.csv',allqueues)
search=[]
for f in op:
 pre=f.name.removesuffix('_metadata.txt');meta=dict(l.split('=',1) for l in f.read_text().splitlines() if '=' in l)
 sm=read(pre,'summary');obj=next(float(r['value']) for r in sm if r['metric']=='Objective')
 green=[float(s) for s in meta['greens'].split(',')]
 search.append({'iteration':int(meta['scenario'].split('i')[-1]),'A_NS':green[0],'A_EW':green[1],'C_NS':green[2],'C_EW':green[3],'objective_4200':obj})
write('search.csv',search)
delta={k:100*(stats['候选复跑'][k]/v-1) for k,v in stats['基准'].items() if v!=0}
(DATA/'analysis.json').write_text(json.dumps({'runs':stats,'relative_change_percent':delta,'search':search},ensure_ascii=False,indent=2),encoding='utf-8')
(DATA/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'runs':stats,'changes':delta},ensure_ascii=False,indent=2))
