<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 3 Agent System · fetched 2026-11-16 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Dockerfile.worker](Dockerfile.worker)
- [api-entrypoint.sh](api-entrypoint.sh)
- [bun.lock](bun.lock)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs-site/content/docs/(documentation)/guides/harness-providers.mdx](docs-site/content/docs/(documentation)/guides/harness-providers.mdx)
- [plugin/commands/start-leader.md](plugin/commands/start-leader.md)
- [plugin/commands/start-worker.md](plugin/commands/start-worker.md)
- [plugin/commands/swarm-chat.md](plugin/commands/swarm-chat.md)
- [plugin/commands/todos.md](plugin/commands/todos.md)
- [plugin/commands/work-on-task.md](plugin/commands/work-on-task.md)
- [plugin/pi-skills/work-on-task/SKILL.md](plugin/pi-skills/work-on-task/SKILL.md)
- [runbooks/harness-providers.md](runbooks/harness-providers.md)
- [scripts/seed.default.json](scripts/seed.default.json)
- [scripts/seed.ts](scripts/seed.ts)
- [src/cli.tsx](src/cli.tsx)
- [src/commands/codex-session-runner.ts](src/commands/codex-session-runner.ts)
- [src/commands/lead.ts](src/commands/lead.ts)
- [src/commands/provider-credentials.ts](src/commands/provider-credentials.ts)
- [src/commands/worker.ts](src/commands/worker.ts)
- [src/providers/claude-adapter.ts](src/providers/claude-adapter.ts)
- [src/providers/codex-adapter.ts](src/providers/codex-adapter.ts)
- [src/providers/otel-env.ts](src/providers/otel-env.ts)
- [src/providers/pi-mono-adapter.ts](src/providers/pi-mono-adapter.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/tests/aws-error-classifier.test.ts](src/tests/aws-error-classifier.test.ts)
- [src/tests/bedrock-model-groups.test.ts](src/tests/bedrock-model-groups.test.ts)
- [src/tests/claude-adapter-otel.test.ts](src/tests/claude-adapter-otel.test.ts)
- [src/tests/claude-adapter.test.ts](src/tests/claude-adapter.test.ts)
- [src/tests/codex-adapter-otel.test.ts](src/tests/codex-adapter-otel.test.ts)
- [src/tests/codex-adapter.test.ts](src/tests/codex-adapter.test.ts)
- [src/tests/credential-check.test.ts](src/tests/credential-check.test.ts)
- [src/tests/otel-env.test.ts](src/tests/otel-env.test.ts)
- [src/tests/pi-mono-adapter.test.ts](src/tests/pi-mono-adapter.test.ts)
- [src/utils/aws-error-classifier.ts](src/utils/aws-error-classifier.ts)
- [ui/src/pages/agents/[id]/credentials-panel.tsx](ui/src/pages/agents/[id]/credentials-panel.tsx)

</details>



This page offers a high-level overview of the agent subsystem in the agent-swarm project. It covers the fundamental concepts of agents including their types, configurations, lifecycle, execution flow, and runtime environment. The intent is to guide users to the more detailed child pages where each topic is explored deeply.

Agents are autonomous executable units (usually running inside Docker containers) that connect to the central API server and perform tasks by invoking language model runtimes such as Claude, Codex, or pi-mono.

---

## Agent Types and Roles

Agents are classified mainly as **lead agents** and **worker agents**. Leads coordinate work across the swarm, managing delegation, inbox processing, and review tasks. Workers primarily execute assigned tasks and report progress. Each agent is associated with a unique ID and stored as a record in the `agents` SQLite table.

### Key distinctions:

- **Lead Agents**
  - `isLead: true`
  - Responsibilities include: coordinating workers, processing Slack inbox messages, reviewing completed tasks, monitoring epics, and delegating all work.
  - React to triggers like `slack_inbox_message`, `tasks_finished`, `epic_progress_changed`, and `pool_tasks_available`.
- **Worker Agents**
  - `isLead: false`
  - Responsibilities include: executing tasks assigned or claimed, accepting or rejecting task offers, and reporting work progress.
  - React to triggers like `task_assigned`, `task_offered`, `unread_mentions`, and `pool_tasks_available`.

This type system enables modular behavior and workload distribution within the swarm.

```mermaid
graph TB
    Agent["Agent<br/>(Base Entity)"]
    Lead["Lead Agent<br/>isLead=true"]
    Worker["Worker Agent<br/>isLead=false"]
    
    Agent --> Lead
    Agent --> Worker
    
    Lead --> Coord["Responsibilities:<br/>- Coordinate workers<br/>- Process inbox messages<br/>- Review finished tasks<br/>- Monitor epic progress<br/>- Delegate ALL work"]
    Worker --> Exec["Responsibilities:<br/>- Execute assigned tasks<br/>- Claim from task pool<br/>- Accept/reject offers<br/>- Report progress"]
    
    Lead --> TriggersLead["Triggers:<br/>- slack_inbox_message<br/>- tasks_finished<br/>- epic_progress_changed<br/>- pool_tasks_available"]
    Worker --> TriggersWorker["Triggers:<br/>- task_assigned<br/>- task_offered<br/>- unread_mentions<br/>- pool_tasks_available"]
```

**Sources:**  
[src/be/db.ts:680-694]()  
[src/prompts/base-prompt.ts:11-167]()  
[src/prompts/base-prompt.ts:169-188]()  

---

## Agent Configuration and Prompts

Agents use a multi-layered configuration system involving base prompts, personal CLAUDE.md files, capabilities, and runtime system prompts.

### Base Prompt

A foundational system prompt provides agents with role-specific instructions, operational guidelines, and environment context like the `/workspace` filesystem layout. The prompt is assembled using the `getBasePrompt` function and incorporates:

- Agent identity and role reminders.
- Instructions to always register via the `join-swarm` tool.
- Differentiated rules for leads vs workers.
- Pre-installed system tools and capabilities.
- Optional PM2 service information if the `"services"` capability is enabled.

```typescript
export type BasePromptArgs = {
  role: string;           // e.g. "lead" or "worker"
  agentId: string;        // UUID
  swarmUrl: string;       // Base API/MCP URL
  capabilities?: string[]; // JSON list of enabled features
};
```

### Lead Agent Prompt Highlights

- Must delegate all implementation work; never self-execute tasks.
- Responsible for coordination and monitoring; sophisticated use of task templates for delegation.
- Tools enabled: `get-swarm`, `get-tasks`, `send-task`, `inbox-delegate`, `store-progress`, and Slack messaging.

### Worker Agent Prompt Highlights

- Responsible for task execution, including claiming work from the pool.
- Expected to update progress continuously using `store-progress`.
- Tools enabled: `store-progress`, `task-action` (for task lifecycle control), `read-messages`.

### CLAUDE.md Synchronization

Each agent has an optional personal `~/.claude/CLAUDE.md` file used to persist internal state and preferences for continuity. This file is synchronized on:

- Session start: loaded into the runtime.
- Stop: saved back to the database.
- Recovery: restored when the agent process restarts.

This supports agent memory, learned heuristics, and collaboration context.

### Capabilities

Capabilities are feature flags stored as JSON arrays in the agent record that enable specialized tooling or behavior, e.g., `"services"` enables PM2 service management.

---

For more details, see [Agent Types and Roles](#3.1) and [Agent Configuration and Prompts](#3.2).

**Sources:**  
[src/prompts/base-prompt.ts:11-188]()  
[src/hooks/hook.ts:228-247]()  
[src/hooks/hook.ts:530-561]()  
[src/be/db.ts:479-482]()  

---

## Agent Lifecycle and Execution Flow

### Registration and Polling Loop

Agents initialize by registering themselves via the REST API (`POST /api/agents`). After registration, they enter a long-polling loop calling `GET /api/poll` to receive event triggers indicating available work, unread mentions, or coordination signals.

#### Registration Sequence

```mermaid
sequenceDiagram
  participant Container
  participant Entrypoint
  participant Runner
  participant API
  participant DB

  Container->>Entrypoint: Start container
  Entrypoint->>Entrypoint: Validate environment variables (API_KEY, credentials)
  Entrypoint->>Runner: exec agent-swarm {role}
  Runner->>API: POST /api/agents (register)
  API->>DB: createAgent or updateAgentStatus
  DB->>DB: insert/update agent row
  API-->>Runner: 200 OK agent details
  Runner->>Runner: Enter polling loop
```

### Polling Loop

Inside the polling loop, the runner:

1. Requests available triggers.
2. If a relevant trigger is received and capacity permits, builds a prompt contextualized for the trigger.
3. Spawns a `claude` child process with the assembled prompt and environment.
4. Streams logs and progress back to the API.
5. Monitors task completion, failure, or abortion.
6. Sleeps or backs off when no work is available or at capacity.

```mermaid
graph TB
    A("Start runnerLoop()")
    B("registerAgent() - POST /api/agents")
    C("pollForTrigger() - GET /api/poll")
    D("Wait (poll interval)")
    E{"Trigger received?"}
    F("buildPromptForTrigger()")
    G{"Has capacity?"}
    H("spawnClaudeProcess() - Bun.spawn()")
    I("Sleep 5s when at capacity")
    J("checkCompletedProcesses() - handle exits")
    A --> B --> C --> D --> C
    C --> E
    E -->|No| C
    E -->|Yes| F --> G
    G -->|No| I --> J --> C
    G -->|Yes| H --> J --> C
```

### Graceful Shutdown

On receiving termination signals (SIGTERM/SIGINT), the runner attempts graceful shutdown:

- Waits up to a configured timeout for tasks to complete.
- If tasks don't complete in time, requests all running tasks to "pause".
- Saves PM2 process state.
- Marks agent offline via `/close` API call.
- Exits cleanly.

Paused tasks retain their partial progress and are prioritized over new tasks after restart.

### Task Resumption

On restart, the agent queries for paused tasks and resumes them in order. It prepends a resume message to the prompt including prior task progress, ensuring continuity.

---

See [Agent Lifecycle and Execution](#3.3) for a detailed walkthrough.

**Sources:**  
[docker-entrypoint.sh:1-352]()  
[src/commands/runner.ts:526-818]()  
[src/commands/runner.ts:959-1241]()  
[src/commands/runner.ts:161-272]()  
[src/commands/runner.ts:275-331]()  
[src/hooks/hook.ts:89-263]()  

---

## Execution Environment and Docker Container

Agents run inside a Docker container built from `Dockerfile.worker`, providing a rich development and execution environment.

### Dockerfile.worker Highlights

- Multi-stage build compiles `agent-swarm` binary using Bun.
- Base runtime is Ubuntu 24.04 with:
  - Node.js 22.x
  - Bun JavaScript runtime
  - Git, Git LFS, Python 3, build tools (gcc, make, cmake)
  - Redis (disabled by default)
  - GitHub CLI (gh)
  - Codex CLI, pi-mono CLI, and Claude CLI preinstalled
  - Global npm packages like PM2, wts, qa-use installed
- Non-root user `worker` created with passwordless sudo for runtime.
- User home `/home/worker` configured with environment variables and directories.
- Pre-configured Claude settings install lifecycle hooks invoking `agent-swarm hook` commands.
- Entrypoint script initializes environment and launches the `agent-swarm` binary with proper role.

```mermaid
graph TB
  subgraph Build Stage (oven/bun)
    Builder["Bake agent-swarm binary (bun build)"]
  end
  subgraph Runtime Stage (Ubuntu 24.04)
    Base["Ubuntu 24.04 base"]
    Tools["Installed tools:<br/>Node 22, Bun, Python3, git, gh, Redis"]
    CLIs["Claude CLI, Codex CLI, pi-mono CLI"]
    PM2["PM2 process manager globally installed"]
    WorkerUser["Non-root 'worker' user with sudo"]
  end
  Builder --> RuntimeStage["Copy binary to runtime"]
  RuntimeStage --> Base --> Tools
  Tools --> PM2
  Tools --> CLIs
  Base --> WorkerUser
```

### Entrypoint Script

The container's `docker-entrypoint.sh` initializes the environment:

- Validates presence of required credentials (e.g., `API_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`).
- Restores credential materialization for Codex OAuth tokens.
- Initializes PM2 and resurrects saved services.
- Writes `.mcp.json` configuration file for MCP server discovery.
- Sets up GitHub authentication if `GITHUB_TOKEN` is provided.
- Installs plugins from the marketplace.
- Runs optional user startup scripts found in `/workspace/start-up.*` with support for multiple interpreters.
- Creates `/workspace/personal` and `/workspace/shared` directories.
- Executes the agent-swarm binary with the proper role as a user process.

---

Refer to [Docker Environment](#3.4) for full details on the container setup.

**Sources:**  
[Dockerfile.worker:1-158]()  
[docker-entrypoint.sh:1-352]()  

---

## Harness Providers

Agents interact with various LLM harness providers via pluggable adapters implementing a shared interface called `ProviderAdapter`. This abstraction caters to different backends running Claude, Codex, pi-mono, Devin, or Claude Managed.

### Core Interface (from `src/providers/types.ts`)

```ts
interface ProviderAdapter {
  readonly name: string;
  readonly traits: ProviderTraits;  // e.g. tool support, env context
  createSession(config: ProviderSessionConfig): Promise<ProviderSession>;
  canResume(sessionId: string): Promise<boolean>;
  formatCommand(commandName: string): string;
}

interface ProviderSession {
  readonly sessionId?: string;
  onEvent(listener: (event: ProviderEvent) => void): void;
  waitForCompletion(): Promise<ProviderResult>;
  abort(reason?: string): Promise<void>;
}
```

### Reference Adapter Implementations

| Provider Key       | Adapter Class          | Description                                            | Auth Methods                              |
|--------------------|-----------------------|--------------------------------------------------------|-------------------------------------------|
| `claude`           | `ClaudeAdapter`       | Spawns external `claude` CLI, handles JSONL streaming  | `CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY` |
| `codex`            | `CodexAdapter`        | Spawns `codex` CLI subprocess, streams events          | `OPENAI_API_KEY` or OAuth stored in `swarm_config` |
| `pi` (pi-mono)     | `PiMonoAdapter`       | Runs in-process SDK from `@earendil-works/pi-coding-agent` | `ANTHROPIC_API_KEY` or `OPENROUTER_API_KEY` or Amazon Bedrock SDK mode |
| `devin`            | `DevinAdapter`        | Cloud-managed Cognition sessions via API               | `DEVIN_API_KEY` and `DEVIN_ORG_ID`       |
| `claude-managed`   | `ClaudeManagedAdapter`| Anthropic-hosted managed session over SSE              | API key + managed agent/environment IDs  |
| `opencode`         | `OpencodeAdapter`     | In-process OpenRouter-compatible SDK experimental       | Various keys or OAuth                     |

### Provider Resolution and Switching

- Workers resolve their provider each poll cycle from layered environment and `swarm_config`.
- Live re-assignment supported via API calls or config updates, with fallback to current provider on errors.
- Valid harness providers are enumerated and rejected on misconfiguration.

### Reasoning Effort Control

- Agents can request reasoning/effort levels (`off`, `low`, `medium`, `high`, `xhigh`) through `PATCH /api/agents/:id/runtime`.
- Each harness interprets the effort level according to its capabilities and configuration options.
- Effects include token budget, internal tracing verbosity, and cost accounting.

---

See [Harness Providers](#3.5) for implementation details, contract, and provider-specific behaviors.

**Sources:**  
[src/providers/claude-adapter.ts]()  
[src/providers/pi-mono-adapter.ts]()  
[src/providers/codex-adapter.ts]()  
[runbooks/harness-providers.md]()  
[docs-site/content/docs/(documentation)/guides/harness-providers.mdx]()  

---

## Cross-Space Mapping Diagrams

### Natural Language Agent Concepts to Code Entities

```mermaid
graph TB
  AgentEntity["Agent Entity"]
  AgentTable["SQLite Table `agents`<br/>(src/be/db.ts)"]
  RunnerProcess["Runner Process<br/>(src/commands/runner.ts)"]
  PollAPI["Poll API<br/>GET /api/poll (src/http/poll.ts)"]
  DockerEntrypoint["Docker Entrypoint<br/>(docker-entrypoint.sh)"]
  ProviderAdapters["Provider Adapters<br/>(src/providers/*.ts)"]

  AgentEntity --> AgentTable
  AgentTable --> RunnerProcess
  RunnerProcess --> PollAPI
  RunnerProcess --> ProviderAdapters
  DockerEntrypoint --> RunnerProcess
  DockerEntrypoint --> AgentTable
```

### Harness Providers and Agent Runtime Integration

```mermaid
graph TB
  Runner["src/commands/runner.ts"]
  Pendant["AgentRunner:pollForTrigger()"]
  ProviderAdapter["ProviderAdapter Interface"]
  ClaudeAdapter["ClaudeAdapter (src/providers/claude-adapter.ts)"]
  CodexAdapter["CodexAdapter (src/providers/codex-adapter.ts)"]
  PiMonoAdapter["PiMonoAdapter (src/providers/pi-mono-adapter.ts)"]
  Session["ProviderSession"]
  EventStream["ProviderEvent Stream"]

  Runner --> Pendant -->|select provider| ProviderAdapter
  ProviderAdapter --> Session --> EventStream
  ProviderAdapter -->|impl| ClaudeAdapter
  ProviderAdapter -->|impl| CodexAdapter
  ProviderAdapter -->|impl| PiMonoAdapter
```

---

## Related Child Pages

To dive deeper into specific areas, consult the following detailed pages:

- [Agent Types and Roles](#3.1) — Lead vs worker differences, profile management, and agent registration flows.  
- [Agent Configuration and Prompts](#3.2) — Base prompt templates, CLAUDE.md syncing, capabilities, and dynamic prompt assembly.  
- [Agent Lifecycle and Execution](#3.3) — Polling loop internals, task spawn and completion, graceful shutdown, crash recovery.  
- [Docker Environment](#3.4) — Full Dockerfile, environment setup, pre-installed tools, user setup, and entrypoint scripting.  
- [Harness Providers](#3.5) — ProviderAdapter interface, credential validation, session management, and reasoning effort control.

---

This page serves as a structured entry point into agent system concepts, showing how the swarm operationally manages agents from registration to task execution and provides a modular harness layer that supports multiple LLM providers.

---

**Sources:**  
Multiple files cited throughout, including:  
[docker-entrypoint.sh]()  
[Dockerfile.worker]()  
[src/commands/runner.ts]()  
[src/providers/claude-adapter.ts]()  
[src/providers/codex-adapter.ts]()  
[src/providers/pi-mono-adapter.ts]()  
[src/prompts/base-prompt.ts]()  
[src/be/db.ts]()  
[runbooks/harness-providers.md]()  
[docs-site/content/docs/(documentation)/guides/harness-providers.mdx]()

---

