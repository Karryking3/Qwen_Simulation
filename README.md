# Qwen_Simulation

> [纯 P 复核与 A3 C8、950 C8/C4 仿真](Qwen4-35b-a3b-Simulation/kv_review.md)。旧纯 P 表未按部署单步预算重搜，仅供参考。

> [最新 Decode 仿真](Qwen4-35b-a3b-Simulation/decode.md) 已按部署并发重新采样，含 H20 两种 KV 配置。旧表仅供基线对照。

> 现网配置请先看 [A3 与 950 部署校准](Qwen4-35b-a3b-Simulation/部署校准.md)。128K 纯 D 的 950 实测峰值为 17，A3 双副本估计上限为 18。下方保留原仿真基线。

这里记录 Qwen 模型的推理性能仿真。当前收录 **Qwen4-35B-A3B**，覆盖 H20、H200、A3 单 die、A3 双 die 和 A5 950DT。结果来自 TensorCast 解析模型和请求队列回放。没有在目标硬件上实际发压。

## 从哪里看起

| 想了解什么 | 打开哪个文件 |
|---|---|
| 各硬件能跑到多大并发、多少 TPS | [性能仿真](Qwen4-35b-a3b-Simulation/性能仿真.md) |
| 为什么时延还有余量，下一档却无法通过 | [边界复核](Qwen4-35b-a3b-Simulation/边界复核.md) |
| 量化、PLE、KV、MTP、到达方式和误差来源 | [方法说明](Qwen4-35b-a3b-Simulation/方法说明.md) |
| 用 Excel 比较 50 个固定批次入选点和下一档 | [results.csv](Qwen4-35b-a3b-Simulation/results.csv) |
| 查某一层执行了哪些算子，按什么顺序执行 | [逐层调用索引](Qwen4-35b-a3b-Simulation/operators/README.md) |

逐层报告按部署和负载保留达标边界点。报告先列四层循环耗时和 Top 15，再展开各层。ZIP 内按分块保存完整调用，按 call_index 阅读。CSV 的 region 0–39 对应报告第 1–40 层。

## 场景编号

1K 表示 1,024 tokens。P 是 Prefill，统计到首 token 的输入处理能力。D 是 Decode，首 token 由 P 提供，每请求继续交付 1,023 tokens。

| 编号 | 输入 | 缓存与约束 |
|---|---:|---|
| P1 | 16K | 无前缀命中，平均 TTFT < 2 秒 |
| P2 | 128K | 无前缀命中，平均 TTFT < 15 秒 |
| P3 | 128K | 共享 117,888 个前缀 tokens，平均 TTFT < 7 秒 |
| D1 | 16K | 每请求独占 D 侧 KV，平均 TPOT < 20 毫秒 |
| D2 | 128K | 每请求独占 D 侧 KV，平均 TPOT < 20 毫秒 |

共 5 种资源 × 5 个场景。每个 P 场景列出均匀到达和满载两种固定批次结果，每个 D 场景列出无 MTP 和历史采信假设两种结果，合计 50 行。交替批次、泊松到达和 A5 历史缓存池另列。

## 指标与单位

| 指标 | 如何理解 |
|---|---|
| BS、并发 | BS 为每副本本步处理的请求数。DP2 有两个独立副本。TP2、PP2 分别表示张量、流水并行，EP2 表示专家并行。 |
| RR、QPS、TPS | 分别为到达请求数、完成请求数和处理 tokens 数，单位均为每秒。P3 的等效 TPS 包含命中前缀，新算 TPS 只计未命中部分。 |
| TTFT、TPOT、ITL | 从抵达到首 token 的时间、每请求首 token 后的平均生成时间、相邻 token 的交付间隔。MTP 成组交付会影响 ITL。 |
| 余量、下一档 | 余量为最紧张 die 的估算剩余显存。下一档固定拓扑和 chunk，将每副本 BS 加一。负值表示按模型预算无法容纳。 |
| MFU、MBU | 本报告按可识别矩阵运算量和 HBM 访问量折算峰值利用率。CSV 的 25 表示 25%。空值或 — 表示无法给出有效比例。详见[计算口径](Qwen4-35b-a3b-Simulation/operators/README.md)。 |

FP8 E4M3 使用同卡 E5M2 的 FP8 峰值折算。
