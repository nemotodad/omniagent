"""Provider Router -- Intelligent multi-provider routing"""
import logging
from typing import Dict, List, Optional
from .base import BaseProvider, ProviderResponse
from .mimo import MiMoProvider
from config.settings import settings
from config.providers import get_routing_rule

logger = logging.getLogger(__name__)


class ProviderRouter:
    def __init__(self):
        self._providers: Dict[str, BaseProvider] = {}
        self._fallback_order = ["mimo", "deepseek", "gemini", "mistral"]

    def register_provider(self, provider: BaseProvider) -> None:
        self._providers[provider.name] = provider

    def get_provider(self, name: str) -> Optional[BaseProvider]:
        return self._providers.get(name)

    async def route(self, prompt: str, task_type: str = "general",
                     preferred_provider: str = None, **kwargs) -> ProviderResponse:
        if preferred_provider and preferred_provider in self._providers:
            provider = self._providers[preferred_provider]
            if await provider.is_available():
                return await provider.generate(prompt, **kwargs)

        rule = get_routing_rule(task_type)
        for provider_name in rule.preferred_providers:
            provider = self._providers.get(provider_name)
            if provider and await provider.is_available():
                return await provider.generate(prompt, **kwargs)

        for name in self._fallback_order:
            provider = self._providers.get(name)
            if provider and await provider.is_available():
                return await provider.generate(prompt, **kwargs)

        return ProviderResponse(error="No providers available")

    def get_stats(self) -> Dict:
        return {name: p.get_stats() for name, p in self._providers.items()}
