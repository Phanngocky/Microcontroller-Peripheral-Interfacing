# Bảng Kiểm định Chất lượng Học liệu (Audit Checklist P1 / P2 / P3)

Mọi chương giáo trình, bộ bài Lab hoặc gói buổi học phải chạy qua bảng kiểm định này trước khi bàn giao hoặc xuất bản.

---

## 1. Mức P1 — Lỗi Nghiêm trọng (Chặn Xuất bản, Bắt buộc Sửa 100%)

- [ ] **Tính đúng đắn của công thức & số liệu:** Đã tính tay kiểm chứng toàn bộ bảng chân trị, kết quả tính toán ADC/định thời/tần số/thống kê và khớp 100% với log đầu ra.
- [ ] **Mã nguồn thực thi sạch:**
  - Python: chạy không lỗi (Notebook chạy sạch `Restart & Run All`), kết quả tái lập được khi đặt `seed`.
  - Verilog: biên dịch & mô phỏng sạch `0 Errors, 0 Warnings` (có `` `default_nettype none ``), không nhả reset trùng cạnh lên clock.
  - STM32: khớp 100% địa chỉ thanh ghi/bit theo `RM0090` và pinout kit mục tiêu.
- [ ] **Đề bài thực hiện được & Lỗi cố ý tái hiện được:**
  - Không có bài toán bất khả thi (ví dụ: vòng Gray số trạng thái lẻ, cổng đầu ra không tồn tại).
  - Bài thực hành *"cố ý tạo lỗi để quan sát"* đã chạy thử xác nhận lỗi **thực sự xuất hiện đúng như mô tả**.
  - Bài tập cá nhân hóa theo MSSV đã kiểm tra toàn bộ tập giá trị `0..9` không bị suy biến hoặc trùng cấu hình.
- [ ] **Thống nhất đặc tả dữ liệu:** Các đại lượng dẫn xuất (như `voltage_v` từ `adc_value`) đã khai báo đủ `V_ref`, độ phân giải bit và công thức; khóa định danh bản ghi không sai logic (ví dụ dùng `(timestamp, sensor_id)` thay vì riêng `sensor_id`).
- [ ] **Không vỡ hiển thị:** Không còn lỗi render công thức LaTeX (`Unable to render expression`), không còn lỗi cú pháp Mermaid (`Parse error`).
- [ ] **Tách đáp án:** Không để lẫn đáp án/lời giải mẫu vào trong đề bài hoặc gói phát cho sinh viên.

---

## 2. Mức P2 — Cấu trúc, Sư phạm & Đồng bộ Đa lớp (Cần Xử lý trước Phát hành)

- [ ] **Trật tự kiến thức & 3 trạng thái:** Không bắt sinh viên tự viết kỹ thuật chưa học chính thức; kỹ thuật làm quen trước (nếu có) chỉ tối đa 1–2 kỹ thuật/buổi và có đủ hoạt động dự đoán + đổi tham số.
- [ ] **Cân đối độ dài & Quỹ thời gian:** Không có chương/mục quá tải (>1.700–2.000 từ không tách ý) hoặc buổi Lab phình quá 5 bài; phân biệt rõ bài bắt buộc (`A–C`) và mở rộng (`D–E`).
- [ ] **Tính kế thừa tường minh:** Có hộp Thời lượng dự kiến, Mục tiêu đo kiểm được, Bảng Kế thừa IP/kỹ năng (hoặc Ma trận kiểm kê nếu chỉnh sửa từ bản cũ).
- [ ] **Đồng bộ đa lớp (5 lớp):** Tên biến, tên tín hiệu, độ rộng bit, công thức, nhãn hình và đánh số mục khớp 100% giữa `Lý thuyết ↔ Bài tập/Lab ↔ Hình vẽ ↔ Slide ↔ Mã nguồn/Dữ liệu`.
- [ ] **Đánh giá & Rubric 2 lớp:** Có tiêu chí hoàn thành cụ thể cho từng bài, Rubric bám đúng kiến thức chính thức của buổi.
- [ ] **Khẳng định khoa học có điều kiện:** Đã thay thế các khẳng định tuyệt đối thiếu căn cứ bằng phân tích đánh đổi (trade-off) và điều kiện biên.

---

## 3. Mức P3 — Hình thức, Văn phong & Đồ họa

- [ ] **Sạch từ cấm & đại từ sai chuẩn:** Đã rà soát loại bỏ `chúng ta`, `bạn`, `chúng tôi` (trong thân bài), `cạm bẫy`, `bẫy`, `mẹo`, `soi`, `hãy nhớ`, `quy tắc vàng`, `then chốt`, `triệt tiêu hoàn toàn`, ẩn dụ phi kỹ thuật (`ống nước`, `bồn chứa`...).
- [ ] **Thuật ngữ & Đặt tên ví dụ:** Thuật ngữ tiếng Anh/viết tắt đã giải thích lần đầu; ví dụ đặt tên đúng mẫu `Ví dụ X.Y: <Tóm tắt yêu cầu>`.
- [ ] **Bảng biểu:** Cột nội dung văn bản dài căn trái (`:---`), không căn giữa.
- [ ] **Hình vẽ đạt chuẩn `technical-diagram-drawer`:**
  - Độ phân giải ngang `>= 1560 px` (Pillow 2x), chữ lớn ngang văn bản, không ký tự ô vuông `□`.
  - Không còn đóng dấu chìm (watermark) hoặc hình cắt mờ từ tài liệu hãng.
  - Các khung hình chữ nhật cùng vai trò có kích thước đồng bộ, dây nối vuông góc 90°.
  - Đã mở kiểm duyệt trực quan từng hình bằng `read_file`.

---

## 4. Mẫu Báo cáo Rà soát Nhanh (Dùng khi phản hồi kết quả Audit)

```markdown
# Báo cáo Rà soát Học liệu — <Tên Chương / Buổi>
- **Phạm vi:** <Các tệp đã kiểm tra>
- **Kết luận tổng quan:** Đạt / Cần sửa P1 / Cần đồng bộ P2

## A. Lỗi P1 (Bắt buộc sửa ngay)
| # | Vị trí (Tệp:Dòng) | Mô tả lỗi đã kiểm chứng | Phương án sửa |

## B. Hạng mục P2 (Cấu trúc & Đồng bộ đa lớp)
| # | Vị trí | Vấn đề | Hành động đồng bộ |

## C. Hạng mục P3 (Văn phong & Hình thức)
- ...

## D. Phần đã kiểm chứng đạt (Không cần sửa lại)
- ...
```
