import importlib

import pytest

from tests.shared.tooling import build_kwargs, discover_mcp_tools, invoke_tool

TOOLS = discover_mcp_tools(
    "tair_mcp_server.tools",
    "tair_mcp_server/src/tair_mcp_server/tools",
)

SLOW_OVERRIDES = {
    "generate_hotkey_scenario": {"duration": 1, "connections": 1, "pipeline": 1, "cold_key_count": 3},
    "scan_hotkeys": {"duration": 1, "sample_interval_ms": 100},
    "generate_bigkey_scenario": {"target_keys": 1, "target_size_bytes": 64, "field_or_member_count": 3, "value_size": 8},
    "scan_bigkeys": {"sample_limit": 5, "top_n": 3},
    "cleanup_scenario_keys": {"batch_size": 10, "max_delete": 10, "dry_run": True},
}


@pytest.mark.contract
@pytest.mark.parametrize("module_name,tool_name,tool_fn", TOOLS, ids=[f"{m}.{n}" for m, n, _ in TOOLS])
def test_all_tair_tools_contract(module_name, tool_name, tool_fn, patch_tair_client_manager, monkeypatch):
    if module_name.endswith("benchmark"):
        benchmark_module = importlib.import_module(module_name)
        monkeypatch.setattr(
            benchmark_module,
            "_run_benchmark",
            lambda **kwargs: {
                "qps": 1000,
                "avg_latency_ms": 1.0,
                "p99_latency_ms": 2.0,
                "connections": kwargs.get("connections", 1),
                "duration_seconds": kwargs.get("duration", 1),
                "command": kwargs.get("command", "PING"),
            },
        )

    kwargs = build_kwargs(tool_fn)
    kwargs.update(SLOW_OVERRIDES.get(tool_name, {}))

    result = __import__("asyncio").run(invoke_tool(tool_fn, **kwargs))
    assert result is not None
