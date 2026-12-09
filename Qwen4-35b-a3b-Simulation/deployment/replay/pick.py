from common import *
best=[]
for h,k in profiles:
 rows=list(csv.DictReader(open(ROOT/('p_'+name(h,k)+'.csv'))))
 for s in ['P1','P2','P3']:
  for mode in ['closed','uniform','poisson']:
   a=[r for r in rows if r['case']==s and r['mode']==mode and r['passed']=='True']
   if not a:print('missing',h,k,s,mode);continue
   best.append(max(a,key=lambda r:(float(r['qps']),-float(r['mean_s']))))
write('prefill_best.csv',best)
