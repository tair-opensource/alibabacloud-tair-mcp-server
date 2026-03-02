import asyncio

import pytest

from tair_openapi_mcp_server.tools import account, create_instance, describe, security_ips


@pytest.mark.unit
def test_account_password_validation():
    result = asyncio.run(
        account.reset_account_password(
            instance_id="r-test",
            account_name="test",
            account_password="short",
            region_id="cn-hangzhou",
        )
    )
    assert "error" in result


@pytest.mark.unit
def test_security_ips_count_validation():
    ips = ",".join(["127.0.0.1"] * 1001)
    result = asyncio.run(
        security_ips.modify_security_ips(
            region_id="cn-hangzhou",
            instance_id="r-test",
            security_ips=ips,
        )
    )
    assert "error" in result


@pytest.mark.unit
def test_create_tair_period_validation(patch_openapi_client_manager):
    result = asyncio.run(
        create_instance.create_tair_instance(
            region_id="cn-hangzhou",
            instance_class="redis.master.small.default",
            zone_id="cn-hangzhou-h",
            vpc_id="vpc-test",
            vswitch_id="vsw-test",
            instance_name="test-instance",
            password="Abc123!@",
            charge_type="PrePaid",
            period=11,
            shard_type="MASTER_SLAVE",
            shard_count=1,
            engine_version="7.0",
        )
    )
    assert "error" in result


@pytest.mark.unit
def test_describe_vpcs_page_size_validation(patch_openapi_client_manager):
    result = asyncio.run(describe.describe_vpcs(region_id="cn-hangzhou", page_size=51))
    assert "error" in result
