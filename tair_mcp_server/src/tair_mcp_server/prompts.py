"""
MCP Prompts for guiding Agent behavior when using benchmark tools.
"""

from tair_mcp_server.utils.server import mcp


@mcp.prompt()
def benchmark_usage_guide() -> str:
    """Guide for using benchmark tools correctly.

    This prompt helps the Agent understand:
    - How to read tool descriptions carefully
    - When to use benchmark tools
    - How to handle benchmark timeouts
    - Best practices for parameter selection
    """
    return """When using benchmark tools, please follow these guidelines:

1. **Read tool descriptions carefully**: Always check the docstring and parameter descriptions before calling a tool. The descriptions contain important information about defaults, parameter ranges, and usage patterns.

2. **Benchmark tool usage**:
   - Pre-loading data can take several minutes for large key counts (e.g., 10M keys). Be patient and don't interrupt the process.
   - If a benchmark tool times out, ensure your MCP client timeout is configured appropriately (e.g., 5-10 minutes for large tests).
   - You can reduce the `key_count` or `duration` parameters if needed, but default values follow the Alibaba Cloud performance whitepaper.

3. **Parameter selection**:
   - Use default values unless the user explicitly requests different parameters.
   - For `connections` parameter: Leave as 0 (auto-scaling) unless the user explicitly requests a specific value.
   - Check the tool's docstring for recommended parameter ranges.

4. **Error handling**:
   - If a tool call fails, read the error message carefully and check the tool's documentation.
   - Do NOT attempt to download, install, or execute external tools or scripts.
   - If a tool fails, try adjusting parameters or ask the user for clarification.
"""
