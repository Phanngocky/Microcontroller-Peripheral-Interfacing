import os
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = r"C:\Windows\Fonts"
S = 2  # 2x supersampling for crisp publication-grade anti-aliased rendering

# Unified Textbook & Slide Semantic Color Palette
C_WHITE     = (255, 255, 255)
C_NAVY      = (15, 43, 70)
C_NAVY_DARK = (15, 23, 42)
C_TEAL      = (14, 116, 144)
C_TEAL_BG   = (224, 242, 254)
C_TEAL_BD   = (15, 118, 110)
C_TEAL_LT   = (204, 251, 241)
C_TEAL_TXT  = (17, 94, 89)
C_SKY       = (186, 230, 253)
C_FRAME     = (203, 213, 225)
C_TEXT      = (30, 41, 59)
C_MUTED     = (71, 85, 105)

C_BLUE_BG   = (239, 246, 255)
C_BLUE_HD   = (219, 234, 254)
C_BLUE_BD   = (37, 99, 235)
C_BLUE_TXT  = (29, 78, 216)
C_BLUE_SOFT = (147, 197, 253)

C_SLATE_BG  = (248, 250, 252)
C_SLATE_HD  = (226, 232, 240)
C_SLATE_BD  = (100, 116, 139)

C_GREEN_BG  = (240, 253, 244)
C_GREEN_HD  = (220, 252, 231)
C_GREEN_BD  = (22, 163, 74)
C_GREEN_TXT = (21, 128, 61)
C_GREEN_DK  = (20, 83, 45)
C_GREEN_SOFT= (134, 239, 172)

C_AMBER_BG  = (255, 251, 235)
C_AMBER_HD  = (254, 243, 199)
C_AMBER_BD  = (217, 119, 6)
C_AMBER_TXT = (180, 83, 9)
C_AMBER_SOFT= (252, 211, 77)

C_ORANGE_BG = (255, 247, 237)
C_ORANGE_HD = (255, 237, 213)
C_ORANGE_BD = (234, 88, 12)
C_ORANGE_TXT= (194, 65, 12)
C_ORANGE_SOFT=(253, 186, 116)

C_RED_BG    = (254, 242, 242)
C_RED_HD    = (254, 226, 226)
C_RED_BD    = (220, 38, 38)
C_RED_TXT   = (153, 27, 27)
C_RED_SOFT  = (252, 165, 165)

C_PURPLE_BG = (245, 243, 255)
C_PURPLE_HD = (237, 233, 254)
C_PURPLE_BD = (124, 58, 237)
C_PURPLE_TXT= (109, 40, 217)
C_PURPLE_SOFT=(196, 181, 253)


def fnt(name, size):
    """Load a TrueType font from Windows Fonts scaled by 2x supersampling factor S."""
    return ImageFont.truetype(os.path.join(FONT_DIR, name), int(round(size * S)))


class Canvas:
    def __init__(self, w=1560, h=920):
        self.w = w
        self.h = h
        self.img = Image.new("RGB", (w * S, h * S), C_WHITE)
        self.d = ImageDraw.Draw(self.img)

    def text_size(self, txt, font, line_gap=7):
        """Return (width, height) in logical 1x canvas pixels to verify fit before placing."""
        lines = str(txt).split("\n")
        bbs = [self.d.textbbox((0, 0), ln, font=font) for ln in lines]
        w = max((b[2] - b[0]) for b in bbs) / S
        hs = [max(b[3] - b[1], int(font.size * 0.7)) for b in bbs]
        h = (sum(hs) + (line_gap * S) * (len(lines) - 1)) / S
        return w, h

    def rrect(self, x1, y1, x2, y2, r, fill, outline=None, width=2.5):
        self.d.rounded_rectangle(
            [x1 * S, y1 * S, x2 * S, y2 * S],
            radius=int(round(r * S)),
            fill=fill,
            outline=outline,
            width=int(round(width * S)) if outline else 0,
        )

    def rect(self, x1, y1, x2, y2, fill, outline=None, width=2):
        self.d.rectangle(
            [x1 * S, y1 * S, x2 * S, y2 * S],
            fill=fill,
            outline=outline,
            width=int(round(width * S)) if outline else 0,
        )

    def polygon(self, pts, fill, outline=None, lw=3):
        spts = [(x * S, y * S) for x, y in pts]
        self.d.polygon(spts, fill=fill)
        if outline:
            closed = spts + [spts[0]]
            self.d.line(closed, fill=outline, width=int(round(lw * S)), joint="curve")

    def card(self, x1, y1, x2, y2, hdr_h, title, title_font, bg, hdr_bg, border, title_color, r=14, lw=3):
        """Draw a rounded card with colored header bar and centered title."""
        self.rrect(x1, y1, x2, y2, r, fill=bg, outline=border, width=lw)
        self.rrect(x1, y1, x2, y1 + hdr_h, r, fill=hdr_bg, outline=border, width=lw)
        ins = lw
        self.d.rectangle(
            [(x1 + ins) * S, (y1 + hdr_h - r) * S, (x2 - ins) * S, (y1 + hdr_h - ins * 0.5) * S],
            fill=hdr_bg,
        )
        self.d.line(
            [(x1 * S, (y1 + hdr_h) * S), (x2 * S, (y1 + hdr_h) * S)],
            fill=border,
            width=int(round(lw * S)),
        )
        self.text_c((x1 + x2) / 2, y1 + hdr_h / 2, title, title_font, title_color)

    def banner(self, title, subtitle="", title_size=35, sub_size=23):
        """Draw the standard outer frame + Navy/Teal title banner."""
        self.rrect(10, 10, self.w - 10, self.h - 10, 16, fill=C_WHITE, outline=C_FRAME, width=2)
        if subtitle:
            self.rrect(10, 10, self.w - 10, 106, 16, fill=C_NAVY)
            self.rect(10, 68, self.w - 10, 106, fill=C_NAVY)
            self.rect(10, 106, self.w - 10, 112, fill=C_TEAL)
            self.text_c(self.w / 2, 44, title, fnt("segoeuib.ttf", title_size), C_WHITE)
            self.text_c(self.w / 2, 83, subtitle, fnt("segoeui.ttf", sub_size), C_SKY)
        else:
            self.rrect(10, 10, self.w - 10, 88, 16, fill=C_NAVY)
            self.rect(10, 56, self.w - 10, 88, fill=C_NAVY)
            self.rect(10, 88, self.w - 10, 94, fill=C_TEAL)
            self.text_c(self.w / 2, 49, title, fnt("segoeuib.ttf", title_size), C_WHITE)

    def text_c(self, cx, cy, txt, font, fill, line_gap=7):
        lines = str(txt).split("\n")
        if len(lines) == 1:
            bb = self.d.textbbox((0, 0), txt, font=font)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            self.d.text((cx * S - tw / 2, cy * S - th / 2 - bb[1] * 0.45), txt, font=font, fill=fill)
            return
        bbs = [self.d.textbbox((0, 0), ln, font=font) for ln in lines]
        hs = [max(b[3] - b[1], int(font.size * 0.7)) for b in bbs]
        gap = line_gap * S
        total_h = sum(hs) + gap * (len(lines) - 1)
        cur_y = cy * S - total_h / 2
        for ln, b, h in zip(lines, bbs, hs):
            tw = b[2] - b[0]
            self.d.text((cx * S - tw / 2, cur_y - b[1] * 0.45), ln, font=font, fill=fill)
            cur_y += h + gap

    def text_l(self, x, cy, txt, font, fill, line_gap=8):
        lines = str(txt).split("\n")
        if len(lines) == 1:
            bb = self.d.textbbox((0, 0), txt, font=font)
            th = bb[3] - bb[1]
            self.d.text((x * S, cy * S - th / 2 - bb[1] * 0.45), txt, font=font, fill=fill)
            return
        bbs = [self.d.textbbox((0, 0), ln, font=font) for ln in lines]
        hs = [max(b[3] - b[1], int(font.size * 0.7)) for b in bbs]
        gap = line_gap * S
        total_h = sum(hs) + gap * (len(lines) - 1)
        cur_y = cy * S - total_h / 2
        for ln, b, h in zip(lines, bbs, hs):
            self.d.text((x * S, cur_y - b[1] * 0.45), ln, font=font, fill=fill)
            cur_y += h + gap

    def text_r(self, x, cy, txt, font, fill, line_gap=7):
        lines = str(txt).split("\n")
        if len(lines) == 1:
            bb = self.d.textbbox((0, 0), txt, font=font)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            self.d.text((x * S - tw, cy * S - th / 2 - bb[1] * 0.45), txt, font=font, fill=fill)
            return
        bbs = [self.d.textbbox((0, 0), ln, font=font) for ln in lines]
        hs = [max(b[3] - b[1], int(font.size * 0.7)) for b in bbs]
        gap = line_gap * S
        total_h = sum(hs) + gap * (len(lines) - 1)
        cur_y = cy * S - total_h / 2
        for ln, b, h in zip(lines, bbs, hs):
            tw = b[2] - b[0]
            self.d.text((x * S - tw, cur_y - b[1] * 0.45), ln, font=font, fill=fill)
            cur_y += h + gap

    def line(self, pts, color, lw=3.5):
        spts = [(x * S, y * S) for x, y in pts]
        self.d.line(spts, fill=color, width=int(round(lw * S)), joint="curve")

    def dashed_h(self, x1, x2, y, color, lw=3.5, dash=14, gap=9):
        step = dash + gap
        cur, end = min(x1, x2), max(x1, x2)
        while cur < end:
            nxt = min(cur + dash, end)
            self.d.line([(cur * S, y * S), (nxt * S, y * S)], fill=color, width=int(round(lw * S)))
            cur += step

    def dashed_v(self, x, y1, y2, color, lw=3.5, dash=14, gap=9):
        step = dash + gap
        cur, end = min(y1, y2), max(y1, y2)
        while cur < end:
            nxt = min(cur + dash, end)
            self.d.line([(x * S, cur * S), (x * S, nxt * S)], fill=color, width=int(round(lw * S)))
            cur += step

    def arrow_h(self, x1, x2, y, color, lw=4, head=14, hw=9):
        direction = 1 if x2 >= x1 else -1
        bx = x2 - direction * head
        self.d.line([(x1 * S, y * S), (bx * S, y * S)], fill=color, width=int(round(lw * S)))
        self.d.polygon([
            (x2 * S, y * S),
            (bx * S, (y - hw) * S),
            (bx * S, (y + hw) * S),
        ], fill=color)

    def arrow_v(self, x, y1, y2, color, lw=4, head=14, hw=9):
        direction = 1 if y2 >= y1 else -1
        by = y2 - direction * head
        self.d.line([(x * S, y1 * S), (x * S, by * S)], fill=color, width=int(round(lw * S)))
        self.d.polygon([
            (x * S, y2 * S),
            ((x - hw) * S, by * S),
            ((x + hw) * S, by * S),
        ], fill=color)

    def ortho_arrow(self, pts, color, lw=4, head=14, hw=9):
        """Draw an orthogonal polyline ending with a crisp horizontal or vertical arrowhead."""
        assert len(pts) >= 2, "ortho_arrow requires at least 2 points"
        if len(pts) > 2:
            self.line(pts[:-1], color, lw=lw)
        x1, y1 = pts[-2]
        x2, y2 = pts[-1]
        if abs(y2 - y1) < 1e-6:
            self.arrow_h(x1, x2, y2, color, lw=lw, head=head, hw=hw)
        elif abs(x2 - x1) < 1e-6:
            self.arrow_v(x2, y1, y2, color, lw=lw, head=head, hw=hw)
        else:
            raise ValueError(f"Last segment of ortho_arrow must be strictly horizontal or vertical: {pts[-2]} -> {pts[-1]}")

    def arrow_head_up(self, x, y, color, head=14, hw=9):
        self.d.polygon([(x * S, y * S), ((x - hw) * S, (y + head) * S), ((x + hw) * S, (y + head) * S)], fill=color)

    def arrow_head_down(self, x, y, color, head=14, hw=9):
        self.d.polygon([(x * S, y * S), ((x - hw) * S, (y - head) * S), ((x + hw) * S, (y - head) * S)], fill=color)

    def arrow_head_right(self, x, y, color, head=14, hw=9):
        self.d.polygon([(x * S, y * S), ((x - head) * S, (y - hw) * S), ((x - head) * S, (y + hw) * S)], fill=color)

    def arrow_head_left(self, x, y, color, head=14, hw=9):
        self.d.polygon([(x * S, y * S), ((x + head) * S, (y - hw) * S), ((x + head) * S, (y + hw) * S)], fill=color)

    def dot(self, x, y, r, color):
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=color)

    def circle(self, x, y, r, fill, outline, lw=3.5):
        self.d.ellipse(
            [(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S],
            fill=fill,
            outline=outline,
            width=int(round(lw * S)),
        )

    def cross(self, x, y, r, color, lw=5):
        self.d.line([((x - r) * S, (y - r) * S), ((x + r) * S, (y + r) * S)], fill=color, width=int(round(lw * S)))
        self.d.line([((x - r) * S, (y + r) * S), ((x + r) * S, (y - r) * S)], fill=color, width=int(round(lw * S)))

    def save(self, out_dir, filename):
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, filename)
        self.img.resize((self.w, self.h), Image.LANCZOS).save(path, "PNG", dpi=(200, 200))
        print(f"Saved: {path} ({self.w}x{self.h})")
        return path
