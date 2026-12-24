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
    base,raw,ideal,_=prior["stage"](k,row,i,rate,step,w,records,full)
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
            floor=max(hbm_target,fixed+max(0.,old-fixed)/1.5,
                      fixed+part["floor_ms"]*1000/part["calls"])
            reason="pure Vector 1.5x on variable work; preserve launch, work and HBM90"
        proposal=floor if vector_only or peak else max(floor,old)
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
            tiled_us_model=part.get("tiled_us"),launch_floor_us=part.get("launch_floor_us"),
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



def evaluate(case, prior, selection, eta, out, summary):
    d=case[2].startswith("D")
    source=(ds.d_sources() if d else ds.p_sources())[case]
    actual=source["rate"] if d else None
    ref=a.engine.anchor(case)
    keys=sorted(k for k in ds.graphs() if k[:3]==case)
    screens=[]
    archive={(x["model"],x["hw"],x["case"],x["mode"]):x for x in read(ROOT/"results/summary.csv")}
    for label,rate in (("actual",actual),("fixed75",.75)) if d else (("both",None),):
        records=[]
        grids={}
        for k in keys:
            if d:
                groups=([(r,w,0) for r,w in a.gpu.shapes(k,b)]
                        for b in range(1,ds.memory(k)["memory_dp"]+1))
            else:
                groups=([(r,1,i)] for r in ds.p_groups(k)[0] for i in range(k[4]))
            times=[]
            for step,group in enumerate(groups,1):
                values=[(corrected(k,dict(r,acceptance=rate) if d else r,i,rate,step,w,
                                   prior,selection,records,eta),w) for r,w,i in group]
                times.append(tuple(sum(v[j]*w for v,w in values) for j in range(4)))
            grids[k]=tuple(zip(*times))
        if label!="fixed75":
            raw=grids[ref][1]
            fit=paired.fit_decode(case,raw) if d else None
        result=[]
        for k,grid in grids.items():
            for scenario,j in (("baseline412",0),("corrected",3)):
                if d:
                    curve=paired.curve(k,grid[j],rate,fit)
                    best=paired.pick(curve)
                    cap=budget(k)
                    screened=[p for p in curve if bound(k,p)<=cap["kv_capacity_local"]]
                    default=[p for p in screened if bound(k,p)<=cap["effective_default_local"]]
                    options=[("researched",best),("researched_kv",paired.pick(screened)),
                             ("researched_default_dispatch",paired.pick(default))]
                    if case[0]=="Q38":
                        mean_ok=[p for p in curve if p["active"]/k[5]<=cap["effective_default_local"]]
                        options.append(("researched_default_mean",paired.pick(mean_ok)))
                    if k==ref:
                        options.append(("fixed_original",paired.pick(curve,source["clients"])))
                    slo_ok=sum(p["tpot"]<20-1e-8 for p in curve)
                    screens.append(dict(**ds.fields(k),layout=a.gpu.layout(k),mode=label,scenario=scenario,
                        candidates=len(curve),rejected_kv=len(curve)-len(screened),
                        rejected_dispatch=len(screened)-len(default),slo_pass_unfiltered=slo_ok,
                        default_slo_pass=sum(p["tpot"]<20-1e-8 for p in default)))
                else:
                    mem=min(r["left_gib"] for r in ds.p_groups(k)[0])
                    options=[("researched",paired.prefill(k,grid[j],raw) if mem>=0 else None)]
                    if k==ref:
                        options.append(("fixed_original",paired.prefill(k,grid[j],raw,True)))
                for scope,value in options:
                    point=a.point(k,scenario,label,rate,value)
                    if value and scope=="fixed_original":
                        point.update(tps=value["tps"],mean_ms=value["ms"],clients=source["clients"])
                        if d:
                            point.update(peak=value["peak"],avg_decode=value["active"],ttft_ms=value["ttft_ms"])
                    memory=ds.memory(k) if d else {}
                    capacity=budget(k) if d else {}
                    upper=bound(k,{"peak":value["peak"],"clients":value["pressure"]}) if d and value else None
                    kv_ok=(upper<=capacity["kv_capacity_local"]) if upper is not None else None
                    if d and scope in ("researched_kv","researched_default_dispatch") and value:
                        assert kv_ok
                    point.update(kv_capacity_local=capacity.get("kv_capacity_local"),
                                 kv_capacity_group=capacity.get("kv_capacity_group"),
                                 local_peak_or_upper=upper,kv_bound_pass=kv_ok,
                                 kv_local_slots_left=capacity["kv_capacity_local"]-upper if upper is not None else None,
                                 kv_pool_bytes=capacity.get("usable_pool_bytes"),
                                 modeled_graph_net_pool_bytes=capacity.get("modeled_graph_net_pool_bytes"),
                                 kv_bytes_per_sequence=capacity.get("bytes_per_sequence"))
                    if upper is not None and capacity["usable_pool_bytes"] is not None:
                        point["kv_pool_margin_bytes"]=capacity["usable_pool_bytes"]-upper*capacity["bytes_per_sequence"]
                    result.append(dict(eta=eta,comparison=scope,dispatch_policy_local=memory.get("dispatch_dp"),
                        memory_capacity_local=memory.get("memory_dp"),effective_capacity_local=capacity.get("effective_default_local"),
                        capacity_evidence=("trace ceil(global/DP) in archived balanced dispatch model" if case[0]=="Q4" else "all clients bound one DP; actual peak unknown")
                        if d and scope=="researched_default_dispatch"
                        else "mean bound; instantaneous peak unknown" if scope=="researched_default_mean"
                        else None,**point))
        winners=[]
        for scope in dict.fromkeys(r["comparison"] for r in result):
            eligible=[r for r in result if r["comparison"]==scope and
                      (scope=="fixed_original" or r["passed"])]
            winners.extend(a.winners(eligible).values() if scope!="fixed_original" else eligible)
        official=archive[(*case,label)]
        base=next(r for r in winners if r["scenario"]=="baseline412" and r["comparison"]=="researched")
        a.bridge.close(base["tps"],official["limit"],1e-4)
        assert base["layout"]==official["limit_layout"]
        for p in winners:
            p.update(historical_tps=float(official["measured"]),historical_ms=float(official["measured_ms"]))
        for p in winners:
            matching=next((q for q in winners if q["comparison"]==p["comparison"] and
                           q["scenario"]=="baseline412"),None)
            if matching and matching.get("tps") and p.get("tps"):
                p["gain_pct"]=100*(p["tps"]/matching["tps"]-1)
        summary.extend(winners)
        sub=out/("-".join(case)+"-"+label)
        sub.mkdir()
        ds.write(sub,"operators",[r for r in records if r["layout"]==a.gpu.layout(ref)])
        ds.write(sub,"candidates",result)
        if d:
            ds.write(sub,"kv_budget",[budget(k) for k in keys])
            ds.write(sub,"search_rejections",[r for r in screens if r["mode"]==label])
        picked={}
        layout=a.gpu.layout(ref)
        anchored=[r for r in records if r["layout"]==layout]
        rep_b=ds.memory(ref)["memory_dp"] if d else 1
        eligible=[r for r in anchored if r["b"]==rep_b]
        if d:
            # Hold batch, query and history constant for all D representative rows.
            geometry=max((r["history"],r["query"]) for r in eligible)
            eligible=[r for r in eligible if (r["history"],r["query"])==geometry]
        names={(r["case_id"],r["position"]):r["op_type"] for r in
               read(E2E/"standard/data/profiling_names.csv")}
        charged=set()
        for r in eligible:
            for rank in map(int,r["ranks"].split(",")):
                v=picked.get(rank)
                if v is None or r["historical_step_us"]>v["historical_step_us"]:
                    picked[rank]=r
        top=[]
        for slot in selection:
            is_model=slot["ranking"]=="independent model ranking"
            actual_name=slot.get("profiling_name")
            if actual_name in ("缺原名","",None) and not is_model:
                actual_name=names.get(("-".join(case),slot.get("scope")),actual_name)
            model_name=slot["node"] if is_model else None
            source_fields=dict(rank=slot["rank"],profiling_name=actual_name,model_operator_name=model_name,
                               display_name=model_name or actual_name,
                               name_kind="模型" if is_model else "实测",rep_B=rep_b,
                               profiling_shape=slot.get("shape"),sample_us=slot.get("sample_us"),
                               profiling_source=slot["source"])
            rec=picked.get(slot["rank"])
            if rec:
                charge_id=(rec["node"],rec["stage"],rec["step"],rec["part_index"])
                charge=charge_id not in charged
                charged.add(charge_id)
                top.append(dict(rec,**source_fields,charge_once=charge,
                                charge_calls=rec["calls"] if charge else 0,
                                charge_saved_us=rec["isolated_savings_us"] if charge else 0.,
                                representative_basis="original layout, fixed local B; shared HC uses one charge"))
            else:
                top.append(dict(**source_fields,node=slot["node"],ranking=slot["ranking"],
                                restriction="no graph identity on original layout"))
        assert len(top)==16
        ds.write(sub,"top16",top)
        print("verified",*case,label,"eta",eta,"operators",len(records),"services",len(winners),flush=True)


def run(out,temp,eta):
    before=a.bridge.check_io()
    prior=legacy(temp)
    selected=prior["select"](read(E2E/"data/top16.csv"))
    out.mkdir()
    summary=[]
    for case in CASES:
        evaluate(case,prior,selected[case],eta,out,summary)
    assert before==a.bridge.check_io()
    ds.write(out,"service",summary)
    (out/"manifest.json").write_text(json.dumps(dict(python=sys.version,eta=eta,communication=COMM,boundary=BOUNDARY,archive=before,
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        results={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in sorted(out.rglob("*.csv"))}),indent=2)+"\n")


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--eta",type=float,choices=(.95,),default=.95)
    cli.add_argument("--comm",type=float,choices=(.8,1.),required=True)
    cli.add_argument("--boundary",action="store_true")
    args=cli.parse_args()
    COMM=args.comm
    BOUNDARY=args.boundary
    with tempfile.TemporaryDirectory() as tmp:
        run(args.out,Path(tmp),args.eta)
