"""Issue 15 regression. Calibrated service values are model estimates."""
import argparse
import hashlib
import json
from pathlib import Path
from collections import defaultdict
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
CASES=(("Q4","A3","P1"),("Q4","A3","D1"))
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
    records=[]
    base,raw,ideal,_=prior["stage"](k,row,i,rate,step,w,records,selection)
    parts=a.gpu.operators(row,i)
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
        floor=physical/eta
        reason="retain prior target with physical Cube bound"
        if part["section"]=="matrix":
            floor=max(floor,part["tiled_us"]/eta,part["launch_floor_us"])
            reason="dtype peak, actual tile padding and launch floor"
        if name in ("HC","Indexer"):
            vec,ratio=vector_floor(k[2],name,row)
            floor=max(floor,vec)
            if name=="Indexer":
                floor+=part["dispatch_ms"]*1000/part["calls"]
            reason="Vector work scaled from profile shape, 1.5× sensitivity; max overlapping floors"
        if name=="GDN":
            reason="retain GDN aggregate; unresolved split/commit attribution and overlap"
        target=(max(floor,min(old,max(prev,floor))) if prev is not None else max(old,floor))
        if name=="GDN":
            target=max(old,floor)
        if peak:
            assert flops/(peak*1e6*target)<=1+1e-10
        gain=(old-target)*r["calls"]/1000
        saving+=gain
        if part["family"] in OPS:
            grouped+=gain
        audit.append(dict(r,eta=eta,calc_dtype=("INT8 MMA / INT4 weight" if part.get("bits")==8 and name in OPS[:2] else
            "INT8 MMA" if part.get("bits")==8 else "BF16" if part.get("bits")==16 else ""),
            local_m=part.get("rows"),local_k=part.get("k"),local_n=part.get("n"),
            tiled_us_model=part.get("tiled_us"),launch_floor_us=part.get("launch_floor_us"),
            prior_mfu_pct=100*physical/prev if peak and prev else None,
            prior_mbu_pct=100*r["hbm_bytes_per_call"]*1e6/(bw*prev) if prev else None,
            limiting_bw_TB_s=bw/1e12,isolated_savings_us=gain*1000,
            tail_ratio=net["tail_ratio"],corrected_us=target,corrected_step_us=target*r["calls"],
            historical_step_us=old*r["calls"],prior_step_us=prev*r["calls"] if prev else None,
            physical_cube_us=physical,corrected_floor_us=floor,vector_floor_us=vec,
            profile_work_ratio=ratio,corrected_mfu_pct=100*physical/target if peak else None,
            corrected_mbu_pct=100*r["hbm_bytes_per_call"]*1e6/(bw*target),restriction=reason))
    cap=net["ep_ms"]*net["observed_ep_overlap"]
    overlap=min(cap,budget)-min(cap,budget-grouped) if net["agrs_ms"] is None else 0.
    result=base-saving*(1+net["tail_ratio"])+overlap
    assert result>0
    for rec in audit[-len(records):] if records else ():
        rec.update(stage_exposed_ep_loss_ms=overlap,stage_saving_ms=saving,
                   stage_tail_saving_ms=saving*net["tail_ratio"])
    return base,raw,ideal,result


def routing():
    rows=[]
    for tokens,topk,experts in ((100,10,20),(101,10,20),(8192,8,256)):
        count=tokens*topk
        q,r=divmod(count,experts)
        balanced=[q+(j<r) for j in range(experts)]
        skew=[0]*experts
        for t in range(tokens):
            for j in range(topk):
                skew[j if t%4==0 else (t*topk+j)%experts]+=1
        for label,hist in (("balanced",balanced),("synthetic skew",skew)):
            assert sum(hist)==count and max(hist)<=tokens
            padded=sum((x+15)//16*16 for x in hist)
            for op,k,n,act in (("GMM1",2048,1024,2560),("GMM2",512,2048,4608)):
                experts_active=sum(x>0 for x in hist)
                weight=experts_active*k*n//2
                metadata=experts_active*12*n
                activation=count*act
                total=weight+metadata+activation
                for scope,layers in (("per layer",1),("per PP stage",20),("model",40)):
                    cube=2*padded*k*n/(752e6)
                    mem=total*1e6/(1.6*2**40)
                    hist_us={"GMM1":1517.758,"GMM2":1119.496}[op] if tokens==8192 and label=="balanced" else None
                    rows.append(dict(tokens=tokens,topk=topk,experts=experts,distribution=label,op=op,
                        scope=scope,calls=layers,histogram=json.dumps(hist),active_experts=experts_active,
                        rows=count,padded_rows=padded,tile_rows=16,weight_bytes=weight*layers,
                        bf16_weight_bytes=weight*4*layers,metadata_bytes=metadata*layers,
                        activation_bytes=activation*layers,total_bytes=total*layers,
                        archive_us=hist_us,archive_accumulated_us=hist_us*layers if hist_us else None,
                        archive_mbu_pct=100*mem/hist_us if hist_us else None,
                        modeled_target_us=max(cube/.75,mem/.8),modeled_accumulated_us=max(cube/.75,mem/.8)*layers))
    return rows


def gbsa():
    rows=[]
    for q,hist,scope in ((8192,8192,"graph"),(7680,7680,"profile shape model")):
        end=q+hist
        independent=a.roof._visible(hist,q,4,2048)[0]
        full=[min(length//4*4,2048) for length in range(hist+1,end+1)]
        tails=[length%4 for length in range(hist+1,end+1)]
        assert independent==sum(full)+sum(tails)
        aligned=sum(base+4*bool(tail) for base,tail in zip(full,tails))
        _,_,_,union,_,_,_=a.att.sparse_tiles(q,end,False)
        cfg=a.roof.config("Q4")
        heads,kv,dim=(cfg[x] for x in ("num_attention_heads","num_key_value_heads","head_dim"))
        for label,loads,g in (("row independent full keys",sum(full),1),("row independent effective tail",independent,1),("row independent four-key aligned",aligned,1),("eight-row union",union,8)):
            qo=q*heads*dim*4
            newkv=q*2*kv*dim*2
            gather=2*kv*dim*2*loads
            gamma=a.att.sparse_tiles(q,end,False)[-1]
            tail=q%g or g
            keys=min(end,2048*tail**gamma)
            rows.append(dict(scope=scope,query=q,history=hist,mode=label,kv_heads=kv,
                qo_bytes=qo,new_kv_bytes=newkv,kv_gather_bytes=gather,total_bytes=qo+newkv+gather,
                gather_keys=loads,group_rows=g,final_group_rows=tail,
                comparison_us=7083.886 if q==8192 else 6947.432,
                inferred_TB_s=(qo+newkv+gather)/(7083.886 if q==8192 else 6947.432)/1e6,
                inferred_TiB_s=(qo+newkv+gather)/(7083.886 if q==8192 else 6947.432)*1e6/2**40,
                final_group_gather_keys=4*__import__("math").ceil(keys/4),
                snapshot_inferred_bytes=7083.886e-6*.81718*1.6*2**40 if q==8192 else None))
    return rows


def occupancy(k, grid, rate, fit, clients, eta):
    tasks=ds.replay.resize(fit["tasks"],clients)
    y=1+ds.MTPS[k[1]]*rate
    costs=[None]+[fit["factor"]*grid[math.ceil(j/k[5])-1]/y
                  for j in range(1,ds.memory(k)["group_cap"]+1)]
    traces=ds.replay.simulate(tasks,clients,costs)
    score=ds.replay.score(traces,clients)
    left,right=score["left_ms"],score["right_ms"]
    events=defaultdict(int)
    for _,first,end in traces:
        start,stop=max(first,left),min(end,right)
        if stop>start:
            events[start]+=1
            events[stop]-=1
    active=0
    last=left
    integrated=lookup=over=0.
    peak=0
    for t,change in sorted(events.items()):
        dt=t-last
        integrated+=active*dt
        lookup+=math.ceil(active/k[5])*dt
        over+=dt*(active>ds.memory(k)["default_dp"]*k[5])
        peak=max(peak,active)
        active+=change
        last=t
    window=right-left
    assert abs(integrated/window-score["avg_decode_in_stable"])<1e-8
    return dict(eta=eta,clients=clients,fit=fit["factor"],global_mean=integrated/window,
                per_dp_mean=integrated/window/k[5],query_grid_mean=lookup/window,
                stable_local_peak=math.ceil(peak/k[5]),whole_local_peak=math.ceil(score["peak_decode"]/k[5]),
                stable_above_default_pct=100*over/window,window_ms=window)

def run(out,temp,eta):
    old=a.bridge.check_io()
    prior=legacy(temp)
    profiles=read(E2E/"data/top16.csv")
    selected=prior["select"](profiles)
    original={r["case"]:r for r in read(ROOT/"results/summary.csv")
              if r["model"]=="Q4" and r["hw"]=="A3" and r["mode"] in ("both","actual")}
    audit,service,candidates,windows=[],[],[],[]
    for c in CASES:
        print("start",c,flush=True)
        d=c[2]=="D1"
        src=(ds.d_sources() if d else ds.p_sources())[c]
        rate=src["rate"] if d else None
        ref=a.engine.anchor(c)
        grids={}
        for k in sorted(x for x in ds.graphs() if x[:3]==c):
            groups=([[(r,w,0) for r,w in a.gpu.shapes(k,b)] for b in
                     range(1,ds.memory(k)["memory_dp"]+1)] if d else
                    [[(r,1,i)] for r in ds.p_groups(k)[0] for i in range(k[4])])
            times=[]
            for step,g in enumerate(groups,1):
                rows=[(corrected(k,dict(r,acceptance=rate) if d else r,i,rate,step,w,
                                 prior,selected[c],audit,eta),w) for r,w,i in g]
                times.append([sum(v[j]*w for v,w in rows) for j in range(4)])
            grids[k]=list(zip(*times))
        raw=grids[ref][1]
        fit=paired.fit_decode(c,raw) if d else None
        if d:
            windows.extend(occupancy(ref,grids[ref][3],rate,fit,c,eta) for c in (54,128,132))
        results=[]
        default_results=[]
        for k,grid in grids.items():
            for label,j in (("baseline412",0),("prior_ideal_nonphysical",2),("corrected",3)):
                curve=paired.curve(k,grid[j],rate,fit) if d else None
                best=paired.pick(curve) if d else paired.prefill(k,grid[j],raw)
                point=a.point(k,label,"actual",rate,best)
                point["comparison"]="researched"
                results.append(point)
                if d:
                    local_cap=ds.memory(k)["default_dp"]
                    bounded=paired.pick([v for v in curve if v["peak"] <= local_cap*k[5]])
                    default_point=a.point(k,label,"actual",rate,bounded)
                    default_point["comparison"]="researched_default_dispatch"
                    default_results.append(default_point)
                    if default_point["passed"]:
                        assert default_point["peak"] <= local_cap*k[5]
                if k==ref:
                    fixed=paired.pick(curve,src["clients"]) if d else paired.prefill(k,grid[j],raw,True)
                    p=a.point(k,label,"actual",rate,fixed)
                    if fixed:
                        p.update(tps=fixed["tps"],mean_ms=fixed["ms"],clients=src["clients"],
                                 ttft_ms=fixed.get("ttft_ms"),rr=None if d else fixed["pressure"])
                    service.append(dict(p,comparison="fixed_original"))
        winners=a.winners(results)
        base=winners["actual","baseline412"]
        a.bridge.close(base["tps"],original[c[2]]["limit"],1e-4)
        assert base["layout"]==original[c[2]]["limit_layout"]
        service.extend(winners.values())
        service.extend(a.winners(default_results).values())
        candidates.extend(results+default_results)
        print("verified",c,flush=True)
    assert len(service)==15 and old==a.bridge.check_io()
    out.mkdir()
    for name,rows in dict(service=service,candidates=candidates,operators=audit,
                          routing=routing(),gbsa_bytes=gbsa(),decode_windows=windows).items():
        ds.write(out,name,rows)
    (out/"manifest.json").write_text(json.dumps(dict(python=sys.version,archive=old,
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        results={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob("*.csv")}),indent=2)+"\n")


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--eta",type=float,choices=(1.,.85,.75),default=.85)
    args=cli.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        run(args.out,Path(tmp),args.eta)
