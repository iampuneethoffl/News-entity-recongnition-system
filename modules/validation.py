import json

from pydantic import BaseModel

from config import ENTITY_TYPES


class Entity(BaseModel):
    text: str
    type: str


class Explanation(BaseModel):
    summary: str
    explanations: dict[str, str]


def validate_entities(raw, article):
    """Keep entities with an allowed type that really appear in the article."""
    result, seen = [], set()
    for item in json.loads(raw)["entities"]:
        entity = Entity(**item)
        key = (entity.text.lower(), entity.type)
        if entity.type in ENTITY_TYPES and entity.text.lower() in article.lower() and key not in seen:
            seen.add(key)
            result.append(entity)
    return result


def validate_explanation(raw):
    return Explanation(**json.loads(raw))
