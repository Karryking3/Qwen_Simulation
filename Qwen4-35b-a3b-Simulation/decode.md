# 部署校准后的纯 Decode 仿真

> [本轮部署结果与逐层调用](deployment/README.md)。以下为历史版本，保留用于对照。

> [纯 P 复核与 A3 C8、950 C8/C4 仿真](kv_review.md)。旧纯 P 表未按部署单步预算重搜，仅供参考。

[逐层索引](operators/README.md) · [边界数值](decode.csv) · [A3 和 950 容量依据](部署校准.md)

D1 为 16K/1K，D2 为 128K/1K，128K4K 输出 4K，1M 为总长 1,048,576（含 1K 输出）。点击场景看对应并发的逐层调用。均为 MTP3，PLE 在 DDR，独立请求，不抵扣共享前缀。TPOT 单位 ms，最差值取三个随机种子的平均 TPOT 中最大者，要求严格小于 20。

|部署|场景|总并发|平均 TPOT|最差种子|净 TPS|
|---|---|---:|---:|---:|---:|
|A3_dual|[D1](operators/A3_dual-D1-history.md)|64|13.98618|13.99509|4576.01|
|A3_dual|[D2](operators/A3_dual-D2-history.md)|18|11.84213|11.86766|1520.18|
|A5_950DT|[D1](operators/A5_950DT-D1-history.md)|85|9.94852|9.95177|8544.65|
|A5_950DT|[D2](operators/A5_950DT-D2-history.md)|17|7.44949|7.4567|2280.63|
|H20_BF16|[D1](operators/H20_BF16-D1-history.md)|114|19.90643|19.91883|5726.91|
|H20_NVFP4|[D1](operators/H20_NVFP4-D1-history.md)|118|19.92554|19.93832|5922.44|
|H20_BF16|[D2](operators/H20_BF16-D2-history.md)|16|10.18811|10.19869|1569.85|
|H20_NVFP4|[D2](operators/H20_NVFP4-D2-history.md)|55|15.7657|15.77844|3488.88|
|H20_BF16|[128K4K](operators/H20_BF16-128K4K-history.md)|16|10.19309|10.19801|1569.78|
|H20_NVFP4|[128K4K](operators/H20_NVFP4-128K4K-history.md)|54|15.64474|15.65338|3451.83|
|H20_BF16|[1M](operators/H20_BF16-1M-history.md)|2|6.39053|6.40955|312.83|
|H20_NVFP4|[1M](operators/H20_NVFP4-1M-history.md)|7|11.07661|11.12555|632.02|

## H20 单卡

按 [Issue #2](https://github.com/Karryking3/Qwen_Simulation/issues/2) 的 FP8 权重、TP1、MTP3、128 路调度配置比较。非 C8 对照将主 KV 和 Indexer 都设为 BF16。Issue 组主 KV 为 NVFP4，Indexer 为 FP8。启动容量用作输入，尚无同配置实测吞吐。

- 设备 95.08 GiB，服务预算 90.32，扣权重和非 Torch 38.40、激活峰值 1.18 后为 50.74。扩容后按日志取 49.55 GiB，差 1.19。捕图、临时激活和 encoder 不再重复扣。3656 块和 7,386,500 等效 tokens 同为日志输入，折合每块 13.88 MiB、每 token 7.03 KiB。混合池折算不能作为物理页长。
- BF16 沿用同一池。每 token 增量按 11 份主缓存 × K/V 两份 × 2 头 × 256 × (2−0.5625) 字节，加 10 份 Indexer × 128 ÷ 4 × (2−1) 字节，共 16,512 字节。NVFP4 按每 16 个元素一个字节 scale。循环缓存、状态、页填充等残差保持不变，推算约 2,243,484 等效 tokens。BF16 的 128K/1K 距 17 路仅差约 0.10%，对页布局非常敏感。
- 16K 两组均受时延限制。BF16 增至 115 路时最差 20.021 ms，量化组增至 119 路时为 20.039 ms。长上下文按等效容量整除，128K 两档留三个草稿位置，1M 按日志最大长度计算。实际块预留可能降低并发。
- 量化组使用同批次 TensorCast 图，对 QSA sparse attention 和 Indexer 的 readwrite 字节分别乘 0.28125 和 0.5，按 4 TB/s 扣除节省时间，保留矩阵计算下限。其余事件不变。该近似可能高估节省，未单独模拟解量化、实际 Triton 内核、异步调度或捕图收益。附件保留底图 dtype，时间和流量已调整。不能将 118 路视作实机已验证边界。

## A3 和 950

A3 双 die 按 DP2+EP2 重跑，每副本分别为 32、9。950 按 85、17 路重跑。950 D2 同并发实测约 10.1 ms、1744 TPS，表内保留模型预测以展示残差。生产估算优先采用该实测点。其余容量点仍需压测。

## 复算

[anchors.txt](anchors.txt) 每行依次为采样标识、是否使用 NVFP4 近似、输入长度、输出长度、起始/中间/末尾三步的毫秒数（含 DDR 链路）。运行 [replay_decode.py](replay_decode.py) 按平均上下文插值，使用历史采信分布连续补充请求，生成 decode.csv。逐层附件只保留达标边界的中间步。结果为所测边界估算，未穷举所有调度策略。
