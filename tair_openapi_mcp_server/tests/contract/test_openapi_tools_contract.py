import asyncio

import pytest

from tests.shared.tooling import build_kwargs, discover_mcp_tools

TOOLS = discover_mcp_tools(
    "tair_openapi_mcp_server.tools",
    "tair_openapi_mcp_server/src/tair_openapi_mcp_server/tools",
)


@pytest.mark.contract
@pytest.mark.parametrize("module_name,tool_name,tool_fn", TOOLS, ids=[f"{m}.{n}" for m, n, _ in TOOLS])
def test_all_openapi_tools_contract(module_name, tool_name, tool_fn, patch_openapi_client_manager):
    kwargs = build_kwargs(tool_fn)
    result = asyncio.run(tool_fn(**kwargs))
    assert result is not None
