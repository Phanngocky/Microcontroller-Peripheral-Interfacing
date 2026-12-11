# CHƯƠNG 7: ĐIỀU KHIỂN ĐỘNG CƠ DC BẰNG RELAY VÀ CƠ CHẾ NGẮT THỜI GIAN THỰC TRÊN STM32F407
*(Biên soạn dựa trên Chapter 7: DC Motor Driving using Relays and Interrupts - Arm Education Textbook, hiệu chỉnh chuyên sâu cho STM32F407)*

---

## 7.1. MỤC TIÊU CỦA CHƯƠNG
- **Bối cảnh kiến thức:** Sinh viên đã biết cách điều khiển đóng ngắt tải điện tử cơ bản ở Chương 1; chương này nâng lên điều khiển tải cảm kháng công suất lớn (Động cơ DC đảo chiều) và làm chủ **Cơ chế ngắt ngoài EXTI kết hợp bộ điều khiển ngắt lồng nhau NVIC** trên vi điều khiển STM32F407.
- **Mục tiêu chi tiết:**
  1. **Lý thuyết Điện tử Công suất & Cảm kháng:** Nắm vững hiện tượng phóng điện áp cảm ứng ngược ($V = -L \frac{di}{dt}$) khi ngắt dòng qua cuộn hút Relay và cuộn dây động cơ DC. Thiết kế mạch bảo vệ dùng Diode dập xung (Flyback Diode) và cách ly quang qua Optocoupler PC817.
  2. **Lý thuyết Mạch Cầu Đảo Chiều Động cơ:** Thiết kế mạch cầu H sử dụng 2 Relay SPDT (Single Pole Double Throw), phân tích 4 trạng thái vận hành: Dừng phanh điện từ, Quay thuận (Mở cổng), Quay nghịch (Đóng cổng) và trạng thái dừng an toàn chống ngắn mạch.
  3. **Kiến trúc Ngắt NVIC trên Cortex-M4:** Hiểu rõ cơ chế phần cứng: Bảng vector ngắt (Vector Table), quy trình tự động cất/phục hồi ngữ cảnh 8 thanh ghi phần cứng (Hardware Stacking/Unstacking) trong 12 chu kỳ clock, phân cấp ưu tiên ngắt (Preemption Priority vs Sub-priority), và vai trò sống còn của từ khóa `volatile` trong C.
  4. **Ghép nối Ngoại vi & Cảm biến:**
     - Ghép nối cảm biến chuyển động hồng ngoại thụ động PIR (HC-SR501 trên chân `PC4`) kích hoạt ngắt ngoài `EXTI4`.
     - Ghép nối cảm biến phát hiện sự cố kẹt cửa / quá dòng động cơ (`PC5`) kích hoạt ngắt bảo vệ khẩn cấp ưu tiên cao nhất `EXTI9_5`.
  5. **Lập trình Hệ thống (Examples 7.1 – 7.4):** Hiện thực hóa chu trình đóng/dừng/mở cổng tự động thông minh bằng máy trạng thái FSM không chặn thời gian (Non-blocking timing).

---

## 7.2. CƠ SỞ LÝ THUYẾT CHUYÊN SÂU

### 7.2.1. Hiện Tượng Cảm Kháng và Mạch Bảo Vệ Tải Cuộn Dây (Inductive Kickback)
Cuộn hút của Relay và cuộn dây phần ứng của động cơ điện một chiều (DC Motor) là các phần tử tích lũy năng lượng dưới dạng từ trường theo định luật Faraday:

$$
\mathcal{E} = -L \frac{di}{dt}
$$

- Khi cấp điện: Dòng điện qua cuộn dây tăng dần đều theo thời gian, năng lượng từ trường tích lũy là $W = \frac{1}{2} L I^2$.
- Khi ngắt điện đột ngột: Dòng điện bị triệt tiêu tức thời ($dt \to 0 \implies \frac{di}{dt} \to -\infty$), cuộn cảm sinh ra một xung điện áp cảm ứng ngược cực tính (Back-EMF) có biên độ lên tới **hàng trăm đến hàng nghìn Volt**.
- Xung điện áp cao này phóng tia lửa điện phá hủy tiếp điểm cơ khí, đánh thủng mối nối bán dẫn của Transistor điều khiển và truyền xung gai nhiễu cao tần làm treo (Latch-up) vi điều khiển STM32F407.

#### Vai trò của Diode Dập Xung (Flyback / Freewheeling Diode):
- Mắc song song ngược cực tính với cuộn cảm (Cathode nối vào cực dương nguồn, Anode nối vào cực góp Collector của Transistor).
- Ở trạng thái bình thường: Diode bị phân cực ngược, không dẫn điện.
- Khi Transistor ngắt: Xung điện áp cảm ứng ngược làm Diode phân cực thuận, tạo thành một mạch vòng kín (Closed loop) xả năng lượng từ trường an toàn qua điện trở nội của cuộn dây:

$$
i(t) = I_0 e^{-\frac{R}{L} t}
$$

- Nhờ đó, điện áp trên cực Collector của Transistor được ghim an toàn ở mức:

$$
V_{C,\max} = V_{Supply} + V_{F,Diode} \approx V_{Supply} + 0.7\text{V}.
$$

#### Vai trò của Mạch Cách Ly Quang (Optocoupler PC817):
- Để ngăn chặn hoàn toàn xung nhiễu công nghiệp và sự chênh lệch thế đất giữa mạch số 3.3V và mạch công suất động cơ 12V / 24V, ta sử dụng bộ cách ly quang PC817:
  - Tầng phát: Diode hồng ngoại (V<sub>F</sub> ≈ 1.2V, I<sub>F</sub> ≈ 5 – 10mA).
  - Tầng thu: Phototransistor có điện áp cách ly lên tới V<sub>iso</sub> = 5000 V<sub>rms</sub>.
  - Không có bất kỳ kết nối dây dẫn điện trực tiếp nào giữa vi điều khiển và mạch động lực!

---

### 7.2.2. Mạch Cầu Đảo Chiều Động Cơ DC Bằng 2 Relay SPDT (Single Pole Double Throw)

<p align="center"><img src="assets/ch07/fig07_01_mach_cau_2_relay_va_diode_dap_xung.png" alt="Mạch cầu đảo chiều động cơ DC 12V bằng 2 Relay SPDT kèm Diode dập xung và bảng trạng thái" width="780"/></p>
<p align="center"><em>Hình 7.1: Kiến trúc mạch cầu đảo chiều động cơ DC 12V dùng 2 Relay SPDT có Diode 1N4007 dập xung ngược, bảng 4 trạng thái và quy tắc Dead-time an toàn.</em></p>

Mỗi rơ-le SPDT gồm 3 tiếp điểm: Thường đóng (NC - Normally Closed), Thường hở (NO - Normally Open), và Cực chung (COM - Common):
- Nối cực **NC** của cả 2 Relay về cực âm nguồn công suất (GND<sub>Motor</sub>).
- Nối cực **NO** của cả 2 Relay lên cực dương nguồn công suất (+V<sub>Motor</sub>).
- Nối 2 cực của động cơ DC vào 2 tiếp điểm **COM** của Relay 1 và Relay 2.

#### Bảng chân trị trạng thái điều khiển động cơ:

| Relay 1 (PC8) | Relay 2 (PC9) | Điện áp Cực 1 (COM<sub>1</sub>) | Điện áp Cực 2 (COM<sub>2</sub>) | Chênh lệch thế (V<sub>1</sub> - V<sub>2</sub>) | Trạng thái Động cơ |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **0 (OFF)** | **0 (OFF)** | GND | GND | 0V | **DỪNG (Phanh điện từ ngắn mạch)** |
| **1 (ON)** | **0 (OFF)** | +V | GND | +V | **QUAY THUẬN (MỞ CỔNG)** |
| **0 (OFF)** | **1 (ON)** | GND | +V | -V | **QUAY NGHỊCH (ĐÓNG CỔNG)** |
| **1 (ON)** | **1 (ON)** | +V | +V | 0V | **DỪNG (Phanh an toàn - KHÔNG BAO GIỜ CHẬP NGUỒN)** |

> [!TIP]
> Ưu điểm vượt trội của mạch cầu 2 Relay SPDT so với mạch cầu H dùng Transistor/MOSFET là: **Không bao giờ xảy ra hiện tượng chập nguồn (Shoot-through fault)** ngay cả khi cả 2 tín hiệu điều khiển cùng ở mức cao do lỗi phần mềm, vì khi đó cả 2 đầu động cơ đều nối lên +V, động cơ dừng phanh an toàn tuyệt đối!

---

### 7.2.3. Khối Điều Khiển Ngắt Lồng Nhau NVIC & Ngắt Ngoài EXTI Trên Cortex-M4

<p align="center"><img src="assets/ch07/fig07_02_co_che_ngat_long_nhau_nvic_exti.png" alt="Biểu đồ cắt ngắt lồng nhau NVIC Cortex-M4 giữa EXTI khẩn cấp Priority 0 và EXTI PIR Priority 2" width="780"/></p>
<p align="center"><em>Hình 7.2: Cơ chế cắt ngắt lồng nhau NVIC trên Cortex-M4 (ngắt khẩn cấp Priority 0 cắt ngang ngắt PIR Priority 2) và nguyên tắc viết hàm ISR an toàn.</em></p>

#### 1. Bộ điều khiển NVIC (Nested Vectored Interrupt Controller):
- Tích hợp sâu bên trong lõi ARM Cortex-M4, hỗ trợ tới 82 kênh ngắt có thể cấu hình được trên STM32F407.
- **Tự động lưu ngữ cảnh phần cứng (Hardware Stacking):** Khi một ngắt được chấp nhận, phần cứng NVIC tự động đẩy 8 thanh ghi thiết yếu (R0 – R3, R12, LR, PC, xPSR) vào ngăn xếp (Stack) chỉ trong đúng **12 chu kỳ xung nhịp** (71.4 ns ở 168MHz) mà không cần can thiệp bằng phần mềm.
- **Kỹ thuật Tail-Chaining:** Khi một ngắt mới đến đúng lúc ngắt cũ vừa kết thúc, NVIC không phục hồi rồi cất lại ngữ cảnh mà nhảy trực tiếp sang ngắt mới, giảm độ trễ ngắt kế tiếp xuống chỉ còn **6 chu kỳ clock**!

#### 2. Phân cấp mức độ ưu tiên ngắt (Preemption Priority vs Sub-priority):
Trên STM32F407, thanh ghi ưu tiên ngắt sử dụng 4 bit để phân loại (16 mức độ ưu tiên):
- **Ưu tiên cắt ngắt (Preemption Priority):** Một ngắt có mức ưu tiên số nhỏ hơn (ưu tiên cao hơn) ĐƯỢC PHÉP cắt ngang ngắt có mức ưu tiên số lớn hơn đang thực thi.
- **Ưu tiên phụ (Sub-priority):** Khi có hai ngắt cùng mức Preemption xuất hiện đồng thời, ngắt nào có Sub-priority nhỏ hơn sẽ được CPU phục vụ trước; tuy nhiên ngắt này KHÔNG ĐƯỢC PHÉP cắt ngang ngắt kia nếu ngắt kia đã bắt đầu chạy.

```
Ví dụ cấu hình hệ thống:
- EXTI line[9:5] (Sự cố kẹt cửa khẩn cấp): Preemption = 0 (ƯU TIÊN CAO NHẤT)
- EXTI line4 (Phát hiện người PIR):        Preemption = 2 (Ưu tiên thấp hơn)

Khi CPU đang xử lý ngắt PIR (Preemption = 2), nếu cảm biến kẹt cửa kích hoạt (Preemption = 0), 
NVIC lập tức CẮT NGANG ngắt PIR để dừng khẩn cấp động cơ trong vòng micro-giây!
```

#### 3. Bộ điều khiển ngắt ngoài EXTI (Extended Interrupts and Events Controller):
- STM32F407 có 23 đường ngắt ngoài độc lập.
- Đường `EXTI4` có thể ánh xạ vào chân `Pin 4` của bất kỳ cổng nào: `PA4, PB4, PC4, PD4, PE4` thông qua bộ ghép kênh `SYSCFG->EXTICR`.
- Hỗ trợ bắt sườn xung: Sườn lên (Rising), Sườn xuống (Falling), hoặc cả hai sườn (Both edges).

#### 4. Bản chất từ khóa `volatile` trong C:
Khi một biến được chia sẻ giữa chương trình phục vụ ngắt (ISR) và vòng lặp `while(1)` chính:

```c
volatile uint8_t motionDetectedFlag = 0;
```

- Nếu **KHÔNG CÓ** `volatile`: Trình biên dịch GCC khi bật cờ tối ưu hóa (`-O2` / `-O3`) sẽ thấy trong vòng lặp `while(1)` không có lệnh nào ghi vào biến này, nên nó tải biến vào thanh ghi CPU R4 một lần duy nhất và đọc mãi giá trị cũ từ thanh ghi R4. Dù ngắt có xảy ra và ghi vào biến trong RAM, vòng lặp chính cũng không bao giờ nhận biết được → **Chương trình bị treo vĩnh viễn!**
- Khi **CÓ** `volatile`: Ép trình biên dịch bắt buộc phải sinh lệnh truy xuất trực tiếp vào ô nhớ RAM mỗi khi đọc/ghi biến này.

---

### 7.2.4. Bản Đồ Thanh Ghi Cốt Lõi Khối SYSCFG, EXTI và NVIC (RM0090)

Trên STM32F407, 16 đường ngắt ngoài (`EXTI0` – `EXTI15`) được chia sẻ cho tất cả các cổng `GPIOA` – `GPIOI` theo nguyên tắc **chỉ số chân trùng nhau dùng chung một bộ ghép kênh (Multiplexer)** trong thanh ghi `SYSCFG_EXTICR`: ví dụ `PA3`, `PB3`, `PC3`, `PD3`, `PE3` cùng đi vào `EXTI3` nên tại một thời điểm **chỉ chọn được duy nhất một chân** cho mỗi chỉ số `0..15`.

| Thanh ghi | Trường bit trọng tâm | Quyền | Chức năng điều khiển & Lưu ý kỹ thuật |
| :--- | :--- | :---: | :--- |
| `RCC_APB2ENR` | `SYSCFGEN` (bit 14) | R/W | Bắt buộc bật clock cho khối `SYSCFG` trước khi ánh xạ chân GPIO sang `EXTI`. |
| `SYSCFG_EXTICR1..4` | `EXTIx[3:0]` (4 bit mỗi line) | R/W | Chọn cổng nguồn cho từng line ngắt (`0000`: Port A, `0001`: Port B, `0010`: Port C, `0011`: Port D, `0100`: Port E). |
| `EXTI_IMR` | `MR0..MR22` | R/W | Mặt nạ cho phép ngắt (*Interrupt Mask Register*): ghi `1` để cho phép đường ngắt gửi yêu cầu tới NVIC. |
| `EXTI_RTSR` / `FTSR` | `TR0..TR22` | R/W | Chọn kích hoạt theo cạnh lên (*Rising*), cạnh xuống (*Falling*) hoặc đồng thời cả hai cạnh. |
| `EXTI_PR` | `PR0..PR22` (*Pending Register*) | R/W1C | Cờ báo ngắt đang chờ. **Cơ chế đặc biệt:** phải **ghi mức `1`** vào bit tương ứng để xóa cờ (nếu quên xóa, CPU sẽ bị kẹt vĩnh viễn trong vòng lặp ngắt vô tận). |
| `NVIC->ISER[0..2]` | Bit kích hoạt từng IRQ | R/W | Bật vector ngắt tương ứng trong lõi Cortex-M4 (`EXTI0..4` có vector riêng; `EXTI5..9` dùng chung `EXTI9_5_IRQn`; `EXTI10..15` dùng chung `EXTI15_10_IRQn`). |
| `NVIC->IP[0..81]` | 4 bit cao `[7:4]` (16 mức ưu tiên) | R/W | Quy định thứ tự ưu tiên ngắt (**số càng nhỏ ưu tiên càng cao**, `0` là cao nhất, `15` là thấp nhất). |

### 7.2.5. Cơ Chế Tối Ưu Độ Trễ Ngắt Của Cortex-M4 (Tail-Chaining & Late-Arriving)

Khác với các vi điều khiển 8-bit phải lưu thanh ghi bằng phần mềm, bộ điều khiển **NVIC** của ARM Cortex-M4 phần cứng hóa toàn bộ quy trình chuyển ngữ cảnh:
1. **Cất ngữ cảnh phần cứng (Hardware Stacking — 12 chu kỳ):** Khi ngắt xảy ra, NVIC tự động đẩy 8 thanh ghi (`R0–R3`, `R12`, `LR`, `PC`, `xPSR`) vào ngăn xếp song song với việc nạp địa chỉ ISR từ bảng Vector, giúp độ trễ chỉ khoảng `12 × 5.95 ns ≈ 71.4 ns`.
2. **Nối đuôi ngắt (Tail-Chaining — 6 chu kỳ):** Nếu một ngắt thứ hai đang chờ ngay lúc ngắt thứ nhất kết thúc, NVIC bỏ qua hoàn toàn bước khôi phục rồi cất lại thanh ghi, nhảy thẳng sang ISR thứ hai chỉ tốn **6 chu kỳ (~35.7 ns)** thay vì 24 chu kỳ.
3. **Ngắt đến muộn ưu tiên cao hơn (Late-Arriving):** Nếu đang trong quá trình Stacking cho ngắt ưu tiên thấp (`USART`, Priority 2) mà ngắt dừng khẩn cấp (`EXTI`, Priority 0) đột ngột xuất hiện, NVIC lập tức đổi hướng nạp vector của ngắt khẩn cấp vào thực thi trước mà không làm lãng phí chu kỳ nào.

### 7.2.6. Ví Dụ Tính Toán Thiết Kế Tham Khảo

**Ví dụ tính toán 7.1 (Năng lượng cảm kháng & gai điện áp cuộn dây Relay):** *Cuộn dây Relay 5 V có điện cảm L = 120 mH, nội trở R<sub>coil</sub> = 70 Ω, dòng làm việc ổn định I<sub>0</sub> = 5 V / 70 Ω ≈ 71.4 mA. Tính năng lượng từ trường tích trữ trong cuộn dây, ước tính đỉnh xung điện áp ngược nếu Transistor ngắt dòng trong t<sub>off</sub> = 5 µs mà **không có** Diode dập xung, và tính hằng số thời gian xả dòng τ khi có lắp Diode `1N4007`.*

**Lời giải:**
- Năng lượng từ trường tích trữ trong lõi cuộn dây:

$$
W = \frac{1}{2} L I_0^2 = \frac{1}{2} \times 0.120 \times (0.0714)^2 \approx 3.06 \times 10^{-4}\text{ J} = 0.306\text{ mJ}
$$

- Khi thiếu Diode dập xung, sức điện động tự cảm xấp xỉ:

$$
\lvert \mathcal{E} \rvert \approx L \frac{\Delta I}{\Delta t} = 0.120 \times \frac{0.0714}{5 \times 10^{-6}} \approx 1{,}714\text{ V}
$$

Điện áp hàng nghìn Vôn này lập tức đánh thủng tiếp giáp C–E của Transistor (giới hạn V<sub>CEO</sub> ≈ 40–60 V) và gây nhiễu EMI làm treo vi điều khiển STM32.
- Khi mắc Diode `1N4007` song song ngược với cuộn dây, điện áp cực C bị kẹp an toàn ở `5 V + 0.7 V = 5.7 V`, và dòng điện xả êm qua vòng kín cuộn dây–Diode với hằng số thời gian:

$$
\tau = \frac{L}{R_{\text{coil}}} = \frac{0.120}{70} \approx 1.71\text{ ms}
$$

Sau khoảng `5τ ≈ 8.6 ms`, toàn bộ năng lượng cuộn cảm tiêu tán hết an toàn.

**Ví dụ phân tích 7.2 (Phân cấp ưu tiên NVIC tránh treo `HAL_Delay`):** *Nếu cấu hình `NVIC_PRIORITYGROUP_4` (16 mức `Preemption Priority` từ 0 đến 15) với `SysTick` ở mức `15` và nút dừng khẩn cấp `EXTI4` ở mức `0`:*
- Nếu người lập trình mắc sai lầm gọi `HAL_Delay(100)` bên trong `HAL_GPIO_EXTI_Callback()` (mức 0), ngắt `SysTick` (mức 15 — thấp hơn mức 0) sẽ **không bao giờ được phép chen ngang** để tăng biến `uwTick`, dẫn đến **treo chết toàn bộ hệ thống (Deadlock)**.
- Do đó, nguyên tắc tuyệt đối là ISR chỉ cắt tải + đặt cờ `volatile`, còn mọi tác vụ định thời chờ đều thực thi bằng `HAL_GetTick()` trong vòng lặp `main()`.

---

## 7.3. SƠ ĐỒ NGUYÊN LÝ & SƠ ĐỒ ĐẤU NỐI CHÂN CHI TIẾT

### 7.3.1. Sơ đồ mạch nguyên lý điện tử (Schematics)

<p align="center"><img src="assets/ch07/fig07_03_mach_bao_ve_cam_khang_va_opto_relay.png" alt="Mạch cách ly Optocoupler PC817 bảo vệ Relay và ngõ vào ngắt ngoài EXTI" width="780"/></p>
<p align="center"><em>Hình 7.3: Mạch cách ly quang Optocoupler PC817 lái tầng đệm Relay có Diode 1N4007 dập xung cảm kháng và cấu hình ngõ vào ngắt ngoài EXTI.</em></p>

---

### 7.3.2. Bảng Phân Bổ Chân Toàn Diện Trên STM32F407 (Master Pinout Table)

| Tên Chân STM32 | Tên Tín Hiệu | Chức Năng Phần Cứng / Ngắt | Cấu Hình Trên STM32CubeMX | Kết Nối Linh Kiện Ngoại Vi | Mức Điện Áp & Lưu Ý Kỹ Thuật |
| :---: | :---: | :---: | :---: | :--- | :--- |
| `PC4` | `PIR_TRIG` | `GPIO_EXTI4` | External Interrupt Mode with Rising edge trigger | Nối vào chân OUT của cảm biến chuyển động PIR HC-SR501 | Mức logic 3.3V, không cần trở kéo ngoài |
| `PC5` | `EMG_STOP` | `GPIO_EXTI5` | External Interrupt Mode with Falling edge trigger | Nối vào nút dừng khẩn cấp / cảm biến dòng kẹt cửa | Mức logic 3.3V, bật điện trở kéo lên nội (`PULLUP`) |
| `PC8` | `RELAY_FWD` | GPIO_Output | Output Push-Pull, High Speed | Nối vào chân IN1 của module 2 Relay (Lệnh mở cổng) | 3.3V, cách ly quang qua Opto PC817 |
| `PC9` | `RELAY_REV` | GPIO_Output | Output Push-Pull, High Speed | Nối vào chân IN2 của module 2 Relay (Lệnh đóng cổng) | 3.3V, cách ly quang qua Opto PC817 |
| `PD12` | `LED_GREEN` | GPIO_Output | Output Push-Pull | Đèn báo cổng đang mở an toàn | Mức logic 3.3V qua trở hạn dòng 330Ω |
| `PD14` | `LED_RED` | GPIO_Output | Output Push-Pull | Đèn báo cổng đang đóng hoặc có sự cố khẩn cấp | Mức logic 3.3V qua trở hạn dòng 330Ω |
| `5V` | `VCC_PIR` | Nguồn 5V | Nguồn nuôi cảm biến | Cấp cho chân VCC của module PIR HC-SR501 | Lấy từ chân 5V của mạch nạp USB |
| `GND` | `GND` | Mass hệ thống | Mass chung | Nối chung mass STM32 và mass PIR | **Nguồn ngoài động cơ chỉ nối chung mass** |

---

## 7.4. HIỆN THỰC HÓA CHI TIẾT CÁC VÍ DỤ TỪ EXAMPLE 7.1 ĐẾN 7.4 TRÊN STM32F407

### 7.4.1. Cấu hình STM32CubeMX Cho Ngắt và GPIO
1. **Cấu hình chân ngắt:**
   - Chân `PC4`: Chọn **GPIO_EXTI4**. Mode: **Rising edge**. Pull-up/Pull-down: **No pull-up and no pull-down**.
   - Chân `PC5`: Chọn **GPIO_EXTI5**. Mode: **Falling edge**. Pull-up/Pull-down: **Pull-up**.
2. **Cấu hình chân ngõ ra Relay:**
   - Chân `PC8, PC9`: Chọn **GPIO_Output**, Output Level: **Low**, Speed: **High**.
3. **Cấu hình NVIC (Nested Vectored Interrupt Controller):**
   - Priority Group: **4 bits for pre-emption priority, 0 bits for sub-priority**.
   - `EXTI line[9:5] interrupts` (Chân `PC5` ngắt dừng khẩn cấp): Preemption Priority = **0** (Mức cao nhất).
   - `EXTI line4 interrupt` (Chân `PC4` cảm biến PIR): Preemption Priority = **2** (Mức trung bình).

---

### 7.4.2. Xây Dựng Từng Khối Chức Năng Độc Lập (Từ Đảo Chiều Cơ Bản Đến Ngắt Khẩn Cấp)

Để tránh trộn lẫn điều khiển phần cứng Relay với logic ngắt ưu tiên, ta phân tách Chương 7 thành **3 đoạn mã ngắn độc lập theo công năng** trước khi tổng hợp ở Mục `7.4.3`:

| Bước | Tên hàm / Khối chức năng | Công năng riêng trong hệ thống Smart Home | Cơ sở lý thuyết áp dụng |
| :---: | :--- | :--- | :--- |
| **Bước 1** | `Motor_SetDirection()` (Ex 7.1) | Đóng/ngắt cặp Relay SPDT để dừng, quay thuận (Mở cổng) hoặc quay nghịch (Đóng cổng). | Cầu 2-Relay chống ngắn mạch nguồn (NC chung GND, NO chung +12 V). |
| **Bước 2** | `Motor_ReverseSafe()` (Ex 7.2) | Chèn thời gian chết (*Dead-time*) khi đổi chiều quay để bảo vệ tiếp điểm Relay. | Triệt tiêu năng lượng cảm kháng và quán tính cơ học động cơ DC. |
| **Bước 3** | `Safety_EmergencyCutISR()` (Ex 7.3) | Cắt ngay cả hai Relay trong trình phục vụ ngắt ngoài khi phát hiện vật cản/nút khẩn cấp. | Ngắt ưu tiên cao nhất `NVIC Priority 0` & biến cờ `volatile`. |
| **Tổng hợp** | FSM Cổng tự động hoàn chỉnh (Ex 7.4) | Ghép 3 khối chức năng cùng công tắc hành trình vào máy trạng thái không chặn. | Kiến trúc hướng sự kiện (*Event-Driven FSM*). |

#### Bước 1 (Chức năng cơ sở — Ex 7.1): Điều khiển chiều quay động cơ DC bằng 2 Relay

- **Công năng trong hệ thống:** Cung cấp lớp trừu tượng điều khiển chiều quay cổng (`STOP`, `OPEN`, `CLOSE`) chỉ thông qua hai chân `PD5` và `PD6`, đảm bảo hai Relay không bao giờ cùng đóng khi dừng.

```c
typedef enum { MOTOR_STOP = 0, MOTOR_OPEN, MOTOR_CLOSE } MotorDir_t;

void Motor_SetDirection(MotorDir_t dir)
{
    if (dir == MOTOR_OPEN) {
        HAL_GPIO_WritePin(GPIOD, GPIO_PIN_5, GPIO_PIN_SET);   /* Relay 1 ON */
        HAL_GPIO_WritePin(GPIOD, GPIO_PIN_6, GPIO_PIN_RESET); /* Relay 2 OFF */
    } else if (dir == MOTOR_CLOSE) {
        HAL_GPIO_WritePin(GPIOD, GPIO_PIN_5, GPIO_PIN_RESET); /* Relay 1 OFF */
        HAL_GPIO_WritePin(GPIOD, GPIO_PIN_6, GPIO_PIN_SET);   /* Relay 2 ON */
    } else {
        HAL_GPIO_WritePin(GPIOD, GPIO_PIN_5 | GPIO_PIN_6, GPIO_PIN_RESET); /* Phanh hãm */
    }
}
```

#### Bước 2 (Chức năng bảo vệ cơ điện — Ex 7.2): Chèn thời gian chết (Dead-time) không chặn

- **Công năng trong hệ thống:** Ngăn hiện tượng đánh lửa hồ quang làm dính tiếp điểm Relay khi người dùng bất ngờ bấm đảo chiều cổng lúc động cơ đang quay tốc độ cao.

```c
uint8_t Motor_IsDeadTimeElapsed(uint32_t stopTimestampMs, uint32_t deadTimeMs)
{
    return ((uint32_t)(HAL_GetTick() - stopTimestampMs) >= deadTimeMs) ? 1U : 0U;
}
```

#### Bước 3 (Chức năng an toàn tức thời — Ex 7.3): Cắt nguồn khẩn cấp trong ngắt ngoài EXTI

- **Công năng trong hệ thống:** Dừng tức thì động cơ cổng trong vòng dưới 1 µs ngay khi cảm biến vật cản (`PD3`) hoặc nút dừng khẩn cấp (`PD4`) kích hoạt mà không phải chờ vòng lặp chính.

```c
static volatile uint8_t g_emergencyStopFlag = 0;

void Safety_HandleEmergencyExti(uint16_t gpioPin)
{
    if (gpioPin == GPIO_PIN_4)
    {
        /* Cắt nguồn ngay tại ISR mức ưu tiên 0, sau đó bàn giao cờ cho main() */
        HAL_GPIO_WritePin(GPIOD, GPIO_PIN_5 | GPIO_PIN_6, GPIO_PIN_RESET);
        g_emergencyStopFlag = 1U;
    }
}
```

### 7.4.3. Tổng Hợp Mã Nguồn Hoàn Chỉnh Của Chương (Examples 7.1 – 7.4)

#### 1. Khai báo Biến Chia Sẻ Ngắt và Định Nghĩa Máy Trạng Thái FSM

**Cơ sở lý thuyết & nguyên tắc đồng bộ bộ nhớ:** Mọi cờ tín hiệu được ghi bên trong trình phục vụ ngắt (ISR) và đọc trong vòng lặp chính `while (1)` bắt buộc khai báo với từ khóa `volatile` để ép CPU luôn đọc lại giá trị mới nhất từ SRAM thay vì giữ bản sao cũ trong thanh ghi lõi khi bật tối ưu biên dịch (`-O2`/`-O3`). Đồng thời, trạng thái chuyển động của động cơ cổng được mô hình hóa tường minh bằng kiểu `enum` để đảm bảo tính loại trừ lẫn nhau giữa chiều Mở và chiều Đóng.

```c
#include "main.h"
#include <stdbool.h>
#include <stdio.h>

/* Khai báo biến cờ hiệu ngắt bắt buộc có volatile */
volatile bool pirMotionFlag = false;
volatile bool emergencyStopFlag = false;

/* Các trạng thái của Cổng Tự Động */
typedef enum {
    GATE_IDLE_CLOSED,   /* Cổng đang đóng, chờ người tới */
    GATE_OPENING,       /* Đang quay thuận mở cổng */
    GATE_WAIT_OPEN,     /* Cổng đã mở toang, dừng chờ xe đi qua */
    GATE_CLOSING,       /* Đang quay nghịch đóng cổng */
    GATE_EMERGENCY      /* Sự cố khẩn cấp: Dừng tức thời */
} GateState_t;

static GateState_t currentGateState = GATE_IDLE_CLOSED;
static uint32_t stateTimer = 0;

/* Các hàm phụ trợ điều khiển tầng công suất động cơ */
void Motor_Stop(void)
{
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_8, GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_9, GPIO_PIN_RESET);
}

void Motor_OpenGate(void)
{
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_9, GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_8, GPIO_PIN_SET); /* Relay 1 ON */
}

void Motor_CloseGate(void)
{
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_8, GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_9, GPIO_PIN_SET); /* Relay 2 ON */
}
```

---

#### 2. Trình Phục Vụ Ngắt Ngoài Callback ISR (Examples 7.1 & 7.3)

**Cơ sở lý thuyết & thiết kế ISR thời gian thực:** Khi cảm biến vật cản hoặc nút dừng khẩn cấp tạo cạnh xung trên chân `EXTI`, bộ điều khiển `NVIC` lập tức chuyển ngữ cảnh vào hàm callback `HAL_GPIO_EXTI_Callback()`. Theo chuẩn kỹ thuật nhúng, ISR phải ngắn gọn tối đa: cắt ngay hai Relay động cơ để đảm bảo an toàn cơ điện trong vài micro-giây rồi đặt cờ `volatile` bàn giao phần xử lý tiếp theo cho vòng lặp chính.

```c
/* Hàm callback do thư viện HAL gọi tự động khi xảy ra ngắt EXTI */
void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin)
{
    /* 1. NGẮT KHẨN CẤP TRÊN CHÂN PC5 (Ưu tiên mức 0 - Cao nhất) */
    if (GPIO_Pin == GPIO_PIN_5)
    {
        /* Ngắt ngay lập tức điện áp cấp cho động cơ trong vòng micro-giây */
        Motor_Stop();
        emergencyStopFlag = true;
        currentGateState = GATE_EMERGENCY;
    }
    /* 2. NGẮT PHÁT HIỆN CHUYỂN ĐỘNG TRÊN CHÂN PC4 (Ưu tiên mức 2) */
    else if (GPIO_Pin == GPIO_PIN_4)
    {
        /* Chỉ ghi nhận chuyển động khi hệ thống không có sự cố khẩn cấp */
        if (!emergencyStopFlag && currentGateState == GATE_IDLE_CLOSED)
        {
            pirMotionFlag = true;
        }
    }
}
```

---

#### 3. Máy Trạng Thái FSM Điều Khiển Cổng Không Chặn Thời Gian (Examples 7.2 & 7.4)

**Cơ sở lý thuyết & cơ chế bảo vệ đảo chiều:** Hàm điều phối đọc các cờ ngắt từ công tắc hành trình, cảm biến PIR và nút dừng khẩn cấp, kết hợp bộ định thời không chặn `HAL_GetTick()` để chèn khoảng thời gian chết (*Dead-time*) giữa hai chiều quay, triệt tiêu dòng xung ngược và bảo vệ tiếp điểm Relay.

```c
void Gate_StateMachine_Process(void)
{
    uint32_t currentMillis = HAL_GetTick();

    /* Xử lý trạng thái dừng khẩn cấp */
    if (emergencyStopFlag)
    {
        Motor_Stop();
        HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET); /* Bật LED đỏ báo nguy */
        return;
    }

    switch (currentGateState)
    {
        case GATE_IDLE_CLOSED:
            Motor_Stop();
            HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_RESET);
            HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);

            /* Khi ngắt PIR báo có người */
            if (pirMotionFlag)
            {
                pirMotionFlag = false;
                currentGateState = GATE_OPENING;
                stateTimer = currentMillis;
                Motor_OpenGate();
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_SET); /* LED xanh sáng */
                printf("[GATE] Phat hien nguoi -> DANG MO CONG...\r\n");
            }
            break;

        case GATE_OPENING:
            /* Cổng mở trong 4 giây */
            if (currentMillis - stateTimer >= 4000)
            {
                Motor_Stop();
                currentGateState = GATE_WAIT_OPEN;
                stateTimer = currentMillis;
                printf("[GATE] Cong da mo hoan toan. Dung cho 5 giay...\r\n");
            }
            break;

        case GATE_WAIT_OPEN:
            /* Dừng chờ xe/người đi qua trong 5 giây */
            if (currentMillis - stateTimer >= 5000)
            {
                currentGateState = GATE_CLOSING;
                stateTimer = currentMillis;
                Motor_CloseGate();
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_RESET);
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET); /* LED đỏ sáng */
                printf("[GATE] Het gio cho -> DANG DONG CONG...\r\n");
            }
            break;

        case GATE_CLOSING:
            /* TÍNH NĂNG AN TOÀN THÔNG MINH:
               Nếu đang đóng mà người khác bước vào (PIR kích hoạt lại) -> Đảo chiều mở lại ngay! */
            if (pirMotionFlag)
            {
                pirMotionFlag = false;
                printf("[CANH BAO] Co nguoi chan cua! Dao chieu mo cong ngay lap tuc!\r\n");
                currentGateState = GATE_OPENING;
                stateTimer = currentMillis;
                Motor_OpenGate();
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_SET);
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);
            }
            /* Hành trình đóng hoàn tất sau 4 giây */
            else if (currentMillis - stateTimer >= 4000)
            {
                Motor_Stop();
                currentGateState = GATE_IDLE_CLOSED;
                HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);
                printf("[GATE] Cong da dong kin an toan.\r\n");
            }
            break;

        case GATE_EMERGENCY:
            Motor_Stop();
            break;
    }
}
```

---

## 7.5. "UNDER THE HOOD" & CASE STUDY (THEO GIÁO TRÌNH ARM)

### 7.5.1. Under the Hood (7.3.1): Phân Tích Độ Trễ Ngắt (Interrupt Latency) Của NVIC
- **Độ trễ ngắt (Interrupt Latency):** Là khoảng thời gian tính từ khi tín hiệu ngắt xuất hiện trên chân vật lý cho đến khi câu lệnh đầu tiên trong hàm phục vụ ngắt (ISR) bắt đầu được thực thi.
- Trên lõi ARM Cortex-M4 của STM32F407:

$$
\text{Độ trễ phần cứng NVIC} = 12 \text{ chu kỳ xung nhịp}
$$

  Với xung nhịp f<sub>CPU</sub> = 168 MHz (T<sub>clk</sub> ≈ 5.95 ns):

$$
t_{latency} = 12 \times 5.95\text{ ns} \approx 71.4\text{ ns}!
$$

- So sánh với giải pháp Polling tuần tự (vòng lặp `while` quét chân): Nếu vòng lặp chính bận gọi một hàm mất 50ms, thời gian đáp ứng sự cố có thể trễ tới 50ms = 50,000,000 ns (chậm hơn gần **700,000 lần** so với ngắt phần cứng, hoàn toàn không thể bảo vệ an toàn khi kẹt người).

### 7.5.2. Case Study (7.4.1): Hệ Thống Cửa Trượt Tự Động Trung Tâm Thương Mại (Commercial Sliding Doors)
- **Yêu cầu kỹ thuật:** Cửa trượt tại các sân bay và siêu thị phục vụ hàng nghìn lượt người mỗi giờ, bắt buộc phải tuân thủ chuẩn an toàn quốc tế EN 16005:
  1. *Cảm biến Radar vi ba (Microwave Motion Sensor):* Phát hiện người tiến lại gần từ khoảng cách 3-5 mét để mở cửa từ sớm.
  2. *Cảm biến màng quang điện hồng ngoại (Safety Light Curtain):* Chiếu các chùm tia hồng ngoại song song chắn ngang khe cửa. Nếu có bất kỳ đứa trẻ hay vật nuôi nào đứng chặn giữa khe cửa, ngắt NVIC ưu tiên cao lập tức ngăn cấm động cơ đóng cửa và phát chuông cảnh báo.
  3. *Cơ cấu nhả cơ khí khẩn cấp (Fail-Safe Breakout):* Khi mất điện toàn tòa nhà, một bộ tụ điện hoặc ắc-quy dự phòng kích hoạt Relay xả chốt, lò xo kéo bung cửa mở toang để thoát hiểm hỏa hoạn.

---

## 7.6. CÂU HỎI ÔN TẬP VÀ BÀI TẬP THIẾT KẾ CHƯƠNG 7

1. **Câu hỏi 1 (Lý thuyết mạch cảm kháng):** *Hãy giải thích tại sao khi ngắt dòng qua cuộn cảm, điện áp sinh ra lại có cực tính ngược với điện áp cấp ban đầu? Nếu lắp ngược chiều Diode dập xung (Anode lên cực dương nguồn, Cathode nối Collector) thì điều gì sẽ xảy ra khi Transistor bật dẫn?*
2. **Câu hỏi 2 (Kiến trúc NVIC):** *Phân biệt sự khác nhau giữa Preemption Priority và Sub-priority trong khối NVIC của ARM Cortex-M4. Cho ví dụ cụ thể về trường hợp hai ngắt cùng xảy ra đồng thời.*
3. **Câu hỏi 3 (Lập trình nhúng C):** *Giải thích tại sao một biến dùng trong hàm ngắt bắt buộc phải có từ khóa `volatile`. Nếu không có `volatile`, trình biên dịch sẽ tối ưu hóa mã nguồn như thế nào và gây ra hậu quả gì?*
4. **Bài tập thiết kế mạch:** *Thiết kế sơ đồ nguyên lý mạch cầu H đảo chiều động cơ DC 24V / 2A sử dụng 2 Relay SPDT 24V, có cách ly quang bằng IC PC817, có đèn LED chỉ thị chiều quay và nút bấm dừng khẩn cấp. Tính toán đầy đủ giá trị các linh kiện.*
