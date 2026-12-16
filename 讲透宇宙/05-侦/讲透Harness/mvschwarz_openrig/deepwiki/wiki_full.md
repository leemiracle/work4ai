# Page: Overview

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

# Page: Getting Started and Setup

# Getting Started and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/reference/agent-spec.md](docs/reference/agent-spec.md)
- [docs/reference/agent-startup-guide.md](docs/reference/agent-startup-guide.md)
- [docs/reference/edge-types.md](docs/reference/edge-types.md)
- [docs/reference/getting-started.md](docs/reference/getting-started.md)
- [docs/reference/help.md](docs/reference/help.md)
- [docs/reference/rig-spec.md](docs/reference/rig-spec.md)
- [docs/reference/rosters.md](docs/reference/rosters.md)
- [packages/cli/src/commands/config-init-workspace.ts](packages/cli/src/commands/config-init-workspace.ts)
- [packages/cli/src/commands/doctor.ts](packages/cli/src/commands/doctor.ts)
- [packages/cli/src/commands/preflight.ts](packages/cli/src/commands/preflight.ts)
- [packages/cli/src/commands/setup.ts](packages/cli/src/commands/setup.ts)
- [packages/cli/src/provider-auth.ts](packages/cli/src/provider-auth.ts)
- [packages/cli/src/system-preflight.ts](packages/cli/src/system-preflight.ts)
- [packages/cli/src/tmux-health.ts](packages/cli/src/tmux-health.ts)
- [packages/cli/test/doctor-executor.test.ts](packages/cli/test/doctor-executor.test.ts)
- [packages/cli/test/doctor.test.ts](packages/cli/test/doctor.test.ts)
- [packages/cli/test/preflight.test.ts](packages/cli/test/preflight.test.ts)
- [packages/cli/test/setup-doctor-auth.test.ts](packages/cli/test/setup-doctor-auth.test.ts)
- [packages/cli/test/setup-output.test.ts](packages/cli/test/setup-output.test.ts)
- [packages/cli/test/setup.test.ts](packages/cli/test/setup.test.ts)
- [packages/cli/test/workflow-ux.test.ts](packages/cli/test/workflow-ux.test.ts)
- [packages/daemon/assets/onboarding/02-self-and-competent-action.md](packages/daemon/assets/onboarding/02-self-and-competent-action.md)
- [packages/daemon/assets/skills/rigs/SKILL.md](packages/daemon/assets/skills/rigs/SKILL.md)
- [packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md](packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md)
- [packages/daemon/specs/rigs/launch/kernel/culture/CULTURE.md](packages/daemon/specs/rigs/launch/kernel/culture/CULTURE.md)
- [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts](packages/daemon/src/domain/workspace/default-workspace-scaffold.ts)
- [packages/daemon/test/getting-started-narrative-parity.test.ts](packages/daemon/test/getting-started-narrative-parity.test.ts)
- [skills/rigs/SKILL.md](skills/rigs/SKILL.md)

</details>



## Purpose and Scope

This document details the technical implementation and operational data flow required to install, configure, diagnose, and launch OpenRig using the `@openrig/cli` package. It covers system preflight checks, the `rig setup` execution pipeline, runtime configuration disclosures, workspace initialization via `rig init-workspace`, health diagnostics through `rig doctor`, and the first deployment of a managed topology (the starter rig).

Sources: `README.md:1-24` [README.md:1-24](), `docs/reference/getting-started.md:1-50` [docs/reference/getting-started.md:1-50]()

---

## Installation and System Prerequisites

OpenRig requires Node.js (versions 22 or 24; Node.js 22 is recommended on Apple Silicon macOS) and `tmux` running on macOS or Linux [README.md:23](). Native Windows is unsupported, but WSL2 is supported as the standard Windows route [README.md:23](), [docs/reference/getting-started.md:24-26]().

Installation is handled via global package managers:
```bash
npm install -g @openrig/cli
# or via Bun (noting postinstall script restrictions):
bun add -g @openrig/cli
```
[README.md:37-41]()

Before bootstrapping a rig, system prerequisites must be verified in the host shell:
```bash
tmux -V
claude --version
claude auth status
codex --version
codex login status
```
[README.md:55-58]()

Sources: `README.md:21-59` [README.md:21-59](), `docs/reference/getting-started.md:16-30` [docs/reference/getting-started.md:16-30]()

---

## The `rig setup` Orchestration Engine

The `rig setup` command executes a deterministic multi-step setup plan defined in `packages/cli/src/commands/setup.ts` [packages/cli/src/commands/setup.ts:1-177](). It supports two profiles: `core` (essential harness and terminal dependencies) and `full` (adds tools like `jq` and `gh`) [packages/cli/src/commands/setup.ts:38-79]().

### Setup Architecture and Execution Flow

```mermaid
graph TD
  CLI["rig setup command packages/cli/src/commands/setup.ts"] --> RunSetup["runSetup(deps: SetupDeps, opts: SetupOpts)"]
  RunSetup --> ResolveProfile["Determine Profile: core vs full"]
  ResolveProfile --> ExecSteps["Execute SetupStep[] sequence"]
  ExecSteps --> StepBrew["brew (brew --version)"]
  ExecSteps --> StepTmux["tmux_install (tmux -V)"]
  ExecSteps --> StepHerdr["herdr_install & findHerdrCommand()"]
  ExecSteps --> StepHarness["claude_install / codex_install & Auth probes"]
  ExecSteps --> Disclose["Generate RuntimeConfigDisclosure[]"]
  Disclose --> Verify["runDoctorChecks() verification"]
```
Sources: `packages/cli/src/commands/setup.ts:15-114` [packages/cli/src/commands/setup.ts:15-114](), `packages/cli/test/setup.test.ts:87-142` [packages/cli/test/setup.test.ts:87-142]()

### Runtime Configuration Disclosures

During setup, OpenRig discloses which global and project configuration files will be modified or created (`RuntimeConfigDisclosure`) [packages/cli/src/commands/setup.ts:31-47]():
1. **`~/.claude.json`** (`global`, `claude-code`): Pre-trusts managed workspaces and marks Claude onboarding complete [packages/cli/src/commands/setup.ts:85-93]().
2. **`.claude/settings.local.json`** (`project`, `claude-code`): Configures `statusLine` and the `acceptEdits` floor fragment [packages/cli/src/commands/setup.ts:94-100]().
3. **`.mcp.json`** (`project`, `claude-code`): Applies selected Claude MCP runtime-resource fragments [packages/cli/src/commands/setup.ts:101-106]().
4. **`$CODEX_HOME/config.toml`** (`global`, `codex`): Pre-trusts managed workspaces and applies selected Codex config runtime-resource fragments [packages/cli/src/commands/setup.ts:107-113]().

Sources: `packages/cli/src/commands/setup.ts:85-113` [packages/cli/src/commands/setup.ts:85-113](), `packages/cli/test/setup.test.ts:48-78` [packages/cli/test/setup.test.ts:48-78]()

---

## Diagnostics and `rig doctor`

The `rig doctor` subcommand evaluates the health of the local daemon connection, configuration stores, tmux terminal transports, and runtime auth states [packages/cli/src/commands/doctor.ts:1-54](). It executes `runDoctorChecks()` in `packages/cli/src/commands/doctor.ts` [packages/cli/src/commands/doctor.ts:69-171]() to probe daemon binaries (`daemon_dist`), UI assets (`ui_dist`), Node version (`node_version`), `tmux` capability (`tmux`), and provider auth readiness.

Sources: `packages/cli/src/commands/doctor.ts:1-171` [packages/cli/src/commands/doctor.ts:1-171](), `packages/cli/test/doctor.test.ts:1-30` [packages/cli/test/doctor.test.ts:1-30]()

---

## Workspace Initialization

To prepare a repository for multi-agent execution, workspace configuration files are scaffolded through the workspace default scaffold mechanisms [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:1-30](). This registers project configurations and core metadata.

### Workspace Scaffolding Data Flow

```mermaid
graph TD
  UserCLI["rig init-workspace CLI command"] --> CmdModule["initWorkspaceCommand() packages/cli/src/commands/config-init-workspace.ts"]
  CmdModule --> RunInit["runInitWorkspace(opts)"]
  RunInit --> ConfigStore["ConfigStore resolve workspace.root"]
  RunInit --> InitDaemon["ensureDefaultWorkspace() packages/daemon/instance-initialization"]
  InitDaemon --> ScaffoldDisk["Scaffold Directories & Files (project.yaml, mission, slice)"]
  ScaffoldDisk --> Result["InitWorkspaceResult JSON or Console Output"]
```
Sources: `packages/cli/src/commands/config-init-workspace.ts:1-67` [packages/cli/src/commands/config-init-workspace.ts:1-67](), `packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:1-40` [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:1-40]()

---

## First Rig Launch and Kernel Handoff

Once preflight checks pass and the workspace is initialized, the daemon starts and spawns the kernel operators [skills/rigs/SKILL.md:34-38]():

```bash
rig daemon start
rig terminal open saved:kernel --window
```
[README.md:66-67](), [skills/rigs/SKILL.md:34-40]()

### Operational Inspection & TUI Attachment

The operator guides the user through selecting a team configuration or starter bundle [packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md:80-111](). Seat states and operational projections can be queried via:
```bash
rig status
rig ps --nodes --rig kernel
```
[packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md:8-10]()

Sources: `README.md:60-78` [README.md:60-78](), `skills/rigs/SKILL.md:34-85` [skills/rigs/SKILL.md:34-85](), `packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md:1-111` [packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md:1-111]()

---

# Page: Repository Layout and Monorepo Packages

# Repository Layout and Monorepo Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/developing-openrig/SKILL.md](.agents/skills/developing-openrig/SKILL.md)
- [.claude/skills/developing-openrig/SKILL.md](.claude/skills/developing-openrig/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [context7.json](context7.json)
- [docker/testbed/Dockerfile](docker/testbed/Dockerfile)
- [docker/testbed/entrypoint.sh](docker/testbed/entrypoint.sh)
- [docs/as-built/cli-reference.md](docs/as-built/cli-reference.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/daemon/assets/guidance/openrig-start.md](packages/daemon/assets/guidance/openrig-start.md)
- [packages/daemon/context-packs-src/help/help.md](packages/daemon/context-packs-src/help/help.md)
- [packages/daemon/context-packs-src/help/manifest.yaml](packages/daemon/context-packs-src/help/manifest.yaml)
- [packages/daemon/context-packs-src/reference/getting-started.md](packages/daemon/context-packs-src/reference/getting-started.md)
- [packages/daemon/context-packs-src/reference/instance-layout.md](packages/daemon/context-packs-src/reference/instance-layout.md)
- [packages/daemon/package.json](packages/daemon/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [scripts/build-package.sh](scripts/build-package.sh)
- [scripts/build-testbed-cli-pack.test.mjs](scripts/build-testbed-cli-pack.test.mjs)
- [scripts/build-testbed-image.sh](scripts/build-testbed-image.sh)
- [scripts/build-testbed-image.test.mjs](scripts/build-testbed-image.test.mjs)
- [scripts/check-first-run-references.mjs](scripts/check-first-run-references.mjs)
- [scripts/check-first-run-references.test.mjs](scripts/check-first-run-references.test.mjs)
- [scripts/rewrite-daemon-imports.mjs](scripts/rewrite-daemon-imports.mjs)
- [scripts/rewrite-daemon-imports.test.mjs](scripts/rewrite-daemon-imports.test.mjs)
- [scripts/testbed-dockerfile.test.mjs](scripts/testbed-dockerfile.test.mjs)

</details>



## Purpose and Scope
This document specifies the workspace layout, monorepo package boundaries, and packaging scripts of the OpenRig repository (`https://github.com/mvschwarz/openrig`). It details how the codebase is partitioned into distinct npm workspaces under `packages/`, how top-level support directories (`docs/`, `skills/`, `scripts/`, `docker/testbed`, `demo/`) are organized, and how the build and assembly pipeline (`scripts/build-package.sh`) constructs the shippable distribution artifacts.

Sources: [`package.json:1-33](), [`scripts/build-package.sh:1-158]()`

---

## Monorepo Topology and Package Boundaries

OpenRig is structured as an npm workspaces monorepo controlled from the repository root `package.json`. The system divides responsibilities between a core SQLite/Hono framework-free daemon, a command-line interface front door, a React web console, a zero-synthesis terminal cockpit, and evaluation harness infrastructure.

Title: Monorepo Package Topology and Code Entity Mapping
```mermaid
graph TD
    Root["RootPackageJson"] --> Daemon["OpenRigDaemonPkg"]
    Root --> CLI["OpenRigClipPkg"]
    Root --> UI["OpenRigUiPkg"]
    Root --> TUI["OpenRigTuiPkg"]
    Root --> TestSystem["TestSystemPkg"]
    
    CLI -->|"imports/bundles"| Daemon
    CLI -->|"bundles dist"| UI
    CLI -->|"bundles dist"| TUI
    
    subgraph "Code Entity Space"
        DaemonNode["packages/daemon/src/index.ts"]
        CliNode["packages/cli/src/bin-wrapper.ts"]
        UiNode["packages/ui/vite.config.ts"]
        TuiNode["packages/tui/src/main.ts"]
    end

    Daemon -.-> DaemonNode
    CLI -.-> CliNode
    UI -.-> UiNode
    TUI -.-> TuiNode
```

### Workspace Definition
The root workspace configuration explicitly registers the internal service boundaries:

```json
  "workspaces": [
    "packages/daemon",
    "packages/ui",
    "packages/cli",
    "packages/tui"
  ]
```

Sources: [`package.json:7-12](), [`package-lock.json:11-16]()`

---

## Core Packages Breakdown

### 1. Command Line Interface (`@openrig/cli`)
* **Path:** `packages/cli`
* **Role:** Serves as the primary user front-door (`rig` binary) and hosts the Model Context Protocol (MCP) server integration. It bundles the compiled artifacts of the daemon, UI, and TUI into a single standalone distribution package.
* **Binaries:** Declares `rig` pointing to `dist/bin-wrapper.js` and `openrig-tui` pointing to `tui/dist/main.js`.

Sources: [`packages/cli/package.json:1-71]()`

### 2. Control Plane Daemon (`@openrig/daemon`)
* **Path:** `packages/daemon`
* **Role:** Implements the framework-free, SQLite-backed control plane. Provides the HTTP application server (Hono), database schemas, migrations, background schedulers, runtime adapters (`TmuxAdapter`, `PiRunner`), and agent message routing. It is privately published and embedded directly into the CLI distribution artifact.
* **Exports:** Exposes granular subpath exports for surface integration (e.g., `./attention`, `./crash-cart`, `./gateway-protocol`, `./skill-loadout`).

Sources: [`packages/daemon/package.json:1-100]()`

### 3. Web Console (`@openrig/ui`)
* **Path:** `packages/ui`
* **Role:** Provides the React web operator console built with Vite, Tailwind CSS, TanStack Router/Query, @xyflow/react (for topology visualization), and xterm.js (for live terminal previews).
* **Build Target:** Outputs static assets into `dist/`, which are copied during packaging into the CLI bundle.

Sources: [`packages/ui/package.json:1-55]()`

### 4. Terminal UI Cockpit (`@openrig/tui`)
* **Path:** `packages/tui`
* **Role:** Implements the zero-synthesis terminal cockpit for direct console operation, fleet health introspection, and crash cart recovery.

Sources: [`packages/cli/package.json:28-31]()`

Sources: [`packages/cli/package.json:1-71](), [`packages/daemon/package.json:1-100](), [`packages/ui/package.json:1-55]()`

---

## Build, Assembly, and Packaging Pipeline

The packaging pipeline is orchestrated by `scripts/build-package.sh`. It cleans previous build outputs, compiles each workspace package in dependency order, generates runtime build-identity stamps, compiles built-in context packs, evaluates public substance gates, and rewrites internal path imports.

Title: Packaging Pipeline and Code Entity Mapping
```mermaid
graph TD
    Clean["CleanArtifacts"] --> BuildDaemon["BuildDaemonPkg"]
    BuildDaemon --> BuildUI["BuildUiPkg"]
    BuildUI --> BuildTUI["BuildTuiPkg"]
    BuildTUI --> BuildCLI["BuildCliPkg"]
    
    BuildCLI --> Stamp["GenerateBuildInfoStamp"]
    Stamp --> ContextGen["GenerateContextPacks"]
    ContextGen --> StageAssets["StageAssetsAndSpecs"]
    StageAssets --> SubstanceGate["EvaluateSubstanceGate"]
    SubstanceGate --> RewriteImports["RewriteDaemonImports"]

    subgraph "Code Entity Space"
        Script["scripts/build-package.sh"]
        RewriteScript["scripts/rewrite-daemon-imports.mjs"]
        ContextScript["scripts/generate-context-packs.mjs"]
    end

    Clean -.-> Script
    RewriteImports -.-> RewriteScript
    ContextGen -.-> ContextScript
```

### Build Steps and Implementation Details
1. **Artifact Cleaning:** Deletes previously compiled staging directories inside `packages/cli/`.
2. **Workspace Compilation:** Sequentially runs `npm run build` in `@openrig/daemon`, `@openrig/ui`, `@openrig/tui`, and `@openrig/cli`.
3. **Build Identity Stamping (`BUILD_INFO`):** Captures semantic version, current git commit SHA, dirty worktree status, and UTC build timestamp. This is written to `dist/build-info.js` for runtime provenance tracking.
4. **Context Pack Generation:** Programmatically compiles canonical skills into daemon context packs (`packages/daemon/context-packs`) validated against the daemon's own manifest parser.
5. **Substance Gate Evaluation:** Staged roots (`daemon/assets`, `daemon/specs`, `daemon/context-packs`) are inventoried into `substance-surfaces.json` to verify shippable content boundaries.
6. **Import Rewriting:** Because `@openrig/daemon` is private and not published to public registries as an independent package, `scripts/rewrite-daemon-imports.mjs` transforms node import specifiers in the compiled distribution files to target the local staged `daemon/dist/` copy.

Sources: [`scripts/build-package.sh:1-158]()`

---

## Supporting Top-Level Directories

Beyond the primary `packages/` workspaces, the repository maintains several specialized directories at the root level:

* **`docs/`:** Houses canonical as-built documentation, operator references, release logs (`docs/releases/`), and architecture specifications.
* **`skills/`:** Contains core agent skills and markdown recipes (such as the OpenRig Software Factory guidance) mirrored into runtime execution paths.
* **`scripts/`:** Repository automation scripts, including gate validators (`scripts/gate-lane.mjs`, `scripts/check-substance-gate.mjs`), migration verification, context generation, and import rewriting utilities.
* **`docker/testbed/`:** Contains testbed container definitions, Dockerfiles, entrypoints, and stub assets for hermetic integration testing and scenario validation.
* **`demo/` & `spike/`:** Experimental sandboxes and demonstration scripts for evaluating emerging agent runtime patterns.

Sources: [`package.json:13-29](), [`scripts/build-package.sh:4-8]()`

---

# Page: Core Concepts: Rigs, Pods, Seats, Sessions

# Core Concepts: Rigs, Pods, Seats, Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/assets/plugins/openrig-core/hooks/scripts/activity-relay.cjs](packages/daemon/assets/plugins/openrig-core/hooks/scripts/activity-relay.cjs)
- [packages/daemon/src/domain/managed-blocks.ts](packages/daemon/src/domain/managed-blocks.ts)
- [packages/daemon/src/domain/rig-expansion-service.ts](packages/daemon/src/domain/rig-expansion-service.ts)
- [packages/daemon/src/domain/rig-repository.ts](packages/daemon/src/domain/rig-repository.ts)
- [packages/daemon/src/domain/rigspec-instantiator.ts](packages/daemon/src/domain/rigspec-instantiator.ts)
- [packages/daemon/src/domain/rigspec-preflight.ts](packages/daemon/src/domain/rigspec-preflight.ts)
- [packages/daemon/src/domain/session-registry.ts](packages/daemon/src/domain/session-registry.ts)
- [packages/daemon/src/domain/types.ts](packages/daemon/src/domain/types.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/startup.ts](packages/daemon/src/startup.ts)
- [packages/daemon/test/codex-activity-hooks.test.ts](packages/daemon/test/codex-activity-hooks.test.ts)
- [packages/daemon/test/codex-hooks-feature-flag.test.ts](packages/daemon/test/codex-hooks-feature-flag.test.ts)
- [packages/daemon/test/helpers/test-app.ts](packages/daemon/test/helpers/test-app.ts)
- [packages/daemon/test/managed-blocks-literal-text.test.ts](packages/daemon/test/managed-blocks-literal-text.test.ts)
- [packages/daemon/test/permission-policy-discovery.test.ts](packages/daemon/test/permission-policy-discovery.test.ts)
- [packages/daemon/test/pod-rigspec-instantiator.test.ts](packages/daemon/test/pod-rigspec-instantiator.test.ts)
- [packages/daemon/test/reconcile-warning-order.test.ts](packages/daemon/test/reconcile-warning-order.test.ts)
- [packages/daemon/test/rig-expansion-route.test.ts](packages/daemon/test/rig-expansion-route.test.ts)
- [packages/daemon/test/rig-repository.test.ts](packages/daemon/test/rig-repository.test.ts)
- [packages/daemon/test/session-identity.test.ts](packages/daemon/test/session-identity.test.ts)
- [packages/daemon/test/session-registry.test.ts](packages/daemon/test/session-registry.test.ts)

</details>



## Purpose and Scope

This document details the core domain vocabulary, database entities, and runtime relationships that govern OpenRig topologies. It maps high-level architectural concepts—such as multi-agent rigs, bounded pod contexts, individual execution seats (nodes), active sessions, and occupant tenures—directly to their underlying implementation classes and schema definitions in the codebase.

Sources: `packages/daemon/src/domain/types.ts:3-104` [], `packages/daemon/src/domain/session-registry.ts:1-76` []

---

## 1. Rigs (Top-Level Multi-Agent Topologies)

A **rig** represents a complete multi-agent coding topology. It aggregates pods, agent nodes, cross-pod communication edges, and shared configuration files into an isolated project deployment.

In the database schema, a rig is modeled by the `Rig` interface, which tracks a unique identifier, display name, and creation timestamps (`packages/daemon/src/domain/types.ts:3-8` []). The lifecycle and data persistence are managed via `RigRepository.createRig()` (`packages/daemon/src/domain/rig-repository.ts:153-167` []). Topologies are instantiated from configurations using `RigInstantiator.instantiate()` (`packages/daemon/src/domain/rigspec-instantiator.ts:68-163` []) or expanded dynamically via `RigExpansionService.expand()` (`packages/daemon/src/domain/rig-expansion-service.ts:30-127` []).

### Diagram: Rig Domain Architecture to Code Entities

```mermaid
graph TD
  RigSpec["RigSpecYAML"] -->|passed to| RigInstantiator["RigInstantiator.instantiate() packages/daemon/src/domain/rigspec-instantiator.ts"]
  RigInstantiator -->|invokes| RigRepo["RigRepository.createRig() packages/daemon/src/domain/rig-repository.ts"]
  RigRepo -->|persists| RigsTable["rigs SQLite Table packages/daemon/src/db/migrations/001_core_schema.ts"]
  RigsTable -->|maps to| RigInterface["Rig interface packages/daemon/src/domain/types.ts"]
```
Sources: `packages/daemon/src/domain/types.ts:3-8` [], `packages/daemon/src/domain/rig-repository.ts:153-167` [], `packages/daemon/src/domain/rigspec-instantiator.ts:68-163` []

---

## 2. Pods (Bounded Contexts)

A **pod** is a logical namespace or bounded context within a rig. Pods group related agent seats and define pod-local collaboration boundaries and continuity policies. 

In the persistence layer, a pod is structured via the `Pod` interface (`packages/daemon/src/domain/types.ts:10-18` []):
- `id`: Unique identifier within the database.
- `rigId`: Foreign key associating the pod to its parent rig (`packages/daemon/src/domain/types.ts:12` []).
- `namespace`: Logical grouping name (e.g., `dev`, `orch`, `rev`) (`packages/daemon/src/domain/types.ts:13` []).
- `continuityPolicyJson`: Serialized state governing session synchronization and compaction triggers (`packages/daemon/src/domain/types.ts:16` []).

Sources: `packages/daemon/src/domain/types.ts:10-18` []

---

## 3. Seats / Members (Nodes)

An agent **seat** (referred to in the database and code as a **Node**) represents an individual execution slot for an AI coding harness (such as Claude Code or Codex) or an infrastructure terminal (`packages/daemon/src/domain/types.ts:29-61` []). 

The `Node` interface captures the exact static declaration and runtime state of a seat (`packages/daemon/src/domain/types.ts:29-61` []):
- `logicalId`: Fully qualified or relative identifier (e.g., `dev.impl`) (`packages/daemon/src/domain/types.ts:32` []).
- `runtime`: The harness executable type (`claude-code`, `codex`, `terminal`, etc.) (`packages/daemon/src/domain/types.ts:34` []).
- `model`: Pinned or effective LLM identifier (`packages/daemon/src/domain/types.ts:35` []).
- `cwd`: Working directory context for the seat (`packages/daemon/src/domain/types.ts:41` []).
- `permissionPolicy`: Attached permission boundary reference (`builtin:<name>` or spec-relative custom path) (`packages/daemon/src/domain/types.ts:38-40` []).
- `occupantLifecycle`: Current lifecycle indicator (`running`, `recoverable`, `detached`, etc.) (`packages/daemon/src/domain/types.ts:55` []).

Sources: `packages/daemon/src/domain/types.ts:29-61` []

---

## 4. Sessions, Occupant Tenures, and Resume Provenance

A **session** tracks the active execution instance of a node's harness, managing its persistent resume tokens and startup health (`packages/daemon/src/domain/types.ts:85-104` []).

### Session Representation
The `Session` interface defines the runtime tracking record (`packages/daemon/src/domain/types.ts:85-104` []):
- `sessionName`: Canonical session name string (`{pod}-{member}@{rig}` or legacy format) (`packages/daemon/src/domain/types.ts:88` []).
- `resumeType` & `resumeToken`: Native harness tracking details used for state recovery across restarts (`packages/daemon/src/domain/types.ts:90-91` []).
- `resumeProvenance`: Ledger source tracking how the resume token was acquired (`packages/daemon/src/domain/types.ts:95` []).
- `origin`: Indicates whether the session was launched locally (`launched`) or adopted from an external terminal (`claimed`) (`packages/daemon/src/domain/types.ts:101` []).

### Occupant Tenures & Generation Management
OpenRig uses **occupant tenures** managed by `SessionRegistry` to handle seat re-launches and handovers without violating historical context (`packages/daemon/src/domain/session-registry.ts:10-29` []):
- `OccupantKind`: Categorizes how an occupant took over a seat (`initial`, `handover`, `adopt`, `fresh`) (`packages/daemon/src/domain/session-registry.ts:11` []).
- `generationUuid`: Uniquely scopes active observations and guardrails to the current harness incarnation.

### Resume Provenance Ranking
Resume tokens are protected by a precedence hierarchy defined in `RESUME_PROVENANCE_RANK`, ensuring that explicit operator actions or live runtime hooks cannot be inadvertently overwritten by lower-confidence terminal scrapers (`packages/daemon/src/domain/session-registry.ts:50-55` []):
1. `operator` (Rank 3): Explicit operator-attested token setting.
2. `hook` (Rank 2): Runtime self-reported hook event.
3. `adoption` (Rank 1): Captured at the reconcile/adopt boundary.
4. `scrape` (Rank 0): Inferred via terminal pane text scraping.

### Diagram: Occupant Tenures and Session Lifecycle Flow

```mermaid
graph TD
  Start["Seat Initialization"] -->|calls registerSession()| SessionReg["SessionRegistry.registerSession() packages/daemon/src/domain/session-registry.ts"]
  SessionReg -->|invokes| TenureMint["SessionRegistry.mintOccupantTenureBestEffort() packages/daemon/src/domain/session-registry.ts"]
  TenureMint -->|mints| TenureRecord["OccupantTenure (OccupantKind: initial/handover/fresh)"]
  TenureRecord -->|drives| StartupOrch["StartupOrchestrator packages/daemon/src/domain/startup-orchestrator.ts"]
  StartupOrch -->|evaluates rank against| ProvenanceRank["RESUME_PROVENANCE_RANK packages/daemon/src/domain/session-registry.ts"]
  ProvenanceRank -->|persists| SessionTable["sessions SQLite Table packages/daemon/src/db/migrations/002_bindings_sessions.ts"]
```
Sources: `packages/daemon/src/domain/types.ts:85-104` [], `packages/daemon/src/domain/session-registry.ts:10-55` []

---

## 5. Bindings and Terminal Transport Maps

A **binding** bridges a logical node (seat) to its physical transport mechanism, such as a `tmux` session, window, and pane, or an external CLI session and `cmux` surface (`packages/daemon/src/domain/types.ts:72-84` []).

The `Binding` interface defines these associations (`packages/daemon/src/domain/types.ts:72-84` []):
- `nodeId`: Foreign key pointing to the target seat (`packages/daemon/src/domain/types.ts:74` []).
- `attachmentType`: Transport medium (`tmux` or `external_cli`) (`packages/daemon/src/domain/types.ts:75` []).
- `tmuxSession`, `tmuxWindow`, `tmuxPane`: Precise terminal coordinates for multiplexer driving (`packages/daemon/src/domain/types.ts:76-78` []).
- `cmuxWorkspace`, `cmuxSurface`: Alternative graphical terminal multiplexing targets (`packages/daemon/src/domain/types.ts:80-81` []).

Sources: `packages/daemon/src/domain/types.ts:72-84` []

---

# Page: Daemon Architecture

# Daemon Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/domain/rig-expansion-service.ts](packages/daemon/src/domain/rig-expansion-service.ts)
- [packages/daemon/src/domain/rig-repository.ts](packages/daemon/src/domain/rig-repository.ts)
- [packages/daemon/src/domain/rigspec-instantiator.ts](packages/daemon/src/domain/rigspec-instantiator.ts)
- [packages/daemon/src/domain/rigspec-preflight.ts](packages/daemon/src/domain/rigspec-preflight.ts)
- [packages/daemon/src/domain/types.ts](packages/daemon/src/domain/types.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/startup.ts](packages/daemon/src/startup.ts)
- [packages/daemon/test/helpers/test-app.ts](packages/daemon/test/helpers/test-app.ts)
- [packages/daemon/test/permission-policy-discovery.test.ts](packages/daemon/test/permission-policy-discovery.test.ts)
- [packages/daemon/test/pod-rigspec-instantiator.test.ts](packages/daemon/test/pod-rigspec-instantiator.test.ts)
- [packages/daemon/test/reconcile-warning-order.test.ts](packages/daemon/test/reconcile-warning-order.test.ts)
- [packages/daemon/test/rig-expansion-route.test.ts](packages/daemon/test/rig-expansion-route.test.ts)
- [packages/daemon/test/rig-repository.test.ts](packages/daemon/test/rig-repository.test.ts)

</details>



The OpenRig daemon functions as the local control plane for multi-agent coding topologies. Built around a high-performance Hono HTTP server [packages/daemon/src/server.ts:5], a Better-SQLite3 persistence layer [packages/daemon/src/startup.ts:12-15], and asynchronous background worker loops, the daemon process coordinates rigs, pods, seats, sessions, and asynchronous work queues [packages/daemon/src/domain/types.ts:3-104].

For deep technical details, implementation specifics, and reference material, consult the child pages linked below.

---

## 2.1. Bootstrap, Server Wiring and Bind Plan

The daemon process initializes through a structured bootstrap sequence that resolves network binding policies, instantiates domain repositories and adapters, constructs the dependency graph, and mounts the Hono application before listening for client requests [packages/daemon/src/startup.ts:1-51].

Bootstrapping begins in the daemon entry point, which reads configuration, sets up storage paths, and invokes `createDaemon` to assemble dependencies (`packages/daemon/src/startup.ts`). Network binding is governed by `resolveBindPlan` and bearer token authentication policies. Graceful shutdown guarantees bounded drain times for slow-operation instrumentation and database resources [packages/daemon/src/server.ts:35-114].

```mermaid
title "Daemon Bootstrap and Wiring Sequence (Code Entity Space)"
graph TD
    Entry["index.ts"] -->|calls| Startup["startup.ts: createDaemon()"]
    Startup -->|instantiates| Sqlite["connection.ts: createDb()"]
    Startup -->|applies| Migrations["all-migrations.ts: ALL_MIGRATIONS"]
    Startup -->|builds| Repos["RigRepository & SessionRegistry"]
    Startup -->|passes deps| Server["server.ts: createApp(deps)"]
    Server -->|mounts routes| HonoApp["Hono HTTP Router"]
    Entry -->|invokes| Bind["resolveBindPlan()"]
    Bind -->|listens| HTTPListener["Node HTTP Server"]

    style Entry fill:#fff,stroke:#333,stroke-width:1px
    style Startup fill:#fff,stroke:#333,stroke-width:1px
    style Sqlite fill:#fff,stroke:#333,stroke-width:1px
    style Server fill:#fff,stroke:#333,stroke-width:1px
    style HonoApp fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `[packages/daemon/src/startup.ts:1-51]()`, `[packages/daemon/src/server.ts:35-114]()`

For details, see [Bootstrap, Server Wiring and Bind Plan](#2.1).

---

## 2.2. Database, Migrations and Retention

Persistence is backed by SQLite via `better-sqlite3`. Schema evolution is strictly managed through an ordered, canonical list of migrations (`ALL_MIGRATIONS`) that serves as the single source of truth for both daemon runtime startup and integration testing [packages/daemon/src/startup.ts:16-19].

To prevent unbounded disk usage, the daemon executes automated maintenance sweeps. Operations such as `RigRepository` actions and snapshot recovery ensure data integrity across re-launches [packages/daemon/src/domain/rig-repository.ts:66-95].

```mermaid
title "Database Migration and Retention Architecture (Code Entity Space)"
graph LR
    Connection["connection.ts: createDb()"] --> Migrator["migrate.ts: migrate()"]
    Migrator --> Canonical["all-migrations.ts: ALL_MIGRATIONS"]
    Canonical --> Schema["SQLite Storage Tables"]
    
    Repo["rig-repository.ts: RigRepository"] -->|queries| Snapshot["findLatestUsableSnapshot()"]
    Snapshot -->|parses| SnapshotData["SnapshotData"]

    style Connection fill:#fff,stroke:#333,stroke-width:1px
    style Migrator fill:#fff,stroke:#333,stroke-width:1px
    style Canonical fill:#fff,stroke:#333,stroke-width:1px
    style Repo fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `[packages/daemon/src/startup.ts:15-19]`, `[packages/daemon/src/domain/rig-repository.ts:66-95]`

For details, see [Database, Migrations and Retention](#2.2).

---

## 2.3. HTTP Routes and Identity Middleware

The daemon's HTTP interface is structured around modular Hono sub-routers mounted in `server.ts` [packages/daemon/src/server.ts:35-114]. Endpoints cover rig lifecycle operations (`rigsRoutes`), session management (`sessionsRoutes`), node inspectors (`nodesRoutes`), expansion (`RigExpansionService`), and diagnostics.

Requests are subject to identity provenance validation and request phase observation, ensuring that actions taken on behalf of seats or human operators carry verifiable headers and follow strict permission policies (`RigSpecPreflight`, `PodRigInstantiator`) [packages/daemon/src/domain/rigspec-instantiator.ts:33-66, packages/daemon/src/domain/rigspec-preflight.ts:26-40].

Sources: `[packages/daemon/src/server.ts:35-114]`, `[packages/daemon/src/domain/rigspec-instantiator.ts:33-66]`, `[packages/daemon/src/domain/rigspec-preflight.ts:26-40]`

For details, see [HTTP Routes and Identity Middleware](#2.3).

---

## 2.4. Background Schedulers and Watchdogs

Beyond serving synchronous HTTP requests, the daemon runs concurrent background loops to maintain system health, execute queue policies, and capture operational state:
- **Periodic Snapshots**: Automatically captures fleet snapshots via `SnapshotCapture` and `SnapshotRepository` [packages/daemon/src/startup.ts:33-35].
- **Expansion & Instantiation Schedulers**: Coordinates dynamic rig growth through `RigExpansionService` and `PodRigInstantiator` [packages/daemon/src/domain/rig-expansion-service.ts:23-28].
- **Watchdog Policy and Preflight**: Evaluates context usage thresholds, permission policies (`RigSpecPreflight`), and drift rules [packages/daemon/src/domain/rigspec-preflight.ts:26-130].

Sources: `[packages/daemon/src/startup.ts:33-35]`, `[packages/daemon/src/domain/rig-expansion-service.ts:23-28]`, `[packages/daemon/src/domain/rigspec-preflight.ts:26-130]`

For details, see [Background Schedulers and Watchdogs](#2.4).

---

# Page: Bootstrap, Server Wiring and Bind Plan

# Bootstrap, Server Wiring and Bind Plan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/daemon.ts](packages/cli/src/commands/daemon.ts)
- [packages/cli/src/commands/start.ts](packages/cli/src/commands/start.ts)
- [packages/cli/src/daemon-lifecycle.ts](packages/cli/src/daemon-lifecycle.ts)
- [packages/cli/src/daemon-start-lock.ts](packages/cli/src/daemon-start-lock.ts)
- [packages/cli/test/daemon-bind-provenance.test.ts](packages/cli/test/daemon-bind-provenance.test.ts)
- [packages/cli/test/daemon-lifecycle.test.ts](packages/cli/test/daemon-lifecycle.test.ts)
- [packages/cli/test/daemon-start-identity.test.ts](packages/cli/test/daemon-start-identity.test.ts)
- [packages/cli/test/start-kernel-evidence.test.ts](packages/cli/test/start-kernel-evidence.test.ts)
- [packages/cli/test/start.test.ts](packages/cli/test/start.test.ts)
- [packages/daemon/src/adapters/cmux-transport.ts](packages/daemon/src/adapters/cmux-transport.ts)
- [packages/daemon/src/adapters/cmux.ts](packages/daemon/src/adapters/cmux.ts)
- [packages/daemon/src/domain/bind-plan.ts](packages/daemon/src/domain/bind-plan.ts)
- [packages/daemon/src/domain/cmux-layout-service.ts](packages/daemon/src/domain/cmux-layout-service.ts)
- [packages/daemon/src/domain/reconciler.ts](packages/daemon/src/domain/reconciler.ts)
- [packages/daemon/src/domain/rig-expansion-service.ts](packages/daemon/src/domain/rig-expansion-service.ts)
- [packages/daemon/src/domain/rig-repository.ts](packages/daemon/src/domain/rig-repository.ts)
- [packages/daemon/src/domain/rigspec-instantiator.ts](packages/daemon/src/domain/rigspec-instantiator.ts)
- [packages/daemon/src/domain/rigspec-preflight.ts](packages/daemon/src/domain/rigspec-preflight.ts)
- [packages/daemon/src/domain/types.ts](packages/daemon/src/domain/types.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/startup.ts](packages/daemon/src/startup.ts)
- [packages/daemon/test/bind-plan.test.ts](packages/daemon/test/bind-plan.test.ts)
- [packages/daemon/test/cmux-adapter-layout-methods.test.ts](packages/daemon/test/cmux-adapter-layout-methods.test.ts)
- [packages/daemon/test/cmux-adapter.test.ts](packages/daemon/test/cmux-adapter.test.ts)
- [packages/daemon/test/cmux-layout-service.test.ts](packages/daemon/test/cmux-layout-service.test.ts)
- [packages/daemon/test/cmux-transport-layout-methods.test.ts](packages/daemon/test/cmux-transport-layout-methods.test.ts)
- [packages/daemon/test/cmux-transport.test.ts](packages/daemon/test/cmux-transport.test.ts)
- [packages/daemon/test/event-loop-health-server.test.ts](packages/daemon/test/event-loop-health-server.test.ts)
- [packages/daemon/test/helpers/test-app.ts](packages/daemon/test/helpers/test-app.ts)
- [packages/daemon/test/permission-policy-discovery.test.ts](packages/daemon/test/permission-policy-discovery.test.ts)
- [packages/daemon/test/pod-rigspec-instantiator.test.ts](packages/daemon/test/pod-rigspec-instantiator.test.ts)
- [packages/daemon/test/reconcile-warning-order.test.ts](packages/daemon/test/reconcile-warning-order.test.ts)
- [packages/daemon/test/reconciler.test.ts](packages/daemon/test/reconciler.test.ts)
- [packages/daemon/test/rig-expansion-route.test.ts](packages/daemon/test/rig-expansion-route.test.ts)
- [packages/daemon/test/rig-repository.test.ts](packages/daemon/test/rig-repository.test.ts)
- [packages/daemon/test/startup.test.ts](packages/daemon/test/startup.test.ts)

</details>



## Purpose and Scope
This page details the OpenRig daemon bootstrap sequence, HTTP application wiring, dependency injection via container types, multi-interface bind plan resolution, and graceful shutdown mechanics. The daemon acts as the local control plane, initializing SQLite persistence, background schedulers, and Hono-based HTTP routing.

Sources: `[packages/daemon/src/startup.ts:1-109]`, `[packages/daemon/src/index.ts:1-42]`, `[packages/daemon/src/domain/bind-plan.ts:1-44]()`

---

## Daemon Bootstrap (`createDaemon`) and Initialization
The daemon bootstrap sequence is orchestrated by `createDaemon` in `[packages/daemon/src/startup.ts]`. It initializes the SQLite database connection using `createDb`, executes all canonical migrations from `ALL_MIGRATIONS`, instantiates core domain repositories, and wires up background schedulers and watchdogs.

```mermaid
graph TD
    subcode["Code Entity Space: Daemon Bootstrap"]
        A["createDaemon"] --> B["createDb"]
        B --> C["migrate"]
        C --> D["ALL_MIGRATIONS"]
        D --> E["RigRepository"]
        D --> F["SessionRegistry"]
        D --> G["EventBus"]
        E --> H["startPeriodicSnapshotScheduler"]
        F --> I["startQueueRetentionScheduler"]
    end
```
*Figure 1: Daemon Bootstrap & Migration Flow (Natural Language to Code Entity Space)*

Sources: `[packages/daemon/src/startup.ts:1-75]`, `[packages/daemon/src/db/connection.ts:1-14]()`, `[packages/daemon/src/db/migrate.ts:1-30]()`, `[packages/daemon/src/db/all-migrations.ts:1-20]()`

---

## Server Wiring (`createApp`) and HTTP Routing
HTTP request handling is built on Hono via `createApp` (or equivalent server factory in `[packages/daemon/src/server.ts]`). It mounts route modules such as `rigsRoutes`, `sessionsRoutes`, `snapshotsRoutes`, `queueRoutes`, and `watchdogRoutes`, attaching dependencies and middleware (such as bearer token authentication and slow operation logging).

```mermaid
graph TD
    subcodeServer["Code Entity Space: Hono App Wiring"]
        HonoApp["Hono App instance"] --> Rigs["rigsRoutes"]
        HonoApp --> Sessions["sessionsRoutes"]
        HonoApp --> Snapshots["snapshotsRoutes"]
        HonoApp --> Queue["queueRoutes"]
        HonoApp --> Watchdog["watchdogRoutes"]
        HonoApp --> Transport["transportRoutes"]
    end
```
*Figure 2: Hono Server Wiring and Route Modules*

Sources: `[packages/daemon/src/server.ts:1-114]`, `[packages/daemon/src/index.ts:1-35]()`

---

## Dependency Graph (`AppDeps`)
The daemon shares its dependency container across domain services, adapters, and route handlers. Repositories handle database persistence, while adapters manage tmux, cmux, and process execution.

```mermaid
graph TD
    subcodeDeps["Code Entity Space: AppDeps Graph"]
        AppDeps["AppDeps Container"] --> RigRepo["RigRepository"]
        AppDeps --> PodRepo["PodRepository"]
        AppDeps --> SessionReg["SessionRegistry"]
        AppDeps --> QueueRepo["QueueRepository"]
        AppDeps --> EventBus["EventBus"]
        AppDeps --> TmuxAdapter["TmuxAdapter"]
        AppDeps --> CmuxAdapter["CmuxAdapter"]
        AppDeps --> SnapshotRepo["SnapshotRepository"]
    end
```
*Figure 3: Core Dependency Graph (`AppDeps` & Repositories)*

Sources: `[packages/daemon/src/startup.ts:16-59]`, `[packages/daemon/src/server.ts:10-35]()`

---

## Bind Plan Resolution (`resolveBindPlan`)
The daemon supports explicit loopback bindings, custom host declarations, and Tailscale interface auto-detection via `resolveBindPlan` (`[packages/daemon/src/domain/bind-plan.ts]`). It evaluates configuration precedence and environment variables to construct the active multi-bind listener set.

```mermaid
graph TD
    subcodeBind["Code Entity Space: Bind Plan Resolution"]
        Start["Daemon Start"] --> Resolve["resolveBindPlan"]
        Resolve --> Loopback["Loopback Bind (127.0.0.1)"]
        Resolve --> Tailscale["Tailscale Interface Detection"]
        Resolve --> Explicit["Explicit Host / Port Flag"]
        Explicit --> ServerListen["Node HTTP Server Listen"]
        Loopback --> ServerListen
        Tailscale --> ServerListen
    end
```
*Figure 4: Bind Plan Resolution & Listener Setup*

Sources: `[packages/daemon/src/index.ts:1-30]`, `[packages/daemon/src/domain/bind-plan.ts:1-44]()`, `[packages/cli/src/daemon-lifecycle.ts:1-70]()`

---

## Graceful Shutdown & Drain Mechanics
Graceful shutdown is managed by `createDaemonShutdown` and `drainSlowOpRecorderOnShutdown` (`[packages/daemon/src/index.ts]`). When a termination signal (`SIGTERM`/`SIGINT`) is received, the daemon drains pending slow-operation instrumentation logs within a bounded timeout (`SLOW_OP_SHUTDOWN_DRAIN_TIMEOUT_MS`), closes active database handles, and emits a clean shutdown receipt.

```mermaid
graph TD
    subcodeShutdown["Code Entity Space: Graceful Shutdown"]
        Signal["SIGTERM / SIGINT"] --> ShutdownFn["createDaemonShutdown"]
        ShutdownFn --> Drain["drainSlowOpRecorderOnShutdown"]
        Drain --> TimeoutCheck["Bounded Timer (5000ms)"]
        TimeoutCheck --> CloseDb["Close Database & Servers"]
        CloseDb --> Receipt["Write Shutdown Receipt"]
    end
```
*Figure 5: Graceful Shutdown & Recorder Drain Flow*

Sources: `[packages/daemon/src/index.ts:1-92]`, `[packages/daemon/src/daemon-shutdown.ts:1-40]()`

---

# Page: Database, Migrations and Retention

# Database, Migrations and Retention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/cli-error.ts](packages/cli/src/cli-error.ts)
- [packages/cli/src/commands/queue.ts](packages/cli/src/commands/queue.ts)
- [packages/cli/src/daemon-reachability.ts](packages/cli/src/daemon-reachability.ts)
- [packages/cli/test/daemon-blocked-connection.test.ts](packages/cli/test/daemon-blocked-connection.test.ts)
- [packages/cli/test/queue-destination-advisory.test.ts](packages/cli/test/queue-destination-advisory.test.ts)
- [packages/cli/test/queue.test.ts](packages/cli/test/queue.test.ts)
- [packages/cli/test/response-integrity.test.ts](packages/cli/test/response-integrity.test.ts)
- [packages/cli/test/wake-after-invalid-duration.test.ts](packages/cli/test/wake-after-invalid-duration.test.ts)
- [packages/daemon/assets/claude-statusline-context.cjs](packages/daemon/assets/claude-statusline-context.cjs)
- [packages/daemon/src/db/all-migrations.ts](packages/daemon/src/db/all-migrations.ts)
- [packages/daemon/src/domain/context-usage-store.ts](packages/daemon/src/domain/context-usage-store.ts)
- [packages/daemon/src/domain/hot-potato-enforcer.ts](packages/daemon/src/domain/hot-potato-enforcer.ts)
- [packages/daemon/src/domain/inbox-handler.ts](packages/daemon/src/domain/inbox-handler.ts)
- [packages/daemon/src/domain/model-divergence/current-generation-record.ts](packages/daemon/src/domain/model-divergence/current-generation-record.ts)
- [packages/daemon/src/domain/model-divergence/effective-model-readers.ts](packages/daemon/src/domain/model-divergence/effective-model-readers.ts)
- [packages/daemon/src/domain/model-divergence/model-divergence-monitor.ts](packages/daemon/src/domain/model-divergence/model-divergence-monitor.ts)
- [packages/daemon/src/domain/queue-repository.ts](packages/daemon/src/domain/queue-repository.ts)
- [packages/daemon/src/domain/queue-transition-log.ts](packages/daemon/src/domain/queue-transition-log.ts)
- [packages/daemon/src/domain/snapshot-repository.ts](packages/daemon/src/domain/snapshot-repository.ts)
- [packages/daemon/src/domain/spec-validation-advisory.ts](packages/daemon/src/domain/spec-validation-advisory.ts)
- [packages/daemon/src/domain/sqlite-time.ts](packages/daemon/src/domain/sqlite-time.ts)
- [packages/daemon/src/routes/queue.ts](packages/daemon/src/routes/queue.ts)
- [packages/daemon/test/claude-context-collector.test.ts](packages/daemon/test/claude-context-collector.test.ts)
- [packages/daemon/test/context-usage-store.test.ts](packages/daemon/test/context-usage-store.test.ts)
- [packages/daemon/test/current-generation-record.test.ts](packages/daemon/test/current-generation-record.test.ts)
- [packages/daemon/test/effective-model-readers.test.ts](packages/daemon/test/effective-model-readers.test.ts)
- [packages/daemon/test/inbox-handler.test.ts](packages/daemon/test/inbox-handler.test.ts)
- [packages/daemon/test/model-divergence-monitor.test.ts](packages/daemon/test/model-divergence-monitor.test.ts)
- [packages/daemon/test/queue-cross-host-create.test.ts](packages/daemon/test/queue-cross-host-create.test.ts)
- [packages/daemon/test/queue-cross-host-handoff.test.ts](packages/daemon/test/queue-cross-host-handoff.test.ts)
- [packages/daemon/test/queue-list-compact.test.ts](packages/daemon/test/queue-list-compact.test.ts)
- [packages/daemon/test/queue-recent-transitions.test.ts](packages/daemon/test/queue-recent-transitions.test.ts)
- [packages/daemon/test/queue-repository.test.ts](packages/daemon/test/queue-repository.test.ts)
- [packages/daemon/test/queue-routes.test.ts](packages/daemon/test/queue-routes.test.ts)
- [packages/daemon/test/self-host-queue-sender.test.ts](packages/daemon/test/self-host-queue-sender.test.ts)
- [packages/daemon/test/snapshot-repository.test.ts](packages/daemon/test/snapshot-repository.test.ts)
- [packages/daemon/test/spec-validation-advisory.test.ts](packages/daemon/test/spec-validation-advisory.test.ts)
- [packages/daemon/test/sqlite-time.test.ts](packages/daemon/test/sqlite-time.test.ts)
- [packages/daemon/test/telemetry-state-paths.test.ts](packages/daemon/test/telemetry-state-paths.test.ts)
- [packages/tui/test/founder-live-qa-correction.test.ts](packages/tui/test/founder-live-qa-correction.test.ts)
- [packages/tui/test/instance-mission-control.test.ts](packages/tui/test/instance-mission-control.test.ts)

</details>



## Purpose and Scope
This page details the persistence layer of the OpenRig daemon, powered by SQLite (`better-sqlite3`). It documents the database schema layout, the canonical migration registry (`ALL_MIGRATIONS`), index strategies, the queue transition archiving mechanism, retention sweeps, and usage sample tracking.

Sources: `[packages/daemon/src/startup.ts:11-15]()`, `[packages/daemon/src/db/all-migrations.ts:1-5]()`

---

## 1. SQLite Schema Architecture & Core Tables
The OpenRig database is initialized via `createDb` and brought up to date through an ordered sequence of schema migrations `[packages/daemon/src/startup.ts:11-12]`. The core persistence architecture groups tables into relational domains:

* **Rigs and Nodes**: Core topology structures stored in tables like `rigs` `[packages/daemon/src/db/all-migrations.ts:6]()` and node-spec fields `[packages/daemon/src/db/all-migrations.ts:12]()`.
* **Sessions and Bindings**: Session registry and transport bindings tracked across `bindings_sessions` `[packages/daemon/src/db/all-migrations.ts:7]()` and `sessions` tables.
* **Snapshots and Checkpoints**: Point-in-time state captures stored in `snapshots` `[packages/daemon/src/db/all-migrations.ts:9]()` and `checkpoints` `[packages/daemon/src/db/all-migrations.ts:10]()` managed by `SnapshotRepository` `[packages/daemon/src/domain/snapshot-repository.ts:15-20]()`.
* **Queues and Transitions**: Work coordination primitives managed via `queue_items` `[packages/daemon/src/db/all-migrations.ts:29]()`, `queue_transitions` `[packages/daemon/src/db/all-migrations.ts:30]()`, and `queue_transitions_archive` `[packages/daemon/src/db/all-migrations.ts:59]()` handled through `QueueRepository` `[packages/daemon/src/domain/queue-repository.ts]` and `QueueTransitionLog` `[packages/daemon/src/domain/queue-transition-log.ts:137]()`.
* **Watchdogs and Telemetry**: Job tracking via `watchdog_jobs` `[packages/daemon/src/db/all-migrations.ts:36]()`, history logs `watchdog_history` `[packages/daemon/src/db/all-migrations.ts:37]()`, and metrics through `usage_samples` `[packages/daemon/src/db/all-migrations.ts:67]()` managed by `UsageSamplesStore`.

Database Schema and Domain Code Entities
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    NL_RIGS["Rigs and Topologies"]
    NL_QUEUE["Queue and Work Coordination"]
    NL_STATE["Snapshots and Checkpoints"]
    end

    subgraph CodeSpace["Code Entity Space"]
    DB["createDb packages/daemon/src/db/connection.ts"]
    MIG["ALL_MIGRATIONS packages/daemon/src/db/all-migrations.ts"]
    QR["QueueRepository packages/daemon/src/domain/queue-repository.ts"]
    SR["SnapshotRepository packages/daemon/src/domain/snapshot-repository.ts"]
    end

    NL_RIGS --> DB
    NL_RIGS --> MIG
    NL_QUEUE --> QR
    NL_STATE --> SR

    style NaturalLanguage fill:none,stroke:#000,stroke-width:1px
    style CodeSpace fill:none,stroke:#000,stroke-width:1px
```

Sources: `[packages/daemon/src/db/all-migrations.ts:6-67]()`, `[packages/daemon/src/domain/snapshot-repository.ts:15-20]`, `[packages/daemon/src/domain/queue-transition-log.ts:137]()`

---

## 2. Migration Pipeline (`ALL_MIGRATIONS`)
The single source of truth for database schema evolution is `ALL_MIGRATIONS`, defined in `packages/daemon/src/db/all-migrations.ts` `[packages/daemon/src/startup.ts:13-15]()`. Inline migration copies are prohibited to prevent drift between production boots and test harnesses.

Migration Pipeline Flow
```mermaid
graph TD
    Boot["createDaemon / test-app"] --> Connect["createDb packages/daemon/src/db/connection.ts"]
    Connect --> RunMigrate["migrate packages/daemon/src/db/migrate.ts"]
    RunMigrate --> Apply["Apply Migrations 001 through 085 packages/daemon/src/db/all-migrations.ts"]
    Apply --> Ready["Ready Database Instance"]

    style Boot fill:none,stroke:#000,stroke-width:1px
    style Connect fill:none,stroke:#000,stroke-width:1px
    style RunMigrate fill:none,stroke:#000,stroke-width:1px
    style Apply fill:none,stroke:#000,stroke-width:1px
    style Ready fill:none,stroke:#000,stroke-width:1px
```

Sources: `[packages/daemon/src/startup.ts:11-15]()`, `[packages/daemon/src/db/all-migrations.ts:1-89]()`

---

## 3. Indexes & Read Performance
To support high-frequency polling, event routing, and UI dashboard projections, SQLite indexes are applied incrementally across schema migrations. Notable indexing strategies include:

* **Snapshot Ordering**: Optimized lookups for the latest usable snapshots per rig via `snapshots(rig_id, created_at)` `[packages/daemon/src/domain/snapshot-repository.ts:42-49]()`.
* **Inventory & Review Indexes**: Selective indexes added in migrations `083_review_read_indexes.ts` `[packages/daemon/src/db/all-migrations.ts:87]()` and `084_inventory_event_indexes.ts` `[packages/daemon/src/db/all-migrations.ts:88]()` to reduce query overhead during inventory reads.
* **Session and Node Lookups**: Fast lookups mapping nodes and session identifiers `[packages/daemon/src/db/all-migrations.ts:58]()`.

Sources: `[packages/daemon/src/domain/snapshot-repository.ts:42-49]()`, `[packages/daemon/src/db/all-migrations.ts:83-89]()`

---

## 4. Queue Transition Archive
The queue transition log records state changes for work items (`qitems`). To prevent unbounded growth of the active `queue_transitions` table, historical terminal transitions are periodically migrated to `queue_transitions_archive` (introduced in migration `054_queue_transitions_archive.ts`) `[packages/daemon/src/db/all-migrations.ts:59]()`.

Queue Transition Archive Architecture
```mermaid
graph TD
    Log["QueueTransitionLog packages/daemon/src/domain/queue-transition-log.ts"] --> Active["queue_transitions Table Active Live State"]
    Active -->|Retention Sweep Threshold Exceeded| Archive["queue_transitions_archive Table Immutable Audit Log"]
    Archive --> Reader["HistoryQuery packages/daemon/src/domain/history-query.ts"]

    style Log fill:none,stroke:#000,stroke-width:1px
    style Active fill:none,stroke:#000,stroke-width:1px
    style Archive fill:none,stroke:#000,stroke-width:1px
    style Reader fill:none,stroke:#000,stroke-width:1px
```

`QueueTransitionLog` unifies queries across both the live table and the archive using explicit field projections, ensuring historical traceability without sacrificing active query performance `[packages/daemon/src/domain/queue-transition-log.ts:137-157]()`.

Sources: `[packages/daemon/src/db/all-migrations.ts:59]()`, `[packages/daemon/src/domain/queue-transition-log.ts:137-157]()`

---

## 5. Retention Sweeps & Telemetry Pruning
Database hygiene is maintained by the background retention scheduler started during daemon boot `[packages/daemon/src/index.ts:118-142]()`. 

The retention loop executes an immediate boot sweep followed by daily ticks using `runQueueRetentionSweep` `[packages/daemon/src/index.ts:130-141]()`. It prunes and archives records based on settings resolved through `SettingsStore`:
* `retention.transitions_days`: Age threshold for archiving terminal queue transitions `[packages/daemon/src/index.ts:133]()`.
* `retention.watchdog_days` / `retention.watchdog_keep_per_job`: Pruning limits for watchdog history logs `[packages/daemon/src/index.ts:134-135]()`.
* `retention.usage_samples_days`: Retention window for token usage metrics `[packages/daemon/src/index.ts:136]()`.
* `retention.batch_size`: Bounded batch execution size to avoid blocking the event loop `[packages/daemon/src/index.ts:137]()`.

Sources: `[packages/daemon/src/index.ts:118-142]()`, `[packages/daemon/src/domain/queue-retention.ts:1-50]()`

---

## 6. Usage Samples & Metrics Store
Token consumption and telemetry are recorded via `UsageSamplesStore` (backed by migration `062_usage_samples.ts`) `[packages/daemon/src/db/all-migrations.ts:67]()`. 

During polling cycles in `ContextMonitor`, token metrics captured from Claude sidecar files or Codex rollout logs are appended as advance-only time series records `[packages/daemon/src/domain/context-monitor.ts:101-116]()`. Provider window samples are similarly drained and committed per tick `[packages/daemon/src/domain/context-monitor.ts:134-142]()`.

Sources: `[packages/daemon/src/domain/context-monitor.ts:97-142]()`, `[packages/daemon/src/domain/usage-samples-store.ts:1-40]()`

---

# Page: HTTP Routes and Identity Middleware

# HTTP Routes and Identity Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/agent-image.ts](packages/cli/src/commands/agent-image.ts)
- [packages/cli/src/commands/package.ts](packages/cli/src/commands/package.ts)
- [packages/cli/src/commands/plugin.ts](packages/cli/src/commands/plugin.ts)
- [packages/cli/src/commands/stream.ts](packages/cli/src/commands/stream.ts)
- [packages/cli/test/daemon-stop-outcome.test.ts](packages/cli/test/daemon-stop-outcome.test.ts)
- [packages/cli/test/library-list-http-errors.test.ts](packages/cli/test/library-list-http-errors.test.ts)
- [packages/cli/test/package-working-directory.test.ts](packages/cli/test/package-working-directory.test.ts)
- [packages/cli/test/package.test.ts](packages/cli/test/package.test.ts)
- [packages/cli/test/plugin.test.ts](packages/cli/test/plugin.test.ts)
- [packages/cli/test/stream.test.ts](packages/cli/test/stream.test.ts)
- [packages/daemon/src/daemon-shutdown.ts](packages/daemon/src/daemon-shutdown.ts)
- [packages/daemon/src/domain/event-loop-monitor.ts](packages/daemon/src/domain/event-loop-monitor.ts)
- [packages/daemon/src/domain/files/file-write-service.ts](packages/daemon/src/domain/files/file-write-service.ts)
- [packages/daemon/src/domain/install-planner.ts](packages/daemon/src/domain/install-planner.ts)
- [packages/daemon/src/domain/package-manifest.ts](packages/daemon/src/domain/package-manifest.ts)
- [packages/daemon/src/domain/request-phase-observer.ts](packages/daemon/src/domain/request-phase-observer.ts)
- [packages/daemon/src/domain/review/fleet-compose.ts](packages/daemon/src/domain/review/fleet-compose.ts)
- [packages/daemon/src/domain/review/freeze.ts](packages/daemon/src/domain/review/freeze.ts)
- [packages/daemon/src/domain/role-resolver.ts](packages/daemon/src/domain/role-resolver.ts)
- [packages/daemon/src/domain/route-timing-recorder.ts](packages/daemon/src/domain/route-timing-recorder.ts)
- [packages/daemon/src/domain/slow-op-recorder.ts](packages/daemon/src/domain/slow-op-recorder.ts)
- [packages/daemon/src/domain/stream-store.ts](packages/daemon/src/domain/stream-store.ts)
- [packages/daemon/src/routes/files.ts](packages/daemon/src/routes/files.ts)
- [packages/daemon/src/routes/packages.ts](packages/daemon/src/routes/packages.ts)
- [packages/daemon/src/routes/progress.ts](packages/daemon/src/routes/progress.ts)
- [packages/daemon/src/routes/require-sender-identity.ts](packages/daemon/src/routes/require-sender-identity.ts)
- [packages/daemon/src/routes/review.ts](packages/daemon/src/routes/review.ts)
- [packages/daemon/src/routes/stream.ts](packages/daemon/src/routes/stream.ts)
- [packages/daemon/test/activity-rejects.test.ts](packages/daemon/test/activity-rejects.test.ts)
- [packages/daemon/test/activity-taxonomy.test.ts](packages/daemon/test/activity-taxonomy.test.ts)
- [packages/daemon/test/coordination-integration.test.ts](packages/daemon/test/coordination-integration.test.ts)
- [packages/daemon/test/daemon-shutdown.test.ts](packages/daemon/test/daemon-shutdown.test.ts)
- [packages/daemon/test/files-asset-range.test.ts](packages/daemon/test/files-asset-range.test.ts)
- [packages/daemon/test/files-asset-security-headers.test.ts](packages/daemon/test/files-asset-security-headers.test.ts)
- [packages/daemon/test/files-path-safety.test.ts](packages/daemon/test/files-path-safety.test.ts)
- [packages/daemon/test/files-routes.test.ts](packages/daemon/test/files-routes.test.ts)
- [packages/daemon/test/fixtures/shutdown-child.mjs](packages/daemon/test/fixtures/shutdown-child.mjs)
- [packages/daemon/test/fixtures/shutdown-loader.mjs](packages/daemon/test/fixtures/shutdown-loader.mjs)
- [packages/daemon/test/fleet-compose.test.ts](packages/daemon/test/fleet-compose.test.ts)
- [packages/daemon/test/index.test.ts](packages/daemon/test/index.test.ts)
- [packages/daemon/test/install-planner.test.ts](packages/daemon/test/install-planner.test.ts)
- [packages/daemon/test/p18-provenance-thread.test.ts](packages/daemon/test/p18-provenance-thread.test.ts)
- [packages/daemon/test/package-manifest.test.ts](packages/daemon/test/package-manifest.test.ts)
- [packages/daemon/test/packages-routes.test.ts](packages/daemon/test/packages-routes.test.ts)
- [packages/daemon/test/progress-indexer.test.ts](packages/daemon/test/progress-indexer.test.ts)
- [packages/daemon/test/queue-cross-host-br1.test.ts](packages/daemon/test/queue-cross-host-br1.test.ts)
- [packages/daemon/test/review-freeze.test.ts](packages/daemon/test/review-freeze.test.ts)
- [packages/daemon/test/role-resolver.test.ts](packages/daemon/test/role-resolver.test.ts)
- [packages/daemon/test/sender-identity-canonical-edges.test.ts](packages/daemon/test/sender-identity-canonical-edges.test.ts)
- [packages/daemon/test/server.test.ts](packages/daemon/test/server.test.ts)
- [packages/daemon/test/session-transport-stage-timing.test.ts](packages/daemon/test/session-transport-stage-timing.test.ts)
- [packages/daemon/test/slow-op-recorder-shutdown.test.ts](packages/daemon/test/slow-op-recorder-shutdown.test.ts)
- [packages/daemon/test/slow-op-recorder.test.ts](packages/daemon/test/slow-op-recorder.test.ts)
- [packages/daemon/test/startup-wiring-pins.test.ts](packages/daemon/test/startup-wiring-pins.test.ts)
- [packages/daemon/test/stream-routes.test.ts](packages/daemon/test/stream-routes.test.ts)
- [packages/daemon/test/stream-store.test.ts](packages/daemon/test/stream-store.test.ts)
- [packages/ui/src/components/review/EvidenceOpener.tsx](packages/ui/src/components/review/EvidenceOpener.tsx)

</details>



This document covers the daemon HTTP routing architecture, sender identity derivation and provenance rules, real-time streaming endpoints, and the slow-operation logging instrumentation layer.

---

## 1. Route Module Catalog and Architecture

The OpenRig daemon HTTP API is built on top of Hono and structured around isolated route modules mounted onto the core server application. Each module serves a distinct coordination, file, or review domain.

| Module File | Mount Path | Core Purpose |
| :--- | :--- | :--- |
| `packages/daemon/src/routes/stream.ts` [packages/daemon/src/routes/stream.ts:44]() | `/api/stream` | Host-scoped append-only intake, audit logs, and Server-Sent Events (SSE) streaming [packages/daemon/src/routes/stream.ts:38-43](). |
| `packages/daemon/src/routes/review.ts` | `/api/review` | Composed review aggregates (slices, missions, fleet topology) and freeze operations. |
| `packages/daemon/src/routes/files.ts` [packages/daemon/src/routes/files.ts:52]() | `/api/files` | Allowlist-governed workspace file roots, directory listings, reads, and writes [packages/daemon/src/routes/files.ts:1-15](). |
| `packages/daemon/src/routes/packages.ts` [packages/daemon/src/routes/packages.ts:16]() | `/api/packages` | Package validation, install planning, and verification routes [packages/daemon/src/routes/packages.ts:60-170](). |

Sources: `packages/daemon/src/routes/stream.ts`, `packages/daemon/src/routes/files.ts`, `packages/daemon/src/routes/packages.ts`

---

## 2. Sender Identity Requirement and Provenance Engine

All intake actions that record actions or emit stream items must attribute a source session. The `requireSenderIdentity` helper [packages/daemon/src/routes/require-sender-identity.ts:76-105]() extracts and verifies the caller's session using authenticated transport headers or explicit body claims.

### Identity Headers and Resolution Rules
* `x-openrig-session` (`SENDER_IDENTITY_HEADER`) [packages/daemon/src/routes/require-sender-identity.ts:34](): Stamped by the CLI `DaemonClient` from the active seat environment. If present, it establishes a `transport:v1` provenance [packages/daemon/src/routes/require-sender-identity.ts:65-67](). Wire identity strictly supersedes any conflicting body claim without throwing a 409 error [packages/daemon/src/routes/require-sender-identity.ts:84-88]().
* `x-openrig-origin-unknown` (`ORIGIN_UNKNOWN_HEADER`) [packages/daemon/src/routes/require-sender-identity.ts:35](): When set to `"true"` alongside a transport header, it assigns the `origin-unknown:v1` provenance marker [packages/daemon/src/routes/require-sender-identity.ts:65-67]().
* **Body Fallback**: If the transport header is absent, the helper checks for a body-declared actor (`bodyClaim`), stamping the row as `claimed:v1` (representing a founder-visible tool tap or UI action under a pending principal) [packages/daemon/src/routes/require-sender-identity.ts:91-92]().
* **Error Case**: If neither a header nor a body actor is provided, it returns a `400 actor_required` response [packages/daemon/src/routes/require-sender-identity.ts:95-104]().

### Canonicalization and Self-Host Handling
The helper `canonicalSenderSession` normalizes local bare identities when loopback locality probes fail or are slow, ensuring the daemon correctly maps `member@rig@<selfHostId>` back to the local canonical seat (`member@rig`) [packages/daemon/src/routes/require-sender-identity.ts:38-57]().

```typescript
export type IdentityProvenance = "transport:v1" | "relay:v1" | "claimed:v1" | "origin-unknown:v1";
```
*[packages/daemon/src/routes/require-sender-identity.ts:110]() (approximate union layout)*.

### Diagram: Sender Identity Provenance Mapping
```mermaid
graph TD
  Req["Incoming HTTP Request"] --> CheckHeader{Header "X-OpenRig-Session" Present?}
  CheckHeader -->|Yes| Derived["canonicalSenderSession() / transportSenderSession()"]
  CheckHeader -->|No| CheckBody{Body Actor Claim Present?}
  
  Derived --> OriginCheck{Header "X-OpenRig-Origin-Unknown" == true?}
  OriginCheck -->|Yes| ProvOrigin["Provenance: origin-unknown:v1"]
  OriginCheck -->|No| ProvTransport["Provenance: transport:v1"]
  
  CheckBody -->|Yes| ProvClaimed["Provenance: claimed:v1"]
  CheckBody -->|No| Reject["Return HTTP 400 actor_required"]

  ProvOrigin --> Success["Return { ok: true, session, provenance }"]
  ProvTransport --> Success
  ProvClaimed --> Success
```
**Figure 2.3.1**: Mapping natural language sender attribution concepts to `requireSenderIdentity` [packages/daemon/src/routes/require-sender-identity.ts:76]() code entities and `IdentityProvenance` [packages/daemon/src/routes/require-sender-identity.ts:110]() union values.

Sources: `packages/daemon/src/routes/require-sender-identity.ts`, `packages/daemon/test/stream-routes.test.ts`

---

## 3. Streaming Endpoints and SSE Protocol

The coordination stream subsystem exposes append and query endpoints alongside real-time updates via Server-Sent Events (SSE).

### Stream Route Handlers
* `POST /emit`: Appends a new coordination stream item. It invokes `requireSenderIdentity` to secure the source session and calls `resolveRecordedProvenance` to persist the era-stamp [packages/daemon/src/routes/stream.ts:56-88]().
* `GET /list`: Returns chronological or reverse-chronological paginated stream items filtered by source session, destination, tags, and ISO timestamps [packages/daemon/src/routes/stream.ts:90-141]().
* `GET /sse` (and legacy alias `GET /watch`): Establishes an SSE stream using Hono's `streamSSE` helper [packages/daemon/src/routes/stream.ts:150-154](). It pushes an initial batch of items from the `StreamStore` [packages/daemon/src/routes/stream.ts:152]() and then listens to `stream.emitted` events from the `EventBus` [packages/daemon/src/routes/stream.ts:158]().

### Diagram: Stream Intake and SSE Data Flow
```mermaid
graph TD
  ClientCLI["CLI / Client"] -->|POST /api/stream/emit| PostRoute["streamRoutes() /emit"]
  PostRoute --> ValidateID["requireSenderIdentity()"]
  ValidateID --> StoreEmit["StreamStore.emit()"]
  StoreEmit --> Bus["EventBus (stream.emitted)"]
  
  ClientUI["UI / Cockpit"] -->|GET /api/stream/sse| SSERoute["streamSSE() handler"]
  SSERoute --> InitialList["StreamStore.list() initial page"]
  SSERoute --> Sub["EventBus.subscribe()"]
  Bus -->|Event fired| SSERoute
  SSERoute -->|stream.writeSSE()| ClientUI
```
**Figure 2.3.2**: End-to-end data flow between HTTP emission routes, storage layers, event buses, and real-time SSE subscriptions.

Sources: `packages/daemon/src/routes/stream.ts`, `packages/daemon/src/domain/stream-store.ts`, `packages/daemon/test/stream-routes.test.ts`

---

## 4. Slow-Operation Logging and Request Measurement

To capture performance degradation and bottleneck operations across daemon execution, OpenRig implements a dedicated slow-operation recording pipeline (`SlowOpRecorder`) paired with request observation middleware.

### Instrumentation Constants and Parameters
* `SLOW_OPERATION_BARRIER_TIMEOUT_MS`: `250` [packages/daemon/test/slow-op-recorder.test.ts:74]()
* `SLOW_OPERATION_THRESHOLD_MS`: `250` [packages/daemon/test/slow-op-recorder.test.ts:75]()
* `SLOW_OPERATION_ROTATION_BYTES`: `1024 * 1024` (1 MB) [packages/daemon/test/slow-op-recorder.test.ts:76]()
* `SLOW_OPERATION_ROTATION_COUNT`: `3` [packages/daemon/test/slow-op-recorder.test.ts:77]()
* `SLOW_OPERATION_LOG_BASENAME`: `"slow-operations.jsonl"` [packages/daemon/test/slow-op-recorder.test.ts:78]()

### Request Measurement Middleware
The middleware `createSlowOpRequestMiddleware` wraps Hono routes to observe request latency measurement in a non-blocking `finally` block [packages/daemon/test/slow-op-recorder.test.ts:10](). Any measurement failure is caught locally and logged to ensure observation errors never alter route HTTP status codes or return payloads.

Sources: `packages/daemon/src/domain/slow-op-recorder.ts`, `packages/daemon/test/slow-op-recorder.test.ts`

---

# Page: Background Schedulers and Watchdogs

# Background Schedulers and Watchdogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/db/migrations/017_pod_namespace.ts](packages/daemon/src/db/migrations/017_pod_namespace.ts)
- [packages/daemon/src/domain/codex-thread-id.ts](packages/daemon/src/domain/codex-thread-id.ts)
- [packages/daemon/src/domain/event-bus.ts](packages/daemon/src/domain/event-bus.ts)
- [packages/daemon/src/domain/periodic-snapshot-scheduler.ts](packages/daemon/src/domain/periodic-snapshot-scheduler.ts)
- [packages/daemon/src/domain/pod-repository.ts](packages/daemon/src/domain/pod-repository.ts)
- [packages/daemon/src/domain/policies/context-usage-threshold.ts](packages/daemon/src/domain/policies/context-usage-threshold.ts)
- [packages/daemon/src/domain/policies/types.ts](packages/daemon/src/domain/policies/types.ts)
- [packages/daemon/src/domain/process-census.ts](packages/daemon/src/domain/process-census.ts)
- [packages/daemon/src/domain/queue-pickup.ts](packages/daemon/src/domain/queue-pickup.ts)
- [packages/daemon/src/domain/queue-stuck-sweep.ts](packages/daemon/src/domain/queue-stuck-sweep.ts)
- [packages/daemon/src/domain/resume-metadata-refresher.ts](packages/daemon/src/domain/resume-metadata-refresher.ts)
- [packages/daemon/src/domain/rig-mode/rig-mode-types.ts](packages/daemon/src/domain/rig-mode/rig-mode-types.ts)
- [packages/daemon/src/domain/rig-teardown.ts](packages/daemon/src/domain/rig-teardown.ts)
- [packages/daemon/src/domain/sync-site-wrap.ts](packages/daemon/src/domain/sync-site-wrap.ts)
- [packages/daemon/src/domain/watchdog-auto-registration.ts](packages/daemon/src/domain/watchdog-auto-registration.ts)
- [packages/daemon/src/domain/watchdog-jobs-repository.ts](packages/daemon/src/domain/watchdog-jobs-repository.ts)
- [packages/daemon/src/domain/watchdog-policy-engine.ts](packages/daemon/src/domain/watchdog-policy-engine.ts)
- [packages/daemon/src/routes/events.ts](packages/daemon/src/routes/events.ts)
- [packages/daemon/src/routes/watchdog.ts](packages/daemon/src/routes/watchdog.ts)
- [packages/daemon/test/claude-clear-resume.test.ts](packages/daemon/test/claude-clear-resume.test.ts)
- [packages/daemon/test/codex-thread-id.test.ts](packages/daemon/test/codex-thread-id.test.ts)
- [packages/daemon/test/control-plane-census.test.ts](packages/daemon/test/control-plane-census.test.ts)
- [packages/daemon/test/event-bus.test.ts](packages/daemon/test/event-bus.test.ts)
- [packages/daemon/test/event-nested-fanout.test.ts](packages/daemon/test/event-nested-fanout.test.ts)
- [packages/daemon/test/event-notify-envelope.test.ts](packages/daemon/test/event-notify-envelope.test.ts)
- [packages/daemon/test/events-route.test.ts](packages/daemon/test/events-route.test.ts)
- [packages/daemon/test/helpers/codex-state.ts](packages/daemon/test/helpers/codex-state.ts)
- [packages/daemon/test/keep-capture-on-kill-failure.test.ts](packages/daemon/test/keep-capture-on-kill-failure.test.ts)
- [packages/daemon/test/list-processes-async.test.ts](packages/daemon/test/list-processes-async.test.ts)
- [packages/daemon/test/periodic-snapshot-scheduler.test.ts](packages/daemon/test/periodic-snapshot-scheduler.test.ts)
- [packages/daemon/test/periodic-timer-overflow.test.ts](packages/daemon/test/periodic-timer-overflow.test.ts)
- [packages/daemon/test/pod-repository.test.ts](packages/daemon/test/pod-repository.test.ts)
- [packages/daemon/test/process-census.test.ts](packages/daemon/test/process-census.test.ts)
- [packages/daemon/test/queue-pickup.test.ts](packages/daemon/test/queue-pickup.test.ts)
- [packages/daemon/test/queue-stuck-sweep.test.ts](packages/daemon/test/queue-stuck-sweep.test.ts)
- [packages/daemon/test/queue-wake-ladder.test.ts](packages/daemon/test/queue-wake-ladder.test.ts)
- [packages/daemon/test/resume-metadata-refresher.test.ts](packages/daemon/test/resume-metadata-refresher.test.ts)
- [packages/daemon/test/rig-teardown.test.ts](packages/daemon/test/rig-teardown.test.ts)
- [packages/daemon/test/service-teardown-warning.test.ts](packages/daemon/test/service-teardown-warning.test.ts)
- [packages/daemon/test/watchdog-auto-registration.test.ts](packages/daemon/test/watchdog-auto-registration.test.ts)
- [packages/daemon/test/watchdog-jobs-repository.test.ts](packages/daemon/test/watchdog-jobs-repository.test.ts)
- [packages/daemon/test/watchdog-policy-engine.test.ts](packages/daemon/test/watchdog-policy-engine.test.ts)
- [packages/daemon/test/watchdog-routes.test.ts](packages/daemon/test/watchdog-routes.test.ts)
- [packages/daemon/test/watchdog-target-gen-wiring.test.ts](packages/daemon/test/watchdog-target-gen-wiring.test.ts)

</details>



## Purpose and Scope
This page details the background scheduler and watchdog subsystems within the OpenRig daemon. These modules manage asynchronous maintenance tasks, recurring snapshot captures, standing stuck sweeps, wake-and-escalate retry ladders, policy-driven event evaluations, and transcript-density context usage monitoring.

---

## 1. Watchdog Jobs Repository and Policy Engine

The daemon-native watchdog architecture combines persistent storage (`WatchdogJobsRepository`) with an evaluation engine (`WatchdogPolicyEngine`) to support automated schedules, reminders, artifact gates, and health monitors.

### Jobs Repository
`WatchdogJobsRepository` manages persistence against the `watchdog_jobs` SQLite table [packages/daemon/src/domain/watchdog-jobs-repository.ts:5-8](). It validates and registers jobs adhering to the ratified policy catalog (`PHASE_D_POLICIES`) [packages/daemon/src/domain/watchdog-jobs-repository.ts:24-45](). 

Each job record tracks:
* `jobId` and `policy` name [packages/daemon/src/domain/watchdog-jobs-repository.ts:54-55]()
* `specYaml` containing structured context and policy configurations [packages/daemon/src/domain/watchdog-jobs-repository.ts:56]()
* Target session specifiers (`targetSession`) and evaluation cadences (`intervalSeconds`) [packages/daemon/src/domain/watchdog-jobs-repository.ts:57-58]()
* Execution markers including `lastEvaluationAt`, `lastFireAt`, `actionable`, and job `state` (`active`, `stopped`, `terminal`) [packages/daemon/src/domain/watchdog-jobs-repository.ts:61-65]()

### Policy Engine
`WatchdogPolicyEngine` evaluates registered jobs against their respective policy definitions [packages/daemon/src/domain/watchdog-policy-engine.ts:16-38](). The engine loads built-in policies—including `periodic-reminder`, `artifact-pool-ready`, `edge-artifact-required`, and `context-usage-threshold`—and processes actions [packages/daemon/src/domain/watchdog-policy-engine.ts:123-131]().

To prevent noise during routine polling, evaluations returning quiet conditions populate `QUIET_SKIP_REASond` / `QUIET_SKIP_REASONS` (e.g., `not_due`, `context_usage_below_threshold`, `active_wake_not_due`), which suppresses redundant log emissions and Server-Sent Events (SSE) traffic [packages/daemon/src/domain/watchdog-policy-engine.ts:136-150]().

Title: Watchdog Policy Engine Evaluation Flow
```mermaid
graph TD
    WatchdogScheduler["WatchdogScheduler"] -->|Triggers Due Job| WatchdogPolicyEngine["WatchdogPolicyEngine.evaluateJob"]
    WatchdogPolicyEngine -->|Parses specYaml| PolicyJob["PolicyJob"]
    PolicyJob -->|Evaluates Policy| PolicyModule["Policy Implementation"]
    PolicyModule -->|Returns Action| ActionRouter{"Action Type"}
    ActionRouter -->|skip / quiet| Suppress["Quiet Skip Filtered by QUIET_SKIP_REASONS"]
    ActionRouter -->|send| ThrottleCheck["Active Wake Throttle Check"]
    ThrottleCheck -->|Throttled| Suppress
    ThrottleCheck -->|Due| Deliver["DeliveryFn Execution"]
    ActionRouter -->|terminal| Terminate["Mark Job Terminal in WatchdogJobsRepository"]
```
Sources: [packages/daemon/src/domain/watchdog-policy-engine.ts:16-38](), [packages/daemon/src/domain/watchdog-policy-engine.ts:123-150](), [packages/daemon/src/domain/watchdog-jobs-repository.ts:5-65]()

---

## 2. Stuck Sweeps and Wake-or-Escalate Ladders

When task handoffs or queue items fail to receive acknowledgment, the daemon deploys standing stuck sweeps and wake ladders to guarantee progress without silent lockups.

### Stuck Sweeps
The stuck sweep subsystem (`runStuckSweep`) identifies orphaned or deadlocked queue items across transitions, attaching diagnostic tags and flagging items for recovery [packages/daemon/src/domain/queue-stuck-sweep.ts:5-24](). It surfaces findings across four primary categories:
* `overdue-claim`: Claimed-never-closed past `closure_required_at` [packages/daemon/test/queue-stuck-sweep.test.ts:52-66]()
* `undelivered-wake`: Sender-believed-delivered-never-woken (minus rows with live S01 wake-retry ladders) [packages/daemon/test/queue-stuck-sweep.test.ts:7-14]()
* `unclaimed-obligation`: Created-with-destination rows carrying real obligations, unclaimed past a config-keyed age [packages/daemon/test/queue-stuck-sweep.test.ts:15-19]()
* `dangling-closure`: Terminal rows whose successor cannot be verified in the local store [packages/daemon/test/queue-stuck-sweep.test.ts:18-22]()

### Wake-or-Escalate Ladders
`runWakeLadderTick` drives the retry progression for unacknowledged batons or handoffs [packages/daemon/test/queue-wake-ladder.test.ts:1-14](). 
* **At-Least-Once Delivery**: The obligation row remains unique, but nudges are retried against destination sessions on a config-keyed schedule [packages/daemon/test/queue-wake-ladder.test.ts:7-10]().
* **Named Rungs**: If delivery attempts exhaust their retry cap, failures escalate sequentially through named rungs (destination orchestrator, then operator surface), recording every step into the `queue_transitions` and `queue_transition_wakes` tables [packages/daemon/test/queue-wake-ladder.test.ts:1-14]().

Title: Standing Stuck Sweep and Wake Ladder Architecture
```mermaid
graph TD
    StandingSweep["runStuckSweep"] -->|Scans QueueRepository| QueueItems["Queue Items & Transitions"]
    QueueItems -->|Classifies Findings| FindingRouter{"Finding Kind"}
    FindingRouter -->|overdue-claim| RouteClaim["Route Finding to Claimant"]
    FindingRouter -->|undelivered-wake| WakeLadder["runWakeLadderTick Retry Loop"]
    FindingRouter -->|unclaimed-obligation| RouteDest["Route to Destination Seat"]
    WakeLadder -->|Exhausts Rungs| EscalationLedger["queue_transition_wakes Ledger"]
```
Sources: [packages/daemon/src/domain/queue-stuck-sweep.ts:5-61](), [packages/daemon/test/queue-stuck-sweep.test.ts:1-35](), [packages/daemon/test/queue-wake-ladder.test.ts:1-14]()

---

## 3. Periodic Snapshots and Resume Metadata Refreshing

State recovery relies on periodic auto-snapshots coupled with live resume metadata inspection.

### Periodic Snapshot Scheduler
`PeriodicSnapshotScheduler` runs a background timer loop that evaluates active rigs and triggers `auto-periodic` checkpoints [packages/daemon/test/control-plane-census.test.ts:84-91](). It skips archived or stopped rigs (those lacking running sessions) and isolates errors per rig to ensure a failure in one topology does not crash the scheduler loop [packages/daemon/test/control-plane-census.test.ts:60-101](). Retention pruners enforce count bounds per snapshot kind [packages/daemon/test/control-plane-census.test.ts:84-91]().

### Resume Metadata Refresher & Codex Thread Resolution
Prior to serialization or snapshot capture, `ResumeMetadataRefresher` queries live pane processes using a single-cycle `ProcessCensus` to update session resume tokens [packages/daemon/src/domain/resume-metadata-refresher.ts:100-135]() and [packages/daemon/test/control-plane-census.test.ts:60-101](). 
* To eliminate event-loop blocking from subprocess calls (`ps eww`), `CodexThreadIdResolver` caches home directories and thread IDs per PID/identity, checking the default home directory first and caching successful non-default resolutions [packages/daemon/src/domain/codex-thread-id.ts:48-94]().
* Periodic checks utilize single-attempt discovery to prevent retry bursts [packages/daemon/test/resume-metadata-refresher.test.ts:57-84]().

Title: Periodic Snapshot and Process Census Flow
```mermaid
graph TD
    SchedulerTick["PeriodicSnapshotScheduler.tick()"] --> Census["ProcessCensus.list()"]
    Census --> Refresher["ResumeMetadataRefresher.refresh()"]
    Refresher --> PaneCheck["Get Pane PID via TmuxAdapter"]
    PaneCheck --> Resolver["CodexThreadIdResolver.resolve()"]
    Resolver --> CheckDefault["Default Home First (Zero Subprocess)"]
    CheckDefault -->|Miss| FallbackPS["Bounded PID-Home Cache / ps eww"]
    Resolver --> UpdateToken["SessionRegistry.updateResumeToken()"]
    UpdateToken --> Capture["SnapshotCapture.captureSnapshot()"]
```
Sources: [packages/daemon/src/domain/periodic-snapshot-scheduler.ts:1-35](), [packages/daemon/src/domain/resume-metadata-refresher.ts:35-128](), [packages/daemon/src/domain/codex-thread-id.ts:48-94](), [packages/daemon/test/control-plane-census.test.ts:60-101]()

---

## 4. Context Usage Thresholds and Provider Signal Monitoring

To prevent agents from hitting context walls, OpenRig monitors transcript byte densities and provider quotas.

### Context Usage Thresholds
Registered via the CLI or automatically configured via `WatchdogJobsRepository`, the `context-usage-threshold` watchdog tracks transcript sizes [packages/daemon/src/domain/watchdog-jobs-repository.ts:18-34](). Because transcripts scale densely, threshold watches alert consumers before token exhaustion occurs [packages/daemon/src/domain/policies/context-usage-threshold.ts:1-40](). Jobs evaluate explicit transcript paths or fall back to recorded session logs [packages/daemon/src/domain/watchdog-jobs-repository.ts:74-84]().

### Provider Signals
Provider telemetry normalizes usage data from Codex and Claude backends:
* Rate limit signals inspect account rate limit readings, categorizing unsupported probes or empty windows as explicit `unknown` rows rather than fabricated zeros [packages/daemon/src/domain/provider/provider-signals.ts:70-108]().
* Statusline signals parse sidecar Pro/Max subscription metrics or record missing statusline caches defensively [packages/daemon/src/domain/provider/provider-signals.ts:171-175]().

Title: Context Usage and Provider Telemetry Subsystem
```mermaid
graph TD
    Register["WatchdogJobsRepository.register()"] -->|Stores Job| JobRepo["watchdog_jobs Table"]
    JobRepo -->|Evaluates cadences| PolicyEngine["WatchdogPolicyEngine"]
    PolicyEngine -->|Runs Policy| ContextPolicy["contextUsageThresholdPolicy"]
    ContextPolicy -->|Measures Bytes| TranscriptFile["Transcript File / Sidecar"]
    PolicyEngine --> ProviderSig["provider-signals normalizer"]
    ProviderSig -->|Codex / Claude Quotas| StateStore["Metrics Ledger"]
```
Sources: [packages/daemon/src/domain/watchdog-jobs-repository.ts:18-84](), [packages/daemon/src/domain/watchdog-policy-engine.ts:1-38](), [packages/daemon/src/domain/policies/context-usage-threshold.ts:1-40]()

---

# Page: Rig Lifecycle and Orchestration

# Rig Lifecycle and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/domain/restore-orchestrator.ts](packages/daemon/src/domain/restore-orchestrator.ts)
- [packages/daemon/src/domain/rig-expansion-service.ts](packages/daemon/src/domain/rig-expansion-service.ts)
- [packages/daemon/src/domain/rig-repository.ts](packages/daemon/src/domain/rig-repository.ts)
- [packages/daemon/src/domain/rigspec-instantiator.ts](packages/daemon/src/domain/rigspec-instantiator.ts)
- [packages/daemon/src/domain/rigspec-preflight.ts](packages/daemon/src/domain/rigspec-preflight.ts)
- [packages/daemon/src/domain/runtime-adapter.ts](packages/daemon/src/domain/runtime-adapter.ts)
- [packages/daemon/src/domain/seat-attention-reconciler.ts](packages/daemon/src/domain/seat-attention-reconciler.ts)
- [packages/daemon/src/domain/startup-orchestrator.ts](packages/daemon/src/domain/startup-orchestrator.ts)
- [packages/daemon/src/domain/types.ts](packages/daemon/src/domain/types.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/startup.ts](packages/daemon/src/startup.ts)
- [packages/daemon/test/helpers/test-app.ts](packages/daemon/test/helpers/test-app.ts)
- [packages/daemon/test/permission-policy-discovery.test.ts](packages/daemon/test/permission-policy-discovery.test.ts)
- [packages/daemon/test/pod-rigspec-instantiator.test.ts](packages/daemon/test/pod-rigspec-instantiator.test.ts)
- [packages/daemon/test/reconcile-warning-order.test.ts](packages/daemon/test/reconcile-warning-order.test.ts)
- [packages/daemon/test/restore-orchestrator.test.ts](packages/daemon/test/restore-orchestrator.test.ts)
- [packages/daemon/test/rig-expansion-route.test.ts](packages/daemon/test/rig-expansion-route.test.ts)
- [packages/daemon/test/rig-repository.test.ts](packages/daemon/test/rig-repository.test.ts)
- [packages/daemon/test/seat-attention-reconciler.test.ts](packages/daemon/test/seat-attention-reconciler.test.ts)
- [packages/daemon/test/startup-orchestrator.test.ts](packages/daemon/test/startup-orchestrator.test.ts)

</details>



## Purpose and Scope

This parent page outlines how OpenRig specifies, instantiates, launches, snapshots, and restores coding topologies consisting of rigs, pods, and seats. The control plane manages agent lifecycles transactionally from declarative YAML configurations handled by `RigSpecCodec` [packages/daemon/src/domain/rigspec-instantiator.ts:16-17]() through persistence, container/terminal startup, runtime harness provisioning via `StartupOrchestrator` [packages/daemon/src/domain/startup-orchestrator.ts:121-136](), and state recovery managed by `RestoreOrchestrator` [packages/daemon/src/domain/restore-orchestrator.ts:151-156]().

For detailed technical references, refer to the child pages:
- [RigSpec and AgentSpec Schemas](#3.1) — YAML spec schema, codec, exporter, spec library, preflight validation, permission policies.
- [Instantiation, Bootstrap and Expansion](#3.2) — `PodRigInstantiator`, preflight, `BootstrapOrchestrator`, `RigExpansionService`, session naming, profile/agent manifest resolution.
- [Startup and Seat Lifecycle](#3.3) — `StartupOrchestrator`, `SeatLifecycleService` verbs, node launcher, handover/successor sessions, node inventory projections.
- [Snapshots, Restore and Crash Cart](#3.4) — `SnapshotCapture`, restore plan preview, `RestoreOrchestrator`, restore-check service, restore packets, crash cart recovery flow.
- [Bundles and Package Distribution](#3.5) — `RigBundle` assembly, integrity hashing, archive format, conflict detection, import/export and package install flows.

Diagram: Lifecycle Orchestration Flow (Natural Language to Code Entities)
```mermaid
graph TD
  Spec["YAML Spec Source"] -->|Parse & Validate| Codec["RigSpecCodec & RigSpecSchema"]
  Codec -->|Pipeline Orchestration| Boot["BootstrapOrchestrator"]
  Boot -->|Materialize Topology| Inst["PodRigInstantiator"]
  Inst -->|Provision Seats| Launch["StartupOrchestrator"]
  Launch -->|Capture State| Snap["SnapshotCapture"]
  Snap -->|Rehydrate Flow| Rest["RestoreOrchestrator"]
```
*Figure 1: High-level lifecycle orchestration flow bridging domain operations to core code components.*

Sources:
- [packages/daemon/src/domain/rigspec-instantiator.ts:33-160]()
- [packages/daemon/src/domain/bootstrap-orchestrator.ts:90-128]()
- [packages/daemon/src/domain/rigspec-codec.ts:1-15]()
- [packages/daemon/src/domain/restore-orchestrator.ts:151-170]()

---

## 3.1 RigSpec and AgentSpec Schemas

Rigs are defined via declarative schema specifications (`RigSpec` and `AgentSpec`) parsed through strict YAML codecs. Preflight validation executed by `RigSpecPreflight` [packages/daemon/src/domain/rigspec-preflight.ts:26-130]() ensures binary dependencies, workspace directories, permission policies, and runtime environments exist before any database mutations occur.

For full details on YAML validation rules, codecs, exporters, spec libraries, and permission policy attachments, see [RigSpec and AgentSpec Schemas](#3.1).

Sources:
- [packages/daemon/src/domain/rigspec-preflight.ts:23-125]()
- [packages/daemon/src/domain/rigspec-instantiator.ts:68-90]()

---

## 3.2 Instantiation, Bootstrap and Expansion

Instantiation materializes validated specifications into atomic database records across rigs, pods, and nodes. The `BootstrapOrchestrator` governs external dependency installations, package mapping, and runtime verification, while `RigExpansionService` dynamically grows active rig topologies at runtime [packages/daemon/src/domain/rigspec-instantiator.ts:104-145]().

Diagram: Instantiation and Expansion Code Architecture
```mermaid
graph TD
  UpCmd["upCommand / POST /api/up"] -->|Route Dispatch| UpRoute["upRoutes"]
  UpRoute -->|Invoke Bootstrap| Boot["BootstrapOrchestrator"]
  Boot -->|Materialize Pods| Inst["PodRigInstantiator"]
  Inst -->|Expand Live Rig| Expand["RigExpansionService"]
  Expand -->|Launch Nodes| Launcher["NodeLauncher"]
  Launcher -->|Register Session| SessReg["SessionRegistry"]
```
*Figure 2: Instantiation and expansion architecture mapping CLI/API requests to database and process registries.*

For details on `PodRigInstantiator`, preflight checks, `BootstrapOrchestrator`, `RigExpansionService`, session naming conventions, and manifest resolution, see [Instantiation, Bootstrap and Expansion](#3.2).

Sources:
- [packages/daemon/src/domain/rigspec-instantiator.ts:33-160]()
- [packages/daemon/src/domain/bootstrap-orchestrator.ts:90-160]()
- [packages/daemon/src/domain/rig-expansion-service.ts:23-127]()

---

## 3.3 Startup and Seat Lifecycle

Once topologies are materialized, `StartupOrchestrator` [packages/daemon/src/domain/startup-orchestrator.ts:121-136]() and session management services handle runtime harness startup, pre-launch file delivery, challenge-response verification, and readiness polling. Concurrently, seat lifecycle handlers track occupant tenures and generation stamps.

For details on startup sequences, seat lifecycles, node launchers, and handover mechanisms, see [Startup and Seat Lifecycle](#3.3).

Sources:
- [packages/daemon/src/domain/rigspec-instantiator.ts:144-161]()
- [packages/daemon/src/domain/startup-orchestrator.ts:1-136]()
- [packages/daemon/test/pod-rigspec-instantiator.test.ts:80-143]()

---

## 3.4 Snapshots, Restore and Crash Cart

State management centers around point-in-time snapshot capture and restorative rehydration. `SnapshotCapture` persists snapshot payloads into SQLite, while `RestoreOrchestrator` and restore check services coordinate rehydrate eligibility, plan previews, process lineage validation, and crash cart recovery.

For details on `SnapshotCapture`, restore plans, `RestoreOrchestrator`, and crash cart recovery flows, see [Snapshots, Restore and Crash Cart](#3.4).

Sources:
- [packages/daemon/src/domain/snapshot-capture.ts:1-50]()
- [packages/daemon/src/domain/restore-orchestrator.ts:151-200]()

---

## 3.5 Bundles and Package Distribution

To facilitate distribution across environments, rigs can be packaged into archive bundles (`RigBundle`). This subsystem handles bundle assembly, integrity hashing, archive structure validation, conflict detection, and import/export workflows.

For details on `RigBundle` assembly, archive formats, integrity hashing, and import/export flows, see [Bundles and Package Distribution](#3.5).

Sources:
- [packages/daemon/src/domain/bootstrap-orchestrator.ts:135-155]()
- [packages/daemon/src/domain/bundle-content-routing.ts:1-30]()

---

# Page: RigSpec and AgentSpec Schemas

# RigSpec and AgentSpec Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/agent.ts](packages/cli/src/commands/agent.ts)
- [packages/cli/src/commands/import.ts](packages/cli/src/commands/import.ts)
- [packages/cli/src/commands/restore.ts](packages/cli/src/commands/restore.ts)
- [packages/cli/src/commands/rig.ts](packages/cli/src/commands/rig.ts)
- [packages/cli/src/commands/snapshot.ts](packages/cli/src/commands/snapshot.ts)
- [packages/cli/src/commands/ui.ts](packages/cli/src/commands/ui.ts)
- [packages/cli/test/agent.test.ts](packages/cli/test/agent.test.ts)
- [packages/cli/test/export-import.test.ts](packages/cli/test/export-import.test.ts)
- [packages/cli/test/rig.test.ts](packages/cli/test/rig.test.ts)
- [packages/cli/test/snapshot-restore.test.ts](packages/cli/test/snapshot-restore.test.ts)
- [packages/cli/test/ui.test.ts](packages/cli/test/ui.test.ts)
- [packages/daemon/specs/agents/development/qa/guidance/role.md](packages/daemon/specs/agents/development/qa/guidance/role.md)
- [packages/daemon/specs/agents/shared/agent.yaml](packages/daemon/specs/agents/shared/agent.yaml)
- [packages/daemon/specs/agents/shared/runtime/claude-settings.fragment.json](packages/daemon/specs/agents/shared/runtime/claude-settings.fragment.json)
- [packages/daemon/specs/rigs/launch/secrets-manager/rig.yaml](packages/daemon/specs/rigs/launch/secrets-manager/rig.yaml)
- [packages/daemon/specs/rigs/launch/secrets-manager/secrets-manager.compose.yaml](packages/daemon/specs/rigs/launch/secrets-manager/secrets-manager.compose.yaml)
- [packages/daemon/src/domain/agent-preflight.ts](packages/daemon/src/domain/agent-preflight.ts)
- [packages/daemon/src/domain/rigspec-codec.ts](packages/daemon/src/domain/rigspec-codec.ts)
- [packages/daemon/src/domain/rigspec-exporter.ts](packages/daemon/src/domain/rigspec-exporter.ts)
- [packages/daemon/src/domain/rigspec-schema.ts](packages/daemon/src/domain/rigspec-schema.ts)
- [packages/daemon/src/domain/spec-validation-service.ts](packages/daemon/src/domain/spec-validation-service.ts)
- [packages/daemon/src/domain/startup-validation.ts](packages/daemon/src/domain/startup-validation.ts)
- [packages/daemon/src/domain/up-command-router.ts](packages/daemon/src/domain/up-command-router.ts)
- [packages/daemon/src/routes/agents.ts](packages/daemon/src/routes/agents.ts)
- [packages/daemon/src/routes/rigspec.ts](packages/daemon/src/routes/rigspec.ts)
- [packages/daemon/src/routes/snapshots.ts](packages/daemon/src/routes/snapshots.ts)
- [packages/daemon/test/agent-preflight.test.ts](packages/daemon/test/agent-preflight.test.ts)
- [packages/daemon/test/agentspec-restore.integration.test.ts](packages/daemon/test/agentspec-restore.integration.test.ts)
- [packages/daemon/test/agentspec-startup.integration.test.ts](packages/daemon/test/agentspec-startup.integration.test.ts)
- [packages/daemon/test/agnostic-rip-out.test.ts](packages/daemon/test/agnostic-rip-out.test.ts)
- [packages/daemon/test/context-pack-startup-files.test.ts](packages/daemon/test/context-pack-startup-files.test.ts)
- [packages/daemon/test/projection-planner-plugins.test.ts](packages/daemon/test/projection-planner-plugins.test.ts)
- [packages/daemon/test/rigspec-codec.test.ts](packages/daemon/test/rigspec-codec.test.ts)
- [packages/daemon/test/rigspec-exporter.test.ts](packages/daemon/test/rigspec-exporter.test.ts)
- [packages/daemon/test/rigspec-instantiator.test.ts](packages/daemon/test/rigspec-instantiator.test.ts)
- [packages/daemon/test/rigspec-local-validation.test.ts](packages/daemon/test/rigspec-local-validation.test.ts)
- [packages/daemon/test/rigspec-routes.test.ts](packages/daemon/test/rigspec-routes.test.ts)
- [packages/daemon/test/rigspec-schema.test.ts](packages/daemon/test/rigspec-schema.test.ts)
- [packages/daemon/test/slice16-starter-hygiene.test.ts](packages/daemon/test/slice16-starter-hygiene.test.ts)
- [packages/daemon/test/snapshots-routes.test.ts](packages/daemon/test/snapshots-routes.test.ts)
- [packages/daemon/test/spec-library-starters.test.ts](packages/daemon/test/spec-library-starters.test.ts)
- [packages/daemon/test/spec-validation-service.test.ts](packages/daemon/test/spec-validation-service.test.ts)
- [packages/daemon/test/up-command-router.test.ts](packages/daemon/test/up-command-router.test.ts)
- [scripts/check-cli-daemon-freshness.test.mjs](scripts/check-cli-daemon-freshness.test.mjs)

</details>



This page details the structural schemas, codecs, exporters, library services, preflight validation rules, and permission policies that govern OpenRig's declarative topologies (`RigSpec` and `AgentSpec`). OpenRig relies on YAML specifications to define multi-agent coding topologies consisting of pods, seats (members), inter-agent edges, workspace bindings, services, and continuity policies.

---

## 1. RigSpec and AgentSpec YAML Schemas

The declarative foundation of OpenRig rests on two primary YAML specifications: `RigSpec` (defining the overall multi-pod multi-agent topology, services, and workspace settings) and `AgentSpec` (defining individual agent profiles, packaged resources, runtime configurations, and skill assignments).

### RigSpec Structure (Pod-Aware v0.2)
A pod-aware RigSpec (`version: "0.2"`) organizes agents into logical **pods** (bounded contexts) and connects them via **edges**. Top-level fields include configuration for metadata, culture files, documentation assets, startup procedures, Docker Compose services, workspace roots, pods, and cross-pod edges [packages/daemon/src/domain/rigspec-schema.ts:47-58]().

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `version` | string | yes | Must be `"0.2"` for pod-aware specs [packages/daemon/src/domain/rigspec-schema.ts:118-119](). |
| `name` | string | yes | Rig name. Used in session naming (`{pod}-{member}@{name}`), snapshot identification, and spec library lookup [packages/daemon/src/domain/rigspec-schema.ts:118-119](). |
| `summary` | string | no | Human-readable description shown in the spec library and review surfaces [packages/daemon/src/domain/rigspec-schema.ts:101-102](). |
| `culture_file` | string | no | Relative path to a rig-wide culture or constitution file (must be safe; no `..`) [packages/daemon/src/domain/rigspec-schema.ts:122-129](). |
| `permission_policy` | string | no | Rig-level permission policy reference (`builtin:locked`, `builtin:standard`, `builtin:open`, `builtin:yolo`, or custom relative path) [packages/daemon/src/domain/rigspec-schema.ts:20](). |
| `managed_blocks` | map | no | Configuration for managed instruction blocks. Only `claude-code` is configurable, mapping to `CLAUDE.md` or `CLAUDE.local.md` [packages/daemon/src/domain/rigspec-schema.ts:63-76](). |
| `docs` | Doc[] | no | Documentation files accompanying the rig in bundles [packages/daemon/src/domain/rigspec-schema.ts:132-146](). |
| `startup` | StartupBlock | no | Rig-level startup files and actions applied to all members [packages/daemon/src/domain/rigspec-schema.ts:108](). |
| `services` | ServicesBlock | no | Optional managed services (Docker Compose configuration, health checks, surfaces, checkpoints) [packages/daemon/src/domain/rigspec-schema.ts:109](). |
| `pods` | Pod[] | yes | At least one pod required. Each pod contains members and pod-local edges [packages/daemon/src/domain/rigspec-schema.ts:124](). |
| `edges` | CrossPodEdge[] | no | Cross-pod edges connecting members across different pods using fully-qualified `pod.member` IDs [packages/daemon/src/domain/rigspec-schema.ts:30](). |

### AgentSpec Structure (`agent.yaml`)
Agent specs define reusable agent packages containing metadata, skill bindings, plugin references, runtime resource fragments (such as Claude settings fragments or Codex TOML configs), and execution profiles [packages/daemon/specs/agents/shared/agent.yaml:1-69]().

```yaml
name: implementer
version: "1.0"
description: Core implementation agent for development pods

resources:
  skills:
    - id: test-driven-development
      path: skills/process/test-driven-development
    - id: systematic-debugging
      path: skills/process/systematic-debugging
  plugins:
    - id: openrig-core
      source:
        kind: local
        path: ~/.openrig/plugins/openrig-core

profiles:
  default:
    runtime: claude-code
    model: claude-opus-4-6
```

### Diagram: Spec-to-Translation Pipeline
This diagram illustrates how human-authored natural language YAML specifications translate through parser and validator code entities into runtime state models.

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["rig.yaml"] --> B["agent.yaml"]
  end

  subgraph "Code Entity Space"
    A --> C["RigSpecCodec.parse()"]
    B --> D["parseAgentSpec()"]
    C --> E["RigSpecSchema.validate()"]
    D --> F["validateAgentSpec()"]
    E --> G["PodRigInstantiator.instantiate()"]
    F --> G
  end

  Sources: [packages/daemon/src/domain/rigspec-schema.ts:99-112](), [packages/daemon/src/domain/rigspec-codec.ts:91-95]()
```

Sources: `packages/daemon/src/domain/rigspec-schema.ts:47-90`, `packages/daemon/src/domain/rigspec-codec.ts:91-125`, `packages/daemon/specs/agents/shared/agent.yaml:1-70`

---

## 2. Codec and Exporter Architecture

The codec and exporter subsystems handle bidirectional conversion between YAML text, in-memory TypeScript type structures (`RigSpec`, `LegacyRigSpec`), and database-persisted rig relational records (`RigRepository`, `PodRepository`, `SessionRegistry`).

### Codec Implementation
`RigSpecCodec` provides static methods `parse()` and `serialize()` utilizing the `yaml` package [packages/daemon/src/domain/rigspec-codec.ts:91-95](). To prevent silent data loss during round-trips, the codec utilizes compile-time completeness assertions over union types such as `SessionSourceSpec` and `RigServicesSpec` (`SERVICES_FIELD_EMITTERS`) [packages/daemon/src/domain/rigspec-codec.ts:16-52]().

### Exporter Implementation
`RigSpecExporter` inspects a persisted running rig via `RigRepository`, `PodRepository`, and `SessionRegistry` to generate an exportable spec object [packages/daemon/src/domain/rigspec-exporter.ts:16-33](). It detects whether a rig is pod-aware (checking if any node has a `podId` or if pods exist explicitly) and dispatches either `exportPodAware()` or `exportLegacy()` [packages/daemon/src/domain/rigspec-exporter.ts:35-50](). Member restore policies, role declarations, and raw permission policy references are preserved during export [packages/daemon/src/domain/rigspec-exporter.ts:144-169]().

### Diagram: Codec and Exporter Data Flow

```mermaid
graph TD
  subgraph "Code Entity Space"
    A["RigSpecCodec.serialize()"] -->| "RigSpec Object" | B["YAML String Output"]
    C["RigSpecCodec.parse()"] -->| "YAML String Input" | D["Raw Parsed Object"]
    E["RigSpecExporter.exportRig()"] -->| "Database State" | F["RigWithRelations"]
    F --> G["RigSpecExporter.exportPodAware()"]
    G --> H["RigSpec / LegacyRigSpec Structure"]
  end

  Sources: [packages/daemon/src/domain/rigspec-codec.ts:91-125](), [packages/daemon/src/domain/rigspec-exporter.ts:35-50]()
```

Sources: `packages/daemon/src/domain/rigspec-codec.ts:1-141`, `packages/daemon/src/domain/rigspec-exporter.ts:16-170`

---

## 3. Spec Library and Review Service

OpenRig includes built-in starter rigs and agent manifests stored under `packages/daemon/specs/` and managed via library services.

### SpecLibraryService and SpecReviewService
* **`SpecLibraryService`**: Discovers, indexes, and loads starter specs and agent manifests from the library root (`packages/daemon/specs`).
* **`SpecReviewService`**: Performs deep structural reviews on rig specs via methods like `reviewRigSpec()`, validating formatting, required metadata, and schema version compatibility [packages/daemon/test/spec-library-starters.test.ts:5-6]().

### Starter Rigs and Kernel Agents
The spec library indexes canonical starter rigs (such as `rigs/launch/starter/rig.yaml`, `rigs/focused/code-review/rig.yaml`, and `rigs/launch/kernel/`) along with kernel agent specs (`rigs/launch/kernel/agents/...`) [packages/daemon/test/spec-library-starters.test.ts:13-60](). Strict static assertions ensure that deprecated key paths (such as `resources.hooks` or `profiles.*.uses.hooks`) are prohibited across all starter and kernel agent specs [packages/daemon/test/spec-library-starters.test.ts:83-86]().

Sources: `packages/daemon/test/spec-library-starters.test.ts:1-177`, `packages/daemon/specs/agents/shared/agent.yaml:1-70`

---

## 4. Preflight Validation Engine

Before any rig is instantiated or materialized, the daemon runs comprehensive preflight checks to guarantee structural integrity, filesystem safety, and dependency acyclicity.

### Preflight Checks (`rigspec-preflight.ts`)
The `rigPreflight` function validates:
1. **Syntax and Schema Validity**: Ensures all fields conform to `RigSpecSchema`.
2. **File Path Safety**: Verifies that `culture_file`, documentation paths, and startup files do not escape the rig root via path traversal (`validateSafePath`) [packages/daemon/src/domain/rigspec-schema.ts:122-128]().
3. **Agent Reference Resolvability**: Confirms that referenced agent manifests exist in the library or local filesystem.
4. **Launch Dependency Acyclicity**: `assertAcyclicLaunchDependencyGraph()` constructs a directed graph of members and edges (`delegates_to`, `spawned_by`) and executes a topological sort to detect dependency cycles [packages/daemon/test/spec-library-starters.test.ts:103-169](). If a cycle is detected, instantiation is aborted with a `cycle_error` status code [packages/daemon/src/routes/rigspec.ts:94]().

Sources: `packages/daemon/src/domain/rigspec-schema.ts:63-128`, `packages/daemon/test/spec-library-starters.test.ts:103-169`, `packages/daemon/src/routes/rigspec.ts:91-102`

---

## 5. Permission Policies

Permission policies regulate the capability boundaries and tool permissions of agents within a rig or individual seat.

### Policy References and Resolution
A permission policy can be attached at either the rig level or individual member level using the `permission_policy` field [packages/daemon/src/domain/rigspec-schema.ts:48-54](). Policies fall into two categories:
1. **Built-in Policies**: Read-only policies referenced by prefix (`builtin:locked`, `builtin:standard`, `builtin:open`, `builtin:yolo`).
2. **Custom Policy Files**: Relative paths to Markdown policy documents within the project.

Validation of policy references is handled by `validatePermissionPolicyRef`, ensuring that custom paths remain safe and built-in names match the recognized enumeration [packages/daemon/src/domain/rigspec-schema.ts:20](). Member-level permission policies take precedence over rig-level defaults.

Sources: `packages/daemon/src/domain/rigspec-schema.ts:1-24`, `packages/daemon/specs/agents/shared/agent.yaml:1-70`

---

# Page: Instantiation, Bootstrap and Expansion

# Instantiation, Bootstrap and Expansion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/skill.ts](packages/cli/src/commands/skill.ts)
- [packages/cli/src/commands/up.ts](packages/cli/src/commands/up.ts)
- [packages/cli/test/context-work-install.test.ts](packages/cli/test/context-work-install.test.ts)
- [packages/cli/test/skill-loadout.test.ts](packages/cli/test/skill-loadout.test.ts)
- [packages/cli/test/up-restore-decision.test.ts](packages/cli/test/up-restore-decision.test.ts)
- [packages/cli/test/up.test.ts](packages/cli/test/up.test.ts)
- [packages/daemon/src/domain/active-occupant.ts](packages/daemon/src/domain/active-occupant.ts)
- [packages/daemon/src/domain/agent-manifest.ts](packages/daemon/src/domain/agent-manifest.ts)
- [packages/daemon/src/domain/bootstrap-orchestrator.ts](packages/daemon/src/domain/bootstrap-orchestrator.ts)
- [packages/daemon/src/domain/fresh-occupant-relation.ts](packages/daemon/src/domain/fresh-occupant-relation.ts)
- [packages/daemon/src/domain/profile-resolver.ts](packages/daemon/src/domain/profile-resolver.ts)
- [packages/daemon/src/domain/rehydrate-eligibility.ts](packages/daemon/src/domain/rehydrate-eligibility.ts)
- [packages/daemon/src/domain/restore-plan-preview.ts](packages/daemon/src/domain/restore-plan-preview.ts)
- [packages/daemon/src/domain/rig-expansion-service.ts](packages/daemon/src/domain/rig-expansion-service.ts)
- [packages/daemon/src/domain/rig-repository.ts](packages/daemon/src/domain/rig-repository.ts)
- [packages/daemon/src/domain/rigspec-instantiator.ts](packages/daemon/src/domain/rigspec-instantiator.ts)
- [packages/daemon/src/domain/rigspec-preflight.ts](packages/daemon/src/domain/rigspec-preflight.ts)
- [packages/daemon/src/domain/skill-catalog.ts](packages/daemon/src/domain/skill-catalog.ts)
- [packages/daemon/src/domain/snapshot-capture.ts](packages/daemon/src/domain/snapshot-capture.ts)
- [packages/daemon/src/domain/types.ts](packages/daemon/src/domain/types.ts)
- [packages/daemon/src/routes/rigs.ts](packages/daemon/src/routes/rigs.ts)
- [packages/daemon/src/routes/up.ts](packages/daemon/src/routes/up.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/startup.ts](packages/daemon/src/startup.ts)
- [packages/daemon/test/agent-manifest.test.ts](packages/daemon/test/agent-manifest.test.ts)
- [packages/daemon/test/bootstrap-orchestrator.test.ts](packages/daemon/test/bootstrap-orchestrator.test.ts)
- [packages/daemon/test/bundle-local-skills.test.ts](packages/daemon/test/bundle-local-skills.test.ts)
- [packages/daemon/test/helpers/test-app.ts](packages/daemon/test/helpers/test-app.ts)
- [packages/daemon/test/permission-policy-discovery.test.ts](packages/daemon/test/permission-policy-discovery.test.ts)
- [packages/daemon/test/pod-rigspec-instantiator.test.ts](packages/daemon/test/pod-rigspec-instantiator.test.ts)
- [packages/daemon/test/profile-resolver.test.ts](packages/daemon/test/profile-resolver.test.ts)
- [packages/daemon/test/reconcile-warning-order.test.ts](packages/daemon/test/reconcile-warning-order.test.ts)
- [packages/daemon/test/restore-plan-preview.test.ts](packages/daemon/test/restore-plan-preview.test.ts)
- [packages/daemon/test/rig-expansion-route.test.ts](packages/daemon/test/rig-expansion-route.test.ts)
- [packages/daemon/test/rig-repository.test.ts](packages/daemon/test/rig-repository.test.ts)
- [packages/daemon/test/rigs-routes.test.ts](packages/daemon/test/rigs-routes.test.ts)
- [packages/daemon/test/skill-catalog-loadout.test.ts](packages/daemon/test/skill-catalog-loadout.test.ts)
- [packages/daemon/test/snapshot-capture.test.ts](packages/daemon/test/snapshot-capture.test.ts)
- [packages/daemon/test/up-route.test.ts](packages/daemon/test/up-route.test.ts)

</details>



## Purpose and Scope

This document details the mechanics of specification ingestion, safety preflighting, database materialization, multi-node startup orchestration, live topological expansion, and agent profile resolution within OpenRig. It covers the core orchestration engines—`PodRigInstantiator`, `RigSpecPreflight`, `BootstrapOrchestrator`, and `RigExpansionService`—alongside manifest processing in `AgentSpec` and `profile-resolver`.

Sources: `packages/daemon/src/domain/rigspec-instantiator.ts:33-169`, `packages/daemon/src/domain/rigspec-preflight.ts:26-130`, `packages/daemon/src/domain/bootstrap-orchestrator.ts:102-151`, `packages/daemon/src/domain/rig-expansion-service.ts:23-127`

---

## 1. Rig Instantiation Pipeline (`PodRigInstantiator`)

The instantiation subsystem transforms a declarative rig specification (`RigSpec`) into a running multi-agent topology backed by SQLite persistence and tmux/cmux terminal sessions. Managed by `PodRigInstantiator` (and its legacy counterpart `RigInstantiator`), the workflow flows through validation, running-name guards, preflight gating, dependency-ordered launch computation, atomic database materialization, and process spawning.

```mermaid
graph TD
    Input["RigSpecYAML / Object"] --> Codec["RigSpecCodec.parse"]
    Codec --> Schema["RigSpecSchema.validate"]
    Schema --> NameGuard["checkRunningNameGuard"]
    NameGuard --> Preflight["RigSpecPreflight.check"]
    Preflight --> LaunchOrder["computeLaunchOrder"]
    LaunchOrder --> Materialize["Database Transaction: Rig + Pods + Nodes + Edges"]
    Materialize --> Launcher["NodeLauncher.launchNode"]
    Launcher --> Active["Running Terminals"]

    subgraph CodeSpace
        Codec
        Schema
        NameGuard
        Preflight
        LaunchOrder
        Materialize
        Launcher
    end
```
*Figure 1: Instantiation execution pipeline mapping inputs to active node runtimes.*

### Instantiation Stages

1. **Parsing and Validation**: Specifications are serialized and validated against the schema defined in `packages/daemon/src/domain/rigspec-instantiator.ts:68-74`.
2. **Running Name Guard**: Executes `checkRunningNameGuard()` to prevent conflicting instantiations when an active rig with the same name already exists (`packages/daemon/src/domain/rigspec-instantiator.ts:80-84`).
3. **Preflight Checks**: Verifies environment readiness, binary presence, and naming rules (`packages/daemon/src/domain/rigspec-instantiator.ts:87-90`).
4. **Topological Launch Order**: Computes creation order based on dependency edges (`delegates_to`, `spawned_by`) to detect circular dependencies early (`packages/daemon/src/domain/rigspec-instantiator.ts:92-102`).
5. **Atomic Materialization**: Opens a database transaction via `better-sqlite3` to persist the rig, its pods, seats/nodes, and interconnecting edges (`packages/daemon/src/domain/rigspec-instantiator.ts:108-135`).
6. **Node Launch**: Iterates through the computed launch order, invoking `NodeLauncher.launchNode()` for each logical node (`packages/daemon/src/domain/rigspec-instantiator.ts:151-160`). If all nodes fail, orphan tmux sessions and the database record are cleaned up.

Sources: `packages/daemon/src/domain/rigspec-instantiator.ts:33-169`, `packages/daemon/src/domain/rigspec-preflight.ts:26-130`

---

## 2. Preflight Analysis and Safety Rails (`RigSpecPreflight`)

Before any database record is created or terminal session spawned, `RigSpecPreflight` evaluates the target rig specification for structural and environmental compatibility.

### Preflight Checks Performed

* **Session Name Validation**: Verifies that derived session names conform to naming conventions (`packages/daemon/src/domain/rigspec-preflight.ts:46-51`).
* **Reserved Rig Names**: Refuses rig names that collide with virtual-domain tokens (such as `external`), preventing ambiguity in agent-to-agent message routing (`packages/daemon/src/domain/rigspec-preflight.ts:58-61`).
* **Name Collisions**: Inspects `RigRepository` to ensure the rig name does not already exist (`packages/daemon/src/domain/rigspec-preflight.ts:63-66`).
* **tmux Session Collisions**: Queries `TmuxAdapter.hasSession()` to check for active sessions matching the derived names (`packages/daemon/src/domain/rigspec-preflight.ts:69-77`).
* **Working Directory (`cwd`) Existence**: Asserts that every node's working directory exists and is an accessible directory (`packages/daemon/src/domain/rigspec-preflight.ts:79-94`).
* **Runtime Binary Probes**: Executes capability probes (`claude --version`, `codex --version`, `pi --version`, `omp --version`) for supported runtimes (`claude-code`, `codex`, `pi`, `omp`, `terminal`, `stub`) (`packages/daemon/src/domain/rigspec-preflight.ts:96-112, 147-149`).
* **cmux Layout Hints**: Issues warnings if surface hints or workspaces are requested while `cmux` is unavailable (`packages/daemon/src/domain/rigspec-preflight.ts:114-122`).

Sources: `packages/daemon/src/domain/rigspec-preflight.ts:26-130, 147-149`

---

## 3. Bootstrap Orchestration (`BootstrapOrchestrator`)

The `BootstrapOrchestrator` manages high-level provisioning workflows, coordinating external packages, runtime verification, requirements probes, and downstream instantiation.

```mermaid
graph TD
    Opts["BootstrapOptions (mode, sourceRef)"] --> ModeCheck{"BootstrapMode"}
    ModeCheck -->|plan| PlanStage["Generate Action Plan & Keys"]
    ModeCheck -->|apply| ApplyStage["Execute Staged Pipeline"]
    
    ApplyStage --> ResolveSpec["Stage 1: Resolve Spec / Bundle"]
    ResolveSpec --> RuntimeVerify["Stage 2: RuntimeVerifier"]
    RuntimeVerify --> Probes["Stage 3: RequirementsProbeRegistry"]
    Probes --> InstallPlan["Stage 4: ExternalInstallPlanner"]
    InstallPlan --> ExecuteInstall["Stage 5: ExternalInstallExecutor"]
    ExecuteInstall --> Instantiate["Stage 6: RigInstantiator.instantiate"]

    subgraph CodeSpace
        BootstrapOrchestrator
        RuntimeVerify
        Probes
        InstallPlan
        ExecuteInstall
        Instantiate
    end
```
*Figure 2: Bootstrap execution flow across plan and apply modes.*

### Bootstrap Stages and Lifecycle

* **Concurrency Control**: Implements in-memory source path locking via `tryAcquire()` and `release()` to prevent concurrent bootstraps targeting the same workspace path (`packages/daemon/src/domain/bootstrap-orchestrator.ts:107-117`).
* **Bundle and Spec Resolution**: Supports `rig_spec` and `rig_bundle` source kinds, unpacking archives into temporary directories when necessary (`packages/daemon/src/domain/bootstrap-orchestrator.ts:137-151`).
* **Transactional Staging**: Executes a staged pipeline (Resolve, Verify, Probe, Plan, Execute, Instantiate) recording progress through `BootstrapRepository` (`packages/daemon/src/domain/bootstrap-orchestrator.ts:102-151`).

Sources: `packages/daemon/src/domain/bootstrap-orchestrator.ts:102-151`

---

## 4. Live Rig Expansion (`RigExpansionService`)

`RigExpansionService` enables dynamic extension of running rigs by adding new pods and seats without restarting existing nodes.

### Expansion Workflow

1. **Rig Validation**: Verifies that the target rig ID exists in `RigRepository` (`packages/daemon/src/domain/rig-expansion-service.ts:31-35`).
2. **Synthetic Spec Generation**: Constructs a structured single-pod specification object via `buildExpansionSpecObject()` containing member profiles, runtimes, working directories, and cross-pod edges (`packages/daemon/src/domain/rig-expansion-service.ts:41-42, 129-168`).
3. **Structured Materialization**: Invokes `podInstantiator.materializeStructured()` to persist the new pod namespace and nodes while suppressing summary events (`packages/daemon/src/domain/rig-expansion-service.ts:45-49`).
4. **Targeted Node Launch**: Calls `podInstantiator.launchValidatedSpec()` to launch the newly materialized nodes without disturbing running sessions (`packages/daemon/src/domain/rig-expansion-service.ts:74-78`).
5. **Event Emission**: Emits a `rig.expanded` event to `EventBus` detailing node outcomes, failure retry targets, and warnings (`packages/daemon/src/domain/rig-expansion-service.ts:108-116`).

Sources: `packages/daemon/src/domain/rig-expansion-service.ts:23-127`

---

## 5. Manifest Resolution and Profiles (`AgentSpec` & `profile-resolver`)

Agent behaviors, resource attachments, and runtime parameters are defined in agent manifests (`AgentSpec`) and resolved against rig contexts through `profile-resolver`.

### Profile and Resource Resolution

* **Manifest Parsing**: `parseAgentSpec()` reads raw YAML definitions for agent metadata, imports, startup scripts, and resource definitions (`packages/daemon/src/domain/agent-manifest.ts:133-140`).
* **Compaction Strategy Normalization**: `canonicalCompactionStrategy()` maps deprecated aliases (such as `harness_native` to `default-compaction`, `pod_continuity` to `handover`) to canonical execution strategies (`packages/daemon/src/domain/agent-manifest.ts:22-32`).
* **Resource Pool Merging**: `resolveNodeConfig()` combines base agent resources and imported specifications into a unified pool, enforcing most-specific-wins precedence where rig-local declarations override discovered or imported assets (`packages/daemon/src/domain/profile-resolver.ts:115-168`).

Sources: `packages/daemon/src/domain/agent-manifest.ts:22-140`, `packages/daemon/src/domain/profile-resolver.ts:115-173`

---

# Page: Startup and Seat Lifecycle

# Startup and Seat Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/launch.ts](packages/cli/src/commands/launch.ts)
- [packages/cli/src/commands/seat.ts](packages/cli/src/commands/seat.ts)
- [packages/cli/src/launch-plan-guard.ts](packages/cli/src/launch-plan-guard.ts)
- [packages/cli/test/bundle-link-commands.test.ts](packages/cli/test/bundle-link-commands.test.ts)
- [packages/cli/test/launch-plan-guard.test.ts](packages/cli/test/launch-plan-guard.test.ts)
- [packages/cli/test/launch.test.ts](packages/cli/test/launch.test.ts)
- [packages/cli/test/remote-http-ops.test.ts](packages/cli/test/remote-http-ops.test.ts)
- [packages/cli/test/seat-lifecycle-verbs.test.ts](packages/cli/test/seat-lifecycle-verbs.test.ts)
- [packages/cli/test/seat.test.ts](packages/cli/test/seat.test.ts)
- [packages/cli/test/up-attention-render.test.ts](packages/cli/test/up-attention-render.test.ts)
- [packages/daemon/src/db/migrations/058_rig_policy_provenance.ts](packages/daemon/src/db/migrations/058_rig_policy_provenance.ts)
- [packages/daemon/src/domain/daemon-version.ts](packages/daemon/src/domain/daemon-version.ts)
- [packages/daemon/src/domain/node-cmux-service.ts](packages/daemon/src/domain/node-cmux-service.ts)
- [packages/daemon/src/domain/occupant-invalidator.ts](packages/daemon/src/domain/occupant-invalidator.ts)
- [packages/daemon/src/domain/permission-policy/policy-ref.ts](packages/daemon/src/domain/permission-policy/policy-ref.ts)
- [packages/daemon/src/domain/rebuild-priming-chain.ts](packages/daemon/src/domain/rebuild-priming-chain.ts)
- [packages/daemon/src/domain/restore-orchestrator.ts](packages/daemon/src/domain/restore-orchestrator.ts)
- [packages/daemon/src/domain/runtime-adapter.ts](packages/daemon/src/domain/runtime-adapter.ts)
- [packages/daemon/src/domain/seat-attention-reconciler.ts](packages/daemon/src/domain/seat-attention-reconciler.ts)
- [packages/daemon/src/domain/seat-handover-planner.ts](packages/daemon/src/domain/seat-handover-planner.ts)
- [packages/daemon/src/domain/seat-handover-service.ts](packages/daemon/src/domain/seat-handover-service.ts)
- [packages/daemon/src/domain/seat-lifecycle-service.ts](packages/daemon/src/domain/seat-lifecycle-service.ts)
- [packages/daemon/src/domain/startup-orchestrator.ts](packages/daemon/src/domain/startup-orchestrator.ts)
- [packages/daemon/src/domain/successor-session-launcher.ts](packages/daemon/src/domain/successor-session-launcher.ts)
- [packages/daemon/src/routes/seat.ts](packages/daemon/src/routes/seat.ts)
- [packages/daemon/src/routes/sessions.ts](packages/daemon/src/routes/sessions.ts)
- [packages/daemon/src/routes/startup.ts](packages/daemon/src/routes/startup.ts)
- [packages/daemon/test/bundle-source-identity.test.ts](packages/daemon/test/bundle-source-identity.test.ts)
- [packages/daemon/test/daemon-version.test.ts](packages/daemon/test/daemon-version.test.ts)
- [packages/daemon/test/deliberate-none-amendment.test.ts](packages/daemon/test/deliberate-none-amendment.test.ts)
- [packages/daemon/test/handover-park-wake-continuity.test.ts](packages/daemon/test/handover-park-wake-continuity.test.ts)
- [packages/daemon/test/helpers/seed-host-shaped.ts](packages/daemon/test/helpers/seed-host-shaped.ts)
- [packages/daemon/test/launch-node-subset.test.ts](packages/daemon/test/launch-node-subset.test.ts)
- [packages/daemon/test/occupant-invalidator.test.ts](packages/daemon/test/occupant-invalidator.test.ts)
- [packages/daemon/test/permission-policy-lifecycle.test.ts](packages/daemon/test/permission-policy-lifecycle.test.ts)
- [packages/daemon/test/permission-policy-plumb.test.ts](packages/daemon/test/permission-policy-plumb.test.ts)
- [packages/daemon/test/permission-policy-r2-adversarial.test.ts](packages/daemon/test/permission-policy-r2-adversarial.test.ts)
- [packages/daemon/test/permission-policy-ref.test.ts](packages/daemon/test/permission-policy-ref.test.ts)
- [packages/daemon/test/restore-orchestrator.test.ts](packages/daemon/test/restore-orchestrator.test.ts)
- [packages/daemon/test/seat-attention-reconciler.test.ts](packages/daemon/test/seat-attention-reconciler.test.ts)
- [packages/daemon/test/seat-fresh-launch.test.ts](packages/daemon/test/seat-fresh-launch.test.ts)
- [packages/daemon/test/seat-handover-planner.test.ts](packages/daemon/test/seat-handover-planner.test.ts)
- [packages/daemon/test/seat-handover-service.test.ts](packages/daemon/test/seat-handover-service.test.ts)
- [packages/daemon/test/seat-handover-sources.test.ts](packages/daemon/test/seat-handover-sources.test.ts)
- [packages/daemon/test/seat-lifecycle-route.test.ts](packages/daemon/test/seat-lifecycle-route.test.ts)
- [packages/daemon/test/seat-lifecycle-service.test.ts](packages/daemon/test/seat-lifecycle-service.test.ts)
- [packages/daemon/test/session-source-fork.test.ts](packages/daemon/test/session-source-fork.test.ts)
- [packages/daemon/test/sessions-routes.test.ts](packages/daemon/test/sessions-routes.test.ts)
- [packages/daemon/test/startup-orchestrator.test.ts](packages/daemon/test/startup-orchestrator.test.ts)
- [packages/daemon/test/successor-session-launcher.test.ts](packages/daemon/test/successor-session-launcher.test.ts)

</details>



## Purpose and Scope

This document specifies the technical implementation of OpenRig's startup orchestration, seat lifecycle management, handover/successor mechanics, and node inventory projections. It covers how nodes transition from static specifications (`RigSpec`/`AgentSpec`) into live, tmux-backed agent sessions via `StartupOrchestrator`, how operators mutate seat configurations and terminate or clean sessions through `SeatLifecycleService`, how conversational continuity is preserved during handovers using `SeatHandoverService`, and how runtime state is projected by the node inventory subsystem.

---

## 1. Startup Orchestration and Node Launch

The startup pipeline transforms a registered node and its projected workspace files into an active, verified agent session running inside a `tmux` pane. The process is divided between session/binding allocation and `StartupOrchestrator`, which executes runtime delivery, adapter launch, and readiness verification.

### Core Implementation & Sequence

1. **Session & Binding Initiation**: The node launcher registers a new session record in the database via `SessionRegistry` and allocates a tmux session/pane binding [packages/daemon/test/startup-orchestrator.test.ts:119-124]().
2. **Pending Transition**: `StartupOrchestrator.startNode()` marks the session startup status as `pending` and emits startup telemetry [packages/daemon/src/domain/startup-orchestrator.ts:145-146]().
3. **Resource & File Delivery**: Files such as managed instruction blocks, startup guidance, and skills are projected into the filesystem and delivered to the working directory [packages/daemon/src/domain/startup-orchestrator.ts:132-133]().
4. **Harness Launch**: The runtime adapter (`RuntimeAdapter.launchHarness()`) spawns the agent process inside the target `tmux` session [packages/daemon/src/domain/startup-orchestrator.ts:38-44]().
5. **Readiness Verification**: The orchestrator polls the runtime readiness check (`checkReady()`) with exponential backoff until a `ready` status or timeout is reached [packages/daemon/src/domain/startup-orchestrator.ts:40]().

```mermaid
graph TD
    subcode["Code Entity Space: Startup & Launch"]
        NL["NodeLauncher"] -->|registerSession| SR["SessionRegistry"]
        SO["StartupOrchestrator"] -->|startNode| RA["RuntimeAdapter.launchHarness"]
        SO -->|pollReadiness| TA["TmuxAdapter"]
        SO -->|persistContext| DB[(SQLite DB)]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `packages/daemon/src/domain/startup-orchestrator.ts`, `packages/daemon/test/startup-orchestrator.test.ts`

---

## 2. Seat Lifecycle Service and Verbs

The `SeatLifecycleService` manages runtime alterations to active seats. It provides atomic verbs for changing agent models, stopping sessions, and cleaning up stale bindings or exited processes. Each verb writes an audit trail to the event bus in the same transaction as the database mutation [packages/daemon/src/routes/seat.ts:12-14]().

### Supported Seat Verbs and Routes

* **Model Changes**: Updates the pinned model specification on a node and emits an audit event recording the previous model, new model, reason, and operator identity.
* **Session Termination**: Gracefully terminates an active agent session within a tmux pane while recording the termination reason and operator [packages/daemon/src/routes/seat.ts:94-115]().
* **Seat Cleanup**: Reclaims stale sessions, clears dead tmux bindings, and resets pane assignments.

```mermaid
graph TD
    subcode["Code Entity Space: SeatLifecycleService"]
        SR["seatRoutes"] -->|postHandover| SHS["SeatHandoverService"]
        SR -->|setStatus| SSS["SeatStatusService"]
        SR -->|setTypingGuard| DGUARD["DeliveryGuard"]
        SLS["SeatLifecycleService"] -->|mutateSeat| EB["EventBus"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `packages/daemon/src/routes/seat.ts`, `packages/daemon/src/domain/seat-lifecycle-service.ts`

---

## 3. Handover and Successor Sessions

When a seat transitions from one agent occupant to another (e.g., via handover, refresh, or fork), `SeatHandoverService` orchestrates the retirement of the predecessor and the initialization of the successor [packages/daemon/src/domain/seat-handover-service.ts:1-120]().

### Handover Workflow

1. **Predecessor Invalidation**: The current occupant session is marked as retiring via `OccupantInvalidator` [packages/daemon/src/domain/seat-handover-service.ts:19-21]().
2. **Transcript Recap Generation**: A bounded recap of the predecessor's recent exchanges is resolved from the runtime transcript store (`PredecessorRecapResolver`) to provide scrollback context for the successor [packages/daemon/src/domain/seat-handover-service.ts:30-44]().
3. **Successor Launch**: `SuccessorSessionLauncher` provisions a new tmux session and launches the successor agent harness, binding it to the seat with inherited model and configuration profiles [packages/daemon/src/domain/seat-handover-service.ts:15-16]().
4. **Occupant Tenure Minting**: `SessionRegistry` mints a new occupant generation tenure with kind `"handover"` or `"fresh"`, recording the boot timestamp and generation UUID.

```mermaid
graph TD
    subcode["Code Entity Space: SeatHandoverService"]
        SHS["SeatHandoverService"] -->|parseSource| SHP["SeatHandoverPlanner"]
        SHS -->|resolveRecap| PRC["PredecessorRecapResolver"]
        SHS -->|launchSuccessor| SSL["SuccessorSessionLauncher"]
        SHS -->|mintTenure| SR["SessionRegistry"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `packages/daemon/src/domain/seat-handover-service.ts`, `packages/daemon/test/seat-handover-service.test.ts`

---

## 4. Node Inventory Projections

The node inventory engine (`getNodeInventory`) projects database state into structured view models for API consumers, CLI clients, and the TUI [packages/daemon/src/routes/sessions.ts:18-22]().

### Lifecycle State Derivation

Per-node lifecycle states are evaluated using session status, restore outcomes, and resume token availability:

| Lifecycle State | Conditions |
| :--- | :--- |
| `running` | Session status is actively `running`. |
| `attention_required` | Restore outcome failed while the underlying tmux session remains alive. |
| `recoverable` | Session is non-running, but a valid resume token exists in the latest usable snapshot. |
| `detached` | Default state when no active session or resume token is present. |

```mermaid
graph TD
    subcode["Code Entity Space: Node Inventory Projections"]
        GNI["getNodeInventory"] -->|queryNodes| DB[(SQLite DB)]
        GNI -->|deriveState| DNLS["deriveNodeLifecycleState"]
        GNI -->|computeGuidance| CRG["computeRecoveryGuidance"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `packages/daemon/src/routes/sessions.ts`, `packages/daemon/src/domain/node-inventory.ts`

---

# Page: Snapshots, Restore and Crash Cart

# Snapshots, Restore and Crash Cart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/ui/screenshots/launch-happy-path/README.md](assets/ui/screenshots/launch-happy-path/README.md)
- [assets/ui/screenshots/launch-happy-path/guide-step-01-open-demo.png](assets/ui/screenshots/launch-happy-path/guide-step-01-open-demo.png)
- [assets/ui/screenshots/launch-happy-path/guide-step-02-open-cmux.png](assets/ui/screenshots/launch-happy-path/guide-step-02-open-cmux.png)
- [packages/cli/src/commands/crash-cart.ts](packages/cli/src/commands/crash-cart.ts)
- [packages/cli/src/commands/restore-check.ts](packages/cli/src/commands/restore-check.ts)
- [packages/cli/src/commands/restore-packet.ts](packages/cli/src/commands/restore-packet.ts)
- [packages/cli/src/commands/up.ts](packages/cli/src/commands/up.ts)
- [packages/cli/src/restore-packet/claude-transcript-parser.ts](packages/cli/src/restore-packet/claude-transcript-parser.ts)
- [packages/cli/src/restore-packet/codex-jsonl-parser.ts](packages/cli/src/restore-packet/codex-jsonl-parser.ts)
- [packages/cli/src/restore-packet/omitted-records.ts](packages/cli/src/restore-packet/omitted-records.ts)
- [packages/cli/src/restore-packet/packet-writer.ts](packages/cli/src/restore-packet/packet-writer.ts)
- [packages/cli/src/restore-packet/redaction.ts](packages/cli/src/restore-packet/redaction.ts)
- [packages/cli/src/restore-packet/runtime-detect.ts](packages/cli/src/restore-packet/runtime-detect.ts)
- [packages/cli/src/restore-packet/schema-validator.ts](packages/cli/src/restore-packet/schema-validator.ts)
- [packages/cli/src/restore-packet/types.ts](packages/cli/src/restore-packet/types.ts)
- [packages/cli/src/schemas/restore-summary.schema.json](packages/cli/src/schemas/restore-summary.schema.json)
- [packages/cli/test/restore-check.test.ts](packages/cli/test/restore-check.test.ts)
- [packages/cli/test/restore-jsonl-shape.test.ts](packages/cli/test/restore-jsonl-shape.test.ts)
- [packages/cli/test/restore-packet.test.ts](packages/cli/test/restore-packet.test.ts)
- [packages/cli/test/up-restore-decision.test.ts](packages/cli/test/up-restore-decision.test.ts)
- [packages/cli/test/up.test.ts](packages/cli/test/up.test.ts)
- [packages/daemon/src/domain/active-occupant.ts](packages/daemon/src/domain/active-occupant.ts)
- [packages/daemon/src/domain/agent-starter-resolver.ts](packages/daemon/src/domain/agent-starter-resolver.ts)
- [packages/daemon/src/domain/bootstrap-orchestrator.ts](packages/daemon/src/domain/bootstrap-orchestrator.ts)
- [packages/daemon/src/domain/claude-activity-hooks.ts](packages/daemon/src/domain/claude-activity-hooks.ts)
- [packages/daemon/src/domain/crash-cart-conductor.ts](packages/daemon/src/domain/crash-cart-conductor.ts)
- [packages/daemon/src/domain/fresh-occupant-relation.ts](packages/daemon/src/domain/fresh-occupant-relation.ts)
- [packages/daemon/src/domain/rehydrate-eligibility.ts](packages/daemon/src/domain/rehydrate-eligibility.ts)
- [packages/daemon/src/domain/restore-check-service.ts](packages/daemon/src/domain/restore-check-service.ts)
- [packages/daemon/src/domain/restore-plan-preview.ts](packages/daemon/src/domain/restore-plan-preview.ts)
- [packages/daemon/src/domain/restore-preconditions.ts](packages/daemon/src/domain/restore-preconditions.ts)
- [packages/daemon/src/domain/snapshot-capture.ts](packages/daemon/src/domain/snapshot-capture.ts)
- [packages/daemon/src/routes/crash-cart.ts](packages/daemon/src/routes/crash-cart.ts)
- [packages/daemon/src/routes/restore-check.ts](packages/daemon/src/routes/restore-check.ts)
- [packages/daemon/src/routes/rigs.ts](packages/daemon/src/routes/rigs.ts)
- [packages/daemon/src/routes/up.ts](packages/daemon/src/routes/up.ts)
- [packages/daemon/test/agent-starter-resolver.test.ts](packages/daemon/test/agent-starter-resolver.test.ts)
- [packages/daemon/test/agent-starter-schema.test.ts](packages/daemon/test/agent-starter-schema.test.ts)
- [packages/daemon/test/bootstrap-orchestrator.test.ts](packages/daemon/test/bootstrap-orchestrator.test.ts)
- [packages/daemon/test/claude-activity-hook-delivery.test.ts](packages/daemon/test/claude-activity-hook-delivery.test.ts)
- [packages/daemon/test/claude-relay-project-cleanup.test.ts](packages/daemon/test/claude-relay-project-cleanup.test.ts)
- [packages/daemon/test/crash-cart-conductor.test.ts](packages/daemon/test/crash-cart-conductor.test.ts)
- [packages/daemon/test/crash-cart-route.test.ts](packages/daemon/test/crash-cart-route.test.ts)
- [packages/daemon/test/restore-check-compact.test.ts](packages/daemon/test/restore-check-compact.test.ts)
- [packages/daemon/test/restore-check-rehydrate-eligibility.test.ts](packages/daemon/test/restore-check-rehydrate-eligibility.test.ts)
- [packages/daemon/test/restore-check-routes.test.ts](packages/daemon/test/restore-check-routes.test.ts)
- [packages/daemon/test/restore-check-service.test.ts](packages/daemon/test/restore-check-service.test.ts)
- [packages/daemon/test/restore-claude-activity.test.ts](packages/daemon/test/restore-claude-activity.test.ts)
- [packages/daemon/test/restore-plan-preview.test.ts](packages/daemon/test/restore-plan-preview.test.ts)
- [packages/daemon/test/restore-preconditions.test.ts](packages/daemon/test/restore-preconditions.test.ts)
- [packages/daemon/test/rigs-routes.test.ts](packages/daemon/test/rigs-routes.test.ts)
- [packages/daemon/test/snapshot-capture.test.ts](packages/daemon/test/snapshot-capture.test.ts)
- [packages/daemon/test/up-route.test.ts](packages/daemon/test/up-route.test.ts)
- [packages/tui/src/crash-cart/from-emit.ts](packages/tui/src/crash-cart/from-emit.ts)
- [packages/tui/src/crash-cart/ledger-explorer.ts](packages/tui/src/crash-cart/ledger-explorer.ts)
- [packages/tui/src/crash-cart/render-crash-cart.ts](packages/tui/src/crash-cart/render-crash-cart.ts)
- [packages/tui/src/crash-cart/restore-lifecycle.ts](packages/tui/src/crash-cart/restore-lifecycle.ts)
- [packages/tui/test/crash-cart-from-emit.test.ts](packages/tui/test/crash-cart-from-emit.test.ts)
- [packages/tui/test/crash-cart-in-shell.test.ts](packages/tui/test/crash-cart-in-shell.test.ts)
- [packages/tui/test/crash-cart-restore-lifecycle.test.ts](packages/tui/test/crash-cart-restore-lifecycle.test.ts)
- [packages/tui/test/crash-cart-restore-render.test.ts](packages/tui/test/crash-cart-restore-render.test.ts)
- [packages/tui/test/ledger-explorer.test.ts](packages/tui/test/ledger-explorer.test.ts)

</details>



This page documents the state preservation, evaluation, orchestration, and disaster recovery subsystems in OpenRig. This includes point-in-time snapshot capture, dry-run restore plan previews, rehydrate eligibility assessments, fleet health diagnostics via the restore-check service, transportable restore packets, and the crash cart recovery conductor.

---

## 1. Snapshot Capture & Repository Management

OpenRig captures point-in-time states of rigs, nodes, edges, sessions, and queue metadata through `SnapshotCapture` and persists them via `SnapshotRepository`. Snapshots serve as the primary recovery vehicle when a daemon restarts, a rig goes down, or an operator invokes explicit restore routines.

Snapshots distinguish between automatic pre-down captures (`auto-pre-down`), periodic checkpoints (`auto-periodic`), and manual operator snapshots (`manual`). When evaluating recovery candidates, the system prioritizes automatic checkpoints before falling back to manual alternatives [packages/daemon/src/routes/up.ts:161-168]().

```mermaid
graph TD
    subgraph "Domain Space"
      A["SnapshotCapture"] -->|"captures state"| B["SnapshotRepository"]
      B -->|"selects snapshot"| C["SnapshotRepository.selectRestoreUsable"]
    end
    subgraph "Code Entity Space"
      D["packages/daemon/src/domain/snapshot-capture.ts"] -->|"writes"| E["packages/daemon/src/routes/rigs.ts"]
      E -->|"queries"| F["SnapshotRepository"]
    end
```
Sources: [packages/daemon/src/routes/rigs.ts:6-8](), [packages/daemon/src/domain/snapshot-capture.ts](), [packages/daemon/src/routes/up.ts:161-168]()

---

## 2. Restore Plan Preview & Validation

Before mutating any live runtime state during restoration or an `up` transition, OpenRig compiles a preview plan. This is driven by `buildRestorePlanPreview` and `collectPreviewSessionRows`, which analyze structural compatibility, existing occupant relations, and fresh logical ID overrides [packages/daemon/src/domain/restore-plan-preview.ts]().

When requested via `--plan` flags (e.g., in `rig up --existing <rig> --plan`), the daemon bypasses execution mutators entirely, returning a structured recovery topology projection without touching tmux sessions or active database state [packages/daemon/src/routes/up.ts:132-134]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Operator Request"] -->|"--plan flag"| B["Plan Previewer"]
      B -->|"validates layout"| C["Execution Skipped"]
    end
    subgraph "Code Entity Space"
      D["packages/daemon/src/routes/up.ts:restoreByRigId"] -->|"calls"| E["buildRestorePlanPreview"]
      E -->|"reads rows"| F["collectPreviewSessionRows"]
    end
```
Sources: [packages/daemon/src/routes/up.ts:132-134](), [packages/daemon/src/domain/restore-plan-preview.ts]()

---

## 3. Rehydrate Eligibility & Restore Orchestration

When a snapshot is missing or stale (e.g., naming older occupants that mismatch the current database state), OpenRig evaluates live rehydrate eligibility via `assessCurrentStateRehydrateEligibility` and `snapshotMatchesCurrentOccupants` [packages/daemon/src/domain/rehydrate-eligibility.ts]().

`RestoreOrchestrator` executes the restore sequence:
1. Validates pre-restore path requirements (such as startup context files and transcript directories).
2. Reconciles sessions and bindings.
3. Launches node subsets or adopts surviving panes where applicable [packages/daemon/src/domain/crash-cart-conductor.ts:115-122]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Restore Request"] -->|"check snapshot"| B{"Snapshot Valid?"}
      B -->|"Yes"| C["RestoreOrchestrator.restore"]
      B -->|"No"| D["assessCurrentStateRehydrateEligibility"]
    end
    subgraph "Code Entity Space"
      E["packages/daemon/src/routes/rigs.ts"] -->|"injects"| F["RestoreOrchestrator"]
      G["packages/daemon/src/domain/rehydrate-eligibility.ts"] -->|"emits blockers"| H["Rejection 404/409"]
    end
```
Sources: [packages/daemon/src/routes/rigs.ts:8](), [packages/daemon/src/domain/rehydrate-eligibility.ts](), [packages/daemon/src/domain/crash-cart-conductor.ts:115-122]()

---

## 4. Fleet Diagnostics and the Restore-Check Service

The `RestoreCheckService` evaluates fleet-wide recovery posture, assembling structured assertions across readiness, continuity, host infrastructure, and specific rig rollups [packages/daemon/src/domain/restore-check-service.ts:135-147]().

Exposed via `/api/restore-check` and CLI verbs, it categorizes diagnostics into `green`, `yellow`, and `red` check entries, generating an executable `repairPacket` when anomalies or blockers are detected [packages/daemon/src/routes/restore-check.ts](), [packages/daemon/test/restore-check-routes.test.ts:140-162]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Health Inspection"] -->|"GET /api/restore-check"| B["RestoreCheckService"]
      B -->|"emits verdict"| C{"Verdict Evaluator"}
    end
    subgraph "Code Entity Space"
      D["packages/daemon/src/domain/restore-check-service.ts"] -->|"returns"| E["RestoreCheckResult"]
      F["packages/daemon/src/routes/restore-check.ts"] -->|"serves HTTP"| G["Client CLI/TUI"]
    end
```
Sources: [packages/daemon/src/domain/restore-check-service.ts:135-147](), [packages/daemon/src/routes/restore-check.ts](), [packages/daemon/test/restore-check-routes.test.ts:140-162]()

---

## 5. Restore Packets and Transcript Parsing

Restore packets package runtime state, configuration context, and agent transcripts into portable archive structures for cross-host handoff or debugging.

The CLI package includes dedicated command handlers and transcript parsers (`claude-transcript-parser.ts`, `codex-jsonl-parser.ts`) that ingest raw agent history logs and construct normalized packet summaries (`packages/cli/src/commands/restore-packet.ts`) [packages/cli/src/index.ts:82]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Raw Agent Transcripts"] -->|"parse format"| B["Transcript Parsers"]
      B -->|"compile summary"| C["Restore Packets"]
    end
    subgraph "Code Entity Space"
      D["packages/cli/src/restore-packet/claude-transcript-parser.ts"] -->|"transforms"| E["packages/cli/src/commands/restore-packet.ts"]
      F["packages/cli/src/restore-packet/codex-jsonl-parser.ts"] -->|"transforms"| E
    end
```
Sources: [packages/cli/src/commands/restore-packet.ts](), [packages/cli/src/restore-packet/claude-transcript-parser.ts](), [packages/cli/src/restore-packet/codex-jsonl-parser.ts]()

---

## 6. Crash Cart Recovery Flow and the Conductor

The crash-cart subsystem provides batch recovery primitives orchestrated by `RestoreConductor` (`packages/daemon/src/domain/crash-cart-conductor.ts`). 

### Core Conductor Rules
- **Kernel-First Order**: Restores infrastructure rigs (the kernel supervisor) before user rigs [packages/daemon/src/domain/crash-cart-conductor.ts:31-33]().
- **Best-Effort Continuation**: Individual rig failures are isolated; one failing rig never halts the broader fleet recovery [packages/daemon/src/domain/crash-cart-conductor.ts:83-86]().
- **Stop-Before-Next-Rig Cancel**: Polls cancellation status at boundaries between rigs, ensuring in-flight restorations finish cleanly while subsequent unstarted rigs are marked `not_attempted` [packages/daemon/src/domain/crash-cart-conductor.ts:60-72]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Crash Cart Launch"] -->|"restoreFleet"| B["RestoreConductor"]
      B -->|"Kernel First"| C["Kernel Rig Restore"]
      C -->|"Best-Effort Loop"| D["User Rigs Restore"]
      D -->|"Check Cancel"| E{"Cancelled?"}
      E -->|"Yes"| F["Mark not_attempted"]
      E -->|"No"| G["Complete Rig Recovery"]
    end
    subgraph "Code Entity Space"
      H["packages/daemon/src/domain/crash-cart-conductor.ts"] -->|"instantiates"| I["RestoreConductor"]
      I -->|"invokes"| J["createDefaultRestoreRig"]
      J -->|"returns"| K["ConductorRigResult"]
    end
```
Sources: [packages/daemon/src/domain/crash-cart-conductor.ts:31-90]()

---

# Page: Bundles and Package Distribution

# Bundles and Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/bundle-formats.md](docs/reference/bundle-formats.md)
- [docs/reference/developing.md](docs/reference/developing.md)
- [docs/reference/non-interruptive-mode.md](docs/reference/non-interruptive-mode.md)
- [docs/reference/publishing-a-rig-bundle.md](docs/reference/publishing-a-rig-bundle.md)
- [docs/reference/rig-bundle.md](docs/reference/rig-bundle.md)
- [docs/reference/schemas/bundle-behaviour.v1.schema.json](docs/reference/schemas/bundle-behaviour.v1.schema.json)
- [docs/reference/topology-naming.md](docs/reference/topology-naming.md)
- [packages/cli/src/bundle-behaviour.ts](packages/cli/src/bundle-behaviour.ts)
- [packages/cli/src/commands/bundle.ts](packages/cli/src/commands/bundle.ts)
- [packages/cli/src/commands/package.ts](packages/cli/src/commands/package.ts)
- [packages/cli/src/lib/bundle-check.ts](packages/cli/src/lib/bundle-check.ts)
- [packages/cli/src/lib/bundle-source.ts](packages/cli/src/lib/bundle-source.ts)
- [packages/cli/test/bundle-behaviour.test.ts](packages/cli/test/bundle-behaviour.test.ts)
- [packages/cli/test/bundle-check.test.ts](packages/cli/test/bundle-check.test.ts)
- [packages/cli/test/bundle-link-legacy.test.ts](packages/cli/test/bundle-link-legacy.test.ts)
- [packages/cli/test/bundle-source.test.ts](packages/cli/test/bundle-source.test.ts)
- [packages/cli/test/bundle.test.ts](packages/cli/test/bundle.test.ts)
- [packages/cli/test/package-working-directory.test.ts](packages/cli/test/package-working-directory.test.ts)
- [packages/cli/test/package.test.ts](packages/cli/test/package.test.ts)
- [packages/daemon/src/domain/bundle-archive.ts](packages/daemon/src/domain/bundle-archive.ts)
- [packages/daemon/src/domain/bundle-assembler.ts](packages/daemon/src/domain/bundle-assembler.ts)
- [packages/daemon/src/domain/bundle-behaviour.ts](packages/daemon/src/domain/bundle-behaviour.ts)
- [packages/daemon/src/domain/bundle-conflict-detector.ts](packages/daemon/src/domain/bundle-conflict-detector.ts)
- [packages/daemon/src/domain/bundle-install-context.ts](packages/daemon/src/domain/bundle-install-context.ts)
- [packages/daemon/src/domain/bundle-integrity.ts](packages/daemon/src/domain/bundle-integrity.ts)
- [packages/daemon/src/domain/bundle-source-resolver.ts](packages/daemon/src/domain/bundle-source-resolver.ts)
- [packages/daemon/src/domain/bundle-types.ts](packages/daemon/src/domain/bundle-types.ts)
- [packages/daemon/src/domain/install-planner.ts](packages/daemon/src/domain/install-planner.ts)
- [packages/daemon/src/domain/package-manifest.ts](packages/daemon/src/domain/package-manifest.ts)
- [packages/daemon/src/domain/pod-bundle-assembler.ts](packages/daemon/src/domain/pod-bundle-assembler.ts)
- [packages/daemon/src/domain/role-resolver.ts](packages/daemon/src/domain/role-resolver.ts)
- [packages/daemon/src/routes/bundles.ts](packages/daemon/src/routes/bundles.ts)
- [packages/daemon/src/routes/packages.ts](packages/daemon/src/routes/packages.ts)
- [packages/daemon/test/bundle-archive.test.ts](packages/daemon/test/bundle-archive.test.ts)
- [packages/daemon/test/bundle-assembler.test.ts](packages/daemon/test/bundle-assembler.test.ts)
- [packages/daemon/test/bundle-behaviour.test.ts](packages/daemon/test/bundle-behaviour.test.ts)
- [packages/daemon/test/bundle-conflict-detector.test.ts](packages/daemon/test/bundle-conflict-detector.test.ts)
- [packages/daemon/test/bundle-integrity.test.ts](packages/daemon/test/bundle-integrity.test.ts)
- [packages/daemon/test/bundle-reinstall.test.ts](packages/daemon/test/bundle-reinstall.test.ts)
- [packages/daemon/test/bundle-routes.test.ts](packages/daemon/test/bundle-routes.test.ts)
- [packages/daemon/test/bundle-source-resolver.test.ts](packages/daemon/test/bundle-source-resolver.test.ts)
- [packages/daemon/test/bundle-types.test.ts](packages/daemon/test/bundle-types.test.ts)
- [packages/daemon/test/install-planner.test.ts](packages/daemon/test/install-planner.test.ts)
- [packages/daemon/test/package-manifest.test.ts](packages/daemon/test/package-manifest.test.ts)
- [packages/daemon/test/packages-routes.test.ts](packages/daemon/test/packages-routes.test.ts)
- [packages/daemon/test/pod-bundle-assembler.test.ts](packages/daemon/test/pod-bundle-assembler.test.ts)
- [packages/daemon/test/pod-bundle-readonly-staging.test.ts](packages/daemon/test/pod-bundle-readonly-staging.test.ts)
- [packages/daemon/test/role-resolver.test.ts](packages/daemon/test/role-resolver.test.ts)
- [packages/daemon/test/server.test.ts](packages/daemon/test/server.test.ts)

</details>



## Purpose and Scope
This page details the implementation of **RigBundles** (`.rigbundle`) and package distribution within OpenRig. A RigBundle is a portable, tamper-evident distribution artifact encapsulating a `RigSpec`, local agent specifications, package dependencies, and cross-primitive assets (such as skills, plugins, workflow specs, and context packs). This architecture guarantees hermetic replication, cryptographic integrity verification via SHA-256 manifests, conflict detection, and compatibility enforcement across daemon and CLI runtimes.

Sources: `packages/daemon/src/routes/bundles.ts`, `packages/daemon/src/domain/bundle-types.ts` [packages/daemon/src/routes/bundles.ts:1-35](), [packages/daemon/src/domain/bundle-types.ts:1-30]()

---

## 1. RigBundle Assembly and Manifest Structure
The creation of a RigBundle begins with a traversal of a rig specification and its associated dependencies. The `PodBundleAssembler` class coordinates this walk [packages/daemon/test/pod-bundle-assembler.test.ts:85-108](). 

### Assembly Process
1. **Spec Parsing**: The assembler reads the target `rig.yaml` using `RigSpecCodec` [packages/daemon/test/pod-bundle-assembler.test.ts:62-64]().
2. **Member & Agent Discovery**: It inspects all pods and members, locating referenced agent specifications (`agentRef` properties pointing to `local:agents/...`) while deduplicating shared agents referenced by multiple members [packages/daemon/test/pod-bundle-assembler.test.ts:111-136](). Builtin terminal members (`builtin:terminal`) are preserved without vendoring [packages/daemon/test/pod-bundle-assembler.test.ts:138-172]().
3. **Flat Import Collection**: Agent imports are resolved and flattened with per-import `originalRef` metadata tracked [packages/daemon/test/pod-bundle-assembler.test.ts:175-186]().
4. **Provenance Attachment**: Attribution metadata (`BundleProvenance`) is captured, including creator hostname, author session (`OPENRIG_SESSION_NAME`), source rig identifiers, and CLI/daemon versions [packages/daemon/src/domain/bundle-types.ts:11-28](), [packages/cli/src/commands/bundle.ts:33-42]().

### Manifest Validation
The manifest format (`bundle.yaml`) is parsed and validated by `parsePodBundleManifest` and `validatePodBundleManifest` [packages/daemon/src/routes/bundles.ts:126](), [packages/daemon/src/domain/bundle-types.ts:1-170](). It enforces safe relative paths (preventing path traversal via `../` or absolute paths) for all vendored resources, package paths, and integrity check keys [packages/daemon/test/bundle-types.test.ts:102-140]().

Diagram: RigBundle Assembly Flow
```mermaid
graph TD
    A["RigRootDir"] --> B["PodBundleAssembler"]
    B --> C["RigSpecCodec"]
    B --> D["AgentSpecTraversal"]
    D --> E["DeduplicateAgents"]
    E --> F["StagingDirectory"]
    F --> G["BundleManifestBuilder"]
    G --> H["bundle.yaml"]

    subgraph Code Space
        B --> I["PodBundleAssembler.assemble"]
        C --> J["RigSpecCodec.serialize"]
        G --> K["serializePodBundleManifest"]
    end
```
Sources: `packages/daemon/src/domain/bundle-types.ts`, `packages/daemon/test/pod-bundle-assembler.test.ts`, `packages/cli/src/commands/bundle.ts` [packages/daemon/src/domain/bundle-types.ts:1-170](), [packages/daemon/test/pod-bundle-assembler.test.ts:85-186](), [packages/cli/src/commands/bundle.ts:33-42]()

---

## 2. Archive Format and Integrity Hashing
Once staged in a temporary directory, the bundle is compiled into a `.rigbundle` tar archive.

### Archive Packaging (`bundle-archive.ts`)
* **`pack(stagingDir, outputPath)`**: Compresses the staged tree into a gzipped tarball while stamping an archive-level digest [packages/daemon/src/routes/bundles.ts:11]().
* **`unpack(bundlePath, targetDir)`**: Securely extracts an archive. It executes `verifyArchiveDigest`, runs a pre-scan check via `tar.list` rejecting symlinks, hardlinks, absolute paths, and dot-dot traversal, extracts the files, and verifies content integrity [packages/daemon/src/routes/bundles.ts:95-103]().

### Integrity Hashing (`bundle-integrity.ts`)
The `integrity` block in `bundle.yaml` records SHA-256 checksums for every file included in the bundle:
* **`computeIntegrity(dir)`**: Recursively walks the directory and computes SHA-256 hashes for all file contents [packages/daemon/src/routes/bundles.ts:10]().
* **`verifyIntegrity(dir, integrityBlock)`**: Validates that all files present match their recorded hashes and that no unexpected files were introduced [packages/daemon/src/routes/bundles.ts:10]().

Diagram: Archive Extraction and Integrity Pipeline
```mermaid
graph TD
    A["StagedDirectory"] --> B["pack"]
    B --> C["Tarball.rigbundle"]
    C --> D["unpack"]
    D --> E["verifyArchiveDigest"]
    D --> F["TarListPreScan"]
    F --> G["ExtractFiles"]
    G --> H["verifyIntegrity"]
    H --> I["SHA256Match"]

    subgraph Code Entity Space
        B --> J["pack()"]
        D --> K["unpack()"]
        H --> L["verifyIntegrity()"]
    end
```
Sources: `packages/daemon/src/routes/bundles.ts` [packages/daemon/src/routes/bundles.ts:95-127]()

---

## 3. Conflict Detection and Compatibility
Before installing or importing a bundle, OpenRig runs deep inspection routines to prevent topology collisions and runtime version mismatches.

### Conflict Detection (`bundle-conflict-detector.ts`)
`detectBundleConflicts` compares the incoming rig specification against live rigs registered in the database [packages/daemon/src/routes/bundles.ts:23](). It flags collisions on rig names, node logical IDs, and shared port bindings, returning structured `BundleConflict` entries.

### Install-Time Compatibility Checks
During `/api/bundles/install`, the daemon extracts the manifest and checks version constraints via `checkBundleCompatibility` [packages/daemon/src/routes/bundles.ts:69-93](). It evaluates:
* **`minDaemonVersion`**: Ensures the running daemon version meets or exceeds the bundle's requirement using dotted numeric semver comparison (`compareVersions`) [packages/daemon/src/routes/bundles.ts:42-52,76-83]().
* **`minCliVersion`**: Validates the invoking CLI version if provided [packages/daemon/src/routes/bundles.ts:84-91]().

Sources: `packages/daemon/src/routes/bundles.ts` [packages/daemon/src/routes/bundles.ts:20-93]()

---

## 4. Import, Export, and Package Install Flows
Distribution operations are exposed via HTTP daemon routes, the CLI `rig bundle` command surface, and the React TUI/Web UI.

### API Routes (`packages/daemon/src/routes/bundles.ts`)
* **`POST /api/bundles/create`**: Assembles a bundle from a `specPath`, computing archive hashes and stamping provenance [packages/daemon/test/bundle-routes.test.ts:72-87]().
* **`POST /api/bundles/inspect`**: Unpacks a `.rigbundle`, validates its archive digest and file integrity, and returns its manifest and provenance metadata [packages/daemon/test/bundle-routes.test.ts:173-183]().
* **`POST /api/bundles/install`**: Runs compatibility checks, resolves conflicts, unpacks payloads, and routes cross-primitive assets (skills, plugins, workflow specs, context packs) to their respective workspace directories [packages/daemon/src/routes/bundles.ts:105-127]().

### CLI Commands (`packages/cli/src/commands/bundle.ts`)
* **`rig bundle create <spec> -o <path>`**: Gathers client-side provenance (`os.hostname()`, `OPENRIG_SESSION_NAME`, CLI version) and posts to `/api/bundles/create` with a 120-second timeout [packages/cli/src/commands/bundle.ts:33-95]().
* **`rig bundle inspect <path>`**: Displays manifest summaries, package lists, and integrity results, returning exit code `2` on validation or integrity failures [packages/cli/src/commands/bundle.ts:111-135]().

Diagram: Bundle Lifecycle Data Flow
```mermaid
graph TD
    A["CLI Client"] -->|"POST /api/bundles/create"| B["bundles.ts Route"]
    B --> C["PodBundleAssembler"]
    C --> D["computeIntegrity"]
    D --> E["pack"]
    E --> F[".rigbundle Output"]

    G[".rigbundle Input"] -->|"POST /api/bundles/inspect"| H["bundles.ts Route"]
    H --> I["unpack"]
    I --> J["verifyArchiveDigest"]
    J --> K["verifyIntegrity"]
    K --> L["Return Manifest & Provenance"]

    M[".rigbundle Install"] -->|"POST /api/bundles/install"| N["bundles.ts Route"]
    N --> O["extractInstallTimeMetadata"]
    O --> P["checkBundleCompatibility"]
    P --> Q["routeSkills / routePlugins / routeWorkflowSpecs"]

    subgraph Code Entity Space
        B --> R["createBundleHandler"]
        H --> S["inspectBundleHandler"]
        N --> T["installBundleHandler"]
        Q --> U["routeWorkflowSpecs()"]
    end
```
Sources: `packages/daemon/src/routes/bundles.ts`, `packages/cli/src/commands/bundle.ts` [packages/daemon/src/routes/bundles.ts:1-127](), [packages/cli/src/commands/bundle.ts:55-135]()

---

# Page: Runtime Adapters and Terminal Transport

# Runtime Adapters and Terminal Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/adapters/claude-code-adapter.ts](packages/daemon/src/adapters/claude-code-adapter.ts)
- [packages/daemon/src/adapters/claude-resume.ts](packages/daemon/src/adapters/claude-resume.ts)
- [packages/daemon/src/adapters/codex-resume.ts](packages/daemon/src/adapters/codex-resume.ts)
- [packages/daemon/src/adapters/codex-runtime-adapter.ts](packages/daemon/src/adapters/codex-runtime-adapter.ts)
- [packages/daemon/src/domain/native-resume-probe.ts](packages/daemon/src/domain/native-resume-probe.ts)
- [packages/daemon/src/domain/node-inventory.ts](packages/daemon/src/domain/node-inventory.ts)
- [packages/daemon/test/claude-resume.test.ts](packages/daemon/test/claude-resume.test.ts)
- [packages/daemon/test/claude-runtime-adapter.test.ts](packages/daemon/test/claude-runtime-adapter.test.ts)
- [packages/daemon/test/codex-resume.test.ts](packages/daemon/test/codex-resume.test.ts)
- [packages/daemon/test/codex-runtime-adapter.test.ts](packages/daemon/test/codex-runtime-adapter.test.ts)
- [packages/daemon/test/native-resume-probe.test.ts](packages/daemon/test/native-resume-probe.test.ts)
- [packages/daemon/test/node-inventory.test.ts](packages/daemon/test/node-inventory.test.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of how OpenRig launches, manages, and drives agent harnesses (such as Claude Code, Codex, and Pi) inside terminal panes. It covers the runtime adapter abstraction contract, native resume and probe mechanisms, session transports via `tmux` and `cmux`, the Pi runner protocol, and provider telemetry/transcripts. 

As a parent page, this document summarizes architectural boundaries and links to detailed child pages for each sub-topic.

Sources: `[packages/daemon/src/domain/runtime-adapter.ts:1-154]()`

---

## 4.1 RuntimeAdapter Contract and Providers
The core execution abstraction is defined by the `RuntimeAdapter` interface (`[packages/daemon/src/domain/runtime-adapter.ts:127-154]()`), which standardizes resource projection, startup file delivery, harness launching, and readiness assessment across different agent runtimes. Concrete implementations include `ClaudeCodeAdapter` (`[packages/daemon/src/adapters/claude-code-adapter.ts:50-107]()`), `CodexRuntimeAdapter` (`[packages/daemon/src/adapters/codex-runtime-adapter.ts:60-130]()`), and Pi adapters.

Launch posture and permission modes (such as YOLO mode versus workspace-write or accept-edits safety floors) are resolved deterministically via helper modules, ensuring uniform enforcement across fresh starts, forks, and restores.

Diagram: Runtime Launch Integration Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["LaunchAgentSeat"] --> B["ResolveYoloOrFloorPosture"]
      B --> C["ExecuteHarnessLaunch"]
    end
    subgraph "CodeEntitySpace"
      A1["RuntimeAdapter.launchHarness"] --> B1["claudePostureFlag / codexPostureArg"]
      B1 --> C1["ClaudeCodeAdapter / CodexRuntimeAdapter"]
      C1 --> D1["TmuxAdapter.sendText"]
    end
    A --> A1
    B --> B1
    C --> C1
```
*Sources: `[packages/daemon/src/domain/runtime-adapter.ts:127-154]`, `[packages/daemon/src/adapters/claude-code-adapter.ts:50-107]`, `[packages/daemon/src/adapters/codex-runtime-adapter.ts:60-130]()`*

For complete implementation details, resource projection rules, and YOLO posture behaviors, see [RuntimeAdapter Contract and Providers](#4.1).

---

## 4.2 Resume and Native Resume Probes
When recovering or restoring existing sessions, OpenRig utilizes resume adapters (`ClaudeResumeAdapter` and `CodexResumeAdapter`) combined with native resume probes (`[packages/daemon/src/domain/native-resume-probe.ts:84-158]()`). The probe mechanism inspects pane commands and raw terminal output content to classify runtime states into outcomes such as `resumed`, `failed`, `inconclusive`, or `attention_required` (e.g., handling trust gates, MCP approval screens, or Codex authentication refusals).

Diagram: Resume Probe Classification Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      R1["InspectPaneContent"] --> R2["ClassifyRuntimeState"]
      R2 --> R3["DetermineResumeOutcome"]
    end
    subgraph "CodeEntitySpace"
      P1["assessNativeResumeProbe"] --> P2["ClaudeResumeAdapter.resume"]
      P1 --> P3["CodexResumeAdapter.resume"]
      P2 --> P4["NativeResumeProbeResult"]
      P3 --> P4
    end
    R1 --> P1
    R2 --> P2
    R3 --> P4
```
*Sources: `[packages/daemon/src/domain/native-resume-probe.ts:84-158]`, `[packages/daemon/src/adapters/claude-resume.ts:48-113]`, `[packages/daemon/src/adapters/codex-resume.ts:50-128]()`*

For detailed token provenance, resume builders, and probe status taxonomy, see [Resume and Native Resume Probes](#4.2).

---

## 4.3 tmux, cmux and Session Transport
Terminal interaction and layout management are handled by underlying session transport drivers. The `TmuxAdapter` manages sessions, windows, panes, command execution, and scrollback captures. Alongside tmux, the `cmux` adapter and layout service provide surface management and socket-based message routing for terminal pods and seats.

For architectural specifics on session transport, pane envelopes, and walk consumption, see [tmux, cmux and Session Transport](#4.3).

Sources: `[packages/daemon/src/adapters/claude-code-adapter.ts:1-20]()`

---

## 4.4 Pi Runner Protocol
For the Pi agent harness, OpenRig implements a pane-hosted Pi RPC runner protocol. This subsystem manages sidecar state, launch-attempt scoping, environment variable allowlists, and bidirectional event mapping between the daemon and the running Pi process.

For protocol specifications and event handling loops, see [Pi Runner Protocol](#4.4).

Sources: `[packages/daemon/src/domain/runtime-adapter.ts:1-40]()`

---

## 4.5 Transcripts, Activity and Provider Telemetry
To monitor agent health and productivity, OpenRig captures telemetry, logs, and activity signals. This includes transcript stores with automated rotation and capture, seat activity services, provider collection telemetry, context usage monitors, and model divergence detectors.

For information on telemetry metrics, database stores, and alerting rules, see [Transcripts, Activity and Provider Telemetry](#4.5).

Sources: `[packages/daemon/src/domain/node-inventory.ts:1-25]()`

---

# Page: RuntimeAdapter Contract and Providers

# RuntimeAdapter Contract and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/test/team-permission-parser.test.ts](packages/cli/test/team-permission-parser.test.ts)
- [packages/daemon/assets/claude-team-permissions.cjs](packages/daemon/assets/claude-team-permissions.cjs)
- [packages/daemon/src/adapters/claude-code-adapter.ts](packages/daemon/src/adapters/claude-code-adapter.ts)
- [packages/daemon/src/adapters/claude-resume.ts](packages/daemon/src/adapters/claude-resume.ts)
- [packages/daemon/src/adapters/codex-resume.ts](packages/daemon/src/adapters/codex-resume.ts)
- [packages/daemon/src/adapters/codex-runtime-adapter.ts](packages/daemon/src/adapters/codex-runtime-adapter.ts)
- [packages/daemon/src/adapters/kernel-authority.ts](packages/daemon/src/adapters/kernel-authority.ts)
- [packages/daemon/src/adapters/pi-resume.ts](packages/daemon/src/adapters/pi-resume.ts)
- [packages/daemon/src/adapters/pi-runtime-adapter.ts](packages/daemon/src/adapters/pi-runtime-adapter.ts)
- [packages/daemon/src/adapters/stub-restore.ts](packages/daemon/src/adapters/stub-restore.ts)
- [packages/daemon/src/adapters/stub-runner-protocol.ts](packages/daemon/src/adapters/stub-runner-protocol.ts)
- [packages/daemon/src/adapters/stub-runner.ts](packages/daemon/src/adapters/stub-runner.ts)
- [packages/daemon/src/adapters/stub-runtime-adapter.ts](packages/daemon/src/adapters/stub-runtime-adapter.ts)
- [packages/daemon/src/adapters/yolo-mode.ts](packages/daemon/src/adapters/yolo-mode.ts)
- [packages/daemon/src/domain/generated-file-hygiene.ts](packages/daemon/src/domain/generated-file-hygiene.ts)
- [packages/daemon/src/domain/native-resume-probe.ts](packages/daemon/src/domain/native-resume-probe.ts)
- [packages/daemon/src/domain/node-inventory.ts](packages/daemon/src/domain/node-inventory.ts)
- [packages/daemon/src/domain/seat-launch-environment.ts](packages/daemon/src/domain/seat-launch-environment.ts)
- [packages/daemon/test/claude-resume.test.ts](packages/daemon/test/claude-resume.test.ts)
- [packages/daemon/test/claude-runtime-adapter.test.ts](packages/daemon/test/claude-runtime-adapter.test.ts)
- [packages/daemon/test/claude-team-permissions.test.ts](packages/daemon/test/claude-team-permissions.test.ts)
- [packages/daemon/test/codex-network-default.test.ts](packages/daemon/test/codex-network-default.test.ts)
- [packages/daemon/test/codex-resume-final-native.test.ts](packages/daemon/test/codex-resume-final-native.test.ts)
- [packages/daemon/test/codex-resume.test.ts](packages/daemon/test/codex-resume.test.ts)
- [packages/daemon/test/codex-runtime-adapter.test.ts](packages/daemon/test/codex-runtime-adapter.test.ts)
- [packages/daemon/test/generated-file-hygiene.test.ts](packages/daemon/test/generated-file-hygiene.test.ts)
- [packages/daemon/test/kernel-authority.test.ts](packages/daemon/test/kernel-authority.test.ts)
- [packages/daemon/test/lifecycle-scenario-matrix.test.ts](packages/daemon/test/lifecycle-scenario-matrix.test.ts)
- [packages/daemon/test/native-resume-probe.test.ts](packages/daemon/test/native-resume-probe.test.ts)
- [packages/daemon/test/node-inventory.test.ts](packages/daemon/test/node-inventory.test.ts)
- [packages/daemon/test/non-interruptive.test.ts](packages/daemon/test/non-interruptive.test.ts)
- [packages/daemon/test/pi-shell-launch-native.test.ts](packages/daemon/test/pi-shell-launch-native.test.ts)
- [packages/daemon/test/s03-native-permissions.test.ts](packages/daemon/test/s03-native-permissions.test.ts)
- [packages/daemon/test/seat-launch-environment-regression.test.ts](packages/daemon/test/seat-launch-environment-regression.test.ts)
- [packages/daemon/test/stub-clock-announcement.test.ts](packages/daemon/test/stub-clock-announcement.test.ts)
- [packages/daemon/test/stub-runner-activity-e2e.test.ts](packages/daemon/test/stub-runner-activity-e2e.test.ts)
- [packages/daemon/test/stub-runner-compaction-e2e.test.ts](packages/daemon/test/stub-runner-compaction-e2e.test.ts)
- [packages/daemon/test/stub-runner-exec.test.ts](packages/daemon/test/stub-runner-exec.test.ts)
- [packages/daemon/test/stub-runner-mid-turn-death-e2e.test.ts](packages/daemon/test/stub-runner-mid-turn-death-e2e.test.ts)
- [packages/daemon/test/stub-runner-restore-e2e.test.ts](packages/daemon/test/stub-runner-restore-e2e.test.ts)
- [packages/daemon/test/stub-runner-slow-output-e2e.test.ts](packages/daemon/test/stub-runner-slow-output-e2e.test.ts)
- [packages/daemon/test/team-permission-default.test.ts](packages/daemon/test/team-permission-default.test.ts)
- [packages/daemon/test/yolo-mode.test.ts](packages/daemon/test/yolo-mode.test.ts)

</details>



## 1. Purpose and Scope

The `RuntimeAdapter` subsystem provides a unified abstraction layer for launching, projecting configuration into, delivering startup files to, and probing the readiness of distinct AI agent harnesses (Claude Code, OpenAI Codex, Pi, and hermetic stubs) running inside terminal transport sessions (`tmux` / `cmux`). This architecture decouples OpenRig's daemon orchestration from the specific CLI flags, file layout requirements, permission models, and resume protocols of each third-party agent runner.

Sources: `[packages/daemon/src/domain/runtime-adapter.ts:127-154]()`, `[packages/daemon/src/adapters/claude-code-adapter.ts:50-92]()`, `[packages/daemon/src/adapters/codex-runtime-adapter.ts:60-111]()`

---

## 2. The RuntimeAdapter Contract

The core contract is defined by the `RuntimeAdapter` interface (`[packages/daemon/src/domain/runtime-adapter.ts:127-154]()`), which requires implementations to manage five lifecycle operations:
1. `listInstalled(binding)`: Discovers installed skills or extensions [packages/daemon/src/adapters/claude-code-adapter.ts:109-118]().
2. `project(plan, binding)`: Applies projection plans to target directories [packages/daemon/src/adapters/claude-code-adapter.ts:120-142]().
3. `deliverStartup(files, binding)`: Delivers startup payloads via hints.
4. `launchHarness(binding, options)`: Provisions and executes the harness inside terminal transport [packages/daemon/src/domain/runtime-adapter.ts:147-150]().
5. `checkReady(binding)`: Evaluates runtime responsiveness.

```mermaid
title "RuntimeAdapter Contract Architecture"
graph TD
    subgraph "Domain Space"
    StartupOrchestrator --> RuntimeAdapter
    end
    subgraph "Code Entity Space"
    RuntimeAdapter --> ClaudeCodeAdapter
    RuntimeAdapter --> CodexRuntimeAdapter
    RuntimeAdapter --> PiRuntimeAdapter
    RuntimeAdapter --> StubRuntimeAdapter
    end
    ClaudeCodeAdapter -->|runtime="claude-code"| ClaudeBinary["claude"]
    CodexRuntimeAdapter -->|runtime="codex"| CodexBinary["codex"]
    PiRuntimeAdapter -->|runtime="pi"| PiBinary["pi"]
    StubRuntimeAdapter -->|runtime="stub"| StubScriptRunner["stub-runner.ts"]

    classDef default stroke:#000,fill:#fff,color:#000;
```
Sources: `[packages/daemon/src/domain/runtime-adapter.ts:8-19]()`, `[packages/daemon/src/domain/runtime-adapter.ts:127-154]()`

---

## 3. Provider Catalog and Architectures

OpenRig ships with concrete adapters for four primary execution runtimes, handling their unique filesystem conventions and process lifecycles:

*   **`ClaudeCodeAdapter`**: Projects resources into `.claude/` directories, manages managed blocks (`CLAUDE.md`), handles activity hooks, and issues shell commands via tmux with appropriate permission modes and alternate screen flags [packages/daemon/src/adapters/claude-code-adapter.ts:50-92]().
*   **`CodexRuntimeAdapter`**: Projects resources into `.agents/` targets, handles Codex profile preflight validation, injects activity relays into `config.toml`, and manages sandbox argument resolution [packages/daemon/src/adapters/codex-runtime-adapter.ts:60-111]().
*   **`PiRuntimeAdapter`**: Manages pane-hosted Pi RPC runners, sidecar state files, environment allowlists, and resource trust parameters (`--approve` / `--no-approve`).
*   **`StubRuntimeAdapter`**: Implements a Pi-shaped node script runner (`stub-runner.ts`) used for end-to-end testing, lifecycle scenario matrices, and deterministic failure injection (e.g., mid-turn death, compaction, slow output) [packages/daemon/src/adapters/stub-runner.ts:1-36]().

Sources: `[packages/daemon/src/adapters/claude-code-adapter.ts:50-92]()`, `[packages/daemon/src/adapters/codex-runtime-adapter.ts:60-111]()`, `[packages/daemon/src/adapters/stub-runner.ts:1-36]()`

---

## 4. Projection and Startup Delivery

Before an agent harness is launched, resources (skills, prompts, context packs) are projected into the target workspace by evaluating a `ProjectionPlan` [packages/daemon/src/domain/runtime-adapter.ts:133-134](). Startup files are delivered using delivery hints (`auto`, `guidance_merge`, `skill_install`, `send_text`) determined by `resolveConcreteHint` [packages/daemon/src/domain/runtime-adapter.ts:27](), `[packages/daemon/src/domain/runtime-adapter.ts:95-102]()`.

```mermaid
title "Projection and Delivery Flow"
graph TD
    ProjectionPlan --> ProjectFn["RuntimeAdapter.project()"]
    ProjectFn --> Classification{"Entry Classification"}
    Classification -->|safe_projection| WriteTarget["Write Target File"]
    Classification -->|no_op| SkipEntry["Skip Entry"]
    
    StartupFiles["ResolvedStartupFile[]"] --> DeliverFn["RuntimeAdapter.deliverStartup()"]
    DeliverFn --> ResolveHint["resolveConcreteHint()"]
    ResolveHint -->|SKILL.md| SkillInstall["skill_install"]
    ResolveHint -->|.md| GuidanceMerge["guidance_merge"]
    ResolveHint -->|other| SendText["send_text"]

    classDef default stroke:#000,fill:#fff,color:#000;
```
Sources: `[packages/daemon/src/domain/runtime-adapter.ts:95-102]`, `[packages/daemon/src/domain/runtime-adapter.ts:133-137]()`

---

## 5. Harness Launch and Native Resume Probes

The `launchHarness` method provisions the process inside a tmux session using either fresh start parameters, a `resumeToken`, or a `forkSource` [packages/daemon/src/domain/runtime-adapter.ts:147-150](). Readiness and resume success are verified using `assessNativeResumeProbe`, which categorizes pane content into states like `resumed`, `failed`, `inconclusive`, or `attention_required` (e.g., trust gates, auth refusals, MCP approvals) [packages/daemon/src/domain/native-resume-probe.ts:7-19](), `[packages/daemon/src/domain/native-resume-probe.ts:77-180]()`.

Core resume helpers such as `buildCodexResumeCore` construct robust command strings including profile flags, sandboxing arguments, model pins, and reasoning effort (`-c model_reasoning_effort`) [packages/daemon/src/domain/native-resume-probe.ts:49-82]() [packages/daemon/src/adapters/codex-resume.ts:50-116]().

Sources: `[packages/daemon/src/domain/native-resume-probe.ts:7-19]()`, `[packages/daemon/src/domain/native-resume-probe.ts:49-82]()`, `[packages/daemon/src/adapters/codex-resume.ts:50-116]()`

---

## 6. YOLO Postures and Permission Enforcement

Global and per-seat permissions are managed through deterministic launch flags via `yolo-mode.ts` [packages/daemon/src/adapters/yolo-mode.ts:1-29](). These functions determine whether an agent runs with strict sandboxing or full bypass privileges:

*   **Claude Code**: `--permission-mode acceptEdits` (floor) or `--dangerously-skip-permissions` (YOLO) `[packages/daemon/src/adapters/yolo-mode.ts:38-43]()`.
*   **Codex**: `-s workspace-write` (floor) or `-s danger-full-access` (YOLO) `[packages/daemon/src/adapters/yolo-mode.ts:53-60]()`.
*   **Pi**: `--no-approve` (floor) or `--approve` (resource trust) `[packages/daemon/src/adapters/yolo-mode.ts:64-72]()`.
*   **Claude Classic Renderer**: Enforces `CLAUDE_CODE_DISABLE_ALTERNATE_SCREEN=1` by default to preserve terminal scrollback for daemon capture `[packages/daemon/src/adapters/yolo-mode.ts:91-94]()`.

Sources: `[packages/daemon/src/adapters/yolo-mode.ts:1-94]()`

---

# Page: Resume and Native Resume Probes

# Resume and Native Resume Probes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/test/claude-versioned-attention.test.ts](packages/cli/test/claude-versioned-attention.test.ts)
- [packages/daemon/src/adapters/claude-code-adapter.ts](packages/daemon/src/adapters/claude-code-adapter.ts)
- [packages/daemon/src/adapters/claude-resume.ts](packages/daemon/src/adapters/claude-resume.ts)
- [packages/daemon/src/adapters/codex-resume.ts](packages/daemon/src/adapters/codex-resume.ts)
- [packages/daemon/src/adapters/codex-runtime-adapter.ts](packages/daemon/src/adapters/codex-runtime-adapter.ts)
- [packages/daemon/src/domain/codex-thread-id.ts](packages/daemon/src/domain/codex-thread-id.ts)
- [packages/daemon/src/domain/native-process-executable.ts](packages/daemon/src/domain/native-process-executable.ts)
- [packages/daemon/src/domain/native-process-lineage.ts](packages/daemon/src/domain/native-process-lineage.ts)
- [packages/daemon/src/domain/native-resume-probe.ts](packages/daemon/src/domain/native-resume-probe.ts)
- [packages/daemon/src/domain/node-inventory.ts](packages/daemon/src/domain/node-inventory.ts)
- [packages/daemon/src/domain/periodic-snapshot-scheduler.ts](packages/daemon/src/domain/periodic-snapshot-scheduler.ts)
- [packages/daemon/src/domain/process-census.ts](packages/daemon/src/domain/process-census.ts)
- [packages/daemon/src/domain/resume-metadata-refresher.ts](packages/daemon/src/domain/resume-metadata-refresher.ts)
- [packages/daemon/src/domain/resume-token-capture.ts](packages/daemon/src/domain/resume-token-capture.ts)
- [packages/daemon/src/domain/rig-mode/rig-mode-types.ts](packages/daemon/src/domain/rig-mode/rig-mode-types.ts)
- [packages/daemon/src/domain/rig-teardown.ts](packages/daemon/src/domain/rig-teardown.ts)
- [packages/daemon/src/domain/sync-site-wrap.ts](packages/daemon/src/domain/sync-site-wrap.ts)
- [packages/daemon/test/claim-service-resume-capture.test.ts](packages/daemon/test/claim-service-resume-capture.test.ts)
- [packages/daemon/test/claude-clear-resume.test.ts](packages/daemon/test/claude-clear-resume.test.ts)
- [packages/daemon/test/claude-nix-wrapped-identity.test.ts](packages/daemon/test/claude-nix-wrapped-identity.test.ts)
- [packages/daemon/test/claude-resume.test.ts](packages/daemon/test/claude-resume.test.ts)
- [packages/daemon/test/claude-runtime-adapter.test.ts](packages/daemon/test/claude-runtime-adapter.test.ts)
- [packages/daemon/test/claude-versioned-identity.test.ts](packages/daemon/test/claude-versioned-identity.test.ts)
- [packages/daemon/test/claude-wrapper-attention.test.ts](packages/daemon/test/claude-wrapper-attention.test.ts)
- [packages/daemon/test/codex-resume.test.ts](packages/daemon/test/codex-resume.test.ts)
- [packages/daemon/test/codex-runtime-adapter.test.ts](packages/daemon/test/codex-runtime-adapter.test.ts)
- [packages/daemon/test/codex-thread-id.test.ts](packages/daemon/test/codex-thread-id.test.ts)
- [packages/daemon/test/control-plane-census.test.ts](packages/daemon/test/control-plane-census.test.ts)
- [packages/daemon/test/helpers/codex-state.ts](packages/daemon/test/helpers/codex-state.ts)
- [packages/daemon/test/keep-capture-on-kill-failure.test.ts](packages/daemon/test/keep-capture-on-kill-failure.test.ts)
- [packages/daemon/test/list-processes-async.test.ts](packages/daemon/test/list-processes-async.test.ts)
- [packages/daemon/test/native-process-executable.test.ts](packages/daemon/test/native-process-executable.test.ts)
- [packages/daemon/test/native-process-lineage.test.ts](packages/daemon/test/native-process-lineage.test.ts)
- [packages/daemon/test/native-process-path-sampling.test.ts](packages/daemon/test/native-process-path-sampling.test.ts)
- [packages/daemon/test/native-resume-probe.test.ts](packages/daemon/test/native-resume-probe.test.ts)
- [packages/daemon/test/node-inventory.test.ts](packages/daemon/test/node-inventory.test.ts)
- [packages/daemon/test/periodic-snapshot-scheduler.test.ts](packages/daemon/test/periodic-snapshot-scheduler.test.ts)
- [packages/daemon/test/periodic-timer-overflow.test.ts](packages/daemon/test/periodic-timer-overflow.test.ts)
- [packages/daemon/test/process-census.test.ts](packages/daemon/test/process-census.test.ts)
- [packages/daemon/test/resume-metadata-refresher.test.ts](packages/daemon/test/resume-metadata-refresher.test.ts)
- [packages/daemon/test/rig-teardown.test.ts](packages/daemon/test/rig-teardown.test.ts)
- [packages/daemon/test/service-teardown-warning.test.ts](packages/daemon/test/service-teardown-warning.test.ts)

</details>



## Purpose and Scope

This page details OpenRig's subsystem for resuming existing agent sessions across different harness runtimes (such as Claude Code and Codex). It covers resume adapters (`CodexResumeAdapter`, `ClaudeCodeAdapter`), session token provenance and formatting (`buildNativeResumeCommand`, `buildCodexResumeCore`), terminal state inspection via native resume probes (`assessNativeResumeProbe`), high-efficiency process/thread resolution (`CodexThreadIdResolver`), and background ledger maintenance (`ResumeMetadataRefresher`).

Sources: [packages/daemon/src/adapters/codex-resume.ts:26-104](), [packages/daemon/src/adapters/claude-code-adapter.ts:55-107](), [packages/daemon/src/domain/native-resume-probe.ts:28-82](), [packages/daemon/src/domain/codex-thread-id.ts:63-132](), [packages/daemon/src/domain/resume-metadata-refresher.ts:59-128]()

---

## 1. Resume Adapters and Command Builders

Resume adapters coordinate session continuation by verifying availability, pre-flighting configuration profiles, dispatching commands through `TmuxAdapter`, and verifying success via pane polling.

### Codex Resume Adapter

`CodexResumeAdapter` evaluates session types (`codex_id`, `codex_last`) [packages/daemon/src/adapters/codex-resume.ts:41-48]() and ensures that any configured profile passes preflight checks before sending commands to the terminal [packages/daemon/src/adapters/codex-resume.ts:50-90]().

```typescript
canResume(resumeType: string | null, resumeToken: string | null): boolean {
  if (!resumeType || !CODEX_TYPES.has(resumeType)) return false;
  if (resumeType === "codex_last") return true;
  if (!resumeToken) return false;
  return true;
}
```
[packages/daemon/src/adapters/codex-resume.ts:41-48]()

`buildCodexResumeCore` constructs the exact CLI invocation, incorporating posture arguments, spec-pinned models, reasoning effort flags, and daemon opt-out settings [packages/daemon/src/domain/native-resume-probe.ts:49-82]().

```typescript
export function buildCodexResumeCore(
  resumeToken: string,
  codexConfigProfile?: string | null,
  useLast?: boolean,
  extraArgs?: string,
  resolvedPosture?: "floor" | "full_bypass" | "auto",
  model?: string | null,
  precomputedPostureArg?: string,
  daemonOptOut?: boolean,
  effort?: string | null,
): string {
  const profileArg = codexConfigProfile ? ` -p ${shellQuote(codexConfigProfile)}` : "";
  const profileOrPosture = precomputedPostureArg ?? codexPostureArg(profileArg, process.env, resolvedPosture);
  const modelArg = model ? ` -m ${shellQuote(model)}` : "";
  const effortArg = effort ? ` -c ${shellQuote(`model_reasoning_effort="${effort}"`)}` : "";
  const middle = extraArgs ? `${extraArgs} ` : "";
  const tokenArg = useLast ? "--last" : shellQuote(resumeToken);
  const daemonArg = daemonOptOut ? " --no-daemon" : "";
  return `codex${daemonArg}${profileOrPosture}${modelArg}${effortArg} resume ${middle}${tokenArg}`;
}
```
[packages/daemon/src/domain/native-resume-probe.ts:49-82]()

Sources: [packages/daemon/src/adapters/codex-resume.ts:35-116](), [packages/daemon/src/domain/native-resume-probe.ts:49-82]()

---

### Diagram: Resume Control Flow and Code Entities

```mermaid
graph TD
    ClientReq["ClientRequest"] --> CodexResumeAdapter_resume["CodexResumeAdapter.resume"]
    CodexResumeAdapter_resume --> VerifyProfile["verifyCodexProfileLoads"]
    CodexResumeAdapter_resume --> BuildResumeCore["buildCodexResumeCore"]
    BuildResumeCore --> TmuxSend["TmuxAdapter.sendShellCommand"]
    TmuxSend --> VerifyResume["verifyResume"]
    VerifyResume --> AssessProbe["assessNativeResumeProbe"]
    AssessProbe --> ProbeResult["NativeResumeProbeResult"]

    subgraph "Code Entity Space"
      CodexResumeAdapter_resume
      VerifyProfile
      BuildResumeCore
      TmuxSend
      VerifyResume
      AssessProbe
    end
```
Title: Resume Control Flow and Code Entities

Sources: [packages/daemon/src/adapters/codex-resume.ts:50-128](), [packages/daemon/src/domain/native-resume-probe.ts:49-82]()

---

## 2. Native Resume Probe Classification

When a resume command is dispatched into a tmux pane, OpenRig polls the terminal output and evaluates it against known runtime failure and success patterns using `assessNativeResumeProbe` [packages/daemon/src/domain/native-resume-probe.ts:84-172]().

### Probe Status Types

| Status | Code / Condition | Meaning |
| :--- | :--- | :--- |
| `resumed` | `active_runtime`, `verified_native_identity` | The harness is active and showing an interactive prompt [packages/daemon/src/domain/native-resume-probe.ts:134-147](). |
| `failed` | `no_conversation_found`, `login_required` | The session cannot be recovered and requires fallback or operator login [packages/daemon/src/domain/native-resume-probe.ts:99-133](). |
| `inconclusive` | `trust_gate`, `mcp_gate` | The process is alive but waiting for workspace trust or MCP approval [packages/daemon/src/domain/native-resume-probe.ts:113-126](). |
| `attention_required` | `bypass_consent_gate`, `claude_resume_selection_prompt` | Human intervention is mandatory (e.g., bypass permissions consent or conversation picker) [packages/daemon/src/domain/native-resume-probe.ts:92-112](). |

Sources: [packages/daemon/src/domain/native-resume-probe.ts:7-23](), [packages/daemon/src/domain/native-resume-probe.ts:84-172]()

---

## 3. Thread ID Resolution and Metadata Refreshing

To maintain accurate resume tokens across restarts without overwhelming the system with heavy subprocess spawns, OpenRig couples `CodexThreadIdResolver` with `ResumeMetadataRefresher` [packages/daemon/src/domain/codex-thread-id.ts:63-132](), [packages/daemon/src/domain/resume-metadata-refresher.ts:59-128]().

### CodexThreadIdResolver Architecture

`CodexThreadIdResolver` optimizes log scans and process inspections through three efficiency tiers:
1. **Default Home First**: Inspects the default home location using pure file and SQLite reads, bypassing subprocesses entirely [packages/daemon/src/domain/codex-thread-id.ts:63-116]().
2. **Bounded PID-Keyed Cache**: Caches successfully resolved non-default homes, as a process's home directory remains stable throughout its lifetime [packages/daemon/src/domain/codex-thread-id.ts:63-116]().
3. **Subprocess Fallback**: Executes `ps eww` via `defaultResolveHomeDirByPid` only when necessary, caching successes while leaving failures uncapped to prevent poisoned states [packages/daemon/src/domain/codex-thread-id.ts:16-32]().

```typescript
export class CodexThreadIdResolver {
  private readonly homeByKey = new Map<string, { home: string; at: number; settled: boolean }>();
  private readonly inFlightByKey = new Map<string, Promise<string | undefined>>();

  async resolve(pid: number, identity: string): Promise<string | undefined> {
    return this.resolveInternal(pid, identity);
  }
  
  async resolveUngatedLegacy(pid: number): Promise<string | undefined> {
    return this.resolveInternal(pid, undefined);
  }
}
```
[packages/daemon/src/domain/codex-thread-id.ts:63-132]()

Sources: [packages/daemon/src/domain/codex-thread-id.ts:16-132](), [packages/daemon/src/domain/resume-metadata-refresher.ts:59-128]()

---

### Diagram: Background Refresher and Process Census Integration

```mermaid
graph TD
    SchedulerTick["PeriodicSnapshotScheduler.tick"] --> ProcessCensusList["ProcessCensus.list"]
    ProcessCensusList --> MetadataRefresh["ResumeMetadataRefresher.refresh"]
    MetadataRefresh --> ThreadIdResolve["CodexThreadIdResolver.resolve"]
    ThreadIdResolve --> SessionUpdate["SessionRegistry.updateSessionResumeToken"]

    subgraph "Code Entity Space"
      SchedulerTick
      ProcessCensusList
      MetadataRefresh
      ThreadIdResolve
      SessionUpdate
    end
```
Title: Background Refresher and Process Census Integration

Sources: [packages/daemon/src/domain/resume-metadata-refresher.ts:124-170](), [packages/daemon/src/domain/process-census.ts](), [packages/daemon/src/domain/periodic-snapshot-scheduler.ts]()

---

## Summary of Key Classes and Functions

* `CodexResumeAdapter` / `ClaudeCodeAdapter`: Manage terminal communication and verification during resume [packages/daemon/src/adapters/codex-resume.ts:35](), [packages/daemon/src/adapters/claude-code-adapter.ts:55]().
* `assessNativeResumeProbe`: Evaluates terminal output against known state criteria [packages/daemon/src/domain/native-resume-probe.ts:84-172]().
* `CodexThreadIdResolver`: Resolves active thread IDs with zero-subprocess default paths and bounded caching [packages/daemon/src/domain/codex-thread-id.ts:63-116]().
* `ResumeMetadataRefresher`: Refreshes session tokens and state ledgers periodically during background sync sweeps [packages/daemon/src/domain/resume-metadata-refresher.ts:59-128]().

Sources: [packages/daemon/src/adapters/codex-resume.ts:35-40](), [packages/daemon/src/adapters/claude-code-adapter.ts:55-65](), [packages/daemon/src/domain/native-resume-probe.ts:84-90](), [packages/daemon/src/domain/codex-thread-id.ts:63-70](), [packages/daemon/src/domain/resume-metadata-refresher.ts:59-75]()

---

# Page: tmux, cmux and Session Transport

# tmux, cmux and Session Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/terminal.ts](packages/cli/src/commands/terminal.ts)
- [packages/cli/src/herdr-launch-config.ts](packages/cli/src/herdr-launch-config.ts)
- [packages/cli/src/terminal-window.ts](packages/cli/src/terminal-window.ts)
- [packages/cli/test/herdr-launch-config.test.ts](packages/cli/test/herdr-launch-config.test.ts)
- [packages/cli/test/terminal-open-budget.test.ts](packages/cli/test/terminal-open-budget.test.ts)
- [packages/cli/test/terminal-open-window-default.test.ts](packages/cli/test/terminal-open-window-default.test.ts)
- [packages/cli/test/terminal-window-reuse.test.ts](packages/cli/test/terminal-window-reuse.test.ts)
- [packages/cli/test/terminal-window-tmux.test.ts](packages/cli/test/terminal-window-tmux.test.ts)
- [packages/cli/test/terminal-window.test.ts](packages/cli/test/terminal-window.test.ts)
- [packages/cli/test/terminal.test.ts](packages/cli/test/terminal.test.ts)
- [packages/daemon/src/adapters/cmux-transport.ts](packages/daemon/src/adapters/cmux-transport.ts)
- [packages/daemon/src/adapters/cmux.ts](packages/daemon/src/adapters/cmux.ts)
- [packages/daemon/src/adapters/tmux.ts](packages/daemon/src/adapters/tmux.ts)
- [packages/daemon/src/domain/agent-activity-store.ts](packages/daemon/src/domain/agent-activity-store.ts)
- [packages/daemon/src/domain/cmux-layout-service.ts](packages/daemon/src/domain/cmux-layout-service.ts)
- [packages/daemon/src/domain/node-launcher.ts](packages/daemon/src/domain/node-launcher.ts)
- [packages/daemon/src/domain/queue-wake-ladder.ts](packages/daemon/src/domain/queue-wake-ladder.ts)
- [packages/daemon/src/domain/reconciler.ts](packages/daemon/src/domain/reconciler.ts)
- [packages/daemon/src/domain/seat-switch-client-service.ts](packages/daemon/src/domain/seat-switch-client-service.ts)
- [packages/daemon/src/domain/session-transport.ts](packages/daemon/src/domain/session-transport.ts)
- [packages/daemon/src/domain/terminal/cmux-provider-adapter.ts](packages/daemon/src/domain/terminal/cmux-provider-adapter.ts)
- [packages/daemon/src/domain/terminal/herdr-adapter.ts](packages/daemon/src/domain/terminal/herdr-adapter.ts)
- [packages/daemon/src/domain/terminal/terminal-provider.ts](packages/daemon/src/domain/terminal/terminal-provider.ts)
- [packages/daemon/src/domain/terminal/terminal-service.ts](packages/daemon/src/domain/terminal/terminal-service.ts)
- [packages/daemon/src/domain/terminal/terminal-views-store.ts](packages/daemon/src/domain/terminal/terminal-views-store.ts)
- [packages/daemon/src/domain/terminal/view-composer.ts](packages/daemon/src/domain/terminal/view-composer.ts)
- [packages/daemon/src/domain/tmux-option-defaults.ts](packages/daemon/src/domain/tmux-option-defaults.ts)
- [packages/daemon/src/index.ts](packages/daemon/src/index.ts)
- [packages/daemon/src/routes/activity.ts](packages/daemon/src/routes/activity.ts)
- [packages/daemon/test/activity-adapter-rungs.test.ts](packages/daemon/test/activity-adapter-rungs.test.ts)
- [packages/daemon/test/activity-ingest-seam.test.ts](packages/daemon/test/activity-ingest-seam.test.ts)
- [packages/daemon/test/activity-relay-endpoint.test.ts](packages/daemon/test/activity-relay-endpoint.test.ts)
- [packages/daemon/test/agent-activity-store-construction-site.test.ts](packages/daemon/test/agent-activity-store-construction-site.test.ts)
- [packages/daemon/test/agent-activity-store.test.ts](packages/daemon/test/agent-activity-store.test.ts)
- [packages/daemon/test/claude-question-picker.test.ts](packages/daemon/test/claude-question-picker.test.ts)
- [packages/daemon/test/cmux-adapter-layout-methods.test.ts](packages/daemon/test/cmux-adapter-layout-methods.test.ts)
- [packages/daemon/test/cmux-adapter.test.ts](packages/daemon/test/cmux-adapter.test.ts)
- [packages/daemon/test/cmux-layout-service.test.ts](packages/daemon/test/cmux-layout-service.test.ts)
- [packages/daemon/test/cmux-transport-layout-methods.test.ts](packages/daemon/test/cmux-transport-layout-methods.test.ts)
- [packages/daemon/test/cmux-transport.test.ts](packages/daemon/test/cmux-transport.test.ts)
- [packages/daemon/test/fixtures/claude-question-picker-2.1.289.json](packages/daemon/test/fixtures/claude-question-picker-2.1.289.json)
- [packages/daemon/test/fixtures/claude-question-picker-issue728.json](packages/daemon/test/fixtures/claude-question-picker-issue728.json)
- [packages/daemon/test/held-wake-escalation.test.ts](packages/daemon/test/held-wake-escalation.test.ts)
- [packages/daemon/test/node-launcher.test.ts](packages/daemon/test/node-launcher.test.ts)
- [packages/daemon/test/queue-claim-blocker.test.ts](packages/daemon/test/queue-claim-blocker.test.ts)
- [packages/daemon/test/reconciler.test.ts](packages/daemon/test/reconciler.test.ts)
- [packages/daemon/test/s08-open-rig-herdr.test.ts](packages/daemon/test/s08-open-rig-herdr.test.ts)
- [packages/daemon/test/seat-activity-retirement-hooks.test.ts](packages/daemon/test/seat-activity-retirement-hooks.test.ts)
- [packages/daemon/test/seat-activity-retirement.test.ts](packages/daemon/test/seat-activity-retirement.test.ts)
- [packages/daemon/test/seat-switch-client-route.test.ts](packages/daemon/test/seat-switch-client-route.test.ts)
- [packages/daemon/test/seat-switch-client-service.test.ts](packages/daemon/test/seat-switch-client-service.test.ts)
- [packages/daemon/test/send-prompt-guard.test.ts](packages/daemon/test/send-prompt-guard.test.ts)
- [packages/daemon/test/session-transport.test.ts](packages/daemon/test/session-transport.test.ts)
- [packages/daemon/test/startup.test.ts](packages/daemon/test/startup.test.ts)
- [packages/daemon/test/terminal-provider-ride.test.ts](packages/daemon/test/terminal-provider-ride.test.ts)
- [packages/daemon/test/terminal-remote-shell-quoting.test.ts](packages/daemon/test/terminal-remote-shell-quoting.test.ts)
- [packages/daemon/test/terminal-service.test.ts](packages/daemon/test/terminal-service.test.ts)
- [packages/daemon/test/terminal-tile-tmux-path.test.ts](packages/daemon/test/terminal-tile-tmux-path.test.ts)
- [packages/daemon/test/tmux-adapter.test.ts](packages/daemon/test/tmux-adapter.test.ts)
- [packages/daemon/test/tmux-argv-exec.test.ts](packages/daemon/test/tmux-argv-exec.test.ts)
- [packages/daemon/test/tmux-batched-reads.test.ts](packages/daemon/test/tmux-batched-reads.test.ts)
- [packages/daemon/test/tmux-exact-target.test.ts](packages/daemon/test/tmux-exact-target.test.ts)
- [packages/daemon/test/tmux-option-defaults.test.ts](packages/daemon/test/tmux-option-defaults.test.ts)
- [packages/daemon/test/transcript-seat-env-native.test.ts](packages/daemon/test/transcript-seat-env-native.test.ts)
- [packages/tui/src/terminals/open-window.ts](packages/tui/src/terminals/open-window.ts)
- [packages/tui/test/open-window.test.ts](packages/tui/test/open-window.test.ts)

</details>



This page details the implementation of terminal multiplexer adapters, terminal transport protocols, layout services, session send paths, pane envelope formatting, and walk consumption verification mechanisms in OpenRig.

---

## 1. TmuxAdapter and Terminal File/Buffer Operations

The `TmuxAdapter` class provides programmatic execution of `tmux` commands to manage server states, sessions, windows, panes, and terminal interactions (`packages/daemon/src/adapters/tmux.ts`). To prevent race conditions under high concurrency (such as parallel `rig up` executions), terminal write and buffer operations rely on `TmuxFileOps` [packages/daemon/src/adapters/tmux.ts:32-39]().

```mermaid
graph TD
    sub["NaturalLanguageSpace_TmuxAdapter"] -->| "ManagesMultiplexerServer" | TmuxAdapter["TmuxAdapter"]
    sub2["TemporaryFileBuffers"] -->| "InjectableOperations" | TmuxFileOps["TmuxFileOps"]
    TmuxAdapter --> TmuxFileOps
    TmuxFileOps --> writeFile["writeFile()"]
    TmuxFileOps --> unlink["unlink()"]
    TmuxFileOps --> tmpName["tmpName()"]
    TmuxFileOps --> bufferName["bufferName()"]

    style TmuxAdapter fill:#fff,stroke:#333,stroke-width:2px
    style TmuxFileOps fill:#fff,stroke:#333,stroke-width:2px
    style writeFile fill:#fff,stroke:#333,stroke-width:2px
    style unlink fill:#fff,stroke:#333,stroke-width:2px
    style tmpName fill:#fff,stroke:#333,stroke-width:2px
    style bufferName fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1.1: Bridging terminal state management concepts to `TmuxAdapter` and `TmuxFileOps` code entities.*

Key data structures and helpers implemented in `packages/daemon/src/adapters/tmux.ts`:
* `TmuxFileOps`: Injectable file system operations providing `writeFile`, `unlink`, `tmpName()`, and `bufferName()` [packages/daemon/src/adapters/tmux.ts:32-39]().
* `SessionProbe`: Discriminated union (`present`, `absent`, `transport_unavailable`) used to classify server-socket status without conflating permission issues or dead sockets with session absence [packages/daemon/src/adapters/tmux.ts:108-110]().
* Shell execution handles support both traditional shell-string quoting and argument-vector (`ArgvExecFn`) execution for environments like Windows psmux [packages/daemon/src/adapters/tmux.ts:7-25]().

Sources: [packages/daemon/src/adapters/tmux.ts:1-186](), [packages/daemon/test/tmux-adapter.test.ts:1-170]()

---

## 2. cmux Adapter, Transport, and Layout Service

The `cmux` integration layer provides workspace, panel, and surface orchestration (`packages/daemon/src/adapters/cmux-transport.ts`). The transport maps semantic method calls to underlying `cmux` CLI commands, utilizing dynamic help-output parsing via command builders to maintain backward and forward compatibility across `cmux` versions.

```mermaid
graph TD
    CommandBuilder["buildCommand()"] --> Supported["ctx.supported"]
    Supported --> SurfaceList["surface.list"]
    Supported --> WorkspaceList["workspace.list"]
    CommandBuilder --> CmuxSurfaceError["CmuxSurfaceError"]

    style CommandBuilder fill:#fff,stroke:#333,stroke-width:2px
    style Supported fill:#fff,stroke:#333,stroke-width:2px
    style SurfaceList fill:#fff,stroke:#333,stroke-width:2px
    style WorkspaceList fill:#fff,stroke:#333,stroke-width:2px
    style CmuxSurfaceError fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2.1: `cmux` command builder and version-adaptive dispatch.*

* `CmuxSurfaceError`: Subclass of `Error` carrying a stable `code: "unavailable"` discriminator and `method` [packages/daemon/src/adapters/cmux-transport.ts:16-26]().
* Layout services coordinate grid sizing and layout persistence across active surfaces [packages/daemon/src/domain/cmux-layout-service.ts:1-150]().

Sources: [packages/daemon/src/adapters/cmux-transport.ts:1-181](), [packages/daemon/src/domain/cmux-layout-service.ts:1-150]()

---

## 3. Session Transport Send Path and Pane Activity Classification

`SessionTransport` orchestrates text delivery into running agent sessions (`packages/daemon/src/domain/session-transport.ts`). Before delivering messages or performing guarded retries (`submitOnly`), it evaluates pane readiness using `classifyPaneActivity()` [packages/daemon/src/domain/session-transport.ts:99-103]().

```mermaid
graph TD
    subNat["NaturalLanguageSpace_ActivityClassification"] -->| "EvaluatesPaneState" | classifyPaneActivity["classifyPaneActivity()"]
    classifyPaneActivity --> MidWork["MID_WORK_PATTERNS"]
    classifyPaneActivity --> IdlePrompt["IDLE_PROMPT_PATTERNS"]
    classifyPaneActivity --> StatusBar["IDLE_STATUS_BAR_PATTERNS"]
    classifyPaneActivity --> PermPrompt["PERMISSION_PROMPT_PATTERNS"]

    style classifyPaneActivity fill:#fff,stroke:#333,stroke-width:2px
    style MidWork fill:#fff,stroke:#333,stroke-width:2px
    style IdlePrompt fill:#fff,stroke:#333,stroke-width:2px
    style StatusBar fill:#fff,stroke:#333,stroke-width:2px
    style PermPrompt fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 3.1: Bridging pane activity heuristics to `classifyPaneActivity` and pattern matchers.*

Key heuristics implemented in `packages/daemon/src/domain/session-transport.ts`:
* `SEND_READINESS_FRESHNESS_MS`: 15-second freshness window ensuring idle reads are current [packages/daemon/src/domain/session-transport.ts:29]().
* `MID_WORK_PATTERNS` & `IDLE_PROMPT_PATTERNS`: Regex matchers distinguishing active spinners/thinking indicators from idle prompts [packages/daemon/src/domain/session-transport.ts:31-59]().
* `PROMPT_SCAN_LINES`: Scans trailing lines (default: 12) to detect numbered selection prompts or permission questions, ensuring a tall persistent footer does not cause a false-idle classification [packages/daemon/src/domain/session-transport.ts:94-97]().

Sources: [packages/daemon/src/domain/session-transport.ts:1-140](), [packages/daemon/test/session-transport.test.ts:1-170]()

---

## 4. Pane Envelopes and Sender Provenance

To provide recipient panes with clear attribution and reply instructions, outbound messages are wrapped in email-style envelopes (`packages/daemon/src/lib/pane-envelope.ts` and `packages/cli/src/commands/send.ts`).

| Envelope Field | Type | Description |
|---|---|---|
| `from` | `string` | Resolved sender identity or `<unknown sender>` fallback [packages/cli/src/commands/send.ts:79]() |
| `ToLine` | `string` | Rendered recipient projection based on `EnvelopeScope` (`dm`, `multi`, `rig-broadcast`, `topology`) [packages/cli/src/commands/send.ts:37-58]() |
| `stampISO` | `string` (Optional) | ISO-8601 timestamp stamped once at transport send time [packages/cli/src/commands/send.ts:44-45]() |
| `genUuid` | `string` (Optional) | Sender's occupant generation UUID short suffix (`· gen <uuid>`) [packages/cli/src/commands/send.ts:47-88]() |

Sources: [packages/cli/src/commands/send.ts:1-122](), [packages/daemon/src/lib/pane-envelope.ts:1-100]()

---

## 5. Walk Consumption and Verification Mechanics

`rig walk` paces multi-piece file deliveries through a target session using command-line arguments (`packages/cli/src/commands/walk.ts`).

* `parsePaceMs()`: Validates pacing inputs, enforcing explicit time units (`s` or `ms`) and rejecting unitless durations [packages/cli/test/walk.test.ts:75-84]().
* Submit-Only Guard: `SessionTransport` supports `submitOnly` mode, which asserts that the pane contains the expected staged text before issuing a bare carriage return (`C-m`), protecting against accidental authorization of pending permission prompts [packages/daemon/test/walk-consumption-primitives.test.ts:60-123]().

Sources: [packages/cli/src/commands/walk.ts:1-151](), [packages/daemon/test/walk-consumption-primitives.test.ts:1-128]()

---

# Page: Pi Runner Protocol

# Pi Runner Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/adapters/pi-readiness.ts](packages/daemon/src/adapters/pi-readiness.ts)
- [packages/daemon/src/adapters/pi-runner-protocol.ts](packages/daemon/src/adapters/pi-runner-protocol.ts)
- [packages/daemon/src/adapters/pi-runner.ts](packages/daemon/src/adapters/pi-runner.ts)
- [packages/daemon/src/adapters/preflight-exec.ts](packages/daemon/src/adapters/preflight-exec.ts)
- [packages/daemon/src/domain/claude-managed-launch.ts](packages/daemon/src/domain/claude-managed-launch.ts)
- [packages/daemon/test/claude-bootstrap-config-home.test.ts](packages/daemon/test/claude-bootstrap-config-home.test.ts)
- [packages/daemon/test/fixtures/runtime-probe-cwd.ts](packages/daemon/test/fixtures/runtime-probe-cwd.ts)
- [packages/daemon/test/omp-runner-early-exit.test.ts](packages/daemon/test/omp-runner-early-exit.test.ts)
- [packages/daemon/test/omp-runner.test.ts](packages/daemon/test/omp-runner.test.ts)
- [packages/daemon/test/pi-readiness.test.ts](packages/daemon/test/pi-readiness.test.ts)
- [packages/daemon/test/pi-runner-capabilities.test.ts](packages/daemon/test/pi-runner-capabilities.test.ts)
- [packages/daemon/test/pi-runner-handshake-native.test.ts](packages/daemon/test/pi-runner-handshake-native.test.ts)
- [packages/daemon/test/pi-runner-path-native.test.ts](packages/daemon/test/pi-runner-path-native.test.ts)
- [packages/daemon/test/pi-runner.test.ts](packages/daemon/test/pi-runner.test.ts)
- [packages/daemon/test/pi-runtime-adapter.test.ts](packages/daemon/test/pi-runtime-adapter.test.ts)
- [packages/daemon/test/preflight-exec.test.ts](packages/daemon/test/preflight-exec.test.ts)
- [packages/daemon/test/rigspec-preflight.test.ts](packages/daemon/test/rigspec-preflight.test.ts)
- [packages/daemon/test/s03-bound-launch.test.ts](packages/daemon/test/s03-bound-launch.test.ts)
- [packages/ui/src/components/project/ArtifactsNavigator.tsx](packages/ui/src/components/project/ArtifactsNavigator.tsx)
- [packages/ui/test/artifacts-navigator.test.tsx](packages/ui/test/artifacts-navigator.test.tsx)

</details>



## Purpose and Scope

This section details section 4.4 of the OpenRig architecture: the **Pi Runner Protocol**. The Pi runner subsystem provides a pane-hosted JSON-RPC execution bridge for the Pi and OMP agent harnesses. It manages sidecar state isolation, launch-attempt scoping, a deny-by-default environment allowlist, and bidirectional event mapping between raw Pi protocol frames and OpenRig runtime contracts.

---

## 1. Pi Runtime Adapter and Runner Architecture

The Pi runtime integration relies on separating the container/terminal transport from the structured RPC driver. `PiRuntimeAdapter` provisions the seat environment and constructs the execution command (`packages/daemon/src/adapters/pi-runtime-adapter.ts`), while the compiled entry `pi-runner.ts` supervises the subordinate `pi --mode rpc` process inside the tmux pane `[packages/daemon/src/adapters/pi-runner.ts:1-20]()`.

```mermaid
graph TD
    subgraph "Natural Language Space: Pi Subsystem"
        A["Rig Startup Orchestrator"] -->|"Spawns Adapter"| B["PiRuntimeAdapter"]
        B -->|"Configures Sidecar"| C["RunnerCore"]
        C -->|"RPC Framing"| D["Pi Runner Protocol"]
    end

    subgraph "Code Entity Space"
        AA["packages/daemon/src/adapters/pi-runtime-adapter.ts"] -->|"Implements"| BB["RuntimeAdapter"]
        CC["packages/daemon/src/adapters/pi-runner.ts"] -->|"Manages Process"| DD["RunnerCore"]
        EE["packages/daemon/src/adapters/pi-runner-protocol.ts"] -->|"Translates Frames"| FF["PiRunnerState"]
    end

    A -.-> AA
    B -.-> CC
    D -.-> EE
```
*Figure 1: Pi Runner architectural mapping from control plane concepts to underlying TypeScript modules.*

Sources: `[packages/daemon/src/adapters/pi-runtime-adapter.ts:1-83](), [packages/daemon/src/adapters/pi-runner.ts:1-45](), [packages/daemon/src/adapters/pi-runner-protocol.ts:1-43]()`

---

## 2. Sidecar State and Launch-Attempt Scoping

To prevent stale state or cross-launch pollution when restarting or resuming agent seats, the Pi runner enforces strict launch-attempt scoping via `runner-state.json` `[packages/daemon/src/adapters/pi-runner-protocol.ts:51-72]()`. Each execution attempt mints a unique `launchId` and pre-writes a pending sidecar `[packages/daemon/src/adapters/pi-runner-protocol.ts:55-61]()`.

```mermaid
sequenceDiagram
    participant O as RigOrchestrator
    participant A as PiRuntimeAdapter
    participant R as RunnerCore
    participant S as SidecarStateStore

    O->>A: deliverStartup / launchHarness
    A->>R: spawnRunner(launchId, env)
    R->>S: writeSidecar(buildPendingRunnerState)
    S-->>R: runner-state.json
    R->>R: spawnPiProcess(pi --mode rpc)
    R-->>A: ReadinessResult (active via READY marker)
```
*Figure 2: Sequence flow for launch-attempt scoping and sidecar initialization.*

The pending record builder preserves the durable catch-up cursor (`lastEntryId`) across reset boundaries so that resumption can fetch events since the last processed entry without relying on stale process metadata `[packages/daemon/src/adapters/pi-runner-protocol.ts:74-91]()`.

Sources: `[packages/daemon/src/adapters/pi-runner-protocol.ts:51-91](), [packages/daemon/test/pi-runner.test.ts:1-45]()`

---

## 3. Environment Allowlist and Execution Security

Before spawning the Pi harness executable, the runner sanitizes the process environment. Rather than inheriting the complete parent environment or relying on ambient shell state, the protocol applies a strict deny-by-default environment allowlist `[packages/daemon/src/adapters/pi-runner-protocol.ts:105-117]()`.

| Variable Category | Allowed Keys / Patterns | Action |
| :--- | :--- | :--- |
| **Runtime Control** | `PATH`, `HOME`, `USER`, `LANG`, `LC_*` | Filtered and verified |
| **OpenRig Context** | `OPENRIG_HOME`, `OPENRIG_SESSION_NAME`, `OPENRIG_NODE_ID`, `OPENRIG_OCCUPANT_GENERATION` | Injected securely |
| **Provider Secrets** | `PI_PROVIDER_ENV_VARS` (e.g., `OPENROUTER_API_KEY`, `ZAI_API_KEY`, `KIMI_API_KEY`) | Passed through allowlist check |
| **Unsafe / Arbitrary** | `LD_PRELOAD`, un-sanitized shell aliases, unrelated `*_KEY` | Stripped entirely |

Sources: `[packages/daemon/src/adapters/pi-runner-protocol.ts:105-154](), [packages/daemon/test/omp-runner.test.ts:30-65]()`

---

## 4. Event Mapping and Protocol Translation

The runner translates incoming stdin buffers (including multi-line pastes and editing sequences) via `createRunnerInput` `[packages/daemon/src/adapters/pi-runner.ts:42-150]()` and maps JSON-RPC events from Pi into activity metrics, session identity tokens, and human-readable pane mirrors `[packages/daemon/src/adapters/pi-runner.ts:152-165]()`.

Pane lifecycle markers coordinate health tracking without screen scraping `[packages/daemon/src/adapters/pi-runner-protocol.ts:45-50]()`:
- `PI_RUNNER_READY_MARKER` (`[pi-runner] READY`)
- `PI_RUNNER_EXIT_MARKER` (`[pi-runner] EXITED`)
- `PI_RUNNER_ERROR_MARKER` (`[pi-runner] ERROR`)

Sources: `[packages/daemon/src/adapters/pi-runner.ts:37-165](), [packages/daemon/src/adapters/pi-runner-protocol.ts:45-50]()`

---

# Page: Transcripts, Activity and Provider Telemetry

# Transcripts, Activity and Provider Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/instance-layout.md](docs/reference/instance-layout.md)
- [packages/cli/test/config-atomic-write.test.ts](packages/cli/test/config-atomic-write.test.ts)
- [packages/daemon/assets/claude-statusline-context.cjs](packages/daemon/assets/claude-statusline-context.cjs)
- [packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/SKILL.md](packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/SKILL.md)
- [packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/backup-sqlite.mjs](packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/backup-sqlite.mjs)
- [packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/inspect-upgrade.mjs](packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/inspect-upgrade.mjs)
- [packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs](packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs)
- [packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/refresh-managed-plugin.mjs](packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/refresh-managed-plugin.mjs)
- [packages/daemon/src/db/migrations/078_idle_gate_fired_condition.ts](packages/daemon/src/db/migrations/078_idle_gate_fired_condition.ts)
- [packages/daemon/src/domain/activity-taxonomy.ts](packages/daemon/src/domain/activity-taxonomy.ts)
- [packages/daemon/src/domain/context-usage-store.ts](packages/daemon/src/domain/context-usage-store.ts)
- [packages/daemon/src/domain/model-divergence/current-generation-record.ts](packages/daemon/src/domain/model-divergence/current-generation-record.ts)
- [packages/daemon/src/domain/model-divergence/effective-model-readers.ts](packages/daemon/src/domain/model-divergence/effective-model-readers.ts)
- [packages/daemon/src/domain/model-divergence/model-divergence-monitor.ts](packages/daemon/src/domain/model-divergence/model-divergence-monitor.ts)
- [packages/daemon/src/domain/parked-query.ts](packages/daemon/src/domain/parked-query.ts)
- [packages/daemon/src/domain/policies/idle-gate-qitem.ts](packages/daemon/src/domain/policies/idle-gate-qitem.ts)
- [packages/daemon/src/domain/provider/claude-usage-reader.ts](packages/daemon/src/domain/provider/claude-usage-reader.ts)
- [packages/daemon/src/domain/ps-projection.ts](packages/daemon/src/domain/ps-projection.ts)
- [packages/daemon/src/domain/queue-wake-repository.ts](packages/daemon/src/domain/queue-wake-repository.ts)
- [packages/daemon/src/domain/seat-activity-service.ts](packages/daemon/src/domain/seat-activity-service.ts)
- [packages/daemon/src/domain/seat-identity-reconciler.ts](packages/daemon/src/domain/seat-identity-reconciler.ts)
- [packages/daemon/src/domain/self-attach-service.ts](packages/daemon/src/domain/self-attach-service.ts)
- [packages/daemon/src/domain/snapshot-repository.ts](packages/daemon/src/domain/snapshot-repository.ts)
- [packages/daemon/src/domain/spec-validation-advisory.ts](packages/daemon/src/domain/spec-validation-advisory.ts)
- [packages/daemon/src/domain/sqlite-time.ts](packages/daemon/src/domain/sqlite-time.ts)
- [packages/daemon/src/domain/telemetry-state-paths.ts](packages/daemon/src/domain/telemetry-state-paths.ts)
- [packages/daemon/src/domain/transcript-capture.ts](packages/daemon/src/domain/transcript-capture.ts)
- [packages/daemon/src/domain/transcript-rotation.ts](packages/daemon/src/domain/transcript-rotation.ts)
- [packages/daemon/src/domain/transcript-store.ts](packages/daemon/src/domain/transcript-store.ts)
- [packages/daemon/src/routes/transcripts.ts](packages/daemon/src/routes/transcripts.ts)
- [packages/daemon/test/activity-evidence-ladder.test.ts](packages/daemon/test/activity-evidence-ladder.test.ts)
- [packages/daemon/test/attach-terminal-activity-and-work.test.ts](packages/daemon/test/attach-terminal-activity-and-work.test.ts)
- [packages/daemon/test/attention-needs-input-provenance.test.ts](packages/daemon/test/attention-needs-input-provenance.test.ts)
- [packages/daemon/test/claude-context-collector.test.ts](packages/daemon/test/claude-context-collector.test.ts)
- [packages/daemon/test/context-usage-store.test.ts](packages/daemon/test/context-usage-store.test.ts)
- [packages/daemon/test/current-generation-record.test.ts](packages/daemon/test/current-generation-record.test.ts)
- [packages/daemon/test/effective-model-readers.test.ts](packages/daemon/test/effective-model-readers.test.ts)
- [packages/daemon/test/idle-gate-qitem-policy.test.ts](packages/daemon/test/idle-gate-qitem-policy.test.ts)
- [packages/daemon/test/model-divergence-monitor.test.ts](packages/daemon/test/model-divergence-monitor.test.ts)
- [packages/daemon/test/openrig-upgrade-skill.test.ts](packages/daemon/test/openrig-upgrade-skill.test.ts)
- [packages/daemon/test/parked-query.test.ts](packages/daemon/test/parked-query.test.ts)
- [packages/daemon/test/prompt-blocked-alert.test.ts](packages/daemon/test/prompt-blocked-alert.test.ts)
- [packages/daemon/test/prompt-clear-continuation.test.ts](packages/daemon/test/prompt-clear-continuation.test.ts)
- [packages/daemon/test/provider-claude-usage-reader.test.ts](packages/daemon/test/provider-claude-usage-reader.test.ts)
- [packages/daemon/test/ps-projection.test.ts](packages/daemon/test/ps-projection.test.ts)
- [packages/daemon/test/queue-park-wake.test.ts](packages/daemon/test/queue-park-wake.test.ts)
- [packages/daemon/test/seat-activity-service.test.ts](packages/daemon/test/seat-activity-service.test.ts)
- [packages/daemon/test/seat-identity-reconciler.test.ts](packages/daemon/test/seat-identity-reconciler.test.ts)
- [packages/daemon/test/self-attach-service.test.ts](packages/daemon/test/self-attach-service.test.ts)
- [packages/daemon/test/self-host-registry-alignment.test.ts](packages/daemon/test/self-host-registry-alignment.test.ts)
- [packages/daemon/test/snapshot-repository.test.ts](packages/daemon/test/snapshot-repository.test.ts)
- [packages/daemon/test/spec-validation-advisory.test.ts](packages/daemon/test/spec-validation-advisory.test.ts)
- [packages/daemon/test/sqlite-time.test.ts](packages/daemon/test/sqlite-time.test.ts)
- [packages/daemon/test/telemetry-state-paths.test.ts](packages/daemon/test/telemetry-state-paths.test.ts)
- [packages/daemon/test/transcript-atomic-read.test.ts](packages/daemon/test/transcript-atomic-read.test.ts)
- [packages/daemon/test/transcript-boundary-dedup.test.ts](packages/daemon/test/transcript-boundary-dedup.test.ts)
- [packages/daemon/test/transcript-rotation.test.ts](packages/daemon/test/transcript-rotation.test.ts)
- [packages/daemon/test/transcript-routes.test.ts](packages/daemon/test/transcript-routes.test.ts)
- [packages/daemon/test/transcript-store.test.ts](packages/daemon/test/transcript-store.test.ts)
- [scripts/skill-edge-digests.generated.json](scripts/skill-edge-digests.generated.json)
- [skills/_canonical/core/openrig-upgrade/SKILL.md](skills/_canonical/core/openrig-upgrade/SKILL.md)
- [skills/_canonical/core/openrig-upgrade/scripts/backup-sqlite.mjs](skills/_canonical/core/openrig-upgrade/scripts/backup-sqlite.mjs)
- [skills/_canonical/core/openrig-upgrade/scripts/inspect-upgrade.mjs](skills/_canonical/core/openrig-upgrade/scripts/inspect-upgrade.mjs)
- [skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs](skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs)
- [skills/_canonical/core/openrig-upgrade/scripts/refresh-managed-plugin.mjs](skills/_canonical/core/openrig-upgrade/scripts/refresh-managed-plugin.mjs)

</details>



This page details the telemetry, logging, activity tracking, context usage monitoring, and model divergence detection subsystems of OpenRig. These components run within the daemon process to capture terminal transcripts, monitor agent liveness, collect provider rate limits, track token consumption, and enforce model alignment.

---

## 1. Transcript Storage, Capture and Rotation

The daemon maintains durable terminal logs for every seat session through the `TranscriptStore` class (`[packages/daemon/src/domain/transcript-store.ts:181-190]()`). Transcripts are stored at deterministic filesystem paths under the root directory and undergo automated ANSI stripping, boundary marker injection, and chunked tail-reading for observability APIs (`[packages/daemon/src/domain/transcript-store.ts:24-171]()`, `[packages/daemon/test/transcript-store.test.ts:25-30]()`).

### Path Resolution and File Operations
The `TranscriptStore` computes file paths using the convention `{transcriptsRoot}/{rigName}/{sessionName}.log` (`[packages/daemon/test/transcript-store.test.ts:25-29]()`). 
* `ensureTranscriptDir(rigName)`: Recursively creates parent directories, returning `false` on permission errors without throwing (`[packages/daemon/src/domain/transcript-store.ts:181-419]()`, `[packages/daemon/test/transcript-store.test.ts:33-50]()`).
* `writeBoundaryMarker(rigName, sessionName, reason)`: Appends a structured ISO-timestamped session boundary notice (e.g., after a snapshot restoration) to the log file (`[packages/daemon/test/transcript-store.test.ts:53-67]()`).
* Path traversal protection rejects attempts to step outside the root directory using names like `..` (`[packages/daemon/test/transcript-store.test.ts:129-141]()`).

Sources: `[packages/daemon/src/domain/transcript-store.ts:181-419]()`, `[packages/daemon/test/transcript-store.test.ts:25-141]()`

### ANSI Strip and Tail Chunking
Terminal output streams contain control sequences, cursor movements, and shell redraw noise. The store sanitizes text via internal helpers like `stripAnsi()` and reads large transcript files backward in memory-safe 16KB chunks (`TAIL_CHUNK_SIZE`), handling UTF-8 multibyte character boundaries dynamically (`[packages/daemon/src/domain/transcript-store.ts:24-171]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: Transcript Pipeline"
        A["TmuxPaneOutput"] --> B["TranscriptStore"]
        B --> C["TranscriptRotation"]
        C --> D["readTailChunked"]
        D --> E["LogFileStorage"]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E default;
```
Title: Transcript Pipeline Data Flow
Sources: `[packages/daemon/src/domain/transcript-store.ts:24-171]`, `[packages/daemon/test/transcript-store.test.ts:25-141]()`

---

## 2. Seat Activity Service and Taxonomy

Seat activity tracking is governed by `SeatActivityService`, which polls tmux window activity indicators and ingests lifecycle hook telemetry to classify seats as active or idle (`[packages/daemon/src/domain/seat-activity-service.ts:51-139]()`).

### Activity Taxonomy and Polling
The activity taxonomy (`[packages/daemon/src/domain/activity-taxonomy.ts]()`) models agent state across multiple evidence rungs (`window-sampling`, `lifecycle-hooks`, `self-report`). 
* `SeatActivityService` executes periodic activity sweeps at a default cadence (`DEFAULT_POLL_INTERVAL_MS = 1000`) (`[packages/daemon/src/domain/seat-activity-service.ts:16-18]()`).
* It invokes `tmux.readPaneLastActivity(paneId)` to retrieve the raw `window_activity` epoch timestamp (`[packages/daemon/src/domain/seat-activity-service.ts:86-93]()`).
* The observed age is compared against a silence window threshold (`silenceWindowSeconds`, defaulting to `defaultWindowSeconds`) to derive `isActiveWithinWindow` (`[packages/daemon/src/domain/seat-activity-service.ts:87-107]()`).

Sources: `[packages/daemon/src/domain/seat-activity-service.ts:16-139]`, `[packages/daemon/src/domain/activity-taxonomy.ts]()`

### Hook Activity Ingestion
External harnesses and runner scripts post liveness events to the daemon via `activityRoutes` (`[packages/daemon/src/routes/activity.ts:58-152]()`). The function `evidenceFromHookActivity()` translates incoming hook state (`running`, `idle`, `needs_input`) into oracle evidence without violating the non-inference contract—separating raw terminal presence from assigned work queues (`[packages/daemon/src/routes/activity.ts:17-46]`, `[packages/daemon/src/domain/seat-activity-service.ts:31-36]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: Seat Activity Polling"
        A["TmuxAdapter.readPaneLastActivity"] --> B["SeatActivityService.pollSeat"]
        B --> C["ActivityEvidence"]
        D["activityRoutes.post /hooks"] --> E["evidenceFromHookActivity"]
        E --> C
        C --> F["AgentActivityStore"]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F default;
```
Title: Seat Activity and Ingestion Flow
Sources: `[packages/daemon/src/domain/seat-activity-service.ts:31-139]`, `[packages/daemon/src/routes/activity.ts:17-152]()`

---

## 3. Context Usage and Sidecar Telemetry

Agent runtimes emit token counts and context window usage metrics via status lines or internal event logs. OpenRig ingests these through file sidecars and aggregates them via `ContextUsageStore` (`[packages/daemon/src/domain/context-usage-store.ts:83-172]()`).

### Sidecar Collector Scripts
For Claude Code seats, an injected Node.js script (`[packages/daemon/assets/claude-statusline-context.cjs]()`) parses status line JSON from stdin, stamping the managed occupant generation and writing atomic sidecar files (`[packages/daemon/test/claude-collector.test.ts:42-124]()`). For Codex seats, `ContextUsageStore` scans JSONL rollout files for `token_count` events containing input/output token metrics and context window limits (`[packages/daemon/test/context-usage-store.test.ts:87-141]()`).

Sources: `[packages/daemon/src/domain/context-usage-store.ts:83-172]`, `[packages/daemon/test/claude-collector.test.ts:42-124]()`

### Freshness and Generation Guards
* **Freshness Threshold**: Samples older than `FRESHNESS_THRESHOLD_MS` (10 minutes) are flagged as `fresh: false` while retaining their last known values for compact UI displays (`[packages/daemon/src/domain/context-usage-store.ts:14-141]`, `[packages/daemon/test/context-usage-store.test.ts:160-169]()`).
* **Prior Generation Guard**: `isPriorGenerationReading()` rejects telemetry samples whose timestamps predate the current occupant's boot time, preventing retired predecessor quotas from contaminating active tenant metrics after session handovers (`[packages/daemon/src/domain/context-usage-store.ts:105-113]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: Context Usage Telemetry"
        A["claude-statusline-context.cjs"] -->|Writes JSON| B["SidecarFile"]
        C["Codex Rollout JSONL"] -->|Emits token_count| D["ContextUsageStore.readCodexAndNormalize"]
        B --> E["ContextUsageStore.readAndNormalize"]
        E --> F["ContextUsageRecord"]
        D --> F
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F default;
```
Title: Context Usage Ingestion Pipeline
Sources: `[packages/daemon/src/domain/context-usage-store.ts:14-172]`, `[packages/daemon/test/context-usage-store.test.ts:87-169]()`

---

## 4. Provider Telemetry and Signals

Provider telemetry subsystems track rate limits, tier capacities, and subscription limits across upstream AI coding providers. The telemetry daemon collects rolling sample sets keyed by seat identifiers, aggregating account status (subscription vs API key usage) and rate limit resets (e.g., 5-hour and 7-day usage percentages) (`[packages/daemon/test/claude-collector.test.ts:102-124]()`). This metadata supports preemptive throttling warnings and cross-host usage rollups.

Sources: `[packages/daemon/test/claude-collector.test.ts:102-124]`, `[packages/daemon/test/provider-host-usage-rollup.test.ts]()`

---

## 5. Model Divergence Monitor and Effective Model Readers

The `ModelDivergenceMonitor` detects when a running seat's effective model diverges from its pinned model specification (`[packages/daemon/src/domain/model-divergence/model-divergence-monitor.ts:1-134]()`). This mechanism is cause-agnostic, catching silent degradation caused by API parameter errors or environment constraints (`[packages/daemon/test/model-divergence-monitor.test.ts:1-146]()`).

### Effective Model Readers
Because requested config echoes can be misleading, effective models are read directly from the runtime's own generated records (`[packages/daemon/src/domain/model-divergence/effective-model-readers.ts:1-112]()`):
* **Claude Code (`readClaudeEffectiveModel`)**: Scans the tail of the transcript file for the newest non-synthetic model-bearing assistant record (`[packages/daemon/src/domain/model-divergence/effective-model-readers.ts:51-66]()`).
* **Codex (`readCodexEffectiveModel`)**: Searches rollout logs backward from EOF using chunked tail scanning to extract `turn_context` or `world_state.collaboration_mode.model` values (`[packages/daemon/src/domain/model-divergence/effective-model-readers.ts:68-112]()`).

Sources: `[packages/daemon/src/domain/model-divergence/model-divergence-monitor.ts:1-134]`, `[packages/daemon/src/domain/model-divergence/effective-model-readers.ts:1-112]()`

### Four-Channel Proclamation
When divergence is detected, the monitor broadcasts a proclamation across four channels (`[packages/daemon/src/domain/model-divergence/model-divergence-monitor.ts:16-54]()`):
1. **Orchestrator**: The seat's own rig orchestrator sessions.
2. **Operator**: The workspace administrator seat.
3. **Oversight**: The fleet oversight judgment seat.
4. **Human via Slack**: A named procedural deferral (`human-via-Slack: deferred: M1 not landed`) ensuring zero silent failures (`[packages/daemon/src/domain/model-divergence/model-divergence-monitor.ts:90]()`).

Performance is optimized via a workspace-wide `ProcessCensus` that ensures exactly one process enumeration per check pass regardless of the number of active seats (`[packages/daemon/test/model-divergence-monitor.test.ts:45-78]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: Model Divergence Monitor"
        A["ModelDivergenceMonitor.checkOnce"] --> B["ProcessCensus"]
        A --> C["readClaudeEffectiveModel"]
        A --> D["readCodexEffectiveModel"]
        C --> E["ModelDivergenceProclamation"]
        D --> E
        E --> F["ChannelOutcome: orchestrator"]
        E --> G["ChannelOutcome: operator"]
        E --> H["ChannelOutcome: oversight"]
        E --> I["ChannelOutcome: slack-deferred"]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I default;
```
Title: Model Divergence Proclamation Channels
Sources: `[packages/daemon/src/domain/model-divergence/model-divergence-monitor.ts:16-90]`, `[packages/daemon/test/model-divergence-monitor.test.ts:45-146]()`

---

# Page: Coordination: Queues, Messaging and Gateways

# Coordination: Queues, Messaging and Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/as-built/architecture/content-surfaces.md](docs/as-built/architecture/content-surfaces.md)
- [docs/as-built/architecture/coordination-primitive.md](docs/as-built/architecture/coordination-primitive.md)
- [docs/as-built/architecture/living-notes-review.md](docs/as-built/architecture/living-notes-review.md)
- [docs/as-built/architecture/mission-control.md](docs/as-built/architecture/mission-control.md)
- [docs/as-built/architecture/workflow-runtime.md](docs/as-built/architecture/workflow-runtime.md)
- [docs/as-built/architecture/workspace-primitive.md](docs/as-built/architecture/workspace-primitive.md)
- [packages/cli/src/cli-error.ts](packages/cli/src/cli-error.ts)
- [packages/cli/src/commands/queue.ts](packages/cli/src/commands/queue.ts)
- [packages/cli/src/daemon-reachability.ts](packages/cli/src/daemon-reachability.ts)
- [packages/cli/test/daemon-blocked-connection.test.ts](packages/cli/test/daemon-blocked-connection.test.ts)
- [packages/cli/test/queue-destination-advisory.test.ts](packages/cli/test/queue-destination-advisory.test.ts)
- [packages/cli/test/queue.test.ts](packages/cli/test/queue.test.ts)
- [packages/cli/test/response-integrity.test.ts](packages/cli/test/response-integrity.test.ts)
- [packages/cli/test/wake-after-invalid-duration.test.ts](packages/cli/test/wake-after-invalid-duration.test.ts)
- [packages/daemon/src/db/all-migrations.ts](packages/daemon/src/db/all-migrations.ts)
- [packages/daemon/src/domain/hot-potato-enforcer.ts](packages/daemon/src/domain/hot-potato-enforcer.ts)
- [packages/daemon/src/domain/inbox-handler.ts](packages/daemon/src/domain/inbox-handler.ts)
- [packages/daemon/src/domain/queue-repository.ts](packages/daemon/src/domain/queue-repository.ts)
- [packages/daemon/src/domain/queue-transition-log.ts](packages/daemon/src/domain/queue-transition-log.ts)
- [packages/daemon/src/routes/queue.ts](packages/daemon/src/routes/queue.ts)
- [packages/daemon/test/inbox-handler.test.ts](packages/daemon/test/inbox-handler.test.ts)
- [packages/daemon/test/queue-cross-host-create.test.ts](packages/daemon/test/queue-cross-host-create.test.ts)
- [packages/daemon/test/queue-cross-host-handoff.test.ts](packages/daemon/test/queue-cross-host-handoff.test.ts)
- [packages/daemon/test/queue-list-compact.test.ts](packages/daemon/test/queue-list-compact.test.ts)
- [packages/daemon/test/queue-recent-transitions.test.ts](packages/daemon/test/queue-recent-transitions.test.ts)
- [packages/daemon/test/queue-repository.test.ts](packages/daemon/test/queue-repository.test.ts)
- [packages/daemon/test/queue-routes.test.ts](packages/daemon/test/queue-routes.test.ts)
- [packages/daemon/test/self-host-queue-sender.test.ts](packages/daemon/test/self-host-queue-sender.test.ts)
- [packages/tui/test/founder-live-qa-correction.test.ts](packages/tui/test/founder-live-qa-correction.test.ts)
- [packages/tui/test/instance-mission-control.test.ts](packages/tui/test/instance-mission-control.test.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of work coordination primitives, durable queues, inter-agent messaging, human gateway integrations, and cross-host routing within OpenRig. Coordination subsystems ensure that asynchronous agent tasks, handoffs, and human interventions execute transactionally without state divergence or lost wakes. 

This is a **PARENT** page. Detailed implementation mechanics, state machines, and deep algorithmic references are maintained in the respective child pages. For detailed specifications, refer to:
- [Queue Repository and Hot-Potato Contract](#5.1)
- [Wakes, Outbox, Parking and Delivery Policies](#5.2)
- [Agent Messaging: send, broadcast, ask, chatroom](#5.3)
- [Gateway and Slack Integration](#5.4)
- [Cross-Host Operation](#5.5)

---

## 5.1. Queue Repository and Hot-Potato Contract

Work items within OpenRig are managed via durable queue entities (`QueueItem`) governed by strict lifecycle rules [packages/daemon/src/domain/queue-repository.ts:33-42](). The core data layer is implemented in `QueueRepository`, which manages state transitions from `pending` through `in-progress` to terminal states like `done` or `handed-off` [packages/daemon/src/domain/queue-repository.ts:33-52]().

To prevent abandoned work, OpenRig enforces a **Hot-Potato Contract**. Any queue item transitioning to `done` must carry a validated `closure_reason` selected from a strict enumeration [packages/daemon/src/domain/hot-potato-enforcer.ts:1-28](). Validation is executed via `validateClosure()`, ensuring required targets accompany specific closure types [packages/daemon/src/domain/hot-potato-enforcer.ts:20-22](). Additionally, queue creation supports `target_repo` scoping validated against the source rig's typed workspace configuration [packages/daemon/src/routes/queue.ts:98-125]().

Diagram: Queue Coordination and Hot-Potato Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
  NL_Create["Create Work Item"] --> Code_Create["QueueRepository.create() (queue-repository.ts)"]
  Code_Create --> State_Pending["State: pending"]
  State_Pending --> Code_Claim["QueueRepository.claim() (queue-repository.ts)"]
  Code_Claim --> State_Active["State: in-progress"]
  State_Active --> Code_Close["QueueRepository.update() (queue-repository.ts)"]
  Code_Close --> Code_Validate["validateClosure() (hot-potato-enforcer.ts)"]
  Code_Validate --> CheckReason{"Valid closureReason?"}
  CheckReason -->|Yes| State_Terminal["State: done / handed-off"]
  CheckReason -->|No| Err_Reject["QueueRepositoryError (400)"]
```
Sources: [packages/daemon/src/domain/queue-repository.ts:33-52](), [packages/daemon/src/domain/hot-potato-enforcer.ts:1-28](), [packages/daemon/src/routes/queue.ts:98-125]()

For detailed transition rules, claim/handoff semantics, and target repository scoping, see [Queue Repository and Hot-Potato Contract](#5.1).

---

## 5.2. Wakes, Outbox, Parking and Delivery Policies

Reliable inter-agent delivery relies on transactional closure between state transitions and external notification intents. The `OutboxHandler` records durable wake intents inside the database transaction that closes or hands off a queue item [packages/daemon/src/domain/outbox-handler.ts:1-16](). This guarantees that an executed work item cannot be closed without a corresponding delivery intent [packages/daemon/src/domain/queue-repository.ts:1-10]().

Outbox entries transition through delivery states (`pending`, `sending`, `delivered`, `failed`, `indeterminate`, `retained`, `retired`) [packages/daemon/src/domain/outbox-handler.ts:28-29](). The inbox mailbox subsystem (`InboxHandler`) provides drop-and-go semantics where receiver sessions can inspect, absorb into their main queue via `absorb()`, or deny pending items [packages/daemon/src/domain/inbox-handler.ts:1-15](). Delivery policies manage backoffs, wake ladders, and digest deferrals for parked owners.

Diagram: Outbox Transactional Closure (Natural Language to Code Entity Space)
```mermaid
graph TD
  NL_Handoff["Complete / Handoff QItem"] --> Code_Handoff["QueueRepository.handoff() (queue-repository.ts)"]
  Code_Handoff --> Txn_Start["SQLite Transaction Start (better-sqlite3)"]
  Txn_Start --> Update_Queue["Update Queue State to handed-off"]
  Txn_Start --> Stage_Outbox["OutboxHandler.record() (outbox-handler.ts)"]
  Txn_Start --> Txn_Commit["Transaction Commit (Atomic)"]
  Txn_Commit --> Drain_Outbox["Background Drainer / Transport Send"]
```
Sources: [packages/daemon/src/domain/queue-repository.ts:1-10](), [packages/daemon/src/domain/outbox-handler.ts:1-29](), [packages/daemon/src/domain/inbox-handler.ts:1-15]()

For complete details on durable wake intents, the wake ladder, and delivery deferral policies, see [Wakes, Outbox, Parking and Delivery Policies](#5.2).

---

## 5.3. Agent Messaging: send, broadcast, ask, chatroom

Inter-agent communication allows seats and operator tools to exchange messages, broadcast alerts, and hold structured chatroom conversations. Daemon routes enforce sender identity provenance by requiring transport-level headers (such as `X-OpenRig-Session`) rather than trusting request body claims [packages/daemon/src/routes/queue.ts:11-12]().

Messaging actions integrate with CLI verbs, MCP (Model Context Protocol) server tools, and the underlying chat repository to maintain auditable conversation threads across rigs and pods.

Sources: [packages/daemon/src/routes/queue.ts:11-14]()

For details on CLI commands, sender identity headers, and MCP tools, see [Agent Messaging: send, broadcast, ask, chatroom](#5.3).

---

## 5.4. Gateway and Slack Integration

The gateway subsystem bridges internal agent topologies with external communication channels, primarily Slack. It manages a human registry (`human-registry.js`), destination resolution (`destination-resolver.js`), and external admission policies (`external-admission.js`) to route notifications and human inputs securely [packages/daemon/src/domain/queue-repository.ts:5-6]().

Inbound messages from Slack trigger thread routing, session mapping, and delivery confirmation, allowing human operators to interact directly with running seats.

Sources: [packages/daemon/src/domain/queue-repository.ts:5-6]()

For detailed architecture of the human registry, destination resolution, and Slack threading, see [Gateway and Slack Integration](#5.4).

---

## 5.5. Cross-Host Operation

When openrig operates across multiple hosts or daemon nodes, the cross-host subsystem coordinates execution, state synchronization, and fanout contracts. The host registry (`hosts-registry-reader.js`) tracks available daemon instances, while fanout contracts (`fanout-contract.js`) manage secure remote forwarding and file transfers [packages/daemon/src/routes/queue.ts:19-20]().

Remote HTTP requests (`remoteJsonRequest`) enforce strict timeout budgets and record cross-host provenance tags (such as `cross-host` and `from-host:<name>`) to preserve auditability when work transitions between distinct host daemons [packages/daemon/src/routes/queue.ts:20-54]().

Sources: [packages/daemon/src/routes/queue.ts:19-54]()

For specifications on host registries, cross-host executors, and fanout contracts, see [Cross-Host Operation](#5.5).

---

# Page: Queue Repository and Hot-Potato Contract

# Queue Repository and Hot-Potato Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/cli-error.ts](packages/cli/src/cli-error.ts)
- [packages/cli/src/commands/queue.ts](packages/cli/src/commands/queue.ts)
- [packages/cli/src/daemon-reachability.ts](packages/cli/src/daemon-reachability.ts)
- [packages/cli/test/daemon-blocked-connection.test.ts](packages/cli/test/daemon-blocked-connection.test.ts)
- [packages/cli/test/queue-destination-advisory.test.ts](packages/cli/test/queue-destination-advisory.test.ts)
- [packages/cli/test/queue.test.ts](packages/cli/test/queue.test.ts)
- [packages/cli/test/response-integrity.test.ts](packages/cli/test/response-integrity.test.ts)
- [packages/cli/test/slack-channel-map-cli.test.ts](packages/cli/test/slack-channel-map-cli.test.ts)
- [packages/cli/test/wake-after-invalid-duration.test.ts](packages/cli/test/wake-after-invalid-duration.test.ts)
- [packages/daemon/src/db/all-migrations.ts](packages/daemon/src/db/all-migrations.ts)
- [packages/daemon/src/domain/gateway/destination-resolver.ts](packages/daemon/src/domain/gateway/destination-resolver.ts)
- [packages/daemon/src/domain/gateway/human-readiness.ts](packages/daemon/src/domain/gateway/human-readiness.ts)
- [packages/daemon/src/domain/gateway/slack/channel-map.ts](packages/daemon/src/domain/gateway/slack/channel-map.ts)
- [packages/daemon/src/domain/hot-potato-enforcer.ts](packages/daemon/src/domain/hot-potato-enforcer.ts)
- [packages/daemon/src/domain/inbox-handler.ts](packages/daemon/src/domain/inbox-handler.ts)
- [packages/daemon/src/domain/outbox-handler.ts](packages/daemon/src/domain/outbox-handler.ts)
- [packages/daemon/src/domain/queue-repository.ts](packages/daemon/src/domain/queue-repository.ts)
- [packages/daemon/src/domain/queue-transition-log.ts](packages/daemon/src/domain/queue-transition-log.ts)
- [packages/daemon/src/routes/queue.ts](packages/daemon/src/routes/queue.ts)
- [packages/daemon/test/claude-auto-startup.test.ts](packages/daemon/test/claude-auto-startup.test.ts)
- [packages/daemon/test/claude-conversation-rotation.test.ts](packages/daemon/test/claude-conversation-rotation.test.ts)
- [packages/daemon/test/claude-full-restore.test.ts](packages/daemon/test/claude-full-restore.test.ts)
- [packages/daemon/test/external-nudge-accounting.test.ts](packages/daemon/test/external-nudge-accounting.test.ts)
- [packages/daemon/test/gateway-destination-routing.test.ts](packages/daemon/test/gateway-destination-routing.test.ts)
- [packages/daemon/test/gateway-human-readiness.test.ts](packages/daemon/test/gateway-human-readiness.test.ts)
- [packages/daemon/test/inbox-handler.test.ts](packages/daemon/test/inbox-handler.test.ts)
- [packages/daemon/test/native-claude-delivery.test.ts](packages/daemon/test/native-claude-delivery.test.ts)
- [packages/daemon/test/outbox-handler.test.ts](packages/daemon/test/outbox-handler.test.ts)
- [packages/daemon/test/p34-terminal-closing-writers.test.ts](packages/daemon/test/p34-terminal-closing-writers.test.ts)
- [packages/daemon/test/queue-cross-host-create.test.ts](packages/daemon/test/queue-cross-host-create.test.ts)
- [packages/daemon/test/queue-cross-host-handoff.test.ts](packages/daemon/test/queue-cross-host-handoff.test.ts)
- [packages/daemon/test/queue-list-compact.test.ts](packages/daemon/test/queue-list-compact.test.ts)
- [packages/daemon/test/queue-recent-transitions.test.ts](packages/daemon/test/queue-recent-transitions.test.ts)
- [packages/daemon/test/queue-repository.test.ts](packages/daemon/test/queue-repository.test.ts)
- [packages/daemon/test/queue-routes.test.ts](packages/daemon/test/queue-routes.test.ts)
- [packages/daemon/test/queue-target-repo.test.ts](packages/daemon/test/queue-target-repo.test.ts)
- [packages/daemon/test/queue-transactional-closure.test.ts](packages/daemon/test/queue-transactional-closure.test.ts)
- [packages/daemon/test/queue-write-reconciliation.test.ts](packages/daemon/test/queue-write-reconciliation.test.ts)
- [packages/daemon/test/seat-delivery-guard.test.ts](packages/daemon/test/seat-delivery-guard.test.ts)
- [packages/daemon/test/self-host-queue-sender.test.ts](packages/daemon/test/self-host-queue-sender.test.ts)
- [packages/daemon/test/send-runtime-not-running.test.ts](packages/daemon/test/send-runtime-not-running.test.ts)
- [packages/tui/test/founder-live-qa-correction.test.ts](packages/tui/test/founder-live-qa-correction.test.ts)
- [packages/tui/test/instance-mission-control.test.ts](packages/tui/test/instance-mission-control.test.ts)

</details>



## Purpose and Scope
This page covers the coordination and work-tracking primitives of OpenRig: the `QueueRepository`, its state machine (`QueueState`, `TERMINAL_QUEUE_STATES`, `ACTIVE_QUEUE_STATES`), the strict hot-potato closure contract, transactional closure (W1 atomicity), target repository scoping (`validateTargetRepo`), and interaction with inbox/outbox handlers (`InboxHandler`, `OutboxHandler`).

Sources: `[packages/daemon/src/domain/queue-repository.ts:30-61]`, `[packages/daemon/src/routes/queue.ts:87-114]`, `[packages/daemon/src/domain/outbox-handler.ts:25-30]`, `[packages/daemon/src/domain/inbox-handler.ts:5-7]`

---

## Queue States and Transition Lifecycle
The queue state machine governs all asynchronous work items (`QueueItem`). States are strictly bounded by `QUEUE_STATES` and categorized into active progress states (`ACTIVE_QUEUE_STATES`) and terminal closure states (`TERMINAL_QUEUE_STATES`).

```mermaid
graph TD
    subcode ["Natural Language Space to Code Entity Space: QUEUE_STATES & Transitions"]
    Pending["pending"] -->|claim| InProgress["in-progress"]
    InProgress -->|update| Blocked["blocked"]
    InProgress -->|handoff| HandedOff["handed-off"]
    InProgress -->|update| Done["done"]
    Blocked -->|claim| InProgress
    Blocked -->|cancel| Canceled["canceled"]
    Pending -->|deny| Denied["denied"]
    Pending -->|cancel| Canceled
    InProgress -->|fail| Failed["failed"]
```
*Sources: `[packages/daemon/src/domain/queue-repository.ts:30-61]`*

The state machine enforces that terminal states (`done`, `handed-off`) cannot be re-entered without an explicit acknowledgment or reopen path. The helper `isTerminalState` checks against `TERMINAL_QUEUE_STATES`, while `isBlockerLive` uses `ACTIVE_QUEUE_STATES`.

Sources: `[packages/daemon/src/domain/queue-repository.ts:30-61]`, `[packages/daemon/src/routes/queue.ts:116-133]`

---

## Queue Repository Architecture and Methods
`QueueRepository` manages persistence, transition logging (`QueueTransitionLog`), and event emission via `EventBus`. It also supports diagnostics like `findUndelivered` and `classifyNudgeFailure` to inspect failed delivery strands.

```mermaid
graph TD
    subcode ["Code Entity Space: QueueRepository Subsystem"]
    HTTP["queueRoutes() /api/queue"] -->|calls| QR["QueueRepository"]
    QR -->|reads/writes| DB[("Database better-sqlite3")]
    QR -->|logs transitions| QTL["QueueTransitionLog"]
    QR -->|commits wake intents| OB["OutboxHandler"]
    QR -->|emits events| EB["EventBus"]
```
*Sources: `[packages/daemon/src/domain/queue-repository.ts:112-160]`, `[packages/daemon/src/routes/queue.ts:66-81]`, `[packages/daemon/src/domain/outbox-handler.ts:109-169]`*

Key methods on `QueueRepository`:
- `create(input)`: Stamps a new `qitemId` (format `qitem-YYYYMMDDHHmmss-xxxxxxxx`), logs a `pending` transition, and emits `queue.created`. `[packages/daemon/test/queue-repository.test.ts:44-57]`
- `claim(params)`: Transitions an item from `pending` (or re-claims `blocked`) to `in-progress`, computing `closure_required_at` based on assigned tier. `[packages/daemon/test/queue-repository.test.ts:111-118]`
- `handoff(params)`: Executes a transactional close of the current qitem and spawns a successor qitem. `[packages/daemon/test/queue-transactional-closure.test.ts:133-145]`
- `update(params)`: Modifies states, records structured notes, and arms optional wake timers. `[packages/daemon/test/queue-routes.test.ts:124-137]`
- `findUndelivered()` / `classifyNudgeFailure()`: Surfaces pending strands with failed nudges categorized into `permanent-topology`, `transient`, or `unknown`. `[packages/daemon/test/queue-repository.test.ts:65-96]`

Sources: `[packages/daemon/src/domain/queue-repository.ts:112-250]`, `[packages/daemon/test/queue-repository.test.ts:44-118]`

---

## Hot-Potato Contract and Closure Rules
The hot-potato contract enforces that work items cannot linger indefinitely in active states. When an item is claimed, a `closure_required_at` deadline is computed from its tier. 

Terminating an item with `state=done` without a valid closure reason triggers strict rejection (`missing_closure_reason` or `invalid_closure_reason`) returning HTTP 400. Valid reasons are evaluated against the hot-potato enforcer.

```typescript
// Example error code mapping in queue routes for hot-potato failures
const status = err.code === "qitem_not_found" ? 404
  : err.code === "missing_closure_reason" ? 400
  : err.code === "invalid_closure_reason" ? 400
  : err.code === "missing_closure_target" ? 400
  : err.code === "invalid_state" ? 400;
```
Sources: `[packages/cli/src/commands/queue.ts:20-23]`, `[packages/daemon/src/routes/queue.ts:116-133]`, `[packages/daemon/src/domain/hot-potato-enforcer.ts:1-21]`

---

## Transactional Closure (W1)
Transactional closure guarantees that a qitem terminal act (close + transition) and its durable wake intent (`outbox_entries`) commit atomically as *one act or none*. 

Because an external socket or pane write cannot execute inside a SQLite transaction without lying about delivery, OpenRig writes a durable intent row (`outbox_entries`) inside the exact same database transaction as the state transition. The outbox drainer subsequently processes the intent asynchronously.

```mermaid
graph TD
    subcode ["Code Entity Space: W1 Transactional Closure Flow"]
    TxStart["db.transaction"] --> UpdateState["QueueRepository: update / handoff state=handed-off"]
    UpdateState --> StageIntent["OutboxHandler: stageWakeIntent outbox_entries"]
    StageIntent --> TxCommit["db.transaction Commit"]
    TxCommit --> Drainer["OutboxDrainer / Async Nudge"]
```
*Sources: `[packages/daemon/test/queue-transactional-closure.test.ts:7-21]`, `[packages/daemon/src/domain/queue-repository.ts:112-250]`*

If no outbox handler is attached when a nudge-intended terminal action is requested, the operation **fails closed** rather than performing a silent unintended close.

Sources: `[packages/daemon/test/queue-transactional-closure.test.ts:102-146]`

---

## Target Repository Scoping
When creating or routing queue items, `validateTargetRepo` inspects the source session, resolves its rig workspace via `RigRepository`, and asserts that `target_repo` matches one of the declared repositories in `RigSpec.workspace.repos[]`.

```typescript
// Validation snippet logic within queue routes
function validateTargetRepo(
  c: { get: (key: string) => unknown },
  sourceSession: string,
  targetRepo: string,
): { ok: true } | { ok: false; error: string; message: string; meta?: Record<string, unknown> } {
  // Resolves rig workspace and validates targetRepo membership
}
```

If validation fails, the daemon returns an `unknown_target_repo` structured error along with the list of known repositories.

Sources: `[packages/daemon/src/routes/queue.ts:87-114]`

---

## Inbox and Outbox Subsystem Integration
The queue subsystem integrates directly with mailbox handlers:
- **`InboxHandler`**: Manages drop-and-go mailbox entries (`InboxEntry`). Receivers invoke `absorb()` to promote a pending inbox drop into a main queue item (`QueueItem`), suppressing duplicate notifications. `[packages/daemon/src/domain/inbox-handler.ts:67-186]`
- **`OutboxHandler`**: Manages sender-side outbox audit records (`OutboxEntry`) and tracks delivery states across `pending`, `sending`, `delivered`, `failed`, and `indeterminate`. `[packages/daemon/src/domain/outbox-handler.ts:25-60]`

Sources: `[packages/daemon/src/domain/inbox-handler.ts:5-186]`, `[packages/daemon/src/domain/outbox-handler.ts:25-169]`

---

# Page: Wakes, Outbox, Parking and Delivery Policies

# Wakes, Outbox, Parking and Delivery Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/db/migrations/017_pod_namespace.ts](packages/daemon/src/db/migrations/017_pod_namespace.ts)
- [packages/daemon/src/db/migrations/078_idle_gate_fired_condition.ts](packages/daemon/src/db/migrations/078_idle_gate_fired_condition.ts)
- [packages/daemon/src/domain/activity-taxonomy.ts](packages/daemon/src/domain/activity-taxonomy.ts)
- [packages/daemon/src/domain/agent-activity-store.ts](packages/daemon/src/domain/agent-activity-store.ts)
- [packages/daemon/src/domain/event-bus.ts](packages/daemon/src/domain/event-bus.ts)
- [packages/daemon/src/domain/parked-query.ts](packages/daemon/src/domain/parked-query.ts)
- [packages/daemon/src/domain/pod-repository.ts](packages/daemon/src/domain/pod-repository.ts)
- [packages/daemon/src/domain/policies/idle-gate-qitem.ts](packages/daemon/src/domain/policies/idle-gate-qitem.ts)
- [packages/daemon/src/domain/ps-projection.ts](packages/daemon/src/domain/ps-projection.ts)
- [packages/daemon/src/domain/queue-pickup.ts](packages/daemon/src/domain/queue-pickup.ts)
- [packages/daemon/src/domain/queue-stuck-sweep.ts](packages/daemon/src/domain/queue-stuck-sweep.ts)
- [packages/daemon/src/domain/queue-wake-ladder.ts](packages/daemon/src/domain/queue-wake-ladder.ts)
- [packages/daemon/src/domain/queue-wake-repository.ts](packages/daemon/src/domain/queue-wake-repository.ts)
- [packages/daemon/src/domain/seat-activity-service.ts](packages/daemon/src/domain/seat-activity-service.ts)
- [packages/daemon/src/domain/session-transport.ts](packages/daemon/src/domain/session-transport.ts)
- [packages/daemon/src/index.ts](packages/daemon/src/index.ts)
- [packages/daemon/src/routes/activity.ts](packages/daemon/src/routes/activity.ts)
- [packages/daemon/src/routes/events.ts](packages/daemon/src/routes/events.ts)
- [packages/daemon/test/activity-adapter-rungs.test.ts](packages/daemon/test/activity-adapter-rungs.test.ts)
- [packages/daemon/test/activity-evidence-ladder.test.ts](packages/daemon/test/activity-evidence-ladder.test.ts)
- [packages/daemon/test/activity-ingest-seam.test.ts](packages/daemon/test/activity-ingest-seam.test.ts)
- [packages/daemon/test/activity-relay-endpoint.test.ts](packages/daemon/test/activity-relay-endpoint.test.ts)
- [packages/daemon/test/agent-activity-store-construction-site.test.ts](packages/daemon/test/agent-activity-store-construction-site.test.ts)
- [packages/daemon/test/agent-activity-store.test.ts](packages/daemon/test/agent-activity-store.test.ts)
- [packages/daemon/test/attach-terminal-activity-and-work.test.ts](packages/daemon/test/attach-terminal-activity-and-work.test.ts)
- [packages/daemon/test/attention-needs-input-provenance.test.ts](packages/daemon/test/attention-needs-input-provenance.test.ts)
- [packages/daemon/test/claude-question-picker.test.ts](packages/daemon/test/claude-question-picker.test.ts)
- [packages/daemon/test/event-bus.test.ts](packages/daemon/test/event-bus.test.ts)
- [packages/daemon/test/event-nested-fanout.test.ts](packages/daemon/test/event-nested-fanout.test.ts)
- [packages/daemon/test/event-notify-envelope.test.ts](packages/daemon/test/event-notify-envelope.test.ts)
- [packages/daemon/test/events-route.test.ts](packages/daemon/test/events-route.test.ts)
- [packages/daemon/test/fixtures/claude-question-picker-2.1.289.json](packages/daemon/test/fixtures/claude-question-picker-2.1.289.json)
- [packages/daemon/test/fixtures/claude-question-picker-issue728.json](packages/daemon/test/fixtures/claude-question-picker-issue728.json)
- [packages/daemon/test/held-wake-escalation.test.ts](packages/daemon/test/held-wake-escalation.test.ts)
- [packages/daemon/test/idle-gate-qitem-policy.test.ts](packages/daemon/test/idle-gate-qitem-policy.test.ts)
- [packages/daemon/test/parked-query.test.ts](packages/daemon/test/parked-query.test.ts)
- [packages/daemon/test/pod-repository.test.ts](packages/daemon/test/pod-repository.test.ts)
- [packages/daemon/test/prompt-blocked-alert.test.ts](packages/daemon/test/prompt-blocked-alert.test.ts)
- [packages/daemon/test/prompt-clear-continuation.test.ts](packages/daemon/test/prompt-clear-continuation.test.ts)
- [packages/daemon/test/ps-projection.test.ts](packages/daemon/test/ps-projection.test.ts)
- [packages/daemon/test/queue-claim-blocker.test.ts](packages/daemon/test/queue-claim-blocker.test.ts)
- [packages/daemon/test/queue-park-wake.test.ts](packages/daemon/test/queue-park-wake.test.ts)
- [packages/daemon/test/queue-pickup.test.ts](packages/daemon/test/queue-pickup.test.ts)
- [packages/daemon/test/queue-stuck-sweep.test.ts](packages/daemon/test/queue-stuck-sweep.test.ts)
- [packages/daemon/test/queue-wake-ladder.test.ts](packages/daemon/test/queue-wake-ladder.test.ts)
- [packages/daemon/test/seat-activity-retirement-hooks.test.ts](packages/daemon/test/seat-activity-retirement-hooks.test.ts)
- [packages/daemon/test/seat-activity-retirement.test.ts](packages/daemon/test/seat-activity-retirement.test.ts)
- [packages/daemon/test/seat-activity-service.test.ts](packages/daemon/test/seat-activity-service.test.ts)
- [packages/daemon/test/send-prompt-guard.test.ts](packages/daemon/test/send-prompt-guard.test.ts)
- [packages/daemon/test/session-transport.test.ts](packages/daemon/test/session-transport.test.ts)

</details>



## Purpose and Scope

This section details the coordination and messaging reliability subsystem within OpenRig. It covers durable wake intents managed by transition tables, reliable delivery via outbox/inbox handlers, the S01 wake-or-escalate retry ladder, the parked owner consumer supervisor policy, and delivery deferral/digest mechanisms. These primitives ensure that agent handoffs, seat wakes, and human-facing interventions survive daemon restarts without silent drops or duplicate deliveries.

Sources: [packages/daemon/test/queue-park-wake.test.ts:1-151](), [packages/daemon/src/domain/policies/parked-owner-consumer.ts:1-23]()

---

## 1. Durable Wake Intents and Transition Wakes

OpenRig implements durable wake tracking by binding wake intents directly to append-only queue transitions rather than transient memory state. The SQLite table `queue_transition_wakes` records the precise lifecycle phase (`armed` or `fired`), wake kind (`watchdog`, `timer`, or `blocker`), and the reference ID of the target job or trigger [packages/daemon/test/queue-park-wake.test.ts:27-42]().

### Core Components and Schema
* **`QueueWakeRepository`**: Manages persistence and state projection for transition-bound park wakes [packages/daemon/src/domain/queue-wake-repository.ts:57-64](). It evaluates whether an armed wake is still live [packages/daemon/src/domain/queue-wake-repository.ts:90-120]().
* **`queue_transition_wakes`**: Relates a `transition_id` in `queue_transitions` to a `qitem_id`, `phase`, `wake_kind`, and `wake_ref` [packages/daemon/test/queue-park-wake.test.ts:27-42]().

Diagram: Durable Wake Architecture and Code Entities
```mermaid
graph TD
  subgraph "Database Schema"
    QT["queue_transitions"]
    QTW["queue_transition_wakes"]
    QI["queue_items"]
  end
  subgraph "Domain Layer"
    QWR["QueueWakeRepository"]
    QR["QueueRepository"]
  end
  QR -->| "Appends transition" | QT
  QWR -->| "Records wake link" | QTW
  QT -.->| "Foreign Key join" | QTW
  QWR -->| "Projects status" | QI
  
  classDef default stroke:#000,fill:none;
```
*Sources: [packages/daemon/test/queue-park-wake.test.ts:27-42](), [packages/daemon/src/domain/queue-wake-repository.ts:57-120]()*

---

## 2. Outbox and Inbox Handlers

To guarantee delivery across network boundaries and process restarts, OpenRig relies on transactional outbox and inbox patterns.

* **`OutboxHandler`**: Intercepts domain events and state updates, writing them to outbox tables within the same SQLite transaction as the state change. A background polling loop or synchronous flusher dispatches these entries to their transports [packages/daemon/test/queue-park-wake.test.ts:68]().
* **Delivery & Nudges**: Transports (such as tmux panes or gateway connectors) execute the physical send operation. Failure to reach a target seat records a structured failure result in the row's state (e.g., `last_nudge_result`), feeding directly into the wake ladder [packages/daemon/src/domain/queue-stuck-sweep.ts:64-71]().

Sources: [packages/daemon/test/queue-park-wake.test.ts:15-16](), [packages/daemon/src/domain/queue-stuck-sweep.ts:64-71]()

---

## 3. Wake Ladder and Retry/Escalation Engine

When a handoff wake fails, the system avoids silent parking by employing a bounded retry ladder (S01 specification) [packages/daemon/test/queue-wake-ladder.test.ts:1-15]().

### Lifecycle of a Failed Wake
1. **Retry Rungs**: Failed wake attempts are recorded using marker prefixes like `wake-attempt:` and `escalation-rung:` in the queue transition log [packages/daemon/src/domain/queue-stuck-sweep.ts:41-48]().
2. **Orchestrator Escalation**: If retries are exhausted within the config-keyed window, the obligation escalates to the destination's orchestrator (via `delegates_to` topology) [packages/daemon/src/domain/queue-wake-ladder.ts:33-42]().
3. **Suspension Handling**: Suspension is derived from node handover status (`nodes.handover_at`) within a bounded grace window, preventing wake attempts while a seat is actively swapping [packages/daemon/src/domain/queue-wake-ladder.ts:28-33]().

Diagram: Wake Ladder Escalation Flow
```mermaid
graph TD
  WAKE["Initial Wake Attempt"] -->| "Failed" | RETRY["Retry Ladder (wake-attempt:N)"]
  RETRY -->| "Within Cap" | TIMER["Schedule Next Retry Tick"]
  TIMER --> WAKE
  RETRY -->| "Exhausted" | ESCALATE["Orchestrator Escalation Rung"]
  ESCALATE -->| "Unresolved" | OPERATOR["Operator Surface / Findings"]

  classDef default stroke:#000,fill:none;
```
*Sources: [packages/daemon/src/domain/queue-wake-ladder.ts:33-68](), [packages/daemon/test/queue-wake-ladder.test.ts:1-15]()*

---

## 4. Parked Owner Consumer Policy

The parked owner consumer policy supervises rigs to ensure parked seats with unresolved obligations receive appropriate wakeup signals without duplication [packages/daemon/src/domain/policies/parked-owner-consumer.ts:1-23]().

### Mechanics of the Consumer Policy
* **Rig-Level Anchor**: A single supervisor job per rig evaluates seat states using the central diagnosis engine (`diagnoseRigParked`) [packages/daemon/src/domain/policies/parked-owner-consumer.ts:5-8]().
* **Reserve-Before-Deliver**: To achieve at-most-once semantics, the episode receipt is written as a queue transition (`parked-owner wake reserved:`) *before* the delivery engine executes the send [packages/daemon/src/domain/policies/parked-owner-consumer.ts:10-18]().
* **Deduplication & Health**: The policy inspects held obligations and distinguishes between healthy holds and unhealthy blocking conditions [packages/daemon/src/domain/policies/parked-owner-consumer.ts:143-166]().

Diagram: Parked Owner Consumer and Reservation Path
```mermaid
graph TD
  JOB["PolicyJob (parked-owner-consumer)"] --> DIAG["diagnoseRigParked()"]
  DIAG --> SEAT["ParkedSeatDiagnosisView"]
  SEAT --> EVAL{"Seat Parked & Unhealthy HELD?"}
  EVAL -->| "Yes" | RESERVE["Append Reserve Note (Row-Side Transition)"]
  RESERVE --> SEND["Send Wake to Seat Session"]
  SEND -->| "Refused / Interactive" | LADDER["Record Nudge Result in Ladder"]

  classDef default stroke:#000,fill:none;
```
*Sources: [packages/daemon/src/domain/policies/parked-owner-consumer.ts:29-144]()*

---

## 5. Delivery Deferral and Digest Policies

To prevent alert fatigue and respect provider rate limits or quiet hours, OpenRig implements delivery deferral and digest policies.

* **Delivery Deferral**: Evaluates incoming notifications against active window constraints, deferring low-urgency messages until the target seat transitions out of an intensive task or rate-limited state.
* **Digest Flush**: Aggregates deferred notifications over a sliding time window and flushes them as a single consolidated message payload to the target destination.

Sources: [packages/daemon/src/domain/policies/delivery-deferral.ts:1-1](), [packages/daemon/src/domain/policies/delivery-digest-flush.ts:1-1]()

---

# Page: Agent Messaging: send, broadcast, ask, chatroom

# Agent Messaging: send, broadcast, ask, chatroom

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/client.ts](packages/cli/src/client.ts)
- [packages/cli/src/commands/broadcast.ts](packages/cli/src/commands/broadcast.ts)
- [packages/cli/src/commands/chatroom.ts](packages/cli/src/commands/chatroom.ts)
- [packages/cli/src/commands/send.ts](packages/cli/src/commands/send.ts)
- [packages/cli/src/fetch-with-timeout.ts](packages/cli/src/fetch-with-timeout.ts)
- [packages/cli/src/lib/hosts/fanout-contract.ts](packages/cli/src/lib/hosts/fanout-contract.ts)
- [packages/cli/src/mcp-server.ts](packages/cli/src/mcp-server.ts)
- [packages/cli/src/sender-identity.ts](packages/cli/src/sender-identity.ts)
- [packages/cli/test/broadcast.test.ts](packages/cli/test/broadcast.test.ts)
- [packages/cli/test/chatroom.test.ts](packages/cli/test/chatroom.test.ts)
- [packages/cli/test/client-body-timeout.test.ts](packages/cli/test/client-body-timeout.test.ts)
- [packages/cli/test/client-headers.test.ts](packages/cli/test/client-headers.test.ts)
- [packages/cli/test/client.test.ts](packages/cli/test/client.test.ts)
- [packages/cli/test/cross-host-commands.test.ts](packages/cli/test/cross-host-commands.test.ts)
- [packages/cli/test/cross-host-http.test.ts](packages/cli/test/cross-host-http.test.ts)
- [packages/cli/test/fetch-with-timeout.test.ts](packages/cli/test/fetch-with-timeout.test.ts)
- [packages/cli/test/mcp-server.test.ts](packages/cli/test/mcp-server.test.ts)
- [packages/cli/test/self-host-triple.test.ts](packages/cli/test/self-host-triple.test.ts)
- [packages/cli/test/send-header.test.ts](packages/cli/test/send-header.test.ts)
- [packages/cli/test/send.test.ts](packages/cli/test/send.test.ts)
- [packages/daemon/src/db/migrations/016_chat_messages.ts](packages/daemon/src/db/migrations/016_chat_messages.ts)
- [packages/daemon/src/domain/chat-repository.ts](packages/daemon/src/domain/chat-repository.ts)
- [packages/daemon/src/lib/pane-envelope.ts](packages/daemon/src/lib/pane-envelope.ts)
- [packages/daemon/src/routes/chat.ts](packages/daemon/src/routes/chat.ts)
- [packages/daemon/src/routes/transport.ts](packages/daemon/src/routes/transport.ts)
- [packages/daemon/test/chat-repository.test.ts](packages/daemon/test/chat-repository.test.ts)
- [packages/daemon/test/chat-routes.test.ts](packages/daemon/test/chat-routes.test.ts)
- [packages/daemon/test/pane-envelope.test.ts](packages/daemon/test/pane-envelope.test.ts)
- [packages/daemon/test/self-host-envelope-triple.test.ts](packages/daemon/test/self-host-envelope-triple.test.ts)
- [packages/daemon/test/terminal-auth.test.ts](packages/daemon/test/terminal-auth.test.ts)
- [packages/daemon/test/transport-routes.test.ts](packages/daemon/test/transport-routes.test.ts)

</details>



## Purpose and Scope
This section covers core inter-agent communication, archaeology, and coordination primitives in OpenRig: point-to-point agent messaging (`send`), topology-wide fan-out (`broadcast`), natural language history queries and headless session wake (`ask`), and persistent chat rooms (`chatroom`). It details CLI verbs, daemon transport routes, pane envelope formatting with anti-storm scales, MCP server tools, and database persistence layers.

*Sources*: `packages/cli/src/commands/send.ts:1-94` [], `packages/cli/src/commands/broadcast.ts:1-61` [], `packages/cli/src/commands/chatroom.ts:1-89` []

---

## 1. Inter-Agent Messaging: `send` and `broadcast`

The `rig send` verb enables point-to-point messaging between seats and external participants. When executed, it collects sender identity provenance from the active environment and builds an email-style envelope before forwarding the payload to the daemon transport API (`packages/cli/src/commands/send.ts:1-122` []). 

The `rig broadcast` verb targets multiple agent sessions across a rig or pod (`packages/cli/src/commands/broadcast.ts:27-61` []). It accepts an optional `--rig` or `--pod` selector, handles partial failures where individual target sessions reject input, and surfaces descriptive warnings if messages are dispatched without an established sender identity (`packages/cli/test/broadcast.test.ts:30-78` []). Under P18 deliver-and-label semantics, an env-less dispatch does not fail at the boundary; instead, it delivers carrying an honest `<unknown sender>` fallback marker (`packages/cli/src/commands/send.ts:26-33` []).

```mermaid
graph TD
    sub53_nls1[""Natural Language Space: rig send cmd""] --> sub53_ces1[""sendCommand packages/cli/src/commands/send.ts:1-122""]
    sub53_ces1 --> sub53_ces2[""wrapSendBody packages/cli/src/commands/send.ts:71-100""]
    sub53_ces2 --> sub53_ces3[""wrapPaneEnvelope packages/daemon/src/lib/pane-envelope.ts:1-20""]
    sub53_ces3 --> sub53_ces4[""transportRoutes packages/daemon/src/routes/transport.ts:1-142""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Messaging and Pane Envelope Data Flow linking Natural Language CLI invocation to Daemon transport modules.*

*Sources*: `packages/cli/src/commands/send.ts:1-122` [], `packages/cli/src/commands/broadcast.ts:1-128` [], `packages/cli/test/broadcast.test.ts:30-78` []

---

## 2. Pane Envelopes and Sender Identity Provenance

To ensure recipients can identify message sources and reply correctly, OpenRig wraps all inter-agent messages in email-style header envelopes. The formatting logic is shared via two byte-identical twins: `wrapSendBody` in the CLI package and `wrapPaneEnvelope` in the daemon package (`packages/cli/src/commands/send.ts:19-34` [], `packages/daemon/src/lib/pane-envelope.ts:1-20` []).

### Envelope Metadata and Scopes
The `EnvelopeMeta` and `EnvelopeScope` interfaces structure transport metadata:
- **`EnvelopeScope`**: Classifies dispatches as `dm`, `multi`, `rig-broadcast`, or `topology` (`packages/cli/src/commands/send.ts:43-48` []).
- **`stampISO`**: ISO-8601 timestamp stamped once at transport send-time, rendered via `renderShortStamp` into a compact `MM-DD HH:MMZ` format (`packages/cli/src/commands/send.ts:49-69` []).
- **`genUuid`**: The sender's occupant generation UUID, appended as a short suffix (`· gen <first8>`) on the `Sent:` header line to distinguish between successive agent tenures in the same seat (`packages/cli/src/commands/send.ts:49-95` []).

*Sources*: `packages/cli/src/commands/send.ts:35-94` [], `packages/daemon/src/lib/pane-envelope.ts:24-119` []

---

## 3. Natural Language Search and Wake (`rig ask`)

`rig ask` is a multi-modal interrogation tool providing four access levels to past rig transcripts and runtime execution (`packages/cli/src/commands/ask.ts:77-109` []):
1. **Rig-wide Search**: Searches across all transcript history in the specified rig.
2. **Seat-scoped Archaeology (`--seat`)**: Restricts the search to a single seat across all occupant generations (`packages/cli/src/commands/ask.ts:83-84` []).
3. **Session Token Search (`--session`)**: Directly inspects a specific session JSONL file by its resume token (`packages/cli/src/commands/ask.ts:84` []).
4. **Headless Wake (`--wake`)**: Executes a cold runtime session (`claude` or `codex`) via `AskService` and `WakeResolveService` to query transient state before returning to cold storage (`packages/cli/src/commands/ask.ts:85-87` [], `packages/daemon/src/domain/wake-resolve-service.ts` []).

```mermaid
graph TD
    sub53_nls2[""Natural Language Space: rig ask --wake""] --> sub53_ces5[""askCommand packages/cli/src/commands/ask.ts:77-109""]
    sub53_ces5 --> sub53_ces6[""/api/wake-resolve packages/daemon/src/routes/wake-resolve.ts""]
    sub53_ces6 --> sub53_ces7[""WakeResolveService packages/daemon/src/domain/wake-resolve-service.ts""]
    sub53_ces7 --> sub53_ces8[""WakeRunner packages/cli/src/ask-wake.ts""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for `--wake` session resolution and execution.*

*Sources*: `packages/cli/src/commands/ask.ts:77-157` [], `packages/daemon/src/domain/wake-resolve-service.ts` []

---

## 4. Chatroom Repository, Routes and MCP Tools

Persistent messaging and collaborative chat channels are backed by SQLite schema migrations (`packages/daemon/src/db/migrations/016_chat_messages.ts`) and managed via the `ChatRepository` class (`packages/daemon/src/domain/chat-repository.ts`).

### Daemon Routes and MCP Integration
Chat endpoints under `packages/daemon/src/routes/chat.ts` provide room creation, message insertion, and polling/streaming mechanisms (`packages/daemon/src/routes/chat.ts:27-142` []). Additionally, the Model Context Protocol (MCP) server package exposes these capabilities as native tools for connected LLM clients (`packages/cli/src/mcp-server.ts:52-80` []):
- **`rig_send`**: Point-to-point agent messaging.
- **`rig_chatroom_send`**: Posts messages to a chat room (`packages/cli/src/commands/chatroom.ts:54-89` []).
- **`rig_chatroom_watch`**: Subscribes or polls chat room updates via Server-Sent Events (SSE).

*Sources*: `packages/cli/src/mcp-server.ts:52-80` [], `packages/daemon/src/domain/chat-repository.ts` [], `packages/daemon/src/routes/chat.ts:27-175` []

---

# Page: Gateway and Slack Integration

# Gateway and Slack Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/slack-app-setup.md](docs/reference/slack-app-setup.md)
- [packages/cli/src/commands/gateway.ts](packages/cli/src/commands/gateway.ts)
- [packages/cli/src/commands/slack.ts](packages/cli/src/commands/slack.ts)
- [packages/cli/test/gateway-human-lifecycle-verb.test.ts](packages/cli/test/gateway-human-lifecycle-verb.test.ts)
- [packages/cli/test/gateway-human-registry-verb.test.ts](packages/cli/test/gateway-human-registry-verb.test.ts)
- [packages/cli/test/slack-cutover-cli.test.ts](packages/cli/test/slack-cutover-cli.test.ts)
- [packages/cli/test/slack-delivery-lines.test.ts](packages/cli/test/slack-delivery-lines.test.ts)
- [packages/daemon/assets/plugins/openrig-core/skills/messaging-the-human/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/messaging-the-human/SKILL.md)
- [packages/daemon/specs/agents/shared/skills/core/messaging-the-human/SKILL.md](packages/daemon/specs/agents/shared/skills/core/messaging-the-human/SKILL.md)
- [packages/daemon/src/db/migrations/097_thread_part_map.ts](packages/daemon/src/db/migrations/097_thread_part_map.ts)
- [packages/daemon/src/domain/gateway/connections-projection.ts](packages/daemon/src/domain/gateway/connections-projection.ts)
- [packages/daemon/src/domain/gateway/external-admission.ts](packages/daemon/src/domain/gateway/external-admission.ts)
- [packages/daemon/src/domain/gateway/gateway-subsystem.ts](packages/daemon/src/domain/gateway/gateway-subsystem.ts)
- [packages/daemon/src/domain/gateway/human-registry.ts](packages/daemon/src/domain/gateway/human-registry.ts)
- [packages/daemon/src/domain/gateway/slack/inbound.ts](packages/daemon/src/domain/gateway/slack/inbound.ts)
- [packages/daemon/src/domain/gateway/slack/message.ts](packages/daemon/src/domain/gateway/slack/message.ts)
- [packages/daemon/src/domain/gateway/slack/outbound-driver.ts](packages/daemon/src/domain/gateway/slack/outbound-driver.ts)
- [packages/daemon/src/domain/gateway/slack/queue-access.ts](packages/daemon/src/domain/gateway/slack/queue-access.ts)
- [packages/daemon/src/domain/gateway/slack/slack-api.ts](packages/daemon/src/domain/gateway/slack/slack-api.ts)
- [packages/daemon/src/domain/gateway/slack/slack-delivery.ts](packages/daemon/src/domain/gateway/slack/slack-delivery.ts)
- [packages/daemon/src/domain/gateway/slack/slack-subsystem.ts](packages/daemon/src/domain/gateway/slack/slack-subsystem.ts)
- [packages/daemon/src/domain/gateway/slack/socket-inbound.ts](packages/daemon/src/domain/gateway/slack/socket-inbound.ts)
- [packages/daemon/src/domain/gateway/slack/state-store.ts](packages/daemon/src/domain/gateway/slack/state-store.ts)
- [packages/daemon/src/domain/gateway/slack/thread-routing.ts](packages/daemon/src/domain/gateway/slack/thread-routing.ts)
- [packages/daemon/src/domain/gateway/slack/thread-seat-map.ts](packages/daemon/src/domain/gateway/slack/thread-seat-map.ts)
- [packages/daemon/src/domain/human-questions.ts](packages/daemon/src/domain/human-questions.ts)
- [packages/daemon/src/gateway-human-registry-surface.ts](packages/daemon/src/gateway-human-registry-surface.ts)
- [packages/daemon/src/routes/gateway.ts](packages/daemon/src/routes/gateway.ts)
- [packages/daemon/test/complete-human-notifications.test.ts](packages/daemon/test/complete-human-notifications.test.ts)
- [packages/daemon/test/external-admission.test.ts](packages/daemon/test/external-admission.test.ts)
- [packages/daemon/test/gateway-channel-lifecycle.test.ts](packages/daemon/test/gateway-channel-lifecycle.test.ts)
- [packages/daemon/test/gateway-human-handle.test.ts](packages/daemon/test/gateway-human-handle.test.ts)
- [packages/daemon/test/gateway-human-lifecycle.test.ts](packages/daemon/test/gateway-human-lifecycle.test.ts)
- [packages/daemon/test/gateway-human-registry.test.ts](packages/daemon/test/gateway-human-registry.test.ts)
- [packages/daemon/test/owner-notification-routing.test.ts](packages/daemon/test/owner-notification-routing.test.ts)
- [packages/daemon/test/slack-api.test.ts](packages/daemon/test/slack-api.test.ts)
- [packages/daemon/test/slack-attribution.test.ts](packages/daemon/test/slack-attribution.test.ts)
- [packages/daemon/test/slack-durability.test.ts](packages/daemon/test/slack-durability.test.ts)
- [packages/daemon/test/slack-echo-registration.test.ts](packages/daemon/test/slack-echo-registration.test.ts)
- [packages/daemon/test/slack-file-download.test.ts](packages/daemon/test/slack-file-download.test.ts)
- [packages/daemon/test/slack-images.test.ts](packages/daemon/test/slack-images.test.ts)
- [packages/daemon/test/slack-long-human-ask.test.ts](packages/daemon/test/slack-long-human-ask.test.ts)
- [packages/daemon/test/slack-mention-injection.test.ts](packages/daemon/test/slack-mention-injection.test.ts)
- [packages/daemon/test/slack-message.test.ts](packages/daemon/test/slack-message.test.ts)
- [packages/daemon/test/slack-post-rate-limit.test.ts](packages/daemon/test/slack-post-rate-limit.test.ts)
- [packages/daemon/test/slack-reactions.test.ts](packages/daemon/test/slack-reactions.test.ts)
- [packages/daemon/test/slack-reply-to-thread.test.ts](packages/daemon/test/slack-reply-to-thread.test.ts)
- [packages/daemon/test/slack-request-shape.test.ts](packages/daemon/test/slack-request-shape.test.ts)
- [packages/daemon/test/slack-restart-rate-limit.test.ts](packages/daemon/test/slack-restart-rate-limit.test.ts)
- [packages/daemon/test/slack-socket-liveness.test.ts](packages/daemon/test/slack-socket-liveness.test.ts)
- [packages/daemon/test/slack-socket-stop-completion.test.ts](packages/daemon/test/slack-socket-stop-completion.test.ts)
- [packages/daemon/test/slack-stale-notification.test.ts](packages/daemon/test/slack-stale-notification.test.ts)
- [packages/daemon/test/slack-status-backlog.test.ts](packages/daemon/test/slack-status-backlog.test.ts)
- [packages/daemon/test/slack-structured-questions.test.ts](packages/daemon/test/slack-structured-questions.test.ts)
- [packages/daemon/test/slack-sweep-selection.test.ts](packages/daemon/test/slack-sweep-selection.test.ts)
- [packages/daemon/test/slack-thread-routing.test.ts](packages/daemon/test/slack-thread-routing.test.ts)
- [packages/tui/src/connections/connections-model.ts](packages/tui/src/connections/connections-model.ts)
- [packages/tui/test/connections-inbound-value.test.ts](packages/tui/test/connections-inbound-value.test.ts)
- [skills/_canonical/core/messaging-the-human/SKILL.md](skills/_canonical/core/messaging-the-human/SKILL.md)

</details>



## Purpose and Scope
The Gateway and Slack Integration subsystem provides the control plane bridge between internal agent sessions (seats/pods) and external human operators via Slack. It manages human identity registries, destination routing, external admission control, durable outbound delivery queues, Socket Mode inbound event handling, and thread-to-seat mapping.

Sources: `packages/daemon/src/domain/gateway/slack/slack-subsystem.ts:1-35()`, `packages/daemon/src/domain/gateway/human-registry.ts:1-20()`

---

## 1. Human Registry and Fragment Contracts
The human registry separates authored truth from generated system projections. Each registered human is defined by an individual YAML fragment file stored under `<home>/gateway/humans/<entityId>.yaml`. The daemon projects these fragments into a consolidated, version-pinned file (`humans.generated.yaml`) which carries a checksum drift guard and an explicit "Do Not Edit" warning header.

Validation runs symmetrically at add-time and load-time via `validateHumanFragment()` in `packages/daemon/src/domain/gateway/human-registry.ts`. Bindings specify connector kinds (such as `slack`), vault pointers via `secretsRef`, routing roles (`primary` or `secondary`), and platform-native IDs (`handle`).

```mermaid
graph TD
  A["HumanYAMLFragment"] --> B["validateHumanFragment"]
  B --> C["projectHumans"]
  C --> D["GeneratedProjection"]
  D --> E["loadHumanRegistry"]
  E --> F["DaemonRuntime"]

  subImage1["Natural Language to Code Entity Map"]
  style subImage1 fill:none,stroke:none
```
*Diagram: Natural Language Space to Code Entity Space for Human Registry*

Sources: `packages/daemon/src/domain/gateway/human-registry.ts:1-124()`, `packages/daemon/test/gateway-human-registry.test.ts:37-97()`

---

## 2. Destination Resolution and External Admission
Queue items addressed to external destinations utilize the gateway destination resolver to map message recipients to their corresponding connector bindings. Addresses adhere to the `<entityId>@external` format convention.

External admission policies inspect inbound payloads to verify sender authenticity against the human registry using `makeInboundSenderResolver()`. Unregistered senders or attempts to forge platform handles without verified connector bindings are refused before entering the agent coordination loop.

```mermaid
graph TD
  A["DestinationSessionString"] --> B["resolveDestination"]
  B --> C["HumanRegistryLookup"]
  C --> D["ConnectorBindingMatch"]
  D --> E["SlackOutboundDriver"]

  subImage2["Natural Language to Code Entity Map"]
  style subImage2 fill:none,stroke:none
```
*Diagram: Natural Language Space to Code Entity Space for Destination Routing*

Sources: `packages/daemon/src/domain/gateway/slack/slack-subsystem.ts:25-45()`, `packages/daemon/src/domain/gateway/slack/inbound-admission.ts:1-40()`

---

## 3. Gateway Subsystem Wiring and Delivery Pipeline
The Slack gateway wire (`SlackWireOpts` and `buildSlackGatewayWire`) composes the in-process dispatcher, durable buffer, outbound queue-poll driver (`SlackOutboundDriver`), and Socket Mode inbound service into a unified subsystem initialized during daemon bootstrap (`packages/daemon/src/domain/gateway/slack/slack-subsystem.ts`).

Outbound execution passes through `subsystemSlackDeliver` in `packages/daemon/src/domain/gateway/slack/slack-delivery.ts`. Delivery features idempotent redelivery keyed by `decisionId` via `SeenStore`, explicit state tracking (`attempted` and `delivered`), and Block Kit payload rendering with secret redaction and structural text escaping via `packages/daemon/src/domain/gateway/slack/message.ts`.

Sources: `packages/daemon/src/domain/gateway/slack/slack-subsystem.ts:54-115()`, `packages/daemon/src/domain/gateway/slack/slack-delivery.ts:1-62()`, `packages/daemon/src/domain/gateway/slack/message.ts:1-55()`

---

## 4. Inbound Service, Socket Mode, and File Handling
Inbound communication is driven by Socket Mode via `startSocketInbound` in `packages/daemon/src/domain/gateway/slack/socket-inbound.ts`. Incoming events are routed through `InboundRouter` to map conversations back to active work items or seats.

When files are attached to human replies, `makeInboundFilePort` handles authenticated downloads from Slack (`url_private`) using bearer tokens, enforcing bounded file sizes (`LOCAL_ATTACHMENT_MAX_BYTES`) and sanitizing local storage paths to write workspace-local media files without leaking secrets or external URLs into queue rows (`packages/daemon/src/domain/gateway/slack/slack-api.ts`).

Sources: `packages/daemon/src/domain/gateway/slack/slack-subsystem.ts:117-143()`, `packages/daemon/src/domain/gateway/slack/slack-api.ts:146-163()`, `packages/daemon/src/domain/gateway/slack/socket-inbound.ts:1-35()`

---

## 5. Threading and Seat Mapping
To preserve conversational context between human operators and specific agent seats, the gateway maintains a thread-to-seat association index using `ThreadSeatMap` and thread route resolvers (`packages/daemon/src/domain/gateway/slack/thread-seat-map.ts`). 

When an outbound notification roots a new conversation, its message timestamp (`thread_ts`) is recorded. Subsequent replies in that Slack thread are mapped back to the originating session, ensuring that follow-ups route directly to the responsible seat without spawning disconnected root messages.

Sources: `packages/daemon/src/domain/gateway/slack/slack-subsystem.ts:28-30()`, `packages/daemon/src/domain/gateway/slack/thread-routing.ts:1-40()`, `packages/daemon/src/domain/gateway/slack/thread-seat-map.ts:1-50()`

---

# Page: Cross-Host Operation

# Cross-Host Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/broadcast.ts](packages/cli/src/commands/broadcast.ts)
- [packages/cli/src/commands/down.ts](packages/cli/src/commands/down.ts)
- [packages/cli/src/commands/send.ts](packages/cli/src/commands/send.ts)
- [packages/cli/src/commands/whoami.ts](packages/cli/src/commands/whoami.ts)
- [packages/cli/src/cross-host-types.ts](packages/cli/src/cross-host-types.ts)
- [packages/cli/src/lib/hosts/fanout-contract.ts](packages/cli/src/lib/hosts/fanout-contract.ts)
- [packages/cli/src/remote-host-ops.ts](packages/cli/src/remote-host-ops.ts)
- [packages/cli/src/sender-identity.ts](packages/cli/src/sender-identity.ts)
- [packages/cli/test/broadcast.test.ts](packages/cli/test/broadcast.test.ts)
- [packages/cli/test/client-headers.test.ts](packages/cli/test/client-headers.test.ts)
- [packages/cli/test/cross-host-commands.test.ts](packages/cli/test/cross-host-commands.test.ts)
- [packages/cli/test/cross-host-http.test.ts](packages/cli/test/cross-host-http.test.ts)
- [packages/cli/test/down-remote-outcome.test.ts](packages/cli/test/down-remote-outcome.test.ts)
- [packages/cli/test/down.test.ts](packages/cli/test/down.test.ts)
- [packages/cli/test/self-host-triple.test.ts](packages/cli/test/self-host-triple.test.ts)
- [packages/cli/test/send-header.test.ts](packages/cli/test/send-header.test.ts)
- [packages/cli/test/send.test.ts](packages/cli/test/send.test.ts)
- [packages/cli/test/whoami.test.ts](packages/cli/test/whoami.test.ts)
- [packages/daemon/specs/agents/shared/skills/core/cross-host-rig-commands/SKILL.md](packages/daemon/specs/agents/shared/skills/core/cross-host-rig-commands/SKILL.md)
- [packages/daemon/src/domain/whoami-service.ts](packages/daemon/src/domain/whoami-service.ts)
- [packages/daemon/src/lib/pane-envelope.ts](packages/daemon/src/lib/pane-envelope.ts)
- [packages/daemon/src/routes/transport.ts](packages/daemon/src/routes/transport.ts)
- [packages/daemon/src/routes/whoami.ts](packages/daemon/src/routes/whoami.ts)
- [packages/daemon/test/pane-envelope.test.ts](packages/daemon/test/pane-envelope.test.ts)
- [packages/daemon/test/self-host-envelope-triple.test.ts](packages/daemon/test/self-host-envelope-triple.test.ts)
- [packages/daemon/test/terminal-auth.test.ts](packages/daemon/test/terminal-auth.test.ts)
- [packages/daemon/test/transport-routes.test.ts](packages/daemon/test/transport-routes.test.ts)
- [packages/daemon/test/whoami-routes.test.ts](packages/daemon/test/whoami-routes.test.ts)
- [packages/daemon/test/whoami-service.test.ts](packages/daemon/test/whoami-service.test.ts)
- [packages/daemon/test/whoami-workspace.test.ts](packages/daemon/test/whoami-workspace.test.ts)
- [skills/_canonical/core/cross-host-rig-commands/SKILL.md](skills/_canonical/core/cross-host-rig-commands/SKILL.md)

</details>



This page details the implementation of cross-host operations in OpenRig, covering the host registry, machine-learned bindings, the single-hop SSH/HTTP cross-host executor, 3-part target sugar resolution, origin identity forwarding, and live-leg validation runbooks.

---

## 1. Host Registry and Machine-Learned Bindings

The host registry manages target machines and VMs available for multi-host coordination. The operator-managed registry is stored in `hosts.yaml` (typically under `~/.openrig/hosts.yaml`), while machine-learned Temporal Of First Use (TOFU) bindings are maintained in a sidecar file (`host-bindings.json`).

The registry parses configurations into `HostRegistry` objects containing `HostEntry` entries, which are discriminated by their `transport` property (`ssh` or `http`) [packages/cli/src/host-registry.ts:62-94]().

```mermaid
title "Host Registry and Binding Resolution Flow"
graph TD
    A["loadHostRegistry"] --> B["validateHostRegistry"]
    B --> C["HostRegistry"]
    C --> D["HostEntry SshHostEntry/HttpHostEntry"]
    E["loadHostBindings"] --> F["HostBindingsFile"]
    F --> G["HostBinding Sidecar"]
    D --> H["resolveHost"]
    G --> H
    H --> I["HostResolution Outcome"]

    subsource1["Sources: packages/cli/src/host-registry.ts:122-159, packages/cli/src/host-bindings.ts:36-81"]
    style subsource1 fill:none,stroke:none
```
Sources: [packages/cli/src/host-registry.ts:122-159](), [packages/cli/src/bindings.ts:36-81]()

Key validation rules enforce that reserved identifiers such as `kernel`, `host`, `local`, and `VIRTUAL_DOMAIN_TOKENS` cannot be registered as host IDs because they clash with human-seat regex families or local namespaces [packages/cli/src/host-registry.ts:104-118]().

The sidecar binding store (`HostBindingsFile`) records observed `selfHostId` values from remote `/healthz` endpoints. Contradictory observations trigger explicit conflict recordings rather than silent overwrites [packages/cli/src/host-bindings.ts:22-34]().

Sources: [packages/cli/src/host-registry.ts:62-159](), [packages/cli/src/host-bindings.ts:22-81]()

---

## 2. Cross-Host Executor and Command Routing

When executing commands across remote machines, the CLI relies on `runCrossHostCommand` in `packages/cli/src/cross-host-executor.ts` [packages/cli/src/cross-host-executor.ts:62-137](). It supports single-hop SSH execution with configurable connection timeouts [packages/cli/src/cross-host-executor.ts:87-88]() and wraps command lines in non-login POSIX shells (`sh -lc`) to properly resolve operator PATH variables [packages/cli/src/cross-host-executor.ts:92-103]().

```mermaid
title "Cross-Host Execution and Result Classification Architecture"
graph TD
    A["runCrossHostCommand"] --> B["Node spawn('ssh')"]
    B --> C["classifyResult"]
    C --> D["CrossHostResult"]
    D --> E["failedStep: none"]
    D --> F["failedStep: ssh-unreachable"]
    D --> G["failedStep: permission-gate"]
    D --> H["failedStep: remote-daemon-unreachable"]
    D --> I["failedStep: remote-command-failed"]
    D --> J["failedStep: remote-command-not-found"]

    subsource2["Sources: packages/cli/src/cross-host-executor.ts:11-20, packages/cli/src/cross-host-executor.ts:62-137"]
    style subsource2 fill:none,stroke:none
```
Sources: [packages/cli/src/cross-host-executor.ts:11-20](), [packages/cli/src/cross-host-executor.ts:62-137]()

The executor maps exit codes and stderr signatures to structured `FailedStep` outcomes via `classifyResult`:
- Exit `0` maps to `"none"` [packages/cli/src/cross-host-executor.ts:151-154]().
- Exit `255` or `-1` matching permission patterns (e.g. `Permission denied`, `Keychain`, `Host key verification`) maps to `"permission-gate"` [packages/cli/src/cross-host-executor.ts:155-165]().
- Daemon-down messages map to `"remote-daemon-unreachable"` [packages/cli/src/cross-host-executor.ts:166-174]().

Sources: [packages/cli/src/cross-host-executor.ts:11-180]()

---

## 3. Target Syntax, Sugar Resolution, and Origin Alignment

Cross-host CLI verbs support 3-part target sugar of the form `agent@rig@host`. The parser `resolveCrossHostTarget` checks if the suffix (`host`) matches a registered host ID in the registry or learned sidecar bindings [packages/cli/src/cross-host-target.ts:58-120]().

If the suffix matches the local daemon's boot-reconciled `selfHostId`, the target routes home by stripping the host suffix [packages/cli/src/cross-host-target.ts:95-104](). Otherwise, the remote host is resolved and the execution payload receives the upstream origin identity via the `OPENRIG_SESSION_NAME` environment variable [packages/cli/src/cross-host-executor.ts:41-49]().

Sources: [packages/cli/src/cross-host-target.ts:33-138](), [packages/cli/src/commands/capture.ts:55-84]()

---

## 4. File Transfer and End-to-End Test Verification

Cross-host topologies require staging shared assets (such as `shared.yaml` topologies) across independent daemon instances. QA test runbooks establish byte-identity collision premises via `sha256sum` verification across hosts (`H_A` and `H_B`) prior to launching rigs [packages/daemon/test/fixtures/self-host-live-legs/RUNBOOK.md:31-77]().

Daemons discover their immutable self-host IDs through health probe endpoints:
```bash
ID_A="$(docker exec H_A bash -lc 'curl -fsS http://127.0.0.1:7433/healthz' | python3 -c "import json,sys; print(json.load(sys.stdin).get('selfHostId',''))")"
```
[packages/daemon/test/fixtures/self-host-live-legs/RUNBOOK.md:89-90]()

Bidirectional host registration via `rig host add` ensures outbound message routing and reply delivery succeed across nodes [packages/daemon/test/fixtures/self-host-live-legs/RUNBOOK.md:95-107]().

Sources: [packages/daemon/test/fixtures/self-host-live-legs/RUNBOOK.md:1-119]()

---

# Page: Workflows, Scopes and Workspace

# Workflows, Slices and Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/as-built/architecture/content-surfaces.md](docs/as-built/architecture/content-surfaces.md)
- [docs/as-built/architecture/coordination-primitive.md](docs/as-built/architecture/coordination-primitive.md)
- [docs/as-built/architecture/living-notes-review.md](docs/as-built/architecture/living-notes-review.md)
- [docs/as-built/architecture/mission-control.md](docs/as-built/architecture/mission-control.md)
- [docs/as-built/architecture/workflow-runtime.md](docs/as-built/architecture/workflow-runtime.md)
- [docs/as-built/architecture/workspace-primitive.md](docs/as-built/architecture/workspace-primitive.md)
- [docs/reference/project-release-profile.yaml](docs/reference/project-release-profile.yaml)
- [packages/cli/src/commands/workflow-follow.ts](packages/cli/src/commands/workflow-follow.ts)
- [packages/cli/src/commands/workflow-render.ts](packages/cli/src/commands/workflow-render.ts)
- [packages/cli/src/commands/workflow.ts](packages/cli/src/commands/workflow.ts)
- [packages/cli/test/workflow-follow-connect-deadline.test.ts](packages/cli/test/workflow-follow-connect-deadline.test.ts)
- [packages/cli/test/workflow-follow.test.ts](packages/cli/test/workflow-follow.test.ts)
- [packages/cli/test/workflow-render.test.ts](packages/cli/test/workflow-render.test.ts)
- [packages/cli/test/workflow.test.ts](packages/cli/test/workflow.test.ts)
- [packages/daemon/src/domain/workflow-exception-readiness.ts](packages/daemon/src/domain/workflow-exception-readiness.ts)
- [packages/daemon/src/domain/workflow-exception-router.ts](packages/daemon/src/domain/workflow-exception-router.ts)
- [packages/daemon/src/domain/workflow-projector.ts](packages/daemon/src/domain/workflow-projector.ts)
- [packages/daemon/src/domain/workflow-reconciliation.ts](packages/daemon/src/domain/workflow-reconciliation.ts)
- [packages/daemon/src/domain/workflow-runtime.ts](packages/daemon/src/domain/workflow-runtime.ts)
- [packages/daemon/src/domain/workflow-step-trail-log.ts](packages/daemon/src/domain/workflow-step-trail-log.ts)
- [packages/daemon/src/project-lifecycle-surface.ts](packages/daemon/src/project-lifecycle-surface.ts)
- [packages/daemon/src/routes/workflow.ts](packages/daemon/src/routes/workflow.ts)
- [packages/daemon/test/workflow-dependency-reentry.test.ts](packages/daemon/test/workflow-dependency-reentry.test.ts)
- [packages/daemon/test/workflow-reconciliation.test.ts](packages/daemon/test/workflow-reconciliation.test.ts)
- [packages/daemon/test/workflow-step-trail-log.test.ts](packages/daemon/test/workflow-step-trail-log.test.ts)

</details>



This section governs the execution graphs, state projections, and workspace primitives that power multi-agent missions in OpenRig. It bridges high-level project intentions (`project.yaml`, `mission.yaml`, `SPEC.md`) with concrete daemon-managed workflow instances, execution views, and validation runtimes.

This is a parent page. For deep technical details, refer to the following child pages:
- [Workflow Engine and Execution View](#6.1) — Workflow compile/instantiate, runtime, projector, reconciliation, exception routers, spec cache and validator, execution view model.
- [Scopes, Slices and Missions](#6.2) — Scope CLI/fs/audit, scope view projection, slice indexer and detail projector, missions and review composition.
- [Workspace Primitive and Doctor](#6.3) — Workspace scaffolding, project.yaml/mission/slice files, workspace doctor diagnostics, config routes.

---

## Workflow Engine and Execution Architecture

The workflow engine coordinates structured agent tasks through declarative specifications and a strict transactional-scribe contract (`[packages/daemon/src/domain/workflow-projector.ts:1-23]()`). Workflow specifications are compiled, validated via `WorkflowValidator`, and instantiated into managed runs via `WorkflowRuntime` (`[packages/daemon/src/domain/workflow-runtime.ts:5-12]()`). 

To prevent lost handoffs, the workflow projector enforces that closing a current frontier packet (`qitem`) and creating the next step queue item occur inside a single daemon-managed database transaction (`[packages/daemon/src/domain/workflow-projector.ts:6-23]()`). HTTP endpoints backing the CLI are mounted via `workflowRoutes()` (`[packages/daemon/src/routes/workflow.ts:14-30]()`).

### Diagram: Workflow Engine and Transactional Scribe
```mermaid
graph TD
  cli_workflow_cmd["cli_workflow_cmd [packages/cli/src/commands/workflow.ts]"] --> WorkflowRoutes["WorkflowRoutes [packages/daemon/src/routes/workflow.ts]"]
  WorkflowRoutes --> WorkflowRuntime["WorkflowRuntime [packages/daemon/src/domain/workflow-runtime.ts]"]
  WorkflowRuntime --> WorkflowSpecCache["WorkflowSpecCache [packages/daemon/src/domain/workflow-spec-cache.ts]"]
  WorkflowRuntime --> WorkflowProjector["WorkflowProjector [packages/daemon/src/domain/workflow-projector.ts]"]
  WorkflowProjector --> DBTx["db.transaction [packages/daemon/src/domain/workflow-projector.ts]"]
  DBTx --> QueueRepository["QueueRepository [packages/daemon/src/domain/queue-repository.ts]"]
  DBTx --> WorkflowStepTrailLog["WorkflowStepTrailLog [packages/daemon/src/domain/workflow-step-trail-log.ts]"]
```
*Sources: `[packages/cli/src/commands/workflow.ts:1-30]()`, `[packages/daemon/src/routes/workflow.ts:14-30]()`, `[packages/daemon/src/domain/workflow-runtime.ts:5-12]()`, `[packages/daemon/src/domain/workflow-projector.ts:1-23]()`, `[packages/daemon/src/domain/workflow-step-trail-log.ts:1-10]()`*

For complete compilation rules, exception routing, and execution view models, see [Workflow Engine and Execution View](#6.1).

---

## Scopes, Slices and Missions

Scopes, slices, and missions provide the structural hierarchy for project execution. Missions partition work into ordered waves and slices (`[docs/as-built/architecture/living-notes-review.md:14-22]()`). Each slice maintains frontmatter metadata, dependency graphs, and proof contracts (`[docs/as-built/architecture/living-notes-review.md:33-38]()`). Review gathers artifacts, judgment states, and approval audits (`[docs/as-built/architecture/living-notes-review.md:106-115]()`).

### Diagram: Scope Review Composition Pipeline
```mermaid
graph TD
  ReviewGatherer["ReviewGatherer [packages/daemon/src/domain/review/gather.ts]"] --> composeSliceReview["composeSliceReview [packages/daemon/src/domain/review/compose.ts]"]
  composeSliceReview --> readProofArtifacts["readProofArtifacts [packages/daemon/src/domain/review/proof-io.ts]"]
  composeSliceReview --> Judgments["Proof Judgments [packages/daemon/src/domain/proof/judgments.ts]"]
  composeSliceReview --> gatherApproval["gatherApproval [packages/daemon/src/domain/review/gather.ts]"]
```
*Sources: `[docs/as-built/architecture/living-notes-review.md:24-44]()`, `[docs/as-built/architecture/living-notes-review.md:106-115]()`*

For scope auditing, slice indexer details, and review composition, see [Scopes, Slices and Missions](#6.2).

---

## Workspace Primitive and Doctor

Workspaces anchor OpenRig projects to a local file system layout, integrating `project.yaml`, mission manifests, and slice trees (`[docs/as-built/architecture/workspace-primitive.md:19-27]()`). The workspace subsystem supports typed workspace declarations (`WorkspaceSpec`), persistence via migration `038`, and resolver logic (`[docs/as-built/architecture/workspace-primitive.md:58-106]()`). Filesystem path safety and atomic writing are handled via `resolveAllowedPath` and `FileWriteService` (`[docs/as-built/architecture/content-surfaces.md:51-78]()`).

For workspace scaffolding, file schemas, configuration routes, and doctor diagnostics, see [Workspace Primitive and Doctor](#6.3).

---
Sources: `[docs/as-built/architecture/workflow-runtime.md:1-40]()`, `[docs/as-built/architecture/living-notes-review.md:1-35]()`, `[docs/as-built/architecture/workspace-primitive.md:1-50]()`, `[docs/as-built/architecture/content-surfaces.md:1-78]()`

---

# Page: Workflow Engine and Execution View

# Workflow Engine and Execution View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/project-release-profile.yaml](docs/reference/project-release-profile.yaml)
- [packages/cli/src/commands/workflow-follow.ts](packages/cli/src/commands/workflow-follow.ts)
- [packages/cli/src/commands/workflow-render.ts](packages/cli/src/commands/workflow-render.ts)
- [packages/cli/src/commands/workflow.ts](packages/cli/src/commands/workflow.ts)
- [packages/cli/test/workflow-follow-connect-deadline.test.ts](packages/cli/test/workflow-follow-connect-deadline.test.ts)
- [packages/cli/test/workflow-follow.test.ts](packages/cli/test/workflow-follow.test.ts)
- [packages/cli/test/workflow-render.test.ts](packages/cli/test/workflow-render.test.ts)
- [packages/cli/test/workflow.test.ts](packages/cli/test/workflow.test.ts)
- [packages/daemon/src/db/migrations/040_workflow_specs_diagnostic.ts](packages/daemon/src/db/migrations/040_workflow_specs_diagnostic.ts)
- [packages/daemon/src/domain/execution-view.ts](packages/daemon/src/domain/execution-view.ts)
- [packages/daemon/src/domain/spec-library-service.ts](packages/daemon/src/domain/spec-library-service.ts)
- [packages/daemon/src/domain/spec-library-workflow-scanner.ts](packages/daemon/src/domain/spec-library-workflow-scanner.ts)
- [packages/daemon/src/domain/workflow-exception-readiness.ts](packages/daemon/src/domain/workflow-exception-readiness.ts)
- [packages/daemon/src/domain/workflow-exception-router.ts](packages/daemon/src/domain/workflow-exception-router.ts)
- [packages/daemon/src/domain/workflow-projector.ts](packages/daemon/src/domain/workflow-projector.ts)
- [packages/daemon/src/domain/workflow-reconciliation.ts](packages/daemon/src/domain/workflow-reconciliation.ts)
- [packages/daemon/src/domain/workflow-runtime.ts](packages/daemon/src/domain/workflow-runtime.ts)
- [packages/daemon/src/domain/workflow-spec-cache.ts](packages/daemon/src/domain/workflow-spec-cache.ts)
- [packages/daemon/src/domain/workflow-step-trail-log.ts](packages/daemon/src/domain/workflow-step-trail-log.ts)
- [packages/daemon/src/project-lifecycle-surface.ts](packages/daemon/src/project-lifecycle-surface.ts)
- [packages/daemon/src/routes/spec-library.ts](packages/daemon/src/routes/spec-library.ts)
- [packages/daemon/src/routes/workflow.ts](packages/daemon/src/routes/workflow.ts)
- [packages/daemon/test/active-lens-store.test.ts](packages/daemon/test/active-lens-store.test.ts)
- [packages/daemon/test/execution-view.test.ts](packages/daemon/test/execution-view.test.ts)
- [packages/daemon/test/review-routes.test.ts](packages/daemon/test/review-routes.test.ts)
- [packages/daemon/test/slices-bound-to-workflow.test.ts](packages/daemon/test/slices-bound-to-workflow.test.ts)
- [packages/daemon/test/spec-library-routes.test.ts](packages/daemon/test/spec-library-routes.test.ts)
- [packages/daemon/test/spec-library-service.test.ts](packages/daemon/test/spec-library-service.test.ts)
- [packages/daemon/test/spec-library-workflow-folder-route.test.ts](packages/daemon/test/spec-library-workflow-folder-route.test.ts)
- [packages/daemon/test/spec-library-workflow-routes.test.ts](packages/daemon/test/spec-library-workflow-routes.test.ts)
- [packages/daemon/test/spec-library-workflow-scanner.test.ts](packages/daemon/test/spec-library-workflow-scanner.test.ts)
- [packages/daemon/test/workflow-dependency-reentry.test.ts](packages/daemon/test/workflow-dependency-reentry.test.ts)
- [packages/daemon/test/workflow-reconciliation.test.ts](packages/daemon/test/workflow-reconciliation.test.ts)
- [packages/daemon/test/workflow-routes.test.ts](packages/daemon/test/workflow-routes.test.ts)
- [packages/daemon/test/workflow-spec-cache.test.ts](packages/daemon/test/workflow-spec-cache.test.ts)
- [packages/daemon/test/workflow-spec-folder-scanner.test.ts](packages/daemon/test/workflow-spec-folder-scanner.test.ts)
- [packages/daemon/test/workflow-spec-retention.test.ts](packages/daemon/test/workflow-spec-retention.test.ts)
- [packages/daemon/test/workflow-specs-diagnostic-migration.test.ts](packages/daemon/test/workflow-specs-diagnostic-migration.test.ts)
- [packages/daemon/test/workflow-step-trail-log.test.ts](packages/daemon/test/workflow-step-trail-log.test.ts)
- [packages/tui/README.md](packages/tui/README.md)
- [packages/tui/src/execution/execution-model.ts](packages/tui/src/execution/execution-model.ts)
- [packages/tui/src/scopes/scopes-model.ts](packages/tui/src/scopes/scopes-model.ts)
- [packages/tui/test/empty-line-verbs.test.ts](packages/tui/test/empty-line-verbs.test.ts)
- [packages/tui/test/execution-view.test.ts](packages/tui/test/execution-view.test.ts)
- [packages/tui/test/scopes-view.test.ts](packages/tui/test/scopes-view.test.ts)
- [packages/ui/src/hooks/useSpecLibrary.ts](packages/ui/src/hooks/useSpecLibrary.ts)

</details>



The Workflow Engine and Execution View subsystem implements governed, graph-driven multi-agent workflows within OpenRig. It bridges declarative markdown/YAML specifications with SQLite-backed transactional step projection, dynamic graph reconciliation, exception routing, and real-time execution monitoring across daemon, CLI, and TUI components.

---

## 1. Spec Management: Caching, Parsing, and Validation

Workflow specifications are human-authored markdown or YAML files residing on the workspace surface. The daemon maintains a read-through cache in SQLite (`workflow_specs`) through `WorkflowSpecCache` [packages/daemon/src/domain/workflow-spec-cache.ts:1-12]() to provide fast lookup while ensuring that valid operator edits on disk win at the next read.

The parsing layer uses strict closed keysets (`WORKFLOW_TOP_LEVEL_KEYS`, `WORKFLOW_STEP_KEYS`, `WORKFLOW_ROLE_KEYS`) defined in `packages/daemon/src/domain/workflow-spec-cache.ts:74-128` [packages/daemon/src/domain/workflow-spec-cache.ts:74-128](). Any unknown keys are rejected loudly via `WorkflowSpecError` with code `spec_unknown_key` rather than being silently dropped [packages/daemon/src/domain/workflow-spec-cache.ts:140-148](). 

The `WorkflowValidator` verifies structural integrity, role declarations, and target bindings before instantiation [packages/daemon/src/domain/workflow-validator.ts:51]().

### Spec Processing Architecture

```mermaid
graph TD
    A["Workspace YAML/Markdown"] --> B["WorkflowSpecCache (packages/daemon/src/domain/workflow-spec-cache.ts:1)"]
    B --> C["parseWorkflowSpec (packages/daemon/src/domain/workflow-spec-cache.ts:168)"]
    C --> D["rejectUnknownKeys (packages/daemon/src/domain/workflow-spec-cache.ts:136)"]
    D --> E["WorkflowValidator (packages/daemon/src/domain/workflow-validator.ts:51)"]
    E --> F["SQLite workflow_specs table"]
```
*Sources: `packages/daemon/src/domain/workflow-spec-cache.ts:1-189`(), `packages/daemon/src/domain/workflow-validator.ts:1-55`()*

Sources:
- `packages/daemon/src/domain/workflow-spec-cache.ts:1-189`()
- `packages/daemon/src/domain/workflow-validator.ts:1-55`()

---

## 2. Workflow Runtime and Transactional Scribe

The `WorkflowRuntime` facade coordinates the spec cache, validator, instance store, projector, and step trail log into four core operations: `validate`, `instantiate`, `project`, and `continue` [packages/daemon/src/domain/workflow-runtime.ts:5-13](). It is defined in `packages/daemon/src/domain/workflow-runtime.ts:147`().

### The Transactional-Scribe Contract
The `WorkflowProjector` enforces a load-bearing transactional contract: every code path closing a frontier `qitem` and creating the next step's `qitem` must execute inside the *same* daemon-managed SQLite transaction (`db.transaction`) [packages/daemon/src/domain/workflow-projector.ts:2-22](). This design makes lost handoffs impossible by design.

The composition steps inside a single projector transaction include:
1. Verifying that the spec, instance, and current packet are consistent [packages/daemon/src/domain/workflow-projector.ts:14]().
2. Resolving the next step from the specification [packages/daemon/src/domain/workflow-projector.ts:15]().
3. Updating `queue_items` to close the current packet (handoff, waiting, done, or failed) [packages/daemon/src/domain/workflow-projector.ts:15]().
4. Creating the next-step queue item via `QueueRepository.createWithinTransaction` [packages/daemon/src/domain/workflow-projector.ts:16]().
5. Appending a `workflow_step_trails` entry containing prior and next IDs [packages/daemon/src/domain/workflow-projector.ts:17]().
6. Updating workflow instance frontier state and status [packages/daemon/src/domain/workflow-projector.ts:18]().
7. Persisting `workflow.*` events on the event bus [packages/daemon/src/domain/workflow-projector.ts:19]().

### Projector Execution Flow

```mermaid
graph TD
    A["Client Project Request"] --> B["WorkflowRuntime.project (packages/daemon/src/domain/workflow-runtime.ts:5)"]
    B --> C["WorkflowProjector (packages/daemon/src/domain/workflow-projector.ts:32)"]
    C --> D["db.transaction (packages/daemon/src/domain/workflow-projector.ts:12)"]
    D --> E["Close Current Qitem (packages/daemon/src/domain/workflow-projector.ts:15)"]
    D --> F["Create Next Qitem (packages/daemon/src/domain/workflow-projector.ts:16)"]
    D --> G["Append workflow_step_trails (packages/daemon/src/domain/workflow-projector.ts:17)"]
    D --> H["Update workflow_instances Frontier (packages/daemon/src/domain/workflow-projector.ts:18)"]
    H --> I["Commit & Event Fanout (packages/daemon/src/domain/workflow-projector.ts:22)"]
```
*Sources: `packages/daemon/src/domain/workflow-runtime.ts:1-166`(), `packages/daemon/src/domain/workflow-projector.ts:1-50`()*

Sources:
- `packages/daemon/src/domain/workflow-runtime.ts:1-166`()
- `packages/daemon/src/domain/workflow-projector.ts:1-50`()

---

## 3. Reconciliation and Exception Routing

Workflows must adapt to dynamic project changes and runtime anomalies. The reconciliation module (`workflow-reconciliation.ts`) inspects and recovers execution graphs (`inspectGraph`, `recoverGraphOperation`, `reviseGraph`) [packages/daemon/src/domain/workflow-reconciliation.ts:3]().

When exceptions or gate trips occur, the `WorkflowExceptionRouter` (`workflow-exception-router.ts`) and exception readiness inspector (`workflow-exception-readiness.ts`) evaluate routing rules, candidate roles, and fallback destinations [packages/daemon/src/domain/workflow-runtime.ts:2-28]().

```mermaid
graph TD
    A["Runtime Exception / Gate Trip"] --> B["workflowExceptionTags (packages/daemon/src/domain/workflow-exception.ts:28)"]
    B --> C["WorkflowExceptionRouter (packages/daemon/src/domain/workflow-exception-router.ts:1)"]
    C --> D["inspectExceptionReadiness (packages/daemon/src/domain/workflow-exception-readiness.ts:2)"]
    D --> E["Resolve Target Seat / Human Destination (packages/daemon/src/domain/workflow-human-destination.ts:1)"]
    E --> F["Reconcile Graph / Route Redrive (packages/daemon/src/domain/workflow-reconciliation.ts:3)"]
```
*Sources: `packages/daemon/src/domain/workflow-runtime.ts:1-70`(), `packages/daemon/src/domain/workflow-reconciliation.ts:1-15`(), `packages/daemon/src/domain/workflow-exception-router.ts:1-20`()*

Sources:
- `packages/daemon/src/domain/workflow-runtime.ts:1-70`()
- `packages/daemon/src/domain/workflow-reconciliation.ts:1-15`()
- `packages/daemon/src/domain/workflow-exception-router.ts:1-20`()
- `packages/daemon/src/domain/workflow-exception-readiness.ts:1-10`()

---

## 4. Execution View Model and Presentation

The execution view subsystem (`packages/daemon/src/domain/execution-view.ts`) aggregates workflow states, queue items, slice frontmatter, git context, and daemon build stamps into a single derived JSON document answering the six execution questions: who-where, sequencing, care-dial, done-ness-by-rung, park honesty, and parallelism health [packages/daemon/src/domain/execution-view.ts:6-8]().

### Execution View Core Laws
1. **Derived, Never Authored**: No field is copied from a human-written label of state. All volatile facts are computed at read time from underlying sources [packages/daemon/src/domain/execution-view.ts:11-13]().
2. **Indeterminate Floor**: Unreachable or unconfigured sources explicitly render `"INDETERMINATE"` accompanied by a named basis rather than guesswork [packages/daemon/src/domain/execution-view.ts:14-15]().
3. **The Ladder is the Schema**: Progress and completion are measured across five explicit rungs: `locked`, `built`, `reviewed`, `folded`, and `adopted` [packages/daemon/src/domain/execution-view.ts:16-17]().
4. **Projection, Not Authority**: Every presentation cell links back to the underlying row, artifact, or command [packages/daemon/src/domain/execution-view.ts:18-19]().

The TUI presentation layer (`packages/tui/src/execution/execution-model.ts`) consumes these derived projections to render a readable mission narrative, scrollable waves, and drillable actionable rows [packages/tui/src/execution/execution-model.ts:3-16]().

```mermaid
graph TD
    A["Database / Queue / Git / Slices"] --> B["ExecutionView (packages/daemon/src/domain/execution-view.ts:6)"]
    B --> C["Read-time Aggregation (6 Execution Questions)"]
    C --> D["TUI Execution Model (packages/tui/src/execution/execution-model.ts:3)"]
    D --> E["Rendered Mission View & Actionable Rows"]
```
*Sources: `packages/daemon/src/domain/execution-view.ts:1-60`(), `packages/tui/src/execution/execution-model.ts:1-38`()*

Sources:
- `packages/daemon/src/domain/execution-view.ts:1-60`()
- `packages/tui/src/execution/execution-model.ts:1-38`()

---

# Page: Scopes, Slices and Missions

# Scopes, Slices and Missions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/v0.5.14.md](docs/releases/v0.5.14.md)
- [packages/cli/src/commands/scope.ts](packages/cli/src/commands/scope.ts)
- [packages/cli/src/lib/scope-templates/capability-delta.md](packages/cli/src/lib/scope-templates/capability-delta.md)
- [packages/cli/src/lib/scope-templates/notes.md](packages/cli/src/lib/scope-templates/notes.md)
- [packages/cli/src/lib/scope/capability-delta.ts](packages/cli/src/lib/scope/capability-delta.ts)
- [packages/cli/src/lib/scope/dot-id.ts](packages/cli/src/lib/scope/dot-id.ts)
- [packages/cli/src/lib/scope/scaffold-placeholder.ts](packages/cli/src/lib/scope/scaffold-placeholder.ts)
- [packages/cli/src/lib/scope/scope-audit.ts](packages/cli/src/lib/scope/scope-audit.ts)
- [packages/cli/src/lib/scope/scope-fs.ts](packages/cli/src/lib/scope/scope-fs.ts)
- [packages/cli/src/lib/scope/templates.ts](packages/cli/src/lib/scope/templates.ts)
- [packages/cli/test/scope-approve-workspace.test.ts](packages/cli/test/scope-approve-workspace.test.ts)
- [packages/cli/test/scope-audit.test.ts](packages/cli/test/scope-audit.test.ts)
- [packages/cli/test/scope-commands.test.ts](packages/cli/test/scope-commands.test.ts)
- [packages/cli/test/scope-convention-scaffold.test.ts](packages/cli/test/scope-convention-scaffold.test.ts)
- [packages/cli/test/scope-dot-id.test.ts](packages/cli/test/scope-dot-id.test.ts)
- [packages/cli/test/scope-fs.test.ts](packages/cli/test/scope-fs.test.ts)
- [packages/daemon/src/db/migrations/083_review_read_indexes.ts](packages/daemon/src/db/migrations/083_review_read_indexes.ts)
- [packages/daemon/src/db/migrations/084_inventory_event_indexes.ts](packages/daemon/src/db/migrations/084_inventory_event_indexes.ts)
- [packages/daemon/src/domain/project-lifecycle-compiler.ts](packages/daemon/src/domain/project-lifecycle-compiler.ts)
- [packages/daemon/src/domain/proof/judgments.ts](packages/daemon/src/domain/proof/judgments.ts)
- [packages/daemon/src/domain/review/compose.ts](packages/daemon/src/domain/review/compose.ts)
- [packages/daemon/src/domain/review/gather.ts](packages/daemon/src/domain/review/gather.ts)
- [packages/daemon/src/domain/scope/plan-lock-artifacts.ts](packages/daemon/src/domain/scope/plan-lock-artifacts.ts)
- [packages/daemon/src/domain/scope/scaffold-placeholder.ts](packages/daemon/src/domain/scope/scaffold-placeholder.ts)
- [packages/daemon/src/domain/scope/scope-approve.ts](packages/daemon/src/domain/scope/scope-approve.ts)
- [packages/daemon/src/domain/scope/scope-audit.ts](packages/daemon/src/domain/scope/scope-audit.ts)
- [packages/daemon/src/domain/scope/scope-view-projection.ts](packages/daemon/src/domain/scope/scope-view-projection.ts)
- [packages/daemon/src/domain/slices/qitem-membership.ts](packages/daemon/src/domain/slices/qitem-membership.ts)
- [packages/daemon/src/domain/slices/slice-detail-projector.ts](packages/daemon/src/domain/slices/slice-detail-projector.ts)
- [packages/daemon/src/domain/slices/slice-indexer.ts](packages/daemon/src/domain/slices/slice-indexer.ts)
- [packages/daemon/src/domain/workspace/project-read.ts](packages/daemon/src/domain/workspace/project-read.ts)
- [packages/daemon/src/routes/proof.ts](packages/daemon/src/routes/proof.ts)
- [packages/daemon/src/routes/scope-approve.ts](packages/daemon/src/routes/scope-approve.ts)
- [packages/daemon/src/routes/scope-audit.ts](packages/daemon/src/routes/scope-audit.ts)
- [packages/daemon/src/routes/scopes.ts](packages/daemon/src/routes/scopes.ts)
- [packages/daemon/src/routes/slices.ts](packages/daemon/src/routes/slices.ts)
- [packages/daemon/test/acknowledged-continuity.test.ts](packages/daemon/test/acknowledged-continuity.test.ts)
- [packages/daemon/test/contract-source-selection.test.ts](packages/daemon/test/contract-source-selection.test.ts)
- [packages/daemon/test/inventory-event-indexes.test.ts](packages/daemon/test/inventory-event-indexes.test.ts)
- [packages/daemon/test/mission-status-sidecar.test.ts](packages/daemon/test/mission-status-sidecar.test.ts)
- [packages/daemon/test/progress-review-done-coherence.test.ts](packages/daemon/test/progress-review-done-coherence.test.ts)
- [packages/daemon/test/project-lifecycle-compiler.test.ts](packages/daemon/test/project-lifecycle-compiler.test.ts)
- [packages/daemon/test/project-navigation.test.ts](packages/daemon/test/project-navigation.test.ts)
- [packages/daemon/test/proof-judgments.test.ts](packages/daemon/test/proof-judgments.test.ts)
- [packages/daemon/test/qitem-membership.test.ts](packages/daemon/test/qitem-membership.test.ts)
- [packages/daemon/test/review-composer.test.ts](packages/daemon/test/review-composer.test.ts)
- [packages/daemon/test/review-read-indexes.test.ts](packages/daemon/test/review-read-indexes.test.ts)
- [packages/daemon/test/scaffold-cross-reader.test.ts](packages/daemon/test/scaffold-cross-reader.test.ts)
- [packages/daemon/test/scaffold-placeholder.test.ts](packages/daemon/test/scaffold-placeholder.test.ts)
- [packages/daemon/test/scope-approve-named-root.test.ts](packages/daemon/test/scope-approve-named-root.test.ts)
- [packages/daemon/test/scope-approve.test.ts](packages/daemon/test/scope-approve.test.ts)
- [packages/daemon/test/scope-audit-parity.test.ts](packages/daemon/test/scope-audit-parity.test.ts)
- [packages/daemon/test/scope-audit-routes.test.ts](packages/daemon/test/scope-audit-routes.test.ts)
- [packages/daemon/test/scope-membership-agreement.test.ts](packages/daemon/test/scope-membership-agreement.test.ts)
- [packages/daemon/test/scope-reapprove.test.ts](packages/daemon/test/scope-reapprove.test.ts)
- [packages/daemon/test/scope-view-projection.test.ts](packages/daemon/test/scope-view-projection.test.ts)
- [packages/daemon/test/slice-detail-projector-v1.test.ts](packages/daemon/test/slice-detail-projector-v1.test.ts)
- [packages/daemon/test/slice-indexer.test.ts](packages/daemon/test/slice-indexer.test.ts)
- [packages/daemon/test/slices-routes.test.ts](packages/daemon/test/slices-routes.test.ts)
- [packages/tui/test/project-navigation.test.ts](packages/tui/test/project-navigation.test.ts)
- [packages/ui/src/components/MissionStatusBadge.tsx](packages/ui/src/components/MissionStatusBadge.tsx)
- [packages/ui/src/components/markdown/MarkdownViewer.tsx](packages/ui/src/components/markdown/MarkdownViewer.tsx)
- [packages/ui/src/components/project/ProjectTreeView.tsx](packages/ui/src/components/project/ProjectTreeView.tsx)
- [packages/ui/src/components/project/ScopePages.tsx](packages/ui/src/components/project/ScopePages.tsx)
- [packages/ui/src/components/project/WorkspacePortfolioPanel.tsx](packages/ui/src/components/project/WorkspacePortfolioPanel.tsx)
- [packages/ui/src/hooks/useMissionDiscovery.ts](packages/ui/src/hooks/useMissionDiscovery.ts)
- [packages/ui/src/hooks/useMissionProgressStatus.ts](packages/ui/src/hooks/useMissionProgressStatus.ts)
- [packages/ui/src/hooks/useSlices.ts](packages/ui/src/hooks/useSlices.ts)
- [packages/ui/src/lib/display-name.ts](packages/ui/src/lib/display-name.ts)
- [packages/ui/src/lib/project-mission-state.ts](packages/ui/src/lib/project-mission-state.ts)
- [packages/ui/test/markdown-viewer.test.tsx](packages/ui/test/markdown-viewer.test.tsx)
- [packages/ui/test/mission-status-reconcile.test.ts](packages/ui/test/mission-status-reconcile.test.ts)
- [packages/ui/test/mission-status-surfaces.test.tsx](packages/ui/test/mission-status-surfaces.test.tsx)
- [packages/ui/test/p5-1-pod-name-truncation.test.ts](packages/ui/test/p5-1-pod-name-truncation.test.ts)
- [packages/ui/test/p5-mission-discovery.test.tsx](packages/ui/test/p5-mission-discovery.test.tsx)
- [packages/ui/test/priority-rail-rule.test.ts](packages/ui/test/priority-rail-rule.test.ts)
- [packages/ui/test/project-workspace-overview.test.tsx](packages/ui/test/project-workspace-overview.test.tsx)

</details>



This page documents the governance and work-breakdown hierarchy of OpenRig: missions, slices, their CLI management primitives (`rig scope`), filesystem conventions, daemon indexing pipelines, projection engines, and review composition. 

---

## 1. Scope CLI, Filesystem and Audit Subsystem

OpenRig uses a filesystem-backed governance model where work is partitioned into **Missions** (broad initiatives) and **Slices** (atomic units of delivery). These entities are driven by the `rig scope` CLI command suite and validated by the audit engine.

### Command Surface and Grammar
The CLI exposes management verbs via `rig scope <tier> <verb>`, where tiers include `mission` and `slice` [packages/cli/src/commands/scope.ts:1-8](). 
- `rig scope slice ls`: Enumerates slices within a mission or workspace, supporting state filters (`active`, `closed`, `shipped`, `all`) and JSON machine-readable outputs [packages/cli/src/commands/scope.ts:198-216]().
- Frontmatter integration: CLI operations mint stable dot-IDs (`OPR.X.Y.Z`) into created frontmatter headers while protecting author annotations, spacing, and comments [packages/cli/src/commands/scope.ts:1-7]().

### Filesystem Conventions and Scoping
Work nodes rely on strict precedence rules for authored files:
- **Node Files**: `SPEC.md` is the modern standard, with legacy `README.md` files supported indefinitely for historical backward compatibility without forced migrations [packages/cli/src/lib/scope/scope-fs.ts:154-162]().
- **Notes Files**: `NOTES.md` takes precedence over legacy `MISSION_NOTES.md` [packages/cli/src/lib/scope/scope-fs.ts:164-166]().
- **Workspace Resolution**: `resolveMissionsRoot` identifies the root mission directory through explicit overrides (`--workspace` or `OPENRIG_WORK_ROOT`) or configuration keys (`workspace.slices_root`) [packages/cli/src/lib/scope/scope-fs.ts:129-152]().

### Audit Engine and Classifiers
The audit engine (`scope-audit.ts`) validates metadata integrity across missions and slices, producing structured findings [packages/daemon/src/domain/scope/scope-audit.ts:36-43]():
- **Rail Status**: Classified as `present`, `missing`, `malformed`, or `readme-only` [packages/daemon/src/domain/scope/scope-audit.ts:5]().
- **Finding Kinds**: Detects registration ghosts, missing IDs, convention violations, orphan progress files, expired capability deltas, and shadowed node files [packages/daemon/src/domain/scope/scope-audit.ts:7-34]().
- **Dependency Graphs**: `deriveMissionDependencyGraph` parses `depends_on` metadata among sibling slices, constructing ready/waiting execution lists while gracefully dropping malformed or cross-parent edges [packages/daemon/src/domain/scope/scope-audit.ts:109-159]().

```mermaid
title "Scope Filesystem and Audit Architecture"
graph TD
    subgraph "CLI Layer"
      A["scopeCommand()"] --> B["rig scope <tier> <verb>"]
    end
    subgraph "Filesystem Substrate"
      C["resolveMissionsRoot()"] --> D["SPEC.md / README.md"]
      C --> E["PROGRESS.md"]
      C --> F["mission.yaml"]
    end
    subgraph "Audit Engine"
      D --> G["classifyScopeItem()"]
      E --> G
      G --> H["RailStatus & AuditFinding[]"]
      G --> I["deriveMissionDependencyGraph()"]
    end
    B --> C
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [packages/cli/src/commands/scope.ts:1-166](), [packages/cli/src/lib/scope/scope-fs.ts:1-152](), [packages/daemon/src/domain/scope/scope-audit.ts:1-102]()

---

## 2. Scope View Projection

The scope view projection subsystem transforms raw filesystem trees and SQLite state into unified view models consumed by the daemon HTTP layer and client interfaces.

### Projection Pipeline
Scope view projectors aggregate markdown node statuses, proof counts, and intent metadata into snapshot structures like `SliceScopeSnap` and `MissionScopesSnap` [packages/tui/src/scopes/scopes-model.ts:22-40](). 

### API Routes
The daemon exposes scoped endpoints under `/api/scopes` and `/api/slices` [packages/daemon/src/routes/scopes.ts](), providing live query capabilities with cache controls [packages/ui/src/hooks/useSlices.ts:74-95](). Cache invalidation hooks like `useRefreshSlices` allow operators to explicitly flush daemon-side indexer caches following filesystem alterations [packages/ui/src/hooks/useSlices.ts:131-144]().

```mermaid
title "Scope View Projection Data Flow"
graph LR
    subgraph "Filesystem & SQLite"
      J["Workspace Files"] --> K["ScopeViewProjector"]
      L["Queue Items & State"] --> K
    end
    subgraph "Daemon Routing"
      K --> M["/api/scopes & /api/slices"]
    end
    subgraph "Clients"
      M --> N["useSlices() React Hook"]
      M --> O["TUI scopesExplorerRows()"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [packages/ui/src/hooks/useSlices.ts:1-144](), [packages/tui/src/scopes/scopes-model.ts:1-85]()

---

## 3. Slice Indexer and Detail Projector

Slices are indexed and projected via specialized domain services that bridge file structures with database transactional records.

### Slice Indexer (`SliceIndexer`)
`SliceIndexer` scans slice folders under workspace mission roots (and flat compatibility roots) [packages/daemon/src/domain/slices/slice-indexer.ts:1-16](). 
- **Frontmatter & Status**: Parses YAML frontmatter, extracts display names, rail item codes, and maps status strings (`active`, `done`, `blocked`, `draft`) [packages/daemon/src/domain/slices/slice-indexer.ts:61-88]().
- **Queue Membership**: Implements an optimized batch membership index (`MembershipIndex`) using typed queue-item scans and text fallback terms to associate queue items (`queue_items`) with slices [packages/daemon/src/domain/slices/slice-indexer.ts:133-164]().
- **Proof Packets**: Discovers matching dogfood evidence folders (`dogfoodEvidenceRoot`), cataloging markdown reports, screenshots, videos, and trace archives [packages/daemon/src/domain/slices/slice-indexer.ts:34-49]().

### Slice Detail Projector
The detail projector expands slice index entries into comprehensive record bundles containing event timelines (`StoryEvent`), workflow step execution payloads (`CurrentStepPayload`), and detailed proof packet manifests.

```mermaid
title "Slice Indexer and Membership Resolution Pipeline"
graph TD
    subgraph "Filesystem"
      P["missions/<mission>/slices/<slice>"] --> Q["SliceIndexer"]
      R["dogfood-evidence/"] --> Q
    end
    subgraph "SQLite Database"
      S["queue_items TABLE"] --> T["MembershipIndex"]
      T --> Q
    end
    subgraph "Projector Output"
      Q --> U["SliceRecord & SliceListEntry"]
      U --> V["SliceDetail Payload"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [packages/daemon/src/domain/slices/slice-indexer.ts:1-164](), [packages/daemon/test/slice-indexer.test.ts:1-92]()

---

## 4. Missions and Review Composition

Missions and their constituent slices culminate in review composition workflows, providing structured checkpoints for human operators and automated agents.

### Review Composition
The review composer (`compose.ts`) aggregates execution proof, queue item closures, and steering directives into composite review packets. 

### UI Review Integration
The frontend renders slice and mission reviews via dedicated components:
- **`SliceReviewTab` and `MissionReviewTab`**: Provide board-first review surfaces embedded within the project navigation workspace [packages/ui/src/components/project/ScopePages.tsx:79-115]().
- **Tab Layouts**: Slices feature a 7-tab layout (Review, Story, Overview, Progress, Artifacts, Proof, Queue, Workflow), while missions incorporate Steering and review composition trees [packages/ui/src/components/project/ScopePages.tsx:83-110]().

```mermaid
title "Review Composition and Scope UI Integration"
graph TD
    subgraph "Daemon Domain"
      W["compose.ts Review Composer"] --> X["Review Packet Payload"]
    end
    subgraph "UI Component Layer"
      X --> Y["ScopePages.tsx"]
      Y --> Z["SliceReviewTab"]
      Y --> AA["MissionReviewTab"]
      Y --> AB["StoryGraph & TopologyTab"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [packages/ui/src/components/project/ScopePages.tsx:1-124](), [packages/daemon/src/domain/review/compose.ts]()

---

# Page: Workspace Primitive and Doctor

# Workspace Primitive and Doctor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/project-workspace.md](docs/reference/project-workspace.md)
- [docs/reference/scoped-operating-posture.md](docs/reference/scoped-operating-posture.md)
- [packages/cli/src/commands/config-init-workspace.ts](packages/cli/src/commands/config-init-workspace.ts)
- [packages/cli/src/lib/work-install.ts](packages/cli/src/lib/work-install.ts)
- [packages/cli/test/workflow-ux.test.ts](packages/cli/test/workflow-ux.test.ts)
- [packages/daemon/src/domain/rig-mode/operating-posture.ts](packages/daemon/src/domain/rig-mode/operating-posture.ts)
- [packages/daemon/src/domain/system-world.ts](packages/daemon/src/domain/system-world.ts)
- [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts](packages/daemon/src/domain/workspace/default-workspace-scaffold.ts)
- [packages/daemon/src/domain/workspace/project-catalog.ts](packages/daemon/src/domain/workspace/project-catalog.ts)
- [packages/daemon/src/project-catalog-surface.ts](packages/daemon/src/project-catalog-surface.ts)
- [packages/daemon/src/system-world-surface.ts](packages/daemon/src/system-world-surface.ts)
- [packages/daemon/test/getting-started-narrative-parity.test.ts](packages/daemon/test/getting-started-narrative-parity.test.ts)
- [packages/daemon/test/operating-posture.test.ts](packages/daemon/test/operating-posture.test.ts)
- [packages/daemon/test/project-catalog-root-depth.test.ts](packages/daemon/test/project-catalog-root-depth.test.ts)

</details>



## Purpose and Scope

This page documents OpenRig's project workspace primitive, default scaffolding contracts, workspace doctor diagnostic checks, and configuration/workspace HTTP route integrations. The workspace primitive provides a file-backed local control plane where authored intents, missions, slices, and configuration catalogs are organized without daemon-internal storage dependencies.

Sources:
- `docs/reference/project-workspace.md` [docs/reference/project-workspace.md:1-24]()
- `packages/daemon/src/domain/workspace/default-workspace-scaffold.ts` [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:1-12]()

---

## 1. Project Workspace Scaffolding and Manifests

The workspace scaffold is managed additively by `ensureDefaultWorkspace` defined in `packages/daemon/src/domain/workspace/default-workspace-scaffold.ts` [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:100-153](). It establishes a reproducible directory hierarchy and configuration files (`SPEC.md`, `project.yaml`, `workspace.yaml`, `.gitignore`) while preserving existing user-owned files.

| Scaffold Asset | Path / RelPath | Purpose |
| :--- | :--- | :--- |
| Directories | `missions/`, `exhaust/` | Storage for active operational missions and local disposable work runtimes [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:7-7](). |
% Project Intent | `SPEC.md` | Durable project-level context establishing high-level agent intent [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:9-18](). |
| Project Manifest | `project.yaml` | YAML descriptor (`openrig.project/v0alpha1`) declaring install context selectors and managed skill bindings [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:20-30](). |
| Workspace Catalog | `workspace.yaml` | Catalog descriptor (`openrig.workspace/v0alpha1`) registering local project root mapping IDs [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:32-37](). |
| Git Ignore | `.gitignore` | Excludes disposable `/exhaust/` and runtime projection state `/.openrig/` [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:38-41](). |

```mermaid
graph TD
  A["initWorkspaceCommand"] -->|calls| B["ConfigStore"]
  B -->|resolves workspace.root| C["runInitWorkspace"]
  C -->|invokes| D["ensureDefaultWorkspace"]
  D -->|reads fs ops via| E["nodeInitializationFs"]
  D -->|validates conflicts via| F["InitializationConflict"]
  D -->|writes files via| G["workspaceScaffoldFiles"]
  G -->|emits| H["SPEC.md"]
  G -->|emits| I["project.yaml"]
  G -->|emits| J["workspace.yaml"]
  G -->|emits| K[".gitignore"]
```
*Sources: `packages/cli/src/commands/config-init-workspace.ts` [packages/cli/src/commands/config-init-workspace.ts:24-67](), `packages/daemon/src/domain/workspace/default-workspace-scaffold.ts` [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:43-153]()*

Sources:
- `packages/daemon/src/domain/workspace/default-workspace-scaffold.ts` [packages/daemon/src/domain/workspace/default-workspace-scaffold.ts:1-153]()
- `packages/cli/src/commands/config-init-workspace.ts` [packages/cli/src/commands/config-init-workspace.ts:1-67]()

---

## 2. Project Catalog Selection and Inference

Project selection across CLI and daemon services relies on `readProjectCatalog`, `selectCatalogProject`, and `inferCatalogProject` in `packages/daemon/src/domain/workspace/project-catalog.ts` [packages/daemon/src/domain/workspace/project-catalog.ts:15-130](). When a task specifies no explicit project, OpenRig evaluates a cascade of inference rules: explicit project flags, single catalog entries, calling rig associations (`workspace.yaml` `projects[].rigs`), deepest working directory containment (`--cwd`), and unclaimed fallback entries.

```mermaid
graph TD
  A["inferCatalogProject"] -->|reads catalog via| B["readProjectCatalog"]
  A -->|checks explicit option| C["selectCatalogProject"]
  A -->|checks rig association| D["rigFromSession"]
  A -->|checks containing root depth| E["canonicalExisting"]
  A -->|checks unclaimed entries| F["ProjectReadError"]
  B -->|parses yaml via| G["yamlObject"]
```
*Sources: `packages/daemon/src/domain/workspace/project-catalog.ts` [packages/daemon/src/domain/workspace/project-catalog.ts:15-130]()*

Sources:
- `packages/daemon/src/domain/workspace/project-catalog.ts` [packages/daemon/src/domain/workspace/project-catalog.ts:1-131]()
- `packages/cli/src/lib/work-install.ts` [packages/cli/src/lib/work-install.ts:1-160]()

---

## 3. Workspace Doctor Diagnostics

Workspace health and readiness are evaluated by workspace diagnostic checks. The diagnostic suite executes validation checks returning a structured report with status tiers (`ok`, `warn`, `fail`), informative messages, and remediation fix hints.

```mermaid
graph TD
  A["rig workspace doctor"] -->|calls route endpoint| B["runWorkspaceDoctor"]
  B -->|evaluates roots via| C1["checkWorkspaceRootReachable"]
  B -->|evaluates missions via| C2["checkMissionsFolder"]
  B -->|evaluates allowlist via| C3["checkFileAllowlist"]
  C1 & C2 & C3 -->|aggregates checks into| D["DoctorReport"]
```
*Sources: `packages/daemon/src/domain/workspace/workspace-doctor.ts` [packages/daemon/src/domain/workspace/workspace-doctor.ts:1-155](), `packages/daemon/src/routes/workspace.ts` [packages/daemon/src/routes/workspace.ts:85-160]()*

The validation checks cover:
1. **Workspace Root Reachable**: Verifies existence of the resolved workspace directory path across environment variables, file configs, and defaults [packages/daemon/src/domain/workspace/workspace-doctor.ts:67-99]().
2. **Missions Folder Present**: Confirms the existence and validity of the slice/mission root folder [packages/daemon/src/domain/workspace/workspace-doctor.ts:119-155]().
3. **File Allowlist Sane**: Validates allowed paths and parse rules via `decodeAllowlist` [packages/daemon/src/domain/workspace/workspace-doctor.ts:22-24]().
4. **Daemon Points at This Workspace**: Cross-checks daemon and caller workspace root alignment [packages/daemon/src/routes/workspace.ts:96-102]().
5. **Daemon Reload Needed**: Compares configuration file modification times against daemon process uptime [packages/daemon/src/routes/workspace.ts:143-143]().

Sources:
- `packages/daemon/src/domain/workspace/workspace-doctor.ts` [packages/daemon/src/domain/workspace/workspace-doctor.ts:1-155]()
- `packages/daemon/src/routes/workspace.ts` [packages/daemon/src/routes/workspace.ts:76-160]()

---

## 4. Configuration and Workspace HTTP Routes

Hono-based routers expose settings management and workspace execution views over HTTP.

### Config Router (`packages/daemon/src/routes/config.ts`)
- `GET /api/config`: Enumerates configuration keys with active values, sources, and defaults [packages/daemon/src/routes/config.ts:38-54]().
- `POST /api/config/init-workspace`: Scaffolds workspace directories using `ensureDefaultWorkspace` [packages/daemon/src/routes/config.ts:56-65]().
- `GET/POST/DELETE /api/config/:key`: Manages discrete configuration settings through `SettingsStore` [packages/daemon/src/routes/config.ts:67-125]().

### Workspace Router (`packages/daemon/src/routes/workspace.ts`)
- `POST /api/workspace/validate`: Wraps `validateWorkspaceFrontmatter` to generate structural frontmatter gap reports [packages/daemon/src/routes/workspace.ts:37-74]().
- `POST /api/workspace/doctor`: Executes diagnostic evaluation using settings resolved from `SettingsStore` and request body overrides [packages/daemon/src/routes/workspace.ts:85-160]().

Sources:
- `packages/daemon/src/routes/config.ts` [packages/daemon/src/routes/config.ts:1-128]()
- `packages/daemon/src/routes/workspace.ts` [packages/daemon/src/routes/workspace.ts:1-163]()

---

## 5. CLI Command Surface

The CLI exposes configuration and workspace verbs via commander programs.

- `rig config init-workspace`: Triggers `runInitWorkspace` to scaffold a repo-ready project workspace [packages/cli/src/commands/config-init-workspace.ts:24-54]().
- `rig workspace validate [root]`: Walks workspace paths, parses YAML frontmatter in Markdown files, and outputs gap analytics or structured JSON [packages/cli/src/commands/workspace.ts:88-145]().
- `rig workspace doctor`: Posts telemetry requirements to `/api/workspace/doctor` and renders diagnostic health reports with remediation fix hints [packages/cli/src/commands/workspace.ts:147-169]().

Sources:
- `packages/cli/src/commands/config-init-workspace.ts` [packages/cli/src/commands/config-init-workspace.ts:1-67]()
- `packages/cli/src/commands/workspace.ts` [packages/cli/src/commands/workspace.ts:1-169]()

---

# Page: Context, Skills and Plugins

# Context, Skills and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/context.ts](packages/cli/src/commands/context.ts)
- [packages/cli/test/context-local-install-failure.test.ts](packages/cli/test/context-local-install-failure.test.ts)
- [packages/cli/test/context.test.ts](packages/cli/test/context.test.ts)
- [packages/daemon/assets/plugins/openrig-core/README.md](packages/daemon/assets/plugins/openrig-core/README.md)
- [packages/daemon/assets/plugins/openrig-core/skills/agent-operated-software/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/agent-operated-software/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/agent-operated-workflows/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/agent-operated-workflows/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/applying-a-permission-policy/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/applying-a-permission-policy/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/scripts/resolve-markdown.mjs](packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/scripts/resolve-markdown.mjs)
- [packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/software-for-agents/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/software-for-agents/SKILL.md)
- [packages/daemon/specs/agents/shared/skills/core/openrig-skills/SKILL.md](packages/daemon/specs/agents/shared/skills/core/openrig-skills/SKILL.md)
- [packages/daemon/src/domain/context-packs/bundle-assembler.ts](packages/daemon/src/domain/context-packs/bundle-assembler.ts)
- [packages/daemon/src/domain/context-packs/context-pack-library-service.ts](packages/daemon/src/domain/context-packs/context-pack-library-service.ts)
- [packages/daemon/src/domain/context-packs/context-pack-types.ts](packages/daemon/src/domain/context-packs/context-pack-types.ts)
- [packages/daemon/src/domain/context-packs/manifest-parser.ts](packages/daemon/src/domain/context-packs/manifest-parser.ts)
- [packages/daemon/src/domain/context-packs/token-estimate.ts](packages/daemon/src/domain/context-packs/token-estimate.ts)
- [packages/daemon/src/routes/config.ts](packages/daemon/src/routes/config.ts)
- [packages/daemon/test/context-pack-bundle-assembler.test.ts](packages/daemon/test/context-pack-bundle-assembler.test.ts)
- [packages/daemon/test/context-pack-compose.test.ts](packages/daemon/test/context-pack-compose.test.ts)
- [packages/daemon/test/context-pack-library-service.test.ts](packages/daemon/test/context-pack-library-service.test.ts)
- [packages/daemon/test/context-pack-manifest-parser.test.ts](packages/daemon/test/context-pack-manifest-parser.test.ts)
- [packages/daemon/test/context-pack-routes.test.ts](packages/daemon/test/context-pack-routes.test.ts)
- [packages/daemon/test/context-pack-store-recursion.test.ts](packages/daemon/test/context-pack-store-recursion.test.ts)
- [packages/daemon/test/openrig-core-plugin.test.ts](packages/daemon/test/openrig-core-plugin.test.ts)
- [packages/daemon/test/router-stub.test.ts](packages/daemon/test/router-stub.test.ts)
- [packages/test-system/evals/fixtures/skills/core/agent-startup-and-context-ingestion/content.md](packages/test-system/evals/fixtures/skills/core/agent-startup-and-context-ingestion/content.md)
- [scripts/generate-context-packs.mjs](scripts/generate-context-packs.mjs)
- [scripts/generate-context-packs.test.mjs](scripts/generate-context-packs.test.mjs)
- [scripts/product-public-skills.generated.json](scripts/product-public-skills.generated.json)
- [scripts/skill-edge-layout.generated.json](scripts/skill-edge-layout.generated.json)
- [skills/_canonical/core/openrig-skills/SKILL.md](skills/_canonical/core/openrig-skills/SKILL.md)

</details>



This page covers agent-facing knowledge systems within OpenRig, including composable context packs, the skills catalog, core plugins, and context continuity mechanics. As a parent page, it provides a high-level architectural summary of these subsystems and links to dedicated child pages for deep technical details.

---

## Architecture Overview: Knowledge and Extension Planes

The following diagram bridges the natural language concepts of agent knowledge injection, skill mirrors, plugin hooks, and context continuity to their concrete code entities and routes within the OpenRig daemon and CLI.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_Context["Composable Context Packs"]
    NL_Skills["Skills Catalog & Mirror"]
    NL_Plugins["Core Plugins & Hooks"]
    NL_Continuity["Context Continuity & Compaction"]
  end

  subgraph "Code Entity Space"
    CE_Library["ContextPackLibraryService\n(packages/daemon/src/domain/context-packs/context-pack-library-service.ts)"]
    CE_Routes["contextPacksRoutes\n(packages/daemon/src/routes/context-packs.ts)"]
    CE_Recap["writeSeatRecap\n(packages/daemon/src/domain/context-packs/seat-recap-store.ts)"]
    CE_Resolver["makeProfileReadFile\n(packages/daemon/src/domain/context-packs/profile-source-resolver.ts)"]
    CE_CLI["contextCommand\n(packages/cli/src/commands/context.ts)"]
  end

  NL_Context --> CE_Routes
  NL_Context --> CE_Library
  NL_Continuity --> CE_Recap
  NL_Context --> CE_Resolver
  NL_Skills --> CE_CLI
```
Sources: [packages/daemon/src/domain/context-packs/context-pack-library-service.ts:71-85](), [packages/daemon/src/domain/context-packs/seat-recap-store.ts:50-58](), [packages/daemon/src/domain/context-packs/profile-source-resolver.ts:106-111]()

---

## 7.1 Context Packs and Seat Recap

Context packs provide composable markdown and structured YAML assets for agent initialization, handovers, and recovery. They are managed through manifest files (`manifest.yaml`), library scanning services (`ContextPackLibraryService`), and addressable markdown links. Alongside packs, seat recaps capture decisions with rationale written by outgoing occupants at boundary transitions, stored beside the workspace state.

For full technical specifications, manifest schemas, library routes, and generation scripts, see [Context Packs and Seat Recap](#7.1).

Sources: [packages/daemon/src/domain/context-packs/context-pack-library-service.ts:1-40](), [packages/daemon/src/domain/context-packs/manifest-parser.ts:35-52]()

---

## 7.2 Skills Library and Canonical Mirror

The skills subsystem organizes agent procedures and edge digests under `skills/_canonical`. Mirror scripts maintain synchronization across agent loadouts (`openrig-core/skills`), while discovery and audit mechanisms track drift, validate integrity (`SKILL.md` frontmatter rules), and support upgrade workflows across multiple target harnesses.

For details on mirror scripts, skill discovery, drift auditing, and edge digests, see [Skills Library and Canonical Mirror](#7.2).

Sources: [packages/cli/src/commands/context.ts:35-43](), [packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md:1-25]()

---

## 7.3 openrig-core Plugin and Hooks

The `openrig-core` plugin bundles foundational extension assets, hook configurations for Claude Code and Codex harnesses (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`), refocus channels, and compaction restore bridges. A plugin discovery service exposes installed assets to the daemon and UI layers.

For details on bundled assets, hook configurations, refocus channels, and plugin discovery, see [openrig-core Plugin and Hooks](#7.3).

Sources: [packages/daemon/test/openrig-core-plugin.test.ts:22-68]()

---

## 7.4 Continuity and Context Compaction

Continuity management ensures agents maintain coherent state across session boundaries and compaction events. This includes continuity policy materializers, continuity stack packets, Claude compaction enforcers, context usage watchdogs, and projection planners that orchestrate token budgets and fallback behaviors.

For details on continuity policies, stack packets, and compaction enforcers, see [Continuity and Context Compaction](#7.4).

Sources: [packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md:55-63]()

---

## Data Flow: Context Composition and Profile Resolution

The sequence below illustrates how context requests flow from CLI/API consumers through the daemon router into the library service, address resolver, and composition engine.

```mermaid
graph TD
  Client["CLI / API Client\n(packages/cli/src/commands/context.ts)"] -->|GET /library/by-ref/profile| Route["contextPacksRoutes\n(packages/daemon/src/routes/context-packs.ts)"]
  Route --> Library["ContextPackLibraryService\n(packages/daemon/src/domain/context-packs/context-pack-library-service.ts)"]
  Library --> Resolver["makeProfileReadFile\n(packages/daemon/src/domain/context-packs/profile-source-resolver.ts)"]
  Resolver --> Store["SeatRecapStore / File System\n(packages/daemon/src/domain/context-packs/seat-recap-store.ts)"]
  Store --> Output["Composed Profile & Provenance\n(SourceReadRecord)"]
```
Sources: [packages/cli/src/commands/context.ts:1-12](), [packages/daemon/src/domain/context-packs/context-pack-library-service.ts:71-115]()

---

# Page: Context Packs and Seat Recap

# Context Packs and Seat Recap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/whats-new.md](docs/reference/whats-new.md)
- [packages/cli/src/commands/context.ts](packages/cli/src/commands/context.ts)
- [packages/cli/src/commands/walk.ts](packages/cli/src/commands/walk.ts)
- [packages/cli/src/lib/walk-consumption.ts](packages/cli/src/lib/walk-consumption.ts)
- [packages/cli/test/context-address-fork.test.ts](packages/cli/test/context-address-fork.test.ts)
- [packages/cli/test/context-local-install-failure.test.ts](packages/cli/test/context-local-install-failure.test.ts)
- [packages/cli/test/context.test.ts](packages/cli/test/context.test.ts)
- [packages/cli/test/walk-profile.test.ts](packages/cli/test/walk-profile.test.ts)
- [packages/cli/test/walk.test.ts](packages/cli/test/walk.test.ts)
- [packages/daemon/context-packs-src/onboarding-width/public-what-you-can-do.md](packages/daemon/context-packs-src/onboarding-width/public-what-you-can-do.md)
- [packages/daemon/context-packs-src/reference/manifest.yaml](packages/daemon/context-packs-src/reference/manifest.yaml)
- [packages/daemon/context-packs-src/reference/whats-new.md](packages/daemon/context-packs-src/reference/whats-new.md)
- [packages/daemon/context-packs-src/world-example/manifest.yaml](packages/daemon/context-packs-src/world-example/manifest.yaml)
- [packages/daemon/context-packs-src/world-example/your-world.md](packages/daemon/context-packs-src/world-example/your-world.md)
- [packages/daemon/context-packs-src/world-public/boundaries.md](packages/daemon/context-packs-src/world-public/boundaries.md)
- [packages/daemon/context-packs-src/world-public/build-your-world.md](packages/daemon/context-packs-src/world-public/build-your-world.md)
- [packages/daemon/context-packs-src/world-public/claims.yaml](packages/daemon/context-packs-src/world-public/claims.yaml)
- [packages/daemon/context-packs-src/world-public/manifest.yaml](packages/daemon/context-packs-src/world-public/manifest.yaml)
- [packages/daemon/context-packs-src/world-public/start-here.md](packages/daemon/context-packs-src/world-public/start-here.md)
- [packages/daemon/context-packs-src/world-public/verify-world.sh](packages/daemon/context-packs-src/world-public/verify-world.sh)
- [packages/daemon/specs/agents/shared/skills/core/openrig-architect/SKILL.md](packages/daemon/specs/agents/shared/skills/core/openrig-architect/SKILL.md)
- [packages/daemon/specs/agents/shared/skills/core/openrig-software-factory/SKILL.md](packages/daemon/specs/agents/shared/skills/core/openrig-software-factory/SKILL.md)
- [packages/daemon/specs/agents/shared/skills/core/openrig-software-factory/references/worked-example.md](packages/daemon/specs/agents/shared/skills/core/openrig-software-factory/references/worked-example.md)
- [packages/daemon/src/domain/context-packs/bundle-assembler.ts](packages/daemon/src/domain/context-packs/bundle-assembler.ts)
- [packages/daemon/src/domain/context-packs/context-pack-library-service.ts](packages/daemon/src/domain/context-packs/context-pack-library-service.ts)
- [packages/daemon/src/domain/context-packs/context-pack-types.ts](packages/daemon/src/domain/context-packs/context-pack-types.ts)
- [packages/daemon/src/domain/context-packs/manifest-parser.ts](packages/daemon/src/domain/context-packs/manifest-parser.ts)
- [packages/daemon/src/domain/context-packs/profile-composer.ts](packages/daemon/src/domain/context-packs/profile-composer.ts)
- [packages/daemon/src/domain/context-packs/profile-source-resolver.ts](packages/daemon/src/domain/context-packs/profile-source-resolver.ts)
- [packages/daemon/src/domain/context-packs/token-estimate.ts](packages/daemon/src/domain/context-packs/token-estimate.ts)
- [packages/daemon/src/domain/markdown-address.ts](packages/daemon/src/domain/markdown-address.ts)
- [packages/daemon/src/routes/config.ts](packages/daemon/src/routes/config.ts)
- [packages/daemon/src/routes/context-packs.ts](packages/daemon/src/routes/context-packs.ts)
- [packages/daemon/test/context-pack-address-route.test.ts](packages/daemon/test/context-pack-address-route.test.ts)
- [packages/daemon/test/context-pack-atoms.test.ts](packages/daemon/test/context-pack-atoms.test.ts)
- [packages/daemon/test/context-pack-bundle-assembler.test.ts](packages/daemon/test/context-pack-bundle-assembler.test.ts)
- [packages/daemon/test/context-pack-compose.test.ts](packages/daemon/test/context-pack-compose.test.ts)
- [packages/daemon/test/context-pack-library-service.test.ts](packages/daemon/test/context-pack-library-service.test.ts)
- [packages/daemon/test/context-pack-manifest-parser.test.ts](packages/daemon/test/context-pack-manifest-parser.test.ts)
- [packages/daemon/test/context-pack-profile-route.test.ts](packages/daemon/test/context-pack-profile-route.test.ts)
- [packages/daemon/test/context-pack-routes.test.ts](packages/daemon/test/context-pack-routes.test.ts)
- [packages/daemon/test/context-pack-store-recursion.test.ts](packages/daemon/test/context-pack-store-recursion.test.ts)
- [packages/daemon/test/delivery-rules-engine.test.ts](packages/daemon/test/delivery-rules-engine.test.ts)
- [packages/daemon/test/fixtures/walk-staged-specimen/pane-coalesced-pieces-2-and-3.txt](packages/daemon/test/fixtures/walk-staged-specimen/pane-coalesced-pieces-2-and-3.txt)
- [packages/daemon/test/fixtures/walk-staged-specimen/pane-single-piece-2.txt](packages/daemon/test/fixtures/walk-staged-specimen/pane-single-piece-2.txt)
- [packages/daemon/test/fixtures/walk-staged-specimen/piece-02-permission-self-sleep.md](packages/daemon/test/fixtures/walk-staged-specimen/piece-02-permission-self-sleep.md)
- [packages/daemon/test/markdown-address-indentation.test.ts](packages/daemon/test/markdown-address-indentation.test.ts)
- [packages/daemon/test/markdown-address.test.ts](packages/daemon/test/markdown-address.test.ts)
- [packages/daemon/test/p34-call-site-allowlist.test.ts](packages/daemon/test/p34-call-site-allowlist.test.ts)
- [packages/daemon/test/profile-composer.test.ts](packages/daemon/test/profile-composer.test.ts)
- [packages/daemon/test/profile-source-read-errors.test.ts](packages/daemon/test/profile-source-read-errors.test.ts)
- [packages/daemon/test/profile-source-resolver.test.ts](packages/daemon/test/profile-source-resolver.test.ts)
- [packages/daemon/test/public-world-pack.test.ts](packages/daemon/test/public-world-pack.test.ts)
- [packages/daemon/test/seat-recap-store.test.ts](packages/daemon/test/seat-recap-store.test.ts)
- [packages/daemon/test/walk-consumption-primitives.test.ts](packages/daemon/test/walk-consumption-primitives.test.ts)
- [scripts/generate-context-packs.mjs](scripts/generate-context-packs.mjs)
- [scripts/generate-context-packs.test.mjs](scripts/generate-context-packs.test.mjs)
- [skills/_canonical/core/openrig-architect/SKILL.md](skills/_canonical/core/openrig-architect/SKILL.md)
- [skills/_canonical/core/openrig-software-factory/SKILL.md](skills/_canonical/core/openrig-software-factory/SKILL.md)
- [skills/_canonical/core/openrig-software-factory/references/worked-example.md](skills/_canonical/core/openrig-software-factory/references/worked-example.md)

</details>



## Purpose and Scope
This page covers the technical implementation of OpenRig's composable context subsystem (PL-014). It details context pack manifests, the `ContextPackLibraryService`, addressable markdown parsing, multi-source profile resolution, the seat recap store, and package-time generation scripts.

---

## 1. Context Pack Manifests and Store Structure

Context packs package agent-facing knowledge into versioned directories containing a `manifest.yaml` file and associated markdown, script, or configuration assets. 

### Manifest Parsing and Validation
The daemon ingests manifests via `parseManifest`, enforcing structural constraints, bounded version tokens, and taxonomy declarations.

Title: Context Pack Ingestion and Manifest Validation Pipeline
```mermaid
graph TD
    NaturalLanguageSpace["Raw YAML String"] --> CodeEntitySpace["parseManifest (packages/daemon/src/domain/context-packs/manifest-parser.js)"]
    CodeEntitySpace --> ValidateName["Validate Name & Version"]
    CodeEntitySpace --> ValidateTaxonomy["Validate Taxonomy ATOM_TAXONOMIES"]
    CodeEntitySpace --> ValidateFiles["Validate Files & Suffixes ALLOWED_FILE_SUFFIXES"]
    ValidateName & ValidateTaxonomy & ValidateFiles --> Result["ContextPackManifest Object"]
    
    style NaturalLanguageSpace fill:#fff,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:#fff,stroke:#000,stroke-width:1px
    style Result fill:#fff,stroke:#000,stroke-width:1px
```

The parser rejects path traversals (such as `..` or leading `/`) in declared files and ensures version tokens match bounded alphanumeric patterns (`[A-Za-z0-9][A-Za-z0-9._+-]{0,31}`) to prevent store ID forgery `[packages/daemon/src/domain/context-packs/manifest-parser.js:75-145]()`.

Sources: `[packages/daemon/src/domain/context-packs/manifest-parser.js:35-169]()`, `[packages/daemon/src/domain/context-packs/context-pack-types.js:1-40]()`

---

## 2. Context Pack Library Service and Daemon Routes

The `ContextPackLibraryService` manages scanning, indexing, and retrieval of context packs from disk roots (`user_file`, `builtin`, `workspace`).

### HTTP Endpoints
The daemon mounts routes under `/api/context-packs` (`[packages/daemon/src/routes/context-packs.ts:59-150]()`), offering path-like reference addressing via query parameters (`?ref=`) to support forward slashes without path segment collision:

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/context-packs/library` | Lists all indexed packs `[packages/daemon/src/routes/context-packs.ts:63-67]()` |
| `POST` | `/api/context-packs/library/sync` | Re-walks discovery roots `[packages/daemon/src/routes/context-packs.ts:69-75]()` |
| `POST` | `/api/context-packs/library/compose` | Composes dynamic files into a durable reference `[packages/daemon/src/routes/context-packs.ts:77-117]()` |
| `GET` | `/api/context-packs/library/by-ref` | Retrieves pack manifest and file inventory by reference `[packages/daemon/src/routes/context-packs.ts:126-142]()` |
| `DELETE` | `/api/context-packs/library/by-ref` | Removes a context pack from disk `[packages/daemon/src/routes/context-packs.ts:144-150]()` |

Sources: `[packages/daemon/src/routes/context-packs.ts:1-150]()`, `[packages/daemon/src/domain/context-packs/context-pack-library-service.ts:1-100]()`

---

## 3. Addressable Markdown and Profile Source Resolution

Agents reference specific sections inside files using markdown addresses (e.g., `walk.md#welcome` or `seat:RECAP.md#recent-decisions`). 

### Resolution Pipeline
Title: Profile Composition and Address Routing Architecture
```mermaid
graph TD
    NaturalLanguageSpace["Client Request ?ref=&situation=&rig=&seat="] --> CodeEntitySpaceRoute["contextPacksRoutes (packages/daemon/src/routes/context-packs.ts)"]
    CodeEntitySpaceRoute --> CodeEntitySpaceCompose["composeNamedProfile (packages/daemon/src/domain/context-packs/profile-composer.js)"]
    CodeEntitySpaceCompose --> CodeEntitySpaceResolver["profile-source-resolver.js"]
    CodeEntitySpaceResolver --> CodeEntitySpaceMarkdown["markdown-address.js parseAddress"]
    CodeEntitySpaceMarkdown --> SourceResolution["Source Resolution: library vs seat tree"]
    SourceResolution --> ResultProfile["ProfileComposeResult with Provenance"]

    style NaturalLanguageSpace fill:#fff,stroke:#000,stroke-width:1px
    style CodeEntitySpaceRoute fill:#fff,stroke:#000,stroke-width:1px
    style CodeEntitySpaceCompose fill:#fff,stroke:#000,stroke-width:1px
    style CodeEntitySpaceResolver fill:#fff,stroke:#000,stroke-width:1px
    style CodeEntitySpaceMarkdown fill:#fff,stroke:#000,stroke-width:1px
    style ResultProfile fill:#fff,stroke:#000,stroke-width:1px
```

### Provenance Tracking
When resolving files from topology seat directories (`<topology.root>/rigs/<rig>/seats/<seat>/`), the resolver records nominal paths, real paths, and root escape flags to detect symlink breakouts while maintaining transparency `[packages/daemon/test/context-pack-profile-route.test.ts:122-142]()`.

Sources: `[packages/daemon/src/routes/context-packs.ts:1-30]()`, `[packages/daemon/src/domain/markdown-address.ts:1-50]()`, `[packages/daemon/src/domain/context-packs/profile-source-resolver.ts:1-120]()`

---

## 4. Seat Recap Store

Seats maintain durable history and state summaries across sessions and handovers via the `SeatRecapStore`.

```typescript
// Conceptual interface for SeatRecapStore persistence
export interface SeatRecapEntry {
  rigId: string;
  seatId: string;
  sessionName: string;
  recapText: string;
  updatedAt: string;
}
```

Sources: `[packages/daemon/src/domain/context-packs/seat-recap-store.ts:1-80]()`, `[packages/daemon/test/seat-recap-store.test.ts:1-60]()`

---

## 5. Package-Time Generation Scripts

Context packs and skill mirrors are built and validated at package time using `scripts/generate-context-packs.mjs`.

- **Build Mirror**: Projects filesystem skills from `packages/daemon/specs/agents/shared/skills` into valid, daemon-parseable context packs.
- **Drift Gate**: Running with `--check` validates all manifests and projections without writing to disk, failing the build on malformed projections or tree anomalies `[scripts/generate-context-packs.test.mjs:138-143]()`.

Sources: `[scripts/generate-context-packs.mjs:1-100]()`, `[scripts/generate-context-packs.test.mjs:1-143]()`

---

# Page: Skills Library and Canonical Mirror

# Skills Library and Canonical Mirror

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/instance-layout.md](docs/reference/instance-layout.md)
- [packages/cli/src/commands/skill.ts](packages/cli/src/commands/skill.ts)
- [packages/cli/test/config-atomic-write.test.ts](packages/cli/test/config-atomic-write.test.ts)
- [packages/cli/test/context-work-install.test.ts](packages/cli/test/context-work-install.test.ts)
- [packages/cli/test/skill-loadout.test.ts](packages/cli/test/skill-loadout.test.ts)
- [packages/cli/test/skill.test.ts](packages/cli/test/skill.test.ts)
- [packages/daemon/assets/plugins/openrig-core/skills/forming-an-openrig-mental-model/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/forming-an-openrig-mental-model/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/openrig-user/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/openrig-user/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/orienting-to-an-inherited-seat/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/orienting-to-an-inherited-seat/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/queue-handoff/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/queue-handoff/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/seat-continuity-and-handover/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/seat-continuity-and-handover/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/session-compaction-and-restore/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/session-compaction-and-restore/SKILL.md)
- [packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/SKILL.md](packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/SKILL.md)
- [packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/backup-sqlite.mjs](packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/backup-sqlite.mjs)
- [packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/inspect-upgrade.mjs](packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/inspect-upgrade.mjs)
- [packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs](packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs)
- [packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/refresh-managed-plugin.mjs](packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/scripts/refresh-managed-plugin.mjs)
- [packages/daemon/src/domain/agent-manifest.ts](packages/daemon/src/domain/agent-manifest.ts)
- [packages/daemon/src/domain/profile-resolver.ts](packages/daemon/src/domain/profile-resolver.ts)
- [packages/daemon/src/domain/provider/claude-usage-reader.ts](packages/daemon/src/domain/provider/claude-usage-reader.ts)
- [packages/daemon/src/domain/skill-audit.ts](packages/daemon/src/domain/skill-audit.ts)
- [packages/daemon/src/domain/skill-catalog.ts](packages/daemon/src/domain/skill-catalog.ts)
- [packages/daemon/src/domain/skill-discovery.ts](packages/daemon/src/domain/skill-discovery.ts)
- [packages/daemon/src/domain/skill-mirror-drift.ts](packages/daemon/src/domain/skill-mirror-drift.ts)
- [packages/daemon/src/domain/telemetry-state-paths.ts](packages/daemon/src/domain/telemetry-state-paths.ts)
- [packages/daemon/src/routes/skills.ts](packages/daemon/src/routes/skills.ts)
- [packages/daemon/test/agent-manifest.test.ts](packages/daemon/test/agent-manifest.test.ts)
- [packages/daemon/test/bundle-local-skills.test.ts](packages/daemon/test/bundle-local-skills.test.ts)
- [packages/daemon/test/openrig-upgrade-skill.test.ts](packages/daemon/test/openrig-upgrade-skill.test.ts)
- [packages/daemon/test/profile-resolver.test.ts](packages/daemon/test/profile-resolver.test.ts)
- [packages/daemon/test/provider-claude-usage-reader.test.ts](packages/daemon/test/provider-claude-usage-reader.test.ts)
- [packages/daemon/test/skill-audit-route.test.ts](packages/daemon/test/skill-audit-route.test.ts)
- [packages/daemon/test/skill-audit.test.ts](packages/daemon/test/skill-audit.test.ts)
- [packages/daemon/test/skill-catalog-loadout.test.ts](packages/daemon/test/skill-catalog-loadout.test.ts)
- [packages/daemon/test/skill-discovery.test.ts](packages/daemon/test/skill-discovery.test.ts)
- [packages/daemon/test/skill-mirror-drift.test.ts](packages/daemon/test/skill-mirror-drift.test.ts)
- [scripts/skill-edge-digests.generated.json](scripts/skill-edge-digests.generated.json)
- [skills/_canonical/core/openrig-upgrade/SKILL.md](skills/_canonical/core/openrig-upgrade/SKILL.md)
- [skills/_canonical/core/openrig-upgrade/scripts/backup-sqlite.mjs](skills/_canonical/core/openrig-upgrade/scripts/backup-sqlite.mjs)
- [skills/_canonical/core/openrig-upgrade/scripts/inspect-upgrade.mjs](skills/_canonical/core/openrig-upgrade/scripts/inspect-upgrade.mjs)
- [skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs](skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs)
- [skills/_canonical/core/openrig-upgrade/scripts/refresh-managed-plugin.mjs](skills/_canonical/core/openrig-upgrade/scripts/refresh-managed-plugin.mjs)

</details>



This page details the implementation of OpenRig's skills management subsystem, including the canonical skill library layout (`skills/_canonical`), synchronization and mirroring scripts, automated skill discovery, audit pipelines, drift detection mechanisms, edge digest generation, and the agent-driven upgrade skill ecosystem.

---

## 1. Canonical Layout and Mirroring Engine (`skills/_canonical`)

OpenRig maintains a single source of truth for agent-facing capabilities under the `skills/_canonical` directory in the repository root. These markdown files (`SKILL.md`) and their associated reference materials and helper scripts are synchronized into runtime distribution bundles via mirroring scripts such as `scripts/mirror-skills.mjs`.

The mirroring engine ensures that built-in plugins (specifically the `openrig-core` plugin bundle loaded by the daemon) always contain exact parity with the canonical workspace specs without manual copy-pasting.

### Diagram: Canonical Skill Synchronization Bridge

```mermaid
graph TD
    subGraphNL["Natural Language Space"]
        CanonicalLib[""Canonical Skill Repository""]
        RuntimePlugin[""Daemon Built-in Plugin Assets""]
        SyncTask[""Build-time Sync Execution""]
    end

    subGraphCode["Code Entity Space"]
        CanonicalPath[""skills/_canonical/...""]
        MirrorScript[""scripts/mirror-skills.mjs""]
        PluginDest[""packages/daemon/assets/plugins/openrig-core/skills/...""]
    end

    CanonicalLib --> CanonicalPath
    RuntimePlugin --> PluginDest
    SyncTask --> MirrorScript

    CanonicalPath -->|""Read files & hashes""| MirrorScript
    MirrorScript -->|""Write mirrored copy""| PluginDest

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

Sources: `scripts/mirror-skills.mjs` [scripts/mirror-skills.mjs:1-50](), `packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md` [packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md:1-118]()

---

## 2. Skill Audit, Discovery, and Drift Detection

To guarantee that agent-facing skills do not drift from their defined schemas or encounter missing dependencies, OpenRig runs automated audit routines defined in `packages/daemon/src/domain/skill-audit.ts`, `packages/daemon/src/domain/skill-discovery.ts`, and `packages/daemon/src/domain/skill-mirror-drift.ts`.

### Discovery and Parsing

The skill discovery service (`packages/daemon/src/domain/skill-discovery.ts`) scans registered plugin roots and the canonical plugin directories. It parses frontmatter metadata (such as skill name, description, allowed tools, and custom stage markers) and validates index membership constraints.

```typescript
// Conceptual data structures managed by discovery & audit
interface SkillManifest {
  name: string;
  description: string;
  allowedTools: string[];
  metadata: {
    openrig?: {
      stage: string;
      transfer_test?: string;
    };
  };
}
```

### Audit Matrix and Verification Rules

As validated in `packages/daemon/test/skill-audit.test.ts`, skills undergo strict freshness and evidence validation:
- **Clean (`verified: status === 'verified'`)**: Requires both a valid `last_verified` date and a concrete `source_evidence` descriptor (e.g., test suite passage reference), preventing bare date stamps from bypassing checks [packages/daemon/test/skill-audit.test.ts:33-52]().
- **Bare Verified (`bare_verified`)**: Triggered when a skill declares `last_verified` without external execution evidence or points redundantly to its own file path, placing the skill in a stale state [packages/daemon/test/skill-audit.test.ts:54-70]().

### Drift Detection

The drift detection mechanism (`packages/daemon/src/domain/skill-mirror-drift.ts`) compares cryptographic checksums of files present in `skills/_canonical` against those mirrored inside the daemon assets package. If a discrepancy is found during build verification or unit testing (e.g., in `packages/daemon/test/skill-mirror-drift.test.ts`), the build fails, preventing corrupted documentation or outdated procedures from reaching agent runtimes.

Sources: `packages/daemon/src/domain/skill-audit.ts` [packages/daemon/src/domain/skill-audit.ts:1-100](), `packages/daemon/src/domain/skill-discovery.ts` [packages/daemon/src/domain/skill-discovery.ts:1-150](), `packages/daemon/src/domain/skill-mirror-drift.ts` [packages/daemon/src/domain/skill-mirror-drift.ts:1-44](), `packages/daemon/test/skill-audit.test.ts` [packages/daemon/test/skill-audit.test.ts:1-100]()

---

## 3. Edge Digests and Build-Time Manifests

Edge digests capture the cryptographic SHA-256 state of every public skill and associated reference artifact. These are stored in `scripts/skill-edge-digests.generated.json`.

### Diagram: Edge Digest Verification Pipeline

```mermaid
graph TD
    subGraphNL["Natural Language Space"]
        EdgeVerification[""Edge Digest Integrity Check""]
        RegistryMap[""Skill Index Membership Chain""]
    end

    subGraphCode["Code Entity Space"]
        DigestFile[""scripts/skill-edge-digests.generated.json""]
        RegenScript[""scripts/regen-edge-digests.mjs""]
        AuditTest[""packages/daemon/test/skill-audit.test.ts""]
    end

    EdgeVerification --> AuditTest
    RegistryMap --> DigestFile
    RegenScript -->|""Computes SHA-256 hashes""| DigestFile

    DigestFile -->|""Verified by""| AuditTest

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

### Digest Generation and Layout

The script `scripts/regen-edge-digests.mjs` computes hashes for all files under the canonical tree:
- **`version`**: Schema version (e.g., `1`) [scripts/skill-edge-digests.generated.json:2-2]()
- **`edges.canonical`**: Maps relative skill and script paths to their respective SHA-256 digests [scripts/skill-edge-digests.generated.json:3-56]()
- **`edges.plugin`**: Maps plugin-specific internal assets [scripts/skill-edge-digests.generated.json:57-69]()

Sources: `scripts/skill-edge-digests.generated.json` [scripts/skill-edge-digests.generated.json:1-69](), `scripts/regen-edge-digests.mjs` [scripts/regen-edge-digests.mjs:1-35](), `packages/daemon/test/skill-audit.test.ts` [packages/daemon/test/skill-audit.test.ts:1-100]()

---

## 4. The Upgrade Skill and Companion Helpers

OpenRig features an agent-driven upgrade skill located at `packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/SKILL.md` (and mirrored at `skills/_canonical/core/openrig-upgrade/SKILL.md`). Unlike monolithic upgrade binaries, the upgrade skill dictates an explicit, safe, agent-operated sequence that stops after every mutation.

### Companion Helper Scripts

The upgrade skill ships with four bounded maintenance and helper scripts:

| Helper Script | Purpose and Operation |
| ------------- | --------------------- |
| `inspect-upgrade.mjs` | Inspects the running instance environment, version pin, and database schema compatibility prior to updates. [packages/daemon/test/openrig-upgrade-skill.test.ts:163-167]() |
| `backup-sqlite.mjs` | Takes a consistent backup of the local SQLite state database before migration actions. [packages/daemon/test/openrig-upgrade-skill.test.ts:163-167]() |
| `refresh-managed-plugin.mjs` | Re-seeds or refreshes managed plugin assets and core skills in user configuration paths. [packages/daemon/test/openrig-upgrade-skill.test.ts:163-167]() |
| `migrate-telemetry-state-0.5.9.mjs` | Performs structured data migration for telemetry state and legacy path layouts (e.g., shifting context logs and provider metrics into canonical state trees). [skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs:10-25]() |

### Migration State Machine (`migrate-telemetry-state-0.5.9.mjs`)

The `migrate-telemetry-state-0.5.9.mjs` script operates via explicit CLI flags and phased execution blocks:
1. **Read-only Plan**: Executed when no phase flag is passed; inspects target directories and outputs an inspection report [skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs:10-15]().
2. **`--apply-state`**: Prepares canonical roots, recovery files, and compatibility configurations. Creates protected recovery material (`preimage`) [skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs:18-22]().
3. **`--verify`**: Validates real paired canonical telemetry after activation [skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs:19-19]().
4. **`--apply-library`**: Finalizes the migration through non-destructive, verified library copies [skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs:20-20]().
5. **`--rollback <preimage>`**: Reverses helper-owned preparation and finalizer effects if verification fails [skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs:21-21]().

As enforced in `packages/daemon/test/openrig-upgrade-skill.test.ts`, post-upgrade seat inspections must read across all rigs on the host via `rig ps --nodes -A` rather than scoping narrowly to the current workspace, ensuring daemon-level upgrades verify all running seats [packages/daemon/test/openrig-upgrade-skill.test.ts:136-161]().

Sources: `packages/daemon/specs/agents/shared/skills/core/openrig-upgrade/SKILL.md`, `skills/_canonical/core/openrig-upgrade/SKILL.md`, `skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs` [skills/_canonical/core/openrig-upgrade/scripts/migrate-telemetry-state-0.5.9.mjs:1-50](), `packages/daemon/test/openrig-upgrade-skill.test.ts` [packages/daemon/test/openrig-upgrade-skill.test.ts:1-162]()

---

# Page: openrig-core Plugin and Hooks

# openrig-core Plugin and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/refocus-channel.md](docs/reference/refocus-channel.md)
- [packages/cli/src/commands/policy.ts](packages/cli/src/commands/policy.ts)
- [packages/cli/test/policy.test.ts](packages/cli/test/policy.test.ts)
- [packages/daemon/assets/plugins/openrig-core/README.md](packages/daemon/assets/plugins/openrig-core/README.md)
- [packages/daemon/assets/plugins/openrig-core/hooks/scripts/refocus.cjs](packages/daemon/assets/plugins/openrig-core/hooks/scripts/refocus.cjs)
- [packages/daemon/assets/plugins/openrig-core/skills/agent-operated-software/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/agent-operated-software/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/agent-operated-workflows/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/agent-operated-workflows/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/applying-a-permission-policy/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/applying-a-permission-policy/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/scripts/resolve-markdown.mjs](packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/scripts/resolve-markdown.mjs)
- [packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/refocusing/scripts/trace-to-root.py](packages/daemon/assets/plugins/openrig-core/skills/refocusing/scripts/trace-to-root.py)
- [packages/daemon/assets/plugins/openrig-core/skills/software-for-agents/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/software-for-agents/SKILL.md)
- [packages/daemon/specs/agents/shared/skills/core/openrig-skills/SKILL.md](packages/daemon/specs/agents/shared/skills/core/openrig-skills/SKILL.md)
- [packages/daemon/src/db/migrations/098_queue_transitions_qitem_id_order.ts](packages/daemon/src/db/migrations/098_queue_transitions_qitem_id_order.ts)
- [packages/daemon/src/domain/current-work.ts](packages/daemon/src/domain/current-work.ts)
- [packages/daemon/src/domain/plugin-discovery-service.ts](packages/daemon/src/domain/plugin-discovery-service.ts)
- [packages/daemon/src/domain/plugin-vendor-service.ts](packages/daemon/src/domain/plugin-vendor-service.ts)
- [packages/daemon/src/routes/plugins.ts](packages/daemon/src/routes/plugins.ts)
- [packages/daemon/test/openrig-core-plugin.test.ts](packages/daemon/test/openrig-core-plugin.test.ts)
- [packages/daemon/test/plugin-discovery-openrig-home-wiring.test.ts](packages/daemon/test/plugin-discovery-openrig-home-wiring.test.ts)
- [packages/daemon/test/plugin-discovery-service.test.ts](packages/daemon/test/plugin-discovery-service.test.ts)
- [packages/daemon/test/plugin-files-routes.test.ts](packages/daemon/test/plugin-files-routes.test.ts)
- [packages/daemon/test/plugin-vendor-exec-mode.test.ts](packages/daemon/test/plugin-vendor-exec-mode.test.ts)
- [packages/daemon/test/plugin-vendor-service.test.ts](packages/daemon/test/plugin-vendor-service.test.ts)
- [packages/daemon/test/plugins-routes.test.ts](packages/daemon/test/plugins-routes.test.ts)
- [packages/daemon/test/refocus-context-ref.test.ts](packages/daemon/test/refocus-context-ref.test.ts)
- [packages/daemon/test/rigs-global-skill.test.ts](packages/daemon/test/rigs-global-skill.test.ts)
- [packages/daemon/test/router-stub.test.ts](packages/daemon/test/router-stub.test.ts)
- [packages/test-system/evals/fixtures/skills/core/agent-startup-and-context-ingestion/content.md](packages/test-system/evals/fixtures/skills/core/agent-startup-and-context-ingestion/content.md)
- [packages/ui/src/components/specs/PluginDetailPage.tsx](packages/ui/src/components/specs/PluginDetailPage.tsx)
- [packages/ui/src/components/specs/PluginsIndexPage.tsx](packages/ui/src/components/specs/PluginsIndexPage.tsx)
- [packages/ui/src/components/specs/SkillDetailPage.tsx](packages/ui/src/components/specs/SkillDetailPage.tsx)
- [packages/ui/src/components/specs/SkillsIndexPage.tsx](packages/ui/src/components/specs/SkillsIndexPage.tsx)
- [packages/ui/src/components/specs/SpecsLibraryPage.tsx](packages/ui/src/components/specs/SpecsLibraryPage.tsx)
- [packages/ui/src/components/specs/SpecsTreeView.tsx](packages/ui/src/components/specs/SpecsTreeView.tsx)
- [packages/ui/src/hooks/useLibrarySkills.ts](packages/ui/src/hooks/useLibrarySkills.ts)
- [packages/ui/src/hooks/usePluginFiles.ts](packages/ui/src/hooks/usePluginFiles.ts)
- [packages/ui/src/hooks/usePlugins.ts](packages/ui/src/hooks/usePlugins.ts)
- [packages/ui/src/hooks/useSkillFiles.ts](packages/ui/src/hooks/useSkillFiles.ts)
- [packages/ui/test/library-page.test.tsx](packages/ui/test/library-page.test.tsx)
- [packages/ui/test/plugin-detail-page.test.tsx](packages/ui/test/plugin-detail-page.test.tsx)
- [packages/ui/test/slice-28-detail-pages.test.tsx](packages/ui/test/slice-28-detail-pages.test.tsx)
- [packages/ui/test/slice-28-index-pages.test.tsx](packages/ui/test/slice-28-index-pages.test.tsx)
- [packages/ui/test/specs-tree-view-sidebar.test.tsx](packages/ui/test/specs-tree-view-sidebar.test.tsx)
- [scripts/product-public-skills.generated.json](scripts/product-public-skills.generated.json)
- [scripts/skill-edge-layout.generated.json](scripts/skill-edge-layout.generated.json)
- [skills/README.md](skills/README.md)
- [skills/_canonical/core/openrig-skills/SKILL.md](skills/_canonical/core/openrig-skills/SKILL.md)

</details>



## Purpose and Scope

This page documents the `openrig-core` plugin architecture, bundled asset distribution, hook configurations for Claude Code and Codex runtimes, the refocus channel, the compaction-restore bridge, and the daemon's plugin discovery and vendoring service. The `openrig-core` plugin serves as the universal knowledge and execution-hook spine shipped across OpenRig agent seats.

Sources:
- `packages/daemon/assets/plugins/openrig-core/README.md:1-12` []()
- `packages/daemon/test/openrig-core-plugin.test.ts:1-14` []()

---

## 1. Bundled Plugin Assets and Dual Manifest Structure

The daemon vendors an offline baseline of the `openrig-core` plugin under `packages/daemon/assets/plugins/openrig-core/` [packages/daemon/test/openrig-core-plugin.test.ts:21-21](). It provides dual manifests to support both Claude Code (`.claude-plugin/plugin.json`) and Codex (`.codex-plugin/plugin.json`) runtimes from a unified source tree [packages/daemon/test/openrig-core-plugin.test.ts:64-67]().

Both manifests reference a shared skills subdirectory containing the Tier-A universal skill spine, such as `agent-operated-software`, `claude-compaction-restore`, `messaging-the-human`, `refocusing`, and `seat-continuity-and-handover` [packages/daemon/test/openrig-core-plugin.test.ts:35-52,107-111]().

```mermaid
graph TD
    A["PluginRoot: packages/daemon/assets/plugins/openrig-core"] --> B["ClaudeManifest: .claude-plugin/plugin.json"]
    A --> C["CodexManifest: .codex-plugin/plugin.json"]
    A --> D["SkillsDir: skills/"]
    A --> E["HooksDir: hooks/"]
    B -->|"pointsTo"| E
    C -->|"pointsTo"| E
    D --> F["TierASpineSkills: SKILL.md"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for plugin asset layout and manifests.*

Sources:
- `packages/daemon/test/openrig-core-plugin.test.ts:21-78` []()
- `packages/daemon/assets/plugins/openrig-core/README.md:15-27` []()

---

## 2. Claude and Codex Hook Configurations

Hooks coordinate agent lifecycle events, activity tracking, and compaction triggers. The plugin defines distinct configuration files for each runtime: `hooks/claude.json` and `hooks/codex.json` [packages/daemon/test/openrig-core-plugin.test.ts:91-103]().

The daemon settings store and CLI config store manage runtime-specific feature flags, such as `runtime.codex.hooks_enabled`, which dictates whether the daemon automatically enforces Codex hook registrations in `~/.codex/config.toml` during agent launch [packages/cli/src/config-store.ts:113-117](), [packages/daemon/src/domain/user-settings/settings-store.ts:140-145]().

Sources:
- `packages/cli/src/config-store.ts:113-117` []()
- `packages/daemon/src/domain/user-settings/settings-store.ts:140-145` []()
- `packages/daemon/test/openrig-core-plugin.test.ts:90-104` []()

---

## 3. Refocus Channel and Activity Tracking

The refocus channel operates as a post-compaction and on-demand continuity mechanism [packages/daemon/assets/plugins/openrig-core/README.md:10-13](). Implemented via helper scripts such as `hooks/scripts/refocus.cjs`, it ensures agents re-orient to the correct workspace topology and task trace after context compaction or session reset [packages/daemon/assets/plugins/openrig-core/README.md:7-13](). Refocusing never executes automatically at fresh session startup; it is strictly gated by compaction events or explicit operator/orchestrator requests [packages/daemon/assets/plugins/openrig-core/README.md:10-13]().

The execution logic inside `hooks/scripts/refocus.cjs` evaluates environment flags like `OPENRIG_REFOCUS_NOW`, transcript growth thresholds (`OPENRIG_REFOCUS_BYTES`), and invocation events (`UserPromptSubmit`, `Stop`, `PostCompact`) [packages/daemon/assets/plugins/openrig-core/hooks/scripts/refocus.cjs:16-36](). When triggered, it pulls orientation context using `rig context get` or local files, appending topological and work traces rendered via `skills/refocusing/scripts/trace-to-root.py` [packages/daemon/assets/plugins/openrig-core/hooks/scripts/refocus.cjs:46-97](), [packages/daemon/assets/plugins/openrig-core/skills/refocusing/scripts/trace-to-root.py:1-12]().

Sources:
- `packages/daemon/assets/plugins/openrig-core/README.md:7-13` []()
- `packages/daemon/assets/plugins/openrig-core/hooks/scripts/refocus.cjs:10-97` []()
- `docs/reference/refocus-channel.md:10-40` []()

---

## 4. Compaction Restore Bridge and Precompact Integration

For Claude Code seats, context usage is monitored against operator-configured thresholds (`policies.claude_compaction.*`) [packages/cli/src/config-store.ts:132-141](). When a seat crosses the threshold, `ClaudeCompactionEnforcer` orchestrates a two-phase compaction flow [packages/daemon/src/domain/claude-compaction-enforcer.ts:8-45]():
1. **Pre-Compaction Prep**: Sends an operator-authorized prompt asking the agent to record a mental-model restore map and write durable state [packages/daemon/src/domain/claude-compaction-enforcer.ts:35-40]() via `precompact-hook.mjs` [packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/scripts/precompact-hook.mjs:1-12]().
2. **Compaction Command**: Dispatches `/compact` with customized arguments [packages/daemon/src/domain/claude-compaction-enforcer.ts:114-120]() via `SessionTransport` [packages/daemon/src/domain/claude-compaction-enforcer.ts:1-2]().

```mermaid
graph TD
    A["ContextPressureTrigger: maybeAutoCompact"] -->|"exceedsThreshold"| B["ClaudeCompactionEnforcer: packages/daemon/src/domain/claude-compaction-enforcer.ts"]
    B -->|"sendPrepPrompt"| C["PrecompactHook: precompact-hook.mjs"]
    C -->|"writeSentinelAndMarker"| D["RestorePending: compaction/restore-pending/"]
    B -->|"dispatchCompact"| E["SessionTransport: send /compact"]
    E -->|"postCompactRestore"| F["RestoreBridge: compaction-restore-bridge.cjs"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Natural Language Space to Code Entity Space mapping for the Claude compaction and restoration bridge.*

Sources:
- `packages/daemon/src/domain/claude-compaction-enforcer.ts:8-60` []()
- `packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/scripts/precompact-hook.mjs:1-35` []()

---

## 5. Plugin Discovery, Vendoring and Distribution Service

The daemon resolves local plugin authority before attempting network synchronization [packages/daemon/assets/plugins/openrig-core/README.md:30-34](). The local vendoring lifecycle handles four distinct states:

| Installed State | Local Vendoring Behavior |
| --- | --- |
| Absent | Seed the bundled plugin from `assets/plugins/openrig-core/` [packages/daemon/assets/plugins/openrig-core/README.md:35-37]() |
| Older Manifest Version | Advance files from the newer bundled version [packages/daemon/assets/plugins/openrig-core/README.md:35-38]() |
| Equal Manifest Version | Preserve installed content; reconcile executable modes on byte-identical files [packages/daemon/assets/plugins/openrig-core/README.md:35-39]() |
| Newer Manifest Version | Preserve the installed copy [packages/daemon/assets/plugins/openrig-core/README.md:35-40]() |

After local resolution, the daemon attempts an optional five-second timeout fetch against the GitHub release endpoint for `openrig-core.tar.gz`, logging responses without overwriting valid local overrides [packages/daemon/assets/plugins/openrig-core/README.md:46-53]().

Furthermore, `PluginDiscoveryService` aggregates plugins by scanning multiple roots: `~/.openrig/plugins/`, runtime cache directories (`~/.claude/plugins/cache/`, `~/.codex/plugins/cache/`), and local project working directories (`rig-cwd`) [packages/daemon/src/domain/plugin-discovery-service.ts:11-40](). It parses manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`), counts shipped skills, and inspects agent references (`agent.yaml`) to establish consumer relationships [packages/daemon/src/domain/plugin-discovery-service.ts:70-156]().

Sources:
- `packages/daemon/assets/plugins/openrig-core/README.md:30-54` []()
- `packages/daemon/src/domain/plugin-discovery-service.ts:11-156` []()

---

# Page: Continuity and Context Compaction

# Continuity and Context Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/watchdog.ts](packages/cli/src/commands/watchdog.ts)
- [packages/cli/test/watchdog.test.ts](packages/cli/test/watchdog.test.ts)
- [packages/daemon/assets/continuity/apprentice-cutover.md](packages/daemon/assets/continuity/apprentice-cutover.md)
- [packages/daemon/assets/continuity/apprentice-prepare.md](packages/daemon/assets/continuity/apprentice-prepare.md)
- [packages/daemon/assets/plugins/openrig-core/.claude-plugin/plugin.json](packages/daemon/assets/plugins/openrig-core/.claude-plugin/plugin.json)
- [packages/daemon/assets/plugins/openrig-core/.codex-plugin/plugin.json](packages/daemon/assets/plugins/openrig-core/.codex-plugin/plugin.json)
- [packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/refocusing/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/refocusing/SKILL.md)
- [packages/daemon/src/db/migrations/064_projection_manifest.ts](packages/daemon/src/db/migrations/064_projection_manifest.ts)
- [packages/daemon/src/db/migrations/074_context_usage_watchdog.ts](packages/daemon/src/db/migrations/074_context_usage_watchdog.ts)
- [packages/daemon/src/domain/claude-compaction-enforcer.ts](packages/daemon/src/domain/claude-compaction-enforcer.ts)
- [packages/daemon/src/domain/conflict-detector.ts](packages/daemon/src/domain/conflict-detector.ts)
- [packages/daemon/src/domain/context-monitor.ts](packages/daemon/src/domain/context-monitor.ts)
- [packages/daemon/src/domain/continuity-policy-materializer.ts](packages/daemon/src/domain/continuity-policy-materializer.ts)
- [packages/daemon/src/domain/continuity-stack-packets.ts](packages/daemon/src/domain/continuity-stack-packets.ts)
- [packages/daemon/src/domain/projection-manifest-store.ts](packages/daemon/src/domain/projection-manifest-store.ts)
- [packages/daemon/src/domain/projection-planner.ts](packages/daemon/src/domain/projection-planner.ts)
- [packages/daemon/src/routes/compaction.ts](packages/daemon/src/routes/compaction.ts)
- [packages/daemon/test/claude-compaction-enforcer.test.ts](packages/daemon/test/claude-compaction-enforcer.test.ts)
- [packages/daemon/test/codex-skill-projection.test.ts](packages/daemon/test/codex-skill-projection.test.ts)
- [packages/daemon/test/compaction-drain-readiness.test.ts](packages/daemon/test/compaction-drain-readiness.test.ts)
- [packages/daemon/test/compaction-preparation.test.ts](packages/daemon/test/compaction-preparation.test.ts)
- [packages/daemon/test/compaction-routes.test.ts](packages/daemon/test/compaction-routes.test.ts)
- [packages/daemon/test/conflict-detector-discrimination.test.ts](packages/daemon/test/conflict-detector-discrimination.test.ts)
- [packages/daemon/test/context-monitor.test.ts](packages/daemon/test/context-monitor.test.ts)
- [packages/daemon/test/context-usage-watchdog.test.ts](packages/daemon/test/context-usage-watchdog.test.ts)
- [packages/daemon/test/continuity-observer-contract.test.ts](packages/daemon/test/continuity-observer-contract.test.ts)
- [packages/daemon/test/continuity-policy-materializer.test.ts](packages/daemon/test/continuity-policy-materializer.test.ts)
- [packages/daemon/test/continuity-role-guidance.test.ts](packages/daemon/test/continuity-role-guidance.test.ts)
- [packages/daemon/test/continuity-stack-packets.test.ts](packages/daemon/test/continuity-stack-packets.test.ts)
- [packages/daemon/test/projection-manifest-store.test.ts](packages/daemon/test/projection-manifest-store.test.ts)
- [packages/daemon/test/projection-manifest-wiring.test.ts](packages/daemon/test/projection-manifest-wiring.test.ts)
- [packages/daemon/test/projection-planner.test.ts](packages/daemon/test/projection-planner.test.ts)
- [packages/daemon/test/projection-protect.test.ts](packages/daemon/test/projection-protect.test.ts)
- [packages/daemon/test/refocus-managed-result.test.ts](packages/daemon/test/refocus-managed-result.test.ts)

</details>



## Purpose and Scope

This page details the implementation of agent continuity preservation, context monitoring, automated Claude compaction enforcement, workspace projection planning, and policy materialization within OpenRig. It covers settings policy structures, execution flow of the `ClaudeCompactionEnforcer` [`packages/daemon/src/domain/claude-compaction-enforcer.ts:7-45`](), context usage thresholds, the `ContextMonitor` poll loop [`packages/daemon/src/domain/context-monitor.ts:45-75`](), continuity stack packets, compaction routes [`packages/daemon/src/routes/compaction.ts:21-46`](), and the `planProjection` engine that maps resource specifications to runtime environments `[packages/daemon/src/domain/projection-planner.ts:87-95]()`.

Sources: `[packages/daemon/src/domain/claude-compaction-enforcer.ts:7-45]`, `[packages/daemon/src/domain/context-monitor.ts:45-75]`, `[packages/daemon/src/routes/compaction.ts:21-46]`, `[packages/daemon/src/domain/projection-planner.ts:87-95]()`

---

## 1. Claude Compaction Enforcer and Settings Policies

The Claude auto-compaction feature is governed by operator-configurable settings (`policies.claude_compaction.*`) stored in the shared configuration backend and synchronized between the CLI and daemon settings stores `[packages/daemon/src/domain/user-settings/settings-store.ts:1-12]()`.

The `ClaudeCompactionEnforcer` (`[packages/daemon/src/domain/claude-compaction-enforcer.ts:7-45]()`) evaluates per-seat context utilization against configured thresholds. It enforces a strict defensive protocol:
1. **Opt-in Default-Off**: `enabled=false` prevents all automated triggers, verified by regression gate `HG-5` `[packages/daemon/test/claude-compaction-enforcer.test.ts:7-8]()`.
2. **Runtime Filtering**: Automatically restricts execution to seats where `runtime === "claude-code"`.
3. **Pre-Compaction Preparation**: The first threshold crossing triggers an operator-authorized normal user prompt instructing the model to load the restore skill and record a mental-model restore map before `/compact` is issued `[packages/daemon/src/domain/claude-compaction-enforcer.ts:33-39]()`.
4. **Deduplication and Re-arm**: Enforces a time-based deduplication window (`DEDUP_WINDOW_MS_DEFAULT`) and requires context usage to fall below the threshold before re-arming for subsequent compaction events `[packages/daemon/src/domain/claude-compaction-enforcer.ts:25-32]()`.

Manual triggers are exposed via the daemon route `POST /api/compaction/trigger` (`[packages/daemon/src/routes/compaction.ts:25-116]()`), which drives the same guided compaction lifecycle as the automated policy on demand.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Operator Threshold Policy"] --> B["Claude Code High Usage Event"]
        B --> C["Pre-Compaction Prep Prompt Delivery"]
        C --> D["Managed /compact Execution"]
    end

    subgraph "Code Entity Space"
        E["SettingsStore"] --> F["ClaudeCompactionEnforcer::maybeAutoCompact"]
        F --> G["SessionTransport::send"]
        G --> H["compactionRoutes"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Figure 1: Mapping natural-language compaction policies to underlying OpenRig domain classes and transport mechanisms.*

Sources: `[packages/daemon/src/domain/user-settings/settings-store.ts:1-12]`, `[packages/daemon/src/domain/claude-compaction-enforcer.ts:7-45]`, `[packages/daemon/src/routes/compaction.ts:25-116]`, `[packages/daemon/test/claude-compaction-enforcer.test.ts:7-8]()`

---

## 2. Context Usage Watchdog and Thresholds

The context usage watchdog tracks token pressure across active sessions and coordinates with the durable watchdog subsystem (`WatchdogPolicyEngine`, `WatchdogJobsRepository`) `[packages/daemon/test/context-usage-watchdog.test.ts:23-25]()`. 

The `ContextMonitor` (`[packages/daemon/src/domain/context-monitor.ts:45-75]()`) periodically polls active managed sessions (`pollOnce`), reads sidecar telemetry or rollout files, and persists observations to `ContextUsageStore` and `UsageSamplesStore` `[packages/daemon/src/domain/context-monitor.ts:78-132]()`. When a session's monitored transcript or resource file crosses configured byte or percentage limits, the engine evaluates bound jobs and triggers corrective workflows or continuity depositions `[packages/daemon/test/context-usage-watchdog.test.ts:135-152]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Context Pressure Watchdog"] --> NL2["Transcript Size Exceeded"]
        NL2 --> NL3["Trigger Continuity Policy"]
    end

    subgraph "Code Entity Space"
        CE1["ContextMonitor::runPoll"] --> CE2["WatchdogPolicyEngine::evaluate"]
        CE2 --> CE3["WatchdogJobsRepository::getByIdOrThrow"]
        CE3 --> CE4["EventBus::emit"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    NL4 -.-> CE4
```
*Figure 2: Watchdog architecture linking high-level context monitoring to database-backed policy evaluation.*

Sources: `[packages/daemon/src/domain/context-monitor.ts:45-132]`, `[packages/daemon/test/context-usage-watchdog.test.ts:23-152]()`

---

## 3. Continuity Stack Packets and Materializer

When compaction occurs, OpenRig utilizes containerized skill scripts and stack packets to bridge pre-compaction state with post-compaction restoration (`[packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/SKILL.md:14-25]()`). 

The continuity policy materializer (`[packages/daemon/src/domain/continuity-policy-materializer.ts:33-54]()`) automatically provisions calibrated watchdog jobs (`prepare` and `cutover` rungs) based on the chosen compaction strategy (`managed-compaction` or `apprentice-handover`). It calculates threshold bytes using a calibrated token density (defaulting to dense session limits around `153,000` tokens/MB) `[packages/daemon/src/domain/continuity-policy-materializer.ts:20-24]()`.

Restored seats adhere to tiered reading lists defined in the `claude-compaction-restore` skill, reading the exact JSONL transcript line ranges, restore maps, and session recaps rather than ingesting entire raw transcripts `[packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/SKILL.md:49-73]()`.

Sources: `[packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/SKILL.md:14-73]`, `[packages/daemon/src/domain/continuity-policy-materializer.ts:20-54]()`

---

## 4. Projection Planner

The projection planner (`[packages/daemon/src/domain/projection-planner.ts:87-95]()`) compiles a node's resource configuration (`ResolvedNodeConfig`) into an effective file-system projection plan (`ProjectionPlan`). It classifies target resource paths to prevent destructive overwrites and handle shared state safely `[packages/daemon/src/domain/projection-planner.ts:13-39]()`.

### Projection Classifications
- `safe_projection`: Target path is unpopulated or matches expected states `[packages/daemon/src/domain/projection-planner.ts:14]()`.
- `managed_merge`: Resource is merged via managed blocks or append rules `[packages/daemon/src/domain/projection-planner.ts:15]()`.
- `hash_conflict`: Target file contents diverge unexpectedly from the source `[packages/daemon/src/domain/projection-planner.ts:16]()`.
- `stale_overwrite`: Target matches the projector's last known write, but source specifications have advanced `[packages/daemon/src/domain/projection-planner.ts:19]()`.
- `operator_conflict`: Target has diverged from both the projector's record and the source, requiring manual intervention `[packages/daemon/src/domain/projection-planner.ts:20]()`.

Sources: `[packages/daemon/src/domain/projection-planner.ts:12-50]`, `[packages/daemon/src/domain/projection-planner.ts:87-95]()`

---

# Page: CLI (`rig`)

# CLI (`rig`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [context7.json](context7.json)
- [docs/as-built/cli-reference.md](docs/as-built/cli-reference.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/heartbeat.ts](packages/cli/src/commands/heartbeat.ts)
- [packages/cli/src/commands/tui.ts](packages/cli/src/commands/tui.ts)
- [packages/cli/src/front-door.ts](packages/cli/src/front-door.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/version.ts](packages/cli/src/version.ts)
- [packages/cli/test/front-door.test.ts](packages/cli/test/front-door.test.ts)
- [packages/cli/test/heartbeat.test.ts](packages/cli/test/heartbeat.test.ts)
- [packages/cli/test/index.test.ts](packages/cli/test/index.test.ts)
- [packages/daemon/package.json](packages/daemon/package.json)
- [packages/daemon/src/domain/applied-launch-observation-store.ts](packages/daemon/src/domain/applied-launch-observation-store.ts)
- [packages/daemon/src/domain/permission-drift-observer.ts](packages/daemon/src/domain/permission-drift-observer.ts)
- [packages/daemon/test/applied-launch-observation-store.test.ts](packages/daemon/test/applied-launch-observation-store.test.ts)
- [packages/daemon/test/permission-drift-observer.test.ts](packages/daemon/test/permission-drift-observer.test.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [scripts/check-first-run-references.mjs](scripts/check-first-run-references.mjs)
- [scripts/check-first-run-references.test.mjs](scripts/check-first-run-references.test.mjs)

</details>



The CLI package (`packages/cli`) serves as the primary local control interface for OpenRig, exposing command-line verbs, TUI invocation, and HTTP client communication with the OpenRig daemon [docs/as-built/cli-reference.md:1-127] [packages/cli/src/index.ts:1-92]. It handles program initialization via `Commander.js` [packages/cli/src/index.ts:1-3], interactive TTY routing through the front door [packages/cli/src/front-door.ts:1-12], and remote execution across managed topologies.

Sources: `docs/as-built/cli-reference.md:1-127` [docs/as-built/cli-reference.md:1-127]`, `packages/cli/src/index.ts:1-92` [packages/cli/src/index.ts:1-92]`, `packages/cli/src/front-door.ts:1-12` [packages/cli/src/front-door.ts:1-12]()

---

## Program Architecture and Front Door

The CLI entry point [packages/cli/src/index.ts:1-1] constructs the main Commander program [packages/cli/src/index.ts:2-2], registering dozens of subcommands ranging from lifecycle management (`start`, `stop`, `daemon`) to execution (`up`, `down`, `bind`) and discovery [docs/as-built/cli-reference.md:51-76]. 

When invoked without arguments, the bare `rig` command triggers a TTY-aware front door [packages/cli/src/front-door.ts:1-12]. This mechanism evaluates both `stdin` and `stdout` streams; if either is redirected or piped, ownership is declined and the CLI falls back to printing usage instructions immediately without hanging scripts [packages/cli/src/front-door.ts:70-80]. Otherwise, it probes daemon health and routes the operator into the terminal user interface or crash-cart cockpit [packages/cli/src/front-door.ts:108-124].

Title: CLI Front-Door and Program Wiring Architecture
```mermaid
graph TD
    UserInput["User Invokes CLI"] --> Entry["packages/cli/src/index.ts"]
    Entry --> Commander["Command (commander)"]
    Commander --> BareCheck{"Bare 'rig' invocation?"}
    BareCheck -- "Yes (TTY Active)" --> FrontDoor["front-door.ts runFrontDoor()"]
    BareCheck -- "No / Subcommand" --> Subcommand["Execute Registered Command Action"]
    FrontDoor --> TTYCheck{"Streams are TTY?"}
    TTYCheck -- "Piped / Redirected" --> Fallback["Fast Usage Print & Exit"]
    TTYCheck -- "Both TTY" --> Probe["front-door.ts probeFrontDoor()"]
    Probe --> TUI["Launch TUI / packages/tui"]
```
Sources: `packages/cli/src/index.ts:1-92` [packages/cli/src/index.ts:1-92]`, `packages/cli/src/front-door.ts:1-155` [packages/cli/src/front-door.ts:1-155]()

---

## Subsystem Overview and Child Navigation

The CLI package is organized around command groups that map directly to daemon capabilities, remote HTTP endpoints, and local storage state [docs/as-built/cli-reference.md:51-76]. 

Title: CLI Verb Dispatch and Daemon Routing Architecture
```mermaid
graph LR
    CLI["CLI Binary (rig)"] --> CmdSurface["Command Surface (8.1)"]
    CLI --> Lifecycle["Daemon Lifecycle (8.2)"]
    CLI --> Introspection["Introspection Verbs (8.3)"]
    CLI --> ConfigSettings["Config & Settings (8.4)"]
    CLI --> DiscoveryClaim["Discovery & Binding (8.5)"]
    
    CmdSurface --> DaemonClient["DaemonClient HTTP Client"]
    Lifecycle --> DaemonProcess["Background Daemon Process"]
    Introspection --> PsWhoami["ps, whoami, health Endpoints"]
    ConfigSettings --> ConfigStore["ConfigStore & SettingsStore"]
    DiscoveryClaim --> ClaimService["Claim & Topology Converge"]
```
Sources: `docs/as-built/cli-reference.md:51-76` [docs/as-built/cli-reference.md:51-76]`, `packages/cli/src/index.ts:93-148` [packages/cli/src/index.ts:93-148]()

---

### 8.1 Command Surface and Daemon Client

The command surface establishes how Commander parses options, manages binary wrappers, handles network errors, and formats outputs for human operators or automated agents (`--json`) [docs/as-built/cli-reference.md:30-50]. The embedded `DaemonClient` manages HTTP communication, injecting required authentication headers and formatting requests to the Hono daemon [packages/cli/src/front-door.ts:17-21]. 

For deep technical details on argument registration, bin-wrapper logic, and TTY routing, see [Command Surface and Daemon Client](#8.1).

Sources: `docs/as-built/cli-reference.md:30-50` [docs/as-built/cli-reference.md:30-50]`, `packages/cli/src/index.ts:1-92` [packages/cli/src/index.ts:1-92]`, `packages/cli/src/front-door.ts:17-21` [packages/cli/src/front-door.ts:17-21]()

---

### 8.2 Daemon Lifecycle Commands

Verbs such as `rig start`, `rig daemon`, and `rig stop` manage the background lifecycle of the local OpenRig control plane. These commands govern start locks, bind provenance, process identification files, and graceful shutdown outcomes.

For deep technical details on daemon initialization and process coordination, see [Daemon Lifecycle Commands](#8.2).

Sources: `packages/cli/src/index.ts:5-5` [packages/cli/src/index.ts:5-5]`, `packages/cli/src/index.ts:46-46` [packages/cli/src/index.ts:46-46]()

---

### 8.3 Introspection Verbs: `ps`, `whoami`, `status`, `health`

Introspection verbs query the state of running seats, nodes, and daemon health. Commands like `rig ps` project compact seat summaries, while `whoami` inspects the active agent session context, and `health` diagnoses upstream connection or container faults [docs/as-built/cli-reference.md:66-75].

For deep technical details on introspection projections and diagnostics, see [Introspection Verbs: ps, whoami, status, health](#8.3).

Sources: `docs/as-built/cli-reference.md:66-75` [docs/as-built/cli-reference.md:66-75]`, `packages/cli/src/index.ts:28-28` [packages/cli/src/index.ts:28-28]`, `packages/cli/src/index.ts:56-57` [packages/cli/src/index.ts:56-57]`, `packages/cli/src/index.ts:73-73` [packages/cli/src/index.ts:73-73]()

---

### 8.4 Config and Settings

The `rig config` verb and settings commands interact with local configuration storage. They manage precedence rules between `ConfigStore` and `SettingsStore`, validate keys, and maintain UI settings parity.

For deep technical details on configuration hierarchies and storage precedence, see [Config and Settings](#8.4).

Sources: `packages/cli/src/index.ts:50-50` [packages/cli/src/index.ts:50-50]()

---

### 8.5 Discovery, Claim and Binding

Discovery and binding commands (`rig discover`, `rig bind`, `rig claim`) orchestrate peer discovery, session reconciliation, and topology convergence. They interface with the daemon's claim service to map unassigned workloads to available seats [docs/as-built/cli-reference.md:67-73].

For deep technical details on discovery overlays and binding convergence, see [Discovery, Claim and Binding](#8.5).

Sources: `docs/as-built/cli-reference.md:67-73` [docs/as-built/cli-reference.md:67-73]`, `packages/cli/src/index.ts:17-19` [packages/cli/src/index.ts:17-19]`, `packages/cli/src/index.ts:62-62` [packages/cli/src/index.ts:62-62]`, `packages/cli/src/index.ts:74-75` [packages/cli/src/index.ts:74-75]()

---

# Page: Command Surface and Daemon Client

# Command Surface and Daemon Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/client.ts](packages/cli/src/client.ts)
- [packages/cli/src/commands/chatroom.ts](packages/cli/src/commands/chatroom.ts)
- [packages/cli/src/commands/heartbeat.ts](packages/cli/src/commands/heartbeat.ts)
- [packages/cli/src/commands/tui.ts](packages/cli/src/commands/tui.ts)
- [packages/cli/src/fetch-with-timeout.ts](packages/cli/src/fetch-with-timeout.ts)
- [packages/cli/src/front-door.ts](packages/cli/src/front-door.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/mcp-server.ts](packages/cli/src/mcp-server.ts)
- [packages/cli/src/version.ts](packages/cli/src/version.ts)
- [packages/cli/test/chatroom.test.ts](packages/cli/test/chatroom.test.ts)
- [packages/cli/test/client-body-timeout.test.ts](packages/cli/test/client-body-timeout.test.ts)
- [packages/cli/test/client.test.ts](packages/cli/test/client.test.ts)
- [packages/cli/test/fetch-with-timeout.test.ts](packages/cli/test/fetch-with-timeout.test.ts)
- [packages/cli/test/front-door.test.ts](packages/cli/test/front-door.test.ts)
- [packages/cli/test/heartbeat.test.ts](packages/cli/test/heartbeat.test.ts)
- [packages/cli/test/index.test.ts](packages/cli/test/index.test.ts)
- [packages/cli/test/mcp-server.test.ts](packages/cli/test/mcp-server.test.ts)
- [packages/daemon/src/db/migrations/016_chat_messages.ts](packages/daemon/src/db/migrations/016_chat_messages.ts)
- [packages/daemon/src/domain/applied-launch-observation-store.ts](packages/daemon/src/domain/applied-launch-observation-store.ts)
- [packages/daemon/src/domain/chat-repository.ts](packages/daemon/src/domain/chat-repository.ts)
- [packages/daemon/src/domain/permission-drift-observer.ts](packages/daemon/src/domain/permission-drift-observer.ts)
- [packages/daemon/src/routes/chat.ts](packages/daemon/src/routes/chat.ts)
- [packages/daemon/test/applied-launch-observation-store.test.ts](packages/daemon/test/applied-launch-observation-store.test.ts)
- [packages/daemon/test/chat-repository.test.ts](packages/daemon/test/chat-repository.test.ts)
- [packages/daemon/test/chat-routes.test.ts](packages/daemon/test/chat-routes.test.ts)
- [packages/daemon/test/permission-drift-observer.test.ts](packages/daemon/test/permission-drift-observer.test.ts)

</details>



## Purpose and Scope
This page details the implementation of the `rig` CLI package architecture (`packages/cli`), focusing on command surface construction via `createProgram` registration [packages/cli/src/index.ts:95-147](), the native bin-wrapper execution model, front-door TTY routing [packages/cli/src/front-door.ts:1-152](), the `DaemonClient` HTTP subsystem with secure sender-identity provenance (`senderIdentityHeaders`) [packages/cli/src/client.ts:24-33](), and response-integrity error handling (`DaemonConnectionError`, `DaemonTimeoutError`, `DaemonResponseError`) [packages/cli/src/client.ts:68-108]().

---

## 1. CLI Package Architecture and Program Registration (`createProgram`)
The CLI entry point coordinates command-line execution, argument parsing via Commander, and dependency wiring across all subcommands. Program initialization is structured around dependency interfaces like `ProgramDeps` [packages/cli/src/index.ts:95-147]() which inject runtime factories, daemon lifecycle helpers, and status dependencies.

```mermaid
graph TD
  A["CLIInvocation"] --> B["BinWrapperCheck"]
  B --> C["createProgram"]
  C --> D["RegisterCommands"]
  D --> E["CommanderCommandParser"]
  E --> F["CommandExecution"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `packages/cli/src/index.ts`, `packages/cli/src/bin-wrapper.ts`*

---

## 2. Front-Door TTY Routing and Cockpit Bootstrapping
Invoking bare `rig` (with no arguments) engages the front-door TTY router (`packages/cli/src/front-door.ts`) [packages/cli/src/front-door.ts:1-152](). 

The router checks both `stdin` and `stdout` TTY statuses. If either stream is redirected or piped, front-door ownership is bypassed, falling through to Commander's standard command line usage path (`echo x | rig` never hangs) [packages/cli/src/front-door.ts:3-11](). When invoked inside an interactive TTY, `probeFrontDoor` evaluates daemon connectivity, session identity, and permission drift before launching mission control or the crash-cart cockpit [packages/cli/src/front-door.ts:108-154](). TUI bundle paths are resolved monorepo-first with a fallback to npm-installed distributions via `resolveTuiPath` [packages/cli/src/front-door.ts:65-76]().

```mermaid
graph TD
  A["BareRigInvocation"] --> B["probeFrontDoor"]
  B --> C{"TerminalTTYCheck"}
  C -->|PipedOrRedirected| D["CommanderUsagePath"]
  C -->|InteractiveTTY| E["resolveTuiPath"]
  E --> F["LaunchMissionControlTUI"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `packages/cli/src/front-door.ts`*

---

## 3. Daemon Client, Sender Provenance, and Request Headers
The `DaemonClient` class (`packages/cli/src/client.ts`) manages communication with the Hono daemon HTTP API [packages/cli/src/client.ts:155-339](). 

### Sender Identity Provenance (P18)
To prevent callers from forging authorship by injecting request body claims, `senderIdentityHeaders()` extracts the caller's seat identity strictly from environment variables (`OPENRIG_SESSION_NAME` or `RIGGED_SESSION_NAME`) [packages/cli/src/client.ts:24-33](). The header `X-OpenRig-Session` (`SENDER_IDENTITY_HEADER`) is stamped automatically at the transport chokepoint on every request [packages/cli/src/client.ts:13-15]().

```mermaid
graph LR
  A["Environment OPENRIG_SESSION_NAME"] --> B["senderIdentityHeaders"]
  B -->|Stamps X-OpenRig-Session| C["DaemonClient.fetch"]
  C --> D["Daemon HTTP API"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `packages/cli/src/client.ts`*

### Terminal Token and Remote Clients
- **Terminal Token Resolution**: `resolveTerminalToken()` inspects `OPENRIG_TERMINAL_BEARER_TOKEN` or falls back to reading `~/.openrig/terminal-token` for authenticated requests [packages/cli/src/client.ts:47-58]().
- **Remote Daemons**: `remoteDaemonClient()` configures instances targeting remote hosts, carrying host identity provenance [packages/cli/src/client.ts:36-45]().

---

## 4. Error Handling and Response-Integrity Contract
CLI error handling unifies daemon failures, Commander parsing errors, and exit codes.

### Three Failure Classes
The client layer distinguishes three typed error classes to prevent daemon saturation symptoms from being misreported as a dead daemon:
1. **`DaemonResponseError`**: The daemon replied with an unparseable or truncated body (HTTP status retained) [packages/cli/src/client.ts:99-108]().
2. **`DaemonTimeoutError`**: The request timed out before reaching a reply [packages/cli/src/client.ts:86-91]().
3. **`DaemonConnectionError`**: Connection refused / network failure [packages/cli/src/client.ts:68-79]().

```mermaid
graph TD
  A["ClientRequest"] --> B{"ErrorCaught"}
  B -->|UnparseableBody| C["DaemonResponseError"]
  B -->|Timeout| D["DaemonTimeoutError"]
  B -->|ConnectionRefused| E["DaemonConnectionError"]
  C --> F["ErrorHandlingPipeline"]
  D --> F
  E --> F

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `packages/cli/src/client.ts`*

---

# Page: Daemon Lifecycle Commands

# Daemon Lifecycle Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/daemon.ts](packages/cli/src/commands/daemon.ts)
- [packages/cli/src/commands/start.ts](packages/cli/src/commands/start.ts)
- [packages/cli/src/daemon-lifecycle.ts](packages/cli/src/daemon-lifecycle.ts)
- [packages/cli/src/daemon-start-lock.ts](packages/cli/src/daemon-start-lock.ts)
- [packages/cli/test/daemon-bind-provenance.test.ts](packages/cli/test/daemon-bind-provenance.test.ts)
- [packages/cli/test/daemon-lifecycle.test.ts](packages/cli/test/daemon-lifecycle.test.ts)
- [packages/cli/test/daemon-start-identity.test.ts](packages/cli/test/daemon-start-identity.test.ts)
- [packages/cli/test/daemon-stop-outcome.test.ts](packages/cli/test/daemon-stop-outcome.test.ts)
- [packages/cli/test/start-kernel-evidence.test.ts](packages/cli/test/start-kernel-evidence.test.ts)
- [packages/cli/test/start.test.ts](packages/cli/test/start.test.ts)
- [packages/daemon/src/daemon-shutdown.ts](packages/daemon/src/daemon-shutdown.ts)
- [packages/daemon/src/domain/bind-plan.ts](packages/daemon/src/domain/bind-plan.ts)
- [packages/daemon/src/domain/event-loop-monitor.ts](packages/daemon/src/domain/event-loop-monitor.ts)
- [packages/daemon/src/domain/request-phase-observer.ts](packages/daemon/src/domain/request-phase-observer.ts)
- [packages/daemon/src/domain/route-timing-recorder.ts](packages/daemon/src/domain/route-timing-recorder.ts)
- [packages/daemon/src/domain/slow-op-recorder.ts](packages/daemon/src/domain/slow-op-recorder.ts)
- [packages/daemon/test/activity-rejects.test.ts](packages/daemon/test/activity-rejects.test.ts)
- [packages/daemon/test/activity-taxonomy.test.ts](packages/daemon/test/activity-taxonomy.test.ts)
- [packages/daemon/test/bind-plan.test.ts](packages/daemon/test/bind-plan.test.ts)
- [packages/daemon/test/daemon-shutdown.test.ts](packages/daemon/test/daemon-shutdown.test.ts)
- [packages/daemon/test/event-loop-health-server.test.ts](packages/daemon/test/event-loop-health-server.test.ts)
- [packages/daemon/test/fixtures/shutdown-child.mjs](packages/daemon/test/fixtures/shutdown-child.mjs)
- [packages/daemon/test/fixtures/shutdown-loader.mjs](packages/daemon/test/fixtures/shutdown-loader.mjs)
- [packages/daemon/test/index.test.ts](packages/daemon/test/index.test.ts)
- [packages/daemon/test/queue-cross-host-br1.test.ts](packages/daemon/test/queue-cross-host-br1.test.ts)
- [packages/daemon/test/session-transport-stage-timing.test.ts](packages/daemon/test/session-transport-stage-timing.test.ts)
- [packages/daemon/test/slow-op-recorder-shutdown.test.ts](packages/daemon/test/slow-op-recorder-shutdown.test.ts)
- [packages/daemon/test/slow-op-recorder.test.ts](packages/daemon/test/slow-op-recorder.test.ts)
- [packages/daemon/test/startup-wiring-pins.test.ts](packages/daemon/test/startup-wiring-pins.test.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of OpenRig's daemon lifecycle management surfaces: `rig start`, `rig daemon start`, `rig daemon stop`, and associated operational guarantees. It covers exclusive start locking (`acquireDaemonStartLock`), bind provenance resolution (`S20`), child process identity verification across multi-interface listeners, and structured shutdown outcomes (`DAEMON_SHUTDOWN_RECEIPT`).

Sources: `packages/cli/src/commands/daemon.ts:1-158`, `packages/cli/src/commands/start.ts:1-182`, `packages/cli/src/daemon-lifecycle.ts:1-159`

---

## 1. Exclusive Start Locking and Pre-Flight Reservation

To prevent split-brain background processes and race conditions during concurrent startup invocations, OpenRig uses an exclusive file-based locking mechanism managed by `acquireDaemonStartLock` [packages/cli/src/daemon-start-lock.ts:1-45] (`daemon-start.lock`).

### Lock Acquisition Data Flow

When `rig daemon start` runs via `daemonCommand` [packages/cli/src/commands/daemon.ts:138-158], it attempts to create `daemon-start.lock` inside `OPENRIG_DIR` with exclusive permissions (`wx`, mode `0o600`).

Figure 1: Exclusive Start Lock State Machine bridging CLI invocation to file descriptor operations.
```mermaid
graph TD
    A["rig daemon start"] --> B["acquireDaemonStartLock(OPENRIG_DIR)"]
    B --> C{{"fs.openSync('daemon-start.lock', 'wx', 0o600)"}}
    C -- "EEXIST Error" --> D["Throw Startup Reserved Error (No Child Spawned)"]
    C -- "Success (FD Acquired)" --> E["Write launcherPid + startedAt"]
    E --> F["spawn(cmd, args, opts)"]
    F --> G["recordChild(child.pid)"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `packages/cli/src/daemon-start-lock.ts:1-45`, `packages/cli/src/commands/daemon.ts:1-158`

---

## 2. Bind Provenance and Network Interface Resolution (`S20`)

A critical architectural hardening (`S20`) separates dedicated bind intent from overloaded client routing environment variables [packages/cli/test/daemon-bind-provenance.test.ts:1-61]. Managed environments often inject `OPENRIG_HOST` or `RIGGED_HOST` for client-side tool routing. OpenRig ensures these routing variables are never conflated with daemon binding policy.

### Bind Plan Resolution Logic

The bind intention resolver (`resolveBindIntent`) evaluates inputs according to explicit precedence rules [packages/cli/test/daemon-bind-provenance.test.ts:39-61]:

| Input Source | Evaluated Property | Resulting Mode | Bound Hosts | Provenance Handling |
| :--- | :--- | :--- | :--- | :--- |
| `OPENRIG_BIND_HOST` / `--host` | Present (Non-empty) | `explicit` | `[bindHost]` | Honored as single-bind opt-in [packages/cli/test/daemon-bind-provenance.test.ts:31-36]. |
| `OPENRIG_HOST` / `RIGGED_HOST` | Present | *Ignored for bind* | Loopback + Tailscale (if present) | Scrubbed from daemon environment [packages/cli/test/daemon-bind-provenance.test.ts:10-19]. |
| *None* | Absent, Tailscale IP found | `default` | `["127.0.0.1", tailscaleIp]` | Multi-bind auto-discovery. |
| *None* | Absent, No Tailscale | `default` | `["127.0.0.1"]` | Loopback-only fallback. |

Figure 2: Bind Provenance Code Entity Flow separating explicit configuration from routing environment contamination.
```mermaid
graph TD
    A["resolveBindIntent(input)"] --> B{{"input.flagHost / envBindHost present?"}}
    B -- "Yes (Explicit Opt-in)" --> C["Mode: explicit, host: flagHost"]
    B -- "No" --> D{{"configSource === 'file'?"}}
    D -- "Yes" --> E["Mode: explicit, host: configHost"]
    D -- "No" --> F["Mode: default, host: undefined"]
    C -. "buildDaemonEnv()" .-> G["Scrub inherited OPENRIG_HOST / RIGGED_HOST"]
    E -. "buildDaemonEnv()" .-> G
    F -. "buildDaemonEnv()" .-> G

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `packages/cli/src/daemon-lifecycle.ts:1-159`, `packages/cli/test/daemon-bind-provenance.test.ts:1-141`

---

## 3. Child-Bound Startup and Identity Verification

Once the daemon process is spawned in detached mode, `startDaemon` enters a verification loop [packages/cli/test/daemon-lifecycle.test.ts:1-173]. It waits for health endpoints to respond across all required bind addresses and cross-checks process identity PIDs.

### Identity and Listener Verification
1. **Health Probing**: Periodically requests `/healthz` using `fetch` wrappers [packages/cli/src/commands/daemon.ts:96-104].
2. **PID Matching**: Validates that the PID returned in the JSON response of `/healthz` matches the spawned child process `PID` exactly [packages/cli/test/daemon-lifecycle.test.ts:162-173].
3. **Multi-Interface Completeness**: Via `verifyRequiredListeners`, every required listener must independently verify the correct bind configuration [packages/cli/test/daemon-bind-provenance.test.ts:71-135].
4. **State Publication**: Upon successful validation across all listeners, `daemon.json` (`STATE_FILE`) is atomically written with `pid`, `port`, `host`, `db`, and `startedAt` [packages/cli/src/daemon-lifecycle.ts:20-26].

Sources: `packages/cli/src/daemon-lifecycle.ts:1-159`, `packages/cli/test/daemon-lifecycle.test.ts:1-173`, `packages/cli/test/daemon-bind-provenance.test.ts:71-135`

---

## 4. Daemon Stop, Drainage, and Shutdown Outcomes

Stopping the daemon via `rig daemon stop` (`stopDaemon`) initiates a structured shutdown sequence. It reads the active record from `state/daemon.json`, dispatches a `SIGTERM` signal to the recorded PID, and inspects the resulting shutdown receipt (`daemon-shutdown.json`) [packages/cli/src/daemon-lifecycle.ts:7-7].

### Shutdown Receipt Taxonomy
The daemon writes a structured receipt upon termination (`DaemonShutdownReceipt`) [packages/cli/src/daemon-lifecycle.ts:7-7]:
* **`outcome: "clean"`**: Process terminated successfully after draining connections and flushing SQLite WAL.
* **`outcome: "failed"`**: Unhandled exception or subsystem teardown failure during shutdown phases.
* **`outcome: "timed-out"`**: Shutdown sequence exceeded `DAEMON_STOP_WAIT_MS`, forcing a watchdog interruption [packages/cli/src/daemon-lifecycle.ts:7-7].

Figure 3: Stop Workflow and Shutdown Receipt Verification Code Path.
```mermaid
graph TD
    A["stopDaemon()"] --> B["Read state/daemon.json for PID & Port"]
    B --> C["kill(pid, SIGTERM)"]
    C --> D["Poll /healthz until ECONNREFUSED"]
    D --> E["Read state/daemon-shutdown.json Receipt"]
    E --> F{{"Receipt Outcome?"}}
    F -- "clean" --> G["Unlink state/daemon.json & Remove Start Lock"]
    F -- "failed / timed-out" --> H["Exit 1 with Phase & Failure Details"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `packages/cli/src/daemon-lifecycle.ts:1-159`, `packages/cli/test/daemon-stop-outcome.test.ts:1-142`

---

## 5. High-Level Orchestrator: `rig start`

`rig start` (`startCommand`) provides a single-command recovery orchestrator that unifies daemon lifecycle management with workspace initialization and rig snapshot restoration [packages/cli/src/commands/start.ts:1-182].

### Execution Phases
1. **Daemon Verification / Auto-Start**: Checks daemon status via `getDaemonStatus`. If stopped, it executes the bootstrap sequence (`startDaemon`) [packages/cli/src/commands/start.ts:171-182].
2. **Kernel Readiness Polling**: Verifies kernel auto-boot status via `/api/kernel/status` until kernel state reports ready [packages/cli/test/start.test.ts:64-70].
3. **Candidate Discovery**: Queries `/api/rigs/summary` to locate restore-usable snapshots for stopped or recoverable rigs [packages/cli/test/start.test.ts:144-146].
4. **Interactive or Headless Restoration**: Displays interactive pickers or executes headless flags (`--last`, `--all`, `--rigs`) to trigger per-rig restoration via `/api/rigs/:id/up` [packages/cli/src/commands/start.ts:163-168].

Sources: `packages/cli/src/commands/start.ts:1-182`, `packages/cli/test/start.test.ts:1-164`

---

# Page: Introspection Verbs: ps, whoami, status, health

# Introspection Verbs: ps, whoami, status, health

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/health-diagnosis.md](docs/reference/health-diagnosis.md)
- [packages/cli/src/commands/down.ts](packages/cli/src/commands/down.ts)
- [packages/cli/src/commands/health.ts](packages/cli/src/commands/health.ts)
- [packages/cli/src/commands/ps.ts](packages/cli/src/commands/ps.ts)
- [packages/cli/src/commands/status.ts](packages/cli/src/commands/status.ts)
- [packages/cli/src/commands/whoami.ts](packages/cli/src/commands/whoami.ts)
- [packages/cli/src/cross-host-types.ts](packages/cli/src/cross-host-types.ts)
- [packages/cli/src/daemon-lifecycle-status.ts](packages/cli/src/daemon-lifecycle-status.ts)
- [packages/cli/src/remote-host-ops.ts](packages/cli/src/remote-host-ops.ts)
- [packages/cli/test/daemon-lifecycle-status.test.ts](packages/cli/test/daemon-lifecycle-status.test.ts)
- [packages/cli/test/down-remote-outcome.test.ts](packages/cli/test/down-remote-outcome.test.ts)
- [packages/cli/test/down.test.ts](packages/cli/test/down.test.ts)
- [packages/cli/test/health.test.ts](packages/cli/test/health.test.ts)
- [packages/cli/test/openrig-compat.test.ts](packages/cli/test/openrig-compat.test.ts)
- [packages/cli/test/ps-compact.test.ts](packages/cli/test/ps-compact.test.ts)
- [packages/cli/test/ps-current-rig.test.ts](packages/cli/test/ps-current-rig.test.ts)
- [packages/cli/test/ps-http.test.ts](packages/cli/test/ps-http.test.ts)
- [packages/cli/test/ps-pl012-context-usage.test.ts](packages/cli/test/ps-pl012-context-usage.test.ts)
- [packages/cli/test/ps-pl019-active.test.ts](packages/cli/test/ps-pl019-active.test.ts)
- [packages/cli/test/ps.test.ts](packages/cli/test/ps.test.ts)
- [packages/cli/test/status.test.ts](packages/cli/test/status.test.ts)
- [packages/cli/test/whoami.test.ts](packages/cli/test/whoami.test.ts)
- [packages/daemon/scripts/probe-health-calibration.mjs](packages/daemon/scripts/probe-health-calibration.mjs)
- [packages/daemon/scripts/probe-health-diagnosis.mjs](packages/daemon/scripts/probe-health-diagnosis.mjs)
- [packages/daemon/scripts/probe-passive-ceremony.mjs](packages/daemon/scripts/probe-passive-ceremony.mjs)
- [packages/daemon/specs/agents/shared/skills/core/cross-host-rig-commands/SKILL.md](packages/daemon/specs/agents/shared/skills/core/cross-host-rig-commands/SKILL.md)
- [packages/daemon/src/domain/health-checkpoints.ts](packages/daemon/src/domain/health-checkpoints.ts)
- [packages/daemon/src/domain/health-context.ts](packages/daemon/src/domain/health-context.ts)
- [packages/daemon/src/domain/health-detectors.ts](packages/daemon/src/domain/health-detectors.ts)
- [packages/daemon/src/domain/health-diagnosis.ts](packages/daemon/src/domain/health-diagnosis.ts)
- [packages/daemon/src/domain/health-passive-ceremony.ts](packages/daemon/src/domain/health-passive-ceremony.ts)
- [packages/daemon/src/domain/health-policy.ts](packages/daemon/src/domain/health-policy.ts)
- [packages/daemon/src/domain/health-projection.ts](packages/daemon/src/domain/health-projection.ts)
- [packages/daemon/src/domain/kernel-boot-tracker.ts](packages/daemon/src/domain/kernel-boot-tracker.ts)
- [packages/daemon/src/domain/kernel-boot.ts](packages/daemon/src/domain/kernel-boot.ts)
- [packages/daemon/src/domain/whoami-service.ts](packages/daemon/src/domain/whoami-service.ts)
- [packages/daemon/src/health-projection-surface.ts](packages/daemon/src/health-projection-surface.ts)
- [packages/daemon/src/routes/health-diagnosis.ts](packages/daemon/src/routes/health-diagnosis.ts)
- [packages/daemon/src/routes/kernel-status.ts](packages/daemon/src/routes/kernel-status.ts)
- [packages/daemon/src/routes/whoami.ts](packages/daemon/src/routes/whoami.ts)
- [packages/daemon/test/fixtures/health-projection/release-0.5.9.json](packages/daemon/test/fixtures/health-projection/release-0.5.9.json)
- [packages/daemon/test/health-ceremony.test.ts](packages/daemon/test/health-ceremony.test.ts)
- [packages/daemon/test/health-detectors.test.ts](packages/daemon/test/health-detectors.test.ts)
- [packages/daemon/test/health-diagnosis.test.ts](packages/daemon/test/health-diagnosis.test.ts)
- [packages/daemon/test/health-passive-ceremony.test.ts](packages/daemon/test/health-passive-ceremony.test.ts)
- [packages/daemon/test/health-projection.test.ts](packages/daemon/test/health-projection.test.ts)
- [packages/daemon/test/kernel-boot-tracker.test.ts](packages/daemon/test/kernel-boot-tracker.test.ts)
- [packages/daemon/test/kernel-boot.test.ts](packages/daemon/test/kernel-boot.test.ts)
- [packages/daemon/test/kernel-status-route.test.ts](packages/daemon/test/kernel-status-route.test.ts)
- [packages/daemon/test/whoami-routes.test.ts](packages/daemon/test/whoami-routes.test.ts)
- [packages/daemon/test/whoami-service.test.ts](packages/daemon/test/whoami-service.test.ts)
- [packages/daemon/test/whoami-workspace.test.ts](packages/daemon/test/whoami-workspace.test.ts)
- [packages/tui/src/health/health-model.ts](packages/tui/src/health/health-model.ts)
- [packages/tui/test/health-view.test.ts](packages/tui/test/health-view.test.ts)
- [skills/_canonical/core/cross-host-rig-commands/SKILL.md](skills/_canonical/core/cross-host-rig-commands/SKILL.md)

</details>



This page covers the technical architecture, data flows, and implementation details of OpenRig's introspection verbs: `ps` (fleet and rig projections), `whoami` (identity resolution and recovery payloads), `status` (daemon health, port, kernel state, and effective workspace root), `down` (teardown and termination), and `health` (deterministic detectors, projections, and agent-operated diagnosis). These commands bridge the CLI, daemon HTTP routes, TUI views, and persistence tiers.

---

## 1. `ps` Projection and Compact Output Architecture

The `rig ps` command queries the daemon for fleet state, rendering structured tables or JSON output. It relies on daemon-side projections that aggregate rig status, active seat counts, terminal output silence windows (`Slice 15`), work assignments from `queue_items` (`Slice 17`), context usage, and attention counters [packages/cli/src/commands/ps.ts:14-41]().

### Data Structures and Liveness

The CLI processes entries via `PsEntry` (rig-level summaries) and `NodeEntry` (seat-level details). A critical invariant is the shared active rig predicate, `isActiveRig`, which ensures that the default CLI table projection and scope counts never diverge [packages/cli/src/commands/ps.ts:127-129]():

```ts
export function isActiveRig(entry: { status?: string | null }): boolean {
  return entry.status !== "stopped";
}
```

By default, human table output folds stopped rigs into a summary count line (`not shown: X stopped`) to maintain an $O(\text{active rigs})$ visual budget, whereas `--json` emits all entries to prevent breaking status-monitoring scripts [packages/cli/test/ps.test.ts:118-142](). Filter validation is strictly bounded to an allow-list (`ALLOWED_FILTER_KEYS`) preventing arbitrary property injection [packages/cli/src/commands/ps.ts:142-153]().

### Diagram: Ps Command Data Flow (Natural Language to Code Space)

```mermaid
graph TD
    User[""Operator ps request"" --> CLI[""psCommand [packages/cli/src/commands/ps.ts]"""]
    CLI -->|""HTTP GET /api/ps""| Daemon[""Daemon HTTP Router""]
    Daemon -->|""Query SQLite""| SQLite[""Database Table: rigs / queue_items""]
    SQLite -->|""Raw Rows""| Proj[""ps-projection.ts""]
    Proj -->|""Aggregate activeCount & hasWorkCount""| PsEntry[""PsEntry / NodeEntry interface""]
    PsEntry -->|""Human Budgeting / JSON""| Render[""Terminal Table Output""]

    sub-graph CodeSpace
        CLI
        Proj
        PsEntry
    end
```

Sources: `[packages/cli/src/commands/ps.ts:14-153]()`, `[packages/cli/test/ps.test.ts:104-151]()`

---

## 2. `whoami` Service and Identity Resolution Chain

The `rig whoami` command identifies the execution context of the calling agent or user. When running inside a managed tmux session or agent seat, it resolves its logical identity through a precise resolution chain [packages/cli/src/commands/whoami.ts:151-185]().

### Resolution Order
1. `--node-id` CLI flag [packages/cli/src/commands/whoami.ts:155]()
2. `--session` CLI flag [packages/cli/src/commands/whoami.ts:156]()
3. `OPENRIG_NODE_ID` / `RIGGED_NODE_ID` environment variables [packages/cli/src/commands/whoami.ts:158]()
4. `OPENRIG_SESSION_NAME` / `RIGGED_SESSION_NAME` environment variables [packages/cli/src/commands/whoami.ts:159-164]()
5. `TMUX_PANE` -> `@rigged_node_id` tmux window/pane option [packages/cli/src/commands/whoami.ts:169-174]()
6. `TMUX_PANE` -> `@rigged_session_name` tmux option [packages/cli/src/commands/whoami.ts:177-181]()
7. `TMUX_PANE` -> raw tmux session name via `display-message` [packages/cli/src/commands/whoami.ts:183-186]()

### Compact vs Full Projections

To prevent payload bloat during compaction-restore and agent booting, `projectCompactWhoami` restricts output to an approved allowlist containing ground-truth recovery fields (`rigName`, `nodeId`, `logicalId`, `podId`, `memberId`, `sessionName`, `runtime`, `peers`, `edges`, and `transcript`) [packages/cli/src/commands/whoami.ts:73-104](). Consumers requiring raw underlying data invoke `--full --json`.

### Diagram: Whoami Resolution and Code Entities

```mermaid
graph TD
    CLI[""rig whoami [packages/cli/src/commands/whoami.ts]"""] -->|""Call""| Resolve[""resolveIdentitySource""]
    Resolve -->|""Check Flags""| Flag1[""--node-id / --session""]
    Resolve -->|""Check Env""| Env1[""OPENRIG_NODE_ID""]
    Resolve -->|""Check Tmux""| Tmux1[""TMUX_PANE @rigged_node_id""]
    Resolve -->|""Fetch Daemon State""| DaemonClient[""DaemonClient /api/whoami""]
    DaemonClient -->|""Project Payload""| Compact[""projectCompactWhoami""]
    Compact -->|""Return Identity & Peers""| Out[""Stdout JSON / Text""]

    sub-graph CodeEntities
        Resolve
        projectCompactWhoami
        WhoamiIdentity["WhoamiIdentity"]
    end
```

Sources: `[packages/cli/src/commands/whoami.ts:13-104]()`, `[packages/cli/src/commands/whoami.ts:151-186]()`

---

## 3. `status` Diagnostic & Lifecycle Integration

The `rig status` command inspects the local daemon lifecycle state, verifies connectivity via `/healthz`, queries the summary of active rigs, checks cmux availability, verifies kernel readiness, and inspects the effective workspace root configuration [packages/cli/src/commands/status.ts:34-144]().

### Status Logic & Data Flow
- **Daemon State Check:** Invokes `getDaemonStatus(deps.lifecycleDeps)` to determine if the daemon is running, stopped, stale, or unverified [packages/cli/src/commands/status.ts:43]().
- **Crash-Surviving Lifecycle Read:** When stopped, reads the SQLite persistence store to distinguish clean shutdowns (`clean-shutdown`) from unrecorded crashes or power loss (`no-clean-shutdown`) [packages/cli/src/commands/status.ts:47-55]().
- **Concurrent API Requests:** When running and healthy, fetches rig summary (`/api/rigs/summary`), cmux adapter status (`/api/adapters/cmux/status`), and kernel status (`/api/kernel/status`) concurrently [packages/cli/src/commands/status.ts:76-84]().
- **Workspace Root Resolution:** Inspects `ConfigStore` to report the effective workspace root and whether it was sourced from defaults or environment/file overrides [packages/cli/src/commands/status.ts:110-112]().

Sources: `[packages/cli/src/commands/status.ts:34-144]()`, `[packages/cli/test/status.test.ts:100-185]()`

---

## 4. Teardown Command (`down`)

The `rig down` command stops running rigs, pods, seats, or the daemon process entirely. It coordinates graceful shutdown procedures across tmux panes, active runtimes, and daemon synchronization locks [packages/cli/src/commands/down.ts:133-148]().

- **Rig Handle Resolution:** Before triggering destruction, `resolveRigHandle` resolves a rig handle (name or ID) against `/api/rigs/summary?includeArchived=true`, enforcing exact ID matches and active-only name match uniqueness [packages/cli/src/commands/down.ts:97-126]().
- **Pre-Teardown Agent Facts:** `showAgentsBeforeDown` gathers active session states and arbitrated agent activities via inventory APIs to inform operators before termination [packages/cli/src/commands/down.ts:28-50]().

Sources: `[packages/cli/src/commands/down.ts:28-148]()`, `[packages/daemon/src/routes/down.ts]()`

---

## 5. `health` CLI, Projections and Diagnosis Subsystem

The `rig health` command and its companion diagnosis engine provide deterministic fleet health evaluations, severity filtering, passive ceremony detection, and structured agent-operated remediation [packages/cli/src/commands/health.ts:1-180]().

### Health Projections and Detectors

The `HealthProjectionService` evaluates rules across registered `HealthObservationSource` providers [packages/daemon/src/domain/health-detectors.ts:155-175](). Detectors identify conditions such as:
- **Context Pressure:** Triggers warnings when token usage exceeds configured thresholds (default: 95% warning, 99% critical) [packages/daemon/src/domain/health-detectors.ts:24-25]().
- **Passive Ceremony:** Discovers declared handoff families crossing traffic limits without valid outcome censuses [docs/reference/health-diagnosis.md:79-90]().
- **Stale Directives:** Detects workflow divergence between declared job phases and current queue states.

### Health Diagnosis Workflow

When health policy enables diagnosis (`diagnosis.enabled = true`), the `HealthDiagnosisService` periodically runs evaluation checks (every minute) [packages/daemon/src/domain/health-diagnosis.ts:29-35](). If a finding meets criteria, it creates a durable investigation packet inside the `queue_items` table tagged with `health-diagnosis` [packages/daemon/src/domain/health-diagnosis.ts:45-48]().

The diagnostic packet embeds:
1. **Finding Record:** Schema-validated `HealthRecord` [packages/daemon/src/domain/health-diagnosis.ts:63-67]()
2. **Authority References:** Project (`SPEC.md`, `project.yaml`), mission, and slice authority files resolved via authority bindings [packages/daemon/src/domain/health-diagnosis.ts:39]()
3. **Strict Instructions:** Directing the agent to inspect source evidence, avoid making psychological/epistemic assumptions, and submit a single bounded disposition without unauthorized scope changes [packages/daemon/src/domain/health-diagnosis.ts:21-22]()

### Diagram: Health Diagnosis Architecture

```mermaid
graph TD
    Timer[""Daemon Timer / Interval [packages/daemon/src/domain/health-diagnosis.ts]"""] -->|""Evaluate Policy""| Proj[""HealthProjectionService [packages/daemon/src/domain/health-detectors.ts]""]
    Proj -->|""Read Observations""| Detectors[""evaluateHealthDetectors"""]
    Detectors -->|""Generate Finding""| DiagSvc[""HealthDiagnosisService [packages/daemon/src/domain/health-diagnosis.ts]""]
    DiagSvc -->|""Resolve Authority""| Auth[""AuthorityReference""]
    DiagSvc -->|""Create QItem Packet""| Queue[""QueueRepository / queue_items""]
    Queue -->|""Assigned Owner Seat""| Agent[""Agent Seat Remediation""]
    Agent -->|""Submit Disposition""| Cli[""rig health diagnosis show / dispose"""]

    sub-graph CodeClasses
        HealthProjectionService
        HealthDiagnosisService
        QueueRepository
    end
```

Sources: `[packages/daemon/src/domain/health-detectors.ts:107-175]`, `[packages/daemon/src/domain/health-diagnosis.ts:24-69]`, `[packages/cli/src/commands/health.ts:1-180]`, `[docs/reference/health-diagnosis.md:1-78]`

---

# Page: Config and Settings

# Config and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/config.ts](packages/cli/src/commands/config.ts)
- [packages/cli/src/config-store.ts](packages/cli/src/config-store.ts)
- [packages/cli/test/config-store-extended.test.ts](packages/cli/test/config-store-extended.test.ts)
- [packages/cli/test/config.test.ts](packages/cli/test/config.test.ts)
- [packages/daemon/assets/plugins/openrig-core/hooks/scripts/compaction-restore-bridge.cjs](packages/daemon/assets/plugins/openrig-core/hooks/scripts/compaction-restore-bridge.cjs)
- [packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/scripts/precompact-hook.mjs](packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/scripts/precompact-hook.mjs)
- [packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/scripts/restore-from-jsonl.mjs](packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/scripts/restore-from-jsonl.mjs)
- [packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/templates/compact-instruction.md](packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/templates/compact-instruction.md)
- [packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/templates/post-compact-restore-instruction.md](packages/daemon/assets/plugins/openrig-core/skills/claude-compaction-restore/templates/post-compact-restore-instruction.md)
- [packages/daemon/src/domain/user-settings/settings-store.ts](packages/daemon/src/domain/user-settings/settings-store.ts)
- [packages/daemon/test/compaction-clock-injection.test.ts](packages/daemon/test/compaction-clock-injection.test.ts)
- [packages/daemon/test/opr-0.4.1.09-bridge-reader.test.ts](packages/daemon/test/opr-0.4.1.09-bridge-reader.test.ts)
- [packages/daemon/test/precompact-hook.test.ts](packages/daemon/test/precompact-hook.test.ts)
- [packages/daemon/test/user-settings-routes.test.ts](packages/daemon/test/user-settings-routes.test.ts)
- [packages/daemon/test/user-settings-store.test.ts](packages/daemon/test/user-settings-store.test.ts)
- [packages/ui/src/components/system/ClaudeCompactionPolicyForm.tsx](packages/ui/src/components/system/ClaudeCompactionPolicyForm.tsx)
- [packages/ui/src/hooks/useSettings.ts](packages/ui/src/hooks/useSettings.ts)
- [packages/ui/test/claude-compaction-policy-form.test.tsx](packages/ui/test/claude-compaction-policy-form.test.tsx)

</details>



## Purpose and Scope

This page details the configuration and settings subsystem of OpenRig. It covers the dual-store architecture (`ConfigStore` in the CLI package versus `SettingsStore` in the daemon package), the environment-file-default precedence hierarchy, the complete catalog of valid configuration keys across namespaces, the `rig config` CLI command surface, daemon HTTP settings routes, and UI parity integrations.

---

## 1. Configuration Stores Architecture (`ConfigStore` vs `SettingsStore`)

OpenRig maintains configuration through two parallel, synchronized stores:
- **`ConfigStore`**: Defined in `packages/cli/src/config-store.ts`, this serves as the CLI-side read/write engine (`ConfigStore`), handling operator and agent mutations via local files and environment variables.
- **`SettingsStore`**: Defined in `packages/daemon/src/domain/user-settings/settings-store.ts`, this serves as the daemon-side counterpart. Rather than establishing a hard build-time workspace dependency on the CLI package, the daemon duplicates the stable resolution and write logic. Both stores are kept strictly in lockstep via cross-package test suites (`packages/cli/test/config-store-extended.test.ts` and `packages/daemon/test/user-settings-store.test.ts`).

Title: Bridge from Natural Language settings interactions to ConfigStore and SettingsStore code entities
```mermaid
graph TD
  sub5["NaturalLanguageSpace"]
  sub6["CodeEntitySpace"]
  
  UserConfigCommand["OperatorCLIInvocation"] --> CLIConfig["ConfigStore packages/cli/src/config-store.ts"]
  UIDrawer["WebUISettingsPanel"] --> DaemonRoute["configRoutes packages/daemon/src/routes/config.ts"]
  DaemonRoute --> DaemonSettings["SettingsStore packages/daemon/src/domain/user-settings/settings-store.ts"]
  CLIConfig --> ConfigJson["ConfigFile ~/.openrig/config.json"]
  DaemonSettings --> ConfigJson
```

Sources: `packages/cli/src/config-store.ts:1-186()`, `packages/daemon/src/domain/user-settings/settings-store.ts:1-26()`, `packages/cli/test/config-store-extended.test.ts:1-35()`, `packages/daemon/test/user-settings-store.test.ts:1-20()`.

---

## 2. Precedence Hierarchy and Storage Layout

Both `ConfigStore` and `SettingsStore` adhere to a deterministic precedence order:
1. **Environment Variables**: Overrides loaded from process env (`OPENRIG_*` or legacy `RIGGED_*` variants).
2. **Configuration File**: Persisted settings stored in single-source-of-truth JSON at `~/.openrig/config.json` (or governed by `OPENRIG_HOME`).
3. **Defaults**: Hardcoded fallbacks defined within the store implementation.

Title: Precedence evaluation flow through compatibility and storage layers
```mermaid
graph TD
  sub7["NaturalLanguageSpace"]
  sub8["CodeEntitySpace"]
  
  RuntimeEval["EvaluationRequest"] --> CheckEnv["readOpenRigEnv packages/cli/openrig-compat.ts"]
  CheckEnv -->|"Present"| EnvVal["EnvironmentVariableOverride"]
  CheckEnv -->|"Absent"| CheckFile["readFileSync config.json"]
  CheckFile -->|"Present"| FileVal["ConfigFileValue"]
  CheckFile -->|"Absent"| DefaultVal["HardcodedFallbackDefault"]
```

Sources: `packages/cli/src/config-store.ts:1-13()`, `packages/daemon/src/domain/user-settings/settings-store.ts:12-26()`.

---

## 3. Valid Keys and Namespaces Catalog

The valid configuration keys are enumerated in `VALID_KEYS` (CLI) and `SETTINGS_VALID_KEYS` (Daemon). They span multiple functional namespaces:

| Namespace | Key Examples | Description |
| :--- | :--- | :--- |
| `daemon.*` | `daemon.port`, `daemon.host` | Daemon network binding endpoints (`packages/cli/src/config-store.ts:15-17()`) |
| `host.*` | `host.selected`, `host.name` | Host selection pointers and display names (`packages/cli/src/config-store.ts:18-20()`) |
| `db.*` | `db.path` | SQLite database file path (`packages/cli/src/config-store.ts:21()`) |
| `transcripts.*` | `transcripts.enabled`, `transcripts.path`, `transcripts.lines`, `transcripts.poll_interval_seconds` | Capture-pane rotation and logging settings (`packages/cli/src/config-store.ts:22-30()`) |
| `workspace.*` | `workspace.root`, `workspace.slices_root`, `workspace.steering_path`, `workspace.specs_root`, `workspace.projects_root`, `workspace.catalog_path`, `workspace.operator_seat_name` | Workspace paths and operator identifiers (`packages/cli/src/config-store.ts:33-41()`) |
| `topology.*` | `topology.root` | Topology tree root path (`packages/cli/src/config-store.ts:44-46()`) |
| `context.*` | `context.root`, `context.system_world` | Addressable context library root and system world settings (`packages/cli/src/config-store.ts:49-52()`) |
| `skills.*` | `skills.root` | Versioned skill catalog root (`packages/cli/src/config-store.ts:53-55()`) |
| `onboarding.*` | `onboarding.default_pack.enabled` | Fresh-seat mental-model pack delivery toggle (`packages/cli/src/config-store.ts:56-60()`) |
| `health.*` | `health.context_pressure.warning_percent`, `health.context_pressure.critical_percent` | Context pressure alarm thresholds (`packages/cli/src/config-store.ts:61-66()`) |
| `files.*` / `progress.*` | `files.allowlist`, `progress.scan_roots` | UEP allowlist and scan root strings (`packages/cli/src/config-store.ts:72-77()`) |
| `ui.*` | `ui.timezone`, `ui.preview.refresh_interval_seconds`, `ui.preview.max_pins`, `ui.preview.default_lines`, `ui.terminal.max_live_terminals` | Terminal preview and TUI preferences (`packages/cli/src/config-store.ts:80-89()`, `packages/daemon/src/domain/user-settings/settings-store.ts:121()`) |
| `recovery.*` | `recovery.auto_drive_provider_prompts`, `recovery.provider_auth_env_allowlist` | Error recovery automation tunables (`packages/cli/src/config-store.ts:90-93()`) |
| `agents.*` | `agents.advisor_session`, `agents.operator_session` | V1 session placeholder identifiers (`packages/cli/src/config-store.ts:97-100()`) |
| `feed.*` | `feed.subscriptions.*` | For-You feed event subscription toggles (`packages/cli/src/config-store.ts:105-113()`) |
| `runtime.*` | `runtime.codex.hooks_enabled` | Codex runtime feature flags (`packages/cli/src/config-store.ts:115-120()`) |
| `policies.*` | `policies.claude_compaction.*`, `policies.idle_gate_qitem.*` | Claude auto-compaction and idle gate policies (`packages/cli/src/config-store.ts:135-151()`) |
| `snapshots.*` | `snapshots.periodic.*` | Periodic automated snapshot settings (`packages/cli/src/config-store.ts:152-158()`) |
| `terminal.*` | `terminal.status_bar` | Inner tmux status bar launch default (`packages/cli/src/config-store.ts:163-165()`) |
| `retention.*` | `retention.enabled`, `retention.transitions_days`, etc. | Queue and transition retention limits (`packages/cli/src/config-store.ts:168-174()`) |
| `queue.*` | `queue.pickup_stall_threshold_minutes`, `queue.stuck_sweep_interval_seconds`, etc. | Queue stall and sweep parameters (`packages/cli/src/config-store.ts:177-185()`) |

Sources: `packages/cli/src/config-store.ts:15-185()`, `packages/daemon/src/domain/user-settings/settings-store.ts:66-146()`.

---

## 4. CLI Command Surface (`rig config`)

The CLI config command surface is implemented in `packages/cli/src/commands/config.ts`. It provides operators and agents with direct tools to inspect, query, mutate, and reset configuration values.

- **`rig config`**: Lists all resolved settings. Supports `--json` for structured output and `--with-source` to display provenance (`packages/cli/src/commands/config.ts:41-133()`).
- **`rig config get <key>`**: Reads a single resolved configuration key, supporting `--json` and `--show-source` options (`packages/cli/src/commands/config.ts:135-145()`).
- **`rig config set <key> <value>`**: Sets a persistent configuration value in `~/.openrig/config.json` after validating against `VALID_KEYS`.
- **`rig config reset [key]`**: Clears a specific key or deletes the entire configuration file when invoked bare.
- **`rig config init-workspace`**: Scaffolds the canonical project workspace structure (`packages/cli/src/commands/config.ts:55()`).

Sources: `packages/cli/src/commands/config.ts:1-198()`.

---

## 5. Daemon Settings Routes and UI Parity

To ensure that the Web UI and daemon processes share identical configuration states, the daemon exposes REST routes via `packages/daemon/src/routes/config.ts`. These routes are tested comprehensively in `packages/daemon/test/user-settings-routes.test.ts`.

- **`GET /api/config`**: Returns all configuration keys accompanied by their resolved values, current sources, and defaults (`packages/daemon/test/user-settings-routes.test.ts:75-141()`).
- **`GET /api/config/:key`**: Retrieves a single resolved setting and its provenance source (`packages/daemon/test/user-settings-routes.test.ts:137-146()`).
- **`POST /api/config/:key`**: Updates and persists a specific configuration key.
- **`DELETE /api/config/:key`**: Reverts a configuration key to its default state.
- **`POST /api/config/init-workspace`**: Triggers workspace scaffolding on the daemon host.

UI components consume these endpoints via custom React hooks such as `packages/ui/src/hooks/useSettings.ts` and form renderers like `packages/ui/src/components/system/ClaudeCompactionPolicyForm.tsx`, ensuring complete architectural parity between CLI, daemon, and Web UI settings control planes.

Sources: `packages/daemon/src/routes/config.ts:1-80()`, `packages/daemon/test/user-settings-routes.test.ts:1-147()`, `packages/ui/src/hooks/useSettings.ts:1-30()`, `packages/ui/src/components/system/ClaudeCompactionPolicyForm.tsx:1-50()`.

---

# Page: Discovery, Claim and Binding

# Discovery, Claim and Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/bind.ts](packages/cli/src/commands/bind.ts)
- [packages/cli/src/commands/discover.ts](packages/cli/src/commands/discover.ts)
- [packages/cli/test/discover.test.ts](packages/cli/test/discover.test.ts)
- [packages/daemon/assets/plugins/openrig-core/hooks/scripts/activity-relay.cjs](packages/daemon/assets/plugins/openrig-core/hooks/scripts/activity-relay.cjs)
- [packages/daemon/src/domain/claim-service.ts](packages/daemon/src/domain/claim-service.ts)
- [packages/daemon/src/domain/draft-rig-generator.ts](packages/daemon/src/domain/draft-rig-generator.ts)
- [packages/daemon/src/domain/managed-blocks.ts](packages/daemon/src/domain/managed-blocks.ts)
- [packages/daemon/src/domain/session-registry.ts](packages/daemon/src/domain/session-registry.ts)
- [packages/daemon/src/routes/discovery.ts](packages/daemon/src/routes/discovery.ts)
- [packages/daemon/test/claim-service.test.ts](packages/daemon/test/claim-service.test.ts)
- [packages/daemon/test/codex-activity-hooks.test.ts](packages/daemon/test/codex-activity-hooks.test.ts)
- [packages/daemon/test/codex-hooks-feature-flag.test.ts](packages/daemon/test/codex-hooks-feature-flag.test.ts)
- [packages/daemon/test/discovery-routes.test.ts](packages/daemon/test/discovery-routes.test.ts)
- [packages/daemon/test/draft-rig-generator.test.ts](packages/daemon/test/draft-rig-generator.test.ts)
- [packages/daemon/test/managed-blocks-literal-text.test.ts](packages/daemon/test/managed-blocks-literal-text.test.ts)
- [packages/daemon/test/session-identity.test.ts](packages/daemon/test/session-identity.test.ts)
- [packages/daemon/test/session-registry.test.ts](packages/daemon/test/session-registry.test.ts)
- [packages/ui/src/components/DiscoveryOverlay.tsx](packages/ui/src/components/DiscoveryOverlay.tsx)
- [packages/ui/src/components/DiscoveryPanel.tsx](packages/ui/src/components/DiscoveryPanel.tsx)
- [packages/ui/src/hooks/useDiscovery.ts](packages/ui/src/hooks/useDiscovery.ts)
- [packages/ui/test/discovery-overlay.test.tsx](packages/ui/test/discovery-overlay.test.tsx)
- [packages/ui/test/discovery-panel.test.tsx](packages/ui/test/discovery-panel.test.tsx)

</details>



## Purpose and Scope
This page details the OpenRig discovery, claim, binding, and session reconciliation subsystems. These components locate unmanaged, organic tmux sessions running agent harnesses, ingest them into the persistence layer via `DiscoveryRepository`, and adopt them into managed rigs through `ClaimService` [packages/daemon/src/domain/claim-service.ts:108-141](), HTTP routes [packages/daemon/src/routes/discovery.ts:7-179](), and session registry bindings [packages/daemon/src/domain/session-registry.ts:77-133](). It covers session reconciliation, the `bind`/`adopt` verbs, and UI/CLI interactions.

---

## 1. Discovery Subsystem & Repository

The discovery subsystem scans active tmux sessions, inspects pane processes and working directories, and assigns confidence ratings and runtime hints (`claude-code`, `codex`, `terminal`) [packages/daemon/src/routes/discovery.ts:36-56](). Discovered sessions are managed via API endpoints exposed in `discoveryRoutes` [packages/daemon/src/routes/discovery.ts:7-136]() and queried through `DiscoveryRepository`.

### Discovery Route Catalog
| Route | Method | Handler / Module | Description |
| :--- | :--- | :--- | :--- |
| `/api/discovery/scan` | `POST` | `packages/daemon/src/routes/discovery.ts:25-33` | Triggers a one-shot tmux scan for unmanaged sessions. |
| `/api/discovery` | `GET` | `packages/daemon/src/routes/discovery.ts:36-56` | Lists discovered sessions with optional filters (`status`, `runtimeHint`, `minConfidence`). |
| `/api/discovery/:id` | `GET` | `packages/daemon/src/routes/discovery.ts:59-65` | Returns detailed session metadata for a specific discovered session ID. |
| `/api/discovery/draft-rig` | `POST` | `packages/daemon/src/routes/discovery.ts:68-74` | Generates a candidate rig specification YAML from active discovered sessions [packages/daemon/src/domain/draft-rig-generator.ts](). |
| `/api/discovery/:id/bind` | `POST` | `packages/daemon/src/routes/discovery.ts:77-136` | Binds a discovered session to an existing node or creates a new node in a pod. |
| `/api/discovery/:id/adopt` | `POST` | `packages/daemon/src/routes/discovery.ts:138-179` | UI-friendly composite adopt route supporting structured `target` payloads. |

Sources: [packages/daemon/src/routes/discovery.ts:1-179](), [packages/cli/src/commands/discover.ts:7-64]()

Title: Discovery Subsystem Data Flow
```mermaid
graph TD
  ClientRequest["ClientRequest"] -->|POST /api/discovery/scan| DiscoveryRoutes["packages/daemon/src/routes/discovery.ts"]
  DiscoveryRoutes -->|scanOnce| DiscoveryCoordinator["DiscoveryCoordinator"]
  DiscoveryCoordinator -->|upsertDiscoveredSession| DiscoveryRepo["DiscoveryRepository"]
  DiscoveryRepo -->|SQLite Table| DB[("discovered_sessions table")]
  
  ClientQuery["ClientQuery"] -->|GET /api/discovery| DiscoveryRoutes
  DiscoveryRoutes -->|listDiscovered| DiscoveryRepo
```
Sources: [packages/daemon/src/routes/discovery.ts:24-56](), [packages/daemon/src/domain/claim-service.ts:1-141]()

---

## 2. Claim Service and Binding Operations

The `ClaimService` class (`packages/daemon/src/domain/claim-service.ts`) handles the conversion of unmanaged, discovered tmux sessions into managed OpenRig seats and nodes [packages/daemon/src/domain/claim-service.ts:108-141]().

Title: Claim and Bind Lifecycle
```mermaid
graph TD
  DiscoveredSession["DiscoveredSession"] -->|ClaimService.bind| VerifyRuntime["Verify Runtime Hint"]
  VerifyRuntime -->|Match| UpdateReg["Update SessionRegistry Binding"]
  UpdateReg -->|Set tmux meta| SetMeta["setRiggedMetadata (@rigged_*)"]
  SetMeta -->|Mark Claimed| MarkClaimed["DiscoveryRepository.updateStatus('claimed')"]
```
Sources: [packages/daemon/src/domain/claim-service.ts:108-170](), [packages/daemon/test/claim-service.test.ts:83-148]()

### Key Methods and Fields in `ClaimService`
* `bind({ discoveredId, rigId, logicalId })`: Attaches a discovered session to an existing logical node in a rig, validating runtime compatibility and updating the `SessionRegistry` binding [packages/daemon/src/domain/claim-service.ts:89-94](), [packages/daemon/src/domain/claim-service.ts:108-141]().
* `createAndBindToPod({ discoveredId, rigId, podId, podNamespace, memberName })`: Creates a new node inside a target pod and binds the discovered session atomically [packages/daemon/src/domain/claim-service.ts:95-101](), [packages/daemon/src/routes/discovery.ts:104-114]().
* `SessionRegistry.registerClaimedSession(nodeId, sessionName)`: Registers a claimed session in `SessionRegistry`, setting origin to `claimed` and startup status to `ready` [packages/daemon/src/domain/session-registry.ts:115-133]().

Sources: [packages/daemon/src/domain/claim-service.ts:89-141](), [packages/daemon/src/domain/session-registry.ts:115-133]()

---

## 3. Session Reconciliation and Occupant Tenures

When sessions are adopted or resumed, `SessionRegistry` manages occupant tenures and resume provenance ranks [packages/daemon/src/domain/session-registry.ts:10-55]().

### Occupant Tenures and Provenance
* `OccupantTenure`: Tracks generation ordinals and UUIDs for node occupants (`initial`, `handover`, `adopt`, `fresh`) [packages/daemon/src/domain/session-registry.ts:10-20]().
* `RESUME_PROVENANCE_RANK`: Defines precedence for resume tokens (`scrape: 0`, `adoption: 1`, `hook: 2`, `operator: 3`), ensuring higher-rank writes outrank lower-rank persisted tokens [packages/daemon/src/domain/session-registry.ts:41-55]().

Sources: [packages/daemon/src/domain/session-registry.ts:10-55](), [packages/daemon/test/session-registry.test.ts:97-164]()

---

## 4. Client & UI Layer

Discovery and binding are surfaced in both the CLI (`rig discover`, `rig bind`) [packages/cli/src/commands/discover.ts:7-64](), [packages/cli/src/commands/bind.ts]() and the React Web UI (`DiscoveryOverlay`, `DiscoveryPanel`) [packages/ui/src/components/DiscoveryOverlay.tsx:84-162]().

Title: UI Discovery and Bind Flow
```mermaid
graph TD
  UI["DiscoveryOverlay / DiscoveryPanel"] -->|useBindSession / useAdoptSession| Hook["useDiscovery.ts hooks"]
  Hook -->|POST /api/discovery/:id/bind| Routes["packages/daemon/src/routes/discovery.ts"]
  Routes -->|ClaimService.bind| DB[("SQLite Database")]
```
Sources: [packages/ui/src/components/DiscoveryOverlay.tsx:84-162](), [packages/daemon/src/routes/discovery.ts:77-136]()

### UI Components and CLI Verbs
* `DiscoveryOverlay`: React component rendering discovered sessions with dashed borders, runtime badges, and adopt action triggers [packages/ui/src/components/DiscoveryOverlay.tsx:84-162]().
* `rig discover`: CLI command scanning for unmanaged tmux sessions and supporting `--json` and `--draft` options [packages/cli/src/commands/discover.ts:7-61]().

Sources: [packages/ui/src/components/DiscoveryOverlay.tsx:84-162](), [packages/cli/src/commands/discover.ts:7-61]()

---

# Page: Terminal UI (TUI)

# Terminal UI (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tui/src/commands/registry.ts](packages/tui/src/commands/registry.ts)
- [packages/tui/src/daemon-client.ts](packages/tui/src/daemon-client.ts)
- [packages/tui/src/demo-data.ts](packages/tui/src/demo-data.ts)
- [packages/tui/src/hydrate.ts](packages/tui/src/hydrate.ts)
- [packages/tui/src/index.ts](packages/tui/src/index.ts)
- [packages/tui/src/input.ts](packages/tui/src/input.ts)
- [packages/tui/src/main.ts](packages/tui/src/main.ts)
- [packages/tui/src/render.ts](packages/tui/src/render.ts)
- [packages/tui/src/sections.ts](packages/tui/src/sections.ts)
- [packages/tui/src/state.ts](packages/tui/src/state.ts)
- [packages/tui/src/types.ts](packages/tui/src/types.ts)
- [packages/tui/test/actions.test.ts](packages/tui/test/actions.test.ts)
- [packages/tui/test/daemon-client.test.ts](packages/tui/test/daemon-client.test.ts)
- [packages/tui/test/grammar.test.ts](packages/tui/test/grammar.test.ts)
- [packages/tui/test/hydrate.test.ts](packages/tui/test/hydrate.test.ts)
- [packages/tui/test/input-stream.test.ts](packages/tui/test/input-stream.test.ts)
- [packages/tui/test/render-regressions.test.ts](packages/tui/test/render-regressions.test.ts)
- [packages/tui/test/stylize.test.ts](packages/tui/test/stylize.test.ts)

</details>



## Purpose and Scope

The OpenRig Terminal UI (`openrig-tui`) is a zero-synthesis terminal cockpit that provides mission-control visibility and operational control over multi-agent coding topologies `[packages/tui/src/main.ts:5-16]()`. Operating as a pure rendering and navigation shell over the daemon's existing HTTP projections, the TUI introduces no parallel data models or client-side threshold heuristics `[packages/tui/src/types.ts:1-4]()`, `[packages/tui/src/hydrate.ts:4-16]()`. 

This page serves as a high-level overview of the TUI architecture and links to detailed child pages for sub-systems.

```mermaid
graph TD
    User["User Input"] --> InputDecoder["createInputDecoder\n[packages/tui/src/input.ts:113-133]()"]
    InputDecoder --> ViewState["createViewState\n[packages/tui/src/state.ts:45-118]()"]
    ViewState --> Renderer["renderScreen\n[packages/tui/src/render.ts:1-35]()"]
    Daemon["Daemon HTTP API"] --> Hydrator["hydrateSnapshot\n[packages/tui/src/hydrate.ts:4-24]()"]
    Hydrator --> FleetSnapshot["FleetSnapshot\n[packages/tui/src/types.ts:1-54]()"]
    FleetSnapshot --> Renderer
    ViewState --> Renderer
    Renderer --> Output["Terminal Output & Hit Maps"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping the primary TUI data flow from daemon endpoints to terminal display.*

**Sources:** `[packages/tui/src/main.ts:5-16]()`, `[packages/tui/src/hydrate.ts:4-24]()`, `[packages/tui/src/input.ts:113-133]()`, `[packages/tui/src/state.ts:45-118]`, `[packages/tui/src/types.ts:1-54]()`, `[packages/tui/src/render.ts:1-35]()`.

---

## 9.1 Render Pipeline and State Model

The TUI state management centers on a single instance-scoped view-state store driven by a pure reducer pattern `[packages/tui/src/state.ts:6-12]()`. Data flows from the daemon via `DaemonClient` into `hydrateSnapshot` to populate the `FleetSnapshot` `[packages/tui/src/hydrate.ts:4-24]()`. The hand-rolled ANSI renderer (`renderScreen`) consumes this snapshot alongside the view state to emit exact terminal layout lines and interactive hit maps `[packages/tui/src/render.ts:9-15]()`. 

Input processing is handled by `createInputDecoder`, which decodes raw bytes (including mouse events via xterm SGR reporting) into discrete actions `[packages/tui/src/input.ts:1-5]()`, `[packages/tui/src/input.ts:113-133]()`. All available commands are strictly cataloged in `COMMAND_REGISTRY`, ensuring that grammar parsing, UI command palettes, and programmatic operations share a single source of truth `[packages/tui/src/commands/registry.ts:1-8]()`.

For full technical specifications, see [Render Pipeline and State Model](#9.1).

**Sources:** `[packages/tui/src/hydrate.ts:4-24]()`, `[packages/tui/src/input.ts:1-133]()`, `[packages/tui/src/render.ts:9-15]()`, `[packages/tui/src/state.ts:6-118]()`, `[packages/tui/src/commands/registry.ts:1-8]()`.

---

## 9.2 Views: Topology, Pulse, Health, Terminals

The TUI organizes fleet telemetry across multiple specialized views. The topology view provides canvas rendering with pluggable glyph styles and graph layouts `[packages/tui/src/topology/render-graph.ts]()`. The pulse model aggregates cross-agent execution and activity flows `[packages/tui/src/render.ts:20-23]()`, while the health view surfaces canonical findings and resource pressures `[packages/tui/src/render.ts:33-35]()`. 

Live refresh cycles are managed by `createLiveRefresh` to poll updates without manual intervention `[packages/tui/src/main.ts:23]()`, and static demo fixtures (`demoSnapshot`) allow offline evaluation `[packages/tui/src/main.ts:20]()`.

For details on glyphs, themes, and live data binding, see [Views: Topology, Pulse, Health, Terminals](#9.2).

**Sources:** `[packages/tui/src/main.ts:20-23]()`, `[packages/tui/src/render.ts:20-35]()`.

---

## 9.3 Crash Cart and Recovery Cockpit

When the control plane or daemon encounters failures, the TUI shifts into a recovery cockpit mode. The crash-cart rendering engine evaluates unverified evidence and daemon down states `[packages/tui/src/render.ts:24-28]()`. Operators can inspect event ledgers via `buildLedgerExplorer` `[packages/tui/src/render.ts:26]()`, preview restore plans, and execute recovery orchestrations through integrated conductor routes.

For deeper coverage of recovery flows and ledger inspection, see [Crash Cart and Recovery Cockpit](#9.3).

**Sources:** `[packages/tui/src/render.ts:24-28]()`.

---

## Input and Event Dispatch Architecture

```mermaid
graph TD
    RawInput["Raw Terminal Bytes"] --> Decoder["createInputDecoder\n[packages/tui/src/input.ts:113-133]()"]
    Decoder --> KeyAction["resolveKeyAction\n[packages/tui/src/input.ts]()"]
    Decoder --> EscapeAction["resolveEscapeAction\n[packages/tui/src/input.ts:147-163]()"]
    KeyAction --> Dispatch["dispatch(action)\n[packages/tui/src/state.ts:91-107]()"]
    EscapeAction --> Dispatch
    Dispatch --> StateStore["ViewStateStore\n[packages/tui/src/state.ts:45-118]()"]
    StateStore --> Subscriber["listener callbacks\n[packages/tui/src/state.ts:113-116]()"]
```
*Diagram 2: Natural Language Space to Code Entity Space illustrating the lifecycle of keyboard and control events through decoding and state reduction.*

**Sources:** `[packages/tui/src/input.ts:113-163]()`, `[packages/tui/src/state.ts:45-118]()`.

---

# Page: Render Pipeline and State Model

# Render Pipeline and State Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tui/src/commands/registry.ts](packages/tui/src/commands/registry.ts)
- [packages/tui/src/daemon-client.ts](packages/tui/src/daemon-client.ts)
- [packages/tui/src/demo-data.ts](packages/tui/src/demo-data.ts)
- [packages/tui/src/hydrate.ts](packages/tui/src/hydrate.ts)
- [packages/tui/src/index.ts](packages/tui/src/index.ts)
- [packages/tui/src/input.ts](packages/tui/src/input.ts)
- [packages/tui/src/live.ts](packages/tui/src/live.ts)
- [packages/tui/src/main.ts](packages/tui/src/main.ts)
- [packages/tui/src/render.ts](packages/tui/src/render.ts)
- [packages/tui/src/sections.ts](packages/tui/src/sections.ts)
- [packages/tui/src/startup.ts](packages/tui/src/startup.ts)
- [packages/tui/src/state.ts](packages/tui/src/state.ts)
- [packages/tui/src/types.ts](packages/tui/src/types.ts)
- [packages/tui/test/actions.test.ts](packages/tui/test/actions.test.ts)
- [packages/tui/test/daemon-client.test.ts](packages/tui/test/daemon-client.test.ts)
- [packages/tui/test/entry-loading.test.ts](packages/tui/test/entry-loading.test.ts)
- [packages/tui/test/grammar.test.ts](packages/tui/test/grammar.test.ts)
- [packages/tui/test/hydrate.test.ts](packages/tui/test/hydrate.test.ts)
- [packages/tui/test/input-stream.test.ts](packages/tui/test/input-stream.test.ts)
- [packages/tui/test/live-quiet-refresh.test.ts](packages/tui/test/live-quiet-refresh.test.ts)
- [packages/tui/test/live.test.ts](packages/tui/test/live.test.ts)
- [packages/tui/test/motion.test.ts](packages/tui/test/motion.test.ts)
- [packages/tui/test/refresh-activity.test.ts](packages/tui/test/refresh-activity.test.ts)
- [packages/tui/test/render-regressions.test.ts](packages/tui/test/render-regressions.test.ts)
- [packages/tui/test/startup-availability.test.ts](packages/tui/test/startup-availability.test.ts)
- [packages/tui/test/startup-connection.test.ts](packages/tui/test/startup-connection.test.ts)
- [packages/tui/test/startup.test.ts](packages/tui/test/startup.test.ts)
- [packages/tui/test/stylize.test.ts](packages/tui/test/stylize.test.ts)

</details>



## Purpose and Scope
This page details the architectural design and implementation of the zero-synthesis Terminal UI (TUI) render pipeline and state model for OpenRig. It covers state management via `createViewState` [packages/tui/src/state.ts:45-118](), snapshot hydration via `hydrateSnapshot` [packages/tui/src/hydrate.ts:1-24]() and `FleetSnapshot` types [packages/tui/src/types.ts:1-54](), the pure ANSI render pipeline `renderScreen` [packages/tui/src/render.ts:9-36](), hit maps and terminal input decoding via `createInputDecoder` and SGR mouse handlers [packages/tui/src/input.ts:1-133](), and the unified command registry (`COMMAND_REGISTRY`) [packages/tui/src/commands/registry.ts:1-63]().

---

## 1. State Model and Reducer (`createViewState`)
The TUI maintains a single, instance-scoped view-state container established by `createViewState` [packages/tui/src/state.ts:45-118](). All state transitions flow through a single dispatch function and reducer [packages/tui/src/state.ts:91-107] ensuring deterministic state evolution across sections, filters, selections, and view tabs.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserActionOrInput"] --> B["ViewStateStoreDispatch"]
    end
    subgraph "CodeEntitySpace"
        B --> C["createViewState(options: CreateViewStateOptions)"]
        C --> D["reduce(state: ViewState, action: Action, snap: FleetSnapshot)"]
        D --> E["ListenersSetNotification"]
    end
    style A stroke:#000,fill:none
    style B stroke:#000,fill:none
    style C stroke:#000,fill:none
    style D stroke:#000,fill:none
    style E stroke:#000,fill:none
```
*Figure 1: State Mutation Flow from Natural Language/Input Space to `createViewState` Reducer.*

Sources: `packages/tui/src/state.ts:45-118`

---

## 2. Snapshot Hydration (`hydrateSnapshot` and `FleetSnapshot`)
The TUI acts as a rendering and navigation shell over the daemon's projections. `hydrateSnapshot` maps raw HTTP responses from `DaemonClient` into a structured `FleetSnapshot` [packages/tui/src/hydrate.ts:1-24] [packages/tui/src/types.ts:1-54] without introducing a separate client-side database.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DaemonEndpoints"] --> B["RawJSONProjections"]
    end
    subgraph "CodeEntitySpace"
        B --> C["DaemonClient"]
        C --> D["hydrateSnapshot(client, reviewCache, ...)"]
        D --> E["FleetSnapshot"]
    end
    style A stroke:#000,fill:none
    style B stroke:#000,fill:none
    style C stroke:#000,fill:none
    style D stroke:#000,fill:none
    style E stroke:#000,fill:none
```
*Figure 2: Data Flow from Daemon Endpoints to `FleetSnapshot` via `hydrateSnapshot`.*

Hydration adheres to strict operational veracity principles: status and Needs-You items are carried verbatim from daemon-served projections without client-side threshold recomputations or heuristic overrides [packages/tui/src/hydrate.ts:7-12].

Sources: `packages/tui/src/hydrate.ts:1-24`, `packages/tui/src/daemon-client.ts:63-121`, `packages/tui/src/types.ts:1-54`

---

## 3. Render Pipeline (`renderScreen`)
Rendering is implemented as a pure function: `(state, snapshot) => Screen` [packages/tui/src/render.ts:9-36]. It emits text lines, hit maps, and explorer rows, supporting dynamic layout recalculation and terminal resizing.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CurrentViewStateAndSnapshot"] --> B["PureRenderPipeline"]
    end
    subgraph "CodeEntitySpace"
        B --> C["renderScreen(viewState, snapshot, opts)"]
        C --> D["computeExplorerRows()"]
        C --> E["ScreenOutputWithHitMap"]
    end
    style A stroke:#000,fill:none
    style B stroke:#000,fill:none
    style C stroke:#000,fill:none
    style D stroke:#000,fill:none
    style E stroke:#000,fill:none
```
*Figure 3: Pure Render Pipeline Execution.*

Both explorer panes and content panes emit hit targets so that any mouse click or keyboard action resolves to identical semantic commands [packages/tui/src/render.ts:9-15].

Sources: `packages/tui/src/render.ts:9-36`, `packages/tui/src/main.ts:103-115`

---

## 4. Hit Maps and Input Decoding
Input bytes from keyboards, pastes, and xterm SGR (1006) mouse events (`ESC [ < b ; x ; y M/m`) are parsed using `createInputDecoder` and `parseText` [packages/tui/src/input.ts:1-133]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawTerminalByteStream"] --> B["StreamDecoder"]
    end
    subgraph "CodeEntitySpace"
        B --> C["createInputDecoder()"]
        C --> D["parseText(pending, final)"]
        D --> E["resolveKeyAction / resolveMouseAction"]
    end
    style A stroke:#000,fill:none
    style B stroke:#000,fill:none
    style C stroke:#000,fill:none
    style D stroke:#000,fill:none
    style E stroke:#000,fill:none
```
*Figure 4: Terminal Input Stream Decodability Architecture.*

The decoder maintains state across chunk boundaries using Node's `StringDecoder` to safely preserve UTF-8 code points and split escape sequences [packages/tui/src/input.ts:113-133].

Sources: `packages/tui/src/input.ts:1-133`

---

## 5. Command Registry and Grammar (`COMMAND_REGISTRY`)
The TUI's command surface is defined by a single source of truth: `COMMAND_REGISTRY` [packages/tui/src/commands/registry.ts:1-63]. The grammar parser, palette autocomplete, and CLI verbs derive their behavior directly from these entries [packages/tui/src/commands/registry.ts:1-10].

Each command entry defines its canonical verb, aliases, argument specs, availability context (`standard` vs `always`), completion providers, and a builder function that transforms inputs into typed view actions [packages/tui/src/commands/registry.ts:46-63].

Sources: `packages/tui/src/commands/registry.ts:1-100`

---

# Page: Views: Topology, Pulse, Health, Terminals

# Views: Topology, Pulse, Health, Terminals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/health-diagnosis.md](docs/reference/health-diagnosis.md)
- [packages/cli/src/commands/health.ts](packages/cli/src/commands/health.ts)
- [packages/cli/test/health.test.ts](packages/cli/test/health.test.ts)
- [packages/cli/test/openrig-compat.test.ts](packages/cli/test/openrig-compat.test.ts)
- [packages/daemon/scripts/probe-health-calibration.mjs](packages/daemon/scripts/probe-health-calibration.mjs)
- [packages/daemon/scripts/probe-health-diagnosis.mjs](packages/daemon/scripts/probe-health-diagnosis.mjs)
- [packages/daemon/scripts/probe-passive-ceremony.mjs](packages/daemon/scripts/probe-passive-ceremony.mjs)
- [packages/daemon/src/domain/execution-view.ts](packages/daemon/src/domain/execution-view.ts)
- [packages/daemon/src/domain/health-checkpoints.ts](packages/daemon/src/domain/health-checkpoints.ts)
- [packages/daemon/src/domain/health-context.ts](packages/daemon/src/domain/health-context.ts)
- [packages/daemon/src/domain/health-detectors.ts](packages/daemon/src/domain/health-detectors.ts)
- [packages/daemon/src/domain/health-diagnosis.ts](packages/daemon/src/domain/health-diagnosis.ts)
- [packages/daemon/src/domain/health-passive-ceremony.ts](packages/daemon/src/domain/health-passive-ceremony.ts)
- [packages/daemon/src/domain/health-policy.ts](packages/daemon/src/domain/health-policy.ts)
- [packages/daemon/src/domain/health-projection.ts](packages/daemon/src/domain/health-projection.ts)
- [packages/daemon/src/health-projection-surface.ts](packages/daemon/src/health-projection-surface.ts)
- [packages/daemon/src/routes/health-diagnosis.ts](packages/daemon/src/routes/health-diagnosis.ts)
- [packages/daemon/test/execution-view.test.ts](packages/daemon/test/execution-view.test.ts)
- [packages/daemon/test/fixtures/health-projection/release-0.5.9.json](packages/daemon/test/fixtures/health-projection/release-0.5.9.json)
- [packages/daemon/test/health-ceremony.test.ts](packages/daemon/test/health-ceremony.test.ts)
- [packages/daemon/test/health-detectors.test.ts](packages/daemon/test/health-detectors.test.ts)
- [packages/daemon/test/health-diagnosis.test.ts](packages/daemon/test/health-diagnosis.test.ts)
- [packages/daemon/test/health-passive-ceremony.test.ts](packages/daemon/test/health-passive-ceremony.test.ts)
- [packages/daemon/test/health-projection.test.ts](packages/daemon/test/health-projection.test.ts)
- [packages/tui/README.md](packages/tui/README.md)
- [packages/tui/src/execution/execution-model.ts](packages/tui/src/execution/execution-model.ts)
- [packages/tui/src/health/health-model.ts](packages/tui/src/health/health-model.ts)
- [packages/tui/src/navigator.ts](packages/tui/src/navigator.ts)
- [packages/tui/src/scopes/scopes-model.ts](packages/tui/src/scopes/scopes-model.ts)
- [packages/tui/src/stylize.ts](packages/tui/src/stylize.ts)
- [packages/tui/src/theme.ts](packages/tui/src/theme.ts)
- [packages/tui/src/topology/canvas.ts](packages/tui/src/topology/canvas.ts)
- [packages/tui/src/topology/glyphs.ts](packages/tui/src/topology/glyphs.ts)
- [packages/tui/src/topology/layout.ts](packages/tui/src/topology/layout.ts)
- [packages/tui/src/topology/render-graph.ts](packages/tui/src/topology/render-graph.ts)
- [packages/tui/src/topology/runtime-marks.ts](packages/tui/src/topology/runtime-marks.ts)
- [packages/tui/src/topology/styles/braille.ts](packages/tui/src/topology/styles/braille.ts)
- [packages/tui/src/topology/styles/hatchet.ts](packages/tui/src/topology/styles/hatchet.ts)
- [packages/tui/test/empty-line-verbs.test.ts](packages/tui/test/empty-line-verbs.test.ts)
- [packages/tui/test/execution-view.test.ts](packages/tui/test/execution-view.test.ts)
- [packages/tui/test/explorer-absence.test.ts](packages/tui/test/explorer-absence.test.ts)
- [packages/tui/test/health-view.test.ts](packages/tui/test/health-view.test.ts)
- [packages/tui/test/navigator-reskin.test.ts](packages/tui/test/navigator-reskin.test.ts)
- [packages/tui/test/runtime-marks.test.ts](packages/tui/test/runtime-marks.test.ts)
- [packages/tui/test/scopes-view.test.ts](packages/tui/test/scopes-view.test.ts)
- [packages/tui/test/topology-view.test.ts](packages/tui/test/topology-view.test.ts)

</details>



## Purpose and Scope
This page details the implementation of the core cockpit views within the OpenRig Terminal UI (`packages/tui`). These views provide zero-synthesis operational awareness over a multi-agent coding topology. The rendering pipeline strictly separates spatial layout from a zero-width stylization pass, ensuring layout stability and deterministic hit maps. Covered subsystems include the topology canvas (`hatchet` and `braille` styles), the stylization and theming engine, the Pulse model (exception sections and execution lanes), health view and detection diagnostics, terminal view cataloging and preview mechanics, live refresh loops, and demo fixture injection.

Sources: `[packages/tui/src/stylize.ts:1-26]`, `packages/tui/src/topology/canvas.ts`, `[packages/tui/src/pulse/pulse-model.ts:1-63]`, `[packages/tui/src/terminals/terminal-model.ts:1-54]`

---

## 1. Topology Canvas and Glyph Styles

The topology view renders agent graphs and structural hierarchies using configurable rendering styles. The default style is `hatchet`, which avoids font dependence and character corruption by relying on box-drawing characters and clean block alignments. An alternative `braille` renderer offers sub-cell density graphs when truecolor environments permit `[packages/tui/test/topology-view.test.ts:60-66]`.

The topology rendering subsystem coordinates layout calculations, canvas projection, and glyph selection. Nodes in the graph carry explicit status mappings (`active`, `idle`, `stalled`, `unknown`) translated through `rowStatusGlyph` and runtime mark definitions `[packages/tui/src/navigator.ts:18]`.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Rig Topology Graph"] --> B["Hatchet Box Canvas"]
      B --> C["Braille Sub-cell Graph"]
      A --> D["Agent Node Status Glyphs"]
    end

    subgraph "Code Entity Space"
      E["spikeFixtureGraph() in fixture.ts"] --> F["renderScreen() in render.ts"]
      F --> G["packages/tui/src/topology/canvas.ts"]
      G --> H["packages/tui/src/topology/styles/hatchet.ts"]
      G --> I["packages/tui/src/topology/styles/braille.ts"]
      D --> J["packages/tui/src/topology/glyphs.ts"]
    end

    A -.-> E
    B -.-> H
    C -.-> I
    D -.-> J
```
*Figure 1: Bridging Natural Language Topology Concepts to Code Entities in `packages/tui/src/topology`.*

Sources: `[packages/tui/test/topology-view.test.ts:1-144]`, `packages/tui/src/topology/canvas.ts`, `packages/tui/src/topology/layout.ts`, `packages/tui/src/topology/styles/hatchet.ts`, `packages/tui/src/topology/styles/braille.ts`, `packages/tui/src/topology/glyphs.ts`, `[packages/tui/src/navigator.ts:1-124]`

---

## 2. Stylization Pass and Theming Engine

Stylization in OpenRig occurs *after* layout computation (`renderScreen`), keeping hit maps and screen geometries purely based on plain text dimensions. The `stylizeLines` pass injects zero-width SGR terminal escape sequences `[packages/tui/src/stylize.ts:1-6]`. 

### Invariant Guarantee
The stylization engine enforces a strict invariant across all rendered frames:
$$\text{stripAnsi}(\text{styled}[i]) === \text{plain}[i]$$
This guarantees that styling can never displace a hit target, alter column alignments, or shear a terminal frame `[packages/tui/src/stylize.ts:3-6]`.

### Semantic Token Architecture
The theme system (`packages/tui/src/theme.ts`) maps semantic tokens to truecolor RGB tuples, 256-color xterm indices, and basic 16-color SGR codes. 

| Semantic Token | Meaning / Role | Truecolor RGB |
| :--- | :--- | :--- |
| `accent` | Selection, active links, and primary blue UI elements | `[111, 168, 255]` |
| `warn` | Blocked states, attention required, and amber highlights | `[244, 190, 92]` |
| `error` | Failures, down hosts, and crashed runtimes | `[224, 108, 117]` |
| `ok` | Healthy and running states | `[152, 195, 121]` |
| `info` | Informational or blocked-class accent | `[143, 184, 216]` |
| `dim` | Secondary metadata and helper text | `[109, 116, 128]` |
| `chrome` | Borders, branch guides, and structural rules | `[78, 105, 145]` |

Color degradation is handled automatically by `detectColorMode()`, falling back from `truecolor` to `256`, `16`, or `none` (`NO_COLOR` / `TERM=dumb`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Color Mode Detection"] --> B["Semantic Token Mapping"]
      B --> C["Post-Layout Stylize Pass"]
      C --> D["Ansi Strip Invariant Validation"]
    end

    subgraph "Code Entity Space"
      E["detectColorMode() in theme.ts"] --> F["createStyle() in theme.ts"]
      B --> G["PALETTE Record in theme.ts"]
      C --> H["stylizeLines() in stylize.ts"]
      H --> I["paintInline() / paintExplorer()"]
      D --> J["stripAnsi() in theme.ts"]
    end

    A -.-> E
    B -.-> G
    C -.-> H
    D -.-> J
```
*Figure 2: The Theme and Stylize Invariant Data Pipeline.*

Sources: `[packages/tui/src/stylize.ts:1-128]`, `packages/tui/src/theme.ts`

---

## 3. Pulse Model and Exception/Lane Architecture

The `Pulse` view (`packages/tui/src/pulse/`) provides an executive view of fleet anomalies and work distribution. It comprises an exception section and a three-lane execution matrix (`NOW`, `JUST FINISHED`, `UP NEXT`) `[packages/tui/src/pulse/pulse-model.ts:1-63]`.

### Data Structures and Sections
* **Exceptions (`PulseExceptionSection`)**: Categorized into three ordered priority bands:
  1. `NEEDS YOU` (`▲`, `error`/`warn`): Human attention required.
  2. `PARKED WITH BATON` (`◌`, `warn`): In-progress queue items whose owner agents are idle or detached without handoff.
  3. `BLOCKED ON AGENTS` (`⧗`, `info`): Execution items blocked on upstream agent dependencies.
* **Execution Lanes (`PulseLane`)**:
  * `NOW`: Active seats (`terminalActive: true`) coupled with their current queue items.
  * `JUST FINISHED`: Completed or handed-off items sorted by descending update timestamps.
  * `UP NEXT`: Unclaimed pending queue items in served order, capped with an overflow indicator (`…`).

Per-cell selection (`PulseLaneRow.selected`) and fresh-output flashes (`PulseLaneRow.flashed`) ensure highlights apply exclusively to individual table cells rather than sprawling across multi-column rows `[packages/tui/src/pulse/render-pulse.ts:98-110]`.

Sources: `[packages/tui/src/pulse/pulse-model.ts:1-158]`, `[packages/tui/src/pulse/render-pulse.ts:1-131]`, `packages/tui/test/pulse-view.test.ts`

---

## 4. Health View and Diagnostics

The Health subsystem aggregates daemon telemetry, host reachability, and snapshot error arrays to present operational status.
* **Separation of Concerns**: INFO severity items are strictly separated from unknown assessments. Stale or unavailable reads are surfaced explicitly rather than defaulting to fabricated optimism (`HealthProjectionService`, `HealthObservationSource`) `[packages/daemon/src/domain/health-detectors.ts:155-183]`.
* **Empty Findings Invariant**: An empty findings list does *not* equate to a healthy verdict without explicit verification state.
* **Diagnostics Integration**: Health check items link directly into CLI diagnosis commands (`rig health diagnose`, `rig health diagnosis list`) and crash cart recovery flows `[docs/reference/health-diagnosis.md:1-46]`.

Sources: `[packages/daemon/src/domain/health-detectors.ts:1-183]`, `[docs/reference/health-diagnosis.md:1-50]`

---

## 5. Terminal Journey and Preview Pipeline

The terminal view cataloging system (`packages/tui/src/terminals/terminal-model.ts`) enables operators to inspect saved view configurations and derived rig terminal layouts before spawning terminal multiplexer spaces `[packages/tui/src/terminals/terminal-model.ts:39-54]`.

### Data Flow
1. **Catalog Read**: `readTerminals()` queries the daemon client via `client.terminalViews()` to populate saved and derived view descriptors `[packages/tui/src/terminals/terminal-model.ts:39-48]`.
2. **Preview Generation**: Selecting a terminal entry triggers `client.previewTerminal(view)`, returning a `TerminalPreview` object containing layout dimensions, page breakdowns, and readiness metrics (`ready`, `absent`, `degraded`) `[packages/tui/src/terminals/terminal-model.ts:17-30]`.
3. **Herdr Space Dispatch**: Opening a terminal view instantiates the inspected plan via the native Herdr integration layer.

Sources: `[packages/tui/src/terminals/terminal-model.ts:1-135]`

---

## 6. Live Refresh, Demo Data and Motion Discipline

### Live Refresh and Motion Lifecycle
The TUI maintains a live polling loop governed by `FleetSnapshot` updates. Animation and motion are strictly budgeted:
* **Motion Kill-Switches**: `reducedMotion()` inspects `OPENRIG_REDUCED_MOTION` or `REDUCED_MOTION` environment variables to substitute static markers for animated spinners `[packages/tui/src/motion.ts:1-17]`.
* **Spinner Semantics**: Spinners indicate active loading phases rather than data absence. Settled empty results render static honesty messages rather than empty animation loops.

### Demo Data Mode
When invoked with `--demo`, the TUI bypasses daemon socket hydration and loads `demoSnapshot()` (`packages/tui/src/demo-data.ts`). This fixture supplies deterministic rigs, pods, specs, needs arrays, pulse models, and execution missions for testing, evaluation, and offline demonstrations `[packages/tui/src/demo-data.ts:1-120]`.

Sources: `packages/tui/test/motion.test.ts`, `packages/tui/src/demo-data.ts`

---

# Page: Crash Cart and Recovery Cockpit

# Crash Cart and Recovery Cockpit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/crash-cart.ts](packages/cli/src/commands/crash-cart.ts)
- [packages/daemon/src/domain/crash-cart-conductor.ts](packages/daemon/src/domain/crash-cart-conductor.ts)
- [packages/daemon/src/routes/crash-cart.ts](packages/daemon/src/routes/crash-cart.ts)
- [packages/daemon/test/crash-cart-conductor.test.ts](packages/daemon/test/crash-cart-conductor.test.ts)
- [packages/daemon/test/crash-cart-route.test.ts](packages/daemon/test/crash-cart-route.test.ts)
- [packages/tui/src/crash-cart/from-emit.ts](packages/tui/src/crash-cart/from-emit.ts)
- [packages/tui/src/crash-cart/ledger-explorer.ts](packages/tui/src/crash-cart/ledger-explorer.ts)
- [packages/tui/src/crash-cart/render-crash-cart.ts](packages/tui/src/crash-cart/render-crash-cart.ts)
- [packages/tui/src/crash-cart/restore-lifecycle.ts](packages/tui/src/crash-cart/restore-lifecycle.ts)
- [packages/tui/test/crash-cart-from-emit.test.ts](packages/tui/test/crash-cart-from-emit.test.ts)
- [packages/tui/test/crash-cart-in-shell.test.ts](packages/tui/test/crash-cart-in-shell.test.ts)
- [packages/tui/test/crash-cart-restore-lifecycle.test.ts](packages/tui/test/crash-cart-restore-lifecycle.test.ts)
- [packages/tui/test/crash-cart-restore-render.test.ts](packages/tui/test/crash-cart-restore-render.test.ts)
- [packages/tui/test/ledger-explorer.test.ts](packages/tui/test/ledger-explorer.test.ts)

</details>



This LEAF page covers the technical architecture and implementation of the OpenRig Terminal UI (TUI) Crash Cart, daemon-down recovery cockpit, ledger-fed explorer sidebar, background conductor routing, and the per-rig/per-seat restore lifecycle.

---

## Purpose and Scope

When the OpenRig daemon process terminates unexpectedly or is found not running on bootstrap, the TUI enters a recovery state rather than failing outright. The crash cart rendering pipeline extracts state directly from durable SQLite ledgers without requiring a live daemon HTTP loop, presents an honest accounting of stopped work, and exposes batch restoration via the background `RestoreConductor` route [packages/daemon/src/domain/crash-cart-conductor.ts:1-11]().

Sources:
- `packages/daemon/src/domain/crash-cart-conductor.ts:1-11`

---

## 1. Daemon-Down Detection and CLI Discovery (`rig crash-cart --json`)

The entry point for crash recovery diagnostics is the public CLI command `rig crash-cart --json` [packages/cli/src/commands/crash-cart.ts:7-15](). This command performs a read-only evaluation of daemon health, process liveness, and ledger persistence, returning a standardized JSON envelope (`CrashCartEmit`) [packages/cli/src/commands/crash-cart.ts:19-24]().

```mermaid
graph TD
    NL["Natural Language Space: Daemon-Down Recovery Evaluation"] --> CLI[cliCommandsCrashCart]
    subgraph CodeEntitySpace
        CLI --> |"invokes"| A["crashCartCommand()"]
        A --> |"executes"| B["realEmit()"]
        B --> |"calls"| C["cc.resolveDaemonState()"]
        B --> |"calls"| D["cc.isProcessAlive()"]
        B --> |"calls"| E["cc.loadCrashCartDiscovery()"]
        C & D & E --> F["CrashCartEmit"]
    end
```
*Diagram 1: Bridging natural language recovery evaluation to `crash-cart.ts` functions.*

Sources:
- `packages/cli/src/commands/crash-cart.ts:1-130`
- `packages/tui/src/crash-cart/from-emit.ts:1-64`

---

## 2. TUI Crash Cart Rendering and Ledger Explorer Integration

When the TUI detects a dead or missing daemon via `probeCrashCart()`, it renders the crash cart split-pane cockpit [packages/tui/src/crash-cart/render-crash-cart.ts:123-134](). The left sidebar is powered by `buildLedgerExplorer()`, feeding rig identities directly from the crash-cart discovery JSON without executing a second read path [packages/tui/src/crash-cart/ledger-explorer.ts:26-33]().

```mermaid
graph TD
    NL["Natural Language Space: Ledger-Fed Explorer & Cockpit Rendering"] --> TUI[tuiCrashCartPipeline]
    subgraph CodeEntitySpace
        TUI --> |"maps via"| A["crashCartRenderOpts()"]
        A --> |"builds model"| B["buildCrashCartModel()"]
        A --> |"builds explorer"| C["buildLedgerExplorer()"]
        B --> D["renderCrashCartView()"]
        C --> E["LedgerExplorer"]
    end
```
*Diagram 2: Bridging natural language cockpit rendering to `from-emit.ts`, `render-crash-cart.ts`, and `ledger-explorer.ts` entities.*

### Layout Sections
1. **Header**: `renderCrashCartHeader()` displays `◌ daemon not running` with honest uptime and reason telemetry [packages/tui/src/crash-cart/render-crash-cart.ts:31-40]().
2. **Found on Host**: `renderFoundOnHost()` lists discovered rigs with padded column alignment, seat counts, and resumable session tallies [packages/tui/src/crash-cart/render-crash-cart.ts:44-62]().
3. **Where Work Stopped**: `renderWhereWorkStopped()` enumerates in-progress queue items (`qitem`) from durable ledgers [packages/tui/src/crash-cart/render-crash-cart.ts:66-84]().
4. **Actions Block**: Highlights the primary `⏎ RESTORE EVERYTHING` action row [packages/tui/src/crash-cart/render-crash-cart.ts:87-103]().

Sources:
- `packages/tui/src/crash-cart/render-crash-cart.ts:1-135`
- `packages/tui/src/crash-cart/ledger-explorer.ts:1-34`

---

## 3. Conductor Architecture and Background Fleet Restore

Fleet restoration is governed daemon-side by `RestoreConductor` and exposed via `/api/crash-cart/restore-fleet` [packages/daemon/src/domain/crash-cart-conductor.ts:44-90](), [packages/daemon/src/routes/crash-cart.ts:105-152]().

To prevent gateway timeouts during multi-rig recovery, the route implements an asynchronous **on-commit design**: the POST endpoint instantiates a background task, assigns a `fleetAttemptId`, and answers immediately with HTTP `202 Accepted` [packages/daemon/src/routes/crash-cart.ts:105-152](). Clients poll the status endpoint for incremental rollups [packages/daemon/test/crash-cart-route.test.ts:46-50]().

### Core Rules Enforced by `RestoreConductor`
- **Kernel-First Ordering**: The supervisor (`kernel` rig) is always restored before application rigs (`listRigsInKernelFirstOrder`) [packages/daemon/src/domain/crash-cart-conductor.ts:32-34]().
- **Best-Effort Continuation**: Failure in one rig never halts the fleet; the failed rig receives the outcome `failed` while subsequent rigs proceed [packages/daemon/src/domain/crash-cart-conductor.ts:83-87]().
- **Stop-Before-Next-Rig Cancellation**: Cancellation signals are polled at rig boundaries. An in-flight rig completes, but unreached rigs are marked `not_attempted` with explicit reasons and remediation [packages/daemon/src/domain/crash-cart-conductor.ts:64-72]().

Sources:
- `packages/daemon/src/domain/crash-cart-conductor.ts:1-138`
- `packages/daemon/src/routes/crash-cart.ts:1-182`

---

## 4. Restore Lifecycle, Triage, and Shell Integration

Once restoration finishes or is monitored mid-run, the TUI renders `renderRestoreLifecycleView()` within the standard explorer shell [packages/tui/src/crash-cart/render-crash-cart.ts:168-178](), [packages/tui/test/crash-cart-in-shell.test.ts:84-130]().

| Phase / Verdict | Rendering Behavior | Key Code Symbols |
| :--- | :--- | :--- |
| **Running** | Displays `RESTORING FLEET`, per-rig progress indicators, and the `c cancel` affordance. | `renderRestoreLifecycleView()` (running branch) [packages/tui/src/crash-cart/render-crash-cart.ts:168-178]() |
| **Done (Mixed / Failed)** | Renders the verdict header (`⚠` or `✗`), followed by unclipped triage rows (`NEEDS ATTENTION`) mapping exact remediation instructions per seat. | `renderTriage()` [packages/tui/src/crash-cart/render-crash-cart.ts:9](), `buildRestoreLifecycleVM()` [packages/tui/src/crash-cart/restore-lifecycle.ts:5]() |
| **Detached** | Explicitly notifies the operator that the restore continues on the daemon, providing `r reattach` and `c cancel` actions. | `renderRestoreLifecycleView()` (detached branch) [packages/tui/test/crash-cart-restore-render.test.ts:63-88]() |

Sources:
- `packages/tui/src/crash-cart/render-crash-cart.ts:1-278`
- `packages/tui/test/crash-cart-in-shell.test.ts:1-238`
- `packages/tui/test/crash-cart-restore-render.test.ts:1-139`

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/domain/graph-projection.ts](packages/daemon/src/domain/graph-projection.ts)
- [packages/daemon/test/graph-projection-pl019.test.ts](packages/daemon/test/graph-projection-pl019.test.ts)
- [packages/daemon/test/graph-projection.test.ts](packages/daemon/test/graph-projection.test.ts)
- [packages/ui/src/components/AppShell.tsx](packages/ui/src/components/AppShell.tsx)
- [packages/ui/src/components/Explorer.tsx](packages/ui/src/components/Explorer.tsx)
- [packages/ui/src/components/RigGraph.tsx](packages/ui/src/components/RigGraph.tsx)
- [packages/ui/src/components/RigNode.tsx](packages/ui/src/components/RigNode.tsx)
- [packages/ui/src/components/SharedDetailDrawer.tsx](packages/ui/src/components/SharedDetailDrawer.tsx)
- [packages/ui/src/lib/edge-styles.ts](packages/ui/src/lib/edge-styles.ts)
- [packages/ui/src/lib/graph-layout.ts](packages/ui/src/lib/graph-layout.ts)
- [packages/ui/src/routes.tsx](packages/ui/src/routes.tsx)
- [packages/ui/test/app-shell.test.tsx](packages/ui/test/app-shell.test.tsx)
- [packages/ui/test/explorer-mobile-zindex-layering.test.tsx](packages/ui/test/explorer-mobile-zindex-layering.test.tsx)
- [packages/ui/test/graph-layout.test.ts](packages/ui/test/graph-layout.test.ts)
- [packages/ui/test/rig-graph.test.tsx](packages/ui/test/rig-graph.test.tsx)

</details>



The Web UI (`packages/ui`) serves as the browser-based control plane and graphical console for OpenRig [packages/ui/src/components/AppShell.tsx:1-22](). Built on React, TanStack Router [packages/ui/src/routes.tsx:1-19](), and Tailwind CSS, it offers a real-time window into multi-agent topologies, tmux/cmux terminal sessions, event feeds, and system configuration. 

This page provides a high-level architectural overview of the web console. For granular technical specifications, consult the child pages linked below:
- [App Shell, Routing and Topology Graph](#10.1) — `AppShell` chrome, navigation rail, Explorer trees, `RigGraph`, `RigNode`, layout engines, and detail drawers [packages/ui/src/components/AppShell.tsx:1-48](), [packages/ui/src/components/RigGraph.tsx:1-24]().
- [Terminal Views and Live Previews](#10.2) — Focused terminals, progressive streaming, preview popovers, and WebSocket brokers.
- [Feeds, Attention and Seat Details](#10.3) — "For You" feeds, activity classifiers, storytelling cards, and `LiveNodeDetails` [packages/ui/src/routes.tsx:36]().
- [Library, Specs Review and Design System](#10.4) — Specification libraries, skill details, design tokens, and `shadcn` components [packages/ui/src/routes.tsx:44-50]().

---

### Console Architecture and Component Hierarchy

The console organizes layout around a universal shell layout contract [packages/ui/src/components/AppShell.tsx:3-21](), routing requests via TanStack Router [packages/ui/src/routes.tsx:79-90]() to specialized views, and rendering topological structures using React Flow [packages/ui/src/components/RigGraph.tsx:1-4]().

Title: Web UI Architecture Overview
```mermaid
graph TD
    RootRoute["packages/ui/src/routes.tsx:createRootRoute"] --> AppShell["packages/ui/src/components/AppShell.tsx:AppShell"]
    AppShell --> Rail["Navigation Rail"]
    AppShell --> Explorer["packages/ui/src/components/Explorer.tsx:Explorer"]
    AppShell --> SharedDetailDrawer["packages/ui/src/components/SharedDetailDrawer.tsx:SharedDetailDrawer"]
    AppShell --> Outlet["TanStack Router Outlet"]
    Outlet --> RigGraph["packages/ui/src/components/RigGraph.tsx:RigGraph"]
    RigGraph --> RigNode["packages/ui/src/components/RigNode.tsx:RigNode"]
```
Sources: [packages/ui/src/components/AppShell.tsx:1-48](), [packages/ui/src/routes.tsx:79-90](), [packages/ui/src/components/RigGraph.tsx:1-78](), [packages/ui/src/components/RigNode.tsx:79-86]()

---

## 10.1 App Shell, Routing and Topology Graph

The core application layout is managed by `AppShell`, which enforces a desktop layout consisting of a 48px navigation rail, a 280px `Explorer` tree sidebar (`Explorer.tsx`), a flexible center workspace, and a conditional detail drawer (`SharedDetailDrawer`) [packages/ui/src/components/AppShell.tsx:1-46](). 

Navigation routes are defined in `routes.tsx` using `createRootRoute` and nested route segments supporting hosts, rigs, pods, and seats [packages/ui/src/routes.tsx:79-128](). Topological maps are rendered via `RigGraph` and `RigNode`, combining state projections from the daemon into React Flow nodes with hierarchical tree layouts [packages/ui/src/components/RigGraph.tsx:1-78](), [packages/ui/src/lib/graph-layout.ts:1-52]().

For detailed mechanics on routing trees, layout calculations, and drawer selection states, see [App Shell, Routing and Topology Graph](#10.1).

Sources: [packages/ui/src/components/AppShell.tsx:1-203](), [packages/ui/src/routes.tsx:1-177](), [packages/ui/src/components/RigGraph.tsx:1-122](), [packages/ui/src/lib/graph-layout.ts:1-52]()

---

## 10.2 Terminal Views and Live Previews

Interacting with underlying agent processes requires deep terminal integration. The Web UI mounts focused and progressive terminal views that communicate with the daemon over WebSockets. Users can launch terminal streams, inspect pane states, trigger `cmux` surfaces, and view live interactive card previews directly from node elements [packages/ui/src/components/RigNode.tsx:18-72]().

For deeper coverage of terminal streaming mechanics and runner bindings, see [Terminal Views and Live Previews](#10.2).

Sources: [packages/ui/src/components/RigNode.tsx:18-72]()

---

## 10.3 Feeds, Attention and Seat Details

To help operators triage fleet events, the UI provides a "For You" recommendation and activity feed driven by custom classification logic [packages/ui/src/routes.tsx:43](). Seat details, token consumption counters, and active work qitems (`CurrentQitemSummary`) are surfaced both in the Explorer tree and node inspection cards [packages/ui/src/components/Explorer.tsx:132-176](), [packages/ui/src/components/RigNode.tsx:55-64]().

For details on activity indicators, attention signals, and storytelling cards, see [Feeds, Attention and Seat Details](#10.3).

Sources: [packages/ui/src/components/Explorer.tsx:132-176](), [packages/ui/src/components/RigNode.tsx:25-72](), [packages/ui/src/routes.tsx:43]()

---

## 10.4 Library, Specs Review and Design System

The specification library surfaces trees for agent specs, plugin details, and YAML configuration reviews [packages/ui/src/routes.tsx:44-50](). These interfaces rely on the system's underlying design tokens (`globals.css`) and modular components to maintain consistent styling across review flows and wizards.

For information on spec validation pipelines, library browsers, and design tokens, see [Library, Specs Review and Design System](#10.4).

Sources: [packages/ui/src/routes.tsx:44-50]()

---

### Data Projection Pipeline

The topology rendering process transforms backend database relations and session inventories into interactive React Flow structures.

Title: Topology Dataflow Pipeline
```mermaid
graph LR
    DB["Database Records @ packages/daemon/src/domain/types.ts"] --> Proj["packages/daemon/src/domain/graph-projection.ts:projectRigToGraph"]
    Proj --> Flow["ReactFlowGraph Structure"]
    Flow --> Layout["packages/ui/src/lib/graph-layout.ts:applyTreeLayout"]
    Layout --> Render["packages/ui/src/components/RigNode.tsx:RigNode"]
```
Sources: [packages/daemon/src/domain/graph-projection.ts:100-115](), [packages/ui/src/lib/graph-layout.ts:49-55](), [packages/ui/src/components/RigNode.tsx:79-86]()

---

# Page: App Shell, Routing and Topology Graph

# App Shell, Routing and Topology Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/domain/graph-projection.ts](packages/daemon/src/domain/graph-projection.ts)
- [packages/daemon/test/graph-projection-pl019.test.ts](packages/daemon/test/graph-projection-pl019.test.ts)
- [packages/daemon/test/graph-projection.test.ts](packages/daemon/test/graph-projection.test.ts)
- [packages/ui/src/components/AppShell.tsx](packages/ui/src/components/AppShell.tsx)
- [packages/ui/src/components/ContextUsageRing.tsx](packages/ui/src/components/ContextUsageRing.tsx)
- [packages/ui/src/components/Explorer.tsx](packages/ui/src/components/Explorer.tsx)
- [packages/ui/src/components/RigGraph.tsx](packages/ui/src/components/RigGraph.tsx)
- [packages/ui/src/components/RigNode.tsx](packages/ui/src/components/RigNode.tsx)
- [packages/ui/src/components/SharedDetailDrawer.tsx](packages/ui/src/components/SharedDetailDrawer.tsx)
- [packages/ui/src/components/topology/HostMultiRigGraph.tsx](packages/ui/src/components/topology/HostMultiRigGraph.tsx)
- [packages/ui/src/components/topology/HybridTopologyNodes.tsx](packages/ui/src/components/topology/HybridTopologyNodes.tsx)
- [packages/ui/src/components/topology/RigGroupNode.tsx](packages/ui/src/components/topology/RigGroupNode.tsx)
- [packages/ui/src/components/topology/TopologyTableView.tsx](packages/ui/src/components/topology/TopologyTableView.tsx)
- [packages/ui/src/components/topology/topology-overlay-context.tsx](packages/ui/src/components/topology/topology-overlay-context.tsx)
- [packages/ui/src/lib/edge-styles.ts](packages/ui/src/lib/edge-styles.ts)
- [packages/ui/src/lib/graph-layout.ts](packages/ui/src/lib/graph-layout.ts)
- [packages/ui/src/lib/topology-activity.ts](packages/ui/src/lib/topology-activity.ts)
- [packages/ui/src/routes.tsx](packages/ui/src/routes.tsx)
- [packages/ui/test/app-shell.test.tsx](packages/ui/test/app-shell.test.tsx)
- [packages/ui/test/explorer-mobile-zindex-layering.test.tsx](packages/ui/test/explorer-mobile-zindex-layering.test.tsx)
- [packages/ui/test/graph-layout.test.ts](packages/ui/test/graph-layout.test.ts)
- [packages/ui/test/p5-1-table-cmux.test.tsx](packages/ui/test/p5-1-table-cmux.test.tsx)
- [packages/ui/test/p5-2-bounce-rig-expand-persistence.test.tsx](packages/ui/test/p5-2-bounce-rig-expand-persistence.test.tsx)
- [packages/ui/test/p5-2-host-multi-rig-graph.test.tsx](packages/ui/test/p5-2-host-multi-rig-graph.test.tsx)
- [packages/ui/test/p5-3-topology-activity.test.ts](packages/ui/test/p5-3-topology-activity.test.ts)
- [packages/ui/test/rig-graph.test.tsx](packages/ui/test/rig-graph.test.tsx)
- [packages/ui/test/topology-perf-table-large-n.test.tsx](packages/ui/test/topology-perf-table-large-n.test.tsx)
- [packages/ui/test/topology-view-mode.test.tsx](packages/ui/test/topology-view-mode.test.tsx)

</details>



## Purpose and Scope
This document details the architecture, routing implementation, layout contracts, and topology graph projection of the OpenRig Web UI. It covers the `AppShell` container component [`packages/ui/src/components/AppShell.tsx:1-45`](), TanStack Router route definitions [`packages/ui/src/routes.tsx:1-90`](), the `Explorer` tree sidebar [`packages/ui/src/components/Explorer.tsx:1-60`](), daemon-side graph projection [`packages/daemon/src/domain/graph-projection.ts:1-100`](), client-side tree layout [`packages/ui/src/lib/graph-layout.ts:33-163`](), the `RigGraph` and `RigNode` React Flow components [`packages/ui/src/components/RigGraph.tsx:1-125`](), [`packages/ui/src/components/RigNode.tsx:75-150`](), and the `TopologyTableView` component [`packages/ui/src/components/topology/TopologyTableView.tsx:1-74`]().

Sources:
- `packages/ui/src/components/AppShell.tsx:1-45` [packages/ui/src/components/AppShell.tsx:1-45]()
- `packages/ui/src/routes.tsx:1-90` [packages/ui/src/routes.tsx:1-90]()
- `packages/ui/src/components/Explorer.tsx:1-60` [packages/ui/src/components/Explorer.tsx:1-60]()
- `packages/daemon/src/domain/graph-projection.ts:1-100` [packages/daemon/src/domain/graph-projection.ts:1-100]()
- `packages/ui/src/lib/graph-layout.ts:33-163` [packages/ui/src/lib/graph-layout.ts:33-163]()

---

## 1. App Shell Architecture and Layout Contract

The OpenRig web console uses a multi-pane layout contract comprising a 48px navigation rail, a 280px `Explorer` sidebar, a flexible center workspace, and a ~720px `SharedDetailDrawer` [`packages/ui/src/components/AppShell.tsx:1-22`](). 

The `AppShell` component manages global UI contexts including `DrawerSelectionContext` and `DiscoveryPlacementContext` [`packages/ui/src/components/AppShell.tsx:66-90`](). The navigation rail (`RAIL_ICONS`) renders 6 destination links (`Dashboard`, `Topology`, `For You`, `Project`, `Library`, `Settings`) and 2 persistent agent chat entry points (`Advisor`, `Operator`) [`packages/ui/src/components/AppShell.tsx:132-203`]().

Diagram: App Shell Layout and Chrome Wiring (Code-Space Bridge)
```mermaid
graph TD
    Root["rootRoute (routes.tsx)"] --> AppShell["AppShell.tsx"]
    AppShell --> Rail["RAIL_ICONS (48px)"]
    AppShell --> Explorer["Explorer.tsx (280px)"]
    AppShell --> Center["Center Workspace Outlet"]
    AppShell --> Drawer["SharedDetailDrawer.tsx"]
    
    Rail -->|"/topology"| HostScope["HostScopePage (ScopePages.ts)"]
    Rail -->|"/settings"| Settings["SettingsCenter (SettingsCenter.tsx)"]
    Explorer -->|ExplorerSurface| TreeViews["TopologyTreeView / SpecsTreeView"]
```
Sources:
- `packages/ui/src/components/AppShell.tsx:1-203` [packages/ui/src/components/AppShell.tsx:1-203]()
- `packages/ui/src/routes.tsx:79-90` [packages/ui/src/routes.tsx:79-90]()

---

## 2. TanStack Routing and Route Tree

Routing is driven by TanStack Router configured in [`packages/ui/src/routes.tsx:14-90`](). The root route wraps all child views with query client providers, daemon health monitoring, and the `AppShell` component [`packages/ui/src/routes.tsx:79-90`]().

Key route hierarchies include:
- Index route (`/`) mapped to `Dashboard` [`packages/ui/src/routes.tsx:96-100`]()
- Topology routes (`/topology`, `/topology/rig/$rigId`, `/topology/pod/$rigId/$podName`, `/topology/seat/$rigId/$logicalId`) mapped to scope pages [`packages/ui/src/routes.tsx:106-128`]()
- Project workspace and scope routes (`/project`, `/project/mission/$missionId`, `/project/slice/$sliceId`) [`packages/ui/src/routes.tsx:136-152`]oid
- Library and spec review pages (`/specs`, skill details, plugin details) [`packages/ui/src/routes.tsx:44-49`]()

Sources:
- `packages/ui/src/routes.tsx:1-177` [packages/ui/src/routes.tsx:1-177]()

---

## 3. Explorer Subsystem and Tree Surfaces

The `Explorer` component [`packages/ui/src/components/Explorer.tsx:1-75`] renders the contextual sidebar based on the current `ExplorerSurface` type (`topology`, `project`, `specs`, `for-you`, `settings`, or `none`) [`packages/ui/src/components/Explorer.tsx:33-40`](). 

It evaluates mount suppression via `shouldSuppressExplorerMount` (e.g., suppressing topology trees on narrow mobile viewports where `isWideLayout` is false) [`packages/ui/src/components/Explorer.tsx:54-59`](). Depending on the active surface, it delegates to specialized trees such as `TopologyTreeView`, `ProjectTreeView`, `SpecsTreeView`, or `SettingsExplorer` [`packages/ui/src/components/Explorer.tsx:18-21`]().

Sources:
- `packages/ui/src/components/Explorer.tsx:1-75` [packages/ui/src/components/Explorer.tsx:1-75]()

---

## 4. Topology Graph: Projection and Layout

Topology graphs are projected from SQLite relations on the daemon side and laid out client-side using React Flow.

### Daemon-Side Projection
The daemon function `projectRigToGraph` [`packages/daemon/src/domain/graph-projection.ts:100-173`] transforms `RigGraphInput` (nodes, edges, sessions, pods) and inventory overlays into React Flow graph structures (`ReactFlowGraph`) [`packages/daemon/src/domain/graph-projection.ts:70-73`](). It computes effective startup status, maps bindings, associates pod containers, and aggregates qitem metrics [`packages/daemon/src/domain/graph-projection.ts:100-173`]().

### Client-Side Layout
Client-side layout computation is handled by `applyTreeLayout` [`packages/ui/src/lib/graph-layout.ts:49-163`], which measures pod groups, organizes member nodes into column-bounded grids (`MAX_POD_COLUMNS = 3`), and arranges standalone nodes vertically using single-column or hierarchical edge spacing [`packages/ui/src/lib/graph-layout.ts:33-163`]().

Diagram: Topology Graph Data Flow and Projection Pipeline (Code-Space Bridge)
```mermaid
graph TD
    DB[("SQLite DB (daemon persist)")] -->|"RigWithRelations Sessions Pods"| DaemonProj["projectRigToGraph() (graph-projection.ts)"]
    DaemonProj -->|"ReactFlowGraph nodes/edges"| APIEndpoint["GET /api/rigs/:id/graph"]
    APIEndpoint -->|"useRigGraph() hook"| RigGraphComp["RigGraph.tsx"]
    RigGraphComp -->|"applyTreeLayout() (graph-layout.ts)"| ReactFlowEngine["ReactFlow Canvas"]
    ReactFlowEngine -->|Renders| RigNode["RigNode.tsx"]
    ReactFlowEngine -->|Renders| PodGroup["PodGroupNode"]
```
Sources:
- `packages/daemon/src/domain/graph-projection.ts:1-100` [packages/daemon/src/domain/graph-projection.ts:1-100]()
- `packages/ui/src/lib/graph-layout.ts:49-163` [packages/ui/src/lib/graph-layout.ts:49-163]()
- `packages/ui/src/components/RigGraph.tsx:1-125` [packages/ui/src/components/RigGraph.tsx:1-125]()

---

## 5. Node Renderer and Interaction Layer

The `RigNode` component [`packages/ui/src/components/RigNode.tsx:79-84`] renders individual agent or infrastructure nodes inside the `RigGraph` canvas.

Key responsibilities include:
- Determining agent activity state via `getActivityStateWithSource` and rendering `ActivityRing` [`packages/ui/src/components/RigNode.tsx:112-118`]().
- Displaying runtime badges, token usage summaries (`formatCompactTokenCount`), and context usage rings (`ContextUsageRing`) [`packages/ui/src/components/RigNode.tsx:23-121`]().
- Providing interactive toolbars for launching or inspecting terminal previews via `TerminalPreviewPopover` [`packages/ui/src/components/RigNode.tsx:18-19`]().
- Respecting remote read-only states (`remoteReadonly`) when viewing fleets across hosts [`packages/ui/src/components/RigNode.tsx:67-71`]().

Sources:
- `packages/ui/src/components/RigNode.tsx:25-72` [packages/ui/src/components/RigNode.tsx:25-72]()
- `packages/ui/src/components/RigNode.tsx:79-150` [packages/ui/src/components/RigNode.tsx:79-150]()

---

## 6. Detail Drawer and State Management

The `SharedDetailDrawer` component [`packages/ui/src/components/SharedDetailDrawer.tsx:1-118`] provides a unified slide-over pane anchored to the right viewport edge.

The drawer render content is governed by the `DrawerSelection` union type:
```typescript
export type DrawerSelection =
  | { type: "system"; tab?: "log" | "status" }
  | { type: "discovery" }
  | { type: "qitem"; data: QueueItemViewerData }
  | { type: "file"; data: FileViewerData }
  | { type: "sub-spec"; data: SubSpecPreviewData }
  | null;
```
When `selection` is `null`, the component returns `null` (default-closed) [`packages/ui/src/components/SharedDetailDrawer.tsx:1-118`](). Active triggers swap panel contents within a `VellumSheet` wrapper.

Sources:
- `packages/ui/src/components/SharedDetailDrawer.tsx:1-118` [packages/ui/src/components/SharedDetailDrawer.tsx:1-118]()

---

# Page: Terminal Views and Live Previews

# Terminal Views and Live Previews

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/routes/agent-images.ts](packages/daemon/src/routes/agent-images.ts)
- [packages/daemon/src/routes/rig-cmux.ts](packages/daemon/src/routes/rig-cmux.ts)
- [packages/daemon/src/routes/terminal-ws.ts](packages/daemon/src/routes/terminal-ws.ts)
- [packages/daemon/src/terminal/TerminalSessionBroker.ts](packages/daemon/src/terminal/TerminalSessionBroker.ts)
- [packages/daemon/test/fixtures/terminal-pipe-utf8.mjs](packages/daemon/test/fixtures/terminal-pipe-utf8.mjs)
- [packages/daemon/test/path-parameter-identity.test.ts](packages/daemon/test/path-parameter-identity.test.ts)
- [packages/daemon/test/rig-cmux-launch-route.test.ts](packages/daemon/test/rig-cmux-launch-route.test.ts)
- [packages/daemon/test/terminal-pipe-utf8.test.ts](packages/daemon/test/terminal-pipe-utf8.test.ts)
- [packages/daemon/test/terminal-session-broker.test.ts](packages/daemon/test/terminal-session-broker.test.ts)
- [packages/daemon/test/terminal-ws-route.test.ts](packages/daemon/test/terminal-ws-route.test.ts)
- [packages/ui/src/components/RigStatusCard.tsx](packages/ui/src/components/RigStatusCard.tsx)
- [packages/ui/src/components/RigStatusControl.tsx](packages/ui/src/components/RigStatusControl.tsx)
- [packages/ui/src/components/preview/SessionPreviewPane.tsx](packages/ui/src/components/preview/SessionPreviewPane.tsx)
- [packages/ui/src/components/terminal/FocusedTerminal.tsx](packages/ui/src/components/terminal/FocusedTerminal.tsx)
- [packages/ui/src/components/terminal/LiveTerminalProvider.tsx](packages/ui/src/components/terminal/LiveTerminalProvider.tsx)
- [packages/ui/src/components/terminal/ProgressiveTerminal.tsx](packages/ui/src/components/terminal/ProgressiveTerminal.tsx)
- [packages/ui/src/components/terminal/ScaleToFitTerminal.tsx](packages/ui/src/components/terminal/ScaleToFitTerminal.tsx)
- [packages/ui/src/components/terminal/StaticTerminalPlate.tsx](packages/ui/src/components/terminal/StaticTerminalPlate.tsx)
- [packages/ui/src/components/terminal/terminal-geometry.ts](packages/ui/src/components/terminal/terminal-geometry.ts)
- [packages/ui/src/components/topology/LaunchCmuxButton.tsx](packages/ui/src/components/topology/LaunchCmuxButton.tsx)
- [packages/ui/src/components/topology/ScopePages.tsx](packages/ui/src/components/topology/ScopePages.tsx)
- [packages/ui/src/components/topology/TerminalPreviewPopover.tsx](packages/ui/src/components/topology/TerminalPreviewPopover.tsx)
- [packages/ui/src/components/topology/TopologyTerminalView.tsx](packages/ui/src/components/topology/TopologyTerminalView.tsx)
- [packages/ui/src/components/topology/TopologyViewModeTabs.tsx](packages/ui/src/components/topology/TopologyViewModeTabs.tsx)
- [packages/ui/src/hooks/launchRigCmux.ts](packages/ui/src/hooks/launchRigCmux.ts)
- [packages/ui/src/hooks/useCmuxLaunch.ts](packages/ui/src/hooks/useCmuxLaunch.ts)
- [packages/ui/src/hooks/useNodePreview.ts](packages/ui/src/hooks/useNodePreview.ts)
- [packages/ui/test/launch-cmux-button.test.tsx](packages/ui/test/launch-cmux-button.test.tsx)
- [packages/ui/test/p5-3-activity-ring-hot-potato.test.tsx](packages/ui/test/p5-3-activity-ring-hot-potato.test.tsx)
- [packages/ui/test/p5-topology-terminal.test.tsx](packages/ui/test/p5-topology-terminal.test.tsx)
- [packages/ui/test/progressive-terminal.test.tsx](packages/ui/test/progressive-terminal.test.tsx)
- [packages/ui/test/rig-status-launch-control.test.tsx](packages/ui/test/rig-status-launch-control.test.tsx)
- [packages/ui/test/session-preview-pane.test.tsx](packages/ui/test/session-preview-pane.test.tsx)
- [packages/ui/test/static-terminal-plate.test.tsx](packages/ui/test/static-terminal-plate.test.tsx)
- [packages/ui/test/terminal-popover-multilive.test.tsx](packages/ui/test/terminal-popover-multilive.test.tsx)
- [packages/ui/test/terminal-styling-polish.test.tsx](packages/ui/test/terminal-styling-polish.test.tsx)
- [packages/ui/test/terminal-token-carry.test.ts](packages/ui/test/terminal-token-carry.test.ts)
- [packages/ui/test/topology-grid-responsive.test.ts](packages/ui/test/topology-grid-responsive.test.ts)
- [packages/ui/test/topology-view-mode-tabs-trailing.test.tsx](packages/ui/test/topology-view-mode-tabs-trailing.test.tsx)
- [packages/ui/test/xterm-input-mapper.test.ts](packages/ui/test/xterm-input-mapper.test.ts)

</details>



## Purpose and Scope
This page details the implementation of OpenRig's real-time terminal observation and intervention system. It covers the browser-side `xterm.js` wrapper components (`FocusedTerminal` and `ProgressiveTerminal`), spatial preview popovers (`TerminalPreviewPopover`), the daemon's WebSocket-backed streaming broker (`TerminalSessionBroker` and `TerminalBrokerRegistry`), and the integration points for launching sessions into `cmux` workspaces (`LaunchCmuxButton` and `rigCmuxRoutes`).

---

## 1. Terminal WebSocket Broker and Daemon Transport
OpenRig enforces a strict architectural invariant: **"No live terminal lies."** To prevent resource contention and race conditions where multiple browser clients spawn competing `tmux pipe-pane` processes for the same agent session, the daemon implements a centralized broker architecture (`TerminalSessionBroker` and `TerminalBrokerRegistry`).

When a client connects to `GET /api/terminal/:sessionName`, the route handler [packages/daemon/src/routes/terminal-ws.ts:62-67]() upgrades the connection to a WebSocket after validating bearer tokens [packages/daemon/src/routes/terminal-ws.ts:15-28]() and checking browser boundaries. The connection is registered with the singleton `TerminalBrokerRegistry`, which ensures that exactly one tmux pipe runs per session while fanning out output data to all active subscribers [packages/daemon/src/routes/terminal-ws.ts:53-59]().

Diagram: Terminal WebSocket Transport and Broker Wiring
```mermaid
graph TD
    Client["Client Browser WebSocket"] -->|"GET /api/terminal/:sessionName"| Route["registerTerminalWs [packages/daemon/src/routes/terminal-ws.ts:62-67]()"]
    Route --> Auth["terminalAuthMiddleware [packages/daemon/src/routes/terminal-ws.ts:15-28]()"]
    Auth --> Registry["TerminalBrokerRegistry [packages/daemon/src/routes/terminal-ws.ts:53-59]()"]
    Registry --> Broker["TerminalSessionBroker [packages/daemon/src/terminal/TerminalSessionBroker.ts:150-155]()"]
    Broker --> Tmux["BrokerTmux / TmuxAdapter [packages/daemon/src/terminal/TerminalSessionBroker.ts:58-72]()"]
    
    subgraph "Daemon Broker Core"
        Registry
        Broker
    end

    Sources: packages/daemon/src/routes/terminal-ws.ts:15-67, packages/daemon/src/terminal/TerminalSessionBroker.ts:58-155
```

The `TerminalSessionBroker` manages a bounded recent-output history ring (`MAX_HISTORY_BYTES`) to seed late-joining subscribers with recent terminal output [packages/daemon/src/terminal/TerminalSessionBroker.ts:31-32](). Screen snapshots use absolute cursor addressing via `screenSnapshotEscape()` to eliminate scroll drift [packages/daemon/src/terminal/TerminalSessionBroker.ts:107-125](). Input messages (`keys` or `text`) received from clients are serialized and forwarded to the underlying `BrokerTmux` adapter [packages/daemon/src/terminal/TerminalSessionBroker.ts:89-96]().

Sources: `packages/daemon/src/routes/terminal-ws.ts:15-134`, `packages/daemon/src/terminal/TerminalSessionBroker.ts:25-155`

---

## 2. Frontend Terminal Components (`FocusedTerminal` & `ProgressiveTerminal`)
The web UI provides two primary terminal rendering components built on `@xterm/xterm`:
1. `FocusedTerminal`: An always-live, interactive xterm instance connected to the daemon WebSocket broker [packages/ui/src/components/terminal/FocusedTerminal.tsx:168-179]().
2. `ProgressiveTerminal`: A progressive component that displays a static smoked-glass mirror (`StaticTerminalPlate`) by default and transitions to an opaque live xterm in place upon operator click [packages/ui/src/components/topology/TerminalPreviewPopover.tsx:57-62]().

### Sizing and Input Mapping
To prevent text selection drift caused by CSS transform scales (per `xterm.js` issue #6023), terminal scaling within containers is executed by dynamically adjusting the xterm `fontSize` rather than scaling the DOM element [packages/ui/src/components/terminal/FocusedTerminal.tsx:15-22](). Terminals adhere to the canonical geometry of `90` columns and `27` rows [packages/daemon/src/terminal/TerminalSessionBroker.ts:45-46]().

Keyboard and mouse events are decoded into structured WebSocket messages (`WsMessage`) by `mapXtermInput()`, translating ANSI escape sequences and special function keys (Tab, Enter, arrows, modifier combinations) into protocol payloads [packages/ui/src/components/terminal/FocusedTerminal.tsx:65-107]().

Diagram: xterm Input Mapping and Protocol Flow
```mermaid
graph TD
    XtermInput["xterm.js onData event"] --> Map["mapXtermInput [packages/ui/src/components/terminal/FocusedTerminal.tsx:67-107]()"]
    Map -->|Special Keys| KeyMsg["{ type: 'keys', keys: [...] }"]
    Map -->|Text Stream| TextMsg["{ type: 'text', text: '...' }"]
    KeyMsg --> WS["WebSocket send()"]
    TextMsg --> WS
    WS --> Broker["TerminalSessionBroker.input() [packages/daemon/src/terminal/TerminalSessionBroker.ts:89-96]()"]

    Sources: packages/ui/src/components/terminal/FocusedTerminal.tsx:67-107, packages/daemon/src/terminal/TerminalSessionBroker.ts:89-96
```

Sources: `packages/ui/src/components/terminal/FocusedTerminal.tsx:1-179`, `packages/daemon/src/terminal/TerminalSessionBroker.ts:45-46`

---

## 3. Preview Popovers and Topology Integration
Topology views and table rows allow operators to inspect agent terminals on demand without navigating away from the execution graph. This is managed by `TerminalPreviewPopover` [packages/ui/src/components/topology/TerminalPreviewPopover.tsx:102-113]().

The popover computes absolute screen placement relative to its anchor element using `computeTerminalPopoverPosition()`, ensuring it stays within viewport boundaries with dynamic padding and gap constraints [packages/ui/src/components/topology/TerminalPreviewPopover.tsx:78-100](). When configured with `progressive={true}`, it hosts a `ProgressiveTerminal` that avoids redundant layout reshaping by preserving the full terminal shell width across both static and live states [packages/ui/src/components/topology/TerminalPreviewPopover.tsx:57-62, 119-125]().

Sources: `packages/ui/src/components/topology/TerminalPreviewPopover.tsx:41-153`

---

## 4. Cmux Launch Orchestration (`cmux` Integration)
Operators can open entire rigs or individual seats inside `cmux` terminal workspaces using `LaunchCmuxButton` or topology view buttons [packages/ui/src/components/topology/LaunchCmuxButton.tsx:23-116](), [packages/ui/src/components/topology/TopologyTerminalView.tsx:1-138]().

The backend route `POST /api/rigs/:rigId/cmux/launch` (`rigCmuxRoutes`) orchestrates the launch sequence:
1. Validates that the target rig exists and that `cmux` is available on the host daemon [packages/daemon/src/routes/rig-cmux.ts:68-90]().
2. Inspects node inventory and filters for tmux-compatible sessions [packages/daemon/src/routes/rig-cmux.ts:92-121]().
3. Evaluates actual tmux liveness via `tmuxAdapter.hasSession()` with a bounded readiness polling loop (`READINESS_TIMEOUT_MS = 5000`, `READINESS_POLL_MS = 500`) to accommodate still-booting agent pods [packages/daemon/src/routes/rig-cmux.ts:53-54, 123-172]().
4. Constructs honest partial responses, listing successfully launched seats alongside unassigned or missing seats accompanied by failure reasons [packages/daemon/src/routes/rig-cmux.ts:90-96]().

Diagram: Cmux Launch Pipeline and Readiness Probing
```mermaid
graph TD
    Button["LaunchCmuxButton [packages/ui/src/components/topology/LaunchCmuxButton.tsx:23-131]()"] -->|"POST /api/rigs/:rigId/cmux/launch"| Route["rigCmuxRoutes [packages/daemon/src/routes/rig-cmux.ts:61-62]()"]
    Route --> Inv["nodeInventoryFn [packages/daemon/src/routes/rig-cmux.ts:92]()"]
    Route --> Probe["tmuxAdapter.hasSession [packages/daemon/src/routes/rig-cmux.ts:150]()"]
    Probe -->|Ready| Layout["CmuxLayoutService [packages/daemon/src/domain/cmux-layout-service.ts]()"]
    Layout --> Adapter["CmuxAdapter [packages/daemon/src/adapters/cmux.ts]()"]
    Route -->|Partial / Success| UIResponse["JSON Result & Status Banner [packages/ui/src/components/topology/LaunchCmuxButton.tsx:59-76]()"]

    Sources: packages/daemon/src/routes/rig-cmux.ts:61-175, packages/ui/src/components/topology/LaunchCmuxButton.tsx:23-116
```

Sources: `packages/ui/src/components/topology/LaunchCmuxButton.tsx:23-116`, `packages/daemon/src/routes/rig-cmux.ts:61-175`, `packages/ui/src/components/topology/TopologyTerminalView.tsx:1-138`

---

# Page: Feeds, Attention and Seat Details

# Feeds, Attention and Seat Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/adapters/tmux-exec.ts](packages/daemon/src/adapters/tmux-exec.ts)
- [packages/daemon/src/domain/workflow/slice-workflow-binding.ts](packages/daemon/src/domain/workflow/slice-workflow-binding.ts)
- [packages/daemon/src/domain/workflow/slice-workflow-projection.ts](packages/daemon/src/domain/workflow/slice-workflow-projection.ts)
- [packages/daemon/src/domain/workspace/getting-started-narrative.ts](packages/daemon/src/domain/workspace/getting-started-narrative.ts)
- [packages/daemon/src/routes/adapters.ts](packages/daemon/src/routes/adapters.ts)
- [packages/daemon/src/routes/missions.ts](packages/daemon/src/routes/missions.ts)
- [packages/daemon/test/adapters-routes.test.ts](packages/daemon/test/adapters-routes.test.ts)
- [packages/daemon/test/agent-image-manifest-parser.test.ts](packages/daemon/test/agent-image-manifest-parser.test.ts)
- [packages/daemon/test/agent-image-session-source.test.ts](packages/daemon/test/agent-image-session-source.test.ts)
- [packages/daemon/test/missions-complete-endpoint.test.ts](packages/daemon/test/missions-complete-endpoint.test.ts)
- [packages/daemon/test/missions-routes.test.ts](packages/daemon/test/missions-routes.test.ts)
- [packages/daemon/test/openrig-skills-router-coverage.test.ts](packages/daemon/test/openrig-skills-router-coverage.test.ts)
- [packages/daemon/test/rigspec-workspace.test.ts](packages/daemon/test/rigspec-workspace.test.ts)
- [packages/daemon/test/slice-workflow-binding.test.ts](packages/daemon/test/slice-workflow-binding.test.ts)
- [packages/daemon/test/slice-workflow-projection.test.ts](packages/daemon/test/slice-workflow-projection.test.ts)
- [packages/ui/src/components/ActivityFeed.tsx](packages/ui/src/components/ActivityFeed.tsx)
- [packages/ui/src/components/LiveNodeDetails.tsx](packages/ui/src/components/LiveNodeDetails.tsx)
- [packages/ui/src/components/SeatNotificationBanner.tsx](packages/ui/src/components/SeatNotificationBanner.tsx)
- [packages/ui/src/components/SeatOverviewSecondary.tsx](packages/ui/src/components/SeatOverviewSecondary.tsx)
- [packages/ui/src/components/SeatOverviewTable.tsx](packages/ui/src/components/SeatOverviewTable.tsx)
- [packages/ui/src/components/SystemPanel.tsx](packages/ui/src/components/SystemPanel.tsx)
- [packages/ui/src/components/feed/cards/storytelling-cards.tsx](packages/ui/src/components/feed/cards/storytelling-cards.tsx)
- [packages/ui/src/components/for-you/Feed.tsx](packages/ui/src/components/for-you/Feed.tsx)
- [packages/ui/src/components/for-you/FeedCard.tsx](packages/ui/src/components/for-you/FeedCard.tsx)
- [packages/ui/src/components/for-you/FeedCardTerminalDrill.tsx](packages/ui/src/components/for-you/FeedCardTerminalDrill.tsx)
- [packages/ui/src/components/for-you/UndoToast.tsx](packages/ui/src/components/for-you/UndoToast.tsx)
- [packages/ui/src/components/lab/CardPreviewsLab.tsx](packages/ui/src/components/lab/CardPreviewsLab.tsx)
- [packages/ui/src/components/mission-control/components/VerbActions.tsx](packages/ui/src/components/mission-control/components/VerbActions.tsx)
- [packages/ui/src/components/topology/ActivityRing.tsx](packages/ui/src/components/topology/ActivityRing.tsx)
- [packages/ui/src/components/topology/HotPotatoEdge.tsx](packages/ui/src/components/topology/HotPotatoEdge.tsx)
- [packages/ui/src/components/topology/TopologyTreeView.tsx](packages/ui/src/components/topology/TopologyTreeView.tsx)
- [packages/ui/src/components/topology/activity-card-visuals.ts](packages/ui/src/components/topology/activity-card-visuals.ts)
- [packages/ui/src/hooks/useActivityFeed.ts](packages/ui/src/hooks/useActivityFeed.ts)
- [packages/ui/src/hooks/useCompletedMissions.ts](packages/ui/src/hooks/useCompletedMissions.ts)
- [packages/ui/src/hooks/useDismissedCardIds.ts](packages/ui/src/hooks/useDismissedCardIds.ts)
- [packages/ui/src/hooks/useMission.ts](packages/ui/src/hooks/useMission.ts)
- [packages/ui/src/hooks/useMissionStatuses.ts](packages/ui/src/hooks/useMissionStatuses.ts)
- [packages/ui/src/hooks/useNeedsInputSeats.ts](packages/ui/src/hooks/useNeedsInputSeats.ts)
- [packages/ui/src/hooks/useNodeDetail.ts](packages/ui/src/hooks/useNodeDetail.ts)
- [packages/ui/src/hooks/useNodeInventory.ts](packages/ui/src/hooks/useNodeInventory.ts)
- [packages/ui/src/hooks/usePrefersReducedMotion.ts](packages/ui/src/hooks/usePrefersReducedMotion.ts)
- [packages/ui/src/hooks/useSliceTimelineMarkdown.ts](packages/ui/src/hooks/useSliceTimelineMarkdown.ts)
- [packages/ui/src/hooks/useTopologyActivity.ts](packages/ui/src/hooks/useTopologyActivity.ts)
- [packages/ui/src/lib/activity-visuals.ts](packages/ui/src/lib/activity-visuals.ts)
- [packages/ui/src/lib/attention-feed.ts](packages/ui/src/lib/attention-feed.ts)
- [packages/ui/src/lib/feed-classifier.ts](packages/ui/src/lib/feed-classifier.ts)
- [packages/ui/test/activity-elite.test.ts](packages/ui/test/activity-elite.test.ts)
- [packages/ui/test/activity-feed.test.tsx](packages/ui/test/activity-feed.test.tsx)
- [packages/ui/test/activity-visuals-pl019.test.ts](packages/ui/test/activity-visuals-pl019.test.ts)
- [packages/ui/test/attention-feed.test.ts](packages/ui/test/attention-feed.test.ts)
- [packages/ui/test/feed-card-dismiss.test.tsx](packages/ui/test/feed-card-dismiss.test.tsx)
- [packages/ui/test/feed-card-terminal-drill.test.tsx](packages/ui/test/feed-card-terminal-drill.test.tsx)
- [packages/ui/test/feed-classifier.test.ts](packages/ui/test/feed-classifier.test.ts)
- [packages/ui/test/feed-decision-band-sort.test.ts](packages/ui/test/feed-decision-band-sort.test.ts)
- [packages/ui/test/focused-terminal-lifecycle.test.ts](packages/ui/test/focused-terminal-lifecycle.test.ts)
- [packages/ui/test/focused-terminal-reconnect.test.tsx](packages/ui/test/focused-terminal-reconnect.test.tsx)
- [packages/ui/test/live-node-details.test.tsx](packages/ui/test/live-node-details.test.tsx)
- [packages/ui/test/node-selection-migration.test.tsx](packages/ui/test/node-selection-migration.test.tsx)
- [packages/ui/test/p5-trigger-sites.test.tsx](packages/ui/test/p5-trigger-sites.test.tsx)
- [packages/ui/test/storytelling-cards.test.tsx](packages/ui/test/storytelling-cards.test.tsx)
- [packages/ui/test/storytelling-feed-adapter.test.ts](packages/ui/test/storytelling-feed-adapter.test.ts)
- [packages/ui/test/storytelling-mark-complete.test.tsx](packages/ui/test/storytelling-mark-complete.test.tsx)
- [packages/ui/test/undo-toast.test.tsx](packages/ui/test/undo-toast.test.tsx)
- [packages/ui/test/use-activity-feed-attention-invalidation.test.tsx](packages/ui/test/use-activity-feed-attention-invalidation.test.tsx)
- [packages/ui/test/use-completed-missions.test.ts](packages/ui/test/use-completed-missions.test.ts)
- [packages/ui/test/use-dismissed-card-ids.test.ts](packages/ui/test/use-dismissed-card-ids.test.ts)
- [packages/ui/test/use-needs-input-seats.test.tsx](packages/ui/test/use-needs-input-seats.test.tsx)
- [packages/ui/test/verb-actions-one-click.test.tsx](packages/ui/test/verb-actions-one-click.test.tsx)
- [packages/ui/test/verb-actions-optimistic-error.test.tsx](packages/ui/test/verb-actions-optimistic-error.test.tsx)

</details>



## Purpose and Scope

This document specifies the technical architecture and implementation details for section 10.3 of the OpenRig Web UI: the For-You feed system, feed classifier, storytelling cards, real-time activity visuals, hooks, `LiveNodeDetails`, and seat overview tables [packages/ui/src/components/LiveNodeDetails.tsx:1-15](). These components comprise the web console's human attention and agent inspection layer, mapping low-level runtime telemetry and queue states into coherent operator workflows [packages/ui/src/components/for-you/Feed.tsx:1-12]().

---

## 1. For-You Feed and Classification Engine

The For-You feed acts as the central operator attention queue in the web UI [packages/ui/src/components/for-you/Feed.tsx:1-13](). It aggregates server-sent events, queue items, and attention primitives, projecting them into categorized feed cards via `classifyFeed` [packages/ui/src/lib/feed-classifier.ts]() and `useActivityFeed` [packages/ui/src/hooks/useActivityFeed.ts:1-30]().

### Feed Classification and Filtering Dataflow (Code Entity Space)

```mermaid
graph TD
    subgraph "Event Source Layer"
        SSE["subscribeTopologyEvents()\npackages/ui/src/lib/topology-events.ts"]
        QEvents["useActivityFeed()\npackages/ui/src/hooks/useActivityFeed.ts"]
    end

    subgraph "Classification & State"
        Feed["FeedComponent\npackages/ui/src/components/for-you/Feed.tsx"]
        Classifier["classifyFeed()\npackages/ui/src/lib/feed-classifier.ts"]
        SubFilter["useFeedSubscriptions()\npackages/ui/src/hooks/useFeedSubscriptions.ts"]
    end

    subgraph "Rendering Tier"
        Card["FeedCard\npackages/ui/src/components/for-you/FeedCard.tsx"]
        Story["CardShell\npackages/ui/src/components/feed/cards/storytelling-cards.tsx"]
    end

    SSE --> Feed
    QEvents --> Feed
    Feed --> Classifier
    Classifier --> SubFilter
    SubFilter --> Card
    SubFilter --> Story

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: `packages/ui/src/components/for-you/Feed.tsx:1-50`, `packages/ui/src/lib/feed-classifier.ts`, `packages/ui/src/hooks/useActivityFeed.ts:1-40`, `packages/ui/src/hooks/useFeedSubscriptions.ts`

The feed filters items dynamically based on subscription states configured in `/api/config` [packages/ui/src/components/for-you/Feed.tsx:7-12](). Action-required cards are forced active, whereas observation cards depend on audit log toggles [packages/ui/src/components/for-you/Feed.tsx:7-12]().

Sources: `packages/ui/src/components/for-you/Feed.tsx:1-50`

---

## 2. Storytelling Cards and Action Primitives

Feed items render through mobile-first storytelling cards [packages/ui/src/components/feed/cards/storytelling-cards.tsx:1-12]() and `FeedCard` [packages/ui/src/components/for-you/FeedCard.tsx:1-45](). 

### Card Architecture and State Machine

`CardShell` provides the shared vellum-styled chrome (`bg-surface-low/45`, backdrop blur, and multi-stop ambient shadows) with L-shaped corner brackets [packages/ui/src/components/feed/cards/storytelling-cards.tsx:82-97](). 

```mermaid
graph TD
    subgraph "Card Primitives"
        Shell["CardShell\npackages/ui/src/components/feed/cards/storytelling-cards.tsx"]
        FC["FeedCard\npackages/ui/src/components/for-you/FeedCard.tsx"]
        VA["VerbActions\npackages/ui/src/components/mission-control/components/VerbActions.tsx"]
    end

    subgraph "Interactions"
        Toggle["Collapsed / Expanded State"]
        Drill["Drill-in Navigation"]
        Mutate["Mission Control Mutation\nuseMissionControlAction()"]
    end

    Shell --> Toggle
    FC --> Shell
    FC --> VA
    VA --> Mutate
    Toggle --> Drill

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: `packages/ui/src/components/feed/cards/storytelling-cards.tsx:82-168`, `packages/ui/src/components/for-you/FeedCard.tsx:1-110`, `packages/ui/src/components/mission-control/components/VerbActions.tsx:1-55`

Action cards integrate `VerbActions` to perform atomic transitions (approve, deny, route, handoff, hold, drop) via Mission Control mutations [packages/ui/src/components/mission-control/components/VerbActions.tsx:1-25]().

Sources: `packages/ui/src/components/feed/cards/storytelling-cards.tsx:1-85`, `packages/ui/src/components/for-you/FeedCard.tsx:1-50`

---

## 3. Activity Visuals, Taxonomy and Hooks

Activity states for seats are projected via `getActivityStateWithSource` [packages/ui/src/lib/activity-visuals.ts:74-108](). The taxonomy defines four primary states: `running`, `needs_input`, `idle`, and `unknown` [packages/ui/src/lib/activity-visuals.ts:17-17]().

### Activity Resolution Dataflow (Code Entity Space)

```mermaid
graph TD
    subgraph "Raw Telemetry Inputs"
        Hook["AgentActivitySummary\npackages/ui/src/hooks/useNodeInventory.ts"]
        Terminal["terminalActive Flag\npackages/ui/src/lib/activity-visuals.ts"]
        Verdict["SeatIdentityVerdictSummary\npackages/ui/src/hooks/useNodeInventory.ts"]
    end

    subgraph "Activity Domain Logic"
        Eval["getActivityStateWithSource()\npackages/ui/src/lib/activity-visuals.ts"]
        Downrank["identityVerdictDownranksRunning()\npackages/ui/src/lib/activity-visuals.ts"]
    end

    subgraph "UI Bindings"
        Table["SeatOverviewTable\npackages/ui/src/components/SeatOverviewTable.tsx"]
        Graph["useTopologyActivity()\npackages/ui/src/hooks/useTopologyActivity.ts"]
    end

    Hook --> Eval
    Terminal --> Eval
    Verdict --> Downrank
    Downrank --> Eval
    Eval --> Table
    Eval --> Graph

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: `packages/ui/src/lib/activity-visuals.ts:15-108`, `packages/ui/src/hooks/useTopologyActivity.ts:1-50`, `packages/ui/src/components/SeatOverviewTable.tsx:75-90`, `packages/ui/src/hooks/useNodeInventory.ts`

To prevent false-green states, `identityVerdictDownranksRunning` ensures that if a pane's identity verdict returns `mismatch` or `pane_missing`, the seat is immediately down-ranked from running to needs-input or unknown [packages/ui/src/lib/activity-visuals.ts:27-31]().

Sources: `packages/ui/src/lib/activity-visuals.ts:1-120`

---

## 4. LiveNodeDetails and the Seat Overview Table

`LiveNodeDetails` provides the canonical agent detail surface, restructured into a 2-tab layout (**Overview** and **Details**) [packages/ui/src/components/LiveNodeDetails.tsx:1-15]().

### Component Architecture

```mermaid
graph TD
    subgraph "LiveNodeDetails Shell"
        LND["LiveNodeDetails\npackages/ui/src/components/LiveNodeDetails.tsx"]
        HookNode["useNodeDetail()\npackages/ui/src/hooks/useNodeDetail.ts"]
    end

    subgraph "Overview Tab (Default)"
        SOT["SeatOverviewTable\npackages/ui/src/components/SeatOverviewTable.tsx"]
        SOS["SeatOverviewSecondary\npackages/ui/src/components/LiveNodeDetails.tsx"]
        Term["ProgressiveTerminal\npackages/ui/src/components/terminal/ProgressiveTerminal.js"]
    end

    subgraph "Details Tab"
        Spec["AgentSpecSection\npackages/ui/src/components/LiveNodeDetails.tsx"]
        Plugins["AgentPluginsList\npackages/ui/src/components/specs/AgentPluginsList.js"]
        Trans["Transcript & Edges"]
    end

    LND --> HookNode
    HookNode --> LND
    LND -->|Tab: Overview| SOT
    LND -->|Tab: Overview| SOS
    LND -->|Tab: Overview| Term
    LND -->|Tab: Details| Spec
    LND -->|Tab: Details| Plugins
    LND -->|Tab: Details| Trans

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: `packages/ui/src/components/LiveNodeDetails.tsx:1-60`, `packages/ui/src/components/SeatOverviewTable.tsx:1-50`, `packages/ui/src/hooks/useNodeDetail.ts`

`SeatOverviewTable` renders a column-oriented dense telemetry grid at the top of the Overview tab, exposing runtime badges, model names, profiles, specs, activity states with shimmers, context usage percentages, and compact token totals [packages/ui/src/components/SeatOverviewTable.tsx:1-48, 121-142]().

Sources: `packages/ui/src/components/LiveNodeDetails.tsx:1-145`, `packages/ui/src/components/SeatOverviewTable.tsx:1-197`

---

## 5. Attention Items and Real-Time Event Stream

The system maintains real-time synchronicity via event listeners in `useActivityFeed` [packages/ui/src/hooks/useActivityFeed.ts:1-30]() and attention item projectors [packages/ui/src/lib/attention-feed.ts]().

### Real-Time Invalidation Pipeline

```mermaid
graph TD
    subgraph "WebSocket / SSE Layer"
        Sub["subscribeTopologyEvents()\npackages/ui/src/lib/topology-events.ts"]
        EventLoop["addEvent()\npackages/ui/src/hooks/useActivityFeed.ts"]
    end

    subgraph "React Query Cache"
        QC["useQueryClient()"]
        AttentionInv["Invalidate: ['attention-items']"]
        QueueInv["Invalidate: ['queue', 'item', qitemId]"]
        GraphInv["Invalidate: ['rig', rigId, 'graph']"]
    end

    subgraph "UI Subscriptions"
        FeedComp["Feed\npackages/ui/src/components/for-you/Feed.tsx"]
        NodeComp["LiveNodeDetails\npackages/ui/src/components/LiveNodeDetails.tsx"]
    end

    Sub --> EventLoop
    EventLoop --> QC
    QC --> AttentionInv
    QC --> QueueInv
    QC --> GraphInv
    AttentionInv --> FeedComp
    QueueInv --> FeedComp
    GraphInv --> NodeComp

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: `packages/ui/src/hooks/useActivityFeed.ts:1-125`, `packages/ui/src/lib/attention-feed.ts`, `packages/ui/src/components/for-you/Feed.tsx:1-50`

When queue or inbox events arrive via SSE, `useActivityFeed` automatically invalidates React Query caches for `attention-items` and specific queue item IDs [packages/ui/src/hooks/useActivityFeed.ts:108-121](). This ensures that approval lenses and feed cards update instantly without requiring hard browser reloads [packages/ui/src/hooks/useActivityFeed.ts:91-103]().

Sources: `packages/ui/src/hooks/useActivityFeed.ts:90-137`, `packages/ui/src/lib/attention-feed.ts`

---

# Page: Library, Specs Review and Design System

# Library, Specs Review and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/domain/plugin-discovery-service.ts](packages/daemon/src/domain/plugin-discovery-service.ts)
- [packages/daemon/src/domain/spec-review-service.ts](packages/daemon/src/domain/spec-review-service.ts)
- [packages/daemon/src/routes/plugins.ts](packages/daemon/src/routes/plugins.ts)
- [packages/daemon/src/routes/spec-review.ts](packages/daemon/src/routes/spec-review.ts)
- [packages/daemon/test/plugin-discovery-openrig-home-wiring.test.ts](packages/daemon/test/plugin-discovery-openrig-home-wiring.test.ts)
- [packages/daemon/test/plugin-discovery-service.test.ts](packages/daemon/test/plugin-discovery-service.test.ts)
- [packages/daemon/test/plugin-files-routes.test.ts](packages/daemon/test/plugin-files-routes.test.ts)
- [packages/daemon/test/plugins-routes.test.ts](packages/daemon/test/plugins-routes.test.ts)
- [packages/daemon/test/spec-review-routes.test.ts](packages/daemon/test/spec-review-routes.test.ts)
- [packages/daemon/test/spec-review-service.test.ts](packages/daemon/test/spec-review-service.test.ts)
- [packages/ui/src/components/AgentSpecDisplay.tsx](packages/ui/src/components/AgentSpecDisplay.tsx)
- [packages/ui/src/components/AgentSpecReview.tsx](packages/ui/src/components/AgentSpecReview.tsx)
- [packages/ui/src/components/LibraryReview.tsx](packages/ui/src/components/LibraryReview.tsx)
- [packages/ui/src/components/RigCard.tsx](packages/ui/src/components/RigCard.tsx)
- [packages/ui/src/components/RigSpecReview.tsx](packages/ui/src/components/RigSpecReview.tsx)
- [packages/ui/src/components/SnapshotPanel.tsx](packages/ui/src/components/SnapshotPanel.tsx)
- [packages/ui/src/components/SpecTopologyPreview.tsx](packages/ui/src/components/SpecTopologyPreview.tsx)
- [packages/ui/src/components/WorkflowScaffold.tsx](packages/ui/src/components/WorkflowScaffold.tsx)
- [packages/ui/src/components/specs/PluginDetailPage.tsx](packages/ui/src/components/specs/PluginDetailPage.tsx)
- [packages/ui/src/components/specs/PluginsIndexPage.tsx](packages/ui/src/components/specs/PluginsIndexPage.tsx)
- [packages/ui/src/components/specs/SkillDetailPage.tsx](packages/ui/src/components/specs/SkillDetailPage.tsx)
- [packages/ui/src/components/specs/SkillsIndexPage.tsx](packages/ui/src/components/specs/SkillsIndexPage.tsx)
- [packages/ui/src/components/specs/SpecsLibraryPage.tsx](packages/ui/src/components/specs/SpecsLibraryPage.tsx)
- [packages/ui/src/components/specs/SpecsTreeView.tsx](packages/ui/src/components/specs/SpecsTreeView.tsx)
- [packages/ui/src/components/ui/alert.tsx](packages/ui/src/components/ui/alert.tsx)
- [packages/ui/src/components/ui/badge.tsx](packages/ui/src/components/ui/badge.tsx)
- [packages/ui/src/components/ui/button.tsx](packages/ui/src/components/ui/button.tsx)
- [packages/ui/src/components/ui/card.tsx](packages/ui/src/components/ui/card.tsx)
- [packages/ui/src/components/ui/dialog.tsx](packages/ui/src/components/ui/dialog.tsx)
- [packages/ui/src/components/ui/input.tsx](packages/ui/src/components/ui/input.tsx)
- [packages/ui/src/components/ui/separator.tsx](packages/ui/src/components/ui/separator.tsx)
- [packages/ui/src/components/ui/table.tsx](packages/ui/src/components/ui/table.tsx)
- [packages/ui/src/components/ui/tabs.tsx](packages/ui/src/components/ui/tabs.tsx)
- [packages/ui/src/components/ui/textarea.tsx](packages/ui/src/components/ui/textarea.tsx)
- [packages/ui/src/components/ui/tooltip.tsx](packages/ui/src/components/ui/tooltip.tsx)
- [packages/ui/src/globals.css](packages/ui/src/globals.css)
- [packages/ui/src/hooks/useContextPackLibrary.ts](packages/ui/src/hooks/useContextPackLibrary.ts)
- [packages/ui/src/hooks/useLibrarySkills.ts](packages/ui/src/hooks/useLibrarySkills.ts)
- [packages/ui/src/hooks/usePluginFiles.ts](packages/ui/src/hooks/usePluginFiles.ts)
- [packages/ui/src/hooks/usePlugins.ts](packages/ui/src/hooks/usePlugins.ts)
- [packages/ui/src/hooks/useSkillFiles.ts](packages/ui/src/hooks/useSkillFiles.ts)
- [packages/ui/src/hooks/useSpecReview.ts](packages/ui/src/hooks/useSpecReview.ts)
- [packages/ui/src/lib/build-setup-prompt.ts](packages/ui/src/lib/build-setup-prompt.ts)
- [packages/ui/src/lib/restore-status-colors.ts](packages/ui/src/lib/restore-status-colors.ts)
- [packages/ui/test/agent-spec-review.test.tsx](packages/ui/test/agent-spec-review.test.tsx)
- [packages/ui/test/design-compliance.test.tsx](packages/ui/test/design-compliance.test.tsx)
- [packages/ui/test/library-page.test.tsx](packages/ui/test/library-page.test.tsx)
- [packages/ui/test/library-review.test.tsx](packages/ui/test/library-review.test.tsx)
- [packages/ui/test/plugin-detail-page.test.tsx](packages/ui/test/plugin-detail-page.test.tsx)
- [packages/ui/test/rig-spec-review.test.tsx](packages/ui/test/rig-spec-review.test.tsx)
- [packages/ui/test/shadcn-components.test.tsx](packages/ui/test/shadcn-components.test.tsx)
- [packages/ui/test/slice-28-detail-pages.test.tsx](packages/ui/test/slice-28-detail-pages.test.tsx)
- [packages/ui/test/slice-28-index-pages.test.tsx](packages/ui/test/slice-28-index-pages.test.tsx)
- [packages/ui/test/snapshot-panel.test.tsx](packages/ui/test/snapshot-panel.test.tsx)
- [packages/ui/test/specs-tree-view-sidebar.test.tsx](packages/ui/test/specs-tree-view-sidebar.test.tsx)
- [packages/ui/test/tailwind-foundation.test.tsx](packages/ui/test/tailwind-foundation.test.tsx)

</details>



Purpose and scope: This document covers the technical architecture of OpenRig's specification library, the library navigation tree, plugin and skill discovery services, the spec review rendering pipeline, and the Vellum Paper design system tokens implemented via `globals.css` and shadcn components.

---

## 1. Library Topology and Specs Navigation

The library navigation UI is anchored by the sidebar component `SpecsTreeView` and the main library cockpit `SpecsLibraryPage` [packages/ui/src/components/specs/SpecsTreeView.tsx:167-170](), [packages/ui/src/components/specs/SpecsLibraryPage.tsx:1-12](). These components fetch aggregated specifications, context packs, agent images, skills, and plugins from daemon endpoints to construct an interactive tree and tabular dashboard.

The tree view organizes entries into collapsible sections (`specs-section-*`), supporting dual-action headers where clicking the section label navigates to the respective index view while expanding the subtree [packages/ui/src/components/specs/SpecsTreeView.tsx:46-105]().

Diagram: Library Topology and Sidebar Navigation
```mermaid
graph TD
  A["SpecsTreeView"] -->|queries| B["useSpecLibrary()"]
  A -->|queries| C["useContextPackLibrary()"]
  A -->|queries| D["useAgentImageLibrary()"]
  A -->|queries| E["useLibrarySkills()"]
  A -->|queries| F["usePlugins()"]
  B -->|GET /api/specs/library| G["Daemon API"]
  F -->|GET /api/plugins| G
  
  subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
  end
```
Sources: [packages/ui/src/components/specs/SpecsTreeView.tsx:1-170](), [packages/ui/src/components/specs/SpecsLibraryPage.tsx:1-12]()

### Library Index Rendering and Diagnostic Rows
`SpecsLibraryPage` renders categorized cards for rig specs, agent specs, workflow specs, context packs, agent images, and plugins [packages/ui/src/components/specs/SpecsLibraryPage.tsx:101-141](). When YAML parsing fails in workspace folders, diagnostic rows are emitted with `status: "error"`, displaying parser errors inline rather than throwing routing exceptions [packages/ui/src/components/specs/SpecsLibraryPage.tsx:27-43]().

Sources: [packages/ui/src/components/specs/SpecsTreeView.tsx:1-170](), [packages/ui/src/components/specs/SpecsLibraryPage.tsx:1-141]()

---

## 2. Plugin Discovery and Manifest Summaries

The daemon-side `PluginDiscoveryService` provides an aggregated discovery surface across multiple filesystem roots without requiring additional database migrations [packages/daemon/src/domain/plugin-discovery-service.ts:1-24](). It scans vendored plugins (`~/.openrig/plugins/`), runtime caches (`~/.claude/plugins/cache/` and `~/.codex/plugins/cache/`), and local workspace directories (`<cwd>/.claude/plugins/`) [packages/daemon/src/domain/plugin-discovery-service.ts:13-39]().

Diagram: Plugin Auto-Discovery Pipeline to Daemon Service
```mermaid
graph TD
  PLN["Plugin Discovery Service"] -->|instantiates| PDS["PluginDiscoveryService"]
  PDS -->|scans filesystem| V["~/.openrig/plugins/"]
  PDS -->|scans cache| CC["~/.claude/plugins/cache/"]
  PDS -->|scans cache| CX["~/.codex/plugins/cache/"]
  PDS -->|parses json| MAN[".claude-plugin/plugin.json"]
  PDS -->|parses json| MCO[".codex-plugin/plugin.json"]
  PDS -->|counts folders| SK["skills/ directory readdir"]

  subgraph "Code Entity Space"
    PDS
  end
```
Sources: [packages/daemon/src/domain/plugin-discovery-service.ts:31-81]()

### Plugin Detail and Used-By Analysis
For a given plugin ID, `getPlugin()` loads `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` to synthesize file structures, hook declarations, and `mcpServers` summary lists [packages/daemon/src/domain/plugin-discovery-service.ts:17-23](), [packages/daemon/src/domain/plugin-discovery-service.ts:111-145](). `findUsedBy()` parses agent YAML files within the spec library to determine which agent profiles reference a specific plugin, operating on structured ASTs rather than fragile string grep [packages/daemon/src/domain/plugin-discovery-service.ts:20-23]().

Sources: [packages/daemon/src/domain/plugin-discovery-service.ts:1-159]()

---

## 3. Spec Review Flows and Artifact Inspection

The `LibraryReview` component coordinates the inspection and validation of library entries [packages/ui/src/components/LibraryReview.tsx:18-53](). It switches between agent specification views (`LibraryAgentReviewPage`) and rig specification views (`LibraryRigReviewContent`) based on the entry kind [packages/ui/src/components/LibraryReview.tsx:63-124]().

Diagram: Library Review Flow and Artifact Inspection
```mermaid
graph TD
  LR["LibraryReview"] -->|fetches payload| USE["useLibraryReview()"]
  LR -->|renders agent review| AR["LibraryAgentReviewPage"]
  LR -->|renders rig review| RR["LibraryRigReviewContent"]
  RR -->|local ref resolver| LREF["resolveMemberAgent()"]
  RR -->|setup prompt builder| CSP["buildSetupPrompt()"]

  subgraph "Code Entity Space"
    LR
    USE
    AR
    RR
  end
```
Sources: [packages/ui/src/components/LibraryReview.tsx:18-124]()

### Provenance Tracking and Setup Prompts
Review components render a `ProvenanceBadge` displaying source file paths and source states (`library_item`, `workspace`, or `builtin`) [packages/ui/src/components/LibraryReview.tsx:55-61](). For service-backed rigs (such as apps utilizing Docker Compose profiles), `LibraryRigReviewContent` provides a "Copy Setup Prompt" action that generates a structured bootstrap prompt capturing container health checks, UI surface URLs, and service dependencies [packages/ui/src/components/LibraryReview.tsx:133-151](), [packages/ui/test/library-review.test.tsx:24-53]().

Sources: [packages/ui/src/components/LibraryReview.tsx:1-163](), [packages/ui/test/library-review.test.tsx:12-112]()

---

## 4. Design Tokens and Vellum Paper Design System

OpenRig utilizes the **Vellum Paper** design system ("The Tactical Dossier") defined in `packages/ui/src/globals.css` [packages/ui/src/globals.css:17-19](). The color tokens model tactile tactical paper documents, featuring warm pale paper backgrounds (`--background: 47 20% 97%`), dark ink primary text (`--on-surface: 120 8% 19%`), and secondary structural border markers (`--secondary: 213 15% 39%`) [packages/ui/src/globals.css:22-34]().

Diagram: Vellum Paper Design Tokens to Component Rendering
```mermaid
graph TD
  CSS["globals.css"] -->|defines root tokens| VAR["--background, --on-surface, --secondary, --outline"]
  CSS -->|applies blueprint grid| BG["radial-gradient dot pattern"]
  CSS -->|composes components| SH["hard-shadow, reg-mark, vellum"]
  SH -->|consumed by| SP["SnapshotPanel.tsx"]
  SH -->|consumed by| RC["RigCard.tsx"]

  subgraph "Code Entity Space"
    CSS
    SP
    RC
  end
```
Sources: [packages/ui/src/globals.css:17-92](), [packages/ui/src/components/SnapshotPanel.tsx:73-82]()

### Registration Marks and Hard Shadows
The design system embeds mechanical drawing aesthetics directly into shadcn and custom UI components:
- **Registration Marks (`.reg-mark`)**: 8px L-shaped crosshairs positioned at container corners using absolute positioning and secondary line colors [packages/ui/src/globals.css:98-119]().
- **Hard Shadows (`.hard-shadow`)**: Crisp offset drop shadows (`box-shadow: 2px 2px 0px #2e342e`) applied to cards and panels rather than soft blurs, matching tactical dossiers [packages/ui/src/globals.css:151-155]().
- **Shadcn Integration**: Radix UI primitives are styled via CSS variables bridging vellum surfaces to `--card`, `--popover`, `--muted`, and `--border` [packages/ui/src/globals.css:52-71](). Complex interactions like snapshot restoration dialogs leverage these tokens inside `SnapshotPanel` [packages/ui/src/components/SnapshotPanel.tsx:73-124]().

Sources: [packages/ui/src/globals.css:1-177](), [packages/ui/src/components/SnapshotPanel.tsx:73-177]()

---

# Page: Quality, Testing and Release Engineering

# Quality, Testing and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gate-lane-candidate-binding.test.mjs](scripts/gate-lane-candidate-binding.test.mjs)
- [scripts/gate-lane-consume.mjs](scripts/gate-lane-consume.mjs)
- [scripts/gate-lane-consume.test.mjs](scripts/gate-lane-consume.test.mjs)
- [scripts/gate-lane-exclusions.json](scripts/gate-lane-exclusions.json)
- [scripts/gate-lane-hermeticity.mjs](scripts/gate-lane-hermeticity.mjs)
- [scripts/gate-lane-hermeticity.test.mjs](scripts/gate-lane-hermeticity.test.mjs)
- [scripts/gate-lane-ledger.mjs](scripts/gate-lane-ledger.mjs)
- [scripts/gate-lane-ledger.test.mjs](scripts/gate-lane-ledger.test.mjs)
- [scripts/gate-lane-run.mjs](scripts/gate-lane-run.mjs)
- [scripts/gate-lane-run.test.mjs](scripts/gate-lane-run.test.mjs)
- [scripts/gate-lane.mjs](scripts/gate-lane.mjs)

</details>



## Purpose and Scope

This wiki page provides a high-level overview of the test infrastructure, gating system, evaluation rigs, build scripts, and release processes for OpenRig. As a parent page, it summarizes the core architecture and directs readers to specialized child pages for deep technical details. 

OpenRig enforces strict quality standards through machine-wide concurrency locks, hermetic dependency checks, structured exclusion ledgers, and automated scenario pipelines.

Sources:
- `scripts/gate-lane.mjs:1-143`
- `scripts/gate-lane-ledger.mjs:1-105`

---

## 11.1. Test Harnesses and Scenario Pipeline

The test harnesses and scenario pipeline provide hermetic environments for validating component interactions, end-to-end flows, and agent lifecycle transitions. It leverages test-app helpers, hermetic tmux isolation, structured JSON scenario schemas, normalizers, and stub runner frameworks.

### Test Harness and Exclusion Ledger Mapping

Title: "Test Harness and Exclusion Ledger Mapping"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL1["ExclusionLedgerResolver"]
    NL2["CandidateBindingValidator"]
  end
  subgraph "CodeEntitySpace"
    CE1["resolveGateWithLedger(\"scripts/gate-lane-ledger.mjs\")"]
    CE2["checkDependencyRoot(\"scripts/gate-lane-hermeticity.mjs\")"]
  end
  NL1 --> CE1
  NL2 --> CE2
```
Sources:
- `scripts/gate-lane-ledger.mjs:52-76`
- `scripts/gate-lane-hermeticity.mjs:17-88`

For full implementation details, see [Test Harnesses and Scenario Pipeline](#11.1).

Sources:
- `scripts/gate-lane-run.mjs:52-67`

---

## 11.2. Evals and Testbed Containers

The evaluation system in `packages/test-system` runs isolated provider evals, rig session simulations, and containerized testbeds. Docker-based testbed images and runbooks ensure consistent execution topologies for agent evaluation scripts and demo scenarios.

For full implementation details, see [Evals and Testbed Containers](#11.2).

Sources:
- `scripts/gate-lane-run.mjs:48-51`

---

## 11.3. Gate Lanes, Build and Release Process

The gating subsystem coordinates pre-commit and pre-release validation via `scripts/gate-lane.mjs` and `scripts/gate-lane-run.mjs`. It implements a machine-wide concurrency lock (`gate-lane-lock`), foreign load observation, hermetic workspace link verification (`checkDependencyRoot` in `[scripts/gate-lane-hermeticity.mjs:17-88]()`), and a four-rail exclusion ledger (`resolveGateWithLedger` in `[scripts/gate-lane-ledger.mjs:52-76]()`). 

The pipeline ensures that candidate commits are clean, bound to a specific git `HEAD`, and evaluated against both typechecking (`npm run lint`) and test suites (`npm run test`) as defined in `[scripts/gate-lane-run.mjs:52-67]()`.

### Gate Lane Architecture

Title: "Gate Lane Execution Pipeline"
```mermaid
graph TD
  A["gate-lane.mjs"] -->|acquire| B["acquireGateLane"]
  B --> C["observeForeignLoad"]
  C --> D["checkDependencyRoot"]
  D --> E["cleanStaleVendoredBundle"]
  E --> F["runLegs"]
  F --> G["buildVerdict"]
  G --> H["resolveGateWithLedger"]
  H --> I["gate-lane-verdict.json"]
```
Sources:
- `scripts/gate-lane.mjs:1-143`
- `scripts/gate-lane-run.mjs:1-129`
- `scripts/gate-lane-hermeticity.mjs:17-88`
- `scripts/gate-lane-ledger.mjs:52-76`

### Natural Language to Code Entity Mapping

Title: "Gate Gating and Verification Topology"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NS1["ConcurrencyMutex"]
    NS2["HermeticityVerifier"]
    NS3["ExclusionLedger"]
    NS4["LegExecutor"]
  end
  subgraph "CodeEntitySpace"
    CE1["acquireGateLane(\"scripts/gate-lane-lock.mjs\")"]
    CE2["checkDependencyRoot(\"scripts/gate-lane-hermeticity.mjs\")"]
    CE3["resolveGateWithLedger(\"scripts/gate-lane-ledger.mjs\")"]
    CE4["runLegs(\"scripts/gate-lane-run.mjs\")"]
  end
  NS1 --> CE1
  NS2 --> CE2
  NS3 --> CE3
  NS4 --> CE4
```
Sources:
- `scripts/gate-lane.mjs:12-14`
- `scripts/gate-lane-hermeticity.mjs:17-88`
- `scripts/gate-lane-ledger.mjs:52-76`
- `scripts/gate-lane-run.mjs:52-67`

For full details on gate-lane scripts, substance/packing gates, and release publication scripts, see [Gate Lanes, Build and Release Process](#11.3).

Sources:
- `scripts/gate-lane.mjs:1-143`
- `scripts/gate-lane-run.mjs:1-129`
- `scripts/gate-lane-ledger.mjs:1-105`

---

## 11.4. Documentation and SDLC Conventions

OpenRig maintains strict separation between as-built system documentation (`docs/as-built`) and reference manuals (`docs/reference`), alongside codemaps, wave/SDLC iteration conventions, knowledge maturity definitions, and builtin workspace policies.

For full guidelines and conventions, see [Documentation and SDLC Conventions](#11.4).

Sources:
- `scripts/gate-lane-exclusions.json:1-6`

---

# Page: Test Harnesses and Scenario Pipeline

# Test Harnesses and Scenario Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/test/team-permission-parser.test.ts](packages/cli/test/team-permission-parser.test.ts)
- [packages/daemon/assets/claude-team-permissions.cjs](packages/daemon/assets/claude-team-permissions.cjs)
- [packages/daemon/src/adapters/kernel-authority.ts](packages/daemon/src/adapters/kernel-authority.ts)
- [packages/daemon/src/adapters/stub-restore.ts](packages/daemon/src/adapters/stub-restore.ts)
- [packages/daemon/src/adapters/stub-runner-protocol.ts](packages/daemon/src/adapters/stub-runner-protocol.ts)
- [packages/daemon/src/adapters/stub-runner.ts](packages/daemon/src/adapters/stub-runner.ts)
- [packages/daemon/src/domain/rig-expansion-service.ts](packages/daemon/src/domain/rig-expansion-service.ts)
- [packages/daemon/src/domain/rig-repository.ts](packages/daemon/src/domain/rig-repository.ts)
- [packages/daemon/src/domain/rigspec-instantiator.ts](packages/daemon/src/domain/rigspec-instantiator.ts)
- [packages/daemon/src/domain/rigspec-preflight.ts](packages/daemon/src/domain/rigspec-preflight.ts)
- [packages/daemon/src/domain/types.ts](packages/daemon/src/domain/types.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/startup.ts](packages/daemon/src/startup.ts)
- [packages/daemon/test/claude-team-permissions.test.ts](packages/daemon/test/claude-team-permissions.test.ts)
- [packages/daemon/test/codex-network-default.test.ts](packages/daemon/test/codex-network-default.test.ts)
- [packages/daemon/test/codex-resume-final-native.test.ts](packages/daemon/test/codex-resume-final-native.test.ts)
- [packages/daemon/test/helpers/test-app.ts](packages/daemon/test/helpers/test-app.ts)
- [packages/daemon/test/kernel-authority.test.ts](packages/daemon/test/kernel-authority.test.ts)
- [packages/daemon/test/lifecycle-scenario-matrix.test.ts](packages/daemon/test/lifecycle-scenario-matrix.test.ts)
- [packages/daemon/test/non-interruptive.test.ts](packages/daemon/test/non-interruptive.test.ts)
- [packages/daemon/test/permission-policy-discovery.test.ts](packages/daemon/test/permission-policy-discovery.test.ts)
- [packages/daemon/test/pod-rigspec-instantiator.test.ts](packages/daemon/test/pod-rigspec-instantiator.test.ts)
- [packages/daemon/test/reconcile-warning-order.test.ts](packages/daemon/test/reconcile-warning-order.test.ts)
- [packages/daemon/test/rig-expansion-route.test.ts](packages/daemon/test/rig-expansion-route.test.ts)
- [packages/daemon/test/rig-repository.test.ts](packages/daemon/test/rig-repository.test.ts)
- [packages/daemon/test/s03-native-permissions.test.ts](packages/daemon/test/s03-native-permissions.test.ts)
- [packages/daemon/test/stub-clock-announcement.test.ts](packages/daemon/test/stub-clock-announcement.test.ts)
- [packages/daemon/test/stub-runner-activity-e2e.test.ts](packages/daemon/test/stub-runner-activity-e2e.test.ts)
- [packages/daemon/test/stub-runner-compaction-e2e.test.ts](packages/daemon/test/stub-runner-compaction-e2e.test.ts)
- [packages/daemon/test/stub-runner-exec.test.ts](packages/daemon/test/stub-runner-exec.test.ts)
- [packages/daemon/test/stub-runner-mid-turn-death-e2e.test.ts](packages/daemon/test/stub-runner-mid-turn-death-e2e.test.ts)
- [packages/daemon/test/stub-runner-restore-e2e.test.ts](packages/daemon/test/stub-runner-restore-e2e.test.ts)
- [packages/daemon/test/stub-runner-slow-output-e2e.test.ts](packages/daemon/test/stub-runner-slow-output-e2e.test.ts)
- [packages/daemon/test/team-permission-default.test.ts](packages/daemon/test/team-permission-default.test.ts)

</details>



This page documents OpenRig's testing infrastructure, test-app helpers (`createFullTestDb`), the hermetic tmux isolation layer, the scenario validation and normalizer pipeline, the pane-hosted stub runner architecture (`stub-runner.ts`), and the lifecycle reboot/recovery scenario matrix (`lifecycle-scenario-matrix.test.ts`). These components guarantee deterministic, container-safe, and hermetic verification of daemon behavior, runtime adapters, and multi-agent topology orchestration.

---

## 1. Test-App Helpers and Hermetic tmux Isolation

OpenRig's integration test suites run against hermetic, isolated environments to prevent ambient tmux server pollution, stale socket bindings, or race conditions.

### Environment Preparation and Ambient Hazards
The test harness inspects the host environment for ambient tmux attachments before executing any scenario or test case via `prepareHermeticEnv()` [packages/daemon/test/hermetic-tmux.test.ts:72-106](). If an ambient `TMUX` session or inherited server connection is detected, execution aborts immediately via `AmbientTmuxHazardError` without modifying the file system or spawning processes [packages/daemon/test/hermetic-tmux.test.ts:31-70]().

The helper initializes a self-contained temporary directory scaffold, strips inherited ambient variables, and assigns a dedicated, private `TMUX_TMPDIR` and private socket path (`tmuxSocketPath`) whose length strictly obeys system limits (`sun_path` < 104 bytes) [packages/daemon/test/hermetic-tmux.test.ts:72-106]().

```mermaid
graph TD
    "TestRunner" -->|"prepareHermeticEnv()"| A["HermeticScaffold"]
    A -->|"detectAmbientTmuxHazard()"| B{"Ambient TMUX Exists?"}
    B -->|Yes| C["Throw AmbientTmuxHazardError"]
    B -->|No| D["Initialize Private TMUX_TMPDIR"]
    D --> E["Bind Short Socket Path"]
    E --> F["Return Isolated Environment Env"]

    sub5["Sources: packages/daemon/test/hermetic-tmux.test.ts:31-106"]
    style sub5 fill:none,stroke:none
```
Sources: [packages/daemon/test/hermetic-tmux.test.ts:31-106]()

### Database and Application Test Fixtures
In-process tests utilize database factory helpers like `createFullTestDb()` to provision clean SQLite instances with migrated schemas [packages/daemon/test/helpers/test-app.ts:1-70](), applying the canonical migration chain (`coreSchema`, `bindingsSessionsSchema`, `eventsSchema`, `snapshotsSchema`, etc.) to prevent shared state leakage across test suites.

Sources: [packages/daemon/test/helpers/test-app.ts:1-70]()

---

## 2. Scenario Schema, Normalizer and Execution Pipeline

The scenario execution pipeline (Slice 51-02) reads, parses, validates, and runs YAML-defined integration scenarios [packages/daemon/test/helpers/scenario-pipeline.ts:1-38]().

### Scenario Parsing and Validation
Scenarios are loaded via `loadScenarioFile()`, which reads the YAML document, resolves relative topology paths, and delegates validation to `validateScenario()` [packages/daemon/test/helpers/scenario-schema.ts:136-182](). 

The schema enforces strict structural requirements:
- **Action Verbs (`ACTION_VERBS`)**: `up`, `down`, `send`, `restart`, `restore`, `emit`, `mutate`, `policy`, `seed_regression`, `daemon` [packages/daemon/test/helpers/scenario-schema.ts:19-30]().
- **Expect Surfaces (`EXPECT_SURFACES`)**: `ps`, `queue`, `stream`, `scope`, `pane`, `transcript`, `tui_socket`, `policy_provenance` [packages/daemon/test/helpers/scenario-schema.ts:33-42]().
- **Match Modes (`EXPECT_MATCH_MODES`)**: `match`, `contains`, `equals` [packages/daemon/test/helpers/scenario-schema.ts:59]().

```mermaid
graph TD
    A["ScenarioYAMLFile"] -->|"loadScenarioFile()"| B["parseYaml()"]
    B -->|"validateScenario()"| C{"Schema Valid?"}
    C -->|No| D["Throw / Return ValidationError[]"]
    C -->|Yes| E["ValidatedScenario"]
    E -->|"extractQueuePreconditions()"| F["Queue Preconditions Setup"]
    E -->|"runValidatedScenario()"| G["Step Execution Engine"]

    sub1["Sources: packages/daemon/test/helpers/scenario-pipeline.ts:17-38, packages/daemon/test/helpers/scenario-schema.ts:136-182"]
    style sub1 fill:none,stroke:none
```
Sources: [packages/daemon/test/helpers/scenario-pipeline.ts:17-38](), [packages/daemon/test/helpers/scenario-schema.ts:136-182]()

### Declarative Cross-Surface Normalization (`equals`)
Because different daemon subsystems report state in disparate shapes, raw comparison fails. The declarative normalizer (`buildDeclarativeNormalizer`) lowers a surface mapping into projection instructions [packages/daemon/test/helpers/scenario-normalizer.ts:1-24,110-117]().

Functions like `projectSurface()` pluck specified fields, reduce session names to their respective rigs via `rigOf()`, and apply set semantics (deduplication and sorting) to ensure order-insensitive comparisons [packages/daemon/test/helpers/scenario-normalizer.ts:71-103](). A `ProjectionError` is thrown if a non-empty surface yields zero matches under a projection, preventing false-positive assertions [packages/daemon/test/helpers/scenario-normalizer.ts:38-43,90-99]().

Sources: [packages/daemon/test/helpers/scenario-normalizer.ts:1-117]()

---

## 3. Pane-Hosted Stub Runner Architecture and End-to-End Execution

When running stub topologies, OpenRig deploys a pane-hosted node script runner (`stub-runner.ts`) inside seat tmux panes [packages/daemon/src/adapters/stub-runner.ts:1-13]().

### Stub Runner Lifecycle and IO Seam
The runner parses command-line arguments using `parseStubRunnerArgs()` [packages/daemon/src/adapters/stub-runner.ts:38-52](), writes an atomic readiness sidecar file via `writeSidecar()` [packages/daemon/src/adapters/stub-runner.ts:54-62](), and dispatches scripted behavior steps against an injected `StubRunnerIO` interface [packages/daemon/src/adapters/stub-runner.ts:69-86]().

```mermaid
graph TD
    A["StubAdapterLaunch"] -->|"node stub-runner.js"| B["parseStubRunnerArgs()"]
    B --> C["writeSidecar() -> Readiness Active"]
    C --> D["executeStubScript()"]
    D -->|"say"| E["Mirror Line to Pane"]
    D -->|"emit compaction"| F["fireCompaction() -> Write Marker"]
    D -->|"emit slow_output"| G["Chunked Deterministic Output"]
    D -->|"emit mid_turn_death"| H["die(STUB_MID_TURN_DEATH_EXIT_CODE)"]
    D -->|"emit restore"| I["fireRestore() -> Inject Directive"]

    sub3["Sources: packages/daemon/src/adapters/stub-runner.ts:38-146"]
    style sub3 fill:none,stroke:none
```
Sources: [packages/daemon/src/adapters/stub-runner.ts:38-146]()

### Seeded Behaviors
The stub runner supports four core test behaviors (`EMIT_BEHAVIORS`):
1. **`compaction`**: Triggers the real pre-compaction seam and writes a restore-pending marker [packages/daemon/src/adapters/stub-runner.ts:26,134-139]().
2. **`slow_output`**: Emits a deterministic, multi-part chunk sequence (`SLOW_OUTPUT_CHUNKS = 3`) to simulate paced output without wall-clock dependencies [packages/daemon/src/adapters/stub-runner.ts:119-146]().
3. **`mid_turn_death`**: Abruptly halts hook event generation (omitting the closing `Stop` event) and exits with `STUB_MID_TURN_DEATH_EXIT_CODE` (137), simulating a crash mid-flight [packages/daemon/src/adapters/stub-runner.ts:88-90], [packages/daemon/test/stub-runner-exec.test.ts:118-134]().
4. **`restore`**: Invokes the compaction restore bridge to deliver pending context directives [packages/daemon/src/adapters/stub-runner.ts:27](), [packages/daemon/test/stub-runner-exec.test.ts:136-140]().

Sources: [packages/daemon/src/adapters/stub-runner.ts:1-146](), [packages/daemon/test/stub-runner-exec.test.ts:1-140]()

---

## 4. Lifecycle Scenario Matrix and Persistence Proofs

The lifecycle scenario matrix (`lifecycle-scenario-matrix.test.ts`) serves as a Tier 1 in-process foundation proof for daemon reboots, session recovery, and persistence consistency [packages/daemon/test/lifecycle-scenario-matrix.test.ts:1-8]().

By mocking adapters at the `tmuxExec` and `cmuxExec` boundaries while using temporary SQLite databases (`createFullTestDb()`), the test suite validates key scenarios:
- **Scenario 1: Clean Start**: An empty database boots with zero rigs, zero checked sessions, zero detached sessions, and zero reconciliation errors [packages/daemon/test/lifecycle-scenario-matrix.test.ts:133-158]().
- **Scenario 2: Warm Resume**: A daemon restart where underlying live tmux sessions remain active, ensuring they are not falsely flagged as detached [packages/daemon/test/lifecycle-scenario-matrix.test.ts:160-165]().

Sources: [packages/daemon/test/lifecycle-scenario-matrix.test.ts:1-165]()

---

# Page: Evals and Testbed Containers

# Evals and Testbed Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/testbed/Dockerfile](docker/testbed/Dockerfile)
- [docker/testbed/entrypoint.sh](docker/testbed/entrypoint.sh)
- [packages/daemon/scripts/run-evals.mjs](packages/daemon/scripts/run-evals.mjs)
- [packages/daemon/test/eval-entry.test.ts](packages/daemon/test/eval-entry.test.ts)
- [packages/daemon/test/eval-production-refs.test.ts](packages/daemon/test/eval-production-refs.test.ts)
- [packages/daemon/test/eval-ref-resolution.test.ts](packages/daemon/test/eval-ref-resolution.test.ts)
- [packages/daemon/test/eval-report.test.ts](packages/daemon/test/eval-report.test.ts)
- [packages/daemon/test/eval-rig-provider.test.ts](packages/daemon/test/eval-rig-provider.test.ts)
- [packages/daemon/test/eval-rig-runner.test.ts](packages/daemon/test/eval-rig-runner.test.ts)
- [packages/daemon/test/eval-rig-session.test.ts](packages/daemon/test/eval-rig-session.test.ts)
- [packages/daemon/test/helpers/eval-ref-resolution.ts](packages/daemon/test/helpers/eval-ref-resolution.ts)
- [packages/daemon/test/helpers/eval-report.ts](packages/daemon/test/helpers/eval-report.ts)
- [packages/daemon/test/helpers/eval-rig-provider.ts](packages/daemon/test/helpers/eval-rig-provider.ts)
- [packages/daemon/test/helpers/eval-rig-runner.ts](packages/daemon/test/helpers/eval-rig-runner.ts)
- [packages/daemon/test/helpers/eval-rig-session.ts](packages/daemon/test/helpers/eval-rig-session.ts)
- [packages/test-system/evals/README.md](packages/test-system/evals/README.md)
- [packages/test-system/evals/rig-seat/example-scratch-rig.yaml](packages/test-system/evals/rig-seat/example-scratch-rig.yaml)
- [scripts/build-package.sh](scripts/build-package.sh)
- [scripts/build-testbed-cli-pack.test.mjs](scripts/build-testbed-cli-pack.test.mjs)
- [scripts/build-testbed-image.sh](scripts/build-testbed-image.sh)
- [scripts/build-testbed-image.test.mjs](scripts/build-testbed-image.test.mjs)
- [scripts/rewrite-daemon-imports.mjs](scripts/rewrite-daemon-imports.mjs)
- [scripts/rewrite-daemon-imports.test.mjs](scripts/rewrite-daemon-imports.test.mjs)
- [scripts/testbed-dockerfile.test.mjs](scripts/testbed-dockerfile.test.mjs)

</details>



## Purpose and Scope

This document specifies the evaluation framework, runner harnesses, provider wiring, and containerized testbed architecture managed under `packages/test-system`, `packages/daemon/test/helpers/`, and `docker/testbed/`. It covers deterministic offline evaluation vs. live rig-driven session evaluation (`run-evals.mjs`), transcript capture mechanics, append-only generation record bounding, the digest-pinned container build orchestrator (`build-testbed-image.sh`), `better-sqlite3` native compilation toolchains, and package build-time verification gates.

---

## 1. Eval Runner and Provider Architecture

The evaluation harness evaluates agent performance across authored scenarios by feeding prompts through a provider abstraction and grading the captured response against a deterministic door. The entry point script `packages/daemon/scripts/run-evals.mjs` orchestrates case loading, hermetic production package preflight verification, provider selection (`fake` or `rig`), and outcome logging [packages/daemon/scripts/run-evals.mjs:1-130]().

### Provider Modes and Seams

The framework defines two primary provider classes implementing the `EvalProvider` interface:
1. **`FakeProvider`**: A deterministic offline provider that reads a pre-recorded JSON map of prompts to transcripts. Missing keys trigger a hard error to prevent silent passing [packages/daemon/scripts/run-evals.mjs:91-94]().
2. **`RigSeatProvider`**: A live session provider that delegates execution to a persistent rig seat via the CLI interface. It supports either attaching to an existing session (`--seat`) or instantiating a scratch rig (`--seat-spec`) [packages/daemon/scripts/run-evals.mjs:70-89](). Before running, preflight validation resolves canonical references against a hermetically built production package [packages/daemon/scripts/run-evals.mjs:37-67]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["CLI Eval Runner"] --> B["Live Rig Seat Provider"]
        A --> C["Fake Offline Provider"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> D["RigSeatProvider@packages/daemon/test/helpers/eval-rig-provider.ts:53"]
        C --> E["FakeProvider@packages/daemon/test/helpers/eval-provider.ts"]
        D --> F["buildRigProviderSession@packages/daemon/test/helpers/eval-rig-runner.ts"]
        A --> G["loadEvalCasesFromDir@packages/daemon/test/helpers/eval-cases.ts"]
    end
    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
    D --> H["run@packages/daemon/test/helpers/eval-rig-provider.ts:61"]
    H --> I["session.sendPrompt@packages/daemon/test/helpers/eval-rig-session.ts"]
    H --> J["session.captureSince@packages/daemon/test/helpers/eval-rig-session.ts"]
```
*Figure 1: Eval subsystem bridging natural language invocation to execution classes.*

Sources: [packages/daemon/scripts/run-evals.mjs:1-130](), [packages/daemon/test/helpers/eval-rig-provider.ts:1-115]()

---

## 2. Live Rig Session Mechanics and Transcript Bounding

The live session wiring `RigCliSession` manages communication with a running agent pane (`packages/daemon/test/helpers/eval-rig-session.ts`). It performs precise input delivery and out-of-band transcript capture without injecting extra user turns that violate custody contracts [packages/daemon/test/helpers/eval-rig-session.ts:1-38]().

### Transcript Slicing and Generation Records

To isolate agent responses from scrollback and echoed prompts, transcript capture binds to the seat's current-generation append-only conversation record (via `readGenerationRecord`) rather than a bounded pane snapshot [packages/daemon/test/helpers/eval-rig-session.ts:59-73](). Longest Common Subsequence (LCS) line-matching algorithms (`newLinesSince`) handle interactive TUI redraws, while a generation-change tripwire fails loudly if the session re-primes mid-observation [packages/daemon/test/helpers/eval-rig-session.ts:98-135]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        K["Raw Pane Capture"] --> L["Input Echo Stripping"]
        L --> M["Since-Prompt Slicing"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        L --> N["stripLeadingEcho@packages/daemon/test/helpers/eval-rig-provider.ts:108"]
        M --> O["sliceAfterPrompt@packages/daemon/test/helpers/eval-rig-session.ts"]
        O --> P["newLinesSince@packages/daemon/test/helpers/eval-rig-session.ts:105"]
        P --> Q["readGenerationRecord@packages/daemon/test/helpers/eval-rig-session.ts:71"]
    end
    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Transcript bounding and slicing architecture.*

Sources: [packages/daemon/test/helpers/eval-rig-session.ts:1-139](), [packages/daemon/test/helpers/eval-rig-provider.ts:104-115]()

---

## 3. Testbed Container Image Construction and Packaging

The testbed container image (`docker/testbed/Dockerfile`) provides a hermetic Linux environment for executing black-box integration runs, CLI commands, and daemon orchestration tests. It is built using the host-executed build script `scripts/build-testbed-image.sh` [scripts/build-testbed-image.sh:1-125]().

### Container Build Pipeline and Toolchain

The build pipeline enforces reproducibility by pinning the base image via `docker/testbed/base-image`, pinning Node.js version defaults, packing the publishable CLI from the local monorepo tree via `npm pack`, and explicitly targeting architectures [scripts/build-testbed-image.sh:20-78](). To compile native modules like `better-sqlite3` from source on target, the image includes the required toolchain (`python3`, `make`, `g++`) [docker/testbed/Dockerfile:12-24](). An effect proof runs the container to verify daemon startup and health endpoint reachability [scripts/build-testbed-image.sh:94-115]().

| Layer | Component / Purpose | Code Reference |
| :--- | :--- | :--- |
| **Base** | Digest-pinned LTS Linux base image | `docker/testbed/base-image` |
| **Layer 1** | Userland essentials, `tmux`, `git`, `python3`, `make`, `g++` | `docker/testbed/Dockerfile:19-24` |
| **Layer 2** | Pinned Node.js runtime (`NODE_VERSION`) matching engine constraints | `docker/testbed/Dockerfile:27-40` |
| **Layer 3** | Local openrig CLI tarball installation (`npm install -g`) | `docker/testbed/Dockerfile:43-48` |
| **Layer 4** | Zero-token stub assets census staging | `docker/testbed/Dockerfile:52` |
| **Layer 5** | Non-root `openrig` user setup and `tini` entrypoint | `docker/testbed/Dockerfile:55-64` |

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        R["Build Testbed Script"] --> S["Digest-Pinned Base Resolution"]
        S --> T["CLI Tarball Assembly"]
        T --> U["Docker Image Build"]
        U --> V["Container Effect Proof"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        R --> W["scripts/build-testbed-image.sh:1"]
        S --> X["docker/testbed/base-image"]
        T --> Y["scripts/build-package.sh"]
        U --> Z["docker/testbed/Dockerfile"]
        V --> AA["rig daemon start --no-kernel@scripts/build-testbed-image.sh:95"]
    end
    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Testbed image build and verification workflow.*

Sources: [scripts/build-testbed-image.sh:1-125](), [docker/testbed/Dockerfile:1-64]()

---

## 4. Release and Package Verification Gates

Before packaging or deployment, the codebase undergoes strict substance and pack validation (`scripts/build-package.sh` and `scripts/build-testbed-cli-pack.test.mjs`) [scripts/build-package.sh:1-158](), [scripts/build-testbed-cli-pack.test.mjs:1-112]().

### Verification Mechanics
* **Build-Identity Stamps**: `write_build_info` injects semver, commit hashes, dirty status flags, and build timestamps into daemon and CLI distribution artifacts [scripts/build-package.sh:58-74]().
* **Substance Roots**: Packaging inventories shippable roots under `packages/cli/daemon/substance-surfaces.json` [scripts/build-package.sh:119-124]().
* **Import Rewriting**: Internal imports pointing to `@openrig/daemon` are rewritten to relative dist paths since the daemon is bundled internally rather than published independently [scripts/build-package.sh:152-155]().

Sources: [scripts/build-package.sh:1-158](), [scripts/build-testbed-cli-pack.test.mjs:1-112]()

---

# Page: Gate Lanes, Build and Release Process

# Gate Lanes, Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [context7.json](context7.json)
- [docs/as-built/cli-reference.md](docs/as-built/cli-reference.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/daemon/package.json](packages/daemon/package.json)
- [packages/daemon/scripts/gen-control-plane-json.mjs](packages/daemon/scripts/gen-control-plane-json.mjs)
- [packages/daemon/test/control-plane-json-generator.test.ts](packages/daemon/test/control-plane-json-generator.test.ts)
- [packages/daemon/test/skill-refs-membership-chain.test.ts](packages/daemon/test/skill-refs-membership-chain.test.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [scripts/check-first-run-references.mjs](scripts/check-first-run-references.mjs)
- [scripts/check-first-run-references.test.mjs](scripts/check-first-run-references.test.mjs)
- [scripts/check-internal-leak-guard.mjs](scripts/check-internal-leak-guard.mjs)
- [scripts/check-internal-leak-guard.test.mjs](scripts/check-internal-leak-guard.test.mjs)
- [scripts/check-substance-gate.mjs](scripts/check-substance-gate.mjs)
- [scripts/check-substance-gate.test.mjs](scripts/check-substance-gate.test.mjs)
- [scripts/gate-lane-candidate-binding.test.mjs](scripts/gate-lane-candidate-binding.test.mjs)
- [scripts/gate-lane-consume.mjs](scripts/gate-lane-consume.mjs)
- [scripts/gate-lane-consume.test.mjs](scripts/gate-lane-consume.test.mjs)
- [scripts/gate-lane-exclusions.json](scripts/gate-lane-exclusions.json)
- [scripts/gate-lane-hermeticity.mjs](scripts/gate-lane-hermeticity.mjs)
- [scripts/gate-lane-hermeticity.test.mjs](scripts/gate-lane-hermeticity.test.mjs)
- [scripts/gate-lane-ledger.mjs](scripts/gate-lane-ledger.mjs)
- [scripts/gate-lane-ledger.test.mjs](scripts/gate-lane-ledger.test.mjs)
- [scripts/gate-lane-run.mjs](scripts/gate-lane-run.mjs)
- [scripts/gate-lane-run.test.mjs](scripts/gate-lane-run.test.mjs)
- [scripts/gate-lane.mjs](scripts/gate-lane.mjs)
- [scripts/internal-leak-scanner.mjs](scripts/internal-leak-scanner.mjs)
- [scripts/internal-leak-scanner.test.mjs](scripts/internal-leak-scanner.test.mjs)
- [scripts/internal-tokens.generated.json](scripts/internal-tokens.generated.json)
- [scripts/mirror-skills.mjs](scripts/mirror-skills.mjs)
- [scripts/mirror-skills.test.mjs](scripts/mirror-skills.test.mjs)
- [scripts/product-control-plane.test.mjs](scripts/product-control-plane.test.mjs)
- [scripts/regen-edge-digests.mjs](scripts/regen-edge-digests.mjs)

</details>



## Purpose and Scope
This section details the release engineering pipeline, verification mechanisms, and quality gates used in OpenRig. It covers the machine-wide gate-lane execution runner and its locking/exclusion infrastructure, substance and packing gates, verification scripts for packaged builtins, build and publishing procedures, and release documentation hygiene including `CHANGELOG.md` and versioned release notes.

Sources: [package.json:1-33](), [CHANGELOG.md:1-25]()

---

## Gate-Lane Scripts, Lock, and Exclusion Ledger

OpenRig uses a structured gate runner to validate code integrity before commits or releases. The primary entrypoint is `scripts/gate-lane.mjs`, which orchestrates a machine-wide mutex lock (`scripts/gate-lane-lock.mjs`), foreign load observation, exclusion ledger processing (`scripts/gate-lane-exclusions.json`), and parallel test/typecheck execution legs (`scripts/gate-lane-run.mjs`).

```mermaid
graph TD
    subgraph "Gate Lane Entry"
    A["cli: main()"] --> B["acquireGateLane() in gate-lane-lock.mjs"]
    B -->|Contention / Locked| C["renderRefusal() & Exit 2"]
    B -->|Acquired| D["resolveVerdictDestination()"]
    end
    subgraph "Execution & Verification"
    D --> E["observeForeignLoad()"]
    E --> F["readCandidateSha()"]
    F --> G["assertCandidateClean()"]
    G --> H["checkDependencyRoot()"]
    H --> I["runGate() in gate-lane-run.mjs"]
    end
    subgraph "Outcome"
    I --> J["Write gate-lane-verdict.json"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Gate-lane execution architecture showing entrypoint acquisition, safety checks, and verdict generation.*

### Code-Space Architecture Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
    NL_LANE["Gate Lane Mutex Lock"] --> NL_VERIFY["Candidate Cleanliness & Dependency Root Check"]
    NL_VERIFY --> NL_EXEC["Parallel Test/Typecheck Runner"]
    end

    subgraph "Code Entity Space"
    CE_LANE["acquireGateLane() in scripts/gate-lane-lock.mjs"] --> CE_CLEAN["assertCandidateClean() in scripts/gate-lane.mjs"]
    CE_CLEAN --> CE_DEP["checkDependencyRoot() in scripts/gate-lane-hermeticity.mjs"]
    CE_DEP --> CE_RUN["runGate() in scripts/gate-lane-run.mjs"]
    end

    NL_LANE -.-> CE_LANE
    NL_VERIFY -.-> CE_CLEAN
    NL_VERIFY -.-> CE_DEP
    NL_EXEC -.-> CE_RUN

    classDef default stroke:#000,fill:none;
```
*Figure 2: Natural Language to Code Entity mapping for gate-lane execution.*

Sources: [scripts/gate-lane.mjs:1-143](), [scripts/gate-lane-exclusions.json:1-6]()

---

## Substance and Packing Gates

To prevent hollow or malformed packages, OpenRig runs substance checks via `scripts/check-substance-gate.mjs` and verifies packaging constraints across monorepo workspaces. The substance gate checks that critical source files and artifacts contain non-trivial implementations rather than empty stubs or placeholder comments. Packing tests validate that all workspace files conform to publication inclusion lists (`files` arrays in package definitions).

```mermaid
graph TD
    A["npm run gate:substance"] --> B["check-substance-gate.mjs"]
    B --> C["Verify core source files non-empty"]
    B --> D["Validate AST / exports"]
    
    E["npm run test:repo"] --> F["check-packing-policies.test.mjs"]
    F --> G["Inspect package.json files arrays"]
    G --> H["Verify inclusion of dist, schemas, licenses"]

    classDef default stroke:#000,fill:none;
```
*Figure 3: Substance and packing verification pipeline.*

Sources: [package.json:27-28](), [scripts/check-substance-gate.test.mjs:1-70]()

---

## Packaged Builtins Verification

OpenRig bundles specific policies, workflow specs, and foundational scripts within its distribution packages. The built-in assets (such as default YAML policies and skill mirrors) are verified against workspace definitions using scripts like `scripts/mirror-skills.mjs` to ensure runtime integrity and avoid drift between canonical sources and deployed skill mirrors.

```mermaid
graph LR
    A["packages/daemon/specs/agents/shared/skills/"] --> B["mirror-skills.mjs checkMode()"]
    C["skills/_canonical/"] --> B
    B -->|Drift Detected| D["Exit Non-Zero / stale message"]
    B -->|Match Verified| E["Passes mirror check"]

    classDef default stroke:#000,fill:none;
```
*Figure 4: Builtin verification and skills mirroring data flow.*

### Code-Space Architecture Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
    NL_MIRROR["Canonical Skills Mirroring"] --> NL_CHECK["Drift Detection via Checksum"]
    NL_CHECK --> NL_LEAK["Internal Leak Scanning"]
    end

    subgraph "Code Entity Space"
    CE_RSYNC["runRsync() in scripts/mirror-skills.mjs"] --> CE_PARSE["parseChanges() in scripts/mirror-skills.mjs"]
    CE_PARSE --> CE_CHECK["checkMode() in scripts/mirror-skills.mjs"]
    CE_CHECK --> CE_SCAN["scanInternalLeaks() in scripts/internal-leak-scanner.mjs"]
    end

    NL_MIRROR -.-> CE_RSYNC
    NL_CHECK -.-> CE_PARSE
    NL_CHECK -.-> CE_CHECK
    NL_LEAK -.-> CE_SCAN

    classDef default stroke:#000,fill:none;
```
*Figure 5: Natural Language to Code Entity mapping for skill mirroring and verification.*

Sources: [scripts/mirror-skills.mjs:21-122](), [package.json:23-26]()

---

## Build, Packaging, and Publishing Scripts

The monorepo structure coordinates builds across workspaces (`packages/daemon`, `packages/cli`, `packages/tui`, `packages/ui`). The root `package.json` delegates compilation and packaging tasks to shell scripts and workspace-specific commands.

```mermaid
graph TD
    subgraph "Workspace Build Seams"
    A["Root: npm run build"] --> B["npm run build --workspaces"]
    B --> C["packages/daemon: tsc + copy-workflow-specs"]
    B --> D["packages/cli: tsc + prepare-workspace-build"]
    B --> E["packages/ui: tsc + vite build"]
    end
    subgraph "Packaging & Distribution"
    F["npm run build:package"] --> G["scripts/build-package.sh"]
    G --> H["Packtar / Tarball Assembly"]
    H --> I["Prepublish Verification"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 6: Monorepo build and packaging sequence.*

Sources: [package.json:13-22](), [packages/cli/package.json:40-46](), [packages/daemon/package.json:78-85]()

---

## CHANGELOG, Release Notes, and SDLC Conventions

OpenRig maintains agent-readable release documentation via `CHANGELOG.md` and detailed versioned release entries. Release governance enforces capability-delta lifecycle rules, strict dependency pinning (such as `node >=22`), and honest change tracking prior to publishing package artifacts.

Sources: [CHANGELOG.md:1-33](), [packages/cli/package.json:69-71]()

---

# Page: Documentation and SDLC Conventions

# Documentation and SDLC Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/developing-openrig/SKILL.md](.agents/skills/developing-openrig/SKILL.md)
- [.claude/skills/developing-openrig/SKILL.md](.claude/skills/developing-openrig/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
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
- [docs/as-built/codemap.md](docs/as-built/codemap.md)
- [docs/as-built/frontmatter-schema.md](docs/as-built/frontmatter-schema.md)
- [docs/reference/legacy-topology-migration.md](docs/reference/legacy-topology-migration.md)
- [docs/reference/mission-install.md](docs/reference/mission-install.md)
- [docs/reference/planning-dial.md](docs/reference/planning-dial.md)
- [docs/reference/product-journey-sdlc.md](docs/reference/product-journey-sdlc.md)
- [docs/reference/product-management-pass.md](docs/reference/product-management-pass.md)
- [docs/reference/release-boundary.md](docs/reference/release-boundary.md)
- [docs/reference/sdlc-conventions.md](docs/reference/sdlc-conventions.md)
- [docs/reference/wave-sdlc.md](docs/reference/wave-sdlc.md)
- [packages/daemon/assets/guidance/openrig-start.md](packages/daemon/assets/guidance/openrig-start.md)
- [packages/daemon/context-packs-src/help/help.md](packages/daemon/context-packs-src/help/help.md)
- [packages/daemon/context-packs-src/help/manifest.yaml](packages/daemon/context-packs-src/help/manifest.yaml)
- [packages/daemon/context-packs-src/reference/getting-started.md](packages/daemon/context-packs-src/reference/getting-started.md)
- [packages/daemon/context-packs-src/reference/instance-layout.md](packages/daemon/context-packs-src/reference/instance-layout.md)
- [packages/daemon/policies/examples/my-cautious-dev.policy.md](packages/daemon/policies/examples/my-cautious-dev.policy.md)

</details>



## Purpose and Scope

This page details OpenRig's documentation topology, Software Development Life Cycle (SDLC) conventions, wave-based parallel execution models, knowledge maturity tiers, and built-in permission policy distribution and validation mechanics. It defines how specifications, reference manuals, as-built architectural modules, and policy enforcement gates maintain alignment across the monorepo [docs/reference/sdlc-conventions.md:1-15, docs/as-built/architecture.md:21-46].

Sources: `docs/reference/sdlc-conventions.md:1-15`, `docs/as-built/architecture.md:21-46`

---

## 1. Documentation Structure: As-Built vs Reference

OpenRig bifurcates its persistent documentation into two foundational branches: `docs/as-built/` and `docs/reference/`, indexed by a central codemap (`docs/as-built/codemap.md`) [docs/as-built/codemap.md:1-24] and architecture redirect stubs [docs/as-built/architecture.md:1-15].

* **`docs/as-built/`**: Describes shipped system state, internal code modules, architectural invariants, and package boundaries [docs/as-built/architecture.md:21-46].
* **`docs/reference/`**: Houses declarative schema references (`rig-spec.md`, `agent-spec.md`), operational SOPs, and normative SDLC control planes (`sdlc-conventions.md`) [docs/reference/sdlc-conventions.md:1-15].

### Documentation and Code Mapping Architecture
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
      A["SDLC Policy Conventions" --> B["docs/reference/sdlc-conventions.md"]]
      C["As-Built Shipped Code Index" --> D["docs/as-built/codemap.md"]]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
      B --> E["packages/daemon/src/domain/"]
      D --> F["packages/daemon/src/startup.ts"]
      D --> G["packages/cli/src/index.ts"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: `docs/reference/sdlc-conventions.md:1-15`, `docs/as-built/architecture.md:1-24`, `docs/as-built/codemap.md:1-38`

---

## 2. SDLC Conventions, Waves, and Dispatch Data

OpenRig coordinates multi-agent coding work through a selectable component menu rather than a rigid linear pipeline [docs/reference/sdlc-conventions.md:28-34]. 

### Part A vs Part B Execution
* **Part A (Simple SDLC)**: The default advisor/fail-open path for agents, comprising artifact conventions, proportionality, advisory audits, and honesty rails [docs/reference/sdlc-conventions.md:16-25].
* **Part B (Rigorous Overlay)**: Applied only when explicitly assigned to a named task by the human operator, introducing proof contracts, C1 proof drops, and locked role contracts [docs/reference/sdlc-conventions.md:16-25].

### The Wave Model and Dispatch Data (S27)
Slices build in parallel across disjoint file territories, aggregated serially by an integrator, with independent wave-level reviews [docs/reference/sdlc-conventions.md:35-43]. Execution state is made programmatically derivable via three dispatch data disciplines:
1. **EC-1 (Edges in Frontmatter)**: Open slices declare hard dependencies in `depends_on:` and soft dependencies via `SOFT-AFTER:` lines [docs/reference/sdlc-conventions.md:40-40].
2. **EC-2 (Wave-as-Data)**: Wave composition lives on a durable queue row tagged `wave-map` with `format:wave-map-v1` [docs/reference/sdlc-conventions.md:40-40].
3. **EC-3 (Dispatch Naming)**: Build batons carry `worktree_path=<path>` to serve as join keys for `rig view show execution` [docs/reference/sdlc-conventions.md:40-40].

### Wave Execution Sequence
```mermaid
sequenceDiagram
    participant Human as "Operator / PM"
    participant Spec as "RigSpec / Slice YAML"
    participant Wave as "Wave Engine"
    participant Integrator as "Serial Integrator"

    Human->>Spec: "Author mission slices and dependencies (EC-1)"
    Spec->>Wave: "Compose durable wave-map (EC-2)"
    Wave->>Integrator: "Fan out batons with disjoint file territories"
    Integrator->>Wave: "Verify freeze candidate & merge serially"
```
Sources: `docs/reference/sdlc-conventions.md:35-43`

---

## 3. Built-In Policy Architecture & Verification

OpenRig ships built-in permission policies located in `packages/daemon/policies/builtin/`. Verification of packaged built-ins is enforced by verification scripts and tests that check package identity, assert exact SHA-256 digests against authority records, and execute compiled daemon bootstraps [docs/as-built/architecture/adapters-and-runtimes.md:108-121, CONTRIBUTING.md:58-70].

### Permission Policy Resolution Architecture
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
      A["Permission Policy Spec" --> B["packages/daemon/policies/builtin/yolo.policy.md"]]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
      B --> C["packages/daemon/src/domain/permission-policy/policy-ref.ts"]
      C --> D["packages/daemon/src/startup.ts"]
      D --> E["createDaemon()"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: `docs/as-built/architecture/adapters-and-runtimes.md:108-121`, `CONTRIBUTING.md:58-70`

---

## 4. Knowledge Maturity and Governance Gates

OpenRig enforces content and substance gates during build and release processes via verification scripts, tests, and documentation standards [CONTRIBUTING.md:58-70].

* **Substance Gate Checks**: Scans artifacts for internal path leakage, verifies human judgment receipts, and partitions file trees into content and derived classes [CONTRIBUTING.md:58-70].
* **Knowledge Maturity**: Tracks documentation and design maturity from draft to canon across the codebase, ensuring unverified assumptions do not leak into production artifacts [docs/reference/sdlc-conventions.md:1-15].

Sources: `CONTRIBUTING.md:58-70`, `docs/reference/sdlc-conventions.md:1-15`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/reference/agent-spec.md](docs/reference/agent-spec.md)
- [docs/reference/agent-startup-guide.md](docs/reference/agent-startup-guide.md)
- [docs/reference/edge-types.md](docs/reference/edge-types.md)
- [docs/reference/getting-started.md](docs/reference/getting-started.md)
- [docs/reference/help.md](docs/reference/help.md)
- [docs/reference/rig-spec.md](docs/reference/rig-spec.md)
- [docs/reference/rosters.md](docs/reference/rosters.md)
- [packages/cli/src/cli-error.ts](packages/cli/src/cli-error.ts)
- [packages/cli/src/commands/queue.ts](packages/cli/src/commands/queue.ts)
- [packages/cli/src/commands/setup.ts](packages/cli/src/commands/setup.ts)
- [packages/cli/src/daemon-reachability.ts](packages/cli/src/daemon-reachability.ts)
- [packages/cli/test/daemon-blocked-connection.test.ts](packages/cli/test/daemon-blocked-connection.test.ts)
- [packages/cli/test/queue-destination-advisory.test.ts](packages/cli/test/queue-destination-advisory.test.ts)
- [packages/cli/test/queue.test.ts](packages/cli/test/queue.test.ts)
- [packages/cli/test/response-integrity.test.ts](packages/cli/test/response-integrity.test.ts)
- [packages/cli/test/setup-output.test.ts](packages/cli/test/setup-output.test.ts)
- [packages/cli/test/setup.test.ts](packages/cli/test/setup.test.ts)
- [packages/cli/test/wake-after-invalid-duration.test.ts](packages/cli/test/wake-after-invalid-duration.test.ts)
- [packages/daemon/assets/onboarding/02-self-and-competent-action.md](packages/daemon/assets/onboarding/02-self-and-competent-action.md)
- [packages/daemon/assets/skills/rigs/SKILL.md](packages/daemon/assets/skills/rigs/SKILL.md)
- [packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md](packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md)
- [packages/daemon/specs/rigs/launch/kernel/culture/CULTURE.md](packages/daemon/specs/rigs/launch/kernel/culture/CULTURE.md)
- [packages/daemon/src/db/all-migrations.ts](packages/daemon/src/db/all-migrations.ts)
- [packages/daemon/src/domain/hot-potato-enforcer.ts](packages/daemon/src/domain/hot-potato-enforcer.ts)
- [packages/daemon/src/domain/inbox-handler.ts](packages/daemon/src/domain/inbox-handler.ts)
- [packages/daemon/src/domain/queue-repository.ts](packages/daemon/src/domain/queue-repository.ts)
- [packages/daemon/src/domain/queue-transition-log.ts](packages/daemon/src/domain/queue-transition-log.ts)
- [packages/daemon/src/domain/rig-expansion-service.ts](packages/daemon/src/domain/rig-expansion-service.ts)
- [packages/daemon/src/domain/rig-repository.ts](packages/daemon/src/domain/rig-repository.ts)
- [packages/daemon/src/domain/rigspec-instantiator.ts](packages/daemon/src/domain/rigspec-instantiator.ts)
- [packages/daemon/src/domain/rigspec-preflight.ts](packages/daemon/src/domain/rigspec-preflight.ts)
- [packages/daemon/src/domain/types.ts](packages/daemon/src/domain/types.ts)
- [packages/daemon/src/routes/queue.ts](packages/daemon/src/routes/queue.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/startup.ts](packages/daemon/src/startup.ts)
- [packages/daemon/test/helpers/test-app.ts](packages/daemon/test/helpers/test-app.ts)
- [packages/daemon/test/inbox-handler.test.ts](packages/daemon/test/inbox-handler.test.ts)
- [packages/daemon/test/permission-policy-discovery.test.ts](packages/daemon/test/permission-policy-discovery.test.ts)
- [packages/daemon/test/pod-rigspec-instantiator.test.ts](packages/daemon/test/pod-rigspec-instantiator.test.ts)
- [packages/daemon/test/queue-cross-host-create.test.ts](packages/daemon/test/queue-cross-host-create.test.ts)
- [packages/daemon/test/queue-cross-host-handoff.test.ts](packages/daemon/test/queue-cross-host-handoff.test.ts)
- [packages/daemon/test/queue-list-compact.test.ts](packages/daemon/test/queue-list-compact.test.ts)
- [packages/daemon/test/queue-recent-transitions.test.ts](packages/daemon/test/queue-recent-transitions.test.ts)
- [packages/daemon/test/queue-repository.test.ts](packages/daemon/test/queue-repository.test.ts)
- [packages/daemon/test/queue-routes.test.ts](packages/daemon/test/queue-routes.test.ts)
- [packages/daemon/test/reconcile-warning-order.test.ts](packages/daemon/test/reconcile-warning-order.test.ts)
- [packages/daemon/test/rig-expansion-route.test.ts](packages/daemon/test/rig-expansion-route.test.ts)
- [packages/daemon/test/rig-repository.test.ts](packages/daemon/test/rig-repository.test.ts)
- [packages/daemon/test/self-host-queue-sender.test.ts](packages/daemon/test/self-host-queue-sender.test.ts)
- [packages/tui/test/founder-live-qa-correction.test.ts](packages/tui/test/founder-live-qa-correction.test.ts)
- [packages/tui/test/instance-mission-control.test.ts](packages/tui/test/instance-mission-control.test.ts)
- [skills/rigs/SKILL.md](skills/rigs/SKILL.md)

</details>



## Purpose and Scope

This page provides exact technical definitions for OpenRig-specific terms, architectural primitives, and runtime structures. Each entry defines the system concept and points to its governing codebase implementations, schema representations, and core type definitions.

---

## 1. Topologies and Core Entities

### Rig
A top-level administrative boundary and containment unit for a multi-agent topology. A rig groups pods, nodes, edges, and shared operational configurations into a single managed system.
- **Code Entity**: Defined as `Rig` in `[packages/daemon/src/domain/types.ts:3-8]()`.

### Pod
A logical grouping within a rig designed to organize related agent seats by namespace, operational domain, or team structure, complete with inherited continuity policies.
- **Code Entity**: Defined as `Pod` in `[packages/daemon/src/domain/types.ts:10-18]()`.

### Node / Seat
An execution endpoint representing a single agent or infrastructure instance within a rig. In domain documentation, "seat" refers to the operational role (e.g., owner, checker), while "node" refers to the underlying database and orchestration entity.
- **Code Entity**: Defined as `Node` in `[packages/daemon/src/domain/types.ts:29-61]()`.

### Logical ID
A human-readable, stable identifier for a node within a rig (e.g., `dev-build`, `dev-qa`), independent of ephemeral database primary keys or runtime process IDs.
- **Code Entity**: Referenced as `logicalId` in `[packages/daemon/src/domain/types.ts:32]()`.

### Session Name
The concrete name of the underlying terminal transport session (such as a `tmux` session or window) bound to a running node occupant.
- **Code Entity**: Defined as `sessionName` in `[packages/daemon/src/domain/types.ts:88]()`.

### Occupant Tenure
The active generational lifespan of an agent session occupying a node. When an agent is restarted, restored, or rotated, a new occupant tenure begins while preserving the underlying node identity and provenance stack.
- **Code Entity**: Governed by occupant lifecycle fields and tenures schema in `[packages/daemon/src/domain/types.ts:55]()` and `[packages/daemon/test/helpers/test-app.ts:36-39]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Rig["Rig"]
        Pod["Pod"]
        Seat["Seat / Node"]
    end

    subgraph "Code Entity Space"
        RigType["Rig Interface\n[packages/daemon/src/domain/types.ts:3-8]"]
        PodType["Pod Interface\n[packages/daemon/src/domain/types.ts:10-18]"]
        NodeType["Node Interface\n[packages/daemon/src/domain/types.ts:29-61]"]
    end

    Rig --> RigType
    Pod --> PodType
    Seat --> NodeType
```

**Sources:**
- `[packages/daemon/src/domain/types.ts:3-61]()`
- `[packages/daemon/test/helpers/test-app.ts:36-39]()`

---

## 2. State, Resume and Provenance

### Resume Token / Provenance
Opaque tokens and structured ledger metadata used by runtime harnesses (such as Claude Code or Codex) to resume previous conversation histories across container reboots or crash recoveries. Provenance tracks verification freshness and generation validity.
- **Code Entity**: Defined in `[packages/daemon/src/domain/types.ts:90-97]()`.

### Identity Provenance
The cryptographic and configurational verification record that ties a running agent session to its authorized spec, profile, and permission policy boundaries.
- **Code Entity**: Governed by session origin and identity validation logic in `[packages/daemon/src/domain/types.ts:101]()`.

### Honest-Unknown
An architectural rendering discipline where missing, unread, or unresolvable telemetry states are explicitly surfaced as unknown (`null` or explicit unverified indicators) rather than synthesized, guessed, or defaulted to safe-looking values.
- **Code Entity**: Enforced across state hydrators and type models [packages/daemon/src/domain/queue-repository.ts:104-110]().

### Sidecar / Launch ID
An ephemeral auxiliary process or correlation ID associated with a runtime adapter or runner (such as the Pi runner protocol) to isolate launch attempts and track process state.
- **Code Entity**: Managed via runner and session state structures in `[packages/daemon/src/domain/types.ts:85-104]()`.

**Sources:**
- `[packages/daemon/src/domain/types.ts:85-104]()`
- `[packages/daemon/src/domain/queue-repository.ts:104-110]()`

---

## 3. Coordination, Workflows, and Gateways

### QItem (Queue Item)
A durable unit of work passed between agents or humans, tracking source, destination, priority, tier, and execution state (`pending`, `in-progress`, `done`, `blocked`, etc.).
- **Code Entity**: Defined as `QueueItem` and `QueueState` in `[packages/daemon/src/domain/queue-repository.ts:33-43]()`.

### Hot-Potato Closure
The architectural rule governing queue item transition: work cannot remain parked indefinitely without clear ownership and bounded-time execution. Transactions enforcing closure require explicit validation rules and target repository scoping.
- **Code Entity**: Implemented via `[packages/daemon/src/domain/queue-repository.ts:19-22]()`.

### Wake Intent
A durable intent record generated to wake a dormant agent or trigger a system action in response to an incoming queue item, message, or timeout event.
- **Code Entity**: Managed by `[packages/daemon/src/domain/outbox-handler.ts:9-10]()` and queue wake repositories `[packages/daemon/src/domain/queue-repository.ts:25-28]()`.

### Outbox / Inbox
The messaging infrastructure pattern used to reliably dispatch events, wake intents, and agent messages across network boundaries and process lifecycles.
- **Code Entity**: Managed via `[packages/daemon/src/domain/outbox-handler.ts:9-10]()` and `[packages/daemon/src/domain/inbox-handler.ts:14-15]()`.

### Parking
A state where an agent or queue item is suspended pending external admission, human intervention, or dependency resolution, protected by specific validation enforcers.
- **Code Entity**: Governed by human route enforcers and parking status definitions in `[packages/daemon/src/domain/queue-repository.ts:23-28]()`.

### Scope / Slice / Mission
Hierarchical primitives for structuring project execution graphs. Missions decompose into slices, which map to operational scopes and governing workspaces.
- **Code Entity**: Represented in daemon execution routes `[packages/daemon/src/server.ts:102-107]()`.

### Gate Lane
A governed execution check or release requirement evaluated during workflow progression, build steps, or CI/CD test pipelines.
- **Code Entity**: Evaluated through workflow compilation and test infrastructure `[packages/daemon/src/server.ts:102]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        QItem["Queue Item (QItem)"]
        Wake["Wake Intent"]
        Closure["Hot-Potato Closure"]
    end

    subgraph "Code Entity Space"
        QItemType["QueueItem Interface\n[packages/daemon/src/domain/queue-repository.ts:33-43]"]
        OutboxHandler["OutboxHandler\n[packages/daemon/src/domain/outbox-handler.ts:9-10]"]
        ClosureEnforcer["HotPotatoEnforcer\n[packages/daemon/src/domain/queue-repository.ts:19-22]"]
    end

    QItem --> QItemType
    Wake --> OutboxHandler
    Closure --> ClosureEnforcer
```

**Sources:**
- `[packages/daemon/src/domain/queue-repository.ts:19-43]()`
- `[packages/daemon/src/domain/outbox-handler.ts:9-10]()`
- `[packages/daemon/src/domain/inbox-handler.ts:14-15]()`
- `[packages/daemon/src/server.ts:102-107]()`

---

## 4. Specifications, Bundles, and Execution Plans

### RigSpec / AgentSpec / RigBundle
Declarative configuration formats expressed in YAML. `RigSpec` defines multi-pod/multi-node topologies, `AgentSpec` defines individual agent configurations and resource requirements, and `RigBundle` packages these specs with assets into a distributable archive.
- **Code Entity**: Schemas and parsers defined in specification modules `[packages/daemon/src/domain/rigspec-instantiator.ts:15-17]()` and reference definitions `[docs/reference/rig-spec.md:1-5]()`.

### Bind Plan
The resolved mapping configuration that connects abstract nodes to concrete terminal transport bindings (such as `tmux` sessions, windows, and panes or `cmux` surfaces).
- **Code Entity**: Represented by the `Binding` interface in `[packages/daemon/src/domain/types.ts:72-83]()`.

### Projection Plan
The runtime data transformation pipeline that maps database state, inventory reads, and event logs into user-facing snapshots for CLI and UI clients.
- **Code Entity**: Handled by projection services such as `[packages/daemon/src/startup.ts:75]()`.

### Managed Block
A designated configuration section in user dotfiles or workspace settings (such as `~/.tmux.conf` or hook registrations) automatically managed and updated by OpenRig setup routines.
- **Code Entity**: Managed via configuration disclosures and setup routines in `[packages/cli/src/commands/setup.ts:85-113]()`.

### Context Pack
Addressable markdown bundles and profile source resolutions provided to agents to bootstrap their runtime knowledge and operational context.
- **Code Entity**: Manifests and library routes located in `[packages/daemon/src/server.ts:85]()`.

### Skill Mirror
The canonical storage layout and synchronization mechanism that mirrors skill definitions into local agent skill directories (e.g., `~/.claude/skills`).
- **Code Entity**: Tracked via skill registries and setup guidelines in `[skills/rigs/SKILL.md:98-103]()`.

### YOLO Posture
An execution mode configuration that relaxes specific permission prompts or sandbox restrictions for automated agent runs, used explicitly under operator discretion.
- **Code Entity**: Configured via runtime settings and policy schemas in `[docs/reference/rig-spec.md:180-181]()`.

### Crash Cart
The emergency recovery cockpit and diagnostic subsystem used when a daemon fails or a fleet enters an unverified state, providing ledger exploration and restoration primitives.
- **Code Entity**: Rendered via crash cart routes in `[packages/daemon/src/server.ts:46]()`.

**Sources:**
- `[packages/daemon/src/domain/types.ts:72-83]()`
- `[packages/daemon/src/domain/rigspec-instantiator.ts:15-17]()`
- `[packages/daemon/src/startup.ts:75]()`
- `[packages/daemon/src/server.ts:46-85]()`
- `[packages/cli/src/commands/setup.ts:85-113]()`
- `[docs/reference/rig-spec.md:1-181]()`
- `[skills/rigs/SKILL.md:98-103]()`