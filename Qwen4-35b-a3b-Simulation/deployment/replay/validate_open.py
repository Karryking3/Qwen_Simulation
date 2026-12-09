from prefill import *
result=[]
for r in csv.DictReader(open(ROOT/'prefill_best.csv')):
 if r['mode']!='poisson':continue
 h,k=next((h,k) for h,k in profiles if name(h,k)==r['profile'])
 L=16384 if r['case']=='P1' else 131072
 H=117760 if r['case']=='P3' else 0
 slo={'P1':2,'P2':15,'P3':7}[r['case']]
 cost=make_cost(h,k,L,H,int(r['chunk']))
 def check(rate,seeds,n):
  z=[simulate(cost,int(r['window']),'poisson',rate,seed,n,slo) for seed in seeds]
  return max(x[1] for x in z),statistics.mean(x[0] for x in z),statistics.mean(x[3] for x in z),statistics.mean(x[4] for x in z)
 lo=0;hi=float(r['offered'])
 for i in range(8):
  rate=hi if i==0 else (hi+lo)/2
  if check(rate,[11,71,101],1200)[0]<slo:
   lo=rate
   if i==0:break
  else:hi=rate
 worst,q,p99,miss=check(lo,[131,173,211],2400)
 result.append(dict(profile=r['profile'],case=r['case'],offered=round(lo,6),completed=round(q,6),equiv_tps=round(q*L,1),new_tps=round(q*(L-H),1),worst_mean_s=round(worst,4),p99_s=round(p99,4),miss_pct=round(miss*100,2),holdout_pass=worst<slo))
write('poisson_check.csv',result)
