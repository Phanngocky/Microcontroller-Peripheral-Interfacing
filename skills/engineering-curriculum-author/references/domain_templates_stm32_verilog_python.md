# Khung Chuyên môn Chuẩn theo 3 Nhóm Học phần Điện – Điện tử

Sử dụng đúng khung chuyên ngành dưới đây khi khởi tạo hoặc rà soát học liệu.

---

## Nhóm A: Vi điều khiển & Ghép nối Thiết bị Ngoại vi (STM32F407 / ARM Cortex-M4)

### 1. Phân định Ranh giới Học phần
- **Học phần 1 — Vi điều khiển nền tảng:** Kiến trúc lõi ARM Cortex-M4, Bus Matrix, Memory Map 4GB, RCC Clock Tree, GPIO, Ngắt NVIC/EXTI, Timer cơ bản (Delay/IC/OC/PWM), ADC/DAC và UART cơ bản.
- **Học phần 2 — Điều khiển Thiết bị Ngoại vi:** Kế thừa nền tảng VĐK để xây dựng hệ thống nhúng hoàn chỉnh với ngoại vi thực tế: FSM + bàn phím ma trận + RTC, chuẩn giao tiếp 1-Wire (DS18B20), I2C (LCD PCF8574, RTC, IMU), SPI (Flash, OLED, thẻ nhớ MicroSD + FatFS), điều khiển công suất (Relay/Opto/PWM/Hồi tiếp âm), không dây (BLE/Wi-Fi ESP8266 Embedded Web Server) và Capstone tích hợp.

### 2. Lộ trình 5 Cấp độ Bắt buộc trong mỗi Chương/Bài giảng
1. **Cấp độ 1 — Cơ sở khoa học & Kiến trúc Bus:** Định nghĩa nguyên lý chung, phân loại ngoại vi trên STM32F407, xác định chính xác đường Bus (`AHB1/AHB2/APB1/APB2`), tần số tối đa (`f_PCLK1 = 42 MHz`, `f_PCLK2 = 84 MHz`) và bit cấp xung trong thanh ghi `RCC`.
2. **Cấp độ 2 — Phân tích Thanh ghi theo RM0090:** Liệt kê địa chỉ gốc (Base Address), địa chỉ độ lệch (Offset), bản đồ bit chức năng và công thức tính toán tham số (ví dụ `USART_BRR`, `PSC/ARR`, `VREF+` chân pin trên gói `LQFP100`).
3. **Cấp độ 3 — Sơ đồ Nguyên lý & Tính toán Phần cứng:** Không dạy lập trình "chay". Bắt buộc có phân tích bố trí phần cứng, khớp 100% **Pinout kit thực hành** (`STM32F407VET6`), tính điện trở hạn dòng, điện trở kéo lên I2C/1-Wire, dòng kích transistor/Opto, cách ly mass và diode dập xung.
4. **Cấp độ 4 — Lập trình 3 Tầng (đối chiếu):** Đi từ **Bare-C / Thanh ghi trực tiếp** → **CMSIS** → **STM32 HAL/LL** (kèm phân tích đánh đổi giữa hiệu năng, kích thước mã và tốc độ phát triển).
5. **Cấp độ 5 — Cổng Đo kiểm Thực tế (Verification Gate):** Quy trình đo kiểm bắt dạng sóng thật trên **Logic Analyzer / Oscilloscope / ST-Link** đối chiếu với giản đồ định thời lý thuyết.

---

## Nhóm B: Thiết kế Số & Vi mạch (Verilog HDL / FPGA)

### 1. Chuỗi Kế thừa IP & Nguyên tắc Thực hành FPGA
- **Trục kế thừa bắt buộc:** Mạch tổ hợp cơ bản (cổng, MUX, giải mã, mã hóa, Gray↔Binary) → Mạch số học phân cấp (`half_adder → full_adder → adder_4bit`, ALU tham số hóa) → Mạch tuần tự (FF, Counter, Shift Register, PWM) → Máy trạng thái (FSM Moore/Mealy, Safe FSM) → Datapath + Controlpath (FSMD) → Pipeline (`valid/ready`, `skid_buffer`, forwarding) & Đồng bộ hóa đa miền xung nhịp (CDC 2-FF / Toggle Handshake / Async FIFO).
- **5 Nguyên tắc Thực hành FPGA:**
  1. Đi từ đơn giản đến phức tạp (Tổ hợp → Tuần tự → FSM → Datapath → Hệ thống).
  2. Mỗi Lab tạo IP tái sử dụng cho các bài sau (cuối mỗi chương có **Bảng Kế thừa IP**).
  3. **Mô phỏng trước, nạp board sau** (Testbench kiểm chứng trên ModelSim/Questa trước khi tổng hợp).
  4. Tách bạch thiết kế RTL khỏi việc gán chân vật lý (GV cung cấp sẵn tệp cấu hình chân cho board DE2/DE25 và 1 bài mở đầu về luồng nạp board để giảm tải).
  5. Mọi bài thiết kế đều có sơ đồ khối cổng vào/ra, phân tách rõ **Datapath – Controlpath – FSM**.

### 2. Quy chuẩn Kỹ thuật Bắt buộc cho Mã Verilog
- **Chuẩn ngôn ngữ nhất quán:** Tuyên bố rõ chuẩn **Verilog-2001/2005 (hỗ trợ `$clog2`)**; phân biệt rõ phần tổng hợp được (Synthesizable) vs chỉ dùng mô phỏng (Testbench).
- **Bảo vệ khai báo dây 100%:** Mọi tệp `.v` (cả RTL lẫn Testbench) bắt buộc bọc `` `default_nettype none `` ở đầu và `` `default_nettype wire `` ở cuối (có mục giải thích riêng trước khi áp dụng).
- **Chuẩn hóa Testbench & Tiền tố:**
  - Tiền tố nhất quán: `i_` (input), `o_` (output), `w_` (wire), `r_` (reg), `u_` (instance), `tb_` (testbench), `g_` (generate).
  - Thống nhất `$timeformat(-9, 0, " ns", 7)` (ngoại lệ có chú thích rõ khi dùng `$realtime`).
  - **Nhả reset ở cạnh xuống (`@(negedge i_clk)`) hoặc sau trễ `#1`**, tuyệt đối không nhả reset ngay tại cạnh lên clock gây race condition.
  - Xác minh biên dịch sạch trên ModelSim (`0 Errors, 0 Warnings` với `-lint`), tự tính tay kiểm tra log và bảng chân trị.
- **Thuộc tính tổng hợp & FPGA thực tế:** Khi nêu STA/CDC/Resource Sharing phải ghi đúng bối cảnh công nghệ (ví dụ không gán trễ `1,2 ns` cho 28 nm mà không chú thích quy đổi), gắn thuộc tính `ASYNC_REG` lên **cả 2 FF** kèm tương đương cho Intel Quartus (`altera_attribute`) nếu dùng board Intel/Altera.
- **Đồng bộ 5 lớp tài liệu:** `THEORY/` ↔ `EXERCISES/` ↔ `assets/` ↔ `SLIDES/` ↔ `src/`.

---

## Nhóm C: Lập trình Python Ứng dụng, Xử lý Dữ liệu & Thị giác Máy tính

### 1. Khung 11 Nhóm Năng lực Xuyên suốt (`SK01–SK11`)
| Mã | Nhóm kỹ năng | Trọng tâm năng lực |
| :-: | :--- | :--- |
| `SK01` | Tư duy tính toán kỹ thuật | Phân tích đầu vào, đầu ra, công thức, đơn vị, trình tự xử lý |
| `SK02` | Tư duy thuật toán | Điều kiện, vòng lặp và các bước xử lý logic |
| `SK03` | Lập trình Python | Biến, kiểu dữ liệu (gồm `complex`), toán tử, cú pháp chuẩn |
| `SK04` | Tổ chức và quản lý dữ liệu | `str`, `list`, `tuple`, `dict`, `set`, hàm và module hóa |
| `SK05` | Xử lý tệp & dữ liệu có cấu trúc | Đọc, ghi, kiểm định tệp `.txt`, `.csv`, `.json` |
| `SK06` | Phân tích dữ liệu | Thống kê, lọc, tìm kiếm, sắp xếp, so sánh, diễn giải |
| `SK07` | Xử lý dữ liệu bằng thư viện | NumPy (vector hóa, mảng N chiều), Pandas / SciPy nhập môn |
| `SK08` | Kiểm tra và xử lý lỗi | Kiểm tra đầu vào, `try/except`, phát hiện dữ liệu lỗi, kiểm thử biên |
| `SK09` | Trực quan hóa dữ liệu | Matplotlib (`subplots`, `annotate`, Histogram, Boxplot, Heatmap `imshow`) |
| `SK10` | Ứng dụng trong Điện – Điện tử | Mạch điện, cảm biến, ADC, tối ưu tuyến cáp/trạm, xử lý tín hiệu & ảnh OpenCV |
| `SK11` | Tính toàn vẹn & diễn giải dữ liệu | Phân biệt dữ liệu thực/mô phỏng/dẫn xuất/lỗi/bất thường; nêu rõ giới hạn |

### 2. Quy chuẩn Mã nguồn, Môi trường & Cầu nối Deep Learning
- **Môi trường:** Cố định phiên bản Python (3.10+), môi trường ảo `.venv`, `requirements.txt`, IDE khuyến nghị (VS Code / Jupyter Notebook), đường dẫn tương đối nhất quán và kiểm tra **Restart & Run All** sạch từ đầu đến cuối.
- **Quy ước mã nguồn:**
  - Tên biến tiếng Anh, có hậu tố đơn vị vật lý khi cần (`voltage_v`, `temperature_c`, `humidity_pct`, `light_lux`, `resistor_ohm`).
  - Mỗi hàm làm 1 việc rõ ràng, có docstring mô tả tham số và giá trị trả về.
  - Không đưa OOP nâng cao vào yêu cầu bắt buộc ở môn nhập môn nếu không nằm trong chuẩn đầu ra.
  - **Đưa Hàm (`def`) lên sớm** (trước khi xử lý cấu trúc dữ liệu/tệp phức tạp) để sinh viên quen tư duy module hóa.
- **Định hướng cầu nối sang Deep Learning:**
  - **NumPy:** Xóa vòng lặp `for` bằng vector hóa, tư duy `shape` & `axis` trên mảng 3D `(N_station, N_day, N_feature)`, Broadcasting, chuẩn hóa Min-Max `[0, 1]` và Z-Score.
  - **Trực quan hóa (EDA):** Histogram/Boxplot kiểm tra phân phối & ngoại lai, Correlation Heatmap bằng `imshow`, tích chập 1D (Moving Average) / FFT.
  - **Thị giác máy tính (OpenCV):** Ảnh số là Tensor `(H, W, C)` `uint8`, chuyển đổi BGR↔RGB↔HSV, ROI slicing, chuẩn hóa `/255.0` thành Batch `(N, H, W, C)` `float32`, Data Augmentation cơ bản, tách biên/đường bao và xuất tọa độ **Bounding Box chuẩn hóa kiểu YOLO**.
