import os


class Settings:
    app_name = "nucleus-assistant-mvp"
    app_env = os.environ.get("NUCLEUS_ASSISTANT_ENV", "development")

    llm_provider = os.environ.get("NUCLEUS_LLM_PROVIDER", "ollama")
    llm_model = os.environ.get("NUCLEUS_LLM_MODEL", "llama3.1:8b")
    ollama_base_url = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")

    vector_backend = os.environ.get("NUCLEUS_VECTOR_BACKEND", "chunks_file")
    chunks_file = os.environ.get("NUCLEUS_CHUNKS_FILE", r"C:\trabajo\extraerAyuda\docs\chunks.jsonl")

    pg_host = os.environ.get("PGHOST", "127.0.0.1")
    pg_port = int(os.environ.get("PGPORT", "5432"))
    pg_db = os.environ.get("PGDATABASE", "nucleus_assistant")
    pg_user = os.environ.get("PGUSER", "postgres")
    pg_password = os.environ.get("PGPASSWORD", "postgres")


settings = Settings()
