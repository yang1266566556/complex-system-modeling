library(ggplot2)
library(patchwork)
source('C:/Users/yang/.codex/skills/r-academic-plots/scripts/academic_plot_helpers.R', encoding='UTF-8')
# Visual reference: private Chapter_7/7.3.R (grouped distributions/classic axes),
# Chapter_7/7.1_7.2.R (grouped comparisons). No tests or example data reused.
args <- commandArgs(trailingOnly=TRUE)
base <- if(length(args)) args[1] else 'D:/yangz/大三上/虚实系统仿真与可视化/第三层次结果资料_20261103'
read <- function(n) read.csv(file.path(base,n),fileEncoding='UTF-8-BOM',check.names=FALSE)
tr <- read('trips_combined.csv'); sm <- read('summary_combined.csv')
cols <- c('基准'='#376795','候选复跑'='#B1615C')
tr$scheme <- factor(tr$scheme,levels=names(cols));sm$scheme <- factor(sm$scheme,levels=names(cols))
th <- theme_academic(base_size=11,base_family='SimSun') + theme(legend.position='bottom',legend.title=element_blank(),strip.text=element_text(size=11),plot.margin=margin(8,10,7,7))
export <- function(p,stem,title,h=105) {
 for (v in c('clean','annotated')) {
  pp <- if(inherits(p,'patchwork')) {
    if(v=='clean') p else p + plot_annotation(title=title,theme=theme(plot.title=element_text(family='SimSun',size=13,face='bold',hjust=0)))
  } else if(v=='clean') strip_figure_context(p) else add_figure_context(p,title,base_size=11)
  out <- file.path(base,'figures',paste0(stem,'-',v))
  save_academic_plot(pp,paste0(out,'.png'),width_mm=178,height_mm=h+ifelse(v=='annotated',12,0),dpi=360)
  ggsave(paste0(out,'.pdf'),pp,width=178,height=h+ifelse(v=='annotated',12,0),units='mm',device=cairo_pdf,family='SimSun')
 }
}
tr$weight <- 100/ave(tr$time_s,tr$scheme,FUN=length)
p <- ggplot(tr,aes(time_s,weight=weight,fill=scheme))+geom_histogram(binwidth=100,boundary=0,colour='white',linewidth=.15)+facet_wrap(~scheme,ncol=1)+scale_fill_manual(values=cols)+scale_x_continuous(breaks=seq(0,3600,600),limits=c(0,3600),expand=expansion(mult=c(0,.01)))+scale_y_continuous(expand=expansion(mult=c(0,.06)))+labs(x='完整旅程在系统时间 / s',y='组内相对频率 / %')+th+theme(legend.position='none')
export(p,'15_time_distribution','基准与候选复跑的完整旅程时间分布',125)
q <- sm[sm$metric %in% c('QueueMean','QueueMax'),]
q$arm <- factor(q$group,levels=rev(c('A_N','A_S','A_E','A_W','B_N','B_S','B_E','B_W','C_N','C_S','C_E','C_W')))
q$indicator <- factor(q$metric,levels=c('QueueMean','QueueMax'),labels=c('时间平均队列','最大队列'))
p <- ggplot(q,aes(value,arm,color=scheme))+geom_point(position=position_dodge(width=.5),size=2.2)+facet_wrap(~indicator,ncol=2)+scale_color_manual(values=cols)+scale_x_continuous(limits=c(0,110),breaks=c(0,25,50,75,100))+labs(x='排队车辆数 / 辆',y='路口与进口方向')+th
export(p,'16_queues','A、B、C各进口排队比较',125)
w <- sm[sm$metric %in% c('PedWait','BikeWait') & sm$group=='all',]
w$mode <- factor(w$metric,levels=c('PedWait','BikeWait'),labels=c('行人','自行车'))
bar <- function(field,ylab) ggplot(w,aes(mode,.data[[field]],fill=scheme))+geom_col(position=position_dodge(.7),width=.58)+geom_text(aes(label=if(field=='value')sprintf('%.1f',value) else n),position=position_dodge(.7),vjust=-.4,size=3.5,family='SimSun')+scale_fill_manual(values=cols)+scale_y_continuous(expand=expansion(mult=c(0,.15)))+labs(x='过街方式',y=ylab)+th
p <- (bar('value','已获放行样本平均等待 / s') | bar('n','完成等待统计的样本数 / 个'))+plot_layout(guides='collect') & theme(legend.position='bottom')
export(p,'17_slow_modes','慢行平均等待与样本量',100)
writeLines(capture.output(sessionInfo()),file.path(base,'code','R-sessionInfo.txt'))
