import json
import os
import re
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CHUNKS_FILE = ROOT / "docs" / "chunks.jsonl"
TEMPLATE_FILE = ROOT / "documentos-asistente" / "rag_response_template.md"
STATIC_FILE = Path(__file__).resolve().parent / "static" / "index.html"
HOST = "127.0.0.1"
PORT = 8765
MODEL = os.environ.get("NUCLEUS_ASSISTANT_MODEL", "llama3.1:8b")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
BACKEND_BASE_URL = os.environ.get("NUCLEUS_BACKEND_URL", "http://127.0.0.1:8000")


def list_ollama_models() -> list[str]:
    request = urllib.request.Request(f"{OLLAMA_BASE_URL}/api/tags", method="GET")
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
            return [item.get("name", "") for item in data.get("models", []) if item.get("name")]
    except Exception:  # noqa: BLE001
        return []


def resolve_model() -> str:
    available_models = list_ollama_models()
    if MODEL in available_models:
        return MODEL
    for preferred in ["minimax-m2.5:cloud", "llama3.2:latest", "llama3.1:8b", "deepseek-coder:6.7b"]:
        if preferred in available_models:
            return preferred
    return MODEL


def load_template() -> str:
    if TEMPLATE_FILE.exists():
        return TEMPLATE_FILE.read_text(encoding="utf-8")
    return ""


RESPONSE_TEMPLATE = load_template()
TOKEN_RE = re.compile(r"[^\w]+", re.UNICODE)
VERSION_RE = re.compile(r"\b(?:version|versi[oó]n|v)\s*[:\-]?\s*(\d{2}(?:\.\d{2}[a-z]?)?)\b", re.IGNORECASE)
CHUNKS = []


def tokenize(text: str) -> list[str]:
    return [token for token in TOKEN_RE.split(text.lower()) if len(token) > 2]


def infer_version(question: str, version: str = "") -> str:
    cleaned_version = version.strip()
    if cleaned_version:
        return cleaned_version

    match = VERSION_RE.search(question)
    if match:
        return match.group(1).strip()
    return ""


def version_matches(chunk_version: str, requested_version: str) -> bool:
    if not requested_version:
        return True

    normalized_chunk = chunk_version.strip().lower()
    normalized_requested = requested_version.strip().lower()

    if normalized_chunk == normalized_requested:
        return True

    if normalized_requested.isdigit() and normalized_chunk.startswith(f"{normalized_requested}."):
        return True

    return normalized_chunk.startswith(normalized_requested)


def version_rank(version_text: str) -> int:
    match = re.match(r"^(\d{2})\.(\d{2})([a-z]?)$", version_text.strip().lower())
    if not match:
        return 0
    major = int(match.group(1))
    minor = int(match.group(2))
    suffix = match.group(3)
    family_priority = {
        23: 3000,
        21: 2000,
        19: 1000,
        24: 300,
        22: 200,
        20: 100,
    }.get(major, 50)
    suffix_score = ord(suffix) - 96 if suffix else 0
    return family_priority + minor * 10 + suffix_score


def canonical_name(chunk: dict) -> str:
    return Path(str(chunk.get("source", "")).replace("\\", "/")).name.lower()


def is_index_chunk(chunk: dict) -> bool:
    return canonical_name(chunk).endswith("indice.md")


def detect_ambiguity(question: str, chunks: list[dict]) -> list[dict]:
    q = question.lower()
    manual_novedades_query = "carga manual" in q and ("novedad" in q or "novedades" in q)
    liquidacion_consulta_query = "liquidacion" in q and any(token in q for token in ("consultar", "ver", "donde", "dónde", "mostrar"))
    recibo_legajo_query = "recibo" in q and "legajo" in q
    egreso_legajo_query = "egresar" in q and "legajo" in q
    if len(chunks) < 2:
        return []

    if liquidacion_consulta_query:
        return []

    if recibo_legajo_query:
        return []

    if egreso_legajo_query:
        return []

    if manual_novedades_query:
        manual_candidates = []
        seen_names = set()
        for chunk in chunks:
            name = canonical_name(chunk)
            if name in seen_names:
                continue
            seen_names.add(name)
            manual_candidates.append(chunk)
            if len(manual_candidates) >= 3:
                break
        return manual_candidates if len(manual_candidates) >= 2 else []

    top_score = float(chunks[0].get("score", 0))
    threshold = max(20.0, top_score * 0.15)
    candidates = []
    seen = set()
    for chunk in chunks:
        name = canonical_name(chunk)
        if name in seen:
            continue
        seen.add(name)
        if float(chunk.get("score", 0)) < top_score - threshold:
            break
        candidates.append(chunk)
        if len(candidates) >= 3:
            break

    if len(candidates) < 2:
        return []

    first, second = candidates[0], candidates[1]
    if canonical_name(first) == canonical_name(second):
        return []

    if is_index_chunk(first) and not is_index_chunk(second):
        return candidates

    if float(first.get("score", 0)) - float(second.get("score", 0)) <= threshold:
        return candidates

    return []


def apply_selected_choice(chunks: list[dict], selected_choice: dict | None) -> list[dict]:
    if not selected_choice:
        return chunks

    selected_source = str(selected_choice.get("source", "")).strip().lower()
    if not selected_source:
        return chunks

    matched = [chunk for chunk in chunks if str(chunk.get("source", "")).strip().lower() == selected_source]
    return matched or chunks


def clarify_ambiguity(question: str, candidates: list[dict]) -> str:
    options = []
    for idx, chunk in enumerate(candidates[:3], start=1):
        title = str(chunk.get("section", "")).strip() or str(chunk.get("process", "")).strip()
        module = str(chunk.get("module", "")).strip()
        version = str(chunk.get("version", "")).strip()
        options.append(f"{idx}. {title} ({module} {version})")
    return (
        f"Tu consulta \"{question}\" es ambigua. \n"
        f"¿Te referís a alguna de estas opciones?\n" + "\n".join(options) +
        "\nDecime el número o el nombre exacto y te doy los pasos correctos."
    )


def unique_versions(chunks: list[dict]) -> list[str]:
    versions = []
    seen = set()
    for chunk in chunks:
        version = str(chunk.get("version", "")).strip()
        if version and version not in seen:
            seen.add(version)
            versions.append(version)
    return sorted(versions, reverse=True)


def unique_sources(chunks: list[dict]) -> list[str]:
    sources = []
    seen = set()
    for chunk in chunks:
        source = str(chunk.get("source", "")).strip()
        if source and source not in seen:
            seen.add(source)
            sources.append(source)
    return sources


def append_verified_references(answer: str, chunks: list[dict]) -> str:
    versions = unique_versions(chunks)
    sources = unique_sources(chunks)
    if not versions and not sources:
        return answer

    ref_lines = ["**Referencias verificadas:**"]
    if versions:
        ref_lines.append(f"- Versiones recuperadas: {', '.join(versions)}")
    for source in sources:
        ref_lines.append(f"- Fuente: {source}")
    return f"{answer.rstrip()}\n\n" + "\n".join(ref_lines)


def build_fallback_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return "No encontre contexto documental suficiente para responder con precision."

    top = chunks[0]
    process = str(top.get("process", "")).strip() or "Proceso"
    version = str(top.get("version", "")).strip()
    title = str(top.get("section", "")).strip() or question.strip()
    lines = [f"## Proceso: {title} ({version})" if version else f"## Proceso: {title}", ""]

    sections_seen = set()
    for chunk in chunks[:4]:
        section = str(chunk.get("section", "")).strip()
        text = str(chunk.get("text", "")).strip()
        key = (section, text)
        if key in sections_seen:
            continue
        sections_seen.add(key)
        if section:
            lines.append(f"### {section}")
        if text:
            lines.append(text)
            lines.append("")

    if not any(line.strip() for line in lines[2:]):
        lines.extend([f"- Fuente principal: {process}", "- No pude extraer pasos detallados del contexto."])

    return "\n".join(lines).strip()


def load_chunks() -> list[dict]:
    items = []
    if not CHUNKS_FILE.exists():
        raise FileNotFoundError(f"No encuentro {CHUNKS_FILE}. Ejecuta chunk_docs.py o chunk_docs.ps1 primero.")

    with CHUNKS_FILE.open("r", encoding="utf-8-sig") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            item["_text_lower"] = item.get("text", "").lower()
            items.append(item)
    return items


def score_chunk(chunk: dict, tokens: list[str]) -> int:
    score = 0
    for token in tokens:
        score += chunk["_text_lower"].count(token)
        score += chunk.get("process", "").lower().count(token) * 3
        score += chunk.get("section", "").lower().count(token) * 2
    return score


def search_chunks(question: str, version: str = "", module: str = "", top_k: int = 5) -> list[dict]:
    requested_version = infer_version(question, version)
    tokens = tokenize(question)
    if not tokens:
        return []

    q = question.lower()
    q_tokens = set(tokenize(q))
    legajo_creation_query = "legajo" in q and (any(token in q_tokens for token in ("crear", "nuevo", "alta", "generar", "ingresar")) or "dar de alta" in q)
    legajo_modify_query = "legajo" in q and any(token in q_tokens for token in ("modificar", "consultar", "editar"))
    legajo_reingreso_query = "legajo" in q and (any(token in q_tokens for token in ("reingresar", "reingreso")) or "volver a activar" in q)
    legajo_activate_query = "legajo" in q and ("activar" in q_tokens or "egreso por error" in q)
    legajo_egreso_query = "legajo" in q and (any(token in q_tokens for token in ("egresar", "baja")) or "dar de baja" in q)
    legajo_fecha_query = "legajo" in q and ("fecha de ingreso" in q or "cambiar fecha" in q or "recalcular trayectoria" in q)
    close_liquidation_query = ("liquidacion" in q or "liquidación" in q) and any(token in q_tokens for token in ("cerrar", "cierre", "cerrada", "cerrado"))
    manual_novedades_query = "novedad" in q or "novedades" in q
    training_dictado_query = "dictado" in q or "inscrip" in q
    liquidacion_alta_query = "liquidacion" in q and any(token in q_tokens for token in ("alta", "crear", "abrir", "generar"))
    liquidacion_procesar_query = "liquidacion" in q and any(token in q_tokens for token in ("procesar", "ejecutar"))
    liquidacion_reabrir_query = "liquidacion" in q and any(token in q_tokens for token in ("reabrir",))
    liquidacion_vacaciones_query = "vacacion" in q and "liquidacion" in q
    ccosto_query = "centro de costo" in q or "centro de costos" in q or "ccosto" in q
    visita_query = "visita" in q and any(token in q_tokens for token in ("cargar", "alta", "crear", "registrar"))
    tercero_dictado_query = "tercero" in q or "terceros" in q
    liquidacion_consulta_query = "liquidacion" in q and any(token in q_tokens for token in ("consultar", "ver", "donde", "dónde", "mostrar"))
    recibo_legajo_query = "recibo" in q and "legajo" in q

    results = []
    for chunk in CHUNKS:
        if not version_matches(str(chunk.get("version", "")), requested_version):
            continue
        if module and not chunk.get("module", "").startswith(module):
            continue
        score = score_chunk(chunk, tokens)
        source = str(chunk.get("source", "")).lower()
        section = str(chunk.get("section", "")).lower()
        text = str(chunk.get("text", "")).lower()
        if legajo_creation_query and "docpap_altalegajo" in source:
            score += 70
            if section == "pasos":
                score += 300
            if "cuándo usarlo" in section or "cuando usarlo" in section:
                score += 180
            if "datos" in section:
                score += 150
        if legajo_creation_query and ("docpap_altalegajo" in source or "alta de legajo" in section or "alta de nuevo legajo" in text):
            score += 120
        if legajo_creation_query and ("docpap_altanuevoempleado" in source or "nuevo empleado" in text or "ingreso de empleado" in text):
            score += 90
        if legajo_creation_query and source.endswith("indice.md"):
            score -= 40
        if legajo_creation_query and any(term in source for term in ("valorizarlegajos", "crearliquidvaciones", "liquidacion", "presupuesto")):
            score -= 30
        if legajo_modify_query:
            if "docpap_modificarlegajo" in source:
                score += 220
                if section == "pasos":
                    score += 150
            if "docpap_cambiarfechaingreso" in source:
                score += 50
        if legajo_reingreso_query:
            if "docpap_reingresolegajo" in source:
                score += 260
                if section == "pasos":
                    score += 180
                if section == "validaciones":
                    score += 80
            if "docpap_activarlegajo" in source and not legajo_activate_query:
                score += 210
                if section == "pasos":
                    score += 120
                if section == "validaciones":
                    score += 60
        if legajo_activate_query:
            if "docpap_activarlegajo" in source:
                score += 320
                if section == "pasos":
                    score += 180
                if section == "validaciones":
                    score += 80
        if legajo_egreso_query:
            if "egresarlegajo" in source or "docpap_egresolegajo" in source:
                score += 260
                if section == "pasos":
                    score += 180
        if legajo_fecha_query:
            if "docpap_cambiarfechaingreso" in source:
                score += 260
                if section == "pasos":
                    score += 180
                if section == "validaciones":
                    score += 80
        if close_liquidation_query:
            if "cerrarliquidacion" in source or "cierreliquidacion" in source:
                score += 280
                if section == "pasos":
                    score += 220
                if section in ("¿cómo cerrar una liquidación?", "como cerrar una liquidacion?", "cierre liquidacion"):
                    score += 120
            if source.endswith("indice.md"):
                score -= 60
        if liquidacion_alta_query:
            if "altaliquidacion" in source:
                score += 260
                if section == "pasos":
                    score += 180
            if source.endswith("indice.md"):
                score -= 50
        if liquidacion_procesar_query:
            if "procesarliquidacion" in source:
                score += 260
                if section == "pasos":
                    score += 180
            if source.endswith("indice.md"):
                score -= 50
        if liquidacion_reabrir_query:
            if "liquidacionreap" in source:
                score += 260
                if section == "pasos":
                    score += 180
            if source.endswith("indice.md"):
                score -= 50
        if liquidacion_vacaciones_query:
            if "liquidacionporvacaciones" in source:
                score += 280
                if section == "pasos":
                    score += 180
            if source.endswith("indice.md"):
                score -= 50
        if liquidacion_consulta_query:
            if "administrarlegajos" in source:
                score += 620
                if section == "pasos":
                    score += 200
                if section in ("ver recibo", "ver legajo"):
                    score += 120
            if any(term in source for term in ("indice.md", "cerrarliquidacion", "procesarliquidacion", "altaliquidacion", "liquidacionreap")):
                score -= 200
        if recibo_legajo_query:
            if "administrarlegajos" in source:
                score += 700
                if section == "pasos":
                    score += 180
                if section in ("ver recibo", "ver legajo"):
                    score += 220
            if any(term in source for term in ("indice.md", "cerrarliquidacion", "procesarliquidacion", "altaliquidacion", "liquidacionreap")):
                score -= 250
        if manual_novedades_query:
            if "cargarmanualnov" in source or "cargarmanualvarnovedad" in source:
                score += 220
                if section == "pasos":
                    score += 140
            if "cargarnovedadlegajo" in source:
                score += 180
                if section == "pasos":
                    score += 120
            if "visitas/indice.md" in source:
                score -= 80
        if training_dictado_query:
            if "inscripciondictado" in source:
                score += 240
                if section == "pasos":
                    score += 160
            if "inscribirterceros" in source:
                score += 200
                if section == "pasos":
                    score += 140
            if any(term in source for term in ("valorizarlegajos", "presupuesto", "liquidacion")):
                score -= 60
        if ccosto_query:
            if "docpap_cambiarcc" in source:
                score += 260
                if section == "pasos":
                    score += 180
            if any(term in source for term in ("migcentroscostoslegajos", "migr", "indice")):
                score -= 40
        if visita_query:
            if "administrarvisitas" in source:
                score += 260
                if section == "pasos":
                    score += 180
            if "listadovisitas" in source:
                score -= 80
        if tercero_dictado_query:
            if "inscribirterceros" in source:
                score += 300
                if section == "pasos":
                    score += 180
            if "inscripciondictado" in source:
                score += 120
        if score <= 0:
            continue
        if not requested_version:
            score += version_rank(str(chunk.get("version", ""))) // 10
        enriched = dict(chunk)
        enriched["score"] = score
        results.append(enriched)

    results.sort(key=lambda item: item["score"], reverse=True)

    unique = []
    seen = set()
    for item in results:
        key = (item.get("source"), item.get("section"), item.get("chunk_index"))
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
        if len(unique) >= top_k:
            break
    return unique


def build_context(chunks: list[dict]) -> str:
    lines = []
    versions = []
    seen_versions = set()
    for idx, chunk in enumerate(chunks, start=1):
        version = str(chunk.get("version", "")).strip()
        if version and version not in seen_versions:
            seen_versions.add(version)
            versions.append(version)
        lines.append(
            (
                f"{idx}. Proceso: {chunk.get('process', '')} | "
                f"Version: {chunk.get('version', '')} | "
                f"Seccion: {chunk.get('section', '')}\n"
                f"Modulo: {chunk.get('module', '')}\n"
                f"Fuente: {chunk.get('source', '')}\n"
                f"Texto: {chunk.get('text', '')}\n"
            )
        )
    if versions:
        ordered_versions = sorted(versions, key=version_rank, reverse=True)
        lines.insert(0, f"Versiones recuperadas: {', '.join(ordered_versions)}")
    return "\n".join(lines)


def build_messages(question: str, chunks: list[dict], history: list[dict]) -> list[dict]:
    system_prompt = (
        "Eres un asistente funcional interno para usuarios de Nucleus. "
        "Responde siempre en espanol, con pasos claros y breves. "
        "Usa solo la informacion presente en el contexto recuperado. "
        "Si el contexto contiene una seccion de Pasos o un proceso basico claramente identificado, responde esos pasos directamente. "
        "No digas que falta informacion si los pasos estan en el contexto. "
        "Si realmente no hay pasos ni evidencia accionable, dilo explicitamente. "
        "En la seccion Referencias, cita todas las versiones recuperadas por el contexto; no omitas versiones 21.x o 23.x si estan presentes. "
        "Ordena las referencias por prioridad 23.x, 21.x, 19.x, 20.x y luego 24.x. "
        "Debes citar la fuente al final.\n\n"
        "Plantilla esperada:\n"
        f"{RESPONSE_TEMPLATE}"
    )
    trimmed_history = history[-4:] if history else []
    context = build_context(chunks)
    user_prompt = f"Pregunta: {question}\n\nContexto disponible:\n{context}"
    return [{"role": "system", "content": system_prompt}, *trimmed_history, {"role": "user", "content": user_prompt}]


def call_local_llm(messages: list[dict]) -> str:
    if not OLLAMA_BASE_URL:
        raise RuntimeError("Define OLLAMA_BASE_URL antes de levantar la beta.")

    resolved_model = resolve_model()

    payload = json.dumps(
        {
            "model": resolved_model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.2},
        }
    ).encode("utf-8")

    request = urllib.request.Request(
        f"{OLLAMA_BASE_URL}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data["message"]["content"]
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Error al invocar Ollama: {exc.code} {detail}") from exc


def proxy_query_to_backend(payload: dict) -> dict | None:
    request = urllib.request.Request(
        f"{BACKEND_BASE_URL}/rag/query",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception:  # noqa: BLE001
        return None


class BetaAssistantHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, body: str, status: int = 200) -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path in {"/", "/index.html"}:
            self._send_html(STATIC_FILE.read_text(encoding="utf-8"))
            return
        if self.path == "/health":
            self._send_json({"ok": True, "chunks_loaded": len(CHUNKS), "model": resolve_model(), "ollama": OLLAMA_BASE_URL})
            return
        self._send_json({"error": "Not found"}, status=404)

    def do_POST(self) -> None:
        if self.path != "/rag/query":
            self._send_json({"error": "Not found"}, status=404)
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length)
        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json({"error": "JSON invalido"}, status=400)
            return

        question = str(payload.get("question", "")).strip()
        version = str(payload.get("version", "")).strip()
        module = str(payload.get("module", "")).strip()
        selected_choice = payload.get("selectedChoice") or {}
        selected_source = str(selected_choice.get("source", "")).strip()
        selected_version = str(selected_choice.get("version", "")).strip() or version
        selected_module = str(selected_choice.get("module", "")).strip() or module
        top_k = int(payload.get("topK", 12) or 12)
        history = payload.get("history") or []

        backend_response = proxy_query_to_backend(payload)
        if backend_response:
            self._send_json(backend_response)
            return

        if len(question) < 5:
            self._send_json({"error": "La pregunta debe tener al menos 5 caracteres."}, status=400)
            return

        chunks = []
        try:
            chunks = search_chunks(question=question, version=selected_version, module=selected_module, top_k=max(1, min(top_k, 12)))
            chunks = apply_selected_choice(chunks, selected_choice)
            if not chunks:
                self._send_json(
                    {
                        "answer": "No encontre contexto documental suficiente para responder con precision.",
                        "sources": [],
                        "used_chunks": 0,
                        "warnings": ["sin_resultados_relevantes"],
                    }
                )
                return

            ambiguous_candidates = [] if selected_source else detect_ambiguity(question, chunks)
            if not selected_source and not ambiguous_candidates and "carga manual" in question.lower() and ("novedad" in question.lower() or "novedades" in question.lower()):
                ambiguity_chunks = search_chunks(question=question, version=selected_version, module=selected_module, top_k=max(top_k, 25))
                ambiguity_chunks = apply_selected_choice(ambiguity_chunks, selected_choice)
                ambiguous_candidates = detect_ambiguity(question, ambiguity_chunks)
            if ambiguous_candidates:
                sources = [
                    {
                        "path": chunk.get("source", ""),
                        "version": chunk.get("version", ""),
                        "module": chunk.get("module", ""),
                        "process": chunk.get("process", ""),
                        "section": chunk.get("section", ""),
                        "score": chunk.get("score", 0),
                    }
                    for chunk in ambiguous_candidates
                ]
                self._send_json(
                    {
                        "answer": clarify_ambiguity(question, ambiguous_candidates),
                        "sources": sources,
                        "used_chunks": len(ambiguous_candidates),
                        "warnings": ["consulta_ambigua"],
                    }
                )
                return

            answer = call_local_llm(build_messages(question=question, chunks=chunks, history=history))
            answer = append_verified_references(answer, chunks)
            sources = [
                {
                    "path": chunk.get("source", ""),
                    "version": chunk.get("version", ""),
                    "module": chunk.get("module", ""),
                    "process": chunk.get("process", ""),
                    "section": chunk.get("section", ""),
                    "score": chunk.get("score", 0),
                }
                for chunk in chunks
            ]
            self._send_json(
                {
                    "answer": answer,
                    "sources": sources,
                    "used_chunks": len(chunks),
                    "warnings": [],
                }
            )
        except Exception as exc:  # noqa: BLE001
            answer = build_fallback_answer(question, chunks)
            sources = [
                {
                    "path": chunk.get("source", ""),
                    "version": chunk.get("version", ""),
                    "module": chunk.get("module", ""),
                    "process": chunk.get("process", ""),
                    "section": chunk.get("section", ""),
                    "score": chunk.get("score", 0),
                }
                for chunk in chunks
            ]
            self._send_json(
                {
                    "answer": append_verified_references(answer, chunks),
                    "sources": sources,
                    "used_chunks": len(chunks),
                    "warnings": ["llm_unavailable"],
                },
                status=200,
            )


def main() -> None:
    global CHUNKS
    CHUNKS = load_chunks()
    server = ThreadingHTTPServer((HOST, PORT), BetaAssistantHandler)
    print(f"Beta del asistente disponible en http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
