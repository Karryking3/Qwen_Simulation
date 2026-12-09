# Qwen_Simulation

## Qwen4-35B-A3B

从 [本轮部署仿真](Qwen4-35b-a3b-Simulation/deployment/README.md) 查看结果。表内链接打开对应边界点的四层循环耗时、Top 15、MFU、MBU 和逐次调用。

- [950 历史压测与留出验证](Qwen4-35b-a3b-Simulation/deployment/replay/fit_cases.csv)
- [纯 P 三种流量](Qwen4-35b-a3b-Simulation/deployment/replay/prefill_best.csv)及[泊松复核](Qwen4-35b-a3b-Simulation/deployment/replay/poisson_check.csv)
- [纯 D 当前配置和放开并发后的对照](Qwen4-35b-a3b-Simulation/deployment/replay/decode_best.csv)
- [复算方法和假设](Qwen4-35b-a3b-Simulation/deployment/replay/README.md)

950 BF16 有历史服务数据校准。量化、A3 和 H20 的吞吐为模型估计。H200 和 A3 单 die 等旧结果见[历史基线](Qwen4-35b-a3b-Simulation/性能仿真.md)。
