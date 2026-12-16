"""Summarize SHA-verified Verilator pilot receipts without crediting failed runs."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
POINT = re.compile(r"^C '(.*)' (\d+)$")


def load_verified(folder, manifest, name):
    data = (folder / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != manifest["artifacts"].get(name):
        raise ValueError(f"Hash mismatch: {folder / name}")
    return data


def read_points(raw, manifest):
    for record in raw.decode("utf-8").splitlines():
        if not record.startswith("C "):
            continue
        match = POINT.fullmatch(record)
        if not match:
            raise ValueError(f"Unknown raw coverage point format: {record[:60]}")
        fields, count = match.groups()
        attrs = dict(field.split("\x02", 1) for field in fields.split("\x01") if field)
        source = attrs.get("f", "").replace("\\", "/")
        if not source.startswith("dut/"):
            continue
        hierarchy = attrs.get("h", "")
        if not hierarchy or "*" in hierarchy:
            raise ValueError(f"Source has no unique hierarchy: {source}")
        attrs["f"] = source
        file_hash = manifest["inputs"][source]
        stamp = (manifest["configuration"], tuple(sorted(manifest["tuple"].items())), file_hash,
                 tuple(sorted(attrs.items())))
        yield stamp, attrs, int(count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    counts = Counter()
    detail = {}
    accepted, skipped = [], []
    functional = set()
    for run_id in args.runs:
        folder = ROOT / "runs" / run_id
        manifest = json.loads((folder / "run_manifest.json").read_text(encoding="utf-8"))
        if manifest.get("simulation_status") != "pass" or manifest.get("qualification"):
            skipped.append(run_id)
            continue
        raw = load_verified(folder, manifest, "coverage.dat")
        observations = load_verified(folder, manifest, "functional_hits.json")
        for key, attrs, count in read_points(raw, manifest):
            counts[key] += count
            detail[key] = attrs
        functional.update((name, manifest["configuration"]) for name, hits in json.loads(observations).items() if hits)
        accepted.append(run_id)

    if not accepted or not detail:
        raise ValueError("No verified passing simulation runs with DUT coverage")
    denominators = defaultdict(Counter)
    instance_denominators = defaultdict(Counter)
    csv_path = args.output.with_suffix(".points.csv")
    fields = ["configuration", "tuple", "instance", "metric", "file", "line", "point", "count", "threshold", "status"]
    with csv_path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        for key, attrs in sorted(detail.items()):
            cfg, params, _, _ = key
            metric, instance = attrs["t"], attrs["h"]
            threshold = max(1, int(attrs.get("s", 1)))
            covered = counts[key] >= threshold
            denominators["Merged instrumented tuples"][metric, "total"] += 1
            denominators[cfg][metric, "total"] += 1
            instance_denominators[cfg, params, instance][metric, "total"] += 1
            if covered:
                denominators["Merged instrumented tuples"][metric, "hit"] += 1
                denominators[cfg][metric, "hit"] += 1
                instance_denominators[cfg, params, instance][metric, "hit"] += 1
            writer.writerow([cfg, dict(params), instance, metric, attrs["f"], attrs.get("l"), attrs.get("o"),
                             counts[key], threshold, "hit" if covered else "uncovered_pending_analysis"])

    with (ROOT / "docs/00_plan/functional_bins.csv").open(encoding="utf-8-sig", newline="") as stream:
        universe = {(row["bin_id"], row["configuration"]) for row in csv.DictReader(stream)}
    metric_set = sorted({metric for data in denominators.values() for metric, _ in data})
    lines = ["# Coverage pilot SyncFIFO", "",
             "Chỉ tính các pilot qua scoreboard và kiểm tra hash artifact. Mọi cấu hình chưa chạy giữ trạng thái chưa đo.",
             "", "Run được tính: " + ", ".join(f"`{r}`" for r in accepted),
             "Run bỏ qua vì không đạt: " + ", ".join(f"`{r}`" for r in skipped), "",
             "| Scope | Metric | Hit / instrumented points | Coverage |", "|---|---|---:|---:|"]
    for name, items in [*sorted(denominators.items()), *sorted(instance_denominators.items())]:
        for metric in metric_set:
            total, hit = items[metric, "total"], items[metric, "hit"]
            if total:
                lines.append(f"| {name} | {metric} | {hit}/{total} | {hit/total:.2%} |")
    lines += ["", "Pilot chưa xuất điểm FSM native. Bin trạng thái do checker quan sát được theo dõi riêng dưới COV-006.",
              "", f"Bin/cấu hình chức năng dương: **{len(functional & universe)}/{len(universe)}**.", "",
              "| Nhóm | Hit / planned |", "|---|---:|"]
    for group in range(1, 7):
        subset = {pair for pair in universe if pair[0].startswith(f"cg_cov{group:03}_")}
        lines.append(f"| COV-{group:03} | {len(subset & functional)}/{len(subset)} |")
    lines += ["", f"Điểm thô theo instance: [{csv_path.name}]({csv_path.name}).",
              "Điểm chưa hit đang chờ phân loại. Không có điểm nào được trừ khỏi mẫu số."]
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
