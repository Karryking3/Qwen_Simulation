# 4.12 离线复算依赖

从本仓根目录运行，使用 Python 3.9 或以上版本的标准库，保留断言。首次检出先重建归档，再给主程序一个未使用的输出目录。

```sh
python3 -B E2E-Top16/archive/rebuild.py
python3 -B E2E-Top16/engine/replay.py --source E2E-Top16/archive --out ../e2e-control/archive-test
diff -qr -x run.log E2E-Top16/data ../e2e-control/archive-test
```

复算不需要同级上游仓库、网络、设备或原始 profiling 文件。主程序另读本仓的 `team_matrix20/v4/top16.csv`、`engine/targets.py` 和 `engine/hc19731.csv`（后两项位于 E2E-Top16 下）。同一 Python 环境下可按上面命令逐字节比对。跨环境时 manifest.json 记录的 Python 版本和浮点末位可能不同。run.log 是另存的控制台输出。

## 归档范围

[依赖清单](../data/archive-dependencies.json) 记录主程序实际打开的 228 个归档文件及 SHA-256。重建脚本先校验清单本身，再验证所有输入和已有副本。校验失败直接报出相对路径，不覆盖已有文件。重复运行只补缺失项。

- 本目录随附 4.12 的 [run412.py](Calibrated-Limits/rerun4_12/run412.py)、[paired.py](Calibrated-Limits/rerun4_12/paired.py) 和 [results/summary.csv](Calibrated-Limits/rerun4_12/results/summary.csv)，共 41,883 字节。三项均与上游 4.12 原始结果清单逐项相符。summary 用于复算后的基线核对。
- 其余 225 项按相对路径取自本仓，重建后占 16,106,048 字节，由本目录的 .gitignore 排除。包括 4.9 清单及其 198 个输入、22 个输出、两张 4.10 对照表和 4.11 的 bridge.py、stress.py。部分文件仅用于 bridge.check_io 完整性校验，裁掉会导致原校验失败。
- raw1 至 raw4 中的 JSONL 是仿真计算图。kernel_profiles.json 与 attention_profile49.json 是聚合统计。请求回放使用相对时序和计数。此归档仅覆盖上述 replay.py 的服务复算路径，未打包完整上游分析流程。
