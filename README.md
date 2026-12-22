# Qwen_Simulation

这个项目用推理性能仿真评估 Qwen 模型在昇腾 A3、A5（950DT）和 NVIDIA H20、H200 上的部署方案。给定上下文长度、显存预算和时延目标，比较不同并行策略能承载的并发和吞吐，再通过逐层耗时、算子调用和带宽利用率定位瓶颈。

[双模型 A3/A5 全 20 组吞吐、4.10 与 4.12 目标对比、Top16 算子 MFU 和 MBU](team_matrix20/)

| 模型 | 先看结果 | 复核数据 |
|---|---|---|
| **Qwen4 与 Qwen3.8 工程极限 4.11** | [A3 752T、A5 486T 的 20 组实测对比与算子效率审查](Calibrated-Limits/review4_11/REVIEW.md) | [逐算子 MFU、MBU 与实测对照](Calibrated-Limits/review4_11/utilization/data/) · [原布局 20 组对比与 Qwen4 A3 纯 D 校准](Calibrated-Limits/review4_11/utilization/profile_only/data/README.md) · [计算公式与手算示例](Calibrated-Limits/review4_11/utilization/FORMULAS.md) · [提升拆解](Calibrated-Limits/review4_11/tables/decomposition_4_11.csv) · [两种 MTP 采信率下的敏感性](Calibrated-Limits/review4_11/tables/sensitivity_4_11.csv) · [逐项复核数据](Calibrated-Limits/review4_11/results/) |
| **Ascend A5 极限性能仿真 (2026-12-18, 486T 32C C8/C4)** | [方法修正与核心结论](A5-C8-C4-Calibration/README.md) · [完整 Roofline 与评测报告](A5-C8-C4-Calibration/CALIBRATION_AND_C8_C4_REPORT.md) | [三档锚点对照表](A5-C8-C4-Calibration/data/anchor_3tier_comparison.csv) · [服务同口径回放](A5-C8-C4-Calibration/data/service_aligned_replay.csv) · [30 组算子 Roofline 审计](A5-C8-C4-Calibration/data/operator_roofline_audit.csv) · [同并发 5 点核查](A5-C8-C4-Calibration/data/same_concurrency_check.csv) · [全部新版数据 CSV](A5-C8-C4-Calibration/data/) · [源码补丁与脚本](A5-C8-C4-Calibration/patches/) |
| Qwen3.8-Flash-Next | [四卡、单机 8 卡与双机 16 卡对比](Qwen3.8-flash-next/README.md#最终结果) · [全部 98 组结果](Qwen3.8-flash-next/results.md) | [逐层 MFU、MBU 和 Top 15](Qwen3.8-flash-next/layers/README.md) · [原始命令、日志与轨迹](Qwen3.8-flash-next/raw/pytorch210-and-audit.tar.gz) · [MoE 融合复核](Qwen3.8-flash-next/moe-fusion-audit.md) |
| Qwen4-35B-A3B | [部署仿真与逐层报告](Qwen4-35b-a3b-Simulation/deployment/README.md) · [历史基线（含 H200 和 A3 单 die）](Qwen4-35b-a3b-Simulation/性能仿真.md) | [回放方法与假设](Qwen4-35b-a3b-Simulation/deployment/replay/README.md) · [950 历史压测与留出验证](Qwen4-35b-a3b-Simulation/deployment/replay/fit_cases.csv) · [逐层附件](Qwen4-35b-a3b-Simulation/deployment/layers/) |

- **4.11 快速入口**　[复算与重新仿真指南](Calibrated-Limits/GUIDE.md) · [算子定价](Calibrated-Limits/rerun4_9/README.md) · [贡献拆解与敏感性方法](Calibrated-Limits/review4_11/README.md)。4.11 的 A5 使用 486T 数据，未使用 1.30 折算。下方保留历次实验及其各自口径。
- 复算 4.11 或在已有计算图上修改采信率、时延门槛和算子耗时，只需 Python 3.9 及以上版本的标准库和 CPU。历史部署与逐层结果见[本地复算](#本地复算)。
- 重新生成 TensorCast 图需要 msModeling 和模型配置。4.11 采用[固定的四组采样计划](Calibrated-Limits/GUIDE.md#重新生成计算图)。独立的吞吐优化器示例见[重新仿真](#重新仿真)。

## 2026-12-18 Ascend A5 486T 32C 极限性能仿真与 425T (`×1.30`) 对照 (C8 / C4)

围绕 [Issue #6](https://github.com/Karryking3/Qwen_Simulation/issues/6) · [Issue #7](https://github.com/Karryking3/Qwen_Simulation/issues/7) · [Issue #8](https://github.com/Karryking3/Qwen_Simulation/issues/8) 对齐仿真目标：**以 `ATLAS_950_486T_96G`（`486T 32 核`）硬件与算法极限性能为主体**，不再用早期 `425T 28 核` 工程样机 trace 中的软件低效去全局覆盖仿真估算器（详情与全量表格见 [A5-C8-C4-Calibration/README.md](A5-C8-C4-Calibration/README.md) 与 [`Erkong/MindStudio-Modeling_1120`](https://gitcode.com/Erkong/MindStudio-Modeling_1120) `3278eebd`）。

- **改了什么**：
  1. **移除全部全局 `@register_op_estimator` 效率 override**：同步上游 `Ascend/msmodeling`（`90b9c902`，含 `#802`、`#1347`）及多分支更新后，恢复原生 `ATLAS_950_486T_96G` 理论极限建模；早期 `425T 28C` 实测轨迹仅按 **`×1.30`**（时延 `÷1.30`、吞吐 `×1.30`）折算作参考，并由独立模块 [a5_qwen_calibration.py](A5-C8-C4-Calibration/patches/a5_qwen_calibration.py) 输出 30 组逐算子 Roofline 下界审计。
  2. **仅保留结构性/载荷与口径修复**：`qwen4_exp` / `qwen4_moe` GDN KV 排除与 `cache_position` 修复、`#802` QSA Indexer 无条件 4-Head TP 复制、QSA MXFP8 (`1.03125 B`) / MXFP4 (`0.53125 B`) KV 字节率、PLE DDR lookup（`1.03125 B/elem`）、+1 MTP Prefill 层，以及 **`Qwen3.8 MTP3_ref` 有效接受长度修正为 `3.1`（`1 + 2.1`）**。
- **三档锚点与算子 Roofline 核心发现**（[anchor_3tier_comparison.csv](A5-C8-C4-Calibration/data/anchor_3tier_comparison.csv) · [operator_roofline_audit.csv](A5-C8-C4-Calibration/data/operator_roofline_audit.csv)）：
  - 在 `Q4_D1_b102` 上，`425T 28C` 实测 `47.90 ms -> ×1.30 = 36.85 ms (7,089.5 tok/s)`，而 `486T 32C` 原生极限为 **`24.92 ms`（`+47.8%` 优化空间，5 点同并发复核 `10643.7 tok/s`）**；5 组同并发 5 点积分与中点偏差均为 **`+0.000%`**（[same_concurrency_check.csv](A5-C8-C4-Calibration/data/same_concurrency_check.csv)）。
  - 矩阵乘主路径（`GMM1+GMM2`、`DenseLinear`）在 `425T` Prefill 已达 Roofline 的 `65%–74%`（`08470f82` 修正 `HBM_TB_S = 4 TiB/s` 后，`Q4` Decode 为 **`97.6%`** / `Q38` **`77.5%`**），真正的软件优化空间集中在 `GDN`（`7.6%–17.5%`）、`IndexScore`（`8.1%–18.7%`）、`QSA`（`4.3%–27.8%`）和 `HC`（`1.0%–6.4%`）。
- **486T 32C 极限性能 C8 vs C4 核心结论**（`TPOT < 20 ms`，`MTP2_real`）：
  - **Qwen4-35B-A3B（单卡 `TP1/DP1/EP1`）**：D1（`16K+1K`）在 `kv_limit`（`u=0.90/0.95`）下，`C8_std` 极限并发 `141 / 153`、吞吐 `12465.2 / 12921.6 tok/s`（放开显存纯算力 20ms 极限 `b=336 / 16875.4`），`C4_std` 释放在 KV 限制下的并发至 `184 / 200`、吞吐达 **`13201.4 / 13627.7 tok/s`**（对齐 `acc=2.50` 达 `13780.2 / 14225.2`）；**D2（`128K+1K`）** 下 `C4_std` 将 KV 并发从 `32 / 35`（`4197.0 / 4493.2`）扩至 **`56 / 61`、吞吐达 `5953.6 / 6269.8 tok/s`（`+41.9% / +39.5%`；对齐 `2.50` 达 `6214.6 / 6544.7`）**。
  - **Qwen3.8-Flash-Next（4 卡最优 `TP1/DP4/EP4`）**：D1 `kv_limit (0.90)` 下 `C8_std` 为 `5810.0/card`（`MTP3_ref 3.1` 为 `6424.4/card`，纯算力 20ms 极限 `8124.9/card`），`C4_std` 达 `6829.1/card`（`MTP3_ref 3.1` 为 `7427.3/card`）；**D2（`128K+1K`）** 下 `C4_std` 将并发从 `84 / 92` 扩至 **`164 / 180`**，`MTP2_real` 单卡吞吐 **`3272.6 / 3468.7 tok/s/card`（4 卡 `13090.6 / 13874.8`，相比 C8 `+61.4% / +59.2%`）**，`MTP3_ref` 可达 **`3973.1 / 4192.5 tok/s/card`**。
- **32 核 `486T` 实测归档与 Prefill 口径纠偏（回应 [Issue #7](https://github.com/Karryking3/Qwen_Simulation/issues/7) · [Issue #8](https://github.com/Karryking3/Qwen_Simulation/issues/8)）**：
  - 已归档并复核全部 7 份 32 核 `486T` 无栈脱敏摘要及 `native_P/D.json`（[data/486t_nostack/](A5-C8-C4-Calibration/data/486t_nostack/)）：45 个留出点主干算子 MAPE 从原生 **`36.07%` 降至 `1.64%`**（**仅限 5 组主干设备算子，不等同端到端 TTFT/TPOT 误差**）。
  - **`P3 (128K, 90% 命中)`**：保留已获 100% 证实的 `1536` 混合块对齐（本地命中 `116,736` / 重算 `14,336` tokens，`89.0625%`）+ BF16 `_restore_pages`；实测外部 KV 传输为 `0`，因此默认纯设备 `device_limit` 移除 `PREFIX_KV_LOAD`（Qwen4 `C8_std P3` **`343.84 ms / 38119.7 newTPS`**，`C4_std` **`323.19 ms / 40555.4 newTPS`**），可选 `89.6 GB/s` 主机加载单列于 [service_aligned_replay.csv](A5-C8-C4-Calibration/data/service_aligned_replay.csv)（`+17.58 ms` → `361.42 ms`）。
  - **`Qwen3.8` 多卡 Prefill**：保留 `0% / 0%` 通信重叠（`TENSOR_CAST_PREFILL_COMM_OVERLAP=0.0`），并经 `short_calib.py` 启用 TensorCast 内置融合 `T.unpermute_tokens(..., probs=topk_weights)` 与 `EP>1 & moe_tp==1` 本地分片复制 `shared_experts`（消除 48 次冗余 `all_reduce`，`COMM_TP` 从 `50.63` 降至 `30.43 ms`）；`Q38_P1_c0` 仿真 **`296.42 ms`**（vs `425T×1.30 = 310.54 ms` **`+4.76%`**，vs 32 核直测 **`414.35 ms`** **`+39.79%`**，**9/9 锚点全部为正**），`TP2/DP2/EP4 P1` 达 **`13766.4 tok/s/card`**（`TP1/DP4/EP4`: **`19365.3`**）。
  - **A3-C8 D2 回放容量修正**：[common.py](Qwen4-35b-a3b-Simulation/deployment/replay/common.py) 对 `A3-C8` Decode 按 `INT8` KV + 每请求固定状态/循环预留计容（`128K: 21/die = 42` 总并发，配合补采 `A3EPD2b.jsonl` 达 **`3,088.49` 输出 TPS / `13.5953 ms`**；原 `30 / 2,418.77`）；[joint_pd_summary.csv](A5-C8-C4-Calibration/data/joint_pd_summary.csv)（153 行）全部满足连续上限 ≥ 最优整数比 ≥ 1P1D。

## 仿真场景与指标

纯 P（Prefill）处理输入直到生成首个 token，按首 token 时延（TTFT）筛选。纯 D（Decode）衡量后续生成速度，按平均每个输出 token 的耗时（TPOT）筛选。TPS 表示每秒处理的 token 数，1K 表示 1,024 个 token。

| 场景 | 输入 | 工作负载 | 平均时延要求 | 比较指标 |
|---|---:|---|---|---|
| P1 | 16K | 无前缀命中 | TTFT < 2 s | 输入 TPS |
| P2 | 128K | 无前缀命中 | TTFT < 15 s | 输入 TPS |
| P3 | 128K | 约 90% 前缀命中 | TTFT < 7 s | 等效输入 TPS，另看新算 TPS |
| D1 | 16K | 生成 1K，每路独立占用 KV | TPOT < 20 ms | 输出 TPS |
| D2 | 128K | 生成 1K，每路独立占用 KV | TPOT < 20 ms | 输出 TPS |

- **Qwen3.8** 的主表按物理卡归一。H20、H200 比较 4、8、16 卡，A3、A5 使用 4 张物理卡。A3 双 die 配置的 8 个仿真设备对应 4 张卡。结果只计模型执行时间，未计请求排队，跨机通信未做实测校准。
- **Qwen4** 的部署表按整组汇总。纯 P 回放计入排队，P3 每请求按 131,072 个等效输入和 13,312 个新算 token 统计。只有 950 BF16 用历史服务数据做过拟合，跨平台对比请用同一张未拟合表。

## 本地复算

在终端克隆仓库。下方各示例均从仓库根目录开始。

```bash
git clone https://github.com/Karryking3/Qwen_Simulation.git
cd Qwen_Simulation
```

### 4.11 工程极限复算与新仿真

以下命令依次重建 4.9 至 4.11 的数据表，再将 Qwen4 A3 纯 D 16K 的 MTP 采信率改成 80% 重新搜索。每次指定新目录，避免覆盖归档。

```bash
work=$(mktemp -d)
python3 -B Calibrated-Limits/reproduce.py --out "$work/replay"
python3 -B Calibrated-Limits/simulate.py --model Q4 --platform A3 --case D1 --mtp 0.80 --out "$work/d80"
cat "$work/d80/summary.csv"
echo "$work"
```

复算检查 32 张 CSV。新仿真的示例结果约为 6,879 stable 输出 TPS/卡、129 个客户端。参数、单位、其他算子情景和建图步骤见[完整指南](Calibrated-Limits/GUIDE.md)。

### Qwen4 复算并发与吞吐

```bash
work=$(mktemp -d)
replay=Qwen4-35b-a3b-Simulation/deployment/replay
cp "$replay"/*.py "$replay"/*.json "$replay"/*.jsonl "$work/"
(cd "$work" && python3 -B run.py)
echo "$work"
grep '^A3-C8,D1,' "$work/decode_best.csv"
```

脚本从归档的 TensorCast 采样和历史请求记录重建 18 个 CSV。只看纯 D 时，可把 `run.py` 换成 `decode_scan.py`。示例的 A3-C8 D1 在当前配置下为 64 路、4,656.29 输出 TPS，放开并发上限后为 168 路、8,424.23 输出 TPS，均为 DP2 的合计值。

- 纯 P 查看[满载、均匀与泊松到达](Qwen4-35b-a3b-Simulation/deployment/replay/prefill_best.csv)，泊松结果以[独立种子复核](Qwen4-35b-a3b-Simulation/deployment/replay/poisson_check.csv)为准。
- 纯 D 查看[当前配置与放开上限的对照](Qwen4-35b-a3b-Simulation/deployment/replay/decode_best.csv)。评估 P 到 D 的交接等待时查看[联合回放](Qwen4-35b-a3b-Simulation/deployment/replay/joint.csv)。
- 点击[部署表](Qwen4-35b-a3b-Simulation/deployment/README.md)中的数字可查看四层循环、Top 15 和逐次调用。逐层轨迹来自单独采样，`run.py` 只重建数值表。

### Qwen3.8 重建逐层报告

```bash
work=$(mktemp -d)
mkdir "$work/layers"
cp -R Qwen3.8-flash-next/raw "$work/"
cp Qwen3.8-flash-next/layers/generate.py "$work/layers/"
python3 "$work/layers/generate.py"
ls "$work/layers"
```

[生成脚本](Qwen3.8-flash-next/layers/generate.py)读取归档中的算子轨迹，输出 5 份 Markdown 和 5 份 `.calls.csv.gz`。每份报告覆盖 48 层，列出耗时、算力利用率（MFU）、显存带宽利用率（MBU）及耗时最高的 15 个算子。CSV 按调用顺序保留形状和 dtype。

可直接重建的轨迹包括四个平台的四卡 P1 固定配置回放，以及 [H20 四卡 D1、MTP3、并发 172](Qwen3.8-flash-next/layers/H20-D1-4card-MTP3-c172.md)。这些回放仅覆盖部分配置。例如 H200 P1 回放使用 PP1，寻优选中的是 PP2。

## 重新仿真

以 Qwen3.8-Flash-Next 的 A5 四卡为例。该流程通过 [MindStudio Modeling（msModeling）](https://gitcode.com/Ascend/msmodeling) 在 CPU 上建立算子性能模型，再用吞吐优化器搜索并行策略和并发。本仓库提供结果、日志和回放脚本。历史环境还使用了定制搜索代码和 NVIDIA KV 折算补丁，归档未包含这些改动。下方命令展示如何发起新搜索，结果可能与历史选点不同。

### 1. 准备环境与模型配置

在独立目录准备支持 `qwen4_exp`、A5 设备和下列量化选项的 msModeling 版本。以下命令适用于已安装 `uv` 且源码包含 `uv.lock` 的环境。历史重算使用 Python 3.12、PyTorch 2.10.0+cpu 和 Transformers 5.16.1。

```bash
git clone https://gitcode.com/Ascend/msmodeling.git
cd msmodeling
uv sync --frozen --python 3.12
source .venv/bin/activate
export TORCH_DEVICE_BACKEND_AUTOLOAD=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -c 'import torch, transformers; print(torch.__version__, transformers.__version__)'
python -m cli.inference.throughput_optimizer --help
```

参考[模型与权重来源](Qwen3.8-flash-next/README.md#权重来源)，把对应版本的 `config.json` 放到本地模型目录。本例仿真读取模型结构，线性层与 KV 精度由参数指定。核对 `model_type=qwen4_exp`、`text_config.num_hidden_layers=48`，再将下面的 `MODEL_DIR` 换成配置所在目录的绝对路径。

### 2. 分别搜索纯 P 和纯 D

在上述 msModeling 源码根目录，用同一个 Bash 会话执行。示例按每卡 96 GiB 预留 9.6 GiB，将线性量化选项设为 `MXFP4`，主 KV 设为 `INT8`。TP、EP、PP 分别表示张量并行、专家并行和流水线并行，DP 表示数据并行。

```bash
MODEL_DIR=/path/to/Qwen3.8-Flash-Next
common=(
  "$MODEL_DIR" --device ATLAS_950_486T_96G --num-devices 4
  --input-length 16384 --output-length 1024 --prefix-cache-hit-rate 0
  --disagg --compile --reserved-memory-gb 9.6
  --quantize-linear-action MXFP4 --quantize-attention-action INT8
  --tp-sizes 1 2 4 --ep-sizes 1 2 4 --pp-sizes 1 2
  --dump-original-results --jobs 2 --log-level info
)

# P1 只设置 TTFT，按输入吞吐选点
python -m cli.inference.throughput_optimizer "${common[@]}" \
  --ttft-limit 2000 > p1.log 2>&1

# D1 只设置 TPOT，按有效输出吞吐选点
python -m cli.inference.throughput_optimizer "${common[@]}" \
  --tpot-limit 20 --speculative-method mtp \
  --num-speculative-tokens 3 --acceptance-length 2.1 > d1.log 2>&1
```

`--jobs 2` 控制本机的搜索进程数，`--num-devices 4` 指目标设备数。在 `--disagg` 模式下每次只给一个时延门限，单位是毫秒。P1 命令沿用归档的 `--output-length 1024`，只评估首 token。切换到 P2 或 D2 时将输入改为 `131072`，P2 使用 `--ttft-limit 15000`，D2 保持 `--tpot-limit 20`。P3 在 P2 基础上将命中率改为 `0.9`、TTFT 门限改为 `7000`。

### 3. 复核选点

分别查看 `p1.log` 和 `d1.log`。先排除剩余显存为负或平均时延不低于门限的候选，再按相同物理卡数下的阶段吞吐从高到低排序。以下是[归档中的 A5 四卡参考点](Qwen3.8-flash-next/results.md)，两组均选中 TP1 / PP1 / DP4 / EP4。日志里的 `Output Throughput` 是整组吞吐，纯 P 和纯 D 统计的 token 不同。

| 场景 | 全局并发 | 平均时延 | 整组吞吐 | 每物理卡吞吐 |
|---|---:|---:|---:|---:|
| P1 | 8 | TTFT 1,465.0156 ms | 89,467.99 | 22,367.00 输入 TPS |
| D1 MTP3 | 456 | TPOT 19.9067 ms | 22,906.85 | 5,726.71 输出 TPS |

纯 D 单卡输出 TPS = 全局并发 × 1,000 ÷ TPOT（ms）÷ 物理卡数。代入日志里的 TPOT，`456 × 1,000 ÷ 19.906708061346116 ÷ 4 ≈ 5,726.71`。

Qwen3.8 的 MTP3 假设每步接受 2.1 个草稿 token，平均接受率 70%，加上目标模型输出后共 3.1 个有效 token。TPOT 已包含这项收益，换算时无需再乘 3.1。

回到 `Qwen_Simulation` 根目录，可以直接查出原始命令和对应的日志行。归档把本地路径换成了占位符，原命令中空的 `--ep-sizes` 在该版本按 2 的幂展开，示例显式写出 1、2、4。

```bash
archive=Qwen3.8-flash-next/raw/pytorch210-and-audit.tar.gz
case_dir=decode210/scan/D16K_A5_4_mtp3
tar -xOf "$archive" "$case_dir/command.txt"
echo
tar -xOf "$archive" "$case_dir/run.log" | grep -F 'TPOT: 19.9067'
```

## 比较结果前的检查

- **核对显存与 KV 精度**时，先区分平台和结果组。Qwen3.8 的 A3、A5 预算为可见显存的 90%，主 KV 为 INT8（C8）。H20、H200 按 95% 估算。`scan` 中的 NVIDIA 对照用 FP8（C8）。`nv` 主结果在 BF16 底图上把主 KV 按 NVFP4（0.5625 字节/元素）、Indexer 按 FP8（1 字节/元素）折算容量和读取量。仅执行归档中的 `--quantize-attention-action DISABLED` 无法重现这项修正。
- **更换仿真环境后**，若 TPOT 明显偏高，先固定并发、并行策略和精度，对照 [PyTorch 环境与 MoE 融合记录](Qwen3.8-flash-next/moe-fusion-audit.md)及 [Issue #4](https://github.com/Karryking3/Qwen_Simulation/issues/4)，检查 grouped matmul 与 SwiGLU 是否融合。
- **每轮搜索结束后**，保存仿真器提交号、软件版本、模型配置、完整命令、退出状态和日志。复核最优点及相邻并发的显存、时延和吞吐。“最优”指本轮搜索范围内满足约束的最高吞吐，实际部署还需用目标硬件和流量验证。
