# DreamStory AI 绘本梦工厂 - 设计文档

## 概述

AI 驱动的绘本生成器。用户输入故事主题，系统自动生成图文并茂的完整绘本 PDF。面向比赛演示场景，使用全免费 API（智谱 BigModel 平台）。

## 技术选型

| 组件 | 技术 | 说明 |
|------|------|------|
| LLM | 智谱 GLM-4-Flash | 免费文本生成，OpenAI 兼容接口 |
| 图片生成 | 智谱 CogView-3 | 免费图片生成 API |
| 前端 | Gradio 4 | 已有框架 |
| PDF 排版 | ReportLab + Pillow | 已在 requirements.txt |
| 背景去除 | rembg | 已在 requirements.txt（可选） |

## 架构

三个独立引擎，通过 Python dict 传递数据：

```
用户输入 → StoryEngine → ImageEngine → LayoutEngine → PDF + Gradio 预览
```

### StoryEngine（故事引擎）

**文件**: `src/engines/story_engine.py`

**输入**: theme (str), style (str), age_group (str), page_count (int, 默认 8)

**输出**:
```python
{
    "title": "小猫的月球冒险",
    "pages": [
        {
            "page_num": 1,
            "text": "从前有一只叫小橘的猫...",
            "image_prompt": "A cute orange cat looking at the moon, watercolor children's book illustration"
        }
    ]
}
```

**实现**:
- 使用 OpenAI 兼容接口调用 GLM-4-Flash
- 系统 prompt 要求 LLM 严格按 JSON 格式返回故事
- 每页同时生成中文文本和英文 image_prompt
- 画风关键词自动附加到 image_prompt 末尾
- JSON 解析做容错处理

**年龄段对应 prompt 策略**:
- 3-6岁: 简短句子，重复结构，拟声词
- 6-9岁: 中等长度，简单冒险情节
- 9-12岁: 较长文本，复杂情节和角色发展

### ImageEngine（图片引擎）

**文件**: `src/engines/image_engine.py`

**输入**: image_prompt (str), style (str)

**输出**: PIL Image 对象

**API**: 智谱 CogView-3
- 端点: `https://open.bigmodel.cn/api/paas/v4/images/generations`
- 认证: Bearer token (API Key)
- 返回图片 URL → 下载为 PIL Image

**画风映射**:
| 中文选项 | 英文 prompt 关键词 |
|---------|-------------------|
| 水彩童话风 | watercolor children's book illustration, soft colors, dreamy |
| 蜡笔手绘风 | crayon drawing, childlike, hand-drawn, warm colors |
| 日系动漫风 | anime style, vibrant, Studio Ghibli inspired |
| 像素复古风 | pixel art, retro game style, 16-bit |

**并发**: 使用 `concurrent.futures.ThreadPoolExecutor` 并发生成多页图片。

### LayoutEngine（排版引擎）

**文件**: `src/engines/layout_engine.py`

**输入**: title (str), pages (list), images (list of PIL Image), style (str)

**输出**: PDF 文件路径 (str)

**排版规则**:
1. **封面**: 标题居中大字 + 主题插图
2. **内页**: 上 60% 插图，下 40% 文本（大字号），底部页码
3. **封底**: "故事结束" + 装饰

**画风配色**:
- 水彩: 淡米色背景 (#FFF8E7)，柔和边框
- 蜡笔: 白色背景，手绘风边框
- 动漫: 浅蓝背景 (#E8F4FD)，圆角边框
- 像素: 深色背景 (#2D2D2D)，像素风边框

**中文字体**: 使用 `assets/fonts/` 下的字体文件。

### Gradio UI

**文件**: `app.py`（改造现有文件）

**交互流程**:
1. 用户输入主题、选择画风和年龄段
2. 点击"生成绘本"
3. 显示进度条：生成故事 → 逐页生成插图 → 排版合成
4. 完成后使用 Gradio Gallery 组件做翻页预览
5. 提供 PDF 下载按钮

**实现**: `generate_storybook` 函数使用 `yield` 流式更新进度。

## 配置

**文件**: `config.py`（改造现有文件）

新增配置项:
```python
ZHIPU_API_KEY = os.environ.get("ZHIPU_API_KEY", "")
ZHIPU_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"
ZHIPU_LLM_MODEL = "glm-4-flash"
ZHIPU_IMAGE_MODEL = "cogview-3"
```

## 文件结构

```
src/
├── engines/
│   ├── __init__.py
│   ├── story_engine.py    # StoryEngine 类
│   ├── image_engine.py    # ImageEngine 类
│   └── layout_engine.py   # LayoutEngine 类
├── templates/
│   └── __init__.py
└── utils/
    ├── __init__.py
    └── style_prompts.py   # 画风映射配置
assets/
├── fonts/                  # 中文字体文件
└── styles/                 # 风格配置
```

## 错误处理

- LLM 返回非 JSON: 正则提取 JSON 部分，失败则重试一次
- 图片生成失败: 跳过该页，用占位图代替
- PDF 生成失败: 返回错误信息到 UI

## 演示场景

- 单次生成耗时预估: 30-60 秒（8 页）
- 生成成本: 0 元（免费 API 额度内）
