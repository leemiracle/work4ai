<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 4 MCP Integration · fetched 2026-11-19 -->

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/ruflo-core/scripts/test-mcp-protocol.mjs](plugins/ruflo-core/scripts/test-mcp-protocol.mjs)
- [v3/@claude-flow/cli/__tests__/mcp-http-nonloopback-auth-gate.test.ts](v3/@claude-flow/cli/__tests__/mcp-http-nonloopback-auth-gate.test.ts)
- [v3/@claude-flow/cli/__tests__/mcp-start-rate-limit-3157.test.ts](v3/@claude-flow/cli/__tests__/mcp-start-rate-limit-3157.test.ts)
- [v3/@claude-flow/cli/__tests__/mcp-stdio-no-sibling-kill.test.ts](v3/@claude-flow/cli/__tests__/mcp-stdio-no-sibling-kill.test.ts)
- [v3/@claude-flow/cli/src/commands/mcp.ts](v3/@claude-flow/cli/src/commands/mcp.ts)
- [v3/@claude-flow/cli/src/mcp-server.ts](v3/@claude-flow/cli/src/mcp-server.ts)
- [v3/@claude-flow/mcp/README.md](v3/@claude-flow/mcp/README.md)
- [v3/@claude-flow/mcp/__tests__/http-transport-auth.test.ts](v3/@claude-flow/mcp/__tests__/http-transport-auth.test.ts)
- [v3/@claude-flow/mcp/__tests__/http-transport-timeout-3158.test.ts](v3/@claude-flow/mcp/__tests__/http-transport-timeout-3158.test.ts)
- [v3/@claude-flow/mcp/__tests__/integration.test.ts](v3/@claude-flow/mcp/__tests__/integration.test.ts)
- [v3/@claude-flow/mcp/__tests__/mcp.test.ts](v3/@claude-flow/mcp/__tests__/mcp.test.ts)
- [v3/@claude-flow/mcp/__tests__/rate-limit-config-3157.test.ts](v3/@claude-flow/mcp/__tests__/rate-limit-config-3157.test.ts)
- [v3/@claude-flow/mcp/__tests__/resource-inflight-cache.test.ts](v3/@claude-flow/mcp/__tests__/resource-inflight-cache.test.ts)
- [v3/@claude-flow/mcp/__tests__/resource-update-cache.test.ts](v3/@claude-flow/mcp/__tests__/resource-update-cache.test.ts)
- [v3/@claude-flow/mcp/src/resource-registry.ts](v3/@claude-flow/mcp/src/resource-registry.ts)
- [v3/@claude-flow/mcp/src/server.ts](v3/@claude-flow/mcp/src/server.ts)
- [v3/@claude-flow/mcp/src/transport/http.ts](v3/@claude-flow/mcp/src/transport/http.ts)
- [v3/@claude-flow/mcp/src/types.ts](v3/@claude-flow/mcp/src/types.ts)
- [v3/@claude-flow/providers/src/ruvector-provider.ts](v3/@claude-flow/providers/src/ruvector-provider.ts)
- [v3/@claude-flow/shared/src/mcp/server.ts](v3/@claude-flow/shared/src/mcp/server.ts)
- [v3/@claude-flow/shared/src/mcp/types.ts](v3/@claude-flow/shared/src/mcp/types.ts)
- [v3/@claude-flow/testing/src/fixtures/agent-fixtures.ts](v3/@claude-flow/testing/src/fixtures/agent-fixtures.ts)
- [v3/@claude-flow/testing/src/fixtures/memory-fixtures.ts](v3/@claude-flow/testing/src/fixtures/memory-fixtures.ts)
- [v3/@claude-flow/testing/src/fixtures/swarm-fixtures.ts](v3/@claude-flow/testing/src/fixtures/swarm-fixtures.ts)
- [v3/scripts/start-mcp.cmd](v3/scripts/start-mcp.cmd)
- [v3/scripts/start-mcp.sh](v3/scripts/start-mcp.sh)

</details>



This page explains how Ruflo integrates with Claude Code and other Model Context Protocol (MCP) clients. It covers the high-performance MCP server architecture, the tool registry containing 215+ specialized tools, and how JSON-RPC messages flow from the client into Ruflo's internal services.

For technical details on MCP server modes (`stdio`, `http`, `websocket`), startup mechanics, auth gating for non-loopback HTTP, resource registries, rate limiting, and integration with Claude Code, see [MCP Server](#4.1). For a complete reference of all 215+ MCP tools organized by category, see [MCP Tools Reference](#4.2).

---

## Overview and Architecture

Ruflo implements a high-density MCP server that exposes its entire orchestration layer to Claude Code as first-class tools. This integration allows Claude to spawn swarms, search deep memory, and route tasks using Ruflo's intelligence layer without leaving the chat interface.

The integration follows **ADR-005: MCP-First API Design**, where the CLI itself acts as a client or server depending on execution context, utilizing a centralized tool registry. The server implementation in `v3/@claude-flow/mcp` is standalone and high-performance, supporting standard JSON-RPC communication across multiple transport protocols [v3/@claude-flow/cli/src/mcp-server.ts:1-18](), [v3/@claude-flow/mcp/src/server.ts:72-107]().

Title: MCP Request Routing and Transport Architecture
```mermaid
sequenceDiagram
    participant CC as "ClaudeCode"
    participant SM as "MCPServerManager (v3/@claude-flow/cli/src/mcp-server.ts)"
    participant Srv as "MCPServer (v3/@claude-flow/mcp/src/server.ts)"
    participant TR as "ToolRegistry (v3/@claude-flow/mcp/src/tool-registry.ts)"

    CC->>SM: "Start/Connect Transport"
    SM->>Srv: "createMCPServer()"
    CC->>Srv: "JSON-RPC Request"
    Srv->>TR: "getTool(toolName)"
    TR-->>Srv: "MCPTool Handler"
    Srv-->>CC: "JSON-RPC Response"
```
Sources: [v3/@claude-flow/cli/src/mcp-server.ts:1-18](), [v3/@claude-flow/mcp/src/server.ts:72-107]()

---

## Server Entry Points and Transport Modes

Ruflo provides multiple ways to launch the MCP server, supporting dedicated processes, HTTP/WebSocket modes, and auto-detection within the main CLI wrapper. The `MCPServerManager` class handles process management, health checks, and secure PID file validation using durable instance identities `[v3/@claude-flow/cli/src/mcp-server.ts:50-118]()`.

| Component / Entry Point | File Path | Role / Purpose |
|-------------------------|-----------|----------------|
| `MCPServerManager` | [v3/@claude-flow/cli/src/mcp-server.ts:50-86]() | Manages server startup, health monitoring, and PID file records. |
| `HttpTransport` | [v3/@claude-flow/mcp/src/transport/http.ts:45-71]() | Express-based HTTP and WebSocket transport supporting CORS, rate-limiting, and bearer token auth. |
| `ResourceRegistry` | [v3/@claude-flow/mcp/src/resource-registry.ts:43-66]() | MCP compliant resource management with caching and subscription support. |
| CLI MCP Command | [v3/@claude-flow/cli/src/commands/mcp.ts:56-116]() | Command definition handling `--transport`, `--port`, `--host`, and `--auth-token-file`. |

Sources: [v3/@claude-flow/cli/src/mcp-server.ts:50-118](), [v3/@claude-flow/mcp/src/transport/http.ts:45-71](), [v3/@claude-flow/mcp/src/resource-registry.ts:43-66](), [v3/@claude-flow/cli/src/commands/mcp.ts:56-116]()

---

## Tool Categories and Resource Registry

Ruflo organizes its 215+ tools into functional namespaces. Tool advertisements can be filtered dynamically using selector rules to optimize context window utilization. Additionally, the `ResourceRegistry` manages static and templated resources with bounded caches and subscriber notifications `[v3/@claude-flow/mcp/src/resource-registry.ts:43-104]()`.

Title: Resource and Tool Registry Architecture
```mermaid
graph LR
    subgraph "TransportLayer"
        HT["HttpTransport (v3/@claude-flow/mcp/src/transport/http.ts)"]
    end

    subgraph "RegistryLayer"
        RR["ResourceRegistry (v3/@claude-flow/mcp/src/resource-registry.ts)"]
        TRg["ToolRegistry (v3/@claude-flow/mcp/src/tool-registry.ts)"]
    end

    subgraph "ServerCore"
        Srv["MCPServer (v3/@claude-flow/mcp/src/server.ts)"]
    end

    HT --> Srv
    Srv --> RR
    Srv --> TRg
```
Sources: [v3/@claude-flow/mcp/src/transport/http.ts:45-71](), [v3/@claude-flow/mcp/src/resource-registry.ts:43-104](), [v3/@claude-flow/mcp/src/server.ts:72-162]()

---

## Security Controls and Admission

The MCP integration enforces strict security and resource admission controls:
*   **Non-Loopback HTTP Gating**: `MCPServerManager` refuses non-loopback host bindings unless an authentication token is configured or `RUFLO_MCP_ALLOW_UNAUTHENTICATED_HTTP=1` is explicitly set `[v3/@claude-flow/cli/__tests__/mcp-http-nonloopback-auth-gate.test.ts:1-18]()`.
*   **Durable PID File Identity**: PID tracking uses kernel boot identifiers and process start timestamps rather than raw numbers to prevent stale or hijacked process management `[v3/@claude-flow/cli/src/mcp-server.ts:88-118]()`.
*   **Transport Rate Limiting**: The `HttpTransport` layer applies express-rate-limit middleware to `/rpc` and `/mcp` endpoints to mitigate denial-of-service attempts `[v3/@claude-flow/mcp/src/transport/http.ts:221-237]()`.

Sources: [v3/@claude-flow/cli/__tests__/mcp-http-nonloopback-auth-gate.test.ts:1-18](), [v3/@claude-flow/cli/src/mcp-server.ts:88-118](), [v3/@claude-flow/mcp/src/transport/http.ts:221-237]()

---

## Child Pages

*   [MCP Server](#4.1) — Document MCP server modes (`stdio`, `http`, `websocket`), startup mechanics, auth gating for non-loopback HTTP, resource registry, and integration with Claude Code.
*   [MCP Tools Reference](#4.2) — Complete reference for MCP tools organized by category (`hooks`, `system`, `agentdb`, `task`, `workflow`, `performance`, `coordination`, `daa`, `github`, `federation`, `metaharness`, `autopilot`, `testgen`).

---

