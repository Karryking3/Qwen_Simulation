### 独立过程 QA 终审裁决（Batch `b03`）

- **整批裁决（Batch `b03`）**：**`NEEDS_FIX`**（与 [verify.json](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/verify.json) 自身 `exit=1, verdict=NEEDS_FIX` 一致）
- **分项裁决（`b02` 遗留 7 项专项修复 + 数据/结构硬门禁）**：**`PASS_WITH_NOTES`**（7 项专项修复已在代码与冻结数据中真实闭环，无截断作弊、无代码级 test 集泄露、Decode Indexer 超 100% MBU 已清零；但全量 `roofline.csv.gz` 在非 Indexer 算子上仍有 5,593 条 `MBU_est > 100%`，且整批服务级校准与覆盖率门禁未通过）

---

### 一、逐项独立核验结果（已验证事实）

#### 1. 结构完整性与硬门禁（全部通过）
| 核验项 | 独立复核证据 | 结论 |
|---|---|---|
| **65/65 文件 SHA256** | 独立运行 `shasum -a 256 -c` 校验 [SHA256SUMS](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/SHA256SUMS)：`65/65 OK`（`RC=0`）；目录内文件数与哈希清单精确一致（65 vs 65，无遗漏/无多余未哈希文件）；[inputs.json](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/inputs.json) 记录的 4 个 runner 脚本哈希与 `b03/results/runner/*` 100% 一致 | **PASS** |
| **509,311 行零遗漏** | 直接解压计数 `calls.csv.gz`、`roofline.csv.gz`、`events.csv.gz`、`components.csv.gz`、`mapping.csv.gz` 均精确为 **509,311 行**；逐行 `(case, event_id)` 对齐 0 错误、0 NaN/Inf、0 负耗时 | **PASS** |
| **`T_stage = Top16 + Tail - O + G` 全量恒等式** | 独立验算 `stage.csv` 全量 **5,785 行**：自洽最大绝对误差 `2.74e-9 µs`（0 违规）；与 `top16.csv`（79,430 行）+ `tail.csv.gz`（481,230 行）交叉求和最大绝对误差 `1.16e-10 µs`（0 违规） | **PASS** |
| **10/10 组零吞吐倒挂** | 独立核对 [summary_f0_f3.csv](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/summary_f0_f3.csv) 全量 50 行（10 case × 5 stage）：10/10 均满足 `F3 >= F0-limit >= V1.5 >= Bcal`，**0 例倒挂**（其中 C4/C8 `16k-1k-pure-d` 中 `F3 == F0-limit`） | **PASS** |
| **13/13 反例门禁** | 核对 [verify.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/verify.py#L73-L99) 与 [verify.json](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/verify.json)：13 项 mutation（`unique`/`rank`/`tail`/`ple`/`shared`/`c4`/`window`/`reuse`/`accept`/`cv`/`A`/`B`/`C`）均通过独立子进程真实注入并拦截（均返回 `1`），无空壳 | **PASS** |
| **远端 `.12` 与本地预验一致性** | 对比 `b03/results/` 与 `b03-local/results/`：`summary_f0_f3.csv` 逐字节一致；`errors.csv`/`fit.csv`/`holdout.csv` 数值最大差异 `5.82e-11` | **PASS** |

#### 2. `b02` 遗留 7 项专项修复核实（全部真实落地）
直接核对 [run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L615-L1090) 与 `roofline.csv.gz`/`calls.csv.gz` 实测值：
1. **Decode QLIv2 / LIv2 (MTP1) K 复用**：[run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L840-L850) 按 `active × q` 共享 K/scale、`S1=4`、`M=16`。实测 Decode 全部 12 组 Indexer 切片 `MBU_est` 最高仅 **35.77%**（C4 QLIv2 均值 7.80%–8.29%、C8 QLIv2 18.46%–19.65%、C8 LIv2 29.83%–34.91%），**Decode Indexer `MBU_est > 100%` 为 0 条**（`b02` 曾有 108 条超 100%）。
2. **TGR (`TextGatedResidual`)**：[run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L634-L642) 与 [L821-L829](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L821-L829) 补齐 BF16 投影 FLOPs（432 TOPS）与 128×128 分块/workspace GM 流量（128K Pure-P 均值 `B_est=176.32 MB`、`B_gm_est=1648.52 MB`）。
3. **`QuantBatchMatmulV3` / `MatMulV3`（含 FP32 峰值统一）**：[run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L785-L791) 与 [L810-L817](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L810-L817) 统一 32 核峰值（实测 4,680 条 `FLOAT;FLOAT` MatMulV3 `P_dtype` 全为 `27e12`），补齐 2D 分块 GM 重读模型（FP32 128×128、其余 256×256），且 `t_m` 仅用最小外部字节 `B_est` 未与 GM 混算。
4. **`GroupedMatmul`**：[run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L794-L808) 补齐激活+W4 权重+MX scale+路由外部流量与 256×128 逐专家分块 GM 估算。
5. **HC 7 类 Shape=`N/A` 算子**：[run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L616-L626) 与 [L654-L656](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L654-L656) 按图行数 `T` 补算；实测 `inferred_shape` 补算 **38,902 条**，**0 条 0 字节**。
6. **GDN 等效 FLOPs**：[run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L830-L833) 对 `ChunkGatedDeltaRuleFwd`（1,470 条）和 `gdn_recoverssm_verify_chunked_kernel`（6,060 条）全部补齐 `valid × 6 × 32 × 128²` 等效 FLOPs；纯状态提交核 `gdn_recoverssm_state_commit_kernel`（606 条）按纯访存计 `F=0` 符合语义。
7. **128K Pure-P `Bcal` 耗时校准**：[run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L1020-L1069) 改用历史长度回归，直接从 `b03/results/calls.csv.gz` 复算 4 条重点路径偏差（全量 / test 留出）：
   - `C4 prefill/QSA.Indexer/QuantLightningIndexerV2`：`-0.47%` / `-0.80%`
   - `C4 prefill/Aux/Cast`：`-0.47%` / `-0.86%`
   - `C8 draft1/QSA.Indexer/LightningIndexerV2`：`+0.88%` / `+1.91%`
   - `C8 prefill/QSA/GenericBlockSparseAttention`：`-2.21%` / `-1.79%`

#### 3. 防作弊专项审查
- **无 `min(t0, t_target)` 截断**：[run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L918-L931) 及 [L1204-L1208](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L1204-L1208) 无任何截断；全量实测 `limit > us` **122,142 条**、`limit > Bcal` **14,044 条**、`target > us` **17,781 条**（例如 `c4/16k-1k-pure-d` 中 `verify/Routed.GMM1` 在 `F0-limit` 诚实反映为 `78.87 µs` > `Bcal 59.69 µs`）。
- **无代码级 test 集泄露**：[run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L1088) 严格过滤 `if r["fold"] != "train": continue`，拟合阶段不读取 test 行。
- **`MFU_use` / `MFU_exec > 100%`**：全量 **0 条**。

---

### 二、发现的问题与风险清单（按严重度分级）

#### [P1 · 阻断整批 PASS] 1. 服务级校准与覆盖率门禁未通过（9/10 组超限，`MAPE = 6.02% > 5%`）
- **证据**：[verify.json](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/verify.json) 与 [errors.csv](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/errors.csv)：
  - 9/10 组触发 `calibration_exceeded`（仅 `c4/16k-1k-pure-d` 单组通过）；
  - 整批 TPS `MAPE = 6.0206%`（超 5% 阈值），其中 `c4/128k-1k-pure-d` TPS 偏差 `+18.28%`、`c8/16k-1k-pure-d` TPS 偏差 `+11.84%`；
  - P 场景 `Bcal` 延迟相对 `B0` 偏差极大（`-78.43%` 至 `+123.09%`）；
  - 4/10 组触发 `coverage_below_95pct`（`c8/128k-1k-pure-d`、`c4/128k-1-pure-p`、`c4/128k-1-single-prefix-pure-p`、`c4/16k-1-pure-p`）。
- **影响**：单算子 128K Pure-P 拟合改善并未转化为服务级 TTFT/TPOT/TPS 校准通过，整批自动门禁输出 `exit=1, verdict=NEEDS_FIX`。
- **建议补测项**：单独排查服务级排队/到达重放与 P 场景短采样段循环假设导致的延迟系统性偏差，补齐低覆盖率场景的算子映射。

#### [P1 · 需关注/未清零] 2. 全量 `roofline.csv.gz` 仍有 5,593 条非 Indexer 算子 `MBU_est > 100%`（最高 1237%）
- **证据**：独立扫描 `roofline.csv.gz` 全量 509,311 行：虽 Decode Indexer 已清零（0 条），但其他算子仍存在 **5,593 条 `MBU_est > 100%`**（全部为 `>=32 MB` 估算，其中 `>=128 MB` 占 4,126 条），并与 [verify.json](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/verify.json) 中 **15,345 条 `operator_warning_events`**（含 13,324 条 `byte_floor_above_observed`）直接对应：
  1. **Decode `GroupedMatmul`（3,069 条 `MBU_est > 100%`；10,832 条告警）**：`verify/Routed.GMM1` 最高 **163.3%**（`B_est=294.8 MB`, `us=41.05`, `t_m=78.87`）、`verify/Routed.GMM2` 最高 **133.1%**、`draft2/Routed.GMM1` 最高 **155.4%**。根因为 `uniform expert proxy`（[run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L795-L801)）假设 256 专家均匀路由，高估 Decode 实测触及专家数/权重外部流量（或未扣减 L2 驻留权重）。
  2. **Triton/Aux `indexed workset estimate` 与 `tensor extents`（2,524 条 `MBU_est > 100%`）**：`_refill_mxfp_v_scale_pages_kernel`（539 条，最高 **1237%**）、`_ple_conv_writeback_kernel`（49 条，**1146%**）、`_post_update_kernel`（49 条，**1108%**）、`_apply_write_kernel`（34 条，**1039%**）、`_probabilistic_rejection_kernel`（202 条，**447%**）等，将整张 buffer/workset 上限当作实际 HBM 流量导致带宽地板远超实测。
- **影响**：在不截断的前提下，这些算子在 `F0-limit` 中会被错误抬高耗时（如 `c4/16k-1k-pure-d` 中 `verify/Routed.GMM1` 由 `59.69 µs` 劣化为 `78.87 µs`），并使“全量无超光速 HBM MBU”条件不成立（仅对 Decode Indexer 成立）。
- **建议补测项**：采集真实每步路由专家直方图替换 `uniform expert proxy`，并修正 Triton/Aux 算子实际触达字节公式。

#### [P2 · 方法论与外部有效性强约束] 3. 留出验证属于“事后模型选择回放”，且 128K 仅覆盖前段 chunk
- **证据**：
  - [B03_LOCAL_VALIDATION.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/B03_LOCAL_VALIDATION.md) 自述拟合模型形式（包括 `GBSA` 对数/三点局部斜率切换，以及 [run.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/runner/run.py#L1056-L1060) 对 `C4 prefill FLOAT [8192,2,256] Cast` 的专项因果代理）是在查看 `b02` 逐 chunk 曲线后选定的；
  - C4 仅覆盖 chunk 1–7（train 1–4, test 5–7）、C8 仅覆盖 chunk 1–9（train 1–6, test 7–9），缺少 128K 后段（直至 chunk 16）实测；
  - 原始时间戳仍用于多流依赖与间隙 `G` 还原，非全盲预测。
- **影响**：`<2%` 留出偏差证明了当前数据上的拟合能力，不能直接等同于 128K 全程 16 chunk 或新采样上的独立泛化误差。

#### [P2 · 证据缺口（待验证项）] 4. 多项硬件实测与代理假设尚未闭环
- **假设 / 待验证项**（[c8/REVIEW.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/c8/REVIEW.md) 与 [verify.json](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/results/verify.json) `skipped`）：
  - 本批 r369 未采集 Memory PMU（HBM / L2 计数器），`B_gm_est` / `L2_hit_implied` 与 256×128/256×256/128×128 tiling 均为基于历史 ledger 对照的近似模型，未实测本版 tiling；
  - Prefill `Union GBSA` 并集基数仍借用 Qwen3.8 第 11 层 p50 代理，缺 Qwen4 实测 `union_count`；
  - `GDN` 等效 FLOPs 为递推公式估算，未采 Cube 指令计数器；
  - 缺 Stable 窗口 active/KV、逐池显存、逐专家直方图，且 Issue #17 复核状态仍为 pending（全部结果仅可作为 `conditional` 条件估算使用）。

#### [P3 · 归档卫生] 5. `b03/` 父目录残留传输临时文件
- **证据**：[launcher.log](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/b03/launcher.log) 记录过 `incomplete stream unexpected end of data` 重传，`b03/` 下遗留 `tmp78hmfkp3`（7.6 MB，`tail.csv` gzip）与 `tmpf5i7dnwg`（196 KB，`search.csv` gzip）。不影响冻结目录 `b03/results/` 内的 65/65 完整性，建议后续清理由执行侧统一处理。

---

### 三、总结与口径建议

- **若按整批发布门禁裁决**：**`NEEDS_FIX`**（受阻于 P1-1 9/10 服务级校准超限与 `MAPE=6.02%`、P1-2 非 Indexer 算子 5,593 条 `MBU_est > 100%`）。
- **若仅验收 `b03` 对 `b02` 暴露的 7 项专项修复与防作弊底线**：**`PASS_WITH_NOTES`**——7 项修复均已真实落地且无截断/无代码级 test 泄露，可冻结 `b03` 作为阶段基线，将 P1-1（服务级校准）、P1-2（Decode GMM 路由代理 & Triton/Aux workset 流量模型）及 P2 硬件实测缺口纳入下一批整改。

[仿真过程QA/Gemini Neon (Medium)🐾]

AGY emitted undeclared native tool read_file