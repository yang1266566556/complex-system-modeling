from pathlib import Path
import json,math,csv
from network_spec import *
import argparse
parser=argparse.ArgumentParser(description="Audit the historical flyover geometry")
parser.add_argument("output",type=Path,help="new output directory")
out=parser.parse_args().output
out.mkdir(parents=True,exist_ok=False)
adj={r['name']:[] for r in ROADS}
for a in ROADS:
 for b in ROADS:
  if a['end'] is None or a['end']!=b['start']:continue
  node=a['end']
  if node in JUNCTION_ARMS and any(a['name']==v[0] and b['name']==v[1] for v in JUNCTION_ARMS[node].values()):continue
  adj[a['name']].append(b['name'])
def path(start,end):
 q=[(start,[start])];seen={start}
 while q:
  p,route=q.pop(0)
  if p==end:return route
  for n in adj[p]:
   if n not in seen:seen.add(n);q.append((n,route+[n]))
 return None
tests=[]
for a,b,ramp in [('W','N','R3_W_to_N'),('S','W','R2_S_to_W'),('E','S','R1_E_to_S'),('W','S','ground_W_to_S'),('S','E','ground_S_to_E'),('E','N','ground_E_to_N'),('N','W','ground_N_to_W'),('W','E',None),('E','W',None),('N','S',None),('S','N',None)]:
 p=path(a+'_in',b+'_out');tests.append(dict(origin=a,destination=b,path=p,passed=bool(p) and (ramp is None or ramp in p)))
height_mismatch=[]
for a in ROADS:
 for b in ROADS:
  if b['name'] in adj[a['name']] and abs(a['points'][-1][2]-b['points'][0][2])>0.01:height_mismatch.append([a['name'],b['name']])
crossings=[]
def cross(a,b,c,d):
 vx,vy=b[0]-a[0],b[1]-a[1];wx,wy=d[0]-c[0],d[1]-c[1]
 den=vx*wy-vy*wx
 if abs(den)<1e-8:return None
 t=((c[0]-a[0])*wy-(c[1]-a[1])*wx)/den
 u=((c[0]-a[0])*vy-(c[1]-a[1])*vx)/den
 if 0<t<1 and 0<u<1:return a[0]+t*vx,a[1]+t*vy,a[2]+t*(b[2]-a[2]),c[2]+u*(d[2]-c[2])
for i,a in enumerate(ROADS):
 for b in ROADS[i+1:]:
  if {a['start'],a['end']}.intersection({b['start'],b['end']})-{None}:continue
  for p,q in zip(a['points'],a['points'][1:]):
   for r,s in zip(b['points'],b['points'][1:]):
    hit=cross(p,q,r,s)
    if hit:crossings.append(dict(roads=[a['name'],b['name']],xy=hit[:2],axis_height_difference=abs(hit[2]-hit[3]),note='Raw control polyline screening; native smoothed pavement geometry requires visual review.'))
report=dict(scale_m_per_pixel=METRES_PER_PIXEL,scale_m_per_drawing_unit=METRES_PER_DRAWING_UNIT,road_count=len(ROADS),junction_count=len(NODES),motor_path_tests=tests,height_mismatches=height_mismatch,raw_projected_crossings=crossings,direct_N_to_E=path('N_in','E_out'))
(out/'geometry-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
with (out/'road-connections.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['road','from_node','to_node','lanes','width_m','speed_kmh','start_z_m','end_z_m','length_polyline_m','allowed_next_roads','source'])
 for r in ROADS:w.writerow([r['name'],r['start'],r['end'],r['lanes'],3.5,r['speed'],r['points'][0][2],r['points'][-1][2],round(road_length(r),2),' | '.join(adj[r['name']]),'user topology + teaching geometry assumptions'])
print('Path tests',sum(t['passed'] for t in tests),'/',len(tests),'height mismatch',len(height_mismatch),'N-E route',report['direct_N_to_E'])
print('Low-height raw crossings',*[c for c in crossings if c['axis_height_difference']<4.5],sep='\n')
