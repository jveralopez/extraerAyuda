## Beta 1 minima del asistente

### Objetivo
- Tener una beta visible del asistente mientras se construye la arquitectura final.
- Validar rapidamente calidad de respuestas, fuentes y filtros sin esperar integracion en Nucleus.

### Alcance
- UI web local simple.
- Endpoint `POST /rag/query` montado en un servidor HTTP minimo.
- Retrieval sobre `docs/chunks.jsonl` con busqueda lexical.
- Generacion de respuesta con `Ollama` y plantilla del asistente.
- Filtros por `version` y `module`.

### Implementacion actual
- `beta-asistente/server.py`: servidor local con endpoint `/rag/query` y pagina web simple.
- `beta-asistente/static/index.html`: interfaz de prueba para consultas manuales.
- `beta-asistente/run_beta.ps1`: launcher rapido para entorno Windows.

### Como probarla
1. Confirmar que exista `docs/chunks.jsonl`.
2. Tener `Ollama` levantado localmente.
3. Tener descargado el modelo configurado en `NUCLEUS_ASSISTANT_MODEL`.
3. Ejecutar `powershell -File .\beta-asistente\run_beta.ps1`.
4. Abrir `http://127.0.0.1:8765`.

### Limitaciones conscientes
- No usa vector store todavia.
- No guarda historial real en backend.
- No esta embebida en Nucleus.
- No usa streaming.
- El retrieval es suficiente para demo, pero no representa la calidad final del MVP.
- Usa runtime local del LLM, pero aun no usa embeddings locales ni retrieval vectorial.

### Siguiente evolucion recomendada
- Reemplazar retrieval lexical por consulta al vector store.
- Mantener la misma UI para que negocio vea continuidad.
- Conectar luego esta beta a `POST /rag/query` definitivo para convertirla en Beta 2 sin rehacer la demo.
