# README figure: paired T-junction runs. Run from the repository root.
# Only outputs the derived plot; the input CSV is not modified.
args <- commandArgs(trailingOnly = TRUE)
out <- if (length(args)) args[[1]] else "docs/media/readme-paired-runs.png"
library(ggplot2)
input <- file.path("\u8bfe\u8bbe", "05_\u62a5\u544a\u4fee\u8ba2_20261102", "replicate_runs.csv")
raw <- readr::read_csv(input, locale=readr::locale(encoding="UTF-8"), show_col_types=FALSE)
stopifnot(!nrow(readr::problems(raw)))
stopifnot(nrow(raw) == 10L, all(raw$time_s == 2000),
          all(raw$sample_count == raw$completed),
          all(sort(unique(raw$seed)) == 1:5),
          all(table(raw$seed,raw$scheme)==1L),
          setequal(raw$scheme,c("30/20","5/90")),
          all(is.finite(raw$mean_s)),all(is.finite(raw$completed)))
raw$x <- match(raw$scheme,c("30/20","5/90"))
metrics <- c("Mean time of completed trips (s)", "Vehicles completed (count)")
time <- data.frame(x=raw$x,seed=raw$seed,value=raw$mean_s,metric=metrics[1])
count <- data.frame(x=raw$x,seed=raw$seed,value=raw$completed,metric=metrics[2])
data <- rbind(time,count)
data$metric <- factor(data$metric,levels=metrics)
avg <- aggregate(value~x+metric,data,mean)
avg$label <- sprintf("%.1f",avg$value)
p <- ggplot(data,aes(x,value)) +
  geom_line(aes(group=seed),color="#8198a9",linewidth=.55) +
  geom_point(color="#8198a9",size=2.5) +
  geom_line(data=avg,aes(group=1),color="#17645d",linewidth=1.5) +
  geom_point(data=avg,color="#17645d",size=4) +
  geom_text(data=avg,aes(label=label),nudge_x=.12,color="#123a37",
            fontface="bold",size=5,hjust=0) +
  facet_wrap(vars(metric),ncol=1,scales="free_y") +
  scale_x_continuous(breaks=1:2,labels=c("30/20  Baseline","5/90  Candidate"),
                     limits=c(.76,2.48),expand=c(0,0)) +
  scale_y_continuous(expand=expansion(mult=c(.11,.17))) +
  labs(x=NULL,y=NULL) +
  theme_minimal(base_size=14,base_family="sans") +
  theme(plot.background=element_rect(fill="#fff",color=NA),
        strip.text=element_text(face="bold",hjust=0,size=16,color="#11273d"),
        axis.text=element_text(color="#20374b"),panel.grid.minor=element_blank(),
        panel.grid.major.x=element_blank(),panel.grid.major.y=element_line(color="#dce6ee"),
        panel.spacing.y=grid::unit(1.0,"lines"), plot.margin=margin(12,18,9,12))
ggsave(out,plot=p,width=6.5,height=5.2,dpi=300,bg="white")
