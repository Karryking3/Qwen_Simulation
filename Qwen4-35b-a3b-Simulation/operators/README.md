# 分层算子

> [本轮部署结果与逐层调用](../deployment/README.md)。以下为历史版本，保留用于对照。

> [纯 P 复核与 A3 C8、950 C8/C4 仿真](../kv_review.md)。旧纯 P 表未按部署单步预算重搜，仅供参考。

## Ascend 量化估计

|配置|负载|总并发|平均 TPOT ms|最差种子 ms|净 TPS|
|---|---|---:|---:|---:|---:|
|A3_dual_C8|[D1](A3_dual_C8-D1-history.md)|64|13.745|13.7538|4656.2907|
|A3_dual_C8|[D2](A3_dual_C8-D2-history.md)|30|12.4028|12.4175|2418.7687|
|A5_950DT_C8|[D1](A5_950DT_C8-D1-history.md)|121|11.2416|11.2481|10764.6378|
|A5_950DT_C8|[D2](A5_950DT_C8-D2-history.md)|30|7.8686|7.8743|3813.2563|
|A5_950DT_C4|[D1](A5_950DT_C4-D1-history.md)|128|11.4493|11.4567|11181.236|
|A5_950DT_C4|[D2](A5_950DT_C4-D2-history.md)|50|9.0712|9.0789|5511.8848|

## 最新部署仿真

[配置、边界与误差](../decode.md)。点击场景查看四层循环、Top 15 和逐次调用附件。

|部署|场景|总并发|TPOT ms|最差种子 ms|净 TPS|
|---|---|---:|---:|---:|---:|
|A3_dual|[D1](A3_dual-D1-history.md)|64|13.98618|13.99509|4576.01|
|A3_dual|[D2](A3_dual-D2-history.md)|18|11.84213|11.86766|1520.18|
|A5_950DT|[D1](A5_950DT-D1-history.md)|85|9.94852|9.95177|8544.65|
|A5_950DT|[D2](A5_950DT-D2-history.md)|17|7.44949|7.4567|2280.63|
|H20_BF16|[D1](H20_BF16-D1-history.md)|114|19.90643|19.91883|5726.91|
|H20_NVFP4|[D1](H20_NVFP4-D1-history.md)|118|19.92554|19.93832|5922.44|
|H20_BF16|[D2](H20_BF16-D2-history.md)|16|10.18811|10.19869|1569.85|
|H20_NVFP4|[D2](H20_NVFP4-D2-history.md)|55|15.7657|15.77844|3488.88|
|H20_BF16|[128K4K](H20_BF16-128K4K-history.md)|16|10.19309|10.19801|1569.78|
|H20_NVFP4|[128K4K](H20_NVFP4-128K4K-history.md)|54|15.64474|15.65338|3451.83|
|H20_BF16|[1M](H20_BF16-1M-history.md)|2|6.39053|6.40955|312.83|
|H20_NVFP4|[1M](H20_NVFP4-1M-history.md)|7|11.07661|11.12555|632.02|

## 其他场景沿用原仿真

|硬件|场景|模式|拓扑|每副本 BS|TPS|
|---|---|---|---|---:|---:|
|A3_dual|[P1](A3_dual-P1-closed.md)|满载|DP2|2|33,087.9|
|A3_dual|[P2](A3_dual-P2-closed.md)|满载|DP2|1|31,431.0|
|A3_dual|[P3](A3_dual-P3-closed.md)|满载|DP2|8|303,055.9|
|A3_single|[D1](A3_single-D1-history.md)|MTP3|A3_single|61|3,052.3|
|A3_single|[D2](A3_single-D2-history.md)|MTP3|A3_single|13|835.6|
|A3_single|[P1](A3_single-P1-closed.md)|满载|A3_single|2|16,554.0|
|A3_single|[P2](A3_single-P2-closed.md)|满载|A3_single|1|15,724.5|
|A3_single|[P3](A3_single-P3-closed.md)|满载|A3_single|8|151,612.5|
|A5_950DT|[P1](A5_950DT-P1-closed.md)|满载|A5_950DT|5|43,896.2|
|A5_950DT|[P2](A5_950DT-P2-closed.md)|满载|A5_950DT|4|42,243.5|
|A5_950DT|[P3](A5_950DT-P3-closed.md)|满载|A5_950DT|21|407,718.5|
|H20|[P1](H20-P1-closed.md)|满载|H20|2|17,701.0|
|H20|[P2](H20-P2-closed.md)|满载|H20|1|17,202.9|
|H20|[P3](H20-P3-closed.md)|满载|H20|8|168,277.5|
|H200|[D1](H200-D1-history.md)|MTP3|H200|231|14,214.1|
|H200|[D2](H200-D2-history.md)|MTP3|H200|35|3,710.0|
|H200|[P1](H200-P1-closed.md)|满载|H200|6|52,582.0|
|H200|[P2](H200-P2-closed.md)|满载|H200|5|50,352.1|
|H200|[P3](H200-P3-closed.md)|满载|H200|25|483,373.8|
