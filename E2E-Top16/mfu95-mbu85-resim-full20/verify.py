"""Check full matrix, numerical gates, and the frozen artifact inventory."""
import csv
import hashlib
import itertools
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/"SHA256SUMS"
PLATFORMS=tuple(itertools.product(("Q4","Q38"),("A3","A5")))
MODES={("-".join((*platform,case)),mode)
       for platform in PLATFORMS
       for case in ("P1","P2","P3","D1","D2")
       for mode in (("actual","fixed75") if case.startswith("D") else ("both",))}
TAGS="B0 B1 B2 E1 E2 E3 E4 U1 S_vec_free S_launch_50 S_unfreeze_gdn_attn".split()


def read(stem):
    with (ROOT/(stem+".csv")).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def main():
    failures=[]
    def check(condition,label):
        if not condition:
            failures.append(label)
    def grid(rows,fields,expected):
        keys=[tuple(r[f] for f in fields) for r in rows]
        check(len(keys)==len(expected) and set(keys)==expected,fields)
    matrix={(*m,t) for m in MODES for t in TAGS}
    checks=read("checks")
    grid(checks,("case","mode","tag"),matrix)
    service=read("summary_f0_f3")
    grid(service,("case","mode","tag","scope"),{(*m,f) for m in matrix for f in ("F0","F1","F2","F3")})
    stages=read("stage_attribution")
    grid(stages,("case","mode"),MODES)
    upper=read("physical_upper_fixed")
    grid(upper,("case","mode","constraint","metric"),
         {(*m,c,k) for m in MODES for c in ("loose","vector_1_5x") for k in ("mfu","mbu")})
    for metric,limit in (("replay_error",.0001),("closure",.001),("physical_violation",0)):
        worst=max(float(r[metric]) for r in checks)
        print(metric,format(worst,".12g"),"limit",limit)
        for r in checks:
            check(0<=float(r[metric])<=limit,(metric,r))
    for r in stages:
        f=lambda k:float(r[k])
        b,e1,e2,e3,e4=map(f,("B2","E1","E2","E3","E4"))
        terms=(e1-b,e2-b,e3-e1-e2+b,e4-e3)
        actual=tuple(map(f,("delta_cube","delta_hbm","delta_interaction","delta_comm")))
        check(all(math.isclose(a,b,abs_tol=3e-8) for a,b in zip(terms,actual)),r)
        check(abs(sum(actual)-(e4-b))/e4<=.001,r)
    for r in upper:
        check(all(0<=float(r[k])<=100+1e-8 for k in
                  ("equal_node","call_weighted","time_weighted")),r)
    original={(r["case"],r["mode"]):(r["layout"],r["load"])
              for r in service if r["scope"]=="F0" and r["tag"]=="B0"}
    stage_rows={(r["case"],r["mode"]):r for r in stages}
    for r in service:
        tag,scope=r["tag"],r["scope"]
        key=r["case"],r["mode"]
        if scope=="F0":
            check((r["layout"],r["load"])==original[key],r)
        if scope=="F1":
            check(math.isclose(float(r["ms"]),float(stage_rows[key][tag]),abs_tol=1e-9),r)
        if tag in ("E4","U1"):
            check(tuple(float(r[k]) for k in ("cube","hbm","comm_bandwidth"))==
                  ((.95,.85,.8) if tag=="E4" else (1.,1.,.8)),r)
        if scope in ("F0","F1") or r["ms"]:
            check(all(math.isfinite(float(r[k])) and float(r[k])>0 for k in ("ms","tps_per_card")),r)
        check(r["hypothesis"]==str(tag.startswith("S_")),r)
        if scope in ("F2","F3") and r["case"].startswith("Q38-") and "-D" in r["case"] and r["ms"]:
            check(r["note"]=="均值满足，峰值未知",r)
    if MANIFEST.exists():
        expected={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in ROOT.rglob("*") if p.is_file() and p!=MANIFEST}
        frozen={name:digest for digest,name in
                (line.split("  ",1) for line in MANIFEST.read_text().splitlines())}
        check(expected==frozen,"SHA256SUMS")
    for failure in failures:
        print("FAIL",failure)
    print(f"场景档位 {len(MODES)}，服务 {len(service)} 行，失败 {len(failures)} 项")
    return bool(failures)


if __name__=="__main__":
    raise SystemExit(main())
