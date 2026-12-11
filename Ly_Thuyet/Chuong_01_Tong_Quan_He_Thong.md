# CHƯƠNG 1: TỔNG QUAN HỆ THỐNG
*(Biên soạn theo chuẩn giáo trình Đại học — Dựa trên nền tảng Chapter 1: Introduction to Embedded Systems, Arm Education Media; hiệu chỉnh chuẩn phần cứng cho kit **STM32 F4VE — STM32F407VET6**)*

---

## 1.1. MỤC TIÊU CHƯƠNG VÀ CHUẨN ĐẦU RA

Học phần **Kỹ thuật điều khiển thiết bị ngoại vi** kế thừa trực tiếp nền tảng kiến thức từ học phần tiên quyết *Vi điều khiển cơ bản* (nơi sinh viên đã làm quen với kiến trúc lõi ARM Cortex-M4, cấu hình GPIO, Timer và UART ở mức đơn giản). Mục tiêu của Chương 1 là xây dựng khung tư duy hệ thống khi thiết kế phần cứng – phần mềm nhúng, chuẩn hóa nền tảng vi điều khiển **STM32F407VET6** trên bo mạch thí nghiệm **STM32 F4VE (Black Board)** và khởi động **Dự án trục xuyên suốt 12 chương: Hệ thống Giám sát và Báo động Nhà Thông minh (*Smart Home System*)**.

Sau khi hoàn thành chương này, sinh viên có khả năng:
1. **Về lý thuyết (CLO1):** Trình bày được vai trò của phân hệ ngoại vi trong hệ thống nhúng, cơ chế định địa chỉ ngoại vi *Memory-Mapped I/O*, kiến trúc bus ma trận *Multi-AHB*, cây xung nhịp RCC (168 MHz) và cấu trúc bên trong một chân GPIO của STM32F407VET6 (các thanh ghi `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `IDR`, `ODR`, `BSRR`).
2. **Về thiết kế phần cứng (CLO2):** Phân tích được sự tương thích mức điện áp logic CMOS 3.3V – TTL 5V, phân biệt chế độ lái dòng *Sink* (Active-LOW) và *Source* (Active-HIGH), bố trí đúng sơ đồ chân trên kit **STM32 F4VE (`STM32F407VET6`)** không xung đột linh kiện hàn sẵn, đồng thời tính toán chính xác điện trở hạn dòng LED, trở kéo lên/kéo xuống và mạch đệm Transistor lái tải còi.
3. **Về lập trình và tối ưu (CLO3):** Hiện thực hóa hệ thống báo động Smart Home phiên bản đầu tiên (*Code 1.1 $\div$ 1.5*: giám sát cảm biến, chốt trạng thái báo động, giải mã tổ hợp nút nhấn, đếm số lần nhập sai và khóa cứng hệ thống) bằng cả thư viện STM32 HAL lẫn thao tác thanh ghi nguyên tử (`IDR`/`BSRR`).

---

## 1.2. CƠ SỞ LÝ THUYẾT HỆ THỐNG NHÚNG VÀ GHÉP NỐI NGOẠI VI

### 1.2.1. Vai trò của phân hệ ngoại vi và cơ chế định địa chỉ Memory-Mapped I/O

Một hệ thống nhúng (*Embedded System*) là hệ thống tính toán chuyên dụng được tích hợp bên trong thiết bị điện tử hoặc cơ điện để thu thập tín hiệu từ môi trường vật lý (thông qua cảm biến), xử lý theo thuật toán thời gian thực và tác động ngược lại môi trường (thông qua cơ cấu chấp hành và giao diện người – máy). Trong kiến trúc đó, **phân hệ ghép nối thiết bị ngoại vi** đóng vai trò cầu nối vật lý và giao thức giữa lõi xử lý số (chạy ở mức điện áp thấp $3.3\text{ V}$, dòng nhỏ cỡ $\text{mA}$) với thế giới bên ngoài đa dạng về điện áp, công suất và chuẩn truyền thông.

Trên dòng vi điều khiển 32-bit **ARM Cortex-M4**, toàn bộ không gian địa chỉ tuyến tính có dung lượng $2^{32} = 4\text{ GB}$ (từ `0x0000 0000` đến `0xFFFF FFFF`) được tổ chức thống nhất theo cơ chế **Memory-Mapped I/O** (Vào/Ra ánh xạ bộ nhớ). Theo cơ chế này, CPU không cần các tập lệnh vào/ra chuyên biệt (như `IN`/`OUT` trên kiến trúc x86); thay vào đó, mọi thanh ghi điều khiển và dữ liệu của các khối ngoại vi (GPIO, ADC, Timer, USART, I2C, SPI, SDIO) đều được gán một địa chỉ vật lý cố định trong vùng nhớ **Peripheral** (`0x4000 0000` $\div$ `0x5FFF FFFF`). Việc bật một đèn LED hay đọc trạng thái một cảm biến thực chất là thao tác **ghi hoặc đọc trực tiếp một từ 32-bit tại địa chỉ bộ nhớ tương ứng** thông qua con trỏ cấu trúc trong ngôn ngữ C.

Kiến trúc **Harvard đa bus (32-bit Multi-AHB Bus Matrix)** trên STM32F407 kết nối đồng thời 8 khối chủ (*Masters*: I-Bus nạp lệnh, D-Bus truy cập dữ liệu, S-Bus hệ thống, DMA1, DMA2, USB OTG HS, Ethernet) với 7 khối tớ (*Slaves*: Flash, SRAM1, SRAM2, AHB1, AHB2, APB1, APB2). Nhờ cấu trúc ma trận này, lõi CPU có thể vừa nạp lệnh từ Flash, vừa tính toán trên SRAM, trong khi bộ điều khiển DMA đồng thời truyền dữ liệu từ ngoại vi vào bộ nhớ mà không xảy ra nghẽn bus.

---

### 1.2.2. Đặc tính vi điều khiển STM32F407VET6 và hệ thống xung nhịp RCC

Vi điều khiển **STM32F407VET6** (đóng gói LQFP-100 chân, dùng trên bo mạch STM32 F4VE) sở hữu các thông số nền tảng sau:
- **Lõi xử lý:** ARM Cortex-M4F 32-bit tích hợp bộ xử lý dấu chấm động phần cứng đơn chính xác (*FPU*) và tập lệnh xử lý tín hiệu số (*DSP*) đơn chu kỳ, đạt hiệu năng $210\text{ DMIPS}$ tại $168\text{ MHz}$.
- **Bộ nhớ nội:** **$512\text{ KB}$ bộ nhớ Flash** lưu chương trình (phân biệt với phiên bản VGT6 có $1\text{ MB}$ Flash), **$192\text{ KB}$ SRAM** (gồm $112\text{ KB}$ SRAM1, $16\text{ KB}$ SRAM2 và $64\text{ KB}$ CCM RAM gắn trực tiếp lõi CPU) cùng **$4\text{ KB}$ Backup SRAM** duy trì bằng pin dự phòng `VBAT`.
- **Hệ thống dao động:** Dao động nội tốc độ cao `HSI` ($16\text{ MHz}$), nội tốc độ thấp `LSI` ($32\text{ kHz}$), kết hợp với hai thạch anh ngoài đã hàn sẵn trên bo F4VE là **`HSE` ($8\text{ MHz}$)** và **`LSE` ($32.768\text{ kHz}$)**.

Để đạt xung nhịp hệ thống cực đại $f_{SYSCLK} = 168\text{ MHz}$ từ thạch anh ngoài $f_{HSE} = 8\text{ MHz}$, khối quản lý xung nhịp **RCC** (*Reset and Clock Control*) sử dụng vòng khóa pha **Main PLL** với các hệ số chia/nhân chuẩn $PLLM = 8$, $PLLN = 336$, $PLLP = 2$:

$$f_{SYSCLK} = \frac{f_{HSE}}{PLLM} \times \frac{PLLN}{PLLP} = \frac{8\text{ MHz}}{8} \times \frac{336}{2} = 168\text{ MHz} \tag{1.1}$$

Từ $f_{SYSCLK}$, hệ thống phân phối xung nhịp xuống các bus ngoại vi theo quy tắc giới hạn tần số phần cứng:
- **Bus AHB** (bộ chia `/1`): $f_{HCLK} = 168\text{ MHz}$ — cấp cho lõi CPU, bộ nhớ và toàn bộ các cổng `GPIOA` $\div$ `GPIOE` (trên nhánh AHB1).
- **Bus APB1** (*Low-speed Peripheral Bus*, bộ chia `/4`): $f_{PCLK1} = 42\text{ MHz}$ (tối đa $42\text{ MHz}$) — cấp cho `USART2/3`, `I2C1/2/3`, `SPI2/3`. Riêng các khối Timer trên APB1 (`TIM2` $\div$ `TIM7`) được phần cứng tự động nhân đôi xung nhịp lên $f_{TIM\_APB1} = 2 \times 42 = 84\text{ MHz}$.
- **Bus APB2** (*High-speed Peripheral Bus*, bộ chia `/2`): $f_{PCLK2} = 84\text{ MHz}$ (tối đa $84\text{ MHz}$) — cấp cho `USART1/6`, `SPI1`, `ADC1/2/3`, `SDIO`. Các khối Timer trên APB2 (`TIM1`, `TIM8`) được nhân đôi lên $f_{TIM\_APB2} = 2 \times 84 = 168\text{ MHz}$.

> [!NOTE]
> Theo thiết kế tiết kiệm năng lượng của STM32, sau khi Reset toàn bộ xung nhịp cấp cho các khối ngoại vi đều ở trạng thái **TẮT**. Trước khi đọc/ghi thanh ghi của bất kỳ cổng GPIO hay ngoại vi nào, phần mềm bắt buộc phải kích hoạt bit cấp clock tương ứng trong thanh ghi `RCC->AHB1ENR`, `RCC->APB1ENR` hoặc `RCC->APB2ENR`.

---

### 1.2.3. Cấu trúc phần cứng tầng GPIO và hệ thống thanh ghi điều khiển

Mỗi chân I/O đa dụng (*General-Purpose Input/Output — GPIO*) của STM32F407VET6 được cấu thành từ hai nhánh mạch bán dẫn độc lập (nhánh ngõ vào và nhánh ngõ ra) cùng mạch bảo vệ tĩnh điện ESD, như minh họa trên **Hình 1.1**.

<div align="center">

![Cấu trúc phần cứng bên trong một chân GPIO của STM32F407VET6](assets/ch01/fig_01_01_gpio_internal.png)

*Hình 1.1: Sơ đồ khối cấu trúc phần cứng bên trong một chân GPIO của STM32F407VET6.*

</div>

Từ cấu trúc trên **Hình 1.1**, cần nắm vững bản chất điện tử của 4 chế độ làm việc cơ bản:
1. **Ngõ ra đẩy – kéo (*Output Push-Pull*):** Cả transistor PMOS (kéo lên $V_{DD}$) và NMOS (kéo xuống $V_{SS}$) đều hoạt động luân phiên. Khi xuất mức `1`, PMOS dẫn đưa chân lên $3.3\text{ V}$ (cấp dòng — *Source*); khi xuất mức `0`, NMOS dẫn kéo chân xuống $0\text{ V}$ (hút dòng — *Sink*). Dùng cho LED, điều khiển Relay, bus SPI, chân `TX` của UART.
2. **Ngõ ra cực máng hở (*Output Open-Drain*):** Transistor PMOS bị ngắt hoàn toàn, chỉ có NMOS hoạt động. Khi xuất mức `0`, chân được kéo xuống $0\text{ V}$; khi xuất mức `1`, chân rơi vào trạng thái trở kháng cao (*High-Z / thả nổi*) và chỉ đạt mức cao nhờ **điện trở kéo lên ngoài ($R_{pull-up}$)**. Chế độ này bắt buộc cho các bus chia sẻ đa thiết bị hai chiều như **$I^2C$** và **1-Wire** nhằm tránh ngắn mạch nguồn khi hai thiết bị xuất mức logic trái ngược.
3. **Ngõ vào số (*Digital Input*):** Tín hiệu đi qua bộ kích hoạt trễ **Schmitt Trigger** có vòng trễ điện áp (Hysteresis) giúp chuyển dạng sóng nhiễu thành xung vuông sắc nét trước khi chốt vào thanh ghi `IDR`. Kết hợp điện trở kéo lên nội (`Pull-up`) hoặc kéo xuống nội (`Pull-down`, trị số danh định $\approx 40\text{ k}\Omega$) để cố định mức logic khi nút bấm/công tắc đang hở.
4. **Ngõ vào tương tự (*Analog Mode*):** Ngắt hoàn toàn Schmitt Trigger và các điện trở kéo nội để đường tín hiệu đi thẳng với trở kháng cao nhất vào bộ chuyển đổi `ADC` (Chương 3) nhằm tránh suy hao tín hiệu và tiết kiệm dòng rò.

Mỗi cổng GPIO (`GPIOA` $\div$ `GPIOE`, mỗi cổng 16 chân) được điều khiển trực tiếp qua 7 thanh ghi 32-bit chính tổng hợp trong **Bảng 1.1**.

*Bảng 1.1: Hệ thống thanh ghi điều khiển cốt lõi của mỗi cổng GPIO trên STM32F407.*

| Thanh ghi | Độ rộng/Chân | Quyền | Chức năng điều khiển |
| :--- | :---: | :---: | :--- |
| `GPIOx_MODER` | 2 bit | R/W | Chọn chế độ chân: `00` Input, `01` Output, `10` Alternate Function (AF), `11` Analog. |
| `GPIOx_OTYPER` | 1 bit | R/W | Chọn kiểu tầng ngõ ra: `0` Push-Pull, `1` Open-Drain. |
| `GPIOx_OSPEEDR` | 2 bit | R/W | Chọn tốc độ chuyển mạch cạnh xung (Slew rate): Low, Medium, High, Very High (tới $100\text{ MHz}$). |
| `GPIOx_PUPDR` | 2 bit | R/W | Chọn điện trở kéo nội: `00` No pull, `01` Pull-up, `10` Pull-down. |
| `GPIOx_IDR` | 1 bit | R | Thanh ghi dữ liệu ngõ vào (*Input Data Register*): đọc đồng thời trạng thái cả 16 chân trong 1 chu kỳ bus. |
| `GPIOx_ODR` | 1 bit | R/W | Thanh ghi dữ liệu ngõ ra (*Output Data Register*): đọc/ghi mức logic ngõ ra (đổi 1 bit cần chu trình Đọc – Sửa – Ghi). |
| `GPIOx_BSRR` | 2 bit | W | Thanh ghi đặt/xóa bit nguyên tử (*Bit Set/Reset Register*): 16 bit thấp `[15:0]` để **SET** lên 1; 16 bit cao `[31:16]` để **RESET** về 0 mà không ảnh hưởng các chân khác. |

> [!IMPORTANT]
> **Tính nguyên tử (*Atomic Operation*) của thanh ghi `BSRR`:** Để đổi 1 chân qua thanh ghi `ODR` (ví dụ `GPIOA->ODR |= (1 << 6)`), CPU phải thực hiện 3 bước: Đọc `ODR` → Phép OR → Ghi lại `ODR`. Nếu một ngắt NVIC chen ngang giữa bước 1 và bước 3 và thay đổi chân khác trên cùng Port A, bước 3 sẽ ghi đè làm mất thay đổi của ngắt. Ngược lại, ghi trực tiếp vào `GPIOA->BSRR` chỉ tốn **duy nhất 1 lệnh ghi**, đảm bảo an toàn tuyệt đối trong hệ thống đa ngắt.

---

### 1.2.4. Tương thích mức điện áp logic (CMOS 3.3V – TTL 5V) và chống rung phím

Trong thực tế ghép nối ngoại vi, STM32F407 hoạt động ở nguồn logic chuẩn **$V_{DD} = 3.3\text{ V}$ (CMOS)**, trong khi nhiều module cảm biến, màn hình LCD 16×2 hoặc IC công nghiệp sử dụng nguồn **$5.0\text{ V}$ (TTL/CMOS)**. **Bảng 1.2** đối chiếu ngưỡng điện áp logic giúp kỹ sư đánh giá khả năng ghép nối trực tiếp hay bắt buộc qua mạch dịch mức (*Level Shifter*).

*Bảng 1.2: Ngưỡng điện áp logic chuẩn giữa STM32F407 (3.3V CMOS) và ngoại vi 5V.*

| Thông số điện áp | STM32F407 ($V_{DD} = 3.3\text{ V}$) | Chuẩn TTL $5\text{ V}$ | Chuẩn CMOS $5\text{ V}$ | Đánh giá khả năng ghép nối trực tiếp |
| :--- | :---: | :---: | :---: | :--- |
| $V_{OH,\min}$ (Ngõ ra mức 1) | $\ge 2.9\text{ V}$ | $\ge 2.4\text{ V}$ | $\ge 4.4\text{ V}$ | STM32 $\to$ TTL 5V: **Tương thích** ($2.9\text{ V} > 2.0\text{ V}$).<br>STM32 $\to$ CMOS 5V: **Không an toàn** ($2.9\text{ V} < 3.5\text{ V}$). |
| $V_{OL,\max}$ (Ngõ ra mức 0) | $\le 0.4\text{ V}$ | $\le 0.4\text{ V}$ | $\le 0.5\text{ V}$ | Mức 0 tương thích hoàn toàn. |
| $V_{IH,\min}$ (Ngõ vào nhận 1) | $\ge 0.7 V_{DD} \approx 2.31\text{ V}$ | $\ge 2.0\text{ V}$ | $\ge 3.5\text{ V}$ | Ngoại vi 5V $\to$ STM32: **Chỉ nối trực tiếp vào chân 5V-tolerant (`FT`)**; mọi chân không phải `FT` (nhất là chân Analog ADC) phải qua cầu phân áp! |
| $V_{IL,\max}$ (Ngõ vào nhận 0) | $\le 0.3 V_{DD} \approx 0.99\text{ V}$ | $\le 0.8\text{ V}$ | $\le 1.5\text{ V}$ | Đảm bảo biên độ chống nhiễu (*Noise Margin*). |

Ngoài vấn đề điện áp, mọi nút bấm cơ khí đều chịu hiện tượng **rung tiếp điểm (*Contact Bouncing*)**: khi nhấn hoặc nhả nút, lá đồng đàn hồi nảy liên tục tạo ra hàng chục xung giả mức `0`/`1` trong khoảng **$5\text{ ms} \div 20\text{ ms}$**. Do STM32F407 chạy ở $168\text{ MHz}$, một lần nhấn nút không khử rung sẽ bị phần mềm đếm nhầm thành nhiều lần nhấn liên tiếp. Do đó, mọi mạch nút bấm đều cần biện pháp khử rung bằng phần mềm (*Software Debounce*, sẽ nâng cấp thành máy trạng thái không chặn ở Chương 3 và Chương 4) hoặc lọc RC phần cứng.

---

## 1.3. PHÂN TÍCH TỔNG QUAN BÀI TOÁN VÀ YÊU CẦU HỆ THỐNG

Trong quy trình thiết kế hệ thống nhúng chuyên nghiệp (*Top-Down Embedded Design*), kỹ sư **không bao giờ chọn chân vi điều khiển một cách ngẫu nhiên** trước khi phân tích đầy đủ bài toán. Việc tổ chức bố trí phần cứng chỉ thực sự hợp lý, gọn gàng và tránh được xung đột khi xuất phát từ: (1) bức tranh tổng thể về các phân hệ sẽ mở rộng trong suốt vòng đời dự án, và (2) đặc tả chi tiết yêu cầu tín hiệu Vào/Ra (*I/O Requirements*) của từng giai đoạn vận hành.

### 1.3.1. Tổng quan kiến trúc Dự án trục Smart Home xuyên suốt 12 chương

Xuyên suốt 12 chương của học phần **Kỹ thuật điều khiển thiết bị ngoại vi**, sinh viên sẽ từng bước xây dựng hoàn chỉnh một sản phẩm mẫu duy nhất: **Hệ thống Giám sát, Điều khiển và Báo động Nhà Thông minh (*Smart Home System*)**. Thay vì làm các bài thí nghiệm rời rạc, mỗi chương sẽ bổ sung thêm một phân hệ ngoại vi mới vào chung một bo mạch trung tâm **STM32F407VET6**, tạo thành kiến trúc tổng thể như trên **Hình 1.2**.

<div align="center">

![Kiến trúc tổng thể Dự án trục Smart Home xuyên suốt 12 chương trên kit STM32 F4VE](assets/ch01/fig_01_02_smarthome_12ch_arch.png)

*Hình 1.2: Sơ đồ khối kiến trúc tổng thể Dự án trục Smart Home xuyên suốt 12 chương trên kit STM32 F4VE.*

</div>

Từ kiến trúc trên **Hình 1.2**, ta lập bảng quy hoạch tổng thể các chuẩn ngoại vi sẽ sử dụng qua từng chương (**Bảng 1.3**). Bảng quy hoạch này là cơ sở quan trọng để ngay từ Chương 1, ta không gán nhầm các nút bấm hay LED đơn giản vào những cụm chân đặc biệt có chức năng phần cứng cố định cho các chương sau (như cụm `ADC1`, khe thẻ `SDIO`, cổng `USART1/3/6`, bus `I2C1` hay `SPI2`).

*Bảng 1.3: Tổng quan quy hoạch các phân hệ ngoại vi của Dự án trục Smart Home qua 12 chương.*

| Giai đoạn | Chương | Phân hệ chức năng bổ sung | Chuẩn giao tiếp / Ngoại vi MCU | Nhóm chân dự kiến quy hoạch (Kit F4VE) |
| :--- | :---: | :--- | :--- | :--- |
| **Nền tảng số** | **Ch. 1** | Báo động Gas/Nhiệt, giải mã nút nhấn, khóa hệ thống | `GPIO` Input/Output | `PE2–PE6`, `PA6`, `PA7`, `PD12`, `PA0` |
| **Giao tiếp PC** | **Ch. 2** | Giám sát & cấu hình hệ thống qua máy tính | `USART1` (Header `J6`) | `PA9` (TX), `PA10` (RX) |
| **Đo lường Analog** | **Ch. 3** | Đọc nhiệt độ LM35, nồng độ gas MQ-2, ánh sáng LDR | `ADC1` 12-bit (4 kênh) | `PC0`, `PC1`, `PC2`, `PC3` (sát `VR-/VR+`) |
| **HMI & Thời gian** | **Ch. 4–5** | Nhập mật khẩu 4 số, lưu dấu thời gian sự kiện | `GPIO` 4×4 Keypad + `RTC` | `PE7–PE14` (Keypad); `PC14/PC15` (LSE) |
| **Hiển thị & Bus** | **Ch. 6** | LCD 16×2, cảm biến nhiệt số, màn hình OLED | `I2C1`, `1-Wire`, `SPI2` | `PB6/PB7` (I2C1); `PC4` (1-Wire); `PB12–PB15, PD8` |
| **Chấp hành & Ngắt** | **Ch. 7** | Cổng tự động (Động cơ DC 2-Relay), PIR, dừng khẩn | `EXTI` + `GPIO` Relay | `PD3`, `PD4` (EXTI); `PD5`, `PD6` (Relay) |
| **Điều chế PWM** | **Ch. 8** | Điều chỉnh độ sáng LED RGB & phát âm báo Audio | `TIM4` PWM + `TIM1` PWM | `PD12–PD14` (RGB); `PA8` (Audio 100 kHz) |
| **Lưu trữ dữ liệu** | **Ch. 9** | Ghi nhật ký sự kiện `event_log.txt` lên thẻ nhớ | `SDIO` 4-bit + `FatFS` | `PC8–PC12`, `PD2` (Khe thẻ `U5` hàn sẵn) |
| **Không dây IoT** | **Ch. 10–12** | Điều khiển qua Smartphone BLE & Web Server Wi-Fi | `USART3` (BLE), `USART6` (Wi-Fi) | `PB10/PB11` (BLE); `PC6/PC7, PC13` (Wi-Fi) |

---

### 1.3.2. Phân tích yêu cầu chức năng và đặc tả bài toán Chương 1 (Phiên bản 1)

Trong phạm vi Chương 1, ta xây dựng **Phiên bản 1 của Hệ thống Báo động An toàn Smart Home** (tương ứng tiến trình 5 bước phát triển *Code 1.1 $\div$ 1.5* của giáo trình ARM Education) với các yêu cầu chức năng cốt lõi sau:

1. **Giám sát nguy cơ thời gian thực (*Code 1.1 – 1.2*):** Hệ thống liên tục kiểm tra đồng thời hai cảm biến sự cố dạng số là cảm biến rò rỉ khí gas (`gasDetector`) và cảm biến quá nhiệt (`overTempDetector`). Chỉ cần **một trong hai** tín hiệu báo nguy hiểm (phép logic `OR`), hệ thống phải lập tức kích hoạt đèn báo động chính (`alarmLed`).
2. **Chốt trạng thái báo động (*Latching Alarm — Code 1.3*):** Trong thực tế phòng cháy chữa cháy, khí gas có thể rò rỉ cục bộ rồi khuếch tán khiến tín hiệu cảm biến trở về mức thấp, nhưng mối nguy hiểm vẫn chưa được xử lý. Do đó, khi sự cố vừa xuất hiện, hệ thống phải **chốt cứng trạng thái báo động** (`alarmState = 1`) duy trì liên tục cho đến khi người dùng xác nhận giải trừ hợp lệ.
3. **Giải trừ báo động bằng tổ hợp xác thực (*Code 1.4*):** Để tắt báo động, người vận hành phải nhấn **đồng thời hai nút xác thực** `aButton` và `bButton` (tổ hợp `A AND B`). Nếu đang báo động mà người dùng chỉ nhấn đơn lẻ một trong hai nút (`A XOR B`), hệ thống xác định là nhập sai mã và bật đèn báo lỗi (`incorrectCodeLed`).
4. **Cơ chế chống dò mã và khóa cứng an toàn (*Anti-Brute-Force Lockout — Code 1.5*):** Hệ thống duy trì bộ đếm số lần nhập sai liên tiếp (`incorrectCodeCount`). Nếu nhập sai đủ **5 lần**, hệ thống lập tức chuyển sang trạng thái **khóa cứng (`systemBlocked = 1`)**: giữ sáng đèn báo động chính, bật sáng đèn báo khóa hệ thống (`systemBlockedLed`), kích hoạt còi hú công suất lớn (`alarmBuzzer`) và vô hiệu hóa toàn bộ thao tác nhấn nút mở khóa thông thường.

Luồng xử lý dữ liệu từ khối đầu vào qua lõi thuật toán đến các khối chỉ thị/chấp hành được mô tả trực quan trên **Hình 1.3**.

<div align="center">

![Sơ đồ khối chức năng và luồng xử lý logic hệ thống báo động Smart Home Phiên bản 1](assets/ch01/fig_01_03_smarthome_v1_flow.png)

*Hình 1.3: Sơ đồ khối chức năng và luồng xử lý logic hệ thống báo động Smart Home — Phiên bản 1.*

</div>

Từ sơ đồ khối chức năng trên, ta tiến hành kiểm kê toàn bộ **8 đường tín hiệu Vào/Ra (4 Input + 4 Output)** cùng đặc tính điện học và quy tắc vận hành của chúng trong **Bảng 1.4**.

*Bảng 1.4: Đặc tả yêu cầu tín hiệu Vào/Ra (I/O Requirements) và bảng trạng thái vận hành bài toán Chương 1.*

| Nhóm | Tín hiệu (Tên biến) | Chiều | Đặc tính điện học & Yêu cầu giao tiếp | Hành vi / Quy tắc vận hành |
| :--- | :--- | :---: | :--- | :--- |
| **Cảm biến** | `gasDetector` | Input | Tín hiệu số 2 trạng thái (`0`/`1`), cần điện trở định mức chống nhiễu trôi nổi | Mức tích cực $\implies$ chốt `alarmState = 1` |
| **Cảm biến** | `overTempDetector` | Input | Tín hiệu số 2 trạng thái (`0`/`1`), cần đọc đồng thời cùng `gasDetector` | Mức tích cực $\implies$ chốt `alarmState = 1` |
| **Người dùng** | `aButton` | Input | Nút nhấn cơ khí, cần điện trở kéo định mức & xử lý chống rung tiếp điểm | Nhấn đồng thời `aButton && bButton` $\implies$ tắt báo động |
| **Người dùng** | `bButton` | Input | Nút nhấn cơ khí, cần điện trở kéo định mức & xử lý chống rung tiếp điểm | Nhấn đơn lẻ (`A XOR B`) $\implies$ tăng lỗi, bật `incorrectCodeLed` |
| **Chỉ thị** | `alarmLed` | Output | Tải LED dòng nhỏ ($3 \div 6\text{ mA}$), lái trực tiếp được từ chân GPIO | Sáng khi `alarmState == 1` hoặc `systemBlocked == 1` |
| **Chỉ thị** | `incorrectCodeLed` | Output | Tải LED dòng nhỏ ($3 \div 6\text{ mA}$), lái trực tiếp được từ chân GPIO | Sáng khi người dùng nhấn sai tổ hợp giải mã |
| **Chỉ thị** | `systemBlockedLed` | Output | Tải LED dòng nhỏ ($3 \div 6\text{ mA}$), nên bố trí chân có khả năng nâng cấp PWM | Sáng liên tục khi `incorrectCodeCount >= 5` (`systemBlocked = 1`) |
| **Chấp hành** | `alarmBuzzer` | Output | **Tải công suất lớn ($5\text{ V}$, $30 \div 50\text{ mA}$) & có tính cảm kháng** — **cấm nối trực tiếp MCU!** | Kêu liên tục khi hệ thống rơi vào trạng thái `systemBlocked = 1` |

---

### 1.3.3. Từ yêu cầu bài toán đến nguyên tắc tổ chức bố trí phần cứng

Tổng hợp kết quả phân tích tổng quan toàn khóa (**Mục 1.3.1**) và đặc tả chi tiết 8 tín hiệu bài toán Chương 1 (**Mục 1.3.2**), ta rút ra **4 tiêu chí kỹ thuật bắt buộc** làm kim chỉ nam cho bước tổ chức bố trí phần cứng ở **Mục 1.4**:

1. **Tận dụng tối đa linh kiện hàn sẵn trên bo thí nghiệm:** Bài toán Chương 1 cần 2 nút nhấn người dùng và 3 đèn LED chỉ thị. Nếu bo mạch thực hành đã hàn sẵn nút nhấn và LED thì ưu tiên khai thác trực tiếp nhằm giảm số lượng dây cắm rời trên breadboard, tăng độ tin cậy cơ khí và giúp sinh viên rèn kỹ năng đọc sơ đồ nguyên lý thực tế (đặc biệt là cực tính Active-LOW).
2. **Gom nhóm tín hiệu cùng bản chất trên cùng một Port vật lý:** Hai cảm biến sự cố và hai nút nhấn giải mã nên nằm liền kề nhau trên cùng một cổng GPIO (cụ thể là `GPIOE`) để thuận tiện đi dây gọn trên một cạnh Header, đồng thời cho phép tối ưu phần mềm đọc đồng thời cả 4 trạng thái chỉ trong **1 chu kỳ xung nhịp** qua thanh ghi `GPIOE->IDR`.
3. **Bảo toàn tuyệt đối các cụm chân chức năng cho Chương 2 $\div$ 11:** Không sử dụng các chân đã gắn cứng ngoại vi trên bo (`PB0` Flash CS, `PB2` BOOT1, `PA13/PA14` SWD, `PC8–PC12, PD2` MicroSD SDIO) và giữ nguyên vẹn các cụm chân cho `USART1` (`PA9/PA10`), `ADC1` (`PC0–PC3`), `I2C1` (`PB6/PB7`), `SPI2` (`PB12–PB15`), `Relay/EXTI` (`PD3–PD6`), `USART3/6`.
4. **Phân lớp công suất rõ ràng giữa tải chỉ thị và tải chấp hành:** Các đèn LED chỉ thị ($< 10\text{ mA}$) đấu qua điện trở hạn dòng trực tiếp về chân GPIO; riêng còi `alarmBuzzer` ($40\text{ mA} / 5\text{ V}$) bắt buộc cách ly dòng qua mạch đệm khóa bán dẫn Transistor NPN và Diode dập xung ngược.

---

## 1.4. PHÂN TÍCH BỐ TRÍ PHẦN CỨNG

Xuất phát từ 4 tiêu chí tổ chức phần cứng vừa xác lập ở **Mục 1.3.3**, ta tiến hành khảo sát tài nguyên vật lý của bo mạch thực hành **STM32 F4VE (`STM32F407VET6`)**, thiết lập sơ đồ phân bổ chân không xung đột, và tính toán chi tiết từng tầng mạch điện tử (ngõ vào, ngõ ra LED, tầng đệm công suất Buzzer).

### 1.4.1. Khảo sát tài nguyên phần cứng tích hợp trên bo mạch STM32 F4VE

Khác với bo *STM32F4-Discovery* (sử dụng chip VGT6 1 MB Flash và hàn 4 LED ở `PD12–PD15`), toàn bộ hệ thống thực hành của học phần được chuẩn hóa trên bo mạch **STM32 F4VE (`STM32F407VET6` Black Board)** theo đúng tài liệu sơ đồ chân [Phụ lục A – Đặc tả và sơ đồ chân Kit STM32 F4VE](13_Phan_Phu_Luc.md#phụ-lục-a-đặc-tả-và-sơ-đồ-chân-kit-stm32-f4ve-stm32f407vet6). Việc kiểm kê đầy đủ các linh kiện đã hàn cứng trên PCB (**Bảng 1.5**) giúp ta biết chính xác tài nguyên nào có thể **tận dụng ngay** và chân nào **phải tránh xung đột**.

*Bảng 1.5: Danh mục tài nguyên và linh kiện hàn sẵn trên bo mạch STM32 F4VE (`STM32F407VET6`).*

| Phân hệ trên bo F4VE | Ký hiệu PCB | Chân STM32F407VET6 | Kiểu đấu nối & Mức tích cực | Tác động đến việc bố trí phần cứng |
| :--- | :---: | :---: | :--- | :--- |
| **User LED 1 & LED 2** | `D1`, `D3` | **`PA6`**, **`PA7`** | **Sink (Active-LOW):** Xuất `0` = Sáng, `1` = Tắt | **Tận dụng ngay** cho `alarmLed` và `incorrectCodeLed` ở Ch. 1. |
| **User Button 2 & 3** | `K0`, `K1` | **`PE4`**, **`PE3`** | **Active-LOW:** Nhấn nối xuống `GND` (bật Pull-up nội) | **Tận dụng ngay** cho 2 nút giải mã `aButton`, `bButton` ở Ch. 1. |
| **User Button 1** | `WK_UP` | **`PA0`** | **Active-HIGH:** Nhấn nối lên $3.3\text{ V}$ (cần Pull-down) | Dự phòng làm nút mở khóa quản trị (Bài tập 1.3) & đánh thức Standby. |
| **Serial Header 4 chân** | `J6` | **`PA9`** (TX), **`PA10`** (RX) | `USART1` (`5V`, `GND`, `RX`, `TX`) | Giữ nguyên để cắm thẳng USB-UART cho PC Console ở Ch. 2. |
| **Khe thẻ MicroSD** | `U5` | **`PC8–PC12`**, **`PD2`** | Giao diện **SDIO 4-bit** (`DAT0..3, CLK, CMD`) | Giữ nguyên cho FatFS ở Ch. 9; **cấm gán cho nút nhấn/Relay**. |
| **SPI Flash 2 MB** | `U3` (`W25Q16JV`) | **`PB0`** (/CS), **`PB3–PB5`** | `SPI1` Remap | **Cấm dùng `PB0` làm chân điều khiển/CS cho ngoại vi khác!** |
| **Header nRF24L01** | `JP2` | `PB6` (CE), `PB7` (CSN), `PB8`, `PB3–PB5` | Dùng chung SPI1 với Flash | Khi không cắm nRF24L01, `PB6/PB7` dùng làm `I2C1` (Ch. 6). |
| **RTC & Pin CMOS** | Khay pin + Thạch anh | `PC14`, `PC15`, `VBAT` | Thạch anh LSE $32.768\text{ kHz}$ + Pin CR1220 | Sẵn sàng cho đồng hồ thời gian thực RTC ở Ch. 4. |
| **Jumper cấu hình Boot** | `BT0`, `BT1` | `BOOT0`, **`PB2`** | Kéo xuống GND để khởi động từ Flash nội | **Cấm sử dụng `PB2` cho ngoại vi ngoài.** |
| **Ổn áp nguồn 3.3V** | `AMS1117-3.3` | Đường `3V3` trên `J2`/`J3` | Đầu vào $4.6\text{ V} \div 15\text{ V}$, ngõ ra $3.3\text{ V} / 1\text{ A}$ | **Cảnh báo:** Đường `+5V` nối thẳng cổng USB không có diode bảo vệ! |

---

### 1.4.2. Tổ chức phân bổ chân không xung đột cho bài toán Smart Home trên kit F4VE

Đối chiếu trực tiếp **8 yêu cầu tín hiệu** của bài toán Chương 1 (**Bảng 1.4**) với **tài nguyên vật lý** của bo mạch STM32 F4VE (**Bảng 1.5**) và **quy hoạch tổng thể 12 chương** (**Bảng 1.3**), ta thiết lập phương án phân bổ chân tối ưu trong **Bảng 1.6**. Mọi lựa chọn chân đều có cơ sở kỹ thuật rõ ràng về vị trí Header (`J2`/`J3`), cấu trúc Port và khả năng tái sử dụng về sau.

*Bảng 1.6: Bảng tổ chức phân bổ chân hệ thống Smart Home (Phiên bản 1) trên kit STM32 F4VE kèm cơ sở lựa chọn.*

| Biến phần mềm | Thiết bị phần cứng | Chân MCU | Vị trí trên Kit F4VE | Cấu hình GPIO & Cực tính | Cơ sở kỹ thuật của việc bố trí chân |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `gasDetector` | Cảm biến khí gas (hoặc công tắc giả lập) | **`PE2`** | Header `J2` (chân 11) | `Input`, Pull-down (**Active-HIGH**) | Nằm liền kề `PE3–PE5` trên cùng Header `J2` và cổng `GPIOE`, cho phép đọc gộp bằng 1 lệnh `GPIOE->IDR`. |
| `overTempDetector` | Cảm biến quá nhiệt (hoặc công tắc giả lập) | **`PE5`** | Header `J2` (chân 14) | `Input`, Pull-down (**Active-HIGH**) | Nằm ngay sát cụm `PE2–PE4` trên `J2`, tách xa cụm `ADC1` (`PC0–PC3`) và cụm `Keypad` (`PE7–PE14`). |
| `aButton` | Nút nhấn giải mã A (`K0`) | **`PE4`** | **Nút `K0` hàn sẵn** (`J2-13`) | `Input`, Pull-up nội (**Active-LOW**) | Tận dụng nút nhấn hàn sẵn trên PCB, không cần cắm dây rời; nằm cùng cổng `GPIOE`. |
| `bButton` | Nút nhấn giải mã B (`K1`) | **`PE3`** | **Nút `K1` hàn sẵn** (`J2-12`) | `Input`, Pull-up nội (**Active-LOW**) | Tận dụng nút nhấn hàn sẵn cạnh `K0`; tối ưu thao tác nhấn đồng thời 2 ngón tay để giải mã. |
| `alarmLed` | Đèn báo động chính (`LED D1`) | **`PA6`** | **LED `D1` hàn sẵn** (`J2-29`) | `Output Push-Pull` (**Active-LOW**) | Tận dụng LED Sink hàn sẵn trên bo, tránh xung đột `SPI1` (bo không dùng `PA6/PA7` cho Flash). |
| `incorrectCodeLed` | Đèn báo sai mật mã (`LED D3`) | **`PA7`** | **LED `D3` hàn sẵn** (`J2-30`) | `Output Push-Pull` (**Active-LOW**) | Tận dụng LED Sink thứ 2 nằm cạnh `D1`, thuận tiện quan sát đồng thời hai trạng thái cảnh báo. |
| `systemBlockedLed` | Đèn báo khóa hệ thống (LED ngoài) | **`PD12`** | Header `J3` (chân 43) | `Output Push-Pull` (**Active-HIGH**) | Dùng để sinh viên thực hành đấu LED ngoài chế độ Source; sang Ch. 8 nâng cấp thẳng thành `TIM4_CH1` PWM. |
| `alarmBuzzer` | Còi báo động Piezo 5V (qua mạch đệm NPN) | **`PE6`** | Header `J2` (chân 15) | `Output Push-Pull` (**Active-HIGH**) | Chân tự do ngay cuối cụm `PE2–PE6` trên `J2`, không dính FSMC/Timer/Bus truyền thông của các chương sau. |

> [!TIP]
> **Góc nhìn tổ chức PCB thực tế:** Toàn bộ cụm tín hiệu Chương 1 gồm 2 cảm biến (`PE2`, `PE5`), 2 nút nhấn (`PE3`, `PE4`) và 1 ngõ ra còi (`PE6`) đều tập trung gọn trong dải 5 chân liên tiếp `J2-11` $\div$ `J2-15` (cùng nguồn `3V3`/`GND` ngay tại `J2-5..10`), giúp sinh viên đi dây breadboard cực kỳ ngắn gọn, dễ kiểm tra lỗi và hoàn toàn để trống dải `J2-17..20` (`PC0–PC3`) cho cụm cảm biến Analog Chương 3.

---

### 1.4.3. Thiết kế mạch ghép nối tầng ngõ vào số (Active-LOW và Active-HIGH)

Sau khi đã chốt vị trí chân ở **Bảng 1.6**, ta tiến hành phân tích sơ đồ điện tử chi tiết cho từng loại tín hiệu. Trên kit STM32 F4VE, tầng ngõ vào số đồng thời sử dụng hai cấu hình kinh điển (**Hình 1.4**):

1. **Mạch nút nhấn tích cực mức thấp (*Active-LOW*) cho `K0` (`PE4`) và `K1` (`PE3`) có sẵn trên bo:**
   Hai nút `K0` và `K1` trên bo F4VE có một cực nối trực tiếp xuống mass (`GND`), cực còn lại nối vào chân vi điều khiển. Do đó, phần mềm bắt buộc kích hoạt **điện trở kéo lên nội (`GPIO_PULLUP`, $R_{PU} \approx 40\text{ k}\Omega$)** trong thanh ghi `GPIOE->PUPDR`. Khi nút hở, điện áp trên chân giữ ổn định ở $3.3\text{ V}$ (logic `1`); khi người dùng nhấn nút, chân bị kéo xuống $0\text{ V}$ (logic `0`) với dòng tiêu thụ cực nhỏ $I = 3.3\text{ V} / 40\text{ k}\Omega \approx 82.5\ \mu\text{A}$.
2. **Mạch cảm biến số tích cực mức cao (*Active-HIGH*) cho `PE2` (Gas) và `PE5` (Quá nhiệt):**
   Sử dụng điện trở kéo xuống ngoài $R_{PD} = 10\text{ k}\Omega$ (hoặc bật `GPIO_PULLDOWN` nội) mắc giữa chân tín hiệu và `GND`. Khi cảm biến/công tắc hở, điện trở $R_{PD}$ giữ mức $0\text{ V}$ chống nhiễu trôi nổi; khi cảm biến tác động, tín hiệu $3.3\text{ V}$ đưa thẳng vào chân `PE2`/`PE5` tạo mức logic `1` với dòng rò qua trở kéo xuống chỉ $I_{PD} = 3.3\text{ V} / 10\text{ k}\Omega = 0.33\text{ mA}$.

<div align="center">

![Sơ đồ nguyên lý hai cấu hình ngõ vào số Active-LOW và Active-HIGH trên kit STM32 F4VE](assets/ch01/fig_01_04_input_active_low_high.png)

*Hình 1.4: Sơ đồ nguyên lý hai cấu hình ngõ vào số Active-LOW (a) và Active-HIGH (b) trên kit STM32 F4VE.*

</div>

---

### 1.4.4. Thiết kế mạch ngõ ra LED (Sink vs. Source) và tầng đệm công suất Buzzer

Khi ghép nối các tải ngõ ra, kỹ sư phải luôn kiểm soát giới hạn dòng điện an toàn của vi điều khiển STM32F407VET6: tối đa **$\pm 25\text{ mA}$ trên mỗi chân GPIO** và không quá **$120\text{ mA}$ trên toàn bộ các chân nguồn $V_{DD}/V_{SS}$**.

#### a) Mạch ngõ ra LED: Chế độ Sink (on-board) và chế độ Source (mở rộng)

Trên bo mạch hệ thống, hai đèn LED hàn sẵn và đèn LED mở rộng sử dụng hai phương thức lái dòng đối lập nhau (**Hình 1.5**):
- **Chế độ hút dòng (*Current Sink — Active-LOW*)** áp dụng cho hai đèn LED `D1` (`PA6`) và `D3` (`PA7`) hàn sẵn trên bo STM32 F4VE: cực Anode nối lên nguồn $+3.3\text{ V}$ qua điện trở hạn dòng, cực Cathode nối về chân MCU. Khi chân xuất mức `0` (`GPIO_PIN_RESET`), transistor NMOS bên trong dẫn kéo chân về $0\text{ V}$, dòng điện chảy từ nguồn $3.3\text{ V}$ qua LED đi vào chân MCU làm đèn sáng. Chế độ *Sink* thường được ưa chuộng trên PCB công nghiệp vì transistor NMOS có nội trở dẫn $R_{DS(on)}$ nhỏ hơn PMOS, chịu dòng tốt hơn và giảm sụt áp.
- **Chế độ cấp dòng (*Current Source — Active-HIGH*)** áp dụng cho LED báo khóa hệ thống ngoài trên chân `PD12` (Header `J3` chân 43): chân MCU nối qua điện trở hạn dòng $R_{LED}$ vào cực Anode LED, cực Cathode nối `GND`. Khi xuất mức `1`, đèn sáng.

<div align="center">

![So sánh nguyên lý lái LED chế độ Sink Active-LOW và Source Active-HIGH](assets/ch01/fig_01_05_led_sink_source.png)

*Hình 1.5: So sánh nguyên lý lái LED chế độ Sink Active-LOW (a) và Source Active-HIGH (b).*

</div>

**Công thức tính điện trở hạn dòng cho LED:**

$$R_{LED} = \frac{V_{DD} - V_F - V_{drop}}{I_F} \tag{1.2}$$

Trong đó: $V_{DD} = 3.3\text{ V}$ là điện áp nguồn logic; $V_F$ là điện áp rơi thuận của LED (đỏ $\approx 1.8 \div 2.0\text{ V}$, xanh lá $\approx 2.1 \div 2.2\text{ V}$, xanh dương/trắng $\approx 3.0\text{ V}$); $V_{drop} \approx 0.1\text{ V}$ là điện áp rơi trên transistor nội của chân GPIO; $I_F$ là dòng điện làm việc mong muốn (nên chọn $3 \div 6\text{ mA}$ để vừa sáng rõ vừa bảo vệ chân MCU).

> **Ví dụ tính toán 1.1:** *Tính giá trị điện trở hạn dòng cho đèn LED màu xanh lá ($V_F = 2.1\text{ V}$) gắn ngoài vào chân `PD12` của kit STM32 F4VE, yêu cầu dòng điện làm việc $I_F = 4\text{ mA}$.*  
> **Lời giải:** Áp dụng công thức `(1.2)` (bỏ qua $V_{drop}$ nhỏ):
> $$R_{LED} = \frac{3.3\text{ V} - 2.1\text{ V}}{0.004\text{ A}} = 300\ \Omega$$
> Chọn giá trị điện trở chuẩn theo dãy E12 là **$R_{LED} = 330\ \Omega$** (công suất $0.25\text{ W}$). Khi đó dòng điện thực tế qua LED là $I_{thực} = \frac{1.2}{330} \approx 3.64\text{ mA} \ll 25\text{ mA}$ (đảm bảo an toàn tuyệt đối cho chân `PD12`).

#### b) Mạch đệm công suất Transistor NPN và Diode dập xung lái còi Buzzer

Như đã chỉ ra trong bảng đặc tả **Bảng 1.4**, còi báo động Piezo Buzzer tích cực ($5\text{ V}$) tiêu thụ dòng khoảng $30 \div 50\text{ mA}$, vượt quá giới hạn dòng liên tục an toàn của chân GPIO STM32 ($25\text{ mA}$), đồng thời có thành phần cuộn cảm gây gai áp ngược khi ngắt. Do đó, bắt buộc bố trí **mạch đệm công tắc Transistor NPN (`2N2222` hoặc `C1815`)** kèm **Diode dập xung ngược (`1N4007` / `1N4148`)** mắc song song ngược cực tính với còi trên chân `PE6` (**Hình 1.6**).

<div align="center">

![Mạch đệm công suất Transistor NPN chế độ khóa bão hòa điều khiển còi Buzzer trên chân PE6](assets/ch01/fig_01_06_buzzer_npn_driver.png)

*Hình 1.6: Mạch đệm công suất Transistor NPN chế độ khóa bão hòa điều khiển còi Buzzer trên chân `PE6`.*

</div>

Để Transistor mở hoàn toàn ở **chế độ bão hòa (*Saturation*)** ($V_{CE(sat)} \approx 0.2\text{ V}$, tổn hao nhiệt tối thiểu), dòng kích cực nền $I_B$ phải thỏa mãn điều kiện quá kích (hệ số an toàn $k = 5 \div 10$):

$$I_B \ge k \cdot \frac{I_{C,\max}}{\beta_{min}} \implies R_B = \frac{V_{OH} - V_{BE(sat)}}{I_B} \tag{1.3}$$

> **Ví dụ tính toán 1.2:** *Tính điện trở cực Base $R_B$ cho Transistor `2N2222` ($\beta_{min} = 100$, $V_{BE(sat)} = 0.7\text{ V}$) lái còi Buzzer có dòng $I_C = 40\text{ mA}$ từ chân `PE6` ($V_{OH} = 3.3\text{ V}$).*  
> **Lời giải:** Chọn hệ số quá kích bão hòa $k = 6$:
> $$I_B \ge 6 \times \frac{40\text{ mA}}{100} = 2.4\text{ mA} \implies R_B \le \frac{3.3\text{ V} - 0.7\text{ V}}{2.4\text{ mA}} \approx 1.08\text{ k}\Omega$$
> Chọn điện trở chuẩn **$R_B = 1\text{ k}\Omega$**. Khi đó $I_B = 2.6\text{ mA}$ (rất nhẹ đối với chân `PE6`) và Transistor mở bão hòa hoàn toàn.

---

### 1.4.5. Nguyên tắc bố trí dây dẫn và quy tắc an toàn phần cứng trên bo STM32 F4VE

Khi lắp ráp mạch thí nghiệm trên bo **STM32 F4VE (`STM32F407VET6`)**, sinh viên phải tuân thủ nghiêm ngặt 4 quy tắc an toàn sau:
1. **Quy tắc cấp nguồn `+5V` (Cảnh báo đặc thù của bo F4VE):** Các chân `+5V` trên Header `J2` (chân 1–4) và `J6` (chân 1) **nối thẳng trực tiếp** tới chân `+5V` của cổng Mini-USB (`J4`) mà không có diode chống dòng ngược. **Tuyệt đối không cấp nguồn $+5\text{ V}$ ngoài đồng thời với việc cắm cáp USB vào máy tính**, tránh gây chập hỏng cổng USB máy tính.
2. **Tránh tuyệt đối các chân đã dùng cho thiết bị hàn sẵn:** Không gán ngoại vi ngoài vào `PB0` (`/CS` Flash W25Q16JV), `PB2` (Jumper `BOOT1`), `PA13/PA14` (nạp gỡ lỗi SWD), và dành nguyên cụm `PC8–PC12, PD2` cho khe thẻ nhớ MicroSD `U5`.
3. **Bố trí tách biệt tín hiệu số – tương tự – công suất:** Gom 4 kênh cảm biến Analog vào cụm `PC0–PC3` ngay sát chân `VR-/VR+` trên Header `J2` để rút ngắn dây dẫn tín hiệu nhỏ; đưa các tải công suất (còi, Relay động cơ) về phía đối diện và nối chung một điểm Mass (*Star Grounding*).
4. **Quy tắc mức điện áp $3.3\text{ V}$:** Luôn kiểm tra điện áp ngõ ra của module cảm biến bằng đồng hồ VOM trước khi cắm vào Header `J2`/`J3`; mọi tín hiệu $> 3.3\text{ V}$ đưa vào chân không có ký hiệu `FT` đều bắt buộc phải qua cầu phân áp.

---

## 1.5. HIỆN THỰC HÓA PHẦN MỀM HỆ THỐNG BÁO ĐỘNG SMART HOME (CODE 1.1 – 1.5)

Phần mềm hệ thống Smart Home phiên bản 1 được xây dựng tuần tự qua 5 bước nâng cấp (*Listings 1.1 $\div$ 1.5* theo giáo trình ARM Education), đã hiệu chỉnh **100% đúng chân và đúng cực tính Active-LOW của kit STM32 F4VE**. Để mã nguồn dễ đọc và dễ bảo trì, ta chuẩn hóa các macro trừu tượng hóa cực tính ngay đầu chương trình:

```c
/* Trừu tượng hóa cực tính phần cứng trên kit STM32 F4VE (STM32F407VET6) */
#define GAS_DETECTED()      (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_2) == GPIO_PIN_SET)   // Active-HIGH
#define OVERTEMP_DETECTED() (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_5) == GPIO_PIN_SET)   // Active-HIGH
#define BTN_A_PRESSED()     (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) // K0 Active-LOW
#define BTN_B_PRESSED()     (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) // K1 Active-LOW

#define ALARM_LED_ON()      HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET)    // D1 Sink (0=Sáng)
#define ALARM_LED_OFF()     HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET)      // D1 Sink (1=Tắt)
#define WRONG_LED_ON()      HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET)    // D3 Sink (0=Sáng)
#define WRONG_LED_OFF()     HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET)      // D3 Sink (1=Tắt)
#define BLOCKED_LED_ON()    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_SET)     // LED ngoài (1=Sáng)
#define BLOCKED_LED_OFF()   HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_RESET)
#define BUZZER_SET(en)      HAL_GPIO_WritePin(GPIOE, GPIO_PIN_6, (en) ? GPIO_PIN_SET : GPIO_PIN_RESET)
```

### 1.5.1. Ví dụ 1.1 & 1.2: Giám sát cảm biến Gas và Quá nhiệt (Listings 1.1 – 1.2)
Ở bước đầu tiên, vi điều khiển khởi tạo xung nhịp $168\text{ MHz}$, cấp xung clock bus AHB1 cho `GPIOA`, `GPIOD`, `GPIOE` và liên tục đọc trạng thái cảm biến khí gas (`PE2`) hoặc quá nhiệt (`PE5`) trong vòng lặp chính (*Superloop*). Khi một trong hai điều kiện nguy hiểm xuất hiện (toán tử logic OR `||`), LED báo động `D1` (`PA6`) lập tức sáng.

```c
#include "main.h"

static void SmartHome_GPIO_Init(void)
{
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOD_CLK_ENABLE();
    __HAL_RCC_GPIOE_CLK_ENABLE();

    GPIO_InitTypeDef gpio = {0};

    /* 1. LED on-board PA6 (D1), PA7 (D3) — Active-LOW: khởi tạo ở mức HIGH (Tắt) */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET);
    gpio.Pin   = GPIO_PIN_6 | GPIO_PIN_7;
    gpio.Mode  = GPIO_MODE_OUTPUT_PP;
    gpio.Pull  = GPIO_NOPULL;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &gpio);

    /* 2. LED khóa hệ thống PD12 & Còi Buzzer PE6 — Active-HIGH: khởi tạo LOW (Tắt) */
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_RESET);
    gpio.Pin = GPIO_PIN_12;
    HAL_GPIO_Init(GPIOD, &gpio);

    HAL_GPIO_WritePin(GPIOE, GPIO_PIN_6, GPIO_PIN_RESET);
    gpio.Pin = GPIO_PIN_6;
    HAL_GPIO_Init(GPIOE, &gpio);

    /* 3. Cảm biến Gas (PE2) & Quá nhiệt (PE5) — Input Pull-down (Active-HIGH) */
    gpio.Pin  = GPIO_PIN_2 | GPIO_PIN_5;
    gpio.Mode = GPIO_MODE_INPUT;
    gpio.Pull = GPIO_PULLDOWN;
    HAL_GPIO_Init(GPIOE, &gpio);

    /* 4. Nút nhấn on-board K0 (PE4) & K1 (PE3) — Input Pull-up (Active-LOW) */
    gpio.Pin  = GPIO_PIN_3 | GPIO_PIN_4;
    gpio.Mode = GPIO_MODE_INPUT;
    gpio.Pull = GPIO_PULLUP;
    HAL_GPIO_Init(GPIOE, &gpio);
}

/* Logic cốt lõi Ví dụ 1.2: Báo động khi có Gas HOẶC Quá nhiệt */
void Example_1_2_Loop(void)
{
    if (GAS_DETECTED() || OVERTEMP_DETECTED()) {
        ALARM_LED_ON();
    } else {
        ALARM_LED_OFF();
    }
}
```

### 1.5.2. Ví dụ 1.3, 1.4 & 1.5: Chốt báo động, giải mã tổ hợp K0+K1 và khóa cứng hệ thống (Listings 1.3 – 1.5)
Trong thực tế an toàn cháy nổ, nếu khí gas chỉ rò rỉ thoáng qua rồi tan bớt mà báo động tự tắt thì chủ nhà sẽ bỏ sót sự cố. Do đó:
- **Chốt trạng thái (*Latching Alarm*, Code 1.3):** Sử dụng biến trạng thái `alarmState` giữ báo động duy trì liên tục sau khi kích hoạt.
- **Giải mã tổ hợp nút nhấn (Code 1.4):** Để tắt báo động, người dùng phải nhấn đồng thời cả hai nút `K0` (`PE4`) và `K1` (`PE3`). Nếu chỉ nhấn một nút, đèn `D3` (`PA7`) bật sáng báo nhập sai mã.
- **Khóa cứng chống dò mã (Code 1.5):** Bộ đếm `incorrectCodeCount` theo dõi số lần nhập sai; nếu đạt 5 lần, hệ thống bật trạng thái `systemBlocked`, sáng đèn `PD12`, kích hoạt còi `PE6` và vô hiệu hóa nút mở khóa.

```c
void SmartHome_V1_Run(void)
{
    uint8_t alarmState = 0;
    uint8_t incorrectCodeCount = 0;
    uint8_t systemBlocked = 0;

    while (1)
    {
        /* Trạng thái khóa cứng an toàn (Code 1.5) */
        if (systemBlocked) {
            ALARM_LED_ON();
            BLOCKED_LED_ON();
            BUZZER_SET(1);
            continue;
        }

        /* 1. Giám sát cảm biến & chốt báo động (Code 1.3) */
        if (GAS_DETECTED() || OVERTEMP_DETECTED()) {
            alarmState = 1;
        }

        /* 2. Xử lý khi hệ thống đang báo động (Code 1.4 & 1.5) */
        if (alarmState) {
            ALARM_LED_ON();
            uint8_t btnA = BTN_A_PRESSED();
            uint8_t btnB = BTN_B_PRESSED();

            if (btnA && btnB) {                // Đúng tổ hợp K0 + K1 -> Giải trừ
                alarmState = 0;
                incorrectCodeCount = 0;
                ALARM_LED_OFF();
                WRONG_LED_OFF();
                BUZZER_SET(0);
            } else if (btnA || btnB) {         // Nhập sai tổ hợp
                HAL_Delay(250);                // Chống rung tạm thời (sẽ thay bằng Non-blocking ở Ch. 3)
                WRONG_LED_ON();
                if (++incorrectCodeCount >= 5) {
                    systemBlocked = 1;         // Sai 5 lần -> Khóa cứng hệ thống
                }
            }
        }
    }
}
```

### 1.5.3. Tối ưu hóa truy cập thanh ghi trực tiếp (`IDR` và `BSRR`)
Trong các ứng dụng thời gian thực cần độ trễ phản hồi cỡ vài chục nano-giây, thay vì gọi nhiều hàm `HAL_GPIO_ReadPin()`/`HAL_GPIO_WritePin()` liên tiếp (tiêu tốn $\approx 500 \div 850\text{ ns}$), lập trình viên có thể đọc toàn bộ 16 chân `GPIOE` chỉ trong **1 chu kỳ bus** qua thanh ghi `GPIOE->IDR` và điều khiển LED `D1` (`PA6`, Active-LOW) bằng thao tác nguyên tử trên `GPIOA->BSRR`:

```c
#define MASK_HAZARD_PE  ((1U << 2) | (1U << 5))  /* PE2 (Gas) hoặc PE5 (Quá nhiệt) */

/* Đọc đồng thời trong 1 chu kỳ xung nhịp & xuất nguyên tử qua BSRR (~70 ns @ 168 MHz) */
if ((GPIOE->IDR & MASK_HAZARD_PE) != 0U) {
    GPIOA->BSRR = (uint32_t)GPIO_PIN_6 << 16;    /* RESET PA6 về 0 -> Sáng LED D1 (Active-LOW) */
} else {
    GPIOA->BSRR = GPIO_PIN_6;                    /* SET PA6 lên 1   -> Tắt LED D1 */
}
```

---

## 1.6. PHÂN TÍCH CHUYÊN SÂU ("UNDER THE HOOD") VÀ NGHIÊN CỨU TÌNH HUỐNG (CASE STUDY)

### 1.6.1. Phân tích kiến trúc lõi (*Under the Hood*): Tập lệnh Thumb-2 và Bộ tăng tốc Flash ART Accelerator
Lõi ARM Cortex-M4 sử dụng kiến trúc tập lệnh **Thumb-2** kết hợp linh hoạt giữa các lệnh 16-bit (tối ưu mật độ mã nhớ) và lệnh 32-bit (đạt hiệu năng xử lý mạnh như tập lệnh ARM cổ điển). Nhờ đó, mã máy biên dịch cho STM32F407VET6 tiết kiệm hơn $30\%$ dung lượng Flash so với mã 32-bit thuần túy — đặc biệt có ý nghĩa với dung lượng Flash $512\text{ KB}$ của phiên bản VET6.

Bên cạnh đó, bộ nhớ Flash NOR nội chỉ có thời gian truy xuất vật lý tương đương tần số khoảng $30\text{ MHz}$. Khi CPU chạy ở $168\text{ MHz}$, bộ điều khiển bộ nhớ buộc phải chèn **5 chu kỳ chờ (*5 Wait States*)** cho mỗi lần đọc lệnh, khiến hiệu năng thực bị tụt giảm gần một nửa nếu đọc trực tiếp. Để giải quyết nút cổ chai này, STMicroelectronics tích hợp bộ tăng tốc **ART Accelerator (*Adaptive Real-Time Memory Accelerator*)** với bus đọc Flash siêu rộng **128-bit** (nạp cùng lúc 4 đến 8 lệnh Thumb-2), kết hợp bộ đệm nạp trước (*Prefetch Queue*), **64 dòng Instruction Cache** (128-bit/dòng) và **8 dòng Data Cache**. Nhờ ART Accelerator, STM32F407VET6 đạt hiệu năng thực thi tương đương **0 Wait States** ($210\text{ DMIPS}$) ngay ở $168\text{ MHz}$.

### 1.6.2. Nghiên cứu tình huống thực tế (*Case Study*): Hệ thống Khóa cửa Thông minh Công nghiệp (*Smart Door Locks*)
Các bộ khóa cửa điện tử thương mại (Yale, Samsung, Hafele) ứng dụng trực tiếp các nguyên lý nền tảng đã phân tích trong Chương 1:
- **Chốt trạng thái an toàn (*Fail-Safe / Fail-Secure*):** Trạng thái khóa được chốt cứng trong mạch điều khiển và bộ nhớ không bay hơi; cảm biến từ phát hiện cạy cửa hoạt động theo cơ chế *Latching Alarm* (Code 1.3) giữ còi hú kể cả khi kẻ gian đóng cửa lại.
- **Chống tấn công vét cạn (*Anti-Brute-Force Lockout*):** Tương tự cơ chế đếm lỗi của Code 1.5, sau 5 lần nhập sai mật mã liên tiếp, bộ khóa tự động đóng băng bàn phím từ 3 đến 5 phút và bật còi cảnh báo.
- **Nguồn dự phòng khẩn cấp:** Tích hợp mạch giám sát điện áp pin yếu và cổng tiếp nguồn ngoài $5\text{ V}/9\text{ V}$ có diode chống cắm ngược cực — tương phản rõ nét với lưu ý phần cứng không có diode bảo vệ nguồn trên bo thí nghiệm STM32 F4VE.

---

## 1.7. TÓM TẮT CHƯƠNG, CÂU HỎI ÔN TẬP VÀ BÀI TẬP THIẾT KẾ

### Tóm tắt trọng tâm chương
- STM32F407VET6 giao tiếp với mọi ngoại vi qua cơ chế **Memory-Mapped I/O** trên bus ma trận Multi-AHB, chạy cực đại ở $168\text{ MHz}$ với Flash $512\text{ KB}$, SRAM $192\text{ KB}$ và bộ tăng tốc **ART Accelerator**.
- Khi thiết kế trên kit **STM32 F4VE**, cần phân biệt rõ chế độ **Active-LOW (Sink)** của 2 LED on-board (`PA6`, `PA7`) và 2 nút nhấn (`PE3`, `PE4`), tránh xung đột với các chân hàn sẵn (`PB0`, `PB2`, `PC8–PC12, PD2`, `PA9/PA10`) và tuyệt đối không cấp đồng thời nguồn $+5\text{ V}$ ngoài khi đang cắm USB.
- Mọi tải dòng lớn hơn $20\text{ mA}$ (còi Buzzer, Relay) đều phải ghép nối qua tầng đệm Transistor bão hòa và Diode dập xung ngược.

### Câu hỏi ôn tập lý thuyết
1. Giải thích cơ chế *Memory-Mapped I/O* trên ARM Cortex-M4. Tại sao trước khi cấu hình chân `GPIOE` ta bắt buộc phải bật bit `GPIOEEN` trong thanh ghi `RCC->AHB1ENR`?
2. So sánh cấu trúc bên trong và ứng dụng của hai chế độ tầng ngõ ra *Output Push-Pull* và *Output Open-Drain*.
3. Giải thích vì sao ghi mức logic qua thanh ghi `GPIOx->BSRR` đảm bảo tính nguyên tử (*Atomic*), còn thao tác đọc-sửa-ghi trên `GPIOx->ODR` có thể gây lỗi khi hệ thống có ngắt?
4. Tại sao hai LED `D1` (`PA6`) và `D3` (`PA7`) trên bo STM32 F4VE sáng khi xuất mức `0` và tắt khi xuất mức `1`? Phân biệt chế độ *Sink* và *Source*.
5. Tại sao bo STM32 F4VE cảnh báo không được cấp đồng thời nguồn $+5\text{ V}$ vào Header `J2` và cắm cáp USB vào máy tính?

### Bài tập tính toán và thiết kế phần cứng
1. **Bài tập 1.1 (Tính toán xung nhịp RCC):** Giả sử một bo mạch STM32F407 sử dụng thạch anh ngoài $f_{HSE} = 25\text{ MHz}$ thay vì $8\text{ MHz}$ như trên kit F4VE. Hãy xác định bộ hệ số `PLLM`, `PLLN`, `PLLP` để vẫn đạt đúng $f_{SYSCLK} = 168\text{ MHz}$ và tính các tần số bus `HCLK`, `PCLK1`, `PCLK2`.
2. **Bài tập 1.2 (Thiết kế mạch LED & Transistor đệm):** Cần dùng chân `PE6` của kit STM32 F4VE điều khiển đồng thời một đèn LED đỏ chỉ thị ($V_F = 1.9\text{ V}$, $I_F = 5\text{ mA}$) và một còi báo động $12\text{ V} / 60\text{ mA}$ thông qua Transistor NPN `C1815` ($\beta_{min} = 120$, $V_{BE(sat)} = 0.7\text{ V}$). Vẽ sơ đồ mạch nguyên lý hoàn chỉnh (có Diode bảo vệ) và tính chọn trị số điện trở chuẩn $R_{LED}$ và $R_B$.
3. **Bài tập 1.3 (Phát triển mã nguồn trên kit F4VE):** Mở rộng chương trình Smart Home (Ví dụ 1.5) trên kit STM32 F4VE: sử dụng thêm nút nhấn `WK_UP` (`PA0`, Active-HIGH) có sẵn trên bo để cho phép quản trị viên nhấn giữ đồng thời `WK_UP` + `K0` + `K1` mở khóa hệ thống khi đang ở trạng thái `systemBlocked`.
