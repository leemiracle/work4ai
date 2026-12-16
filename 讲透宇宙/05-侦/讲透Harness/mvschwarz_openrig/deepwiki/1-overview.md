<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [context7.json](context7.json)
- [docs/as-built/README.md](docs/as-built/README.md)
- [docs/as-built/architecture.md](docs/as-built/architecture.md)
- [docs/as-built/architecture/adapters-and-runtimes.md](docs/as-built/architecture/adapters-and-runtimes.md)
- [docs/as-built/architecture/agent-spec-and-startup.md](docs/as-built/architecture/agent-spec-and-startup.md)
- [docs/as-built/architecture/architecture-rules-and-event-system.md](docs/as-built/architecture/architecture-rules-and-event-system.md)
- [docs/as-built/architecture/daemon-core.md](docs/as-built/architecture/daemon-core.md)
- [docs/as-built/architecture/lifecycle-snapshot-restore.md](docs/as-built/architecture/lifecycle-snapshot-restore.md)
- [docs/as-built/architecture/packaging-bootstrap-bundles.md](docs/as-built/architecture/packaging-bootstrap-bundles.md)
- [docs/as-built/architecture/plugin-agent-image-context-pack.md](docs/as-built/architecture/plugin-agent-image-context-pack.md)
- [docs/as-built/architecture/transport-and-transcripts.md](docs/as-built/architecture/transport-and-transcripts.md)
- [docs/as-built/cli-reference.md](docs/as-built/cli-reference.md)
- [docs/as-built/codemap.md](docs/as-built/codemap.md)
- [docs/as-built/frontmatter-schema.md](docs/as-built/frontmatter-schema.md)
- [docs/reference/agent-spec.md](docs/reference/agent-spec.md)
- [docs/reference/agent-startup-guide.md](docs/reference/agent-startup-guide.md)
- [docs/reference/edge-types.md](docs/reference/edge-types.md)
- [docs/reference/getting-started.md](docs/reference/getting-started.md)
- [docs/reference/help.md](docs/reference/help.md)
- [docs/reference/rig-spec.md](docs/reference/rig-spec.md)
- [docs/reference/rosters.md](docs/reference/rosters.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/setup.ts](packages/cli/src/commands/setup.ts)
- [packages/cli/test/setup-output.test.ts](packages/cli/test/setup-output.test.ts)
- [packages/cli/test/setup.test.ts](packages/cli/test/setup.test.ts)
- [packages/daemon/assets/onboarding/02-self-and-competent-action.md](packages/daemon/assets/onboarding/02-self-and-competent-action.md)
- [packages/daemon/assets/skills/rigs/SKILL.md](packages/daemon/assets/skills/rigs/SKILL.md)
- [packages/daemon/package.json](packages/daemon/package.json)
- [packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md](packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md)
- [packages/daemon/specs/rigs/launch/kernel/culture/CULTURE.md](packages/daemon/specs/rigs/launch/kernel/culture/CULTURE.md)
- [packages/ui/package.json](packages/ui/package.json)
- [scripts/check-first-run-references.mjs](scripts/check-first-run-references.mjs)
- [scripts/check-first-run-references.test.mjs](scripts/check-first-run-references.test.mjs)
- [skills/rigs/SKILL.md](skills/rigs/SKILL.md)

</details>



OpenRig is a local control plane designed for managing multi-agent coding topologies—composed of rigs, pods, seats, and sessions—built around a Hono-powered HTTP/WebSocket daemon, SQLite persistence, tmux terminal multiplexing, and multiple client interfaces including a CLI, a terminal UI (TUI), and a React web console [README.md:5-7](), [packages/cli/package.json:5-17](). It transforms disjointed terminal sessions into an organized, persistent, and inspectable software engineering team [README.md:7-8]().

For details on getting set up, see [Getting Started and Setup](#1.1). For workspace organization, see [Repository Layout and Monorepo Packages](#1.2). For core terminology and data domains, see [Core Concepts: Rigs, Pods, Seats, Sessions](#1.3).

```mermaid
graph TD
    subgraph "Clients"
        CLI["CLIClient"]
        TUI["TerminalUI"]
        UI["WebUI"]
    end

    subgraph "ControlPlaneDaemon"
        HonoApp["HonoApp"]
        SQLiteDB["SQLiteDatabase"]
        Schedulers["BackgroundSchedulers"]
    end

    subgraph "RuntimeTransport"
        Tmux["TmuxAdapter"]
        Adapters["RuntimeAdapters"]
    end

    CLI -->|HTTP/WS| HonoApp
    TUI -->|HTTP/WS| HonoApp
    UI -->|HTTP/WS| HonoApp
    HonoApp --> SQLiteDB
    HonoApp --> Schedulers
    HonoApp --> Tmux
    Tmux --> Adapters
```
Sources: [README.md:5-8](), [packages/cli/package.json:28-37](), [packages/daemon/package.json:79-88]()

## System Architecture and Component Mapping

The system relies on a clean separation between client distribution (`@openrig/cli`, `@openrig/tui`, `@openrig/ui`) and the core orchestration engine housed inside the daemon and package libraries [package.json:7-12](). 

```mermaid
graph LR
    subgraph "Natural Language Domain"
        A["Rig Spec Definition"]
        B["Agent Seat Allocation"]
        C["Queue Work Coordination"]
    end

    subgraph "Code Entity Space"
        D["RigSpec & AgentSpec Schema"]
        E["StartupOrchestrator & SeatLifecycleService"]
        F["QueueRepository & Hot-Potato Contract"]
    end

    A --> D
    B --> E
    C --> F
```
Sources: [README.md:5-7](), [package.json:7-12](), [docs/as-built/architecture.md:40-48]()

## Child Pages

- **[Getting Started and Setup](#1.1)** — Installation steps, `rig setup`, preflight verification, workspace initialization, and launching your first rig [docs/reference/getting-started.md:1-118]().
- **[Repository Layout and Monorepo Packages](#1.2)** — Directory structure across `packages/{cli,daemon,tui,ui}` and root build configurations [package.json:7-12]().
- **[Core Concepts: Rigs, Pods, Seats, Sessions](#1.3)** — Domain vocabulary, bindings, occupant tenures, and the structural relationship between multi-agent entities [README.md:5-7]().

Sources: [README.md:5-7](), [package.json:7-12](), [docs/reference/getting-started.md:1-118]()

---

