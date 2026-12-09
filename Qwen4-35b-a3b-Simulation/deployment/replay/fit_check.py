"""Independent arrival seeds and paired P/D timing sensitivity for the fitted 950."""
from prefill import *
import joint
factors={r['case']:float(r['factor']) for r in csv.DictReader(open(ROOT/'fit_summary.csv'))}
rows=[];paired=[]
for r in csv.DictReader(open(ROOT/'fit_prefill.csv')):
 s=r['case'];L=16384 if s=='P1' else 131072;H=117760 if s=='P3' else 0
 cost={n:[(a*factors[s],b*factors[s]) for a,b in v] for n,v in make_cost('950',16,L,H,int(r['chunk'])).items()}
 w=int(r['window']);slo={'P1':2,'P2':15,'P3':7}[s]
 if r['mode']=='poisson':
  def check(rate,seeds,n):
   z=[simulate(cost,w,'poisson',rate,seed,n,slo) for seed in seeds]
   return max(x[1] for x in z),statistics.mean(x[0] for x in z),statistics.mean(x[3] for x in z),statistics.mean(x[4] for x in z)
  lo=0;hi=float(r['offered'])
  for i in range(9):
   rate=hi if i==0 else (lo+hi)/2
   if check(rate,[11,71,101],1200)[0]<slo:
    lo=rate
    if i==0:break
   else:hi=rate
  worst,q,p99,miss=check(lo,[131,173,211],2400)
  rows.append(dict(case=s,offered=round(lo,6),completed=round(q,6),equiv_tps=round(q*L,1),new_tps=round(q*(L-H),1),worst_mean_s=round(worst,4),p99_s=round(p99,4),miss_pct=round(miss*100,2),holdout_pass=worst<slo))
 elif r['mode']=='uniform' and not H:
  trace=[];simulate(cost,w,'uniform',float(r['offered']),319,320,slo,trace)
  for link in [25,50]:
   paired.append(dict(case=s,link_GB_s=link,offered=r['offered'],**joint.replay('950',16,L,trace,link,17.2/8.9756 if s=='P1' else 10.1/7.44949)))
write('fit_poisson.csv',rows);write('fit_joint.csv',paired)
