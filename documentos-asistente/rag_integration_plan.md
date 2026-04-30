## Plan de integracion RAG en Nucleus DOC

### 1. Pipeline offline
- Ejecutar `export_wiki.ps1` para refrescar `docs/<version>/*.md`.
- Ejecutar `chunk_docs.ps1` para regenerar `docs/chunks.jsonl` con metadata (version, modulo, proceso, seccion, path).
- Ejecutar un proceso local de embeddings para producir `docs/embeddings.jsonl` o el artefacto de carga equivalente listo para el vector store local.

### 2. Carga al vector store
- Elegir proveedor on-prem (pgvector, Qdrant, Milvus, etc.).
- Crear esquema con campos: `id`, `vector`, `version`, `module`, `process`, `section`, `chunk_index`, `source`.
- Ingerir `embeddings.jsonl`, manteniendo `version` como filtro y `source` para mostrar referencias.

### 3. Servicio de recuperacion
- API REST/GraphQL interno (`/rag/query`) que reciba `{ question, version?, module? }`.
- El servicio filtra primero por `version` (>= solicitada) y `module` si se provee; si no, busca en todo el indice.
- Devuelve los `k` chunks mas relevantes (texto + metadata) para el LLM.

### 4. Ensamblado de la respuesta
- Prompt base:
  - Instrucciones del asistente + resumen del usuario.
  - Lista de chunks recuperados (cada uno con `Proceso`, `Version`, `Texto` y `Fuente`).
  - Recordatorio de usar la plantilla definida en `documentos-asistente/rag_response_template.md`.
- Modelo sugerido: LLM local desplegado dentro de la red del cliente.

### 5. Embebido en Nucleus DOC / Portal
- Exponer un widget (panel flotante o columna lateral) que envie la consulta al servicio `/rag/query`.
- Mostrar la respuesta con formato de plantilla + enlaces "Ver fuente" que abran el `.md` correspondiente en Nucleus DOC.
- Mantener historial de conversacion en frontend para que el backend pueda enviar la ultima respuesta como contexto adicional.

### 6. Monitoreo y refresco
- Agendar job nocturno o bajo demanda que vuelva a ejecutar scripts cuando haya cambios en `C:\Proyectos\Base`.
- Loggear consultas, chunks usados y latencias para ajustar `ChunkSize`, `k` y prompts.
- Anadir pruebas de smoke: preguntas conocidas por modulo/version para detectar regresiones.
- Mantener el servicio operativo aun en entornos sin conectividad externa.
