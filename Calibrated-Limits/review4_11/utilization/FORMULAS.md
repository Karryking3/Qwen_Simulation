# 4.11 逐算子 MFU、MBU 计算公式

[20 组场景表](data/README.md) · [同形状对照 CSV](data/pairs.csv) · [最优布局 CSV](data/operators.csv) · [计算脚本](build.py) · [数据范围与复算](README.md)

**先算一个算子做了多少工作、搬了多少字节，再分别除以实测耗时和仿真耗时。** 仿真耗时要先从分块、计算、访存、向量处理和启动开销推出来。表里的 MFU、MBU 是这一步完成后算出的结果。

[只想用表里的数字验算](#1-从-csv-复算百分比) · [GMM1 手算](#2-手算一行-gmm1) · [矩阵和 HC](#3-矩阵和-hc) · [注意力](#4-注意力) · [辅助核](#5-辅助核) · [汇总和吞吐](#6-汇总和吞吐) · [批量验算](#7-批量验算)

## 1. 从 CSV 复算百分比

取 [pairs.csv](data/pairs.csv) 里同一行的两套列。左边用 `measured_`，右边用 `sim_`。在 [shapes.csv](data/shapes.csv) 和 [operators.csv](data/operators.csv) 里直接用无前缀的字段。

| 符号 | CSV 字段 | 含义 |
|---|---|---|
| F | `cube_flops` | 单次有效矩阵计算量，乘加计两次操作 |
| V | `vector_ops` | 单独建模的向量操作数 |
| B | `hbm_bytes` | 单次估算的 HBM 读写字节之和，排除 `host_bytes` |
| t | `us` | 单次耗时，单位 μs |
| P | `peak_tops` | 对应精度的单 rank 峰值，每秒万亿次操作 |
| R | `vec_peak_tops` | 向量参考峰值，每秒万亿次操作 |
| W | `hbm_tib_s` | 单 rank 带宽，TiB/s |

```text
MFU (%) = 100 × F / (P × 10⁶ × t)
MBU (%) = 100 × B × 10⁶ / (W × 2⁴⁰ × t)
向量利用率 (%) = 100 × V / (R × 10⁶ × t)

加速比 = 实测 μs / 仿真 μs
效率变化（百分点）= 仿真百分数 − 实测侧百分数
```

例如 1 TOPS 在 1 μs 内可做 10⁶ 次操作，1 TiB/s 在 1 μs 内可搬 2⁴⁰ / 10⁶ 字节。上式结果已经乘了 100，表中 52.51 表示 52.51%。

| 归档配置 | 8 位 P | BF16 P | R | W |
|---|---:|---:|---:|---:|
| A3 752T，每 die | 752 | 353.9 | 11 | 1.6 |
| A5 486T，每 rank | 865 | 432 | 27 | 4 |

峰值沿用 [roof.PEAK](../../rerun4_8/roof.py)，具体计算路径见 [op_type](build.py)。A3 每卡两个 die，算单个核时取它所在 die 的峰值。A5 的 486T 是配置名称。W4A8 的矩阵乘法走 8 位路径，HC 走 BF16。辅助核没有 Cube 工作量时 MFU 留空，纯搬运只报 MBU。

实测侧的时间来自 profiling，工作量和字节数按形状、路由和复用假设估算。缺少总线计数时，MBU 只能表示有效带宽占比。融合减少中间读写后，即使时间缩短，MBU 也可能下降。独立辅助核超过 100% 的估算保留原值并标记。

## 2. 手算一行 GMM1

在 [Qwen4 A3 纯 P 16K](data/Q4_A3_P1.md) 找到 `GMM1 / T7680`。这是历史采样的一个大块。最优布局的 8,192 行分块另列在 [shapes.csv](data/shapes.csv)，两处工作量不同。

**第一步，算有效工作和字节。** 本例 TP、DP 均为 1，每个 token 路由到 8 个专家，256 个专家几乎全部被访问。GMM1 已融合 SwiGLU，输出宽度减半。

```text
M = 7,680 × 8 = 61,440                 K = 2,048     N = 1,024
F = 2 × M × K × N                     = 257,698,037,760
权重字节 = 256 × (K × N / 2 + 12 × N) = 271,581,184
激活字节 = M × (K + N / 2)             = 157,286,400
B = 权重字节 + 激活字节                  = 428,867,584
```

**第二步，推导仿真时间。** 按下一节的矩阵模型，填充后的计算时间为 542.831657 μs，访存需要 416.637173 μs，向量处理需要 652.226500 μs。分块执行共 1,320 波，启动下限 13.81 μs。

```text
尾部未重叠时间 = min(542.831657, 652.226500) / 1,320 = 0.411236 μs
仿真时间 = max(13.81, 416.637173, 652.226500 + 0.411236)
         = 652.637736 μs
```

**第三步，代入两套耗时。** 这个样本的目标时间主要受向量处理限制。即使计算阶段采用 65.10% 的效率参数，整次调用的有效 MFU 也只有 52.51%。

| 指标 | 实测侧 | 仿真侧 |
|---|---:|---:|
| 单次耗时 | 1,422.954250 μs | 652.637736 μs |
| 100 × 257,698,037,760 / (752 × 10⁶ × t) | 24.08% | 52.51% |
| 100 × 428,867,584 × 10⁶ / (1.6 × 2⁴⁰ × t) | 17.13% | 37.35% |

加速比为 1,422.954250 / 652.637736 = **2.18×**。同一场景 127 行尾块的比值只有 0.77×。把大块加速比套到所有调用上会高估收益。

## 3. 矩阵和 HC

[矩阵实现](../../rerun4_9/matrices49.py) · [各模型参数](../../rerun4_9/results/matrix_sources.csv) · [参考样本](../../rerun4_9/results/matrix_samples.csv)

矩阵形状按 M×K×N 读，输入为 M×K，权重为 K×N。M 使用本 rank 实际承担的等效行数。单元素字节数用 w 表示。A3 的 w8、w4 分别为 1 和 1/2，A5 分别为 33/32 和 17/32，含量化元数据。BF16 取 2。

### 普通矩阵和专家矩阵

```text
F = 2MKN
普通权重字节 = w × K × N
普通激活字节 = M × (w × K + w_out × N)
融合 GMM1、Shared_up 激活字节 = M × (w8 × K + w8 × N / 2)
```

普通输出 w_out 取 2，Router 和 A3 未融合的 Shared_up 实测侧取 4。A5 的 GMM1、Shared_up 在实测侧把独立 SwiGLU 的中位耗时加回，同时在普通激活字节上加 MN × (2 + 33/64) 字节，分别对应读取 BF16 中间值和写回半宽量化结果。A3 Shared_up 缺独立激活计时，比较表不报加速比。

专家矩阵按独立均匀路由估计。设图行数为 T，总专家数为 E，每行挑选 k 个专家。

```text
p = k / E                  试验次数 n = T × DP
本地专家数 e = floor(E / (TP × DP))
M = n × p × e
期望访问专家数 A = e × [1 − (1 − p)ⁿ]
专家权重字节 = A × (w4 × K × N + 附加字节)
附加字节 = A3 取 12N，A5 取 0
```

专家权重按期望访问数计，字节数可以是小数。计算时间另计每个专家的 16 行对齐。若单个专家收到 X 行，X 服从二项分布 Binomial(n,p)，填充后行数为 M + e × E[(-X) mod 16]。这里 E[ ] 表示数学期望。

### HC 双向低秩投影

设隐藏维度为 H，HC 流数为 C，K = H × C，低秩宽度为 N。两次矩阵乘共享片上中间值，后续 HCCombine 在辅助核里单列。

```text
F = 4MKN
权重字节 = 2wKN + wCK
激活字节 = wM × (K + H + C)
```

[Qwen4 A5 纯 D 16K](data/Q4_A5_D1.md) 的 HC 取 M=306、K=8,192、N=256、H=2,048、C=4、w=2。得到 F=2,566,914,048、B=14,723,472。时间从 61.747 μs 降到目标 10.407167 μs，对应 MFU 从 9.62% 到 57.09%，MBU 从 5.42% 到 32.17%。

### 矩阵目标耗时

下式时间单位为 μs。`up(x,a)` 表示向上对齐到 a 的整数倍。A3 用 24 核，A5 用 32 核。8 位路径的 K 对齐到 32，BF16 对齐到 16。对每个候选分块 (tm,tn)，计算完整波次发出的工作量。

```text
普通矩阵 M 方向块数 = ceil(M / tm)
专家矩阵 M 方向块数 = 填充后行数 / 16，限定 tm = 16
waves = ceil(M 方向块数 × ceil(N / tn) / 核数)
F_tile = 2 × waves × 核数 × tm × tn × 对齐后的 K
```

选 F_tile 最小的分块，同值优先面积较大的分块。HC 两个方向各自选块，再合计 F_tile 和 waves。

```text
t_cube = F_tile / (P × 10⁶ × η_cube)
t_hbm  = B × 10⁶ / (W × 2⁴⁰ × η_hbm)
t_vec  = 每输出元素向量时间 × M × N
t_tail = min(t_cube, t_vec) / waves
t_sim  = max(启动下限, t_hbm, max(t_cube, t_vec) + t_tail)
```

参数取 `matrix_sources.csv` 的 `target` 行。计算和带宽效率各取同类基准与算子自身参数的较大值，缺自身样本时用同类基准。基准先按算子取中位数，再对各算子中位数取中位数。计算样本来自至少 2,048 行的纯 P 计算受限投影，带宽样本来自至少 8 MiB 的纯 D 带宽受限调用，排除 HC。A3 使用 Qwen4 参数，A5 使用各自模型参数。未单列向量时间的矩阵取 0。参数拟合和对照可能使用相同样本。

## 4. 注意力

[注意力实现](../../rerun4_9/attention49.py) · [参考形状和计时](../../rerun4_9/results/attention_sources.csv) · [可见位置计算](../../rerun4_8/roof.py)

用 b 表示本地批量，q 表示每条请求本次查询长度，L 表示上下文终点，h = L − q，T = bq。第 i 行的可见长度为 xᵢ = h + i，i 从 1 到 q。以下 H、J、d 分别代表本 rank 查询头数、KV 头数、头维度。稀疏注意力按 4 个位置压缩一组，预算为 2,048 个位置。

```text
S = Σᵢ [min(4 × floor(xᵢ / 4), 2048) + (xᵢ mod 4)]
C = Σᵢ floor(xᵢ / 4)
```

S 是单条请求实际选中的位置总数，最后不足一组的尾部仍可见。C 是 Indexer 需要打分的压缩位置总数。PC90 的 h 包含已复用的前缀，q 只含本次处理的查询。

### QSA

```text
F = 4 × H × d × b × S
B_fixed = T × H × d × (w + 2) + 2 × T × J × d × s
B(g) = B_fixed + 2 × b × J × d × w × loads(g)
```

s 为 KV 缓存单元素字节。A3 纯 P 取 2，纯 D 取 1。A5 取 33/32，Qwen3.8 A5 草稿取 2。w 表示计算时的操作数字节，P 取 2，D 取 s。系数 4 包括 QK 和 AV 两次乘加。

```text
γ = log₈(8 行并集的代表块数 / 512)
每组起点 j = 0, g, 2g, …，j < q
该组行数 n = min(g, q − j)
loads(g) = Σⱼ up(min(h + j + n, 2048 × n^γ), 4)
```

并集代表块数在 16K 与 128K 的样本中位数间按上下文长度的对数插值，两端截断。P 的基础组宽 g 为 8，D 为 1。实测侧估算用 B(g)，工程目标用 B(2g)，反映跨组 KV 复用。超过 8 行的复用有外推假设。计算量仍按 S 计。预测核时间时另按 16 行和 128 个键对齐，细节见 `sparse_tiles` 和 `work`。

### Indexer

Hᵢ、dᵢ 表示 Indexer 的头数和头维度，归档模型对这两项不再按 TP 切分。wᵢ 为一条向量含元数据的字节数，A3 主干取 dᵢ + 2，A5 主干取 dᵢ + 4，草稿取 2dᵢ。u 为 A3 主干的 2 字节或其他路径的 4 字节。

```text
F = 2 × b × C × Hᵢ × dᵢ
B = T × Hᵢ × wᵢ + T × (512 × 4 + Hᵢ × u)
    + b × up(floor(L / 4), 32) × wᵢ
```

这里只写回 top-k 和元数据。发出的计算量按每 4 行查询分组，将每组末行的压缩长度对齐到 32，再把各组长度之和乘以 2 × b × 16 × dᵢ。

### GDN

设 a、v 为本 rank 的 key、value 头数，dₖ、dᵥ 为对应维度。状态元素字节数 s 在 Qwen3.8 A3 取 4 字节，其他取 2 字节。α 为 MTP 采信率。

```text
Z = v × dᵥ × dₖ
状态字节 D = b × Z × s
激活字节 A = 2 × T × (2a × dₖ + 2v × dᵥ)
```

纯 P 按 64 行分块。历史非空时需额外读取初始状态。I 表示条件成立取 1，否则取 0。实测侧估算包含分块状态的读写，目标假设相邻阶段复用该状态。

```text
F = 6 × T × Z
附加字节 E = 2 × T × (4 × 64 × v + 2a × dₖ + 6v × dᵥ)
B_sim = A + D × (1 + I[h > 0]) + E
B_measured = B_sim + 2 × ceil(q / 64) × D
```

纯 D 分开计算验证和状态更新。A3 计入独立状态提交，A5 使用融合状态路径。

```text
有效更新跨度 y = 1 + (q − 1) × α
F = 4 × T × Z
V = b × Z × y × (A3 取 4，A5 取 3)
A3 的 B = A + 3D + (q + y) × b × v × (dₖ + dᵥ + 1) × 4
A5 的 B = A + 2D
```

### 注意力目标耗时

`attention49.estimate` 使用毫秒。对照 [attention_sources.csv](../../rerun4_9/results/attention_sources.csv) 的参考核，计算当前与参考形状的发出计算量比 rₘ、向量工作量比 rᵥ、基础字节比 rᵦ。QSA 的服务比例 r 取 rᵦ，Indexer 和 GDN 的 P 取 rᵥ、D 取 rᵦ。A3 纯 P 草稿 Indexer 的 r 再乘 752 / 353.9。A5 草稿的参考时间和参考形状都按对应轮次调整。

```text
span = 参考时间 × 草稿时间比 − 派发时间          主干的比值取 1
mac  = max(发出计算的峰值时间, span × rₘ × 参考 mac 占比)
vec  = max(向量峰值时间, span × rᵥ × 参考 vec 占比)
base = max(基础字节的峰值时间, span × r, mac, vec)
mem  = max(目标字节的峰值时间, span × r × mte × 目标字节 / 基础字节)
bound = max(mac, vec, mem)
t_sim_ms = 派发时间 + bound + (base − bound) / waves
```

mte 为参考搬运时间占比。A3 缺该计数时，P 的 Indexer 取 0，其余取 1。waves 为并行工作块数除以核数后向上取整，至少为 1。只有一波时保留基础时间，多波时缩短未重叠的部分。将毫秒乘 1,000 后再代入第 1 节。

## 5. 辅助核

[每行字节与操作数](../../rerun4_9/auxiliary49.py) · [拟合参数](../../rerun4_9/results/aux_sources.csv) · [独立辅助核对照](data/auxiliary.csv)

对融合组内的每个子核 i，取实际处理行数 rᵢ、每行 HBM 字节 bᵢ、可消除的中间字节 eᵢ、向量操作数 vᵢ、主机字节 hᵢ。行数随算子变化，例如 Restore 按历史长度计，Scatter 按当前查询数计。

```text
B_measured = Σ rᵢ × bᵢ
B_sim = Σ rᵢ × (bᵢ − eᵢ)
V = Σ rᵢ × vᵢ
host_bytes = Σ rᵢ × hᵢ
floorᵢ = max(rᵢ × (bᵢ − eᵢ) × 10⁶ / (W × 2⁴⁰), rᵢ × vᵢ / (R × 10⁶))
普通子核 priceᵢ = floorᵢ × 拟合系数ᵢ
主机访问子核 priceᵢ = max(floorᵢ, rᵢ × hᵢ × 每主机字节耗时ᵢ)
融合组单次 t_sim = max(各子核启动时间) + Σ priceᵢ
```

独立核表使用单核拟合时间 `launch + x × target`。x 为峰值下限时间或主机字节数。它与融合组有重合样本，不能相加。

## 6. 汇总和吞吐

[算子汇总](build.py) · [服务模型](../../rerun4_9/service49.py) · [纯 P 请求回放](../../rerun4_8/service48.py) · [逐场景结果](data/overview.csv)

同一算子的每条形状记录 i 有 calls 和 weight。纯 P 每块权重为 1。纯 D 在生成位置 0、512、1023 分别取 1/6、4/6、1/6。

```text
nᵢ = callsᵢ × weightᵢ
单次平均 t = Σ(nᵢ × tᵢ) / Σ nᵢ
累计 weighted_ms = Σ(nᵢ × tᵢ) / 1000
汇总 MFU (%) = 100 × Σ(nᵢ × Fᵢ) / (P × 10⁶ × Σ(nᵢ × tᵢ))
汇总 MBU (%) = 100 × 10⁶ × Σ(nᵢ × Bᵢ) / (W × 2⁴⁰ × Σ(nᵢ × tᵢ))
```

先累计工作量和时间再相除。各 PP 段的核时可重叠，端到端吞吐还要经过流水调度、通信、排队、显存和时延约束。

- **纯 P** 的 TPS/卡 = 1,000 × 请求数 × 每请求名义输入 token / (整轮完成毫秒 × 物理卡数)。P1、P2、PC90 的平均 TTFT 分别要求小于 2、15、7 秒。PC90 的重算 TPS 另乘实际重算 token / 名义输入 token。
- **纯 D** 的每步有效输出按 1 + MTP 深度 × 采信率估计。A3 深度 3，A5 深度 2。分别用实测采信率与固定 75% 搜索平均 stable TPOT 小于 20 ms 的最高吞吐。
- **Qwen4 stable** 按请求时间线回放，窗口取第二次达到目标并发至最后一次达到目标并发。选中起始时间落在闭区间内的请求。TPS/卡 = 1,000 × 入选请求数 × 1,024 / (窗口毫秒 × 物理卡数)。在窗口结束后完成的入选请求也计入，因此结果可能高于全程 TPS。
- **Qwen3.8 stable** 用窗口汇总推算。保留首 token 等待 f，按 (f + 1,023 × 仿真 TPOT) / (f + 1,023 × 历史 TPOT) 缩放历史窗口。入选请求数按 3 × 客户端并发计，再用同一吞吐公式。它缺少逐请求时间线，不能验证每个窗口边界。

## 7. 批量验算

在仓库根目录执行以下命令。仅使用 Python 标准库，直接读取已发布的 CSV，检查非空 MFU、MBU、向量利用率和加速比。这里检查的是算术一致性，工作量与访存假设需结合上面的形状和代码复核。

```bash
python3 - <<'PY'
import csv
import math
from pathlib import Path

base = Path("Calibrated-Limits/review4_11/utilization/data")
metrics = ratios = 0
for filename in ("shapes", "operators", "pairs", "auxiliary"):
    with (base / (filename + ".csv")).open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            sides = ("measured_", "sim_") if "sim_us" in r else ("",)
            for side in sides:
                t = float(r[side + "us"])
                for key, work, peak in (
                    ("mfu_pct", "cube_flops", float(r["peak_tops"] or 0) * 1e6),
                    ("mbu_pct", "hbm_bytes", float(r["hbm_tib_s"]) * 2**40 / 1e6),
                    ("vec_pct", "vector_ops", float(r["vec_peak_tops"]) * 1e6),
                ):
                    value = r[side + key]
                    if value:
                        calc = 100 * float(r[side + work]) / (peak * t)
                        assert math.isclose(calc, float(value), abs_tol=1e-6), (filename, r["op"], key)
                        metrics += 1
            if r.get("speedup"):
                calc = float(r["measured_us"]) / float(r["sim_us"])
                assert math.isclose(calc, float(r["speedup"]), abs_tol=1e-6)
                ratios += 1
print(metrics, "percentages,", ratios, "time ratios")
PY
```

4.11 归档的预期输出为 `35355 percentages, 1466 time ratios`。其中 572 个时间比来自算子组对照，894 个来自独立辅助核。

若要从原始脱敏样本重新生成全部表格，见[离线复算](README.md#离线复算)。
