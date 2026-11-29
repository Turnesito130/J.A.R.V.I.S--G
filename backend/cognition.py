"""Cognitive helpers adapted from Karen's cognition.js into backend-safe Python."""
from __future__ import annotations

import math
import re
import unicodedata


def tokens(value: str) -> set[str]:
    normalized = unicodedata.normalize("NFD", str(value or "").lower())
    normalized = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
    return set(re.findall(r"[a-z0-9]{3,}", normalized))


def rank_memories(query: str, memories: list[dict], limit: int = 8) -> list[dict]:
    query_words = tokens(query)
    ranked = []
    for index, item in enumerate(memories):
        content = str(item.get("content", ""))
        words = tokens(content)
        overlap = len(query_words & words)
        coverage = overlap / len(words) if words else 0.0
        relevance = overlap / math.sqrt(max(1, len(query_words) * len(words))) if query_words else 0.0
        ranked.append({
            **item,
            "score": relevance * 0.8 + coverage * 0.2,
            "_index": index,
        })
    ranked.sort(key=lambda item: (item["score"], item["_index"]), reverse=True)
    matched = [item for item in ranked if item["score"] > 0.05][:limit]
    chosen = {item["_index"] for item in matched}
    recent = [item for item in reversed(ranked) if item["_index"] not in chosen][:max(0, min(2, limit-len(matched)))]
    result = matched + recent
    for item in result:
        item.pop("_index", None)
    return result


def classify_task(query: str) -> dict:
    value = str(query or "").strip()
    words = len(value.split())
    patterns = [
        ("programación", r"\b(codigo|programa|javascript|python|html|css|funcion|depura|error)\b"),
        ("resolución", r"\b(calcula|resuelve|ecuacion|matematic|operacion)\b"),
        ("planificación", r"\b(plan|objetivo|organiza|proyecto|prepara|agenda)\b"),
        ("explicación", r"\b(explica|que es|como funciona|por que|diferencia)\b"),
        ("análisis", r"\b(compara|valora|evalua|analiza|ventajas|desventajas)\b"),
        ("búsqueda", r"\b(busca|investiga|actual|hoy|precio|noticias)\b"),
    ]
    normalized = unicodedata.normalize("NFD", value.lower())
    normalized = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
    kind = next((name for name, pattern in patterns if re.search(pattern, normalized)), "conversación")
    complex_task = words > 30 or bool(re.search(
        r"paso a paso|compara|diseña|programa|investiga|planifica|analiza|resuelve|demuestra|arquitectura|proyecto|varios|completo",
        normalized,
    ))
    return {"kind": kind, "complex": complex_task, "word_count": words}
