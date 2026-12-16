<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 15 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>



Multica features a decentralized and extensible plugin system designed to augment AI agents with specialized skills, surfaces, and remote tool capabilities. Plugins are defined by a structured manifest (`multica.plugin.json`) and can contribute logic ranging from local instruction sets (Skills) to complex integrations with third-party services via the Model Context Protocol (MCP).

As a parent page, this document provides a high-level overview of the plugin architecture, management UI, and extension points. For deep technical specifications, see child pages [Plugin Manifest and Contract](#15.1) and [Remote MCP and Example Plugins](#15.2).

## Overview and Architecture

The plugin system allows developers to package and distribute agent enhancements and UI extensions securely. The backend manages plugin lifecycles through a catalog supporting versioning and cryptographic trust tiers using Ed25519 signatures.

**Plugin Contribution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Request"]
        SkillDesc["Skill Instructions"]
    end

    subgraph "Code Entity Space"
        Manifest["PluginPackageSchema (Manifest) [packages/core/api/schemas.ts:71-74]"]
        PluginInstall["PluginInstallationSchema (Installed Plugin) [packages/core/api/schemas.ts:139-156]"]
        MCPTool["PluginMCPTool (Tool Definition) [packages/core/api/schemas.ts:224-230]"]
        AgentRuntime["AgentRuntime (Agent Execution Environment) [packages/core/types/agent.ts:94]"]
        
        Manifest -- "Defines" --> PluginInstall
        PluginInstall -- "Contributes" --> MCPTool
        MCPTool -- "Invoked By" --> AgentRuntime
    end

    UserIntent --> AgentRuntime
    SkillDesc --> Manifest
```
Sources: [packages/core/api/schemas.ts:71-74](), [packages/core/api/schemas.ts:139-156](), [packages/core/api/schemas.ts:224-230](), [packages/core/types/agent.ts:94]()

For details on the manifest format, signature verification, and the `packages/plugin-sdk`, see [Plugin Manifest and Contract](#15.1).

## Remote MCP and Tool Discovery

Plugins can define endpoints that the Multica backend connects to via streamable HTTP transport. This enables agents to discover and invoke tools dynamically based on endpoint policies and tool intent risk levels. The `DaemonCapabilityRemoteMCPV1` capability indicates daemon support for this feature [server/pkg/protocol/messages.go:10]().

*   **Discovery**: The system polls remote servers to identify available `PluginMCPTool` definitions and schema digests [packages/core/api/schemas.ts:224-230]().
*   **Authentication**: Supports OAuth flows and token issuance via `PluginTokenIssue` [packages/core/api/schemas.ts:216-220]().
*   **Security**: Enforces endpoint policies and approval requirements to restrict unauthorized actions.

For implementation details on remote transports and authoring guides, see [Remote MCP and Example Plugins](#15.2).

Sources: [packages/core/api/schemas.ts:216-230](), [server/pkg/protocol/messages.go:10]()

## Plugin Management UI and Catalog

Users interact with plugins through the workspace settings, managing installations, configuration fields, and action history.

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Catalog** | `PluginPackageListResponseSchema` | List of available plugins with metadata [packages/core/api/schemas.ts:71-74](). |
| **Installation** | `PluginInstallationSchema` | The state and configuration of a plugin within a workspace [packages/core/api/schemas.ts:139-156](). |
| **Tooling** | `PluginMCPTool` | Metadata for individual tools contributed by a plugin [packages/core/api/schemas.ts:224-230](). |
| **Invocations** | `PluginInvocationSchema` | History of plugin-triggered actions, errors, and latency [packages/core/api/schemas.ts:199-211](). |

Sources: [packages/core/api/schemas.ts:71-74](), [packages/core/api/schemas.ts:139-156](), [packages/core/api/schemas.ts:199-211](), [packages/core/api/schemas.ts:224-230]()

## System Integration

The backend exposes a dedicated plugin bridge router (`pluginBridgePrefix`) to handle Action API calls and surface routing securely from client views [server/cmd/server/router.go:61](). The `X-Multica-Plugin-Installation` header is used to identify the plugin making the request [server/cmd/server/router.go:86-87](). The `registerPluginActionRoutes` function defines the API endpoints available to plugins [server/cmd/server/router.go:106-115]().

**API Plugin Interaction**
```mermaid
graph LR
    subgraph "Frontend"
        UI["SettingsPluginsUI"]
        Client["ApiClient [packages/core/api/client.ts]"]
    end

    subgraph "Backend"
        Router["ChiRouter [server/cmd/server/router.go]"]
        BridgePrefix["pluginBridgePrefix '/api/plugin-bridge/v1' [server/cmd/server/router.go:61]"]
        PluginActionRoutes["registerPluginActionRoutes [server/cmd/server/router.go:106-115]"]
        Handler["handler.Handler [server/internal/handler/handler.go]"]
    end

    UI --> Client
    Client -- "GET /api/plugins" --> Router
    Client -- "X-Multica-Plugin-Installation Header [server/cmd/server/router.go:86-87]" --> BridgePrefix
    BridgePrefix -- "Routes to" --> PluginActionRoutes
    PluginActionRoutes --> Handler
```
Sources: [server/cmd/server/router.go:61](), [server/cmd/server/router.go:86-87](), [server/cmd/server/router.go:106-115]()

---

## Child Pages

*   [Plugin Manifest and Contract](#15.1) — Detailed specification of `multica.plugin.json`, `pkg/plugincontract`, Ed25519 signature verification, and plugin-bridge Action APIs.
*   [Remote MCP and Example Plugins](#15.2) — Guide to remote MCP transport, OAuth flows, tool intent risk levels, and reference implementations like `hello-panel` and `deploy-sentinel`.

---

