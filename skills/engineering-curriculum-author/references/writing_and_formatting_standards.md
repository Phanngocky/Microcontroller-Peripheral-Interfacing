# Chuẩn Văn phong, Trình bày & Đồ họa Giáo trình Đại học

Tài liệu này quy định các tiêu chuẩn biên tập ngôn ngữ, định dạng Markdown/LaTeX và đồ họa kỹ thuật đúc kết từ các đợt hiệu đính giáo trình **STM32F407** và **Verilog HDL**.

---

## 1. Văn phong & Ngôn ngữ Sách giáo khoa

### 1.1. Tông giọng & Đại từ xưng hô
- **Tông giọng:** Chân thật, khúc chiết, gọn gàng, chính xác khoa học; không viết hoa mỹ, bóng bẩy hay mang văn phong blog/YouTube.
- **Xưng hô trong phần trình bày lý thuyết & hướng dẫn:**
  - Ưu tiên câu vô nhân xưng, bị động hoặc dùng đại từ **`ta`** (ví dụ: *"Ta cấu hình thanh ghi..."*, *"Ta xét mạch..."*).
  - **Cấm dùng:** `chúng ta`, `bạn`, `chúng tôi` trong thân bài giảng.
  - Chỉ dùng từ `sinh viên` ở các khung đặc tả quản lý đào tạo (Mục tiêu đầu ra, Yêu cầu nộp bài, Rubric đánh giá).
  - Luôn dùng **`người lập trình`** (không dùng *"lập trình viên"* hay *"lập trình viên kỹ thuật"*).

### 1.2. Danh sách Từ ngữ & Ẩn dụ Cấm
Tuyệt đối loại bỏ các cụm từ mang tính khẩu ngữ, phóng đại hoặc ẩn dụ sai bản chất kỹ thuật:
- **Từ khẩu ngữ / không chuẩn giáo trình:** `cạm bẫy`, `bẫy`, `mẹo`, `soi`, `hãy nhớ`, `hãy hình dung`, `quy tắc vàng`, `then chốt`, `siêu tốc`, `thần thánh`.
- **Ẩn dụ dân dã thay thế sai khái niệm kỹ thuật:** `ống nước`, `vòi cứng`, `bồn chứa`, `ruột`, `xưởng lắp ráp`, `kho thanh ghi`, `người gác cổng`. Luôn giải thích trực tiếp bằng bản chất vật lý/điện tử (ví dụ: quy tắc kết nối cổng `input/output/inout` theo nguồn lái `wire`/`reg`, thay vì ví như *"ống nước một chiều"*).
- **Khẳng định tuyệt đối thiếu căn cứ:** `triệt tiêu hoàn toàn`, `ổn định tuyệt đối`, `không bao giờ xảy ra lỗi`, `thay thế hoàn toàn`, `tối ưu tuyệt đối`.
  - Thay bằng diễn đạt khoa học có điều kiện: *"loại bỏ nguy cơ..."*, *"giảm xác suất xuống mức cho phép với điều kiện..."*, *"đánh đổi giữa diện tích và độ trễ..."*.

### 1.3. Thuật ngữ Chuyên ngành & Từ viết tắt
- Được phép giữ nguyên thuật ngữ tiếng Anh chuyên ngành hoặc chữ viết tắt (`FSM`, `CDC`, `STA`, `ADC`, `PWM`, `MAE`, `ROI`, `Tensor`), nhưng **bắt buộc giải thích nghĩa tiếng Việt và dạng đầy đủ ngay lần xuất hiện đầu tiên** (ví dụ: *"Phân tích định thời tĩnh (Static Timing Analysis — STA)"*).
- Thống nhất 100% tên tín hiệu, tên biến, tên thanh ghi, độ rộng bit giữa **Văn bản ↔ Mã nguồn ↔ Hình vẽ ↔ Bảng ↔ Slide**.

---

## 2. Quy chuẩn Trình bày Bảng, Ví dụ, Công thức & Sơ đồ

### 2.1. Đặt tên Ví dụ & Đề mục
- Đặt tên ví dụ theo đúng chuẩn: **`Ví dụ X.Y: <Tóm tắt yêu cầu/bài toán cụ thể>`** (ví dụ: `Ví dụ 3.2: Chuyển đổi mã nhị phân sang mã Gray 4 bit`). Không đặt tên theo kiểu mô tả công cụ chung chung (*"Kiểm chứng mảng 2 chiều trên ModelSim"*).
- Độ dài mục cấp 2 nên kiểm soát trong khoảng **600 – 1.500 từ** (chưa tính mã). Nếu một mục lớn vượt quá ~1.700–2.000 từ, cần **tách chọn lọc** thành các tiểu mục rõ ràng (dùng một bài toán "trục" xuyên suốt và bảng đối chiếu ở cuối mục).
- Đầu mỗi chương lý thuyết cần có:
  1. **Mục tiêu chương** (2–4 mục tiêu kiểm tra được, bám CLOs).
  2. **Hộp Thời lượng dự kiến** (`X giờ lên lớp / Y giờ tự học`).
- Cuối mỗi chương lý thuyết có: **Tóm tắt chương**, **Bảng Kế thừa IP / Kỹ năng**, **Câu hỏi ôn tập**, và **Bài tập thực hành phân mức**.

### 2.2. Căn lề Bảng Markdown
- Các cột chứa **câu văn dài hoặc giải thích**: bắt buộc căn trái (`:---`) hoặc dàn đều; **không căn giữa (`:-:`)**.
- Chỉ căn giữa (`:-:`) cho các cột ngắn như `STT`, `Mã`, `Bit`, `Mức độ`, `Giờ`, giá trị số đơn giản.

### 2.3. Công thức LaTeX & Sơ đồ Mermaid (Chống lỗi hiển thị)
- Kiểm tra ký tự đặc biệt trong công thức inline: không để ký tự `&`, `_` không escape làm gãy bộ render Markdown/KaTeX; tách các biểu thức nhiều thành phần ra khối `$$ ... $$` trên dòng riêng.
- Trong Mermaid:
  - Luôn đặt nhãn nút có dấu ngoặc đơn/ngoặc vuông/ký tự đặc biệt trong ngoặc kép: `A["Bộ đếm (Counter 8-bit)"]`.
  - Không để dòng ngăn cách `---` hoặc thẻ đóng ```` ``` ```` dính liền vào mã Mermaid.
- **Ký tự Unicode cấm trong hình/bảng dùng font Windows (`Segoe UI`):** Không dùng `⇒`, `⇐`, `⇔` (gây lỗi ô vuông `□`); luôn dùng `→`, `←`, `↔`, `≥`, `≤`, `≠`, `×`, `−`, `·`, `•`.

### 2.4. Tiêu chuẩn Hình vẽ Minh họa
- Mọi sơ đồ khối, kiến trúc bus, bản đồ thanh ghi, giản đồ định thời, FSM, datapath/controlpath, bảng so sánh trực quan đều phải vẽ bằng skill **`technical-diagram-drawer`** (Pillow 2x `1560 px`, nhúng Markdown `width="780"`).
- **Quy tắc thẩm mỹ & đồng bộ:**
  - Chữ trong hình phải đủ lớn ngang chữ văn bản khi trình chiếu hoặc xem ở `width="780"` (tối thiểu `20–24 px` cho nội dung trên canvas `1560 px`).
  - Các khối chữ nhật cùng vai trò/cùng tầng (ví dụ: 3 khung nối cổng `input`, `output`, `inout`, hoặc các tầng pipeline) phải **đồng bộ chiều rộng và chiều cao**.
  - **Không cắt dán hình có đóng dấu chìm (watermark)** hoặc ảnh độ phân giải thấp từ tài liệu hãng; vẽ lại thống nhất theo bảng màu ngữ nghĩa của giáo trình.
  - Mọi hình vẽ sau khi sinh phải được mở kiểm duyệt trực quan bằng `read_file`.

---

## 3. Tách biệt Học liệu Sinh viên và Giảng viên
- Tài liệu phát cho sinh viên chỉ chứa: Lý thuyết, Ví dụ minh họa có kiểm soát, Đề bài thực hành, Dữ liệu đầu vào, Starter Code và Rubric.
- **Mã lời giải hoàn thiện** (`06_Solution_Code.*`, `INSTRUCTOR_SOLUTIONS/`, đáp án ngân hàng câu hỏi) phải đặt ở **thư mục/tệp riêng biệt** để sinh viên không tiếp cận trực tiếp khi đọc giáo trình.


---

## 7. Nguyên tắc Chuyển giao mềm tại các Bước nhảy Tư duy (Chọn lọc, không máy móc)

- **Khi nào áp dụng:** Chỉ chèn phần chuyển giao mềm ở những vị trí người học thực sự chuyển từ một mô hình/cấu trúc quen thuộc sang mô hình mới dễ gây đứt gãy nhận thức (ví dụ: biến đơn → bản ghi chuỗi tách trường; tệp `TXT` đơn trường → tệp `CSV` nhiều trường; nhiều `List` song song → `Dictionary`; vòng lặp `for + if` → `NumPy Boolean Mask`; nhiều mảng `NumPy` song song → `Pandas DataFrame`; lập trình quy tắc cứng → Học máy có giám sát; hoặc trong phần cứng: Polling → Interrupt → DMA; mạch tổ hợp → mạch tuần tự).
- **Cấu trúc chuẩn của một tiểu mục chuyển giao mềm (mẫu chuẩn mục `4.7.1`):**
  1. Đặt thành một tiểu mục có số hiệu rõ ràng (`### X.Y.1. Bước chuyển từ [mô hình cũ] sang [mô hình mới]`).
  2. Mở đầu 2–3 câu chỉ rõ **điểm chung giữ nguyên** từ bài trước và **phần mở rộng duy nhất** ở bài mới.
  3. Lập **bảng đối chiếu 4–5 tiêu chí** (hình dạng/cấu trúc, thao tác, rủi ro lỗi mới, tình huống sử dụng).
  4. Đặt **cặp đoạn mã đối sánh song song** (`# 1. Cách cũ` vs `# 2. Cách mới`) trên cùng một bài toán kỹ thuật, khép lại bằng 1 câu đúc kết mạch kế thừa.
- **Chống máy móc:** Chỉ áp dụng tại những bước nhảy mô hình thực sự lớn (1–2 vị trí/chương khi có sự thay đổi cấu trúc/tư duy), không lặp vào mọi tiểu mục nhỏ.
