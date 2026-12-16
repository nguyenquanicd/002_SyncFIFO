"""Collect the static and artifact-inventory portion of the SyncFIFO regression."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

SIM = Path(__file__).resolve().parents[1]
PROJECT = SIM.parent
COMMON = PROJECT.parent / "000_Common"
PARAMETERS = {
    "CFG-BASE": (8, 32, 0, 0), "CFG-RETIME": (8, 32, 1, 0), "CFG-MACRO": (8, 32, 0, 1),
    "CFG-ODD": (5, 32, 0, 0), "CFG-MIN": (2, 1, 0, 0),
}
PARAMETER_NAMES = ("DEPTH", "DATA_W", "PTR_RETIME", "MEM_USE_MACRO")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verilator", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sources = sorted((PROJECT / "rtl").glob("*.sv"))
    macro_sources = [COMMON / "rtl_lib/m_vlsit_sfifo_ram_macro.sv",
                     COMMON / "rtl_cells/VLSIT_CELL_SRAM_1W1R.sv"]
    lint = []
    with args.log.open("x", encoding="utf-8") as log:
        for config, values in PARAMETERS.items():
            command = [str(args.verilator), "--lint-only", "-Wall", "-Wno-fatal",
                       "--top-module", "m_vlsit_sfifo_top"]
            command.extend(f"-G PARA_SFIFO_{key}={value}".replace("-G ", "-G")
                           for key, value in zip(PARAMETER_NAMES, values))
            command.extend(str(p) for p in sources + (macro_sources if values[3] else []))
            result = subprocess.run(command, cwd=SIM, text=True, capture_output=True, timeout=60, check=False)
            diagnostic = result.stdout + result.stderr
            log.write(f"=== {config} [{result.returncode}] ===\n{diagnostic}\n")
            lint.append({"configuration": config, "command": command, "exit": result.returncode,
                         "warnings": [line for line in diagnostic.splitlines() if line.startswith("%Warning")]})
    figures = PROJECT / "spec" / "VLSIT_SYNC_FIFO_HDS" / "figures" / "waveforms"
    matches = {}
    for svg in sorted(figures.glob("sfifo_wf*.svg")):
        number = int(re.match(r"sfifo_wf(\d+)_", svg.name).group(1))
        source = svg.with_suffix(".json")
        if source.is_file():
            json.loads(source.read_text(encoding="utf-8-sig"))
            matches[number] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (svg, source)}
    expected = set(range(1, 17))
    original_generator = PROJECT / "verification" / "tests" / "waveform_proto" / "gen_waves.py"
    details = {"TEST-014": {"lint": lint, "structural_signoff": "not recorded"},
               "TEST-015": {"status": "not_run", "reason": "No SyncFIFO STA constraints and timing library supplied"},
               "TEST-016": {"inventory_count": len(expected & set(matches)), "expected": len(expected),
                            "missing": sorted(expected - set(matches)), "files": matches,
                            "generator_present": original_generator.is_file(), "regenerated": False}}
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(details, out, indent=2)
        out.write("\n")
    print(f"Lint elaboration: {sum(x['exit'] == 0 for x in lint)}/{len(lint)}; "
          f"waveform pairs: {len(expected & set(matches))}/{len(expected)}; STA not run.")
    return int(any(x["exit"] for x in lint) or bool(expected - set(matches)))


if __name__ == "__main__":
    raise SystemExit(main())
