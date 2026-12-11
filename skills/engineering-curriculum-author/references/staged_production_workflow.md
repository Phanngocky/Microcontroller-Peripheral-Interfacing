# Quy trình Xây dựng Học liệu theo Giai đoạn có Nghiệm thu (Staged Production Workflow)

Áp dụng khi xây dựng mới hoặc tái cấu trúc cả một học phần (giáo trình, bộ Lab, chương trình N buổi). **Không viết hàng loạt buổi/chương hoặc viết lại toàn bộ Lab ngay từ đầu.** Công việc được giao theo từng nhiệm vụ, mỗi nhiệm vụ có sản phẩm bàn giao và điều kiện nghiệm thu.

Trình tự chuẩn: **kiểm kê tài liệu → chuẩn hóa → thiết kế chương trình → biên soạn chi tiết → kiểm thử → hoàn thiện bộ học liệu.**

---

## 1. Tám nguyên tắc xây dựng

1. **Kế thừa tài liệu gốc:** tài liệu/Lab hiện có là nguồn nội dung chính. Không tự ý bỏ bài hoặc thay bằng bài mới khi chưa có đánh giá.
2. **Không suy luận từ tên Lab/tên chương:** phải đọc từng bài, xác định kiến thức, kỹ năng, mức độ và liên hệ với bài khác.
3. **Thiết kế theo năng lực:** mỗi nội dung xác định sinh viên cần biết gì, làm được gì, đạt mức nào.
4. **Tổ chức theo tiến trình:** kiến thức mới dựa trên kiến thức đã học; bài sau kế thừa dữ liệu hoặc kết quả của bài trước.
5. **Thống nhất ngữ cảnh kỹ thuật:** ưu tiên đo lường, cảm biến, điện tử, bài toán kỹ thuật.
6. **Kiểm soát khối lượng:** không dồn nhiều cú pháp, thư viện, thuật toán vào một buổi.
7. **Có sản phẩm kiểm chứng:** mỗi bài có đầu vào, yêu cầu, đầu ra và tiêu chí đánh giá rõ ràng.
8. **Kiểm thử trước khi phát hành:** mã nguồn, dữ liệu mẫu, đáp án, hướng dẫn đều phải chạy thử.

---

## 2. Tám nhóm sản phẩm của bộ học liệu hoàn chỉnh

| # | Nhóm sản phẩm | Nội dung |
| :-: | :--- | :--- |
| 01 | Hồ sơ chuẩn hóa tài liệu gốc | Kiểm kê, danh mục bài, phân loại kiến thức, đề xuất giữ/chỉnh/chuyển/kết hợp/lược bỏ |
| 02 | Khung chương trình N buổi | Mục tiêu, chuẩn đầu ra, lý thuyết, thực hành, bài tập, thời lượng từng buổi |
| 03 | Tài liệu lý thuyết | Nội dung giảng, ví dụ, giải thích thuật toán, lưu ý kỹ thuật, câu hỏi củng cố |
| 04 | Bộ bài tập thực hành | Bài trên lớp, bài về nhà, mã khởi tạo, dữ liệu vào, yêu cầu ra |
| 05 | Bộ dữ liệu và mã nguồn | Dữ liệu xuyên suốt, tệp mẫu, mã minh họa, chương trình mẫu, đáp án GV |
| 06 | Hệ thống đánh giá | Rubric, câu hỏi kiểm tra, đề giữa kỳ, cuối kỳ, tiêu chí sản phẩm |
| 07 | Dự án/bài tập tích hợp | Bài toán kỹ thuật tổng hợp các kỹ năng đã học |
| 08 | Hồ sơ kiểm định chất lượng | Kiểm tra chính xác, sư phạm, thống nhất đề – đáp án – dữ liệu – rubric |

---

## 3. Bảy giai đoạn và cổng nghiệm thu

> [!IMPORTANT]
> **Không chuyển sang giai đoạn tiếp theo khi sản phẩm của giai đoạn trước chưa được giảng viên nghiệm thu.** Sản phẩm của giai đoạn sau nếu lỡ soạn trước phải gắn nhãn **"BẢN NHÁP – chờ nghiệm thu GĐx"**.

| GĐ | Nhiệm vụ | Sản phẩm bàn giao | Điều kiện nghiệm thu |
| :-: | :--- | :--- | :--- |
| 1 | Kiểm kê và chuẩn hóa tài liệu gốc | Báo cáo cấu trúc; danh mục chi tiết toàn bộ bài; bảng kiến thức–kỹ năng; bảng trùng lặp & độ khó; đề xuất 5 phương án; danh sách vấn đề cần GV quyết định | Không thiếu bài gốc; giữ mã và vị trí gốc; mọi đề xuất có lý do chuyên môn; chỗ chưa rõ ghi "chưa xác định" |
| 2 | Chuẩn đầu ra và ma trận năng lực | Ma trận năng lực – nội dung – bài gốc – buổi – phương pháp đánh giá | Mỗi năng lực có mức yêu cầu; mọi bài giữ lại được gắn năng lực |
| 3 | Thiết kế chương trình N buổi | Ma trận buổi học, đề cương chi tiết | Chỉ làm sau khi GĐ1–2 được duyệt; tiến trình kế thừa và khối lượng hợp lý |
| 4 | Bộ dữ liệu xuyên suốt | Từ điển dữ liệu, script sinh dữ liệu có `seed`, các phiên bản tệp | Đơn vị, kiểu, giới hạn hợp lệ, tần suất, nguồn gốc; thông số ADC đã thống nhất |
| 5 | Biên soạn chi tiết từng buổi | Mỗi buổi đủ 6 thành phần: mục tiêu, lý thuyết, hướng dẫn thực hành, bài trên lớp, bài về nhà, đáp án + mã + tiêu chí | Đúng mẫu bài thực hành (mục 4); qua kiểm thử kỹ thuật |
| 6 | Đánh giá và bài tích hợp | Câu hỏi ngắn, bài theo chủ đề, giữa kỳ, bài tích hợp cuối kỳ, rubric sản phẩm và giải thích chương trình | Phần mở rộng (ví dụ hồi quy) chỉ là nội dung có hướng dẫn, không biến môn học thành môn chuyên sâu khác |
| 7 | Kiểm thử, nghiệm thu, hoàn thiện | Hồ sơ QA kỹ thuật, QA sư phạm, báo cáo thử nghiệm người học, bản phát hành | Qua đủ 3 bước kiểm tra trước khi phát hành chính thức |

**Ưu tiên tuyệt đối:** bắt đầu từ GĐ1. Các mức năng lực dùng thang M1 Nhận biết – M2 Vận dụng có hướng dẫn – M3 Vận dụng độc lập; M4 Tích hợp và cải tiến chỉ là mức mở rộng.

---

## 4. Mẫu chuẩn của một bài thực hành (Phong cách Sample Log + Hàm gợi ý)

Mỗi bài thực hành phát cho sinh viên trình bày **ngắn gọn, trực diện** theo đúng cấu trúc 3 phần chuẩn:
1. **Mô tả yêu cầu:** 1 đoạn ngắn nêu rõ bài toán kỹ thuật, đầu vào, công thức (nếu có) và định dạng đầu ra; kèm câu chú thích *(dữ liệu người dùng nhập được **in đậm và gạch chân**)*.
2. **Nhật ký chạy mẫu (Sample logs):** 2–4 lượt chạy thực tế đặt trong khối mã đơn cách (`Consolas`), **viết hoàn toàn bằng tiếng Việt** cho cả lời nhắc nhập liệu lẫn kết quả hiển thị; **phần người dùng nhập từ bàn phím phân biệt bằng chữ in đậm** trong cả Word `.docx` lẫn Markdown (`<pre>...<b>giá trị</b>...</pre>`) để hiển thị nhất quán trên mọi nền tảng kể cả GitHub.
3. **Hàm / cú pháp gợi ý:** 1 dòng ngắn liệt kê đúng các công cụ được phép dùng (ví dụ: `input, int, float, print, f-string, toán tử số học`), tự nhiên giới hạn phạm vi kiến thức của buổi học.

*(Các thông tin quản trị như Mục tiêu SK, Tiêu chí chấm, Hướng dẫn thư ký đặt ở bảng tổng hợp đầu tài liệu hoặc trong `08_Teaching_Guide.docx` để phiếu bài tập phát cho sinh viên thật gọn, dễ làm ngay tại phòng máy).*

| Thành phần | Yêu cầu |
| :--- | :--- |
| Mục tiêu | Năng lực cần hình thành (mã SK) |
| Kiến thức tiên quyết | Nội dung đã học |
| Kiến thức mới | Cú pháp, hàm, thư viện mới |
| Đề bài | Mô tả nhiệm vụ rõ ràng |
| Dữ liệu đầu vào | Giá trị, tệp hoặc cấu trúc dữ liệu |
| Yêu cầu xử lý | Các bước cần thực hiện |
| Kết quả đầu ra | Bảng, số liệu, biểu đồ hoặc tệp |
| Hướng dẫn | Mã khung, gợi ý hoặc TODO |
| Tiêu chí đánh giá | Các yêu cầu kiểm chứng được |
| Mở rộng | Nhiệm vụ nâng cao không bắt buộc |

---

## 5. Mẫu Nhiệm vụ 01 — Kiểm kê tài liệu gốc

**Quy định bắt buộc trong bước kiểm kê:**
- Không viết lại đề bài, không viết lại Lab, không lập lịch buổi học khi chưa hoàn tất kiểm kê.
- Không bổ sung kiến thức ngoài tài liệu gốc mà không đánh dấu rõ là **đề xuất**.
- Giữ nguyên mã bài và vị trí bài gốc để đối chiếu.
- Nội dung chưa xác định được ghi rõ **"chưa xác định"**, không suy đoán.

**Mã bài chuẩn:** `L01-E01` (Lab 01 – Exercise 01).

**Các trường của danh mục bài tập:** Mã bài · Lab gốc · Tên bài · Nội dung yêu cầu · Kiến thức Python sử dụng · Kỹ năng cần hình thành · Dữ liệu đầu vào · Kết quả đầu ra · Mức độ khó · Tiên quyết · Trùng lặp/gần với · Phương án (Giữ nguyên / Giữ và chỉnh sửa / Chuyển / Kết hợp / Lược bỏ khỏi phần bắt buộc) · Lý do · Lỗi phát hiện.

**Sản phẩm:** (1) Báo cáo cấu trúc; (2) Danh mục chi tiết; (3) Bảng kiến thức–kỹ năng; (4) Bảng trùng lặp & độ khó; (5) Danh sách đề xuất 5 phương án; (6) Danh sách vấn đề chờ GV quyết định.

---

## 6. Phân vai và vòng lặp phối hợp

| Công việc | Thư ký / trợ lý biên soạn | Giảng viên nghiệm thu |
| :--- | :--- | :--- |
| Kiểm kê | Lập danh mục, thống kê bài | Kiểm tra tính đầy đủ |
| Chuẩn hóa | Phân loại, đánh dấu trùng lặp | Quyết định giữ/chỉnh/bỏ |
| Ma trận năng lực | Tổng hợp, đối chiếu | Duyệt chuẩn đầu ra |
| Chương trình N buổi | Lập kế hoạch chi tiết | Duyệt tiến trình |
| Biên soạn bài học | Định dạng, biên soạn theo mẫu | Duyệt chuyên môn |
| Bộ dữ liệu | Chuẩn hóa tên trường, đơn vị, tệp | Kiểm tra tính kỹ thuật |
| Đáp án và mã nguồn | Biên soạn, chạy thử | Kiểm tra kết quả |
| Hồ sơ đánh giá | Tổng hợp rubric, đề | Duyệt tiêu chí |

**Vòng lặp:** Thư ký chuẩn bị sản phẩm đúng mẫu → Trợ lý chuyên môn rà soát (đầy đủ, logic, kiến thức, trùng lặp) → Giảng viên quyết định nội dung → Thư ký hoàn thiện, lưu lịch sử thay đổi, dùng làm căn cứ bước sau.

Mỗi tài liệu ghi **mã sản phẩm, phiên bản, ngày cập nhật, trạng thái (Nháp / Chờ nghiệm thu / Đã nghiệm thu)** và nhật ký hiệu chỉnh.

---

## 7. Cấu trúc thư mục quản lý dự án học liệu

```text
<COURSE>/
├── 00_Quan_ly_du_an/        # Ke_hoach_xay_dung.md, Tien_do_thuc_hien, Nhat_ky_hieu_chinh
├── 01_Tai_lieu_goc/         # Bản gốc, chỉ đọc, không sửa
├── 02_Chuan_hoa_Lab/        # Danh_muc_bai_tap, Ma_tran_ky_nang, Bao_cao_danh_gia
├── 03_De_cuong_N_buoi/      # Ma_tran_buoi, De_cuong_chi_tiet
├── 04_Tai_lieu_ly_thuyet/   # Buoi_01 … Buoi_N
├── 05_Bai_tap_thuc_hanh/    # Buoi_01 … Buoi_N
├── 06_Du_lieu_va_ma_nguon/  # Dataset, Starter_Code, Instructor_Solutions (tách riêng)
├── 07_Kiem_tra_danh_gia/    # Quiz, Midterm, Final, Rubrics
└── 08_Kiem_thu_va_phat_hanh/# Technical_QA, Pedagogical_QA, Final_Version
```


---

## 8. Bộ bàn giao 8 tệp chuẩn cho mỗi buổi (theo Hồ sơ mẫu Buổi 1)

Khi biên soạn chi tiết một buổi học (GĐ5), bàn giao đủ **8 tệp** thay vì chỉ một tệp đề bài:

| # | Tên tệp chuẩn | Nội dung bắt buộc |
| :-: | :--- | :--- |
| 1 | `01_Theory.docx` | Tài liệu lý thuyết hoàn chỉnh cho 1 tiết (mục tiêu đầu bài, ví dụ ngắn sau mỗi nhóm kiến thức có mã + kết quả + giải thích, tổng kết cú pháp cuối bài). |
| 2 | `02_Lecture_Examples.ipynb` | 3–5 ví dụ minh họa của giảng viên (mã ví dụ, mục đích, bối cảnh, đầu vào, mã nguồn chạy được, kết quả, phân tích, câu hỏi giảng viên). |
| 3 | `03_Class_Exercises.docx` | 4–5 bài tập trên lớp tăng dần mức độ (mục tiêu, bối cảnh, dữ liệu đầu vào, yêu cầu, kết quả tham chiếu, kiến thức sử dụng, tiêu chí hoàn thành, phân bổ thời gian). |
| 4 | `04_Homework.docx` | 2–3 bài tập về nhà gồm **củng cố – vận dụng – cầu nối** (không yêu cầu cú pháp chưa học; bài cầu nối chỉ dừng ở nhận diện/giải thích). |
| 5 | `05_Data_Standard.docx` | Bảng thông số kỹ thuật dùng chung (độ phân giải ADC, `V_ref`, công thức lý tưởng, nguồn gốc dữ liệu đo vs dữ liệu suy ra), bảng dữ liệu chuẩn và quy ước đơn vị. |
| 6 | `06_Answer_Key.ipynb` | Mã nguồn tham khảo đầy đủ cho toàn bộ ví dụ và bài tập (tách riêng bản giảng viên). |
| 7 | `07_Test_Cases.xlsx` | Bảng kiểm thử tối thiểu (bình thường, biên, dữ liệu không hợp lệ) kèm kết quả mong đợi và kết quả chạy thực tế. |
| 8 | `08_Teaching_Guide.docx` | Gợi ý phân bổ thời lượng, điểm nhấn sư phạm, câu hỏi dẫn nhập cho buổi sau, thang điểm tham khảo (10 điểm) và mục **"Mục đích biên soạn & hướng dẫn cho thư ký"**. |

### Quy định giới hạn kiến thức & Tiêu chuẩn nghiệm thu buổi học
- **Bảng giới hạn kiến thức đầu buổi:** Liệt kê rõ nhóm *Đã học / Dạy mới / Chưa học*. Không đưa kiến thức *Chưa học* vào yêu cầu bắt buộc (không chấm điểm ưu tiên cho mã ngắn dùng cú pháp vượt trước).
- **Chính xác bản chất kỹ thuật:** Ghi rõ công thức chuyển đổi ADC là mô hình lý tưởng, điện áp tính ra là **giá trị dẫn xuất** chứ không phải phép đo độc lập; định dạng hiển thị (`:.2f`) không làm thay đổi giá trị gốc trong biến; phân biệt rõ **lỗi kiểu dữ liệu** vs **lỗi miền giá trị**.
- **7 lỗi bắt buộc trả lại chỉnh sửa:** (1) Đưa cú pháp chưa học vào bài bắt buộc; (2) Dùng `input()` không giải thích kiểu trả về `str`; (3) Công thức/thông số ADC sai hoặc không nhất quán; (4) Thiếu đơn vị đo ở kết quả; (5) Đề bài thiếu dữ liệu để thực hiện; (6) Bài về nhà yêu cầu xử lý lỗi bằng cú pháp chưa học; (7) Mã nguồn sai kết quả hoặc đáp án không khớp đề.
