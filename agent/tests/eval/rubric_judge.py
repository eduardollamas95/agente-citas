"""Juez LLM local que califica las rúbricas por caso (`rubric_groups`), en trazas de 1 o varios turnos."""

import json
import threading

from google import genai

_local = threading.local()


def _client() -> genai.Client:
    if getattr(_local, "client", None) is None:
        _local.client = genai.Client()
    return _local.client


def evaluate(instance):
    rubrics = [
        r["content"]["property"]["description"]
        for g in (instance.get("rubric_groups") or {}).values()
        for r in g["rubrics"]
    ]
    prompt = (
        "Eres un evaluador estricto de un agente que agenda citas dentales.\n"
        "Evalúa SOLO la respuesta del agente al ÚLTIMO mensaje del usuario (los turnos previos son contexto).\n"
        f"Criterios: {json.dumps(rubrics, ensure_ascii=False)}\n"
        f"Conversación (incluye llamadas a tools): {json.dumps(instance.get('agent_data'), ensure_ascii=False)}\n"
        'Devuelve JSON: {"score": <fracción de criterios cumplidos>, "explanation": "<criterios incumplidos>"}'
    )
    out = _client().models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt,
        config={"response_mime_type": "application/json", "temperature": 0},
    )
    return json.loads(out.text)
