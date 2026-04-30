## Decision tecnica del primer prototipo on-prem

### Decision
- El primer prototipo on-prem del asistente se construira con:
  - `Python`
  - `FastAPI`
  - `pgvector`
  - `Ollama`
  - modelo local conversacional mediano
  - modelo local de embeddings

### Motivos
- Minimiza complejidad para un piloto interno.
- Mantiene el despliegue 100% dentro de la red del cliente.
- Permite correr en entornos con o sin internet.
- Facilita una evolucion posterior a `Qdrant` o `vLLM` sin rehacer toda la aplicacion.

### Decision de corto plazo para la beta visible
- La beta actual se adapta para usar `Ollama` como runtime local del LLM.
- El retrieval sigue siendo lexical sobre `docs/chunks.jsonl` en esta etapa.
- El objetivo de esta beta no es rendimiento final, sino mostrar experiencia funcional interna sin proveedores externos.

### Decision para el MVP real
- El backend objetivo deja de ser un script unico y pasa a una app modular.
- Se expone `POST /rag/query` como API estable.
- El retrieval se desacopla de la generacion.
- El proveedor del LLM se abstrae para que luego pueda cambiar de `Ollama` a otro runtime local.

### Componentes seleccionados

#### LLM local
- Runtime inicial: `Ollama`.
- Motivo: instalacion simple y operacion accesible para pilotos.

#### Vector store
- `pgvector`.
- Motivo: buena compatibilidad con entornos on-prem y menor complejidad operativa para clientes ya estandarizados en PostgreSQL.

#### Backend
- `FastAPI`.
- Motivo: API clara, facil de mantener y preparada para crecer.

#### Embeddings
- Proveedor local desacoplado.
- Motivo: no fijar aun el modelo final antes de las pruebas de calidad en espanol.

### Lo que se posterga
- `Qdrant` como opcion principal.
- `vLLM` como runtime por defecto.
- streaming de respuestas.
- historial conversacional persistente.
- tooling ejecutor.

### Criterio de evolucion
- Si el piloto necesita mas rendimiento, el siguiente paso sera mover inferencia a GPU y evaluar `vLLM`.
- Si la operacion de `pgvector` no alcanza, se evaluara `Qdrant` sin cambiar el contrato del backend.
