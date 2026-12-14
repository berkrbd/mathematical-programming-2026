# Part II — Implementation and Experimental Evaluation of Gauss–Newton

IE415 / IE515 Mathematical Programming — Fall 2026

## 1. Mathematical formulation and implementation
We implemented Gauss–Newton for unconstrained nonlinear least squares in Python/NumPy, minimizing F(β)=½‖r(β)‖²₂, where rᵢ(β)=h(xᵢ;β)−yᵢ. Its gradient is Jᵀr and its exact Hessian is JᵀJ+Σᵢrᵢ∇²rᵢ. Gauss–Newton drops the second term and computes a direction d by solving min_d ‖Jd+r‖²₂, then updates β←β+αd. This is consistent with Lecture 3 [1] and the nonlinear least-squares derivation in [2]. The direction is a descent direction when J has full column rank and the gradient is nonzero; a full step need not decrease F. We implemented the nonlinear iteration ourselves, using NumPy only for linear algebra. Analytic Jacobians are supplied for each model. We compare fixed steps with Armijo backtracking, which starts at α=1 and shrinks α←ρα until F(β+αd)≤F(β)+c₁αgᵀd. Default ρ=0.5, c₁=10⁻⁴. The raw stopping test is ‖g‖∞≤τ; our alternative test is max_j |g_j|/max(1,‖J_:,j‖₂)≤τ. The latter changes termination only, not the direction. Rank loss, nonfinite values, non-descent directions, iteration limits and inability to make representable progress are reported explicitly.

## 2. Benchmark design and verification
The NIST StRD datasets [3–6] contain 6, 250 and 236 observations and 2, 8 and 7 parameters, respectively. DanWood is a power law, Gauss1 a decaying exponential plus two Gaussian peaks, and Hahn1 a cubic-over-cubic rational function. Their model functions are listed below. NIST supplies two initial estimates and certified reference parameters. We also start at the certified parameters, as recommended in [3], to examine recognition of a near-solution. The initial observations were transcribed from NIST web text. We then compared all 492 ordered (x,y) pairs against a second copy of the NIST text supplied by a group member and found exact numerical agreement. All 153 runs were repeated; the summary, iteration history and validation CSVs were byte-identical to the initial outputs. Certified RSS values agree within 3×10⁻¹¹ relative error. Complex-step differentiation checks the nine model/start Jacobians (maximum normalized column error below 4×10⁻¹⁶). This verifies numerical content, not the bytes of the original .dat downloads.

**Models:** DanWood: h = β₁x<sup>β₂</sup>; Gauss1: h = β₁ exp(−β₂x) + β₃ exp(−(x−β₄)²/β₅²) + β₆ exp(−(x−β₇)²/β₈²); Hahn1: h = (β₁+β₂x+β₃x²+β₄x³)/(1+β₅x+β₆x²+β₇x³).

| Problem | m × n | Certified RSS | Recomputed RSS |
|---|---:|---:|---:|
| DanWood | 6 × 2 | 0.0043173084083 | 0.004317308408291 |
| Gauss1 | 250 × 8 | 1315.8222432 | 1315.822243203377 |
| Hahn1 | 236 × 7 | 1.5324382854 | 1.532438285361 |

We ran 153 configurations (including repeated controls): 27 baseline runs, 45 fixed-step runs, 36 tolerance runs, 18 linear-algebra runs and 27 Armijo-shrinkage runs. Each setting is evaluated on all three datasets and three starts. Maximum iterations = 200. Default τ=10⁻⁸, direct linear least squares, α=1; other settings are held constant within each comparison. We assess benchmark accuracy separately from the solver's stop flag: relative RSS error ≤10⁻⁶ AND maximum componentwise relative parameter error ≤10⁻³. These are our experimental thresholds, not NIST requirements or guarantees of global optimality. Iterations and residual-interface calls measure work; no runtime speed claim is made because the shared model helper computes both residual and Jacobian. Backtrack totals count rejections preceding accepted updates only.

## 3. Baseline and step-length results
Entries below are accepted iterations; X = inaccurate, ! = accurate but no gradient-tolerance stop. All other entries are accurate and stopped by tolerance.

| Fixed α | DanWood S1/S2 | Gauss1 S1/S2 | Hahn1 S1/S2 | Accurate / 9 (incl. certified) |
|---|---|---|---|---:|
| 0.10 | 199 / 164 | 200! / 200! | 27X / 200! | 8 |
| 0.25 | 74 / 61 | 79 / 80 | 14X / 92 | 8 |
| 0.50 | 31 / 26 | 33 / 33 | 9X / 40 | 8 |
| 1.00 | 5 / 4 | 6 / 6 | 21X / 11 | 8 |
| 1.50 | 26 / 25 | 32 / 34 | 8X / 119X | 7 |

With the raw gradient criterion, only 6/9 runs terminate by tolerance, despite 8/9 being reference-accurate. Column-normalized stopping raises tolerance termination to 8/9 without changing the direction. Hahn1 Start 2 needs 141 accepted steps before a non-descent stop with the raw test, versus 11 steps and a tolerance stop with the scaled test. In Hahn1 Start 1, every fixed step tested fails to match the reference. Armijo with the scaled test reaches all nine reference solutions and terminates by tolerance in each run at τ=10⁻⁸. For Hahn1 Start 1 it accepts reduced steps 0.25 and 0.5, and reaches RSS=1.5324382854 in ten steps (14 residual calls); pure GN reaches rank loss after 21 steps and RSS≈41.40. Small fixed steps are not a universal cure; in the easier problems they slow convergence substantially. These outcomes illustrate the local nature of Gauss–Newton and the value of descent control [1,2].

*Figure 1. Hahn1 Start 1: objective trajectories with and without backtracking. See the PDF and the archived figures, or regenerate with plot_results.py.*

## 4. Tolerance, conditioning and line-search parameters
| Scaled tolerance (Armijo) | Accurate / 9 | Tolerance stops / 9 | Median accepted iterations |
|---|---:|---:|---:|
| 10⁻⁴ | 8 | 9 | 4 |
| 10⁻⁶ | 9 | 9 | 4 |
| 10⁻⁸ | 9 | 9 | 6 |
| 10⁻¹⁰ | 9 | 4 | 7 |

A loose tolerance can be insufficient: DanWood Start 2 at 10⁻⁴ terminates after two steps, with relative RSS error 1.72×10⁻⁶, narrowly missing our accuracy cutoff. Conversely five of nine runs at 10⁻¹⁰ report no numerical progress despite accurate reference agreement. For this experiment 10⁻⁶ and 10⁻⁸ both give 9/9 accuracy and tolerance stops; 10⁻⁸ gives additional accuracy margin, while 10⁻⁶ uses fewer steps. Certified values are rounded and finite precision limits the meaning of excessively strict tolerances. Gauss1's certified start at 10⁻⁸ still uses seven accepted steps and 36 backtracks, demonstrating that good final parameters and efficient recognition are distinct [3].

| Problem | κ₂(J), Start 1 | κ₂(J), Start 2 |
|---|---:|---:|
| DanWood | 21.13 | 25.52 |
| Gauss1 | 1.48×10⁴ | 1.18×10⁴ |
| Hahn1 | 1.25×10¹⁰ | 9.30×10¹⁰ |

The normal equations square the 2-norm condition number for a full-column-rank Jacobian: κ₂(JᵀJ)=κ₂(J)² [7]. Hahn1 Start 2 therefore has a theoretical normal-matrix condition number near 8.65×10²¹. Nevertheless, both direct least squares and normal equations reached the reference and satisfied the scaled stopping test in 9/9 Armijo runs, with identical iteration counts in this environment. We cannot claim the normal equations failed in this test; direct least squares is preferred for numerical reasons. Hahn1's large powers of x, widely varying parameter scales and rational denominator offer plausible explanations for its poor conditioning, but the three problems differ in multiple properties, so this is not an isolated causal test.

Armijo ρ=0.25, 0.50, 0.75 achieved 9/9 accuracy; tolerance stops were 8/9, 9/9, 9/9, respectively. For Hahn1 Start 1, the accepted iteration counts were 13, 10, 10 and residual calls were 17, 14, 14. The results support ρ=0.5 as a reasonable default, not a universal optimum. Overall, 144 of 153 recorded runs meet our accuracy thresholds, with 134 tolerance stops. Since controls are repeated, this is a descriptive run count rather than a statistical success probability.

*Figure 2. Hahn1 fitted curve and residuals, Armijo GN from Start 1. See the PDF and the archived figures, or regenerate with plot_results.py.*

## 5. Conclusion and reproducibility
The recommended configuration for these benchmarks is direct linear least squares, Armijo (α₀=1, ρ=0.5, c₁=10⁻⁴), and scaled stopping at τ=10⁻⁸. All nine reference runs were accurate and met the stopping criterion; the results do not guarantee global convergence or generalize to arbitrary datasets. Install NumPy and Matplotlib, place original NIST files in data/, execute `python run_experiments.py --data data --out results_recheck`, then `python plot_results.py --data data --results results_recheck`. Compare against the verified archived outputs; near-machine-precision stopping behavior may differ across NumPy/LAPACK versions. Raw observations are excluded from the archive, as required by the project.

## References

[1] IE415/IE515, Lecture 3, sections on nonlinear least squares, Gauss–Newton and line search, Fall 2026.

[2] T. A. Driscoll and R. J. Braun, Fundamentals of Numerical Computation, §4.7, Nonlinear least squares. https://tobydriscoll.net/fnc-julia/nonlineqn/nlsq.html

[3] NIST StRD, Nonlinear Least Squares Regression Background Information. https://www.itl.nist.gov/div898/strd/nls/nls_info.shtml

[4] NIST StRD, DanWood. https://www.itl.nist.gov/div898/strd/nls/data/daniel_wood.shtml

[5] NIST StRD, Gauss1. https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Gauss1.dat

[6] NIST StRD, Hahn1. https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Hahn1.dat

[7] T. A. Driscoll and R. J. Braun, Fundamentals of Numerical Computation, §3.2, The normal equations. https://tobydriscoll.net/fnc-julia/leastsq/normaleqns.html
