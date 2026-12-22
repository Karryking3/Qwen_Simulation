"""Only selected Top16 identities participate in the ideal service scenario."""
import sys
from pathlib import Path
from collections import Counter

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
# Load the prior scenario as a library using an unambiguous module name.
import importlib.util
spec=importlib.util.spec_from_file_location("issue12_standard",HERE.parent/"run.py")
standard=importlib.util.module_from_spec(spec)
spec.loader.exec_module(standard)
a,ds,paired=standard.a,standard.ds,standard.paired
ROOT,REPO,HW=standard.ROOT,standard.REPO,standard.HW
read,hashlib,json=standard.read,standard.hashlib,standard.json
from unittest.mock import patch


def identity(r):
    pos,op=r["position"],r["op_type"]
    if op=="TextGatedResidual": return "HC"
    if op=="MoeInitRoutingV3": return "aux_local_dispatch"
    if op=="GenericBlockSparseAttention": return "QSA"
    if pos=="IndexScore": return "Indexer"
    if pos=="RoutedSwiGLU": return ""
    return pos


def select(profiles):
    selection={}
    for c in a.CASES:
        rows=[r for r in profiles if (r["model"],r["hw"],r["case"])==c]
        profile_rows={int(r["rank"]):dict(model=c[0],hw=c[1],case=c[2],rank=int(r["rank"]),
            node=identity(r),profiling_name=r["op_type"],shape=r["shape"],
            sample_us=r["actual_us"],scope=r["position"],module=r["module"],calls=r["calls"],source=r["source"],
            ranking="historical profiling") for r in rows if r["actual_us"]}
        if len(profile_rows)==16:
            selection[c]=list(profile_rows.values())
            continue
        k=a.engine.anchor(c)
        workload=Counter()
        if c[2][0]=="D":
            b=min(ds.memory(k)["memory_dp"],max(1,round(ds.d_sources()[c]["active"]/k[5])))
            groups=[(dict(r,acceptance=ds.d_sources()[c]["rate"]),w,0) for r,w in a.gpu.shapes(k,b)]
        else:
            groups=[(r,1,i) for r in ds.p_groups(k)[0] for i in range(k[4])]
        for row,w,i in groups:
            parts=a.gpu.operators(row,i)
            for p in parts:
                delta=a.matrix_delta(k,row,i,[p])
                workload[p["name"]]+=w*(p["target_ms"]+sum(delta.values()))
        assert len(workload)>=16
        historical_nodes={r["node"] for r in profile_rows.values()}
        ranked=iter((j,node,ms) for j,(node,ms) in enumerate(
            sorted(workload.items(),key=lambda x:(-x[1],x[0])),1) if node not in historical_nodes)
        selection[c]=[]
        for j in range(1,17):
            if j in profile_rows:
                selection[c].append(profile_rows[j])
                continue
            pos,node,ms=next(ranked)
            selection[c].append(dict(model=c[0],hw=c[1],case=c[2],rank=j,node=node,
                ranking="independent model ranking",source="4.12 original layout operator costs",
                model_rank=pos,ranking_weighted_ms=ms,ranking_layout=a.gpu.layout(k)))
    return selection


def stage(k,row,i,rate,step,w,audit,selected):
    baseline=a.stage(k,row,i)
    parts=a.gpu.operators(row,i)
    net=a.wire(row,i)
    delta=a.matrix_delta(k,row,i,parts)
    adjusted=[dict(p,target_ms=p["target_ms"]+delta[p["family"]])
              if p["family"] in ("GMM1","GMM2") else p for p in parts]
    sched=a.schedule(net,adjusted,"target")
    budget=sum(sched.get("part_"+f,0.) for f in ("GMM1","GMM2","Shared"))
    bw=HW[k[1]][3]
    saves=[0.,0.]
    overlaps=[0.,0.]
    for index,p in enumerate(parts):
        name=p["name"]
        matches=[r for r in selected if r["node"]==name]
        if not matches: continue
        n=p["calls"]
        first,end=row["stage_layers"][i]
        if name=="HC":
            n-=int(i==k[4]-1)
            assert n==2*(end-first)
            layer_types=a.roof.config(k[0])["layer_types"]
            owned={}
            for r in matches:
                scope=r.get("scope","")
                role=scope.split(" / ")[0] if " / " in scope else r.get("module","")
                ids=({int(v) for v in scope.split(" / layers ")[1].split(",")}
                     if " / layers " in scope else set(range(first,end)))
                calls={(layer,sub) for layer in range(first,end) if layer in ids
                       for sub in (0,1) if not role or
                       (role=="MoE" and sub==1) or
                       (sub==0 and role==("QSA" if layer_types[layer]=="full_attention" else "GDN"))}
                if calls:
                    owned[r["rank"]]=calls
            # Disjoint role/layer subsets share one matrix price.
            chosen=set().union(*owned.values())
            assert len(chosen)<=n
            if len(owned)>1:
                assert len(chosen)==sum(map(len,owned.values()))
            n=len(chosen)
            matches=[r for r in matches if r["rank"] in owned]
        else:
            assert len(matches)==1, (k,name,matches)
            scope=matches[0].get("scope","")
            if " / layers " in scope:
                assert name in ("QSA","aux_local_dispatch")
                ids={int(v) for v in scope.split(" / layers ")[1].split(",")}
                n=sum(first<=layer<end for layer in ids)
                assert n<=p["calls"]
        if not n: continue
        p0=p
        op=name.split("_")[-1]
        draft=p["family"]=="Draft"
        if p["section"]=="attention" and op=="QSA":
            with patch.object(a.att,"sparse_tiles",a.stress.no_reuse):
                p0=a.att.estimate(row,op,p["calls"],draft,p["core_query"])
        before=p0["target_ms"]*1000/p["calls"]
        if p["section"]=="matrix" and op in a.OPS:
            before*=a.scale(k[:3],op,p["rows"])
        if name=="GDN" and k[:2]==("Q38","A5") and rate is None:
            before=1000*a.gdn_pair(*k[:3],row["tp"],row["query"],row["history"]+row["query"])[0]
        flops,traffic=p0["flops"]/p["calls"],p0["hbm_bytes"]/p["calls"]
        mem=traffic*1e6/(.8*bw*2**40) if traffic else None
        peak=None
        vector="mixed or Cube"
        cube=None
        mixed_vector_us=0.
        logical_cube=0.
        vector_ops=0.
        effective_peak=None
        host_bytes=p.get("host_bytes",0.)/p["calls"]
        eng=None
        reason="graph-identity same-case shape transfer; simulated ideal"
        if p["section"]=="matrix":
            peak=HW[k[1]][0 if p["bits"]==8 else 1]
            logical_cube=flops
            effective_peak=peak
            cube=p["compute_us"]/.75
            ec=p["target_cube_us"] if rate is not None else p["tiled_us"]/.75
            ev=p["target_vec_us"]
            eng=max(mem or 0.,p["floor_us"],p["launch_floor_us"],max(ec,ev)+min(ec,ev)/p["waves"])
        elif p["section"]=="attention":
            q=p["core_query"] if draft and rate is not None else row["query"]
            ctx=patch.object(a.att,"sparse_tiles",a.stress.no_reuse) if op=="QSA" else patch.object(a.att,"sparse_tiles",a.att.sparse_tiles)
            with ctx:
                work=a.att.work(*k[:2],row["tp"],q,row["history"]+row["query"],
                                row["b"],rate is not None,op,draft,acceptance=row.get("acceptance",.75))
            peak=work["issued"]/(work["mac_ms"]*1e9) if work["mac_ms"] else None
            logical_cube=work["flops"]-work["vec_ms"]*HW[k[1]][2]*1e9
            vector_ops=max(0.,work["flops"]-logical_cube)
            cube=(logical_cube/(peak*1e6)+work["vec_ms"]*1000)/.75 if peak else None
            effective_peak=flops/(cube*.75*1e6) if cube else None
            mixed_vector_us=work["vec_ms"]*1000
            eng=max((mem or 0.),p0["target_ms"]*1000/p["calls"])
            reason+="; P compute term sums Cube and mixed-vector peak time at 75%; engineering retains calibrated pipe"
        else:
            kernels=set(p["kernels"].split("+"))
            # Terms use only the FP32 Vector peak in auxiliary49._floor.
            # The extraction table identifies the matching profile names.
            vector_terms={"Dispatch","Topk","Combine","PleGate","HCCombine","Quant",
                "Pack","Union","DecodeRows","GateNorm","GdnPrep","AB","Merge",
                "QKV","Conv","PleConv","PleCommit","Ngram","IndexNorm","IndexQuant",
                "Compress","Position","IndexStore","Restore","Scatter","Store","Sigmoid",
                "RMS","Sample","LogitStats","Reject","Argmax"}
            vector_ops=flops
            if kernels <= vector_terms and not host_bytes:
                vector="pure Vector: auxiliary49 work terms (no Cube or host)"
                fixed=p["launch_ms"]*1000/p["calls"]
                eng=max(fixed+max(0.,before-fixed)/1.5,
                        fixed+p["floor_ms"]*1000/p["calls"])
                reason="archived auxiliary Vector/transfer terms and extract_aux49 profile aliases"
            elif kernels <= vector_terms | {"Lookup"} and host_bytes:
                vector="mixed Vector+host"
                effective_peak=HW[k[1]][2]
                cube=flops/(effective_peak*.75*1e6)
                eng=before
                reason="Lookup host bytes separate; ideal prices device bytes and Vector work only; engineering retains host path"
            else:
                vector="unresolved auxiliary class"
        if vector.startswith("pure Vector"):
            ideal=before/1.5
        elif rate is not None:
            ideal=mem
        elif mem is not None and cube is not None:
            ideal=max(mem,cube)
        elif mem is not None and not flops:
            ideal=mem
        else:
            ideal=None
        if ideal is None:
            reason="insufficient P Cube identity or work/traffic"
        # Draft HC includes a distinct mixer; do not charge it twice.
        if name.endswith("_HC"):
            n=n//3*2
        times=[min(before,t) if t is not None else before for t in (ideal,eng)]
        for j,t in enumerate(times):
            gain=(before-t)*n/1000
            saves[j]+=gain
            if p["family"] in ("GMM1","GMM2","Shared"):
                overlaps[j]+=gain
        mf0,mb0=standard.utilization(logical_cube,traffic,peak,bw,before)
        mf1,mb1=standard.utilization(logical_cube,traffic,peak,bw,times[0])
        mf_eff0,_=standard.utilization(flops,0,effective_peak,bw,before)
        mf_eff1,_=standard.utilization(flops,0,effective_peak,bw,times[0])
        audit.append(dict(**ds.fields(k),layout=a.gpu.layout(k),rate=rate,step=step,stage=i,
            query=row["query"],history=row["history"],b=row["b"],weight=w,part_index=index,node=name,
            ranks=",".join(str(r["rank"]) for r in matches),ranking=matches[0]["ranking"],calls=n,
            baseline_us=before,hbm80_us=mem,cube75_us=cube,mixed_vector_physical_us=mixed_vector_us,ideal_us=ideal,applied_us=times[0] if ideal is not None else None,
            engineering_us=eng,engineering_applied_us=times[1] if eng is not None else None,
            flops_per_call=flops,cube_flops_per_call=logical_cube,vector_ops_per_call=vector_ops,
            hbm_bytes_per_call=traffic,host_bytes_per_call=host_bytes,peak_tops=peak,
            effective_peak_tops=effective_peak,hbm_tib_s=bw,
            historical_effective_util_pct=mf_eff0,applied_effective_util_pct=mf_eff1 if ideal is not None else None,
            historical_mfu_pct=mf0,historical_mbu_pct=mb0,applied_mfu_pct=mf1 if ideal is not None else None,
            applied_mbu_pct=mb1 if ideal is not None else None,vector_class=vector,reason=reason))
    cap=net["ep_ms"]*net["observed_ep_overlap"]
    out=[]
    for gain,gmm in zip(saves,overlaps):
        loss=min(cap,budget)-min(cap,budget-gmm) if net["agrs_ms"] is None else 0.
        value=baseline["fused"]-gain*(1+net["tail_ratio"])+loss
        assert 0<value<=baseline["fused"]+1e-8
        out.append(value)
    return baseline["fused"],baseline["unfused"],*out

def main():
    old = a.bridge.check_io()
    a.bridge.targets()
    historical = {(r["model"],r["hw"],r["case"],r["mode"]):r
                  for r in read(ROOT/"results/summary.csv")}
    profiles = read(REPO/"E2E-Top16/data/top16.csv")
    vector = {(r["model"],r["hw"],r["case"]):dict(r,node="aux_local_dispatch",transfer_basis="")
              for r in profiles if r["op_type"]=="MoeInitRoutingV3" and r["actual_us"]
              and (r["hw"],r["case"],r["rank"]) in (("A3","P2","4"),("A5","P2","10"),("A5","D2","7"))}
    # Restore names by case and logical position without changing graph selection.
    names = {(r["case_id"], r["position"]): r["op_type"]
             for r in read(REPO/"E2E-Top16/standard/data/profiling_names.csv")}
    for row in profiles:
        key = ("-".join(row[k] for k in ("model", "hw", "case")), row["position"])
        if row["op_type"] == "缺原名" and key in names:
            row["op_type"] = names[key]
    selection = select(profiles)
    # Apply shared display names after selection. Never change a measured Type.
    aliases = read(REPO/"E2E-Top16/standard/data/shared_operator_names.csv")
    for (_, hw, case), records in selection.items():
        for record in records:
            if record["ranking"] != "independent model ranking":
                continue
            matches = [r["operator"] for r in aliases if r["node"] == record["node"]
                       and r["hardware"] in ("*", hw) and r["phase"] in ("*", case[0])]
            if len(matches) != 1:
                raise ValueError((hw, case, record["node"], matches))
            record["profiling_name"] = matches[0]
    service,candidates,audit = [],[],[]
    for c in a.CASES:
        print(*c,flush=True)
        d=c[2][0]=="D"
        actual=ds.d_sources()[c]["rate"] if d else None
        ref=a.engine.anchor(c)
        grids={}
        for rate in dict.fromkeys((actual,.75 if d else None)):
            for k in sorted(k for k in ds.graphs() if k[:3]==c):
                groups = ([(r,w,0) for r,w in a.gpu.shapes(k,b)]
                          for b in range(1,ds.memory(k)["memory_dp"]+1)) if d else (
                          [(r,1,i)] for r in ds.p_groups(k)[0] for i in range(k[4]))
                times=[]
                for step,group in enumerate(groups,1):
                    values=[(stage(k,dict(r,acceptance=rate) if d else r,i,rate,step,w,audit,selection[c]),w)
                            for r,w,i in group]
                    times.append([sum(v[j]*w for v,w in values) for j in range(4)])
                grids[k,rate]=list(zip(*times))
        raw=grids[ref,actual][1]
        fit=paired.fit_decode(c,raw) if d else None
        for mode,rate in (("actual",actual),("fixed75",.75 if d else None)):
            points=[]
            for (k,r),times in grids.items():
                if r!=rate: continue
                for name,j in (("baseline412",0),("top16_ideal",2),("top16_engineering",3)):
                    point=paired.pick(paired.curve(k,times[j],rate,fit)) if d else (
                        paired.prefill(k,times[j],raw) if min(x["left_gib"] for x in ds.p_groups(k)[0])>=0 else None)
                    points.append(a.point(k,name,mode,rate,point))
            winners=a.winners(points)
            base=winners[mode,"baseline412"]
            expected=historical[(*c,mode if d else "both")]
            a.bridge.close(base["tps"],expected["limit"],1e-4)
            assert base["layout"]==expected["limit_layout"]
            new=winners[mode,"top16_ideal"]
            constrained=winners[mode,"top16_engineering"]
            assert new["mean_ms"]<new["gate_ms"]
            assert new["memory_margin_at_cap_gib" if d else "margin_gib"]>=-1e-8
            service.append(dict(**new,historical_tps=expected["measured"], baseline_tps=base["tps"],
                                baseline_layout=base["layout"], gain_pct=100*(new["tps"]/base["tps"]-1),
                                engineering_tps=constrained["tps"], engineering_layout=constrained["layout"],
                                selected_tps=max(base["tps"],new["tps"]),
                                selected_scenario="top16_ideal" if new["tps"]>base["tps"] else "baseline412"))
            candidates.extend(points)
    assert len(profiles)==320 and len(service)==40 and old==a.bridge.check_io()
    assert all(len(rows)==16 for rows in selection.values())
    out=HERE/"data"
    out.mkdir()
    for n,r in dict(service=service,candidates=candidates,graph_audit=audit,top16_selection=[r for group in selection.values() for r in group]).items():
        ds.write(out,n,r)
    (out/"manifest.json").write_text(json.dumps(dict(python=sys.version,archive=old,
        files={str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest()
               for p in [Path(__file__).resolve(),*sorted(out.glob("*.csv"))]}),indent=2)+"\n")


if __name__=="__main__":
    main()
