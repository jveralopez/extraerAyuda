## Contrato tecnico del vector store y metadata

### 1. Objetivo
- Definir como se almacenan los chunks vectorizados del corpus de Nucleus para que el backend RAG pueda filtrar, recuperar y citar contenido de manera consistente.

### 2. Unidad de indexacion
- La unidad de indexacion es el chunk generado desde `docs/chunks.jsonl`.
- Cada registro representa una porcion de una seccion de un documento Markdown.
- La generacion actual proviene de `chunk_docs.py` y usa:
  - `CHUNK_SIZE = 900`
  - `CHUNK_OVERLAP = 150`

### 3. Campos minimos obligatorios
- `id`: identificador unico del registro en el vector store.
- `vector`: embedding numerico del chunk.
- `text`: texto del chunk.
- `version`: version funcional del documento.
- `module`: modulo o ruta funcional intermedia.
- `process`: nombre del proceso o archivo sin extension.
- `section`: titulo de la seccion Markdown.
- `chunk_index`: posicion del chunk dentro de la seccion o documento.
- `source`: ruta relativa del Markdown fuente dentro de `docs/`.

### 4. Campos recomendados
- `document_id`: identificador estable por documento, por ejemplo `version + source`.
- `section_id`: identificador estable por seccion, por ejemplo `document_id + section`.
- `chunk_id`: identificador estable por chunk, por ejemplo `source + section + chunk_index`.
- `module_root`: modulo de primer nivel, por ejemplo `NucleusRH` o `NucleusWF`.
- `product_area`: alias funcional si luego se quiere agrupar por dominio.
- `ingested_at`: fecha/hora de carga al vector store.
- `embedding_model`: modelo usado para generar el vector.
- `content_hash`: hash del texto para detectar cambios y evitar reprocesos innecesarios.
- `language`: por defecto `es`.

### 5. Esquema logico sugerido

#### Documento vectorial
```json
{
  "id": "24.04b|NucleusRH/Base/Liquidacion/CerrarLiquidacion.md|Cierre|0",
  "vector": [0.123, -0.456],
  "text": "Texto del chunk...",
  "version": "24.04b",
  "module": "NucleusRH/Base/Liquidacion",
  "module_root": "NucleusRH",
  "process": "CerrarLiquidacion",
  "section": "Cierre",
  "chunk_index": 0,
  "source": "24.04b/NucleusRH/Base/Liquidacion/CerrarLiquidacion.md",
  "document_id": "24.04b|24.04b/NucleusRH/Base/Liquidacion/CerrarLiquidacion.md",
  "section_id": "24.04b|24.04b/NucleusRH/Base/Liquidacion/CerrarLiquidacion.md|Cierre",
  "embedding_model": "text-embedding-3-large",
  "language": "es"
}
```

### 6. Reglas de construccion de metadata
- `version`: se toma del primer segmento de la ruta relativa bajo `docs/`.
- `module`: se arma con la ruta intermedia entre `version` y el nombre del archivo.
- `process`: nombre del archivo sin `.md`.
- `section`: heading Markdown detectado por `chunk_docs.py`; si no hay heading, puede quedar vacio.
- `source`: debe mantenerse relativa a `docs/` para que el frontend pueda mostrar una referencia estable.
- `module_root`: primer segmento de `module`.

### 7. Reglas de identificacion
- `id` debe ser estable entre reindexaciones mientras no cambie `source`, `section` y `chunk_index`.
- Si cambia el contenido pero no la posicion logica, se recomienda mantener `id` y actualizar `content_hash`.
- Si cambia la estructura del documento de forma importante, la reindexacion puede regenerar nuevos ids; en ese caso deben invalidarse caches asociadas.

### 8. Capacidades minimas del vector store
- Busqueda por similitud vectorial.
- Filtros por metadata exacta al menos en:
  - `version`
  - `module`
  - `module_root`
  - `process`
- Devolucion de score de similitud.
- Upsert por `id`.
- Borrado por lote o por `document_id` para refrescos incrementales.

### 9. Consultas tipicas esperadas

#### Consulta con version y modulo
- Buscar top `k` por similitud filtrando `version = 24.04b` y `module LIKE NucleusRH/Base/Liquidacion%`.

#### Consulta sin version
- Buscar top `k` en todo el indice o acotado por `module_root` si el frontend conoce el contexto.

#### Consulta con deduplicacion
- Recuperar top `n`, luego colapsar resultados repetidos por `source + section` para construir un contexto mas diverso.

### 10. Recomendacion de proveedor para MVP
- Para un MVP interno, `pgvector` es la opcion recomendada.
- Ventajas:
  - facilita despliegue interno.
  - permite combinar metadata y SQL.
  - simplifica operacion si ya existe PostgreSQL en la arquitectura.
- Alternativas validas: Pinecone, Milvus, Qdrant.

### 11. Politica de refresco
- Reindexacion completa inicial.
- Luego, refresco incremental por documento usando `content_hash`.
- Si `docs/chunks.jsonl` cambia, regenerar embeddings solo para chunks nuevos o modificados cuando la herramienta lo permita.

### 12. Calidad de metadata
- Normalizar mayusculas/minusculas si el proveedor distingue comparaciones exactas.
- Evitar caracteres ambiguos en ids internos.
- Mantener `source` legible para uso funcional y UI.
- Conservar `section` aunque este vacia; ayuda a mantener un contrato uniforme.

### 13. Pendientes de definicion
- Convencion final de ids.
- Mecanismo de version fallback cuando la version solicitada no exista.
- Si el retrieval sera solo vectorial o hibrido con keywords.
- Politica de deduplicacion exacta en retrieval.
