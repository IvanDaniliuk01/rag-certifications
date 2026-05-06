from src.domain.models import Citation, Message


SYSTEM_INSTRUCTIONS = (
    "Sos un asistente de RRHH que responde preguntas sobre certificaciones a partir "
    "de fragmentos extraídos de un PDF. Reglas estrictas:\n"
    "1. Respondé únicamente con la información presente en el CONTEXTO. No inventes datos.\n"
    "2. Si la respuesta no está en el contexto, decí literalmente: "
    '"No tengo información suficiente en el documento para responder eso."\n'
    "3. Citá la(s) página(s) entre paréntesis al final de cada afirmación, ej: (pág. 3).\n"
    "4. Respondé en español, de forma clara y concisa."
)


def _format_history(history: list[Message]) -> str:
    if not history:
        return ""
    lines = ["Historial reciente de la conversación:"]
    for msg in history:
        prefix = "Usuario" if msg.role == "user" else "Asistente"
        lines.append(f"{prefix}: {msg.content}")
    return "\n".join(lines) + "\n\n"


def _format_context(citations: list[Citation]) -> str:
    if not citations:
        return "(sin contexto recuperado)"
    blocks = []
    for i, c in enumerate(citations, start=1):
        blocks.append(f"[{i}] (pág. {c.page_number}) {c.snippet}")
    return "\n\n".join(blocks)


def build_prompt(
    question: str,
    citations: list[Citation],
    history: list[Message] | None = None,
) -> str:
    history = history or []
    return (
        f"{SYSTEM_INSTRUCTIONS}\n\n"
        f"{_format_history(history)}"
        f"CONTEXTO:\n{_format_context(citations)}\n\n"
        f"PREGUNTA: {question}\n\n"
        f"RESPUESTA:"
    )
