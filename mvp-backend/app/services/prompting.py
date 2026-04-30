from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
TEMPLATE_FILE = ROOT / "documentos-asistente" / "rag_response_template.md"
RESPONSE_TEMPLATE = TEMPLATE_FILE.read_text(encoding="utf-8") if TEMPLATE_FILE.exists() else ""


def build_context(chunks: list[dict]) -> str:
    lines = []
    for idx, chunk in enumerate(chunks, start=1):
        lines.append(
            (
                f"{idx}. Proceso: {chunk.get('process', '')} | "
                f"Version: {chunk.get('version', '')} | "
                f"Seccion: {chunk.get('section', '')}\n"
                f"Modulo: {chunk.get('module', '')}\n"
                f"Fuente: {chunk.get('source', '')}\n"
                f"Texto: {chunk.get('text', '')}\n"
            )
        )
    return "\n".join(lines)


def build_messages(question: str, chunks: list[dict], history: list[dict]) -> list[dict]:
    system_prompt = (
        "Eres un asistente funcional interno para usuarios de Nucleus. "
        "Responde siempre en espanol. Usa solo la informacion del contexto recuperado. "
        "Si no hay evidencia suficiente, dilo explicitamente. "
        "Cita siempre la fuente al final.\n\n"
        f"Plantilla esperada:\n{RESPONSE_TEMPLATE}"
    )
    trimmed_history = history[-4:] if history else []
    return [
        {"role": "system", "content": system_prompt},
        *trimmed_history,
        {"role": "user", "content": f"Pregunta: {question}\n\nContexto disponible:\n{build_context(chunks)}"},
    ]
