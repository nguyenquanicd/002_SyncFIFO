"""Qualify SyncFIFO comparisons by altering only expected sidecar values."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

SIM = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-run", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if re.fullmatch(r"[A-Za-z0-9_-]+", args.source_run) is None:
        raise ValueError("invalid run name")
    run = SIM / "runs" / args.source_run
    receipt = json.loads((run / "run_manifest.json").read_text(encoding="utf-8"))
    if receipt["simulation_status"] != "pass":
        raise ValueError("oracle qualification requires a passing control")
    source = (run / "vectors.txt").read_bytes()
    if hashlib.sha256(source).hexdigest() != receipt["artifacts"]["vectors.txt"]:
        raise ValueError("vectors changed after the control run")
    build = SIM / "runs" / receipt.get("reused_build", {}).get("run_id", args.source_run)
    executable = build / ("sfifo.exe" if os.name == "nt" else "sfifo")
    build_manifest = json.loads((build / "run_manifest.json").read_text(encoding="utf-8"))
    if hashlib.sha256(executable.read_bytes()).hexdigest() != build_manifest["artifacts"][executable.name]:
        raise ValueError("executable changed after the control run")
    records = [line.split() for line in source.decode("ascii").splitlines()]
    mutations = [
        ("overflow", 14, 2, lambda row: int(row[14], 16) & 0x04),
        ("underflow", 14, 6, lambda row: int(row[14], 16) & 0x40),
        ("read_payload", 13, 0, lambda row: row[3] == "1" and row[8] == "1" and not int(row[12], 16) & 0x10),
    ]
    env = os.environ.copy()
    env.update(receipt["environment"])
    args.output.mkdir()
    results = []
    for name, column, bit, predicate in mutations:
        index = next(i for i, row in enumerate(records) if len(row) == 16 and predicate(row))
        mutated = records[index][:]
        mutated[column] = f"{int(mutated[column], 16) ^ (1 << bit):x}"
        directory = args.output / name
        directory.mkdir()
        vector = directory / "vectors.txt"
        vector.write_text("\n".join(" ".join(mutated if i == index else row)
                                    for i, row in enumerate(records)) + "\n", encoding="ascii")
        result = subprocess.run([str(executable), "+vectors=vectors.txt"], cwd=directory, env=env,
                                capture_output=True, text=True, timeout=60, check=False)
        log = result.stdout + result.stderr
        (directory / "simulation.txt").write_text(log, encoding="utf-8")
        first = next((line for line in log.splitlines() if line.startswith("MISMATCH")), "")
        detected = result.returncode == 0 and "RESULT FAIL" in log and first.startswith(f"MISMATCH row={mutated[0]} ")
        results.append({"mutation": name, "row": int(mutated[0]), "detected": detected, "first": first,
                        "vector_sha256": hashlib.sha256(vector.read_bytes()).hexdigest()})
    (args.output / "mutants.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Checker qualification: {sum(case['detected'] for case in results)}/{len(results)} detected")
    return int(not all(case["detected"] for case in results))


if __name__ == "__main__":
    raise SystemExit(main())
