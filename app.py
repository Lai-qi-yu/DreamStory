import os
import gradio as gr
from src.engines.story_engine import StoryEngine
from src.engines.image_engine import ImageEngine
from src.engines.layout_engine import LayoutEngine
from config import ZHIPU_API_KEY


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
        for i, (page, img) in enumerate(zip(pages, images)):
            from PIL import ImageDraw, ImageFont
            labeled = img.copy()
            draw = ImageDraw.Draw(labeled)
            try:
                font = ImageFont.truetype("assets/fonts/NotoSansSC.ttf", 22)
            except Exception:
                font = ImageFont.load_default()
            text = page.get("text", "")
            margin = 15
            draw.multiline_text((margin, labeled.height - 80), text, fill="#333333", font=font)
            preview_images.append((labeled, f"第{i+1}页: {text[:30]}{'...' if len(text)>30 else ''}"))

        yield preview_images, pdf_path, f"✅ 绘本《{title}》生成完成！共 {len(pages)} 页"

    except Exception as e:
        yield None, None, f"❌ 生成失败：{str(e)}"


with gr.Blocks(title="DreamStory - AI 绘本梦工厂") as app:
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
    gallery_output = gr.Gallery(label="绘本预览", columns=2, height="auto", object_fit="contain")
    pdf_output = gr.File(label="下载 PDF")

    generate_btn.click(
        fn=generate_storybook,
        inputs=[theme_input, style_input, age_input],
        outputs=[gallery_output, pdf_output, status_output],
    )


if __name__ == "__main__":
    app.launch(theme=gr.themes.Soft())
