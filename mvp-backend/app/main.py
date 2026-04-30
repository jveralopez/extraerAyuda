# pyright: reportMissingImports=false
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.config import settings
from app.models import QueryRequest, QueryResponse, SourceItem
from app.providers.llm_ollama import OllamaLLM
from app.services.prompting import build_messages
from app.services.retrieval import build_retriever


app = FastAPI(title="Nucleus Assistant MVP", version="0.1.0")
retriever = build_retriever()
llm = OllamaLLM()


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
    chunks = retriever.search(
        question=payload.question,
        version=payload.version,
        module=payload.module,
        top_k=payload.topK,
    )
    if not chunks:
        return QueryResponse(
            answer="No encontre contexto documental suficiente para responder con precision.",
            sources=[],
            used_chunks=0,
            warnings=["sin_resultados_relevantes"],
        )

    messages = build_messages(
        question=payload.question,
        chunks=chunks,
        history=[item.model_dump() for item in payload.history],
    )

    try:
        answer = llm.generate(messages)
    except Exception as exc:  # noqa: BLE001
        return JSONResponse(status_code=500, content={"error": str(exc)})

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
