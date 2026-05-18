"""Agent Registry -- Central registry for agent discovery and management"""
import logging
from typing import Dict, List, Optional
from .agent import BaseAgent, AgentCapability

logger = logging.getLogger(__name__)


class AgentRegistry:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._agents = {}
            cls._instance._by_capability = {}
        return cls._instance

    def register(self, agent: BaseAgent) -> None:
        self._agents[agent.id] = agent
        for cap in agent.config.capabilities:
            if cap not in self._by_capability:
                self._by_capability[cap] = []
            self._by_capability[cap].append(agent)
        logger.info(f"Registry: {agent.name} ({agent.id})")

    def unregister(self, agent_id: str) -> None:
        agent = self._agents.pop(agent_id, None)
        if agent:
            for cap in agent.config.capabilities:
                if cap in self._by_capability:
                    self._by_capability[cap] = [a for a in self._by_capability[cap] if a.id != agent_id]

    def get(self, agent_id: str) -> Optional[BaseAgent]:
        return self._agents.get(agent_id)

    def get_by_capability(self, cap: AgentCapability) -> List[BaseAgent]:
        return self._by_capability.get(cap, [])

    def get_all(self) -> List[BaseAgent]:
        return list(self._agents.values())

    def get_stats(self) -> Dict:
        return {
            "total_agents": len(self._agents),
            "capabilities": {cap.value: len(agents) for cap, agents in self._by_capability.items()},
        }
