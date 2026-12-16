# Xác nhận full regression Verilator · 002_SyncFIFO

**Phạm vi số liệu:** Báo cáo này giữ kết quả của baseline trước commit `f131fba`. Commit đó bổ sung xử lý xung reset thứ hai trong REQ/PTR và thay đổi RTL phía ghi. [Báo cáo bug](bug_report.md#bug-002-xung-software-reset-trong-rel-không-khởi-động-flush-lần-hai) ghi BUG-002 đã đóng và 16 lượt pass-after trên bản sửa. Số liệu 607 lượt và coverage dưới đây thuộc baseline đã lưu.

Ma trận mô phỏng: **564/564 PASS** trong full regression, **43/43 PASS** trong lượt bổ sung quét threshold và reset, tổng cộng **607 PASS, 0 FAIL**. Chạy Verilator 5.053 devel trên RTL làm việc, không sửa RTL trong lượt này. Chỉ cộng hit từ run PASS có hash khớp. Mẫu số gồm các điểm DUT do Verilator ghi nhận theo cấu hình, bộ tham số và instance.

**Functional coverage: 183/183.**

| Nhóm | Hit / phạm vi |
|---|---:|
| COV-001 | 15/15 |
| COV-002 | 15/15 |
| COV-003 | 55/55 |
| COV-004 | 8/8 |
| COV-005 | 5/5 |
| COV-006 | 85/85 |

| Cấu hình | Metric | Raw hit / instrumented | Raw coverage | Excluded points | Coverage with condition | Note – điều kiện tính |
|---|---|---:|---:|---:|---:|---|
| CFG-BASE | branch | 368/400 | 92.00% | 0 | 368/400 (92.00%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-BASE | expr | 559/600 | 93.17% | 0 | 559/600 (93.17%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-BASE | line | 296/312 | 94.87% | 0 | 296/312 (94.87%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-BASE | toggle | 10564/16048 | 65.83% | 0 | 10564/16048 (65.83%) | Mẫu số đo gốc cho cấu hình hoặc instance ngoài phạm vi fixed-port. |
| CFG-MACRO | branch | 372/408 | 91.18% | 0 | 372/408 (91.18%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-MACRO | expr | 580/624 | 92.95% | 0 | 580/624 (92.95%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-MACRO | line | 296/312 | 94.87% | 0 | 296/312 (94.87%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-MACRO | toggle | 13352/19456 | 68.63% | 280 | 13352/19176 (69.63%) | MEM_USE_MACRO=1, trừ 280 điểm toggle của tín hiệu nối cố định 0 (EX-FP-01/02). |
| CFG-MIN | branch | 46/50 | 92.00% | 0 | 46/50 (92.00%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-MIN | expr | 69/75 | 92.00% | 0 | 69/75 (92.00%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-MIN | line | 37/39 | 94.87% | 0 | 37/39 (94.87%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-MIN | toggle | 292/1016 | 28.74% | 0 | 292/1016 (28.74%) | Mẫu số đo gốc cho cấu hình hoặc instance ngoài phạm vi fixed-port. |
| CFG-ODD | branch | 230/250 | 92.00% | 0 | 230/250 (92.00%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-ODD | expr | 349/375 | 93.07% | 0 | 349/375 (93.07%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-ODD | line | 185/195 | 94.87% | 0 | 185/195 (94.87%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-ODD | toggle | 7246/10630 | 68.17% | 0 | 7246/10630 (68.17%) | Mẫu số đo gốc cho cấu hình hoặc instance ngoài phạm vi fixed-port. |
| CFG-RETIME | branch | 322/350 | 92.00% | 0 | 322/350 (92.00%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-RETIME | expr | 489/525 | 93.14% | 0 | 489/525 (93.14%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-RETIME | line | 259/273 | 94.87% | 0 | 259/273 (94.87%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| CFG-RETIME | toggle | 9562/14378 | 66.50% | 0 | 9562/14378 (66.50%) | Mẫu số đo gốc cho cấu hình hoặc instance ngoài phạm vi fixed-port. |
| Merged | branch | 1338/1458 | 91.77% | 0 | 1338/1458 (91.77%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| Merged | expr | 2046/2199 | 93.04% | 0 | 2046/2199 (93.04%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| Merged | line | 1073/1131 | 94.87% | 0 | 1073/1131 (94.87%) | Mẫu số đo gốc của metric. Điều kiện fixed-port áp dụng cho toggle. |
| Merged | toggle | 41016/61528 | 66.66% | 280 | 41016/61248 (66.97%) | CFG-MACRO, trừ 280 điểm toggle của tín hiệu nối cố định 0 (EX-FP-01/02). |

**Điều kiện:** lấy hit chia cho tổng điểm đo trừ số điểm loại, dùng kết quả full regression đã lưu. Loại trừ **280 điểm toggle** trên CFG-MACRO với depth 5/8, width 32 và retime 0/1. Có 272 điểm đã được nhận diện trước đó. Rà lại đường nối xác nhận thêm 8 điểm ở cổng wrapper i_rd_en_n, cũng nhận hằng 0.

EX-FP-01 áp dụng cho read-enable active-low và tín hiệu nối cùng mức cố định. EX-FP-02 áp dụng cho mask BWEB[31:0]. Các điểm expression theo tham số cố định và các điểm chưa phân loại vẫn ở trong mẫu số. Verilator không xuất điểm FSM native trong database đã đo.

[Xác nhận điều kiện và bằng chứng loại trừ](91_coverage/exclusions.md) · [280 excluded points](91_coverage/excluded_points.csv).

Đã thu 10 waveform ưu tiên và ghi hash trước khi dọn. Lint Verilator hoàn tất trên 5/5 cấu hình, còn cảnh báo `UNUSEDSIGNAL` ở các bit cao của `w_addr_ext`. TEST-014 chưa có structural signoff. TEST-015 chưa chạy vì thiếu constraints và thư viện timing cho SyncFIFO. TEST-016 xác nhận 15/15 cặp waveform và WaveJSON, phần tái sinh chưa chạy vì thiếu script prototype.

Oracle đạt 6/6 self-test. Checker phát hiện 3/3 lỗi chủ động đưa vào sidecar kỳ vọng, gồm overflow, underflow và dữ liệu đọc. Đây là định chuẩn checker, tách khỏi 607 verdict của DUT.

Mỗi thời điểm chạy một job. Lượt có đầu ra lớn nhất là 5.858.028 byte và dung lượng trống thấp nhất được ghi là 7.371.309.056 byte. Peak RAM chưa đo.

## Hồ sơ giữ lại

Giữ archive 607 vector testcase, metadata từng run, bin coverage, danh sách điểm code chưa phủ và hash waveform. Build, log, waveform và database thô được dọn theo yêu cầu sau khi lập báo cáo. Archive testcase có thể dùng để tái lập bằng runner Verilator với bản RTL có hash trong JSON.

[Kết quả theo instance và từng run](full_regression_final_confirmation.json) · [Điểm code chưa phủ](full_regression_final_confirmation.uncovered.csv) · [Archive testcase](../tests/full_regression_final_vectors.zip) · [Báo cáo bug](bug_report.md).
