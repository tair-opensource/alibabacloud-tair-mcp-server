<p align="center"><a href="./README.md">English</a> | 中文<br></p>

# Tair MCP Server

[![PyPI version](https://badge.fury.io/py/alibabacloud-tair-mcp-server.svg)](https://pypi.org/project/alibabacloud-tair-mcp-server/)
[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)

用于阿里云的 Redis/Tair 命令工具和性能测试工具的 MCP 服务器

## 前置要求
1. Python >=3.12
2. Tair/Redis 实例访问凭证
3. [Cline](https://github.com/cline/cline) MCP 客户端（推荐）或其他兼容 MCP 的客户端

## 安装

### 方式 1：从 PyPI 安装
```bash
pip install alibabacloud-tair-mcp-server
```

### 方式 2：使用 UV 从源码安装
```bash
# 如果尚未安装 uv，先安装
curl -LsSf https://astral.sh/uv/install.sh | sh

# 克隆并安装
git clone https://github.com/aliyun/alibabacloud-tair-mcp-server.git
cd alibabacloud-tair-mcp-server/tair_mcp_server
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
    "tair-mcp-server": {
      "command": "tair-mcp-server",
      "args": [],
      "env": {
        "HOST": "127.0.0.1",
        "PORT": "6379",
        "USERNAME": "your_username",
        "PASSWORD": "your_password",
        "DB": "0",
        "CLUSTER_MODE": "false"
      }
    }
  }
}
```

将连接信息替换为您的实际 Tair/Redis 凭证。

## 可用的 MCP 工具

### 标准 Redis 数据结构

#### 字符串操作
* `set`, `get`, `setnx`, `getex`, `append`, `strlen`, `incr`, `decr`, `incrby`, `incrbyfloat`, `mset`, `mget`

#### 哈希操作
* `hset`, `hget`, `hmset`, `hmget`, `hgetall`, `hdel`, `hexists`, `hlen`, `hkeys`, `hvals`, `hincrby`, `hincrbyfloat`

#### 列表操作
* `lpush`, `rpush`, `lpop`, `rpop`, `llen`, `lindex`, `lset`, `linsert`, `lrem`, `ltrim`, `lrange`

#### 集合操作
* `sadd`, `srem`, `smembers`, `sismember`, `scard`, `spop`, `srandmember`, `sunion`, `sinter`, `sdiff`

#### 有序集合操作
* `zadd`, `zadd_multi`, `zrem`, `zscore`, `zrank`, `zrevrank`, `zrange`, `zrevrange`, `zrangebyscore`, `zcard`, `zcount`, `zincrby`, `zpopmin`, `zpopmax`

### Tair 扩展数据结构

#### TairHash (exHash) 操作
* `exhset`, `exhget`, `exhmset`, `exhmget`, `exhgetall`, `exhdel`, `exhlen`, `exhexists`, `exhkeys`, `exhvals`, `exhexpire`, `exhpexpire`, `exhttl`, `exhpttl`, `exhver`, `exhsetver`, `exhincrby`, `exhincrbyfloat`

#### TairString (exString) 操作
* `exset`, `exget`, `exsetver`, `exincrby`, `exincrbyfloat`, `excas`, `excad`

### 键管理操作
* `delete`, `exists`, `expire`, `expireat`, `ttl`, `pttl`, `persist`, `type_of`, `rename`, `renamenx`, `keys`, `dbsize`, `info`, `ping`, `flushdb`

### 性能测试工具
* `benchmark_set`, `benchmark_get`, `benchmark_hset`, `benchmark_hget`, `benchmark_lpush`, `benchmark_lpop`, `benchmark_sadd`, `benchmark_spop`, `benchmark_zadd`, `benchmark_zrange`, `benchmark_exhset`, `benchmark_exhget`

### 大 Key / 热 Key 场景工具
* `generate_bigkey_scenario`, `scan_bigkeys`, `generate_hotkey_scenario`, `scan_hotkeys`, `cleanup_scenario_keys`

## 大 Key / 热 Key 一键体验流程

建议在测试实例按以下顺序完成闭环体验：

1. 构造场景数据
   - 大 key：调用 `generate_bigkey_scenario`，使用测试前缀（如 `mcp:scenario:bigkey:`）。
   - 热 key：调用 `generate_hotkey_scenario`，使用专用 key（如 `mcp:scenario:hotkey:main`）。
2. 扫描识别
   - 大 key 识别：调用 `scan_bigkeys`，并设置明确的 `match` 前缀。
   - 热 key 识别：调用 `scan_hotkeys`，使用同样前缀。
3. 验证指标
   - 查看响应中的 `metrics.top_bigkeys`、`metrics.top_hotkeys` 和阈值信息。
4. 清理现场
   - 先执行 `cleanup_scenario_keys` 且 `dry_run=true`，确认后再执行 `dry_run=false`。

## 风险与安全说明

- 场景工具默认用于测试环境，不建议直接在生产实例执行。
- 构造和扫描工具默认开启 `safe_mode`，用于限制参数与作用范围。
- `safe_mode` 下禁止全量通配（例如 `match=*`），必须提供明确前缀。
- 请避免在生产实例上执行高负载场景构造。

## 配置选项

### 环境变量

| 变量 | 描述 | 默认值 | 必需 |
|----------|-------------|---------|----------|
| `HOST` | Tair/Redis 主机地址 | `127.0.0.1` | 否 |
| `PORT` | Tair/Redis 端口 | `6379` | 否 |
| `USERNAME` | 数据库用户名 | - | 否 |
| `PASSWORD` | 数据库密码 | - | 否 |
| `DB` | 数据库编号 | `0` | 否 |
| `CLUSTER_MODE` | 启用集群模式 | `false` | 否 |
| `TAIR_MCP_LOG_LEVEL` | 日志级别（DEBUG, INFO, WARNING, ERROR, CRITICAL） | `INFO` | 否 |
| `TAIR_MCP_LOG_FILE` | 可选的日志文件路径 | - | 否 |

## 测试

```bash
# 安装测试依赖
pip install -e .[dev]

# 快速测试（本地/PR 默认）
pytest -m "not integration"

# 真实后端集成测试（需显式开启）
RUN_TAIR_INTEGRATION_TESTS=1 pytest -m integration tair_mcp_server/tests/integration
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
