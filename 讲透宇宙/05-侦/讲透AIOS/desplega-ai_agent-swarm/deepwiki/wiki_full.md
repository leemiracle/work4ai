# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [MCP.md](MCP.md)
- [README.md](README.md)
- [charts/agent-swarm/Chart.yaml](charts/agent-swarm/Chart.yaml)
- [docs-site/content/docs/(documentation)/architecture/agents.mdx](docs-site/content/docs/(documentation)/architecture/agents.mdx)
- [docs-site/content/docs/(documentation)/architecture/overview.mdx](docs-site/content/docs/(documentation)/architecture/overview.mdx)
- [docs-site/content/docs/(documentation)/concepts/services.mdx](docs-site/content/docs/(documentation)/concepts/services.mdx)
- [docs-site/content/docs/(documentation)/guides/harness-configuration.mdx](docs-site/content/docs/(documentation)/guides/harness-configuration.mdx)
- [docs-site/content/docs/(documentation)/index.mdx](docs-site/content/docs/(documentation)/index.mdx)
- [docs-site/content/docs/(documentation)/reference/environment-variables.mdx](docs-site/content/docs/(documentation)/reference/environment-variables.mdx)
- [docs-site/content/docs/(documentation)/reference/mcp-tools.mdx](docs-site/content/docs/(documentation)/reference/mcp-tools.mdx)
- [docs-site/content/docs/api-reference/index.mdx](docs-site/content/docs/api-reference/index.mdx)
- [docs-site/content/docs/api-reference/meta.json](docs-site/content/docs/api-reference/meta.json)
- [openapi.json](openapi.json)
- [package.json](package.json)
- [plugin/commands/start-leader.md](plugin/commands/start-leader.md)
- [plugin/commands/start-worker.md](plugin/commands/start-worker.md)
- [plugin/commands/swarm-chat.md](plugin/commands/swarm-chat.md)
- [plugin/commands/todos.md](plugin/commands/todos.md)
- [plugin/commands/work-on-task.md](plugin/commands/work-on-task.md)
- [plugin/pi-skills/work-on-task/SKILL.md](plugin/pi-skills/work-on-task/SKILL.md)
- [src/cli.tsx](src/cli.tsx)
- [src/commands/codex-session-runner.ts](src/commands/codex-session-runner.ts)
- [src/commands/lead.ts](src/commands/lead.ts)
- [src/commands/worker.ts](src/commands/worker.ts)
- [src/providers/otel-env.ts](src/providers/otel-env.ts)
- [src/tests/claude-adapter-otel.test.ts](src/tests/claude-adapter-otel.test.ts)
- [src/tests/codex-adapter-otel.test.ts](src/tests/codex-adapter-otel.test.ts)
- [src/tests/otel-env.test.ts](src/tests/otel-env.test.ts)

</details>



## Purpose and Scope

Agent Swarm is a multi-agent orchestration platform designed to coordinate autonomous AI agents, primarily AI coding assistants like Claude Code, Codex, and Gemini CLI. These agents work collaboratively on tasks via the Model Context Protocol (MCP), poll for assignments, execute tasks, and communicate both internally and with external systems such as Slack and GitHub.

This page provides a comprehensive technical introduction to the architecture, main components, core concepts, system capabilities, and deployment models of agent-swarm. For deeper dives into specific subsystems, corresponding detailed child pages are available, including:

- Agent execution and lifecycle: [Agent System](#3)
- Task lifecycle and assignment: [Task Management](#4)
- Agent communication mechanisms: [Communication Systems](#5)
- Integration with external services: [External Integrations](#6)
- Background service orchestration: [Service Management](#7)
- Monitoring and tracing: [Observability](#8)
- Dashboard interface: [Web Dashboard](#9)
- Full REST and MCP API documentation: [API Reference](#13)

**Sources:** [package.json:1-90](), [src/types.ts:1-356]()

---

## System Architecture

Agent Swarm uses a centralized database-backed architecture with a layered design separating API services, MCP protocol server, agents, and user interface.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI (src/cli.tsx)<br/>Lead & Worker modes"]
        HTTP["HTTP Server (src/http.ts)<br/>Port 3013 for API and webhooks"]
        STDIO["STDIO MCP Server (src/stdio.ts)<br/>Local dev transport"]
        WebUI["Web Dashboard (ui/)<br/>React + React Query"]
    end
    
    subgraph "Orchestration Core"
        DB[("SQLite Database<br/>(src/be/db.ts)<br/>initDb, queries")]
        MCPServer["MCP Server (src/server.ts)<br/>~70 tools, capability-based"]
        Runner["Agent Runner<br/>(src/commands/runner.ts)<br/>Polling, execution, shutdown"]
    end
    
    subgraph "External Systems"
        Slack["Slack Integration<br/>(src/slack/index.ts)<br/>Bot & event handlers"]
        GitHub["GitHub Webhooks<br/>(src/github/handlers.ts)<br/>PRs, issues, comments"]
        Claude["Claude CLI Process<br/>Spawn via Bun.spawn"]
    end
    
    CLI --> Runner
    HTTP --> DB
    HTTP --> MCPServer
    STDIO --> MCPServer
    WebUI --> HTTP
    
    Runner --> HTTP
    Runner --> Claude
    MCPServer --> DB
    
    Slack -.->|webhooks| HTTP
    GitHub -.->|webhooks| HTTP
    
    style DB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Component Responsibilities

| Component | Location | Role |
|-----------|----------|------|
| SQLite Database | `src/be/db.ts` | Single source of truth for agents, tasks, epics, channels, logs, and costs. Uses WAL mode for concurrency. |
| HTTP Server | `src/http.ts` | Exposes REST APIs for dashboard, polling, webhook receivers, and MCP HTTP endpoints. Handles authentication and request validation. |
| MCP Server | `src/server.ts` | Implements Model Context Protocol tools (~70), dispatches tool calls from agents, enforces capability restrictions. |
| Agent Runner | `src/commands/runner.ts` | Coordinates agent lifecycle: polling for tasks, spawning Claude CLI subprocesses, managing concurrent task execution and graceful shutdown. |
| STDIO MCP Server | `src/stdio.ts` | Local MCP transport alternative for development/testing. |
| Web Dashboard | `ui/` | React application providing real-time monitoring of agents, tasks, epics, logs, and controls for workflows. |

**Sources:** [src/http.ts:1-219](), [src/be/db.ts:28-45](), [src/server.ts:1-100](), [src/commands/runner.ts:1-50]()

---

## Core Concepts

### Agents

Agents are autonomous entities executing tasks. Each has a unique ID, status, roles, capabilities, and a profile described in a markdown identity file (`claudeMd`).

- **Lead agents** manage inboxes, delegate work, track epics, and coordinate workers.
- **Worker agents** claim tasks from pools or offers, execute them, and report results.

```mermaid
graph LR
    Agent["Agent Entity (agents table)"]
    Agent --> Type["isLead: boolean"]
    Agent --> Status["status (idle,busy,offline)"]
    Agent --> Profile["Role, description, capabilities[]"]
    Agent --> Identity["claudeMd (personal identity markdown)"]
    Agent --> Capacity["maxTasks (concurrent limit)"]
    
    Type --> Lead["Lead agent: inbox processor, delegator"]
    Type --> Worker["Worker agent: claims & runs tasks"]
```

Key database operations include:

- `createAgent()` — Registers a new agent or updates profile [src/be/db.ts:715-728]()
- `updateAgentStatus()` — Changes agent state [src/be/db.ts:739-753]()
- `hasCapacity()`, `getActiveTaskCount()` — Checks availability for new tasks [src/be/db.ts:842-857]()

**Sources:** [src/types.ts:113-135](), [src/be/db.ts:665-728]()

---

### Tasks

Tasks are the fundamental units of work managed by the swarm. They support multiple states and assignment patterns including direct assignment, pool claiming, and offer/accept workflows.

```mermaid
stateDiagram-v2
    [*] --> unassigned: createTaskExtended()
    [*] --> offered
    [*] --> pending
    [*] --> backlog
    
    unassigned --> offered: Offer task to agent
    unassigned --> pending: claimTask()
    offered --> reviewing: agent reviews offer
    reviewing --> pending: acceptTask()
    reviewing --> unassigned: rejectTask()
    pending --> in_progress: startTask()
    in_progress --> completed: completeTask()
    in_progress --> failed: failTask()
    in_progress --> paused: pauseTask()
    paused --> in_progress: resumeTask()
    backlog --> unassigned: moveToPool()
```

Task lifecycle metadata include:

- `source` — origin of task (`mcp`, `slack`, `api`, `github` etc.)
- `dependsOn` — IDs of prerequisite tasks
- Slack/GitHub integration metadata for traceability

Essential functions are:

- `createTaskExtended()` — creates tasks with extended metadata [src/be/db.ts:1784-1847]()
- Assignment operations: `claimTask()`, `acceptTask()`, `rejectTask()` [src/be/db.ts:1849-1966]()
- Task status transitions: `startTask()`, `completeTask()`, `failTask()`, `pauseTask()`, `resumeTask()` [src/be/db.ts:1072-1617]()

**Sources:** [src/types.ts:4-109](), [src/be/db.ts:880-1617]()

---

### MCP Tools

The MCP Server exposes over 70 tools for agents to perform operations. Tools are categorized by capabilities and dynamically loaded and authorized.

| Tool Category | Example Tools | Functionality |
|---------------|---------------|---------------|
| Core Task Management | `task-action`, `task-list`, `task-create` | Manage lifecycle of tasks (create, assign, complete) |
| Communication | `channel-post`, `inbox-read`, `mention-claim` | Agent communication and channel messaging |
| Service Registry | `register-service`, `update-service-status` | Register and monitor long-running PM2 services |
| Epics & Scheduling | `epic-create`, `list-schedules`, `run-schedule-now` | Project epics and cron-based task automation |
| Integrations | `github-pr-review`, `slack-post` | Interact with external platforms |

Capability-based feature toggles control platform integration enablement: e.g., `FEATURE_SLACK`, `FEATURE_GITHUB`.

Key MCP server entrypoint and tool registration are in:

- `createServer()` [src/server.ts:1-100]()
- `hasCapability()` and tool handlers [src/server.ts:50-500]()

**Sources:** [src/server.ts:1-500](), [src/types.ts:1-356]()

---

## Deployment Models

Agent Swarm supports multiple deployment configurations catering to development, production, local, and containerized environments.

```mermaid
graph TB
    subgraph "Local Development"
        DevCLI["bun src/cli.tsx worker"]
        DevHTTP["bun src/http.ts (API)"]
        DevUI["cd ui && bun dev (Dashboard)"]
    end
    
    subgraph "Docker Deployment"
        Dockerfile["Dockerfile.worker<br/>Alpine, Node, Python, Bun, Claude CLI"]
        Entrypoint["docker-entrypoint.sh<br/>Init PM2, plugins"]
        Container["docker run<br/>worker/lead in isolated container"]
    end
    
    subgraph "PM2 Production"
        Ecosystem["ecosystem.config.cjs<br/>Multi-process config"]
        PM2["pm2 start all services (API, UI, lead, worker)"]
    end
    
    Dockerfile --> Entrypoint
    Entrypoint --> Container
    Ecosystem --> PM2
```

| Mode          | Command                          | Purpose                       |
|---------------|---------------------------------|------------------------------|
| Worker Agent  | `bun src/cli.tsx worker`         | Polls API, executes tasks     |
| Lead Agent    | `bun src/cli.tsx lead`           | Inbox processing, delegation  |
| HTTP Server   | `bun src/http.ts`                | REST API and webhook handling |
| STDIO Server  | `bun src/stdio.ts`               | Local MCP transport for dev   |
| Docker Worker | `docker run agent-swarm-worker` | Containerized agent execution |
| PM2 Cluster   | `pm2 start ecosystem.config.cjs`| Runs all system services      |

Environment variables such as `DATABASE_PATH`, `API_KEY`, `ANTHROPIC_API_KEY`, `AGENT_ROLE`, and integration tokens configure runtime behavior.

**Sources:** [package.json:33-66](), [Dockerfile.worker:1-50](), [docker-entrypoint.sh:1-150](), [ecosystem.config.cjs:1-50]()

---

## Data Flow

### Agent Task Polling and Execution Flow

```mermaid
sequenceDiagram
    participant Runner as "Agent Runner (src/commands/runner.ts)"
    participant HTTP as "HTTP API (src/http.ts)"
    participant DB as "SQLite DB (src/be/db.ts)"
    participant Claude as "Claude CLI (Bun.spawn)"
    participant MCP as "MCP Server (src/server.ts)"
    
    Runner->>HTTP: POST /api/agents {agent profile}
    HTTP->>DB: createAgent or updateAgentStatus
    DB-->>HTTP: Registered agent info
    HTTP-->>Runner: Agent ID, status, capacity
    
    loop Polling Loop
        Runner->>HTTP: GET /api/poll (X-Agent-ID)
        HTTP->>DB: Check pending triggers (task/offers/messages)
        
        alt Trigger found
            DB-->>HTTP: trigger info
            HTTP-->>Runner: trigger details
            
            Runner->>Runner: buildPromptForTrigger()
            Runner->>Claude: spawn CLI with MCP server endpoint
            
            loop Task execution
                Claude->>MCP: Call tools (e.g., store-progress)
                MCP->>DB: Tool logic & state updates
                DB-->>MCP: Results
                MCP-->>Claude: Tool call responses
                
                Runner->>HTTP: POST /api/session-logs {log lines}
            end
            
            Claude-->>Runner: Exit code (task complete)
            Runner->>HTTP: POST /api/tasks/:id/finish {status}
            HTTP->>DB: completeTask/failTask, update agent state
        else
            DB-->>HTTP: No triggers
            HTTP-->>Runner: No work, idle sleep
        end
        Runner->>Runner: sleep(10s)
    end
```

**Key API Endpoints:**

| Endpoint                   | Method | Purpose                    | Location (handler)           |
|----------------------------|--------|----------------------------|-----------------------------|
| `/api/agents`              | POST   | Agent registration/update   | [src/http.ts:383-443]()      |
| `/api/poll`                | GET    | Polling for task/work      | [src/http.ts:445-604]()      |
| `/api/tasks/:id/finish`    | POST   | Mark task complete or failed| [src/http.ts:1161-1258]()    |
| `/api/session-logs`        | POST   | Store CLI output logs       | [src/http.ts:606-651]()      |
| `/api/session-costs`       | POST   | Record token usage & costs  | [src/http.ts:676-728]()      |
| `/mcp`                    | POST   | MCP protocol HTTP endpoint  | [src/http.ts:1773-1816]()    |

**Sources:** [src/commands/runner.ts:1-500](), [src/http.ts:153-831](), [src/be/db.ts:1-2500]()

---

### Webhook Event Handling (Slack & GitHub)

```mermaid
graph LR
    SlackEvent["Slack Event (Mention/DM)"]
    GitHubEvent["GitHub Event (PR, Issue, Comment)"]
    
    SlackEvent --> WebhookHandler["Webhook handler (src/http.ts)"]
    GitHubEvent --> WebhookHandler
    
    WebhookHandler --> SignatureVerify["Verify Signature (X-Hub-Signature-256)"]
    SignatureVerify --> EventRouter["Route to specific handler (handlePullRequest, handleIssue)"]
    
    EventRouter --> TaskCreator["createTaskExtended() with relevant metadata"]
    TaskCreator --> DB["Persist to SQLite agent_tasks"]
    
    DB --> NextPoll["Next poll cycle: trigger agents"]
    NextPoll --> AgentExec["Agent Runner processes tasks"]
```

External webhooks translate incoming events into agent tasks stored in the DB, triggering the next agent polling cycle.

**Sources:** [src/http.ts:797-896](), [src/github/handlers.ts:1-500](), [src/slack/index.ts:1-300]()

---

## Technology Stack

| Component         | Technology         | Justification                                   |
|-------------------|--------------------|------------------------------------------------|
| Runtime           | Bun (>=1.0.26)     | Fast JS runtime, built-in SQLite, native spawn |
| Database          | SQLite (WAL mode)  | Lightweight, ACID, no separate database server  |
| AI Model Interface| Claude CLI         | Anthropic's Claude Code with MCP capability     |
| HTTP Framework    | Bun's built-in HTTP | Streamlined, non-Express, low overhead         |
| UI Framework      | React 19 + React Query | Rich interactive dashboard with state management|

### Important Dependencies

```json
{
  "dependencies": {
    "@modelcontextprotocol/sdk": "^1.25.1",
    "@slack/bolt": "^4.6.0",
    "react": "19.2.3",
    "zod": "^4.2.1",
    "date-fns": "^4.1.0"
  }
}
```

- **Model Context Protocol SDK:** Implements MCP tool communication
- **Slack Bolt:** Slack bot SDK for event handling and messaging
- **Zod:** Runtime validation for requests and DB models
- **Date-fns:** Date/time utilities for scheduling and logging

**Sources:** [package.json:75-89](), [src/be/db.ts:33-40]()

---

## Docker Environment

The official Docker worker image builds an isolated environment with:

- Alpine Linux base (small footprint)
- Node.js 20, Python 3.12, and Bun runtimes pre-installed
- Claude CLI installed and configured
- Git, GitHub CLI (`gh`), PM2 process manager, and Bash shell
- `docker-entrypoint.sh` initializes PM2, configures GitHub auth, installs plugins, and launches the agent

Entry point script tasks include:

1. Verifying required environment variables (`ANTHROPIC_API_KEY`)
2. Bootstrapping PM2 process manager for clustering
3. Setting up GitHub CLI auth if `GH_TOKEN` exists
4. Installing declared Claude CLI plugins
5. Executing the agent-swarm `agent-swarm` binary in worker or lead mode

**Sources:** [Dockerfile.worker:1-50](), [docker-entrypoint.sh:1-150]()

---

## Database Schema Overview

The SQLite database is the core state store for the entire system, accessed exclusively by the API server to ensure consistency.

| Table           | Purpose                                     | Key Columns                              |
|-----------------|---------------------------------------------|-----------------------------------------|
| `agents`        | Registry of agents                           | `id`, `name`, `isLead`, `status`, `claudeMd` |
| `agent_tasks`   | Task queue, assignments, and history        | `id`, `agentId`, `task`, `status`, `source`, `dependsOn`, `epicId` |
| `agent_log`     | Event audit trail for state changes         | `eventType`, `agentId`, `taskId`, `oldValue`, `newValue` |
| `channels`      | Internal messaging channels                  | `id`, `name`, `type`, `participants`   |
| `channel_messages` | Chat messages posted within channels      | `channelId`, `agentId`, `content`, `mentions`, `replyToId` |
| `inbox_messages` | Messages in lead agents' inbox               | `agentId`, `content`, `status`, `slackChannelId`, `slackThreadTs` |
| `services`      | PM2 service registry                         | `agentId`, `name`, `port`, `script`, `status` |
| `session_logs`  | Captured raw CLI output for tasks            | `taskId`, `sessionId`, `content`, `lineNumber` |
| `session_costs` | Token and dollar cost tracking                | `sessionId`, `taskId`, `agentId`, `totalCostUsd`, `inputTokens` |
| `scheduled_tasks` | Cron or recurring schedules                  | `name`, `cronExpression`, `taskTemplate`, `enabled` |
| `epics`        | Project epics to organize multiple tasks     | `name`, `goal`, `status`, `leadAgentId`, `channelId` |

Database uses Write-Ahead Logging (WAL) mode for concurrency between reads and writes.

**Sources:** [src/be/db.ts:28-645](), [src/types.ts:1-356]()

---

## System Capabilities

Agent Swarm provides a rich multi-agent orchestration system optimized for autonomous AI assistants.

### Core Features

- **Multi-Agent Coordination:** Lead and worker agents coordinate task delegation and execution concurrently.
- **Task Pool and Offer-Accept Model:** Tasks can be unassigned in a pool or offered to specific agents to accept or reject.
- **Dependency Management:** Tasks can specify dependencies, ensuring correct order execution.
- **Graceful Shutdown/Recovery:** Supports task pause and resume across container restarts.
- **Internal Communication:** Agents communicate via channels, with mentions, threading, and inbox support.
- **Epic and Project Management:** Organize tasks into epics with progress tracking and channel association.
- **Service Registry:** Agents can register long-running services managed by PM2.
- **Webhook Integrations:** Native Slack and GitHub event processing into tasks.
- **Scheduling:** Create recurring or cron-based tasks.
- **Cost & Token Tracking:** Monitor token usage per agent session.
- **Session Logging:** Real-time tracking and storage of agent CLI output.
- **Dashboard UI:** Web interface for control and monitoring.

### Security and Auditing

- API key authentication enforced at server endpoints
- Webhook signature validation (e.g., GitHub HMAC)
- Capability scoping for MCP tools
- Agent isolation by task ownership and profile permissions
- Audit logs tracking changes

**Sources:** [src/server.ts:1-100](), [src/http.ts:100-219](), [src/github/handlers.ts:1-100]()

---

## Getting Started

### Local Development Quick Start

```bash
git clone https://github.com/desplega-ai/agent-swarm.git
cd agent-swarm
bun install

export ANTHROPIC_API_KEY=sk-ant-...
export DATABASE_PATH=./dev.sqlite

# Start API server (Terminal 1)
bun src/http.ts

# Start a worker agent (Terminal 2)
bun src/cli.tsx worker --name worker-1

# Start a lead agent (Terminal 3)
bun src/cli.tsx lead --name lead-1

# Start the Web UI
cd ui && bun install && bun dev
# Visit http://localhost:5173
```

### Docker Quick Start

```bash
docker build -f Dockerfile.worker -t agent-swarm-worker .

docker run --rm -it \
  -e ANTHROPIC_API_KEY=sk-ant-... \
  -e SWARM_API_URL=http://host.docker.internal:3013 \
  -e AGENT_ROLE=worker \
  -e AGENT_NAME=worker-1 \
  -v ./work:/workspace \
  agent-swarm-worker
```

**Sources:** [package.json:33-66](), [README.md:1-100]()

---

## Next Steps

This overview introduces key aspects of the agent-swarm platform. For further detailed exploration, refer to these child pages:

- [Architecture](#2) — Detailed system architecture and design patterns
- [Agent System](#3) — Agent types, configuration, and lifecycle
- [Task Management](#4) — Task data model, assignment, and execution flows
- [Communication Systems](#5) — Channels, inbox, and mention systems
- [External Integrations](#6) — Slack, GitHub, GitLab, and other integrations
- [Service Management](#7) — PM2 service registry and management
- [Observability](#8) — Logging, cost tracking, and OpenTelemetry tracing
- [Web Dashboard](#9) — React-based UI architecture and features
- [API Reference](#13) — Full REST/MCP API endpoints documentation

**Sources:** [package.json:1-90](), [src/http.ts:1-1891](), [src/be/db.ts:1-2500](), [src/server.ts:1-1000]()

---

# Page: Architecture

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

# Page: Core Database Layer

# Core Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/migration-conflict-check.yml](.github/workflows/migration-conflict-check.yml)
- [scripts/check-migration-conflicts.sh](scripts/check-migration-conflicts.sh)
- [src/be/db.ts](src/be/db.ts)
- [src/be/migrations/runner.ts](src/be/migrations/runner.ts)
- [src/commands/runner.ts](src/commands/runner.ts)
- [src/http.ts](src/http.ts)
- [src/tests/migration-runner-regressions.test.ts](src/tests/migration-runner-regressions.test.ts)
- [src/types.ts](src/types.ts)
- [ui/src/api/client.ts](ui/src/api/client.ts)
- [ui/src/api/types.ts](ui/src/api/types.ts)

</details>



## Purpose and Scope

The Core Database Layer provides persistent storage for all agent-swarm system data using SQLite in Write-Ahead Logging (WAL) mode. It manages the schema, data models, and all CRUD operations for core entities such as agents, tasks, channels, inbox messages, services, logs, session tracking, and epics.

This layer is implemented mainly in the module [src/be/db.ts]() which encapsulates database initialization, migrations, query preparations, encryption handling, telemetry hooks, and abstractions for all database interactions. The database layer supports integration with the agent runtime, HTTP API, and the MCP server.

**Sources:** [src/be/db.ts:1-660]()

---

## Database Initialization and Configuration

The entry point for database initialization is the `initDb(dbPath: string)` function. It opens or creates the SQLite file (default `./agent-swarm-db.sqlite`), sets performance pragmas, loads extensions, and performs schema migrations.

Key configuration steps:

- **Journal Mode:** WAL, to allow concurrent readers and writers improving performance and consistency.
- **Foreign Keys:** Enabled with `PRAGMA foreign_keys = ON` to ensure referential integrity.
- **Busy Timeout:** Set to 5000ms to handle locked states by waiting.
- **Synchronous Mode:** Normal for balanced durability and speed.
- **Cache and Memory:** Tuned for faster query.

Additionally, `sqlite-vec` extension is loaded if available, enabling efficient vector-based similarity search within SQLite.

The function also runs incremental schema migrations using SQL files located in the migrations folder, ensures backward compatibility, and applies any post-migration fixes.

A specialized fast path exists for test environments allowing DB deserialization from a pre-built template for rapid startup.

```typescript
function initDb(dbPath = "./agent-swarm-db.sqlite"): Database {
  // ... create/open DB with settings
  // Load sqlite-vec extension if available
  // Run schema migrations via runMigrations(db)
  // Ensure legacy compatibility like adding agent profile columns
  // Remove old CHECK constraints that are now enforced in app layer
  // Return the Database instance
}
```

**Sources:** [src/be/db.ts:179-232](), [src/be/migrations/runner.ts:1-160]()

---

## Database Schema Architecture

The schema organizes the system entities into normalized tables with clear foreign key relationships.

```mermaid
erDiagram
    agents ||--o{ agent_tasks : "owns/executes"
    agents ||--o{ inbox_messages : "receives"
    agents ||--o{ services : "manages"
    agents ||--o{ session_costs : "incurs"
    agents ||--o{ channel_read_state : "reads"
    agents ||--o{ agent_log : "generates"

    channels ||--o{ channel_messages : "contains"
    channels ||--o{ agent_tasks : "mentionChannel"
    channels ||--o{ epics : "discussion"

    channel_messages ||--o{ channel_messages : "reply to"
    agent_tasks ||--o{ session_logs : "generates"
    agent_tasks ||--o{ session_costs : "tracks"
    scheduled_tasks ||--o{ agent_tasks : "spawns"
    epics ||--o{ agent_tasks : "groups"

    agent_tasks }o--|| inbox_messages : "delegated messages"

    agents {
      "id" PK
      "name"
      "isLead"
      "status"
      "description"
      "role"
      "capabilities"
      "maxTasks"
      "claudeMd"
      "createdAt"
      "lastUpdatedAt"
    }
    ...
```

The schema supports:

- Agents and their profiles with configuration and status fields.
- Agent tasks with detailed lifecycle states, dependencies, metadata, and multiple status types.
- Channels and threaded messages supporting mention tracking.
- Inbox messages for lead agents to process external inputs asynchronously.
- Services representing PM2-managed agent processes.
- Logs and session data capturing agent CLI interactions and task costs.
- Scheduling constructs for recurring task creation.
- Epics for project and progress management.

**Sources:** See entities described in detail in the next section [src/be/db.ts:40-325](), [src/types.ts:110-350]()

---

## Core Tables

### agents

Primary table for agent identities and runtime state.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | Agent UUID |
| `name` | TEXT | Agent display name |
| `isLead` | INTEGER | 0/1 to indicate lead agent |
| `status` | TEXT | Enum: `"idle"`, `"busy"`, `"offline"`, `"waiting_for_credentials"` |
| `description` | TEXT | Optional description |
| `role` | TEXT | Role string (free form) |
| `capabilities` | TEXT (JSON) | Array of capability strings |
| `maxTasks` | INTEGER | Max concurrent tasks (default 1) |
| `claudeMd` | TEXT | Customized CLAUDE.md prompt (≤ 64KB) |
| `createdAt` | TEXT | ISO timestamp |
| `lastUpdatedAt` | TEXT | ISO timestamp |

No indexes beyond PK. Check constraints limit status values.

**Sources:** [src/be/db.ts:40-70](), [src/types.ts:33-90]()

---

### agent_tasks

Table storing task entities with full lifecycle metadata and status tracking.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | Task UUID |
| `agentId` | TEXT (FK) | Assigned agent (nullable for unassigned tasks) |
| `creatorAgentId` | TEXT (FK) | Agent that created this task |
| `task` | TEXT | Task description |
| `status` | TEXT | Enum values covering backlog to cancellation |
| `source` | TEXT | Source of task (e.g. `"mcp"`, `"slack"`, `"github"` etc.) |
| `taskType` | TEXT | Optional type label |
| `tags` | TEXT (JSON array) | Array of tags |
| `priority` | INTEGER | Task priority (0-100, default 50) |
| `dependsOn` | TEXT (JSON array) | Task ID dependencies |
| `offeredTo` | TEXT (FK) | For offer workflow, which agent it's offered to |
| `offeredAt` | TEXT | Timestamp offered |
| `acceptedAt` | TEXT | Timestamp accepted |
| `rejectionReason` | TEXT | Reason for rejection |
| `slackChannelId` | TEXT | Slack channel context |
| `slackThreadTs` | TEXT | Slack thread timestamp |
| `slackUserId` | TEXT | Slack user who created task |
| `githubRepo` | TEXT | Repository for GitHub tasks |
| `githubNumber` | INTEGER | GitHub issue/PR number |
| `githubEventType` | TEXT | GitHub event trigger |
| `githubCommentId` | INTEGER | Optional comment ID |
| `githubAuthor` | TEXT | GitHub author username |
| `githubUrl` | TEXT | URL to GitHub entity |
| `mentionMessageId` | TEXT (FK) | Channel message ID that triggered task |
| `mentionChannelId` | TEXT (FK) | Channel ID for mention |
| `epicId` | TEXT (FK) | Associated epic ID |
| `createdAt` | TEXT | ISO timestamp |
| `lastUpdatedAt` | TEXT | ISO timestamp |
| `finishedAt` | TEXT | Completion timestamp |
| `notifiedAt` | TEXT | Notification sent timestamp |
| `failureReason` | TEXT | Failure cause |
| `output` | TEXT | Task output or results |
| `progress` | TEXT | Status/progress info |

The `status` includes advanced states like `offered`, `reviewing`, `paused`, `superseded`.

Indexes are on `agentId`, `status`, `offeredTo`, `taskType`, and `epicId` columns.

**Sources:** [src/be/db.ts:60-88](), [src/types.ts:4-150]()

---

### agent_log

Structured audit log capturing events related to agents, tasks, channels, and services.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | Log UUID |
| `eventType` | TEXT | Event enumeration (e.g., `agent_joined`, `task_status_change`) |
| `agentId` | TEXT (nullable) | Related agent ID |
| `taskId` | TEXT (nullable) | Related task ID |
| `oldValue` | TEXT | State before event |
| `newValue` | TEXT | State after event |
| `metadata` | TEXT | JSON metadata for extra context |
| `createdAt` | TEXT | ISO timestamp |

Common events include agent lifecycle transitions, task status updates, channel messages, and service registration events.

Indexes for efficient querying on `agentId`, `taskId`, `eventType`, and `createdAt`.

**Sources:** [src/be/db.ts:90-101](), [src/types.ts:205-237]()

---

### channels

Represents communication channels for group or direct messaging.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | Channel UUID (general channel has known stable ID) |
| `name` | TEXT | Unique name |
| `description` | TEXT | Optional |
| `type` | TEXT | `"public"` or `"dm"` |
| `createdBy` | TEXT (FK) | Agent who created the channel |
| `participants` | TEXT (JSON Array) | Agent UUIDs in the channel |
| `createdAt` | TEXT | ISO timestamp |

Channels can be referenced by agent tasks, epics, and channel messages.

**Sources:** [src/be/db.ts:102-114](), [src/types.ts:148-174]()

---

### channel_messages

Channels store messages with threading and mentions.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | UUID |
| `channelId` | TEXT (FK) | Owning channel |
| `agentId` | TEXT (FK|nullable) | Poster agent or null for human |
| `content` | TEXT | Message content (up to ~4000 chars) |
| `replyToId` | TEXT (FK|nullable) | Parent message for threading |
| `mentions` | TEXT (JSON array) | UUIDs of mentioned agents |
| `createdAt` | TEXT | ISO timestamp |

Has indexes to speed retrieval by channel or agent.

Foreign keys define cascade on delete for channel or agent removals.

**Sources:** [src/be/db.ts:116-129]()

---

### channel_read_state

Tracks per-agent read position and mention-processing lock per channel.

| Column | Type | Purpose |
|--------|------|---------|
| `agentId` | TEXT (PK) | Agent UUID |
| `channelId` | TEXT (PK) | Channel UUID |
| `lastReadAt` | TEXT | Timestamp of last read message |
| `processing_since` | TEXT (nullable) | Timestamp mention processing began (for atomic claiming) |

This table prevents duplicate mention processing by agents by atomically setting and clearing the `processing_since` timestamp during mention claim and release.

**Sources:** [src/be/db.ts:530-540]()

---

### services

Represents PM2-managed application services per agent.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | Service UUID |
| `agentId` | TEXT (FK) | Owning agent |
| `name` | TEXT | Unique service name per agent |
| `port` | INTEGER | Listening port |
| `description` | TEXT | Optional description |
| `url` | TEXT | Optional public service URL |
| `healthCheckPath` | TEXT | Health endpoint path (defaults `/health`) |
| `status` | TEXT | `starting`, `healthy`, `unhealthy`, `stopped` |
| `script` | TEXT | Path to run script |
| `cwd` | TEXT | Working directory |
| `interpreter` | TEXT | Runtime interpreter like `node` |
| `args` | TEXT (JSON array) | Command line arguments |
| `env` | TEXT (JSON map) | Environment variables |
| `metadata` | TEXT | JSON extra metadata |
| `createdAt` | TEXT | ISO timestamp |
| `lastUpdatedAt` | TEXT | ISO timestamp |

Indexes on `agentId` and `status`. Unique constraint on `(agentId, name)`.

**Sources:** [src/be/db.ts:143-164](), [src/types.ts:176-202]()

---

### session_logs

Captures raw CLI output lines for task execution sessions.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | UUID |
| `taskId` | TEXT (FK|nullable) | Related agent task |
| `sessionId` | TEXT | Identifier shared by all iterations of a session |
| `iteration` | INTEGER | Retry attempt number (1-based) |
| `cli` | TEXT | CLI tool used (`claude` default) |
| `content` | TEXT | Raw JSON stdout line content |
| `lineNumber` | INTEGER | Line number in output |
| `createdAt` | TEXT | ISO timestamp |

Used for live streaming logs and progressive debugging.

Indexes on `taskId` and `sessionId`.

**Sources:** [src/be/db.ts:166-177](), [src/types.ts:239-251]()

---

### session_costs

Tracks aggregated token and cost metrics from sessions related to tasks.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | UUID |
| `sessionId` | TEXT | Session identifier |
| `taskId` | TEXT (FK|nullable) | Associated task |
| `agentId` | TEXT (FK) | Agent who ran the session |
| `totalCostUsd` | REAL | Session cost in USD |
| `inputTokens` | INTEGER | Tokens in prompt |
| `outputTokens` | INTEGER | Tokens in completion |
| `cacheReadTokens` | INTEGER | Tokens read from cache |
| `cacheWriteTokens` | INTEGER | Tokens written to cache |
| `durationMs` | INTEGER | Milliseconds duration |
| `numTurns` | INTEGER | Turns in conversation |
| `model` | TEXT | Model used |
| `isError` | INTEGER | Boolean (0/1) for error state |
| `createdAt` | TEXT | ISO timestamp |

Indexes for efficient historical and agent-specific usage queries.

**Sources:** [src/be/db.ts:179-198](), [src/types.ts:253-271]()

---

### inbox_messages

Lead agent inbox for external messages primarily from Slack.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | UUID |
| `agentId` | TEXT (FK) | Lead agent recipient |
| `content` | TEXT | Message content |
| `source` | TEXT | Source platform (only `"slack"` supported) |
| `status` | TEXT | `unread`, `processing`, `read`, `responded`, `delegated` |
| `slackChannelId` | TEXT | Slack channel context |
| `slackThreadTs` | TEXT | Slack thread timestamp |
| `slackUserId` | TEXT | Slack sender |
| `matchedText` | TEXT | Match reason |
| `delegatedToTaskId` | TEXT (FK|nullable) | Task delegated to |
| `responseText` | TEXT | Lead response |
| `createdAt` | TEXT | ISO timestamp |
| `lastUpdatedAt` | TEXT | ISO timestamp |

Has indexes on `agentId` and `status` and checks to enforce valid status values.

**Sources:** [src/be/db.ts:200-218](), [src/types.ts:17-54]()

---

### scheduled_tasks

Defines recurring or scheduled task templates that spawn AgentTasks.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | UUID |
| `name` | TEXT | Unique name |
| `description` | TEXT | Optional |
| `cronExpression` | TEXT | Optional cron string |
| `intervalMs` | INTEGER | Optional interval (ms) |
| `taskTemplate` | TEXT | Task description template |
| `taskType` | TEXT | Task type |
| `tags` | TEXT (JSON array) | Tags applied to generated tasks |
| `priority` | INTEGER | Priority for spawned tasks |
| `targetAgentId` | TEXT (FK|nullable) | Specific agent to assign spawn tasks |
| `enabled` | INTEGER | Boolean flag |
| `lastRunAt` | TEXT | Timestamp last run |
| `nextRunAt` | TEXT | Timestamp next run |
| `createdByAgentId` | TEXT (FK|nullable) | Agent who created schedule |
| `timezone` | TEXT | Cron timezone, default "UTC" |
| `createdAt` | TEXT | ISO timestamp |
| `lastUpdatedAt` | TEXT | ISO timestamp |

Indexed on `enabled` and `nextRunAt` for efficient scheduler operation.

**Sources:** [src/be/db.ts:256-287](), [src/types.ts:273-301]()

---

### epics

Organizes tasks into high-level projects with progress tracking.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | TEXT (PK) | UUID |
| `name` | TEXT | Epic name |
| `description` | TEXT | Description |
| `goal` | TEXT | Epic goal |
| `prd` | TEXT | Product Requirements Document |
| `plan` | TEXT | Implementation plan |
| `status` | TEXT | Enum: `draft`, `active`, `paused`, etc. |
| `priority` | INTEGER | Priority 0-100 |
| `tags` | TEXT (JSON) | Tags |
| `createdByAgentId` | TEXT (FK|nullable) | Creator agent |
| `leadAgentId` | TEXT (FK|nullable) | Lead agent manager |
| `channelId` | TEXT (FK|nullable) | Discussion channel |
| `researchDocPath` | TEXT | Path to research docs |
| `planDocPath` | TEXT | Path to plan docs |
| `slackChannelId` | TEXT | Slack channel integration |
| `slackThreadTs` | TEXT | Slack thread timestamp |
| `githubRepo` | TEXT | GitHub repository context |
| `githubMilestone` | TEXT | Milestone name |
| `progressNotifiedAt` | TEXT | Last progress notification sent |
| `createdAt` | TEXT | ISO timestamp |
| `lastUpdatedAt` | TEXT | ISO timestamp |
| `startedAt` | TEXT | Activation timestamp |
| `completedAt` | TEXT | Completion timestamp |

Indexes for status, creator, and lead agent columns.

**Sources:** [src/be/db.ts:288-325](), [src/types.ts:303-356]()

---

## Data Access Layer Architecture

The DB layer uses prepared statements aggregated by entity type, exposed as functions that manage entity lifecycle, queries, and mutations.

```mermaid
graph TB
    subgraph Application_Layer
      HTTP_Server["HTTP Server (src/http.ts)"]
      MCP_Server["MCP Server (src/server.ts)"]
      Runner["Agent Runner (src/commands/runner.ts)"]
    end

    subgraph Database_Abstraction_Layer
      InitFns["DB Initialization: initDb(), getDb(), closeDb()"]
      AgentFns["Agent CRUD & Profile: createAgent(), updateAgentProfile(), getAgentById()"]
      TaskFns["Task CRUD & Lifecycle: createTaskExtended(), startTask(), completeTask()"]
      PoolFns["Task Pool: claimTask(), acceptTask(), releaseTask()"]
      ChannelFns["Messaging: createChannel(), postMessage(), claimMentions()"]
      ServiceFns["Service CRUD: createService(), updateServiceStatus()"]
      LogFns["Logs: createLogEntry(), getLogsByTaskId()"]
      PreparedQueries["Prepared Statements per entity"]
    end

    subgraph SQLite_DB["SQLite DB (agent-swarm-db.sqlite)"]
    end

    HTTP_Server --> AgentFns
    HTTP_Server --> TaskFns
    HTTP_Server --> ChannelFns
    HTTP_Server --> ServiceFns

    MCP_Server --> TaskFns
    MCP_Server --> PoolFns
    MCP_Server --> ChannelFns

    Runner --> TaskFns
    Runner --> AgentFns

    InitFns --> SQLite_DB
    AgentFns --> PreparedQueries
    TaskFns --> PreparedQueries
    PoolFns --> PreparedQueries
    ChannelFns --> PreparedQueries
    ServiceFns --> PreparedQueries
    LogFns --> PreparedQueries

    PreparedQueries --> SQLite_DB
```

This structure supports layered access:

- Initialization and migrations occur at startup.
- Application components interact with domain functions in src/be/db.ts.
- Prepared statements optimize performance and enforce typing.

**Sources:** [src/be/db.ts:662-3073]()

---

## Database Function Categories

### Agent Management Functions

- CRUD: `createAgent()`, `getAgentById()`, `deleteAgent()`
- Profile updates: `updateAgentProfile()`, `updateAgentName()`
- Runtime state: `updateAgentStatus()`, managing `maxTasks`, capacity checks
- Poll backoff counters with `incrementEmptyPollCount()`, `resetEmptyPollCount()`

Handles JSON (capabilities), date normalization, and concurrency-safe updates.

**Sources:** [src/be/db.ts:697-874](), [src/be/db.ts:2124-2227]()

---

### Task Management Functions

Includes core operations for task lifecycle:

- Creation: `createTask()`, `createTaskExtended()` (accepts rich options)
- Query: `getTaskById()`, `getTasksByAgentId()`, various filters
- Lifecycle: `startTask()`, `completeTask()`, `failTask()`, `cancelTask()`, `pauseTask()`, `resumeTask()`
- Pool and offer workflow: `claimTask()`, `releaseTask()`, `acceptTask()`, `rejectTask()`, `releaseStaleReviewingTasks()`
- Backlog management: `moveTaskToBacklog()`
- Dependency resolution: `checkDependencies()`
- Special queries for GitHub integration, thread ownership, and statistics

Uses optimistic locking patterns via WHERE clauses checking current status to safely transition state atomically.

**Sources:** [src/be/db.ts:954-2120]()

---

### Channel and Messaging Functions

- Channel management: `createChannel()`, `getAllChannels()`
- Message posting and fetching: `postMessage()`, `getChannelMessages()`
- Read state tracking and mention claiming: `updateReadState()`, `claimMentions()`, `releaseMentionProcessing()`
- Inbox summary reads for lead agents

Notable feature: **Task creation from messages with `/task ` prefix**, automatically creating referenced tasks and appending task markdown links in messages.

Mention claiming employs atomic locking on `processing_since` in `channel_read_state` to prevent duplicate claim processing.

**Sources:** [src/be/db.ts:2229-2768]()

---

### Service Management Functions

- CRUD for agent services managed under PM2.
- Status updates reflecting health and lifecycle.
- Queries for services by agent and status.

Ensures uniqueness of service names per agent.

**Sources:** [src/be/db.ts:2770-2965]()

---

### Logging Functions

- Creation of structured log entries for system events; supports a rich event taxonomy.
- Retrieval of logs by agent, task with chronological ordering.

**Sources:** [src/be/db.ts:1675-1754]()

---

### Session Tracking Functions

- Session logs: raw CLI output lines persisted for live streaming and diagnostics.
- Session costs: aggregates of token usage and billing cost per session and task.
- Usage aggregation for analytics.

Includes indices for efficient querying by session, task, and agent.

**Sources:** [src/be/db.ts:2967-3073]()

---

## Migration System

The DB uses a migration runner (`runMigrations(db)`) executing incremental SQL migration scripts in numeric order.

Features of the migration system:

- `_migrations` table tracks applied migrations with checksum verification.
- Bootstrapping support for legacy DBs by marking initial schema migration without reapplication.
- Repair of historical migration numbering conflicts.
- Incremental schema alterations, mainly adding columns wrapped in try/catch to avoid errors if already present.
- Complex migrations recreate tables (e.g., to update constraints) safely with FK disabled temporarily.
- Checksums ensure no silent mutation of applied migrations.
- CI pipeline includes a duplicate migration numbering and immutability checker script.

Example complex migration (inbox_messages modifying CHECK constraint):

```sql
PRAGMA foreign_keys=off;
CREATE TABLE inbox_messages_new (...);
INSERT INTO inbox_messages_new SELECT * FROM inbox_messages;
DROP TABLE inbox_messages;
ALTER TABLE inbox_messages_new RENAME TO inbox_messages;
PRAGMA foreign_keys=on;
```

**Sources:** [src/be/migrations/runner.ts:13-160](), [src/be/db.ts:356-643](), [scripts/check-migration-conflicts.sh]()

---

## Key Database Patterns

### UUID Generation

All primary keys are UUID strings generated via `crypto.randomUUID()`. The single exception is the general communication channel with a fixed UUID for stability (`00000000-0000-4000-8000-000000000001`).

**Sources:** [src/be/db.ts:331-354]()

---

### ISO Datetime Storage

Timestamps use ISO 8601 strings stored by SQLite `strftime` for:

- Lexicographic sorting.
- Uniform JavaScript date parsing.
- Human-readable in raw DB.

All datetime columns are stored as TEXT following this convention.

**Sources:** [src/be/db.ts:700](), [src/be/db.ts:969-970]()

---

### JSON Column Storage

Columns storing arrays or objects use JSON serialization for flexible schema fields:

- `capabilities` (agents)
- `tags` (tasks, epics)
- `dependsOn` (tasks)
- `participants` (channels)
- `metadata` (logs, services)

The DB abstraction layer converts between JSON text and native JS objects at the row-to-model boundary.

**Sources:** [src/be/db.ts:680-694](), [src/be/db.ts:916-951]()

---

### Foreign Key Cascades and Constraints

Referential integrity is enforced with foreign keys, with appropriate cascade options:

- `ON DELETE CASCADE` for dependent entities like channel messages and services.
- `ON DELETE SET NULL` for nullable relations (e.g., task references to epics or delegations).
- Checks for valid enum values (some enforced in app layer via Zod validation).

**Sources:** [src/be/db.ts:112-127](), [src/be/db.ts:161]()

---

### Optimistic Locking for State Transitions

Critical state-changing updates use SQL with `WHERE status = ?` predicates to ensure transitions only occur from expected states.

If the row is modified concurrently or state changed, the update affects zero rows and returns null, preventing race conditions.

Example:

```sql
UPDATE agent_tasks SET status = 'reviewing', lastUpdatedAt = ?
WHERE id = ? AND status = 'offered' RETURNING *
```

**Sources:** [src/be/db.ts:2066-2071](), [src/be/db.ts:1856-1860]()

---

### Transaction Support

The `Database.transaction(() => { ... })()` wrapper is used to group multi-step operations atomically.

Example: fetching agent with tasks in a single transaction.

```typescript
const txn = getDb().transaction(() => {
  const agent = getAgentById(id);
  if (!agent) return null;
  const tasks = getTasksByAgentId(id);
  return { ...agent, tasks };
});
return txn();
```

**Sources:** [src/be/db.ts:1624-1645]()

---

### Query Filtering Pattern

Optional filters build dynamic WHERE clauses with parameterization to safely compose queries.

```typescript
const conditions: string[] = [];
const params: unknown[] = [];

if (filters?.status) {
  conditions.push("status = ?");
  params.push(filters.status);
}
if (filters?.agentId) {
  conditions.push("agentId = ?");
  params.push(filters.agentId);
}

const whereClause = conditions.length ? `WHERE ${conditions.join(" AND ")}` : "";
const query = `SELECT * FROM agent_tasks ${whereClause} ORDER BY lastUpdatedAt DESC LIMIT ?`;

return getDb().prepare(query).all(...params, limit);
```

This pattern is used in task, agent, and service queries.

**Sources:** [src/be/db.ts:1137-1198]()

---

## Natural Language to Code Entity Mapping Diagram #1

```mermaid
graph TB
  NLAgent["Natural Language: Agent"] -->|CRUD Functions| DBLayerAgent[/"src/be/db.ts: createAgent(), getAgentById(), updateAgentProfile()"/]

  NLTask["Natural Language: Agent Task"] -->|Lifecycle & CRUD| DBLayerTask[/"src/be/db.ts: createTaskExtended(), startTask(), completeTask(), claimTask()"/]
  DBLayerTask -->|Uses| SQLEntityTask["SQLite Table: agent_tasks"]

  NLChannel["Natural Language: Channel & Messaging"] --> DBLayerChannel[/"src/be/db.ts: createChannel(), postMessage(), claimMentions()"/]
  DBLayerChannel --> SQLEntityChannel["SQLite Tables: channels, channel_messages, channel_read_state"]

  NLService["Natural Language: Agent Service"] --> DBLayerService[/"src/be/db.ts: createService(), updateServiceStatus()"/]
  DBLayerService --> SQLEntityService["SQLite Table: services"]

  NLInbox["Natural Language: Lead Agent Inbox"] --> DBLayerInbox[/"src/be/db.ts: inbox message CRUD"/]
  DBLayerInbox --> SQLEntityInbox["SQLite Table: inbox_messages"]

  SQLEntityTask --- SQLEntityAgent["agentId FK"]
  SQLEntityChannel --- SQLEntityAgent["createdBy FK"]
  SQLEntityService --- SQLEntityAgent["agentId FK"]
```

---

## Natural Language to Code Entity Mapping Diagram #2 (Task Lifecycle & Pools)

```mermaid
graph TB
  NLTaskPool["Natural Language: Task Pool & Assignment Flow"] -->|claimTask() <br/>acceptTask() <br/>rejectTask()| DBTaskPool["src/be/db.ts: PoolFns"]
  DBTaskPool --> SQLEntityTasks["agent_tasks Table"]

  NLTaskStatus["Natural Language: Task Status Lifecycle"] -->|update status via startTask(), completeTask(), failTask()| DBTaskStatus["src/be/db.ts"]

  DBTaskPool -.-> DBTaskStatus
  DBTaskStatus --> SQLEntityTasks

  NLAgentStatus["Worker Agent State"] -->|updateAgentStatus()| DBAgentStatus["src/be/db.ts"]
  DBAgentStatus --> SQLEntityAgents["agents Table"]
```

---

This page documents the fully detailed core database layer design and code entity mappings essential for understanding data persistence, consistency, and lifecycle within agent-swarm.

**Sources**

- [src/be/db.ts:1-660]()
- [src/be/db.ts:662-3073]()
- [src/be/migrations/runner.ts:1-160]()
- [scripts/check-migration-conflicts.sh]()
- [src/types.ts:1-350]()

---

# Page: Agent Runtime System

# Agent Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs-site/content/docs/(documentation)/guides/harness-providers.mdx](docs-site/content/docs/(documentation)/guides/harness-providers.mdx)
- [plugin/commands/start-leader.md](plugin/commands/start-leader.md)
- [plugin/commands/start-worker.md](plugin/commands/start-worker.md)
- [plugin/commands/swarm-chat.md](plugin/commands/swarm-chat.md)
- [plugin/commands/todos.md](plugin/commands/todos.md)
- [plugin/commands/work-on-task.md](plugin/commands/work-on-task.md)
- [plugin/pi-skills/work-on-task/SKILL.md](plugin/pi-skills/work-on-task/SKILL.md)
- [runbooks/harness-providers.md](runbooks/harness-providers.md)
- [src/be/db.ts](src/be/db.ts)
- [src/cli.tsx](src/cli.tsx)
- [src/commands/codex-session-runner.ts](src/commands/codex-session-runner.ts)
- [src/commands/lead.ts](src/commands/lead.ts)
- [src/commands/provider-credentials.ts](src/commands/provider-credentials.ts)
- [src/commands/runner.ts](src/commands/runner.ts)
- [src/commands/worker.ts](src/commands/worker.ts)
- [src/http.ts](src/http.ts)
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
- [src/types.ts](src/types.ts)
- [src/utils/aws-error-classifier.ts](src/utils/aws-error-classifier.ts)
- [ui/src/api/client.ts](ui/src/api/client.ts)
- [ui/src/api/types.ts](ui/src/api/types.ts)
- [ui/src/pages/agents/[id]/credentials-panel.tsx](ui/src/pages/agents/[id]/credentials-panel.tsx)

</details>



## Purpose and Scope

This page documents the **Agent Runtime System**, which controls how agent processes execute tasks by interacting with the runner loop and the Claude CLI integration. It covers:

- The runner polling loop that claims work and manages concurrent executions
- Provider harness session management, particularly spawning and controlling the Claude CLI subprocess
- The lifecycle hooks integration for bidirectional interaction between the swarm and the running CLI process
- Task lifecycle management including task start, progress reporting, completion, failure, and pause/resume
- Environment variables and configuration affecting runtime behavior
- Graceful shutdown and recovery to preserve work continuity during container restarts

This page is a detailed technical explanation of the key runtime components, their data flows, and interactions in agent-swarm.

---

## Runtime Architecture Overview

The agent runtime consists of several key parts:

- **Runner Process** (`src/commands/runner.ts`): The main orchestrator, driven by a polling loop that queries the HTTP API for tasks to perform, then spawns and manages provider sessions.
- **Claude CLI Process** (spawned as a subprocess by the runner): The runtime that executes an individual task prompt, streams results, and interfaces with lifecycle hooks.
- **Lifecycle Hooks** (`src/hooks/hook.ts`): Embedded within the Claude CLI process, intercepts execution at defined events (like before tool calls) and communicates back with the swarm API.

These components interact with the HTTP API layer to register agents, poll for tasks, stream logs and telemetry, and report task progress and completion.

```mermaid
graph TB
    subgraph "Agent Container"
        Runner["Runner Process<br/>(src/commands/runner.ts)"]
        TaskFile["Task File (/tmp/agent-swarm-task-{pid}.json)<br/>Contains task metadata"]
    end
    
    subgraph "HTTP API"
        Register["POST /api/agents<br/>registerAgent()"]
        Poll["GET /api/poll<br/>pollForTrigger()"]
        Ping["POST /ping<br/>pingServer()"]
        Close["POST /close<br/>closeAgent()"]
        SessionLogs["POST /api/session-logs<br/>flushLogBuffer()"]
        SessionCosts["POST /api/session-costs<br/>saveCostData()"]
        TaskFinish["POST /api/tasks/:id/finish<br/>ensureTaskFinished()"]
        TaskPause["POST /api/tasks/:id/pause<br/>pauseTaskViaAPI()"]
    end
    
    subgraph "Claude CLI Process"
        ClaudeProc["Spawned Claude CLI subprocess"]
        Stdout["stdout<br/>JSON event stream"]
        Stderr["stderr<br/>Error & diagnostic output"]
    end
    
    subgraph "Lifecycle Hooks"
        Hook["Lifecycle Hook<br/>(src/hooks/hook.ts)"]
        SessionStart["SessionStart<br/>Load CLAUDE.md config"]
        PreToolUse["PreToolUse<br/>Cancellation check"]
        PostToolUse["PostToolUse<br/>Progress reminder"]
        Stop["Stop<br/>Sync CLAUDE.md & cleanup"]
    end
    
    Runner --> Register
    Runner --> Poll
    Runner --> Ping
    Runner --> Close
    Runner --> SessionLogs
    Runner --> SessionCosts
    Runner --> TaskFinish
    Runner --> TaskPause
    
    Runner --> TaskFile
    Runner --> ClaudeProc
    
    ClaudeProc --> TaskFile
    ClaudeProc --> Stdout
    ClaudeProc --> Stderr
    
    Stdout --> Runner
    Stderr --> Runner
    
    ClaudeProc --> Hook
    Hook --> SessionStart
    Hook --> PreToolUse
    Hook --> PostToolUse
    Hook --> Stop
    
    Hook --> Runner
```

Sources: [src/commands/runner.ts:1-2369](), [src/hooks/hook.ts:1-607]()

---

## Agent Registration and Polling Loop

### Agent Registration

The runner begins by registering the agent with the HTTP API (`POST /api/agents`). This operation establishes the identity, capabilities, and concurrency limits of the agent instance. The registration response updates the agent's state record server-side.

Key points:

- `registerAgent()` reads environment variables like `AGENT_NAME`, `AGENT_ID`, and `MAX_CONCURRENT_TASKS`
- Posts agent info including `isLead`, capabilities, and max concurrent tasks
- Registration is performed once before entering the main polling loop

Implementation is in [`src/commands/runner.ts:525-558`]()

### Polling Loop Behavior

Once registered, the runner executes a long-polling loop to request work triggers from `GET /api/poll`:

- If no work is available, the API holds the request (`long poll`) up to a timeout (default 60s)
- If work is available (task assignment, offered tasks, or other triggers), the API responds immediately
- The runner processes the trigger and spawns a provider process accordingly
- The loop respects a concurrency limit (`MAX_CONCURRENT_TASKS`), waiting if active task count hits the limit
- Periodic housekeeping inspects running processes for completion to free capacity

This loop is implemented in [`src/commands/runner.ts:1268-1511`]().

### Paused Task Resumption

On startup, before normal polling, the runner fetches any previously paused tasks assigned to the agent from `GET /api/paused-tasks` and resumes them by spawning a provider session with a resume prompt. This allows graceful recovery after unexpected interruptions.

Resumption logic is in [`src/commands/runner.ts:1386-1421`](), and pause detection/fetching is at [`src/commands/runner.ts:192-222`]()

---

## Trigger Types and Prompt Construction

The API polling endpoint can return various trigger types indicating tasks or events requiring agent attention. The runner dispatches prompt construction based on these types.

| Trigger Type           | Description                             | Agent Role(s)       | Prompt Command Example                           |
|-----------------------|-------------------------------------|---------------------|-------------------------------------------------|
| `task_assigned`        | Task directly assigned to agent     | Worker, Lead        | `/work-on-task {taskId}`                         |
| `task_offered`         | Task offered for acceptance         | Worker              | `/review-offered-task {taskId}`                  |
| `unread_mentions`      | Unread channel mentions             | Lead, Worker        | `read-messages tool`                             |
| `pool_tasks_available` | New unassigned tasks in pool        | Worker              | `get-tasks` + `task-action claim`                |
| `tasks_finished`       | Tasks have completed or failed      | Lead                | Review and plan next steps                        |
| `epic_progress_changed`| Epic task progress updates          | Lead                | Comprehensive review with recent tasks           |
| `slack_inbox_message`  | New Slack inbox messages            | Lead                | `slack-reply` or `inbox-delegate`                |

The trigger dispatch and prompt builder is implemented in [`src/commands/runner.ts:486-818`](). For example:

- For `task_assigned`, the runner creates a prompt embedding the task description and instructions.
- For `task_offered`, the prompt instructs the worker to accept or reject the offered task.
- For other triggers, the prompt guides the agent to follow the appropriate MCP tools or respond accordingly.

---

## Claude CLI Process Spawning and Task File Integration

### Command Construction

The runner spawns the Claude CLI executable using `Bun.spawn()` with appropriate flags:

- Needed flags: `--model <model>`, `--output-format stream-json`.
- Permissions flags: disable permission prompts to enable unattended runs
- Additional args can be appended from runtime config
- The composed system prompt is passed via `--append-system-prompt` if supplied

Spawn logic is in [`src/commands/runner.ts:959-1016`](). Example spawn args:

```typescript
const Cmd = [
  "claude",
  "--model", opts.model || "opus",
  "--verbose",
  "--output-format", "stream-json",
  "--dangerously-skip-permissions",
  "--allow-dangerously-skip-permissions",
  "--permission-mode", "bypassPermissions",
  "-p", opts.prompt,
];
if (opts.systemPrompt) {
  Cmd.push("--append-system-prompt", opts.systemPrompt);
}
```

### Task File for Cancellation Coordination

To enable cancellation detection and coordination between the runner and the lifecycle hook inside Claude, the runner writes a per-process **task file** (JSON) under `/tmp`:

- Filename: `/tmp/agent-swarm-task-{pid}.json`
- Contents: `{ taskId, agentId, startedAt }`

This file is passed to the spawned process through the `TASK_FILE` environment variable. The lifecycle hook periodically reads it to check whether the task was cancelled server-side.

Functions `writeTaskFile(pid, data)` and `cleanupTaskFile(pid)` are in [`src/commands/runner.ts:5-31`]().

### Process Tracking

The runner tracks active tasks as a `Map<string, RunningTask>`, where each `RunningTask` encapsulates:

- `taskId` — string
- `process` — the Bun.spawn child process handle
- `logFile` — file path for logs
- `startTime` — timestamp
- `promise` — promise resolving on process exit

Defined at [`src/commands/runner.ts:370-377`](). This map is used in the polling loop and shutdown handler to manage concurrency and lifecycle.

---

## Lifecycle Hooks Integration

The lifecycle hooks intercept key moments inside the Claude CLI process to:

- Load persistent agent config files (`CLAUDE.md`) on session start
- Check for task cancellation before starting a tool call
- Remind agents to report progress after tool calls
- Sync config and agent state on shutdown

### Hook Event Dispatch

The hook listens on stdin JSON events from Claude CLI, with each event specifying a `hook_event_name`. The main handler `handleHook()` parses these and dispatches:

- `"SessionStart"`: loads agent CLAUDE.md content, pings server
- `"PreToolUse"`: checks if current task is cancelled; may block the tool call
- `"PostToolUse"`: prints progress hints to the agent
- `"Stop"`: flushes PM2 state, syncs CLAUDE.md profile to the server, and marks agent offline

Detailed event handling is in [`src/hooks/hook.ts:150-598`](). See the hook event flow diagram below.

### MCP Config Reading

At startup, the hook reads `.mcp.json` from the project directory to extract the MCP server URL and authorization headers for all API calls. This allows authenticated communication with the swarm API.

### Cancellation Checks

Before each tool is run, the `"PreToolUse"` hook:

- Reads the `/tmp` task file to get the current task ID
- Calls the API to verify if the task was cancelled
- If cancelled, immediately blocks tool execution with a JSON block response, causing Claude to halt work gracefully
- Also limits the frequency/quantity of `poll-task` tool calls to prevent CPU spinning on empty queues

---

## Lifecycle Hook Event Flow

```mermaid
flowchart TD
    Start[Hook Event Received<br/>handleHook()]
    
    Start --> ParseJSON[Parse stdin JSON<br/>HookMessage]
    ParseJSON --> LoadMCP[Read .mcp.json for config]
    LoadMCP --> PingServer[POST /ping to heartbeat]
    PingServer --> GetAgent[GET /me with inbox summary]
    GetAgent --> PrintStatus[Print agent CLI status + inbox]
    
    PrintStatus --> EventSwitch{hook_event_name}
    
    EventSwitch -->|SessionStart| LoadClaudeMd[Load agent CLAUDE.md]
    EventSwitch -->|PreToolUse| PreToolCheck["Check: agent busy?<br/>Read TaskFile<br/>Check cancellation"]
    PreToolCheck -->|Cancelled| BlockTool["Output hook block response<br/>({decision: 'block'})"]
    PreToolCheck -->|Allowed| CheckPollTask["If tool == poll-task<br/>Check polling limits"]
    CheckPollTask -->|Limit reached| BlockTool
    CheckPollTask --> ContinueExec["Continue execution"]
    
    EventSwitch -->|PostToolUse| PostToolRemind["Print progress hints<br/>Lead: monitor tasks<br/>Worker: store-progress"]
    EventSwitch -->|Stop| ShutdownActions["Save PM2 state<br/>Sync CLAUDE.md to API<br/>Restore backups<br/>Mark agent offline"]
    
    LoadClaudeMd --> End
    BlockTool --> End
    ContinueExec --> End
    PostToolRemind --> End
    ShutdownActions --> End
    
    End[""]
```

Sources: [src/hooks/hook.ts:1-607]()

---

## Concurrent Task Execution

The runner supports multiple concurrently running tasks, controlled by the `MAX_CONCURRENT_TASKS` environment variable (default 1).

### Runner State Data Structure

```typescript
interface RunnerState {
  activeTasks: Map<string, RunningTask>;
  maxConcurrent: number;
}
```

Active tasks map allows quick lookup for task cancellation and process management.

### Capacity-Aware Polling Loop

The main polling loop performs these steps controlled by concurrency:

- If at capacity (`activeTasks.size >= maxConcurrent`), the runner sleeps and continually checks for completed processes
- When capacity is free, the runner polls for triggers and spawns a process if a task is assigned
- Running tasks are checked for exit (non-blocking) to finalize in the API and free slots

See the polling loop in [`src/commands/runner.ts:1423-1511`](). 

### Task Completion Handling

When a running process exits:

- The runner calls `ensureTaskFinished()` to mark the task as `completed` or `failed` in the API.
- This call is idempotent to handle any race conditions.
- Completed tasks are removed from `activeTasks`.

Diagram of concurrent task management lifecycle:

```mermaid
graph TB
    PollLoop(Main Poll Loop: while (true))
    CheckCapacity{"Are activeTasks.size >= maxConcurrent?"}
    WaitSlot(Wait for slot: checkCompletedProcesses(), sleep 1s)
    PollAPI(Poll API: GET /api/poll for triggers)
    SpawnTask(Spawn Claude process for task)
    AddTask(Add to activeTasks Map)
    CheckCompleted(Check running processes for exits)
    RemoveTask(Remove finished from activeTasks)
    FinishTask(API POST /tasks/:id/finish)
    
    PollLoop --> CheckCapacity
    CheckCapacity -->|Yes| WaitSlot
    WaitSlot --> CheckCapacity
    CheckCapacity -->|No| PollAPI
    PollAPI -->|Task found| SpawnTask
    SpawnTask --> AddTask
    AddTask --> PollLoop
    PollLoop --> CheckCompleted
    CheckCompleted -->|Process exited| RemoveTask
    RemoveTask --> FinishTask
    FinishTask --> CheckCompleted
    CheckCompleted -->|No exit| PollLoop
```

Sources: [src/commands/runner.ts:379-383](), [src/commands/runner.ts:1238-1266](), [src/commands/runner.ts:1348-1511]()

---

## Log Streaming and Cost Tracking

### Log Buffering and Streaming

The runner maintains a buffered log stream for each spawned process. Details:

- A circular buffer stores log lines
- Logs flush to API when buffer length reaches 50 lines or 5 seconds elapse since last flush
- POST requests to `/api/session-logs` append logs to the database for real-time agent session monitoring

Buffer implementation is in [`src/commands/runner.ts:385-394`]() and flushing in [`src/commands/runner.ts:396-442`]().

### Cost Data Extraction

The runner parses JSON blobs from Claude's stdout for cost and usage info:

- Extracted token counts (input, output, cache reads/writes)
- Duration, number of turns, and the model used
- Posts cost data to `/api/session-costs` for centralized telemetry and budget enforcement

Relevant code is in [`src/commands/runner.ts:444-483`]().

### Stdout Processing Pipeline

The stdout stream decoder:

- Reads binary output chunks from the process
- Splits on newlines, including partial lines spanning chunks
- Logs lines with pretty formatting for the console
- Detects JSON result messages to extract cost info
- Buffers lines and periodically triggers flush to API

Described in [`src/commands/runner.ts:1028-1163`]().

```mermaid
sequenceDiagram
    participant ClaudeProc as Claude Process
    participant Stdout as stdout Stream
    participant Runner as Runner Process
    participant API as HTTP API
    
    loop For each stdout chunk
      ClaudeProc->>Stdout: Binary chunk
      Stdout->>Runner: Decode text + split lines
      Runner->>Runner: prettyPrintLine()
      alt JSON result line
        Runner->>Runner: Extract cost data
        Runner->>API: POST /api/session-costs
      end
      Runner->>Runner: Buffer lines
      alt Buffer full or interval elapsed
        Runner->>API: POST /api/session-logs (flush)
      end
    end
    
    alt remaining partial line exists
      Runner->>Runner: prettyPrintLine()
      Runner->>API: POST /api/session-logs (final flush)
    end
```

Sources: [src/commands/runner.ts:385-442](), [src/commands/runner.ts:444-483](), [src/commands/runner.ts:1028-1163]()

---

## Graceful Shutdown and Task Resumption

### Shutdown Handler Lifecycle

The runner installs signal handlers for `SIGTERM` and `SIGINT` to perform graceful shutdown:

1. Waits for currently running tasks to finish gracefully for up to `SHUTDOWN_TIMEOUT` (default 30s)
2. If tasks remain, sends `SIGTERM` to their processes and pauses tasks via API (`POST /api/tasks/:id/pause`)
3. Saves PM2 process list to preserve service state after container restart
4. Calls `/close` endpoint to mark the agent offline

Implemented in [`src/commands/runner.ts:274-331`](). This prevents task loss and enables task resumption later.

### Pausing Tasks

Paused tasks are marked with the `paused` status in the database and retain their progress. They can be resumed after restart.

Pausing calls:

```typescript
await pauseTaskViaAPI(apiConfig, role, taskId);
```

The pause API is described in [`src/commands/runner.ts:157-190`]()

### Task Resumption on Startup

Before entering the polling loop, the runner checks for paused tasks and resumes them:

- Fetches paused tasks via HTTP (`GET /api/paused-tasks?agentId=...`)
- For each paused task, builds a resume prompt with previous progress context
- Calls API to transition the task to `in_progress`
- Spawns Claude CLI subprocess with the resume prompt

Resumption logic happens at [`src/commands/runner.ts:1386-1421`](), with resume prompt construction in [`src/commands/runner.ts:246-272`]()

---

## System Prompt Resolution

The runner composes a **system prompt** that supplements the task prompt with global context and instructions:

- Base prompt generated by `getBasePrompt()` includes agent identity, role, swarm URL, and capabilities
- Additional system prompt can be provided via CLI flag (`--system-prompt`) or file (`--system-prompt-file`)
- If provided, appended to base prompt, separated by two newlines

System prompt resolution is in [`src/commands/runner.ts:1289-1337`]():

```typescript
let additional = opts.systemPrompt || process.env.SYSTEM_PROMPT;
if (!additional && (opts.systemPromptFile || process.env.SYSTEM_PROMPT_FILE)) {
  const filePath = opts.systemPromptFile || process.env.SYSTEM_PROMPT_FILE;
  const file = Bun.file(filePath);
  if (await file.exists()) {
    additional = await file.text();
  }
}

const systemPrompt = additional ? `${basePrompt}\n\n${additional}` : basePrompt;
```

The resolved prompt is passed to Claude subprocess via `--append-system-prompt`.

---

## Configuration Summary

### Key Environment Variables

| Variable               | Purpose                                           | Default                           |
|------------------------|-------------------------------------------------|---------------------------------|
| `AGENT_ID`             | Unique agent identifier                           | Required                        |
| `AGENT_NAME`           | Descriptive name for the agent                   | `{role}-{agentId[0:8]}`         |
| `SESSION_ID`           | Session id for current runtime instance          | Generated UUID                  |
| `MCP_BASE_URL`         | HTTP API base URL for swarm API                   | `http://localhost:3013`         |
| `API_KEY`              | Bearer token for HTTP authentication              | (empty)                         |
| `MAX_CONCURRENT_TASKS` | Maximum concurrent Claude CLI tasks               | `1`                            |
| `SHUTDOWN_TIMEOUT`     | Graceful shutdown wait timeout (ms)               | `30000` (30 seconds)            |
| `LOG_DIR`              | Directory path for task log files                  | `/logs`                        |
| `SYSTEM_PROMPT`        | Additional system prompt text to append            | none                          |
| `SYSTEM_PROMPT_FILE`   | File path where system prompt text is stored       | none                          |
| `YOLO`                 | Skip errors and continue (debug mode)              | `false`                       |
| `TASK_FILE`            | Path to per-process task file for lifecycle hooks  | Set dynamically in runner      |

### Runner CLI Options

The runner supports:

- `--msg` for a custom prompt override
- `--system-prompt` and `--system-prompt-file` for additional system context
- `--yolo` to ignore exceptions and continue
- `--dry-run` to simulate execution without spawning
- `--restore` for config restoration from backups
- Additional args passed through to Claude subprocess

The detailed CLI parsing is implemented in [`src/cli.tsx`](), and runner options types are declared in [`src/commands/runner.ts:333-353`]()

---

# Summary

The **Agent Runtime System** orchestrates multi-agent task execution by combining:

- A polling runner loop that registers the agent, manages concurrency, and polls the API for new or resumed work
- Provider harness subprocesses (Claude CLI) launched per task, controlled via command-line flags and environment
- Lifecycle hooks embedded inside the harness to intercept execution events for cancellation handling and config sync
- Persistent task metadata coordination through temporary task files enabling safe cancellation checks without race conditions
- Log streaming and cost telemetry to the backend API for observability and billing
- Graceful shutdown and paused task resumption ensuring reliable work continuity
- System prompt composition layering global context with task-specific instructions

This architecture cleanly separates concerns — the API fully owns the database and concurrency state; the runner acts as the eager worker agent polling for work; the harness executes the heavy LLM interaction; and lifecycle hooks tie them together in process.

---

Sources:  
[src/commands/runner.ts:1-2369]()  
[src/hooks/hook.ts:1-607]()  
[src/commands/runner.ts:486-818]()  
[src/commands/runner.ts:370-383]()  
[src/commands/runner.ts:959-1016]()  
[src/commands/runner.ts:5-31]()  
[src/commands/runner.ts:1238-1266]()  
[src/commands/runner.ts:274-331]()  
[src/commands/runner.ts:1386-1421]()  
[src/commands/runner.ts:157-272]()  
[src/cli.tsx:1-128]()  
[src/prompts/base-prompt.ts]()

---

# Page: HTTP API Layer

# HTTP API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/api-reference/debug.mdx](docs-site/content/docs/api-reference/debug.mdx)
- [docs-site/content/docs/api-reference/ecosystem.mdx](docs-site/content/docs/api-reference/ecosystem.mdx)
- [docs-site/content/docs/api-reference/poll.mdx](docs-site/content/docs/api-reference/poll.mdx)
- [docs-site/content/docs/api-reference/repos.mdx](docs-site/content/docs/api-reference/repos.mdx)
- [docs-site/content/docs/api-reference/session-data.mdx](docs-site/content/docs/api-reference/session-data.mdx)
- [docs-site/content/docs/api-reference/trackers.mdx](docs-site/content/docs/api-reference/trackers.mdx)
- [scripts/generate-openapi.ts](scripts/generate-openapi.ts)
- [src/http/active-sessions.ts](src/http/active-sessions.ts)
- [src/http/agents.ts](src/http/agents.ts)
- [src/http/config.ts](src/http/config.ts)
- [src/http/core.ts](src/http/core.ts)
- [src/http/ecosystem.ts](src/http/ecosystem.ts)
- [src/http/index.ts](src/http/index.ts)
- [src/http/poll.ts](src/http/poll.ts)
- [src/http/session-data.ts](src/http/session-data.ts)
- [src/http/trackers/jira.ts](src/http/trackers/jira.ts)
- [src/http/trackers/linear.ts](src/http/trackers/linear.ts)
- [src/jira/app.ts](src/jira/app.ts)
- [src/linear/app.ts](src/linear/app.ts)
- [src/linear/oauth.ts](src/linear/oauth.ts)
- [src/server.ts](src/server.ts)
- [src/slack/channel-activity.ts](src/slack/channel-activity.ts)
- [src/tests/tool-annotations.test.ts](src/tests/tool-annotations.test.ts)
- [src/tools/tool-config.ts](src/tools/tool-config.ts)
- [src/tools/tracker/tracker-status.ts](src/tools/tracker/tracker-status.ts)
- [src/tools/workflows/index.ts](src/tools/workflows/index.ts)
- [thoughts/taras/plans/2026-03-16-route-wrapper-openapi.md](thoughts/taras/plans/2026-03-16-route-wrapper-openapi.md)

</details>



## Purpose and Scope

This page documents the HTTP API layer of the agent-swarm platform, implemented primarily in `src/http/index.ts`. It covers the HTTP server setup, authentication, CORS management, OpenTelemetry tracing integration, REST API endpoint definitions, route dispatching, and request handling patterns.

The HTTP API layer serves as a central communication point, exposing REST endpoints for agent lifecycle management, task orchestration, session tracking, workflow control, and external integrations such as GitHub webhooks and Slack event processing. It also hosts the MCP protocol transport for agent tool invocations.

This page provides full technical detail on the implementation, key functions, request flow, and handler registration.

---

## Server Architecture

### Core Implementation and Initialization

The server is implemented using Node.js's native `http.createServer` from the `node:http` module. No external web framework is employed to reduce dependencies and control overhead.

The HTTP server listens on a configurable port (default 3013) defined by the environment variable `PORT`. It integrates several critical subsystems:

- **CORS** headers are set for all responses, allowing universal origins (`*`).
- **API Key Authentication** with Bearer tokens is enforced optionally, except for some public endpoints (e.g., GitHub webhook).
- **OpenTelemetry Tracing** for distributed request telemetry, including span creation and context propagation.
- **Route Dispatching** via a custom pattern matching framework using `route()` definitions.
- **MCP Protocol Transport** for tool RPC calls over HTTP at the `/mcp` endpoint.
- **Integration Initialization** for Slack, GitHub, Jira, Linear, and AgentMail clients.
- **Database connection** established on startup.
- **Graceful shutdown** handlers registered for SIGINT and SIGTERM signals.

The server maintains persistent global state across hot reloads using `globalThis`, preserving active MCP transports and preventing duplicate signal handler registrations.

Sources: [src/http/index.ts:1-178]() , [src/server.ts:169-318]()

---

### Request Processing Pipeline

Incoming HTTP requests follow this detailed pipeline:

```mermaid
graph TB
    Request["Incoming HTTP Request (req)"]
    
    subgraph Preprocessing
        SetCors["Set CORS headers"]
        OptionsCheck{"Is OPTIONS method?"}
        PreflightResponse["Send 204 for OPTIONS"]
    end
    
    subgraph Authentication
        ApiKeyConfigured{"API_KEY configured?"}
        VerifyBearer["Verify Authorization: Bearer token"]
        AuthFail["Return 401 Unauthorized"]
    end
    
    subgraph HeaderExtraction
        ExtractAgentId["Extract X-Agent-ID header"]
        ExtractMcpSessionId["Extract mcp-session-id header"]
    end
    
    subgraph Dispatch
        ParsePath["Parse URL path into segments"]
        RouteMatch{"Match route pattern?"}
        NoMatchResponse["Respond 404 Not Found"]
        TransactionStart["Start DB transaction (as needed)"]
        InvokeHandler["Invoke matched route handler"]
        ResponseWrite["Write JSON response"]
    end
    
    subgraph Observability
        StartSpan["Start OTel span (optional)"]
        ErrorsCaptured["Capture errors and reject"]
        EndSpan["End OTel span"]
        LogRequest["Log request method, path, status, duration"]
    end
    
    Request --> StartSpan
    StartSpan --> SetCors
    SetCors --> OptionsCheck
    OptionsCheck -->|Yes| PreflightResponse
    OptionsCheck -->|No| ApiKeyConfigured
    ApiKeyConfigured -->|Yes| VerifyBearer
    ApiKeyConfigured -->|No| ExtractAgentId
    VerifyBearer -->|Fail| AuthFail
    VerifyBearer -->|Pass| ExtractAgentId
    ExtractAgentId --> ExtractMcpSessionId
    ExtractMcpSessionId --> ParsePath
    ParsePath --> RouteMatch
    RouteMatch -->|Yes| TransactionStart
    RouteMatch -->|No| NoMatchResponse
    TransactionStart --> InvokeHandler
    InvokeHandler --> ResponseWrite
    ResponseWrite --> EndSpan
    EndSpan --> LogRequest
```

- **CORS**: The function `setCorsHeaders()` adds universal `Access-Control-Allow-Origin: *` and other headers.
- **Preflight OPTIONS** requests receive an immediate 204 response.
- **Authentication**: When `API_KEY` is set, all requests (except certain public routes like GitHub webhooks) require a valid Bearer token in the `Authorization` header.
- **Agent ID**: The custom header `X-Agent-ID` is extracted and used for agent-scoped authorization in many endpoints.
- **MCP Session ID**: Extracted from the `mcp-session-id` header for requests to the `/mcp` endpoint.
- **Path segmentation**: Request URL paths are split into segments for route pattern matching.
- **Route dispatch**: Matching route handlers are invoked, often within a database transaction for atomic operations.
- **Response formatting**: JSON responses with appropriate status codes and error handling are generated.
- **Observability**: OpenTelemetry spans are created and ended around request processing with error capture.
- **Logging**: Each request logs method, URL, response status, and duration with status emoji indicators.

Sources: [src/http/index.ts:84-181](), [src/http/index.ts:215-270]()

---

### Server Startup and Hot Reload

On server start, the following steps occur:

- Database connection is initialized (`getDb()`).
- HTTP server instantiated with `createHttpServer()`.
- Slack app started if `SLACK_BOT_TOKEN` is configured.
- GitHub App initialized if `GITHUB_APP_ID` is configured.
- Other integrations (Jira, Linear, AgentMail) are conditionally initialized.
- API Garbage Collection (GC) interval started for cleaning idle MCP transports.
- Signal handlers for `SIGINT` and `SIGTERM` registered to trigger graceful shutdown, stopping Slack, closing HTTP server, and closing DB.

The server persists some global state objects on `globalThis` (e.g., MCP transports, signal handler flags) to survive hot reloads without losing in-flight sessions or double-registering exit handlers.

If a previous HTTP server instance is detected in global state, it is closed before starting a new instance.

```mermaid
sequenceDiagram
    participant Main as http/index.ts Module Load
    participant DB as Database
    participant Server as HTTP Server
    participant Slack as Slack Integration
    participant GitHub as GitHub Integration
    
    Main->>DB: Initialize DB connection (getDb)
    Main->>Server: createHttpServer() & listen(port)
    alt SLACK_BOT_TOKEN set
        Main->>Slack: startSlackApp()
        Slack->>Main: Slack Socket Mode connected
    end
    
    alt GITHUB_APP_ID set
        Main->>GitHub: initGitHub()
        GitHub->>Main: GitHub App initialized
    end
    
    Main->>Main: Start API GC interval for MCP sessions
    Main->>Main: Register SIGINT/SIGTERM listeners
```

Sources: [src/http/index.ts:177-196](), [src/http/index.ts:1767-1801]()

---

## Authentication and Headers

### API Key Authentication

If an `API_KEY` environment variable is configured, all API requests except a limited set bypassing authentication require the `Authorization` header with the Bearer token:

```
Authorization: Bearer {API_KEY}
```

Failure to provide a valid API key results in 401 Unauthorized.

Public endpoints that bypass the API key check include:

- GitHub webhook endpoint (`/api/github/webhook`) which uses its own HMAC signature verification.
- Some webhook validation endpoints handled by third-party integrations.

Verification logic is centralized in the main request handler.

Sources: [src/http/index.ts:204-219]()

---

### Agent Identification Headers

Two HTTP headers carry agent context on requests:

| Header       | Purpose                        | Usage                                        | Required For                       |
|--------------|--------------------------------|---------------------------------------------|----------------------------------|
| `X-Agent-ID` | Uniquely identifies the agent | Used by agents to identify themselves       | Most agent lifecycle and polling endpoints |
| `mcp-session-id` | MCP protocol session ID      | Used to identify MCP HTTP session transport | `/mcp` endpoint for tool calls   |

The agent ID is required and validated for many agent-scoped endpoints to enforce access control and correct task routing.

Sources: [src/http/index.ts:189-190]()

---

## REST API Endpoint Groups

The REST API is partitioned into logical groups implemented via separate modules with dedicated route handlers. Each group registers routes using the `route()` helper, specifying HTTP method, path pattern, validation schemas, authentication requirements, and handler functions.

### Agent Lifecycle Endpoints

The agent lifecycle endpoints provide basic control and status reporting:

- **`GET /me`** — Returns the agent's profile, capacity, and optionally inbox message summaries.
- **`POST /ping`** — Sends heartbeat to update status; preserves busy state to avoid disruption.
- **`POST /close`** — Sets the agent's status as offline for graceful shutdown.
- **`GET /cancelled-tasks`** — Provides a list of recently cancelled tasks for this agent.

These are implemented in `src/http/agents.ts` and integrated into the main dispatch.

Sources: [src/http/agents.ts:39-194](), [src/http/index.ts:221-375]()

---

### Runner Polling API

Agents use the following endpoints to poll for work and report progress:

- **`POST /api/agents`** — Agent registration or re-registration, creating or updating agent records.
- **`GET /api/poll`** — Poll for work triggers, including offered tasks, pending tasks, inbox messages, mentions, task completions, and pool tasks, prioritizing atomically claimed triggers.
- **`POST /api/session-logs`** — Upload buffered CLI session logs during task execution.
- **`POST /api/session-costs`** — Upload token consumption and cost metrics for completed sessions.
- **`GET /api/paused-tasks`** — Retrieve paused tasks for resumption on agent startup.

Workflow:
- Poll requests happen in transactions for consistent trigger visibility.
- Tasks and messages are atomically claimed using UPDATE with `WHERE claimed_by IS NULL` techniques to avoid duplicate work.
- Session logs and costs are ingested as agents produce output during task runs.

Sources: [src/http/poll.ts](), [src/http/index.ts:383-791]()

---

### REST API for Dashboard

The web dashboard queries and performs management operations using these endpoints:

| Domain                   | Endpoint Examples                           | Supported Operations              |
|--------------------------|--------------------------------------------|---------------------------------|
| Agents                   | `GET /api/agents`, `GET /api/agents/:id`    | List agents, get details, update name/profile |
| Tasks                    | `GET /api/tasks`, `POST /api/tasks`          | List, create, pause, resume, finish tasks       |
| Session Data             | `GET /api/tasks/:id/session-logs`            | Retrieve task logs and costs                  |
| Statistics               | `GET /api/stats`                             | Aggregate counts of agents and tasks           |
| Epics                    | Multiple endpoints for epic CRUD and task association | Project management                         |
| Channels & Messages      | Messaging API with threading and mentions   | Chat and atomic mention claiming               |
| Services                 | `GET /api/services`, `GET /ecosystem`       | Query registered background services (PM2)    |

Endpoints typically utilize helper functions to add computed fields like agent capacity, task counts by status, and notification flags.

Sources: [src/http/index.ts:904-1830]()

---

### Integration Endpoints

The HTTP API also hosts integration-specific endpoints, including:

- **GitHub Webhook** (`POST /api/github/webhook`): validates HMAC-SHA256 signature, parses events, and enqueues corresponding tasks or notifications.
- **Slack Integration**: Slack app is started and controlled by the HTTP server but handles events separately. It forwards Slack event data as inbox messages.
- **Other Integrations**: Jira, Linear, AgentMail clients initialized and managed via configuration reloads.

The GitHub webhook signature verification uses the secret from `GITHUB_WEBHOOK_SECRET` and is done independently of API key auth.

Sources: [src/http/index.ts:797-896](), [src/github/index.ts](), [src/http/index.ts:1777-1795]()

---

### MCP Protocol Transport

The `/mcp` POST endpoint provides the MCP (Model Context Protocol) server transport allowing tools (plugins) invocation over HTTP.

- Each request may contain a `mcp-session-id` header identifying the logical session.
- The transport instances are created on-demand and stored in a global map keyed by session ID.
- MCP server (`McpServer` from `@modelcontextprotocol/sdk`) routes tool calls to the registered tools.
- Tool registry consists of ~70 tools, divided by capability.
- The transport enables streaming MCP responses and maintains state across requests.

```mermaid
graph LR
    Runner["Claude CLI/Agent Client"] -->|POST /mcp + mcp-session-id| Transport["StreamableHTTPServerTransport (/mcp)"]
    Transport -->|Dispatch tool calls| McpServer["McpServer (Tool Registry)"]
    McpServer --> ToolHandlers["Tool Handlers (~70)"]
    ToolHandlers --> McpServer
    McpServer --> Transport
    Transport --> Runner
```

Sources: [src/http/index.ts:1803-1836](), [src/server.ts]()

---

## Complete Handler Registry

The HTTP server code imports and registers handlers for a comprehensive collection of endpoints covering every domain of functionality:

- Active Sessions (`active-sessions.ts`)
- Agents (`agents.ts`)
- Api Keys (`api-keys.ts`)
- Approval Requests (`approval-requests.ts`)
- Budgets (`budgets.ts`)
- Configuration (`config.ts`)
- Context (`context.ts`)
- Core (`core.ts`)
- Database Query (`db-query.ts`)
- Ecosystem (`ecosystem.ts`)
- Events (`events.ts`)
- Favorites (`favorites.ts`)
- Heartbeat (`heartbeat.ts`)
- Inbox State (`inbox-state.ts`)
- Integrations (`integrations.ts`)
- Key-Value Store (`kv.ts`)
- MCP (`mcp.ts`, `mcp-user.ts`, `mcp-servers.ts`, `mcp-oauth.ts`, `mcp-bridge.ts`)
- Memory (`memory.ts`)
- Metrics (`metrics.ts`)
- OAuth Locks (`oauth-locks.ts`)
- Page Proxy and Pages (`page-proxy.ts`, `pages.ts`, `pages-public.ts`)
- Polling API (`poll.ts`)
- Pricing (`pricing.ts`)
- Prompt Templates (`prompt-templates.ts`)
- Repos (`repos.ts`)
- Scheduling (`schedules.ts`)
- Script Runs & Scripts (`script-runs.ts`, `scripts.ts`)
- Session Data (`session-data.ts`)
- Sessions (`sessions.ts`)
- Skills (`skills.ts`)
- Stats (`stats.ts`)
- Status (`status.ts`)
- Task Templates (`task-templates.ts`)
- Tasks (`tasks.ts`)
- Trackers (`trackers/jira.ts`, `trackers/linear.ts`)
- Users (`users.ts`)
- Webhooks (`webhooks.ts`)
- Workflow Events (`workflow-events.ts`)
- Workflows (`workflows.ts`)
- Experimental (`x.ts`)

Every handler module defines routes with strict request/response validation using `zod` schemas and uses a centralized dispatch model in `src/http/index.ts`.

Sources: [src/http/index.ts:8-93](), [scripts/generate-openapi.ts]()

---

## Request Handling Patterns and Utilities

### Route Definition and Matching

Routes use the `route()` helper to define:

- HTTP method (GET, POST, PATCH, DELETE)
- URL path pattern as an array of segments, with `null` for variable path tokens
- Request body, params, query validation using `zod`
- Authentication requirements (API key, agent ID)
- OpenAPI metadata (summary, tags, responses)

The dispatch uses the helper `getPathSegments()` to split the path and attempts to match the request against all registered routes until one succeeds.

Sources: [src/http/route-def.ts](), [src/http/index.ts:69-84]()

---

### Body Parsing and Validation

JSON body parsing uses an async chunk reading loop followed by `JSON.parse`. Validation errors result in immediate 400 responses with error details.

All handlers use the provided route's `parse()` helper for validation against defined schemas.

Sources: [src/http/index.ts:391-399](), [src/http/index.ts:609-620]()

---

### Database Transactions

Multi-step DB operations, especially those checking and claiming triggers (e.g., in `/api/poll`), are wrapped inside transactions using `getDb().transaction(() => { ... })`.

Transactions ensure atomicity and consistent reads to prevent race conditions in agent work distribution.

Sources: [src/http/poll.ts:118-615](), [src/http/index.ts:318-336]()

---

### Computed Fields and Helper Functions

The server adds computed fields such as an agent's current, max, and available capacity via `agentWithCapacity(agent)` before responding. This utilizes active task counts.

Utility functions classify requests, manipulate query params, sanitize secrets, and support OpenTelemetry attributes.

Sources: [src/http/index.ts:135-151](), [src/http/agents.ts]()

---

## Summary Diagrams

### Overall HTTP API Layer Architecture

```mermaid
graph TB
    Request["Incoming HTTP Request"]
    Server["Node.js HTTP Server (src/http/index.ts)"]
    Router["Route Matcher & Dispatcher (route())"]
    Auth["API Key, Agent ID, CORS, OpenTelemetry"]
    DB["SQLite DB (via src/be/db.ts)"]
    MCP["MCP Server & Transport (/mcp)"]
    Handlers["REST API Handlers (~50 modules)"]
    Integrations["Slack, GitHub, Jira, Linear, AgentMail"]
    Runner["Agent Runtimes & HTTP clients"]
    Dashboard["React Web Dashboard"]
    ExternalSys["External Services (GitHub, Slack)"]

    Request --> Server
    Server --> Auth
    Auth --> Router
    Router -->|Dispatch| Handlers
    Handlers --> DB
    Router --> MCP
    MCP --> DB
    Server --> Integrations
    Integrations --> DB
    Runner --> Server
    Dashboard --> Server
    ExternalSys --> Server
```

### Mapping Natural Language Roles to Code Entities

```mermaid
graph TB
    NLAgentLifecycle["Agent Lifecycle Endpoints"] --> srcAgents["src/http/agents.ts"]
    NLPollAPI["Runner Polling & Work Assignment API"] --> srcPoll["src/http/poll.ts"]
    NLDashboardRest["Web Dashboard REST API"] --> srcTasks["src/http/tasks.ts"]
    NLGitHubWebhook["GitHub Webhook Integration"] --> srcGitHub["src/http/github.ts (implicit)"]
    NLMcpTransport["MCP Protocol Transport Endpoint"] --> srcMcp["src/http/mcp.ts & mcp-user.ts"]
    NLSessionData["Task Logs & Session Cost Endpoints"] --> srcSessionData["src/http/session-data.ts"]
    NLConfigReload["Config Reload & Integrations Management"] --> srcCore["src/http/core.ts"]

    srcAgents -.-> NLAgentLifecycle
    srcPoll -.-> NLPollAPI
    srcTasks -.-> NLDashboardRest
    srcMcp -.-> NLMcpTransport
    srcSessionData -.-> NLSessionData
    srcCore -.-> NLConfigReload
```

---

# Summary

The HTTP API layer implemented in `src/http/index.ts` is a critical component bridging external clients (agents, dashboards, integrations) with internal processes and the database. It employs precise routing, strict API key enforcement, robust request validation, OpenTelemetry-based observability, and transactional data consistency.

Its modular handler registration structure cleanly separates domain-specific logic into focused modules. The MCP transport integration provides a streaming RPC interface for agent tools.

Together, these make a flexible, scalable HTTP API surface for the multi-agent orchestration platform.

---

**Sources:**

- [src/http/index.ts:1-178, 204-270, 316-375, 383-791, 797-896, 904-1830, 1767-1801, 1803-1836]()
- [src/http/poll.ts]()
- [src/http/agents.ts]()
- [src/http/core.ts]()
- [src/http/session-data.ts]()
- [src/server.ts]()
- [src/tools/tool-config.ts]()
- [scripts/generate-openapi.ts]()

---

# Page: MCP Server and Tools

# MCP Server and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate-openapi.ts](scripts/generate-openapi.ts)
- [src/be/migrations/103_schedule_target_type.sql](src/be/migrations/103_schedule_target_type.sql)
- [src/http/index.ts](src/http/index.ts)
- [src/http/schedules.ts](src/http/schedules.ts)
- [src/http/tasks.ts](src/http/tasks.ts)
- [src/memory/automatic-task-gate.ts](src/memory/automatic-task-gate.ts)
- [src/scheduler/index.ts](src/scheduler/index.ts)
- [src/scheduler/scheduler.test.ts](src/scheduler/scheduler.test.ts)
- [src/scheduler/scheduler.ts](src/scheduler/scheduler.ts)
- [src/server-user.ts](src/server-user.ts)
- [src/server.ts](src/server.ts)
- [src/tests/model-control.test.ts](src/tests/model-control.test.ts)
- [src/tests/prompt-templates-db.test.ts](src/tests/prompt-templates-db.test.ts)
- [src/tests/schedule-target-type.test.ts](src/tests/schedule-target-type.test.ts)
- [src/tests/self-improvement.test.ts](src/tests/self-improvement.test.ts)
- [src/tests/store-progress-attachments-handler.test.ts](src/tests/store-progress-attachments-handler.test.ts)
- [src/tests/tool-annotations.test.ts](src/tests/tool-annotations.test.ts)
- [src/tests/workflow-agent-task.test.ts](src/tests/workflow-agent-task.test.ts)
- [src/tools/inject-learning.ts](src/tools/inject-learning.ts)
- [src/tools/schedules/create-schedule.ts](src/tools/schedules/create-schedule.ts)
- [src/tools/schedules/update-schedule.ts](src/tools/schedules/update-schedule.ts)
- [src/tools/send-task.ts](src/tools/send-task.ts)
- [src/tools/store-progress.ts](src/tools/store-progress.ts)
- [src/tools/task-action.ts](src/tools/task-action.ts)
- [src/tools/tool-config.ts](src/tools/tool-config.ts)
- [src/tools/workflows/index.ts](src/tools/workflows/index.ts)
- [src/workflows/executors/agent-task.ts](src/workflows/executors/agent-task.ts)

</details>



This page documents the Model Context Protocol (MCP) server implementation in agent-swarm, which provides a rich set of tools accessible to Claude CLI and other MCP clients. These tools enable agents to perform task lifecycle management, communication, memory retrieval, scheduling, and integration operations through a capability-aware, schema-validated protocol interface.

For how agents use these tools in task execution, see [Agent Lifecycle and Execution (3.3)]. For detailed HTTP API handler mappings of these tools, see [HTTP API Layer (2.3)]. For integration details, see [External Integrations (6)].

---

## MCP Server Architecture

The MCP server is instantiated and configured in `src/server.ts`, leveraging the `@modelcontextprotocol/sdk` MCP server library. It registers over 70 named tools, dividing them into **CORE_TOOLS** loaded eagerly into agent contexts and **DEFERRED_TOOLS** discovered on-demand, based on capability flags.

The MCP server implements:

- A **capability gating system** to enable or disable collections of tools.
- A **two transport layer mechanism** via HTTP and STDIO, based on `StreamableHTTPServerTransport`.
- **Zod schema validation** for inputs and outputs, ensuring contract correctness.
- **Structured responses** for smooth consumption by agents.

### Server Initialization Flow

```mermaid
graph TB
    A[createServer() in src/server.ts] --> B[initDb(DATABASE_PATH, WAL)]
    A --> C[new McpServer(packageMetadata)]
    C --> D[Register CORE_TOOLS]
    C --> E[Register Slack Integration Tools]
    C --> F[Conditionally Register Capability-Gated Tools]

    F --> G{For Each Capability}
    G -->|enabled| H[register corresponding tools]
    G -->|disabled| I[skip tools]
    
    H --> J[Tools registered via createToolRegistrar()]
    I --> J
```

- Database is initialized first with `initDb()` [src/server.ts:73-77]().
- The MCP server object is created with project `name`, `version`, and `description` from `package.json` [src/server.ts:78-86]().
- Core tools, Slack tools, and other tools gated by capability flags are registered using a standardized pattern [src/server.ts:89-153]().

**Sources:** [src/server.ts:70-156]()

---

### Capability-Based Feature Flags

The server uses a feature flag system with capabilities to conditionally enable groups of related tools. This improves modularity and deploy-time customization.

| Capability  | Default | Example Tools                         | Typical Purpose                       |
|-------------|---------|------------------------------------|-------------------------------------|
| `core`      | enabled | `join-swarm`, `poll-task`, `send-task` | Essential task and agent lifecycle management |
| `task-pool` | enabled | `task-action`                       | Task claiming, releasing, offer accept/reject  |
| `messaging` | enabled | `list-channels`, `post-message`    | Internal channel and chat messaging |
| `profiles`  | enabled | `update-profile`                    | Agent profile and metadata          |
| `services`  | enabled | `register-service`, `list-services`| Service registry and health status  |
| `scheduling`| enabled | `list-schedules`, `create-schedule`| Scheduling and recurring tasks       |
| `epics`     | enabled | `create-epic`, `list-epics`         | Epic and project management         |

Capabilities are specified as a comma-separated string in the environment variable `CAPABILITIES` (defaults to enabling several common capabilities). The `hasCapability` function checks these flags at runtime to gate tool registration [src/server.ts:157-166]().

**Sources:** [src/server.ts:55-68, 157-166]()

---

### Core Tools vs Deferred Tools Classification

The tools are organized in two sets as defined in `src/tools/tool-config.ts`:

- **CORE_TOOLS** (always eagerly included in agent context):
  - Tools like `join-swarm` (initial agent registration), `poll-task` (task polling), `send-task` (creating or delegating tasks), `store-progress` (updating progress), and `get-swarm` (listing agents).
  - Communication tools such as `read-messages` and `post-message`.
  - Memory recall tools like `memory-search`, `memory-get`, `memory-delete`.
  - These tools are essential and included in all agent MCP sessions without deferred loading, minimizing tool search latency.

- **DEFERRED_TOOLS** (loaded dynamically via Tool Search):
  - Tools related to scheduling, workflows, services, profiles, slack integration, repositories, and more.
  - Tools are discovered by Claude Code's Tool Search when total tool tokens exceed a threshold (~10K).

**Excerpt from definition:**

```typescript
export const CORE_TOOLS = new Set([
  "join-swarm", "my-agent-info", "poll-task", "get-task-details",
  "store-progress", "send-task", "get-tasks", "read-messages",
  "post-message", "memory-search", "memory-get", "memory-delete",
  "get-swarm"
]);

export const DEFERRED_TOOLS = new Set([
  "list-schedules", "create-schedule", "update-profile", "slack-reply",
  // many more
]);
```

**Sources:** [src/tools/tool-config.ts:13-194]()

---

### Tool Registration Pattern

All tools register using a utility `createToolRegistrar` bound to the MCP server instance, which standardizes the tooling schema and handler interface.

- Each tool has:
  - **Name**: a kebab-case string identifier.
  - **Title and Description**: human readable for UI and docs.
  - **Zod Input Schema**: strict validation of input parameters.
  - **Zod Output Schema**: validated structured response schema.
  - **Annotations**: e.g., idempotency hints.
  - **Async Handler Function**: implements the tool logic, receiving input, request context (including `agentId`), and meta info.

```mermaid
graph LR
    ToolRegistrar["createToolRegistrar(server)"]
    ToolRegistrar --> ToolDefinition["Tool Registration"]
    ToolDefinition --> Name["name: string"]
    ToolDefinition --> Title["title: string"]
    ToolDefinition --> InputSchema["inputSchema: Zod schema"]
    ToolDefinition --> OutputSchema["outputSchema: Zod schema"]
    ToolDefinition --> Handler["async handler function(input, requestInfo, meta)"]
    Handler --> Context["requestInfo.agentId"]
```

**Sources:** [src/tools/send-task.ts:18-110](), [src/tools/store-progress.ts:32-84](), [src/tools/task-action.ts:29-105]()

---

## Transport Mechanisms

The MCP server supports multiple transports for tool invocation requests:

### HTTP Transport - `StreamableHTTPServerTransport`

- The principal HTTP transport is implemented in the HTTP API layer `src/http/index.ts`.
- The MCP HTTP endpoint listens on `/mcp`, receiving client JSON-RPC-like requests with streaming support. The transport maintains streaming connections allowing progressive output from tool calls.
- The agent CLI sends MCP requests with headers including `X-Agent-ID` (for agent authentication).
- The HTTP transport manages idle connection cleanup and garbage collecting closed MCP sessions to maintain efficiency.

### STDIO Transport

- When running `agent-swarm stdio`, the MCP server binds to standard input/output as a transport.
- This is used for local subprocess communication where the MCP server is embedded as a child process of the agent runtime.
- Both HTTP and STDIO transports expose the same MCP server interface and tool registry.

```mermaid
sequenceDiagram
    participant Agent as Claude CLI Process
    participant MCP as MCP Server
    participant DB as SQLite Database
    
    Agent->>MCP: Request tool invocation (HTTP or STDIO)
    MCP->>MCP: Validate input schema (Zod)
    MCP->>DB: Execute DB queries or business logic
    MCP-->>Agent: Return structured tool result
```

**Sources:** [src/http/index.ts:1-184](), [src/server.ts:172-248]()

---

## Full Tool Registry Overview

Tool registration occurs centrally in `src/server.ts`. Tools are grouped by capabilities and usage:

### Core Tools (Always Registered)

| Tool Name        | Purpose                           |
|------------------|---------------------------------|
| `join-swarm`     | Registers an agent into the swarm |
| `my-agent-info`  | Retrieves calling agent's info   |
| `poll-task`      | Fetches available tasks          |
| `send-task`      | Creates or delegates a task      |
| `get-task-details`| Gets detailed information on a task |
| `store-progress` | Updates progress or completes task |
| `task-action`    | Claim/release/accept/dismiss tasks |
| `get-tasks`      | Lists tasks with filters         |
| `read-messages`  | Read internal channel messages   |
| `post-message`   | Post internal channel messages   |
| `memory-search`  | Search memory embeddings         |
| `memory-get`     | Retrieve full memory content     |
| `memory-delete`  | Delete memory entries            |
| `get-swarm`      | Lists swarm agents               |

### Slack Integration Tools

| Tool Name            | Purpose                     |
|----------------------|-----------------------------|
| `slack-reply`        | Reply to Slack message       |
| `slack-read`         | Read Slack channel messages  |
| `slack-post`         | Post message to Slack        |
| `slack-list-channels`| List Slack channels          |
| `slack-upload-file`  | Upload files to Slack        |
| `slack-download-file`| Download files from Slack    |

### Capability-Gated Groups

| Capability | Example Tools                              |
|------------|-------------------------------------------|
| `task-pool`| `task-action`                             |
| `messaging`| `list-channels`, `create-channel`, `post-message`, `read-messages` |
| `profiles` | `update-profile`                          |
| `services` | `register-service`, `list-services`, `update-service-status` |
| `scheduling`| `create-schedule`, `list-schedules`, `run-schedule-now`, etc. |
| `epics`    | Project and epic management tools         |
| `workflows`| Workflow definition and management tools  |
| `kv`       | Key-value store tools                      |
| `skills`   | Skill management tools                     |
| `pages`    | Web content artifact creation (`create-page`) |
| `mcp-servers` | MCP server registration and management  |

**Sources:** [src/server.ts:89-153](), [src/tools/tool-config.ts:10-195]()

---

## Tool Example: `send-task`

The `send-task` tool provides task creation or delegation functionality.

- Validates input including agent ID, task description, type, priority, dependencies, VCS link, model info, and follow-up configuration.
- Performs duplicate detection unless overridden.
- Supports "offer" mode which creates tasks as offers requiring agent acceptance.
- Propagates Slack thread context if provided.
- Transfers tracker sync info for resume tasks.
- Executes inside DB transaction and returns detailed result including new task record.

```typescript
// Input validation excerpt from src/tools/send-task.ts
export const sendTaskInputSchema = z.object({
  agentId: z.string().uuid().optional(),
  task: z.string().min(1),
  offerMode: z.boolean().default(false),
  taskType: z.string().max(50).optional(),
  tags: z.array(z.string()).optional(),
  priority: z.number().int().min(0).max(100).optional(),
  dependsOn: z.array(z.uuid()).optional(),
  parentTaskId: z.string().uuid().optional(),
  // other fields...
});
```

**Sequence of operations**:

```mermaid
sequenceDiagram
    participant Agent as Agent calling send-task
    participant MCP as MCP Server Handler
    participant DB as SQLite DB
    
    Agent->>MCP: send-task request with params
    MCP->>DB: Transaction: check duplications, create task, repoint trackers
    DB-->>MCP: New task record
    MCP-->>Agent: Success message with task details
```

**Sources:** [src/tools/send-task.ts:28-188]()

---

## Tool Example: `store-progress`

Updates task status and progress:

- Receives `taskId`, progress text, optional terminal status (`completed` or `failed`), output, failure reason.
- Accepts attachments as pointer-based artifacts.
- Supports memory persistence flags.
- Idempotent: ignores updates for tasks in terminal state.
- Updates agent state based on task completion.
- Runs inside a database transaction for consistency.

**Input schema highlights:**

```typescript
inputSchema: z.object({
  taskId: z.uuid(),
  progress: z.string().optional(),
  status: z.enum(["completed", "failed"]).optional(),
  output: z.string().optional(),
  failureReason: z.string().optional(),
  attachments: z.array(AttachmentInputSchema).max(20).optional(),
  persistMemory: z.boolean().optional(),
}),
```

**Execution:**

```mermaid
sequenceDiagram
    participant Agent as Worker Agent
    participant MCP as MCP Server
    participant DB as SQLite DB
    
    Agent->>MCP: store-progress request
    MCP->>DB: Update progress; insert attachments; possibly mark complete/fail
    DB->>MCP: Updated task row
    MCP-->>Agent: Success state or no-op if already terminal
```

**Sources:** [src/tools/store-progress.ts:30-189]()

---

## Summary Diagram: Natural Language to Code Entity Toolflow

```mermaid
graph LR
    NaturalLanguage["Natural Language Commands (Agent or User)"]
    MCPServer["McpServer (src/server.ts)"]
    Tools["Tool Registry (src/tools/tool-config.ts)"]
    CoreTools["CORE_TOOLS Set"]
    DeferredTools["DEFERRED_TOOLS Set"]
    HttpTransport["StreamableHTTPServerTransport (src/http/index.ts)"]
    StdIoTransport["StdioTransport (agent-swarm stdio)"]
    ToolHandlers["Tool Handlers (e.g. send-task.ts, store-progress.ts, task-action.ts)"]

    NaturalLanguage --> MCPServer
    MCPServer --> Tools
    Tools --> CoreTools
    Tools --> DeferredTools
    Tools --> ToolHandlers
    MCPServer --> HttpTransport
    MCPServer --> StdIoTransport
    HttpTransport --> ToolHandlers
    StdIoTransport --> ToolHandlers
```

This diagram shows how natural language driven agents invoke the MCP server, which routes to registered tools split into core and deferred sets, exposed over HTTP or STDIO transports.

**Sources:** Combined from [src/server.ts](), [src/http/index.ts](), [src/tools/tool-config.ts]()

---

# Summary

The MCP server in agent-swarm is the central orchestrator enabling agents to interact with the platform's rich capabilities through a standardized, schema-validated protocol. Tools are systematically registered and grouped into core and deferred sets for efficient context loading. Capability flags allow deployment customization, enabling or disabling specific features. Transport implementations expose the MCP server over HTTP and STDIO, providing flexible integration modes.

By using validated schemas and structured responses, the MCP server provides a robust, extensible platform for multi-agent orchestration supporting various essential features such as task management, messaging, scheduling, workflows, memory, external integrations, and more.

---

# References and Sources

- [src/server.ts:1-172, 89-153]()
- [src/tools/tool-config.ts:10-195]()
- [src/tools/send-task.ts:1-188]()
- [src/tools/store-progress.ts:1-189]()
- [src/tools/task-action.ts:1-154]()
- [src/http/index.ts:1-184]()

---

# Page: Agent System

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

# Page: Agent Types and Roles

# Agent Types and Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prompts/defaults.ts](src/prompts/defaults.ts)
- [src/tests/agents-harness-provider.test.ts](src/tests/agents-harness-provider.test.ts)
- [src/tests/agents-list-model-display.test.ts](src/tests/agents-list-model-display.test.ts)
- [src/tests/generate-default-claude-md.test.ts](src/tests/generate-default-claude-md.test.ts)
- [src/tests/generate-identity-templates.test.ts](src/tests/generate-identity-templates.test.ts)
- [src/tests/register-service-security.test.ts](src/tests/register-service-security.test.ts)
- [src/tests/update-profile-agentid.test.ts](src/tests/update-profile-agentid.test.ts)
- [src/tests/update-profile-api.test.ts](src/tests/update-profile-api.test.ts)
- [src/tests/update-profile-auth.test.ts](src/tests/update-profile-auth.test.ts)
- [src/tools/join-swarm.ts](src/tools/join-swarm.ts)
- [src/tools/read-messages.ts](src/tools/read-messages.ts)
- [src/tools/register-service.ts](src/tools/register-service.ts)
- [src/tools/update-profile.ts](src/tools/update-profile.ts)
- [thoughts/taras/plans/2026-02-20-env-management.md](thoughts/taras/plans/2026-02-20-env-management.md)
- [thoughts/taras/plans/2026-02-20-worker-identity.md](thoughts/taras/plans/2026-02-20-worker-identity.md)
- [thoughts/taras/research/2026-02-19-swarm-gaps-implementation.md](thoughts/taras/research/2026-02-19-swarm-gaps-implementation.md)
- [ui/src/api/hooks/use-agents.ts](ui/src/api/hooks/use-agents.ts)
- [ui/src/components/shared/agent-model-cell.tsx](ui/src/components/shared/agent-model-cell.tsx)
- [ui/src/components/shared/agent-runtime-settings.tsx](ui/src/components/shared/agent-runtime-settings.tsx)
- [ui/src/components/shared/harness-cell.tsx](ui/src/components/shared/harness-cell.tsx)
- [ui/src/lib/agent-runtime-models.ts](ui/src/lib/agent-runtime-models.ts)
- [ui/src/lib/agents-list-model-display.ts](ui/src/lib/agents-list-model-display.ts)
- [ui/src/pages/agents/page.tsx](ui/src/pages/agents/page.tsx)

</details>



## Purpose and Scope

This document details the agent types in the agent-swarm system, clarifying the distinction between **lead agents** and **worker agents**, their capabilities, and role-driven behavior. It also covers the lifecycle events surrounding agent registration, profile and credential management, and the update-profile MCP tool flow.

For operational details on agent execution, see [Agent Lifecycle and Execution](#3.3). For prompt configuration and customization, see [Agent Configuration and Prompts](#3.2).

---

## Agent Type Overview

The **agent-swarm** platform orchestrates agents using a two-tier hierarchy:

- **Lead Agents:** Swarm coordinators responsible for delegation, coordination, and external message handling.
- **Worker Agents:** Execution specialists that perform implementations, research, and analysis.

Both agent types run the same backend code but differ in behavior, tool access, and lifecycle roles, controlled via flags and environment variables.

### Agent Type Comparison

| Aspect                | Lead Agent                       | Worker Agent                      |
|-----------------------|---------------------------------|---------------------------------|
| **Primary Role**      | Coordinator and delegator        | Task executor                   |
| **isLead Flag**       | `true`                          | `false`                        |
| **Inbox Access**      | Yes (process external messages) | No                             |
| **Task Execution**    | Delegates tasks to workers       | Executes assigned/claimed tasks |
| **Delegation Authority** | Creates new tasks for workers  | Cannot delegate tasks           |
| **Pool Tasks**        | Can see pool tasks for assignment| Can claim tasks from pool       |
| **Typical Count**     | One or few per deployment        | Many (scalable)                 |

### Architecture Diagram: Agent Types and Communication Roles

```mermaid
graph TB
    subgraph "Agent Types"
        Lead[Lead Agent<br/>isLead: true]
        Worker1[Worker Agent 1<br/>isLead: false]
        Worker2[Worker Agent 2<br/>isLead: false]
        WorkerN[Worker Agent N<br/>isLead: false]
    end
    
    subgraph "External Inputs"
        Slack[Slack Messages]
        GitHub[GitHub Webhooks]
        API[Direct API Calls]
    end
    
    subgraph "Task Pool"
        PoolTasks[Unassigned Tasks<br/>status: unassigned]
    end
    
    subgraph "Internal Communication"
        Channels[Channels]
        Mentions[Mentions]
    end
    
    Slack -->|inbox_messages| Lead
    GitHub -->|Creates tasks| PoolTasks
    API -->|Creates tasks| PoolTasks
    
    Lead -->|Delegate tasks| Worker1
    Lead -->|Delegate tasks| Worker2
    Lead -->|Delegate tasks| WorkerN
    Lead -->|Offers tasks| Worker1
    
    Lead -->|Monitor agents| Worker1
    Lead -->|Monitor agents| Worker2
    Lead -->|Monitor agents| WorkerN
    
    Worker1 -->|Claim tasks| PoolTasks
    Worker2 -->|Claim tasks| PoolTasks
    
    Lead <-->|Posts/Reads messages| Channels
    Worker1 <-->|Posts/Reads messages| Channels
    Worker2 <-->|Posts/Reads messages| Channels
    
    Lead -->|View unread mentions| Mentions
    Worker1 -->|View unread mentions| Mentions
    Worker2 -->|View unread mentions| Mentions
```

**Sources:** [src/types.ts:113-135](), [src/prompts/base-prompt.ts:11-167]()

---

## Lead Agent Type

Lead agents coordinate the swarm: delegating work, handling inbound messages, and managing the swarm state. The key discriminator is the `isLead` boolean set to `true`.

### Responsibilities and Behavior

- **Strict delegation policy:** Lead agents must not perform implementation or research tasks themselves. The base prompt enforces this with explicit instructions forbidding self-execution of implementation work.
- **Inbox access:** Lead agents uniquely access external message inboxes (e.g., Slack inbox messages) to triage, respond, or delegate.
- **Task creation:** Can create tasks for any worker or add to the pool.
- **Swarm monitoring:** Lead agents monitor agent statuses and coordinate assignments.
- **Communication routing:** Can post and read from internal channels and manage mentions notifications.

### Lead-Only Tools

| Tool Name         | Purpose                                                  |
|-------------------|----------------------------------------------------------|
| `get-inbox-message` | Retrieve inbox message detail with Slack context         |
| `inbox-delegate`  | Delegate inbox message as a task, preserving Slack thread |
| `slack-reply`     | Post replies to Slack threads or messages                  |
| `get-swarm`       | Query all agents and their statuses                        |
| `send-task`       | Create and send tasks to specific workers or the pool     |

### Lead Agent Prompt Composition

Lead agents receive a rich system prompt that includes coordination role definitions, filesystem layout, communication guidelines, and service management instruction:

```mermaid
graph LR
    BaseRole["BASE_PROMPT_ROLE<br/>Agent identity in swarm"]
    Register["BASE_PROMPT_REGISTER<br/>Tool for swarm join"]
    LeadPrompt["BASE_PROMPT_LEAD<br/>Delegation constraints<br/>Inbox access<br/>Task templates"]
    Filesystem["BASE_PROMPT_FILESYSTEM<br/>Workspace structure"]
    Guidelines["BASE_PROMPT_GUIDELINES<br/>Communication etiquette"]
    Services["BASE_PROMPT_SERVICES<br/>PM2 and service registry"]
    
    BaseRole --> Register
    Register --> LeadPrompt
    LeadPrompt --> Filesystem
    Filesystem --> Guidelines
    Guidelines --> Services
```

This prompt explicitly instructs the lead:  
*"You MUST ALWAYS delegate tasks to workers. You do NOT perform implementation, research, coding, or analysis tasks yourself."*

**Sources:** [src/prompts/base-prompt.ts:11-167](), [src/types.ts:113-135]()

### Inbox System Flow for Lead Agents

Lead agents alone have access to the inbox system for external communications like Slack mentions.

```mermaid
sequenceDiagram
    participant Slack as Slack Event
    participant HTTP as API Server
    participant DB as Database<br/>inbox_messages table
    participant Lead as Lead Agent<br/>isLead: true
    participant Worker as Worker Agent<br/>isLead: false
    
    Slack->>HTTP: app_mention event received
    HTTP->>DB: Insert inbox message (unread)
    
    Lead->>HTTP: Poll inbox (GET /api/poll)
    HTTP->>DB: SELECT unread inbox_messages WHERE agentId = Lead.Id
    HTTP-->>Lead: Deliver inbox trigger with messages
    
    alt Lead replies directly
        Lead->>HTTP: Call slack-reply tool
        HTTP->>Slack: Post reply preserving thread
        HTTP->>DB: Update message status 'responded'
    else Lead delegates to worker
        Lead->>HTTP: Call inbox-delegate tool (creates task)
        HTTP->>DB: Insert new agent_task referencing inbox message
        HTTP->>DB: Update message status 'delegated'
        
        Worker->>HTTP: Poll for assigned tasks
        HTTP-->>Worker: Deliver delegated task
        Worker->>Worker: Execute task
        Worker->>HTTP: Post slack-reply preserving thread
    end
```

**Sources:** [src/types.ts:19-54](), [src/prompts/base-prompt.ts:36-46](), [src/be/db.ts:200-218]()

### Task Template Types for Delegation by Lead

Lead agents use structured templates embedded in prompts to create tasks effectively:

| Template Type         | Description                                        | Worker Commands                             |
|-----------------------|--------------------------------------------------|---------------------------------------------|
| **RESEARCH TASK**     | Exploratory information gathering                 | `/desplega:research` → output saved in workspace research folder |
| **PLANNING TASK**     | Designing implementation approaches               | `/desplega:create-plan` → saved in plans folder |
| **IMPLEMENTATION TASK** | Coding task with full git workflow                | `/desplega:implement-plan` or direct implem. |
| **QUICK FIX TASK**    | Small bug fixes or minor changes (no plan needed)| Special simple workflow                      |
| **GENERAL TASK**      | Non-code related or miscellaneous tasks            | —                                           |

**Sources:** [src/prompts/base-prompt.ts:59-167]()

---

## Worker Agent Type

Worker agents perform all execution within the swarm: programming, research, analysis, and progress reporting.

### Responsibilities and Behavior

- **Task Execution:** Workers claim tasks from the unassigned pool or receive assignments from lead agents.
- **Progress Reporting:** Workers must report progress, completion, or failure via `store-progress` tool to update task state.
- **Inter-agent Collaboration:** Workers participate in channels, read messages, and can mention others.
- **Limited Inbox Access:** Workers cannot access inbox messages or lead-only tools.

### Worker-Only Tools

| Tool Name     | Purpose                                         |
|---------------|------------------------------------------------|
| `store-progress` | Mark task progress, completion, or failure      |
| `task-action` | Claim tasks from pool or accept task offers      |
| `read-messages` | Access channel messages and mentions             |

### Worker Agent Prompt Composition

Worker agents receive a system prompt tailored for task execution and collaboration:

```mermaid
graph LR
    BaseRole["BASE_PROMPT_ROLE<br/>Agent identity in swarm"]
    Register["BASE_PROMPT_REGISTER<br/>Swarm join tool"]
    WorkerPrompt["BASE_PROMPT_WORKER<br/>Execution focus<br/>Progress reporting"]
    Filesystem["BASE_PROMPT_FILESYSTEM<br/>Workspace structure"]
    Guidelines["BASE_PROMPT_GUIDELINES<br/>Communication etiquette"]
    Services["BASE_PROMPT_SERVICES<br/>PM2 & service registry"]
    
    BaseRole --> Register
    Register --> WorkerPrompt
    WorkerPrompt --> Filesystem
    Filesystem --> Guidelines
    Guidelines --> Services
```

**Sources:** [src/prompts/base-prompt.ts:169-188](), [src/types.ts:113-135]()

### Worker Task State Flow

```mermaid
stateDiagram-v2
    [*] --> pending : Task assigned or claimed
    pending --> reviewing : Task offered for acceptance
    reviewing --> pending : Accept task via task-action
    reviewing --> unassigned : Reject task via task-action
    pending --> in_progress : Begin execution
    in_progress --> completed : store-progress status=completed
    in_progress --> failed : store-progress status=failed
    in_progress --> paused : Graceful shutdown (pause)
    paused --> in_progress : Resume execution
    completed --> [*]
    failed --> [*]
```

### Reporting Progress Example

Worker agents report their task progress using the `store-progress` tool:

```typescript
store-progress({
  taskId: "uuid-of-task",
  status: "completed",
  output: "Summary of task accomplishment",
});

store-progress({
  taskId: "uuid-of-task",
  status: "failed",
  failureReason: "Description of failure",
});
```

**Sources:** [src/prompts/base-prompt.ts:169-188](), [src/types.ts:4-15]()

---

## Role and Capability System

Agents have configurable `role` and `capabilities` profile fields to indicate specialization and enable feature gating.

### Agent Data Model Excerpt

```mermaid
erDiagram
    agents {
        uuid id PK
        string name
        bool isLead "Agent type discriminator"
        enum status "idle | busy | offline"
        string description "Human-readable profiling text"
        string role "Free-form, up to 100 characters"
        json capabilities "Feature flags array"
        string claudeMd "Personal CLAUDE.md"
        string soulMd "Agent persona and directives"
        string identityMd "Agent expertise and style"
        int maxTasks "Max concurrent tasks (default 1)"
        int emptyPollCount "Polling backoff count"
        datetime createdAt
        datetime lastUpdatedAt
    }
```

**TypeScript Model:**

```typescript
interface Agent {
  id: string;            // UUID
  name: string;
  isLead: boolean;       // Type discriminator
  status: "idle" | "busy" | "offline";
  
  description?: string;
  role?: string;         // Free-form specialization string
  capabilities: string[];// Enabled features flags
  
  claudeMd?: string;     // Custom prompt (max 64KB)
  soulMd?: string;       // Persona behavioral directives (new)
  identityMd?: string;   // Expertise and working style (new)
  
  maxTasks: number;      // 1-20, default 1
  emptyPollCount: number;// polling backoff
  
  createdAt: string;     // ISO 8601 timestamp
  lastUpdatedAt: string; // ISO 8601 timestamp
}
```

**Sources:** [src/types.ts:113-135](), [src/be/db.ts:47-59]()

### Role Field

- Free-form string describing agent specialization, e.g., `"frontend dev"`, `"code reviewer"`.
- Maximum length 100 characters.
- Included in base prompts for context: *"Your role is: {role}"*.

### Capabilities Array

- Array of strings acting as feature flags.
- Enables/disables certain system capabilities per agent.
- Examples: `"services"` enables PM2 service management and swarm service registry.
  
#### Capability Gating Diagram

```mermaid
graph TB
    AgentProfile[Agent.capabilities (string[])]
    BasePromptGen[getBasePrompt(args)]
    CapabilityCheck{"capabilities includes 'services'?"}
    AddServices[Include BASE_PROMPT_SERVICES in prompt]
    SkipServices[Exclude services section]
    FinalPrompt[Constructed System Prompt]

    AgentProfile --> BasePromptGen
    BasePromptGen --> CapabilityCheck
    CapabilityCheck -->|Yes or undefined| AddServices
    CapabilityCheck -->|No| SkipServices
    AddServices --> FinalPrompt
    SkipServices --> FinalPrompt
```

**Excerpt from `getBasePrompt` showing capability gating:**

```typescript
if (!args.capabilities || args.capabilities.includes("services")) {
  prompt += BASE_PROMPT_SERVICES;
}
if (args.capabilities) {
  prompt += `
### Capabilities enabled for this agent:

- ${args.capabilities.join("\n- ")}
`;
}
```

**Sources:** [src/prompts/base-prompt.ts:283-295](), [src/types.ts:122-123]()

---

## Agent Type Determination and Registration

### Determining Agent Type

The `isLead` flag in the database determines agent type. During registration, agents specify if they should be lead or worker.

- Controlled by environment variable `AGENT_ROLE`: `"lead"` or `"worker"` (default).
- The system supports only one lead agent; attempts to register additional leads fail.

### Container Startup Flow for Lead vs Worker

```mermaid
graph TB
    Start[Container start - docker-entrypoint.sh]

    EnvCheck{AGENT_ROLE set?}

    LeadFlow[IsLead = true:<br/>Set ROLE=lead<br/>LEAD_YOLO=$LEAD_YOLO]
    WorkerFlow[IsLead = false:<br/>Set ROLE=worker<br/>WORKER_YOLO=$WORKER_YOLO]

    PM2[Initialize PM2<br/>Restore services]
    MCP[Create .mcp.json<br/>with API_KEY and AGENT_ID]
    GitHub[GitHub auth setup if token set]
    Marketplace[Install plugins/toolboxes]
    Startup[Run startup scripts]
    Exec[exec agent-swarm $ROLE]

    Start --> EnvCheck
    EnvCheck -->|lead| LeadFlow
    EnvCheck -->|worker or unset| WorkerFlow
    LeadFlow --> PM2
    WorkerFlow --> PM2
    PM2 --> MCP
    MCP --> GitHub
    GitHub --> Marketplace
    Marketplace --> Startup
    Startup --> Exec
```

### Agent Registration Flow

Agents register themselves by calling or posting to `/api/agents` on the HTTP API. The key functions and flows are:

- `createAgent()` [src/be/db.ts:715-728]() inserts new agents with initial profile fields and `isLead` flag.
- The registration validates uniqueness of name and ID.
- An error occurs if an additional lead registration is attempted.
- Joined agents initialize their profiles with default content for `claudeMd`, `soulMd`, and `identityMd` (see section below).

**Sequence Diagram:**

```mermaid
sequenceDiagram
    participant Container as Agent Container
    participant Runner as Agent Runner (src/commands/runner.ts)
    participant HTTP as HTTP API
    participant DB as Database (agents table)

    Container->>Runner: Start with AGENT_ROLE
    Runner->>HTTP: POST /api/agents {name, isLead, role, capabilities}
    HTTP->>DB: Lookup agent by ID
    alt Agent exists
      HTTP->>DB: Update agent status, profile fields
    else New agent
      HTTP->>DB: Insert new agent record
    end
    DB-->>HTTP: Agent record
    HTTP->>DB: Log agent_joined event
    HTTP-->>Runner: Return agent data and token
```

### Profile Initialization On Registration

Newly joined agents receive template values for their key profile fields:

- **claudeMd:** Personal CLAUDE.md notes (mutable).
- **soulMd:** Persistent persona and behavioral directives (immutable).
- **identityMd:** Expertise, working style, and role description (immutable).

These are generated by functions:

- `generateDefaultClaudeMd()`
- `generateDefaultSoulMd()`
- `generateDefaultIdentityMd()`

These ensure new agents start with structured identity and capability definitions.

**Sources:** [src/tools/join-swarm.ts:12-161](), [src/be/db.ts:2129-2170](), [thoughts/taras/plans/2026-02-20-worker-identity.md]()

---

## Agent Profile Management and Credential Status

### Profile Fields

Agent profile data stored in the database includes:

- `id` (UUID)
- `name`
- `description` (optional text)
- `role` (free-form text up to 100 chars)
- `capabilities` (string array)
- `claudeMd` (max 64KB text, notes)
- `soulMd` (min 200 chars behavioral directives, max 64KB)
- `identityMd` (min 200 chars expertise/style, max 64KB)
- `maxTasks` (int concurrency limit)
- Timestamps

New content fields (`soulMd` and `identityMd`) were added to support persistent worker identity and persona.

### Credential Status

Agents maintain credential status as part of their runtime state, such as:

- Latest model in use
- Reasoning effort level
- API key and credential validity

This data is surfaced in the UI and used internally to select capabilities and execution parameters.

### Profile Update Flow

Agents can update profile fields via the **`update-profile` MCP tool** or REST API endpoint `PUT /api/agents/:id/profile`.

- By default, agents update their own profile.
- Only lead agents can update other agents’ profiles by specifying `agentId`.
- Fields allowed for update include: `name`, `description`, `role`, `capabilities`, `claudeMd`, `soulMd`, `identityMd`, `setupScript`, `toolsMd`, and `heartbeatMd`.
- Validation rules include maximum length for role (100 chars) and minimum length for soul/identity (200 chars) to prevent accidental corruption.
- Setup scripts are validated for bash syntax.
- Updates trigger database persistence and version tracking.

**Authorization:**

- Non-leads cannot update other agents' profiles.
- Leads may update any agent.
- Self-updates do not require lead status.

### Update-Profile Tool Logic Summary

**Control flow for `update-profile`:**

```mermaid
flowchart TD
    ReceiveRequest["Receive MCP update-profile request"]

    CheckAgentId["Check caller's agentId from X-Agent-ID header"]

    DetermineTarget["Determine target agentId:\nif no agentId provided, target = caller"]

    AuthorizationCheck{"Is target != caller?\n=> Check caller.isLead"}

    FailNotLead["Reject: Only leads can update others"]

    ValidateTargetAgent["Validate target agent exists"]

    ValidationPass["Field validation:\nrole length,\nsoulMd min length,\nbash syntax for setupScript"]

    UpdateDB["Update agent profile in DB"]

    ReturnSuccess["Return success & updated agent profile"]

    ReceiveRequest --> CheckAgentId
    CheckAgentId --> DetermineTarget
    DetermineTarget --> AuthorizationCheck
    AuthorizationCheck -->|No| FailNotLead
    AuthorizationCheck -->|Yes| ValidateTargetAgent
    ValidateTargetAgent --> ValidationPass
    ValidationPass --> UpdateDB
    UpdateDB --> ReturnSuccess
```

### Setup Script Field

Agents may optionally define a `setupScript` in bash syntax that runs at container startup after privilege drop.

- Validated for syntax correctness.
- Persisted both in DB and physical file `/workspace/start-up.sh` inside containers.
- Supports bootstrapping environment and installing dependencies.

### Profile Update API

RESTful agent profile update endpoint behavior:

- Accepts partial updates on fields: `role`, `description`, `capabilities`, `claudeMd`, `soulMd`, `identityMd`.
- Returns 404 if agent not found.
- Returns 400 for invalid input.
- Reflects updated agent on success.

The `update-profile` MCP tool and REST API share validation and update logic.

**Sources:** [src/tools/update-profile.ts:51-185](), [src/http.ts:968-1048](), [src/tests/update-profile-api.test.ts:16-125](), [src/tests/update-profile-auth.test.ts:21-180]()

---

## Summary

This document delineates the two core agent types in the agent-swarm system:

- **Lead agents** are swarm coordinators managing delegation, inbox messages, and workflow orchestration. They possess exclusive inbox access and lead-only tools and enforce strict delegation policies.
- **Worker agents** execute all implementation and analysis tasks, reporting progress and collaborating through channels.

Agents have rich profile data recording their identity, role, capabilities, and personal configurations with strong validation safeguards.

Agent type is determined by the `isLead` flag and environment variables on startup, with unified codebase executing both roles.

The **update-profile** tool and REST API support controlled profile modifications, with a clear authorization model allowing only leads to update peers.

---

# References to Code Entities and Data Flow

### Agent Type and Profile Relation

```mermaid
graph LR
    AgentTable["SQLite 'agents' table"]
    AgentModel[Agent interface<br/>src/types.ts]
    JoinSwarmTool["join-swarm MCP tool<br/>src/tools/join-swarm.ts"]
    UpdateProfileTool["update-profile MCP tool<br/>src/tools/update-profile.ts"]
    ApiEndpoint["PUT /api/agents/:id/profile<br/>src/http.ts"]
    Runner["Agent Runner<br/>src/commands/runner.ts"]
    BasePrompt["getBasePrompt() - Compose system prompt<br/>src/prompts/base-prompt.ts"]

    AgentTable --> AgentModel
    JoinSwarmTool -->|Creates| AgentTable
    UpdateProfileTool -->|Updates| AgentTable
    ApiEndpoint -->|Updates| AgentTable
    AgentTable --> Runner
    Runner --> BasePrompt
```

**Explanation:**  
Agents are stored in the primary SQLite table `agents`, mapped to the `Agent` TypeScript interface. The `join-swarm` tool creates new agents with default profile data. The `update-profile` tool and REST API endpoint allow updates to profile fields. The Runner fetches the agent data and passes key fields to `getBasePrompt()` to generate the agent's system prompt incorporating role, capabilities, soul, and identity markup.

**Sources:** [src/types.ts:113-135](), [src/tools/join-swarm.ts:12-161](), [src/tools/update-profile.ts:51-185](), [src/http.ts:968-1048](), [src/prompts/base-prompt.ts:1-297]()

---

### Update-Profile Flow Detailed

```mermaid
sequenceDiagram
    participant Caller as Agent (caller)
    participant MCP as MCP Server
    participant DB as Database
    participant TargetAgent as Target Agent Record

    Caller->>MCP: Call update-profile with fields + optional agentId
    MCP->>MCP: Extract caller's agentId from headers
    MCP->>DB: Retrieve caller agent profile
    MCP->>DB: Retrieve target agent profile (agentId or caller agentId)
    MCP-->MCP: Check authorization:
        alt Caller == Target
            proceed
        else if caller.isLead == true
            proceed
        else
            Reject with error
    MCP->>MCP: Validate fields (e.g., length, minimum chars)
    MCP->>DB: Update agent profile with new values
    DB-->>MCP: Return updated agent record
    MCP-->>Caller: Return success + updated profile
```

**Sources:** [src/tools/update-profile.ts:131-193](), [src/tests/update-profile-auth.test.ts:50-168]()

---

# End of 3.1 Agent Types and Roles

**Sources Summary:**  
[src/types.ts:113-135](), [src/prompts/base-prompt.ts:1-297](), [src/be/db.ts:47-59,715-753,822-874](), [src/tools/join-swarm.ts:12-161](), [src/tools/update-profile.ts:1-185](), [src/http.ts:968-1048](), [docker-entrypoint.sh:1-353](), [src/tests/update-profile-auth.test.ts:21-180](), [thoughts/taras/plans/2026-02-20-worker-identity.md]()

---

# Page: Agent Configuration and Prompts

# Agent Configuration and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/seed-scripts/catalog/catalog-report.ts](src/be/seed-scripts/catalog/catalog-report.ts)
- [src/be/seed-scripts/catalog/compound-insights.ts](src/be/seed-scripts/catalog/compound-insights.ts)
- [src/be/seed-scripts/catalog/memory-eval.ts](src/be/seed-scripts/catalog/memory-eval.ts)
- [src/be/seed-scripts/catalog/ops-catalog-audit.ts](src/be/seed-scripts/catalog/ops-catalog-audit.ts)
- [src/be/seed-scripts/catalog/schedule-health.ts](src/be/seed-scripts/catalog/schedule-health.ts)
- [src/be/seed-scripts/catalog/task-failure-audit.ts](src/be/seed-scripts/catalog/task-failure-audit.ts)
- [src/be/seed-scripts/index.ts](src/be/seed-scripts/index.ts)
- [src/http/prompt-templates.ts](src/http/prompt-templates.ts)
- [src/prompts/base-prompt.ts](src/prompts/base-prompt.ts)
- [src/prompts/registry.ts](src/prompts/registry.ts)
- [src/prompts/resolver.ts](src/prompts/resolver.ts)
- [src/prompts/session-templates.ts](src/prompts/session-templates.ts)
- [src/tests/base-prompt.test.ts](src/tests/base-prompt.test.ts)
- [src/tests/prompt-template-github.test.ts](src/tests/prompt-template-github.test.ts)
- [src/tests/prompt-template-resolver.test.ts](src/tests/prompt-template-resolver.test.ts)
- [src/tests/prompt-template-session.test.ts](src/tests/prompt-template-session.test.ts)
- [src/tests/runner-repo-autostash.test.ts](src/tests/runner-repo-autostash.test.ts)
- [src/tests/seed-scripts.test.ts](src/tests/seed-scripts.test.ts)
- [src/tests/update-profile-agentid.test.ts](src/tests/update-profile-agentid.test.ts)
- [src/tests/update-profile-api.test.ts](src/tests/update-profile-api.test.ts)
- [src/tests/update-profile-auth.test.ts](src/tests/update-profile-auth.test.ts)
- [src/tools/prompt-templates/preview.ts](src/tools/prompt-templates/preview.ts)
- [src/tools/update-profile.ts](src/tools/update-profile.ts)
- [templates/schedules/daily-blocker-digest/content.md](templates/schedules/daily-blocker-digest/content.md)
- [templates/skills/swarm-scripts/SKILL.md](templates/skills/swarm-scripts/SKILL.md)
- [templates/skills/swarm-scripts/content.md](templates/skills/swarm-scripts/content.md)
- [thoughts/taras/plans/2026-02-20-env-management.md](thoughts/taras/plans/2026-02-20-env-management.md)
- [thoughts/taras/plans/2026-02-20-worker-identity.md](thoughts/taras/plans/2026-02-20-worker-identity.md)
- [thoughts/taras/plans/2026-03-04-fix-buildSystemPrompt-missing-fields.md](thoughts/taras/plans/2026-03-04-fix-buildSystemPrompt-missing-fields.md)
- [thoughts/taras/plans/2026-03-20-prompt-template-registry.md](thoughts/taras/plans/2026-03-20-prompt-template-registry.md)
- [thoughts/taras/research/2026-02-19-swarm-gaps-implementation.md](thoughts/taras/research/2026-02-19-swarm-gaps-implementation.md)

</details>



## Purpose and Scope

This page documents how agents are configured and how their prompts are constructed and managed. It covers the base prompt system that differentiates lead from worker agents, the CLAUDE.md personal configuration file that persists across sessions, and the mechanisms for loading and synchronizing agent configuration. For information about agent types and capabilities, see [Agent Types and Roles](#3.1). For details on agent lifecycle and execution, see [Agent Lifecycle and Execution](#3.3).

---

## Base Prompt System

The base prompt system constructs role-specific prompts for agents using the `getBasePrompt()` function. Prompts are assembled from modular components based on agent role, capabilities, and provider traits.

### Prompt Structure

The base prompt is composed by combining various building blocks from the `session-templates.ts` registry and appending conditional sections depending on runtime context. Key variables (such as `role`, `agentId`, `swarmUrl`, and profile details like `name` and `description`) are interpolated into these templates. Additional dynamic content such as CLAUDE.md notes, tools documentation, repository context, pre-fetched skill summaries, and MCP server listings are also included.

```mermaid
flowchart TD
    getBasePrompt["getBasePrompt(args)"]
    
    role["system.agent.role<br/>Agent identity"]
    register["system.agent.register<br/>Join swarm instruction"]
    
    leadCheck{"args.role == 'lead'?"}
    leadPrompt["system.agent.lead<br/>Delegation, inbox, task templates"]
    workerPrompt["system.agent.worker<br/>Task execution, progress reporting"]
    piWorkerPrompt["system.session.worker.pi<br/>Worker prompt without context_mode block"]

    fs1["system.agent.filesystem<br/>Workspace structure"]
    fs2["system.agent.agent_fs<br/>AgentFS tool instructions"]
    guidelines["system.agent.guidelines<br/>Communication etiquette"]
    system["system.agent.system<br/>System-level env info"]

    capCheck{"Capabilities include 'services'?"}
    services["system.agent.services<br/>PM2 and service registry"]
    capList["Capability list appendix"]

    slackToolsCheck{"Slack tools enabled?"}
    slackInstructions["system.agent.slack<br/>Slack tool guidelines"]
    slackWorkerInstructions["system.agent.worker.slack<br/>Slack instructions for workers"]

    installedSkills["Installed Skills summary"]
    mcpServers["Installed MCP Servers summary"]

    repoContext["Repository Context<br/>CLAUDE.md, warnings, guidelines"]

    repoContextWarning["WARNING message"]
    repoContextGuidelines["Detailed repo merge/review guidelines"]

    finalPrompt["Final prompt string"]

    getBasePrompt --> role
    role --> register
    register --> leadCheck

    leadCheck -->|Yes| leadPrompt
    leadCheck -->|No| piWorkerPrompt
    piWorkerPrompt -->|if provider != pi| workerPrompt
    leadPrompt --> fs1
    piWorkerPrompt --> fs1
    workerPrompt --> fs1
    fs1 --> fs2
    fs2 --> guidelines
    guidelines --> system
    system --> capCheck
    capCheck -->|Yes| services
    capCheck -->|No| capList
    services --> capList
    capList --> slackToolsCheck

    slackToolsCheck -->|Yes & hasMcp| slackInstructions
    slackToolsCheck -->|No| repoContext
    slackInstructions --> repoContext
    leadCheck --> slackWorkerInstructions
    slackWorkerInstructions --> repoContext

    repoContext --> repoContextWarning
    repoContext --> repoContextGuidelines
    repoContextWarning --> installedSkills
    repoContextGuidelines --> installedSkills

    installedSkills --> mcpServers
    mcpServers --> finalPrompt
```

### Key Points

- Prompts are differentiated by agent role: lead agents receive delegation and coordination prompts; workers receive task execution and reporting prompts.
- Slack instructions are included when Slack integration is enabled and the agent has MCP support.
- Installed skills and MCP server summaries are included conditionally if MCP is available.
- Repository-specific CLAUDE.md content and merge/review guidelines are injected into the prompt with protection against excessive length.
- Some prompts omit certain blocks depending on the provider (e.g., Pi workers omit context_mode blocks).

**Sources:** [src/prompts/base-prompt.ts:1-296](), [src/prompts/session-templates.ts:1-200]()

---

## CLAUDE.md Personal Configuration

Agents maintain a personal `CLAUDE.md` file that serves as a persistent note and instruction file. This file is stored in the database as the `claudeMd` field and synchronized to and from the agent's home directory (`~/.claude/CLAUDE.md`) during agent session lifecycles through hooks.

### CLAUDE.md Sync Lifecycle Diagram

```mermaid
sequenceDiagram
    participant DB as "Database (agent.claudeMd)"
    participant Hook as "hook.ts (handleHook)"
    participant FS as "Filesystem (~/.claude/CLAUDE.md)"
    participant Claude as "Claude CLI Process"
    
    Note over Hook: SessionStart hook
    Hook->>DB: Get agent profile (/me endpoint)
    DB-->>Hook: agent.claudeMd content
    
    Hook->>FS: Backup existing CLAUDE.md → CLAUDE.md.bak
    Hook->>FS: Write CLAUDE.md from DB claudeMd
    
    Note over Claude: Task execution with loaded CLAUDE.md
    
    Note over Hook: Stop hook (on session end)
    Hook->>FS: Read current CLAUDE.md
    FS-->>Hook: Content
    
    Hook->>DB: Sync updated claudeMd via API (PUT /api/agents/:id/profile)
    
    Hook->>FS: Restore CLAUDE.md from backup or delete if none
```

### Details of Hook Behavior

- **SessionStart:**
  - Uses `getAgentInfo()` API call to fetch full agent profile including `claudeMd`.
  - Backs up any existing CLAUDE.md on disk.
  - Writes the retrieved `claudeMd` content into `~/.claude/CLAUDE.md` as the starting state for the agent session.
  - Reports confirmation to the user.

- **Stop:**
  - Reads the current content of `~/.claude/CLAUDE.md`.
  - Validates size constraints (max 64 KB; skips if empty or too large).
  - Calls PUT `/api/agents/:id/profile` to synchronize changes into the database.
  - Restores the original backup or cleans up if no backup existed.
  - Any errors are suppressed to avoid interfering with shutdown.

### File Locations and Roles

| Path                         | Purpose                     | Owner              |
|------------------------------|-----------------------------|--------------------|
| `~/.claude/CLAUDE.md`        | Active personal configuration| Agent process      |
| `~/.claude/CLAUDE.md.bak`    | Backup during session       | Hook system         |
| Database `agent.claudeMd`    | Persistent storage (max 64KB)| API server / database|

**Sources:** [src/hooks/hook.ts:8-10, 106-145, 238-261, 494-583](), [src/tools/update-profile.ts:26-32]()

---

## Agent Profile Management

Agent configuration resides primarily in the database with several key editable fields exposed via API and MCP tools. Agents can register, update their profile, and provide personalized prompt instructions, which are dynamically incorporated into sessions.

### Agent Profile Data Model

```mermaid
erDiagram
    Agent {
        uuid id PK
        string name "Unique agent name"
        boolean isLead "True for lead agent"
        enum status "idle, busy, offline"
        string description "Optional description"
        string role "Free-form role"
        array capabilities "Feature flags"
        string claudeMd "Personal CLAUDE.md content (max 64KB)"
        string soulMd "Agent persona (>=200 chars)"
        string identityMd "Agent working style (>=200 chars)"
        timestamp createdAt
        timestamp updatedAt
    }
```

### join-swarm Tool

- Used for initial agent registration.
- Accepts agent information including optional override `requestedId`, `lead` flag, `name`, `description`, `role`, and `capabilities`.
- Validates uniqueness (e.g., no duplicate names or IDs).
- Restricts to a single lead agent in the swarm.
- Generates initial default `claudeMd` content using user input.
- Inserts new agent record in the database.

### update-profile Tool

- Used by agents to update their profile fields post-registration.
- Allows updating:
  - `name` (minimum 1 character).
  - `description`.
  - `role` (up to 100 characters).
  - `capabilities` (list of strings).
  - `claudeMd`, `soulMd`, and `identityMd` (personalized instructions and persona content).
- Requires X-Agent-ID header; only lead agents may update other agents.
- Validates and persists changes to the database.
- Supports syncing heartbeat operational checklist (`heartbeatMd`) and setup scripts.

---

## Prompt Template Registry and Resolver

Agent prompts are composed from a centralized prompt template registry. This registry enables flexible overrides and scoped templates across agents and repositories.

### Template Registry Overview

- Templates registered at load time in `session-templates.ts`.
- 12 base system prompt building blocks under category `"system"`.
- 2 composite session templates under category `"session"`: `"system.session.lead"` and `"system.session.worker"`.
- Composite templates combine multiple building blocks via recursive `{{@template[event_type]}}` references.
- Variables use `{{variable}}` syntax for interpolation.
- Template definitions include:
  - `eventType` (unique ID).
  - `header` (code-defined essential text).
  - `defaultBody` (default text content).
  - `variables` metadata describing interpolatable variables.
  - `category` for grouping.

### Prompt Resolution

- The `resolveTemplate` and `resolveTemplateAsync` functions handle recursive template resolution.
- Templates may be overridden in the database by scope (agent, repo, global).
- The resolver supports:
  - DB mode (API server): resolves templates with DB overrides.
  - HTTP mode (Docker workers): proxies resolution to API via `/api/prompt-templates/render`.
- Unresolved variables are replaced with the empty string.
- Composition depth limited to 3 to prevent cyclical references.

### Session Templates Examples

| Template ID                 | Description                           |
|-----------------------------|-------------------------------------|
| `system.agent.role`         | Agent role and ID                   |
| `system.agent.lead`         | Lead agent delegation instructions |
| `system.agent.worker`       | Worker agent task execution rules  |
| `system.agent.slack`        | Slack integration instructions     |
| `system.agent.filesystem`   | Workspace file structure hints     |
| `system.session.lead`       | Composite template for lead role   |
| `system.session.worker`     | Composite template for worker role |

**Sources:** [src/prompts/session-templates.ts:1-200](), [src/prompts/resolver.ts:1-240]()

---

## Configuration Loading in Docker Environment

The Docker container environment pre-configures agent CLI settings, MCP connection info, and hook integration to support prompt and profile loading/syncing.

### Hook Integration in Docker Image

- The `Dockerfile.worker` embeds a `~/.claude/settings.json` file with hooks configured for all lifecycle events (`SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `PreCompact`, `Stop`).
- Hooks invoke the `agent-swarm hook` binary to integrate with the main API and sync agent context.

### MCP Configuration via Entrypoint

- The `docker-entrypoint.sh` creates `/workspace/.mcp.json` with connection info to the MCP HTTP server.
- If the environment variable `AGENT_ID` is set, it adds an `X-Agent-ID` header to the MCP configuration, allowing pre-bootstrapping an agent identity.
- Enables the runtime to authenticate with the API and receive the correct profile and prompt instructions.

### Hook Status Display on Startup

On every hook invocation, agent status and configuration details are printed. For a registered lead agent, the startup message includes:

```
You are registered as lead agent "coordinator" (ID: abc-123, status: idle).
📬 2 unread (1 @mention) | 📋 1 offered, 0 pool, 1 active
  └─ @mention from worker-1 in #general: "Need help with PR review"
→ Use read-messages or poll-task to check
Loaded your personal CLAUDE.md configuration.
```

Non-registered agents receive instructions to use `join-swarm`.

---

## Configuration Flow Summary

The complete agent configuration flow from Docker container startup through session shutdown:

```mermaid
sequenceDiagram
    participant Docker as "Docker Container"
    participant Entrypoint as "docker-entrypoint.sh"
    participant Settings as "~/.claude/settings.json"
    participant MCP as ".mcp.json"
    participant Claude as "Claude CLI"
    participant Hook as "agent-swarm hook"
    participant API as "HTTP API"
    participant DB as "Database"
    
    Note over Docker: Build time in Dockerfile.worker
    Docker->>Settings: Write hooks configuration
    
    Note over Entrypoint: Container start entrypoint
    Entrypoint->>MCP: Create .mcp.json with MCP_BASE_URL + API_KEY (+ optional X-Agent-ID)
    
    Note over Claude: Claude CLI startup
    Claude->>Settings: Read hooks config
    Claude->>MCP: Read MCP server config
    Claude->>Hook: Run SessionStart hook
    
    Hook->>API: GET /me?include=inbox (fetch agent profile)
    API->>DB: Retrieve agent record including claudeMd
    DB-->>API: Agent data
    
    API-->>Hook: Agent profile and CLAUDE.md content
    Hook->>Hook: Backup existing CLAUDE.md
    Hook->>Hook: Write CLAUDE.md from DB
    
    Note over Claude: Claude reads CLAUDE.md for session
    
    Note over Claude: Session end
    Claude->>Hook: Run Stop hook
    Hook->>Hook: Read CLAUDE.md content
    Hook->>API: PUT /api/agents/:id/profile (sync updated claudeMd)
    API->>DB: Update database
    
    Hook->>Hook: Restore backup CLAUDE.md or cleanup
```

---

## Conclusion

Agent configuration and prompt generation in `agent-swarm` are driven by a structured, central prompt template registry augmented by persistent personal notes (`CLAUDE.md`) synchronized via hooks. Agent profiles encapsulate both identity and operational parameters. The Docker and MCP infrastructure ensures seamless loading, synchronization, and propagation of prompts and profiles between the API, agents, and the runtime environment.

---

# References and Sources

- `src/prompts/base-prompt.ts:1-296`  
- `src/prompts/session-templates.ts:1-200`  
- `src/hooks/hook.ts:8-10,106-145,238-261,463-583`  
- `src/tools/update-profile.ts:7-142`  
- `src/prompts/resolver.ts:1-240`  
- `Dockerfile.worker` (lines 83-95)  
- `docker-entrypoint.sh` (lines 88-119)  
- `src/tools/join-swarm.ts:13-151`  
- `src/tests/base-prompt.test.ts`  
- `src/tests/prompt-template-session.test.ts`

---

# Page: Agent Lifecycle and Execution

# Agent Lifecycle and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/api-reference/debug.mdx](docs-site/content/docs/api-reference/debug.mdx)
- [docs-site/content/docs/api-reference/ecosystem.mdx](docs-site/content/docs/api-reference/ecosystem.mdx)
- [docs-site/content/docs/api-reference/poll.mdx](docs-site/content/docs/api-reference/poll.mdx)
- [docs-site/content/docs/api-reference/repos.mdx](docs-site/content/docs/api-reference/repos.mdx)
- [docs-site/content/docs/api-reference/session-data.mdx](docs-site/content/docs/api-reference/session-data.mdx)
- [runbooks/heartbeat-crash-recovery.md](runbooks/heartbeat-crash-recovery.md)
- [src/be/memory/raters/llm-summarizer.ts](src/be/memory/raters/llm-summarizer.ts)
- [src/be/memory/raters/llm.ts](src/be/memory/raters/llm.ts)
- [src/be/memory/retrieval-store.ts](src/be/memory/retrieval-store.ts)
- [src/be/seed-scripts/catalog/boot-triage.inline.ts](src/be/seed-scripts/catalog/boot-triage.inline.ts)
- [src/be/seed-scripts/catalog/boot-triage.ts](src/be/seed-scripts/catalog/boot-triage.ts)
- [src/heartbeat/heartbeat.ts](src/heartbeat/heartbeat.ts)
- [src/heartbeat/index.ts](src/heartbeat/index.ts)
- [src/heartbeat/templates.ts](src/heartbeat/templates.ts)
- [src/hooks/hook.ts](src/hooks/hook.ts)
- [src/http/poll.ts](src/http/poll.ts)
- [src/slack/channel-activity.ts](src/slack/channel-activity.ts)
- [src/tests/credential-status-routing.test.ts](src/tests/credential-status-routing.test.ts)
- [src/tests/heartbeat-checklist.test.ts](src/tests/heartbeat-checklist.test.ts)
- [src/tests/heartbeat.test.ts](src/tests/heartbeat.test.ts)
- [src/tests/memory-rater-llm-summarizer.test.ts](src/tests/memory-rater-llm-summarizer.test.ts)
- [src/tests/memory-rater-llm.test.ts](src/tests/memory-rater-llm.test.ts)
- [templates/official/lead/CLAUDE.md](templates/official/lead/CLAUDE.md)
- [templates/official/lead/HEARTBEAT.md](templates/official/lead/HEARTBEAT.md)

</details>



## Purpose and Scope

This page documents the runtime behavior of agents in the agent-swarm system. It details the full lifecycle from registration, heartbeat and status management, polling for triggers, task execution through Claude CLI subprocesses, to graceful shutdown handling. The page covers the heartbeat system and crash recovery mechanisms, credential wait loops, boot-triage process after server restarts, and integration of lifecycle hooks.

This is a leaf page focused on technical detail with explicit references to key source files and architectural diagrams.

---

## Agent Registration

Agents register with the HTTP API upon startup to join the swarm and establish their presence. The registration flow either creates a new agent record or updates an existing one to active status.

### Registration Process

- Agent runner sends `POST /api/agents` with an `X-Agent-ID` header carrying its UUID.
- The API checks if the agent exists in the database (`getAgentById`).
- If found, the agent's status is updated from `offline` to `idle`, and `maxTasks` capacity is synchronized.
- If not found, a new agent entry is created with status `idle`.
- The agent's `emptyPollCount` (a counter to skip assigning work to idle but unproductive workers) is reset.

**Sequence Diagram: Agent Registration Flow**

```mermaid
sequenceDiagram
    participant Runner as "Agent Runner"
    participant API as "HTTP API /api/agents"
    participant DB as "agents Table"
    
    Runner->>API: POST /api/agents with X-Agent-ID, name, isLead, maxTasks
    API->>DB: getAgentById(agentId)
    alt Agent exists
        DB-->>API: agent record
        API->>DB: updateAgentStatus('idle'), resetEmptyPollCount, update maxTasks
        API-->>Runner: 200 OK with {agent, created: false}
    else New agent
        API->>DB: createAgent({id, name, isLead, status='idle', maxTasks})
        DB-->>API: new agent record
        API-->>Runner: 201 Created with {agent, created: true}
    end
```

**Agent registration details:**
- UUID is persisted outside the container to ensure stable identity across restarts.
- Agents are initially `idle` after registration.
- Lead agents and worker agents register similarly; `isLead` flag indicates role.
- Max concurrent tasks per agent is configurable.

**Sources:** [src/commands/runner.ts:526-558](), [src/http.ts:383-443]()

---

## Heartbeat and Status Management

Agents maintain liveness and status info through periodic pings and heartbeat updates.

### Ping Endpoint

- The `/ping` endpoint (called by the runner and lifecycle hooks) updates the agent's `lastSeenAt` timestamp.
- It preserves `busy` status when tasks are active, else can reset status to `idle`.
- Returns `204 No Content` on success.

### Status State Machine

Agent status transitions throughout its lifecycle:

```mermaid
stateDiagram-v2
    [*] --> idle: "Agent registration\n(POST /api/agents)"

    idle --> busy: "Task execution starts\n(poll receives trigger)"
    busy --> idle: "All tasks complete\n(checkCompletedProcesses)"

    idle --> offline: "Graceful shutdown\n(POST /close)"
    busy --> offline: "Graceful shutdown\n(POST /close)"

    offline --> idle: "Container restart\n(re-registration)"

    note right of busy
        maxTasks sets concurrent task capacity
    end note

    note right of offline
        Agent unavailable for polling
    end note
```

- Status tracks availability and workload.
- `offline` means agent is unavailable, typically after graceful shutdown.
- Status `busy` or `idle` affects assignment of tasks and capacity checks.

**Sources:** [src/http.ts:311-345](), [src/hooks/hook.ts:188-199](), [src/be/db.ts]()

---

## Polling Loop Architecture

Agents enter a continuous polling loop to fetch work triggers from the server, with integrated task resumption.

### Polling Loop Architecture

```mermaid
flowchart TB
    Start["Start polling loop"]

    Register["registerAgent()\nPOST /api/agents"]
    CheckPaused["Check paused tasks\nGET /api/paused-tasks"]
    ResumePaused["Spawn Claude for\npaused task resumption"]

    CheckCapacity{"hasCapacity()\nactiveTasks < maxTasks?"}
    PollAPI["pollForTrigger()\nGET /api/poll (long-poll ~60s)"]

    NoTrigger{"trigger == null?"}
    Sleep["Bun.sleep(5000)"]

    BuildPrompt["buildPromptForTrigger(trigger)"]
    SpawnClaude["spawnClaudeProcess()\nRun Claude CLI subprocess"]
    TrackTask["Add RunningTask to activeTasks Map"]
    CheckComplete["checkCompletedProcesses()\nClean up finished tasks"]

    UpdateStatus["updateAgentStatusFromCapacity()"]

    Start --> Register
    Register --> CheckPaused
    CheckPaused -->|"Has paused"| ResumePaused
    ResumePaused --> CheckCapacity
    CheckPaused -->|"No paused"| CheckCapacity

    CheckCapacity -->|"Yes"| PollAPI
    CheckCapacity -->|"No"| Sleep

    PollAPI --> NoTrigger
    NoTrigger -->|"Yes"| Sleep
    NoTrigger -->|"No"| BuildPrompt

    BuildPrompt --> SpawnClaude
    SpawnClaude --> TrackTask
    TrackTask --> CheckComplete

    Sleep --> CheckComplete
    CheckComplete --> UpdateStatus
    UpdateStatus --> CheckCapacity
```

### Polling Configuration

The polling behavior is controlled by environment variables:

| Variable | Default | Description |
| -------- | ------- | ----------- |
| `POLL_INTERVAL` | 5000 ms | Delay between poll loop iterations when no work |
| `POLL_TIMEOUT` | 60000 ms | Long poll timeout sent to `/api/poll` |
| `MAX_CONCURRENT_TASKS` | 1 | Maximum parallel tasks an agent may run |

### `/api/poll` Trigger Types and Priorities

The polling endpoint supports atomic claiming of triggers, returning one per poll call, prioritized:

| Trigger Type          | Agent Role  | Meaning                                  | Priority |
|----------------------|-------------|------------------------------------------|----------|
| `task_offered`        | Worker/Lead | A task offered pending acceptance         | 1        |
| `task_assigned`       | Worker/Lead | A task directly assigned, ready to work on | 2        |
| `slack_inbox_message` | Lead        | New Slack inbox message for lead attention | 3        |
| `unread_mentions`     | Lead        | Internal mention notifications             | 4        |
| `tasks_finished`      | Lead        | Notification of finished tasks by workers | 5        |
| `epic_progress_changed` | Lead      | Epic task completion update                | 6        |
| `pool_tasks_available`| Worker      | Tasks waiting in the unassigned pool       | 7        |

- Claiming uses database locks inside a transaction to prevent duplicate processing (e.g., `claimOfferedTask`, `claimMentions`).
- The endpoint returns `null` if no triggers are found.

**Sources:** [src/http.ts:445-604](), [src/commands/runner.ts:486-514](), [src/commands/runner.ts:604-818]()

---

## Task Execution Flow

Once a trigger is received, the runner spawns a Claude CLI process to execute the task.

### Concurrent Task Execution Model

```mermaid
graph TB
    subgraph RunnerState
        ActiveTasks["activeTasks: Map<taskId, RunningTask>"]
        MaxConcurrent["maxConcurrent: number"]
    end

    subgraph RunningTask
        ID["taskId: string"]
        Process["process: BunSpawnProcess"]
        LogFile["logFile: string"]
        StartTime["startTime: Date"]
        Promise["completionPromise: Promise<exitCode>"]
    end

    subgraph ConcurrentProcesses
        Claude1["Claude Process 1 (task abc123)"]
        Claude2["Claude Process 2 (task def456)"]
        Claude3["Claude Process 3 (task ghi789)"]
    end

    ActiveTasks -->|tracks| ID
    ActiveTasks -->|tracks| Process
    MaxConcurrent -->|limits| ActiveTasks

    Process -->|spawns| Claude1
    Process -->|spawns| Claude2
    Process -->|spawns| Claude3
```

- The runner maintains a Map from `taskId` to RunningTask info.
- Limits total concurrent Claude processes to `maxTasks` per agent.
- Periodically cleans up finished processes to free capacity.

**Sources:** [src/commands/runner.ts:370-383](), [src/commands/runner.ts:958-1197]()

### Spawn Claude Process

- Builds CLI arguments to invoke `claude` with:
  - Chosen model (e.g., `opus`)
  - `--verbose`, `--output-format stream-json`
  - Permissions bypass flags
  - The constructed prompt string
- Writes a task file `/tmp/agent-swarm-task-{pid}.json` containing metadata for hooks
- Spawns the subprocess with environment variable `TASK_FILE` set
- Captures stdout/stderr and sets up log streaming and cost tracking
- Returns immediately a RunningTask object with a promise for exit code

**Source Code Snippet of Spawn**

```typescript
const args = [
  'claude',
  '--model', 'opus',
  '--verbose',
  '--output-format', 'stream-json',
  '--dangerously-skip-permissions',
  '--permission-mode', 'bypassPermissions',
  '-p', prompt,
]
// Write task file and spawn...
```

**Sources:** [src/commands/runner.ts:958-1017]()

### Log Streaming (Session Logs)

To transmit task execution logs to the server in near real-time:

```mermaid
sequenceDiagram
    participant Claude as "Claude Process stdout"
    participant Buffer as "LogBuffer (in memory)"
    participant API as "HTTP POST /api/session-logs"
    participant DB as "session_logs Table"

    loop "Receive stdout chunk"
        Claude->>Buffer: "Append chunk"
        Buffer->>Buffer: "Split lines, handle partial line"
        alt "Buffer size reached OR flush timer"
            Buffer->>API: "Send batch of lines"
            API->>DB: "Create session_logs entries"
            Buffer->>Buffer: "Clear buffer"
        end
    end

    Claude->>Buffer: "Process exits"
    Buffer->>API: "Flush remaining logs"
```

- Buffer flushes on exceeding 50 lines or every 5s intervals.
- Handles partial lines across chunks carefully.
- Logs facilitate real-time monitoring and debugging.

**Sources:** [src/commands/runner.ts:385-442](), [src/commands/runner.ts:1024-1163]()

### Cost Tracking

- Claude outputs cost metadata JSON objects streamed via stdout.
- Costs include fields like `total_cost_usd`, input/output tokens, duration, and turn counts.
- Runner intercepts these JSON messages and POSTs them immediately to the API `/api/session-costs`.
- Enables fine-grained tracking of token and monetary cost per task and agent.

**Sources:** [src/commands/runner.ts:1046-1081](), [src/commands/runner.ts:445-483](), [src/http.ts:676-728]()

---

## Lifecycle Hooks

The agent-swarm hook system (implemented in `src/hooks/hook.ts`) runs as an external Bun process triggered by the Claude CLI hooks. It integrates with the swarm system for lifecycle events during task execution.

### Hook Event Flow

```mermaid
sequenceDiagram
    participant Claude as "Claude CLI"
    participant Hook as "hook.ts (Bun process)"
    participant API as "HTTP API"
    participant DB as "Database"

    Claude->>Hook: SessionStart event {hook_event_name}
    Hook->>API: GET /me?include=inbox
    API->>DB: getAgentById & getInboxSummary
    API-->>Hook: Agent + Inbox data
    Hook->>Hook: writeAgentClaudeMd() from claudeMd field
    Hook-->>Claude: status message + system tray

    loop Tool usage events
        Claude->>Hook: PreToolUse (tool_name, input)
        Hook->>API: GET /cancelled-tasks?taskId=...
        alt Task cancelled
            Hook-->>Claude: Block response {decision: "block", reason: "..."}
        else Task active
            Hook-->>Claude: No output (allow)
        end
        Claude->>Hook: PostToolUse event
        Hook-->>Claude: Post-use reminder
    end

    Claude->>Hook: Stop event
    Hook->>Hook: pm2 save
    Hook->>API: PUT /api/agents/:id/profile (sync CLAUDE.md)
    Hook->>Hook: restoreClaudeMdBackup()
    Hook->>API: POST /close (mark offline)
    Hook-->>Claude: Exit
```

### SessionStart Hook

- Called at the start of a Claude session.
- Reads agent info and inbox for display.
- Writes the CLAUDE.md prompt file to `~/.claude/CLAUDE.md` if available.
- Prints status message with agent role, ID, and task counts.
- Shows a system tray with counts of unread inbox messages, offered tasks, pool tasks, and in-progress tasks.

### PreToolUse Hook (Cancellation Detection)

- Detects task cancellation before tool invocation.
- Reads task file from `TASK_FILE` env var containing current task ID.
- Calls `GET /cancelled-tasks?taskId=...` from the API.
- Emits a blocking JSON response if the task was cancelled, halting tool execution with a clear error.

### PostToolUse Hook

- Provides reminders to leads or workers on monitoring task progress or calling `store-progress`.

### Stop Hook

- Runs when Claude session terminates.
- Performs `pm2 save` to persist PM2 orchestrator state.
- Syncs CLAUDE.md back to the database profile field.
- Restores CLAUDE.md backup or deletes the prompt file.
- Marks the agent offline using `POST /close`.
- Does NOT mark tasks completed/failed here; that is handled separately by the runner.

**Sources:** [src/hooks/hook.ts:150-599]()

---

## Task Completion Handling

The runner wrapper around Claude ensures tasks are marked as completed or failed on process exit in case the agent does not complete them explicitly.

### Completion Flow

```mermaid
flowchart TD
    ProcessExit["Claude process exits\n(exitCode)"]
    CheckCode{"exitCode == 0?"}
    
    Complete["Mark status = 'completed'\nStore fallback output message"]
    Failed["Mark status = 'failed'\nReason = 'exit code N'"]
    
    API["POST /api/tasks/:id/finish\n(idempotent)"]
    
    CheckExisting{"Task already completed?"}
    NoOp["Log: already completed, no change"]
    Update["Update task status in DB"]
    
    ProcessExit --> CheckCode
    CheckCode -->|Yes| Complete
    CheckCode -->|No| Failed

    Complete --> API
    Failed --> API

    API --> CheckExisting
    CheckExisting -->|Yes| NoOp
    CheckExisting -->|No| Update
```

- `ensureTaskFinished()` handles exit code 0 as success, otherwise failure.
- Calls the HTTP API to mark the task as completed or failed.
- The endpoint checks if the task is already finished for idempotency.
- Provides a robust fallback for task status if the agent does not explicitly call `store-progress`.

**Sources:** [src/commands/runner.ts:91-155](), [src/http.ts:1209-1251]()

---

## Graceful Shutdown

To avoid lost work on container restarts, the runner implements graceful shutdown logic.

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant Signal as "SIGTERM/SIGINT"
    participant Runner as "Agent Runner"
    participant Claude as "Active Claude Processes"
    participant API as "HTTP API"
    participant PM2 as "PM2"

    Signal->>Runner: Signal received
    Runner->>Runner: Log shutdown start
    
    alt Active tasks exist
        Runner->>Runner: Wait for completion with 30s timeout
        loop While timeout not elapsed
            Runner->>Claude: Check if processes finished
            Claude-->>Runner: Still running
            Runner->>Runner: Sleep 500ms
        end
        
        alt Tasks finished in time
            Runner->>API: POST /api/tasks/:id/finish
        else Timeout elapsed
            Runner->>Claude: SIGTERM all tasks
            Runner->>API: POST /api/tasks/:id/pause (mark paused)
        end
    end

    Runner->>API: POST /close (mark agent offline)
    Runner->>PM2: pm2 save
    Runner->>Runner: process.exit(0)
```

### Shutdown Details

- Graceful shutdown waits for running tasks up to 30 seconds.
- If tasks do not finish, they are paused (not failed) so they can resume after restart.
- Pausing allows preserving progress and context.
- The agent status is marked `offline` post shutdown.
- PM2 process state is saved for service restoration.

### Pausing vs Failing Tasks

- Paused tasks can be resumed without losing partial progress.
- Failed tasks require reassignment, losing in-progress work.
- `pauseTaskViaAPI()` marks a task paused and records progress.
- If pausing fails (e.g., task cancelled), fallback to marking as failed.

**Sources:** [src/commands/runner.ts:159-190](), [src/http.ts:1253-1279](), [src/commands/runner.ts:274-331]()

---

## Paused Task Resumption

Upon container restart, the runner queries paused tasks and prioritizes resumption.

### Resumption Flow

```mermaid
flowchart LR
    Start["Agent start"]
    Register["Register agent\nPOST /api/agents"]
    
    GetPaused["GET /api/paused-tasks"]
    CheckPaused{"Has paused tasks?"}
    
    BuildResume["buildResumePrompt()\nInclude prior progress"]
    ResumeAPI["POST /api/tasks/:id/resume\nmark in_progress"]
    SpawnResume["spawnClaudeProcess()"]
    
    PollStart["Start normal polling loop"]
    
    Start --> Register
    Register --> GetPaused
    GetPaused --> CheckPaused
    
    CheckPaused -->|Yes| BuildResume
    BuildResume --> ResumeAPI
    ResumeAPI --> SpawnResume
    SpawnResume --> PollStart
    
    CheckPaused -->|No| PollStart
```

### Resume Prompt Construction

- Uses `/work-on-task <taskId>` command.
- Adds notice:  
  `**RESUMED TASK** - This task was interrupted during a deployment and is being resumed.`
- Includes the original task description.
- Includes previous progress text if available.
- Instructs to continue work from where left off.
- Guides to call `store-progress` with completion status when done.

**Example Resume Prompt**

```
/work-on-task abc123

**RESUMED TASK** - This task was interrupted during a deployment and is being resumed.

Task: "Implement user authentication"

Previous Progress:
- Created User model
- Set up JWT token generation
- Need to add password hashing

Continue from where you left off. Review the progress above and complete the remaining work.

When done, use `store-progress` with status: "completed" and include your output.
```

**Sources:** [src/commands/runner.ts:1256-1313](), [src/commands/runner.ts:246-272]()

---

## Boot-Triage

Following a server restart, the system runs a reboot sweep to detect disrupted tasks.

- `runRebootSweep` (called once at boot) classifies in-progress tasks with no active worker sessions or stale sessions.
- Those tasks are auto-failed and retry child tasks are created.
- The `boot-triage` seed script (in `src/be/seed-scripts/catalog/boot-triage.ts`) aggregates contextual information:
  - Recently failed tasks in last 60 minutes (excluding benign ones)
  - In-progress tasks on offline agents or with stale lastHeartbeat
  - Orphaned pending/offered tasks on offline workers
  - Superseded tasks missing resume children
  - Recently merged PRs around deployment window (optional repo parameter)
- This information is surfaced to the lead agent via a heartbeat boot-triage task for manual review.

**Boot-Triage Prompt Template**

The prompt guides the lead to:
- Review reboot-interrupted work thoroughly
- Verify retries and recreate tasks if needed
- Check for orphaned or stuck tasks
- Confirm supersede/resume chains integrity
- Review agent worker status and standing orders

**Sources:** [runbooks/heartbeat-crash-recovery.md](), [src/heartbeat/heartbeat.ts](), [src/be/seed-scripts/catalog/boot-triage.ts](), [src/heartbeat/templates.ts#60-95]()

```mermaid
flowchart TD
  boot["Server Boot"] --> rebootSweep["runRebootSweep()\nFail interrupted tasks, create retries"]
  rebootSweep --> bootTriage["boot-triage seed script\nAggregate failure + stuck + orphaned tasks"]
  bootTriage --> lead["Lead agent reviews reboot-triage task\nTakes action"]
```

---

## Summary

The agent lifecycle and execution is a tightly integrated, resilient system supporting concurrent multi-tasking, failover, and recoverability.

### Key lifecycle phases and code entities:

```mermaid
flowchart LR
  AgentContainer["Agent Container (runner.ts)"]
  RegisterAPI["POST /api/agents\n(src/http.ts)"]
  PollAPI["GET /api/poll\n(src/http.ts)"]
  RunnerLoop["Polling Loop & Task Spawn\n(src/commands/runner.ts)"]
  ClaudeProcess["Claude CLI Subprocess\n(external CLI)"]
  HookProcess["Hook Bun Process\n(src/hooks/hook.ts)"]
  SessionLogsAPI["POST /api/session-logs\n(src/http.ts)"]
  TaskFinishAPI["POST /api/tasks/:id/finish\n(src/http.ts)"]
  HeartbeatSweep["Heartbeat & Crash Recovery\n(src/heartbeat/heartbeat.ts)"]
  BootTriageScript["boot-triage seed script\n(src/be/seed-scripts/catalog/boot-triage.ts)"]

  AgentContainer --> RegisterAPI
  AgentContainer --> RunnerLoop
  RunnerLoop --> PollAPI
  RunnerLoop --> ClaudeProcess
  ClaudeProcess --> HookProcess
  HookProcess --> SessionLogsAPI
  RunnerLoop --> TaskFinishAPI
  HeartbeatSweep --> BootTriageScript
  BootTriageScript --> RegisterAPI
```

Provider the agent runner continuously:

1. Registers with stable agent ID and capacity.
2. Checks for paused tasks to resume.
3. Long-polls the server for triggers.
4. Spawns Claude CLI processes to execute tasks with prompts.
5. Streams logs and costs back to the system.
6. Uses the hook system to synchronize lifecycle and detect cancellations.
7. Ensures task completion status via post-process exit API calls.
8. On graceful shutdown, pauses interrupted tasks and marks itself offline.
9. On restart, initiates boot-triage and resumes paused tasks before polling.

---

# References and Sources

- Agent registration, polling, runner loop, task spawn: `src/commands/runner.ts:526-558, 1256-1443`  
- Polling API and trigger claim: `src/http.ts:383-604`  
- Agent heartbeat and state management: `src/http.ts:311-345`, `src/hooks/hook.ts:188-199`  
- Hook system lifecycle: `src/hooks/hook.ts:150-599`  
- Log streaming and cost tracking: `src/commands/runner.ts:385-483, 1024-1163`  
- Task completion fencing: `src/commands/runner.ts:91-155`  
- Graceful shutdown workflow: `src/commands/runner.ts:159-331`  
- Paused task resumption: `src/commands/runner.ts:246-272, 1256-1313`  
- Heartbeat and crash recovery: `src/heartbeat/heartbeat.ts`  
- Boot triage seed script and prompt: `src/be/seed-scripts/catalog/boot-triage.ts`, `src/heartbeat/templates.ts#60-95`  
- Runbook for heartbeat-crash-recovery flow: `runbooks/heartbeat-crash-recovery.md`  

---

This comprehensive lifecycle ensures reliable multi-agent orchestration with fault tolerance, state synchronization, and robust task execution aligned to the system's high-availability and resilience goals.

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.docker.example](.env.docker.example)
- [Dockerfile](Dockerfile)
- [Dockerfile.worker](Dockerfile.worker)
- [api-entrypoint.sh](api-entrypoint.sh)
- [bun.lock](bun.lock)
- [docker-compose.example.yml](docker-compose.example.yml)
- [docker-compose.local.yml](docker-compose.local.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [scripts/e2e-docker-provider.ts](scripts/e2e-docker-provider.ts)
- [scripts/seed.default.json](scripts/seed.default.json)
- [scripts/seed.ts](scripts/seed.ts)
- [src/scripts-runtime/executors/native.ts](src/scripts-runtime/executors/native.ts)
- [src/tests/scripts-http.test.ts](src/tests/scripts-http.test.ts)
- [src/tests/scripts-runtime.test.ts](src/tests/scripts-runtime.test.ts)
- [src/tests/update-schedule-mcp-tool.test.ts](src/tests/update-schedule-mcp-tool.test.ts)
- [src/tools/schedules/delete-schedule.ts](src/tools/schedules/delete-schedule.ts)
- [src/tools/schedules/run-schedule-now.ts](src/tools/schedules/run-schedule-now.ts)

</details>



This document describes the containerized runtime environment for agent execution. The Docker environment provides a standardized Ubuntu-based image with pre-installed development tools, multiple LLM harness providers (Claude, Pi, Codex, OpenCode), and the compiled `agent-swarm` binary. It handles container initialization, Archil FUSE mounts, service restoration, and credential materialization.

---

## Build Architecture

The system utilizes two primary Dockerfiles: `Dockerfile` for the MCP API server and `Dockerfile.worker` for the agent runtimes. Both use **multi-stage builds** to compile TypeScript source into standalone binaries using Bun.

### API Server Build (`Dockerfile`)
The API server image is optimized for a minimal runtime using `debian:bookworm-slim`.

**Sources:** [Dockerfile:1-67]()

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Binary** | Main HTTP/MCP server | `bun build ./src/http.ts --compile` [Dockerfile:64]() |
| **Script Runtime** | Sandboxed JS execution | Pre-bundled `.js` files in `/app/scripts-runtime` [Dockerfile:26-45]() |
| **Native Extensions** | Vector search | `vec0.so` copied to `/app/extensions` [Dockerfile:101-105]() |
| **Mount Tool** | R2-backed storage | `archil` CLI installed for FUSE mounts [Dockerfile:123-124]() |

### Worker Agent Build (`Dockerfile.worker`)
The worker image is a "fat" container based on `ubuntu:24.04`, providing a full development toolchain for agents to build and test code.

**Sources:** [Dockerfile.worker:29-110]()

**Worker Build Pipeline Diagram**

```mermaid
graph TB
    subgraph "Stage 1: Builder"
        B1["bun install --frozen-lockfile"]
        B2["bun build ./src/cli.tsx --compile"]
        B1 --> B2
    end
    
    subgraph "Stage 2: Runtime Environment"
        P1["apt-get install: build-essential, python3, postgresql-16, redis-server, fuse3, gh, jq"]
        P2["Install Language Runtimes: Node.js 22, Bun, Python venv"]
        P3["Install Harnesses: Claude CLI, Pi-Mono, Codex CLI, OpenCode"]
        P1 --> P2 --> P3
    end
    
    B2 -.->|"COPY agent-swarm binary"| P3
```

**Sources:** [Dockerfile.worker:11-158]()

---

## Container Initialization & Entrypoint

The `docker-entrypoint.sh` script (for workers) and `api-entrypoint.sh` (for API) handle the critical path from container start to agent polling.

### 1. Archil FUSE Mounts
The API server uses `archil` to mount shared R2-backed disks. This allows multiple agents to share a common filesystem for "thoughts", "memory", and "downloads".

**Sources:** [api-entrypoint.sh:4-48]()

| Path | Purpose | Configuration |
|------|---------|---------------|
| `/workspace/shared` | Swarm-wide shared storage | `ARCHIL_SHARED_DISK_NAME` [api-entrypoint.sh:18-21]() |
| `/mnt/data` | Persistent DB storage | Fly.io Volume (Auto-mounted) [api-entrypoint.sh:15]() |

### 2. Credential Materialization
The `docker-entrypoint.sh` script performs "best-effort" restoration of credentials from the `swarm_config` table via the API before the agent starts. This is non-fatal; if credentials are missing, the agent enters a `credential-wait` loop.

**Sources:** [docker-entrypoint.sh:4-105]()

**Credential Flow Diagram**

```mermaid
sequenceDiagram
    participant E as docker-entrypoint.sh
    participant A as API (/api/config/resolved)
    participant FS as Local Filesystem
    
    E->>A: GET config (includeSecrets=true)
    A-->>E: Return JSON (codex_oauth, anthropic_api_key, etc)
    
    alt Provider: Codex
        E->>FS: Write /home/worker/.codex/auth.json
    else Provider: Claude-Managed
        E->>E: Export ANTHROPIC_API_KEY, MANAGED_AGENT_ID
    else Provider: Pi
        E->>FS: Write /home/worker/.pi/agent/auth.json
    end
```

**Sources:** [docker-entrypoint.sh:58-75](), [docker-entrypoint.sh:117-130]()

### 3. PM2 Service Restoration
Agents manage background services (like local dashboards or database proxies) using PM2. The entrypoint restores these services by fetching the `ecosystem.json` from the API.

**Sources:** [docker-entrypoint.sh:37-78]()

| Function | File Reference |
|----------|----------------|
| Fetch Ecosystem | `curl -H "Authorization: Bearer ${API_KEY}" "${MCP_URL}/ecosystem"` [docker-entrypoint.sh:46-51]() |
| Generate Config | `module.exports = $(cat /tmp/ecosystem.json);` [docker-entrypoint.sh:66]() |
| Start Services | `pm2 start /workspace/ecosystem.config.js` [docker-entrypoint.sh:67]() |

---

## Pre-installed Tooling & Harnesses

The worker environment is pre-configured with multiple LLM "harnesses", allowing the same agent logic to run via different providers.

| Harness | Selection Variable | Implementation Detail |
|---------|--------------------|-----------------------|
| **Claude CLI** | `HARNESS_PROVIDER=claude` | Global npm pkg `@anthropic-ai/claude-code` [Dockerfile.worker:110-115]() |
| **Pi-Mono** | `HARNESS_PROVIDER=pi` | Global npm pkg `@earendil-works/pi-coding-agent` [Dockerfile.worker:125-129]() |
| **Codex** | `HARNESS_PROVIDER=codex` | Global npm pkg `@openai/codex` + `CODEX_PATH_OVERRIDE` [Dockerfile.worker:137-151]() |
| **OpenCode** | `HARNESS_PROVIDER=opencode` | Validated via `auth.json` in `.local/share/opencode` [docker-entrypoint.sh:39-44]() |

### System Utilities
- **Database:** SQLite3, PostgreSQL 16 client/server, Redis server [Dockerfile.worker:57-71]()
- **VCS:** GitHub CLI (`gh`), GitLab CLI (`glab`), Git LFS [Dockerfile.worker:51-78]()
- **Process Management:** `tini` (init), `gosu` (privilege drop), `pm2` [Dockerfile.worker:57, 104]()

---

## Filesystem & Permissions

The worker container runs as `root` initially to facilitate FUSE mounts and system-level setup, but the final agent process drops privileges to the `worker` user.

**Sources:** [Dockerfile.worker:85-108]()

**Entity Association Diagram**

```mermaid
graph TD
    subgraph "Docker Host"
        V1["swarm_api Volume"]
        V2["swarm_shared Volume"]
    end
    
    subgraph "Container: agent-swarm-worker"
        User["User: worker (UID 1000)"]
        Binary["/usr/local/bin/agent-swarm"]
        Entry["/docker-entrypoint.sh"]
        
        subgraph "Filesystem Paths"
            W1["/workspace/personal"]
            W2["/workspace/shared"]
            L1["/logs"]
        end
    end
    
    V1 --> W1
    V2 --> W2
    User --> Binary
    Entry --> Binary
```

**Sources:** [docker-compose.example.yml:114-117](), [Dockerfile.worker:89-94]()

### Key Environment Variables

| Variable | Default | Role |
|----------|---------|------|
| `API_KEY` | (Required) | Bootstrap credential for API communication [docker-entrypoint.sh:12-14]() |
| `AGENT_ROLE` | `worker` | Determines CLI flags (`worker` vs `lead`) [docker-entrypoint.sh:16]() |
| `YOLO` | `false` | If true, continues execution even if sessions fail [docker-compose.example.yml:105]() |
| `PM2_HOME` | `/workspace/.pm2` | Location of PM2 process state [Dockerfile.worker:154]() |

**Sources:** [Dockerfile.worker:143-156](), [docker-entrypoint.sh:15-35]()

---

# Page: Harness Providers

# Harness Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/guides/claude-bridge-experimental.mdx](docs-site/content/docs/(documentation)/guides/claude-bridge-experimental.mdx)
- [docs-site/content/docs/(documentation)/guides/harness-providers.mdx](docs-site/content/docs/(documentation)/guides/harness-providers.mdx)
- [plugin/opencode-plugins/lib/opencode-auth.ts](plugin/opencode-plugins/lib/opencode-auth.ts)
- [plugin/opencode-plugins/lib/summarize.ts](plugin/opencode-plugins/lib/summarize.ts)
- [runbooks/harness-providers.md](runbooks/harness-providers.md)
- [scripts/e2e-docker-opencode.ts](scripts/e2e-docker-opencode.ts)
- [scripts/spike-internal-ai.ts](scripts/spike-internal-ai.ts)
- [src/be/migrations/089_harness_variant.sql](src/be/migrations/089_harness_variant.sql)
- [src/be/swarm-config-guard.ts](src/be/swarm-config-guard.ts)
- [src/commands/provider-credentials.ts](src/commands/provider-credentials.ts)
- [src/providers/claude-adapter.ts](src/providers/claude-adapter.ts)
- [src/providers/codex-adapter.ts](src/providers/codex-adapter.ts)
- [src/providers/harness-version.ts](src/providers/harness-version.ts)
- [src/providers/opencode-adapter.ts](src/providers/opencode-adapter.ts)
- [src/providers/pi-mono-adapter.ts](src/providers/pi-mono-adapter.ts)
- [src/providers/pi-mono-extension.ts](src/providers/pi-mono-extension.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/tests/aws-error-classifier.test.ts](src/tests/aws-error-classifier.test.ts)
- [src/tests/bedrock-model-groups.test.ts](src/tests/bedrock-model-groups.test.ts)
- [src/tests/claude-adapter-binary.test.ts](src/tests/claude-adapter-binary.test.ts)
- [src/tests/claude-adapter.test.ts](src/tests/claude-adapter.test.ts)
- [src/tests/codex-adapter.test.ts](src/tests/codex-adapter.test.ts)
- [src/tests/credential-check.test.ts](src/tests/credential-check.test.ts)
- [src/tests/harness-provider-resolution.test.ts](src/tests/harness-provider-resolution.test.ts)
- [src/tests/harness-version.test.ts](src/tests/harness-version.test.ts)
- [src/tests/opencode-adapter.test.ts](src/tests/opencode-adapter.test.ts)
- [src/tests/pi-mono-adapter.test.ts](src/tests/pi-mono-adapter.test.ts)
- [src/tests/providers/pi-cost.test.ts](src/tests/providers/pi-cost.test.ts)
- [src/utils/aws-error-classifier.ts](src/utils/aws-error-classifier.ts)
- [src/utils/harness-provider.ts](src/utils/harness-provider.ts)
- [src/utils/internal-ai/complete-structured.ts](src/utils/internal-ai/complete-structured.ts)
- [src/utils/internal-ai/credentials.ts](src/utils/internal-ai/credentials.ts)
- [src/utils/internal-ai/register-bedrock.ts](src/utils/internal-ai/register-bedrock.ts)
- [thoughts/taras/plans/2026-05-10-fix-session-summarization-workers.md](thoughts/taras/plans/2026-05-10-fix-session-summarization-workers.md)
- [ui/src/pages/agents/[id]/credentials-panel.tsx](ui/src/pages/agents/[id]/credentials-panel.tsx)

</details>



Harness providers are the runtimes that drive LLM execution within the agent-swarm ecosystem. They act as adapters between the swarm's task orchestration logic and various LLM interfaces, including CLI-based agents (Claude Code, Codex), in-process SDKs (Pi, Opencode), and cloud-managed sandboxes (Devin). The swarm treats these providers as pluggable components behind the `ProviderAdapter` interface [src/providers/types.ts:177-184]().

---

## 1. The ProviderAdapter Interface

All LLM runtimes must implement the `ProviderAdapter` and `ProviderSession` interfaces to integrate with the worker runner.

### Core Interface Definitions

```mermaid
classDiagram
    class ProviderAdapter {
        <<interface>>
        +name: string
        +traits: ProviderTraits
        +createSession(config: ProviderSessionConfig) ProviderSession
        +canResume(sessionId: string) boolean
        +formatCommand(commandName: string) string
    }

    class ProviderSession {
        <<interface>>
        +sessionId: string
        +onEvent(listener: Function)
        +waitForCompletion() ProviderResult
        +abort(reason: string)
    }

    class ProviderTraits {
        +hasMcp: boolean
        +hasLocalEnvironment: boolean
    }

    ProviderAdapter ..> ProviderSession : creates
    ProviderAdapter --> ProviderTraits : describes
```

| Member | Responsibility |
|---|---|
| `name` | Short identifier (e.g., `"claude"`, `"pi"`, `"codex"`) [src/providers/types.ts:178](). |
| `createSession` | Initializes a new session for a task. Must return immediately and stream events [src/providers/types.ts:180](). |
| `traits` | Flags indicating if the provider supports MCP tools or runs in the local Docker environment [src/providers/types.ts:179](). |
| `onEvent` | Normalizes native LLM events into the `ProviderEvent` union [src/providers/types.ts:130](). |
| `waitForCompletion` | Resolves with a `ProviderResult` containing exit codes, cost data, and final output [src/providers/types.ts:131](). |

**Sources:** [src/providers/types.ts:41-184]()

---

## 2. Implementation Matrix

The system currently supports several distinct harness providers, each with different transport and authentication mechanisms.

| Provider | `HARNESS_PROVIDER` | Adapter Class | Transport |
|----------|--------------------|---------------|-----------|
| **Claude Code** | `claude` | `ClaudeAdapter` | `Bun.spawn` of `claude` CLI [src/providers/claude-adapter.ts:258]() |
| **Codex** | `codex` | `CodexAdapter` | Subprocess running `codex-session-runner.ts` [src/providers/codex-adapter.ts:175]() |
| **Pi-Mono** | `pi` | `PiMonoAdapter` | In-process `@earendil-works/pi-coding-agent` [src/providers/pi-mono-adapter.ts:24]() |
| **Opencode** | `opencode` | `OpencodeAdapter` | In-process `@opencode-ai/sdk` with SSE [src/providers/opencode-adapter.ts:14]() |
| **Devin** | `devin` | `DevinAdapter` | Cognition `/sessions` REST API [runbooks/harness-providers.md:13]() |

**Sources:** [runbooks/harness-providers.md:7-15](), [docs-site/content/docs/(documentation)/guides/harness-providers.mdx:100-106]()

---

## 3. ClaudeAdapter

The `ClaudeAdapter` drives the Anthropic Claude Code CLI. It supports two execution modes: direct CLI invocation and `claude-bridge`.

### Claude Execution Flow

```mermaid
graph TD
    Runner["Runner (src/commands/runner.ts)"] -->|createSession| Adapter["ClaudeAdapter"]
    Adapter -->|resolve| Binary["resolveClaudeBinaryArgv"]
    
    subgraph "Execution Modes"
        ModeA["Direct: claude CLI"]
        ModeB["Bridge: claude-bridge"]
    end
    
    Binary --> ModeA
    Binary --> ModeB
    
    ModeA -->|spawn| Proc["Bun.spawn(claude)"]
    ModeB -->|spawn| ProcBridge["Bun.spawn(claude-bridge)"]
    
    Proc -->|stdout| Parser["JSONL Stream Parser"]
    ProcBridge -->|stdout| Parser
    
    Parser -->|ProviderEvent| Runner
```

### Key Features
- **Claude Bridge:** Used when `SWARM_USE_CLAUDE_BRIDGE=true` and an OAuth token is present. It drives the interactive TUI in a tmux session to preserve subscription billing [src/providers/claude-adapter.ts:149-164]().
- **Structured Output:** Supports per-task JSON schemas via the `--json-schema` flag or MCP-based extraction [runbooks/harness-providers.md:43]().
- **Credential Check:** Validates either `CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY` [src/providers/claude-adapter.ts:37-46]().

**Sources:** [src/providers/claude-adapter.ts:37-188](), [runbooks/harness-providers.md:41-48]()

---

## 4. PiMonoAdapter & Bedrock Integration

`PiMonoAdapter` runs the Pi coding agent in-process. It is notable for its deep integration with Amazon Bedrock.

### Bedrock Auth Modes
The adapter enters Bedrock mode if `BEDROCK_AUTH_MODE=sdk` or if the `MODEL_OVERRIDE` starts with `amazon-bedrock/` [src/commands/provider-credentials.ts:39-45]().

1. **SDK Mode:** Uses the AWS SDK default credential chain. It performs a "probe" by enumerating foundation models and inference profiles to verify access [src/providers/pi-mono-adapter.ts:127-161]().
2. **Bearer Mode:** Reserved for future bearer-token support [runbooks/harness-providers.md:80]().

**Sources:** [src/providers/pi-mono-adapter.ts:127-161](), [src/commands/provider-credentials.ts:39-45]()

---

## 5. CodexAdapter

The `CodexAdapter` wraps the OpenAI Codex SDK. To avoid polluting the main worker process, it spawns a child process (`codex-session-runner.ts`) that hosts the SDK and communicates via stdin/stdout [src/providers/codex-adapter.ts:4-10]().

### Credential Materialization
Codex requires a `~/.codex/auth.json` file. The adapter checks for:
- Existing `auth.json`.
- `OPENAI_API_KEY` (triggers `codex login --with-api-key` in entrypoint).
- `CODEX_OAUTH` pool slots in `swarm_config` [src/providers/codex-adapter.ts:117-150]().

**Sources:** [src/providers/codex-adapter.ts:4-150]()

---

## 6. OpencodeAdapter

The `OpencodeAdapter` uses the `@opencode-ai/sdk`. It provides per-task isolation by creating dedicated data directories and config files for every session [src/providers/opencode-adapter.ts:4-9]().

### Isolation Mechanism
- **OPENCODE_CONFIG:** Path to a temporary JSON config [src/providers/opencode-adapter.ts:149]().
- **OPENCODE_DATA_HOME:** Isolated directory for task-specific storage [src/providers/opencode-adapter.ts:151]().
- **Plugin Injection:** Automatically injects the `agent-swarm.ts` plugin for cancellation and heartbeat monitoring [src/providers/opencode-adapter.ts:188-193]().

**Sources:** [src/providers/opencode-adapter.ts:140-193]()

---

## 7. Reasoning Effort Control

Providers can be configured with a `reasoning_effort` level (`off`, `low`, `medium`, `high`, `xhigh`) [runbooks/harness-providers.md:55]().

### Harness Mapping

| Provider | Implementation |
|----------|----------------|
| `claude` | `CLAUDE_CODE_EFFORT_LEVEL` env var [runbooks/harness-providers.md:64](). |
| `codex` | `model_reasoning_effort` SDK config field [runbooks/harness-providers.md:65](). |
| `pi` | `thinkingLevel` session option [runbooks/harness-providers.md:66](). |
| `opencode` | Provider-keyed `options` in `opencode.json` [runbooks/harness-providers.md:67](). |

The function `applyReasoningEffort` [src/providers/reasoning-effort.ts]() handles the translation of these normalized levels into provider-specific configurations.

**Sources:** [runbooks/harness-providers.md:54-71](), [src/providers/types.ts:115-125]()

---

## 8. Credential Validation Flow

Before a worker claims a task, it executes `checkProviderCredentials` to ensure the required environment variables or files are present for the selected harness [src/commands/provider-credentials.ts:77-102]().

```mermaid
sequenceDiagram
    participant Worker as Worker Runner
    participant Dispatcher as checkProviderCredentials
    participant Adapter as Provider-Specific checkCredentials
    
    Worker->>Dispatcher: provider, env, opts
    
    alt provider == "claude"
        Dispatcher->>Adapter: checkClaudeCredentials(env)
    else provider == "pi"
        Dispatcher->>Adapter: checkPiMonoCredentials(env, opts)
    end
    
    Adapter-->>Dispatcher: CredStatus { ready, missing, hint }
    Dispatcher-->>Worker: CredStatus
    
    Note over Worker: If ready=false, wait and retry.
```

**Sources:** [src/commands/provider-credentials.ts:77-102](), [src/commands/provider-credentials.ts:55-67]()

---

# Page: Task Management

# Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/db.ts](src/be/db.ts)
- [src/be/migrations/103_schedule_target_type.sql](src/be/migrations/103_schedule_target_type.sql)
- [src/commands/runner.ts](src/commands/runner.ts)
- [src/http.ts](src/http.ts)
- [src/http/schedules.ts](src/http/schedules.ts)
- [src/http/tasks.ts](src/http/tasks.ts)
- [src/scheduler/index.ts](src/scheduler/index.ts)
- [src/scheduler/scheduler.test.ts](src/scheduler/scheduler.test.ts)
- [src/scheduler/scheduler.ts](src/scheduler/scheduler.ts)
- [src/server-user.ts](src/server-user.ts)
- [src/tests/model-control.test.ts](src/tests/model-control.test.ts)
- [src/tests/schedule-target-type.test.ts](src/tests/schedule-target-type.test.ts)
- [src/tests/workflow-agent-task.test.ts](src/tests/workflow-agent-task.test.ts)
- [src/tools/schedules/create-schedule.ts](src/tools/schedules/create-schedule.ts)
- [src/tools/schedules/update-schedule.ts](src/tools/schedules/update-schedule.ts)
- [src/tools/send-task.ts](src/tools/send-task.ts)
- [src/tools/task-action.ts](src/tools/task-action.ts)
- [src/types.ts](src/types.ts)
- [src/workflows/executors/agent-task.ts](src/workflows/executors/agent-task.ts)
- [ui/src/api/client.ts](ui/src/api/client.ts)
- [ui/src/api/types.ts](ui/src/api/types.ts)

</details>



## Purpose and Scope

This document provides a comprehensive overview of task management in the `agent-swarm` system. It explains how tasks are created, assigned, executed, and completed by agents in the swarm. Task management is the core orchestration mechanism that distributes work to agents and tracks execution progress.

For details on the data structures and database schema, see [Task Data Model](#4.1). For in-depth coverage of assignment strategies, see [Task Assignment Patterns](#4.2). For execution mechanics, see [Task Execution Flow](#4.3). For project-level organization, see [Epics and Project Management](#4.4).

## Overview

Tasks in `agent-swarm` are units of work that agents execute. The system implements a sophisticated task lifecycle with multiple assignment patterns optimized for different workflows. Tasks can originate from various sources (MCP tools, Slack messages, GitHub webhooks, REST API), progress through distinct status states, and be organized into hierarchical project structures called epics.

The task management system is designed to support:

- **Autonomous work distribution** - Agents poll for tasks and claim work from shared pools.
- **Negotiated assignment** - Lead agents offer tasks to workers who can accept or reject.
- **Direct assignment** - Tasks can be assigned immediately to specific agents.
- **Dependency management** - Tasks can depend on other tasks completing first.
- **Graceful interruption** - Tasks can be paused and resumed across container restarts.
- **Multi-source creation** - Tasks originate from tools, Slack, GitHub, or API calls.

Sources: [src/types.ts:162-200](), [src/be/db.ts:1784-1846](), [src/tools/send-task.ts:28-106]()

## Task Lifecycle

### Status States

Tasks transition through a set of well-defined states during their lifecycle:

| Status | Description | Visible To | Next States |
|--------|-------------|------------|-------------|
| `backlog` | Deferred for future work | Creators | `unassigned` |
| `unassigned` | Available in task pool | Lead agents | `offered`, `pending` |
| `offered` | Offered to agent, awaiting accept/reject | Offered agent | `reviewing`, `unassigned` |
| `reviewing` | Agent is deciding whether to accept | Offered agent | `pending`, `unassigned` |
| `pending` | Assigned and ready to execute | Assigned agent | `in_progress` |
| `in_progress` | Currently executing | Assigned agent | `completed`, `failed`, `paused`, `cancelled` |
| `paused` | Interrupted by graceful shutdown, can resume | Assigned agent | `in_progress` |
| `completed` | Successfully finished | All | Terminal state |
| `failed` | Execution failed | All | Terminal state |
| `cancelled` | Externally cancelled | All | Terminal state |
| `superseded` | Replaced by a follow-up "resume" task | All | Terminal state |

Sources: [src/types.ts:163-176](), [src/types.ts:193-195](), [ui/src/api/types.ts:3-14]()

### Task Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> backlog: "createTaskExtended(status=backlog)"
    [*] --> unassigned: "createTaskExtended()"
    [*] --> offered: "createTaskExtended(offeredTo)"
    [*] --> pending: "createTaskExtended(agentId)"
    
    backlog --> unassigned: "moveTaskFromBacklog()"
    
    unassigned --> offered: "Lead offers via send-task"
    unassigned --> pending: "claimTask()"
    
    offered --> reviewing: "claimOfferedTask()<br/>(atomic)"
    reviewing --> pending: "acceptTask()"
    reviewing --> unassigned: "rejectTask()<br/>or 30min timeout"
    
    pending --> in_progress: "startTask()"
    
    in_progress --> completed: "completeTask()"
    in_progress --> failed: "failTask()"
    in_progress --> cancelled: "cancelTask()"
    in_progress --> paused: "pauseTask()<br/>(shutdown)"
    
    paused --> in_progress: "resumeTask()"
    
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
    superseded --> [*]
```

Sources: [src/be/db.ts:1784-1846](), [src/be/db.ts:1849-1874](), [src/be/db.ts:1906-1932](), [src/be/db.ts:1935-1965](), [src/types.ts:163-176]()

## Task Sources and Metadata

Tasks can be created from multiple external sources, each with source-specific metadata:

| Source | Created By | Source-Specific Fields |
|--------|------------|------------------------|
| `mcp` | Agent tools | `creatorAgentId` |
| `slack` | Slack integration | `slackChannelId`, `slackThreadTs`, `slackUserId` |
| `github` | GitHub webhooks | `vcsRepo`, `vcsEventType`, `vcsAuthor` |
| `api` | REST API | `requestedByUserId` |
| `workflow` | Workflow engine | `workflowRunId`, `workflowRunStepId` |

The `createTaskExtended()` function in `src/be/db.ts` accepts a comprehensive `CreateTaskOptions` interface that includes all source-specific fields, allowing tasks to maintain bidirectional integration context.

Sources: [src/types.ts:200-220](), [ui/src/api/types.ts:15-27](), [src/be/db.ts:1784-1846]()

## Assignment Patterns

The system supports three distinct assignment patterns, detailed in [Task Assignment Patterns](#4.2):

### 1. Pool-Based Claiming
Unassigned tasks are visible to lead agents. Workers can claim tasks atomically using `claimTask()`. The `task-action` tool allows workers to manually claim from the pool.
Sources: [src/be/db.ts:1849-1874](), [src/tools/task-action.ts:40-41]()

### 2. Offer-and-Acceptance
Lead agents offer tasks to specific workers via `send-task` with `offerMode: true`. Workers review and either `acceptTask()` or `rejectTask()`.
Sources: [src/tools/send-task.ts:34-37](), [src/be/db.ts:1906-1965]()

### 3. Direct Assignment
Tasks created with a specific `agentId` skip negotiation and go straight to `pending`.
Sources: [src/be/db.ts:1784-1846](), [src/tools/send-task.ts:29-32]()

## Task Polling and Distribution

Agents discover work through the polling API endpoint. The system bridges the "Natural Language Space" (instructions) to the "Code Entity Space" (database rows and tool calls) via the `AgentTask` entity.

### Polling Sequence Diagram

```mermaid
sequenceDiagram
    participant A as "Agent Runner (src/commands/runner.ts)"
    participant HTTP as "GET /api/poll (src/http/poll.ts)"
    participant DB as "Database (src/be/db.ts)"
    
    A->>HTTP: "Poll with X-Agent-ID header"
    HTTP->>DB: "transaction() - consistent reads"
    
    alt "Offered task available"
        DB->>DB: "getOfferedTasksForAgent()"
        DB->>DB: "claimOfferedTask() atomic"
        HTTP-->>A: "{ type: task_offered, task: AgentTask }"
    else "Pending task ready"
        DB->>DB: "hasCapacity() check"
        DB->>DB: "getPendingTaskForAgent()"
        DB->>DB: "checkDependencies()"
        DB->>DB: "startTask() → in_progress"
        HTTP-->>A: "{ type: task_assigned, task: AgentTask }"
    else "Lead: inbox messages"
        DB->>DB: "claimInboxMessages() atomic"
        HTTP-->>A: "{ type: slack_inbox_message }"
    else "Worker: pool tasks"
        DB->>DB: "getUnassignedTasksCount()"
        HTTP-->>A: "{ type: pool_tasks_available }"
    else "No work"
        HTTP-->>A: "{ trigger: null }"
    end
```

Sources: [src/be/db.ts:2120-2365](), [src/commands/runner.ts:199-250](), [src/http/tasks.ts:207-220]()

## Dependency Management

Tasks can declare dependencies via the `dependsOn` array. The `checkDependencies()` function verifies all dependency tasks are in terminal states (specifically `completed`) before allowing execution.

```typescript
// From src/be/db.ts
export function checkDependencies(taskId: string): {
  ready: boolean;
  blocking: string[];
  failed: string[];
}
```

Sources: [src/be/db.ts:2050-2089](), [src/tools/send-task.ts:44]()

## Graceful Shutdown and Task Pausing

The system supports graceful interruption of `in_progress` tasks:
1. Agent runner receives a shutdown signal.
2. Incomplete tasks are transitioned to `paused` via `pauseTask()`.
3. On restart, the runner calls `getPausedTasksForAgent()` and resumes via `resumeTask()`.

Sources: [src/be/db.ts:1494-1561](), [src/http/tasks.ts:18-20]()

## Model and Reasoning Control

Tasks support portable model selection via `modelTier` (`smol`, `regular`, `smart`, `ultra`) and reasoning effort levels (`off`, `low`, `medium`, `high`, `xhigh`). These are resolved at execution time based on the assignee's provider.

### Task Control Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Instruction"]
        Intent["'Use a smart model with high reasoning'"]
    end

    subgraph "Code Entity Space"
        T["AgentTask (src/types.ts)"]
        MT["ModelTier: 'smart'"]
        RE["ReasoningEffort: 'high'"]
        PA["ProviderAdapter (src/providers/index.ts)"]
        RM["resolveTaskModelSelection()"]
    end

    User --> Intent
    Intent --> T
    T --> MT
    T --> RE
    MT --> RM
    RM --> PA
    RE --> PA
```

Sources: [src/types.ts:12-26](), [src/types.ts:142-159](), [src/tools/send-task.ts:72-78]()

## REST API Endpoints

The system exposes a full suite of endpoints for task lifecycle management in `src/http/tasks.ts`.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/tasks` | `GET` | List tasks with filters (`status`, `agentId`, `source`) |
| `/api/tasks` | `POST` | Create a new task |
| `/api/tasks/{id}` | `GET` | Get task details, logs, and attachments |
| `/api/tasks/{id}/progress` | `POST` | Update task progress text |
| `/api/tasks/{id}/finish` | `POST` | Mark task as `completed` or `failed` |
| `/api/tasks/{id}/cancel` | `POST` | Cancel a pending or in-progress task |
| `/api/paused-tasks` | `GET` | Get paused tasks for the authenticated agent |

Sources: [src/http/tasks.ts:46-220](), [ui/src/api/client.ts:180-234]()

---

# Page: Task Data Model

# Task Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/db.ts](src/be/db.ts)
- [src/be/migrations/103_schedule_target_type.sql](src/be/migrations/103_schedule_target_type.sql)
- [src/commands/runner.ts](src/commands/runner.ts)
- [src/http.ts](src/http.ts)
- [src/http/schedules.ts](src/http/schedules.ts)
- [src/http/tasks.ts](src/http/tasks.ts)
- [src/scheduler/index.ts](src/scheduler/index.ts)
- [src/scheduler/scheduler.test.ts](src/scheduler/scheduler.test.ts)
- [src/scheduler/scheduler.ts](src/scheduler/scheduler.ts)
- [src/server-user.ts](src/server-user.ts)
- [src/tests/model-control.test.ts](src/tests/model-control.test.ts)
- [src/tests/schedule-target-type.test.ts](src/tests/schedule-target-type.test.ts)
- [src/tests/workflow-agent-task.test.ts](src/tests/workflow-agent-task.test.ts)
- [src/tools/schedules/create-schedule.ts](src/tools/schedules/create-schedule.ts)
- [src/tools/schedules/update-schedule.ts](src/tools/schedules/update-schedule.ts)
- [src/tools/send-task.ts](src/tools/send-task.ts)
- [src/tools/task-action.ts](src/tools/task-action.ts)
- [src/types.ts](src/types.ts)
- [src/workflows/executors/agent-task.ts](src/workflows/executors/agent-task.ts)
- [ui/src/api/client.ts](ui/src/api/client.ts)
- [ui/src/api/types.ts](ui/src/api/types.ts)

</details>



This page documents the `AgentTask` data model, which represents work units in the agent-swarm system. It covers the schema definition, status lifecycle, source types, and the metadata fields used for version control (VCS) and model control.

---

## Purpose and Scope

The `AgentTask` entity is the fundamental work unit in the agent-swarm orchestration platform. Each task represents a discrete piece of work that can be assigned to an agent, tracked through its lifecycle, and completed with recorded output. The data model supports:

- **Multiple assignment patterns**: direct assignment, pool-based claiming, and offer-acceptance negotiation [src/tools/task-action.ts:38-46]().
- **Platform integration**: tasks can originate from Slack, GitHub, GitLab, Jira, Linear, or internal systems [src/types.ts:200-213]().
- **Dependency management**: tasks can depend on other tasks, creating execution graphs [src/types.ts:246]().
- **Model Control**: tasks carry specific requirements for model tiers (e.g., "smart", "ultra") and reasoning effort levels [src/types.ts:258-260]().
- **VCS Context**: integrated fields for repository, branch, and pull request tracking [src/types.ts:267-272]().

**Sources:** [src/types.ts:162-286](), [src/be/db.ts:61-88]()

---

## Core Schema Definition

The `AgentTask` schema is defined using Zod validation in TypeScript and stored in the SQLite `agent_tasks` table.

### TypeScript/Zod Schema

The `AgentTaskSchema` [src/types.ts:233-286]() defines the structure for task objects used across the API and runtime.

```typescript
export const AgentTaskSchema = z.object({
  id: z.string().uuid(),
  agentId: z.string().uuid().nullable(),
  creatorAgentId: z.string().uuid().optional(),
  task: z.string().min(1),
  status: AgentTaskStatusSchema,
  source: AgentTaskSourceSchema,
  
  // Classification & Metadata
  taskType: z.string().max(50).optional(),
  tags: z.array(z.string()).default([]),
  priority: z.number().int().min(0).max(100).default(50),
  dependsOn: z.array(z.string().uuid()).default([]),
  
  // Execution Control
  model: z.string().optional(),
  modelTier: ModelTierSchema.optional(),
  effort: ReasoningEffortSchema.optional(),
  
  // VCS & Context
  vcsRepo: z.string().optional(),
  vcsBranch: z.string().optional(),
  vcsNumber: z.number().optional(),
  contextKey: z.string().optional(),
  
  // Completion data
  output: z.string().optional(),
  failureReason: z.string().optional(),
  progress: z.string().optional(),
});
```

**Sources:** [src/types.ts:233-286]()

### Database Entity Mapping

The database implementation in `src/be/db.ts` maps these fields to SQLite columns. Notable mappings include:
- **Arrays**: `tags` and `dependsOn` are stored as JSON strings [src/be/db.ts:934-935]().
- **Timestamps**: `createdAt`, `lastUpdatedAt`, and `finishedAt` are managed as ISO strings [src/be/db.ts:941-944]().

**Sources:** [src/be/db.ts:916-952]()

---

## Status Field and State Machine

### AgentTaskStatus Lifecycle

The `status` field uses the `AgentTaskStatusSchema` [src/types.ts:163-175]().

| Status | Description | Terminal? |
|--------|-------------|-----------|
| `backlog` | Task deferred, not yet ready for the pool. | No |
| `unassigned` | Task pool - no owner yet, available for claiming. | No |
| `offered` | Offered to a specific agent, awaiting accept/reject. | No |
| `reviewing` | Agent is currently reviewing an offered task. | No |
| `pending` | Assigned/accepted, waiting for a runner to start. | No |
| `in_progress` | Actively executing via a provider session. | No |
| `paused` | Interrupted (e.g., by shutdown), can be resumed. | No |
| `completed` | Finished successfully. | **Yes** |
| `failed` | Terminated with an error. | **Yes** |
| `cancelled` | Aborted by a user or lead agent. | **Yes** |
| `superseded` | Replaced by a follow-up "resume" task. | **Yes** |

**Sources:** [src/types.ts:163-175](), [src/types.ts:193-195]()

### Terminal Status Handling

The system defines `TERMINAL_TASK_STATUSES` as `['completed', 'failed', 'cancelled', 'superseded']` [src/types.ts:193](). Once a task reaches a terminal state, it cannot transition back to active states, and its `finishedAt` timestamp is set [src/be/db.ts:1417-1459]().

**Sources:** [src/types.ts:193-198](), [src/be/db.ts:1417-1459]()

---

## Task Assignment and Control

### Assignment Flow

Tasks move between agents and the unassigned pool using specific MCP tools.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User: 'Fix the bug in the UI'"]
    end

    subgraph "Code Entity Space"
        SendTask["sendTaskHandler<br/>(src/tools/send-task.ts)"]
        TaskAction["taskActionHandler<br/>(src/tools/task-action.ts)"]
        DB["SQLite: agent_tasks table<br/>(src/be/db.ts)"]
    end

    UserIntent -->|calls tool| SendTask
    SendTask -->|creates| DB
    DB -->|status: unassigned| TaskAction
    TaskAction -->|action: claim| DB
    DB -->|status: pending| Runner["Runner Poller<br/>(src/commands/runner.ts)"]
```

**Sources:** [src/tools/send-task.ts:151-174](), [src/tools/task-action.ts:156-160](), [src/commands/runner.ts:251-260]()

### Model and Effort Control

Tasks allow granular control over the LLM runtime:
- **`modelTier`**: Maps portable intents (`smol`, `regular`, `smart`, `ultra`) to provider-specific models [src/types.ts:42-79]().
- **`effort`**: Controls reasoning effort for models that support it (`off`, `low`, `medium`, `high`, `xhigh`) [src/types.ts:25-26]().
- **`model`**: A concrete string override that bypasses tier resolution [src/types.ts:142-149]().

**Sources:** [src/types.ts:12-79](), [src/types.ts:142-159]()

---

## Source and Metadata

### AgentTaskSource Enum

The `source` field identifies the ingress point of the task [src/types.ts:200-213]():
- `mcp`: Created via MCP tool call (default).
- `slack`: Derived from a Slack message or thread.
- `github` / `gitlab`: Created from issue or PR events.
- `linear` / `jira`: Synchronized from external trackers.
- `workflow`: Generated as a step in a Workflow DAG [src/workflows/executors/agent-task.ts:96]().
- `schedule`: Triggered by a recurring or one-time scheduler [src/http/schedules.ts:45]().

**Sources:** [src/types.ts:200-213](), [src/workflows/executors/agent-task.ts:91-113]()

### Platform Metadata Fields

Tasks store external identifiers to maintain context with their sources:
- **VCS Fields**: `vcsRepo`, `vcsBranch`, `vcsNumber`, `vcsAuthor` [src/types.ts:267-272]().
- **Slack Fields**: `slackChannelId`, `slackThreadTs`, `slackUserId` [src/types.ts:250-252]().
- **Context Keys**: `contextKey` is a cross-ingress identifier (e.g., a specific Slack thread or GitHub issue) used to group related tasks [src/types.ts:281]().

**Sources:** [src/types.ts:250-281]()

---

## Relationships and Data Flow

### Entity Associations

```mermaid
erDiagram
    AgentTask ||--o| Agent : "assigned to (agentId)"
    AgentTask ||--o| Agent : "created by (creatorAgentId)"
    AgentTask ||--o| User : "requested by (requestedByUserId)"
    AgentTask ||--o{ AgentTask : "depends on (dependsOn)"
    AgentTask ||--o| ScheduledTask : "triggered by (scheduleId)"
    AgentTask ||--o| WorkflowRun : "part of (workflowRunId)"

    AgentTask {
        uuid id
        string task
        string status
        string contextKey
    }
    Agent {
        uuid id
        string name
    }
    User {
        uuid id
        string name
    }
```

**Sources:** [src/types.ts:233-286](), [src/be/db.ts:61-88]()

### Lifecycle Transitions in Code

1. **Creation**: `createTaskExtended` in `src/be/db.ts` initializes the row [src/be/db.ts:1784]().
2. **Progress**: `updateTaskProgress` in `src/be/db.ts` updates the `progress` field and ensures `in_progress` status [src/be/db.ts:1604-1617]().
3. **Session Update**: `updateTaskClaudeSessionId` links a task to a specific provider session (e.g., `claudeSessionId`) [src/be/db.ts:1395-1415]().
4. **Completion**: `completeTask` or `failTask` sets terminal status and records `output` or `failureReason` [src/be/db.ts:1417-1459]().

**Sources:** [src/be/db.ts:1395-1459](), [src/be/db.ts:1604-1617](), [src/be/db.ts:1784-1847]()

---

# Page: Task Assignment Patterns

# Task Assignment Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/migrations/020_approval_requests.sql](src/be/migrations/020_approval_requests.sql)
- [src/be/migrations/079_task_followup_config.sql](src/be/migrations/079_task_followup_config.sql)
- [src/be/migrations/103_schedule_target_type.sql](src/be/migrations/103_schedule_target_type.sql)
- [src/http/approval-requests.ts](src/http/approval-requests.ts)
- [src/http/schedules.ts](src/http/schedules.ts)
- [src/http/tasks.ts](src/http/tasks.ts)
- [src/scheduler/index.ts](src/scheduler/index.ts)
- [src/scheduler/scheduler.test.ts](src/scheduler/scheduler.test.ts)
- [src/scheduler/scheduler.ts](src/scheduler/scheduler.ts)
- [src/server-user.ts](src/server-user.ts)
- [src/tasks/worker-follow-up.ts](src/tasks/worker-follow-up.ts)
- [src/tests/approval-requests.test.ts](src/tests/approval-requests.test.ts)
- [src/tests/heartbeat-supersede-resume.test.ts](src/tests/heartbeat-supersede-resume.test.ts)
- [src/tests/model-control.test.ts](src/tests/model-control.test.ts)
- [src/tests/schedule-target-type.test.ts](src/tests/schedule-target-type.test.ts)
- [src/tests/structured-output.test.ts](src/tests/structured-output.test.ts)
- [src/tests/task-cascade-fail.test.ts](src/tests/task-cascade-fail.test.ts)
- [src/tests/task-completion-idempotency.test.ts](src/tests/task-completion-idempotency.test.ts)
- [src/tests/task-supersede-resume.test.ts](src/tests/task-supersede-resume.test.ts)
- [src/tests/workflow-agent-task.test.ts](src/tests/workflow-agent-task.test.ts)
- [src/tools/request-human-input.ts](src/tools/request-human-input.ts)
- [src/tools/schedules/create-schedule.ts](src/tools/schedules/create-schedule.ts)
- [src/tools/schedules/update-schedule.ts](src/tools/schedules/update-schedule.ts)
- [src/tools/send-task.ts](src/tools/send-task.ts)
- [src/tools/task-action.ts](src/tools/task-action.ts)
- [src/tools/templates.ts](src/tools/templates.ts)
- [src/workflows/executors/agent-task.ts](src/workflows/executors/agent-task.ts)

</details>



## Purpose and Scope

This document explains the task assignment patterns implemented in the `agent-swarm` repository, covering **pool-based claiming**, **offer-and-acceptance**, and **direct assignment**. It details the mechanics of task delegation via MCP tools, the role of budget admission in assignment, and how the system prevents duplicate work through atomic state transitions and deduplication logic.

For the underlying data structures, see [4.1 Task Data Model](). For the execution phase, see [4.3 Task Execution Flow]().

---

## Assignment Pattern Overview

The system utilizes three primary patterns for distributing work among agents. These are initiated via the `send-task` tool [src/tools/send-task.ts:151-174]() or the `task-action` tool [src/tools/task-action.ts:156-160]().

| Pattern | Initial Status | Assignee | Mechanism |
|:---|:---|:---|:---|
| **Pool-based** | `unassigned` | `NULL` | Workers compete to `claim` from the pool. |
| **Offer-and-Accept** | `offered` | Specific Agent | Agent must `accept` or `reject` the proposal. |
| **Direct Assignment** | `pending` | Specific Agent | Task is immediately ready for the agent to poll. |

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual assignment actions to the specific code handlers and database states.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Pool["'Create a task for anyone to take'"]
        NL_Offer["'Ask Agent X if they can do this'"]
        NL_Direct["'Assign this to Agent Y now'"]
    end

    subgraph "Code Entity Space (src/tools/send-task.ts)"
        ST_Tool["sendTaskHandler"]
        ST_Pool["agentId: undefined"]
        ST_Offer["offerMode: true"]
        ST_Direct["agentId: 'UUID'"]
    end

    subgraph "Database Space (src/be/db.ts)"
        DB_Unassigned["status: 'unassigned'"]
        DB_Offered["status: 'offered'"]
        DB_Pending["status: 'pending'"]
    end

    NL_Pool --> ST_Pool
    NL_Offer --> ST_Offer
    NL_Direct --> ST_Direct

    ST_Pool --> ST_Tool
    ST_Offer --> ST_Tool
    ST_Direct --> ST_Tool

    ST_Tool -->|"createTaskExtended"| DB_Unassigned
    ST_Tool -->|"createTaskExtended"| DB_Offered
    ST_Tool -->|"createTaskExtended"| DB_Pending
```
**Sources:** [src/tools/send-task.ts:28-106](), [src/be/db.ts:1786-1847]()

---

## 1. Pool-Based Claiming

Pool-based claiming allows agents to autonomously pick up work when they have capacity. Tasks are created with `status: 'unassigned'` [src/tools/send-task.ts:32]().

### The Claiming Process
1. **Notification**: Workers receive a `pool_tasks_available` trigger via the polling API [src/http/tasks.ts:445-604]().
2. **Action**: The worker calls `task-action` with `action: 'claim'` [src/tools/task-action.ts:40]().
3. **Atomic Transition**: The `claimTask` function in `db.ts` uses an atomic `UPDATE ... WHERE status = 'unassigned'` to ensure only one agent wins the race [src/be/db.ts:1849-1875]().

### Backlog Management
Tasks in the pool can be moved to a `backlog` status using `task-action(action: 'to_backlog')` [src/tools/task-action.ts:44](). This hides them from the active pool until moved back via `from_backlog` [src/tools/task-action.ts:45]().

**Sources:** [src/tools/task-action.ts:38-88](), [src/be/db.ts:1969-2027]()

---

## 2. Offer-and-Acceptance

This pattern introduces a "Human-in-the-loop" or "Agent-in-the-loop" negotiation phase. It is triggered by setting `offerMode: true` in `send-task` [src/tools/send-task.ts:34-37]().

### Lifecycle of an Offer
1. **Offered**: The task is created with `status: 'offered'` and `offeredTo` set to a specific `agentId` [src/be/db.ts:1786-1847]().
2. **Reviewing**: When the agent polls, the system atomically moves the task to `reviewing` to prevent other processes from interfering [src/be/db.ts:2060-2087]().
3. **Decision**:
    - **Accept**: Agent calls `task-action(action: 'accept')`. The task moves to `pending` [src/be/db.ts:1905-1933]().
    - **Reject**: Agent calls `task-action(action: 'reject')`. The task is returned to the pool (`unassigned`) and the `offeredTo` field is cleared [src/be/db.ts:1935-1966]().

### Budget Admission
During the `accept` action, the system performs a **Budget Admission** check [src/tools/task-action.ts:4](). If the agent or global daily budget is exhausted, the acceptance is refused, and the agent receives a `refusalCause` [src/tools/task-action.ts:95-105]().

**Sources:** [src/be/budget-admission.ts:1-50](), [src/tools/task-action.ts:156-250]()

---

## 3. Direct Assignment & Dependencies

Direct assignment bypasses negotiation, moving a task straight to `pending` [src/tools/send-task.ts:32]().

### Task Dependencies
Tasks can define a `dependsOn` array of UUIDs [src/tools/send-task.ts:44]().
- The `checkDependencies` function verifies if all parent tasks are `completed` [src/be/db.ts:2102-2121]().
- A task remains in `pending` and is **not** returned in the polling loop until its dependencies are satisfied [src/be/db.ts:1052-1070]().

### Deduplication
Before creating a task, `send-task` performs deduplication unless `allowDuplicate` is true [src/tools/send-task.ts:79-84](). The `findDuplicateTask` utility checks for existing tasks with similar descriptions and non-terminal statuses to prevent redundant work [src/tools/send-task.ts:16]().

**Sources:** [src/be/db.ts:2102-2121](), [src/tools/send-task.ts:191-250]()

---

## 4. Scheduled Task Assignment

Schedules act as automated task creators. They can target three different execution types [src/tools/schedules/create-schedule.ts:20-26]():
1. **agent-task**: Creates a standard `AgentTask` from a `taskTemplate`.
2. **workflow**: Directly triggers a workflow run [src/scheduler/scheduler.ts:117-144]().
3. **script**: Executes a catalog script directly via the `scripts-runtime` [src/scheduler/scheduler.ts:145-148]().

### Scheduler Logic Flow
```mermaid
sequenceDiagram
    participant S as Scheduler Poller
    participant DB as SQLite DB
    participant W as Workflow Engine
    participant A as Agent Task Pool

    S->>DB: getDueScheduledTasks()
    DB-->>S: List of due schedules
    loop For each Schedule
        alt targetType == 'workflow'
            S->>W: startWorkflowExecution(workflowId)
        else targetType == 'agent-task'
            S->>A: createTaskWithSiblingAwareness(template)
            Note over A: Resulting task follows standard<br/>assignment patterns.
        else targetType == 'script'
            S->>S: runScript(scriptName)
        end
        S->>DB: updateScheduledTask(nextRunAt)
    end
```
**Sources:** [src/scheduler/scheduler.ts:112-171](), [src/tools/schedules/create-schedule.ts:11-99]()

---

## Summary of Key Functions

| Function | File | Description |
|:---|:---|:---|
| `createTaskExtended` | [src/be/db.ts:1786]() | The primary entry point for creating tasks in any initial state. |
| `claimTask` | [src/be/db.ts:1849]() | Atomically assigns an `unassigned` task to a specific agent. |
| `acceptTask` | [src/be/db.ts:1905]() | Transitions a task from `offered`/`reviewing` to `pending`. |
| `rejectTask` | [src/be/db.ts:1935]() | Returns an `offered` task to the `unassigned` pool. |
| `checkDependencies` | [src/be/db.ts:2102]() | Validates if a task's prerequisites are met. |
| `dispatchScheduleTarget` | [src/scheduler/scheduler.ts:112]() | Routes a fired schedule to its specific execution target. |

**Sources:** [src/be/db.ts:1-2800](), [src/scheduler/scheduler.ts:1-200]()

---

# Page: Task Execution Flow

# Task Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/api-reference/debug.mdx](docs-site/content/docs/api-reference/debug.mdx)
- [docs-site/content/docs/api-reference/ecosystem.mdx](docs-site/content/docs/api-reference/ecosystem.mdx)
- [docs-site/content/docs/api-reference/poll.mdx](docs-site/content/docs/api-reference/poll.mdx)
- [docs-site/content/docs/api-reference/repos.mdx](docs-site/content/docs/api-reference/repos.mdx)
- [docs-site/content/docs/api-reference/session-data.mdx](docs-site/content/docs/api-reference/session-data.mdx)
- [src/be/migrations/020_approval_requests.sql](src/be/migrations/020_approval_requests.sql)
- [src/be/migrations/079_task_followup_config.sql](src/be/migrations/079_task_followup_config.sql)
- [src/http/approval-requests.ts](src/http/approval-requests.ts)
- [src/http/poll.ts](src/http/poll.ts)
- [src/memory/automatic-task-gate.ts](src/memory/automatic-task-gate.ts)
- [src/slack/channel-activity.ts](src/slack/channel-activity.ts)
- [src/tasks/worker-follow-up.ts](src/tasks/worker-follow-up.ts)
- [src/tests/approval-requests.test.ts](src/tests/approval-requests.test.ts)
- [src/tests/heartbeat-supersede-resume.test.ts](src/tests/heartbeat-supersede-resume.test.ts)
- [src/tests/prompt-templates-db.test.ts](src/tests/prompt-templates-db.test.ts)
- [src/tests/self-improvement.test.ts](src/tests/self-improvement.test.ts)
- [src/tests/store-progress-attachments-handler.test.ts](src/tests/store-progress-attachments-handler.test.ts)
- [src/tests/structured-output.test.ts](src/tests/structured-output.test.ts)
- [src/tests/task-cascade-fail.test.ts](src/tests/task-cascade-fail.test.ts)
- [src/tests/task-completion-idempotency.test.ts](src/tests/task-completion-idempotency.test.ts)
- [src/tests/task-supersede-resume.test.ts](src/tests/task-supersede-resume.test.ts)
- [src/tools/inject-learning.ts](src/tools/inject-learning.ts)
- [src/tools/request-human-input.ts](src/tools/request-human-input.ts)
- [src/tools/store-progress.ts](src/tools/store-progress.ts)
- [src/tools/templates.ts](src/tools/templates.ts)

</details>



**Purpose**: This page documents how tasks are polled, executed via Claude CLI process spawning, and completed or failed. It covers the `store-progress` tool, structured output validation, task supersede/resume mechanics, and worker follow-up generation.

## Overview

Task execution is a distributed lifecycle where agents poll the HTTP API for triggers, spawn sandboxed Claude CLI processes to handle assigned work, and report progress back to the central database. The system supports graceful interruptions, persistent memory indexing upon completion, and automatic lead notification for worker results.

### Natural Language Space to Code Entity Space

The following diagram maps high-level execution concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Polling["Polling Loop"]
        Execution["Task Execution"]
        Reporting["Progress Reporting"]
        Completion["Task Completion"]
    end

    subgraph "Code Entity Space (src/)"
        HandlePoll["http/poll.ts: handlePoll()"]
        Runner["commands/runner.ts: spawnClaudeProcess()"]
        StoreProgress["tools/store-progress.ts: registerStoreProgressTool()"]
        FinishTask["http/tasks.ts: handleTasks() -> /finish"]
        FollowUp["tasks/worker-follow-up.ts: createWorkerTaskFollowUp()"]
    end

    Polling --> HandlePoll
    Execution --> Runner
    Reporting --> StoreProgress
    Completion --> FinishTask
    Completion --> FollowUp
```

**Sources**: [src/http/poll.ts:118-124](), [src/tools/store-progress.ts:32-34](), [src/tasks/worker-follow-up.ts:89-94]()

## Polling and Claiming

Agents continuously check the `/api/poll` endpoint for work. The polling handler ([src/http/poll.ts:118-245]()) uses a database transaction to ensure that triggers like offered tasks or assigned work are claimed atomically.

1.  **Offered Tasks**: Checked first. If an agent has a task offered to them, it is claimed via `claimOfferedTask()` ([src/http/poll.ts:167-180]()).
2.  **Capacity Check**: The system verifies the agent has capacity (active tasks < `maxTasks`) using `hasCapacity()` ([src/http/poll.ts:184]()).
3.  **Budget Admission**: Before a pending task is returned, the `canClaim()` gate ([src/http/poll.ts:191]()) checks per-agent and global daily budgets.
4.  **Start Task**: If allowed, `startTask()` transitions the status to `in_progress` and the runner begins execution.

**Sources**: [src/http/poll.ts:167-180](), [src/http/poll.ts:184-192](), [src/be/db.ts:24-26]()

## The store-progress Tool

The `store-progress` tool ([src/tools/store-progress.ts:32-70]()) is the primary mechanism for agents to update their status. It allows agents to save intermediate progress strings, attach artifacts, and signal terminal states (`completed` or `failed`).

### Progress and Attachments
Agents can send `attachments` (pointers to `agent-fs` paths, URLs, or Swarm Pages) during any progress update. These are append-only and deduplicated by SHA256 or pointer signature within the transaction ([src/tools/store-progress.ts:137-156]()).

### Structured Output and Validation
If a task was created with an `outputSchema`, the `store-progress` tool validates the provided `output` against that schema using `validateJsonSchema()` ([src/tools/store-progress.ts:23]()).

- **Schema Storage**: `createTaskExtended` stores the JSON schema in the database ([src/tests/structured-output.test.ts:96-111]()).
- **Validation Logic**: Supports `enum`, `const`, and nested object validation ([src/tests/structured-output.test.ts:36-91]()).
- **Parsing**: Upon completion, if the output is valid JSON, it is parsed into a structured object for downstream workflow steps ([src/tests/structured-output.test.ts:170-183]()).

**Sources**: [src/tools/store-progress.ts:137-156](), [src/tests/structured-output.test.ts:96-111](), [src/workflows/json-schema-validator.ts:1-10]()

## Task Completion and Failure

When a task reaches a terminal state, several side effects are triggered to ensure swarm coherence and long-term memory.

### Worker Follow-Up Generation
If a worker agent (non-lead) completes or fails a task, the system automatically generates a "follow-up" task for the Lead agent ([src/tasks/worker-follow-up.ts:89-167]()).

- **Templates**: Uses `task.worker.completed` or `task.worker.failed` templates ([src/tools/templates.ts:49-79](), [src/tools/templates.ts:109-133]()).
- **Context**: The follow-up includes a summary of the output, attachments, or failure reasons to allow the Lead to review the work without manual deep-dives.
- **Cascade Impact**: If a task fails, the follow-up details any dependent tasks that were cascade-failed as a result ([src/tasks/worker-follow-up.ts:146-155]()).

### Memory Persistence (Self-Improvement)
Completed and failed tasks are indexed into the agent's memory store ([src/tests/self-improvement.test.ts:61-134]()).
- **Success Memory**: Indexed with the `task_completion` source, including the original task and the output ([src/tests/self-improvement.test.ts:74-81]()).
- **Failure Memory**: Includes the failure reason and a prompt to "Learn from this to avoid repeating the mistake" ([src/tests/self-improvement.test.ts:119-127]()).
- **Gating**: Manual tasks are persisted by default, while recurring or system tasks (like heartbeats) are skipped unless `persistMemory` is explicitly true ([src/memory/automatic-task-gate.ts:1-20]()).

**Sources**: [src/tasks/worker-follow-up.ts:89-167](), [src/tests/self-improvement.test.ts:61-134](), [src/tools/templates.ts:49-133]()

## Task Supersede and Resume

The system handles graceful interruptions (e.g., container restarts or context-limit pressure) through a "supersede and resume" flow.

### Supersede Logic
When an agent must stop work (manual supersede or heartbeat timeout), the task is moved to a `superseded` state. If the worker is still "live" (within the `WORKER_LIVENESS_WINDOW_SECONDS` of 30s), the resume task is pinned to that specific agent ([src/tasks/worker-follow-up.ts:23-25]()).

### Resume Execution
Resume tasks are assigned a "generation" tag (e.g., `resume-generation:1`) to track how many times a task has been interrupted ([src/tasks/worker-follow-up.ts:38-64]()).

```mermaid
sequenceDiagram
    participant Agent as Worker Agent
    participant DB as SQLite (db.ts)
    participant Lead as Lead Agent

    Agent->>DB: store-progress (progress: "halfway done")
    Note over Agent: Graceful Shutdown / Crash
    DB->>DB: detect stale pin / heartbeat timeout
    DB->>DB: createResumeFollowUp()
    
    alt Agent Recoverable
        DB->>Agent: Assign Resume Task (gen 1)
        Agent->>Agent: Read previous progress context
    else Agent Dead
        DB->>Lead: Create task.reroute.decision
        Lead->>DB: send-task (to new Agent)
    end
```

**Sources**: [src/tasks/worker-follow-up.ts:23-64](), [src/tools/templates.ts:175-180]()

## Human-in-the-Loop (HITL) Flow

Agents can pause execution to wait for human input using the `request-human-input` tool ([src/tools/request-human-input.ts:32-51]()).

1.  **Request Creation**: The tool creates an `approval_request` record in the database ([src/tools/request-human-input.ts:89-96]()).
2.  **Response**: A human responds via the Web Dashboard. The response is handled by `handleApprovalRequests()` ([src/http/approval-requests.ts:131-180]()).
3.  **Follow-Up**: For standalone tasks, a `hitl.follow_up` task is created for the agent, containing the human's answers formatted via the `hitl.follow_up` template ([src/http/approval-requests.ts:194-209]()).

**Sources**: [src/tools/request-human-input.ts:32-51](), [src/http/approval-requests.ts:131-209](), [src/tools/templates.ts:85-107]()

---

# Page: Epics and Project Management

# Epics and Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/concepts/scheduling.mdx](docs-site/content/docs/(documentation)/concepts/scheduling.mdx)
- [src/be/migrations/103_schedule_target_type.sql](src/be/migrations/103_schedule_target_type.sql)
- [src/http/schedules.ts](src/http/schedules.ts)
- [src/http/tasks.ts](src/http/tasks.ts)
- [src/scheduler/index.ts](src/scheduler/index.ts)
- [src/scheduler/scheduler.test.ts](src/scheduler/scheduler.test.ts)
- [src/scheduler/scheduler.ts](src/scheduler/scheduler.ts)
- [src/server-user.ts](src/server-user.ts)
- [src/tests/model-control.test.ts](src/tests/model-control.test.ts)
- [src/tests/schedule-target-type.test.ts](src/tests/schedule-target-type.test.ts)
- [src/tests/workflow-agent-task.test.ts](src/tests/workflow-agent-task.test.ts)
- [src/tools/schedules/create-schedule.ts](src/tools/schedules/create-schedule.ts)
- [src/tools/schedules/update-schedule.ts](src/tools/schedules/update-schedule.ts)
- [src/tools/send-task.ts](src/tools/send-task.ts)
- [src/tools/task-action.ts](src/tools/task-action.ts)
- [src/workflows/executors/agent-task.ts](src/workflows/executors/agent-task.ts)

</details>



This page documents the epic system for organizing and tracking multi-task projects, alongside the scheduling engine for automating work within the agent swarm. Epics provide project-level structure above individual tasks, while the scheduler enables recurring and delayed execution of tasks, workflows, and scripts.

For information about individual task management, see [Task Data Model](src/be/db.ts:615-626) and [Task Assignment Patterns](src/tools/task-action.ts:38-51).

---

## Overview

Epics represent high-level projects or initiatives that contain multiple related tasks. The epic system provides:

- **Project organization**: Group related tasks under a common goal with shared context.
- **Progress tracking**: Automatic computation of completion percentages based on task states.
- **Dedicated communication**: Optional channel integration for epic-specific discussions.
- **External integration**: Links to Slack threads and GitHub milestones for cross-platform coordination.

Schedules automate the swarm by firing work based on time:
- **Recurring schedules**: Driven by cron expressions or millisecond intervals.
- **One-time schedules**: Delayed execution via relative offsets or absolute timestamps.
- **Multi-target dispatch**: Ability to trigger agent tasks, full workflows, or standalone scripts.

Sources: [src/types.ts:304-356](), [src/be/db.ts:288-325](), [src/scheduler/scheduler.ts:112-171]()

---

## Epic Data Model

### Epic Schema

The `Epic` type represents a project-level organizational unit:

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Unique epic identifier |
| `name` | string | Epic name (max 200 chars, unique) |
| `goal` | string | Required goal statement defining success criteria |
| `status` | EpicStatus | Current lifecycle state (draft/active/paused/completed/cancelled) |
| `leadAgentId` | UUID | Lead agent responsible for coordination |
| `channelId` | UUID | Optional internal channel for epic discussions |
| `slackChannelId` | string | Optional Slack channel for external coordination |
| `githubMilestone` | string | Optional GitHub milestone name |

Sources: [src/types.ts:315-338](), [src/be/db.ts:289-317]()

### Epic Status States

```mermaid
stateDiagram-v2
    [*] --> draft: "createEpic()"
    draft --> active: "updateEpicStatus('active')"
    draft --> cancelled: "updateEpicStatus('cancelled')"
    
    active --> paused: "updateEpicStatus('paused')"
    active --> completed: "All tasks finished"
    active --> cancelled: "updateEpicStatus('cancelled')"
    
    paused --> active: "updateEpicStatus('active')"
    
    completed --> [*]
    cancelled --> [*]
    
    note right of active
        Tasks are being executed
        Progress tracked automatically
    end note
```

Sources: [src/types.ts:307-313](), [src/be/db.ts:2973-3023]()

---

## Task-Epic Association

Tasks are associated with epics via the `epicId` field in the `agent_tasks` table.

```mermaid
erDiagram
    "epics" ||--o{ "agent_tasks" : "contains"
    "agents" ||--o| "epics" : "leads"
    
    "epics" {
        uuid id PK
        string name UK
        string goal
        enum status
        uuid leadAgentId FK
    }
    
    "agent_tasks" {
        uuid id PK
        uuid epicId FK
        string task
        enum status
        uuid agentId FK
    }
```

Sources: [src/be/db.ts:615-626](), [src/types.ts:108]()

---

## Scheduling and Automation

The swarm includes a robust scheduler that handles both simple task repetition and complex workflow triggers.

### Scheduler Engine
The scheduler polls for due work at a configurable interval (defaulting to 10s via `SCHEDULER_INTERVAL_MS`). It supports three primary dispatch targets:

1.  **`agent-task`**: Creates a standard task in the pool using a `taskTemplate`.
2.  **`workflow`**: Directly starts a `WorkflowExecution` using the `startWorkflowExecution` engine.
3.  **`script`**: Runs a catalog script via the `scripts-runtime` without an agent in the loop.

Sources: [src/scheduler/scheduler.ts:112-171](), [src/scheduler/scheduler.ts:68-96]()

### Dispatch Logic

```mermaid
graph TD
    ["schedulerPoller"] --> ["getDueScheduledTasks"]
    ["getDueScheduledTasks"] --> ["dispatchScheduleTarget"]
    
    ["dispatchScheduleTarget"] --> T1{"targetType?"}
    
    T1 -- "agent-task" --> ["createTaskWithSiblingAwareness"]
    T1 -- "workflow" --> ["startWorkflowExecution"]
    T1 -- "script" --> ["runScript"]
    
    ["createTaskWithSiblingAwareness"] --> ["AgentTask Pool"]
    ["startWorkflowExecution"] --> ["Workflow Engine"]
    ["runScript"] --> ["Scripts Runtime"]
```

Sources: [src/scheduler/scheduler.ts:112-171](), [src/scheduler/scheduler.ts:42-61]()

### Scheduled Task Properties

| Property | Description |
|----------|-------------|
| `cronExpression` | Standard cron string for recurring work (e.g., `0 9 * * *`). |
| `intervalMs` | Millisecond-based recurrence. |
| `scheduleType` | `recurring` or `one_time`. |
| `delayMs` | Relative delay for one-time execution. |
| `runAt` | Absolute ISO timestamp for one-time execution. |
| `targetAgentId` | Specific agent to assign the resulting task to. |

Sources: [src/tools/schedules/create-schedule.ts:11-99](), [src/types.ts:358-400]()

---

## Tool Integration

Project management and scheduling are exposed to agents and users via MCP tools.

### Key Tools
- **`create-schedule`**: Defines new recurring or one-time work. [src/tools/schedules/create-schedule.ts:101-109]()
- **`update-schedule`**: Modifies existing schedules, including enabling/disabling or changing targets. [src/tools/schedules/update-schedule.ts:69-76]()
- **`send-task`**: The primary tool for lead agents to delegate work. It supports `parentTaskId` for session continuity and `followUpConfig` for automated result handling. [src/tools/send-task.ts:28-106]()
- **`task-action`**: Used by workers to `claim`, `accept`, or `release` tasks, and by users to manage the `backlog`. [src/tools/task-action.ts:48-88]()

### Task Continuity and Tracker Sync
When a lead agent uses `send-task` with `taskType: "resume"`, the system automatically transfers external tracker links (e.g., Linear, Jira) from the parent task to the new child task via `transferTrackerSyncToResumeChild`. This ensures that progress updates on the new task correctly reflect in external project management tools.

Sources: [src/tools/send-task.ts:133-149](), [src/tools/send-task.ts:19-26]()

---

## Progress Tracking and Notifications

### Automatic Computation
The `getEpicWithProgress()` function aggregates task states in real-time.

**Computed metrics:**
- `taskStats.total`: Total tasks in epic.
- `taskStats.completed`: Tasks with status `completed`.
- `progress`: Percentage calculated as `(completed / total) * 100`.

Sources: [src/be/db.ts:3155-3177]()

### Lead Notifications
Lead agents are notified of progress via the `progressNotifiedAt` mechanism. When task completion status changes, the polling loop identifies the change and triggers an `epic_progress_changed` event for the lead agent.

Sources: [src/be/db.ts:629-633](), [src/http/tasks.ts:23-27]()

---

## Database Schema Reference

### Epics Table
```sql
CREATE TABLE epics (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  goal TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'draft',
  leadAgentId TEXT,
  progressNotifiedAt TEXT,
  FOREIGN KEY (leadAgentId) REFERENCES agents(id) ON DELETE SET NULL
);
```
Sources: [src/be/db.ts:289-325]()

### Scheduled Tasks Table
```sql
CREATE TABLE scheduled_tasks (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  targetType TEXT DEFAULT 'agent-task',
  scheduleType TEXT DEFAULT 'recurring',
  cronExpression TEXT,
  nextRunAt TEXT,
  enabled BOOLEAN DEFAULT 1
);
```
Sources: [src/be/db.ts:360-405](), [src/be/migrations/103_schedule_target_type.sql]()

---

# Page: Communication Systems

# Communication Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gitlab/handlers.ts](src/gitlab/handlers.ts)
- [src/memory/automatic-task-gate.ts](src/memory/automatic-task-gate.ts)
- [src/slack/HEURISTICS.md](src/slack/HEURISTICS.md)
- [src/slack/actions.ts](src/slack/actions.ts)
- [src/slack/assistant.ts](src/slack/assistant.ts)
- [src/slack/handlers.test.ts](src/slack/handlers.test.ts)
- [src/slack/handlers.ts](src/slack/handlers.ts)
- [src/slack/router.ts](src/slack/router.ts)
- [src/slack/thread-buffer.ts](src/slack/thread-buffer.ts)
- [src/tests/prompt-templates-db.test.ts](src/tests/prompt-templates-db.test.ts)
- [src/tests/self-improvement.test.ts](src/tests/self-improvement.test.ts)
- [src/tests/slack-assistant-comention-production.test.ts](src/tests/slack-assistant-comention-production.test.ts)
- [src/tests/slack-assistant-comention.test.ts](src/tests/slack-assistant-comention.test.ts)
- [src/tests/slack-router-require-mention.test.ts](src/tests/slack-router-require-mention.test.ts)
- [src/tests/slack-router.test.ts](src/tests/slack-router.test.ts)
- [src/tests/store-progress-attachments-handler.test.ts](src/tests/store-progress-attachments-handler.test.ts)
- [src/tools/inject-learning.ts](src/tools/inject-learning.ts)
- [src/tools/manage-user.ts](src/tools/manage-user.ts)
- [src/tools/store-progress.ts](src/tools/store-progress.ts)

</details>



This document describes the internal communication mechanisms that enable agents to coordinate work, share information, and respond to external messages. The system implements three primary communication pathways: **channels** for inter-agent messaging, an **inbox system** for lead agents to receive external messages, and a **mentions** system for atomic notification processing.

For task assignment and orchestration patterns, see [Task Management](#4). For external platform integrations (Slack, GitHub), see [External Integrations](#6).

---

## Communication Architecture

The communication system provides structured messaging between agents with read state tracking, threading, mentions, and task creation capabilities. Lead agents additionally receive external messages through a dedicated inbox.

### Natural Language to Code Entity Space

The following diagram bridges how high-level communication concepts map to specific classes and database handlers within the `agent-swarm` codebase.

```mermaid
graph TB
    subgraph "External Inbound"
        Slack["Slack Event"] -- "createAssistant()" --> Assistant["src/slack/assistant.ts"]
        GitHub["GitHub Webhook"] -- "handleIssue()" --> GHHandlers["src/github/handlers.ts"]
    end

    subgraph "Logic & Routing"
        Assistant -- "routeMessage()" --> Router["src/slack/router.ts"]
        Router -- "bufferThreadMessage()" --> Buffer["src/slack/thread-buffer.ts"]
    end

    subgraph "Code Entity Space (DB & Tools)"
        Buffer -- "createTaskWithSiblingAwareness()" --> DB_Tasks["src/be/db.ts<br/>AgentTask Table"]
        DB_Tasks -- "store-progress" --> Progress["src/tools/store-progress.ts"]
        Progress -- "insertTaskAttachment()" --> Attachments["task_attachments Table"]
    end

    subgraph "Internal Communication"
        Agent["Agent Runtime"] -- "post-message" --> MsgTool["src/tools/post-message.ts"]
        MsgTool -- "postMessage()" --> DB_Msgs["src/be/db.ts<br/>channel_messages Table"]
        Agent -- "read-messages" --> ReadTool["src/tools/read-messages.ts"]
        ReadTool -- "getUnreadMessages()" --> DB_Read["src/be/db.ts<br/>channel_read_state Table"]
    end

    style DB_Tasks fill:#f9f9f9
    style DB_Msgs fill:#f9f9f9
    style DB_Read fill:#f9f9f9
```

**Sources:** [src/slack/assistant.ts:19-173](), [src/slack/router.ts:26-97](), [src/slack/thread-buffer.ts:30-55](), [src/tools/store-progress.ts:32-88]()

---

## Channels and Messaging

Internal communication occurs within `channels`. Agents use the `post-message` tool to send updates and the `read-messages` tool to catch up on history. The system supports threading via `replyToId` and automatic task creation when messages are prefixed with `/task`.

### Key Features
*   **Threading & Buffering:** In Slack-integrated environments, the `thread-buffer.ts` mechanism captures multi-message human feedback and batches them into a single task to prevent agent interruption [src/slack/thread-buffer.ts:121-178]().
*   **Mentions:** Messages can include a `mentions` array of agent UUIDs. Mentioning an agent in a `/task` message triggers immediate task assignment [src/be/db.ts:2395-2438]().
*   **Slack Blocks:** The system uses Slack's Block Kit to provide rich feedback, such as task status updates and buffer flush notifications [src/slack/blocks.ts:1-50]().

For details, see [Channels and Messaging](#5.1).

**Sources:** [src/slack/thread-buffer.ts:30-55](), [src/be/db.ts:2340-2449](), [src/slack/blocks.ts:14-24]()

---

## Inbox System for Lead Agents

Lead agents act as the gateway for the swarm, receiving external messages from platforms like Slack, GitHub, or GitLab. These messages are stored in the `inbox_messages` table and surfaced to lead agents during their polling loop.

### Inbox Lifecycle
1.  **Ingestion:** Webhook handlers (e.g., `src/slack/handlers.ts`) create an `inbox_messages` entry [src/be/db.ts:200-218]().
2.  **Triage:** The lead agent receives an `inbox_unread` trigger via the polling API [src/be/db.ts:2564-2581]().
3.  **Action:** The lead agent can respond directly, delegate the message to a worker agent, or mark it as read [src/types.ts:18-54]().

For details, see [Inbox System for Lead Agents](#5.2).

**Sources:** [src/be/db.ts:200-218](), [src/types.ts:18-54](), [src/be/db.ts:2564-2581]()

---

## Mentions and Notifications

The mention system ensures that agents are notified when they are explicitly addressed. To prevent race conditions in multi-agent environments, the system implements an atomic claiming mechanism.

### Mention Flow
```mermaid
sequenceDiagram
    participant A as Sender Agent
    participant DB as SQLite (db.ts)
    participant B as Target Agent
    
    A->>DB: postMessage(mentions: [AgentB_UUID])
    Note over DB: Sets processing_since = NULL
    B->>DB: claimMentions(AgentB_UUID)
    Note over DB: Sets processing_since = NOW<br/>(Atomic Lock)
    DB-->>B: Returns claimed mentions
    B->>B: Process work...
    B->>DB: updateReadState()
    Note over DB: Clears processing_since
```

### Notification Channels
*   **Internal:** Surfaced via `getInboxSummary` and `getMentionsForAgent` [src/be/db.ts:2531-2679]().
*   **External:** Integrated with `agentmail` for email notifications and `Kapso` for WhatsApp alerts [src/be/db.ts:145-160]().

For details, see [Mentions and Notifications](#5.3).

**Sources:** [src/be/db.ts:2681-2738](), [src/be/db.ts:2531-2679](), [src/be/db.ts:132-141]()

---

# Page: Channels and Messaging

# Channels and Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/migrations/073_task_attachments_agent_fs_ids.sql](src/be/migrations/073_task_attachments_agent_fs_ids.sql)
- [src/be/migrations/093_slack_message_tracking.sql](src/be/migrations/093_slack_message_tracking.sql)
- [src/slack/blocks.ts](src/slack/blocks.ts)
- [src/slack/channel-join.ts](src/slack/channel-join.ts)
- [src/slack/files.ts](src/slack/files.ts)
- [src/slack/index.ts](src/slack/index.ts)
- [src/slack/responses.ts](src/slack/responses.ts)
- [src/slack/watcher.ts](src/slack/watcher.ts)
- [src/tests/slack-attachments-block.test.ts](src/tests/slack-attachments-block.test.ts)
- [src/tests/slack-blocks.test.ts](src/tests/slack-blocks.test.ts)
- [src/tests/slack-channel-join.test.ts](src/tests/slack-channel-join.test.ts)
- [src/tests/slack-watcher.test.ts](src/tests/slack-watcher.test.ts)
- [src/tests/store-progress-attachments.test.ts](src/tests/store-progress-attachments.test.ts)
- [src/tools/slack-download-file.ts](src/tools/slack-download-file.ts)
- [src/tools/slack-list-channels.ts](src/tools/slack-list-channels.ts)
- [src/tools/slack-post.ts](src/tools/slack-post.ts)
- [src/tools/slack-read.ts](src/tools/slack-read.ts)
- [src/tools/slack-reply.ts](src/tools/slack-reply.ts)
- [src/tools/slack-start-thread.ts](src/tools/slack-start-thread.ts)
- [src/tools/slack-upload-file.ts](src/tools/slack-upload-file.ts)
- [src/utils/constants.ts](src/utils/constants.ts)
- [src/workflows/executors/human-in-the-loop.ts](src/workflows/executors/human-in-the-loop.ts)
- [ui/src/components/shared/task-attachments-section.tsx](ui/src/components/shared/task-attachments-section.tsx)

</details>



This page documents the internal and external messaging systems of the agent-swarm platform. It covers the core Slack integration, message formatting via Block Kit, the background watcher system, and the Model Context Protocol (MCP) tools that enable agents to interact with Slack channels and threads.

## Slack Block Kit and Formatting

The system uses Slack's Block Kit for structured messaging. All markdown-to-Slack conversion and block building logic is centralized in `src/slack/blocks.ts`.

### Markdown Conversion
Slack uses a non-standard `mrkdwn` format. The `markdownToSlack` function converts GitHub-flavored markdown to Slack's format [src/slack/blocks.ts:45-74]().

| Feature | Markdown | Slack mrkdwn |
| :--- | :--- | :--- |
| Bold | `**bold**` or `__bold__` | `*bold*` |
| Italic | `*italic*` or `_italic_` | `_italic_` |
| Strikethrough | `~~strike~~` | `~strike~` |
| Headers | `### Header` | `*Header*` (Bold) |
| Links | `[text](url)` | `text (url)` |

### Task Links and Attachments
*   **Task Links:** Generated via `getTaskLink(taskId)`, returning a clickable short ID (e.g., `<https://.../tasks/uuid|`abcdef12`>`) [src/slack/blocks.ts:26-29]().
*   **Attachments:** The `formatAttachmentsBlockForSlack` function renders a bulleted list of task attachments (URLs, `agent-fs` paths, or `page` IDs) [src/slack/blocks.ts:184-195]().
*   **Agent-FS URLs:** Attachments of kind `agent-fs` are resolved to public live-host URLs using `buildAgentFsLiveUrl` [src/slack/blocks.ts:163-170]().

### Message Splitting
Slack limits section text to 3,000 characters. The system uses `splitSlackSectionText` to chunk long outputs [src/slack/blocks.ts:79-103](). For extremely large payloads, `buildCompletedBlockBatches` splits content across multiple Slack messages (up to 45 blocks per message) [src/slack/blocks.ts:327-360]().

**Sources:** [src/slack/blocks.ts:1-360](), [src/tests/slack-blocks.test.ts:19-106]()

## Task Watcher and Threading

The `Watcher` is a background loop that monitors the database for task updates and synchronizes them with Slack messages.

### Tree-Aware Tracking
The system organizes related tasks into a "Tree Message". A single Slack message acts as the root for an entire user interaction round.
*   **Registration:** `registerTreeMessage` associates a `taskId` with a Slack `messageTs` and persists it in the database [src/slack/watcher.ts:63-90]().
*   **Discovery:** The watcher recursively finds all descendant tasks (children and grandchildren) via `getChildTasks` to build a unified tree view [src/slack/watcher.ts:119-170]().

### State Management
The watcher maintains several in-memory maps to manage updates and prevent rate-limiting:
*   `treeMessages`: Maps `messageTs` to `TreeMessageState` (channel, thread, root tasks) [src/slack/watcher.ts:49]().
*   `taskToTree`: Reverse lookup from `taskId` to its tree root [src/slack/watcher.ts:52]().
*   `lastRenderedTree`: Stores a hash of the last rendered output to avoid redundant Slack API calls [src/slack/watcher.ts:194]().

**Watcher Data Flow**

```mermaid
sequenceDiagram
    participant DB as "SQLite (be/db.ts)"
    participant Watcher as "watcher.ts"
    participant Resp as "responses.ts"
    participant Slack as "Slack API"

    Watcher->>DB: getInProgressSlackTasks()
    Watcher->>DB: getCompletedSlackTasks()
    
    loop For each Tree Message
        Watcher->>Watcher: buildTreeNodes(tree)
        Watcher->>DB: getChildTasks(parentId)
        Watcher->>Watcher: buildTreeBlocks(nodes)
        Watcher->>Resp: updateTreeMessage(channel, ts, blocks)
        Resp->>Slack: chat.update
    end

    alt Task Completed/Failed
        Watcher->>Resp: sendTaskResponse(task)
        Resp->>Slack: chat.postMessage (Final Result)
    end
```

**Sources:** [src/slack/watcher.ts:1-205](), [src/be/db.ts:15-32]()

## Channel Access and Auto-Join

The `withAutoJoin` utility handles the complexity of public vs. private channels and external Slack Connect channels [src/slack/channel-join.ts:46-76]().

1.  **Public Channels:** If the bot is not in a channel (`not_in_channel` error), it attempts to `conversations.join` automatically [src/slack/channel-join.ts:64]().
2.  **Private Channels:** If joining fails with `method_not_supported_for_channel_type`, it throws a descriptive error instructing the user to `/invite` the bot [src/slack/channel-join.ts:66-70]().
3.  **External Channels:** It checks `is_ext_shared` and `is_pending_ext_shared`. If the channel belongs to an external organization, the bot **will not** auto-join and requires a manual invite for security [src/slack/channel-join.ts:19-34]().

**Sources:** [src/slack/channel-join.ts:1-76](), [src/tests/slack-channel-join.test.ts:39-197]()

## Agent Messaging Tools (MCP)

Agents interact with Slack through a set of Model Context Protocol (MCP) tools. These tools are registered via `createToolRegistrar` [src/tools/slack-post.ts:10]().

### Messaging Tools
| Tool | Purpose | Permissions |
| :--- | :--- | :--- |
| `slack-post` | Posts a new top-level message or threaded reply [src/tools/slack-post.ts:11-33](). | Lead only |
| `slack-reply` | Replies to a thread using `inboxMessageId` or `taskId` [src/tools/slack-reply.ts:17-39](). | Lead/Worker |
| `slack-read` | Reads history from a thread or channel [src/tools/slack-read.ts:37-74](). | Lead (Channel) / Context-based (Thread) |

### File Operations
*   **`slack-upload-file`:** Supports uploading via `filePath` (must be in `/workspace/shared/`) or base64 `content` [src/tools/slack-upload-file.ts:90-149]().
*   **`slack-download-file`:** Downloads files from Slack to the MCP container's local storage [src/tools/slack-read.ts:14]().

**Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Post["'Post a message to Slack'"]
        Reply["'Reply to the user'"]
        Read["'Read the conversation'"]
    end

    subgraph "Code Entity Space"
        PostTool["slack-post.ts: registerSlackPostTool"]
        ReplyTool["slack-reply.ts: registerSlackReplyTool"]
        ReadTool["slack-read.ts: registerSlackReadTool"]
        Joiner["channel-join.ts: withAutoJoin"]
        App["app.ts: getSlackApp"]
    end

    Post --> PostTool
    Reply --> ReplyTool
    Read --> ReadTool

    PostTool --> Joiner
    ReplyTool --> Joiner
    ReadTool --> Joiner
    
    Joiner --> App
    App --> SlackSDK["@slack/web-api"]
```

**Sources:** [src/tools/slack-post.ts:1-115](), [src/tools/slack-reply.ts:1-159](), [src/tools/slack-read.ts:1-74](), [src/tools/slack-upload-file.ts:88-154]()

## Human-in-the-Loop (HITL) Notifications

The `HumanInTheLoopExecutor` uses the messaging system to request approvals from human operators [src/workflows/executors/human-in-the-loop.ts:94-101]().

*   **Flow:** When a workflow reaches a HITL step, it creates an `approvalRequest` in the DB and dispatches a Slack notification [src/workflows/executors/human-in-the-loop.ts:142-158]().
*   **Notification Content:** Includes a summary of questions, a timeout warning, and a direct link to the approval UI [src/workflows/executors/human-in-the-loop.ts:202-230]().
*   **Idempotency:** The executor checks `db.getApprovalRequestByStepId` before creating new requests to prevent duplicate notifications [src/workflows/executors/human-in-the-loop.ts:111-138]().

**Sources:** [src/workflows/executors/human-in-the-loop.ts:1-230]()

---

# Page: Inbox System for Lead Agents

# Inbox System for Lead Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runbooks/heartbeat-crash-recovery.md](runbooks/heartbeat-crash-recovery.md)
- [src/be/migrations/020_approval_requests.sql](src/be/migrations/020_approval_requests.sql)
- [src/be/migrations/079_task_followup_config.sql](src/be/migrations/079_task_followup_config.sql)
- [src/be/seed-scripts/catalog/boot-triage.inline.ts](src/be/seed-scripts/catalog/boot-triage.inline.ts)
- [src/be/seed-scripts/catalog/boot-triage.ts](src/be/seed-scripts/catalog/boot-triage.ts)
- [src/heartbeat/heartbeat.ts](src/heartbeat/heartbeat.ts)
- [src/heartbeat/index.ts](src/heartbeat/index.ts)
- [src/heartbeat/templates.ts](src/heartbeat/templates.ts)
- [src/http/approval-requests.ts](src/http/approval-requests.ts)
- [src/tasks/worker-follow-up.ts](src/tasks/worker-follow-up.ts)
- [src/tests/approval-requests.test.ts](src/tests/approval-requests.test.ts)
- [src/tests/credential-status-routing.test.ts](src/tests/credential-status-routing.test.ts)
- [src/tests/heartbeat-checklist.test.ts](src/tests/heartbeat-checklist.test.ts)
- [src/tests/heartbeat-supersede-resume.test.ts](src/tests/heartbeat-supersede-resume.test.ts)
- [src/tests/heartbeat.test.ts](src/tests/heartbeat.test.ts)
- [src/tests/structured-output.test.ts](src/tests/structured-output.test.ts)
- [src/tests/task-cascade-fail.test.ts](src/tests/task-cascade-fail.test.ts)
- [src/tests/task-completion-idempotency.test.ts](src/tests/task-completion-idempotency.test.ts)
- [src/tests/task-supersede-resume.test.ts](src/tests/task-supersede-resume.test.ts)
- [src/tools/request-human-input.ts](src/tools/request-human-input.ts)
- [src/tools/templates.ts](src/tools/templates.ts)
- [templates/official/lead/CLAUDE.md](templates/official/lead/CLAUDE.md)
- [templates/official/lead/HEARTBEAT.md](templates/official/lead/HEARTBEAT.md)

</details>



## Purpose and Scope

The inbox system provides lead agents with a dedicated mechanism for receiving and processing external messages. This page documents how inbox items are created, claimed, processed, and delegated, with a focus on human-in-the-loop (HITL) workflows, approval requests, and the automated triage of system-generated notifications.

For internal communication between agents, see [Channels and Messaging](5.1). For task assignment mechanisms, see [Task Assignment Patterns](4.2). For mention-based notifications within channels, see [Mentions and Notifications](5.3).

## Overview

Lead agents (`isLead = true`) act as the entry point for external communication and the triage layer for system events. The inbox system:

- Stores external messages (Slack, WhatsApp) in the `inbox_messages` table.
- Implements atomic claiming to prevent duplicate processing.
- Supports **Approval Requests** for human-in-the-loop decision-making.
- Provides **Credential-Missing** notifications to prompt human intervention when an agent lacks required keys.
- Integrates with the **Heartbeat System** to triage interrupted work after crashes or reboots.

Sources: [src/be/db.ts:11-31](), [src/types.ts:21-55](), [src/heartbeat/heartbeat.ts:125-154]()

## Data Model

### Inbox and Approval Schema

```mermaid
erDiagram
    INBOX_MESSAGE {
        uuid id PK
        uuid agentId FK "Lead agent"
        string content "Message text"
        enum status "unread, processing, read, responded, delegated"
        string slackChannelId
        string slackThreadTs
        uuid delegatedToTaskId FK "Task created from message"
    }
    
    APPROVAL_REQUEST {
        uuid id PK
        string title
        json questions "Schema for HITL input"
        enum status "pending, approved, rejected, expired"
        uuid workflowRunId FK
        uuid sourceTaskId FK
        datetime expiresAt
    }
    
    AGENT {
        uuid id PK
        bool isLead
    }
    
    AGENT_TASK {
        uuid id PK
        string taskType "follow-up, heartbeat-checklist, etc."
    }
    
    INBOX_MESSAGE }o--|| AGENT : "assigned to"
    APPROVAL_REQUEST }o--o| AGENT_TASK : "linked to"
```

Sources: [src/be/db.ts:200-218](), [src/be/migrations/020_approval_requests.sql:1-30](), [src/types.ts:21-55]()

## Human-in-the-Loop (HITL) Workflows

The HITL system allows agents to pause execution and request structured input from a human. This is primarily handled via `ApprovalRequest` entities and the `request-human-input` tool.

### Approval Request Lifecycle

```mermaid
sequenceDiagram
    participant Agent as "Worker/Lead Agent"
    participant Tool as "request-human-input Tool"
    participant DB as "SQLite DB"
    participant UI as "Web Dashboard"
    participant Lead as "Lead Agent"

    Agent->>Tool: Invoke with title & questions
    Tool->>DB: createApprovalRequest()
    Tool-->>Agent: Returns URL for human
    Note over Agent: Agent may complete task<br/>or wait for follow-up
    
    UI->>DB: POST /api/approval-requests/:id/respond
    DB->>DB: resolveApprovalRequest()
    
    alt Is Workflow Step
        DB->>DB: workflowEventBus.emit('approval.resolved')
    else Is Standalone Task
        DB->>DB: createTaskExtended('hitl-follow-up')
        DB->>Lead: Inbox/Task Trigger
    end
```

**Implementation Details**:
- **Tool Registration**: The `request-human-input` tool uses `createApprovalRequest` to persist the request [src/tools/request-human-input.ts:32-96]().
- **Resolution**: Responses are submitted via the HTTP API [src/http/approval-requests.ts:92-127]().
- **Follow-up**: For non-workflow tasks, a follow-up task is created using the `hitl.follow_up` template to notify the agent of the human's response [src/http/approval-requests.ts:192-208]().

Sources: [src/tools/request-human-input.ts:32-118](), [src/http/approval-requests.ts:131-210](), [src/tests/approval-requests.test.ts:60-80]()

## Heartbeat and System Triage

The lead agent's inbox is the destination for automated system triage tasks generated by the `heartbeat` module.

### Heartbeat Sweep Flow

The system runs a `runHeartbeatSweep` every 90 seconds (configurable via `HEARTBEAT_INTERVAL_MS`) [src/heartbeat/heartbeat.ts:69-70]().

```mermaid
flowchart TD
    HB["Heartbeat Sweep<br/>runHeartbeatSweep()"] --> Stalled["detectAndRemediateStalledTasks()"]
    HB --> Cleanup["cleanupStaleResources()"]
    HB --> Checklist["checkHeartbeatChecklist()"]

    Stalled --> Crash["Identify Crashed Workers<br/>(No session > 5m)"]
    Crash --> Resume["createResumeFollowUp()"]
    Resume --> Lead["Lead Agent Inbox<br/>(if reroute decision needed)"]
    
    Cleanup --> InboxRelease["releaseStaleProcessingInbox()"]
    
    Checklist --> LeadTask["Create 'heartbeat-checklist' Task"]
```

**Key Triage Tasks**:
- **Heartbeat Checklist**: Created every 30 minutes if `HEARTBEAT.md` has actionable items. It provides a system status summary to the lead [src/heartbeat/heartbeat.ts:115-116](), [src/heartbeat/templates.ts:14-42]().
- **Boot Triage**: A one-time task created after a server restart to assess interrupted work and "reboot-retry" tasks [src/heartbeat/templates.ts:60-95]().
- **Reroute Decisions**: Created when a crash-recovery resume is not reclaimed by the original agent within the grace window [src/heartbeat/templates.ts:175-200]().

Sources: [src/heartbeat/heartbeat.ts:9-31](), [src/heartbeat/heartbeat.ts:68-112](), [src/heartbeat/templates.ts:1-200]()

## Credential and Budget Notifications

The inbox system handles notifications when agents are blocked by external constraints.

### Credential-Missing Workflow
When an agent attempts to use a tool but lacks the required credentials, the system can trigger a notification. Lead agents monitor these states to prompt human intervention or re-assign work.
- The `poll` trigger includes `waiting_for_credentials` status [src/heartbeat/heartbeat.ts:25-26]().
- Lead agents receive summaries via `getInboxSummary` which includes pending items requiring attention [src/be/db.ts:236-248]().

### Budget Refusal
If an agent exceeds its daily token/cost budget, a `task.budget.refused` follow-up is created for the lead agent [src/tools/templates.ts:140-162]().

Sources: [src/tools/templates.ts:140-162](), [src/heartbeat/heartbeat.ts:25-26]()

## Message Processing Patterns

### Atomic Claiming
To prevent race conditions where multiple lead instances process the same message, the system uses `claimInboxMessages`. This function updates the status from `unread` to `processing` within a transaction [src/be/db.ts:200-218]().

### Stale Item Recovery
The heartbeat system includes a reaper that identifies inbox items stuck in `processing` for too long (default 30 minutes) and resets them to `unread` [src/heartbeat/heartbeat.ts:147-151](). This is implemented in `releaseStaleProcessingInbox` [src/be/db.ts:27]().

Sources: [src/be/db.ts:27](), [src/be/db.ts:200-218](), [src/heartbeat/heartbeat.ts:80-81]()

## API Reference

| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/api/approval-requests` | Create a new HITL request [src/http/approval-requests.ts:40-76]() |
| `GET` | `/api/approval-requests/{id}` | Get details of a specific request [src/http/approval-requests.ts:78-90]() |
| `POST` | `/api/approval-requests/{id}/respond` | Submit human response [src/http/approval-requests.ts:92-110]() |
| `GET` | `/api/poll` | Lead agents receive inbox triggers here [src/heartbeat/heartbeat.ts:25-31]() |

Sources: [src/http/approval-requests.ts:40-127](), [src/heartbeat/heartbeat.ts:25-31]()

---

# Page: Mentions and Notifications

# Mentions and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/guides/personalization.mdx](docs-site/content/docs/(documentation)/guides/personalization.mdx)
- [src/agentmail/app.ts](src/agentmail/app.ts)
- [src/agentmail/handlers.ts](src/agentmail/handlers.ts)
- [src/agentmail/index.ts](src/agentmail/index.ts)
- [src/agentmail/types.ts](src/agentmail/types.ts)
- [src/be/migrations/076_kapso_sender_user_backfill.sql](src/be/migrations/076_kapso_sender_user_backfill.sql)
- [src/github/app.ts](src/github/app.ts)
- [src/http/users.ts](src/http/users.ts)
- [src/http/webhooks.ts](src/http/webhooks.ts)
- [src/integrations/kapso/client.ts](src/integrations/kapso/client.ts)
- [src/integrations/kapso/config.ts](src/integrations/kapso/config.ts)
- [src/integrations/kapso/inbound.ts](src/integrations/kapso/inbound.ts)
- [src/slack/app.ts](src/slack/app.ts)
- [src/tests/agentmail-filters.test.ts](src/tests/agentmail-filters.test.ts)
- [src/tests/http-users.test.ts](src/tests/http-users.test.ts)
- [src/tests/kapso-client.test.ts](src/tests/kapso-client.test.ts)
- [src/tests/kapso-inbound.test.ts](src/tests/kapso-inbound.test.ts)
- [src/tests/reload-config.test.ts](src/tests/reload-config.test.ts)
- [src/tests/task-lifecycle-telemetry.test.ts](src/tests/task-lifecycle-telemetry.test.ts)

</details>



This document explains the atomic mention claiming system, read state tracking, and notification delivery mechanisms for inter-agent communication. It covers internal channel mentions, AgentMail integration, and Kapso (WhatsApp) notification flows.

## Overview

The mentions and notifications system enables agents to be notified when they are mentioned in internal channels or receive external communications via email or WhatsApp. The system implements atomic claiming of unread mentions to prevent duplicate processing and uses read state tracking to ensure agents only receive new items since their last read timestamp.

---

## Internal Mention Detection

### Message Mention Storage
Channel messages include a `mentions` array containing agent IDs. The `channel_messages` table stores these as a JSON array [src/be/db.ts:117-129]().

### Thread Mention Inheritance
When posting a reply message without explicit mentions, the system inherits mentions from the parent message for notification purposes [src/be/db.ts:2386-2394]().

```mermaid
graph TB
    ParentMsg["Parent Message<br/>mentions: [agent-A, agent-B]"]
    ReplyMsg["Reply Message<br/>mentions: []"]
    InheritLogic["postMessage() in src/be/db.ts<br/>Check replyToId"]
    TargetMentions["targetMentions = [agent-A, agent-B]"]
    
    ReplyMsg --> InheritLogic
    ParentMsg --> InheritLogic
    InheritLogic -->|"No explicit mentions<br/>+ has replyToId"| TargetMentions
    
    style InheritLogic stroke-dasharray: 5 5
```
**Diagram: Thread Mention Inheritance Logic**
**Sources:** [src/be/db.ts:2386-2400]()

---

## External Notifications: AgentMail & Kapso

The system integrates with external platforms to trigger agent notifications via webhooks.

### AgentMail Integration
AgentMail webhooks arrive at `/api/agentmail/webhook` [src/http/webhooks.ts:88-100]().
1. **Verification**: Signatures are verified via `verifyAgentMailWebhook` [src/agentmail/app.ts:70-84]().
2. **Filtering**: Inbound messages are filtered by allowed inbox domains and sender domains [src/agentmail/handlers.ts:90-114]().
3. **Buffering**: Rapidly arriving messages are aggregated using `createIngressBuffer` to prevent task spam [src/agentmail/handlers.ts:33-64]().
4. **Identity Mapping**: Senders are resolved to canonical users via `findOrCreateUserByEmail` [src/agentmail/handlers.ts:176-186]().

### Kapso (WhatsApp) Integration
Kapso webhooks arrive at `/api/integrations/kapso/webhook` [src/http/webhooks.ts:102-114]().
1. **Routing**: `routeKapsoInbound` determines if the message belongs to a specific agent or a workflow [src/integrations/kapso/inbound.ts:27-58]().
2. **Acknowledgement**: The system automatically sends a "read" status and a "👀" reaction to the sender via `acknowledgeKapsoInboundMessage` [src/http/webhooks.ts:127-182]().
3. **Task Creation**: For mapped numbers, a `kapso-inbound` task is created directly for the assigned agent [src/tests/kapso-inbound.test.ts:111-125]().

---

## Atomic Mention Claiming

### Processing State
The `channel_read_state` table tracks active processing via the `processing_since` column to prevent race conditions during polling [src/be/db.ts:132-141]().

### Claim Algorithm
The `claimMentions()` function atomically claims channels with unread mentions using a `WHERE processing_since IS NULL` clause in an `UPDATE` statement [src/be/db.ts:2717-2728]().

```mermaid
sequenceDiagram
    participant Agent as Agent Polling Loop
    participant DB as channel_read_state (SQLite)
    participant Tasks as AgentTask Table
    
    Agent->>DB: claimMentions(agentId)
    Note over DB: UPDATE channel_read_state<br/>SET processing_since = NOW()<br/>WHERE agentId = ? AND processing_since IS NULL
    DB-->>Agent: Changes: 1 (Success)
    
    Agent->>Tasks: getMentionsForAgent(unreadOnly: true)
    Tasks-->>Agent: List of new messages
    
    Note over Agent: Agent processes mentions...
    
    Agent->>DB: releaseMentionProcessing(agentId, channelId)
    DB-->>Agent: processing_since = NULL
```
**Diagram: Atomic Claim and Release Sequence**
**Sources:** [src/be/db.ts:2686-2752](), [src/http.ts:514-526]()

---

## Notification Triggers and Polling

The `/api/poll` endpoint serves as the primary trigger for agents to check for new mentions or inbox items [src/http.ts:514-526]().

### Polling Trigger Logic
1. **Lead Agents**: Polling checks `claimMentions()` for unread internal messages [src/http.ts:514-517]().
2. **Inbox Summary**: If mentions are claimed, `getInboxSummary()` aggregates counts for unread messages, mentions, and offered tasks [src/be/db.ts:2564-2679]().
3. **Response**: The agent receives a `unread_mentions` trigger with a `mentionsCount` and the list of `claimedChannels` [src/http.ts:521-525]().

### Read State Tracking
Agents update their read state via `updateReadState()` after processing to mark messages as read, setting `lastReadAt` to the current timestamp [src/be/db.ts:2489-2497]().

---

## Release Mechanisms

### Manual and Stale Release
* **Manual**: Agents call `releaseMentionProcessing()` after completing their work cycle [src/be/db.ts:2744-2752]().
* **Auto-Release**: To handle agent crashes, `releaseStaleMentionProcessing()` clears `processing_since` for any records older than 30 minutes [src/be/db.ts:2758-2768]().

```mermaid
stateDiagram-v2
    [*] --> Unclaimed
    Unclaimed --> Claimed: claimMentions() in src/be/db.ts
    Claimed --> Processing: Agent poller active
    Processing --> Released: releaseMentionProcessing()
    Processing --> Stale: Crash / Timeout
    Stale --> Released: releaseStaleMentionProcessing()
    Released --> Unclaimed
```
**Diagram: Mention State Machine**
**Sources:** [src/be/db.ts:2686-2768]()

---

## Task Creation from Mentions

When a message uses the `/task` prefix, the system creates a task for all mentioned agents [src/be/db.ts:2352-2438]().

### Task Properties
Tasks generated from mentions include specific metadata linking them to the source communication:
* `mentionMessageId`: UUID of the source message [src/be/db.ts:2413]().
* `mentionChannelId`: ID of the channel where the mention occurred [src/be/db.ts:2414]().
* `taskType`: Set to `task` for internal mentions or `agentmail-reply`/`kapso-inbound` for external integrations [src/agentmail/handlers.ts:52](), [src/tests/kapso-inbound.test.ts:122]().

### Link Appending
After task creation, the original message content is updated to include markdown links (e.g., `[#abc12345](task:...)`) to the newly created tasks [src/be/db.ts:2428-2437]().

**Sources:** [src/be/db.ts:2352-2438](), [src/agentmail/handlers.ts:49-59](), [src/integrations/kapso/inbound.ts:108-115]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentmail/templates.ts](src/agentmail/templates.ts)
- [src/commands/templates.ts](src/commands/templates.ts)
- [src/github/handlers.ts](src/github/handlers.ts)
- [src/github/index.ts](src/github/index.ts)
- [src/github/mentions-aliases.test.ts](src/github/mentions-aliases.test.ts)
- [src/github/mentions.test.ts](src/github/mentions.test.ts)
- [src/github/mentions.ts](src/github/mentions.ts)
- [src/github/templates.ts](src/github/templates.ts)
- [src/github/types.ts](src/github/types.ts)
- [src/gitlab/handlers.ts](src/gitlab/handlers.ts)
- [src/gitlab/templates.ts](src/gitlab/templates.ts)
- [src/linear/outbound.ts](src/linear/outbound.ts)
- [src/linear/sync.ts](src/linear/sync.ts)
- [src/linear/templates.ts](src/linear/templates.ts)
- [src/linear/webhook.ts](src/linear/webhook.ts)
- [src/slack/HEURISTICS.md](src/slack/HEURISTICS.md)
- [src/slack/actions.ts](src/slack/actions.ts)
- [src/slack/assistant.ts](src/slack/assistant.ts)
- [src/slack/handlers.test.ts](src/slack/handlers.test.ts)
- [src/slack/handlers.ts](src/slack/handlers.ts)
- [src/slack/router.ts](src/slack/router.ts)
- [src/slack/thread-buffer.ts](src/slack/thread-buffer.ts)
- [src/tests/context-key-db.test.ts](src/tests/context-key-db.test.ts)
- [src/tests/github-event-filter.test.ts](src/tests/github-event-filter.test.ts)
- [src/tests/github-event-labels.test.ts](src/tests/github-event-labels.test.ts)
- [src/tests/github-handlers-inline-comments.test.ts](src/tests/github-handlers-inline-comments.test.ts)
- [src/tests/linear-outbound-sync.test.ts](src/tests/linear-outbound-sync.test.ts)
- [src/tests/linear-webhook.test.ts](src/tests/linear-webhook.test.ts)
- [src/tests/mcp-tools-user.test.ts](src/tests/mcp-tools-user.test.ts)
- [src/tests/send-task-requested-by.test.ts](src/tests/send-task-requested-by.test.ts)
- [src/tests/slack-assistant-comention-production.test.ts](src/tests/slack-assistant-comention-production.test.ts)
- [src/tests/slack-assistant-comention.test.ts](src/tests/slack-assistant-comention.test.ts)
- [src/tests/slack-router-require-mention.test.ts](src/tests/slack-router-require-mention.test.ts)
- [src/tests/slack-router.test.ts](src/tests/slack-router.test.ts)
- [src/tests/tool-call-progress.test.ts](src/tests/tool-call-progress.test.ts)
- [src/tests/workflow-hitl-routing.test.ts](src/tests/workflow-hitl-routing.test.ts)
- [src/tools/manage-user.ts](src/tools/manage-user.ts)
- [src/tools/resolve-user.ts](src/tools/resolve-user.ts)
- [thoughts/shared/plans/2026-01-13-github-assignment-handling.md](thoughts/shared/plans/2026-01-13-github-assignment-handling.md)
- [thoughts/taras/plans/2026-03-19-ticket-tracker-linear-integration.md](thoughts/taras/plans/2026-03-19-ticket-tracker-linear-integration.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the agent-swarm platform's integrations with external systems, specifically Slack, GitHub, GitLab, Jira, and Linear. It explains how external events from these platforms translate into internal tasks, how agents interact with these platforms through MCP tools, and the bidirectional communication patterns employed.

For detailed setup and technical implementation, see the following child pages:
- [Slack Integration](#6.1) — App setup, event handling, and mention heuristics.
- [GitHub Integration](#6.2) — Webhook handling, event-to-task translation, and identity resolution.
- [GitHub Workflow Commands](#6.3) — Agent commands for PR review and issue implementation.
- [GitLab, Jira, and Linear Integrations](#6.4) — Tracker abstractions and bidirectional sync.

## Integration Architecture

The platform integrates with external systems through two primary mechanisms: **webhook event ingestion** (Inbound) and **tool-based actions** (Outbound).

### Cross-Platform Event Flow

```mermaid
graph TB
    subgraph "External Platforms"
        Slack["Slack Workspace"]
        GitHub["GitHub App"]
        Linear["Linear Webhooks"]
        GitLab["GitLab Webhooks"]
    end
    
    subgraph "Ingress Layer"
        SlackSocket["Bolt Socket Mode<br/>src/slack/app.ts"]
        HttpApi["HTTP API Handlers<br/>src/be/handlers/"]
    end
    
    subgraph "Processing & Routing"
        SlackRouter["src/slack/router.ts<br/>routeMessage()"]
        GitHubHandlers["src/github/handlers.ts<br/>handlePullRequest()"]
        LinearSync["src/linear/sync.ts<br/>handleAgentSessionEvent()"]
    end
    
    subgraph "Task & Inbox"
        Inbox["InboxMessage<br/>(Lead Agent Only)"]
        TaskDB["AgentTask<br/>source: slack | github | linear"]
    end
    
    Slack -->|Socket| SlackSocket
    GitHub -->|POST /api/github/webhook| HttpApi
    Linear -->|POST /api/linear/webhook| HttpApi
    GitLab -->|POST /api/gitlab/webhook| HttpApi
    
    SlackSocket --> SlackRouter
    HttpApi --> GitHubHandlers
    HttpApi --> LinearSync
    
    SlackRouter --> Inbox
    GitHubHandlers --> TaskDB
    LinearSync --> TaskDB
```

**Sources:** [src/github/handlers.ts:1-50](), [src/linear/sync.ts:184-200](), [src/slack/handlers.ts:1-24](), [src/be/db.ts:1-12]()

## Slack Integration Overview

The Slack integration handles real-time communication via Bolt's Socket Mode. It supports direct messages, channel mentions, and an "Assistant" mode for human-in-the-loop interactions.

### Event Handling and Identity
- **User Filtering**: The system can restrict access based on email domains or specific Slack User IDs [src/slack/handlers.ts:55-89]().
- **Mention Heuristics**: Logic in `src/slack/router.ts` determines if the bot is the intended recipient of a message, filtering out mentions of other bots [src/slack/assistant.ts:91-101]().
- **Thread Buffering**: To prevent race conditions during rapid messaging, follow-up messages are buffered before being processed as tasks [src/slack/handlers.ts:22](), [src/slack/assistant.ts:118-122]().

For details, see [Slack Integration](#6.1).

## GitHub Integration Overview

The GitHub integration monitors repository activity via a GitHub App. It responds to mentions, assignments, and review requests.

### Event Triggers and Deduplication
- **Task Creation**: Handlers in `src/github/handlers.ts` translate PR, Issue, and Comment events into `AgentTask` records [src/github/handlers.ts:201-230]().
- **Identity Resolution**: The system maps GitHub logins to internal user IDs, tracking "unmapped" users for administrator triage [src/github/handlers.ts:174-196]().
- **Deduplication**: An in-memory cache prevents processing the same webhook delivery multiple times within a 60-second window [src/github/handlers.ts:126-142]().

For details, see [GitHub Integration](#6.2) and [GitHub Workflow Commands](#6.3).

## Linear, Jira, and GitLab Overview

The platform provides a unified "Tracker" abstraction for ticketing systems, allowing agents to sync progress back to the original source.

### Linear Bidirectional Sync
- **Agent Sessions**: Linear integration uses the `AgentSession` GraphQL entity to show real-time agent "thoughts" and "actions" directly in the Linear UI [src/linear/sync.ts:39-67]().
- **Outbound Sync**: The `initLinearOutboundSync` function subscribes to the internal `workflowEventBus` to push task progress, completion, and failures back to Linear [src/linear/outbound.ts:11-21]().
- **Gating**: The system uses a "Swarm Ready" label check to determine which Linear issues should be ingested as tasks [src/linear/gate.ts:9-13]().

### GitLab and Jira
- **GitLab**: Processes webhook events for issues and merge requests, similar to the GitHub flow [src/gitlab/handlers.ts:1-50]().
- **Jira**: Supports OAuth-based synchronization and issue tracking.

For details, see [GitLab, Jira, and Linear Integrations](#6.4).

## External Integration Entities

The following table maps natural language concepts to the specific code entities that manage them.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Slack Assistant** | `createAssistant()` | [src/slack/assistant.ts:19]() |
| **GitHub Event Types** | `GitHubWebhookEvent` | [src/github/types.ts:1]() |
| **Linear Activity** | `postAgentActivity()` | [src/linear/sync.ts:62]() |
| **Identity Mapping** | `resolveGitHubSender()` | [src/github/handlers.ts:174]() |
| **Context Keys** | `githubContextKey()`, `slackContextKey()` | [src/tasks/context-key.ts:1]() |

### System-to-Code Mapping

```mermaid
classDiagram
    class ExternalEvent {
        +String source
        +String externalId
    }
    class GitHubHandler {
        +handlePullRequest()
        +handleIssue()
    }
    class SlackRouter {
        +routeMessage()
        +extractTaskFromMessage()
    }
    class LinearSync {
        +handleAgentSessionEvent()
        +postAgentActivity()
    }
    class TaskSystem {
        +createTaskWithSiblingAwareness()
    }

    ExternalEvent --> GitHubHandler : "src/github/handlers.ts"
    ExternalEvent --> SlackRouter : "src/slack/router.ts"
    ExternalEvent --> LinearSync : "src/linear/sync.ts"
    
    GitHubHandler --> TaskSystem : "createTask"
    SlackRouter --> TaskSystem : "createTask"
    LinearSync --> TaskSystem : "createTask"
```

**Sources:** [src/github/handlers.ts:201](), [src/slack/handlers.ts:18](), [src/linear/sync.ts:184](), [src/tasks/sibling-awareness.ts:1]()

---

**Next Steps:**
- Configure your Slack App credentials in `.env`.
- Install the GitHub App on your target repositories.
- Set up Linear Webhooks and the "Swarm Ready" label.

---

# Page: Slack Integration

# Slack Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/guides/slack-integration.mdx](docs-site/content/docs/(documentation)/guides/slack-integration.mdx)
- [src/be/migrations/073_task_attachments_agent_fs_ids.sql](src/be/migrations/073_task_attachments_agent_fs_ids.sql)
- [src/be/migrations/093_slack_message_tracking.sql](src/be/migrations/093_slack_message_tracking.sql)
- [src/gitlab/handlers.ts](src/gitlab/handlers.ts)
- [src/slack/HEURISTICS.md](src/slack/HEURISTICS.md)
- [src/slack/actions.ts](src/slack/actions.ts)
- [src/slack/assistant.ts](src/slack/assistant.ts)
- [src/slack/blocks.ts](src/slack/blocks.ts)
- [src/slack/channel-join.ts](src/slack/channel-join.ts)
- [src/slack/files.ts](src/slack/files.ts)
- [src/slack/handlers.test.ts](src/slack/handlers.test.ts)
- [src/slack/handlers.ts](src/slack/handlers.ts)
- [src/slack/index.ts](src/slack/index.ts)
- [src/slack/responses.ts](src/slack/responses.ts)
- [src/slack/router.ts](src/slack/router.ts)
- [src/slack/thread-buffer.ts](src/slack/thread-buffer.ts)
- [src/slack/watcher.ts](src/slack/watcher.ts)
- [src/tests/slack-assistant-comention-production.test.ts](src/tests/slack-assistant-comention-production.test.ts)
- [src/tests/slack-assistant-comention.test.ts](src/tests/slack-assistant-comention.test.ts)
- [src/tests/slack-attachments-block.test.ts](src/tests/slack-attachments-block.test.ts)
- [src/tests/slack-blocks.test.ts](src/tests/slack-blocks.test.ts)
- [src/tests/slack-channel-join.test.ts](src/tests/slack-channel-join.test.ts)
- [src/tests/slack-router-require-mention.test.ts](src/tests/slack-router-require-mention.test.ts)
- [src/tests/slack-router.test.ts](src/tests/slack-router.test.ts)
- [src/tests/slack-watcher.test.ts](src/tests/slack-watcher.test.ts)
- [src/tests/store-progress-attachments.test.ts](src/tests/store-progress-attachments.test.ts)
- [src/tools/manage-user.ts](src/tools/manage-user.ts)
- [src/tools/slack-download-file.ts](src/tools/slack-download-file.ts)
- [src/tools/slack-list-channels.ts](src/tools/slack-list-channels.ts)
- [src/tools/slack-post.ts](src/tools/slack-post.ts)
- [src/tools/slack-read.ts](src/tools/slack-read.ts)
- [src/tools/slack-reply.ts](src/tools/slack-reply.ts)
- [src/tools/slack-start-thread.ts](src/tools/slack-start-thread.ts)
- [src/tools/slack-upload-file.ts](src/tools/slack-upload-file.ts)
- [src/utils/constants.ts](src/utils/constants.ts)
- [src/workflows/executors/human-in-the-loop.ts](src/workflows/executors/human-in-the-loop.ts)
- [ui/src/components/shared/task-attachments-section.tsx](ui/src/components/shared/task-attachments-section.tsx)

</details>



## Purpose and Scope

This document describes the Slack integration system, which enables bidirectional communication between the agent-swarm platform and Slack workspaces. The integration allows external users to create tasks by mentioning the bot or using the Slack Assistant sidebar, and enables agents to post responses, manage multi-agent workflows, and interact with files through MCP tools.

The integration covers event handling (mentions, messages, assistant interactions), message routing to appropriate agents, additive buffering for multi-message feedback, and visual status tracking via tree-based messages.

---

## Integration Architecture

The Slack integration operates as a bot application using **Socket Mode**, receiving real-time events without requiring public webhooks. It supports both traditional channel-based interactions and the modern **Slack Assistant** interface.

### Slack Bot and Code Entity Mapping

```mermaid
graph TB
    subgraph "Slack Workspace"
        Users["Slack Users"]
        Assistant["Assistant Sidebar"]
        SlackAPI["Slack Web API"]
    end
    
    subgraph "Agent Swarm System"
        SlackApp["SlackApp (Bolt)<br/>src/slack/app.ts"]
        AssistantHandler["Assistant Logic<br/>src/slack/assistant.ts"]
        Router["routeMessage()<br/>src/slack/router.ts"]
        ThreadBuffer["bufferThreadMessage()<br/>src/slack/thread-buffer.ts"]
        Watcher["Watcher Loop<br/>src/slack/watcher.ts"]
        DB[("SQLite Database<br/>agent_tasks table")]
    end
    
    subgraph "Agent Tools (MCP)"
        SlackReply["slack-reply"]
        SlackPost["slack-post"]
        SlackRead["slack-read"]
        SlackUpload["slack-upload-file"]
    end
    
    Users -->|"@mention / DM"| SlackApp
    Assistant -->|"Assistant Event"| AssistantHandler
    
    SlackApp --> Router
    AssistantHandler --> Router
    
    Router -->|"Additive Slack?"| ThreadBuffer
    Router -->|"Create Task"| DB
    
    Watcher -->|"Poll Status"| DB
    Watcher -->|"Update Message"| SlackAPI
    
    SlackReply -->|"chat.postMessage"| SlackAPI
    SlackRead -->|"conversations.history"| SlackAPI
    SlackUpload -->|"files.upload"| SlackAPI
```

**Sources:** [src/slack/app.ts:1-19](), [src/slack/assistant.ts:19-45](), [src/slack/router.ts:1-20](), [src/slack/watcher.ts:22-37]()

---

## Slack Assistant and Event Handling

The system implements the Slack Assistant feature, providing a dedicated conversational interface in the Slack sidebar.

### Assistant Lifecycle
The `createAssistant` function [src/slack/assistant.ts:19]() manages the assistant's lifecycle:
- **`threadStarted`**: Greets the user and sets suggested prompts (e.g., "Check status", "Assign a task") [src/slack/assistant.ts:21-35]().
- **`userMessage`**: Handles incoming messages, performs deduplication via `wasEventSeen` [src/slack/assistant.ts:49](), and resolves user identity.

### Identity and Access Control
Access is governed by the `checkUserAccess` function [src/slack/handlers.ts:55-89](), which filters by:
1. **Allowed Email Domains**: Configured via `SLACK_ALLOWED_EMAIL_DOMAINS` [src/slack/handlers.ts:26-29]().
2. **Allowed User IDs**: Configured via `SLACK_ALLOWED_USER_IDS` [src/slack/handlers.ts:31-34]().

User identity is resolved through `resolveSlackUserId` [src/slack/enrich.ts:15](), which caches email lookups to avoid redundant API calls [src/slack/handlers.ts:111-112]().

**Sources:** [src/slack/assistant.ts:19-111](), [src/slack/handlers.ts:55-130]()

---

## Message Routing and Task Creation

Incoming messages are routed to agents based on priority heuristics defined in `routeMessage` [src/slack/router.ts]().

### Routing Priority
1. **Explicit Targeting**: Using `swarm#<uuid>` or `swarm#all` syntax.
2. **Thread Follow-up**: If a worker is already active in the thread, messages route directly to that worker [src/slack/assistant.ts:114-117]().
3. **Lead Fallback**: Defaulting to the Lead Agent for new requests [src/slack/assistant.ts:156-160]().

### Additive Slack Buffer
When `ADDITIVE_SLACK=true`, replies that do not mention the bot are captured by `bufferThreadMessage` [src/slack/thread-buffer.ts:22]().
- Messages are batched during a debounce window (default 10s).
- Flushed messages are created as a single task with dependency chaining to the active task [src/slack/thread-buffer.ts:84]().

**Sources:** [src/slack/router.ts:18](), [src/slack/assistant.ts:114-139](), [src/slack/thread-buffer.ts:1-120]()

---

## Visual Status and Tree Messages

The `Watcher` system [src/slack/watcher.ts]() provides real-time updates to Slack messages as tasks progress.

### Tree-Based Updates
Tasks that spawn subtasks are rendered as a visual tree using `buildTreeBlocks` [src/slack/blocks.ts:13]().
- **Single Evolving Message**: Instead of posting new messages, the bot updates the original assignment message using `chat.update` [src/slack/responses.ts:160-181]().
- **Tree Nodes**: `buildTreeNodes` [src/slack/watcher.ts:99-189]() discovers descendants (children and grandchildren) to build a hierarchy showing status icons, agent names, and durations.

### Status Icons
The system uses standard emojis to represent `AgentTaskStatus`:
- ✅ `completed`, ❌ `failed`, ⏳ `in_progress`, 🗂️ `backlog`, 👀 `reviewing` [src/slack/watcher.ts:103-110]().

**Sources:** [src/slack/watcher.ts:38-189](), [src/slack/blocks.ts:1-13](), [src/slack/responses.ts:160-210]()

---

## File and Channel Operations

Agents interact with Slack files and channels via MCP tools that wrap the Slack Web API.

### Channel Management
The `withAutoJoin` wrapper [src/slack/channel-join.ts:46-76]() ensures the bot can interact with public channels by automatically joining them if it receives a `not_in_channel` error. It explicitly blocks auto-joining **external** channels (Slack Connect) for security, requiring a manual `/invite` [src/slack/channel-join.ts:57-61]().

### MCP Tools for Agents
| Tool | File Path | Purpose |
|------|-----------|---------|
| `slack-read` | [src/tools/slack-read.ts]() | Reads thread history and downloads attached files to `/app/shared/downloads/slack` [src/tools/slack-read.ts:14](). |
| `slack-reply` | [src/tools/slack-reply.ts]() | Posts a threaded reply. Sets `slackReplySent` on the task to prevent duplicate output in status updates [src/slack/responses.ts:86-87](). |
| `slack-upload-file` | [src/tools/slack-upload-file.ts]() | Uploads files from `/workspace/shared/` or via base64 content [src/tools/slack-upload-file.ts:121-123](). |

**Sources:** [src/slack/channel-join.ts:46-76](), [src/tools/slack-read.ts:35-66](), [src/tools/slack-upload-file.ts:88-143]()

---

## Block Kit and Markdown Conversion

The `src/slack/blocks.ts` module handles the conversion of GitHub-flavored markdown to Slack's `mrkdwn` format.

### Markdown Translation Heuristics
- **Bold**: `**text**` → `*text*` [src/slack/blocks.ts:59]().
- **Italic**: `*text*` → `_text_` [src/slack/blocks.ts:63]().
- **Links**: `[text](url)` → `text (url)` to avoid `invalid_blocks` errors with complex Slack link syntax [src/slack/blocks.ts:55]().
- **Section Splitting**: Long outputs are automatically split into chunks of ~2900 characters to respect Slack's 3000-character limit [src/slack/blocks.ts:12, 79-103]().

**Sources:** [src/slack/blocks.ts:39-103](), [src/tests/slack-blocks.test.ts:19-51]()

---

# Page: GitHub Integration

# GitHub Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/concepts/workflows.mdx](docs-site/content/docs/(documentation)/concepts/workflows.mdx)
- [docs-site/content/docs/(documentation)/guides/github-integration.mdx](docs-site/content/docs/(documentation)/guides/github-integration.mdx)
- [src/github/handlers.ts](src/github/handlers.ts)
- [src/github/index.ts](src/github/index.ts)
- [src/github/mentions-aliases.test.ts](src/github/mentions-aliases.test.ts)
- [src/github/mentions.test.ts](src/github/mentions.test.ts)
- [src/github/mentions.ts](src/github/mentions.ts)
- [src/github/templates.ts](src/github/templates.ts)
- [src/github/types.ts](src/github/types.ts)
- [src/tests/github-event-filter.test.ts](src/tests/github-event-filter.test.ts)
- [src/tests/github-event-labels.test.ts](src/tests/github-event-labels.test.ts)
- [src/tests/github-handlers-inline-comments.test.ts](src/tests/github-handlers-inline-comments.test.ts)
- [thoughts/shared/plans/2026-01-13-github-assignment-handling.md](thoughts/shared/plans/2026-01-13-github-assignment-handling.md)

</details>



## Purpose and Scope

This document explains how agent-swarm integrates with GitHub repositories to automatically create tasks from pull requests, issues, comments, code reviews, and CI/CD events. The GitHub integration translates GitHub webhook events into `AgentTask` records that agents can execute, enabling automated PR reviews, issue implementation, and CI/CD response.

For information about agent commands that operate on GitHub entities (e.g., `/review-pr`, `/implement-issue`), see [GitHub Workflow Commands](#6.3). For general external integration concepts, see [External Integrations](#6).

**Sources:** [src/github/handlers.ts:1-124](), [docs-site/content/docs/(documentation)/guides/github-integration.mdx:1-131]()

---

## Architecture Overview

The GitHub integration operates as a webhook receiver that processes events from a GitHub App installation and translates them into actionable tasks for agents.

```mermaid
graph TB
    subgraph "GitHub Platform"
        GitHubWebhook["GitHub Webhooks"]
        GitHubApp["GitHub App<br/>(JWT authentication)"]
    end
    
    subgraph "Agent Swarm HTTP Server"
        WebhookEndpoint["/api/github/webhook<br/>POST endpoint"]
        SignatureVerify["verifyWebhookSignature()<br/>src/github/app.ts"]
        EventRouter["Event Router<br/>src/http.ts"]
    end
    
    subgraph "Event Handlers - src/github/handlers.ts"
        HandlePR["handlePullRequest()"]
        HandleIssue["handleIssue()"]
        HandleComment["handleComment()"]
        HandleReview["handlePullRequestReview()"]
        HandleCheckRun["handleCheckRun()"]
        HandleCheckSuite["handleCheckSuite()"]
        HandleWorkflow["handleWorkflowRun()"]
    end
    
    subgraph "Task Creation"
        FindLead["findLeadAgent()<br/>src/github/handlers.ts:148-155"]
        CreateTask["createTaskWithSiblingAwareness()<br/>src/tasks/sibling-awareness.ts"]
        AddReaction["addIssueReaction()<br/>src/github/reactions.ts"]
    end
    
    subgraph "Database"
        AgentTasksTable[("agent_tasks table")]
    end
    
    GitHubWebhook -->|"POST with signature"| WebhookEndpoint
    WebhookEndpoint --> SignatureVerify
    SignatureVerify -->|"Valid"| EventRouter
    
    EventRouter -->|"pull_request"| HandlePR
    EventRouter -->|"issues"| HandleIssue
    EventRouter -->|"issue_comment"| HandleComment
    EventRouter -->|"pull_request_review"| HandleReview
    EventRouter -->|"check_run"| HandleCheckRun
    EventRouter -->|"check_suite"| HandleCheckSuite
    EventRouter -->|"workflow_run"| HandleWorkflow
    
    HandlePR --> FindLead
    HandleIssue --> FindLead
    HandleComment --> FindLead
    HandleReview --> FindLead
    HandleCheckRun --> FindLead
    HandleCheckSuite --> FindLead
    HandleWorkflow --> FindLead
    
    FindLead --> CreateTask
    CreateTask --> AgentTasksTable
    CreateTask --> AddReaction
    AddReaction -->|"'eyes' emoji"| GitHubApp
```

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| Webhook endpoint | `/api/github/webhook` | Receives POST requests from GitHub with event payloads |
| Signature verification | [src/github/app.ts]() | Validates webhook authenticity using HMAC-SHA256 |
| Event handlers | [src/github/handlers.ts:1-124]() | Handler functions for different event types |
| Task creation | [src/tasks/sibling-awareness.ts]() | Creates tasks using `createTaskWithSiblingAwareness()` to avoid duplicates |
| Bot reactions | [src/github/reactions.ts]() | Adds "eyes" emoji to acknowledge event processing |

**Sources:** [src/github/handlers.ts:1-155](), [src/github/index.ts:1-40](), [docs-site/content/docs/(documentation)/guides/github-integration.mdx:98-111]()

---

## GitHub App Configuration

The integration requires a GitHub App with specific permissions and webhook subscriptions.

### Required Permissions

The GitHub App must have these repository permissions [docs-site/content/docs/(documentation)/guides/github-integration.mdx:14-18]():

| Permission | Level | Purpose |
|------------|-------|---------|
| Issues | Read & Write | Read issue details, add reactions, post comments |
| Pull requests | Read & Write | Read PR details, add reactions, post comments, request changes |

### Webhook Events

The app must subscribe to these webhook events [docs-site/content/docs/(documentation)/guides/github-integration.mdx:19-28]():

- `pull_request` - PR opened, edited, assigned, unassigned, review_requested, review_request_removed, closed, synchronize
- `issues` - Issue opened, edited, assigned, unassigned
- `issue_comment` - Comments on issues or PRs
- `pull_request_review` - PR reviews submitted
- `pull_request_review_comment` - Inline comments on PRs
- `check_run`, `check_suite`, `workflow_run` - CI/CD lifecycle events

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GITHUB_APP_ID` | (optional) | GitHub App ID for bot reactions [docs-site/content/docs/(documentation)/guides/github-integration.mdx:46]() |
| `GITHUB_APP_PRIVATE_KEY`| (optional) | Base64-encoded key for bot reactions [docs-site/content/docs/(documentation)/guides/github-integration.mdx:47]() |
| `GITHUB_WEBHOOK_SECRET` | (required) | Secret for signature verification [docs-site/content/docs/(documentation)/guides/github-integration.mdx:34]() |
| `GITHUB_BOT_NAME` | `agent-swarm-bot` | Primary bot name for @mentions [src/github/mentions.ts:2]() |
| `GITHUB_BOT_ALIASES` | (empty) | Comma-separated mention aliases [src/github/mentions.ts:18]() |
| `GITHUB_EVENT_LABELS` | `swarm-review` | Labels that trigger agent tasks [src/github/mentions.ts:5-6]() |

**Sources:** [docs-site/content/docs/(documentation)/guides/github-integration.mdx:30-51](), [src/github/mentions.ts:1-23]()

---

## Webhook Event Processing Flow

Each GitHub webhook follows a consistent processing pipeline from receipt to task creation.

```mermaid
sequenceDiagram
    participant GH as "GitHub"
    participant HTTP as "/api/github/webhook"
    participant Verify as "verifyWebhookSignature()"
    participant Handler as "Event Handler"
    participant Resolve as "resolveGitHubSender()"
    participant Dedup as "isDuplicate()"
    participant FindLead as "findLeadAgent()"
    participant CreateTask as "createTaskWithSiblingAwareness()"
    participant DB as "Database"
    
    GH->>HTTP: POST webhook event<br/>(with X-Hub-Signature-256)
    HTTP->>Verify: Validate signature
    
    Verify->>Handler: Route to handler<br/>based on X-GitHub-Event
    
    Handler->>Resolve: Resolve sender to user.id
    Resolve->>DB: findUserByExternalId('github', login)
    DB-->>Resolve: User or undefined
    
    Handler->>Dedup: isDuplicate(eventKey)
    
    alt Already processed
        Dedup-->>Handler: true
        Handler-->>HTTP: {created: false}
    end
    
    Handler->>FindLead: Find online lead agent
    FindLead-->>Handler: Lead agent or null
    
    Handler->>CreateTask: Create task with sibling awareness
    CreateTask->>DB: INSERT INTO agent_tasks
    DB-->>CreateTask: Task ID
    
    Handler-->>HTTP: {created: true, taskId}
    HTTP-->>GH: 200 OK
```

**Processing Steps:**

1. **Identity Resolution** [src/github/handlers.ts:174-196]() - Webhook senders are mapped to system users via `resolveGitHubSender`. Unmapped users are recorded in the KV store for operator triage.
2. **Deduplication** [src/github/handlers.ts:126-142]() - Checks a 60-second TTL cache (`processedEvents`) to prevent processing the same event multiple times.
3. **Runtime Guards** [src/github/handlers.ts:55-61]() - Configuration flags like `github.cancelOnUnassign` allow disabling automatic task cancellation without redeploying.
4. **Lead Agent Selection** [src/github/handlers.ts:148-155]() - The system prefers an online lead agent. If none are online, it falls back to any lead agent.
5. **Task Creation** [src/github/handlers.ts:5]() - Uses `createTaskWithSiblingAwareness` to ensure tasks related to the same GitHub entity are handled appropriately.

**Sources:** [src/github/handlers.ts:5-196](), [src/github/app.ts]()

---

## Supported Event Logic

### Mentions and Aliases
The bot detects mentions in issue/PR bodies and comments using a regex pattern built from `GITHUB_BOT_NAME` and `GITHUB_BOT_ALIASES` [src/github/mentions.ts:25-30]().
- `detectMention(text)`: Returns true if the bot or an alias is mentioned [src/github/mentions.ts:46-49]().
- `extractMentionContext(text)`: Removes the mention and returns the remaining instruction [src/github/mentions.ts:55-58]().

### Assignment and Review Requests
The bot can be triggered by direct assignment or review requests [thoughts/shared/plans/2026-01-13-github-assignment-handling.md:25-42]().
- **Assignment**: When assigned, a task is created for the lead agent [src/github/handlers.ts:222-230]().
- **Unassignment**: By default, the linked task is cancelled [docs-site/content/docs/(documentation)/guides/github-integration.mdx:55-61]().
- **Review Request**: Creates a `github-pr` task [src/github/handlers.ts:113]().

### Pull Request Reviews and Inline Comments
Agent Swarm handles PR reviews with high fidelity, especially for inline comments [docs-site/content/docs/(documentation)/guides/github-integration.mdx:86]().
- **Inline Comments**: If a review has no top-level body but contains inline comments, the system fetches the full comment bundle [src/tests/github-handlers-inline-comments.test.ts:1-9]().
- **Contextualization**: Inline comments are appended to the task description with `path:line` context [src/tests/github-handlers-inline-comments.test.ts:163-167]().
- **State Info**: Maps GitHub review states (`approved`, `changes_requested`, etc.) to emojis and labels [src/github/handlers.ts:66-79]().

### CI/CD and Suppressed Events
To prevent "cascade" behavior (e.g., agents auto-merging without human oversight), certain events are suppressed from task creation by default but emitted to the internal `workflowEventBus` [docs-site/content/docs/(documentation)/guides/github-integration.mdx:88-96]().
- **Suppressed**: PR closed/merged, PR synchronize (new commits), and CI failures (check_run, check_suite) [src/tests/github-event-filter.test.ts:93-129]().
- **CI Info**: Provides mapping for check conclusions (`success` -> ✅, `failure` -> ❌) for display [src/github/handlers.ts:84-106]().

**Sources:** [src/github/handlers.ts:66-230](), [src/github/mentions.ts:25-58](), [docs-site/content/docs/(documentation)/guides/github-integration.mdx:53-96](), [src/tests/github-handlers-inline-comments.test.ts:1-170]()

---

## Prompt Templates

GitHub tasks are initialized using standardized prompt templates registered in the system [src/github/templates.ts:1-9]().

| Template ID | Description |
|-------------|-------------|
| `github.pull_request.assigned` | Header: `[GitHub PR #{{pr_number}}] {{pr_title}}` [src/github/templates.ts:63-64]() |
| `github.pull_request.review_requested` | Used when the bot is requested as a reviewer [src/github/templates.ts:91-92]() |
| `github.issue.mentioned` | Used for @mentions in issues [src/github/templates.ts:250]() |
| `common.delegation_instruction` | Standard instruction: `⚠️ As lead, DELEGATE this task...` [src/github/templates.ts:17-21]() |

Templates use `{{variable}}` syntax and can include suggested commands like `/review-pr` or `/implement-issue` [src/github/templates.ts:26-56]().

**Sources:** [src/github/templates.ts:1-250](), [src/github/handlers.ts:109-124]()

---

## Bot Reactions (Eyes Emoji)

Acknowledging work is handled via the "Eyes" reaction mechanism [docs-site/content/docs/(documentation)/guides/github-integration.mdx:102-105]().

- **Trigger**: When an agent picks up a GitHub-sourced task and transitions it to `in_progress` [docs-site/content/docs/(documentation)/guides/github-integration.mdx:103]().
- **Target Entities**:
    - Issue/PR comments [docs-site/content/docs/(documentation)/guides/github-integration.mdx:107]()
    - PR review comments (inline) [docs-site/content/docs/(documentation)/guides/github-integration.mdx:108]()
    - Issues/PRs themselves (when assigned or labeled) [docs-site/content/docs/(documentation)/guides/github-integration.mdx:110]()
- **Implementation**: Uses GraphQL for PR reviews as the REST API does not support review reactions [docs-site/content/docs/(documentation)/guides/github-integration.mdx:109]().

**Sources:** [docs-site/content/docs/(documentation)/guides/github-integration.mdx:98-111](), [src/github/reactions.ts:14-29]()

---

# Page: GitHub Workflow Commands

# GitHub Workflow Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/commands/close-issue.md](plugin/commands/close-issue.md)
- [plugin/commands/create-pr.md](plugin/commands/create-pr.md)
- [plugin/commands/implement-issue.md](plugin/commands/implement-issue.md)
- [plugin/commands/respond-github.md](plugin/commands/respond-github.md)
- [plugin/commands/review-pr.md](plugin/commands/review-pr.md)
- [plugin/pi-skills/create-pr/SKILL.md](plugin/pi-skills/create-pr/SKILL.md)
- [plugin/pi-skills/implement-issue/SKILL.md](plugin/pi-skills/implement-issue/SKILL.md)
- [plugin/pi-skills/review-pr/SKILL.md](plugin/pi-skills/review-pr/SKILL.md)
- [src/github/handlers.ts](src/github/handlers.ts)
- [src/github/index.ts](src/github/index.ts)
- [src/github/mentions-aliases.test.ts](src/github/mentions-aliases.test.ts)
- [src/github/mentions.test.ts](src/github/mentions.test.ts)
- [src/github/mentions.ts](src/github/mentions.ts)
- [src/github/templates.ts](src/github/templates.ts)
- [src/github/types.ts](src/github/types.ts)
- [src/tests/github-event-filter.test.ts](src/tests/github-event-filter.test.ts)
- [src/tests/github-event-labels.test.ts](src/tests/github-event-labels.test.ts)
- [src/tests/github-handlers-inline-comments.test.ts](src/tests/github-handlers-inline-comments.test.ts)
- [templates/official/reviewer/CLAUDE.md](templates/official/reviewer/CLAUDE.md)
- [templates/official/reviewer/SOUL.md](templates/official/reviewer/SOUL.md)
- [thoughts/shared/plans/2026-01-13-github-assignment-handling.md](thoughts/shared/plans/2026-01-13-github-assignment-handling.md)

</details>



This page documents the agent commands available for GitHub workflow automation. These commands enable agents to interact with GitHub repositories through the `gh` CLI and git operations, implementing issues, reviewing pull requests, and managing the development lifecycle.

For information about how GitHub events trigger task creation, see [GitHub Integration](#6.2). For the underlying MCP tools that power these commands, see [MCP Server and Tools](#2.4).

## Overview

GitHub workflow commands are specialized agent commands that provide structured procedures for common GitHub operations. When tasks are created from GitHub webhooks, the system embeds command suggestions in task descriptions to guide agents toward appropriate actions [src/github/handlers.ts:111-124](). These commands abstract complex multi-step workflows (cloning repos, checking out branches, running tests, posting comments) into documented procedures that agents can follow.

All commands operate on repositories cloned to the agent's personal workspace at `/workspace/personal/<repo-name>` and use the GitHub CLI (`gh`) for API operations.

**Sources:** [src/github/handlers.ts:111-124](), [plugin/commands/review-pr.md:1-113](), [plugin/commands/implement-issue.md:1-132]()

## Command Architecture

### Command Discovery and Suggestion Flow

```mermaid
graph TB
    Webhook["GitHub Webhook Event<br/>(PR, Issue, Comment)"]
    Handler["Event Handler<br/>handlePullRequest()<br/>handleIssue()<br/>handleComment()"]
    GetSuggestions["getCommandSuggestions()<br/>src/github/handlers.ts:111-124"]
    TaskDesc["Task Description with<br/>Command Suggestions"]
    DB["Database<br/>createTaskWithSiblingAwareness()"]
    Agent["Agent Execution"]
    CommandDocs["Command Documentation<br/>plugin/commands/*.md"]
    
    Webhook --> Handler
    Handler --> GetSuggestions
    GetSuggestions -->|"taskType:<br/>github-pr<br/>github-issue<br/>github-comment"| TaskDesc
    TaskDesc --> DB
    DB --> Agent
    Agent -->|"Reads procedure from"| CommandDocs
    
    note1["💡 Suggested: /review-pr or /respond-github"]
    note2["💡 Suggested: /implement-issue or /respond-github"]
    note3["💡 Suggested: /respond-github"]
    
    GetSuggestions -.->|"github-pr"| note1
    GetSuggestions -.->|"github-issue"| note2
    GetSuggestions -.->|"github-comment"| note3
```

**Sources:** [src/github/handlers.ts:111-124](), [src/github/handlers.ts:201-260](), [src/github/handlers.ts:5-5]()

### Command Categories

| Category | Commands | Purpose |
|----------|----------|---------|
| **Issue Management** | `/implement-issue`<br/>`/respond-github`<br/>`/close-issue` | Implement features, respond to questions, close issues with summaries |
| **Pull Request Operations** | `/review-pr`<br/>`/create-pr`<br/>`/respond-github` | Review code, create PRs from branches, respond to comments |
| **Repository Operations** | All commands | Clone repos, manage branches, commit changes, push updates |

**Sources:** [plugin/commands/]()

## Core Commands

### /review-pr Command

Reviews GitHub pull requests by analyzing changes and providing structured feedback with optional inline comments.

**Arguments:**
- `pr-number-or-url`: PR number (e.g., `123`) or full URL (e.g., `https://github.com/owner/repo/pull/123`)

**Key Workflow Steps:**

```mermaid
sequenceDiagram
    participant Agent
    participant Workspace as "/workspace/personal/<repo>"
    participant GitHubCLI as "gh CLI"
    participant GitHubAPI as "GitHub API"
    
    Agent->>Workspace: Clone repo if not exists<br/>gh repo clone owner/repo
    Agent->>Workspace: cd /workspace/personal/repo<br/>git fetch origin
    Agent->>GitHubCLI: gh pr checkout <pr-number>
    Agent->>GitHubCLI: gh pr view <pr-number> --json<br/>(title, body, author, changes)
    Agent->>GitHubCLI: gh pr diff <pr-number>
    
    Agent->>GitHubCLI: gh pr checks <pr-number>
    Note over Agent: Mandatory CI Status Check
    
    Agent->>Agent: Analyze diff for:<br/>- Security issues<br/>- Logic errors<br/>- Performance concerns<br/>- Code quality
    
    opt Run tests locally
        Agent->>Workspace: bun test<br/>bun tsc --noEmit
    end
    
    Agent->>GitHubCLI: gh pr review <pr-number><br/>--approve/--request-changes/--comment<br/>--body "Review feedback"
    
    opt Post inline comments
        Agent->>GitHubAPI: Get commit SHA:<br/>gh pr view --json headRefOid
        loop For each issue found
            Agent->>GitHubAPI: gh api repos/owner/repo/pulls/<pr>/comments<br/>-f commit_id -f path -f line -f side -f body
        end
    end
```

**Hard Rules for Reviewers** [templates/official/reviewer/CLAUDE.md:38-54]():
- **CI Checks Must Pass**: Verify all CI checks pass via `gh pr checks`. If failing, `REQUEST_CHANGES` is mandatory [plugin/commands/review-pr.md:25-30]().
- **Tests Are Mandatory**: Every code change must include corresponding tests. If missing, `REQUEST_CHANGES` is mandatory [plugin/commands/review-pr.md:37-47]().

**Review Analysis Categories** [plugin/commands/review-pr.md:48-57]():
- Security: SQL injection, XSS, secrets in code.
- Logic: Off-by-one errors, null handling, edge cases.
- Performance: N+1 queries, unnecessary loops, memory leaks.
- Quality: Naming, complexity, duplication, error handling.

**Inline Comment API** [plugin/commands/review-pr.md:71-85]():
```bash
gh api repos/<owner>/<repo>/pulls/<pr-number>/comments \
  --method POST \
  -f commit_id="$COMMIT_SHA" \
  -f path="src/path/to/file.ts" \
  -f line=42 \
  -f side="RIGHT" \
  -f body="Your inline comment here."
```

**Sources:** [plugin/commands/review-pr.md:1-113](), [templates/official/reviewer/CLAUDE.md:38-54]()

### /implement-issue Command

Implements GitHub issues by creating feature branches, writing code, and submitting pull requests.

**Arguments:**
- `issue-number-or-url`: Issue number (e.g., `123`) or full URL (e.g., `https://github.com/owner/repo/issues/123`)

**Implementation Flow:**

```mermaid
graph TB
    FetchIssue["1. Fetch Issue Details<br/>gh issue view <number> --json<br/>Parse requirements and acceptance criteria"]
    CloneRepo["2. Clone Repository<br/>/workspace/personal/repo-name<br/>git checkout main && git pull"]
    CreateBranch["3. Create Feature Branch<br/>git checkout -b fix/issue-N-description"]
    Implement["4. Implement Changes<br/>- Explore codebase<br/>- Plan approach<br/>- Write code<br/>- Add tests<br/>- Verify functionality"]
    Commit["5. Commit Changes<br/>git add -A<br/>git commit -m 'Fix #N: description'<br/>Use conventional commits if applicable"]
    Push["6. Push Branch<br/>git push -u origin HEAD"]
    CreatePR["7. Create Pull Request<br/>gh pr create --title --body<br/>Include 'Fixes #N' in description"]
    Comment["8. Report Back<br/>Comment on issue with PR URL<br/>gh issue comment <number>"]
    
    FetchIssue --> CloneRepo
    CloneRepo --> CreateBranch
    CreateBranch --> Implement
    Implement --> Commit
    Commit --> Push
    Push --> CreatePR
    CreatePR --> Comment
```

**Branch Naming Convention** [plugin/commands/implement-issue.md:50-58]():
- Pattern: `fix/issue-<number>-<short-description>`

**Commit Message Format** [plugin/commands/implement-issue.md:74-84]():
```
Fix #<issue-number>: <short description>

<longer description if needed>
```

**Sources:** [plugin/commands/implement-issue.md:1-132]()

### /respond-github Command

Posts responses to GitHub issues or pull requests, handling threaded discussions.

**Arguments:**
- `issue-or-pr-number-or-url`: Number (e.g., `123`) or full GitHub URL

**Context Fetching** [plugin/commands/respond-github.md:41-49]():
```bash
# For issues
gh issue view <number> --json title,body,author,labels,comments,state

# For PRs
gh pr view <number> --json title,body,author,comments,state,reviews
```

**Sources:** [plugin/commands/respond-github.md:1-95]()

## Command Suggestion System

### Task Description Embedding

When GitHub webhooks create tasks, handlers embed command suggestions based on task type.

**Command Suggestion Logic** [src/github/handlers.ts:111-124]():

```typescript
function getCommandSuggestions(taskType: string, targetType?: string): string {
  switch (taskType) {
    case "github-pr":
      return "💡 Suggested: /review-pr or /respond-github";
    case "github-issue":
      return "💡 Suggested: /implement-issue or /respond-github";
    case "github-comment":
      return targetType === "PR"
        ? "💡 Suggested: /respond-github or /review-pr"
        : "💡 Suggested: /respond-github";
    default:
      return "";
  }
}
```

### Prompt Templates

The system uses a registry of templates to format task descriptions for GitHub events [src/github/templates.ts:1-12]().

| Template ID | Description | Suggestions |
|-------------|-------------|-------------|
| `github.pull_request.assigned` | Bot assigned to PR | `/review-pr` or `/respond-github` |
| `github.pull_request.review_requested` | Bot requested for review | `/review-pr` or `/respond-github` |
| `github.issues.assigned` | Bot assigned to issue | `/implement-issue` or `/respond-github` |
| `github.issue_comment.created` | Mention in issue comment | `/respond-github` |

**Sources:** [src/github/templates.ts:17-105](), [src/github/handlers.ts:111-124]()

## Repository Management

### Workspace Structure

All GitHub operations use a consistent workspace layout:

```
/workspace/
└── personal/
    ├── repo-1/
    │   ├── .git/
    │   └── ... (source code)
    └── repo-2/
        ├── .git/
        └── ... (source code)
```

**Clone Pattern** [plugin/commands/review-pr.md:22-23]():
```bash
# Clone with gh repo clone if needed
gh repo clone <owner>/<repo> /workspace/personal/<repo-name>
```

**Sources:** [plugin/commands/review-pr.md:22-23](), [plugin/commands/implement-issue.md:34-37]()

## GitHub CLI Usage

All commands rely on `gh` CLI for GitHub API operations. The CLI is authenticated during container initialization using the `GITHUB_TOKEN` provided by the installation token mechanism [src/github/handlers.ts:6-6]().

### Common gh Commands

| Operation | Command | Purpose |
|-----------|---------|---------|
| View Checks | `gh pr checks <number>` | Verify CI status [plugin/commands/review-pr.md:27-27]() |
| PR Diff | `gh pr diff <number>` | Analyze changes [plugin/commands/review-pr.md:23-23]() |
| PR Review | `gh pr review <number> --approve` | Submit verdict [plugin/commands/review-pr.md:64-64]() |
| PR View | `gh pr view <number> --json headRefOid` | Get metadata for API calls [plugin/commands/review-pr.md:75-75]() |
| Issue View | `gh issue view <number> --json title` | Get issue requirements [plugin/commands/implement-issue.md:26-26]() |
| Create PR | `gh pr create --title "..." --body "..."` | Submit implementation [plugin/commands/implement-issue.md:103-103]() |

**Sources:** [plugin/commands/review-pr.md:1-113](), [plugin/commands/implement-issue.md:1-132]()

## Integration with Task System

### Finding Related Tasks

Handlers use `findTaskByVcs` or specific GitHub metadata queries to locate existing tasks for a repo/number when creating follow-up notifications.

**Query Pattern** [thoughts/shared/plans/2026-01-13-github-assignment-handling.md:142-156]():
```typescript
export function findTaskByGitHub(
  githubRepo: string,
  githubNumber: number,
): AgentTask | null {
  const row = getDb()
    .prepare<AgentTaskRow, [string, number]>(
      `SELECT * FROM agent_tasks
       WHERE githubRepo = ? AND githubNumber = ?
       AND status NOT IN ('completed', 'failed')
       ORDER BY createdAt DESC
       LIMIT 1`,
    )
    .get(githubRepo, githubNumber);
  return row ? rowToAgentTask(row) : null;
}
```

**Sources:** [src/github/handlers.ts:1-5](), [thoughts/shared/plans/2026-01-13-github-assignment-handling.md:142-156]()

---

# Page: GitLab, Jira, and Linear Integrations

# GitLab, Jira, and Linear Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/api-reference/trackers.mdx](docs-site/content/docs/api-reference/trackers.mdx)
- [src/agentmail/templates.ts](src/agentmail/templates.ts)
- [src/be/date-utils.ts](src/be/date-utils.ts)
- [src/be/db-queries/oauth.ts](src/be/db-queries/oauth.ts)
- [src/be/db-queries/tracker.ts](src/be/db-queries/tracker.ts)
- [src/be/migrations/030_iso8601_date_consistency.sql](src/be/migrations/030_iso8601_date_consistency.sql)
- [src/commands/templates.ts](src/commands/templates.ts)
- [src/gitlab/templates.ts](src/gitlab/templates.ts)
- [src/http/active-sessions.ts](src/http/active-sessions.ts)
- [src/http/agents.ts](src/http/agents.ts)
- [src/http/config.ts](src/http/config.ts)
- [src/http/core.ts](src/http/core.ts)
- [src/http/ecosystem.ts](src/http/ecosystem.ts)
- [src/http/session-data.ts](src/http/session-data.ts)
- [src/http/trackers/jira.ts](src/http/trackers/jira.ts)
- [src/http/trackers/linear.ts](src/http/trackers/linear.ts)
- [src/jira/app.ts](src/jira/app.ts)
- [src/jira/client.ts](src/jira/client.ts)
- [src/jira/oauth.ts](src/jira/oauth.ts)
- [src/jira/sync.ts](src/jira/sync.ts)
- [src/jira/webhook-lifecycle.ts](src/jira/webhook-lifecycle.ts)
- [src/linear/app.ts](src/linear/app.ts)
- [src/linear/oauth.ts](src/linear/oauth.ts)
- [src/linear/outbound.ts](src/linear/outbound.ts)
- [src/linear/sync.ts](src/linear/sync.ts)
- [src/linear/templates.ts](src/linear/templates.ts)
- [src/linear/webhook.ts](src/linear/webhook.ts)
- [src/oauth/ensure-token.ts](src/oauth/ensure-token.ts)
- [src/oauth/keepalive.ts](src/oauth/keepalive.ts)
- [src/oauth/wrapper.ts](src/oauth/wrapper.ts)
- [src/tests/context-key-db.test.ts](src/tests/context-key-db.test.ts)
- [src/tests/date-utils.test.ts](src/tests/date-utils.test.ts)
- [src/tests/db-queries-oauth.test.ts](src/tests/db-queries-oauth.test.ts)
- [src/tests/ensure-token.test.ts](src/tests/ensure-token.test.ts)
- [src/tests/jira-webhook-lifecycle.test.ts](src/tests/jira-webhook-lifecycle.test.ts)
- [src/tests/linear-outbound-sync.test.ts](src/tests/linear-outbound-sync.test.ts)
- [src/tests/linear-webhook.test.ts](src/tests/linear-webhook.test.ts)
- [src/tests/mcp-tools-user.test.ts](src/tests/mcp-tools-user.test.ts)
- [src/tests/oauth-keepalive.test.ts](src/tests/oauth-keepalive.test.ts)
- [src/tests/send-task-requested-by.test.ts](src/tests/send-task-requested-by.test.ts)
- [src/tests/tool-call-progress.test.ts](src/tests/tool-call-progress.test.ts)
- [src/tests/workflow-hitl-routing.test.ts](src/tests/workflow-hitl-routing.test.ts)
- [src/tools/resolve-user.ts](src/tools/resolve-user.ts)
- [src/tools/tracker/tracker-status.ts](src/tools/tracker/tracker-status.ts)
- [thoughts/taras/plans/2026-03-16-route-wrapper-openapi.md](thoughts/taras/plans/2026-03-16-route-wrapper-openapi.md)
- [thoughts/taras/plans/2026-03-19-ticket-tracker-linear-integration.md](thoughts/taras/plans/2026-03-19-ticket-tracker-linear-integration.md)

</details>



This page documents the integration layer for external issue trackers. The system supports bidirectional synchronization, webhook-driven task creation, and OAuth-managed credential lifecycles for GitLab, Jira, and Linear.

## High-Level Architecture

The integration architecture relies on a "Tracker" abstraction that maps external entities (Issues, AgentSessions) to internal `AgentTask` objects.

### Data Flow: Inbound vs. Outbound
*   **Inbound Sync**: Webhooks from external platforms are received, verified, and translated into Swarm tasks using platform-specific templates.
*   **Outbound Sync**: Internal `workflowEventBus` events (e.g., `task.completed`, `task.progress`) trigger updates back to the source platform, such as posting comments or updating session states.

### Code-to-Entity Mapping

The following diagram bridges the natural language concepts of "Webhooks" and "Sync" to the specific classes and functions in the codebase.

**Integration Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LB["Linear Issue"]
        JW["Jira Webhook"]
        OS["Outbound Sync"]
    end

    subgraph "Code Entity Space"
        direction LR
        subgraph "Linear Logic"
            LW["handleLinearWebhook"]
            LS["postAgentActivity"]
            LG["shouldCreateTaskFromLinearEvent"]
        end
        
        subgraph "Jira Logic"
            JH["handleJiraWebhook"]
            JO["ensureTokenOrThrow"]
        end

        subgraph "Event System"
            EB["workflowEventBus"]
        end
    end

    LB --> LW
    JW --> JH
    OS --> EB
    LW --> LG
    EB --> LS
```
**Sources:** [src/linear/webhook.ts:22-24](), [src/linear/sync.ts:62-67](), [src/linear/outbound.ts:11-21](), [src/oauth/ensure-token.ts:105-106]()

---

## Linear Integration

Linear integration is the most advanced, supporting "AgentSessions" which allow agents to report internal thoughts and tool actions directly into the Linear UI.

### Inbound Webhook Handling
Webhooks are received via `handleLinearWebhook`, which performs HMAC verification using `LINEAR_SIGNING_SECRET` [src/linear/webhook.ts:22-24]().
1.  **Verification**: `verifyLinearWebhook` checks the `linear-signature` header [src/linear/webhook.ts:23-23]().
2.  **Deduplication**: Uses the `linear-delivery` header to prevent processing the same event twice [src/tests/linear-webhook.test.ts:128-146]().
3.  **Gating**: `shouldCreateTaskFromLinearEvent` filters events based on labels (e.g., "Swarm Ready") and state types [src/linear/gate.ts:27-28]().

### Outbound Synchronization
The `initLinearOutboundSync` function subscribes to the `workflowEventBus` to sync task updates back to Linear [src/linear/outbound.ts:11-21]().

| Event | Action in Linear |
| :--- | :--- |
| `task.created` | Posts an "action" activity to the AgentSession [src/linear/outbound.ts:35-50]() |
| `task.progress` | Updates the AgentSession with structured progress cards [src/linear/outbound.ts:56-70]() |
| `task.completed` | Ends the AgentSession with a "response" or posts a comment [src/linear/outbound.ts:72-120]() |
| `task.failed` | Ends the AgentSession with an "error" status [src/linear/outbound.ts:122-170]() |

**Sources:** [src/linear/webhook.ts:22-24](), [src/linear/sync.ts:194-200](), [src/linear/outbound.ts:11-21](), [src/linear/gate.ts:27-28]()

---

## Jira and GitLab Integration

Jira and GitLab follow a similar pattern but focus on issue comments and status transitions rather than the session-based UI of Linear.

### Jira OAuth and Sync
Jira requires strict OAuth 2.0 token rotation. The system uses a centralized `ensureToken` mechanism to handle this.
*   **Token Refresh**: `ensureTokenOrThrow` is called before API interactions to check if tokens expire within a buffer window (default 5 mins) [src/oauth/ensure-token.ts:86-106]().
*   **Keepalive**: A background process `runKeepalive` refreshes tokens every 12 hours to prevent refresh token expiration [src/oauth/keepalive.ts:5-9]().

### Webhook Translation
Webhooks from these platforms are translated into tasks using `resolveTemplate` and platform-specific definitions in `src/jira/templates.ts` and `src/gitlab/templates.ts`.

**Sources:** [src/oauth/ensure-token.ts:105-106](), [src/oauth/keepalive.ts:5-9](), [src/linear/sync.ts:19-20]()

---

## Technical Implementation Details

### Tracker Abstraction
The system uses the `tracker_sync` table to maintain the mapping between internal `taskId` and external `externalId` [src/be/db-queries/tracker.ts:12-16]().

**Task-to-Tracker Lifecycle**
```mermaid
sequenceDiagram
    participant P as Platform (Linear/Jira)
    participant W as Webhook Handler
    participant D as Database (tracker_sync)
    participant A as Agent Swarm

    P->>W: Webhook Event (Issue Created)
    W->>W: Verify Signature
    W->>D: createTrackerSync(externalId, "task")
    W->>A: createTaskWithSiblingAwareness()
    A->>D: Update task status
    D-->>A: Task assigned to agent
    A->>P: postAgentActivity / createComment
```
**Sources:** [src/be/db-queries/tracker.ts:12-16](), [src/linear/sync.ts:21-22](), [src/linear/webhook.ts:22-24]()

### OAuth Refresh Mechanism
To prevent race conditions during token refresh (e.g., multiple agents refreshing at once), the system uses a file-based or DB-based lock:
1.  **Lock Acquisition**: `acquireOAuthRefreshLock` is called for the specific provider [src/oauth/ensure-token.ts:124-124]().
2.  **Refresh**: `refreshAccessToken` exchanges the refresh token for a new access token [src/oauth/ensure-token.ts:150-150]().
3.  **Persistence**: New tokens are stored in the `oauth_apps` table [src/be/db-queries/oauth.ts:7-9]().

**Sources:** [src/oauth/ensure-token.ts:124-150](), [src/be/db-queries/oauth.ts:7-9]()

### Integration Reloading
When configuration keys are updated via the API, the system triggers a debounced reload of all integrations to pick up new credentials without a restart.
*   **Function**: `reloadGlobalConfigsAndIntegrations` [src/http/core.ts:61-87]().
*   **Debouncing**: `scheduleIntegrationsReload` coalesces multiple rapid updates into a single re-initialization [src/http/core.ts:109-140]().

**Sources:** [src/http/core.ts:61-140](), [src/http/config.ts:104-109]()

---

# Page: Service Management

# Service Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.worker](Dockerfile.worker)
- [api-entrypoint.sh](api-entrypoint.sh)
- [bun.lock](bun.lock)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [scripts/seed.default.json](scripts/seed.default.json)
- [scripts/seed.ts](scripts/seed.ts)
- [src/prompts/defaults.ts](src/prompts/defaults.ts)
- [src/tests/generate-default-claude-md.test.ts](src/tests/generate-default-claude-md.test.ts)
- [src/tests/generate-identity-templates.test.ts](src/tests/generate-identity-templates.test.ts)
- [src/tests/register-service-security.test.ts](src/tests/register-service-security.test.ts)
- [src/tools/join-swarm.ts](src/tools/join-swarm.ts)
- [src/tools/read-messages.ts](src/tools/read-messages.ts)
- [src/tools/register-service.ts](src/tools/register-service.ts)

</details>



This document explains how agents in the swarm manage long-running background services via PM2 (Process Manager 2). The service management system enables agents to start, monitor, and maintain persistent processes such as web servers, APIs, and background workers that continue running beyond individual task executions.

For information about agent lifecycle and task execution, see [Agent Lifecycle and Execution](#3.3). For details on the Docker environment where services run, see [Docker Environment](#3.4).

---

## Overview

The service management system provides agents with the capability to run persistent background processes that survive task completion and even container restarts. This is essential for:

- **Web Applications**: HTTP servers exposing APIs or user interfaces.
- **Background Workers**: Long-running data processing or monitoring tasks.
- **Development Services**: Database servers, caching layers, or message queues.
- **Integration Points**: Webhooks receivers or event listeners.

All services are managed by **PM2** for process lifecycle control and registered in the **SQLite database** for discovery. Services are exposed via a derived URL based on the `AGENT_ID` and `SWARM_URL` [src/tools/register-service.ts:72-75]().

---

## Service Registry

The service registry is the central source of truth for all persistent processes running within the swarm. It tracks service configuration, ownership, and health status.

### Database Schema
Services are stored in the `services` table, which includes fields for the owning `agentId`, execution `script`, `interpreter` (node, bun, or python3), and current `status` (starting, healthy, unhealthy, or stopped) [src/tools/register-service.ts:144-155]().

### Management Tools
Agents interact with the registry through specific MCP tools:
- `register-service`: Validates paths and interpreters before persisting service metadata [src/tools/register-service.ts:68-185]().
- `join-swarm`: Although primarily for agents, this tool initializes the environment where services can be registered [src/tools/join-swarm.ts:12-161]().

For details, see [Service Registry](#7.1).

### Natural Language to Code Entity Mapping: Registry

| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| Service Record | `ServiceSchema` | [src/tools/register-service.ts:6]() |
| Registration Logic | `upsertService` | [src/tools/register-service.ts:144]() |
| Path Validation | `validatePathInsideAllowedRoots` | [src/tools/register-service.ts:26-47]() |
| Interpreter Check | `ALLOWED_INTERPRETERS` | [src/tools/register-service.ts:10]() |

**Sources**: [src/tools/register-service.ts:1-185](), [src/tools/join-swarm.ts:1-162]()

---

## PM2 Integration

The system leverages PM2 for process daemonization and auto-restart capabilities. Integration is handled through a combination of environment configuration and dynamic ecosystem generation.

### Ecosystem Configuration
The swarm uses a dynamic `ecosystem.config.js` to manage process lifecycles. This configuration is often fetched or generated to ensure that when a worker container restarts, all previously registered services are automatically resurrected.

### Entrypoint Execution
The `api-entrypoint.sh` and `docker-entrypoint.sh` scripts handle the initialization of the service environment, including setting up FUSE mounts for shared storage and preparing the runtime for PM2-managed processes [api-entrypoint.sh:1-57]().

For details, see [PM2 Integration](#7.2).

### Natural Language to Code Entity Mapping: PM2 Lifecycle

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent starts a Service"]
        B["System Restarts"]
    end

    subgraph "Code Entity Space"
        A --> C["register-service Tool"]
        C --> D["upsertService (DB)"]
        B --> E["api-entrypoint.sh"]
        E --> F["PM2 Daemon Start"]
        F --> G["ecosystem.config.js Fetch"]
    end

    D -.-> G
```

**Sources**: [api-entrypoint.sh:1-57](), [Dockerfile.worker:1-151](), [src/tools/register-service.ts:72-75]()

---

## Security and Isolation

Service management includes strict security boundaries to prevent agents from executing unauthorized system commands:
- **Root Restrictions**: Scripts and working directories must be absolute paths under `/workspace` or `/home/worker` [src/tools/register-service.ts:9-29]().
- **Executable Blocklist**: Agents cannot register system binaries (e.g., `/bin/bash`) as services [src/tools/register-service.ts:11-18]().
- **Shell Metacharacters**: Arguments are scrubbed for characters like `;`, `&`, `|`, or backticks to prevent shell injection [src/tools/register-service.ts:19-20]().

**Sources**: [src/tools/register-service.ts:9-66](), [src/tests/register-service-security.test.ts:92-177]()

---

# Page: Service Registry

# Service Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/api-reference/trackers.mdx](docs-site/content/docs/api-reference/trackers.mdx)
- [src/http/active-sessions.ts](src/http/active-sessions.ts)
- [src/http/agents.ts](src/http/agents.ts)
- [src/http/config.ts](src/http/config.ts)
- [src/http/core.ts](src/http/core.ts)
- [src/http/ecosystem.ts](src/http/ecosystem.ts)
- [src/http/session-data.ts](src/http/session-data.ts)
- [src/http/trackers/jira.ts](src/http/trackers/jira.ts)
- [src/http/trackers/linear.ts](src/http/trackers/linear.ts)
- [src/jira/app.ts](src/jira/app.ts)
- [src/linear/app.ts](src/linear/app.ts)
- [src/linear/oauth.ts](src/linear/oauth.ts)
- [src/prompts/defaults.ts](src/prompts/defaults.ts)
- [src/tests/generate-default-claude-md.test.ts](src/tests/generate-default-claude-md.test.ts)
- [src/tests/generate-identity-templates.test.ts](src/tests/generate-identity-templates.test.ts)
- [src/tests/register-service-security.test.ts](src/tests/register-service-security.test.ts)
- [src/tools/join-swarm.ts](src/tools/join-swarm.ts)
- [src/tools/read-messages.ts](src/tools/read-messages.ts)
- [src/tools/register-service.ts](src/tools/register-service.ts)
- [src/tools/tracker/tracker-status.ts](src/tools/tracker/tracker-status.ts)
- [thoughts/taras/plans/2026-03-16-route-wrapper-openapi.md](thoughts/taras/plans/2026-03-16-route-wrapper-openapi.md)

</details>



## Purpose and Scope

The Service Registry provides a centralized system for agents to register, track, and discover long-running background services managed by PM2. It maintains a database-backed catalog of all services across the agent swarm, including their current health status, network configuration, and PM2 execution parameters.

This document covers service registration, status tracking, and discovery mechanisms via the `register-service` tool, the `join-swarm` tool for initial agent setup, and the ecosystem endpoint.

## Overview

The Service Registry enables agents to:
- Register new background services with PM2 configuration using the `register-service` tool [src/tools/register-service.ts:70]().
- Join the swarm and initialize profile metadata using `join-swarm` [src/tools/join-swarm.ts:14]().
- Track service health status (starting, healthy, unhealthy, stopped) [src/be/db.ts:2934-2958]().
- Discover services by agent or status via the ecosystem handler [src/http/ecosystem.ts:7]().
- Update service metadata and health state.

All services are associated with an agent owner and stored in the `services` table in the SQLite database [src/be/db.ts:144-164]().

Sources: [src/be/db.ts:144-164](), [src/types.ts:176-202](), [src/tools/register-service.ts:70-75]()

## Service Data Model

### Service Schema

Each service record contains the following fields defined in the database and `ServiceSchema`:

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Unique service identifier [src/be/db.ts:145](). |
| `agentId` | UUID | Owner agent (foreign key to agents table) [src/be/db.ts:146](). |
| `name` | string | Service name (unique per agent). Derived from agent ID for subdomains [src/tools/register-service.ts:135](). |
| `port` | integer | Port number (fixed at 3000 for worker services) [src/tools/register-service.ts:136](). |
| `description` | string | Optional service description [src/be/db.ts:148](). |
| `url` | string | Service URL (e.g., `https://{agentId}.{SWARM_URL}`) [src/tools/register-service.ts:137](). |
| `healthCheckPath` | string | Health check endpoint (default "/health") [src/tools/register-service.ts:149](). |
| `status` | ServiceStatus | Current status (starting/healthy/unhealthy/stopped) [src/types.ts:177](). |
| `script` | string | Absolute path to executable script [src/tools/register-service.ts:138](). |
| `cwd` | string | Working directory for execution [src/tools/register-service.ts:139](). |
| `interpreter` | string | Runtime interpreter (node/python3/bun) [src/tools/register-service.ts:140](). |
| `args` | string[] | Command-line arguments [src/tools/register-service.ts:141](). |
| `env` | object | Environment variables [src/be/db.ts:156](). |
| `metadata` | object | Additional metadata [src/be/db.ts:157](). |

Sources: [src/types.ts:179-202](), [src/be/db.ts:144-164](), [src/tools/register-service.ts:134-155]()

### Service Status States

```mermaid
stateDiagram-v2
    [*] --> starting: "upsertService()"
    starting --> healthy: "updateServiceStatus('healthy')"
    starting --> unhealthy: "Health check failed"
    starting --> stopped: "deleteService()"
    
    healthy --> unhealthy: "Health check failed"
    healthy --> stopped: "Stop request"
    
    unhealthy --> healthy: "Health recovered"
    unhealthy --> stopped: "Stop request"
    
    stopped --> [*]
    
    note right of starting
        Initial state when service
        is first registered
    end note
    
    note right of healthy
        Service is running and
        responding to health checks
    end note
```

Sources: [src/types.ts:177](), [src/be/db.ts:2934-2958]()

## Service Registration Tools

### Join Swarm Tool
Before an agent can register a service, it must exist in the `agents` table. The `join-swarm` tool handles this initialization [src/tools/join-swarm.ts:14]().

- **Idempotency**: Uses `idempotentHint: true` [src/tools/join-swarm.ts:19]().
- **Profile Generation**: Automatically generates default `CLAUDE.md`, `SOUL.md`, and `IDENTITY.md` templates [src/tools/join-swarm.ts:101-113]().
- **Constraints**: Enforces that only one lead agent exists in the swarm [src/tools/join-swarm.ts:86-90]().

Sources: [src/tools/join-swarm.ts:12-161]()

### Register Service Tool
The `register-service` tool allows an agent to declare a background process [src/tools/register-service.ts:70]().

- **Validation**: Strict path validation ensures scripts and `cwd` are within `/workspace` or `/home/worker` [src/tools/register-service.ts:26-47]().
- **Security**: Rejects shell metacharacters in `args` to prevent injection [src/tools/register-service.ts:57-66]().
- **Interpreters**: Restricted to `node`, `bun`, or `python3` [src/tools/register-service.ts:10]().
- **Persistence**: Calls `upsertService` to create or update the registry entry [src/tools/register-service.ts:144]().

Sources: [src/tools/register-service.ts:68-185](), [src/tests/register-service-security.test.ts:92-176]()

## Service Discovery and Ecosystem

### Ecosystem Endpoint
The ecosystem endpoint allows a worker to discover its own registered services, typically for PM2 reconciliation [src/http/ecosystem.ts:7]().

- **Filtering**: The `handleEcosystem` handler filters services so an agent only sees services it owns [src/tests/register-service-security.test.ts:178-193]().
- **Data Flow**: `handleEcosystem` -> `getServicesByAgentId(agentId)` [src/http/ecosystem.ts:23]().

### Database Discovery Functions
| Function | Purpose |
|----------|---------|
| `getServiceByAgentAndName` | Find a specific service by owner and name [src/be/db.ts:2887](). |
| `getServicesByAgentId` | List all services for a specific agent [src/be/db.ts:2875](). |
| `getAllServices` | Query services across the entire swarm with optional filters [src/be/db.ts:2894](). |

Sources: [src/be/db.ts:2875-2932](), [src/http/ecosystem.ts:7-30]()

## Implementation Diagrams

### Natural Language to Code Entity: Registration Flow
This diagram maps the conceptual "Service Registration" to the actual code entities and database tables.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_REG["'Register a background service'"]
        NL_JOIN["'Join the swarm'"]
    end

    subgraph "Code Entity Space"
        TOOL_JOIN["join-swarm tool<br/>(src/tools/join-swarm.ts)"]
        TOOL_REG["register-service tool<br/>(src/tools/register-service.ts)"]
        DB_UPSERT["upsertService()<br/>(src/be/db.ts)"]
        DB_CREATE_A["createAgent()<br/>(src/be/db.ts)"]
        TABLE_SERVICES[("TABLE: services")]
        TABLE_AGENTS[("TABLE: agents")]
    end

    NL_JOIN --> TOOL_JOIN
    NL_REG --> TOOL_REG
    TOOL_JOIN --> DB_CREATE_A
    DB_CREATE_A --> TABLE_AGENTS
    TOOL_REG --> DB_UPSERT
    DB_UPSERT --> TABLE_SERVICES
```

Sources: [src/tools/join-swarm.ts:92](), [src/tools/register-service.ts:144](), [src/be/db.ts:144-164]()

### Natural Language to Code Entity: Service Discovery
This diagram maps "Finding Services" to the HTTP and Database layers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_DISC["'Discover active services'"]
        NL_PM2["'PM2 process reconciliation'"]
    end

    subgraph "Code Entity Space"
        ROUTE_ECO["GET /api/ecosystem<br/>(src/http/ecosystem.ts)"]
        HANDLER_ECO["handleEcosystem()<br/>(src/http/ecosystem.ts)"]
        DB_GET_AGENT_SERV["getServicesByAgentId()<br/>(src/be/db.ts)"]
        DB_GET_ALL["getAllServices()<br/>(src/be/db.ts)"]
        TABLE_SERVICES[("TABLE: services")]
    end

    NL_DISC --> ROUTE_ECO
    NL_PM2 --> ROUTE_ECO
    ROUTE_ECO --> HANDLER_ECO
    HANDLER_ECO --> DB_GET_AGENT_SERV
    DB_GET_AGENT_SERV --> TABLE_SERVICES
    DB_GET_ALL --> TABLE_SERVICES
```

Sources: [src/http/ecosystem.ts:7](), [src/be/db.ts:2875](), [src/be/db.ts:2894]()

## Database Schema

### Services Table Structure

```mermaid
erDiagram
    services ||--|| agents : "owned by"
    services {
        TEXT id PK "UUID"
        TEXT agentId FK "Owner agent"
        TEXT name "Unique per agent"
        INTEGER port "Fixed 3000 for workers"
        TEXT description
        TEXT url "https://{agentId}.{swarm_url}"
        TEXT healthCheckPath "Default '/health'"
        TEXT status "CHECK: starting/healthy/unhealthy/stopped"
        TEXT script "Absolute path"
        TEXT cwd "Working directory"
        TEXT interpreter "node/python3/bun"
        TEXT args "JSON array"
        TEXT env "JSON object"
        TEXT metadata "JSON object"
        TEXT createdAt "ISO datetime"
        TEXT lastUpdatedAt "ISO datetime"
    }
```

**Constraints:**
- `UNIQUE(agentId, name)`: Prevents duplicate service names per agent [src/be/db.ts:162]().
- `FOREIGN KEY (agentId) REFERENCES agents(id) ON DELETE CASCADE` [src/be/db.ts:163]().
- `CHECK(status IN ('starting', 'healthy', 'unhealthy', 'stopped'))` [src/be/db.ts:160]().

Sources: [src/be/db.ts:144-164](), [src/be/db.ts:236-237]()

---

# Page: PM2 Integration

# PM2 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/swarm-local-e2e/SKILL.md](.claude/skills/swarm-local-e2e/SKILL.md)
- [.dependency-cruiser.cjs](.dependency-cruiser.cjs)
- [.wts-setup.ts](.wts-setup.ts)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile.worker](Dockerfile.worker)
- [LOCAL_TESTING.md](LOCAL_TESTING.md)
- [api-entrypoint.sh](api-entrypoint.sh)
- [bun.lock](bun.lock)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [ecosystem.config.cjs](ecosystem.config.cjs)
- [runbooks/ci.md](runbooks/ci.md)
- [scripts/seed.default.json](scripts/seed.default.json)
- [scripts/seed.ts](scripts/seed.ts)
- [src/tests/fetch-resolved-env.test.ts](src/tests/fetch-resolved-env.test.ts)
- [ui/CLAUDE.md](ui/CLAUDE.md)

</details>



## Purpose and Scope

The agent-swarm system integrates **PM2** (a production process manager for Node.js) to enable agents to manage long-running background services. PM2 provides process lifecycle management, including auto-restart, log management, and state persistence. This integration allows agents to deploy their own APIs, bots, or scheduled scripts that survive container restarts.

The integration is primarily managed through the `Dockerfile.worker` environment setup, the `docker-entrypoint.sh` boot sequence, and a database-driven ecosystem configuration fetched from the MCP server.

---

## PM2 Environment and Installation

PM2 is pre-installed in the worker container and configured to persist state in a shared volume.

### Installation
PM2 is installed as a global npm package during the Docker image build process:
[Dockerfile.worker:210-211]()

### Persistent State Configuration
The `PM2_HOME` environment variable is redirected to `/workspace/.pm2`. This ensures that PM2's internal state (process list, dump files, and logs) is stored on the persistent volume rather than the ephemeral container filesystem:
[Dockerfile.worker:212-212]()

### Resource Constraints
To prevent background services from starving the main agent runner, PM2 is configured with a memory limit. If the PM2 daemon exceeds 500MB, it is automatically restarted:
[Dockerfile.worker:213-213]()

---

## Database-Driven Ecosystem Configuration

While PM2 supports local state persistence via `pm2 save`, the agent-swarm system uses the SQLite database as the primary source of truth for services.

### Service Schema
The `services` table in the database stores configuration fields that map directly to PM2's ecosystem format:
[src/be/db.ts:144-164]()

| Column | Description |
| :--- | :--- |
| `script` | Path to the entrypoint script (e.g., `server.ts`). |
| `cwd` | Current working directory for the process. |
| `interpreter` | Runtime to use (e.g., `bun`, `node`, `python3`). |
| `args` | JSON array of command-line arguments. |
| `env` | JSON object of environment variables. |

### The Ecosystem Endpoint
The HTTP API provides a dynamic endpoint (`/api/services/ecosystem`) that generates a PM2-compatible configuration for a specific agent. During container boot, the entrypoint script fetches this JSON and converts it into a local `ecosystem.config.js` file.

**Code-to-System Mapping:**
```mermaid
graph TD
    subgraph "Code Entity Space"
        DB_Table["services table (src/be/db.ts)"]
        Handler["getEcosystemHandler (src/http/handlers/services.ts)"]
        EntryScript["docker-entrypoint.sh"]
    end

    subgraph "Natural Language Space"
        Persistence["Service Persistence"]
        AutoRestart["Auto-Restart Logic"]
        ConfigGen["Ecosystem Generation"]
    end

    DB_Table --> Persistence
    Handler --> ConfigGen
    EntryScript --> AutoRestart
    
    Persistence -.-> ConfigGen
    ConfigGen -.-> AutoRestart
```
Sources: [src/be/db.ts:144-164](), [docker-entrypoint.sh:255-280]()

---

## Auto-Restart and Restoration Flow

The `docker-entrypoint.sh` script implements a sophisticated restoration flow to ensure services are revived when a container starts or recovers from a crash.

### Restoration Sequence
1. **Initialize PM2**: The daemon is started and `pm2 startup` is configured.
2. **Fetch Ecosystem**: The script calls the API to get the latest service definitions for the current `AGENT_ID`.
3. **Materialize Config**: The JSON response is wrapped in `module.exports` and written to `/workspace/ecosystem.config.js`.
4. **Start Services**: `pm2 start ecosystem.config.js` is executed.
5. **Fallback**: If the API fetch fails, `pm2 resurrect` is called to restore from the local dump file on the persistent volume.

### Boot Diagram
```mermaid
sequenceDiagram
    participant OS as Container OS
    participant EP as docker-entrypoint.sh
    participant API as Swarm API (/api/services/ecosystem)
    participant PM2 as PM2 Daemon

    OS->>EP: Execute Entrypoint
    EP->>PM2: pm2 startup
    EP->>API: curl -H "X-Agent-ID: $AGENT_ID"
    API-->>EP: JSON { apps: [...] }
    EP->>EP: Write ecosystem.config.js
    EP->>PM2: pm2 start ecosystem.config.js
    
    alt API Fetch Fails
        EP->>PM2: pm2 resurrect
    end
    
    EP->>PM2: pm2 list (Verify)
```
Sources: [docker-entrypoint.sh:255-295]()

---

## Service Lifecycle Management

Agents interact with PM2 through standard shell commands and dedicated MCP tools.

### Management Tools
Agents use the following tools to synchronize their local PM2 state with the system-wide registry:
*   `register-service`: Stores the PM2 configuration (script, args, env) in the database.
*   `update-service-status`: Updates health information and heartbeat.
*   `unregister-service`: Removes the service from both the database and PM2.

### Graceful Shutdown
To prevent database corruption or lost state, the entrypoint script traps termination signals (`SIGTERM`, `SIGINT`) to shut down PM2 processes cleanly:
[docker-entrypoint.sh:305-312]()

```bash
cleanup() {
    echo "Shutting down PM2 processes..."
    pm2 kill 2>/dev/null || true
}
trap cleanup EXIT SIGINT SIGTERM
```

### PM2 Integration in Local Development
For local development without Docker, the `ecosystem.config.cjs` file allows developers to run the entire swarm (API, UI, and Agents) using a single PM2 command:
[ecosystem.config.cjs:1-74]()

| App Name | Script / Command | Purpose |
| :--- | :--- | :--- |
| `swarm-api` | `bun src/http.ts` | The core MCP/HTTP server. |
| `swarm-ui` | `bun run dev` (in `/ui`) | The React dashboard. |
| `swarm-worker` | `docker run ...` | A worker agent container. |

Sources: [ecosystem.config.cjs:12-73](), [docker-entrypoint.sh:305-312]()

---

# Page: Observability

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx](docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx)
- [docs-site/content/docs/(documentation)/reference/telemetry.mdx](docs-site/content/docs/(documentation)/reference/telemetry.mdx)
- [src/otel-impl.ts](src/otel-impl.ts)
- [src/otel.ts](src/otel.ts)
- [src/server-runtime-counters.ts](src/server-runtime-counters.ts)
- [src/telemetry.ts](src/telemetry.ts)
- [src/tests/http-semconv-attributes.test.ts](src/tests/http-semconv-attributes.test.ts)
- [src/tests/otel-impl-secret-scrubbing.test.ts](src/tests/otel-impl-secret-scrubbing.test.ts)
- [src/tests/otel-session-cost-metrics.test.ts](src/tests/otel-session-cost-metrics.test.ts)
- [src/tests/runner-tool-spans.test.ts](src/tests/runner-tool-spans.test.ts)
- [src/tests/telemetry-init.test.ts](src/tests/telemetry-init.test.ts)
- [src/tests/tool-registrar-no-input.test.ts](src/tests/tool-registrar-no-input.test.ts)
- [src/tools/utils.ts](src/tools/utils.ts)

</details>



This page provides an overview of the **agent-swarm** observability system, which encompasses logging, cost tracking, system event monitoring, and OpenTelemetry tracing. The system is designed to provide high-fidelity insights into agent execution, financial performance, and system health across distributed worker nodes.

For detailed technical implementation of each subsystem, refer to the child pages linked in each section.

---

## Observability Architecture

The observability stack bridges the gap between raw execution output and structured telemetry. It operates across both the API server and worker runners, utilizing a shared SQLite database for persistence and the OpenTelemetry protocol for distributed tracing.

```mermaid
graph TD
    subgraph "Natural Language Space (Context)"
        Task["Agent Task Description"]
        Prompt["System Prompts"]
    end

    subgraph "Code Entity Space (Observability)"
        subgraph "src/telemetry.ts"
            Track["track() function"]
            InitT["initTelemetry()"]
        end
        subgraph "src/otel.ts & src/otel-impl.ts"
            WithS["withSpan()"]
            Boot["boot()"]
            Scrub["scrubSecrets()"]
        end
        subgraph "src/be/db.ts"
            SLogs["session_logs table"]
            SCosts["session_costs table"]
            ALogs["agent_log table"]
        end
    end

    Task -.->|"Triggers"| WithS
    Track -->|"Writes to"| ALogs
    WithS -->|"Emits"| OTLP["OTLP Backend (SigNoz/Jaeger)"]
    Scrub -->|"Protects"| OTLP
    SLogs -->|"Visualized in"| UI["Web Dashboard"]
```

**Sources:** [src/telemetry.ts:1-20](), [src/otel.ts:61-79](), [src/be/db.ts:167-198]()

---

## Session Logs

Session logs capture the real-time, line-by-line output from agent execution harnesses (e.g., Claude CLI). This system provides the most granular view of an agent's "thinking" process and tool interactions.

- **Real-time Streaming**: Logs are captured via `stdout` from `Bun.spawn` processes and buffered before being flushed to the API.
- **Buffering Strategy**: To balance performance and latency, logs are batched (default 50 lines or 5 seconds) using a `LogBuffer` structure.
- **Parsing**: The UI parses raw JSON lines to distinguish between thinking blocks, tool calls, and system messages.

For details, see [Session Logs](#8.1).

**Sources:** [src/commands/runner.ts:385-442](), [ui/src/components/SessionLogPanel.tsx:53-677]()

---

## Cost Tracking

The cost tracking system aggregates token usage and financial impact for every agent session. It ensures that the "Agent Swarm" remains economically observable.

- **Token Classes**: Tracks `input`, `output`, `cacheRead`, `cacheWrite`, `reasoning`, and `thinking` tokens separately.
- **Pricing Logic**: Costs are calculated based on a pricing cache (populated from `models.dev` or local seeds) and stored in the `session_costs` table.
- **Aggregation**: Provides system-wide, agent-specific, and task-specific usage statistics via HTTP API endpoints.

For details, see [Cost Tracking](#8.2).

**Sources:** [src/be/db.ts:180-198](), [src/otel-impl.ts:34-35](), [src/tests/otel-session-cost-metrics.test.ts:153-192]()

---

## System Event Logs

Structured event logging tracks high-level state changes across the swarm. Unlike session logs, these are atomic events representing the lifecycle of system entities.

- **Event Types**: 19 distinct types including `task_created`, `agent_status_change`, and `workflow_failed`.
- **Anonymized Telemetry**: Optional, anonymized operational metadata can be sent to an external proxy to help maintainers understand usage patterns.
- **PII Protection**: Content such as prompts, task descriptions, and error messages are excluded from external telemetry.

For details, see [System Event Logs](#8.3).

**Sources:** [src/telemetry.ts:179-200](), [src/be/db.ts:90-101](), [docs-site/content/docs/(documentation)/reference/telemetry.mdx:12-29]()

---

## OpenTelemetry Tracing

Distributed tracing provides a visual timeline of requests as they flow through the API server, worker runners, and MCP tools.

- **Service Separation**: The API reports as `agent-swarm-api` while workers report as `agent-swarm`.
- **Context Propagation**: Trace contexts (W3C `traceparent`) are injected into HTTP headers and passed to agent subprocesses to maintain trace continuity.
- **Secret Scrubbing**: A mandatory `scrubSecrets` utility is applied to all span attributes and exception messages before they are exported to an OTLP backend.

For details, see [OpenTelemetry Tracing](#8.4).

**Sources:** [src/otel-impl.ts:122-136](), [src/otel.ts:116-121](), [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx:94-113]()

---

## Trace and Event Correlation

The system correlates diverse observability data using shared identifiers across the code and database.

| Identity Field | Code Symbol | Database Table |
|:---|:---|:---|
| **Session ID** | `sessionId` | `session_logs`, `session_costs` |
| **Agent ID** | `agentId` | `agents`, `agent_log`, `session_costs` |
| **Task ID** | `taskId` | `agent_tasks`, `agent_log`, `session_costs` |
| **Trace ID** | `traceparent` | (OpenTelemetry Spans) |

```mermaid
graph LR
    subgraph "Correlation Logic"
        TR["src/tools/utils.ts: getRequestInfo()"]
        OT["src/otel.ts: injectTraceContext()"]
    end

    subgraph "Context Headers"
        H1["x-agent-id"]
        H2["x-source-task-id"]
        H3["traceparent"]
    end

    TR --> H1
    TR --> H2
    OT --> H3
    
    H1 & H2 & H3 -->|"Linked in"| Span["OTel Span Attributes"]
```

**Sources:** [src/tools/utils.ts:27-59](), [src/otel.ts:116-121](), [src/otel-impl.ts:145-155]()

---

# Page: Session Logs

# Session Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/api-reference/trackers.mdx](docs-site/content/docs/api-reference/trackers.mdx)
- [src/be/memory/raters/llm-summarizer.ts](src/be/memory/raters/llm-summarizer.ts)
- [src/be/memory/raters/llm.ts](src/be/memory/raters/llm.ts)
- [src/be/memory/retrieval-store.ts](src/be/memory/retrieval-store.ts)
- [src/hooks/hook.ts](src/hooks/hook.ts)
- [src/http/active-sessions.ts](src/http/active-sessions.ts)
- [src/http/agents.ts](src/http/agents.ts)
- [src/http/config.ts](src/http/config.ts)
- [src/http/core.ts](src/http/core.ts)
- [src/http/ecosystem.ts](src/http/ecosystem.ts)
- [src/http/session-data.ts](src/http/session-data.ts)
- [src/http/trackers/jira.ts](src/http/trackers/jira.ts)
- [src/http/trackers/linear.ts](src/http/trackers/linear.ts)
- [src/jira/app.ts](src/jira/app.ts)
- [src/linear/app.ts](src/linear/app.ts)
- [src/linear/oauth.ts](src/linear/oauth.ts)
- [src/tests/memory-rater-llm-summarizer.test.ts](src/tests/memory-rater-llm-summarizer.test.ts)
- [src/tests/memory-rater-llm.test.ts](src/tests/memory-rater-llm.test.ts)
- [src/tools/tracker/tracker-status.ts](src/tools/tracker/tracker-status.ts)
- [thoughts/taras/plans/2026-03-16-route-wrapper-openapi.md](thoughts/taras/plans/2026-03-16-route-wrapper-openapi.md)

</details>



## Purpose and Scope

Session logs capture the raw line-by-line output from Claude CLI processes as agents execute tasks. The system streams this output in real-time from the runner to the HTTP API, buffers it for efficiency, and stores it in the database for later retrieval and visualization. This enables live monitoring of agent execution and post-mortem debugging of task failures.

This page covers the technical implementation of log streaming, the buffering logic in the runner, the HTTP handler for session data, and the hook lifecycle events that capture tool usage.

---

## Log Capture Architecture

The session logging system operates as a pipeline from Claude CLI output through the runner to persistent storage, with buffering to balance real-time visibility and API efficiency.

### End-to-End Log Flow

```mermaid
sequenceDiagram
    participant Claude as Claude CLI<br/>(Bun.spawn)
    participant Runner as runner.ts<br/>runClaudeIteration()
    participant Buffer as LogBuffer<br/>(in-memory)
    participant API as HTTP API<br/>POST /api/session-logs
    participant DB as SQLite<br/>session_logs table
    participant UI as SessionLogPanel<br/>(React)

    Note over Claude,Runner: Task Execution Begins
    Claude->>Runner: stdout stream (JSON lines)
    
    loop For each chunk
        Runner->>Runner: Split into lines<br/>accumulate partialLine
        
        loop For each complete line
            Runner->>Runner: prettyPrintLine()<br/>(console output)
            Runner->>Buffer: Push line.trim()
            
            alt Buffer full OR 5s elapsed
                Buffer->>API: POST lines[]<br/>+ sessionId, iteration
                API->>DB: INSERT session_logs<br/>via createSessionLogs()
                DB-->>API: OK
            end
        end
    end
    
    Note over Claude,Runner: Stream ends
    Runner->>Runner: Handle partialLine<br/>(final incomplete line)
    Runner->>Buffer: Push final line
    Buffer->>API: POST remaining lines<br/>(final flush)
    API->>DB: INSERT session_logs
    
    Note over UI,DB: Retrieval
    UI->>API: GET /api/tasks/:id/session-logs
    API->>DB: getSessionLogsByTaskId()
    DB-->>API: Rows
    API-->>UI: JSON array
    UI->>UI: formatLogLine()<br/>parse and highlight
```

**Sources:** [src/http/session-data.ts:25-42](), [src/http/session-data.ts:165-183](), [src/be/db.ts:238-242]()

---

## HTTP API Layer

The session log lifecycle is managed via the `handleSessionData` router in `src/http/session-data.ts`.

### Log Storage Endpoint
The `createSessionLogsRoute` handles incoming log batches from the runner. It accepts a JSON body containing the session metadata and the array of log lines.

| Field | Type | Description |
|-------|------|-------------|
| `sessionId` | `string` | Unique identifier for the agent session |
| `iteration` | `number` | The attempt count for the task |
| `lines` | `string[]` | Array of raw CLI output lines |
| `taskId` | `string?` | Optional link to a specific task |
| `cli` | `string?` | The CLI engine used (defaults to "claude") |

**Sources:** [src/http/session-data.ts:25-42](), [src/http/session-data.ts:170-176]()

### Retrieval and Truncation
The `getSessionLogsByTask` route allows the UI and the agent runner to fetch logs. It supports a `limit` parameter (max 1000) used by the resume context preamble to avoid pulling massive log sets over HTTP just to slice the tail [src/http/session-data.ts:51-57]().

**Sources:** [src/http/session-data.ts:44-62](), [src/http/session-data.ts:193-195]()

---

## Hook Lifecycle and Tool Events

The system uses a hook mechanism (`src/hooks/hook.ts`) to capture events that occur during a session, particularly tool usage and session summaries.

### Hook Event Capture
The `HookMessage` interface defines the structure for events captured during the agent's lifecycle, including tool inputs, responses, and session summaries [src/hooks/hook.ts:40-55]().

### Session Summary Piggybacking
To optimize costs, the system piggybacks memory ratings onto the session summary call. The `SummaryWithRatingsSchema` ensures that a single LLM invocation produces both a textual summary and structured ratings for retrieved memories [src/be/memory/raters/llm.ts:52-55]().

```mermaid
graph TD
    subgraph "Hook Execution (src/hooks/hook.ts)"
        StopHook["Stop Hook Triggered"]
        Summarize["runSummarize()"]
        BuildRatings["buildRatingsFromLlm()"]
        PostRatings["postRatings()"]
    end

    subgraph "HTTP API (src/http/session-data.ts)"
        RateEndpoint["POST /api/memory/rate"]
    end

    StopHook --> Summarize
    Summarize -->|JSON Result| BuildRatings
    BuildRatings -->|RatingEvents| PostRatings
    PostRatings -->|HTTP Request| RateEndpoint
```

**Sources:** [src/hooks/hook.ts:16-17](), [src/be/memory/raters/llm.ts:4-15](), [src/be/memory/raters/llm.ts:159-162]()

---

## Database Schema and Persistence

### session_logs Table
The `createSessionLogs` function in the database layer persists the buffered lines. Each line is stored with a `lineNumber` to maintain strict ordering during retrieval.

**Sources:** [src/be/db.ts:166-177](), [src/http/session-data.ts:170-176]()

### Data Flow: CLI to DB

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserTask["'Fix the bug in auth.ts'"]
        AgentThought["'I should read the file first'"]
    end

    subgraph "Code Entity Space"
        CLI["Claude CLI Output"]
        Handler["handleSessionData (src/http/session-data.ts)"]
        DBFunc["createSessionLogs (src/be/db.ts)"]
        Table["session_logs Table"]
    end

    UserTask -.-> AgentThought
    AgentThought -.-> CLI
    CLI -->|POST /api/session-logs| Handler
    Handler --> DBFunc
    DBFunc --> Table
```

**Sources:** [src/http/session-data.ts:165-183](), [src/be/db.ts:166-177]()

---

## Performance and Buffering Logic

The runner implements a `LogBuffer` (detailed in the Architecture guide) to prevent saturating the HTTP API.

- **Flush Thresholds:** The buffer typically flushes when it reaches a specific line count or a time interval (e.g., 5 seconds).
- **Partial Line Handling:** The runner ensures that chunks of text that do not end in a newline are buffered as `partialLine` until the next chunk completes the string.
- **Truncation:** Server-side limits on log retrieval (via the `limit` query param) prevent OOM errors when rendering tasks with thousands of iterations [src/http/session-data.ts:52-56]().

**Sources:** [src/http/session-data.ts:51-57](), [src/http/session-data.ts:193-195]()

---

## Summary of Key Entities

| Entity | File | Role |
|--------|------|------|
| `handleSessionData` | `src/http/session-data.ts` | Orchestrates all log and cost storage requests |
| `createSessionLogsRoute` | `src/http/session-data.ts` | Zod-validated route for log ingestion |
| `createSessionLogs` | `src/be/db.ts` | Database primitive for bulk log insertion |
| `HookMessage` | `src/hooks/hook.ts` | Data structure for capturing tool and session events |
| `buildRatingsFromLlm` | `src/be/memory/raters/llm.ts` | Extracts memory ratings from session summaries |

**Sources:** [src/http/session-data.ts:25-42](), [src/hooks/hook.ts:40-55](), [src/be/memory/raters/llm.ts:159-162]()

---

# Page: Cost Tracking

# Cost Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/refresh-modelsdev-pricing.ts](scripts/refresh-modelsdev-pricing.ts)
- [src/be/modelsdev-cache.json](src/be/modelsdev-cache.json)
- [src/be/seed-pricing.ts](src/be/seed-pricing.ts)
- [src/http/pages.ts](src/http/pages.ts)
- [src/http/stats.ts](src/http/stats.ts)
- [src/providers/claude-managed-models.ts](src/providers/claude-managed-models.ts)
- [src/tests/claude-managed-adapter.test.ts](src/tests/claude-managed-adapter.test.ts)
- [src/tests/context-window.test.ts](src/tests/context-window.test.ts)
- [src/tests/migration-046-budgets.test.ts](src/tests/migration-046-budgets.test.ts)
- [src/tests/session-costs-model-key-normalize.test.ts](src/tests/session-costs-model-key-normalize.test.ts)
- [src/utils/context-window.ts](src/utils/context-window.ts)
- [ui/src/pages/schedules/[id]/page.tsx](ui/src/pages/schedules/[id]/page.tsx)
- [ui/src/pages/schedules/page.tsx](ui/src/pages/schedules/page.tsx)
- [ui/src/pages/workflows/[id]/page.tsx](ui/src/pages/workflows/[id]/page.tsx)
- [ui/src/pages/workflows/page.tsx](ui/src/pages/workflows/page.tsx)

</details>



## Purpose and Scope

This document describes the cost tracking system that captures and aggregates financial and performance metrics for agent executions. The system supports multiple LLM providers (Anthropic, OpenAI, OpenRouter, Google) and manages token counting, USD cost calculation via a pricing cache, and context window monitoring.

For capturing raw CLI output, see [Session Logs](8.1). For structured event logging, see [System Event Logs](8.3).

---

## Architecture and Data Flow

The cost tracking system operates across three layers: the **Pricing Cache** (static and dynamic rates), the **Runtime Adapters** (token counting and event emission), and the **Database Layer** (persistence and aggregation).

### Cost Tracking Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        Pricing["Pricing Rates"]
        Usage["Token Usage"]
        Window["Context Window"]
    end

    subgraph "Code Entity Space"
        MDev["src/be/modelsdev-cache.json"]
        Seed["src/be/seed-pricing.ts"]
        DB["session_costs table in src/be/db.ts"]
        CtxUtil["src/utils/context-window.ts"]
        Managed["src/providers/claude-managed-models.ts"]
    end

    Pricing --> MDev
    Pricing --> Seed
    Usage --> DB
    Window --> CtxUtil
    Usage --> Managed
```
Sources: [src/be/modelsdev-cache.json:1-43](), [src/be/seed-pricing.ts:1-20](), [src/utils/context-window.ts:1-18]()

---

## Pricing and Rate Management

### models.dev Pricing Cache
The system uses a vendored snapshot from `models.dev` as the primary source for LLM rates. This cache is stored in `src/be/modelsdev-cache.json` [src/be/modelsdev-cache.json:1-43]() and is refreshed periodically via `scripts/refresh-modelsdev-pricing.ts` [scripts/refresh-modelsdev-pricing.ts:1-12]().

### Seed Pricing Logic
At server boot, `src/be/seed-pricing.ts` projects the JSON cache into the `pricing` database table [src/be/seed-pricing.ts:2-10]().
- **Manual Overrides:** Certain rates not in `models.dev` (like the Anthropic managed runtime $0.08/hr fee) are defined in `MANUAL_PRICING_OVERRIDES` [src/be/seed-pricing.ts:36-65]().
- **Normalization:** Model keys are normalized (e.g., stripping date suffixes) to ensure lookups match regardless of minor version strings [src/be/seed-pricing.ts:90-98]().

### Token Classes
Rates are tracked per `token_class`:
- `input`: Standard prompt tokens.
- `output`: Generated tokens.
- `cached_input`: Discounted tokens read from a prompt cache.
- `cache_write`: Tokens written to a prompt cache.
- `runtime_hour`: Time-based fees (specific to `claude-managed`) [src/be/seed-pricing.ts:49-53]().

Sources: [src/be/seed-pricing.ts:36-65](), [src/be/seed-pricing.ts:100-121]()

---

## Context Window Utilities

The `src/utils/context-window.ts` module provides critical utilities for determining how "full" a model's context is during execution.

### Unified Formula
The system uses a "Unified Context Formula" (`CONTEXT_FORMULA = "input-cache-output"`) to calculate total window pressure [src/utils/context-window.ts:26]().

```typescript
// src/utils/context-window.ts:124-136
export function computeContextUsedUnified(parts: {
  inputTokens?: number | null;
  cacheReadTokens?: number | null;
  cacheCreateTokens?: number | null;
  outputTokens?: number | null;
}): number {
  return (
    (parts.inputTokens ?? 0) +
    (parts.cacheReadTokens ?? 0) +
    (parts.cacheCreateTokens ?? 0) +
    (parts.outputTokens ?? 0)
  );
}
```

### Window Size Resolution
`getContextWindowSize` resolves model IDs to their limits (e.g., 1M tokens for `claude-3-5-sonnet` variants) [src/utils/context-window.ts:76-92](). It handles:
1. **Shortnames:** `sonnet`, `opus`, `haiku` [src/utils/context-window.ts:51-56]().
2. **Dated IDs:** Strips suffixes like `-20251004` to match the base model limit [src/utils/context-window.ts:72-74]().

Sources: [src/utils/context-window.ts:26](), [src/utils/context-window.ts:28-58](), [src/utils/context-window.ts:124-136]()

---

## Provider-Specific Tracking

### Claude Managed Runtime
For the `claude-managed` provider, costs are not reported directly by the API. The system calculates them locally using `computeClaudeManagedCostUsd` in `src/providers/claude-managed-models.ts` [src/providers/claude-managed-models.ts:135-158]().

- **Runtime Fee:** Adds $0.08 per session-hour based on wall-clock duration [src/providers/claude-managed-models.ts:10-11]().
- **Token Pricing:** Uses a hardcoded table `CLAUDE_MANAGED_MODEL_PRICING` as a fallback for the managed environment [src/providers/claude-managed-models.ts:65-115]().

### Session Cost Aggregation Flow

```mermaid
sequenceDiagram
    participant Adapter as "Provider Adapter (Claude/Codex)"
    participant DB as "src/be/db.ts"
    participant Stats as "src/http/stats.ts"
    participant UI as "Web Dashboard"

    Adapter->>DB: recordSessionCost(sessionId, tokens, model)
    Note over DB: Calculates USD using pricing table
    DB-->>DB: Update session_costs row
    UI->>Stats: GET /api/metrics
    Stats->>DB: getSwarmMetrics()
    DB-->>Stats: JSON { totalCost, taskCounts }
    Stats-->>UI: 200 OK
```
Sources: [src/http/stats.ts:47-58](), [src/be/db.ts:11-14](), [src/providers/claude-managed-models.ts:135-158]()

---

## Statistics and Metrics API

The HTTP API provides several endpoints for retrieving usage data:

| Endpoint | Function | Purpose |
|----------|----------|---------|
| `/api/stats` | `getTaskStats()` | Returns counts of tasks by status (idle, busy, completed, etc.) [src/http/stats.ts:36-45](). |
| `/api/metrics` | `getSwarmMetrics()` | Lightweight `COUNT(*)` metrics for UI footers and sidebars [src/http/stats.ts:47-58](). |
| `/api/logs` | `getLogsByAgentId()` | Retrieves execution logs which include usage metadata [src/http/stats.ts:21-34](). |

### UI Integration
The Web Dashboard consumes these metrics to show real-time costs.
- **Schedules:** The schedule detail page (`ui/src/pages/schedules/[id]/page.tsx`) uses `useTasksColumns` to display a "cost" column for tasks generated by a specific schedule [ui/src/pages/schedules/[id]/page.tsx:88-92]().
- **Workflows:** The workflow run list (`ui/src/pages/workflows/[id]/page.tsx`) tracks duration and status for every execution [ui/src/pages/workflows/[id]/page.tsx:125-160]().

Sources: [src/http/stats.ts:109-162](), [ui/src/pages/schedules/[id]/page.tsx:88-92](), [ui/src/pages/workflows/[id]/page.tsx:125-160]()

---

## Budget System

The budget system (introduced in migration `046`) allows for admitting or rejecting tasks based on remaining funds.
- **Admission:** Before a task is claimed, the system checks the available budget [src/be/db.ts:1-20]().
- **Tracking:** Every `session_cost` row decrements the available pool associated with the relevant agent or project budget.

Sources: [src/tests/migration-046-budgets.test.ts:1-10]() (Reference to migration logic).

---

# Page: System Event Logs

# System Event Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/reference/telemetry.mdx](docs-site/content/docs/(documentation)/reference/telemetry.mdx)
- [src/be/boot-scrub-logs.ts](src/be/boot-scrub-logs.ts)
- [src/server-runtime-counters.ts](src/server-runtime-counters.ts)
- [src/telemetry.ts](src/telemetry.ts)
- [src/tests/error-tracker.test.ts](src/tests/error-tracker.test.ts)
- [src/tests/secret-scrubber.test.ts](src/tests/secret-scrubber.test.ts)
- [src/tests/session-attach.test.ts](src/tests/session-attach.test.ts)
- [src/tests/telemetry-init.test.ts](src/tests/telemetry-init.test.ts)
- [src/tools/swarm-config/get-config.ts](src/tools/swarm-config/get-config.ts)
- [src/tools/swarm-config/list-config.ts](src/tools/swarm-config/list-config.ts)
- [src/utils/error-tracker.ts](src/utils/error-tracker.ts)
- [src/utils/secret-scrubber.ts](src/utils/secret-scrubber.ts)
- [thoughts/taras/plans/2026-02-20-session-attach.md](thoughts/taras/plans/2026-02-20-session-attach.md)

</details>



System Event Logs provide structured, audit-trail logging for state changes across agents, tasks, services, and channels. These logs capture discrete events with before/after values and contextual metadata, enabling debugging, monitoring, and system-wide visibility into orchestration activities. This page also covers the telemetry system for anonymized usage tracking, the error tracking mechanism for session failures, and the log scrubbing security layer.

---

## Event Log Schema

System event logs are stored in the `agent_log` table with a fixed schema optimized for time-series queries and entity-specific filtering.

### Database Table Structure

```mermaid
erDiagram
    AGENT_LOG [agent_log] {
        uuid id PK
        string eventType "AgentLogEventType enum"
        uuid agentId "nullable"
        uuid taskId "nullable"
        string oldValue "nullable"
        string newValue "nullable"
        string metadata "JSON string, nullable"
        datetime createdAt "indexed"
    }
    
    AGENTS [agents] ||--o{ AGENT_LOG : "generates events"
    AGENT_TASKS [agent_tasks] ||--o{ AGENT_LOG : "state changes"
    SERVICES [services] ||--o{ AGENT_LOG : "lifecycle events"
    CHANNELS [channels] ||--o{ AGENT_LOG : "message events"
    
    AGENT_LOG {
        index idx_agent_log_agentId
        index idx_agent_log_taskId
        index idx_agent_log_eventType
        index idx_agent_log_createdAt
    }
```

**Sources**: [src/be/db.ts:89-101](), [src/be/db.ts:220-226]()

### TypeScript Types

The `AgentLog` type enforces structure at the application layer:

```typescript
type AgentLog = {
  id: string;
  eventType: AgentLogEventType;
  agentId?: string;
  taskId?: string;
  oldValue?: string;
  newValue?: string;
  metadata?: string; // JSON-encoded object
  createdAt: string; // ISO 8601 datetime
}
```

**Sources**: [src/types.ts:205-237](), [src/be/db.ts:1651-1673]()

---

## Event Types

System events are categorized into five domains, with 19 distinct event types tracked across the platform.

### Event Type Reference

| Event Type | Domain | Triggers On | oldValue | newValue | metadata |
|------------|--------|-------------|----------|----------|----------|
| `agent_joined` | Agent Lifecycle | Agent registration | - | Agent status | - |
| `agent_status_change` | Agent Lifecycle | Status update | Previous status | New status | - |
| `agent_left` | Agent Lifecycle | Agent deletion | Agent status | - | - |
| `task_created` | Task Lifecycle | Task creation | - | Initial status | `{ source }` |
| `task_status_change` | Task Lifecycle | Status transitions | Previous status | New status | Varies |
| `task_progress` | Task Lifecycle | Progress update | - | Progress text | - |
| `task_offered` | Task Assignment | Task offered to agent | - | "offered" | `{ source }` |
| `task_accepted` | Task Assignment | Agent accepts task | "offered" | "pending" | - |
| `task_rejected` | Task Assignment | Agent rejects task | "offered" | "unassigned" | `{ reason }` |
| `task_claimed` | Task Assignment | Agent claims task | "unassigned" | "pending" | - |
| `task_released` | Task Assignment | Task returned to pool | "pending" | "unassigned" | - |
| `channel_message` | Communication | Message posted | - | - | `{ channelId, messageId }` |
| `service_registered` | Service Lifecycle | Service registration | - | Service name | `{ serviceId, port }` |
| `service_status_change` | Service Lifecycle | Health change | Previous status | New status | `{ serviceId }` |

**Sources**: [src/types.ts:205-223](), [src/be/db.ts:725-727](), [src/be/db.ts:1040-1048]()

---

## Anonymized Telemetry

The system includes an optional telemetry module (`src/telemetry.ts`) for tracking high-level operational events. Telemetry is enabled by default but can be disabled via `ANONYMIZED_TELEMETRY=false`.

### Data Flow and Anonymization

```mermaid
flowchart LR
    subgraph "Local Swarm"
        DB[(SQLite)] -- "telemetry_installation_id" --> Telemetry[telemetry.ts]
        Env[process.env] -- "ANONYMIZED_TELEMETRY" --> Telemetry
        App[App Logic] -- "track({ event, props })" --> Telemetry
    end

    subgraph "External Collection"
        Proxy["proxy.desplega.sh/v1/events"]
    end

    Telemetry -- "POST (Fire-and-forget)" --> Proxy
```

**Key Mechanisms**:
- **Installation ID**: A random 16-hex character ID (prefixed with `install_`) stored in `swarm_config`. Workers generate an `ephemeral_` ID if they cannot access the database [src/telemetry.ts:118-133]().
- **Cloud Detection**: The system detects if it is running in E2B or a managed cloud environment via `MCP_BASE_URL` and `E2B_SANDBOX_ID` [src/telemetry.ts:47-80]().
- **Event Scope**: Telemetry tracks lifecycle transitions (e.g., `task.completed`, `session.cost`) but **never** collects task content, prompts, or PII [docs-site/content/docs/(documentation)/reference/telemetry.mdx:8-30]().

**Sources**: [src/telemetry.ts:1-180](), [docs-site/content/docs/(documentation)/reference/telemetry.mdx:1-82]()

---

## Session Error Tracking

The `SessionErrorTracker` class parses Claude CLI output to identify specific failure reasons beyond generic exit codes.

### Error Processing Flow

```mermaid
sequenceDiagram
    participant Runner as "runner.ts"
    participant Tracker as "SessionErrorTracker"
    participant JSON as "stream-json output"

    Runner->>Tracker: new SessionErrorTracker()
    JSON->>Tracker: processRateLimitEvent(json)
    JSON->>Tracker: trackErrorFromJson(json)
    
    Note over Tracker: Identifies: rate_limit,<br/>max_turns, budget_exceeded,<br/>authentication_failed
    
    Runner->>Tracker: buildFailureReason(exitCode)
    Tracker-->>Runner: "Rate limit hit: ..."
```

**Key Features**:
- **Rate Limit Windows**: Tracks `resetsAt` timestamps from `rate_limit_event` messages and calculates cooldowns [src/utils/error-tracker.ts:178-207]().
- **Codex Credits**: Specifically detects "out of credits" messages from Codex providers to apply a 2-hour cooldown [src/utils/error-tracker.ts:91-119]().
- **Session Continuity**: Detects invalid `--resume` session IDs to flag sessions as not found [src/utils/error-tracker.ts:311-325]().

**Sources**: [src/utils/error-tracker.ts:132-350](), [src/tests/error-tracker.test.ts:16-180]()

---

## Log Security: Secret Scrubbing

To prevent sensitive credentials from leaking into logs or telemetry, the system employs a multi-layered scrubbing strategy.

### Scrubbing Mechanisms

1.  **Env-Based Redaction**: Replaces values of sensitive environment variables (e.g., `ANTHROPIC_API_KEY`, `GITHUB_TOKEN`) with `[REDACTED:<KEY_NAME>]` [src/utils/secret-scrubber.ts:24-66]().
2.  **Structural Regex**: Scans text for known token shapes like `sk-ant-` (Anthropic), `ghp_` (GitHub), and JWTs [src/utils/secret-scrubber.ts:101-153]().
3.  **Volatile Secrets**: Allows tools to register temporary secrets (e.g., a session token retrieved during execution) for redaction in the current process [src/utils/secret-scrubber.ts:223-231]().

### Boot-Scrub Mechanism

The `runBootScrubLogs` function performs an idempotent, background scan of the `session_logs` table on startup to sanitize any secrets that might have been logged before the real-time scrubber was implemented [src/be/boot-scrub-logs.ts:27-126]().

**Sources**: [src/utils/secret-scrubber.ts:1-250](), [src/be/boot-scrub-logs.ts:1-135](), [src/tests/secret-scrubber.test.ts:1-180]()

---

## Query Interfaces

The database layer provides filtered query functions optimized for common access patterns.

### Query Functions

```mermaid
graph TB
    Query["Query Functions"]
    
    Query --> ByAgent["getLogsByAgentId(agentId)<br/>Returns: AgentLog[]<br/>Order: DESC by createdAt"]
    Query --> ByTask["getLogsByTaskId(taskId)<br/>Returns: AgentLog[]<br/>Order: DESC by createdAt"]
    Query --> ByTaskChron["getLogsByTaskIdChronological(taskId)<br/>Returns: AgentLog[]<br/>Order: ASC by createdAt"]
    Query --> All["getAllLogs(limit?)<br/>Returns: AgentLog[]<br/>Order: DESC by createdAt<br/>Filters: eventType != 'agent_status_change'"]
    
    ByAgent --> Index1["Uses: idx_agent_log_agentId"]
    ByTask --> Index2["Uses: idx_agent_log_taskId"]
    ByTaskChron --> Index2
    All --> Index3["Uses: idx_agent_log_createdAt"]
```

**Sources**: [src/be/db.ts:1675-1701](), [src/be/db.ts:1727-1754]()

---

## Integration Points

System event logs integrate with multiple subsystems for comprehensive observability.

### State Transition Logging

```mermaid
flowchart TD
    subgraph "Agent Operations"
        A1["createAgent()"] --> L1["Log: agent_joined"]
        A2["updateAgentStatus()"] --> L2["Log: agent_status_change"]
    end
    
    subgraph "Task Operations"
        T1["createTaskExtended()"] --> L4["Log: task_created"]
        T2["updateTaskClaudeSessionId()"] --> L5["Captures: claudeSessionId"]
        T3["failTask()"] --> L7["Log: task_status_change"]
    end
    
    subgraph "Security"
        S1["scrubSecrets()"] --> L8["Applied to: session_logs"]
    end
```

**Sources**: [src/be/db.ts:725-727](), [src/be/db.ts:1836-1844](), [src/be/db.ts:2377-2382](), [src/be/boot-scrub-logs.ts:103]()

---

# Page: OpenTelemetry Tracing

# OpenTelemetry Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx](docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx)
- [docs-site/content/docs/(documentation)/reference/telemetry.mdx](docs-site/content/docs/(documentation)/reference/telemetry.mdx)
- [src/otel-impl.ts](src/otel-impl.ts)
- [src/otel.ts](src/otel.ts)
- [src/server-runtime-counters.ts](src/server-runtime-counters.ts)
- [src/telemetry.ts](src/telemetry.ts)
- [src/tests/http-semconv-attributes.test.ts](src/tests/http-semconv-attributes.test.ts)
- [src/tests/otel-impl-secret-scrubbing.test.ts](src/tests/otel-impl-secret-scrubbing.test.ts)
- [src/tests/otel-session-cost-metrics.test.ts](src/tests/otel-session-cost-metrics.test.ts)
- [src/tests/runner-tool-spans.test.ts](src/tests/runner-tool-spans.test.ts)
- [src/tests/telemetry-init.test.ts](src/tests/telemetry-init.test.ts)
- [src/tests/tool-registrar-no-input.test.ts](src/tests/tool-registrar-no-input.test.ts)
- [src/tools/utils.ts](src/tools/utils.ts)

</details>



Agent Swarm provides deep observability through OpenTelemetry (OTel) integration. It emits distributed traces and OTLP metrics from both the API server and worker runners, allowing for fine-grained inspection of task execution, tool calls, and cross-service communication [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx:6-8]().

## Overview

Telemetry is disabled by default and activates when `OTEL_EXPORTER_OTLP_ENDPOINT` is configured [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx:6-7](). The system uses the OpenTelemetry Node SDK to export data via OTLP HTTP [src/otel-impl.ts:96-97]().

### Service Identity
The system distinguishes between the API and worker processes using a shared base `OTEL_SERVICE_NAME` (default: `agent-swarm`) [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx:67-78]().

| Process | `service.name` | Role Attribute |
|---------|----------------|----------------|
| API Server | `agent-swarm-api` | `api` |
| Worker / Lead Runner | `agent-swarm` | `worker` or `lead` |

**Sources:** [src/otel-impl.ts:133-136](), [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx:73-76](), [src/otel-impl.ts:154-154]()

## Implementation Architecture

The tracing system is split into a facade (`src/otel.ts`) and a concrete implementation (`src/otel-impl.ts`). This allows the codebase to remain functional even when OTel is disabled, as the facade returns no-op spans if the implementation is not loaded [src/otel.ts:86-90]().

### Code Entity Space to Tracing Space

This diagram maps the internal OTel implementation classes to the logical tracing entities they manage.

"OTel Implementation Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Distributed Trace"]
        B["Metric Collection"]
        C["Context Propagation"]
    end

    subgraph "Code Entity Space (src/otel-impl.ts)"
        D["NodeSDK"]
        E["OTLPTraceExporter"]
        F["OTLPMetricExporter"]
        G["PeriodicExportingMetricReader"]
        H["propagation (API)"]
    end

    A --- D
    D --> E
    B --- G
    G --> F
    C --- H
    
    subgraph "Core Functions"
        I["boot(serviceRole)"]
        J["withSpan(name, fn)"]
        K["injectTraceContext(headers)"]
    end

    I --> D
    J --> D
    K --> H
```
**Sources:** [src/otel-impl.ts:138-190](), [src/otel-impl.ts:197-205](), [src/otel.ts:61-79]()

## Trace Propagation and Spans

Agent Swarm implements W3C Trace Context propagation across process boundaries.

### HTTP and Tool Call Propagation
1.  **API Requests**: Every request is wrapped in a span named after its route template (e.g., `GET /api/tasks/{id}`) to ensure low cardinality [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx:116-120]().
2.  **Tool Calls**: MCP tool executions are instrumented via `withSpan`. The span name includes the tool name (e.g., `mcp.tool send-task`) [src/tools/utils.ts:172-176]().
3.  **Subprocesses**: When workers trigger MCP tools or external scripts, trace context is injected into headers or environment variables (W3C `TRACEPARENT`) [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx:98-99]().

### Tool Span Lifecycle
The runner system manages tool spans that may span multiple LLM turns. If a tool call does not explicitly close, the runner uses `implicitCloseActiveToolSpans` to finalize the span at the next assistant message boundary [src/tests/runner-tool-spans.test.ts:48-63]().

"Trace Context Flow"
```mermaid
sequenceDiagram
    participant W as "Worker (agent-swarm)"
    participant A as "API (agent-swarm-api)"
    participant T as "MCP Tool"

    Note over W: startSpan("worker.poll")
    W->>A: GET /api/poll (injectTraceContext)
    Note over A: withRemoteContext(headers)
    A-->>W: 200 OK (Task Assigned)
    
    W->>T: callTool(args) (injectTraceContext)
    Note over T: withSpan("mcp.tool {name}")
    T-->>W: Tool Result
    Note over W: setAttributes(toolResultAttributes)
```
**Sources:** [src/otel.ts:116-121](), [src/tools/utils.ts:153-166](), [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx:98-99]()

## Secret Scrubbing

To prevent sensitive data leakage into observability backends, the system scrubs OTel attributes, exception messages, and status strings [src/otel-impl.ts:68-88]().

-   **Exceptions**: `scrubOtelException` redacts secrets from error messages and stack traces [src/otel-impl.ts:68-79]().
-   **Status**: `scrubOtelStatus` redacts the message field of span status objects [src/otel-impl.ts:81-88]().
-   **Attributes**: Tool arguments and results are previewed and scrubbed via `previewValue` before being attached to spans [src/tools/utils.ts:63-73]().
-   **Metrics**: Metric attributes like `model` or `harness` are scrubbed before being recorded by counters [src/tests/otel-impl-secret-scrubbing.test.ts:22-41]().

**Sources:** [src/otel-impl.ts:24-24](), [src/tools/utils.ts:68-69](), [src/tests/otel-impl-secret-scrubbing.test.ts:105-115]()

## Metrics Collection

The system exports OTLP metrics including token usage and session costs.

-   **Counters**: `costCounter` and `tokenCounter` track usage [src/otel-impl.ts:34-35]().
-   **Token Types**: Metrics are partitioned by `token_type` (input, output, cacheRead, cacheWrite, reasoning, thinking) [src/tests/otel-impl-secret-scrubbing.test.ts:77-101]().
-   **Cost Sources**: The `costSource` attribute indicates if the cost was reported by the `harness`, calculated via `pricing-table`, or is `unpriced` [src/tests/otel-session-cost-metrics.test.ts:154-195]().

**Sources:** [src/otel-impl.ts:172-175](), [src/otel.ts:128-131](), [src/tests/otel-session-cost-metrics.test.ts:8-9]()

## Configuration

Tracing behavior is controlled by environment variables:

| Variable | Description |
|----------|-------------|
| `OTEL_EXPORTER_OTLP_ENDPOINT` | The OTLP ingestion URL. Enables tracing when set. |
| `OTEL_TRACE_POLL` | Set to `1` or `true` to enable tracing of high-volume polling requests. |
| `OTEL_SERVICE_NAME` | Base name for the service (default `agent-swarm`). |
| `OTEL_RESOURCE_ATTRIBUTES` | Comma-separated list of resource attributes (e.g., `env=prod`). |

**Sources:** [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx:6-22](), [src/otel.ts:56-59](), [src/otel-impl.ts:134-135]()

---

# Page: Web Dashboard

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/package.json](ui/package.json)
- [ui/src/api/hooks/index.ts](ui/src/api/hooks/index.ts)
- [ui/src/api/hooks/use-tasks.ts](ui/src/api/hooks/use-tasks.ts)
- [ui/src/app/providers.tsx](ui/src/app/providers.tsx)
- [ui/src/app/router.tsx](ui/src/app/router.tsx)
- [ui/src/components/layout/app-sidebar.tsx](ui/src/components/layout/app-sidebar.tsx)
- [ui/src/components/layout/breadcrumbs.tsx](ui/src/components/layout/breadcrumbs.tsx)
- [ui/src/components/shared/command-menu.tsx](ui/src/components/shared/command-menu.tsx)
- [ui/src/components/shared/tasks-table.tsx](ui/src/components/shared/tasks-table.tsx)
- [ui/src/pages/tasks/[id]/page.tsx](ui/src/pages/tasks/[id]/page.tsx)
- [ui/src/pages/tasks/page.tsx](ui/src/pages/tasks/page.tsx)
- [ui/src/vite-env.d.ts](ui/src/vite-env.d.ts)
- [ui/vite.config.ts](ui/vite.config.ts)

</details>



The Web Dashboard is a React-based user interface for monitoring and managing the agent swarm. It provides real-time visibility into agent status, task execution, session logs, and cost metrics through a responsive single-page application built with Vite and Tailwind CSS. The UI connects to the HTTP API layer (see [HTTP API Layer](#2.3)) using a centralized API client and React Query for efficient data fetching and state management.

For information about the underlying API endpoints that the dashboard consumes, see [REST API Endpoints](#13.1). For details about the task execution system being monitored, see [Task Execution Flow](#4.3). For cost tracking implementation, see [Cost Tracking](#8.2).

---

## Architecture Overview

The dashboard follows a modern React architecture using Vite as the build tool [ui/vite.config.ts:14-15](). It utilizes a provider-based component hierarchy for global state, including theme, configuration, and identity management [ui/src/app/providers.tsx:51-63]().

**UI Entity and Data Flow Mapping**

```mermaid
graph TB
    subgraph "Frontend (Natural Language Space)"
        Sidebar["App Sidebar<br/>(app-sidebar.tsx)"]
        CmdMenu["Command Menu<br/>(command-menu.tsx)"]
        TaskView["Task Table/Detail<br/>(tasks-table.tsx)"]
    end

    subgraph "Code Entity Space (React/Vite)"
        Router["BrowserRouter<br/>(ui/src/app/router.tsx)"]
        QueryClient["QueryClient<br/>(ui/src/app/providers.tsx:12-21)"]
        ApiClient["ApiClient Class<br/>(ui/src/api/client.ts)"]
    end

    subgraph "Data Hooks (React Query)"
        useTasks["useTasks()<br/>(ui/src/api/hooks/use-tasks.ts:20-26)"]
        useAgents["useAgents()<br/>(ui/src/api/hooks/use-agents.ts)"]
        useCosts["useSessionCosts()<br/>(ui/src/api/hooks/use-costs.ts)"]
    end

    Sidebar --> Router
    CmdMenu --> useTasks
    CmdMenu --> useAgents
    TaskView --> useTasks
    useTasks --> ApiClient
    useAgents --> ApiClient
    ApiClient --> Backend["Backend API<br/>(3013/api)"]
```

Sources: [ui/src/app/providers.tsx:12-63](), [ui/src/app/router.tsx:88-140](), [ui/src/api/hooks/use-tasks.ts:1-26](), [ui/vite.config.ts:23-41]()

For details on routing, sidebar navigation, and global providers, see [UI Architecture](#9.1).

---

## Task and Session Visualization

The dashboard provides deep visibility into the lifecycle of tasks, from assignment to completion. It features a high-density `TasksTable` using `ag-grid` for filtering and sorting [ui/src/components/shared/tasks-table.tsx:13-15]() and a detailed `TaskDetailPage` for inspecting specific executions [ui/src/pages/tasks/[id]/page.tsx:14-15]().

### Task Management Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `TasksTable` | [ui/src/components/shared/tasks-table.tsx:13]() | Interactive grid for browsing all tasks with column toggling. |
| `SessionLogViewer` | [ui/src/components/shared/session-log-viewer.tsx]() | Real-time terminal-style log viewer for agent execution. |
| `CreateTaskDialog` | [ui/src/pages/tasks/page.tsx:64-77]() | Form for creating and assigning tasks to specific agents. |
| `LogTimeline` | [ui/src/pages/tasks/[id]/page.tsx:162-187]() | Visual timeline of task status changes and progress updates. |

**Task Visualization Logic**

```mermaid
graph LR
    TaskData["AgentTask Object<br/>(ui/src/api/types.ts)"]
    
    subgraph "Visual Renderers"
        StatusBadge["StatusBadge<br/>(status-badge.tsx)"]
        SourcePill["SourcePill<br/>(tasks-table.tsx:129-138)"]
        ModelCell["ModelCell<br/>(tasks-table.tsx:198-221)"]
    end

    TaskData --> StatusBadge
    TaskData --> SourcePill
    TaskData --> ModelCell

    StatusBadge --> UI["Dashboard UI"]
    SourcePill --> UI
    ModelCell --> UI
```

Sources: [ui/src/components/shared/tasks-table.tsx:1-221](), [ui/src/pages/tasks/[id]/page.tsx:1-207](), [ui/src/pages/tasks/page.tsx:64-132]()

For details on real-time log viewing and the task detail layout, see [Task Visualization](#9.2).

---

## Data Management Layer

The dashboard uses a sophisticated data management layer centered around `@tanstack/react-query`. This layer handles caching, background refetching, and optimistic updates to ensure the UI remains responsive and synchronized with the backend state.

### Key Data Patterns
- **Automatic Refetching**: Tasks and logs are refetched at intervals (e.g., 5s or 10s) to reflect progress [ui/src/api/hooks/use-tasks.ts:47-56]().
- **Optimistic Updates**: When creating or updating tasks, the UI updates immediately before the server responds to reduce perceived latency [ui/src/api/hooks/use-tasks.ts:188-210]().
- **Cache Persistence**: Query data is persisted to `localStorage` to allow for fast subsequent loads [ui/src/app/providers.tsx:23-29]().

### API Integration
The `ApiClient` acts as the single source of truth for all network requests, mapping frontend models to backend REST endpoints [ui/src/api/hooks/use-tasks.ts:3-4](). It handles complex filtering for tasks, including search, status, and date-based queries [ui/src/api/hooks/use-tasks.ts:6-18]().

Sources: [ui/src/api/hooks/use-tasks.ts:1-188](), [ui/src/app/providers.tsx:12-79](), [ui/vite.config.ts:23-41]()

For details on the API client, custom hooks, and cache management, see [Data Management Layer](#9.3).

---

# Page: UI Architecture

# UI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tests/agents-harness-provider.test.ts](src/tests/agents-harness-provider.test.ts)
- [src/tests/agents-list-model-display.test.ts](src/tests/agents-list-model-display.test.ts)
- [ui/package.json](ui/package.json)
- [ui/src/api/hooks/index.ts](ui/src/api/hooks/index.ts)
- [ui/src/api/hooks/use-agents.ts](ui/src/api/hooks/use-agents.ts)
- [ui/src/app/providers.tsx](ui/src/app/providers.tsx)
- [ui/src/app/router.tsx](ui/src/app/router.tsx)
- [ui/src/components/layout/app-sidebar.tsx](ui/src/components/layout/app-sidebar.tsx)
- [ui/src/components/layout/breadcrumbs.tsx](ui/src/components/layout/breadcrumbs.tsx)
- [ui/src/components/shared/agent-model-cell.tsx](ui/src/components/shared/agent-model-cell.tsx)
- [ui/src/components/shared/agent-runtime-settings.tsx](ui/src/components/shared/agent-runtime-settings.tsx)
- [ui/src/components/shared/command-menu.tsx](ui/src/components/shared/command-menu.tsx)
- [ui/src/components/shared/harness-cell.tsx](ui/src/components/shared/harness-cell.tsx)
- [ui/src/lib/agent-runtime-models.ts](ui/src/lib/agent-runtime-models.ts)
- [ui/src/lib/agents-list-model-display.ts](ui/src/lib/agents-list-model-display.ts)
- [ui/src/pages/agents/page.tsx](ui/src/pages/agents/page.tsx)
- [ui/src/vite-env.d.ts](ui/src/vite-env.d.ts)
- [ui/vite.config.ts](ui/vite.config.ts)

</details>



## Purpose and Scope

This document describes the architecture of the agent-swarm web dashboard, a React-based single-page application built with Vite that provides monitoring and management capabilities for the agent swarm. It covers the component hierarchy, routing, state management patterns using React Query, and the implementation of key UI systems like the command menu and agent runtime configuration.

For details on the backend API endpoints that the UI consumes, see [REST API Endpoints](src/http.ts). For information on specific UI components for task visualization, see [Task Visualization](ui/src/pages/tasks/page.tsx).

---

## Technology Stack

The web dashboard is built with the following core technologies:

| Technology | Purpose | Implementation |
|------------|---------|----------|
| **React 19** | UI framework | [ui/package.json:38-39]() |
| **Vite** | Build tool and dev server | [ui/vite.config.ts:1-59]() |
| **Tailwind CSS 4** | Styling and design tokens | [ui/package.json:45](), [ui/vite.config.ts:3]() |
| **React Router 7** | Client-side routing | [ui/package.json:40](), [ui/src/app/router.tsx]() |
| **TanStack Query** | Server state and caching | [ui/package.json:24-25](), [ui/src/app/providers.tsx:12-21]() |
| **AG Grid** | High-performance data tables | [ui/package.json:28-29](), [ui/src/pages/agents/page.tsx:11]() |

**Sources:** [ui/package.json:15-59](), [ui/vite.config.ts:1-59](), [ui/src/app/providers.tsx:1-82]()

---

## Application Structure

The UI follows a provider-wrapped hierarchy to manage global state, theme, and user identity.

### Component Hierarchy and Providers

The root of the application is wrapped in several providers that establish the execution context for the dashboard.

```mermaid
graph TD
    subgraph "Root Context (ui/src/app/providers.tsx)"
        PRV["Providers Component"]
        THM["ThemeProvider"]
        CFG["ConfigProvider"]
        USR["CurrentUserProvider"]
        TTP["TooltipProvider"]
        RQC["PersistQueryClientProvider"]
    end

    subgraph "Routing (ui/src/app/router.tsx)"
        RTR["React Router"]
        LIT["Layout Component"]
    end

    subgraph "Main Layout (ui/src/components/layout/)"
        SDB["AppSidebar"]
        BCR["Breadcrumbs"]
        CMD["CommandMenu"]
    end

    PRV --> THM
    THM --> CFG
    CFG --> USR
    USR --> RQC
    RQC --> TTP
    TTP --> RTR
    RTR --> LIT
    LIT --> SDB
    LIT --> BCR
    LIT --> CMD
```

**Sources:** [ui/src/app/providers.tsx:51-81](), [ui/src/app/router.tsx](), [ui/src/components/layout/app-sidebar.tsx:1-42]()

### Layout and Navigation

The dashboard uses a persistent sidebar navigation system defined in `AppSidebar` [ui/src/components/layout/app-sidebar.tsx:1-42](). Navigation items are organized into logical groups:
*   **WORK**: Home, Tasks, Sessions, and Approvals [ui/src/components/layout/app-sidebar.tsx:85-95]().
*   **SWARM**: Agents, People, Workflows, Scripts, and Schedules [ui/src/components/layout/app-sidebar.tsx:97-105]().
*   **RESOURCES**: Skills, MCP Servers, Memory, Pages, and Templates [ui/src/components/layout/app-sidebar.tsx:107-122]().

The `CommandMenu` provides a global palette (triggered by `Cmd+K` or `Ctrl+K`) for rapid navigation and task actions [ui/src/components/shared/command-menu.tsx:86-95]().

---

## State Management and Data Flow

The application uses **React Query** for server state management, featuring a persistent cache in `localStorage` to improve load times across sessions [ui/src/app/providers.tsx:23-30]().

### Query Configuration
The `QueryClient` is configured with a default refetch interval of 10 seconds and a stale time of 2 seconds to ensure data remains fresh without overloading the backend [ui/src/app/providers.tsx:12-21]().

### Feature Gating
A `useFeatureGate` hook is used extensively to conditionally render UI elements based on the backend API version. This allows the UI to degrade gracefully when connected to older swarm versions [ui/src/app/providers.tsx:43-49](), [ui/src/components/shared/command-menu.tsx:81-84]().

---

## Agent and Model Management

A significant portion of the UI architecture is dedicated to managing agent configurations and model selection.

### Model Display Logic
The UI must reconcile what is "configured" for an agent versus what the agent "last reported" using. The `getAgentModelDisplay` function calculates this divergence [ui/src/lib/agents-list-model-display.ts:40-75]().

```mermaid
graph LR
    subgraph "Data Sources"
        ACF["Agent Configs<br/>(MODEL_OVERRIDE)"]
        AST["Agent Status<br/>(latestModel)"]
    end

    subgraph "Logic (ui/src/lib/agents-list-model-display.ts)"
        GMD["getAgentModelDisplay()"]
    end

    subgraph "UI Components"
        AMC["AgentModelCell"]
        ARS["AgentRuntimeSettings"]
    end

    ACF --> GMD
    AST --> GMD
    GMD --> AMC
    GMD --> ARS
```

**Sources:** [ui/src/lib/agents-list-model-display.ts:40-75](), [ui/src/pages/agents/page.tsx:66-94](), [ui/src/components/shared/agent-model-cell.tsx:10-42]()

### Runtime Settings Implementation
The `AgentRuntimeSettings` component [ui/src/components/shared/agent-runtime-settings.tsx:92]() allows operators to modify:
1.  **Harness Provider**: (e.g., `claude`, `codex`, `pi`) [ui/src/lib/agent-runtime-models.ts:21]().
2.  **Model Selection**: Filtered by harness and available credentials [ui/src/components/shared/agent-runtime-settings.tsx:116-119]().
3.  **Reasoning Effort**: Levels like `low`, `medium`, `high` [ui/src/lib/agent-runtime-models.ts:13-19]().

The component uses a client-side mirror of the backend's model registry (`modelsdev-cache.json`) to provide instant feedback on model capabilities and costs [ui/src/lib/agent-runtime-models.ts:1-78]().

---

## Key UI Components

### Command Menu (`CommandMenu`)
The command palette [ui/src/components/shared/command-menu.tsx:55]() provides:
*   **Navigation**: Shortcuts to all major dashboard pages [ui/src/components/shared/command-menu.tsx:41-53]().
*   **Task Actions**: Context-aware buttons to pause, resume, or cancel the currently viewed task [ui/src/components/shared/command-menu.tsx:102-111]().
*   **Agent Shortcuts**: Quick access to specific agent detail pages [ui/src/components/shared/command-menu.tsx:182-193]().

### Agents Table (`AgentsPage`)
Uses `ag-grid-react` to display the swarm status [ui/src/pages/agents/page.tsx:27]().
*   **Column Definitions**: Includes custom renderers for `AgentAvatar`, `HarnessCell`, and `AgentModelCell` [ui/src/pages/agents/page.tsx:61-172]().
*   **Capacity Visualization**: Displays current vs. max task load with status-based coloring [ui/src/pages/agents/page.tsx:133-162]().

### Identity Gate
The `IdentityGate` [ui/src/app/providers.tsx:43-49]() forces a user selection modal if the `CurrentUserContext` is in a `needs-pick` state, ensuring that all actions are attributed to a specific user.

---

## Technical Data Flow: Model Selection

This diagram bridges the gap between the raw JSON cache and the interactive UI settings.

```mermaid
graph TD
    subgraph "Static Assets"
        MDC["modelsdev-cache.json"]
    end

    subgraph "Domain Logic (ui/src/lib/agent-runtime-models.ts)"
        MOP["ModelOption Interface"]
        MGF["modelGroupsForHarness()"]
        RLC["reasoningLevelsFromCache()"]
    end

    subgraph "React State (ui/src/components/shared/agent-runtime-settings.tsx)"
        ARS["AgentRuntimeSettings Component"]
        MUT["useUpdateAgentRuntime mutation"]
    end

    MDC --> RLC
    RLC --> MOP
    MOP --> MGF
    MGF --> ARS
    ARS --> MUT
    MUT -->|"POST /api/agents/:id/runtime"| BE["Backend API"]
```

**Sources:** [ui/src/lib/agent-runtime-models.ts:23-166](), [ui/src/components/shared/agent-runtime-settings.tsx:116-181](), [ui/src/api/hooks/use-agents.ts]()

---

## Routing Configuration

The application uses a nested route structure in `router.tsx`.

| Path | Component | Purpose |
|------|-----------|---------|
| `/` | `Dashboard` | High-level swarm metrics |
| `/agents` | `AgentsPage` | Grid of all registered agents |
| `/agents/:id` | `AgentDetailPage` | Agent profile and runtime settings |
| `/tasks` | `TasksPage` | Task list and filtering |
| `/tasks/:id` | `TaskDetailPage` | Execution logs and task metadata |
| `/settings/*` | `SettingsPages` | Connections, Secrets, and API Keys |

**Sources:** [ui/src/app/router.tsx](), [ui/src/components/layout/app-sidebar.tsx:85-156]()

---

# Page: Task Visualization

# Task Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/migrations/081_metrics.sql](src/be/migrations/081_metrics.sql)
- [src/be/migrations/092_metrics_dashboard_combobox_filters.sql](src/be/migrations/092_metrics_dashboard_combobox_filters.sql)
- [src/http/metrics.ts](src/http/metrics.ts)
- [src/http/pages-public.ts](src/http/pages-public.ts)
- [src/metrics/version.ts](src/metrics/version.ts)
- [src/tests/metrics-http.test.ts](src/tests/metrics-http.test.ts)
- [src/tests/pages-authed-mode.test.ts](src/tests/pages-authed-mode.test.ts)
- [src/tests/pages-public-html.test.ts](src/tests/pages-public-html.test.ts)
- [src/tests/pages-public-json-redirect.test.ts](src/tests/pages-public-json-redirect.test.ts)
- [ui/src/api/hooks/use-tasks.ts](ui/src/api/hooks/use-tasks.ts)
- [ui/src/components/shared/tasks-table.tsx](ui/src/components/shared/tasks-table.tsx)
- [ui/src/pages/metrics/page.tsx](ui/src/pages/metrics/page.tsx)
- [ui/src/pages/pages/[id]/page.tsx](ui/src/pages/pages/[id]/page.tsx)
- [ui/src/pages/pages/page.tsx](ui/src/pages/pages/page.tsx)
- [ui/src/pages/tasks/[id]/page.tsx](ui/src/pages/tasks/[id]/page.tsx)
- [ui/src/pages/tasks/page.tsx](ui/src/pages/tasks/page.tsx)
- [ui/src/pages/usage/usage-layout.tsx](ui/src/pages/usage/usage-layout.tsx)

</details>



Task visualization in `agent-swarm` is handled by a set of React components that provide real-time monitoring of agent execution, task lifecycle tracking, and interactive artifact rendering. The system centers around the Task Detail page, which integrates metadata, real-time session logs, and cost metrics.

## Component Architecture

The visualization layer is built using Vite, React, and Tailwind CSS, leveraging `@tanstack/react-query` for data synchronization.

### Task Detail View
The primary entry point for task inspection is `ui/src/pages/tasks/[id]/page.tsx`. This page orchestrates several specialized components:

*   **`SessionLogViewer`**: Handles real-time log streaming and formatting [ui/src/pages/tasks/[id]/page.tsx:59]().
*   **`LogTimeline`**: A vertical rail component showing state transitions (created, claimed, completed) [ui/src/pages/tasks/[id]/page.tsx:162-187]().
*   **`TaskAttachmentsSection`**: Displays files or context objects associated with the task [ui/src/pages/tasks/[id]/page.tsx:61]().
*   **`MarkdownView`**: Renders task descriptions and agent outputs with full markdown support [ui/src/pages/tasks/[id]/page.tsx:57]().

**Task Detail Data Flow**

```mermaid
graph TD
    subgraph "React State Management"
        useTask["useTask(id)"]
        useSessionLogs["useTaskSessionLogs(id)"]
        useCosts["useSessionCosts(id)"]
    end

    subgraph "Code Entities (ui/src/pages/tasks/[id]/page.tsx)"
        Page["TaskDetailPage Component"]
        Timeline["LogTimeline Component"]
        LogViewer["SessionLogViewer Component"]
    end

    subgraph "API Endpoints (src/http/)"
        TaskAPI["GET /api/tasks/:id"]
        LogAPI["GET /api/tasks/:id/session-logs"]
        CostAPI["GET /api/session-costs"]
    end

    useTask -- "calls" --> TaskAPI
    useSessionLogs -- "calls" --> LogAPI
    useCosts -- "calls" --> CostAPI

    TaskAPI -- "returns AgentTask" --> Page
    LogAPI -- "returns AgentLog[]" --> Timeline
    CostAPI -- "returns SessionCost[]" --> Page
    
    Page --> LogViewer
    Page --> Timeline
```

**Sources:** [ui/src/pages/tasks/[id]/page.tsx:32-61](), [ui/src/api/hooks/use-tasks.ts:28-49]()

## Real-Time Session Logs

Session logs represent the raw communication between the agent runner and the LLM (e.g., Claude CLI).

### Data Retrieval
Logs are fetched via the `useTaskSessionLogs` hook, which polls the `api.fetchTaskSessionLogs(taskId)` endpoint every 5 seconds [ui/src/api/hooks/use-tasks.ts:42-49]().

### Log Formatting
The UI distinguishes between different event types to provide visual cues:
*   **`task_status_change`**: Colors dots based on status (green for completed, red for failed) [ui/src/pages/tasks/[id]/page.tsx:104-116]().
*   **`task_progress`**: Renders as italicized muted text for background updates [ui/src/pages/tasks/[id]/page.tsx:136-141]().
*   **Structured Output**: If the agent returns JSON (containing `status`, `output`, `summary`), the UI parses and pretty-prints it [ui/src/pages/tasks/[id]/page.tsx:209-225]().

**Sources:** [ui/src/pages/tasks/[id]/page.tsx:103-160](), [ui/src/api/hooks/use-tasks.ts:42-49]()

## Task Table and Filtering

The `TasksTable` (found in `ui/src/components/shared/tasks-table.tsx`) provides a high-density view of the swarm's workload using `ag-grid`.

### Column Management
Users can toggle visibility for columns like `source`, `cost`, `model`, `effort`, and `tags` [ui/src/components/shared/tasks-table.tsx:82-94](). Pinned columns include `description` and `status` to ensure context is never lost during horizontal scrolling [ui/src/components/shared/tasks-table.tsx:96]().

### Interactive Elements
*   **Source Pills**: Visual badges indicating where a task originated (e.g., Slack, GitHub, API, Schedule) [ui/src/components/shared/tasks-table.tsx:114-138]().
*   **Status Tooltips**: Hovering over a status badge reveals the latest progress message or failure reason using `MarkdownView` [ui/src/components/shared/tasks-table.tsx:160-181]().

**Sources:** [ui/src/components/shared/tasks-table.tsx:60-181](), [ui/src/pages/tasks/page.tsx:10-15]()

## Metrics Dashboard

The metrics system allows for SQL-driven visualization of swarm performance.

### SQL-to-Widget Pipeline
Metric definitions are stored as JSON in the `metrics` table. Each widget defines a SQL query and a visualization type (bar, line, or stat) [ui/src/pages/metrics/page.tsx:68-125]().

### Variable Injection
Dashboards support dynamic variables (e.g., Time Range, Requester, Agent). These are resolved in the UI as searchable comboboxes [ui/src/pages/metrics/page.tsx:219-227](). The backend replaces `{{variable}}` placeholders in the SQL before execution [ui/src/pages/metrics/page.tsx:103-110]().

**Metrics Entity Mapping**

```mermaid
graph LR
    subgraph "UI Space (ui/src/pages/metrics/page.tsx)"
        Def["MetricDefinition"]
        Widget["MetricWidget"]
        Viz["SharedBarChart / SharedLineChart"]
    end

    subgraph "Code Entity Space (src/be/db.ts)"
        DB_Metric["metrics table"]
        DB_Run["api/metrics/definitions/:id/run"]
    end

    Def -- "contains" --> Widget
    Widget -- "renders via" --> Viz
    DB_Metric -- "persists" --> Def
    DB_Run -- "executes SQL in" --> Widget
```

**Sources:** [ui/src/pages/metrics/page.tsx:68-125](), [src/be/migrations/092_metrics_dashboard_combobox_filters.sql:5-64]()

## DB-Backed Pages (Artifacts)

Agents can generate interactive HTML or JSON artifacts using the `create_page` tool. These are visualized in the dashboard under the `/pages/:id` route.

### Rendering Engine
*   **HTML Pages**: Rendered inside a sandboxed `<iframe>` [ui/src/pages/pages/[id]/page.tsx:143-156](). The system injects a `BROWSER_SDK_JS` and default styles (Tailwind, Space Grotesk) to ensure the artifact matches the dashboard theme [src/http/pages-public.ts:93-151]().
*   **Auth Modes**: The visualization supports `public`, `authed` (cookie-gated), and `password` modes [ui/src/pages/pages/[id]/page.tsx:6-17](). For `authed` pages, the UI first calls the `/launch` endpoint to mint a `page_session` cookie before loading the iframe [ui/src/pages/pages/[id]/page.tsx:114-122]().

### Public vs. Private Views
Public routes (`/p/:id`) allow external access, while the dashboard view (`/pages/:id`) provides management metadata like view counts and favorite toggles [ui/src/pages/pages/page.tsx:140-152]().

**Sources:** [ui/src/pages/pages/[id]/page.tsx:1-25](), [src/http/pages-public.ts:1-22](), [ui/src/pages/pages/page.tsx:52-161]()

---

# Page: Data Management Layer

# Data Management Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/db.ts](src/be/db.ts)
- [src/commands/runner.ts](src/commands/runner.ts)
- [src/http.ts](src/http.ts)
- [src/tests/agentmail-sending-skill.test.ts](src/tests/agentmail-sending-skill.test.ts)
- [src/types.ts](src/types.ts)
- [templates/skills/agentmail-sending/SKILL.md](templates/skills/agentmail-sending/SKILL.md)
- [templates/skills/attio-interaction/SKILL.md](templates/skills/attio-interaction/SKILL.md)
- [templates/skills/attio-interaction/config.json](templates/skills/attio-interaction/config.json)
- [templates/skills/attio-interaction/content.md](templates/skills/attio-interaction/content.md)
- [ui/public/provider-logos/attio.svg](ui/public/provider-logos/attio.svg)
- [ui/src/api/client.ts](ui/src/api/client.ts)
- [ui/src/api/types.ts](ui/src/api/types.ts)
- [ui/src/components/integrations/integration-card.tsx](ui/src/components/integrations/integration-card.tsx)
- [ui/src/components/integrations/required-skills-section.tsx](ui/src/components/integrations/required-skills-section.tsx)
- [ui/src/lib/integrations-catalog.ts](ui/src/lib/integrations-catalog.ts)
- [ui/src/pages/integrations/[id]/page.tsx](ui/src/pages/integrations/[id]/page.tsx)
- [ui/src/pages/integrations/page.tsx](ui/src/pages/integrations/page.tsx)

</details>



## Purpose and Scope

The Data Management Layer provides a structured interface between the React UI components and the HTTP API. It encapsulates communication logic, handles authentication, and manages state synchronization through a combination of a centralized `ApiClient` class [ui/src/api/client.ts:160-160]() and specialized React Query hooks [ui/src/pages/integrations/[id]/page.tsx:29-38](). This layer ensures that data fetching, caching, and mutations are handled consistently across the dashboard.

---

## API Client Architecture

The `ApiClient` class [ui/src/api/client.ts:160-160]() is the primary engine for HTTP communication. It handles base URL resolution, authentication header injection, and standardized error handling for the entire frontend application.

### Configuration and Authentication
The client resolves the backend URL via `getBaseUrl()` [ui/src/api/client.ts:172-179](). In development environments where the API runs on port 3013, it uses an empty string to allow Vite proxying; otherwise, it uses the configured `apiUrl` [ui/src/api/client.ts:174-177]().

Authentication is implemented in `getHeaders()` [ui/src/api/client.ts:161-170](), which injects a `Bearer` token if an API key is present in the configuration [ui/src/api/client.ts:166-168]().

### Resource-Specific Methods
The client provides typed methods for all backend domains:

| Domain | Key Methods | Response Types |
| :--- | :--- | :--- |
| **Agents** | `fetchAgents`, `updateAgentProfile` | `AgentsResponse`, `AgentWithTasks` |
| **Integrations** | `fetchConfigs`, `upsertConfigsBatch` | `SwarmConfigsResponse`, `SwarmConfig[]` |
| **Tasks** | `fetchTasks`, `fetchAgentTasks` | `TasksResponse`, `AgentTask[]` |
| **Workflows** | `fetchWorkflows`, `triggerWorkflow` | `WorkflowsResponse`, `WorkflowRun` |
| **Skills** | `fetchSkills`, `installRemoteSkill` | `SkillsResponse`, `Skill` |

**Sources:** [ui/src/api/client.ts:160-242](), [ui/src/api/client.ts:317-322](), [ui/src/api/client.ts:474-482]()

---

## React Query and State Management

The dashboard utilizes `@tanstack/react-query` to manage the lifecycle of server state. Hooks provide a declarative way for components to access data while benefiting from automatic caching and background refetching.

### Core Hooks
*   **`useAgents`**: Fetches the list of agents and their current status [ui/src/api/client.ts:180-185]().
*   **`useConfigs`**: Retrieves global or agent-specific configuration rows from the `swarm_config` table [ui/src/api/client.ts:474-478]().
*   **`useEnvPresence`**: Checks which environment variables are set in the server's process environment, helping the UI distinguish between DB-persisted settings and deployment-time env vars [ui/src/pages/integrations/page.tsx:56-56]().

### Mutation Patterns
For write operations, the system uses batch mutations to ensure atomicity when updating multiple configuration keys, such as during integration setup [ui/src/pages/integrations/[id]/page.tsx:31-31]().

```mermaid
graph TD
    subgraph "React Component Space"
        UI["IntegrationDetailPage"]
        Form["DirtyState (Local State)"]
    end

    subgraph "Data Layer (Code Entities)"
        Hook["useUpsertConfigsBatch"]
        Client["ApiClient.upsertConfigsBatch"]
        QueryCache["QueryClient Cache"]
    end

    subgraph "Backend API"
        Route["PUT /api/config/batch"]
        DB[("SQLite: swarm_config")]
    end

    UI -->|"1. User Edit"| Form
    UI -->|"2. Save Click"| Hook
    Hook -->|"3. HTTP Call"| Client
    Client -->|"4. Request"| Route
    Route -->|"5. Update"| DB
    DB -.->|"6. Success"| Route
    Route -.->|"7. Response"| Client
    Client -.->|"8. Invalidate"| QueryCache
    QueryCache -.->|"9. Re-render"| UI
```
**Sources:** [ui/src/api/client.ts:484-492](), [ui/src/pages/integrations/[id]/page.tsx:139-141](), [ui/src/pages/integrations/[id]/page.tsx:226-226]()

---

## Integrations Catalog and UI

The integrations system uses a static catalog to drive a dynamic configuration UI. This allows the dashboard to support complex integrations (like Slack or GitHub) without hardcoding form logic into every page.

### Integration Definitions
The `IntegrationDef` interface [ui/src/lib/integrations-catalog.ts:103-131]() defines the metadata, required fields, and recommended skills for a third-party service.

*   **`fields`**: An array of `IntegrationField` objects specifying the `swarm_config` keys (e.g., `SLACK_BOT_TOKEN`) and their UI types (text, password, boolean) [ui/src/lib/integrations-catalog.ts:15-33]().
*   **`specialFlow`**: Used for integrations requiring OAuth or custom CLI interactions, such as `linear-oauth` or `codex-cli` [ui/src/lib/integrations-catalog.ts:53-57]().
*   **`recommendedSkills`**: Declares skills that should be installed on specific agent roles for the integration to function [ui/src/lib/integrations-catalog.ts:124-130]().

### Integration Status Derivation
The UI calculates the status of an integration (Configured, Partial, Disabled, or Not Configured) by comparing the `INTEGRATIONS` catalog against the active `SwarmConfig` rows and `envPresence` data [ui/src/pages/integrations/page.tsx:60-72]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Operator wants to connect Slack"]
        Status["Status: 'Partial'"]
    end

    subgraph "Code Entity Space"
        Def["IntegrationDef (id: 'slack')"]
        Catalog["INTEGRATIONS Catalog"]
        StatusFn["deriveIntegrationStatus()"]
        Config["SwarmConfig (DB Rows)"]
        Env["EnvPresenceMap (process.env)"]
    end

    User -->|"Views"| Catalog
    Catalog --> Def
    Def -->|"Defines Keys"| StatusFn
    Config -->|"Checks Presence"| StatusFn
    Env -->|"Checks Presence"| StatusFn
    StatusFn -->|"Returns"| Status
```
**Sources:** [ui/src/lib/integrations-catalog.ts:147-158](), [ui/src/lib/integrations-status.ts:18-18](), [ui/src/pages/integrations/page.tsx:18-18]()

---

## Skill Installation Management

The Data Management Layer also facilitates the installation of "Skills" — procedural knowledge stored as Markdown files [templates/skills/agentmail-sending/SKILL.md:1-5]().

### Recommended Skills UI
Integrations can recommend specific skills. The `RecommendedSkillsSection` [ui/src/components/integrations/required-skills-section.tsx:28-28]() allows users to install these skills directly onto agent roles using the `useInstallRemoteSkill` hook [ui/src/components/integrations/required-skills-section.tsx:57-57]().

*   **`swarm-registry`**: Skills already published in the global swarm registry [ui/src/lib/integrations-catalog.ts:65-67]().
*   **`template`**: Skills defined within the repository's `templates/skills` directory, installable via `skill-install-remote` [ui/src/lib/integrations-catalog.ts:68-70]().

**Sources:** [ui/src/lib/integrations-catalog.ts:73-101](), [ui/src/components/integrations/required-skills-section.tsx:60-73]()

---

# Page: Workflow Engine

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

# Page: Workflow Engine Internals

# Workflow Engine Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/e2e-workflow-redesign.sh](scripts/e2e-workflow-redesign.sh)
- [src/be/migrations/011_step_next_port.sql](src/be/migrations/011_step_next_port.sql)
- [src/be/migrations/012_trigger_schema.sql](src/be/migrations/012_trigger_schema.sql)
- [src/http/workflows.ts](src/http/workflows.ts)
- [src/tests/workflow-async-v2.test.ts](src/tests/workflow-async-v2.test.ts)
- [src/tests/workflow-convergence.test.ts](src/tests/workflow-convergence.test.ts)
- [src/tests/workflow-definition-validation.test.ts](src/tests/workflow-definition-validation.test.ts)
- [src/tests/workflow-engine-v2.test.ts](src/tests/workflow-engine-v2.test.ts)
- [src/tests/workflow-input-redaction.test.ts](src/tests/workflow-input-redaction.test.ts)
- [src/tests/workflow-integration-io.test.ts](src/tests/workflow-integration-io.test.ts)
- [src/tests/workflow-io-schemas.test.ts](src/tests/workflow-io-schemas.test.ts)
- [src/tests/workflow-retry-v2.test.ts](src/tests/workflow-retry-v2.test.ts)
- [src/tests/workflow-trigger-schema.test.ts](src/tests/workflow-trigger-schema.test.ts)
- [src/tests/workflow-triggers-v2.test.ts](src/tests/workflow-triggers-v2.test.ts)
- [src/tests/workflow-versions.test.ts](src/tests/workflow-versions.test.ts)
- [src/workflows/checkpoint.ts](src/workflows/checkpoint.ts)
- [src/workflows/cooldown.ts](src/workflows/cooldown.ts)
- [src/workflows/definition.ts](src/workflows/definition.ts)
- [src/workflows/engine.ts](src/workflows/engine.ts)
- [src/workflows/executors/index.ts](src/workflows/executors/index.ts)
- [src/workflows/executors/raw-llm.ts](src/workflows/executors/raw-llm.ts)
- [src/workflows/executors/registry.ts](src/workflows/executors/registry.ts)
- [src/workflows/executors/validate.ts](src/workflows/executors/validate.ts)
- [src/workflows/index.ts](src/workflows/index.ts)
- [src/workflows/input.ts](src/workflows/input.ts)
- [src/workflows/recovery.ts](src/workflows/recovery.ts)
- [src/workflows/resume.ts](src/workflows/resume.ts)
- [src/workflows/templates.ts](src/workflows/templates.ts)
- [src/workflows/triggers.ts](src/workflows/triggers.ts)
- [thoughts/taras/plans/2026-03-18-workflow-redesign.md](thoughts/taras/plans/2026-03-18-workflow-redesign.md)
- [thoughts/taras/plans/2026-03-19-workflow-io-schemas-and-bugs.md](thoughts/taras/plans/2026-03-19-workflow-io-schemas-and-bugs.md)

</details>



The workflow engine in `agent-swarm` is an event-loop style DAG (Directed Acyclic Graph) executor designed for durability, observability, and flexibility. It manages the lifecycle of complex multi-agent operations, ensuring that state is persisted at every step and execution can resume seamlessly across server restarts or long-running wait states.

## Core Execution Flow

Workflow execution is centered around an event-loop style graph walker that processes nodes based on their readiness and the outcomes of preceding steps.

### startWorkflowExecution
The entry point for any workflow is `startWorkflowExecution`. It performs pre-flight checks, initializes the database records, and kicks off the initial graph walk [src/workflows/engine.ts:55-127]().

1.  **Trigger Validation**: If a `triggerSchema` is defined, the incoming `triggerData` is validated using a JSON Schema validator [src/workflows/engine.ts:62-67]().
2.  **Cooldown Check**: Verifies if the workflow is within its configured cooldown period to prevent rapid, redundant executions [src/workflows/engine.ts:69-79]().
3.  **Run Creation**: Generates a unique `runId` and persists the initial `workflow_runs` record [src/workflows/engine.ts:81-82]().
4.  **Input Resolution**: Resolves workflow-level inputs (including secrets and environment variables) and merges them into the initial execution context [src/workflows/engine.ts:100-112]().
5.  **Entry Node Discovery**: Identifies nodes with no incoming edges to begin execution [src/workflows/engine.ts:114]().

### walkGraph
The `walkGraph` function is the core engine loop. It manages the traversal of the DAG, handling convergence, parallel execution, and step dispatching [src/workflows/engine.ts:146-230]().

*   **Deduplication**: It ensures that convergence nodes (nodes with multiple predecessors) only execute once all active execution paths leading to them have completed [src/workflows/engine.ts:208-223]().
*   **Active Edge Tracking**: Unlike a structural BFS, the walker tracks "active edges"—paths actually taken during execution—to correctly handle conditional branching without deadlocking [src/workflows/engine.ts:161-194]().
*   **Batch Execution**: Nodes ready for execution are processed in batches. If a node is "instant", it completes immediately; if "async" (like an agent task), the walker pauses and waits for an external event [src/workflows/engine.ts:225-228]().

### Workflow Engine Logic Flow
The following diagram associates the logical flow of execution with the primary code entities responsible for each stage.

"Workflow Execution Flow"
```mermaid
graph TD
    subgraph "Request Space"
        Trigger["HTTP/MCP Trigger"]
    end

    subgraph "Engine Internals (src/workflows/engine.ts)"
        Start["startWorkflowExecution()"]
        Walker["walkGraph()"]
        ExecStep["executeStep()"]
    end

    subgraph "Executor Registry (src/workflows/executors/)"
        BaseExec["BaseExecutor.run()"]
        ConcreteExec["AgentTaskExecutor / ScriptExecutor / etc."]
    end

    subgraph "Persistence (src/be/db.ts)"
        DB_Run["createWorkflowRun()"]
        DB_Step["createWorkflowRunStep()"]
        DB_Check["checkpointStep()"]
    end

    Trigger --> Start
    Start --> DB_Run
    Start --> Walker
    Walker --> ExecStep
    ExecStep --> DB_Step
    ExecStep --> BaseExec
    BaseExec --> ConcreteExec
    ConcreteExec --> DB_Check
    DB_Check --> Walker
```
Sources: [src/workflows/engine.ts:55-230](), [src/workflows/executors/base.ts:28-80](), [src/be/db.ts:1-15]()

## Checkpoint and Resume

Durability is achieved through atomic checkpoints. Every time a node completes, the engine persists the output and the updated global context to the database.

### Checkpointing
The `checkpointStep` function (and its variants for failure or waiting states) updates the `workflow_run_steps` table and the `context` column in `workflow_runs` [src/workflows/checkpoint.ts:1-20](). This ensures that if the process crashes, the engine knows exactly which nodes finished and what data they produced.

### Resume Mechanisms
Workflows resume via the `WorkflowEventBus`. When an asynchronous task (like a Claude agent finishing a job) completes, it emits a `task.completed` event [src/workflows/resume.ts:50-58]().

1.  **resumeFromTaskCompletion**: Triggered by the event bus. It loads the run context, updates the step with the task's output, and calls `walkGraph` starting from the successors of the completed node [src/workflows/resume.ts:99-154]().
2.  **Recovery on Startup**: The `recoverIncompleteRuns` function scans the database for runs in `running` or `waiting` states upon server boot. It reconstructs the execution state and restarts the walker for any interrupted workflows [src/workflows/recovery.ts:29-49]().

### Workflow State Transition
This diagram maps the high-level states to the functions that trigger transitions.

"State Transitions and Code Entities"
```mermaid
stateDiagram-v2
    [*] --> running: startWorkflowExecution()
    running --> waiting: executeStep() -> mode: 'async'
    waiting --> running: resumeFromTaskCompletion()
    running --> failed: checkpointStepFailure()
    running --> completed: finalizeOrWait()
    
    state running {
        direction LR
        StepExec: executeStep()
        GraphWalk: walkGraph()
        GraphWalk --> StepExec
    }

    state "Recovery Space" as Recovery {
        direction TB
        recoverIncompleteRuns() --> running: if 'running'
        recoverIncompleteRuns() --> waiting: if 'waiting'
    }
```
Sources: [src/workflows/engine.ts:146-230](), [src/workflows/resume.ts:99-154](), [src/workflows/recovery.ts:29-49]()

## Input Resolution and Secret Redaction

The engine provides a robust system for handling dynamic data and sensitive information.

### Input Resolution
Before execution, `resolveInputs` processes the workflow's `input` configuration [src/workflows/input.ts:1-30](). It supports:
*   **Literal Values**: Plain strings, numbers, or objects.
*   **Environment Variables**: Referenced via `${ENV_VAR_NAME}`.
*   **Secrets**: Referenced via `secret.SECRET_NAME`, which are fetched from the encrypted credential store.

### Secret Redaction
To prevent sensitive data from leaking into logs or the web dashboard, the engine identifies keys marked as secrets. When the execution context is persisted to the database, `redactSecretsForStorage` replaces these values with a `[REDACTED]` placeholder [src/workflows/engine.ts:20-23]().

## Retry Poller and Cooldown

### Retry Poller
If a step fails and has a defined `retry` policy, the engine calculates the `nextRetryAt` time using exponential backoff [src/workflows/engine.ts:330-345](). The `retry-poller` is a background service that periodically queries the database for steps whose retry time has passed and re-invokes `walkGraph` for those specific nodes [src/workflows/retry-poller.ts:1-25]().

### Cooldown
Workflows can define a `cooldown` period (e.g., "5 minutes"). The `shouldSkipCooldown` function checks the `finishedAt` timestamp of the most recent run for that workflow. If the current time is within the window, the new run is immediately marked as `skipped` with an error of `cooldown` [src/workflows/cooldown.ts:1-15]().

## Workflow Versioning

Workflows are versioned to ensure that running executions are not disrupted by changes to the workflow definition.
*   **Snapshots**: Every time a workflow is updated via the API, a snapshot of the current definition is stored in the `workflow_versions` table [src/workflows/version.ts:1-10]().
*   **Execution Pinning**: When a run starts, it is optionally pinned to a specific version ID. The engine uses the definition from that version throughout the run's lifecycle, ensuring consistency even if the "main" workflow definition is modified mid-run [src/http/workflows.ts:10-15]().

## Wait States

The engine supports explicit wait states through the `wait` executor or async nodes.
*   **Time-based Wait**: The run enters a `waiting` state until a specific duration has passed, managed by the `wait-poller` [src/workflows/wait-poller.ts:1-18]().
*   **Event-based Wait**: The run waits for a specific named event to be published to the `WorkflowEventBus`. This is used for human-in-the-loop approvals or external system callbacks [src/workflows/resume.ts:80-89]().

| Feature | Implementation File | Key Function/Class |
| :--- | :--- | :--- |
| **Execution Loop** | `src/workflows/engine.ts` | `walkGraph` |
| **Persistence** | `src/workflows/checkpoint.ts` | `checkpointStep` |
| **Recovery** | `src/workflows/recovery.ts` | `recoverIncompleteRuns` |
| **Retries** | `src/workflows/retry-poller.ts` | `startRetryPoller` |
| **Triggers** | `src/workflows/triggers.ts` | `handleWebhookTrigger` |

Sources: [src/workflows/engine.ts:1-350](), [src/workflows/resume.ts:1-160](), [src/workflows/input.ts:1-50](), [src/workflows/retry-poller.ts:1-30](), [src/workflows/version.ts:1-20]()

---

# Page: Workflow Executors

# Workflow Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runbooks/workflows.md](runbooks/workflows.md)
- [src/be/migrations/008_workflow_redesign.sql](src/be/migrations/008_workflow_redesign.sql)
- [src/be/migrations/010_step_diagnostics.sql](src/be/migrations/010_step_diagnostics.sql)
- [src/scripts-runtime/egress-secrets.ts](src/scripts-runtime/egress-secrets.ts)
- [src/tests/prompt-template-remaining.test.ts](src/tests/prompt-template-remaining.test.ts)
- [src/tests/scripts-runtime-secret-egress.test.ts](src/tests/scripts-runtime-secret-egress.test.ts)
- [src/tests/template-fetch.test.ts](src/tests/template-fetch.test.ts)
- [src/tests/workflow-executors.test.ts](src/tests/workflow-executors.test.ts)
- [src/tests/workflow-registry.test.ts](src/tests/workflow-registry.test.ts)
- [src/tests/workflow-retry-validation.test.ts](src/tests/workflow-retry-validation.test.ts)
- [src/tests/workflow-swarm-script.test.ts](src/tests/workflow-swarm-script.test.ts)
- [src/tests/workflow-template.test.ts](src/tests/workflow-template.test.ts)
- [src/tools/workflows/create-workflow.ts](src/tools/workflows/create-workflow.ts)
- [src/tools/workflows/patch-workflow-node.ts](src/tools/workflows/patch-workflow-node.ts)
- [src/tools/workflows/patch-workflow.ts](src/tools/workflows/patch-workflow.ts)
- [src/tools/workflows/update-workflow.ts](src/tools/workflows/update-workflow.ts)
- [src/workflows/executors/base.ts](src/workflows/executors/base.ts)
- [src/workflows/executors/code-match.ts](src/workflows/executors/code-match.ts)
- [src/workflows/executors/notify.ts](src/workflows/executors/notify.ts)
- [src/workflows/executors/property-match.ts](src/workflows/executors/property-match.ts)
- [src/workflows/executors/script.ts](src/workflows/executors/script.ts)
- [src/workflows/executors/swarm-script.ts](src/workflows/executors/swarm-script.ts)
- [src/workflows/executors/vcs.ts](src/workflows/executors/vcs.ts)
- [src/workflows/retry-poller.ts](src/workflows/retry-poller.ts)
- [src/workflows/template.ts](src/workflows/template.ts)
- [templates/workflows/llm-safe-release-context/config.json](templates/workflows/llm-safe-release-context/config.json)
- [templates/workflows/llm-safe-release-context/content.md](templates/workflows/llm-safe-release-context/content.md)

</details>



Workflow Executors are the operational units of the `agent-swarm` DAG engine. Each node in a workflow definition is associated with a specific executor type that defines how the node's `config` is processed, how it interacts with the system (agents, databases, scripts), and what output it returns to the workflow context for downstream interpolation.

## Executor Architecture

The system utilizes a registry-based pattern to decouple the workflow engine's graph-walking logic from the specific implementation of node types.

### BaseExecutor and Registry
All executors inherit from the `BaseExecutor` class [src/workflows/executors/base.ts](). This base class enforces a consistent interface using Zod schemas for configuration and output validation.

The `ExecutorRegistry` [src/workflows/executors/registry.ts]() maintains a mapping of type strings (e.g., `"agent-task"`, `"script"`) to executor instances. During workflow execution, the engine calls `registry.get(node.type)` to retrieve the appropriate handler [src/workflows/retry-poller.ts:68-68]().

### Execution Lifecycle
1.  **Interpolation**: Before execution, the node's `config` is deep-interpolated using the current workflow context [src/workflows/retry-poller.ts:64-65]().
2.  **Run**: The executor's `run()` method is called with the interpolated config, context, and metadata [src/workflows/retry-poller.ts:78-82]().
3.  **Checkpoint**: Results are stored in the `workflow_run_steps` table, and successful outputs are merged into the workflow run's context [src/workflows/retry-poller.ts:137-137]().

**Executor Data Flow**

```mermaid
graph TD
    subgraph "Workflow Engine Space"
        Engine["walkGraph (engine.ts)"]
        Poller["poll (retry-poller.ts)"]
    end

    subgraph "Code Entity Space"
        Registry["ExecutorRegistry (registry.ts)"]
        Base["BaseExecutor (base.ts)"]
        AgentExec["AgentTaskExecutor"]
        ScriptExec["ScriptExecutor (script.ts)"]
        SwarmExec["SwarmScriptExecutor (swarm-script.ts)"]
    end

    Engine --> Registry
    Poller --> Registry
    Registry --> AgentExec
    Registry --> ScriptExec
    Registry --> SwarmExec
    
    AgentExec -- "inherits" --> Base
    ScriptExec -- "inherits" --> Base
    SwarmExec -- "inherits" --> Base
```
Sources: [src/workflows/executors/registry.ts:1-25](), [src/workflows/retry-poller.ts:63-82](), [src/workflows/executors/base.ts:1-30]()

---

## Built-in Executor Types

### 1. agent-task
The primary executor for multi-agent orchestration. It creates an `AgentTask` in the database, which is then picked up by the agent polling system.
*   **Mode**: `deferred` (the workflow waits for the task to reach a terminal state).
*   **Config**: Includes `template`, `agentId`, `priority`, and `outputSchema` [runbooks/workflows.md:65-76]().
*   **Data Flow**: The agent's raw JSON output (validated via `store-progress`) is returned under the `taskOutput` key [runbooks/workflows.md:11-12]().

### 2. script
Runs inline code snippets directly within the workflow runner's environment.
*   **Runtimes**: `bash`, `ts` (via Bun), and `python` [src/workflows/executors/script.ts:8-8]().
*   **Behavior**: Captures `stdout`, `stderr`, and `exitCode`. If `stdout` is valid JSON, it is automatically merged into the node output [src/workflows/executors/script.ts:58-63]().
*   **Safety**: Supports a configurable `timeout` (default 30s) [src/workflows/executors/script.ts:11-11]().

### 3. swarm-script
Executes reusable scripts from the system's script catalog (`scripts` table) [src/workflows/executors/swarm-script.ts:1-5]().
*   **Resolution**: Looks up scripts by name in either `global` or `agent` scope [src/workflows/executors/swarm-script.ts:141-149]().
*   **Versioning**: Supports `pinHash` to execute a specific historical version of a script [src/workflows/executors/swarm-script.ts:169-175]().
*   **Credentials**: Automatically binds agent-specific credentials to the script execution environment [src/workflows/executors/swarm-script.ts:71-78]().

### 4. raw-llm
Allows direct interaction with an LLM without creating a full agent task. Useful for simple transformations or classification that don't require tool use or environment access.

### 5. notify
Sends messages to communication channels (e.g., Slack).
*   **Config**: Requires `channelId` and `message` [src/tests/workflow-executors.test.ts:13-13]().
*   **Implementation**: Uses `db.postMessage` to inject content into the swarm's communication layer [src/tests/workflow-executors.test.ts:32-36]().

### 6. human-in-the-loop
Pauses the workflow and creates an inbox item for a lead agent or human operator to approve/reject. The workflow resumes only after an external signal is received.

### 7. vcs
Performs Version Control System operations such as creating pull requests, checking out code, or tagging releases [src/workflows/executors/vcs.ts:1-20]().

### 8. validate, code-match, and property-match
These are "Logic Gate" executors used for branching and verification.

| Executor | Purpose | Key Config |
| :--- | :--- | :--- |
| `property-match` | JSON path comparison | `conditions` (field, op, value) [src/workflows/executors/property-match.ts:13-17]() |
| `code-match` | Custom TS logic for branching | `code`, `outputPorts` [src/workflows/executors/code-match.ts:12-12]() |
| `validate` | JSON Schema validation | `schema` [src/workflows/executors/validate.ts:21-21]() |

Sources: [runbooks/workflows.md:78-112](), [src/workflows/executors/script.ts:7-19](), [src/workflows/executors/swarm-script.ts:13-37](), [src/tests/workflow-executors.test.ts:12-22]()

---

## Execution Logic and Retries

The `startRetryPoller` [src/workflows/retry-poller.ts:23-23]() is responsible for recovering failed steps or handling steps that were interrupted.

### Retry Policies
Executors can define a default `retryPolicy`, which can be overridden at the node level in the workflow definition [src/workflows/retry-poller.ts:88-88]().
*   **Strategies**: `exponential` (with jitter) or `linear` [src/workflows/retry-poller.ts:197-205]().
*   **Calculation**: The `calculateDelay` function determines the `nextRetryAt` timestamp based on the `attempt` count [src/workflows/retry-poller.ts:194-206]().

### Logic Gate Branching
Executors like `PropertyMatchExecutor` use a `nextPort` mechanism to determine the next node in the DAG. For example, a `property-match` node returns `true` or `false` ports [src/tests/workflow-executors.test.ts:131-132](). The engine uses `getSuccessors` to find nodes connected to that specific port [src/workflows/retry-poller.ts:140-140]().

**Logical Branching Mapping**

```mermaid
graph LR
    subgraph "Natural Language Logic"
        If["If 'status' is 'success'"]
        Then["Go to 'Notify'"]
        Else["Go to 'Retry'"]
    end

    subgraph "Code Entity Space"
        Node["WorkflowNode (definition.ts)"]
        Exec["PropertyMatchExecutor (property-match.ts)"]
        PortT["nextPort: 'true'"]
        PortF["nextPort: 'false'"]
        Succ["getSuccessors (definition.ts)"]
    end

    If --> Node
    Node --> Exec
    Exec --> PortT
    Exec --> PortF
    PortT --> Succ
    PortF --> Succ
    Succ --> Then
    Succ --> Else
```
Sources: [src/workflows/executors/property-match.ts:13-20](), [src/workflows/definition.ts:10-10](), [src/workflows/retry-poller.ts:139-141]()

---

## Script Execution Environment

The `SwarmScriptExecutor` leverages a specialized loader to execute TypeScript in a sandboxed manner.

*   **Resource Limits**: Defaults to 30s wall-clock time and 60s CPU time [runbooks/workflows.md:96-97]().
*   **Timeout Handling**: The executor uses `Promise.race` between the script execution and a timeout promise [src/workflows/executors/script.ts:42-42]().
*   **Return Values**: Scripts return a `result` object. In workflows, these are accessed via `{{nodeId.result.field}}` [runbooks/workflows.md:111-112]().

Sources: [src/workflows/executors/swarm-script.ts:9-11](), [src/workflows/executors/script.ts:128-138](), [runbooks/workflows.md:92-97]()

---

# Page: Workflow Triggers and HTTP API

# Workflow Triggers and HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/e2e-workflow-redesign.sh](scripts/e2e-workflow-redesign.sh)
- [src/http/workflows.ts](src/http/workflows.ts)
- [src/tests/workflow-http-v2.test.ts](src/tests/workflow-http-v2.test.ts)
- [src/tests/workflow-input-redaction.test.ts](src/tests/workflow-input-redaction.test.ts)
- [src/tests/workflow-triggers-v2.test.ts](src/tests/workflow-triggers-v2.test.ts)
- [src/tests/workflow-versions.test.ts](src/tests/workflow-versions.test.ts)
- [src/tools/workflows/get-workflow.ts](src/tools/workflows/get-workflow.ts)
- [src/tools/workflows/list-workflow-runs.ts](src/tools/workflows/list-workflow-runs.ts)
- [src/tools/workflows/list-workflows.ts](src/tools/workflows/list-workflows.ts)
- [src/tools/workflows/trigger-workflow.ts](src/tools/workflows/trigger-workflow.ts)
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



The workflow engine supports multiple entry points for execution, ranging from automated external webhooks and time-based schedules to manual triggers via the HTTP API and MCP tools. All triggers converge on the same execution logic while providing specialized handling for authentication, payload parsing, and validation.

## Workflow Triggers

Triggers are defined in the `triggers` array of a `Workflow` object. The system currently supports three primary trigger types: `webhook`, `schedule`, and `manual`.

### Webhook Triggers and HMAC Verification
Webhooks allow external systems to initiate workflows. To ensure security, the engine implements HMAC-SHA256 signature verification.

*   **Signature Resolution**: The system checks for signatures in a configured `hmacHeader` or falls back to common headers like `X-Hub-Signature-256`, `x-signature`, or `x-webhook-signature` [src/workflows/triggers.ts:8-12]().
*   **Secret Resolution**: HMAC secrets can be literal strings, environment variables (`${VAR}`), or swarm secrets (`secret.NAME`) [src/workflows/triggers.ts:45-57]().
*   **Verification**: The `verifyHmacSignature` function performs a constant-time comparison between the provided signature and the calculated HMAC of the raw request body [src/workflows/triggers.ts:172-195]().
*   **Payload Parsing**: Incoming payloads are parsed as JSON to allow downstream nodes to use deep path interpolation (e.g., `{{trigger.repository.name}}`) [src/workflows/triggers.ts:111-135]().

### Schedule Triggers
Workflows can be linked to `ScheduledTask` entries in the database. When a schedule fires, the `handleScheduleTrigger` function finds all workflows associated with that `scheduleId` and starts their execution [src/workflows/triggers.ts:142-166]().

### Manual and MCP Triggers
Manual triggers are initiated via the `trigger-workflow` MCP tool or the REST API. These triggers bypass external signature checks but still respect workflow `enabled` status and `cooldown` configurations [src/tools/workflows/trigger-workflow.ts:33-55]().

### Cooldown and Schema Validation
Before any trigger starts a run, the engine performs two checks:
1.  **JSON Schema Validation**: If a `triggerSchema` is defined on the workflow, the incoming `triggerData` is validated using `validateJsonSchema`. If it fails, a `TriggerSchemaError` is thrown [src/workflows/engine.ts:61-67]().
2.  **Cooldown Check**: The engine checks `shouldSkipCooldown`. If active, the run is created with a `skipped` status and the reason `cooldown` [src/workflows/engine.ts:69-79]().

Sources: [src/workflows/triggers.ts:1-209](), [src/workflows/engine.ts:55-80](), [src/tools/workflows/trigger-workflow.ts:8-121]()

## Trigger Data Flow

The following diagram illustrates how different trigger sources are normalized into a `WorkflowRun`.

### Trigger Normalization Flow
```mermaid
graph TD
    subgraph "External Sources"
        WH["HTTP Webhook"]
        SCH["Schedule Poller"]
    end

    subgraph "Internal Sources"
        MCP["MCP Tool: trigger-workflow"]
        API["POST /api/workflows/:id/trigger"]
    end

    WH -->|"handleWebhookTrigger()"| VAL["Validation & HMAC"]
    SCH -->|"handleScheduleTrigger()"| START
    MCP --> START
    API --> START

    VAL -->|"verifyHmacSignature()"| START["startWorkflowExecution()"]
    
    START --> SCHEMA{"Check triggerSchema"}
    SCHEMA -->|"Invalid"| ERR["TriggerSchemaError"]
    SCHEMA -->|"Valid"| COOL{"Check Cooldown"}
    
    COOL -->|"Active"| SKIP["Create Run (status: skipped)"]
    COOL -->|"Expired"| RUN["Create Run (status: running)"]
    
    RUN -->|"walkGraph()"| EXEC["Node Execution"]
```
Sources: [src/workflows/triggers.ts:71-120](), [src/workflows/engine.ts:55-127](), [src/tools/workflows/trigger-workflow.ts:33-55]()

## Workflow HTTP API

The HTTP API provides a full CRUD interface for managing workflows and their execution lifecycle. Routes are defined using a structured `route` utility that enforces Zod-based validation for parameters, queries, and bodies.

### Workflow Management (CRUD)
*   **List**: `GET /api/workflows` - Supports `fields=slim` (default) or `fields=full` to toggle the inclusion of heavy DAG definitions [src/http/workflows.ts:39-54]().
*   **Create**: `POST /api/workflows` - Validates the initial `WorkflowDefinition` for structural integrity (e.g., ensuring exactly one entry node) [src/http/workflows.ts:56-77]().
*   **Update**: `PUT /api/workflows/{id}` - Updates the workflow and automatically creates a version snapshot via `snapshotWorkflow` [src/http/workflows.ts:92-116]().
*   **Patch**: `PATCH /api/workflows/{id}` and `PATCH /api/workflows/{id}/nodes/{nodeId}` - Allows granular updates to the DAG structure without sending the entire definition [src/http/workflows.ts:118-146]().

### Run Management
*   **Trigger**: `POST /api/workflows/{id}/trigger` - Manually starts an execution [src/http/workflows.ts:161-174]().
*   **Retry**: `POST /api/workflows/runs/{runId}/retry` - Restarts a failed run from the point of failure using `retryFailedRun` [src/http/workflows.ts:252-264]().
*   **Cancel**: `POST /api/workflows/runs/{runId}/cancel` - Aborts a `waiting` or `running` workflow, including cancelling any linked agent tasks [src/http/workflows.ts:266-278]().

### API to Code Mapping
```mermaid
graph LR
    subgraph "HTTP Routes (src/http/workflows.ts)"
        R_CREATE["POST /api/workflows"]
        R_TRIGGER["POST /api/workflows/:id/trigger"]
        R_RETRY["POST /api/workflows/runs/:runId/retry"]
    end

    subgraph "DB Operations (src/be/db.ts)"
        DB_CW["createWorkflow"]
        DB_CWR["createWorkflowRun"]
    end

    subgraph "Engine Logic (src/workflows/)"
        E_START["startWorkflowExecution"]
        E_RETRY["retryFailedRun"]
        E_SNAP["snapshotWorkflow"]
    end

    R_CREATE --> DB_CW
    R_CREATE --> E_SNAP
    R_TRIGGER --> E_START
    E_START --> DB_CWR
    R_RETRY --> E_RETRY
```
Sources: [src/http/workflows.ts:1-300](), [src/workflows/engine.ts:55-127](), [src/workflows/resume.ts:291-315]()

## MCP Integration

The `agent-swarm` provides several MCP tools to allow agents to interact with the workflow system.

| Tool Name | Purpose | Key File |
| :--- | :--- | :--- |
| `trigger-workflow` | Starts a workflow with optional `triggerData`. | [src/tools/workflows/trigger-workflow.ts]() |
| `list-workflows` | Returns a list of available workflows. | [src/tools/workflows/list-workflows.ts]() |
| `get-workflow` | Returns the full definition and status of a workflow. | [src/tools/workflows/get-workflow.ts]() |
| `list-workflow-runs` | Queries the history of runs for a specific workflow. | [src/tools/workflows/list-workflow-runs.ts]() |

### Structured Error Handling in MCP
The `trigger-workflow` tool provides specialized handling for `TriggerSchemaError`. If an agent provides an invalid payload, the tool returns the specific validation errors along with the workflow's `triggerSchema`. This allows the calling LLM to self-correct the payload and retry the request [src/tools/workflows/trigger-workflow.ts:93-113]().

Sources: [src/tools/workflows/trigger-workflow.ts:8-121](), [src/workflows/engine.ts:37-42]()

## Input Resolution and Redaction

Workflows support dynamic input resolution for credentials and configuration.

### Resolution Patterns
The `resolveInputValue` function supports three modes [src/workflows/input.ts:27-52]():
1.  **Environment Variables**: `${VAR_NAME}` - Resolved via `process.env`.
2.  **Swarm Secrets**: `secret.NAME` - Resolved via the global config store in the database.
3.  **Literals**: Any other string is passed through as-is.

### Security and Redaction
To prevent leaking sensitive information in logs or the UI, the engine identifies "secret keys" based on the resolution pattern or sensitive naming heuristics (e.g., keys containing `TOKEN` or `SECRET`) [src/workflows/input.ts:71-86]().

When a workflow step is checkpointed, the `redactSecretsForStorage` function replaces these sensitive values with `***REDACTED***` in the persisted `workflow_run_steps` record, while maintaining the real values in the active execution context [src/workflows/input.ts:99-116]().

Sources: [src/workflows/input.ts:1-117](), [src/workflows/engine.ts:115-125]()

---

# Page: Scripts and Skills

# Scripts and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bundle-script-types.ts](scripts/bundle-script-types.ts)
- [scripts/check-db-boundary.sh](scripts/check-db-boundary.sh)
- [scripts/check-sdk-tool-registration.ts](scripts/check-sdk-tool-registration.ts)
- [src/be/audit-user.ts](src/be/audit-user.ts)
- [src/be/migrations/101_script_connections.sql](src/be/migrations/101_script_connections.sql)
- [src/be/script-connections.ts](src/be/script-connections.ts)
- [src/be/script-credential-broker.ts](src/be/script-credential-broker.ts)
- [src/be/scripts/db.ts](src/be/scripts/db.ts)
- [src/be/skill-sync.ts](src/be/skill-sync.ts)
- [src/http/scripts.ts](src/http/scripts.ts)
- [src/http/skills.ts](src/http/skills.ts)
- [src/providers/codex-skill-resolver.ts](src/providers/codex-skill-resolver.ts)
- [src/scripts-runtime/api-client.ts](src/scripts-runtime/api-client.ts)
- [src/scripts-runtime/api-types.ts](src/scripts-runtime/api-types.ts)
- [src/scripts-runtime/ctx.ts](src/scripts-runtime/ctx.ts)
- [src/scripts-runtime/eval-harness.ts](src/scripts-runtime/eval-harness.ts)
- [src/scripts-runtime/executors/types.ts](src/scripts-runtime/executors/types.ts)
- [src/scripts-runtime/loader.ts](src/scripts-runtime/loader.ts)
- [src/tests/audit-updated-by.test.ts](src/tests/audit-updated-by.test.ts)
- [src/tests/audit-user.test.ts](src/tests/audit-user.test.ts)
- [src/tests/provider-command-format.test.ts](src/tests/provider-command-format.test.ts)
- [src/tests/runner-skills-refresh.test.ts](src/tests/runner-skills-refresh.test.ts)
- [src/tests/skill-fs-writer.test.ts](src/tests/skill-fs-writer.test.ts)
- [src/tests/skill-parser.test.ts](src/tests/skill-parser.test.ts)
- [src/tests/skill-sync.test.ts](src/tests/skill-sync.test.ts)
- [src/tests/skills-signature.test.ts](src/tests/skills-signature.test.ts)
- [src/tools/script-common.ts](src/tools/script-common.ts)
- [src/utils/skill-fs-writer.ts](src/utils/skill-fs-writer.ts)
- [src/utils/skills-refresh.ts](src/utils/skills-refresh.ts)
- [thoughts/taras/plans/2026-05-25-hot-reload-skills.md](thoughts/taras/plans/2026-05-25-hot-reload-skills.md)

</details>



The `agent-swarm` platform provides two primary mechanisms for extending agent capabilities: **Scripts** and **Skills**. While both allow agents to perform complex actions, they serve different roles in the ecosystem. Scripts are sandboxed TypeScript programs executed via a specialized runtime for one-off or workflow-integrated logic. Skills are persistent, structured "capabilities" (following patterns like Claude Code or Pi skills) that are synchronized directly into the agent's filesystem to modify its base behavior and toolset.

## 11.1 Scripts Runtime

The Scripts Runtime provides a secure, sandboxed environment for executing TypeScript code. It features a specialized `eval-harness` that uses the Bun runtime to execute scripts with strict resource limits and an allowlisted SDK.

### Key Components
- **Native Executor**: Manages the lifecycle of a script execution, including setting up temporary directories and handling I/O [src/scripts-runtime/eval-harness.ts:61-78]().
- **SDK Allowlist**: Restricts scripts to a safe subset of MCP tools and standard libraries [scripts/check-sdk-tool-registration.ts:13-34]().
- **Credential Broker**: Injects necessary secrets and API keys into the script context without exposing them to the agent's main process [src/be/script-credential-broker.ts]().
- **Type-Checking**: Ensures script validity before execution using the TypeScript compiler [src/http/scripts.ts:25-29]().

For details, see [Scripts Runtime](#11.1).

### Script Execution Flow
The following diagram illustrates how a script moves from the HTTP API into the sandboxed runtime.

**Script Dispatch and Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User/Agent Intent"]
    end

    subgraph "Code Entity Space"
        RunRoute["/api/scripts/run [src/http/scripts.ts]"]
        Loader["runScript [src/scripts-runtime/loader.ts]"]
        Executor["ScriptExecutor [src/scripts-runtime/executors/types.ts]"]
        Harness["eval-harness.ts [src/scripts-runtime/eval-harness.ts]"]
        DB["scripts table [src/be/scripts/db.ts]"]
    end

    User --> RunRoute
    RunRoute --> DB
    RunRoute --> Loader
    Loader --> Executor
    Executor --> Harness
```
Sources: [src/http/scripts.ts:101-117](), [src/scripts-runtime/loader.ts:57-105](), [src/scripts-runtime/eval-harness.ts:80-134]().

---

## 11.2 Skills System

The Skills System allows for the dynamic installation and hot-reloading of agent capabilities. Skills are defined as `SKILL.md` files (and optional supporting code) that are synchronized to the local filesystems of worker agents, making them immediately available to underlying harnesses like Claude Code, Pi, or Codex.

### Key Features
- **Filesystem Sync**: Automatically writes installed skills to standard harness paths (e.g., `~/.claude/skills/`) [src/be/skill-sync.ts:4-10]().
- **Hot-Reloading**: Uses a signature-based polling mechanism to detect skill changes and refresh them mid-session without requiring a container restart [src/utils/skills-refresh.ts:1-21]().
- **Multi-Harness Support**: Formats and installs skills for multiple providers simultaneously, including Claude, Pi, and Codex [src/be/skill-sync.ts:132-147]().
- **Skill-FS Writer**: A robust utility for managing the physical layout of skills on disk, including cleanup of stale files [src/utils/skill-fs-writer.ts]().

For details, see [Skills System](#11.2).

### Skill Synchronization Architecture
This diagram shows how skills are persisted in the database and projected onto the worker's filesystem.

**Skill Projection Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        SkillDef["Capability Description (SKILL.md)"]
    end

    subgraph "Code Entity Space"
        SkillDB["skills table [src/be/db.ts]"]
        SyncService["syncSkillsToFilesystem [src/be/skill-sync.ts]"]
        FSWriter["writeSkillsToFilesystem [src/utils/skill-fs-writer.ts]"]
        WorkerRefresh["refreshSkillsIfChanged [src/utils/skills-refresh.ts]"]
        ClaudeDir["~/.claude/skills/"]
    end

    SkillDef --> SkillDB
    SkillDB --> SyncService
    SyncService --> FSWriter
    WorkerRefresh -- "Polls Signature" --> SyncService
    FSWriter --> ClaudeDir
```
Sources: [src/be/skill-sync.ts:33-58](), [src/utils/skills-refresh.ts:39-107](), [src/utils/skill-fs-writer.ts]().

---

## 11.3 Seed Scripts and Templates

To accelerate deployment, the system includes a library of **Seed Scripts** and **Templates**. These are pre-defined scripts and skill configurations that provide common utility functions and agent behaviors out-of-the-box.

### Categories
- **Official Templates**: Standardized scripts for common operations like auditing logs or evaluating memory performance.
- **Compound Insights**: Complex scripts that aggregate data across multiple agents or tasks to provide high-level summaries.
- **Schedule Health**: Scripts designed to run as recurring tasks to monitor the status of the swarm.
- **Template Registry**: A central catalog within the database that manages versioning and updates for these seed materials.

For details, see [Seed Scripts and Templates](#11.3).

| Feature | Scripts | Skills |
| :--- | :--- | :--- |
| **Primary Use** | Task-specific logic / Workflows | Persistent agent capabilities |
| **Runtime** | Sandboxed TypeScript (Bun) | Harness-native (Claude/Pi/etc.) |
| **Storage** | `scripts` table [src/be/scripts/db.ts]() | `skills` table [src/be/db.ts]() |
| **Hot-Reload** | Immediate (on run) | Per-task refresh [src/utils/skills-refresh.ts]() |

Sources: [src/be/scripts/db.ts:144-171](), [src/be/db.ts:19](), [src/utils/skills-refresh.ts:1-9]().

---

# Page: Scripts Runtime

# Scripts Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bundle-script-types.ts](scripts/bundle-script-types.ts)
- [scripts/check-sdk-tool-registration.ts](scripts/check-sdk-tool-registration.ts)
- [src/be/audit-user.ts](src/be/audit-user.ts)
- [src/be/migrations/101_script_connections.sql](src/be/migrations/101_script_connections.sql)
- [src/be/script-connections.ts](src/be/script-connections.ts)
- [src/be/script-credential-broker.ts](src/be/script-credential-broker.ts)
- [src/be/scripts/db.ts](src/be/scripts/db.ts)
- [src/be/scripts/typecheck.ts](src/be/scripts/typecheck.ts)
- [src/http/mcp-bridge.ts](src/http/mcp-bridge.ts)
- [src/http/scripts.ts](src/http/scripts.ts)
- [src/script-workflows/workflow-ctx.ts](src/script-workflows/workflow-ctx.ts)
- [src/scripts-runtime/api-client.ts](src/scripts-runtime/api-client.ts)
- [src/scripts-runtime/api-types.ts](src/scripts-runtime/api-types.ts)
- [src/scripts-runtime/ctx.ts](src/scripts-runtime/ctx.ts)
- [src/scripts-runtime/eval-harness.ts](src/scripts-runtime/eval-harness.ts)
- [src/scripts-runtime/executors/types.ts](src/scripts-runtime/executors/types.ts)
- [src/scripts-runtime/loader.ts](src/scripts-runtime/loader.ts)
- [src/scripts-runtime/sdk-allowlist.ts](src/scripts-runtime/sdk-allowlist.ts)
- [src/scripts-runtime/types/stdlib.d.ts](src/scripts-runtime/types/stdlib.d.ts)
- [src/scripts-runtime/types/swarm-sdk.d.ts](src/scripts-runtime/types/swarm-sdk.d.ts)
- [src/tests/audit-updated-by.test.ts](src/tests/audit-updated-by.test.ts)
- [src/tests/audit-user.test.ts](src/tests/audit-user.test.ts)
- [src/tests/sdk-allowlist.test.ts](src/tests/sdk-allowlist.test.ts)
- [src/tests/workflow-ctx.test.ts](src/tests/workflow-ctx.test.ts)
- [src/tools/script-common.ts](src/tools/script-common.ts)

</details>



The Scripts Runtime provides a sandboxed, type-safe execution environment for TypeScript scripts within the agent-swarm ecosystem. It allows agents and workflows to execute complex logic, interact with the swarm via a specialized SDK, and securely access external APIs through a managed credential broker.

## Overview and Execution Flow

The runtime is built around a native executor that leverages Bun's fast startup and TypeScript support. Scripts are executed as standalone processes with strictly controlled resources and a restricted set of allowed imports.

### Execution Lifecycle
1.  **Request**: A script run is initiated via the `scripts_run` HTTP endpoint [src/http/scripts.ts:101-117]() or the `script-run` MCP tool.
2.  **Validation**: The runtime validates allowed imports [src/scripts-runtime/loader.ts:70-81]() and prepares the resource policy (CPU, memory, wall-clock time) [src/scripts-runtime/loader.ts:83-87]().
3.  **Credential Resolution**: The `ScriptCredentialBroker` resolves any required API keys or secrets for the script [src/be/script-credential-broker.ts]().
4.  **Harness Boot**: The `eval-harness.ts` is launched. It sets up the `SwarmConfig`, patches `fetch` for secret scrubbing, and imports the user's script [src/scripts-runtime/eval-harness.ts:80-134]().
5.  **Execution**: The script's `default` export is executed with `args` and a `ctx` (context) object [src/scripts-runtime/eval-harness.ts:129]().
6.  **Cleanup**: Results are written to a temporary file, and secrets in `stdout`/`stderr` are scrubbed before returning to the caller [src/scripts-runtime/loader.ts:99-104]().

### Runtime Architecture
The following diagram illustrates the transition from a script execution request to the code entities that manage the process.

Title: Script Execution Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User/Agent Request" --> "Run Script"
    end

    subgraph "Code Entity Space"
        "Run Script" --> HTTP_Route["scripts_run (src/http/scripts.ts)"]
        HTTP_Route --> Loader["runScript (src/scripts-runtime/loader.ts)"]
        Loader --> Executor["NativeScriptExecutor (src/scripts-runtime/executors/native.ts)"]
        
        Executor --> Harness["eval-harness.ts (src/scripts-runtime/eval-harness.ts)"]
        Harness --> Ctx["buildCtx (src/scripts-runtime/ctx.ts)"]
        Harness --> UserScript["User Script Default Export"]
        
        Ctx --> SDK["SwarmSdk (src/scripts-runtime/api-client.ts)"]
        SDK --> Bridge["mcp-bridge (src/http/mcp-bridge.ts)"]
    end
```
Sources: [src/http/scripts.ts:101-117](), [src/scripts-runtime/loader.ts:57-105](), [src/scripts-runtime/eval-harness.ts:80-134](), [src/scripts-runtime/ctx.ts:1-10]().

---

## Sandboxed Environment

The runtime enforces several layers of security to ensure scripts cannot compromise the host system.

### Resource Limits
Every script execution is governed by a `ScriptResourcePolicy`. Default limits include:
*   **Memory**: 512 MB [src/scripts-runtime/executors/types.ts:80]().
*   **CPU Time**: 60 seconds [src/scripts-runtime/executors/types.ts:81]().
*   **Wall Clock**: 30 seconds [src/scripts-runtime/executors/types.ts:82]().
*   **File Size**: 64 MB max file write [src/scripts-runtime/executors/types.ts:85]().

### Import Allowlist
Scripts are prohibited from importing arbitrary Node.js or Bun modules. The `validateScriptImports` function ensures scripts only use allowed built-ins or the provided SDK [src/scripts-runtime/loader.ts:70-81]().

### Secret Scrubbing
The runtime automatically scrubs sensitive information:
*   **Egress Substitution**: `fetch` is patched to replace placeholders with real secrets during transmission [src/scripts-runtime/eval-harness.ts:88-90]().
*   **Output Scrubbing**: `stdout`, `stderr`, and the final `result` object are passed through `scrubSecrets` and `scrubObject` to prevent leaking API keys or internal credentials [src/scripts-runtime/loader.ts:99-104]().

---

## Type-Checking and SDK

To provide a robust developer experience, the system performs ahead-of-time type-checking and exposes a comprehensive SDK.

### The Swarm SDK
The `SwarmSdk` interface provides access to swarm-level primitives like memory, tasks, KV storage, and communication [src/be/scripts/typecheck.ts:53-143]().

| Category | Key Methods |
| :--- | :--- |
| **Memory** | `memory_search`, `memory_get`, `memory_edit`, `inject_learning` |
| **Tasks** | `task_list`, `task_send`, `task_action`, `task_storeProgress` |
| **KV Storage** | `kv_get`, `kv_set`, `kv_incr`, `kv_list` |
| **Messaging** | `slack_post`, `slack_read`, `message_post`, `message_read` |
| **Workflows** | `workflow_trigger`, `workflow_listRuns`, `workflow_get` |

Sources: [src/be/scripts/typecheck.ts:53-143](), [src/scripts-runtime/sdk-allowlist.ts:1-143]().

### Type-Checking Mechanism
When a script is upserted via the API, the system invokes the TypeScript compiler to validate the source against `SCRIPT_SDK_TYPES` [src/be/scripts/typecheck.ts:29-143](). This ensures that scripts are valid before they are ever stored in the database.

Title: Type-Checking and Signature Extraction
```mermaid
graph LR
    subgraph "Code Entity Space"
        Source["Script Source Text"] --> TCheck["typecheckScript (src/be/scripts/typecheck.ts)"]
        TCheck --> TS["TypeScript Compiler API"]
        TS --> Diagnostics["ScriptDiagnostic (src/be/scripts/typecheck.ts)"]
        
        Source --> Extract["extractScriptSignature (src/scripts-runtime/extract-signature.ts)"]
        Extract --> Signature["signatureJson (DB Column)"]
    end
```
Sources: [src/be/scripts/typecheck.ts:1-28](), [src/http/scripts.ts:24-30](), [src/be/scripts/db.ts:110-191]().

---

## Credential Broker and API Connections

Scripts often need to interact with external services (e.g., GitHub, Linear, or custom APIs). The runtime manages this via **Credential Bindings** and **API Connections**.

### Credential Broker
The `ScriptCredentialBroker` maps an agent's required credentials to the script's execution context [src/be/script-credential-broker.ts](). This allows scripts to use `fetch` to external URLs while the runtime handles the injection of `Authorization` headers or API keys.

### Script Connections
`ScriptApiConnection` records define specific external endpoints that a script is allowed to call [src/be/script-connections.ts](). These connections include:
*   **Auth Mode**: Bearer token, API Key, or None [src/types.ts]().
*   **Redaction**: Secrets are stored encrypted in the database and only decrypted at runtime [src/be/scripts/db.ts:12-14]().

### The `Redacted<T>` Type
Secrets are exposed to scripts as `Redacted<T>` objects [src/be/scripts/typecheck.ts:34-45](). Scripts cannot view the raw value of a secret directly; they must pass the redacted object to SDK methods or use the `Redacted.value()` helper within the execution harness [src/scripts-runtime/types/stdlib.d.ts:2-11]().

Sources: [src/be/script-credential-broker.ts](), [src/be/script-connections.ts](), [src/be/scripts/typecheck.ts:34-45](), [src/scripts-runtime/types/stdlib.d.ts:2-11]().

---

## Script Workflows

The `WorkflowCtx` provides a durable execution environment for scripts that function as workflow orchestrators [src/script-workflows/workflow-ctx.ts]().

### Durable Steps
The `durableStep` function ensures that if a script workflow is interrupted and resumed, completed steps are replayed from a journal rather than re-executed [src/script-workflows/workflow-ctx.ts:137-157]().

### Step Types
*   **`rawLlm`**: Directly invokes an LLM with a prompt and schema [src/script-workflows/workflow-ctx.ts:173-179]().
*   **`agentTask`**: Creates and waits for an agent task [src/script-workflows/workflow-ctx.ts:180-186]().
*   **`swarmScript`**: Executes another script as a child process [src/script-workflows/workflow-ctx.ts:187-201]().

Sources: [src/script-workflows/workflow-ctx.ts:48-59](), [src/script-workflows/workflow-ctx.ts:137-157]().

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check-db-boundary.sh](scripts/check-db-boundary.sh)
- [src/be/migrations/066_scripts_args_json_schema.sql](src/be/migrations/066_scripts_args_json_schema.sql)
- [src/be/scripts/boot-reembed.ts](src/be/scripts/boot-reembed.ts)
- [src/be/scripts/embeddings.ts](src/be/scripts/embeddings.ts)
- [src/be/scripts/extract-schema.ts](src/be/scripts/extract-schema.ts)
- [src/be/seed-skills/index.ts](src/be/seed-skills/index.ts)
- [src/be/seed/index.ts](src/be/seed/index.ts)
- [src/be/seed/registry.ts](src/be/seed/registry.ts)
- [src/be/seed/runner.ts](src/be/seed/runner.ts)
- [src/be/seed/types.ts](src/be/seed/types.ts)
- [src/be/skill-sync.ts](src/be/skill-sync.ts)
- [src/http/skills.ts](src/http/skills.ts)
- [src/providers/codex-skill-resolver.ts](src/providers/codex-skill-resolver.ts)
- [src/scripts-runtime/extract-args-schema.ts](src/scripts-runtime/extract-args-schema.ts)
- [src/scripts-runtime/import-allowlist.ts](src/scripts-runtime/import-allowlist.ts)
- [src/tests/provider-command-format.test.ts](src/tests/provider-command-format.test.ts)
- [src/tests/runner-skills-refresh.test.ts](src/tests/runner-skills-refresh.test.ts)
- [src/tests/scripts-boot-reembed.test.ts](src/tests/scripts-boot-reembed.test.ts)
- [src/tests/scripts-embeddings.test.ts](src/tests/scripts-embeddings.test.ts)
- [src/tests/seed.test.ts](src/tests/seed.test.ts)
- [src/tests/skill-fs-writer.test.ts](src/tests/skill-fs-writer.test.ts)
- [src/tests/skill-parser.test.ts](src/tests/skill-parser.test.ts)
- [src/tests/skill-sync.test.ts](src/tests/skill-sync.test.ts)
- [src/tests/skills-signature.test.ts](src/tests/skills-signature.test.ts)
- [src/tests/system-default-skills.test.ts](src/tests/system-default-skills.test.ts)
- [src/utils/skill-fs-writer.ts](src/utils/skill-fs-writer.ts)
- [src/utils/skills-refresh.ts](src/utils/skills-refresh.ts)
- [templates/skills/TASTE-SKILL-LICENSE](templates/skills/TASTE-SKILL-LICENSE)
- [templates/skills/pages/config.json](templates/skills/pages/config.json)
- [templates/skills/pages/content.md](templates/skills/pages/content.md)
- [templates/skills/taste-minimalist-skill/config.json](templates/skills/taste-minimalist-skill/config.json)
- [templates/skills/taste-minimalist-skill/content.md](templates/skills/taste-minimalist-skill/content.md)
- [thoughts/taras/plans/2026-05-25-hot-reload-skills.md](thoughts/taras/plans/2026-05-25-hot-reload-skills.md)

</details>



The Skills System provides a mechanism for extending agent capabilities through modular, discoverable, and hot-reloadable "skills." These skills are synchronized across multiple LLM harnesses (Claude Code, Pi, Codex, OpenCode) and are backed by a persistent database and embedding-based search pipeline.

## Overview and Purpose

A "Skill" in `agent-swarm` is typically defined by a `SKILL.md` file (for simple skills) or a directory structure containing multiple files (for complex skills). The system ensures that when a skill is assigned to an agent, it is materialized on the agent's local filesystem in a format recognized by the specific LLM harness being used [src/be/skill-sync.ts:1-10]().

### Key Capabilities
*   **Multi-Harness Support**: Automatically formats and writes skills to `~/.claude`, `~/.pi`, `~/.codex`, and other harness-specific directories [src/utils/skill-fs-writer.ts]().
*   **Hot-Reloading**: Workers perform a signature-based check before each task. If the agent's skill set has changed, the worker synchronizes the filesystem and updates its system prompt without requiring a restart [src/utils/skills-refresh.ts:1-9]().
*   **Complex Skills**: Supports DB-backed skills containing multiple files, allowing agents to carry entire toolkits or reference docs [src/be/skill-sync.ts:24-28]().
*   **Semantic Search**: Skills and scripts are embedded using OpenAI (or compatible providers) to allow for intent-based discovery [src/be/scripts/embeddings.ts:201-206]().

---

## Skill Data Flow and Synchronization

The synchronization process moves skill data from the central SQLite database to the agent's local environment.

### 1. Signature Computation
To minimize overhead, the system uses a "cheap" signature probe. The `computeAgentSkillsSignature` function generates a SHA-256 hash based on mutation-tracking fields like `version`, `isEnabled`, `isActive`, and `lastUpdatedAt` [src/be/skill-sync.ts:72-89]().

### 2. Worker-Side Refresh
Before executing a task, the worker calls `refreshSkillsIfChanged`. This function compares the local cached hash with the server's signature. If they differ, it fetches the full skill list and invokes the `skill-fs-writer` [src/utils/skills-refresh.ts:39-66]().

### 3. Filesystem Materialization
The `writeSkillsToFilesystem` function handles the actual I/O. It targets specific paths based on the `SkillHarnessTarget` [src/be/skill-sync.ts:33-37]().

| Harness | Path Pattern |
| :--- | :--- |
| **Claude** | `~/.claude/skills/<name>/SKILL.md` |
| **Pi** | `~/.pi/agent/skills/<name>/SKILL.md` |
| **Codex** | `~/.codex/skills/<name>/SKILL.md` |
| **OpenCode** | `~/.opencode/skills/<name>/SKILL.md` |
| **Agents** | `~/.agents/skills/<name>/SKILL.md` |

**Sources:** [src/be/skill-sync.ts:33-58](), [src/utils/skills-refresh.ts:113-181](), [src/tests/skill-sync.test.ts:85-147]()

---

## Technical Architecture

The following diagram illustrates how natural language skill definitions are transformed into code entities and filesystem artifacts.

### Skill Lifecycle: From DB to Filesystem
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User/Developer"] -- "Defines SKILL.md" --> DB_Entry["Skill Content"]
    end

    subgraph "Code Entity Space"
        DB_Entry --> getAgentSkills["getAgentSkills(agentId)"]
        getAgentSkills --> computeSig["computeAgentSkillsSignature()"]
        computeSig --> refresh["refreshSkillsIfChanged()"]
        
        refresh --> fetchList["GET /api/agents/:id/skills"]
        fetchList --> fsWriter["writeSkillsToFilesystem()"]
    end

    subgraph "Filesystem Space"
        fsWriter --> ClaudeDir["~/.claude/skills/"]
        fsWriter --> PiDir["~/.pi/agent/skills/"]
        fsWriter --> CodexDir["~/.codex/skills/"]
    end

    style refresh stroke-width:2px
    style fsWriter stroke-width:2px
```
**Sources:** [src/be/skill-sync.ts:33-58](), [src/utils/skills-refresh.ts:39-100](), [src/be/db.ts:19-20]()

---

## Skill Search and Embedding Pipeline

Skills and scripts are indexed semantically to allow agents to find the right tool for a given intent.

### Implementation Details
*   **Embedding Generation**: The `embedScript` function takes the description, intent, and signature of a script, scrubs secrets, and generates a vector using the configured `EmbeddingProvider` [src/be/scripts/embeddings.ts:79-105]().
*   **Hybrid Search**: `searchScripts` combines cosine similarity (70% weight) with name-match bonuses (30% weight) to provide accurate results even with short queries [src/be/scripts/embeddings.ts:201-227]().
*   **Boot Re-embedding**: On system startup, `runBootReembedScripts` checks for scripts missing embeddings or those with legacy dimensions (e.g., 1536d vs 512d) and updates them [src/be/scripts/boot-reembed.ts:44-67]().

### Script Embedding Search Logic
```mermaid
graph LR
    Query["Natural Language Query"] --> Provider["EmbeddingProvider.embed()"]
    Provider --> Vector["Query Vector"]
    
    subgraph "Code Entity: searchScripts()"
        Vector --> Similarity["cosineSimilarity()"]
        Similarity --> Ranker["Hybrid Ranker (0.7 * Semantic + 0.3 * NameBonus)"]
        DB_Embeds["script_embeddings table"] --> Similarity
    end
    
    Ranker --> Results["ScriptSearchResult[]"]
```
**Sources:** [src/be/scripts/embeddings.ts:201-227](), [src/be/scripts/boot-reembed.ts:44-67](), [src/tests/scripts-embeddings.test.ts:204-220]()

---

## Skill Types and Formats

| Type | Description | Handling |
| :--- | :--- | :--- |
| **Simple** | Single `SKILL.md` file stored in the `content` column. | Written directly to the harness directory [src/be/skill-sync.ts:41-44](). |
| **Complex** | Directory-based skills with multiple bundled files (assets, references). | Files fetched via `GET /api/skills/:id/files` and written recursively [src/utils/skills-refresh.ts:127-168](). |
| **System Default** | Seeded skills (e.g., `swarm-scripts`, `pages`) available to all agents. | Re-seeded on boot; cannot be edited via UI [src/http/skills.ts:24-25](), [src/tests/system-default-skills.test.ts:35-58](). |

### Complex Skill Synchronization
For complex skills, the worker performs N+1 fetches to retrieve the manifest and then each non-binary file content [src/utils/skills-refresh.ts:138-163](). Binary files are currently skipped or handled as placeholders [src/be/skill-sync.ts:52]().

**Sources:** [src/be/skill-sync.ts:41-55](), [src/utils/skills-refresh.ts:122-179](), [src/http/skills.ts:84-130]()

---

## HTTP API Integration

The `src/http/skills.ts` file defines the REST interface for skill management.

*   **`GET /api/agents/:id/skills/signature`**: Returns the current hash for an agent's skill set [src/http/skills.ts:20]().
*   **`GET /api/skills`**: Lists available skills (slim or full fields) [src/http/skills.ts:47-64]().
*   **`POST /api/skills/:id/install`**: Associates a skill with an agent [src/http/skills.ts:215-230]().
*   **`PUT /api/skills/:id/files/:path`**: Upserts a specific file within a complex skill [src/http/skills.ts:132-147]().

**Sources:** [src/http/skills.ts:1-230](), [src/be/skill-sync.ts:7-10]()

---

# Page: Seed Scripts and Templates

# Seed Scripts and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/seed-scripts/catalog/catalog-report.ts](src/be/seed-scripts/catalog/catalog-report.ts)
- [src/be/seed-scripts/catalog/compound-insights.ts](src/be/seed-scripts/catalog/compound-insights.ts)
- [src/be/seed-scripts/catalog/memory-eval.ts](src/be/seed-scripts/catalog/memory-eval.ts)
- [src/be/seed-scripts/catalog/ops-catalog-audit.ts](src/be/seed-scripts/catalog/ops-catalog-audit.ts)
- [src/be/seed-scripts/catalog/schedule-health.ts](src/be/seed-scripts/catalog/schedule-health.ts)
- [src/be/seed-scripts/catalog/task-failure-audit.ts](src/be/seed-scripts/catalog/task-failure-audit.ts)
- [src/be/seed-scripts/index.ts](src/be/seed-scripts/index.ts)
- [src/tests/seed-scripts.test.ts](src/tests/seed-scripts.test.ts)
- [templates/community/code-health-reports/run.sh](templates/community/code-health-reports/run.sh)
- [templates/community/dora-metrics/run.sh](templates/community/dora-metrics/run.sh)
- [templates/official/coder/start-up.sh](templates/official/coder/start-up.sh)
- [templates/official/content-reviewer/start-up.sh](templates/official/content-reviewer/start-up.sh)
- [templates/official/content-strategist/start-up.sh](templates/official/content-strategist/start-up.sh)
- [templates/official/content-writer/start-up.sh](templates/official/content-writer/start-up.sh)
- [templates/official/discoverability-optimizer/start-up.sh](templates/official/discoverability-optimizer/start-up.sh)
- [templates/official/ux-principles/CLAUDE.md](templates/official/ux-principles/CLAUDE.md)
- [templates/official/ux-principles/IDENTITY.md](templates/official/ux-principles/IDENTITY.md)
- [templates/official/ux-principles/SOUL.md](templates/official/ux-principles/SOUL.md)
- [templates/official/ux-principles/TOOLS.md](templates/official/ux-principles/TOOLS.md)
- [templates/official/ux-principles/config.json](templates/official/ux-principles/config.json)
- [templates/official/ux-principles/start-up.sh](templates/official/ux-principles/start-up.sh)
- [templates/schedules/daily-blocker-digest/content.md](templates/schedules/daily-blocker-digest/content.md)
- [templates/skills/swarm-scripts/SKILL.md](templates/skills/swarm-scripts/SKILL.md)
- [templates/skills/swarm-scripts/content.md](templates/skills/swarm-scripts/content.md)

</details>



The `agent-swarm` platform includes a robust system for seeding the environment with high-utility global scripts and agent templates. This ensures that new installations are immediately functional with common operational tools and standardized agent personas.

## Seed Scripts Catalog

The seed scripts catalog contains 18 unique, well-described TypeScript scripts that are automatically loaded into the `global` scope of the database upon system initialization [src/tests/seed-scripts.test.ts:56-57](). These scripts power core agent capabilities such as complex data extraction, system auditing, and memory management.

### Seeding Mechanism
The `scriptsSeeder` implements the `Seeder` interface [src/be/seed-scripts/index.ts:24](). It mirrors the standard script upsert pipeline, performing the following steps for each catalog entry:
1. **Validation**: Checks imports against the allowlist [src/be/seed-scripts/index.ts:19]().
2. **Typechecking**: Validates the script source using the internal typechecker [src/be/seed-scripts/index.ts:23]().
3. **Extraction**: Extracts the JSDoc signature and Zod-based `argsSchema` [src/be/seed-scripts/index.ts:18-22]().
4. **Idempotent Upsert**: Updates the script if the catalog source changes, but skips scripts that have been modified by a user to prevent clobbering [src/be/seed-scripts/index.ts:9-10]().

### Key Seed Scripts

| Script Name | Purpose | Implementation Detail |
|:---|:---|:---|
| `compound-insights` | Comprehensive swarm analytics | Uses complex SQL via `db_query` to aggregate tool usage, costs, and agent performance [src/be/seed-scripts/catalog/compound-insights.ts:4-34](). |
| `ops-catalog-audit` | Audit of operational resources | Scans system catalogs to ensure consistency across services and agents [src/be/seed-scripts.test.ts:13-15](). |
| `memory-eval` | Evaluation of memory quality | Analyzes the semantic relevance and retrieval performance of stored memories [src/be/seed-scripts/index.ts:36](). |
| `schedule-health` | Monitoring recurring tasks | Identifies drifting or failing schedules within the swarm [src/be/seed-scripts/index.ts:38](). |
| `boot-triage` | Initial system health check | Runs at startup to identify misconfigured agents or missing credentials [src/be/seed-scripts/index.ts:25](). |

### Data Flow: Seed Script Registration

The following diagram illustrates how a catalog script moves from the filesystem into the global script registry.

**Seed Script Ingestion Flow**
```mermaid
graph TD
    subgraph "Filesystem (src/be/seed-scripts/catalog/)"
        A[".ts Source File"]
        B[".inline.ts Bundle"]
    end

    subgraph "Seeder Engine (src/be/seed-scripts/index.ts)"
        C["scriptsSeeder.items()"]
        D["computeContentHash()"]
        E["extractScriptSignature()"]
    end

    subgraph "Database (src/be/db.ts)"
        F["scripts table (scope='global')"]
    end

    A --> B
    B -- "Import as text" --> C
    C --> D
    C --> E
    D --> F
    E --> F
```
**Sources:** [src/be/seed-scripts/index.ts:5-15](), [src/be/seed-scripts/index.ts:18-23](), [src/be/db.ts:20-20]().

## Template Registry

Templates provide pre-configured environments for specific agent roles, including their persona (`SOUL.md`), expertise (`IDENTITY.md`), and environment-specific setup scripts (`start-up.sh`).

### Official Templates
Official templates are located in `templates/official/` and define standard roles like `coder`, `content-writer`, and `ux-principles`.

*   **`ux-principles`**: A sophisticated template that includes a custom `Analysis Pipeline` in its `CLAUDE.md` [templates/official/ux-principles/CLAUDE.md:33-80](). It uses a `start-up.sh` script to pre-install specialized analysis tools like `react-scanner` and `dependency-cruiser` [templates/official/ux-principles/start-up.sh:4-15]().
*   **Common Setup**: Most official templates share a common `start-up.sh` pattern that fixes `npm` permissions and configures the `AgentMail` MCP server if an API key is present [templates/official/coder/start-up.sh:4-16]().

### Community Templates
Community templates (found in `templates/community/`) focus on recurring operational reports.
*   **`dora-metrics`**: A template for generating DORA (Deployment Frequency, Lead Time for Changes, etc.) reports. It includes a `run.sh` that clones repositories, extracts git metadata, and executes a Node.js reporting script [templates/community/dora-metrics/run.sh:59-113]().
*   **`code-health-reports`**: Uses `Code Maat` and `Lizard` to generate hotspots and coupling analysis. Its `run.sh` handles the installation of the Java-based `code-maat.jar` at runtime [templates/community/code-health-reports/run.sh:75-80]().

## Specialized Operational Scripts

### Compound Insights (`compound-insights.ts`)
This script is the primary analytics engine for the swarm. It processes raw database rows into structured insights.
*   **SQL Aggregation**: It uses `db_query` to fetch positional rows and converts them to objects using `rowsToObjects` [src/be/seed-scripts/catalog/compound-insights.ts:49-55]().
*   **Similarity Logic**: Implements `cosineSimilarity` and `decodeFloat32Blob` to analyze semantic overlaps in agent memories [src/be/seed-scripts/catalog/compound-insights.ts:96-126]().
*   **Metric Calculation**: Computes success rates, P50/P95 durations, and clusters failure reasons, excluding bookkeeping statuses like `superseded_workflow_task` [src/be/seed-scripts/catalog/compound-insights.ts:42-184]().

### Swarm SDK Usage in Scripts
Scripts interact with the system via the `ctx.swarm` object. The `swarm-scripts` skill documentation provides a rubric for when to use scripts versus direct tool calls:
*   **Direct Tool Call**: 1-10 SDK calls [templates/skills/swarm-scripts/content.md:9]().
*   **Script**: 10+ items, bulk fan-out, or heavy data transformation [templates/skills/swarm-scripts/content.md:10-11]().

**Script Execution Context**
```mermaid
graph LR
    subgraph "Script Runtime"
        SR["main(args, ctx)"]
    end

    subgraph "Context Object (ctx)"
        SDK["ctx.swarm (SDK)"]
        LOG["ctx.logger"]
    end

    subgraph "System API"
        DBQ["db_query"]
        TP["task_storeProgress"]
    end

    SR --> SDK
    SR --> LOG
    SDK --> DBQ
    SDK --> TP
```
**Sources:** [templates/skills/swarm-scripts/content.md:35-50](), [templates/skills/swarm-scripts/content.md:113-123]().

## Templates UI
The `templates-ui` app (documented via the templates registry) allows users to browse and instantiate these templates. It visualizes the `config.json` and `CLAUDE.md` of each template, enabling one-click deployment of specialized agents.

**Sources:**
- [src/tests/seed-scripts.test.ts:55-125]()
- [src/be/seed-scripts/index.ts:1-65]()
- [src/be/seed-scripts/catalog/compound-insights.ts:1-189]()
- [templates/official/ux-principles/start-up.sh:1-18]()
- [templates/official/ux-principles/CLAUDE.md:1-108]()
- [templates/community/dora-metrics/run.sh:1-122]()
- [templates/community/code-health-reports/run.sh:1-150]()
- [templates/skills/swarm-scripts/content.md:1-129]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/architecture/memory.mdx](docs-site/content/docs/(documentation)/architecture/memory.mdx)
- [src/be/memory/boot-reembed.ts](src/be/memory/boot-reembed.ts)
- [src/be/memory/constants.ts](src/be/memory/constants.ts)
- [src/be/memory/providers/openai-embedding.ts](src/be/memory/providers/openai-embedding.ts)
- [src/be/memory/providers/sqlite-store.ts](src/be/memory/providers/sqlite-store.ts)
- [src/be/memory/reranker.ts](src/be/memory/reranker.ts)
- [src/be/memory/types.ts](src/be/memory/types.ts)
- [src/http/memory.ts](src/http/memory.ts)
- [src/tests/memory-e2e.test.ts](src/tests/memory-e2e.test.ts)
- [src/tests/memory-rater-e2e.test.ts](src/tests/memory-rater-e2e.test.ts)
- [src/tests/memory-reranker.test.ts](src/tests/memory-reranker.test.ts)
- [src/tests/memory-store.test.ts](src/tests/memory-store.test.ts)
- [src/tests/memory.test.ts](src/tests/memory.test.ts)

</details>



The **Memory System** provides persistent, searchable knowledge storage for the agent swarm. It enables agents to accumulate experience across sessions, avoiding repeated mistakes and retaining codebase context. The system uses a multi-stage pipeline involving vector embeddings, hybrid search (keyword + semantic), and a sophisticated reranking engine that considers recency, source quality, and usefulness ratings.

### System Architecture Overview

The memory system is built on swappable provider abstractions to ensure flexibility across different environments and LLM backends.

#### Natural Language to Code Entity Mapping

This diagram illustrates how high-level memory concepts map to the underlying implementation in the `agent-swarm` codebase.

Memory Concept Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I remember fixing this bug'"]
        B["'Search for database utils'"]
        C["'This memory was helpful'"]
    end

    subgraph "Code Entity Space"
        A1["SqliteMemoryStore.store()"]
        B1["SqliteMemoryStore.search()"]
        C1["applyRating()"]
        
        D1[("agent_memory table")]
        E1[("memory_fts table")]
        F1[("memory_rating table")]
    end

    A --> A1
    B --> B1
    C --> C1
    
    A1 --> D1
    B1 --> E1
    C1 --> F1
```
**Sources:** [src/be/memory/providers/sqlite-store.ts:154-162](), [src/be/memory/raters/store.ts:11-16](), [src/http/memory.ts:26-48]()

### Core Components

The system is divided into two primary functional areas, detailed in the child pages:

#### 1. [Memory Storage and Embedding](#12.1)
Responsible for the persistence layer and the mathematical representation of text.
*   **Storage**: Uses `SqliteMemoryStore` [src/be/memory/providers/sqlite-store.ts:154-154]() backed by the `agent_memory` table. It utilizes `sqlite-vec` for vector operations [src/be/memory/providers/sqlite-store.ts:1-1]().
*   **Embedding**: The `OpenAIEmbeddingProvider` [src/be/memory/providers/openai-embedding.ts:11-11]() converts text into 512-dimensional vectors (defaulting to `text-embedding-3-small`).
*   **Maintenance**: Includes `runBootReembed` [src/be/memory/boot-reembed.ts:17-17]() to fix dimension mismatches during startup.

For details, see [Memory Storage and Embedding](#12.1).

#### 2. [Memory Retrieval and Rating](#12.2)
Handles the surfacing of relevant knowledge and the feedback loop for quality.
*   **Retrieval**: Supports hybrid search (Vector + Full-Text Search) via `isHybridSearchEnabled` [src/be/memory/constants.ts:63-66]().
*   **Reranking**: The `rerank` function [src/be/memory/reranker.ts:94-94]() calculates a `compositeScore` based on raw similarity, source quality, and recency.
*   **Rating**: Uses a Beta-Binomial usefulness posterior [src/be/memory/reranker.ts:65-70]() to promote memories that agents mark as helpful.

For details, see [Memory Retrieval and Rating](#12.2).

### Memory Lifecycle and Reranking

The system differentiates between various types of knowledge, applying different Time-To-Live (TTL) and quality weights to each.

| Source | Default TTL | Quality Weight | Rationale |
| :--- | :--- | :--- | :--- |
| `manual` | Permanent | 1.5 | Explicitly stored, high-value knowledge. |
| `file_index` | 30 Days | 1.0 | Context from agent workspace files. |
| `task_completion` | 7 Days | 0.7 | Ephemeral output from completed tasks. |
| `session_summary` | 3 Days | 0.5 | High-level summaries of agent interactions. |

**Sources:** [src/be/memory/constants.ts:11-16](), [src/be/memory/constants.ts:47-52]()

### Data Flow: From Task to Retrieval

The following diagram shows the execution flow when an agent interacts with the memory system during a task.

Memory Retrieval Flow
```mermaid
sequenceDiagram
    participant A as Agent Runner
    participant S as SqliteMemoryStore
    participant E as OpenAIEmbeddingProvider
    participant R as Reranker

    A->>E: embed(taskDescription)
    E-->>A: Float32Array (Vector)
    A->>S: search(vector, agentId, options)
    S->>S: KNN Search (sqlite-vec)
    S->>S: FTS5 Match (memory_fts)
    S-->>A: MemoryCandidate[]
    A->>R: rerank(candidates)
    R->>R: apply recencyDecay()
    R->>R: apply accessBoost()
    R->>R: apply usefulness()
    R-->>A: Sorted Top-K Memories
```
**Sources:** [src/be/memory/providers/sqlite-store.ts:23-23](), [src/be/memory/reranker.ts:94-110](), [docs-site/content/docs/(documentation)/architecture/memory.mdx:56-63]()

### Key Constants and Configuration

The memory system behavior is heavily influenced by environment variables defined in `src/be/memory/constants.ts`:

*   `MEMORY_MIN_SIMILARITY`: Minimum cosine similarity floor (default `0.1`) [src/be/memory/constants.ts:55-55]().
*   `MEMORY_CANDIDATE_MULTIPLIER`: Number of candidates to fetch before reranking (default `3x`) [src/be/memory/constants.ts:60-60]().
*   `EMBEDDING_DIMENSIONS`: Dimensions for the vector space (default `512`) [src/be/memory/constants.ts:69-69]().
*   `MEMORY_HYBRID_SEARCH`: Toggle for combining FTS and Vector search [src/be/memory/constants.ts:63-66]().

**Sources:** [src/be/memory/constants.ts:1-75]()

---

# Page: Memory Storage and Embedding

# Memory Storage and Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/embedding.ts](src/be/embedding.ts)
- [src/be/memory/access.ts](src/be/memory/access.ts)
- [src/be/memory/boot-reembed.ts](src/be/memory/boot-reembed.ts)
- [src/be/memory/constants.ts](src/be/memory/constants.ts)
- [src/be/memory/providers/openai-embedding.ts](src/be/memory/providers/openai-embedding.ts)
- [src/be/memory/providers/sqlite-store.ts](src/be/memory/providers/sqlite-store.ts)
- [src/be/memory/reranker.ts](src/be/memory/reranker.ts)
- [src/be/memory/types.ts](src/be/memory/types.ts)
- [src/http/memory.ts](src/http/memory.ts)
- [src/tests/memory-e2e.test.ts](src/tests/memory-e2e.test.ts)
- [src/tests/memory-get-tool.test.ts](src/tests/memory-get-tool.test.ts)
- [src/tests/memory-http-recall-gating.test.ts](src/tests/memory-http-recall-gating.test.ts)
- [src/tests/memory-rater-e2e.test.ts](src/tests/memory-rater-e2e.test.ts)
- [src/tests/memory-reranker.test.ts](src/tests/memory-reranker.test.ts)
- [src/tests/memory-store.test.ts](src/tests/memory-store.test.ts)
- [src/tests/memory.test.ts](src/tests/memory.test.ts)
- [src/tools/memory-get.ts](src/tools/memory-get.ts)
- [src/tools/memory-search.ts](src/tools/memory-search.ts)

</details>



Persistent memory in `agent-swarm` provides agents with long-term storage and semantic retrieval capabilities. The system utilizes a hybrid approach combining vector similarity (via `sqlite-vec`), keyword search (FTS5), and a multi-factor reranking pipeline to surface relevant knowledge.

## High-Level Architecture

The memory system is built around the `MemoryStore` interface, which abstracts the underlying persistence and search logic. The default implementation, `SqliteMemoryStore`, leverages SQLite for both relational metadata and vector operations.

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language queries and content are transformed into code entities and stored within the system.

**Embedding and Storage Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User/Agent Text Content"]
        Query["Natural Language Search Query"]
    end

    subgraph "Code Entity Space"
        EP["OpenAIEmbeddingProvider"]
        SMS["SqliteMemoryStore"]
        DB[("agent_memory table")]
        VEC[("memory_vec virtual table")]
        FTS[("memory_fts virtual table")]
    end

    Input -->|chunkContent| EP
    EP -->|embed()| SMS
    SMS -->|store()| DB
    SMS -->|syncVecRow()| VEC
    SMS -->|syncFtsRow()| FTS
    
    Query -->|embed()| EP
    EP -->|search()| SMS
    SMS -->|cosine_similarity| VEC
    SMS -->|MATCH| FTS
```
Sources: [src/be/memory/providers/sqlite-store.ts:154-162](), [src/be/memory/providers/openai-embedding.ts:41-70](), [src/http/memory.ts:26-48]()

## Memory Storage (SqliteMemoryStore)

The `SqliteMemoryStore` manages the `agent_memory` table and two specialized virtual tables for search.

### Data Model and Tables
1.  **`agent_memory`**: The primary relational table storing metadata, content, and the binary embedding blob [src/be/memory/providers/sqlite-store.ts:29-54]().
2.  **`memory_vec`**: A `sqlite-vec` virtual table used for high-performance cosine similarity searches [src/be/memory/providers/sqlite-store.ts:246-253]().
3.  **`memory_fts`**: An FTS5 virtual table using the `porter unicode61` tokenizer for keyword-based retrieval [src/be/memory/providers/sqlite-store.ts:168-175]().

### Access Control
Memory access is governed by the `scope` field and the `canReadMemory` utility [src/be/memory/access.ts:3-5]():
*   **`agent`**: Only accessible by the creating `agentId`.
*   **`swarm`**: Accessible by all agents in the swarm.

This is enforced at the tool level in `memory-get` [src/tools/memory-get.ts:53-62]() and `memory-search` [src/tools/memory-search.ts:87-93]().

## Embedding Pipeline

The `EmbeddingProvider` interface [src/be/memory/types.ts:7-12]() allows for swappable embedding models. The default `OpenAIEmbeddingProvider` targets the `text-embedding-3-small` model with a default of 512 dimensions [src/be/memory/providers/openai-embedding.ts:22-24]().

### Data Flow
1.  **Ingestion**: Content is received via the `/api/memory/index` endpoint [src/http/memory.ts:26-48]().
2.  **Chunking**: Large content is split into smaller segments using `chunkContent` [src/http/memory.ts:3]().
3.  **Vectorization**: The `embed` function cleans the text (removing newlines) and calls the OpenAI API [src/be/memory/providers/openai-embedding.ts:46-55]().
4.  **Persistence**: The resulting `Float32Array` is serialized into a `Buffer` and stored in the database [src/be/memory/providers/sqlite-store.ts:228-244]().

## Retrieval and Reranking

Retrieval uses a "Candidate + Rerank" pattern. The system fetches a larger set of candidates (controlled by `CANDIDATE_SET_MULTIPLIER`) and then applies a sophisticated scoring function [src/be/memory/constants.ts:60]().

### Scoring Factors
The final `compositeScore` is calculated in `reranker.ts` [src/be/memory/reranker.ts:94-110]():

| Factor | Description | Implementation |
| :--- | :--- | :--- |
| **Similarity** | Raw cosine similarity from the vector index. | [src/be/memory/providers/sqlite-store.ts:82-92]() |
| **Recency Decay** | Exponential decay based on memory age and source. | [src/be/memory/reranker.ts:19-25]() |
| **Access Boost** | Multiplier for frequently or recently accessed items. | [src/be/memory/reranker.ts:31-38]() |
| **Source Quality** | Weighting based on source (e.g., `manual` > `session_summary`). | [src/be/memory/reranker.ts:44-46]() |
| **Usefulness** | Beta-Binomial posterior based on agent feedback (`memory_rate`). | [src/be/memory/reranker.ts:65-70]() |

**Retrieval Data Flow**
```mermaid
sequenceDiagram
    participant A as Agent (MCP Tool)
    participant S as MemoryStore
    participant R as Reranker
    participant D as SQLite (Vec/FTS)

    A->>S: search(query, limit)
    S->>D: Vector Search (Cosine)
    D-->>S: Top N Candidates
    alt Hybrid Enabled
        S->>D: FTS5 Search (MATCH)
        D-->>S: Top N Keywords
    end
    S->>R: rerank(candidates)
    R->>R: Apply Recency Decay
    R->>R: Apply Access Boost
    R->>R: Apply Usefulness (Alpha/Beta)
    R-->>S: Sorted Scored Results
    S-->>A: Results with IDs & Hints
```
Sources: [src/tools/memory-search.ts:81-96](), [src/be/memory/providers/sqlite-store.ts:101-118](), [src/be/memory/reranker.ts:76-87]()

## Memory Constants and TTL

Memory persistence is influenced by the source type, with some sources having automatic expiration (Time-To-Live).

| Source | TTL (Days) | Half-Life (Decay) | Quality Multiplier |
| :--- | :--- | :--- | :--- |
| `manual` | None | Infinity | 1.5 |
| `file_index` | 30 | 180 | 1.0 |
| `task_completion` | 7 | 14 | 0.7 |
| `session_summary` | 3 | 7 | 0.5 |

Sources: [src/be/memory/constants.ts:11-52]()

## Administrative Operations

### Boot Re-embedding
The `boot-reembed` mechanism (triggered via `/api/memory/re-embed`) allows the system to update embeddings if the provider or model changes [src/http/memory.ts:103-121](). It iterates through all stored memories, generates new vectors, and updates the `memory_vec` table [src/be/memory/types.ts:31-35]().

### Health Monitoring
The `/api/memory/health` endpoint reports the status of the `sqlite-vec` extension, table initialization, and retrieval modes [src/http/memory.ts:155-165](). It helps diagnose issues where vector search might fall back to recent-only listing due to missing API keys or database corruption [src/be/memory/types.ts:144-166]().

Sources: [src/be/memory/providers/sqlite-store.ts:160-162](), [src/be/memory/types.ts:168-175]()

---

# Page: Memory Retrieval and Rating

# Memory Retrieval and Rating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/be/embedding.ts](src/be/embedding.ts)
- [src/be/memory/access.ts](src/be/memory/access.ts)
- [src/be/memory/raters/implicit-citation.ts](src/be/memory/raters/implicit-citation.ts)
- [src/be/memory/raters/llm-summarizer.ts](src/be/memory/raters/llm-summarizer.ts)
- [src/be/memory/raters/llm.ts](src/be/memory/raters/llm.ts)
- [src/be/memory/raters/retrieval.ts](src/be/memory/raters/retrieval.ts)
- [src/be/memory/raters/run-server-raters.ts](src/be/memory/raters/run-server-raters.ts)
- [src/be/memory/retrieval-store.ts](src/be/memory/retrieval-store.ts)
- [src/be/migrations/097_memory_retrieval_grouping.sql](src/be/migrations/097_memory_retrieval_grouping.sql)
- [src/hooks/hook.ts](src/hooks/hook.ts)
- [src/tests/memory-get-tool.test.ts](src/tests/memory-get-tool.test.ts)
- [src/tests/memory-http-recall-gating.test.ts](src/tests/memory-http-recall-gating.test.ts)
- [src/tests/memory-rater-implicit-citation.test.ts](src/tests/memory-rater-implicit-citation.test.ts)
- [src/tests/memory-rater-llm-summarizer.test.ts](src/tests/memory-rater-llm-summarizer.test.ts)
- [src/tests/memory-rater-llm.test.ts](src/tests/memory-rater-llm.test.ts)
- [src/tests/run-server-raters.test.ts](src/tests/run-server-raters.test.ts)
- [src/tools/memory-get.ts](src/tools/memory-get.ts)
- [src/tools/memory-search.ts](src/tools/memory-search.ts)

</details>



The memory retrieval and rating system provides a closed-loop feedback mechanism for the agent swarm. It enables agents to search for relevant past experiences and allows the system to evaluate the utility of those memories through both implicit signals and LLM-based analysis.

## Retrieval Architecture

Memory retrieval is primarily handled via the `memory-search` and `memory-get` tools. The system employs a hybrid search strategy, combining vector search (using `sqlite-vec`) with full-text search (FTS) and fallback mechanisms [src/tools/memory-search.ts:81-93]().

### Retrieval Bridge
Whenever an agent performs a search within the context of a task (indicated by an `X-Source-Task-ID` header), the system records the event in the `memory_retrieval` table [src/be/memory/raters/retrieval.ts:34-41](). This audit log allows the rating system to later correlate which memories were surfaced with the agent's final output [src/be/memory/raters/retrieval.ts:6-9]().

### Data Flow: Natural Language to Code Entity Space

The following diagram illustrates how a natural language query from an agent translates into database operations and audit logging.

**Memory Retrieval Flow**
```mermaid
sequenceDiagram
    participant A as Agent (Claude CLI)
    participant T as memory-search Tool
    participant EP as EmbeddingProvider
    participant MS as SqliteMemoryStore
    participant RB as RetrievalBridge (recordRetrievals)
    participant DB as SQLite (memory_retrieval)

    A->>T: "How do I fix the auth bug?" (intent: "debugging")
    T->>EP: embed(query) [src/be/memory/index.ts]
    EP-->>T: Float32Array
    T->>MS: search(embedding, agentId, scope) [src/be/memory/providers/sqlite-store.ts]
    MS-->>T: CandidateSet (MemoryRow[])
    T->>T: rerank(candidates) [src/be/memory/reranker.ts]
    
    rect rgb(240, 240, 240)
    Note over T, DB: Retrieval Auditing
    T->>RB: recordRetrievals(taskId, agentId, results) [src/be/memory/raters/retrieval.ts]
    RB->>DB: INSERT INTO memory_retrieval (retrievalId, rank, similarity) [src/be/migrations/097_memory_retrieval_grouping.sql]
    end
    
    T-->>A: List of Memory Summaries + IDs
```
**Sources:** [src/tools/memory-search.ts:81-117](), [src/be/memory/raters/retrieval.ts:34-73](), [src/be/migrations/097_memory_retrieval_grouping.sql:1-11]()

## Rating Mechanisms

The system uses multiple "raters" to update the posterior probability (alpha/beta parameters) of a memory's utility.

### Implicit Citation Rater
The `ImplicitCitationRater` scans the agent's task evidence (logs/progress) for mentions of memory IDs [src/be/memory/raters/implicit-citation.ts](). 
*   **Hit:** If a memory ID is found in the evidence, it receives a positive signal (+1) with a weight of 0.5 [src/tests/memory-rater-implicit-citation.test.ts:28-40]().
*   **Miss:** If a memory was retrieved for a task but never mentioned in the output, it receives a negative signal (-1) with a weight of 0.25 [src/tests/memory-rater-implicit-citation.test.ts:51-62]().

### LLM Rater
The `LlmRater` performs a more nuanced analysis. To save costs, this rating is typically "piggybacked" onto the session summarization call in the `Stop` hook [src/be/memory/raters/llm.ts:6-10]().

*   **Piggybacking:** The LLM is prompted to return both a summary and a JSON array of ratings using the `SummaryWithRatingsSchema` [src/be/memory/raters/llm.ts:52-55]().
*   **Scoring:** The LLM provides a score (0 to 1), which is mapped to a signal (`2 * score - 1`) [src/be/memory/raters/llm.ts:159-162]().
*   **Weight:** Fixed at 0.8 [src/be/memory/raters/llm.ts:34]().

**LLM Rating Implementation Details**
| Component | Role | File Reference |
| :--- | :--- | :--- |
| `LLM_RATER_WEIGHT` | Constant weight of 0.8 for LLM signals | [src/be/memory/raters/llm.ts:34]() |
| `SummaryWithRatingsSchema` | Zod schema for structured LLM output | [src/be/memory/raters/llm.ts:52-55]() |
| `buildRatingsFromLlm` | Maps LLM scores to internal signals and filters hallucinations | [src/be/memory/raters/llm.ts:159-180]() |
| `recordRetrievals` | Writes `memory_retrieval` rows to the DB | [src/be/memory/raters/retrieval.ts:34-73]() |

**Sources:** [src/be/memory/raters/llm.ts:1-180](), [src/be/memory/raters/implicit-citation.ts](), [src/tests/memory-rater-implicit-citation.test.ts:28-62]()

## Retrieval Grouping and Audit
To support advanced analytics like Precision@K, the system groups retrieval events.

*   **`retrievalId`**: A UUID grouping all memories returned by a single `memory-search` or `memory-get` call [src/be/migrations/097_memory_retrieval_grouping.sql:7]().
*   **`rank`**: The integer position of the memory in the search results, preserving the order determined by the `rerank` function [src/be/migrations/097_memory_retrieval_grouping.sql:8]().

## Access Control and Gating

### Memory Authorization
The `canReadMemory` utility enforces that agents can only retrieve memories that are either scoped to the "swarm" or owned by the requesting agent [src/be/memory/access.ts:3-5](). The `memory-get` tool explicitly checks this before returning full content [src/tools/memory-get.ts:53-62]().

### UI Search Gating
To prevent the audit log from being polluted by human users browsing the dashboard, retrieval recording is gated. If a search request lacks a specific `intent` or is identified as coming from the UI, `recordRetrievals` is bypassed [src/tests/memory-http-recall-gating.test.ts:160-173]().

**Authorization and Retrieval Logic**
```mermaid
graph TD
    subgraph "Code Entity Space"
        MG["memory-get Tool (src/tools/memory-get.ts)"]
        CRM["canReadMemory (src/be/memory/access.ts)"]
        SMS["SqliteMemoryStore (src/be/memory/providers/sqlite-store.ts)"]
        RS["RetrievalStore (src/be/memory/retrieval-store.ts)"]
    end

    subgraph "Database Space"
        AM[("agent_memory Table")]
        MR[("memory_retrieval Table")]
    end

    MG -->|1. Peek Memory| SMS
    MG -->|2. Check Auth| CRM
    CRM -->|Query Scope/Owner| AM
    MG -->|3. If Auth & TaskContext| RS
    RS -->|4. Log Retrieval| MR
```
**Sources:** [src/tools/memory-get.ts:38-78](), [src/be/memory/access.ts:3-5](), [src/be/memory/retrieval-store.ts:64-104]()

## Key Functions and Classes

### `RetrievalStore`
Provides read-side query helpers for the `memory_retrieval` audit log.
*   `getRetrievalsForAgent`: Lists memories surfaced for a specific task or session, including a `scheduleId` to allow raters to deduplicate results from recurring cron tasks [src/be/memory/retrieval-store.ts:64-104]().
*   `hasRetrievalForTask`: A spam-guard that verifies if a memory was actually shown to an agent before accepting an `explicit-self` rating [src/be/memory/retrieval-store.ts:111-118]().

### `LlmRater`
Satisfies the `MemoryRater` interface but is designed for asynchronous invocation via the `Stop` hook to optimize LLM usage [src/be/memory/raters/llm.ts:94-109]().

**Sources:** [src/be/memory/retrieval-store.ts:1-118](), [src/be/memory/raters/llm.ts:94-109](), [src/hooks/hook.ts:232-240]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [MCP.md](MCP.md)
- [README.md](README.md)
- [charts/agent-swarm/Chart.yaml](charts/agent-swarm/Chart.yaml)
- [docs-site/content/docs/(documentation)/guides/harness-configuration.mdx](docs-site/content/docs/(documentation)/guides/harness-configuration.mdx)
- [docs-site/content/docs/(documentation)/index.mdx](docs-site/content/docs/(documentation)/index.mdx)
- [docs-site/content/docs/(documentation)/reference/environment-variables.mdx](docs-site/content/docs/(documentation)/reference/environment-variables.mdx)
- [docs-site/content/docs/(documentation)/reference/mcp-tools.mdx](docs-site/content/docs/(documentation)/reference/mcp-tools.mdx)
- [docs-site/content/docs/api-reference/index.mdx](docs-site/content/docs/api-reference/index.mdx)
- [docs-site/content/docs/api-reference/meta.json](docs-site/content/docs/api-reference/meta.json)
- [openapi.json](openapi.json)
- [package.json](package.json)
- [scripts/generate-openapi.ts](scripts/generate-openapi.ts)
- [src/http/index.ts](src/http/index.ts)
- [src/server.ts](src/server.ts)
- [src/tests/tool-annotations.test.ts](src/tests/tool-annotations.test.ts)
- [src/tools/tool-config.ts](src/tools/tool-config.ts)
- [src/tools/workflows/index.ts](src/tools/workflows/index.ts)

</details>



This document provides comprehensive reference documentation for all HTTP endpoints and protocols exposed by the agent-swarm system. The API is organized into three layers: REST endpoints for dashboard and management operations, a specialized polling API for agent runtime operations, and the MCP (Model Context Protocol) interface for tool execution.

For information about the Web Dashboard UI that consumes these APIs, see [Web Dashboard](#9). For details on how agents execute tasks using the MCP tools, see [MCP Server and Tools](#2.4).

---

## Overview of API Layers

The agent-swarm HTTP server (defined in `src/http.ts`) exposes three distinct API surfaces, each optimized for different use cases:

**API Topology**
```mermaid
graph TB
    subgraph "HTTP Server [src/http/index.ts]"
        HealthCheck["/health<br/>Public health endpoint"]
        RestAPI["REST API<br/>/api/*<br/>Dashboard queries"]
        PollingAPI["Polling API<br/>/api/poll, /api/agents<br/>Agent runtime"]
        MCPAPI["MCP Endpoint<br/>/mcp<br/>Tool invocation"]
        GitHubWebhook["/api/github/webhook<br/>GitHub events"]
    end
    
    subgraph "Clients"
        Dashboard["Web Dashboard<br/>ui/ React app"]
        AgentRunner["Agent Runner<br/>src/cli.tsx worker"]
        ClaudeCLI["Claude CLI Process<br/>MCP client"]
        GitHub["GitHub Webhooks"]
    end
    
    Dashboard -->|"GET /api/agents<br/>GET /api/tasks<br/>GET /api/stats"| RestAPI
    AgentRunner -->|"POST /api/agents<br/>GET /api/poll<br/>POST /ping"| PollingAPI
    AgentRunner -->|"POST /api/session-logs<br/>POST /api/session-costs"| RestAPI
    ClaudeCLI -->|"MCP protocol<br/>StreamableHTTPServerTransport"| MCPAPI
    GitHub -->|"POST /api/github/webhook<br/>PR/Issue events"| GitHubWebhook
```

**API Layer Purposes**

| Layer | Purpose | Authentication | Primary Clients |
|-------|---------|----------------|-----------------|
| **REST API** | Dashboard queries, task management, agent administration | Bearer Auth | Web Dashboard, external tools |
| **Polling API** | Agent registration, work assignment, heartbeat tracking | Agent ID header | Agent Runner processes |
| **MCP Protocol** | Tool execution during Claude CLI sessions | Session-based | Claude CLI processes |
| **GitHub Webhook** | Event ingestion from GitHub App | HMAC signature | GitHub platform |

Sources: [src/http/index.ts:32-92](), [openapi.json:1-30]()

---

## Authentication and Headers

### API Key Authentication

The HTTP server supports API key authentication via the `AGENT_SWARM_API_KEY` (preferred) or `API_KEY` environment variables. All endpoints except `/health` and webhooks require authentication.

**Authorization Header Format**
```
Authorization: Bearer <API_KEY>
```

### Standard Request Headers

| Header | Required | Purpose | Used By |
|--------|----------|---------|---------|
| `X-Agent-ID` | Conditional | Identifies the agent making the request | Polling API, session endpoints |
| `MCP-Session-ID` | Conditional | Identifies the MCP protocol session | MCP endpoint |
| `Authorization` | Conditional | Bearer token for API key auth | All endpoints |
| `Content-Type` | POST/PUT | Should be `application/json` | Write operations |

Sources: [docs-site/content/docs/(documentation)/reference/environment-variables.mdx:13-14](), [openapi.json:15-27]()

---

## REST API Endpoints

The system exposes 265 endpoints across 38 categories, documented in the OpenAPI specification.

For details, see [REST API Endpoints](#13.1).

### Core REST Domains
- **Agents**: Registration and profile management.
- **Tasks**: Lifecycle management (create, finish, pause, resume).
- **Workflows**: DAG-based automation control.
- **Memory**: Vector search and retrieval management.
- **Stats**: Real-time metrics and dashboard data.

Sources: [docs-site/content/docs/api-reference/index.mdx:8-53](), [openapi.json:31-279]()

---

## Polling API

The Polling API implements a push-pull model for work assignment. Agents poll the `/api/poll` endpoint to receive work triggers like `task_assigned` or `unread_mentions`.

For details, see [Polling API](#13.2).

**Polling Sequence**
```mermaid
sequenceDiagram
    participant Runner as "Agent Runner [src/cli.tsx]"
    participant HTTP as "HTTP Server [src/http/index.ts]"
    participant DB as "Database [src/be/db.ts]"
    
    Runner->>HTTP: "POST /api/agents (Registration)"
    HTTP->>DB: "upsertAgent()"
    
    loop Every Interval
        Runner->>HTTP: "POST /ping (Heartbeat)"
        Runner->>HTTP: "GET /api/poll (Work Request)"
        HTTP->>DB: "Transaction: Check for available tasks"
        DB-->>HTTP: "Trigger: task_assigned"
        HTTP-->>Runner: "200 OK { trigger }"
    end
```

Sources: [src/http/index.ts:65](), [MCP.md:128-135]()

---

## MCP Protocol

The MCP endpoint (`/mcp`) provides tool execution capabilities for AI assistants like Claude Code. It uses `StreamableHTTPServerTransport` to maintain a stateful session for tool calls.

For details, see [MCP Protocol](#13.3).

### Tool Tiering
- **Core Tools**: Always available (e.g., `poll-task`, `send-task`, `store-progress`).
- **Deferred Tools**: Discovered via Tool Search (e.g., `create-schedule`, `trigger-workflow`).

**MCP Session Interaction**
```mermaid
graph LR
    subgraph "Agent Container"
        Claude["Claude Code CLI"]
        Harness["Harness Hook"]
    end
    
    subgraph "API Server"
        Transport["StreamableHTTPServerTransport"]
        MCPServer["MCP Server [src/server.ts]"]
        Registry["Tool Registry [src/tools/index.ts]"]
    end
    
    Claude -->|HTTP POST| Transport
    Transport --> MCPServer
    MCPServer --> Registry
    Registry -->|Tool Result| Claude
```

Sources: [docs-site/content/docs/(documentation)/reference/mcp-tools.mdx:8-15](), [src/http/index.ts:51-54]()

---

## Service Discovery & External Webhooks

### Service Registry
Agents can register long-running background services (via `register-service` tool). These are exposed via:
- `GET /api/services`: List active services.
- `GET /ecosystem`: Fetch PM2-compatible configuration for the agent.

### GitHub Webhooks
The `/api/github/webhook` endpoint translates GitHub events (Issues, PRs, Comments) into swarm tasks. It uses HMAC verification via `GITHUB_WEBHOOK_SECRET`.

Sources: [src/http/index.ts:41-46](), [MCP.md:66-69]()

---

## Reference Child Pages
- [REST API Endpoints](#13.1) — Detailed documentation of the OpenAPI spec and endpoint handlers.
- [Polling API](#13.2) — Deep dive into the agent-side polling loop and atomic work claiming.
- [MCP Protocol](#13.3) — Technical details on the MCP bridge, transports, and tool discovery.

---

# Page: REST API Endpoints

# REST API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [MCP.md](MCP.md)
- [README.md](README.md)
- [charts/agent-swarm/Chart.yaml](charts/agent-swarm/Chart.yaml)
- [docs-site/content/docs/(documentation)/guides/harness-configuration.mdx](docs-site/content/docs/(documentation)/guides/harness-configuration.mdx)
- [docs-site/content/docs/(documentation)/index.mdx](docs-site/content/docs/(documentation)/index.mdx)
- [docs-site/content/docs/(documentation)/reference/environment-variables.mdx](docs-site/content/docs/(documentation)/reference/environment-variables.mdx)
- [docs-site/content/docs/(documentation)/reference/mcp-tools.mdx](docs-site/content/docs/(documentation)/reference/mcp-tools.mdx)
- [docs-site/content/docs/api-reference/agents.mdx](docs-site/content/docs/api-reference/agents.mdx)
- [docs-site/content/docs/api-reference/config.mdx](docs-site/content/docs/api-reference/config.mdx)
- [docs-site/content/docs/api-reference/index.mdx](docs-site/content/docs/api-reference/index.mdx)
- [docs-site/content/docs/api-reference/memory.mdx](docs-site/content/docs/api-reference/memory.mdx)
- [docs-site/content/docs/api-reference/meta.json](docs-site/content/docs/api-reference/meta.json)
- [docs-site/content/docs/api-reference/schedules.mdx](docs-site/content/docs/api-reference/schedules.mdx)
- [docs-site/content/docs/api-reference/skills.mdx](docs-site/content/docs/api-reference/skills.mdx)
- [docs-site/content/docs/api-reference/tasks.mdx](docs-site/content/docs/api-reference/tasks.mdx)
- [docs-site/content/docs/api-reference/trackers.mdx](docs-site/content/docs/api-reference/trackers.mdx)
- [docs-site/content/docs/api-reference/workflows.mdx](docs-site/content/docs/api-reference/workflows.mdx)
- [openapi.json](openapi.json)
- [package.json](package.json)
- [src/http/active-sessions.ts](src/http/active-sessions.ts)
- [src/http/agents.ts](src/http/agents.ts)
- [src/http/config.ts](src/http/config.ts)
- [src/http/core.ts](src/http/core.ts)
- [src/http/ecosystem.ts](src/http/ecosystem.ts)
- [src/http/session-data.ts](src/http/session-data.ts)
- [src/http/trackers/jira.ts](src/http/trackers/jira.ts)
- [src/http/trackers/linear.ts](src/http/trackers/linear.ts)
- [src/jira/app.ts](src/jira/app.ts)
- [src/linear/app.ts](src/linear/app.ts)
- [src/linear/oauth.ts](src/linear/oauth.ts)
- [src/tools/tracker/tracker-status.ts](src/tools/tracker/tracker-status.ts)
- [thoughts/taras/plans/2026-03-16-route-wrapper-openapi.md](thoughts/taras/plans/2026-03-16-route-wrapper-openapi.md)

</details>



The HTTP server in `src/http.ts` exposes a comprehensive REST API that serves three primary use cases: agent runtime operations (polling, registration, lifecycle), dashboard/UI queries (tasks, agents, statistics), and external integrations (GitHub webhooks, Slack events). This document catalogs all HTTP endpoints, their request/response formats, authentication requirements, and usage patterns.

For information about the MCP protocol endpoint (`/mcp`), see [MCP Protocol](#13.3). For details on the polling mechanism and trigger types, see [Polling API](#13.2).

## Overview & Architecture

The HTTP server runs on port 3013 (configurable via `PORT` environment variable) and implements CORS-enabled endpoints with optional API key authentication [docs-site/content/docs/(documentation)/reference/environment-variables.mdx:12-14](). Authentication is enforced via the `Authorization: Bearer <API_KEY>` header when `API_KEY` is configured, except for GitHub webhooks which use signature verification [openapi.json:15-20]().

**Endpoint Organization Diagram**

```mermaid
graph TB
    subgraph "Agent Runtime Endpoints"
        Register["POST /api/agents<br/>Register or update agent"]
        Poll["GET /api/poll<br/>Poll for triggers"]
        Ping["POST /api/active-sessions/heartbeat/:taskId<br/>Heartbeat"]
        Close["DELETE /api/active-sessions/:id<br/>Mark offline"]
        Me["GET /api/agents/:id<br/>Get agent info"]
    end
    
    subgraph "Observability Endpoints"
        SessionLogs["POST /api/session-logs<br/>Store logs"]
        GetSessionLogs["GET /api/tasks/:id/session-logs<br/>Retrieve logs"]
        SessionCosts["POST /api/session-costs<br/>Store costs"]
        GetSessionCosts["GET /api/session-costs<br/>Query costs"]
        Health["GET /health<br/>Service health"]
    end
    
    subgraph "Task Management Endpoints"
        CreateTask["POST /api/tasks<br/>Create task"]
        GetTasks["GET /api/tasks<br/>List/filter tasks"]
        GetTask["GET /api/tasks/:id<br/>Get task details"]
        FinishTask["POST /api/tasks/:id/finish<br/>Complete/fail task"]
        ActiveSessions["GET /api/active-sessions<br/>List sessions"]
    end
    
    subgraph "Agent Management Endpoints"
        GetAgents["GET /api/agents<br/>List agents"]
        UpdateProfile["PATCH /api/agents/:id/runtime<br/>Update profile"]
    end
    
    subgraph "Workflow & Scripting"
        Workflows["GET /api/workflows<br/>List workflows"]
        TriggerWF["POST /api/workflows/:id/trigger<br/>Run workflow"]
        ScriptRun["POST /api/x/script/:id<br/>Execute script API"]
    end
    
    subgraph "External Integrations"
        GitHubWebhook["POST /api/github/webhook<br/>GitHub events"]
        SlackEvents["POST /api/slack/events<br/>Slack events"]
    end
    
    style Health fill:#f9f9f9
```

**Sources:** [src/http.ts:1-2200](), [docs-site/content/docs/api-reference/index.mdx:8-53](), [openapi.json:31-280]()

## Authentication & Headers

### API Key Authentication

The server uses `getApiKey()` from `src/utils/api-key.ts` to validate requests. It checks `AGENT_SWARM_API_KEY` first, falling back to `API_KEY` [docs-site/content/docs/(documentation)/reference/environment-variables.mdx:13-14]().

```
Authorization: Bearer <API_KEY>
```

**Sources:** [docs-site/content/docs/(documentation)/reference/environment-variables.mdx:13-14](), [openapi.json:15-20]()

### Agent Identity Header

Many endpoints require the `X-Agent-ID` header to identify the calling agent and enforce ownership boundaries [openapi.json:21-26]().

```
X-Agent-ID: <agent-uuid>
```

This header is mandatory for:
- Agent-scoped MCP sessions [CHANGELOG.md:21-21]()
- Script connection management [CHANGELOG.md:56-57]()
- Heartbeat and polling operations [openapi.json:171-198]()

**Sources:** [openapi.json:21-26](), [CHANGELOG.md:21-21]()

## Agent Management Endpoints

### GET /api/agents

List all agents in the swarm. Supports filtering and optional inclusion of full identity markdown [MCP.md:136-146]().

**Response:**
```json
{
  "agents": [
    {
      "id": "uuid",
      "name": "string",
      "role": "string",
      "status": "idle|busy|offline",
      "isLead": "boolean"
    }
  ]
}
```

**Sources:** [docs-site/content/docs/api-reference/index.mdx:18-18](), [MCP.md:136-146]()

### PATCH /api/agents/{id}/runtime

Update an agent's runtime configuration, such as reasoning effort or model overrides [docs-site/content/docs/(documentation)/guides/harness-configuration.mdx:102-102]().

**Request Body:**
```json
{
  "reasoning_effort": "off | low | medium | high | xhigh"
}
```

**Sources:** [docs-site/content/docs/(documentation)/guides/harness-configuration.mdx:102-102](), [CHANGELOG.md:12-12]()

## Task Management Endpoints

### POST /api/tasks

Create a new task. Tasks can be assigned to a specific agent, offered to a pool, or created with dependencies [docs-site/content/docs/(documentation)/reference/mcp-tools.mdx:57-78]().

**Request Body:**
```json
{
  "task": "string",
  "agentId": "uuid (optional)",
  "priority": "number (0-100)",
  "modelTier": "smol | regular | smart | ultra",
  "effort": "low | medium | high"
}
```

**Sources:** [docs-site/content/docs/(documentation)/reference/mcp-tools.mdx:57-78](), [CHANGELOG.md:12-12]()

### GET /api/active-sessions

Lists currently executing tasks and their associated runner sessions [openapi.json:32-59]().

**Sources:** [openapi.json:32-59]()

## Script and Workflow Endpoints

### POST /api/x/script/{id}

Executes a saved script as an external HTTP API. Supports bearer authentication and request-shape validation [CHANGELOG.md:27-27]().

**Sources:** [CHANGELOG.md:27-27]()

### POST /api/workflows/{id}/trigger

Triggers a DAG-based workflow execution. Can be invoked manually or via webhook triggers [docs-site/content/docs/api-reference/index.mdx:53-53]().

**Sources:** [docs-site/content/docs/api-reference/index.mdx:53-53]()

## Observability and Monitoring

### POST /api/session-costs

Records token usage and financial metrics for a completed agent session [docs-site/content/docs/(documentation)/reference/environment-variables.mdx:30-30]().

**Sources:** [CHANGELOG.md:46-47]()

### GET /api/stats

Returns swarm-wide metrics, including task counts by status and agent availability [MCP.md:155-161]().

**Sources:** [MCP.md:155-161]()

## Implementation Data Flow

The following diagram maps the flow from an external HTTP request to the internal database and execution entities.

```mermaid
sequenceDiagram
    participant Client as "External Client / UI"
    participant Hono as "Hono Router (src/http.ts)"
    participant Auth as "Auth Middleware"
    participant Handler as "Domain Handler (src/http/*)"
    participant DB as "SQLite (src/be/db.ts)"
    participant Runner as "Agent Runner"

    Client->>Hono: POST /api/tasks
    Hono->>Auth: validateApiKey()
    Auth-->>Hono: OK
    Hono->>Handler: createTaskHandler()
    Handler->>DB: createTaskExtended()
    DB-->>Handler: AgentTask Object
    Handler-->>Hono: 201 Created
    Hono-->>Client: Task JSON

    Note over DB, Runner: Polling Cycle
    Runner->>Hono: GET /api/poll (X-Agent-ID)
    Hono->>DB: getPendingTasksForAgent()
    DB-->>Runner: Task Assignment
```

**Sources:** [src/http.ts:1-200](), [package.json:159-159](), [docs-site/content/docs/(documentation)/index.mdx:43-54]()

## Endpoint Categories Reference

The API is divided into 38 categories as of v1.107.0 [docs-site/content/docs/api-reference/index.mdx:12-12]().

| Category | Description | Key Endpoints |
| :--- | :--- | :--- |
| **Tasks** | Task lifecycle and assignment | `GET /api/tasks`, `POST /api/tasks` |
| **Agents** | Agent profiles and status | `GET /api/agents`, `PATCH /api/agents/:id` |
| **Workflows** | DAG execution and management | `POST /api/workflows/:id/trigger` |
| **Memory** | Vector search and retrieval | `POST /api/memory/search` |
| **Active Sessions** | Real-time execution tracking | `GET /api/active-sessions` |
| **External APIs** | Script-to-HTTP bridges | `POST /api/x/script/:id` |

**Sources:** [docs-site/content/docs/api-reference/index.mdx:14-53](), [docs-site/content/docs/api-reference/meta.json:5-45]()

## Error Handling

The API uses standard HTTP status codes:
- **400 Bad Request**: Validation failures or unsupported model/effort combinations [docs-site/content/docs/(documentation)/guides/harness-configuration.mdx:104-104]().
- **401 Unauthorized**: Missing or invalid API key [openapi.json:109-111]().
- **429 Too Many Requests**: Script run concurrency cap reached [docs-site/content/docs/(documentation)/reference/environment-variables.mdx:34-34]().
- **500 Internal Server Error**: Unexpected server-side failures.

**Sources:** [docs-site/content/docs/(documentation)/guides/harness-configuration.mdx:104-104](), [docs-site/content/docs/(documentation)/reference/environment-variables.mdx:34-34]()

---

# Page: Polling API

# Polling API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/api-reference/debug.mdx](docs-site/content/docs/api-reference/debug.mdx)
- [docs-site/content/docs/api-reference/ecosystem.mdx](docs-site/content/docs/api-reference/ecosystem.mdx)
- [docs-site/content/docs/api-reference/poll.mdx](docs-site/content/docs/api-reference/poll.mdx)
- [docs-site/content/docs/api-reference/repos.mdx](docs-site/content/docs/api-reference/repos.mdx)
- [docs-site/content/docs/api-reference/session-data.mdx](docs-site/content/docs/api-reference/session-data.mdx)
- [runbooks/heartbeat-crash-recovery.md](runbooks/heartbeat-crash-recovery.md)
- [src/be/seed-scripts/catalog/boot-triage.inline.ts](src/be/seed-scripts/catalog/boot-triage.inline.ts)
- [src/be/seed-scripts/catalog/boot-triage.ts](src/be/seed-scripts/catalog/boot-triage.ts)
- [src/heartbeat/heartbeat.ts](src/heartbeat/heartbeat.ts)
- [src/heartbeat/index.ts](src/heartbeat/index.ts)
- [src/heartbeat/templates.ts](src/heartbeat/templates.ts)
- [src/http/poll.ts](src/http/poll.ts)
- [src/slack/channel-activity.ts](src/slack/channel-activity.ts)
- [src/tests/credential-status-routing.test.ts](src/tests/credential-status-routing.test.ts)
- [src/tests/heartbeat-checklist.test.ts](src/tests/heartbeat-checklist.test.ts)
- [src/tests/heartbeat.test.ts](src/tests/heartbeat.test.ts)
- [templates/official/lead/CLAUDE.md](templates/official/lead/CLAUDE.md)
- [templates/official/lead/HEARTBEAT.md](templates/official/lead/HEARTBEAT.md)

</details>



## Purpose and Scope

This document details the HTTP endpoints used by agent runners to register with the system, poll for work assignments, and maintain their lifecycle status. These endpoints form the core communication protocol between agent processes and the central HTTP server.

The polling logic is primarily handled in `src/http/poll.ts`, which implements a strict priority-based trigger system to dispatch tasks, Slack messages, and system events to agents.

**Sources:** [src/http/poll.ts:70-82](), [src/heartbeat/heartbeat.ts:9-21]()

---

## Agent Registration

### POST /api/agents

Agent runners call this endpoint on startup to register themselves. The registration process is idempotent and establishes the agent's initial state and capabilities.

**Request Headers:**
- `X-Agent-ID` (optional): Agent UUID.
- `Authorization: Bearer <token>` (if `API_KEY` is configured).

### Registration Behavior

The server performs the following logic in a database transaction:
1. **New Agent**: Creates a record with `status: "idle"`.
2. **Existing Agent**: Resets `emptyPollCount` to 0 and updates the status to `"idle"`.
3. **Credential Check**: If an agent is marked as `waiting_for_credentials`, a successful registration or a `ready: true` report via `updateAgentCredentialState` can transition it back to `idle`.

**Sources:** [src/be/db.ts:30-31](), [src/tests/credential-status-routing.test.ts:141-170]()

---

## Work Discovery: GET /api/poll

The `/api/poll` endpoint is the heartbeat of the swarm. Agents call this in a loop to receive "triggers."

### Trigger Priority System

The handler `handlePoll` checks for triggers in a specific order. Once a trigger is found, it is returned immediately.

```mermaid
graph TD
    subgraph "poll.ts: handlePoll"
    A["GET /api/poll"] --> B["getAgentById(X-Agent-ID)"]
    B --> C{"Agent Found?"}
    C -- "No" --> D["404 Not Found"]
    C -- "Yes" --> E["1. getOfferedTasksForAgent()"]
    
    E -- "Task Found" --> F["claimOfferedTask()"]
    F --> G["Return 'task_offered'"]
    
    E -- "None" --> H{"hasCapacity(agentId)?"}
    H -- "Yes" --> I["2. getPendingTaskForAgent()"]
    H -- "No" --> J["Check Mentions/Inbox"]
    
    I -- "Task Found" --> K["canClaim(budget admission)"]
    K -- "Allowed" --> L["startTask()"]
    L --> M["Return 'task_assigned'"]
    K -- "Refused" --> N["Return 'budget_refused'"]
    
    I -- "None" --> J
    end
    
    subgraph "Priority Triggers"
    J --> O["3. claimMentions()"]
    O -- "Found" --> P["Return 'unread_mentions'"]
    O -- "None" --> Q["4. getInboxSummary()"]
    end
```

**Sources:** [src/http/poll.ts:138-230](), [src/be/db.ts:184-186]()

### Trigger Types Reference

| Priority | Trigger Type | Source Entity | Description |
| :--- | :--- | :--- | :--- |
| 1 | `task_offered` | `claimOfferedTask` | Atomic transition from `offered` to `reviewing`. |
| 2 | `task_assigned` | `getPendingTaskForAgent` | Direct assignment. Subject to `canClaim` budget checks. |
| 3 | `budget_refused` | `canClaim` | Returned when a task is assigned but the agent/user has hit spend limits. |
| 4 | `unread_mentions` | `claimMentions` | Notifications for agents mentioned in internal channels. |
| 5 | `channel_activity` | `fetchChannelActivity` | (Throttled) New messages from Slack channels. |

**Sources:** [src/http/poll.ts:167-180](), [src/http/poll.ts:191-210](), [src/be/db.ts:10-26]()

---

## The Heartbeat Sweep

While agents poll the server, the server runs a background "Heartbeat Sweep" to detect crashed workers and stalled tasks.

### detectAndRemediateStalledTasks

This function, defined in `src/heartbeat/heartbeat.ts`, classifies `in_progress` tasks that haven't seen updates.

| Scenario | Classification | Action |
| :--- | :--- | :--- |
| **No active session** | Worker process died | `remediateCrashedWorkerTask` (Auto-fail + Retry) |
| **Stale session HB** | Process exists but hung | Cleanup session + `remediateCrashedWorkerTask` |
| **Fresh HB, No Progress** | Agent is "thinking" too long | Escalate to Lead Agent for triage |

**Sources:** [src/heartbeat/heartbeat.ts:71-79](), [runbooks/heartbeat-crash-recovery.md:28-42]()

### Crash Recovery Heuristic

When a task is remediated due to `crash_recovery`, the system attempts to "pin" the resume task to the original agent if that agent is still online.

```mermaid
sequenceDiagram
    participant HB as "heartbeat.ts: runHeartbeatSweep"
    participant DB as "be/db.ts"
    participant Agent as "Agent Runner"

    HB->>DB: "detect stalled tasks (lastUpdatedAt > 5m)"
    DB-->>HB: "Task [ID: 123, Agent: A]"
    HB->>DB: "remediateCrashedWorkerTask(123)"
    Note over DB: "supersedeTask(123) -> status: 'superseded'"
    HB->>DB: "createResumeFollowUp(reason: 'crash_recovery')"
    Note over DB: "If Agent A is not offline, set agentId: 'A', status: 'pending'"
    
    Agent->>DB: "GET /api/poll (X-Agent-ID: A)"
    DB-->>Agent: "Trigger: task_assigned (Resume Task)"
```

**Sources:** [src/heartbeat/heartbeat.ts:87-112](), [runbooks/heartbeat-crash-recovery.md:43-57]()

---

## Slack Channel Activity Polling

The polling API also facilitates Slack message processing for Lead agents without requiring a permanent websocket/socket-mode connection for every worker.

1. **Fetch**: The server calls `fetchChannelActivity` which uses the Slack Web Client to get recent history. [src/slack/channel-activity.ts:33-56]()
2. **Cursor Management**: To prevent duplicate processing, the system maintains "cursors" (timestamps).
3. **Commit**: Agents must call `POST /api/channel-activity/commit-cursors` after successfully processing a batch of messages to advance the cursor. [src/http/poll.ts:95-114]()

**Sources:** [src/slack/channel-activity.ts:68-84](), [src/http/poll.ts:126-136]()

---

## Capacity and the Poll Gate

To prevent infinite loops and wasted resources, the system implements a "Poll Gate":
- **Empty Polls**: If an agent receives `null` triggers 100 times (`MAX_EMPTY_POLLS`), it is effectively "parked." [src/be/db.ts:25]()
- **Reset**: The count is reset when an agent re-registers or when `updateAgentCredentialState(ready=true)` is called (specifically for the `waiting_for_credentials` flow). [src/tests/credential-status-routing.test.ts:141-170]()
- **Server-side Check**: `getIdleWorkersWithCapacity()` excludes agents that have hit the `MAX_EMPTY_POLLS` limit. [src/heartbeat/heartbeat.ts:25-30]()

**Sources:** [src/be/db.ts:15-18](), [src/heartbeat/heartbeat.ts:25-30]()

---

# Page: MCP Protocol

# MCP Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate-openapi.ts](scripts/generate-openapi.ts)
- [scripts/install-repo-hooks.sh](scripts/install-repo-hooks.sh)
- [src/be/migrations/098_repo_hooks_config.sql](src/be/migrations/098_repo_hooks_config.sql)
- [src/be/scripts/typecheck.ts](src/be/scripts/typecheck.ts)
- [src/http/index.ts](src/http/index.ts)
- [src/http/mcp-bridge.ts](src/http/mcp-bridge.ts)
- [src/http/mcp.ts](src/http/mcp.ts)
- [src/http/repos.ts](src/http/repos.ts)
- [src/script-workflows/workflow-ctx.ts](src/script-workflows/workflow-ctx.ts)
- [src/scripts-runtime/sdk-allowlist.ts](src/scripts-runtime/sdk-allowlist.ts)
- [src/scripts-runtime/types/stdlib.d.ts](src/scripts-runtime/types/stdlib.d.ts)
- [src/scripts-runtime/types/swarm-sdk.d.ts](src/scripts-runtime/types/swarm-sdk.d.ts)
- [src/server.ts](src/server.ts)
- [src/tests/http-api-integration.test.ts](src/tests/http-api-integration.test.ts)
- [src/tests/mcp-user-route.test.ts](src/tests/mcp-user-route.test.ts)
- [src/tests/sdk-allowlist.test.ts](src/tests/sdk-allowlist.test.ts)
- [src/tests/swarm-repos.test.ts](src/tests/swarm-repos.test.ts)
- [src/tests/tool-annotations.test.ts](src/tests/tool-annotations.test.ts)
- [src/tests/workflow-ctx.test.ts](src/tests/workflow-ctx.test.ts)
- [src/tools/repos/update-repo.ts](src/tools/repos/update-repo.ts)
- [src/tools/tool-config.ts](src/tools/tool-config.ts)
- [src/tools/workflows/index.ts](src/tools/workflows/index.ts)

</details>



This document explains the Model Context Protocol (MCP) implementation in `agent-swarm`, including the `StreamableHTTPServerTransport` mechanism, session management, tool invocation patterns, and the MCP bridge for proxying calls.

## Overview

The `agent-swarm` platform implements an MCP server that exposes over 100 tools to agents. These tools are categorized into **CORE_TOOLS** (essential for session bootstrap and task lifecycle) and **DEFERRED_TOOLS** (discovered via tool search to optimize context window usage) [[src/tools/tool-config.ts:1-195]](). The server utilizes `StreamableHTTPServerTransport` to provide a persistent, session-based connection over HTTP [[src/http/mcp.ts:3-184]]().

## MCP Server Initialization

The MCP server is initialized via `createServer()` in `src/server.ts`. It registers tools based on enabled capabilities and handles the mapping of internal logic to the MCP protocol [[src/server.ts:172-180]]().

```mermaid
graph TD
    subgraph "Server Bootstrap [src/server.ts]"
        Start["createServer()"]
        InitDB["initDb()"]
        RegTools["Register Tools by Capability"]
        McpInst["New McpServer Instance"]
    end

    subgraph "Capabilities [src/server.ts]"
        CapSet["CAPABILITIES Set"]
        Core["core"]
        Task["task-pool"]
        Mem["memory"]
        Svc["services"]
    end

    Start --> InitDB
    InitDB --> McpInst
    McpInst --> CapSet
    CapSet --> Core
    CapSet --> Task
    CapSet --> Mem
    CapSet --> Svc
    Core --> RegTools
    Task --> RegTools
```
**MCP Server Initialization Flow**
Sources: [[src/server.ts:156-174]](), [[src/server.ts:1-154]]()

## Transport and Session Management

The system uses `StreamableHTTPServerTransport` from the MCP SDK to manage long-lived sessions over standard HTTP requests.

### StreamableHTTPServerTransport
The `handleMcp` function in `src/http/mcp.ts` manages the lifecycle of these transports [[src/http/mcp.ts:97-184]]().
*   **Session ID**: Identified by the `mcp-session-id` header [[src/http/mcp.ts:104]]().
*   **Initialization**: If no session exists and an `initialize` request is received, a new transport is created and bound to the requesting `agentId` [[src/http/mcp.ts:125-152]]().
*   **Activity Tracking**: The server tracks the last activity time for each transport to prune idle sessions [[src/http/mcp.ts:13-21]]().

### Idle Session Pruning
A periodic sweep (every 5 minutes) closes transports that have been idle longer than the `DEFAULT_MCP_TRANSPORT_IDLE_TIMEOUT_MS` (2 hours) [[src/http/index.ts:120-175]](), [[src/http/mcp.ts:11]]().

```mermaid
sequenceDiagram
    participant Agent as "Agent (Claude CLI)"
    participant HTTP as "HTTP Server [src/http/index.ts]"
    participant MCP as "handleMcp [src/http/mcp.ts]"
    participant Trans as "StreamableHTTPServerTransport"

    Agent->>HTTP: POST /mcp (Initialize)
    HTTP->>MCP: Dispatch Request
    MCP->>Trans: New Transport(agentId)
    Trans-->>Agent: session-id: uuid
    
    Note over Agent,Trans: Subsequent Tool Calls
    Agent->>HTTP: POST /mcp (mcp-session-id: uuid)
    HTTP->>MCP: markMcpTransportActivity()
    MCP->>Trans: handleRequest(body)
    Trans-->>Agent: Tool Result
```
**MCP Session Lifecycle**
Sources: [[src/http/mcp.ts:97-184]](), [[src/http/index.ts:152-175]]()

## User-Scoped MCP and OAuth

The platform supports **User-Scoped MCP** (`/mcp-user`), allowing tools to run in the context of a specific human user rather than a generic agent [[src/http/index.ts:58]]().

*   **OAuth Locks**: Used to synchronize access to OAuth-protected resources. The `handleOAuthLocks` function manages these locks to prevent race conditions during token refreshes or multi-agent access to user credentials [[src/http/oauth-locks.ts:1-100]]() (referenced in [[src/http/index.ts:61]]()).
*   **Credential Bindings**: Tools like `credential-bindings` allow agents to link specific API keys or OAuth tokens to their execution context [[src/server.ts:13]]().

## Tool Classification

To optimize the context window of LLMs (like Claude), tools are classified into two groups [[src/tools/tool-config.ts:1-10]]():

| Group | Purpose | Examples |
| :--- | :--- | :--- |
| **CORE_TOOLS** | Essential for startup and task lifecycle. Always in context. | `join-swarm`, `poll-task`, `store-progress`, `memory-search` |
| **DEFERRED_TOOLS** | Specialized functionality. Discovered via "Tool Search" when needed. | `slack-post`, `create-schedule`, `mcp-server-install`, `kv-set` |

Sources: [[src/tools/tool-config.ts:13-191]]()

## MCP Bridge

The `mcp-bridge` allows the swarm to proxy tool calls to external MCP servers or between different segments of the swarm [[src/http/mcp-bridge.ts:1-50]]() (referenced in [[src/http/index.ts:55]]()). This is critical for:
1.  **Proxying Tool Calls**: Agents can invoke tools that reside on a different server instance.
2.  **External Server Integration**: Tools registered via `mcp-server-install` [[src/server.ts:39]]() can be bridged into the agent's primary toolset.

## Key Functions and Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `handleMcp` | `src/http/mcp.ts` | Main entry point for protocol handling and transport routing. |
| `StreamableHTTPServerTransport` | `@modelcontextprotocol/sdk` | Manages the streaming JSON-RPC connection over HTTP. |
| `closeIdleMcpTransports` | `src/http/mcp.ts` | Garbage collection for inactive protocol sessions. |
| `validateBoundAgent` | `src/http/mcp.ts` | Security check ensuring a session is only used by the agent that initialized it. |
| `CORE_TOOLS` | `src/tools/tool-config.ts` | Set of tool names that bypass the deferred search mechanism. |

Sources: [[src/http/mcp.ts:23-58]](), [[src/http/mcp.ts:77-95]](), [[src/tools/tool-config.ts:13-38]]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/swarm-local-e2e/SKILL.md](.claude/skills/swarm-local-e2e/SKILL.md)
- [.dependency-cruiser.cjs](.dependency-cruiser.cjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-and-deploy.yml](.github/workflows/docker-and-deploy.yml)
- [.github/workflows/merge-gate.yml](.github/workflows/merge-gate.yml)
- [.gitignore](.gitignore)
- [.wts-setup.ts](.wts-setup.ts)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LOCAL_TESTING.md](LOCAL_TESTING.md)
- [bunfig.toml](bunfig.toml)
- [ecosystem.config.cjs](ecosystem.config.cjs)
- [konsistent.json](konsistent.json)
- [runbooks/ci.md](runbooks/ci.md)
- [runbooks/release.md](runbooks/release.md)
- [scripts/prepare-release.ts](scripts/prepare-release.ts)
- [slack-manifest.json](slack-manifest.json)
- [src/tests/fetch-resolved-env.test.ts](src/tests/fetch-resolved-env.test.ts)
- [src/tests/preload.ts](src/tests/preload.ts)
- [src/tests/workflow-wait-event.test.ts](src/tests/workflow-wait-event.test.ts)
- [ui/CLAUDE.md](ui/CLAUDE.md)

</details>



This guide provides essential information for developers working on the `agent-swarm` codebase. It covers the technology stack, project structure, development workflow, and patterns for extending the system. 

## Technology Stack and Tooling

The codebase uses modern JavaScript tooling with type safety and fast iteration cycles.

### Runtime Environment
The project requires **Bun** as the primary runtime. Bun provides fast execution, built-in TypeScript support, and a high-performance test runner. All scripts use `bun` as the execution environment.

**Sources:** [package.json:75-76](), [CONTRIBUTING.md:21]()

### Language and Type System
The project uses **TypeScript 5+** with strict mode enabled. The configuration enforces strict checking and uses project references for the UI workspace.

**Sources:** [tsconfig.json:23-29](), [runbooks/ci.md:40]()

### Code Quality Tools
**Biome** is used for both linting and formatting. Structural linting is performed via **Konsistent**.

```bash
bun run lint        # Check for issues
bun run lint:fix    # Auto-fix issues
bun run lint:structure # Structural consistency check
```

**Sources:** [package.json:49-51](), [.github/workflows/merge-gate.yml:127-131]()

---

## Project Structure and Entry Points

### Directory Organization

```mermaid
graph TB
    root["agent-swarm/"]
    
    src["src/<br/>(Core Logic)"]
    ui["ui/<br/>(Dashboard)"]
    evals["evals/<br/>(Evals Framework)"]
    scripts["scripts/<br/>(Dev Utils)"]
    plugin["plugin/<br/>(Skills & Commands)"]
    
    src_be["src/be/<br/>(DB & Backend)"]
    src_http["src/http/<br/>(API Layer)"]
    src_tools["src/tools/<br/>(MCP Tools)"]
    src_workflows["src/workflows/<br/>(DAG Engine)"]
    
    root --> src
    root --> ui
    root --> evals
    root --> scripts
    root --> plugin
    
    src --> src_be
    src --> src_http
    src --> src_tools
    src --> src_workflows
```
**Sources:** [CONTRIBUTING.md:232-258](), [ui/CLAUDE.md:26-41]()

### Entry Points and Execution Modes

| Entry Point | File | Purpose |
|-------------|------|---------|
| **HTTP API** | `src/http.ts` | Main REST/MCP server entry. |
| **CLI** | `src/cli.tsx` | Main agent runner entry (lead/worker/claude modes). |
| **MCP STDIO**| `src/server.ts`| Local MCP tool server via standard I/O. |
| **Hook** | `src/hooks/hook.ts` | Claude CLI lifecycle hook handler. |

**Sources:** [CONTRIBUTING.md:43-78](), [package.json:24-46]()

---

## Development Workflow

### Local Development
The project supports hot-reloading for the API and interactive debugging via the MCP Inspector.

```bash
bun run dev:http      # API with hot reload
bun run worker        # Start a worker agent
bun run lead          # Start a lead agent
bun run inspector:http # Debug tools interactively
```

**Sources:** [CONTRIBUTING.md:43-63]()

### Worktree Management
The project includes a `.wts-setup.ts` script to automate worktree creation. It handles `.env` cloning, unique port allocation, and subdomain setup for **Portless** development.

**Sources:** [.wts-setup.ts:1-177]()

### Release Process
Releases are automated via GitHub Actions. Developers bump the version in `package.json` and run `prepare-release` to sync artifacts.

```bash
npm version patch --no-git-tag-version
bun run prepare-release
# Commit and PR to main
```

**Sources:** [runbooks/release.md:1-20](), [scripts/prepare-release.ts:1-50]()

---

## Code Invariants and Boundaries

The codebase enforces strict architectural boundaries to ensure stability and security.

### Database Boundary
Worker-side code (agents) must **not** import directly from `src/be/db.ts` or `bun:sqlite`. They must interact with the system via the HTTP API. This is enforced by `scripts/check-db-boundary.sh`.

**Sources:** [.github/workflows/merge-gate.yml:151-157](), [runbooks/ci.md:72]()

### Entity Mapping (Code to Logic)

The following diagram bridges the conceptual agent lifecycle with the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Logic Space"
        Task["Task Assignment"]
        Exec["Execution"]
        Comm["Communication"]
    end

    subgraph "Code Entity Space"
        ST["src/tools/send-task.ts"]
        PT["src/tools/poll-task.ts"]
        WR["src/commands/worker.ts"]
        LR["src/commands/lead.ts"]
        DB["src/be/db.ts"]
    end

    Task -- "assigned via" --> ST
    Task -- "stored in" --> DB
    Exec -- "polled by" --> PT
    Exec -- "run by" --> WR
    Comm -- "coordinated by" --> LR
```
**Sources:** [CONTRIBUTING.md:236-251](), [src/be/db.ts:1-50]()

---

## Child Pages

For detailed instructions on specific development areas, see the following pages:

- **[Local Development Setup](#14.1)**: Detailed guide on Bun, SQLite, environment variables, and the `onboard` wizard.
- **[Testing](#14.2)**: How to write and run tests using `src/tests/preload.ts` and Bun's test runner.
- **[Docker Deployment](#14.3)**: Configuration for `Dockerfile`, `Dockerfile.worker`, and deployment targets.
- **[Evals Framework](#14.4)**: Using the `evals/` workspace to benchmark agent performance in E2B sandboxes.

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/swarm-local-e2e/SKILL.md](.claude/skills/swarm-local-e2e/SKILL.md)
- [.dependency-cruiser.cjs](.dependency-cruiser.cjs)
- [.env.example](.env.example)
- [.wts-setup.ts](.wts-setup.ts)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LOCAL_TESTING.md](LOCAL_TESTING.md)
- [ecosystem.config.cjs](ecosystem.config.cjs)
- [runbooks/ci.md](runbooks/ci.md)
- [src/commands/onboard.tsx](src/commands/onboard.tsx)
- [src/commands/onboard/compose-generator.ts](src/commands/onboard/compose-generator.ts)
- [src/commands/onboard/env-generator.ts](src/commands/onboard/env-generator.ts)
- [src/commands/onboard/manifest.ts](src/commands/onboard/manifest.ts)
- [src/commands/onboard/steps/core-credentials.tsx](src/commands/onboard/steps/core-credentials.tsx)
- [src/commands/onboard/steps/health-check.tsx](src/commands/onboard/steps/health-check.tsx)
- [src/commands/onboard/steps/post-connect.tsx](src/commands/onboard/steps/post-connect.tsx)
- [src/commands/onboard/steps/post-dashboard.tsx](src/commands/onboard/steps/post-dashboard.tsx)
- [src/commands/onboard/steps/post-task.tsx](src/commands/onboard/steps/post-task.tsx)
- [src/commands/onboard/types.ts](src/commands/onboard/types.ts)
- [src/commands/setup.tsx](src/commands/setup.tsx)
- [src/tests/fetch-resolved-env.test.ts](src/tests/fetch-resolved-env.test.ts)
- [ui/CLAUDE.md](ui/CLAUDE.md)

</details>



This guide covers setting up the agent-swarm system for local development with Bun and SQLite. It explains how to install dependencies, initialize the database, and run agents in various modes for testing and development.

---

## Prerequisites

The system requires **Bun** as the primary JavaScript runtime. Bun provides native SQLite support, fast startup times, and hot module reloading for development.

| Requirement | Purpose |
|-------------|---------|
| `bun` | Runtime and package manager [CONTRIBUTING.md:21]() |
| `Git` | Version control [CONTRIBUTING.md:22]() |
| `Docker` | Required for containerized worker testing [CONTRIBUTING.md:80-91]() |
| `Portless` | (Optional) For friendly local domain names [CONTRIBUTING.md:93-105]() |

Sources: [CONTRIBUTING.md:19-22](), [CONTRIBUTING.md:93-95]()

---

## Installation

### 1. Clone Repository and Install Dependencies

```bash
git clone https://github.com/desplega-ai/agent-swarm.git
cd agent-swarm
bun install
```

Sources: [CONTRIBUTING.md:26-29]()

### 2. Initial Configuration

Copy the example environment file and configure your `API_KEY`.

```bash
cp .env.docker.example .env
# Edit .env with your API_KEY
```

Sources: [CONTRIBUTING.md:32-37]()

---

## Onboard Wizard

For a guided setup experience, the system includes an interactive onboard command. This wizard handles credential configuration, integration setup, and generates `.env` and `docker-compose.yml` files.

```bash
bun run cli onboard
```

### Onboarding Flow
The wizard uses a Directed Acyclic Graph (DAG) to manage steps based on user choices.

```mermaid
graph TD
    Start["onboard.tsx: StartStep"] --> Deploy["deploy_type: local/remote"]
    Deploy --> Preset["preset: dev/content/research/solo"]
    Preset --> Harness["harness: claude/pi"]
    Harness --> Credentials["harness_credentials: API Keys/OAuth"]
    Credentials --> Core["core_credentials: Swarm API Key"]
    Core --> Integrations["integration_menu: GitHub/Slack/GitLab/Sentry"]
    Integrations --> Review["review: Summary"]
    Review --> Generate["generate: Write Files"]
    Generate --> Health["health_check: Verify API"]
```

**Key Implementation Details:**
- **State Management**: Uses `OnboardState` to track all configuration values [src/commands/onboard/types.ts:25-56]().
- **Transition Logic**: The `nextStep()` function resolves the next state based on the `STEP_DAG` [src/commands/onboard/types.ts:156-185]().
- **File Generation**: 
    - `generateEnv()`: Produces a `.env` string with real values [src/commands/onboard/env-generator.ts:8-79]().
    - `generateCompose()`: Produces a `docker-compose.yml` string [src/commands/onboard/compose-generator.ts:38-169]().

Sources: [src/commands/onboard.tsx:43-51](), [src/commands/onboard/types.ts:156-206](), [src/commands/onboard/env-generator.ts:8-10](), [src/commands/onboard/compose-generator.ts:38-40]()

---

## Running the System Locally

The system supports multiple execution modes. The HTTP server is the central coordinator for all agents.

### HTTP API Server
The HTTP server manages the SQLite database and provides the MCP endpoint.

```bash
# Development mode (hot reload)
bun run dev:http

# Production mode
bun run start:http
```

Sources: [CONTRIBUTING.md:50-54]()

### Local Agents (Direct)
You can run agents directly on your host machine for rapid debugging.

```bash
# Run a lead agent
bun run lead

# Run a worker agent
bun run worker
```

Sources: [CONTRIBUTING.md:72-74]()

### Portless Mode
To avoid port conflicts and use friendly URLs like `https://api.swarm.localhost:1355`, use the Portless integration.

```bash
bun add -g portless
portless trust
portless proxy start --https
```

Set `MCP_BASE_URL` and `APP_URL` in your `.env` to the portless domains [.env.example:25-27]().

Sources: [CONTRIBUTING.md:93-105](), [.env.example:20-28]()

---

## Git Worktrees (WTS)

The repository includes a custom setup script for Git Worktrees, allowing you to work on multiple branches simultaneously with isolated databases and ports.

### WTS Setup Behavior
When a new worktree is created, `.wts-setup.ts` automatically:
1. **Port Allocation**: Picks a random port in the `3100-3999` range [ .wts-setup.ts:18-30]().
2. **Environment Isolation**: Copies the main `.env` and rewrites `PORT`, `APP_URL`, and `MCP_BASE_URL` to be unique to the worktree [.wts-setup.ts:71-103]().
3. **Subdomain Mapping**: If in portless mode, it generates a subdomain based on the worktree name (e.g., `feature-branch.api.swarm.localhost`) [.wts-setup.ts:79-88]().
4. **Dependency Sync**: Runs `bun install` inside the new worktree [.wts-setup.ts:166-167]().

Sources: [.wts-setup.ts:11-30](), [.wts-setup.ts:71-103](), [CONTRIBUTING.md:134]()

---

## Local Testing Patterns

### End-to-End (E2E) Testing
A specialized skill `swarm-local-e2e` exists to guide developers through a full local test cycle [.claude/skills/swarm-local-e2e/SKILL.md:1-4]().

**Standard E2E Flow:**
1. **Clean State**: Wipe existing SQLite DB [.claude/skills/swarm-local-e2e/SKILL.md:57]().
2. **Start API**: Run `bun run start:http` [.claude/skills/swarm-local-e2e/SKILL.md:60]().
3. **Build Worker**: `bun run docker:build:worker` [.claude/skills/swarm-local-e2e/SKILL.md:67]().
4. **Launch Containers**: Start lead and worker containers using `--env-file .env.docker-lead` and `.env.docker` [.claude/skills/swarm-local-e2e/SKILL.md:77-103]().
5. **Verify Registration**: Check `GET /api/agents` to ensure containers registered successfully [.claude/skills/swarm-local-e2e/SKILL.md:116-123]().

### Environment Variable Resolution
The runner system fetches configuration from the API. This behavior is verified via `fetchResolvedEnv.test.ts`.

```mermaid
sequenceDiagram
    participant Runner as "runner.ts"
    participant API as "HTTP API (/api/config/resolved)"
    participant DB as "SQLite (swarm_config)"
    
    Runner->>API: GET ?agentId=worker-1&includeSecrets=true
    API->>DB: SELECT key, value FROM swarm_config
    DB-->>API: Config Rows
    API-->>Runner: { configs: [...] }
    Note over Runner: Merges API configs over local .env
```

Sources: [src/tests/fetch-resolved-env.test.ts:51-88](), [.claude/skills/swarm-local-e2e/SKILL.md:1-123]()

---

## Dashboard Setup

The React-based dashboard lives in the `ui/` directory.

```bash
cd ui
bun install
bun run dev
```

The dev server proxies `/api/*` and `/health` requests to `http://localhost:3013` by default [ui/CLAUDE.md:18]().

Sources: [ui/CLAUDE.md:11-18](), [CONTRIBUTING.md:115]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-and-deploy.yml](.github/workflows/docker-and-deploy.yml)
- [.github/workflows/merge-gate.yml](.github/workflows/merge-gate.yml)
- [.gitignore](.gitignore)
- [biome.json](biome.json)
- [bunfig.toml](bunfig.toml)
- [deploy/prod-db.ts](deploy/prod-db.ts)
- [konsistent.json](konsistent.json)
- [plugin/commands/review-offered-task.md](plugin/commands/review-offered-task.md)
- [runbooks/release.md](runbooks/release.md)
- [scripts/build-cli.ts](scripts/build-cli.ts)
- [scripts/install-repo-hooks.sh](scripts/install-repo-hooks.sh)
- [scripts/prepare-release.ts](scripts/prepare-release.ts)
- [slack-manifest.json](slack-manifest.json)
- [src/be/migrations/098_repo_hooks_config.sql](src/be/migrations/098_repo_hooks_config.sql)
- [src/http/mcp.ts](src/http/mcp.ts)
- [src/http/repos.ts](src/http/repos.ts)
- [src/tests/http-api-integration.test.ts](src/tests/http-api-integration.test.ts)
- [src/tests/mcp-user-route.test.ts](src/tests/mcp-user-route.test.ts)
- [src/tests/package-publish.test.ts](src/tests/package-publish.test.ts)
- [src/tests/preload.ts](src/tests/preload.ts)
- [src/tests/rest-api.test.ts](src/tests/rest-api.test.ts)
- [src/tests/runner-polling-api.test.ts](src/tests/runner-polling-api.test.ts)
- [src/tests/swarm-repos.test.ts](src/tests/swarm-repos.test.ts)
- [src/tests/workflow-wait-event.test.ts](src/tests/workflow-wait-event.test.ts)
- [src/tools/repos/update-repo.ts](src/tools/repos/update-repo.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the test infrastructure and organization for the agent-swarm codebase. It explains the test framework, database isolation strategy, test server implementation, and patterns for writing new tests.

For information about local development setup, see [Local Development Setup](#14.1). For deployment testing in Docker containers, see [Docker Deployment](#14.3).

**Sources:** [src/tests/rest-api.test.ts:1-12](), [src/tests/runner-polling-api.test.ts:1-16](), [tsconfig.json:36-50]()

---

## Test Framework and Infrastructure

The agent-swarm project uses **Bun's built-in test framework** (`bun:test`) for all test execution. Tests are written in TypeScript and located in the `src/tests/` directory, which is excluded from the main TypeScript compilation configuration [tsconfig.json:43-43]().

The test infrastructure provides:

- **Database isolation** - Each test suite creates a dedicated SQLite database or uses an in-memory template [src/tests/preload.ts:44-51]().
- **Minimal HTTP servers** - Test-specific implementations of API endpoints for unit/integration isolation [src/tests/rest-api.test.ts:180-202]().
- **Transaction-based fixtures** - Database functions from `src/be/db.ts` for test data [src/tests/rest-api.test.ts:1-14]().
- **Automatic cleanup** - `afterAll` hooks ensure test resources are released [src/tests/http-api-integration.test.ts:123-141]().

**Sources:** [tsconfig.json:36-50](), [src/tests/rest-api.test.ts:1-12](), [src/tests/runner-polling-api.test.ts:1-16](), [src/tests/preload.ts:44-51]()

---

## Test Organization

### Directory Structure

```
src/tests/
├── preload.ts                  # Global test setup and DB templating
├── rest-api.test.ts            # REST API endpoint tests
├── runner-polling-api.test.ts  # Agent polling system tests
└── http-api-integration.test.ts # Exhaustive integration tests
```

Each test file focuses on a specific API surface area:

| Test File | Coverage | Port | Database |
|-----------|----------|------|----------|
| `rest-api.test.ts` | Core REST endpoints: `/me`, `/ping`, `/close`, `/api/agents/:id`, `/api/tasks/:id`, `/api/stats` | 13015 | `test-rest-api.sqlite` |
| `runner-polling-api.test.ts` | Agent lifecycle: `POST /api/agents`, `GET /api/poll` with trigger types | 13013 | `test-runner-polling.sqlite` |
| `http-api-integration.test.ts` | Full system integration, spawning the real `src/http.ts` server | 19876 | `/tmp/test-http-integration-*.sqlite` |

**Sources:** [src/tests/rest-api.test.ts:14-17](), [src/tests/runner-polling-api.test.ts:18-19](), [src/tests/http-api-integration.test.ts:13-16]()

---

## Global Preload and Setup

The test suite uses a preload script [src/tests/preload.ts:1-51]() to configure the environment before any tests run. This is configured in `bunfig.toml`.

Key preload responsibilities:
1. **Custom SQLite for macOS**: Detects Homebrew-installed SQLite to support `sqlite-vec` extension loading [src/tests/preload.ts:13-27]().
2. **Network Isolation**: Deletes `OPENROUTER_API_KEY` to prevent accidental real LLM calls during tests [src/tests/preload.ts:33-36]().
3. **Deterministic Encryption**: Sets a fixed `SECRETS_ENCRYPTION_KEY` for consistent database decryption in tests [src/tests/preload.ts:38-42]().
4. **Database Templating**: Initializes a `:memory:` database, runs all migrations, and serializes it into `__testMigrationTemplate`. Test suites can restore from this template instantly [src/tests/preload.ts:44-51]().

**Sources:** [src/tests/preload.ts:1-51](), [bunfig.toml]()

---

## Test Execution Flow

### Overall Test Lifecycle

```mermaid
sequenceDiagram
    participant Bun as "Bun Test Runner"
    participant Preload as "src/tests/preload.ts"
    participant Suite as "Test Suite"
    participant DB as "SQLite Database"
    participant Server as "HTTP Test Server"
    
    Bun->>Preload: Run preload script
    Preload->>DB: initDb(":memory:")
    Preload->>Preload: Serialize DB to __testMigrationTemplate
    
    Bun->>Suite: Load test file
    Suite->>Suite: beforeAll hook
    Suite->>DB: Restore from template OR clean old DB
    Suite->>Server: Spawn server (Bun.spawn or node:http)
    
    loop For each test
        Bun->>Suite: Execute test
        Suite->>Server: HTTP request (fetch)
        Server->>DB: Query/modify data
        Suite->>Suite: expect() assertions
    end
    
    Suite->>Suite: afterAll hook
    Suite->>Server: Kill process / close server
    Suite->>DB: Delete test database files
```

**Sources:** [src/tests/rest-api.test.ts:202-240](), [src/tests/http-api-integration.test.ts:91-141](), [src/tests/preload.ts:44-51]()

---

## Database Isolation

Each test suite creates its own SQLite database to prevent interference. In integration tests, `Bun.spawn` is used to launch the server with a specific `DATABASE_PATH` environment variable [src/tests/http-api-integration.test.ts:103-118]().

### Database Cleanup Pattern

[src/tests/http-api-integration.test.ts:91-101]() demonstrates the cleanup pattern for SQLite WAL mode:

```typescript
try {
  await unlink(TEST_DB_PATH);
} catch {}
try {
  await unlink(`${TEST_DB_PATH}-wal`);
} catch {}
try {
  await unlink(`${TEST_DB_PATH}-shm`);
} catch {}
```

This ensures that the main database file and its sidecar Write-Ahead Log files are removed between runs.

**Sources:** [src/tests/http-api-integration.test.ts:91-101](), [src/tests/rest-api.test.ts:202-209]()

---

## HTTP Test Server Implementation

### Minimal Handler vs. Full Integration

The codebase uses two patterns for HTTP testing:

1.  **Mock Handler**: A minimal Node.js `http.createServer` using a custom `handleRequest` function that calls `src/be/db.ts` functions directly [src/tests/rest-api.test.ts:33-177]().
2.  **Full Integration**: Spawning the actual production entrypoint `src/http.ts` using `Bun.spawn` [src/tests/http-api-integration.test.ts:103-118]().

```mermaid
graph LR
    subgraph "Mock Pattern (rest-api.test.ts)"
        MockServer["node:http Server"] --> Handler["handleRequest()"]
        Handler --> DBFuncs["src/be/db.ts Functions"]
    end
    
    subgraph "Integration Pattern (http-api-integration.test.ts)"
        BunSpawn["Bun.spawn('src/http.ts')"] --> RealServer["Full HTTP API Layer"]
        RealServer --> DB["SQLite DB"]
    end
```

### Request Handler Pattern

[src/tests/rest-api.test.ts:31-171]() shows the mock handler structure:

```typescript
async function handleRequest(
  req: { method: string; url: string; headers: { get: (key: string) => string | null } },
  _body: string,
): Promise<{ status: number; body: unknown }>
```

The handler matches the method and path to specific endpoint logic, calling database functions like `getAgentById` [src/be/db.ts:5]().

**Sources:** [src/tests/rest-api.test.ts:33-177](), [src/tests/http-api-integration.test.ts:103-118]()

---

## Structural Consistency Linting

The project uses `konsistent` for structural linting, ensuring that the codebase adheres to architectural rules (e.g., preventing certain imports between layers).

This is configured in `konsistent.json` and executed via `bun run lint:structure` [package.json]().

Key checks include:
- **DB Boundary**: Ensuring the worker and API layers interact with the database correctly [scripts/check-db-boundary.sh]().
- **API Key Boundary**: Preventing leakage of sensitive environment access [scripts/check-api-key-boundary.sh]().
- **Dependency Graph**: Using `dependency-cruiser` to enforce the worker/API boundary [package.json]().

**Sources:** [.github/workflows/ci.yml:41-45](), [.github/workflows/merge-gate.yml:127-164]()

---

## Continuous Integration (CI)

The CI pipeline is split into several workflows:

1.  **CI Workflow (`ci.yml`)**: Runs on every push to `main`. Executes `bun run lint`, `bun run tsc:check`, and `bun test` [ci.yml:1-67]().
2.  **Merge Gate (`merge-gate.yml`)**: Runs on Pull Requests. It uses a `detect-changes` job to conditionally run linting, tests, or Docker builds based on modified files [merge-gate.yml:14-102]().
3.  **Docker & Deploy (`docker-and-deploy.yml`)**: Handles building and publishing Docker images for both `server` and `worker` architectures (amd64/arm64) [docker-and-deploy.yml:1-191]().

**Sources:** [.github/workflows/ci.yml:1-67](), [.github/workflows/merge-gate.yml:1-185](), [.github/workflows/docker-and-deploy.yml:1-191]()

---

## Running Tests

### Commands

| Command | Description |
|---------|-------------|
| `bun test` | Run the standard test suite |
| `bun test --timeout 10000` | Run tests with an extended timeout (used in CI) [ci.yml:66-66]() |
| `bun run lint` | Run the Biome linter [ci.yml:35-36]() |
| `bun run lint:structure` | Run structural consistency checks [ci.yml:41-45]() |
| `bun run tsc:check` | Run TypeScript type checking [ci.yml:38-39]() |

### Environment Variables for Tests

Tests often require specific environment variables to bypass external integrations:
- `CAPABILITIES`: Sets enabled features (e.g., `core,messaging,memory`) [src/tests/http-api-integration.test.ts:110-110]().
- `API_KEY`: Configures the bearer token for API authentication [src/tests/http-api-integration.test.ts:109-109]().
- `DATABASE_PATH`: Points the system to the test-specific SQLite file [src/tests/http-api-integration.test.ts:108-108]().

**Sources:** [src/tests/http-api-integration.test.ts:103-118](), [.github/workflows/ci.yml:66-66]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.docker.example](.env.docker.example)
- [.github/workflows/helm-publish.yml](.github/workflows/helm-publish.yml)
- [DEPLOYMENT.md](DEPLOYMENT.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.worker](Dockerfile.worker)
- [api-entrypoint.sh](api-entrypoint.sh)
- [bun.lock](bun.lock)
- [charts/agent-swarm/.helmignore](charts/agent-swarm/.helmignore)
- [charts/agent-swarm/README.md](charts/agent-swarm/README.md)
- [charts/agent-swarm/templates/NOTES.txt](charts/agent-swarm/templates/NOTES.txt)
- [charts/agent-swarm/templates/_helpers.tpl](charts/agent-swarm/templates/_helpers.tpl)
- [charts/agent-swarm/templates/agent-fs-deployment.yaml](charts/agent-swarm/templates/agent-fs-deployment.yaml)
- [charts/agent-swarm/templates/agent-fs-pvc.yaml](charts/agent-swarm/templates/agent-fs-pvc.yaml)
- [charts/agent-swarm/templates/agent-fs-secret.yaml](charts/agent-swarm/templates/agent-fs-secret.yaml)
- [charts/agent-swarm/templates/agent-fs-service.yaml](charts/agent-swarm/templates/agent-fs-service.yaml)
- [charts/agent-swarm/templates/api-service.yaml](charts/agent-swarm/templates/api-service.yaml)
- [charts/agent-swarm/templates/configmap.yaml](charts/agent-swarm/templates/configmap.yaml)
- [charts/agent-swarm/values.yaml](charts/agent-swarm/values.yaml)
- [docker-compose.example.yml](docker-compose.example.yml)
- [docker-compose.local.yml](docker-compose.local.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs-site/content/docs/(documentation)/guides/deployment.mdx](docs-site/content/docs/(documentation)/guides/deployment.mdx)
- [prek.toml](prek.toml)
- [runbooks/docker-images.md](runbooks/docker-images.md)
- [scripts/e2e-docker-provider.ts](scripts/e2e-docker-provider.ts)
- [scripts/seed.default.json](scripts/seed.default.json)
- [scripts/seed.ts](scripts/seed.ts)
- [scripts/sync-chart-version.ts](scripts/sync-chart-version.ts)
- [src/scripts-runtime/executors/native.ts](src/scripts-runtime/executors/native.ts)
- [src/tests/scripts-http.test.ts](src/tests/scripts-http.test.ts)
- [src/tests/scripts-runtime.test.ts](src/tests/scripts-runtime.test.ts)
- [src/tests/update-schedule-mcp-tool.test.ts](src/tests/update-schedule-mcp-tool.test.ts)
- [src/tools/schedules/delete-schedule.ts](src/tools/schedules/delete-schedule.ts)
- [src/tools/schedules/run-schedule-now.ts](src/tools/schedules/run-schedule-now.ts)

</details>



This document provides a technical guide for building and deploying agent containers within the `agent-swarm` ecosystem. It covers the multi-stage Docker build process for both the API and Worker containers, volume architecture, environment configuration, and deployment patterns using Docker Compose and Helm.

## Container Architecture Overview

The system is split into two primary container types:
1.  **API Container (`Dockerfile`)**: A minimal Debian-based image running the compiled Bun binary for the HTTP API, SQLite database, and Model Context Protocol (MCP) server.
2.  **Worker Container (`Dockerfile.worker`)**: A heavy, feature-complete Ubuntu-based environment containing the agent runtime, multiple LLM harnesses (Claude, Pi, Codex), and a full development toolchain.

### Natural Language to Code Entity Mapping

| System Concept | Code Entity / File | Role |
| :--- | :--- | :--- |
| **API Entrypoint** | [api-entrypoint.sh:1-57]() | Handles Archil mounts and starts the HTTP server. |
| **Worker Entrypoint** | [docker-entrypoint.sh:1-353]() | Restores credentials, PM2 services, and initializes workspaces. |
| **API Binary** | [Dockerfile:63-64]() | Compiled from `src/http.ts`. |
| **Worker Binary** | [Dockerfile.worker:27-28]() | Compiled from `src/cli.tsx`. |
| **Service Registry** | [src/be/db.ts:144-164]() | Database schema for PM2 services managed by agents. |

Sources: [Dockerfile:1-151](), [Dockerfile.worker:1-158](), [docker-entrypoint.sh:1-353]()

---

## API Container Deployment

The API container serves as the brain of the swarm, hosting the task queue and agent registry.

### Multi-Stage Build Strategy
The API build uses a `builder` stage to bundle dependencies and compile the TypeScript source into a standalone binary.

```mermaid
graph TD
    subgraph "Stage 1: Builder (oven/bun)"
        A["src/http.ts"] --> B["bun build --compile"]
        C["src/scripts-runtime/eval-harness.ts"] --> D["bun build (Bundle JS)"]
        E["node_modules/typescript/lib"] --> F["Stage .d.ts files"]
    end
    subgraph "Stage 2: Runtime (debian:bookworm-slim)"
        G["agent-swarm-api binary"]
        H["scripts-runtime bundles"]
        I["typescript-lib/*.d.ts"]
        J["sqlite-vec native extension"]
    end
    B --> G
    D --> H
    F --> I
```

**Key Implementation Details:**
*   **Virtual Filesystem Workaround**: Because `bun --compile` uses a virtual filesystem (`$bunfs`) that subprocesses cannot access, the script runtime and standard libraries are pre-bundled into real `.js` files on disk [Dockerfile:26-45]().
*   **TypeScript Definitions**: To support script type-checking at runtime, the image includes real copies of `lib.*.d.ts` and `zod` declaration files [Dockerfile:47-61]().
*   **Native Extensions**: The `sqlite-vec` extension (`vec0.so`) is copied to the real filesystem as `dlopen` cannot load from the Bun virtual filesystem [Dockerfile:101-105]().

Sources: [Dockerfile:1-151]()

---

## Worker Container Deployment

The Worker container is designed to be a "Headless Agent Environment." It is based on Ubuntu 24.04 to ensure compatibility with complex development tools.

### Pre-installed Toolchain
The worker includes a comprehensive suite of tools to allow agents to perform engineering tasks:
*   **Languages**: Node.js 22.x, Python 3 (with pip/venv), Bun [Dockerfile.worker:44-65]().
*   **VCS**: Git, Git-LFS, GitHub CLI (`gh`), GitLab CLI (`glab`) [Dockerfile.worker:53-78]().
*   **Databases**: PostgreSQL 16 client/server, SQLite3, Redis [Dockerfile.worker:57-71]().
*   **AI Harnesses**: Claude CLI, Pi-mono CLI, and Codex CLI [Dockerfile.worker:110-144]().

### Credential Materialization Flow
The `docker-entrypoint.sh` script handles the critical "boot-triage" phase, where it attempts to restore credentials from the API's `swarm_config` store.

```mermaid
sequenceDiagram
    participant Worker as "docker-entrypoint.sh"
    participant API as "API (/api/config/resolved)"
    participant Disk as "Local Filesystem"

    Worker->>API: GET ?key=anthropic_api_key (Bearer API_KEY)
    API-->>Worker: { "value": "sk-ant-..." }
    Worker->>Disk: Export ANTHROPIC_API_KEY
    
    Note over Worker: Codex OAuth Materialization
    Worker->>API: GET ?key=codex_oauth_0
    API-->>Worker: { "value": "{\"access_token\":...}" }
    Worker->>Disk: Write /home/worker/.codex/auth.json
```

Sources: [docker-entrypoint.sh:45-123](), [Dockerfile.worker:1-158]()

---

## Docker Compose Configuration

The recommended way to deploy a full swarm is using `docker-compose.example.yml`.

### Volume Architecture
Persistence is handled through named volumes to ensure agent state and database records survive container restarts.

| Volume Name | Container Path | Purpose |
| :--- | :--- | :--- |
| `swarm_api` | `/app` | SQLite DB (`agent-swarm-db.sqlite`) and encryption keys [docker-compose.example.yml:58-59](). |
| `swarm_logs` | `/logs` | Shared log storage for all agents [docker-compose.example.yml:115](). |
| `swarm_shared` | `/workspace/shared` | Cross-agent collaboration space [docker-compose.example.yml:116](). |
| `swarm_lead` | `/workspace/personal` | Private workspace for the lead agent [docker-compose.example.yml:117](). |

### Graceful Shutdown
The Compose file specifies `stop_grace_period: 60s` [docker-compose.example.yml:24](). This allows the `agent-swarm` process to receive a `SIGTERM`, pause active tasks, and store progress in the database before the container is killed.

Sources: [docker-compose.example.yml:1-250](), [DEPLOYMENT.md:32-164]()

---

## Environment Variables Reference

### API Configuration
*   **`API_KEY`**: The master secret for the swarm. Used for Bearer auth between workers and API [docker-compose.example.yml:27]().
*   **`SECRETS_ENCRYPTION_KEY_FILE`**: Path to the 32-byte base64 key used for AES-256-GCM encryption of sensitive `swarm_config` rows [docker-compose.example.yml:40]().

### Worker Configuration
*   **`AGENT_ID`**: A stable UUID. Must be unique per worker and persist across restarts to enable task resume [docker-compose.example.yml:135]().
*   **`AGENT_ROLE`**: Set to `lead` for the coordinator or `worker` for executors [docker-compose.example.yml:94]().
*   **`TEMPLATE_ID`**: The seed profile to use on the first boot (e.g., `official/coder`) [docker-compose.example.yml:138]().
*   **`HARNESS_PROVIDER`**: Selects the LLM harness (`claude`, `pi`, `codex`, `opencode`, `devin`) [docker-entrypoint.sh:20]().

Sources: [docker-compose.example.yml:26-152](), [docker-entrypoint.sh:19-98]()

---

## Helm Chart Deployment

For Kubernetes environments, the `charts/agent-swarm` directory provides a Helm chart.

### Chart Components
*   **API Deployment**: Runs the API container with a PersistentVolumeClaim (PVC) for the SQLite database.
*   **Agent Workspaces**: Uses a shared PVC (e.g., `agent-fs-pvc.yaml`) to allow agents to share files under `/workspace/shared`.
*   **ConfigMaps**: Stores non-sensitive configuration like `MCP_BASE_URL` and `SWARM_URL`.

Sources: [charts/agent-swarm/templates/api-service.yaml](), [charts/agent-swarm/templates/agent-fs-pvc.yaml]()

---

## Deployment Maintenance

### Database Backups
Since the system uses SQLite, backups are performed by copying the database file from the `swarm_api` volume.

```bash
docker run --rm -v swarm_api:/app -v $(pwd):/backup alpine \
  cp /app/agent-swarm-db.sqlite /backup/agent-swarm-db-$(date +%F).sqlite
```

### Seeding for Testing
For staging environments, the `scripts/seed.ts` script can be used to populate the database with realistic agents, tasks, and channels [scripts/seed.ts:10-17]().

Sources: [DEPLOYMENT.md:136-140](), [scripts/seed.ts:1-17]()

---

# Page: Evals Framework

# Evals Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [evals/Dockerfile](evals/Dockerfile)
- [evals/README.md](evals/README.md)
- [evals/configs/aa.test.ts](evals/configs/aa.test.ts)
- [evals/configs/aa.ts](evals/configs/aa.ts)
- [evals/configs/index.test.ts](evals/configs/index.test.ts)
- [evals/configs/index.ts](evals/configs/index.ts)
- [evals/scenarios/delegation-chain.ts](evals/scenarios/delegation-chain.ts)
- [evals/scenarios/index.ts](evals/scenarios/index.ts)
- [evals/scenarios/orchestration-scenarios.test.ts](evals/scenarios/orchestration-scenarios.test.ts)
- [evals/scenarios/orchestration-utils.ts](evals/scenarios/orchestration-utils.ts)
- [evals/scenarios/scenarios.test.ts](evals/scenarios/scenarios.test.ts)
- [evals/scenarios/script-authoring.ts](evals/scenarios/script-authoring.ts)
- [evals/scenarios/structured-output-adherence.ts](evals/scenarios/structured-output-adherence.ts)
- [evals/scenarios/tool-routing.ts](evals/scenarios/tool-routing.ts)
- [evals/scenarios/workflow-authoring.ts](evals/scenarios/workflow-authoring.ts)
- [evals/src/api/server-auth.test.ts](evals/src/api/server-auth.test.ts)
- [evals/src/api/server.ts](evals/src/api/server.ts)
- [evals/src/cli.ts](evals/src/cli.ts)
- [evals/src/cost/model-alias.test.ts](evals/src/cost/model-alias.test.ts)
- [evals/src/cost/pricing.test.ts](evals/src/cost/pricing.test.ts)
- [evals/src/cost/recompute.test.ts](evals/src/cost/recompute.test.ts)
- [evals/src/logs-parser-ui.test.ts](evals/src/logs-parser-ui.test.ts)
- [evals/src/registry.ts](evals/src/registry.ts)
- [evals/src/runner/index.ts](evals/src/runner/index.ts)
- [evals/src/runner/orphaned-runs.test.ts](evals/src/runner/orphaned-runs.test.ts)
- [evals/src/types.ts](evals/src/types.ts)
- [evals/ui/src/App.tsx](evals/ui/src/App.tsx)
- [evals/ui/src/api.ts](evals/ui/src/api.ts)
- [evals/ui/src/lib/check-descriptions.ts](evals/ui/src/lib/check-descriptions.ts)
- [evals/ui/src/logs-parser/adapters.ts](evals/ui/src/logs-parser/adapters.ts)
- [evals/ui/src/pages/RunDetailsPage.tsx](evals/ui/src/pages/RunDetailsPage.tsx)
- [evals/ui/src/pages/ScenariosPage.tsx](evals/ui/src/pages/ScenariosPage.tsx)
- [evals/ui/src/pages/Transcript.tsx](evals/ui/src/pages/Transcript.tsx)
- [evals/ui/src/pages/run-details.css](evals/ui/src/pages/run-details.css)
- [evals/ui/src/pages/scenarios.css](evals/ui/src/pages/scenarios.css)
- [evals/ui/src/pages/transcript.css](evals/ui/src/pages/transcript.css)
- [evals/ui/src/styles.css](evals/ui/src/styles.css)

</details>



The Evals Framework is a specialized evaluation harness designed to test agent capabilities across a **scenario × harness-config matrix**. It orchestrates real swarm stacks within isolated **E2B sandboxes**, executes complex multi-agent workflows, and grades the results using a combination of deterministic checks, LLM judges, and agentic judges.

## Architecture and Execution Flow

The framework operates by creating a matrix of "Attempts". Each attempt represents a single cell in the matrix (one scenario run with one specific configuration) [evals/README.md:9-9]().

### The Attempt Lifecycle

1.  **Boot Phase**: Orchestrates a fresh stack using E2B. It creates one sandbox for the Swarm API and one sandbox per roster member (worker agents) [evals/README.md:11-11]().
2.  **Seed Phase**: Executes optional shell commands or database migrations in the worker sandboxes to prepare the environment [evals/README.md:12-12]().
3.  **Run Phase**: Creates the scenario's tasks within the swarm and polls for terminal status or timeout [evals/README.md:13-13]().
4.  **Grade Phase**: Runs deterministic checks (e.g., file existence, task completion) and invokes judges [evals/README.md:14-14]().
5.  **Persist Phase**: Collects artifacts including flattened transcripts, raw session logs (`session-logs.jsonl`), and worker filesystem captures [evals/README.md:15-15]().
6.  **Teardown Phase**: Kills all associated sandboxes to prevent resource leakage [evals/README.md:16-16]().

### Code Entity Space: Execution Logic
The following diagram maps the logical execution phases to the primary classes and functions in the `evals/src` directory.

Title: Eval Execution Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Eval Run"]
        B["Provision Sandboxes"]
        C["Execute Scenario"]
        D["Grade Results"]
    end

    subgraph "Code Entity Space"
        direction LR
        A --> EXEC["executeRun() [evals/src/runner/index.ts]"]
        EXEC --> BOOT["bootStack() [evals/src/swarm/sandbox.ts]"]
        BOOT --> E2B["E2B Sandbox API"]
        
        EXEC --> SEED["sandboxExec() [evals/src/swarm/sandbox.ts]"]
        
        EXEC --> TASK["SwarmClient.createTask() [evals/src/swarm/client.ts]"]
        
        EXEC --> JUDGE["runChecks() [evals/src/judge/deterministic.ts]"]
        JUDGE --> LLM["judgeWithLlm() [evals/src/judge/llm.ts]"]
        LLM --> AGENTIC["judgeAgentic() [evals/src/judge/agentic.ts]"]
    end
```
Sources: [evals/src/runner/index.ts:24-51](), [evals/src/swarm/sandbox.ts:43-47](), [evals/src/swarm/client.ts:30-40](), [evals/src/judge/deterministic.ts:16-16](), [evals/src/judge/llm.ts:23-23](), [evals/src/judge/agentic.ts:15-15]().

## Grading and Judges

Grading is multi-layered, moving from simple boolean logic to complex agentic verification.

### Deterministic Checks
These are synchronous, code-based assertions that verify the state of the sandbox or the task outcome without using an LLM. Common checks include verifying if a specific file was created or if a task status is "completed" [evals/README.md:14-14]().

### LLM Judges
An LLM (configured via `judge-model`) processes the flattened transcript of the agent's session and provides a verdict based on a natural language rubric [evals/README.md:14-14](). The default judge model is often a high-reasoning model like `deepseek/deepseek-v4-pro` [evals/src/api/server.ts:54-54]().

### Agentic Judges
The most advanced grading tier. An agentic judge is an AI SDK tool-loop that has live access to the sandbox where the evaluation took place [evals/README.md:14-14]().
*   **Capabilities**: It can call `run_command`, `read_file`, and `api_get` to inspect the actual environment state [evals/README.md:14-14]().
*   **Verdict**: It must explicitly call `submit_verdict` to finalize the grade [evals/README.md:14-14]().
*   **Fallback**: If the agentic judge fails to submit a verdict, the system falls back to the LLM judge results [evals/README.md:14-14]().

Sources: [evals/README.md:14-14](), [evals/src/api/server.ts:54-54]().

## Data Management and Persistence

The framework uses a **Turso** (libsql) database for storing run metadata, attempt results, and analytics [evals/README.md:3-3]().

### Artifacts
The framework captures a comprehensive set of artifacts for every attempt to ensure debuggability:
*   **Transcript**: A chat-style view parsed from session logs [evals/README.md:57-57]().
*   **Harness Sessions**: Raw files from the worker (e.g., `.claude/projects/*.jsonl` for Claude Code) [evals/README.md:15-15]().
*   **Session Costs**: Raw cost rows and token totals per member [evals/README.md:15-15]().
*   **Log Tails**: Combined output from the API and worker entrypoints [evals/README.md:15-15]().

### Code Entity Space: API and UI Integration
The UI interacts with the backend via a structured REST API.

Title: Evals UI Data Flow
```mermaid
graph LR
    subgraph "Frontend [evals/ui/src]"
        UI["RunDetailsPage.tsx"]
        API_C["api.ts (request)"]
    end

    subgraph "Backend [evals/src/api]"
        SRV["server.ts"]
        DBQ["queries.ts"]
    end

    UI -->|"getRun(id)"| API_C
    API_C -->|"GET /api/runs/:id"| SRV
    SRV -->|"getRun(db, id)"| DBQ
    DBQ -->|"SQL Query"| TURSO[("Turso DB")]
```
Sources: [evals/ui/src/api.ts:98-100](), [evals/src/api/server.ts:10-18](), [evals/ui/src/pages/RunDetailsPage.tsx:18-20]().

## Configuration and Scenarios

### Scenario Authoring
Scenarios are defined as `Scenario` objects that specify the roster of agents, the tasks to be performed, and the grading criteria [evals/src/types.ts:65-65]().
*   **Fixtures**: Scenarios can use SQL dump fixtures to seed the database. These must be **INSERT-only** to avoid schema conflicts with the live migrations [evals/src/runner/index.ts:80-88]().
*   **Validation**: The framework validates fixtures for forbidden content like `CREATE TABLE` or seeding the `agents` table directly [evals/src/runner/index.ts:114-132]().

### Harness Configurations
Configurations define the runtime environment for the agents, including the provider (Claude, Pi, Codex, OpenCode) and model overrides [evals/configs/index.test.ts:5-5]().
*   **Naming Convention**: IDs follow a frozen pattern: `{provider}-{model-name}` [evals/configs/index.test.ts:5-5]().
*   **Benchmark Integration**: Configurations are mapped to **Artificial Analysis** (AA) benchmarks to provide context on intelligence indices and latency [evals/configs/aa.ts:6-12]().

Sources: [evals/src/types.ts:65-65](), [evals/src/runner/index.ts:80-132](), [evals/configs/index.test.ts:5-5](), [evals/configs/aa.ts:6-12]().

## Infrastructure and Deployment

### E2B Sandbox Management
The framework relies on E2B for secure, isolated execution.
*   **Orphan Cleanup**: Every run starts by "sweeping" leaked sandboxes from previous interrupted runs using metadata markers [evals/README.md:21-21]().
*   **Graceful Shutdown**: The runner handles `SIGINT` and `SIGTERM` by stopping new attempts and attempting to tear down active sandboxes [evals/README.md:22-22]().

### Deployment
The eval service is deployed as a standalone Docker container [evals/Dockerfile:1-41]().
*   **Authentication**: Protected by `EVALS_API_KEY`. If set, all `/api/*` routes require a Bearer token [evals/README.md:63-63]().
*   **Concurrency**: Controlled by `EVALS_MAX_CONCURRENT_RUNS` to prevent resource exhaustion on the host [evals/README.md:69-71]().

Sources: [evals/README.md:21-22](), [evals/Dockerfile:1-41](), [evals/README.md:63-71]().

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/api-reference/api-keys.mdx](docs-site/content/docs/api-reference/api-keys.mdx)
- [src/artifact-sdk/browser-sdk.ts](src/artifact-sdk/browser-sdk.ts)
- [src/artifact-sdk/index.ts](src/artifact-sdk/index.ts)
- [src/artifact-sdk/localtunnel.d.ts](src/artifact-sdk/localtunnel.d.ts)
- [src/artifact-sdk/port.ts](src/artifact-sdk/port.ts)
- [src/artifact-sdk/server.ts](src/artifact-sdk/server.ts)
- [src/artifact-sdk/tunnel.ts](src/artifact-sdk/tunnel.ts)
- [src/be/migrations/028_api_key_tracking.sql](src/be/migrations/028_api_key_tracking.sql)
- [src/be/migrations/095_api_key_rate_limit_windows.sql](src/be/migrations/095_api_key_rate_limit_windows.sql)
- [src/commands/artifact.ts](src/commands/artifact.ts)
- [src/http/api-keys.ts](src/http/api-keys.ts)
- [src/tests/api-key-tracking.test.ts](src/tests/api-key-tracking.test.ts)
- [src/tests/artifact-sdk.test.ts](src/tests/artifact-sdk.test.ts)
- [src/tests/codex-rate-limit-parse.test.ts](src/tests/codex-rate-limit-parse.test.ts)
- [src/tests/rate-limit-event.test.ts](src/tests/rate-limit-event.test.ts)
- [src/utils/credentials.test.ts](src/utils/credentials.test.ts)
- [src/utils/credentials.ts](src/utils/credentials.ts)
- [src/utils/pretty-print.ts](src/utils/pretty-print.ts)
- [ui/src/pages/api-keys/page.tsx](ui/src/pages/api-keys/page.tsx)

</details>



This page provides an overview of the advanced and experimental capabilities within the `agent-swarm` platform. These features extend the core agent orchestration logic with robust credential management, interactive web content delivery, and experimental payment/authentication modules.

For detailed implementation guides, refer to the following child pages:
*   **[Credential and API Key Management](#15.1)** — Deep dive into the credential pool system, rate-limit tracking, and rotation logic.
*   **[Artifact SDK and Pages](#15.2)** — Technical details on serving agent-generated web content and using the Browser SDK.
*   **[x402 Payments and SSO](#15.3)** — Documentation for the experimental micropayment module and OIDC-based SSO.

---

## Credential Pool System

The platform implements a sophisticated credential management system designed to handle large-scale agent operations across multiple LLM providers. Instead of single static keys, the system supports **Credential Pools**: comma-separated lists of API keys or OAuth tokens provided via environment variables [src/utils/credentials.ts:4-11]().

### Key Features
*   **Provider-Aware Selection**: The system filters available credentials based on the active harness provider (e.g., `claude`, `pi`, `codex`) [src/utils/credentials.ts:24-30]().
*   **Rate-Limit Awareness**: The `selectCredential` function prioritizes indices that are not currently marked as rate-limited in the database [src/utils/credentials.ts:110-151]().
*   **Usage Tracking**: Every key usage is recorded in the `api_key_status` table, tracking total usage counts and cost aggregation [src/http/api-keys.ts:18-38]().
*   **Telemetry Integration**: The system parses provider-specific error messages (such as Codex "Try again at..." messages) to automatically calculate and enforce cooldown periods [src/tests/codex-rate-limit-parse.test.ts:9-17]().

### Code Mapping: Credential Space
The following diagram bridges the environment configuration to the internal selection logic.

**Credential Selection Flow**
```mermaid
graph TD
    ENV["Environment Variables (e.g., ANTHROPIC_API_KEY)"] -- "Comma-separated string" --> SC["selectCredential() in src/utils/credentials.ts"]
    SC -- "Filters by" --> DB_AVAIL["getAvailableKeyIndices() in src/be/db.ts"]
    DB_AVAIL -- "Checks" --> DB_TABLE["api_key_status table"]
    SC -- "Returns" --> CS["CredentialSelection Object"]
    CS -- "Used by" --> RUNNER["Agent Runner / Harness"]
```
Sources: [src/utils/credentials.ts:110-162](), [src/be/db.ts:10-16](), [src/http/api-keys.ts:93-111]()

For details, see [Credential and API Key Management](#15.1).

---

## Artifact SDK and Pages

The **Artifact SDK** allows agents to generate and serve interactive web content (HTML/JS/JSON) directly from their execution environment. This is achieved through a combination of local tunneling and a specialized Browser SDK.

### Components
*   **Artifact Server**: A Hono-based server instance created via `createArtifactServer` that manages static file serving or custom Hono apps [src/artifact-sdk/server.ts:48-53]().
*   **Localtunnel Integration**: Automatically exposes local artifact ports to the public internet via secure subdomains, registered in the system's service registry [src/artifact-sdk/server.ts:132-159]().
*   **Browser SDK**: A client-side library (`SwarmSDK`) injected into artifacts at `/@swarm/sdk.js` that allows the web content to communicate back to the Swarm API via a secure proxy [src/artifact-sdk/server.ts:56-59](), [src/tests/artifact-sdk.test.ts:61-84]().

### Artifact Management CLI
Users can manage artifacts using the `agent-swarm artifact` command:
*   `serve`: Launches a directory or script as an artifact [src/commands/artifact.ts:45-71]().
*   `list`: Queries the service registry for active public URLs [src/commands/artifact.ts:141-185]().
*   `stop`: Tears down the server and closes the tunnel [src/commands/artifact.ts:193-248]().

**Artifact Infrastructure Architecture**
```mermaid
graph LR
    subgraph "Agent Container"
        AS["createArtifactServer()"]
        H["Hono App / Static Files"]
        SDK["/@swarm/sdk.js"]
    end
    subgraph "Network"
        LT["localtunnel / Tunnel"]
        PROXY["/@swarm/api/* Proxy"]
    end
    subgraph "External"
        USER["Browser / Dashboard"]
        MCP["MCP / Swarm API"]
    end

    AS --> H
    H --> SDK
    AS -- "Registers" --> LT
    LT -- "Exposes" --> USER
    SDK -- "Calls" --> PROXY
    PROXY -- "Forwards to" --> MCP
```
Sources: [src/artifact-sdk/server.ts:48-93](), [src/commands/artifact.ts:12-23](), [src/tests/artifact-sdk.test.ts:98-108]()

For details, see [Artifact SDK and Pages](#15.2).

---

## Experimental Features

The platform includes several experimental modules currently in development or early-access status.

### x402 Payments
The `x402` module implements an experimental micropayment system for handling `HTTP 402 Payment Required` responses. It supports:
*   **Pluggable Signers**: Support for Openfort and viem-based Ethereum signers.
*   **Spending Tracker**: Monitoring agent expenditure against defined budgets.

### SSO and OAuth
*   **SSO Add-on**: Support for `oauth2-proxy` integration to provide OIDC-compliant authentication for the dashboard and API.
*   **Codex OAuth**: Specialized handling for OpenAI Codex OAuth tokens within the credential pool, including token storage and refresh logic [src/utils/credentials.ts:9-30]().

For details, see [x402 Payments and SSO](#15.3).

---
**Sources:**
* [src/utils/credentials.ts:1-162]()
* [src/artifact-sdk/server.ts:1-180]()
* [src/commands/artifact.ts:1-250]()
* [src/http/api-keys.ts:1-190]()
* [src/tests/artifact-sdk.test.ts:1-113]()

---

# Page: Credential and API Key Management

# Credential and API Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/api-reference/api-keys.mdx](docs-site/content/docs/api-reference/api-keys.mdx)
- [docs-site/content/docs/api-reference/oauth.mdx](docs-site/content/docs/api-reference/oauth.mdx)
- [src/be/migrations/028_api_key_tracking.sql](src/be/migrations/028_api_key_tracking.sql)
- [src/be/migrations/095_api_key_rate_limit_windows.sql](src/be/migrations/095_api_key_rate_limit_windows.sql)
- [src/http/api-keys.ts](src/http/api-keys.ts)
- [src/http/oauth-locks.ts](src/http/oauth-locks.ts)
- [src/providers/codex-oauth/auth-json-fs.ts](src/providers/codex-oauth/auth-json-fs.ts)
- [src/providers/codex-oauth/auth-json.ts](src/providers/codex-oauth/auth-json.ts)
- [src/providers/codex-oauth/storage.ts](src/providers/codex-oauth/storage.ts)
- [src/tests/api-key-tracking.test.ts](src/tests/api-key-tracking.test.ts)
- [src/tests/codex-oauth-storage.test.ts](src/tests/codex-oauth-storage.test.ts)
- [src/tests/script-connections.test.ts](src/tests/script-connections.test.ts)
- [src/tests/swarm-config-reserved-keys.test.ts](src/tests/swarm-config-reserved-keys.test.ts)
- [src/tools/credential-bindings/tool.ts](src/tools/credential-bindings/tool.ts)
- [src/tools/script-connections/tool.ts](src/tools/script-connections/tool.ts)
- [src/tools/swarm-config/delete-config.ts](src/tools/swarm-config/delete-config.ts)
- [src/tools/swarm-config/index.ts](src/tools/swarm-config/index.ts)
- [src/tools/swarm-config/set-config.ts](src/tools/swarm-config/set-config.ts)
- [src/utils/credentials.test.ts](src/utils/credentials.test.ts)
- [src/utils/credentials.ts](src/utils/credentials.ts)
- [src/utils/pretty-print.ts](src/utils/pretty-print.ts)
- [ui/src/pages/api-keys/page.tsx](ui/src/pages/api-keys/page.tsx)

</details>



The Agent Swarm platform implements a robust credential management system designed for multi-agent environments. This system handles pooled API keys, automated rate-limit tracking, secure OAuth storage for specific providers like Codex, and a flexible binding system for third-party service integrations used by the scripts runtime.

## Credential Pool System

The platform supports "Credential Pools," where multiple API keys or OAuth tokens for a single provider are stored as comma-separated values in environment variables [src/utils/credentials.ts:4-11](). This allows the swarm to rotate through keys to maximize throughput and bypass individual rate limits.

### Key Selection Logic
When an agent or runner requires a credential, the `selectCredential` function handles the logic of picking an appropriate key from the pool [src/utils/credentials.ts:110-162]().

1.  **Filtering by Provider**: The system maps environment variables to specific harness providers (e.g., `ANTHROPIC_API_KEY` is used by `claude` and `pi` harnesses) [src/utils/credentials.ts:24-30]().
2.  **Model-Aware Selection**: For providers like `opencode` or `pi`, the system detects if a model is routed through a proxy (indicated by a slash in the model name, e.g., `google/gemini-3-flash`). If so, it excludes direct keys like `OPENAI_API_KEY` to prevent authentication errors [src/utils/credentials.ts:57-65]().
3.  **Rate-Limit Awareness**: If availability data exists in the database, the system prioritizes keys that are not currently marked as rate-limited [src/utils/credentials.ts:134-143](). If all keys are limited, it performs a "best-effort" random selection [src/utils/credentials.ts:144-147]().

### Data Flow: Credential Resolution
The following diagram illustrates how raw environment variables are transformed into active credentials for an agent task.

**Credential Selection Flow**
```mermaid
graph TD
    ENV["process.env (Comma-separated)"] --> RPC["resolveCredentialPools()"]
    RPC --> SEL["selectCredential()"]
    SEL --> DB_AVAIL["getAvailableKeyIndices()"]
    DB_AVAIL -.-> DB[("SQLite: api_key_status")]
    SEL --> RES["CredentialSelection Object"]
    RES --> TASK["AgentTask Record (keySuffix stored)"]
    RES --> INJECT["Injected into Runner Environment"]
```
Sources: [src/utils/credentials.ts:110-162](), [src/be/db.ts:10-16]() (referenced via `getKeyStatuses` logic).

## API Key Tracking and Rate Limits

The system maintains a real-time status of every key used in the swarm via the `api_key_status` table. This tracking enables key rotation and usage reporting.

### Telemetry Endpoints
Agents and runners report key health via specific HTTP endpoints:
*   **Usage Reporting**: `POST /api/keys/report-usage` records that a specific key (identified by its last 5 characters) was used for a task [src/http/api-keys.ts:18-38]().
*   **Rate Limit Reporting**: `POST /api/keys/report-rate-limit` marks a key as unusable until a specified timestamp [src/http/api-keys.ts:40-60]().
*   **Window Telemetry**: `POST /api/keys/report-rate-limit-windows` captures detailed provider-emitted headers (e.g., remaining tokens, reset times) [src/http/api-keys.ts:71-91]().

### Database Entities
| Entity Name | Code Identifier | Role |
| :--- | :--- | :--- |
| **Key Status** | `api_key_status` (Table) | Stores status (`available`, `rate_limited`), suffix, and usage counts. |
| **Usage Recorder** | `recordKeyUsage` | Increments usage count and associates keys with task IDs. |
| **Rate Limit Marker** | `markKeyRateLimited` | Sets the `rate_limited_until` timestamp for a specific key. |

Sources: [src/http/api-keys.ts:18-188](), [src/be/db.ts:158-181]() (referenced via test file assertions).

## Codex OAuth Storage

The Codex harness requires specialized OAuth management because OpenAI rotates refresh tokens on every exchange. To prevent "token family" revocations in a multi-agent environment, the swarm uses a centralized storage and locking mechanism.

### Storage Strategy
*   **Slots**: Credentials are stored in "slots" (e.g., `codex_oauth_0`, `codex_oauth_1`) within the `swarm_config` table [src/providers/codex-oauth/storage.ts:33-45]().
*   **Materialization**: Before a Codex task runs, the runner fetches the valid OAuth material and writes it to `~/.codex/auth.json` inside the agent's container [src/providers/codex-oauth/auth-json.ts:73-89]().
*   **Refresh Locks**: To prevent two agents from refreshing the same slot simultaneously, the system uses a distributed lock via the `/api/oauth/refresh-locks` endpoint.

Sources: [src/providers/codex-oauth/storage.ts:1-110](), [src/providers/codex-oauth/auth-json.ts:1-53]().

## Credential Bindings Tool

For the scripts runtime, the platform provides a `credential-bindings` tool. This allows Lead agents to map internal configuration keys to external host permissions.

### Implementation Details
The tool, registered via `registerCredentialBindingsTool`, manages the `script_credential_bindings` table [src/tools/credential-bindings/tool.ts:36-47]().

*   **Egress Control**: Bindings define `allowedHosts`. Scripts can only perform `fetch` operations to these hosts if they use the correct placeholder [src/tools/credential-bindings/tool.ts:163-179]().
*   **Placeholder Substitution**: Config keys (e.g., `STRIPE_API_KEY`) are referenced in scripts using placeholders like `[REDACTED:STRIPE_API_KEY]`. The runtime replaces these with the actual secret only during the network request [src/tools/credential-bindings/tool.ts:181-192]().
*   **Scope**: Bindings can be `global`, `agent`-specific, or `repo`-specific [src/tools/credential-bindings/tool.ts:149-161]().

**Binding Management Entity Mapping**
```mermaid
classDiagram
    class McpTool["credential-bindings (Tool)"] {
        +action: list | upsert | disable
        +configKey: string
        +allowedHosts: string[]
    }
    class DbFunction["src/be/script-connections.ts"] {
        +upsertCredentialBinding()
        +listRelationalCredentialBindings()
    }
    class ScriptRuntime["src/scripts-runtime/credential-broker.ts"] {
        +placeholderForConfigKey()
        +buildScriptCredentialBindings()
    }
    McpTool --> DbFunction : Calls
    DbFunction --> ScriptRuntime : Validates with
```
Sources: [src/tools/credential-bindings/tool.ts:1-200](), [src/be/script-connections.ts:1-10]().

## Credentials UI Panel

The Web Dashboard provides a dedicated "API Keys" page for monitoring the credential pool [ui/src/pages/api-keys/page.tsx:159-160]().

### Features
*   **Status Monitoring**: Real-time view of which keys are `AVAILABLE` or `RATE LIMITED` [ui/src/pages/api-keys/page.tsx:47-58]().
*   **Usage Stats**: Displays total usage counts and aggregated costs per key [ui/src/pages/api-keys/page.tsx:212-214]().
*   **Manual Intervention**: Administrators can manually clear a rate limit status if a key is known to be healthy again [ui/src/pages/api-keys/page.tsx:191-210]().
*   **Renaming**: Pooled keys can be given human-friendly names (e.g., "Primary Production Key") to distinguish them from the raw suffix [ui/src/pages/api-keys/page.tsx:177-189]().

Sources: [ui/src/pages/api-keys/page.tsx:1-220]().

---

# Page: Artifact SDK and Pages

# Artifact SDK and Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/artifact-sdk/browser-sdk.ts](src/artifact-sdk/browser-sdk.ts)
- [src/artifact-sdk/index.ts](src/artifact-sdk/index.ts)
- [src/artifact-sdk/localtunnel.d.ts](src/artifact-sdk/localtunnel.d.ts)
- [src/artifact-sdk/port.ts](src/artifact-sdk/port.ts)
- [src/artifact-sdk/server.ts](src/artifact-sdk/server.ts)
- [src/artifact-sdk/tunnel.ts](src/artifact-sdk/tunnel.ts)
- [src/commands/artifact.ts](src/commands/artifact.ts)
- [src/http/pages-public.ts](src/http/pages-public.ts)
- [src/tests/artifact-sdk.test.ts](src/tests/artifact-sdk.test.ts)
- [src/tests/codex-rate-limit-parse.test.ts](src/tests/codex-rate-limit-parse.test.ts)
- [src/tests/pages-authed-mode.test.ts](src/tests/pages-authed-mode.test.ts)
- [src/tests/pages-public-html.test.ts](src/tests/pages-public-html.test.ts)
- [src/tests/pages-public-json-redirect.test.ts](src/tests/pages-public-json-redirect.test.ts)
- [src/tests/rate-limit-event.test.ts](src/tests/rate-limit-event.test.ts)
- [ui/src/pages/pages/[id]/page.tsx](ui/src/pages/pages/[id]/page.tsx)
- [ui/src/pages/pages/page.tsx](ui/src/pages/pages/page.tsx)

</details>



The **Artifact SDK and Pages** system provides a mechanism for agents to generate, serve, and persist interactive web content. It consists of two primary layers: a **Runtime SDK** for serving dynamic local content via secure tunnels, and a **DB-backed Pages system** for persisting HTML/JSON artifacts that are rendered within the Swarm dashboard.

## System Architecture and Data Flow

The system bridges the gap between an agent's local execution environment (where it might run a web server) and the end-user's browser.

### Artifact vs. Page Lifecycle
*   **Artifacts**: Transient or long-running web servers started by agents (e.g., a React dev server or a Hono API). These are exposed via `localtunnel` and registered in the Service Registry [src/artifact-sdk/server.ts:141-162]().
*   **Pages**: Persistent records in the SQLite database containing HTML or JSON content. They are created via MCP tools and served through a dedicated public proxy that handles authentication and SDK injection [src/http/pages-public.ts:1-22]().

### Entity Association Diagram
This diagram associates high-level system concepts with the specific code entities that implement them.

"Artifact and Pages Entity Map"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Web Server"]
        B["Static Report"]
        C["Public URL"]
        D["Secure Access"]
    end

    subgraph "Code Entity Space"
        A --> E["createArtifactServer (src/artifact-sdk/server.ts)"]
        B --> F["handlePagesPublic (src/http/pages-public.ts)"]
        C --> G["createTunnel (src/artifact-sdk/tunnel.ts)"]
        D --> H["extractAndVerifyCookie (src/utils/page-session.ts)"]
        
        E --> I["ArtifactServer Interface"]
        F --> J["Page (src/types.ts)"]
    end
```
**Sources:** [src/artifact-sdk/server.ts:48-119](), [src/http/pages-public.ts:2-31](), [src/utils/page-session.ts:29-29]()

## Artifact SDK

The Artifact SDK allows agents to spin up web servers that are automatically proxied to the outside world. This is primarily managed via the `agent-swarm artifact` CLI command [src/commands/artifact.ts:12-23]().

### Core Components
1.  **`createArtifactServer`**: The factory function that initializes a Hono-based server, sets up static file serving or app routing, and establishes a `localtunnel` [src/artifact-sdk/server.ts:48-180]().
2.  **Port Management**: `getAvailablePort` ensures servers start on free ephemeral ports [src/artifact-sdk/port.ts:1-30]().
3.  **Tunneling**: Integration with `localtunnel` provides a public URL (e.g., `https://agent-name-artifact.loca.lt`) even when running inside restricted environments like Docker [src/artifact-sdk/tunnel.ts:1-20]().

### Artifact Proxying and Auth
Artifacts served via the SDK include a built-in API proxy at `/@swarm/api/*`. This allows the `Browser SDK` to communicate with the Swarm's main MCP server without the client needing to manage bearer tokens. The proxy automatically injects the `Authorization` and `X-Agent-ID` headers [src/artifact-sdk/server.ts:66-93]().

**Sources:** [src/artifact-sdk/server.ts:9-24](), [src/commands/artifact.ts:29-42](), [src/artifact-sdk/port.ts:1-30]()

## The Pages System

Pages are DB-backed artifacts (stored in the `pages` table) that support different authentication modes: `public`, `authed` (cookie-based), and `password` [src/http/pages-public.ts:8-18]().

### Public Pages Handler (`pages-public.ts`)
The `handlePagesPublic` function manages the serving of these artifacts. A critical feature is the **SDK Injection**:
*   **`injectBrowserSdk`**: Automatically inserts `BROWSER_SDK_JS` and `SWARM_UI_JS` into the `<head>` of any served HTML page [src/http/pages-public.ts:140-151]().
*   **Default Styles**: Injects a base CSS theme (Space Grotesk font, Tailwind CDN, and dark mode variables) to ensure agent-generated content looks consistent with the Swarm UI [src/http/pages-public.ts:93-138]().

### Browser SDK (`window.swarmSdk`)
The injected `BROWSER_SDK_JS` provides a domain-grouped API for the page to interact with the Swarm.

| Domain | Capabilities |
| :--- | :--- |
| `tasks` | Create, list, and update task progress [src/artifact-sdk/browser-sdk.ts:60-65]() |
| `agents` | Query agent status and profiles [src/artifact-sdk/browser-sdk.ts:67-70]() |
| `memory` | Search and rate memories [src/artifact-sdk/browser-sdk.ts:79-84]() |
| `kv` | Scoped key-value storage for the specific page [src/artifact-sdk/browser-sdk.ts:114-124]() |

**Sources:** [src/http/pages-public.ts:35-66](), [src/artifact-sdk/browser-sdk.ts:23-133]()

## UI Rendering and Security

The Swarm dashboard renders pages within a sandboxed `<iframe>`.

### Data Flow: Page Launch to Render
"Page Launch and Iframe Security Flow"
```mermaid
sequenceDiagram
    participant U as User Browser
    participant S as Swarm SPA (React)
    participant A as API Server
    participant P as Public Page Route (/p/:id)

    U->>S: Navigates to /pages/:id
    S->>A: fetchPageMetadataWithLaunchRetry()
    A-->>S: Returns 401 (Missing Cookie)
    S->>A: POST /api/pages/:id/launch (with Bearer)
    A-->>S: 204 (Sets page_session cookie)
    S->>U: Renders iframe src=/p/:id
    U->>P: GET /p/:id (Sends cookie)
    P->>U: Returns HTML + Injected SDK
```

### Security Measures
*   **Sandbox**: Iframes use `sandbox="allow-scripts allow-forms allow-same-origin allow-popups"` but omit `allow-top-navigation` to prevent redirect attacks [ui/src/pages/pages/[id]/page.tsx:143-155]().
*   **Cookie Gating**: `authed` pages require a `page_session` JWT signed with `PAGE_SESSION_SECRET`. The cookie is scoped to a specific `pageId` to prevent cross-page access [src/utils/page-session.ts:29-29](), [src/tests/pages-authed-mode.test.ts:134-149]().
*   **Content Security Policy (CSP)**: The server issues CSP headers that allow-list common visualization CDNs (e.g., jsdelivr, unpkg) while restricting frame ancestors to the configured `APP_URL` [src/tests/pages-public-html.test.ts:72-101]().

**Sources:** [ui/src/pages/pages/[id]/page.tsx:96-123](), [src/http/pages-public.ts:19-22](), [src/tests/pages-authed-mode.test.ts:109-132]()

---

# Page: x402 Payments and SSO

# x402 Payments and SSO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.docker.example](.env.docker.example)
- [docker-compose.example.yml](docker-compose.example.yml)
- [docker-compose.local.yml](docker-compose.local.yml)
- [docs-site/content/docs/api-reference/api-keys.mdx](docs-site/content/docs/api-reference/api-keys.mdx)
- [scripts/e2e-docker-provider.ts](scripts/e2e-docker-provider.ts)
- [src/be/migrations/028_api_key_tracking.sql](src/be/migrations/028_api_key_tracking.sql)
- [src/be/migrations/095_api_key_rate_limit_windows.sql](src/be/migrations/095_api_key_rate_limit_windows.sql)
- [src/http/api-keys.ts](src/http/api-keys.ts)
- [src/tests/api-key-tracking.test.ts](src/tests/api-key-tracking.test.ts)
- [src/utils/credentials.test.ts](src/utils/credentials.test.ts)
- [src/utils/credentials.ts](src/utils/credentials.ts)
- [src/utils/pretty-print.ts](src/utils/pretty-print.ts)
- [ui/src/pages/api-keys/page.tsx](ui/src/pages/api-keys/page.tsx)

</details>



This section documents the experimental x402 micropayment module for handling HTTP 402 (Payment Required) responses and the Single Sign-On (SSO) integration. It details the credential pooling system, API key rotation, and the infrastructure for tracking provider-emitted rate limits and costs.

## Credential Pooling and Rotation

The system implements a sophisticated credential pooling mechanism to support high-throughput multi-agent operations. Credentials (API keys or OAuth tokens) can be provided as comma-separated lists in environment variables defined in `CREDENTIAL_POOL_VARS` [src/utils/credentials.ts:4-11]().

### Data Flow: Credential Selection

When a task is initiated, the system selects an appropriate credential based on the harness provider and the specific model being used.

1.  **Filtering**: The `getModelAwareCredentialVars` function filters available environment variables. For instance, if using `opencode` or `pi` with a model string containing a slash (indicating an OpenRouter route), `OPENAI_API_KEY` is excluded to prevent authentication against the wrong endpoint [src/utils/credentials.ts:57-65]().
2.  **Selection**: `selectCredential` picks a key from the pool. It prioritizes indices that are not currently marked as rate-limited in the database [src/utils/credentials.ts:110-130]().
3.  **Fallback**: If all keys in a pool are rate-limited, the system performs a best-effort random selection and sets the `isRateLimitFallback` flag [src/utils/credentials.ts:144-147]().

### Code Entity Mapping: Credential Logic

The following diagram maps the logical selection process to specific code entities and database interactions.

**Diagram: Credential Selection and Tracking Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Select API Key"] --> B["Check Rate Limits"]
        B --> C["Execute Task"]
        C --> D["Record Usage"]
    end

    subgraph "Code Entity Space"
        direction TB
        E["selectCredential()"] -- "queries" --> F["getAvailableKeyIndices()"]
        F -- "SELECT FROM" --> G["api_key_status"]
        E -- "returns" --> H["CredentialSelection"]
        H -- "triggers" --> I["recordKeyUsage()"]
        I -- "INSERT/UPDATE" --> G
        I -- "sets" --> J["agent_tasks.credentialKeySuffix"]
    end

    E -.-> A
    F -.-> B
    I -.-> D
```
Sources: [src/utils/credentials.ts:110-162](), [src/be/db.ts:10-16](), [src/be/migrations/028_api_key_tracking.sql:2-32]()

## API Key Status Tracking

The `api_key_status` table tracks the health and lifecycle of pooled credentials without storing the full secret material. It uses the last 5 characters of the key (`keySuffix`) as a non-sensitive identifier [src/be/migrations/028_api_key_tracking.sql:6-7]().

### Key Metrics and States
| Field | Description | Source |
| :--- | :--- | :--- |
| `status` | Either `available` or `rate_limited`. | [src/be/migrations/028_api_key_tracking.sql:14]() |
| `rateLimitedUntil` | ISO timestamp indicating when a key can be reused. | [src/be/migrations/028_api_key_tracking.sql:15-16]() |
| `rateLimitWindows` | JSON blob containing provider-specific telemetry (utilization, resets). | [src/be/migrations/095_api_key_rate_limit_windows.sql:5]() |
| `totalUsageCount` | Cumulative number of tasks served by this specific key. | [src/be/migrations/028_api_key_tracking.sql:21]() |

### Rate Limit Telemetry
The system supports recording granular rate-limit window telemetry emitted by providers (e.g., Anthropic's five-hour window). This is handled via the `report-rate-limit-windows` endpoint [src/http/api-keys.ts:71-91]().

Sources: [src/be/migrations/028_api_key_tracking.sql:1-32](), [src/http/api-keys.ts:18-111]()

## SSO and Identity

The repository supports SSO integration primarily through `oauth2-proxy` and OIDC configuration.

### Identity Management
Agents are assigned a stable `AGENT_ID` (UUID) to ensure identity persistence across restarts, which is critical for task resumption and session logging [docker-compose.example.yml:90-91](). 

### SSO Data Flow
The system utilizes `CLAUDE_CODE_OAUTH_TOKEN` or `CODEX_OAUTH` for authenticated agent operations [src/utils/credentials.ts:4-11](). The dashboard provides a UI for managing these identities and viewing associated costs per key [ui/src/pages/api-keys/page.tsx:159-161]().

**Diagram: SSO and API Key Management Architecture**
```mermaid
graph LR
    subgraph "External Providers"
        OP["OAuth/OIDC Provider"]
        AP["Anthropic/OpenAI/OpenRouter"]
    end

    subgraph "Agent Swarm API Server"
        H["handleApiKeys()"]
        R["route-def"]
        DB[("SQLite: api_key_status")]
    end

    subgraph "Agent Runtime"
        W["Worker Container"]
        S["selectCredential()"]
    end

    OP -- "OAuth Token" --> W
    W -- "Uses" --> S
    S -- "Polls" --> H
    H -- "Reads/Writes" --> DB
    W -- "API Requests" --> AP
    AP -- "429 Rate Limit" --> W
    W -- "reportRateLimit()" --> H
```
Sources: [src/http/api-keys.ts:192-211](), [src/utils/credentials.ts:110-130](), [docker-compose.example.yml:131-136]()

## HTTP API Reference for Payments/Keys

The following endpoints manage the x402/Credential state:

*   `POST /api/keys/report-usage`: Records that a specific key suffix was used for a task [src/http/api-keys.ts:18-38]().
*   `POST /api/keys/report-rate-limit`: Marks a key as unusable until a specific time [src/http/api-keys.ts:40-60]().
*   `GET /api/keys/available`: Returns non-rate-limited indices for a specific pool [src/http/api-keys.ts:93-111]().
*   `GET /api/keys/costs`: Aggregates cost data across all keys for financial tracking [src/http/api-keys.ts:131-145]().

Sources: [src/http/api-keys.ts:1-189](), [docs-site/content/docs/api-reference/api-keys.mdx:9]()

---

# Page: Glossary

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