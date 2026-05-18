"""OmniAgent Configuration Management"""
import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass
class ProviderConfig:
    name: str
    api_key: str = ""
    base_url: str = ""
    model: str = ""
    max_tokens: int = 4096
    cost_per_1k_input: float = 0.0
    cost_per_1k_output: float = 0.0
    rate_limit_rpm: int = 60
    enabled: bool = True

@dataclass
class Settings:
    app_name: str = "OmniAgent"
    version: str = "1.0.0"
    host: str = "0.0.0.0"
    port: int = 8080
    debug: bool = False
    secret_key: str = os.getenv("OMNI_SECRET_KEY", "omniagent-secret-key-change-me")
    database_url: str = "sqlite+aiosqlite:///omniagent.db"
    chroma_persist_dir: str = "./chroma_db"
    embedding_model: str = "all-MiniLM-L6-v2"
    max_concurrent_tasks: int = 50
    task_timeout: int = 300
    log_level: str = "INFO"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440
    rate_limit_per_minute: int = 100
    providers: Dict[str, ProviderConfig] = field(default_factory=dict)

    def __post_init__(self):
        self.providers = {
            "mimo": ProviderConfig(
                name="Xiaomi MiMo",
                base_url="https://api.mimo.xiaomi.com/v1",
                model="mimo-v2.5-pro",
                cost_per_1k_input=0.0002,
                cost_per_1k_output=0.0006,
                rate_limit_rpm=120,
            ),
            "claude": ProviderConfig(
                name="Anthropic Claude",
                base_url="https://api.anthropic.com/v1",
                model="claude-sonnet-4-20250514",
                cost_per_1k_input=0.003,
                cost_per_1k_output=0.015,
                rate_limit_rpm=60,
            ),
            "openai": ProviderConfig(
                name="OpenAI GPT",
                base_url="https://api.openai.com/v1",
                model="gpt-4o",
                cost_per_1k_input=0.005,
                cost_per_1k_output=0.015,
                rate_limit_rpm=60,
            ),
            "deepseek": ProviderConfig(
                name="DeepSeek",
                base_url="https://api.deepseek.com/v1",
                model="deepseek-chat",
                cost_per_1k_input=0.00014,
                cost_per_1k_output=0.00028,
                rate_limit_rpm=60,
            ),
            "gemini": ProviderConfig(
                name="Google Gemini",
                base_url="https://generativelanguage.googleapis.com/v1",
                model="gemini-2.0-flash",
                cost_per_1k_input=0.0001,
                cost_per_1k_output=0.0004,
                rate_limit_rpm=60,
            ),
            "mistral": ProviderConfig(
                name="Mistral AI",
                base_url="https://api.mistral.ai/v1",
                model="mistral-large-latest",
                cost_per_1k_input=0.002,
                cost_per_1k_output=0.006,
                rate_limit_rpm=60,
            ),
        }

    def get_provider(self, name: str) -> Optional[ProviderConfig]:
        return self.providers.get(name)

    def get_cheapest_provider(self, task_type: str = "general") -> ProviderConfig:
        sorted_providers = sorted(
            [p for p in self.providers.values() if p.enabled],
            key=lambda p: p.cost_per_1k_input + p.cost_per_1k_output,
        )
        return sorted_providers[0] if sorted_providers else self.providers["mimo"]

settings = Settings()
