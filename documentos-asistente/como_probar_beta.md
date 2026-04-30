## Como probar la beta del asistente

### Requisitos
- Python disponible en PATH.
- `docs/chunks.jsonl` generado.
- `Ollama` instalado y levantado en la maquina local.
- Modelo local disponible, por ejemplo `llama3.1:8b`.

### Arranque rapido
```powershell
$env:NUCLEUS_ASSISTANT_MODEL = "llama3.1:8b"
powershell -File .\beta-asistente\run_beta.ps1
```

### URL local
- `http://127.0.0.1:8765`

### Flujo recomendado de prueba
1. Hacer una pregunta funcional concreta.
2. Repetir con filtro de `version`.
3. Repetir con filtro de `module`.
4. Revisar si la respuesta cita fuentes coherentes.
5. Anotar consultas donde la respuesta no sea satisfactoria.

### Ejemplos de preguntas
- `Como cerrar una liquidacion?`
- `Que opciones hay para vacaciones en 24.04b?`
- `Donde se configura una variable en NucleusWF?`

### Observaciones
- Esta beta esta pensada para mostrar avance funcional rapido.
- Si la respuesta falla, primero revisar `Ollama`, el modelo configurado y la existencia de `docs/chunks.jsonl`.
