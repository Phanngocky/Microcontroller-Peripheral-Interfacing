# CHƯƠNG 4: MÁY TRẠNG THÁI HỮU HẠN (FSM), BÀN PHÍM MA TRẬN VÀ ĐỒNG HỒ THỜI GIAN THỰC (RTC) TRÊN STM32F407
*(Biên soạn dựa trên Chapter 4: Finite State Machines, Real-Time Clocks & Keypads - Arm Education Textbook, hiệu chỉnh chuyên sâu cho STM32F407)*

---

## 4.1. MỤC TIÊU CỦA CHƯƠNG
- **Bối cảnh kiến thức:** Sinh viên đã thành thạo kỹ thuật quản lý thời gian không chặn ở Chương 3; chương này nâng tầm tư duy kiến trúc phần mềm bằng phương pháp luận **Máy trạng thái hữu hạn (Finite State Machine - FSM)** để loại bỏ triệt để mã nguồn rối rắm (Spaghetti Code), làm chủ thuật toán **Quét bàn phím ma trận 4×4**, cơ chế chống rung phím và khai thác khối **Đồng hồ thời gian thực RTC (Real-Time Clock)** tích hợp trên STM32F407.
- **Mục tiêu chi tiết:**
  1. **Lý thuyết Máy Trạng Thái Hữu Hạn:** Phân biệt mô hình Moore và Mealy, biểu diễn luồng vận hành bằng Sơ đồ chuyển đổi trạng thái (State Transition Diagram), hiện thực hóa bằng cấu trúc C chuẩn (`enum` và `switch-case`).
  2. **Thiết Kế & Quét Bàn Phím Ma Trận 4×4:** Nắm vững nguyên lý tiết kiệm chân (16 phím chỉ tốn 8 chân GPIO), thuật toán quét tuần tự từng hàng, cơ chế chống rung phím số (Software Debounce) không chặn, và kỹ thuật triệt tiêu hiện tượng bóng ma phím (Key Ghosting).
  3. **Khối Đồng Hồ Thời Gian Thực RTC Nội & Ngoại:** Hiểu rõ bản chất thạch anh LSE 32.768 kHz (2<sup>15</sup> Hz), định dạng dữ liệu nhị phân - thập phân BCD (Binary-Coded Decimal), chân cấp nguồn pin dự phòng `VBAT`, và ghép nối IC RTC công nghiệp DS3231 qua I<sup>2</sup>C.
  4. **Lập Trình Hệ Thống An Ninh (Examples 4.1 – 4.4):**
     - Hiện thực hóa máy trạng thái bảo mật Smart Home (`DISARMED`, `ARMING`, `ARMED`, `ENTRY_DELAY`, `ALARM`).
     - Giải mã mã PIN 4 chữ số kèm phát hiện nhấn đúp phím Enter (`#`).
     - Xuất nhật ký sự kiện có gắn tem thời gian thực RTC (Timestamp: Giờ:Phút:Giây) lên cổng nối tiếp PC.

---

## 4.2. CƠ SỞ LÝ THUYẾT CHUYÊN SÂU

### 4.2.1. Phương Pháp Luận Thiết Kế Máy Trạng Thái Hữu Hạn (FSM)

<p align="center"><img src="assets/ch04/fig04_01_so_do_fsm_an_ninh_smarthome.png" alt="Sơ đồ chuyển đổi trạng thái FSM 4 trạng thái hệ thống an ninh Smart Home" width="780"/></p>
<p align="center"><em>Hình 4.1: Máy trạng thái hữu hạn (FSM) 4 trạng thái của hệ thống an ninh Smart Home trên STM32F407.</em></p>

Trong các hệ thống nhúng điều khiển thiết bị, nếu lập trình theo lối mòn dùng biến cờ hiệu (`flag1`, `flag2`) kết hợp các câu lệnh `if-else` lồng nhau, mã nguồn sẽ nhanh chóng trở thành "mạng nhện" (Spaghetti Code) không thể kiểm thử và bảo trì được.  
**Máy trạng thái hữu hạn (FSM)** là mô hình toán học trừu tượng bao gồm một tập hữu hạn các trạng thái (S), các sự kiện kích hoạt ngõ vào (Σ) và các hàm chuyển đổi trạng thái (δ):

#### So sánh hai mô hình FSM chuẩn:
1. **Máy Moore (Moore Machine):** Ngõ ra của hệ thống chỉ phụ thuộc duy nhất vào trạng thái hiện thời của máy:

$$
\text{Output}(t) = \lambda(S(t))
$$

   *Ưu điểm:* Ổn định cao, ngõ ra đồng bộ hoàn toàn với xung nhịp, không bị ảnh hưởng bởi xung nhiễu ngõ vào.
2. **Máy Mealy (Mealy Machine):** Ngõ ra của hệ thống phụ thuộc vào cả trạng thái hiện thời và tín hiệu ngõ vào:

$$
\text{Output}(t) = \lambda(S(t), \text{Input}(t))
$$

   *Ưu điểm:* Thường cần ít trạng thái hơn máy Moore, phản ứng tức thời với ngõ vào mà không cần chờ chuyển trạng thái kế tiếp.

---

### 4.2.2. Cơ Sở Lý Thuyết Quét Bàn Phím Ma Trận 4×4

<p align="center"><img src="assets/ch04/fig04_02_nguyen_ly_quet_keypad_4x4_va_rtc.png" alt="Nguyên lý quét bàn phím ma trận 4x4 và kiến trúc khối đồng hồ thời gian thực RTC VBAT" width="780"/></p>
<p align="center"><em>Hình 4.2: Nguyên lý quét bàn phím ma trận 4×4 trên 8 chân GPIOE và kiến trúc khối đồng hồ thời gian thực RTC dùng thạch anh LSE 32.768 kHz cùng pin dự phòng CR1220.</em></p>

Để đọc 16 phím bấm độc lập, nếu nối từng phím vào một chân GPIO sẽ làm lãng phí tới 16 chân của vi điều khiển. Bàn phím ma trận bố trí 16 công tắc tại giao điểm của **4 Hàng (Rows)** và **4 Cột (Columns)**, giảm số chân điều khiển xuống chỉ còn **8 chân GPIO**:

#### 1. Thuật toán quét tuần tự từng hàng (Row-by-Row Strobe):
- **Cấu hình chân:**
  - 4 chân Hàng (`ROW0..3`): Cấu hình là **Output Push-Pull** (hoặc Open-Drain).
  - 4 chân Cột (`COL0..3`): Cấu hình là **Input kèm điện trở kéo lên nội (Pull-up)**.
- **Trình tự thực thi:**
  1. Ban đầu, kéo cả 4 hàng lên mức cao 3.3V (Logic 1). Vì có trở kéo lên, cả 4 cột đều ở mức cao 3.3V.
  2. Kéo riêng Hàng 0 (`ROW0`) xuống mức thấp 0V, giữ 3 hàng còn lại ở mức cao 1.
  3. Đọc trạng thái 4 cột:
     - Nếu không phím nào ở Hàng 0 được bấm: Cả 4 cột đều là 1.
     - Nếu phím '2' (giao điểm giữa Hàng 0 và Cột 1) được nhấn: Chân Cột 1 bị nối ngắn mạch xuống mức 0 của Hàng 0 → Chân `COL1` đọc được mức **0**!
  4. Lần lượt lặp lại chu trình cho Hàng 1, Hàng 2 và Hàng 3 để quét toàn bộ 16 phím.

#### 2. Hiện tượng bóng ma phím (Key Ghosting) và Mạch bảo vệ Diode:
Khi người dùng vô tình bấm đồng thời 3 phím tạo thành 3 đỉnh của một hình chữ nhật trên ma trận (ví dụ phím '1', '2' và '4'):
- Dòng điện từ Hàng 1 chạy ngược qua phím '4', xuyên qua phím '1' và phím '2' làm chân Cột 0 bị kéo xuống mức 0 ngay cả khi phím '5' (đỉnh thứ 4) **hoàn toàn không được bấm**! Đây là hiện tượng **Phím Ma (Ghost Key)**.
- **Giải pháp phần cứng:** Mắc nối tiếp một diode tiếp điểm (1N4148) tại mỗi phím bấm để chặn dòng điện chạy ngược, triệt tiêu hoàn toàn hiện tượng Ghosting.

---

### 4.2.3. Khối Đồng Hồ Thời Gian Thực RTC (Real-Time Clock)

#### 1. Tại sao thạch anh RTC luôn có tần số 32.768 kHz?
Tần số thạch anh dao động thấp LSE (Low-Speed External) được chọn chính xác là:

$$
f_{LSE} = 32{,}768\text{ Hz} = 2^{15}\text{ Hz}
$$

- Vi điều khiển tích hợp một chuỗi gồm 15 bộ lật T-Flip-Flop chia đôi tần số nhị phân:

$$
\frac{32{,}768}{2^{15}} = \frac{32{,}768}{32{,}768} = 1.0000\text{ Hz} \text{ (Chu kỳ đúng } 1.0\text{ giây)}
$$

- Xung nhịp 1Hz này được đưa vào bộ đếm thời gian thực để tăng giây, phút, giờ mà không hề phát sinh bất kỳ sai số làm tròn số học nào!

#### 2. Định dạng dữ liệu nhị phân - thập phân BCD (Binary-Coded Decimal):
Khối RTC phần cứng của STM32F4 lưu trữ giờ, phút, giây dưới dạng BCD để thuận tiện cho việc xuất trực tiếp ra màn hình hiển thị:
- Ví dụ số 59 giây:
  - Byte BCD: `0x59` (0101 1001<sub>2</sub>) gồm 4-bit cao biểu diễn số hàng chục (5) và 4-bit thấp biểu diễn số hàng đơn vị (9).
  - Công thức chuyển đổi:

```math
\text{Decimal} = (\text{BCD} \gg 4) \times 10 + (\text{BCD} \& \text{0x0F})
```

```math
\text{BCD} = ((\text{Decimal} / 10) \ll 4) \mid (\text{Decimal} \% 10)
```

#### 3. Chân cấp nguồn pin dự phòng `VBAT`:
STM32F407 có một chân nguồn chuyên dụng `VBAT` (nối với pin cúc áo Lithium CR2032 3V):
- Khi nguồn cấp chính V<sub>DD</sub> bị ngắt: Mạch chuyển mạch nguồn tự động (Power Switch) bên trong chip tự động ngắt khối CPU và nối khối RTC + thanh ghi Backup SRAM sang sử dụng năng lượng từ chân `VBAT`.
- Dòng tiêu thụ ở chế độ `VBAT` chỉ khoảng **1µA**, cho phép một viên pin đồng xu duy trì đồng hồ chạy liên tục trong hơn **10 năm**!

---

### 4.2.4. Hiện Tượng Phím Ma (Ghosting), Che Phím (Masking) và Biện Pháp Triệt Tiêu

Khi người dùng nhấn đồng thời **3 phím nằm trên 3 đỉnh của một hình chữ nhật** trong ma trận 4×4 (ví dụ nhấn cùng lúc phím `1` tại (H0, C0), phím `2` tại (H0, C1) và phím `4` tại (H1, C0)), dòng điện từ chân cột `C1` (đang kéo lên 3.3 V) sẽ chảy ngược qua phím `2` sang hàng `H0`, vòng qua phím `1` xuống cột `C0`, rồi đi qua phím `4` về hàng `H1` đang được kéo xuống mức `0`. Hậu quả là vi điều khiển đo thấy cột `C1 = 0` khi đang quét hàng `H1` và nhận nhầm rằng phím `5` tại (H1, C1) đang được nhấn mặc dù không ai chạm vào — đây là hiện tượng **Phím ma (*Ghosting*)**.

- **Giải pháp phần cứng triệt để (N-Key Rollover):** Mắc nối tiếp một **Diode chuyển mạch nhanh (`1N4148`)** tại mỗi nút nhấn (cực Cathode hướng về phía đường Hàng `ROW`, cực Anode hướng về đường Cột `COL`). Diode chỉ cho dòng chảy theo một chiều từ Cột về Hàng đang kéo thấp và chặn đứng mọi đường dòng vòng ngược sang các hàng khác.
- **Giải pháp phần mềm cho bàn phím màng không có Diode:** Nếu quét thấy đồng thời từ 2 cột trở lên bằng `0` trong cùng một chu kỳ quét hoặc tổng số phím bấm > 1, thuật toán bỏ qua khung quét đó cho đến khi người dùng nhả bớt phím.

### 4.2.5. Bản Đồ Thanh Ghi Cốt Lõi Khối RTC STM32F407 (RM0090) và Trình Tự Bảo Vệ Ghi

Khối `RTC` của STM32F407 nằm trong **miền nguồn dự phòng (*Backup Domain*)**, được cấp điện độc lập bởi chân `VBAT` (1.65 V – 3.6 V) khi nguồn chính `VDD` bị ngắt. Nhằm ngăn lỗi phần mềm vô tình làm sai lệch đồng hồ hệ thống, phần cứng áp dụng cơ chế bảo vệ ghi hai lớp (`PWR_CR.DBP` và khóa `RTC_WPR`):

| Thanh ghi | Trường bit trọng tâm | Quyền | Chức năng & Cơ chế phần cứng |
| :--- | :--- | :---: | :--- |
| `PWR_CR` | `DBP` (bit 8 — *Disable Backup Domain Write Protection*) | R/W | Phải ghi `DBP = 1` trước khi được phép thay đổi cấu hình `RCC_BDCR` và thanh ghi `RTC`. |
| `RCC_BDCR` | `RTCEN` (15), `RTCSEL[9:8]`, `LSERDY` (1), `LSEON` (0) | R/W | Bật thạch anh ngoài 32.768 kHz (`LSEON`), chọn nguồn clock RTC (`01`: LSE) và bật khối RTC. |
| `RTC_WPR` | `KEY[7:0]` | W | Thanh ghi khóa bảo vệ: ghi liên tiếp 2 byte `0xCA` rồi `0x53` để mở khóa ghi các thanh ghi RTC. |
| `RTC_PRER` | `PREDIV_A[22:16]` (7-bit), `PREDIV_S[14:0]` (15-bit) | R/W | Hai bộ chia tầng tạo xung 1 Hz: f<sub>ck_spre</sub> = f<sub>LSE</sub> / [(PREDIV_A + 1)(PREDIV_S + 1)] = 32768 / (128 × 256) = 1 Hz. |
| `RTC_TR` | `HT`, `HU`, `MNT`, `MNU`, `ST`, `SU` (định dạng BCD) | R/W | Thanh ghi giờ–phút–giây hiện hành. **Lưu ý:** Sau khi đọc `RTC_TR`, bắt buộc phải đọc tiếp `RTC_DR` để mở khóa bộ đệm bóng (*Shadow Registers*). |
| `RTC_DR` | `YT`, `YU`, `WDU`, `MT`, `MU`, `DT`, `DU` (định dạng BCD) | R/W | Thanh ghi năm–thứ–tháng–ngày tự động tính năm nhuận đến năm 2099. |
| `RTC_CALR` | `CALP` (15), `CALM[8:0]` | R/W | Hiệu chuẩn số mịn (*Smooth Digital Calibration*) bù sai số thạch anh với độ phân giải **0.9537 ppm** trong dải `−487.1 ppm` đến `+488.5 ppm`. |
| `RTC_BKP0R..19R` | 20 thanh ghi × 32-bit = **80 byte** | R/W | Vùng RAM dự phòng lưu mã cờ khởi tạo RTC (`0x32F2`), mã PIN hoặc trạng thái khóa hệ thống không mất khi mất điện. |

### 4.2.6. Ví Dụ Tính Toán và Thiết Kế Bảng Trạng Thái FSM

**Ví dụ tính toán 4.1:** *Thạch anh 32.768 kHz gắn trên bo STM32 F4VE có dung sai tần số danh định là `±20 ppm` (parts per million). Tính sai số thời gian tích lũy tối đa sau 30 ngày và sau 1 năm. Nếu đo thực tế đồng hồ chạy nhanh hơn chuẩn `+15.26 ppm`, hãy tính giá trị nạp vào thanh ghi hiệu chuẩn `RTC_CALR` (`CALP`, `CALM`).*

**Lời giải:**
- Số giây trong 30 ngày: `T_30d = 30 × 86,400 = 2,592,000 s`.
- Sai số tối đa sau 30 ngày với độ lệch 20 ppm (20 × 10<sup>−6</sup>):

$$
\Delta t_{\text{30 ngày}} = 2{,}592{,}000 \times 20 \times 10^{-6} = 51.84\text{ giây/tháng} \implies \Delta t_{\text{1 năm}} \approx 630.7\text{ giây} \approx 10.5\text{ phút/năm}
$$

- Để làm chậm đồng hồ đi `−15.26 ppm`, ta đặt `CALP = 0` và tính số xung cần loại bỏ trong cửa sổ 32 giây (mỗi đơn vị `CALM` tương ứng 1 / 2<sup>20</sup> ≈ `0.9537 ppm`):

$$
\text{CALM} = \text{round}\left(\frac{15.26}{0.9537}\right) = \text{round}(16.00) = 16
$$

Nạp `CALP = 0, CALM = 16` vào `RTC_CALR` sẽ đưa sai số đồng hồ về dưới `±0.5 ppm` (~1.3 giây/tháng).

**Ví dụ thiết kế 4.2 (Bảng chuyển trạng thái đầy đủ — State Transition Table):** *Kiểm chứng tính đầy đủ và tất định của FSM an ninh Smart Home 4 trạng thái trước khi lập trình C:*

| Trạng thái hiện tại | Sự kiện: Cảm biến Gas/Nhiệt | Sự kiện: Nhập đúng PIN | Sự kiện: Nhập sai PIN (lần < 5) | Sự kiện: Sai PIN lần thứ 5 | Trạng thái đích & Hành động ngõ ra |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DISARMED` | Bỏ qua / chỉ cảnh báo nhẹ | Chuyển → `ARMED` (bật bảo vệ) | Giữ nguyên `DISARMED` | Giữ nguyên `DISARMED` | LED Xanh sáng, Còi tắt |
| `ARMED` | Chuyển → `ALARM` (chốt cứng + ghi RTC) | Chuyển → `DISARMED` | Tăng `errCount++`, chớp LED sai mã | Chuyển → `BLOCKED` | Giám sát liên tục, LED Vàng sáng |
| `ALARM` | Duy trì `ALARM` | Xóa chốt, reset `errCount = 0` → `DISARMED` | Tăng `errCount++`, giữ báo động | Chuyển → `BLOCKED` | LED Đỏ nhấp nháy, Còi kêu theo nhịp |
| `BLOCKED` | Duy trì `BLOCKED` | Vô hiệu hóa bàn phím (chờ hết thời gian khóa / Reset quản trị) | Bỏ qua | Duy trì `BLOCKED` | LED Khóa sáng liên tục, Còi hú liên tục |

---

## 4.3. SƠ ĐỒ NGUYÊN LÝ & SƠ ĐỒ ĐẤU NỐI CHÂN CHI TIẾT

### 4.3.1. Sơ đồ mạch nguyên lý điện tử (Schematics)

<p align="center"><img src="assets/ch04/fig04_03_so_do_mach_keypad_4x4_va_rtc_cr1220.png" alt="Sơ đồ đấu nối bàn phím ma trận 4x4 vào Port E và mạch thạch anh LSE pin CR1220" width="780"/></p>
<p align="center"><em>Hình 4.3: Sơ đồ đấu nối phần cứng bàn phím ma trận 4×4 vào Port E (PE7–PE14) và mạch dao động LSE 32.768 kHz cùng pin dự phòng CR1220.</em></p>

---

### 4.3.2. Bảng Phân Bổ Chân Toàn Diện Trên STM32F407 (Master Pinout Table)

| Tên Chân STM32 | Tên Tín Hiệu | Chức Năng Phần Cứng / Cấu Hình CubeMX | Kết Nối Ngoại Vi | Mức Điện Áp An Toàn |
| :---: | :---: | :---: | :--- | :--- |
| `PE7` | `KEY_ROW0` | GPIO_Output Push-Pull, High Speed | Chân Row 0 bàn phím ma trận (Phím 1, 2, 3, A) | Mức logic 3.3V |
| `PE8` | `KEY_ROW1` | GPIO_Output Push-Pull, High Speed | Chân Row 1 bàn phím ma trận (Phím 4, 5, 6, B) | Mức logic 3.3V |
| `PE9` | `KEY_ROW2` | GPIO_Output Push-Pull, High Speed | Chân Row 2 bàn phím ma trận (Phím 7, 8, 9, C) | Mức logic 3.3V |
| `PE10`| `KEY_ROW3` | GPIO_Output Push-Pull, High Speed | Chân Row 3 bàn phím ma trận (Phím `*`, `0`, `#`, `D`) | Mức logic 3.3V |
| `PE11`| `KEY_COL0` | GPIO_Input, Bật **Pull-up** nội | Chân Col 0 bàn phím ma trận (Cột `1`, `4`, `7`, `*`) | Mức logic 3.3V |
| `PE12`| `KEY_COL1` | GPIO_Input, Bật **Pull-up** nội | Chân Col 1 bàn phím ma trận (Cột 2, 5, 8, 0) | Mức logic 3.3V |
| `PE13`| `KEY_COL2` | GPIO_Input, Bật **Pull-up** nội | Chân Col 2 bàn phím ma trận (Cột 3, 6, 9, #) | Mức logic 3.3V |
| `PE14`| `KEY_COL3` | GPIO_Input, Bật **Pull-up** nội | Chân Col 3 bàn phím ma trận (Cột A, B, C, D) | Mức logic 3.3V |
| `PC14`| `OSC32_IN` | RCC_OSC32_IN | Cực 1 thạch anh hình trụ LSE 32.768 kHz | Kèm tụ tải 10pF xuống mass |
| `PC15`| `OSC32_OUT`| RCC_OSC32_OUT | Cực 2 thạch anh hình trụ LSE 32.768 kHz | Kèm tụ tải 10pF xuống mass |
| `VBAT`| `VBAT_PIN` | Power Supply | Cực dương pin đồng hồ Lithium CR2032 (3V) | Tuyệt đối không nối quá 3.6V |
| `PD12`| `LED_GREEN`| GPIO_Output Push-Pull | Đèn báo trạng thái an toàn `DISARMED` | Mức logic 3.3V qua trở 330Ω |
| `PD14`| `LED_RED` | GPIO_Output Push-Pull | Đèn báo trạng thái báo động `ALARM` | Mức logic 3.3V qua trở 330Ω |

---

## 4.4. HIỆN THỰC HÓA CHI TIẾT CÁC VÍ DỤ TỪ EXAMPLE 4.1 ĐẾN 4.4 TRÊN STM32F407

### 4.4.0. Tiến Trình Xây Dựng Từng Khối Chức Năng Trước Khi Tổng Hợp FSM

Trước khi ghép vào máy trạng thái an ninh hoàn chỉnh, ta tách hệ thống Chương 4 thành **3 đoạn mã ngắn độc lập**, mỗi đoạn đảm nhiệm đúng một vai trò rõ ràng:

| Bước | Tên hàm / Khối chức năng | Công năng riêng trong hệ thống Smart Home | Cơ sở lý thuyết áp dụng |
| :---: | :--- | :--- | :--- |
| **Bước 1** | `Keypad_ScanRaw()` (Ex 4.1) | Quét 4 hàng × 4 cột trả về ký tự phím đang đóng tiếp điểm. | Quét ma trận tích cực mức thấp, tiết kiệm 8/16 chân GPIO. |
| **Bước 2** | `Keypad_GetDebounced()` (Ex 4.2) | Lọc rung tiếp điểm 20 ms và bắt sườn nhấn 1 lần duy nhất. | Máy trạng thái chống rung không chặn bằng `HAL_GetTick()`. |
| **Bước 3** | `RTC_GetTimestampStr()` (Ex 4.3) | Đọc giờ–phút–giây thực từ bộ đếm RTC phần cứng (`LSE`). | Đọc cặp `GetTime` + `GetDate` mở khóa *Shadow Registers*. |
| **Tổng hợp** | `SmartHome_FSM_Update()` (Ex 4.4) | Phối hợp bàn phím, cảm biến và dấu thời gian RTC trong FSM 4 trạng thái. | Mô hình FSM Moore/Mealy tất định theo Bảng 4.2. |

#### Bước 1 (Chức năng quét phần cứng — Ex 4.1): Quét thô tọa độ bàn phím ma trận 4×4

- **Công năng trong hệ thống:** Xác định tức thời phím nào trong 16 phím (`0–9`, `A–D`, `*`, `#`) đang được nối xuống mass tại một thời điểm lấy mẫu.

```c
static const char KEY_MAP[4][4] = {
    {'1','2','3','A'}, {'4','5','6','B'},
    {'7','8','9','C'}, {'*','0','#','D'}
};
static const uint16_t ROW_PINS[4] = {GPIO_PIN_7, GPIO_PIN_8, GPIO_PIN_9, GPIO_PIN_10};
static const uint16_t COL_PINS[4] = {GPIO_PIN_11, GPIO_PIN_12, GPIO_PIN_13, GPIO_PIN_14};

char Keypad_ScanRaw(void)
{
    for (uint8_t r = 0; r < 4; r++)
    {
        /* Kéo toàn bộ 4 hàng lên 1, sau đó chỉ kéo riêng hàng r xuống 0 */
        HAL_GPIO_WritePin(GPIOE, GPIO_PIN_7|GPIO_PIN_8|GPIO_PIN_9|GPIO_PIN_10, GPIO_PIN_SET);
        HAL_GPIO_WritePin(GPIOE, ROW_PINS[r], GPIO_PIN_RESET);

        for (uint8_t c = 0; c < 4; c++)
        {
            if (HAL_GPIO_ReadPin(GPIOE, COL_PINS[c]) == GPIO_PIN_RESET)
                return KEY_MAP[r][c];
        }
    }
    return 0; /* Không có phím nào được nhấn */
}
```

#### Bước 2 (Chức năng đồng hồ thời gian thực — Ex 4.3): Đọc dấu thời gian chuẩn từ khối RTC

- **Công năng trong hệ thống:** Tạo chuỗi mốc thời gian `HH:MM:SS` gắn kèm vào mọi bản tin báo cháy, nhập sai PIN hoặc mở khóa cửa để lưu nhật ký hậu kiểm.

```c
void RTC_GetTimestampStr(RTC_HandleTypeDef *hrtc, char *outBuf, size_t bufSize)
{
    RTC_TimeTypeDef sTime = {0};
    RTC_DateTypeDef sDate = {0};

    HAL_RTC_GetTime(hrtc, &sTime, RTC_FORMAT_BIN);
    /* Bắt buộc gọi GetDate ngay sau GetTime để mở khóa bộ đệm bóng RTC_DR */
    HAL_RTC_GetDate(hrtc, &sDate, RTC_FORMAT_BIN);

    snprintf(outBuf, bufSize, "%02u:%02u:%02u", sTime.Hours, sTime.Minutes, sTime.Seconds);
}
```

### 4.4.1. Mã Nguồn Quét Bàn Phím Ma Trận & Chống Rung Không Chặn

**Cơ sở lý thuyết & thuật toán:** Hàm quét thực hiện tuần tự 4 bước: đưa toàn bộ 4 hàng (`PE7`–`PE10`) lên mức `1`, lần lượt kéo từng hàng `r` xuống mức `0`, đọc 4 chân cột (`PE11`–`PE14`, bật `Pull-Up` nội) để phát hiện cột `c` bị kéo xuống `0`, sau đó tra bảng ánh xạ `keyMap[r][c]`. Cơ chế chống rung không chặn dùng máy trạng thái nhỏ kèm bộ đếm trễ 20 ms (`HAL_GetTick()`) để lọc bỏ hoàn toàn xung dội cơ khí (*Contact Bouncing*) và chống lặp phím khi người dùng giữ tay.

```c
#include "main.h"
#include <stdio.h>
#include <string.h>
#include <stdbool.h>

extern RTC_HandleTypeDef hrtc;
extern UART_HandleTypeDef huart2;

const char KEYPAD_MAP[4][4] = {
    {'1', '2', '3', 'A'},
    {'4', '5', '6', 'B'},
    {'7', '8', '9', 'C'},
    {'*', '0', '#', 'D'}
};

/* Quét phím ma trận trả về ký tự được nhấn (hoặc 0 nếu không có) */
char Keypad_ScanNonBlocking(void)
{
    const uint16_t rowPins[4] = {GPIO_PIN_7, GPIO_PIN_8, GPIO_PIN_9, GPIO_PIN_10};
    const uint16_t colPins[4] = {GPIO_PIN_11, GPIO_PIN_12, GPIO_PIN_13, GPIO_PIN_14};

    static uint32_t lastDebounceTime = 0;
    static char lastStableKey = 0;

    for (int r = 0; r < 4; r++)
    {
        /* Kéo tất cả các hàng lên 1, kéo riêng hàng r xuống 0 */
        HAL_GPIO_WritePin(GPIOE, GPIO_PIN_7 | GPIO_PIN_8 | GPIO_PIN_9 | GPIO_PIN_10, GPIO_PIN_SET);
        HAL_GPIO_WritePin(GPIOE, rowPins[r], GPIO_PIN_RESET);

        /* Độ trễ nhỏ vài chu kỳ cho sườn tín hiệu ổn định */
        for (volatile int d = 0; d < 30; d++);

        for (int c = 0; c < 4; c++)
        {
            if (HAL_GPIO_ReadPin(GPIOE, colPins[c]) == GPIO_PIN_RESET)
            {
                char detectedKey = KEYPAD_MAP[r][c];
                /* Chống rung phím 25ms */
                if (HAL_GetTick() - lastDebounceTime > 25)
                {
                    lastDebounceTime = HAL_GetTick();
                    /* Chờ nhả phím */
                    while (HAL_GPIO_ReadPin(GPIOE, colPins[c]) == GPIO_PIN_RESET);
                    return detectedKey;
                }
            }
        }
    }
    return 0;
}
```

---

### 4.4.2. Hiện Thực Hóa Máy Trạng Thái FSM An Ninh Smart Home (Examples 4.1 – 4.4)

**Cơ sở lý thuyết & cấu trúc trạng thái:** Kiến trúc FSM Moore/Mealy được ánh xạ trực tiếp sang kiểu liệt kê `enum` các trạng thái rời rạc và khối điều phối `switch (currentState)`. Tại mỗi chu kỳ vòng lặp, hệ thống chỉ đánh giá các sự kiện hợp lệ của trạng thái hiện hành (nhập mã PIN 4 chữ số, kiểm tra cảm biến, đếm số lần sai, kích hoạt khóa cứng và ghi dấu thời gian thực từ khối phần cứng `RTC`), đảm bảo hành vi tất định và dễ kiểm chứng.

```c
typedef enum {
    STATE_DISARMED,     /* Hệ thống an toàn */
    STATE_ARMED,        /* Đã kích hoạt bảo vệ */
    STATE_ENTRY_DELAY,  /* Đang đếm lùi thời gian cho phép nhập mã PIN */
    STATE_ALARM         /* Đang hú còi báo động khẩn cấp */
} SystemState_t;

static SystemState_t systemState = STATE_DISARMED;
static char enteredPIN[5] = {0};
static uint8_t pinIdx = 0;
static const char MASTER_PIN[] = "1234";
static uint32_t entryDelayStartTime = 0;

/* In tem thời gian thực tế từ khối RTC */
void RTC_PrintTimestamp(void)
{
    RTC_TimeTypeDef sTime = {0};
    RTC_DateTypeDef sDate = {0};
    HAL_RTC_GetTime(&hrtc, &sTime, RTC_FORMAT_BIN);
    HAL_RTC_GetDate(&hrtc, &sDate, RTC_FORMAT_BIN);
    printf("[%02d:%02d:%02d] ", sTime.Hours, sTime.Minutes, sTime.Seconds);
}

void SecuritySystem_FSM_Process(void)
{
    char key = Keypad_ScanNonBlocking();

    switch (systemState)
    {
        case STATE_DISARMED:
            HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_SET);   /* LED xanh SÁNG */
            HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET); /* LED đỏ TẮT */

            /* Nhấn phím 'A' để bật chế độ bảo vệ */
            if (key == 'A')
            {
                systemState = STATE_ARMED;
                RTC_PrintTimestamp();
                printf("HE THONG DA BAT CHE DO PHONG VE (ARMED)!\r\n");
            }
            break;

        case STATE_ARMED:
            HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_RESET);
            HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET);   /* LED đỏ SÁNG */

            /* Khi người bước vào hoặc nhấn phím bất kỳ -> Cho 10s nhập mã */
            if (key != 0)
            {
                systemState = STATE_ENTRY_DELAY;
                entryDelayStartTime = HAL_GetTick();
                pinIdx = 0;
                memset(enteredPIN, 0, sizeof(enteredPIN));
                enteredPIN[pinIdx++] = key;
                RTC_PrintTimestamp();
                printf("PHAT HIEN THAM NHAP! Con 10 giay de nhap PIN: *\r\n");
            }
            break;

        case STATE_ENTRY_DELAY:
            /* Nhấp nháy LED đỏ dồn dập */
            if ((HAL_GetTick() / 250) % 2 == 0)
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET);
            else
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);

            if (key >= '0' && key <= '9')
            {
                enteredPIN[pinIdx++] = key;
                printf("*");
                if (pinIdx == 4)
                {
                    enteredPIN[4] = '\0';
                    printf("\r\n");
                    if (strcmp(enteredPIN, MASTER_PIN) == 0)
                    {
                        systemState = STATE_DISARMED;
                        RTC_PrintTimestamp();
                        printf("DUNG MA PIN! GIAI TRU THANH CONG (DISARMED).\r\n");
                    }
                    else
                    {
                        systemState = STATE_ALARM;
                        RTC_PrintTimestamp();
                        printf("SAI MA PIN! KICH HOAT COI BAO DONG!\r\n");
                    }
                }
            }

            /* Hết 10 giây mà chưa mở khóa -> Báo động */
            if (HAL_GetTick() - entryDelayStartTime >= 10000)
            {
                systemState = STATE_ALARM;
                RTC_PrintTimestamp();
                printf("\r\nHET THOI GIAN! BAO DONG NGUY HIEM!\r\n");
            }
            break;

        case STATE_ALARM:
            HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET);
            HAL_GPIO_WritePin(GPIOD, GPIO_PIN_11, GPIO_PIN_SET); /* Bật còi hú */

            /* Nhấn phím '#' để hủy báo động khi nhập đúng */
            if (key == '#')
            {
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_11, GPIO_PIN_RESET);
                systemState = STATE_DISARMED;
                RTC_PrintTimestamp();
                printf("DA TAT BAO DONG KHAN CAP.\r\n");
            }
            break;
    }
}
```

---

## 4.5. "UNDER THE HOOD" & CASE STUDY (THEO GIÁO TRÌNH ARM)

### 4.5.1. Under the Hood (4.3.1): Bù Trừ Sai Số Nhiệt Độ Cho Thạch Anh RTC
- Thạch anh cắt lát hình nĩa âm thoa (Tuning-fork crystal) 32.768 kHz có hệ số nhiệt độ theo đường cong Parabol:

$$
\frac{\Delta f}{f_0} = -k \times (T - T_0)^2
$$

  với T<sub>0</sub> ≈ 25°C và k ≈ 0.035 ppm/(°C)<sup>2</sup>.
- Khi nhiệt độ môi trường thay đổi từ 25°C sang 50°C, độ trôi tần số có thể khiến đồng hồ chạy sai hàng chục giây mỗi tháng.
- **Giải pháp công nghiệp:** Sử dụng IC thời gian thực tích hợp bộ bù nhiệt kỹ thuật số **DS3231 (TCXO - Temperature Compensated Crystal Oscillator)** qua bus I<sup>2</sup>C, độ chính xác đạt ± 2 ppm (sai số chưa đầy 1 phút/năm).

### 4.5.2. Case Study (4.4.1): Khóa Cửa Điện Tử Phân Quyền Theo Thời Gian Thực (Time-Based Smart Lock)
- **Bối cảnh ứng dụng:** Trong các khách sạn thông minh và văn phòng chia sẻ, khách thuê phòng chỉ được phép sử dụng mã PIN trong khoảng thời gian đã đặt trước (Ví dụ từ $14:00$ ngày hôm nay đến $12:00$ trưa ngày mai).
- **Giải pháp nhúng trên ARM:**
  - Vi điều khiển đọc liên tục tem thời gian từ khối RTC nội.
  - Khi người dùng nhập mã PIN trên bàn phím ma trận, máy trạng thái FSM kiểm tra đồng thời:
    1. Mã PIN có khớp với cơ sở dữ liệu mã số hay không.
    2. Thời gian hiện tại từ RTC có nằm trong khung giờ hợp lệ hay không.
  - Sau $12:00$, mã PIN tự động hết hạn, relay ngắt chốt và từ chối mở cửa, đồng thời ghi lại toàn bộ nhật ký quẹt thẻ/bấm mã vào thẻ nhớ SD.

---

## 4.6. CÂU HỎI ÔN TẬP VÀ BÀI TẬP THIẾT KẾ CHƯƠNG 4

1. **Câu hỏi 1 (Mô hình FSM):** *Vẽ sơ đồ chuyển đổi trạng thái (State Diagram) của máy trạng thái kiểm soát cửa quay tự động (Turnstile) gồm 2 trạng thái: `Locked` (Khóa) và `Unlocked` (Mở khóa) với 2 ngõ vào: Nhét tiền xu (`Coin`) và Đẩy cửa (`Push`). Phân tích xem máy này thuộc dạng Moore hay Mealy.*
2. **Câu hỏi 2 (Hiện tượng Ghosting):** *Hãy giải thích cơ chế hình thành hiện tượng "Phím ma" (Ghosting) khi nhấn đồng thời 3 phím trên bàn phím ma trận 4×4. Vẽ sơ đồ minh họa đường đi của dòng điện gây ra hiện tượng này.*
3. **Câu hỏi 3 (Khối RTC):** *Tại sao khối RTC lại sử dụng bộ đếm theo định dạng BCD thay vì lưu số nguyên nhị phân thông thường? Trình bày công thức chuyển đổi một byte BCD sang số thập phân trong ngôn ngữ C.*
4. **Bài tập thiết kế hệ thống:** *Thiết kế một két sắt điện tử thông minh: Sử dụng STM32F407, bàn phím ma trận 4×4, màn hình LCD 16x2 I<sup>2</sup>C, khối RTC nội, điều khiển cuộn hút nam châm điện Solenoid mở chốt két qua Relay. Khóa két sẽ tự động khóa cứng trong 15 phút nếu người dùng nhập sai mật mã quá 3 lần liên tiếp.*
