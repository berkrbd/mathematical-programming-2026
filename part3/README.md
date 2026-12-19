# Part III — Minimum Cost Flow: formulation and experiment results (19 December 2026)

## Common mathematical model
For a directed network G=(V,E), index each arc separately (including parallel arcs).
Let x_e be continuous flow, c_e unit cost, l_e/u_e lower/upper bounds, and b_i net supply (positive for supply, negative for demand).

Minimize c^T x subject to A x = b, l <= x <= u, x in R^|E|.
A is the node-arc incidence matrix: +1 at the tail and -1 at the head of each arc (contributions cancel for self-loops). Retain all node balance equations so presolve can be studied. All solver adapters must use identical A, b, c, l, u, arc ordering and continuous variables. Different optimal flow vectors are possible; compare objective and feasibility.

## Data
Original LEMON DIMACS .min files: p min n m; n node supply; a tail head lower upper cost. Unspecified node supplies are zero. Raw data must remain local, not in GitHub or the submission ZIP.

## Verified initial baseline
SciPy linprog(method='highs') with sparse incidence matrices and original variable bounds, default settings, on the three supplied files:

| Instance | Nodes | Arcs | Total supply | Objective | Max absolute balance residual | Status |
|---|---:|---:|---:|---:|---:|---|
| gridgen_8_08a | 257 | 2056 | 16000 | 141446956 | 0 | Optimal |
| gridgen_sr_08a | 257 | 4112 | 16000 | 70160974 | 0 | Optimal |
| road_flow_01_DC_a | 9559 | 29768 | 9720 | 96472800 | 0 | Optimal |

These are preliminary single-solver results, not independent optimality verification or timing benchmarks.

## Completed comparison

- [Final English report (Word)](Part_III_Minimum_Cost_Flow_Report.docx) · [PDF](Part_III_Minimum_Cost_Flow_Report.pdf) · [source](Part_III_Minimum_Cost_Flow_Report.md) — model, experiments, replay and conclusions, in the Part II Word format (build with `../tools/word_format/`). `REPORT.md` and `export_report.py` are the earlier version of the same content.
- [Full replay verification](experiments/REPLAY_VERIFICATION.md) · [new replay results](experiments/replay_2026-12-19/) · [Colab notebook](experiments/replay_colab.ipynb).
- [Reproduction and archive audit](experiments/README.md) — HiGHS and CLP, five methods, 414 runs.
- [Runtime comparison](experiments/analysis/runtime_comparison.svg) · [presolve/tolerance sensitivity](experiments/analysis/controlled_sensitivity.svg) · [edge-weight strategy](experiments/analysis/edge_weight_strategy.svg).
- [Controlled summary](experiments/analysis/controlled_summary.csv) · [specific summary](experiments/analysis/specific_summary.csv).
- [Implementation and setup](IMPLEMENTATION.md).

The archived results contain 405 optimal statuses and nine HiGHS IPM crossover-off status-4 outcomes. All 405 optimal-status records pass the archive consistency and feasibility-residual checks. CLP is the second independent LP solver; Gurobi remains optional and untested. The supplied raw LEMON files were independently verified with exact optimal objectives and zero feasibility violations on 19 December ([verification record](experiments/INPUT_VERIFICATION.md)). A second complete 414-run replay in Colab also passed the audit, reproducing every status and all objectives within 1.49e-8 absolute difference; 404/405 optimal-status pairs share iteration counts. The timing archives remain separate. Final team review and demo practice remain.

References: course project Part III; LEMON benchmark https://lemon.cs.elte.hu/trac/lemon/wiki/MinCostFlowData ; SciPy linprog documentation https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html .
