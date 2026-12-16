<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/composio · page 2 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-overviews/webhook-events.mdx](docs/api-overviews/webhook-events.mdx)
- [docs/content/changelog/05-07-26-toolrouter-preload-direct-tools.mdx](docs/content/changelog/05-07-26-toolrouter-preload-direct-tools.mdx)
- [docs/content/docs/configuring-sessions.mdx](docs/content/docs/configuring-sessions.mdx)
- [docs/content/docs/governance/approvals.mdx](docs/content/docs/governance/approvals.mdx)
- [docs/content/docs/governance/meta.json](docs/content/docs/governance/meta.json)
- [docs/content/docs/governance/tool-hints.mdx](docs/content/docs/governance/tool-hints.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/production-readiness.mdx](docs/content/docs/production-readiness.mdx)
- [docs/content/docs/sessions-vs-direct-execution.mdx](docs/content/docs/sessions-vs-direct-execution.mdx)
- [docs/content/reference/api-reference/webhook-events/index.mdx](docs/content/reference/api-reference/webhook-events/index.mdx)
- [docs/content/reference/v3/api-reference/toolkits/index.mdx](docs/content/reference/v3/api-reference/toolkits/index.mdx)
- [docs/lib/home-navigation.ts](docs/lib/home-navigation.ts)
- [docs/next.config.mjs](docs/next.config.mjs)
- [docs/public/data/meta-tools.json](docs/public/data/meta-tools.json)
- [docs/public/data/toolkits-list.json](docs/public/data/toolkits-list.json)
- [docs/public/data/toolkits.json](docs/public/data/toolkits.json)
- [docs/public/openapi-v3.json](docs/public/openapi-v3.json)
- [docs/public/openapi-webhooks.json](docs/public/openapi-webhooks.json)
- [docs/public/openapi.json](docs/public/openapi.json)
- [docs/tests/integration/redirects.test.ts](docs/tests/integration/redirects.test.ts)
- [docs/tests/static/navigation.test.ts](docs/tests/static/navigation.test.ts)

</details>



This page explains the fundamental concepts shared across Composio's TypeScript and Python SDKs. Understanding these concepts is essential for connecting AI agents to external tools and services while maintaining security and user isolation.

**Scope:** This document covers core abstractions (tools, toolkits, sessions, authentication, triggers) and design patterns (providers, file handling, versioning). For implementation details, see [TypeScript SDK](#3) and [Python SDK](#4).

---

## Tools & Toolkits

**Tools** are individual API operations (e.g., `GMAIL_SEND_EMAIL`). **Toolkits** are collections of related tools for a specific service. Composio provides 1000+ toolkits across categories like CRM, developer tools, and productivity.

### Toolkit Structure
Each toolkit has a standardized structure defined in the catalog.

```mermaid
graph TB
    Toolkit["Toolkit<br/>(slug: 'gmail')"]
    Toolkit --> Meta["Metadata<br/>slug, name, logo, description"]
    Toolkit --> Tools["Tools Array<br/>(toolCount: 63)"]
    Toolkit --> Triggers["Triggers Array<br/>(triggerCount: 2)"]
    Toolkit --> Auth["Auth Schemes<br/>OAUTH2"]
    
    Tools --> Tool1["Tool<br/>GMAIL_SEND_EMAIL"]
    Tool1 --> Input["input_parameters<br/>(JSON Schema)"]
    Tool1 --> Output["output_parameters<br/>(JSON Schema)"]

    style Toolkit stroke-dasharray: 5 5
```
**Sources:** [docs/public/data/toolkits.json:1-38]()

### Tool Discovery
The `COMPOSIO_SEARCH_TOOLS` meta tool allows agents to discover tools at runtime using natural language. This prevents context window bloat by only loading relevant tools.

**Sources:** [docs/content/docs/configuring-sessions.mdx:94-101](), [docs/public/data/toolkits-list.json:227-233]()

For details, see [Tools & Toolkits](#2.1).

---

## Authentication & Connected Accounts

Composio manages authentication through **Auth Configs** (blueprints) and **Connected Accounts** (user credentials).

### The Auth Model
*   **Auth Config:** Defines the "how" (OAuth2, API Key, Scopes).
*   **Connected Account:** Stores the "who" (specific user tokens/keys).
*   **Connect Link:** A hosted UI for users to authorize the connection.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["'Connect my Gmail'"]
    end

    subgraph "Code Entity Space"
        Session["Session.authorize('gmail')"]
        ConnLink["ConnectLink (URL)"]
        CA["ConnectedAccount (ca_...)"]
        AC["AuthConfig (ac_...)"]
    end

    UserIntent --> Session
    Session --> ConnLink
    ConnLink --> CA
    CA -.-> AC
```
**Sources:** [docs/content/docs/authentication.mdx:46-74](), [docs/public/openapi.json:28-35]()

For details, see [Authentication & Connected Accounts](#2.2).

---

## Sessions & Tool Router

A **Session** is an ephemeral configuration that ties a `user_id` to a set of toolkits and authentication contexts.

### Session Isolation
Sessions ensure that tool execution is isolated. Every `composio.create(userId)` call returns a unique session instance that should be stored for multi-turn conversations.

| Feature | Description |
| :--- | :--- |
| **User Scoping** | Tools always run with the credentials of the specified `user_id`. |
| **Toolkit Filtering** | Restrict a session to specific apps (e.g., `toolkits=["github"]`). |
| **Tool Router** | The backend API (`/api/v3.1/tool_router`) that handles execution logic. |

**Sources:** [docs/content/docs/configuring-sessions.mdx:7-31](), [docs/content/docs/sessions-vs-direct-execution.mdx:33-78]()

For details, see [Sessions & Tool Router](#2.3).

---

## Triggers & Webhooks

**Triggers** enable event-driven workflows (e.g., "Run when a new email arrives"). They use a webhook subscription model.

*   **Webhook Subscriptions:** Managed via `webhook_subscriptions` endpoints.
*   **Trigger Types:** Standardized schemas for event payloads and configurations.

**Sources:** [docs/public/openapi.json:53-64](), [docs/public/data/toolkits.json:15-18]()

For details, see [Triggers & Webhooks](#2.4).

---

## Providers & Framework Integration

**Providers** translate Composio tools into the specific formats required by AI frameworks (OpenAI, Anthropic, LangChain, etc.).

```mermaid
graph TD
    subgraph "Code Entity Space"
        Composio["Composio Class"]
        Provider["OpenAIProvider"]
        Session["Session.tools()"]
    end

    subgraph "AI Framework Space"
        Agent["OpenAI Agent"]
        ToolFormat["Native OpenAI Tool Schema"]
    end

    Composio --> Provider
    Provider --> Session
    Session --> ToolFormat
    ToolFormat --> Agent
```
**Sources:** [docs/content/docs/sessions-vs-direct-execution.mdx:40-64]()

For details, see [Providers & Framework Integration](#2.5).

---

## File Handling System

Composio automatically manages file uploads and downloads. If a tool parameter is marked as `file_uploadable`, the SDK handles the S3/R2 transfer transparently before calling the tool API.

**Sources:** [docs/public/openapi.json:97-99]()

For details, see [File Handling System](#2.6).

---

## Toolkit Version Management

Every toolkit is versioned (e.g., `20261103_00`). The SDK resolves versions based on a hierarchy: explicit parameters override instance configs, which override environment variables, defaulting to `latest`.

**Sources:** [docs/public/data/toolkits.json:16](), [docs/public/openapi.json:4-6]()

For details, see [Toolkit Version Management](#2.7).

---

## Custom Tools & Modifiers

Composio supports extending functionality through:
*   **Standalone Tools:** Local logic running in-process.
*   **Extension Tools:** Wrapping remote toolkit APIs with custom business logic.
*   **Modifiers:** Pre/post-processing hooks for tool requests and responses.

**Sources:** [docs/content/docs/configuring-sessions.mdx:35-36]()

For details, see [Custom Tools, Local Tools & Modifiers](#2.8).

---

