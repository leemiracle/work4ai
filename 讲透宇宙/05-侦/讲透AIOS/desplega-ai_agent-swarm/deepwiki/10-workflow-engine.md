<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 10 Workflow Engine · fetched 2026-11-16 -->

# Workflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/concepts/workflows.mdx](docs-site/content/docs/(documentation)/concepts/workflows.mdx)
- [docs-site/content/docs/(documentation)/guides/github-integration.mdx](docs-site/content/docs/(documentation)/guides/github-integration.mdx)
- [scripts/e2e-workflow-redesign.sh](scripts/e2e-workflow-redesign.sh)
- [src/http/workflows.ts](src/http/workflows.ts)
- [src/tests/workflow-input-redaction.test.ts](src/tests/workflow-input-redaction.test.ts)
- [src/tests/workflow-triggers-v2.test.ts](src/tests/workflow-triggers-v2.test.ts)
- [src/tests/workflow-versions.test.ts](src/tests/workflow-versions.test.ts)
- [src/workflows/engine.ts](src/workflows/engine.ts)
- [src/workflows/executors/index.ts](src/workflows/executors/index.ts)
- [src/workflows/executors/registry.ts](src/workflows/executors/registry.ts)
- [src/workflows/index.ts](src/workflows/index.ts)
- [src/workflows/input.ts](src/workflows/input.ts)
- [src/workflows/recovery.ts](src/workflows/recovery.ts)
- [src/workflows/resume.ts](src/workflows/resume.ts)
- [src/workflows/templates.ts](src/workflows/templates.ts)
- [src/workflows/triggers.ts](src/workflows/triggers.ts)
- [thoughts/taras/plans/2026-03-18-workflow-redesign.md](thoughts/taras/plans/2026-03-18-workflow-redesign.md)

</details>



The Workflow Engine is a high-level orchestration layer that allows users to define multi-step AI agent pipelines as Directed Acyclic Graphs (DAGs). It provides a durable, event-driven execution environment where steps (nodes) are executed by specialized classes called Executors.

The engine is designed for reliability, featuring atomic checkpointing after every step, which allows workflows to survive server restarts and resume from the last successful node.

### Core Components

The engine is built on four primary architectural pillars:

| Component | Description | Key Code Entity |
|-----------|-------------|-----------------|
| **Engine** | Orchestrates the graph traversal, manages state, and handles persistence. | `walkGraph` [src/workflows/engine.ts:146-155]() |
| **Executors** | Specialized classes that implement the logic for each node type (e.g., creating a task, running a script). | `BaseExecutor` [src/workflows/executors/base.ts:4-8]() |
| **Triggers** | External entry points that initiate a workflow run (Webhooks, Schedules, or Manual). | `handleWebhookTrigger` [src/workflows/triggers.ts:71-76]() |
| **Registry** | A central singleton that manages the available executor types and their schemas. | `ExecutorRegistry` [src/workflows/executors/registry.ts:22-23]() |

**Sources:** [src/workflows/engine.ts:45-60](), [src/workflows/executors/registry.ts:63-82](), [docs-site/content/docs/(documentation)/concepts/workflows.mdx:8-16]()

---

### Execution Lifecycle

The transition from a natural language request or external event to code execution follows a structured path. When a trigger is activated, the engine initializes a `WorkflowRun` and begins walking the graph.

#### Workflow Invocation Flow
This diagram illustrates how external triggers are translated into the execution of specific code entities.

```mermaid
graph TD
    subgraph "Natural Language & External Space"
        A["Webhook (HTTP POST)"]
        B["Cron Schedule"]
        C["Manual Trigger (MCP/UI)"]
    end

    subgraph "Code Entity Space"
        D["handleWebhookTrigger"]
        E["handleScheduleTrigger"]
        F["startWorkflowExecution"]
        G["walkGraph"]
        H["ExecutorRegistry"]
        I["BaseExecutor.execute()"]
    end

    A --> D
    B --> E
    C --> F
    D --> F
    E --> F
    F --> G
    G --> H
    H --> I
```
**Sources:** [src/workflows/engine.ts:55-60](), [src/workflows/triggers.ts:71-76](), [src/workflows/triggers.ts:142-146]()

---

### Key Features

#### 1. Checkpoint Durability
The engine uses an "event-loop" style walker. Instead of keeping a long-running process in memory, it performs an atomic database write after every node completion via `checkpointStep` [src/workflows/engine.ts:15](). If the system crashes, `recoverIncompleteRuns` [src/workflows/recovery.ts:29-30]() scans the database on startup to resume "running" or "waiting" workflows.

#### 2. Fan-out and Convergence
Workflows support parallel execution. If a node's `next` field contains an array of IDs, the engine dispatches all of them simultaneously. Downstream nodes automatically act as convergence points, waiting for all incoming edges to complete before they are triggered.

#### 3. Input Resolution and Redaction
Workflow inputs can reference environment variables (`${VAR}`) or system secrets (`secret.NAME`). The engine resolves these at runtime using `resolveInputs` [src/workflows/input.ts:12-20](). To prevent credential leakage, sensitive values are scrubbed using `redactSecretsForStorage` [src/workflows/input.ts:99-102]() before being persisted to the database.

#### 4. Port-Based Routing
Executors can return specific "ports" (e.g., `match`, `no_match`, `timeout`) to control conditional logic. The engine uses `getSuccessors` [src/workflows/definition.ts:17]() to resolve which nodes to trigger based on the returned port name.

---

### System Integration Map

The Workflow Engine acts as a bridge between external integrations (like GitHub or Slack) and the internal Agent Runtime.

```mermaid
graph LR
    subgraph "Triggers"
        WH["Webhook"]
        SCH["Schedule"]
    end

    subgraph "Engine Core"
        ENG["engine.ts: walkGraph"]
        DB[("SQLite: workflow_runs")]
    end

    subgraph "Executors"
        AT["AgentTaskExecutor"]
        SC["ScriptExecutor"]
        LLM["RawLlmExecutor"]
    end

    subgraph "Internal Systems"
        RUN["Agent Runtime"]
        VCS["VCS Integration"]
    end

    WH --> ENG
    SCH --> ENG
    ENG <--> DB
    ENG --> AT
    ENG --> SC
    ENG --> LLM
    AT --> RUN
    LLM --> RUN
    SC --> VCS
```
**Sources:** [src/workflows/index.ts:52-77](), [src/workflows/executors/registry.ts:63-82](), [docs-site/content/docs/(documentation)/concepts/workflows.mdx:20-35]()

---

### Child Pages

For detailed technical specifications, refer to the following sub-pages:

*   **[Workflow Engine Internals](#10.1)**: Deep dive into the graph walker, checkpoint logic, recovery mechanisms, and the retry poller.
*   **[Workflow Executors](#10.2)**: Documentation for all 11 built-in executor types, including their Zod configuration schemas and output formats.
*   **[Workflow Triggers and HTTP API](#10.3)**: Details on configuring Webhooks (HMAC), Schedules, and managing workflows via the REST API or MCP tools.

**Sources:** [src/workflows/engine.ts:1-24](), [src/workflows/resume.ts:1-24](), [src/http/workflows.ts:39-174]()

---

