### 独立结果 Double Check 总裁决：**`PASS_WITH_NOTES`**
**（Batch `b03` 全量 7 项 MFU/MBU 与 128K Prefill 分 chunk 耗时校准修复 100% 物理自洽并与外部实测闭合，准予放行；附 3 项物理边界与条件估计护栏，其中 16K Decode 因 `TGR` 切入 `l=0` 理想重叠下界带来的 `+14.0%~+15.4%` 乐观上限须在引用成绩时显式标注）**

- **完整性与只读零污染核验（已验证事实）**：[SHA256SUMS](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/SHA256SUMS) 覆盖的 65 个载荷文件 + 清单自身共 **66/66 文件校验全绿**；`.12` 正式产出的 [roofline.csv.gz](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/roofline.csv.gz)（`509,311` 行）与本地预验副本逐行比对最大相对误差仅 `3.16×10⁻¹⁶`（双精度 1 ULP）；[summary_f0_f3.csv](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/summary_f0_f3.csv) 等 25 个汇总/报告文件字节级完全一致。外部对账全程在隔离暂存区完成，原目录零写入。

---

### 一、7 项修复在 `roofline.csv.gz` 与 `summary_f0_f3.csv` 中的物理自洽性核查

对比 `b02` 与 `b03` 的 [run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L615-L1115) 及 [verify.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/verify.py#L196-L552)，原验收门禁零放宽，7 项修复逐行复算全部闭合：

| # | 修复项 | 核心物理公式与 `roofline.csv.gz` 核验事实 | 受限源 / 指标变化与自洽判定 |
|---|---|---|---|
| **1 & 2** | **QLIv2 & LIv2 Decode K 复用、有效行与受限源切换** | 依据 `.37` CANN `9.3.0.P253` 源码（`S1_BASE_SIZE=4`、`DealActSeqLenIsZero`），`verify/draft1 (q=3)` 同请求复用压缩 `K` 与 `K-scale`（`rho=1`），剔除图补齐空槽（`valid = active×q ≤ T`），计入 Cube `M=16` 对齐（`F_use = 1024×pairs`、`F_exec = 4096×unique`）；`GBSA` Decode 保持逐 query 独立读取（`rho=0`，仅剔除空槽）。 | **108 条超物理带宽地板告警（`t_m > observed_us`）100% 归零**：C8 128K `draft1 LIv2` MBU 从超光速 **`101.94% → 33.02%`**（C8 16K `94.53% → 31.66%`）；128K `verify QLIv2` MBU C4 **`25.26% → 8.23%`**、C8 **`60.41% → 19.59%`**。<br>**受限源精确分化**（与前期理论预言一致）：① `q=3` 下 **C4 128K、C4 16K、C8 16K `QLIv2` 100% 从 `HBM` 切换为 `vector (v/1.5)`**；② **C8 128K `verify QLIv2`** 贴近交界（`t_m=38.84` vs `v/1.5=38.97 μs`），按活跃桶分化为 **`HBM: 390 / vector: 280`**；③ **C8 `draft1 LIv2`（BF16）及全部 `draft2 (q=1)` Indexer** 保持 **`HBM`** 受限。 |
| **3** | **TGR 双投影 FLOPs 与 HBM vs GM 分离** | 补齐双投影计算量 `F_use = 4×valid×8192×256`、`F_exec = 4×align(T,16)×8192×256`、`P_dtype = 432 TOPS`；Roofline 带宽下界 `t_m` 严格只用最低外部 HBM 流量 `B_est`（128K P 单次 `176.32 MB`），`B_gm_est` 独立按 `2D 128×128 + BF16 norm/down/up workspace` 建模（单次 `1648.52 MB`，`L2_hit_implied = 87.9%`）。 | 128K P 下 `MFU_use = 41.06%~41.62%`，`MBU_est = 10.3%~10.5%` vs `MBU_gm_est = 96.4%~97.7%`；既解释了历史 Memory PMU 高读数，又避免了把片上 L2/GM 重复读写误算进 HBM 地板 `t_m`。 |
| **4** | **矩阵乘 HBM vs GM 分块流量与 32 核峰值统一** | 锁定 A5 32 核峰值 `27 (FP32 HF32=NO) / 216 / 432 / 865 / 1730 TOPS` 及精确 `H = 4×1024⁴ B/s`；`MatMulV3 / QuantBatchMatmulV3` 按 `256×256`（FP32 `128×128`）、`GroupedMatmul` 按每活跃专家 `256×128` 独立计算 `B_gm_est`，`t_m` 保持 `B_est / (0.85H)`。 | 全表 `509,311` 行 **`MFU_use > 100%` 为 0 条**：C4 `MatMulV3 FLOAT (HF32=NO)` `MFU_use = 91.63%~97.93%`（`27 TOPS` 严丝合缝）；`QBMM FP8` 峰值 `865 TOPS` 下 `MFU_use ≤ 98.33%`（消除了外部旧 28 核 `756 TOPS` 口径导致的 `112.5%` 超光速伪影）。 |
| **5** | **Triton HC 7 类算子 0 缺失字节** | 对 `inputs/outputs = N/A` 的 7 类 HC 核按图行数 `T`、`d=8192` 与 FP32 norm 权重推导 `inferred_shape` 与读写字节。 | 全量 **`42,918` 条** HC 调用 `B_est > 0` 覆盖率 **100%**（0 缺失）。（全表剩余 `B_est=0` 仅限 AI_CPU 元数据及未暴露张量跨度的辅助 prepare/store 小核，均走残差冻结，零虚假加速）。 |
| **6** | **GDN 等效 FLOPs** | 对实测含 Cube 指令的 `MIX_AIC` 核（P 阶段 `ChunkGatedDeltaRuleFwd` `mr≈0.39`、D 阶段 `gdn_recoverssm_verify_chunked_kernel` `mr≈0.047`）赋予递推等效 `F_use = F_exec = 6×valid×32×128²`（每状态元素 3 MAC）、`P_dtype = 432 TOPS`；纯 Vector 的 `commit / plan / prepare / gating` 保持 `P_dtype = 0`。 | 严格遵守 [DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L90)“不给纯 Vector 核套 Cube 峰值”原则；128K P `ChunkGatedDeltaRuleFwd` 等效 `MFU_use = 13.08%`。 |
| **7** | **128K Prefill 按 chunk 校准 `Bcal`（误差 < 3%）** | 在 `128k-1-pure-p` 中对 `QLIv2 / LIv2 / GBSA / Cast` 按训练段（C4 chunks 1–4，C8 chunks 1–6）做等权非负最小二乘回归（Indexer 因果对数、`GBSA` 边际衰减判别 `union_log` vs 局部线性、C4 FP32 `8192×2×256 Cast` 随历史指针跨度回归），盲测外推至留出段（C4 chunks 5–7，C8 chunks 7–9）。 | 4 条曾超 `-12%~-27%` 的重灾路径全面收敛：<br>• C4 `QLIv2`：全量 `-26.63% → -0.47%`（留出 `-0.80%`）<br>• C4 `Aux/Cast`：全量 `-23.85% → -0.47%`（留出 `-0.86%`）<br>• C8 `draft1 LIv2`：全量 `-19.45% → +0.88%`（留出 `+1.91%`）<br>• C8 `GBSA`：全量 `-12.76% → -2.21%`（留出 `-1.79%`）<br>7 组留出算子累计偏差最大 **`1.91%`**，21 个留出 `chunk × Type` 单点最大 **`+2.87%`**（C8 chunk 9 `LIv2`），**全部 `< 3%`**，且无测试集穿越（`h_max_train < h_test`）。 |

---

### 二、`comparison_1229/audit.py` 只读重跑与外部数据对账结论

将 [audit.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/comparison_1229/audit.py) 重定向至 `b03/results` 与隔离暂存区执行全量对账，**外部 Decode `70,714` 条调用与 Pure-P 事件 `missing = 0, unjoined = 0` 全部断言通过**，所有差异均已闭合或有明确物理根因：

1. **外部 Decode 对账（`decode_20261229/calls.csv`）**：
   - **字节 100% 精确闭合（`bytes_ratio = 1.00000`）**：`TGR` 及全部 7 类 Triton HC 核（`Combine`、`CombineNorm`、`CombineNormSeg`、`RMS`、`SiLU`、`SiLUInject`、`GateMix`）与 [analyze.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/decode_20261229/analyze.py#L72-L92) 逐字节相等。
   - **Indexer / GBSA 的 `2%~8%` 良性差异（`bytes_ratio = 0.919 ~ 1.033`）**：完全由两项物理精化完全解释：① [analyze.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/decode_20261229/analyze.py#L64-L69) 按补齐图行数 `T` 和固定 `L` 计费，而 `b03` 按真实非空槽 `valid` 剔除了 `sequsedK==0` 哑行（如 `128k` 下 `T=201→195`、`mtp2 T=72→65`，比率 `65/72 = 0.903`）；② `b03` 额外计入了真实页表与 `4096 B` 元数据（`16k` 无哑行 `valid=T=384` 时比率 `+3.2%`）。
   - **MFU 峰值比恒等式**：`b03` 与外部旧表的 `MFU` 比值恒为 `378/432 = 756/865 = 1512/1730 = 0.874~0.875`，即 28 核旧常数切至 `.37` 真实 32 核 `486T` SKU 的确定性比例因子。
2. **历史 `.12` Memory PMU 对账（`ledgerprof.tsS07Z` & `UnionGBSA-1225`）**：
   - **`B_gm_est` 与历史实测 GM 流量高度吻合（误差 `< 10%`）**：128K Pure-P 下，`TGR` 估算 `1648.52 MB` vs 历史 `ledger` `1521.83 MB (C4, +8.33%)` / `1636.88 MB (C8, +0.71%)` / `1225` `1737.7 MB (-5.1%)`；`QuantBatchMatmulV3` C4 `-0.71%`（`616.75 vs 621.15 MB`）、C8 `+6.65%`（`662.44 vs 621.13 MB`，含跨版调用数 `1215 vs 1305` 形状权重微差）；`MatMulV3` C4 `+4.26%`、C8 `-3.47%`；同形 `GroupedMatmul` 为 C4 `GMM2 +9.14%`（注：C4 按算子名汇总表显 `843 vs 638 MB` 是因历史 `ledger` 仅记录了 `GMM2` 而 `b03` 含 `GMM1+GMM2`）、C8 `GMM1 +7.78%`、C8 `GMM2 -7.73%`。
   - **两处历史跨版差异均已定位一手证据**：① C4 `QLIv2` 逻辑 HBM `1017.5 MB` vs `1225` `1330.5 MB`（同为 `S1=4`，多核分块额外重读约 `24%`）合理，而与 `ledger` `382.8 MB` 相差 `2.66×` 源于历史 `ledger` 使用实验版 `Wave31 (S1=32)`，当前 `.37` 容器实核 [r369.log](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03-local/r369.log) 已证实运行的是 `S1=4`；② `Union GBSA`（`HBM/ledger = 0.62~0.69`，`HBM/1225 = 0.89~0.92`）源于 `B_est` 仅计理想 L2 复用下界且沿用 Qwen3.8 L11 p50 并集代理，不含多核 L2 驱逐重读。

---

### 三、10 组 `F0-limit` 与 `F3` 新成绩核查与 3 项放行护栏（Notes）

核查 [summary_f0_f3.csv](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/summary_f0_f3.csv) 与 [search.csv.gz](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/search.csv.gz) 全部 10 组×5 阶段记录：
- **零倒挂、零越界**：10/10 组严格满足 `TPS(Bcal) ≤ TPS(F0-limit) ≤ TPS(F3)`，13 项反例突变与 13 项吞吐倒挂注入测试 100% 拦截；全部 `F0-limit` 与 `F3` 均满足 `feasible = 1`、TTFT/TPOT SLO 裕量为正、KV 占用不超池。
- **并发 `cc` 变动物理可解释**：`c8/128k-1-pure-p` 的 `F3 cc` 从 `96 → 20`、`c4/128k-1-pure-p` 从 `64 → 128`，经查 [search.csv.gz](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/search.csv.gz) 是因单槽串行（`slots=1, waiting=0`）在最优 `RR` 下 `CC ∈ {20,32,64,96,128}` 的 3-seed 平均 TPS 差距仅 `0.0006%~0.005%`（远小于 `0.5%` 同分阈值），触发了 [DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L113) 的最低时延/最小负载 tie-break，无任何搜索抖动隐患。

**定为 `PASS_WITH_NOTES` 的 3 条必读边界（汇报与下游消费时须附带说明）**：

1. **【关键新发现】`TGR`（及 `GDN`）切入 `P > 0` 无启动保护（`l=0`）分支带来的 16K Decode `+14.0% ~ +15.4%` 乐观上限效应**：
   - **实测偏差拆解**：此前仅修 Decode Indexer K 复用时，`c4/16k-1k-pure-d` 与 `c8/16k-1k-pure-d` 的 `F0-limit/F3` TPS 较 `b02` 仅提升 `+0.31%` 与 `+1.21%`；但在 `b03` 中分别跳升了 **`+13.99%`（`14293 → 16293 tok/s`，TPOT `-12.54%`）** 与 **`+15.36%`（`13760 → 15874 tok/s`，TPOT `-13.53%`）**，同时 `V1.5` 较 `b02` 回落 `-6.24% / -6.25%`；6 组 Prefill `F3` TPS 亦同步上浮 `+4.07% ~ +5.73%`。
   - **根因与物理评估**：`TextGatedResidual`、`ChunkGatedDeltaRuleFwd` 与 `gdn_recoverssm_verify_chunked_kernel` 均为 `MIX_AIC` 核。`b02` 因 `P=0` 将其归入纯 Vector 残差冻结分支（冻结了 `cal - v`）；`b03` 补上 `P = 432 TOPS` 后，它们与 `MatMulV3 / GBSA / QLIv2` 口径统一：退出纯 Vector `V1.5` 档，并在 `F0-limit` 取无 `l` 理论下界 `max(t_c, t_m, v/1.5)`（这也合理消除了 `b02` 中融合 `TGR` 在极限档反而比非融合 Split HC 慢 `3×` 的物理倒挂）。**但在 16K Decode 小批量（`T=384`，每步高达 84 次 `TGR`）下**，单次实测 `Bcal = 64.25 μs` 中 `mac = 10.53 μs, vec = 19.00 μs, t_m = 4.37 μs`，其余 **`~34.7 μs/call` 为核启动 + MTE + 两次 `AIC↔AIV` 跨核同步延迟（`l + s`）**。`l=0` 下界将其从 `57.9 μs` 压至 `12.66 μs`（单步省 `~3.8 ms`）。**证伪条件/工程警示**：若不实施跨算子深度融合或消除 `TGR` 内部 `AIC↔AIV` 串行同步，仅靠单核访存/指令调优无法兑现这 `~3.8 ms/step`（单核保留同步开销的保守下界接近 `cv_high ≈ 24.9 μs` 至 `35+ μs`）。
2. **服务级原总门禁状态（[verify.json](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/verify.json) `verdict = NEEDS_FIX, exit = 1` 属既有基线边界，非 `b03` 退化）**：
   - 10 组 `Bcal vs B0` 服务级 TPS MAPE 为 `6.0206%`（与 `b02` 的 `6.0199%` 持平，略超 `5%` 原门禁；主因 `c4/128k-1k-pure-d 18.28%` 与 `c8/16k-1k-pure-d 11.84%` 采样步活跃请求数与长窗稳态分布偏移，以及开环 P 排队区对微小服务率偏差的非线性放大），因此 [summary_f0_f3.csv](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/summary_f0_f3.csv) 全行标为 `conditional` 属实事求是。
   - 算子级告警由 `15,456` 降至 `15,345`（`LIv2` 减少 111 条，剩余 5 条为 `c8/16k-1-pure-p` 未做分 chunk 回归导致第 2 chunk HBM 地板 `437.7 μs` 高于两段均值 `Bcal 380.7 μs`，但仍严格低于该次实测 `538.9 μs`）；其余主力告警 `GroupedMatmul`（`10,968` 条）源于 Decode 下 `touched = min(rows, 256)` 均匀满触及代理高估了偏斜路由的权重读取量，方向**偏保守（压低了 Decode MoE 极限提速，绝无假加速）**。
3. **128K Pure-P 后半段外推与跨代代理待验证项**：
   - 当前 128K Pure-P 原始包仅覆盖前 7 段（C4，`56K`）与前 9 段（C8，`72K`），chunks 10–16 的 `Bcal` 斜率（尤其 `Union GBSA` 并集饱和曲线）属模型外推；Prefill `Union8×4` 并集基数（Qwen3.8 L11 p50 代理）与矩阵分块 GM 模型建议在下一轮具备 `.37` 同版硬件 Memory PMU 与满 128K 16-chunk trace 时做最终实测闭环。

---

### 四、沉淀可复用规则（供后续 Batch 沿用）
1. **`MIX_AIC` 复合核定价双栏铁律**：凡为 `MIX_AIC` 融合核新增 `P_dtype > 0`，必须同步检查小 `T` 下 `Bcal - (mac + vec)` 的启动/跨核同步残差占比；当 `l + s > 50% Bcal` 时，主表报 `l=0` 理想 Roofline（`cv_low`）的同时，必须并联参考 [cv.csv](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/cv.csv) 的串行上界（`cv_high`）评估单核真实可节省上限。
2. **HBM 地板与 GM/L2 流量严格正交铁律**：Roofline 耗时下界 `t_m` 永远只取必选外部 HBM 流量 `B_est / (0.85 H)`；多核分块重读与片上溢出回读一律单列 `B_gm_est / MBU_gm_est`，专用于对账硬件 GM PMU 与推导隐含 L2 命中率。

[教授-Carbon/Gemini Carbon (Medium)🐾]

AGY emitted undeclared native tool read_file