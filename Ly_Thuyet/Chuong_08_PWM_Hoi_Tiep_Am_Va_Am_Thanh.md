# CHƯƠNG 8: QUẢN LÝ THỜI GIAN NÂNG CAO, BĂM XUNG PWM, ĐIỀU KHIỂN HỒI TIẾP ÂM & PHÁT ÂM THANH THOẠI TRÊN STM32F407
*(Biên soạn dựa trên Chapter 8: Advanced Time Management, PWM, Feedback Control & Audio - Arm Education Textbook, hiệu chỉnh chuyên sâu cho STM32F407)*

---

## 8.1. MỤC TIÊU CỦA CHƯƠNG
- **Bối cảnh kiến thức:** Sinh viên đã làm quen với việc đo đạc tín hiệu tương tự (ADC) ở Chương 3 và cơ chế ngắt thời gian thực ở Chương 7. Chương này trang bị kiến thức chuyên sâu về **Khối Timer phần cứng nâng cao của vi điều khiển STM32F407**, làm chủ kỹ thuật **Điều chế độ rộng xung (Pulse Width Modulation - PWM)**, ứng dụng vào điều khiển công suất tải không tiêu hao nhiệt, thiết kế **Hệ thống điều khiển kín có hồi tiếp âm (Negative Feedback Closed-Loop Control)** tự động thích ứng với môi trường, và hiện thực hóa kỹ thuật **Phát âm thanh thoại trực tiếp từ bộ nhớ Flash** bằng sóng mang PWM tốc độ cao kết hợp bộ lọc tích phân tương tự.
- **Mục tiêu chi tiết:**
  1. **Lý thuyết Khối Timer & PWM:** Nắm vững cấu trúc khối Timer trên STM32F407 (Advanced Control Timer `TIM1`/`TIM8`, General-Purpose Timer `TIM2` – `TIM5`), vai trò của thanh ghi bộ đếm `CNT`, bộ chia tần số `PSC`, thanh ghi tự nạp lại `ARR` và thanh ghi so sánh/bắt giữ `CCR`.
  2. **Tính toán & Thiết kế Mạch Ngoại vi:**
     - Thiết kế mạch đệm công suất và tính toán điện trở hạn dòng độc lập cho đèn LED RGB 3 kênh màu (`PD12`, `PD13`, `PD15` qua `TIM4`).
     - Thiết kế mạch cầu phân áp quang trở LDR với điện trở chuẩn kết nối vào chân `PA4` (`ADC1_IN4`) kèm tụ lọc nhiễu cao tần.
     - Thiết kế mạch lọc thông thấp RC tích phân (Low-Pass Filter) và tụ chặn một chiều (DC Blocking Capacitor) để giải điều chế sóng mang PWM 100 kHz thành tín hiệu âm thanh thoại analog phát ra loa mini.
  3. **Lý thuyết Điều khiển Tự động:** Phân tích nguyên lý vòng điều khiển kín có phản hồi âm, sơ đồ khối hệ thống (Set-point, Error, Controller, Actuator, Plant, Sensor), bộ điều khiển tỷ lệ P (Proportional Control), phân tích sai số xác lập (Steady-state error) và cơ chế chống bão hòa (Anti-windup).
  4. **Lập trình Ứng dụng Thực tế (Examples 8.1 – 8.6):**
     - Băm xung PWM điều khiển màu sắc và độ sáng đèn trang trí Smart Home.
     - Vòng lặp điều khiển tự động bù sáng đèn phòng khách theo cường độ ánh sáng môi trường.
     - Trình phục vụ ngắt định thời `TIM6` kết hợp `TIM1` phát câu thoại cảnh báo hỏa hoạn: *"Warning! Fire detected!"* từ mảng âm thanh PCM 8-bit lưu trong bộ nhớ Flash.
  5. **Đo kiểm & Phân tích Dạng sóng:** Sử dụng máy hiện sóng (Oscilloscope) đo kiểm tần số, Duty cycle của xung PWM và phân tích dạng sóng trước/sau mạch lọc RC.

---

## 8.2. CƠ SỞ LÝ THUYẾT CHUYÊN SÂU

### 8.2.1. Kiến trúc Khối Timer Phần cứng trên STM32F407

<p align="center"><img src="assets/ch08/fig08_01_kien_truc_timer_pwm_va_duty_cycle.png" alt="Kiến trúc khối Timer tạo xung PWM và dạng sóng so sánh Duty Cycle 25% với 75%" width="780"/></p>
<p align="center"><em>Hình 8.1: Kiến trúc khối Timer phần cứng tạo xung PWM (f_TIM → PSC → CNT/ARR → CCRx) và dạng sóng điện áp trung bình tại Duty Cycle 25% và 75%.</em></p>

Vi điều khiển STM32F407 tích hợp tới 14 bộ Timer phần cứng độc lập. Trong đó:
- **Timer nâng cao (Advanced-control Timers - `TIM1`, `TIM8`):** Nằm trên bus APB2 (84MHz, xung nhịp Timer nhân đôi lên **168MHz**), bộ đếm 16-bit up/down/center-aligned, hỗ trợ tạo thời gian chết (Dead-time insertion), ngắt phanh khẩn cấp (Break input), chuyên dùng cho biến tần điều khiển động cơ và điều chế âm thanh tốc độ cao.
- **Timer đa dụng (General-purpose Timers - `TIM2` – `TIM5`):** `TIM2` và `TIM5` có bộ đếm 32-bit; `TIM3` và `TIM4` có bộ đếm 16-bit. Nằm trên bus APB1 (42MHz, xung nhịp Timer nhân đôi lên **84MHz**).

#### Công thức toán học tính tần số và chu kỳ PWM:
1. **Tần số xung nhịp bộ đếm (f<sub>CNT</sub>):**

$$
f_{CNT} = \frac{f_{\text{TIM}}}{\text{PSC} + 1}
$$

2. **Tần số ngõ ra của xung PWM (f<sub>PWM</sub>):**

$$
f_{PWM} = \frac{f_{CNT}}{\text{ARR} + 1} = \frac{f_{\text{TIM}}}{(\text{PSC} + 1) \times (\text{ARR} + 1)}
$$

3. **Chu kỳ của xung PWM (T<sub>PWM</sub>):**

$$
T_{PWM} = \frac{1}{f_{PWM}} = \frac{(\text{PSC} + 1) \times (\text{ARR} + 1)}{f_{\text{TIM}}}
$$

4. **Hệ số công tác (Duty Cycle D%):**
   Ở chế độ **PWM Mode 1** (Ngõ ra tích cực mức cao khi CNT < CCR và tích cực mức thấp khi CNT ≥ CCR):

```math
D = \frac{t_{ON}}{T_{PWM}} \times 100\% = \frac{\text{CCR}}{\text{ARR} + 1} \times 100\%
```

5. **Điện áp trung bình hiệu dụng (V<sub>avg</sub>):**

$$
V_{avg} = V_{DD} \times \frac{t_{ON}}{T_{PWM}} = 3.3\text{V} \times \frac{\text{CCR}}{\text{ARR} + 1}
$$

---

### 8.2.2. Cơ sở Lý thuyết Điều chế Độ rộng Xung (PWM) và Năng lượng
Tại sao không dùng điện trở hoặc transistor ở chế độ tuyến tính để điều chỉnh độ sáng đèn hay tốc độ động cơ?
- **Phương pháp tuyến tính (Linear Voltage Drop):** Transistor hoạt động ở chế độ khuếch đại, đóng vai trò như một biến trở phân áp. Điện năng tiêu hao trên transistor thành nhiệt:

$$
P_{loss} = V_{CE} \times I_L = (V_{DD} - V_{load}) \times I_L
$$

  Hiệu suất rất thấp (thường < 40 – 50%), linh kiện tỏa nhiệt dữ dội, đòi hỏi tản nhiệt lớn cồng kềnh.
- **Phương pháp điều chế xung PWM (Switching Mode):** Transistor chỉ hoạt động ở 2 trạng thái giới hạn:
  1. *Trạng thái Đóng (ON / Bão hòa):* V<sub>CE(sat)</sub> ≈ 0.1 – 0.2V → P<sub>loss</sub> ≈ 0.
  2. *Trạng thái Ngắt (OFF / Cắt):* I<sub>C</sub> = 0 → P<sub>loss</sub> = 0.
  - Hiệu suất năng lượng đạt tới **95% – 98%**, gần như không tỏa nhiệt, kích thước mạch siêu nhỏ gọn.

---

### 8.2.3. Cơ sở Lý thuyết Mạch LED RGB & Phối Màu Quang Học
LED RGB tích hợp 3 diode phát quang độc lập: Đỏ (Red - λ ≈ 625nm), Lục (Green - λ ≈ 525nm), Lam (Blue - λ ≈ 470nm) trong cùng một vỏ bọc.

#### Tính toán điện trở hạn dòng độc lập cho từng kênh màu:
Do độ rộng vùng cấm năng lượng (E<sub>g</sub>) của các vật liệu bán dẫn khác nhau, điện áp phân cực thuận V<sub>F</sub> của 3 màu là hoàn toàn khác nhau:
- **Kênh Đỏ (AlInGaP):** V<sub>F,Red</sub> ≈ 1.8V – 2.0V. Dòng định mức an toàn chọn I<sub>F</sub> = 4mA.

$$
R_R = \frac{V_{OH} - V_{F,Red}}{I_F} = \frac{3.3\text{V} - 1.9\text{V}}{0.004\text{A}} = \frac{1.4\text{V}}{0.004\text{A}} = 350\Omega \implies \text{Chọn điện trở chuẩn } 330\Omega.
$$

- **Kênh Lục (InGaN):** V<sub>F,Green</sub> ≈ 3.0V – 3.2V. Chọn I<sub>F</sub> = 3mA (mắt người nhạy cảm với màu xanh lục nhất).

$$
R_G = \frac{V_{OH} - V_{F,Green}}{I_F} = \frac{3.3\text{V} - 3.0\text{V}}{0.003\text{A}} = \frac{0.3\text{V}}{0.003\text{A}} = 100\Omega \implies \text{Chọn điện trở chuẩn } 100\Omega \div 150\Omega.
$$

- **Kênh Lam (InGaN):** V<sub>F,Blue</sub> ≈ 3.0V – 3.2V. Chọn I<sub>F</sub> = 3mA.

$$
R_B = \frac{V_{OH} - V_{F,Blue}}{I_F} = \frac{3.3\text{V} - 3.0\text{V}}{0.003\text{A}} = 100\Omega \implies \text{Chọn điện trở chuẩn } 100\Omega \div 150\Omega.
$$

> [!CAUTION]
> Tuyệt đối không dùng chung một điện trở cho cả 3 chân Anode của LED RGB, vì sụt áp trên các màu khác nhau sẽ làm sai lệch quang thông và có thể phá hỏng kênh màu đỏ có điện áp ngưỡng thấp nhất.

---

### 8.2.4. Cơ sở Lý thuyết Vòng Điều Khiển Kín Có Hồi Tiếp Âm (Closed-Loop Feedback)

<p align="center"><img src="assets/ch08/fig08_02_vong_hoi_tiep_am_ldr_va_pwm_audio_rc.png" alt="Vòng điều khiển kín hồi tiếp âm đèn LED RGB theo quang trở LDR và chuỗi PWM Audio lọc RC" width="780"/></p>
<p align="center"><em>Hình 8.2: Vòng điều khiển kín hồi tiếp âm tự động ổn định độ sáng LED RGB theo quang trở LDR và chuỗi giải điều chế âm thanh PWM 100 kHz qua lọc tích phân RC.</em></p>

Trong hệ thống chiếu sáng thông minh Smart Home, ánh sáng môi trường thay đổi liên tục (mặt trời lặn, kéo rèm cửa, bóng người che). Hệ thống điều khiển vòng hở (Open-loop) chỉ đặt mức sáng cố định và hoàn toàn không biết đèn có đủ sáng hay không.  
Hệ thống **Hồi tiếp âm (Negative Feedback)** liên tục đo lường quang thông thực tế bằng cảm biến và tự động điều chỉnh năng lượng phát ra để triệt tiêu sai lệch:

#### Phương trình toán học bộ điều khiển tỷ lệ (P):
1. **Sai lệch điều khiển (Error):**

$$
e(t) = r(t) - y(t)
$$

   - Nếu e(t) > 0 (Phòng tối hơn mức đặt): Hệ thống cần **tăng** Duty Cycle của PWM.
   - Nếu e(t) < 0 (Phòng sáng hơn mức đặt): Hệ thống cần **giảm** Duty Cycle của PWM.
2. **Tín hiệu điều khiển bù trừ:**

$$
u(t) = u(t-1) + K_p \times e(t)
$$

3. **Khâu giới hạn bão hòa (Anti-windup Saturation Clamping):**
   Do thanh ghi `CCR` của `TIM4` chỉ nhận giá trị từ 0 – ARR (0 – 999):

```math
u_{clamped}(t) = \begin{cases}
999, & \text{nếu } u(t) > 999 \\
0, & \text{nếu } u(t) < 0 \\
u(t), & \text{trong các trường hợp còn lại}
\end{cases}
```

#### Mạch phân áp cảm biến quang trở LDR (Light Dependent Resistor):
Quang trở chế tạo từ vật liệu chất bán dẫn Cadmium Sulfide (CdS). Khi photon ánh sáng chiếu vào, các cặp electron-lỗ trống được giải phóng làm giảm điện trở của LDR:
- Trong bóng tối: R<sub>dark</sub> > 1 MΩ.
- Dưới ánh sáng phòng tiêu chuẩn (300 – 500 lux): R<sub>light</sub> ≈ 5 kΩ – 10 kΩ.
- Dưới ánh sáng đèn flash mạnh (> 2000 lux): R<sub>bright</sub> < 1 kΩ.

Mạch phân áp với điện trở chuẩn $R_1 = 10\text{ k}\Omega$:

$$
V_{ADC} = 3.3\text{V} \times \frac{R_1}{R_{LDR} + R_1}
$$

- Khi phòng tối: R<sub>LDR</sub> ≫ R<sub>1</sub> → V<sub>ADC</sub> → 0V (Giá trị số ADC xấp xỉ 0 – 500).
- Khi phòng sáng: R<sub>LDR</sub> ≪ R<sub>1</sub> → V<sub>ADC</sub> → 3.3V (Giá trị số ADC xấp xỉ 3500 – 4095).

---

### 8.2.5. Cơ sở Lý thuyết Phát Âm Thanh Số PWM & Mạch Lọc Tích Phân RC

#### 1. Định lý lấy mẫu Nyquist-Shannon & Âm thanh thoại PCM:
- Tín hiệu âm thanh giọng nói của con người có dải phổ tần số hữu ích từ 300 Hz đến 3.4 kHz.
- Theo định lý Nyquist-Shannon, để khôi phục toàn vẹn tín hiệu mà không bị méo chồng phổ (Aliasing), tần số lấy mẫu phải thỏa mãn:

$$
f_s \ge 2 \times f_{max} = 2 \times 3.4\text{ kHz} = 6.8\text{ kHz}
$$

- → **Chuẩn viễn thông chọn f<sub>s</sub> = 8 kHz** (Chu kỳ lấy mẫu $T_s = \frac{1}{8000\text{ Hz}} = 125\mu s$).
- Mỗi mẫu âm thanh được lượng tử hóa thành số nguyên 8-bit không dấu (0 – 255), mức tĩnh lặng (Silence) nằm ở điểm giữa 128.

#### 2. Kỹ thuật điều chế sóng mang PWM cao tần (100 kHz):
- Nếu băm xung PWM ở tần số thấp (8 kHz), tai người sẽ nghe thấy tiếng rít chói tai rất khó chịu.
- Ta đẩy tần số sóng mang PWM lên f<sub>carrier</sub> = 100 kHz (chu kỳ T<sub>carrier</sub> = 10µ s), hoàn toàn nằm ngoài giới hạn thính giác của tai người (< 20 kHz).
- Cứ mỗi chu kỳ 125µ s (8 kHz), ngắt `TIM6` sẽ cập nhật độ rộng xung của sóng mang `TIM1` một lần theo biên độ mẫu âm thanh hiện thời.

#### 3. Nguyên lý Mạch Lọc Thông Thấp RC Tích Phân (Low-Pass Filter):
Theo chuỗi Fourier, một chuỗi xung vuông PWM có độ rộng t<sub>ON</sub> bao gồm:
- Thành phần một chiều biến thiên theo âm thanh (Baseband Audio Component): $\overline{v(t)} = V_{DD} \times \frac{CCR(t)}{ARR+1}$.
- Các sóng hài cao tần của sóng mang: f<sub>c</sub>, 2f<sub>c</sub>, 3f<sub>c</sub>, … (100 kHz, 200 kHz, …).

Mạch lọc thông thấp RC tích phân đóng vai trò như một bộ tính trung bình tương tự (Analog Averager):
- Hàm truyền đạt miền Laplace:

$$
H(s) = \frac{V_{out}(s)}{V_{in}(s)} = \frac{\frac{1}{sC}}{R + \frac{1}{sC}} = \frac{1}{1 + sRC}
$$

- Tần số cắt (-3dB):

$$
f_c = \frac{1}{2\pi R C}
$$

  - Chọn $R = 1\text{ k}\Omega$, $C = 100\text{ nF} = 0.1\mu\text{F}$:

$$
f_c = \frac{1}{2\pi \times 1000 \times 100 \times 10^{-9}} \approx 1{,}591\text{ Hz} \approx 1.6\text{ kHz}.
$$

  - **Độ suy hao tại tần số sóng mang 100 kHz:**

$$
\lvert H(j\omega) \rvert = \frac{1}{\sqrt{1 + (\frac{f}{f_c})^2}} = \frac{1}{\sqrt{1 + (\frac{100{,}000}{1591})^2}} \approx \frac{1}{62.8} \approx 0.0159 \implies -36\text{ dB}.
$$

    *(Sóng mang 100 kHz bị triệt tiêu hơn 98.4%, biến thành tín hiệu điện áp analog mượt mà).*

#### 4. Tụ chặn một chiều (DC Blocking Capacitor):
Tín hiệu sau mạch lọc RC có thành phần một chiều $V_{DC} = 3.3\text{V} / 2 = 1.65\text{V}$. Nếu nối thẳng vào loa 8Ω:

$$
I_{DC} = \frac{1.65\text{V}}{8\Omega} \approx 206\text{mA}
$$

Dòng điện này làm cuộn dây loa bị nung nóng cháy cuộn voice coil và gây quá tải chân vi điều khiển.  
→ **Bắt buộc mắc nối tiếp tụ điện C<sub>block</sub> = 10 µF – 100 µF để ngăn dòng một chiều, chỉ cho dòng điện âm thanh xoay chiều đi qua loa!**

---

### 8.2.5. Bản Đồ Thanh Ghi Cốt Lõi Khối Timer PWM (`TIM1`, `TIM4`, `TIM6`) Trên STM32F407

Hiểu rõ cơ chế thanh ghi bóng (*Shadow Registers / Preload*) giúp tránh hoàn toàn hiện tượng xung PWM bị méo cạnh (*Glitch*) khi thay đổi độ rộng xung liên tục trong vòng điều khiển hồi tiếp hoặc phát âm thanh 8 kHz:

| Thanh ghi | Trường bit trọng tâm | Quyền | Chức năng điều khiển & Lưu ý kỹ thuật |
| :--- | :--- | :---: | :--- |
| `TIMx_CR1` | `ARPE` (bit 7), `DIR` (bit 4), `CEN` (bit 0) | R/W | Bật bộ đếm (`CEN`), chọn đếm lên/xuống (`DIR`), bật bộ đệm nạp trước cho `ARR` (`ARPE = 1`). |
| `TIMx_PSC` | `PSC[15:0]` | R/W | Bộ chia trước 16-bit (`1..65536`); tần số đếm thực f<sub>CNT</sub> = f<sub>TIM</sub> / (PSC + 1). |
| `TIMx_ARR` | `ARR[15:0]` (32-bit ở `TIM2/5`) | R/W | Giá trị tự nạp lại xác định chu kỳ PWM: T<sub>PWM</sub> = (ARR + 1) / f<sub>CNT</sub>. |
| `TIMx_CCMR1/2` | `OCxM[2:0]`, `OCxPE` (Preload) | R/W | Chọn chế độ `110` (**PWM Mode 1**). Bật `OCxPE = 1` để giá trị mới ghi vào `CCRx` chỉ có hiệu lực tại sự kiện cập nhật chu kỳ tiếp theo (*Update Event*), **chống méo xung giữa chu kỳ**. |
| `TIMx_CCER` | `CCxP` (cực tính), `CCxE` (bật kênh) | R/W | Bật xuất tín hiệu PWM ra chân vật lý (`CCxE = 1`) và chọn cực tính cao/thấp (`CCxP`). |
| `TIMx_CCR1..4` | `CCRx[15:0]` | R/W | Thanh ghi so sánh trực tiếp quyết định hệ số chu kỳ Duty Cycle của từng kênh độc lập. |
| `TIM1_BDTR` | `MOE` (bit 15 — *Main Output Enable*) | R/W | **Riêng Advanced Timer (`TIM1`, `TIM8`):** bắt buộc phải đặt `MOE = 1` (HAL tự thực hiện trong `HAL_TIM_PWM_Start`) thì chân `PA8` mới thực sự xuất xung PWM! |
| `TIM6_DIER` / `SR` | `UIE` (bit 0), `UIF` (bit 0) | R/W | Bật ngắt tràn chu kỳ (`UIE`) và cờ báo ngắt (`UIF`) trên Basic Timer `TIM6` nuôi nhịp phát âm thanh 8 kHz. |

### 8.2.6. Chất Lượng Âm Thanh Số (SQNR) và Tiêu Chuẩn Ổn Định Vòng Kín Hồi Tiếp

1. **Tỷ số tín hiệu trên nhiễu lượng tử (SQNR — Signal-to-Quantization-Noise Ratio):** Khi số hóa tín hiệu âm thanh liên tục bằng N bit lượng tử hóa tuyến tính (PCM), sai số làm tròn tạo ra nền nhiễu lượng tử có tỷ số SNR lý thuyết xác định theo công thức kinh điển:

$$
\text{SQNR}_{\text{dB}} \approx 6.02 \cdot N + 1.76\text{ dB}
$$

Với chuẩn **PCM 8-bit (`N = 8`)**, SQNR đạt ≈ **49.9 dB** — vượt chuẩn thoại điện thoại truyền thống, hoàn toàn đủ rõ cho thông báo cảnh báo cháy nổ trong khi dung lượng lưu trữ chỉ tốn đúng **8 KB cho mỗi giây âm thanh** ở tần số lấy mẫu 8 kHz (dễ dàng lưu trữ trực tiếp 10–30 giây thoại ngay trên bộ nhớ Flash 512 KB của STM32F407VET6 mà không cần thẻ nhớ ngoài).

2. **Tiêu chuẩn chọn hệ số khuếch đại K<sub>p</sub> trong vòng điều khiển hồi tiếp độ sáng:**
   - Nếu chọn **K<sub>p</sub> quá nhỏ:** hệ thống đáp ứng chậm chạp khi độ sáng môi trường thay đổi đột ngột và để lại sai số xác lập lớn.
   - Nếu chọn **K<sub>p</sub> quá lớn:** mỗi bước hiệu chỉnh vượt quá điểm đặt (*Overshoot*), khiến đèn LED nhấp nháy dao động liên tục qua lại quanh ngưỡng mục tiêu (hiện tượng *Hunting*).
   - Thực nghiệm chuẩn kỹ thuật: bắt đầu từ K<sub>p</sub> = 0.05, tăng dần theo bước 0.05 kết hợp **vùng chết (Deadband ±20 đơn vị ADC)** và chu kỳ lấy mẫu cố định `T_s = 20–50 ms` cho đến khi hệ thống đạt thời gian xác lập < 0.5 s mà không dao động.

### 8.2.7. Ví Dụ Tính Toán Thiết Kế Tham Khảo

**Ví dụ tính toán 8.1 (Thiết kế bộ Timer PWM điều khiển LED RGB tần số 2 kHz, độ phân giải 0.1%):** *Sử dụng `TIM4` trên bus `APB1` (f<sub>TIM4</sub> = 2 × 42 MHz = 84 MHz). Yêu cầu tần số PWM f<sub>PWM</sub> = 2 kHz và độ phân giải 1000 bậc (`0.1%` mỗi nấc). Tính giá trị `PSC`, `ARR` và giá trị `CCR1` để đặt độ sáng LED Đỏ ở mức `35%`.*

**Lời giải:**
- Để đạt độ phân giải 1000 bậc (`0.1%`), chọn `ARR + 1 = 1000` → **`ARR = 999`**.
- Tính hệ số chia trước `PSC`:

```math
\text{PSC} + 1 = \frac{f_{\text{TIM4}}}{f_{\text{PWM}} \times (\text{ARR} + 1)} = \frac{84{,}000{,}000}{2{,}000 \times 1{,}000} = 42 \implies \text{PSC} = 41
```

- Giá trị nạp vào thanh ghi `TIM4->CCR1` cho Duty Cycle `35%`: **`CCR1 = 0.35 × 1000 = 350`**.

**Ví dụ tính toán 8.2 (Ngân sách bộ nhớ Flash & Tải CPU khi phát âm thanh thoại 8 kHz):** *Hệ thống cần phát câu cảnh báo thoại *"Cảnh báo phát hiện rò rỉ khí gas"* dài `6.5 giây` ở chuẩn PCM 8-bit, tần số lấy mẫu 8 kHz. Giả sử mỗi lần thực thi ngắt `TIM6` (nạp mẫu vào `TIM1->CCR1`) tiêu tốn `45 chu kỳ CPU` ở xung nhịp 168 MHz. Hãy tính dung lượng Flash chiếm dụng và tỷ lệ phần trăm tải CPU.*

**Lời giải:**
- Dung lượng bộ nhớ Flash cần thiết (lưu trong phân vùng `.rodata` bằng `const uint8_t`):

$$
\text{Size}_{\text{Flash}} = 8{,}000\text{ mẫu/s} \times 6.5\text{ s} \times 1\text{ byte/mẫu} = 52{,}000\text{ byte} \approx 50.8\text{ KB}
$$

(Chỉ chiếm khoảng **9.9%** trong tổng số 512 KB Flash của STM32F407VET6).
- Tải CPU do trình ngắt phát âm thanh 8 kHz gây ra:

```math
\text{CPU Load} = \frac{8{,}000\text{ ngắt/s} \times 45\text{ chu kỳ/ngắt}}{168{,}000{,}000\text{ chu kỳ/s}} \times 100\% \approx 0.214\%
```

Tải CPU chỉ **0.21%**, chứng minh kiến trúc Dual-Timer PWM DAC giải phóng hơn 99.7% năng lực xử lý cho các tác vụ giám sát an ninh, OLED, BLE và Web Server chạy đồng thời.

---

## 8.3. SƠ ĐỒ NGUYÊN LÝ & SƠ ĐỒ ĐẤU NỐI CHÂN CHI TIẾT

### 8.3.1. Sơ đồ mạch nguyên lý điện tử (Schematics)

<p align="center"><img src="assets/ch08/fig08_03_so_do_mach_led_rgb_ldr_va_loa_pwm_rc.png" alt="Sơ đồ mạch đèn LED RGB 3 kênh TIM4, cầu phân áp quang trở LDR và mạch lọc RC loa thoại" width="780"/></p>
<p align="center"><em>Hình 8.3: Sơ đồ mạch nguyên lý hoàn chỉnh Chương 8: LED RGB 3 kênh TIM4, cầu phân áp quang trở LDR vào ADC1 và mạch lọc thông thấp RC + tụ chặn DC lái loa thoại.</em></p>

---

### 8.3.2. Bảng Phân Bổ Chân Toàn Diện Trên STM32F407 (Master Pinout Table)

| Tên Chân STM32 | Tên Tín Hiệu Ngoại Vi | Chức Năng Phần Cứng / Alternate Function | Cấu Hình Trên STM32CubeMX | Kết Nối Linh Kiện Ngoại Vi | Mức Điện Áp & Lưu Ý An Toàn |
| :---: | :---: | :---: | :---: | :--- | :--- |
| `PD12` | `PWM_RED` | `TIM4_CH1` (AF2) | Alternate Function Push-Pull, Very High Speed | Nối qua trở 330Ω vào cực Anode Đỏ LED RGB | 3.3V, dòng I<sub>F</sub> ≈ 4mA an toàn |
| `PD13` | `PWM_GREEN` | `TIM4_CH2` (AF2) | Alternate Function Push-Pull, Very High Speed | Nối qua trở 120Ω vào cực Anode Lục LED RGB | 3.3V, dòng I<sub>F</sub> ≈ 3mA an toàn |
| `PD15` | `PWM_BLUE` | `TIM4_CH4` (AF2) | Alternate Function Push-Pull, Very High Speed | Nối qua trở 120Ω vào cực Anode Lam LED RGB | 3.3V, dòng I<sub>F</sub> ≈ 3mA an toàn |
| `PA4` | `LDR_SENSE` | `ADC1_IN4` (Analog) | Analog Mode (No pull-up / No pull-down) | Nối vào điểm giữa cầu phân áp LDR và trở 10kΩ | 0 – 3.3V, tuyệt đối không vượt 3.3V |
| `PE9` | `AUDIO_PWM` | `TIM1_CH1` (AF1) | Alternate Function Push-Pull, High Speed | Nối vào mạch lọc thông thấp RC (1kΩ + 100nF) | Tần số sóng mang 100 kHz, biên độ 3.3V<sub>pp</sub> |
| `PA2` | `USART2_TX` | `USART2_TX` (AF7) | Alternate Function Push-Pull | Kênh truyền dữ liệu giám sát lên PC | Mức logic 3.3V |
| `PA3` | `USART2_RX` | `USART2_RX` (AF7) | Alternate Function Open-Drain / Push-Pull | Nhận lệnh điều khiển từ PC | Mức logic 3.3V |
| `3V3` | `VDD` | Nguồn cấp 3.3V | Power Supply | Cấp nguồn cho cầu phân áp LDR | Dòng cấp tối đa theo mạch nạp |
| `GND` | `VSS` | Mass hệ thống | Power Ground | Nối chung mass: STM32, LED RGB, LDR, Mạch lọc Loa | Bắt buộc chung mass toàn mạch |

---

## 8.4. HIỆN THỰC HÓA CHI TIẾT CÁC VÍ DỤ TỪ EXAMPLE 8.1 ĐẾN 8.6 TRÊN STM32F407

### 8.4.1. Cấu hình STM32CubeMX
1. **Khối TIM4 (Timer PWM Đa Kênh Cho LED RGB):**
   - Bus APB1 ($42\text{ MHz} \implies f_{TIM4} = 84\text{ MHz}$).
   - Chọn Channel 1, 2, 4 là **PWM Generation CHx**.
   - `Prescaler = 83` $\implies f_{CNT} = \frac{84\text{ MHz}}{84} = 1\text{ MHz}$.
   - `Counter Period (ARR) = 999` $\implies f_{PWM} = \frac{1\text{ MHz}}{1000} = 1\text{ kHz}$.
   - `PWM Mode = PWM mode 1`, `CH Polarity = High`.
2. **Khối TIM1 (Timer Nâng Cao Sóng Mang Âm Thanh 100kHz):**
   - Bus APB2 ($84\text{ MHz} \implies f_{TIM1} = 168\text{ MHz}$).
   - Chọn Channel 1 là **PWM Generation CH1** trên chân `PE9`.
   - `Prescaler = 0` $\implies f_{CNT} = 168\text{ MHz}$.
   - `Counter Period (ARR) = 1679` $\implies f_{PWM} = \frac{168\text{ MHz}}{1680} = 100\text{ kHz}$.
3. **Khối TIM6 (Timer Cơ Bản Định Thời Ngắt Nạp Mẫu Âm Thanh 8kHz):**
   - Bus APB1 ($f_{TIM6} = 84\text{ MHz}$).
   - `Prescaler = 83` $\implies f_{CNT} = 1\text{ MHz}$.
   - `Counter Period (ARR) = 124` $\implies f_{IT} = \frac{1\text{ MHz}}{125} = 8\text{ kHz}$ (Chu kỳ 125µ s).
   - Bật **TIM6 global interrupt** trong NVIC.

---

### 8.4.2. Xây Dựng Từng Khối Chức Năng Độc Lập (Từ PWM Đơn Kênh Đến Vòng Kín & Âm Thanh)

Ba ứng dụng trọng tâm của Timer PWM trong hệ thống Smart Home (chiếu sáng RGB, ổn định ánh sáng vòng kín, phát tiếng nói cảnh báo) được xây dựng tuần tự từ **4 đoạn mã ngắn độc lập** trước khi tổng hợp ở Mục `8.4.3`:

| Bước | Tên hàm / Khối chức năng | Công năng riêng trong hệ thống Smart Home | Cơ sở lý thuyết áp dụng |
| :---: | :--- | :--- | :--- |
| **Bước 1** | `PWM_SetDutyPermille()` (Ex 8.1) | Điều chỉnh độ sáng 1 kênh LED tuyến tính theo độ phân giải 0.1% (`0..1000`). | Thanh ghi so sánh `TIM4->CCRx` ở chế độ PWM Mode 1 (`ARR = 999`). |
| **Bước 2** | `RGB_SetColor()` (Ex 8.2–8.4) | Pha trộn 3 kênh Đỏ–Lục–Lam chỉ thị màu trạng thái an ninh phòng. | Phối hợp đồng bộ 3 kênh `CH1–CH3` dùng chung bộ đếm `TIM4`. |
| **Bước 3** | `LightLoop_ComputeP()` (Ex 8.5) | Tính một bước điều khiển tỷ lệ P giữ độ sáng phòng ổn định theo quang trở LDR. | Vòng hồi tiếp âm `e = r − y`, vùng chết *Deadband* và kẹp bão hòa. |
| **Bước 4** | `Audio_NextSampleStep()` (Ex 8.6) | Đẩy từng mẫu thoại PCM 8-bit từ Flash vào `TIM1->CCR1` mỗi 125 µs (8 kHz). | Kiến trúc Dual-Timer PWM DAC (`TIM1` 100 kHz + `TIM6` 8 kHz). |
| **Tổng hợp** | Mã nguồn hoàn chỉnh Chương 8 | Hợp nhất 3 phân hệ PWM cùng vận hành đồng thời trên STM32F407. | Quản lý đa bộ định thời độc lập `TIM1`, `TIM4`, `TIM6`. |

#### Bước 1 (Chức năng cơ sở — Ex 8.1): Điều khiển độ sáng tuyến tính 1 kênh PWM

- **Công năng trong hệ thống:** Cung cấp hàm điều chỉnh công suất trung bình cấp cho LED với khâu kẹp giới hạn an toàn `0..1000` (tương ứng 0%–100%).

```c
void PWM_SetDutyPermille(TIM_HandleTypeDef *htim, uint32_t channel, uint16_t permille)
{
    if (permille > 1000U) permille = 1000U;
    __HAL_TIM_SET_COMPARE(htim, channel, permille);
}
```

#### Bước 2 (Chức năng hiển thị trực quan — Ex 8.2–8.4): Pha trộn màu sắc LED RGB 3 kênh

- **Công năng trong hệ thống:** Ánh xạ trạng thái ngôi nhà thành màu ánh sáng trực quan (Xanh lá = An toàn, Vàng = Đang cài đặt, Đỏ = Báo cháy).

```c
void RGB_SetColor(uint16_t red, uint16_t green, uint16_t blue)
{
    PWM_SetDutyPermille(&htim4, TIM_CHANNEL_1, red);   /* PD12 - Đỏ */
    PWM_SetDutyPermille(&htim4, TIM_CHANNEL_2, green); /* PD13 - Lục */
    PWM_SetDutyPermille(&htim4, TIM_CHANNEL_3, blue);  /* PD14 - Lam */
}
```

#### Bước 3 (Chức năng điều khiển tự động — Ex 8.5): Một bước tính của bộ điều khiển hồi tiếp âm P

- **Công năng trong hệ thống:** Tự động tăng độ sáng đèn khi trời tối và giảm độ sáng khi có ánh nắng, duy trì độ rọi ổn định quanh giá trị đặt `setPoint` mà không dao động *Hunting*.

```c
uint16_t LightLoop_ComputeP(uint16_t currentDuty, uint16_t setPoint, uint16_t measuredLdr)
{
    int32_t error = (int32_t)setPoint - (int32_t)measuredLdr;
    if (error > -25 && error < 25) return currentDuty; /* Vùng chết chống nhấp nháy */

    int32_t nextDuty = (int32_t)currentDuty + (error / 10); /* Hệ số Kp = 0.1 */
    if (nextDuty < 0)    nextDuty = 0;
    if (nextDuty > 1000) nextDuty = 1000;
    return (uint16_t)nextDuty;
}
```

#### Bước 4 (Chức năng cảnh báo giọng nói — Ex 8.6): Nạp 1 mẫu âm thanh PCM vào sóng mang PWM 100 kHz

- **Công năng trong hệ thống:** Chuyển từng byte mẫu thoại 8-bit (`0..255`) sang độ rộng xung `TIM1->CCR1` (`0..1679`) đúng nhịp 8 kHz để mạch lọc RC tái tạo âm thanh cảnh báo cháy.

```c
void Audio_OutputSample8Bit(uint8_t sample8)
{
    /* Quy đổi tuyến tính dải [0..255] sang [0..1679] không dùng phép chia float */
    uint32_t ccrVal = ((uint32_t)sample8 * 1680U) / 255U;
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, ccrVal);
}
```

### 8.4.3. Tổng Hợp Mã Nguồn Hoàn Chỉnh Của Chương (Examples 8.1 – 8.6)

#### 1. Điều khiển Pha Trộn Màu Sắc LED RGB (Examples 8.1 – 8.4)

**Cơ sở lý thuyết & nguyên lý phần cứng:** Ba kênh độc lập của bộ định thời `TIM4` (`CH1`–`CH3` trên `PD12`–`PD14`) cùng chia sẻ bộ đếm `CNT` (tần số PWM 1 kHz, `ARR = 999`) nhưng sở hữu ba thanh ghi so sánh riêng biệt `CCR1`, `CCR2`, `CCR3`. Việc ghi giá trị từ `0` đến `1000` vào từng thanh ghi `CCR` thông qua macro `__HAL_TIM_SET_COMPARE()` điều biến trực tiếp tỷ số chu kỳ (*Duty Cycle*) của từng kênh màu Đỏ–Lục–Lam mà không tiêu tốn chu kỳ CPU.

```c
#include "main.h"

extern TIM_HandleTypeDef htim4;

/* Thiết lập giá trị Duty Cycle cho 3 kênh màu (0 - 999) */
void RGB_SetColor(uint16_t red, uint16_t green, uint16_t blue)
{
    /* Kẹp giới hạn an toàn */
    if (red > 999) red = 999;
    if (green > 999) green = 999;
    if (blue > 999) blue = 999;

    __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_1, red);   /* PD12: Red */
    __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_2, green); /* PD13: Green */
    __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_4, blue);  /* PD15: Blue */
}

/* Các preset màu sắc chuẩn */
void RGB_ShowPresets(void)
{
    /* Màu Đỏ cảnh báo nguy cấp */
    RGB_SetColor(999, 0, 0);
    HAL_Delay(1000);

    /* Màu Xanh lục an toàn */
    RGB_SetColor(0, 999, 0);
    HAL_Delay(1000);

    /* Màu Vàng hổ phách (Đỏ + Lục) */
    RGB_SetColor(999, 450, 0);
    HAL_Delay(1000);

    /* Màu Tím mộng mơ (Đỏ + Lam) */
    RGB_SetColor(800, 0, 800);
    HAL_Delay(1000);

    /* Màu Trắng trung tính */
    RGB_SetColor(999, 999, 999);
    HAL_Delay(1000);
}
```

---

#### 2. Vòng Điều Khiển Kín Hồi Tiếp Âm Độ Sáng Đèn (Example 8.5)

**Cơ sở lý thuyết & luật điều khiển tỷ lệ (P-Control):** Tại mỗi chu kỳ trích mẫu cố định, hệ thống đo độ sáng thực tế y(t) từ mạch phân áp quang trở LDR qua `ADC1`, tính sai lệch e(t) = r(t) − y(t) so với ngưỡng đặt r(t), cập nhật biến điều khiển u(t) = u(t−1) + K<sub>p</sub> · e(t), áp dụng khâu kẹp bão hòa trong đoạn `[0, 999]` rồi nạp vào thanh ghi `CCR` của `TIM4` để tự động giữ ổn định ánh sáng phòng.

```c
extern ADC_HandleTypeDef hadc1;

/* Đọc giá trị tương tự từ quang trở LDR (PA4) */
uint32_t LDR_ReadRaw(void)
{
    HAL_ADC_Start(&hadc1);
    HAL_ADC_PollForConversion(&hadc1, 10);
    uint32_t val = HAL_ADC_GetValue(&hadc1);
    HAL_ADC_Stop(&hadc1);
    return val;
}

/* Vòng điều khiển hồi tiếp tỷ lệ P chạy định kỳ mỗi 50ms */
void ClosedLoop_LightingControl_Task(void)
{
    static uint32_t lastRun = 0;
    if (HAL_GetTick() - lastRun < 50) return;
    lastRun = HAL_GetTick();

    /* Đặt mức quang thông mong muốn (Set-point: mức ADC tương ứng ánh sáng phòng chuẩn) */
    const int32_t SETPOINT = 2000;
    static int32_t currentDuty = 500;
    const float Kp = 0.4f; /* Hệ số khuếch đại tỷ lệ */

    /* 1. Đo lường giá trị thực tế (Feedback) */
    int32_t currentLight = (int32_t)LDR_ReadRaw();

    /* 2. Tính sai số e = Setpoint - Feedback */
    /* Khi trời tối: currentLight giảm < SETPOINT -> error > 0 -> Cần TĂNG đèn */
    int32_t error = SETPOINT - currentLight;

    /* 3. Tác động điều khiển bù trừ */
    currentDuty += (int32_t)(Kp * (float)error);

    /* 4. Giới hạn chống bão hòa (Anti-windup Saturation) */
    if (currentDuty > 999) currentDuty = 999;
    if (currentDuty < 0)   currentDuty = 0;

    /* 5. Cập nhật ra cả 3 kênh LED trắng */
    RGB_SetColor((uint16_t)currentDuty, (uint16_t)currentDuty, (uint16_t)currentDuty);
}
```

---

#### 3. Phát Âm Thanh Thoại Cảnh Báo Bằng Sóng Mang PWM 100kHz & Ngắt TIM6 (Example 8.6)

**Cơ sở lý thuyết & kiến trúc Dual-Timer PWM DAC:** Mảng mẫu âm thanh PCM 8-bit (`const uint8_t[]`) được lưu cố định trong bộ nhớ Flash. Bộ định thời cơ bản `TIM6` kích phát ngắt định kỳ đúng tần số lấy mẫu 8 kHz (chu kỳ 125 µs); mỗi lần vào `HAL_TIM_PeriodElapsedCallback()`, ISR đọc một mẫu tiếp theo, quy đổi sang thang `0..1679` và ghi vào thanh ghi `TIM1->CCR1` đang phát sóng mang PWM 100 kHz, sau đó mạch lọc thông thấp RC và tụ chặn DC tái tạo lại sóng âm tương tự ra loa.

```c
extern TIM_HandleTypeDef htim1;
extern TIM_HandleTypeDef htim6;

/* Mảng dữ liệu mẫu âm thanh PCM 8-bit lưu trong Flash (Giọng nói hoặc còi báo cháy) */
#define AUDIO_SAMPLE_COUNT 16000 /* 2 giây âm thanh ở 8kHz */
extern const uint8_t fireAlarmVoiceData[AUDIO_SAMPLE_COUNT];

static volatile uint32_t audioPtr = 0;
static volatile uint8_t isAudioPlaying = 0;

void Audio_StartPlayback(void)
{
    audioPtr = 0;
    isAudioPlaying = 1;
    HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1); /* Bật sóng mang 100kHz */
    HAL_TIM_Base_Start_IT(&htim6);            /* Bật ngắt nạp mẫu 8kHz */
}

void Audio_StopPlayback(void)
{
    isAudioPlaying = 0;
    HAL_TIM_Base_Stop_IT(&htim6);
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, 0);
    HAL_TIM_PWM_Stop(&htim1, TIM_CHANNEL_1);
}

/* ISR ngắt định thời chính xác mỗi 125us của TIM6 */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
    if (htim->Instance == TIM6)
    {
        if (isAudioPlaying)
        {
            /* Đọc mẫu PCM 8-bit (0 - 255) từ Flash */
            uint8_t sample = fireAlarmVoiceData[audioPtr++];

            /* Ánh xạ sang thang đo CCR1 của TIM1 (ARR = 1679) */
            uint32_t ccrVal = (uint32_t)sample * 1679 / 255;
            __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, ccrVal);

            /* Hết đoạn âm thanh */
            if (audioPtr >= AUDIO_SAMPLE_COUNT)
            {
                audioPtr = 0; /* Lặp lại hoặc dừng */
            }
        }
    }
}
```

---

## 8.5. "UNDER THE HOOD" & CASE STUDY (THEO GIÁO TRÌNH ARM)

### 8.5.1. Under the Hood (8.3.1): Phân Tích Độ Ổn Định & Hiện Tượng Dao Động (Hunting)
- **Sai số xác lập (Steady-state Error):** Khi chỉ sử dụng bộ điều khiển tỷ lệ P, luôn tồn tại một khoảng sai số tĩnh giữa giá trị thực tế và điểm đặt (e<sub>ss</sub> ≠ 0). Nếu tăng hệ số K<sub>p</sub> quá lớn để giảm sai số này, hệ thống sẽ rơi vào trạng thái mất ổn định: Đèn LED liên tục chớp nháy tăng giảm dữ dội (hiện tượng Hunting / Chattering).
- **Bộ điều khiển PI:** Trong các hệ thống chiếu sáng cao cấp, người ta bổ sung khâu tích phân (Integral):

$$
u(t) = K_p e(t) + K_i \int e(t) dt
$$

  Khâu tích phân tích lũy sai số theo thời gian để triệt tiêu hoàn toàn sai số xác lập về 0.

### 8.5.2. Case Study (8.4.1): Hệ Thống Đèn Xe Đạp Thông Minh Đô Thị (Smart City Bike Lights)
- **Bối cảnh kỹ thuật:** Đèn xe đạp thông minh hiện đại phải tối ưu hóa năng lượng pin tối đa nhưng vẫn đảm bảo an toàn tuyệt đối trong giao thông đô thị ban đêm.
- **Giải pháp nhúng trên ARM:**
  1. *Cảm biến ánh sáng:* Tự động phát hiện khi xe đi vào hầm tối hoặc lúc hoàng hôn để bật đèn pha tự động.
  2. *Gia tốc kế 3 trục (qua I2C/SPI):* Khi người đi xe đạp bóp phanh, gia tốc âm kích hoạt ngắt phần cứng → Khối Timer lập tức tăng Duty Cycle đèn đỏ phía sau lên 100% và nhấp nháy tần số 10 Hz để cảnh báo phương tiện phía sau như đèn phanh ô tô.
  3. *Tối ưu năng lượng:* Khi xe dừng đỗ quá 2 phút không có rung động, vi điều khiển tự động đưa Timer và CPU vào chế độ ngủ sâu (Stop Mode), giảm dòng tiêu thụ xuống dưới 10µA.

---

## 8.6. CÂU HỎI ÔN TẬP VÀ BÀI TẬP THIẾT KẾ CHƯƠNG 8

1. **Câu hỏi 1 (Tính toán Timer):** *Trên STM32F407, khối `TIM3` nằm trên bus APB1 (42 MHz). Hãy tính giá trị cần nạp vào thanh ghi `PSC` và `ARR` để tạo ra xung PWM có tần số đúng 20 kHz (tần số không nghe được) với độ phân giải Duty Cycle là 500 mức.*
2. **Câu hỏi 2 (Mạch điện tử):** *Tại sao trong mạch phát âm thanh PWM, nếu tháo bỏ tụ chặn một chiều $C_{block} = 10\mu\text{F}$ thì cuộn dây của loa mini sẽ bị nóng và âm thanh bị rè méo nghiêm trọng?*
3. **Câu hỏi 3 (Lý thuyết điều khiển):** *Vẽ sơ đồ khối của hệ thống điều khiển nhiệt độ phòng sử dụng cảm biến DS18B20 và quạt làm mát PWM. Chỉ rõ các thành phần: Set-point, Error, Controller, Actuator, Plant, và Sensor.*
4. **Bài tập thiết kế lớn:** *Thiết kế mạch nguyên lý và viết mã nguồn chương trình điều khiển quạt tản nhiệt 12VDC / 0.5A sử dụng MOSFET kênh N IRF540N, cách ly quang qua Opto PC817, điều khiển tốc độ quạt tỷ lệ thuận theo nhiệt độ đo được từ cảm biến LM35.*
