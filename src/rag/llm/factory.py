from django.conf import settings

from src.core.exceptions import LLMProviderNotConfiguredError
from src.core.interfaces import BaseLLMProvider


def get_llm_provider() -> BaseLLMProvider:
    provider_name = settings.LLM_PROVIDER

    if provider_name == "openai":
        from src.rag.llm.providers.openai import OpenAIProvider

        return OpenAIProvider()

    if provider_name == "anthropic":
        from src.rag.llm.providers.anthropic import AnthropicProvider

        return AnthropicProvider()

    if provider_name == "ollama":
        from src.rag.llm.providers.ollama import OllamaProvider

        return OllamaProvider()

    if provider_name == "deepseek":
        from src.rag.llm.providers.deepseek import DeepSeekProvider

        return DeepSeekProvider()

    if provider_name == "mock":
        from src.rag.llm.providers.mock import MockLLMProvider

        return MockLLMProvider()

    raise LLMProviderNotConfiguredError(
        f"Unknown LLM provider: {provider_name}. "
        "Supported: openai, anthropic, ollama, deepseek, mock"
    )
