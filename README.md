# Qwen_Simulation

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
| 比较各场景最耗时的 15 类算子及 MFU、MBU | [top15_cases.csv](Qwen4-35b-a3b-Simulation/operators/top15_cases.csv) |
| 分开查看每个 chunk 或 Decode 采样步的 Top 15 | [top15_shapes.csv](Qwen4-35b-a3b-Simulation/operators/top15_shapes.csv) |
| 比较每层的调用次数、耗时、占比、MFU 和 MBU | [layers.csv](Qwen4-35b-a3b-Simulation/operators/layers.csv) |
| 核对利用率计算所用的峰值算力和 HBM 带宽 | [peaks.json](Qwen4-35b-a3b-Simulation/operators/peaks.json) |

## 例子：查 H20 在 128K Decode 下的瓶颈

1. 打开 [H20 · D2 · 无 MTP](Qwen4-35b-a3b-Simulation/operators/H20-D2-plain.md)。先看 Top 15 的累计耗时、占比、MFU 和 MBU。
2. 进入[对应形状](Qwen4-35b-a3b-Simulation/operators/H20-D2-0-22-1-131584/README.md)，按层查看调用顺序。每个数字对应本页的算子编号，重复出现表示重复执行。
3. 需要逐次分析时下载 [calls.csv.gz](Qwen4-35b-a3b-Simulation/operators/H20-D2-0-22-1-131584/calls.csv.gz)，解压后按 region 筛层，按 call_index 排序。GitHub 如果只显示二进制文件，点击 **Download raw file**。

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

## 文件名怎么读

- 场景文件按「资源-场景-模式」命名。uniform 表示均匀到达，closed 表示满载补充，plain 表示无 MTP，history 表示 MTP3 使用历史采信分布。
- 形状目录按「拓扑或硬件-场景-草稿数-每副本 BS-本步 query tokens-已有上下文 tokens」命名。例如 H20-D2-0-22-1-131584 表示无草稿、BS 22、每请求本步输入 1 token、已有上下文 131,584 tokens。
- P 的一个场景可能拆成多个 chunk，按执行顺序进入各形状目录。D 的算子报告取上下文中间步，服务侧 TPOT 按整个输出过程回放。相同形状只存一份。79 个形状共保留 408,946 次调用。
- 每个形状目录的 README.md 供在线阅读，calls.csv.gz 保存全部调用。region 0–39 对应主干层，附加区域单列，outside 表示没有层标记。op_id 只在当前形状内有效。

## 指标与单位

| 指标 | 如何理解 |
|---|---|
| BS、并发 | BS 为每副本本步处理的请求数。DP2 有两个独立副本。TP2、PP2 分别表示张量、流水并行，EP2 表示专家并行。 |
| RR、QPS、TPS | 分别为到达请求数、完成请求数和处理 tokens 数，单位均为每秒。P3 的等效 TPS 包含命中前缀，新算 TPS 只计未命中部分。 |
| TTFT、TPOT、ITL | 从抵达到首 token 的时间、每请求首 token 后的平均生成时间、相邻 token 的交付间隔。MTP 成组交付会影响 ITL。 |
| 余量、下一档 | 余量为最紧张 die 的估算剩余显存。下一档固定拓扑和 chunk，将每副本 BS 加一。负值表示按模型预算无法容纳。 |
| MFU、MBU | 本报告按可识别矩阵运算量和 HBM 访问量折算峰值利用率。CSV 的 25 表示 25%。空值或 — 表示无法给出有效比例。详见[计算口径](Qwen4-35b-a3b-Simulation/operators/README.md)。 |

场景 Top 15 共 750 行，750 行有 MBU，519 行有可识别的 MFU。向量运算、通信等可能没有矩阵运算计数。FP8 E4M3 使用同卡 E5M2 的 FP8 峰值折算。

## 2026-12-08 第三轮结果

PLE 主表驻留 DDR。各设备的量化和通信模型有差异。最优值限于已搜索配置，实际部署还受缓存布局、带宽和调度影响。

### 128K 纯 Decode

以下为平均 TPOT 小于 20 ms 时，在已搜索配置中吞吐最高的总并发和单份资源净输出 TPS。MTP3 使用历史采信分布。A5 此处按分层 KV 估算，历史缓存池另见完整报告。

| 资源 | 无 MTP 并发 | 无 MTP TPS | MTP3 并发 | MTP3 TPS |
|---|---:|---:|---:|---:|
| H20 | 22 | 1,197.7 | 19 | 1,774.3 |
| H200 | 31 | 1,556.4 | 35 | 3,710.0 |
| A3 单 die | 10 | 513.7 | 13 | 835.6 |
| A3 双 die | 21 | 1,066.0 | 33 | 2,476.8 |
| A5 950DT | 26 | 1,743.4 | 24 | 3,076.3 |

本轮修正了线性注意力重复计入全长 KV、MTP 草稿常驻资源重复计算的问题。旧版统一 KV 结果已撤回。
