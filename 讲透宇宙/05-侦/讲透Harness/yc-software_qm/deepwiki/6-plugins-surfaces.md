<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 6 Plugins & Surfaces · fetched 2026-11-13 -->

# Plugins & Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/templates/fly/portal.toml](cli/templates/fly/portal.toml)
- [deploy/portal/fly.toml](deploy/portal/fly.toml)
- [deploy/stacks/acme/.env.example](deploy/stacks/acme/.env.example)
- [plugins/portal/README.md](plugins/portal/README.md)
- [plugins/portal/src/index.ts](plugins/portal/src/index.ts)
- [plugins/portal/test/entry.test.ts](plugins/portal/test/entry.test.ts)
- [plugins/portal/test/local-auth-bypass.test.ts](plugins/portal/test/local-auth-bypass.test.ts)
- [plugins/portal/test/playground.test.ts](plugins/portal/test/playground.test.ts)
- [plugins/portal/test/router.test.ts](plugins/portal/test/router.test.ts)

</details>



The QM architecture separates the headless core runtime from the user-facing surfaces. While the core handles the agent loop, session management, and security policy, the **Plugins & Surfaces** layer provides the human interface. These surfaces connect to the core over HTTP using a signed API client, allowing them to be deployed as independent services or managed as in-process extensions.

The primary surfaces include a Slack integration for conversational work, a Web UI for deep session management, an Admin panel for governance, and a Portal/Auth broker for identity and routing [plugins/portal/README.md:3-7]().

### Plugin Connectivity & Chassis

All plugins share a common plumbing layer called the `chassis`. This package provides the sanctioned helpers for plugin↔core communication, including the source-auth signer and the signed core-client [plugins/portal/src/index.ts:42-45](). Plugins are designed to be optional in that the core can function headlessly, but in practice, most deployments enable at least one surface to interact with the agent [plugins/portal/README.md:3-13]().

| Plugin | Type | Primary Role |
| :--- | :--- | :--- |
| **Slack** | In-process / Socket | Conversational interface in Slack channels and DMs. |
| **Web UI** | SPA (Vite/Lit) | Rich browser-based agent interface and resource management [plugins/portal/README.md:11-13](). |
| **Admin** | SPA (Vite/Lit) | Governance, observability, and organizational policy control [plugins/portal/README.md:11-13](). |
| **Portal** | Reverse Proxy | Public-facing entry point with OIDC sign-in and routing [plugins/portal/README.md:1-7](). |
| **Auth Broker** | Service | Magic-link OIDC provider for standalone deployments [plugins/portal/README.md:54-56](). |
| **Chassis** | Library (`plugins/chassis`) | Shared HTTP helpers, router, core-client, and portal identity minting [plugins/portal/src/index.ts:42-46](). |

**Sources:** [plugins/portal/README.md:1-13](), [plugins/portal/src/index.ts:42-46]()

---

### System Architecture: Core to Surfaces

The following diagram illustrates how the various surfaces relate to the Core and persistence layer through the Portal proxy and chassis helpers.

**Surface Connectivity Architecture**
```mermaid
graph TD
  subgraph "User Surfaces"
    Slack["SlackPlugin"]
    WebUI["WebUiSpa"]
    Admin["AdminSpa"]
  end

  subgraph "Core Runtime"
    API["FastifyServer"]
    Orchestrator["AgentOrchestrator"]
  end

  subgraph "Infrastructure"
    Portal["PortalProxyServer"]
    Broker["AuthBrokerService"]
    DB[("PostgresDb")]
  end

  Slack -- "InternalClient" --> API
  WebUI -- "HttpSourceAuth" --> Portal
  Admin -- "HttpSourceAuth" --> Portal
  Portal -- "ReverseProxy" --> API
  Portal -- "OidcAuth" --> Broker
  API -- "DurableStore" --> DB
  API <--> Orchestrator
```
**Sources:** [plugins/portal/README.md:19-34](), [plugins/portal/src/index.ts:1-62]()

---

### Plugin Overviews & Child Pages

#### [Slack Plugin](#6.1)
The Slack plugin allows users to interact with the agent directly within their existing workspace. It utilizes Slack's Socket Mode and the Bolt framework to handle events. It maps Slack identities to core principals and handles complex interactions like approval cards for gated tool calls and multi-threaded conversation routing.
*For details, see [Slack Plugin](#6.1).*

#### [Web UI Plugin](#6.2)
The Web UI is a Lit-based single-page application that provides a high-fidelity interface for managing sessions. Beyond simple chat, it offers dedicated views for managing the "Agent Computer" assets: skills, memory, files, crons, deployments, and connectors. It communicates with the core via a streaming API to provide real-time markdown responses.
*For details, see [Web UI Plugin](#6.2).*

#### [Admin Plugin](#6.3)
The Admin surface is the governance hub for the organization. It allows administrators to manage the security posture, view audit logs, and oversee the organization's control systems. It provides deep observability into system health, including metrics, error logs, and active deployments across all scopes.
*For details, see [Admin Plugin](#6.3).*

#### [Portal & Auth Broker](#6.4)
The Portal acts as the secure gateway for the web-based surfaces. It handles OIDC authentication and routes traffic to the appropriate plugin based on the URL path [plugins/portal/README.md:19-34](). In environments without an external identity provider, the Auth Broker provides a built-in magic-link email transport to verify users [plugins/portal/README.md:54-56]().
*For details, see [Portal & Auth Broker](#6.4).*

#### [Plugin Chassis (Shared Plugin Runtime)](#6.5)
The shared chassis package (`plugins/chassis`) provides standard HTTP utilities, routers, core-client bindings, claims handling, portal identity validation, source-auth signing, error formatting, and security quarantine used across all plugin implementations [plugins/portal/src/index.ts:42-54]().
*For details, see [Plugin Chassis (Shared Plugin Runtime)](#6.5).*

**Sources:** [plugins/portal/README.md:19-34](), [plugins/portal/src/index.ts:42-54]()

---

### Code Entity Mapping

This diagram bridges natural language subsystem descriptions to exact code entities and module identifiers within the repository.

**Code Entity Mapping for Portal and Chassis**
```mermaid
graph LR
  subgraph "plugins/portal"
    PortalIdx["plugins/portal/src/index.ts"]
    PortalProxy["plugins/portal/src/proxy.ts"]
    PortalOidc["plugins/portal/src/oidc.ts"]
  end

  subgraph "plugins/chassis"
    ChassisClient["plugins/chassis/src/core-client.ts"]
    ChassisClaims["plugins/chassis/src/claims.ts"]
    ChassisIdentity["plugins/chassis/src/portal-identity.ts"]
    ChassisEnv["plugins/chassis/src/env.ts"]
  end

  subgraph "Core API"
    Server["src/index.ts"]
  end

  PortalIdx --> PortalProxy
  PortalIdx --> PortalOidc
  PortalIdx --> ChassisClient
  PortalIdx --> ChassisIdentity
  ChassisClient --> ChassisEnv
  PortalProxy -- "HTTP 6PN" --> Server
```
**Sources:** [plugins/portal/src/index.ts:1-61](), [plugins/portal/README.md:16-33]()

---

