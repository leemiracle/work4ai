<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 15 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/api-reference/api-keys.mdx](docs-site/content/docs/api-reference/api-keys.mdx)
- [src/artifact-sdk/browser-sdk.ts](src/artifact-sdk/browser-sdk.ts)
- [src/artifact-sdk/index.ts](src/artifact-sdk/index.ts)
- [src/artifact-sdk/localtunnel.d.ts](src/artifact-sdk/localtunnel.d.ts)
- [src/artifact-sdk/port.ts](src/artifact-sdk/port.ts)
- [src/artifact-sdk/server.ts](src/artifact-sdk/server.ts)
- [src/artifact-sdk/tunnel.ts](src/artifact-sdk/tunnel.ts)
- [src/be/migrations/028_api_key_tracking.sql](src/be/migrations/028_api_key_tracking.sql)
- [src/be/migrations/095_api_key_rate_limit_windows.sql](src/be/migrations/095_api_key_rate_limit_windows.sql)
- [src/commands/artifact.ts](src/commands/artifact.ts)
- [src/http/api-keys.ts](src/http/api-keys.ts)
- [src/tests/api-key-tracking.test.ts](src/tests/api-key-tracking.test.ts)
- [src/tests/artifact-sdk.test.ts](src/tests/artifact-sdk.test.ts)
- [src/tests/codex-rate-limit-parse.test.ts](src/tests/codex-rate-limit-parse.test.ts)
- [src/tests/rate-limit-event.test.ts](src/tests/rate-limit-event.test.ts)
- [src/utils/credentials.test.ts](src/utils/credentials.test.ts)
- [src/utils/credentials.ts](src/utils/credentials.ts)
- [src/utils/pretty-print.ts](src/utils/pretty-print.ts)
- [ui/src/pages/api-keys/page.tsx](ui/src/pages/api-keys/page.tsx)

</details>



This page provides an overview of the advanced and experimental capabilities within the `agent-swarm` platform. These features extend the core agent orchestration logic with robust credential management, interactive web content delivery, and experimental payment/authentication modules.

For detailed implementation guides, refer to the following child pages:
*   **[Credential and API Key Management](#15.1)** — Deep dive into the credential pool system, rate-limit tracking, and rotation logic.
*   **[Artifact SDK and Pages](#15.2)** — Technical details on serving agent-generated web content and using the Browser SDK.
*   **[x402 Payments and SSO](#15.3)** — Documentation for the experimental micropayment module and OIDC-based SSO.

---

## Credential Pool System

The platform implements a sophisticated credential management system designed to handle large-scale agent operations across multiple LLM providers. Instead of single static keys, the system supports **Credential Pools**: comma-separated lists of API keys or OAuth tokens provided via environment variables [src/utils/credentials.ts:4-11]().

### Key Features
*   **Provider-Aware Selection**: The system filters available credentials based on the active harness provider (e.g., `claude`, `pi`, `codex`) [src/utils/credentials.ts:24-30]().
*   **Rate-Limit Awareness**: The `selectCredential` function prioritizes indices that are not currently marked as rate-limited in the database [src/utils/credentials.ts:110-151]().
*   **Usage Tracking**: Every key usage is recorded in the `api_key_status` table, tracking total usage counts and cost aggregation [src/http/api-keys.ts:18-38]().
*   **Telemetry Integration**: The system parses provider-specific error messages (such as Codex "Try again at..." messages) to automatically calculate and enforce cooldown periods [src/tests/codex-rate-limit-parse.test.ts:9-17]().

### Code Mapping: Credential Space
The following diagram bridges the environment configuration to the internal selection logic.

**Credential Selection Flow**
```mermaid
graph TD
    ENV["Environment Variables (e.g., ANTHROPIC_API_KEY)"] -- "Comma-separated string" --> SC["selectCredential() in src/utils/credentials.ts"]
    SC -- "Filters by" --> DB_AVAIL["getAvailableKeyIndices() in src/be/db.ts"]
    DB_AVAIL -- "Checks" --> DB_TABLE["api_key_status table"]
    SC -- "Returns" --> CS["CredentialSelection Object"]
    CS -- "Used by" --> RUNNER["Agent Runner / Harness"]
```
Sources: [src/utils/credentials.ts:110-162](), [src/be/db.ts:10-16](), [src/http/api-keys.ts:93-111]()

For details, see [Credential and API Key Management](#15.1).

---

## Artifact SDK and Pages

The **Artifact SDK** allows agents to generate and serve interactive web content (HTML/JS/JSON) directly from their execution environment. This is achieved through a combination of local tunneling and a specialized Browser SDK.

### Components
*   **Artifact Server**: A Hono-based server instance created via `createArtifactServer` that manages static file serving or custom Hono apps [src/artifact-sdk/server.ts:48-53]().
*   **Localtunnel Integration**: Automatically exposes local artifact ports to the public internet via secure subdomains, registered in the system's service registry [src/artifact-sdk/server.ts:132-159]().
*   **Browser SDK**: A client-side library (`SwarmSDK`) injected into artifacts at `/@swarm/sdk.js` that allows the web content to communicate back to the Swarm API via a secure proxy [src/artifact-sdk/server.ts:56-59](), [src/tests/artifact-sdk.test.ts:61-84]().

### Artifact Management CLI
Users can manage artifacts using the `agent-swarm artifact` command:
*   `serve`: Launches a directory or script as an artifact [src/commands/artifact.ts:45-71]().
*   `list`: Queries the service registry for active public URLs [src/commands/artifact.ts:141-185]().
*   `stop`: Tears down the server and closes the tunnel [src/commands/artifact.ts:193-248]().

**Artifact Infrastructure Architecture**
```mermaid
graph LR
    subgraph "Agent Container"
        AS["createArtifactServer()"]
        H["Hono App / Static Files"]
        SDK["/@swarm/sdk.js"]
    end
    subgraph "Network"
        LT["localtunnel / Tunnel"]
        PROXY["/@swarm/api/* Proxy"]
    end
    subgraph "External"
        USER["Browser / Dashboard"]
        MCP["MCP / Swarm API"]
    end

    AS --> H
    H --> SDK
    AS -- "Registers" --> LT
    LT -- "Exposes" --> USER
    SDK -- "Calls" --> PROXY
    PROXY -- "Forwards to" --> MCP
```
Sources: [src/artifact-sdk/server.ts:48-93](), [src/commands/artifact.ts:12-23](), [src/tests/artifact-sdk.test.ts:98-108]()

For details, see [Artifact SDK and Pages](#15.2).

---

## Experimental Features

The platform includes several experimental modules currently in development or early-access status.

### x402 Payments
The `x402` module implements an experimental micropayment system for handling `HTTP 402 Payment Required` responses. It supports:
*   **Pluggable Signers**: Support for Openfort and viem-based Ethereum signers.
*   **Spending Tracker**: Monitoring agent expenditure against defined budgets.

### SSO and OAuth
*   **SSO Add-on**: Support for `oauth2-proxy` integration to provide OIDC-compliant authentication for the dashboard and API.
*   **Codex OAuth**: Specialized handling for OpenAI Codex OAuth tokens within the credential pool, including token storage and refresh logic [src/utils/credentials.ts:9-30]().

For details, see [x402 Payments and SSO](#15.3).

---
**Sources:**
* [src/utils/credentials.ts:1-162]()
* [src/artifact-sdk/server.ts:1-180]()
* [src/commands/artifact.ts:1-250]()
* [src/http/api-keys.ts:1-190]()
* [src/tests/artifact-sdk.test.ts:1-113]()

---

