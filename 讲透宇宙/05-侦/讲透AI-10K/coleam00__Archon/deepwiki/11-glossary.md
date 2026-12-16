<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/scripts/__tests__/merge-queue.test.ts](.archon/scripts/__tests__/merge-queue.test.ts)
- [.archon/workflows/sdlc/.shared/launch.ts](.archon/workflows/sdlc/.shared/launch.ts)
- [.archon/workflows/sdlc/.shared/merge.ts](.archon/workflows/sdlc/.shared/merge.ts)
- [.archon/workflows/sdlc/.shared/own-prs.ts](.archon/workflows/sdlc/.shared/own-prs.ts)
- [.archon/workflows/sdlc/.shared/policy/merge.md](.archon/workflows/sdlc/.shared/policy/merge.md)
- [.archon/workflows/sdlc/README.md](.archon/workflows/sdlc/README.md)
- [.archon/workflows/sdlc/build-queue/scripts/ruling.ts](.archon/workflows/sdlc/build-queue/scripts/ruling.ts)
- [.archon/workflows/sdlc/merge-queue/archon-merge-queue.yaml](.archon/workflows/sdlc/merge-queue/archon-merge-queue.yaml)
- [.archon/workflows/sdlc/merge-queue/commands/sweep.md](.archon/workflows/sdlc/merge-queue/commands/sweep.md)
- [.archon/workflows/sdlc/merge-queue/scripts/facts.ts](.archon/workflows/sdlc/merge-queue/scripts/facts.ts)
- [.archon/workflows/sdlc/merge-queue/scripts/gate.ts](.archon/workflows/sdlc/merge-queue/scripts/gate.ts)
- [.archon/workflows/sdlc/merge-queue/scripts/record.ts](.archon/workflows/sdlc/merge-queue/scripts/record.ts)
- [.archon/workflows/sdlc/merge-queue/scripts/ruling.ts](.archon/workflows/sdlc/merge-queue/scripts/ruling.ts)
- [.archon/workflows/sdlc/review/commands/review-synthesize.md](.archon/workflows/sdlc/review/commands/review-synthesize.md)
- [.claude/skills/archon-cli/operate/queues.md](.claude/skills/archon-cli/operate/queues.md)
- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/adapters/package.json](packages/adapters/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/db/workflows.resume-cas.integration.test.ts](packages/core/src/db/workflows.resume-cas.integration.test.ts)
- [packages/core/src/db/workflows.ts](packages/core/src/db/workflows.ts)
- [packages/core/src/workflows/store-adapter.test.ts](packages/core/src/workflows/store-adapter.test.ts)
- [packages/core/src/workflows/store-adapter.ts](packages/core/src/workflows/store-adapter.ts)
- [packages/docs-web/package.json](packages/docs-web/package.json)
- [packages/docs-web/src/content/docs/getting-started/sdlc-factory.md](packages/docs-web/src/content/docs/getting-started/sdlc-factory.md)
- [packages/docs-web/src/content/docs/reference/sdlc-workflows.md](packages/docs-web/src/content/docs/reference/sdlc-workflows.md)
- [packages/git/package.json](packages/git/package.json)
- [packages/isolation/package.json](packages/isolation/package.json)
- [packages/paths/package.json](packages/paths/package.json)
- [packages/providers/package.json](packages/providers/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/web/package.json](packages/web/package.json)
- [packages/workflows/package.json](packages/workflows/package.json)
- [packages/workflows/src/dag-executor.test.ts](packages/workflows/src/dag-executor.test.ts)
- [packages/workflows/src/dag-executor.ts](packages/workflows/src/dag-executor.ts)
- [packages/workflows/src/executor.ts](packages/workflows/src/executor.ts)
- [packages/workflows/src/include-expander.test.ts](packages/workflows/src/include-expander.test.ts)
- [packages/workflows/src/include-expander.ts](packages/workflows/src/include-expander.ts)
- [packages/workflows/src/loader.test.ts](packages/workflows/src/loader.test.ts)
- [packages/workflows/src/loader.ts](packages/workflows/src/loader.ts)
- [packages/workflows/src/schemas/dag-node.ts](packages/workflows/src/schemas/dag-node.ts)
- [packages/workflows/src/schemas/index.ts](packages/workflows/src/schemas/index.ts)
- [packages/workflows/src/schemas/workflow-run.ts](packages/workflows/src/schemas/workflow-run.ts)
- [packages/workflows/src/script-node-deps.test.ts](packages/workflows/src/script-node-deps.test.ts)
- [packages/workflows/src/store.ts](packages/workflows/src/store.ts)
- [packages/workflows/src/workflow-discovery.ts](packages/workflows/src/workflow-discovery.ts)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout Archon. It serves as a technical reference for onboarding engineers to understand how high-level concepts map to specific implementation details in the code.

## Core Domain Concepts

### Workflow
A **Workflow** is a Directed Acyclic Graph (DAG) of execution nodes defined in a YAML file. It codifies a development process (e.g., `fix-github-issue`, `plan-to-pr`) into discrete, repeatable steps.
*   **Implementation**: Defined by the `WorkflowDefinition` type [packages/workflows/src/schemas/workflow.ts:36-39]() and parsed by the `parseWorkflow` function [packages/workflows/src/loader.ts:48-48]().
*   **Storage**: Workflows are discovered from bundled defaults, global user config (`~/.archon`), or project-local `.archon/workflows/` directories [packages/workflows/src/dag-executor.ts:14-15]().

Sources: [packages/workflows/src/schemas/workflow.ts:36-39](), [packages/workflows/src/loader.ts:48-48](), [packages/workflows/src/dag-executor.ts:14-15]()

### DAG Node
The fundamental unit of execution within a workflow. Each node represents a specific action, such as running a bash command, prompting an AI, or seeking human approval.
*   **Types**: `AgentNode`, `ExecNode`, `LoopNode`, `LoopGroupNode`, `GateNode`, `WaitNode`, `HaltNode`, `WorkflowNode`, `ComposeFanOutNode` [packages/workflows/src/schemas/index.ts:30-36]().
*   **Execution**: Handled by `executeDagWorkflow` which resolves the graph into topological layers for concurrent execution [packages/workflows/src/dag-executor.ts:94-94]().

Sources: [packages/workflows/src/schemas/index.ts:30-36](), [packages/workflows/src/dag-executor.ts:94-94]()

### Isolation Environment (Worktree)
A dedicated, isolated directory where a workflow run executes. Archon uses **Git Worktrees** to ensure that parallel workflow runs do not interfere with each other or the user's main working directory.
*   **Implementation**: Managed by the `WorktreeProvider` [packages/isolation/src/providers/worktree.ts:84-84]() and the `IsolationResolver` [packages/isolation/src/resolver.ts:20-20]().
*   **Lifecycle**: Includes branch synchronization via `syncWorkspace` [packages/git/src/index.ts:68](), creation, and eventual cleanup.

Sources: [packages/isolation/src/providers/worktree.ts:84-84](), [packages/isolation/src/resolver.ts:20-20](), [packages/git/src/index.ts:68]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DAG node** | The fundamental unit of execution in a workflow, representing an action like an AI prompt, script, or human approval. | [packages/workflows/src/schemas/index.ts:30-36]() |
| **Trigger Rule** | Defines the conditions under which a DAG node will execute based on the outcomes of its upstream dependencies. Options include `all_success`, `one_success`, `none_failed_min_one_success`, `all_done`. | [packages/workflows/src/schemas/dag-node.ts:49-54]() |
| **`loop_group`** | A workflow node type that executes a sub-workflow multiple times, often in parallel, for each item in a collection. It manages the fan-out and aggregation of results. | [packages/workflows/src/schemas/index.ts:33-33]() |
| **`gate`** | A workflow node type that pauses execution, requiring explicit human approval or rejection to proceed. | [packages/workflows/src/schemas/index.ts:34-34]() |
| **Outcome vs Status** | `status` (`pending`, `running`, `completed`, `failed`, `cancelled`, `paused`) describes the engine's lifecycle state of a workflow run or node. `outcome` (`succeeded`, `failed`) is a workflow-authored verdict, independent of the engine's lifecycle, indicating the workflow's intended result. | [packages/workflows/src/schemas/workflow-run.ts:20-27](), [packages/workflows/src/schemas/workflow-run.ts:34-42]() |
| **Workflow Source Capture** | The process of copying the workflow definition and its associated resources (commands, scripts) into the run's artifact directory at the start of execution, ensuring determinism and reproducibility. | [packages/workflows/src/workflow-source.ts:17-21]() |
| **Adoption Lane** | A mechanism for a workflow run to "adopt" an existing isolation environment (worktree) rather than creating a new one, typically for resuming a previous run or working on a specific branch/issue. | [packages/core/src/operations/workflow-adoption.ts:15-15]() |
| **Dry-Run Stubs** | Mock implementations used during workflow dry runs to simulate external interactions (e.g., AI responses, script outputs) without actually executing them. | [packages/workflows/src/dry-run.ts:15-15]() |
| **Fixture Declaration** | Configuration within a workflow test that defines expected inputs and outputs for nodes, allowing for deterministic testing of workflow logic. | [packages/workflows/src/fixture-runner.ts:15-15]() |
| **Model Tier/Alias** | A user-defined or system-defined label (e.g., `small`, `medium`, `large`) that maps to a specific AI model and its associated reasoning effort level, allowing users to control cost and performance. | [packages/workflows/src/model-validation.ts:15-15](), [packages/workflows/src/schemas/effort.ts:18-18]() |
| **Isolation Environment** | A dedicated, isolated directory where a workflow run executes, typically a Git worktree. | [packages/isolation/src/types.ts:15-15]() |
| **Worktree Layouts** | Different organizational structures for Git worktrees, such as `flat` (all worktrees in one directory) or `nested` (worktrees organized by owner/repo). | [packages/git/src/worktree.ts:11-11]() |
| **ProviderCapabilities** | A feature matrix (boolean flags) describing what an AI provider supports (e.g., `mcp`, `hooks`, `thinkingControl`). | [packages/provider-contract/src/index.ts:10-25]() |
| **Skill API** | The single mutation surface used by the experimental Console UI to interact with the Archon backend. | [packages/web/src/experiments/console/skills/index.ts:1-5]() |
| **Four Primitives** | The core entities in the Console experiment's mental model: Project, Run, Workflow, and Worktree. | [packages/docs-web/src/content/docs/book/quick-reference.md:10-15]() |
| **SDLC Pack** | A collection of bundled workflows (`implement`, `validate`, `review`, `deliver`, `ship`, `upkeep`, `plan`, `triage`, `investigate`) designed to automate common Software Development Lifecycle tasks. | [packages/docs-web/src/content/docs/guides/sdlc-pack.md:1-1]() |
| **Specialist Lenses** | Specific review criteria or perspectives applied during the `review` phase of the SDLC pack, often implemented as separate AI prompts or tools. | [packages/docs-web/src/content/docs/guides/sdlc-pack.md:1-1]() |
| **API Gate** | Middleware in the HTTP server that enforces authentication, authorization, and other cross-cutting concerns for API endpoints. | [packages/server/src/index.ts:100-100]() |
| **Detached Run** | A workflow run initiated from the CLI that continues execution in the background, independent of the CLI process. | [packages/cli/src/cli.ts:100-100]() |
| **Path-Lock** | A mechanism to prevent multiple concurrent workflow runs from modifying the same working directory, ensuring data integrity. | [packages/workflows/src/dag-executor.ts:144-146]() |
| **Sub-run** | A workflow node type that executes another workflow as a child process, allowing for modularity and reuse. | [packages/workflows/src/schemas/index.ts:35-35]() |
| **Attention Queue** | A queue tracking paused runs awaiting human attention or input, supporting streaming observation via `--watch`. | [packages/workflows/src/attention-queue.ts:1-20]() |
| **Run Budget** | A run-level spending and execution cap (`max_work_units`, `max_spend_usd`) enforced before each node execution attempt. | [packages/workflows/src/run-budget.ts:1-30]() |
| **Workflow Pack/Plugin** | A collection of related workflows, commands, and scripts packaged together and managed via the CLI or marketplace. | [packages/workflows/src/packaged-workflow.ts:1-1]() |
| **Forge Plugin** | An installable out-of-process plugin providing platform integration with code hosting services like GitHub or GitLab. | [packages/forge/src/index.ts:1-6]() |
| **Chat Plugin Contract** | The wire schema and protocol definition (`@archon/chat-contract`) governing out-of-process chat platform integrations (e.g., Slack). | [packages/chat-contract/src/index.ts:1-7]() |

Sources: [packages/workflows/src/schemas/index.ts:30-36](), [packages/workflows/src/schemas/dag-node.ts:49-54](), [packages/workflows/src/schemas/workflow-run.ts:20-42](), [packages/workflows/src/workflow-source.ts:17-21](), [packages/core/src/operations/workflow-adoption.ts:15-15](), [packages/workflows/src/dry-run.ts:15-15](), [packages/workflows/src/fixture-runner.ts:15-15](), [packages/workflows/src/model-validation.ts:15-15](), [packages/isolation/src/types.ts:15-15](), [packages/git/src/worktree.ts:11-11](), [packages/provider-contract/src/index.ts:10-25](), [packages/web/src/experiments/console/skills/index.ts:1-5](), [packages/server/src/index.ts:100-100](), [packages/cli/src/cli.ts:100-100](), [packages/workflows/src/dag-executor.ts:144-146](), [packages/workflows/src/attention-queue.ts:1-20](), [packages/workflows/src/run-budget.ts:1-30](), [packages/workflows/src/packaged-workflow.ts:1-1](), [packages/forge/src/index.ts:1-6](), [packages/chat-contract/src/index.ts:1-7]()

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping (Orchestration)
The following diagram illustrates how a user's natural language request is transformed into code entities that trigger workflow execution.

Title: "Natural Language to Code Entity Mapping"
```mermaid
graph TD
    User["UserMessage"] -- "handleMessage()" --> Orchestrator["OrchestratorAgent"]
    
    subgraph "LogicSpace"
        Orchestrator -- "parseOrchestratorCommands()" --> Intent{"Intent?"}
        Intent -- "/invoke-workflow" --> AIAgent["OrchestratorAgent (LLM)"]
        Intent -- "Slash Command" --> CommandHandler["command-handler.ts"]
    end

    subgraph "CodeEntitySpace"
        CommandHandler -- "resumeWorkflow()" --> WorkflowExecutor["executor.ts"]
        AIAgent -- "dispatchBackgroundWorkflow()" --> WorkflowExecutor
        WorkflowExecutor -- "executeDagWorkflow()" --> DAGExecutor["dag-executor.ts"]
        DAGExecutor -- "updates" --> RunTable[("remote_agent_workflow_runs")]
    end
```
Sources: [packages/core/src/orchestrator/orchestrator-agent.ts:82-87](), [packages/core/src/handlers/command-handler.ts:33-35](), [packages/workflows/src/dag-executor.ts:94-94](), [packages/core/src/orchestrator/orchestrator-agent.ts:34-36](), [packages/workflows/src/executor.ts:166-174]()

---

### Execution Environment Mapping
This diagram bridges the concept of "Isolation" to the specific Git and Database entities that manage it.

Title: "Isolation Environment Mapping"
```mermaid
graph LR
    subgraph "DomainConcept"
        Run["WorkflowRun"]
        Env["IsolatedEnv"]
    end

    subgraph "CodeImplementation"
        Run --> WorkflowRun["WorkflowRun (Schema)"]
        WorkflowRun -- "working_path" --> FS["FileSystemPath"]
        Env --> IsolationResolver["IsolationResolver.ts"]
        IsolationResolver -- "calls" --> WorktreeProvider["WorktreeProvider.ts"]
        WorktreeProvider -- "creates" --> GitWT["git worktree add"]
    end

    subgraph "Persistence"
        WorkflowRun -- "FK: codebase_id" --> CodebaseTable[("remote_agent_codebases")]
        WorkflowRun -- "FK: isolation_env_id" --> EnvTable[("remote_agent_isolation_environments")]
    end
```
Sources: [packages/workflows/src/schemas/workflow-run.ts:11-15](), [packages/isolation/src/resolver.ts:20-20](), [packages/isolation/src/providers/worktree.ts:84-84](), [packages/git/src/worktree.ts:11-11](), [packages/core/src/db/workflows.ts:90]()

---

## Database Entities

Archon uses a set of core tables prefixed with `remote_agent_` to manage state.

*   **`remote_agent_workflow_runs`**: Tracks the lifecycle, status, and metadata of every workflow execution [packages/core/src/db/workflows.ts:90]().
*   **`remote_agent_conversations`**: Stores the session state for chat-based interactions [packages/core/src/db/conversations.ts:20-20]().
*   **`remote_agent_codebases`**: Registers repositories that Archon is authorized to manage [packages/core/src/db/codebases.ts:21-21]().
*   **`remote_agent_isolation_environments`**: Tracks active and stale git worktrees to prevent resource leaks [packages/core/src/db/isolation-environments.ts:13-13]().
*   **`remote_agent_workflow_node_sessions`**: Persists session identifiers (e.g., AI thread IDs) for individual nodes within a run [packages/core/src/db/workflows.ts:90]().

Sources: [packages/core/src/db/workflows.ts:90](), [packages/core/src/db/conversations.ts:20-20](), [packages/core/src/db/codebases.ts:21-21](), [packages/core/src/db/isolation-environments.ts:13-13](), [packages/core/src/db/workflows.ts:90]()

---

## Workflow Execution States

Nodes and Workflow Runs progress through a specific state machine:

| State | Description |
| :--- | :--- |
| `pending` | Initial state before execution begins. |
| `running` | Actively executing logic (AI query, bash script, etc.). |
| `paused` | Waiting for human intervention (e.g., an `ApprovalNode` or `WaitNode` with `attention`). |
| `completed` | Finished successfully. |
| `failed` | Terminated due to an error. Includes `error_type` (FATAL vs TRANSIENT). |
| `cancelled` | Terminated by the user or a `CancelNode`. |

Sources: [packages/workflows/src/schemas/workflow-run.ts:20-27](), [packages/workflows/src/schemas/workflow-run.ts:107]()