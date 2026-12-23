"""Report archived QSA auxiliary budget at D1 local B32."""
import csv
from pathlib import Path
from run import a

here=Path(__file__).resolve().parent
k=a.engine.anchor(("Q4","A3","D1"))
rows=[]
for index,(shape,weight) in enumerate(a.gpu.shapes(k,32),1):
    for p in a.gpu.operators(shape,0):
        if not p["name"].endswith(("aux_qkv_prepare","aux_index_query","aux_index_key")):
            continue
        rows.append(dict(shape=index,weight=weight,local_batch=shape["b"],query=shape["query"],
            layout=a.gpu.layout(k),node=p["name"],family=p["family"],kernels=p["kernels"],
            calls=p["calls"],graph_sum_us=1000*p["target_ms"],source="4.12 auxiliary49 modeled"))
with (here/"qsa_aux.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=rows[0])
    w.writeheader()
    w.writerows(rows)
