# HiGHS and CLP experiments — 14 December 2026

The archived results contain 18 preliminary baseline runs, 180 controlled runs and 216 one-factor-at-a-time parameter runs. The 396 controlled/specific runs form the main analysis; the 18 preliminary runs are separate. Both solvers receive the same continuous LP: min c^T x, Ax=b, l<=x<=u. Raw LEMON data are excluded.

## Reproduction

From this directory, install NumPy and SciPy (original SciPy version reported as 1.17.0) and the COIN-OR CLP shared library with standard 32-bit CoinBigIndex (e.g. Debian/Ubuntu package coinor-libclp-dev). Put the three original .min or .min.gz files in ../data. Run:

    python reproduce.py --suite baseline
    python reproduce.py --suite controlled
    python reproduce.py --suite specific

The consolidated reproduction script is a refactoring of the experiment scripts, not the exact historical scripts; it was run end-to-end in Colab on 19 December 2026 (414 runs). Use --resume to continue interrupted output. New output defaults to recheck/ and does not overwrite archived CSVs. Linux CPU affinity and BLAS environment variables constrain controlled runs to one logical CPU; HiGHS also receives threads=1. CLP internal thread count was not independently measured. Timings include different interface overheads and should be interpreted cautiously.

## Design

Three instances; three repetitions per configuration. Controlled suite: HiGHS dual simplex and IPM; CLP dual simplex, primal simplex and barrier; four configurations (presolve on/off at 1e-7, presolve on at 1e-5 and 1e-9). Specific suite: separate primal and dual feasibility tolerances, HiGHS IPM optimality tolerance, crossover, dual edge-weight strategy, and CLP scaling. See CSVs for exact configurations and status values.

## Findings and limitations

The reference objective values are 141446956, 70160974 and 96472800 respectively for gridgen_8_08a, gridgen_sr_08a and road_flow_01_DC_a. Status 0 is optimal in each recorded interface. In the crossover-off tests SciPy reported status 4 (native HiGHS status Unknown, primal solution infeasible according to the reported message); this does NOT imply that the LP instance itself is infeasible. Missing solutions are retained as missing. The exact numerical cause remains unresolved. The CSV archives were reconstructed from the uploaded tabular results, so formatting and floating-point text precision may differ from the original local files.

## Archive audit and reporting (19 December 2026)

Run the analysis independently of raw benchmark data or solver installations:

    python -m pip install matplotlib
    python analyze.py
    python analyze.py --no-plots

The audit checks exact configuration/repetition coverage, no duplicates, status counts, finite runtimes, reported feasibility residuals and reference objective agreement. The generated [summary tables and figures](analysis/) are used in the [English report](../REPORT.md).

Validation performed: Python syntax compilation of the Part III code; `reproduce.py --suite baseline --dry-run`, `controlled`, and `specific` plan checks (18, 180, 216 rows); complete archive audit and plot generation. On the archived data 18/18, 180/180 and 207/216 rows respectively return status 0; the other 9 are crossover-off status 4. The archive audit is not an independent recalculation of flow vectors. The three supplied input files were subsequently checked with an independent exact minimum-cost-flow verifier: see [input verification](INPUT_VERIFICATION.md). A complete second 414-run execution was performed in Colab on 19 December; all 414 statuses matched, all successful objective values matched within 1.49e-8, and all nine crossover-off status-4 outcomes recurred. See [replay verification](REPLAY_VERIFICATION.md), [recorded output](replay_2026-12-19/) and [Colab notebook](replay_colab.ipynb). Keep the two timing archives separate. Gurobi and PDLP remain optional extensions, not part of the reported experiments.
