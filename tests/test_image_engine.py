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
