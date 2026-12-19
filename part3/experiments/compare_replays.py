"""Compare archived and replayed trial records by their exact experimental key.

Usage from part3/: python experiments/compare_replays.py --new replay
No raw benchmark files or solver installations are needed.
"""
from pathlib import Path
import argparse
import csv
import json
import statistics
from collections import Counter
from analyze import audit

HERE = Path(__file__).resolve().parent


def load(path, suite):
    cols = ["instance", "solver", "method", "repeat"] + (
        ["parameter", "value"] if suite == "specific" else ["presolve", "tolerance"])
    out = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = tuple(row[c] for c in cols)
            assert key not in out, key
            out[key] = row
    return out


def numeric(r, field):
    value = r.get(field, "")
    return None if value is None or value.strip() == "" else float(value)


def compare(old, new):
    result = {}
    for suite in ("baseline", "controlled", "specific"):
        # Validate both archives against the same coverage and feasibility rules.
        audit(suite, old)
        audit(suite, new)
        a, b = load(old / (suite + ".csv"), suite), load(new / (suite + ".csv"), suite)
        assert a.keys() == b.keys()
        good = [k for k in a if a[k]["status"] == b[k]["status"] == "0"]
        changed_iterations = [
            {"key": k, "old": numeric(a[k], "iterations"), "new": numeric(b[k], "iterations")}
            for k in good if numeric(a[k], "iterations") != numeric(b[k], "iterations")]
        changed_crossover = [
            {"key": k, "old": numeric(a[k], "crossover_iterations"), "new": numeric(b[k], "crossover_iterations")}
            for k in good if numeric(a[k], "crossover_iterations") != numeric(b[k], "crossover_iterations")]
        result[suite] = {
            "records": len(a),
            "old_status_counts": dict(Counter(r["status"] for r in a.values())),
            "new_status_counts": dict(Counter(r["status"] for r in b.values())),
            "status_agreement": sum(a[k]["status"] == b[k]["status"] for k in a),
            "joint_optimal": len(good),
            "max_objective_difference": max(abs(numeric(a[k], "objective") - numeric(b[k], "objective")) for k in good),
            "new_max_balance_error": max(numeric(b[k], "balance_error") for k in good),
            "new_max_bound_error": max(numeric(b[k], "bound_error") for k in good),
            "iteration_differences": changed_iterations,
            "crossover_iteration_differences": changed_crossover,
            "median_paired_wall_time_ratio_new_over_old": statistics.median(
                numeric(b[k], "wall_seconds") / numeric(a[k], "wall_seconds") for k in good
            ),
        }
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--old", type=Path, default=HERE)
    parser.add_argument("--new", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = json.dumps(compare(args.old, args.new), indent=2)
    if args.out:
        args.out.write_text(result + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
