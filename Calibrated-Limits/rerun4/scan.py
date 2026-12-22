"""CPU-only graph sampling. Each shard has an independent model instance."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

PREFIX = {('Q4','A3'):117760, ('Q4','A5'):116736,
          ('Q38','A3'):116480, ('Q38','A5'):118144}
# tp, pp, dp. Same number of physical cards within each model.
TOPO = {('Q4','A3'):[(1,2,1),(1,1,2),(2,1,1)], ('Q4','A5'):[(1,1,1)],
        ('Q38','A3'):[(2,4,1),(1,1,8),(2,1,4),(4,1,2)],
        ('Q38','A5'):[(1,1,4),(2,1,2),(4,1,1)]}
# Sampling limits only. Feasibility and deployment limits are applied downstream.
BMAX = {('Q4','A3'):{1:(112,24),2:(200,48)}, ('Q4','A5'):{1:(141,32)},
        ('Q38','A3'):{1:(160,26),2:(302,48),4:(308,64)},
        ('Q38','A5'):{1:(81,21),2:(154,42),4:(221,46)}}

def plans():
    for (model,hw),topos in TOPO.items():
        for tp,pp,dp in topos:
            base = [hw,model,tp,pp,dp]
            for chunk in ([7680,8192,4096] if (model,hw,pp)==('Q4','A3',2) else [8192,4096]):
                rows = []
                for case,start,size in [('P1',0,16384),('P2',0,131072),('P3',PREFIX[model,hw],131072)]:
                    for h in range(start,size,chunk):
                        rows.append(base+[case,1,min(chunk,size-h),h,chunk])
                yield rows
            if pp != 1:
                continue
            q = 4 if hw=='A3' else 3
            for case,limit,length in zip(('D1','D2'), BMAX[model,hw][tp], (16384,131072)):
                dense = model=='Q4' and tp==1
                grid = set(range(1,limit+1)) if dense else (
                    set(range(4,limit+1,4 if case=='D2' else 8)) |
                    {1, 2, 19, 20, 21, 23, 26, 27, 30, 38, 39, 40, 41, 42, 44, 46, 81, 100, 107, 108, 112, 154, 158, 194, 299, 300, limit-1, limit})
                rows = [base+[case,b,q,length+512-q,0] for b in sorted(grid) if b<=limit]
                for i in range(0,len(rows),36):
                    yield rows[i:i+36]

def run_one(path, batch):
    hw = batch[0][0]
    step = importlib.import_module('graph_'+hw.lower()).step
    start = time.monotonic()
    with path.open('x') as out:
        for dev,model,tp,pp,dp,case,b,q,h,chunk in batch:
            assert dev==hw
            row = step(model,case,tp,pp,dp,b,q,h)
            row.update(hw=hw,chunk=chunk)
            out.write(json.dumps(row, allow_nan=False, sort_keys=True)+'\n')
            out.flush()
            if out.tell() == 0:
                raise ValueError('Empty graph row')
    import tensor_cast
    tc = Path(tensor_cast.__file__).resolve()
    assert Path(os.environ['MSMODELING_DIR']).resolve() in tc.parents, tc
    print(tc, len(batch), round(time.monotonic()-start,2),flush=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--workers',type=int,default=12)
    p.add_argument('--plan',type=Path)
    p.add_argument('--child',type=int)
    args = p.parse_args()
    dest = args.out
    if args.child is not None:
        run_one(dest/('%03d.jsonl'%args.child),json.loads((dest/'plan.json').read_text())[args.child])
        return
    tasks = json.loads(args.plan.read_text()) if args.plan else list(plans())
    dest.mkdir(exist_ok=False)
    (dest/'plan.json').write_text(json.dumps(tasks))
    files = ['graph_a3.py','graph_a5.py','scan.py']
    (dest/'version.json').write_text(json.dumps(dict(python=sys.version.split()[0],
        files={f:hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in files}),indent=2))
    def job(i):
        with (dest/('%03d.log'%i)).open('x') as log:
            rc = subprocess.call([sys.executable,'-B',__file__,'--out',str(dest),'--child',str(i)],
                                 stdout=log,stderr=subprocess.STDOUT)
        print(i,rc,len(tasks[i]),flush=True)
        return rc
    print(len(tasks),sum(map(len,tasks)),flush=True)
    with ThreadPoolExecutor(args.workers) as pool:
        codes = list(pool.map(job,range(len(tasks))))
    sys.exit(int(any(codes)))

if __name__=='__main__':
    main()
