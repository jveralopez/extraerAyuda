import json
import urllib.error
import urllib.request

from app.config import settings


class OllamaLLM:
    def generate(self, messages: list[dict]) -> str:
        payload = json.dumps(
            {
                "model": settings.llm_model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": 0.2},
            }
        ).encode("utf-8")

        request = urllib.request.Request(
            f"{settings.ollama_base_url}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                data = json.loads(response.read().decode("utf-8"))
                return data["message"]["content"]
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Error al invocar Ollama: {exc.code} {detail}") from exc
