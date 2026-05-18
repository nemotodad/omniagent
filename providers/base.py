"""Base Provider -- Abstract base for AI provider integrations"""
import asyncio
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ProviderResponse:
    content: str = ""
    tokens_in: int = 0
    tokens_out: int = 0
    latency_ms: float = 0.0
    model: str = ""
    provider: str = ""
    cost: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


class BaseProvider(ABC):
    def __init__(self, name: str, base_url: str, api_key: str = ""):
        self.name = name
        self.base_url = base_url
        self.api_key = api_key
        self._request_count = 0
        self._error_count = 0
        self._total_tokens = 0

    @abstractmethod
    async def generate(self, prompt: str, system: str = "", max_tokens: int = 2000,
                        temperature: float = 0.7) -> ProviderResponse:
        pass

    @abstractmethod
    async def is_available(self) -> bool:
        pass

    def _calculate_cost(self, tokens_in: int, tokens_out: int,
                         cost_per_1k_in: float, cost_per_1k_out: float) -> float:
        return (tokens_in * cost_per_1k_in + tokens_out * cost_per_1k_out) / 1000

    def get_stats(self) -> Dict[str, Any]:
        return {
            "name": self.name, "requests": self._request_count,
            "errors": self._error_count, "total_tokens": self._total_tokens,
            "error_rate": self._error_count / self._request_count if self._request_count else 0,
        }
