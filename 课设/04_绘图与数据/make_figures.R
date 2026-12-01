#!/usr/bin/env Rscript
# 从任意目录运行：Rscript --encoding=UTF-8 make_figures.R
# 依赖现有 ggplot2 / ragg；不会安装软件，不修改 AnyLogic 模型。
if (.Platform$OS.type=='windows') try(Sys.setlocale('LC_ALL','Chinese (Simplified)_China.utf8'),silent=TRUE)
args <- commandArgs(FALSE)
script <- sub('^--file=', '', args[grepl('^--file=', args)])
base <- if(length(script)) dirname(normalizePath(script)) else getwd()
setwd(base)
library(ggplot2)
source('C:/Users/yang/.codex/skills/r-academic-plots/scripts/academic_plot_helpers.R', encoding='UTF-8')
dir.create('figures', showWarnings=FALSE)
font <- 'SimSun'
colors <- c('#376795','#B1615C','#528FAD')
th <- theme_academic(base_size=11, base_family=font) + theme(legend.position='bottom',plot.margin=margin(10,16,8,10))
savepair <- function(p, name, title, subtitle=NULL, w=170, h=95) {
  clean <- strip_figure_context(p)
  annotated <- add_figure_context(p,title,subtitle,base_size=11)
  for (kind in c('clean','annotated')) {
    q <- if(kind=='clean') clean else annotated
    hh <- h+if(kind=='annotated') 15 else 0
    path <- file.path('figures',paste0(name,'-',kind))
    ggsave(paste0(path,'.png'),q,width=w,height=hh,units='mm',dpi=320,device=ragg::agg_png,bg='white')
    ggsave(paste0(path,'.pdf'),q,width=w,height=hh,units='mm',device=cairo_pdf,family=font,bg='white')
  }
}

# 参数图：由配时直接计算，不属于仿真结果。
phase <- data.frame(scheme=rep(c('30/20 基准方案','5/90 历史候选'),each=2),
                   phase=rep(c('南北放行','东向放行'),2),duration=c(30,20,5,90),
                   start=c(0,30,0,5),end=c(30,50,5,95))
phase$scheme <- factor(phase$scheme,levels=rev(unique(phase$scheme)))
p <- ggplot(phase,aes(y=scheme))+geom_segment(aes(x=start,xend=end,yend=scheme,color=phase),linewidth=15,lineend='butt')+
  geom_text(aes(x=(start+end)/2,label=duration),family=font,color='white',size=4)+
  scale_color_manual(values=c('南北放行'=colors[1],'东向放行'=colors[2]))+
  scale_x_continuous(breaks=seq(0,100,10),limits=c(0,100),expand=expansion(mult=c(0,.01)))+
  labs(x='单周期时间 / s',y=NULL,color=NULL)+th+theme(axis.line.y=element_blank(),axis.ticks.y=element_blank())
savepair(p,'01_signal','信号配时参数比较','数值为阶段时长；30/20 是当前模型默认设置',h=65)

# 理论三角分布：AnyLogic 参数顺序 min,max,mode；停车的单位为分钟。
tri_pdf <- function(x,a,b,m) ifelse(x<a|x>b,0,ifelse(x<=m,2*(x-a)/((b-a)*(m-a)),2*(b-x)/((b-a)*(b-m))))
park <- data.frame(x=seq(5,45,length.out=401),type='停车时长 / min')
park$density <- tri_pdf(park$x,5,45,15)
bus <- data.frame(x=seq(15,90,length.out=401),type='公交停站 / s')
bus$density <- tri_pdf(bus$x,15,90,30)
theory <- rbind(park,bus)
marks <- data.frame(x=c(15,30),type=c('停车时长 / min','公交停站 / s'),label=c('众数 15 min','众数 30 s'))
p <- ggplot(theory,aes(x,density,color=type,fill=type))+geom_area(alpha=.13,position='identity')+geom_line(linewidth=.7)+
  geom_vline(data=marks,aes(xintercept=x),linetype=3,linewidth=.4,color='grey40')+
  facet_wrap(~type,scales='free',nrow=1)+scale_color_manual(values=colors[1:2])+scale_fill_manual(values=colors[1:2])+
  labs(x='时长（单位见分面）',y='概率密度')+th+theme(legend.position='none')
savepair(p,'02_delay_parameters','停车与公交停站的理论分布','由最新模型参数计算，不是车辆实测时长分布',h=87)

# 仅使用2026-10-11历史聊天中的运行记录，未验证对应最新模型。
historical <- data.frame(scheme=c('30/20','5/90'),time_s=c(2003,NA),time_note=c('2003 s','约2000 s，用户确认差异不超过5 s'),
                        completed=c(662,458),mean_s=c(110.761,78.253),model_version='历史版本未核实',source='2026-10-11聊天运行记录')
write.csv(historical,'historical_records.csv',row.names=FALSE,fileEncoding='UTF-8')
h <- rbind(data.frame(scheme=historical$scheme,metric='已离开车辆平均在系统时间 / s',value=historical$mean_s),
           data.frame(scheme=historical$scheme,metric='完成通行车辆数 / 辆',value=historical$completed))
h$scheme <- factor(h$scheme,levels=c('30/20','5/90'))
h$label <- ifelse(h$metric=='完成通行车辆数 / 辆',as.character(h$value),sprintf('%.3f',h$value))
p <- ggplot(h,aes(scheme,value,fill=scheme))+geom_col(width=.55)+geom_text(aes(label=label),vjust=-.5,family=font,size=4)+
  facet_wrap(~metric,scales='free_y',nrow=1)+scale_y_continuous(expand=expansion(mult=c(0,.2)))+
  scale_fill_manual(values=colors[1:2])+labs(x='配时方案',y=NULL)+th+theme(legend.position='none')
savepair(p,'03_historical','历史单次运行的双指标比较','旧记录仅供探索；不代表10月14日保存版本的验证结果',h=90)

# 读取真实补充数据。空模板不会生成虚假的收敛曲线或误差线。
runs <- read.csv('replicate_runs.csv',na.strings=c('','NA'),check.names=FALSE)
valid <- runs[complete.cases(runs[,c('scheme','seed','completed','mean_s','time_s')]),]
if(nrow(valid)) {
  if(any(valid$time_s!=2000)) stop('重复实验应统一time_s=2000；请先核对数据。')
  if(any(valid$completed<=0|valid$mean_s<0)) stop('completed须大于0，mean_s不能为负。')
  long <- rbind(data.frame(scheme=valid$scheme,seed=valid$seed,metric='平均在系统时间 / s',value=valid$mean_s),
                data.frame(scheme=valid$scheme,seed=valid$seed,metric='完成通行车辆数 / 辆',value=valid$completed))
  p <- ggplot(long,aes(scheme,value))+geom_point(position=position_jitter(width=.08,seed=1),color=colors[1],size=2)+
    stat_summary(fun=mean,geom='point',shape=18,size=3,color=colors[2])+facet_wrap(~metric,scales='free_y')+labs(x='方案',y=NULL)+th
  savepair(p,'04_replicates','统一2000秒重复实验比较','圆点为各随机种子的运行结果，菱形为方案均值')
  summary <- do.call(rbind,lapply(split(valid,valid$scheme),function(d)data.frame(scheme=d$scheme[1],n=nrow(d),
    mean_time=mean(d$mean_s),sd_time=if(nrow(d)>1)sd(d$mean_s) else NA,
    mean_completed=mean(d$completed),sd_completed=if(nrow(d)>1)sd(d$completed) else NA)))
  write.csv(summary,'replicate_summary.csv',row.names=FALSE,fileEncoding='UTF-8')
} else message('重复实验数据为空：跳过结果图。')
trace <- read.csv('optimization_trace.csv',na.strings=c('','NA'))
trace <- trace[complete.cases(trace[,c('iteration','current_s','best_s')]),]
if(nrow(trace)) {
 trace <- trace[order(trace$iteration),]
 if(any(diff(trace$best_s)>1e-7)) stop('最小化问题的历史最佳值不能上升，请检查数据。')
 long <- rbind(data.frame(iteration=trace$iteration,value=trace$current_s,series='本次目标值'),data.frame(iteration=trace$iteration,value=trace$best_s,series='历史最佳值'))
 p <- ggplot(long,aes(iteration,value,color=series))+geom_line(linewidth=.65)+scale_color_manual(values=colors[1:2])+labs(x='迭代次数',y='平均在系统时间 / s',color=NULL)+th
 savepair(p,'05_optimization','优化迭代过程','仅绘制实际导出的迭代记录')
} else message('优化过程数据为空：跳过收敛曲线。')
vehicles <- read.csv('vehicle_times.csv',na.strings=c('','NA'))
vehicles <- vehicles[complete.cases(vehicles[,c('scheme','time_in_system_s')]),]
if(nrow(vehicles)) {
 if(any(vehicles$time_in_system_s<0)) stop('在系统时间不能为负。')
 p <- ggplot(vehicles,aes(time_in_system_s))+geom_histogram(bins=25,fill=colors[1],color='white',linewidth=.2)+facet_wrap(~scheme)+labs(x='车辆在系统时间 / s',y='车辆数')+th
 savepair(p,'06_histogram','车辆在系统时间分布','完整保留长尾；直方图需要逐车原始数据')
} else message('逐车数据为空：跳过直方图。')
message('绘图完成：figures/（clean为正文版，annotated为说明版）。')
