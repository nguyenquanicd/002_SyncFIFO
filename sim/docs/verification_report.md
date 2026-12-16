# Báo cáo kiểm chứng pilot · 002_SyncFIFO

[Xác nhận full regression mới nhất](full_regression_final_confirmation.md) thay thế các số đo pilot ở tài liệu này. Các giá trị bên dưới được giữ để đối chiếu lịch sử.

Đây là báo cáo pilot lịch sử. [Xác nhận lần kiểm tra mới nhất](recheck_confirmation.md) ghi kết quả trên RTL do người dùng sửa. Đường dẫn đến build, raw coverage, waveform và log của pilot bên dưới dùng để tra mã định danh lịch sử; các hiện vật thô đã được dọn theo yêu cầu.

| Hạng mục | Kết quả |
|---|---|
| Người duyệt G0 và G1 | Nguyễn Quân, 2026-12-16, không kèm điều kiện |
| Phạm vi | Pilot phương án A, Verilator 5.053 devel, 5 họ cấu hình |
| Kết quả run thông thường | 6 PASS, 4 FAIL, gồm các lần chạy lại chẩn đoán. 7/53 biến thể có kết quả pilot. |
| Oracle | 5 self-tests đạt, 1 phép tiêm sai khác sidecar được phát hiện. |
| Coverage | 67/183 cặp chức năng, line 156/216, branch 199/290, expression 263/420, toggle 7944/12678. |
| G3 / G5 / G6 | G3 chờ duyệt mô hình và kết quả pilot. G5 và G6 chưa đến bước. |
| Vấn đề | BUG-001 và BUG-002 đang chờ quyết định kỹ sư. |

## Kết quả testcase và trạng thái review

Dòng PASS chỉ nói về vector đã chạy, chưa credit toàn bộ các checkpoint hay các tuple còn lại của testcase G0. CA kiểm đủ non-vacuity và mười waveform ưu tiên chưa hoàn thành. Bằng chứng chức năng có scoreboard hàng/cạnh và hit counters; ledger kỹ sư hiện chờ.

| Cấu hình | Test | Run receipt | Hàng vector | Verdict | Bằng chứng | Review |
|---|---|---|---:|---|---|---|
| CFG-BASE | TEST-002 | [g1_base_data_001](../runs/g1_base_data_001/run_manifest.json) | 914 | PASS | Scoreboard | Chờ kỹ sư |
| CFG-BASE | TEST-010 | [g1_base_rel_diagnostic_001](../runs/g1_base_rel_diagnostic_001/run_manifest.json) | 1176 | FAIL | [log:1](../runs/g1_base_rel_diagnostic_001/simulation.txt#L1) | Chờ kỹ sư |
| CFG-BASE | TEST-010 | [g1_base_reset_001](../runs/g1_base_reset_001/run_manifest.json) | 1176 | FAIL | [log:1](../runs/g1_base_reset_001/simulation.txt#L1) | Chờ kỹ sư |
| CFG-MACRO | TEST-012 | [g1_macro_busy_diagnostic_001](../runs/g1_macro_busy_diagnostic_001/run_manifest.json) | 2120 | FAIL | [log:1](../runs/g1_macro_busy_diagnostic_001/simulation.txt#L1) | Chờ kỹ sư |
| CFG-MACRO | TEST-002 | [g1_macro_data_001](../runs/g1_macro_data_001/run_manifest.json) | 914 | PASS | Scoreboard | Chờ kỹ sư |
| CFG-MACRO | TEST-002 | [g1_macro_data_instance_001](../runs/g1_macro_data_instance_001/run_manifest.json) | 914 | PASS | Scoreboard | Chờ kỹ sư |
| CFG-MACRO | TEST-012 | [g1_macro_parity_001](../runs/g1_macro_parity_001/run_manifest.json) | 2120 | FAIL | [log:1](../runs/g1_macro_parity_001/simulation.txt#L1) | Chờ kỹ sư |
| CFG-MIN | TEST-002 | [g1_min_data_instance_001](../runs/g1_min_data_instance_001/run_manifest.json) | 677 | PASS | Scoreboard | Chờ kỹ sư |
| CFG-ODD | TEST-008 | [g1_odd_wrap_instance_001](../runs/g1_odd_wrap_instance_001/run_manifest.json) | 330 | PASS | Scoreboard | Chờ kỹ sư |
| CFG-RETIME | TEST-002 | [g1_retime_data_instance_001](../runs/g1_retime_data_instance_001/run_manifest.json) | 914 | PASS | Scoreboard | Chờ kỹ sư |

- Mô hình Python độc lập kiểm tra các cạnh đồng thời, thứ tự, overflow, reset không xóa storage và reproducibility. [Log qualification](00_plan/oracle_qualification.txt)
- Phép thử chất lượng checker `g1_macro_mutant_001` cố ý đổi một bit expected ở hàng 2. Checker báo mismatch và launcher ghi `rejected_as_expected`. [Manifest](../runs/g1_macro_mutant_001/run_manifest.json)
- Log build thử ban đầu được giữ tại `g1_macro_build_001`, `g1_macro_build_002`, `g1_macro_pilot_001` và `g1_macro_pilot_002`. Xử lý lỗi lint của harness, đổi sang VCD vì thiếu `lz4.h`, bật context time và ép xuất point theo instance. Các build lỗi không được credit.

## Waveform giữ lại

| Rủi ro | Run | Cửa sổ | Review |
|---|---|---|---|
| Cạnh busy | [VCD](../runs/g1_macro_busy_diagnostic_001/signals.vcd) | 33,629–33,855 ns trong đoạn chẩn đoán | Chờ |
| Xung bị mất trong REL | [VCD](../runs/g1_base_rel_diagnostic_001/signals.vcd) | 33,117–33,410 ns trong đoạn chẩn đoán | Chờ |

Xem [danh mục 10 waveform G0](00_plan/verification_plan.md#63-mười-capture-ưu-tiên-theo-rủi-ro) cho phần chưa capture. Run manifest lưu hash các waveform đang có.

## Coverage và tiêu chí đóng

[Báo cáo per-instance](../coverage/pilot_coverage.md) đếm riêng từng metric dựa trên 5 run đạt, một run tham chiếu trên mỗi họ cấu hình. File point catalog kèm theo liệt kê từng điểm chưa hit với trạng thái chờ phân loại. `--coverage-fsm` đã bật ở các build sau cùng, raw database pilot chưa có điểm FSM native. COV-006 lấy số liệu động từ probe thụ động và 20/85 là các cặp được credit.

| Nhóm | Hit / kế hoạch | Đánh giá |
|---|---:|---|
| COV-001 | 15/15 | Có hit ở cả 5 họ |
| COV-002 | 15/15 | Có hit ở cả 5 họ |
| COV-003 | 10/55 | Tỷ số và pha ngoài 1:1 chờ regression |
| COV-004 | 2/8 | Pilot depth lẻ mới credit CFG-ODD |
| COV-005 | 5/5 | Có coincident acceptance ở cả 5 họ |
| COV-006 | 20/85 | Run reset có lỗi không được credit; xung REL chưa phục vụ đúng |
| Mutation | 1 phản ví dụ harness đã bị bắt, danh mục G0 chưa chạy đầy đủ | Chưa chốt mutation score |
| Assertion | Bind có số lần kiểm theo từng instance. Bản pilot mới hiện thực nhóm kiểm trực tiếp SVA-001/002/009 và scoreboard pre/post | Chưa có accounting hoàn chỉnh SVA-001–011 |

Chưa có exclusion hoặc waiver được duyệt; không áp dụng force và không sửa RTL, giao thức hay thư viện mô phỏng VIP. Các run thất bại được lưu riêng.

## Bug index và quyết định

| Bug | Quyết định kỹ sư | Trạng thái |
|---|---|---|
| BUG-001 | Pending | Open |
| BUG-002 | Pending | Open |

Phân tích, waveform, lệnh tái lập và đề xuất xử lý chi tiết ở [bug_report.md](bug_report.md).

## Retention và rủi ro còn lại

| Hạng mục | Trạng thái |
|---|---|
| Baseline | Hash RTL, wrapper/cell, khai báo command/tool và bản sao inputs từng run mới. Seal toàn gói schema 2 chưa làm |
| Replay | Có rerun chẩn đoán trong thư mục mới với binary đã khóa hash. Chưa có cold replay build sạch hoặc closure receipt được script closure chấp nhận |
| Tài nguyên | Một job theo ngân sách pilot. Peak RAM chưa đo như quyết định resource review. Dung lượng trước/sau và kích thước artifact lưu trong `resource_usage.json` |
| Tính đủ môi trường | Runner pilot hỗ trợ các kịch bản đã liệt kê trong code. Còn thiếu dispatch các kịch bản riêng G0, scheduler full-tier, qualification đầy đủ, ma trận reset release theo từng miền và bộ phân loại reachability |
| Phân tích ngoài Verilator | TEST-014–016 và STA chưa chạy. Chưa có sign-off kỹ sư cho từng nguồn test, waveform hoặc report |

## Kiểm tra quy tắc

| Rule ID | Trạng thái pilot | Bằng chứng |
|---|---|---|
| R-100, R-106, R-113, R-248, R-249 | Đã kiểm G0/G1, G3 và các gate tiếp theo chờ duyệt | [Hồ sơ](00_plan/signoff.md) |
| R-103, R-125, R-241 | Oracle từ đặc tả, qualification có giới hạn | Mô hình Python và log known-answer |
| R-200–R-208, R-266–R-270 | Đo pilot, closure chưa đạt/chưa duyệt | Báo cáo coverage và hai bug pending |
| R-272–R-280 | Giữ run và hash; seal, replay lạnh và resource campaign chưa đủ | run manifests và budget pilot |
| R-281–R-287 | Metadata truy vết kế hoạch, review kỹ sư và waveform campaign chưa đủ | Testlist, run ledger và danh mục G0 |
| R-290–R-305 | Design issue lưu và as-built cập nhật theo run | dv_spec.md |
| R-310–R-312 | Hai bug có tái lập, quyết định chờ kỹ sư | bug_report.md |
| Các mục khác trong [rule slice](00_plan/rules_block.txt) | Chưa đánh giá toàn bộ ở pilot | Chờ regression và hồ sơ closure |

## Nguồn gốc AI

Codex soạn testbench, oracle, runner và tài liệu. Log, VCD, raw coverage, kiểm tra Python và runner manifest là đầu ra công cụ. Kỹ sư có thể đối chiếu hash và tái lập mỗi run có thẩm quyền từ artifact lưu. Chưa có xác nhận kỹ sư cho verdict toàn chiến dịch.
