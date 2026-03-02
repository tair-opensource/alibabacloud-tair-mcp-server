<p align="center"><a href="./README.md">English</a> | 中文<br></p>

# 阿里云 Tair OpenAPI MCP Server

[![PyPI version](https://badge.fury.io/py/alibabacloud-tair-openapi-mcp-server.svg)](https://pypi.org/project/alibabacloud-tair-openapi-mcp-server/)
[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)

通过 OpenAPI 管理阿里云 R-KVStore (Tair/Redis) 的 MCP 服务器

## 前置要求
1. Python >=3.12
2. 具有访问阿里云 R-KVStore 服务权限的阿里云凭证
3. [Cline](https://github.com/cline/cline) MCP Client（推荐）或其他兼容 MCP 的客户端

## 安装

### 方式 1：从 PyPI 安装
```bash
pip install alibabacloud-tair-openapi-mcp-server
```

### 方式 2：使用 UV 从源码安装
```bash
# 如果尚未安装 uv，先安装
curl -LsSf https://astral.sh/uv/install.sh | sh

# 克隆并安装
git clone https://github.com/aliyun/alibabacloud-tair-mcp-server.git
cd alibabacloud-tair-mcp-server/tair_openapi_mcp_server
uv venv
source .venv/bin/activate
uv pip install -e .
```

## 快速开始

### 使用 Cline 设置（推荐）

1. **安装服务器**（使用上述 PyPI 或 UV 方式）

2. **配置 Cline**，在 Cline 配置中添加以下内容：

```json
{
  "mcpServers": {
    "tair-openapi": {
      "command": "tair-openapi-mcp-server",
      "args": [],
      "env": {
        "ALIBABA_CLOUD_ACCESS_KEY_ID": "your-access-key-id",
        "ALIBABA_CLOUD_ACCESS_KEY_SECRET": "your-access-key-secret"
      }
    }
  }
}
```

将凭证替换为您的实际阿里云访问密钥。

## 可用的 OpenAPI MCP 工具

### 资源
* `describe_regions`: 列出阿里云 Tair 实例的所有可用区域
* `describe_zones`: 查询区域中 Tair 实例的可用可用区
* `describe_available_resource`: 查询特定可用区中可用的实例规格
* `describe_vpcs`: 查询区域中的 VPC（专有网络）列表
* `describe_vswitches`: 查询区域中的 VSwitch（交换机）列表

### 创建实例
* `create_instance`: 创建 Redis 社区版或 Tair 企业版经典版实例
* `create_tair_instance`: 创建 Tair 企业版云原生实例

### 账号管理
* `describe_accounts`: 查询 Tair 实例的账户信息
* `reset_account_password`: 通过安全验证重置 Tair 账户密码

### 白名单
* `describe_security_ips`: 查询 Tair 实例的 IP 白名单配置
* `modify_security_ips`: 修改 Tair 实例的 IP 白名单

## 配置选项

### 环境变量

| 变量 | 描述 | 默认值 | 必需 |
|----------|-------------|--------|----------|
| `ALIBABA_CLOUD_ACCESS_KEY_ID` | 阿里云访问密钥 ID | - | 是 |
| `ALIBABA_CLOUD_ACCESS_KEY_SECRET` | 阿里云访问密钥 Secret | - | 是 |
| `TAIR_MCP_LOG_LEVEL` | 日志级别（DEBUG, INFO, WARNING, ERROR, CRITICAL） | `INFO` | 否 |
| `TAIR_MCP_LOG_FILE` | 可选的日志文件路径 | - | 否 |

## 测试

```bash
# 安装测试依赖
pip install -e .[dev]

# 快速测试（mock/contract）
pytest -m "not integration"

# 真实 OpenAPI 集成测试（需显式开启）
RUN_OPENAPI_INTEGRATION_TESTS=1 pytest -m integration tair_openapi_mcp_server/tests/integration
```

## 贡献

欢迎贡献！请随时提交 Pull Request。

1. Fork 仓库
2. 创建您的功能分支（`git checkout -b feature/amazing-feature`）
3. 提交您的更改（`git commit -m 'Add some amazing feature'`）
4. 推送到分支（`git push origin feature/amazing-feature`）
5. 打开 Pull Request

## 支持

- **文档**：[阿里云 Tair 文档](https://www.alibabacloud.com/help/zh/redis)
- **问题反馈**：在 [GitHub](https://github.com/aliyun/alibabacloud-tair-mcp-server/issues) 上报告问题
- **MCP 协议**：[Model Context Protocol](https://modelcontextprotocol.io)

## 许可证

本项目采用 Apache License 2.0 许可证 - 详情请参阅 [LICENSE](../LICENSE) 文件。
