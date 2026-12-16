"""Simulate the waveform plan of VLSIT_SYNC_FIFO_HDS.md section 10.3 (WF-001 through WF-015) on the delivered RTL and keep the
waveforms in verification/waveforms_sim (rule R-033 of the skill vlsit-rtl-generator).

For every waveform of the plan it writes <stem>.vcd, <stem>.json and <stem>.svg (stem of the specification figure)
and the index waveform_compare.md. The comparison checks waveform slots and allows an unspecified data value only on the read bus while empty is high.
The stimulus and the sampling are those of waveform_proto/gen_waves.py, retained from 3808b60; only the design under test differs (RTL).
Needs native Verilator and a C++20 compiler. Set VLSIT_WAVEFORM_SVG to the microspec waveform renderer.
Usage: python vlsit_gen_sim_waves.py [WF-xxx ...]
"""
import json
import math
import os
import subprocess
from pathlib import Path
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PROTO = os.path.join(HERE, "waveform_proto")
sys.path.insert(0, PROTO)
import gen_waves as g  # noqa: E402

OUT = os.path.join(ROOT, "verification", "waveforms_sim")
BUILD = os.environ.get("SFIFO_WAVE_BUILD", os.path.join(ROOT, "verification", "build_waves"))
SPEC_WAVES = os.path.join(ROOT, "spec", "VLSIT_SYNC_FIFO_HDS", "figures", "waveforms")
os.makedirs(OUT, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)
RTL = [os.path.join(ROOT, "rtl", f) for f in ("m_vlsit_sfifo_mem.sv", "m_vlsit_sfifo_rd.sv", "m_vlsit_sfifo_wr.sv",
                                              "m_vlsit_sfifo_top.sv")]


def run_rtl(name, wr, rd, depth, retime, hw, hr, nslot, fullthr, emptythr, hrst_at, vcd):
    stim = os.path.join(BUILD, name)
    with open(stim + "_wr.txt", "w") as f:
        for en, data, sw in wr:
            f.write("%d %x %d\n" % (en, data, sw))
    with open(stim + "_rd.txt", "w") as f:
        for en in rd:
            f.write("%d\n" % en)
    dt = math.gcd(hw, hr)
    verilator = Path(shutil.which("verilator_bin") or shutil.which("verilator") or "")
    if not verilator.is_file():
        raise RuntimeError("Native Verilator is missing from PATH")
    compiler = shutil.which("g++")
    if not compiler:
        raise RuntimeError("C++20 compiler g++ is missing from PATH")
    vroot = Path(os.environ.get("VERILATOR_ROOT", verilator.parent.parent / "share/verilator"))
    include = vroot / "include"
    if not (include / "verilated.h").is_file():
        raise RuntimeError("Set VERILATOR_ROOT to the directory containing include/verilated.h")
    env = dict(os.environ, VERILATOR_ROOT=str(vroot))
    env["PATH"] = os.pathsep.join((str(Path(compiler).parent), str(verilator.parent), env.get("PATH", "")))
    out_dir = Path(BUILD) / name
    out_dir.mkdir(exist_ok=True)
    params = dict(DEPTH=depth, RETIME=retime, HW=hw, HR=hr, DT=dt, NSLOT=nslot,
                  FULLTHR=fullthr, EMPTYTHR=emptythr, HRST_AT=hrst_at, HRST_CYC=2)
    cmd = [str(verilator), "--cc", "--main", "--timing", "--trace-vcd", "--top-module", "tb_wave",
           "-DVLSIT_SYNTHESIS", "--Mdir", str(out_dir), "--output-split", "0", "-Wno-fatal",
           *(f"-G{k}={v}" for k, v in params.items()), *RTL,
           str(Path(ROOT) / "verification/env/verificationtb_wave_rtl.sv")]
    subprocess.run(cmd, check=True, env=env, capture_output=True)
    flags = [compiler, "-std=c++20", "-O0", "-pthread", "-DVM_COVERAGE=0", "-DVM_TRACE=1",
             "-DVM_TRACE_FST=0", "-DVM_TRACE_VCD=1", "-DVM_SC=0", "-DVL_TIME_CONTEXT", "-I", str(include), "-I", str(include / "vltstd")]
    runtime = []
    for file in ("verilated", "verilated_threads", "verilated_timing", "verilated_vcd_c"):
        obj = Path(BUILD) / (file + ".o")
        if not obj.is_file():
            subprocess.run([*flags, "-c", str(include / (file+".cpp")), "-o", str(obj)],
                           check=True, env=env, capture_output=True)
        runtime.append(str(obj))
    unity = out_dir / "model.cpp"
    unity.write_text("".join(f'#include "{f.name}"\n' for f in sorted(out_dir.glob("Vtb_wave*.cpp"))),
                     encoding="ascii")
    executable = out_dir / ("wave.exe" if os.name=="nt" else "wave")
    subprocess.run([*flags, str(unity), *runtime, "-o", str(executable)],
                   check=True, env=env, capture_output=True)
    out = subprocess.run([str(executable), "+STIM=" + Path(stim).as_posix(), "+VCD=" + Path(vcd).as_posix()],
                         check=True, capture_output=True, text=True, env=env, timeout=60).stdout
    start, samples = None, []
    for line in out.splitlines():
        if line.startswith("START"):
            start = float(line.split()[1])
        elif line.startswith("S "):
            p = line.split()
            samples.append((float(p[1]), dict(zip(g.KEYS, p[2:]))))
    return dt, start, samples


def flat(wj):
    rows = []

    def walk(items, prefix=""):
        for it in items:
            if isinstance(it, list):
                walk(it[1:], it[0] + "/")
            else:
                rows.append((prefix + it["name"], it.get("wave", ""), tuple(it.get("data", []))))

    walk(wj["signal"])
    return rows


def slots(row):
    _, wave, values = row
    previous = None
    data = iter(values)
    for sample in wave:
        if sample != ".":
            previous = next(data) if sample == "=" else sample
        yield previous


def compare(expected, actual):
    a, b = flat(expected), flat(actual)
    if [r[0] for r in a] != [r[0] for r in b]:
        return "DIFFERENT", "signal rows differ"
    empty = next((list(slots(row)) for row in a if row[0].endswith("/o_empty")), None)
    masked = 0
    for exp, observed in zip(a,b):
        if exp == observed:
            continue
        x, y = list(slots(exp)), list(slots(observed))
        if exp[0].endswith("/o_rd_data") and empty is not None and len(x) == len(y) == len(empty):
            mismatches = [i for i, (e, v) in enumerate(zip(x,y)) if e != v]
            if all(empty[i] == "1" and x[i] == "x" for i in mismatches):
                masked += len(mismatches)
                continue
        return "DIFFERENT", "signal or timing mismatch on " + exp[0]
    if masked:
        return "MATCH", f"{masked} X slots excluded only on o_rd_data while o_empty=1 (REQ-IF-003); all other slots match"
    return "MATCH", "All displayed samples and states match"


def main():
    wfs = g.build()
    compare_only = '--compare-only' in sys.argv
    want = [a for a in sys.argv[1:] if a != '--compare-only'] or sorted(wfs)
    index = ["| Waveform ID | Specification figure | Simulated waveform | Result | Note |", "|---|---|---|---|---|"]
    mismatch_count = 0
    for wf in want:
        d = wfs[wf]
        stem = d["name"]
        jp = os.path.join(OUT, stem + ".json")
        if compare_only:
            with open(jp, encoding="utf-8") as f:
                wj = json.load(f)
        else:
            vcd = os.path.join(OUT, stem + ".vcd")
            hrst = 130 if wf == "WF-015" else 0
            dt, start, samples = run_rtl(stem, d["wr"], d["rd"], d["depth"], d["retime"], d["hw"], d["hr"],
                                         d["nslot"] + 40, d.get("fullthr", 4), d.get("emptythr", 2), hrst, vcd)
            s0 = int(round((start - dt / 2.0) / dt)) + d["off"]
            sel = samples[max(s0, 0):max(s0, 0) + d["nslot"]]
            wj = g.wavejson(sel, d["rows"], d["title"], d["foot"])
            with open(jp, "w", encoding="utf-8") as f:
                json.dump(wj, f, indent=1)
            subprocess.run([g.PY, g.SVG, "render", jp, "--out", os.path.join(OUT, stem + ".svg"),
                            "--cell", str(d.get("cell", 20)), "--force"], check=True, capture_output=True)
        with open(os.path.join(SPEC_WAVES, stem + ".json"), encoding="utf-8") as f:
            spec_wj = json.load(f)
        res, note = compare(spec_wj, wj)
        mismatch_count += res != "MATCH"
        print(wf, stem, res)
        index.append("| %s | ../../spec/VLSIT_SYNC_FIFO_HDS/figures/waveforms/%s.svg | %s.svg | %s | %s |" % (wf, stem, stem, res, note))
    with open(os.path.join(OUT, "waveform_compare.md"), "w") as f:
        f.write("# Simulated waveforms of the delivered RTL against the specification figures\n\n")
        f.write("Produced by `vlsit_gen_sim_waves.py`; the two clock domains are related and their crossings are timed.\n\n")
        f.write("\n".join(index) + "\n")
    return int(mismatch_count != 0)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as error:
        sys.stderr.write(str(error.stderr or error.stdout or error))
        raise SystemExit(1) from error
