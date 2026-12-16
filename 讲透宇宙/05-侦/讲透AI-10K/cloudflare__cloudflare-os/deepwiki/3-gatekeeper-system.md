<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/cloudflare-os · page 3 Gatekeeper System · fetched 2026-11-19 -->

# Gatekeeper System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/src/email.ts](packages/gatekeeper-email/src/email.ts)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/src/github.ts](packages/gatekeeper-github/src/github.ts)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/src/google.ts](packages/gatekeeper-google/src/google.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [packages/workshop-shared/src/gatekeeper.ts](packages/workshop-shared/src/gatekeeper.ts)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



The Gatekeeper system is the capability framework of Cloudflare OS. It provides a standardized interface for the Workshop to interact with external services (e.g., Google Workspace, GitHub, Slack) while maintaining a strict security boundary. Gatekeepers translate high-level agent intents into specific API actions, manage user credentials, and implement the human-in-the-loop approval pattern.

## High-Level Architecture

Gatekeepers are deployed as independent Workers applications that communicate with the Workshop via Cap'n Web RPC [packages/workshop-shared/src/gatekeeper.ts:14-17](). This isolation ensures that sensitive credentials (like OAuth tokens) never leave the Gatekeeper's environment.

The system follows a three-tier hierarchy of RPC interfaces:

| Tier | Interface | Responsibility |
| :--- | :--- | :--- |
| **Vendor** | `GatekeeperVendor` | Global metadata, account discovery, and starting the OAuth/connection flow [packages/workshop-shared/src/gatekeeper.ts:38-80](). |
| **User** | `GatekeeperUser` | Manages a specific user's identity and their granted resources for a service. |
| **Instance** | `Gatekeeper` | The active session used by an AI agent or Gadget to perform actions and read data. |

Sources: [packages/workshop-shared/src/gatekeeper.ts:14-80]()

### Entity Mapping: Logic to Code

The following diagram maps the conceptual "Natural Language" entities used by users to the specific "Code Space" entities and files that implement them.

**Diagram: Gatekeeper Entity Mapping**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["'The Google Connector'"]
    B["'My Connected Google Account'"]
    C["'The Agent's Access to my Gmail'"]
  end

  subgraph "Code Entity Space"
    A_C["GatekeeperVendor"]
    B_C["UserAccount"]
    C_C["GatekeeperSession"]

    A_F["google.ts"]
    B_F["UserAccount class"]
    C_F["GmailSession"]
  end

  A -- "Implemented by" --> A_C
  A_C -- "Defined in" --> A_F
  
  B -- "State managed by" --> B_C
  B_C -- "Defined in" --> A_F
  
  C -- "Capability via" --> C_C
  C_C -- "Logic in" --> C_F
```
Sources: [packages/workshop-shared/src/gatekeeper.ts:38-80](), [packages/gatekeeper-google/src/google.ts:1-40]()

## Core Concepts

### The Approval Queue Pattern
To prevent agents from performing unauthorized actions (like sending an email or deleting a repo), Gatekeepers use an **Approval Queue**.
1. **Submit**: The agent submits a proposed change.
2. **Review**: The action appears in the Workshop UI for the user to "Approve" or "Reject".
3. **Apply**: If approved, the Workshop executes the real API call.

Sources: [packages/workshop-shared/src/gatekeeper.ts:1-18]()

### Observer Strategies
Gatekeepers provide "Observations" to the agent to describe the state of external resources, using polling, webhook-driven updates (such as `EmailHook` in `packages/gatekeeper-email/src/email.ts:8-10]`), or snapshot sync protocols to keep agent context synchronized.

Sources: [packages/workshop-shared/src/gatekeeper.ts:1-18](), [packages/gatekeeper-email/src/email.ts:8-10]()

### Resource Configurator
When a user grants a Gadget access to a specific resource (e.g., a specific Google Doc or Email Mailbox like `EmailMailboxConfiguratorUI` in `packages/gatekeeper-email/src/email.ts:117-133]`), the Gatekeeper provides a configurator frame to browse and select resources directly within the service's own UI context.

Sources: [packages/workshop-shared/src/gatekeeper.ts:1-18](), [packages/gatekeeper-email/src/email.ts:117-133]()

## Integration Flow

The following diagram illustrates how a Gatekeeper integrates with the Workshop Backend and the Agent.

**Diagram: Gatekeeper Integration Flow**
```mermaid
sequenceDiagram
    participant A as "AIAgent"
    participant W as "OverseerDurableObject"
    participant G as "GatekeeperVendor"
    participant S as "ExternalAPI"

    A->>W: "executeTool(gmail.send_email, params)"
    W->>G: "submitAction(actionData)"
    G-->>W: "actionId (Pending)"
    W-->>A: "Action pending user approval"
    Note over W,G: "User clicks 'Approve' in UI"
    W->>G: "applyAction(actionId)"
    G->>S: "POST /messages/send"
    S-->>G: "200 OK"
    G-->>W: "Success"
```
Sources: [packages/workshop-shared/src/gatekeeper.ts:1-18](), [packages/gatekeeper-google/src/google.ts:1-12]()

## Sub-System Child Pages

For deeper technical information on specific parts of the Gatekeeper system, refer to the following child pages:

*   **[Gatekeeper Architecture & Interfaces](#3.1)** — Deep dive into the `GatekeeperVendor` / `GatekeeperUser` / `Gatekeeper` interfaces, the approval lifecycle, action simulation/overlays, observer strategies, resource configurator iframes, and the write-gatekeeper skill.
*   **[Gatekeeper Kit & Shared Libraries](#3.2)** — Covers the `gatekeeper-kit` library used by all gatekeepers: credentials/OAuth helpers, auth retry, connect pages and handshake, action journal, simulation, caching, cursors, observer storage, plus configurator-ui.
*   **[Google Gatekeeper](#3.3)** — Covers the Google gatekeeper implementation: OAuth credential lifecycle, GmailApi, BigQuery, Sheets, Calendar, Drive, Docs APIs, markdown conversion, and the Google-specific configurator UIs.
*   **[Other Service Gatekeepers](#3.4)** — Covers the remaining gatekeeper implementations: GitHub, Email, Slack, Notion, Linear, Supabase, Home Assistant, Spotify, ZoomInfo, Confluence, and Cloudflare — their OAuth patterns, resource scoping, and observer strategies.
*   **[MCP Gatekeepers](#3.5)** — Covers the Model Context Protocol gatekeeper and MCP portal gatekeeper, the `mcp-shared` library (client, session, connection, tool classification, scope grammar, OAuth/account endpoints, schema-to-TypeScript), and sharing policy.
*   **[Context Library & Scheduler Gatekeepers](#3.6)** — Covers the Context Library gatekeeper (document collections, artifact sync, agent skill integration, its embedded app UI) and the Scheduler gatekeeper (cron-driven gadget invocations, schedule driver state machine).

Sources: [packages/workshop-shared/src/gatekeeper.ts:1-18]()

---

