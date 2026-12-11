# GIÁO TRÌNH & BÀI TẬP THỰC HÀNH: KỸ THUẬT ĐIỀU KHIỂN THIẾT BỊ NGOẠI VI (STM32F407)

Kho học liệu học phần **Kỹ thuật điều khiển thiết bị ngoại vi** (*Peripheral Device Control*, mã học phần **`5505405`**, 3 tín chỉ = 45 tiết trên lớp + 90 tiết tự học) dành cho sinh viên khối ngành Kỹ thuật Điện – Điện tử, Điện tử – Viễn thông và Kỹ thuật Máy tính (đã hoàn thành học phần tiên quyết *Vi điều khiển STM32* đến mức cơ bản) — gồm **12 Chương lý thuyết** (kèm Phần mở đầu & Phụ lục tra cứu) và **15 Bài thực hành Lab** xoay quanh **Dự án trục xuyên suốt: Hệ thống Giám sát và Báo động Nhà Thông minh (*Smart Home System*)** trên bo mạch **STM32 F4VE (`STM32F407VET6`)**.

> **Quy định học phần & chuẩn phần cứng:**
> - **Bo mạch thực hành chuẩn:** Kit **STM32 F4VE (`STM32F407VET6` Black Board)** — lõi ARM Cortex-M4F `168 MHz`, `512 KB` Flash, `192 KB` SRAM, thạch anh `HSE = 8 MHz` & `LSE = 32.768 kHz`; 2 LED `D1 (PA6)`, `D3 (PA7)` chế độ **Sink (Active-LOW)**; 2 nút `K0 (PE4)`, `K1 (PE3)` **Active-LOW** và `WK_UP (PA0)` **Active-HIGH**; cổng Serial `J6 (PA9/PA10)` và khe thẻ MicroSD `U5 (SDIO 4-bit: PC8–PC12, PD2)`.
> - **Quy định tham gia:** Sinh viên bắt buộc mang theo **máy tính cá nhân** và **bộ kit thực hành** trong các buổi thí nghiệm, nộp báo cáo/mã nguồn lên **LMS** đúng thời hạn và hoàn thành đầy đủ chuỗi bài Lab như điều kiện bắt buộc để bảo vệ **Đồ án cuối kỳ (*Capstone Project*)**.

## 1. [`Ly_Thuyet/`](Ly_Thuyet/) — Giáo trình lý thuyết (12 Chương + Mở đầu & Phụ lục)
- [Phần mở đầu – Lời nói đầu, chuẩn đầu ra, quy định & chuẩn phần cứng STM32 F4VE](Ly_Thuyet/00_Phan_Mo_Dau.md)
- **Phần I. Nền tảng hệ thống, Giao tiếp máy tính & Xử lý tín hiệu thời gian thực:**
  - [Chương 1 – Tổng quan hệ thống](Ly_Thuyet/Chuong_01_Tong_Quan_He_Thong.md)
  - [Chương 2 – Cơ sở truyền thông nối tiếp và giao tiếp máy tính (UART)](Ly_Thuyet/Chuong_02_Truyen_Thong_Noi_Tiep_UART.md)
  - [Chương 3 – Quản lý thời gian và đo lường tín hiệu tương tự (ADC)](Ly_Thuyet/Chuong_03_Quan_Ly_Thoi_Gian_Va_Tin_Hieu_ADC.md)
- **Phần II. Kiến trúc phần mềm nhúng & Giao tiếp các bus ngoại vi vi mạch:**
  - [Chương 4 – Máy trạng thái hữu hạn (FSM), bàn phím ma trận và đồng hồ thời gian thực (RTC)](Ly_Thuyet/Chuong_04_May_Trang_Thai_FSM_Va_RTC.md)
  - [Chương 5 – Mô-đun hóa mã nguồn phần mềm hệ thống nhúng (Chuẩn MISRA-C)](Ly_Thuyet/Chuong_05_Mo_Dun_Hoa_Phan_Mem_Nhung.md)
  - [Chương 6 – Màn hình hiển thị và các chuẩn giao tiếp vi mạch (I2C, 1-Wire, SPI)](Ly_Thuyet/Chuong_06_Man_Hinh_LCD_Bus_I2C_Va_SPI.md)
- **Phần III. Cơ cấu chấp hành công suất, Điều khiển PWM, Âm thanh & Lưu trữ:**
  - [Chương 7 – Điều khiển động cơ DC bằng Relay và cơ chế ngắt thời gian thực (NVIC/EXTI)](Ly_Thuyet/Chuong_07_Dieu_Khien_Dong_Co_DC_Relay_Va_Ngat.md)
  - [Chương 8 – Quản lý thời gian nâng cao, PWM, hồi tiếp âm và phát âm thanh thoại](Ly_Thuyet/Chuong_08_PWM_Hoi_Tiep_Am_Va_Am_Thanh.md)
  - [Chương 9 – Lưu trữ tệp tin trên thẻ nhớ MicroSD (FatFS) và quản lý mã nguồn (Git)](Ly_Thuyet/Chuong_09_Luu_Tru_The_Nho_SD_Va_Git.md)
- **Phần IV. Kết nối không dây IoT & Tích hợp dự án hệ thống:**
  - [Chương 10 – Truyền thông không dây Bluetooth Low Energy (BLE) với điện thoại](Ly_Thuyet/Chuong_10_Truyen_Thong_BLE_Smartphone.md)
  - [Chương 11 – Máy chủ Web nhúng qua kết nối Wi-Fi và giao thức HTTP](Ly_Thuyet/Chuong_11_May_Chu_Web_Nhung_Wi_Fi.md)
  - [Chương 12 – Thiết kế và hiện thực hóa dự án hệ thống nhúng (Capstone Project)](Ly_Thuyet/Chuong_12_Thiet_Ke_Va_Hien_Thuc_Hoa_Du_An.md)
- [Phần phụ lục – Đặc tả chân Kit STM32 F4VE, cài đặt công cụ, công thức, xử lý lỗi & thuật ngữ](Ly_Thuyet/13_Phan_Phu_Luc.md)

## 2. [`Thuc_Hanh/`](Thuc_Hanh/) — Hệ thống bài thực hành Lab (Lab 01 – Lab 15 & Đồ án cuối kỳ)
Chứa trực tiếp 15 bài thí nghiệm phần cứng – phần mềm cùng đề bài và Rubric đánh giá đồ án kết thúc học phần:
- [LAB 01: Khởi động hệ thống Smart Home – GPIO nâng cao và Flash ART Accelerator](Thuc_Hanh/Lab_01_Khoi_Dong_Smart_Home_GPIO_ART.md)
- [LAB 02: Truyền thông UART nâng cao và giao tiếp máy tính PC](Thuc_Hanh/Lab_02_UART_Nang_Cao_PC_Communication.md)
- [LAB 03: Quản lý thời gian không chặn và thu thập tín hiệu cảm biến ADC](Thuc_Hanh/Lab_03_ADC_Non_Blocking_Buzzer.md)
- [LAB 04: Máy trạng thái hữu hạn (FSM), bàn phím ma trận 4×4 và đồng hồ RTC](Thuc_Hanh/Lab_04_FSM_Matrix_Keypad_RTC.md)
- [LAB 05: Mô-đun hóa phần mềm nhúng và tối ưu kiến trúc mã nguồn chuẩn công nghiệp](Thuc_Hanh/Lab_05_Mo_Dun_Hoa_Phan_Mem_MISRA_C.md)
- [LAB 06: Màn hình ký tự LCD qua bus song song và bus nối tiếp I2C (PCF8574)](Thuc_Hanh/Lab_06_LCD1602_Parallel_GPIO_I2C_PCF8574.md)
- [LAB 07: Chuẩn giao tiếp 1-Wire và cảm biến nhiệt độ số chính xác cao DS18B20](Thuc_Hanh/Lab_07_Giao_Tiep_1Wire_Cam_Bien_DS18B20.md)
- [LAB 08: Chuẩn giao tiếp đồng bộ SPI và màn hình đồ họa OLED (SSD1306)](Thuc_Hanh/Lab_08_Giao_Tiep_SPI_Man_Hinh_OLED_SSD1306.md)
- [LAB 09: Điều khiển động cơ DC đảo chiều qua Relay và cơ chế ngắt ngoài EXTI (NVIC)](Thuc_Hanh/Lab_09_Dieu_Khien_Dong_Co_DC_Relay_EXTI.md)
- [LAB 10: Khối Timer nâng cao, băm xung PWM đa kênh và vòng điều khiển hồi tiếp âm](Thuc_Hanh/Lab_10_PWM_Timer_RGB_Hoi_Tiep_Quang_Tro_LDR.md)
- [LAB 11: Phát âm thanh thoại cảnh báo bằng PWM tốc độ cao và mạch lọc tích phân RC](Thuc_Hanh/Lab_11_Phat_Am_Thanh_Thoai_PWM_Loc_RC.md)
- [LAB 12: Lưu trữ hệ thống tệp tin trên thẻ nhớ SD (FatFS) và quản lý mã nguồn bằng Git](Thuc_Hanh/Lab_12_Luu_Tru_The_Nho_SD_FatFS_Git.md)
- [LAB 13: Truyền thông không dây Bluetooth Low Energy (BLE) với điện thoại thông minh](Thuc_Hanh/Lab_13_Khong_Day_BLE_Smartphone_App.md)
- [LAB 14: Máy chủ Web nhúng (Embedded Web Server) qua Wi-Fi ESP8266 và giao thức HTTP](Thuc_Hanh/Lab_14_May_Chu_Web_Nhung_WiFi_ESP8266.md)
- [LAB 15: Tích hợp hệ thống nhúng Capstone Project – Nhà thông minh đa ngoại vi STM32F407](Thuc_Hanh/Lab_15_Tich_Hop_Capstone_Smart_Home_System.md)
- [Đề bài tập kết thúc học phần (Capstone Project Smart Home)](Thuc_Hanh/De_Bai_Tap_Ket_Thuc_Hoc_Phan.md)

## 3. [`skills/`](skills/) — Bộ Skill chuẩn hóa biên soạn giáo trình & vẽ sơ đồ kỹ thuật
Chứa bản đóng gói hoàn chỉnh 2 skill chuẩn (`engineering-curriculum-author` và `technical-diagram-drawer`) dùng để duy trì thống nhất văn phong sách giáo khoa, chuẩn kiểm định kỹ thuật 4 vòng và chuẩn sơ đồ minh họa kỹ thuật sắc nét.
