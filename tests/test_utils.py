"""Tests for utility modules"""
import pytest
import time
from utils.auth import AuthManager
from utils.rate_limiter import RateLimiter
from utils.token_optimizer import TokenOptimizer
from utils.cost_tracker import CostTracker
from utils.helpers import generate_id, truncate, format_duration, format_tokens, format_cost


class TestAuthManager:
    def test_authenticate(self):
        auth = AuthManager()
        token = auth.authenticate("admin", "admin123")
        assert token is not None

    def test_invalid_auth(self):
        auth = AuthManager()
        token = auth.authenticate("admin", "wrong")
        assert token is None

    def test_verify_token(self):
        auth = AuthManager()
        token = auth.authenticate("admin", "admin123")
        info = auth.verify_token(token)
        assert info["role"] == "admin"


class TestRateLimiter:
    def test_allow(self):
        rl = RateLimiter(requests_per_minute=10)
        ok, remaining = rl.check("user1")
        assert ok is True
        assert remaining == 9

    def test_limit(self):
        rl = RateLimiter(requests_per_minute=2)
        rl.check("user1")
        rl.check("user1")
        ok, _ = rl.check("user1")
        assert ok is False


class TestTokenOptimizer:
    def test_optimize(self):
        opt = TokenOptimizer()
        text = "This   is   a   test   with   extra   spaces"
        result, stats = opt.optimize_prompt(text)
        assert stats["saved_chars"] > 0

    def test_estimate(self):
        opt = TokenOptimizer()
        tokens = opt.estimate_tokens("Hello world test")
        assert tokens > 0


class TestCostTracker:
    def test_record(self):
        ct = CostTracker()
        ct.record("mimo", 0.01, "research")
        stats = ct.get_stats()
        assert stats["total_cost"] == 0.01

    def test_budget(self):
        ct = CostTracker()
        assert ct.check_budget() is True
        ct.record("mimo", 60.0)
        assert ct.check_budget() is False


class TestHelpers:
    def test_generate_id(self):
        id1 = generate_id()
        id2 = generate_id()
        assert id1 != id2

    def test_truncate(self):
        assert truncate("hello", 3) == "hel..."
        assert truncate("hi", 10) == "hi"

    def test_format_duration(self):
        assert format_duration(0.5) == "500ms"
        assert format_duration(30) == "30.0s"
        assert format_duration(90) == "1m 30s"

    def test_format_tokens(self):
        assert format_tokens(500) == "500"
        assert format_tokens(5000) == "5.0K"
        assert format_tokens(1500000) == "1.50M"

    def test_format_cost(self):
        assert format_cost(0.001) == "$0.001000"
        assert format_cost(0.5) == "$0.5000"
        assert format_cost(5.0) == "$5.00"
