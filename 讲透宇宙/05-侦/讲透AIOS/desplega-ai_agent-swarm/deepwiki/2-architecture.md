<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [plugin/commands/start-leader.md](plugin/commands/start-leader.md)
- [plugin/commands/start-worker.md](plugin/commands/start-worker.md)
- [plugin/commands/swarm-chat.md](plugin/commands/swarm-chat.md)
- [plugin/commands/todos.md](plugin/commands/todos.md)
- [plugin/commands/work-on-task.md](plugin/commands/work-on-task.md)
- [plugin/pi-skills/work-on-task/SKILL.md](plugin/pi-skills/work-on-task/SKILL.md)
- [scripts/generate-openapi.ts](scripts/generate-openapi.ts)
- [src/be/db.ts](src/be/db.ts)
- [src/cli.tsx](src/cli.tsx)
- [src/commands/codex-session-runner.ts](src/commands/codex-session-runner.ts)
- [src/commands/lead.ts](src/commands/lead.ts)
- [src/commands/runner.ts](src/commands/runner.ts)
- [src/commands/worker.ts](src/commands/worker.ts)
- [src/http.ts](src/http.ts)
- [src/http/index.ts](src/http/index.ts)
- [src/providers/otel-env.ts](src/providers/otel-env.ts)
- [src/server.ts](src/server.ts)
- [src/tests/claude-adapter-otel.test.ts](src/tests/claude-adapter-otel.test.ts)
- [src/tests/codex-adapter-otel.test.ts](src/tests/codex-adapter-otel.test.ts)
- [src/tests/otel-env.test.ts](src/tests/otel-env.test.ts)
- [src/tests/tool-annotations.test.ts](src/tests/tool-annotations.test.ts)
- [src/tools/tool-config.ts](src/tools/tool-config.ts)
- [src/tools/workflows/index.ts](src/tools/workflows/index.ts)
- [src/types.ts](src/types.ts)
- [ui/src/api/client.ts](ui/src/api/client.ts)
- [ui/src/api/types.ts](ui/src/api/types.ts)

</details>



This document describes the overall system architecture of agent-swarm, including the major component layers, their relationships, and key design patterns. It covers the core orchestration system, runtime execution model, and integration architecture that enables multi-agent task orchestration.

For details on the database schema and data models, see [Core Database Layer](#2.1). For agent execution specifics, see [Agent Runtime System](#2.2). For API endpoint documentation, see [HTTP API Layer](#2.3). For the MCP server and tool registration, see [MCP Server and Tools](#2.4).

---

## System Overview

Agent-swarm implements a **centralized orchestration architecture** where a SQLite database serves as the single source of truth for all system state, including agents, tasks, communication channels, and logs. Multiple entrypoints provide flexible deployment options while sharing the same core orchestration layer.

### Layered Architecture

```mermaid
graph TB
    subgraph Entrypoint["Entrypoint Layer"]
        CLI["CLI (src/cli.tsx)<br/>agent-swarm lead/worker/claude"]
        HTTP["HTTP Server (src/http.ts)<br/>REST API + /mcp endpoint"]
        STDIO["STDIO Server (src/stdio.ts)<br/>Local process MCP transport"]
    end
    
    subgraph Runtime["Agent Runtime Layer"]
        Runner["Agent Runner<br/>(src/commands/runner.ts)<br/>Polling loop + Claude CLI spawn"]
        Hooks["Lifecycle Hooks<br/>(src/hooks/hook.ts)<br/>Session start, Pre/Post tool use, Stop"]
        Prompts["Prompt Registry<br/>(src/prompts/)<br/>System and task prompt composition"]
    end
    
    subgraph Core["Core Orchestration Layer"]
        DB[("SQLite Database<br/>(src/be/db.ts)<br/>Agents, Tasks, Channels, Services, Logs")]
        MCP["MCP Server<br/>(src/server.ts)<br/>70+ MCP tools<br/>Capability flags"]
    end
    
    subgraph Integrations["Integration Layer"]
        Slack["Slack Integration (src/slack/)"]
        GitHub["GitHub Integration (src/github/)"]
        PM2["PM2 Process Manager<br/>Service lifecycle"]
    end
    
    CLI --> Runner
    HTTP --> MCP
    HTTP --> DB
    STDIO --> MCP
    
    Runner --> MCP
    Runner --> Hooks
    Runner --> Prompts
    Runner --> DB
    Runner --> PM2
    
    Hooks --> MCP
    MCP --> DB

    HTTP --> Slack
    HTTP --> GitHub
    
    Slack -.->|"Creates InboxMessage records"| DB
    GitHub -.->|"Creates AgentTask records"| DB
```

**Sources:** [src/be/db.ts:1-244](), [src/http/index.ts:1-180](), [src/server.ts:1-160](), [src/cli.tsx:1-130](), [src/commands/runner.ts:1-200](), [src/hooks/hook.ts:1-100](), [src/slack/](), [src/github/handlers.ts]()

The architecture follows a strict separation of concerns:

| Layer          | Responsibility                          | Key Files                        |
|----------------|---------------------------------------|---------------------------------|
| Entrypoint     | Protocol handling, HTTP & CLI entry   | `src/http.ts`, `src/cli.tsx`    |
| Runtime        | Agent execution, Claude CLI integration| `src/commands/runner.ts`, `src/hooks/hook.ts` |
| Core           | State management, MCP server & tools  | `src/be/db.ts`, `src/server.ts` |
| Integration    | External platform integrations         | `src/slack/`, `src/github/`     |

---

## Core Orchestration Layer

This layer manages the global swarm state and exposes capabilities to agents via the MCP protocol.

### Database as Central State Repository

The SQLite database initialized by the `initDb()` function in `src/be/db.ts` serves as the **authoritative source** for all system state. It enables data persistence, relational integrity, and transactional concurrency via WAL mode.

```mermaid
graph LR
    subgraph SQLiteDb["SQLite Database (src/be/db.ts)"]
        Init["initDb(dbPath)<br/>WAL mode, Foreign Keys"]
        Schema["Schema includes:<br/>agents, agent_tasks,<br/>channels, services,<br/>session_logs, inbox_messages"]
        Queries["Query Functions<br/>createAgent, getTask, updateStatus,..."]
    end
    
    CLI["CLI Entrypoint"] --> Queries
    HTTP["HTTP API"] --> Queries
    Runner["Agent Runner"] --> Queries
    MCP["MCP Server (tools)"] --> Queries
    
    Init --> Schema
    Schema --> Queries
```

- WAL mode ensures safe concurrent reads/writes.
- All migrations and schema upgrades are managed internally.
- The schema covers:
  - Agent registration and status
  - Task lifecycle and assignments
  - Communication channels and messages
  - Service registry for PM2-managed services
  - Session logs and cost accounting
  - Lead agent inbox management

**Sources:** [src/be/db.ts:170-450](), [src/be/db.ts:520-640]()

### MCP Server Architecture

At the core is the MCP (Model Context Protocol) server started by `createServer()` in `src/server.ts`, exposing over 70 tools registered at startup. It uses **capability flags** to enable subsets of features dynamically.

```mermaid
graph TB
    subgraph McpServer["MCP Server (src/server.ts)"]
        Init["createServer()<br/>Initialize McpServer instance"]
        CapFlags["Capability Flags:<br/>core, task-pool, messaging, services,..."]
        CoreTools["Core Tools:<br/>join-swarm, poll-task, send-task,<br/>get-tasks, get-task-details"]
        OptionalTools["Feature flags control:<br/>task-action, channels,<br/>services, epics, slack, workflows"]
    end
    
    EnvVars["CAPABILITIES env var<br/>(default: all enabled)"] --> Init
    Init --> CapFlags
    CapFlags --> CoreTools
    CapFlags --> OptionalTools
    
    HTTPTransport["StreamableHTTPServerTransport<br/>Handles /mcp endpoint"] --> McpServer
    STDIOTransport["stdio transport"] --> McpServer
```

The MCP server implements the capability checks in `hasCapability()` to selectively register tools based on environment configuration.

**Sources:** [src/server.ts:150-280](), [src/tools/tool-config.ts:1-154]()

---

## Entrypoint Layer

This layer provides multiple ways to interact with the swarm core, each suited for different use cases.

### HTTP Server Entrypoint

The main server process exposes a RESTful HTTP API (port configurable, default 3013) alongside an MCP endpoint (`/mcp`). The HTTP server is initialized in `src/http/index.ts` and its route handlers cover the full breadth of system functionality.

```mermaid
graph TB
    subgraph HTTPServer["HTTP Server (src/http/index.ts)"]
        Listen["createHttpServer()<br/>Port from env or args"]
        
        subgraph RESTApi["REST API Endpoints"]
            Agents["/api/agents - Agent registration & management"]
            Tasks["/api/tasks - Task CRUD & polling"]
            Poll["/api/poll - Polling endpoint for triggers"]
            GitHubWebhook["/api/github/webhook - GitHub events"]
            Sessions["/api/session-logs, /api/session-costs"]
            Workflows["/api/workflows - Workflow CRUD"]
            Config["/api/config - Swarm configuration"]
            ... More routes ...
        end
        
        subgraph McpEndpoint["MCP Protocol Endpoint"]
            McpTransport["StreamableHTTPServerTransport<br/>Session & Tool invocation"]
        end
    end
    
    Listen --> RESTApi
    Listen --> McpEndpoint
    
    RESTApi --> DB["SQLite Database (src/be/db.ts)"]
    McpEndpoint --> MCP["MCP Server (src/server.ts)"]
    MCP --> DB
```

- Agents and workers consume this API for registration, polling, and task updates.
- Tracing, CORS, and authentication are integrated in the HTTP server.
- The polling endpoint is the gateway for triggers that start agent task processing.

**Sources:** [src/http/index.ts:100-250](), [src/http/index.ts:310-620]()

### CLI Entrypoint

The CLI at `src/cli.tsx` implements three main operational modes accessed by running the `agent-swarm` binary:

| Command          | Description                      |
|------------------|--------------------------------|
| `agent-swarm lead`   | Lead agent managing task pool and collaboration |
| `agent-swarm worker` | Worker agent claiming and running tasks          |
| `agent-swarm claude` | Direct interactive Claude CLI session             |

The CLI abstracts the agent runtime configuration and lifecycle management, and interacts with the HTTP API for state and control.

**Sources:** [src/cli.tsx:1-130]()

### STDIO Entrypoint

The STDIO server in `src/stdio.ts` implements the MCP protocol over standard input/output streams. It enables tight integration for tools like the Claude Desktop app, which communicate locally with the swarm MCP server.

```mermaid
graph LR
    Client["Claude Desktop client"] <-->|STDIO (JSON-RPC)| StdioServer["STDIO Server (src/stdio.ts)"]
    StdioServer --> MCP["MCP Server (src/server.ts)"]
    MCP --> DB["SQLite Database (src/be/db.ts)"]
```

**Sources:** [src/stdio.ts]()

---

## Agent Runtime Layer

This layer manages runtime execution of agents interacting with the swarm, including polling logic, task execution, and integration with the Claude CLI.

### Polling Architecture

Agents operate in a **poll-based** model: the runner continuously polls the HTTP API `/api/poll` endpoint to get assigned work. The endpoint checks triggers in priority order and attempts atomic state changes in an SQLite transaction.

```mermaid
sequenceDiagram
    participant Runner as "Agent Runner (src/commands/runner.ts)"
    participant API as "HTTP API (src/http/index.ts)"
    participant DB as "Database (src/be/db.ts)"
    
    Runner->>API: POST /api/agents (register or heartbeat)
    API->>DB: createOrUpdateAgent()
    API-->>Runner: agentId + capacity
    
    loop Polling loop
        Runner->>API: GET /api/poll (with X-Agent-ID header)
        API->>DB: transaction() {
            Check triggers (task_offered, task_assigned, inbox, mentions, etc)
            Claim tasks atomically if available
        }
        alt Trigger found
            API-->>Runner: { trigger: {type, task, inbox,...} }
            Runner->>Runner: buildPrompt()
            Runner->>ClaudeCLI: spawn process with prompt
            ClaudeCLI-->>Runner: process output
            Runner->>API: POST /api/tasks/:id/finish
        else No trigger
            API-->>Runner: { trigger: null }
            Runner->>Runner: emptyPollCount++
            alt emptyPollCount >= threshold
                Runner->>Runner: pause polling until external trigger
            end
        end
        Runner->>Runner: sleep(waitDuration)
    end
```

- The `emptyPollCount` controls backoff to avoid useless polling when no work exists.
- Worker concurrency limits enforced by `maxTasks`.
- Triggers include offered tasks, assigned tasks, unread inbox messages, mentions, and pool availability.

**Sources:** [src/commands/runner.ts:350-580](), [src/http/index.ts:450-610]()

### Claude CLI Execution

The agent runtime spawns the Claude CLI (`claude` binary) as a subprocess using Bun's spawn API:

```mermaid
graph TB
    Runner["Agent Runner Process"]
    subgraph RunnerProcess
        Poll["Poll for trigger"]
        BuildPrompt["Build composite prompt"]
        Spawn["Bun.spawn(['claude', ...])"]
        Stream["Stream stdout"]
        Wait["Wait exit"]
        Complete["POST task finish"]
    end
    
    subgraph ClaudeProcess["Claude CLI Process"]
        Init["Load CLAUDE.md config"]
        Loop["Agentic loop (think, tool, respond)"]
        Tools["MCP Tool Calls (HTTP API with X-Agent-ID)"]
        Exit["Exit on completion"]
    end
    
    RunnerProcess --> Spawn
    Spawn --> ClaudeProcess
    RunnerProcess --> Stream
    ClaudeProcess --> Tools
    ClaudeProcess --> Exit
    Exit --> Wait
    Wait --> Complete
```

- The runner streams the CLI stdout to its own process and to the HTTP API for session logging.
- Lifecycle hooks intercept at key stages (session start, pre-tool, post-tool, stop) for extensibility.

**Sources:** [src/commands/runner.ts:600-990](), [src/hooks/hook.ts]()

### Lifecycle Hooks

The hooks module (`src/hooks/hook.ts`) provides user definable interceptors:

- **SessionStart:** Runs once before the session executes tools, loads agent profile and CLAUDE.md config.
- **PreToolUse:** Invoked before each tool call; can check task cancellation or modify context.
- **PostToolUse:** Invoked after each tool call; can append reminders or feedback.
- **Stop:** Runs after the CLI exits, handles cleanup like saving PM2 state and syncing profile.

**Sources:** [src/hooks/hook.ts:1-100]()

---

## Integration Layer

The integrations connect external platforms to the swarm system, translating events into tasks or inbox messages.

### Slack Integration

Slack is integrated via Socket Mode for event streaming and Web API for message posting and file uploads.

```mermaid
graph TB
    subgraph SlackPlatform["Slack Platform"]
        SocketMode["Socket Mode Events"]
        WebApi["Web API"]
    end
    
    subgraph SwarmSlack["Agent Swarm Slack Integration (src/slack/)"]
        SlackApp["Slack App (src/slack/app.ts)"]
        Router["Router (src/slack/router.ts)"]
        Files["File Upload/Download (src/slack/files.ts)"]
    end
    
    subgraph DB["SQLite Database"]
        Inbox["inbox_messages table"]
        Tasks["agent_tasks table (source: slack)"]
    end
    
    SocketMode --> SlackApp
    SlackApp --> Router
    Router --> Inbox
    Router --> Tasks
    
    WebApi <--> Files
    Files -->|downloaded to| Workspace["/workspace/shared/downloads/slack"]
```

- Incoming app_mentions, DMs, and channel messages produce inbox messages and tasks.
- File uploads/downloads up to 1GB supported, saved in shared workspace.
- Slash commands and workflows provide user interactions.

**Sources:** [src/slack/app.ts](), [src/slack/router.ts](), [src/slack/files.ts]()

### GitHub Integration

GitHub integration processes webhook events, creating and updating tasks reflecting PRs, issues, and reviews.

```mermaid
graph TB
    subgraph GitHubPlatform["GitHub Platform"]
        Webhooks["Webhook Events"]
        ApiCli["gh CLI tool (agent use)"]
    end
    
    subgraph SwarmGitHub["Agent Swarm GitHub Handlers (src/github/)"]
        Verify["verifyWebhookSignature()"]
        Router["Event Router"]
    end
    
    subgraph DB["SQLite Database"]
        Tasks["agent_tasks table (source: github)"]
    end
    
    Webhooks --> Verify
    Verify --> Router
    Router --> Tasks
    
    Router --> ApiCli
```

- Webhook signatures are verified via HMAC.
- Events create well-typed tasks with GitHub metadata for further automation.
- GitHub App authentication handled with JWT and installation tokens enables usage of `gh` CLI by agents.

**Sources:** [src/github/handlers.ts](), [src/github/app.ts](), [src/http/index.ts:790-900]()

---

## Key Design Patterns

### Transaction-Based State Management

The system uses SQL transactions for atomic updates on multi-step state changes to prevent race conditions and maintain integrity.

Example snippet from polling logic shows atomic task claiming:

```typescript
const result = getDb().transaction(() => {
  const agent = getAgentById(myAgentId);

  const offered = getOfferedTasksForAgent(myAgentId);
  if (offered[0]) {
    const claimed = claimOfferedTask(offered[0].id, myAgentId);
    if (claimed) {
      return { trigger: { type: "task_offered", task: claimed } };
    }
  }

  // Other trigger checks...

  return { trigger: null };
})();
```

**Sources:** [src/http/index.ts:450-580](), [src/be/db.ts:230-320]()

### Capacity-Based Concurrency Control

Agents declare `maxTasks` concurrency limits at registration. The API enforces this by returning tasks only if the agent has available capacity.

```typescript
if (hasCapacity(agentId)) {
  const task = getPendingTaskForAgent(agentId);
  if (task) {
    startTask(task.id);
    return { trigger: { type: "task_assigned", task } };
  }
}
```

**Sources:** [src/http/index.ts:480-500](), [src/be/db.ts:810-850]()

### Graceful Degradation

The system handles partial capabilities gracefully:

- Slack integration returns error messages if bot tokens are missing rather than crashing the server.
- GitHub webhook endpoint returns 503 if not configured.
- Disabled capabilities simply omit tool registration.

This design allows running minimal configurations without failure.

**Sources:** [src/tools/slack-download-file.ts:70-90](), [src/http/index.ts:800-820]()

---

## Data Flow Example: GitHub Pull Request to Task Execution

This example flow shows a GitHub PR event creating a task and a worker agent executing it end-to-end.

```mermaid
sequenceDiagram
    participant GitHub as "GitHub Platform"
    participant API as "HTTP API Server"
    participant Handler as "GitHub Handlers (src/github/handlers.ts)"
    participant DB as "Database (src/be/db.ts)"
    participant Worker as "Worker Agent (runner.ts)"
    participant Claude as "Claude CLI Process"
    
    GitHub->>API: POST /api/github/webhook with PR event
    API->>Handler: verifyWebhookSignature()
    Handler->>Handler: handlePullRequest(event)
    Handler->>DB: createTask({task:"Review PR", source:"github", ...})
    DB-->>Handler: Created task (status 'unassigned')
    Handler-->>API: Success response
    API-->>GitHub: 200 OK
    
    Worker->>API: GET /api/poll (checks for tasks)
    API->>DB: getUnassignedTasks()
    DB-->>API: 1 task available
    API-->>Worker: trigger "pool_tasks_available"
    Worker->>Claude: spawn 'claude' with prompt
    Claude->>API: task-action: claim task
    API->>DB: claimTask(taskId, workerId)
    DB-->>API: Task assigned (status 'pending')
    API-->>Claude: Success
    Claude->>API: task-action: start task
    API->>DB: startTask(taskId)
    DB-->>API: status 'in_progress'
    
    Claude->>GitHub: run gh CLI for review automation
    
    Claude->>API: task-action: complete task with output
    API->>DB: completeTask(taskId, output)
    DB-->>API: status 'completed'
    
    Claude-->>Worker: Exit code 0
    Worker->>API: POST /api/session-costs with usage data
```

This illustrates:

- Incoming webhook event ingestion with validation.
- Task creation with platform-specific metadata.
- Worker polling and atomic task claiming.
- Subprocess lifecycle managing task execution.
- Cost and session log reporting for observability.

**Sources:** [src/http/index.ts:790-900](), [src/github/handlers.ts:1-150](), [src/commands/runner.ts:300-650]()

---

This page provided a high-level architectural overview. For deeper details, visit the child pages:

- [Core Database Layer](#2.1) — Database schema, migrations, CRUD operations.
- [Agent Runtime System](#2.2) — Agent lifecycle, runner, Claude integration.
- [HTTP API Layer](#2.3) — REST API endpoints, request handling.
- [MCP Server and Tools](#2.4) — MCP server architecture, tool registration, capabilities.

---

