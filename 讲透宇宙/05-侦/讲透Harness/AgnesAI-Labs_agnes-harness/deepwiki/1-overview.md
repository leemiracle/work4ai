<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/assets/architecture.svg](docs/assets/architecture.svg)
- [docs/assets/architecture.zh-CN.svg](docs/assets/architecture.zh-CN.svg)
- [docs/assets/readme/ale-leaderboard.png](docs/assets/readme/ale-leaderboard.png)
- [docs/assets/readme/trailer.webp](docs/assets/readme/trailer.webp)
- [docs/assets/readme/trailer.zh-CN.webp](docs/assets/readme/trailer.zh-CN.webp)
- [docs/develop/architecture.md](docs/develop/architecture.md)
- [docs/develop/architecture.zh-CN.md](docs/develop/architecture.zh-CN.md)
- [docs/guide/mhs.md](docs/guide/mhs.md)
- [docs/guide/mhs.zh-CN.md](docs/guide/mhs.zh-CN.md)
- [docs/maintainers/maintenance.md](docs/maintainers/maintenance.md)
- [docs/maintainers/maintenance.zh-CN.md](docs/maintainers/maintenance.zh-CN.md)
- [docs/maintainers/verification.md](docs/maintainers/verification.md)
- [docs/maintainers/verification.zh-CN.md](docs/maintainers/verification.zh-CN.md)
- [package.json](package.json)
- [packages/cli/test/boot-budget.test.ts](packages/cli/test/boot-budget.test.ts)
- [packages/cli/test/dbh-m14-package-profile.test.ts](packages/cli/test/dbh-m14-package-profile.test.ts)
- [tools/bench-ledger-write.ts](tools/bench-ledger-write.ts)
- [tools/public-docs/render-architecture.mjs](tools/public-docs/render-architecture.mjs)

</details>



Agnes Harness (AGH) is a pluggable agent framework built for Forward Deployed Engineering (FDE)—deeply integrating AI models, business tools, task states, and user interfaces into verifiable, deployable software [README.md:1-36](). AGH bridges the gap between raw LLM capabilities and enterprise production environments through a unified runtime architecture [README.md:74-88]().

For installation, local workspace setup, and CLI prompt modes, see [Getting Started](#1.1). For an in-depth breakdown of the daemon, host, core kernel, and worker flow, see [System Architecture](#1.2). For details on profiles, presets, and provider accounts, see [Configuration Reference](#1.3).

Sources: `README.md:1-36`, `README.md:74-88`

---

## The Brain, Cerebellum, Memory, and Body Model

AGH organizes its architecture around four distinct conceptual roles that map directly to underlying runtime packages and execution modules [README.md:74-87]():

*   **LLM (Brain)**: Handles request comprehension, reasoning, and action proposals via configured AI provider adapters [README.md:80-82]().
*   **Jev (Cerebellum)**: Manages structured decisions, routing, and execution coordination alongside the agent loop [README.md:83]().
*   **Harness (Memory)**: Preserves session history, execution logs, task state, and reusable methods in Skills, while also governing tool execution [README.md:84]().
*   **MHS (Body)**: Connects physical devices and sensor feeds via AgnesHub, allowing tasks to read physical states and request device actions [README.md:85]().

Sources: `README.md:74-87`

---

## Conceptual to Code Entity Mapping

The following diagram bridges natural language functional concepts to concrete package directories and source symbols within the monorepo.

Title: Conceptual Roles to Code Entity Space

```mermaid
graph TD
    Brain["Brain: LLM Providers"] --> AIModule["packages/ai/src"]
    Cerebellum["Cerebellum: Routing & Decisions"] --> CoreLoop["packages/core/src/step/session.ts"]
    Memory["Memory: Harness & Ledger"] --> CoreLog["packages/core/src/log"]
    Body["Body: MHS Device Protocol"] --> MhsPkg["packages/mhs/README.md"]
    Runtime["Execution Foundation"] --> HostAssemble["packages/host/src/assemble.ts"]
    Runtime --> DaemonSup["packages/daemon/src/supervisor/supervisor.ts"]
```

Sources: `docs/develop/architecture.zh-CN.md:17-22`, `docs/develop/architecture.zh-CN.md:104`

---

## Monorepo Layout and Core Packages

Agnes Harness is structured as a pnpm monorepo managed under Node.js (`>=24.10`) [package.json:1-8](). The codebase is partitioned into distinct packages handling core logic, host bindings, application servers, SDKs, and user interfaces.

| Package Path | Primary Responsibility |
| --- | --- |
| `packages/core` | Event-sourced agent loop, step machine, tool execution policies, subagents [docs/develop/architecture.zh-CN.md:21-61] |
| `packages/host` | Workspace binding, adapters, storage, configuration service, sandboxing [docs/develop/architecture.zh-CN.md:60-64] |
| `packages/daemon` | Unified app server, RPC methods, process supervision, worker pool [docs/develop/architecture.zh-CN.md:59-60] |
| `packages/ai` | AI provider adapters, pi adapter, registry, usage accounting [docs/develop/architecture.zh-CN.md:19] |
| `packages/sdk` | Client SDKs, TypeScript protocol schemas, session bindings [docs/develop/architecture.zh-CN.md:58] |
| `packages/web` | Browser workbench, shell, region slots, composer, timeline renderer [docs/develop/architecture.zh-CN.md:57] |
| `packages/cli` | Command-line interface, bootstrap routing, doctor, terminal UI [docs/develop/architecture.zh-CN.md:57] |

Sources: `package.json:1-8`, `docs/develop/architecture.zh-CN.md:17-64`

---

## End-to-End Request Flow

The following diagram details the runtime path from client interaction through the daemon supervisor, worker host assembly, and core kernel execution.

Title: End-to-End Runtime Architecture

```mermaid
graph LR
    Client["CLI / Web Workbench"] -->|WebSocket / HTTP| Daemon["packages/daemon"]
    Daemon -->|Worker Link| Worker["packages/worker-runtime"]
    Worker -->|Cordis Context| Host["packages/host/src/assemble.ts"]
    Host -->|Kernel Initialization| Core["packages/core"]
    Core -->|Model Inference| Provider["packages/ai"]
    Core -->|Controlled Execution| Sandbox["packages/base/src/sandbox-shell.ts"]
    Core -->|Append-Only Events| Ledger["packages/core/src/log"]
```

Sources: `docs/develop/architecture.zh-CN.md:28-43`, `docs/develop/architecture.zh-CN.md:92-104`

---

## Child Pages Navigation

For further technical depth, proceed to the following child sections:
*   [Getting Started](#1.1) — Installation, `agh serve`, CLI prompt modes, `AGH_HOME`, and local scripts.
*   [System Architecture](#1.2) — Daemon flows, host assembly, core kernel loop, and worker integration.
*   [Configuration Reference](#1.3) — Profiles, configuration schemas, provider credentials, and environment settings.

Sources: `README.md:20-21`, `README.md:98`

---

