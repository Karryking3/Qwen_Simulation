# Qwen 工程极限 4.9

从 4.9 一次复算到 4.11，或改采信率、时延、算子耗时做新仿真，见[运行指南](../GUIDE.md)。

[20 档总表](results/all_cases_4_9.csv) · [完整数据](results/summary.csv) · [原布局新旧耗时分解](results/matched_layout.csv) · [所选方案逐算子耗时](results/operators.csv)

4.9 复用 4.8 保存的原始计算图、压测回放和容量约束，按几何与实测算子证据重建优化后的执行时间。工程目标只在列出的资源、并行候选、精度、融合和调度假设下成立。具体估计在新 Obsidian 记录中。本轮没有改动服务、原始记录和压测数据。

## 复算

在本目录使用 Python 3.9 及以上版本和标准库。保留上层目录结构。输出文件夹与笔记路径须尚不存在。

```sh
python3 -B -m unittest discover -v
python3 -B run49.py --out results-local
diff -qr results results-local
python3 -B report49.py results-local results-local/4.9.md
```

脚本使用本地脱敏快照，不需要服务器、网络、加速卡或原始大包。清单内的源文件路径相对 Qwen_Simulation，结果相对输出目录。文件内容修改、Python 数值格式或版本变化可能令逐字节校验有差异。

## 结果怎么读

- Q4、Q38 分别是 Qwen4-35B-A3B 与 Qwen3.8-Flash-Next。每侧使用 1 / 4 张物理卡，A3 合并两个 die 后才计一张。P1 / P2 / P3 为 16K、128K、128K 约 90% 热前缀。D1 / D2 为 16K、128K 单前缀。纯 P 输出 1，纯 D 输出 1,024。均为单卡 TPS，并发与 RR 为整组数。
- [P 结果](results/prefill.csv) 中 finite 是原档请求数下的临界全程输入值，smooth 是不持续排队的全程输入值，steady 为平稳长期值，device 为设备持续值。按总输入除以完成时长。热前缀另列实际重算 token。有限轮 RR 边界按平均 TTFT 严格小于 2 / 15 / 7 秒求解，显示值可能舍入至阈值。用 4.8 校准图与服务时间的正差保留图外时延。
- [D 结果](results/stable_limits.csv) 以 stable TPOT 严格小于 20 ms 的最大 stable 输出为主，50 ms 为参考。A3 MTP3、A5 MTP2，目标 75%。actual_rate 按各档实测采信率重算提交与产出。Qwen4 用逐请求时序，Qwen3.8 为窗口汇总推算。可选 policy 分别是 open 放开调度档、default 保留参考调度、all_resident 客户端数不超过容量、joint 同时约束 stable 与全程。仅 Qwen4 支持 joint。设备满载见 [独立扫描](results/device_limits.csv)。
- [summary](results/summary.csv) 中 same_layout 为原布局工程估计，target 为同卡数寻优，slow / fast 为不同效率、融合与调度假设下的独立搜索。serial_net 关闭 EP 重叠，compact 只算单行草稿，agrs 按 Q38 A5 P 原路径，no_tail 不保留未分类时间，ttft_rises 允许首包随并发增长。ideal48 是 4.8 的历史理想值。floor 只用于内部检查给定流程的资源下界。情景跨度不提供统计置信区间。
- [stage_costs](results/stage_costs.csv) 记录全部 P 分块和每个整数 D 批量的计时。各组 part_ 字段互斥。matrix_ms、attention_ms、aux_ms 是同一批核的另一种分法。两类不能相加。kernel_ms + exposed_ms + gap_ms + unpriced_ms = target。D 的 history 为中点，耗时使用开始、中段、末段 1∶4∶1 加权。D 原布局对比按平均解码数除以 DP 向上取整，4.8 使用原图插值。
- [operators](results/operators.csv) 的 flops、hbm_bytes、四种时间均为本段本组调用总计。矩阵列 us 为单次调用。不能把各层有效字节估计当成实测 HBM 流量。D 需乘 weight 后对位置求和，P 需在同一 PP 段累计所有块，最终取最忙段。
- [calibration](results/calibration.csv) 用原档拟合回放。[other_runs](results/other_runs.csv) 是原服务模型的异档、异轮证据。它们不构成新优化路径的实机验证。

## 方法与输入

| 组件 | 数据与假设 |
| --- | --- |
| [矩阵模型](matrices49.py) | [观测](results/matrix_samples.csv) 和 [按类型效率](results/matrix_sources.csv)。矩阵块和核心波次补齐，专家行数按二项分布算 16 行对齐的期望。启动取短投影观测下限，区分向量尾部与矩阵流水，主干和草稿分别计费。 |
| [稀疏注意力、Indexer、GDN](attention49.md) | [计算形状和核忙时](results/attention_sources.csv)，恢复页、KV 复用、状态写回与 MTP 首轮宽度。 |
| [辅助算子](auxiliary49.md) | [按形状定价](results/aux_sources.csv)、[逐核归属](results/aux_occupancy.csv)、[同形状核和检查](results/aux_validation.csv)。 |
| [通信和依赖](path49.py) | EP 热点与可重叠窗口，保留 TP、PP 及草稿通信。按捕获的 [空隙](results/gap_sources.csv) 保留框架间隔。 |
| [覆盖检查](coverage49.py) | 按同一完整周期将各类核和通信区间取并集，多类同跑只计一次。按未分类独占时长与矩阵、注意力、辅助核各自独占时长合计的比值预留额外开销，P3 借 P2，A3 借同模型 A5。详见 [20 个 rank](results/coverage.csv) 和 [内核名称明细](coverage49.json)。 |
| [服务模型](service49.py) | 同一业务负载下的流水、RR、有界并发和稳定窗。Qwen4 原档的虚拟工作和单位成本按互逆系数归一，保持时间戳。Qwen3.8 求解平均驻留，不虚构峰值。 |
| [显存与并行方案](results/capacity.csv) | 只在存档候选内搜索，D 网格的计算量按实际整数批量重算，显存基于存档的中段与末端图插值，Q38 只约束平均解码数。 |

### 可选的原包复查

下列步骤仅供已持有原始采集包的人复核提取过程。仓库只提供脱敏快照，常规复算不需要原始采集包。按 [ARCHIVES 中的摘要](../rerun4_8/kernels.py) 匹配对应文件，使用其中的别名。以三个归档所在目录作为第一个参数，提取时验证 SHA256。注意力模块还需要第 11 层重放产生的 result-16384.json 和 result-131072.json 所在目录。

```sh
python3 -B extract_mat49.py /path/to/profiling | cmp - matrix_a5.json
python3 -B extract_attention49.py /path/to/profiling /path/to/replay | cmp - attention_profile49.json
python3 -B extract_aux49.py /path/to/profiling aux-recheck.json
cmp aux-recheck.json aux49_samples.json
python3 -B coverage49.py /path/to/profiling coverage-recheck.json
cmp coverage-recheck.json coverage49.json
```
