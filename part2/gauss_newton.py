"""Gauss-Newton for nonlinear least squares; no nonlinear solver is used."""
import numpy as np


def gauss_newton(residual, jacobian, beta0, *, alpha=1.0, line_search=False,
                 tol=1e-8, max_iter=200, linear_solver='lstsq',
                 scaled_gradient=False, rho=0.5, c1=1e-4, max_backtracks=50):
    """Minimize 0.5 * ||residual(beta)||**2 and retain every accepted iterate.

    By default use the absolute infinity norm of J.T @ r for stopping.
    Optional column normalization of the stopping test avoids unit sensitivity.
    Fixed-step GN may increase the objective; this is intentional for experiments.
    """
    if not (alpha > 0 and tol > 0 and 0 < rho < 1 and 0 < c1 < 1 and max_iter >= 0):
        raise ValueError('Invalid algorithm settings')
    if linear_solver not in ('lstsq', 'normal'):
        raise ValueError('Unknown linear solver')
    beta = np.array(beta0, dtype=float, copy=True)
    history = []
    evaluations = 0
    jacobian_evaluations = 0

    def evaluate(b):
        nonlocal evaluations
        evaluations += 1
        with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
            r = np.asarray(residual(b), dtype=float)
            f = float(0.5 * (r @ r))
        return r, f

    r, f = evaluate(beta)
    status = 'max_iter'
    last_alpha = 0.0
    last_backtracks = 0
    for k in range(max_iter + 1):
        if not np.isfinite(f) or not np.all(np.isfinite(r)):
            status = 'nonfinite_residual'
            break
        with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
            J = np.asarray(jacobian(beta), dtype=float)
            g = J.T @ r
        jacobian_evaluations += 1
        if not np.all(np.isfinite(J)) or not np.all(np.isfinite(g)):
            status = 'nonfinite_jacobian'
            break
        singular = np.linalg.svd(J, compute_uv=False)
        rank = int(np.sum(singular > np.finfo(float).eps * max(J.shape) * singular[0]))
        cond = float(singular[0] / singular[-1]) if singular[-1] > 0 else float('inf')
        gnorm = float(np.linalg.norm(g, np.inf))
        sg = float(np.max(np.abs(g) / np.maximum(1, np.linalg.norm(J, axis=0))))
        history.append(dict(iteration=k, beta=beta.copy(), objective=f,
                            gradient_inf=gnorm, scaled_gradient_inf=sg, condition=cond,
                            rank=rank, alpha=last_alpha, backtracks=last_backtracks))
        if (sg if scaled_gradient else gnorm) <= tol:
            status = 'gradient_tolerance'
            break
        if k == max_iter:
            break
        if rank < len(beta):
            status = 'rank_deficient'
            break
        # Solve the linear least-squares subproblem, not the original NLS.
        try:
            if linear_solver == 'lstsq':
                d = np.linalg.lstsq(J, -r, rcond=None)[0]
            else:
                d = np.linalg.solve(J.T @ J, -g)
        except np.linalg.LinAlgError:
            status = 'linear_solve_failed'
            break
        slope = float(g @ d)
        if not np.all(np.isfinite(d)) or not np.isfinite(slope) or slope >= 0:
            status = 'not_descent'
            break
        # Armijo backtracking or the fixed step selected by the user.
        step = alpha
        for bt in range(max_backtracks + 1 if line_search else 1):
            trial = beta + step * d
            new_r, new_f = evaluate(trial)
            if np.isfinite(new_f) and (not line_search or new_f <= f + c1 * step * slope):
                break
            step *= rho
        else:
            status = 'line_search_failed' if line_search else 'nonfinite_trial'
            break
        if np.array_equal(trial, beta):
            status = 'no_numerical_progress'
            break
        beta, r, f = trial, new_r, new_f
        last_alpha, last_backtracks = step, bt
    return dict(beta=beta, objective=f, rss=2*f, status=status, history=history,
                iterations=max(0, len(history)-1), residual_evaluations=evaluations,
                jacobian_evaluations=jacobian_evaluations)
