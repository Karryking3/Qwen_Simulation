from pathlib import Path
import csv,html,json,sys,collections,math,zipfile
d=Path(sys.argv[1])
def read(path):
 with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def fmt(x,prec=2):
 return '—' if x=='' else f'{float(x):,.{prec}f}'
def key(r):return r['model'],r['hw'],r['case']
def esc(x):return html.escape(str(x))
def pct(x):
 return '—' if not x else fmt(x,3)+'%'
def table(head,rows):
 return '<div class="box"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
data=read(d/'top16.csv')
traffic=read(d/'throughput.csv')
hist=[read(Path('service_replay/tables')/f'{x}_4_12.csv') for x in ['actual','fixed75']]
pages=[];overview=[];csvrows=[]
for i,t in enumerate(traffic):
 k=key(t);name=('Qwen4' if k[0]=='Q4' else 'Qwen3.8')+' · '+k[1]+' · '+t['context']
 rs=sorted([r for r in data if key(r)==k],key=lambda r:int(r['rank']))
 assert len(rs)==16
 h,h75=[next(r for r in arr if r['平台']==k[1] and r['场景']==t['context'] and r['模型'].startswith(name.split(' ')[0])) for arr in hist]
 for x,y in [(t['measured_tps'],h['实测TPS每卡']),(t['same_tps'],h['4.12工程目标']),(t['tps75'],h75['4.12工程目标'])]:assert abs(float(x)-float(y))<1
 cov=[sum(bool(r[f]) for r in rs) for f in ['actual_us','actual_mfu_pct','actual_mbu_pct']]
 overview.append([f'<a href="#g{i}">'+name+'</a>',fmt(t['measured_tps']),fmt(t['same_tps']),fmt(t['tps75']),fmt(h['对实测增幅百分数'])+'%',('达标' if h['实测达标']=='True' else '<b>未达标</b>'),' / '.join(map(str,cov))])
 rows=[];modelrows=[]
 for r in rs:
  label=' · '.join(filter(None,[r['module'],r['position']])) or '缺独立计时'
  pair=lambda m:pct(r['actual_'+m+'_pct'])+' → '+pct(r['target_'+m+'_pct'])
  values=[r['rank']+'  '+label,r['op_type'] or '未确认',fmt(r['actual_us'],3),fmt(r['target_us'],3),pair('mfu'),pair('mbu')]
  csvrows.append([name]+values+[r['ranking_basis'],r['target_basis'],r['source']])
  aux=' | '.join(str(r.get(x) or '—') for x in ('shape','dtype','calls','actual_sum_us','target_sum_us','target_basis','source'))
  rows.append(['<details><summary>'+esc(values[0])+'</summary><small>'+esc(aux)+'</small></details>']+[esc(x) for x in values[1:]])
  modelrows.append([esc(r['archive_model_rank']),esc(r['archive_model_position']),fmt(r['archive_model_weighted_ms'],4),pct(r['archive_model_dominant_mfu_pct']),pct(r['archive_model_dominant_mbu_pct'])])
 head=['模块 / 位置','Profiling Op Type','实测 μs/次','目标 μs/次','MFU · 实测 → 目标','MBU · 实测 → 目标']
 pages.append(f'<section id="g{i}"><a href="#top">↑ 返回总表</a><h2>{name}</h2><p>每侧 {h["单侧物理卡"]} 张物理卡 · {h["时延口径"]} 实测 {h["实测时延ms"]} ms · 同率目标 {fmt(h["平均时延ms"],4)} ms · 时延门槛 {h["时延上限ms"]} ms</p><p>实测采信率 {pct(str(float(h["实测采信率"])*100) if h["实测采信率"] else "")} · 布局 {esc(h["原布局"])} → {esc(h["新布局"])}　并发 {h["原并发"]} → {h["新并发"]}</p><p>'+esc(next((r['ranking_basis'] for r in rs if r['ranking_basis']),'该场景缺独立算子计时，见下方归档模型对照'))+'</p>'+table(head,rows)+'<details><summary>展开独立的归档模型 Top 16 · 不与上述名次配对</summary><p>按模型加权耗时排序，利用率对应代表形状，不是实测值。</p>'+table(['排名','模型位置','加权 ms','模型 MFU','模型 MBU'],modelrows)+'</details></section>')
with open('Top16-20.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['场景']+head+['排名依据','目标依据','来源']);w.writerows(csvrows)
page="""<!DOCTYPE html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Qwen · 20 组仿真与算子核对</title><style>body{max-width:1250px;margin:auto;padding:3vw;background:#f2f6f8;font:15px/1.65 system-ui;color:#173148;font-variant-numeric:tabular-nums}section,header{background:white;padding:24px;margin:20px auto;border-radius:14px}h1,h2{line-height:1.25}p,small{color:#496075}.box{overflow:auto}table{border-collapse:collapse;width:100%;white-space:nowrap}th,td{padding:8px 10px;text-align:right;border-bottom:1px solid #dde7eb}th{background:#15465c;color:white}tr:nth-child(even){background:#f5f9fa}td:first-child,th:first-child,td:nth-child(2){text-align:left}summary,a{color:#00695e;cursor:pointer}b{color:#b7480c}small{display:block;white-space:normal;overflow-wrap:anywhere;max-width:320px}summary{white-space:normal;max-width:290px}section>a{float:right}details{margin:7px 0}@media print{section{break-before:page}.box{overflow:visible}body{font-size:9px}td,th{padding:4px}}</style><header id="top"><strong>QWEN　/　A3 + A5　/　20 CASES</strong><h1>服务吞吐与算子效率</h1><p>服务吞吐与逐算子优化为两套独立口径。服务吞吐来自 4.12 计算图重放，每物理卡 token/s。P 为输入，PC90 按完整逻辑输入，D 为 stable 输出。75% 仅改变 D 的采信率。新算子目标未统一回灌服务模型。</p><p>点击场景查看明细。末列依次为具备计时、MFU、MBU 的行数。利用率按实测或目标耗时与工作量估计，MBU 采用模型字节，不代表硬件计数器。— 表示无可比数据，不按零计。点击算子位置查看形状、精度、次数、累计实测和目标 μs、依据与来源。无算子计时的场景请展开模型对照。若数据缺失，不将缺失值作0%处理。</p>"""
Path('Qwen20.html').write_text(page+table(['场景','实测','同率目标','75% 目标','同率增幅','实测 SLO','计时 / MFU / MBU'],overview)+'</header>'+''.join(pages)+'</html>')
print(len(csvrows),[sum(bool(r[x]) for r in data) for x in ['actual_us','op_type','actual_mfu_pct','target_mfu_pct','actual_mbu_pct','target_mbu_pct']])

