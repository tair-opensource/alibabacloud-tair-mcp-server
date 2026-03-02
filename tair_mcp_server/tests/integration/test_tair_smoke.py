import asyncio
import os

import pytest

from tair_mcp_server.tools.keys import delete
from tair_mcp_server.tools.string import get, set
from tair_mcp_server.utils import config as tair_config
from tair_mcp_server.utils.tair_client import TairClientManager

pytestmark = pytest.mark.integration


def _enabled() -> bool:
    return os.getenv("RUN_TAIR_INTEGRATION_TESTS") == "1"


def _apply_env_config() -> None:
    tair_config.TAIR_CFG["host"] = os.getenv("TAIR_TEST_HOST", tair_config.TAIR_CFG["host"])
    tair_config.TAIR_CFG["port"] = int(os.getenv("TAIR_TEST_PORT", str(tair_config.TAIR_CFG["port"])))
    tair_config.TAIR_CFG["username"] = os.getenv("TAIR_TEST_USERNAME", tair_config.TAIR_CFG.get("username", ""))
    tair_config.TAIR_CFG["password"] = os.getenv("TAIR_TEST_PASSWORD", tair_config.TAIR_CFG.get("password", ""))
    tair_config.TAIR_CFG["db"] = int(os.getenv("TAIR_TEST_DB", str(tair_config.TAIR_CFG.get("db", 0))))
    TairClientManager.reset()


@pytest.mark.skipif(not _enabled(), reason="set RUN_TAIR_INTEGRATION_TESTS=1 to enable")
def test_tair_smoke_roundtrip(scenario_prefix):
    _apply_env_config()
    key = f"{scenario_prefix}smoke:key"

    set_result = asyncio.run(set(key=key, value="smoke-value", expiration=60))
    assert "Successfully set" in set_result

    value = asyncio.run(get(key=key))
    assert value == "smoke-value"

    deleted = asyncio.run(delete(keys=[key]))
    assert isinstance(deleted, int)
    assert deleted >= 0
