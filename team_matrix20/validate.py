import sys,csv,math,collections,pathlib
rows=list(csv.DictReader(open(sys.argv[1]+'/top16.csv',encoding='utf-8-sig')))
errs=[];c=collections.Counter()
for r in rows:
 for pre in ['actual','target']:
  us=r[pre+'_us']
  for k,work,peak,unit in [('mfu','model_flops_per_call','peak_tops',1e6),('mbu','model_hbm_bytes_per_call','hbm_tib_s',2**40/1e6)]:
   val=r[pre+'_'+k+'_pct']
   if val:
    c[pre+k]+=1
    if all(r.get(i) for i in (work,peak)) and us:
     pred=100*float(r[work])/(float(us)*float(r[peak])*unit)
     if not math.isclose(pred,float(val),abs_tol=.0001,rel_tol=.0001):errs.append((r['model'],r['hw'],r['case'],r['rank'],pre,k,pred,val))
    else:c['missing inputs']+=1
print(c,len(errs),errs[:3])
if errs or c["missing inputs"]: raise SystemExit(1)
