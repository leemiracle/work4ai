<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 7 Integrations · fetched 2026-11-19 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/connectors-popover.tsx](apps/x/apps/renderer/src/components/connectors-popover.tsx)
- [apps/x/apps/renderer/src/components/google-client-id-modal.tsx](apps/x/apps/renderer/src/components/google-client-id-modal.tsx)
- [apps/x/apps/renderer/src/hooks/useOAuth.ts](apps/x/apps/renderer/src/hooks/useOAuth.ts)
- [apps/x/packages/core/src/auth/providers.ts](apps/x/packages/core/src/auth/providers.ts)
- [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts](apps/x/packages/core/src/knowledge/fireflies-client-factory.ts)
- [apps/x/packages/core/src/knowledge/google-client-factory.ts](apps/x/packages/core/src/knowledge/google-client-factory.ts)

</details>



This page provides a high-level overview of how Rowboat integrates with external services, protocols, and third-party platforms. Rowboat uses a modular architecture to support diverse data sources and toolkits across its Desktop, Web, and CLI applications.

For detailed configuration and deep dives into specific integration types, refer to the child pages:
- [OAuth and Connected Accounts](#7.1) — OAuth providers and PKCE flow, token storage/refresh, Google client factory and custom client IDs, Fireflies client, deeplink callbacks, connected-accounts settings, and google-setup guide.
- [MCP and Composio](#7.2) — MCP server configuration and tool discovery, mcp.json, the Composio client and toolkits, and tool-connection UI.
- [Messaging Channels and Mobile](#7.3) — Channels service and bridge, WhatsApp/Telegram transports, mobile channel settings, the standalone Rowboat server (RPC channels, pairing, ws hub, encryption) and the Expo mobile client.
- [Built-in Browser](#7.4) — Isolated browser view in the main process, browser IPC and control schema, tab rail, extensions, and the Chrome extension capture server.

## Integration Architecture

The following diagram bridges high-level service concepts to the specific code entities responsible for managing them, specifically highlighting the factory patterns and handler logic used in the Desktop and Core packages.

### Logic Flow: Natural Language to Code Entity

```mermaid
graph TD
    subgraph "External_Protocols"
        ["Google_Workspace"]
        ["Fireflies_ai"]
        ["Microsoft_Graph"]
        ["Model_Context_Protocol"]
        ["Composio_Platform"]
    end

    subgraph "Core_Integration_Logic"
        ["sync_gmail.ts"]
        ["sync_calendar.ts"]
        ["GoogleClientFactory"]
        ["FirefliesClientFactory"]
        ["FSOAuthRepo"]
        ["composioClient"]
    end

    subgraph "Desktop_Application_Main"
        ["oauth-handler.ts"]
        ["composio-handler.ts"]
        ["auth-server.ts"]
    end

    subgraph "Desktop_UI_Renderer"
        ["ConnectorsPopover"]
        ["useOAuth"]
        ["useConnectors"]
        ["GoogleClientIdModal"]
    end

    ["Google_Workspace"] --> ["sync_gmail.ts"]
    ["Fireflies_ai"] --> ["FirefliesClientFactory"]
    ["sync_gmail.ts"] --> ["GoogleClientFactory"]
    
    ["GoogleClientFactory"] --> ["FSOAuthRepo"]
    ["FirefliesClientFactory"] --> ["FSOAuthRepo"]
    
    ["ConnectorsPopover"] --> ["useConnectors"]
    ["ConnectorsPopover"] --> ["GoogleClientIdModal"]
    ["GoogleClientIdModal"] --> ["useOAuth"]
    ["useOAuth"] -- "ipc:oauth:connect" --> ["oauth-handler.ts"]
    ["oauth-handler.ts"] --> ["auth-server.ts"]
    ["composio-handler.ts"] --> ["composioClient"]
```
Sources: [apps/x/packages/core/src/knowledge/google-client-factory.ts:37-53](), [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:17-27](), [apps/x/apps/renderer/src/hooks/useOAuth.ts:58-75](), [apps/x/apps/renderer/src/components/connectors-popover.tsx:151-162]()

## Core Integration Types

### 1. Knowledge Sync Services
Rowboat Desktop synchronizes data from personal productivity tools into a local knowledge graph. These services utilize specialized client factories to manage token lifecycles and API authentication.

| Service | Client Factory | Primary Purpose |
|---------|----------------|-----------------|
| **Gmail** | `GoogleClientFactory` | Syncs email threads via Google SDK. Supports `byok` and `rowboat` modes. [apps/x/packages/core/src/knowledge/google-client-factory.ts:22-22]() |
| **Calendar** | `GoogleClientFactory` | Syncs events and attached Google Docs. [apps/x/packages/core/src/knowledge/google-client-factory.ts:77-92]() |
| **Fireflies** | `FirefliesClientFactory` | Fetches meeting transcripts via an MCP client. [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:17-27]() |
| **Microsoft** | `FSOAuthRepo` | Handles Entra ID / Graph API scopes for Mail and Calendars. [apps/x/packages/core/src/auth/providers.ts:107-136]() |

Sources: [apps/x/packages/core/src/knowledge/google-client-factory.ts:22-22](), [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:17-27](), [apps/x/packages/core/src/auth/providers.ts:107-136]()

### 2. Model Context Protocol (MCP)
MCP allows Rowboat to connect to standardized tool servers. The `FirefliesClientFactory` specifically implements an MCP `Client` using `StreamableHTTPClientTransport` to communicate with the Fireflies MCP endpoint.

- **Endpoint:** `https://api.fireflies.ai/mcp` [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:11-11]()
- **Transport:** Uses `StreamableHTTPClientTransport` for server communication. [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:2-2]()

For details, see [MCP and Composio](#7.2).

### 3. Composio Toolkits
Composio acts as a bridge to hundreds of third-party apps like Slack and GitHub. 
- **API Management:** In the Desktop application, users set API keys which are stored in `composio.json`.
- **Managed Auth:** Rowboat can use `use_composio_managed_auth` to simplify toolkit connections.
- **UI Integration:** The `ConnectorsPopover` provides a centralized interface for connecting both standard OAuth providers and Composio-backed tools. [apps/x/apps/renderer/src/components/connectors-popover.tsx:180-196]()

For details, see [MCP and Composio](#7.2).

### 4. OAuth and Security
Rowboat implements a robust OAuth 2.0 flow using `oauth-handler.ts` in the Electron main process, supporting both "Bring Your Own Key" (BYOK) and managed modes.
- **Provider Discovery:** Configuration in `providers.ts` supports `issuer` discovery (OpenID Connect) and `static` endpoints (e.g., Microsoft). [apps/x/packages/core/src/auth/providers.ts:7-18]()
- **Client Registration:** Supports Static Client IDs (Google, Microsoft) and Dynamic Client Registration (DCR) (Fireflies, Rowboat). [apps/x/packages/core/src/auth/providers.ts:23-33]()
- **Persistence:** Connections and tokens are stored in `oauth.json` via the `FSOAuthRepo`.

For details, see [OAuth and Connected Accounts](#7.1).

## Code Entity Relationship: Connection Lifecycle

This diagram shows how a user's request to connect a service flows from the UI through IPC to the authentication logic and storage.

```mermaid
graph LR
    subgraph "Renderer_Process"
        ["ConnectorsPopover"]
        ["useOAuth"]
    end

    subgraph "Main_Process"
        ["oauth-handler.ts"]
        ["auth-server.ts"]
        ["composio-handler.ts"]
    end

    subgraph "Core_Library"
        ["providers.ts"]
        ["FSOAuthRepo"]
        ["composioClient"]
    end

    ["ConnectorsPopover"] -- "connect(provider)" --> ["useOAuth"]
    ["useOAuth"] -- "ipc:oauth:connect" --> ["oauth-handler.ts"]
    ["oauth-handler.ts"] -- "getProviderConfig" --> ["providers.ts"]
    ["oauth-handler.ts"] -- "createAuthServer" --> ["auth-server.ts"]
    ["oauth-handler.ts"] -- "upsert" --> ["FSOAuthRepo"]
    ["ConnectorsPopover"] -- "setApiKey" --> ["composio-handler.ts"]
    ["composio-handler.ts"] -- "saveConfig" --> ["composioClient"]
```
Sources: [apps/x/apps/renderer/src/hooks/useOAuth.ts:58-75](), [apps/x/packages/core/src/auth/providers.ts:62-106]()

## Configuration and Providers

The system supports a variety of predefined OAuth providers. The configuration for these is centralized in `providers.ts`.

| Provider | Discovery Mode | Client Mode | Default Scopes |
|----------|----------------|-------------|----------------|
| `google` | `issuer` | `static` | Gmail Modify, Calendar Events, Drive File [apps/x/packages/core/src/auth/providers.ts:77-93]() |
| `fireflies-ai` | `issuer` | `dcr` | Profile, Email [apps/x/packages/core/src/auth/providers.ts:94-106]() |
| `microsoft` | `static` | `static` | Graph: User.Read, Mail.ReadWrite, Calendars.Read [apps/x/packages/core/src/auth/providers.ts:107-136]() |
| `rowboat` | `issuer` | `dcr` | OpenID, Email, Profile [apps/x/packages/core/src/auth/providers.ts:63-76]() |

Sources: [apps/x/packages/core/src/auth/providers.ts:62-137]()

---

