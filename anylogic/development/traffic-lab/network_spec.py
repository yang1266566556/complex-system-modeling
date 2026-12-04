"""Scene geometry in ORIGINAL image pixels. Heights are metres, not pixels.
User-confirmed topology; lane counts and exact alignments are teaching assumptions.
"""
import math

IMAGE_SCALE = 1400 / 1039
CALIBRATION_X = (505, 260)
CALIBRATION_A = (480, 845)
METRES_PER_PIXEL = 600 / math.dist(CALIBRATION_X, CALIBRATION_A)
METRES_PER_DRAWING_UNIT = METRES_PER_PIXEL / IMAGE_SCALE

# Junction centres; roads are trimmed back to make explicit intersection space.
NODES = {
    'wSplit': (75,197,0), 'wMerge': (75,175,0),
    'eSplit': (970,245,0), 'eMerge': (970,267,0),
    'nSplit': (665,75,0), 'nMerge': (695,65,0),
    'r1Split': (465,238,7), 'r1Merge': (486,307,0),
    'r2Split': (584,181,0), 'r2Merge': (613,246,7),
    'r3Split': (585,268,7), 'r3Merge': (514,341,0),
    'sSplit': (494,460,0), 'sMerge': (478,450,0),
    'A': (482,845,0), 'B': (813,852,0), 'C': (984,871,0),
}

# name, start node, end node, lanes, speed km/h, control/import label, coordinates
ROADS = []
def add(name,start,end,lanes,speed,pts,control=''):
    ROADS.append(dict(name=name,start=start,end=end,lanes=lanes,speed=speed,
                      points=[tuple(p) if len(p)==3 else (*p,0) for p in pts], control=control))

# Separated bridge approaches. All external roads enter at ground level.
add('W_in',None,'wSplit',3,50,[(10,184),(63,195)])
add('W_bridge','wSplit','r3Split',3,50,[(88,200,0),(235,222,4),(365,246,7),(490,263,7),(571,268,7)])
add('WE_bridge_exit','r3Split','eMerge',3,50,[(600,268,7),(730,269,7),(850,268,4),(956,267,0)])
add('E_out','eMerge',None,3,50,[(985,267),(1035,267)])
add('E_in',None,'eSplit',3,50,[(1035,245),(984,245)])
add('E_bridge','eSplit','r2Merge',3,50,[(956,245,0),(840,245,4),(735,246,7),(627,246,7)])
add('EW_bridge_middle','r2Merge','r1Split',3,50,[(599,246,7),(540,245,7),(480,240,7)])
add('EW_bridge_exit','r1Split','wMerge',3,50,[(451,235,7),(350,218,7),(220,197,4),(89,177,0)])
add('W_out','wMerge',None,3,50,[(61,172),(10,161)])

# Taihua North Road remains below the bridge at X.
add('N_in',None,'nSplit',2,50,[(718,10),(675,63)])
add('NS_upper','nSplit','r1Merge',2,50,[(655,87),(596,158),(535,235),(493,294)])
add('NS_lower','r1Merge','sMerge',2,50,[(482,322),(477,390),(478,436)])
add('A_north_in','sMerge','A',2,50,[(478,464),(476,600),(477,740),(477,824)],'A_N')
add('A_north_out','A','sSplit',2,50,[(491,824),(491,700),(491,560),(494,474)])
add('SN_lower','sSplit','r3Merge',2,50,[(495,446),(500,395),(510,355)])
add('SN_middle','r3Merge','r2Split',2,50,[(518,327),(539,263),(576,193)])
add('SN_upper','r2Split','nMerge',2,50,[(593,170),(640,112),(685,77)])
add('N_out','nMerge',None,2,50,[(705,53),(743,10)])

# Confirmed loop ramps. Z interpolates along arc length with smooth slope transitions.
add('R1_E_to_S','r1Split','r1Merge',1,25,
    [(451,227,7),(425,212,6),(417,180,5),(438,146,4),(475,138,3),
     (503,161,2),(510,196,1),(490,244,0.4),(477,294,0)])
add('R2_S_to_W','r2Split','r2Merge',1,25,
    [(594,170,0),(626,132,1),(662,139,2),(690,169,3),(700,202,4),
     (685,222,5),(650,234,6),(627,235,7)])
add('R3_W_to_N','r3Split','r3Merge',1,25,
    [(599,280,7),(621,300,6),(621,330,5),(601,355,4),(570,369,3),
     (541,363,2),(527,356,1),(521,350,0)])

# Ground-level right-turn links, physically distinct from elevated carriageways.
add('ground_W_to_S','wSplit','sMerge',1,25,
    [(88,211),(230,237),(365,278),(438,316),(461,380),(467,438)])
add('ground_N_to_W','nSplit','wMerge',1,25,
    [(645,84),(591,105),(530,115),(442,114),(390,147),(370,185),(230,170),(89,163)])
add('ground_E_to_N','eSplit','nMerge',1,25,
    [(956,232),(830,222),(747,209),(719,176),(704,123),(697,79)])
add('ground_S_to_E','sSplit','eMerge',1,25,
    [(506,446),(538,405),(628,397),(743,350),(855,299),(956,280)])

# Three connected ground junctions; minor roads have explicitly declared cut boundaries.
add('S_in',None,'A',2,40,[(489,945),(489,867)],'A_S')
add('S_out','A',None,2,40,[(475,867),(468,945)])
add('Y_W_in',None,'A',1,30,[(15,827),(275,833),(453,838)],'A_W')
add('Y_W_out','A',None,1,30,[(453,846),(270,841),(15,835)])
add('A_to_B','A','B',1,30,[(511,846),(635,848),(793,855)],'B_W')
add('B_to_A','B','A',1,30,[(793,847),(640,840),(511,838)],'A_E')
add('B_to_C','B','C',1,30,[(833,856),(900,865),(963,874)],'C_W')
add('C_to_B','C','B',1,30,[(963,866),(899,857),(833,848)],'B_E')
add('B_N_in',None,'B',1,20,[(811,750),(811,832)],'B_N')
add('B_N_out','B',None,1,20,[(819,832),(819,750)])
add('B_S_in',None,'B',1,20,[(820,945),(820,873)],'B_S')
add('B_S_out','B',None,1,20,[(812,873),(812,945)])
add('C_N_in',None,'C',1,30,[(1015,400),(1000,650),(987,851)],'C_N')
add('C_N_out','C',None,1,30,[(995,851),(1008,650),(1023,400)])
add('C_S_in',None,'C',1,30,[(989,945),(989,891)],'C_S')
add('C_S_out','C',None,1,30,[(981,891),(981,945)])
add('Y_E_in',None,'C',1,30,[(1037,866),(1005,866)],'C_E')
add('Y_E_out','C',None,1,30,[(1005,874),(1037,874)])

INLETS=['W','E','N','S','Y_W','Y_E','B_N','B_S','C_N','C_S']
OUTLETS={k:k+'_out' for k in INLETS}

# Only continuous one-way movements are connected at interchange merge/diverge nodes.
# At A/B/C no U-turn is allowed. Each incoming arm can choose the other three exits.
JUNCTION_ARMS = {
 'A':{'N':('A_north_in','A_north_out'),'S':('S_in','S_out'),
      'W':('Y_W_in','Y_W_out'),'E':('B_to_A','A_to_B')},
 'B':{'N':('B_N_in','B_N_out'),'S':('B_S_in','B_S_out'),
      'W':('A_to_B','B_to_A'),'E':('C_to_B','B_to_C')},
 'C':{'N':('C_N_in','C_N_out'),'S':('C_S_in','C_S_out'),
      'W':('B_to_C','C_to_B'),'E':('Y_E_in','Y_E_out')},
}

# Short, explicit crossing corridors. All directions have separate waiting and entry lines.
CROSSINGS = [
 ('A_EW','A',(505,807),(463,807)),
 ('A_WE','A',(463,811),(505,811)),
 ('A_NS','A',(438,827),(438,856)),
 ('A_SN','A',(442,856),(442,827)),
 ('B_NS','B',(785,837),(785,867)),
 ('B_SN','B',(789,867),(789,837)),
 ('C_EW','C',(1006,833),(975,833)),
 ('C_WE','C',(975,837),(1006,837)),
 ('C_NS','C',(950,856),(950,885)),
 ('C_SN','C',(954,885),(954,856)),
]

def road_length(r):
    return sum(math.dist(a[:2],b[:2])*METRES_PER_PIXEL for a,b in zip(r['points'],r['points'][1:]))

if __name__=='__main__':
    print('roads',len(ROADS),'nodes',len(NODES),'scale_m_per_pixel',METRES_PER_PIXEL)
