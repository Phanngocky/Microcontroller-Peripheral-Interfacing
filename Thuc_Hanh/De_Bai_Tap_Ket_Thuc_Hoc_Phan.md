# BÀI TẬP KẾT THÚC HỌC PHẦN: KỸ THUẬT ĐIỀU KHIỂN THIẾT BỊ NGOẠI VI

> **Lưu ý phát hành:** Đề bài áp dụng cho đồ án cuối kỳ (*Capstone Project*) triển khai trên bo mạch **STM32 F4VE (`STM32F407VET6`)**. Rubric chấm điểm chi tiết đã công bố từ đầu học phần tại [`README.md#rubric-đánh-giá-project-cuối-kỳ`](README.md#rubric-đánh-giá-project-cuối-kỳ).

**Tên đồ án:** Thiết kế và hiện thực hóa **Hệ thống Giám sát, Điều khiển và Báo động Nhà Thông minh (*Smart Home Embedded System*)** đa ngoại vi trên nền tảng `STM32F407VET6`.

---

## 1. Yêu cầu nền tảng phần cứng và quy ước hệ thống

- **Bộ điều khiển trung tâm:** Kit **STM32 F4VE (`STM32F407VET6`)**, `SYSCLK = 168 MHz`, tuân thủ bảng quy hoạch chân không xung đột tại [Phụ lục A](../Ly_Thuyet/13_Phan_Phu_Luc.md#phụ-lục-a-đặc-tả-và-sơ-đồ-chân-kit-stm32-f4ve-stm32f407vet6).
- **An toàn nguồn nuôi:** Tách riêng miền nguồn logic `3.3 V` (MCU, OLED, cảm biến số, SD, BLE/Wi-Fi), miền nguồn phụ trợ `5 V` (còi Buzzer, cuộn hút Relay, LCD 16×2) và miền nguồn động lực `12 V` (động cơ DC cổng) với điểm nối Mass chung (*Star Grounding*); tuyệt đối không cấp `+5V` ngoài đồng thời khi cắm cáp USB máy tính vào bo F4VE.
- **Kiến trúc phần mềm:** Tổ chức phân tầng mô-đun (`App / Services / Drivers / HAL`), không sử dụng vòng lặp chặn `HAL_Delay()` trong vòng lặp điều khiển chính; quản lý mã nguồn bằng `Git`.

---

## 2. Yêu cầu thực hiện theo 5 phiên bản lũy tiến

### Version 1 – Giám sát an toàn, Giải mã và Giao tiếp PC Console (2,5 điểm)
- Đọc liên tục cảm biến khí gas (`PE2` / `ADC1_IN12 PC2`), cảm biến nhiệt độ (`PE5` / `LM35 PC1` hoặc `DS18B20 PC4`) và quang trở `LDR` (`PC3`).
- Hiện thực hóa máy trạng thái báo động có chốt (*Latching Alarm*), giải mã xác thực bằng nút nhấn/bàn phím ma trận 4×4 (`PE7–PE14`), đếm số lần nhập sai (`>= 5` lần khóa cứng an toàn) và xuất cảnh báo LED + còi Buzzer qua mạch đệm NPN (`PE6`).
- Cung cấp giao diện giám sát & cấu hình ngưỡng cảnh báo hai chiều qua `USART1` (`J6: PA9/PA10`, `115200-8N1`).

### Version 2 – Hiển thị HMI đa màn hình & Đồng hồ thời gian thực RTC (2,0 điểm)
- Hiển thị thông số môi trường (Nhiệt độ, Mức Gas, Ánh sáng), trạng thái hệ thống và giờ–ngày thực từ khối `RTC` (`LSE 32.768 kHz`) lên màn hình `LCD 16×2` qua `I2C1` (`PB6/PB7`) hoặc màn hình đồ họa `OLED SSD1306` qua `SPI2` (`PB12–PB15, PD8`).
- Cho phép cài đặt thời gian `RTC` và xem lịch sử các sự kiện gần nhất qua giao diện menu.

### Version 3 – Cơ cấu chấp hành cổng tự động, Ngắt khẩn cấp & Điều khiển PWM (2,0 điểm)
- Điều khiển động cơ DC đóng/mở cổng qua 2 Relay (`PD5`, `PD6`) có bảo vệ khóa chéo phần mềm và diode dập xung.
- Tích hợp ngắt ngoài `EXTI` ưu tiên cao cho cảm biến chuyển động `PIR` (`PD3`) và nút **Dừng khẩn cấp** (`PD4`, `Preemption Priority = 0`, dừng động cơ `< 1 ms`).
- Điều khiển tự động độ sáng đèn chiếu sáng `LED RGB` (`TIM4 PWM: PD12–PD14`) theo vòng hồi tiếp âm từ quang trở `LDR` và phát âm thanh cảnh báo qua `TIM1 PWM Audio` (`PA8`) + mạch lọc `RC`.

### Version 4 – Lưu trữ nhật ký MicroSD FatFS & Kết nối không dây IoT (2,0 điểm)
- Ghi nhật ký sự kiện kèm dấu thời gian thực (`event_log.csv`) lên khe thẻ nhớ `MicroSD` tích hợp (`U5`, `SDIO 4-bit: PC8–PC12, PD2`) bằng thư viện `FatFS`, đảm bảo `f_sync()`/`f_close()` chống hỏng tệp.
- Tích hợp ít nhất **01 kênh không dây**: điều khiển/giám sát qua điện thoại bằng `BLE` (`USART3: PB10/PB11`) hoặc giao diện **Embedded Web Server** qua `Wi-Fi ESP8266` (`USART6: PC6/PC7`).

### Version 5 – Tích hợp hoàn chỉnh, Cân đối công suất & Kiểm thử hệ thống (1,5 điểm)
- Tích hợp trọn vẹn 4 phiên bản trên một hệ thống phần cứng hoàn chỉnh hoạt động liên tục ổn định tối thiểu 15 phút không treo/reset ngẫu nhiên.
- Lập bảng phân tích cân đối công suất (*Power Budget*), sơ đồ đấu nối hoàn chỉnh và kịch bản kiểm thử các tình huống lỗi (rút cảm biến, mất kết nối bus, nhập sai mã 5 lần, nhấn dừng khẩn cấp).

---

## 3. Sản phẩm cần nộp

Sinh viên (theo nhóm 2–3 sinh viên) đóng gói và nộp lên hệ thống LMS trước buổi bảo vệ:
1. **Sản phẩm phần cứng thực tế** lắp gọn trên bo mạch/breadboard cố định chạy trên kit **STM32 F4VE**.
2. **Kho mã nguồn Git** (`.c`/`.h`, file `.ioc` CubeMX, có lịch sử commit phân chia nhiệm vụ rõ ràng).
3. **Báo cáo kỹ thuật (PDF):** Sơ đồ khối, bảng phân bổ chân, tính toán linh kiện, lưu đồ FSM, bảng Power Budget và kết quả đo kiểm.
4. **Video demo (3–5 phút)** minh họa đủ các kịch bản vận hành và xử lý sự cố.

---

## 4. Đánh giá

| Nội dung | Điểm tối đa |
| :--- | :---: |
| Sản phẩm Project ($P1$) | **10,0** |
| Vấn đáp, bảo vệ sản phẩm cá nhân ($P2.1$) | **8,0** |
| Sáng tạo, mở rộng và cải tiến ($P2.2$) | **2,0** |
| **Điểm đánh giá cá nhân ($P2$)** | **10,0** |

Điểm cuối cùng:

$$
P = rac{P1 + P2}{2}
$$

Chi tiết các tiêu chí chấm điểm và thang mức độ xem tại [Rubric đánh giá Project cuối kỳ](README.md#rubric-đánh-giá-project-cuối-kỳ).
