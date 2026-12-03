import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
PROMPT_PATH = BASE_DIR / "prompts" / "system_prompt.md"

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.5-flash")

if not GOOGLE_API_KEY:
    raise RuntimeError("GOOGLE_API_KEY não encontrada. Configure o arquivo .env.")

def carregar_system_prompt() -> str:
    arquivo = os.getenv("PROMPT_FILE", "system_prompt.md")
    return (BASE_DIR / "prompts" / arquivo).read_text(encoding="utf-8")