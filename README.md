<p align="center">English | <a href="./README_CN.md">中文</a><br></p>

Tair MCP Server
=======================

## About Tair

Tair (Redis® OSS-Compatible) is a fully managed, high-performance database service compatible with the Redis protocol. It retrieves data from the in-memory cache to support high-speed reads and writes, ensuring sub-millisecond stable latency to accelerate your applications.

Tair uses an in-memory store but also persists data on disks, making it suitable for high-performance web applications. It supports a variety of data types in key-value pairs, such as strings, lists, sets, ordered sets, and hashes, as well as advanced features like transactions, message subscriptions, and message publications.

Tair provides secure, scalable, and maintenance-free database services on the cloud. It supports master-replica replication and cross-zone deployment to ensure high availability.

Tair includes both Redis Open-Source Edition and Tair Enterprise Edition kernels. Redis Open-Source Edition is based on open-source code with enhancements, while Tair Enterprise Edition adds extensive enterprise-grade features on top of that, covering scenarios that are difficult for Redis Open-Source Edition to handle.

## MCP Servers

We provide the following Tair MCP Servers to help you access and manage your Tair/Redis instances:

* **[tair-mcp-server](./tair_mcp_server/README.md)**: MCP server with Redis/Tair command tools and performance benchmark tools
* **[tair-openapi-mcp-server](./tair_openapi_mcp_server/README.md)**: MCP server for managing Alibaba Cloud R-KVStore (Tair/Redis) via OpenAPI
