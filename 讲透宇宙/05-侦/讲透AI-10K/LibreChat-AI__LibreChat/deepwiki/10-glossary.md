<!-- source: DeepWiki mcp.deepwiki.com · repo LibreChat-AI/LibreChat · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [Dockerfile.multi](Dockerfile.multi)
- [api/app/clients/BaseClient.js](api/app/clients/BaseClient.js)
- [api/app/clients/specs/BaseClient.test.js](api/app/clients/specs/BaseClient.test.js)
- [api/package.json](api/package.json)
- [api/server/controllers/agents/client.js](api/server/controllers/agents/client.js)
- [api/server/controllers/agents/client.test.js](api/server/controllers/agents/client.test.js)
- [api/server/controllers/mcp.js](api/server/controllers/mcp.js)
- [api/server/routes/__tests__/mcp.spec.js](api/server/routes/__tests__/mcp.spec.js)
- [api/server/routes/mcp.js](api/server/routes/mcp.js)
- [api/server/services/Endpoints/agents/initialize.js](api/server/services/Endpoints/agents/initialize.js)
- [api/server/services/Endpoints/agents/initialize.spec.js](api/server/services/Endpoints/agents/initialize.spec.js)
- [api/server/services/MCP.js](api/server/services/MCP.js)
- [api/server/services/MCP.spec.js](api/server/services/MCP.spec.js)
- [api/server/services/Tools/mcp.js](api/server/services/Tools/mcp.js)
- [api/server/services/Tools/mcp.spec.js](api/server/services/Tools/mcp.spec.js)
- [bun.lock](bun.lock)
- [client/jest.config.cjs](client/jest.config.cjs)
- [client/package.json](client/package.json)
- [e2e/jestSetup.js](e2e/jestSetup.js)
- [helm/librechat/Chart.yaml](helm/librechat/Chart.yaml)
- [librechat.example.yaml](librechat.example.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/api/src/agents/__tests__/initialize.test.ts](packages/api/src/agents/__tests__/initialize.test.ts)
- [packages/api/src/agents/__tests__/run-summarization.test.ts](packages/api/src/agents/__tests__/run-summarization.test.ts)
- [packages/api/src/agents/__tests__/skills.test.ts](packages/api/src/agents/__tests__/skills.test.ts)
- [packages/api/src/agents/initialize.ts](packages/api/src/agents/initialize.ts)
- [packages/api/src/agents/run.ts](packages/api/src/agents/run.ts)
- [packages/api/src/agents/skills.ts](packages/api/src/agents/skills.ts)
- [packages/api/src/agents/tools.spec.ts](packages/api/src/agents/tools.spec.ts)
- [packages/api/src/agents/tools.ts](packages/api/src/agents/tools.ts)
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
- [packages/client/package.json](packages/client/package.json)
- [packages/data-provider/package.json](packages/data-provider/package.json)
- [packages/data-provider/specs/mcp.spec.ts](packages/data-provider/specs/mcp.spec.ts)
- [packages/data-provider/src/config.spec.ts](packages/data-provider/src/config.spec.ts)
- [packages/data-provider/src/config.ts](packages/data-provider/src/config.ts)
- [packages/data-provider/src/mcp.ts](packages/data-provider/src/mcp.ts)
- [packages/data-schemas/package.json](packages/data-schemas/package.json)

</details>



## Purpose and Scope
This document serves as the technical reference glossary for LibreChat. It defines LibreChat-specific core abstractions, architectural patterns, data structures, and protocol bindings. Each entry includes its system role, implementation context, and code pointer references into the monorepo codebase.

---

## Core Entities and Execution Terms

### EModelEndpoint
An enumeration defining the recognized AI provider integrations and backend endpoints supported by LibreChat. It determines how requests are routed, normalized, and executed across model providers.
- **Code Pointer:** `[packages/data-provider/src/schemas.ts:23-33]()`, `[packages/data-provider/src/config.ts:25-31]()`
- **Supported Values:** `azureOpenAI`, `openAI`, `google`, `anthropic`, `assistants`, `azureAssistants`, `agents`, `custom`, `bedrock`.
- **Implementation Context:** Used across the API and client data layers to branch configuration validators, model token maps, and payload builders.

### GenerationJob
The core asynchronous stream execution primitive that orchestrates model turn execution, event pub/sub, tool calls, and persistence. Managed by `GenerationJobManager`, it decouples long-running LLM streaming from HTTP socket lifetimes using job stores (Redis or in-memory).
- **Code Pointer:** `[api/server/controllers/agents/client.js:43-44]()`
- **Implementation Context:** Tracks state, idempotency claims, step indexing, tool executions, and handles resumable Server-Sent Events (SSE).

### Model Spec
A configuration abstraction mapping user-facing model dropdown selections to underlying API endpoint configurations, default parameters, and overrides.
- **Code Pointer:** `[packages/data-provider/src/config.ts:66-66]()`
- **Implementation Context:** Defined via `librechat.yaml` and resolved during startup config injection to provide tenant-level or global model restriction catalogs.

Sources: `[packages/data-provider/src/schemas.ts:23-33]()`, `[api/server/controllers/agents/client.js:43-44]()`, `[packages/data-provider/src/config.ts:25-66]()`

---

## Agent & Runtime Subsystem Terms

### Agent
A specialized, no-code or configured assistant entity equipped with instructions, specific model bindings, and a collection of tools (such as file search, code execution, or MCP servers).
- **Code Pointer:** `[packages/api/package.json:68]()`, `[api/package.json:43]()`
- **Implementation Context:** Agents execute through the `@librechat/agents` graph runner, supporting subagent delegation and specialized tool execution context.

### Skill
A reusable markdown-based instruction bundle (`SKILL.md`) that can be loaded manually via commands or automatically by an agent to inject specialized domain knowledge or workflows into a turn.
- **Code Pointer:** `[api/server/controllers/agents/client.js:147-150]()`
- **Implementation Context:** Users invoke skills via the `$` popover. The backend resolves them against the user's ACL-accessible skill set and prepends them as meta-messages before the LLM execution turn.

### Steering
A mechanism to inject guidance, corrections, or follow-up intents into an active or queued generation stream without breaking conversation continuity.
- **Code Pointer:** `[api/server/controllers/agents/client.js:100-112]()`
- **Implementation Context:** Parked steer sources are consumed durably once a new turn's user message is saved.

### Compaction
The process of summarizing historical context or message branches up to a specific parent message ID to reduce token overhead while retaining conversation continuity.
- **Code Pointer:** `[api/server/controllers/agents/client.js:199-200]()`
- **Implementation Context:** Triggered via semantic index projection handlers to summarize context without generating standard user-facing replies.

### HITL (Human-in-the-Loop)
An execution policy allowing agents to pause mid-run, surface approval dialogs or clarifying questions (e.g., `ask_user_question`), and wait for user input or policy decisions before proceeding with dangerous tool calls or file mutations.
- **Code Pointer:** `[api/server/controllers/agents/client.js:58-60]()`
- **Implementation Context:** Integrates with `ApprovalLifecycle` to enforce timeouts, persist pending states, and resume graphs upon user interaction.

Sources: `[packages/api/package.json:68]()`, `[api/package.json:43]()`, `[api/server/controllers/agents/client.js:58-200]()`

---

## Integrations, Protocols & UI Terms

### MCP (Model Context Protocol)
An open standard protocol enabling AI models to securely connect to external tools and data sources. In LibreChat, MCP servers are managed via `MCPManager` and `MCPConnectionFactory` to discover tools, handle OAuth authentication, and execute remote procedures.
- **Code Pointer:** `[packages/api/package.json:72]()`, `[api/package.json:47]()`
- **Implementation Context:** Provides tool discovery, SSRF protection, tenant-isolated credential mapping, and OAuth token refresh workflows.

### Artifact
Generative UI components or documents (such as React apps, HTML pages, or Mermaid diagrams) rendered directly within the chat interface alongside traditional message streams.
- **Code Pointer:** `[client/package.json:32-108]()`
- **Implementation Context:** Parsed from model output streams via specialized content part detectors and previewed in a dedicated editor pane using Sandpack or Monaco.

### ACL Principal
An Access Control List entry representing a user, role, or user group evaluated against permission types (such as `PermissionTypes.MCP_SERVERS`) to authorize resource access.
- **Code Pointer:** `[api/server/controllers/agents/client.js:9]()`
- **Implementation Context:** Checked during request handling via access verification filters to determine operational privileges.

### Trigger Delivery
The execution dispatch tracking mechanism for scheduled runs and background MCP tool tasks, ensuring delivery records and payload policies are correctly admitted and executed.
- **Code Pointer:** `[packages/data-provider/src/config.ts:39-42]()`
- **Implementation Context:** Manages schedule admission state, read-only policies, and automated background trigger execution slots.

Sources: `[packages/api/package.json:72]()`, `[api/package.json:47]()`, `[client/package.json:32-108]()`, `[api/server/controllers/agents/client.js:9]()`, `[packages/data-provider/src/config.ts:39-42]()`

---

## Architectural Mapping Diagrams

### Natural Language to Code Entity Space: Agent Execution & Stream Lifecycle
The following diagram maps high-level agent execution concepts to their concrete TypeScript and Node.js implementation modules.

```mermaid
graph TD
  UserPrompt["User Prompt & Payload"] -->|Submits| PayloadSchema["payloadParser (api/server/controllers/agents/client.js:14)"]
  PayloadSchema -->|Triggers| GenManager["GenerationJobManager (api/server/controllers/agents/client.js:43)"]
  
  GenManager -->|Orchestrates| AgentGraph["createRun (api/server/controllers/agents/client.js:7)"]
  GenManager -->|Executes Tools| ToolService["MCPConnectionFactory (packages/api/src/mcp/MCPConnectionFactory.ts)"]
  
  ToolService -->|Connects via Protocol| MCP["MCPManager (packages/api/src/mcp/MCPManager.ts)"]
  GenManager -->|Publishes Events| JobStore["GenerationJobManager (api/server/controllers/agents/client.js:43)"]
  JobStore -->|Streams via SSE| ClientUI["Client UI (client/src/hooks/SSE/useStepHandler.ts)"]
```
Sources: `[api/server/controllers/agents/client.js:7-43]()`, `[packages/api/src/mcp/MCPConnectionFactory.ts]()`, `[packages/api/src/mcp/MCPManager.ts]()`

### Natural Language to Code Entity Space: Tool & MCP Discovery Pipeline
The following diagram maps the logical flow of discovering and authorizing MCP tools to the underlying backend services.

```mermaid
graph TD
  Request["Incoming Chat Request"] -->|Extracts User Context| MCPService["api/server/services/MCP.js"]
  MCPService -->|Evaluates Permissions| AccessCheck["checkAccess (api/server/controllers/agents/client.js:9)"]
  
  AccessCheck -->|Authorized| Registry["MCPManager.getMCPServersRegistry() (packages/api/src/mcp/MCPManager.ts)"]
  Registry -->|Spawns Connection| Factory["MCPConnectionFactory.create() (packages/api/src/mcp/MCPConnectionFactory.ts)"]
  
  Factory -->|Handles OAuth / Tokens| TokenStorage["MCPTokenStorage (packages/api/src/mcp/oauth/tokens.ts)"]
  Factory -->|Discovers Tools| ToolDiscovery["ToolDiscoveryResult (packages/api/src/mcp/types/index.ts)"]
```
Sources: `[api/server/services/MCP.js]()`, `[api/server/controllers/agents/client.js:9]()`, `[packages/api/src/mcp/MCPManager.ts]()`, `[packages/api/src/mcp/MCPConnectionFactory.ts]()`, `[packages/api/src/mcp/oauth/tokens.ts]()`, `[packages/api/src/mcp/types/index.ts]()`