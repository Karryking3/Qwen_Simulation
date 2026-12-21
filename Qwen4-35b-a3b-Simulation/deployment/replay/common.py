import csv,json,math,bisect,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parent
profiles=[('A3',16),('A3',8),('950',16),('950',8),('950',4),('H20',16),('H20',4)]
def name(h,k):return h+'-'+('BF16' if k==16 else 'NVFP4' if h=='H20' else 'C'+str(k))
def write(f,rows):
 with (ROOT/f).open('w',newline='') as out:
  w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def samples(h,s):
 tag={'A3':'PP2' if s[0]=='P' else 'A3EP','950':'A5_950DT','H20':'H20'}[h]
 return [json.loads(x) for f in sorted(ROOT.glob(tag+s+'*.jsonl')) for x in f.read_text().splitlines()]
def interp(data,x):
 keys=sorted(data);i=max(1,min(len(keys)-1,bisect.bisect_left(keys,x)))
 a,b=keys[i-1:i+1];f=min(1,max(0,(x-a)/(b-a)))
 return tuple(u+(v-u)*f for u,v in zip(data[a],data[b]))
def saving(h,k,group=32):
 if k==16:return 0
 return 11264*(2-k/8-1/(16 if h=='H20' else group))+10*(256-(128 if h=='H20' else 132))/4
def cap(h,k,L,P=False,H=0,group=32,locked=False):
 # Hold state and ring reservations fixed. P uses the D state charge on 950 as a conservative proxy.
 delta=0 if locked or P else saving(h,k,group)
 end=L if P else L+1027
 if h=='H20':
  if P:delta=saving(h,k,group)
  pool=49.55*2**30
  unit=pool/7386500+saving(h,4)-delta
  return int((pool-H*unit)/((end-H)*unit))
 if h=='A3':
  pool=(40.21 if P else 33.89)*2**30
  if not P and k==8 and not locked:
   # INT8 main KV (11*1024 B/tok) + INT8 Indexer (330 B/tok) + fixed per-request GDN state & circular reserve.
   kv_unit=11*1024+10*132/4
   fixed_state=30*32*128*128*2+10*1024*kv_unit
   return int((pool-H*kv_unit)/((math.ceil(end/1024)*1024-H)*kv_unit+fixed_state))
  unit=pool/(2611694 if P else 1239311)-delta
  return int((pool-H*unit)/((math.ceil(end/1024)*1024-H)*unit))
 page=15089728
 if delta and not P:
  # Match the observed 14.29% padding at 640 tokens. Round the
  # shared attention/state stride up to a multiple of 128 tokens.
  step=128*math.ceil(560*16/k/128)
  size=512*math.ceil((page/640-delta)*step/512)
  blocks=3847*page//size-1
  return blocks//(math.ceil(end/step)+17)
 main=page-640*delta
 return int((3846*page-H//640*main-(17*page if H else 0))/
            ((math.ceil(end/640)-H//640)*main+17*page))
def timing(h,k,row,p=False,flat=False):
 b,q,c,t,stage,act,ops=row
 bw,peak,host={'A3':(1.6*2**40,353.9e12,56e9),'950':(4*2**40,432e12,112e9),'H20':(4e12,148e12,51.2e9)}[h]
 copies=2 if h=='A3' else 1
 link=copies*b*q*2048/host+5e-6*(copies if p else 1)
 diff=0.
 if k!=16 and not flat:
  for index,us,rw,flops,n in ops:
   ratio=(.5 if h=='H20' else 132/256) if index else (k/8+1/(16 if h=='H20' else 32))/2
   if p and h!='H20' and not index:
    # Stage-local BF16 materialization sensitivity. Count one read of compressed
    # historical pages and a BF16 write, bounded by observed sparse traffic.
    diff+=n*min(rw,b*c*2048)*(ratio+1)/bw
   else:diff-=n*min(max(0,us/1e6-flops/peak),rw*(1-ratio)/bw)
  if p:diff+=b*q*(22528+22528-saving(h,k))/bw
 if p and h=='A3':
  assert len(stage)==2
  return tuple((t+diff)*v/sum(stage)+link/2 for v in stage)
 return (t+diff+link,0.)
