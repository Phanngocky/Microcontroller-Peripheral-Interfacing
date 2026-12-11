# PHẦN PHỤ LỤC: ĐẶC TẢ CHÂN KIT STM32 F4VE, CÔNG CỤ, CÔNG THỨC VÀ THUẬT NGỮ

## Phụ lục A. Đặc tả và sơ đồ chân Kit STM32 F4VE (`STM32F407VET6`)

### A.1. Thông số phần cứng nền tảng bo STM32 F4VE (Black Board)
- **Vi điều khiển:** `STM32F407VET6` (ARM Cortex-M4F, LQFP-100, tối đa `168 MHz`).
- **Bộ nhớ nội:** `512 KB` Flash, `192 KB` SRAM (`112 KB` SRAM1 + `16 KB` SRAM2 + `64 KB` CCM RAM), `4 KB` Backup SRAM.
- **Bộ dao động:** `HSE = 8 MHz`, `LSE = 32.768 kHz` (hàn sẵn kèm khay pin `CR1220` cho `VBAT`), `HSI = 16 MHz`, `LSI = 32 kHz`.
- **Ổn áp:** `AMS1117-3.3` (ngõ vào `+4.6 V ÷ +15 V`, ngõ ra `+3.3 V / 1 A`).
- **Cảnh báo quan trọng:**
  1. Đường `+5V` trên Header `J2 (1–4)` và `J6 (1)` nối thẳng chân `+5V` cổng Mini-USB (`J4`) không có diode chống ngược dòng — **tuyệt đối không cấp nguồn `+5V` ngoài đồng thời với cắm USB máy tính**.
  2. Không chiếm dụng các chân hàn sẵn của hệ thống: `PA13/PA14` (SWD), `PB0` (`/CS` Flash `W25Q16JV`), `PB2` (`BOOT1`).

### A.2. Bảng tài nguyên hàn sẵn trên PCB STM32 F4VE

| Phân hệ trên bo | Ký hiệu PCB | Chân STM32F407VET6 | Kiểu đấu nối & Mức tích cực | Lưu ý sử dụng |
| :--- | :---: | :---: | :--- | :--- |
| **User LED 1 & 2** | `D1`, `D3` | `PA6`, `PA7` | **Sink (Active-LOW):** `0` = Sáng, `1` = Tắt | Khởi tạo mức `SET` trước khi bật Output |
| **User Button 2 & 3** | `K0`, `K1` | `PE4`, `PE3` | **Active-LOW:** Nhấn nối `GND` (bật Pull-up) | Dùng cho giải mã/điều khiển người dùng |
| **User Button 1** | `WK_UP` | `PA0` | **Active-HIGH:** Nhấn nối `+3.3V` (Pull-down) | Đánh thức Standby / nút quản trị |
| **Serial Header** | `J6` | `PA9` (TX), `PA10` (RX) | `USART1` (APB2 = `84 MHz`) | Cắm trực tiếp USB-TTL cho PC Console |
| **Khe MicroSD** | `U5` | `PC8–PC12`, `PD2` | **SDIO 4-bit** (`DAT0..3, CLK, CMD`) | Dùng trực tiếp cho FatFS (Chương 9) |
| **SPI Flash 2 MB** | `U3` | `PB0` (`/CS`), `PB3–PB5` | `SPI1` Remap (`W25Q16JV`) | **Cấm dùng `PB0` làm chân ngoại vi ngoài** |
| **Header nRF24L01** | `JP2` | `PB6` (CE), `PB7` (CSN), `PB8`, `PB3–PB5` | Dùng chung SPI1 với Flash | Khi bỏ trống JP2, dùng `PB6/PB7` cho `I2C1` |
| **RTC & Pin CMOS** | `VBAT` | `PC14`, `PC15` | Thạch anh `32.768 kHz` + Pin `CR1220` | Chạy đồng hồ thời gian thực (Chương 4) |

### A.3. Bảng quy hoạch chân tổng thể không xung đột cho Dự án trục Smart Home (Ch. 1 – Ch. 12)

| Chương | Phân hệ ngoại vi | Chuẩn giao tiếp | Chân STM32F407VET6 | Vị trí Header trên F4VE |
| :---: | :--- | :--- | :--- | :--- |
| **1** | Cảm biến Gas/Nhiệt, Nút giải mã, LED & Còi | `GPIO` | `PE2, PE5` (CB); `PE4/PE3` (K0/K1); `PA6/PA7` (D1/D3); `PD12` (LED); `PE6` (Còi) | `J2-11..15`, `J2-29..30`, `J3-43` |
| **2** | Giao tiếp máy tính PC Console | `USART1` | `PA9` (TX), `PA10` (RX) | Header Serial `J6` (`J3-33..34`) |
| **3** | Biến trở, LM35, MQ-2, Quang trở LDR | `ADC1` (4 kênh) | `PC0` (`IN10`), `PC1` (`IN11`), `PC2` (`IN12`), `PC3` (`IN13`) | `J2-17..20` (sát `VR-/VR+`) |
| **4** | Bàn phím ma trận 4×4 & Đồng hồ RTC | `GPIO` + `RTC` | `PE7–PE10` (Hàng), `PE11–PE14` (Cột); `PC14/PC15` (LSE) | `J2-35..42` & thạch anh sẵn |
| **6** | LCD 16×2 I2C, DS18B20, OLED SSD1306 | `I2C1`, `1-Wire`, `SPI2` | `PB6/PB7` (I2C1); `PC4` (1-Wire); `PB12–PB15, PD8` (OLED SPI2) | `J3-15..16`, `J2-31`, `J2-46..48`, `J3-47..48` |
| **7** | Cảm biến PIR, Nút Dừng khẩn, Động cơ 2-Relay | `EXTI` + `GPIO` | `PD3` (`EXTI3`), `PD4` (`EXTI4`), `PD5` (Relay 1), `PD6` (Relay 2) | `J3-20..23` |
| **8** | LED RGB điều sáng & Audio PWM 100 kHz | `TIM4`, `TIM1` PWM | `PD12, PD13, PD14` (`TIM4_CH1..3`); `PA8` (`TIM1_CH1`) | `J3-41..43`, `J3-35` |
| **9** | Lưu nhật ký sự kiện trên thẻ MicroSD | `SDIO` 4-bit + `FatFS` | `PC8–PC12`, `PD2` | Khe thẻ nhớ `U5` hàn sẵn |
| **10** | Mô-đun Bluetooth Low Energy (BLE) | `USART3` | `PB10` (TX), `PB11` (RX), `PD1` (`STATE`) | `J2-44..45`, `J3-25` |
| **11** | Mô-đun Wi-Fi ESP8266 Embedded Web Server | `USART6` | `PC6` (TX), `PC7` (RX), `PC13` (`RST`) | `J3-38..39`, `J2-16` |

---

## Phụ lục B. Cài đặt môi trường phát triển và công cụ kiểm thử

1. **Môi trường lập trình nhúng (chọn 1 trong 2):**
   - **STM32CubeIDE** (miễn phí, tích hợp sẵn `STM32CubeMX` + trình biên dịch `ARM-GCC` + gỡ lỗi `ST-Link GDB`).
   - **Keil MDK-ARM (µVision 5)** kết hợp **STM32CubeMX** độc lập (bật *Use MicroLIB* khi chuyển hướng `printf`).
2. **Công cụ giao tiếp & gỡ lỗi:**
   - Mạch nạp **ST-Link V2** kết nối chuẩn SWD (`SWDIO = PA13`, `SWCLK = PA14`, `GND`, `3V3`).
   - Mạch chuyển đổi **USB-UART TTL 3.3V** (`CP2102` / `CH340G` / `FT232RL`) kết nối Header `J6` (`PA9`/`PA10`).
   - Phần mềm Serial Terminal (**Hercules**, **PuTTY** hoặc **Tera Term**) thiết lập chuẩn `115200-8N1`.
   - **Git** (`git init`, `git branch`, `git commit`, `git tag`) quản lý phiên bản dự án từ Chương 9.

---

## Phụ lục C. Tổng hợp các công thức kỹ thuật cốt lõi trong giáo trình

1. **Xung nhịp hệ thống PLL STM32F407 (`HSE = 8 MHz`, `PLLM = 8`, `PLLN = 336`, `PLLP = 2`):**

$$
f_{\text{SYSCLK}} = \frac{f_{\text{HSE}}}{PLLM} \times \frac{PLLN}{PLLP} = 168\text{ MHz}, \qquad f_{\text{APB1}} = 42\text{ MHz}, \qquad f_{\text{APB2}} = 84\text{ MHz}
$$

2. **Điện trở hạn dòng LED (`V_DD = 3.3 V`):**

$$
R_{\text{LED}} = \frac{V_{\text{DD}} - V_F - V_{\text{drop}}}{I_F}
$$

3. **Điều kiện bão hòa Transistor NPN lái tải còi / cuộn hút Relay (hệ số an toàn `k = 5 – 10`):**

$$
I_B \ge k \cdot \frac{I_{C,\max}}{\beta_{\min}} \implies R_B = \frac{V_{OH} - V_{BE(\text{sat})}}{I_B}
$$

4. **Thanh ghi tốc độ Baud `USART_BRR` (lấy mẫu 16x, `OVER8 = 0`):**

$$
\text{USARTDIV} = \frac{f_{\text{PCLK}}}{16 \times \text{Baudrate}}
$$

*(Với `USART1` trên APB2 `84 MHz` ở `115200 bps`: `USARTDIV = 45.5729` → `BRR = 0x02D9`; với `USART3` trên APB1 `42 MHz`: `USARTDIV = 22.786` → `BRR = 0x016D`.)*

5. **Quy đổi điện áp `ADC` 12-bit (`V_REF+ = 3.3 V`) và cảm biến `LM35` (`10 mV/°C`):**

```math
V_{\text{in}} = \frac{\text{ADC}_{\text{raw}}}{4095} \times 3.3\text{ V}, \qquad T\ (^\circ\text{C}) = \frac{V_{\text{in}}}{0.010}
```

6. **Tần số PWM Timer và tần số cắt mạch lọc thông thấp `RC` giải điều chế PWM Audio:**

$$
f_{\text{PWM}} = \frac{f_{\text{TIM}}}{(PSC + 1)(ARR + 1)}, \qquad f_c = \frac{1}{2\pi R C}
$$

---

## Phụ lục D. Sổ tay xử lý lỗi phần cứng và gỡ lỗi nhanh

| Hiện tượng lỗi | Nguyên nhân thường gặp | Biện pháp khắc phục chuẩn |
| :--- | :--- | :--- |
| **LED `D1`/`D3` sáng ngược logic hoặc nháy giả khi Reset** | `PA6/PA7` là chế độ Sink Active-LOW; `ODR = 0` sau Reset | Ghi `GPIO_PIN_SET` trước khi gọi `HAL_GPIO_Init()`, dùng macro `ALARM_LED_ON()` |
| **Không nhận được dữ liệu UART trên PC** | Đấu nhầm `TX–TX`, sai Baudrate, hoặc chưa nối chung `GND` | Đấu chéo `TX ↔ RX`, nối chung `GND`, kiểm tra `PCLK2 = 84 MHz` cho `USART1` |
| **Giá trị ADC nhảy loạn / sai số lớn** | Trở kháng nguồn lớn, thời gian lấy mẫu ngắn, thiếu lọc nhiễu | Tăng `SamplingTime` (`144`–`480` cycles), thêm tụ `100 nF` & lọc trung bình trượt `N = 8` |
| **Bus `I2C` bị treo (`HAL_BUSY`)** | Thiếu điện trở kéo lên `4.7 kΩ` hoặc Slave giữ thấp `SDA` | Lắp đủ `R_PU = 4.7 kΩ` lên `3.3 V`, chạy chuỗi 9 xung `SCL` khôi phục bus |
| **STM32 bị Reset ngẫu nhiên khi đóng Relay / phát Wi-Fi** | Sụt áp nguồn `3.3 V` hoặc xung ngược cảm kháng | Cấp nguồn `5 V/12 V` riêng cho tải, lắp Diode `1N4007` & tụ `470 µF` + `100 nF` sát ESP8266 |

---

## Phụ lục E. Bảng thuật ngữ chuyên ngành Việt – Anh

| Thuật ngữ tiếng Việt | Thuật ngữ tiếng Anh |
| :--- | :--- |
| Vào/Ra ánh xạ bộ nhớ | Memory-Mapped I/O |
| Ngõ ra đẩy – kéo / cực máng hở | Push-Pull / Open-Drain Output |
| Hút dòng / Cấp dòng | Current Sink / Current Source |
| Tích cực mức cao / mức thấp | Active-HIGH / Active-LOW |
| Chống rung tiếp điểm phím | Contact Debouncing |
| Lập trình không chặn | Non-Blocking Programming |
| Máy trạng thái hữu hạn | Finite State Machine (`FSM`) |
| Tính nguyên tử | Atomic Operation |
| Diode dập xung ngược | Flyback / Freewheeling Diode |
| Điều chế độ rộng xung | Pulse-Width Modulation (`PWM`) |
| Vòng điều khiển hồi tiếp âm | Negative Feedback Control Loop |
| Hệ thống tệp tin | File System (`FatFS` / `FAT32`) |
| Máy chủ Web nhúng | Embedded Web Server |
