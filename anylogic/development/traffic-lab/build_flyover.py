"""Build the ALP using installed, version-matched AnyLogic example schemas.
No external dependency is needed to open or run the resulting ALP.
"""
from pathlib import Path
from copy import deepcopy
from lxml import etree as E
import json, math, shutil, csv, os
from urllib.parse import unquote
from network_spec import *

import argparse
cli=argparse.ArgumentParser(description="Rebuild flyover into a new scratch directory")
cli.add_argument("--skeleton",required=True,type=Path,help="original native flyover skeleton ALP")
cli.add_argument("--reference",required=True,type=Path,help="native T-junction reference ALP")
cli.add_argument("--examples",required=True,type=Path,help="local AnyLogic 8.9.9 examples plugin directory")
cli.add_argument("--output",required=True,type=Path,help="new, nonexistent output directory")
args=cli.parse_args()
PROJECT=args.output.resolve()
EXAMPLES=args.examples.resolve(strict=True)
SKELETON=args.skeleton.resolve(strict=True)
REFERENCE=args.reference.resolve(strict=True)
assert not PROJECT.exists(), "Refusing to overwrite the output directory"
PROJECT.mkdir(parents=True,exist_ok=False)
logic_source=Path(__file__).with_name("MainLogic.java")
image=SKELETON.with_name("image.png")
if image.is_file():
 shutil.copy2(image, PROJECT/"image.png")
parser=E.XMLParser(remove_blank_text=True,strip_cdata=False)
def load(p):return E.parse(str(p),parser)
tree=load(SKELETON)
model=tree.find('Model');main=model.find('ActiveObjectClasses/ActiveObjectClass')
ref=load(REFERENCE)
refmain=ref.find('Model/ActiveObjectClasses/ActiveObjectClass')
pedref=load(EXAMPLES/'basicmodels/Pedestrian Crossing/Pedestrian Crossing.alp')
waitref=load(EXAMPLES/'basicmodels/Agent Moves Between Spaces/Agent Moves Between Spaces.alp')
coderef=load(EXAMPLES/'basicmodels/Create Road Network by Code/Create Road Network by Code.alp')
highref=load(EXAMPLES/'models/Highway Junction/Highway Junction.alp')
bikeref=load(EXAMPLES/'basicmodels/Bus Routing/Bus Routing.alp')
next_id=1793700000000
def uid():
 global next_id
 next_id+=1;return str(next_id)
def setv(el,path,value,cdata=False):
 parts=path.split('/');n=el
 for part in parts:
  c=n.find(part)
  if c is None:c=E.SubElement(n,part)
  n=c
 n.text=E.CDATA(str(value)) if cdata else str(value)
 return n
def clone(el):
 c=deepcopy(el)
 ids={i.text:uid() for i in c.iter('Id')}
 for i in c.iter('Id'):i.text=ids[i.text]
 for i in c.iter():
  for a,v in list(i.attrib.items()):
   if v in ids:i.set(a,ids[v])
  if i.tag not in ['Id'] and i.text in ids:i.text=ids[i.text]
 for p in c.iter('PackageName'):
  if p.text in ['t_junction','pedestrian_crossing','agent_moves_between_spaces']:p.text='flyover'
 return c
def base(tag,name,x=0,y=0):
 e=E.Element(tag)
 for k,v in [('Id',uid()),('Name',name),('X',x),('Y',y),('Label/X',10),('Label/Y',0),('PublicFlag','true'),('PresentationFlag','true'),('ShowLabel','true')]:setv(e,k,v)
 return e
def parameter(name,value,typ='double'):
 e=clone(refmain.find('Variables/Variable'));setv(e,'Name',name,True)
 setv(e,'X',1520);setv(e,'Y',80+len(variables)*30)
 setv(e,'Properties/Type',typ,True);setv(e,'Properties/DefaultValue/Code',value,True)
 variables.append(e)
 return e
def findblock(t,name=None,cls=None):
 for e in t.findall('.//EmbeddedObject'):
  if (name and e.findtext('Name')==name) or (cls and e.findtext('ActiveObjectClass/ClassName')==cls):return e
 raise ValueError((name,cls))
def bp(e,key,code=None,unit=None):
 ps=e.find('Parameters');p=next((p for p in ps.findall('Parameter') if p.findtext('Name')==key),None)
 if p is None:p=E.SubElement(ps,'Parameter');setv(p,'Name',key,True)
 for v in list(p):
  if v.tag!='Name':p.remove(v)
 if code is not None:
  v=E.SubElement(p,'Value',Class='CodeUnitValue' if unit else 'CodeValue');setv(v,'Code',code,True)
  if unit:
   un=E.SubElement(v,'Unit',Class=unit[0]);un.text=E.CDATA(unit[1])
def block(template,name,x,y,generic='Car'):
 e=clone(template);setv(e,'Name',name,True);setv(e,'X',x);setv(e,'Y',y)
 pi=e.find('PresentationId')
 if pi is not None:e.remove(pi)
 g=e.find('GenericParameterSubstitute')
 if g is not None:
  v=g.find('GenericParameterSubstituteValue')
  if v is None:v=E.SubElement(g,'GenericParameterSubstituteValue',Class='CodeValue')
  setv(v,'Code',generic,True)
 for p in e.findall('Parameters/Parameter'):
  for v in list(p):
   if v.tag!='Name':p.remove(v)
 blocks.append(e);blockmap[name]=e
 return e
def entity(e,field,agent):
 template=findblock(ref,name='carSourceN').find("Parameters/Parameter[Name='newCar']/Value")
 v=clone(template);setv(v,'EntityEmbeddedObject/ActiveObjectClass/PackageName','flyover',True)
 setv(v,'EntityEmbeddedObject/ActiveObjectClass/ClassName',agent,True)
 ent=v.find('EntityEmbeddedObject')
 for tag in ['GenericParameterSubstitute','Parameters']:
  old=ent.find(tag)
  if old is not None:ent.remove(old)
 ps=e.find('Parameters');p=next((p for p in ps if p.findtext('Name')==field),None)
 if p is None:p=E.SubElement(ps,'Parameter');setv(p,'Name',field,True)
 for old in list(p):
  if old.tag!='Name':p.remove(old)
 p.append(v)
def wire(a,b,out='out',inp='in'):
 e=clone(refmain.find('Connectors/Connector'));setv(e,'Name','link_'+uid(),True)
 for side,n,port in [('Source',a,out),('Target',b,inp)]:
  setv(e,side+'EmbeddedObjectReference/PackageName','flyover',True)
  setv(e,side+'EmbeddedObjectReference/ClassName','Main',True)
  setv(e,side+'EmbeddedObjectReference/ItemName',n,True)
  typ=blockmap[n].find('ActiveObjectClass')
  setv(e,side+'ConnectableItemReference/PackageName',typ.findtext('PackageName'),True)
  setv(e,side+'ConnectableItemReference/ClassName',typ.findtext('ClassName'),True)
  setv(e,side+'ConnectableItemReference/ItemName',port,True)
 ax=float(blockmap[a].findtext('X'));ay=float(blockmap[a].findtext('Y'))
 bx=float(blockmap[b].findtext('X'));by=float(blockmap[b].findtext('Y'))
 setv(e,'X',ax+20);setv(e,'Y',ay)
 pts=e.find('Points');pts.clear()
 for xx,yy in [(0,0),(bx-ax-40,by-ay)]:
  p=E.SubElement(pts,'Point');setv(p,'X',xx);setv(p,'Y',yy)
 connectors.append(e)

# Preserve original Main, its ids, image resource, and model identity.
scale=main.find('ScaleRuler');setv(scale,'ModelLength',100*METRES_PER_DRAWING_UNIT)
setv(scale,'Scale',1/METRES_PER_DRAWING_UNIT)
img=main.find('.//Image');setv(img,'Width',1400);setv(img,'Height',951*IMAGE_SCALE);setv(img,'Z',-2)
setv(img,'Lock','true');setv(img,'DrawMode','SHAPE_DRAW_2D')
pres=main.find('Presentation');level=pres.find('Level');lp=level.find('Presentation')
variables=E.Element('Variables');blocks=E.Element('EmbeddedObjects');connectors=E.Element('Connectors');blockmap={}
for name,val,typ in [
 ('warmup',600,'double'),('finishTime',4200,'double'),('demandScale',1,'double'),
 ('flowWE',900,'double'),('flowNS',700,'double'),('flowYongxin',250,'double'),('flowMinor',60,'double'),
 ('busInterval',600,'double'),('pedRate',120,'double'),('bikeRate',60,'double'),
 ('greenA_NS',50,'double'),('greenA_EW',30,'double'),('greenC_NS',25,'double'),('greenC_EW',35,'double'),
 ('pedestrianRelease',30,'double'),('yellowTime',3,'double'),('allRedTime',2,'double'),
 ('throughWE',0.7,'double'),('loopWE',0.15,'double'),('throughS',0.7,'double'),('loopS',0.15,'double'),('throughN',0.85,'double'),('throughY',0.65,'double'),
 ('runSeed',1,'int'),('runLabel','"baseline"','String'),
 ('validationMode',0,'int'),('testRoute',0,'int'),('csvOutput','true','boolean')]:parameter(name,val,typ)
main.append(variables);main.append(connectors)

# Shared vehicle class and real subtypes, with version-compatible vehicle animation.
agents=model.find('ActiveObjectClasses')
car=clone(next(a for a in ref.findall('Model/ActiveObjectClasses/ActiveObjectClass') if a.findtext('Name')=='Car'))
for tag in ['ExtendsReference','Parameters']:
 e=car.find(tag)
 if e is not None:car.remove(e)
setv(car,'AdditionalClassCode','''
public int vehicleKind=0, inlet=-1, outlet=-1, crossingIndex=-1;
public double enteredAt=0, stopEnteredAt=0, dwellSeconds=0, freeFlowSeconds=0, waitingSince=-1;
public double lastDistance=0, lastRoadDistance=0, crossingWaitSeconds=0, referenceSpeedKph=50;
public Road lastRecordedRoad;
public Road destinationRoad;
public boolean failed=false;
''',True)
agents.append(car)
for name,template in [('Bus','Bus'),('Bicycle','Car')]:
 a=clone(next(a for a in ref.findall('Model/ActiveObjectClasses/ActiveObjectClass') if a.findtext('Name')==template))
 setv(a,'Name',name,True);setv(a,'ExtendsReference/PackageName','flyover',True);setv(a,'ExtendsReference/ClassName','Car',True)
 p=a.find('Parameters')
 if p is not None:a.remove(p)
 if name=='Bicycle':
  setv(a,'StartupCode','car.setVisible(false);',True)
  # Behaviour differs through independent roads, lower speeds/acceleration and crossing control.
  level_b=a.find('Presentation/Level')
  for child in list(level_b.find('Presentation')):level_b.find('Presentation').remove(child)
  fig=clone(next(x for x in bikeref.findall('.//Figure3D') if x.findtext('ResourceReference/ClassName')=='3d/bicycle.dae'))
  for e in fig.findall('X')+fig.findall('Y'):e.text='0'
  setv(fig,'Rotation',0);setv(fig,'ResourceReference/PackageName','flyover',True)
  level_b.find('Presentation').append(fig)
 agents.append(a)
ped=clone(next(a for a in pedref.findall('Model/ActiveObjectClasses/ActiveObjectClass') if a.findtext('Name')=='Pedestrian'))
setv(ped,'AdditionalClassCode','public int crossingIndex=-1; public double waitingSince=0;',True)
# Keep the built-in pedestrian animation, remove example-specific callbacks/populations.
for tag in ['StartupCode','OnDestroyCode','Functions','EmbeddedObjects','Connectors']:
 e=ped.find(tag)
 if e is not None:ped.remove(e)
agents.append(ped)

sourceTemplate=findblock(ref,name='carSourceN');moveTemplate=findblock(ref,name='carMoveToN')
disposeTemplate=findblock(ref,name='carDispose');delayTemplate=findblock(ref,name='Stop')
move=block(moveTemplate,'driveToExit',1830,200)
bp(move,'road','car.destinationRoad');bp(move,'destination','self.END_OF_FORWARD_LANE')
bp(move,'onWayNotFound','car.failed=true; routeFailures++;')
dispose=block(disposeTemplate,'vehicleExit',2070,200);bp(dispose,'onEnter','finishVehicle(car);')
failed=block(disposeTemplate,'failedExit',2070,270);bp(failed,'onEnter','discardFailed(car);')
wire('driveToExit','vehicleExit');wire('driveToExit','failedExit','outWayNotFound')
for i,inlet in enumerate(INLETS):
 s=block(sourceTemplate,'source_'+inlet,1560,160+i*65)
 bp(s,'road',f'roads.get("{inlet}_in")');bp(s,'laneDirection','self.FORWARD_LANE')
 bp(s,'rate',f'validationMode==0 ? inletRate({i})*demandScale : 0',('RateUnits','PER_HOUR'))
 bp(s,'length','4.5',('LengthUnits','METER'));bp(s,'initialSpeed','20',('SpeedUnits','KPH'))
 bp(s,'preferredSpeed','50',('SpeedUnits','KPH'));bp(s,'onExit',f'enterVehicle(car,{i},0);')
 entity(s,'newCar','Car');wire('source_'+inlet,'driveToExit')

# Bus service is a real Bus subtype with actual bus-stop occupancy and dwell.
for direction,src,road,idx in [('south','N','A_north_in',2),('north','S','A_north_out',3)]:
 y=900+(0 if direction=='south' else 100)
 s=block(sourceTemplate,'bus_'+direction,1560,y)
 bp(s,'road',f'roads.get("{src}_in")');bp(s,'laneDirection','self.FORWARD_LANE')
 bp(s,'arrivalType','self.INTERARRIVAL_TIME');bp(s,'interarrivalTime','busInterval',('TimeUnits','SECOND'))
 bp(s,'limitArrivals','validationMode!=0');bp(s,'maxArrivals','0')
 bp(s,'length','12',('LengthUnits','METER'));bp(s,'initialSpeed','15',('SpeedUnits','KPH'))
 bp(s,'preferredSpeed','40',('SpeedUnits','KPH'));bp(s,'maxAcceleration','1.2',('AccelerationUnits','MPS_SQ'))
 bp(s,'onExit',f'enterVehicle(car,{idx},1);');entity(s,'newCar','Bus')
 b=block(moveTemplate,'toStop_'+direction,1730,y)
 bp(b,'movesTo','self.BUS_STOP');bp(b,'busStop',f'busStops.get("{direction}")')
 bp(b,'onWayNotFound','car.failed=true; routeFailures++;')
 d=block(delayTemplate,'dwell_'+direction,1900,y)
 bp(d,'delayTime','triangular(15,45,25)',('TimeUnits','SECOND'));bp(d,'capacity','1')
 bp(d,'onEnter','agent.stopEnteredAt=time();');bp(d,'onExit','agent.dwellSeconds+=time()-agent.stopEnteredAt;')
 wire('bus_'+direction,'toStop_'+direction);wire('toStop_'+direction,'dwell_'+direction)
 wire('toStop_'+direction,'failedExit','outWayNotFound');wire('dwell_'+direction,'driveToExit')

# Native pedestrian markup and flowcharts for protected crossing corridors.
lineTemplate=pedref.find('.//TargetLine')
def line(name,xy,direction):
 e=clone(lineTemplate);setv(e,'Name',name,True);setv(e,'X',xy[0]*IMAGE_SCALE);setv(e,'Y',xy[1]*IMAGE_SCALE)
 pts=e.find('Points');pts.clear()
 dx,dy=direction
 for px,py in [(-dy*1.2,dx*1.2),(dy*1.2,-dx*1.2)]:
  p=E.SubElement(pts,'Point');setv(p,'X',px*IMAGE_SCALE);setv(p,'Y',py*IMAGE_SCALE)
 lp.append(e)
for ci,(name,node,start,end) in enumerate(CROSSINGS):
 dx=end[0]-start[0];dy=end[1]-start[1];dist=math.hypot(dx,dy);dx/=dist;dy/=dist
 # Offset pedestrian and bicycle corridors laterally by two metres.
 start=(start[0]-dy*2,start[1]+dx*2);end=(end[0]-dy*2,end[1]+dx*2)
 initial=(start[0]-dx*12,start[1]-dy*12)
 line('pedStart_'+name,initial,(dx,dy));line('pedWaitLine_'+name,start,(dx,dy));line('pedEnd_'+name,end,(dx,dy))
 y=1150+ci*90
 s=block(findblock(pedref,name='pedSource'),'pedSource_'+name,1510,y,'Pedestrian')
 bp(s,'locationLine','pedStart_'+name);bp(s,'rate','validationMode==0 ? pedRate*demandScale : 0',('RateUnits','PER_HOUR'))
 bp(s,'comfortableSpeed','triangular(0.9,1.7,1.3)',('SpeedUnits','MPS'))
 bp(s,'onExit',f'ped.crossingIndex={ci}; recordSlowEntry({ci},0);');entity(s,'newPed','Pedestrian')
 approach=block(findblock(pedref,name='pedGoTo'),'pedApproach_'+name,1680,y,'Pedestrian')
 bp(approach,'locationLine','pedWaitLine_'+name);bp(approach,'onExit','ped.waitingSince=time();')
 w=block(findblock(waitref,cls='PedWait'),'pedWait_'+name,1850,y,'Pedestrian')
 bp(w,'locationType','self.LOCATION_LINE');bp(w,'locationLine','pedWaitLine_'+name)
 bp(w,'delayType','self.DELAY_MANUAL');bp(w,'onExit','beginPedCrossing(ped);')
 c=block(findblock(pedref,name='pedGoTo'),'pedCross_'+name,2020,y,'Pedestrian')
 bp(c,'locationLine','pedEnd_'+name);bp(c,'onExit','endPedCrossing(ped);')
 e=block(findblock(pedref,name='pedSink'),'pedExit_'+name,2190,y,'Pedestrian')
 wire('pedSource_'+name,'pedApproach_'+name);wire('pedApproach_'+name,'pedWait_'+name)
 wire('pedWait_'+name,'pedCross_'+name);wire('pedCross_'+name,'pedExit_'+name)

# Bicycle flow uses road-library vehicles on separate paths with manual hold at the crossing.
# The first step ends at a native stop line; the second is permitted only in the protected stage.
holdTemplate=None
for p in EXAMPLES.rglob('*.alp'):
 if '<ClassName><![CDATA[Hold]]>' not in p.read_text(encoding='utf-8-sig'):continue
 holdTemplate=findblock(load(p),cls='Hold');break
if holdTemplate is None:raise RuntimeError('No native Hold template')
for ci,(name,node,start,end) in enumerate(CROSSINGS):
 y=2130+ci*85
 s=block(sourceTemplate,'bikeSource_'+name,1510,y)
 bp(s,'road',f'bikeRoads[{ci}]');bp(s,'laneDirection','self.FORWARD_LANE')
 bp(s,'rate','validationMode==0 ? bikeRate*demandScale : 0',('RateUnits','PER_HOUR'))
 bp(s,'length','1.8',('LengthUnits','METER'));bp(s,'initialSpeed','2',('SpeedUnits','MPS'))
 bp(s,'preferredSpeed','triangular(3,5.5,4.2)',('SpeedUnits','MPS'))
 bp(s,'maxAcceleration','0.8',('AccelerationUnits','MPS_SQ'))
 bp(s,'onExit',f'car.vehicleKind=2; car.crossingIndex={ci}; car.destinationRoad=bikeRoads[{ci}]; car.enteredAt=time(); activeBikes.add(car); recordSlowEntry({ci},1);')
 entity(s,'newCar','Bicycle')
 ap=block(moveTemplate,'bikeApproach_'+name,1680,y)
 bp(ap,'movesTo','self.STOP_LINE');bp(ap,'stopLine',f'bikeStopLines[{ci}]')
 bp(ap,'stopLineBehavior','self.STOP_BEFORE_STOP_LINE');bp(ap,'onExit','car.waitingSince=time();')
 hold=block(holdTemplate,'bikeHold_'+name,1850,y)
 bp(hold,'initiallyBlocked','true');bp(hold,'mode','self.MANUAL')
 cr=block(moveTemplate,'bikeCross_'+name,2020,y)
 bp(cr,'onEnter','beginBikeCrossing(car);')
 bp(cr,'road',f'bikeRoads[{ci}]');bp(cr,'destination','self.END_OF_FORWARD_LANE')
 dis=block(disposeTemplate,'bikeExit_'+name,2190,y);bp(dis,'onEnter','endBikeCrossing(car);')
 wire('bikeSource_'+name,'bikeApproach_'+name);wire('bikeApproach_'+name,'bikeHold_'+name)
 wire('bikeHold_'+name,'bikeCross_'+name);wire('bikeCross_'+name,'bikeExit_'+name)
 for n in ['bikeApproach_'+name,'bikeCross_'+name]:
  bp(blockmap[n],'onWayNotFound','car.failed=true; routeFailures++;')
  wire(n,'failedExit','outWayNotFound')

# Runtime-created networks receive the library's native default descriptor. Collect per-road
# metrics from the actual car state so an explicit descriptor cannot initialize before its network.
main.append(blocks)

# Native data collection and histogram retained from the reference model.
analysis=clone(refmain.find('AnalysisData'))
main.append(analysis)
hist=clone(refmain.find('.//Histogram'));setv(hist,'Name','tripTimeHistogram',True)
setv(hist,'X',1480);setv(hist,'Y',3300);lp.append(hist)
plotref=load(EXAMPLES/'basicmodels/Bass Diffusion - Phase 2/Bass Diffusion - Phase 2.alp').find('.//TimePlot')
for pname,py,series in [('queueHistory',2300,[('A_N','queueValue("A_N")'),('A_E','queueValue("A_E")'),('B_E','queueValue("B_E")'),('C_E','queueValue("C_E")')]),('crossingHistory',2650,[('行人等待/s（有样本后有效）','pedWaitMetric.n>0?pedWaitMetric.mean():0'),('骑行等待/s（有样本后有效）','bikeWaitMetric.n>0?bikeWaitMetric.mean():0')])]:
 plot=clone(plotref);setv(plot,'Name',pname,True);setv(plot,'X',20);setv(plot,'Y',py)
 for key,value in [('Width',1300),('Height',300),('ChartArea/Width',1200),('ChartArea/Height',220),('TimeWindowUnits','SECOND'),('TimeWindowExpression',4200),('SamplesToKeep',1000),('OccurrenceTime/Unit','SECOND'),('RecurrenceCode/Unit','SECOND'),('RecurrenceCode/Code',5)]:setv(plot,key,value)
 template=deepcopy(plot.find('DatasetExpression'))
 for e in plot.findall('DatasetExpression'):plot.remove(e)
 for i,(title,expression) in enumerate(series):
  d=deepcopy(template);setv(d,'Title',title,True);setv(d,'Expression','unused'+str(i),True);setv(d,'Expression2',expression,True);setv(d,'Color',[-16776961,-65536,-16744448,-65281][i]);plot.append(d)
 lp.append(plot)

# Solid bridge deck under the constant-height spans: 7 m top, 6 m soffit.
rectTemplate=highref.find('.//Rectangle')
for r in ROADS:
 for j,(a,b) in enumerate(zip(r['points'],r['points'][1:])):
  if a[2]!=7 or b[2]!=7 or r['name'].startswith('R'):continue
  dx,dy=b[0]-a[0],b[1]-a[1]
  box=clone(rectTemplate);setv(box,'Name','deck_'+r['name']+'_'+str(j),True)
  for key,value in [('X',a[0]*IMAGE_SCALE),('Y',a[1]*IMAGE_SCALE),('Z',6/METRES_PER_DRAWING_UNIT),('ZHeight',1/METRES_PER_DRAWING_UNIT),('Width',math.hypot(dx,dy)*IMAGE_SCALE),('Height',r['lanes']*3.5/METRES_PER_DRAWING_UNIT),('Rotation',math.degrees(math.atan2(dy,dx))),('DrawMode','SHAPE_DRAW_3D'),('FillColor',-8355712),('FillMaterial','null')]:setv(box,key,value)
  lp.append(box)

logic=logic_source.read_text(encoding='utf-8')
calls=[]
for r in ROADS:
 pts=','.join('{'+','.join(str(v) for v in p)+'}' for p in r['points'])
 calls.append(f'addRoad("{r["name"]}", {r["lanes"]}, {r["speed"]}, new double[][]{{{pts}}});')
for node,pos in NODES.items():
 ins=[r['name'] for r in ROADS if r['end']==node];outs=[r['name'] for r in ROADS if r['start']==node]
 pairs=[]
 for a in ins:
  for b in outs:
   if node in JUNCTION_ARMS:
    if any(a==v[0] and b==v[1] for v in JUNCTION_ARMS[node].values()):continue
   pairs.append(f'{{"{a}","{b}"}}')
 calls.append(f'addJunction("{node}",new String[][]{{'+','.join(pairs)+'});')
for r in ROADS:
 if r['control']:calls.append(f'addControl("{r["control"]}","{r["name"]}");')
calls.append('addBusStop("south","A_north_in",0.70); addBusStop("north","A_north_out",0.25);')
for ci,(name,node,start,end) in enumerate(CROSSINGS):
 calls.append(f'addBikeRoad({ci},new double[]{{{start[0]},{start[1]}}},new double[]{{{end[0]},{end[1]}}});')
logic=logic.replace('/*GENERATED_GEOMETRY*/','\n'.join(calls))
logic=logic.replace('/*GENERATED_CROSSING_RELEASE*/','\n'.join(
 f'if (crossingIsOpen({i})) pedWait_{c[0]}.freeAll(); bikeHold_{c[0]}.setBlocked(!crossingIsOpen({i}));' for i,c in enumerate(CROSSINGS)))
logic=logic.replace('/*GENERATED_TEST_INJECTION*/','\n'.join(
 f'case {i}: source_{x}.inject(); break;' for i,x in enumerate(INLETS)))
logic=logic.replace('/*SCALE*/',str(METRES_PER_DRAWING_UNIT)).replace('/*IMAGE_SCALE*/',str(IMAGE_SCALE))
setv(main,'AdditionalClassCode',logic,True);setv(main,'StartupCode','buildTrafficNetwork(); initializeOutputs();',True)
setv(model,'Frame/Width',1250);setv(model,'Frame/Height',720)
events=E.SubElement(main,'Events')
eventTemplate=load(EXAMPLES/'models/Level Junction/Level Junction.alp').find('.//Event')
ev=clone(eventTemplate);setv(ev,'Name','controlAndStatistics',True);setv(ev,'X',2390);setv(ev,'Y',240)
setv(ev,'Properties/OccurrenceTime/Code','0.5',True);setv(ev,'Properties/RecurrenceCode/Code','0.5',True)
setv(ev,'Action','controlTick();',True);events.append(ev)

# View controls: 2D plan plus real 3D window, with no external map services.
camera=clone(highref.find('.//Camera3D'));setv(camera,'Name','sceneCamera',True)
for k,v in [('X',700),('Y',1600),('Z',1100),('RotationX',55),('RotationZ',270)]:setv(camera,k,v)
lp.append(camera)
ctrl=next(x for x in highref.findall('.//Control') if x.find('Camera') is not None)
ctrl=clone(ctrl);setv(ctrl,'Name','scene3D',True);setv(ctrl,'Camera','sceneCamera')
for k,v in [('X',0),('Y',1400),('Width',1400),('Height',850)]:setv(ctrl,k,v)
setv(ctrl,'FarClippingDistance',10000);lp.append(ctrl)
textTemplate=tree.find('.//SimulationExperiment/Presentation/Text')
def label(name,x,y,content,code=None,size=18):
 t=clone(textTemplate);setv(t,'Name',name,True);setv(t,'X',x);setv(t,'Y',y);setv(t,'Text',content,True)
 setv(t,'Font/Size',size);setv(t,'DrawMode','SHAPE_DRAW_2D')
 if code:setv(t,'TextCode',code,True)
 lp.append(t)
label('modelTitle',20,-60,'凤城八路—太华北路立交｜600 m 近似标定｜教学假设参数',size=24)
label('liveSummary',20,1310,'实时统计','liveSummary()',18)
label('flowTitle',1490,70,'机动车 / 公交 / 行人 / 自行车：原生流程与控制',size=20)
label('statusTable',1490,3070,'统计汇总','detailedSummary()',16)

# Required libraries from version-matched examples; preserve original resource reference.
existing={e.findtext('LibraryName') for e in model.findall('RequiredLibraryReference')}
for t in [ref,pedref,bikeref]:
 for x in t.findall('Model/RequiredLibraryReference'):
  name=x.findtext('LibraryName')
  if name not in existing:model.append(deepcopy(x));existing.add(name)
resources=model.find('.//Resource').getparent()
for t in [ref,pedref,bikeref]:
 source_dir=Path(unquote(t.docinfo.URL).removeprefix('file:/')).parent
 for x in t.findall('.//Resource'):
  path=x.findtext('Path')
  if path and path.startswith('3d/'):
   dest=PROJECT/path;dest.parent.mkdir(parents=True,exist_ok=True)
   if (source_dir/path).exists():
    shutil.copy2(source_dir/path,dest)
    if not any(e.findtext('Path')==path for e in resources):resources.append(clone(x))
for exp in model.findall('Experiments/SimulationExperiment'):
 setv(exp,'ModelTimeProperties/StopOption','Stop at specified time',True)
 setv(exp,'ModelTimeProperties/FinalTime','4201',True)
 setv(exp,'PresentationProperties/ExecutionMode','realTimeScaled',True)
 setv(exp,'PresentationProperties/RealTimeScale',1000)
 setv(exp,'MaximumMemory',2048)
 setv(exp,'AfterSimulationRunCode','',True)
run=model.find('RunConfiguration')
setv(run,'ModelTimeProperties/FinalTime',4201);setv(run,'MaximumMemory',2048)

# Existing native Optimization experiment schema, adapted to this model and its four controls.
opt=clone(ref.find('Model/Experiments/OptimizationExperiment'))
opt.set('ActiveObjectClassId',main.findtext('Id'));setv(opt,'Name','Optimization',True)
setv(opt,'ObjectiveFunctionCode','root.objective()',True)
setv(opt,'MaximumMemory',2048)
setv(opt,'AllowParallelEvaluations','false')
setv(opt,'ReplicationsProperties/UseReplication','true')
setv(opt,'ReplicationsProperties/ReplicationPerIteration',1)
setv(opt,'ModelTimeProperties/FinalTime',4201)
setv(opt,'ModelTimeProperties/IterationCount',6)
setv(opt,'RandomNumberGenerationType','customGenerator')
setv(opt,'CustomGeneratorCode','new java.util.Random(getCurrentReplication()+1)',True)
setv(opt,'BeforeSimulationRunCode','root.runSeed=getCurrentReplication()+1; root.runLabel="optimization_i"+getCurrentIteration();',True)
setv(opt,'PresentationProperties/Title','flyover : Optimization',True)
param_ids={p.findtext('Name'):p.findtext('Id') for p in variables}
oldparams=opt.findall('Parameter')
for p,name in zip(oldparams,['greenA_NS','greenA_EW']):
 old=p.findtext('Id');new=param_ids[name]
 for x in opt.iter():
  if x.text==old:x.text=new
 setv(p,'Min/Code',25 if name.endswith('NS') else 15,True)
 setv(p,'Max/Code',80 if name.endswith('NS') else 50,True)
 setv(p,'Step/Code',5,True)
for name in ['greenC_NS','greenC_EW']:
 p=deepcopy(oldparams[0]);setv(p,'Id',param_ids[name]);setv(p,'Min/Code',15,True);setv(p,'Max/Code',60,True);opt.append(p)
for x in opt.iter():
 if x.text and ('p_SN' in x.text or 'p_E' in x.text):x.text=E.CDATA(x.text.replace('p_SN','greenA_NS').replace('p_E','greenA_EW'))
model.find('Experiments').append(opt)
preview=clone(opt);setv(preview,'Name','OptimizationPreview',True)
for source,target in zip(opt.findall('Parameter'),preview.findall('Parameter')):setv(target,'Id',source.findtext('Id'))
setv(preview,'ModelTimeProperties/IterationCount',6);setv(preview,'ReplicationsProperties/ReplicationPerIteration',1)
setv(preview,'PresentationProperties/Title','flyover : OptimizationPreview',True)
setv(preview,'BeforeSimulationRunCode','root.runSeed=getCurrentReplication()+1; root.runLabel="preview_i"+getCurrentIteration();',True)
if os.getenv('FLYOVER_INCLUDE_VALIDATION')=='1':model.find('Experiments').append(preview)

# Standard, PLE-compatible simulation experiments for ten fixed seeds.
simulation=model.find('Experiments/SimulationExperiment')
for seed in (range(2,11) if os.getenv('FLYOVER_INCLUDE_VALIDATION')=='1' else []):
 validation=clone(simulation);setv(validation,'Name','Baseline_'+str(seed).zfill(2),True)
 setv(validation,'SeedValue',seed);setv(validation,'PresentationProperties/Title','flyover : Baseline_'+str(seed).zfill(2),True)
 ps=validation.find('Parameters')
 if ps is None:ps=E.SubElement(validation,'Parameters')
 p=E.SubElement(ps,'Parameter');setv(p,'ParameterName','runSeed');v=E.SubElement(p,'ParameterValue',Class='CodeValue');setv(v,'Code',seed)
 model.find('Experiments').append(validation)

# A genuine AnyLogic custom experiment for reproducible repeated runs.
batchTemplate=load(EXAMPLES/'basicmodels/Calibration from Within Simulation/Calibration from Within Simulation.alp').find('Model/Experiments/CustomExperiment')
batch=clone(batchTemplate);setv(batch,'Name','BatchValidation',True);setv(batch,'MaximumMemory',2048)
setv(batch,'Import','',True);setv(batch,'AdditionalClassCode','',True)
setv(batch,'Code','''
for(int seed=1;seed<=10;seed++) {
 Engine engine=createEngine();
 engine.setTimeUnit(SECOND);engine.setStopTime(4201);
 engine.setDefaultRandomGenerator(new java.util.Random(seed));
 Main root=new Main(engine,null,null);root.setParametersToDefaultValues();
 engine.start(root);engine.runFast();
 if(engine.getState()==Engine.State.ERROR)throw new RuntimeException("Run failed for seed "+seed);
 root.writeResults();
 traceln("seed="+seed+" "+root.liveSummary());
 engine.stop();
}
''',True)
# Custom experiments are unavailable in this PLE installation. Keep the standard
# Simulation and native Optimization experiments; repetition uses Simulation seeds.

PROJECT.mkdir(exist_ok=True)
tree.write(str(PROJECT/'flyover.alp'),encoding='UTF-8',xml_declaration=True,pretty_print=True)
(PROJECT/'model-logic.java.txt').write_text(logic,encoding='utf-8')
(PROJECT/'network-geometry.json').write_text(json.dumps(dict(
 metres_per_image_pixel=METRES_PER_PIXEL,metres_per_drawing_unit=METRES_PER_DRAWING_UNIT,
 calibration={'X':CALIBRATION_X,'A':CALIBRATION_A,'distance_m':600,'source':'user approximate distance'},
 roads=ROADS,nodes=NODES,crossings=CROSSINGS),ensure_ascii=False,indent=2),encoding='utf-8')
print('ALP written:',PROJECT/'flyover.alp')
print('Native runtime roads',len(ROADS)+len(CROSSINGS),'flow blocks',len(blocks),'scale',METRES_PER_DRAWING_UNIT)
