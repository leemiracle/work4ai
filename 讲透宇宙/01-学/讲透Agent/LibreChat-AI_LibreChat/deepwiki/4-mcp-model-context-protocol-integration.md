<!-- source: DeepWiki mcp.deepwiki.com · repo LibreChat-AI/LibreChat · page 4 MCP (Model Context Protocol) Integration · fetched 2026-11-13 -->

# MCP (Model Context Protocol) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/mcp.js](api/server/controllers/mcp.js)
- [api/server/routes/__tests__/mcp.spec.js](api/server/routes/__tests__/mcp.spec.js)
- [api/server/routes/mcp.js](api/server/routes/mcp.js)
- [api/server/services/MCP.js](api/server/services/MCP.js)
- [api/server/services/MCP.spec.js](api/server/services/MCP.spec.js)
- [api/server/services/Tools/mcp.js](api/server/services/Tools/mcp.js)
- [api/server/services/Tools/mcp.spec.js](api/server/services/Tools/mcp.spec.js)
- [packages/api/src/auth/domain.spec.ts](packages/api/src/auth/domain.spec.ts)
- [packages/api/src/auth/domain.ts](packages/api/src/auth/domain.ts)
- [packages/api/src/mcp/MCPConnectionFactory.ts](packages/api/src/mcp/MCPConnectionFactory.ts)
- [packages/api/src/mcp/MCPManager.ts](packages/api/src/mcp/MCPManager.ts)
- [packages/api/src/mcp/UserConnectionManager.ts](packages/api/src/mcp/UserConnectionManager.ts)
- [packages/api/src/mcp/__tests__/MCPConnection.test.ts](packages/api/src/mcp/__tests__/MCPConnection.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionAgentLifecycle.test.ts](packages/api/src/mcp/__tests__/MCPConnectionAgentLifecycle.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFactory.oauthSdk.integration.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFactory.oauthSdk.integration.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFactory.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFactory.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFetchTools.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFetchTools.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionSSRF.test.ts](packages/api/src/mcp/__tests__/MCPConnectionSSRF.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionSseConflict.test.ts](packages/api/src/mcp/__tests__/MCPConnectionSseConflict.test.ts)
- [packages/api/src/mcp/__tests__/MCPManager.test.ts](packages/api/src/mcp/__tests__/MCPManager.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthTokenExpiry.test.ts](packages/api/src/mcp/__tests__/MCPOAuthTokenExpiry.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthTokenStorage.test.ts](packages/api/src/mcp/__tests__/MCPOAuthTokenStorage.test.ts)
- [packages/api/src/mcp/__tests__/dbSourced.integration.test.ts](packages/api/src/mcp/__tests__/dbSourced.integration.test.ts)
- [packages/api/src/mcp/__tests__/handler.test.ts](packages/api/src/mcp/__tests__/handler.test.ts)
- [packages/api/src/mcp/authorization.spec.ts](packages/api/src/mcp/authorization.spec.ts)
- [packages/api/src/mcp/authorization.ts](packages/api/src/mcp/authorization.ts)
- [packages/api/src/mcp/catalog/recovery.spec.ts](packages/api/src/mcp/catalog/recovery.spec.ts)
- [packages/api/src/mcp/catalog/recovery.ts](packages/api/src/mcp/catalog/recovery.ts)
- [packages/api/src/mcp/connection.ts](packages/api/src/mcp/connection.ts)
- [packages/api/src/mcp/errors.ts](packages/api/src/mcp/errors.ts)
- [packages/api/src/mcp/mcpConfig.ts](packages/api/src/mcp/mcpConfig.ts)
- [packages/api/src/mcp/oauth/handler.ts](packages/api/src/mcp/oauth/handler.ts)
- [packages/api/src/mcp/oauth/tokens.ts](packages/api/src/mcp/oauth/tokens.ts)
- [packages/api/src/mcp/oauth/types.ts](packages/api/src/mcp/oauth/types.ts)
- [packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts](packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts)
- [packages/api/src/mcp/types/index.ts](packages/api/src/mcp/types/index.ts)
- [packages/data-provider/specs/mcp.spec.ts](packages/data-provider/specs/mcp.spec.ts)
- [packages/data-provider/src/mcp.ts](packages/data-provider/src/mcp.ts)

</details>



The Model Context Protocol (MCP) in LibreChat provides a standardized architecture to integrate external model servers, transport layers, and associated tools. This page provides a high-level overview of how MCP servers are managed, how connections and transport handlers are established, the OAuth and credential mechanisms involved, and how MCP components are exposed in the user interface.

For deep technical details, refer to the child pages:
- [MCP Manager, Registry & Connections](#4.1)
- [MCP OAuth & Credential Flows](#4.2)
- [MCP in the Client UI](#4.3)

---

## MCP Manager, Registry & Connections

The core of the backend integration relies on `MCPManager` [packages/api/src/mcp/MCPManager.ts:139-143](), which extends `UserConnectionManager` [packages/api/src/mcp/UserConnectionManager.ts]() to coordinate both application-level and user-specific connections. Server definitions are parsed and resolved via `MCPServersRegistry` [packages/api/src/mcp/registry/MCPServersRegistry.ts](), supporting static configurations from `librechat.yaml` as well as dynamic database-backed server instances.

When connections are required, `MCPConnectionFactory` [packages/api/src/mcp/MCPConnectionFactory.ts:91-95]() handles transport setup, initialization timeouts, capabilities negotiation, SSRF protections, and retry logic. The underlying transport is encapsulated by `MCPConnection` [packages/api/src/mcp/connection.ts](), which manages protocol communication (Stdio, SSE, WebSocket, or Streamable HTTP) and tool discovery.

For details, see [MCP Manager, Registry & Connections](#4.1).

### MCP Server Management and Connection Architecture

```mermaid
graph TD
    YAML["librechat.yaml / Admin Config"] --> Registry["MCPServersRegistry"]
    Registry --> Manager["MCPManager [packages/api/src/mcp/MCPManager.ts]"]
    Manager --> Factory["MCPConnectionFactory [packages/api/src/mcp/MCPConnectionFactory.ts]"]
    Factory --> Conn["MCPConnection [packages/api/src/mcp/connection.ts]"]
    Conn --> Server["External MCP Server"]
    Server --> Conn
    Conn --> Manager
```
Sources:
- [packages/api/src/mcp/MCPManager.ts:139-143]()
- [packages/api/src/mcp/MCPConnectionFactory.ts:91-95]()
- [packages/api/src/mcp/connection.ts]()
- [packages/api/src/mcp/UserConnectionManager.ts]()
- [packages/api/src/mcp/registry/MCPServersRegistry.ts]()

---

## MCP OAuth & Credential Flows

When MCP servers enforce authentication, `MCPOAuthHandler` [packages/api/src/mcp/oauth/handler.ts:67-68]() orchestrates discovery, client registration, and authorization code exchanges. Retrieved credentials and tokens are securely managed through `MCPTokenStorage` [packages/api/src/mcp/oauth/tokens.ts](), supporting automated silent token refreshes and On-Behalf-Of (OBO) token exchanges.

Flow state transitions and anti-CSRF protections are maintained using the application flow manager infrastructure, ensuring safe callback handling and credential binding across requests.

For details, see [MCP OAuth & Credential Flows](#4.2).

### OAuth Authentication and Credential Flow Architecture

```mermaid
graph TD
    Req["Tool Execution Request"] --> Manager["MCPManager [packages/api/src/mcp/MCPManager.ts]"]
    Manager --> Factory["MCPConnectionFactory [packages/api/src/mcp/MCPConnectionFactory.ts]"]
    Factory --> Handler["MCPOAuthHandler [packages/api/src/mcp/oauth/handler.ts]"]
    Handler --> Storage["MCPTokenStorage [packages/api/src/mcp/oauth/tokens.ts]"]
    Storage --> Factory
    Factory --> Conn["MCPConnection [packages/api/src/mcp/connection.ts]"]
```
Sources:
- [packages/api/src/mcp/oauth/handler.ts:67-68]()
- [packages/api/src/mcp/MCPConnectionFactory.ts:91-95]()
- [packages/api/src/mcp/oauth/tokens.ts]()
- [packages/api/src/mcp/MCPManager.ts:139-143]()
- [packages/api/src/mcp/connection.ts]()

---

## MCP in the Client UI

Client-side integration exposes server statuses, tool selectors (`MCPSelect`, `ToolsDropdown`), and server builder dialogs through React components and hooks like `useMCPServerManager`.

The frontend communicates with the backend via the `/api/mcp/tools` REST router [api/server/routes/mcp.js:127-129](), fetching normalized tool definitions that are integrated directly into the agent execution loop and plugin controller services [api/server/services/MCP.js]().

For details, see [MCP in the Client UI](#4.3).

### Client UI and API Tool Discovery Integration

```mermaid
graph TD
    UI["Client UI useMCPServerManager"] --> Route["GET /api/mcp/tools [api/server/routes/mcp.js]"]
    Route --> Svc["getMCPTools [api/server/controllers/mcp.js]"]
    Svc --> MCPService["resolveAllMcpConfigs [api/server/services/MCP.js]"]
    MCPService --> Manager["MCPManager [packages/api/src/mcp/MCPManager.ts]"]
```
Sources:
- [api/server/routes/mcp.js:127-129]()
- [api/server/controllers/mcp.js:135-136]()
- [api/server/services/MCP.js:161-163]()
- [packages/api/src/mcp/MCPManager.ts:139-143]()

---

