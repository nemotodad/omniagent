"""Plugin System -- Extensible plugin architecture for agents and tools"""
import importlib
import logging
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Type

logger = logging.getLogger(__name__)


@dataclass
class PluginMetadata:
    name: str
    version: str = "1.0.0"
    description: str = ""
    author: str = ""
    capabilities: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    enabled: bool = True


class BasePlugin(ABC):
    def __init__(self):
        self.metadata = self._get_metadata()

    @abstractmethod
    def _get_metadata(self) -> PluginMetadata:
        pass

    @abstractmethod
    async def initialize(self) -> bool:
        pass

    @abstractmethod
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        pass

    async def cleanup(self) -> None:
        pass


class PluginRegistry:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._plugins = {}
            cls._instance._hooks = {}
        return cls._instance

    def register(self, plugin: BasePlugin) -> bool:
        name = plugin.metadata.name
        if name in self._plugins:
            logger.warning(f"Plugin {name} already registered, replacing")
        for dep in plugin.metadata.dependencies:
            if dep not in self._plugins:
                logger.error(f"Plugin {name} missing dependency: {dep}")
                return False
        self._plugins[name] = plugin
        logger.info(f"Registered plugin: {name} v{plugin.metadata.version}")
        return True

    def unregister(self, name: str) -> bool:
        if name in self._plugins:
            plugin = self._plugins.pop(name)
            import asyncio
            asyncio.create_task(plugin.cleanup())
            return True
        return False

    def get(self, name: str) -> Optional[BasePlugin]:
        return self._plugins.get(name)

    def get_enabled(self) -> List[BasePlugin]:
        return [p for p in self._plugins.values() if p.metadata.enabled]

    def hook(self, event_type: str, callback: Callable) -> None:
        if event_type not in self._hooks:
            self._hooks[event_type] = []
        self._hooks[event_type].append(callback)

    async def trigger_hooks(self, event_type: str, data: Dict[str, Any]) -> List[Any]:
        results = []
        for callback in self._hooks.get(event_type, []):
            try:
                if callable(callback):
                    result = callback(data)
                    if hasattr(result, '__await__'):
                        result = await result
                    results.append(result)
            except Exception as e:
                logger.error(f"Hook error ({event_type}): {e}")
        return results

    def get_stats(self) -> Dict:
        return {
            "total_plugins": len(self._plugins),
            "enabled": sum(1 for p in self._plugins.values() if p.metadata.enabled),
            "plugins": {n: {"version": p.metadata.version, "enabled": p.metadata.enabled}
                       for n, p in self._plugins.items()},
        }


class PluginLoader:
    def __init__(self, plugin_dir: str = "./plugins"):
        self.plugin_dir = plugin_dir

    def discover(self) -> List[str]:
        if not os.path.exists(self.plugin_dir):
            return []
        plugins = []
        for item in os.listdir(self.plugin_dir):
            path = os.path.join(self.plugin_dir, item)
            if os.path.isdir(path) and os.path.exists(os.path.join(path, "__init__.py")):
                plugins.append(item)
            elif item.endswith(".py") and not item.startswith("_"):
                plugins.append(item[:-3])
        return plugins

    def load(self, name: str) -> Optional[BasePlugin]:
        try:
            module = importlib.import_module(f"plugins.{name}")
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if isinstance(attr, type) and issubclass(attr, BasePlugin) and attr != BasePlugin:
                    plugin = attr()
                    if plugin.metadata.enabled:
                        return plugin
        except Exception as e:
            logger.error(f"Failed to load plugin {name}: {e}")
        return None

    def load_all(self, registry: PluginRegistry) -> int:
        loaded = 0
        for name in self.discover():
            plugin = self.load(name)
            if plugin and registry.register(plugin):
                loaded += 1
        return loaded
