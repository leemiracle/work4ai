<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 1 QM Overview · fetched 2026-11-13 -->

# QM Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [adrs/.gitkeep](adrs/.gitkeep)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/portal/src/proxy.ts](plugins/portal/src/proxy.ts)
- [src/api/deps.ts](src/api/deps.ts)
- [src/api/routes/admin.ts](src/api/routes/admin.ts)
- [src/api/user-scoped-routes.ts](src/api/user-scoped-routes.ts)
- [src/index.ts](src/index.ts)
- [src/wiring.ts](src/wiring.ts)
- [test/pi-dependency-security.test.ts](test/pi-dependency-security.test.ts)

</details>



QM is a multiplayer agent harness designed for organizational work, providing isolated workspaces for individuals and teams within a shared infrastructure [README.md:3-24](). Unlike single-user personal assistants, QM focuses on scoped collaboration where each person, Slack channel, or project room maintains its own distinct memory, file system, keychain, and durable sandbox environment [README.md:17-24](). 

The system is harness-agnostic, supporting multiple agent execution backends including Pi, OpenCode, Codex, and Claude Code [README.md:25-28](). It integrates natively with Slack and provides a comprehensive Web UI and administrative surface built over a headless core [README.md:29-37](), [README.md:75-88]().

For deeper technical coverage, see the child pages:
- [Getting Started & Local Development](#1.1)
- [Repository Structure & Contribution Guidelines](#1.2)

### System Architecture

QM uses a headless core architecture (`src/index.ts`) where the central Fastify API server and orchestrator are decoupled from user presentation layers (plugins) and isolated execution environments [README.md:75-88](), [src/index.ts:5-40]().

Title: "QM High-Level Component Relationship"
```mermaid
graph TD
  subgraph "User Surfaces (plugins/)"
    SLACK["Slack Plugin (\"plugins/slack/\")"]
    WEB["Web UI (\"plugins/web-ui/\")"]
    ADMIN["Admin Plugin (\"plugins/admin/\")"]
  end

  subgraph "Core Runtime (src/)"
    CORE["Fastify Server (\"src/api/server.ts\")"]
    ORCH["Orchestrator (\"src/core/orchestrator.ts\")"]
    WIRING["Wiring Layer (\"src/wiring.ts\")"]
    CORE --- ORCH
    CORE --- WIRING
  end

  subgraph "Execution & Storage"
    SBX["Sandbox (\"src/sandbox/sandbox.ts\")"]
    DB[("Postgres DB (\"src/persistence/\")")]
  end

  SLACK <-->|HTTP/API| CORE
  WEB <-->|HTTP/API| CORE
  ADMIN <-->|HTTP/API| CORE
  ORCH <--> SBX
  WIRING <--> DB
```
Sources: [README.md:52-88](), [src/index.ts:5-40](), [src/wiring.ts:1-141]()

### Key Concepts

* **Scopes:** The fundamental unit of isolation. Scopes can be personal, channel-based, or team-wide. Every turn, memory entry, and file operation resolves to a specific `ScopeId` [README.md:31-34](), [src/wiring.ts:89-93]().
* **Durable Sandboxes:** Every scope has an isolated execution environment where tools are installed and state persists across turns. Code execution happens via sandboxed shell processes [README.md:77-81]().
* **Security Postures:** Organizations configure a security posture—**Strict** (manual approval per tool call), **Auto** (content screening), or **Dangerous** (no screening)—which limits agent autonomy [README.md:95-111]().
* **Skills:** Agent capabilities are packaged as skills that can be shared across scopes via grants or promoted to the organization [README.md:37-39]().

Title: "Core-to-Sandbox Execution Flow"
```mermaid
sequenceDiagram
    participant U as User (Slack/Web)
    participant C as Orchestrator ("src/core/orchestrator.ts")
    participant H as Harness ("src/harness/harness.ts")
    participant S as Sandbox ("src/sandbox/sandbox.ts")

    U->>C: Submit Turn Request
    C->>H: Dispatch Model Turn
    H-->>C: Request Tool Execution
    C->>S: Run Command in Sandbox
    S-->>C: Return Output
    C->>H: Feed Result to Model
    H-->>C: Final Response
    C->>U: Deliver Transcript
```
Sources: [README.md:75-88](), [src/index.ts:5-40]()

### Repository Organization

QM is organized as a monorepo separating core runtime logic from plugins, CLI tooling, and deployment manifests [README.md:89-94](), [package.json:1-123]().

| Directory | Purpose |
| :--- | :--- |
| `src/` | Headless core runtime, orchestrator, state stores, and Fastify server [README.md:58-62](), [src/index.ts:5-40]() |
| `plugins/` | Optional extensions (`slack`, `web-ui`, `admin`, `portal`, `chassis`) [README.md:81-88](), [plugins/portal/src/proxy.ts:1-25]() |
| `cli/` | `@yc-software/qm` tooling for initialization, preflight, and deployment [package.json:68-83]() |
| `deploy/` | Infrastructure deployment stacks and organization layers [README.md:145-148]() |
| `test/` | Unit, integration, and end-to-end test suites [package.json:20-40]() |

Sources: [README.md:89-94](), [package.json:20-123](), [plugins/portal/src/proxy.ts:1-25]()

---

## Detailed Documentation

For deeper technical coverage, see the following child pages:

- **[Getting Started & Local Development](#1.1)** — How to run QM locally, configure the environment, use the dev-instance tooling (`scripts/dev`), the supervisor daemon, Slack pool, and canary verification.
- **[Repository Structure & Contribution Guidelines](#1.2)** — Monorepo layout (`src/`, `plugins/`, `cli/`, `deploy/`, `porter/`, `skills-seed/`, `scripts/`, `test/`), coding conventions, private fork model, and the core vs. layer boundary.

---

