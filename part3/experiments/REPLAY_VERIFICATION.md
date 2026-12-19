# Full HiGHS/CLP replay — 19 December 2026

The user completed the repository's Colab replay notebook with the supplied
LEMON inputs and returned a ZIP of the generated outputs. The original
14 December archive is unchanged. The separate replay archive includes the
exact output CSVs and environment metadata; the analysis was regenerated
locally from those CSVs.

## Record-level audit

| Suite | Rows in each archive | Matching keys | Matching statuses | Optimal in each archive | Max absolute objective difference |
|---|---:|---:|---:|---:|---:|
| Baseline | 18 | 18 | 18 | 18 | 0 |
| Controlled | 180 | 180 | 180 | 180 | 1.49e-8 |
| Specific | 216 | 216 | 216 | 207 | 0 |
| Total | 414 | 414 | 414 | 405 | 1.49e-8 |

All 405 optimal-status replay records pass the original feasibility and
objective thresholds. Across successful replay trials the maximum objective
deviation from the independently verified optimum is 2.393871545791626e-4,
maximum balance residual 1.5483635706914356e-8, and maximum bound violation
4.906016098109082e-8. Every one of the nine crossover-off status-4 failures
recurs; missing solutions are not treated as zero or evidence of LP
infeasibility. No repeated solver flow vectors were saved.

Iteration counts agree among 404/405 successful pairs. The one change is
Road DC, HiGHS dual simplex, Dantzig pricing, repetition 2: 12754 vs 14155.
Numerically comparable crossover iteration fields agree in all successful
pairs. No objective difference exceeds floating-point-scale variation.

## Timing interpretation

CLP dual simplex remains fastest by median wall time in the reference
configuration on all three instances; however the absolute timings vary
between environments. The median paired new/old wall-time ratios are
1.49 (baseline), 1.25 (controlled), 1.42 (specific), using successful pairs.
Do not pool run times or compare these ratios as if hardware were identical.
Presolve off again reduces dual-simplex times on both small grids; the
Road DC HiGHS dual-simplex effect changes direction (1.08 to 0.91), while
CLP dual's slowdown persists (1.27 to 1.32). Edge-weight strategy timing
rankings also vary, even as median iteration counts are reproduced.

## Reproduce the audit

From `part3/`:

```bash
python experiments/analyze.py --source experiments/replay_2026-12-19 --out experiments/replay_2026-12-19/analysis
python experiments/compare_replays.py --new experiments/replay_2026-12-19
```

The recorded environment is Python 3.13.18 on Linux x86-64, NumPy 2.4.6,
SciPy 1.17.0, Matplotlib 3.10.0, CLP 1.17.9+ds-1, at repository commit
`10357dbb625aff3dce64b8f6302ed42ea5a64e36`. See
[environment.json](replay_2026-12-19/environment.json) and
[comparison.json](replay_2026-12-19/comparison.json).

No raw LEMON data are committed. Original and replay results are separate.
