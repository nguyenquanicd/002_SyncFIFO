"""Execute the approved SyncFIFO matrix sequentially with source-checked build reuse."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import re
from run_verilator import ROOT, main as run_one

PRIORITY_WAVES = [
    ("TEST-010", "CFG-RETIME"), ("TEST-009", "CFG-RETIME"), ("TEST-012", "CFG-MACRO"),
    ("TEST-002", "CFG-BASE"), ("TEST-007", "CFG-RETIME"), ("TEST-006", "CFG-RETIME"),
    ("ADD-001", "CFG-BASE"), ("TEST-001", "CFG-BASE"), ("TEST-008", "CFG-ODD"),
    ("TEST-011", "CFG-BASE"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", required=True, type=Path)
    parser.add_argument("--prefix", required=True)
    parser.add_argument("--verilator", required=True)
    parser.add_argument("--reuse-ledger", type=Path)
    args = parser.parse_args()
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", args.prefix) is None:
        parser.error("invalid run prefix")
    matrix = json.loads(args.matrix.read_text(encoding="utf-8-sig"))
    jobs = matrix["jobs"]
    builds = {}
    if args.reuse_ledger:
        for line in args.reuse_ledger.read_text(encoding="utf-8").splitlines():
            prior = json.loads(line)
            manifest = ROOT / "runs" / prior["run_id"] / "run_manifest.json"
            if not manifest.is_file():
                continue
            receipt = json.loads(manifest.read_text(encoding="utf-8"))
            if receipt.get("build_status") == "pass" and "reused_build" not in receipt:
                p = receipt["tuple"]
                builds[(bool(p["macro"]), p["depth"], p["width"], p["retime"])] = prior["run_id"]
    results = Counter()
    wave_jobs = {}
    for case, config in PRIORITY_WAVES:
        candidate = next((job for job in jobs if
                          (job["test"], job["configuration"], job["seed"]) == (case, config, 1)), None)
        if candidate and not args.reuse_ledger:
            wave_jobs[candidate["job"]] = len(wave_jobs)
    ordered = sorted(enumerate(jobs, 1), key=lambda pair: (
        wave_jobs.get(pair[1]["job"], len(wave_jobs)), pair[0]
    ))
    output = ROOT / "runs" / f"{args.prefix}_campaign.jsonl"
    with output.open("x", encoding="utf-8") as ledger:
        for ordinal, (index, job) in enumerate(ordered, 1):
            run_id = f"{args.prefix}_{index:04}"
            key = (job["configuration"] == "CFG-MACRO", job["depth"], job["width"], job["retime"])
            argv = [
                "--config", job["configuration"], "--test", job["test"], "--seed", str(job["seed"]),
                "--depth", str(job["depth"]), "--width", str(job["width"]), "--retime", str(job["retime"]),
                "--ratio", job["ratio"], "--phase", str(job["phase"]), "--timeout", str(job["timeout"]),
                "--run-id", run_id, "--verilator", args.verilator, "--current-rtl",
            ]
            if key in builds:
                argv.extend(("--reuse-build", builds[key]))
            if job["job"] in wave_jobs:
                argv.append("--wave")
                if job["test"] in {"TEST-009", "TEST-010", "TEST-012"}:
                    start = {"TEST-009": 320, "TEST-010": 320, "TEST-012": 1046}[job["test"]]
                    argv.extend(("--wave-from", str(start), "--wave-to", str(start + 150)))
            failure = None
            try:
                with redirect_stdout(io.StringIO()):
                    code = run_one(argv)
            except (OSError, RuntimeError, ValueError) as exc:
                failure = str(exc)
                code = 1
            folder = ROOT / "runs" / run_id
            manifest_file = folder / "run_manifest.json"
            manifest = json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.is_file() else {}
            if manifest.get("build_status") == "pass" and "reused_build" not in manifest:
                builds[key] = run_id
            mismatch = None
            log = folder / "simulation.txt"
            if code and log.is_file():
                mismatch = next((line for line in log.read_text(encoding="utf-8", errors="replace").splitlines()
                                 if line.startswith(("MISMATCH", "%Error"))), None)
            status = "pass" if code == 0 else "fail"
            results[status] += 1
            ledger.write(json.dumps({"run_id": run_id, "job": job, "result": status, "error": failure,
                                     "first_failure": mismatch, "argv": argv}, ensure_ascii=False) + "\n")
            ledger.flush()
            if status == "fail" or ordinal in (1, len(jobs)) or ordinal % 25 == 0:
                print(f"{ordinal}/{len(jobs)} pass={results['pass']} fail={results['fail']} {run_id} "
                      f"{failure or mismatch or status}", flush=True)
    print(f"{results['pass']} passed, {results['fail']} failed; {len(matrix['review_items'])} review items.")
    return int(bool(results["fail"]))


if __name__ == "__main__":
    raise SystemExit(main())
