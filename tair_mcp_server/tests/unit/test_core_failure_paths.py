import asyncio

import pytest

from tair_mcp_server.tools import benchmark, hash, keys, list, set, sorted_set, string


@pytest.mark.unit
@pytest.mark.parametrize(
    "fn,kwargs,raise_on",
    [
        (string.get, {"key": "mcp:test:k"}, "get"),
        (hash.hget, {"key": "mcp:test:k", "field": "f"}, "hget"),
        (list.lrange, {"key": "mcp:test:k", "start": 0, "stop": 1}, "lrange"),
        (set.smembers, {"key": "mcp:test:k"}, "smembers"),
        (sorted_set.zscore, {"key": "mcp:test:k", "member": "m1"}, "zscore"),
        (keys.scan, {"cursor": 0, "match": "mcp:test:*", "count": 2}, "scan"),
    ],
)
def test_core_tools_failure_path(fn, kwargs, raise_on, patch_tair_client_manager):
    patch_tair_client_manager.raise_on = raise_on
    result = asyncio.run(fn(**kwargs))
    assert result is not None
    if isinstance(result, str):
        assert "Error" in result or "error" in result


@pytest.mark.unit
def test_benchmark_failure_path(monkeypatch):
    monkeypatch.setattr(benchmark, "_run_benchmark", lambda **kwargs: {"error": "forced"})
    result = asyncio.run(benchmark.benchmark_set(duration=1, key_count=1, value_size=8))
    assert isinstance(result, dict)
    assert result.get("error") == "forced"
