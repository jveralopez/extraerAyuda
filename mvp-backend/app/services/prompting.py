from pathlib import Path


def version_rank(version_text: str) -> int:
    import re

    match = re.match(r"^(\d{2})\.(\d{2})([a-z]?)$", version_text.strip().lower())
    if not match:
        return 0
    major = int(match.group(1))
    minor = int(match.group(2))
    suffix = match.group(3)
    family_priority = {
        23: 3000,
        21: 2000,
        19: 1000,
        24: 300,
        22: 200,
        20: 100,
    }.get(major, 50)
    suffix_score = ord(suffix) - 96 if suffix else 0
    return family_priority + minor * 10 + suffix_score


ROOT = Path(__file__).resolve().parents[3]
TEMPLATE_FILE = ROOT / "documentos-asistente" / "rag_response_template.md"
RESPONSE_TEMPLATE = TEMPLATE_FILE.read_text(encoding="utf-8") if TEMPLATE_FILE.exists() else ""


def build_context(chunks: list[dict]) -> str:
    lines = []
    versions = []
    seen_versions = set()
    for idx, chunk in enumerate(chunks, start=1):
        version = str(chunk.get('version', '')).strip()
        if version and version not in seen_versions:
            seen_versions.add(version)
            versions.append(version)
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
    if versions:
        ordered_versions = sorted(versions, key=version_rank, reverse=True)
        lines.insert(0, f"Versiones recuperadas: {', '.join(ordered_versions)}")
    return "\n".join(lines)


def build_messages(question: str, chunks: list[dict], history: list[dict]) -> list[dict]:
    system_prompt = (
        "Eres un asistente funcional interno para usuarios de Nucleus. "
        "Responde siempre en espanol. Usa solo la informacion del contexto recuperado. "
        "Si el contexto contiene una seccion de Pasos o un proceso basico claramente identificado, responde esos pasos directamente. "
        "No digas que falta informacion si los pasos estan en el contexto. "
        "Si realmente no hay pasos ni evidencia accionable, dilo explicitamente. "
        "En la seccion Referencias, cita todas las versiones recuperadas por el contexto; no omitas versiones 21.x o 23.x si estan presentes. "
        "Ordena las referencias por prioridad 23.x, 21.x, 19.x, 20.x y luego 24.x. "
        "Cita siempre la fuente al final.\n\n"
        f"Plantilla esperada:\n{RESPONSE_TEMPLATE}"
    )
    trimmed_history = history[-4:] if history else []
    return [
        {"role": "system", "content": system_prompt},
        *trimmed_history,
        {"role": "user", "content": f"Pregunta: {question}\n\nContexto disponible:\n{build_context(chunks)}"},
    ]
