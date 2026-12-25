# Batch 3 增量重校准

[审阅](REVIEW.md) · [验收日志](verify.log)

使用原 Batch 2 引擎、MFU 95%、MBU 85%、通信带宽 0.8× 和原 SLO、KV、MTP 条件。TPS 按每物理卡计。P 的 TPS 为输入 token，D 为有效输出 token。

在本目录运行 `python3 run.py > run.log 2>&1`、`python3 render.py`、`python3 verify.py > verify.log`。Python 版本记录在运行日志首行。

R2–R5 沿用 R1 冻结定价。GDN 缺同布局关键路径及独立留出样本。Attention 缺 246/310 桶及跨 PP 布局验证。融合下发由派发摘要给出 1320→636 次和 71.49→37.84 µs/层，缺 Host/Device 时间线。S1 与 S2 的服务结果待验证，ACL 数值仅列单层敏感性。Q38 纯 D 的 16K 和 128K 均缺全 rank 同步窗口。逐引擎 KV 峰值未知，PLE Host 搬运及 GBSA/Indexer HBM 沿用模型口径。

映射采用场景、主干/草稿与 dtype 选择候选，CSV 保留本地形状。逐条实际命中、C4 独立版本、融合 EP 计费消重与完全限定的实现键仍待核。映射展示不参与定价。
