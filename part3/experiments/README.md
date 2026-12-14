# HiGHS and CLP experiments — 14 December 2026

The archived results contain 18 preliminary baseline runs, 180 controlled runs and 216 one-factor-at-a-time parameter runs. The 396 controlled/specific runs form the main analysis; the 18 preliminary runs are separate. Both solvers receive the same continuous LP: min c^T x, Ax=b, l<=x<=u. Raw LEMON data are excluded.

## Reproduction

From this directory, install NumPy and SciPy (original SciPy version reported as 1.17.0) and the COIN-OR CLP shared library with standard 32-bit CoinBigIndex (e.g. Debian/Ubuntu package coinor-libclp-dev). Put the three original .min or .min.gz files in ../data. Run:

    python reproduce.py --suite baseline
    python reproduce.py --suite controlled
    python reproduce.py --suite specific

The consolidated reproduction script is a refactoring of the experiment scripts, not the exact historical scripts; it has not yet been run end-to-end. Use --resume to continue interrupted output. New output defaults to recheck/ and does not overwrite archived CSVs. Linux CPU affinity and BLAS environment variables constrain controlled runs to one logical CPU; HiGHS also receives threads=1. CLP internal thread count was not independently measured. Timings include different interface overheads and should be interpreted cautiously.

## Design

Three instances; three repetitions per configuration. Controlled suite: HiGHS dual simplex and IPM; CLP dual simplex, primal simplex and barrier; four configurations (presolve on/off at 1e-7, presolve on at 1e-5 and 1e-9). Specific suite: separate primal and dual feasibility tolerances, HiGHS IPM optimality tolerance, crossover, dual edge-weight strategy, and CLP scaling. See CSVs for exact configurations and status values.

## Findings and limitations

The reference objective values are 141446956, 70160974 and 96472800 respectively for gridgen_8_08a, gridgen_sr_08a and road_flow_01_DC_a. Status 0 is optimal in each recorded interface. In the crossover-off tests SciPy reported status 4 (native HiGHS status Unknown, primal solution infeasible according to the reported message); this does NOT imply that the LP instance itself is infeasible. Missing solutions are retained as missing. The exact numerical cause remains unresolved. The CSV archives were reconstructed from the uploaded tabular results, so formatting and floating-point text precision may differ from the original local files.

Remaining: verify reproduction code, generate plots and write final report with inline references. Gurobi and PDLP are optional future extensions, not part of the reported experiments.
