# 4.11 复算与重新仿真

[20 组实测对照及评审](review4_11/REVIEW.md) · [算子耗时模型](rerun4_9/README.md) · [4.11 贡献算法](review4_11/README.md) · [实测与仿真差额](review4_11/tables/decomposition_4_11.csv)

| 目的 | 从哪里开始 | 需要准备什么 |
|---|---|---|
| 核对 4.9 → 4.10 → 4.11 是否能从输入重建 | [完整复算](#完整复算) | Python 3.9 或更高版本，标准库和 CPU |
| 调整 MTP 采信率、时延、算子耗时或通信重叠，重新搜索 | [在已有计算图上重新仿真](#在已有计算图上重新仿真) | 同上，使用归档的 111 个图分片 |
| 用外部 TensorCast 重新生成同一组形状 | [重新生成计算图](#重新生成计算图) | 另备匹配版本的 msModeling、PyTorch CPU 环境及模型配置 |

前两种方式离线运行，无需模型权重、NPU、原始 profiling 包或访问正在运行的服务。以下命令使用 Bash。保留完整仓库目录结构，脚本依赖其他目录里的配置和历史校准输入。

## 开始

```bash
git clone https://github.com/Karryking3/Qwen_Simulation.git
cd Qwen_Simulation
python3 --version
cd Calibrated-Limits
work=$(mktemp -d)
echo "$work"
```

下文都从 `Calibrated-Limits` 目录开始，沿用同一个终端里的 `work`。每个输出目录都必须是新路径。重跑时重新设置 `work=$(mktemp -d)` 即可。使用 `-B` 避免写入 Python 字节码，保留断言检查，不加 `-O`。

## 完整复算

```bash
python3 -B reproduce.py --out "$work/replay"
head -n 3 "$work/replay/review4_11/tables/decomposition_4_11.csv"
```

[reproduce.py](reproduce.py) 按 [4.9 输入清单](rerun4_9/results/manifest.json) 校验 198 个文件，把需要的输入和脚本放入干净的临时目录，按以下顺序运行。上一步新生成的文件用于下一步，最后再与发布的表核对。

| 阶段 | 做了什么 | 在 `$work/replay/` 下查看 |
|---|---|---|
| 4.9 | 用历史校准参数、脱敏计时和计算图重算各布局、分块、发压和并发 | [22 张结果表](rerun4_9/results/) 对应 `rerun4_9/results/`，报告在 `rerun4_9/review.md` |
| 4.10 | 从候选中分别选出实测采信率和 75% 采信率下的最优点 | `comparison4_10/actual_mtp_4_10.csv` 和 `comparison4_10/fixed_75_4_10.csv` |
| 4.11 | 每组枚举 64 个时间组合，以 720 种顺序验证贡献，重搜各项敏感性 | `review4_11/results/` 中 6 张表、`review4_11/tables/` 中 2 张中文表及 `review4_11/review.md` |

成功时末行显示 `PASS: 32 CSV tables checked` 和逐字节相同的数量。查看 `verification.json` 可核对每张表。程序先比较字节，若运行环境引入末位差异，再核对字段、顺序、行数和数字（相对容差 1e-9，绝对容差 1e-6）。结构冲突或数值超差会报错。发布版在 Python 3.9.6 上复算，32 张表逐字节一致。报告正文包含针对归档结果的人工分析，新情景应读取自己的结果表。

**复算起点**是归档的计算图、服务统计、校准系数和算子样本。这里重建了工程仿真、两套对照和归因，未从原始采集日志重新提取数据或拟合所有早期版本。

### 快速检查和分步运行

只核验已发布数据的贡献、时延门槛和寻优结果，可直接运行第一条。后两条用于运行 4.9 的 20 个测试和公开命令行的两组回归测试。

```bash
python3 -B review4_11/verify.py
(cd rerun4_9 && python3 -B -m unittest discover -v)
python3 -B -m unittest -v test_public
```

需要逐步定位问题时，使用下列命令。这里 4.10 读取新算出的 4.9 结果。单独运行 `stress.py` 使用仓库中的 4.9 和 4.10 基准，单独运行 `report.py` 使用仓库中的 4.11 结果。需要从头接续重建时用上方的 `reproduce.py`。

```bash
python3 -B rerun4_9/run49.py --out "$work/result49"
python3 -B compare410.py --input "$work/result49" --out "$work/compare410"
python3 -B review4_11/stress.py "$work/stress411"
python3 -B review4_11/report.py "$work/tables411" "$work/review411.md"
```

## 在已有计算图上重新仿真

[simulate.py](simulate.py) 根据给定假设重新计算核耗时、通信暴露时间、流水与稳态窗口。每次重新筛选满足显存和时延要求的候选。全部运行一次会评估 69 个纯 P 布局与分块组合、18 个纯 D 布局。默认使用各组实测采信率。

### 两种口径各跑 20 组

```bash
python3 -B simulate.py --out "$work/observed"
python3 -B simulate.py --mtp 0.75 --out "$work/fixed75"
cat "$work/fixed75/summary.csv"
```

输出目录内的 `scenario.json` 保存输入假设和图摘要，`candidates.csv` 列出每个布局的最优点或淘汰原因，`summary.csv` 每个场景只保留最高达标 TPS。出现 `no_feasible_layout` 代表本轮候选均未达标。不会用 0 TPS 代替，也不会沿用旧结果。

### 示例一　调整纯 D 的采信率

```bash
python3 -B simulate.py --model Q4 --platform A3 --case D1 \
  --mtp 0.80 --out "$work/d80"
cat "$work/d80/summary.csv"
```

同一组历史实测为 2,824 TPS/卡，实测采信率约 56.43%。仿真保持该采信率约为 4,300，固定 75% 约为 6,277，改为 80% 后约为 **6,879 TPS/卡、129 并发、平均 stable TPOT 19.970 ms**。输入 `0.80` 表示接受 80% 的草稿 token。仿真同步改变每步有效产出和受采信率影响的 GDN 提交代价，再重新选择客户端数。客户端数不等于同时解码的请求数。

### 示例二　检验纯 P 算子时间偏乐观的影响

```bash
python3 -B simulate.py --model Q4 --platform A3 --case P1 \
  --time-scale HC=1.30 --time-scale GMM1=1.20 --out "$work/p-slower"
cat "$work/p-slower/summary.csv"
```

保持其他假设不变，将 HC 低秩矩阵时间增加 30%、GMM1 时间增加 20%。预计从 37,300 降到 **35,866 输入 TPS/卡**。这里的比例只作用于指定算子。仿真会重算最忙 PP 段、暴露的 EP 通信、未分类时间和允许的发压速度。将 `HC` 改为 `AuxHC` 可单独测试 HC 合并操作。

### 示例三　放宽 TPOT 并取消主干 EP 重叠

```bash
python3 -B simulate.py --model Q38 --platform A5 --case D2 \
  --mtp 0.75 --gate-ms 50 --no-ep-overlap --out "$work/d50"
cat "$work/d50/summary.csv"
```

预计约 **2,167 TPS/卡，198 并发**。这个结果同时改变了时延限制与通信策略。要分辨两项影响，应在不同新目录里每次只改一个参数。

### 参数和输出字段

| 参数 | 含义 |
|---|---|
| `--model Q4` 或 `Q38` | Qwen4-35B-A3B 单侧 1 张物理卡，Qwen3.8-Flash-Next 单侧 4 张 |
| `--platform A3` 或 `A5` | A3 752T 每物理卡双 die，A5 486T 每物理卡单设备 |
| `--case P1/P2/P3/D1/D2` | 每次传一个标签。省略模型、平台或场景选择时遍历该维度 |
| `--mtp observed` 或 `0…1` | 纯 D 的采信率。A3 MTP3、A5 MTP2。全矩阵执行时纯 P 不受影响 |
| `--gate-ms` | 单个场景的严格平均时延门槛，单位 ms。需同时指定 `--case` |
| `--time-scale 名称=倍率` | 正的时间倍率，支持重复传不同算子。0.8 表示耗时减少 20%，受算子物理下界约束。名称区分大小写，完整列表见 `python3 -B simulate.py --help` |
| `--no-ep-overlap` | 不隐藏主干 EP 传输时间，保留其他依赖和各自通信开销 |
| `--graphs-dir` | 指向与四份原采样计划匹配的新图目录。默认读取仓库的归档图 |
| `--out` | 必填的新目录，避免覆盖已发布结果 |

纯 P 只输出 1 个 token。P1 为 16K、P2 为 128K、P3 为 128K 前缀命中约 90%，平均 TTFT 分别严格小于 2,000、15,000、7,000 ms。`rr` 是发压速度，`done_qps` 是实际完成速度。PC90 的 `tps` 按全长计等效输入，`recompute_tps` 按未命中部分计。P3 的各平台命中长度保留原有块对齐差异。

纯 D 为 P 端预热、D 端无前缀复用的单前缀工作负载，D1 为 16K，D2 为 128K，均输出 1,024 个 token。默认按 AISBench stable 窗口的平均 TPOT 严格小于 20 ms 选点。Qwen4 按相对请求时序回放，Qwen3.8 只用汇总窗口估算平均驻留，缺少峰值和逐请求全程预测。Qwen3.8 A5 D1 的实测 TPOT 记为 20.0 ms，按原门槛未通过。

`tps` 均按当前一侧物理卡数归一，D 为有效输出。并发、平均解码和容量按整组统计。`vs_history_pct` 相对原始压测，`historical_pass` 按这次指定的门槛判断，改约束后不能将差额全部解释为算子优化。所有情景是离线预测，未证明新方案上卡可达。

## 重新生成计算图

只有需要验证建图环境或刷新同一形状的底层图时才走这一步。以下是外部 msModeling 的 CPU 建图路径，依赖 Bash、Git、uv 和能获取相应依赖的环境。使用本仓库的本地配置。示例按历史源码版本与锁文件配置，未在本次发布环境重新安装完整建图环境。

从 `Calibrated-Limits` 出发，先准备与本仓库并列的源码目录。已有对应版本时跳过克隆，设置 `MSMODELING_DIR` 指向已有目录即可。

```bash
export SIMULATION_ROOT="$(cd .. && pwd)"
export MSMODELING_DIR="$(dirname "$SIMULATION_ROOT")/MindStudio-Modeling_1120"
git clone https://gitcode.com/Erkong/MindStudio-Modeling_1120.git "$MSMODELING_DIR"
(
  cd "$MSMODELING_DIR" &&
  git checkout 3278eebdf8e95a046891d6ff8bbedf445147c123 &&
  uv sync --frozen --python 3.12
)
export PYTHONPATH="$MSMODELING_DIR:$SIMULATION_ROOT/A5-C8-C4-Calibration/scripts"
graph_python="$MSMODELING_DIR/.venv/bin/python"
"$graph_python" -c 'import torch, transformers, tensor_cast; print(torch.__version__, transformers.__version__, tensor_cast.__file__)'
```

检查导入位置与所选源码一致。该版本 Python 3.12 的锁文件对应 PyTorch 2.10、Transformers 5.26。建图只需要 CPU。先分别试跑两个独立进程，再跑四份计划。采样脚本从当前目录读取源文件摘要，必须在 `rerun4` 下执行。

```bash
graphs=$(mktemp -d)
(
  set -e
  cd rerun4
  "$graph_python" -B graph_a3.py Q4 P1 1 2 1 1 7680 7680
  "$graph_python" -B graph_a5.py Q38 D2 2 1 2 39 3 131581
  for part in raw1 raw2 raw3 raw4
  do
    "$graph_python" -B scan.py --workers 2 --plan "$part/plan.json" --out "$graphs/$part"
  done
)
python3 -B simulate.py --graphs-dir "$graphs" --out "$work/new-graphs"
```

四份计划合计 111 个分片、2,720 行，包含中段和输出末端显存检查。单独运行默认计划会缺少部分形状。入口会检查四份计划、图形状与生成脚本摘要。新图仅替换设备网格，历史压测、校准与原有算子模型仍保留。新增模型、输入长度、拓扑集合、硬件或草稿步数时，需要同步调整采样计划、内存与算子模型，并重新提供校准依据。不要直接修改发布数据和摘要来绕过检查。

## 数据与发布范围

- 公开输入保留模型结构、精度、算子形状、聚合计时、容量、采信计数和复算需要的相对请求时刻。A3 主 KV 为预填 BF16、解码 INT8，A5 主 KV 为 MXFP8，Qwen4 A5 D 沿用 1,152 块长。没有采用 1.3 倍硬件折算。
- 请求标识只用组内序号。已去除历史任务 ID、来源评论地址和时间、构建环境、原采集文件名等标识。仓库保留 3 个归档别名和完整性摘要。没有上传请求文本、生成内容、权重、运行日志、原始采集包或凭据。
- 算子计时是基于有效计算和访存的工程估计。有效字节比率与硬件实测带宽利用率不同。跨模型效率迁移、HC 低秩投影、专家 GMM、KV 复用和通信重叠仍有不确定性。详见[按形状核对](review4_11/results/shape_check.csv)和[组合敏感性](review4_11/results/stress.csv)。
- `rerun4` 到 `rerun4_8` 只保留本轮计算依赖的历史模块和快照。需要复算 4.11 时使用本页入口，部分早期版本的独立实验命令依赖未发布的原始资料。
- 出现 `Source file missing or changed` 时核对仓库版本、相对目录和文件换行。通过 Git 获取完整仓库并保留原始换行，避免电子表格软件改写 CSV。新假设通过 `simulate.py` 参数传入。
