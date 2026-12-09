"""Replay the Ascend KV scenarios. Run beside replay_decode.py and kv_model.py."""
import csv
from statistics import mean
from replay_decode import ROOT, trial
from kv_model import capacity

with (ROOT/'kv_decode.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('trace bits total_bs memory_only_bs free_GiB next_free_GiB mean_ms worst_ms net_tps no_speedup_tps'.split())
    for line in (ROOT/'kv_anchors.txt').read_text().splitlines():
        tag,bits,length,output,*times=line.split()
        a3=tag.startswith('A3EP')
        dp=2 if a3 else 1
        b,raw,free,nxt=capacity(a3,int(bits),int(length))
        assert b==int(tag.split('-')[3])
        def run(t):
            return list(zip(*(trial(b//dp,dp,int(output),list(map(float,t)),seed)
                              for seed in (17,29,43))))
        tt,tps=run(times[:3])
        _,flat=run(times[3:])
        assert max(tt)<20 and free>=0
        out.writerow([tag,bits,b,raw,*[round(x,4) for x in
                       (free,nxt,mean(tt),max(tt),mean(tps),mean(flat))]])
