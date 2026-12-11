# HỆ THỐNG BÀI THỰC HÀNH LAB (LAB 01 – LAB 15 & ĐỒ ÁN CUỐI KỲ)

> **Quy định thực hành bắt buộc:**
> - Sinh viên **phải mang theo máy tính cá nhân** và **kit thực hành STM32 F4VE (`STM32F407VET6`)** trong các buổi thí nghiệm, thực hiện kiểm chứng mạch trên thiết bị thực và **nộp báo cáo + mã nguồn lên LMS đúng thời gian quy định**.
> - Sinh viên **phải hoàn thành đầy đủ chuỗi bài Lab tích lũy**; đây là **điều kiện bắt buộc để được tham gia bảo vệ Đồ án kết thúc học phần (*Capstone Project*)**.

> **Bối cảnh kỹ thuật xuyên suốt (Lab 01 – Lab 15):**
> **Hệ thống Giám sát, Điều khiển và Báo động Nhà Thông minh (*Smart Home System*)** trên bo mạch **STM32 F4VE (`STM32F407VET6`)** — phát triển lũy tiến từ báo động GPIO cơ bản (Lab 01) đến giao tiếp PC UART, đo lường ADC không chặn, FSM + Keypad + RTC, kiến trúc MISRA-C, màn hình LCD I2C / DS18B20 / OLED SPI, động cơ cổng 2-Relay + EXTI, điều sáng PWM RGB + Audio PWM, thẻ nhớ MicroSD FatFS + Git, Bluetooth BLE và Wi-Fi Web Server (Lab 15).

Mỗi tệp `Lab_XX_...md` bao gồm đầy đủ: Mục tiêu thí nghiệm, Sơ đồ đấu nối phần cứng, Các bước cấu hình CubeMX/HAL, Mã nguồn khung, Bảng ghi nhận kết quả đo kiểm và Bài tập mở rộng.

| Bài Lab | Nội dung thực hành | Chương lý thuyết liên kết |
| :---: | :--- | :--- |
| **Lab 01** | [Khởi động Smart Home – GPIO nâng cao & Flash ART Accelerator](Lab_01_Khoi_Dong_Smart_Home_GPIO_ART.md) | [Chương 1 – Tổng quan hệ thống](../Ly_Thuyet/Chuong_01_Tong_Quan_He_Thong.md) |
| **Lab 02** | [Truyền thông UART nâng cao & Giao tiếp máy tính PC](Lab_02_UART_Nang_Cao_PC_Communication.md) | [Chương 2 – Truyền thông nối tiếp UART](../Ly_Thuyet/Chuong_02_Truyen_Thong_Noi_Tiep_UART.md) |
| **Lab 03** | [Quản lý thời gian không chặn & Thu thập tín hiệu cảm biến ADC](Lab_03_ADC_Non_Blocking_Buzzer.md) | [Chương 3 – Quản lý thời gian & Tín hiệu ADC](../Ly_Thuyet/Chuong_03_Quan_Ly_Thoi_Gian_Va_Tin_Hieu_ADC.md) |
| **Lab 04** | [Máy trạng thái hữu hạn (FSM), Bàn phím ma trận 4×4 & RTC](Lab_04_FSM_Matrix_Keypad_RTC.md) | [Chương 4 – FSM, Bàn phím ma trận & RTC](../Ly_Thuyet/Chuong_04_May_Trang_Thai_FSM_Va_RTC.md) |
| **Lab 05** | [Mô-đun hóa phần mềm nhúng & Tối ưu kiến trúc chuẩn MISRA-C](Lab_05_Mo_Dun_Hoa_Phan_Mem_MISRA_C.md) | [Chương 5 – Mô-đun hóa phần mềm nhúng](../Ly_Thuyet/Chuong_05_Mo_Dun_Hoa_Phan_Mem_Nhung.md) |
| **Lab 06** | [Màn hình ký tự LCD qua bus song song & bus nối tiếp I2C (PCF8574)](Lab_06_LCD1602_Parallel_GPIO_I2C_PCF8574.md) | [Chương 6 – Màn hình & Bus I2C, 1-Wire, SPI](../Ly_Thuyet/Chuong_06_Man_Hinh_LCD_Bus_I2C_Va_SPI.md) |
| **Lab 07** | [Chuẩn giao tiếp 1-Wire & Cảm biến nhiệt độ số DS18B20](Lab_07_Giao_Tiep_1Wire_Cam_Bien_DS18B20.md) | [Chương 6 – Màn hình & Bus I2C, 1-Wire, SPI](../Ly_Thuyet/Chuong_06_Man_Hinh_LCD_Bus_I2C_Va_SPI.md) |
| **Lab 08** | [Chuẩn giao tiếp đồng bộ SPI & Màn hình đồ họa OLED SSD1306](Lab_08_Giao_Tiep_SPI_Man_Hinh_OLED_SSD1306.md) | [Chương 6 – Màn hình & Bus I2C, 1-Wire, SPI](../Ly_Thuyet/Chuong_06_Man_Hinh_LCD_Bus_I2C_Va_SPI.md) |
| **Lab 09** | [Điều khiển động cơ DC đảo chiều qua Relay & Ngắt ngoài EXTI/NVIC](Lab_09_Dieu_Khien_Dong_Co_DC_Relay_EXTI.md) | [Chương 7 – Động cơ DC, Relay & Ngắt thời gian thực](../Ly_Thuyet/Chuong_07_Dieu_Khien_Dong_Co_DC_Relay_Va_Ngat.md) |
| **Lab 10** | [Timer nâng cao, Băm xung PWM đa kênh & Hồi tiếp âm quang trở LDR](Lab_10_PWM_Timer_RGB_Hoi_Tiep_Quang_Tro_LDR.md) | [Chương 8 – PWM, Hồi tiếp âm & Âm thanh](../Ly_Thuyet/Chuong_08_PWM_Hoi_Tiep_Am_Va_Am_Thanh.md) |
| **Lab 11** | [Phát âm thanh thoại cảnh báo bằng PWM tốc độ cao & Mạch lọc RC](Lab_11_Phat_Am_Thanh_Thoai_PWM_Loc_RC.md) | [Chương 8 – PWM, Hồi tiếp âm & Âm thanh](../Ly_Thuyet/Chuong_08_PWM_Hoi_Tiep_Am_Va_Am_Thanh.md) |
| **Lab 12** | [Lưu trữ hệ thống tệp tin trên thẻ nhớ MicroSD (FatFS) & Git](Lab_12_Luu_Tru_The_Nho_SD_FatFS_Git.md) | [Chương 9 – Lưu trữ thẻ nhớ SD & Git](../Ly_Thuyet/Chuong_09_Luu_Tru_The_Nho_SD_Va_Git.md) |
| **Lab 13** | [Truyền thông không dây Bluetooth Low Energy (BLE) với Smartphone](Lab_13_Khong_Day_BLE_Smartphone_App.md) | [Chương 10 – Truyền thông BLE với điện thoại](../Ly_Thuyet/Chuong_10_Truyen_Thong_BLE_Smartphone.md) |
| **Lab 14** | [Máy chủ Web nhúng qua Wi-Fi ESP8266 & Giao thức HTTP](Lab_14_May_Chu_Web_Nhung_WiFi_ESP8266.md) | [Chương 11 – Máy chủ Web nhúng Wi-Fi](../Ly_Thuyet/Chuong_11_May_Chu_Web_Nhung_Wi_Fi.md) |
| **Lab 15** | [Tích hợp hệ thống nhúng Capstone Project – Smart Home đa ngoại vi](Lab_15_Tich_Hop_Capstone_Smart_Home_System.md) | [Chương 12 – Thiết kế & Hiện thực hóa dự án](../Ly_Thuyet/Chuong_12_Thiet_Ke_Va_Hien_Thuc_Hoa_Du_An.md) |

---

## RUBRIC ĐÁNH GIÁ PROJECT CUỐI KỲ

> **Công bố từ đầu học phần** để người học nắm rõ tiêu chí đánh giá và chủ động xây dựng kế hoạch tích hợp xuyên suốt 15 bài Lab. Đề bài chi tiết lưu riêng tại [`De_Bai_Tap_Ket_Thuc_Hoc_Phan.md`](De_Bai_Tap_Ket_Thuc_Hoc_Phan.md).

### 1. Cấu trúc đánh giá

| Thành phần | Nội dung | Điểm tối đa |
| :---: | :--- | :---: |
| **P1** | Sản phẩm Project phần cứng – phần mềm | **10,0** |
| **P2.1** | Vấn đáp và bảo vệ sản phẩm cá nhân | **8,0** |
| **P2.2** | Sáng tạo, mở rộng và cải tiến kỹ thuật | **2,0** |
| | **Tổng P2** | **10,0** |

Điểm cuối cùng:

$$
P = \frac{P1 + P2}{2}
$$

Trong đó:

$$
P2 = P_{\text{vấn đáp}} + P_{\text{sáng tạo}}
$$

### 2. Rubric đánh giá sản phẩm Project (P1 – 10,0 điểm)

| Tiêu chí | Nội dung đánh giá | Điểm |
| :--- | :--- | :---: |
| **1. Thiết kế phần cứng & sơ đồ chân** | Đấu nối an toàn trên kit STM32 F4VE không xung đột chân, có mạch đệm tải công suất & lọc nguồn đúng nguyên lý | 2,5 |
| **2. Chức năng ngoại vi cốt lõi** | Cảm biến số/ADC, bàn phím/RTC, màn hình hiển thị (`LCD`/`OLED`), chấp hành Relay/PWM hoạt động chính xác | 2,5 |
| **3. Kiến trúc phần mềm & độ ổn định** | Non-blocking FSM, phân tầng mô-đun sạch, không treo hệ thống khi có ngắt/lỗi ngoại vi | 2,0 |
| **4. Lưu trữ & kết nối IoT** | Ghi log sự kiện thẻ MicroSD (`FatFS`) và giám sát/điều khiển từ xa qua `BLE` hoặc `Wi-Fi Web Server` | 1,5 |
| **5. Hồ sơ kỹ thuật & Git** | Sơ đồ mạch, phân tích cân đối nguồn (*Power Budget*), kho Git có lịch sử commit rõ ràng và báo cáo chuẩn mực | 1,5 |
| **Tổng** | | **10,0** |

### 3. Rubric đánh giá năng lực cá nhân qua vấn đáp (P2.1 – 8,0 điểm)

| Tiêu chí | Nội dung đánh giá | Điểm |
| :--- | :--- | :---: |
| **Hiểu kiến trúc phần cứng & cực tính** | Giải thích sơ đồ chân F4VE, mức Active-LOW/HIGH, dòng giới hạn GPIO & vai trò mạch đệm/Diode | 1,5 |
| **Hiểu cơ chế giao thức ngoại vi** | Giải thích khung truyền/định thời `UART`, `ADC`, `I2C`, `1-Wire`, `SPI`, `PWM`, `NVIC/EXTI` | 2,0 |
| **Hiểu cấu trúc phần mềm** | Giải thích FSM không chặn, phân tầng driver, quản lý ngắt ISR và phòng chống lỗi bus | 1,5 |
| **Phân tích & gỡ lỗi thực tế** | Đọc trạng thái thanh ghi/oscilloscope/terminal để khoanh vùng và xử lý sự cố phần cứng – phần mềm | 1,5 |
| **Khả năng hiệu chỉnh trực tiếp** | Thay đổi ngưỡng cảnh báo, đổi tần số PWM hoặc thêm 1 lệnh điều khiển theo yêu cầu giảng viên tại chỗ | 1,5 |
| **Tổng** | | **8,0** |

### 4. Rubric đánh giá sáng tạo, mở rộng và cải tiến (P2.2 – 2,0 điểm)

| Tiêu chí | Nội dung đánh giá | Điểm |
| :--- | :--- | :---: |
| **Ý tưởng** | Đề xuất tính năng mở rộng thiết thực cho bài toán Smart Home | 0,50 |
| **Triển khai** | Tính năng cải tiến chạy thực tế ổn định trên bo mạch | 0,75 |
| **Hiệu quả** | Nâng cao độ an toàn, trải nghiệm HMI hoặc tối ưu công suất/tài nguyên | 0,50 |
| **Giải thích, kiểm chứng** | Có số liệu đo kiểm chứng minh hiệu quả cải tiến | 0,25 |
| **Tổng** | | **2,0** |

### 5. Ma trận liên hệ giữa nội dung học và năng lực Project

| Nội dung học | Năng lực hình thành | Khả năng vận dụng trong Project |
| :--- | :--- | :--- |
| GPIO & Mạch đệm (Ch. 1) | Ghép nối an toàn tải số & công suất | Hệ thống báo động đèn, còi, nút nhấn |
| UART & ADC (Ch. 2–3) | Thu thập dữ liệu thời gian thực & gỡ lỗi PC | Đọc nhiệt độ, gas, ánh sáng & console giám sát |
| FSM, Keypad, RTC & MISRA-C (Ch. 4–5) | Thiết kế phần mềm nhúng không chặn, phân tầng | Điều khiển mật khẩu, khóa an ninh & dấu thời gian |
| I2C, 1-Wire & SPI (Ch. 6) | Làm chủ các bus vi mạch công nghiệp | Hiển thị đa màn hình LCD/OLED & đo nhiệt chính xác |
| Relay, EXTI & PWM (Ch. 7–8) | Điều khiển cơ cấu chấp hành & phản hồi tức thì | Đóng/mở cổng an toàn, đèn RGB tự động & phát âm thoại |
| FatFS, Git, BLE & Wi-Fi (Ch. 9–12) | Lưu trữ dữ liệu & kết nối IoT hoàn chỉnh | Nhật ký sự kiện SD & giám sát qua Smartphone/Web |

### 6. Các mức độ đánh giá

| Mức độ | Biểu hiện năng lực |
| :--- | :--- |
| **Chưa đạt** | Hệ thống không chạy được các khối ngoại vi cơ bản hoặc đấu nối sai gây mất an toàn |
| **Đạt** | Vận hành được các chức năng giám sát/báo động chính, giải thích được một phần mạch và mã nguồn |
| **Khá** | Tích hợp ổn định các ngoại vi cốt lõi trên kit F4VE, phân tích rõ giao thức và luồng FSM |
| **Tốt** | Làm chủ trọn vẹn phần cứng – phần mềm, gỡ lỗi nhanh và đáp ứng tốt yêu cầu hiệu chỉnh trực tiếp |
| **Xuất sắc** | Tích hợp hoàn chỉnh đa ngoại vi + IoT ổn định, tối ưu nguồn/mã nguồn và có cải tiến sáng tạo thực tiễn |
