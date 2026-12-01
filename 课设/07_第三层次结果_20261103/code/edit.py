from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from copy import deepcopy as dc
from docx import Document
from docx.shared import Inches
import ast,json,hashlib,shutil
WORK=Path(__file__).parent
DATA=Path(r'D:\yangz\大三上\虚实系统仿真与可视化\第三层次结果资料_20261103')
SRC=DATA/'结果整合前原稿.docx'
with ZipFile(SRC) as z:parts={n:z.read(n) for n in z.namelist()}
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';M='http://schemas.openxmlformats.org/officeDocument/2006/math'
ns={'w':W,'m':M,'a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','wp':'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing','pic':'http://schemas.openxmlformats.org/drawingml/2006/picture'}
root=E.fromstring(parts['word/document.xml']);body=root.find('w:body',ns);old=list(body);new=[]
# Reuse only pure paragraph/table authoring helpers, never execute the earlier builder.
tree=ast.parse((WORK.parent/'third_section_20261103'/'revise.py').read_text(encoding='utf-8'))
helpers=ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ['q','txt','p','label','table']],type_ignores=[])
exec(compile(helpers,'helpers','exec'))
assert txt(old[135])=='第三层次 多交叉口交通系统拓展实验'
def page(e):
 pr=e.find('w:pPr',ns)
 if pr is None:pr=E.SubElement(e,q('w:pPr'))
 E.SubElement(pr,q('w:pageBreakBefore'))
def replace_text(e,s):
 e=dc(e)
 for x in list(e):
  if x.tag!=q('w:pPr'):e.remove(x)
 r=E.SubElement(e,q('w:r'));E.SubElement(r,q('w:t')).text=s
 return e
holder=Document();rels=E.fromstring(parts['word/_rels/document.xml.rels']);RNS='http://schemas.openxmlformats.org/package/2006/relationships'
image_n=0
maxid=max([int(x.get('id','0')) for x in root.findall('.//wp:docPr',ns)]+[0])
def image(path,width=5.9,break_before=False):
 global image_n
 image_n+=1
 pe=holder.add_paragraph();pe.add_run().add_picture(str(path),width=Inches(width));el=dc(pe._p)
 pr=el.find('w:pPr',ns)
 if pr is None:pr=E.Element(q('w:pPr'));el.insert(0,pr)
 for tag,val in [('jc','center'),('keepNext','1')]:E.SubElement(pr,q('w:'+tag),{q('w:val'):val})
 E.SubElement(pr,q('w:spacing'),{q('w:line'):'240',q('w:lineRule'):'auto',q('w:before'):'80',q('w:after'):'80'})
 E.SubElement(pr,q('w:ind'),{q('w:firstLine'):'0',q('w:firstLineChars'):'0'})
 if break_before:page(el)
 rid='rIdThirdResult'+str(image_n);target='media/third_result_'+str(image_n)+'.png'
 el.find('.//a:blip',ns).set(q('r:embed'),rid)
 el.find('.//wp:docPr',ns).set('id',str(maxid+image_n));el.find('.//wp:docPr',ns).set('descr',path.name)
 for x in el.findall('.//pic:cNvPr',ns):x.set('id',str(maxid+image_n))
 E.SubElement(rels,'{'+RNS+'}Relationship',Id=rid,Type=ns['r']+'/image',Target=target)
 parts['word/'+target]=path.read_bytes();new.append(el)
def fig(path,caption,width=5.9,break_before=False):image(path,width,break_before);p(caption,'15')
def section(s):label(s);page(new[-1])
for i in range(135,170):
 e=dc(old[i])
 if i in [145,150]:page(e)
 if i==168:e=replace_text(e,'本次Optimization固定搜索6次，每次1个重复，不启用并行评价；随机数发生器修正为new java.util.Random(1)，各次输出种子标签同为1。原设置在实验初始化阶段调用重复序号曾导致启动异常，修正后已生成6组实际评价记录。四变量共形成9600种离散组合，本次搜索仅为初步候选探索，不能据此证明全局最优。')
 new.append(e)
 if i==139:
  t=p('图11展示实际模型路网全景，图12展示立交与地面路口的三维运行状态。截图用于说明路网连接和车辆分布，不用于估计全程平均队长或判定无冲突。')
  fig(DATA/'screenshots'/'overview.png','图11 立交与A、B、C路口组成的路网全景',4.1)
  fig(DATA/'screenshots'/'three_d.png','图12 分层道路与地面交叉口的三维运行画面',5.9,True)
section('3. 优化搜索结果与候选复跑')
p('修正启动配置后，Optimization完成6次候选评价，结果文件按optimization_i1至optimization_i6保存，均采用种子1。表12列出四个控制变量及4200 s导出的目标快照。第二次评价得到本次搜索中的最低快照目标，对应A路口70/15 s、C路口40/60 s；该参数作为候选带回Simulation复跑。')
a=json.loads((DATA/'analysis.json').read_text(encoding='utf-8'))
rows=[['评价序号','A_NS / s','A_EW / s','C_NS / s','C_EW / s','目标快照']]
for r in a['search']:rows.append([r['iteration'],*[int(r[x]) for x in ['A_NS','A_EW','C_NS','C_EW']],f"{r['objective_4200']:.3f}"])
table('表12 六次实际优化评价的参数与目标快照',rows,[1050,1230,1230,1230,1230,1880])
p('注：目标快照单位为penalized_s，包含未完成车辆和路由失败惩罚。CSV评价序号为1—6，图13曲线横轴按0—5显示，六个点与六组记录按顺序对应。','14')
p('图13显示最佳目标值为345.739，当前值431.35对应最后一个候选，不能将当前参数误当最佳参数。界面只显示A路口两个参数，其中p-SN实际绑定greenA_NS；C路口40/60 s由第二次评价的metadata文件核验。最佳快照345.652与界面345.739的差异，应结合4200 s导出与4201 s评价的时点区别理解。')
fig(DATA/'screenshots'/'optimization.png','图13 Optimization六次评价结果与最佳候选显示',4.5)
p('候选复跑使用Simulation的固定种子1及实验参数覆盖值70、15、40、60，其他已核验设置保持一致。新输出仍使用baseline标签，但metadata中的greens与实验参数页均确认其为候选，本文按实际配时分类并保留原文件名，不将其混入基准。基准记录时间戳为1793700847892，候选复跑为1793702457932。')
p('候选复跑4200 s目标为351.010，而优化第二次评价同一时点目标为345.652，说明复跑并未精确重现搜索结果；两次完整旅程数量分别为2431和2482。该差异不能仅用4200与4201 s的快照差异解释，其具体原因尚待核查。后续方案比较使用独立保存的Simulation基准与候选复跑，不以优化内部样本替代复跑，也不声称精确复现或稳定最优。')
section('4. 基准与候选的运行指标比较')
p('两次Simulation均从0运行至4201 s，统计窗口为600—4200 s。本节以CSV为数值依据，图14保留用户提供的原生统计截图。每个方案只有一次运行，逐车样本用于描述本次旅程分布，不作为独立仿真重复；本节不进行显著性检验或给出运行间置信区间。')
b=a['runs']['基准'];c=a['runs']['候选复跑'];d=a['relative_change_percent']
defs=[('实际入网量 / 辆','entered',0),('窗口内离开量 / 辆','departed',0),('完整旅程样本数 / 辆','n',0),('汽车平均在系统时间 / s','car_mean',2),('公交平均在系统时间 / s','bus_mean',2),('合并平均在系统时间 / s','mean',2),('合并中位数 / s','median',2),('合并第90百分位数 / s','p90',2),('未完成车辆U / 辆','unfinished',0),('目标快照 / penalized_s','objective',3),('行人平均等待 / s','ped_wait',2),('自行车平均等待 / s','bike_wait',2)]
rows=[['指标','基准','候选复跑','变化 / %']]
for label_,key,dec in defs:rows.append([label_,f'{b[key]:.{dec}f}',f'{c[key]:.{dec}f}',f'{d[key]:+.2f}'])
table('表13 种子1下两方案的运行结果与相对变化',rows,[3000,1550,1650,1650])
p('注：变化为（候选复跑−基准）/基准×100%。入网量、离开量与完整旅程的纳入条件不同，不能互换。汽车样本量分别为2347和2423，公交为7和8；路由失败及负延误异常诊断两方案均为0。','14')
p('表13显示，候选完整旅程合并均值由353.10 s降至305.57 s，下降13.46%；其中汽车与公交均值分别下降13.44%和20.21%，公交样本较少，结论仅限本次运行。目标快照降低14.19%，未完成车辆由540辆降为434辆。与此同时，实际入网减少29辆，窗口内离开量仅增加5辆（0.19%），不能据此概括为通行能力大幅提高。')
section('原生运行结果记录')
image(DATA/'screenshots'/'baseline_stats.png',5.9)
p('（a）基准配时：A为50/30 s，C为25/35 s','15')
image(DATA/'screenshots'/'candidate_stats.png',5.9)
p('（b）候选配时：A为70/15 s，C为40/60 s','15')
p('图14 两方案在4201 s的统计面板与TimeInSystem直方图','15')
p('图14中的“网内”为4201 s时全部在网机动车数量，基准539辆、候选437辆；表13的U为4200 s快照中正式窗口入网且未完成的车辆，分别为540和434辆。时点与入网筛选均不同，不应将这两组数字当作同一指标。截图中的排队均值与CSV可相互核验。','14')
section('5. 旅程时间分布与路口排队')
fig(DATA/'figures'/'15_time_distribution-clean.png','图15 完整旅程在系统时间的相对频率分布（R绘制）',5.9)
p('图15将汽车与公交完整旅程合并，采用相同100 s组距、相同坐标范围，并在各方案内部归一化为相对频率；样本数分别为2354和2431。两组分布均有明显右尾，中位数仅由81.74 s降至80.33 s，而第90百分位数由1217.16 s降至946.34 s，下降22.25%。均值下降与较长旅程时间分布变化相伴，并不表示每辆车或每个方向均获改善。')
p('分位数按逐车数据线性插值计算。两方案已完成旅程的车辆构成不同，且未完成者的完整旅行时间不在直方图中，因此图15描述的是完成样本分布；不能把未离开车辆视为不存在，也不能从一次运行推断长期稳定性。')
fig(DATA/'figures'/'16_queues-clean.png','图16 A、B、C各进口的时间平均队列与最大队列（R绘制）',5.9,True)
p('图16取summary中按1 s累计的时间平均队列与最大队列，不用每5 s导出的离散队列点代替精确累计值。A_N平均排队由41.80降至35.03辆，但最大值仍为101辆；A_W由32.62升至50.92辆，A_E由22.78升至32.69辆。A路口南北进口平均排队改善与东西进口恶化并存，不能只展示受益方向。')
p('C_W平均排队由4.42降至1.85辆，C_N却由3.70升至7.27辆，最大值由14升至24辆；B_E平均排队由7.47升至10.17辆。虽然B路口控制参数未参与优化，其运行仍可能受到相邻道路车辆传播的影响；当前对照同时改变四个参数，不能据此分离单个参数的因果贡献。')
section('6. 慢行代价与综合评价')
fig(DATA/'figures'/'17_slow_modes-clean.png','图17 慢行已获放行样本的平均等待与样本量（R绘制）',5.9)
p('图17显示，行人平均等待由139.14 s增加至231.46 s，上升66.35%；自行车由251.16 s增加至328.02 s，上升30.60%。相应已完成等待统计的样本数分别由1123降至1014、由243降至160。两类统计均不包含尚未获放行者，样本量减少与等待增加应一并报告，不将已完成等待均值解释为全体慢行参与者的平均体验。')
p('本次候选在机动车完整旅程均值和未完成比例方面优于基准，但伴随部分进口排队及慢行等待恶化。该取舍与目标函数未纳入慢行等待及分进口公平性约束相符；额外清空等待、周期改变及车辆传播等具体作用尚不能从本次两组运行中独立识别。因此，应将70/15/40/60 s称为本次搜索得到的机动车目标候选，不认定为综合最优配时。')
p('模型需求尚未现场标定，车源外受阻需求未独立统计，公交乘客过程及完整骑行网络未建模。后续若继续优化，应先核查同种子搜索与复跑差异，再增加重复运行，并在明确可接受阈值后加入各进口队列、慢行等待和通行量约束。本次不臆定这些阈值，也不使用未经运行的数据证明约束有效。')
p('本部分使用基准1组、候选复跑1组及优化6组真实记录。R图、处理代码、原始CSV和截图保存在“第三层次结果资料_20261103”目录，保留原文件名及校验记录。时间序列截图因只显示末段数据而作为原始附件存档，正式比较采用完整输出；截图、表格及R图均按各自统计时点与样本口径引用。','14')
for x in list(body)[135:]:body.remove(x)
for x in new:body.append(x)
body.append(dc(old[-1]))
assert all(E.tostring(body[i])==E.tostring(old[i]) for i in range(135))
parts['word/document.xml']=E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
parts['word/_rels/document.xml.rels']=E.tostring(rels,encoding='UTF-8',xml_declaration=True,standalone=True)
out=WORK/'待验证报告.docx'
with ZipFile(out,'w',ZIP_DEFLATED) as z:
 for name,data in parts.items():z.writestr(name,data)
for f in ['edit.py','prepare.py','plots.R']:shutil.copy2(WORK/f,DATA/'code'/f)
(DATA/'code'/'运行绘图.ps1').write_text("$env:LC_ALL='English_United States.utf8'\n$env:LANG='English_United States.utf8'\n& 'D:\\R\\R-4.6.0\\bin\\Rscript.exe' --encoding=UTF-8 (Join-Path $PSScriptRoot 'plots.R') (Split-Path $PSScriptRoot -Parent)\n",encoding='utf-8-sig')
print(out);print('images',image_n,'source_sha256',hashlib.sha256(SRC.read_bytes()).hexdigest())
