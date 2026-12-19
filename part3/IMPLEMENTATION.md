# Part III — Minimum Cost Flow / LP solver comparison

## Mathematical model: ONE LP used for both solvers

For each directed arc a=(i,j), flow x_a is continuous, cost is c_a, and capacity bounds are l_a <= x_a <= u_a. For each node i, b_i is the signed supply (+ source / - demand). The model is:

**minimize sum_a c_a x_a**, subject to **sum(outgoing x_a) - sum(incoming x_a) = b_i** at every node, and **l_a <= x_a <= u_a** for every arc.

In sparse matrix notation: **min c^T x subject to Bx=b, l<=x<=u**, where B[tail,a]=+1, B[head,a]=-1. The same MCFInstance and sparse matrix are fed to HiGHS (SciPy interface) and COIN-OR CLP (C interface) in the archived experiments. Gurobi is an optional adapter (separate license required). **HiGHS dual simplex and HiGHS IPM are NOT two distinct solvers.**

## Required LEMON datasets (do not commit to GitHub)

Download these exact benchmark files from the GRIDGEN and ROAD directories on the official [LEMON benchmark page](https://lemon.cs.elte.hu/trac/lemon/wiki/MinCostFlowData):

- gridgen_8_08a.min
- gridgen_sr_08a.min
- road_flow_01_DC_a.min

Keep the extracted .min or .min.gz files in part3/data/. They are not included in the repository or final course ZIP. LEMON notes that old download links can change; use the main wiki page as the authoritative index.

Parser format: `p min N M`, `n node supply`, `a tail head lower upper cost`, with 1-based node IDs in file and positive supply for sources. It keeps nonzero lower bounds and parallel arcs.

## Commands (from part3 directory)

The primary HiGHS/CLP reproduction path is [experiments/README.md](experiments/README.md). The initial runner below is for HiGHS / optional Gurobi smoke tests, not the complete CLP experiment suite.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python run_experiments.py --data data --out results/highs.csv --solvers highs

# OPTIONAL third solver, requires a valid Gurobi license:
python -m pip install gurobipy
python run_experiments.py --data data --out results/comparison.csv --solvers highs gurobi --presolve on off --repeats 3
```

The runner writes CSV columns for instance size, solver, algorithm, presolve, tolerance, repetitions, status, objective, feasibility residuals, iterations, and wall-clock time. Gurobi provides solver-only runtime too, but use *wall_seconds* consistently for cross-solver comparisons since SciPy does not expose the equivalent field. Repeat runs on the same machine. Do not claim Gurobi was tested before configuring its license.

## Progress checklist

- [x] DIMACS parser and common sparse LP formulation
- [x] HiGHS adapter: dual-simplex, interior-point; Gurobi adapter prepared
- [x] Unit tests for negative costs, lower bounds, parallel arcs, infeasibility, and parsing
- [x] Initial baseline results for all three LEMON instances archived
- [x] Independent solver CLP and comparisons across five algorithms, presolve, tolerances, scaling, pricing and crossover archived
- [x] Archive audit, plots and English report (see [REPORT.md](REPORT.md))
- [x] Independently verify supplied LEMON inputs and exact objectives ([record](experiments/INPUT_VERIFICATION.md))
- [x] Rerun the full 414-run HiGHS/CLP suite in Colab and compare with original results ([verification](experiments/REPLAY_VERIFICATION.md))
- [x] [Final report PDF](Part_III_Minimum_Cost_Flow_Report.pdf)
- [ ] Team review and final presentation/demo

References: IE415 Fall 2026 project_2026.pdf Part III, LEMON data webpage, DIMACS min-cost-flow format, SciPy linprog documentation, Gurobi Python reference.
