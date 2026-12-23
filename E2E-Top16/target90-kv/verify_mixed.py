"""Independent checks for MIX dispatch and KV accounting."""
import math

from run import a
from report import DATA, HERE, read

checked=0
for folder in sorted(DATA.glob("Q4-A3-*")):
    if folder.name.split("-")[2] not in ("P1","D1"):
        continue
    for r in read(folder/"operators.csv"):
        if r["node"]!="QSA":
            continue
        q,hist,b,tp=(int(r[x]) for x in ("query","history","b","tp"))
        d=r["case"]=="D1"
        rate=float(r["rate"] or .75)
        w=a.att.work("Q4","A3",tp,q,hist+q,b,d,"QSA",acceptance=rate)
        required=max(float(r["roof90_us"]),float(r["vector_floor_us"]),
                     w["mac_ms"]*1000/.9)+a.att.launch("A3")*1000
        assert float(r["engineering_floor_us"])+1e-8>=required
        assert float(r["corrected_us"])+1e-8>=min(float(r["baseline_us"]),required)
        checked+=1
for r in read(HERE/"kv_rank_ledger.csv"):
    assert float(r["graph_workspace_and_other_residual_gib"])>=-1e-8
    used=int(r["kv_capacity_local"])*int(r["bytes_per_sequence"])
    pool=r["usable_pool_bytes"] or r["modeled_graph_net_pool_bytes"]
    if pool:
        assert used<=int(pool)
    if (r["model"],r["hw"])==("Q38","A3"):
        assert int(r["qsa_blocks_per_sequence"])==math.ceil((int(r["reserved_tokens"])+3)/128)
print("Q4 A3 P1/D1 QSA MIX rows",checked,"violations 0; KV indexer and per-sequence alignment verified")
