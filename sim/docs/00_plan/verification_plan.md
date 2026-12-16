# Kế hoạch kiểm chứng G0 cho 002_SyncFIFO

## 1. Định danh và trạng thái

| Hạng mục | Giá trị |
|---|---|
| Cấp | Khối, FIFO dùng hai clock đồng bộ |
| Nguồn yêu cầu | [VLSIT-SFIFO-SPEC 0.1](../../../spec/SyncFIFO_Design_Specification.md#3-requirements-and-traceability), commit `d1d8cec18437b8a5d7da89283bb91a6c8179126b`, SHA-256 `ffbaa158e771b84f993e0ce11fef78d3418cba721e424499231844f8b390692c` |
| Chuẩn giao tiếp | Các cổng FIFO theo §6.2, gồm `o_rd_blk`. Không có giao thức bus ngoài |
| Ranh giới và đầu vào tích hợp | `m_vlsit_sfifo_top`, danh sách nguồn `rtl/filelist.f` sẽ được đối chiếu khi tích hợp. Nhánh macro gồm wrapper và mô hình tế bào quy định tại §8 và §14 |
| Quyết định người yêu cầu | [signoff.md](signoff.md), lưu 1A, 2B, 3A. G0 được Nguyễn Quân duyệt ngày 2026-12-16, không kèm điều kiện |
| Truy vết | [requirements.txt](requirements.txt), [vplan.csv](vplan.csv), [functional_bins.csv](functional_bins.csv), [checkpoints.csv](checkpoints.csv) |
| Tác giả dự thảo | Codex, hiện vật do AI tạo từ đặc tả. Không dùng nội dung RTL để lập hành vi kỳ vọng |

## 2. Phạm vi

### 2.1 Cấu hình và các điểm quét

| Cấu hình | Độ sâu, độ rộng, retime, macro | Tổ hợp kiểm tra |
|---|---|---|
| CFG-BASE | 8, 32, 0, 0 | Bổ sung depth 2, 3, 4, 5, 7, 12, 16. Quét throughput ở 3, 4, 5. Kiểm tra wrap tại 5 |
| CFG-RETIME | 8, 32, 1, 0 | Bổ sung depth 2, 3, 5, 6, 7, 12. Quét throughput ở 5, 6, 7. Kiểm tra wrap tại 5 |
| CFG-MACRO | 8, 32, 0, 1 | Bổ sung depth 5 cho wrap và vùng địa chỉ dư của mô hình SRAM. Chạy hai mức retime 0/1 tại depth 8 và 5, đối chiếu array cùng cấu hình |
| CFG-ODD | 5 và 12, 32, 0, 0 | Bổ sung depth 3 và 7 cho wrap. Dùng 16 × 64 làm điểm quét kích thước khi chạy TEST-013, ghi riêng thông số trong log |
| CFG-MIN | 2, 1, 0, 0 | Kiểm đầy dung lượng, reset, read/write đồng thời và cả hai giá trị của bit dữ liệu |

Mỗi lần chạy ghi cấu hình và bộ tham số thực tế. Các điểm quét là mẫu hữu hạn của miền hợp lệ theo §8. TEST-017 dùng depth 2, 3, 5, 8, 12 ở cả hai chế độ retime. Các tỷ số write:read bắt buộc là 1:1, 3:2, 2:3, 1:2, 2:1, 3:7, 7:3 và 9:2 theo TEST-011.

### 2.2 Phạm vi đánh giá bằng phương pháp khác

| Hạng mục | Xử lý |
|---|---|
| Tính đúng trên toàn bộ miền tham số và tỷ số hữu tỷ | Đặc tả quy định miền, regression kiểm các điểm đại diện ở §2.1. Formal không bắt buộc theo §15.4 |
| Phân tích định thời tĩnh (STA) | TEST-015 là nghĩa vụ riêng. Cần clock constraints, thư viện và corner do bên tích hợp cấp. Verilator không cung cấp bằng chứng STA |
| Mô hình SRAM vật lý, công suất, DFT | Mô phỏng chức năng dùng mô hình thư viện. Tích hợp vật lý thuộc phạm vi hệ thống theo §13, §16–17 |
| Giá trị tham số bất hợp lệ, thay threshold giữa lưu lượng hoặc clock không liên quan | Đặc tả §7–8 giới hạn miền. Không đặt oracle hành vi cho kích thích ngoài miền |
| Giá trị X và setup/hold | Báo giới hạn của mô phỏng hai trạng thái. Bất kỳ kiểm chứng X hoặc timing vật lý nào phải có bằng chứng từ luồng tương ứng |

## 3. Phân bổ phương pháp và ma trận chức năng

| Nhóm | Yêu cầu | Phương pháp chính |
|---|---|---|
| Data path | REQ-FUNC-001, REQ-FUNC-002, REQ-FUNC-003, REQ-IF-003 | Mô phỏng tự kiểm tra |
| Boundaries | REQ-FUNC-004, REQ-FUNC-005, REQ-FUNC-008, REQ-FUNC-009, REQ-FUNC-010, REQ-PERF-005 | Mô phỏng tự kiểm tra |
| Address wrap | REQ-FUNC-006 | Mô phỏng tự kiểm tra |
| Thresholds | REQ-FUNC-007 | Mô phỏng tự kiểm tra |
| Integration review | REQ-IF-001, REQ-IF-002, REQ-RTL-001, REQ-RTL-003 | Rà soát có biên bản và tái lập khi có công cụ |
| Clock alignment | REQ-CLK-001 | Mô phỏng tự kiểm tra |
| Timing review | REQ-CLK-002 | Rà soát có biên bản và tái lập khi có công cụ |
| Flag latency | REQ-CLK-003, REQ-PERF-003, REQ-PERF-004 | Mô phỏng tự kiểm tra |
| Hardware reset | REQ-RESET-001, REQ-RESET-002, REQ-SRST-007 | Mô phỏng tự kiểm tra |
| Software flush | REQ-SRST-001, REQ-SRST-002, REQ-SRST-003, REQ-SRST-004, REQ-SRST-005, REQ-SRST-006, REQ-SRST-008 | Mô phỏng tự kiểm tra |
| Legal parameters | REQ-PARAM-001 | Mô phỏng tự kiểm tra |
| Streaming | REQ-PERF-001, REQ-PERF-002 | Mô phỏng tự kiểm tra |
| Macro equivalence | REQ-RTL-002 | Mô phỏng tự kiểm tra |
| Waveform replay | REQ-VER-001 | Rà soát có biên bản và tái lập khi có công cụ |
| Regression sweep | REQ-VER-002 | Mô phỏng tự kiểm tra |

### 3.1 Hàm theo bài test

[Ma trận chức năng được sinh từ vplan](functional_matrix.md) liệt kê ở phần Function-to-test các bài kết hợp và bài đơn. TEST-012 chạy đầu trong nhóm testcase kết hợp theo số chức năng. Thứ tự ưu tiên waveform theo rủi ro nằm ở §6.3.

## 4. Mô hình lỗi

Cột `failure_mode` đưa từng hàng vplan về bảng dưới. Kịch bản, điểm quan sát và bin bằng chứng theo đúng hàng vplan.

| Mã lỗi | Yêu cầu | Lỗi cần phát hiện | Checker |
|---|---|---|---|
| FM-FUNC-001 | REQ-FUNC-001 | Write lost or accepted while blocked | `chk_func_001` |
| FM-FUNC-002 | REQ-FUNC-002 | Read dropped or accepted while empty or blocked | `chk_func_002` |
| FM-FUNC-003 | REQ-FUNC-003 | Payload lost, duplicated, corrupted or reordered | `chk_func_003` |
| FM-IF-003 | REQ-IF-003 | Invalid read data timing or logic after memory register | `chk_if_003` |
| FM-FUNC-004 | REQ-FUNC-004 | Early/late full or illegal overwrite | `chk_func_004` |
| FM-FUNC-005 | REQ-FUNC-005 | Early/late empty or invalid word exposed | `chk_func_005` |
| FM-FUNC-008 | REQ-FUNC-008 | Overflow missing, sticky or spurious | `chk_func_008` |
| FM-FUNC-009 | REQ-FUNC-009 | Underflow missing, sticky or spurious | `chk_func_009` |
| FM-FUNC-010 | REQ-FUNC-010 | Rejected request changes pointer, data or modeled occupancy | `chk_func_010` |
| FM-PERF-005 | REQ-PERF-005 | Boundary flag has an extra local-cycle delay | `chk_perf_005` |
| FM-FUNC-006 | REQ-FUNC-006 | Wrong wrap modulus or out-of-range address | `chk_func_006` |
| FM-FUNC-007 | REQ-FUNC-007 | Threshold comparator off by one or wrong reset value | `chk_func_007` |
| FM-IF-001 | REQ-IF-001 | Missing port or width changes beyond parameterization | `chk_if_001` |
| FM-IF-002 | REQ-IF-002 | Unregistered or unintended output logic | `chk_if_002` |
| FM-RTL-001 | REQ-RTL-001 | Deliverable violates hierarchy or design rule | `chk_rtl_001` |
| FM-RTL-003 | REQ-RTL-003 | Forbidden synchronizer or wrapper present | `chk_rtl_003` |
| FM-CLK-001 | REQ-CLK-001 | Misordered operations on different or coincident edges | `chk_clk_001` |
| FM-CLK-002 | REQ-CLK-002 | Untimed path, prohibited crossing cell or negative slack | `chk_clk_002` |
| FM-CLK-003 | REQ-CLK-003 | Retiming changes behavior or adds wrong number of cycles | `chk_clk_003` |
| FM-PERF-003 | REQ-PERF-003 | Empty release at wrong destination edge | `chk_perf_003` |
| FM-PERF-004 | REQ-PERF-004 | Full release at wrong destination edge | `chk_perf_004` |
| FM-RESET-001 | REQ-RESET-001 | Reset value, priority or asynchronous assertion wrong | `chk_reset_001` |
| FM-RESET-002 | REQ-RESET-002 | Early access or nonsynchronous release | `chk_reset_002` |
| FM-SRST-007 | REQ-SRST-007 | Hardware reset fails to interrupt a software reset | `chk_srst_007` |
| FM-SRST-001 | REQ-SRST-001 | A single-cycle request is lost | `chk_srst_001` |
| FM-SRST-002 | REQ-SRST-002 | Write escapes block or raises overflow while blocked | `chk_srst_002` |
| FM-SRST-003 | REQ-SRST-003 | Read escapes block or raises underflow while blocked | `chk_srst_003` |
| FM-SRST-004 | REQ-SRST-004 | Handshake phase or reset/release order wrong | `chk_srst_004` |
| FM-SRST-005 | REQ-SRST-005 | Stale data survives logically or memory is erased | `chk_srst_005` |
| FM-SRST-006 | REQ-SRST-006 | Busy rises or falls on wrong edge | `chk_srst_006` |
| FM-SRST-008 | REQ-SRST-008 | Repeat pulse lost in REL or HOLD released too soon | `chk_srst_008` |
| FM-PARAM-001 | REQ-PARAM-001 | Legal depth, width or option fails elaboration | `chk_param_001` |
| FM-PERF-001 | REQ-PERF-001 | Eligible transfer throughput below one per edge | `chk_perf_001` |
| FM-PERF-002 | REQ-PERF-002 | Unexpected bubble at qualifying depth and ratio | `chk_perf_002` |
| FM-RTL-002 | REQ-RTL-002 | Macro wrapper or cycle-level behavior differs from array | `chk_rtl_002` |
| FM-VER-001 | REQ-VER-001 | Waveform or replay input missing or differs | `chk_ver_001` |
| FM-VER-002 | REQ-VER-002 | Regression tuple missing or reported result inconsistent | `chk_ver_002` |

## 5. Môi trường và oracle

### 5.1 Kiến trúc và phụ thuộc

Nguyễn Quân duyệt [phương án A](dv_spec.md) tại G1 ngày 2026-12-16. Testbench SystemVerilog dùng oracle Python chạy theo lô để kiểm chứng giao tiếp FIFO, đối chiếu array/SRAM bằng cùng vector và đo coverage theo instance.

### 5.2 Định chuẩn oracle

Chạy known-answer cho enqueue, dequeue, cạnh trùng và flush, kể cả khi có lần ghi lỗi. Kiểm scoreboard bằng word sai, mất/đúp/đảo thứ tự, bỏ kiểm cuối test. Kiểm assertion bằng sai lệch pulse, timing, block và busy. Ca TEST-012 phải so cả hai nhánh với mô hình độc lập để phát hiện lỗi chung. Mutant kiểm tại lớp mô phỏng hoặc lớp checker với biên bản riêng, stimulus chính thức qua cổng FIFO. G0 chưa có kết quả qualification.

### 5.3 Kiểm tra luôn bật

| Nhóm checker | Kỳ vọng |
|---|---|
| `a_sva_001`–`a_sva_007`, `a_sva_011` | Chấp nhận giao dịch đúng biên, giữ nguyên trạng thái bên bị từ chối, occupancy hợp lệ, xung lỗi đúng cạnh |
| `a_sva_008` và scoreboard | Kiểm đúng payload tại cạnh đọc, thứ tự, số lần đọc/ghi, số word bị flush và model rỗng sau drain |
| `a_sva_009`, `a_sva_010` | Đúng thứ tự handshake, block và pulse trong reset, khớp busy, quan sát `o_rd_blk`, khi retime=1 dùng tầng nhận theo 2B ở cả hai hướng |
| `chk_*` trong vplan | Kiểm theo yêu cầu gốc, kèm đếm lần kích hoạt. Static check tạo biên bản thay cho bộ đếm runtime |

Oracle lấy mẫu trước cạnh cho transfer, sau cạnh cho các cờ và xung. Với hai cạnh trùng, cả hai bên thấy cùng trạng thái trước cạnh. Mô hình theo §7, §10 và quyết định 2B, so dự báo với DUT và ghi sai lệch đầu tiên. Checkpoint có thể quan sát trạng thái nội bộ để kiểm đếm wrap hoặc reset từng trạng thái. Các probe chỉ đọc.

### 5.4 Clock, reset và dữ liệu

Phát clock từ cùng mốc thời gian, mỗi cặp tỷ số có pha cố định. Với mỗi tỷ số ở TEST-011 phải có ít nhất một ca cạnh trùng. Các ca bổ sung tạo write đi trước và read đi trước. Reset phần cứng assert cùng lúc và release đồng bộ theo miền. Quét threshold tĩnh từ 0 tới DEPTH theo từng epoch. Kích thích payload 0, toàn 1, walking 1/0 và payload seeded để đánh cả hai hướng toggle. Dùng testcase reset với xung 1/3/10 chu kỳ và xung thứ hai nằm hoàn toàn trong REL theo REQ-SRST-008.

### 5.5 Công cụ và tài nguyên

Windows với bộ Verilator và công cụ coverage cùng phiên bản 5.053 devel `v5.052-352-gc265bd444 (mod)`. Cả hai đã trả về phiên bản qua executable gốc. Danh sách tùy chọn, coverage points, toolchain build và bản lắp SRAM cần được xác nhận trong pilot hậu G0/G1. Python 3.12 chạy bộ kiểm tra kế hoạch. Dùng một job, đo mức RAM đỉnh và dung lượng pilot trước khi duyệt budget chạy full. Thời hạn đề xuất trong §6 là giá trị kế hoạch.

## 6. Kế hoạch testcase và regression

### 6.1 Danh sách và checkpoint

[regression_testlist.csv](regression_testlist.csv) là danh sách test duy nhất cho regression. Mỗi biến thể theo cấu hình kế thừa các checkpoint có ID trong [checkpoints.csv](checkpoints.csv). Các mục TEST-014 đến TEST-016 là tác vụ kiểm tra ngoài chu kỳ mô phỏng.

| Test gốc | Loại | Cấu hình | Chức năng kết hợp | Kịch bản | Checkpoint IDs |
|---|---|---|---|---|---|
| TEST-012 | combined | MACRO | Macro equivalence + Data path + Boundaries + Thresholds + Address wrap + Software flush | Feed the macro and an array peer identical inputs. Compare flags, pulses, reset and valid data cycle-by-cycle to each other and to the independent model. | CP-012-01, CP-012-02, CP-012-03, CP-012-04, CP-012-05, CP-012-06 |
| TEST-007 | combined | BASE, RETIME | Streaming + Clock alignment + Flag latency + Boundaries + Data path | Run with both requests high and vary depth below, at and above 4+2r. In eligible depth/ratio windows reject bubbles on the side that is not rate-limited. | CP-007-01, CP-007-02, CP-007-03, CP-007-04, CP-007-05 |
| TEST-009 | combined | BASE, RETIME | Software flush + Data path + Boundaries + Flag latency + Clock alignment | Apply reset requests of 1, 3 and 10 write cycles during traffic. Check handshake, blocked requests, stale-data discard and restart at both retime settings. | CP-009-01, CP-009-02, CP-009-03, CP-009-04, CP-009-05, CP-009-06, CP-009-07 |
| TEST-010 | combined | BASE, RETIME, MACRO, ODD, MIN | Software flush + Hardware reset + Boundaries + Data path + Clock alignment | Exercise a one-cycle pulse while full and a second pulse wholly within REL. Assert hardware reset in each legal write and read reset state, including RUN. | CP-010-01, CP-010-02, CP-010-03, CP-010-04, CP-010-05, CP-010-06 |
| TEST-017 | combined | BASE, RETIME | Regression sweep + Data path + Address wrap + Clock alignment + Boundaries | Run the deterministic seeded scoreboard sweep across five depths, both retime settings and eight ratios. Drain and reconcile all samples before verdict. | CP-017-01, CP-017-02, CP-017-03, CP-017-04, CP-017-05, CP-017-06 |
| TEST-002 | combined | BASE, RETIME, MACRO, ODD, MIN | Data path + Boundaries + Clock alignment + Address wrap | Run random producer and consumer domains through fill, drain and wrap. Compare pre-edge data against the deque and check coincident transfers. | CP-002-01, CP-002-02, CP-002-03, CP-002-04, CP-002-05, CP-002-06, CP-002-07, CP-002-08 |
| TEST-006 | combined | BASE, RETIME | Flag latency + Clock alignment + Boundaries + Data path | Write to empty and read from full with coincident and distinct edges. Count strictly later destination edges and compare first visible data. | CP-006-01, CP-006-02, CP-006-03, CP-006-04, CP-006-05 |
| TEST-001 | combined | BASE | Hardware reset + Data path + Software flush | Assert both resets during traffic and during flush. After independent synchronous releases, verify discard of old data and correct first new word. | CP-001-01, CP-001-02, CP-001-03, CP-001-04, CP-001-05 |
| TEST-005 | combined | BASE, ODD | Thresholds + Boundaries + Address wrap | Hold thresholds static per reset epoch. Sweep every value 0..DEPTH while filling and draining, including an odd-depth wrap. | CP-005-01, CP-005-02, CP-005-03, CP-005-04, CP-005-05 |
| TEST-008 | combined | BASE, RETIME, MACRO, ODD, MIN | Address wrap + Data path + Boundaries | Wrap both pointers repeatedly at depths 2, 3, 5, 7, 12 and 16. Track ordering and exact boundaries across rollover. | CP-008-01, CP-008-02, CP-008-03, CP-008-04, CP-008-05 |
| TEST-011 | combined | BASE, RETIME, MACRO, ODD, MIN | Clock alignment + Hardware reset + Data path | Drive the eight §15.2 ratios using fixed phases. Shift reset release between domains and check simultaneous edge sampling. | CP-011-01, CP-011-02, CP-011-03, CP-011-04, CP-011-05 |
| TEST-013 | combined | MIN, ODD | Legal parameters + Data path + Boundaries | Elaborate depths 2, 3 and 16 and widths 1, 32 and 64 in the scoped families. Exercise a fill-drain checkpoint sequence after lint. | CP-013-01, CP-013-02, CP-013-03, CP-013-04, CP-013-05 |
| TEST-003 | directed | BASE, RETIME, MACRO, ODD, MIN | Một mục tiêu | Fill to capacity, retry once and on consecutive edges, then free a place and drain. | CP-003-01, CP-003-02, CP-003-03, CP-003-04, CP-003-05 |
| TEST-004 | directed | BASE, RETIME, MACRO, ODD, MIN | Một mục tiêu | Request reads at empty, refill, then drain and retry. | CP-004-01, CP-004-02, CP-004-03, CP-004-04, CP-004-05 |
| TEST-014 | directed | BASE, RETIME, MACRO, ODD, MIN | Một mục tiêu | Review ports, sequential outputs, hierarchy, memory and crossing structure against the normative clauses. | CP-014-01, CP-014-02, CP-014-03, CP-014-04, CP-014-05, CP-014-06 |
| TEST-015 | directed | BASE, RETIME | Một mục tiêu | Review constraints and timing paths for the pointer and reset handshake in each direction at the specified ratios. | CP-015-01, CP-015-02, CP-015-03, CP-015-04, CP-015-05, CP-015-06 |
| TEST-016 | directed | BASE | Một mục tiêu | Regenerate specification waveform artifacts and compare the canonical sources under the documented environment. | CP-016-01, CP-016-02, CP-016-03, CP-016-04, CP-016-05 |
| ADD-001 | fault_injection | BASE | Một mục tiêu | Drive isolated overflow and underflow through the ports. Use controlled testbench-side mutations for missing or shifted error pulses and acceptance of a rejected request. | CP-018-01, CP-018-02, CP-018-03, CP-018-04, CP-018-05 |

### 6.1a Thứ tự theo chức năng

[Ma trận sinh từ vplan](functional_matrix.md) chứa phần Test-to-function với số chức năng, thứ tự, tương tác và yêu cầu cho từng test và phần Function-to-test cho chiều ngược lại.

### 6.2 Các tier

| Tier | Kịch bản | Seed | Thời hạn đề xuất | Điều kiện |
|---|---|---|---|---|
| Smoke | Bộ scoreboard BASE, reset-priority RETIME, đối chiếu MACRO | 1 | 60 s mỗi job mô phỏng, 600 s mỗi build | Cả ba qua kiểm tra chức năng, mô hình không còn phần tử chờ sau drain |
| Nightly | Smoke và các hàng nightly theo testlist, seed 1 ở smoke và seed 1/17/101 ở ca có nhiều seed | 1, 17, 101 theo testlist | 60 s/job mô phỏng | Kết quả testcase sạch, ghi lần kích hoạt checker và coverage tăng thêm |
| Full | Toàn bộ testlist, gồm mọi tổ hợp bắt buộc trong §2.1 và các tác vụ review | Theo từng hàng | 60 s/job mô phỏng, 600 s/build hay tác vụ tự động. Trình thời hạn lại nếu pilot chứng minh cần đổi | Từng nghĩa vụ có bằng chứng, mục tiêu ở §9 đạt, lỗi được phân loại |

TEST-017 ghép 5 depth × 2 retime × 8 tỷ số × 3 seeds, tức 240 job ở tier full. Nhánh code coverage lấy mô phỏng RTL có instrumentation. Nhánh netlist cần netlist/thư viện STA; metastability branch không áp dụng theo clock liên quan §15.4. Lưu log, waveform và coverage raw theo build, seed và bộ tham số.

### 6.3 Mười capture ưu tiên theo rủi ro

Mỗi dòng tạo một waveform riêng trong run của test. Ưu tiên cửa sổ quanh reset, trùng cạnh, wrap hoặc lệch boundary, gồm hai clock, reset, request/ack, flag, pulse, data và probe trạng thái cần thiết. Giữ waveform gốc khi cần rerun. FST là định dạng dự kiến; dùng định dạng tương thích được ghi trong manifest nếu toolchain yêu cầu.

| Hạng | Test | Seed | Tệp dự kiến |
|---:|---|---:|---|
| 1 | `t_010_reset_priority_retime` | 1 | `waves/t_010_reset_priority_retime.fst` |
| 2 | `t_009_flush_retime` | 1 | `waves/t_009_flush_retime.fst` |
| 3 | `t_012_macro_compare_macro` | 1 | `waves/t_012_macro_compare_macro.fst` |
| 4 | `t_002_scoreboard_base` | 1 | `waves/t_002_scoreboard_base.fst` |
| 5 | `t_007_stream_retime` | 1 | `waves/t_007_stream_retime.fst` |
| 6 | `t_006_retime_retime` | 1 | `waves/t_006_retime_retime.fst` |
| 7 | `t_018_pulse_faults_base` | 1 | `waves/t_018_pulse_faults_base.fst` |
| 8 | `t_001_hw_reset_base` | 1 | `waves/t_001_hw_reset_base.fst` |
| 9 | `t_008_wrap_odd` | 1 | `waves/t_008_wrap_odd.fst` |
| 10 | `t_011_clock_ratios_base` | 1 | `waves/t_011_clock_ratios_base.fst` |

## 7. Kế hoạch formal

§15.4 ghi formal không bắt buộc. Mọi đề nghị loại coverage point do không thể đạt cần phân tích trạng thái hoặc tham số và bằng chứng riêng. Các mã trạng thái dự phòng ở §10.1 là ứng viên phân tích; không force trạng thái để đạt số phần trăm.

## 8. Mô hình coverage

| Nhóm | Bin bắt buộc và điểm kích hoạt |
|---|---|
| COV-001 | Chạm full, ghi bị từ chối, full nhả |
| COV-002 | Chạm empty, đọc bị từ chối, empty nhả |
| COV-003 | Từng tỷ số ở §2.1 và ba lớp cạnh trùng, write trước, read trước |
| COV-004 | Wrap phía write và read với depth lẻ. BASE, RETIME, MACRO dùng điểm quét depth 5, ODD có depth lẻ; MIN cố định depth 2 nên kỳ vọng wrap qua checkpoint thường |
| COV-005 | Ghi và đọc **đều được chấp nhận** ở cùng cạnh |
| COV-006 | Thấy mỗi trạng thái hợp lệ của hai máy trạng thái và assert hardware reset từ mỗi trạng thái; kiểm phục vụ xung lặp trong REL gắn REQ-SRST-008 |

[Danh mục bin](functional_bins.csv) chứa ánh xạ bin–cấu hình–yêu cầu–test. Đếm theo cặp bin/cấu hình, mỗi cặp có ít nhất một hit từ run đạt chuẩn. Một cặp có thể có nhiều yêu cầu hoặc testcase đóng góp. Các điểm `obs_*` trong vplan là bằng chứng nghĩa vụ; không đưa vào mẫu số COV-001–006.

Đối với RTL và wrapper/cell SRAM được elaborate làm DUT, xuất line, branch, condition/expression, toggle và máy trạng thái (FSM) theo khả năng phiên bản. Thử pilot để khóa tên metric, kiểu điểm, danh mục instrument và instance thật. Với dạng code coverage công cụ không hỗ trợ, ghi rõ chưa đo và lý do, dùng bin chức năng riêng để theo dõi các trạng thái reset. Lưu raw coverage và bản đồ source hash, file, instance, config, bộ tham số và điểm. Hợp các điểm theo danh tính giữa các seed tương thích, rồi báo cáo per-instance/per-configuration và báo cáo hợp nhất. Code coverage của harness không tính vào mẫu số DUT.

## 9. Điều kiện đóng verification

| Metric | Mục tiêu | Bằng chứng |
|---|---:|---|
| Code coverage | 100% cho từng metric được tool hỗ trợ trong phạm vi đã duyệt | Điểm hit và mẫu số riêng từng metric, từng instance, từng cấu hình và báo cáo merge |
| COV-001–006 | 100% trên các cặp bin/cấu hình áp dụng | Danh mục đóng băng và hit counter gắn với run hợp lệ |
| Assertion | 100% assertion áp dụng có hoạt động thực, 0 lỗi | Lượt thử, antecedent, hoàn tất, pending, disable, cancel và failure cho từng property |
| Nghĩa vụ vplan | 100% có kết quả phù hợp | So khớp baseline, cấu hình, testcase, checkpoint, bin và run receipt |
| Mutation | 100% mutant đại diện không tương đương của danh mục được duyệt | Sai payload, mất/đúp/đảo thứ tự, sai pulse, sai block, sai retime, sai flush và mất xung REL là nhóm dự kiến |
| Regression | Tất cả job trong tier full đạt | Log, seed, filelist, waveform ưu tiên và kiểm run manifest |

Mỗi điểm code chưa hit phải có truy vết reachable → test, hoặc bằng chứng chứng minh unreachable/excluded và phê duyệt có tên, ngày, lý do. Báo cả mẫu số nguyên bản và mẫu số đã duyệt nếu có loại trừ. Kế hoạch hiện chưa đề xuất điểm nào để loại hoặc miễn. Không cộng phần trăm giữa các metric. Lưu các run thất bại và giữ test ưu tiên kể cả khi đóng góp coverage bằng 0. G5 quyết định việc chấp nhận coverage sau khi có số đo.

## 10. Rủi ro và phụ thuộc

| ID | Tình trạng và ảnh hưởng | Chủ thể xác nhận |
|---|---|---|
| RISK-01 | Cần xác nhận toolchain build và collector, đồng thời khóa mapping per-instance. Version query đã đạt; mô phỏng chưa chạy | DV |
| RISK-02 | §20.1 ghi wrapper SRAM chưa có, trong khi inventory tìm thấy tên tệp wrapper. Cần đóng băng và chứng minh Verilator dùng đúng wrapper/cell lúc elaborate, rồi đo nhánh MACRO | DV và thiết kế |
| RISK-03 | TEST-015 cần SDC (Synopsys Design Constraints), thư viện, corner và timing report; hồ sơ hiện chưa chứng minh có đủ đầu vào | Tích hợp |
| RISK-04 | Truy vết mã dự phòng và literal/tie-off có thể làm 100% raw bất khả thi. Báo điểm và bằng chứng sau baseline; chờ quyết định kỹ sư tại G5 khi có đề nghị loại | DV |
| RISK-05 | Mục tiêu throughput theo §10.4 từng dựa trên prototype. TEST-007 sẽ đo RTL tại các điểm kế hoạch, kể cả ở ngưỡng đủ depth | DV |
| RISK-06 | Tái lập hình nguyên mẫu TEST-016 cần baseline script, dữ liệu và tool; file trong cây đặc tả là đầu vào, chưa được chạy lại | DV |

## 11. Kiểm tra nhất quán

Chạy từ thư mục `002_SyncFIFO`.

```text
python <skill>/scripts/vlsit_verify_plan.py check sim/docs/00_plan/vplan.csv --spec-index sim/docs/00_plan/requirements.txt
python <skill>/scripts/vlsit_verify_plan.py matrix sim/docs/00_plan/vplan.csv --output sim/docs/00_plan/functional_matrix.md
```

Kết quả lệnh lưu tại [plan_check.txt](plan_check.txt). [signoff.md](signoff.md) giữ quyết định người dùng, danh mục cần duyệt và trạng thái các gate.
