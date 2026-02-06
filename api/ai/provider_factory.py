import os

from ai.providers.langchain_openai_provider import LangChainOpenAIProvider


def _get_temperature() -> float:
    raw = os.getenv("OPENAI_TEMPERATURE", "0")
    return float(raw)


def get_ai_provider():
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    if provider == "openai":
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        return LangChainOpenAIProvider(
            model=model,
            temperature=_get_temperature(),
        )
    raise ValueError("Unsupported provider")
