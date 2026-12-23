"""Build compact review tables from the two-case simulation and archive."""
import csv
import hashlib
from itertools import groupby
from pathlib import Path
import subprocess
from run import a, read, E2E

here=Path(__file__).resolve().parent


def write(name,rows):
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with (here/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


ops=read(here/"data/operators.csv")
profiles=read(E2E/"standard/data/top16.csv")
keys=("case","node","layout","query","history","b","stage","step")
index={tuple(r[k] for k in keys):r for r in ops}
review=[]
for r in profiles:
    if r["case_id"] not in ("Q4-A3-P1","Q4-A3-D1"):
        continue
    key=tuple(r[k] for k in keys)
    matched=index.get(key)
    review.append(dict(rank=r["rank"],case=r["case"],node=r["node"],
                       profiling_name=r["profiling_name"],profile_us=r["sample_us"],
                       old_representative_us=r["baseline_us"],prior_ideal_us=r["applied_us"],
                       **{f:matched.get(f,"") if matched else "" for f in
                          ("eta","calc_dtype","local_m","local_k","local_n","cube_flops_per_call",
                           "tiled_us_model","launch_floor_us","physical_cube_us","corrected_floor_us",
                           "calls","corrected_us","historical_step_us","prior_step_us","corrected_step_us",
                           "historical_mfu_pct","prior_mfu_pct","corrected_mfu_pct","historical_mbu_pct",
                           "prior_mbu_pct","corrected_mbu_pct","hbm_tib_s","limiting_bw_TB_s",
                           "isolated_savings_us","vector_floor_us","profile_work_ratio","restriction")}))
write("representative.csv",review)
write("prior_nonphysical.csv",[r for r in ops if float(r["prior_mfu_pct"] or 0)>100])

stage_keys=("case","layout","step","stage","query","history","b","weight")
def stage_key(r):
    return tuple(r[k] for k in stage_keys)
write("stage_accounting.csv",[dict(zip(stage_keys,key),tail_ratio=g[0]["tail_ratio"],
    isolated_saved_ms=g[0]["stage_saving_ms"],modeled_tail_saved_ms=g[0]["stage_tail_saving_ms"],
    exposed_ep_loss_ms=g[0]["stage_exposed_ep_loss_ms"])
    for key,group in groupby(ops,stage_key) if (g:=list(group))])

gdn=[]
for row in review:
    if row["node"]!="GDN" or row["case"]!="D1" or not row["corrected_us"]:
        continue
    old=float(row["old_representative_us"])
    commit=3011.1
    remainder=30*old-commit
    assert remainder>=0
    gdn.append(dict(scope="D1 representative, model accounting at fixed total",old_us=old,
        reference_calls=30,old_total_us=30*old,commit_proxy_us=commit,
        retained_verify_plus_project_and_residual_us=remainder,reconstructed_total_us=commit+remainder,
        measured_verify_project_us=102.913333*30,plan_proxy_us=22.41,compact_unidentified_us=109.41,
        corrected_us=row["corrected_us"]))
assert gdn
write("gdn_conservation.csv",gdn)

tables=[]
for folder,eta in (("data-eta100",1.),("data",.85),("data-eta75",.75)):
    tables.extend(dict(eta=eta,**r) for r in read(here/folder/"service.csv"))
write("service_all_eta.csv",tables)

routes=[]
for tokens,topk,experts,dp in ((8192,8,256,1),(128,8,256,2),(400,8,256,2)):
    rows,touched,padded=a.gpu.matrices.__globals__["_expert"](tokens,"Q4",1,dp)
    routes.append(dict(tokens_local=tokens,topk=topk,experts_total=experts,dp=dp,
                       expected_local_rows=rows,expected_active_experts=touched,
                       expected_local_padded=padded,chunk_rows=16,source="matrices49._expert random TopK expectation"))
write("routing_archive_expectation.csv",routes)

balanced_skew=[]
for tokens,experts in ((8192,256),(128,128),(400,128)):
    total=tokens*8
    q,r=divmod(total,experts)
    histograms={"balanced":[q+(i<r) for i in range(experts)]}
    skew=[0]*experts
    for token in range(tokens):
        for slot in range(8):
            skew[slot if token%4==0 else (token*8+slot)%experts]+=1
    histograms["synthetic skew"]=skew
    for label,hist in histograms.items():
        assert sum(hist)==total
        active=sum(x>0 for x in hist)
        padded=sum((x+15)//16*16 for x in hist)
        for name,k,n,act in (("GMM1",2048,1024,2560),("GMM2",512,2048,4608)):
            traffic=active*(k*n//2+12*n)+total*act
            balanced_skew.append(dict(tokens=tokens,experts=experts,distribution=label,
                 operator=name,active=active,rows=total,padded=padded,tile_rows=16,
                 histogram=hist,modeled_us=max(2*padded*k*n/(.75*752e6),traffic*1e6/(1.6*2**40*.8))))
write("routing_balanced_skew.csv",balanced_skew)

(here/"workspace-status.txt").write_text(subprocess.check_output(
    ["git","status","--short","--untracked-files=normal"],cwd=E2E.parent,text=True))
lines=[]
for p in sorted(here.rglob("*")):
    if p.is_file() and p.name!="SHA256SUMS":
        lines.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(here)}")
(here/"SHA256SUMS").write_text("\n".join(lines)+"\n")
