<!-- source: DeepWiki mcp.deepwiki.com · repo holaboss-ai/holaOS · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/banner.png](docs/images/banner.png)
- [docs/images/control-panel.png](docs/images/control-panel.png)
- [docs/images/desktop-workspace.png](docs/images/desktop-workspace.png)
- [docs/images/marketplace.png](docs/images/marketplace.png)
- [docs/images/mem-tree.png](docs/images/mem-tree.png)
- [runtime/api-server/src/agent-capability-registry.test.ts](runtime/api-server/src/agent-capability-registry.test.ts)
- [runtime/api-server/src/agent-capability-registry.ts](runtime/api-server/src/agent-capability-registry.ts)
- [runtime/api-server/src/agent-runtime-prompt.test.ts](runtime/api-server/src/agent-runtime-prompt.test.ts)
- [runtime/api-server/src/agent-runtime-prompt.ts](runtime/api-server/src/agent-runtime-prompt.ts)
- [runtime/api-server/src/app.test.ts](runtime/api-server/src/app.test.ts)
- [runtime/api-server/src/app.ts](runtime/api-server/src/app.ts)
- [runtime/api-server/src/claimed-input-executor.test.ts](runtime/api-server/src/claimed-input-executor.test.ts)
- [runtime/api-server/src/claimed-input-executor.ts](runtime/api-server/src/claimed-input-executor.ts)
- [runtime/api-server/src/main-session-event-worker.test.ts](runtime/api-server/src/main-session-event-worker.test.ts)
- [runtime/api-server/src/main-session-event-worker.ts](runtime/api-server/src/main-session-event-worker.ts)
- [runtime/api-server/src/runtime-agent-tools.test.ts](runtime/api-server/src/runtime-agent-tools.test.ts)
- [runtime/api-server/src/runtime-agent-tools.ts](runtime/api-server/src/runtime-agent-tools.ts)
- [runtime/api-server/src/session-checkpoint.test.ts](runtime/api-server/src/session-checkpoint.test.ts)
- [runtime/api-server/src/session-checkpoint.ts](runtime/api-server/src/session-checkpoint.ts)
- [runtime/harness-host/src/pi.test.ts](runtime/harness-host/src/pi.test.ts)
- [runtime/harness-host/src/pi.ts](runtime/harness-host/src/pi.ts)
- [runtime/harnesses/src/model-routing.ts](runtime/harnesses/src/model-routing.ts)
- [runtime/harnesses/src/runtime-agent-tools.ts](runtime/harnesses/src/runtime-agent-tools.ts)
- [runtime/harnesses/src/runtime-capability-tools.ts](runtime/harnesses/src/runtime-capability-tools.ts)
- [runtime/harnesses/src/runtime-tool-capability-client.ts](runtime/harnesses/src/runtime-tool-capability-client.ts)
- [runtime/state-store/src/store.test.ts](runtime/state-store/src/store.test.ts)
- [runtime/state-store/src/store.ts](runtime/state-store/src/store.ts)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components of the holaOS codebase. It serves as a reference for developers to understand the specific vocabulary used in code comments, variable names, and documentation.

## Core System Entities

### Workspace
The primary unit of isolation and data ownership in holaOS. A workspace is a directory containing the agent's environment, including its configuration (`workspace.yaml`), files, apps, and local state.
*   **Code Pointer:** [runtime/state-store/src/store.ts:133-158]() (WorkspaceRecord definition), [runtime/state-store/src/store.ts:31-45]() (Identity and filesystem markers).
*   **Implementation:** Workspaces are represented in the database via `WorkspaceRecord`. They are identified on the filesystem by a hidden `.holaboss/state/workspace_id` file [runtime/state-store/src/store.test.ts:44-46]().

### Runtime
The portable execution engine that powers holaOS. It consists of an API server, a state store (SQLite), and the agent harness. It can run embedded within the Electron app or as a standalone service.
*   **Code Pointer:** [runtime/api-server/src/app.ts:212-250]() (BuildRuntimeApiServerOptions), [runtime/api-server/src/app.ts:1145-1170]() (Server bootstrap).
*   **Implementation:** Managed as a background process. It handles queue workers (`RuntimeQueueWorker`), cron jobs (`RuntimeCronWorker`), and the evolution pipeline (`RuntimeEvolveWorker`) [runtime/api-server/src/app.ts:42-61]().

### Agent Harness
The stable execution boundary where LLMs interact with tools, skills, and the environment. It abstracts specific model implementations from the operational logic.
*   **Code Pointer:** [runtime/harness-host/src/pi.ts:120-127]() (PiSessionHandle), [runtime/api-server/src/claimed-input-executor.ts:31-35]() (Harness adapter resolution).
*   **Implementation:** The primary harness is `pi` (based on `pi-coding-agent`), which manages tool definitions, MCP bindings, and session state [runtime/harness-host/src/pi.ts:17-39]().

### Operator Surface
The UI area where a user (Operator) or an Agent can interact with the system. Surfaces include the Browser, Editor, and App Surfaces.
*   **Code Pointer:** [runtime/api-server/src/agent-runtime-prompt.ts:30-44]() (AgentOperatorSurfaceContext).

## Execution & Memory Concepts

### Turn
A single cycle of agent execution, beginning with an input (user message or cron trigger) and ending with a result.
*   **Code Pointer:** [runtime/api-server/src/claimed-input-executor.ts:15-18]() (processClaimedInput), [runtime/api-server/src/claimed-input-executor.ts:63-68]() (Turn output capture).

### Session Context Compression (Compaction)
A safety mechanism that summarizes old conversation history to stay within LLM context limits while preserving goals and progress.
*   **Code Pointer:** [runtime/api-server/src/session-checkpoint.ts:44-58]() (Compaction logic), [runtime/harness-host/src/pi.ts:209-211]() (Context window thresholds).
*   **Implementation:** Uses a `SessionManager` to perform "Safe Session Compaction," merging structured checkpoints back into the live session [runtime/api-server/src/claimed-input-executor.test.ts:141-178]().

### Evolve
A background process where the system analyzes past turns to promote useful patterns into "Skills" or permanent memory.
*   **Code Pointer:** [runtime/api-server/src/evolve-worker.ts:48-50]() (RuntimeEvolveWorker), [runtime/api-server/src/evolve.ts:51-52]().

### Skill
A reusable, structured prompt or tool definition stored as Markdown within the workspace, often generated by the Evolve process.
*   **Code Pointer:** [runtime/api-server/src/claimed-input-executor.ts:74-77]() (resolveWorkspaceSkills), [runtime/api-server/src/claimed-input-executor.test.ts:124-139]() (Skill fixture creation).

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol. A standard for connecting AI models to data sources and tools. | [runtime/api-server/src/app.ts:149-151]() |
| **RAG** | Retrieval-Augmented Generation. Used to recall local workspace facts into the agent's prompt. | [README.md:49-50]() |
| **Lab** | A temporary "draft" workspace used for onboarding or isolated task experimentation. | [runtime/state-store/src/store.test.ts:68-90]() |
| **Teammate** | A specialized agent persona with specific capabilities (e.g., "General", "Research"). | [runtime/state-store/src/store.ts:38-59]() |
| **Proposal** | A suggested change to memory or a task that requires user approval. | [runtime/api-server/src/app.ts:26-28]() |

## Architectural Mapping

### Natural Language to Code Entity Space: Execution Pipeline
This diagram bridges high-level concepts of "running a task" to the specific classes and files that handle them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["'Run an Agent Task'"]
        B["'Save Progress'"]
        C["'Call a Tool'"]
    end

    subgraph "Code Entity Space"
        A1["claimed-input-executor.ts"]
        A2["processClaimedInput()"]
        B1["session-checkpoint.ts"]
        B2["RuntimeStateStore.db"]
        C1["runtime-agent-tools.ts"]
        C2["McpServerDefinition"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
```
**Sources:** [runtime/api-server/src/claimed-input-executor.ts:15-23](), [runtime/api-server/src/session-checkpoint.ts:1-20](), [runtime/api-server/src/runtime-agent-tools.ts:32-35]().

### Natural Language to Code Entity Space: System Services
This diagram maps core system capabilities to the internal services that implement them.

```mermaid
graph LR
    subgraph "System Capability"
        S1["'Auto-fetch Data'"]
        S2["'Run Apps'"]
        S3["'Search Web'"]
    end

    subgraph "Code Entity Space"
        C1["RuntimeIntegrationContextAutofetchWorker"]
        C2["RuntimeAppLifecycleExecutor"]
        C3["DesktopBrowserToolService"]
        D1["integrations.ts"]
        D2["app-lifecycle-worker.ts"]
    end

    S1 --> C1
    C1 --> D1
    S2 --> C2
    C2 --> D2
    S3 --> C3
```
**Sources:** [runtime/api-server/src/app.ts:138-140](), [runtime/api-server/src/app.ts:97-99](), [runtime/api-server/src/app.ts:116-119]().

## Component Definitions

### Runtime API Server (`app.ts`)
The Fastify-based entry point for the runtime. It coordinates all background workers and provides the REST/WebSocket interface for the Desktop app.
*   **Code Pointer:** [runtime/api-server/src/app.ts:10-40]().

### State Store (`RuntimeStateStore`)
The persistence layer. It manages two SQLite databases: `host-state.db` for global metadata and `runtime.db` (per workspace) for session-specific data.
*   **Code Pointer:** [runtime/state-store/src/store.ts:15-30]().

### Agent Prompt Composer (`agent-runtime-prompt.ts`)
The logic responsible for assembling the system prompt, context messages, and capability policies into a final payload for the LLM.
*   **Code Pointer:** [runtime/api-server/src/agent-runtime-prompt.ts:138-145]() (AgentPromptComposition).

### App Lifecycle Executor (`app-lifecycle-worker.ts`)
Manages the lifecycle of workspace apps (Dashboard, Automations), including setup, health checks, and port allocation.
*   **Code Pointer:** [runtime/api-server/src/app.ts:92-99]().

**Sources:** [runtime/api-server/src/app.ts:1-150](), [runtime/state-store/src/store.ts:1-100](), [runtime/api-server/src/claimed-input-executor.ts:1-100](), [runtime/harness-host/src/pi.ts:1-100]().