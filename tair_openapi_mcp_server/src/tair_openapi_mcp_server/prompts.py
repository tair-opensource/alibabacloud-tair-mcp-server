from tair_openapi_mcp_server.utils.server import mcp


@mcp.prompt()
def instance_creation_guide() -> str:
    """Guide for creating Tair/Redis instances via OpenAPI.

    This prompt helps the Agent correctly use instance creation tools
    and understand the differences between instance types.
    """
    return """When creating Tair/Redis instances, follow these guidelines:

1. **Instance creation workflow**:
   - Step 1: Use `describe_regions` to get available regions
   - Step 2: Use `describe_zones` to find zones in the target region
   - Step 3: Use `describe_available_resource` to query available instance specifications
   - Step 4: Use `describe_vpcs` and `describe_vswitches` to find network resources
   - Step 5: Create the instance using `create_instance` or `create_tair_instance`

2. **Tool Selection**:
   - Use `create_instance` for:
     * Redis Open-Source Edition (classic or cloud-native)
     * Classic DRAM-based instances
   - Use `create_tair_instance` for:
     * Cloud-native DRAM-based instances only

3. **Product type selection** (for `describe_available_resource`):
   - 'Local': classic Redis Open-Source Edition instance or classic DRAM-based instance
   - 'Tair_rdb': cloud-native DRAM-based instance (Tair Enterprise Edition)
   - 'OnECS': cloud-native Redis Open-Source Edition instance
   - **Critical**: For cloud-native Redis Open-Source Edition instances, use 'OnECS', NOT 'Tair_rdb'

4. **Instance class selection**:
   - Master-Slave (shard_count=1): specs typically don't contain 'proxy'
   - Cluster (shard_count>=2): specs typically contain 'proxy'
   - Should use `describe_available_resource` to query valid instance classes for your region/zone

5. **Required parameters**:
   - region_id, instance_class, shard_count, zone_id, vpc_id, vswitch_id
   - Make sure the vswitch is in the same zone as the instance

6. **Password requirements**:
   - Length: 8-32 characters
   - Must contain at least 3 of: uppercase, lowercase, digits, special characters
   - The password parameter is for the default account

7. **Error handling**:
   - If a tool call fails, read the error message carefully and check the tool's documentation
   - Do NOT attempt to download, install, or execute external tools or scripts
   - If a tool fails, check parameter values and try again with corrected parameters
"""
