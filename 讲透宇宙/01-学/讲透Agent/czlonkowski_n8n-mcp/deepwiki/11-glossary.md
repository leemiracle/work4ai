<!-- source: DeepWiki mcp.deepwiki.com · repo czlonkowski/n8n-mcp · page 11 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [dist/http-server-single-session.d.ts.map](dist/http-server-single-session.d.ts.map)
- [dist/http-server-single-session.js](dist/http-server-single-session.js)
- [dist/http-server-single-session.js.map](dist/http-server-single-session.js.map)
- [dist/mcp/server.d.ts](dist/mcp/server.d.ts)
- [dist/mcp/server.d.ts.map](dist/mcp/server.d.ts.map)
- [dist/mcp/server.js](dist/mcp/server.js)
- [dist/mcp/server.js.map](dist/mcp/server.js.map)
- [dist/services/enhanced-config-validator.d.ts.map](dist/services/enhanced-config-validator.d.ts.map)
- [dist/services/enhanced-config-validator.js](dist/services/enhanced-config-validator.js)
- [dist/services/enhanced-config-validator.js.map](dist/services/enhanced-config-validator.js.map)
- [dist/services/workflow-diff-engine.d.ts](dist/services/workflow-diff-engine.d.ts)
- [dist/services/workflow-diff-engine.d.ts.map](dist/services/workflow-diff-engine.d.ts.map)
- [dist/services/workflow-diff-engine.js](dist/services/workflow-diff-engine.js)
- [dist/services/workflow-diff-engine.js.map](dist/services/workflow-diff-engine.js.map)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [src/http-server-single-session.ts](src/http-server-single-session.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts)
- [src/services/config-validator.ts](src/services/config-validator.ts)
- [src/services/enhanced-config-validator.ts](src/services/enhanced-config-validator.ts)
- [src/services/expression-validator.ts](src/services/expression-validator.ts)
- [src/services/node-specific-validators.ts](src/services/node-specific-validators.ts)
- [src/services/workflow-diff-engine.ts](src/services/workflow-diff-engine.ts)
- [src/types/workflow-diff.ts](src/types/workflow-diff.ts)
- [tests/unit/http-server-n8n-mode.test.ts](tests/unit/http-server-n8n-mode.test.ts)
- [tests/unit/http-server-session-management.test.ts](tests/unit/http-server-session-management.test.ts)
- [tests/unit/mcp/additional-tools.test.ts](tests/unit/mcp/additional-tools.test.ts)
- [tests/unit/services/enhanced-config-validator.test.ts](tests/unit/services/enhanced-config-validator.test.ts)
- [tests/unit/services/expression-validator.test.ts](tests/unit/services/expression-validator.test.ts)
- [tests/unit/services/node-specific-validators.test.ts](tests/unit/services/node-specific-validators.test.ts)
- [tests/unit/services/workflow-diff-engine.test.ts](tests/unit/services/workflow-diff-engine.test.ts)
- [tests/unit/services/workflow-validator-connections.test.ts](tests/unit/services/workflow-validator-connections.test.ts)
- [tests/unit/services/workflow-validator-loops.test.ts](tests/unit/services/workflow-validator-loops.test.ts)
- [tests/unit/services/workflow-validator.test.ts](tests/unit/services/workflow-validator.test.ts)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the `n8n-mcp` project. It covers the Model Context Protocol (MCP), n8n-specific integrations, and internal architecture patterns used by the engineering team.

## Core Protocol Terms

### MCP (Model Context Protocol)
A standard protocol that allows AI models to access data and tools provided by a server. In this project, `n8n-mcp` acts as the server, providing n8n-specific knowledge and management capabilities to AI clients like Claude Desktop [package.json:2-4]().

### Tool
An executable function exposed to the AI model via the `ListToolsRequestSchema` [src/mcp/server.ts:5](). Tools in `n8n-mcp` are divided into two categories:
1.  **Documentation Tools**: Provide information about n8n nodes and templates, defined in `n8nDocumentationToolsFinal` [src/mcp/server.ts:15]().
2.  **Management Tools**: Allow interaction with a live n8n instance (e.g., creating workflows, listing executions), defined in `n8nManagementTools` [src/mcp/server.ts:18]().

### Transport
The communication layer between the MCP client and server. `n8n-mcp` supports multiple transports:
*   **stdio**: Standard Input/Output, implemented via `StdioServerTransport` [src/mcp/server.ts:2]().
*   **HTTP/StreamableHTTP**: Used for remote connections and the hosted service via `StreamableHTTPServerTransport` [src/http-server-single-session.ts:9]().
*   **SSE (Server-Sent Events)**: Implemented via `SSEServerTransport` for web-based clients [src/http-server-single-session.ts:10]().

**Sources:** [package.json:1-16](), [src/mcp/server.ts:1-20](), [src/http-server-single-session.ts:1-15]()

---

## Architecture Concepts

### Single-Session Architecture
A hybrid architecture implemented in `SingleSessionHTTPServer` designed to maintain protocol compliance while simplifying the "single-player" use case. It maps a single MCP server instance to a specific session ID, ensuring that state (like current workflow context) does not leak between different users [src/http-server-single-session.ts:3-6]().

### Workflow Diff Engine
A specialized component that processes incremental updates to n8n workflows. Instead of replacing the entire workflow JSON, it applies specific operations like `addNode`, `updateNode`, or `patchNodeField` via the `applyDiff` method [src/services/workflow-diff-engine.ts:2-10](), [src/services/workflow-diff-engine.ts:172-175]().

### Node Normalizer
The `NodeTypeNormalizer` utility translates various naming conventions (e.g., `nodes-base.httpRequest` vs `n8n-nodes-base.httpRequest`) into a canonical `nodeType` used by the internal database [src/mcp/server.ts:41]().

### Database Adapter
An abstraction layer (`DatabaseAdapter`) allowing the server to switch between `better-sqlite3` (native, high performance) and `sql.js` (WebAssembly, portable) depending on the environment [src/mcp/server.ts:24](), [package.json:58-59]().

**Sources:** [src/http-server-single-session.ts:1-30](), [src/services/workflow-diff-engine.ts:1-40](), [src/mcp/server.ts:18-45]()

---

## System Entities Diagram

This diagram maps natural language concepts to the specific classes and files that implement them in the codebase.

### Natural Language to Code Entity Space
"How a user request becomes a workflow change"

```mermaid
graph TD
    User["User/AI Agent"] -- "n8n_update_partial_workflow" --> Server["N8NDocumentationMCPServer (src/mcp/server.ts)"]
    Server -- "Routes to" --> Handler["handleUpdatePartialWorkflow (src/mcp/handlers-workflow-diff.ts)"]
    Handler -- "Instantiates" --> Engine["WorkflowDiffEngine (src/services/workflow-diff-engine.ts)"]
    Engine -- "Validates Config" --> Validator["EnhancedConfigValidator (src/services/enhanced-config-validator.ts)"]
    Engine -- "Executes via" --> DiffOp["WorkflowDiffOperation (src/types/workflow-diff.ts)"]
    
    subgraph "Logic Layer"
        Engine
        Validator
    end
    
    subgraph "Data Storage"
        Repo["NodeRepository (src/database/node-repository.ts)"]
        DB["nodes.db (data/nodes.db)"]
    end
    
    Validator -- "Queries Schema" --> Repo
    Repo -- "Reads" --> DB
```
**Sources:** [src/mcp/server.ts:149-165](), [src/services/workflow-diff-engine.ts:8-34](), [src/services/workflow-diff-engine.ts:172-185](), [src/services/enhanced-config-validator.ts:44-66]()

---

## Domain Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Node Type** | The unique identifier for an n8n node (e.g., `n8n-nodes-base.googleSheets`). | `NodeRow.node_type` [src/mcp/server.ts:70]() |
| **TypeVersion** | A numeric version for a node's schema; n8n uses this to manage breaking changes. | `parseTypeVersion` [src/mcp/server.ts:42]() |
| **Tool Variant** | A specialized version of a core node (common in AI nodes like "OpenAI Chat Model" vs "OpenAI"). | `is_tool_variant` [src/mcp/server.ts:80]() |
| **FTS5** | SQLite Full-Text Search extension used for high-speed node and template searching. | `templates_fts` [data/nodes.db:9]() |
| **Smart Parameters** | Abstractions that allow AI to use names (e.g., "True" branch) instead of indices. | `WorkflowDiffEngine` [src/services/workflow-diff-engine.ts:154]() |
| **Input Normalizer** | Repairs mangled HTTP payloads (e.g., dense numeric-index objects to arrays) before validation. | `CHANGELOG.md:14]() |

**Sources:** [src/mcp/server.ts:69-91](), [data/nodes.db:1-12](), [CHANGELOG.md:10-15]()

---

## Data Flow: Workflow Validation

The following diagram illustrates the multi-level validation strategy used when an AI agent attempts to create or update a workflow.

### Validation Sequence
"Ensuring AI-generated workflows are valid before deployment"

```mermaid
sequenceDiagram
    participant AI as AI Agent
    participant MCP as N8NDocumentationMCPServer
    participant WV as WorkflowValidator (src/services/workflow-validator.ts)
    participant EV as EnhancedConfigValidator (src/services/enhanced-config-validator.ts)
    participant DB as NodeRepository (src/database/node-repository.ts)

    AI->>MCP: Call n8n_validate_workflow
    MCP->>WV: validateWorkflow(json, profile)
    WV->>WV: validateWorkflowStructure()
    loop For Each Node
        WV->>EV: validateWithMode(nodeType, config, properties, mode)
        EV->>DB: getSchema(nodeType)
        DB-->>EV: Node Schema + Properties
        EV-->>WV: EnhancedValidationResult
    end
    WV->>WV: validateConnections()
    WV-->>MCP: WorkflowValidationResult
    MCP-->>AI: valid: boolean, errors: [], suggestions: []
```
**Sources:** [src/services/workflow-validator.ts:34](), [src/services/enhanced-config-validator.ts:60-66](), [src/mcp/server.ts:170-175]()

---

## Configuration Vocabulary

*   **`MCP_MODE`**: Determines the server's communication style. Options: `stdio` (default) or `http` [package.json:27]().
*   **`N8N_API_URL`**: The base URL of the target n8n instance to be managed [src/mcp/server.ts:35]().
*   **`N8N_API_KEY`**: The secret token used to authenticate management tools with the n8n API [src/mcp/server.ts:35]().
*   **`AUTH_TOKEN`**: A Bearer token used to secure the MCP server itself when running in HTTP mode [src/http-server-single-session.ts:120]().
*   **`NODE_DB_PATH`**: Environment variable to override the default location of the `nodes.db` SQLite file [dist/mcp/server.js:101]().
*   **`N8N_MCP_MAX_SESSIONS`**: Maximum number of concurrent sessions allowed in HTTP mode [src/http-server-single-session.ts:48]().
*   **`SESSION_TIMEOUT_MINUTES`**: Time before an inactive session is purged from memory [src/http-server-single-session.ts:117-119]().

**Sources:** [package.json:25-32](), [src/mcp/server.ts:30-40](), [src/http-server-single-session.ts:45-55](), [src/http-server-single-session.ts:115-125](), [dist/mcp/server.js:100-110]()