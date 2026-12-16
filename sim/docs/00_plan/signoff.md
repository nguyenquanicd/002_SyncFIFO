# Hồ sơ phê duyệt SyncFIFO

Ngày lập 2026-12-16. Người yêu cầu xác nhận “Chốt 1A, 2B, 3A. Lập kế hoạch G0 cho 002_SyncFIFO với mục tiêu coverage 100% trên Verilator, gồm cả CFG-MACRO và các bin chức năng.”

| Mã | Quyết định đầu vào cho G0 |
|---|---|
| 1A | Dùng VLSIT-SFIFO-SPEC v0.1 tại `d1d8cec18437b8a5d7da89283bb91a6c8179126b`, §6.2 gồm `o_rd_blk`, DEC-014–024 theo lựa chọn đã chốt |
| 2B | Với PTR_RETIME=1, request/acknowledge qua tầng nhận và flush check theo §10.7, DEC-017. Khi PTR_RETIME=0 dùng đường trực tiếp. Quyết định này giải quyết mô tả “direct” chung ở DEC-007 |
| 3A | Mục tiêu 100% từng metric code Verilator hỗ trợ và mọi bin chức năng áp dụng, đủ 5 họ cấu hình gồm CFG-MACRO |

| Gate | Trạng thái | Người duyệt | Ngày quyết định | Bằng chứng |
|---|---|---|---|---|
| G0 | Đã duyệt, không kèm điều kiện | Nguyễn Quân | 2026-12-16 | verification_plan.md, vplan.csv, functional_bins.csv, plan_check.txt |
| G1 | Đã duyệt phương án A, không kèm điều kiện | Nguyễn Quân | 2026-12-16 | dv_spec_design_0.1.md, g1_design_check.txt |
| G2 | Xác lập áp dụng tại G1 | | | Qualification Oracle hoặc gói tái sử dụng nếu áp dụng |
| G3 | Đã duyệt, không kèm điều kiện | Nguyễn Quân | 2026-12-16 | oracle_qualification.txt, ../verification_report.md, ../bug_report.md |
| G4 | Không áp dụng | | | Cấp khối |
| G5 | Baseline trước f131fba đã đo và đạt COV-001–COV-006 theo danh mục của baseline đó. Đã áp dụng loại trừ fixed-port. Chưa có full coverage cho f131fba. | | | ../full_regression_final_confirmation.md |
| G6 | Chưa đến bước | | | Regression và bằng chứng đã được duyệt |

Xác nhận G0 của người dùng ngày 2026-12-16: “Duyệt G0 cho 002_SyncFIFO, ghi người duyệt là Nguyễn Quân, không kèm điều kiện.”

Xác nhận G1 của người dùng ngày 2026-12-16: “Chọn A vì dễ tái lập và đối chiếu SRAM với mảng bằng cùng bộ vector. Duyệt G1, người duyệt Nguyễn Quân, không kèm điều kiện.”

Ngân sách pilot ngày 2026-12-16: 1 job, tối đa 60 giây mô phỏng/ca, dự trù 256 MiB đầu ra/job, giữ trống ít nhất 2 GiB. Xác nhận: “Duyệt pilot 1 job theo giới hạn trên và ghi peak RAM chưa đo nếu công cụ không lấy được”.

Xác nhận G3 và hai quyết định lỗi ngày 2026-12-16: “Duyệt G3, người duyệt Nguyễn Quân, không kèm điều kiện. BUG-001 chốt busy trễ một cạnh theo SVA-010. BUG-002 chọn Fix RTL.”

Sau G3, báo cáo bug do người dùng cập nhật ghi Nguyễn Quân đổi BUG-001 sang **Update document** và SVA-010 bản làm việc quy định busy cùng cạnh FSM. [Xác nhận chạy lại](../recheck_confirmation.md) ghi các ca PASS theo yêu cầu cập nhật và kết quả đối chứng theo timing cũ. BUG-002 đã pass-after ở phạm vi xung trong REL.

Lệnh chạy full regression của người dùng được áp dụng với giới hạn tài nguyên đã trình bày: một job, 60 giây mỗi mô phỏng, 600 giây mỗi build, dự trù tối đa 256 MiB mỗi job và giữ trống ít nhất 2 GiB. Người dùng yêu cầu giữ testcase và báo cáo sau khi dọn build, log.

Phạm vi loại trừ ngày 2026-12-16 theo chỉ dẫn của Nguyễn Quân áp dụng cho 280 điểm toggle tại CFG-MACRO có bằng chứng nối hằng. [Sổ loại trừ](../91_coverage/exclusions.md) ghi điều kiện và danh tính từng điểm.

Ngày 2026-12-17, đối chiếu [báo cáo bug](../bug_report.md): BUG-002 đã đóng với commit `f131fba`. Báo cáo bug ghi 16 lượt pass-after trên bản sửa. File RTL phía ghi ở commit này có SHA-256 khác baseline của full regression 607 lượt, nên kết quả coverage trước đây vẫn gắn với baseline cũ.
