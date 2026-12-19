"""Two independent LP engines sharing the same MCF LP.

HiGHS is accessed through SciPy; Gurobi requires a separate valid license.
HiGHS dual-simplex and IPM are algorithms, NOT two independent solvers.
"""
from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

import numpy as np
from scipy.optimize import linprog
from mcf import MCFInstance, check_solution


@dataclass
class SolveResult:
    solver: str
    algorithm: str
    status: str
    success: bool
    objective: float | None
    wall_seconds: float
    solver_seconds: float | None
    iterations: int | None
    max_balance_error: float | None
    max_bound_violation: float | None
    flow: np.ndarray | None
    message: str


def solve_highs(instance: MCFInstance, *, method: str='highs-ds',
                presolve: bool=True, tolerance: float=1e-7,
                time_limit: float=180) -> SolveResult:
    if method not in ('highs', 'highs-ds', 'highs-ipm'):
        raise ValueError('HiGHS method must be highs, highs-ds or highs-ipm')
    opts = {'presolve': presolve, 'time_limit': time_limit,
            'primal_feasibility_tolerance': tolerance,
            'dual_feasibility_tolerance': tolerance}
    if method == 'highs-ipm':
        opts['ipm_optimality_tolerance'] = tolerance
    start = perf_counter()
    res = linprog(instance.cost, A_eq=instance.incidence(), b_eq=instance.supply,
                  bounds=instance.bounds(), method=method, options=opts)
    elapsed = perf_counter() - start
    cert = check_solution(instance, res.x) if res.x is not None else None
    ok = bool(res.success and cert and cert['feasible'])
    return SolveResult('HiGHS', method, str(res.status), ok,
                       cert['objective'] if cert else None, elapsed, None,
                       int(res.nit) if res.nit is not None else None,
                       cert['max_balance_error'] if cert else None,
                       cert['max_bound_violation'] if cert else None,
                       np.asarray(res.x) if res.x is not None else None,
                       str(res.message))


def solve_gurobi(instance: MCFInstance, *, method: str='dual',
                 presolve: bool=True, tolerance: float=1e-7,
                 time_limit: float=180) -> SolveResult:
    try:
        import gurobipy as gp
    except ImportError as exc:
        raise RuntimeError('Gurobi is not installed. Install gurobipy and configure a license.') from exc
    method_codes = {'auto': -1, 'primal': 0, 'dual': 1, 'barrier': 2}
    if method not in method_codes:
        raise ValueError('Unknown Gurobi method')
    start = perf_counter()
    with gp.Env(empty=True) as env:
        env.setParam('OutputFlag', 0)
        env.start()
        with gp.Model(env=env) as model:
            model.setParam('Threads', 1)
            model.setParam('Method', method_codes[method])
            model.setParam('Presolve', int(presolve))
            model.setParam('FeasibilityTol', tolerance)
            model.setParam('OptimalityTol', tolerance)
            model.setParam('TimeLimit', time_limit)
            f = model.addMVar(instance.n_arcs, lb=instance.lower,
                              ub=instance.upper, name='arc_flow')
            model.setObjective(instance.cost @ f, gp.GRB.MINIMIZE)
            model.addMConstr(instance.incidence(), f, '=', instance.supply, name='balance')
            model.optimize()
            status = str(model.Status)
            solver_seconds = float(model.Runtime)
            iterations = int(model.BarIterCount if method == 'barrier' else model.IterCount)
            optimal = model.Status == gp.GRB.OPTIMAL
            flow = np.asarray(f.X).reshape(-1) if model.SolCount else None
            cert = check_solution(instance, flow) if flow is not None else None
            ok = bool(optimal and cert and cert['feasible'])
            result = SolveResult('Gurobi', method, status, ok,
                                 cert['objective'] if cert else None, 0.0,
                                 solver_seconds, iterations,
                                 cert['max_balance_error'] if cert else None,
                                 cert['max_bound_violation'] if cert else None,
                                 flow, f'Gurobi status code: {status}')
    result.wall_seconds = perf_counter() - start
    return result
