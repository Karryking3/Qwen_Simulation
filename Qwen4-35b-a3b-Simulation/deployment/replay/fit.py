"""950 BF16 empirical overlays. Only relative request times are used."""
import prefill as p
from common import *
obs=json.load(open(ROOT/'observed.json'))
def replay(arrivals,service):
 end=0;lat=[]
 for t in arrivals:
  end=max(end,t)+service;lat.append(end-t)
 return statistics.mean(lat),len(lat)/(end-arrivals[0])
check=[];summary=[];cal=[]
original=p.make_cost
for s,L,H,slo in [('P1',16384,0,2),('P2',131072,0,15),('P3',131072,117760,7)]:
 data=[x for x in obs if x['case']==s and x['rate']>0 and (s!='P3' or abs(x['hit']-.89844)<.001 and x['n']>=48)]
 for x in data:assert abs(statistics.mean(x['first'])-x['lat']/1000)<.001
 def hold(x):
  return {'P1':1.15<=x['rate']<=1.18,'P2':.118<=x['rate']<=.121,'P3':1.34<=x['rate']<=1.38}[s]
 base=sum(a+b for a,b in original('950',16,L,H,8192)[1])
 def loss(service):
  return statistics.mean(abs(replay(x['arrival'],service)[0]/(x['lat']/1000)-1) for x in data if not hold(x))
 service=min((base*i/1000 for i in range(500,5001)),key=loss)
 factor=service/base
 errs=[]
 for x in data:
  tt,q=replay(x['arrival'],service)
  if hold(x):errs.append(abs(tt/(x['lat']/1000)-1))
  check.append(dict(case=s,split='holdout' if hold(x) else 'fit',rr=x['rate'],requests=x['n'],hit=x['hit'],actual_s=x['lat']/1000,model_s=round(tt,4),actual_qps=x['qps'],model_qps=round(q,5),actual_tps=x['tps']))
 summary.append(dict(case=s,raw_service_s=round(base,5),fit_service_s=round(service,5),factor=round(factor,4),holdout_runs=len(errs),holdout_ttft_mape_pct=round(100*statistics.mean(errs),2)))
 def scaled(*args):
  return {n:[(a*factor,b*factor) for a,b in steps] for n,steps in original(*args).items()}
 p.make_cost=scaled
 rows=p.run('950',16,s,L,H,slo)
 for mode in ['closed','uniform','poisson']:
  ok=[r for r in rows if r['mode']==mode and r['passed']]
  if ok:cal.append(max(ok,key=lambda r:r['qps']))
write('fit_cases.csv',check);write('fit_summary.csv',summary);write('fit_prefill.csv',cal)
# Fit only at 64 for D1 and test at 80. D2 has a single reference.
scan=list(csv.DictReader(open(ROOT/'decode_scan.csv')))
ds=[]
for s,b,tt,tps in [('D1',64,17.2,4406.9625),('D2',17,10.1,1744.0142)]:
 rows=[r for r in scan if r['profile']=='950-BF16' and r['case']==s and r['policy']=='configured']
 ref=next(r for r in rows if int(r['bs'])==b)
 slow=tt/float(ref['tpot_ms']);scale=tps/float(ref['tps'])
 for r in rows:
  n=int(r['bs'])
  ds.append(dict(case=s,bs=n,fit_bs=b,tpot_ms=round(float(r['tpot_ms'])*slow,4),tps=round(float(r['tps'])*scale,2),passed=float(r['worst_ms'])*slow<20,observed_ms=tt if n==b else 19.7 if s=='D1' and n==80 else '',observed_tps=tps if n==b else 5064.0129 if s=='D1' and n==80 else ''))
write('fit_decode.csv',ds)
