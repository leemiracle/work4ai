<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Orchestrate Plugin · fetched 2026-11-19 -->

# Orchestrate Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [orchestrate/.cursor-plugin/plugin.json](orchestrate/.cursor-plugin/plugin.json)
- [orchestrate/assets/avatar.png](orchestrate/assets/avatar.png)
- [orchestrate/skills/orchestrate/references/dispatcher.md](orchestrate/skills/orchestrate/references/dispatcher.md)
- [orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/comment-cli.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/comment-cli.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/comment-retry-queue.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/comment-retry-queue.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/failure-handoff.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/failure-handoff.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/kickoff-dedupe.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/kickoff-dedupe.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/models-catalog.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/models-catalog.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/probe-models.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/probe-models.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts)
- [orchestrate/skills/orchestrate/scripts/adapters/index.ts](orchestrate/skills/orchestrate/scripts/adapters/index.ts)
- [orchestrate/skills/orchestrate/scripts/bun.lock](orchestrate/skills/orchestrate/scripts/bun.lock)
- [orchestrate/skills/orchestrate/scripts/cli/comments.ts](orchestrate/skills/orchestrate/scripts/cli/comments.ts)
- [orchestrate/skills/orchestrate/scripts/cli/task.ts](orchestrate/skills/orchestrate/scripts/cli/task.ts)
- [orchestrate/skills/orchestrate/scripts/cli/util.ts](orchestrate/skills/orchestrate/scripts/cli/util.ts)
- [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts](orchestrate/skills/orchestrate/scripts/core/agent-manager.ts)
- [orchestrate/skills/orchestrate/scripts/core/prompts.ts](orchestrate/skills/orchestrate/scripts/core/prompts.ts)
- [orchestrate/skills/orchestrate/scripts/core/redact-body.ts](orchestrate/skills/orchestrate/scripts/core/redact-body.ts)
- [orchestrate/skills/orchestrate/scripts/models.ts](orchestrate/skills/orchestrate/scripts/models.ts)
- [orchestrate/skills/orchestrate/scripts/package.json](orchestrate/skills/orchestrate/scripts/package.json)

</details>



## Purpose and Scope
The Orchestrate plugin enables large-scale, parallel agent execution by fanning out complex tasks across multiple Cursor cloud agents using the Cursor SDK. It implements a hierarchical node structure where a Planner decomposes a goal into discrete tasks, Workers execute those tasks on isolated branches, and Verifiers validate the results before the Planner integrates them [orchestrate/.cursor-plugin/plugin.json:1-5](). 

This document provides comprehensive technical documentation for the `orchestrate` plugin, covering its node hierarchy, CLI interface (`kickoff`, `run`, `spawn`, `respawn`, `tail`, `kill`, `comment`), `AgentManager` state machine, `plan.json` and `state.json` lifecycles, Slack mirroring, the Andon error mechanism, model catalog, test suite, and Cursor SDK integration patterns [orchestrate/.cursor-plugin/plugin.json:1-31]().

Sources: [orchestrate/.cursor-plugin/plugin.json:1-31]()

## Architecture Overview

The system operates as a distributed state machine coordinated via `plan.json` and `state.json` files. It bridges high-level natural language goals with lower-level git operations and SDK calls.

### Node Hierarchy

| Node Type | Role | Implementation Logic |
| :--- | :--- | :--- |
| **Planner (Root)** | The entry point. Decomposes the primary goal and owns the base branch. | [orchestrate/skills/orchestrate/scripts/core/prompts.ts:135-149]() |
| **Subplanner** | A recursive node that decomposes a slice of the project further into sub-tasks. | [orchestrate/skills/orchestrate/scripts/core/prompts.ts:71-72]() |
| **Worker** | Executes specific implementation tasks on a dedicated feature branch. | [orchestrate/skills/orchestrate/scripts/core/prompts.ts:108-149]() |
| **Verifier** | Performs focused acceptance criteria checks on a Worker's output. | [orchestrate/skills/orchestrate/scripts/core/prompts.ts:151-199]() |

Sources: [orchestrate/skills/orchestrate/scripts/core/prompts.ts:68-205]()

### Data Flow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    UserGoal["UserGoal"] --> CLI_Kickoff["registerTaskCommands_kickoff"]
    CLI_Kickoff --> SDK_Agent["Agent_create"]
    SDK_Agent --> RootPlanner["RootPlanner"]
    
    RootPlanner --> PlanJSON["PlanJSON"]
    PlanJSON --> AgentManager["AgentManager"]
    
    subgraph AgentManagerOrchestration
        AgentManager -->|"spawnTask"| WorkerAgent["WorkerAgent"]
        AgentManager -->|"reconcile"| StateJSON["StateJSON"]
        AgentManager -->|"postOrQueueComment"| SlackAdapter["SlackAdapter"]
    end
    
    WorkerAgent -->|"git_push"| Handoff["HandoffMarkdown"]
    Handoff --> AgentManager
```
*Figure 1: Natural language goal translation and agent execution pipeline.*

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:107-138](), [orchestrate/skills/orchestrate/scripts/core/prompts.ts:60-80](), [orchestrate/skills/orchestrate/scripts/adapters/slack/index.ts:2-5]()

## Core Components

### AgentManager State Machine
The `AgentManager` serves as the central authority for a workspace. It manages task lifecycles by reading `plan.json` and writing updates to `state.json` [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:170-177]().

**Key Functions:**
- `load(workspacePath)`: Initializes the manager, validates `plan.json`, and loads existing state [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:215-227]().
- `spawnTask(task)`: Uses the Cursor SDK to create a cloud agent and send the generated prompt [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:42-43]().
- `waitAndHandoff(task)`: Monitors an active run, classifies failure modes (such as OOM or network drops), and writes handoff files [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:120-160]().

Sources: [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:42-227](), [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:120-160]()

### Failure Classification
Orchestrate includes a failure mode classifier to help Planners and operators determine whether to retry or escalate [orchestrate/skills/orchestrate/scripts/core/failure-handoff.ts:7-11]().

| Failure Mode | Detection Logic |
| :--- | :--- |
| `oom` | "OOMKilled" or "out of memory" detected in output or SDK error [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:42-60](). |
| `cap-hit` | Run duration reaches or exceeds the configured timeout window [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:62-70](). |
| `network-drop` | SDK connectivity errors like `ETIMEDOUT` or `ECONNRESET` [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:92-100](). |
| `tool-error` | Errors specifically matching `tool_use_failed` [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:82-90](). |

Sources: [orchestrate/skills/orchestrate/scripts/core/failure-handoff.ts:7-11](), [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:42-110]()

### Model Catalog
Orchestrate uses a prescriptive model catalog to map task types to appropriate reasoning tiers [orchestrate/skills/orchestrate/scripts/models.ts:1-20](). The catalog can be verified using the `--check` probe tool, which detects `invalid_model` responses from the SDK [orchestrate/skills/orchestrate/scripts/tools/probe-models.ts:10-30](), [orchestrate/skills/orchestrate/scripts/__tests__/probe-models.test.ts:6-35]().

| Slug | Base Model | Use Case |
| :--- | :--- | :--- |
| `claude-opus-4-8` | Claude Opus | Default for **Verifiers** (judgment-heavy verification) [orchestrate/skills/orchestrate/scripts/models.ts:25-38](). |
| `gpt-5.5-high-fast` | GPT-5.5 | Default for **Workers** (balanced speed and correctness) [orchestrate/skills/orchestrate/scripts/models.ts:56-75](). |
| `claude-opus-4-8-thinking-xhigh` | Claude Opus | Default for **Subplanners** (complex decomposition) [orchestrate/skills/orchestrate/scripts/models.ts:98-112](). |

Sources: [orchestrate/skills/orchestrate/scripts/models.ts:23-165](), [orchestrate/skills/orchestrate/scripts/__tests__/probe-models.test.ts:1-60]()

## CLI Tooling

The Orchestrate CLI (`cli.ts`) provides entry points for managing orchestration trees.

### Lifecycle Commands
- **kickoff**: Spawns a root planner for a given goal [orchestrate/skills/orchestrate/scripts/cli/task.ts:107-126](). Includes deduplication via `findActiveRootPlanner` to adopt recent matching active runs unless `--force` is provided [orchestrate/skills/orchestrate/scripts/cli/task.ts:153-168](), [orchestrate/skills/orchestrate/scripts/__tests__/kickoff-dedupe.test.ts:12-52]().
- **run**: Executes `runOrchestrateLoop` to reconcile pending tasks, wait for handoffs, and update states iteratively [orchestrate/skills/orchestrate/scripts/cli/task.ts:50-75]().
- **spawn / respawn**: Manually trigger or retry tasks within an existing plan structure [orchestrate/skills/orchestrate/scripts/cli/util.ts:212-234]().
- **kill**: Crawls git state to terminate all active cloud runs in a tree [orchestrate/skills/orchestrate/scripts/cli/util.ts:127-183]().
- **tail**: Streams logs from active runs [orchestrate/skills/orchestrate/scripts/cli/task.ts:125]().

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:50-168](), [orchestrate/skills/orchestrate/scripts/cli/util.ts:127-234](), [orchestrate/skills/orchestrate/scripts/__tests__/kickoff-dedupe.test.ts:12-52]()

### Communication and Safety
- **comment**: Posts Slack comments or uploads files into run threads [orchestrate/skills/orchestrate/scripts/cli/comments.ts:32-69](). Requires workspace scoping to maintain thread boundaries [orchestrate/skills/orchestrate/scripts/cli/comments.ts:40-42]().
- **Redaction**: Filters comment bodies through `redactBody` to strip tokens, passwords, absolute local paths (`/Users/`, `/workspace/`), and bare 40-character SHAs [orchestrate/skills/orchestrate/scripts/core/redact-body.ts:1-30]().
- **Comment Retry Queue**: Persists required comments failing due to temporary Slack outages into `comment-retry-queue.json` for automatic retry during subsequent reconcile loops [orchestrate/skills/orchestrate/scripts/core/comment-retry-queue.ts:12-115](), [orchestrate/skills/orchestrate/scripts/__tests__/comment-retry-queue.test.ts:79-123]().

Sources: [orchestrate/skills/orchestrate/scripts/cli/comments.ts:32-69](), [orchestrate/skills/orchestrate/scripts/core/redact-body.ts:1-30](), [orchestrate/skills/orchestrate/scripts/core/comment-retry-queue.ts:12-115](), [orchestrate/skills/orchestrate/scripts/__tests__/comment-retry-queue.test.ts:79-123]()

## Integration Mechanisms

### Slack Mirroring
The `AgentManager` mirrors execution progress to Slack, establishing a root message during `kickoff` and threaded messages for individual tasks [orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts:64-94](). The `SlackApiAdapter` delegates web API operations [orchestrate/skills/orchestrate/scripts/adapters/index.ts:5-11]().

Sources: [orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts:64-94](), [orchestrate/skills/orchestrate/scripts/adapters/index.ts:1-11]()

### Andon Mechanism
When a task fails, the system signals an error via the Andon mechanism, generating a specialized failure handoff with context to assist the Planner [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:120-160](). If an agent finishes without providing a structured handoff section, a `finished-no-handoff.md` sidecar artifact is created [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:163-204]().

Sources: [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:120-204]()

### Git Lifecycle
- **State Persistence**: `plan.json` and `state.json` files are maintained inside workspace directories [orchestrate/skills/orchestrate/scripts/cli/task.ts:52-55]().
- **Branching**: Workers execute on dedicated feature branches mapped in `TaskState.branch` [orchestrate/skills/orchestrate/scripts/schemas.ts:12-18]().
- **Tree Reconciliation**: Commands like `kill` and `tail` use `collectRunningAgentsInTree` to inspect workspace states across orchestration branches [orchestrate/skills/orchestrate/scripts/cli/util.ts:127-183]().

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:52-55](), [orchestrate/skills/orchestrate/scripts/cli/util.ts:127-183]()

## Implementation Detail: Prompt Generation

Prompts are rendered using templates stored in `orchestrate/skills/orchestrate/prompts/`. The `renderPromptTemplate` function performs strict variable substitution and validates that no unrendered placeholders remain [orchestrate/skills/orchestrate/scripts/core/prompts.ts:24-53]().

```mermaid
graph LR
    subgraph PromptAssembly
        T["WorkerPromptTemplate"] --> R["renderPromptTemplate"]
        V["TemplateVariables"] --> R
        U["buildUpstreamHandoffsSection"] --> R
        S["buildSlackBlock"] --> R
    end
    R --> FinalPrompt["FinalAgentPromptString"]
```
*Figure 2: Prompt assembly and variable injection flow.*

Sources: [orchestrate/skills/orchestrate/scripts/core/prompts.ts:24-53](), [orchestrate/skills/orchestrate/scripts/core/prompts.ts:87-149]()

---

