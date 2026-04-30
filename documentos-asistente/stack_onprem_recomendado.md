## Stack tecnico recomendado para on-prem

### 1. Objetivo
- Recomendar un stack base para el MVP on-prem que sea realista para clientes sin internet y permita crecer por etapas.

### 2. Stack recomendado para el MVP

#### Backend
- Python.
- Motivo: acelera integracion con retrieval, embeddings, runtimes locales y prototipos RAG.

#### API
- FastAPI o similar.
- Motivo: simplicidad para exponer `POST /rag/query`, healthchecks y endpoints administrativos.

#### Vector store
- Recomendacion principal: `pgvector`.
- Alternativa: `Qdrant`.

#### Runtime del LLM local
- Recomendacion inicial: `Ollama` para pilotos o entornos simples.
- Alternativa de mayor escala: `vLLM`.
- Alternativa de bajo nivel: `llama.cpp`.

#### LLM local
- Candidatos para evaluar:
  - `Llama 3.1`
  - `Mistral`
  - `Qwen`
- La eleccion final depende de idioma, hardware disponible y calidad observada en pruebas funcionales.

#### Embeddings locales
- Usar un modelo local dedicado de embeddings.
- Candidatos a evaluar:
  - `bge`
  - `e5`
  - variantes multilingues aptas para espanol

#### Frontend
- UI web simple embebible en Nucleus o portal.
- Mantener el frontend desacoplado del runtime del modelo.

### 3. Recomendacion por tipo de cliente

#### Cliente pequeno o piloto interno
- Backend Python
- Ollama
- Modelo local mediano
- pgvector
- UI web simple

#### Cliente mediano
- Backend Python
- Ollama o vLLM segun hardware
- pgvector o Qdrant
- UI embebida en portal o Nucleus DOC

#### Cliente grande
- Backend Python
- vLLM con GPU
- Qdrant o pgvector administrado por el cliente
- Observabilidad y despliegue segmentado por servicios

### 4. Recomendacion principal para arrancar
- Para el primer MVP interno:
  - Python + FastAPI
  - pgvector
  - Ollama
  - modelo local conversacional mediano
  - modelo local de embeddings
- Motivo:
  - baja complejidad inicial
  - despliegue factible en clientes on-prem
  - permite migrar luego a una arquitectura mas potente sin rehacer todo

### 4.1 Decision cerrada para el primer prototipo
- Prototipo inicial:
  - `Python + FastAPI`
  - `Ollama`
  - retrieval transitorio sobre `docs/chunks.jsonl`
  - evolucion posterior a `pgvector`
- Motivo:
  - permite mostrar una beta ya mismo con el runtime local correcto.
  - reduce riesgo de infraestructura en la primera iteracion.

### 5. Componentes a desacoplar desde el inicio
- proveedor de embeddings
- proveedor del vector store
- proveedor del LLM local
- politica de retrieval
- plantilla de respuesta

### 6. No recomendados para este escenario
- APIs externas SaaS como dependencia obligatoria.
- servicios que requieran internet para operar en tiempo real.
- arquitectura atada a un vendor unico sin opcion local.

### 7. Decisiones tecnicas pendientes
- modelo local final para espanol funcional
- tamano maximo de modelo por perfil de cliente
- soporte CPU-only versus GPU
- criterio de fallback cuando no haya capacidad de inferencia suficiente
