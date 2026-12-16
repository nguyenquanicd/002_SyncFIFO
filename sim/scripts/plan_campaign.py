"""Expand the reviewed SyncFIFO testlist into a deterministic Verilator job matrix."""
import argparse
import csv
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RATIOS = ("1:1", "3:2", "2:3", "1:2", "2:1", "3:7", "7:3", "9:2")
DEFAULTS = {
    "CFG-BASE": (8, 32, 0),
    "CFG-RETIME": (8, 32, 1),
    "CFG-MACRO": (8, 32, 0),
    "CFG-ODD": (5, 32, 0),
    "CFG-MIN": (2, 1, 0),
}
STATIC_TESTS = {"TEST-014", "TEST-015", "TEST-016"}


def variants(case, config):
    depth, width, retime = DEFAULTS[config]
    if case == "TEST-006":
        return product((depth,), (width,), (retime,), RATIOS, (0,))
    if case == "TEST-007":
        depths = (3, 4, 5, 8) if not retime else (5, 6, 7, 8)
        return product(depths, (width,), (retime,), RATIOS, (0,))
    if case == "TEST-008":
        depths = {"CFG-BASE": (2, 3, 5, 7, 8, 12, 16), "CFG-RETIME": (5,),
                  "CFG-MACRO": (5,), "CFG-ODD": (3, 5, 7, 12), "CFG-MIN": (2,)}[config]
        return product(depths, (width,), (retime,), ("1:1",), (0,))
    if case == "TEST-009":
        return product((depth,), (width,), (retime,), ("1:1", "3:2", "2:3"), (0,))
    if case == "TEST-011":
        return [*product((depth,), (width,), (retime,), RATIOS, (0,)),
                (depth, width, retime, "1:1", -2), (depth, width, retime, "1:1", 2)]
    if case == "TEST-012":
        return product((5, 8), (width,), (0, 1), ("1:1",), (0,))
    if case == "TEST-013" and config == "CFG-ODD":
        return ((3, 32, 0, "1:1", 0), (5, 32, 0, "1:1", 0), (16, 64, 0, "1:1", 0))
    if case == "TEST-017":
        return product((2, 3, 5, 8, 12), (width,), (retime,), RATIOS, (0,))
    return ((depth, width, retime, "1:1", 0),)


def expand(rows):
    jobs = []
    reviews = []
    for row in rows:
        case, config = row["spec_test"], row["configuration"]
        if case in STATIC_TESTS:
            reviews.append({"test": case, "configuration": config, "execution": "external_review",
                            "testlist_key": row["test"]})
            continue
        choices = tuple(variants(case, config))
        for seed, (depth, width, retime, ratio, phase) in product(row["seeds"].split(";"), choices):
            phase_tag = f"m{-phase}" if phase < 0 else f"p{phase}"
            tag = (f"{row['test']}_d{depth}_w{width}_r{retime}_"
                   f"{ratio.replace(':', 'x')}_{phase_tag}_s{seed}")
            jobs.append({"job": tag, "test": case, "configuration": config, "tier": row["tier"],
                         "seed": int(seed), "depth": depth, "width": width, "retime": retime,
                         "ratio": ratio, "phase": phase, "timeout": int(row["simulation_timeout_s"])})
    if len({job["job"] for job in jobs}) != len(jobs):
        raise ValueError("Duplicate campaign job identifier")
    return {"schema": 1, "jobs": jobs, "review_items": reviews}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with (ROOT / "docs/00_plan/regression_testlist.csv").open(encoding="utf-8-sig", newline="") as stream:
        matrix = expand(csv.DictReader(stream))
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(matrix, output, indent=2)
        output.write("\n")
    print(f"Planned {len(matrix['jobs'])} simulations and {len(matrix['review_items'])} review items.")


if __name__ == "__main__":
    main()
