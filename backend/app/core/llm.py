from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel
from langchain_ollama import ChatOllama

from app.core.config import settings


def get_llm(
    model: str | None = None, temperature: float | None = None
) -> BaseChatModel:
    model = model or settings.LLM_MODEL
    temperature = settings.LLM_TEMPERATURE if temperature is None else temperature

    if settings.LLM_PROVIDER == "ollama":
        return ChatOllama(
            model=model, 
            temperature=temperature, 
            base_url=settings.OLLAMA_BASE_URL
        )

    elif settings.LLM_PROVIDER == "anthropic":
        return ChatAnthropic(
            model=model,
            temperature=temperature,
            api_key=settings.ANTHROPIC_API_KEY,
            max_tokens=2048,
        )

    else:
        raise ValueError(f"Provider {settings.LLM_PROVIDER} not supported")
