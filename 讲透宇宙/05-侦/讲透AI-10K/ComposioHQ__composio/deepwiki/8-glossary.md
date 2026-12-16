<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/composio · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-overviews/webhook-events.mdx](docs/api-overviews/webhook-events.mdx)
- [docs/content/reference/api-reference/webhook-events/index.mdx](docs/content/reference/api-reference/webhook-events/index.mdx)
- [docs/content/reference/v3/api-reference/toolkits/index.mdx](docs/content/reference/v3/api-reference/toolkits/index.mdx)
- [docs/public/data/meta-tools.json](docs/public/data/meta-tools.json)
- [docs/public/data/toolkits-list.json](docs/public/data/toolkits-list.json)
- [docs/public/data/toolkits.json](docs/public/data/toolkits.json)
- [docs/public/openapi-v3.json](docs/public/openapi-v3.json)
- [docs/public/openapi-webhooks.json](docs/public/openapi-webhooks.json)
- [docs/public/openapi.json](docs/public/openapi.json)
- [python/composio/core/models/custom_tool.py](python/composio/core/models/custom_tool.py)
- [python/composio/core/models/custom_tool_types.py](python/composio/core/models/custom_tool_types.py)
- [python/composio/core/models/session_context.py](python/composio/core/models/session_context.py)
- [python/composio/core/models/tool_router.py](python/composio/core/models/tool_router.py)
- [python/composio/core/models/tool_router_session.py](python/composio/core/models/tool_router_session.py)
- [python/tests/test_custom_tools.py](python/tests/test_custom_tools.py)
- [python/tests/test_tool_router.py](python/tests/test_tool_router.py)
- [ts/e2e-tests/runtimes/node/custom-tools/e2e.test.ts](ts/e2e-tests/runtimes/node/custom-tools/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/custom-tools/fixtures/index.mjs](ts/e2e-tests/runtimes/node/custom-tools/fixtures/index.mjs)
- [ts/packages/cli/README.md](ts/packages/cli/README.md)
- [ts/packages/cli/src/commands/index.ts](ts/packages/cli/src/commands/index.ts)
- [ts/packages/cli/src/commands/root-help.ts](ts/packages/cli/src/commands/root-help.ts)
- [ts/packages/cli/src/effects/create-tool-router-session.ts](ts/packages/cli/src/effects/create-tool-router-session.ts)
- [ts/packages/cli/src/models/toolkits.ts](ts/packages/cli/src/models/toolkits.ts)
- [ts/packages/cli/src/services/composio-clients-cached.ts](ts/packages/cli/src/services/composio-clients-cached.ts)
- [ts/packages/cli/src/services/composio-clients.ts](ts/packages/cli/src/services/composio-clients.ts)
- [ts/packages/cli/src/services/tools-executor.ts](ts/packages/cli/src/services/tools-executor.ts)
- [ts/packages/cli/test/__utils__/services/test-layer.ts](ts/packages/cli/test/__utils__/services/test-layer.ts)
- [ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts](ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts)
- [ts/packages/cli/test/src/commands/$default.cmd.test.ts](ts/packages/cli/test/src/commands/$default.cmd.test.ts)
- [ts/packages/cli/test/src/commands/root-help-consistency.test.ts](ts/packages/cli/test/src/commands/root-help-consistency.test.ts)
- [ts/packages/cli/test/src/services/composio-client-singleton.test.ts](ts/packages/cli/test/src/services/composio-client-singleton.test.ts)
- [ts/packages/cli/test/src/services/composio-clients-cached.test.ts](ts/packages/cli/test/src/services/composio-clients-cached.test.ts)
- [ts/packages/core/src/experimental/index.ts](ts/packages/core/src/experimental/index.ts)
- [ts/packages/core/src/lib/toolRouterParams.ts](ts/packages/core/src/lib/toolRouterParams.ts)
- [ts/packages/core/src/models/CustomTool.ts](ts/packages/core/src/models/CustomTool.ts)
- [ts/packages/core/src/models/SessionContext.ts](ts/packages/core/src/models/SessionContext.ts)
- [ts/packages/core/src/models/ToolRouter.ts](ts/packages/core/src/models/ToolRouter.ts)
- [ts/packages/core/src/models/ToolRouterSession.ts](ts/packages/core/src/models/ToolRouterSession.ts)
- [ts/packages/core/src/types/customTool.types.ts](ts/packages/core/src/types/customTool.types.ts)
- [ts/packages/core/src/types/toolRouter.types.ts](ts/packages/core/src/types/toolRouter.types.ts)
- [ts/packages/core/test/lib/toolRouterParams.test.ts](ts/packages/core/test/lib/toolRouterParams.test.ts)
- [ts/packages/core/test/models/customTool.test.ts](ts/packages/core/test/models/customTool.test.ts)
- [ts/packages/core/test/models/customToolRouting.test.ts](ts/packages/core/test/models/customToolRouting.test.ts)
- [ts/packages/core/test/models/toolRouter.test.ts](ts/packages/core/test/models/toolRouter.test.ts)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used across the Composio monorepo. It serves as an authoritative technical reference for onboarding engineers to bridge high-level domain concepts with their concrete implementations in the TypeScript and Python SDKs, the CLI, and the backend platform API.

## Core Domain Entities

The following entities form the foundational data models of the Composio platform.

### Tool & Toolkit
*   **Tool:** An individual executable function (e.g., `GMAIL_ADD_LABEL_TO_EMAIL`) mapped to an external API endpoint with a strict JSON Schema signature [docs/public/data/toolkits.json:19-22](). Tools are versioned and scoped within toolkits [docs/public/openapi.json:230-241]().
*   **Toolkit:** A logical grouping of related tools belonging to a specific integration service or vendor (e.g., Gmail, GitHub, Slack) [docs/public/data/toolkits-list.json:3-9](). Toolkits define shared authentication schemes and global capabilities.

*   **Code Pointers:**
    *   Tool schema definition: [docs/public/openapi.json:230-241]()
    *   Toolkit list registry: [docs/public/data/toolkits-list.json:1-9]()
    *   Tools execution model (TS): [ts/packages/core/src/models/ToolRouterSession.ts:142-160]()

### Connected Account
A stateful record representing a specific user's authenticated link to an external toolkit. It tracks connection health (`ACTIVE`, `INITIALIZING`, `FAILED`) and holds encrypted credentials or OAuth tokens on behalf of the project [python/composio/core/models/tool_router.py:116-128]().

*   **Code Pointers:**
    *   Connected account statuses: [ts/packages/core/src/types/connectedAccounts.types.ts:50-54]()
    *   Toolkit connection details (Python): [python/tests/test_tool_router.py:116-128]()

### Auth Config (Blueprint)
An authentication configuration template that specifies how a toolkit handles credential exchange. It defines the `auth_scheme` (e.g., `OAUTH2`, `API_KEY`, `BASIC`) and whether the integration uses Composio-managed OAuth credentials or customer-provided keys [docs/public/openapi-v3.json:196-226]().

*   **Code Pointers:**
    *   Managed Auth Config schema: [docs/public/openapi-v3.json:196-226]()

Sources: [docs/public/data/toolkits.json:17-22](), [docs/public/openapi.json:230-241](), [docs/public/openapi-v3.json:196-226]()

---

## System Concepts

### Tool Router & Sessions
*   **Session (`ToolRouterSession`):** A temporary, user-scoped isolation context for agent interactions. Sessions govern tool availability, environment presets, file mounts, and permission policies for a specific `userId` [ts/packages/core/src/models/ToolRouterSession.ts:142-160]().
*   **Tool Router:** The routing layer that intercepts model tool calls, decides whether execution should be offloaded to remote servers, run inside an isolated sandbox, or executed locally as a custom tool [python/composio/core/models/tool_router_session.py:1-7]().

*   **Code Pointers:**
    *   `ToolRouterSession` (TS): [ts/packages/core/src/models/ToolRouterSession.ts:142-160]()
    *   `ToolRouterSession` (Python): [python/composio/core/models/tool_router_session.py:98-103]()
    *   Sandbox configuration schema: [ts/packages/core/src/types/toolRouter.types.ts:48-68]()

### Triggers & Webhook Ingress
*   **Trigger:** An event-driven mechanism configured to poll or receive webhooks from third-party services, emitting standardized agent events [docs/public/openapi.json:81-83]().
*   **Webhook Ingress:** Dedicated routing endpoints that ingest provider webhook payloads, verify cryptographic signing secrets, and translate events into real-time pub/sub streams [docs/public/openapi.json:57-59]().

*   **Code Pointers:**
    *   Webhook Endpoints API specification: [docs/public/openapi.json:57-59]()
    *   Triggers API specification: [docs/public/openapi.json:81-83]()

Sources: [docs/public/openapi.json:57-83](), [ts/packages/core/src/models/ToolRouterSession.ts:142-160](), [ts/packages/core/src/types/toolRouter.types.ts:48-68]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **ACL (Access Control List)** | Granular restriction list used in shared connections to limit which `userIds` or roles may access a connected account. | [ts/packages/core/src/models/Experimental.ts:35-55]() |
| **Connection Request** | An ephemeral polling token generated during the OAuth handshake (`initiate` flow) to track link completion. | [python/composio/core/models/connected_accounts.py:39-46]() |
| **Custom Tool** | A user-defined function registered in-process with a session, bypassing remote proxying for local execution. | [ts/packages/core/src/types/customTool.types.ts:43-55]() |
| **Instant Tools** | Dynamic tool execution mode allowing zero-setup invocation of high-speed search and scraping toolkits [docs/public/data/toolkits-list.json:137-140](). | [docs/public/openapi.json:212-229]() |
| **Managed Auth** | OAuth configuration where Composio manages application client credentials, authorization redirects, and refresh token cycles [docs/public/openapi-v3.json:196-226](). | [docs/public/data/toolkits.json:11-13]() |
| **Sandbox Tier** | Compute sizing specification (`standard`, `medium`, `large`, `xlarge`) governing the session execution environment [ts/packages/core/src/types/toolRouter.types.ts:35-46](). | [python/composio/core/models/tool_router.py:133-143]() |

Sources: [docs/public/data/toolkits.json:11-13](), [docs/public/openapi.json:212-229](), [docs/public/openapi-v3.json:196-226](), [ts/packages/core/src/types/toolRouter.types.ts:35-68](), [python/composio/core/models/tool_router.py:133-143]()

---

## Conceptual Data Flows (Natural Language to Code)

### Tool Execution Flow
The following diagram bridges natural language tool invocation requests to their concrete execution paths across the TypeScript and Python SDK layers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Execute GitHub Create Issue'"]
    end

    subgraph "Code Entity Space"
        CorePkg["@composio/core"]
        SessionClass["ToolRouterSession"]
        ExecModule["ToolsExecutor"]
        CustomExec["executeCustomTool()"]
        RemoteExec["Session.execute()"]

        UserRequest -->|1. Initialize| SessionClass
        SessionClass -->|2. Invoke method| ExecModule
        ExecModule -->|3. Route check| LocalOrRemote{Is Custom Tool?}
        LocalOrRemote -->|Yes| CustomExec
        LocalOrRemote -->|No| RemoteExec
    end

    subgraph "Source Files"
        File_SessionTS["ts/packages/core/src/models/ToolRouterSession.ts"]
        File_CustomExec["python/composio/core/models/custom_tool_execution.py"]
        File_ToolsExec["ts/packages/cli/src/services/tools-executor.ts"]
    end

    SessionClass -.-> File_SessionTS
    CustomExec -.-> File_CustomExec
    ExecModule -.-> File_ToolsExec
```
Sources: [ts/packages/core/src/models/ToolRouterSession.ts:142-160](), [ts/packages/cli/src/services/tools-executor.ts:50-58](), [python/composio/core/models/custom_tool_execution.py:45-49]()

### Authentication Flow
The following diagram maps an auth initiation request to the client handlers and polling structures in the SDKs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AuthRequest["'Connect Gmail for Alice'"]
    end

    subgraph "Code Entity Space"
        ConnectedAcc["ConnectedAccounts"]
        AuthSchemeHelper["AuthScheme"]
        ConnReq["ConnectionRequest"]
        PollLoop["waitForConnection()"]

        AuthRequest -->|1. initiate()| ConnectedAcc
        ConnectedAcc -->|2. resolve scheme| AuthSchemeHelper
        AuthSchemeHelper -->|3. instantiate| ConnReq
        ConnReq -->|4. poll status| PollLoop
    end

    subgraph "Source Files"
        File_CAType["ts/packages/core/src/types/connectedAccounts.types.ts"]
        File_PYConn["python/composio/core/models/connected_accounts.py"]
        File_TSTest["ts/packages/cli/test/__utils__/services/test-layer.ts"]
    end

    ConnectedAcc -.-> File_CAType
    ConnReq -.-> File_PYConn
    PollLoop -.-> File_TSTest
```
Sources: [ts/packages/core/src/types/connectedAccounts.types.ts:50-54](), [python/composio/core/models/connected_accounts.py:39-46](), [ts/packages/cli/test/__utils__/services/test-layer.ts:93-105]()

---

## Repository Structure Glossary

*   **`ts/packages/core`**: The primary TypeScript SDK runtime containing tool routers, session management, and type schemas [ts/packages/core/src/models/ToolRouterSession.ts:1-10]().
*   **`python/composio`**: The primary Python SDK core package containing models, exceptions, and provider bindings [python/composio/core/models/tool_router_session.py:1-10]().
*   **`@composio/client`**: Auto-generated low-level HTTP client modules communicating with the Composio platform API [ts/packages/cli/src/services/composio-clients.ts:1-12]().
*   **`@composio/cli`**: The Effect-powered command-line interface tool for project management, tool execution, and local development [ts/packages/cli/src/commands/index.ts:1-25]().
*   **`ts/packages/providers/*`**: Framework-specific integration packages (LangChain, OpenAI, Vercel, LlamaIndex, etc.) adapting Composio tools to AI frameworks.

Sources: [ts/packages/core/src/models/ToolRouterSession.ts:1-10](), [python/composio/core/models/tool_router_session.py:1-10](), [ts/packages/cli/src/services/composio-clients.ts:1-12](), [ts/packages/cli/src/commands/index.ts:1-25]()