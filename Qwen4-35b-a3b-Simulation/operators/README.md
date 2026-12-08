# 逐层调用与 Top 15

[性能仿真](../性能仿真.md) · [场景 Top 15](top15_cases.csv) · [形状 Top 15](top15_shapes.csv) · [逐层统计](layers.csv) · [计算和带宽峰值](peaks.json)

50 个固定批次入选点对应 79 个去重形状，共 408,946 次模拟调用。点击场景查看 Top 15，再按执行顺序进入各形状查看每一层。完整明细下载后用 gzip 解压为 UTF-8 CSV。

## 读表

- P 合并该批请求从输入到首 token 的所有 chunk，D 取上下文中间步。各表按一个代表 rank 的模型调用统计。DP2 复用单副本明细。交替批次、泊松流量和历史池未另采算子报告。
- Top 15 按算子名及原始输入输出签名分组，按累计耗时排序。展示的形状省略非张量参数，外观相同的两行可能对应不同签名。×N 表示连续 N 个相同张量。未记录的形状或 dtype 留空或标为 —。
- region 0–39 为主干层，40 及之后为附加区域，outside 表示没有层标记。op_id 仅在当前形状内有效。层、算子组和形状使用各自的累计耗时作分母。占比按该组耗时除以当前报告总耗时计算。
- 分组专家算子可能只展示代表性输入张量，运算量和字节数使用展开后的专家统计。FP8 E4M3 按同卡画像中 E5M2 的 FP8 峰值折算。该映射只影响利用率展示。
- MFU 按可识别的矩阵运算量分精度除以对应峰值算力，累加理论时间，再除以模拟耗时。MBU 按 read_bytes、write_bytes、readwrite_bytes 三项之和除以峰值 HBM 带宽，再除以模拟耗时。含 H2D 的调用不计入 MBU 分子。聚合先累加分子和耗时，缺失贡献仍保留耗时。
- 两项均为仿真推算的百分数，CSV 中 25 表示 25%。无有效分子或耗时的字段为空，网页显示 —。这些指标不能替代设备计数器。服务侧等待、额外 DDR 传输不进入算子分母。

## 场景索引

| 资源 | 场景 | 模式 | 拓扑 | 每副本BS | 形状数 | 报告 |
|---|---|---|---|---|---|---|
| A3_dual | D1 | history | DP2 | 60 | 1 | [Top 15 与逐层调用](A3_dual-D1-history.md) |
| A3_dual | D1 | plain | TP2 | 26 | 1 | [Top 15 与逐层调用](A3_dual-D1-plain.md) |
| A3_dual | D2 | history | TP2 | 33 | 1 | [Top 15 与逐层调用](A3_dual-D2-history.md) |
| A3_dual | D2 | plain | TP2 | 21 | 1 | [Top 15 与逐层调用](A3_dual-D2-plain.md) |
| A3_dual | P1 | closed | DP2 | 2 | 1 | [Top 15 与逐层调用](A3_dual-P1-closed.md) |
| A3_dual | P1 | uniform | DP2 | 1 | 1 | [Top 15 与逐层调用](A3_dual-P1-uniform.md) |
| A3_dual | P2 | closed | DP2 | 1 | 4 | [Top 15 与逐层调用](A3_dual-P2-closed.md) |
| A3_dual | P2 | uniform | DP2 | 1 | 4 | [Top 15 与逐层调用](A3_dual-P2-uniform.md) |
| A3_dual | P3 | closed | DP2 | 8 | 1 | [Top 15 与逐层调用](A3_dual-P3-closed.md) |
| A3_dual | P3 | uniform | DP2 | 5 | 1 | [Top 15 与逐层调用](A3_dual-P3-uniform.md) |
| A3_single | D1 | history | A3_single | 61 | 1 | [Top 15 与逐层调用](A3_single-D1-history.md) |
| A3_single | D1 | plain | A3_single | 12 | 1 | [Top 15 与逐层调用](A3_single-D1-plain.md) |
| A3_single | D2 | history | A3_single | 13 | 1 | [Top 15 与逐层调用](A3_single-D2-history.md) |
| A3_single | D2 | plain | A3_single | 10 | 1 | [Top 15 与逐层调用](A3_single-D2-plain.md) |
| A3_single | P1 | closed | A3_single | 2 | 1 | [Top 15 与逐层调用](A3_single-P1-closed.md) |
| A3_single | P1 | uniform | A3_single | 1 | 1 | [Top 15 与逐层调用](A3_single-P1-uniform.md) |
| A3_single | P2 | closed | A3_single | 1 | 4 | [Top 15 与逐层调用](A3_single-P2-closed.md) |
| A3_single | P2 | uniform | A3_single | 1 | 4 | [Top 15 与逐层调用](A3_single-P2-uniform.md) |
| A3_single | P3 | closed | A3_single | 8 | 1 | [Top 15 与逐层调用](A3_single-P3-closed.md) |
| A3_single | P3 | uniform | A3_single | 5 | 1 | [Top 15 与逐层调用](A3_single-P3-uniform.md) |
| A5_950DT | D1 | history | A5_950DT | 159 | 1 | [Top 15 与逐层调用](A5_950DT-D1-history.md) |
| A5_950DT | D1 | plain | A5_950DT | 174 | 1 | [Top 15 与逐层调用](A5_950DT-D1-plain.md) |
| A5_950DT | D2 | history | A5_950DT | 24 | 1 | [Top 15 与逐层调用](A5_950DT-D2-history.md) |
| A5_950DT | D2 | plain | A5_950DT | 26 | 1 | [Top 15 与逐层调用](A5_950DT-D2-plain.md) |
| A5_950DT | P1 | closed | A5_950DT | 5 | 1 | [Top 15 与逐层调用](A5_950DT-P1-closed.md) |
| A5_950DT | P1 | uniform | A5_950DT | 3 | 1 | [Top 15 与逐层调用](A5_950DT-P1-uniform.md) |
| A5_950DT | P2 | closed | A5_950DT | 4 | 8 | [Top 15 与逐层调用](A5_950DT-P2-closed.md) |
| A5_950DT | P2 | uniform | A5_950DT | 3 | 8 | [Top 15 与逐层调用](A5_950DT-P2-uniform.md) |
| A5_950DT | P3 | closed | A5_950DT | 21 | 2 | [Top 15 与逐层调用](A5_950DT-P3-closed.md) |
| A5_950DT | P3 | uniform | A5_950DT | 14 | 1 | [Top 15 与逐层调用](A5_950DT-P3-uniform.md) |
| H20 | D1 | history | H20 | 114 | 1 | [Top 15 与逐层调用](H20-D1-history.md) |
| H20 | D1 | plain | H20 | 29 | 1 | [Top 15 与逐层调用](H20-D1-plain.md) |
| H20 | D2 | history | H20 | 19 | 1 | [Top 15 与逐层调用](H20-D2-history.md) |
| H20 | D2 | plain | H20 | 22 | 1 | [Top 15 与逐层调用](H20-D2-plain.md) |
| H20 | P1 | closed | H20 | 2 | 1 | [Top 15 与逐层调用](H20-P1-closed.md) |
| H20 | P1 | uniform | H20 | 1 | 1 | [Top 15 与逐层调用](H20-P1-uniform.md) |
| H20 | P2 | closed | H20 | 1 | 4 | [Top 15 与逐层调用](H20-P2-closed.md) |
| H20 | P2 | uniform | H20 | 1 | 4 | [Top 15 与逐层调用](H20-P2-uniform.md) |
| H20 | P3 | closed | H20 | 8 | 1 | [Top 15 与逐层调用](H20-P3-closed.md) |
| H20 | P3 | uniform | H20 | 6 | 1 | [Top 15 与逐层调用](H20-P3-uniform.md) |
| H200 | D1 | history | H200 | 231 | 1 | [Top 15 与逐层调用](H200-D1-history.md) |
| H200 | D1 | plain | H200 | 48 | 1 | [Top 15 与逐层调用](H200-D1-plain.md) |
| H200 | D2 | history | H200 | 35 | 1 | [Top 15 与逐层调用](H200-D2-history.md) |
| H200 | D2 | plain | H200 | 31 | 1 | [Top 15 与逐层调用](H200-D2-plain.md) |
| H200 | P1 | closed | H200 | 6 | 1 | [Top 15 与逐层调用](H200-P1-closed.md) |
| H200 | P1 | uniform | H200 | 4 | 1 | [Top 15 与逐层调用](H200-P1-uniform.md) |
| H200 | P2 | closed | H200 | 5 | 8 | [Top 15 与逐层调用](H200-P2-closed.md) |
| H200 | P2 | uniform | H200 | 4 | 8 | [Top 15 与逐层调用](H200-P2-uniform.md) |
| H200 | P3 | closed | H200 | 25 | 2 | [Top 15 与逐层调用](H200-P3-closed.md) |
| H200 | P3 | uniform | H200 | 17 | 2 | [Top 15 与逐层调用](H200-P3-uniform.md) |
