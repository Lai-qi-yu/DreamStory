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
