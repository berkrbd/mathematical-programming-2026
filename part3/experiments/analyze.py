"""Audit archived Part III results, aggregate by experimental configuration,
and generate report figures. Does not solve the original LP instances.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
REFERENCE = {"gridgen_8_08a": 141446956, "gridgen_sr_08a": 70160974,
             "road_flow_01_DC_a": 96472800}
METHODS = [("HiGHS", "highs-ds"), ("HiGHS", "highs-ipm"), ("CLP", "dual"),
           ("CLP", "primal"), ("CLP", "barrier")]
CONTROL = [("True", "1e-07"), ("False", "1e-07"), ("True", "1e-05"), ("True", "1e-09")]


def expected_configs(suite):
    if suite == "baseline":
        return [(s, m, *CONTROL[0]) for s, m in (METHODS[0], METHODS[2])]
    if suite == "controlled":
        return [(s, m, p, t) for (s, m), (p, t) in itertools.product(METHODS, CONTROL)]
    configs = []
    for method in ("highs-ds", "highs-ipm"):
        params = ["primal_feasibility_tolerance", "dual_feasibility_tolerance"]
        if method == "highs-ipm":
            params.append("ipm_optimality_tolerance")
        configs.extend(("HiGHS", method, par, val) for par, val in itertools.product(params, ("1e-05", "1e-09")))
    configs.extend(("HiGHS", "highs-ds", "simplex_dual_edge_weight_strategy", v) for v in ("dantzig", "devex", "steepest", "steepest-devex"))
    configs.extend(("HiGHS", "highs-ipm", "run_crossover", v) for v in ("on", "off"))
    configs.extend(("CLP", "dual", p, v) for p, v in itertools.product(("primal_tol", "dual_tol"), ("1e-05", "1e-09")))
    configs.extend(("CLP", "dual", "scaling", str(v)) for v in range(4))
    return configs


def audit(suite, source):
    option_fields = ("parameter", "value") if suite == "specific" else ("presolve", "tolerance")
    keys = ("instance", "solver", "method", *option_fields)
    expected = {(n, *config, str(rep)) for n in REFERENCE
                for config in expected_configs(suite) for rep in range(1, 4)}
    groups = defaultdict(list)
    counts = Counter()
    seen = set()
    for r in csv.DictReader((source / f"{suite}.csv").open(encoding="utf-8", newline="")):
        assert None not in r, "Unexpected extra CSV columns"
        key = tuple(r[k] for k in keys)
        full_key = (*key, r["repeat"])
        assert full_key in expected and full_key not in seen, full_key
        seen.add(full_key)
        status = int(r["status"])
        counts[status] += 1
        dt = float(r["wall_seconds"])
        assert math.isfinite(dt) and dt >= 0, full_key
        if status == 0:
            for col in ("objective", "balance_error", "bound_error", "iterations"):
                assert math.isfinite(float(r[col])), (full_key, col)
            ref = REFERENCE[r["instance"]]
            assert abs(float(r["objective"]) - ref) <= 1e-8 * max(1, abs(ref)), full_key
            assert 0 <= float(r["balance_error"]) <= 1e-6, full_key
            assert 0 <= float(r["bound_error"]) <= 1e-6, full_key
        else:
            assert suite == "specific" and r["method"] == "highs-ipm" and r["parameter"] == "run_crossover" and r["value"] == "off" and status == 4, full_key
            assert all(not r[col].strip() for col in ("objective", "balance_error", "bound_error")), full_key
        groups[key].append(r)
    assert seen == expected, f"{suite}: missing {expected-seen}"
    output = []
    for key, runs in groups.items():
        good = [r for r in runs if r["status"] == "0"]
        ts = [float(r["wall_seconds"]) for r in good]
        d = dict(zip(keys, key))
        d.update(runs=len(runs), optimal=len(good),
                 median_seconds=median(ts) if ts else "",
                 min_seconds=min(ts) if ts else "", max_seconds=max(ts) if ts else "",
                 median_iterations=median(float(r["iterations"]) for r in good) if good else "",
                 max_objective_abs_error=max((abs(float(r["objective"])-REFERENCE[r["instance"]]) for r in good), default=""),
                 max_balance_error=max((float(r["balance_error"]) for r in good), default=""),
                 max_bound_error=max((float(r["bound_error"]) for r in good), default=""))
        if suite == "specific":
            cross = [float(r["crossover_iterations"]) for r in good if r["crossover_iterations"]]
            d["median_crossover_iterations"] = median(cross) if cross else ""
        output.append(d)
    return counts, output


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def plots(controlled, specific, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.alpha": .2, "svg.fonttype": "none",
                         "svg.hashsalt": "part3"})
    labels = ["HiGHS dual", "HiGHS IPM", "CLP dual", "CLP primal", "CLP barrier"]
    colors = ["#176CA5", "#56A4CC", "#A05D19", "#C68A32", "#D6AD69"]
    names = list(REFERENCE)
    short = ["Grid", "Grid SR", "Road DC"]
    lookup = {(r["instance"], r["solver"], r["method"], r["presolve"], r["tolerance"]):r for r in controlled}
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.7), layout="constrained", sharey=True)
    for ax, name, title, ticks in zip(axes, names, short,
                                     [[.005,.01,.02,.04],[.005,.01,.02,.04,.06],[.4,.6,1,1.5]]):
        for i, ((solver, method), label, color) in enumerate(zip(METHODS, labels, colors)):
            r = lookup[name, solver, method, "True", "1e-07"]
            med = r["median_seconds"]
            ax.errorbar(med, i, xerr=[[med-r["min_seconds"]], [r["max_seconds"]-med]],
                        fmt="o", color=color, capsize=3, markersize=6)
        from matplotlib.ticker import FixedLocator, FixedFormatter, NullFormatter
        ax.set_xscale("log"); ax.set_title(title); ax.set_xlabel("Wall time (s, log scale)")
        ax.xaxis.set_major_locator(FixedLocator(ticks))
        ax.xaxis.set_major_formatter(FixedFormatter([f"{v:g}" for v in ticks]))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_yticks(range(5), labels)
    axes[0].invert_yaxis()
    fig.suptitle("Controlled comparison: presolve on, tolerance 10⁻⁷")
    fig.savefig(out/"runtime_comparison.svg", metadata={"Date": None}); plt.close(fig)
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.5), layout="constrained", sharey=True)
    for ax, name, title in zip(axes, names, short):
        data = []
        for s,m in METHODS:
            ref = lookup[name,s,m,"True","1e-07"]["median_seconds"]
            data.append([math.log2(lookup[name,s,m,p,t]["median_seconds"]/ref) for p,t in CONTROL[1:]])
        arr = np.array(data)
        im = ax.imshow(arr, cmap="RdBu_r", vmin=-3, vmax=3, aspect="auto")
        for i,j in itertools.product(range(5),range(3)):
            ax.text(j,i,f"{2**arr[i,j]:.2f}×",ha="center",va="center",fontsize=9,
                    color="white" if abs(arr[i,j])>2 else "black")
        ax.set_title(title); ax.set_xticks(range(3), ["Pre off","Tol 10⁻⁵","Tol 10⁻⁹"], rotation=25, ha="right")
        ax.set_yticks(range(5),labels); ax.grid(False)
    bar=fig.colorbar(im, ax=axes, shrink=.76); bar.set_label("log₂(time / reference)")
    fig.suptitle("Sensitivity to presolve and stopping tolerance (median time ratios)")
    fig.savefig(out/"controlled_sensitivity.svg",metadata={"Date": None}); plt.close(fig)
    edge=[r for r in specific if r["parameter"]=="simplex_dual_edge_weight_strategy"]
    strat=["dantzig","devex","steepest","steepest-devex"]
    fig, axes=plt.subplots(1,3,figsize=(11,3.4),layout="constrained")
    for ax,name,title in zip(axes,names,short):
        rr={r["value"]:r for r in edge if r["instance"]==name}
        ax.bar(range(4),[rr[s]["median_seconds"] for s in strat],color="#176CA5")
        ax.set_xticks(range(4),["Dantzig","Devex","Steepest","Steepest-\nDevex"],rotation=25,ha="right")
        ax.set_title(title); ax.set_ylabel("Median wall time (s)")
    fig.suptitle("HiGHS dual simplex: edge-weight strategy")
    fig.savefig(out/"edge_weight_strategy.svg",metadata={"Date": None}); plt.close(fig)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=HERE)
    ap.add_argument("--out", type=Path, default=HERE/"analysis")
    ap.add_argument("--no-plots", action="store_true")
    args=ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    results={}
    for suite in ("baseline","controlled","specific"):
        counts, rows=audit(suite,args.source)
        results[suite]=rows
        write_csv(args.out/f"{suite}_summary.csv",rows)
        print(suite, dict(counts), len(rows), "configuration-instance groups")
        for col in ("max_objective_abs_error", "max_balance_error", "max_bound_error"):
            print(" ", col, max(r[col] for r in rows if r[col]!=""))
    if not args.no_plots:
        plots(results["controlled"],results["specific"],args.out)


if __name__=="__main__":
    main()
