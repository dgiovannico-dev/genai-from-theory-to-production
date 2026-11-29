from app.application.services.rag_prompt import build_rag_messages, validate_prompt_template
from app.domain.models import Assistant, ChatMessage


def test_validate_template_requires_gaps():
    try:
        validate_prompt_template("no gaps here")
        assert False, "expected validation error"
    except Exception as exc:
        assert "prompt_template" in str(exc)


def test_build_rag_messages_fills_whole_document():
    assistant = Assistant(
        id="1",
        name="demo",
        system_prompt="Be careful.",
        prompt_template="CTX:{context}\nQ:{user_input}",
    )
    messages = [
        ChatMessage(role="user", content="Who is the CEO?"),
        ChatMessage(role="assistant", content="Marta Puig"),
        ChatMessage(role="user", content="Who is the president of France?"),
    ]
    llm_messages, filled = build_rag_messages(
        assistant,
        "CEO: Marta Puig",
        messages,
    )
    assert llm_messages[0].role == "system"
    assert llm_messages[1].content == "CTX:CEO: Marta Puig\nQ:Who is the CEO?"
    assert "president of France" in filled
    assert "CEO: Marta Puig" in filled
