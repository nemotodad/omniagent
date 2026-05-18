"""Token Optimizer -- Reduce token usage and cost"""
import re
from typing import Dict, Tuple


class TokenOptimizer:
    def __init__(self):
        self._total_saved = 0
        self._optimizations = 0

    def optimize_prompt(self, prompt: str, max_tokens: int = 4000) -> Tuple[str, Dict]:
        original_len = len(prompt)
        optimized = re.sub(r'\s+', ' ', prompt).strip()
        optimized = re.sub(r'\n{3,}', '\n\n', optimized)
        if len(optimized) > max_tokens * 4:
            optimized = optimized[:max_tokens * 4]
        saved = original_len - len(optimized)
        self._total_saved += saved
        self._optimizations += 1
        return optimized, {"original_chars": original_len, "optimized_chars": len(optimized), "saved_chars": saved}

    def estimate_tokens(self, text: str) -> int:
        return len(text.split()) * 1.3

    def get_stats(self) -> Dict:
        return {"total_saved": self._total_saved, "optimizations": self._optimizations}
