import json
import os
import urllib.error
import urllib.request


def _list_ollama_models(base_url: str) -> list[str]:
    request = urllib.request.Request(f"{base_url}/api/tags", method="GET")
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
            return [item.get("name", "") for item in data.get("models", []) if item.get("name")]
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError):
        return []


def _resolve_ollama_model(requested_model: str, base_url: str) -> str:
    available_models = _list_ollama_models(base_url)
    if requested_model in available_models:
        return requested_model
    preferred_models = ["minimax-m2.5:cloud", "llama3.2:latest", "llama3.1:8b", "deepseek-coder:6.7b"]
    for model_name in preferred_models:
        if model_name in available_models:
            return model_name
    if available_models:
        return available_models[0]
    return requested_model


class Settings:
    app_name = "nucleus-assistant-mvp"
    app_env = os.environ.get("NUCLEUS_ASSISTANT_ENV", "development")

    llm_provider = os.environ.get("NUCLEUS_LLM_PROVIDER", "ollama")
    ollama_base_url = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    llm_model = _resolve_ollama_model(
        os.environ.get("NUCLEUS_LLM_MODEL", "llama3.1:8b"),
        ollama_base_url,
    )

    vector_backend = os.environ.get("NUCLEUS_VECTOR_BACKEND", "chunks_file")
    chunks_file = os.environ.get("NUCLEUS_CHUNKS_FILE", r"C:\proyectos\extraerAyuda\docs\chunks.jsonl")

    pg_host = os.environ.get("PGHOST", "127.0.0.1")
    pg_port = int(os.environ.get("PGPORT", "5432"))
    pg_db = os.environ.get("PGDATABASE", "nucleus_assistant")
    pg_user = os.environ.get("PGUSER", "postgres")
    pg_password = os.environ.get("PGPASSWORD", "postgres")


settings = Settings()
