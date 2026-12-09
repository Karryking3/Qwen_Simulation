"""Integrate three-point time interpolation over identical seeded MTP schedules."""
import random,json,sys
from pathlib import Path
def weights(b,seed):
 r=random.Random(seed).random
 age=[0]*b;start=[(0.,0.,0.)]*b;t=[0.,0.,0.];lat=[0.,0.,0.]
 done=out=0;begin=None
 while done<16*b:
  if begin is None and done>=4*b:begin=t.copy()
  pos=sum(age)/b+1
  i=int(pos>=512);f=(pos-512*i)/(511 if i else 512)
  t[i]+=1-f;t[i+1]+=f
  for j in range(b):
   u=r();n=1+(u<.8779203599129881)+(u<.5754307777240667)+(u<.257537315154578)
   if age[j]+n>=1023:
    n=1023-age[j];age[j]=0
    if done>=5*b:
     for k in range(3):lat[k]+=t[k]-start[j][k]
    start[j]=tuple(t);done+=1
   else:age[j]+=n
   if begin is not None:out+=n
 return [x/((done-5*b)*1023) for x in lat],[(x-y)/out for x,y in zip(t,begin)]
if __name__=='__main__':
 for b in range(int(sys.argv[1]),int(sys.argv[2])+1):
  print(json.dumps([b,[weights(b,s) for s in [17,29,43]]]),flush=True)
