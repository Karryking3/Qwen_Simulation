"""Event replay. Pack ready chunks up to 8192 tokens. PP stages overlap different requests."""
from common import *
import heapq,random,sys
from collections import deque
def simulate(cost,window,mode,rate,seed,n,slo,trace=None):
 rng=random.Random(seed)
 if mode=='closed':n=4*window*max(8,math.ceil(n/(4*window)))
 slots=window;ready=deque();pending=[];t=end=arrival=0.;started=0
 completed=[];peak=0;first=None;waiting=[]
 # Release each request only after its previous chunk has traversed stage 2.
 while len(completed)<n:
  while pending and pending[0][0]<=t+1e-10:
   finish,j,i,at=heapq.heappop(pending)
   if i==len(cost[1]):
    completed.append((finish,finish-at))
    slots+=1
    if mode=='closed':ready.append((started,0,finish));started+=1;slots-=1
   else:ready.append((j,i,at))
  if mode=='closed':
   while slots:
    ready.append((started,0,t));started+=1;slots-=1
  while slots and (mode=='closed' or arrival<=t+1e-10):
   ready.append((started,0,t if mode=='closed' else arrival));started+=1;slots-=1
   if mode!='closed':arrival+=(rng.expovariate(rate) if mode=='poisson' else 1/rate)
  if not ready:
   t=min(pending[0][0] if pending else math.inf,arrival if slots and mode!='closed' else math.inf)
   continue
  count=min(len(ready),len(cost))
  batch=[ready.popleft() for _ in range(count)]
  a=sum(cost[count][i][0] for _,i,_ in batch)/count
  b=sum(cost[count][i][1] for _,i,_ in batch)/count
  t+=a;end=max(t,end)+b
  for j,i,at in batch:heapq.heappush(pending,(end,j,i+1,at))
  peak=max(peak,window-slots)
 if trace is not None:trace.extend(completed[:n])
 warm=n//4;z=completed[warm:n];v=sorted(x[1] for x in z)
 return ((len(z))/(z[-1][0]-completed[warm-1][0]),statistics.mean(v),v[math.ceil(.95*len(v))-1],v[math.ceil(.99*len(v))-1],sum(x>=slo for x in v)/len(v),peak)
def make_cost(h,k,L,H,chunk):
 grid={}
 for row in samples(h,'P2'):
  grid.setdefault((row[0],row[1]),{})[row[2]]=timing(h,k,row,True)
 def step(c,n):
   q=min(chunk,L-c)
   by_batch={}
   for m in sorted(set(x for x,y in grid)):
    shapes={y:interp(v,c) for (x,y),v in grid.items() if x==m and y<=chunk}
    if not shapes:continue
    value=shapes[min(shapes)] if len(shapes)==1 else interp(shapes,q)
    by_batch[m]=tuple(z*min(1,q/min(shapes)) for z in value)
   return interp(by_batch,n)
 return {n:[step(c,n) for c in range(H,L,chunk)] for n in range(1,8192//chunk+1)}
def run(h,k,s,L,H,slo):
 cap0=cap(h,k,L,True,H);limit=min(cap0,32 if h=='A3' else 128)
 results=[]
 for chunk in (8192,4096,2048,1024):
  costs=make_cost(h,k,L,H,chunk)
  bound=1/max(sum(min(costs[n][i][stage]/n for n in costs) for i in range(len(costs[1]))) for stage in [0,1])
  # Little's law excludes larger saturated windows under the mean SLO.
  maxw=min(limit,max(1,math.ceil(slo*bound)+1))
  def add(mode,w,rate,stats):
   q,tt,p95,p99,miss,peak=map(statistics.mean,zip(*stats))
   worst=max(x[1] for x in stats)
   ok=worst<slo and (mode=='closed' or rate<bound*(1+1e-10))
   r=dict(profile=name(h,k),case=s,mode=mode,chunk=chunk,window=w,capacity=cap0,offered=round(rate,6),
          qps=round(q,6),equiv_tps=round(q*L,1),new_tps=round(q*(L-H),1),mean_s=round(tt,5),
          worst_s=round(worst,5),p95_s=round(p95,5),p99_s=round(p99,5),miss_pct=round(100*miss,3),
          peak_active=max(x[-1] for x in stats),passed=ok)
   results.append(r);return r
  closed=[]
  for w in range(1,maxw+1):
   r=add('closed',w,0,[simulate(costs,w,'closed',0,17,max(64,w*8),slo)])
   if r['passed']:closed.append(r)
  if not closed:continue
  win=max(closed,key=lambda r:(r['qps'],-r['mean_s']))
  for w in sorted(set([1,min(2,limit),min(8192//chunk,limit),win['window']])):
   service=simulate(costs,w,'closed',0,17,96,slo)[0]
   for mode in ['uniform','poisson']:
    lo=0;hi=min(service,bound)
    for i in range(10):
     rate=hi if i==0 else (lo+hi)/2
     stats=[simulate(costs,w,mode,rate,seed,720,slo) for seed in ([17,29,43] if mode=='poisson' else [17])]
     r=add(mode,w,rate,stats)
     if r['passed']:
      lo=rate
      if i==0:break
     else:hi=rate
 return results
if __name__=='__main__':
 h,k=sys.argv[1],int(sys.argv[2]);rows=[]
 for s,L,H,limit in [('P1',16384,0,2),('P2',131072,0,15),('P3',131072,117760,7)]:
  rows.extend(run(h,k,s,L,H,limit))
 write('p_'+name(h,k)+'.csv',rows)
