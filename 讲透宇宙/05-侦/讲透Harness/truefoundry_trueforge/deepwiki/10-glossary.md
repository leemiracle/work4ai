<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/fern/openapi/openapi.json](.github/fern/openapi/openapi.json)
- [README.md](README.md)
- [docs/authentication/overview.mdx](docs/authentication/overview.mdx)
- [docs/chat-ui.mdx](docs/chat-ui.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/key-features/code-mode.mdx](docs/key-features/code-mode.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [packages/trueforge-sdk/reference.md](packages/trueforge-sdk/reference.md)
- [packages/trueforge-ui/README.md](packages/trueforge-ui/README.md)
- [packages/trueforge-ui/src/index.ts](packages/trueforge-ui/src/index.ts)
- [packages/trueforge-ui/src/theme/defaultSlots.ts](packages/trueforge-ui/src/theme/defaultSlots.ts)
- [packages/trueforge-ui/test/publicUiExports.test.ts](packages/trueforge-ui/test/publicUiExports.test.ts)
- [packages/trueforge/scripts/write-openapi.ts](packages/trueforge/scripts/write-openapi.ts)
- [packages/trueforge/src/apis/agentImport.ts](packages/trueforge/src/apis/agentImport.ts)
- [packages/trueforge/src/app.ts](packages/trueforge/src/app.ts)
- [packages/trueforge/src/auth/middleware.ts](packages/trueforge/src/auth/middleware.ts)
- [packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts](packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts)
- [packages/trueforge/src/db/postgres/sqlExpressions.ts](packages/trueforge/src/db/postgres/sqlExpressions.ts)
- [packages/trueforge/src/main.ts](packages/trueforge/src/main.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts](packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts](packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts)
- [packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts](packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts)

</details>



## Purpose and Scope
This page defines codebase-specific terms, abbreviations, and domain concepts used throughout the TrueForge monorepo. It connects high-level agentic architecture to their concrete implementations in the TypeScript, Hono, and React codebase, providing exact file pointers for each entity.

## Core Hierarchy
TrueForge organizes agent communication into a strict execution hierarchy: **Agent → Session → Turn → Event → Delta**.

### Agent
An **Agent** is a static, reusable definition of a runtime configuration template. It is not a running process but defines models, instructions, skills, and MCP servers.
*   **Code Entity:** `Agent` [docs/openapi.json:26-47](), `AgentSpec` [docs/openapi.json:165-207]().
*   **Key Fields:** Includes model specs, system instructions, attached MCP servers, and optional skills.

### Session
A **Session** represents a single persistent conversation thread or task instance maintaining long-term context memory.
*   **Code Entity:** Managed via `ISessionStore` implementations [packages/trueforge/src/main.ts:106-106]().
*   **Persistence:** Stored in SQLite (standalone) or Postgres (hosted mode) [README.md:75-78]().

### Turn
A **Turn** is a single request-response execution cycle within a session, representing the unit of work for the agent loop.
*   **Code Entity:** Managed via `ActiveTurnRegistry` [packages/trueforge/src/main.ts:87-87]().
*   **Behavior:** Only one turn can execute concurrently per session. Submitting a new turn cancels any active turn in that session.

### Event / Delta
**Events** are discrete messages emitted during a turn's lifecycle (e.g., `turn.created`, `tool.call`, `turn.done`). **Deltas** are incremental updates streamed during model execution.
*   **Code Entity:** `ActionRequiredEvent` [docs/openapi.json:5-25](), `TurnStreamingEvent` [packages/trueforge/src/app.ts:4-4]().

Sources: [docs/openapi.json:26-207](), [packages/trueforge/src/app.ts:4-4](), [packages/trueforge/src/main.ts:87-106](), [README.md:75-78]()

---

## Technical Domain Concepts

### Agent Harness
The runtime layer wrapping an LLM that orchestrates planning, tool routing, sandboxing, and security approvals [README.md:34-34]().

### MCP (Model Context Protocol)
An open protocol for connecting LLMs to external tools and data sources. TrueForge operates as an MCP host, supporting remote servers with header auth or OAuth [README.md:44-44]().

### Sandbox & Sandbox-as-a-Tool
TrueForge treats the **Sandbox** as an on-demand tool rather than hosting the agent inside a container permanently. A sandbox provider (such as Daytona) provisions an isolated environment only when code execution or file operations are required [README.md:46-46]().

### Skill
A git-backed `SKILL.md` instruction package providing specialized procedures to the agent. Skills require sandbox execution capabilities to be enabled [README.md:45-45]().

### Code Mode (Python Tool Controller - PTC)
An advanced capability where the agent writes and executes Python code snippets containing tool calls or data processing scripts inside the sandbox, rather than issuing discrete sequential tool calls [docs/docs.json:59-61]().

### Compaction
Context compaction is a harness capability that condenses long conversation histories or trims old tool output to fit within model context limits [README.md:48-48]().

### Subagent (Dynamic Sub-agents)
A feature where the harness spawns a child agent thread to execute independent sub-tasks in parallel, protecting the parent context window [docs/openapi.json:118-147]().

Sources: [docs/docs.json:59-61](), [docs/openapi.json:118-147](), [README.md:34-48]()

---

## Server & Runtime Infrastructure

### Schedule & CronExpression
A **Schedule** defines automated, recurring execution of agent turns governed by a standard **CronExpression** string and timezone.

### Controller & ControlLoop
The **Controller** is a dedicated background service running control loops that poll the database for due schedules and dispatch background tasks.

### scheduleDispatch
`scheduleDispatch` is the core function invoked by the controller loop to validate a schedule, load its associated agent, and instantiate a new execution turn.

### ActiveTurnRegistry
An in-memory registry tracking currently executing turns across the server process, used for streaming management and cancellation handling [packages/trueforge/src/main.ts:87-87]().

### RequestReplyExecutor
An inter-process communication pattern and execution router used in multi-replica deployments to route turn cancellation signals and messages across cluster instances via Redis [packages/trueforge/src/main.ts:54-54]().

### Standalone vs. Distributed (Hosted) Mode
*   **Standalone Mode (`STANDALONE=true`):** Runs a single process using SQLite storage without requiring Redis [packages/trueforge/src/main.ts:6-10]().
*   **Distributed Mode (`STANDALONE=false`):** Runs hosted across multiple replicas backed by Postgres storage and Redis peering for cross-replica stream handoffs and cancellations [packages/trueforge/src/main.ts:6-10](), [docs/quickstart.mdx:9-10]().

### TrueFoundry Mode & Internal mTLS
*   **TrueFoundry Mode:** An enterprise integration mode activated via configuration that swaps local store implementations for centralized service clients (`TrueFoundryServiceFoundryServerClient`, `TrueFoundryAgentStore`) [packages/trueforge/src/main.ts:95-101]().
*   **Internal mTLS:** Mutual TLS transport security enforced between the controller and server components using certificates loaded from disk [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:8-8]().

Sources: [docs/quickstart.mdx:9-10](), [packages/trueforge/src/main.ts:6-101](), [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:8-8]()

---

## UI & SDK Concepts

### ShellMode
A state machine within the UI SDK governing layout transitions, sidebar visibility, active views, and container embedding modes.
*   **Code Entity:** `ShellModeProvider` [packages/trueforge-ui/test/publicUiExports.test.ts:120-120](), `useShellMode` [packages/trueforge-ui/test/publicUiExports.test.ts:213-213]().

### customActionRenderers
A plugin extension mechanism in `trueforge-agent-server-adapter` allowing developers to supply custom React components for rendering domain-specific tool outputs or custom actions in the chat UI.
*   **Code Entity:** `CustomActionRenderersProvider` [packages/trueforge-ui/test/publicUiExports.test.ts:66-66](), `useOptionalCustomActionRenderers` [packages/trueforge-ui/test/publicUiExports.test.ts:204-204]().

### brand.mode
A UI configuration property controlling brand presentation modes (e.g., `icon-title`, `icon-only`, or `logo`) across the TrueForge UI components.
*   **Code Entity:** `BrandMode` [packages/trueforge-ui/src/index.ts:23-23]().

### Changeset
A tool and workflow used in the monorepo (`.changeset/`) for managing package versioning, changelogs, and release PR automation.

### Fern
An OpenAPI-first SDK generation framework used to produce the TypeScript SDK (`@truefoundry/trueforge-sdk`) from the server's OpenAPI specification [.github/fern/openapi/openapi.json:1-1]().

Sources: [.github/fern/openapi/openapi.json:1-1](), [packages/trueforge-ui/src/index.ts:23-23](), [packages/trueforge-ui/test/publicUiExports.test.ts:66-213]()

---

## Code Entity Mappings

### Natural Language to Code Entity Space: Execution & Scheduling
This diagram associates natural language concepts with their exact code entities for agent execution and scheduling.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Loop["Agent Execution Loop"]
        NL_Schedule["Recurring Schedule"]
        NL_Dispatch["Dispatch Logic"]
    end

    subgraph "Code Entity Space"
        NL_Loop -->|Managed by| CE_Registry["ActiveTurnRegistry"]
        NL_Schedule -->|Stored in| CE_Store["IScheduleStore"]
        NL_Schedule -->|Validated by| CE_Manifest["ScheduleManifest"]
        NL_Dispatch -->|Executed by| CE_Dispatch["scheduleDispatch"]
        NL_Dispatch -->|Driven by| CE_Controller["createController"]
    end
```
Sources: [packages/trueforge/src/main.ts:69-69](), [packages/trueforge/src/main.ts:87-87](), [packages/trueforge/src/main.ts:109-109]()

### Natural Language to Code Entity Space: Infrastructure & Modes
This diagram links high-level deployment configurations to their underlying runtime and store classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Standalone["Standalone Mode"]
        NL_Distributed["Distributed Mode"]
        NL_TF["TrueFoundry Mode"]
    end

    subgraph "Code Entity Space"
        NL_Standalone -->|Engine| CE_Sqlite["SqliteSessionStore"]
        NL_Distributed -->|Engine| CE_Postgres["PostgresSessionStore"]
        NL_Distributed -->|Peering| CE_Redis["RedisClientType"]
        NL_Distributed -->|Messaging| CE_Executor["RequestReplyExecutor"]
        NL_TF -->|Client| CE_TfClient["TrueFoundryServiceFoundryServerClient"]
        NL_TF -->|Store| CE_TfAgentStore["TrueFoundryAgentStore"]
        NL_TF -->|Store| CE_TfMcpStore["TrueFoundryMcpServerStore"]
    end
```
Sources: [packages/trueforge/src/main.ts:54-112](), [packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts:1-1](), [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:1-1](), [packages/trueforge/src/truefoundry/TrueFoundryMcpServerStore.ts:1-1]()

---

## Abbreviations

| Abbreviation | Full Name | Definition |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol | Standard for agent-to-tool connectivity [README.md:44-44](). |
| **OIDC** | OpenID Connect | Protocol used for user authentication in hosted mode [docs/authentication/overview.mdx:7-14](). |
| **SSE** | Server-Sent Events | HTTP protocol used for streaming turn and event deltas. |
| **PTC** | Python Tool Controller | Internal architecture for Code Mode execution [docs/key-features/code-mode.mdx:1-1](). |
| **mTLS** | Mutual Transport Layer Security | Secure transport protocol between internal services [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:8-8](). |

Sources: [docs/authentication/overview.mdx:7-14](), [docs/key-features/code-mode.mdx:1-1](), [README.md:44-44](), [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:8-8]()

---

## Package Roles

TrueForge is structured as a pnpm workspace containing the following core packages:

1.  **`@truefoundry/trueforge`**: The primary Hono HTTP server, API routes, controller, and CLI entrypoint [README.md:24-28]().
2.  **`@truefoundry/trueforge-core`**: The core runtime library executing agent loops, MCP integration, and session management [README.md:27-27]().
3.  **`@truefoundry/trueforge-sdk`**: The Fern-generated TypeScript client SDK for programmatic API access [README.md:25-25]().
4.  **`@truefoundry/trueforge-ui`**: The embeddable React component library and chat interface SDK [README.md:26-26]().

Sources: [README.md:24-28]()