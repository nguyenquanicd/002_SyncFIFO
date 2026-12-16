"""Build and run the SyncFIFO Verilator batch environment."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "models"))
from sfifo_vectors import Batch

CONFIGS = {
    "CFG-BASE": (8, 32, 0, 0),
    "CFG-RETIME": (8, 32, 1, 0),
    "CFG-MACRO": (8, 32, 0, 1),
    "CFG-ODD": (5, 32, 0, 0),
    "CFG-MIN": (2, 1, 0, 0),
}
SOURCES = ("m_vlsit_sfifo_mem.sv", "m_vlsit_sfifo_rd.sv", "m_vlsit_sfifo_wr.sv", "m_vlsit_sfifo_top.sv")
SIMULATION_SCENARIOS = {f"TEST-{i:03}" for i in range(1, 14)} | {"TEST-017", "ADD-001"}


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def export_dut(macro, current=False):
    inputs = [(ROOT.parent / "rtl" / source, source) for source in SOURCES]
    if macro:
        common = ROOT.parents[1] / "000_Common"
        inputs += [
            (common / "rtl_cells" / "VLSIT_CELL_SRAM_1W1R.sv", "VLSIT_CELL_SRAM_1W1R.sv"),
            (common / "rtl_lib" / "m_vlsit_sfifo_ram_macro.sv", "m_vlsit_sfifo_ram_macro.sv"),
        ]
    retained = {}
    originals = {}
    for source, name in inputs:
        target = ROOT / "dut" / name
        if current:
            original = source
        elif target.exists():
            if source.exists() and hash_file(source) != hash_file(target):
                raise RuntimeError(f"Source differs from retained DUT snapshot: {source}")
            original = target
        else:
            shutil.copyfile(source, target)
            original = target
        logical = target.relative_to(ROOT).as_posix()
        retained[logical] = hash_file(original)
        originals[logical] = original
    return retained, originals


def part_dir(explicit, executable):
    path = Path(explicit or shutil.which(executable) or executable)
    if not path.is_file():
        raise RuntimeError(f"Missing executable {executable}; supply its path or update PATH")
    return path.resolve()


def run(command, cwd, log, manifest, timeout, env):
    command = list(map(str, command))
    record = {"argv": command, "cwd": str(cwd), "timeout_seconds": timeout, "log": log.name}
    manifest["commands"].append(record)
    start = time.monotonic()
    try:
        with log.open("x", encoding="utf-8") as output:
            child = subprocess.run(command, cwd=cwd, stdout=output, stderr=subprocess.STDOUT,
                                   timeout=timeout, env=env, check=False)
        record["returncode"] = child.returncode
        return child.returncode
    except subprocess.TimeoutExpired:
        record["returncode"] = "timeout"
        return 124
    finally:
        record["wall_seconds"] = time.monotonic() - start


def build(args, config, path, info, env):
    verilator = part_dir(args.verilator, "verilator_bin.exe" if os.name == "nt" else "verilator")
    compiler = part_dir(args.cxx, "g++")
    root_hint = verilator.parent.parent / "share" / "verilator"
    vroot = Path(args.verilator_root) if args.verilator_root else root_hint
    include = vroot.resolve() / "include"
    if not (include / "verilated.h").is_file():
        raise RuntimeError("Verilator headers not found; set --verilator-root to the tool's share directory")
    env["VERILATOR_ROOT"] = str(include.parent)
    env["PATH"] = os.pathsep.join((str(compiler.parent), str(verilator.parent), env.get("PATH", "")))
    info["environment"] = {key: env[key] for key in ("VERILATOR_ROOT", "PATH")}
    for name, tool in (("verilator", verilator), ("cxx", compiler)):
        status = run([tool, "--version"], ROOT, path / f"{name}_version.txt", info, 15, env)
        if status:
            return None
    depth, width, retime, macro = config
    generated = path / "verilated"
    command = [
        verilator, "--cc", "--timing", "--assert", "--coverage", "--coverage-fsm", "--coverage-per-instance",
        "--trace-vcd", "--trace-depth", "3",
        "--top-module", "tb_sfifo_verilator", "--Mdir", generated,
        "-GDEPTH=" + str(depth), "-GWIDTH=" + str(width), "-GRETIME=" + str(retime),
        "-GMACRO=" + str(macro), "-f", "env/filelists/macro.f" if macro else "env/filelists/common.f",
        "--output-split", "0", "--no-sched-zero-delay", "-Wno-TIMESCALEMOD",
    ]
    if run(command, path / "inputs", path / "elaboration.txt", info, args.build_timeout, env):
        return None

    exe = path / ("sfifo.exe" if os.name == "nt" else "sfifo")
    runtime = ["verilated.cpp", "verilated_cov.cpp", "verilated_threads.cpp",
               "verilated_timing.cpp", "verilated_vcd_c.cpp"]
    unity = generated / "sfifo_generated.cpp"
    unity.write_text("".join(f'#include "{source.name}"\n' for source in sorted(generated.glob("*.cpp"))),
                     encoding="ascii")
    compile_flags = [
        "-std=c++20", "-O0", "-pthread", "-DVM_COVERAGE=1", "-DVM_TRACE=1",
        "-DVM_TRACE_FST=0", "-DVM_TRACE_VCD=1", "-DVM_SC=0", "-DVL_TIME_CONTEXT",
        "-I", include, "-I", include / "vltstd",
    ]
    cache = path.parent / "build_verilator_runtime"
    cache_key = hashlib.sha256(json.dumps(
        [str(compiler), hash_file(compiler), str(include), compile_flags, [hash_file(include / x) for x in runtime],
         hash_file(include / "verilated.h"), hash_file(include / "verilatedos.h")], default=str
    ).encode()).hexdigest()
    cache = cache / cache_key
    cache.mkdir(parents=True, exist_ok=True)
    objects = []
    for name in runtime:
        artifact = cache / (Path(name).stem + ".o")
        checksum = artifact.with_suffix(".sha256")
        if not artifact.is_file() or not checksum.is_file() or hash_file(artifact) != checksum.read_text("ascii"):
            if run([compiler, *compile_flags, "-c", include / name, "-o", artifact],
                   ROOT, path / (Path(name).stem + "_compile.txt"), info, args.build_timeout, env):
                return None
            checksum.write_text(hash_file(artifact), encoding="ascii")
        objects.append(artifact)
    info["runtime_objects"] = {p.name: hash_file(p) for p in objects}
    compile_command = [compiler, *compile_flags, "-I", generated, "-o", exe,
                       unity, path / "inputs" / "tb" / "sfifo_main.cpp", *objects]
    if run(compile_command, ROOT, path / "compile.txt", info, args.build_timeout, env):
        return None
    return exe


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", choices=CONFIGS, required=True)
    parser.add_argument("--test", choices=[f"TEST-{i:03}" for i in range(1, 18)] + ["ADD-001"], required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--depth", type=int)
    parser.add_argument("--width", type=int)
    parser.add_argument("--retime", choices=(0, 1), type=int)
    parser.add_argument("--ratio", default="1:1")
    parser.add_argument("--phase", type=int, default=0)
    parser.add_argument("--verilator")
    parser.add_argument("--verilator-root")
    parser.add_argument("--cxx")
    parser.add_argument("--build-timeout", type=int, default=600)
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--reuse-build", help="Run ID of an intact, identical compiled hardware tuple")
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--current-rtl", action="store_true",
                        help="Snapshot the working RTL into this run without replacing the retained baseline")
    parser.add_argument("--busy-timing", choices=("one-edge-late", "same-edge"), default="same-edge")
    parser.add_argument("--wave", action="store_true")
    parser.add_argument("--wave-from", type=int, default=1)
    parser.add_argument("--wave-to", type=int, default=300)
    parser.add_argument("--mutate-oracle", action="store_true")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    depth, width, retime, macro = CONFIGS[args.config]
    config = (args.depth if args.depth is not None else depth,
              args.width if args.width is not None else width,
              args.retime if args.retime is not None else retime, macro)
    depth, width, retime, macro = config
    ratio = tuple(map(int, args.ratio.split(":")))
    if depth < 2 or width < 1 or len(ratio) != 2 or min(ratio) < 1 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.run_id):
        raise ValueError("Invalid depth/width, related-clock ratio, or run identifier")
    if not -7 <= args.phase <= 7:
        raise ValueError("Phase must be in the pilot range -7..7 ticks")
    if not 1 <= args.wave_from <= args.wave_to <= args.wave_from + 300:
        raise ValueError("Invalid waveform row window; choose at most 301 consecutive rows")
    if not args.build_only and args.test not in SIMULATION_SCENARIOS:
        raise ValueError("This obligation requires a separate static or review procedure")
    budget = json.loads((ROOT / "env/resource_budget.json").read_text(encoding="utf-8"))
    if not args.build_only and budget["review"]["decision"] != "approved":
        raise RuntimeError("Simulation requires the reviewed campaign or pilot resource budget")
    if not args.build_only and budget["status"] == "reviewed_pilot_only" and (
        not args.pilot or args.timeout > 60 or depth > 16 or width > 64
    ):
        raise RuntimeError("The resource review covers only the bounded pilot")
    minimum = budget["limits"]["disk_stop_free_bytes"]
    estimate = budget["limits"]["expected_max_run_output_bytes"]
    before = shutil.disk_usage(ROOT).free
    if before - (estimate or 256 * 1024 * 1024) < minimum:
        raise RuntimeError("Insufficient disk headroom for this job")
    path = ROOT / "runs" / args.run_id
    path.mkdir()
    manifest = {
        "run_id": args.run_id, "configuration": args.config, "test": args.test, "seed": args.seed,
        "tuple": {"depth": depth, "width": width, "retime": retime, "macro": macro},
        "frequency_ratio": ratio, "phase_ticks": args.phase, "commands": [],
        "busy_timing": args.busy_timing, "source_origin": "working RTL" if args.current_rtl else "retained baseline",
        "build_status": "not_run", "simulation_status": "not_run",
        "ai_generated_harness": True,
    }
    status = 1
    try:
        manifest["inputs"], originals = export_dut(macro, args.current_rtl)
        manifest["inputs"].update({path.relative_to(ROOT).as_posix(): hash_file(path)
                                   for folder in ("models", "env", "tb", "scripts")
                                   for path in (ROOT / folder).rglob("*")
                                   if path.is_file() and path.suffix in {".py", ".sv", ".cpp", ".f"}})
        env = dict(os.environ)
        input_copy = path / "inputs"
        for input_name, digest in manifest["inputs"].items():
            original = originals.get(input_name, ROOT / input_name)
            retained = input_copy / input_name
            retained.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, retained)
            if hash_file(retained) != digest:
                raise RuntimeError(f"Input changed during snapshot: {input_name}")
        if args.reuse_build:
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.reuse_build):
                raise ValueError("Invalid reused build run ID")
            prior = ROOT / "runs" / args.reuse_build
            metadata = json.loads((prior / "run_manifest.json").read_text(encoding="utf-8"))
            exe = prior / ("sfifo.exe" if os.name == "nt" else "sfifo")
            previous_inputs = {name.replace("\\", "/"): digest for name, digest in metadata.get("inputs", {}).items()}
            if (metadata["build_status"] != "pass" or metadata["tuple"] != manifest["tuple"]
                or not exe.is_file() or metadata["artifacts"].get(exe.name) != hash_file(exe)
                or any(previous_inputs.get(k) != v for k, v in manifest["inputs"].items()
                       if Path(k).suffix in {".sv", ".f", ".cpp"})):
                raise RuntimeError("Reused executable does not match build status, hardware inputs or tuple")
            env.update(metadata["environment"])
            manifest["environment"] = metadata["environment"]
            manifest["reused_build"] = {"run_id": args.reuse_build, "executable_sha256": hash_file(exe)}
        else:
            exe = build(args, config, path, manifest, env)
        manifest["build_status"] = "pass" if exe else "fail"
        if exe and args.build_only:
            status = 0
        elif exe:
            vectors = path / "vectors.txt"
            if hash_file(ROOT / "models/sfifo_vectors.py") != manifest["inputs"]["models/sfifo_vectors.py"]:
                raise RuntimeError("Oracle changed between snapshot and vector generation")
            manifest["vector_rows"] = Batch(depth, width, retime, ratio, args.phase, args.seed,
                                             args.busy_timing).generate(vectors, args.test)
            command = [exe, "+vectors=vectors.txt"]
            if args.wave:
                command += ["+wave=signals.vcd", f"+wave_from={args.wave_from}", f"+wave_to={args.wave_to}"]
                manifest["waveform_window_rows"] = [args.wave_from, args.wave_to]
            if args.mutate_oracle:
                command += ["+mutate_oracle"]
            code = run(command, path, path / "simulation.txt", manifest, args.timeout, env)
            log = (path / "simulation.txt").read_text(encoding="utf-8", errors="replace")
            matched = re.findall(r"^RESULT PASS rows=(\d+)$", log, re.M)
            passed = code == 0 and matched == [str(manifest["vector_rows"])] and (path / "coverage.dat").is_file()
            manifest["simulation_status"] = "pass" if passed else "fail"
            if passed and not args.mutate_oracle:
                hits = dict(re.findall(r"^BIN ([a-z0-9_]+) (\d+)$", log, re.M))
                if int(hits.get("cg_cov003_coincident", "0")) > 0:
                    hits[f"cg_cov003_ratio_{ratio[0]}_{ratio[1]}"] = hits["cg_cov003_coincident"]
                write_json(path / "functional_hits.json", {key: int(value) for key, value in hits.items()})
            if args.mutate_oracle:
                manifest["qualification"] = "rejected_as_expected" if (
                    code == 0 and "MISMATCH row=2 " in log and "RESULT FAIL" in log
                ) else "inconclusive"
                status = int(manifest["qualification"] != "rejected_as_expected")
            else:
                status = int(not passed)
        return status
    finally:
        usage = {"ram_peak_bytes": None, "ram_status": "not_measured",
                 "ram_reason": "No child-tree peak measurement in this runner",
                 "disk_free_before_bytes": before, "disk_free_after_bytes": shutil.disk_usage(ROOT).free,
                 "planned_output_bytes": estimate, "output_bytes": sum(
                     p.stat().st_size for p in path.rglob("*") if p.is_file()
                 ), "waveform_status": "captured" if (path / "signals.vcd").is_file() else "not_captured"}
        write_json(path / "resource_usage.json", usage)
        manifest["artifacts"] = {p.name: hash_file(p) for p in path.iterdir() if p.is_file()}
        write_json(path / "run_manifest.json", manifest)
        print(f"{args.run_id}: build={manifest['build_status']} simulation={manifest['simulation_status']} ({path})")


if __name__ == "__main__":
    sys.exit(main())
