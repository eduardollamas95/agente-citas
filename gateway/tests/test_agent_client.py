from app.agent_client import final_text


def test_final_text_skips_tools_and_user():
    events = [
        {"author": "user", "content": {"role": "user", "parts": [{"text": "hola"}]}},
        {"author": "agente_citas", "content": {"role": "model", "parts": [{"function_call": {"name": "x"}}]}},
        {"author": "agente_citas", "content": {"role": "user", "parts": [{"function_response": {"name": "x"}}]}},
        {"author": "agente_citas", "content": {"role": "model", "parts": [{"text": "Hay "}, {"text": "horarios"}]}},
    ]
    assert final_text(events) == "Hay horarios"


def test_final_text_empty():
    assert final_text([]) == ""
