import gradio as gr


def generate_storybook(theme: str, style: str, age_group: str):
    return "功能开发中..."


with gr.Blocks(title="DreamStory - AI 绘本梦工厂") as app:
    gr.Markdown("# DreamStory - AI 绘本梦工厂")
    gr.Markdown("输入故事主题，AI 为你生成一本专属绘本")

    with gr.Row():
        theme_input = gr.Textbox(label="故事主题", placeholder="例如：小猫去月球冒险")
        style_input = gr.Dropdown(
            choices=["水彩童话风", "蜡笔手绘风", "日系动漫风", "像素复古风"],
            value="水彩童话风",
            label="画风"
        )
        age_input = gr.Dropdown(
            choices=["3-6岁", "6-9岁", "9-12岁"],
            value="3-6岁",
            label="目标年龄"
        )

    generate_btn = gr.Button("生成绘本", variant="primary")
    output = gr.Textbox(label="生成结果")

    generate_btn.click(
        fn=generate_storybook,
        inputs=[theme_input, style_input, age_input],
        outputs=output
    )


if __name__ == "__main__":
    app.launch()
