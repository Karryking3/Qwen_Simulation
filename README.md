# Qwen_Simulation

这个项目用推理性能仿真评估 Qwen 模型在昇腾 A3、A5（950DT）和 NVIDIA H20、H200 上的部署方案。给定上下文长度、显存预算和时延目标，比较不同并行策略能承载的并发和吞吐，再通过逐层耗时、算子调用和带宽利用率定位瓶颈。

| 模型 | 先看结果 | 复核数据 |
|---|---|---|
| **Ascend A5 实测校准 (2026-12-17, C8/C4)** | [校准说明与核心结论](A5-C8-C4-Calibration/README.md) · [完整评测报告](A5-C8-C4-Calibration/CALIBRATION_AND_C8_C4_REPORT.md) | [9 锚点实测误差表](A5-C8-C4-Calibration/data/validation_anchors.csv) · [全部新版数据 CSV](A5-C8-C4-Calibration/data/) · [源码补丁与脚本](A5-C8-C4-Calibration/patches/) |
| Qwen3.8-Flash-Next | [四卡、单机 8 卡与双机 16 卡对比](Qwen3.8-flash-next/README.md#最终结果) · [全部 98 组结果](Qwen3.8-flash-next/results.md) | [逐层 MFU、MBU 和 Top 15](Qwen3.8-flash-next/layers/README.md) · [原始命令、日志与轨迹](Qwen3.8-flash-next/raw/pytorch210-and-audit.tar.gz) · [MoE 融合复核](Qwen3.8-flash-next/moe-fusion-audit.md) |
| Qwen4-35B-A3B | [部署仿真与逐层报告](Qwen4-35b-a3b-Simulation/deployment/README.md) · [历史基线（含 H200 和 A3 单 die）](Qwen4-35b-a3b-Simulation/性能仿真.md) | [回放方法与假设](Qwen4-35b-a3b-Simulation/deployment/replay/README.md) · [950 历史压测与留出验证](Qwen4-35b-a3b-Simulation/deployment/replay/fit_cases.csv) · [逐层附件](Qwen4-35b-a3b-Simulation/deployment/layers/) |

- [本地复算](#本地复算)只需 Python 3.9 及以上版本的标准库和 CPU，无需 GPU、NPU 或模型权重。
- [重新仿真](#重新仿真)适用于更换硬件、模型或并行策略，需要另行准备 msModeling 和模型配置。

## 2026-12-17 Ascend A5 实测校准与 C8/C4 新版数据

基于 3 份 Ascend PyTorch Profiler 实测轨迹与线上 vLLM 日志，对 `Qwen4-35B-A3B` 与 `Qwen3.8-Flash-Next` 在 Ascend A5（`ATLAS_950_486T_96G`）上的仿真模型进行了源码级与物理参数校准，并重跑了 **`C8 (W4A8C8)` / `C4 (W4A4C4)`** 全量数据（详见 [A5-C8-C4-Calibration/README.md](A5-C8-C4-Calibration/README.md)）。

- **校准了什么**：
  1. **结构性 Bug 修复**：补全 `qwen4_exp` / `qwen4_moe` 的 `cache_position` 与 GDN KV 排除列表，修复 Decode 误走 `chunk` 及 MTP3 展平导致 GDN 状态数 3 倍放大的问题；补充 PLE DDR lookup 算子、QSA MXFP8 (`1.03125 B`) / MXFP4 (`0.53125 B`) KV 字节率、QSA Indexer 4-Head TP 复制与 +1 MTP Prefill 层开销。
  2. **物理算子与通信效率校准**：在 [a5_qwen4_calibration.py](A5-C8-C4-Calibration/patches/a5_qwen4_calibration.py) 中标定 PLE DDR、QSA GBSA/Indexer、GDN Recurrent/Chunk、HC、MoE GMM SwiGLU、BF16 vs MXFP Linear 及 4 卡 EP4 AllToAll（`16 us + 135 GB/s`）物理模型。
  3. **真实服务与 HBM 池化对齐**：对齐 ModelSlim 混合精度（[calib_quant.py](A5-C8-C4-Calibration/scripts/calib_quant.py)）、MTP2 实测接受率及 `vllm-ascend` `Qwen4KVCacheLayout`（[cache_slab.py](A5-C8-C4-Calibration/scripts/cache_slab.py)）。
- **校准精度**：9 组实测 Profiling 锚点误差由未校准前的 **`-14.61% ~ -54.66%`** 全部收敛至 **`-4.82% ~ +4.60%`** 以内（[validation_anchors.csv](A5-C8-C4-Calibration/data/validation_anchors.csv)）。
- **新版 C8 vs C4 核心结论**（`TPOT <= 20 ms`, `MTP2_real`）：
  - **Qwen4-35B-A3B（单卡 `TP1/DP1/EP1`）**：D1（`16K+1K`）下 `C8_std` 为 `5,643.1 tok/s`，`C4_std` 达 `5,999.8 tok/s`（对齐接受率 `2.50` 可达 `6,556.1 tok/s`）；**D2（`128K+1K`）** 下 `C4_std` 将并发从 `32/35`（C8，`2,856.2/3,016.3 tok/s`）释放到 `56/61`，吞吐跃升至 **`4,110.9 / 4,290.2 tok/s`（`+43.9% / +42.2%`）**。
  - **Qwen3.8-Flash-Next（4 卡 `TP1/DP4/EP4`）**：D1 上 `C8_std` 为 `2,292.0/card`、`C4_std` 为 `2,442.7/card`；**D2（`128K+1K`）** 上 `C4_std` 凭翻倍 KV 容量（`164/180` vs `84/92` 路）达 **`2,153.8 / 2,266.5 tok/s/card`（4 卡 `8,615.0 / 9,066.1`，相比 C8 `+58.7% / +56.8%`）**。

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

在终端克隆仓库。以下两组命令均从仓库根目录执行，输出写入临时副本，保留原始文件。

```bash
git clone https://gitcode.com/yuyinkai1/MindStudio-Modeling_1120
cd Qwen_Simulation
```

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
