# 逐层算子分析

| 回放 | 逐层耗时与 Top 15 | 逐次调用、shape 和 dtype |
|---|---|---|
|A3-P1-4card-replay|[报告](A3-P1-4card-replay.md)|[CSV.gz](A3-P1-4card-replay.calls.csv.gz)|
|A5-P1-4card-replay|[报告](A5-P1-4card-replay.md)|[CSV.gz](A5-P1-4card-replay.calls.csv.gz)|
|H20-D1-4card-MTP3-c172|[报告](H20-D1-4card-MTP3-c172.md)|[CSV.gz](H20-D1-4card-MTP3-c172.calls.csv.gz)|
|H20-P1-4card-replay|[报告](H20-P1-4card-replay.md)|[CSV.gz](H20-P1-4card-replay.calls.csv.gz)|
|H200-P1-4card-replay|[报告](H200-P1-4card-replay.md)|[CSV.gz](H200-P1-4card-replay.calls.csv.gz)|

报告包含 48 层、输入准备和输出/MTP 尾段。每层和全模型均列出按耗时排序的 Top 15。各层边界按 HC 调用与相邻归一化算子定位，并核对每层包含一个 GDN 或 QSA。CSV 保留全局调用顺序和计时，PLE 保留在实际所在区间。

MFU 用各 dtype 的矩阵计算量除以设备对应峰值，求和后除以累计事件时长。MBU 用 HBM 读写字节除以峰值带宽和累计事件时长。分母为事件时长之和，包含通信事件。表中为仿真指标，破折号表示无可用计数或时长。NVIDIA C4/Indexer C8 的形状与 dtype 保留 BF16 底图。QSA 相关流量在仿真耗时中另有折算，CSV 的 MBU 使用轨迹导出的算子字节计数。

P1 四个平台是固定配置回放。H200 P1 回放为 TP1/PP1/DP4，最终寻优点使用 PP2。H20 D1 是四卡 MTP3 并发 172 的达标点。当前归档尚缺 P2、P3、D2 和其余规模的最终最优点逐算子轨迹。
