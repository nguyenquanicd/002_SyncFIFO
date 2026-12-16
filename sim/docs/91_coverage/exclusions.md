# Loại trừ coverage theo điều kiện fixed-port · 002_SyncFIFO

| ID | Metric | Tín hiệu và điều kiện áp dụng | Điểm loại | Bằng chứng | Kiểm chứng chức năng thay thế |
|---|---|---|---:|---|---|
| EX-FP-01 | Toggle, cả hai hướng | CFG-MACRO, MEM_USE_MACRO=1. w_rd_en_n, cổng wrapper i_rd_en_n, cổng cell REB cùng nối 0. | 24 | rtl/m_vlsit_sfifo_mem.sv:72,84 · 000_Common/rtl_lib/m_vlsit_sfifo_ram_macro.sv:53 · đặc tả §14.2, REQ-RTL-002 | TEST-012 đối chiếu dữ liệu đọc và cờ giữa macro và mảng ở retime 0/1. |
| EX-FP-02 | Toggle, cả hai hướng | CFG-MACRO, MEM_USE_MACRO=1. Từng bit BWEB[31:0] nối 0 để ghi toàn word. | 256 | 000_Common/rtl_lib/m_vlsit_sfifo_ram_macro.sv:51 · REQ-RTL-002 | TEST-012 đối chiếu dữ liệu ghi/đọc toàn word giữa macro và mảng. |

Áp dụng cho bốn bộ tham số đã đo với depth 5/8, width 32 và retime 0/1. Mỗi điểm được xác định theo cấu hình, tuple tham số, instance, hash nguồn, vị trí và hướng toggle. [Danh sách 280 điểm loại](excluded_points.csv).

Người phê duyệt phạm vi fixed-port theo chỉ dẫn hiện tại: Nguyễn Quân, 2026-12-16. Chủ sở hữu: nhóm DV SyncFIFO. Điều kiện có hiệu lực trên baseline RTL và bốn tuple đã lưu. Hiệu lực kết thúc khi hash RTL, kết nối hằng hoặc tuple thay đổi. Trạng thái chấp nhận coverage tại G5 vẫn chờ quyết định riêng.
