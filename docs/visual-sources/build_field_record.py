from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import math, argparse, re, csv, json, hashlib, io, sys, random
ROOT=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser();parser.add_argument("--root",type=Path,default=ROOT);parser.add_argument("--output",type=Path);parser.add_argument("--proof",type=Path);args=parser.parse_args()
R=args.root; O=args.output or R/"docs/media"
def f(size,family):
    options={'display':['impact.ttf','LiberationSansNarrow-Bold.ttf','DejaVuSansCondensed-Bold.ttf'],'sans':['segoeuib.ttf','DejaVuSans-Bold.ttf'],'body':['segoeui.ttf','DejaVuSans.ttf'],'mono':['consola.ttf','DejaVuSansMono.ttf'],'serif':['georgiab.ttf','DejaVuSerif-Bold.ttf'],'italic':['georgiai.ttf','DejaVuSerif-Italic.ttf'],'zh':['msyh.ttc','NotoSansCJK-Regular.ttc'],'zhb':['msyhbd.ttc','NotoSansCJK-Bold.ttc']}
    for x in options[family]:
        for p in [Path('C:/Windows/Fonts')/x,Path('/usr/share/fonts/opentype/noto')/x,Path('/usr/share/fonts/truetype/dejavu')/x,Path('/usr/share/fonts/truetype/liberation2')/x,Path(x)]:
            try:return ImageFont.truetype(str(p),size)
            except OSError:pass
    raise SystemExit(f'Missing {family} font, please install the indicated local font or an OFL fallback.')
def txt(d, xy, t, s, fam='body', c='#15151a',anchor='lt',sw=0):
    d.text(xy,t,font=f(s,fam),fill=c,anchor=anchor,stroke_width=sw,stroke_fill=c)
def section(d,y,title):txt(d,(42,y),title,30,'zhb');d.line((42,y+48,930,y+48),fill='#c2c4c1',width=2)

from statistics import mean
from xml.etree import ElementTree as E
navy='#12283e';navyl='#243d53';paper='#eef1eb';rust='#ff9d42';steel='#9db2bd';gold='#e9ba70'
shot='课设/07_第三层次结果_20261103/screenshots/three_d.png'
alp='anylogic/models/shangyuan-155/Shangyuan_155_Public.alp'
csvp='课设/05_报告修订_20261102/replicate_runs.csv'
src=Image.open(R/shot).convert('RGB')
def header(m=False):
    w,h=(820,870) if m else (1600,668);a=Image.new('RGB',(w,h),navy);d=ImageDraw.Draw(a)
    for x in range(0,w,32):d.line((x,0,x,h),fill='#19344a')
    for y in range(0,h,32):d.line((0,y,w,y),fill='#19344a')
    left=34 if m else 47
    txt(d,(left,25),'SYS  /  FIELD ENGINEERING',24,'mono',paper)
    txt(d,(w-left,25),'DRAWING   01 / 03',22,'mono',rust,'rt')
    d.line((left,65,w-left,65),fill=steel,width=2)
    if m:
        txt(d,(35,99),'交通仿真',85,'zhb',paper);txt(d,(38,210),'COMPLEX SYSTEMS / MODEL RECORD',25,'mono',rust)
        box=(34,310,786,716)
    else:
        txt(d,(46,111),'交通仿真',92,'zhb',paper);txt(d,(50,242),'工程实录',78,'zhb',paper)
        txt(d,(50,375),'COMPLEX SYSTEMS',36,'mono',rust);txt(d,(50,430),'MODEL RECORD  /  01',25,'mono',steel)
        d.line((49,493,490,493),fill=steel,width=1)
        txt(d,(52,528),'原生工程   /   运行图像   /   配对复算',23,'zh',paper)
        box=(566,108,1552,576)
    x,y,X,Y=box
    # Use an undistorted center crop of the shipped 3D simulation frame.
    a.paste(ImageOps.fit(src,(X-x,Y-y),Image.Resampling.LANCZOS,centering=(.53,.58)),(x,y));d=ImageDraw.Draw(a)
    for px,py,dx,dy in ((x,y,1,1),(X,y,-1,1),(x,Y,1,-1),(X,Y,-1,-1)):
        d.line((px,py,px+dx*30,py),fill=rust,width=4);d.line((px,py,px,py+dy*25),fill=rust,width=4)
    if m:
        txt(d,(35,748),'FIG 01   /   历史高架多路口 · 真实三维仿真帧',27,'zhb',paper)
        txt(d,(35,810),'ANYLOGIC    /    NOT A FIELD PHOTOGRAPH',19,'mono',steel)
    else:
        txt(d,(565,605),'FIG 01   /   历史高架多路口 · 三维仿真帧',26,'zhb',paper)
        txt(d,(1552,611),'ARCHIVED RUN',21,'mono',steel,'rt')
    return a
def modelplate():
    root=E.parse(R/alp);roads=root.findall('.//Road')
    rows=[]
    for r in roads:
        sl=next(x for x in r.findall('Presentation/RoadStopline') if x.findtext('Name','').startswith('sl_'))
        pts=[(float(x.findtext('X')),float(x.findtext('Y'))) for x in r.findall('Points/Point')]
        xy=(float(r.findtext('X','0')),float(r.findtext('Y','0')))
        # Four shipped arms are straight; for this drawing only use the first and second vertex anchors, not control handles.
        seg=[(xy[0]+pts[i][0],xy[1]+pts[i][1]) for i in [0,3]]
        fw=int(r.findtext('ForwardLanesCount'));bw=int(r.findtext('BackwardLanesCount'))
        isfw=sl.findtext('OnForwardSide')=='true'
        rows.append((sl.findtext('Name')[3:],seg,fw if isfw else bw,bw if isfw else fw))
    assert {n:(a,b) for n,s,a,b in rows}=={'north':(5,5),'south':(6,5),'east':(4,2),'west':(4,3)},rows
    a=Image.new('RGB',(1440,655),'#e8eeea');d=ImageDraw.Draw(a)
    for zz in range(0,706,30):d.line((zz,0,zz,655),fill='#d0dcd8')
    for zz in range(0,655,30):d.line((0,zz,706,zz),fill='#d0dcd8')
    d.rectangle((0,0,1440,68),fill=navy);txt(d,(30,23),'02  /  MODEL SECTION',23,'mono',rust);txt(d,(1409,24),'SHANGYUAN 155  /  PUBLIC MODEL',21,'mono',paper,'rt')
    XY=[p for n,s,_,_ in rows for p in s];xs,ys=zip(*XY);sc=min(534/(max(xs)-min(xs)),435/(max(ys)-min(ys)))
    def T(p):return (int(352+(p[0]-(max(xs)+min(xs))/2)*sc),int(344+(p[1]-(max(ys)+min(ys))/2)*sc))
    for n,s,fw,bw in rows:
        p,q=map(T,s);d.line((p,q),fill='#2e4857',width=13);d.line((p,q),fill='#cf692c',width=3)
        outer=max((p,q),key=lambda pt:(pt[0]-352)**2+(pt[1]-344)**2)
        d.ellipse((outer[0]-6,outer[1]-6,outer[0]+6,outer[1]+6),fill=navy)
    txt(d,(31,597),'ALP 原生坐标投影 · 示意线宽不代表道路宽度',23,'zhb',navy)
    d.line((705,68,705,655),fill=steel,width=2)
    txt(d,(748,111),'四臂车道配置',46,'zhb',navy);txt(d,(750,184),'按停止线所属道路侧区分进出方向',24,'zh','#405968')
    d.line((750,239,1389,239),fill=navy,width=2)
    for x,lab in [(752,'方向'),(1020,'进口'),(1243,'出口')]:txt(d,(x,258),lab,22,'zhb',navy)
    nums={n:(f,b) for n,s,f,b in rows}
    for i,(n,z) in enumerate([('north','北 / N'),('south','南 / S'),('east','东 / E'),('west','西 / W')]):
        y=322+69*i
        txt(d,(752,y),z,30,'zhb',navy);txt(d,(1035,y),str(nums[n][0]),33,'mono',navy);txt(d,(1255,y),str(nums[n][1]),33,'mono','#a3441a')
        d.line((750,y+43,1387,y+43),fill='#b4c2c0',width=1)
    return a
rows=list(csv.DictReader((R/csvp).read_text(encoding='utf-8-sig').splitlines()))
assert len(rows)==10 and set(r['time_s'] for r in rows)=={'2000'}
def chart():
    a=Image.new('RGB',(1440,585),paper);d=ImageDraw.Draw(a)
    d.rectangle((0,0,1440,79),fill=navy);txt(d,(32,24),'03   /   PAIRED RUNS',28,'mono',rust);txt(d,(1408,26),'T 型交叉口  ·  5 个种子  ·  2,000 秒',24,'zhb',paper,'rt')
    for off,key,cap,step,title,units in [(0,'mean_s',125,25,'已完成车辆平均系统时间','秒'),(714,'completed',800,200,'完成车辆数','辆')]:
        txt(d,(off+35,113),title,36,'zhb',navy);txt(d,(off+37,175),f'同一种子连线；圆 = 30/20，方 = 5/90（{units}）',20,'zh','#506477')
        x0=off+96;x1=off+662;y0=248
        T=lambda v: x0+v/cap*(x1-x0)
        for v in range(0,cap+1,step):
            x=T(v);d.line((x,y0-15,x,478),fill='#cbd6d6');txt(d,(x,497),str(v),20,'mono',navy,'mt')
        for i in range(1,6):
            rr={z['scheme']:float(z[key]) for z in rows if z['seed']==str(i)};u=T(rr['30/20']);v=T(rr['5/90']);y=y0+48*(i-1)
            txt(d,(off+31,y),'S'+str(i),20,'mono','#506477','lm');d.line((v,y,u,y),fill='#697f8c',width=3)
            d.ellipse((u-7,y-7,u+7,y+7),fill=navy);d.rectangle((v-7,y-7,v+7,y+7),fill='#b3591d')
        av=[mean(float(z[key]) for z in rows if z['scheme']==q) for q in ('30/20','5/90')]
        txt(d,(off+35,544),f'均值   {av[0]:.2f} → {av[1]:.2f} {units}',21,'zhb',navy)
    d.line((713,96,713,566),fill='#b4c4cb')
    return a
a,b,c,v=header(),header(True),modelplate(),chart()
if args.proof:
    I=Image.new('RGB',(980,1810),'#fff');d=ImageDraw.Draw(I)
    I.paste(a.resize((900,376),Image.Resampling.LANCZOS),(40,34))
    section(d,448,'复杂系统建模与分析');txt(d,(42,515),'从原生几何，到真实运行，再到成对核算。',25,'zh')
    I.paste(c.resize((900,409),Image.Resampling.LANCZOS),(40,602));section(d,1050,'配时的代价：完成量也变了')
    I.paste(v.resize((900,366),Image.Resampling.LANCZOS),(40,1130));section(d,1552,'运行、复算与数值实验');txt(d,(42,1642),'Schelling  ·  BP  ·  GA  ·  格子世界',25,'zh')
    args.proof.parent.mkdir(parents=True,exist_ok=True);I.save(args.proof)
else:
    O.mkdir(parents=True,exist_ok=True)
    for name,img in [('field-record-flyover',a),('field-record-mobile',b),('field-record-geometry',c),('field-record-paired',v)]:img.save(O/(name+'.png'),optimize=True)
