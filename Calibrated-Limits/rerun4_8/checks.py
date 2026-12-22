"""Checks outside the 20 directly fitted points and readable summary columns."""
from dataset import ROOT,read,d_sources,TAGS,MODELS,memory
from engine import anchor
from service48 import d_service


def external_checks():
    rows=[]
    for r in read(ROOT/'rerun4_5/source/a3_neighbors.csv'):
        if r['stage']=='base':
            continue
        t='D1' if r['case']=='D16' else 'D2'
        case='Q4','A3',t
        c=int(r['clients'])
        v=d_sources()[case]
        obs=float(r['avg_tpot_ms'])
        k=anchor(case)
        ok=c<=memory(k)['default_dp']*k[5]
        pred=d_service(k,'base',v['rate'],True,c)[0]['tpot'] if ok else None
        scope='outside pool' if not pred else 'repeat' if c==v['clients'] else 'other clients'
        rows.append(dict(model='Q4',hw='A3',case=t,scope=scope,clients=c,rate=v['rate'],unit='TPOT_ms',
                         obs=obs,pred=pred,match=(obs<20)==(pred<20) if pred else None))
    for r in read(ROOT/'rerun4_7/source/a5_comparison.csv'):
        case='Q38','A5','D1' if r['case']=='D16' else 'D2'
        c=int(r['clients'])
        v=d_sources()[case]
        pred=d_service(anchor(case),'base',v['rate'],False,c)[0]
        obs=float(r['stable_group'])/4
        rows.append(dict(model='Q38',hw='A5',case=case[2],scope='different run, acceptance unknown',
                         clients=c,rate=v['rate'],unit='stable TPS',obs=obs,pred=pred['stable'],
                         obs_tpot=float(r['tpot_ms']),pred_tpot=pred['tpot']))
    for r in read(ROOT/'rerun4_5/results/heldout_a5.csv'):
        if r['scenario']=='main':
            rows.append(dict(model='Q4',hw='A5',case='D1',scope='4.5 historic train C102',
                             clients=int(r['clients']),rate=float(r['acceptance']),unit='stable TPS',
                             obs=float(r['stable_observed']),pred=float(r['stable_pred'])))
    for r in rows:
        r['error_pct']=100*(r['pred']/r['obs']-1) if r['pred'] else None
    return rows


def readable(rows):
    fields=[
        ('单侧物理卡数','cards'),('实测TPS','observed'),('实测平均时延ms','observed_ms'),
        ('基准布局','current'),('原布局工程TPS','same_engineering'),('同卡数工程TPS','eng'),
        ('对实测提升%','gain_pct'),('工程布局','eng_layout'),('工程平均时延ms','eng_ms'),
        ('纯P有限轮发起RR边界','eng_rr'),('纯P不积压的整组RR','smooth_rr'),
        ('纯P不积压的每卡TPS','smooth'),('纯P不积压的TTFT_ms','smooth_ms'),
        ('工程整组客户端并发','eng_clients'),('估算平均解码数','eng_active'),('回放解码峰值','eng_peak'),
        ('工程整组驻留上限','eng_group_cap'),('纯D首包随并发增长时TPS','eng_ttft_stress'),
        ('工程全程输出TPS','eng_full'),('工程全程TPOT_ms','eng_full_tpot'),
        ('双门槛并发','joint_clients'),('双门槛stable输出TPS','joint_stable'),('双门槛全程输出TPS','joint_total'),
        ('原档全程输出TPS','original_full'),('原档客户端数','original_clients'),
        ('原档估计解码数','original_active'),('原档MTP采信率','actual_rate'),
        ('维持采信率只调并发','current_actual_rate'),('75%只调并发','current_75'),
        ('原布局免补齐','same_base'),('原布局再优化算子','same_operator'),
        ('原布局再增加通信重叠','same_overlap'),('实测采信率下工程TPS','eng_actual_rate'),
        ('优化节约一半并重搜','half'),('不迁移Qwen4效率','best_local'),
        ('同卡50ms工程TPS','eng50'),('50ms整组并发','eng50_clients'),
        ('50ms布局','eng50_layout'),('工程等效重算输入TPS','eng_new'),('重算token数','new_tokens'),
        ('纯P长期工程TPS','eng_continuous'),('工程布局图连续TPS','eng_device'),
        ('设备理想上限TPS','roof_device'),('理想布局','roof_layout'),('理想主瓶颈','roof_bottleneck'),
        ('理想重算输入TPS','roof_new'),('理想D每DP批量','roof_batch'),
        ('理想按压测口径外推TPS','roof_service'),('理想D按压测口径外推布局','roof_service_layout'),
        ('理想D按压测口径外推并发','roof_service_clients')]
    for r in rows:
        h,t=r['hw'],r['case']
        row={'模型':MODELS[r['model']],'平台':'A3 752T' if h=='A3' else 'A5 486T','场景':TAGS[t],
             '工程口径':'stable 输出' if t[0]=='D' else '等效全输入' if t=='P3' else '全程输入',
             '时延门槛':('TPOT' if t[0]=='D' else 'TTFT')+' < %g ms'%r['gate'],
             '实测满足门槛':'是' if r['original_pass'] else '否'}
        for label,key in fields:
            value=r.get(key)
            row[label]=round(value,6 if key in ('actual_rate','eng_rr','eng_ms','smooth_rr') else 2) if isinstance(value,float) else value
        yield row
