from common import *
weights=dict(json.loads(x) for x in (ROOT/'weights.jsonl').read_text().splitlines())
def dot(x,y):return sum(a*b for a,b in zip(x,y))
rows=[];best=[]
for h,k in profiles:
 for s,L in [('D1',16384),('D2',131072)]:
  dp=2 if h=='A3' else 1
  raw=cap(h,k,L);limit=32 if dp==2 else 128
  grid={}
  for b,q,c,t,st,act,ops in samples(h,s):
   grid.setdefault(b,{})[c]=timing(h,k,(b,q,c,t,st,act,ops))[0]
  curve={b:[v[L+i] for i in (0,512,1023)] for b,v in grid.items() if len(v)==3}
  assert max(curve)>=min(raw,limit) and min(curve)==1
  for policy in ['configured','relaxed']:
   ceiling=min(raw,limit) if policy=='configured' else raw
   feasible=[]
   for b in range(1,ceiling+1):
    tt=interp(curve,b)
    lat=[1000*dot(tt,x) for x,y in weights[b]]
    rate=statistics.mean(dp/dot(tt,y) for x,y in weights[b])
    r=dict(profile=name(h,k),case=s,policy=policy,bs=b*dp,capacity=raw*dp,limit=ceiling*dp,
      sampled=b in curve,tpot_ms=round(statistics.mean(lat),4),worst_ms=round(max(lat),4),tps=round(rate,2),passed=max(lat)<20)
    rows.append(r)
    if r['passed']:feasible.append(r)
   win=max(feasible,key=lambda x:x['tps'])
   best.append(dict(**win,last_pass=feasible[-1]['bs'],fixed_pages_capacity=dp*cap(h,k,L,locked=True)))
write('decode_scan.csv',rows);write('decode_best.csv',best)
