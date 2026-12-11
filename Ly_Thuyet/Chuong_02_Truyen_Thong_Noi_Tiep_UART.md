# CHƯƠNG 2: CƠ SỞ TRUYỀN THÔNG NỐI TIẾP VÀ GIAO TIẾP MÁY TÍNH (UART) TRÊN STM32F407
*(Biên soạn dựa trên Chapter 2: Fundamentals of Serial Communication - Arm Education Textbook, hiệu chỉnh chuyên sâu cho STM32F407)*

---

## 2.1. MỤC TIÊU CỦA CHƯƠNG
- **Bối cảnh kiến thức:** Sinh viên đã hiểu nguyên lý truyền dữ liệu nối tiếp cơ bản từ học phần trước; chương này tập trung vào làm chủ giao thức phần cứng trên STM32F407, kỹ thuật phân tách hàm chức năng (Modularization into functions), quản lý bộ nhớ mảng và giao tiếp máy tính thời gian thực.
- **Mục tiêu chi tiết:**
  1. **Lý thuyết Truyền thông Nối tiếp Bất đồng bộ (UART/USART):** Nắm vững nguyên lý đồng bộ hóa bằng Start bit, cấu trúc khung truyền NRZ chuẩn 8N1, cơ chế lấy mẫu 16 lần (Oversampling by 16) khử nhiễu đa điểm, và phân tích chi tiết 4 cờ lỗi phần cứng (`PE`, `FE`, `NE`, `ORE`) trong thanh ghi trạng thái `USART_SR`.
  2. **So Sánh Các Chuẩn Vật Lý Nối Tiếp:** Phân tích sự khác biệt về điện áp, cự ly và khả năng chống nhiễu giữa TTL 3.3V, RS-232 (chuẩn lưỡng cực ± 12V) và RS-485 (chuẩn truyền vi sai cân bằng A-B cự ly 1200m).
  3. **Tính Toán & Phân Bổ Phần Cứng:**
     - Thiết lập công thức và tự tay tính toán giá trị nạp vào thanh ghi tốc độ Baud `USART_BRR` trên các bus APB1 (42 MHz) và APB2 (84 MHz) ở các tốc độ công nghiệp (9600, 57600, 115200 bps).
     - Ghép nối cổng `USART2` (`PA2` TX, `PA3` RX) với máy tính PC qua mạch chuyển đổi USB-to-UART.
  4. **Lập Trình Điều Khiển Hệ Thống (Examples 2.1 – 2.5):**
     - Xây dựng hàm `uartTask()` kiểm tra không chặn (Non-blocking polling).
     - Tái định tuyến hàm `printf()` chuẩn C sang cổng UART để in báo cáo có định dạng.
     - Lập trình bộ giải mã lệnh (Command Parser) nhận lệnh từ xa: Giám sát trạng thái còi báo, kiểm tra nguồn gây báo động bằng `switch-case`, tắt báo động từ xa và đổi mật mã hệ thống bằng mảng ký tự.

---

## 2.2. CƠ SỞ LÝ THUYẾT CHUYÊN SÂU

### 2.2.1. Bản Chất Của Truyền Thông Bất Đồng Bộ UART (Universal Asynchronous Receiver/Transmitter)
Trong truyền thông bất đồng bộ (Asynchronous), giữa bên phát (Transmitter) và bên thu (Receiver) **không có đường dây truyền xung nhịp đồng bộ (Clock line) dùng chung**. Thay vào đó, hai bên phải thỏa thuận trước:
1. **Tốc độ truyền (Baud rate):** Số lượng bit truyền đi trong 1 giây (bps). Thời gian của 1 bit là $T_{bit} = \frac{1}{\text{BaudRate}}$.
2. **Khung truyền (Frame format):** Chuẩn phổ biến nhất là **8N1** (1 Start bit, 8 Data bits, No Parity, 1 Stop bit).

#### Trình tự truyền nhận một byte dữ liệu:
- **Trạng thái nghỉ (Idle State):** Đường truyền luôn duy trì ở mức điện áp cao $V_{DD} = 3.3\text{V}$ (Logic 1).
- **Start Bit (Mức 0):** Bên phát kéo đường truyền từ mức cao xuống thấp trong đúng 1 × T<sub>bit</sub>. Sườn xuống này báo hiệu cho máy thu biết bắt đầu có một ký tự mới truyền tới.
- **Data Bits (8 bits):** Truyền nối tiếp từng bit một, theo quy chuẩn **bit có trọng số nhỏ nhất (LSB - Least Significant Bit) truyền trước**, bit trọng số lớn nhất (MSB) truyền sau cùng.
- **Stop Bit (Mức 1):** Bên phát kéo đường truyền lên mức cao tối thiểu 1 × T<sub>bit</sub> (hoặc 1.5, 2 bits) để máy thu có thời gian nghỉ nạp dữ liệu vào thanh ghi đệm và sẵn sàng chờ sườn xuống của byte tiếp theo.

---

### 2.2.2. Cơ Chế Lấy Mẫu 16 Lần (Oversampling by 16) & Khử Nhiễu Đa Điểm

<p align="center"><img src="assets/ch02/fig02_01_khung_uart_va_oversampling_16x.png" alt="Khung truyền UART 8N1, cơ chế lấy mẫu 16x và bốn cờ lỗi phần cứng USART_SR" width="780"/></p>
<p align="center"><em>Hình 2.1: Khung truyền UART chuẩn 8N1 cho ký tự 'A' (0x41), cơ chế lấy mẫu 16x (S8/S9/S10) và bốn cờ lỗi phần cứng trong thanh ghi USART_SR.</em></p>

Để chống nhiễu trên đường truyền UART, khối phần cứng của STM32F407 không đọc tín hiệu 1 lần đơn lẻ mà chia mỗi khoảng thời gian bit T<sub>bit</sub> thành **16 khoảng thời gian con (Samples 0 – 15)**:

- Khi phát hiện sườn xuống của Start bit: Bộ đếm xung mẫu bắt đầu đếm. Máy thu bỏ qua các mẫu đầu (0 – 6) do sườn tín hiệu có thể bị dốc hoặc rung nhiễu.
- Tại điểm giữa của bit (Mẫu thứ 8, 9, 10): Phần cứng lấy mẫu điện áp 3 lần liên tiếp:
  - Nếu cả 3 mẫu (hoặc ít nhất 2 trong 3 mẫu) bằng 1 → Giá trị bit được chốt là **1**.
  - Nếu cả 3 mẫu (hoặc ít nhất 2 trong 3 mẫu) bằng 0 → Giá trị bit được chốt là **0**.
  - Nếu 3 mẫu có giá trị không đồng nhất (1-0-1 hoặc 0-1-0): Cờ báo nhiễu **Noise Error (`NE`)** trong thanh ghi `USART_SR` sẽ được bật lên để cảnh báo phần mềm.

---

### 2.2.3. Bốn Cờ Báo Lỗi Phần Cứng Trong Thanh Ghi `USART_SR`
Trong các ứng dụng công nghiệp, kỹ sư nhúng phải đọc thanh ghi trạng thái `USARTx->SR` để chẩn đoán sự cố:
1. **Lỗi Quá Tải Bộ Đệm (Overrun Error - `ORE`, bit 3):** Xảy ra khi một byte mới đã nhận xong trên thanh ghi dịch nhưng CPU chưa kịp đọc byte trước đó ra khỏi thanh ghi dữ liệu `USART_DR`. Byte mới sẽ bị ghi đè làm mất mát dữ liệu.
2. **Lỗi Nhiễu Đường Truyền (Noise Error - `NE`, bit 2):** Phát hiện có xung gai nhiễu điện từ xuất hiện ở điểm lấy mẫu giữa bit.
3. **Lỗi Khung Truyền (Framing Error - `FE`, bit 1):** Xảy ra khi tại thời điểm lấy mẫu Stop bit, tín hiệu đo được lại là mức thấp 0V thay vì mức cao 3.3V. Nguyên nhân phổ biến nhất là do **lệch tốc độ Baudrate** giữa bên phát và bên thu.
4. **Lỗi Chẵn Lẻ (Parity Error - `PE`, bit 0):** Xảy ra khi bit kiểm tra Parity thu được không khớp với tổng số bit 1 trong dữ liệu đã thỏa thuận.

---

### 2.2.4. So Sánh Chi Tiết 3 Chuẩn Vật Lý: TTL 3.3V vs RS-232 vs RS-485

<p align="center"><img src="assets/ch02/fig02_02_so_sanh_ttl_rs232_rs485_va_dau_noi.png" alt="So sánh chuẩn vật lý UART TTL 3.3V, RS-232, RS-485 và sơ đồ đấu nối chéo TX-RX" width="780"/></p>
<p align="center"><em>Hình 2.2: Đối chiếu ba chuẩn vật lý TTL 3.3V / RS-232 / RS-485 và sơ đồ đấu nối chéo TX–RX trên STM32F407VET6 với máy tính PC.</em></p>

| Tiêu chí kỹ thuật | Chuẩn UART TTL (STM32) | Chuẩn RS-232 (PC Cũ) | Chuẩn RS-485 (Công Nghiệp) |
| :--- | :---: | :---: | :---: |
| **Kiểu đường truyền** | Đơn cực (Single-ended) | Đơn cực (Single-ended) | **Vi sai cân bằng (Differential A - B)** |
| **Mức điện áp Logic 1** | V<sub>OH</sub> = 3.3V | -3V – -15V (Mark) | V<sub>A</sub> - V<sub>B</sub> < -200mV |
| **Mức điện áp Logic 0** | V<sub>OL</sub> = 0V | +3V – +15V (Space) | V<sub>A</sub> - V<sub>B</sub> > +200mV |
| **Khoảng cách truyền tối đa**| < 1 – 2 mét | ≈ 15 mét | **Lên tới 1200 mét** |
| **Tốc độ truyền tối đa** | Lên tới 10.5 Mbps | 20 kbps – 115.2 kbps | Lên tới 10 Mbps (ở cự ly ngắn) |
| **Khả năng chống nhiễu** | Kém (dễ bắt nhiễu môi trường) | Trung bình | **Cực cao** (Nhiễu đồng pha bị triệt tiêu) |
| **Cấu hình mạng** | Điểm - Điểm (Point-to-Point) | Điểm - Điểm (Point-to-Point) | **Đa điểm (Multi-drop, tới 32 thiết bị)** |
| **IC Chuyển đổi thông dụng**| Không cần (kết nối trực tiếp) | MAX3232 / MAX232 | SP3485 (3.3V) / MAX485 (5V) |

---

### 2.2.5. Công Thức Tính Toán Thanh Ghi `USART_BRR` (Baud Rate Register)
Thanh ghi `USART_BRR` là một thanh ghi 16-bit:
- 12 bit cao (`DIV_Mantissa` $[15:4]$): Chứa phần nguyên của hệ số chia `USARTDIV`.
- 4 bit thấp (`DIV_Fraction` $[3:0]$): Chứa phần thập phân đã quy đổi sang cơ số 16.

$$
\text{USARTDIV} = \frac{f_{PCLK}}{8 \times (2 - \text{OVER8}) \times \text{BaudRate}}
$$

Với chế độ mặc định lấy mẫu 16 lần (`OVER8 = 0`):

$$
\text{USARTDIV} = \frac{f_{PCLK}}{16 \times \text{BaudRate}}
$$

#### Bảng tra cứu giá trị nạp vào `USART_BRR` trên STM32F407:

| Tốc độ Baud | Bus APB1 (f<sub>PCLK1</sub> = 42 MHz) - `USART2` | Bus APB2 (f<sub>PCLK2</sub> = 84 MHz) - `USART1, USART6` |
| :---: | :---: | :---: |
| **9600 bps** | $\text{USARTDIV} = \frac{42\times 10^6}{16 \times 9600} \approx 273.4375 \implies \text{BRR} = 273 \times 16 + 7 = \mathbf{0x1117}$ | $\text{USARTDIV} = \frac{84\times 10^6}{16 \times 9600} \approx 546.875 \implies \text{BRR} = 546 \times 16 + 14 = \mathbf{0x222E}$ |
| **57600 bps** | $\text{USARTDIV} = \frac{42\times 10^6}{16 \times 57600} \approx 45.5729 \implies \text{BRR} = 45 \times 16 + 9 = \mathbf{0x02D9}$ | $\text{USARTDIV} = \frac{84\times 10^6}{16 \times 57600} \approx 91.1458 \implies \text{BRR} = 91 \times 16 + 2 = \mathbf{0x05B2}$ |
| **115200 bps**| $\text{USARTDIV} = \frac{42\times 10^6}{16 \times 115200} \approx 22.7865 \implies \text{BRR} = 22 \times 16 + 13 = \mathbf{0x016D}$ | $\text{USARTDIV} = \frac{84\times 10^6}{16 \times 115200} \approx 45.5729 \implies \text{BRR} = 45 \times 16 + 9 = \mathbf{0x02D9}$ |

---

### 2.2.6. Bản Đồ Thanh Ghi Cốt Lõi Khối USART Trên STM32F407 (RM0090)

Để chẩn đoán lỗi truyền thông và tối ưu hiệu năng khi cần thao tác cấp thấp, kỹ sư cần nắm vững 7 thanh ghi phần cứng cốt lõi của mỗi bộ `USART` (theo tài liệu tham chiếu *ST RM0090*):

| Thanh ghi | Trường bit trọng tâm | Quyền | Chức năng điều khiển & Cơ chế phần cứng |
| :--- | :--- | :---: | :--- |
| `USART_SR` | `TXE` (bit 7), `TC` (bit 6), `RXNE` (bit 5), `IDLE` (bit 4), `ORE/NF/FE/PE` (bit 3..0) | R/W0 | Thanh ghi trạng thái: báo đệm phát trống (`TXE`), truyền xong hoàn toàn kể cả bit Stop (`TC`), có byte mới (`RXNE`), đường truyền rảnh (`IDLE`) và 4 cờ lỗi vật lý. |
| `USART_DR` | `DR[8:0]` | R/W | Thanh ghi dữ liệu kép: ghi vào đẩy dữ liệu sang *Transmit Data Register (TDR)*; đọc ra lấy byte từ *Receive Data Register (RDR)*. |
| `USART_BRR` | `DIV_Mantissa[15:4]`, `DIV_Fraction[3:0]` | R/W | Thanh ghi chia tần số sinh tốc độ Baud (số dấu chấm tĩnh 12.4 khi `OVER8 = 0`). |
| `USART_CR1` | `OVER8` (15), `UE` (13), `M` (12), `PCE` (10), `RXNEIE` (5), `TE` (3), `RE` (2) | R/W | Thanh ghi điều khiển 1: bật khối USART (`UE`), chọn khung 8/9 bit (`M`), bật phát/thu (`TE`/`RE`), kích hoạt ngắt nhận (`RXNEIE`) và ngắt rảnh (`IDLEIE`). |
| `USART_CR2` | `STOP[13:12]` | R/W | Thanh ghi điều khiển 2: chọn số bit Stop (`00`: 1 bit, `10`: 2 bit, `01`: 0.5 bit, `11`: 1.5 bit). |
| `USART_CR3` | `DMAT` (7), `DMAR` (6), `CTSE/RTSE` (9..8), `EIE` (0) | R/W | Thanh ghi điều khiển 3: kích hoạt truyền/nhận tự động qua DMA, bắt tay phần cứng RTS/CTS và ngắt lỗi khung. |
| `USART_GTPR` | `PSC[7:0]`, `GT[15:8]` | R/W | Bộ chia tần số và khoảng bảo vệ dành cho chế độ IrDA và SmartCard. |

> [!IMPORTANT]
> **Quy trình xóa cờ lỗi tràn dữ liệu `ORE` theo RM0090:** Khi cờ `ORE = 1`, khối nhận của STM32F407 sẽ ngừng sinh ngắt bình thường hoặc làm kẹt luồng `HAL_UART_Receive_IT()`. Để xóa cờ `ORE`, phần mềm bắt buộc thực hiện đúng trình tự 2 bước liên tiếp: **đọc thanh ghi `USART_SR` trước, sau đó đọc thanh ghi `USART_DR`** (thư viện HAL cung cấp sẵn macro `__HAL_UART_CLEAR_OREFLAG(&huartx)`).

### 2.2.7. So Sánh Ba Phương Thức Phục Vụ UART và Kiến Trúc Bộ Đệm Vòng (Ring Buffer)

Tại tốc độ `115200 bps` (khung 8N1 = 10 bit/byte), tốc độ dòng byte liên tục đạt **11,520 byte/giây**, tức cứ mỗi **86.8 µs** lại xuất hiện một byte mới. Nếu vòng lặp chính mất quá 86.8 µs để xử lý cảm biến hoặc cập nhật LCD mà dùng kỹ thuật thăm dò (*Polling*), byte kế tiếp sẽ ghi đè gây lỗi `ORE`. **Bảng 2.1** đối chiếu ba phương thức phục vụ UART phổ biến trong thực tế công nghiệp:

| Phương thức | Cơ chế hoạt động | Tải CPU | Nguy cơ mất dữ liệu (`ORE`) | Phạm vi ứng dụng điển hình |
| :--- | :--- | :---: | :---: | :--- |
| **Polling** (`HAL_UART_Receive`) | CPU đứng chờ cờ `RXNE` trong vòng lặp | Rất cao | Cao nếu có tác vụ khác kéo dài > 1 chu kỳ byte | Gỡ lỗi đơn giản, nhận lệnh rời rạc tốc độ thấp |
| **Interrupt** (`HAL_UART_Receive_IT`) | Mỗi byte đến sinh 1 ngắt NVIC, cất vào **Ring Buffer** | Trung bình | Thấp ở ≤ 115200 bps nếu ISR ngắn gọn | Giao tiếp PC Console, module BLE, tập lệnh AT |
| **DMA + Ngắt `IDLE`** (`HAL_UARTEx_ReceiveToIdle_DMA`) | Bộ DMA tự chép trực tiếp chuỗi byte từ `USART_DR` vào SRAM; chỉ báo ngắt CPU khi hết gói tin | Cực thấp (< 1%) | Gần như bằng 0 ngay cả ở 921600 bps – 4.5 Mbps | Truyền khung dữ liệu lớn, Wi-Fi ESP8266, GPS, Modbus RTU |

Trong mô hình **Interrupt + Ring Buffer**, ta duy trì mảng vòng kích thước luỹ thừa của 2 (ví dụ `BUF_SIZE = 256`) cùng hai chỉ số `volatile uint16_t head` (chỉ ISR ghi) và `volatile uint16_t tail` (chỉ `main()` đọc). Điều kiện bộ đệm rỗng là `head == tail`; điều kiện đầy là `((head + 1) & (BUF_SIZE - 1)) == tail`. Do mỗi con trỏ chỉ được ghi bởi duy nhất một phía (*Single-Producer Single-Consumer*), cơ chế này an toàn dữ liệu mà không cần khóa ngắt toàn cục.

### 2.2.8. Ví Dụ Tính Toán Thiết Kế Tham Khảo

**Ví dụ tính toán 2.1:** *Tính giá trị nạp vào thanh ghi `USART_BRR`, tốc độ Baud thực tế và sai số phần trăm cho cổng `USART1` (nối bus `APB2`, f<sub>PCLK2</sub> = 84 MHz, chế độ `OVER8 = 0`) khi cấu hình tốc độ cao `921600 bps`.*

**Lời giải:**
Áp dụng công thức tính `USARTDIV`:

```math
\text{USARTDIV} = \frac{84{,}000{,}000}{16 \times 921{,}600} = 5.696615
```

- Phần nguyên: `DIV_Mantissa = 5 = 0x05`.
- Phần lẻ 4-bit: `DIV_Fraction = round(0.696615 × 16) = round(11.1458) = 11 = 0x0B`.
- Giá trị nạp thanh ghi: `USART1->BRR = (0x05 << 4) | 0x0B = 0x005B`.
- Tốc độ Baud thực tế tạo ra bởi phần cứng:

```math
\text{Baud}_{\text{thực}} = \frac{84{,}000{,}000}{16 \times (5 + \frac{11}{16})} = \frac{84{,}000{,}000}{91} \approx 923{,}076.9\text{ bps}
```

- Sai số tương đối:

```math
\text{Error} = \frac{\lvert 923{,}076.9 - 921{,}600 \rvert}{921{,}600} \times 100\% \approx 0.16\% \ll 2.5\%
```

Sai số chỉ 0.16%, hoàn toàn nằm trong vùng an toàn truyền thông tin cậy ở tốc độ 921600 bps.

**Ví dụ tính toán 2.2:** *Một hệ thống Smart Home nhận bản tin liên tục từ máy tính qua `USART1` ở tốc độ `115200 bps` (khung 8N1). Biết vòng lặp chính `while (1)` có thời gian xử lý xấu nhất (khi cập nhật màn hình LCD/OLED) là `T_loop,max = 15 ms`. Hãy xác định kích thước tối thiểu của Ring Buffer nhận để đảm bảo không tràn bộ đệm.*

**Lời giải:**
- Tốc độ nhận tối đa ở 115200 bps (10 bit/byte): `R_byte = 115,200 / 10 = 11,520 byte/s`.
- Số byte tối đa dồn tới trong khoảng thời gian vòng lặp bận `15 ms`:

```math
N_{\min} = 11{,}520\text{ byte/s} \times 0.015\text{ s} = 172.8\text{ byte}
```

- Chọn kích thước chuẩn luỹ thừa của 2 lớn hơn với hệ số dự phòng an toàn: **`BUF_SIZE = 256 byte`** (cho phép dùng phép toán mặt nạ `& 0xFF` thay cho phép chia lấy dư `%`).

---

## 2.3. SƠ ĐỒ NGUYÊN LÝ & SƠ ĐỒ ĐẤU NỐI CHÂN CHI TIẾT

### 2.3.1. Sơ đồ mạch nguyên lý điện tử (Schematics)

<p align="center"><img src="assets/ch02/fig02_03_so_do_mach_uart_usb_va_rs485.png" alt="Sơ đồ mạch nguyên lý USB-to-UART CP2102 và RS-485 SP3485" width="780"/></p>
<p align="center"><em>Hình 2.3: Sơ đồ mạch nguyên lý ghép nối STM32F407 với máy tính qua USB-to-UART và mạch truyền thông vi sai RS-485 (IC SP3485, trở kết thúc 120 Ω).</em></p>

---

### 2.3.2. Bảng Phân Bổ Chân Toàn Diện Trên STM32F407 (Master Pinout Table)

| Tên Chân STM32 | Tên Tín Hiệu | Chức Năng Phần Cứng / Alternate Function | Cấu Hình Trên STM32CubeMX | Kết Nối Chân Module USB-UART | Mức Điện Áp & Lưu Ý An Toàn |
| :---: | :---: | :---: | :---: | :--- | :--- |
| `PA2` | `USART2_TX` | `USART2_TX` (AF7) | Alternate Function Push-Pull, High Speed | Nối vào chân `RXD` của module CP2102/CH340 | Mức logic 3.3V, đấu chéo TX → RX |
| `PA3` | `USART2_RX` | `USART2_RX` (AF7) | Alternate Function Push-Pull, High Speed | Nối vào chân `TXD` của module CP2102/CH340 | Mức logic 3.3V, đấu chéo RX ← TX |
| `GND` | `GND` | Mass hệ thống | Mass chung | Nối vào cọc `GND` của module USB-UART | **Bắt buộc nối chung mass để đồng mức 0V** |
| `PD12` | `ALARM_LED` | GPIO_Output | Output Push-Pull | Đèn LED xanh chỉ thị báo động bật/tắt | Mức logic 3.3V qua trở 330Ω |
| `PE2` | `GAS_SENS` | GPIO_Input | Input Mode, Pull-down | Tín hiệu cảm biến khí gas MQ-2 | Mức logic 3.3V |
| `PE3` | `TEMP_SENS`| GPIO_Input | Input Mode, Pull-down | Tín hiệu công tắc nhiệt độ bảo vệ | Mức logic 3.3V |

---

## 2.4. HIỆN THỰC HÓA CHI TIẾT CÁC VÍ DỤ TỪ EXAMPLE 2.1 ĐẾN 2.5 TRÊN STM32F407

### 2.4.1. Tái Định Tuyến Hàm `printf()` Chuẩn Thư Viện C Sang UART
Trong môi trường GCC (STM32CubeIDE), thêm đoạn mã sau vào `Core/Src/main.c`:

```c
#include <stdio.h>
#include <string.h>

extern UART_HandleTypeDef huart2;

/* Ghi đè hàm cấp thấp của thư viện stdio để chuyển hướng printf */
int __io_putchar(int ch)
{
    HAL_UART_Transmit(&huart2, (uint8_t *)&ch, 1, HAL_MAX_DELAY);
    return ch;
}

int _write(int file, char *ptr, int len)
{
    HAL_UART_Transmit(&huart2, (uint8_t *)ptr, len, HAL_MAX_DELAY);
    return len;
}
```

---

### 2.4.2. Xây Dựng Từng Khối Chức Năng Độc Lập (Từ Cơ Sở Đến Mở Rộng)

Thay vì viết gộp toàn bộ chương trình truyền thông trong một khối dài, ta tách bài toán giao tiếp PC Console thành **3 khối mã ngắn độc lập**, mỗi khối đảm nhận một công năng riêng biệt trong hệ thống Smart Home trước khi tổng hợp ở Mục `2.4.3`:

| Bước | Tên hàm / Khối chức năng | Công năng riêng trong hệ thống Smart Home | Cơ sở lý thuyết áp dụng |
| :---: | :--- | :--- | :--- |
| **Bước 1** | `PC_ReportAlarmStatus()` (Ex 2.1) | Xuất bản tin trạng thái cảm biến 1 chiều lên màn hình Serial Terminal. | Khung truyền 8N1, tái định tuyến `printf()` qua `_write()`. |
| **Bước 2** | `PC_ReadCharNonBlocking()` (Ex 2.2) | Đọc 1 ký tự lệnh từ PC mà **không treo CPU** khi người dùng chưa gõ phím. | Thăm dò cờ `RXNE` / `timeout` ngắn tránh chặn vòng giám sát an ninh. |
| **Bước 3** | `PC_ExecuteCommand()` (Ex 2.3–2.4) | Giải mã lệnh đơn ký tự (`1`, `2`, `S`, `R`) để tra cứu hoặc tắt báo động từ xa. | Bộ phân tích lệnh *Command Parser* dùng `switch-case`. |
| **Tổng hợp** | `main()` hoàn chỉnh (Ex 2.5) | Hợp nhất 3 khối trên với vòng giám sát Gas/Nhiệt thành hệ thống Console hoàn chỉnh. | Siêu vòng lặp hợp tác (*Cooperative Super-Loop*). |

#### Bước 1 (Chức năng cơ sở — Ex 2.1): Xuất bản tin trạng thái 1 chiều lên PC

- **Công năng trong hệ thống:** Tự động gửi thông điệp cảnh báo kèm trạng thái các cảm biến lên máy tính mỗi khi trạng thái an ninh thay đổi, giúp người vận hành giám sát từ xa.

```c
void PC_ReportAlarmStatus(uint8_t gasState, uint8_t tempState, uint8_t alarmActive)
{
    printf("[SMART HOME] Gas=%u | OverTemp=%u | Alarm=%s\r\n",
           gasState, tempState, alarmActive ? "ACTIVE!" : "SAFE");
}
```

#### Bước 2 (Chức năng thu lệnh — Ex 2.2): Đọc ký tự UART không chặn

- **Công năng trong hệ thống:** Kiểm tra nhanh thanh ghi nhận `USART_DR` xem máy tính có gửi ký tự điều khiển mới hay không; nếu chưa có, hàm trả về `0` ngay lập tức để CPU quay lại giám sát cảm biến cháy nổ.

```c
char PC_ReadCharNonBlocking(void)
{
    uint8_t rxChar = 0;
    /* Chỉ chờ tối đa 2 ms; không treo vòng lặp chính khi không có lệnh */
    if (HAL_UART_Receive(&huart2, &rxChar, 1, 2) == HAL_OK)
    {
        return (char)rxChar;
    }
    return 0;
}
```

#### Bước 3 (Chức năng xử lý lệnh — Ex 2.3 & 2.4): Bộ phân tích lệnh từ xa (Command Parser)

- **Công năng trong hệ thống:** Ánh xạ từng phím người vận hành gõ trên Terminal sang một dịch vụ cụ thể: hỏi riêng cảm biến Gas (`'1'`), hỏi cảm biến Nhiệt (`'2'`), xem tổng hợp (`'S'`) hoặc ra lệnh xóa chốt báo động (`'R'`).

```c
void PC_ExecuteCommand(char cmd, uint8_t gas, uint8_t overTemp, uint8_t *alarmLatch)
{
    switch (cmd)
    {
        case '1': printf("-> Cam bien Khi Gas: %s\r\n", gas ? "NGUY HIEM" : "An toan"); break;
        case '2': printf("-> Cam bien Qua nhiet: %s\r\n", overTemp ? "NGUY HIEM" : "An toan"); break;
        case 's': case 'S': PC_ReportAlarmStatus(gas, overTemp, *alarmLatch); break;
        case 'r': case 'R':
            *alarmLatch = 0;
            printf("-> Da xoa chot bao dong tu PC Console!\r\n");
            break;
        default: break;
    }
}
```

### 2.4.3. Tổng Hợp Mã Nguồn Hoàn Chỉnh Vận Hành Cổng Console PC (Examples 2.1 – 2.5)

#### 1. Hàm Phục Vụ Truyền Thông UART Không Chặn (Example 2.1 & 2.2)

**Cơ sở lý thuyết & ý tưởng hiện thực:** Để máy tính truy vấn trạng thái cảm biến theo lệnh mà không làm nghẽn vòng lặp giám sát an ninh, hàm nhận sử dụng cơ chế kiểm tra cờ phần cứng `RXNE` (*Receive Data Register Not Empty*) trong thanh ghi trạng thái `USART_SR` thông qua `HAL_UART_Receive()` với `timeout` ngắn (hoặc đọc thanh ghi trực tiếp). Khi có ký tự hợp lệ, bộ phân tích lệnh (`switch-case`) lập tức phản hồi chuỗi định dạng qua hàm `printf()` đã tái định tuyến xuống `USART`.

```c
/* Gửi chuỗi văn bản thuần túy */
void UART_SendString(const char *str)
{
    HAL_UART_Transmit(&huart2, (uint8_t *)str, strlen(str), 100);
}

/* Máy phân tích lệnh không chặn (Non-blocking UART Task) */
void UART_CommandTask(uint8_t *pAlarmState, char *pSystemPIN)
{
    uint8_t rxChar;

    /* Thăm dò nhận 1 byte với thời gian timeout ngắn 5ms */
    if (HAL_UART_Receive(&huart2, &rxChar, 1, 5) == HAL_OK)
    {
        /* Phản hồi ký tự vừa bấm lên màn hình Terminal (Local Echo) */
        printf("%c\r\n", rxChar);

        switch (rxChar)
        {
            /* LỆNH '1': Xem trạng thái tổng quan báo động */
            case '1':
                if (*pAlarmState) {
                    printf("[STATUS] The alarm is ACTIVATED!\r\n");
                } else {
                    printf("[STATUS] The alarm is NOT activated.\r\n");
                }
                break;

            /* LỆNH '2': Kiểm tra nguồn gốc kích hoạt báo động (Gas hay Nhiệt độ) */
            case '2':
            {
                bool gasActive  = (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_2) == GPIO_PIN_SET);
                bool tempActive = (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_SET);

                if (!gasActive && !tempActive) {
                    printf("[DIAGNOSTIC] No alarm source detected.\r\n");
                } else {
                    if (gasActive)  printf("[DIAGNOSTIC] Alarm triggered by GAS LEAK!\r\n");
                    if (tempActive) printf("[DIAGNOSTIC] Alarm triggered by OVER TEMPERATURE!\r\n");
                }
                break;
            }

            /* LỆNH '3': Tắt báo động từ xa qua máy tính (Clear Alarm) */
            case '3':
                *pAlarmState = 0;
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_RESET);
                printf("[ACTION] Alarm has been CLEARED remotely.\r\n");
                break;

            /* LỆNH '4': Đổi mật mã bảo mật hệ thống (Change PIN Code) */
            case '4':
            {
                printf("Nhap ma PIN moi gom dung 4 chu so: ");
                char newPIN[5] = {0};
                /* Chờ nhận đủ 4 ký tự trong tối đa 5000ms */
                if (HAL_UART_Receive(&huart2, (uint8_t *)newPIN, 4, 5000) == HAL_OK)
                {
                    newPIN[4] = '\0';
                    strncpy(pSystemPIN, newPIN, 4);
                    printf("\r\n[SUCCESS] Ma PIN he thong da doi thanh: %s\r\n", pSystemPIN);
                }
                else
                {
                    printf("\r\n[TIMEOUT] Het thoi gian cho nhap ma!\r\n");
                }
                break;
            }

            default:
                printf("[HELP] Menu lenh hop le:\r\n");
                printf("  '1': Xem trang thai bao dong\r\n");
                printf("  '2': Chan doan nguon gay bao dong\r\n");
                printf("  '3': Tat bao dong tu xa\r\n");
                printf("  '4': Thay doi ma PIN he thong\r\n");
                break;
        }
        printf("\r\nNhap lua chon tiep theo: ");
    }
}
```

---

#### 2. Vòng Lặp Chính Điều Khiển

**Cơ sở lý thuyết & luồng điều phối:** Vòng lặp `while (1)` thực thi song song hai nhiệm vụ theo kiến trúc siêu vòng lặp hợp tác (*Cooperative Super-Loop*): (1) cập nhật trạng thái cảm biến số và chốt báo động an toàn như Chương 1; (2) gọi hàm phục vụ truyền thông PC không chặn để tiếp nhận lệnh từ bàn phím Terminal và xuất báo cáo định kỳ.

```c
int main(void)
{
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_USART2_UART_Init();

    uint8_t isAlarmActive = 0;
    char systemPIN[5] = "1234";

    printf("\r\n======================================================\r\n");
    printf("    SMART HOME CONSOLE SYSTEM - STM32F407 READY       \r\n");
    printf("======================================================\r\n");
    printf("Nhap lenh (1..4): ");

    while (1)
    {
        /* 1. Kiểm tra cảm biến phần cứng */
        if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_2) || HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3))
        {
            isAlarmActive = 1;
        }

        /* 2. Điều khiển đèn LED báo động PD12 */
        HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, isAlarmActive ? GPIO_PIN_SET : GPIO_PIN_RESET);

        /* 3. Phục vụ tác vụ truyền thông nối tiếp */
        UART_CommandTask(&isAlarmActive, systemPIN);
    }
}
```

---

## 2.5. "UNDER THE HOOD" & CASE STUDY (THEO GIÁO TRÌNH ARM)

### 2.5.1. Under the Hood (2.3.1): Độ Lệch Baudrate & Biên Độ Dung Sai Cho Phép
- Tại sao sai số Baudrate giữa hai thiết bị không được vượt quá **2.5%**?
  - Trong khung truyền 10-bit (8N1), điểm lấy mẫu của Stop bit nằm ở chu kỳ bit thứ 10.
  - Sau 10 chu kỳ bit, độ trôi pha thời gian tích lũy bằng:

$$
\Delta t_{accumulated} = 10 \times \Delta T_{bit} = 10 \times \text{Error} \times T_{bit}
$$

  - Để máy thu vẫn lấy mẫu trúng vào khoảng an toàn của Stop bit (0.5 × T<sub>bit</sub> từ điểm giữa), độ trôi pha tối đa không được vượt quá 0.5 × T<sub>bit</sub>:

```math
10 \times \text{Error} \lt 0.5 \implies \text{Error} \lt \frac{0.5}{10} = 5\%
```

  - Trong thực tế có nhiễu đường truyền và méo sườn xung, dung sai an toàn chuẩn công nghiệp quy định: **Sai số Baudrate tuyệt đối không được vượt quá 2.0% – 2.5%**.

### 2.5.2. Case Study (2.4.1): Bộ Truyền Phát Đo Lường Công Nghiệp (Industrial Transmitters)
- **Bối cảnh ứng dụng:** Trong nhà máy lọc dầu và xử lý hóa chất, các cảm biến áp suất và lưu lượng đặt cách xa phòng điều khiển trung tâm hàng nghìn mét.
- **Giải pháp kỹ thuật:**
  - Vi điều khiển thu thập tín hiệu áp suất, mã hóa thành chuỗi bản tin văn bản theo giao thức công nghiệp **Modbus-RTU** hoặc **HART Protocol**.
  - Tầng vật lý sử dụng IC SP3485 chuyển đổi tín hiệu UART sang chuẩn vi sai RS-485 truyền trên cáp xoay đôi có vỏ bọc chống nhiễu (Shielded Twisted Pair - STP).
  - Tốc độ truyền chọn ở mức 9600 bps kèm điện trở kết thúc đường dây 120Ω ở hai đầu cáp để triệt tiêu sóng phản xạ cao tần, giúp dữ liệu truyền xa 1200m xuyên qua môi trường biến tần công suất lớn mà không bị sai sót một bit nào.

---

## 2.6. CÂU HỎI ÔN TẬP VÀ BÀI TẬP THIẾT KẾ CHƯƠNG 2

1. **Câu hỏi 1 (Khung truyền UART):** *Vẽ giản đồ thời gian chi tiết của khung truyền UART khi truyền ký tự chữ cái 'B' (Mã ASCII $0x42 = 01000010_2$) ở chuẩn 8N1. Đánh dấu rõ vị trí Start bit, các Data bits (LSB đến MSB), và Stop bit.*
2. **Câu hỏi 2 (Tính toán thanh ghi):** *Nếu xung nhịp bus APB1 của STM32F407 được cấu hình lại thành 36 MHz, hãy tính toán giá trị nạp vào thanh ghi `USART2->BRR` để đạt tốc độ 115200 bps. Tính sai số phần trăm thực tế.*
3. **Câu hỏi 3 (Lỗi phần cứng):** *Trong trường hợp nào thì cờ báo lỗi Overrun Error (`ORE`) trong thanh ghi `USART_SR` bị kích hoạt? Nêu 2 phương pháp phần mềm để triệt tiêu hoàn toàn lỗi này.*
4. **Bài tập thiết kế mạch:** *Thiết kế sơ đồ nguyên lý mạch chuyển đổi giao tiếp giữa chân `PA2, PA3` của STM32F407 với chuẩn công nghiệp RS-485 sử dụng vi mạch SP3485 (nguồn 3.3V). Bổ sung chân GPIO `PD4` điều khiển chiều truyền nhận dữ liệu (`DE` và `\overline{RE}`).*
