import os
import sys
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "tair_mcp_server" / "src"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from tests.shared.fakes import FakeTairClient


@pytest.fixture
def fake_tair_client():
    return FakeTairClient()


@pytest.fixture
def scenario_prefix():
    return os.getenv("TAIR_TEST_PREFIX", "mcp:test:") + str(uuid.uuid4()) + ":"


@pytest.fixture
def patch_tair_client_manager(monkeypatch, fake_tair_client):
    from tair_mcp_server.utils import tair_client

    monkeypatch.setattr(
        tair_client.TairClientManager,
        "get_client",
        classmethod(lambda cls, decode_responses=True: fake_tair_client),
    )
    return fake_tair_client
