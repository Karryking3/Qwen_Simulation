# b03 本地验收与执行交接

本地 CPU 回放使用 b02 冻结的事件、映射、时间分割、到达序列和 ModelRunner 代表点。重新拟合、定价、调度、搜索、出表并逐行回查本地十个 .37 原始 profiling 归档。未重跑 .12 ModelRunner，未采新硬件数据。原 b02、正式 b03 与本地预验目录相互独立。

**专项完成，整批 NEEDS_FIX，exit 1。** [本地逐行核验](b03-local/results/verify.json)覆盖 509,311 行。[专项复核](b03-local/audit.json)覆盖外部 Decode 70,714 条、13/13 反例和 10/10 组零吞吐倒挂。另有 13 次人为注入吞吐倒挂的检查。保留原服务级总门禁，TPS MAPE 为 6.0206%（b02 为 6.0199%，阈值 5%），9 组未同时通过服务和分层留出校准，仍有 15,345 条算子警告。缺 Stable 窗口 active/KV、逐池和逐专家记录，原验收器仍列出 Issue #17 待复核。未派发执行或 QA。

## 128K Pure-P 耗时

偏差按 100 × (Σ Bcal / Σ实测 − 1) 算，保留符号。下表与 comparison_1229/time.csv 的原 owner 对齐。全量含训练段，test 单独统计。

|路径|b02 全量|b03 全量|b02 test|b03 test|
|---|---:|---:|---:|---:|
|C4 prefill/QSA.Indexer/QuantLightningIndexerV2|−26.63%|−0.47%|−45.85%|−0.80%|
|C4 prefill/Aux/Cast|−23.85%|−0.47%|−43.08%|−0.86%|
|C8 draft1/QSA.Indexer/LightningIndexerV2|−19.45%|+0.88%|−42.00%|+1.91%|
|C8 prefill/QSA/GenericBlockSparseAttention|−12.76%|−2.21%|−30.50%|−1.79%|

[完整路径和 Type](b03-local/timing.csv) · [C4 分 chunk](b03-local/results/c4/calls/128k-1-pure-p.md) · [C8 分 chunk](b03-local/results/c8/calls/128k-1-pure-p.md) · [拟合参数](b03-local/results/fit.csv)

- C4 训练 chunk 1–4，验证 5–7。C8 训练 1–6，验证 7–9。每段 8192 token。仅覆盖两个 128K Pure-P 采样前段，不能推断第 16 段误差。C4 没有独立 BF16 LIv2。按实际出现的四类 Type 统计，7 组留出累计绝对偏差最大 1.91%，21 个留出 chunk × Type 组合最大 2.87%。不要求每条调用、每个小分支或训练段单点都低于 3%。例如 C8 首段 GBSA 偏差 −10.24%。
- 训练时先按历史长度平均，做含非负截距与斜率的一元回归。Indexer 工作量为 Σ floor((h+j)/4)。C4 的 FLOAT [8192,2,256] Cast 按路径和形状分桶，以同一因果工作量估算墙钟时间，其余 Cast 按元素数，常量输入退化为零斜率。部分 Cast 与 Indexer 同时执行，长墙钟不等于等量向量计算。GBSA 以训练集首末增量判断，增量递减时用 T log(1+h/T)，否则以最近三个训练点对因果量拟合局部斜率。两者均是时间代理，GBSA 访存仍按并集建模。
- 参数只读训练行。曾查看 b02 的逐 chunk 曲线和不同窗口外推误差，因此这批留出结果是已知数据上的回放，独立泛化仍需新采样。[隔离复验](b03-local/leak_check.json) 将全部 test 时长和 PMU 字段替成无效文本，重建训练参数并复算目标价格。原始时间戳仍用于还原多流依赖和空隙，不能将阶段回放称作全盲预测。
- 六个留出阶段的最大绝对偏差由 14.39% 降至 0.50%。[阶段表](b03-local/results/holdout.csv)的 step 从 0 起，报告中 chunk 从 1 起。服务模型沿用 train 步循环，未将 7 或 9 个实测 chunk 当成完整请求。

## 访存与计算

[.37 只读源码证据](b03-local/r369.log)记录独立 Docker socket 下两个容器的镜像与文件摘要。CANN 9.3.0.P253 arch35 常规实现，QLIv2 topk ≤6144、LIv2 组大小 ≤32 且 topk ≤2048 时 S1 为 4，本批四头和 512 均满足。Wave31 的 S1=32 仅作历史对照。gbsa_union.py 限 Prefill，Union 8×4。并集基数沿用 Qwen3.8 第 11 层 p50，缺 Qwen4 的 union_count、实际 fast path 元数据和本批 Memory PMU，不能将源码常量当作逐次实测。

[Decode 对照](b03-local/decode.csv)按实际 us 归一。两种 Indexer 按 active × q 计有效行，K 与 K-scale 组内共用，保留逐 query 的 B_logical，计入有效页表和 M=16 执行补齐。GBSA 保持逐 query 读取。128K verify 的 C4/C8 QLIv2 MBU 分别由 25.26% / 60.41% 降至 8.23% / 19.59%。C8 draft1 LIv2 在 128K 从 101.94% 降至 33.02%，合计 16K 和 128K 的 108 次带宽地板超实测告警消除。七类 HC 按图行数 T 补算，inferred_shape 为合并读写宽度。GDN 用 6 × valid × 32 × 128² 递推等效 FLOPs，未测实际 Cube 指令数。

峰值为 32 核 27/216/432/865/1730 TOPS 和 4 × 1024⁴ B/s。TGR 与矩阵乘仅以最低外部字节除以 0.85H。GM 为分块重读及中间流量的估计，MBU_gm_est 按同一 H 归一，可大于 100%。隐含命中率为 1 − 外部读 / GM 读，工作区写单独计量。分块来自历史对照下的近似，未核验实际 tiling。无该模型的 GM 字段留空。

|128K Pure-P，单次 MB|外部估算|GM 估算|历史 ledger GM|差异|
|---|---:|---:|---:|---:|
|C4 TGR|176.32|1648.52|1521.83|+8.33%|
|C8 TGR|176.32|1648.52|1636.88|+0.71%|
|C4 QuantBatchMatmulV3|94.15|616.75|621.15|−0.71%|
|C8 QuantBatchMatmulV3|99.84|662.44|621.13|+6.65%|
|C4 MatMulV3|82.64|326.94|313.58|+4.26%|
|C8 MatMulV3|63.85|313.09|324.34|−3.47%|
|C4 GMM2|428.87|696.26|637.96|+9.14%|
|C8 GMM1|557.84|1526.73|1416.58|+7.78%|
|C8 GMM2|445.65|964.69|1045.52|−7.73%|

[汇总](b03-local/gm.csv)和[按形状对照](b03-local/gm_shapes.csv)保留历史样本数。历史 1225 的 TGR 约 1738 MB。不同版本的耗时与形状分布不同，尤其 C8 QuantBatchMatmulV3 调用数为 1215 对 1305，不能直接解释为性能变化。C4 仅 GMM2 有同形参考，汇总行混合两种投影，不能以它评定误差。

对 M 行、K 输入、N 输出、E 个触及专家，GMM 外部量为 MK × 激活字宽 + EKN/2 + 2MN + (M+EN)K/32 + 256×8。C4 GMM2 依次为 16,777,216、134,217,728、268,435,456、9,437,184、2,048 B。分块按 256×128 对各专家分别计数。采用前段对照选择同一分块后，[历史后段复算](b03-local/gmm_pmu.csv)在 C4 第 8–16 段、C8 第 10–16 段的三种可比形状分别偏离 +9.33%、+7.92%、−7.65%。后段来自同一历史实验，仍需同版硬件计数器验证。

## 服务级结果

同口径 Bcal 对 B0 的绝对百分偏差，P 为输入 TPS 和 TTFT，D 为有效输出 TPS 和 TPOT。单项阈值均为 10%，另检每种形状的留出样本数及中位数、P95。吞吐无倒挂只检 F0-limit 相对 Bcal 及 C8 P 的 V1.5，无法替代外部校准。[服务误差](b03-local/results/errors.csv) · [搜索结果](b03-local/results/summary_f0_f3.csv)

|场景|TPS|延迟|综合校准|
|---|---:|---:|---|
|c8/128k-1-pure-p|3.00%|56.11%|超限或样本不足|
|c8/128k-1-single-prefix-pure-p|6.39%|78.43%|超限或样本不足|
|c8/128k-1k-pure-d|7.18%|22.49%|超限或样本不足|
|c8/16k-1-pure-p|0.16%|29.39%|超限或样本不足|
|c8/16k-1k-pure-d|11.84%|5.14%|超限或样本不足|
|c4/128k-1-pure-p|1.08%|34.35%|超限或样本不足|
|c4/128k-1-single-prefix-pure-p|3.96%|53.83%|超限或样本不足|
|c4/128k-1k-pure-d|18.28%|6.74%|超限或样本不足|
|c4/16k-1-pure-p|1.61%|123.09%|超限或样本不足|
|c4/16k-1k-pure-d|6.69%|5.98%|通过|

## 执行边界

正式执行从本机发起，由启动器传输冻结输入到 .12 并回收。保留原有校准和证据门禁。验收失败时仍回收文件，检查 b03/results/verify.json，不得复用同名批次重跑。

```sh
python3 -B /Users/caochun/Developer/Qwen4-35b-a3b/qwen-e2e-review/E2E-Top16/a5-qwen4-c8c4-1229/runner/run.py --phase batch --batch-id b03
```

本地复查用 b03-local/audit.py、gm_check.py、leak_check.py。独立重算需在同级新目录复制 b03-local 下的 .py 与 go.sh，再调用该副本的 go.sh。脚本保留总验收退出码。b03-local/pilot 是初始方案，未纳入交付清单。最终证据以 B03_MANIFEST.csv、b03-local/results/manifest.csv 和对应摘要为准。
