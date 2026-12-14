# Part II — Verified experiments (14 December 2026)

The technical study is complete: 153 runs including repeated controls, 144 reference-accurate and 134 gradient-tolerance stops. The recommended Armijo + scaled stopping configuration achieved 9/9 accuracy and 9/9 stops. The solver does not use the certified answers as its stopping rule.

## Files currently in GitHub

- [English report (Markdown)](REPORT.md)
- [Verification record](VERIFICATION.md)
- [Aggregated results for all 17 settings](results_full/aggregate_summary.csv)
- [Jacobian and RSS validation](results_full/validation.csv)
- [Run metadata](results_full/metadata.json)
- `gauss_newton.py`, `problems.py`, `run_tests.py`: solver, analytic models, and pilot suite.
- `run_experiments.py`, `plot_results.py`: full experiment suite and figure generation.
- `results/`: preserved original pilot outputs.

The separately prepared final archive also contains the complete per-run summary, iteration histories, six PNG figures and English PDF; the Turkish study PDF is separate. These larger files have not yet been transferred to GitHub. The report text and aggregate results above are available now. No raw input data are committed.

## Reproduce locally

Python 3; install dependencies with `python -m pip install -r requirements.txt`. Download DanWood.dat, Gauss1.dat and Hahn1.dat from the [NIST collection](https://www.itl.nist.gov/div898/strd/nls/nls_main.shtml) and put them into `data/` next to the scripts. Run from part2:

```bash
python run_experiments.py --data data --out results_recheck --provenance "Original NIST .dat files downloaded by group member"
python plot_results.py --data data --results results_recheck
```

Do not overwrite the archived pilot or verified results. The verification compared all 492 numeric observations with the supplied NIST text, not the original files byte for byte. Near-machine-precision stopping decisions can vary with the NumPy/LAPACK environment. No runtime benchmark was conducted. See REPORT.md for methodology, references and limits.

## Archive integrity

The [SHA-256 manifest](ARCHIVE_SHA256.txt) records the exact ten remaining files from the prepared upload archive. After uploading, run `sha256sum -c part2/ARCHIVE_SHA256.txt` from the repository root (Git Bash on Windows), or compare individual files using PowerShell `Get-FileHash`. The CSV attributes preserve original line endings for byte-level verification. This manifest is not evidence that the pending files have already been uploaded.
