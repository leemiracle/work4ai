<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 13 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/agentflow/package.json](packages/agentflow/package.json)
- [packages/components/package.json](packages/components/package.json)
- [packages/components/src/Interface.ts](packages/components/src/Interface.ts)
- [packages/components/src/utils.ts](packages/components/src/utils.ts)
- [packages/observe/package.json](packages/observe/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/src/Interface.ts](packages/server/src/Interface.ts)
- [packages/server/src/database/entities/Assistant.ts](packages/server/src/database/entities/Assistant.ts)
- [packages/server/src/database/entities/ChatFlow.ts](packages/server/src/database/entities/ChatFlow.ts)
- [packages/server/src/database/entities/ChatMessage.ts](packages/server/src/database/entities/ChatMessage.ts)
- [packages/server/src/database/entities/ChatMessageFeedback.ts](packages/server/src/database/entities/ChatMessageFeedback.ts)
- [packages/server/src/database/entities/Credential.ts](packages/server/src/database/entities/Credential.ts)
- [packages/server/src/database/entities/Tool.ts](packages/server/src/database/entities/Tool.ts)
- [packages/server/src/database/entities/Variable.ts](packages/server/src/database/entities/Variable.ts)
- [packages/server/src/database/entities/index.ts](packages/server/src/database/entities/index.ts)
- [packages/server/src/database/migrations/mariadb/index.ts](packages/server/src/database/migrations/mariadb/index.ts)
- [packages/server/src/database/migrations/mysql/index.ts](packages/server/src/database/migrations/mysql/index.ts)
- [packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts](packages/server/src/database/migrations/postgres/1710497452584-FieldTypes.ts)
- [packages/server/src/database/migrations/postgres/index.ts](packages/server/src/database/migrations/postgres/index.ts)
- [packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts](packages/server/src/database/migrations/sqlite/1693923551694-ModifyCredential.ts)
- [packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts](packages/server/src/database/migrations/sqlite/1693924207475-ModifyTool.ts)
- [packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts](packages/server/src/database/migrations/sqlite/1707213619308-AddFeedback.ts)
- [packages/server/src/database/migrations/sqlite/index.ts](packages/server/src/database/migrations/sqlite/index.ts)
- [packages/server/src/enterprise/controllers/account.controller.ts](packages/server/src/enterprise/controllers/account.controller.ts)
- [packages/server/src/enterprise/routes/account.route.ts](packages/server/src/enterprise/routes/account.route.ts)
- [packages/server/src/index.ts](packages/server/src/index.ts)
- [packages/server/src/routes/index.ts](packages/server/src/routes/index.ts)
- [packages/server/src/utils/constants.ts](packages/server/src/utils/constants.ts)
- [packages/server/src/utils/index.ts](packages/server/src/utils/index.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/api/account.api.js](packages/ui/src/api/account.api.js)
- [packages/ui/src/api/feedback.js](packages/ui/src/api/feedback.js)
- [packages/ui/src/routes/MainRoutes.jsx](packages/ui/src/routes/MainRoutes.jsx)
- [packages/ui/src/utils/genericHelper.js](packages/ui/src/utils/genericHelper.js)
- [packages/ui/src/views/organization/index.jsx](packages/ui/src/views/organization/index.jsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This glossary defines codebase-specific terms, technical jargon, and domain concepts used throughout the Flowise monorepo. It serves as a reference for engineers to understand the underlying implementation and data flow of the system.

## Core System Concepts

### Chatflow
A Directed Acyclic Graph (DAG) representing a linear or branching conversational workflow. Chatflows are the legacy execution model in Flowise, typically used for RAG (Retrieval Augmented Generation) and simple LLM chains.
*   **Implementation**: Defined by the `ChatFlow` entity [packages/server/src/database/entities/ChatFlow.ts:11-11]().
*   **Execution**: Traversed and executed using `buildChatflow` [packages/server/src/utils/buildChatflow.ts:1-22]().

### Agentflow
A stateful graph execution model that allows for loops, conditional branching, and multi-agent orchestration. Unlike Chatflows, Agentflows can maintain internal state across nodes and use a domain-driven modular architecture.
*   **Implementation**: Handled by the `@flowiseai/agentflow` package [packages/agentflow/package.json:2-4]() and the `executeAgentFlow` function [packages/server/src/utils/buildChatflow.ts:72-72]().
*   **Execution**: Orchestrated via `buildAgentGraph` [packages/server/src/utils/buildChatflow.ts:67-67]() and `executeAgentFlow` [packages/server/src/utils/buildAgentflow.ts:170-172]().

### NodesPool
A singleton registry that dynamically loads and manages all available component nodes from the `packages/components` directory during server initialization.
*   **Initialization**: Managed in `App.initDatabase` [packages/server/src/index.ts:97-100]().
*   **Storage**: Scans for exported node classes and stores them in `this.nodesPool.componentNodes` [packages/server/src/index.ts:141-142]().

### Credentials
Encrypted configuration data (API keys, secrets) required by nodes to interact with external providers (e.g., OpenAI, Anthropic).
*   **Storage**: Encrypted using AES-256 via `crypto-js` [packages/server/src/utils/index.ts:43-44]().
*   **Entity**: Defined in the `Credential` entity [packages/server/src/database/entities/Credential.ts:1-1]() and managed in `databaseEntities` [packages/server/src/utils/index.ts:99-99]().

---

## Technical Mapping: Natural Language to Code Entities

The following diagram maps high-level system concepts to their specific class and file representations within the codebase.

**Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TheWorkflow"]
        B["APlugin"]
        C["APISecret"]
        D["TheEngine"]
    end

    subgraph "CodeEntitySpace"
        A1["ChatFlowEntity"]
        A2["AgentflowPackage"]
        B1["INodeInterface"]
        B2["NodesPoolClass"]
        C1["CredentialEntity"]
        C2["getEncryptionKey"]
        D1["AppClass"]
        D2["QueueManager"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
```
Sources: [packages/server/src/database/entities/ChatFlow.ts:11-11](), [packages/server/src/index.ts:63-79](), [packages/server/src/utils/index.ts:95-106](), [packages/components/src/Interface.ts:150-164](), [packages/server/src/index.ts:25-25]()

---

## Execution & Infrastructure Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Queue Mode** | A distributed execution mode where tasks are offloaded to Redis/BullMQ workers. | `MODE.QUEUE` [packages/server/src/index.ts:137-137]() |
| **AbortControllerPool** | Manages the cancellation of long-running LLM requests or stream interruptions. | `AbortControllerPool` [packages/server/src/index.ts:66-66]() |
| **CachePool** | In-memory storage for managing session-specific data and LLM caching. | `CachePool` [packages/server/src/index.ts:67-67]() |
| **SSEStreamer** | Server-Sent Events utility used to stream LLM tokens and execution logs to the UI. | `SSEStreamer` [packages/server/src/index.ts:71-71]() |
| **Identity Manager** | Manages authentication, identity providers, and user sessions. | `IdentityManager` [packages/server/src/index.ts:72-72]() |
| **UsageCacheManager** | Tracks and caches resource usage for quota enforcement. | `UsageCacheManager` [packages/server/src/index.ts:76-76]() |

Sources: [packages/server/src/index.ts:64-79](), [packages/server/src/index.ts:137-137]()

---

## Data Flow Diagram: Request Lifecycle

This diagram traces an incoming prediction request through the execution engines to the final response.

**Request Execution Flow**
```mermaid
sequenceDiagram
    participant API as "flowiseApiV1Router"
    participant Engine as "buildChatflow / executeAgentFlow"
    participant Pool as "NodesPool"
    participant DB as "AppDataSource"
    participant Provider as "ExternalAISDK"

    API->>DB: "Fetch ChatFlow Entity"
    DB-->>API: "Flow JSON Data"
    API->>Pool: "Get Node Instances"
    Pool-->>API: "Loaded INode Classes"
    API->>Engine: "Execute Graph (BFS or State Graph)"
    Engine->>DB: "Get Encrypted Credentials"
    DB-->>Engine: "Encrypted Data"
    Engine->>Engine: "decryptCredentialData()"
    Engine->>Provider: "Invoke SDK (@langchain/openai)"
    Provider-->>Engine: "LLM Response / Stream"
    Engine-->>API: "Final Output"
    API->>DB: "Save ChatMessage Entity"
```
Sources: [packages/server/src/index.ts:29-29](), [packages/server/src/utils/buildChatflow.ts:43-52](), [packages/server/src/utils/index.ts:95-106](), [packages/server/src/index.ts:86-100](), [packages/server/src/utils/buildAgentflow.ts:170-172]()

---

## Component Domain Jargon

### INode Interface
The base contract that every component in `packages/components` must implement. It defines the node's inputs, outputs, and execution logic (`init` or `run`).
*   **Definition**: `INode` in `Interface.ts` [packages/components/src/Interface.ts:150-164]().

### NodeVM Sandbox
A secure execution environment using `vm2` for running custom JavaScript code while restricting access to sensitive Node.js built-ins.
*   **Whitelisting**: Controlled via `availableDependencies` [packages/components/src/utils.ts:55-114]() and `defaultAllowBuiltInDep` [packages/components/src/utils.ts:118-118]().

### MCP (Model Context Protocol)
A protocol integration allowing Flowise to connect with external tool servers.
*   **Implementation**: Managed via packages like `@modelcontextprotocol/sdk` [packages/server/package.json:68-68]() and integrated in `CustomMcpServer` entities [packages/server/src/utils/index.ts:105-105]().

### Variable Resolution
The system that replaces placeholders like `{{question}}` or `{{$vars.name}}` with actual runtime values.
*   **Logic**: Handled in `resolveVariables` [packages/server/src/utils/buildChatflow.ts:52-52]() and `replaceInputsWithConfig` [packages/server/src/utils/buildChatflow.ts:55-55]().

Sources: [packages/components/src/Interface.ts:150-164](), [packages/components/src/utils.ts:55-121](), [packages/server/package.json:97-97](), [packages/server/src/utils/index.ts:105-105]()

---

## Abbreviations

*   **RAG**: Retrieval Augmented Generation.
*   **BFS**: Breadth-First Search (used for Chatflow traversal) [packages/server/src/utils/index.ts:155-207]().
*   **SSE**: Server-Sent Events [packages/server/src/index.ts:131-135]().
*   **MCP**: Model Context Protocol [packages/server/package.json:97-97]().
*   **OTEL**: OpenTelemetry (used for system observability) [packages/server/src/index.ts:21-21]().
*   **HITL**: Human-In-The-Loop (supported in Agentflows via `IHumanInput`) [packages/server/src/utils/buildAgentflow.ts:10-10]().

Sources:
- [packages/server/src/index.ts:1-166]()
- [packages/server/src/utils/index.ts:1-213]()
- [packages/components/src/Interface.ts:1-213]()
- [packages/components/src/utils.ts:55-127]()
- [packages/server/src/utils/buildChatflow.ts:1-202]()
- [packages/server/src/utils/buildAgentflow.ts:1-203]()
- [packages/agentflow/package.json:1-40]()