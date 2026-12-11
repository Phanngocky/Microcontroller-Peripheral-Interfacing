"""Reference template for technical-diagram-drawer skill.

Demonstrates:
- 1560x880 2x supersampled Canvas with Navy/Teal banner
- Body-text-matched fonts (21-26 px)
- Semantic color cards (Blue, Amber, Teal, Green)
- 100% orthogonal wiring + fan-out junction dots
"""
import os
import sys

SKILL_SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
sys.path.insert(0, SKILL_SCRIPTS)
from fig_kit import *  # noqa: E402


def draw_sample(out_dir):
    c = Canvas(1560, 880)
    c.banner(
        "MẪU SƠ ĐỒ KHỐI KỸ THUẬT CHUẨN 2X PILLOW (1560 PX)",
        "Cỡ chữ ngang văn bản (21–26 px), dây nối vuông góc 90°, màu ngữ nghĩa thống nhất",
        title_size=35,
        sub_size=23,
    )

    f_hdr = fnt("segoeuib.ttf", 25)
    f_body = fnt("segoeui.ttf", 22)
    f_code = fnt("consolab.ttf", 22)

    # Stage 1: Input Register (Blue)
    c.card(40, 160, 390, 560, 58, "1. Tầng Chốt Ngõ vào", f_hdr,
           C_BLUE_BG, C_BLUE_HD, C_BLUE_BD, C_BLUE_TXT)
    c.rrect(64, 244, 366, 336, 10, fill=C_WHITE, outline=C_BLUE_SOFT, width=2)
    c.text_c(215, 290, "i_data[W-1:0]\ni_valid", f_code, C_NAVY_DARK, line_gap=8)
    c.text_l(66, 444, "• Đồng bộ theo posedge\n• Tránh tín hiệu rời rạc\n• Chỉ Reset bit valid", f_body, C_TEXT, line_gap=12)

    # Orthogonal wire 1 -> 2
    c.arrow_h(390, 480, 360, C_NAVY_DARK, lw=4.5, head=14, hw=9)
    c.text_c(435, 324, "r_s1", f_code, C_BLUE_TXT)

    # Stage 2: Processing Datapath (Amber)
    c.card(482, 160, 990, 560, 58, "2. Khối Xử lý Tổ hợp (Datapath)", f_hdr,
           C_AMBER_BG, C_AMBER_HD, C_AMBER_BD, C_AMBER_TXT)
    c.rrect(510, 244, 962, 336, 10, fill=C_WHITE, outline=C_AMBER_SOFT, width=2)
    c.text_c(736, 290, "w_res = (i_a * i_b) + i_c;", f_code, C_AMBER_TXT)
    c.text_l(516, 444, "• Tách tầng Pipeline khi T_comb dài\n• Dùng $signed(...) cho phép ghép {}\n• Không tạo Latch ngoài ý muốn", f_body, C_TEXT, line_gap=12)

    # Orthogonal fan-out 2 -> 3a & 3b
    c.line([(990, 360), (1040, 360)], C_NAVY_DARK, lw=4.5)
    c.dot(1040, 360, 6.5, C_NAVY_DARK)
    c.ortho_arrow([(1040, 360), (1040, 250), (1100, 250)], C_TEAL_BD, lw=4.5)
    c.ortho_arrow([(1040, 360), (1040, 470), (1100, 470)], C_GREEN_BD, lw=4.5)

    # Stage 3a: Output Register (Teal)
    c.card(1102, 160, 1520, 340, 54, "3a. Thanh ghi Ngõ ra", f_hdr,
           C_TEAL_LT, C_SKY, C_TEAL_BD, C_TEAL_TXT)
    c.text_c(1311, 276, "o_res[2*W:0]\nChặn Glitch sang khối sau", f_body, C_NAVY_DARK, line_gap=10)

    # Stage 3b: Status Flags (Green)
    c.card(1102, 380, 1520, 560, 54, "3b. Cờ Trạng thái", f_hdr,
           C_GREEN_BG, C_GREEN_HD, C_GREEN_BD, C_GREEN_DK)
    c.text_c(1311, 496, "o_valid, o_ovf, o_zero\nKiểm chứng sạch bằng !==", f_body, C_GREEN_DK, line_gap=10)

    # Bottom Summary Strip
    c.card(40, 610, 1520, 848, 56, "Nguyên tắc Đồ họa Chuẩn (Áp dụng cho mọi Hình vẽ)", f_hdr,
           C_SLATE_BG, C_SLATE_HD, C_SLATE_BD, C_NAVY)
    c.text_l(68, 756,
             "• Vẽ ở độ phân giải 2x (1560 px) bằng Pillow + LANCZOS; cỡ chữ thân 21–24 px để ngang chữ văn bản khi hiển thị width=780.\n"
             "• Dây nối 100% vuông góc 90°, có chấm nút tại nhánh rẽ; luôn kiểm duyệt trực quan bằng read_file trước khi hoàn tất.",
             f_body, C_TEXT, line_gap=14)

    return c.save(out_dir, "sample_block_diagram.png")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    draw_sample(out)
