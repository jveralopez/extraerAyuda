# pyright: reportMissingImports=false
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pathlib import Path

from app.config import settings
from app.models import QueryRequest, QueryResponse, SourceItem
from app.providers.llm_ollama import OllamaLLM
from app.services.prompting import build_messages
from app.services.retrieval import build_retriever


app = FastAPI(title="Nucleus Assistant MVP", version="0.1.0")
retriever = build_retriever()
llm = OllamaLLM()


def canonical_name(chunk: dict) -> str:
    return Path(str(chunk.get("source", "")).replace("\\", "/")).name.lower()


def is_index_chunk(chunk: dict) -> bool:
    return canonical_name(chunk).endswith("indice.md")


def detect_ambiguity(question: str, chunks: list[dict]) -> list[dict]:
    q = question.lower()
    manual_novedades_query = "carga manual" in q and ("novedad" in q or "novedades" in q)
    liquidacion_consulta_query = "liquidacion" in q and any(token in q for token in ("consultar", "ver", "donde", "dónde", "mostrar"))
    recibo_legajo_query = "recibo" in q and "legajo" in q
    egreso_legajo_query = "egresar" in q and "legajo" in q
    if len(chunks) < 2:
        return []

    if liquidacion_consulta_query:
        return []

    if recibo_legajo_query:
        return []

    if egreso_legajo_query:
        return []

    if manual_novedades_query:
        manual_candidates = []
        seen_names = set()
        for chunk in chunks:
            name = canonical_name(chunk)
            if name in seen_names:
                continue
            seen_names.add(name)
            manual_candidates.append(chunk)
            if len(manual_candidates) >= 3:
                break
        return manual_candidates if len(manual_candidates) >= 2 else []

    top_score = float(chunks[0].get("score", 0))
    threshold = max(20.0, top_score * 0.15)
    candidates = []
    seen = set()
    for chunk in chunks:
        name = canonical_name(chunk)
        if name in seen:
            continue
        seen.add(name)
        if float(chunk.get("score", 0)) < top_score - threshold:
            break
        candidates.append(chunk)
        if len(candidates) >= 3:
            break

    if len(candidates) < 2:
        return []

    first, second = candidates[0], candidates[1]
    if canonical_name(first) == canonical_name(second):
        return []

    if is_index_chunk(first) and not is_index_chunk(second):
        return candidates

    if float(first.get("score", 0)) - float(second.get("score", 0)) <= threshold:
        return candidates

    return []


def apply_selected_choice(chunks: list[dict], selected_choice: dict | None) -> list[dict]:
    if not selected_choice:
        return chunks

    selected_source = str(selected_choice.get("source", "")).strip().lower()
    if not selected_source:
        return chunks

    matched = [chunk for chunk in chunks if str(chunk.get("source", "")).strip().lower() == selected_source]
    return matched or chunks


def clarify_ambiguity(question: str, candidates: list[dict]) -> str:
    options = []
    for idx, chunk in enumerate(candidates[:3], start=1):
        title = str(chunk.get("section", "")).strip() or str(chunk.get("process", "")).strip()
        module = str(chunk.get("module", "")).strip()
        version = str(chunk.get("version", "")).strip()
        options.append(f"{idx}. {title} ({module} {version})")
    return (
        f"Tu consulta \"{question}\" es ambigua.\n"
        f"¿Te referís a alguna de estas opciones?\n" + "\n".join(options) +
        "\nDecime el número o el nombre exacto y te doy los pasos correctos."
    )


def unique_versions(chunks: list[dict]) -> list[str]:
    versions = []
    seen = set()
    for chunk in chunks:
        version = str(chunk.get("version", "")).strip()
        if version and version not in seen:
            seen.add(version)
            versions.append(version)
    return sorted(versions, reverse=True)


def unique_sources(chunks: list[dict]) -> list[str]:
    sources = []
    seen = set()
    for chunk in chunks:
        source = str(chunk.get("source", "")).strip()
        if source and source not in seen:
            seen.add(source)
            sources.append(source)
    return sources


def append_verified_references(answer: str, chunks: list[dict]) -> str:
    versions = unique_versions(chunks)
    sources = unique_sources(chunks)
    if not versions and not sources:
        return answer

    ref_lines = ["**Referencias verificadas:**"]
    if versions:
        ref_lines.append(f"- Versiones recuperadas: {', '.join(versions)}")
    for source in sources:
        ref_lines.append(f"- Fuente: {source}")
    return f"{answer.rstrip()}\n\n" + "\n".join(ref_lines)


def build_fallback_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return "No encontre contexto documental suficiente para responder con precision."

    top = chunks[0]
    process = str(top.get("process", "")).strip() or "Proceso"
    version = str(top.get("version", "")).strip()
    title = str(top.get("section", "")).strip() or question.strip()
    lines = [f"## Proceso: {title} ({version})" if version else f"## Proceso: {title}", ""]

    sections_seen = set()
    for chunk in chunks[:4]:
        section = str(chunk.get("section", "")).strip()
        text = str(chunk.get("text", "")).strip()
        key = (section, text)
        if key in sections_seen:
            continue
        sections_seen.add(key)
        if section:
            lines.append(f"### {section}")
        if text:
            lines.append(text)
            lines.append("")

    if not any(line.strip() for line in lines[2:]):
        lines.extend([f"- Fuente principal: {process}", "- No pude extraer pasos detallados del contexto."])

    return "\n".join(lines).strip()


@app.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "app": settings.app_name,
        "llm_provider": settings.llm_provider,
        "llm_model": settings.llm_model,
        "vector_backend": settings.vector_backend,
    }


@app.post("/rag/query", response_model=QueryResponse)
def rag_query(payload: QueryRequest):
    selected_choice = payload.selectedChoice or {}
    selected_source = str(selected_choice.get("source", "")).strip()
    selected_version = str(selected_choice.get("version", "")).strip() or payload.version
    selected_module = str(selected_choice.get("module", "")).strip() or payload.module
    chunks = retriever.search(
        question=payload.question,
        version=selected_version,
        module=selected_module,
        top_k=payload.topK,
    )
    chunks = apply_selected_choice(chunks, selected_choice)
    if not chunks:
        return QueryResponse(
            answer="No encontre contexto documental suficiente para responder con precision.",
            sources=[],
            used_chunks=0,
            warnings=["sin_resultados_relevantes"],
        )

    ambiguous_candidates = [] if selected_source else detect_ambiguity(payload.question, chunks)
    if not selected_source and not ambiguous_candidates and "carga manual" in payload.question.lower() and ("novedad" in payload.question.lower() or "novedades" in payload.question.lower()):
        ambiguity_chunks = retriever.search(
            question=payload.question,
            version=selected_version,
            module=selected_module,
            top_k=max(payload.topK, 25),
        )
        ambiguity_chunks = apply_selected_choice(ambiguity_chunks, selected_choice)
        ambiguous_candidates = detect_ambiguity(payload.question, ambiguity_chunks)
    if ambiguous_candidates:
        sources = [
            SourceItem(
                path=chunk.get("source", ""),
                version=chunk.get("version", ""),
                module=chunk.get("module", ""),
                process=chunk.get("process", ""),
                section=chunk.get("section", ""),
                score=chunk.get("score", 0),
            )
            for chunk in ambiguous_candidates
        ]
        return QueryResponse(
            answer=clarify_ambiguity(payload.question, ambiguous_candidates),
            sources=sources,
            used_chunks=len(ambiguous_candidates),
            warnings=["consulta_ambigua"],
        )

    messages = build_messages(
        question=payload.question,
        chunks=chunks,
        history=[item.model_dump() for item in payload.history],
    )

    try:
        answer = llm.generate(messages)
    except Exception as exc:  # noqa: BLE001
        answer = build_fallback_answer(payload.question, chunks)
        sources = [
            SourceItem(
                path=chunk.get("source", ""),
                version=chunk.get("version", ""),
                module=chunk.get("module", ""),
                process=chunk.get("process", ""),
                section=chunk.get("section", ""),
                score=chunk.get("score", 0),
            )
            for chunk in chunks
        ]
        return QueryResponse(
            answer=append_verified_references(answer, chunks),
            sources=sources,
            used_chunks=len(chunks),
            warnings=["llm_unavailable"],
        )

    answer = append_verified_references(answer, chunks)

    sources = [
        SourceItem(
            path=chunk.get("source", ""),
            version=chunk.get("version", ""),
            module=chunk.get("module", ""),
            process=chunk.get("process", ""),
            section=chunk.get("section", ""),
            score=chunk.get("score", 0),
        )
        for chunk in chunks
    ]

    return QueryResponse(
        answer=answer,
        sources=sources,
        used_chunks=len(chunks),
        warnings=[],
    )
