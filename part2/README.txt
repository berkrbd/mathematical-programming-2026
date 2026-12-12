IE415 / IE515 Mathematical Programming — Part II pilot implementation

Files:
 gauss_newton.py — iterative Gauss-Newton algorithm, fixed step and Armijo backtracking
 problems.py — NIST models, analytical Jacobians, data parser and derivative check
 run_tests.py — 27 pilot configurations and CSV output
 results/ — actual pilot outputs (not raw data)

Setup: Python 3 and NumPy (python -m pip install numpy).
Download the original DanWood.dat, Gauss1.dat and Hahn1.dat from NIST:
https://www.itl.nist.gov/div898/strd/nls/nls_main.shtml
Place them in a directory named data alongside the scripts, then run:
 python run_tests.py --data data --out results
The source observations are deliberately NOT included in this ZIP, per the project instructions.

Pilot data provenance: direct container download failed (DNS/network unavailable).
Gauss1 and Hahn1 numerical observations were transcribed from the official NIST
text pages; DanWood used the six observations from the preceding analysis.
All three observation counts and certified RSS values were verified numerically.
For final report reproducibility, rerun using the original NIST downloads.

Pilot settings: alpha=1, max_iter=200, gradient tolerance=1e-8,
linear least-squares subproblem solved using numpy.linalg.lstsq.
Three variants: pure_raw, pure_scaled, armijo_scaled.
Scaled test: max_j |(J^T r)_j|/max(1, ||J[:,j]||_2) <= tol.
Armijo uses c1=1e-4, rho=0.5. The scaled test changes stopping only,
not the search direction. Rank-deficient directions and nonfinite trials
are reported as failures, not silently replaced with a different algorithm.
RSS accuracy and the reported stopping status are distinct.
Residual and Jacobian evaluation counters are interface-call counts;
the model helper currently computes both together, so these are not runtime comparisons.
No timing benchmark or fixed-alpha sweep has been carried out yet.

References:
NIST StRD nonlinear regression datasets (models, starts and certified RSS).
https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Gauss1.dat
https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Hahn1.dat
https://itl.nist.gov/div898/strd/nls/data/daniel_wood.shtml
David Bindel, Cornell CS 6241, February 4, 2025, Gauss-Newton and line search sections.
https://www.cs.cornell.edu/courses/cs6241/2025sp/lec/2025-02-04.html
IE415 Lecture 3, nonlinear least squares, Gauss-Newton, and Armijo sections.
