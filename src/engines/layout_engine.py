import os
from io import BytesIO
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from src.utils.style_prompts import STYLE_COLORS
from config import ASSETS_DIR


PAGE_WIDTH, PAGE_HEIGHT = A4

FONT_PATH = os.path.join(ASSETS_DIR, "fonts", "NotoSansSC.ttf")
if not os.path.exists(FONT_PATH):
    FONT_PATH = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "msyh.ttc")

FONT_NAME = "NotoSansSC"
pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))


class LayoutEngine:
    def __init__(self, output_dir: str = None):
        from config import OUTPUTS_DIR
        self.output_dir = output_dir or OUTPUTS_DIR
        os.makedirs(self.output_dir, exist_ok=True)

    def generate(self, title: str, pages: list, images: list[Image.Image], style: str) -> str:
        bg_color = STYLE_COLORS.get(style, "#FFFFFF")
        filename = f"{title}.pdf"
        filepath = os.path.join(self.output_dir, filename)

        c = canvas.Canvas(filepath, pagesize=A4)

        self._draw_cover(c, title, images[0] if images else None, bg_color)
        c.showPage()

        for i, page in enumerate(pages):
            img = images[i] if i < len(images) else None
            self._draw_content_page(c, page["text"], img, i + 1, len(pages), bg_color)
            c.showPage()

        self._draw_back_cover(c, bg_color)
        c.showPage()
        c.save()

        return filepath

    def _draw_cover(self, c: canvas.Canvas, title: str, cover_image: Image.Image, bg_color: str):
        c.setFillColor(HexColor(bg_color))
        c.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, fill=1, stroke=0)

        if cover_image:
            img_reader = self._image_to_reader(cover_image, width=PAGE_WIDTH * 0.7, height=PAGE_HEIGHT * 0.5)
            iw, ih = img_reader.getSize()
            c.drawImage(img_reader, (PAGE_WIDTH - iw) / 2, PAGE_HEIGHT * 0.3, width=iw, height=ih)

        c.setFillColor(HexColor("#333333"))
        c.setFont(FONT_NAME, 28)
        c.drawCentredString(PAGE_WIDTH / 2, PAGE_HEIGHT * 0.15, title)

    def _draw_content_page(self, c: canvas.Canvas, text: str, image: Image.Image, page_num: int, total: int, bg_color: str):
        c.setFillColor(HexColor(bg_color))
        c.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, fill=1, stroke=0)

        if image:
            img_reader = self._image_to_reader(image, width=PAGE_WIDTH * 0.85, height=PAGE_HEIGHT * 0.55)
            iw, ih = img_reader.getSize()
            c.drawImage(img_reader, (PAGE_WIDTH - iw) / 2, PAGE_HEIGHT * 0.38, width=iw, height=ih)

        c.setFillColor(HexColor("#333333"))
        c.setFont(FONT_NAME, 16)

        max_width = PAGE_WIDTH * 0.8
        x_start = (PAGE_WIDTH - max_width) / 2
        y = PAGE_HEIGHT * 0.3
        lines = self._wrap_text(text, max_width, c, FONT_NAME, 16)
        for line in lines:
            c.drawString(x_start, y, line)
            y -= 24

        c.setFont(FONT_NAME, 10)
        c.setFillColor(HexColor("#999999"))
        c.drawCentredString(PAGE_WIDTH / 2, 20 * mm, f"{page_num} / {total}")

    def _draw_back_cover(self, c: canvas.Canvas, bg_color: str):
        c.setFillColor(HexColor(bg_color))
        c.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, fill=1, stroke=0)
        c.setFillColor(HexColor("#666666"))
        c.setFont(FONT_NAME, 24)
        c.drawCentredString(PAGE_WIDTH / 2, PAGE_HEIGHT / 2, "— 故事结束 —")

    def _image_to_reader(self, img: Image.Image, width: float, height: float) -> ImageReader:
        img.thumbnail((int(width), int(height)), Image.Resampling.LANCZOS)
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return ImageReader(buf)

    def _wrap_text(self, text: str, max_width: float, c: canvas.Canvas, font_name: str, font_size: int) -> list[str]:
        lines = []
        current = ""
        for char in text:
            test = current + char
            if c.stringWidth(test, font_name, font_size) > max_width:
                lines.append(current)
                current = char
            else:
                current = test
        if current:
            lines.append(current)
        return lines
