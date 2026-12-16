<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 6 App Connections & Vault Integration · fetched 2026-11-16 -->

# App Connections & Vault Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/channel-adapter/src/mirror.ts](apps/channel-adapter/src/mirror.ts)
- [packages/api/src/apps/app-permissions/index.ts](packages/api/src/apps/app-permissions/index.ts)
- [packages/api/src/apps/registry.ts](packages/api/src/apps/registry.ts)
- [packages/api/src/lib/app-origin.test.ts](packages/api/src/lib/app-origin.test.ts)
- [packages/api/src/lib/app-origin.ts](packages/api/src/lib/app-origin.ts)
- [packages/api/src/lib/request-origin.ts](packages/api/src/lib/request-origin.ts)
- [packages/api/src/routes/apps-callback-origin.test.ts](packages/api/src/routes/apps-callback-origin.test.ts)
- [packages/api/src/routes/apps.ts](packages/api/src/routes/apps.ts)

</details>



The **App Connections & Vault Integration** subsystem manages high-level authentication, third-party authorization lifecycles (such as OAuth 2.0 flows, token refreshes, and app permissions), and on-demand credential fetching from external vaults like Bitwarden or 1Password. 

The architecture bridges user-facing management workflows in the Next.js dashboard and Hono API control plane with high-performance runtime credential injection in the Rust gateway.

### System Overview

Credential sources extend beyond raw static secrets to include managed application connections and external vault references. The TypeScript API registry defines application metadata, permissions, and routing, while the gateway enforces request-time interception and credential injection.

#### Natural Language to Code Entity Map

| Concept | Code Entity | Responsibility |
|:---|:---|:---|
| **App Catalog** | `getApps()` | Central registry of all supported client-safe integrations (`AppDefinition`) [packages/api/src/apps/registry.ts:125-128](). |
| **App Routes** | `appRoutes()` | Hono control plane handlers for listing, managing, and connecting apps [packages/api/src/routes/apps.ts:78-80](). |
| **Origin Resolver** | `getAppOrigin()` / `getApiCallbackOrigin()` | Derives correct redirect and dashboard origins across single-host and split-host topologies [packages/api/src/lib/request-origin.ts:30-56](). |
| **Permission Registry** | `getAppPermissionDefinition()` | Maps providers to fine-grained tool catalogs and permission levels [packages/api/src/apps/app-permissions/index.ts:82-84](). |

```mermaid
graph TD
    subgraph "TypeScript API Space"
        Registry["registry.ts: getApps()"] --> AppDef["AppDefinition (e.g. github, slack, stripe)"]
        Routes["apps.ts: appRoutes()"] --> ConnSvc["connection-service.ts"]
        Origin["request-origin.ts: getApiCallbackOrigin()"] --> OAuth["OAuth State & Handshake"]
    end

    subgraph "Database Space"
        DB[("Prisma DB: AppConfig / Connection")]
    end

    ConnSvc -. "Queries/Mutates" .-> DB
    AppDef -. "Metadata & Scopes" .-> Routes
```
Sources: [packages/api/src/apps/registry.ts:125-128](), [packages/api/src/routes/apps.ts:78-80](), [packages/api/src/lib/request-origin.ts:30-56](), [packages/api/src/apps/app-permissions/index.ts:82-84]()

---

### OAuth App Connections

OAuth connections allow agents to access third-party services using delegated user identities. OneCLI supports a **Bring Your Own Credentials (BYOC)** model, allowing operators to supply custom OAuth client IDs and secrets.

The API control plane handles authorization handshakes, validates cryptographically signed OAuth states, and manages token storage [packages/api/src/routes/apps.ts:163-185](). Origin resolution helpers like `getApiCallbackOrigin` and `getAppOrigin` ensure that OAuth redirects function correctly even in split-host deployments where the API server and Next.js dashboard run on separate domains [packages/api/src/lib/request-origin.ts:30-56]().

For detailed information on the OAuth authorize/callback flows, signed state verification, and UI integration, see [OAuth App Connections](#6.1).

Sources: [packages/api/src/routes/apps.ts:163-185](), [packages/api/src/lib/request-origin.ts:30-56]()

---

### App Registry & Permission Catalogs

The application registry provides a centralized catalog of supported providers—including GitHub, GitLab, Google Workspace, Slack, Notion, and Stripe—along with their connection requirements and brand assets [packages/api/src/apps/registry.ts:64-123](). 

Each provider is paired with an app-permission catalog that defines granular tool groups and host patterns [packages/api/src/apps/app-permissions/index.ts:86-88](). These definitions govern what outbound requests the Rust gateway can intercept and modify.

For detailed provider definitions, tool catalogs, and host pattern matching, see [App Registry & Permission Catalogs](#6.2).

Sources: [packages/api/src/apps/registry.ts:64-123](), [packages/api/src/apps/app-permissions/index.ts:86-88]()

---

### Vault Integration (Bitwarden / 1Password)

For enterprises requiring external secret management, OneCLI supports direct integration with password managers such as Bitwarden and 1Password. Rather than storing plain or encrypted secrets in the local PostgreSQL database, the system fetches credentials on demand.

The gateway delegates credential resolution to an internal service layer when encountering vault-backed references in outbound proxy requests. 

For setup instructions, pairing procedures, and gateway fetch semantics, see [Vault Integration (Bitwarden / 1Password)](#6.3). References also include `docs/vault-integration.md`.

Sources: [packages/api/src/routes/apps.ts:78-198]()

---

### Connection Management Infrastructure

The dashboard and API control plane expose unified endpoints for inspecting active connections, toggling application availability, and auditing credential usage.

```mermaid
graph LR
    subgraph "Control Plane"
        UI["Next.js Dashboard"] -->|Server Actions| Hono["packages/api/src/routes/apps.ts"]
        Hono --> DB[("Prisma: Connection & AppConfig")]
    end

    subgraph "Execution Plane"
        Gateway["Rust Gateway Proxy"] -->|On-Demand Fetch| Hono
        Gateway -->|Credential Injection| Upstream["Third-Party APIs"]
    end

    DB -.-> Gateway
```
Sources: [packages/api/src/routes/apps.ts:78-198]()

| Component | Responsibility | Source |
|:---|:---|:---|
| `appRoutes` | Hono route definitions for listing apps, connections, and managing states. | [packages/api/src/routes/apps.ts:78-80]() |
| `getRequestOrigin` | Resolves the public scheme and host from incoming requests or proxies. | [packages/api/src/lib/request-origin.ts:30-34]() |
| `getApiCallbackOrigin` | Determines the precise `/v1` OAuth redirect origin across topologies. | [packages/api/src/lib/request-origin.ts:52-56]() |
| `permissionRegistry` | Maps provider identifiers to fine-grained tool and host permission sets. | [packages/api/src/apps/app-permissions/index.ts:76-80]() |

Sources: [packages/api/src/routes/apps.ts:78-198](), [packages/api/src/lib/request-origin.ts:30-56](), [packages/api/src/apps/app-permissions/index.ts:76-80]()

---

