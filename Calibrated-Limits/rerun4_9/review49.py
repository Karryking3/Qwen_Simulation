"""Matched-layout bridges and a compact Chinese summary, for review."""
import math
from common49 import engine,dataset as ds,ROOT
import device49 as gpu


def compare(case):
    ref=engine.anchor(case)
    m,h,t=case
    if t[0]=='P':
        b=None
        old=engine.p_curve(ref)[1]
        new=gpu.prefill(ref)[1]
    else:
        b=math.ceil(ds.d_sources()[case]['active']/ref[5])
        xs,_,rows=engine.d_curve(ref)
        old=[]
        for name in ('base','engineering','rest_ms',*[g+'_ms' for g in ds.GROUPS]):
            by_b={n:0. for n in xs}
            for r in rows:
                by_b[r['b']]+=r[name]*r['weight']
            if not old:
                old.append(dict(stage=0))
            old[0][name]=ds.linear(xs,[by_b[n] for n in xs],b)
        new=[gpu.decode(ref)[b-1]]
    result=[]
    for i in range(ref[4]):
        def total(src,field):
            return sum(x.get(field,0.) for x in src if x['stage']==i)
        r=dict(**ds.fields(ref),layout=gpu.layout(ref),stage=i,b=b,
               calibrated=total(old,'base'),previous=total(old,'engineering'),target=total(new,'target'),
               other_before=total(old,'rest_ms'),other_rebuilt=total(new,'other_ms'),
               core_before=total(old,'base')-total(old,'rest_ms'),core_rebuilt=total(new,'core_ms'),
               net=total(new,'exposed_ms'),gap=total(new,'gap_ms'),hidden=total(new,'hidden_ms'),
               unpriced=total(new,'unpriced_ms'))
        for g in ds.GROUPS:
            r['before_'+g]=total(old,g+'_ms')
            r['after_'+g]=total(new,'part_'+g)
        for field in ('matrix','attention','aux'):
            r[field]=total(new,field+'_ms')
        for family in sorted(set(n for z in new for n in z if n.startswith('part_'))):
            if family[5:] not in ds.GROUPS:
                r[family]=total(new,family)
        assert math.isclose(r['target'],r['core_rebuilt']+r['other_rebuilt'])
        result.append(r)
    for r in result:
        r['bottleneck_before']=r['calibrated']==max(z['calibrated'] for z in result)
        r['bottleneck_now']=r['target']==max(z['target'] for z in result)
    return result


def layout_comparison(rows):
    for v in rows:
        m,h,t=(v[k] for k in ['model','hw','case'])
        is_d=t[0]=='D'
        row={'模型':ds.MODELS[m],'平台':{'A3':'A3 752T','A5':'A5 486T'}[h],
             '场景':ds.TAGS[t],'单侧卡数':ds.CARDS[m],
             'TPS口径':'stable 输出' if is_d else '全程等效输入' if t=='P3' else '全程输入',
             '平均时延硬门槛':('stable TPOT' if is_d else 'TTFT')+' < %g ms'%ds.GATES[t],
             '历史实测达标':'是' if v['observed_pass'] else '否'}
        cols=[('实测','observed'),('4.8估计','estimate48'),('4.9原布局','same_layout'),
            ('4.9同卡寻优','target'),('较实测%','vs_measured_pct'),('较4.8%','vs_48_pct'),
            ('保守情景','slow'),('积极情景','fast'),('当前布局','reference'),('4.9布局','layout'),
            ('4.9设备连续TPS','device'),('4.8理想设备参考','ideal48'),
            ('原档平均时延ms','observed_ms'),('4.9临界平均时延ms','target_ms'),
            ('图显存余量GiB','margin_gib'),('基准客户端数','old_clients'),
            ('P临界RR','rr'),('P完成QPS','done_qps'),('P平稳RR','smooth_rr'),
            ('P平稳有限轮TPS','smooth'),('P平稳TTFT_ms','smooth_ms'),('P服务连续TPS','steady'),
            ('P假设命中token数','hit'),('P重算token数','new'),('P重算TPS','new_tps'),
            ('D原采信率','actual_rate'),('D目标采信率','target_rate'),('D草稿数','k'),
            ('D原采信率下寻优','at_measured_rate'),('D按4.8原图档75%','current75'),
            ('D客户端并发','clients'),('D原档估计平均解码','old_active'),('D平均解码','active'),
            ('D峰值解码','peak'),('D整组驻留容量','cap'),('D每DP驻留容量','cap_dp'),
            ('D每DP参照调度与容量限制','default_dp'),('D沿用调度限制TPS','default'),
            ('D客户端数不超驻留上限TPS','all_resident'),('D首包随并发拉长重搜TPS','ttft_rises'),
            ('D全程实测TPS','old_full'),('D全程预测TPS','full'),('D全程预测TPOT_ms','full_tpot'),
            ('D双门槛并发','joint_clients'),('D双门槛stable TPS','joint'),('D双门槛全程TPS','joint_full'),
            ('D单位置草稿敏感性','compact'),('D最后通过并发','last_pass'),('D下一档TPOT_ms','next_ms'),
            ('D_50ms并发','at50_clients'),('D_50ms稳定窗TPS','at50'),('D_50ms布局','at50_layout'),
            ('关闭EP通信重叠','serial_net'),('不留未分类内核时间','no_tail'),('P原AG_RS敏感性','agrs')]
        for label,k in cols:
            x=v.get(k)
            if k=='agrs' and (m,h)!=('Q38','A5'):
                x=None
            row[label]=round(x,6 if k in ('actual_rate','target_ms','next_ms','rr','smooth_rr') else 2) if isinstance(x,float) else x
        yield row
