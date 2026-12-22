"""Produce the Chinese review tables and an exclusively created Obsidian note."""
from pathlib import Path
from statistics import median
import argparse
import hashlib
import json
from bridge import HERE, RES, SUMMARY, CASES, ds, key, check_io, targets, close

R=HERE/'results'
manifest=json.loads((R/'manifest.json').read_text())
assert check_io()==manifest['upstream']
for f,h in manifest['files'].items():
    assert hashlib.sha256((R/f).read_bytes()).hexdigest()==h
targets()
items=ds.read(R/'bridge.csv')
assert [key(r) for r in items]==CASES
PICKS={(key(r),r['mode'],r['test']):r for r in ds.read(R/'stress.csv')}
TITLE={('Q4','A3'):'Qwen4 A3',('Q4','A5'):'Qwen4 A5',('Q38','A3'):'Qwen3.8 A3',('Q38','A5'):'Qwen3.8 A5'}
CASET={'P1':'P 16K','P2':'P 128K','P3':'P 128K PC90','D1':'D 16K','D2':'D 128K'}
LABELS={'GMM':'专家 GMM','HC':'HC','QSA':'QSA','GDN':'GDN','Indexer':'Indexer','Projection':'投影',
        'Draft':'草稿','Route':'路由','Cache':'缓存处理','NormAct':'归一化等','Shared':'共享专家',
        'Head':'输出与采样','PLE':'PLE'}
SCENARIOS={'no_extra_kv_reuse':'取消额外KV复用','aux_unfused':'辅助核不融合',
           'no_ep_overlap':'关闭主干EP重叠','joint':'同时取消三项','HC_samples':'沿用D主干HC样本',
           'GDN_own':'本模型GDN参考','AG_RS':'沿用AG_RS',
           'raw_P_HC':'原布局P恢复HC','raw_P_GMM':'原布局P恢复GMM','raw_P_both':'原布局P恢复HC和GMM'}
SCENARIOS.update({'slow_'+k:v+'转慢档' for k,v in LABELS.items()})
COLUMNS={'rebase':'基线差','GMM1':'GMM1','GMM2':'GMM2','QSA':'QSA','GDN':'GDN','Indexer':'Indexer',
         'rest':'其余路径合计','concurrency':'调并发','layout_gain':'换布局再调负载','mtp':'改75%再寻优'}
SOURCES={'fit':'Qwen4 拟合','exclusive':'实测独占占比','native':'计算图估算'}
DETAILS={
('Q4','A3'):[
'GMM1/2 合计 +13.7 点，QSA +6.2 点。若 HC 和 GMM 沿用原计时，只剩 +13.5%。',
'GMM1/2 和 QSA 合计 +16.6 点。长上下文还依赖跨组 KV 复用。',
'GMM1/2 合计 +8.9 点。草稿预填和尾块占比提高，草稿转慢档损失 5.1%。',
'同布局并发 54 → 79 带来 +37.4 点。HC 按样本计时后只选到 61 并发。',
'38 → 42 并发贡献 +7.4 点。QSA +1.8 点，保留 HC 样本后总增幅仅 +2.5%。'],
('Q4','A5'):[
'QSA、GDN 合计 +8.8 点。其余路径贡献更大，单独恢复 HC 后从 41,996 降到 36,887。',
'QSA、GDN 合计 +6.9 点。恢复 HC 和 GMM 后仍有 +13.4%。',
'QSA +5.2 点，GDN +2.4 点。HC 与额外 KV 复用决定能否接近目标。',
'QSA +4.5 点，并发 111 → 132 贡献 +8.0 点。沿用主干 HC 后约 8,340。',
'QSA +3.6 点，并发 27 → 29 贡献 +7.0 点。长上下文下仍受 HC 和容量限制。'],
('Q38','A3'):[
'GDN +5.9 点，最大一项为其余路径 +41.8 点。HC 与专家矩阵效率都借用 Qwen4。',
'QSA 和 Indexer 抵消了 GDN 的改善。净提升依赖其余路径，优先核对 HC 与草稿。',
'TP2/PP4 → TP1/DP8 后多出 +27.3 点。原布局为 81,615，QSA 与 Indexer 仍有开销。',
'同布局并发 165 → 247 贡献 +29.0 点。GMM 有收益，GDN 和 QSA 抵消了一部分。',
'调并发 +12.9 点，换布局 +3.2 点。采信率从 88.86% 降到 75% 再减 21.6 点。'],
('Q38','A5'):[
'TP2/DP2 → TP1/DP4 贡献 +22.2 点。保留 AG/RS 后，预计提升降至 +13.6%。',
'换布局贡献 +19.4 点，QSA +3.1 点。保留 AG/RS 后约 12,674。',
'换布局贡献 +16.3 点。原布局仅 +2.7%，需先确认本地路由可用。',
'同布局调并发 +15.7 点，换布局再增 +21.7 点。其余路径 +42.0 点，需核对重叠归属。',
'调并发和换布局合计 +21.3 点。五类账面合计为负，HC 样本与 stable 窗口均影响结果。']}
def label(r):
    c=key(r)
    return TITLE[c[:2]]+' '+CASET[c[2]]+('†' if r['passed']=='False' else '')


def pct(n):
    return f'{float(n):+.1f}%'


def point(n):
    return f'{float(n):+.1f}' if abs(float(n))>=.05 else '0.0'


def tps(n):
    return f'{float(n):,.0f}'


def selected(r,mode='actual'):
    c=key(r)
    return {t:p for (ca,m,t),p in PICKS.items() if ca==c and m in (mode,'both')}


def table(head,rows,left=()):
    def line(cells):
        return '| '+' | '.join(cells)+' |'
    assert all(len(c)==len(head) for c in rows)
    return '\n'.join([line(head),line([':---' if i==0 or i in left else '---:' for i in range(len(head))])]+
                    [line(cells) for cells in rows])


def exports(out):
    output=[]
    stress=[]
    for r in items:
        c=key(r)
        common={'模型':ds.MODELS[c[0]],'平台':c[1]+(' 752T' if c[1]=='A3' else ' 486T'),
                '场景':ds.TAGS[c[2]],'历史时延达标':'是' if r['passed']=='True' else '否',
                '物理卡数':r['cards'],'实测TPS每卡':r['observed'],'同采信率TPS每卡':r['actual'],
                '固定75%TPS每卡':r['fixed75'],'实测MTP采信率':r['actual_rate']}
        outrow=dict(common)
        for suffix,units in [('_pp','贡献百分点'),('','贡献TPS每卡')]:
            for field,cn in COLUMNS.items():
                outrow[cn+units]=r[field+suffix]
        outrow.update({'同率增幅(%)':r['actual_pp'],'固定75%增幅(%)':r['fixed_pp'],
                      '基线算子依据':SOURCES[r['source']],'原布局':r['reference'],'同率布局':r['actual_layout'],
                      '75%布局':r['fixed_layout'],'实测客户端数':r['observed_clients'],
                      '算子比较客户端数':r['common_clients'],'原布局同率寻优客户端数':r['ref_clients'],
                      '同率最优客户端数':r['actual_clients'],'75%最优客户端数':r['fixed_clients'],
                      '原布局同率寻优TPS每卡':r['ref_opt']})
        output.append(outrow)
        for mode in ('actual','fixed75'):
            x=selected(r,mode)
            ref=x['target']
            close(ref['tps'], r['actual' if mode=='actual' else 'fixed75'])
            sr=dict(common)
            sr.update({'口径':'保持实测采信率' if mode=='actual' else '固定75%',
                       '目标TPS每卡':ref['tps'],'目标布局':ref['layout'],
                       '发压参数':'客户端数' if c[2][0]=='D' else 'RR','发压值':ref['pressure'],
                       '目标平均时延ms':ref['ms'],'目标平均解码请求数':ref['active']})
            for tag,cn in SCENARIOS.items():
                for f,units in [('tps','TPS每卡'),('loss_pct','相对损失(%)')]:
                    sr[cn+units]=x[tag][f] if tag in x else ''
            sr['原布局P对照基准TPS每卡']=r['ref_opt'] if 'raw_P_HC' in x else ''
            stress.append(sr)
    out.mkdir()
    ds.write(out,'decomposition_4_11',output)
    ds.write(out,'sensitivity_4_11',stress)


def report(out):
    def url(stem):
        return (R/(stem+'.csv')).as_uri()
    def evidence(stem):
        return (RES/(stem+'.csv')).as_uri()
    overview,delta,core,risk,raw=[],[],[],[],[]
    for r in items:
        c=key(r)
        main=[label(r),tps(r['observed']),tps(r['actual']),pct(r['actual_pp']),tps(r['fixed75']),pct(r['fixed_pp'])]
        overview.append(main+[DETAILS[c[:2]][list(CASET).index(c[2])]])
        delta.append([label(r)]+[point(r[x+'_pp']) for x in
                    ['rebase','core','rest','concurrency','layout_gain','actual','mtp','fixed']])
        core.append([label(r),SOURCES[r['source']]]+[point(r[x+'_pp']) for x in
                    ['GMM1','GMM2','QSA','GDN','Indexer','core']])
        x=selected(r)
        slow=sorted((i for i in x if i.startswith('slow_')),key=lambda i:-float(x[i]['loss_pct']))
        top='、'.join(f"{LABELS[i[5:]]} {float(x[i]['loss_pct']):.1f}%" for i in slow[:2])
        tests=['no_extra_kv_reuse','aux_unfused','no_ep_overlap']
        risk.append([label(r),top]+[f"{abs(float(x[i]['loss_pct'])):.1f}%" for i in tests]+
                   [tps(x['joint']['tps']),pct(x['joint']['vs_obs_pct'])])
        if 'raw_P_HC' in x:
            raw.append([label(r),tps(r['ref_opt'])]+[tps(x[i]['tps']) for i in
                        ('raw_P_HC','raw_P_GMM','raw_P_both')]+[pct(x['raw_P_both']['vs_obs_pct'])])
        if 'HC_samples' in x:
            raw.append([label(r),tps(r['actual']),tps(x['HC_samples']['tps']),'—','—',
                        pct(x['HC_samples']['vs_obs_pct'])])
    medians=[]
    for role in ['P','D']:
        medians.append([median(float(selected(r)[t]['vs_obs_pct']) for r in items
                    if r['case'].startswith(role) and r['passed']=='True') for t in ['target','joint']])
    return f"""---
title: "Qwen4 与 Qwen3.8 算子效率审查与工程提升拆解 4.11"
version: "4.11"
tags: [Qwen4, Qwen3.8-Flash-Next, 仿真校准, 算子效率, Ascend-A3, Ascend-A5, MTP]
---

# 4.11　工程极限依赖哪些优化

> [!summary] 评审结论
> **4.10 可以用于安排优化优先级。将它直接用于容量承诺，风险偏高。** 普通大投影有相近形状的计时支持。HC 低秩投影、专家 GMM、跨组 KV 复用，以及 Qwen3.8 A5 的通信路径都需要新的实现或更强的证据。
>
> 保持实测采信率，同时取消额外 KV 复用、辅助算子融合和主干 EP 通信重叠，保留其余优化并重新寻优。达标场景的预计提升中位数从 **{pct(medians[0][0])} 降至 {pct(medians[0][1])}（纯 P）**、从 **{pct(medians[1][0])} 降至 {pct(medians[1][1])}（纯 D）**。这是压力测试情景，HC、GMM 仍按目标效率运行，不能当作保底值。

[20 组贡献明细，含 TPS 和百分点]({(out/'decomposition_4_11.csv').as_uri()}) · [两种采信率下的算子敏感性]({(out/'sensitivity_4_11.csv').as_uri()}) · [[qwen4仿真校准记录4.10|4.10 实测对照]] · [[qwen4仿真校准记录4.9|4.9 计时模型]]

## 一、逐场景判断

**同率**沿用各组实测 MTP 采信率，适合判断工程改造空间。**75%**统一纯 D 采信率后重搜，适合比较平台。纯 P 只输出 1 个 token，两个口径相同。表内“点”均指相对历史实测的百分点。

A3 为 752T，A5 为 486T。Qwen4-35B-A3B 每侧 1 卡，Qwen3.8-Flash-Next 每侧 4 卡。单位均为 **token/s/物理卡**。P 看全程输入，PC90 为约 90% 前缀命中的等效输入。D 看单前缀 AISBench stable 有效输出。

**†** Qwen3.8 A5 D 16K 历史平均 TPOT 为 20.0 ms，未通过严格小于 20 ms 的门槛。保留这行作历史对照，全部中位数均排除它。其余 12 组 P 和 7 组 D 分别等权统计。

{table(['场景','实测','同率','同率增幅','75%','75% 增幅','主要来源及成立条件'],overview,(6,))}

## 二、把提升拆到可以相加

先在原布局下替换耗时，再调纯 D 并发，再允许更换并行布局并重新调负载，最后才把采信率改到 75%。每列均以同一个历史实测 TPS 为分母。**基线差 + 五类 + 其余 + 并发 + 布局 = 同率增幅。同率增幅再加采信率项 = 75% 增幅。** 表内保留一位小数，精确值见 CSV。

- **基线差**是从历史实测进入统一回放方法的差值，包含原图网格、工作量归一和 P 发压边界的差异。单列出来，避免算给算子。
- **五类**是原图可分别对照的 GMM1、GMM2、QSA、GDN 和 Indexer。**其余**含 HC、投影、路由、草稿、采样、通信、框架间隔及未分类时间，也含旧图计时归属变化。旧记录没有这些项目逐一对应的独占基线，不能把整列认领给某个核。
- **并发**只统计 D 原布局重新寻优的净变化。P 对每一组耗时都重新求允许的 RR，因此 P 的收益已经包含发压跟随设备提速的影响。**布局**包括换 TP、PP、DP、EP 或分块后重新选负载的增量。**采信率**也含重选并发，三者依赖操作顺序。
- 并发提升依赖单步时间下降。把“单独取消某项后损失的 TPS”再加进本表会重复计算。

{table(['场景','基线差','五类','其余','并发','布局','同率合计','采信率','75% 合计'],delta)}

### 五类算子分别贡献多少

每组枚举五类算子加其余路径的全部 64 种新旧时间组合，对 720 种替换顺序取平均边际贡献（Shapley 分解）。单位仍为百分点。P 每次重算所有分块及最忙 PP 段，D 在相同客户端数下重放。负数表示换入新时间后，该项在模型中抵消了部分提升。

{table(['场景','原时间依据','GMM1','GMM2','QSA','GDN','Indexer','五类合计'],core,(1,))}

> [!warning] 怎样理解负贡献
> 旧图按拟合时间、实测独占占比或计算图估算拆分，参考来源逐行标出。4.9 先估算整核耗时，再在通信项扣掉重叠。例如 Qwen3.8 A5 P 16K 的 GMM2，档案每周期各 rank 平均独占约 0.040 ms，原始核时长中位数的跨 rank 均值约 12.541 ms。**负贡献不能证明核退化。** 这类场景要合看五类与其余路径，并结合下文同形状检查。

### 两个例子

**Qwen4 A3 P 16K** 的 26,424 → 37,300，按未取整值相减约增加 10,876 TPS/卡。GMM1 和 GMM2 约贡献 2,007 和 1,610，QSA 1,638，GDN 871，Indexer 256，其余路径 4,933，基线差 −439。原布局仍为 PP2，分块 8,192。这里最值得验证的是 HC 和 GMM 能否同时达到目标计时。

**Qwen4 A3 D 16K** 在 56.43% 采信率下，历史实测 2,824，统一回放基线 2,911。换入工程计时、仍用 54 并发时约 3,243，重搜到 79 并发为 4,300。提高到 75% 后，118 并发才得到 6,277。后两步分别多出约 1,057 和 1,977 TPS/卡，不能把这部分全归给 GMM。

## 三、效率假设逐项审查

### 矩阵和 HC

下表按同模型、同平台、同输入形状回算，单位为单次调用 μs。A5 GMM1 把原独立的 routed SwiGLU 时长计入对照，目标按融合执行。HC 指 TextGatedResidual 的低秩矩阵路径，HCCombine 另计。

| 样本 | 归档计时 | 目标计时 | 判断 |
|---|---:|---:|---|
| Qwen4 A3 P 16K，7,680 行 QKV | 591.24 | 592.18 | 原形状附近有支持 |
| Qwen4 A3 P 16K，7,680 行 GDN 输入投影 | 783.64 | 783.83 | 输入投影能对上，GDN 状态核另审 |
| Qwen4 A3 P 16K，GMM1 / GMM2 | 1,422.95 / 1,066.10 | 652.64 / 416.41 | 需要 2.18× / 2.56×，偏乐观 |
| Qwen4 A5 P 16K，8,192 行 GMM1 / GMM2 | 613.36 / 316.31 | 391.17 / 195.51 | 目标低于当前单核 MAC 忙时 452.17 / 287.09，需改计算核 |
| Qwen3.8 A5 P 16K，TP2，8,192 行 GMM1 / GMM2 | 529.81 / 260.27 | 378.44 / 189.17 | 需要 1.40× / 1.38×，换 TP 后须另验 |
| Qwen4 A3 D 16K，128 行 HC | 77.92 | 14.07 | 需要 5.54×，缺少对应实现的计时 |
| Qwen4 A5 D 16K，306 行 HC | 61.75 | 10.41 | 需要 5.93×，偏乐观 |
| Qwen3.8 A5 D 16K，TP2 本地 120 行 HC | 33.22 | 6.62 | 需要 5.02×，偏乐观 |

矩阵模型对同一硬件、位宽取同类效率和本算子效率中的较高值。8 位计算目标参考值约为 Qwen4 A3 的 65.1%、Qwen4 A5 的 83.7%、Qwen3.8 A5 的 84.0%。这些值适合检视大投影，直接用于小矩阵或路由不均匀的专家核偏积极。GMM 已计行对齐和核波次，但假设向量尾部大多能隐藏。Qwen4 A5 D 的 GMM1 还用了约 99.3% 的有效带宽目标。单个样本的估算字节量除以用时甚至超过标称峰值，缓存、字节口径与实际 HBM 流量需分开理解。

### 注意力、状态和辅助算子

- **QSA 和 Indexer**　保留稀疏访存、向量筛选和形状约束合理。八行并集来自 Qwen3.8 第 11 层重放，16K 和 128K 的中位数为 1,195.5 和 1,906.5 个块。扩展到 P 的 16 行、D 的 2 行复用，以及跨模型使用，都缺乏同等证据。Indexer 长块计时也不能代表冷首块。下表专门取消额外复用。
- **GDN**　P 假设 H/O 同块融合，能否省掉中间状态回写取决于片上容量。Qwen3.8 A5 P 128K 自身 TP2 快照的向量忙时占比约 75.6%，原模型引用 Qwen4 的约 44.5%。只替换 GDN 参考后，16K、128K、PC90 分别为 **17,911、14,312、105,076**，均低于 4.10。A3 的 Qwen3.8 循环状态按 FP32 估算，历史精度缺少直接证据。
- **路由、草稿和辅助核**　A5 未融合且沿用原路径时，已覆盖辅助核时长和按场景取各 rank 平均误差在 −8.0% 至 −1.0% 之间，属于同源检查。A3 直接定价只覆盖 Qwen4 的 HC 合并与 Union，其余大量借用 A5。Qwen3.8 A3 矩阵效率也借用 Qwen4。A3 草稿每轮按 4、1、1 行推算，A5 的 3、1 行有样本支持。P 仍有一层草稿预填。
- **通信与布局**　Qwen3.8 A5 P 从 TP2/DP2 换至 TP1/DP4，同时假设从聚合后路由改为本地路由。保留 AG/RS 的计时和额外路由开销后，16K、128K、PC90 重搜结果为 **15,426、12,674、96,215**，分别比 4.10 低 **16.6%、13.7%、10.1%**。此项和单独关闭通信重叠有交集。
- **D 稳态窗口**　Qwen4 有逐请求回放。Qwen3.8 依赖汇总窗口，约束的是平均解码驻留数，峰值未知。另一轮 Qwen3.8 A5 160 并发，原服务模型分别高估 16K、128K 的 stable TPS 约 16.1%、10.4%，当轮采信率未知。不能将这两个数当作统一修正系数。

### 两处需要核对的计数

1. **QSA 尾块。** 在总长度 16,896 的 A3 验证步，4 行按可见键数计算为 8,198，按当前分块公式计为 8,192。A5 的 3 行对应 6,149 和 6,144。差异来自最后不足 4 个位置的余数。若尾块另由独立路径处理，需要查明归属。若同核补齐，需要重新计入。暂不据此调整总 TPS。
2. **PP 传输宽度。** [本地实现]({(HERE.parents[2]/'code/vllm/vllm/models/qwen4_exp/amd/model.py').as_uri()}) 的中间张量宽度为隐藏维度乘以 4，图中 PP 字节估计只取一份宽度。按未压缩的四通道 BF16 敏感性复算，固定布局，Qwen3.8 A3 P 16K 从 15,016 降至 14,915，约降 0.67%。历史部署是否分片、压缩尚未核实。

[同形状矩阵计时]({url('shape_check')}) · [矩阵效率来源]({evidence('matrix_sources')}) · [注意力参考]({evidence('attention_sources')}) · [辅助核对照]({evidence('aux_validation')}) · [其他轮次]({evidence('other_runs')})

## 四、如果优化没有落地，目标会掉多少

### 沿用已有 HC 和 GMM 计时

P 固定原布局、8,192 分块，分别恢复主干 HC、GMM1/2 或两者的样本计时，再求 RR。A3 按 7,680 行、A5 按 8,192 行样本随行数缩放，PC90 沿用 128K 样本。Qwen3.8 A5 的 P 对照基准因此是原 TP2 的仿真值。D 按实测采信率，仅将主干 HC 改回按本地行数插值的样本计时，所有候选重新选布局和并发。超出样本区间取端点，快于原目标的样本不再加速。两种测试都保留未分类耗时与已计核时长的比例。

**末列**为 P 同时恢复两项、D 只恢复 HC 后相对实测的变化。Qwen3.8 A3 没有本模型的直接 HC 矩阵样本，五组均不填替代值，见下一张表的敏感性分析。

{table(['场景','仿真对照','只恢复 HC','只恢复 GMM','两项都恢复','恢复后较实测'],raw)}

### 全部 20 组的单项与组合敏感性

每次改动后都重新搜索可行布局和负载。**前四项数字表示相对同率目标损失多少**，不能直接相加。慢档列是在 13 类中逐类切到 4.9 较慢计时后，损失最大的两类。各类的慢档幅度不同，排名反映所选假设的风险。主干 QSA 的慢档只动主干，取消额外 KV 复用则同时覆盖草稿。

三项组合同时取消额外 KV 复用、辅助核融合和主干 EP 通信重叠。分别重算后，末两列给出组合情景的 TPS 及相对历史实测的变化。它没有恢复主干 HC 与 GMM 的归档计时。

{table(['场景','转慢档损失前两项','少复用','辅助不融','EP 不重叠','三项组合 TPS','较实测'],risk,(1,))}

## 五、如何使用这份评估

1. **优先审 HC 和 GMM。** 先要求目标实现能解释上面的单次 μs，再把对应收益用于容量规划。尤其留意 Qwen4 A3 D 16K 的 HC，以及 Qwen4 两个平台 P 16K 的 HC、GMM 同时达标条件。
2. **Qwen3.8 A5 先确认路由与布局。** P 保留 AG/RS 时参考本页的替代情景。D 先看实测采信率下的吞吐，另查峰值驻留、排队与 stable 窗口。Qwen3.8 A3 重点保留跨模型迁移风险。
3. **计算方案仍可调整。** 以上沿用 [[qwen4仿真校准记录4.10]] 的两个目标，不重写历史基线。全程使用本地脱敏数据，未启动服务、上卡或新增 profiling。所有增幅都是条件估计。

### 复算边界

P 固定原请求数与客户端数，平均 TTFT 严格小于 2 / 15 / 7 秒。D 生成 1,024 token，A3 MTP3、A5 MTP2，平均 stable TPOT 严格小于 20 ms。Qwen4 A5 D 保留 1,152 块长，无 1.3 折算。A3 预填主 KV 用 BF16、解码用 INT8，A5 主 KV 用 MXFP8。没有将有效字节估算当作硬件计数器读数。

纯 D 的 64 种中间组合用于诊断，可越过时延线，最终目标均要求达标。Qwen3.8 A5 D 128K 的部分混合计时在原 160 并发会越过平均驻留上限 84，因此统一降至 154 并发比较算子，把 160 → 154 和优化后 154 → 182 的净差计入并发，再换布局到 191。其他 D 组在原客户端数下拆算。D 原布局按 4.8 的标定网格插值，4.9 的开始、中段、末段开销按 1∶4∶1 汇总。分解值只在这套基线、分组与顺序下成立。

[复算说明]({(HERE/'README.md').as_uri()}) · [逐项贡献原值]({url('bridge')}) · [1,280 个组合]({url('coalitions')}) · [原布局时延]({url('matched_costs')}) · [压力测试最优点]({url('stress')}) · [各布局明细]({url('stress_layouts')})
"""


def portable_report(out, note):
    """Link only to the exported tables. Avoid publishing absolute paths."""
    import re
    from urllib.parse import quote
    out=out.resolve()
    rel=out.relative_to(note.resolve().parent)
    def link(m):
        title,path=m.groups()
        if path.startswith(out.as_uri()+'/'):
            return f'[{title}]({quote((rel/path.rsplit("/",1)[-1]).as_posix())})'
        if title=='本地实现':
            return '核对过的模型实现'
        return title
    text=report(out)
    text=re.sub(r'\[([^\]\n]+)\]\((file://[^)]+)\)',link,text)
    text=re.sub(r'\[\[([^\]]+)\]\]',lambda m:m[1].split('|')[-1],text)
    text=text.replace('> [!summary] 评审结论','> **评审结论**')
    text=text.replace('> [!warning] 怎样理解负贡献','> **怎样理解负贡献**')
    assert 'file://' not in text
    return text


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    cli.add_argument('note',type=Path)
    a=cli.parse_args()
    if a.output.exists() or a.note.exists():
        cli.error('select new output and note paths')
    if a.note.resolve().parent not in a.output.resolve().parents:
        cli.error('place the table directory below the report directory')
    exports(a.output)
    with a.note.open('x',encoding='utf-8') as file:
        file.write(portable_report(a.output,a.note))
