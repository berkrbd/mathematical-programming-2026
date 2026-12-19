# Input verification — 19 December 2026

The three supplied DIMACS files were extracted locally from the user's archive.
No benchmark input files are committed. The exact file names, sizes, node and
arc counts, balanced net supplies, bounds and nonnegative arc costs were
confirmed. SHA-256 identifiers allow teammates to check that their copies match
these particular supplied files (not a checksum published by LEMON).

| File | Bytes | SHA-256 |
|---|---:|---|
| gridgen_8_08a.min | 41696 | `521b1b675d2ccf88359ee877dc24f1f05d6bfea6d388735e3304d97fd403cdeb` |
| gridgen_sr_08a.min | 82681 | `380136cc181e6632887458492cb1dfb0aa72c24b3c01adc0d6ad2f0b26392ac8` |
| road_flow_01_DC_a.min | 645454 | `d994bf7dee7f7447878b584cd721256b1c5f41fdd029db167f1d16079d9dfaf5` |

Run from `part3/` using only Python's standard library:

```bash
python experiments/verify_inputs.py --data data
```

| Instance | Nodes | Arcs | Supply | Independently verified objective | Balance error | Bound error | Minimum residual reduced cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| gridgen_8_08a | 257 | 2056 | 16000 | 141446956 | 0 | 0 | 0 |
| gridgen_sr_08a | 257 | 4112 | 16000 | 70160974 | 0 | 0 | 0 |
| road_flow_01_DC_a | 9559 | 29768 | 9720 | 96472800 | 0 | 0 | 0 |

All three agree exactly with the independent solvers' archived reference
objectives. The verification uses integer arithmetic, lower-bound shifting,
residual capacities and Dijkstra with feasible node potentials. A feasible
flow with nonnegative reduced costs on all residual arcs has no negative-cost
residual cycle and is optimal. Here the original arc costs are nonnegative;
the utility deliberately rejects other inputs. The certificate is valid for
the continuous flow LP as well, because it does not require integer residual
directions. This is **not** a new LP solver timing comparison; it establishes
the reference solutions for the supplied input files.

The original solver suite remains to be replayed with SciPy and CLP in a
compatible environment. Neither was installed in this Windows environment;
an attempted local SciPy installation returned no matching distribution.
