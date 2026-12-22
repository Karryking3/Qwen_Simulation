# Top16 标准情景离线复算

从仓库根目录执行。使用 Python 3.9 或更高版本的标准库，保留断言。首次检出先重建本仓归档。输出参数指向一个尚未创建的目录，父目录需可写。每次复跑请更换输出目录。

```sh
python3 -B E2E-Top16/archive/rebuild.py
python3 -B -E -s E2E-Top16/standard/engine/run.py --out ./top16-replay
python3 -B -E -s E2E-Top16/standard/engine/verify.py --out ./top16-replay
```

## 输入与输出

- `archive_local.py` 校验本仓 `E2E-Top16/data/archive-dependencies.json` 的归档文件，加载 `E2E-Top16/archive/Calibrated-Limits/rerun4_12`。历史排名来自 `E2E-Top16/data/top16.csv`。复算不依赖其他仓库、网络或设备。
- `ideal/run.py` 保留计算源文件原始字节，入口 `run.py` 在输出目录旁创建临时工作区，适配计算源要求的相对路径，成功后移动结果到指定目录。请使用入口运行。清单内的 `run.py` 哈希对应 `ideal/run.py`，`data/` 对应输出目录。
- 原始输出包括 `top16_selection.csv`、`graph_audit.csv`、`candidates.csv`、`service.csv` 和 `manifest.json`。复验脚本验证计算源及输出哈希，并与本仓 `E2E-Top16/standard/data` 的四张对应表逐字节对照，图审计表先解压再比较。报告加工的展示表和质量统计不在该计算入口的输出范围。原复验环境为 Python 3.9.6，其他环境可能有浮点末位、Python 版本字符串及哈希差异。

## 口径边界

20 组各保留 16 个排名槽位，180 个来自历史计时，140 个按原布局的模型工作量补位。多条来源命中同一 HC 节点时按层及角色取并集，只计一次。四个独立 SwiGLU 和两个状态提交项没有独立图价，不能再次扣减。校准和重搜按同采信率与固定 75% 各输出 20 行，P 的两个口径共用结果。P 用每物理卡输入 TPS 和平均 TTFT，D 用每物理卡稳定有效输出 TPS 和平均 TPOT。

**复现判定与工程可行性分开。** 本版 `top16_ideal` 的 D 非纯 Vector 路径只按 80% 带宽估时，未保留计算瓶颈。由此产生的 MFU 超过 100% 时，复验脚本会告警。该列只能用于观察纯带宽假设的影响。`selected_tps` 在该理想值和 4.12 基线中取较大值，不能视为工程可达值。工程对照参见 `engineering_tps` 和候选表 `top16_engineering`。图中 Vector 分类及基准耗时由模型提供，缺同形状实测时不能据此声称已实现 1.5 倍加速。
