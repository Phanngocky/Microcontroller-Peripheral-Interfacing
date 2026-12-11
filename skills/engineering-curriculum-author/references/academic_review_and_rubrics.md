# Chuẩn Thẩm định Học thuật, Kiểm định 4 Vòng & Rubric Đánh giá

Tài liệu tham chiếu này đóng gói toàn bộ quy chuẩn phản biện học thuật, tiêu chuẩn kiểm soát dữ liệu kỹ thuật và hệ thống Rubric đã kiểm chứng qua các dự án biên soạn giáo trình và bài thực hành ngành Điện – Điện tử (STM32, Verilog, Python).

---

## 1. Thang Đánh giá Chất lượng Nội bộ (100 điểm)

| Tiêu chí | Trọng số |
| :--- | :---: |
| Độ chính xác khoa học và kỹ thuật | 25 |
| Cấu trúc và logic chương trình | 15 |
| Chất lượng lý thuyết | 15 |
| Chất lượng thực hành | 15 |
| Liên kết lý thuyết – thực hành | 10 |
| Sư phạm và tiến trình học tập | 10 |
| Văn phong và chuẩn hóa học thuật | 5 |
| Hình minh họa và trình bày | 5 |
| **Tổng** | **100** |

> **Nguyên tắc khóa:** Thang điểm này là công cụ rà soát nội bộ. **Không** dùng điểm tổng cao để che lấp lỗi khoa học nghiêm trọng — một sai sót kỹ thuật (sai công thức, sai đơn vị, nhầm lệnh điều khiển với thời gian chạy thực tế) đủ để học liệu chưa đạt điều kiện công bố.

---

## 2. Cấu trúc Báo cáo Phản biện Học thuật (6 phần bắt buộc)

Khi thực hiện **Chế độ 8 (Phản biện tổng thể)** hoặc **Chế độ 9 (Rà soát xuất bản)**, báo cáo phải có đủ 6 mục:

1. **Đánh giá tổng thể:** Mục tiêu, phạm vi, cấu trúc hiện tại, điểm mạnh, điểm yếu và rủi ro trước xuất bản.
2. **Đánh giá thực hành (từng buổi):** Mục tiêu, trình tự bài tập, độ khó, tính khoa học, tính khả thi thời lượng, bài tập về nhà và đề xuất hiệu chỉnh.
3. **Đánh giá lý thuyết (từng chương):** Cấu trúc, nội dung, độ sâu, cách giải thích, ví dụ, hình minh họa, thuật ngữ và đề xuất hiệu chỉnh.
4. **Đánh giá liên kết (Ma trận Lý thuyết – Thực hành):**
   - Bảng cột: `Nội dung lý thuyết | Buổi học | Bài thực hành | Mức độ vận dụng | Nhận xét`.
   - Phân loại rõ: *Đã dạy & vận dụng*, *Đã dạy chưa vận dụng*, *Vận dụng khi chưa dạy*, *Trùng lặp*, *Thiếu bao phủ*.
5. **Bảng giao việc hiệu chỉnh:**
   - Bảng cột: `STT | Vị trí | Hiện trạng | Đề xuất | Lý do | Ưu tiên (Bắt buộc / Quan trọng / Khuyến nghị)`.
6. **Kết luận phân loại:** `Đủ điều kiện sử dụng` | `Cần hiệu chỉnh trước khi sử dụng` | `Chưa đủ điều kiện công bố` | `Cần thiết kế lại một phần` | `Cần thiết kế lại tổng thể`.

---

## 3. Quy chuẩn Kiểm soát Dữ liệu & Kỹ thuật Thực chiến (Bài học từ dự án Python/STM32/Verilog)

1. **Phân biệt chu kỳ lấy mẫu và chu kỳ điều khiển:**
   - Chu kỳ lưu CSV (ví dụ `1 giờ/mẫu`) **không** đồng nghĩa bộ điều khiển chỉ đóng/ngắt mỗi giờ.
   - **Cấm** suy diễn thời gian chạy thực tế (`ON_Hours`) hay điện năng (`Wh`) từ số mẫu tức thời khi không có trường thời lượng chạy thực tế; phải dùng **`ON_Samples` / `ON_Count`** và **công suất tức thời `P = U × I` (`W`)**.
2. **Phân biệt 3 lớp thông tin và 4 khái niệm dòng/điện áp:**
   - 3 lớp độc lập: *Môi trường* (nhiệt độ, độ ẩm đất) — *Điều khiển* (`Pump_Command`) — *Giám sát điện* (`Pump_Voltage_V`, `Pump_Current_A`). Không đồng nhất "có lệnh ON" với "thiết bị đang hoạt động bình thường".
   - 4 khái niệm thông số: *Thông số định mức giả định mô phỏng* (`I_RATED_A = 1.5 A`) — *Giá trị đo ghi nhận* — *Khoảng mô phỏng bình thường* (không gọi là giới hạn bảo vệ phần cứng) — *Giá trị bất thường cố ý tạo*.
   - Tách biệt hoàn toàn điện áp tín hiệu cảm biến/ADC (`Sensor_Output_V`, `0–3.3 V`) với điện áp nguồn cấp tải (`Pump_Voltage_V`, `12 V`) thành biến và tệp riêng.
3. **Quy tắc điều khiển vùng trễ & khởi tạo:**
   - Quy định rõ trạng thái mẫu đầu tiên (`<= 30% → ON`, `> 30% → OFF`) và quy tắc duy trì trạng thái cũ trong vùng trễ `(30%, 40%)`; ghi rõ đây là mô hình rời rạc đơn giản hóa phục vụ học tập.
4. **Quy ước thống kê, thiếu dữ liệu và cấu trúc mảng:**
   - Ghi rõ quy ước độ lệch chuẩn: `NumPy np.std(..., ddof=0)` khác mặc định `Pandas .std()` (`ddof=1`).
   - Quy tắc `±kσ` chỉ là **dấu hiệu bất thường cần kiểm tra**, không kết luận hỏng thiết bị và không tự động xóa mẫu.
   - Xử lý thiếu theo từng nhóm cột: chỉ cân nhắc điền giá trị đại diện cho biến môi trường liên tục sau khi tách lỗi ngoài miền; **không** điền trung bình máy móc cho biến điện phụ thuộc trạng thái `ON/OFF`.
   - Trước khi gọi `reshape(T, S)`, bắt buộc kiểm tra 4 điều kiện: tổng số dòng, đủ `S` trạm/mốc, đúng thứ tự trạm, thời gian tăng dần.
   - Tập dữ liệu lỗi (`measurements_missing.csv`) nên **giữ nguyên số dòng** với tập chuẩn để đối chiếu 1–1, phân rõ 5 nhóm lỗi (`""`, sai kiểu `"ERR"`/`"N/A"`, ngoài miền, mã lạ `S99`, bất đồng bộ lệnh–điện) kèm đáp án đối chiếu.

---

## 4. Chuẩn Trình bày Buổi Thực hành, Mã Bài tập & Đánh giá

### 4.1. Quy ước mã bài tập & cấu trúc 7 phần / 10 thành phần
- **Mã bài tập thống nhất:** `BT_TL_X.Y` (bài tại lớp buổi `X`, bài `Y`) và `BT_VN_X.Y` (bài về nhà buổi `X`, bài `Y`).
- **7 phần bắt buộc mỗi buổi:** (1) Thông tin buổi học & thời lượng chuẩn 150 phút, (2) Mục tiêu thực hành, (3) Bảng đối chiếu 3 cột kiến thức (*Đã học lý thuyết / Đã thực hành buổi trước / Mới dùng*), (4) Công cụ, dữ liệu & quy ước đường dẫn, (5) 4–5 bài tại lớp (`M1 → M5`, bổ sung **mã khung** cho bài tích hợp nặng), (6) 3 bài về nhà (**Bài A** Củng cố – bắt buộc, **Bài B** Mở rộng – khuyến khích, **Bài C** Chuẩn bị buổi sau – bắt buộc), (7) Tổng kết năng lực & Rubric buổi học.
- **10 thành phần mỗi bài tập tại lớp:** Tên & Mức độ → Bối cảnh kỹ thuật → Mục tiêu → Kiến thức & cú pháp → Dữ liệu đầu vào → Yêu cầu theo bước → Kết quả đầu ra & Kiểm thử (Bình thường / Biên / Lỗi) → Câu hỏi nhận xét → **Bảng kiểm chất lượng thực hiện** *(dùng tự kiểm tra, không cộng dồn với Rubric cuối buổi)* → Dòng **`> **Hàm / cú pháp gợi ý:**`** đặt ngay dưới cuối bài.

### 4.2. Chuẩn Rubric Đánh giá Project Cuối kỳ (Công bố từ đầu học phần)
- **Đề bài Project chi tiết** lưu tệp riêng và **chỉ công bố khi giảng viên giao bài**; **Rubric đánh giá** công bố ngay từ đầu học phần để sinh viên chủ động lập kế hoạch học tập.
- **Công thức điểm:** $P = (P1 + P2) / 2$, với $P2 = P_{\text{vấn đáp}} + P_{\text{sáng tạo}}$.
  - **P1 – Sản phẩm Project (10,0 đ):** Tạo & quản lý dữ liệu (`2,5`), Xây dựng chức năng (`2,0`), Xử lý & phân tích (`2,0`), Trực quan hóa (`1,5`), Tích hợp & kiểm tra lỗi (`2,0`).
  - **P2.1 – Vấn đáp cá nhân (8,0 đ):** Hiểu cấu trúc chương trình (`1,5`), Hiểu cấu trúc dữ liệu (`1,5`), Hiểu thuật toán (`2,0`), Phân tích & xử lý lỗi (`1,5`), Vận dụng sửa/thêm yêu cầu nhỏ tại chỗ (`1,5`).
  - **P2.2 – Sáng tạo, mở rộng & cải tiến (2,0 đ):** Ý tưởng (`0,50`), Triển khai (`0,75`), Hiệu quả (`0,50`), Giải thích & kiểm chứng (`0,25`).
- **5 mức đánh giá:** `Chưa đạt` → `Đạt` → `Khá` → `Tốt` → `Xuất sắc`.

---

## 5. Quy trình Kiểm định 4 Vòng Trước Xuất bản

1. **Vòng 1 – Kỹ thuật:** Công thức, tên cột/biến, đơn vị, ngưỡng mô phỏng, phân biệt lệnh điều khiển và thông số đo, kết quả tham chiếu và `Sample_ID`.
2. **Vòng 2 – Dữ liệu:** Số dòng/cột CSV, thứ tự `(Timestamp, Station_ID)`, số mẫu/trạm, danh sách lỗi cố ý và tính nhất quán giữa dữ liệu chuẩn – dữ liệu lỗi – ADC.
3. **Vòng 3 – Sư phạm:** Mục tiêu từng bài, tiên quyết, độ khó tăng dần, không trùng lặp vô ích, có mã khung cho bài tích hợp, phân rõ bắt buộc và mở rộng.
4. **Vòng 4 – Xuất bản:** Chính tả, thuật ngữ (`người lập trình`, `ta`), liên kết Markdown, cú pháp AST Python/HDL, hiển thị GitHub/PDF và kiểm chứng chạy thực nghiệm toàn bộ kịch bản.
