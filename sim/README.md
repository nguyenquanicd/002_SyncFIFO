# SyncFIFO simulation workspace / Gói mô phỏng SyncFIFO

## Status / Trạng thái

EN: G0 and G1 are approved. Measured pilot results and open issues are in the verification report.
VI: G0 và G1 đã được duyệt. Số đo pilot và các vấn đề đang mở nằm trong báo cáo kiểm chứng.

- [G0 verification plan / Kế hoạch G0](docs/00_plan/verification_plan.md)
- [Approval record / Hồ sơ phê duyệt](docs/00_plan/signoff.md)
- [Regression testlist / Danh sách regression](docs/00_plan/regression_testlist.csv)
- [Retest confirmation / Xác nhận kiểm chứng lại](docs/recheck_confirmation.md)
- [Pilot report / Báo cáo pilot](docs/verification_report.md)
- [Bug report / Báo cáo vấn đề](docs/bug_report.md)
- [Full regression, coverage and retained vectors / Xác nhận full regression, coverage và vector](docs/full_regression_final_confirmation.md)

## Tools and setup / Công cụ và thiết lập

EN: On Windows, `verilator_bin.exe --version` and `verilator_coverage_bin.exe --version` both returned Verilator 5.053 devel `v5.052-352-gc265bd444 (mod)` from OSS CAD Suite. Python 3.12 runs the plan checks. Configure the OSS CAD Suite executable directory and a compatible C++ toolchain on PATH for the post-approval pilot.
VI: Trên Windows, hai lệnh kiểm phiên bản trả về Verilator 5.053 devel từ OSS CAD Suite. Python 3.12 chạy bộ kiểm tra kế hoạch. Thiết lập PATH của OSS CAD Suite và toolchain C++ tương thích khi chạy pilot sau phê duyệt.

EN: The runtime PATH and simulator variables will be locked in the run manifest after the build is verified.
VI: PATH lúc thực thi và biến cấu hình simulator sẽ được khóa trong manifest sau khi xác nhận build.

## Commands / Lệnh chạy

EN: Run from the IP directory. Substitute the installed verification skill directory for `<skill>`. The matrix command creates its output in a clean checkout. Use a fresh output path to compare a second export.
VI: Chạy từ thư mục IP. Thay `<skill>` bằng thư mục skill đang cài. Lệnh sinh ma trận dùng đường dẫn output mới khi muốn đối chiếu lần xuất thứ hai.

```text
python <skill>/scripts/vlsit_verify_plan.py check sim/docs/00_plan/vplan.csv --spec-index sim/docs/00_plan/requirements.txt
python <skill>/scripts/vlsit_verify_plan.py matrix sim/docs/00_plan/vplan.csv --output sim/docs/00_plan/functional_matrix.md
```

## Retention and replay / Lưu giữ và chạy lại

EN: `docs/00_plan/` contains G0 inputs and the traceability record. `env/` contains the resource budget and build/replay scaffolds. Review the actual compiler dependencies, including the macro wrapper and cell, before sealing the first snapshot. Retain raw databases, all run logs, commands, seeds and the priority waveforms under `runs/`, with normalized coverage under `coverage/`. Store immutable baseline inputs under `snapshots/`.
VI: `docs/00_plan/` chứa đầu vào G0 và truy vết. `env/` chứa ngân sách tài nguyên và khung cấu hình build/replay. Rà soát phụ thuộc thực của compiler, gồm wrapper và cell macro, trước khi khóa snapshot đầu tiên. Giữ coverage database, log, lệnh, seed và waveform ưu tiên trong `runs/`, kết quả coverage chuẩn hóa trong `coverage/` và baseline bất biến trong `snapshots/`.

EN: From `sim/`, use the native Verilator executable and a compatible MinGW/UCRT C++ compiler on PATH. A reused executable must match the retained hash and hardware tuple. The pilot writes VCD because the available toolchain lacks the FST runtime's lz4 header.
VI: Chạy lệnh từ `sim/` với Verilator native và compiler C++ MinGW/UCRT trong PATH. Executable tái sử dụng phải khớp hash và tuple phần cứng. Pilot ghi VCD vì toolchain thiếu header lz4 cần để build FST.

```text
python tests/qualify_oracle.py
python scripts/run_verilator.py --config CFG-MACRO --test TEST-002 --seed 1 --run-id new_macro_pilot --pilot
python scripts/run_verilator.py --config CFG-MACRO --test TEST-012 --seed 1 --run-id new_macro_flush --reuse-build new_macro_pilot --pilot --wave --wave-from 1046 --wave-to 1062
```

EN: The retest verdicts, hashes and vectors remain in the confirmation report and testcase directory. Generated build directories, logs and raw coverage were removed at the user's request.
VI: Kết quả, hash và vector của các ca chạy lại nằm trong hồ sơ xác nhận và thư mục testcase. Build, log và dữ liệu coverage thô đã được dọn theo yêu cầu của người dùng.

## Resource budget / Ngân sách tài nguyên

EN: The [approved budget](env/resource_budget.json) covers one pilot job at a time, 60 seconds per simulation, estimated output of 256 MiB and a 2 GiB free-disk floor. Peak memory was not measured.
VI: [Ngân sách đã duyệt](env/resource_budget.json) áp dụng cho một job pilot đồng thời, tối đa 60 giây mô phỏng/ca, dự trù 256 MiB đầu ra và ngưỡng ổ đĩa còn trống 2 GiB. Peak RAM chưa đo.
