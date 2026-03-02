import asyncio
import os

import pytest

from tair_openapi_mcp_server.tools.describe import describe_regions

pytestmark = pytest.mark.integration


def _enabled() -> bool:
    return os.getenv("RUN_OPENAPI_INTEGRATION_TESTS") == "1"


@pytest.mark.skipif(not _enabled(), reason="set RUN_OPENAPI_INTEGRATION_TESTS=1 to enable")
def test_openapi_describe_regions_smoke():
    result = asyncio.run(describe_regions(accept_language="en-US"))
    assert isinstance(result, dict)
    assert "error" not in result
