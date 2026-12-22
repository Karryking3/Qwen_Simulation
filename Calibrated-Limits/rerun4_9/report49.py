"""Generate a standalone 4.9 Obsidian record. File creation is exclusive."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def table(head,body,text=(0,)):
    rows=['| '+' | '.join(head)+' |','|'+'|'.join('---' if i in text else '---:' for i in range(len(head)))+'|']
    for line in body:
        assert len(line)==len(head)
        rows.append('| '+' | '.join(map(str,line))+' |')
    return '\n'.join(rows)


def fmt(n,digits=0):
    return '—' if n in ('',None) else f'{float(n):,.{digits}f}'


def name(r):
    return ('Qwen4' if r['model']=='Q4' else 'Qwen3.8')+' '+r['hw']+' '+cases[r['case']]


def compact(x):
    return x.split(' @')[0].replace('TP','').replace('PP','').replace('DP','').replace('EP','')


cases={'P1':'P 16K','P2':'P 128K','P3':'P 128K PC90','D1':'D 16K','D2':'D 128K'}


def report(out):
    meta=json.loads((out/'manifest.json').read_text())
    for p,h in meta['outputs'].items():
        assert hashlib.sha256((out/p).read_bytes()).hexdigest()==h
    def read(stem):
        with (out/(stem+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))
    def links(*spec):
        return ' · '.join(f'[{title}]({(out/(stem+".csv")).as_uri()})' for title,stem in spec)
    results=read('summary')
    assert len(results)==20
    ds=[r for r in results if r['case'][0]=='D']
    ps=[r for r in results if r['case'][0]=='P']
    bridge=read('matched_layout')
    first=results[0]
    pp0,pp1=bridge[:2]
    assert pp1['bottleneck_now']=='True' and first['case']=='P1'
    lines=[]
    put=lines.append
    put('''---
title: "Qwen4 与 Qwen3.8 工程极限仿真 4.9"
version: "4.9"
tags: [Qwen4, Qwen3.8-Flash-Next, 仿真校准, Ascend-A3, Ascend-A5, AISBench, MTP]
---

# 4.9　算子优化后，同样的卡能跑到多少

> [!summary] 怎么用这份结果
> **4.9 目标**是同卡数下重新搜索并行方案、分块、发压速度或并发后，模型给出的工程估计。先看原布局列判断当前部署的空间，再看寻优结果判断改布局是否值得。保守、目标、积极三档反映假设变化，不能代替实机复测。''')
    put(f'''Qwen4 A3 纯 P 16K 从实测 **{fmt(first['observed'])}**、4.8 估计 **{fmt(first['estimate48'])}**，变为 4.9 目标 **{fmt(first['target'])} TPS/卡**。这次把原先保留的 {fmt(pp1['other_before'],1)} ms 拆进 HC、投影、路由、访存、草稿和其余操作。按新模型，这部分仍需 {fmt(pp1['other_rebuilt'],1)} ms。''')
    put(links(('20 档中文总表','all_cases_4_9'),('完整结果','summary'),('逐阶段新旧对照','matched_layout'),
              ('算子与形状','operators'),('原档回放','calibration')))
    put('''## 一、20 档结果

全部单位都是 token/s/物理卡。Qwen4-35B-A3B 单侧一张卡，Qwen3.8-Flash-Next 单侧四张卡。A3 752T 每卡两颗 die，A5 486T 每卡一个计算设备。排布列依次为 TP/PP/DP/EP。纯 P 各档选中的分块都是 8,192。P 和 D 独立计卡。

- **纯 P** 只出 1 token。16K、128K、128K 前缀命中约 90% 的平均 TTFT 分别严格小于 2、15、7 秒。用原请求数下的全程输入 TPS，PC90 按完整输入计等效吞吐。
- **纯 D** 单前缀预热，P 开缓存，D 不复用，RR=0，输出 1,024 token。按 4C 条请求的 AISBench stable 输出 TPS 选档，平均 stable TPOT 严格小于 20 ms。校准按实际采信率，工程主表统一 75%。A3 用 MTP3，A5 用 MTP2。
- **场景区间** 取保守和积极情景各自寻优的结果，允许最优排布变化。表中升幅相对原压测，包含改变并发、分块、采信率和并行布局的影响。未用 1.3 硬件折算。''')
    for m,title in (('Q4','Qwen4-35B-A3B'),('Q38','Qwen3.8-Flash-Next')):
        put('### '+title)
        put(table(['平台与场景','实测','4.8','4.9 原布局','4.9 目标','较实测','慢至快','寻优排布'],
            ([r['hw']+' '+cases[r['case']],fmt(r['observed'])+(' †' if r['observed_pass']=='False' else ''),
              fmt(r['estimate48']),fmt(r['same_layout']),'**'+fmt(r['target'])+'**',
              f"{float(r['vs_measured_pct']):+.1f}%",fmt(r['slow'])+'–'+fmt(r['fast']),compact(r['layout'])]
              for r in results if r['model']==m),(0,6,7)))
    put('''† Qwen3.8 A5 D 16K 原表记录为 20.0 ms，按严格门槛未通过，此行升幅用于对照历史值。

> [!important] 有几档低于 4.8
> 计算时允许下调旧预测。Qwen3.8 A3 D 128K 的实测采信率为 88.86%，统一为 75% 后，目标低于历史实测。Qwen3.8 A5 纯 P 的换布局收益受通信实现影响。4.9 保留了首轮草稿重算、必要读写和未分类内核的时间。''')
    put('''## 二、Qwen4 A3 16K，为什么离 18.8 万还有距离

[[qwen4仿真校准记录4.8]] 的 188,032 TPS/卡是把资源利用率推至峰值、把能重叠的资源放在一起计算的粗略上界。它用 DP2。固定到实际 PP2 的旧理想值仍有 185,147，换排布只能解释约 1.6% 的差别。4.9 按依赖顺序计算，同一个请求要经过多次小矩阵、稀疏读写、状态更新和通信，不能把它们全部压进一次大矩阵耗时里。

按 TP1/PP2/DP1/EP1、每块 8,192 算，下面是第二个流水段处理两块的累计时间。两段能同时处理不同工作，持续吞吐由较慢一段决定。''')
    body=[]
    for label,a,b in [(g,'before_'+g,'after_'+g) for g in ['GMM1','GMM2','QSA','GDN','Indexer']]+[
                ('五组合计','core_before','core_rebuilt'),('其余工作','other_before','other_rebuilt'),('总计','calibrated','target')]:
        body.append([label,fmt(pp1[a],2),fmt(pp1[b],2),fmt(float(pp1[a])-float(pp1[b]),2)])
    put(table(['PP1 耗时分解','校准 ms','4.9 目标 ms','节省 ms'],body))
    def add(*cols):
        return sum(float(pp1[c]) for c in cols)
    details=[
        ('HC 低秩矩阵及残差合并',add('part_HC','part_AuxHC')),
        ('QKV、线性注意力等投影',add('part_Projection')),
        ('路由矩阵、Top-K、重排与合并',add('part_Router','part_Route')),
        ('归一化、激活、卷积与量化',add('part_Norm','part_Activation','part_Quant')),
        ('KV 与索引准备',add('part_Cache')),('共享专家、输出头与采样',add('part_Shared','part_Head','part_Sampling')),
        ('草稿层',add('part_Draft')),('暴露通信、设备空隙和未分类时间',add('net','gap','unpriced'))]
    assert abs(sum(x for _,x in details)-float(pp1['other_rebuilt']))<.0001
    put(table(['其余工作重新估算','4.9 目标 ms'],([x,fmt(y,2)] for x,y in details)))
    put(f"""原校准周期 {fmt(pp1['calibrated'],2)} ms，4.8 只把它降到 {fmt(pp1['previous'],2)} ms。4.9 的两段各用 **{fmt(pp0['target'],2)} 和 {fmt(pp1['target'],2)} ms**。按 16,384 ÷ {float(pp1['target'])/1000:.6f} 算，设备连续处理约 {fmt(first['device'])} TPS。再按原 {first['n']} 条请求计首包和排空，得到 **{fmt(first['target'])} TPS**。原始剩余时间没有逐项实测归因，第二张表列出的是按新形状估算的目标成本。

其中，A3 实抓 7,680 行块的 HC 主核约 0.937 ms × 40 次，单块约 37.5 ms。4.9 另计合并工作，且输入改为两块 8,192。两组数字不能直接相减。""")
    put('''## 三、纯 D 的并发、采信率与统计窗口

C 是整组客户端数。每路请求的排队和首包阶段不占用同样的解码资源。下表同时给出估计的平均解码数、可重建的峰值和整组显存驻留容量。4.9 主场景的首轮草稿保留验证宽度，其余轮次每次 1 行。A5 的实测路径是 3 行再 1 行。A3 暂按 4、1、1 行。每步有效产出为 1 + 草稿数 × 采信率。''')
    put(table(['场景','实测采信率','保持采信率寻优','75% 寻优','C','平均解码','峰值 / 容量','TPOT ms','下一档 ms'],
        ([name(r),f"{float(r['actual_rate']):.2%}",fmt(r['at_measured_rate']),fmt(r['target']),r['clients'],
          fmt(r['active'],2),(r['peak'] or '未知')+' / '+r['cap'],fmt(r['target_ms'],5),
          fmt(r['next_ms'],4) if r['next_ms'] else '驻留边界'] for r in ds)))
    put('下一档指最大通过并发加一。选中的吞吐最优并发可以低于最大通过并发。接近 20 ms 的点只有计算精度上的余量。')
    put(table(['场景','实测全程','目标 stable','目标全程','全程 TPOT ms','设备连续','双门槛 C','双门槛 stable / 全程'],
         ([name(r),fmt(r['old_full']),fmt(r['target']),fmt(r['full']),fmt(r['full_tpot'],3),fmt(r['device']),
           r['joint_clients'] or '—',fmt(r['joint'])+' / '+fmt(r['joint_full']) if r['joint'] else '—'] for r in ds)))
    d=ds[0]
    put(f"""**Qwen4 A3 16K** 在 {d['clients']} 并发时，stable TPOT 为 {fmt(d['target_ms'],3)} ms，全程为 {fmt(d['full_tpot'],3)} ms。两项都要过线时，先验证 **{d['joint_clients']} 并发**。如果采信率仍为 {float(d['actual_rate']):.2%}，同卡寻优约 {fmt(d['at_measured_rate'])} TPS。

Qwen4 用 920 条历史请求的时间戳重排首包和完成事件。用原图档校准工作量，再将平均有效工作归一到 1,023 个后续 token，保持请求间差异。stable 按启动时刻选择请求，计入这些请求的全部输出，部分 token 会在窗口结束后生成。全程取所有请求实际经历的时间。设备连续值在同一布局下独立搜索满足设备 TPOT 的批量，不能用 stable 的放大量增加设备容量。""")
    put('''Qwen3.8 缺逐请求时序。按原档平均在途比例和窗口占比求解。若平均在途数为 M，则平均解码数 B = M × 1023 × TPOT / (TTFT + 1023 × TPOT)。按 B/DP 插值步时，反复求解 B，再按 3C × 1024 / stable 窗口秒数 / 4 折单卡。峰值和预测全程留空。尤其是 A5 两档，平均驻留接近上限，无法据此证明每个 DP 峰值都能放下。''')
    put(table(['场景','保留原调度限制','C 不超驻留容量','首包同比变慢','草稿均为单行','50 ms 的 C','50 ms stable','50 ms 排布'],
         ([name(r),fmt(r['default']),fmt(r['all_resident']),fmt(r['ttft_rises']),fmt(r['compact']),
           r['at50_clients'],fmt(r['at50']),compact(r['at50_layout'])] for r in ds),(0,7)))
    put('每列单独重搜。首包压力情景令 TTFT 随客户端数同比增加，最低保留原值。因为最优并发、稳定窗边界和平均驻留同时变化，stable 有时会略升。全部单行只用于观察草稿开销。50 ms 情景离原负载更远，未证明 P 供给、排队和 KV 占用能满足要求。')
    put(links(('全部并发与窗口','stable_curve'),('各条件最优并发','stable_limits'),('设备批量与时延','device_curve'),('显存与调度','capacity')))

    put('''## 四、纯 P 发压与重算量

按原客户端数和请求数，匀速发起并轮流分配至各 DP。用原压测总时长与平均 TTFT 拟合初始延时和每个 DP 的接收间隔。保留原服务周期超过原计算图周期的正差。换布局后不把新设备时间再乘一个实测倍数。每个分块既等待上一段完成，又等待本段空闲。按有限轮平均 TTFT 搜发压边界，同时求不持续积压的平稳 RR。建议从平稳 RR 开始复测。''')
    put(table(['场景','平稳 RR','平稳 TTFT 秒','平稳有限轮 TPS','临界 RR','临界完成 QPS','临界有限轮 TPS','长期服务 TPS'],
        ([name(r),fmt(r['smooth_rr'],5),fmt(float(r['smooth_ms'])/1000,3),fmt(r['smooth']),fmt(r['rr'],5),
          fmt(r['done_qps'],5),fmt(r['target']),fmt(r['steady'])] for r in ps)))
    put('RR 和完成 QPS 均为整组每秒请求数。临界 RR 对测试长度敏感，计算中保留严格小于门槛的数值余量，显示位数可能舍入到门槛。')
    put(table(['PC90','命中 token 假设','占 128K','每请求重算','等效输入 TPS','重算 TPS'],
        ([name(r),fmt(r['hit']),f"{int(r['hit'])/131072:.2%}",fmt(r['new']),fmt(r['target']),fmt(r['new_tps'])]
         for r in ps if r['case']=='P3')))
    put('两个冷输入档关闭前缀缓存。PC90 是额外保留的热前缀档。按 131,072 的名义长度减去归档前缀求重算量，等效输入用实测输入总数。分片与缓存块改变后，实际命中页数需要复核。')
    put('''### Qwen3.8 A5 的并行方案

TP2/DP2 是原布局。TP1/DP4 在 A2A 路由假设下得分更高。另算保持已观测的 AllGather/ReduceScatter 路径，按 8K 实测通信时间与额外的本地路由行数推算，再独立寻优。''')
    put(table(['场景','原布局','同卡 A2A','同卡 AG/RS','AG/RS 排布','关闭 EP 重叠'],
         ([cases[r['case']],fmt(r['same_layout']),fmt(r['target']),fmt(r['agrs']),compact(r['agrs_layout']),
           fmt(r['serial_net'])] for r in ps if (r['model'],r['hw'])==('Q38','A5')),(0,4)))
    put(links(('所有纯 P 方案','prefill'),('各布局各阶段时间','stage_costs'),('选中布局时间分配','time_breakdown')))
    put('''## 五、推导与证据

### 从形状推时间

1. **矩阵与专家。** 使用模型配置的维度、层数、头数、量化和切分，计算每个矩阵的有效与实际发射工作量。专家按独立 Top-K 路由估算触达权重和每专家 16 行补齐，继续计矩阵分块、尾部和核间波次。把填充后计算时间、向量收尾、必要读写和最短调用时间合成单核耗时。可比较的稠密矩阵按算子类型等权，慢、中、快分别取低四分位、中位和高四分位资源利用率。同名有更好的观测时保留更好的效率。GMM 的高效实现、低秩矩阵融合和均衡路由需要实机验证。
2. **QSA、Indexer 和 GDN。** 主干计算与草稿分别计时。QSA 逐行统计因果可见的 KV、稀疏候选并集、矩阵分块与页读取。P 以相邻 1、2、4 组复用，D 以单行、相邻两行、同请求校验行复用作为三种情景。Indexer 计压缩位置和 Top-K 写出。GDN 预填按 64 行分块，目标融合部分中间状态读写。解码保留验证、更新和提交。A5 额外的 BF16 LightningIndexerV2 草稿已计入。
3. **辅助核与融合。** 按向量工作量、数据类型和必要读写估计每项成本。能共用中间结果时扣除相应写回、重读和重复启动。把 HC 合并、路由、压缩、量化、归一化、卷积、采样、PLE 查表和门控展开。PLE 的主机访问按实测访问斜率估计。低位表、KV 与临时激活的存储位置分别处理。
4. **依赖与重叠。** 有依赖的算子顺序累计。EP 按最忙目的端的流量、链路带宽和启动成本计算。共享专家和其它分片的 GMM 提供可重叠时间。每专家平均路由行数足以分出两组 16 行时才考虑双缓冲，快档最多四组。保留串行首尾，已观测的重叠与推导重叠只取较大者。TP 和发端 PP 传输保留，草稿 EP 不与主干重叠。
5. **设备空隙与遗漏成本。** 设备步内空闲按同类轨迹的每层时间单列。另按时间线做区间并集，从未归类核中剔除与已覆盖核、通信重叠的区间。用各 rank 的未归类独占时间除以归类后的矩阵、注意力及辅助时间之和，取中位比例，在重建后保留相应耗时。A3 暂借同模型 A5 的相对比例，PC90 借长输入。总表提供完全不留这项开销的对照。''')
    matrix=[r for r in read('matrix_sources') if r['scenario']=='target']
    put(table(['模型与平台','矩阵来源','8 位参考效率','BF16 参考效率','有效带宽参考','最短调用 μs'],
          ([r['model']+' '+r['hw'],r['rates_from']]+[f"{float(r[x]):.2%}" for x in ['cube8','cube16','mbu']]+
           [fmt(r['launch_us'],2)] for r in matrix),(0,1)))
    put('效率是算子有效工作量或字节除以理论峰值和实测耗时得到的估计，分块、尾部和其他限制另计。这里没有逐层硬件计数器实测的全模型 MFU、MBU。单个 GMM 冷权重读量折算超过标称带宽时按峰值封顶，保留测量原值。')
    put(links(('矩阵样本','matrix_samples'),('效率与启动时间','matrix_sources'),('注意力参考形状','attention_sources'),
              ('辅助核样本','aux_sources'),('空隙来源','gap_sources'),('未归类时间','coverage')))
    put('''### 假设与验证边界

- 以 A3 每 die INT8 752、BF16 353.9 TFLOPS，HBM 1.6 TiB/s 计算。A5 采用工程内 486T 配置的 FP8 865、BF16 432 TFLOPS，HBM 4 TiB/s。W4A8 按 8 位矩阵执行。A3 主 KV 预填 BF16、解码 INT8。A5 主 KV 为 MXFP8，Qwen3.8 草稿 KV 为 BF16。A3 Qwen3.8 循环状态按模型配置 FP32，部署精度缺证，其他三组按 BF16。
- Qwen4 A3 以 33.89 GiB/DP 的估算池限制驻留。Qwen4 A5 D 按 1,152 块长、3,838 个可用块，16K / 128K 每路 29 / 128 块。外部 102 / 34 并发的 profiling 只用于算子证据，未拿来改变 111 / 27 的服务基线，也未引用 1,536 块长的 D 时延。历史压测确认 950DT，缺当轮核数凭据。Qwen3.8 A5 的 TP1、TP2、TP4 按归档图块长 1,664、1,792、896，换 TP 要重新配置。
- Qwen3.8 A3 矩阵效率基于同硬件 Qwen4 样本。A3 部分辅助核缺直接计时，按对应模型的 A5 单位代价和 A3 启动时间估计。Qwen3.8 A5 D 有自己的跟踪，纯 P 的注意力效率按 Qwen4 计时与本模型几何推算。稀疏并集密度借用了 Qwen3.8 单层重放。换布局、缓存竞争、路由偏载和片上存储可行性仍有不确定性。
- 共检查 20 个原始基准点。P 用总时长和平均 TTFT 拟合。Qwen4 D 保留逐请求序列，Qwen3.8 D 用汇总窗口。原档能复现只说明回放一致。另一轮 Qwen3.8 A5 的 160 并发实测中，原服务模型高估 stable 约 16.12% / 10.40%，不可直接当作 4.9 的修正系数或误差范围。''')
    evidence=read('coverage')
    lo,hi=min(float(v['fraction']) for v in evidence),max(float(v['fraction']) for v in evidence)
    put(f"""三份 A5 原包共核对 {len(evidence)} 组 rank。未归类内核的独占时间占完整周期 {lo:.2%}–{hi:.2%}。另对比辅助核同形状、同路径下未融合估计与实际原始耗时之和，作为同源检查。这次按显存覆盖范围逐整数批量计算设备耗时，检查中段与输出末端的图显存。D 用开始、中段、末端的 1∶4∶1 加权。Qwen4 按回放峰值约束，Qwen3.8 只约束估计均值，表中同时保留较保守的客户端数限制。所有 4.9 新方案均未上卡实测。""")
    put('''### 优先复测

1. Qwen4 A3 16K 保持 PP2、8,192 分块。对照两段周期、GMM1/2、QSA、HC 和路由，核实每项节省是否同时出现。发压可先参考平稳 RR。
2. Qwen4 A3 D16 先记录实际采信率，再对照双门槛点与 stable 单门槛点。Qwen3.8 A3 D128 的极限档时延余量极小，建议连同前一档复测。
3. Qwen3.8 A5 先同并发比较 TP2/DP2 和 TP1/DP4，确认实际集合通信算法、各 DP 峰值、等待、抢占、KV 用量及同窗 MTP 计数。保留逐请求起止和首包时间。''')
    put(links(('辅助核同源验证','aux_validation'),('历史异档对照','other_runs'),('全部设备时延边界','device_limits'))+
        f" · [复算说明]({(HERE/'README.md').as_uri()}) · [校验清单]({(out/'manifest.json').as_uri()})")
    return '\n\n'.join(lines)+'\n'


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('results',type=Path)
    parser.add_argument('note',type=Path)
    args=parser.parse_args()
    import os
    from urllib.parse import quote
    text=report(args.results.resolve())
    prefix=args.results.resolve().as_uri()+'/'
    rel=Path(os.path.relpath(args.results.resolve(),args.note.resolve().parent)).as_posix()
    # Across unrelated directories keep the report free of local paths.
    if '..' in Path(rel).parts:
        raise SystemExit('Write the note in the results directory or a parent of it')
    text=text.replace(prefix,quote(rel)+'/')
    text=text.replace(f"[复算说明]({(HERE/'README.md').as_uri()})","复算说明见仓库 Calibrated-Limits/GUIDE.md")
    text=text.replace('[[qwen4仿真校准记录4.8]]','4.8')
    assert 'file://' not in text
    with args.note.open('x',encoding='utf-8') as f:
        f.write(text)
