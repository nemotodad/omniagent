"""WebSocket Manager -- Real-time updates for dashboard"""
import asyncio
import json
import logging
from typing import Any, Dict, List, Set

logger = logging.getLogger(__name__)


class WebSocketManager:
    def __init__(self):
        self._clients: Set = set()
        self._message_count = 0

    async def connect(self, client) -> None:
        self._clients.add(client)
        logger.info(f"WS client connected. Total: {len(self._clients)}")

    async def disconnect(self, client) -> None:
        self._clients.discard(client)
        logger.info(f"WS client disconnected. Total: {len(self._clients)}")

    async def broadcast(self, message: Dict[str, Any]) -> None:
        if not self._clients:
            return
        data = json.dumps(message)
        dead = set()
        for client in self._clients:
            try:
                if hasattr(client, 'send_text'):
                    await client.send_text(data)
                elif hasattr(client, 'send'):
                    await client.send(data)
            except Exception:
                dead.add(client)
        self._clients -= dead
        self._message_count += len(self._clients) - len(dead)

    async def send_agent_update(self, agent_id: str, status: str, data: Dict = None):
        await self.broadcast({"type": "agent_update", "agent_id": agent_id, "status": status, "data": data or {}})

    async def send_task_update(self, task_id: str, status: str, data: Dict = None):
        await self.broadcast({"type": "task_update", "task_id": task_id, "status": status, "data": data or {}})

    async def send_metrics(self, metrics: Dict):
        await self.broadcast({"type": "metrics", "data": metrics})

    def get_stats(self) -> Dict:
        return {"connected_clients": len(self._clients), "messages_sent": self._message_count}
