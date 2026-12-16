# Xác nhận full regression Verilator · 002_SyncFIFO

Ma trận mô phỏng: 607 job, **607 PASS**, **0 FAIL**. Chỉ cộng hit từ run PASS có hash khớp. Mẫu số gồm điểm DUT đã instrument.

**Functional coverage: 198/198.**

| Nhóm | Hit / phạm vi |
|---|---:|
| COV-001 | 15/15 |
| COV-002 | 15/15 |
| COV-003 | 55/55 |
| COV-004 | 8/8 |
| COV-005 | 5/5 |
| COV-006 | 100/100 |

| Cấu hình | Jobs PASS | Bin hit / áp dụng |
|---|---:|---:|
| CFG-BASE | 239 | 40/40 |
| CFG-MACRO | 50 | 40/40 |
| CFG-MIN | 41 | 38/38 |
| CFG-ODD | 62 | 40/40 |
| CFG-RETIME | 215 | 40/40 |

| Cấu hình | Metric | Raw | Excluded | Coverage with condition | Note |
|---|---|---:|---:|---:|---|
| CFG-BASE | branch | 384/416 (92.31%) | 0 | 384/416 (92.31%) | Mẫu số instrumented |
| CFG-BASE | expr | 559/600 (93.17%) | 0 | 559/600 (93.17%) | Mẫu số instrumented |
| CFG-BASE | line | 304/320 (95.00%) | 0 | 304/320 (95.00%) | Mẫu số instrumented |
| CFG-BASE | toggle | 10580/15128 (69.94%) | 0 | 10580/15128 (69.94%) | Mẫu số instrumented |
| CFG-MACRO | branch | 388/424 (91.51%) | 0 | 388/424 (91.51%) | Mẫu số instrumented |
| CFG-MACRO | expr | 580/624 (92.95%) | 0 | 580/624 (92.95%) | Mẫu số instrumented |
| CFG-MACRO | line | 304/320 (95.00%) | 0 | 304/320 (95.00%) | Mẫu số instrumented |
| CFG-MACRO | toggle | 13368/18544 (72.09%) | 280 | 13368/18264 (73.19%) | EX-FP-01/02, CFG-MACRO, depth 5/8, width 32, retime 0/1 |
| CFG-MIN | branch | 48/52 (92.31%) | 0 | 48/52 (92.31%) | Mẫu số instrumented |
| CFG-MIN | expr | 69/75 (92.00%) | 0 | 69/75 (92.00%) | Mẫu số instrumented |
| CFG-MIN | line | 38/40 (95.00%) | 0 | 38/40 (95.00%) | Mẫu số instrumented |
| CFG-MIN | toggle | 294/894 (32.89%) | 0 | 294/894 (32.89%) | Mẫu số instrumented |
| CFG-ODD | branch | 240/260 (92.31%) | 0 | 240/260 (92.31%) | Mẫu số instrumented |
| CFG-ODD | expr | 349/375 (93.07%) | 0 | 349/375 (93.07%) | Mẫu số instrumented |
| CFG-ODD | line | 190/200 (95.00%) | 0 | 190/200 (95.00%) | Mẫu số instrumented |
| CFG-ODD | toggle | 7256/10064 (72.10%) | 0 | 7256/10064 (72.10%) | Mẫu số instrumented |
| CFG-RETIME | branch | 336/364 (92.31%) | 0 | 336/364 (92.31%) | Mẫu số instrumented |
| CFG-RETIME | expr | 489/525 (93.14%) | 0 | 489/525 (93.14%) | Mẫu số instrumented |
| CFG-RETIME | line | 266/280 (95.00%) | 0 | 266/280 (95.00%) | Mẫu số instrumented |
| CFG-RETIME | toggle | 9576/13572 (70.56%) | 0 | 9576/13572 (70.56%) | Mẫu số instrumented |
| Merged | branch | 1396/1516 (92.08%) | 0 | 1396/1516 (92.08%) | Mẫu số instrumented |
| Merged | expr | 2046/2199 (93.04%) | 0 | 2046/2199 (93.04%) | Mẫu số instrumented |
| Merged | line | 1102/1160 (95.00%) | 0 | 1102/1160 (95.00%) | Mẫu số instrumented |
| Merged | toggle | 41074/58202 (70.57%) | 280 | 41074/57922 (70.91%) | EX-FP-01/02, CFG-MACRO, depth 5/8, width 32, retime 0/1 |

[Điểm fixed-port được đối chiếu theo hash nguồn](91_coverage/microspec_excluded_points.csv) · [Chi tiết từng run và hash testcase](microspec_regression.json) · [Điểm code chưa phủ](microspec_regression.uncovered.csv).

Người duyệt kế hoạch triển khai: Nguyễn Quân, 2026-12-17. TEST-012 đối chiếu macro và mảng bằng cùng vector tại depth 5/8 và retime 0/1. Peak RAM tiến trình con không đo được bằng runner hiện tại.

[So sánh WF-001–WF-016](../../verification/waveforms_sim/waveform_compare.md) · [Báo cáo tuân thủ, PPA và RTL](sfifo_microspec_rtl_compliance.md).
