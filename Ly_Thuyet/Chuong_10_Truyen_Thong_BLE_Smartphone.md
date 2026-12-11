# CHƯƠNG 10: TRUYỀN THÔNG KHÔNG DÂY BLUETOOTH LOW ENERGY (BLE) VỚI ĐIỆN THOẠI TRÊN STM32F407
*(Biên soạn dựa trên Chapter 10: Bluetooth Low Energy Communication with a Smartphone - Arm Education Textbook, hiệu chỉnh chuyên sâu cho STM32F407)*

---

## 10.1. MỤC TIÊU CỦA CHƯƠNG
- **Bối cảnh kiến thức:** Sinh viên đã thành thạo giao tiếp nối tiếp có dây (UART) ở Chương 2; chương này mở rộng sang **Truyền thông vô tuyến tầm ngắn tiết kiệm năng lượng Bluetooth Low Energy (BLE)** để kết nối trực tiếp hệ thống nhúng STM32F407 với ứng dụng di động trên Smartphone.
- **Mục tiêu chi tiết:**
  1. **Lý thuyết Truyền thông Vô tuyến BLE:** Nắm vững dải tần số 2.4 GHz ISM, 40 kênh tần số vô tuyến (3 kênh quảng bá Advertising và 37 kênh truyền dữ liệu Data), kiến trúc phân tầng Controller - Host, vai trò kết nối **GAP** (Central vs Peripheral, Broadcasting vs Scanning) và kiến trúc dữ liệu thuộc tính **GATT** (GATT Server/Client, Services, Characteristics, Descriptors, UUID 128-bit).
  2. **Tối ưu hóa Năng lượng Thiết bị Chạy Pin:** Hiểu rõ cơ chế chu kỳ hoạt động ngắt quãng (Duty Cycling) cho phép thiết bị ngủ sâu với dòng tiêu thụ < 1µA và đánh thức phát sóng trong vài mili-giây.
  3. **Thiết kế Mạch Ngoại vi & Cấu hình AT:** Ghép nối module BLE (HC-08 / HM-10) với STM32F407 qua khối `USART3` (`PB10` TX, `PB11` RX), theo dõi trạng thái kết nối phần cứng qua chân `STATE` (`PE6`), cấu hình module bằng tập lệnh AT Commands.
  4. **Lập trình Điều khiển Không dây (Examples 10.1 – 10.4):**
     - Nhận và giải mã gói lệnh điều khiển đóng/mở/dừng cổng trượt tự động từ Smartphone.
     - Đóng gói bản tin Telemetry định kỳ gửi nhiệt độ và trạng thái báo động lên ứng dụng di động.
  5. **Thực nghiệm Ứng dụng Di động:** Vận hành thực tế trên ứng dụng *Serial Bluetooth Terminal* hoặc *nRF Connect* trên Android / iOS.

---

## 10.2. CƠ SỞ LÝ THUYẾT CHUYÊN SÂU

### 10.2.1. Kiến Trúc Phân Tầng Giao Thức Bluetooth Low Energy (BLE)

<p align="center"><img src="assets/ch10/fig10_01_chong_giao_thuc_ble_gap_gatt.png" alt="Kiến trúc phân tầng giao thức BLE GAP GATT và ba kênh quảng bá 37 38 39 tránh nhiễu Wi-Fi" width="780"/></p>
<p align="center"><em>Hình 10.1: Chồng giao thức Bluetooth Low Energy (GATT/GAP/L2CAP/PHY) và bố trí ba kênh quảng bá CH37, CH38, CH39 tránh trùng băng tần Wi-Fi 2.4 GHz.</em></p>

Bluetooth Low Energy (từ chuẩn Bluetooth 4.0 trở lên) là một công nghệ hoàn toàn độc lập với Bluetooth cổ điển (Classic Bluetooth), được thiết kế tối ưu hóa riêng cho các thiết bị IoT năng lượng thấp:

#### 1. Phân bổ kênh tần số vô tuyến:
- BLE hoạt động trên băng tần 2.4 GHz ISM (2400 – 2483.5 MHz), chia thành **40 kênh tần số** cách nhau 2 MHz:
  - **3 kênh quảng bá (Advertising Channels - Kênh 37, 38, 39):** Nằm ở các khoảng tần số đặc biệt (2402 MHz, 2426 MHz, 2480 MHz) để tránh nhiễu với các kênh phổ biến của sóng Wi-Fi (Kênh 1, 6, 11).
  - **37 kênh truyền dữ liệu (Data Channels - Kênh 0 – 36):** Dùng để trao đổi dữ liệu hai chiều khi đã thiết lập kết nối, sử dụng thuật toán nhảy tần thích ứng (Adaptive Frequency Hopping - AFH) để chống nghẽn sóng.

#### 2. Mô hình kết nối GAP (Generic Access Profile):
- **Thiết bị Ngoại vi (Peripheral - Module BLE / STM32F407):** Ở trạng thái chờ, module phát các gói tin quảng bá (Advertising Packets) chu kỳ đều đặn (ví dụ 100ms). Gói tin này chứa tên thiết bị (`SmartHome_F407`), công suất phát (TX Power) và danh sách dịch vụ hỗ trợ.
- **Thiết bị Trung tâm (Central - Smartphone / Tablet):** Bật bộ thu vô tuyến quét liên tục (Scanning) để tìm kiếm gói tin quảng bá. Khi người dùng bấm nút kết nối, Central gửi gói tin yêu cầu kết nối (`CONNECT_REQ`), hai bên đồng bộ thời gian và chuyển sang kênh dữ liệu riêng.

#### 3. Kiến trúc dữ liệu phân cấp GATT (Generic Attribute Profile):
Dữ liệu trong BLE không truyền tự do dưới dạng chuỗi thô mà được cấu trúc thành một cơ sở dữ liệu phân cấp hình cây:

<p align="center"><img src="assets/ch10/fig10_03_cau_truc_gatt_profile_va_mach_ble.png" alt="Cấu trúc phân cấp GATT Profile Service Characteristic của hệ thống Smart Home BLE" width="780"/></p>
<p align="center"><em>Hình 10.3: Cấu trúc phân cấp GATT (Profile → Service 0xFFE0/0x181A → Characteristic 0xFFE1/0x2A6E) và trạng thái chân STATE của module BLE.</em></p>

---

### 10.2.2. Cơ Chế Tiết Kiệm Năng Lượng Đột Phá Của BLE

<p align="center"><img src="assets/ch10/fig10_02_ket_noi_ble_uart_va_duty_cycling.png" alt="Sơ đồ ghép nối STM32 USART3 với module BLE và cơ chế tiết kiệm năng lượng Duty Cycling" width="780"/></p>
<p align="center"><em>Hình 10.2: Sơ đồ ghép nối STM32F407 (USART3) – Module BLE – Smartphone App và biểu đồ dòng tiêu thụ Duty Cycling giúp đạt dòng trung bình ~31 µA.</em></p>

So sánh dòng tiêu thụ giữa Bluetooth cổ điển và BLE:
- **Bluetooth cổ điển (Classic Bluetooth 2.1 EDR):** Thiết bị phải duy trì kết nối liên tục, dòng tiêu thụ luôn ở mức 20 – 40mA, một viên pin nhỏ chỉ duy trì được vài giờ.
- **Bluetooth Low Energy (BLE):**
  - Thời gian phát sóng một gói tin chỉ mất từ 0.5 ms – 3 ms với dòng đỉnh khoảng 10 – 15mA.
  - Giữa các lần phát sóng, phần cứng vi mạch tự động rơi vào chế độ ngủ sâu (Deep Sleep / Standby) với dòng tiêu thụ chỉ từ **0.4 – 1.5µA**!
  - Hệ số công tác (Duty Cycle):

```math
\text{Duty Cycle} = \frac{t_{active}}{T_{interval}} = \frac{2\text{ ms}}{1000\text{ ms}} = 0.2\%
```

  - → **Dòng tiêu thụ trung bình:**

$$
I_{avg} = (15\text{mA} \times 0.002) + (1\mu\text{A} \times 0.998) \approx 31\mu\text{A}.
$$

    Với một viên pin cúc áo CR2032 dung lượng 220mAh, thiết bị có thể chạy liên tục gần **1 năm** mà không cần thay pin!

---

### 10.2.3. Tập Lệnh Cấu Hình AT Commands Cho Module BLE (HC-08 / HM-10)
Module BLE HC-08/HM-10 tích hợp sẵn vi điều khiển độc lập chạy firmware truyền dẫn trong suốt (UART Transparent Mode). Khi chưa kết nối Bluetooth, module hoạt động ở chế độ lệnh **AT Command Mode** qua cổng nối tiếp:

| Cú pháp Lệnh AT | Chức năng chi tiết | Phản hồi từ Module BLE |
| :--- | :--- | :--- |
| `AT` | Kiểm tra kết nối nối tiếp | `OK` |
| `AT+NAME=<Tên>` | Đặt tên hiển thị quảng bá (Tối đa 12 ký tự) | `OK+NAME=<Tên>` |
| `AT+BAUD=<Mã>` | Cài đặt tốc độ Baudrate UART (Ví dụ `AT+BAUD=4` cho 9600 bps) | `OK+Get:9600` |
| `AT+ROLE=<0/1>` | Cấu hình vai trò: `0` = Peripheral (Slave), `1` = Central (Master) | `OK+ROLE:0` |
| `AT+ADDR?` | Đọc địa chỉ vật lý MAC Address 48-bit của module | `OK+ADDR:123456ABCDEF` |
| `AT+RX` | Đọc thông số cấu hình lưu trong Flash của module | Bảng thông số |

---

### 10.2.4. Tham Số Kết Nối BLE, Kích Thước Gói MTU và So Sánh Chuẩn Không Dây

Trong giai đoạn đã kết nối (*Connected State*), hiệu năng truyền dữ liệu và mức tiêu thụ năng lượng của liên kết BLE được điều khiển trực tiếp bởi 3 tham số thương lượng giữa Smartphone (**Central**) và module BLE (**Peripheral**):
1. **Chu kỳ kết nối (`Connection Interval` — CI):** Khoảng thời gian giữa hai sự kiện trao đổi gói RF liên tiếp, nằm trong dải **7.5 ms – 4.0 s** (bội số của 1.25 ms). CI nhỏ cho độ trễ điều khiển cổng thấp nhưng tiêu hao pin nhanh hơn; CI lớn tiết kiệm pin cho cảm biến môi trường.
2. **Độ trễ bỏ qua của thiết bị tớ (`Slave Latency`):** Số chu kỳ CI liên tiếp mà Peripheral được phép tiếp tục ngủ sâu nếu không có dữ liệu mới gửi lên điện thoại mà không bị ngắt kết nối.
3. **Giới hạn kích thước gói ứng dụng (`ATT_MTU`):** Chuẩn BLE 4.0/4.1 quy định `ATT_MTU = 23 byte`, trong đó 3 byte dành cho tiêu đề giao thức ATT (`Opcode` 1 B + `Attribute Handle` 2 B), nên mỗi gói *Notification* / *Write* chỉ mang tối đa **20 byte dữ liệu ứng dụng**. Do đó, mọi bản tin trạng thái Smart Home dài hơn 20 byte sẽ bị module BLE tự động phân mảnh thành nhiều gói liên tiếp trên sóng vô tuyến.

| Tiêu chuẩn không dây | Băng tần | Tốc độ dữ liệu thực | Dòng đỉnh phát RF | Độ trễ kết nối | Phù hợp trong Smart Home |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Bluetooth Low Energy (BLE 4.2)** | 2.4 GHz (40 kênh) | 10 – 120 kbps | 10 – 15 mA | < 6 ms | Điều khiển cục bộ bằng Smartphone, cảm biến chạy pin |
| **Bluetooth Classic (SPP / HC-05)** | 2.4 GHz (79 kênh) | 1 – 2 Mbps | 30 – 50 mA | ~100 ms | Truyền luồng âm thanh/dữ liệu liên tục tầm gần |
| **Wi-Fi 802.11 b/g/n (ESP8266)** | 2.4 GHz | 10 – 54 Mbps | **170 – 300 mA** | 1 – 3 s | Web Server Dashboard, kết nối Internet/Cloud từ xa |

### 10.2.5. Ví Dụ Tính Toán Quỹ Năng Lượng Pin và Phân Mảnh Gói Tin BLE

**Ví dụ tính toán 10.1 (Ước tính tuổi thọ pin nút cảm biến BLE chạy pin đồng xu CR2032):** *Một nút cảm biến khí gas/nhiệt độ không dây dùng pin `CR2032` dung lượng danh định `220 mAh` (hiệu suất khai thác thực tế `80%` → `176 mAh`). Cứ mỗi chu kỳ `T = 2.0 s`, nút thức dậy đo và phát gói BLE trong `t_active = 2.0 ms` với dòng `I_active = 15 mA`, thời gian còn lại ngủ sâu với dòng `I_sleep = 2.0 µA`. Hãy tính dòng tiêu thụ trung bình và tuổi thọ vận hành ước tính của viên pin.*

**Lời giải:**
- Hệ số chu kỳ hoạt động (*Duty Cycle*):

```math
D = \frac{t_{\text{active}}}{T} = \frac{2.0\text{ ms}}{2{,}000\text{ ms}} = 0.001 = 0.1\%
```

- Dòng tiêu thụ trung bình toàn chu kỳ:

$$
I_{\text{avg}} = (15\text{ mA} \times 0.001) + (0.002\text{ mA} \times 0.999) = 0.015 + 0.002 = 0.017\text{ mA} = 17\text{ }\mu\text{A}
$$

- Tuổi thọ pin lý thuyết:

$$
T_{\text{life}} = \frac{176\text{ mAh}}{0.017\text{ mA}} \approx 10{,}353\text{ giờ} \approx 431\text{ ngày} \approx 1.18\text{ năm}
$$

**Ví dụ tính toán 10.2 (Phân mảnh bản tin trạng thái vượt ngưỡng MTU 20 byte):** *STM32 gửi bản tin trạng thái Smart Home dài `68 byte` (`TEMP=28.5C,GAS=120ppm,GATE=CLOSED,ALARM=OFF,TIME=22:15:00\r\n`) qua `USART3` (`9600 bps`) sang module BLE HM-10 (`ATT_MTU = 23 byte`, tối đa `20 byte payload/gói`). Tính thời gian truyền trên đường dây UART và số gói BLE RF cần tách.*

**Lời giải:**
- Thời gian truyền 68 byte trên đường UART 9600 bps (khung 8N1 = 10 bit/byte): `t_UART = (68 × 10) / 9600 ≈ 70.8 ms`.
- Số gói BLE ATT cần phân mảnh: `ceil(68 / 20) = 4 gói` (3 gói đầy 20 byte + 1 gói cuối 8 byte). Vì vậy, ứng dụng di động phải ghép chuỗi theo ký tự kết thúc dòng `\n` thay vì giả định toàn bộ bản tin nằm gọn trong 1 sự kiện nhận duy nhất.

---

## 10.3. SƠ ĐỒ NGUYÊN LÝ & SƠ ĐỒ ĐẤU NỐI CHÂN CHI TIẾT

### 10.3.1. Sơ đồ mạch nguyên lý điện tử (Schematics)

---

### 10.3.2. Bảng Phân Bổ Chân Toàn Diện Trên STM32F407 (Master Pinout Table)

| Tên Chân STM32 | Tên Tín Hiệu | Chức Năng Phần Cứng / Alternate Function | Cấu Hình Trên STM32CubeMX | Kết Nối Chân Module BLE | Mức Điện Áp & Lưu Ý Kỹ Thuật |
| :---: | :---: | :---: | :---: | :--- | :--- |
| `PB10` | `BLE_TX` | `USART3_TX` (AF7) | Alternate Function Push-Pull, High Speed | Nối vào chân `RXD` của module BLE | Mức logic 3.3V |
| `PB11` | `BLE_RX` | `USART3_RX` (AF7) | Alternate Function Push-Pull, Bật **Ngắt USART3** | Nối vào chân `TXD` của module BLE | Mức logic 3.3V |
| `PE6` | `BLE_STATE`| GPIO_Input | Input Mode, Pull-down | Nối vào chân `STATE` của module BLE | Mức 0 = Chờ kết nối; Mức 1 = Đã kết nối |
| `PC8` | `RELAY_FWD`| GPIO_Output | Output Push-Pull | Lệnh mở cổng tự động qua Relay 1 | Tải động cơ cổng |
| `PC9` | `RELAY_REV`| GPIO_Output | Output Push-Pull | Lệnh đóng cổng tự động qua Relay 2 | Tải động cơ cổng |
| `3V3` | `VCC` | Nguồn cấp 3.3V | Nguồn nuôi hệ thống | Cấp cho chân `VCC` module BLE | Dòng tiêu thụ phát sóng < 15mA |
| `GND` | `GND` | Mass hệ thống | Mass chung | Nối chung mass STM32 và module | Bắt buộc chung mass |

---

## 10.4. HIỆN THỰC HÓA CHI TIẾT CÁC VÍ DỤ TỪ EXAMPLE 10.1 ĐẾN 10.4 TRÊN STM32F407

### 10.4.1. Cấu hình STM32CubeMX Cho USART3
1. **Khối USART3:**
   - Mode: **Asynchronous**.
   - Baud Rate: **9600 Bits/s** (hoặc 115200 theo cấu hình module).
   - Word Length: **8 Bits**, Parity: **None**, Stop Bits: **1**.
   - Vào tab *NVIC Settings* của USART3: **Tích chọn USART3 global interrupt** với Preemption Priority = **1**.
2. **Chân PE6:** Cấu hình GPIO_Input, Pull-down.

---

### 10.4.2. Xây Dựng Từng Khối Chức Năng Giao Tiếp BLE (Từ Ngắt Nhận Đến Điều Khiển & Báo Cáo)

Liên kết không dây giữa Smartphone và STM32 qua module BLE được chia thành **3 đoạn mã chức năng ngắn độc lập** trước khi ghép vào chương trình hoàn chỉnh ở Mục `10.4.3`:

| Bước | Tên hàm / Khối chức năng | Công năng riêng trong hệ thống Smart Home | Cơ sở lý thuyết áp dụng |
| :---: | :--- | :--- | :--- |
| **Bước 1** | `BLE_PushRxByteISR()` (Ex 10.1) | Thu nhận từng byte qua ngắt `USART3`, gom thành chuỗi lệnh hoàn chỉnh kết thúc bởi `\n`. | Ngắt nhận không chặn `HAL_UART_Receive_IT` & chống tràn bộ đệm. |
| **Bước 2** | `BLE_HandleCommand()` (Ex 10.2) | Giải mã lệnh từ ứng dụng Smartphone (`OPEN`, `CLOSE`, `RESET`) để điều khiển thiết bị. | Tách tầng xử lý chuỗi ra khỏi ISR (chạy trong `while (1)`). |
| **Bước 3** | `BLE_SendTelemetry()` (Ex 10.3) | Đóng gói chuỗi thông số gọn ≤ 20 byte gửi định kỳ lên điện thoại. | Tối ưu theo ngưỡng `ATT_MTU = 23 B` (payload tối đa 20 byte/gói). |
| **Tổng hợp** | Mã nguồn hoàn chỉnh (Ex 10.1–10.4) | Điều khiển cổng, tắt báo động và cập nhật cảm biến 2 chiều qua BLE. | Cầu nối GATT (`0xFFE1`) ↔ UART không chặn. |

#### Bước 1 (Chức năng thu nhận không chặn — Ex 10.1): Gom từng byte ngắt UART thành dòng lệnh

- **Công năng trong hệ thống:** Hứng trọn chuỗi lệnh bất đồng bộ gửi từ điện thoại mà không làm chậm quá trình quét cảm biến hay điều khiển động cơ cổng.

```c
static char     g_bleLine[32];
static uint8_t  g_bleIdx = 0;
static volatile uint8_t g_bleReady = 0;

void BLE_PushRxByteISR(uint8_t byte)
{
    if (byte == '\n' || byte == '\r') {
        g_bleLine[g_bleIdx] = '\0';
        if (g_bleIdx > 0U) g_bleReady = 1U;
        g_bleIdx = 0U;
    } else if (g_bleIdx < (sizeof(g_bleLine) - 1U)) {
        g_bleLine[g_bleIdx++] = (char)byte;
    }
}
```

#### Bước 2 (Chức năng giải mã điều khiển — Ex 10.2): Thực thi lệnh từ Smartphone

- **Công năng trong hệ thống:** Cho phép chủ nhà bấm nút trên điện thoại để mở cổng, đóng cổng hoặc kiểm tra trạng thái an ninh từ khoảng cách 10–30 m.

```c
void BLE_HandleCommand(const char *cmd, uint8_t *gateCmd)
{
    if (strcmp(cmd, "OPEN") == 0)       { *gateCmd = 1U; }
    else if (strcmp(cmd, "CLOSE") == 0) { *gateCmd = 2U; }
    else if (strcmp(cmd, "STOP") == 0)  { *gateCmd = 0U; }
}
```

#### Bước 3 (Chức năng gửi dữ liệu gọn MTU — Ex 10.3): Truyền bản tin cảm biến ≤ 20 byte

- **Công năng trong hệ thống:** Nén bản tin nhiệt độ và trạng thái báo động gọn trong đúng 1 gói BLE Notification (≤ 20 byte) giúp tiết kiệm năng lượng RF và tránh phân mảnh gói trên điện thoại.

```c
void BLE_SendCompactStatus(UART_HandleTypeDef *huart, float tempC, uint8_t alarm)
{
    char pkt[20]; /* Vừa khít 1 gói ATT payload 20 byte */
    int len = snprintf(pkt, sizeof(pkt), "T=%.1f,A=%u\n", tempC, alarm);
    if (len > 0)
    {
        HAL_UART_Transmit(huart, (uint8_t *)pkt, (uint16_t)len, 50);
    }
}
```

### 10.4.3. Tổng Hợp Mã Nguồn Hoàn Chỉnh Của Chương (Examples 10.1 – 10.4)

#### 1. Khởi Tạo Ngắt Nhận Ký Tự Không Chặn (Non-blocking UART RX)

**Cơ sở lý thuyết & cơ chế đệm dòng bất đồng bộ:** Module BLE (`HM-10`/`HC-08`) chuyển đổi trong suốt gói tin GATT thành luồng UART nối vào `USART3`. Trình phục vụ ngắt `HAL_UART_RxCpltCallback()` nhận từng byte một mà không chặn CPU, tích lũy vào mảng đệm dòng `bleRxBuf[]` kèm kiểm tra giới hạn độ dài chống tràn bộ đệm, bật cờ `bleCmdReady` khi gặp ký tự kết thúc dòng (`'\n'`/`'\r'`) rồi lập tức gọi lại `HAL_UART_Receive_IT()` để duy trì trạng thái lắng nghe liên tục.

```c
#include "main.h"
#include <string.h>
#include <stdio.h>
#include <stdbool.h>

extern UART_HandleTypeDef huart3;

#define BLE_BUF_SIZE 64
static char bleRxBuffer[BLE_BUF_SIZE];
static uint8_t bleRxIndex = 0;
static uint8_t incomingByte;
static volatile bool hasNewCommand = false;

/* Bắt đầu kích hoạt ngắt nhận từng byte */
void BLE_StartReceiveIT(void)
{
    HAL_UART_Receive_IT(&huart3, &incomingByte, 1);
}

/* Callback ngắt nhận của STM32 HAL */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    if (huart->Instance == USART3)
    {
        /* Ký tự kết thúc lệnh (\r hoặc \n) */
        if (incomingByte == '\r' || incomingByte == '\n')
        {
            if (bleRxIndex > 0)
            {
                bleRxBuffer[bleRxIndex] = '\0'; /* Chốt chuỗi */
                hasNewCommand = true;
            }
        }
        else
        {
            if (bleRxIndex < (BLE_BUF_SIZE - 1))
            {
                bleRxBuffer[bleRxIndex++] = (char)incomingByte;
            }
        }
        /* Tiếp tục nhận byte tiếp theo */
        HAL_UART_Receive_IT(&huart3, &incomingByte, 1);
    }
}

/* Gửi chuỗi phản hồi không dây lên điện thoại */
void BLE_SendString(const char *msg)
{
    HAL_UART_Transmit(&huart3, (uint8_t *)msg, strlen(msg), 100);
}
```

---

#### 2. Máy Phân Phối Lệnh Điều Khiển Đóng Mở Cổng (Example 10.1)

**Cơ sở lý thuyết & phân tích giao thức lệnh văn bản:** Tầng ứng dụng trong `while (1)` tách rời hoàn toàn khỏi ISR: khi cờ `bleCmdReady` được bật, bộ phân phối so khớp chuỗi lệnh ASCII chuẩn hóa từ ứng dụng Smartphone (`OPEN`, `CLOSE`, `STATUS`, `RESET`), kích hoạt tương ứng máy trạng thái phần cứng và gửi bản tin xác nhận phản hồi về điện thoại.

```c
void BLE_CommandDispatcher_Task(void)
{
    if (!hasNewCommand) return;
    hasNewCommand = false;

    printf("[BLE RECEIVED]: %s\r\n", bleRxBuffer);

    /* Phân loại và thực thi lệnh */
    if (strcmp(bleRxBuffer, "OPEN") == 0 || strcmp(bleRxBuffer, "O") == 0)
    {
        /* Kích hoạt Relay mở cổng */
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_8, GPIO_PIN_SET);
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_9, GPIO_PIN_RESET);
        BLE_SendString("ACK: DANG MO CONG...\r\n");
    }
    else if (strcmp(bleRxBuffer, "CLOSE") == 0 || strcmp(bleRxBuffer, "C") == 0)
    {
        /* Kích hoạt Relay đóng cổng */
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_8, GPIO_PIN_RESET);
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_9, GPIO_PIN_SET);
        BLE_SendString("ACK: DANG DONG CONG...\r\n");
    }
    else if (strcmp(bleRxBuffer, "STOP") == 0 || strcmp(bleRxBuffer, "S") == 0)
    {
        /* Dừng phanh động cơ tức thì */
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_8, GPIO_PIN_RESET);
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_9, GPIO_PIN_RESET);
        BLE_SendString("ACK: DA DUNG CONG TUC THOI!\r\n");
    }
    else if (strcmp(bleRxBuffer, "GET_STATUS") == 0)
    {
        /* Gửi thông tin trạng thái đầy đủ */
        char telemetryBuf[64];
        float tempVal = 28.6f;
        snprintf(telemetryBuf, sizeof(telemetryBuf), "STATUS: TEMP=%.1fC,ALARM=SAFE\r\n", tempVal);
        BLE_SendString(telemetryBuf);
    }
    else
    {
        BLE_SendString("ERR: Lenh khong hop le! Dung OPEN, CLOSE, STOP, GET_STATUS\r\n");
    }

    bleRxIndex = 0; /* Xóa bộ đệm */
}
```

---

#### 3. Báo Cáo Định Kỳ Trạng Thái Môi Trường Lên Smartphone (Example 10.2)

**Cơ sở lý thuyết & quản lý băng thông BLE:** Nhằm tối ưu năng lượng và phù hợp chu kỳ *Connection Interval* của chuẩn BLE (tránh tràn gói MTU 20 byte trên GATT Characteristic `0xFFE1`), hàm sử dụng định thời không chặn `HAL_GetTick()` để gửi bản tin tổng hợp nhiệt độ, khí gas và trạng thái báo động theo chu kỳ hợp lý (1–2 giây/lần).

```c
void BLE_PeriodicTelemetry_Task(void)
{
    static uint32_t lastReport = 0;
    if (HAL_GetTick() - lastReport < 2000) return;
    lastReport = HAL_GetTick();

    /* Kiểm tra chân PE6 xem điện thoại đã kết nối Bluetooth hay chưa */
    if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_6) == GPIO_PIN_SET)
    {
        char reportPacket[64];
        float currentTemp = 29.2f; /* Đọc từ DS18B20 */
        bool gasAlert = (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_2) == GPIO_PIN_SET);

        snprintf(reportPacket, sizeof(reportPacket),
                 "[TELEMETRY] T:%.1f C | GAS:%s\r\n",
                 currentTemp, gasAlert ? "NGUY HIEM" : "AN TOAN");

        BLE_SendString(reportPacket);
    }
}
```

---

## 10.5. "UNDER THE HOOD" & CASE STUDY (THEO GIÁO TRÌNH ARM)

### 10.5.1. Under the Hood (10.3.1): Kiến Trúc Bảo Mật & Ghép Đôi (BLE Security & Bonding)
- **Tầng Security Manager (SM):** Hỗ trợ mã hóa dữ liệu vô tuyến bằng thuật toán chuẩn quân đội **AES-128 bit**.
- **Cơ chế ghép đôi (Pairing & Bonding):**
  1. *Just Works:* Không cần nhập mã, dùng cho thiết bị không có màn hình/bàn phím.
  2. *Passkey Entry:* Vi điều khiển sinh mã số 6 chữ số ngẫu nhiên hiển thị trên màn hình LCD, người dùng phải nhập đúng 6 số này trên điện thoại để xác thực.
  3. *Lưu trữ khóa liên kết (Bonding):* Sau khi ghép đôi lần đầu, hai bên lưu khóa giải mã Long Term Key (LTK) vào bộ nhớ Flash. Ở các lần sau, thiết bị tự động nhận diện và kết nối được mã hóa mà không cần hỏi lại mã xác nhận.

### 10.5.2. Case Study (10.4.1): Thiết Bị Cầu Nối Không Dây Công Nghiệp (Industrial Wireless Bolt)
- **Bối cảnh ứng dụng:** Trong các nhà máy thép và hóa chất, các tủ điện điều khiển chứa điện áp cao thế 380V – 10kV và môi trường kín chống bụi chống cháy nổ IP67.
- **Giải pháp thiết bị Bolt:**
  - Một module BLE công nghiệp được đục lỗ lắp xuyên qua nóc tủ điện kim loại.
  - Bên trong tủ: Module kết nối với vi điều khiển qua bus UART/CAN cách ly quang.
  - Bên ngoài tủ: Phần ăng-ten vòm bán cầu phát sóng BLE ra ngoài.
  - **Lợi ích an toàn vượt trội:** Kỹ sư bảo trì chỉ cần cầm máy tính bảng đứng cách xa $10\text{ mét}$ là có thể đọc toàn bộ lịch sử nhiệt độ cuộn dây, chẩn đoán lỗi biến tần mà **không cần mở cửa tủ điện**, loại bỏ hoàn toàn nguy cơ phóng hồ quang điện (Arc Flash) gây tử vong.

---

## 10.6. CÂU HỎI ÔN TẬP VÀ BÀI TẬP THIẾT KẾ CHƯƠNG 10

1. **Câu hỏi 1 (Lý thuyết vô tuyến BLE):** *Tại sao trong 40 kênh của BLE, 3 kênh quảng bá (Advertising) lại được đặt ở các kênh 37 (2402MHz), 38 (2426MHz) và 39 (2480MHz)? Ý nghĩa của việc sắp xếp này đối với sự cùng tồn tại của sóng Wi-Fi là gì?*
2. **Câu hỏi 2 (Kiến trúc GATT):** *Giải thích sự khác biệt cơ bản giữa thuộc tính đặc tính `Notify` và `Indicate` trong giao thức GATT. Khi nào ta nên chọn `Notify` và khi nào bắt buộc dùng `Indicate`?*
3. **Câu hỏi 3 (Lập trình ngắt UART):** *Tại sao khi nhận dữ liệu từ module BLE, ta bắt buộc phải sử dụng hàm ngắt `HAL_UART_Receive_IT` thay vì hàm chờ thăm dò `HAL_UART_Receive`?*
4. **Bài tập thiết kế hệ thống:** *Thiết kế một thiết bị đeo tay theo dõi nhịp tim bệnh nhân chạy bằng pin CR2032 sử dụng vi điều khiển ARM và module BLE. Hãy tính toán năng lượng tiêu thụ trung bình và thời gian hoạt động của pin nếu thiết bị ngủ sâu 99% thời gian và thức dậy phát gói tin đo nhịp tim mỗi 1 giây một lần.*
