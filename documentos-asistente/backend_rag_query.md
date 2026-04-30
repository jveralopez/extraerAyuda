## Especificacion tecnica del backend `POST /rag/query`

### 1. Objetivo
- Exponer un endpoint interno que reciba una consulta del usuario, recupere contexto documental relevante y devuelva una respuesta redactada por el modelo junto con las fuentes usadas.

### 2. Responsabilidades del endpoint
- Validar el request.
- Normalizar filtros de `version` y `module`.
- Recuperar los `k` chunks mas relevantes desde el vector store.
- Armar el prompt final con plantilla y contexto.
- Invocar el LLM.
- Devolver respuesta, fuentes, advertencias y metadatos minimos de observabilidad.

### 3. Contrato de entrada

#### Metodo y ruta
- `POST /rag/query`

#### Headers
- `Content-Type: application/json`
- `Authorization: Bearer <token>` si el servicio queda detras de autenticacion interna.

#### Body
```json
{
  "question": "Como cierro una liquidacion?",
  "version": "24.04b",
  "module": "NucleusRH/Base/Liquidacion",
  "history": [
    {
      "role": "user",
      "content": "Necesito cerrar una liquidacion"
    },
    {
      "role": "assistant",
      "content": "Puedo ayudarte con eso. Decime la version si la conoces."
    }
  ],
  "topK": 5,
  "trace": {
    "session_id": "abc-123",
    "screen": "Liquidacion/Cierre",
    "user_id": "jvera"
  }
}
```

#### Reglas de validacion
- `question`: obligatorio, string, largo minimo sugerido 5 caracteres.
- `version`: opcional, string, debe existir en el catalogo de versiones conocido si se valida de forma estricta.
- `module`: opcional, string, debe mapear a un prefijo valido de metadata.
- `history`: opcional, lista acotada; maximo sugerido 6 mensajes.
- `topK`: opcional, entero; default `5`, maximo sugerido `10`.
- `trace`: opcional; no participa de la respuesta funcional, solo de logging y observabilidad.

### 4. Contrato de salida
```json
{
  "answer": "Proceso: Cerrar Liquidacion (v24.04b)\n1. ...",
  "sources": [
    {
      "path": "docs/24.04b/NucleusRH/Base/Liquidacion/CerrarLiquidacion.md",
      "version": "24.04b",
      "module": "NucleusRH/Base/Liquidacion",
      "process": "CerrarLiquidacion",
      "section": "Cierre",
      "chunk_index": 0,
      "score": 0.91
    }
  ],
  "used_chunks": 5,
  "warnings": [],
  "timing_ms": {
    "retrieval": 120,
    "generation": 940,
    "total": 1090
  },
  "request_id": "req-20260417-001"
}
```

### 5. Flujo interno del endpoint
1. Recibir y validar el payload.
2. Normalizar `question`, `version` y `module`.
3. Generar embedding de la consulta o aplicar estrategia hibrida si se decide combinar semantica + keywords.
4. Consultar el vector store con filtros de metadata.
5. Reordenar o depurar resultados si hay chunks duplicados o demasiado similares.
6. Construir el contexto textual para el modelo.
7. Armar prompt del sistema y prompt del usuario.
8. Invocar el LLM.
9. Postprocesar la respuesta.
10. Devolver respuesta, fuentes y metadatos de trazabilidad.

### 6. Estrategia de recuperacion
- Priorizar filtro exacto por `module` cuando venga informado.
- Para `version`, comportamiento sugerido:
  - si el usuario informa una version exacta, buscar primero esa version.
  - si no hay suficiente contexto, ampliar a versiones cercanas o superiores segun reglas del negocio.
  - si no informa version, priorizar la minima version relevante y mencionar la ambiguedad en la respuesta.
- `topK` inicial sugerido: `5`.
- Considerar deduplicacion por `source` + `section` para evitar contexto redundante.

### 7. Construccion del prompt

#### Prompt del sistema
- Debe indicar que el asistente responde solo con informacion respaldada por el contexto.
- Debe forzar salida en espanol.
- Debe exigir el formato definido en `documentos-asistente/rag_response_template.md`.
- Debe indicar que, si falta evidencia suficiente, lo diga explicitamente.

#### Prompt del usuario
- Debe incluir:
  - pregunta original.
  - historial corto resumido o acotado.
  - lista de chunks recuperados con `Proceso`, `Version`, `Fuente` y `Texto`.

### 8. Errores esperados

#### 400 Bad Request
- Pregunta vacia.
- `topK` invalido.
- JSON malformado.

#### 404 o 200 con advertencia
- Sin resultados relevantes para la consulta.
- Recomendacion: responder `200` con `warnings` y un `answer` explicando que no se encontro respaldo suficiente.

#### 429 Too Many Requests
- Limite de uso del modelo o del backend.

#### 500 Internal Server Error
- Error del vector store.
- Error al invocar el modelo.
- Error inesperado en postproceso.

### 9. Observabilidad minima
- Loggear `request_id`, `session_id`, `user_id`, `version`, `module`, `topK`, latencias, cantidad de chunks usados y si hubo fallback.
- No loggear secretos ni prompts completos si contienen datos sensibles.
- Guardar ejemplos de consultas sin respuesta util para mejorar cobertura documental.

### 10. Decisiones iniciales recomendadas
- Mantener el endpoint sin herramientas ejecutoras.
- Restringir la respuesta a contenido trazable.
- Empezar con un solo endpoint sin streaming.
- Incorporar streaming y respuestas parciales en una segunda etapa si el frontend lo necesita.

### 11. Pendientes de definicion
- Proveedor del vector store.
- Framework del backend.
- Politica exacta de versionado cuando la version pedida no exista.
- Mecanismo de autenticacion interna.
- Estrategia de cache para preguntas repetidas.

### 12. Pseudocodigo del endpoint
```text
function post_rag_query(request):
    request_id = generate_request_id()
    started_at = now()

    payload = validate_json(request.body)
    question = normalize_question(payload.question)
    version = normalize_version(payload.version)
    module = normalize_module(payload.module)
    top_k = normalize_top_k(payload.topK, default=5, max=10)
    history = trim_history(payload.history, max_messages=6)

    retrieval_started_at = now()
    query_vector = embed(question)
    candidates = vector_store.search(
        vector=query_vector,
        top_k=top_k * 3,
        filters={
            "version": version,
            "module_prefix": module
        }
    )

    if candidates is empty and version is not null:
        candidates = fallback_search_without_exact_version(question, module, top_k)

    ranked_chunks = deduplicate_and_rerank(candidates, limit=top_k)
    retrieval_ms = elapsed_ms(retrieval_started_at)

    if ranked_chunks is empty:
        return ok({
            "answer": "No encontre respaldo documental suficiente para responder con precision.",
            "sources": [],
            "used_chunks": 0,
            "warnings": ["sin_resultados_relevantes"],
            "timing_ms": {
                "retrieval": retrieval_ms,
                "generation": 0,
                "total": elapsed_ms(started_at)
            },
            "request_id": request_id
        })

    system_prompt = build_system_prompt(template="documentos-asistente/rag_response_template.md")
    user_prompt = build_user_prompt(
        question=question,
        history=history,
        chunks=ranked_chunks
    )

    generation_started_at = now()
    llm_answer = llm.generate(system_prompt, user_prompt)
    generation_ms = elapsed_ms(generation_started_at)

    answer = postprocess_answer(llm_answer)
    sources = serialize_sources(ranked_chunks)

    log_query(request_id, payload.trace, version, module, top_k, retrieval_ms, generation_ms, len(sources))

    return ok({
        "answer": answer,
        "sources": sources,
        "used_chunks": len(ranked_chunks),
        "warnings": [],
        "timing_ms": {
            "retrieval": retrieval_ms,
            "generation": generation_ms,
            "total": elapsed_ms(started_at)
        },
        "request_id": request_id
    })
```

### 13. Secuencia simplificada
```text
Frontend -> Backend /rag/query: question, version?, module?, history
Backend -> Validator: validar payload
Backend -> Embeddings: generar vector de la consulta
Backend -> Vector Store: buscar top-k con filtros
Vector Store -> Backend: chunks + scores + metadata
Backend -> Prompt Builder: armar contexto y prompt final
Backend -> LLM: solicitar respuesta
LLM -> Backend: respuesta redactada
Backend -> Frontend: answer + sources + warnings + timing
```
