"""Template for adding tests for a new MCP tool.

Copy this file to package-specific tests and replace placeholders.
"""

import asyncio

import pytest


@pytest.mark.unit
def test_tool_success_template(patch_client_manager):
    # from <package>.tools.<module> import <tool>
    # result = asyncio.run(<tool>(...))
    # assert result ...
    assert patch_client_manager is not None


@pytest.mark.contract
def test_tool_contract_template(patch_client_manager):
    # Assert response shape and field types.
    assert patch_client_manager is not None


@pytest.mark.integration
def test_tool_integration_smoke_template():
    # Guard with env var and hit real backend.
    assert asyncio is not None
