# PHẦN MỞ ĐẦU: KỸ THUẬT ĐIỀU KHIỂN THIẾT BỊ NGOẠI VI TRÊN ARM CORTEX-M4 (STM32F407)

## 1. Lời nói đầu
Trong kỹ thuật Hệ thống Nhúng và Điện tử Công nghiệp hiện đại, giá trị cốt lõi của một thiết bị thông minh nằm ở khả năng **ghép nối, điều khiển và phối hợp tin cậy giữa vi điều khiển trung tâm với hàng loạt thiết bị ngoại vi thực tế**: từ cảm biến số/tương tự, bàn phím ma trận, màn hình ký tự/đồ họa, động cơ công suất, mạch âm thanh cho tới thẻ nhớ lưu trữ và truyền thông không dây `BLE`/`Wi-Fi`.

Giáo trình **Kỹ thuật điều khiển thiết bị ngoại vi** (mã học phần **`5505405`**, 3 tín chỉ = `20 LT + 8 BT + 11 TH + 6 PBL` = 45 tiết trên lớp + 90 tiết tự học) được biên soạn theo định hướng **học tập qua dự án (*Project-Based Learning — PBL*)** tham khảo chuẩn sư phạm quốc tế *Arm Education Media*, triển khai nhất quán trên nền tảng phần cứng **STM32 F4VE (`STM32F407VET6`)**. Thay vì học rời rạc từng ngoại vi, sinh viên sẽ tiến hóa liên tục **một Dự án trục duy nhất xuyên suốt 12 chương: Hệ thống Giám sát, Điều khiển và Báo động Nhà Thông minh (*Smart Home System*)**.

## 2. Đối tượng và phạm vi sử dụng
- **Đối tượng:** Sinh viên năm thứ ba khối ngành Kỹ thuật Điện – Điện tử, Công nghệ Kỹ thuật Điện tử – Viễn thông và Kỹ thuật Máy tính **đã hoàn thành học phần tiên quyết** (*Vi điều khiển*) (nắm vững kiến trúc cơ bản ARM Cortex-M4, ngôn ngữ C nhúng, cấu hình GPIO, Timer và UART đơn giản trên STM32F407).
- **Phạm vi:** Giáo trình không lặp lại các khái niệm nhập môn vi điều khiển sơ khai mà tập trung vào **kỹ thuật thiết kế hệ thống ghép nối ngoại vi hoàn chỉnh**: tương thích mức logic 3.3V–5V, mạch đệm công suất Transistor/Relay, lập trình không chặn (*Non-blocking*), máy trạng thái hữu hạn (*FSM*), kiến trúc phần mềm phân tầng chuẩn công nghiệp (*MISRA-C*), các bus truyền thông vi mạch (`UART`, `I2C`, `1-Wire`, `SPI`, `SDIO`), điều khiển hồi tiếp âm `PWM`, âm thanh `PWM Audio`, lưu trữ `FatFS`, `Git` và kết nối `BLE`/`Wi-Fi Web Server`.

## 3. Mục tiêu học tập và Chuẩn đầu ra học phần
Sau khi hoàn thành học phần, sinh viên có khả năng:
1. **CLO1 (Nền tảng lý thuyết & giao thức):** Phân tích được nguyên lý ghép nối điện tử, định thời thời gian thực, các chuẩn truyền thông nối tiếp (`UART`, `I2C`, `1-Wire`, `SPI`, `SDIO`) và kết nối không dây (`BLE`, `Wi-Fi/HTTP`) trên vi điều khiển `STM32F407VET6`.
2. **CLO2 (Thiết kế & bố trí phần cứng):** Lập quy hoạch sơ đồ chân không xung đột trên bo mạch **STM32 F4VE**, thiết kế và tính toán chính xác các tầng mạch ghép nối cảm biến, chỉ thị LED, mạch đệm công suất Transistor/Relay, mạch lọc RC và cân đối nguồn nuôi nhiều mức điện áp (`3.3V` / `5V` / `12V`).
3. **CLO3 (Lập trình & tối ưu phần mềm nhúng):** Xây dựng phần mềm điều khiển ngoại vi đa nhiệm không chặn theo mô hình `FSM`, phân tầng mô-đun theo chuẩn `MISRA-C`, khai thác hiệu quả thư viện `STM32Cube HAL` kết hợp tối ưu thanh ghi nguyên tử (`IDR`/`BSRR`), quản lý mã nguồn với `Git`.
4. **CLO4 (Tích hợp hệ thống & làm việc nhóm):** Thiết kế, lắp ráp, kiểm thử, gỡ lỗi và bảo vệ hoàn chỉnh sản phẩm mẫu **Hệ thống Smart Home đa ngoại vi** đáp ứng đầy đủ các chỉ tiêu kỹ thuật và an toàn vận hành.

## 4. Hướng dẫn sử dụng giáo trình và quy định tham gia học phần
- **Cấu trúc đồng bộ Lý thuyết – Thực hành:** 12 Chương lý thuyết trong [`Ly_Thuyet/`](README.md) liên kết trực tiếp với 15 Bài thí nghiệm trong [`Thuc_Hanh/`](../Thuc_Hanh/README.md). Mỗi chương gồm đầy đủ: Mục tiêu & CĐR → Cơ sở lý thuyết & công thức → Phân tích bài toán & bố trí phần cứng trên kit F4VE → Hiện thực hóa mã nguồn → Phân tích chuyên sâu (*Under the Hood*) & *Case Study* → Tóm tắt, câu hỏi ôn tập và bài tập thiết kế.
- **Quy định thực hành bắt buộc:**
  - Sinh viên đọc trước chương lý thuyết và sơ đồ chân trước khi vào phòng thí nghiệm.
  - Sinh viên mang theo **máy tính cá nhân** (đã cài `STM32CubeIDE` / `Keil MDK`, `STM32CubeMX`, `Git`) và **kit STM32 F4VE** mỗi buổi thực hành; nộp báo cáo đo kiểm và mã nguồn lên **LMS** đúng hạn.
  - Hoàn thành chuỗi bài Lab và bài tập tự nghiên cứu là điều kiện bắt buộc để tham gia **bảo vệ Đồ án cuối kỳ (*Capstone Project*)**.

## 5. Chuẩn phần cứng Kit STM32 F4VE và Quy hoạch Dự án trục Smart Home
- **Vi điều khiển chuẩn:** `STM32F407VET6` (LQFP-100, **512 KB Flash**, 192 KB SRAM, 4 KB Backup SRAM, `SYSCLK = 168 MHz` từ thạch anh `HSE = 8 MHz`, `APB1 = 42 MHz`, `APB2 = 84 MHz`).
- **Tài nguyên hàn sẵn trên bo F4VE:**
  - LED `D1 (PA6)`, `D3 (PA7)` — **Sink (Active-LOW: xuất `0` = Sáng)**.
  - Nút nhấn `K0 (PE4)`, `K1 (PE3)` — **Active-LOW (Pull-up nội)**; nút `WK_UP (PA0)` — **Active-HIGH (Pull-down)**.
  - Cổng Serial `J6` (`PA9` TX, `PA10` RX — `USART1`), khe thẻ MicroSD `U5` (`SDIO 4-bit: PC8–PC12, PD2`), bộ nhớ SPI Flash `U3` `W25Q16JV` (`PB0` `/CS`, `PB3–PB5`), thạch anh RTC `LSE 32.768 kHz` (`PC14/PC15`) + khay pin `CR1220`.
- **Cảnh báo an toàn nguồn `+5V` đặc thù của bo F4VE:** Các chân `+5V` trên Header `J2` và `J6` nối trực tiếp tới nguồn `+5V` của cổng Mini-USB **không có diode bảo vệ** — tuyệt đối **không cấp đồng thời nguồn `+5V` ngoài khi đang cắm cáp USB với máy tính**.
- **Quy hoạch chân tổng thể không xung đột (Ch. 1 – Ch. 12):** Xem bảng đầy đủ tại [Phụ lục A](13_Phan_Phu_Luc.md#phụ-lục-a-đặc-tả-và-sơ-đồ-chân-kit-stm32-f4ve-stm32f407vet6).
