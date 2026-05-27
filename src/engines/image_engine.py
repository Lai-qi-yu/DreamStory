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
