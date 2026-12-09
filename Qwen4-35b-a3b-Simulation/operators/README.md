# 分层算子

每种硬件、每种输入场景仅展示原固定批次搜索中达标且 TPS 最高的一点。P 比较均匀和满载，D 比较无 MTP 和 MTP3。不同到达方式的结果不能作为同一服务承诺。

[部署校准](../部署校准.md) · [完整对比](../性能仿真.md) · [峰值参数](peaks.json)

P 累加全部分块，D 取中间步。耗时按代表 rank 的事件求和，不等于请求时延。层号从 1 开始。明细包按分块保留逐次调用、shape、dtype 和利用率。

|硬件|场景|模式|拓扑|每副本 BS|TPS|
|---|---|---|---|---:|---:|
|A3_dual|[D1](A3_dual-D1-history.md)|MTP3|DP2|60|6,032.5|
|A3_dual|[D2](A3_dual-D2-history.md)|MTP3|TP2|33|2,476.8|
|A3_dual|[P1](A3_dual-P1-closed.md)|满载|DP2|2|33,087.9|
|A3_dual|[P2](A3_dual-P2-closed.md)|满载|DP2|1|31,431.0|
|A3_dual|[P3](A3_dual-P3-closed.md)|满载|DP2|8|303,055.9|
|A3_single|[D1](A3_single-D1-history.md)|MTP3|A3_single|61|3,052.3|
|A3_single|[D2](A3_single-D2-history.md)|MTP3|A3_single|13|835.6|
|A3_single|[P1](A3_single-P1-closed.md)|满载|A3_single|2|16,554.0|
|A3_single|[P2](A3_single-P2-closed.md)|满载|A3_single|1|15,724.5|
|A3_single|[P3](A3_single-P3-closed.md)|满载|A3_single|8|151,612.5|
|A5_950DT|[D1](A5_950DT-D1-history.md)|MTP3|A5_950DT|159|11,828.5|
|A5_950DT|[D2](A5_950DT-D2-history.md)|MTP3|A5_950DT|24|3,076.3|
|A5_950DT|[P1](A5_950DT-P1-closed.md)|满载|A5_950DT|5|43,896.2|
|A5_950DT|[P2](A5_950DT-P2-closed.md)|满载|A5_950DT|4|42,243.5|
|A5_950DT|[P3](A5_950DT-P3-closed.md)|满载|A5_950DT|21|407,718.5|
|H20|[D1](H20-D1-history.md)|MTP3|H20|114|5,726.9|
|H20|[D2](H20-D2-history.md)|MTP3|H20|19|1,774.3|
|H20|[P1](H20-P1-closed.md)|满载|H20|2|17,701.0|
|H20|[P2](H20-P2-closed.md)|满载|H20|1|17,202.9|
|H20|[P3](H20-P3-closed.md)|满载|H20|8|168,277.5|
|H200|[D1](H200-D1-history.md)|MTP3|H200|231|14,214.1|
|H200|[D2](H200-D2-history.md)|MTP3|H200|35|3,710.0|
|H200|[P1](H200-P1-closed.md)|满载|H200|6|52,582.0|
|H200|[P2](H200-P2-closed.md)|满载|H200|5|50,352.1|
|H200|[P3](H200-P3-closed.md)|满载|H200|25|483,373.8|
