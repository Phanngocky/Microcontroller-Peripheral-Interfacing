# Đặc tả Thiết kế Học phần, Buổi học PBL & Hệ thống Bài Lab

Tài liệu này là bộ quy tắc chuẩn hóa việc thiết kế học phần thực hành / Project-Based Learning (PBL) cho sinh viên đại học ngành Kỹ thuật Điện – Điện tử.

---

## 1. Chuẩn Thiết kế Kỹ thuật "Làm quen trước"

Mỗi buổi được phép giới thiệu trước tối đa **1–2 kỹ thuật chưa học chính thức** nếu thực sự cần cho bài toán. Kỹ thuật làm quen trước bắt buộc đáp ứng đủ **7 điều kiện**:
1. Có mục đích sử dụng cụ thể gắn với bài toán (không đưa vào chỉ để khoe cú pháp).
2. Có mã mẫu hoàn chỉnh hoặc đoạn mã do giảng viên cung cấp sẵn.
3. Có chú thích rõ vị trí và chức năng của kỹ thuật mới.
4. Có ít nhất **1 hoạt động dự đoán kết quả** trước khi chạy.
5. Có ít nhất **1 hoạt động thay đổi tham số hoặc dữ liệu** để quan sát hành vi.
6. Có **1 câu hỏi ngắn** yêu cầu giải thích mục đích sử dụng.
7. **Không yêu cầu** tự xây dựng, tối ưu, hay chấm điểm tự viết kỹ thuật đó trước khi đến buổi học chính thức. Khi đến buổi học chính thức, bài tập quay lại đúng tình huống cũ nhưng giảm hỗ trợ từ `M1/M2` sang `M3–M5`.

---

## 2. Chuẩn Cấu trúc Một Buổi học (13 Thành phần)

Áp dụng cho buổi học tích hợp PBL (ví dụ: `1 tiết lý thuyết cốt lõi + 2–3 tiết thực hành tại lớp` kèm giờ tự học ở nhà):

| # | Thành phần | Yêu cầu biên soạn |
| :-: | :--- | :--- |
| 1 | **Tên buổi** | Ngắn gọn, phản ánh đúng trọng tâm kỹ thuật. |
| 2 | **Bài toán chủ đạo** | Tình huống thực tế hoặc mô phỏng thuộc Điện – Điện tử. |
| 3 | **Mục tiêu đầu ra** | 2–4 mục tiêu cụ thể, đo kiểm được (gắn mã năng lực `SKxx` / `CLO`). |
| 4 | **Kiến thức tiên quyết** | Liệt kê kiến thức đã học ở các buổi trước. |
| 5 | **Kiến thức chính thức** | Nội dung trọng tâm bắt buộc giảng dạy và đánh giá tự viết. |
| 6 | **Kiến thức làm quen trước** | Tối đa 1–2 kỹ thuật dùng theo mã mẫu (nếu có). |
| 7 | **Kiến thức mở rộng** | Nội dung nâng cao không bắt buộc. |
| 8 | **Bài giảng cốt lõi** | Giải thích ngắn gọn, ví dụ live-refactor, mã mẫu và lưu ý lỗi hay gặp. |
| 9 | **Bài thực hành tại lớp** | 4–5 bài phân tầng tăng dần (Bài A → E). |
| 10 | **Bài tập về nhà** | 2–4 bài (thường 2–3 bài) có biến đổi sâu hơn. |
| 11 | **Dữ liệu và mã nguồn** | Bộ dữ liệu chuẩn, Starter Code (SV), Solution Code (GV tách riêng). |
| 12 | **Đánh giá** | Checklist hoàn thành, Rubric riêng buổi và câu hỏi kiểm tra nhanh. |
| 13 | **Sản phẩm đầu ra** | Chương trình chạy được, tệp dữ liệu, biểu đồ, dạng sóng hoặc báo cáo. |

---

## 3. Chuẩn Bài tập Trên lớp (Bài A–E) & Bài tập Về nhà

### 3.1. Phân tầng 4–5 bài thực hành trên lớp

| Loại bài | Phạm vi | Vai trò | Mức hỗ trợ khuyến nghị |
| :--- | :---: | :--- | :--- |
| **Bài A – Nền tảng** | Bắt buộc | Củng cố kiến thức đã học ở buổi trước | Ít hoặc không có mã mẫu (`M4–M5`) |
| **Bài B – Vận dụng** | Bắt buộc | Thực hành trực tiếp kiến thức mới của buổi | Mã có tham số / mã khuyết (`M2–M3`) |
| **Bài C – Tích hợp** | Bắt buộc | Kết hợp kiến thức cũ và mới giải bài toán kỹ thuật có đầu vào–đầu ra rõ ràng | Khung chương trình (`M3–M4`) |
| **Bài D – Mở rộng 1** | Tự chọn / Phân hóa | So sánh phương pháp, xử lý trường hợp biên hoặc cải tiến thuật toán | Khung / Đề bài (`M4–M5`) |
| **Bài E – Mở rộng 2** | Tự chọn / Phân hóa | Bài toán mới, tự lựa chọn cách giải & diễn giải kỹ thuật | Đề bài & dữ liệu (`M5`) |

- Nếu Bài C tích hợp nhiều bước cần thời gian gỡ lỗi (debug), buổi đó chỉ cần **4 bài (A–D)**.
- Mỗi bài bắt buộc ghi rõ: **Mục tiêu, Dữ liệu đầu vào, Yêu cầu đầu ra, Kiến thức tiên quyết, Mức hỗ trợ (M1–M5), Tiêu chí hoàn thành cụ thể**.

### 3.2. Chuẩn Bài tập về nhà (2–3 bài) & Chống sao chép
- Gồm 3 nhóm: **Bài củng cố**, **Bài vận dụng**, **Bài mở rộng**.
- Không sao chép nguyên xi bài trên lớp; phải có ít nhất 1 biến đổi: *đổi dữ liệu/điều kiện kỹ thuật, tối ưu cách viết, giải lại bằng phương pháp khác, kiểm tra thêm trường hợp biên, hoặc diễn giải ý nghĩa kỹ thuật của kết quả*.
- **Cơ chế chống sao chép / chống AI làm hộ:**
  - Cá nhân hóa tham số bài tập theo chữ số MSSV (bắt buộc **kiểm chứng toán học trước** để không sinh trường hợp suy biến hoặc trùng cấu hình).
  - Yêu cầu nộp sản phẩm cá nhân có bằng chứng kiểm chứng (log mô phỏng, ảnh dạng sóng, đồ thị, nhận xét kỹ thuật) và kết hợp **vấn đáp sửa nhanh 1 chi tiết trực tiếp trên mã** tại buổi đánh giá.

---

## 4. Chuẩn Dữ liệu Xuyên suốt (Data Dictionary)

Khi học phần có xử lý dữ liệu/cảm biến, xây dựng **1 bộ dữ liệu xuyên suốt** với các phiên bản tăng dần độ phức tạp thay vì mỗi buổi một file rời rạc:

| Phiên bản dữ liệu | Đặc điểm | Giai đoạn sử dụng |
| :--- | :--- | :--- |
| `sample_data.csv` | Ít dòng, dữ liệu sạch 100% | Làm quen và thực hành cơ bản |
| `clean_data.csv` | Đầy đủ, nhiều cảm biến/trạm | Đọc file, cấu trúc dữ liệu, thống kê |
| `error_data.csv` | Có dòng thiếu, sai kiểu, sai định dạng, ngoài phạm vi | Kiểm tra toàn vẹn dữ liệu & xử lý ngoại lệ |
| `full_timeseries.csv` | Dữ liệu theo thời gian, đa cảm biến (ví dụ 24h hoặc 30 ngày) | Tích hợp, NumPy/Pandas, trực quan hóa, hồi quy/AI |

**Bắt buộc quy định tường minh trong Data Dictionary:**
1. Thông số phần cứng nguồn (độ phân giải ADC, điện áp tham chiếu `V_ref`, công thức chuyển đổi).
2. Phân loại rõ từng trường: **Dữ liệu đo trực tiếp** vs **Mô phỏng** (có cố định `seed`) vs **Dẫn xuất** (tính từ trường khác).
3. Khóa nhận diện bản ghi duy nhất (ví dụ tổ hợp `(timestamp, sensor_id)` — không dùng riêng `sensor_id`).
4. Định dạng thời gian, tần suất lấy mẫu, ngưỡng kỹ thuật và nguồn xác định ngưỡng.
5. **Nguyên tắc toàn vẹn dữ liệu:** Không mặc định mọi giá trị bất thường đều là dữ liệu lỗi; phân biệt rõ *giá trị lỗi đo/nhập*, *giá trị vượt ngưỡng cảnh báo* và *giá trị bất thường phản ánh hiện tượng vật lý thực tế*.

---

## 5. Chuẩn Sản phẩm Cuối kỳ & Hệ thống Đánh giá 2 Lớp

### 5.1. Sản phẩm cuối kỳ 2 tầng (Tránh quá tải)
- **Phần bắt buộc:** Thể hiện năng lực tích hợp cốt lõi của học phần (đọc/kiểm định dữ liệu hoặc ghép nối IP/ngoại vi → xử lý → thống kê/trực quan hóa/đo kiểm → nhận xét kỹ thuật).
- **Phần vận dụng mở rộng có hướng dẫn:** Ví dụ hồi quy tuyến tính dự báo & đánh giá MAE (Python), thêm tầng pipeline/async FIFO (Verilog), hoặc thêm kết nối Web/BLE (STM32). Giảng viên cung cấp khung mã; không bắt tự phát minh thuật toán ngoài phạm vi môn học.

### 5.2. Hai lớp Rubric & Phản hồi cụ thể
- **Rubric chung toàn học phần (6 trụ cột):**
  1. *Đúng đắn kỹ thuật* (công thức, đơn vị, thanh ghi, kết quả).
  2. *Năng lực lập trình/thiết kế* (dùng đúng kỹ thuật đã học).
  3. *Xử lý dữ liệu / Cấu trúc hệ thống*.
  4. *Kiểm thử & Gỡ lỗi* (trường hợp biên, testbench, đo kiểm).
  5. *Trình bày kết quả* (mã sạch, bảng, biểu đồ, báo cáo).
  6. *Diễn giải kỹ thuật* (nhận xét bám dữ liệu, không suy diễn quá mức).
- **Rubric riêng từng buổi:** Chấm đúng trọng tâm kỹ thuật chính thức của buổi; không chấm nặng kỹ thuật làm quen trước.
- **Mẫu phản hồi sinh viên (5 điểm):** Phần đã đạt → Phần chưa đạt → Nguyên nhân lỗi → Cách kiểm tra/cải tiến → Kỹ năng cần ôn cho buổi sau.

---

## 6. Ma trận Kiểm kê, Cấu trúc Thư mục & Quy trình 8 Giai đoạn

### 6.1. Ma trận Kiểm kê Lab cũ × Lộ trình mới
Trước khi viết mới, kiểm kê từng bài gốc với đủ các cột:
`Mã bài gốc | Nội dung hiện tại | Kỹ năng (SK) | Tiên quyết | Làm quen trước | Mức (M1–M5) | Buổi đề xuất | Quyết định (Giữ/Chỉnh/Chuyển/Kết hợp/Lược bỏ) | Nội dung hiệu chỉnh | Sản phẩm đầu ra | Đánh giá | Ghi chú sư phạm`.

### 6.2. Cấu trúc Thư mục Chuẩn cho từng Buổi
```text
Course_Root/
├── Shared_Data/                 # Dữ liệu dùng chung cấp học phần (tránh nhân bản)
├── Instructor_Only/             # Đáp án tổng hợp, slide ghi chú, bộ test ẩn
└── Buoi_XX/
    ├── 00_Lesson_Plan.md        # Kế hoạch buổi học (có mã buổi, phiên bản, ngày cập nhật)
    ├── 01_Lecture_Notes.md      # Bài giảng cốt lõi
    ├── 02_Slides.pdf            # Slide trình chiếu
    ├── 03_Demo.ipynb            # Mã demo trực tiếp (hoặc .v / .c)
    ├── 04_Lab_Worksheet.md      # Phiếu thực hành Bài A–E
    ├── 05_Starter_Code.ipynb    # Mã khởi đầu cho sinh viên
    ├── 06_Solution_Code.ipynb   # Lời giải (chỉ dành cho GV/TA, tách khi phát hành)
    ├── 07_Homework.md           # Bài tập về nhà
    ├── 08_Rubric.md             # Checklist & Rubric riêng buổi
    ├── 09_Quiz.md               # Câu hỏi kiểm tra nhanh / dự đoán kết quả
    └── Data/                    # Dữ liệu riêng của buổi (nếu có)
```

### 6.3. Quy trình Triển khai 8 Giai đoạn & 3 Vòng Kiểm định
1. **Giai đoạn 1:** Kiểm kê học liệu/Lab hiện có.
2. **Giai đoạn 2:** Chốt Chuẩn năng lực (`SK01–SKxx` / CLOs) và Đặc tả Sản phẩm cuối kỳ.
3. **Giai đoạn 3:** Chốt Chuẩn dữ liệu (`Data Dictionary`) và Chuẩn môi trường/mã nguồn.
4. **Giai đoạn 4:** Lập Ma trận ánh xạ học liệu cũ vào lộ trình mới.
5. **Giai đoạn 5:** Thiết kế chi tiết từng buổi (`Lesson Package`).
6. **Giai đoạn 6:** Kiểm định Kỹ thuật & Sư phạm.
7. **Giai đoạn 7:** Thử nghiệm (Pilot) trên một nhóm sinh viên, đo thời gian & lỗi vướng.
8. **Giai đoạn 8:** Hiệu chỉnh, đồng bộ định dạng, đóng gói phiên bản và xuất bản.

**Ba vòng kiểm định bắt buộc:**
- **Vòng Kỹ thuật:** Mã chạy đúng, công thức đúng, dữ liệu tái lập được (`seed`), có Checklist kỹ thuật.
- **Vòng Sư phạm:** Đúng mục tiêu, đủ tiên quyết, không quá tải, đúng quỹ thời gian, có Phiếu phản biện.
- **Vòng Người học:** Sinh viên hiểu đề, tự xác định đầu vào–đầu ra, ít vướng vào phần chưa học, có Báo cáo Pilot.
