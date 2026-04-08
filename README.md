# MTerminal Manager (Boss Python System) 🚀

Hệ thống **MTerminal Manager** (được định danh là quy trình *Boss Python*) khởi nguyên là một nền tảng chuyên dụng dùng để tiếp nhận, tự động gọt dũa (clean), phân loại và tổng hợp bảng định danh Tên Sản Phẩm (Symbol Mapping) từ hàng chục sàn MT4/MT5 khác nhau. Giúp cho hệ thống Server nhận diện chính xác luồng giá và tích hợp dễ dàng vào bảng báo giá tổng.

## 🌟 Điểm nổi bật
Hệ thống sử dụng **Quy trình Luồng Lõi 5 Bước (Mapping Pipeline Core)** siêu việt:
1. **Bước 1 - Clean & Translate:** Quét các chuỗi Raw Name, loại bỏ toàn bộ các đuôi đặc trưng của sàn (như `.ecn`, `.pro`, `m_`, `.r`...) và tra chéo qua một danh từ điển Khung Chuẩn (Alias Dict) bằng công nghệ tự động gọt thông minh.
2. **Bước 2 - History Match:** Khớp và chốt sổ giá cho các mã đã an toàn từ Thứ 6 tuần trước (History Storage) để chặn hiệu ứng *Lỗ đen trượt giá/Gap* vào sáng Thứ 2.
3. **Bước 3 - Price Match (Adaptive Mapping):** Với phần còn lại (Chưa thấy trong danh mục lịch sử), hệ thống dùng tỷ giá Bid/Ask làm mốc đối soát với *Tỷ giá Gốc Baseline*, khớp mã nếu mức chênh lệch nằm trong biên độ vi mô an toàn (Pip/Point Adaptive Thresholds).
4. **Bước 4 - Manual Review:** Chuyển hóa toàn bộ số lượng mã thất bại qua bảng *Review thủ công UI* bằng cơ chế trực quan (Báo đỏ MISMATCH nếu nhảy Gap, cho phép kéo/thả, hoặc gõ nhập tay các đuôi mới lạ dạng `.,_m,.f` để cắt cụt).
5. **Bước 5 - Deploy:** Đẩy cấu hình gộp khối lượng mã cuối cùng về file `mapping_config.xlsx` và tự động đẻ sheet lưu trữ từng cụm mã đồng chất (VD: XAUUSD sheet, EURUSD sheet).

---

## 📂 Tổ chức Project

* **`main.py`** — Lõi kích hoạt. Chỉ cần gõ lệnh chạy luồng này, cửa sổ ứng dụng sẽ xuất hiện.
* **`home_ui.py`** — Dashboard Launchpad hiện trạng. Tại đây có nút chèn file Excel khổng lồ (VD: 70 Broker) để Test full luồng "5 Bước Boss Python" và kiểm nghiệm Auto-Log.
* **`manual_mapping_ui.py`** — Hệ thống lưới Review & Test. Chứa các thao tác nâng cao như: Click nhãn cảnh báo GAP Mismatch, Bảng Drag&Drop thủ công, và **Nút Chém Rác Động** `(Trim Affixes Multiple)`.
* **`mapping_core.py`** — Cỗ máy tính toán và luồng I/O độc lập lưu trữ nghiệp vụ Boss. Tích hợp khả năng ghi biên bản log chi tiết từng li (`mapping_debug_log.txt`) sau nháy mắt chạy hàng ngàn Rows.
* **`test_excel_mapping.py`** — Test CLI/Terminal độc lập để check lại độ thuần túy của API Lõi qua Pandas, bỏ qua giao diện Tkinter cho việc debug riêng rẽ.

## ⚡ Yêu Cầu Cài Đặt (Dependencies)
Môi trường bắt buộc cài đặt những thư viện tiêu chuẩn sau:
```bash
pip install pandas
pip install openpyxl
```
*(Lưu ý: Máy ảo môi trường ảo đã được dựng thì không cần chạy lại)*

## ⌨️ Cách Vận Hành

1. **Khởi động Giao diện UI**
   Mở terminal tại thư mục này và gõ:
   ```bash
   python main.py
   ```
2. **Nhập Tệp Giá Giả Tưởng**
   Hãy chuẩn bị tệp tin kiểu như `thong_ke_70_san.xlsx` (Header gốc ở dòng 3). Từ Launchpad (Cửa sổ lúc mở file main), nhấn nút **"📊 NHẬP EXCEL & CHẠY LUỒNG 5 BƯỚC"** và chọn tệp Excel của bạn.
3. **Xử lý tình huống**
   Nếu có con rớt lại do hệ thống không tìm thấy mốc chuẩn hoặc gắn đuôi lạ quái gở, bộ Manual sẽ Tự Bật. 
   Lúc đó, hãy gõ những dải dư thừa cách nhau bằng dấu phẩy (Ví dụ: `., .r, m_, .pro`) vào nút *✂️ Chém đuôi* để diệt rác toàn tuyến!

## 📜 Nhật ký gỡ lỗi (Logging)
Quá trình map sẽ tự động ghi ra log trong **`mapping_debug_log.txt`** tại cùng thư mục, hiển thị đầy đủ quy trình số phận của từng hàng, từ lúc cắt đến lúc đẩy vào Standard Matrix. Đừng quên mở xem nếu nghi ngờ Bot nhận nhầm mã.
