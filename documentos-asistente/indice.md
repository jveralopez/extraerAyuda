## Indice de documentacion del asistente

Esta carpeta agrupa la documentacion funcional y tecnica del asistente conversacional sobre Nucleus, separada de la documentacion fuente usada por el RAG en `docs/`.

### Documentos principales
- `documentos-asistente/mvp_asistente_rag.md`: definicion del MVP, alcance, arquitectura, API inicial y backlog.
- `documentos-asistente/rag_integration_plan.md`: vision end-to-end de integracion del RAG en Nucleus DOC o portal.
- `documentos-asistente/rag_response_template.md`: formato de respuesta esperado para el asistente.
- `documentos-asistente/backend_rag_query.md`: especificacion tecnica del endpoint `POST /rag/query`.
- `documentos-asistente/vector_store_y_metadata.md`: contrato tecnico del indice vectorial y de los metadatos.
- `documentos-asistente/arquitectura_onprem_mvp.md`: arquitectura objetivo para despliegues 100% internos.
- `documentos-asistente/stack_onprem_recomendado.md`: stack tecnico sugerido para clientes on-prem.
- `documentos-asistente/decision_prototipo_onprem.md`: decision tecnica cerrada del primer prototipo local.
- `documentos-asistente/beta_1_minima.md`: definicion de la beta inicial visible del asistente.
- `documentos-asistente/como_probar_beta.md`: pasos de arranque y validacion de la demo local.

### Orden recomendado de lectura
1. `documentos-asistente/mvp_asistente_rag.md`
2. `documentos-asistente/rag_integration_plan.md`
3. `documentos-asistente/rag_response_template.md`
4. `documentos-asistente/backend_rag_query.md`
5. `documentos-asistente/vector_store_y_metadata.md`
6. `documentos-asistente/arquitectura_onprem_mvp.md`
7. `documentos-asistente/stack_onprem_recomendado.md`
8. `documentos-asistente/decision_prototipo_onprem.md`
9. `documentos-asistente/beta_1_minima.md`
10. `documentos-asistente/como_probar_beta.md`

### Limites de esta carpeta
- No contiene la base documental funcional de Nucleus.
- No reemplaza `docs/`, que sigue siendo la fuente del pipeline RAG.
- No define aun comportamiento ejecutor; esta carpeta cubre solo el asistente conversacional MVP.
