"""Counter-based GDN bounds diagnostic. Never applied as a service delta."""
import csv
from pathlib import Path

HERE=Path(__file__).resolve().parent
PROFILE=HERE.parents[1]/"A3-Qwen4-Calibration/results/steps.csv"
with PROFILE.open(encoding="utf-8-sig") as f:
    p=next(r for r in csv.DictReader(f) if
           (r["case"],r["rank"],r["step"],r["op"])==("P16","0","1","GDN"))
scale=8192/int(p["q"])
mac=float(p["aic_mac_time(us)"])*scale
memory=float(p["aic_mte2_time(us)"])*scale
vector=float(p["aiv_vec_time(us)"])*scale/1.5
rows=[
    dict(case="P1",scope="Prepare+H+O aggregate counter sensitivity",calls=15,
         raw_query=7680,target_query=8192,mac_floor_us=mac,mte_floor_us=memory,
         vector_floor_us=vector,overlap_lower_us=max(mac,memory,vector),
         serial_sum_us=mac+memory+vector,applied_to_service=False),
    dict(case="D1",scope="project → verify wall timing sensitivity; not Vector busy time",
         calls=30,raw_query=4,target_query=4,local_batch=32,
         project_observed_us=39.33,verify_observed_us=63.58,verify_wall_sensitivity_us=63.58/1.5,
         serial_wall_sensitivity_us=39.33+63.58/1.5,applied_to_service=False)
]
fields=list(dict.fromkeys(key for r in rows for key in r))
with (HERE/"gdn_sensitivity.csv").open("w",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
