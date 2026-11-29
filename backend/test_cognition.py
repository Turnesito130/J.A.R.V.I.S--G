from cognition import classify_task, rank_memories, tokens


def test_memory_search_normalizes_accents_and_synonyms():
    memories = [
        {"content": "El usuario quiere que JARVIS recuerde sus preferencias."},
        {"content": "El usuario desarrolla proyectos con Python."},
    ]
    ranked = rank_memories("recuerdos del asistente", memories)
    assert ranked
    assert "recuerde" in ranked[0]["content"]


def test_memory_search_does_not_fill_with_unrelated_items():
    memories = [
        {"content": "Prefiere respuestas honestas y directas."},
        {"content": "Está creando un proyecto de programación."},
        {"content": "Le gusta organizar archivos escolares."},
    ]
    ranked = rank_memories("preferencias sobre cocina italiana", memories)
    assert ranked == []


def test_memory_search_is_bounded_and_ranked_by_relevance():
    memories = [
        {"content": "El proyecto usa Python y FastAPI para construir una API."},
        {"content": "Prefiere una interfaz holográfica azul."},
        {"content": "Está programando una aplicación con Python."},
    ]
    ranked = rank_memories("programación Python", memories, limit=1)
    assert len(ranked) == 1
    assert "Python" in ranked[0]["content"]


def test_task_classifier_detects_web_and_multi_step_work():
    result = classify_task(
        "Investiga profundamente las últimas noticias y prepara un informe paso a paso."
    )
    assert result["kind"] == "investigación"
    assert result["needs_web"] is True
    assert result["complex"] is True
    assert result["multi_step"] is True


def test_task_classifier_detects_programming_and_multiple_intents():
    result = classify_task("Analiza este error de Python y explica cómo corregirlo")
    assert result["kind"] == "programación"
    assert "análisis" in result["matched_intents"]
    assert result["complex"] is True


def test_task_classifier_handles_accents_and_plain_conversation():
    assert classify_task("¿Qué es la memoria persistente?")["kind"] == "explicación"
    assert classify_task("Hola, ¿qué tal?")["kind"] == "conversación"


def test_select_history_keeps_newest_messages_within_budget():
    from cognition import select_history
    history = [
        {"role": "user", "content": "old request"},
        {"role": "assistant", "content": "old answer"},
        {"role": "user", "content": "recent request"},
        {"role": "assistant", "content": "recent answer"},
    ]
    selected = select_history(history, max_messages=3, max_chars=100)
    assert [item["content"] for item in selected] == [
        "recent request", "recent answer"
    ]


def test_select_history_drops_old_context_and_orphan_assistant_start():
    from cognition import select_history
    history = [
        {"role": "user", "content": "very old " + "x" * 100},
        {"role": "assistant", "content": "old answer"},
        {"role": "user", "content": "new question"},
    ]
    selected = select_history(history, max_messages=10, max_chars=40)
    assert selected[-1]["content"] == "new question"
    assert selected[0]["role"] == "user"
    assert sum(len(item["content"]) for item in selected) <= 40


def test_task_classifier_marks_comparison_and_planning_as_complex():
    result = classify_task(
        "Compara tres alternativas, analiza sus ventajas y prepara un plan de implementación."
    )
    assert result["kind"] == "planificación"
    assert result["complex"] is True
    assert "análisis" in result["matched_intents"]


def test_short_but_deep_requests_trigger_quality_review():
    prompts = [
        "Compara A y B.",
        "Diseña una arquitectura.",
        "Analiza este error.",
        "Planifica el proyecto.",
        "Resuelve este problema.",
        "Optimiza esta función.",
    ]
    assert all(classify_task(prompt)["complex"] for prompt in prompts)


def test_web_intent_understands_natural_research_verbs():
    prompts = [
        "Averigua cuál es el precio actual.",
        "Consulta las últimas noticias.",
        "Encuentra fuentes sobre energía solar.",
        "Localiza información vigente sobre el tema.",
    ]
    assert all(classify_task(prompt)["needs_web"] for prompt in prompts)


def test_explanation_does_not_trigger_web_search_by_accident():
    result = classify_task("Explícame cómo funciona un buscador web.")
    assert result["needs_web"] is False
    assert result["kind"] == "explicación"


def test_programming_intent_is_not_hidden_by_generic_project_word():
    result = classify_task("Construye una aplicación sencilla.")
    assert result["kind"] == "programación"


def test_depth_and_freshness_flags_are_independent():
    deep = classify_task("Explica con detalle cómo funciona la memoria.")
    current = classify_task("¿Cuál es el estado actual del proyecto?")
    assert deep["complex"] is True
    assert deep["needs_web"] is False
    assert current["needs_web"] is True
