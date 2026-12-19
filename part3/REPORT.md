# Part III — Minimum-Cost Flow: comparison of LP solvers

**IE415 / IE515 Mathematical Programming — Fall 2026**  
**Resul & Eray — course project**  
Experiment archive: 14 December 2026; analysis and full independent-environment replay: 19 December 2026.

## 1. Formulation and experimental purpose

We investigate how the solution quality, robustness and computational effort of two independent linear programming solvers depend on the algorithm, the problem instance and solver settings. We use the three minimum-cost-flow instances specified in the course project and attributed to the [LEMON benchmark collection](https://lemon.cs.elte.hu/trac/lemon/wiki/MinCostFlowData).

Let a directed network have nodes \(V\) and arcs \(E\). For each arc \(e=(i,j)\), \(x_e\) is a continuous flow, \(c_e\) is its unit cost, and \(l_e,u_e\) are its lower and upper capacities. Node \(i\) has net supply \(b_i\) (positive at a source, negative at a demand node). Our common model is

$$
\begin{aligned}
\min_{x\in\mathbb{R}^{|E|}}\quad &c^T x\\
\text{s.t.}\quad & Ax=b,\\
&l\leq x\leq u.
\end{aligned}
$$

The incidence matrix has a +1 at each arc's tail and a −1 at its head; a self-loop contributes zero to node balance. Parallel arcs remain separate variables. We retain all balance equations, although their sum is redundant in a balanced connected network, so presolve can exploit redundancy. This sparse LP and the original bounds are supplied to both engines. With integer data, the network incidence matrix is totally unimodular; a feasible bounded instance admits an integral optimal extreme point, although we do not impose integrality.

| Instance | Nodes | Arcs | Total supply | Reference objective |
|---|---:|---:|---:|---:|
| gridgen_8_08a (Grid) | 257 | 2,056 | 16,000 | 141,446,956 |
| gridgen_sr_08a (Grid SR) | 257 | 4,112 | 16,000 | 70,160,974 |
| road_flow_01_DC_a (Road DC) | 9,559 | 29,768 | 9,720 | 96,472,800 |

Reference objectives are the initial HiGHS results recorded in the repository, corroborated by the independent CLP baseline. On 19 December, the three supplied DIMACS files were additionally solved by an independent integer-arithmetic successive shortest augmenting path verifier (not a third LP solver benchmark). It reproduced all three objectives exactly, satisfied every balance and bound, and verified nonnegative reduced costs on all residual arcs. This is an independent optimality check for these inputs; see [input verification](experiments/INPUT_VERIFICATION.md).

## 2. Solver selection and design

HiGHS was selected for its sparse dual revised simplex and interior-point LP implementations (Huangfu & Hall, 2018; [HiGHS documentation](https://ergo-code.github.io/HiGHS/stable/solvers/)). We access it through SciPy's `linprog` interface. COIN-OR CLP is an independent open-source LP engine supporting dual simplex, primal simplex and barrier ([CLP user guide](https://www.coin-or.org/Clp/userguide/clpuserguide.html); [CLP project](https://github.com/coin-or/Clp)). It is accessed using its C interface. Five solver–algorithm combinations therefore represent two LP solvers, not five separate solvers.

| Suite | Factors | Runs |
|---|---|---:|
| Preliminary baseline | 2 solvers, dual simplex, presolve on, tolerance 10⁻⁷ | 3 × 2 × 3 = 18 |
| Controlled | 5 methods; presolve on/off at 10⁻⁷, and on at 10⁻⁵/10⁻⁹ | 3 × 5 × 4 × 3 = 180 |
| Solver-specific | 24 algorithm/parameter settings (below), one factor at a time | 3 × 24 × 3 = 216 |
| **Total** | Three repeats for each instance–configuration pair | **414** |

The controlled experiment sets the primal and dual tolerances together; HiGHS IPM additionally receives the same optimality tolerance. The specific experiment changes one factor from presolve on and tolerance 10⁻⁷: HiGHS dual and IPM primal/dual feasibility tolerances (10⁻⁵ and 10⁻⁹), IPM optimality tolerance (same two values), dual edge-weight strategy (four choices), IPM crossover (on/off), CLP dual simplex primal/dual tolerances (same two values), and CLP scaling (modes 0–3). The total is 10 HiGHS tolerance, four pricing, two crossover, four CLP tolerance and four scaling settings.

The controlled runs archived a common logical CPU affinity, with numerical-library thread environment variables set to 1 and HiGHS `threads=1` forwarded through SciPy. CLP's internal thread count was not independently measured; SciPy's warning confirms forwarding, not the effective native thread setting. The preliminary runs are kept separate because they were not governed by the same controls.

We compare median wall time and the observed range over three successful runs, rather than selecting the best individual run; we also compare optimal statuses, reported iteration counts, objective deviations and maximum constraint residuals. Different algorithms count fundamentally different operations, and measured times include unequal wrapper overheads. Consequently timings are descriptive, not a statistically established or solver-core ranking.

## 3. Results: quality and robustness

The archived CSVs were audited for the exact expected combinations, repetitions, duplicate keys, finite values and status consistency. For successful solutions we checked the reported absolute balance residual \(\|Ax-b\|_\infty\), maximum lower/upper bound violation, and relative objective deviation from the reference. The audit uses thresholds of 10⁻⁶ for feasibility and 10⁻⁸ for relative objective agreement (distinct from solver-specific stopping parameters).

| Suite | Optimal status | Other status | Max objective deviation | Max balance residual | Max bound violation |
|---|---:|---:|---:|---:|---:|
| Baseline | 18/18 | 0 | 0 | 0 | 0 |
| Controlled | 180/180 | 0 | 2.394 × 10⁻⁴ | 1.548 × 10⁻⁸ | 4.906 × 10⁻⁸ |
| Specific | 207/216 | 9 | 0 | 0 | 0 |
| **Total** | **405/414 (97.8%)** | **9** | | | |

All 405 optimal-status rows pass the audit thresholds. The largest absolute objective deviation is negligible compared with the objectives (relative deviation below 10⁻⁸). Tiny residuals arise in finite precision and are not evidence of a material change in the LP optimum. These checks apply to recorded residuals, not to independently recovered flow vectors. The failures are confined to one experimental factor: disabling HiGHS IPM crossover (§5).

## 4. Controlled comparison: speed, iterations and shared settings

The following table reports median wall time (seconds) with presolve on at 10⁻⁷. These are controlled results, not the separate baseline.

| Algorithm | Grid | Grid SR | Road DC |
|---|---:|---:|---:|
| HiGHS dual simplex | 0.0240 | 0.0397 | 0.9401 |
| HiGHS IPM | 0.0318 | 0.0530 | 1.3206 |
| CLP dual simplex | **0.0052** | **0.0061** | **0.4369** |
| CLP primal simplex | 0.0137 | 0.0302 | 0.9188 |
| CLP barrier | 0.0174 | 0.0373 | 1.3729 |

![Median wall time and observed min–max range of three repeats](experiments/analysis/runtime_comparison.svg)

CLP dual simplex has the lowest median among the five methods on all three instances at the reference settings. Compared with HiGHS dual simplex it takes about 4.6, 6.5 and 2.2 times less wall time respectively. Road DC has many more nodes/arcs and is the slowest instance for every method. Grid SR doubles the number of arcs relative to Grid, but CLP dual simplex barely changes in runtime and actually decreases from 271 to 237 iterations. Thus dimension alone is not a reliable predictor of performance; network structure, costs and basis behavior also matter.

For Road DC, HiGHS dual simplex requires 11,442 reported iterations and CLP dual 9,606. HiGHS IPM reports only 22 interior-point iterations, yet is slower than dual simplex; solving linear systems at each interior iteration and crossover involve different work from simplex pivots. The solver-specific crossover-on run records 2,519 crossover iterations on Road DC. CLP barrier reports its own iteration counter (8,869 at the reference setting); we do not interpret it as a directly comparable number of interior iterations. See SciPy's [HiGHS IPM documentation](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs-ipm.html) for the separate crossover counter.

### Presolve and tolerance

![Median wall-time ratio versus reference configuration](experiments/analysis/controlled_sensitivity.svg)

Presolve removal of redundant equations or preprocessing can reduce the LP, but also adds its own cost and may change the basis encountered. For the two smaller grids, switching presolve off reduces HiGHS dual-simplex median time to 0.57× and 0.33×, and CLP dual-simplex time to 0.65× and 0.58×. In contrast, Road DC becomes slower for both dual methods (1.08× and 1.27×); their iteration counts rise to 12,581 and 10,722. HiGHS IPM shows a small Road DC improvement without presolve, so the effect is method dependent.

Tightening both feasibility tolerances to 10⁻⁹ caused no controlled-run failure and did not materially change objective values. Most dual-simplex iteration counts remain unchanged, but Road DC HiGHS dual increases from 11,442 to 11,541. Runtime does not vary monotonically with tolerance: tighter termination could increase work, yet small timing differences with identical iteration counts may instead reflect run-to-run noise. HiGHS IPM uses the minimum of primal and dual feasibility tolerances ([SciPy HiGHS options](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs.html)), so equal nominal values do not ensure algorithms or solvers apply identical internal stopping tests.

## 5. Algorithm-specific experiments

**Feasibility and optimality tolerances.** The separate primal and dual tolerances reveal that HiGHS dual simplex on Road DC increases iterations to 11,541 when the dual tolerance alone is tightened to 10⁻⁹, whereas the primal tolerance change leaves 11,442 iterations. For HiGHS IPM the reported interior and crossover counts remain 15/12, 16/25 and 22/2,519 across the individual tolerance variations for Grid, Grid SR and Road DC. CLP dual iterations also remain unchanged on each instance. Similar final objectives support robustness over this narrow range, not an assertion that tolerances never matter.

**Pricing / edge weighting.** The dual simplex edge-weight strategy changes the choice of pivot and the path through bases. Dantzig, Devex, exact steepest edge and steepest-devex are documented in [SciPy's options](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs.html).

| HiGHS dual strategy | Grid iterations | Grid SR iterations | Road DC iterations | Road DC median seconds |
|---|---:|---:|---:|---:|
| Dantzig | 330 | 380 | 12,754 | 1.5450 |
| Devex | 302 | 327 | **10,869** | 0.8391 |
| Steepest | 310 | 341 | 11,442 | **0.7554** |
| Steepest-devex | 310 | 341 | 11,442 | 0.8152 |

![Median wall time by dual edge-weight strategy](experiments/analysis/edge_weight_strategy.svg)

Devex needs the fewest iterations on all three instances. It also has the lowest median time for the two grids, but steepest edge is faster on Road DC. Dantzig is slowest on Road DC and needs the most iterations. This illustrates the tradeoff between pivot quality and the computational cost of each iteration; fewer iterations need not imply less time.

**Crossover.** Turning crossover on gives 9/9 optimal statuses. Turning it off gives 0/9; SciPy status 4 is recorded in all three repeated trials of each instance, with objective and residual fields missing. The SciPy documentation distinguishes numerical difficulties (status 4) from infeasibility (status 2) ([linprog status documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html)). The historical experiment notes report an underlying HiGHS Unknown status and a message about an infeasible primal solution. The raw messages were not retained in the archived CSV, so the exact numerical cause is unresolved. The same LP is solved successfully with crossover on and by simplex; it would be incorrect to label the instance infeasible or infer that IPM universally requires crossover. Failed executions are excluded from successful-runtime summaries, not assigned zero time.

**CLP scaling.** All four scaling modes produce identical objectives and iteration counts per instance. Road DC median times for modes 0, 1, 2 and 3 are 0.426, 0.431, 0.551 and 0.438 seconds, respectively. Scaling can modify the numerical representation of constraints and variables to improve conditioning ([CLP user guide](https://www.coin-or.org/Clp/userguide/clpuserguide.html)); here, network coefficients are already simple ±1 values, so the lack of a large solution-quality effect is unsurprising, while cost and capacity magnitudes may still matter. Mode 2 is slower in this sample; without additional repeated controlled measurements we do not attribute the difference solely to scaling.

## 6. Reproduction in a second environment

The entire 414-run design was executed again on 19 December in a Google Colab Linux CPU runtime using the consolidated reproduction runner and the three supplied LEMON inputs. The new archive records Python 3.13.18, NumPy 2.4.6, SciPy 1.17.0, and CLP 1.17.9. The two result archives are kept separate; the second environment is a reproducibility check, not an additional set of timing replicates to pool with the first.

| Suite | Original optimal | Replay optimal | Status agreements | Max absolute objective difference |
|---|---:|---:|---:|---:|
| Baseline | 18/18 | 18/18 | 18/18 | 0 |
| Controlled | 180/180 | 180/180 | 180/180 | 1.49 × 10⁻⁸ |
| Specific | 207/216 | 207/216 | 216/216 | 0 |
| **Total** | **405/414** | **405/414** | **414/414** | **1.49 × 10⁻⁸** |

All configuration keys and repeats matched. Each of the 405 successful replay records passed the same objective and feasibility audit; the nine crossover-off status-4 outcomes occurred in exactly the same configurations. The worst recorded balance and bound residuals in the replay were 1.548 × 10⁻⁸ and 4.906 × 10⁻⁸. Among optimal-status pairs, reported iteration counts matched in 404/405; the single exception was Road DC, HiGHS dual simplex with Dantzig pricing, repetition 2 (12,754 versus 14,155 iterations). Recorded crossover counts matched numerically in all comparable successful pairs. This is strong evidence of reproducibility of the numerical conclusions, while not proving identical internal paths or identical flow vectors.

The following are median wall times (seconds) for the replay reference configuration (presolve on, tolerance 10⁻⁷).

| Algorithm | Grid | Grid SR | Road DC |
|---|---:|---:|---:|
| HiGHS dual simplex | 0.0209 | 0.0394 | 1.1621 |
| HiGHS IPM | 0.0317 | 0.0574 | 1.7633 |
| CLP dual simplex | **0.0053** | **0.0078** | **0.5692** |
| CLP primal simplex | 0.0118 | 0.0364 | 0.9977 |
| CLP barrier | 0.0236 | 0.0790 | 1.9867 |

CLP dual simplex again has the lowest reference-setting median on all three instances. The median paired replay/original time ratios across jointly optimal trials are 1.49, 1.25 and 1.42 for baseline, controlled and specific, respectively; these ratios reflect different execution environments and are not solver speedups.

Presolve-off effects on the two small grids remain favorable for both dual-simplex engines. Road DC CLP dual remains slower without presolve (replay ratio 1.32), but the HiGHS dual ratio changes from 1.08 in the original run to 0.91 in the replay; therefore the direction of this modest timing effect is not reproducible. Pricing rankings also change: Devex has the fewest pivots, but the lowest median times in the replay belong to steepest edge on Grid, steepest-devex on Grid SR (nearly tied with steepest), and Devex on Road DC. We retain the original tables as historical observations and avoid a universal timing ranking of pricing rules.

See [replay verification](experiments/REPLAY_VERIFICATION.md) and the separate replay archive for paired comparison results and the runtime metadata.

## 7. Conclusion and limitations

Both independent engines solve all three required continuous LPs at the reference settings, and all 180 controlled runs return optimal status with small feasibility residuals. For these instances, CLP dual simplex is the most promising starting configuration under the archived conditions; presolve should be tested rather than assumed beneficial. HiGHS dual simplex offers a robust alternative, especially with Devex or steepest-edge pricing in this sample. The crossover-off failure is the strongest observed sensitivity.

There are only three related benchmark instances and three timing replicates. Hardware model, complete native versions and thread counts were not fully recorded; SciPy 1.17.0 was reported in the historical notes. Timing boundaries differ between wrappers, and the experiment archive was transcribed from uploaded tabular outputs. Therefore we avoid generalizing solver rankings, making significance claims, or treating iteration count as a common cost metric.

All archived configuration counts and reported numerical fields were independently re-aggregated on 19 December using `experiments/analyze.py`. The three supplied LEMON files were checked independently using `experiments/verify_inputs.py`, but they are not included per course requirements. The consolidated HiGHS/CLP replay completed successfully in a second Linux runtime; `experiments/compare_replays.py` validates and compares both archives. The verifier certifies the reference objectives, and the replay corroborates the numerical experiment results, not identical wall time. Original solver flow vectors and native failure messages remain unavailable. The cause of the crossover-off status-4 outcome remains unresolved. See [experiment instructions](experiments/README.md) for reproduction. Gurobi is an optional adapter only and no Gurobi results are reported.

**Reference:** Huangfu, Q., & Hall, J. A. J. (2018). Parallelizing the dual revised simplex method. *Mathematical Programming Computation, 10*, 119–142. https://doi.org/10.1007/s12532-017-0130-5. Additional software and benchmark references are linked where used.
