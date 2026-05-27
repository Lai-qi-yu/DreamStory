import os
from PIL import Image
from src.engines.layout_engine import LayoutEngine


def test_generate_pdf_creates_file(tmp_path):
    engine = LayoutEngine(output_dir=str(tmp_path))
    title = "测试绘本"
    pages = [
        {"page_num": 1, "text": "这是一页故事。"},
        {"page_num": 2, "text": "这是第二页。"},
    ]
    images = [
        Image.new("RGB", (512, 512), color="red"),
        Image.new("RGB", (512, 512), color="blue"),
    ]

    pdf_path = engine.generate(title, pages, images, "水彩童话风")

    assert os.path.exists(pdf_path)
    assert pdf_path.endswith(".pdf")
    assert os.path.getsize(pdf_path) > 0


def test_generate_pdf_with_more_pages_than_images(tmp_path):
    engine = LayoutEngine(output_dir=str(tmp_path))
    title = "测试"
    pages = [
        {"page_num": 1, "text": "第一页"},
        {"page_num": 2, "text": "第二页"},
        {"page_num": 3, "text": "第三页"},
    ]
    images = [
        Image.new("RGB", (512, 512), color="green"),
        Image.new("RGB", (512, 512), color="yellow"),
        Image.new("RGB", (512, 512), color="blue"),
    ]

    pdf_path = engine.generate(title, pages, images, "日系动漫风")
    assert os.path.exists(pdf_path)
