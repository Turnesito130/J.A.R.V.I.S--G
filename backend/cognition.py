"""Lightweight, explainable cognition helpers for J.A.R.V.I.S.

These helpers do not pretend to be an LLM: Gemini performs open-ended reasoning.
They prepare useful context, classify likely intent and retrieve relevant memories.
"""
from __future__ import annotations

import math
import re
import unicodedata

STOPWORDS = {
    "que", "como", "cuando", "donde", "quien", "cual", "cuales", "porque",
    "para", "por", "con", "sin", "una", "uno", "unos", "unas", "los", "las",
    "del", "desde", "hasta", "sobre", "entre", "este", "esta", "esto", "ese",
    "esa", "eso", "aquel", "aquella", "pero", "tambien", "solo", "muy",
    "más", "mas", "the", "and", "for", "with", "you", "your", "are",
}


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFD", str(value or "").lower())
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", value).strip()


def tokens(value: str) -> list[str]:
    result = []
    for token in re.findall(r"[a-z0-9]{2,}", normalize(value)):
        if token in STOPWORDS:
            continue
        # Small Spanish morphology/synonym normalization for common inflections.
        if token.startswith("honest"):
            token = "honestidad"
        elif len(token) > 5 and token.endswith("es"):
            token = token[:-2]
        elif len(token) > 4 and token.endswith("s"):
            token = token[:-1]
        result.append(token)
    return result

def rank_memories(query: str, memories: list[dict], limit: int = 8) -> list[dict]:
    """Rank memories by lexical relevance; never pad with unrelated memories."""
    query_tokens = tokens(query)
    if not query_tokens or not memories or limit <= 0:
        return []

    query_set = set(query_tokens)
    ranked = []
    total = max(1, len(memories))
    document_frequency = {
        token: sum(token in set(tokens(item.get("content", ""))) for item in memories)
        for token in query_set
    }

    for index, item in enumerate(memories):
        content = str(item.get("content", ""))
        memory_tokens = tokens(content)
        if not memory_tokens:
            continue
        memory_set = set(memory_tokens)
        overlap = query_set & memory_set
        if not overlap:
            continue
        # IDF reduces the weight of generic terms; coverage rewards concise memories.
        lexical = sum(
            math.log(1 + total / (1 + document_frequency[token]))
            for token in overlap
        )
        coverage = len(overlap) / max(1, len(query_set))
        phrase_bonus = 0.25 if normalize(query) in normalize(content) else 0.0
        score = lexical * (0.65 + 0.35 * coverage) + phrase_bonus
        ranked.append({**item, "score": round(score, 4), "_index": index})

    ranked.sort(key=lambda item: (item["score"], item["_index"]), reverse=True)
    result = ranked[:limit]
    for item in result:
        item.pop("_index", None)
    return result


def classify_task(query: str) -> dict:
    """Return a cautious intent estimate; Gemini remains responsible for meaning."""
    value = normalize(query)
    words = len(value.split())

    patterns = [
        ("programación", r"\b(codigo|programa|javascript|python|html|css|funcion|depura|error|bug|repositorio|github)\b"),
        ("resolución", r"\b(calcula|resuelve|ecuacion|matematic|operacion|cuanto es)\b"),
        ("planificación", r"\b(plan|objetivo|organiza|proyecto|prepara|agenda|itinerario)\b"),
        ("explicación", r"\b(explica|que es|como funciona|por que|diferencia|ensename|aclarame)\b"),
        ("análisis", r"\b(compara|valora|evalua|analiza|ventajas|desventajas|opinion|merece la pena)\b"),
        ("búsqueda", r"\b(busca|buscar|investiga|investigar|fuentes|noticias|precio|actualidad|ultimo|ultima|reciente|hoy|ahora mismo|este ano|en 202[5-9])\b"),
    ]
    kind = next((name for name, pattern in patterns if re.search(pattern, value)), "conversación")

    explicit_web = bool(re.search(
        r"\b(busca|buscar|investiga|investigar|encuentra fuentes|dame fuentes|"
        r"consulta internet|mira en internet|que ha pasado hoy|ultimas noticias)\b",
        value,
    ))
    freshness = bool(re.search(
        r"\b(actualmente|hoy|ahora mismo|ultimo|ultima|reciente|noticias|precio actual|"
        r"estado actual|en 202[5-9])\b",
        value,
    ))
    complex_task = words > 24 or bool(re.search(
        r"paso a paso|compara|disena|programa|investiga|planifica|analiza|"
        r"resuelve|demuestra|arquitectura|proyecto|varios|completo|profundamente",
        value,
    ))
    return {
        "kind": kind,
        "complex": complex_task,
        "needs_web": explicit_web or freshness,
        "word_count": words,
    }
