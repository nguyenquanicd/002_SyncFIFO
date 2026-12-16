"""Retain SyncFIFO full-regression results, coverage points and replay vectors."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import zipfile

from run_verilator import ROOT, hash_file
from summarize_coverage import load_verified, read_points


def collect(ledger, static_result, output, vector_archive):
    rows = [json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines()]
    if len({row["run_id"] for row in rows}) != len(rows):
        raise ValueError("Duplicate campaign receipt")
    tests = []
    rtl_hashes = defaultdict(set)
    code = Counter()
    points = {}
    functional = set()
    wave_docs = []
    with zipfile.ZipFile(vector_archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for row in rows:
            folder = ROOT / "runs" / row["run_id"]
            manifest_file = folder / "run_manifest.json"
            manifest = json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.is_file() else {}
            passed = row["result"] == "pass" and manifest.get("simulation_status") == "pass"
            for entry, digest in manifest.get("inputs", {}).items():
                if entry.startswith("dut/"):
                    rtl_hashes[entry].add(digest)
            artifacts = manifest.get("artifacts", {})
            if "vectors.txt" in artifacts:
                archive.writestr(f"{row['run_id']}.vec", load_verified(folder, manifest, "vectors.txt"))
            if "signals.vcd" in artifacts:
                load_verified(folder, manifest, "signals.vcd")
                wave_docs.append({"run": row["run_id"], "job": row["job"]["job"],
                                  "sha256": artifacts["signals.vcd"],
                                  "window_rows": manifest.get("waveform_window_rows")})
            if "coverage.dat" in artifacts:
                for stamp, attrs, count in read_points(load_verified(folder, manifest, "coverage.dat"), manifest):
                    points[stamp] = attrs
                    if passed:
                        code[stamp] += count
            if passed and "functional_hits.json" in artifacts:
                hits = json.loads(load_verified(folder, manifest, "functional_hits.json"))
                functional.update((bin_id, manifest["configuration"]) for bin_id, count in hits.items() if count > 0)
            tests.append({"run_id": row["run_id"], "job": row["job"], "result": row["result"],
                          "argv": row["argv"], "first_failure": row.get("first_failure"),
                          "error": row.get("error"), "vector_sha256": artifacts.get("vectors.txt"),
                          "simulation_log_sha256": artifacts.get("simulation.txt"),
                          "source_hashes": manifest.get("inputs", {}),
                          "coverage_sha256": artifacts.get("coverage.dat")})
    if any(len(hashes) != 1 for hashes in rtl_hashes.values()):
        raise ValueError("Cannot merge mixed RTL source revisions")
    if not points:
        raise ValueError("No DUT hardware coverage points")

    metrics = defaultdict(Counter)
    by_instance = defaultdict(Counter)
    misses = []
    for stamp, attrs in sorted(points.items()):
        configuration, parameters, digest, _ = stamp
        threshold = max(1, int(attrs.get("s", 1)))
        hit = code[stamp] >= threshold
        metric = attrs["t"]
        instance = attrs["h"]
        for scope in (configuration, "Merged"):
            metrics[scope][metric, "total"] += 1
            if hit:
                metrics[scope][metric, "hit"] += 1
        by_instance[configuration, parameters, instance][metric, "total"] += 1
        if hit:
            by_instance[configuration, parameters, instance][metric, "hit"] += 1
        else:
            name = attrs.get("o", "")
            kind = "parameter_expression_review" if "PARA_SFIFO_" in name else "unclassified"
            misses.append((configuration, dict(parameters), instance, metric, attrs["f"], digest,
                           attrs.get("l", ""), attrs.get("n", ""), name, code[stamp], threshold, kind))
    with (ROOT / "docs/00_plan/functional_bins.csv").open(encoding="utf-8-sig", newline="") as source:
        catalog = {(r["bin_id"], r["configuration"]) for r in csv.DictReader(source)}
    with output.with_suffix(".uncovered.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("config", "tuple", "instance", "metric", "source", "source_sha256", "line",
                         "column", "point", "hits", "threshold", "classification"))
        writer.writerows(misses)
    static = json.loads(static_result.read_text(encoding="utf-8"))
    def values(table):
        return {m: {"hit": table[m, "hit"], "instrumented": table[m, "total"]}
                for m in sorted({item[0] for item in table})}

    final = {
        "tests": tests, "results_by_status": dict(Counter(row["result"] for row in tests)),
        "rtl_sha256": {entry: next(iter(hashes)) for entry, hashes in sorted(rtl_hashes.items())},
        "functional_hits": sorted(catalog & functional), "functional_uncovered": sorted(catalog - functional),
        "code": {scope: values(table) for scope, table in sorted(metrics.items())},
        "instances": [{"configuration": cfg, "tuple": dict(params), "hierarchy": hier,
                       "code": values(table)} for (cfg, params, hier), table in sorted(by_instance.items())],
        "priority_waveforms": wave_docs, "review_items": static,
        "vector_archive": {"name": vector_archive.name, "sha256": hash_file(vector_archive)},
        "coverage_waivers": [],
    }
    with output.with_suffix(".json").open("x", encoding="utf-8") as stream:
        json.dump(final, stream, indent=2)
        stream.write("\n")

    lines = ["# Xác nhận full regression Verilator · 002_SyncFIFO", "",
             f"Ma trận mô phỏng: {len(tests)} job, **{final['results_by_status'].get('pass', 0)} PASS**, "
             f"**{final['results_by_status'].get('fail', 0)} FAIL**. "
             "Chỉ cộng hit từ run PASS có hash khớp. Mẫu số gồm điểm DUT đã instrument.", "",
             f"**Functional coverage: {len(catalog & functional)}/{len(catalog)}.**", "",
             "| Nhóm | Hit / phạm vi |", "|---|---:|"]
    for group in range(1, 7):
        subset = {pair for pair in catalog if pair[0].startswith(f"cg_cov{group:03}_")}
        lines.append(f"| COV-{group:03} | {len(subset & functional)}/{len(subset)} |")
    if catalog - functional:
        lines += ["", "Cặp chưa hit: " + ", ".join(f"`{name}/{cfg}`" for name, cfg in sorted(catalog - functional))]
    lines += ["", "| Cấu hình | Metric | Hit / instrumented | Tỷ lệ |", "|---|---|---:|---:|"]
    for scope, table in final["code"].items():
        for name, value in table.items():
            hit, total = value["hit"], value["instrumented"]
            lines.append(f"| {scope} | {name} | {hit}/{total} | {hit/total:.2%} |")
    lines += ["", "Mẫu số thô chưa áp dụng loại trừ. CSV liệt kê từng điểm chưa hit và đánh dấu ứng viên "
              "biểu thức tham số để kỹ sư xem xét. Chưa có waiver.", "",
              f"Đã thu {len(wave_docs)} waveform testcase ưu tiên và ghi hash trước khi dọn. "
              f"Netlist STA: {static['TEST-015']['reason']}. "
              f"Waveform nguồn: {static['TEST-016']['inventory_count']}/{static['TEST-016']['expected']} cặp file, "
              "chưa tái sinh. TEST-014 xác nhận lint, structural signoff chưa ghi.", "",
              f"[Kết quả theo instance và từng run]({output.with_suffix('.json').name}) · "
              f"[Điểm code chưa phủ]({output.with_suffix('.uncovered.csv').name}) · [Báo cáo bug](bug_report.md)."]
    if any(row["result"] != "pass" for row in tests):
        lines += ["", "## Các job không đạt", "", "| Run | Test | Cấu hình | Mismatch đầu tiên |",
                  "|---|---|---|---|"]
        for row in tests:
            if row["result"] != "pass":
                error = str(row["first_failure"] or row["error"] or "Xem bản ghi verdict")
                lines.append(f"| {row['run_id']} | {row['job']['test']} | {row['job']['configuration']} | "
                             f"{error.replace('|', '&#124;')} |")
    with output.with_suffix(".md").open("x", encoding="utf-8") as stream:
        stream.write("\n".join(lines) + "\n")
    return final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--static-result", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--vectors", type=Path, required=True)
    args = parser.parse_args()
    result = collect(args.ledger, args.static_result, args.output, args.vectors)
    print(result["results_by_status"], "functional:", len(result["functional_hits"]),
          "missing:", len(result["functional_uncovered"]), "merged code:", result["code"]["Merged"])


if __name__ == "__main__":
    main()
