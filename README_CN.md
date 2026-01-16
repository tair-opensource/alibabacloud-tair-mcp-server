<p align="center"><a href="./README.md">English</a> | 中文<br></p>

Tair MCP Server
=======================

## 关于 Tair

云数据库 Tair 是一种全托管、兼容 Redis 协议且具备超高性能的数据库服务，能够保证亚毫秒级的稳定时延，为应用程序起到加速作用。

云数据库 Tair 包括 Redis 开源版内核和 Tair（又称为企业版）内核，您可根据需要进行选择。其中，Redis 开源版内核基于开源代码进行了强化，而 Tair 则在此基础之上进一步增加了大量的企业级特性，能够覆盖 Redis 开源版难以应对的场景，提供稳定可靠的服务。

阿里云 Redis 开源版及 Tair 均提供了多种架构，并支持资源规格的灵活配置和实时调整，能够在游戏、金融、广告、电信、直播、电商、安全等对时延有严苛要求的领域提供稳定支撑。

## MCP 服务器

我们提供以下 Tair MCP 服务器来帮助您访问和管理 Tair/Redis 实例：

* **[tair-mcp-server](./tair_mcp_server/README_CN.md)**: 提供 Redis/Tair 命令工具和性能压测工具的 MCP 服务器
* **[tair-openapi-mcp-server](./tair_openapi_mcp_server/README_CN.md)**: 通过 OpenAPI 管理阿里云 R-KVStore (Tair/Redis) 的 MCP 服务器
