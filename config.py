import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
STATIC_DIR = os.path.join(BASE_DIR, "static")

ZHIPU_API_KEY = os.environ.get("ZHIPU_API_KEY", "")
ZHIPU_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"
ZHIPU_LLM_MODEL = "glm-4-flash"
ZHIPU_IMAGE_MODEL = "cogview-3"
