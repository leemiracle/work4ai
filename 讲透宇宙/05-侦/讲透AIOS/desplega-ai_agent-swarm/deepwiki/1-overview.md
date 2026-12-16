<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 1 Overview · fetched 2026-11-16 -->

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

