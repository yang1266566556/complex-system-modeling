if (.Platform$OS.type=='windows') try(Sys.setlocale('LC_ALL','Chinese (Simplified)_China.utf8'),silent=TRUE)
library(ggplot2)
source('C:/Users/yang/.codex/skills/r-academic-plots/scripts/academic_plot_helpers.R',encoding='UTF-8')
# Reuse the private chapter7 line example's explicit grouping/layers; no source data or installation code.
# Run-level summaries only. No reconstruction of individual vehicles, no hypothesis tests.
r <- read.csv('replicate_runs.csv',fileEncoding='UTF-8-BOM',check.names=FALSE)
stopifnot(nrow(r)==10,all(r$time_s==2000),all(r$sample_count==r$completed),!anyDuplicated(r[c('scheme','seed')]))
stopifnot(all(rowSums(r[c('source_N','source_S','source_E','source_bus')])-r$completed==r$remaining))
r$scheme <- factor(r$scheme,levels=c('30/20','5/90'))
b <- r[r$scheme=='30/20',]; o <- r[r$scheme=='5/90',]
b <- b[order(b$seed),]; o <- o[order(o$seed),]; stopifnot(all(b$seed==o$seed))
paired <- data.frame(seed=b$seed,baseline_mean_s=b$mean_s,candidate_mean_s=o$mean_s,
  difference_mean_s=o$mean_s-b$mean_s,reduction_mean_pct=(b$mean_s-o$mean_s)/b$mean_s*100,
  baseline_completed=b$completed,candidate_completed=o$completed,
  difference_completed=o$completed-b$completed,reduction_completed_pct=(b$completed-o$completed)/b$completed*100)
write.csv(paired,'paired_comparisons.csv',row.names=FALSE,fileEncoding='UTF-8')
metrics <- c('mean_s','completed','source_N','source_S','source_E','source_bus','remaining')
summary <- do.call(rbind,lapply(levels(r$scheme),function(s) do.call(rbind,lapply(metrics,function(m) {
  v=r[r$scheme==s,m];data.frame(scheme=s,metric=m,n=length(v),mean=mean(v),sd=sd(v),min=min(v),max=max(v))
}))))
write.csv(summary,'replicate_summary.csv',row.names=FALSE,fileEncoding='UTF-8')
compare <- do.call(rbind,lapply(list(1:5,2:5),function(seeds) do.call(rbind,lapply(c('mean_s','completed'),function(m){
  vb=b[b$seed %in% seeds,m];vo=o[o$seed %in% seeds,m]
  data.frame(seeds=paste(seeds,collapse=','),metric=m,n=length(seeds),baseline_mean=mean(vb),baseline_sd=sd(vb),
  candidate_mean=mean(vo),candidate_sd=sd(vo),paired_difference_mean=mean(vo-vb),paired_difference_sd=sd(vo-vb),
  reduction_of_means_pct=(mean(vb)-mean(vo))/mean(vb)*100)
}))))
write.csv(compare,'replicate_comparison_summary.csv',row.names=FALSE,fileEncoding='UTF-8')
font='SimSun';cols=c('30/20'='#376795','5/90'='#B1615C')
th=theme_academic(base_size=11,base_family=font)+theme(legend.position='bottom',plot.margin=margin(10,12,8,10))
savepair=function(p,name,title,subtitle,w=170,h=90){
  for(kind in c('clean','annotated')){
    q=if(kind=='clean') strip_figure_context(p) else add_figure_context(p,title,subtitle,base_size=10)
    height=h+if(kind=='annotated') 16 else 0
    ggsave(file.path('figures',paste0(name,'-',kind,'.png')),q,width=w,height=height,units='mm',dpi=360,device=ragg::agg_png,bg='white')
    ggsave(file.path('figures',paste0(name,'-',kind,'.pdf')),q,width=w,height=height,units='mm',device=cairo_pdf,family=font,bg='white')
  }
}
long=rbind(data.frame(seed=r$seed,scheme=r$scheme,metric='已离开车辆平均在系统时间 / s',value=r$mean_s),
           data.frame(seed=r$seed,scheme=r$scheme,metric='完成通行车辆数 / 辆',value=r$completed))
long$x=long$seed+ifelse(long$scheme=='30/20',-.14,.14)
long$label=ifelse(long$metric=='完成通行车辆数 / 辆',sprintf('%.0f',long$value),sprintf('%.2f',long$value))
p=ggplot(long,aes(x,value))+geom_line(aes(group=seed),color='#B9B9B9',linewidth=.55)+
  geom_point(aes(color=scheme,shape=scheme),size=2.5)+
  geom_text(aes(label=label,vjust=ifelse(scheme=='30/20',-1,1.8)),family=font,size=3.0)+
  facet_wrap(~metric,scales='free_y',nrow=1)+scale_color_manual(values=cols)+scale_shape_manual(values=c(16,17))+
  scale_x_continuous(breaks=1:5,limits=c(.5,5.5))+scale_y_continuous(expand=expansion(mult=c(.18,.18)))+
  labs(x='随机种子',y=NULL,color='配时方案',shape='配时方案')+th
savepair(p,'11_replicate_results','五个种子的双指标配对比较','每点代表一次 2000 s 运行；灰线连接同一种子的两方案',h=92)
sources=do.call(rbind,lapply(seq_len(nrow(r)),function(i) data.frame(seed=r$seed[i],scheme=r$scheme[i],
  origin=c('北侧普通车','南侧普通车','东侧普通车','公交车'),count=as.numeric(r[i,c('source_N','source_S','source_E','source_bus')]))))
sources$origin=factor(sources$origin,levels=c('北侧普通车','南侧普通车','东侧普通车','公交车'))
sources$scheme=factor(sources$scheme,levels=levels(r$scheme))
sources$x=as.numeric(sources$scheme)+(sources$seed-3)*.055
sm=aggregate(count~scheme+origin,sources,mean)
p=ggplot(sources,aes(x,count,color=scheme))+geom_point(size=2,alpha=.85)+
  geom_point(data=sm,aes(x=as.numeric(scheme)),shape=95,size=10)+
  facet_wrap(~origin,scales='free_y',nrow=1)+scale_x_continuous(breaks=1:2,labels=levels(r$scheme),limits=c(.65,2.35))+
  scale_y_continuous(limits=c(0,NA),expand=expansion(mult=c(0,.12)))+scale_color_manual(values=cols)+
  labs(x='配时方案',y='车辆源累计输出 / 辆')+th+theme(legend.position='none')
savepair(p,'12_replicate_sources','五个种子的车辆源累计输出','每点为一次运行，短横线为五次均值；分面纵轴范围不同，计数不等于分进口完成量',h=84)
print(compare,digits=7)
print(paired,digits=7)
