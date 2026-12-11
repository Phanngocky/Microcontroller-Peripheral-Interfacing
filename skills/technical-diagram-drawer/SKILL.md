---
name: technical-diagram-drawer
description: >-
  Vẽ sơ đồ kỹ thuật, sơ đồ khối kiến trúc, giản đồ định thời/dạng sóng, luồng xử lý dữ liệu/ML và bảng so sánh chất lượng xuất bản (2x supersampled Pillow PNG, 1560 px, không tiêu đề đầu hình trong giáo trình) theo đúng chuẩn cỡ chữ lớn ngang văn bản, dây nối vuông góc 90 độ, bảng màu ngữ nghĩa thống nhất và quy trình kiểm duyệt trực quan bắt buộc. Kích hoạt skill này bất cứ khi nào người dùng yêu cầu vẽ mới, vẽ lại, phóng to chữ hoặc chỉnh sửa hình minh họa cho giáo trình, bài lab, báo cáo kỹ thuật hoặc slide bài giảng (STM32/Nhúng, Verilog/FPGA, Python/Dữ liệu/ML).
---

# Technical Diagram Drawer — Quy chuẩn Vẽ Hình Kỹ thuật 2x Pillow

Skill này đóng gói toàn bộ tiêu chuẩn đồ họa đã kiểm chứng qua các dự án giáo trình **STM32/Nhúng**, **Verilog/FPGA** và **Python Ứng dụng & Dữ liệu**, gồm thư viện vẽ 2x supersampling ([`scripts/fig_kit.py`](./scripts/fig_kit.py)), công cụ kiểm tra tự động ([`scripts/verify_diagram.py`](./scripts/verify_diagram.py)) và mẫu chuẩn ([`examples/sample_block_diagram.py`](./examples/sample_block_diagram.py)).

---

## 1. Quy chuẩn Kỹ thuật Bắt buộc

### 1.1. Động cơ vẽ & Độ phân giải
- **Bắt buộc dùng Python Pillow (`PIL`)** qua [`scripts/fig_kit.py`](./scripts/fig_kit.py) với hệ số khử răng cưa **`S = 2`** (vẽ ở kích thước 2x rồi thu nhỏ bằng `Image.LANCZOS`, lưu PNG ở `dpi=(200, 200)`).
- **Phân định ranh giới với Matplotlib:**
  - **Cấm dùng Matplotlib** cho sơ đồ khối, sơ đồ mạch, máy trạng thái (FSM), bảng đối chiếu, luồng xử lý dữ liệu/ML hoặc giản đồ kiến trúc.
  - **Chỉ dùng Matplotlib** cho biểu đồ số liệu thực nghiệm (Line, Scatter, Bar, Histogram, đường ngưỡng đo lường).
- **Chiều rộng chuẩn:** **`1560 px`** (tương ứng đúng tỷ lệ Retina 2x khi nhúng Markdown với `width="780"`, đồng thời sắc nét trên slide 16:9).
- **Chiều cao khuyến nghị:** **`700 – 960 px`** (bố cục 2 tầng ngang gọn chuẩn `740 – 780 px`; chỉ vượt `1000 px` khi sơ đồ có 3 tầng dọc trở lên).

### 1.2. Quy tắc Không lặp tiêu đề trong hình giáo trình (Bắt buộc)
- **Hình giáo trình / bài Lab / báo cáo (mặc định):** Vì mỗi hình nhúng đã có dòng chú thích `Hình X.Y: ...` ở ngay bên dưới, **tuyệt đối KHÔNG vẽ banner tiêu đề (dòng tên hình) ở trên cùng bên trong hình**. Thay vào đó, luôn vẽ khung viền ngoài gọn (`C_FRAME`) với lề đều nhau (`32–42 px`):
  ```python
  c.rrect(12, 12, c.w - 12, c.h - 12, 14, fill=C_WHITE, outline=C_FRAME, width=2.5)
  ```
- **Slide trình chiếu độc lập không có chú thích dưới:** Chỉ khi đó mới được dùng `c.banner(...)` và chạy kiểm định kèm cờ `--allow-banner`.

### 1.3. Thang Cỡ chữ & Chống tràn viền (`canvas 1560 px`)
Vì hình `1560 px` hiển thị ở `width="780"` (tỷ lệ 2:1), cỡ chữ trên canvas phải đủ lớn để đọc ngang chữ văn bản mà không cần phóng to:

| Thành phần trong hình | Font chuẩn (`C:\Windows\Fonts`) | Cỡ chữ chuẩn | Ghi chú |
| :--- | :--- | :---: | :--- |
| **Tiêu đề Card / Khối lớn** | `segoeuib.ttf` | **25 – 28 px** | Đậm, tương phản cao |
| **Tiêu đề phụ / Nhãn nhóm** | `segoeuib.ttf` | **22 – 24 px** | Gọn trong thanh tiêu đề |
| **Nội dung thân / Gạch đầu dòng** | `segoeui.ttf` | **22 – 24 px** | **Cấm nhỏ hơn 21 px** |
| **Mã nguồn / Tín hiệu / Thanh ghi** | `consolab.ttf` / `consola.ttf` | **21 – 23 px** | Đơn cách cho code, bus, thanh ghi (`GPIOx->MODER`, `i_clk`, `df.groupby()`) |
| **Nhãn trên dây / Dạng sóng** | `segoeuib.ttf` / `consolab.ttf` | **21 – 22 px** | Ngắn gọn (1–2 từ), không đè đường dây hoặc mép thẻ |
| **Banner (chỉ dùng cho Slide)** | `segoeuib.ttf` / `segoeui.ttf` | **34–38 / 22–24 px** | Chỉ dùng khi có `--allow-banner` |

- **Giới hạn độ dài dòng chống tràn thẻ (bề rộng `1560 px`):**
  - Thẻ 2 cột (`~710 px`): tối đa `~54–58` ký tự/dòng (`segoeui 19 px`) hoặc `~48–52` ký tự (`consolab 18 px`).
  - Thẻ 3 cột (`~465 px`): tối đa `~36–40` ký tự/dòng.
  - Thẻ 4 cột (`~324 px`): tối đa `~24–27` ký tự/dòng; nhãn trên mũi tên giữa 2 thẻ (khe `~55–61 px`) tối đa `4–6` ký tự.
  - Khi nghi ngờ sát mép, kiểm tra trước bằng `w, h = c.text_size(txt, font)`.
- **Ký tự cấm (thiếu glyph trong `segoeuib.ttf`):** Tuyệt đối **KHÔNG** dùng `⇒`, `⇐`, `⇔` (hiện ô vuông `□`). Luôn thay bằng `→`, `←`, `↔`, `≥`, `≤`, `≠`, `×`, `−`, `·`, `•`.

### 1.4. Quy tắc Bố cục & Đi dây Vuông góc (Orthogonal Wiring)
1. **100% dây nối vuông góc 90° (Manhattan routing):** Chỉ dùng `arrow_h`, `arrow_v`, `dashed_h`, `dashed_v`, `line` ngang/dọc hoặc `ortho_arrow`. Cấm dây chéo cắt ngang hộp chữ.
2. **Nút chia nhánh tường minh:** Điểm rẽ nhánh (fan-out) mạch số/nhúng đánh dấu bằng `c.dot(x, y, 6.5, color)`.
3. **Khoảng thở chuẩn:** Lề trong thẻ tối thiểu `14–20 px`; khe giữa các thẻ tối thiểu `24–36 px`; khoảng cách giữa đường mũi tên và chữ nhãn tối thiểu `10–14 px`.

### 1.5. Bảng màu Ngữ nghĩa Thống nhất (`fig_kit.py`)
- **Navy / Slate (`C_NAVY`, `C_NAVY_DARK`, `C_SLATE_*`, `C_FRAME`):** Khung tổng, hộp điều phối (`main()`), khối nền trung tính.
- **Blue (`C_BLUE_*`):** Đường dữ liệu chính, Flip-Flop, tầng đồng bộ, điều kiện Setup, bước đầu vào / đọc dữ liệu.
- **Teal (`C_TEAL_*`):** Ngõ ra sạch, miền clock đích, tầng chuyển đổi / chuẩn hóa (`StandardScaler`), tổng hợp RTL chuẩn.
- **Green (`C_GREEN_*`, `C_GREEN_DK`):** Mẫu thiết kế đúng / PASS / Clock Enable / `return` / xuất báo cáo / giải pháp tối ưu.
- **Amber / Orange (`C_AMBER_*`, `C_ORANGE_*`):** Mạch tổ hợp, tín hiệu điều khiển, miền clock nguồn, tầng kiểm định cấu trúc / chia tập Train-Test.
- **Red (`C_RED_*`):** Phản mẫu (anti-pattern), lỗi Hold, cảnh báo CDC, `KeyError` / `print()` thay `return`, rò rỉ dữ liệu (Leakage).
- **Purple (`C_PURPLE_*`):** Cây xung nhịp (Clock Tree), nâng cấp SystemVerilog, chú thích chuyên sâu.

### 1.6. Văn phong Học thuật & Từ cấm
- Mọi chữ trong hình phải ngắn gọn, chuẩn kỹ thuật, không dùng đại từ/cụm từ cấm:
  `chúng ta`, `bạn`, `sinh viên`, `chúng tôi`, `cạm bẫy`, `bẫy`, `mẹo`, `soi`, `hãy nhớ`, `hãy hình dung`, `ống nước`, `vòi cứng`, `bồn chứa`, `ruột`, `xưởng lắp ráp`, `kho thanh ghi`, `quy tắc vàng`, `then chốt`, `triệt tiêu hoàn toàn`.
- Tên tín hiệu, thanh ghi, công thức, tham số hàm và số liệu trên hình phải **khớp 100%** với mã nguồn và văn bản lý thuyết (STM32/C, Verilog/RTL, Python/NumPy/Pandas/Sklearn).

---

## 2. Tra cứu nhanh API `fig_kit.py` (Tránh sai tham số)

```python
c = Canvas(1560, 760)                                  # Thuộc tính kích thước: c.w, c.h (chữ thường!)
c.rrect(12, 12, c.w - 12, c.h - 12, 14, fill=C_WHITE, outline=C_FRAME, width=2.5)
c.card(x1, y1, x2, y2, hdr_h, title, f_hdr, bg, hd, bd, txt_c)
c.arrow_h(x1, x2, y, color, lw=4.0, head=12, hw=7)     # Dùng lw= (không dùng width=)
c.arrow_v(x, y1, y2, color, lw=3.5, head=12, hw=7)     # Dùng lw= (không dùng width=)
c.line([(x1, y1), (x2, y2)], color, lw=3.5)            # Nhận danh sách điểm [(x1,y1), (x2,y2)]
c.text_c(cx, cy, text, font, color, line_gap=10)       # Căn giữa theo (cx, cy)
c.text_l(x, cy, text, font, color, line_gap=12)        # Căn trái, căn giữa dọc tại cy
c.save(OUT_DIR, "figXX_YY_ten_hinh.png")               # Truyền (thư_mục, tên_tệp)
```

---

## 3. Quy trình Thực thi 5 Bước (Bắt buộc)

1. **Lập lưới tọa độ trước khi viết mã:** Chọn `1560 × H` (`700–960 px`), chia tọa độ `[x1, y1, x2, y2]` và kiểm soát độ dài dòng.
2. **Viết kịch bản vẽ dùng `fig_kit.py`:** Lưu kịch bản tạm vào `scratch/`, thêm `scripts/` vào `sys.path` rồi `from fig_kit import *`.
3. **Sinh ảnh PNG và chạy kiểm định tự động:**
   ```powershell
   python "<path_to_draw_script.py>"
   python "C:\Users\ngock\.gemini\config\skills\technical-diagram-drawer\scripts\verify_diagram.py" "<path_to_draw_script.py>" "<path_to_output.png>"
   ```
   *(Thêm `--allow-banner` nếu vẽ trang slide độc lập có tiêu đề trên cùng).*
4. **Kiểm duyệt trực quan bằng `read_file` (BẮT BUỘC 100%):**
   Mở trực tiếp từng tệp `.png` vừa tạo bằng `read_file` và kiểm tra 5 tiêu chí:
   - Cỡ chữ lớn, rõ ràng ngang văn bản; không có banner thừa trên cùng đối với hình giáo trình.
   - Không có dòng nào chạm/tràn mép thẻ hoặc hiện ô vuông `□`.
   - Dây nối vuông góc 90°, nhãn mũi tên không đè nét hay mép hộp.
   - Bố cục cân đối, lề trên/dưới hài hòa.
   - Nội dung kỹ thuật khớp 100% với tài liệu và mã nguồn.
5. **Nhúng vào tài liệu Markdown chuẩn:**
   ```html
   <p align="center"><img src="../assets/chXX/figXX_YY_ten_hinh.png" alt="Mô tả ngắn gọn chuẩn kỹ thuật" width="780"/></p>
   <p align="center"><em>Hình X.Y: Chú thích hình đầy đủ và khớp nội dung.</em></p>
   ```
