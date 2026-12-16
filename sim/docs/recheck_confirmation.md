# Xác nhận kiểm chứng lại 002_SyncFIFO

Ngày **2026-12-16**. Kiểm bản sửa trên working tree do người dùng cung cấp bằng Verilator **5.053 devel**, seed **1**. Phạm vi là các testcase liên quan BUG-001/002 và đối chiếu SRAM với mảng. Sáu self-test Python của oracle đều đạt, gồm phép kiểm hai chế độ busy tạo kỳ vọng khác nhau.

- RTL write-controller, SHA-256: `12499b3288ca719107991c2123cc2db76f61d687f9b834a847d3f609bf85b4a3`.
- Đặc tả working tree, SHA-256: `0e063a99f765103ed616a0b369c3664286bad542f6daa100af55bbe605975158c`.
- [Báo cáo bug](bug_report.md) · [Hồ sơ quyết định](00_plan/signoff.md) · [Testcase vector giữ lại](../tests/recheck_vectors).

| Run | Test | Cấu hình | Oracle busy | Hàng vector | Kết quả | Bin xung lặp REL |
|---|---|---|---|---:|---|---:|
| recheck_base_rel_final | TEST-010 | CFG-BASE / retime=0 | same-edge | 1176 | PASS | 1 |
| recheck_macro_late_final | TEST-012 | CFG-MACRO / retime=0 | one-edge-late | 2120 | FAIL (24 so sánh lệch) | — |
| recheck_macro_rel_final | TEST-010 | CFG-MACRO / retime=0 | same-edge | 1176 | PASS | 1 |
| recheck_macro_rt_final | TEST-012 | CFG-MACRO / retime=1 | same-edge | 2120 | PASS | — |
| recheck_macro_same_final | TEST-012 | CFG-MACRO / retime=0 | same-edge | 2120 | PASS | — |
| recheck_retime_rel_final | TEST-010 | CFG-RETIME / retime=1 | same-edge | 1188 | PASS | 1 |
| recheck_base_flush_final | TEST-009 | CFG-BASE / retime=0 | same-edge | 948 | PASS | — |
| recheck_retime_flush_final | TEST-009 | CFG-RETIME / retime=1 | same-edge | 948 | PASS | — |
| recheck_macro_flush_final | TEST-009 | CFG-MACRO / retime=0 | same-edge | 948 | PASS | — |
| recheck_macro_rt_flush_final | TEST-009 | CFG-MACRO / retime=1 | same-edge | 948 | PASS | — |

## BUG-001 · Timing của busy

Theo SVA-010 trong bản đặc tả đang sửa, busy lên cùng cạnh FSM vào REQ và xuống cùng cạnh trở lại RUN. `TEST-009` đạt ở CFG-BASE, CFG-RETIME và CFG-MACRO với hai chế độ retime. `TEST-012` đạt đối chiếu SRAM và array ở cả retime 0 và retime 1. Kỳ vọng trễ một cạnh của quyết định G3 cũ được chạy như ca đối chứng: cùng executable CFG-MACRO retime 0 báo **24 sai lệch**. Sai lệch đầu tiên ở hàng **1051**, phase after, instance primary: flags thực tế `b9`, kỳ vọng `b1`, khác bit busy. Array peer cũng lệch ở hàng đó. Báo cáo bug người dùng cập nhật ghi quyết định cuối của Nguyễn Quân là **Update document**.

## BUG-002 · Yêu cầu reset lặp trong REL

Baseline cũ có `cg_cov006_repeat_after_rel = 0` tại `g1_base_rel_diagnostic_001`. Bản sửa đạt TEST-010 trên **CFG-BASE, CFG-RETIME và CFG-MACRO**. Mỗi run quan sát **một** lần trở lại REQ để phục vụ yêu cầu sau xung trong REL. Đây là xác nhận pass-after theo phạm vi recheck. Chưa có commit RTL của bản sửa trong hồ sơ và chưa chạy full regression.

## Tái lập

Chạy trong `sim/` với Verilator native và C++ compiler trong PATH. Lệnh tạo build/log mới khi được chạy lại.

```text
python tests/qualify_oracle.py
python scripts/run_verilator.py --config CFG-BASE --test TEST-010 --seed 1 --run-id retry_base_rel --current-rtl --busy-timing same-edge --pilot
python scripts/run_verilator.py --config CFG-MACRO --test TEST-012 --seed 1 --run-id retry_macro_same --current-rtl --busy-timing same-edge --pilot
python scripts/run_verilator.py --config CFG-MACRO --test TEST-012 --seed 1 --run-id retry_macro_late --current-rtl --busy-timing one-edge-late --reuse-build retry_macro_same --pilot
```

`recheck_confirmation.json` lưu verdict gốc, SHA-256 của vector và log trước cleanup, bản RTL và oracle của từng ca. Vector `.vec` là đầu vào testcase, không phải log. Build, log và database thô của các run do luồng này tạo được dọn theo yêu cầu sau khi xác nhận. Vì vậy không còn gói evidence đầy đủ để cold replay từ build đã lưu. Kết quả này không phải xác nhận 100% code coverage hoặc toàn bộ COV-001–COV-006.

Khối RTL và tài liệu đặc tả do người dùng chỉnh được giữ nguyên.
