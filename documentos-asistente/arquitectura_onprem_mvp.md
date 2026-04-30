## Arquitectura MVP on-prem 100% interno

### 1. Objetivo
- Definir una arquitectura de asistente conversacional RAG que funcione completamente dentro de la infraestructura del cliente, sin dependencia de internet ni de APIs externas.

### 2. Principios de diseno
- Todo el flujo debe ejecutarse on-premise.
- Ningun dato funcional o consulta del usuario sale de la red del cliente.
- El MVP debe poder operar aun en entornos aislados sin acceso a internet.
- La arquitectura debe permitir una primera version simple y luego escalar a despliegues con GPU.

### 3. Componentes del MVP

#### Documentacion fuente
- Carpeta `docs/` con la ayuda funcional versionada.
- Es la base del corpus del asistente.

#### Pipeline de preparacion
- `export_wiki.ps1` para refrescar contenido.
- `chunk_docs.py` o `chunk_docs.ps1` para generar `docs/chunks.jsonl`.
- Proceso local de embeddings para transformar chunks en vectores sin salir a internet.

#### Servicio de embeddings local
- Modelo de embeddings ejecutado dentro del cliente.
- Genera vectores tanto para indexacion como para consultas del usuario.

#### Vector store local
- Motor vectorial desplegado dentro de la red del cliente.
- Guarda vectores, metadata y soporta filtros por `version`, `module`, `process` y `source`.

#### Backend RAG
- API interna tipo `POST /rag/query`.
- Orquesta retrieval, prompt, llamada al LLM local y formato de respuesta.

#### LLM local
- Modelo generativo desplegado on-premise.
- Responde usando solo contexto recuperado del corpus documental.

#### Frontend de chat
- Widget o panel embebido en Nucleus DOC o portal interno.
- Puede comenzar como UI web separada y luego integrarse.

### 4. Flujo funcional
1. Se actualiza la documentacion.
2. Se regeneran chunks.
3. Se generan embeddings locales.
4. Se cargan en el vector store local.
5. El usuario hace una pregunta desde Nucleus o desde el portal.
6. El backend genera embedding de la consulta en forma local.
7. El backend consulta el vector store local con filtros.
8. El backend arma el prompt con la plantilla del asistente.
9. El LLM local genera la respuesta.
10. El frontend muestra respuesta, advertencias y fuentes.

### 5. Topologia minima sugerida

#### Opcion A. Todo en un mismo servidor
- Adecuada para pilotos, demos internas o clientes pequenos.
- Componentes en una misma maquina:
  - backend RAG
  - runtime del LLM local
  - servicio de embeddings
  - vector store

#### Opcion B. Separacion por servicios
- Adecuada para clientes medianos o grandes.
- Componentes distribuidos:
  - servidor de aplicacion para backend y frontend
  - servidor de base/vector store
  - servidor de inferencia local con CPU o GPU

### 6. Modos de despliegue

#### Modo ligero
- CPU only.
- Menor calidad y mayor latencia.
- Apto para pruebas internas o clientes con poca infraestructura.

#### Modo recomendado
- GPU para el LLM local.
- Mejor tiempo de respuesta y mayor calidad conversacional.
- Apto para uso funcional real.

### 7. Restricciones del MVP
- No ejecuta acciones en Nucleus.
- No modifica datos.
- No llama servicios externos.
- No depende de conectividad a internet.

### 8. Ventajas para el negocio
- Compatible con clientes on-premise aislados.
- Mayor control de seguridad y privacidad.
- Menor friccion comercial en entornos regulados o restringidos.
- Base comun para evolucionar luego hacia un asistente ejecutor interno.

### 9. Riesgos a gestionar
- Capacidad de hardware insuficiente en algunos clientes.
- Variacion de calidad segun modelo local elegido.
- Mayor complejidad de despliegue que una API SaaS.
- Necesidad de observabilidad local para soporte.

### 10. Decision de arquitectura
- El MVP del asistente conversacional para Nucleus se redefine como on-premise, 100% interno, con embeddings locales, vector store local y LLM local.
