# CHƯƠNG 3: QUẢN LÝ THỜI GIAN VÀ ĐO LƯỜNG TÍN HIỆU TƯƠNG TỰ (ADC) TRÊN STM32F407
*(Biên soạn dựa trên Chapter 3: Time Management and Analog Signals - Arm Education Textbook, hiệu chỉnh chuyên sâu cho STM32F407)*

---

## 3.1. MỤC TIÊU CỦA CHƯƠNG
- **Bối cảnh kiến thức:** Sinh viên đã thành thạo thao tác với các tín hiệu số logic 0/1 ở Chương 1; chương này mở rộng sang thế giới tín hiệu liên tục trong thực tế thông qua **Bộ chuyển đổi Tương tự - Số (SAR ADC 12-bit)** của vi điều khiển STM32F407, kết hợp với phương pháp luận **Quản lý thời gian không chặn (Non-blocking Timing)** bằng bộ đếm thời gian hệ thống SysTick.
- **Mục tiêu chi tiết:**
  1. **Lý thuyết Bộ Chuyển Đổi SAR ADC:** Nắm vững nguyên lý xấp xỉ liên tiếp (Successive Approximation Register), điện áp tham chiếu V<sub>REF+</sub> = 3.3V, bước lượng tử hóa q = LSB ≈ 0.80566 mV, sai số lượng tử hóa $\pm \frac{1}{2}\text{LSB}$, và thời gian lấy mẫu nạp tụ (Sampling Time).
  2. **Thiết Kế Mạch Lọc & Đệm Tín Hiệu Ngoại Vi:**
     - Thiết kế mạch lọc thông thấp RC (Anti-aliasing Filter) triệt tiêu nhiễu cao tần trước khi đưa vào chân ADC của vi điều khiển.
     - Thiết kế mạch đệm Transistor NPN và diode dập xung để điều khiển còi báo động Piezo Buzzer (`PD11`) công suất lớn.
  3. **Thuật Toán Lọc Số Xử Lý Tín Hiệu (DSP):** Xây dựng bộ lọc trung bình trượt (Moving Average Filter) 8 mẫu trên bộ đệm vòng (Ring Buffer) để loại bỏ hiện tượng giật số liệu cảm biến.
  4. **Tư Duy Nhúng Thời Gian Thực (Real-Time Scheduling):** Xóa bỏ hoàn toàn hàm trễ `HAL_Delay()` gây đóng băng CPU; hiện thực hóa siêu vòng lặp đa nhiệm tuần hoàn dựa trên hàm `HAL_GetTick()`.
  5. **Lập Trình Hệ Thống (Examples 3.1 – 3.5):**
     - Đọc biến trở đặt ngưỡng an toàn linh hoạt (`PA1`).
     - Đo nhiệt độ chính xác bằng cảm biến tương tự LM35DZ (`PA2`) và phát hiện khí gas MQ-2 (`PA3`).
     - Điều khiển còi Piezo Buzzer phát tín hiệu bíp ngắt quãng với tần số thay đổi theo mức độ nguy cấp.

---

## 3.2. CƠ SỞ LÝ THUYẾT CHUYÊN SÂU

### 3.2.1. Kiến Trúc Bộ Chuyển Đổi SAR ADC 12-bit Trên STM32F407

<p align="center"><img src="assets/ch03/fig03_01_kien_truc_sar_adc_12bit_va_loc_rc.png" alt="Chuỗi xử lý tín hiệu tương tự cảm biến, lọc RC, SAR ADC 12-bit và lọc trung bình trượt" width="780"/></p>
<p align="center"><em>Hình 3.1: Chuỗi thu thập tín hiệu tương tự từ cảm biến Analog qua mạch lọc thông thấp RC, bộ chuyển đổi SAR ADC 12-bit và bộ lọc số trung bình trượt N = 8.</em></p>

Khối ADC trên STM32F407 hoạt động theo nguyên lý **Xấp xỉ liên tiếp (Successive Approximation Register - SAR)**. Khối này bao gồm một bộ so sánh điện áp cực nhạy (Comparator), một bộ chuyển đổi số - tương tự nội (Internal DAC) và thanh ghi xấp xỉ liên tiếp:

<p align="center"><img src="assets/ch03/fig03_03_so_do_mach_sar_adc_va_loc_rc_lm35.png" alt="Cấu trúc bên trong SAR ADC 12-bit và mạch lọc chống răng cưa RC cho LM35" width="780"/></p>
<p align="center"><em>Hình 3.3: Cấu trúc nội khối SAR ADC 12-bit trên STM32F407 và mạch lọc thông thấp RC chống răng cưa (R = 1 kΩ, C = 100 nF) cho cảm biến LM35.</em></p>

#### Quá trình chuyển đổi từng bit (Binary Search):
1. **Lấy mẫu (Sampling Phase):** Công tắc ngõ vào đóng lại trong một khoảng thời gian T<sub>sampling</sub> để nạp đầy tụ điện lấy mẫu nội (C<sub>sample</sub> ≈ 4 pF) đạt tới điện áp V<sub>in</sub>.
2. **Chuyển đổi (Conversion Phase):** Cần đúng **12 chu kỳ xung nhịp ADC** để xác định 12 bit từ MSB (Bit 11) đến LSB (Bit 0):
   - Bước 1: Đặt thử bit MSB = 1 (tương ứng V<sub>DAC</sub> = V<sub>REF</sub> / 2 = 1.65 V). So sánh với V<sub>in</sub>. Nếu V<sub>in</sub> ≥ 1.65V, giữ MSB = 1; nếu V<sub>in</sub> < 1.65V, xóa MSB = 0.
   - Bước 2 – 12: Lặp lại quá trình so sánh cho các bit kế tiếp với trọng số V<sub>REF</sub>/4, V<sub>REF</sub>/8, …, V<sub>REF</sub>/4096.
3. **Tổng thời gian chuyển đổi:**

$$
T_{conv} = T_{sampling} + 12 \text{ chu kỳ ADC}
$$

#### Công thức tính toán điện áp và bước lượng tử hóa (LSB):
- Độ phân giải 12-bit tương ứng $2^{12} = 4096$ mức giá trị số (0 – 4095).
- Bước lượng tử hóa nhỏ nhất (1 LSB):

$$
q = \text{LSB} = \frac{V_{REF+}}{2^N - 1} = \frac{3.3\text{V}}{4095} \approx 0.80566\text{ mV}
$$

- Điện áp ngõ vào thực tế tính từ giá trị số đọc được:

$$
V_{in} = \frac{\text{ADC-Value}}{4095} \times V_{REF+} = \frac{\text{ADC-Value}}{4095} \times 3.3\text{V}
$$

---

### 3.2.2. Đặc Tính Cảm Biến Nhiệt Độ Tương Tự LM35DZ
Cảm biến LM35DZ là vi mạch cảm biến nhiệt độ bán dẫn chính xác cao:
- Điện áp ngõ ra tỷ lệ thuận tuyến tính tuyệt đối với nhiệt độ Celsius:

$$
\text{Độ dốc (Scale Factor)} = 10\text{ mV}/^\circ\text{C} = 0.01\text{ V}/^\circ\text{C}
$$

- Điện áp ngõ ra tại 0°C là 0V; tại 25°C là 250mV; tại 100°C là 1.0V.
- Công thức tính trực tiếp nhiệt độ Celsius từ giá trị thô ADC:

$$
T(^\circ\text{C}) = \frac{V_{in}}{0.01\text{V}/^\circ\text{C}} = \frac{\text{ADC-Value} \times 3.3\text{V}}{4095 \times 0.01\text{V}} = \text{ADC-Value} \times \frac{330}{4095} \approx \text{ADC-Value} \times 0.080586
$$

---

### 3.2.3. Mạch Lọc Thông Thấp RC Chống Răng Cưa (Anti-Aliasing Filter)
Trong môi trường công nghiệp, dây dẫn nối từ cảm biến LM35 về chân vi điều khiển đóng vai trò như một ăng-ten bắt các sóng nhiễu cao tần (tần số 50Hz điện lưới, xung clock vi điều khiển, sóng cao tần Wi-Fi/GSM).  
Nếu tần số nhiễu này lớn hơn một nửa tần số lấy mẫu (f<sub>noise</sub> > f<sub>s</sub>/2), hiện tượng **méo chồng phổ (Aliasing)** sẽ biến nhiễu cao tần thành sóng gợn tần số thấp không thể lọc bỏ được bằng phần mềm.

- Tần số cắt của mạch lọc thông thấp RC:

$$
f_c = \frac{1}{2\pi R C} = \frac{1}{2\pi \times 1000 \times 100 \times 10^{-9}} \approx 1{,}591\text{ Hz} \approx 1.6\text{ kHz}
$$

- Tín hiệu nhiệt độ biến thiên rất chậm (< 1 Hz) đi qua mạch lọc nguyên vẹn không suy hao, trong khi toàn bộ các gai nhiễu cao tần (> 10 kHz) bị ngắn mạch xuống mass qua tụ điện 100nF.

---

### 3.2.4. Thuật Toán Lọc Số Trung Bình Trượt (Moving Average Filter)
Sau khi lọc phần cứng, giá trị đọc ADC vẫn có thể dao động nhẹ ± 2 – 3 LSB do nhiễu nhiệt lượng tử hóa. Ta áp dụng thuật toán lọc số trung bình trượt bậc $N = 8$:

$$
y[n] = \frac{1}{N} \sum_{i=0}^{N-1} x[n-i]
$$

- Sử dụng một bộ đệm vòng (Ring Buffer) kích thước 8 phần tử. Mỗi khi có mẫu đo mới $x[n]$, mẫu này thay thế vị trí của mẫu cũ nhất $x[n-8]$ trong bộ đệm.
- Thuật toán cộng dồn tối ưu O(1):

$$
\text{RunningSum} = \text{RunningSum} - x[n-8] + x[n]
$$

$$
y[n] = \frac{\text{RunningSum}}{8} = \text{RunningSum} \gg 3
$$

- Phép dịch phải 3 bit (`>> 3`) thay thế phép chia giúp CPU Cortex-M4 thực thi bộ lọc chỉ trong đúng **1 chu kỳ xung nhịp**!

---

### 3.2.5. Tư Duy Nhúng: Quản Lý Thời Gian Không Chặn (Non-Blocking Timing)

<p align="center"><img src="assets/ch03/fig03_02_blocking_vs_nonblocking_systick.png" alt="So sánh lập trình trễ chặn Blocking HAL_Delay và không chặn Non-Blocking HAL_GetTick" width="780"/></p>
<p align="center"><em>Hình 3.2: So sánh trục thời gian CPU giữa phương pháp trễ chặn Blocking (HAL_Delay) và đa tác vụ hợp tác không chặn dùng SysTick (HAL_GetTick).</em></p>

So sánh giữa hai phương pháp lập trình điều phối thời gian:

| Tiêu chí so sánh | Dùng Hàm Trễ Chặn (`HAL_Delay`) | Dùng Thời Gian Không Chặn (`HAL_GetTick`) |
| :--- | :--- | :--- |
| **Cơ chế hoạt động** | CPU chạy vòng lặp rỗng `while` đốt chu kỳ clock vô ích. | CPU chỉ kiểm tra hiệu số mốc thời gian: `if (now - last >= INTERVAL)`. |
| **Tính đa nhiệm** | **Đơn nhiệm hoàn toàn:** Khi đang delay, không thể quét phím, không thể nhận UART, không thể bắt khí gas. | **Đa nhiệm cộng tác (Cooperative):** Hàng chục tác vụ cùng chia sẻ CPU chạy song song mượt mà. |
| **Thời gian đáp ứng** | Chậm hàng giây (bỏ sót các sự kiện nguy hiểm tức thời). | **Tức thời (Micro-giây):** Vòng lặp chính quay hàng trăm nghìn lần mỗi giây. |
| **Ứng dụng công nghiệp** | Nghiêm cấm trong hệ thống thời gian thực. | **Chuẩn mực bắt buộc trong lập trình nhúng chuyên nghiệp.** |

---

### 3.2.6. Mạch Tương Đương Ngõ Vào SAR ADC và Điều Kiện Thời Gian Lấy Mẫu Tối Thiểu

Một lỗi thiết kế rất phổ biến khi đọc cảm biến tương tự có trở kháng nguồn cao (như cầu phân áp quang trở LDR hoặc biến trở 100 kΩ) là **giá trị ADC đo được bị sụt áp và nhiễu chéo giữa các kênh**. Nguyên nhân bắt nguồn từ mạch tương đương vật lý bên trong chân ADC của STM32F407 (*Datasheet DS8626*): mỗi chân Analog nối vào một công tắc bán dẫn có nội trở R<sub>ADC</sub> ≈ 6 kΩ và một tụ giữ mẫu nội C<sub>ADC</sub> ≈ 4 pF.

Trong pha lấy mẫu (*Sampling Phase*), nguồn tín hiệu có trở kháng R<sub>AIN</sub> phải nạp điện tích cho tụ C<sub>ADC</sub> theo quy luật hàm mũ với hằng số thời gian τ = (R<sub>AIN</sub> + R<sub>ADC</sub>) · C<sub>ADC</sub>. Để điện áp trên tụ đạt chính xác trong phạm vi sai số dưới **1/4 LSB** (ở độ phân giải N = 12 bit), thời gian lấy mẫu tối thiểu bắt buộc thỏa mãn:

$$
t_{\text{sample,min}} \ge (R_{\text{AIN}} + R_{\text{ADC}}) \cdot C_{\text{ADC}} \cdot \ln\left(2^{N+2}\right) \approx 9.704 \cdot (R_{\text{AIN}} + R_{\text{ADC}}) \cdot C_{\text{ADC}}
$$

Từ công thức trên, ta lập bảng hướng dẫn chọn tham số `Sampling Time` (`ADC_SMPR`) trên STM32F407 tại xung nhịp chuẩn f<sub>ADCCLK</sub> = 21 MHz (chu kỳ T<sub>ADCCLK</sub> ≈ 47.62 ns):

| Trở kháng nguồn R<sub>AIN</sub> | Thời gian nạp tối thiểu t<sub>sample,min</sub> | Số chu kỳ ADC tối thiểu | Giá trị chọn trong `ADC_SMPR` | Ứng dụng điển hình |
| :---: | :---: | :---: | :---: | :--- |
| ≤ 1 kΩ | ~0.27 µs | 6 chu kỳ | `15 Cycles` | Cảm biến có đệm Op-Amp, **LM35DZ** (trở kháng ra < 1 Ω) |
| 5 – 10 kΩ | ~0.62 µs | 14 chu kỳ | `28` hoặc `56 Cycles` | Biến trở 10 kΩ, **MQ-2**, cầu phân áp 10 kΩ |
| 20 – 50 kΩ | ~2.17 µs | 46 chu kỳ | `84` hoặc `112 Cycles` | Cầu phân áp **LDR** trong môi trường tối, cảm biến trở kháng cao |
| > 50 kΩ | > 2.2 µs | > 50 chu kỳ | `144` / `480 Cycles` + tụ lọc 100 nF | Đo áp pin `VBAT`, cảm biến pH/độ ẩm (nên thêm Op-Amp đệm) |

### 3.2.7. Bản Đồ Thanh Ghi Cốt Lõi Khối ADC1 và Bộ Đếm SysTick (RM0090)

| Khối / Thanh ghi | Trường bit trọng tâm | Quyền | Chức năng điều khiển |
| :--- | :--- | :---: | :--- |
| `ADC_SR` | `EOC` (bit 1), `OVR` (bit 5), `STRT` (bit 4) | R/W0 | Báo kết thúc chuyển đổi (`EOC`), báo lỗi tràn dữ liệu chưa kịp đọc (`OVR`). |
| `ADC_CR1` | `RES[25:24]`, `SCAN` (bit 8), `EOCIE` (bit 5) | R/W | Chọn độ phân giải (`00`: 12-bit, `01`: 10-bit), bật chế độ quét đa kênh (`SCAN`), bật ngắt `EOC`. |
| `ADC_CR2` | `SWSTART` (30), `EXTEN[29:28]`, `DMA` (8), `CONT` (1), `ADON` (0) | R/W | Bật nguồn khối ADC (`ADON`), kích phát chuyển đổi bằng phần mềm (`SWSTART`) hoặc Timer trigger, bật DMA. |
| `ADC_SMPR1/2` | `SMPx[2:0]` (3 bit mỗi kênh `IN0..IN18`) | R/W | Chọn thời gian lấy mẫu từ 3 đến 480 chu kỳ `ADCCLK` độc lập cho từng kênh. |
| `ADC_SQR1/2/3` | `L[23:20]`, `SQ1..SQ16` | R/W | Thiết lập tổng số kênh quét (`L + 1`) và thứ tự chuyển đổi từng kênh trong chuỗi `Regular Group`. |
| `ADC_DR` | `DATA[15:0]` | R | Thanh ghi kết quả 12-bit (căn phải mặc định); đọc `ADC_DR` tự động xóa cờ `EOC`. |
| `ADC_CCR` | `TSVREFE` (23), `ADCPRE[17:16]` | R/W | Bật cảm biến nhiệt nội & `VREFINT` (`TSVREFE`), chọn bộ chia xung `PCLK2` (`/2, /4, /6, /8`). |
| `SysTick->LOAD/VAL/CTRL` | `RELOAD[23:0]`, `CURRENT[23:0]`, `TICKINT`, `ENABLE` | R/W | Bộ đếm lùi 24-bit trong lõi Cortex-M4 nạp `168,000 - 1` sinh ngắt đúng 1 ms nuôi `HAL_GetTick()`. |

### 3.2.8. Ví Dụ Tính Toán Thiết Kế Tham Khảo

**Ví dụ tính toán 3.1:** *Cấu hình `ADC1` trên STM32F407 (bus `APB2` = 84 MHz, bộ chia `ADCPRE = /4`) đọc 4 kênh cảm biến liên tiếp (`PC0`–`PC3`) với thời gian lấy mẫu `56 Cycles` cho mỗi kênh. Hãy tính tần số xung `ADCCLK`, thời gian chuyển đổi của 1 kênh và tốc độ lấy mẫu tổng hợp của cả cụm 4 kênh.*

**Lời giải:**
- Tần số xung nhịp ADC: f<sub>ADCCLK</sub> = 84 MHz / 4 = **21 MHz** (thỏa mãn giới hạn phần cứng ≤ 36 MHz).
- Thời gian chuyển đổi 1 kênh (12-bit):

$$
T_{\text{conv,1ch}} = \frac{56 + 12}{21 \times 10^6\text{ Hz}} = \frac{68}{21 \times 10^6} \approx 3.238\text{ }\mu\text{s}
$$

- Thời gian quét trọn 4 kênh liên tiếp: T<sub>4ch</sub> = 4 × 3.238 µs ≈ **12.95 µs**, tương ứng tốc độ lấy mẫu tối đa f<sub>s,4ch</sub> ≈ **77.2 kSPS** (dư sức đo các tín hiệu nhiệt độ, khí gas, ánh sáng biến thiên chậm < 100 Hz).

**Ví dụ tính toán 3.2:** *Chứng minh tính đúng đắn của phép kiểm tra thời gian không chặn `(uint32_t)(now - lastTick) >= 500` khi bộ đếm `HAL_GetTick()` bị tràn vòng 32-bit, với mốc trước `lastTick = 0xFFFFFF00` (cách điểm tràn 256 ms) và thời điểm hiện tại `now = 0x00000100` (đã tràn qua 0 được 256 ms).*

**Lời giải:**
Theo số học modulo 2<sup>32</sup> trên kiểu số nguyên không dấu `uint32_t`:

$$
(\text{0x00000100} - \text{0xFFFFFF00}) \bmod 2^{32} = (\text{0x100000100} - \text{0xFFFFFF00}) = \text{0x00000200} = 512\text{ ms}
$$

Kết quả thu được là **512 ms** (bằng đúng 256 ms trước điểm tràn cộng 256 ms sau điểm tràn) và thỏa mãn `512 >= 500`, chứng tỏ thuật toán không bao giờ bị treo hay sai lệch tại mốc 49.7 ngày. Ngược lại, cách viết sai `if (HAL_GetTick() >= lastTick + 500)` sẽ bị tràn `lastTick + 500` về `0x000000F4`, làm điều kiện kích hoạt sai sớm ngay lập tức.

---

## 3.3. SƠ ĐỒ NGUYÊN LÝ & SƠ ĐỒ ĐẤU NỐI CHÂN CHI TIẾT

### 3.3.1. Sơ đồ mạch nguyên lý điện tử (Schematics)

<p align="center"><img src="assets/ch03/fig03_04_so_do_mach_buzzer_bien_tro_cam_bien.png" alt="Sơ đồ mạch biến trở đặt ngưỡng, cảm biến LM35 MQ-2 và mạch đệm NPN lái Buzzer" width="780"/></p>
<p align="center"><em>Hình 3.4: Sơ đồ mạch nguyên lý phân hệ tương tự – cảnh báo Chương 3 (biến trở đặt ngưỡng, cảm biến LM35/MQ-2 và tầng đệm Transistor NPN lái còi Piezo Buzzer).</em></p>

---

### 3.3.2. Bảng Phân Bổ Chân Toàn Diện Trên STM32F407 (Master Pinout Table)

| Tên Chân STM32 | Tên Tín Hiệu | Chức Năng Phần Cứng / Kênh ADC | Cấu Hình Trên STM32CubeMX | Thiết Bị Ngoại Vi Kết Nối | Mức Điện Áp An Toàn |
| :---: | :---: | :---: | :---: | :--- | :--- |
| `PA1` | `POT_THRESH`| `ADC1_IN1` (Analog) | Analog Mode (Rank 1, Sampling Time 56 Cycles) | Chân giữa biến trở chiết áp 10kΩ | 0 – 3.3V, chỉnh ngưỡng 20 – 60°C |
| `PA2` | `LM35_TEMP` | `ADC1_IN2` (Analog) | Analog Mode (Rank 2, Sampling Time 56 Cycles) | Chân Vout cảm biến LM35 sau mạch lọc RC | 0 – 1.5V (10mV/°C) |
| `PA3` | `MQ2_GAS` | `ADC1_IN3` (Analog) | Analog Mode (Rank 3, Sampling Time 56 Cycles) | Chân Aout cảm biến nồng độ khí gas MQ-2 | 0 – 3.3V |
| `PD11` | `BUZZER_OUT`| GPIO_Output | Output Push-Pull, High Speed | Cực Base transistor 2N2222 lái còi Buzzer | Mức logic 3.3V qua trở hạn dòng 1kΩ |
| `PD12` | `ALARM_LED` | GPIO_Output | Output Push-Pull | Đèn LED đỏ báo quá nhiệt ngưỡng | Mức logic 3.3V qua trở hạn dòng 330Ω |
| `3V3` | `VDD` | Nguồn cấp 3.3V | Nguồn nuôi hệ thống | Cấp cho chân 1 biến trở và chân VCC LM35 | Nguồn nuôi sạch |
| `GND` | `GND` | Mass hệ thống | Mass chung | Nối chung mass STM32, Biến trở, LM35 và Buzzer | Bắt buộc chung mass |

---

## 3.4. HIỆN THỰC HÓA CHI TIẾT CÁC VÍ DỤ TỪ EXAMPLE 3.1 ĐẾN 3.5 TRÊN STM32F407

### 3.4.1. Cấu hình STM32CubeMX
1. **Khối ADC1:**
   - Chọn *Analog* → *ADC1*.
   - Kích hoạt các kênh: **IN1** (`PA1`), **IN2** (`PA2`), **IN3** (`PA3`).
   - Clock Prescaler: **PCLK2 divided by 4** ($84\text{ MHz} / 4 = 21\text{ MHz} \le 36\text{ MHz}$).
   - Resolution: **12 bits (15 ADC clock cycles)**.
   - Scan Conversion Mode: **Disabled** (hoặc đọc độc lập từng kênh bằng cấu hình lại Rank).
   - Sampling Time: **56 Cycles** cho tất cả các kênh để đảm bảo tụ nạp điện áp chính xác.
2. **Khối GPIO:**
   - Chân `PD11, PD12`: GPIO_Output Push-Pull.

---

### 3.4.2. Xây Dựng Từng Khối Chức Năng Độc Lập (Từ Đo Lường Đến Định Thời Không Chặn)

Để người học nắm chắc từng bước chuyển đổi từ tín hiệu tương tự sang điều khiển thời gian thực, chương trình Chương 3 được phân rã thành **4 đoạn mã ngắn chuyên biệt** trước khi tổng hợp ở Mục `3.4.3`:

| Bước | Tên hàm / Khối chức năng | Công năng riêng trong hệ thống Smart Home | Cơ sở lý thuyết áp dụng |
| :---: | :--- | :--- | :--- |
| **Bước 1** | `ADC_ReadTempLM35()` (Ex 3.1) | Đọc 1 kênh SAR ADC 12-bit và quy đổi sang nhiệt độ phòng (°C). | Lượng tử hóa 12-bit (`3.3 V / 4095`), hệ số LM35 `10 mV/°C`. |
| **Bước 2** | `Filter_MovingAvg8()` (Ex 3.2) | Lọc mượt 8 mẫu ADC liên tiếp chống nhiễu gai điện từ. | Bộ lọc FIR trung bình trượt dùng phép dịch bit `>> 3`. |
| **Bước 3** | `Timer_NonBlockingBlink()` (Ex 3.3) | Tạo nhịp nhấp nháy LED cảnh báo mà không làm đứng vòng lặp chính. | Phép trừ không dấu `uint32_t` trên bộ đếm `HAL_GetTick()`. |
| **Bước 4** | `Buzzer_UpdateDynamicPeriod()` (Ex 3.4) | Biến thiên tốc độ hú còi tỷ lệ với mức độ nguy hiểm đo được. | Ánh xạ tuyến tính giá trị cảm biến sang chu kỳ định thời. |
| **Tổng hợp** | Chương trình tích hợp (Ex 3.5) | Kết hợp đo đa kênh ADC, lọc số và điều khiển còi/LED không chặn. | Kiến trúc đa tác vụ hợp tác trên 1 lõi Cortex-M4. |

#### Bước 1 (Chức năng đo cảm biến — Ex 3.1): Đọc 1 kênh ADC và tính nhiệt độ LM35

- **Công năng trong hệ thống:** Chuyển điện áp tương tự từ cảm biến nhiệt độ `LM35` (`PC1`) thành giá trị độ C phục vụ so sánh ngưỡng cảnh báo quá nhiệt.

```c
float ADC_ReadTempLM35(uint16_t adcRaw)
{
    /* V_in = (adcRaw / 4095.0f) * 3.3V; LM35 = 10 mV/degC -> T = V_in * 100 */
    return ((float)adcRaw * 330.0f) / 4095.0f;
}
```

#### Bước 2 (Chức năng lọc nhiễu số — Ex 3.2): Bộ lọc trung bình trượt cửa sổ 8 mẫu

- **Công năng trong hệ thống:** Loại bỏ các xung nhiễu tức thời trên dây cảm biến Analog để hệ thống không báo cháy giả khi động cơ hay công tắc gần đó đóng ngắt.

```c
uint16_t Filter_MovingAvg8(uint16_t newSample)
{
    static uint16_t buf[8] = {0};
    static uint32_t sum = 0;
    static uint8_t  idx = 0;

    sum -= buf[idx];          /* Trừ mẫu cũ nhất khỏi tổng chạy */
    buf[idx] = newSample;     /* Ghi đè mẫu mới vào vị trí vòng */
    sum += newSample;
    idx = (idx + 1U) & 0x07U; /* Quay vòng 0..7 không cần phép chia % */

    return (uint16_t)(sum >> 3); /* Chia 8 bằng dịch phải 3 bit */
}
```

#### Bước 3 (Chức năng định thời — Ex 3.3): Nhấp nháy đèn báo động không chặn

- **Công năng trong hệ thống:** Duy trì nhịp chớp đèn báo trạng thái hoàn toàn độc lập với tốc độ đọc cảm biến và UART, loại bỏ triệt để hàm chặn `HAL_Delay()`.

```c
void Timer_NonBlockingBlink(uint32_t periodMs)
{
    static uint32_t lastTick = 0;
    if ((uint32_t)(HAL_GetTick() - lastTick) >= periodMs)
    {
        lastTick = HAL_GetTick();
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); /* Đảo trạng thái LED D1 */
    }
}
```

#### Bước 4 (Chức năng cảnh báo thích ứng — Ex 3.4): Điều biến chu kỳ còi theo mức nguy hiểm

- **Công năng trong hệ thống:** Tự động rút ngắn chu kỳ kêu còi Buzzer khi nồng độ khí gas hoặc nhiệt độ càng vượt xa ngưỡng an toàn, giúp người dùng phân biệt mức độ khẩn cấp qua âm thanh.

```c
uint32_t Buzzer_ComputePeriodMs(float tempC)
{
    if (tempC >= 60.0f) return 100U;  /* Nguy cấp cực đại: hú rất nhanh (5 Hz) */
    if (tempC >= 45.0f) return 250U;  /* Cảnh báo cao: nhịp trung bình (2 Hz) */
    if (tempC >= 35.0f) return 500U;  /* Cảnh báo sớm: nhịp chậm (1 Hz) */
    return 0U;                        /* An toàn: tắt còi */
}
```

### 3.4.3. Tổng Hợp Mã Nguồn Hoàn Chỉnh Của Chương (Examples 3.1 – 3.5)

#### 1. Hàm Đọc Kênh ADC Độc Lập & Bộ Lọc Số Trung Bình Trượt

**Cơ sở lý thuyết & thuật toán:** Khi chuyển đổi nhiều kênh Analog nối tiếp trên cùng bộ chuyển đổi `ADC1` (LM35, MQ-2, biến trở), hàm phải cấu hình lại kênh vào qua `HAL_ADC_ConfigChannel()` trước mỗi lần khởi động chuyển đổi (`HAL_ADC_Start` → `HAL_ADC_PollForConversion` → `HAL_ADC_GetValue`). Sau đó, giá trị thô 12-bit (`0..4095`) được đưa qua bộ lọc số trung bình trượt cửa sổ N = 8 mẫu (dùng phép dịch phải `>> 3` thay cho phép chia nhằm tối ưu tốc độ trên Cortex-M4) trước khi quy đổi sang điện áp và nhiệt độ (°C).

```c
#include "main.h"
#include <stdio.h>
#include <stdbool.h>

extern ADC_HandleTypeDef hadc1;
extern UART_HandleTypeDef huart2;

/* Đọc giá trị số 12-bit từ một kênh ADC chỉ định */
uint16_t ADC_ReadChannel(uint32_t channel)
{
    ADC_ChannelConfTypeDef sConfig = {0};
    sConfig.Channel = channel;
    sConfig.Rank = 1;
    sConfig.SamplingTime = ADC_SAMPLETIME_56CYCLES;
    HAL_ADC_ConfigChannel(&hadc1, &sConfig);

    HAL_ADC_Start(&hadc1);
    HAL_ADC_PollForConversion(&hadc1, 10);
    uint16_t raw = (uint16_t)HAL_ADC_GetValue(&hadc1);
    HAL_ADC_Stop(&hadc1);

    return raw;
}

/* Bộ lọc trung bình trượt 8 mẫu cho nhiệt độ */
#define FILTER_DEPTH 8
float Filter_Temperature(float newSample)
{
    static float window[FILTER_DEPTH] = {0};
    static uint8_t head = 0;
    static float sum = 0.0f;

    sum -= window[head];
    window[head] = newSample;
    sum += newSample;
    head = (head + 1) % FILTER_DEPTH;

    return (sum / FILTER_DEPTH);
}
```

---

#### 2. Vòng Điều Khiển Non-Blocking & Báo Động Biến Thiên Chu Kỳ (Examples 3.3 – 3.5)

**Cơ sở lý thuyết & thuật toán:** Thay vì gọi `HAL_Delay()` làm treo CPU, vòng lặp quản lý nhiều mốc thời gian độc lập bằng phép trừ không dấu `uint32_t` trên bộ đếm `HAL_GetTick()` (an toàn khi tràn vòng sau 49.7 ngày). Chu kỳ nhấp nháy LED và nhịp hú còi được điều biến trực tiếp theo mức độ nghiêm trọng đo từ cảm biến Analog mà không cản trở tác vụ đọc nút bấm hay gửi UART.

```c
int main(void)
{
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_ADC1_Init();
    MX_USART2_UART_Init();

    uint32_t lastAdcTime = 0;
    uint32_t lastBuzzerToggleTime = 0;
    uint32_t lastPrintTime = 0;

    float currentTempC = 0.0f;
    float thresholdTempC = 30.0f;
    uint32_t buzzerIntervalMs = 0; /* 0: Tắt còi, >0: Chu kỳ bíp */
    bool buzzerState = false;

    printf("SMART HOME TEMPERATURE MONITOR READY!\r\n");

    while (1)
    {
        uint32_t currentMillis = HAL_GetTick();

        /* TÁC VỤ 1: Đọc ADC và Lọc số mỗi 50ms (Tần số lấy mẫu 20Hz) */
        if (currentMillis - lastAdcTime >= 50)
        {
            lastAdcTime = currentMillis;

            /* 1. Đọc biến trở PA1 đặt ngưỡng (0 - 4095 ánh xạ sang dải 20.0 - 60.0 độ C) */
            uint16_t potRaw = ADC_ReadChannel(ADC_CHANNEL_1);
            thresholdTempC = 20.0f + ((float)potRaw / 4095.0f) * 40.0f;

            /* 2. Đọc cảm biến nhiệt độ LM35 PA2 */
            uint16_t lm35Raw = ADC_ReadChannel(ADC_CHANNEL_2);
            float rawVoltageMv = ((float)lm35Raw * 3300.0f) / 4095.0f;
            float rawTempC = rawVoltageMv / 10.0f; /* 10mV / độ C */

            /* 3. Lọc số trung bình trượt */
            currentTempC = Filter_Temperature(rawTempC);

            /* 4. Đánh giá điều kiện cảnh báo */
            if (currentTempC >= thresholdTempC)
            {
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_SET); /* Bật LED đỏ */
                float delta = currentTempC - thresholdTempC;

                /* Càng vượt ngưỡng nhiều, còi kêu càng dồn dập */
                if (delta > 5.0f) {
                    buzzerIntervalMs = 100; /* Quá nhiệt nặng: Bíp dồn dập 100ms */
                } else {
                    buzzerIntervalMs = 400; /* Quá nhiệt nhẹ: Bíp cảnh báo 400ms */
                }
            }
            else
            {
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_RESET); /* Tắt LED đỏ */
                buzzerIntervalMs = 0; /* Tắt còi */
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_11, GPIO_PIN_RESET);
                buzzerState = false;
            }
        }

        /* TÁC VỤ 2: Điều khiển còi Piezo Buzzer nhấp nháy Non-blocking */
        if (buzzerIntervalMs > 0)
        {
            if (currentMillis - lastBuzzerToggleTime >= buzzerIntervalMs)
            {
                lastBuzzerToggleTime = currentMillis;
                buzzerState = !buzzerState;
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_11, buzzerState ? GPIO_PIN_SET : GPIO_PIN_RESET);
            }
        }

        /* TÁC VỤ 3: Gửi báo cáo định kỳ lên máy tính mỗi 1000ms */
        if (currentMillis - lastPrintTime >= 1000)
        {
            lastPrintTime = currentMillis;
            printf("[GIAM SAT] Nhiet do: %.2f oC | Nguong dat: %.2f oC | Trang thai: %s\r\n",
                   currentTempC, thresholdTempC,
                   (buzzerIntervalMs > 0) ? "QUA NHIET (ALARM ON)" : "AN TOAN (NORMAL)");
        }
    }
}
```

---

## 3.5. "UNDER THE HOOD" & CASE STUDY (THEO GIÁO TRÌNH ARM)

### 3.5.1. Under the Hood (3.3.1): Trôi Nhiệt Điện Áp Tham Chiếu V<sub>REF</sub> & Bù Trừ Sai Số
- **Vấn đề:** Nếu điện áp nguồn V<sub>DD</sub> (đồng thời là V<sub>REF+</sub>) bị dao động (ví dụ sụt áp từ 3.3V xuống 3.1V khi bật loa/motor), kết quả tính toán nhiệt độ sẽ bị sai lệch nghiêm trọng:

$$
V_{in} = \frac{\text{ADC-Val}}{4095} \times 3.1\text{V} \ne \frac{\text{ADC-Val}}{4095} \times 3.3\text{V}
$$

- **Giải pháp phần cứng STM32F4:**
  - STM32F407 tích hợp sẵn kênh điện áp tham chiếu nội **V<sub>REFINT</sub> = 1.21V** ổn định tuyệt đối trước nhiệt độ và nguồn cấp.
  - Bằng cách đọc kênh V<sub>REFINT</sub>, phần mềm có thể tính ngược lại điện áp nguồn thực tế hiện thời V<sub>DDA-actual</sub>:

$$
V_{DDA-actual} = 3.3\text{V} \times \frac{\text{VREFINT-CAL}}{\text{ADC-VREFINT}}
$$

    từ đó triệt tiêu hoàn toàn sai số trôi nhiệt của bộ chuyển đổi ADC!

### 3.5.2. Case Study (3.4.1): Hệ Thống Chống Đóng Băng Cây Trồng (Frost Prevention System)
- **Bối cảnh ứng dụng:** Trong các nông trường nho và cây ăn quả ôn đới, nhiệt độ đêm xuống dưới 0°C sẽ làm nước bên trong tế bào cây đóng băng, phá hủy màng tế bào và làm hỏng toàn bộ vụ mùa trị giá hàng triệu đô la.
- **Giải pháp nhúng trên ARM:**
  - Hệ thống đặt các cảm biến nhiệt độ phân tán khắp trang trại, nối về bộ điều khiển trung tâm.
  - Biến trở xoay chuẩn hóa cho phép nông dân đặt ngưỡng kích hoạt nhạy bén (+1.5°C).
  - Khi nhiệt độ tụt xuống dưới ngưỡng báo động, vi điều khiển kích hoạt hệ thống quạt gió khổng lồ xáo trộn tầng nghịch nhiệt khí quyển và bật các lò sưởi khí hóa lỏng tự động để bảo vệ cây trồng kịp thời.

---

## 3.6. CÂU HỎI ÔN TẬP VÀ BÀI TẬP THIẾT KẾ CHƯƠNG 3

1. **Câu hỏi 1 (Lượng tử hóa ADC):** *Hãy tính toán giá trị số nguyên đọc được từ thanh ghi `ADC1->DR` nếu điện áp ngõ vào tại chân `PA2` là 0.75V (tương ứng 75°C của LM35) với V<sub>REF+</sub> = 3.3V. Sai số lượng tử hóa tối đa là bao nhiêu mili-Volt?*
2. **Câu hỏi 2 (Mạch đệm còi):** *Tại sao không thể nối trực tiếp còi Piezo Buzzer vào chân GPIO của vi điều khiển? Nếu còi Buzzer ăn dòng 45mA, hãy chứng minh rằng transistor NPN 2N2222 với điện trở cực Base $R_B = 1\text{k}\Omega$ hoạt động hoàn toàn ở chế độ bão hòa (Saturation).*
3. **Câu hỏi 3 (Tư duy nhúng):** *Phân tích hậu quả nếu lập trình viên dùng lệnh `HAL_Delay(500)` để tạo chu kỳ nhấp nháy cho còi báo động trong một hệ thống giám sát rò rỉ khí gas nguy cấp.*
4. **Bài tập thiết kế mạch:** *Thiết kế mạch nguyên lý đo mức chất lỏng bằng cảm biến áp suất tương tự ngõ ra 0 – 5V kết nối vào chân `PA1` của STM32F407 (ngõ vào chịu áp tối đa 3.3V). Tính toán cầu phân áp và mạch lọc thông thấp RC.*
