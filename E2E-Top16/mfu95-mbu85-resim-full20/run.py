"""Target 90 and capacity-screened service replay."""
import argparse
import hashlib
import json
from pathlib import Path
from collections import defaultdict
from unittest.mock import patch
import math
import runpy
import shutil
import sys
import tempfile

HERE=Path(__file__).resolve().parent
E2E=HERE.parent
sys.path.insert(0,str(E2E/"standard/engine"))
from archive_local import a, ds, paired, ROOT, read

OPS=("GMM1","GMM2","Shared")
sys.path.insert(0,str(E2E/"target90-kv"))
from kv import budget, bound

CASES=tuple(sorted(a.CASES,key=lambda c:c[2]!="D2"))
CUBE=.95
HBM=.85
COMM=1.0
BOUNDARY=False
SENS=""
TOP=False
REGRESSION={("Q4","A3","P1"),("Q4","A3","D1")}
MEASURED={("P1","Indexer"):875.419,("P1","HC"):440.2985,
          ("D1","Indexer"):20.365,("D1","HC"):7.787}


def legacy(directory):
    job=directory/"ideal"
    job.mkdir()
    (directory/"run.py").write_text(
        "from archive_local import a,ds,paired,ROOT,REPO,HW,read,hashlib,json,utilization\n")
    script=job/"run.py"
    shutil.copyfile(E2E/"standard/engine/ideal/run.py",script)
    return runpy.run_path(str(script))


def vector_floor(case,node,row):
    d=case=="D1"
    q,end,b=(4,16896,32) if d else (7680,15360,1)
    if node=="HC":
        ratio=row["query"]*row["b"]/(q*b)
    else:
        def work(qq,ee,bb):
            return a.att.work("Q4","A3",row["tp"],qq,ee,bb,d,node)["vec_units"]
        ratio=work(row["query"],row["history"]+row["query"],row["b"])/work(q,end,b)
    return MEASURED[case,node]*ratio/1.5,ratio


def corrected(k,row,i,rate,step,w,prior,selection,audit,eta):
    cube,hbm=(1.,1.) if BOUNDARY else (CUBE,HBM)
    records=[]
    parts=a.gpu.operators(row,i)
    full=[dict(node=name,rank=0,ranking="full graph") for name in dict.fromkeys(p["name"] for p in parts)]
    base,raw,ideal,_=prior["stage"](k,row,i,rate,step,w,records,selection if TOP else full)
    ranks={}
    for slot in selection:
        ranks.setdefault(slot["node"],[]).append(str(slot["rank"]))
    for r in records:
        r["ranks"]=",".join(ranks.get(r["node"],["0"]))
    net=a.wire(row,i)
    delta=a.matrix_delta(k,row,i,parts)
    sched=a.schedule(net,[dict(p,target_ms=p["target_ms"]+delta[p["family"]])
                          if p["family"] in OPS[:2] else p for p in parts],"target")
    budget=sum(sched.get("part_"+op,0.) for op in OPS)
    saving=grouped=0.
    for r in records:
        part=parts[r["part_index"]]
        name=r["node"]
        old=r["baseline_us"]
        prev=r["applied_us"]
        bw=r["hbm_tib_s"]*2**40
        peak=r["peak_tops"]
        flops=r["cube_flops_per_call"]
        physical=flops/(peak*1e6) if peak else 0.
        vec=ratio=None
        hbm_physical=r["hbm_bytes_per_call"]*1e6/bw
        hbm_target=hbm_physical/hbm
        floor=max(physical/cube,hbm_target)
        reason="retain prior target with physical Cube bound"
        if part["section"]=="matrix":
            tile_eta=cube
            floor=max(floor,part["tiled_us"]/tile_eta,part["launch_floor_us"])
            reason="dtype peak, modeled tile padding and launch floor"
            if name not in ("HC","Indexer") or k[:3] not in REGRESSION:
                floor=max(floor,part["target_vec_us"]/1.5)
                if part["target_vec_us"]:
                    floor+=min(part["tiled_us"]/tile_eta,part["target_vec_us"]/1.5)/part["waves"]
                    reason+="; calibrated Vector and tile fill/drain"
        if k[:3] in REGRESSION and name in ("HC","Indexer"):
            vec,ratio=vector_floor(k[2],name,row)
            floor=max(floor,vec)
            if name=="Indexer":
                floor+=part["dispatch_ms"]*1000/part["calls"]
            reason="Vector work scaled from profile shape, 1.5× sensitivity; max overlapping floors"
        freeze=False
        tiled=0.
        if part["section"]=="attention" and not (k[:3] in REGRESSION and name=="Indexer"):
            vec=part["active_vector_ms"]*1000/part["calls"]/1.5
            fixed=part["dispatch_ms"]*1000/part["calls"]
            op=name.split("_")[-1]
            draft=part["family"]=="Draft"
            q=part["core_query"] if draft and rate is not None else row["query"]
            work=a.att.work(*k[:2],row["tp"],q,row["history"]+row["query"],
                            row["b"],rate is not None,op,draft,acceptance=row.get("acceptance",.75))
            tiled=work["mac_ms"]*1000/cube
            serial_bound=max(physical/cube,tiled,vec,hbm_target)+fixed
            floor=max(floor,serial_bound)
            reason="archive shape-calibrated Vector proxy and serial dispatch"
            if k[0]=="Q38" and k[1]=="A3":
                freeze=True
                reason="Q38 A3 attention counter provenance insufficient for independent Vector repricing"
        if k[:3] not in REGRESSION and r["host_bytes_per_call"]:
            freeze=True
            reason="auxiliary host transfer unresolved; retain archived composite"
        if k[:3] not in REGRESSION and name.endswith("HC") and not part.get("target_vec_us"):
            freeze=True
            reason="no shape-calibrated HC Vector term in archive"
        if name.split("_")[-1]=="GDN":
            freeze=True
            reason="retain GDN aggregate; unresolved split/commit attribution and overlap"
        physical_floor=max(physical,hbm_physical)
        vector_only=r["vector_class"].startswith("pure Vector")
        if vector_only:
            fixed=part.get("launch_ms",0)*1000/part["calls"]
            launch=fixed*(.5 if SENS=="S_launch_50" else 1.)
            variable=0. if SENS=="S_vec_free" else max(0.,old-fixed)/1.5
            floor=max(hbm_target,launch+variable,launch+part["floor_ms"]*1000/part["calls"])
            reason="pure Vector 1.5x on variable work; preserve launch, work and HBM90"
        proposal=floor if vector_only or peak else max(floor,old)
        if SENS=="S_unfreeze_gdn_attn" and (name.split("_")[-1]=="GDN" or
                (k[:2]==("Q38","A3") and part["section"]=="attention")):
            freeze=False
            floor=max(physical/cube,hbm_target,tiled)
            proposal=floor
        if freeze:
            target=max(old,physical_floor)
        else:
            target=max(physical_floor,min(old,proposal))
            if proposal>old:
                reason+="; engineering proposal exceeds baseline, retain baseline if physical"
        if peak:
            assert flops/(peak*1e6*target)<=1+1e-10
        gain=(old-target)*r["calls"]/1000
        saving+=gain
        if part["family"] in OPS:
            grouped+=gain
        audit.append(dict(r,eta=eta,roof90_us=max(physical/cube,hbm_target),
            cube90_us=physical/cube if peak else None,hbm90_us=hbm_target,model_frozen=freeze,calc_dtype=(("INT8 MMA / INT4 weight" if k[1]=="A3" else "MXFP8 MMA / MXFP4 weight")
            if part.get("bits")==8 and name.split("_")[-1] in OPS[:2] else
            ("INT8 MMA" if k[1]=="A3" else "MXFP8 MMA") if part.get("bits")==8 else "BF16" if part.get("bits")==16 else ""),
            local_m=part.get("rows"),local_k=part.get("k"),local_n=part.get("n"),
            attention_mac_us=tiled*cube, vector_launch_us=part.get("launch_ms",0)*1000/part["calls"], tiled_us_model=part.get("tiled_us"),launch_floor_us=part.get("launch_floor_us"),
            prior_mfu_pct=100*physical/prev if peak and prev else None,
            prior_mbu_pct=100*r["hbm_bytes_per_call"]*1e6/(bw*prev) if prev else None,
            limiting_bw_TB_s=bw/1e12,isolated_savings_us=gain*1000,
            tail_ratio=net["tail_ratio"],corrected_us=target,corrected_step_us=target*r["calls"],
            historical_step_us=old*r["calls"],prior_step_us=prev*r["calls"] if prev else None,
            physical_cube_us=physical,physical_hbm_us=hbm_physical,engineering_floor_us=floor,engineering_proposal_us=proposal,
            corrected_floor_us=(physical_floor if freeze or proposal>old else floor),vector_floor_us=vec,
            profile_work_ratio=ratio,corrected_mfu_pct=100*physical/target if peak else None,
            corrected_mbu_pct=100*r["hbm_bytes_per_call"]*1e6/(bw*target),restriction=reason))
    cap=net["ep_ms"]*net["observed_ep_overlap"]
    overlap=min(cap,budget)-min(cap,budget-grouped) if net["agrs_ms"] is None else 0.
    communication_delta=0.
    if COMM!=1:
        link=a.comm._link
        def scaled_link(hw,group):
            peak,bw,latency,launch=link(hw,group)
            return peak,bw*COMM,latency,launch
        with patch.object(a.comm,"_link",scaled_link):
            scaled=a.wire(row,i)
            communication_delta=a.stage(k,row,i)["fused"]-base
        if net["pp_bytes"]:
            pp_bw=link(k[1],k[4]*k[6])[1]
            communication_delta+=net["pp_bytes"]/pp_bw*(1/COMM-1)
        if net["agrs_ms"] is None:
            cap=scaled["ep_ms"]*scaled["observed_ep_overlap"]
            overlap=min(cap,budget)-min(cap,budget-grouped)
    result=base+communication_delta-saving*(1+net["tail_ratio"])+overlap
    assert result>0
    for rec in audit[-len(records):] if records else ():
        rec.update(communication_delta_ms=communication_delta,stage_exposed_ep_loss_ms=overlap,stage_saving_ms=saving,
                   stage_tail_saving_ms=saving*net["tail_ratio"])
    return base,raw,ideal,result



from statistics import fmean
from functools import lru_cache

MATRIX=dict(B0=(.85,.8,1), B1=(.8,.75,1), B2=(.8,.75,1),
            E1=(.95,.75,1), E2=(.8,.85,1), E3=(.95,.85,1),
            E4=(.95,.85,.8), U1=(1,1,.8))
MATRIX.update({x:MATRIX["E4"] for x in ("S_vec_free","S_launch_50","S_unfreeze_gdn_attn")})
HIST=E2E/"issue15-full20"
budget=lru_cache(None)(budget)


def efficiency(records,local):
    result=[]
    for constraint in ("loose","vector_1_5x"):
        for metric in ("mfu","mbu"):
            by=defaultdict(lambda:[0.,0.,0.])
            for r in records:
                w=r["weight"]*r["calls"]
                if local is not None:
                    w*=max(0,1-abs(local-r["b"]))
                work=r["physical_cube_us" if metric=="mfu" else "physical_hbm_us"]
                if not w or not work:
                    continue
                clock=max(r["physical_cube_us"],r["physical_hbm_us"],
                          r["attention_mac_us"],r["tiled_us_model"] or 0)
                if constraint=="vector_1_5x" and r["vector_class"].startswith("pure Vector"):
                    fixed=r["vector_launch_us"]
                    clock=max(clock,fixed+max(0,r["baseline_us"]-fixed)/1.5)
                v=by[r["node"]]
                v[0]+=w*work/clock
                v[1]+=w
                v[2]+=w*clock
            result.append(dict(constraint=constraint,metric=metric,nodes=len(by),
                equal_node=100*fmean(v[0]/v[1] for v in by.values()),
                call_weighted=100*sum(v[0] for v in by.values())/sum(v[1] for v in by.values()),
                time_weighted=
                100*sum_work(records,local,metric)/sum(v[2] for v in by.values())))
    return result


def sum_work(records,local,metric):
    field="physical_cube_us" if metric=="mfu" else "physical_hbm_us"
    return sum(r[field]*r["calls"]*r["weight"]*
               (1 if local is None else max(0,1-abs(local-r["b"]))) for r in records)


def run(prior):
    global CUBE,HBM,COMM,TOP,SENS
    old=runpy.run_path(str(HIST/"run.py"))
    selected=prior["select"](read(E2E/"data/top16.csv"))
    published=read(HIST/"eta85/service.csv")
    service, attribution, upper, checks=[],[],[],[]
    before=a.bridge.check_io()
    for case in CASES:
        cid="-".join(case)
        d=case[2].startswith("D")
        source=(ds.d_sources() if d else ds.p_sources())[case]
        ref=a.engine.anchor(case)
        keys=sorted(k for k in ds.graphs() if k[:3]==case)
        modes=(("actual",source["rate"]),("fixed75",.75)) if d else (("both",None),)
        for mode,rate in modes:
            stages={}
            local=min(ds.memory(ref)["memory_dp"],max(1.,source["active"]/ref[5])) if d else None
            for tag,(CUBE,HBM,COMM) in MATRIX.items():
                TOP=tag=="B1"
                SENS=tag
                grids={}
                raw=[]
                anchor_records=[]
                max_gap=max_violation=0.
                for k in keys:
                    groups=([(r,w,0) for r,w in a.gpu.shapes(k,b)]
                            for b in range(1,ds.memory(k)["memory_dp"]+1)) if d else (
                            [(r,1,i)] for r in ds.p_groups(k)[0] for i in range(k[4]))
                    times=[]
                    fn=old["corrected"] if tag=="B0" else corrected
                    for step,group in enumerate(groups,1):
                        total=unfused=0.
                        for r,w,i in group:
                            audit=[]
                            values=fn(k,dict(r,acceptance=rate) if d else r,i,rate,step,w,
                                      prior,selected[case],audit,CUBE)
                            total+=w*values[3]
                            unfused+=w*values[1]
                            if audit:
                                ledger=audit[0]
                                saved=sum(x["isolated_savings_us"] for x in audit)/1000
                                expected=(values[0]+ledger.get("communication_delta_ms",0.)
                                          -saved*(1+ledger["tail_ratio"])+ledger["stage_exposed_ep_loss_ms"])
                                max_gap=max(max_gap,abs(expected/values[3]-1))
                            for x in audit:
                                floor=x["corrected_floor_us"]
                                if tag!="B0":
                                    floor=max(floor,x["attention_mac_us"])
                                max_violation=max(max_violation,1-x["corrected_us"]/floor if floor else 0)
                            if k==ref and tag=="U1":
                                anchor_records.extend(audit)
                        times.append(total)
                        if k==ref:
                            raw.append(unfused)
                    grids[k]=times
                if tag=="B0" and mode!="fixed75":
                    anchor_raw=raw
                    fit=paired.fit_decode(case,raw) if d else None
                if tag=="U1":
                    upper.extend(dict(case=cid,mode=mode,**v) for v in efficiency(anchor_records,local))
                orig=grids[ref]
                if d:
                    stage=paired.interpolate(orig,local)
                    sat=max(1000*b*ref[5]*(1+ds.MTPS[case[1]]*rate)/t/ds.CARDS[case[0]]
                            for b,t in enumerate(orig,1))
                else:
                    stage=max(sum(orig[i::ref[4]]) for i in range(ref[4]))
                    sat=1000*source["tokens_per_req"]*ref[5]/stage/ds.CARDS[case[0]]
                stages[tag]=stage
                all_options=[]
                historical=[]
                f0=f2=None
                for k,grid in grids.items():
                    if d:
                        curve=paired.curve(k,grid,rate,fit)
                        cap=budget(k)
                        eligible=[r for r in curve if (
                            r["active"]/k[5]<=cap["effective_default_local"] if case[0]=="Q38"
                            else bound(k,r)<=cap["effective_default_local"])]
                        legal=paired.pick(eligible)
                        if tag=="B0":
                            historical.append((k,paired.pick(curve)))
                        if k==ref:
                            f0=paired.pick(curve,source["clients"])
                            f2=legal
                    else:
                        legal=paired.prefill(k,grid,anchor_raw) if min(r["left_gib"] for r in ds.p_groups(k)[0])>=0 else None
                        if tag=="B0":
                            historical.append((k,legal))
                        if k==ref:
                            f0=paired.prefill(k,grid,anchor_raw,True)
                            f2=legal
                    if legal and legal["ms"] is not None and legal["ms"]<ds.GATES[case[2]]:
                        all_options.append((k,legal))
                f3=max(all_options,key=lambda kv:kv[1]["tps"],default=(None,None))
                replay_err=0.
                if tag=="B0":
                    for comparison,(k,v) in (
                        ("fixed_original",(ref,f0)),
                        ("researched",max((p for p in historical if p[1] and p[1]["ms"] is not None and p[1]["ms"]<ds.GATES[case[2]]),
                                          key=lambda kv:kv[1]["tps"]))):
                        target,=[p for p in published if tuple(p[x] for x in ("model","hw","case"))==case
                                 and p["mode"]==mode and p["comparison"]==comparison and p["scenario"]=="corrected"]
                        assert a.gpu.layout(k)==target["layout"], (cid,mode,comparison)
                        replay_err=max(replay_err,abs(v["ms"]/float(target["mean_ms"])-1),
                                       abs(v["tps"]/float(target["tps"])-1))
                checks.append(dict(case=cid,mode=mode,tag=tag,replay_error=replay_err,
                                   closure=max_gap,physical_violation=max_violation))
                for scope,(k,v) in dict(F0=(ref,f0),F1=(ref,dict(tps=sat,ms=stage)),F2=(ref,f2),F3=f3).items():
                    service.append(dict(case=cid,mode=mode,tag=tag,scope=scope,
                        cube=CUBE,hbm=HBM,comm_bandwidth=COMM,rate=rate,
                        layout=a.gpu.layout(k) if k else None,
                        tps_per_card=v["tps"] if v else None,ms=v["ms"] if v else None,
                        load=v.get("pressure") if v else None,
                        note=("均值满足，峰值未知" if v else "无可行点") if d and case[0]=="Q38" and scope in ("F2","F3") else "",
                        hypothesis=tag.startswith("S_")))
                print(cid,mode,tag,"stage_ms",stage,flush=True)
            b,e1,e2,e3,e4=(stages[x] for x in ("B2","E1","E2","E3","E4"))
            attribution.append(dict(case=cid,mode=mode,**stages,
                delta_cube=e1-b,delta_hbm=e2-b,delta_interaction=e3-e1-e2+b,delta_comm=e4-e3))
    assert before==a.bridge.check_io()
    for name,rows in dict(summary_f0_f3=service,stage_attribution=attribution,
                          physical_upper_fixed=upper,checks=checks).items():
        ds.write(HERE,name,rows)


if __name__=="__main__":
    print(sys.version,flush=True)
    with tempfile.TemporaryDirectory() as temp:
        run(legacy(Path(temp)))
