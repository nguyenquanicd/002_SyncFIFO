# SyncFIFO · Bug report

| Item | Value |
|---|---|
| Document | sim/docs/bug_report.md |
| IP | 002_SyncFIFO, m_vlsit_sfifo_top, RTL d1d8cec18437b8a5d7da89283bb91a6c8179126b |
| Version | 0.4 |
| Date | 2026-12-17 |
| Status | Full regression mô phỏng và các ca bổ sung đã chạy. Cả hai lỗi đã đóng. Còn phân tích coverage. |
| Author | Codex, AI-generated |
| Companion documents | [Xác nhận full regression](full_regression_final_confirmation.md) · [Xác nhận kiểm chứng lại](recheck_confirmation.md) |

**How to read this report.** Quyết định kỹ sư ở cuối từng bảng. Hồ sơ xác nhận ghi kết quả fail-before và pass-after, hash của log trước khi dọn và testcase vector được giữ lại. Build, log và tệp đo thô được dọn theo yêu cầu của người dùng.

## 1. Index

| Bug ID | Title | Severity | Classification | Proposed action | Engineer Confirmation | Status |
|---|---|---|---|---|---|---|
| BUG-001 | Cạnh thay đổi busy khi software reset | Medium | Specification defect | Update document | Update document | Closed |
| BUG-002 | Xung software reset trong REL không khởi động flush lần hai | High | RTL defect | Fix RTL | Fix RTL | Closed |

## 2. Summary

| Item | Count |
|---|---:|
| Bugs | 2 |
| Critical | 0 |
| High | 1 |
| Medium | 1 |
| Low | 0 |
| Pending confirmation | 0 |
| Engineer confirmed | 2 |
| Closed | 2 |

## 3. Bugs

### BUG-001 Cạnh thay đổi busy khi software reset

| Field | Value |
|---|---|
| ID | BUG-001 |
| Title | Cạnh thay đổi busy khi software reset |
| Level | block |
| Found by | So sánh pre/post-edge với Python oracle |
| Testcase | TEST-012, CFG-MACRO DEPTH=8 WIDTH=32 RETIME=0, array peer cùng cấu hình |
| Seed | 1 |
| Log | `sim/docs/recheck_confirmation.md:24` ghi sai lệch đầu tiên ở hàng vector 1051, cùng hash log trong JSON. |
| Reproduction | Dùng hai lệnh TEST-012 `same-edge` và `one-edge-late` ở [hồ sơ xác nhận](recheck_confirmation.md#tái-lập). |
| Symptom | Hàng 1051, flags sau cạnh b9 thay vì b1 trên cả SRAM và array. Đến cạnh trở về RUN, busy hạ cùng cạnh trong waveform. |
| Expected | Bản sửa SVA-010 tại `spec/SyncFIFO_Design_Specification.md:750` quy định busy lên cùng cạnh FSM vào REQ và xuống cùng cạnh trở lại RUN. |
| Root-cause analysis | Busy RTL lấy `w_fsm_srst_nxt_state` tại `rtl/m_vlsit_sfifo_wr.sv:218`. Cụm “one cycle behind the state” trong SVA-010 cũ làm oracle kỳ vọng thêm một cạnh. |
| Evidence | Pass-after TEST-009 ở cả ba cấu hình và TEST-012 macro retime=0/1. Ca đối chứng timing cũ báo 24 lệch. Xem [hồ sơ xác nhận](recheck_confirmation.md#bug-001--timing-của-busy). |
| Classification | Specification defect |
| Confidence | FACT về timing đo được, kết quả hai oracle và thay đổi SVA-010. |
| Severity | Medium, chỉ là mâu thuẫn trong tài liệu và oracle; RTL không đổi. |
| Proposed action | Update document: sửa SVA-010 và oracle cho busy đổi cùng cạnh với FSM. Không sửa RTL, vì busy trễ thêm một cạnh sẽ để lọt lệnh ghi trong chu kỳ REQ đầu tiên với xung một chu kỳ (vi phạm REQ-SRST-002). Chạy lại TEST-009/012 trên cả hai chế độ retime. |
| Conclusion | REQ-SRST-006, §10.7 và WF-013/WF-014 đều cho busy lên cùng cạnh RUN→REQ và xuống cùng cạnh REL→RUN, đúng như RTL. Chỉ phần trong ngoặc "one cycle behind the state" của SVA-010 mâu thuẫn, và oracle đã đọc theo phần này. Lệch ở cả hai nhánh bộ nhớ vì cả hai dùng chung m_vlsit_sfifo_wr. Nguyễn Quân đổi quyết định từ Fix RTL sang Update document. |
| Engineer Confirmation | Update document |
| Engineer | Nguyễn Quân |
| Date | 2026-12-16 |
| Resolution | `spec/SyncFIFO_Design_Specification.md:750` được sửa tại revision working tree SHA-256 `0e063a99f765103ed616a0b369c3664286bad542f6daa100af55bbe605975158c`. PASS TEST-009 trên CFG-BASE, CFG-RETIME, CFG-MACRO; PASS TEST-012 macro/mảng với hai chế độ retime; 6/6 self-test oracle. |
| Status | Closed |

### BUG-002 Xung software reset trong REL không khởi động flush lần hai

| Field | Value |
|---|---|
| ID | BUG-002 |
| Title | Xung software reset trong REL không khởi động flush lần hai |
| Level | block |
| Found by | TEST-010, quan sát waveform và bin cg_cov006_repeat_after_rel |
| Testcase | TEST-010 CFG-BASE DEPTH=8 WIDTH=32 RETIME=0 |
| Seed | 1 |
| Log | `sim/docs/recheck_confirmation.md:28` ghi baseline không hit và pass-after theo ba cấu hình. |
| Reproduction | Chạy TEST-010 từ sim bằng lệnh ở [hồ sơ xác nhận](recheck_confirmation.md#tái-lập). Chạy thêm CFG-RETIME và CFG-MACRO với seed 1 và run ID riêng. |
| Symptom | i_rst_n_sw xuống 0 lúc 33,149 ns trong REL và trở lại 1 lúc 33,181 ns. FSM về RUN lúc 33,182 ns mà không quay lại REQ trong cửa sổ theo dõi. Bin xung lặp bằng 0. |
| Expected | REQ-SRST-008 yêu cầu phục vụ xung đã đến khi còn ở REL bằng một trình tự mới khi về RUN. `spec/SyncFIFO_Design_Specification.md:171`, `spec/SyncFIFO_Design_Specification.md:581`. |
| Root-cause analysis | Nhánh REL chỉ đợi ack và pointer để về RUN, không giữ xung đã đến. Nhánh RUN chỉ kiểm mức reset hiện tại tại cạnh, lúc đó đã high. `rtl/m_vlsit_sfifo_wr.sv:178`, `rtl/m_vlsit_sfifo_wr.sv:191`. Bản sửa đầu chỉ giữ xung trong REL; xung thứ hai trong REQ hoặc PTR (i_rst_n_sw đã về 1 rồi xuống 0 lại trước HOLD) vẫn bị gộp vào trình tự đang chạy và mất. |
| Evidence | REQ/PTR (v0.3): fail-before `bug002_reqptr_before_BASE` (hàng 1149, flags 30 thay vì b9) và `bug002_reqptr_before_RETIME` (hàng 1165) trên RTL chỉ sửa REL. Pass-after TEST-010 có `repeat_after_req = 1`, `repeat_after_ptr = 1`, `repeat_after_rel = 1` trên BASE, RETIME, MACRO, ODD (`bug002_reqptr_after_BASE_010`, `bug002_reqptr_after_RETIME_010`, `bug002_reqptr_after_MACRO_010`, `bug002_reqptr_after_ODD_010`). MIN TEST-010 cũng PASS với req/ptr/rel = 1/1/1. Không hồi quy: TEST-009 và TEST-001 PASS trên BASE, RETIME, MACRO, ODD, MIN; TEST-012 PASS trên MACRO. Tổng 16 run pass-after, 0 FAIL. REL (v0.2): fail-before có bin repeat bằng 0. Trong full regression, TEST-010 có bin repeat bằng 1 tại mỗi cấu hình BASE, RETIME, MACRO, ODD và MIN. Run tương ứng là full1_0161 đến full1_0165 và đều PASS. Xem [xác nhận full regression](full_regression_final_confirmation.md). |
| Classification | RTL defect |
| Confidence | FACT về xung được phát, sự thiếu REQ lần hai và điều kiện RTL. |
| Severity | High, một yêu cầu flush hợp lệ bị mất. |
| Proposed action | Fix RTL: giữ yêu cầu thứ hai đến trong REQ, PTR, HOLD hoặc REL bằng flop release và flop pending, phục vụ khi FSM về RUN. Làm rõ REQ-SRST-008 và §10.7. Bổ sung stimulus TEST-010 và bin `cg_cov006_repeat_after_req/ptr`. |
| Conclusion | Nguyễn Quân chọn sửa cả xung thứ hai trong REQ/PTR. Yêu cầu thứ hai là i_rst_n_sw = 0 tại một cạnh ghi ngoài RUN, sau khi i_rst_n_sw đã bằng 1 tại một cạnh ghi trước đó của cùng trình tự. Mức thấp giữ liên tục từ yêu cầu đầu vẫn là một yêu cầu. Bản sửa được commit và đã chạy đủ năm cấu hình. |
| Engineer Confirmation | Fix RTL |
| Engineer | Nguyễn Quân |
| Date | 2026-12-16 |
| Resolution | RTL `rtl/m_vlsit_sfifo_wr.sv` (khối `p_ff_sw_rst_pend`): flop `reg_sw_rst_rlsd` set khi i_rst_n_sw = 1 ngoài RUN; `reg_sw_rst_pend` set khi `reg_sw_rst_rlsd && !i_rst_n_sw` ngoài RUN; cả hai xoá trong RUN; RUN vào REQ khi `i_rst_n_sw` bằng 0 hoặc `reg_sw_rst_pend` bằng 1. Spec: REQ-SRST-008, §10.7 và bảng hierarchy §14.2. Oracle `sim/models/sfifo_vectors.py` mô hình cùng quy tắc; TEST-010 thêm hai kịch bản REQ và PTR; `sim/env/sfifo_coverage.sv` và `functional_bins.csv` thêm bin REQ/PTR. Lint Verilator -Wall cả hai chế độ retime không có cảnh báo mới. Fail-before: `g1_base_rel_diagnostic_001` (REL), `bug002_reqptr_before_BASE/RETIME` (REQ/PTR). Pass-after: `bug002_reqptr_after_BASE_010`, `bug002_reqptr_after_RETIME_010`, `bug002_reqptr_after_MACRO_010`, `bug002_reqptr_after_ODD_010` và `bug002_reqptr_after_MIN_010`. Các lượt kiểm không hồi quy được liệt kê ở Evidence. Commit `f131fba` trên nhánh `fix/bug-002-sw-reset-pending` của submodule 002_SyncFIFO (RTL và spec). Oracle, testbench và bug report nằm trong `sim/`. [Retained evidence for REQ/PTR](bug002_reqptr_confirmation.json). |
| Status | Closed |

## 4. Tái xác nhận trên RTL ứng viên HDS 0.2

Nguyễn Quân phê duyệt giữ hành vi reset hiện tại ngày 2026-12-17. Với BUG-001, SVA-010 và WF-013/014 xác nhận busy đổi cùng cạnh với FSM. Với BUG-002, TEST-010 và WF-016 xác nhận yêu cầu thứ hai trong REQ, PTR, HOLD và REL đều được phục vụ. Bin HOLD hit ở cả năm cấu hình, gồm CFG-MACRO. Không thay đổi trạng thái Closed của hai lỗi.

[HDS hiện hành](../../spec/VLSIT_SYNC_FIFO_HDS/VLSIT_SYNC_FIFO_HDS.md) · [Regression và coverage](microspec_regression.md) · [Đối chiếu waveform](../../verification/waveforms_sim/waveform_compare.md).

## 5. Closing rules

- Fix RTL cần commit và cặp run fail-before/pass-after.
- Update document cần đường dẫn và revision thay đổi.
- Ignore (waive) cần ID waiver, lý do, rủi ro còn lại và điều kiện mở lại.
- Need more info giữ trạng thái Open tới khi nhận quyết định.
