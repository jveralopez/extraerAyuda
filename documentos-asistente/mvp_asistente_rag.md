## MVP asistente conversacional RAG

### 1. Alcance funcional
- El MVP sera un asistente conversacional RAG para consultar ayuda funcional de Nucleus a partir de la documentacion en `docs/`.
- El usuario podra hacer preguntas en lenguaje natural como "como cerrar una liquidacion", "que cambio en 24.04b" o "donde se configura X".
- El asistente respondera en espanol con pasos concretos, version aplicable y referencia a la fuente documental.
- Podra usar filtros opcionales de `version` y `modulo` para mejorar precision.
- Mantendra un historial corto de conversacion para interpretar repreguntas.
- No ejecutara acciones en Nucleus ni modificara datos; sera solo consulta guiada.
- Debe operar en despliegues on-premise sin dependencia de internet ni APIs externas.

### 2. Arquitectura
- `Capa de contenido`: documentacion fuente en `docs/`, organizada por version, modulo y proceso.
- `Pipeline offline`:
  - `export_wiki.ps1` actualiza la documentacion.
  - `chunk_docs.py` genera `docs/chunks.jsonl`.
  - proceso local de embeddings genera `docs/embeddings.jsonl` o su equivalente de carga.
- `Vector store local`: almacena embeddings y metadata (`version`, `module`, `process`, `section`, `chunk_index`, `source`).
- `Backend RAG`:
  - recibe la consulta.
  - aplica filtros.
  - recupera chunks relevantes.
  - arma el prompt.
  - llama al modelo local.
  - devuelve respuesta + fuentes.
- `LLM local`: genera la respuesta final siguiendo la plantilla de `documentos-asistente/rag_response_template.md`.
- `Frontend`: widget o panel de chat embebido en Nucleus DOC o portal interno.

### 3. API propuesta
- Endpoint principal: `POST /rag/query`

#### Request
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
      "content": "..."
    }
  ],
  "topK": 5
}
```

#### Response
```json
{
  "answer": "Proceso: Cerrar Liquidacion (v24.04b)\n1. ...",
  "sources": [
    {
      "path": "docs/24.04b/NucleusRH/Base/Liquidacion/CerrarLiquidacion.md",
      "version": "24.04b",
      "module": "NucleusRH/Base/Liquidacion",
      "process": "CerrarLiquidacion",
      "section": "..."
    }
  ],
  "used_chunks": 5,
  "warnings": []
}
```

#### Endpoints opcionales futuros
- `GET /rag/health`
- `POST /rag/reindex`
- `GET /rag/modules`
- `GET /rag/versions`

### 4. Backlog inicial de implementacion

#### Backend
- Crear servicio `/rag/query`.
- Conectar el retrieval al indice vectorial.
- Implementar filtros por version y modulo.
- Incorporar historial corto en el prompt.
- Devolver respuesta y fuentes estructuradas.

#### Prompting
- Consolidar prompt base.
- Usar plantilla de `documentos-asistente/rag_response_template.md`.
- Agregar regla estricta de no inventar contenido.

#### Datos
- Validar calidad de `chunks.jsonl`.
- Generar embeddings con un modelo local y cargarlos en un vector store local.
- Revisar metadata para mejorar recuperacion.

#### Frontend
- Armar un chat simple embebible.
- Mostrar respuesta, fuentes y filtros.
- Permitir copiar ruta fuente o abrir documento.

#### Calidad
- Definir bateria de preguntas por modulo.
- Probar preguntas con y sin version.
- Medir latencia, precision y trazabilidad.

#### Operacion
- Definir proceso de refresco de documentacion.
- Loggear consultas, fuentes usadas y errores.
- Monitorear consultas sin respuesta util.

### 5. Plan por etapas

#### Etapa 1. Base documental y retrieval minimo
- Validar estructura y calidad de `docs/`.
- Regenerar `docs/chunks.jsonl` y `docs/embeddings.jsonl`.
- Elegir y preparar el vector store local.
- Confirmar que la metadata necesaria quede disponible para filtros.

#### Etapa 2. Backend MVP
- Implementar `POST /rag/query`.
- Resolver validacion de request, retrieval, armado de prompt y respuesta estructurada.
- Integrar la plantilla de `documentos-asistente/rag_response_template.md`.
- Agregar logs minimos de observabilidad.

#### Etapa 3. Frontend de chat
- Crear un widget o panel simple de conversacion.
- Enviar `question`, `version`, `module` e historial corto.
- Mostrar respuesta, fuentes y advertencias.

#### Etapa 4. Calidad funcional
- Definir bateria de preguntas por modulo y version.
- Probar respuestas trazables y consistentes.
- Ajustar `topK`, prompts y reglas de filtrado.

#### Etapa 5. Puesta en marcha controlada
- Habilitar el asistente a un grupo interno reducido.
- Monitorear consultas sin respuesta y latencia.
- Priorizar mejoras sobre cobertura, ranking y UX.

### 6. Estrategia de beta incremental
- Si, es totalmente posible mostrar una beta mientras se construye.
- La recomendacion es hacerlo por capas, sin esperar a tener toda la arquitectura final.

#### Beta 0. Prototipo tecnico interno
- Basada en `run_assistant.ps1` o un wrapper minimo.
- Uso solo por el equipo del proyecto.
- Objetivo: validar calidad de respuestas y cobertura documental.
- Debe migrar a runtime local de modelos en lugar de depender de APIs externas.

#### Beta 1. Backend sin UI integrada
- Exponer `POST /rag/query`.
- Probar con Postman, curl o una pagina HTML muy simple.
- Objetivo: estabilizar retrieval, prompt y contrato API.

#### Beta 2. Chat web simple
- Montar una UI basica fuera de Nucleus.
- Mostrar respuesta, fuentes, version y advertencias.
- Objetivo: que negocio vea una experiencia casi real antes de integrar.

#### Beta 3. Integracion embebida controlada
- Insertar el chat en Nucleus DOC o en un portal interno.
- Habilitar solo a usuarios piloto.
- Objetivo: validar UX y utilidad en contexto real.

#### Criterios para que la beta sea util
- Debe dejar claro que es una version beta.
- Debe mostrar siempre las fuentes.
- Debe permitir reportar respuestas incorrectas o incompletas.
- Debe registrar consultas sin respuesta util para iterar rapido.

#### Recomendacion practica
- Empezar cuanto antes con una `Beta 1` y luego pasar rapido a `Beta 2`.
- Asi podemos construir el backend y, en paralelo, ya mostrar avances concretos sin esperar la integracion completa en Nucleus.
