"""One P instance feeds one D instance. Link rates are sensitivity inputs."""
from prefill import *
from functools import lru_cache
def replay(h,k,L,arrivals,gbps,factor):
 dp=2 if h=='A3' else 1
 limit=min(32 if dp==2 else 128,cap(h,k,L))
 curve={}
 for row in samples(h,'D1' if L==16384 else 'D2'):
  b,q,c=row[:3];curve.setdefault(b,{})[c]=timing(h,k,row)[0]*factor
 curve={b:tuple(z[L+i] for i in (0,512,1023)) for b,z in curve.items() if len(z)==3}
 @lru_cache(None)
 def times(b):return interp(curve,b)
 # Logical main and compressed index payload only, before transport framing.
 payload=L*(23168-saving(h,k))
 link=0;queue=[]
 for end,tt in arrivals:
  link=max(link,end)+payload/(gbps*1e9)
  queue.append((link,end))
 result=[];rng=random.Random(319).random
 for rank in range(dp):
  waiting=deque(queue[rank::dp]);active=[];now=0
  while waiting or active:
   if not active:now=max(now,waiting[0][0])
   while waiting and waiting[0][0]<=now and len(active)<limit:
    at,p=waiting.popleft();active.append([0,p,now])
   a,b,c=times(len(active));x=1+sum(z[0] for z in active)/len(active)
   now+=a+(b-a)*x/512 if x<=512 else b+(c-b)*(x-512)/511
   keep=[]
   for z in active:
    u=rng();z[0]+=1+(u<.8779203599129881)+(u<.5754307777240667)+(u<.257537315154578)
    if z[0]>=1023:result.append((z[1],now,z[2]-z[1],(now-z[2])*1000/1023))
    else:keep.append(z)
   active=keep
 result.sort();v=result[len(result)//4:];n=len(v)//4
 return dict(completion_qps=round((len(v)-1)/(max(x[1] for x in v)-min(x[1] for x in v)),5),
             handoff_s=round(statistics.mean(x[2] for x in v),4),
             queue_change_s=round(statistics.mean(x[2] for x in v[-n:])-statistics.mean(x[2] for x in v[:n]),4),
             decode_ms=round(statistics.mean(x[3] for x in v),4))
if __name__=='__main__':
 out=[]
 for r in csv.DictReader(open(ROOT/'prefill_best.csv')):
  if r['mode']!='uniform' or r['case']=='P3':continue
  h,k=next((h,k) for h,k in profiles if name(h,k)==r['profile'])
  L=16384 if r['case']=='P1' else 131072
  cost=make_cost(h,k,L,0,int(r['chunk']));trace=[]
  simulate(cost,int(r['window']),'uniform',float(r['offered']),319,320,15,trace)
  for link in [25,50]:
   for factor in ([1,10.1/7.44949] if h=='950' and k==16 and L==131072 else [1]):
    out.append(dict(profile=r['profile'],case=r['case'],link_GB_s=link,time_factor=round(factor,4),offered=r['offered'],**replay(h,k,L,trace,link,factor)))
 write('joint.csv',out)
