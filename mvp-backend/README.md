## Backend MVP on-prem

Base inicial del backend real del asistente conversacional on-prem.

### Stack
- FastAPI
- Ollama como runtime local del LLM
- retrieval inicial sobre `docs/chunks.jsonl`
- preparado para evolucionar a `pgvector`

### Arranque esperado
```powershell
pip install -r .\mvp-backend\requirements.txt
$env:NUCLEUS_LLM_MODEL = "llama3.1:8b"
uvicorn app.main:app --app-dir .\mvp-backend --reload
```

### Estado
- Esta base ya separa API, retrieval, prompting y proveedor LLM.
- El retrieval actual es de transicion; el siguiente paso es reemplazar `ChunkFileRetriever` por un repositorio sobre `pgvector`.
