# CHƯƠNG 6: MÀN HÌNH HIỂN THỊ VÀ CÁC CHUẨN GIAO TIẾP VI MẠCH (I2C, 1-WIRE, SPI) TRÊN STM32F407
*(Biên soạn dựa trên Chapter 6: LCD Displays and Communication between Integrated Circuits - Arm Education Textbook kết hợp Chuẩn kỹ thuật công nghiệp 1-Wire DS18B20 trên STM32F407)*

---

## 6.1. MỤC TIÊU CỦA CHƯƠNG
- **Bối cảnh kiến thức:** Sinh viên đã thành thạo giao tiếp nối tiếp UART điểm - điểm ở Chương 2; chương này trang bị cho sinh viên khả năng làm chủ toàn bộ **các chuẩn giao tiếp vi mạch cốt lõi trên bo mạch**: Bus song song GPIO 4-bit, **Bus 2 dây I<sup>2</sup>C**, **Bus 1 dây 1-Wire** và **Bus 4 dây tốc độ cao SPI**.
- **Mục tiêu chi tiết:**
  1. Điều khiển màn hình ký tự LCD 16x2 trực tiếp bằng GPIO ở chế độ 4-bit (chân `PD0..PD5` trên STM32F407) (Examples 6.1 & 6.2).
  2. Nắm vững nguyên lý bus I<sup>2</sup>C: Cấu trúc Open-Drain, điện trở kéo lên R<sub>p</sub>, địa chỉ 7-bit, bit ACK/NACK và điều khiển LCD 16x2 qua IC mở rộng PCF8574 trên bus `I2C1` (`PB6, PB7`) (Example 6.3).
  3. **Làm chủ chuẩn giao tiếp 1-Wire (Dallas/Maxim):** Cấu trúc bus 1 dây dữ liệu, điện trở kéo lên 4.7 kΩ, định thời micro-giây khắt khe (Reset/Presence pulse, Write 0/1, Read time slots), và ghép nối cảm biến nhiệt độ kỹ thuật số chính xác cao **DS18B20** trên chân `PB12`.
  4. Nắm vững nguyên lý bus SPI: 4 chế độ hoạt động (`CPOL`, `CPHA`), truyền song công toàn phần tốc độ cao và điều khiển màn hình đồ họa Graphical LCD (OLED SSD1306 / TFT ST7735) qua `SPI1` (`PA5, PA7, PB0, PB1`) (Examples 6.4 & 6.5).
  5. Phân tích so sánh toàn diện 4 chuẩn: **Song song vs 1-Wire vs I<sup>2</sup>C vs SPI** về số dây, tốc độ, khoảng cách và độ phức tạp phần cứng (Under the Hood mở rộng).

---

## 6.2. SO SÁNH 4 PHƯƠNG THỨC TRUYỀN THÔNG VI MẠCH TRÊN STM32F407

Khi tích hợp đồng thời màn hình hiển thị, cảm biến nhiệt độ số và bộ nhớ ngoài vào một vi điều khiển có số chân hữu hạn, kỹ sư phải lựa chọn chuẩn bus phù hợp dựa trên ba tiêu chí: số chân GPIO tiêu tốn, tốc độ truyền (băng thông) và cự ly dây dẫn. **Hình 6.1** tổng hợp kiến trúc và đặc tính cốt lõi của bốn phương thức truyền thông nội mạch phổ biến nhất trên STM32F407.

<p align="center"><img src="assets/ch06/fig06_01_so_sanh_4_bus_gpio_i2c_1wire_spi.png" alt="So sánh bốn chuẩn giao tiếp vi mạch GPIO song song, I2C, 1-Wire và SPI trên STM32F407" width="780"/></p>
<p align="center"><em>Hình 6.1: So sánh đặc tính kỹ thuật và tài nguyên chân của bốn chuẩn giao tiếp vi mạch trên STM32F407 (GPIO 4-bit, I2C, 1-Wire và SPI).</em></p>

---

## 6.3. ĐIỀU KHIỂN MÀN HÌNH LCD 16×2 QUA GPIO VÀ BUS I<sup>2</sup>C (EXAMPLES 6.1 – 6.3)

### 6.3.1. Cơ sở lý thuyết và điều khiển LCD 16×2 chế độ 4-bit song song (Examples 6.1 & 6.2)

Màn hình ký tự LCD 16×2 dùng vi mạch điều khiển chuẩn công nghiệp **HD44780** sở hữu hai thanh ghi nội: **Thanh ghi Lệnh (IR — Instruction Register)** khi `RS = 0` và **Thanh ghi Dữ liệu (DR — Data Register)** khi `RS = 1`. Thay vì dùng đủ 8 dây dữ liệu `D0`–`D7`, chế độ **4-bit song song** chỉ sử dụng 6 chân GPIO (`PD0`: RS, `PD1`: EN, `PD2`–`PD5`: `D4`–`D7`), tách mỗi byte thành hai nửa (*nibble*): 4 bit cao gửi trước, 4 bit thấp gửi sau. Sau khi đặt dữ liệu ổn định trên `D4`–`D7`, vi điều khiển tạo xung cạnh xuống trên chân `EN` (`1 → 0`, độ rộng xung cao ≥ 450 ns) để HD44780 chốt dữ liệu. Chuỗi lệnh khởi tạo chuẩn 4-bit gồm: `0x33` → `0x32` (chuyển sang 4-bit) → `0x28` (2 dòng, ma trận 5×8) → `0x0C` (bật hiển thị, tắt con trỏ) → `0x06` (tự động tăng địa chỉ) → `0x01` (xóa màn hình).

**Đoạn mã chức năng cơ sở (Ex 6.1 — Gửi 1 nửa byte 4-bit và tạo xung chốt `EN`):**
- **Công năng trong hệ thống:** Đẩy 4 bit dữ liệu ra các chân `PD2`–`PD5` và phát cạnh xuống trên chân `EN` (`PD1`) để chốt dữ liệu vào thanh ghi nội HD44780; đây là hàm nền tảng xây dựng nên `LCD4_SendByte()` và `LCD4_Print()`.

```c
static void LCD4_SendNibble(uint8_t nibble)
{
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_2, (nibble & 0x01U) ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_3, (nibble & 0x02U) ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_4, (nibble & 0x04U) ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_5, (nibble & 0x08U) ? GPIO_PIN_SET : GPIO_PIN_RESET);

    /* Tạo xung chốt cạnh xuống trên chân EN (tối thiểu > 450 ns) */
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_1, GPIO_PIN_SET);
    HAL_Delay(1);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_1, GPIO_PIN_RESET);
}
```

### 6.3.2. Cơ sở lý thuyết bus I<sup>2</sup>C và điều khiển LCD qua PCF8574 (Example 6.3)

Bus **I<sup>2</sup>C** (*Inter-Integrated Circuit*) cho phép ghép tối đa 127 thiết bị tớ (*Slave*) chỉ bằng **2 dây** (`SCL` xung nhịp, `SDA` dữ liệu) ở cấu trúc **Open-Drain** kèm cặp điện trở kéo lên ngoài R<sub>p</sub> (chuẩn công nghiệp **4.7 kΩ**, nằm giữa giới hạn dưới chịu dòng chìm `I_OL ≤ 3 mA` và giới hạn trên theo thời gian tăng cạnh `t_r ≤ 1000 ns` của điện dung ký sinh đường dây). Mọi phiên truyền tuân theo khung: **START** (`SDA` tụt `1 → 0` khi `SCL = 1`) → **Địa chỉ 7-bit + bit R/W** → **ACK** (Slave kéo `SDA = 0` ở xung thứ 9) → **Các byte dữ liệu + ACK** → **STOP** (`SDA` lên `0 → 1` khi `SCL = 1`).

- **Chân kết nối STM32F407:** `PB6` (SCL), `PB7` (SDA) cấu hình Alternate Function AF4 (`I2C1`).
- **Địa chỉ I<sup>2</sup>C của PCF8574:** Mặc định 7-bit là `0x27` (hoặc `0x3F` với PCF8574A), dịch trái 1 bit theo chuẩn STM32 HAL thành `0x4E` (`0x27 << 1`).
- **Nguyên lý truyền 4-bit qua PCF8574:** Mỗi byte gửi ra LCD được tách thành 4 bit cao (`data & 0xF0`) và 4 bit thấp (`(data << 4) & 0xF0`); mỗi nửa byte được truyền thành cặp gói I<sup>2</sup>C với bit `EN = 1` (`0x04`) rồi `EN = 0` (`0x00`), kèm bit đèn nền `BL = 0x08` và bit chọn thanh ghi `RS`, nhằm tạo cạnh xung chốt dữ liệu vào bộ điều khiển HD44780.

```c
#include "main.h"

extern I2C_HandleTypeDef hi2c1;
#define LCD_ADDR  (0x27 << 1)

void LCD_I2C_Send(uint8_t data, uint8_t rs)
{
    uint8_t high = data & 0xF0;
    uint8_t low  = (data << 4) & 0xF0;
    uint8_t bl   = 0x08; // Bật đèn nền Backlight

    uint8_t pkt[4];
    pkt[0] = high | rs | bl | 0x04; // EN = 1
    pkt[1] = high | rs | bl | 0x00; // EN = 0
    pkt[2] = low  | rs | bl | 0x04; // EN = 1
    pkt[3] = low  | rs | bl | 0x00; // EN = 0

    HAL_I2C_Master_Transmit(&hi2c1, LCD_ADDR, pkt, 4, 100);
}

void LCD_Print_Status(float temp, bool gasAlert)
{
    char buf[16];
    LCD_I2C_Send(0x80, 0); // Về đầu dòng 1
    snprintf(buf, sizeof(buf), "TEMP: %.1f C", temp);
    for (char *p = buf; *p; p++) LCD_I2C_Send(*p, 1);

    LCD_I2C_Send(0xC0, 0); // Về đầu dòng 2
    char *gasMsg = gasAlert ? "GAS: DETECTED! " : "GAS: NORMAL    ";
    for (char *p = gasMsg; *p; p++) LCD_I2C_Send(*p, 1);
}
```

---

## 6.4. CHUYÊN ĐỀ SÂU: CHUẨN GIAO TIẾP 1-WIRE VÀ CẢM BIẾN NHIỆT ĐỘ DS18B20

<p align="center"><img src="assets/ch06/fig06_02_gian_do_dinh_thoi_i2c_va_1wire.png" alt="Giản đồ định thời Reset Presence bus 1-Wire DS18B20 và khung truyền bus I2C PCF8574" width="780"/></p>
<p align="center"><em>Hình 6.2: Giản đồ định thời chu trình Reset/Presence trên bus 1-Wire (DS18B20) và khung truyền địa chỉ 7-bit + ACK trên bus I2C (PCF8574).</em></p>

Chuẩn truyền thông **1-Wire** do Dallas Semiconductor phát minh là giải pháp độc đáo cho phép vi điều khiển giao tiếp với các cảm biến kỹ thuật số chỉ bằng **duy nhất 1 đường dây dữ liệu (DQ)** và 1 dây mass (GND):

<p align="center"><img src="assets/ch06/fig06_03_so_do_mach_1wire_ds18b20_va_i2c_spi.png" alt="Sơ đồ mạch ghép nối bus 1-Wire DS18B20, bus I2C1 LCD PCF8574 và bus SPI OLED" width="780"/></p>
<p align="center"><em>Hình 6.3: Sơ đồ mạch ghép nối bus 1-Wire cho cảm biến DS18B20 (Open-Drain + 4.7 kΩ), bus I2C1 LCD PCF8574 và bus SPI màn hình OLED SSD1306.</em></p>

### 1. Đặc tính kỹ thuật cảm biến nhiệt độ số DS18B20:
- **Dải đo nhiệt độ:** -55°C – +125°C, độ chính xác ± 0.5°C trong khoảng -10°C – +85°C.
- **Độ phân giải cấu hình:** 9, 10, 11 hoặc 12 bit (12-bit tương ứng bước nhảy lượng tử siêu mịn 0.0625°C).
- **Mã định danh ROM 64-bit duy nhất (Unique 64-bit Lasered ROM):** Mỗi con chip xuất xưởng đều có một số định danh nhị phân riêng biệt, cho phép ghép song song hàng chục cảm biến DS18B20 trên cùng 1 đường dây 1-Wire duy nhất kéo dài hàng chục mét trong nhà xưởng!

### 2. Giản đồ định thời micro-giây (µs) khắt khe của chuẩn 1-Wire:
Vì không có dây xung nhịp riêng, việc đồng bộ hoàn toàn dựa trên các khoảng thời gian trễ chính xác:
- **Xung khởi tạo (Reset Pulse):** Master kéo đường dây xuống 0V trong tối thiểu 480µs, sau đó thả nổi đường dây.
- **Xung hiện diện (Presence Pulse):** Điện trở R<sub>pullup</sub> kéo đường dây lên 3.3V. Sau khoảng 15 – 60µs, nếu có cảm biến DS18B20 trên bus, cảm biến sẽ chủ động kéo đường dây xuống 0V trong 60 – 240µs để báo cáo: *"Tôi đang có mặt và sẵn sàng!"*.
- **Khe thời gian Ghi bit '0' (Write 0 Slot):** Master kéo đường dây xuống thấp trong 60 – 120µs rồi thả nổi.
- **Khe thời gian Ghi bit '1' (Write 1 Slot):** Master kéo đường dây xuống thấp chỉ trong 1 – 15µs rồi lập tức thả nổi trong phần còn lại của chu kỳ 60µs.
- **Khe thời gian Đọc bit (Read Slot):** Master kéo đường dây xuống thấp trong 1 – 3µs rồi thả nổi. Master đọc trạng thái logic của đường dây tại thời điểm micro-giây thứ 12 – 15µs.

### 3. Hiện thực hóa mã nguồn giao tiếp 1-Wire DS18B20 trên STM32F407:
Sử dụng bộ đếm chu kỳ máy DWT (Data Watchpoint and Trace) tích hợp sẵn trong lõi ARM Cortex-M4 để tạo hàm trễ micro-giây chính xác tuyệt đối:

```c
#include "main.h"

#define DS18B20_PORT  GPIOB
#define DS18B20_PIN   GPIO_PIN_12

// Khởi tạo bộ đếm chu kỳ Cortex-M4 DWT để tạo trễ micro-giây
void DWT_Delay_Init(void)
{
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
}

void Delay_us(uint32_t us)
{
    uint32_t ticks = us * (SystemCoreClock / 1000000); // 168 chu kỳ/us tại 168MHz
    uint32_t start = DWT->CYCCNT;
    while ((DWT->CYCCNT - start) < ticks);
}

void Set_Pin_Output_OD(void)
{
    GPIO_InitTypeDef GPIO_InitStruct = {0};
    GPIO_InitStruct.Pin = DS18B20_PIN;
    GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_OD; // Cực máng hở Open-Drain
    GPIO_InitStruct.Pull = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_HIGH;
    HAL_GPIO_Init(DS18B20_PORT, &GPIO_InitStruct);
}

// 1. Gửi xung Reset và chờ xung Presence từ DS18B20
uint8_t DS18B20_Reset(void)
{
    HAL_GPIO_WritePin(DS18B20_PORT, DS18B20_PIN, GPIO_PIN_RESET);
    Delay_us(480); // Kéo thấp 480us

    HAL_GPIO_WritePin(DS18B20_PORT, DS18B20_PIN, GPIO_PIN_SET); // Thả nổi
    Delay_us(80);  // Chờ DS18B20 kéo thấp

    uint8_t presence = (HAL_GPIO_ReadPin(DS18B20_PORT, DS18B20_PIN) == GPIO_PIN_RESET) ? 1 : 0;
    Delay_us(400); // Chờ hết chu kỳ Reset
    return presence;
}

// 2. Ghi 1 bit ra bus 1-Wire
void DS18B20_WriteBit(uint8_t bit)
{
    if (bit)
    {
        HAL_GPIO_WritePin(DS18B20_PORT, DS18B20_PIN, GPIO_PIN_RESET);
        Delay_us(2);   // Kéo thấp ngắn 2us
        HAL_GPIO_WritePin(DS18B20_PORT, DS18B20_PIN, GPIO_PIN_SET); // Thả nổi
        Delay_us(60);
    }
    else
    {
        HAL_GPIO_WritePin(DS18B20_PORT, DS18B20_PIN, GPIO_PIN_RESET);
        Delay_us(60);  // Kéo thấp dài 60us
        HAL_GPIO_WritePin(DS18B20_PORT, DS18B20_PIN, GPIO_PIN_SET); // Thả nổi
        Delay_us(2);
    }
}

// 3. Đọc 1 bit từ bus 1-Wire
uint8_t DS18B20_ReadBit(void)
{
    HAL_GPIO_WritePin(DS18B20_PORT, DS18B20_PIN, GPIO_PIN_RESET);
    Delay_us(2);
    HAL_GPIO_WritePin(DS18B20_PORT, DS18B20_PIN, GPIO_PIN_SET); // Thả nổi
    Delay_us(10); // Lấy mẫu tại 12us

    uint8_t bit = (HAL_GPIO_ReadPin(DS18B20_PORT, DS18B20_PIN) == GPIO_PIN_SET) ? 1 : 0;
    Delay_us(50);
    return bit;
}

void DS18B20_WriteByte(uint8_t data)
{
    for (int i = 0; i < 8; i++)
    {
        DS18B20_WriteBit(data & (1 << i));
    }
}

uint8_t DS18B20_ReadByte(void)
{
    uint8_t data = 0;
    for (int i = 0; i < 8; i++)
    {
        if (DS18B20_ReadBit()) data |= (1 << i);
    }
    return data;
}

// 4. Hàm đọc nhiệt độ hoàn chỉnh trả về giá trị độ C (float)
float DS18B20_ReadTemperature(void)
{
    if (!DS18B20_Reset()) return -999.0f; // Lỗi: Không thấy cảm biến

    DS18B20_WriteByte(0xCC); // Skip ROM (chỉ có 1 cảm biến trên bus)
    DS18B20_WriteByte(0x44); // Convert Temperature

    HAL_Delay(750); // Chờ 750ms chuyển đổi 12-bit

    DS18B20_Reset();
    DS18B20_WriteByte(0xCC); // Skip ROM
    DS18B20_WriteByte(0xBE); // Read Scratchpad

    uint8_t tempLSB = DS18B20_ReadByte(); // Byte 0
    uint8_t tempMSB = DS18B20_ReadByte(); // Byte 1

    int16_t rawTemp = (tempMSB << 8) | tempLSB;
    // Mỗi đơn vị LSB của DS18B20 tương ứng 0.0625 độ C (1/16 độ C)
    return (float)rawTemp * 0.0625f;
}
```

---

## 6.5. ĐIỀU KHIỂN MÀN HÌNH ĐỒ HỌA GRAPHICAL LCD QUA BUS SPI (EXAMPLES 6.4 & 6.5)

### 6.5.1. Cơ sở lý thuyết bus SPI và 4 chế độ xung nhịp (`CPOL`, `CPHA`)

**SPI** (*Serial Peripheral Interface*) là chuẩn truyền thông nối tiếp **đồng bộ, song công toàn phần (Full-Duplex)** sử dụng tầng ngõ ra đẩy–kéo (**Push-Pull**), cho phép đạt tốc độ truyền vượt trội so với I<sup>2</sup>C (lên tới 42 Mbits/s trên `SPI1` thuộc bus `APB2` 84 MHz của STM32F407). Về bản chất phần cứng, Master và Slave mỗi bên chứa một **thanh ghi dịch 8-bit** nối thành vòng kín: mỗi chu kỳ xung nhịp `SCK`, Master đẩy 1 bit ra đường `MOSI` (*Master Out Slave In*) đồng thời nhận về 1 bit từ đường `MISO` (*Master In Slave Out*). Với màn hình đồ họa OLED SSD1306 chỉ cần nhận dữ liệu hiển thị (không cần đọc ngược), ta dùng chế độ 1 chiều (*Transmit-Only Master*) gồm 4 đường tín hiệu chính: `SCK`, `MOSI`, `/CS` (chọn chip, tích cực mức thấp `0`) và `D/C` (phân biệt gói Lệnh `0` và gói Dữ liệu điểm ảnh `1`).

Sự đồng bộ pha giữa đường xung nhịp và đường dữ liệu được quy định bởi 2 bit cấu hình `CPOL` (*Clock Polarity* — mức logic nghỉ của `SCK`) và `CPHA` (*Clock Phase* — cạnh xung lấy mẫu dữ liệu), tạo thành **4 chế độ SPI chuẩn**:

| Chế độ SPI | `CPOL` | `CPHA` | Mức nghỉ `SCK` | Cạnh lấy mẫu (Sample) | Cạnh dịch dữ liệu (Shift) | Thiết bị tiêu biểu |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Mode 0** | `0` | `0` | Thấp (`0`) | Cạnh lên (Rising — cạnh 1) | Cạnh xuống (Falling) | **OLED SSD1306**, thẻ SD, Flash W25Q16 |
| **Mode 1** | `0` | `1` | Thấp (`0`) | Cạnh xuống (Falling — cạnh 2) | Cạnh lên (Rising) | Một số bộ chuyển đổi ADC/DAC SPI |
| **Mode 2** | `1` | `0` | Cao (`1`) | Cạnh xuống (Falling — cạnh 1) | Cạnh lên (Rising) | Thiết bị đo lường công nghiệp |
| **Mode 3** | `1` | `1` | Cao (`1`) | Cạnh lên (Rising — cạnh 2) | Cạnh xuống (Falling) | Cảm biến quán tính IMU, **OLED SSD1306** |

**Tính toán tốc độ truyền và thời gian làm tươi màn hình:** Với `SPI1` nối bus `APB2` (f<sub>PCLK2</sub> = 84 MHz) và hệ số chia trước `Prescaler = 8`, tần số xung nhịp bus là f<sub>SCK</sub> = 84 / 8 = 10.5 MHz. Thời gian truyền trọn bộ đệm khung hình 1024 byte (8192 bit) chỉ mất:

$$
t_{\text{frame}} = \frac{1024 \times 8\text{ bit}}{10.5 \times 10^6\text{ bit/s}} \approx 0.78\text{ ms}
$$

Nhờ băng thông lớn này, vi điều khiển có thể vẽ đồ thị biến thiên nhiệt độ mượt mà theo thời gian thực (tần số làm tươi thực tế dễ dàng đạt 30–60 FPS) mà chỉ tiêu tốn chưa tới 5% thời gian CPU.

### 6.5.2. Kiến trúc bộ nhớ hiển thị GDDRAM SSD1306 và thuật toán ánh xạ điểm ảnh

Màn hình OLED đơn sắc `SSD1306` có độ phân giải **128 cột × 64 hàng** (tổng cộng 8192 điểm ảnh). Thay vì tổ chức theo từng hàng ngang, bộ nhớ hiển thị nội **GDDRAM** chia màn hình theo chiều dọc thành **8 trang (`Page 0` – `Page 7`)**, mỗi trang cao 8 pixel và rộng 128 cột (128 byte). Trong mỗi byte, bit trọng số thấp nhất (`bit 0`) điều khiển điểm ảnh trên cùng và `bit 7` điều khiển điểm ảnh dưới cùng của trang đó.

Vì giao diện SPI của module OLED không hỗ trợ đọc ngược GDDRAM, STM32F407 phải duy trì một bản sao bộ đệm khung hình trong SRAM là mảng `uint8_t frameBuffer[1024]` (`128 × 64 / 8 = 1024 byte`). Mọi hàm vẽ đồ họa (`DrawPixel`, `DrawLine`, vẽ đồ thị) thao tác trực tiếp trên mảng RAM theo công thức ánh xạ tọa độ `(x, y)` (với `0 ≤ x ≤ 127`, `0 ≤ y ≤ 63`):

$$
\text{index} = x + \left\lfloor \frac{y}{8} \right\rfloor \times 128, \qquad \text{bitMask} = 1 \ll (y \bmod 8)
$$

Sau khi hoàn tất vẽ toàn bộ khung hình trên RAM, vi điều khiển kéo `D/C = 1` và đẩy liên tục 1024 byte ra bus SPI trong một lần truyền duy nhất (*Batch Transfer*), loại bỏ hoàn toàn hiện tượng nhấp nháy hình ảnh (*flickering*).

### 6.5.3. Phân bổ chân và cấu hình STM32CubeMX

| Tín hiệu OLED | Chân STM32 (`SPI1` chuẩn Lab 08) | Phương án `SPI2` (Tích hợp Capstone F4VE) | Chức năng & Cấu hình |
| :---: | :---: | :---: | :--- |
| `SCK` (`D0`) | `PA5` (`SPI1_SCK`, AF5) | `PB13` (`SPI2_SCK`, AF5) | Xung nhịp đồng bộ SPI Mode 0 (`CPOL=0, CPHA=0`) |
| `MOSI` (`D1`) | `PA7` (`SPI1_MOSI`, AF5) | `PB15` (`SPI2_MOSI`, AF5) | Dữ liệu từ STM32 truyền sang SSD1306 (MSB First) |
| `/CS` | `PB0` (`GPIO_Output`) | `PB12` (`GPIO_Output`) | Chọn chip tích cực mức thấp (`0` = Chọn, `1` = Nhả) |
| `D/C` | `PB1` (`GPIO_Output`) | `PB14` (`GPIO_Output`) | Chọn chế độ (`0` = Lệnh điều khiển, `1` = Dữ liệu ảnh) |
| `RES` | `PC5` hoặc `PB2` (tùy chọn) | `PC5` (`GPIO_Output`) | Xung Reset cứng tích cực mức thấp khi khởi động |
| `VCC` / `GND` | `3V3` / `GND` | `3V3` / `GND` | Nguồn nuôi logic 3.3 V |

> [!IMPORTANT]
> **Lưu ý bố trí phần cứng đặc thù trên kit STM32 F4VE (Black Board):** Như đã phân tích tại **Bảng 1.5 (Chương 1)**, chân `PA7` nối sẵn LED `D3`, chân `PB0` nối cứng chân `/CS` của IC Flash `W25Q16JV` hàn trên bo và chân `PB2` là jumper `BOOT1`. Khi thực hành độc lập theo sơ đồ `SPI1` (Lab 08), không bật Flash ngoài cùng lúc và thay chân `RES` bằng `PC5`. Khi tích hợp đồ án cuối kỳ Smart Home 12 chương trên kit F4VE, bắt buộc dùng cụm **`SPI2` (`PB12`–`PB15`)** để bảo toàn tuyệt đối các linh kiện hàn sẵn trên bo.

### 6.5.4. Hiện thực hóa Driver OLED SSD1306 & Biểu đồ nhiệt độ DS18B20 thời gian thực (Examples 6.4 & 6.5)

**Cơ sở lý thuyết & ý tưởng thuật toán:** Mã nguồn gồm ba lớp hàm rõ ràng: (1) lớp truyền SPI cấp thấp tách biệt lệnh (`DC = 0`) và khung ảnh (`DC = 1`), kèm chuỗi khởi tạo kích hoạt bộ bơm điện áp nội *Charge Pump* (`0x8D`, `0x14`) và chế độ địa chỉ ngang *Horizontal Addressing Mode* (`0x20`, `0x00`) để đẩy trọn 1024 byte không cần đổi trang thủ công; (2) lớp đồ họa nguyên thuần số nguyên gồm `SSD1306_DrawPixel()` và thuật toán **Bresenham** `SSD1306_DrawLine()` tránh hoàn toàn phép chia dấu chấm động; (3) lớp ứng dụng duy trì mảng trượt 128 mẫu nhiệt độ đọc từ `DS18B20_ReadTemperature()`, ánh xạ tuyến tính dải `20 °C – 50 °C` sang trục tung `y ∈ [60, 12]` để hiển thị biểu đồ thời gian thực cuộn ngang trên OLED.

```c
#include "main.h"
#include <string.h>
#include <stdlib.h>

extern SPI_HandleTypeDef hspi1;   /* Đổi thành hspi2 khi tích hợp trên kit F4VE */

#define OLED_CS_PORT    GPIOB
#define OLED_CS_PIN     GPIO_PIN_0
#define OLED_DC_PORT    GPIOB
#define OLED_DC_PIN     GPIO_PIN_1

#define OLED_WIDTH      128
#define OLED_HEIGHT     64
#define OLED_BUF_SIZE   (OLED_WIDTH * OLED_HEIGHT / 8)

static uint8_t frameBuffer[OLED_BUF_SIZE];
static uint8_t tempHistory[OLED_WIDTH];   /* Lưu 128 điểm nhiệt độ đã quy đổi tọa độ Y */

/* 1. Lớp giao tiếp SPI cấp thấp: Gửi 1 byte lệnh (DC = 0) */
static void SSD1306_WriteCmd(uint8_t cmd)
{
    HAL_GPIO_WritePin(OLED_DC_PORT, OLED_DC_PIN, GPIO_PIN_RESET);
    HAL_GPIO_WritePin(OLED_CS_PORT, OLED_CS_PIN, GPIO_PIN_RESET);
    HAL_SPI_Transmit(&hspi1, &cmd, 1, 10);
    HAL_GPIO_WritePin(OLED_CS_PORT, OLED_CS_PIN, GPIO_PIN_SET);
}

/* 2. Khởi tạo bộ điều khiển SSD1306 ở chế độ Horizontal Addressing + Charge Pump */
void SSD1306_Init(void)
{
    static const uint8_t initSeq[] = {
        0xAE,       /* Display OFF */
        0x20, 0x00, /* Memory Addressing Mode: Horizontal (0x00) */
        0xA8, 0x3F, /* Multiplex Ratio: 64 dòng (0..63) */
        0xD3, 0x00, /* Display Offset: 0 */
        0x40,       /* Start Line: 0 */
        0xA1,       /* Segment Re-map: cột 127 ánh xạ SEG0 */
        0xC8,       /* COM Output Scan Direction: từ trên xuống dưới */
        0xDA, 0x12, /* COM Pins hardware config cho màn 128x64 */
        0x81, 0xCF, /* Độ tương phản (Contrast) */
        0x8D, 0x14, /* Bật Charge Pump nội (bắt buộc để OLED phát sáng) */
        0xA4,       /* Hiển thị theo nội dung GDDRAM */
        0xA6,       /* Chế độ bình thường (1 = Sáng, 0 = Tắt) */
        0xAF        /* Display ON */
    };

    HAL_Delay(50);
    for (uint8_t i = 0; i < sizeof(initSeq); i++)
    {
        SSD1306_WriteCmd(initSeq[i]);
    }
    memset(frameBuffer, 0x00, OLED_BUF_SIZE);
    memset(tempHistory, 56, sizeof(tempHistory));
}

/* 3. Đẩy toàn bộ 1024 byte Frame Buffer ra GDDRAM qua SPI (DC = 1) */
void SSD1306_UpdateScreen(void)
{
    SSD1306_WriteCmd(0x21); SSD1306_WriteCmd(0); SSD1306_WriteCmd(127); /* Cột 0..127 */
    SSD1306_WriteCmd(0x22); SSD1306_WriteCmd(0); SSD1306_WriteCmd(7);   /* Trang 0..7 */

    HAL_GPIO_WritePin(OLED_DC_PORT, OLED_DC_PIN, GPIO_PIN_SET);
    HAL_GPIO_WritePin(OLED_CS_PORT, OLED_CS_PIN, GPIO_PIN_RESET);
    HAL_SPI_Transmit(&hspi1, frameBuffer, OLED_BUF_SIZE, 50);
    HAL_GPIO_WritePin(OLED_CS_PORT, OLED_CS_PIN, GPIO_PIN_SET);
}

/* 4. Lớp đồ họa nền tảng: Vẽ điểm và vẽ đoạn thẳng Bresenham (Example 6.4) */
void SSD1306_Clear(void)
{
    memset(frameBuffer, 0x00, OLED_BUF_SIZE);
}

void SSD1306_DrawPixel(uint8_t x, uint8_t y, uint8_t color)
{
    if (x >= OLED_WIDTH || y >= OLED_HEIGHT) return;
    uint16_t idx = x + (uint16_t)(y / 8) * OLED_WIDTH;
    if (color) frameBuffer[idx] |=  (1U << (y % 8));
    else       frameBuffer[idx] &= ~(1U << (y % 8));
}

void SSD1306_DrawLine(int16_t x0, int16_t y0, int16_t x1, int16_t y1)
{
    int16_t dx = abs(x1 - x0), sx = (x0 < x1) ? 1 : -1;
    int16_t dy = -abs(y1 - y0), sy = (y0 < y1) ? 1 : -1;
    int16_t err = dx + dy;

    while (1)
    {
        SSD1306_DrawPixel((uint8_t)x0, (uint8_t)y0, 1);
        if (x0 == x1 && y0 == y1) break;
        int16_t e2 = 2 * err;
        if (e2 >= dy) { err += dy; x0 += sx; }
        if (e2 <= dx) { err += dx; y0 += sy; }
    }
}

/* 5. Vẽ biểu đồ nhiệt độ DS18B20 cuộn ngang thời gian thực (Example 6.5) */
void OLED_PlotTemperature(float tempC)
{
    /* Kẹp giá trị trong dải hiển thị 20.0°C .. 50.0°C */
    if (tempC < 20.0f) tempC = 20.0f;
    if (tempC > 50.0f) tempC = 50.0f;

    /* Quy đổi tuyến tính: 20°C -> y = 60 (đáy), 50°C -> y = 12 (đỉnh) */
    uint8_t yNew = (uint8_t)(60.0f - ((tempC - 20.0f) / 30.0f) * 48.0f);

    /* Dịch trái mảng lịch sử 1 cột và nạp điểm mới vào cột cuối (x = 127) */
    memmove(&tempHistory[0], &tempHistory[1], OLED_WIDTH - 1);
    tempHistory[OLED_WIDTH - 1] = yNew;

    SSD1306_Clear();

    /* Vẽ khung trục tọa độ chuẩn (trục hoành y=61, trục tung x=0) */
    SSD1306_DrawLine(0, 10, 0, 61);
    SSD1306_DrawLine(0, 61, 127, 61);

    /* Nối đường đồ thị mượt giữa các mẫu nhiệt độ liên tiếp */
    for (uint8_t x = 1; x < OLED_WIDTH - 1; x++)
    {
        SSD1306_DrawLine(x, tempHistory[x], x + 1, tempHistory[x + 1]);
    }

    SSD1306_UpdateScreen();
}
```

---

#### Tổng hợp liên kết đa bus trong vòng lặp chính Smart Home (1-Wire + I<sup>2</sup>C + SPI)

- **Công năng tổng hợp:** Sau khi xây dựng rời từng trình điều khiển cho 3 chuẩn bus khác nhau (`DS18B20_ReadTemperature()` qua **1-Wire**, `LCD_Print_Status()` qua **I<sup>2</sup>C**, và `OLED_PlotTemperature()` qua **SPI**), vòng lặp chính chỉ cần điều phối chúng theo nhịp `1000 ms` không chặn:

```c
void Display_Subsystems_Update(uint8_t gasAlert)
{
    static uint32_t lastUpdate = 0;
    if ((uint32_t)(HAL_GetTick() - lastUpdate) >= 1000U)
    {
        lastUpdate = HAL_GetTick();
        float tempC = DS18B20_ReadTemperature();  /* 1. Thu thập nhiệt độ qua 1-Wire */
        LCD_Print_Status(tempC, gasAlert);        /* 2. Hiển thị số liệu qua bus I2C1 */
        OLED_PlotTemperature(tempC);              /* 3. Vẽ đồ thị xu hướng qua bus SPI */
    }
}
```

### 6.5.5. Bản Đồ Thanh Ghi Cốt Lõi Khối I<sup>2</sup>C và SPI Trên STM32F407 (RM0090)

Để làm chủ giao tiếp vi mạch và chẩn đoán nhanh lỗi kẹt bus (treo đường `SDA`) hay lệch pha xung nhịp SPI, kỹ sư cần nắm vững các thanh ghi phần cứng trọng tâm của hai khối ngoại vi này:

| Khối / Thanh ghi | Trường bit trọng tâm | Quyền | Chức năng điều khiển & Chẩn đoán |
| :--- | :--- | :---: | :--- |
| `I2C_CR1` | `SWRST` (15), `ACK` (10), `STOP` (9), `START` (8), `PE` (0) | R/W | Bật khối I<sup>2</sup>C (`PE`), phát xung `START`/`STOP`, bật gửi `ACK`, reset mềm khi kẹt bus (`SWRST`). |
| `I2C_CR2` | `FREQ[5:0]` | R/W | Khai báo tần số xung nhịp bus `APB1` tính theo MHz (giá trị `42` cho `PCLK1 = 42 MHz`). |
| `I2C_CCR` | `F/S` (15), `DUTY` (14), `CCR[11:0]` | R/W | Chọn Standard Mode (100 kHz) / Fast Mode (400 kHz) và hệ số chia tạo tần số `SCL`. |
| `I2C_TRISE` | `TRISE[5:0]` | R/W | Giới hạn thời gian tăng sườn lên tối đa của `SCL` theo chuẩn I<sup>2</sup>C (`t_r,max / T_PCLK1 + 1`). |
| `I2C_SR1` / `SR2` | `SB` (0), `ADDR` (1), `TXE` (7), `AF` (10), `BUSY` (SR2.1) | R/W0 | Cờ báo đã phát START (`SB`), khớp địa chỉ (`ADDR`), lỗi không có phản hồi `NACK` (`AF` — *Acknowledge Failure*), bus đang bận (`BUSY`). |
| `SPI_CR1` | `DFF` (11), `SSM/SSI` (9..8), `SPE` (6), `BR[5:3]`, `MSTR` (2), `CPOL` (1), `CPHA` (0) | R/W | Chọn Master (`MSTR`), bật SPI (`SPE`), chia tốc độ `/2.. /256` (`BR`), chế độ Mode 0–3 (`CPOL/CPHA`), quản lý chân NSS phần mềm (`SSM/SSI`). |
| `SPI_SR` | `BSY` (7), `OVR` (6), `TXE` (1), `RXNE` (0) | R | Kiểm tra đệm phát trống (`TXE`), có byte nhận (`RXNE`) và cờ đang bận truyền (`BSY` — **bắt buộc chờ `BSY == 0` trước khi kéo `/CS` lên mức 1**!). |

> [!TIP]
> **Quy trình gỡ kẹt bus I<sup>2</sup>C (Bus Clear Sequence):** Nếu vi điều khiển bị Reset giữa chừng khi Slave đang kéo `SDA = 0`, cờ `I2C_SR2.BUSY` sẽ bị kẹt vĩnh viễn ở mức `1`. Cách khắc phục chuẩn kỹ thuật là tạm chuyển chân `SCL` về `GPIO_Output Open-Drain`, phát liên tiếp **9 xung vuông `SCL`** để Slave nhả `SDA`, tạo một xung `STOP` giả lập rồi mới khởi tạo lại ngoại vi `I2C1`.

### 6.5.6. Ví Dụ Tính Toán Thiết Kế Tham Khảo

**Ví dụ tính toán 6.1 (Thiết kế bus I<sup>2</sup>C Standard Mode 100 kHz trên STM32F407):** *Cho `I2C1` nối bus `APB1` (f<sub>PCLK1</sub> = 42 MHz, chu kỳ T<sub>PCLK1</sub> ≈ 23.81 ns), điện dung ký sinh bus C<sub>b</sub> = 150 pF, V<sub>DD</sub> = 3.3 V, V<sub>OL,max</sub> = 0.4 V, dòng chìm tối đa I<sub>OL</sub> = 3 mA. Hãy tính dải điện trở kéo lên R<sub>p</sub> hợp lệ và giá trị nạp vào các thanh ghi `I2C_CR2`, `I2C_CCR`, `I2C_TRISE`.*

**Lời giải:**
- Giới hạn dưới điện trở kéo lên (đảm bảo không quá dòng chìm 3 mA):

$$
R_{p,\min} = \frac{3.3\text{ V} - 0.4\text{ V}}{0.003\text{ A}} = 966.7\text{ }\Omega
$$

- Giới hạn trên điện trở kéo lên (đảm bảo thời gian tăng cạnh t<sub>r</sub> ≤ 1000 ns ở Standard Mode):

$$
R_{p,\max} = \frac{t_{r,\max}}{0.8473 \cdot C_b} = \frac{1000 \times 10^{-9}}{0.8473 \times 150 \times 10^{-12}} \approx 7.87\text{ k}\Omega
$$

→ Chọn điện trở chuẩn **`R_p = 4.7 kΩ`** (nằm an toàn trong dải `0.97 kΩ – 7.87 kΩ`).
- Thông số thanh ghi `I2C1` tại f<sub>PCLK1</sub> = 42 MHz, f<sub>SCL</sub> = 100 kHz (T<sub>high</sub> = T<sub>low</sub> = 5 µs):
  - `I2C_CR2.FREQ` = **`42`**.
  - `I2C_CCR` = `5000 ns / 23.81 ns` = **`210`** (`0x00D2`).
  - `I2C_TRISE` = `1000 ns / 23.81 ns + 1` = **`43`** (`0x2B`).

**Ví dụ tính toán 6.2 (Giải mã dữ liệu nhiệt độ âm DS18B20 và so sánh băng thông OLED):**
1. *Giả sử cảm biến DS18B20 đọc được 2 byte Scratchpad là `Temp_MSB = 0xFF` và `Temp_LSB = 0x5E`. Tính nhiệt độ thực tế (°C).*
   - Ghép 16-bit có dấu (mã bù hai): `raw = 0xFF5E`.
   - Đổi từ mã bù hai sang giá trị thập phân âm: `−((0xFFFF − 0xFF5E) + 1) = −(0x00A1 + 1) = −0x00A2 = −162`.
   - Nhiệt độ thực: `T = −162 × 0.0625 = −10.125 °C`.
2. *So sánh thời gian truyền 1 khung hình OLED 1024 byte qua I<sup>2</sup>C Fast Mode (400 kHz, 9 xung/byte gồm ACK) với SPI1 (10.5 MHz, 8 xung/byte):*
   - Qua I<sup>2</sup>C 400 kHz: t<sub>I2C</sub> = (1024 × 9) / 400,000 = **23.04 ms** (tối đa ~43 FPS, chiếm đáng kể thời gian bus).
   - Qua SPI1 10.5 MHz: t<sub>SPI</sub> = (1024 × 8) / 10,500,000 = **0.78 ms** — nhanh gấp **~29.5 lần**, phù hợp vẽ biểu đồ thời gian thực không giật hình.

---

## 6.6. BẢNG SO SÁNH TOÀN DIỆN: SONG SONG vs 1-WIRE vs I<sup>2</sup>C vs SPI
*(Tổng hợp kiến trúc Under the Hood)*

| Tiêu chuẩn kỹ thuật | Song song (GPIO 4-bit) | 1-Wire (Dallas/Maxim) | I<sup>2</sup>C (Philips/NXP) | SPI (Motorola) |
| :--- | :---: | :---: | :---: | :---: |
| **Số dây tín hiệu** | **6 dây** (RS, EN, D<sub>4</sub>..D<sub>7</sub>) | **DUY NHẤT 1 DÂY (DQ)** | 2 dây (SCL, SDA) | 4 dây (SCK, MOSI, MISO, CS) |
| **Cấu trúc tầng ra** | Push-Pull | **Open-Drain + Trở 4.7 kΩ** | **Open-Drain + Trở 2.2 – 4.7 kΩ** | Push-Pull |
| **Đồng bộ xung Clock**| Đồng bộ qua chân EN | Dị bộ theo khe thời gian µs | Đồng bộ qua chân SCL | Đồng bộ qua chân SCK |
| **Tốc độ truyền** | Trung bình (≈ 500 kbps) | Chậm (16.3 kbps) | Trung bình (100 – 400 kbps) | **Cực nhanh (Lên tới 42 Mbps)** |
| **Khoảng cách truyền**| Cực ngắn (< 15 cm) | **Khá xa (> 50 mét)** | Ngắn (< 30 cm) | Ngắn (< 20 cm) |
| **Khả năng ghép nối** | 1 màn hình duy nhất | **Hàng chục cảm biến (ROM 64-bit)** | **Tới 127 vi mạch (Địa chỉ 7-bit)** | Nhiều Slave (Tốn chân CS riêng) |
| **Ứng dụng tiêu biểu**| Màn hình LCD cổ điển | **Cảm biến nhiệt độ công nghiệp DS18B20, iButton** | **RTC DS3231, LCD I2C, Cảm biến IMU** | **Màn hình OLED, Thẻ nhớ SD, Flash W25Q** |

---

## 6.7. CÂU HỎI ÔN TẬP VÀ BÀI TẬP THIẾT KẾ CHƯƠNG 6

1. **Câu hỏi 1 (So sánh tầng vật lý):** *Tại sao cả hai bus I<sup>2</sup>C và 1-Wire đều bắt buộc cấu hình chân GPIO ở chế độ cực máng hở (`Open-Drain`) kết hợp điện trở kéo lên ngoài, trong khi bus SPI lại sử dụng chế độ đẩy–kéo (`Push-Pull`)?*
2. **Câu hỏi 2 (Định thời 1-Wire & DWT):** *Giải thích tại sao không thể dùng hàm `HAL_Delay()` để lập trình giao tiếp với cảm biến DS18B20, và chứng minh độ phân giải thời gian của bộ đếm `DWT->CYCCNT` khi STM32F407 chạy tại 168 MHz.*
3. **Câu hỏi 3 (Băng thông & Bộ đệm OLED):** *Tính thời gian truyền 1 khung hình màn hình OLED 128×64 (1024 byte) khi truyền qua bus I<sup>2</sup>C Standard Mode (100 kHz, mỗi byte tốn 9 xung clock gồm bit ACK) so với bus SPI1 (10.5 MHz). Từ đó giải thích vì sao đồ thị thời gian thực nên ưu tiên dùng SPI.*
4. **Bài tập thiết kế:** *Mở rộng hàm `OLED_PlotTemperature()` trong Mục 6.5.4 để vẽ thêm đường nét đứt ngang tại ngưỡng cảnh báo quá nhiệt 38 °C trên đồ thị, đồng thời tự động chuyển màn hình OLED sang chế độ đảo màu (`SSD1306_WriteCmd(0xA7)`) khi nhiệt độ DS18B20 vượt ngưỡng.*
