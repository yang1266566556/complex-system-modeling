if (.Platform$OS.type=='windows') try(Sys.setlocale('LC_ALL','Chinese (Simplified)_China.utf8'),silent=TRUE)
library(ggplot2)
source('C:/Users/yang/.codex/skills/r-academic-plots/scripts/academic_plot_helpers.R',encoding='UTF-8')
# 沿用用户图表库柱状图的零基线和直接数值标注；输入为用户截图人工核对值。
# 不从截图均值反推车辆样本，不估计误差线，不安装任何包。
dir.create('figures',showWarnings=FALSE)
runs <- read.csv('current_runs.csv',check.names=FALSE,fileEncoding='UTF-8')
stopifnot(nrow(runs)==2, all(runs$time_s==2000), all(runs$seed==1), all(runs$completed==runs$sample_count))
stopifnot(all(runs$source_N+runs$source_S+runs$source_E+runs$source_bus-runs$completed==runs$remaining))
font <- 'SimSun'
cols <- c('30/20'='#376795','5/90'='#B1615C')
th <- theme_academic(base_size=11,base_family=font)+theme(legend.position='bottom',plot.margin=margin(10,12,8,10))
savepair <- function(p,name,title,subtitle,w=170,h=90) {
 for(kind in c('clean','annotated')) {
  q <- if(kind=='clean') strip_figure_context(p) else add_figure_context(p,title,subtitle,base_size=10)
  height <- h+if(kind=='annotated') 16 else 0
  ggsave(file.path('figures',paste0(name,'-',kind,'.png')),q,width=w,height=height,units='mm',dpi=360,device=ragg::agg_png,bg='white')
  ggsave(file.path('figures',paste0(name,'-',kind,'.pdf')),q,width=w,height=height,units='mm',device=cairo_pdf,family=font,bg='white')
 }
}
phase <- data.frame(scheme=rep(c('30/20 基准方案','5/90 优化候选'),each=2),phase=rep(c('南北放行','东向放行'),2),duration=c(30,20,5,90),start=c(0,30,0,5),end=c(30,50,5,95))
phase$scheme <- factor(phase$scheme,levels=rev(unique(phase$scheme)))
p <- ggplot(phase,aes(y=scheme))+geom_segment(aes(x=start,xend=end,yend=scheme,color=phase),linewidth=14,lineend='butt')+
 geom_text(aes(x=(start+end)/2,label=duration),family=font,color='white',size=4)+
 scale_color_manual(values=c('南北放行'='#376795','东向放行'='#B1615C'))+
 scale_x_continuous(breaks=seq(0,100,10),limits=c(0,100),expand=expansion(mult=c(0,.01)))+
 labs(x='单周期时间 / s',y=NULL,color=NULL)+th+theme(axis.line.y=element_blank(),axis.ticks.y=element_blank())
savepair(p,'03_signal','基准方案与本次优化候选的配时','参数值来自本次运行截图；阶段时长之和为周期',h=65)
long <- rbind(data.frame(scheme=runs$scheme,metric='已离开车辆平均在系统时间 / s',value=runs$mean_s,label=c('110.76','78.364')),
              data.frame(scheme=runs$scheme,metric='完成通行车辆数 / 辆',value=runs$completed,label=as.character(runs$completed)))
long$scheme <- factor(long$scheme,levels=c('30/20','5/90'))
p <- ggplot(long,aes(scheme,value,fill=scheme))+geom_col(width=.55)+geom_text(aes(label=label),vjust=-.45,family=font,size=4)+
 facet_wrap(~metric,scales='free_y',nrow=1)+scale_y_continuous(expand=expansion(mult=c(0,.18)))+
 scale_fill_manual(values=cols)+labs(x='配时方案',y=NULL)+th+theme(legend.position='none')
savepair(p,'09_results','本次单次运行的双指标比较','两组均为 0—2000 s、固定种子 1；不含重复实验误差区间')
sources <- do.call(rbind,lapply(seq_len(nrow(runs)),function(i) data.frame(scheme=runs$scheme[i],origin=c('北侧普通车','南侧普通车','东侧普通车','公交车'),count=as.numeric(runs[i,c('source_N','source_S','source_E','source_bus')]))))
sources$scheme<-factor(sources$scheme,levels=c('30/20','5/90'))
sources$origin<-factor(sources$origin,levels=c('北侧普通车','南侧普通车','东侧普通车','公交车'))
p <- ggplot(sources,aes(origin,count,fill=scheme))+geom_col(position=position_dodge(width=.75),width=.65)+
 geom_text(aes(label=count),position=position_dodge(width=.75),vjust=-.35,family=font,size=3.8)+
 scale_y_continuous(expand=expansion(mult=c(0,.13)))+scale_fill_manual(values=cols)+
 labs(x=NULL,y='车辆源累计输出 / 辆',fill='配时方案')+th
savepair(p,'10_sources','车辆源累计输出构成','计数来自四个 Source 的输出端；不是按进口分类的完成通行量',h=85)
calculations <- data.frame(metric=c('mean_time_s','completed','total_source_output','remaining'),
 baseline=c(runs$mean_s[1],runs$completed[1],sum(runs[1,c('source_N','source_S','source_E','source_bus')]),runs$remaining[1]),
 candidate=c(runs$mean_s[2],runs$completed[2],sum(runs[2,c('source_N','source_S','source_E','source_bus')]),runs$remaining[2]))
calculations$difference<-calculations$candidate-calculations$baseline
calculations$reduction_pct<-(calculations$baseline-calculations$candidate)/calculations$baseline*100
write.csv(calculations,'comparison_calculations.csv',row.names=FALSE,fileEncoding='UTF-8')
print(calculations)
