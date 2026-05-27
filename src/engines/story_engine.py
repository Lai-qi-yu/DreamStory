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
