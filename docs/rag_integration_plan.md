## Plan de integración RAG en Nucleus DOC

### 1. Pipeline offline
- Ejecutar `export_wiki.ps1` para refrescar `docs/<versión>/*.md`.
- Ejecutar `chunk_docs.ps1` para regenerar `docs/chunks.jsonl` con metadata (versión, módulo, proceso, sección, path).
- Ejecutar `vectorize_chunks.ps1` (requiere `OPENAI_API_KEY`) para producir `docs/embeddings.jsonl` listo para carga en el vector store.

### 2. Carga al vector store
- Elegir proveedor (pgvector, Pinecone, milvus, etc.).
- Crear esquema con campos: `id`, `vector`, `version`, `module`, `process`, `section`, `chunk_index`, `source`.
- Ingerir `embeddings.jsonl`, manteniendo `version` como filtro y `source` para mostrar referencias.

### 3. Servicio de recuperación
- API REST/GraphQL interno (`/rag/query`) que reciba `{ question, version?, module? }`.
- El servicio filtra primero por `version` (>= solicitada) y `module` si se provee; si no, busca en todo el índice.
- Devuelve los `k` chunks más relevantes (texto + metadata) para el LLM.

### 4. Ensamblado de la respuesta
- Prompt base:
  - Instrucciones del asistente + resumen del usuario.
  - Lista de chunks recuperados (cada uno con `Proceso`, `Versión`, `Texto` y `Fuente`).
  - Recordatorio de usar la plantilla definida en `docs/rag_response_template.md`.
- Modelo sugerido: `gpt-4.1` o `gpt-4.1-mini` para balancear costo/calidad.

### 5. Embebido en Nucleus DOC / Portal
- Exponer un widget (panel flotante o columna lateral) que envíe la consulta al servicio `/rag/query`.
- Mostrar la respuesta con formato de plantilla + enlaces "Ver fuente" que abran el `.md` correspondiente en Nucleus DOC.
- Mantener historial de conversación en frontend para que el backend pueda enviar la última respuesta como contexto adicional.

### 6. Monitoreo y refresco
- Agendar job nocturno o bajo demanda que vuelva a ejecutar scripts cuando haya cambios en `C:\Proyectos\Base`.
- Loggear consultas, chunks usados y latencias para ajustar `ChunkSize`, `k` y prompts.
- Añadir pruebas de smoke: preguntas conocidas por módulo/versión para detectar regresiones.
