"""Reproduction runner for the archived HiGHS/CLP experiment designs.
Uses the existing common MCF parser. Results go to a new directory by default.
"""
import os
import argparse
p=argparse.ArgumentParser()
p.add_argument('--data',default='../data')
p.add_argument('--out',default='recheck')
p.add_argument('--suite',choices=['baseline','controlled','specific'],required=True)
p.add_argument('--resume',action='store_true')
p.add_argument('--dry-run',action='store_true',help='Print planned configurations without solver dependencies or raw data')
args=p.parse_args()
methods=[('HiGHS','highs-ds'),('HiGHS','highs-ipm'),('CLP','dual'),('CLP','primal'),('CLP','barrier')]
configs=[]
if args.suite=='specific':
    for method in ['highs-ds','highs-ipm']:
        for param in ['primal_feasibility_tolerance','dual_feasibility_tolerance']+(['ipm_optimality_tolerance'] if method=='highs-ipm' else []):
            for v in [1e-5,1e-9]: configs.append(('HiGHS',method,param,v))
    for v in ['dantzig','devex','steepest','steepest-devex']: configs.append(('HiGHS','highs-ds','simplex_dual_edge_weight_strategy',v))
    for v in ['on','off']: configs.append(('HiGHS','highs-ipm','run_crossover',v))
    for param in ['primal_tol','dual_tol']:
        for v in [1e-5,1e-9]: configs.append(('CLP','dual',param,v))
    for v in [0,1,2,3]: configs.append(('CLP','dual','scaling',v))
else:
    for solver,method in (methods if args.suite=='controlled' else [methods[0],methods[2]]):
        for pre,tol in ([(True,1e-7),(False,1e-7),(True,1e-5),(True,1e-9)] if args.suite=='controlled' else [(True,1e-7)]):
            configs.append((solver,method,pre,tol))
if args.dry_run:
    for config in configs:
        print(*config, sep=' | ')
    print(f'{len(configs)} configurations x 3 instances x 3 repeats = {len(configs)*9} runs')
    raise SystemExit(0)
if args.suite!='baseline':
    for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
    if hasattr(os,'sched_getaffinity'): os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
import csv,time,warnings,sys
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mcf import read_dimacs
from clp_specific import solve_clp
header=['instance','solver','method']+(['parameter','value'] if args.suite=='specific' else ['presolve','tolerance'])+['repeat','status','objective','balance_error','bound_error','iterations']+(['crossover_iterations','wall_seconds','warnings'] if args.suite=='specific' else ['wall_seconds']+(['cpu_affinity'] if args.suite=='controlled' else []))
out=Path(args.out);out.mkdir(parents=True,exist_ok=True);dest=out/(args.suite+'.csv')
done=set()
if args.resume and dest.exists():
    with dest.open(newline='') as f:
        rd=csv.DictReader(f)
        if rd.fieldnames!=header: raise ValueError('Unexpected existing CSV schema')
        done={tuple(r[k] for k in header[:6]) for r in rd}
paths=[]
for name in ['gridgen_8_08a','gridgen_sr_08a','road_flow_01_DC_a']:
    found=[p for p in Path(args.data).rglob('*') if p.name in (name+'.min',name+'.min.gz')]
    if len(found)!=1: raise ValueError(f'Expected exactly one file for {name}')
    paths.append(found[0])
with dest.open('a' if done else 'w',newline='') as f:
    w=csv.writer(f)
    if not done: w.writerow(header)
    for path in sorted(paths):
        inst=read_dimacs(path)
        A,b,c,l,u=inst.incidence(),inst.supply,inst.cost,inst.lower,inst.upper
        for solver,method,param,v in configs:
            for rep in range(1,4):
                key=[inst.name,solver,method,param,v,rep]
                if tuple(map(str,key)) in done: continue
                pre,tol=(True,1e-7) if args.suite=='specific' else (param,v)
                warning='';cross=''
                t=time.perf_counter()
                if solver=='HiGHS':
                    opts=dict(presolve=pre,primal_feasibility_tolerance=tol,dual_feasibility_tolerance=tol,time_limit=60)
                    if args.suite!='baseline': opts['threads']=1
                    if method=='highs-ipm': opts['ipm_optimality_tolerance']=tol
                    if args.suite=='specific': opts[param]=v
                    with warnings.catch_warnings(record=True) as ws:
                        warnings.simplefilter('always')
                        r=linprog(c,A_eq=A,b_eq=b,bounds=np.column_stack([l,u]),method=method,options=opts)
                    warning=' | '.join(str(a.message) for a in ws)
                    x,status,nit,cross,elapsed=r.x,r.status,r.nit,r.crossover_nit,time.perf_counter()-t
                else:
                    extra={param:v} if args.suite=='specific' else {}
                    x,status,nit,elapsed,_=solve_clp(A,b,c,l,u,method=method,presolve=pre,tolerance=tol,**extra)
                row=key+[status,c@x if x is not None else '',max(abs(A@x-b)) if x is not None else '',max(0,max(l-x),max(x-u)) if x is not None else '',nit]
                if args.suite=='specific': row += [cross,elapsed,warning]
                else:
                    row += [elapsed]
                    if args.suite=='controlled': row += [','.join(map(str,os.sched_getaffinity(0))) if hasattr(os,'sched_getaffinity') else 'unavailable']
                w.writerow(row);f.flush()
