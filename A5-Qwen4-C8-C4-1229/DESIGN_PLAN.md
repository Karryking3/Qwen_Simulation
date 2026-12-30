# A5 Qwen4-35B-A3B ｜ C8、C4 十组重校准与极限仿真

版本 1229.1 · 2026-12-29 · 方案和实测输入已固化，仿真结果待执行。唯一执行人 sim-run，唯一送审人 PM。只在本批独立目录生成结果。保护 .37 的所有服务、挂载、缓存和端口，不重启、不压测、不重采。只用 .12 的 CPU 做离线模拟。

**极限档逐核按 MFU 95%、MBU 85%、通信带宽利用率 80%、Vector 1.5× 建模。** 先对齐一次 forward 的真实调用，再评估提速。 主表并列无 profiler 实测、原效率校准前后、固定负载极限和重搜极限。Top16 的每个数都要能回到一批唯一事件。最容易改变结论的是 128K D 的驻留量、P 的分块与排队，以及 C4 专家路径差异。

依据为本线程派单 0001798557423272-000346-84e93fc3 的十项整改、[B3 说明](../mfu95-mbu85-resim-b3/README.md)、[B3 验收记录](../mfu95-mbu85-resim-b3/verify.log) 及本批原始数据。[Issue #17](https://github.com/Karryking3/Qwen_Simulation/issues/17) 的在线正文及评论尚未独立核读，本机 gh 连版本查询也未成功。下列编号按派单逐项映射。恢复后用第 4 节命令比对增量、记录 URL 和更新时间，不能据此方案宣称线上问题已关闭。旧 B3 用了冻结定价，缺独立 C4 与逐条计费核验。只借用报表结构和算法入口，不继承旧负载、单价、倍率或验收结论。

## 1　十组实测基线 B0

[输入快照](baseline.json) 每项以 weight、case 唯一定位，保留完整 archive、SHA256、run、checks、启动 args、权重配置摘要、带时间戳的服务路径、原始指标与计数。来源为 195.161.21.37 下 /home/cc-r369-248-20261229 的 profiling.csv、runtime/captures/<run>、runtime/checks/<checks>、config.service/service.log 和权重 config.json。仅用 check37，排除 checks-pr、checks-control、历史 win 和 profiling 压测成绩。

- **采样列** RR 为请求/秒，D 的 0 表示按并发闭环发送。CC 是客户端上限。N/评分数为正式请求数和纳入评分数。run/wait、KV% 来自 capture 的 start.json 瞬时值。P 命中% 沿用 profiling.csv，P 取 before→start，D 取 P-before→P-after。disabled 表示未启用。它们都不代表全程均值。
- **成绩列** P 取 total.json 的平均 TTFT 和 in_tps，D 取 stable.json 的平均 TPOT 和 out_tps，附协调器 TTFT。单位 ms、token/s/物理角色卡。D 的 actual 为 AISBench Stable Concurrency。MTP% 为该次 checks 正式全程接受 token 比例，Stable 内单独采信率未证实。P 的 TPOT、D 并发和采信率不适用处标 —。比较口径见 runtime/check_perf.py 和 runtime/setup/stable28.py。每格为一个正式轮次，plan.rounds=3 不能当作本机已测三轮。

### C8 ｜ W4A8C8-PLE-MXFP8

| case | 卡/端口 | RR | CC | N/评分数 | run/wait | KV% | P 命中% | TTFT | TPOT | TPS/卡 | D actual | MTP% |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 16k-1-pure-p | 6/8113 | 2.3 | 111 | 444/444 | 1/0 | 0.47 | disabled | 609.6 | — | 37622.2591 | — | — |
| 16k-1k-pure-d | 3/8112 | 0 | 128 | 512/384 | 128/0 | 61.16 | 93.756 | 778.8 | 18.1 | 8607.1201 | 128.0 | 83.8749 |
| 128k-1-pure-p | 7/8114 | 0.24199 | 20 | 80/80 | 1/0 | 0.47 | disabled | 9162.7 | — | 30803.1505 | — | — |
| 128k-1-single-prefix-pure-p | 2/8111 | 2.072638 | 50 | 200/200 | 2/1 | 3.4 | 89.844 | 4384.3 | — | 252946.0398 | — | — |
| 128k-1k-pure-d | 3/8112 | 0 | 46 | 184/138 | 35/9 | 99.63 | 99.61 | 3467.9 | 10.2 | 3818.7773 | 46.0 | 77.3054 |

### C4 ｜ W4A4C4-MXFP4

| case | 卡/端口 | RR | CC | N/评分数 | run/wait | KV% | P 命中% | TTFT | TPOT | TPS/卡 | D actual | MTP% |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 16k-1-pure-p | 4/8213 | 2.03 | 111 | 444/444 | 1/0 | 0.32 | disabled | 1339.9 | — | 33052.1687 | — | — |
| 16k-1k-pure-d | 1/8212 | 0 | 128 | 512/384 | 128/0 | 40.34 | 98.444 | 988.1 | 17.2 | 9460.7703 | 128.0 | 88.4070 |
| 128k-1-pure-p | 5/8214 | 0.205015 | 20 | 80/80 | 1/0 | 0.22 | disabled | 7117.5 | — | 26598.0201 | — | — |
| 128k-1-single-prefix-pure-p | 0/8211 | 1.800029 | 50 | 200/200 | 1/1 | 1.7 | 89.648 | 4355.8 | — | 221189.8664 | — | — |
| 128k-1k-pure-d | 1/8212 | 0 | 128 | 512/384 | 63/57 | 98.47 | 98.438 | 14642.0 | 14.0 | 4256.5782 | 120.5533 | 82.2481 |

### 固定条件与关键分母

- .37 独立实例通过该目录的 ./docker 只读核对。C8 为 dyp-a5-pd-1228-r369，C4 为 dyp-a5-pd-1228-r369-c4-01。按快照中 service 绝对路径取日志，避免后来重指向的 on/d 链接。npu-before8.log 显示 Ascend950DT、98304 MB HBM。十组 capture 和 check 的服务 args 一致。vLLM 0.36.0，单角色 TP1/PP1/DP1，本地路由 EP1。P eager，D FULL_DECODE_ONLY，MTP2、replayssm，BF16 主 dtype 和 SSM，KV 分别为 mxfp8、mxfp4，engram CPU offload。max-model-len 143360，max-num-seqs 128，max-num-batched-tokens 8192，显存利用率 0.90。各层实际格式仍查 kernel 输入和 scale，不能用模型后缀替代。
- P 直接访问一张 P 卡。D 经 8110/8210 协调器和一张配套 P、一张 D，P 共享输入 100%，D prefix cache 关闭。表中 D TPS 除以一张 D，另报整链路 TPS/(P+D 卡数)。D 评分取有效输出，含首 token 的 AISBench 口径单列首 token 来源，草稿、拒绝、padding 不增加输出。P 每请求计 16384 或 131072 个逻辑输入，prefix 另报未命中工作量。checks 正式全程 prefix P 实际命中 C8 90.72265625%、C4 90.3955078125%，回放用 check_prefix 两整数之比和逐请求块边界，保留表中采样值。
- D 正式全程按 after.metrics 减 before.metrics，令 A、J、R 为 accepted_tokens、draft_tokens、drafts 增量。四组 J=2R=verified_tokens。采信率 A/J，单轮预期产出 g=1+A/R。C8 16K、128K 的 A/J 分别为 328674/391862、114511/148128，C4 为 335234/379194、326377/396820。不能把 g 当作真实 query 行数，末轮截断、首 token、无草稿步单核。无 Stable 对齐计数时用全程值作显式代理，固定用于同一 case 各档，补 ±2 个百分点敏感性，禁止倒推采信率去拟合 TPS。
- 服务启动日志给出的 KV 容量单位为 token。C8 普通 P/D 为 4679417，prefix P 为 4524725，C4 对应 8698578 和 8215324。128K D 的 checks.metrics.jsonl 约 2s 采样，C8 峰值运行 35、等待 11、KV 99.71%，C4 为 65、65、99.27%，三峰值未必同时。调度按组内 KV 页、SSM、对齐、lookahead、共享块引用及临时区逐步分配释放，分别验证各池。日志 token 数只能粗筛。禁止把客户端 actual 当 active batch，或把采样峰值当物理容量。
- 设备常量采用 .12 的 tensor_cast/device.py 作为**仿真假设**，SHA256 5e7b36f9fc4d0de58e55592393bbb3d2dc85471602f33f27ccdf27c25669f7ab。ATLAS_950_486T_96G 在本副本中 BF16/FP8/FP4 分别为 432/865/1730 ×10^12 ops/s，HBM H=4×1024^4 B/s，host 带宽 112×10^9 B/s。按实走指令选峰值，W4 解包至 FP8 算 FP8。名称中的 486 不能代入公式。输出每核使用的 P_dtype、H、链路 L 和来源，未知混合指令列上下界。没有证明这些峰值就是 .37 持续实测速率。

## 2　校准顺序及复现范围

1. 验证十包与快照一一对应。原始 kernel_details.csv 共 509311 行。逐条保留输入缺失 N/A，按 trace_view.json、DB、流依赖及相邻形状补证，记录来源。所有包为 ACL_AICORE_PIPE_UTILIZATION、无 stack，不能据此声称拿到独立 HBM 字节。start 时间先按十进制转整数 ns 再取差。
2. 以调度边界、图 replay 或 Host→Device 关联切分。每段用 PLE gate、采样/拒绝采样、主干层序和草稿重复交叉验证。P 一次 forward 是一个调度批的一个 chunk，列 query、各请求 history、有效与补齐行。D 一次服务步拆主干 verify、各次 draft、采样与状态提交，给每个子 forward 和整步两级表。另给 P 单请求跨 chunk 合计。首尾残段与混批单列，不能把约 2 s 的总和当一步，不能以固定总层数直接除全包。多形状分别排名，case 汇总按实测完整步频率加权，展示权重及代表步 ID。
3. 分版本、角色、路径、dtype、shape、history、图模式建桶。每包按完整步时间先后前 70% 向下取整用于校准，余下封存验证，整个 step 不跨集。每桶至少 3 训练步和 2 留出步，否则仅报观测或邻桶有界代理。时间留出相关性须注明。拟合原效率只用训练侧原始计时，服务 checks 十组全部外验，不用其 TTFT/TPOT/TPS、排队结果调参。配置、请求序列、命中、采信率作为外生输入。保存 split、系数、样本数、残差和摘要后才开验证。若回看验证后再调参，另取新留出才能宣称独立验证。
4. Braw 用原模型同负载，Bcal 用本批原效率，同一事件账本用实测单价或非负分项拟合。按原始输入请求的到达/提交时间回放，按各 checks 的 total.source 追溯同目录 gsm8k_details.jsonl 与 prepared-benchmark.json，仅读取匿名时间和长度。无到达记录时以实际 RR、CC、N、随机种子 17/29/37 重建并标估算，不当作真实复现。D 复刻 stable28 所用 AISBench stable_stage 选择器和分母，另报 total。不得以末尾 3×CC 条替代算法。无同窗证据只给区间，保留待补项。
5. 分别输出 Braw、Bcal 对 B0 的 signed% = 100×(模拟/实测−1)、绝对误差及 MAPE。沿固定顺序替换图覆盖、核时、重叠、KV/动态 batch、传输与排队，记录相邻差和未解释项，单列顺序依赖。不得通过加负尾项强制凑齐 B0。未通过的 case 可继续给条件估计，不评为已验证极限。

## 3　Issue #17 的十条执行与验收规则

### 17.1 图节点、物理事件与阶段对账

最小事实为一次物理调用。event_id 由包摘要、rank、stream、task、start_ns 和 CSV 行号组成，另存 graph_id、step、subforward、layer、branch、module、node、Name、Type、完整输入输出 shape/dtype、源行/trace 关联、起止、原耗时、owner、price_id、match、理由。图与事件用独立边表，match 取 exact/fused/shared/proxy/unmatched。融合父节点仅作汇总，未可辨子项不虚分时间。相同事件只能有一个计费 owner，其余引用权重为零。未匹配原始事件保留原价，只有图而无观测的条目单列估算，先证明未被覆盖。既无计价依据又无观测则标缺失。

同一 forward 内按分支、语义路径、计费算子及实现分组，层号与形状保留明细。每组 N 次，单次均值 u=Σt_i/N，**累计 C=N×u=Σt_i**。异形先逐形状加总，跨步用 Σw_f C_f，缺席步记零。分别按 Bcal、F0、F3 的未舍入累计降序重排，平局按 owner key。展示原值、优化值、名次变化和新进/退出项。一个节点多核时列明是复合总计还是叶子排序，禁止同榜重复。另附原始 Type 视图。阶段内同步列出 Top16、其余逐项及总计。

例如仅示范算法，假设同一步 A 核 40 次、每次 7 µs，B 核一次 90 µs，A 按 280 µs 排在 B 前。若全榜 Top16 合计 900 µs，榜外 150 µs，重叠 80 µs，空隙 30 µs，则该阶段为 1000 µs。示例不进入校准。

对每个 rank、阶段和同一窗口，所有核和通信区间截在窗口内，跨界按片段守恒。W=Σ唯一事件时长，U=区间并集，O=W−U，G=窗口内无覆盖时间，T_stage=Top16+Tail−O+G。Tail 包括未匹配和榜外通信，G 依证据拆 Host 暴露、空泡、同步、未知。不得再加已被设备覆盖的 Host 时间。对优化后按依赖和资源重新排程后再算并集。多阶段按 DAG 最长完成时间，禁止直接相加各流。服务时延另列排队、PD、调度、首 token、设备关键路径与残差。无时间线按 §17.9 双边界，不伪造精确重叠。

### 17.2 本地路由与 Vector 1.5×

先以流和张量连接 MoeGatingTopK → MoeInitRoutingV3 → 专家 → MoeFinalizeRoutingV2。本地 EP1 的跨卡量为 0。MoeDistributeDispatchV2、MoeDistributeCombineV2 只可在已证实跨卡路径拆包、传输、收包，缺本地匹配时标未知，禁止直接替价。

串行分解 t0=l+v+m+c，其中 l 为不可缩短启动/同步，v 为独立可缩短 Vector，m 为搬运，c 为通信。单变量 t_vec=l+v/1.5+m+c。联合极限按 §17.8/9 替换搬运和通信，c*=n_msg×α+10^6×Σ链路关键传输字节/(0.80×L)（α 用 µs，L 用 B/s），并行链路取瓶颈，固定 α 只计一次。用同实现多尺寸拟合非负截距和斜率，区分纯启动与已含在事件内的时间。流水计数存在交叠，不直接相加。分量不可辨时列 [t0/1.5,t0] 的纯 Vector 敏感性并冻结主值。逐行输出原始小数、各分量、倍率及限制项，最后才舍入。

### 17.3 HC 共享单价与真实次数

按权重层表，主干 0…39 各一次 MoE，3、7、…、39 共 10 次 QSA，其余 30 次 GDN。对每层核验 attention 与 MoE 两个 HC 调用点的前后路径，分别追踪 TextGatedResidual、rowpair、segmented、norm 或融合替代。主干逻辑位点合计 40+30+10，物理 kernel 数随融合变化。MTP 的 full_attention 层及输出端单列。不得硬填 80 次物理调用。共用 price_id 仍按不同 event_id 各付一次，共用节点同一事件仅付一次。输出所有引用和 owner、C_before=Σ引用成本、C_after=Σ唯一成本、去重差额、删除事件列表及各模块小计。16K D 两版全包 rowpair 3362 和 segmented 82，同名与异名均要核关联。

### 17.4 PLE 只在主干层 2

两权重 ple_layer_ids=[2]，即零基第 2 层。每个完整主干 forward 只计一个 PLE 模块，草稿不复制。按 ngram_ids、lookup、gate、conv/spec、writeback 和已证实的 DDR/H2D 分别计真实调用，搬运按依赖只计暴露段。单层也按其真实累计参与排序。十包按表序的 _ple_gate_kernel 计数分别为 C8 10/41/9/7/67、C4 9/41/7/7/53。核查完整步边界后才能作分母。

### 17.5 移除 Shared_up 的独立优化

历史图 Shared_up 可能包住投影、激活与再量化。以输入为 T×2048、输出 T×1024 且流向共享激活的 QuantBatchMatmulV3 追踪真实事件。已被共享模块覆盖的映射只留别名，真实独立投影保留在共享专家原始账中，独立优化收益为零，不生成 Shared_up 优化排名。禁止全局删除 QuantBatchMatmulV3。列旧图汇总、重复引用额、恢复遗漏真核额、取消虚假折扣额、新唯一 W 和重算 O/G。新 W=旧 W−重复额+遗漏额+取消的有效折扣额，各额互斥，仅删展示别名时 ΔW=0。重排补足第 16 名。

### 17.6 按专家路径拆激活

双证据为上下游依赖和行数。16K D 的首段样本 T=384，路由为 8T=3072，C8 的 GroupedMatmul → SwigluGroupQuant [3072,1024;;256] → GroupedMatmul，C4 同位置为 SwiGlu [3072,1024] → DynamicMxQuant → GroupedMatmul。两版共享路径在两次 QuantBatchMatmulV3 中间都有 SwigluGroupQuant [384,1024;;]。原行示例见校验报告 example。16K D 全包 C8 该 Type 3444 次，C4 为 1722 次，另有 SwiGlu 1722 次。逐包、逐层、逐草稿重建，不能把首段模式外推给未知段。激活独立保留，融合时由唯一物理核计费。

### 17.7 GDN 的真实分支与 Recurrent 对照

D 以 gdn_recoverssm_plan_kernel、gdn_recoverssm_verify_chunked_kernel、gdn_recoverssm_state_commit_kernel 为准。按 verify/plan/commit 顺序，16K D 两包各 1230/123/123，128K D C8 为 2010/201/201，C4 为 1590/159/159。与每个 gate 对应 30/3/3 的总量一致，须用关联 ID 核共享范围，不能将 plan、commit 各按 30 层乘。P 包实际有 ChunkGatedDeltaRuleFwd，单独建模，不套 D 的 Recover。分别核对状态 gather、scatter、commit、转置和上游卷积在融合边界内外的位置。

每个事件记 MAC、Vector、状态读/写、其它搬运、启动和同步。F=2×实际 MAC，状态量按实际触及的状态页×每页元素×dtype 字节分读写，区分验证临时写与接受后提交。plan 的索引和元数据独立列账。verify/commit 的核内时间按 §17.9，同流依赖串行。无法确认矩阵指令时不给纯 Vector 核套 Cube 峰值。反事实 RecurrentGatedDeltaRule 只替换等价状态更新子图，保留共同部分，列原价及 l+v/1.5+m+c 两列。缺同形 Recurrent 样本时只报该式和可辨范围或 NA，列出待补同 B、query、状态 dtype 样本，主表绝不叠加两条路径。

### 17.8 Indexer、Router、GBSA、GMM1 逐项复算

**顺序固定**。先给每核真实 shape、有效/执行行、算术量 F_use/F_exec、流量 B、tile、并行核数与峰值，再求 t_c=10^6×F_exec/(0.95×P_dtype)，t_m=10^6×B/(0.85×H)，单位 µs。给出有用 MFU=F_use/(P_dtype×t_s) 和含 padding 执行利用率，注明 FMA=2。对每个分块阶段算 waves=ceil(tile数/活跃核数)，已校准单 wave 下界 τ 时 t_floor=waves×τ。取 l+max(t_c,t_m,t_floor,可重叠向量时间)，再加不可重叠尾段。串行分块逐段求和。τ 不含启动或已另加的部分，缺证据时只报无保护理论下界与保守原价。不能先把总时长除倍率再加同一保护。逐列导出每一候选值和 argmax。若目标更慢，保留原始目标与原因，核查流量和峰值，不用 min 静默制造收益。

- **Indexer** 分主干 QuantLightningIndexerV2、草稿实走 LightningIndexerV2 或量化变体及 Metadata。对每请求每个实际打分头和 query 统计因果可见候选 K，点积 F=2Σ(d_index×K)。另记投影、标量权重、归约、TopK/排序、索引写出及量化 scale，分别判断是否已融合。短尾块与历史长度分桶。选中块只用于下游，不把 GBSA 稀疏长度替代 Indexer 候选长度。
- **Router** 以 MatMulV3 [T,2048]×[256,2048]ᵀ 为例，F=2T×2048×256，B_logical=T×2048×b_x+256×2048×b_w+T×256×b_y，另列实际 bias/scale。按 T 和 N 方向 tile 对齐，再比较带宽、计算和 wave 下限。MoeGatingTopK 取 8、数据重排与共享 gate [1,2048] 单独跟踪。
- **GBSA** 按真实访问块、尾块有效长度、KV 头映射、K/V 各自维度和 dtype，逐项列 Q、K、V、O、索引/页表、mask、scale、工作区溢写及写回。令每类 i 有逻辑字节 L_i、实际可复用范围内唯一字节 U_i、重复读取命中假设 ρ_i，则估算读量 Σ[U_i+(L_i−U_i)(1−ρ_i)]，加实际写量及对齐开销得 B_est。无依据给 ρ=0、1 两界，默认无额外复用为保守情景。B_logical、B_est、B_hbm_counter 和各自 MBU 分栏，物理计数缺失记 NA。MTE 时间不能充当 HBM 字节，prefix 命中不进入 ρ。按同口径对账 MBU=ΣB/(H×Σt_s)，逻辑 MBU 超峰时查复用和单位，不裁剪。
- **GMM1** 令 r_e 为第 e 个专家的有效行，Σr_e=8T_valid（无丢弃时），另列路由前图 padding、无效行、丢弃及每专家 ceil(r_e/M_tile)×M_tile。保存完整直方图、空专家数、P50/P95/max、分组与负载最重核。group_list 仅有 shape 时禁止推定具体分布，报告均匀余数分配和集中到 8 专家的可行敏感性，标估算。K=2048、N=2×512，F_use=2KNΣr_e，F_exec 按实际 tile 补齐重算。每个触及专家的逻辑 W4 权重 ceil(KN/2) 字节，重读另计，量化参数按真实分组轴、scale 个数、dtype、zero 点有无及布局单列。加实际激活、输出、group_list 和 scratch。分开解包、启动、分块尾部。GMM1 截止投影输出，排除独立 SwigluGroupQuant、SwiGlu、DynamicMxQuant、GMM2。

### 17.9 CV 融合与带宽分母

同一物理范围 S，MBU_S=(外存读字节+外存写字节)_S/(H×t_S秒)。MatMul 独立只用自身字节和时间。复合 CV 计所有外部输入、输出、参数、真实中间落盘和回读，片上交接不重复计。没有子核时间时只报复合值，禁止用 MatMul 分子配 CV 分母。MFU 标明是 Cube 核自身还是复合有效值。纯 Vector 的 MFU 留空。禁止平均百分比代替比值。

有时间线用事件并集或已证实的 DAG。核内只有 pipe 统计时取同口径分量 c、v、m，先剥离串行启动 l 和必须串行的 s，完全重叠下界 l+s+max(c,v,m)，串行上界 l+s+c+v+m。若已知有串行边则收紧下界。分块保护并入对应段。固定 B 时 MBU 下界用时间上界，反之亦然。无重叠证据时保留两端，禁止把 1.5× 乘到整段。通信和搬运共享资源时按链路互斥或实测并行能力重排。

### 17.10 固定基线 F0 与重搜 F3

为消除历史 F0 含义歧义，交付同时保留 **F0-cal=Bcal**（原效率校准）和 **F0-limit**（同布局、负载、采信率的 95/85/80/1.5×）。对照旧 B3 的 F0 用后者。F3 只改变准入范围内的布局与负载，锁定 F0-limit 定价、采信、上下文、请求分布、缓存策略、调度上限与角色卡预算。分别报告 F0-limit/Bcal−1、F3/F0-limit−1 和各档/B0−1。另加只打开 Vector 的 V1.5 档，隔离其贡献。每次变更重跑调度，不能用算子加速比直接乘 TPS。

- 同预算一张目标角色卡，可行 TP/PP/DP/EP 仅 1/1/1/1。枚举并记录其它布局因卡数超预算被拒，不把 8 张采集卡合成一服务。D 保持同一配套 P 与 PD 传输，传输按实际 KV 载荷、页/scale/SSM 和链路时延计算。无链路实测时保留延迟边界，通信 0.80 只作用于可缩短带宽项。F3 是该预算和候选集内最优。
- P 从实测 RR 起，按 0.5、0.75、1、1.25、1.5、2 倍扫，CC∈{原值,32,64,96,128} 去重，N=4CC，保留真实到达间隔形状并按 RR 比缩放。可行端仍涨则 RR 每轮 ×1.5 扩展至首个不可行点或连续两次 TPS 增幅 <0.5%。再对每个可行/不可行相邻区间二分至 RR 相对间隔 ≤1%，非单调时补扫边界 ±5% 每 1% 一点。上限 12 轮，未包住峰值标未收敛。D RR=0，CC 从 1 至 128 每整数扫描，N=4CC，保留原点。CC 上限取本方案搜索域，active 仍由调度决定。若最优贴 128 列为边界最优，不宣称全局极限。
- 先验证零失败、完整长度、权重+workspace+图+KV/SSM+保留区逐卡不超实际可用预算、各池无超分配、无持续积压。P 按 total 平均 TTFT 严格 <2000/15000/7000 ms（16K/128K/128K prefix），D 按 Stable 平均 TPOT 严格 <20 ms。每种子均须通过，按平均角色 TPS 最大选，差 ≤0.5% 时取较低时延、较低 KV 峰值、较小负载。无解保留失败原因，边界缺证据给条件候选。
- TTFT=首 token 时间−请求到达，TPOT=逐请求 (末 token−首 token)/(输出数−1) 后按评分窗口平均。TPS=窗口计入的有效 token/同窗秒数/角色物理卡数，精确复用 AISBench 边界规则。D 每步产出按各活跃请求实际接受数、剩余长度求和，g 仅供期望校验。复核稳定区平均活跃量与吞吐×服务时间，偏差追溯出入窗、首 token、排队和调度。P 固定 RR 可能只改善 TTFT。表中不得以静态 B/TPOT 代替服务 TPS。

## 4　sim-run 执行顺序

### 已提供的可执行输入检查

Mac 使用 Python 3.9+ 标准库，不能带 -O。默认离线复核本地 /Users/caochun/Developer/Modelperf/profiling 的十包和已冻结快照。联网复查输出放新目录，不改冻结文件。快照重新采集只读 .37，若 cmp 不同先按 case 追源，不能静默覆盖。

~~~bash
set -euo pipefail
D=/Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229
cd "$D"
shasum -a 256 -c DESIGN_SHA256SUMS
python3 "$D/verify_design.py"
T=$(mktemp -d)
python3 "$D/collect37.py" > "$T/baseline.json"
cmp "$T/baseline.json" "$D/baseline.json"
bash "$D/preflight12.sh" > "$T/preflight12.log"
diff -u "$D/preflight12.log" "$T/preflight12.log"
~~~

[采集脚本](collect37.py) 只读取指定日志与配置，输出结构化摘要。[.12 预检](preflight12.sh) 和[预检日志](preflight12.log) 记录版本、工作区变更条数、设备配置摘要和原包摘要。[方案校验](verify_design.py) 与[报告](design_check.json) 核实源表、十包和文档结构。仅需核输入可加 --inputs，生成表行用 --tables。恢复仓库 gh 后单独执行以下只读核查。

~~~bash
gh issue view 17 --repo Karryking3/Qwen_Simulation --json url,title,body,updatedAt,comments
~~~

### 执行岗需实现的批次脚本接口

以下 run.py、render.py、verify.py 为本轮执行岗开发清单，当前设计交付不含仿真引擎改造。禁止直接执行 B3 的 run.py 作为新结果。参考 [B3 入口](../mfu95-mbu85-resim-b3/run.py)、[原搜索实现](../mfu95-mbu85-resim-full20/run.py)、[旧映射](../engine/targets.py) 和 [A5 runner](../../A5-C8-C4-Calibration/scripts/run_limit_sweeps.py) 的 ModelRunner 构造。去掉旧 CASES、静态 token 常量、冻结单价和跨版本全局补丁。C8/C4 分进程，核对真实 recipe、KV 与执行 dtype。一个入口按 phase 写中间表、上一步摘要和可复现日志。实现后在 Mac 本批 runner/ 下保留源码。

1. .12 的 cc_qwen4_35b_main 内使用 Python 3.12.13，仿真器 /home/c00913619/Simulation/MindStudio-Modeling_calib_1217 在预检时 HEAD 为 62d05ccf98f80485fe7c61de0719ec4d3b7a22bd，有本地修改。仅读取原副本，记录 git diff、未跟踪依赖、实际导入文件 SHA256 和环境，不还原或改写。保存局部覆盖脚本。每批新建目录并保留绝对路径。只传本批脚本、基线摘要和去标识请求证据，禁止携带凭据、原始 prompt 或权重。原包从 .12 现有共享目录直接读。先按 baseline.json 逐个比摘要。
2. extract 生成事件、窗口、分桶与留出清单。map 绑定图和 owner 并做结构门禁。calibrate 冻结原效率后跑 Braw、Bcal、盲验。fixed 在固定条件跑 V1.5、F0-limit 与 Recurrent 对照。search 只改可行候选。render 从全精度表生成 Markdown。verify 独立读取原始数据复算，禁止只读报告里的 PASS 字段。每步非零退出都要保留失败原因。下面为实现后使用的命令模板，批次号 b01 仅首次使用。

~~~bash
set -euo pipefail
D=/Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229
R=/home/c00913619/Simulation/res_output/a5-qwen4-c8c4-1229-b01
H=195.121.28.12
C=cc_qwen4_35b_main
test -s "$D/runner/run.py"
test -s "$D/runner/render.py"
test -s "$D/runner/verify.py"
ssh "$H" "docker exec $C mkdir '$R'"
tar -C "$D" -cf - baseline.json runner | ssh "$H" "docker exec -i $C tar -C '$R' -xf -"
for phase in extract map calibrate fixed search render verify; do
  driver=run
  case "$phase" in render|verify) driver=$phase ;; esac
  ssh "$H" "docker exec -w '$R' -e OMP_NUM_THREADS=1 -e OPENBLAS_NUM_THREADS=1 -e PYTHONDONTWRITEBYTECODE=1 -e HF_HUB_OFFLINE=1 $C timeout -k 5 7200 python3 -B '$R/runner/$driver.py' --phase '$phase' --root '$R' --baseline '$R/baseline.json' --profiles /mnt/share/cc-r369-248-to-2137-20261229/profiling --engine /home/c00913619/Simulation/MindStudio-Modeling_calib_1217 --variants c8,c4 --seed 17,29,37"
done
mkdir "$D/b01"
ssh "$H" "docker exec $C timeout -k 5 900 tar -C '$R' -czf - results" | tar -C "$D/b01" -xzf -
cd "$D/b01/results"
shasum -a 256 -c SHA256SUMS
~~~

所有 phase 解析同一组参数，脚本内将命令、环境、stdout/stderr、耗时、退出码写入 results/logs。若 verify 非零先单独读回失败报告，修复根因后全量复验。结果 tar 只含自生成的相对路径常规文件，拒绝绝对路径、..、链接。原始大文件保持只读，用路径、摘要和定位行号关联。

## 5　应交目录、自动验收与判定

以本批 b01/results/ 为根，主入口为 c8/REVIEW.md、c4/REVIEW.md。每版恰有 calls/<case>.md 五份，文件名严格取表中 case，合计十份，互链到对应版本。每份首屏列 B0/Braw/Bcal/F0-limit/F3、卡数、RR/CC/N、运行/等待、KV 峰值与容量、命中、MTP、TTFT/TPOT、TPS/卡、相对变化和状态。随后给代表步、每种形状次数与单次、累计排名、完整榜外清单、阶段桥接、算子算例和证据链接。Review 展示五行主结果、逐 case Top16、误差分解、边界和失败候选，严禁只选提升组。

| 必交机读产物 | 最小字段或用途 |
|---|---|
| inputs.json、environment.json、split.csv、fit.csv、logs/、runner/ | 数据/代码/设备摘要、依赖、请求重放方式、样本归属、拟合系数和诊断、原命令及本批脚本副本 |
| events.csv.gz、mapping.csv.gz、calls.csv.gz | 包和原行、step/stream、完整形状、图节点、路径、层、owner、price_id、计费权重、匹配状态、单价、次数和累计 |
| components.csv.gz、hc_dedup.csv、shared_up_bridge.csv、gdn.csv、cv.csv、roofline.csv.gz | 每项输入量、单位、原始/预测来源、分量、上下界、限制项、去重前后与替代路径 |
| top16.csv、tail.csv.gz、stage.csv、service.csv、errors.csv | 版本、case、档、rank、阶段、窗口、分支、权重、W/U/O/G、误差及归因 |
| search.csv.gz、summary_f0_f3.csv、issue17.csv | 全部候选、各约束裕量/淘汰原因、胜者复跑、所有档结果、十条整改逐项证据行与判定 |
| verify.json、verify.log、manifest.csv、SHA256SUMS | 应检/实检/通过/失败/跳过和原因、异常文件与行、退出码、相对路径、字节数、SHA256 |

以下为本轮设计验收阈值，服务 SLO 来自 checks 配置，其余为建议工程门槛。对每个 case 独立判定，不以宏平均掩盖失败。

1. **输入与公平性**。10/10 唯一包和正确权重、设备、端口、时间窗、kernel 行数、哈希，10 份 calls、2 份 REVIEW，所有相对链接可达，评级窗口零失败、长度完整。校准/验证 step 交集为空。B0 与快照字段精确一致。F0 锁定全部输入，F3 仅允许约定变量发生变化。必须区分 Total/Stable，D 附两窗成绩和评分请求数。
2. **账本**。100% 原始行有唯一去向，含残段和未知。重复计费、丢失、计负时间、非法倍率、PLE 错层、路由误用通信、Recover 与 Recurrent 双计、Shared_up 独立优化均为零。主干逐层 40/30/10 全匹配，非完整段给边界。按未舍入值重排，自动复算全部调用、Top16+Tail、跨流重叠、阶段、CV、带宽、搜索目标，时间绝对差 ≤max(0.001 µs, 10⁻⁸×阶段 µs)，其它数值相对差 ≤10⁻⁶，零值绝对差 ≤10⁻⁹。显示值允许末位半单位。总表与明细同源。
3. **证据覆盖**。逐 case 以 W 为分母，精确或有直接融合/共享证据的唯一调用时长 ≥95%，unmatched ≤1%，Top16 无不明归属。代理和缺测分别列数量、累计时长、敏感性，禁止无证据提速。无 HBM 计数可交估计区间，不得写成实测 MBU。缺少时间线、逐专家分布、Stable 采信或链路时延时列补采字段及影响，若影响路径选择或改变胜者则结论为条件估计。
4. **校准**。完整留出步按形状分层，阶段耗时绝对百分误差中位 ≤5%、P95 ≤10%。各 case Bcal 对 B0 的角色 TPS 和对应平均 TTFT 或 TPOT 绝对百分误差均 ≤10%，十组 TPS MAPE ≤5%。同窗 D 实际运行均值偏差 ≤max(1 请求,实测均值×5%)，同采样频率 KV 峰值偏差 ≤3 个百分点。无法对齐窗口不判通过。D 的协调器 TTFT 和 P 的 P99 单列诊断。偏差超限按 §2 拆分；无独立留出不推广。极限推演只验公式、资源、覆盖和可行性，不声称实机已达。
5. **反例与冻结**。给 verify.py 输入重复 owner、以单次重排、丢一个尾核、主干 PLE×40、误删共享激活、C4 套 C8、错用 D total、把 P 命中写成 GBSA 复用、偷换采信率、CV 分母错配各一份隔离变体，逐个必须非零退出。正常全量复算后裁决 PASS / NEEDS_FIX / INSUFFICIENT_EVIDENCE，分别退出 0/1/2。必检缺失不能跳过转绿。manifest.csv 列所有载荷文件，不含自身与 SHA256SUMS，SHA256SUMS 再覆盖 manifest 和全部载荷。回传后复验摘要。只有 PM 在证据齐全后按批次、清单摘要、标准版本去重登记，整批新开独立 QA 会话且只送审一次。不得因进度、旧分片或本设计交付提前唤醒 QA。
