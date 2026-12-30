# 教授-Carbon（q4-prof-carbon）方案 Double Check 裁决

### 独立审查总结裁决：**`PASS_WITH_NOTES`（基线数据与核心公式通过，附 5 项 P1 执行护栏放行；无需重采 `.37/.12`）**

1. **已验证事实（100% 原始证据闭合）**：
   - **冻结完整性**：[DESIGN_SHA256SUMS](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_SHA256SUMS)、[DESIGN_MANIFEST.csv](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_MANIFEST.csv)、[preflight12.log](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/preflight12.log) 与本地 10 个原始 profiling 包（合计 **`509,311`** 条 kernel 记录）SHA256 逐一复核全绿；[design_check.json](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/design_check.json) `11/11` 通过。
   - **基线与结构对账**：[DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L16-L41) 十组 `B0` 指标与 [baseline.json](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/baseline.json) 零偏差；PLE 单层（`ple_layer_ids=[2]`）、P `41g`（`40 主干 + 1 MTP`）与 D `42g`（`40 主干 + 2 MTP drafts`）层计数、移除 `Shared_up` 独立优化、C8/C4 路由专家激活区分、GDN `30/3/3`（D）vs `ChunkGatedDeltaRuleFwd 30g`（P）、GBSA 三栏分列、CV 同范围分母、128K D 并发分列等主干公式均**物理自洽**，历史 B3 的硬伤已被有效封堵。
2. **为什么判 `PASS_WITH_NOTES` 而非裸 `PASS`**：
   - 将 [DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md) 与 `.12` 同哈希副本 [tensor_cast/device.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/MindStudio-Modeling_1120/tensor_cast/device.py#L484-L865)（`5e7b36f9...`）及 `.37` 原始 `kernel_details.csv` 交叉逐行比对后，发现 **5 个 P1 级“方案文本未钉死、按 `device.py` 默认实现会触发静默过乐观或门禁误杀”的边界缺口**（以及 5 个 P2 级实现校准注意点）。
   - **PM 决策建议**：**无需回炉重采任何数据**。由于 `runner/{run,render,verify}.py` 属于执行岗待开发清单（[DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L141-L146)），PM 可选择：① **最快路径**：直接放行给执行岗，但把下方 **5 条 P1 护栏作为强制验收约束**随单下发写入 `runner/verify.py`；或 ② **最严文档留痕路径**：让设计岗花 10 分钟出一版纯文本增补 `v1229.2`（刷新 manifest/sha256）固化这 5 条后再派执行。

---

### 一、6 个高风险点逐项独立核查结论

| # | 审查高风险点 | 判定 | 核心核查证据与理论剪枝结论 |
|---|---|---|---|
| **1** | **硬件峰值与 `0.8` 互联口径** | **有条件通过（含 P1-1, P1-2）** | [device.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/MindStudio-Modeling_1120/tensor_cast/device.py#L489-L548) 中 `ATLAS_950_486T_96G` 采用 `Chip.C486T`（36 核满配名 `486T` 的 32 核有效规格：`32/36×486 = 432`），`BF16/FP8/FP4 = 432/865/1730 TOPS`、`H = 4×1024^4 B/s (4.398 TB/s)`、`Host = 112 GB/s` 均与代码一致；C8 `W4→FP8` 核内解包算 `865 TOPS` 与 [device.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/MindStudio-Modeling_1120/tensor_cast/device.py#L147-L152) 一致。**但漏了 C4 高频 `FP32 (HF32=NO)` 矩阵核 `27 TOPS` 峰值，且未冻结 `POD_1K` 三级互联中机内 PD 传输的具体 `L, α` 数值及消除 `device.py` 内置 `0.85` 双重折损。** |
| **2** | **极限性能目标公式（95/85/80/1.5×）** | **有条件通过（含 P1-3）** | [DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L68-L94) 固定顺序 `l + max(t_c, t_m, t_floor, t_vec_overlap) + t_tail`、用 `F_exec` 计 tile padding、`τ` 不重复含 `l`、禁止 `(t0/倍率)+l`、禁止 `min(t0, t_target)` 静默造收益，数学顺序正确。**但 §17.2 允许“分量不可辨时列 `[t0/1.5, t0]` 并冻结主值”未加 HBM `85%` 物理字节硬下界，在带宽受限 Vector 核（如 `SwiGlu` 实测已达 `67.4%` HBM）上若取 `t0/1.5` 会等效突破 `101%` HBM 峰值。** |
| **3** | **Top16 单次 forward 对账、PLE/HC/Shared_up/C8 vs C4 专家** | **有条件通过（含 P1-4a）** | 阶段恒等式 `T_stage = Top16 + Tail - O + G` 在实测 5 流 D 步上复算残差 `0.0 µs`（如 C8 16K D 首步：`W=50589.0, U=50380.2, O=208.8, G=139.8, T_stage=50520.0 µs`）；PLE 仅层 2（10 包 `_ple_gate_kernel` 精确匹配）、移除 `Shared_up`（两版共享专家均实走 `FP8×FP8 QuantBatchMatmulV3`）、C8 路由专家 `SwigluGroupQuant [8T,1024;;256]` vs C4 `SwiGlu + DynamicMxQuant` 全部与原始 CSV 严密吻合。**但 128K D（`T≤201`）与 16K D draft2（`T=128`）中 HC 实走 6 类未融合核（含 2 个高频 `MatMulV3`），超出了 §17.3 列举的 4 个核名。** |
| **4** | **GDN / Recover SSM 与本地路由** | **有条件通过（含 P1-4b）** | 本地 `EP1` 跨卡通信 `c=0`、禁套 `MoeDistribute*`；D 实走 `gdn_recoverssm_{verify_chunked, plan, state_commit}` 严格满足每步 `30/3/3`（P 实走 `ChunkGatedDeltaRuleFwd 30g`），且与反事实 `RecurrentGatedDeltaRule` 严格隔离不叠加。**但原始 CSV 揭示 C4 在 `MoeInitRoutingV3` 前多一个独立 `DynamicMxQuant (BF16→FP4)`，使 C4 `MoeInitRoutingV3` 实走纯 `FP4` 搬运（读写流量仅为 C8 的 `1/4`、`aiv_vec=6.1%`）；且 `state_commit` 运行在异步 `Stream 59`，每次提交聚合 10 层状态页。** |
| **5** | **GBSA MBU 与 CV 融合公式** | **通过（含 P2-5 细项）** | [DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L98-L105) 将 `B_logical`、`B_est`、`B_hbm_counter (NA)` 分列，禁止把 MTE 时间当 HBM 字节、禁止把 prefix cache 命中率混入核内 `ρ`、禁止裁剪 `MBU_logical > 100%`；CV 融合强制 `MBU_S = B_ext_S / (H × t_S)` 同范围对账，彻底消除了“MatMul 分子配 CV 分母”错配。 |
| **6** | **F0 vs F3 及 128K D 运行并发/客户端并发分列** | **有条件通过（含 P1-5）** | `F0-cal (Bcal)` / `F0-limit` / `V1.5` / `F3`（单目标角色卡预算锁定 `TP1/PP1/DP1/EP1`）切分清晰。128K D 并发分列经核对 [baseline.json](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/baseline.json) 100% 精确：C8 瞬时 `run/wait=35/9`（2s 采样峰值 `35/11`、`KV 99.71%`）vs `CC=46 / D actual=46.0`；C4 瞬时 `run/wait=63/57`（2s 采样峰值 `65/65`、`KV 99.27%`）vs `CC=128 / D actual=120.5533`。**但 F3 准入条“无持续积压”若不区分开环 P 与闭环 D，会误杀 `CC > KV物理上限` 的稳态双缓冲候选（含 B0 原点本身）。** |

---

### 二、全部发现清单（按严重度分级）与具体修正建议

#### P1 级（高风险：不加护栏会导致静默过乐观、重复折损或门禁自相矛盾）

1. **[P1-1] C4 Top-3 算子 `MatMulV3 (FLOAT;FLOAT, HF32=NO)` 峰值漏项（`27 TOPS` vs `device.py` 默认 `216 TOPS`，潜在 `7.8×` 虚假提速）**
   - **证据**：[DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L41) 仅列 `BF16/FP8/FP4 = 432/865/1730 TOPS`；而 [device.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/MindStudio-Modeling_1120/tensor_cast/device.py#L491) 定义 `torch.float32: 216e12 (# assume using HF32)`。抽查 `c4/128k-1-pure-p` 原始 CSV，QSA Hadamard 旋转 `MatMulV3 [131072,256]×[256,256]`（`FLOAT;FLOAT→FLOAT`，单包累计 `109.2 ms`，全包第 3 大算子）原始列 **`HF32 Eligible = NO`**，单次 `654.99 µs`、`aic_mac_ratio = 0.993`，实测有效算力为 **`26.23 TFLOPS`**（对应非 HF32 的 IEEE FP32 真实峰值 **`27.0 TFLOPS = 432/16`**，当前 MFU 已达 **`97.1%`**）。若直接套 `device.py` 的 `216 TOPS`，会算出 `83.7 µs` 的虚构下界（单步虚省 `~13.6 ms`）。
   - **修正建议**：在 `P_dtype` 选择规则中补齐 `FP32` 分支——按原始 CSV `HF32 Eligible` 列取值：`YES` 用 `216 TOPS`，**`NO` 必须用 `27 TOPS`**（结合“若目标更慢保留原目标”规则，该核在 `97.1% > 95%` 时保留原耗时，不虚造负优化或假收益；若另做“改算法为 BF16/HF32”推演，必须单列于 F0/F3 之外，不得混入纯 `95% MFU` 硬件极限）。

2. **[P1-2] `POD_1K` 三级互联 `L, α` 数值未钉死 + `device.py` 内置效率（`0.85/0.90/0.80`）双重折损风险**
   - **证据**：[DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L68) 给出 `c* = n_msg×α + 10^6×B/(0.80×L)`，但未写死 `L, α` 数值。核查 [device.py](file:///Users/caochun/Developer/Qwen4-35b-a3b/MindStudio-Modeling_1120/tensor_cast/device.py#L504-L673)，`ATLAS_950_486T_96G` 的 `POD_1K` 有三级带宽：`224 GB/s (4.5 µs)`、`448 GB/s (4.5 µs)`、`840 GB/s (2.3 µs，带 TODO 注释)`，且 `device.py` 内部默认带 `comm_efficiency=0.85`、`compute_efficiency=0.90`、`memory_efficiency=0.80`。
   - **修正建议**：① 强制 `runner` 调用 `tensor_cast` 或读取 `DeviceProfile` 时，先将引擎内置 `compute/memory/comm/host_transfer_efficiency` 置 `1.0`（或只取裸物理峰值 `P_dtype, H, L`），严禁产生 `0.85 × 0.80 = 0.68` 双重折损；② 在 `environment.json` 与方案参数表中显式冻结 `.37` 同机跨卡 PD 传输所选的 `L` 与 `α` 级别（无实测链路校准时按 §17.10 输出 `[392~840 GB/s]` 边界敏感性），并明确 PLE CPU offload 的 Host H2D（`112 GB/s`）是否适用 `0.80` 利用率。

3. **[P1-3] Vector 核“分量不可辨”时的 `[t0/1.5, t0]` 主值冻结规则缺少 `85% HBM` 字节硬下界**
   - **证据**：原始 CSV 中绝大多数 `AI_VECTOR_CORE` / `MIX_AIV` 核受限于 HBM 带宽而非 54 TFLOPS Vector ALU。例如 `c4/128k-1-pure-p` 的 `SwiGlu [65536,1024]`：逻辑最小读写 `65536×(1024+512)×2 = 201.33 MB`，耗时 `67.95 µs`，实测有效带宽已达 `2.963 TB/s`（**`MBU = 67.4%`**）；按 `85% HBM (3.738 TB/s)` 计算，物理最短耗时为 **`53.85 µs`（最大理论加速比 `1.26×`）**。若因 `aic_mte2=0` 被归为“分量不可辨”并按 `t0 / 1.5 = 45.30 µs` 冻结主值，则等效带宽达 `4.44 TB/s`（**`101.1% HBM`**，违背物理定律）。
   - **修正建议**：对所有 Vector 核增加硬约束：**`t_limit >= l + 10^6 × B_min / (0.85 × H)`**。核内 `aiv_vec` 与 `aiv_mte2/3` 并行重叠时，联合极限按 `l + s + max(v/1.5, t_m)` 计算（严禁把 `1/1.5` 与 `MBU 85%` 串行连乘）；分量不可辨且无 `B_min` 依据时，**主表冻结值必须取保守端 `t0`**（或 `max(t0/1.5, l + t_m)`），`t0/1.5` 仅允许写入敏感性下界列。

4. **[P1-4] 128K D 小 `T (≤201)` 下 HC 6 核展开路径与 C4 路由前独立 `DynamicMxQuant` 路径需显式纳入映射与字节账本**
   - **证据**：
     - **(a) HC 小 `T` 路径切换**：原始 CSV 显示，当 `T ≤ 256`（即 **`c8/128k-1k-pure-d` 全程 `T=105/96/90/36/32`**、**`c4/128k-1k-pure-d` 全程 `T=201/192/72/64`** 及 **`16k-1k-pure-d` 的 draft2 `T=128`**）时，[DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L72) 点名的 `TextGatedResidual` 降为 **0 次**，每个 HC 位点展开为 `MatMulV3 [T,8192]→[T,272]` + `_hc_down_silu_inject_kernel` + `_hc_gate_mix_kernel` + `MatMulV3 [T,256]→[T,8192]` + `_hc_combine_final_norm_segmented_kernel`（或 `_hc_combine_norm_kernel`）+ `_hc_silu_kernel`（单包仅 HC 内部 `MatMulV3` 即达 `7,470~10,900+` 次）。漏绑会直接击穿 `unmatched ≤ 1%` 门禁。
     - **(b) C4 路由入口量化分离**：C8 的 `MoeInitRoutingV3` 直接吃 `BF16 [T,2048]` 并在核内融合 `BF16→FP8` 量化与 `8T` 重排（主载荷读写 `18×2048T` 字节，`aiv_vec=20%`）；而 C4 在 `MoeInitRoutingV3` 前多出一次独立 `DynamicMxQuant (BF16→FP4 [T,2048])`，`MoeInitRoutingV3` 仅搬运 `FP4`（主载荷读写仅 **`4.5×2048T` 字节，为 C8 的 `1/4`**，`aiv_vec=6.1%`）。
   - **修正建议**：① `map` 阶段将上述小 `T` HC 6 类子核完整绑定至 `40+30+10`（及 MTP）HC 位点，其中两个 `MatMulV3` 按 Cube `BF16 432T` 计价，其余 `_hc_*` 按 Vector+HBM 下界计价；② C8 与 C4 的 `MoeInitRoutingV3` 必须按各自真实输入/输出 dtype（`BF16→FP8` vs `FP4→FP4`）分别计算 `B_min`，严禁把 C8 路由字节公式套给 C4。

5. **[P1-5] F3 第 113 行“无持续积压”在闭环 D（`RR=0`）下的判据需与开环 P（`RR>0`）解耦**
   - **证据**：在 128K D 实测 `B0`（同时也是 F3 要求保留的原点）中，单卡 KV 物理上限锁定活跃批大小 C8 `running ≤ 35`（`4.68M / 132K`）、C4 `running ≤ 65`（`8.70M / 132K`），因此闭环发送 `CC=46`（C8）与 `CC=128`（C4）在全程稳态天然保持 `waiting = 9~11`（C8）和 `waiting = 57~65`（C4），且 `Stable TPOT` 分别为 `10.2 ms` 和 `14.0 ms`（均满足 `< 20 ms` SLO）。若 `verify.py` 把 [DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L113) 的“无持续积压”在闭环 D 上机械写为 `waiting == 0`，会连 B0/F0-limit 原点一起误杀，导致 F3 吞吐低于 F0-limit。
   - **修正建议**：明确“无持续积压”代码判据——**开环 P（`RR > 0`）** 要求稳态到达率 `<` 服务处理率（等待队列不随请求序号单调发散，且满足 TTFT SLO）；**闭环 D（`RR = 0`）** 总在途请求天然有界（`running + waiting ≤ CC ≤ 128`），允许 `CC > B_kv_max` 时的常驻 `waiting > 0` 双缓冲队列，仅淘汰发生 OOM/超池分配、抢占死锁退化、未完成 `N=4CC` 或 `Stable TPOT ≥ 20 ms` 的候选。

---

#### P2 级（实现精度与校准护栏：在 `runner/{run,verify}.py` 开发时一并落实）

1. **[P2-1] `H = 4×1024^4 B/s` 二进制与十进制单位一致性**：`4 × 1024^4 = 4.3980465 × 10^12 B/s`，比 `4.0 × 10^12` 大 **`9.95%`**。`run.py`、`render.py` 与 `verify.py` 必须统一使用精确整数 `4 * (1024 ** 4)`，避免复算 MBU 出现 `9.95%` 偏差。
2. **[P2-2] C8 `GroupedMatmul`（`MIX_AIC`）的核内解包向量分量**：C8 `GroupedMatmul` 实测 `aic_mac ≈ 0.50, aiv_vec ≈ 0.54`（含 AIV `FP4→FP8` 解包），而 C4 为纯 `AI_CORE`。C8 GMM 极限耗时须在 `max(t_c, t_m, t_floor, v_unpack/1.5)` 中保留可重叠解包向量项，验证小/大 `T` 下解包是否成为瓶颈。
3. **[P2-3] D 阶段 Top16 主表层级声明与异步 `Stream 59` 归属**：D 每步含 `verify (40层) + draft1 (1层) + draft2 (1层)` 及异步 `Stream 59` 上的 `3×plan + 3×state_commit`（跨流重叠 `O ≈ 165~209 µs`）。主表 Top16 须醒目标注为“D 整步（service step）”口径（子 forward 表作下钻），且每次 `state_commit` 的状态读写字节须按 **10 个 GDN 层聚合**（`10 × B_active × 1 MiB` 读+写）计算，重排程时保留 `Stream 59` 在 verify 采样后的同步依赖边。
4. **[P2-4] F3 扫描 D 并发时的 `FULL_DECODE_ONLY` 图 padding 阶梯**：实测 `design_check.json` 显示 `.37` D 图捕获存在离散 token 补齐档（如 C4 `63~65` 活跃请求在 verify+draft1 补齐至 `T=201/192`、draft2 补齐至 `T=72/64`；C8 `35` 补齐至 draft2 `T=36`）。F3 搜索新 `CC` 时须复用相同图 padding 阶梯，不得按连续未补齐 `3×B` 插值。
5. **[P2-5] MX 量化 scale 流量、Metadata 频次与 Pipe 时间归一化**：① C4 FP4 GBSA/Indexer 的 `DT_FLOAT8_E8M0` scale 占主载荷 **`+6.25%`**（C8 FP8 为 `+3.125%`，C8 D Indexer 另有 `FLOAT` scale），须计入 `B_est`；② P 阶段 `GenericBlockSparseAttentionMetadata` 在 C8 每步 `1` 次、C4 每步 `11` 次，按实测计数建模；③ 使用 CSV `aic_mac_time / aiv_vec_time` 拆分 CV 核时，先与挂钟 `Duration(us)` 做单核/多核归一化校验，防止把跨核累计周期时间误作挂钟时长。

---

### 三、放行与复验条件（供 PM 拍板）

1. **放行条件**：将上述 **P1-1 ~ P1-5** 五条规则补充进执行派单（或更新为 `DESIGN_PLAN.md` v1229.2 并重算 `DESIGN_MANIFEST.csv` / `DESIGN_SHA256SUMS`），无需触碰 `.37` 或重跑 `collect37.py` / `preflight12.sh`。
2. **执行后 `verify.py` 新增必验断言（在方案 §5 原有 10 个反例变体之上增补 3 条）**：
   - **断言 A（FP32 非 HF32 门禁）**：所有 `Input Data Types = FLOAT;FLOAT` 且 `HF32 Eligible = NO` 的 `MatMulV3`，`roofline.csv.gz` 中 `P_dtype` 必须等于 `27e12`（出现 `216e12` 或 `432e12` 直接非零退出），且引擎内置效率折损系数未与 `0.95/0.85/0.80` 叠乘。
   - **断言 B（Vector 带宽物理下界门禁）**：任一有明确输入输出 shape/dtype 的 Vector 核（含 fallback 核），其优化后耗时满足 `(B_read_min + B_write_min) / ((t_limit - l) × H) ≤ 0.85 + 1e-6`（等效 MBU 绝不超 `85%`，更不得超 `100%`）。
   - **断言 C（小 `T` HC 覆盖与闭环 D 原点可行性门禁）**：`c8/128k-1k-pure-d` 与 `c4/128k-1k-pure-d` 中 `_hc_down_silu_inject_kernel`、`_hc_gate_mix_kernel` 及 HC 两个 `MatMulV3` 100% 归入 HC owner（`unmatched ≤ 1%`）；且 `search.csv.gz` 中闭环 D 的实测原点（C8 `CC=46`、C4 `CC=128`）均不被“无持续积压”误判淘汰，`F3 TPS ≥ F0-limit TPS`。
3. **外部问题单收口条件**：待仓库 `gh` 恢复后按 [DESIGN_PLAN.md](file:///Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/DESIGN_PLAN.md#L137-L139) 补跑 `gh issue view 17` 比对线上评论增量，完成 `issue17.csv` 最终签字。

[教授-Carbon/Gemini Carbon (Medium)🐾]

AGY emitted undeclared native tool read_file