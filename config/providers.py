"""Provider-specific configuration and model routing rules"""
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class TaskRoutingRule:
    task_type: str
    preferred_providers: List[str]
    min_context_window: int = 4096
    requires_code: bool = False
    requires_reasoning: bool = False

ROUTING_RULES: Dict[str, TaskRoutingRule] = {
    "research": TaskRoutingRule(
        task_type="research",
        preferred_providers=["mimo", "claude", "gemini"],
        min_context_window=8192,
        requires_reasoning=True,
    ),
    "coding": TaskRoutingRule(
        task_type="coding",
        preferred_providers=["claude", "mimo", "deepseek"],
        min_context_window=16384,
        requires_code=True,
    ),
    "review": TaskRoutingRule(
        task_type="review",
        preferred_providers=["mimo", "claude", "openai"],
        min_context_window=8192,
        requires_code=True,
        requires_reasoning=True,
    ),
    "optimization": TaskRoutingRule(
        task_type="optimization",
        preferred_providers=["mimo", "deepseek", "mistral"],
        min_context_window=4096,
        requires_reasoning=True,
    ),
    "monitoring": TaskRoutingRule(
        task_type="monitoring",
        preferred_providers=["mimo", "gemini", "deepseek"],
        min_context_window=4096,
    ),
    "planning": TaskRoutingRule(
        task_type="planning",
        preferred_providers=["claude", "mimo", "openai"],
        min_context_window=16384,
        requires_reasoning=True,
    ),
    "general": TaskRoutingRule(
        task_type="general",
        preferred_providers=["mimo", "deepseek", "gemini"],
        min_context_window=4096,
    ),
}

def get_routing_rule(task_type: str) -> TaskRoutingRule:
    return ROUTING_RULES.get(task_type, ROUTING_RULES["general"])
