<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 16 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile.worker](Dockerfile.worker)
- [MCP.md](MCP.md)
- [README.md](README.md)
- [api-entrypoint.sh](api-entrypoint.sh)
- [bun.lock](bun.lock)
- [charts/agent-swarm/Chart.yaml](charts/agent-swarm/Chart.yaml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs-site/content/docs/(documentation)/guides/harness-configuration.mdx](docs-site/content/docs/(documentation)/guides/harness-configuration.mdx)
- [docs-site/content/docs/(documentation)/guides/harness-providers.mdx](docs-site/content/docs/(documentation)/guides/harness-providers.mdx)
- [docs-site/content/docs/(documentation)/index.mdx](docs-site/content/docs/(documentation)/index.mdx)
- [docs-site/content/docs/(documentation)/reference/environment-variables.mdx](docs-site/content/docs/(documentation)/reference/environment-variables.mdx)
- [docs-site/content/docs/(documentation)/reference/mcp-tools.mdx](docs-site/content/docs/(documentation)/reference/mcp-tools.mdx)
- [docs-site/content/docs/api-reference/index.mdx](docs-site/content/docs/api-reference/index.mdx)
- [docs-site/content/docs/api-reference/meta.json](docs-site/content/docs/api-reference/meta.json)
- [openapi.json](openapi.json)
- [package.json](package.json)
- [runbooks/harness-providers.md](runbooks/harness-providers.md)
- [scripts/e2e-workflow-redesign.sh](scripts/e2e-workflow-redesign.sh)
- [scripts/seed.default.json](scripts/seed.default.json)
- [scripts/seed.ts](scripts/seed.ts)
- [src/be/db.ts](src/be/db.ts)
- [src/be/migrations/103_schedule_target_type.sql](src/be/migrations/103_schedule_target_type.sql)
- [src/commands/provider-credentials.ts](src/commands/provider-credentials.ts)
- [src/commands/runner.ts](src/commands/runner.ts)
- [src/http.ts](src/http.ts)
- [src/http/prompt-templates.ts](src/http/prompt-templates.ts)
- [src/http/schedules.ts](src/http/schedules.ts)
- [src/http/tasks.ts](src/http/tasks.ts)
- [src/http/workflows.ts](src/http/workflows.ts)
- [src/prompts/base-prompt.ts](src/prompts/base-prompt.ts)
- [src/prompts/registry.ts](src/prompts/registry.ts)
- [src/prompts/resolver.ts](src/prompts/resolver.ts)
- [src/prompts/session-templates.ts](src/prompts/session-templates.ts)
- [src/providers/claude-adapter.ts](src/providers/claude-adapter.ts)
- [src/providers/codex-adapter.ts](src/providers/codex-adapter.ts)
- [src/providers/pi-mono-adapter.ts](src/providers/pi-mono-adapter.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/scheduler/index.ts](src/scheduler/index.ts)
- [src/scheduler/scheduler.test.ts](src/scheduler/scheduler.test.ts)
- [src/scheduler/scheduler.ts](src/scheduler/scheduler.ts)
- [src/server-user.ts](src/server-user.ts)
- [src/tests/aws-error-classifier.test.ts](src/tests/aws-error-classifier.test.ts)
- [src/tests/base-prompt.test.ts](src/tests/base-prompt.test.ts)
- [src/tests/bedrock-model-groups.test.ts](src/tests/bedrock-model-groups.test.ts)
- [src/tests/claude-adapter.test.ts](src/tests/claude-adapter.test.ts)
- [src/tests/codex-adapter.test.ts](src/tests/codex-adapter.test.ts)
- [src/tests/credential-check.test.ts](src/tests/credential-check.test.ts)
- [src/tests/model-control.test.ts](src/tests/model-control.test.ts)
- [src/tests/pi-mono-adapter.test.ts](src/tests/pi-mono-adapter.test.ts)
- [src/tests/prompt-template-github.test.ts](src/tests/prompt-template-github.test.ts)
- [src/tests/prompt-template-resolver.test.ts](src/tests/prompt-template-resolver.test.ts)
- [src/tests/prompt-template-session.test.ts](src/tests/prompt-template-session.test.ts)
- [src/tests/runner-repo-autostash.test.ts](src/tests/runner-repo-autostash.test.ts)
- [src/tests/schedule-target-type.test.ts](src/tests/schedule-target-type.test.ts)
- [src/tests/workflow-agent-task.test.ts](src/tests/workflow-agent-task.test.ts)
- [src/tests/workflow-input-redaction.test.ts](src/tests/workflow-input-redaction.test.ts)
- [src/tests/workflow-triggers-v2.test.ts](src/tests/workflow-triggers-v2.test.ts)
- [src/tests/workflow-versions.test.ts](src/tests/workflow-versions.test.ts)
- [src/tools/prompt-templates/preview.ts](src/tools/prompt-templates/preview.ts)
- [src/tools/schedules/create-schedule.ts](src/tools/schedules/create-schedule.ts)
- [src/tools/schedules/update-schedule.ts](src/tools/schedules/update-schedule.ts)
- [src/tools/send-task.ts](src/tools/send-task.ts)
- [src/tools/task-action.ts](src/tools/task-action.ts)
- [src/types.ts](src/types.ts)
- [src/utils/aws-error-classifier.ts](src/utils/aws-error-classifier.ts)
- [src/workflows/engine.ts](src/workflows/engine.ts)
- [src/workflows/executors/agent-task.ts](src/workflows/executors/agent-task.ts)
- [src/workflows/executors/index.ts](src/workflows/executors/index.ts)
- [src/workflows/executors/registry.ts](src/workflows/executors/registry.ts)
- [src/workflows/index.ts](src/workflows/index.ts)
- [src/workflows/input.ts](src/workflows/input.ts)
- [src/workflows/recovery.ts](src/workflows/recovery.ts)
- [src/workflows/resume.ts](src/workflows/resume.ts)
- [src/workflows/templates.ts](src/workflows/templates.ts)
- [src/workflows/triggers.ts](src/workflows/triggers.ts)
- [thoughts/taras/plans/2026-03-04-fix-buildSystemPrompt-missing-fields.md](thoughts/taras/plans/2026-03-04-fix-buildSystemPrompt-missing-fields.md)
- [thoughts/taras/plans/2026-03-18-workflow-redesign.md](thoughts/taras/plans/2026-03-18-workflow-redesign.md)
- [thoughts/taras/plans/2026-03-20-prompt-template-registry.md](thoughts/taras/plans/2026-03-20-prompt-template-registry.md)
- [ui/src/api/client.ts](ui/src/api/client.ts)
- [ui/src/api/types.ts](ui/src/api/types.ts)
- [ui/src/pages/agents/[id]/credentials-panel.tsx](ui/src/pages/agents/[id]/credentials-panel.tsx)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used throughout the `agent-swarm` codebase. It serves as a reference for engineers to map natural language concepts to specific code entities and implementation details.

## Core System Entities

### Lead Agent
The orchestrator of the swarm. A Lead Agent is responsible for receiving high-level tasks from external sources (Slack, GitHub, Email), planning the execution, and delegating sub-tasks to Worker Agents.
*   **Implementation**: A Lead Agent is an `Agent` record with `role: 'lead'` [src/types.ts:241-242](). It typically runs the `lead` command via the CLI [package.json:74]().
*   **Data Flow**: External triggers $\rightarrow$ Lead Agent $\rightarrow$ Task Creation $\rightarrow$ Worker Assignment.

### Worker Agent
An execution unit that runs in an isolated environment (typically a Docker container). Workers poll the API for assigned tasks and execute them using a specific Harness Provider.
*   **Implementation**: An `Agent` record with `role: 'worker'` [src/types.ts:241-242]().
*   **Execution**: Workers run the `worker` command [package.json:72](), which initiates a polling loop to claim tasks from the `unassigned` pool [src/types.ts:165]().

### Harness Provider
An abstraction layer that allows the swarm to use different AI coding assistants or LLM runtimes to execute tasks.
*   **Implementation**: Classes implementing the `ProviderAdapter` interface [src/providers/index.ts]().
*   **Supported Providers**: 
    *   `claude`: Anthropic's Claude Code CLI [src/providers/claude-adapter.ts]().
    *   `codex`: OpenAI's Codex CLI [src/providers/codex-adapter.ts]().
    *   `pi`: The `pi-mono` backend for various models [src/providers/pi-mono-adapter.ts]().
    *   `claude-managed`: Anthropic's cloud-hosted sandboxes [docker-entrypoint.sh:45]().

### Task (AgentTask)
The fundamental unit of work. Tasks track the lifecycle of a request from `pending` to `completed` or `failed`.
*   **Implementation**: Defined by the `AgentTask` schema [src/types.ts:474-539]().
*   **Status Lifecycle**: `backlog` $\rightarrow$ `unassigned` $\rightarrow$ `offered` $\rightarrow$ `pending` $\rightarrow$ `in_progress` $\rightarrow$ `completed`/`failed` [src/types.ts:163-175]().

---

## Conceptual Mappings

### Natural Language to Code Space: Orchestration
The following diagram maps the high-level orchestration concepts to the specific classes and functions that handle them.

Title: Orchestration Concept Mapping
```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["Delegation"]
        B["Execution Loop"]
        C["Task Pool"]
    end

    subgraph "Code Entity Space"
        A1["send-task tool"]
        A2["src/tools/send-task.ts"]
        B1["Agent Runtime"]
        B2["src/commands/runner.ts"]
        C1["AgentTaskStatus.unassigned"]
        C2["src/be/db.ts: getUnassignedTasks"]
    end

    A -- "Implemented by" --> A1
    A1 -- "Defined in" --> A2
    B -- "Managed by" --> B1
    B1 -- "Logic in" --> B2
    C -- "Query via" --> C1
    C1 -- "Helper in" --> C2
```
**Sources**: [src/tools/send-task.ts:1-50](), [src/commands/runner.ts:1-150](), [src/types.ts:163-175](), [src/be/db.ts:1-200]().

### Natural Language to Code Space: Environment & Identity
This diagram maps how an agent's "personality" and "environment" are materialized in the code.

Title: Identity and Environment Mapping
```mermaid
graph TD
    subgraph "Natural Language Concept"
        ID["Agent Identity"]
        ENV["Execution Sandbox"]
        MEM["Long-term Memory"]
    end

    subgraph "Code Entity Space"
        ID1["SOUL.md / CLAUDE.md"]
        ID2["src/prompts/defaults.ts"]
        ENV1["Docker Worker"]
        ENV2["Dockerfile.worker"]
        MEM1["SQLite-vec Store"]
        MEM2["src/be/db.ts: loadSqliteVec"]
    end

    ID -- "Templates in" --> ID1
    ID1 -- "Generated by" --> ID2
    ENV -- "Built from" --> ENV1
    ENV1 -- "Configured in" --> ENV2
    MEM -- "Stored in" --> MEM1
    MEM1 -- "Initialized in" --> MEM2
```
**Sources**: [src/prompts/defaults.ts:1-30](), [Dockerfile.worker:1-100](), [src/be/db.ts:159-177]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol. Used for agent-to-tool communication. | [src/http.ts](), [MCP.md]() |
| **OTel** | OpenTelemetry. Used for distributed tracing and metrics. | [src/otel.ts](), [src/telemetry.ts]() |
| **HITL** | Human-in-the-loop. Workflows that require human approval. | [src/types.ts:34-36](), [src/http/tasks.ts]() |
| **VCS** | Version Control System. Refers to GitHub, GitLab, etc. | [src/vcs/index.ts](), [src/types.ts:515]() |
| **WAL** | Write-Ahead Logging. The SQLite journal mode used for concurrency. | [src/be/db.ts:208]() |
| **DAG** | Directed Acyclic Graph. The structure of Swarm Workflows. | [src/workflows/engine.ts]() |
| **x402** | Experimental micropayment protocol for agent transactions. | [package.json:152-154](), [src/types.ts]() |

---

## Key Data Structures

### AgentTaskStatus
The status of a task determines its visibility to the swarm.
*   **Terminal Statuses**: `completed`, `failed`, `cancelled`, `superseded`. Once a task reaches these states, it is no longer processed [src/types.ts:193-198]().
*   **Sources**: [src/types.ts:163-175]().

### Model Tier
A normalization layer for LLM models across different providers (e.g., `smol`, `regular`, `smart`, `ultra`).
*   **Resolution**: The `resolveTaskModelSelection` function maps these tiers to specific model strings based on the `HARNESS_PROVIDER` [src/types.ts:142-159]().
*   **Sources**: [src/types.ts:12-79]().

### Active Session
Represents a running instance of an agent executing a task. Used for heartbeats and crash recovery.
*   **Cleanup**: Stale sessions are cleaned up by the `active-sessions/cleanup` endpoint [openapi.json:245-279]().
*   **Sources**: [src/be/db.ts:7](), [openapi.json:32-244]().

---

## System Architecture Flow

Title: Task Execution Data Flow
```mermaid
sequenceDiagram
    participant U as User/Trigger
    participant L as Lead Agent
    participant DB as SQLite DB
    participant W as Worker Agent
    participant HP as Harness Provider

    U->>L: Assign Task
    L->>DB: Create AgentTask (status: unassigned)
    W->>DB: Poll for unassigned tasks
    DB-->>W: Return Task ID
    W->>DB: Update Task (status: pending, owner: agentId)
    W->>HP: Initialize Session (Claude/Codex/Pi)
    HP->>W: Stream Logs/Events
    W->>DB: Store Progress & Learnings
    W->>DB: Update Task (status: completed)
    W->>L: Notify Completion
```
**Sources**: [src/commands/runner.ts:1-200](), [src/be/db.ts:121-142](), [src/types.ts:163-175](), [src/providers/index.ts]().