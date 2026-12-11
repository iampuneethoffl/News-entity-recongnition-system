from pathlib import Path

from config import ENTITY_TYPES
from modules.llm_client import ask_gemini
from modules.validation import validate_entities

PROMPT = Path(__file__).parent.parent / "prompts" / "ner_prompt.txt"


def extract_entities(article):
    prompt = PROMPT.read_text(encoding="utf-8")
    prompt = prompt.replace("{types}", ", ".join(ENTITY_TYPES)).replace("{article}", article)
    return validate_entities(ask_gemini(prompt), article)
