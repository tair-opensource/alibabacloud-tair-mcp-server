import os
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "tair_openapi_mcp_server" / "src"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def _install_openapi_stubs() -> None:
    if "alibabacloud_vpc20160428" not in sys.modules:
        pkg = types.ModuleType("alibabacloud_vpc20160428")
        client_mod = types.ModuleType("alibabacloud_vpc20160428.client")
        models_mod = types.ModuleType("alibabacloud_vpc20160428.models")

        class _Client:
            def __init__(self, *_args, **_kwargs):
                pass

        class _Request:
            def __init__(self, **kwargs):
                for k, v in kwargs.items():
                    setattr(self, k, v)

        client_mod.Client = _Client
        models_mod.DescribeVpcsRequest = _Request
        models_mod.DescribeVSwitchesRequest = _Request
        pkg.client = client_mod
        pkg.models = models_mod
        sys.modules["alibabacloud_vpc20160428"] = pkg
        sys.modules["alibabacloud_vpc20160428.client"] = client_mod
        sys.modules["alibabacloud_vpc20160428.models"] = models_mod


_install_openapi_stubs()

from tests.shared.fakes import FakeOpenAPIClient


@pytest.fixture
def fake_openapi_client():
    return FakeOpenAPIClient()


@pytest.fixture
def patch_openapi_client_manager(monkeypatch, fake_openapi_client):
    from tair_openapi_mcp_server.utils import openapi_client

    monkeypatch.setattr(
        openapi_client.OpenAPIClientManager,
        "get_client",
        classmethod(lambda cls, region_id: fake_openapi_client),
    )
    monkeypatch.setattr(
        openapi_client.OpenAPIClientManager,
        "get_vpc_client",
        classmethod(lambda cls, region_id: fake_openapi_client),
    )
    return fake_openapi_client


@pytest.fixture
def openapi_integration_enabled():
    return os.getenv("RUN_OPENAPI_INTEGRATION_TESTS") == "1"
