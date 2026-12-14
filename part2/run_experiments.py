"""Controlled Gauss-Newton experiments. Use original NIST .dat files locally."""
import argparse
import csv
import json
import platform
from pathlib import Path
import numpy as np
from gauss_newton import gauss_newton
from problems import SPECS, problem, check_jacobian, MODELS


def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def configurations():
    """One-factor sweeps around common settings; duplicated controls are intentional."""
    for label, opts in [('pure_raw', {}), ('pure_scaled', {'scaled_gradient': True}),
                        ('armijo_scaled', {'scaled_gradient': True, 'line_search': True})]:
        yield 'baseline', label, opts
    for alpha in (0.1, 0.25, 0.5, 1.0, 1.5):
        yield 'fixed_alpha', str(alpha), {'scaled_gradient': True, 'alpha': alpha}
    for tol in (1e-4, 1e-6, 1e-8, 1e-10):
        yield 'tolerance', f'{tol:.0e}', {'scaled_gradient': True, 'line_search': True, 'tol': tol}
    for method in ('lstsq', 'normal'):
        yield 'linear_solver', method, {'scaled_gradient': True, 'line_search': True, 'linear_solver': method}
    for rho in (0.25, 0.5, 0.75):
        yield 'armijo_rho', str(rho), {'scaled_gradient': True, 'line_search': True, 'rho': rho}


def run(data_dir, out, provenance):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    summary, histories, checks = [], [], []
    for name, (n, s1, s2, reference, rss_ref) in SPECS.items():
        residual, jacobian, x, y = problem(name, data_dir)
        reference = np.asarray(reference)
        ref_r = residual(reference)
        ref_rss = float(ref_r @ ref_r)
        if abs(ref_rss / rss_ref - 1) > 1e-7:
            raise ValueError(f'{name}: certified RSS check failed')
        for start, beta0 in [('Start1', s1), ('Start2', s2), ('Certified', reference)]:
            jerr = check_jacobian(name, beta0, x)
            if jerr > 1e-8:
                raise ValueError(f'{name}: derivative check failed')
            checks.append(dict(problem=name, start=start, observations=len(x), certified_rss=ref_rss, jacobian_error=jerr))
            for experiment, setting, options in configurations():
                result = gauss_newton(residual, jacobian, beta0, **options)
                history = result['history']; last = history[-1]
                rss_error = abs(result['rss'] / rss_ref - 1)
                parameter_error = float(np.max(np.abs((result['beta'] - reference) / reference)))
                # Independent benchmark classification; not used by optimizer.
                accurate = bool(np.isfinite(rss_error) and rss_error <= 1e-6 and parameter_error <= 1e-3)
                stopped = result['status'] == 'gradient_tolerance'
                summary.append(dict(problem=name, start=start, experiment=experiment, setting=setting,
                                    status=result['status'], accurate=accurate, stopped=stopped,
                                    iterations=result['iterations'], rss=result['rss'], rss_relative_error=rss_error,
                                    max_parameter_relative_error=parameter_error, gradient_inf=last['gradient_inf'],
                                    scaled_gradient_inf=last['scaled_gradient_inf'], condition_initial=history[0]['condition'],
                                    condition_final=last['condition'], residual_evaluations=result['residual_evaluations'],
                                    backtracks=sum(h['backtracks'] for h in history),
                                    beta=';'.join(map(str, result['beta']))))
                for h in history:
                    histories.append(dict(problem=name, start=start, experiment=experiment, setting=setting,
                                          **{**h, 'beta': ';'.join(map(str, h['beta']))}))
    write_csv(out/'summary.csv', summary)
    write_csv(out/'history.csv', histories)
    write_csv(out/'validation.csv', checks)
    (out/'metadata.json').write_text(json.dumps(dict(data_provenance=provenance, python=platform.python_version(),
        numpy=np.__version__, max_iter=200, default_tol=1e-8, default_c1=1e-4, default_rho=0.5,
        accuracy_rss_relative=1e-6, accuracy_parameter_relative=1e-3, runs=len(summary)), indent=2))
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', default='data')
    parser.add_argument('--out', default='results_full')
    parser.add_argument('--provenance', default='User-supplied data files (provenance not independently verified)')
    args = parser.parse_args()
    rows = run(args.data, args.out, args.provenance)
    print(f'{len(rows)} completed runs; {sum(row["accurate"] for row in rows)} reference-accurate runs.')
