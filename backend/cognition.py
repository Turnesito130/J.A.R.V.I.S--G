"""Explainable intent routing and relevance-ranked memory retrieval for J.A.R.V.I.S."""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter

STOPWORDS = set("""
a al algo algunas algunos ante bajo bien cada casi como con contra cual cuales cuando
de del desde donde durante e el ella ellas ellos en entre era es esa esas ese eso esos
esta estas este esto estos fue ha hacia hasta hay la las le les lo los mas me mi mis
mucha muchas mucho muchos muy nada ni no nos o os otra otras otro otros para pero poco
por porque que quien se ser si sin sobre son su sus te tener tiene todo todos tu tus
un una unas uno unos y ya the and for with you your are
""".split())

SYNONYMS = {
    "archivo": "fichero", "archivos": "fichero", "ficheros": "fichero",
    "recuerde": "memoria", "recuerda": "memoria", "recuerdan": "memoria",
    "recordar": "memoria", "recuerdos": "memoria", "recuerdo": "memoria",
    "programar": "codigo", "programacion": "codigo", "desarrollar": "codigo",
    "arreglar": "corregir", "reparar": "corregir", "depurar": "corregir",
    "buscar": "investigar", "busqueda": "investigar", "investigacion": "investigar",
    "explicacion": "explicar", "explicame": "explicar",
    "averigua": "investigar", "averiguar": "investigar", "consulta": "investigar",
    "consultar": "investigar", "encuentra": "investigar", "localiza": "investigar",
    "comprobacion": "verificar", "comprueba": "verificar", "verifica": "verificar",
    "resumeme": "resumir", "resumen": "resumir", "sintetiza": "resumir",
    "organiza": "organizar", "ordena": "organizar", "estructura": "organizar",
    "disena": "disenar", "diseno": "disenar", "construye": "codigo",
    "implementa": "codigo", "implementacion": "codigo", "optimiza": "optimizar",
    "mejora": "optimizar", "mejorar": "optimizar", "diagnostica": "diagnosticar",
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
        token = SYNONYMS.get(token, token)
        if token.startswith("honest"):
            token = "honestidad"
        elif len(token) > 6 and token.endswith("mente"):
            token = token[:-5]
        elif len(token) > 5 and token.endswith("es"):
            token = token[:-2]
        elif len(token) > 4 and token.endswith("s"):
            token = token[:-1]
        result.append(token)
    return result

def rank_memories(query: str, memories: list[dict], limit: int = 8) -> list[dict]:
    """BM25-style lexical ranking; unrelated memories are never added as filler."""
    query_terms = Counter(tokens(query))
    if not query_terms or not memories or limit <= 0:
        return []
    docs = [tokens(item.get("content", "")) for item in memories]
    avg_len = sum(map(len, docs)) / max(1, len(docs))
    df = {term: sum(term in set(doc) for doc in docs) for term in query_terms}
    ranked = []
    for index, (item, doc) in enumerate(zip(memories, docs)):
        if not doc:
            continue
        counts = Counter(doc)
        score = 0.0
        for term, q_count in query_terms.items():
            frequency = counts[term]
            if not frequency:
                continue
            idf = math.log(1 + (len(docs) - df[term] + 0.5) / (df[term] + 0.5))
            denominator = frequency + 1.2 * (0.25 + 0.75 * len(doc) / max(1.0, avg_len))
            score += idf * (frequency * 2.2 / denominator) * min(q_count, 2)
        coverage = len(set(query_terms) & set(doc)) / max(1, len(query_terms))
        phrase_bonus = 0.35 if normalize(query) in normalize(item.get("content", "")) else 0
        score = score * (0.7 + 0.3 * coverage) + phrase_bonus
        if score > 0:
            ranked.append({**item, "score": round(score, 4), "_index": index})
    ranked.sort(key=lambda item: (item["score"], item["_index"]), reverse=True)
    result = ranked[:limit]
    for item in result:
        item.pop("_index", None)
    return result

TASK_PATTERNS = [
    ("investigación", r"\b(busca|buscar|investiga|investigar|averigua|averiguar|consulta|consultar|encuentra|localiza|fuentes|noticias|precio|actualidad|ultimo|ultima|reciente|hoy|ahora mismo)\b"),
    ("programación", r"\b(codigo|programa|javascript|python|html|css|funcion|corregir|error|bug|repositorio|github|app|aplicacion|implementa|construye)\b"),
    ("resolución", r"\b(calcula|resuelve|resolver|ecuacion|matematic|operacion|cuanto es|soluciona)\b"),
    ("planificación", r"\b(plan|planifica|objetivo|organiza|proyecto|prepara|agenda|itinerario|pasos|estructura|disena|disenar)\b"),
    ("explicación", r"\b(explica|explicar|que es|como funciona|por que|diferencia|ensename|aclarame)\b"),
    ("análisis", r"\b(compara|comparar|valora|evalua|analiza|analizar|ventajas|desventajas|opinion|merece la pena|critica)\b"),
]

def classify_task(query: str) -> dict:
    """Route by intent, depth and freshness without mistaking explanation for web search."""
    value = normalize(query)
    words = len(value.split())
    matches = [name for name, pattern in TASK_PATTERNS if re.search(pattern, value)]
    kind = matches[0] if matches else "conversación"

    explicit_web = bool(re.search(
        r"\b(busca|buscar|investiga|investigar|averigua|averiguar|consulta|consultar|"
        r"encuentra|localiza|dame fuentes|consulta internet|mira en internet|"
        r"ultimas noticias|que ha pasado|que ocurre hoy)\b", value))
    freshness = bool(re.search(
        r"\b(actualmente|hoy|ahora mismo|ultimo|ultima|reciente|noticias|"
        r"precio actual|estado actual|este ano|202[5-9]|vigente|en directo)\b", value))
    depth_request = bool(re.search(
        r"\b(profundamente|con detalle|detalladamente|paso a paso|por fases|"
        r"de principio a fin|completo|completa|exhaustivo|exhaustiva|"
        r"compara|comparar|analiza|analizar|disena|disenar|planifica|"
        r"implementa|implementacion|optimiza|diagnostica|resuelve|resolver)\b", value))
    multi_step = bool(re.search(
        r"paso a paso|por fases|primero.*despues|de principio a fin|"
        r"varios archivos|varias funciones|arquitectura|planifica|"
        r"profundamente|completo|completa|implementacion", value))
    complex_task = words > 24 or multi_step or depth_request or len(matches) > 1
    return {
        "kind": kind,
        "complex": complex_task,
        "needs_web": explicit_web or freshness,
        "word_count": words,
        "matched_intents": matches,
        "multi_step": multi_step,
    }


def select_history(history: list[dict], max_messages: int = 24, max_chars: int = 36000) -> list[dict]:
    """Keep the newest complete turns within a bounded context budget."""
    if max_messages <= 0 or max_chars <= 0:
        return []
    selected = []
    used = 0
    for item in reversed(history):
        role = str(item.get("role", ""))
        content = str(item.get("content", ""))
        if role not in {"user", "assistant"} or not content:
            continue
        remaining = max_chars - used
        if remaining <= 0:
            break
        if len(content) > remaining:
            # Do not keep a misleading fragment of an old message.
            if not selected:
                selected.append({"role": role, "content": content[-remaining:]})
            break
        selected.append({"role": role, "content": content})
        used += len(content)
        if len(selected) >= max_messages:
            break
    selected.reverse()
    # A model conversation should not begin with an assistant message.
    while selected and selected[0]["role"] == "assistant":
        selected.pop(0)
    return selected
