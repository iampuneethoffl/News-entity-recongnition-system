from pathlib import Path

from modules.llm_client import ask_gemini
from modules.validation import validate_explanation

PROMPT = Path(__file__).parent.parent / "prompts" / "explanation_prompt.txt"


def explain(entities, key_sentences, article):
    names = ", ".join(e.text for e in entities)
    prompt = PROMPT.read_text(encoding="utf-8")
    prompt = (prompt.replace("{entities}", names)
              .replace("{sentences}", " ".join(key_sentences))
              .replace("{article}", article))
    return validate_explanation(ask_gemini(prompt))
