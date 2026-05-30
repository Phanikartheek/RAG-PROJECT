from typing import Protocol

from app.core.config import get_settings


class LLMClient(Protocol):
    async def generate(self, prompt: str, model: str | None = None, system: str | None = None) -> str:
        ...


class OllamaClient:
    def __init__(self, base_url: str | None = None, default_model: str | None = None) -> None:
        settings = get_settings()
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.default_model = default_model or settings.ollama_model

    async def generate(self, prompt: str, model: str | None = None, system: str | None = None) -> str:
        payload = {
            "model": model or self.default_model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.2},
        }
        if system:
            payload["system"] = system

        try:
            import httpx

            async with httpx.AsyncClient(timeout=120) as client:
                response = await client.post(f"{self.base_url}/api/generate", json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "").strip()
        except Exception as exc:
            return (
                "Local LLM unavailable. Start Ollama and pull the configured model. "
                f"Fallback reason: {exc}"
            )


class DeterministicLLM:
    async def generate(self, prompt: str, model: str | None = None, system: str | None = None) -> str:
        focus = prompt.strip().splitlines()[0][:160] if prompt.strip() else "No prompt supplied"
        return f"Deterministic local response for: {focus}"
