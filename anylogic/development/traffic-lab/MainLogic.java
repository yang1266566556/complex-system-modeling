// Embedded in Main.AdditionalClassCode by build_model.py.
// All coordinates originate from the supplied image. Native AnyLogic road and pedestrian libraries
// execute movement, collision avoidance, car following, lane changes, stop-line control and dwell.
public final double metresPerDrawingUnit=/*SCALE*/;
public final double imageToDrawing=/*IMAGE_SCALE*/;
public java.util.LinkedHashMap<String,Road> roads=new java.util.LinkedHashMap<>();
public java.util.IdentityHashMap<Road,Double> roadLengths=new java.util.IdentityHashMap<>();
public java.util.IdentityHashMap<Road,String> roadNames=new java.util.IdentityHashMap<>();
public java.util.LinkedHashMap<String,Intersection> intersections=new java.util.LinkedHashMap<>();
public java.util.LinkedHashMap<String,StopLine> stopLines=new java.util.LinkedHashMap<>();
public java.util.LinkedHashMap<String,BusStop> busStops=new java.util.LinkedHashMap<>();
public java.util.LinkedHashMap<String,Double> speedLimits=new java.util.LinkedHashMap<>();
public RoadNetwork motorNetwork,cycleNetwork;
public Road[] bikeRoads=new Road[10];
public StopLine[] bikeStopLines=new StopLine[10];
public java.util.ArrayList<Car> activeCars=new java.util.ArrayList<>();
public java.util.ArrayList<Car> activeBikes=new java.util.ArrayList<>();
public String[] inletNames={"W","E","N","S","Y_W","Y_E","B_N","B_S","C_N","C_S"};
public int[] crossingNode={0,0,0,0,1,1,2,2,2,2};
public int[] crossingOccupancy={0,0,0};
public java.util.ArrayList<double[]> crossingCorridors=new java.util.ArrayList<>();
public long[][] entered=new long[10][2], departed=new long[10][2];
public long[][] slowEntered=new long[10][2],slowDeparted=new long[10][2];
public long[] roadCounts;
public java.util.LinkedHashMap<String,Long> sectionCounts=new java.util.LinkedHashMap<>();
public java.util.LinkedHashMap<String,long[]> sectionByType=new java.util.LinkedHashMap<>();
public java.util.Set<Agent> crossingAgents=java.util.Collections.newSetFromMap(new java.util.IdentityHashMap<Agent,Boolean>());
public java.util.LinkedHashMap<String,QueueMetric> queueMetrics=new java.util.LinkedHashMap<>();
public Metric[] trip={new Metric(),new Metric()},delay={new Metric(),new Metric()};
public Metric pedWaitMetric=new Metric(),bikeWaitMetric=new Metric(),busDwellMetric=new Metric();
public Metric[] pedWaitByNode={new Metric(),new Metric(),new Metric()},bikeWaitByNode={new Metric(),new Metric(),new Metric()};
public double[] completedDistance={0,0},completedTime={0,0};
public int routeFailures=0,finishedTestRoutes=0,negativeDelayDiagnostics=0;
public boolean outputsWritten=false,networkReady=false;
public java.lang.StringBuilder timeSeries=new java.lang.StringBuilder("time_s,junction,arm,queue_vehicles,queue_m\n");
public java.lang.StringBuilder tripRecords=new java.lang.StringBuilder("kind,inlet,outlet,entered_s,exited_s,time_s,distance_m,dwell_s,freeflow_s,delay_s\n");
public SignalController[] controllers={new SignalController("A"),new SignalController("B"),new SignalController("C")};

public static class Metric {
 public long n=0;public double sum=0,max=0;
 public void add(double x){if(!Double.isFinite(x))throw new IllegalArgumentException("Non-finite metric");n++;sum+=x;max=Math.max(max,x);}
 public double mean(){return n==0?Double.NaN:sum/n;}
}
public static class QueueMetric {
 public double vehicleSeconds=0,metreSeconds=0,maxMetres=0,lastMetres=0;
 public int maxVehicles=0,lastVehicles=0;
 public void add(int n,double m,double dt){lastVehicles=n;lastMetres=m;vehicleSeconds+=n*dt;metreSeconds+=m*dt;maxVehicles=Math.max(maxVehicles,n);maxMetres=Math.max(maxMetres,m);}
}
public class SignalController {
 public String name;public int phase=0,state=0;public double since=0;
 // state 0 green / B normal yield; 1 yellow; 2 all-red; 3 pedestrian admission; 4 clearance.
 public SignalController(String s){name=s;}
}

public double draw(double metres){return metres/metresPerDrawingUnit;}
public double roadMetres(Road r){return roadLengths.get(r)*metresPerDrawingUnit;}
public void addRoad(String name,int lanes,double speed,double[][] raw){
 Road road=new Road();road.setOwner(this);road.setForwardLanesCount(lanes);road.setBackwardLanesCount(0);
 // Piecewise cubic interpolation, sampled at <=4 original pixels. Explicit endpoint tangents
 // avoid inventing intersections where projected polylines cross.
 java.util.ArrayList<double[]> points=new java.util.ArrayList<>();
 for(int i=0;i<raw.length-1;i++){
  double[] a=raw[Math.max(0,i-1)],b=raw[i],c=raw[i+1],d=raw[Math.min(raw.length-1,i+2)];
  int steps=Math.max(2,(int)Math.ceil(Math.hypot(c[0]-b[0],c[1]-b[1])/4));
  for(int j=0;j<steps;j++){
   double u=(double)j/steps;double[] p=new double[3];
   for(int k=0;k<2;k++)p[k]=.5*((2*b[k])+(-a[k]+c[k])*u+(2*a[k]-5*b[k]+4*c[k]-d[k])*u*u+(-a[k]+3*b[k]-3*c[k]+d[k])*u*u*u);
   p[2]=b[2]+u*(c[2]-b[2]);points.add(p);
  }
 }
 points.add(raw[raw.length-1].clone());
 if(name.startsWith("R")){
  double total=0;for(int i=1;i<points.size();i++)total+=Math.hypot(points.get(i)[0]-points.get(i-1)[0],points.get(i)[1]-points.get(i-1)[1]);
  double length=0,z0=raw[0][2],z1=raw[raw.length-1][2];
  for(int i=0;i<points.size();i++){
   if(i>0)length+=Math.hypot(points.get(i)[0]-points.get(i-1)[0],points.get(i)[1]-points.get(i-1)[1]);
   double s=length/total,a=.1,f=s<a?s*s/(2*a*(1-a)):(s>1-a?1-(1-s)*(1-s)/(2*a*(1-a)):(s-a/2)/(1-a));
   points.get(i)[2]=z0+(z1-z0)*f;
  }
 }
 double roadLength=0;
 for(int i=1;i<points.size();i++){
  double[] p=points.get(i-1),q=points.get(i);
  roadLength+=Math.hypot(q[0]-p[0],q[1]-p[1])*imageToDrawing;
  road.addSegment(new MarkupSegmentLine(p[0]*imageToDrawing,p[1]*imageToDrawing,draw(p[2]),q[0]*imageToDrawing,q[1]*imageToDrawing,draw(q[2])));
 }
 roadLengths.put(road,roadLength);
 roads.put(name,road);roadNames.put(road,name);speedLimits.put(name,speed);sectionCounts.put(name,0L);sectionByType.put(name,new long[2]);motorNetwork.add(road);
}
public void addJunction(String name,String[][] pairs){
 Intersection in=new Intersection();in.setOwner(this);
 java.util.HashSet<String> incoming=new java.util.HashSet<>(),outgoing=new java.util.HashSet<>();
 for(String[] p:pairs){incoming.add(p[0]);outgoing.add(p[1]);}
 for(String s:incoming)in.addRoad(roads.get(s),PathEndType.END);
 for(String s:outgoing)in.addRoad(roads.get(s),PathEndType.BEGIN);
 for(String[] p:pairs){
  Road a=roads.get(p[0]),b=roads.get(p[1]);
  // Connections are explicit; no turn, especially N->E, is created at the elevated crossing X.
  for(int lane=0;lane<a.getForwardLanesCount();lane++)in.addConnection(a,lane,b,Math.min(lane,b.getForwardLanesCount()-1));
 }
 intersections.put(name,in);motorNetwork.add(in);
}
public void addControl(String key,String roadName){
 Road road=roads.get(roadName);StopLine line=new StopLine();line.setOwner(this);line.setRoad(road);
 // Upstream of the physical crossing, rather than only upstream of the junction.
 line.setOnForwardSide(true);line.setOffset(Math.max(draw(3),roadLengths.get(road)-draw(28)));
 line.setLaneIndexFrom(0);line.setLaneIndexTo(road.getForwardLanesCount()-1);
 if(key.equals("B_N")||key.equals("B_S"))line.addYieldSign();
 line.setSignal(TrafficLightSignal.SIGNAL_RED);stopLines.put(key,line);queueMetrics.put(key,new QueueMetric());motorNetwork.add(line);
}
public void addBusStop(String key,String roadName,double fraction){
 BusStop stop=new BusStop();stop.setOwner(this);stop.setRoad(roads.get(roadName));stop.setOnForwardSide(true);
 stop.setOffset(roadLengths.get(roads.get(roadName))*fraction);stop.setLength(18,METER);busStops.put(key,stop);motorNetwork.add(stop);
}
public void addBikeRoad(int index,double[] a,double[] b){
 crossingCorridors.add(new double[]{a[0]*imageToDrawing,a[1]*imageToDrawing,b[0]*imageToDrawing,b[1]*imageToDrawing});
 double dx=b[0]-a[0],dy=b[1]-a[1],length=Math.hypot(dx,dy);dx/=length;dy/=length;
 Road r=new Road();r.setOwner(this);r.setForwardLanesCount(1);r.setBackwardLanesCount(0);
 r.addSegment(new MarkupSegmentLine((a[0]-dx*14)*imageToDrawing,(a[1]-dy*14)*imageToDrawing,0,
  (b[0]+dx*12)*imageToDrawing,(b[1]+dy*12)*imageToDrawing,0));
 StopLine sl=new StopLine();sl.setOwner(this);sl.setRoad(r);sl.setOnForwardSide(true);sl.setOffset(14*imageToDrawing);
 sl.setLaneIndexFrom(0);sl.setLaneIndexTo(0);bikeRoads[index]=r;bikeStopLines[index]=sl;cycleNetwork.addAll(r,sl);
}
public void buildTrafficNetwork(){
 motorNetwork=new RoadNetwork(this,"motorNetwork",SHAPE_DRAW_2D3D);motorNetwork.setDrivingDirection(ROAD_RIGHT_HAND);motorNetwork.setLaneWidth(3.5,METER);
 cycleNetwork=new RoadNetwork(this,"cycleNetwork",SHAPE_DRAW_2D3D);cycleNetwork.setDrivingDirection(ROAD_RIGHT_HAND);cycleNetwork.setLaneWidth(1.5,METER);
 /*GENERATED_GEOMETRY*/
 Level transportLevel=new Level(this,"transportLevel",SHAPE_DRAW_2D3D,0);
 transportLevel.add(motorNetwork);transportLevel.add(cycleNetwork);transportLevel.initialize();
 // Render the complete runtime level, including traffic participants associated with it.
 presentation.add(transportLevel);
 networkReady=true;
}
public double inletRate(int inlet){return inlet<2?flowWE:(inlet<4?flowNS:(inlet<6?flowYongxin:flowMinor));}
public int chooseOutlet(int inlet){
 if(validationMode!=0)return testRoute%10;
 double u=uniform(0,1);
 if(inlet==0)return u<throughWE?1:(u<throughWE+loopWE?2:3);
 if(inlet==1)return u<throughWE?0:(u<throughWE+loopWE?3:2);
 if(inlet==2)return u<throughN?3:0; // N->E direct left is forbidden.
 if(inlet==3)return u<throughS?2:(u<throughS+loopS?0:1);
 if(inlet==4)return u<throughY?5:(u<(1+throughY)/2?2:3);
 if(inlet==5)return u<throughY?4:(u<(1+throughY)/2?2:3);
 return u<.5?4:5;
}
public void enterVehicle(Car car,int inlet,int kind){
 car.inlet=inlet;car.vehicleKind=kind;car.enteredAt=time();
 car.referenceSpeedKph=kind==1?40:50;
 car.outlet=kind==1?(inlet==2?3:2):chooseOutlet(inlet);
 car.destinationRoad=roads.get(inletNames[car.outlet]+"_out");
 car.lastDistance=car.getDistanceDriven(METER);activeCars.add(car);
 if(inWindow())entered[inlet][kind]++;
}
public boolean inWindow(){return time()>=warmup&&time()<finishTime;}
public void recordRoadEntry(Car car,Road road){
 if(car.vehicleKind==2)return;
 String name=roadNames.get(road);if(name==null)return;
 if(inWindow())sectionCounts.put(name,sectionCounts.get(name)+1);
 double speed=speedLimits.get(name);car.setPreferredSpeed(Math.min(speed,car.vehicleKind==1?40:50),KPH);
 car.lastRoadDistance=car.getDistanceDriven(METER);
}
public void recordRoadExit(Car car,Road road){
 if(car.vehicleKind==2)return;
 String name=roadNames.get(road);if(name==null)return;
 car.freeFlowSeconds+=Math.max(0,car.getDistanceDriven(METER)-car.lastRoadDistance)/(speedLimits.get(name)/3.6);
}
public void discardFailed(Car car){activeCars.remove(car);car.failed=true;}
public void finishVehicle(Car car){
 activeCars.remove(car);if(car.failed)return;
 if(validationMode!=0)finishedTestRoutes++;
 if(inWindow())departed[car.outlet][car.vehicleKind]++;
 if(!inWindow()||car.enteredAt<warmup)return;
 double elapsed=time()-car.enteredAt,dist=car.getDistanceDriven(METER);
 double residualLimit=car.referenceSpeedKph;
 car.freeFlowSeconds+=Math.max(0,dist-car.lastDistance)/(residualLimit/3.6);
 double free=car.freeFlowSeconds;
 // Residual connector distances use the conservative 25 km/h turning reference.
 double trafficDelay=elapsed-car.dwellSeconds-free;
 if(trafficDelay < -1)negativeDelayDiagnostics++;
 trafficDelay=Math.max(0,trafficDelay);
 int k=car.vehicleKind;trip[k].add(elapsed);delay[k].add(trafficDelay);
 completedDistance[k]+=dist;completedTime[k]+=elapsed;data_TimeInSystem.add(elapsed);
 if(k==1)busDwellMetric.add(car.dwellSeconds);
 tripRecords.append(k).append(',').append(inletNames[car.inlet]).append(',').append(inletNames[car.outlet]).append(',')
 .append(car.enteredAt).append(',').append(time()).append(',').append(elapsed).append(',').append(dist).append(',')
 .append(car.dwellSeconds).append(',').append(free).append(',').append(trafficDelay).append('\n');
}
public void beginPedCrossing(Pedestrian ped){
 if(!crossingAgents.add(ped))throw new IllegalStateException("Duplicate pedestrian crossing entry");
 int n=crossingNode[ped.crossingIndex];crossingOccupancy[n]++;
 if(inWindow()&&ped.waitingSince>=warmup){double w=time()-ped.waitingSince;pedWaitMetric.add(w);pedWaitByNode[n].add(w);}
}
public void endPedCrossing(Pedestrian ped){if(!crossingAgents.remove(ped))throw new IllegalStateException("Unmatched pedestrian crossing exit");crossingOccupancy[crossingNode[ped.crossingIndex]]--;if(inWindow())slowDeparted[ped.crossingIndex][0]++;}
public void beginBikeCrossing(Car bike){
 if(!crossingAgents.add(bike))throw new IllegalStateException("Duplicate bicycle crossing entry");
 int n=crossingNode[bike.crossingIndex];crossingOccupancy[n]++;
 if(inWindow()&&bike.enteredAt>=warmup){double w=bike.crossingWaitSeconds;bikeWaitMetric.add(w);bikeWaitByNode[n].add(w);}
}
public void endBikeCrossing(Car bike){if(!crossingAgents.remove(bike))throw new IllegalStateException("Unmatched bicycle crossing exit");crossingOccupancy[crossingNode[bike.crossingIndex]]--;activeBikes.remove(bike);if(inWindow())slowDeparted[bike.crossingIndex][1]++;}
public void recordSlowEntry(int crossing,int kind){if(inWindow())slowEntered[crossing][kind]++;}
public boolean crossingIsOpen(int ci){return controllers[crossingNode[ci]].state==3;}
public boolean crossingVehicleClear(int node){
 for(int i=0;i<crossingCorridors.size();i++)if(crossingNode[i]==node){
  double[] p=crossingCorridors.get(i);double dx=p[2]-p[0],dy=p[3]-p[1];
  for(Car car:activeCars){
   double t=Math.max(0,Math.min(1,((car.getX()-p[0])*dx+(car.getY()-p[1])*dy)/(dx*dx+dy*dy)));
   if(Math.hypot(car.getX()-p[0]-t*dx,car.getY()-p[1]-t*dy)<draw(car.getLength(METER)/2+2))return false;
  }
 }
 return true;
}
public void signals(String name,int arm,TrafficLightSignal signal){
 String[] arms={"N","S","E","W"};
 for(int i=0;i<4;i++)stopLines.get(name+"_"+arms[i]).setSignal(i==arm?signal:TrafficLightSignal.SIGNAL_RED);
}
public void updateController(int n){
 SignalController c=controllers[n];double elapsed=time()-c.since;
 boolean empty=intersections.get(c.name).getCars().isEmpty()&&crossingVehicleClear(n);
 if(n==1){
  if(c.state==0){
   for(String a:new String[]{"N","S","E","W"})stopLines.get("B_"+a).setSignal(TrafficLightSignal.SIGNAL_GREEN);
   if(elapsed>=90){signals("B",-1,TrafficLightSignal.SIGNAL_RED);c.state=2;c.since=time();}
  }else if(c.state==2&&elapsed>=allRedTime&&empty){c.state=3;c.since=time();}
  else if(c.state==3&&elapsed>=pedestrianRelease){c.state=4;c.since=time();}
  else if(c.state==4&&crossingOccupancy[n]==0){c.state=0;c.since=time();}
  return;
 }
 if(c.state==0){
  signals(c.name,c.phase,TrafficLightSignal.SIGNAL_GREEN);
  double green=n==0?(c.phase<2?greenA_NS:greenA_EW):(c.phase<2?greenC_NS:greenC_EW);
  if(elapsed>=green){c.state=1;c.since=time();signals(c.name,c.phase,TrafficLightSignal.SIGNAL_YELLOW);}
 }else if(c.state==1&&elapsed>=yellowTime){c.state=2;c.since=time();signals(c.name,-1,TrafficLightSignal.SIGNAL_RED);}
 else if(c.state==2&&elapsed>=allRedTime&&empty){
  if(c.phase==3){c.state=3;c.since=time();}else{c.phase++;c.state=0;c.since=time();}
 }else if(c.state==3&&elapsed>=pedestrianRelease){c.state=4;c.since=time();}
 else if(c.state==4&&crossingOccupancy[n]==0){c.phase=0;c.state=0;c.since=time();}
}
public void sampleQueues(double dt){
 for(java.util.Map.Entry<String,StopLine> e:stopLines.entrySet()){
  StopLine line=e.getValue();Road road=line.getRoad();int count=0;double sumMetres=0;
  for(int lane=0;lane<road.getForwardLanesCount();lane++){
   java.util.ArrayList<Car> candidates=new java.util.ArrayList<>();
   for(Agent a:road.getCars(true))if(a instanceof Car&&((Car)a).getLaneIndex()==lane)candidates.add((Car)a);
   candidates.sort((a,b)->Double.compare(b.getRoadOffset(METER),a.getRoadOffset(METER)));
   double stop=line.getOffset()*metresPerDrawingUnit,last=stop,minOffset=stop;boolean began=false;
   for(Car car:candidates){
    double pos=car.getRoadOffset(METER);if(pos>stop+4)continue;
    if(car.getSpeed(KPH)>5)break;
    double gap=last-pos;
    if((!began&&gap>25)||(began&&gap>car.getLength(METER)+12))break;
    began=true;count++;minOffset=pos;last=pos;
   }
   if(began)sumMetres=Math.max(sumMetres,Math.max(0,stop-minOffset+4.5));
  }
  QueueMetric q=queueMetrics.get(e.getKey());q.add(count,sumMetres,dt);
  if(((int)Math.round(time()))%5==0)timeSeries.append(time()).append(',').append(e.getKey().replace('_',',')).append(',').append(count).append(',').append(sumMetres).append('\n');
 }
}
public void controlTick(){
 if(!networkReady)return;
 if(time()<1 && !runLabel.contains("_i") && getExperimentHost()!=null)getExperimentHost().setZoom(0.5);
 for(Car bike:activeBikes)if(!crossingAgents.contains(bike)&&bike.getSpeed(MPS)<0.5)bike.crossingWaitSeconds+=0.5;
 for(Car car:activeCars){
  Road r=car.getRoad();double distance=car.getDistanceDriven(METER);
  double limit=car.referenceSpeedKph;
  if(r!=null&&roadNames.containsKey(r)){
   String name=roadNames.get(r);limit=Math.min(speedLimits.get(name),car.vehicleKind==1?40:50);
   if(car.lastRecordedRoad!=r){
    if(inWindow()){sectionCounts.put(name,sectionCounts.get(name)+1);sectionByType.get(name)[car.vehicleKind]++;}
    car.setPreferredSpeed(limit,KPH);car.lastRecordedRoad=r;
   }
  }
  car.freeFlowSeconds+=Math.max(0,distance-car.lastDistance)/(Math.max(limit,car.referenceSpeedKph)/3.6);car.lastDistance=distance;car.referenceSpeedKph=limit;
 }
 for(int i=0;i<3;i++)updateController(i);
 /*GENERATED_CROSSING_RELEASE*/
 if(inWindow()&&Math.abs(time()-Math.rint(time()))<.01)sampleQueues(1);
 if(validationMode!=0&&time()>=1&&time()<1.5){int src=testRoute/10;switch(src){/*GENERATED_TEST_INJECTION*/}}
 if(time()>=finishTime&&!outputsWritten)writeResults();
 if(((int)Math.round(time()*2))%120==0&&csvOutput)writeDiagnostics();
}
public void writeDiagnostics(){
 try{
  StringBuilder s=new StringBuilder("time="+time()+"\n"+liveSummary()+"\nexperiment="+getEngine().getExperiment().getClass().getName()+" host="+(getExperimentHost()!=null)+"\n");
  for(int i=0;i<3;i++){SignalController c=controllers[i];s.append(c.name+" state="+c.state+" phase="+c.phase+" since="+c.since+" intersectionCars="+intersections.get(c.name).getCars().size()+" crossingOccupancy="+crossingOccupancy[i]+"\n");
   for(Agent a:intersections.get(c.name).getCars())if(a instanceof Car){Car v=(Car)a;s.append("  xy="+v.getX()+","+v.getY()+" speed="+v.getSpeed(KPH)+" destination="+v.outlet+" age="+(time()-v.enteredAt)+"\n");}
  }
  for(java.util.Map.Entry<String,StopLine> e:stopLines.entrySet())s.append(e.getKey()+" signal="+e.getValue().getSignal()+"\n");
  for(Car c:activeCars)if(c.getRoad()==null)s.append("junctionVehicle kind="+c.vehicleKind+" speed="+c.getSpeed(KPH)+" inlet="+c.inlet+" outlet="+c.outlet+"\n");
  java.nio.file.Files.writeString(java.nio.file.Paths.get("results","diagnostics.txt"),s.toString(),java.nio.charset.StandardCharsets.UTF_8);
 }catch(Exception e){throw new RuntimeException(e);}
}
public void initializeOutputs(){
 if(getEngine().getExperiment() instanceof ExperimentSimulation && getExperimentHost()!=null)getExperimentHost().setZoom(0.5);
 try{if(csvOutput)java.nio.file.Files.createDirectories(java.nio.file.Paths.get("results"));}
 catch(Exception e){throw new RuntimeException("Cannot create results directory",e);}
}
public String number(double x){return Double.isFinite(x)?String.format(java.util.Locale.US,"%.2f",x):"N/A";}
public double queueValue(String name){QueueMetric q=queueMetrics.get(name);return q==null?0:q.lastVehicles;}
public String liveSummary(){
 long a=0,d=0;for(int i=0;i<10;i++)for(int k=0;k<2;k++){a+=entered[i][k];d+=departed[i][k];}
 return "t="+number(time())+" s  入网="+a+"  通过="+d+"  网内="+activeCars.size()+
 "  汽车行程="+number(trip[0].mean())+" s  公交行程="+number(trip[1].mean())+
 " s  行人等待="+number(pedWaitMetric.mean())+" s  骑行等待="+number(bikeWaitMetric.mean())+" s  路径失败="+routeFailures;
}
public String detailedSummary(){
 StringBuilder s=new StringBuilder(liveSummary()+"\n");double duration=Math.max(1,Math.min(time(),finishTime)-warmup);
 for(java.util.Map.Entry<String,QueueMetric> e:queueMetrics.entrySet())s.append(e.getKey()).append(" 平均排队=").append(number(e.getValue().vehicleSeconds/duration)).append(" 辆；最大=").append(e.getValue().maxVehicles).append(" 辆\n");
 return s.toString();
}
public double objective(){
 double n=trip[0].n+trip[1].n;
 if(n==0)return 1e6;
 int unfinished=0;for(Car c:activeCars)if(c.enteredAt>=warmup)unfinished++;
 return (trip[0].sum+trip[1].sum)/n+300.0*unfinished/(n+unfinished)+10000.0*routeFailures;
}
public void writeResults(){
 if(outputsWritten)return;outputsWritten=true;if(!csvOutput)return;
 try{
  java.nio.file.Path dir=java.nio.file.Paths.get("results");java.nio.file.Files.createDirectories(dir);
  String run=runLabel+"_seed"+runSeed+"_"+System.currentTimeMillis();
  java.nio.file.Files.writeString(dir.resolve(run+"_metadata.txt"),"scenario="+runLabel+"\nseed="+runSeed+"\ntime="+time()+"\nwarmup="+warmup+"\nfinish="+finishTime+"\ngreens="+greenA_NS+","+greenA_EW+","+greenC_NS+","+greenC_EW+"\npedestrianRelease="+pedestrianRelease+"\nscale_m_per_drawing_unit="+metresPerDrawingUnit+"\nsource=teaching assumptions; X-A approximately 600m supplied by user\n",java.nio.charset.StandardCharsets.UTF_8);
  java.nio.file.Files.writeString(dir.resolve(run+"_trips.csv"),tripRecords.toString(),java.nio.charset.StandardCharsets.UTF_8);
  java.nio.file.Files.writeString(dir.resolve(run+"_queues.csv"),timeSeries.toString(),java.nio.charset.StandardCharsets.UTF_8);
  StringBuilder s=new StringBuilder("metric,group,n,value,unit\n");
  for(int k=0;k<2;k++){
   s.append("TimeInSystem,").append(k).append(',').append(trip[k].n).append(',').append(trip[k].mean()).append(",s\n");
   s.append("TrafficDelay,").append(k).append(',').append(delay[k].n).append(',').append(delay[k].mean()).append(",s\n");
   s.append("TripSpeed,").append(k).append(',').append(trip[k].n).append(',').append(completedTime[k]>0?3.6*completedDistance[k]/completedTime[k]:Double.NaN).append(",km/h\n");
  }
  s.append("PedWait,all,").append(pedWaitMetric.n).append(',').append(pedWaitMetric.mean()).append(",s\n");
  s.append("BikeWait,all,").append(bikeWaitMetric.n).append(',').append(bikeWaitMetric.mean()).append(",s\n");
  s.append("BusDwell,all,").append(busDwellMetric.n).append(',').append(busDwellMetric.mean()).append(",s\n");
  s.append("RouteFailures,all,1,").append(routeFailures).append(",count\n");
  s.append("NegativeDelayDiagnostics,all,1,").append(negativeDelayDiagnostics).append(",count\n");
  for(int i=0;i<3;i++){
   s.append("PedWaitByNode,").append(controllers[i].name).append(',').append(pedWaitByNode[i].n).append(',').append(pedWaitByNode[i].mean()).append(",s\n");
   s.append("BikeWaitByNode,").append(controllers[i].name).append(',').append(bikeWaitByNode[i].n).append(',').append(bikeWaitByNode[i].mean()).append(",s\n");
  }
  for(int i=0;i<10;i++)for(int k=0;k<2;k++){
   s.append("SlowEntered,").append(i).append('_').append(k).append(",1,").append(slowEntered[i][k]).append(",count\n");
   s.append("SlowDeparted,").append(i).append('_').append(k).append(",1,").append(slowDeparted[i][k]).append(",count\n");
  }
  int unfinished=0;for(Car c:activeCars)if(c.enteredAt>=warmup)unfinished++;
  s.append("Unfinished,all,1,").append(unfinished).append(",count\n");
  s.append("Objective,all,1,").append(objective()).append(",penalized_s\n");
  for(int i=0;i<10;i++)for(int k=0;k<2;k++){
   s.append("Entered,").append(inletNames[i]).append('_').append(k).append(",1,").append(entered[i][k]).append(",count\n");
   s.append("Departed,").append(inletNames[i]).append('_').append(k).append(",1,").append(departed[i][k]).append(",count\n");
  }
  for(java.util.Map.Entry<String,Long> e:sectionCounts.entrySet())s.append("SectionCount,").append(e.getKey()).append(",1,").append(e.getValue()).append(",count\n");
  for(java.util.Map.Entry<String,long[]> e:sectionByType.entrySet())for(int k=0;k<2;k++)s.append("SectionCountByType,").append(e.getKey()).append('_').append(k).append(",1,").append(e.getValue()[k]).append(",count\n");
  for(java.util.Map.Entry<String,QueueMetric> e:queueMetrics.entrySet()){
   QueueMetric q=e.getValue();double t=Math.max(1,finishTime-warmup);
   s.append("QueueMean,").append(e.getKey()).append(",1,").append(q.vehicleSeconds/t).append(",vehicles\n");
   s.append("QueueMax,").append(e.getKey()).append(",1,").append(q.maxVehicles).append(",vehicles\n");
   s.append("QueueMeanMetres,").append(e.getKey()).append(",1,").append(q.metreSeconds/t).append(",m\n");
   s.append("QueueMaxMetres,").append(e.getKey()).append(",1,").append(q.maxMetres).append(",m\n");
  }
  java.nio.file.Files.writeString(dir.resolve(run+"_summary.csv"),s.toString(),java.nio.charset.StandardCharsets.UTF_8);
 }catch(Exception e){throw new RuntimeException("Result export failed",e);}
}
