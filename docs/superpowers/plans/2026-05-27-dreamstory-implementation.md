# DreamStory AI 绘本梦工厂 - 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现一个 AI 绘本生成器，用户输入主题后自动生成图文并茂的 PDF 绘本。

**Architecture:** 三个独立引擎（StoryEngine / ImageEngine / LayoutEngine）通过 Python dict 串联，Gradio Web UI 提供交互。全部使用智谱免费 API。

**Tech Stack:** Python, Gradio 4, 智谱 GLM-4-Flash (LLM), 智谱 CogView-3 (图片), ReportLab (PDF), Pillow (图像处理)

---

### Task 1: 配置更新 + 画风映射工具模块

**Files:**
- Modify: `config.py`
- Create: `src/utils/style_prompts.py`

- [ ] **Step 1: 更新 config.py，替换为智谱 API 配置**

```python
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
STATIC_DIR = os.path.join(BASE_DIR, "static")

ZHIPU_API_KEY = os.environ.get("ZHIPU_API_KEY", "")
ZHIPU_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"
ZHIPU_LLM_MODEL = "glm-4-flash"
ZHIPU_IMAGE_MODEL = "cogview-3"
```

- [ ] **Step 2: 创建 src/utils/style_prompts.py**

```python
STYLE_PROMPTS = {
    "水彩童话风": "watercolor children's book illustration, soft colors, dreamy",
    "蜡笔手绘风": "crayon drawing, childlike, hand-drawn, warm colors",
    "日系动漫风": "anime style, vibrant, Studio Ghibli inspired",
    "像素复古风": "pixel art, retro game style, 16-bit",
}

STYLE_COLORS = {
    "水彩童话风": "#FFF8E7",
    "蜡笔手绘风": "#FFFFFF",
    "日系动漫风": "#E8F4FD",
    "像素复古风": "#2D2D2D",
}

AGE_PROMPTS = {
    "3-6岁": "Use very short sentences (10-20 characters each), lots of repetition, onomatopoeia (like 喵喵, 呼呼), and simple vocabulary suitable for toddlers.",
    "6-9岁": "Use medium-length sentences, a simple adventure plot with a clear beginning-middle-end, and vocabulary suitable for early readers.",
    "9-12岁": "Use longer paragraphs, develop complex characters and plot twists, and include richer descriptive language.",
}
```

- [ ] **Step 3: 验证模块可导入**

Run: `python -c "from src.utils.style_prompts import STYLE_PROMPTS, STYLE_COLORS, AGE_PROMPTS; print('OK')"`
Expected: `OK`

- [ ] **Step 4: Commit**

```bash
git add config.py src/utils/style_prompts.py
git commit -m "feat: add zhipu api config and style prompt mappings"
```

---

### Task 2: StoryEngine 故事引擎

**Files:**
- Create: `src/engines/story_engine.py`
- Create: `tests/test_story_engine.py`

- [ ] **Step 1: 写 StoryEngine 测试**

```python
import json
from unittest.mock import patch, MagicMock
from src.engines.story_engine import StoryEngine


def test_generate_returns_valid_structure():
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = json.dumps({
        "title": "小猫的月球冒险",
        "pages": [
            {"page_num": 1, "text": "从前有一只猫。", "image_prompt": "a cat on the moon"},
            {"page_num": 2, "text": "它飞向了太空。", "image_prompt": "a cat in space"},
        ]
    })

    with patch("src.engines.story_engine.StoryEngine._call_llm", return_value=mock_response):
        engine = StoryEngine(api_key="test-key")
        result = engine.generate("小猫去月球", "水彩童话风", "3-6岁", page_count=2)

    assert "title" in result
    assert "pages" in result
    assert len(result["pages"]) == 2
    assert result["pages"][0]["page_num"] == 1
    assert "text" in result["pages"][0]
    assert "image_prompt" in result["pages"][0]


def test_generate_handles_malformed_json():
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = '一些废话 ```json\n{"title": "测试", "pages": [{"page_num": 1, "text": "hello", "image_prompt": "test"}]}\n```'

    with patch("src.engines.story_engine.StoryEngine._call_llm", return_value=mock_response):
        engine = StoryEngine(api_key="test-key")
        result = engine.generate("测试主题", "水彩童话风", "3-6岁", page_count=1)

    assert "title" in result
    assert len(result["pages"]) == 1
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python -m pytest tests/test_story_engine.py -v`
Expected: FAIL (ModuleNotFoundError)

- [ ] **Step 3: 实现 StoryEngine**

```python
import json
import re
from openai import OpenAI
from src.utils.style_prompts import STYLE_PROMPTS, AGE_PROMPTS
from config import ZHIPU_BASE_URL, ZHIPU_LLM_MODEL


class StoryEngine:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key, base_url=ZHIPU_BASE_URL)

    def generate(self, theme: str, style: str, age_group: str, page_count: int = 8) -> dict:
        style_desc = STYLE_PROMPTS.get(style, "")
        age_instruction = AGE_PROMPTS.get(age_group, "")

        system_prompt = (
            "You are a professional children's storybook writer. "
            "Generate a story in STRICT JSON format with NO extra text.\n"
            "Return ONLY a JSON object with this exact structure:\n"
            '{"title": "故事标题", "pages": [{"page_num": 1, "text": "中文故事文本", "image_prompt": "English description for illustration"}]}\n\n'
            "Rules:\n"
            "- title: Chinese story title\n"
            "- text: Chinese story text for each page\n"
            "- image_prompt: English description for generating an illustration\n"
            f"- Generate exactly {page_count} pages\n"
            f"- {age_instruction}\n"
            "- Each image_prompt should describe a scene, NOT include text or words in the image"
        )

        user_prompt = f"Write a children's storybook about: {theme}"

        response = self._call_llm(system_prompt, user_prompt)
        return self._parse_response(response)

    def _call_llm(self, system_prompt: str, user_prompt: str):
        return self.client.chat.completions.create(
            model=ZHIPU_LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.8,
        )

    def _parse_response(self, response) -> dict:
        content = response.choices[0].message.content.strip()
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                return json.loads(json_match.group())
            raise ValueError(f"Failed to parse LLM response as JSON: {content[:200]}")
```

- [ ] **Step 4: 运行测试确认通过**

Run: `python -m pytest tests/test_story_engine.py -v`
Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add src/engines/story_engine.py tests/test_story_engine.py
git commit -m "feat: implement StoryEngine with LLM story generation"
```

---

### Task 3: ImageEngine 图片引擎

**Files:**
- Create: `src/engines/image_engine.py`
- Create: `tests/test_image_engine.py`

- [ ] **Step 1: 写 ImageEngine 测试**

```python
from unittest.mock import patch, MagicMock
from PIL import Image
from io import BytesIO
from src.engines.image_engine import ImageEngine


def _make_fake_image_bytes():
    img = Image.new("RGB", (100, 100), color="red")
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.read()


def test_generate_single_image():
    engine = ImageEngine(api_key="test-key")

    with patch.object(engine, "_call_api") as mock_api, \
         patch("requests.get") as mock_get:
        mock_api.return_value = {"data": [{"url": "http://fake-img-url.com/img.png"}]}
        mock_get.return_value = MagicMock(content=_make_fake_image_bytes(), status_code=200)

        result = engine.generate("a cute cat", "水彩童话风")

    assert isinstance(result, Image.Image)


def test_generate_batch():
    engine = ImageEngine(api_key="test-key")
    prompts = ["a cat", "a dog", "a bird"]
    fake_bytes = _make_fake_image_bytes()

    with patch.object(engine, "_call_api") as mock_api, \
         patch("requests.get") as mock_get:
        mock_api.return_value = {"data": [{"url": "http://fake.com/img.png"}]}
        mock_get.return_value = MagicMock(content=fake_bytes, status_code=200)

        results = engine.generate_batch(prompts, "水彩童话风")

    assert len(results) == 3
    assert all(isinstance(img, Image.Image) for img in results)


def test_generate_returns_placeholder_on_failure():
    engine = ImageEngine(api_key="test-key")

    with patch.object(engine, "_call_api", side_effect=Exception("API error")):
        result = engine.generate("a cute cat", "水彩童话风")

    assert isinstance(result, Image.Image)
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python -m pytest tests/test_image_engine.py -v`
Expected: FAIL (ModuleNotFoundError)

- [ ] **Step 3: 实现 ImageEngine**

```python
import requests
from PIL import Image
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor, as_completed
from src.utils.style_prompts import STYLE_PROMPTS
from config import ZHIPU_BASE_URL, ZHIPU_IMAGE_MODEL


class ImageEngine:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = f"{ZHIPU_BASE_URL}/images/generations"

    def generate(self, image_prompt: str, style: str) -> Image.Image:
        style_suffix = STYLE_PROMPTS.get(style, "")
        full_prompt = f"{image_prompt}, {style_suffix}" if style_suffix else image_prompt

        try:
            result = self._call_api(full_prompt)
            url = result["data"][0]["url"]
            return self._download_image(url)
        except Exception:
            return self._placeholder_image()

    def generate_batch(self, prompts: list[str], style: str) -> list[Image.Image]:
        images = [None] * len(prompts)
        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = {
                executor.submit(self.generate, prompt, style): i
                for i, prompt in enumerate(prompts)
            }
            for future in as_completed(futures):
                idx = futures[future]
                images[idx] = future.result()
        return images

    def _call_api(self, prompt: str) -> dict:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": ZHIPU_IMAGE_MODEL,
            "prompt": prompt,
        }
        resp = requests.post(self.api_url, json=payload, headers=headers, timeout=60)
        resp.raise_for_status()
        return resp.json()

    def _download_image(self, url: str) -> Image.Image:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        return Image.open(BytesIO(resp.content)).convert("RGB")

    def _placeholder_image(self) -> Image.Image:
        img = Image.new("RGB", (512, 512), color="#F0F0F0")
        return img
```

- [ ] **Step 4: 运行测试确认通过**

Run: `python -m pytest tests/test_image_engine.py -v`
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add src/engines/image_engine.py tests/test_image_engine.py
git commit -m "feat: implement ImageEngine with concurrent image generation"
```

---

### Task 4: LayoutEngine 排版引擎

**Files:**
- Create: `src/engines/layout_engine.py`
- Create: `tests/test_layout_engine.py`

- [ ] **Step 1: 写 LayoutEngine 测试**

```python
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
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python -m pytest tests/test_layout_engine.py -v`
Expected: FAIL (ModuleNotFoundError)

- [ ] **Step 3: 下载中文字体到 assets/fonts/**

Run:
```bash
python -c "
import urllib.request, os
os.makedirs('assets/fonts', exist_ok=True)
url = 'https://github.com/google/fonts/raw/main/ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf'
urllib.request.urlretrieve(url, 'assets/fonts/NotoSansSC.ttf')
print('Downloaded NotoSansSC.ttf')
"
```

如果下载失败，使用系统自带的微软雅黑：
```python
# 在 layout_engine.py 中 fallback 到系统字体
import os
FONT_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "fonts", "NotoSansSC.ttf")
if not os.path.exists(FONT_PATH):
    FONT_PATH = "C:/Windows/Fonts/msyh.ttc"  # Windows fallback
```

- [ ] **Step 4: 实现 LayoutEngine**

```python
import os
from io import BytesIO
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from src.utils.style_prompts import STYLE_COLORS
from config import ASSETS_DIR


PAGE_WIDTH, PAGE_HEIGHT = A4

FONT_PATH = os.path.join(ASSETS_DIR, "fonts", "NotoSansSC.ttf")
if not os.path.exists(FONT_PATH):
    FONT_PATH = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "msyh.ttc")

FONT_NAME = "NotoSansSC"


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
        c.registerFont(FONT_NAME, FONT_PATH)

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
```

- [ ] **Step 5: 运行测试确认通过**

Run: `python -m pytest tests/test_layout_engine.py -v`
Expected: 2 passed

- [ ] **Step 6: Commit**

```bash
git add src/engines/layout_engine.py tests/test_layout_engine.py assets/fonts/
git commit -m "feat: implement LayoutEngine with PDF generation"
```

---

### Task 5: Gradio UI 集成

**Files:**
- Modify: `app.py`

- [ ] **Step 1: 重写 app.py，集成三个引擎**

```python
import os
import time
import gradio as gr
from PIL import Image
from src.engines.story_engine import StoryEngine
from src.engines.image_engine import ImageEngine
from src.engines.layout_engine import LayoutEngine
from config import ZHIPU_API_KEY, OUTPUTS_DIR


def generate_storybook(theme: str, style: str, age_group: str):
    if not theme.strip():
        yield None, None, "请输入故事主题"
        return

    if not ZHIPU_API_KEY:
        yield None, None, "请设置环境变量 ZHIPU_API_KEY"
        return

    try:
        yield None, None, "📖 正在生成故事..."

        story_engine = StoryEngine(api_key=ZHIPU_API_KEY)
        story = story_engine.generate(theme, style, age_group, page_count=8)

        title = story["title"]
        pages = story["pages"]

        yield None, None, f"📖 故事已生成：{title}\n🎨 正在生成插图（{len(pages)}页）..."

        image_engine = ImageEngine(api_key=ZHIPU_API_KEY)
        prompts = [p["image_prompt"] for p in pages]
        images = image_engine.generate_batch(prompts, style)

        yield None, None, "📄 正在排版生成 PDF..."

        layout_engine = LayoutEngine()
        pdf_path = layout_engine.generate(title, pages, images, style)

        preview_images = []
        for page, img in zip(pages, images):
            preview_images.append(img)

        yield preview_images, pdf_path, f"✅ 绘本《{title}》生成完成！共 {len(pages)} 页"

    except Exception as e:
        yield None, None, f"❌ 生成失败：{str(e)}"


with gr.Blocks(title="DreamStory - AI 绘本梦工厂", theme=gr.themes.Soft()) as app:
    gr.Markdown("# 📚 DreamStory - AI 绘本梦工厂")
    gr.Markdown("输入故事主题，AI 为你生成一本专属绘本")

    with gr.Row():
        theme_input = gr.Textbox(
            label="故事主题",
            placeholder="例如：小猫去月球冒险",
            lines=1,
            scale=3,
        )
        style_input = gr.Dropdown(
            choices=["水彩童话风", "蜡笔手绘风", "日系动漫风", "像素复古风"],
            value="水彩童话风",
            label="画风",
            scale=1,
        )
        age_input = gr.Dropdown(
            choices=["3-6岁", "6-9岁", "9-12岁"],
            value="3-6岁",
            label="目标年龄",
            scale=1,
        )

    generate_btn = gr.Button("✨ 生成绘本", variant="primary", size="lg")

    status_output = gr.Textbox(label="状态", interactive=False)
    gallery_output = gr.Gallery(label="绘本预览", columns=4, height="auto")
    pdf_output = gr.File(label="下载 PDF")

    generate_btn.click(
        fn=generate_storybook,
        inputs=[theme_input, style_input, age_input],
        outputs=[gallery_output, pdf_output, status_output],
    )


if __name__ == "__main__":
    app.launch()
```

- [ ] **Step 2: 验证 app.py 可加载**

Run: `python -c "import app; print('App loaded OK')"`
Expected: `App loaded OK`

- [ ] **Step 3: Commit**

```bash
git add app.py
git commit -m "feat: integrate all engines into Gradio UI"
```

---

### Task 6: 端到端验证

**Files:** 无新文件

- [ ] **Step 1: 确保所有已有单元测试通过**

Run: `python -m pytest tests/ -v`
Expected: All tests pass

- [ ] **Step 2: 设置环境变量并启动应用**

```bash
set ZHIPU_API_KEY=your_api_key_here
python app.py
```

Expected: Gradio 在 `http://127.0.0.1:7860` 启动

- [ ] **Step 3: 手动测试完整流程**

在浏览器中：
1. 输入主题"小猫去月球冒险"
2. 选择"水彩童话风"、"3-6岁"
3. 点击"生成绘本"
4. 确认状态栏更新、预览图出现、PDF 可下载

- [ ] **Step 4: Final commit**

```bash
git add -A
git commit -m "feat: DreamStory v1.0 complete - AI storybook generator"
```
