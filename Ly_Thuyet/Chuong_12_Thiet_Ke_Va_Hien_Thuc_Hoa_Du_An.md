# CHƯƠNG 12: HƯỚNG DẪN THIẾT KẾ VÀ HIỆN THỰC HÓA DỰ ÁN HỆ THỐNG NHÚNG TRÊN STM32F407 (CAPSTONE PROJECT)
*(Biên soạn dựa trên Chapter 12: Guide to Designing and Implementing an Embedded System Project - Arm Education Textbook, hiệu chỉnh chuyên sâu cho STM32F407)*

---

## 12.1. MỤC TIÊU CỦA CHƯƠNG
- **Bối cảnh kiến thức:** Sinh viên đã hoàn thành toàn bộ 11 chương lý thuyết và thực hành từng khối ngoại vi riêng lẻ; chương này là **Đồ án Đỉnh cao (Capstone Project)** giúp sinh viên tổng hợp toàn bộ kiến thức để tự tay thiết kế, chế tạo phần cứng, lập trình kiến trúc mô-đun phân tầng và đo kiểm nghiệm thu một sản phẩm nhúng hoàn chỉnh đạt chuẩn kỹ thuật công nghiệp.
- **Mục tiêu chi tiết:**
  1. **Quy Trình Thiết Kế Kỹ Thuật Chuẩn V-Model:** Nắm vững quy trình 10 bước hiện thực hóa sản phẩm nhúng chuyên nghiệp (từ khảo sát yêu cầu, đặc tả chức năng, phân tích sơ đồ khối, thiết kế nguyên lý Schematic, tính toán BOM, kiến trúc phần mềm, tích hợp hệ thống, kiểm thử dạng sóng, đến hoàn thiện tài liệu kỹ thuật).
  2. **Thiết Kế Mạch Nguồn & Cân Đối Công Suất (Power Budget):** Phân tích và tính toán dòng điện tiêu thụ cho 3 đường nguồn độc lập: Đường logic số 3.3V, đường phụ trợ 5V, và đường động lực công suất 12V. Thiết kế mạch bảo vệ chống cắm ngược cực, cầu chì tự phục hồi PTC, mạch lọc gợn sóng nhiễu nguồn (Decoupling Capacitors) và kỹ thuật phân tách điểm tiếp địa (Star Grounding / Ground Plane).
  3. **Lập Bảng Phân Bổ Chân Phần Cứng Không Xung Đột (Master Pinout):** Tích hợp đồng thời **10 khối ngoại vi** trên một vi điều khiển STM32F407 duy nhất (GPIO, ADC, 1-Wire, I2C, SPI OLED, SPI SD Card, NVIC EXTI Motor, TIM PWM RGB, TIM PWM Audio 100kHz, BLE USART3, Wi-Fi USART6, PC Console USART2).
  4. **Kiến Trúc Phần Mềm Phân Tầng Siêu Vòng Lặp Không Chặn (Non-blocking Layered Architecture):** Xây dựng siêu vòng lặp điều phối (Super Loop Dispatcher) kết hợp máy trạng thái FSM lõi, phân tách trách nhiệm hoàn toàn giữa tầng Trình điều khiển phần cứng (Hardware Drivers), tầng Dịch vụ (Services) và tầng Ứng dụng (Application).
  5. **Kiểm Thử Đo Kiểm & Nghiệm Thu (Acceptance Test Matrix):** Xây dựng ma trận kiểm thử 10 kịch bản thực tế (TC-01 – TC-10), thao tác đo kiểm trên máy hiện sóng / Logic Analyzer và đánh giá sản phẩm theo bộ tiêu chuẩn Rubric CDIO / ABET.

---

## 12.2. CƠ SỞ LÝ THUYẾT THIẾT KẾ HỆ THỐNG NHÚNG CHUYÊN NGHIỆP

### 12.2.1. Quy Trình V-Model Trong Phát Triển Sản Phẩm Nhúng

<p align="center"><img src="assets/ch12/fig12_01_quy_trinh_v_model_du_an_nhung.png" alt="Quy trình phát triển sản phẩm nhúng V-Model liên kết thiết kế và kiểm thử nghiệm thu" width="780"/></p>
<p align="center"><em>Hình 12.1: Quy trình V-Model áp dụng cho dự án hệ thống nhúng Capstone Smart Home liên kết chặt chẽ từng tầng thiết kế với tầng kiểm thử tương ứng.</em></p>

Hệ thống nhúng công nghiệp đòi hỏi độ tin cậy và an toàn cực cao, do đó quy trình phát triển sản phẩm phải tuân thủ nghiêm ngặt mô hình chữ V (V-Model):

#### Quy trình 10 bước chuẩn mực (Examples 12.1 – 12.10):
1. **Bước 1 (Ex 12.1 - Problem Selection):** Lựa chọn bài toán thực tế (Hệ Thống Nhà Thông Minh Đa Năng Smart Home System).
2. **Bước 2 (Ex 12.2 - Requirement Specification):** Xác định các ca sử dụng (Use Cases), chuẩn đầu ra, điều kiện môi trường hoạt động và ngân sách chi phí linh kiện (BOM Cost).
3. **Bước 3 (Ex 12.3 - Hardware Architecture):** Phân tích sơ đồ khối, lựa chọn chip vi điều khiển (STM32F407VGT6 Cortex-M4 168MHz), lập bảng phân bổ chân không xung đột, vẽ sơ đồ nguyên lý Schematic và tính toán linh kiện.
4. **Bước 4 (Ex 12.4 - Software Architecture):** Phân rã phần mềm thành 4 tầng kiến trúc (Application, Services, Device Drivers, BSP).
5. **Bước 5 (Ex 12.5 - User Interface):** Hiện thực hóa giao tiếp bàn phím ma trận 4×4 và màn hình LCD 16x2 I<sup>2</sup>C.
6. **Bước 6 (Ex 12.6 - Sensor Acquisition):** Hiện thực hóa đo đạc cảm biến Gas, cảm biến quá nhiệt, cảm biến ánh sáng LDR và cảm biến số 1-Wire DS18B20 kèm thuật toán lọc số.
7. **Bước 7 (Ex 12.7 - Actuation & Communication):** Hiện thực hóa mạch cầu Relay đảo chiều động cơ, ngắt NVIC, băm xung PWM đổi màu LED, phát âm thanh cảnh báo PCM, lưu trữ tệp thẻ nhớ SD FatFS, kết nối BLE Smartphone và Web Server Wi-Fi.
8. **Bước 8 (Ex 12.8 - System Integration):** Tích hợp toàn diện các mô-đun vào máy trạng thái hữu hạn FSM lõi trong siêu vòng lặp không chặn.
9. **Bước 9 (Ex 12.9 - Verification & Testing):** Thực thi ma trận kiểm thử chấp nhận, bắt dạng sóng bus I2C, SPI, 1-Wire, PWM trên Logic Analyzer và Oscilloscope.
10. **Bước 10 (Ex 12.10 - Documentation & Deployment):** Đóng gói sản phẩm, xuất bản hồ sơ thiết kế kỹ thuật, đồng bộ mã nguồn lên Git và nghiệm thu trước Hội đồng.

---

### 12.2.2. Tính Toán Cân Đối Năng Lượng & Thiết Kế Mạch Nguồn (Power Budget)

<p align="center"><img src="assets/ch12/fig12_02_kien_truc_nguon_3_tang_va_sieu_vong_lap.png" alt="Kiến trúc phân phối nguồn ba tầng 12V 5V 3.3V và siêu vòng lặp không chặn Capstone" width="780"/></p>
<p align="center"><em>Hình 12.2: Kiến trúc phân phối nguồn 3 tầng (12V / 5V / 3.3V) cân đối dòng đỉnh (Power Budget) và mô hình siêu vòng lặp không chặn kết hợp ngắt ưu tiên NVIC.</em></p>

#### 1. Bảng tính toán dòng điện tiêu thụ cực đại (Worst-case Current Consumption):
Để hệ thống không bao giờ bị sập nguồn khi tất cả các ngoại vi đồng loạt kích hoạt, kỹ sư nhúng phải lập bảng cân đối công suất:

| Khối Chức Năng / Ngoại Vi | Điện Áp Hoạt Động | Dòng Tiêu Thụ Trung Bình | Dòng Tiêu Thụ Đỉnh (Peak) | Ghi Chú Kỹ Thuật |
| :--- | :---: | :---: | :---: | :--- |
| **Lõi STM32F407 (168MHz)** | 3.3V | 60mA | 90mA | Bật ART Accelerator, PLL xung nhịp tối đa |
| **Hệ thống LED chỉ báo & RGB** | 3.3V | 15mA | 25mA | Đèn báo trạng thái + 3 kênh PWM LED |
| **Cảm biến Analog (LM35, LDR, Biến trở)** | 3.3V | 2mA | 5mA | Tiêu thụ rất nhỏ |
| **Cảm biến số 1-Wire DS18B20** | 3.3V | 1mA | 1.5mA | Khi đang chuyển đổi nhiệt độ |
| **Module Màn hình LCD 16x2 (I2C)** | 5.0V | 25mA | 40mA | Kèm dòng đèn nền Backlight LED |
| **Màn hình đồ họa OLED SSD1306 (SPI)** | 3.3V | 15mA | 25mA | Khi sáng toàn bộ điểm ảnh |
| **Thẻ nhớ MicroSD Card (SPI2)** | 3.3V | 20mA | 80mA | **Dòng đỉnh khi ghi khối Flash NAND** |
| **Module Không dây BLE HC-08** | 3.3V | 0.5mA | 15mA | Dòng đỉnh khi phát gói quảng bá RF |
| **Module Wi-Fi ESP8266** | 3.3V | 70mA | **250 – 300mA** | **Dòng đỉnh phát sóng Wi-Fi công suất cao** |
| **2 Cuộn hút Relay 5VDC** | 5.0V | 0mA | **140mA** | Khi cả 2 rơ-le cùng đóng tiếp điểm |
| **Động cơ DC Cổng Trượt** | 12.0V | 300mA | **1.2 – 1.8A** | **Dòng khởi động tải nặng hoặc khi kẹt cửa** |

#### 2. Phân tích thiết kế hệ thống nguồn đa tầng:
1. **Nguồn Động Lực (12VDC / 2A):** Cấp riêng cho động cơ DC qua tiếp điểm Relay. Tuyệt đối không đi chung đường mạch nguồn với vi điều khiển.
2. **Nguồn Phụ Trợ (5VDC / 2A):** Lấy từ bộ đổi nguồn Adapter xung hoặc hạ áp switching LM2596 từ 12V xuống 5V (hiệu suất > 85%). Dùng nuôi cuộn hút Relay và đèn nền màn hình LCD 1602.
3. **Nguồn Logic Số Ổn Định (3.3VDC / 1A):** Sử dụng IC ổn áp tuyến tính chất lượng cao **AMS1117-3.3V** hạ áp từ 5V xuống 3.3V. Cung cấp cho vi điều khiển STM32F407, thẻ nhớ SD, OLED, BLE và ESP8266.

---

### 12.2.3. Phân Tích Định Lượng Thời Gian Thực (WCET & CPU Utilization) Cho Siêu Vòng Lặp

Khi tích hợp đồng thời toàn bộ 12 phân hệ ngoại vi trên cùng một lõi `ARM Cortex-M4F` (168 MHz) theo kiến trúc siêu vòng lặp không chặn (*Non-blocking Cooperative Super-Loop*) kết hợp ngắt `NVIC`, tính khả thi thời gian thực phải được chứng minh định lượng bằng **Ngân sách tải CPU (CPU Utilization Budget)**:

```math
U_{\text{CPU}} = \sum_{i=1}^{n} \frac{C_i}{T_i} \le U_{\text{limit}} \quad (\text{Khuyến nghị công nghiệp: } U_{\text{limit}} \le 0.70)
```

Trong đó C<sub>i</sub> là **thời gian thực thi xấu nhất (WCET — Worst-Case Execution Time)** của tác vụ thứ i và T<sub>i</sub> là chu kỳ kích hoạt của tác vụ đó. Dành tối thiểu 30% băng thông CPU dự phòng giúp hệ thống hấp thụ an toàn các cụm sự kiện đột biến (ví dụ đồng thời xảy ra báo cháy, phát thoại 8 kHz, ghi thẻ SD và nhận gói HTTP).

| STT | Tác vụ / Phân hệ Smart Home | Cơ chế chạy | Chu kỳ T<sub>i</sub> | WCET ước tính C<sub>i</sub> | Tải CPU (C<sub>i</sub> / T<sub>i</sub>) | Ngân sách SRAM chính |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | Ngắt an toàn EXTI (PIR, Dừng khẩn cấp) | NVIC Priority 0 | Sự kiện | 0.002 ms | < 0.01% | 8 byte cờ `volatile` |
| 2 | Ngắt phát âm thanh PCM (`TIM6` 8 kHz) | NVIC Priority 1 | 0.125 ms | 0.0003 ms | 0.24% | 12 byte (dữ liệu ở Flash) |
| 3 | Ngắt nhận UART BLE & Wi-Fi (`USART3/6`) | NVIC Priority 2 | ≥ 0.087 ms | 0.001 ms | ~1.15% | 512 byte Ring Buffer |
| 4 | Quét bàn phím 4×4 & chống rung | Super-Loop | 20 ms | 0.05 ms | 0.25% | 32 byte trạng thái |
| 5 | Đọc 4 kênh ADC + Lọc trượt + Vòng P LDR | Super-Loop | 50 ms | 0.12 ms | 0.24% | 64 byte đệm lọc |
| 6 | Cập nhật màn hình OLED SPI (1024 B @ 10.5 MHz) | Super-Loop | 250 ms | 1.20 ms | 0.48% | 1024 byte Frame Buffer |
| 7 | Cập nhật màn hình LCD I<sup>2</sup>C (32 ký tự) | Super-Loop | 500 ms | 14.0 ms | 2.80% | 64 byte chuỗi đệm |
| 8 | Đọc DS18B20 (pha đọc sau 750 ms không chặn) | Super-Loop | 1000 ms | 2.50 ms | 0.25% | 16 byte |
| 9 | Ghi nhật ký SD FatFS & phục vụ HTTP Dashboard | Sự kiện / 1 s | 1000 ms | 35.0 ms | 3.50% | 2048 byte đệm FatFS/HTML |
| **Tổng** | **Toàn bộ hệ thống Smart Home Capstone** | **Kết hợp** | — | — | **~8.9% ≪ 70%** | **~4.2 KB / 192 KB SRAM** |

### 12.2.4. Cơ Chế Tự Phục Hồi Công Nghiệp: Independent Watchdog (`IWDG`) & Brown-Out Reset (`BOR`)

Một sản phẩm nhúng hoạt động 24/7 trong thực tế bắt buộc phải có hai lớp bảo vệ phần cứng chống treo và chống sụt áp:
1. **Bộ giám sát độc lập (`IWDG` — Independent Watchdog):** Được nuôi bởi bộ dao động nội hoàn toàn độc lập `LSI` (~32 kHz), tiếp tục đếm lùi ngay cả khi thạch anh chính `HSE` bị hỏng hoặc CPU bị treo trong vòng lặp vô hạn do nhiễu EMI. Vòng lặp chính phải định kỳ nạp lại bộ đếm (*"kick/feed the watchdog"* qua `HAL_IWDG_Refresh()`) trước khi bộ đếm về 0; nếu quá hạn, `IWDG` tự động kích hoạt Reset cứng khôi phục toàn hệ thống.
2. **Bảo vệ sụt áp phần cứng (`BOR` — Brown-Out Reset):** Được cấu hình trong *Option Bytes* của STM32F407 (chọn mức `BOR_LEVEL3`: ~2.70 V – 3.60 V). Khi điện áp nguồn sụt xuống dưới ngưỡng an toàn (ví dụ lúc mất điện lưới hoặc tải động cơ kéo sụt nguồn), `BOR` giữ chặt vi điều khiển ở trạng thái Reset cho đến khi điện áp ổn định trở lại, ngăn CPU chạy sai lệnh làm hỏng dữ liệu Flash/SD.

**Ví dụ tính toán 12.1 (Cấu hình thời gian giám sát `IWDG` 2.0 giây trên STM32F407):** *Thiết lập bộ `IWDG` (f<sub>LSI</sub> = 32 kHz) sao cho hệ thống tự động Reset nếu vòng lặp chính bị treo quá `T_out = 2.0 s`. Tính bộ chia trước `IWDG_PR` và giá trị nạp lại 12-bit `IWDG_RLR` (tối đa 4095).*

**Lời giải:**
Áp dụng công thức định thời `IWDG`:

$$
T_{\text{out}} = \frac{\text{Prescaler} \times (\text{Reload} + 1)}{f_{\text{LSI}}}
$$

- Chọn bộ chia trước `Prescaler = 64` (`IWDG_PRESCALER_64`), tần số đếm lùi đạt `32,000 / 64 = 500 Hz` (chu kỳ `2 ms`/nhịp).
- Tính giá trị thanh ghi nạp lại `Reload`:

$$
\text{Reload} = \frac{2.0\text{ s} \times 32{,}000\text{ Hz}}{64} - 1 = 1{,}000 - 1 = 999 \le 4095
$$

Nạp `Prescaler = 64` và `Reload = 999` (khoảng thời gian 2.0 s lớn gấp hơn 50 lần WCET xấu nhất ~35 ms của vòng lặp chính nên không bao giờ gây Reset giả, nhưng đảm bảo hệ thống tự hồi phục trong vòng 2 giây nếu gặp sự cố treo phần mềm).

---

## 12.3. SƠ ĐỒ KHỐI TỔNG THỂ & BẢNG PHÂN BỔ CHÂN HỆ THỐNG MASTER (CONFLICT-FREE)

### 12.3.1. Sơ đồ khối tích hợp toàn hệ thống Smart Home Capstone

<p align="center"><img src="assets/ch12/fig12_03_so_do_khoi_tich_hop_capstone_toan_he_thong.png" alt="Sơ đồ khối tích hợp toàn hệ thống Smart Home Capstone STM32F407VET6" width="780"/></p>
<p align="center"><em>Hình 12.3: Sơ đồ khối tích hợp toàn hệ thống Dự án Capstone Smart Home trên kit STM32 F4VE gồm đầy đủ 5 phân hệ phần cứng – phần mềm.</em></p>

---

### 12.3.2. Bảng Phân Bổ Chân Phần Cứng Toàn Diện STM32F407 (Master Conflict-Free Pinout)

Bảng phân bổ này đã được tính toán tối ưu, bảo đảm **100% không trùng chân (No Pin Conflicts)** giữa tất cả các chức năng:

| STT | Chân STM32F407 | Tên Tín Hiệu | Chức Năng Phần Cứng / Alternate Function | Cấu Hình CubeMX | Thiết Bị Ngoại Vi Kết Nối | Mức Điện Áp An Toàn |
| :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| 1 | `PA1` | `ADC_POT` | `ADC1_IN1` | Analog Mode | Chân giữa biến trở chỉnh ngưỡng an toàn | 0 – 3.3V |
| 2 | `PA2` | `ADC_LM35` | `ADC1_IN2` | Analog Mode | Chân Vout cảm biến nhiệt độ tương tự LM35 | 0 – 1.5V |
| 3 | `PA4` | `ADC_LDR` | `ADC1_IN4` | Analog Mode | Điểm giữa cầu phân áp quang trở LDR (10kΩ) | 0 – 3.0V |
| 4 | `PA5` | `OLED_SCK` | `SPI1_SCK` (AF5) | Alternate Function Push-Pull | Chân CLK màn hình đồ họa OLED SSD1306 | 3.3V, tốc độ 10.5 Mbps |
| 5 | `PA7` | `OLED_MOSI`| `SPI1_MOSI` (AF5)| Alternate Function Push-Pull | Chân DIN / MOSI màn hình OLED SSD1306 | 3.3V, tốc độ 10.5 Mbps |
| 6 | `PB0` | `OLED_CS` | GPIO_Output | Output Push-Pull, High Speed | Chân chọn chip `/CS` màn hình OLED | 3.3V, tích cực mức thấp (0) |
| 7 | `PB1` | `OLED_DC` | GPIO_Output | Output Push-Pull, High Speed | Chân chọn Lệnh/Dữ liệu (`D/C#`) của OLED | 3.3V (0 = Lệnh, 1 = Data) |
| 8 | `PB6` | `I2C1_SCL` | `I2C1_SCL` (AF4) | Alternate Function Open-Drain | Xung nhịp SCL bus I2C (LCD 16x2 PCF8574) | Kéo trở 4.7kΩ lên 5V (Chân FT) |
| 9 | `PB7` | `I2C1_SDA` | `I2C1_SDA` (AF4) | Alternate Function Open-Drain | Dữ liệu SDA bus I2C (LCD 16x2 PCF8574) | Kéo trở 4.7kΩ lên 5V (Chân FT) |
| 10 | `PB10`| `BLE_TX` | `USART3_TX` (AF7)| Alternate Function Push-Pull | Chân RXD của module Bluetooth BLE HC-08 | Mức logic 3.3V (9600 bps) |
| 11 | `PB11`| `BLE_RX` | `USART3_RX` (AF7)| Alternate Function Push-Pull | Chân TXD của module Bluetooth BLE HC-08 | Mức logic 3.3V, ngắt nhận NVIC |
| 12 | `PB12`| `ONEWIRE_DQ`| GPIO_Output | Output Open-Drain, Very High | Dây tín hiệu 1-Wire cảm biến số DS18B20 | Mức logic 3.3V kèm trở kéo 4.7kΩ |
| 13 | `PB13`| `SD_SCK` | `SPI2_SCK` (AF5) | Alternate Function Push-Pull | Xung nhịp SCK khe cắm thẻ MicroSD | Mức logic 3.3V (10.5 Mbps) |
| 14 | `PB14`| `SD_MISO` | `SPI2_MISO` (AF5)| Alternate Function, Pull-up nội | Đường dữ liệu DO từ thẻ MicroSD gửi về | Mức logic 3.3V |
| 15 | `PB15`| `SD_MOSI` | `SPI2_MOSI` (AF5)| Alternate Function Push-Pull | Đường dữ liệu DI vi điều khiển gửi xuống thẻ | Mức logic 3.3V |
| 16 | `PC4` | `PIR_EXTI` | `GPIO_EXTI4` | External Interrupt Rising Edge | Tín hiệu ngõ ra cảm biến chuyển động PIR | Mức logic 3.3V, ưu tiên ngắt mức 2 |
| 17 | `PC5` | `EMG_EXTI` | `GPIO_EXTI5` | External Interrupt Falling Edge| Nút dừng khẩn cấp / Cảm biến kẹt cửa | Mức logic 3.3V, **ưu tiên ngắt mức 0** |
| 18 | `PC6` | `WIFI_TX` | `USART6_TX` (AF8)| Alternate Function Push-Pull | Chân RXD của module Wi-Fi ESP8266 | Mức logic 3.3V (115200 bps) |
| 19 | `PC7` | `WIFI_RX` | `USART6_RX` (AF8)| Alternate Function Push-Pull | Chân TXD của module Wi-Fi ESP8266 | Mức logic 3.3V, ngắt nhận NVIC |
| 20 | `PC8` | `RELAY_OPEN`| GPIO_Output | Output Push-Pull, High Speed | Lệnh mở cổng qua Relay 1 (Cực COM1 nối motor) | Mức logic 3.3V qua Opto PC817 |
| 21 | `PC9` | `RELAY_CLOSE`| GPIO_Output| Output Push-Pull, High Speed | Lệnh đóng cổng qua Relay 2 (Cực COM2 nối motor) | Mức logic 3.3V qua Opto PC817 |
| 22 | `PD12`| `PWM_RED` | `TIM4_CH1` (AF2) | Alternate Function Push-Pull | Kênh Đỏ đèn LED RGB (qua trở hạn dòng 330Ω)| Tần số 1 kHz, Duty 0 – 100% |
| 23 | `PD13`| `PWM_GREEN`| `TIM4_CH2` (AF2) | Alternate Function Push-Pull | Kênh Lục đèn LED RGB (qua trở hạn dòng 120Ω)| Tần số 1 kHz, Duty 0 – 100% |
| 24 | `PD14`| `LED_ALARM`| GPIO_Output | Output Push-Pull | Đèn LED đỏ báo động trung tâm trên kit | Mức logic 3.3V |
| 25 | `PD15`| `PWM_BLUE` | `TIM4_CH4` (AF2) | Alternate Function Push-Pull | Kênh Lam đèn LED RGB (qua trở hạn dòng 120Ω)| Tần số 1 kHz, Duty 0 – 100% |
| 26 | `PE2` | `GAS_DIGITAL`| GPIO_Input | Input Mode, Pull-down | Tín hiệu số cảm biến khí gas MQ-2 | Mức logic 3.3V (1 = Có rò rỉ Gas) |
| 27 | `PE3` | `TEMP_SWITCH`| GPIO_Input | Input Mode, Pull-down | Tín hiệu công tắc nhiệt độ lưỡng kim bảo vệ | Mức logic 3.3V (1 = Quá nhiệt) |
| 28 | `PE7..10`| `KEY_ROW0..3`| GPIO_Output | Output Push-Pull, High Speed | 4 chân Hàng quét bàn phím ma trận 4×4 | Mức logic 3.3V |
| 29 | `PE11..14`|`KEY_COL0..3`| GPIO_Input | Input Mode, Bật **Pull-up** nội | 4 chân Cột đọc bàn phím ma trận 4×4 | Mức logic 3.3V |
| 30 | `PE9` | `AUDIO_PWM`| `TIM1_CH1` (AF1) | Alternate Function Push-Pull | Ngõ ra xung PWM mang âm thanh thoại 100 kHz | Nối mạch lọc RC (1kΩ+100nF) ra Loa |

---

## 12.4. KIẾN TRÚC PHẦN MỀM SIÊU VÒNG LẶP KHÔNG CHẶN (CLEAN ARCHITECTURE)

### 12.4.1. Bản Đồ Lắp Ghép Các Khối Chức Năng (Chương 1 – 11) Vào Hệ Thống Hoàn Chỉnh

Toàn bộ các đoạn mã chức năng rời rạc đã xây dựng và kiểm thử đơn vị từ Chương 1 đến Chương 11 được tích hợp vào hàm `main()` theo cơ chế điều phối phân tầng, mỗi lời gọi hàm đảm nhiệm một vai trò tách biệt:

| Tầng hệ thống | Mô-đun / Hàm tích hợp | Nguồn gốc | Công năng riêng trong sản phẩm Smart Home hoàn chỉnh |
| :--- | :--- | :---: | :--- |
| **An toàn tức thời (ISR)** | `HAL_GPIO_EXTI_Callback()` | Chương 7 | Dừng khẩn cấp động cơ cổng trong < 1 µs khi gặp vật cản/nút nhấn. |
| **Âm thanh nền (ISR)** | `HAL_TIM_PeriodElapsedCallback()` (`TIM6`) | Chương 8 | Nạp mẫu thoại PCM 8 kHz vào sóng mang `TIM1` 100 kHz không chặn CPU. |
| **Thu nhận không dây (ISR)** | `HAL_UART_RxCpltCallback()` (`USART3/6`) | Ch. 10 & 11 | Hứng bất đồng bộ chuỗi lệnh BLE và gói `+IPD` Wi-Fi vào Ring Buffer. |
| **Cảm biến & Nhập liệu** | `Inputs_Update()`, `ADC_FilterUpdate()`, `Keypad_Update()` | Ch. 1, 3, 4 | Đọc cảm biến số/Analog lọc nhiễu và thu mã PIN 4×4 đã chống rung. |
| **Nghiệp vụ lõi (FSM)** | `AlarmSystem_Update()`, `GateFSM_Update()` | Ch. 4, 5, 7 | Chốt báo động, xác thực mã PIN, khóa cứng 5 lần sai và điều phối cổng. |
| **Hiển thị & Chấp hành** | `Display_Update()`, `LightLoop_UpdateP()` | Ch. 6 & 8 | Cập nhật LCD I<sup>2</sup>C, vẽ đồ thị OLED SPI, ổn định sáng LED RGB. |
| **Lưu trữ & Điều khiển từ xa** | `SD_LogEvent()`, `BLE_Dispatch()`, `WebServer_Poll()` | Ch. 9, 10, 11 | Ghi hộp đen CSV lên MicroSD, phản hồi Smartphone BLE & Dashboard Web. |
| **Tự phục hồi 24/7** | `HAL_IWDG_Refresh()` | Chương 12 | Nạp lại Watchdog mỗi vòng quét, tự động Reset khi gặp treo bất thường. |

### 12.4.2. Mã Nguồn Tổng Hợp Toàn Hệ Thống (`main.c`)

Toàn bộ hệ thống được lập trình theo mô hình phân tầng chuẩn công nghiệp (Layered Architecture):

```c
/* ==============================================================================
   FILE: Core/Src/main.c - SIÊU VÒNG LẶP ĐIỀU PHỐI HỆ THỐNG CAPSTONE SMART HOME
   ============================================================================== */
#include "main.h"
#include "inputs.h"
#include "outputs.h"
#include "matrix_keypad.h"
#include "alarm_system.h"
#include "i2c_lcd.h"
#include "ssd1306_spi.h"
#include "ds18b20.h"
#include "ble_service.h"
#include "wifi_webserver.h"
#include "sd_logging.h"

int main(void)
{
    /* 1. Khởi tạo tầng HAL, Clock 168MHz và Bộ tăng tốc Flash ART */
    HAL_Init();
    SystemClock_Config();

    /* 2. Khởi tạo các khối phần cứng ngoại vi (CubeMX generated) */
    MX_GPIO_Init();
    MX_ADC1_Init();
    MX_I2C1_Init();
    MX_SPI1_Init();
    MX_SPI2_Init();
    MX_TIM1_Init();
    MX_TIM4_Init();
    MX_TIM6_Init();
    MX_USART2_UART_Init();
    MX_USART3_UART_Init();
    MX_USART6_UART_Init();
    MX_FATFS_Init();

    /* 3. Khởi tạo tầng trình điều khiển thiết bị (Drivers) */
    LCD_Init(&hi2c1);
    SSD1306_Init();
    DS18B20_Init();
    BLE_Init();
    ESP_StartWebServer("SmartHome_Lab", "12345678");

    /* 4. Khởi tạo tầng ứng dụng và máy trạng thái FSM */
    Inputs_Init();
    Outputs_Init();
    AlarmSystem_Init();

    /* Hiển thị màn hình khởi động */
    LCD_SetCursor(0, 0); LCD_SendString("SMART HOME F407");
    LCD_SetCursor(1, 0); LCD_SendString("ALL SYSTEMS OK! ");

    /* 5. Siêu vòng lặp điều phối chính (Non-blocking Super Loop) */
    while (1)
    {
        /* Nhiệm vụ 1: Quét bàn phím ma trận và máy trạng thái FSM bảo vệ */
        MatrixKeypad_Process();
        AlarmSystem_Process();

        /* Nhiệm vụ 2: Vòng lặp kín tự động điều chỉnh độ sáng đèn LED RGB (Chu kỳ 50ms) */
        LightingControl_FeedbackTask();

        /* Nhiệm vụ 3: Cập nhật thông số nhiệt độ DS18B20 và hiển thị LCD/OLED (Chu kỳ 500ms) */
        DisplayManager_Task();

        /* Nhiệm vụ 4: Xử lý các gói lệnh điều khiển không dây BLE từ Smartphone */
        BLE_Service_Process();

        /* Nhiệm vụ 5: Lắng nghe và phục vụ các yêu cầu HTTP từ Web Server Wi-Fi */
        WebServer_ProcessRequests();

        /* Nhiệm vụ 6: Ghi nhật ký thẻ nhớ SD FatFS khi có sự kiện báo động phát sinh */
        SD_Logging_Task();
    }
}
```

---

## 12.5. MA TRẬN KIỂM THỬ CHẤP NHẬN TOÀN DIỆN (ACCEPTANCE TEST MATRIX)

Sinh viên in sẵn bảng ma trận kiểm thử này để Hội đồng đánh giá nghiệm thu sản phẩm:

| Mã Test | Hạng Mục Kiểm Thử | Thao Tác Kích Hoạt | Hiện Tượng & Kết Quả Mong Đợi | Đánh Giá Hội Đồng |
| :---: | :--- | :--- | :--- | :---: |
| **TC-01** | Kiểm tra Nguồn điện & Khởi động | Bật công tắc nguồn 12V | Đo VOM: Nguồn 5V và 3.3V ổn định. Màn hình LCD và OLED sáng, hiển thị thông điệp khởi động. | [ ] ĐẠT |
| **TC-02** | Đo nhiệt độ số 1-Wire DS18B20 | Chạm ngón tay vào đầu dò DS18B20 | Nhiệt độ tăng đều trên LCD 1602 với độ phân giải 0.0625°C, biểu đồ OLED cuộn mượt mà. | [ ] ĐẠT |
| **TC-03** | Vòng hồi tiếp âm PWM LDR | Dùng tay che tối quang trở LDR | Đèn LED RGB tự động tăng độ sáng mượt mà để bù sáng; khi rọi đèn flash, LED RGB tự động tắt. | [ ] ĐẠT |
| **TC-04** | Bàn phím ma trận 4x4 & FSM | Nhấn chuỗi PIN `1234#` | Phím nhận diện nhạy, không rung phím. Hệ thống giải trừ `DISARMED`, phát tiếng bíp xác nhận. | [ ] ĐẠT |
| **TC-05** | Chu trình Động cơ Cổng & Relay | Kích hoạt cảm biến PIR `PC4` | Relay 1 đóng → động cơ mở cổng 4s → dừng chờ 5s → Relay 2 đóng cổng 4s. | [ ] ĐẠT |
| **TC-06** | Ngắt dừng khẩn cấp NVIC | Nhấn nút ngắt `PC5` khi motor chạy | Khối NVIC lập tức ngắt điện động cơ trong < 1µ s. Đèn LED đỏ báo nguy nhấp nháy. | [ ] ĐẠT |
| **TC-07** | Báo động Âm thanh Thoại PWM | Giả lập rò rỉ khí Gas `PE2` | Loa phát ra câu thoại rõ ràng: *"Warning! Fire detected!"* bằng kỹ thuật PWM 100 kHz qua lọc RC. | [ ] ĐẠT |
| **TC-08** | Ghi nhật ký Thẻ nhớ SD FatFS | Tạo sự kiện báo động hỏa hoạn | Tháo thẻ nhớ cắm máy tính: Tệp `alarm_log.csv` ghi nhận bản ghi mới có đầy đủ mốc giờ và cảm biến. | [ ] ĐẠT |
| **TC-09** | Điều khiển Không dây BLE | Mở app điện thoại, gửi `OPEN` | Module nhận lệnh qua `USART3`, kích hoạt Relay mở cổng và phản hồi trạng thái về màn hình điện thoại. | [ ] ĐẠT |
| **TC-10** | Máy chủ Web Nhúng Wi-Fi | Gõ IP của STM32 trên trình duyệt | Dashboard HTML hiện ra đẹp mắt, nhấn nút "BẬT ĐÈN" trên trình duyệt, đèn LED phòng khách bật sáng tức thì. | [ ] ĐẠT |

---

## 12.6. BỘ TIÊU CHÍ RUBRIC ĐÁNH GIÁ NGHIỆM THU ĐỒ ÁN (THANG ĐIỂM 10)

| Tiêu Chí Đánh Giá (Chuẩn CDIO / ABET) | Trọng Số | Mức Xuất Sắc (9.0 - 10.0) | Mức Khá (7.0 - 8.9) | Mức Trung Bình (5.0 - 6.9) | Mức Không Đạt (< 5.0) |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **1. Thiết kế Mạch Phần Cứng (BOM, Layout, An toàn)** | **20%** | Sơ đồ nguyên lý chuẩn mực, mạch nguồn 3 tầng cách ly quang hoàn hảo, có bảo vệ chống xung ngược, đấu nối cực kỳ gọn gàng. | Mạch lắp ráp chạy tốt, có bảo vệ cơ bản, dây nối hơi lộn xộn. | Mạch chạy được nhưng nguồn cấp bị sụt áp nhẹ khi ESP8266 phát sóng, thiếu tụ lọc. | Mạch đấu nối sai, gây chập cháy linh kiện hoặc không hoạt động. |
| **2. Kiến Trúc Phần Mềm & Chất Lượng Code** | **25%** | Mô-đun hóa 100% đạt chuẩn MISRA-C, không dùng hàm trễ delay chặn, đóng gói `static/extern` an toàn, tài liệu chú thích rõ ràng. | Phân chia mô-đun tốt, nhưng còn 1-2 biến toàn cục dùng chung chưa kiểm soát. | Mã nguồn dồn nhiều trong `main.c`, còn dùng hàm `HAL_Delay` gây trễ hệ thống. | Sao chép mã nguồn không hiểu bản chất, phát sinh lỗi biên dịch. |
| **3. Khả Năng Tích Hợp Hệ Thống & Vận Hành** | **25%** | Đạt **10/10 tiêu chí** trong Ma trận kiểm thử chấp nhận, các khối ngoại vi hoạt động đồng thời mượt mà không xung đột. | Đạt **8 - 9 tiêu chí**, đôi lúc phản hồi Wi-Fi bị chậm khi tải nặng. | Đạt **5 - 7 tiêu chí**, một số ngoại vi không dây chập chờn. | Hệ thống treo cứng, xung đột chân hoặc không vận hành được kịch bản. |
| **4. Kỹ Năng Đo Kiểm Sóng Trên Thiết Bị Đo** | **15%** | Sử dụng thành thạo Oscilloscope và Logic Analyzer, bắt và giải thích chính xác dạng sóng I2C, SPI, 1-Wire, PWM trước Hội đồng. | Bắt được dạng sóng nhưng thao tác chỉnh trigger còn lúng túng. | Cần giảng viên gợi ý mới thiết lập được thang đo trên thiết bị. | Không biết sử dụng thiết bị đo trong phòng thí nghiệm. |
| **5. Hồ Sơ Kỹ Thuật, Quản Trị Git & Phản Biện** | **15%** | Báo cáo kỹ thuật chuyên nghiệp, kho Git lịch sử commit đều đặn theo nhóm, trả lời xuất sắc mọi câu hỏi phản biện của Hội đồng. | Báo cáo đầy đủ, commit Git tốt, trả lời được đa số câu hỏi. | Báo cáo sơ sài, chỉ có 1 commit dồn cục vào ngày cuối. | Không có báo cáo hoặc không trả lời được câu hỏi chuyên môn. |
