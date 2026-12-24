"""Check run integrity, physical utilization, frozen data, and report links."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import subprocess

from report import ROOT, read, write, index
from run import a

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

params=[]
for hw in ("A3","A5"):
    for size in (2,4,8):
        peak,effective,hop,launch=a.comm._link(hw,size)
        params.append(dict(hw=hw,group=size,peak_B_ms=peak,effective_B_ms=effective,
                           new_effective_B_ms=.8*effective,hop_ms=hop,launch_ms=launch))
write(ROOT/"link_parameters.csv",params)
for config,bw,edge in (("comm80",.8,False),("comm100",1.,False),("boundary",1.,True),("boundary80",.8,True)):
    folder=ROOT/config
    m=json.loads((folder/"manifest.json").read_text())
    assert (m["communication"],m["boundary"])==(bw,edge)
    assert m["code_sha256"]==digest(ROOT/"run.py")
    for f,h in m["results"].items():
        assert digest(folder/f)==h,f
    counts=Counter()
    for p in folder.glob("*/operators.csv"):
        for r in read(p):
            counts["operators"]+=1
            t=float(r["corrected_us"])
            assert t>0
            pcts=(float(r["corrected_mfu_pct"] or 0),float(r["corrected_mbu_pct"] or 0))
            assert max(pcts)<=100.000001,(p,r["node"],pcts)
            assert abs(pcts[1]-100*float(r["hbm_bytes_per_call"])*1e6/
                       (float(r["hbm_tib_s"])*2**40*t))<1e-5
    service=read(folder/"service.csv")
    assert len(service)==192
    conditional=[r for r in service if r["comparison"]=="researched_default_mean"]
    assert len(conditional)==16
    assert all(float(r["avg_decode"])/int(r["dp"])<=int(r["effective_capacity_local"]) for r in conditional)
    assert len(list(folder.glob("*/top16.csv")))==28
    assert counts["operators"]>177272
    print(config,counts["operators"],len(service),len(m["results"]))
means=read(ROOT/"operator_means.csv")
grids={c:index(ROOT/c/"service.csv") for c in ("comm80","comm100","boundary","boundary80")}
for r in means:
    key=(*r["case"].split("-"),r["mode"],"fixed_original")
    original=grids[r["config"]][key]
    if original["avg_decode"]:
        assert abs(float(r["local_mean"])-float(original["avg_decode"])/int(original["dp"]))<1e-9
for r in read(ROOT/"services.csv"):
    if r["mode"]=="fixed75":
        assert not r["observed"] and not r["pct_vs_observed"]
    if r["comparison"]=="researched_default_mean":
        assert r["admission"]=="均值满足，峰值未知"
upper=read(ROOT/"physical_upper.csv")
assert all(float(r["vector_1_5x_upper"])<float(r["target"]) for r in upper)
full={(r["case"],r["mode"],r["config"],r["metric"]):r for r in means if r["scope"]=="全图"}
for r in means:
    if r["scope"]=="Top16 去重节点":
        x=full[r["case"],r["mode"],r["config"],r["metric"]]
        assert int(x["total"])>int(r["total"]),r
q4=next(r for r in read(ROOT/"communication.csv") if r["case"]=="Q4-A3-P1"
        and "@8192" in r["layout"] and r["stage"]=="0")
assert abs(float(q4["raw_comm_delta_ms"])-.213995102)<1e-7,q4
total=0
for p in (ROOT/"README.md",ROOT/"REVIEW.md",*sorted((ROOT/"cases").glob("*.md"))):
    text=p.read_text()
    for target in re.findall(r"\]\(([^)]+)\)",text):
        name,_,frag=target.partition("#")
        dest=p.parent/name if name else p
        assert dest.is_file(),(p,target)
        if frag: assert f'id="{frag}"' in dest.read_text()
        total+=1
assert len(list((ROOT/"cases").glob("*.md")))==20
for name,expected in (("REVIEW.md","e9a5b37a"),("SHA256SUMS","cecd217f")):
    assert digest(ROOT.parent/"issue15-full20"/name).startswith(expected)
assert not subprocess.check_output(["git","diff","--name-only","366fe75","--",str(ROOT.parent/"target90-kv")]).strip()
print("20 cases, 448 Top16 rows, links",total)
comm=read(ROOT/"communication.csv")
nonzero=[r for r in comm if abs(float(r["ep_overlap_delta_ms"]))>1e-9]
assert (len(comm),len(nonzero))==(4480,168)
high=max(nonzero,key=lambda r:float(r["ep_overlap_delta_ms"]))
assert abs(float(high["total_exposed_delta_ms"])-4.006641532)<1e-7
print("communication",len(comm),"EP overlap delta",len(nonzero),"maximum",high,
      "Q4-A3-P1 stage0",q4["raw_comm_delta_ms"],"Q4-A5 zero fixed cases",5)
for r in read(ROOT/"services.csv"):
    k=tuple(r[x] for x in ("model","hw","case","mode","comparison"))
    ref=grids["boundary"].get(k,{})
    assert r["boundary100_layout"]==ref.get("layout","")
    assert r["boundary100_load"]==(ref.get("rr") or ref.get("clients",""))
    proposal=grids["comm80"].get(k,{})
    assert r["comm80_layout"]==proposal.get("layout","")
    assert r["comm80_load"]==(proposal.get("rr") or proposal.get("clients",""))
    if r["model"]=="Q38" and r["comparison"] in ("researched_kv","researched_default_dispatch"):
        assert not r["pct_vs_eta85"] and r["pct_vs_eta85_same_gate"]
for n,h in (("REVIEW.md","e9a5b37a15ffdd75b44500ac66bbc92b89346bf04e49c5f1afe6c8f50a6caabd"),
            ("SHA256SUMS","cecd217fab3531dc0e35c3d63cc0aec7929419be32e5e511ec99c69e15222876")):
    p=ROOT.parent/"issue15-full20"/n
    assert digest(p)==h
    print(h,p.relative_to(ROOT.parents[1]))
for args in (["status","--short"],["diff","--name-only","366fe75","--","E2E-Top16/target90-kv"]):
    print("git"," ".join(args),flush=True)
    print(subprocess.check_output(["git",*args],cwd=ROOT.parents[1],text=True),end="")
