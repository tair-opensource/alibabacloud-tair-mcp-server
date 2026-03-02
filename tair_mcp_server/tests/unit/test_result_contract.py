import asyncio

import pytest

from tair_mcp_server.tools.bigkey import generate_bigkey_scenario, scan_bigkeys
from tair_mcp_server.tools.hotkey import generate_hotkey_scenario, scan_hotkeys
from tair_mcp_server.tools.scenario_cleanup import cleanup_scenario_keys
from tests.shared.assertions import assert_result_shape


@pytest.mark.unit
@pytest.mark.parametrize(
    "fn,kwargs",
    [
        (generate_bigkey_scenario, {"data_type": "string", "key_prefix": "mcp:test:", "target_keys": 1, "target_size_bytes": 64}),
        (scan_bigkeys, {"match": "mcp:test:*", "sample_limit": 10}),
        (generate_hotkey_scenario, {"hot_key": "mcp:test:hot", "duration": 1, "connections": 1, "pipeline": 1, "cold_key_count": 2}),
        (scan_hotkeys, {"match": "mcp:test:*", "duration": 1, "sample_interval_ms": 100}),
        (cleanup_scenario_keys, {"key_prefix": "mcp:test:", "dry_run": True}),
    ],
)
def test_new_tools_result_contract(fn, kwargs, patch_tair_client_manager):
    result = asyncio.run(fn(**kwargs))
    assert_result_shape(result)
