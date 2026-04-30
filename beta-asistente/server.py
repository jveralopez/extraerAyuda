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


def load_template() -> str:
    if TEMPLATE_FILE.exists():
        return TEMPLATE_FILE.read_text(encoding="utf-8")
    return ""


RESPONSE_TEMPLATE = load_template()
TOKEN_RE = re.compile(r"[^\w]+", re.UNICODE)
CHUNKS = []


def tokenize(text: str) -> list[str]:
    return [token for token in TOKEN_RE.split(text.lower()) if len(token) > 2]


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
    tokens = tokenize(question)
    if not tokens:
        return []

    results = []
    for chunk in CHUNKS:
        if version and chunk.get("version") != version:
            continue
        if module and not chunk.get("module", "").startswith(module):
            continue
        score = score_chunk(chunk, tokens)
        if score <= 0:
            continue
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
    for idx, chunk in enumerate(chunks, start=1):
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
    return "\n".join(lines)


def build_messages(question: str, chunks: list[dict], history: list[dict]) -> list[dict]:
    system_prompt = (
        "Eres un asistente funcional interno para usuarios de Nucleus. "
        "Responde siempre en espanol, con pasos claros y breves. "
        "Usa solo la informacion presente en el contexto recuperado. "
        "Si no hay evidencia suficiente, dilo explicitamente. "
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

    payload = json.dumps(
        {
            "model": MODEL,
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
            self._send_json({"ok": True, "chunks_loaded": len(CHUNKS), "model": MODEL, "ollama": OLLAMA_BASE_URL})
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
        top_k = int(payload.get("topK", 5) or 5)
        history = payload.get("history") or []

        if len(question) < 5:
            self._send_json({"error": "La pregunta debe tener al menos 5 caracteres."}, status=400)
            return

        try:
            chunks = search_chunks(question=question, version=version, module=module, top_k=max(1, min(top_k, 8)))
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

            answer = call_local_llm(build_messages(question=question, chunks=chunks, history=history))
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
            self._send_json({"error": str(exc)}, status=500)


def main() -> None:
    global CHUNKS
    CHUNKS = load_chunks()
    server = ThreadingHTTPServer((HOST, PORT), BetaAssistantHandler)
    print(f"Beta del asistente disponible en http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
