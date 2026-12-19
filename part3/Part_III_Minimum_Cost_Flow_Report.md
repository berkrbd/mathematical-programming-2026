# Part III – Minimum-Cost Flow: Comparison of LP Solvers

*IE415 / IE515 Mathematical Programming · Fall 2026*

## 1. Mathematical formulation

In this part of the project, we compared two independent linear programming (LP) solvers on minimum-cost flow problems. We wanted to see how solution quality, robustness and computational effort depend on the algorithm, the problem instance and the solver settings. We used the three minimum-cost flow instances specified in the project, which are taken from the LEMON benchmark collection [1]. The experiments were archived on 14 December 2026; the analysis and a full replay in a second environment were done on 19 December 2026.

Consider a directed network with nodes $V$ and arcs $E$. For each arc $e=(i,j)$, $x_e$ is a continuous flow, $c_e$ is its unit cost, and $l_e$ and $u_e$ are its lower and upper capacities. Node $i$ has net supply $b_i$, which is positive at a source and negative at a demand node. Our common model is

$$\min_{x\in\mathbb{R}^{|E|}} \; c^T x \quad \text{s.t.} \quad Ax=b, \quad l\leq x\leq u.$$

The incidence matrix $A$ has a $+1$ at the tail of each arc and a $-1$ at its head, so a self-loop contributes zero to the node balance. Parallel arcs remain separate variables. We keep all balance equations, although their sum is redundant in a balanced connected network, so presolve can exploit this redundancy. Both solvers receive this sparse LP with the original bounds. With integer data, the network incidence matrix is totally unimodular. A feasible bounded instance therefore has an integral optimal extreme point, although we do not impose integrality. The instances are summarized in Table 1.

*Table 1. Test instances and reference objectives.*

| Instance | Nodes | Arcs | Total supply | Reference objective |
|:--|--:|--:|--:|--:|
| gridgen_8_08a (Grid) | 257 | 2,056 | 16,000 | 141,446,956 |
| gridgen_sr_08a (Grid SR) | 257 | 4,112 | 16,000 | 70,160,974 |
| road_flow_01_DC_a (Road DC) | 9,559 | 29,768 | 9,720 | 96,472,800 |

The reference objectives are the initial HiGHS results recorded in the repository, and the independent CLP baseline gives the same values. On 19 December, we also solved the three supplied DIMACS files with an independent integer-arithmetic successive shortest augmenting path verifier. This is not a third LP solver in the benchmark. It reproduced all three objectives exactly, satisfied every balance and bound, and verified nonnegative reduced costs on all residual arcs. This gives an independent optimality check for these inputs (see `experiments/INPUT_VERIFICATION.md`).

## 2. Solvers and experimental setup

We selected HiGHS for its sparse dual revised simplex and interior-point LP implementations [2, 3], and we access it through SciPy's `linprog` interface. COIN-OR CLP is an independent open-source LP engine that supports dual simplex, primal simplex and barrier [4, 5]; we access it through its C interface. The five solver–algorithm combinations therefore represent two LP solvers, not five separate solvers. The experiment suites are listed in Table 2.

*Table 2. Experiment suites.*

| Suite | Factors | Runs |
|:--|:--|--:|
| Preliminary baseline | 2 solvers, dual simplex, presolve on, tolerance $10^{-7}$ | 3 × 2 × 3 = 18 |
| Controlled | 5 methods; presolve on/off at $10^{-7}$, and on at $10^{-5}$/$10^{-9}$ | 3 × 5 × 4 × 3 = 180 |
| Solver-specific | 24 algorithm/parameter settings, one factor at a time | 3 × 24 × 3 = 216 |
| **Total** | Three repeats for each instance–configuration pair | **414** |

In the controlled experiment, we set the primal and dual tolerances together, and HiGHS IPM also receives the same optimality tolerance. The solver-specific experiment changes one factor at a time from presolve on and tolerance $10^{-7}$: the HiGHS dual and IPM primal/dual feasibility tolerances ($10^{-5}$ and $10^{-9}$), the IPM optimality tolerance (same two values), the dual edge-weight strategy (four choices), IPM crossover (on/off), the CLP dual simplex primal/dual tolerances (same two values) and CLP scaling (modes 0–3). In total, there are 10 HiGHS tolerance, four pricing, two crossover, four CLP tolerance and four scaling settings.

The controlled runs used a common logical CPU affinity, with the thread environment variables of the numerical libraries set to 1 and HiGHS `threads=1` forwarded through SciPy. We did not measure the internal thread count of CLP separately, and SciPy's warning only confirms that the option was forwarded, not the effective native thread setting. We keep the preliminary runs separate because they were not run under the same controls.

For each configuration, we compare the median wall time and the observed range over three successful runs instead of picking the best single run. We also compare optimal statuses, reported iteration counts, objective deviations and maximum constraint residuals. Different algorithms count very different operations, and the measured times include different wrapper overheads. For this reason, we treat the timings as descriptive, not as a statistically established ranking of the solver cores.

## 3. Solution quality and robustness

We audited the archived CSV files for the exact expected combinations, repetitions, duplicate keys, finite values and status consistency. For successful solutions, we checked the reported absolute balance residual $\|Ax-b\|_\infty$, the maximum lower/upper bound violation and the relative objective deviation from the reference. The audit uses thresholds of $10^{-6}$ for feasibility and $10^{-8}$ for relative objective agreement. These are our own evaluation thresholds and are different from the solvers' stopping parameters.

*Table 3. Status and accuracy audit of all runs.*

| Suite | Optimal status | Other status | Max objective deviation | Max balance residual | Max bound violation |
|:--|--:|--:|--:|--:|--:|
| Baseline | 18/18 | 0 | 0 | 0 | 0 |
| Controlled | 180/180 | 0 | $2.394 \times 10^{-4}$ | $1.548 \times 10^{-8}$ | $4.906 \times 10^{-8}$ |
| Specific | 207/216 | 9 | 0 | 0 | 0 |
| **Total** | **405/414 (97.8%)** | **9** | | | |

All 405 runs with optimal status pass the audit thresholds. The largest absolute objective deviation is negligible compared with the objective values (the relative deviation is below $10^{-8}$). The tiny residuals come from finite precision and do not mean that the LP optimum changed. These checks use the recorded residuals, not independently recovered flow vectors. All failures come from a single experimental factor: turning off HiGHS IPM crossover (Section 5.3).

## 4. Controlled comparison

### 4.1 Speed and iterations

Table 4 gives the median wall times of the controlled runs with presolve on and tolerance $10^{-7}$. These are not the separate baseline runs.

*Table 4. Median wall time (seconds), presolve on, tolerance $10^{-7}$.*

| Algorithm | Grid | Grid SR | Road DC |
|:--|--:|--:|--:|
| HiGHS dual simplex | 0.0240 | 0.0397 | 0.9401 |
| HiGHS IPM | 0.0318 | 0.0530 | 1.3206 |
| CLP dual simplex | **0.0052** | **0.0061** | **0.4369** |
| CLP primal simplex | 0.0137 | 0.0302 | 0.9188 |
| CLP barrier | 0.0174 | 0.0373 | 1.3729 |

![Figure 1. Median wall time and observed min–max range of three repeats.](report_figures/runtime_comparison.png){width=6.2in}

At the reference settings, CLP dual simplex has the lowest median time of the five methods on all three instances. Compared with HiGHS dual simplex, it needs about 4.6, 6.5 and 2.2 times less wall time on Grid, Grid SR and Road DC, respectively. Road DC has many more nodes and arcs and is the slowest instance for every method. Grid SR has twice as many arcs as Grid, but the runtime of CLP dual simplex barely changes, and its iteration count even decreases from 271 to 237. So the problem size alone is not a reliable predictor of performance; the network structure, the costs and the basis behavior also matter.

On Road DC, HiGHS dual simplex needs 11,442 reported iterations and CLP dual simplex needs 9,606. HiGHS IPM reports only 22 interior-point iterations but is still slower than dual simplex, because solving a linear system at each interior iteration and the crossover step involve different work from simplex pivots. The solver-specific run with crossover on records 2,519 crossover iterations on Road DC. CLP barrier reports its own iteration counter (8,869 at the reference setting), which we do not read as a directly comparable number of interior iterations. SciPy's HiGHS IPM documentation describes the separate crossover counter [6].

### 4.2 Presolve and tolerance

![Figure 2. Median wall-time ratio versus the reference configuration.](report_figures/controlled_sensitivity.png){width=6.2in}

Presolve can make the LP smaller by removing redundant equations, but it has its own cost and may change the bases that the solver visits. For the two smaller grids, turning presolve off reduces the median time of HiGHS dual simplex to 0.57× and 0.33×, and that of CLP dual simplex to 0.65× and 0.58×. On Road DC, however, both dual methods become slower (1.08× and 1.27×), and their iteration counts rise to 12,581 and 10,722. HiGHS IPM is slightly faster on Road DC without presolve, so the effect depends on the method.

Tightening both feasibility tolerances to $10^{-9}$ did not cause any failure in the controlled runs and did not change the objective values in a meaningful way. Most dual simplex iteration counts stay the same, but HiGHS dual simplex on Road DC goes from 11,442 to 11,541 iterations. The runtime does not change monotonically with the tolerance. A tighter stopping rule could increase the work, but small timing differences with identical iteration counts may also be run-to-run noise. HiGHS IPM uses the minimum of the primal and dual feasibility tolerances [7], so equal nominal values do not guarantee that the algorithms or solvers apply identical internal stopping tests.

## 5. Algorithm-specific experiments

### 5.1 Feasibility and optimality tolerances

When we vary the primal and dual tolerances separately, HiGHS dual simplex on Road DC increases to 11,541 iterations when only the dual tolerance is tightened to $10^{-9}$, while the primal tolerance change leaves it at 11,442 iterations. For HiGHS IPM, the reported interior and crossover counts stay at 15/12, 16/25 and 22/2,519 for Grid, Grid SR and Road DC across the individual tolerance changes. The CLP dual iteration counts also stay the same on each instance. The similar final objectives show robustness over this narrow range; they do not show that tolerances never matter.

### 5.2 Pricing (edge weighting)

The edge-weight strategy of dual simplex changes the choice of pivot and therefore the path through the bases. SciPy documents the Dantzig, Devex, exact steepest edge and steepest-devex options [7]. The results are given in Table 5 and Figure 3.

*Table 5. HiGHS dual simplex with different edge-weight strategies.*

| HiGHS dual strategy | Grid iterations | Grid SR iterations | Road DC iterations | Road DC median seconds |
|:--|--:|--:|--:|--:|
| Dantzig | 330 | 380 | 12,754 | 1.5450 |
| Devex | 302 | 327 | **10,869** | 0.8391 |
| Steepest | 310 | 341 | 11,442 | **0.7554** |
| Steepest-devex | 310 | 341 | 11,442 | 0.8152 |

![Figure 3. Median wall time by dual edge-weight strategy.](report_figures/edge_weight_strategy.png){width=6.2in}

Devex needs the fewest iterations on all three instances. It also has the lowest median time on the two grids, but steepest edge is faster on Road DC. Dantzig is the slowest on Road DC and needs the most iterations there. This shows the tradeoff between the quality of a pivot and the cost of each iteration: fewer iterations do not always mean less time.

### 5.3 Crossover

With crossover on, all 9 runs end with optimal status. With crossover off, none of the 9 runs do: SciPy status 4 is recorded in all three repeats of each instance, and the objective and residual fields are missing. The SciPy documentation separates numerical difficulties (status 4) from infeasibility (status 2) [8]. Our earlier experiment notes report an underlying HiGHS "Unknown" status and a message about an infeasible primal solution. The raw messages were not kept in the archived CSV, so the exact numerical cause is still unresolved. The same LP is solved successfully with crossover on and by simplex, so it would be wrong to call the instance infeasible or to conclude that IPM always needs crossover. Failed runs are left out of the runtime summaries; they are not given zero time.

### 5.4 CLP scaling

All four scaling modes give identical objectives and iteration counts on each instance. On Road DC, the median times for modes 0, 1, 2 and 3 are 0.426, 0.431, 0.551 and 0.438 seconds, respectively. Scaling changes the numerical representation of constraints and variables to improve conditioning [4]. Here the network coefficients are already simple ±1 values, so it is not surprising that scaling has no large effect on solution quality, although cost and capacity magnitudes may still matter. Mode 2 is slower in this sample, but without more repeated controlled measurements we do not attribute the difference only to scaling.

## 6. Reproduction in a second environment

On 19 December, we ran the full 414-run design again in a Google Colab Linux CPU runtime, using the consolidated reproduction runner and the three supplied LEMON inputs. The new archive records Python 3.13.18, NumPy 2.4.6, SciPy 1.17.0 and CLP 1.17.9. We keep the two result archives separate: the second environment is a reproducibility check, not extra timing replicates to be pooled with the first.

*Table 6. Comparison of the original and replay archives.*

| Suite | Original optimal | Replay optimal | Status agreements | Max absolute objective difference |
|:--|--:|--:|--:|--:|
| Baseline | 18/18 | 18/18 | 18/18 | 0 |
| Controlled | 180/180 | 180/180 | 180/180 | $1.49 \times 10^{-8}$ |
| Specific | 207/216 | 207/216 | 216/216 | 0 |
| **Total** | **405/414** | **405/414** | **414/414** | $\mathbf{1.49 \times 10^{-8}}$ |

All configuration keys and repeats matched. Each of the 405 successful replay records passed the same objective and feasibility audit, and the nine crossover-off status-4 outcomes occurred in exactly the same configurations. The worst recorded balance and bound residuals in the replay were $1.548 \times 10^{-8}$ and $4.906 \times 10^{-8}$. Among the pairs with optimal status, the reported iteration counts matched in 404/405. The only exception was Road DC, HiGHS dual simplex with Dantzig pricing, repetition 2 (12,754 versus 14,155 iterations). The recorded crossover counts matched in all comparable successful pairs. This is strong evidence that the numerical conclusions are reproducible, although it does not prove identical internal paths or identical flow vectors. Table 7 gives the replay times for the reference configuration.

*Table 7. Replay median wall time (seconds), presolve on, tolerance $10^{-7}$.*

| Algorithm | Grid | Grid SR | Road DC |
|:--|--:|--:|--:|
| HiGHS dual simplex | 0.0209 | 0.0394 | 1.1621 |
| HiGHS IPM | 0.0317 | 0.0574 | 1.7633 |
| CLP dual simplex | **0.0053** | **0.0078** | **0.5692** |
| CLP primal simplex | 0.0118 | 0.0364 | 0.9977 |
| CLP barrier | 0.0236 | 0.0790 | 1.9867 |

CLP dual simplex again has the lowest median time at the reference setting on all three instances. The median paired replay/original time ratios over the trials that were optimal in both runs are 1.49, 1.25 and 1.42 for the baseline, controlled and specific suites, respectively. These ratios reflect the different execution environments and are not solver speedups.

Turning presolve off still helps both dual simplex engines on the two small grids. On Road DC, CLP dual simplex is still slower without presolve (replay ratio 1.32), but the HiGHS dual ratio changes from 1.08 in the original run to 0.91 in the replay, so the direction of this small timing effect is not reproducible. The pricing rankings also change. Devex still needs the fewest pivots, but in the replay the lowest median times belong to steepest edge on Grid, steepest-devex on Grid SR (nearly tied with steepest) and Devex on Road DC. We keep the original tables as historical observations and do not claim a universal timing ranking of the pricing rules. The paired comparison and the runtime metadata are given in `experiments/REPLAY_VERIFICATION.md` and in the separate replay archive.

## 7. Conclusion and limitations

Both solvers solve all three required continuous LPs at the reference settings, and all 180 controlled runs end with optimal status and small feasibility residuals. For these instances, CLP dual simplex is the most promising starting configuration under the archived conditions. Presolve should be tested rather than assumed to help. HiGHS dual simplex is a robust alternative, especially with Devex or steepest-edge pricing in our sample. Turning off crossover was the strongest sensitivity we observed.

The study has some limitations. There are only three related benchmark instances and three timing replicates. The hardware model, the complete native versions and the thread counts were not fully recorded; the historical notes report SciPy 1.17.0. The timing boundaries differ between the wrappers, and the experiment archive was transcribed from uploaded tabular outputs. For these reasons, we do not generalize the solver rankings, make significance claims or treat the iteration count as a common cost measure.

On 19 December, we independently re-aggregated all archived configuration counts and reported numerical fields with `experiments/analyze.py`. We checked the three supplied LEMON files with `experiments/verify_inputs.py`, but the files are not included, as required by the course. The consolidated HiGHS/CLP replay completed successfully in a second Linux runtime, and `experiments/compare_replays.py` validates and compares both archives. The verifier certifies the reference objectives, and the replay confirms the numerical results, but not identical wall times. The original solver flow vectors and native failure messages are not available, and the cause of the crossover-off status-4 outcome remains unresolved. Reproduction instructions are in `experiments/README.md`. Gurobi is only an optional adapter, and we report no Gurobi results.

## References

[1] LEMON, [Minimum cost flow benchmark data](https://lemon.cs.elte.hu/trac/lemon/wiki/MinCostFlowData).

[2] Huangfu, Q. & Hall, J. A. J. (2018). Parallelizing the dual revised simplex method. *Mathematical Programming Computation*, 10, 119–142. <https://doi.org/10.1007/s12532-017-0130-5>

[3] HiGHS, [Solvers documentation](https://ergo-code.github.io/HiGHS/stable/solvers/).

[4] COIN-OR, [CLP user guide](https://www.coin-or.org/Clp/userguide/clpuserguide.html).

[5] COIN-OR, [CLP project repository](https://github.com/coin-or/Clp).

[6] SciPy, [linprog(method='highs-ipm')](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs-ipm.html).

[7] SciPy, [linprog(method='highs') options](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs.html).

[8] SciPy, [scipy.optimize.linprog status codes](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html).

Project files: [mathematical-programming-2026 / part3](https://github.com/berkrbd/mathematical-programming-2026/tree/main/part3), including `mcf.py`, `solvers.py`, `run_experiments.py`, `experiments/` and `IMPLEMENTATION.md`.
