<!--
╔══════════════════════════════════════════════════════════════════════╗
║  DreamSeed 种梦计划 — AI创造者大赛  官方 README 模板                ║
║                                                                      ║
║  使用说明：                                                          ║
║  1. 将本模板放在参赛仓库根目录 README.md 的顶部                       ║
║  2. 头图使用 DreamField 官方公开活动图片地址                         ║
║  3. 请保留 DREAMFIELD_README_HEADER_START / END 标识                 ║
║  4. 分割线以下供创作者自由编写项目内容                               ║
╚══════════════════════════════════════════════════════════════════════╝
-->

<!-- DREAMFIELD_README_HEADER_START -->

<p align="center">
  <a href="https://www.dreamfield.top">
    <img src="https://www.dreamfield.top/dream-field/contest-readme/assets/dreamseed-readme-banner.png" alt="DreamSeed 种梦计划参赛作品" width="100%" />
  </a>
</p>

<!-- DREAMFIELD_README_HEADER_END -->

# DreamStory - AI 绘本梦工厂

AI 驱动的绘本生成器，输入一个故事主题即可自动生成图文并茂的完整绘本。

## 功能

- 输入故事主题，AI 自动生成故事大纲
- 多种画风选择（水彩、蜡笔、动漫、像素）
- 自动生成封面、内页插图、封底
- 支持导出 PDF / 在线翻页预览

## 项目结构

```
DreamStory/
├── src/
│   ├── engines/        # 核心引擎（故事生成、图片生成、排版）
│   ├── templates/      # HTML/PDF 模板
│   └── utils/          # 工具函数
├── assets/
│   ├── fonts/          # 字体文件
│   └── styles/         # 风格配置（画风 prompt 等）
├── static/             # 前端静态资源
├── outputs/            # 生成的绘本输出
├── tests/              # 测试
├── app.py              # Gradio 主应用入口
├── config.py           # 配置文件
└── requirements.txt    # 依赖
```

## 快速开始

```bash
pip install -r requirements.txt
python app.py
```