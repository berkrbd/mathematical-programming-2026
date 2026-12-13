"""Compare HiGHS and Gurobi on identical DIMACS MCF instances.

Run from part3/: python run_experiments.py --data data --out results/benchmark.csv
Do not commit downloaded benchmark data; code and report outputs are enough.
"""
import argparse
import csv
import platform
import sys
from pathlib import Path

import numpy as np
import scipy
from mcf import read_dimacs
from solvers import solve_highs, solve_gurobi

REQUIRED = ('gridgen_8_08a', 'gridgen_sr_08a', 'road_flow_01_DC_a')
COLUMNS = ['instance', 'n_nodes', 'n_arcs', 'solver', 'algorithm', 'presolve',
           'tolerance', 'repeat', 'success', 'status', 'objective',
           'wall_seconds', 'solver_seconds', 'iterations',
           'max_balance_error', 'max_bound_violation', 'message',
           'python', 'numpy', 'scipy', 'machine']


def locate(root: Path, name: str) -> Path:
    matches = [p for p in root.rglob('*') if p.is_file() and p.name in (name+'.min', name+'.min.gz')]
    if len(matches) != 1:
        raise FileNotFoundError(f'Expected exactly one {name}.min[.gz] below {root}; found {len(matches)}')
    return matches[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', type=Path, default=Path('data'))
    ap.add_argument('--out', type=Path, default=Path('results/benchmark.csv'))
    ap.add_argument('--instances', nargs='+', default=list(REQUIRED))
    ap.add_argument('--solvers', nargs='+', choices=['highs', 'gurobi'], default=['highs'])
    ap.add_argument('--methods-highs', nargs='+', choices=['highs','highs-ds','highs-ipm'], default=['highs-ds', 'highs-ipm'])
    ap.add_argument('--methods-gurobi', nargs='+', choices=['auto','primal','dual','barrier'], default=['dual','barrier'])
    ap.add_argument('--presolve', nargs='+', choices=['on','off'], default=['on'])
    ap.add_argument('--tolerance', type=float, default=1e-7)
    ap.add_argument('--repeats', type=int, default=3)
    ap.add_argument('--time-limit', type=float, default=180)
    args = ap.parse_args()
    if args.repeats < 1 or args.tolerance <= 0 or args.time_limit <= 0:
        ap.error('repeats must be >= 1; tolerance/time-limit must be > 0')
    if 'gurobi' in args.solvers:
        try:
            import gurobipy
        except ImportError:
            ap.error('Gurobi requested but gurobipy unavailable (install and configure license).')

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('w', newline='', encoding='utf-8') as fp:
        writer = csv.DictWriter(fp, fieldnames=COLUMNS)
        writer.writeheader()
        for name in args.instances:
            inst = read_dimacs(locate(args.data, name))
            for solver in args.solvers:
                methods = args.methods_highs if solver == 'highs' else args.methods_gurobi
                for method in methods:
                    for presolve in args.presolve:
                        for k in range(args.repeats):
                            solve = solve_highs if solver == 'highs' else solve_gurobi
                            result = solve(inst, method=method, presolve=(presolve == 'on'),
                                           tolerance=args.tolerance, time_limit=args.time_limit)
                            row = {'instance': name, 'n_nodes': inst.n_nodes,
                                   'n_arcs': inst.n_arcs, 'solver':result.solver,
                                   'algorithm':result.algorithm, 'presolve': presolve,
                                   'tolerance':args.tolerance, 'repeat':k+1,
                                   'success':result.success, 'status':result.status,
                                   'objective':result.objective, 'wall_seconds':result.wall_seconds,
                                   'solver_seconds':result.solver_seconds,
                                   'iterations':result.iterations,
                                   'max_balance_error':result.max_balance_error,
                                   'max_bound_violation':result.max_bound_violation,
                                   'message':result.message, 'python':sys.version.split()[0],
                                   'numpy':np.__version__, 'scipy':scipy.__version__,
                                   'machine': platform.platform()}
                            writer.writerow(row)
                            fp.flush()
                            print(f'{name:22} {result.solver:6} {method:9} presolve={presolve:3} '
                                  f'run={k+1} status={result.status} '
                                  f'objective={result.objective} time={result.wall_seconds:.4f}s')
    print('Results:', args.out)


if __name__ == '__main__':
    main()
