# 002_SyncFIFO · Design Verification Specification

Kết quả mới nhất ghi tại [hồ sơ full regression](../full_regression_final_confirmation.md). Bản này giữ chi tiết cấu trúc và kết quả pilot để truy vết lịch sử.

| Item | Value |
|---|---|
| Document | dv_spec.md |
| IP | 002_SyncFIFO, `m_vlsit_sfifo_top` (`spec/SyncFIFO_Design_Specification.md:632-637`) |
| Version | 0.2-pilot |
| Issue | as-built, pilot sau G1 |
| Date | 2026-12-16 |
| Status | Kết quả pilot, chờ kỹ sư rà soát. No part of this document is a sign-off. |
| Author | Codex, tài liệu do AI soạn |
| Companion documents | `vplan.csv`, `functional_bins.csv`, `regression_testlist.csv`, `checkpoints.csv`, `signoff.md` |
| Diagram source | figures/g1_env_a.drawio, figures/g1_structure_a.drawio, figures/g1_model_a.drawio, figures/g1_env_b.drawio |

**How to read this document.** §1–3 đặt phạm vi, nguồn kỳ vọng và lựa chọn môi trường. §4–8 mô tả thiết kế đề xuất A để người duyệt đánh giá build, testcase và điều kiện PASS. §9–14 ghi danh mục, bằng chứng và trạng thái phê duyệt. Các tham chiếu path:line tính từ thư mục IP, đọc ngày 2026-12-16. Các tên tệp mới, câu lệnh build và API được ghi là thiết kế dự kiến. Kết quả thử pilot được trích từ run manifests và log; xem §9–12. Bản design đã duyệt được lưu tại [dv_spec_design_0.1.md](dv_spec_design_0.1.md).

## 1. Giới thiệu

### 1.1 Mục đích

Duyệt môi trường Verilator có thể tái lập TEST-012 trên mô hình bộ nhớ tĩnh (SRAM) và nhánh mảng, đo code coverage theo từng instance và kiểm toán bin COV-001–COV-006 cùng bằng chứng của từng run. Nguồn mục tiêu là `sim/docs/00_plan/verification_plan.md:198-223`.

### 1.2 Phạm vi và Out of scope

- Trong phạm vi: trực tiếp kiểm tra các cổng FIFO, hai clock liên quan, reset và flush, depth tối thiểu và lẻ, retime hai mức, đường SRAM mô hình, bao gồm năm họ cấu hình ở `sim/docs/00_plan/verification_plan.md:19-27`.
- Out of scope cho mô phỏng Verilator: formal theo `spec/SyncFIFO_Design_Specification.md:759-764`, timing vật lý do luồng phân tích định thời tĩnh (STA), mô hình layout SRAM, truyền X/Z bốn trạng thái và các yêu cầu cấp hệ thống. TEST-015 vẫn là nghĩa vụ STA riêng.

### 1.3 Nguồn tham chiếu

| Nguồn | Điều khoản |
|---|---|
| DES | `spec/SyncFIFO_Design_Specification.md:142-181`, `spec/SyncFIFO_Design_Specification.md:252-270`, `spec/SyncFIFO_Design_Specification.md:400-416`, `spec/SyncFIFO_Design_Specification.md:719-757` |
| G0 | `sim/docs/00_plan/signoff.md:12`, `sim/docs/00_plan/vplan.csv:1` |
| DB | `sim/docs/00_plan/functional_bins.csv:1`, `sim/docs/00_plan/regression_testlist.csv:1`, `sim/docs/00_plan/checkpoints.csv:1` |

### 1.4 Thuật ngữ

| Từ | Nghĩa |
|---|---|
| FIFO | First In, First Out, hàng đợi vào trước ra trước |
| RTL | Register-Transfer Level, mức truyền thanh ghi |
| DUT | Design Under Test, thiết kế cần kiểm chứng |
| BFM | Bus Functional Model, mô hình điều khiển giao dịch |
| SVA | SystemVerilog Assertions |
| FSM | Finite-State Machine, máy trạng thái hữu hạn |
| FST | Fast Signal Trace, định dạng waveform |
| STA | Static Timing Analysis, phân tích định thời tĩnh |

### 1.5 Ranh giới DUT

| Hạng mục | Value | Nguồn |
|---|---|---|
| Top và tham số | `m_vlsit_sfifo_top` với DEPTH, DATA_W, PTR_RETIME, MEM_USE_MACRO | `spec/SyncFIFO_Design_Specification.md:359-377` |
| Khối bên trong | Write control, read control, memory; CFG-MACRO gồm wrapper và cell model được elaborate trong DUT | `spec/SyncFIFO_Design_Specification.md:632-637`, `spec/SyncFIFO_Design_Specification.md:683-702` |
| Môi trường mô hình hóa | Producer, consumer, bộ điều khiển reset và bộ lập lịch hai clock liên quan. Array peer là DUT thứ hai ở TEST-012 | `spec/SyncFIFO_Design_Specification.md:718-728` |
| Clock/reset | Hai clock cùng nguồn, assert hai reset đồng thời, mỗi miền release đồng bộ | `spec/SyncFIFO_Design_Specification.md:159-163`, `spec/SyncFIFO_Design_Specification.md:345-351` |

### 1.6 Tài liệu cũ và phần thay thế

| Tài liệu | Nội dung cũ | Phần kế nhiệm |
|---|---|---|
| `verification/docs/verificationREADME.md:1` | Luồng chạy Icarus và ghi chú waveform | §4.7, §6, §8.5; tài liệu cũ vẫn mô tả luồng cũ |
| `verification/docs/legacy_planREADME.md:1` | Vị trí lưu test plan | Vplan G0 và §2.6 |

## 2. Chiến lược

### 2.1 Mục tiêu

1. Deque độc lập xác nhận word đúng thứ tự, đủ số lượng và show-ahead đúng lúc theo `spec/SyncFIFO_Design_Specification.md:146-155`.
2. Checker biên và mô hình theo cạnh xác nhận cờ, threshold, xung lỗi và throughput theo `spec/SyncFIFO_Design_Specification.md:149-175`.
3. Checker reset xác nhận bên đọc chặn, reset, nhả trước bên ghi, retime riêng mỗi chiều theo quyết định 2B và xử lý xung lặp qua REL theo `spec/SyncFIFO_Design_Specification.md:164-171`, `spec/SyncFIFO_Design_Specification.md:572-581`.
4. Cùng stimulus và oracle phán định cả macro và array peer theo `spec/SyncFIFO_Design_Specification.md:179`, `spec/SyncFIFO_Design_Specification.md:728`.
5. Bộ tổng hợp kiểm tra 100% từng metric code hỗ trợ và 100% cặp bin/cấu hình chức năng áp dụng theo `sim/docs/00_plan/verification_plan.md:213-223`.

### 2.2 Cấp kiểm chứng

| Cấp | Phạm vi | Vị trí dự kiến | Tool | Oracle |
|---|---|---|---|---|
| Qualification | Hàng đợi, visibility và checker trong ca known-good/known-bad | `models/`, `tests/qualification/` | Python, Verilator tùy checker | Bảng kỳ vọng dựng từ đặc tả và mutant đã duyệt |
| Block | Toàn SyncFIFO, thêm array peer khi chạy TEST-012 | `tb/`, `env/`, `tests/` | Verilator | Model độc lập, scoreboard, bind checks, coverage |
| Review | Cấu trúc, STA và waveform nguồn | `docs/`, `runs/` | Lint, STA theo tích hợp, thao tác có log | Biên bản và đối chiếu nguồn |

### 2.3 Nguyên tắc

Oracle dựa trên sự kiện giao dịch và độ trễ quan sát trong đặc tả. Một lỗi được bắt khi xuất hiện, giữ first failure và mọi receipt liên quan. Chạy một job, cập nhật ngân sách sau pilot theo `sim/env/resource_budget.json:15-21`. Chỉ thu tín hiệu và cửa sổ cần thiết theo danh mục waveform G0.

### 2.4 Phân bổ phương pháp

| Nhóm | Cấp khối | Oracle | Hoạt động dự kiến | Status |
|---|---|---|---|---|
| Data path, wrap, backpressure | TEST-002–008, TEST-017 | Deque + timing theo cạnh | SVA-001–008, 011 | Planned |
| Clock, reset và flush | TEST-001, TEST-009–011 | Scheduler, lịch sử theo miền | SVA-009/010, check reset từng trạng thái | Planned |
| SRAM và tham số | TEST-012–014 | Oracle độc lập và so từng chu kỳ | Số đếm read/write/address của nhánh macro, lint | Planned |
| STA và tái lập waveform | TEST-015–016 | Timing report, inventory nguồn | Rà soát và hash | Planned |
| Lỗi xung/accept | ADD-001 | Oracle pulse và reject | Known-bad, mutant riêng | Planned |

### 2.5 Mục tiêu chi phối kiến trúc

| Khía cạnh | Giá trị cho quyết định | Nguồn |
|---|---|---|
| Giao tiếp | FIFO riêng, native SystemVerilog hoặc C++ scheduler | `spec/SyncFIFO_Design_Specification.md:252-270` |
| Oracle | Python sinh vector + sidecar hoặc C++ online. So tại mô phỏng | §3 |
| Tái sử dụng dọc | Có thể gắn monitor/checker ở biên khối; nhu cầu tích hợp SoC chưa xác nhận | §3.2 |
| Tái sử dụng ngang | Tách scheduler và deque khỏi kích thước cấu hình. Nhu cầu IP đích khác chưa xác nhận | §3.2 |
| Ma trận | Năm họ, các biến thể lấy từ testlist và dải điểm G0 | `sim/docs/00_plan/verification_plan.md:19-27` |
| Tool | Verilator và executable coverage 5.053 đã kiểm phiên bản; build thử và tình trạng behavior của collector chưa đo | `sim/README.md:15-21` |
| Lịch và kinh nghiệm nhóm | Chưa xác nhận; không dùng số person-week chưa có căn cứ để chọn | §3.2 |

### 2.6 Truy vết

Lệnh xuất truy vết đầy đủ từ vplan. Bảng dưới tóm tắt test, checker ví dụ và số nghĩa vụ trên mỗi yêu cầu; xuất toàn bộ để tra từng cấu hình và bin.

```text
python SKILL_DIR/scripts/vlsit_verify_plan.py export sim/docs/00_plan/vplan.csv --format markdown
```

| Requirement | Testcases (ví dụ) | Checks (ví dụ) | Bins/observations | Nghĩa vụ | Latest result |
|---|---|---|---:|---:|---|
| REQ-CLK-001 | `t_002_scoreboard_base` | `chk_clk_001` | 17 | 23 | Not run |
| REQ-CLK-002 | `t_014_structural_base` | `chk_clk_002` | 2 | 7 | Not run |
| REQ-CLK-003 | `t_006_retime_base` | `chk_clk_003` | 4 | 8 | Not run |
| REQ-FUNC-001 | `t_002_scoreboard_base` | `chk_func_001, a_sva_001` | 4 | 13 | Not run |
| REQ-FUNC-002 | `t_002_scoreboard_base` | `chk_func_002, a_sva_002` | 4 | 13 | Not run |
| REQ-FUNC-003 | `t_001_hw_reset_base` | `chk_func_003, a_sva_008` | 10 | 30 | Not run |
| REQ-FUNC-004 | `t_002_scoreboard_base` | `chk_func_004, a_sva_005` | 12 | 30 | Not run |
| REQ-FUNC-005 | `t_004_underflow_base` | `chk_func_005, a_sva_004` | 10 | 20 | Not run |
| REQ-FUNC-006 | `t_002_scoreboard_base` | `chk_func_006, a_sva_011` | 7 | 15 | Not run |
| REQ-FUNC-007 | `t_005_threshold_base` | `chk_func_007` | 2 | 3 | Not run |
| REQ-FUNC-008 | `t_003_overflow_base` | `chk_func_008, a_sva_006` | 4 | 9 | Not run |
| REQ-FUNC-009 | `t_004_underflow_base` | `chk_func_009, a_sva_007` | 4 | 9 | Not run |
| REQ-FUNC-010 | `t_002_scoreboard_base` | `chk_func_010, a_sva_003` | 5 | 21 | Not run |
| REQ-IF-001 | `t_013_param_sweep_min` | `chk_if_001` | 2 | 7 | Not run |
| REQ-IF-002 | `t_014_structural_base` | `chk_if_002` | 1 | 5 | Not run |
| REQ-IF-003 | `t_002_scoreboard_base` | `chk_if_003` | 3 | 12 | Not run |
| REQ-PARAM-001 | `t_013_param_sweep_min` | `chk_param_001` | 1 | 2 | Not run |
| REQ-PERF-001 | `t_007_stream_base` | `chk_perf_001` | 1 | 2 | Not run |
| REQ-PERF-002 | `t_007_stream_base` | `chk_perf_002` | 1 | 2 | Not run |
| REQ-PERF-003 | `t_006_retime_base` | `chk_perf_003` | 1 | 2 | Not run |
| REQ-PERF-004 | `t_006_retime_base` | `chk_perf_004` | 1 | 2 | Not run |
| REQ-PERF-005 | `t_003_overflow_base` | `chk_perf_005` | 3 | 12 | Not run |
| REQ-RESET-001 | `t_001_hw_reset_base` | `chk_reset_001` | 2 | 6 | Not run |
| REQ-RESET-002 | `t_001_hw_reset_base` | `chk_reset_002` | 3 | 11 | Not run |
| REQ-RTL-001 | `t_014_structural_base` | `chk_rtl_001` | 1 | 5 | Not run |
| REQ-RTL-002 | `t_012_macro_compare_macro` | `chk_rtl_002` | 2 | 6 | Not run |
| REQ-RTL-003 | `t_014_structural_base` | `chk_rtl_003` | 1 | 5 | Not run |
| REQ-SRST-001 | `t_009_flush_base` | `chk_srst_001` | 3 | 7 | Not run |
| REQ-SRST-002 | `t_009_flush_base` | `chk_srst_002, a_sva_009` | 2 | 7 | Not run |
| REQ-SRST-003 | `t_009_flush_base` | `chk_srst_003, a_sva_009` | 3 | 7 | Not run |
| REQ-SRST-004 | `t_009_flush_base` | `chk_srst_004` | 5 | 10 | Not run |
| REQ-SRST-005 | `t_001_hw_reset_base` | `chk_srst_005` | 4 | 9 | Not run |
| REQ-SRST-006 | `t_009_flush_base` | `chk_srst_006, a_sva_010` | 2 | 7 | Not run |
| REQ-SRST-007 | `t_001_hw_reset_base` | `chk_srst_007` | 9 | 6 | Not run |
| REQ-SRST-008 | `t_010_reset_priority_base` | `chk_srst_008` | 1 | 5 | Not run |
| REQ-VER-001 | `t_016_wave_sources_base` | `chk_ver_001` | 1 | 1 | Not run |
| REQ-VER-002 | `t_017_regression_base` | `chk_ver_002` | 1 | 2 | Not run |

Bộ kiểm tra G0 ghi không có yêu cầu thiếu test, check hoặc điểm evidence/bin trong phạm vi của vplan ở `sim/docs/00_plan/plan_check.txt:1-2`.

## 3. Các lựa chọn môi trường

### 3.1 Phương án

#### Option A · SystemVerilog phân lớp và oracle Python chạy theo lô

[Draw.io phương án A](figures/g1_env_a.drawio). Python dựng stimulus và các mẫu kỳ vọng từ hợp đồng reset/visibility. Testbench SystemVerilog đọc vector, drive lệch cạnh, lấy mẫu, so sánh tức thời bằng scoreboard, bind assertion và ghi coverage. Dùng lại kịch bản G0, waveform chuẩn và các ý tưởng stimulus đã rà soát từ môi trường cũ. Test mới thêm cấu hình và gọi API kịch bản, ví dụ `add_reset_then_refill`.

#### Option B · Verilator C++ harness và oracle C++ online

![Environment B, scheduler C++ và các oracle](figures/g1_env_b.svg)

[Draw.io phương án B](figures/g1_env_b.drawio). C++ điều khiển hai clock qua các nhóm timestamp, giữ hai snapshot quan sát trước/sau `eval` và đối chiếu reference deque trực tiếp từng sự kiện. Assertion và quan sát trạng thái nội bộ dùng SystemVerilog bind/boundary adapter. Dùng lại testlist, danh mục bin và known-answer từ đặc tả. Test mới đăng ký kịch bản C++ với lệnh `controller.add_reset_then_refill(config)`.

### 3.2 So sánh

| Tiêu chí | A · SV + Python batch | B · C++ online |
|---|---|---|
| Tái sử dụng giữa testcase | Driver, monitor, SV checker và queue oracle chia sẻ | Scheduler, event API và model C++ chia sẻ |
| Tái sử dụng dọc | Monitor và bind checker có thể gắn ở biên IP SoC | Monitor/bind có thể tái dùng; host scheduler cần wrapper mới khi top đổi |
| Tái sử dụng ngang | Vector schema và scheduler áp dụng cho cùng loại FIFO | API scheduler, deque và event matcher tái dùng trong harness C++ |
| Viết testcase | Chọn cấu hình, gọi scenario API, thêm entry testlist | Đăng ký C++ scenario, biên dịch lại khi code thay đổi |
| Công xây dựng | Vector schema, scoreboard SV và adapter run | Vòng `eval`, types của Verilator và event stream, plus bind adapter |
| Hiệu năng | I/O vector theo lô; đo số cycle/s trong pilot | Giao dịch in-process, không đọc vector lớn; tốc độ chưa đo |
| Random và coverage | Random có seed ở Python, Verilator code và bind coverage | Random có seed ở C++, Verilator code và bind coverage |
| Tích hợp oracle | Sidecar chuẩn hóa giữ độc lập với DUT | Model gọi cùng scheduler, tách kiểu dữ liệu khỏi DUT handle |
| Debug | Có artifact input/expectation và waveform đối chiếu | Event trace linh hoạt; cần lưu accepted/config event để replay |
| Công cụ | Verilator, Python, toolchain C++; không cần Universal Verification Methodology (UVM) | Verilator, toolchain C++; Python cho workspace và báo cáo; không cần UVM |
| Đường học | Chủ yếu SV + Python, kinh nghiệm nhóm chưa xác nhận | C++ và quy tắc `eval`, kinh nghiệm nhóm chưa xác nhận |
| Rủi ro chính | Đồng bộ vector/sidecar và timeout khi phát sinh sai lệch | Điểm lấy mẫu trùng cạnh và coupling API sinh bởi Verilator |
| Phù hợp FIFO | Giao dịch dự đoán được, dễ audit từng cạnh | Hữu ích nếu cần phản hồi tức thời hoặc stress dài |

### 3.3 Phương án đề xuất

**A**. Lịch hai clock và kịch bản reset có thể mô tả theo nhóm cạnh. Vector và sidecar giữ đầu vào độc lập có thể replay cho CFG-MACRO lẫn array ở cùng bộ tham số. SV bind theo dõi COV-006 và reset từng trạng thái ngay trong mô phỏng. Phương án B vẫn đáp ứng phạm vi nếu ưu tiên điều khiển thích nghi hoặc nhóm muốn giữ oracle và driver trong C++.

### 3.4 Lựa chọn của người dùng

| Decision | Value |
|---|---|
| Chosen option | A · SystemVerilog phân lớp và oracle Python chạy theo lô |
| User's reason or own idea (verbatim) | “Chọn A vì dễ tái lập và đối chiếu SRAM với mảng bằng cùng bộ vector.” |
| Date and person | 2026-12-16, Nguyễn Quân |

§4–8 là đặc tả thiết kế phương án A đã được duyệt.

## 4. Kiến trúc phương án A

Hiện trạng pilot: driver, lấy mẫu monitor và so sánh scoreboard dùng các task/block trong `tb/tb_sfifo_verilator.sv:29-121`. Các module `sfifo_driver`, `sfifo_monitor`, `sfifo_scoreboard` và gói kịch bản SV trong sơ đồ là mục tiêu phân lớp; pilot vẫn đóng gói chúng trong top và giữ composition ở Python. Checker bind và collector bin có file riêng.

### 4.1 Sơ đồ

![Figure 1 - Environment A](figures/g1_env_a.svg)

*Figure 1 - Environment. Mũi tên cho thấy stimulus, quan sát và dữ liệu oracle. Mỗi nhánh được so độc lập.*

![Figure 2 - Testbench structure](figures/g1_structure_a.svg)

*Figure 2 - Testbench structure. Gói kịch bản chọn pha clock/reset và test, interface nối vào wrapper với tối đa hai instance trong kịch bản macro.*

Legend trong từng hình dùng xanh lá cho nguồn drive, xanh lam cho phần chỉ đọc, viền vàng cho ranh giới DUT, xám cho host/interface. Nhãn bind đánh dấu probe chỉ đọc tín hiệu nội bộ. Trừ tên top DUT, tên sơ đồ là định danh dự kiến trong §4.3.

### 4.2 Các lớp

Runner chọn tuple và seed → Python dựng vector và sidecar → SV scenario package và driver → interface và wrapper → monitor, bind checker, coverage và scoreboard → runner xuất receipt. Macro peer nhận cùng lệnh, cùng cạnh và có luồng quan sát riêng. Ghi từng biến thể theo hash nguồn, config, instance và tham số.

### 4.3 File map dự kiến

| Tệp | Thành phần | Vai trò |
|---|---|---|
| `scripts/run_verilator.py` | `run_verilator.py` | Build, run, thu hồi log, database và receipt |
| `models/sfifo_vectors.py` | `sfifo_vectors.py` | Scenario batch, deque, expected timing |
| `tests/sfifo_scenarios_pkg.sv` | `sfifo_scenarios_pkg` | Base dispatch và composition test |
| `env/sfifo_driver.sv`, `env/sfifo_if.sv` | `sfifo_driver`, `sfifo_if` | Lập lịch clock/reset và drive cổng |
| `tb/tb_sfifo_verilator.sv`, `tb/sfifo_dut_pair.sv` | `tb_sfifo_verilator`, `sfifo_dut_pair` | Top tích hợp với primary và array peer tùy case |
| `env/sfifo_monitor.sv`, `env/sfifo_scoreboard.sv` | `sfifo_monitor`, `sfifo_scoreboard` | Mẫu thụ động, so khớp có verdict |
| `env/sfifo_checker.sv`, `env/sfifo_coverage.sv` | `sfifo_checker`, `sfifo_coverage` | Bind, hit counter và bin observation |
| `env/filelists/common.f`, `env/filelists/macro.f` | Filelist từ dependency snapshot | Compile cùng tree đã đóng băng |

### 4.4 Cấu hình

Dùng đủ bốn tham số ở `spec/SyncFIFO_Design_Specification.md:359-369`, ánh xạ năm họ và các điểm quét ở `sim/docs/00_plan/verification_plan.md:19-27`. Default là DEPTH=8, DATA_W=32, PTR_RETIME=0 và MEM_USE_MACRO=0. Runtime selector gồm test, seed, tỷ số, pha, timeout, threshold mỗi epoch và lưu waveform. Giữ `fixture=macro_pair` cho TEST-012 để cấu hình array peer cùng depth, width, retime và khác duy nhất MEM_USE_MACRO.

### 4.5 Bố trí thư mục

`dut/` khóa RTL và thư viện cần thiết; `env/` giữ BFM/checker, filelist và tool lock; `tb/` chứa tích hợp; `models/` chứa oracle; `tests/` giữ scenario và qualification; `runs/`, `coverage/`, `snapshots/` giữ evidence. Trạng thái scaffold được diễn giải ở `sim/README.md:1-45`.

### 4.6 Giao diện

Cột Direction theo DUT, WR/RD là miền clock, DATA_W và OCC_W theo `spec/SyncFIFO_Design_Specification.md:363-369`. Giao thức là mức và cạnh riêng của FIFO đặc tả v0.1.

| Signals | Width | Direction | Clock | Reset | Thành phần | Nguồn |
|---|---|---|---|---|---|---|
| `i_clk_wr` | 1 | Vào | WR | Clock | Driver → DUT và monitor | `spec/SyncFIFO_Design_Specification.md:252` |
| `i_rst_n_wr` | 1 | Vào | WR | Assert async, release theo WR | Driver → DUT và monitor | `spec/SyncFIFO_Design_Specification.md:253` |
| `i_wr_en` | 1 | Vào | WR | WR | Driver → DUT và monitor | `spec/SyncFIFO_Design_Specification.md:254` |
| `i_wr_data` | DATA_W | Vào | WR | WR | Driver → DUT và monitor | `spec/SyncFIFO_Design_Specification.md:255` |
| `i_full_thr` | OCC_W | Vào | WR, tĩnh | Giá trị chọn trước epoch | Driver → DUT và monitor | `spec/SyncFIFO_Design_Specification.md:256` |
| `i_rst_n_sw` | 1 | Vào | WR | WR | Driver → DUT và monitor | `spec/SyncFIFO_Design_Specification.md:257` |
| `o_sw_rst_busy` | 1 | Ra | WR | WR | DUT → monitor | `spec/SyncFIFO_Design_Specification.md:258` |
| `o_full` | 1 | Ra | WR và block | WR | DUT → monitor | `spec/SyncFIFO_Design_Specification.md:259` |
| `o_full_thr` | 1 | Ra | WR và block | WR | DUT → monitor | `spec/SyncFIFO_Design_Specification.md:260` |
| `o_overflow` | 1 | Ra | WR | WR | DUT → monitor | `spec/SyncFIFO_Design_Specification.md:261` |
| `i_clk_rd` | 1 | Vào | RD | Clock | Driver → DUT và monitor | `spec/SyncFIFO_Design_Specification.md:262` |
| `i_rst_n_rd` | 1 | Vào | RD | Assert async, release theo RD | Driver → DUT và monitor | `spec/SyncFIFO_Design_Specification.md:263` |
| `i_rd_en` | 1 | Vào | RD | RD | Driver → DUT và monitor | `spec/SyncFIFO_Design_Specification.md:264` |
| `i_empty_thr` | OCC_W | Vào | RD, tĩnh | Giá trị chọn trước epoch | Driver → DUT và monitor | `spec/SyncFIFO_Design_Specification.md:265` |
| `o_rd_data` | DATA_W | Ra | RD | Payload không reset | DUT → monitor | `spec/SyncFIFO_Design_Specification.md:266` |
| `o_empty` | 1 | Ra | RD và block | RD | DUT → monitor | `spec/SyncFIFO_Design_Specification.md:267` |
| `o_empty_thr` | 1 | Ra | RD và block | RD | DUT → monitor | `spec/SyncFIFO_Design_Specification.md:268` |
| `o_underflow` | 1 | Ra | RD | RD | DUT → monitor | `spec/SyncFIFO_Design_Specification.md:269` |
| `o_rd_blk` | 1 | Ra | RD và request đã thấy | RD | DUT → monitor | `spec/SyncFIFO_Design_Specification.md:270` |

| Luồng verification | Payload và timing |
|---|---|
| Scenario → driver | config, tuple, seed, nhóm timestamp, enables/data/reset. Drive mức input trước cạnh lấy mẫu |
| Model → scoreboard | epoch, edge ordinal, domain, kỳ vọng chấp nhận và payload, thời hạn, expected flags |
| Monitor → checker/scoreboard/coverage | Mẫu pre-edge và post-settle, valid, state chỉ đọc; cùng ordinal từ scheduler, reset đổi epoch |
| Checker/coverage → runner | Hit counters, trạng thái kiểm tra và nguồn artifact mỗi case; runner xử lý sau khi executable kết thúc |

### 4.7 Build flow dự kiến

Chạy từ `sim/`; mọi filelist tương đối với thư mục đó. Các lệnh dưới là giao diện dự kiến, trạng thái chưa triển khai. Build Verilator dùng assertion, trace có giới hạn và các loại instrumentation đã xác minh trong pilot. Tool lock ghi đường dẫn thực, option, compiler, flags, macro dependencies và seed; manifest không lưu secret.

| Cấu hình | Filelist | Command |
|---|---|---|
| CFG-BASE | `env/filelists/common.f` | `python scripts/run_verilator.py --config CFG-BASE --test TEST-002 --seed 1` |
| CFG-RETIME | `env/filelists/common.f` | `python scripts/run_verilator.py --config CFG-RETIME --test TEST-010 --seed 1` |
| CFG-MACRO | `env/filelists/macro.f` | `python scripts/run_verilator.py --config CFG-MACRO --test TEST-012 --seed 1` |
| CFG-ODD | `env/filelists/common.f` | `python scripts/run_verilator.py --config CFG-ODD --test TEST-008 --seed 1` |
| CFG-MIN | `env/filelists/common.f` | `python scripts/run_verilator.py --config CFG-MIN --test TEST-013 --seed 1` |

## 5. Thành phần

### 5.1 run_verilator.py: Runner

**Purpose.** Nhận config/test/seed, khóa đúng build fingerprint, chạy một job và lưu receipt. Build theo §4.7.

**Limitations.** Không quyết định đúng sai chức năng từ log chữ. Thời gian build và runtime là số đo tài nguyên, không phải oracle.

**Internal diagram.** Xem §4.1. Thành phần dùng cổng và tham số ở §4.3–4.6, với API hoặc hành vi ở §7–8.

### 5.2 sfifo_vectors.py: Mô hình độc lập

**Purpose.** API dự kiến nhận config, seed, timeline; phát vectors và expected sidecar có schema. Deque quản lý thứ tự, visibility và epoch reset quản lý thời điểm, theo đặc tả §10.

**Limitations.** Không mô phỏng layout SRAM, không dựa vào trạng thái quan sát từ DUT để sinh kỳ vọng.

**Internal diagram.** ![Mô hình batch theo nhóm cạnh](figures/g1_model_a.svg) · [Draw.io](figures/g1_model_a.drawio).

### 5.3 sfifo_scenarios_pkg: Lớp test

**Purpose.** Đọc selector từ harness, dùng API §7.3 để ghép kịch bản G0. Nhân va chạm đồng thời theo nhóm timestamp.

**Limitations.** Không quyết định pass/fail, số bước log chỉ là chẩn đoán.

**Internal diagram.** Xem §4.1. Thành phần dùng cổng và tham số ở §4.3–4.6, với API hoặc hành vi ở §7–8.

### 5.4 sfifo_driver: BFM drive

**Purpose.** Drive data và enables trước cạnh; phát cạnh clock trùng trong cùng nhóm. Assert hai hardware reset cùng lúc, release theo miền.

**Limitations.** Không đo timing vật lý. Không làm chủ oracle.

**Internal diagram.** Xem §4.1. Thành phần dùng cổng và tham số ở §4.3–4.6, với API hoặc hành vi ở §7–8.

### 5.5 sfifo_if: Interface

**Purpose.** Gom tất cả cổng width theo §4.6, có phía driver và monitor thụ động.

**Limitations.** Không bao hàm scoreboard hoặc access trái ranh giới.

**Internal diagram.** Xem §4.1. Thành phần dùng cổng và tham số ở §4.3–4.6, với API hoặc hành vi ở §7–8.

### 5.6 tb_sfifo_verilator: Top mô phỏng

**Purpose.** Nối driver, wrapper, monitor, scoreboard và coverage. Chuyển run knobs thành config đã khóa.

**Limitations.** Kết nối cần được xác thực khi build pilot.

**Internal diagram.** Xem §4.1. Thành phần dùng cổng và tham số ở §4.3–4.6, với API hoặc hành vi ở §7–8.

### 5.7 sfifo_dut_pair: Adapter tích hợp

**Purpose.** Nối primary; với CFG-MACRO TEST-012 thêm array peer cùng tuple và stimulus, giữ output tách theo instance.

**Limitations.** Array peer có thể trùng lỗi với macro, do đó cả hai đều qua oracle độc lập.

**Internal diagram.** Xem §4.1. Thành phần dùng cổng và tham số ở §4.3–4.6, với API hoặc hành vi ở §7–8.

### 5.8 sfifo_monitor: Monitor

**Purpose.** Lấy mẫu pre-edge và settled post-edge ở cả hai miền; publish theo ordinal và reset epoch.

**Limitations.** Không drive DUT; sampling là quan sát rời rạc, không phát hiện glitch vật lý giữa hai lần lấy mẫu.

**Internal diagram.** Xem §4.1. Thành phần dùng cổng và tham số ở §4.3–4.6, với API hoặc hành vi ở §7–8.

### 5.9 sfifo_scoreboard: So kết quả

**Purpose.** Đọc sidecar và mẫu monitor, so theo instance/epoch/domain/edge. So đầu hàng trước cạnh đọc và giá trị flags sau settle.

**Limitations.** Không phát hiện điểm chưa được testcase kích hoạt; debug text không cấp pass.

**Internal diagram.** Xem §4.1. Thành phần dùng cổng và tham số ở §4.3–4.6, với API hoặc hành vi ở §7–8.

### 5.10 sfifo_checker: Bind assertion

**Purpose.** Gắn top và read/write control theo §8.8, port có tham số và đếm hoạt động. Probe state và pointer là chỉ đọc.

**Limitations.** Không chứng minh toàn bộ miền trạng thái; bind path sẽ xác nhận từ filelist sau G1.

**Internal diagram.** Xem §4.1. Thành phần dùng cổng và tham số ở §4.3–4.6, với API hoặc hành vi ở §7–8.

### 5.11 sfifo_coverage: Collector

**Purpose.** Ghi hit thành từng cặp bin/cấu hình, gắn instance và event; để runner merge sau khi nhận verdict.

**Limitations.** Hit không thay thế oracle. Point không instrument cần báo riêng.

**Internal diagram.** Xem §4.1. Thành phần dùng cổng và tham số ở §4.3–4.6, với API hoặc hành vi ở §7–8.

## 6. Phương pháp và tái sử dụng

### 6.1 Phương pháp

Bắt đầu bằng qualification oracle, sau đó build/lint hai nhánh, chạy smoke và đo pilot. Kịch bản directed đánh trạng thái biên, wrap, clock, reset; constrained-random thêm dữ liệu và mật độ request hợp lệ; ca âm kiểm overflow/underflow qua cổng. Mutant dùng luồng qualification có artifact riêng. Giữ các ca bug và chạy lại regression dù không thêm bin.

### 6.2 Thiết kế tái sử dụng

Kịch bản mới chỉ chọn cấu hình và ghép scenario API. Monitor dùng lại ở biên IP. Planned command giải quyết vector, probe và bind dựa trên filelist của workspace; ghi lý do khi cần đổi lớp dùng chung và cập nhật §6.

### 6.3 Coverage

| Metric | Target | Nguồn và tính điểm |
|---|---|---|
| Line, branch, condition/expression, toggle, FSM | 100% từng metric Verilator hỗ trợ trên DUT và thư viện SRAM trong phạm vi | Lưu raw point, source hash, hierarchy, tuple và run ID. Chốt hỗ trợ từng metric trong pilot |
| COV-001–COV-006 | 100% các cặp áp dụng | `functional_bins.csv`; ít nhất một hit hợp lệ mỗi cặp |
| SVA-001–011 và các checker | 100% áp dụng có hoạt động thực, 0 lỗi | Hit/attempt, antecedent, completed, pending, cancel, reset-disabled và failures |
| Obligation G0 và mutation | 100% các nghĩa vụ kế hoạch và mutant đại diện không tương đương được duyệt | Receipt, manifest và catalog có hash; mục tiêu ở `sim/docs/00_plan/verification_plan.md:213-223` |

- Merge: hợp identity điểm/bin, chỉ lấy dữ liệu từ lần chạy đúng source, instance và tuple, giữ báo cáo thô và per-instance. Point chỉ đặc hữu một build vẫn giữ mẫu số riêng.
- Exclusions: ghi từng điểm lý do, bằng chứng và tên người duyệt tại G5. Baseline giữ mọi point raw. Không gộp phần trăm giữa các metric.
- Fast closure: xếp testcase theo gain thực, giữ test phát hiện lỗi, tạo testcase biên cho điểm reachable, chứng minh ứng viên unreachable trước khi đề nghị loại.

### 6.4 Regression và nhánh

| Tier | Seeds | Time budget | Nguồn |
|---|---|---|---|
| Smoke | 1 | 60 s/case, build 600 s đề xuất | `sim/docs/00_plan/verification_plan.md:169-175` |
| Nightly | 1, 17, 101 theo testlist | 60 s/job đề xuất | `sim/docs/00_plan/verification_plan.md:169-175` |
| Full | Từng hàng testlist | 60 s/mô phỏng và 600 s/build hay review tự động | `sim/docs/00_plan/verification_plan.md:169-175` |

| Branch | Applies | Lệnh hoặc lý do |
|---|---|---|
| RTL | Có | Runner §4.7 với instrumented build, đúng manifest |
| Netlist | Chưa có baseline | TEST-015 ở luồng STA, cần netlist, thư viện và corner do tích hợp cấp |
| Metastability | Không | Hai clock đồng bộ và crossing định thời theo `spec/SyncFIFO_Design_Specification.md:759-764` |

## 7. Viết testcase

### 7.1 Mẫu testcase dự kiến

```systemverilog
// Test ID: TEST-012, macro parity
// Priority: high; lỗi ở nhánh bộ nhớ thay thế có thể đổi data/flags
// Purpose: kiểm FIFO macro và array cùng vector từ cùng oracle độc lập
// Requirements: REQ-RTL-002, REQ-FUNC-001–009, REQ-SRST-004/005
// Configuration: CFG-MACRO, width=32, depth=8, retime=0, seed=1
// Software flow: N/A, FIFO không có thanh ghi. Reset, fill, block,
// drain, wrap, software flush, refill rồi drain đến rỗng.
// Stimulus: cùng input ở cả hai DUT, capture quanh wrap và flush.
// Checks: CP-012-01 đến CP-012-06; dùng tiêu chí trong checkpoints.csv.
// Expected: payload và flag/pulse đúng ở từng cạnh; queue rỗng sau drain.
// Defect: lệch latency SRAM, sai address, payload cũ xuất hiện sau flush.
// Oracle: macro và array đối chiếu riêng với model; mỗi edge còn so peer.
// Replay: python scripts/run_verilator.py --config CFG-MACRO --test TEST-012 --seed 1
// Waveform: waves/t_012_macro_compare_macro.fst trong run manifest.
// Evidence: runner điền run ID và hash sau thực thi.
virtual task compose(sfifo_scenario_builder scenario);
  scenario.add_fill_wrap_flush_and_drain();
endtask
```

### 7.2 Cấu hình tại build

Không đổi tham số sau elaborate. Biến thể array peer là cấu hình harness và không đổi tuple của DUT macro. Compile defines phải được khóa theo dependency export trước pilot, hiện chưa xác nhận.

### 7.3 API dự kiến

| API | Mục đích | Kiểm và deadline |
|---|---|---|
| `add_fill_wrap_flush_and_drain()` | Gọi reusable scenario macro parity | Checkpoint CP-012-01..06, thời hạn theo testlist |
| `add_reset_then_refill()` | Đặt hard-reset hoặc SW reset rồi kiểm restart | Timeout ràng buộc bởi timeline reset và watchdog job |
| `finish_with_drain()` | Dừng producer, drain và so hàng đợi | Kết thúc chờ có giới hạn; phần tử còn lại gây fail |

### 7.4 Quy tắc testcase

1. Khai báo cấu hình, requirement, waveform và ít nhất năm checkpoint có điều kiện kích hoạt, kỳ vọng và check ID.
2. Lấy kỳ vọng từ đặc tả 0.1 và quyết định 2B, ghi rõ stimulus ngoài luồng chuẩn khi kiểm lỗi. Không force nội bộ DUT.
3. Dùng seed công khai và cùng format runner; thêm vào testlist và giữ testcase sửa lỗi trong regression.
4. Drive qua API kịch bản. Thay đổi tái sử dụng được ghi vào §6.

### 7.5 Ví dụ kết hợp

TEST-012 đưa macro và array qua cùng reset, ghi tới full, ghi bị từ chối, đọc để giải phóng, wrap, software flush và ghi mẫu khác sau restart. So flags và xung ở từng cạnh, chỉ so data khi valid, overlay peer comparison trên oracle độc lập. Tương tác mode memory, payload và flush được truy về `checkpoints.csv` với nhóm CP-012, và `spec/SyncFIFO_Design_Specification.md:728`.

### 7.6 Chạy testcase

```text
python scripts/run_verilator.py --config CFG-MACRO --test TEST-012 --seed 1
```

Lệnh dự kiến từ §4.7. Runner và manifest chưa triển khai.

### 7.7 Checklist review

| Mục | Câu hỏi |
|---|---|
| Truy vết | Cấu hình, requirement và năm checkpoint có trong testlist và vplan? |
| Drive | Reset và cạnh đồng thời có được sắp lịch race-free? |
| Kỳ vọng | Expected values có nguồn đặc tả và checker hoạt động? |
| Kết thúc | Hàng đợi rỗng và counter ghi mọi phần tử đã phát/nhận/flush? |
| Replay | Seed, tuple, timeout, tool lock và waveform đã là hiện vật? |
| Âm | Mutant hoặc fault được khai báo, time-bounded và thu đúng lỗi? |

### 7.8 Testcase structure, randomization and self-checking

Mỗi ca setup → reset epoch → stress/directed → drain → verdict. Dùng một seed, ghi seed và mọi tuple đầu run. Replay dùng lại seed và lệnh của §7.6 từ run manifest. Điều kiện self-check là so expected/observed tại mô phỏng; waveform dành cho chẩn đoán kỹ sư.

## 8. Bảo đảm tính đúng

### 8.1 Oracle

| Oracle | Kỳ vọng và quan sát | Phát hiện | What it cannot detect |
|---|---|---|---|
| Deque và scoreboard | Ordering và validity theo đặc tả; monitor data pre-edge | Lỗi mất, đúp, đảo, stale và payload | Timing vật lý, lỗi ở edge chưa kích hoạt |
| Clock/reset/visibility checker | Tiền trạng thái, state/probe read-only và flags sau settle | Retiming sai, block sai, busy sai, reset không ưu tiên | Glitch sub-cycle, behavior X/Z trong mô phỏng hai trạng thái |
| Macro peer comparator | Vector chung, đối chiếu flags/pulse/data valid | Sai biệt giữa hai nhánh qua đường wrapper | Lỗi chung giữa hai nhánh, cần scoreboard riêng |
| Counter và runner | Danh mục đã duyệt, source-bound artifact và kết quả executable | Thiếu bin/test và inconsistent result | Hành vi sai không nằm trong oracle hoặc catalog |

### 8.2 Định chuẩn oracle

| Oracle | Known-answer và known-bad | Kết quả |
|---|---|---|
| Deque | Coincident edge, stale sau epoch, drop/duplicate/reorder | Chưa chạy |
| Timing/reset | Lệch request/ack một cạnh, xung REL bị mất, pulse sticky | Chưa chạy |
| Peer comparator | Chèn một sai lệch data/flag ở nhánh macro trong fixture qualification | Chưa chạy |
| Runner/coverage | Thiếu receipt, artifact cũ hoặc sửa hash, mất hit | Chưa chạy |

### 8.3 Quy tắc allowance

Overflow/underflow chỉ được credit như ca âm khi xung được kiểm đúng cạnh. Mọi lệch checker gây fail, ngoại lệ cần phạm vi và phê duyệt có tên. Mutant và trace qualification giữ verdict trong run riêng.

### 8.4 Điều kiện PASS

Runner dự kiến kiểm exit code, terminal self-check verdict, zero checker errors, đủ checkpoint của testcase, không có expected sample hoặc word tồn khi drain hoàn tất. Nguồn triển khai dự kiến là `scripts/run_verilator.py` và `env/sfifo_scoreboard.sv`; số dòng và bằng chứng của điều kiện máy kiểm sẽ cập nhật sau triển khai.

### 8.5 Bằng chứng và tái lập

Giữ build inputs và tool options, seed, vector và expected sidecar, DUT tuple, tool coverage thô, bảng assertion, `resource_usage.json`, waveform ưu tiên và hash. Dùng workspace helper để chạy gốc và replay ở thư mục mới sau khi seal snapshot. Với macro lưu danh sách module elaborate của wrapper/cell và scope point. Nguồn danh mục waveform ưu tiên là `sim/docs/00_plan/verification_plan.md:177-192`.

### 8.6 Fail-before / pass-after

Khi sửa lỗi, giữ testcase tái lập, first failure, log và waveform. Chạy lại cùng tuple và seed trên RTL cũ và RTL mới, ghi khác biệt trong `bug_report.md` khi có bug.

### 8.7 Rủi ro dư

Tập tham số và tỷ số lấy mẫu hữu hạn. Việc mô phỏng hai trạng thái và sampling cạnh không chứng minh timing hay X. Coverage full vẫn cần STA và đối chiếu rủi ro khi duyệt G5.

### 8.8 Assertion và checker

| Assertion/Checker | Bind target | Requirement | Hit count |
|---|---|---|---|
| SVA-001/003/005/006 | Write-side control hoặc top ports | REQ-FUNC-001/004/008/010 | attempt, completion, reject/overflow antecedent, disabled/failure |
| SVA-002/003/004/007 | Read-side control hoặc top ports | REQ-FUNC-002/005/009/010 | attempt, completion, reject/underflow antecedent, disabled/failure |
| SVA-008/011 | Top sample stream, parameterized checker adapter | REQ-FUNC-003/004/006 | matched samples, occupancy checks and failures |
| SVA-009/010, `o_rd_blk` | Write/read controller và top, probe read-only | REQ-SRST-002/003/006/008, REQ-IF-001 | attempts, phase antecedents, reset cancellations, completed and fail |
| COV-006 state probe | Write/read reset FSM, read-only bind | REQ-SRST-001–008 | state entered, async reset observed from pre-reset state, return to RUN |

SVA theo `spec/SyncFIFO_Design_Specification.md:735-757`. Disable dưới hardware reset theo đặc tả, dùng probe riêng để giữ trạng thái trước reset và theo dõi kết quả reset. Unexercised checker là gap, không được cấp PASS.

### 8.9 Scoreboard và reference model

| Oracle | Sampling | Matching | End-of-test |
|---|---|---|---|
| `sfifo_vectors.py` → `sfifo_scoreboard` | Data trước cạnh; cờ, xung, block sau settle | instance + epoch + miền + ordinal cạnh, dữ liệu theo thứ tự FIFO | Drain và xác nhận không còn word/expected sample, so số lượng giao dịch và flush, bộ đếm sai lệch bằng 0 |
| Peer compare | Hai DUT cùng edge bucket với cùng stimulus | So theo ordinal và miền, kiểm validity trước data | Cả hai đầy đủ cùng tập mẫu, không pending hoặc mismatch |

## 9. Danh mục testcase

Danh mục authoritative ở `sim/docs/00_plan/regression_testlist.csv:1`, 53 biến thể. Bảng pilot sau đây lấy từng biến thể từ manifest; 46 biến thể phần còn lại chưa có kết quả mô phỏng. Giữ các lần chạy chẩn đoán trong báo cáo pilot.

| Test | Cấu hình | Bằng chứng pilot gần nhất | Kết quả |
|---|---|---|---|
| TEST-002 | CFG-BASE | `sim/runs/g1_base_data_001/simulation.txt:1` | PASS |
| TEST-010 | CFG-BASE | `sim/runs/g1_base_reset_001/simulation.txt:1` | FAIL |
| TEST-012 | CFG-MACRO | `sim/runs/g1_macro_parity_001/simulation.txt:1` | FAIL |
| TEST-002 | CFG-MACRO | `sim/runs/g1_macro_data_instance_001/simulation.txt:1` | PASS |
| TEST-002 | CFG-MIN | `sim/runs/g1_min_data_instance_001/simulation.txt:1` | PASS |
| TEST-008 | CFG-ODD | `sim/runs/g1_odd_wrap_instance_001/simulation.txt:1` | PASS |
| TEST-002 | CFG-RETIME | `sim/runs/g1_retime_data_instance_001/simulation.txt:1` | PASS |

## 10. Kết quả

### 10.1 Tổng quan

| Campaign | PASS | FAIL | Not evidenced |
|---|---:|---:|---:|
| Pilot, đếm lượt chạy chính và chẩn đoán | 6 | 4 | 46 biến thể G0 chưa chạy |

Các số PASS/FAIL đếm run nên có thể có nhiều dòng cho cùng test/config. `sim/runs/g1_macro_data_instance_001/simulation.txt:29-32` giữ kết quả CFG-MACRO và bind activity. Qualification sidecar mutant lưu riêng và bị phát hiện như mong đợi, xem `sim/runs/g1_macro_mutant_001/simulation.txt:1`.

### 10.2 Test lỗi

| Test | Cấu hình | First failure | Bug | Review |
|---|---|---|---|---|
| TEST-010 | CFG-BASE | `sim/runs/g1_base_rel_diagnostic_001/simulation.txt:1` | BUG-001, BUG-002 | Chờ kỹ sư |
| TEST-010 | CFG-BASE | `sim/runs/g1_base_reset_001/simulation.txt:1` | BUG-001, BUG-002 | Chờ kỹ sư |
| TEST-012 | CFG-MACRO | `sim/runs/g1_macro_busy_diagnostic_001/simulation.txt:1` | BUG-001 | Chờ kỹ sư |
| TEST-012 | CFG-MACRO | `sim/runs/g1_macro_parity_001/simulation.txt:1` | BUG-001 | Chờ kỹ sư |

## 11. Coverage và assertion

| Metric | Kết quả pilot | Trạng thái |
|---|---|---|
| Line | 156/216, 72.22% | Merged per-tuple qua 5 run đạt |
| Branch | 199/290, 68.62% | Merged per-tuple qua 5 run đạt |
| Expression | 263/420, 62.62% | Merged per-tuple qua 5 run đạt |
| Toggle | 7944/12678, 62.66% | Merged per-tuple qua 5 run đạt |
| FSM native | Chưa đo | Không có point native trong database pilot dù đã thử bật |
| COV-001–COV-006 | 67/183 | COV-001, COV-002, COV-005 đủ hit trong danh mục; COV-006 đạt 20/85 |
| SVA và checker | SVA-001/002/009 có bind/check activity; mẫu scoreboard được so tức thời | Chưa đủ accounting của toàn bộ assertion G0 |

Nguồn `sim/coverage/pilot_coverage.md:7-33` và bảng hit chức năng ở cuối báo cáo. Điểm chưa hit chưa qua phê duyệt loại trừ.

## 12. Gaps và bất nhất

### 12.1 Đối chiếu thực thi

1. BUG-001: oracle dùng timing một cạnh sau của SVA-010 tại `spec/SyncFIFO_Design_Specification.md:750`; run `sim/runs/g1_macro_busy_diagnostic_001/simulation.txt:1` cho thấy busy đổi cùng cạnh. Xem [bug report](../bug_report.md).
2. BUG-002: pulse REL theo REQ-SRST-008 ở `spec/SyncFIFO_Design_Specification.md:171` không tạo REQ tiếp theo tại `sim/runs/g1_base_rel_diagnostic_001/simulation.txt:40`.
3. Pilot dùng VCD theo phương án dự phòng của kế hoạch §6.3 vì toolchain không có header lz4 để build FST. `sim/runs/g1_macro_build_002/compile.txt:21` lưu lỗi gốc.
4. File map §4.3 là thiết kế mục tiêu; phần pilot dùng top tích hợp nhỏ hơn như ghi ở §4. Không số nào được coi là regression đầy đủ chỉ vì pilot build được cả 5 họ.

### 12.2 Giới hạn phương pháp

| Khoảng trống | Ảnh hưởng |
|---|---|
| Các tỷ số 3:2 đến 9:2, retime + macro ở depth lẻ và tập seed full chưa chạy | Chưa đóng COV-003, COV-004 hoặc điều kiện regression |
| Reset/flush TEST-010 và TEST-012 không đạt | COV-006 không lấy hit từ run fail |
| Thiếu STA, oracle qualification đầy đủ và cold replay schema 2 | Chưa đóng nghĩa vụ riêng và chưa thể sign-off |

## 13. Rủi ro, xử lý và chủ thể

| Mức | Hành động | Chủ thể |
|---|---|---|
| 1 | Chốt hai bug reset, bổ sung bằng chứng fail-before/pass-after | Chủ thiết kế và Nguyễn Quân |
| 2 | Duyệt G3 và resource full, hoàn thiện test dispatch/checkpoint rồi chạy các tuple còn lại | DV lead |
| 3 | Phân loại uncovered point, hoàn thiện native FSM traceability, seal và cold replay | DV |
| 4 | Thực hiện STA và review waveform, duyệt coverage ở G5 | Tích hợp và DV lead |

## 14. Phê duyệt

| Issue | Version | Reviewer (name, role) | Date | Disposition | Comments |
|---|---|---|---|---|---|
| design G1 | 0.1-review | Nguyễn Quân | 2026-12-16 | Đã duyệt | Phương án A, không kèm điều kiện |
| as-built pilot | 0.2-pilot | Chờ | Chờ | Open | G3 và bug review đang chờ |

Kiểm khi duyệt G1: biên DUT và scope macro, race-free clock/reset, independent oracle và qualification, build sạch theo tuple, cách thu per-instance coverage, hai sơ đồ editable, checkpoint, non-vacuity và replay.

## Appendix A - Reproduction

Chạy kiểm cấu trúc hồ sơ từ thư mục IP. Lệnh mô phỏng dự kiến ở §4.7; chạy khi có runner, tool lock và pilot đã duyệt.

```text
python SKILL_DIR/scripts/vlsit_dv_spec_check.py sim/docs/00_plan/dv_spec.md --issue as-built
python SKILL_DIR/scripts/vlsit_verify_plan.py check sim/docs/00_plan/vplan.csv --spec-index sim/docs/00_plan/requirements.txt
```
