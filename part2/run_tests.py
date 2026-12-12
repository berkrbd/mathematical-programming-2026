"""Reproduce benchmark checks and pilot Gauss-Newton experiments."""
import argparse
import csv
from pathlib import Path
import numpy as np
from problems import SPECS, problem, check_jacobian
from gauss_newton import gauss_newton


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',default='data')
    parser.add_argument('--out',default='results')
    args=parser.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    rows=[]; hist=[]; checks=[]
    for name,(n,s1,s2,ref,rss_ref) in SPECS.items():
        r,J,x,y=problem(name,args.data)
        ref=np.array(ref)
        ref_rss=float(r(ref)@r(ref))
        if abs(ref_rss-rss_ref)/rss_ref > 1e-7:
            raise ValueError(f'{name}: NIST certified RSS check failed: {ref_rss}')
        for start,b in [('Start1',s1),('Start2',s2),('Certified',ref)]:
            jerr=check_jacobian(name,b,x)
            checks.append(dict(problem=name,start=start,jacobian_relative_column_error=jerr,certified_rss_recomputed=ref_rss))
            if jerr>1e-8:
                raise ValueError(f'{name}: Jacobian check failed')
            for method,opts in [('pure_raw',{}),('pure_scaled',{'scaled_gradient':True}),
                                ('armijo_scaled',{'line_search':True,'scaled_gradient':True})]:
                result=gauss_newton(r,J,b,**opts)
                h=result['history']; last=h[-1]; err=abs(result['rss']-rss_ref)/rss_ref
                rows.append(dict(problem=name,start=start,method=method,status=result['status'],iterations=result['iterations'],rss=result['rss'],rss_relative_error=err,max_parameter_relative_error=float(np.max(abs((result['beta']-ref)/ref))),gradient_inf=last['gradient_inf'],scaled_gradient_inf=last['scaled_gradient_inf'],condition_initial=h[0]['condition'],condition_final=last['condition'],residual_evaluations=result['residual_evaluations'],backtracks=sum(v['backtracks'] for v in h)))
                for entry in h:
                    hist.append(dict(problem=name,start=start,method=method,**{**entry,'beta':';'.join(map(str,entry['beta']))}))
    for filename, records in [('pilot_summary.csv',rows),('iteration_history.csv',hist),('jacobian_checks.csv',checks)]:
        with (out/filename).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=records[0].keys());writer.writeheader();writer.writerows(records)
    for row in rows:
        print(row['problem'],row['start'],row['method'],row['status'],row['iterations'],f"RSS={row['rss']:.10g}",f"raw_g={row['gradient_inf']:.2e}",f"scaled_g={row['scaled_gradient_inf']:.2e}",f"backtracks={row['backtracks']}")

if __name__=='__main__': main()
