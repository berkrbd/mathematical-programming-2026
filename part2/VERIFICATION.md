# Verification record — 14 December 2026

Inputs: user-supplied NIST text for Gauss1 and DanWood and a pasted Hahn1 text attachment. Gauss1 observations were parsed in order (predictor 1–250); DanWood used the six provided pairs; Markdown fences were removed from Hahn1. All numerical pairs were compared against the earlier transcription using exact float64 equality.

| Dataset | Ordered observations | Maximum absolute difference (x or y) |
|---|---:|---:|
| DanWood | 6 | 0 |
| Gauss1 | 250 | 0 |
| Hahn1 | 236 | 0 |

The supplied starting and certified parameter values and reference RSS values agree with `problems.py`. The 153-run experiment suite was rerun with the supplied numerical data; all three result CSVs were identical at the byte level.

| Output | SHA-256 (both runs) |
|---|---|
| `summary.csv` | `62575c12f35584c48bb72173cb3f2533ae93d5f9e76868edf8d6526f769da0d0` |
| `history.csv` | `f01f51d6a875d60656526390325ce3ac79e7eae89b7490e5fa38c21e932fc565` |
| `validation.csv` | `5693d8b7be86db63949764eef7177fa1c51a3a7094f09b3e442b74ca81760079` |

Final counts: 144/153 reference-accurate; 134/153 gradient-tolerance stops. Recommended Armijo + scaled stopping configuration: 9/9 accurate and 9/9 stopped. The comparison counts repeated control configurations. Raw source observations and temporary reconstructed data files are excluded from the archive. This is not a byte-level verification of the original NIST input files. No runtime benchmark was conducted.
