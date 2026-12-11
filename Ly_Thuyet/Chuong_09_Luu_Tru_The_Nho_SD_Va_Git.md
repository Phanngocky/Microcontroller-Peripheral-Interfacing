# CHƯƠNG 9: LƯU TRỮ TỆP TIN TRÊN THẺ NHỚ SD & QUẢN LÝ KHO PHẦN MỀM (GIT) TRÊN STM32F407
*(Biên soạn dựa trên Chapter 9: File Storage on SD Cards and Usage of Software Repositories - Arm Education Textbook, hiệu chỉnh chuyên sâu cho STM32F407)*

---

## 9.1. MỤC TIÊU CỦA CHƯƠNG
- **Bối cảnh kiến thức:** Sinh viên đã thành thạo giao thức nối tiếp SPI ở Chương 6; chương này nâng lên việc tích hợp một tầng phần mềm trung gian (Middleware) hoàn chỉnh: **Hệ thống tập tin FatFS** để đọc/ghi tệp tin trên Thẻ nhớ SD dung lượng lớn, xây dựng tính năng **Nhật ký Sự kiện Nhúng (Embedded Data Logging)**, đồng thời trang bị phương pháp luận quản trị phiên bản mã nguồn chuyên nghiệp bằng **Git CLI** trong các dự án kỹ thuật nhúng.
- **Mục tiêu chi tiết:**
  1. **Lý thuyết Thẻ nhớ & Chuẩn Giao tiếp SPI Mode:** Nắm vững cấu trúc vật lý của thẻ MicroSD (NAND Flash, Controller, Sector 512 bytes), trình tự gửi lệnh khởi tạo chuẩn SD Card (`CMD0`, `CMD8`, `ACMD41`, `CMD58`), chuyển đổi linh hoạt tần số xung nhịp SPI từ thấp (< 400 kHz) sang cao (10.5 Mbps).
  2. **Kiến trúc Hệ thống Tập tin FAT & Middleware FatFS:**
     - Phân tích cấu trúc phân vùng FAT32: Master Boot Record (MBR), Boot Sector, Bảng chỉ mục FAT1/FAT2, Thư mục gốc (Root Directory) và Cụm dữ liệu (Clusters).
     - Nắm vững kiến trúc phân tầng của thư viện FatFS (Tác giả ChaN): Tầng ứng dụng, tầng API tập tin (`ff.c`), và tầng điều khiển đĩa cấp thấp (`diskio.c`).
  3. **Thiết kế Mạch & Phân Bổ Chân Phần Cứng:** Ghép nối khe cắm thẻ MicroSD với vi điều khiển STM32F407 qua khối `SPI2` (`PB12` CS, `PB13` SCK, `PB14` MISO, `PB15` MOSI).
  4. **Lập trình Ứng dụng Thực tế (Examples 9.1 – 9.4):**
     - Tạo tệp nhật ký `alarm_log.csv` và ghi nối dữ liệu định dạng bảng tính khi phát hiện báo động.
     - Duyệt danh sách tệp tin trong thư mục và truyền tệp nhật ký lên máy tính PC qua UART.
  5. **Quản lý Phiên bản Phần mềm Nhúng Bằng Git:** Nắm vững quy trình làm việc cục bộ và từ xa với Git CLI, thiết lập `.gitignore` chuẩn cho STM32CubeIDE và chiến lược phân nhánh tính năng (Feature Branching).

---

## 9.2. CƠ SỞ LÝ THUYẾT CHUYÊN SÂU

### 9.2.1. Cấu Trúc Vật Lý Thẻ Nhớ SD và Giao Diện SPI Mode
Thẻ nhớ Secure Digital (SD / MicroSD) tích hợp chip nhớ bán dẫn NAND Flash cùng một bộ vi điều khiển (On-card Flash Controller) đảm nhận việc phân phối đều hao mòn ô nhớ (Wear Leveling), quản lý khối lỗi (Bad Block Management) và thực thi giao thức truyền thông.

Thẻ nhớ hỗ trợ hai chế độ giao tiếp:
1. **Chế độ SD Bus (1-bit hoặc 4-bit):** Giao thức độc quyền của SD Association, tốc độ cực cao, sử dụng khối ngoại vi `SDIO` phần cứng.
2. **Chế độ SPI Bus Mode (1-bit):** Chuẩn giao thức mở, tốc độ vừa phải, cho phép mọi vi điều khiển có khối SPI kết nối trực tiếp chỉ bằng 4 dây dẫn.

<p align="center"><img src="assets/ch09/fig09_03_trinh_tu_khoi_tao_sd_va_mach_ghep_noi.png" alt="Trình tự bắt tay khởi tạo thẻ MicroSD CMD0 đến CMD58 và sơ đồ đấu nối SPI2 SDIO" width="780"/></p>
<p align="center"><em>Hình 9.3: Trình tự bắt tay khởi tạo thẻ nhớ MicroSD (CMD0 → CMD8 → ACMD41 → CMD58) và sơ đồ ghép nối phần cứng qua SPI2 hoặc khe thẻ SDIO U5 tích hợp trên kit F4VE.</em></p>

> [!IMPORTANT]
> **Quy tắc chuyển đổi tần số xung nhịp SPI:**  
> Trong quá trình khởi tạo (Bước 1 – 5), chuẩn kỹ thuật thẻ SD quy định xung nhịp Clock bắt buộc phải **< 400 kHz**. Sau khi thẻ phản hồi sẵn sàng, vi điều khiển mới được phép chuyển bộ chia Baudrate Prescaler của SPI lên tần số cao (10.5 MHz – 20 MHz) để đạt thông lượng đọc ghi cao.

---

### 9.2.2. Cấu Trúc Hệ Thống Tập Tin FAT32 (File Allocation Table)

<p align="center"><img src="assets/ch09/fig09_01_cau_truc_fat32_va_chong_phan_mem_fatfs.png" alt="Cấu trúc phân vùng hệ thống tệp FAT32 và kiến trúc Middleware FatFS 4 tầng trên STM32F407" width="780"/></p>
<p align="center"><em>Hình 9.1: Cấu trúc phân vùng FAT32 trên thẻ nhớ MicroSD (MBR, VBR, FAT1/2, Data Clusters) và chồng phần mềm Middleware FatFS 4 tầng trên STM32F407.</em></p>

Khi thẻ nhớ có dung lượng từ 4GB – 32GB, định dạng tiêu chuẩn quốc tế là **FAT32**:

1. **Sector vật lý (Physical Sector):** Đơn vị phần cứng nhỏ nhất có thể đọc/ghi trên thẻ nhớ, luôn cố định là **512 bytes**.
2. **Cụm dữ liệu (Cluster / Allocation Unit):** Đơn vị cấp phát tệp tin nhỏ nhất của hệ điều hành, gồm một lũy thừa của 2 các Sector liên tiếp (ví dụ: $1\text{ Cluster} = 8\text{ Sectors} = 4096\text{ bytes} = 4\text{ KB}$).
3. **Bảng FAT (File Allocation Table):** Là một mảng các phần tử 32-bit (trong đó 28-bit dùng đánh địa chỉ). Mỗi phần tử đại diện cho một Cluster tương ứng trên đĩa:
   - Giá trị `0x00000000`: Cluster đang rỗng.
   - Giá trị `0x00000002` – `0x0FFFFFEF`: Số hiệu của Cluster kế tiếp trong tệp tin (Chuỗi liên kết Cluster Chain).
   - Giá trị `0x0FFFFFF8` – `0x0FFFFFFF`: Đánh dấu kết thúc tệp tin (End of File - EOF).
4. **Thư mục (Directory Entry):** Mỗi tệp tin hoặc thư mục con chiếm một khối 32 bytes mô tả: Tên tệp (8 ký tự), Phần mở rộng (3 ký tự), Thuộc tính (Read-only, Hidden, Directory), Thời gian tạo/sửa đổi (Mốc giờ RTC), Kích thước tệp (bytes), và Số hiệu Cluster bắt đầu.

---

### 9.2.3. Kiến Trúc Middleware FatFS Trên Hệ Thống Nhúng
FatFS là một thư viện phần mềm trung gian mã nguồn mở cực kỳ nổi tiếng của tác giả **ChaN**, được thiết kế chuyên biệt cho các bộ vi điều khiển tài nguyên hạn chế:

#### Cơ chế bộ đệm Sector RAM và Nguy cơ Hỏng Tệp Tin:
- Để tối ưu hóa tốc độ và giảm hao mòn Flash, thư viện FatFS sử dụng một vùng đệm tạm **Sector Buffer (512 bytes)** trong bộ nhớ SRAM của STM32F407.
- Khi người dùng gọi hàm `f_printf()` hoặc `f_write()`, dữ liệu **chỉ mới được ghi vào bộ đệm RAM** của vi điều khiển chứ chưa được nạp vào thẻ nhớ vật lý.
- Chỉ khi bộ đệm đầy 512 bytes, hoặc khi chương trình gọi hàm `f_sync()` / `f_close()`, dữ liệu và bảng chỉ mục FAT mới được ghi thực sự xuống thẻ nhớ.
- → **Nếu người dùng rút thẻ nhớ đột ngột hoặc ngắt nguồn vi điều khiển khi chưa gọi `f_close()`, bảng FAT sẽ không được cập nhật, dẫn đến hiện tượng tệp tin có dung lượng 0-byte hoặc hỏng toàn bộ hệ thống tệp tin!**

---

### 9.2.4. Cơ Sở Lý Thuyết Quản Lý Phiên Bản Mã Nguồn Bằng Git CLI

<p align="center"><img src="assets/ch09/fig09_02_luong_lam_viec_git_va_chot_buffer_sd.png" alt="Quy trình quản lý mã nguồn 4 vùng Git CLI, quy tắc .gitignore STM32 và trình tự chốt log SD" width="780"/></p>
<p align="center"><em>Hình 9.2: Quy trình làm việc 4 vùng Git CLI, quy tắc .gitignore chuẩn cho dự án STM32 và trình tự chốt bộ đệm an toàn chống hỏng phân vùng FAT32.</em></p>

Trong kỹ thuật phần mềm nhúng chuyên nghiệp, mã nguồn phải được lưu trữ lịch sử thay đổi để đảm bảo truy vết lỗi, hỗ trợ làm việc nhóm và bảo vệ tài sản trí tuệ.

```
[ Working Directory ] --(git add)--> [ Staging Area ] --(git commit)--> [ Local Repository ] --(git push)--> [ Remote GitHub ]
```

#### Vai trò của tệp `.gitignore` trong dự án STM32CubeIDE:
Mỗi lần biên dịch (Build Project), trình biên dịch GCC sinh ra hàng trăm tệp tin nhị phân trung gian: Tệp đối tượng (`.o`), tệp phụ thuộc (`.d`), tệp liên kết bản đồ (`.map`), tệp nhị phân thực thi (`.elf`, `.hex`, `.bin`).
- Các tệp này chiếm dung lượng hàng chục Megabytes nhưng có thể tái tạo bất kỳ lúc nào chỉ bằng 1 nút nhấn Build.
- Nếu đẩy các tệp nhị phân này lên Git, kho lưu trữ sẽ phình to nhanh chóng và thường xuyên gây xung đột mã nguồn (Merge Conflict) không thể giải quyết được.
- → Tệp `.gitignore` đóng vai trò người gác cổng, hướng dẫn Git chỉ theo dõi các tệp mã nguồn gốc (`.c`, `.h`, `.ioc`, `Makefile`, `.ld`) và bỏ qua toàn bộ các thư mục tạm `Debug/`, `Release/`.

---

### 9.2.5. So Sánh Giao Diện SPI Mode vs. SDIO 4-bit Trên Kit STM32 F4VE và Tập Lệnh Lõi SD

Trên vi điều khiển STM32F407VET6 (đặc biệt trên bo mạch **STM32 F4VE** có sẵn khe thẻ MicroSD `U5`), thẻ nhớ hỗ trợ đồng thời hai chế độ giao tiếp vật lý khác biệt lớn về băng thông và độ phức tạp:

| Tiêu chí so sánh | Chế độ SPI Mode (1-bit nối tiếp) | Chế độ SDIO 4-bit phần cứng (Khe `U5` trên F4VE) |
| :--- | :--- | :--- |
| **Chân sử dụng** | 4 dây (`SCK`, `MOSI`, `MISO`, `/CS`) | 6 dây chuyên dụng (`PC8–PC11` D0–D3, `PC12` CLK, `PD2` CMD) |
| **Xung nhịp & Băng thông** | Tối đa ~21 MHz (1 bit/xung → ~1–1.5 MB/s thực tế) | `SDIOCLK` = 48 MHz, chia `/2` = 24 MHz × 4 bit (**tới 12 MB/s lý thuyết**) |
| **Thanh ghi phần cứng chính** | `SPI_CR1`, `SPI_SR`, `SPI_DR` | `SDIO_POWER`, `SDIO_CLKCR`, `SDIO_ARG`, `SDIO_CMD`, `SDIO_RESP1..4`, `SDIO_DCTRL`, `SDIO_FIFO` |
| **Hỗ trợ DMA** | Có (`DMA2` / `DMA1`) | Có (`DMA2_Stream3` / `Stream6` chuyên dụng cho SDIO) |
| **Ứng dụng phù hợp** | Module MicroSD rời cắm breadboard, ghi nhật ký CSV nhẹ | Ghi dữ liệu tốc độ cao, phát âm thanh WAV trực tiếp từ thẻ, đọc tệp HTML lớn |

**Tập lệnh khởi tạo và đọc/ghi Sector cốt lõi của thẻ SD (SD Spec v2.0+):**

| Mã lệnh | Tên lệnh | Tham số chính | Chức năng trong trình tự khởi tạo & truy xuất Sector |
| :---: | :--- | :--- | :--- |
| `CMD0` | `GO_IDLE_STATE` | `0x00000000` (CRC `0x95`) | Đưa thẻ về trạng thái nghỉ Idle và chuyển sang chế độ SPI (khi kéo `/CS = 0`). |
| `CMD8` | `SEND_IF_COND` | `0x000001AA` (CRC `0x87`) | Kiểm tra điện áp hoạt động 2.7–3.6 V và nhận diện thẻ chuẩn SDv2 / SDHC. |
| `CMD55` + `ACMD41` | `SD_SEND_OP_COND` | `HCS = 1` (`0x40000000`) | Khởi động bộ điều khiển nội thẻ SDHC/SDXC cho đến khi nhận phản hồi `0x00` (Ready). |
| `CMD58` | `READ_OCR` | `0x00000000` | Đọc thanh ghi `OCR`, kiểm tra bit `CCS` (`1` = định địa chỉ theo Sector cho thẻ SDHC ≥ 4 GB). |
| `CMD17` | `READ_SINGLE_BLOCK` | Địa chỉ Sector 32-bit | Đọc trọn 1 khối **512 byte** dữ liệu từ thẻ nhớ. |
| `CMD24` | `WRITE_BLOCK` | Địa chỉ Sector 32-bit | Ghi trọn 1 khối **512 byte** dữ liệu (kèm token bắt đầu `0xFE` và chờ thẻ hết bận). |

### 9.2.6. Giải Phẫu Boot Sector FAT32 (512 Byte) và Ví Dụ Tính Toán Thiết Kế

Sector đầu tiên của phân vùng FAT32 chứa **Khối tham số BIOS (BPB — BIOS Parameter Block)** giúp tầng Middleware **FatFS** tự động định vị mọi tệp tin trên thẻ nhớ:

| Độ lệch (Offset) | Kích thước | Trường tham số BPB | Giá trị điển hình (Thẻ 8 GB FAT32) | Ý nghĩa kỹ thuật |
| :---: | :---: | :--- | :---: | :--- |
| `0x0B` | 2 byte | `BPB_BytsPerSec` | `512` (`0x0200`) | Kích thước 1 Sector vật lý chuẩn. |
| `0x0D` | 1 byte | `BPB_SecPerClus` | `8` (hoặc `16`, `64`) | Số Sector trong 1 Cluster (`8 × 512 = 4096 byte = 4 KB`). |
| `0x0E` | 2 byte | `BPB_RsvdSecCnt` | `32` | Số Sector dự trữ trước bảng FAT đầu tiên. |
| `0x10` | 1 byte | `BPB_NumFATs` | `2` | Số bản sao bảng FAT (1 chính + 1 dự phòng chống hỏng). |
| `0x24` | 4 byte | `BPB_FATSz32` | Tùy dung lượng | Số Sector chiếm dụng bởi mỗi bảng FAT32. |
| `0x1FE` | 2 byte | `Signature` | `0x55AA` | Chữ ký xác nhận Boot Sector hợp lệ. |

**Ví dụ tính toán 9.1 (Ngân sách dung lượng thẻ nhớ và hao mòn Flash NAND):** *Hệ thống Smart Home ghi nhật ký sự cố vào tệp `alarm_log.csv`, mỗi dòng dài trung bình `64 byte` (`2026-12-11,22:15:03,GAS_ALARM,TEMP=38.4,ADC=2450\r\n`). Giả sử hệ thống ghi định kỳ `1 bản ghi mỗi 5 phút` liên tục suốt 1 năm (365 ngày). Hãy tính tổng dung lượng lưu trữ trong 1 năm, số Cluster FAT32 (4 KB/Cluster) chiếm dụng và phân tích lợi ích của việc gom 8 bản ghi (512 byte) trước khi gọi `f_sync()`.*

**Lời giải:**
- Tổng số bản ghi trong 1 năm: `N_rec = (60 / 5) × 24 × 365 = 105,120 bản ghi`.
- Tổng dung lượng dữ liệu CSV:

$$
\text{Size}_{\text{1 năm}} = 105{,}120 \times 64\text{ byte} = 6{,}727{,}680\text{ byte} \approx 6.42\text{ MB}
$$

- Số Cluster FAT32 (4096 byte/Cluster) chiếm dụng: `ceil(6,727,680 / 4,096) = 1,643 Clusters` (chỉ chiếm **0.08%** dung lượng thẻ 8 GB).
- **Phân tích hệ số khuếch đại ghi (Write Amplification):** Nếu gọi `f_sync()` sau từng dòng `64 byte`, mỗi lần FatFS phải ghi lại nguyên 1 Sector `512 byte` dữ liệu cộng thêm 1 Sector cập nhật bảng thư mục (1024 byte ghi thực cho 64 byte hữu ích → khuếch đại ghi **16×**). Nếu gom 8 dòng định kỳ (đủ 512 byte) trong bộ đệm RAM rồi mới xả xuống thẻ (và chỉ gọi `f_sync()` ngay lập tức khi có sự cố cháy/gas khẩn cấp), tuổi thọ bộ nhớ Flash NAND của thẻ tăng lên gấp **8 lần** và giảm đáng kể thời gian chiếm dụng bus SPI/SDIO.

---

## 9.3. SƠ ĐỒ NGUYÊN LÝ & SƠ ĐỒ ĐẤU NỐI CHÂN CHI TIẾT

### 9.3.1. Sơ đồ mạch nguyên lý điện tử (Schematics)

---

### 9.3.2. Bảng Phân Bổ Chân Toàn Diện Trên STM32F407 (Master Pinout Table)

| Tên Chân STM32 | Tên Tín Hiệu | Chức Năng Phần Cứng / Alternate Function | Cấu Hình Trên STM32CubeMX | Kết Nối Chân Module Thẻ SD | Mức Điện Áp & Lưu Ý Kỹ Thuật |
| :---: | :---: | :---: | :---: | :--- | :--- |
| `PB12` | `SD_CS` | GPIO_Output | Output Push-Pull, Initial High, Very High Speed | Chân `CS` của khe cắm thẻ | 3.3V, tích cực mức thấp (Active-LOW) |
| `PB13` | `SPI2_SCK` | `SPI2_SCK` (AF5) | Alternate Function Push-Pull, Very High Speed | Chân `SCK` / `CLK` của thẻ | 3.3V, xung nhịp đồng bộ truyền dữ liệu |
| `PB14` | `SPI2_MISO` | `SPI2_MISO` (AF5) | Alternate Function, Bật **Pull-up** nội | Chân `MISO` / `DO` của thẻ | 3.3V, cần trở kéo lên tránh thả nổi khi nhả thẻ |
| `PB15` | `SPI2_MOSI` | `SPI2_MOSI` (AF5) | Alternate Function Push-Pull, Very High Speed | Chân `MOSI` / `DI` của thẻ | 3.3V, đường dữ liệu phát từ STM32 |
| `PA2` | `USART2_TX` | `USART2_TX` (AF7) | Alternate Function Push-Pull | Cổng nạp/gỡ lỗi nối tiếp lên PC | 115200 bps, phục vụ truyền tệp nhật ký |
| `3V3` | `VCC` | Nguồn 3.3V | Nguồn nuôi hệ thống | Chân `VCC` của module thẻ | Dòng tiêu thụ đỉnh của thẻ khi ghi có thể tới 100mA |
| `GND` | `GND` | Mass hệ thống | Mass chung | Chân `GND` của module thẻ | Bắt buộc chung mass |

---

## 9.4. HIỆN THỰC HÓA CHI TIẾT CÁC VÍ DỤ TỪ EXAMPLE 9.1 ĐẾN 9.4 TRÊN STM32F407

### 9.4.1. Cấu hình STM32CubeMX
1. **Khối SPI2:**
   - Vào *Connectivity* → *SPI2*.
   - Mode: **Full-Duplex Master**.
   - Data Size: **8 Bits**, First Bit: **MSB First**.
   - Clock Polarity (CPOL): **Low**, Clock Phase (CPHA): **1 Edge** (Mode 0).
   - Prescaler: Khởi tạo ở **/64** (656 kHz) hoặc cấu hình tự động trong file driver.
2. **Kích hoạt Middleware FATFS:**
   - Vào *Middleware* → *FATFS* → Tích chọn **User-defined**.
   - Set `_USE_MKFS = 1` (Hỗ trợ định dạng), `_MAX_SS = 512` (Sector Size).

---

### 9.4.2. Xây Dựng Từng Khối Chức Năng Lưu Trữ FatFS (Từ Gắn Thẻ Đến Ghi & Truy Xuất)

Thao tác trên hệ thống tệp FAT32 dễ gây hỏng dữ liệu nếu không tuân thủ đúng vòng đời tệp. Ta xây dựng tuần tự **3 khối hàm ngắn độc lập** trước khi tổng hợp ở Mục `9.4.3`:

| Bước | Tên hàm / Khối chức năng | Công năng riêng trong hệ thống Smart Home | Cơ sở lý thuyết áp dụng |
| :---: | :--- | :--- | :--- |
| **Bước 1** | `SD_MountVolume()` (Ex 9.1) | Khởi tạo và gắn phân vùng FAT32 ngay khi cấp nguồn hệ thống. | Khởi tạo thẻ SD (`CMD0..ACMD41`) & đọc Boot Sector BPB. |
| **Bước 2** | `SD_AppendEventCSV()` (Ex 9.2) | Ghi nối 1 dòng sự cố có dấu thời gian và chốt ngay xuống Flash NAND. | Cờ `FA_OPEN_APPEND` & quy tắc bắt buộc `f_close()` xả đệm 512 B. |
| **Bước 3** | `SD_ReadLogToConsole()` (Ex 9.3) | Đọc tuần tự từng dòng nhật ký từ thẻ nhớ gửi lên PC Console kiểm tra. | Đọc đệm theo dòng bằng `f_gets()` tránh tốn SRAM. |
| **Tổng hợp** | Mã nguồn hoàn chỉnh (Ex 9.1–9.4) | Tích hợp ghi/đọc nhật ký tự động vào kịch bản cảnh báo cháy nổ Smart Home. | Phân tầng Application → FatFS → Disk I/O. |

#### Bước 1 (Chức năng khởi động lưu trữ — Ex 9.1): Gắn phân vùng thẻ nhớ FAT32 an toàn

- **Công năng trong hệ thống:** Xác nhận thẻ nhớ MicroSD đã cắm đúng và có định dạng FAT32 hợp lệ trước khi cho phép các mô-đun khác ghi nhật ký.

```c
static FATFS g_sdFs;

uint8_t SD_MountVolume(void)
{
    /* Tham số 1: gắn ngay lập tức (Mount immediately) để kiểm tra lỗi sớm */
    return (f_mount(&g_sdFs, "", 1) == FR_OK) ? 1U : 0U;
}
```

#### Bước 2 (Chức năng ghi hộp đen — Ex 9.2): Ghi nối 1 bản ghi sự cố định dạng CSV

- **Công năng trong hệ thống:** Lưu vĩnh viễn thời điểm, loại sự kiện và nhiệt độ đo được mỗi khi có báo động mà không làm mất lịch sử cũ, tự động chốt dữ liệu tránh mất tệp khi mất điện đột ngột.

```c
uint8_t SD_AppendEventCSV(const char *timeStr, const char *eventName, float tempC)
{
    FIL file;
    if (f_open(&file, "alarm_log.csv", FA_OPEN_APPEND | FA_WRITE) != FR_OK)
        return 0U;

    f_printf(&file, "%s,%s,%.1f\r\n", timeStr, eventName, tempC);
    f_close(&file); /* Xả bộ đệm 512 byte từ SRAM xuống thẻ & cập nhật bảng FAT */
    return 1U;
}
```

#### Bước 3 (Chức năng hậu kiểm — Ex 9.3): Đọc tuần tự từng dòng nhật ký xuất ra UART

- **Công năng trong hệ thống:** Cho phép kỹ sư hoặc chủ nhà xuất toàn bộ lịch sử sự cố lưu trên thẻ MicroSD lên máy tính để phân tích nguyên nhân báo động.

```c
void SD_ReadLogToConsole(void)
{
    FIL file;
    char lineBuf[96];
    if (f_open(&file, "alarm_log.csv", FA_READ) != FR_OK) return;

    while (f_gets(lineBuf, sizeof(lineBuf), &file) != NULL)
    {
        printf("%s", lineBuf);
    }
    f_close(&file);
}
```

### 9.4.3. Tổng Hợp Mã Nguồn Hoàn Chỉnh Của Chương (Examples 9.1 – 9.4)

#### 1. Tạo và Ghi Nối Tệp Nhật Ký Báo Động (Examples 9.1 & 9.2)

**Cơ sở lý thuyết & chu trình thao tác FatFS:** Mọi phiên ghi an toàn lên thẻ nhớ FAT32 tuân thủ nghiêm ngặt 4 bước: gắn phân vùng (`f_mount`), mở tệp ở chế độ nối đuôi (`FA_OPEN_APPEND | FA_WRITE`) để không ghi đè nhật ký cũ, ghi dòng dữ liệu CSV có dấu thời gian (`f_printf`/`f_write`), và bắt buộc đóng tệp (`f_close`) để xả toàn bộ bộ đệm Sector 512 byte từ SRAM xuống Flash NAND thẻ nhớ.

```c
#include "main.h"
#include "fatfs.h"
#include <stdio.h>
#include <string.h>
#include <stdbool.h>

FATFS fs;         /* Khối thông tin hệ thống tập tin */
FIL logFile;      /* Con trỏ tệp tin */
FRESULT fresult;  /* Biến kiểm tra mã lỗi của FatFS */

/* Ghi một bản ghi nhật ký định dạng CSV vào thẻ nhớ */
bool SDCard_LogAlarmEvent(const char *timestamp, const char *sensorName, float measuredValue, const char *status)
{
    /* 1. Gắn kết phân vùng ổ đĩa thẻ nhớ (Mount Volume) */
    fresult = f_mount(&fs, "", 1);
    if (fresult != FR_OK)
    {
        printf("[FATFS ERROR] Khong the mount the nho SD! Ma loi: %d\r\n", fresult);
        return false;
    }

    /* 2. Mở tệp ở chế độ ghi nối đuôi (FA_OPEN_APPEND | FA_WRITE) */
    fresult = f_open(&logFile, "alarm_log.csv", FA_OPEN_APPEND | FA_WRITE);
    if (fresult != FR_OK)
    {
        printf("[FATFS ERROR] Khong the mo tep tin alarm_log.csv! Ma loi: %d\r\n", fresult);
        f_mount(NULL, "", 0); /* Hủy gắn kết */
        return false;
    }

    /* 3. Nếu tệp mới tạo (dung lượng = 0), ghi dòng tiêu đề CSV Header */
    if (f_size(&logFile) == 0)
    {
        f_printf(&logFile, "Timestamp,Sensor,Measured_Value,Alarm_Status\r\n");
    }

    /* 4. Ghi bản ghi sự kiện mới */
    f_printf(&logFile, "%s,%s,%.2f,%s\r\n", timestamp, sensorName, measuredValue, status);

    /* 5. Đồng bộ và đóng tệp an toàn */
    f_close(&logFile);

    /* 6. Hủy mount để bảo toàn hệ thống tệp */
    f_mount(NULL, "", 0);

    printf("[SD SUCCESS] Da ghi nhan su kien vao alarm_log.csv!\r\n");
    return true;
}
```

---

#### 2. Đọc Tệp Nhật Ký và Truyền Lên Máy Tính PC Qua UART (Examples 9.3 & 9.4)

**Cơ sở lý thuyết & cơ chế đọc tuần tự theo khối:** Vì dung lượng tệp nhật ký có thể lớn hơn bộ đệm RAM tạm thời, chương trình mở tệp ở chế độ chỉ đọc (`FA_READ`), lặp đọc từng dòng hoặc từng khối byte nhỏ bằng `f_gets()`/`f_read()` cho tới khi gặp cờ kết thúc tệp (`f_eof`), đẩy từng phần ra cổng Console UART và giải phóng cấu trúc `FIL` bằng `f_close()`.

```c
extern UART_HandleTypeDef huart2;

/* Đọc toàn bộ nội dung tệp CSV truyền ra cổng Serial Terminal */
void SDCard_DumpLogToTerminal(void)
{
    char textLine[128];

    if (f_mount(&fs, "", 1) == FR_OK)
    {
        if (f_open(&logFile, "alarm_log.csv", FA_READ) == FR_OK)
        {
            printf("\r\n======================================================\r\n");
            printf("     NOI DUNG TEP NHAT KY SU KIEN (SD CARD LOG)       \r\n");
            printf("======================================================\r\n");

            /* Đọc từng dòng cho đến hết tệp tin */
            while (f_gets(textLine, sizeof(textLine), &logFile) != NULL)
            {
                /* Truyền trực tiếp dòng văn bản ra UART */
                HAL_UART_Transmit(&huart2, (uint8_t *)textLine, strlen(textLine), 200);
            }

            printf("======================================================\r\n");
            printf("                 KET THUC TEP TIN                     \r\n\r\n");
            f_close(&logFile);
        }
        else
        {
            printf("[SD ERROR] Tep alarm_log.csv khong ton tai tren the nho!\r\n");
        }
        f_mount(NULL, "", 0);
    }
}
```

---

## 9.5. THỰC HÀNH QUẢN LÝ MÃ NGUỒN NHÚNG BẰNG GIT CLI

### 9.5.1. Thiết Lập Tệp `.gitignore` Chuẩn Nhúng STM32CubeIDE
Tạo một tệp mang tên `.gitignore` ngay tại thư mục gốc dự án:

```gitignore
# 1. Thư mục và tệp sinh mã biên dịch trung gian
Debug/
Release/
*.o
*.d
*.su
*.elf
*.hex
*.bin
*.map

# 2. Cấu hình môi trường của IDE
.settings/
.project
.cproject

# 3. Tệp rác hệ điều hành
Thumbs.db
.DS_Store
```

### 9.5.2. Các Lệnh Git CLI Thiết Yếu Cho Kỹ Sư Nhúng

```bash
# 1. Khởi tạo kho Git mới
git init

# 2. Thêm toàn bộ mã nguồn sạch vào vùng theo dõi
git add .

# 3. Commit phiên bản hoàn thành khối Thẻ nhớ
git commit -m "feat(sdcard): implement FatFS data logging on SPI2"

# 4. Tạo nhánh phát triển tính năng mới (Ví dụ: BLE)
git branch feature-ble-driver
git checkout feature-ble-driver

# 5. Hợp nhất tính năng đã kiểm thử vào nhánh chính
git checkout main
git merge feature-ble-driver

# 6. Đồng bộ lên GitHub từ xa
git push origin main
```

---

## 9.6. CÂU HỎI ÔN TẬP VÀ BÀI TẬP THIẾT KẾ CHƯƠNG 9

1. **Câu hỏi 1 (Chuẩn giao tiếp thẻ SD):** *Tại sao ở giai đoạn gửi các lệnh khởi tạo (`CMD0`, `CMD8`, `ACMD41`), tần số xung nhịp SPI bắt buộc phải duy trì dưới 400 kHz? Điều gì sẽ xảy ra nếu ta phát xung 10 MHz ngay từ đầu?*
2. **Câu hỏi 2 (Cơ chế FatFS):** *Phân tích sự khác biệt giữa hai cờ mở tệp: `FA_CREATE_ALWAYS` và `FA_OPEN_APPEND`. Nếu một hệ thống Data Logger sử dụng nhầm cờ `FA_CREATE_ALWAYS` thì hiện tượng mất mát dữ liệu sẽ diễn ra như thế nào?*
3. **Câu hỏi 3 (Quản trị Git):** *Tại sao các tệp nhị phân `.elf`, `.hex` tuyệt đối không nên đưa vào kho Git của dự án nhúng? Nêu 2 lý do kỹ thuật.*
4. **Bài tập thiết kế hệ thống:** *Thiết kế một hộp đen ghi dữ liệu hành trình (Black Box Flight Recorder) cho xe ô tô: Sử dụng STM32F407, thẻ nhớ MicroSD qua SPI2, cảm biến gia tốc MPU6050 qua I2C1, ghi nhận gia tốc 3 trục với tần số lấy mẫu 50 Hz vào tệp `flight_data.bin` nhị phân để tiết kiệm bộ nhớ tối đa.*
