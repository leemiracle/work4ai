# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/cli.zh-CN.md](docs/reference/cli.zh-CN.md)
- [packages/ai/src/credentials.ts](packages/ai/src/credentials.ts)
- [packages/ai/test/credentials.test.ts](packages/ai/test/credentials.test.ts)
- [packages/bridges/src/convert/import-session.ts](packages/bridges/src/convert/import-session.ts)
- [packages/bridges/test/convert/import-session.test.ts](packages/bridges/test/convert/import-session.test.ts)
- [packages/cli/launch/daemon-entry-failure.e2e.test.ts](packages/cli/launch/daemon-entry-failure.e2e.test.ts)
- [packages/cli/src/bin.ts](packages/cli/src/bin.ts)
- [packages/cli/src/boot/local.ts](packages/cli/src/boot/local.ts)
- [start-local-windows.ps1](start-local-windows.ps1)
- [tools/test-start-local-windows.ps1](tools/test-start-local-windows.ps1)

</details>



## Purpose and Scope
This page covers the core installation workflow, runtime invocation via `agh serve`, CLI prompt modes, `AGH_HOME` state and data directory resolution, local development orchestration scripts, and the monorepo workspace layout of Agnes Harness (AGH). It provides technical mechanics for booting local instances, understanding environment variables, and tracing entry-point execution paths from CLI invocation down to host assembly.

Sources: [packages/cli/src/bin.ts:1-43](), [start-local-windows.ps1:1-24]()

---

## Workspace Layout and Monorepo Structure
Agnes Harness is structured as a TypeScript/Node.js monorepo containing packages split by responsibilities (CLI, daemon, host, protocol, SDK, resource control, packages). The CLI package acts as the primary operator surface, compiling down to distribution entry points.

The installation and packaging logic determines runtime paths using `hostRootFrom()`, which resolves the root directory depending on whether the process runs via Node Single Executable Application (SEA), a packaged build, or local source development [packages/cli/src/boot/local.ts:59-63]():

```
agnes-harness/
├── packages/
│   ├── cli/             # CLI entry points, argument parsing, TUI/print modes (@agnes/cli)
│   ├── daemon/          # Background supervisor, RPC methods, process pool (@agnes/daemon)
│   ├── host/            # Workspace binding, storage adapters, credentials (@agnes/host)
│   ├── core/            # Event-sourced agent loop, step state machine (@agnes/core)
│   ├── protocol/        # Wire contracts, JSON-RPC schemas, validation (@agnes/protocol)
│   ├── sdk/             # Client SDK and memory journals (@agnes/sdk)
│   └── resource-control/# Resource operation CLI and control plane (@agnes/resource-control-cli)
├── start-local-windows.ps1 # Windows local dev orchestration and process guard
└── package.json          # Monorepo root manifest
```

Sources: [packages/cli/src/boot/local.ts:54-64]()

---

## Environment and `AGH_HOME` Resolution
AGH stores configuration, profile metadata, databases, and cached packages under a designated home directory. Data directory selection follows a strict fallback order evaluated by both the CLI and local startup scripts [start-local-windows.ps1:8-17]():

1. `AGH_HOME` environment variable (if non-empty).
2. The deprecated `AGNES_HOME` environment variable.
3. `HOME/.agh` (or `HOME` directory combined with `.agh/data`).
4. `%USERPROFILE%\.agh\data` on Windows (via `os.homedir()`).

### Data Directory Resolution Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Environment & Home Directories"]
        A["AGH_HOME Environment Variable"]
        B["AGNES_HOME Environment Variable"]
        C["OS Home Directory (HOME / USERPROFILE)"]
    end

    subgraph CodeEntitySpace ["Code Entity Mapping"]
        D["Resolve-LocalDataDir [start-local-windows.ps1:11-22]"]
        E["assembleLocalHost [packages/cli/src/boot/local.ts:151-166]"]
        F["ResolvedProfile Data Directory"]
    end

    A -->|"Primary Path"| D
    B -->|"Fallback Path"| D
    C -->|"Default Storage Root"| D
    D -->|"Constructs Data Path"| E
    E -->|"Binds Profiles & Stores"| F
```
Sources: [start-local-windows.ps1:8-22](), [packages/cli/src/boot/local.ts:151-166]()

---

## CLI Prompt Modes and Execution
The CLI binary entry point (`packages/cli/src/bin.ts`) routes execution depending on terminal characteristics, flags, and subcommands.

### Execution Modes
* **Interactive TUI Mode**: Default when `stdout` / `stdin` are TTYs and no print flags are provided [docs/reference/cli.md:19]().
* **Print Mode**: Default when running outside a TTY, or explicitly requested via `--mode text|json` or `-p [prompt]` [docs/reference/cli.md:20-21]().
* **Web Server (`agh serve`)**: Spins up the local app server and UI workbench [docs/reference/cli.md:43]().
* **ACP Mode (`agh acp`)**: Executes the Agent Client Protocol entry point [docs/reference/cli.md:31]().

### CLI Execution Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["CLI Commands & Operator Intent"]
        A["agh serve [--port N]"]
        B["agh [prompt]"]
        C["agh -p [prompt]"]
    end

    subgraph CodeEntitySpace ["Runtime Entry & Routing"]
        D["main() [packages/cli/src/bin.ts]"]
        E["bootLocal [packages/cli/src/boot/local.ts]"]
        F["createHost [packages/host/src/host.ts]"]
    end

    A -->|"Web Launch"| D
    B -->|"TTY Detection"| D
    C -->|"Piped / One-shot"| D
    D -->|"Initializes Environment"| E
    E -->|"Assembles Host Service"| F
```
Sources: [packages/cli/src/bin.ts:1-43](), [packages/cli/src/boot/local.ts:151-166](), [docs/reference/cli.md:19-43]()

---

## Local Development Scripts and Process Fencing
For local development on Windows, `start-local-windows.ps1` orchestrates dependency installation, building `@agnes/cli`, stopping existing verified instances, and starting the daemon or web workbench. 

To prevent unauthorized process termination or command injection, the helper script implements strict process identity checks (`Test-LocalAgnesProcess`) that validate command line tokens, executable paths, build outputs under `packages/cli/dist`, and exact flags (`--profile`, `--data-dir`, `--cwd`) [start-local-windows.ps1:31-65]().

Sources: [start-local-windows.ps1:1-86](), [tools/test-start-local-windows.ps1:1-62]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/architecture.svg](docs/assets/architecture.svg)
- [docs/assets/architecture.zh-CN.svg](docs/assets/architecture.zh-CN.svg)
- [docs/develop/architecture.md](docs/develop/architecture.md)
- [docs/develop/architecture.zh-CN.md](docs/develop/architecture.zh-CN.md)
- [docs/guide/mhs.md](docs/guide/mhs.md)
- [docs/guide/mhs.zh-CN.md](docs/guide/mhs.zh-CN.md)
- [packages/core/src/child/factory.ts](packages/core/src/child/factory.ts)
- [packages/core/src/kernel.ts](packages/core/src/kernel.ts)
- [packages/core/src/log/session-log.ts](packages/core/src/log/session-log.ts)
- [packages/core/src/step/session.ts](packages/core/src/step/session.ts)
- [packages/core/test/fork.test.ts](packages/core/test/fork.test.ts)
- [packages/core/test/kernel.test.ts](packages/core/test/kernel.test.ts)
- [packages/daemon/src/local/methods/acp.ts](packages/daemon/src/local/methods/acp.ts)
- [packages/daemon/src/local/methods/agnes.ts](packages/daemon/src/local/methods/agnes.ts)
- [packages/daemon/test/session-extras.test.ts](packages/daemon/test/session-extras.test.ts)
- [packages/host/src/host.ts](packages/host/src/host.ts)
- [packages/host/src/session.ts](packages/host/src/session.ts)
- [packages/host/test/session.test.ts](packages/host/test/session.test.ts)
- [tools/public-docs/render-architecture.mjs](tools/public-docs/render-architecture.mjs)

</details>



## Purpose and Scope

This page details the end-to-end execution flow of Agnes Harness (AGH), tracing requests from clients through the daemon, host layer, core kernel, workers, and extensions. It maps abstract architectural concepts to concrete code entities, classes, and file paths within the monorepo [docs/develop/architecture.md:1-12]().

Sources: `docs/develop/architecture.md:1-12`

---

## End-to-End Request Flow

The execution flow begins when a client (Web workbench via `@agnes/sdk/browser`, CLI, or SDK) submits a prompt or task. Requests are routed over WebSocket or IPC to the daemon, which delegates execution to session workers [docs/develop/architecture.md:28-45]().

```mermaid
flowchart TD
    subgraph ClientSpace ["Client & SDK"]
        A["BrowserClient @agnes/sdk/browser"] -->|WebSocket| B["DaemonRpcServer packages/daemon"]
    end
    subgraph RuntimeSpace ["Daemon & Worker Runtime"]
        B -->|Spawn/Route| C["SessionWorker packages/worker-runtime"]
        C -->|Assembles| D["HostSession packages/host/src/host.ts"]
    end
    subgraph CoreSpace ["Core Kernel"]
        D -->|Instantiates| E["Kernel packages/core/src/kernel.ts"]
        E -->|Manages| F["SessionImpl packages/core/src/step/session.ts"]
        F -->|Appends Ledger| G["SessionLogImpl packages/core/src/log/session-log.ts"]
    end
    
    Sources: docs/develop/architecture.md:28-45, packages/core/src/kernel.ts:1-45, packages/core/src/step/session.ts:1-35
```

### Component Flow and Mapping to Code Entities

1. **Client / Gateway**: Clients send structured payloads over the wire. The protocol boundaries are enforced by shared schemas [packages/daemon/src/local/methods/acp.ts]().
2. **Daemon & Supervisor**: The daemon manages session lifecycles, routing events and approval requests [docs/develop/architecture.md:55-64]().
3. **Host Assembly**: `HostSession` (`packages/host/src/host.ts`) initializes profiles, configuration stores, security adapters, and sandbox bindings before invoking core [packages/host/src/session.ts:32-54]().
4. **Core Kernel**: `Kernel` (`packages/core/src/kernel.ts`) acts as the composition root, instantiating `SessionImpl` (`packages/core/src/step/session.ts`) to execute the agent loop [packages/core/src/kernel.ts:79-151]().

Sources: `docs/develop/architecture.md:55-64`, `packages/host/src/session.ts:32-54`, `packages/core/src/kernel.ts:79-151`

---

## System-to-Code Mapping: Execution Pipeline

The following diagram bridges natural language subsystem names to their concrete code counterparts in the core engine and host layers.

```mermaid
graph TD
    subgraph NL_Space ["Natural Language Space"]
        Brain["LLM Brain"]
        Memory["Harness Memory"]
        Body["MHS Body / Tools"]
    end

    subgraph Code_Space ["Code Entity Space"]
        Brain -->|Inference Engine| AI["runInference packages/core/src/step/inference.ts"]
        Memory -->|Append-Only Log| Log["SessionLogImpl packages/core/src/log/session-log.ts"]
        Memory -->|Subagent Tree| Children["KernelChildren packages/core/src/child/factory.ts"]
        Body -->|Tool Dispatch| Dispatch["dispatchTool packages/core/src/effects/tool-dispatch.ts"]
        Body -->|Workspace Isolation| Workspace["SessionWorkspaceRuntime packages/core/src/workspace/runtime.ts"]
    end

    Sources: packages/core/src/step/session.ts:34-48, packages/core/src/log/session-log.ts:77-188, packages/core/src/child/factory.ts:28-38
```

Sources: `packages/core/src/step/session.ts:34-48`, `packages/core/src/log/session-log.ts:77-188`, `packages/core/src/child/factory.ts:28-38`

---

## The Core Ledger and State Machine

At the heart of `SessionImpl` (`packages/core/src/step/session.ts`) is an event-sourced ledger managed by `SessionLogImpl` (`packages/core/src/log/session-log.ts`) [packages/core/src/log/session-log.ts:77-188]().

### Ledger Characteristics
- **Append-Only Serialization**: All state transitions, tool invocations, and model turns are recorded as immutable event batches.
- **Writer Leases**: Leases enforce single-writer guarantees per session via `StorageAdapter` methods (`packages/core/src/log/storage.ts`) [packages/core/src/log/session-log.ts:162-188]().
- **Integrity Verification**: `verifyLedger` verifies cryptographic integrity chains across session log pages prior to exposing replayed state [packages/core/src/log/session-log.ts:168-174]().

Sources: `packages/core/src/log/session-log.ts:77-188`

---

## Step Machine and Tool Execution Pipeline

The agent loop executes in discrete phases governed by `SessionImpl`. The pipeline handles input verification, model inference, tool batching, and stop gates.

```mermaid
graph LR
    Input["verifyInput packages/core/src/step/verify-input.ts"] --> Inference["runInference packages/core/src/step/inference.ts"]
    Inference --> Tools["runToolsPhase packages/core/src/step/tools.ts"]
    Tools --> Approvals["approveAndExecute packages/core/src/effects/approval-answer.ts"]
    Approvals --> Gate["checkpointRoutine packages/core/src/step/gate.ts"]
    Gate -->|Continue| Inference
    Gate -->|Complete| Done([Task Finished])

    Sources: packages/core/src/step/session.ts:103-131
```

### Key Execution Functions
- **Input Verification**: `stepVerifyInput` normalizes incoming user prompts and validates message image tokens [packages/core/src/step/verify-input.ts]() [packages/core/src/step/session.ts:131]().
- **Inference**: `runInference` coordinates with the active AI provider adapter to stream model responses and tool call requests [packages/core/src/step/session.ts:122]().
- **Tool Dispatch & Approval**: `runToolsPhase` evaluates tool policies, applies taint tracking, and dispatches approved tool calls through `dispatchTool` [packages/core/src/step/session.ts:43-46, 130]().

Sources: `packages/core/src/step/session.ts:43-46`, `packages/core/src/step/session.ts:122-131`, `packages/core/src/step/verify-input.ts:1`

---

## Host Configuration and Workspace Binding

Host coordinates between the daemon and core by resolving user presets, verifying hard requirements (such as Sandbox L1 capabilities or language runtimes), and establishing workspace bindings [packages/host/src/session.ts:32-134]().

- **Session Keys**: Computed via `sessionKey`, hashing the working directory scope and profile identifier [packages/host/src/session.ts:56-59]().
- **Preset Enforcement**: `checkPresetHardRequirements` validates preset declarations against host-supported capabilities before session creation [packages/host/src/session.ts:79-134]().

Sources: `packages/host/src/session.ts:32-134`

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/security.md](docs/guide/security.md)
- [docs/guide/security.zh-CN.md](docs/guide/security.zh-CN.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [docs/reference/configuration.zh-CN.md](docs/reference/configuration.zh-CN.md)
- [packages/base/presets/base.yaml](packages/base/presets/base.yaml)
- [packages/base/test/preset.test.ts](packages/base/test/preset.test.ts)
- [packages/code/test/matrix.test.ts](packages/code/test/matrix.test.ts)
- [packages/core/src/effects/tool-context.ts](packages/core/src/effects/tool-context.ts)
- [packages/core/src/step/preset.ts](packages/core/src/step/preset.ts)
- [packages/core/test/preset.test.ts](packages/core/test/preset.test.ts)
- [packages/host/src/adapters/credential-files.ts](packages/host/src/adapters/credential-files.ts)
- [packages/host/src/configuration.ts](packages/host/src/configuration.ts)
- [packages/host/test/configuration.test.ts](packages/host/test/configuration.test.ts)
- [packages/host/test/credential-store.test.ts](packages/host/test/credential-store.test.ts)
- [packages/host/test/presets/view.test.ts](packages/host/test/presets/view.test.ts)
- [packages/protocol/gen/ts/preset.ts](packages/protocol/gen/ts/preset.ts)
- [packages/protocol/schema/preset.json](packages/protocol/schema/preset.json)
- [packages/protocol/test/i9-auth-contracts.test.ts](packages/protocol/test/i9-auth-contracts.test.ts)
- [packages/web/src/locales/settings.ts](packages/web/src/locales/settings.ts)
- [packages/web/src/settings.ts](packages/web/src/settings.ts)
- [packages/web/test/settings.test.ts](packages/web/test/settings.test.ts)

</details>



This page provides full technical documentation for the configuration architecture of Agnes Harness (AGH). It covers runtime profiles, preset configurations, `configuration.json` storage, provider account management, credential security, and environment variables.

---

## 1. Locations, Hierarchy, and Environment Variables

Agnes Harness resolves its runtime configuration by merging a baseline template, user profile layers, Host configuration overlays, and project-local workspace overrides. 

### Resolution Hierarchy
1. **Environment Variables**: `AGH_HOME`, `AGNES_HOME` (legacy fallback with deprecation warnings), `AGNES_PROFILE` / `--profile`, and `AGNES_WEB_ORIGIN`.
2. **User Profile Layer**: Stored at `AGH_HOME/profiles/NAME/profile.yaml`.
3. **Host Configuration Service Overlay**: Stored at `AGH_HOME/profiles/NAME/configuration.json` (managed via RPC/Web UI, containing provider accounts, selected models, and secret references).
4. **Workspace Local Layer**: Project-level overrides located at `PROJECT/.agh/profile.local.yaml`, subject to project trust and execution permissions.

> [!NOTE]
> Changing the current working directory (`cwd`) alone does not select a different daemon instance. Relative paths are resolved against the active workspace root.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Environment & Home Root"] --> B["User Profile Layer"]
      B --> C["Host Configuration Service Overlay"]
      C --> D["Workspace Local Overrides"]
    end
    subgraph "Code Entity Space"
      A1["AGH_HOME / AGNES_HOME"] --> B1["packages/host/src/profile/resolve.ts"]
      B1 --> C1["packages/host/src/configuration.ts"]
      C1 --> D1["packages/host/src/profile/inputs.ts"]
    end
    A --> A1
    B --> B1
    C --> C1
    D --> D1

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: `docs/reference/configuration.md`*, `packages/host/src/configuration.ts`

---

## 2. Profile Schema and Fields

Runtime profiles define execution parameters, package bindings, adapter choices, network transports, data directories, and system capability ceilings.

### Profile Manifest Structure
The profile schema (`schemaVersion: 1`) organizes operational parameters into clear sections:
* `name`, `schemaVersion`, `extends`: Profile identity and inheritance declarations.
* `packages`: Declares external packages, sources, enablement flags, and plugin settings.
* `seams`: Binds required interface implementations (such as storage, platform, and execution wrappers).
* `provider`: Configures routing, model catalog rules, and endpoint mappings. The route name `default` is a reserved sentinel.
* `adapters`: Selects concrete implementations for storage, filesystem (`fs`), execution (`exec`), platform, and secrets.
* `transports`: Sets up communication interfaces (`stdio`, `unix`, `ws-tls`).
* `dataDir`, `cacheDir`: Specifies paths for state persistence and caching.

```mermaid
graph TD
    subgraph "Natural Language Space"
      P1["Profile Manifest"] --> P2["Package Sources"]
      P1 --> P3["Seams & Adapters"]
      P1 --> P4["Provider Routing"]
      P1 --> P5["Approvals & Policy"]
    end
    subgraph "Code EntitySpace"
      P1_Code["RuntimeProfileManifest"] --> P2_Code["packages/host/src/profile/types.ts"]
      P3_Code["SeamRuntime"] --> P3_Code_File["packages/core/src/effects/wrap.ts"]
      P4_Code["ConfigurationService"] --> P4_Code_File["packages/host/src/configuration.ts"]
    end
    P1 --> P1_Code
    P3 --> P3_Code
    P4 --> P4_Code

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: `packages/host/src/profile/types.ts`*, `docs/reference/configuration.md`

---

## 3. Presets, Budgets, and Tool Limits

Presets define execution guardrails including token limits, tool output truncation, timeout policies, and maximum step constraints.

### Preset Parameters
* `model.max_tokens`: Defines the maximum output tokens per single model request (`packages/protocol/schema/preset.json`). Defaults to provider settings if omitted.
* `tools.output_max_bytes`: Integer between `4096` and `1048576` (default `32768`). Truncates oversized tool outputs, storing full outputs as retrievable artifacts (`artifact://...`).
* `tools.timeout_ms`: Minimum `1000`, default `120000`. Maximum execution time for a tool call before kernel interruption.
* `tools.timeouts`: Mapping of specific tool names to custom timeout millisecond values (e.g., `timeouts.shell: 600000`).
* `budget.max_steps`: Controls cumulative execution steps per task. Set to `null` by default in standard presets (`base`, `standard`, `claw`) to remove artificial turn caps, permitting long-running operations.

```typescript
// Conceptual preset configuration mapping
// Sources: packages/core/src/step/preset.ts, packages/protocol/schema/preset.json
```
*Sources: `docs/reference/configuration.md`*, `packages/core/src/step/preset.ts`

---

## 4. Configuration Service and Provider Accounts

The Host layer exposes a `ConfigurationService` interface [packages/host/src/configuration.ts:147-155]() responsible for managing persistent accounts, validating model credentials, and performing atomic writes to `configuration.json`.

### Configuration Service Operations
* `get()`: Returns the current `ConfigSnapshot`.
* `test(input)`: Validates provider endpoints and queries available model catalogs.
* `save(input)`: Persists atomic updates to configuration revisions (`expectedRevision`), preventing race conditions.
* `account(input)`: Modifies account entries and default routing parameters.

### Error Codes
When configuration or credential validation fails, the service throws a `ConfigurationError` [packages/host/src/configuration.ts:105-145]() carrying precise error codes:
* `CONFIG_INVALID_INPUT`: Malformed configuration properties.
* `CONFIG_CREDENTIAL_PERMISSIONS`: Incorrect file/directory permission modes.
* `CONFIG_CREDENTIAL_STORE`: Credential store is unavailable or corrupt.
* `CONFIG_REVISION_CONFLICT`: Revision mismatch during concurrent writes.

*Sources: `packages/host/src/configuration.ts`*, `docs/reference/configuration.md`

---

## 5. Credential Store, Security, and File Enforcement

Model credentials and OAuth tokens are stored in private files under `AGH_HOME/secrets/` and `AGH_HOME/auth/`. Public configuration files never contain raw secrets, utilizing `secret://namespace/name` references instead.

### File Permission Enforcement
To prevent unauthorized read access, the harness enforces strict filesystem permissions upon initialization and reading:
* **POSIX Systems**: Directories must be set to mode `0700`, and credential files to mode `0600`, owned by the executing user process.
* **Windows Systems**: Relies on native discretionary access control lists (DACLs) via `@agnes/system-node` utilities [packages/host/src/adapters/credential-files.ts:51-68]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      CS1["Credential Read Request"] --> CS2["Parse secret:// Reference"]
      CS2 --> CS3["Verify Path Anchoring & Symlinks"]
      CS3 --> CS4["Check POSIX Modes or Windows ACL"]
      CS4 --> CS5["Read / Write Envelope Safely"]
    end
    subgraph "Code Entity Space"
      CS1_Code["createCredentialStore"] --> CS2_Code["parseCredentialRef"]
      CS2_Code --> CS3_Code["resolveCredentialFile"]
      CS3_Code --> CS4_Code["credentialFileEnforcement"]
      CS4_Code --> CS5_Code["CredentialStoreError"]
    end
    CS1 --> CS1_Code
    CS2 --> CS2_Code
    CS3 --> CS3_Code
    CS4 --> CS4_Code
    CS5 --> CS5_Code

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: `packages/host/src/adapters/credential-files.ts`*, `docs/guide/security.md`

---

# Page: Core Engine (@agnes/core)

# Core Engine (@agnes/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/child/factory.ts](packages/core/src/child/factory.ts)
- [packages/core/src/kernel.ts](packages/core/src/kernel.ts)
- [packages/core/src/log/session-log.ts](packages/core/src/log/session-log.ts)
- [packages/core/src/reduce/chunked-map.ts](packages/core/src/reduce/chunked-map.ts)
- [packages/core/src/step/session.ts](packages/core/src/step/session.ts)
- [packages/core/test/fork-live-parent.test.ts](packages/core/test/fork-live-parent.test.ts)
- [packages/core/test/fork.test.ts](packages/core/test/fork.test.ts)
- [packages/core/test/kernel.test.ts](packages/core/test/kernel.test.ts)
- [packages/core/test/open-replay.test.ts](packages/core/test/open-replay.test.ts)
- [packages/core/test/reduce-equivalence.test.ts](packages/core/test/reduce-equivalence.test.ts)
- [packages/core/test/reduce-purity.test.ts](packages/core/test/reduce-purity.test.ts)
- [packages/core/test/reducer.test.ts](packages/core/test/reducer.test.ts)
- [packages/core/test/tracker.test.ts](packages/core/test/tracker.test.ts)
- [packages/core/testkit/encode-ledger-state.ts](packages/core/testkit/encode-ledger-state.ts)
- [packages/core/testkit/index.ts](packages/core/testkit/index.ts)
- [packages/core/testkit/op-cell-cases.ts](packages/core/testkit/op-cell-cases.ts)
- [packages/host/src/session.ts](packages/host/src/session.ts)
- [packages/host/test/session.test.ts](packages/host/test/session.test.ts)

</details>



The `@agnes/core` package is the core execution engine of the Agnes Harness (AGH). It implements an event-sourced agent loop, state machine progression, session ledger durability, tool orchestration, and multi-agent tree delegation. This document provides a high-level overview of the core engine subsystems. 

---

## Sessions, Kernel and the Ledger

The core engine is anchored by the `Kernel` class [packages/core/src/kernel.ts:79-132] and the `SessionImpl` runtime [packages/core/src/step/session.ts]. The `Kernel` acts as the composition root, managing shared registries for tools, hooks, and resources while instantiating isolated session instances. Each session maintains a state-tracked ledger via `SessionLogImpl` [packages/core/src/log/session-log.ts:77-188], which provides append-only event durability, optimistic concurrency control through writer leases, and in-memory materialized register maps.

For comprehensive details on composition roots, session log lifecycle, writer leases, register states (`op.state`), and session recovery, see [Sessions, Kernel and the Ledger](#2.1).

Diagram: Kernel Composition and Session Routing
```mermaid
graph TD
    Kernel["Kernel"] -->|creates| Session["SessionImpl"]
    Session -->|appends| Log["SessionLogImpl"]
    Log -->|persists via| Storage["StorageAdapter"]
    Kernel -->|registers| Tools["ToolRegistry"]
    Session -->|evaluates| Tracker["StateTracker"]
```
Sources: `packages/core/src/kernel.ts`, `packages/core/src/step/session.ts`, `packages/core/src/log/session-log.ts`

---

## Step Machine: Inference, Tools, Gates

The agent execution model operates via an event-sourced step phase machine. A session turn advances through request derivation, model inference (`runInference`), tool execution batches (`runToolsPhase`), stop gate evaluations, and context compaction or summarization [packages/core/src/step/session.ts]. The step machine ensures that every state transition is recorded as an immutable event before proceeding to subsequent phases.

For detailed information on request derivation, inference loops, tool dispatch batches, stop gates, and compaction routines, see [Step Machine: Inference, Tools, Gates](#2.2).

Diagram: Step Phase Transition Loop
```mermaid
graph TD
    Start["TurnStart"] --> Derive["DeriveRequest"]
    Derive --> Infer["runInference"]
    Infer --> Gate["StopGates"]
    Gate -->|tools requested| Tools["runToolsPhase"]
    Tools --> Infer
    Gate -->|completed| End["TurnEnd"]
```
Sources: `packages/core/src/step/session.ts`, `packages/core/src/kernel.ts`

---

## Tool Execution, Policy and Approvals

Tool execution in `@agnes/core` is governed by strict policy envelopes, taint propagation, and approval workflows. When an agent requests a tool invocation, the harness evaluates resolved tool call policies, checks permission grants, and manages interactive approval states (`approveAndExecute`) [packages/core/src/step/session.ts]. Unverified or high-risk tool operations taint the session state and enforce sandbox boundaries.

For deep technical details on approval callbacks, resolved policies, taint tracking, and grant scopes, see [Tool Execution, Policy and Approvals](#2.3).

Sources: `packages/core/src/step/session.ts`, `packages/core/src/registry/tool-policy.ts`

---

## Subagents: Fork and Spawn

Child session creation is handled by `KernelChildren` [packages/core/src/child/factory.ts:28-38], which implements the `ChildrenFactory` interface. The engine supports branching an existing session via `fork` or creating independent child tasks via `spawn`. Subagent generation depth, token budgets (`treeBudgetCredits`), fan-out limits, and workspace sandboxing are strictly enforced at creation time to prevent runaway recursion.

For details on child session factories, budget inheritances, generation depth checks, and workspace isolation, see [Subagents: Fork and Spawn](#2.4).

Sources: `packages/core/src/child/factory.ts`, `packages/core/src/kernel.ts`

---

# Page: Sessions, Kernel and the Ledger

# Sessions, Kernel and the Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/child/factory.ts](packages/core/src/child/factory.ts)
- [packages/core/src/kernel.ts](packages/core/src/kernel.ts)
- [packages/core/src/log/session-log.ts](packages/core/src/log/session-log.ts)
- [packages/core/src/log/storage.ts](packages/core/src/log/storage.ts)
- [packages/core/src/reduce/chunked-map.ts](packages/core/src/reduce/chunked-map.ts)
- [packages/core/src/reduce/tracker.ts](packages/core/src/reduce/tracker.ts)
- [packages/core/src/step/session.ts](packages/core/src/step/session.ts)
- [packages/core/test/fold-gate.test.ts](packages/core/test/fold-gate.test.ts)
- [packages/core/test/fork-live-parent.test.ts](packages/core/test/fork-live-parent.test.ts)
- [packages/core/test/fork.test.ts](packages/core/test/fork.test.ts)
- [packages/core/test/kernel.test.ts](packages/core/test/kernel.test.ts)
- [packages/core/test/old-ledger.test.ts](packages/core/test/old-ledger.test.ts)
- [packages/core/test/open-replay.test.ts](packages/core/test/open-replay.test.ts)
- [packages/core/test/reduce-equivalence.test.ts](packages/core/test/reduce-equivalence.test.ts)
- [packages/core/test/reduce-purity.test.ts](packages/core/test/reduce-purity.test.ts)
- [packages/core/test/reducer.test.ts](packages/core/test/reducer.test.ts)
- [packages/core/test/tracker.test.ts](packages/core/test/tracker.test.ts)
- [packages/core/testkit/encode-ledger-state.ts](packages/core/testkit/encode-ledger-state.ts)
- [packages/core/testkit/index.ts](packages/core/testkit/index.ts)
- [packages/core/testkit/op-cell-cases.ts](packages/core/testkit/op-cell-cases.ts)
- [packages/host/src/session.ts](packages/host/src/session.ts)
- [packages/host/test/session.test.ts](packages/host/test/session.test.ts)

</details>



## Purpose and Scope
This page details the core orchestration mechanics in `@agnes/core`, focusing on the `Kernel` composition root, the `SessionImpl` runtime encapsulation, the append-only event-sourced ledger (`SessionLogImpl`), writer leases, state registers (`op.state`), and recovery/forking primitives. 

Sources: `packages/core/src/kernel.ts:46-132]`, `packages/core/src/step/session.ts:1-166]`, `packages/core/src/log/session-log.ts:34-77]`

---

## Kernel Composition Root

The `Kernel` class acts as the primary composition root for the engine, tying together global registries (tools, hooks, resources), persistent storage adapters, security seams, and execution state. It is instantiated via `Kernel.create()` with a set of `KernelOptions` that define runtime capabilities.

```
Title: "Kernel Composition Root and Registries"
graph TD
    subgraph NaturalLanguage["System Concepts"]
        Root["Composition Root"]
        Registry["Tool & Hook Registries"]
        Storage["Storage Adapter"]
    end

    subgraph CodeSpace["Code Entities"]
        KernelClass["Kernel"]
        ToolReg["ToolRegistry"]
        HookReg["HookRegistry"]
        StoreAdapter["StorageAdapter"]
    end

    Root --> KernelClass
    Registry --> ToolReg
    Registry --> HookReg
    Storage --> StoreAdapter
    KernelClass --> ToolReg
    KernelClass --> HookReg
    KernelClass --> StoreAdapter
```

The `KernelOptions` type configuration enforces mandatory dependencies such as `storage`, `seams`, `provider`, and `fsOps`:

```typescript
export type KernelOptions = {
  storage: StorageAdapter
  seams: SeamImplementations
  provider: Provider
  contract: ContractRef
  preset: PresetView
  fsOps: FsOps
  netFetch: ToolContextDeps['netFetch']
  // ...
}
```
[packages/core/src/kernel.ts:79-132]()

Sources: `packages/core/src/kernel.ts:46-132]`

---

## Session Implementation (`SessionImpl`)

`SessionImpl` manages the active lifecycle of an agent session, coordinating turn progression, step machines, event emission, and effect scheduling. A session is bound to a specific session key, actor, and workspace configuration.

```
Title: "Session Execution Flow"
graph TD
    subgraph Natural["Session Lifecycle"]
        Open["Open Session"]
        Turn["Run Turn / Steps"]
        Close["Close & Release Lease"]
    end

    subgraph Code["Core Classes"]
        SessionClass["SessionImpl"]
        LogImpl["SessionLogImpl"]
        Tracker["StateTracker"]
    end

    Open --> SessionClass
    SessionClass --> LogImpl
    SessionClass --> Tracker
    Turn --> SessionClass
    Close --> SessionClass
```

The session consumes `SessionDeps` to interface with host adapters, workspace runtimes, and auxiliary capabilities.

Sources: `packages/core/src/kernel.ts:36-44]`, `packages/core/src/step/session.ts:1-166]`

---

## Append-Only Ledger and Storage Layer

Persistence in Agnes Harness relies on an append-only event ledger wrapped by `SessionLogImpl`. Every state mutation, turn boundary, tool invocation intent, and result is committed as an immutable sequence of events (`EventInput`) assigned monotonically increasing sequence numbers (`Seq`).

```typescript
export class SessionLogImpl {
  static async open(o: OpenLogOptions): Promise<SessionLogImpl> {
    const opened = await o.storage.open(o.key, { writerRunId: o.writerRunId, ttlMs: o.ttlMs })
    // Verifies integrity chain and replays state
    const integrityState = await verifyLedger(...)
    const rows = await o.storage.registers(o.key)
    return new SessionLogImpl(...)
  }
}
```
[packages/core/src/log/session-log.ts:162-188]()

Sources: `packages/core/src/log/session-log.ts:34-188]`

---

## Writer Leases and Concurrency

To prevent split-brain writes across multiple processes or workers, `SessionLogImpl` enforces exclusive writer leases via `StorageAdapter`. 

```
Title: "Writer Lease Management"
graph TD
    subgraph Natural["Lease Seams"]
        Acquire["Acquire Lease"]
        Renew["Background Renewal Timer"]
        Seal["Seal on Storage Fault"]
    end

    subgraph Code["Log Implementation"]
        OpenStorage["StorageAdapter.open"]
        SyncRenewal["SessionLogImpl.syncRenewal"]
        MarkFault["SessionLogImpl.markFaulted"]
    end

    Acquire --> OpenStorage
    Renew --> SyncRenewal
    Seal --> MarkFault
```

The writer lease uses an injectable timer pair (`Timers`) and a time-to-live (`ttlMs`) parameter to periodically renew ownership in storage [packages/core/src/log/session-log.ts:49-53](). If a commit fails or the lease expires, the log seals itself to prevent dependent appends [packages/core/src/log/session-log.ts:72-76]().

Sources: `packages/core/src/log/session-log.ts:49-76]`, `packages/core/src/log/storage.ts`

---

## Program Counter Registers (`op.state`)

The `StateTracker` maintains live ledger state by reducing incoming events [packages/core/src/reduce/tracker.ts:22-36](). Materialized registers (such as `plan.items`, `budget.state`, `artifact/job`, `inbox`, and `harness/entry`) are cached in memory for $O(1)$ lookups [packages/core/src/log/session-log.ts:131-134](), [packages/core/src/reduce/tracker.ts:43-49]().

```typescript
export class StateTracker {
  state: LedgerState = initialState()

  apply(events: Event[]): void {
    for (const e of events) this.state = reduce(this.state, e)
  }

  static async rebuild(log: SessionLogImpl, pageSize = SCAN_PAGE_MAX): Promise<StateTracker> {
    const t = new StateTracker()
    for await (const page of scanPages((q) => log.scan(q), { fromSeq: 1 }, pageSize)) t.apply(page)
    return t
  }
}
```
[packages/core/src/reduce/tracker.ts:23-36]()

The `verifyRegisters()` function checks the materialized register table against a full event ledger rebuild to detect state drift, discarding invalid tables when necessary [packages/core/src/reduce/tracker.ts:77-111]().

Sources: `packages/core/src/reduce/tracker.ts:22-111]`, `packages/core/src/log/session-log.ts:131-134]`

---

## Recovery, Forking, and Spawning

When a host session resumes after an ungraceful termination (such as a SIGKILL mid-inference), the host inspects recovery reports via `SessionRecovery` [packages/host/src/session.ts:30-54](). 

Subagents and child sessions are created via `KernelChildren`, which enforces generation limits, budget caps (`treeCapMicro`), and immutable prefix boundaries [packages/core/src/child/factory.ts:28-106]():

```typescript
export class KernelChildren implements ChildrenFactory {
  async createWithKind(kind: ChildKind, opts: CreateOpts): Promise<ChildHandle> {
    const parent = this.parent()
    const store = requireChildControl(parent.d.log.storage)
    const admitted = admitGeneration(parentDepth, parent.preset.generationLimit)
    // ...
    const created = await store.createDelegatedChild({ ... })
    return this.open(kind, parent, record, opts)
  }
}
```
[packages/core/src/child/factory.ts:43-142]()

Sources: `packages/host/src/session.ts:30-54]`, `packages/core/src/child/factory.ts:28-142]`, `packages/core/src/log/session-log.ts:195-198]`

---

# Page: Step Machine: Inference, Tools, Gates

# Step Machine: Inference, Tools, Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/test/acp.test.ts](packages/cli/test/acp.test.ts)
- [packages/cli/test/tui/app.test.ts](packages/cli/test/tui/app.test.ts)
- [packages/core/fixtures/op-state-golden/approval-parked.jsonl](packages/core/fixtures/op-state-golden/approval-parked.jsonl)
- [packages/core/fixtures/op-state-golden/approval-sync.jsonl](packages/core/fixtures/op-state-golden/approval-sync.jsonl)
- [packages/core/src/request/derive.ts](packages/core/src/request/derive.ts)
- [packages/core/src/step/inference.ts](packages/core/src/step/inference.ts)
- [packages/core/src/step/reentry.ts](packages/core/src/step/reentry.ts)
- [packages/core/src/step/summarize-call.ts](packages/core/src/step/summarize-call.ts)
- [packages/core/src/step/tool-args.ts](packages/core/src/step/tool-args.ts)
- [packages/core/src/step/verify-input.ts](packages/core/src/step/verify-input.ts)
- [packages/core/test/calibrate.test.ts](packages/core/test/calibrate.test.ts)
- [packages/core/test/inference.test.ts](packages/core/test/inference.test.ts)
- [packages/core/test/output-interrupted.test.ts](packages/core/test/output-interrupted.test.ts)
- [packages/core/test/summarize-call.test.ts](packages/core/test/summarize-call.test.ts)
- [packages/core/test/tool-args.test.ts](packages/core/test/tool-args.test.ts)
- [packages/daemon/src/local/project.ts](packages/daemon/src/local/project.ts)
- [packages/daemon/src/local/prompter.ts](packages/daemon/src/local/prompter.ts)
- [packages/daemon/test/bin-control.test.ts](packages/daemon/test/bin-control.test.ts)
- [packages/daemon/test/prompter.test.ts](packages/daemon/test/prompter.test.ts)
- [packages/web/test/composer-region.test.ts](packages/web/test/composer-region.test.ts)

</details>



## Purpose and Scope
This page details the inner workings of the core engine step machine (`@agnes/core`), which manages the lifecycle of agent turns. It covers request derivation, preflight budget calibration, model inference streaming, tool execution batches, argument validation, stop gate evaluation, and summarization mechanics.

Sources: `[packages/core/src/request/derive.ts:28-87]()`, `[packages/core/src/step/inference.ts:1-63]()`

---

## 1. Request Derivation and Preflight Calibration

The step machine initiates a turn by building a canonical request structure through `deriveRequest` [packages/core/src/request/derive.ts:41](). This function takes a `DeriveInput` object specifying the turn or summary kind, active harness entries, surface nodes, disclosed tools, and model configuration [packages/core/src/request/derive.ts:28-38](). 

Before sending the derived request to the model provider, preflight budget checks run. Depending on the preset configuration, `attemptProviderCount` or token estimation calculates expected usage [packages/core/src/step/inference.ts:51-55](). If `budget.preflight` is set to `'count'`, the harness invokes `provider.count` in the same transaction as `step/start`, writing a `budget.state` ledger record with the exact preflight count and bound hash [packages/core/test/calibrate.test.ts:48-69]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      UserPrompt["User Prompt & History Surface"]
      TokenBudget["Token Budget & Presets"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      DeriveInputData["DeriveInput Shape"]
      DeriveFn["deriveRequest()"]
      CalibrateFn["countCalibration()"]
      LedgerReq["LedgerRequest & Header"]
    end

    UserPrompt --> DeriveInputData
    TokenBudget --> CalibrateFn
    DeriveInputData --> DeriveFn
    CalibrateFn --> DeriveFn
    DeriveFn --> LedgerReq
```

Sources: `[packages/core/src/request/derive.ts:28-87]()`, `[packages/core/src/step/inference.ts:50-55]`, `[packages/core/test/calibrate.test.ts:48-90]()`

---

## 2. Inference Execution and Event Streaming

Once the request is derived, the machine transitions to the inference phase, creating an `effect/intent` of kind `'inference'` [packages/core/fixtures/op-state-golden/approval-sync.jsonl:6-7](). The core runtime invokes the provider's `infer` method, processing a stream of `InferenceEvent` chunks such as `text_delta`, `tool_use`, and `usage` [packages/core/test/output-interrupted.test.ts:17-25]().

If inference is interrupted mid-stream—due to a user stop, process termination, or a transport error—the partial text accumulated so far is written as an `assistant/output` row with state `'interrupted'` [packages/core/test/output-interrupted.test.ts:9-12](). This guarantees that streamed text is not lost across process restarts or abrupt cancellations.

Sources: `[packages/core/src/step/inference.ts:1-73]()`, `[packages/core/test/output-interrupted.test.ts:1-77]()`

---

## 3. Tool Execution Batches and Argument Validation

When the model requests tool calls, the step machine gathers them into batches. Before execution, arguments are validated against the tool definition schema using `toolArgumentError` [packages/core/src/step/verify-input.ts:100-104](). 

Tool verification builds a `CoreVerifyInput` structure summarizing recent tool keys, argument schema compliance, read-only status (`readOnlyCall`), and deviation counts [packages/core/src/step/verify-input.ts:18-25](). Each tool call is then subjected to policy checks and approval workflows (see Section 2.3).

Sources: `[packages/core/src/step/verify-input.ts:1-120]()`, `[packages/core/test/inference.test.ts:128-166]()`

---

## 4. Stop Gates, Verification, and Reentry

Stop gates evaluate whether a turn should conclude (`end_turn`, `max_tokens`) or continue executing [packages/core/src/step/verify-input.ts:28-32](). The function `turnVerifyInput` scans the ledger from the trigger sequence of the turn, aggregating assistant output hashes, tool results, and deviation events [packages/core/src/step/verify-input.ts:149-151]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      ModelStopReason["Model Stop Reason"]
      ExecutionProgress["Execution Progress & No-Progress Check"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      ScanWindow["scanWindow()"]
      AssembleInput["CoreVerifyInput"]
      StopGateFn["stopGate()"]
      ReentryMachine["runSlot() / reentry.ts"]
    end

    ModelStopReason --> StopGateFn
    ExecutionProgress --> ScanWindow
    ScanWindow --> AssembleInput
    AssembleInput --> StopGateFn
    StopGateFn --> ReentryMachine
```

If a loop or repetition is detected (e.g., identical consecutive surface tail hashes without new tool results), the stop gate triggers repair logic or terminates the turn with an appropriate reason.

Sources: `[packages/core/src/step/verify-input.ts:42-151]`, `[packages/core/src/step/reentry.ts:1-10]()`

---

## 5. Summarization Mechanics

To prevent context windows from overflowing during long-running sessions, the step machine invokes summarization passes. A summary request uses a dedicated `summaryPlan` structure [packages/core/src/request/derive.ts:65-70](), wrapping past conversation blocks and appending an explicit instruction section. The summarized output replaces historical messages while maintaining anchor continuity via ledger markers.

Sources: `[packages/core/src/request/derive.ts:28-70]()`

---

# Page: Tool Execution, Policy and Approvals

# Tool Execution, Policy and Approvals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/extensions/tools-core/src/tools/shell.ts](packages/base/extensions/tools-core/src/tools/shell.ts)
- [packages/base/extensions/tools-core/test/shell.test.ts](packages/base/extensions/tools-core/test/shell.test.ts)
- [packages/base/fixtures/tool-schemas/HASH](packages/base/fixtures/tool-schemas/HASH)
- [packages/base/testkit/tool-context.ts](packages/base/testkit/tool-context.ts)
- [packages/core/src/effects/seams.ts](packages/core/src/effects/seams.ts)
- [packages/core/src/step/tools.ts](packages/core/src/step/tools.ts)
- [packages/core/test/helpers/open-session.ts](packages/core/test/helpers/open-session.ts)
- [packages/core/test/tools-phase.test.ts](packages/core/test/tools-phase.test.ts)
- [packages/daemon/test/worker-skill-context.e2e.test.ts](packages/daemon/test/worker-skill-context.e2e.test.ts)
- [packages/extension-api/docs/CHANGELOG.md](packages/extension-api/docs/CHANGELOG.md)
- [packages/extension-api/docs/seams.md](packages/extension-api/docs/seams.md)
- [packages/extension-api/src/tool.ts](packages/extension-api/src/tool.ts)
- [packages/extension-api/test/tool.test-d.ts](packages/extension-api/test/tool.test-d.ts)
- [packages/host/src/adapters/exec-win32.ts](packages/host/src/adapters/exec-win32.ts)

</details>



This page covers the core engine's policy evaluation framework, taint tracking, approval workflows, and secure tool execution pipelines within `@agnes/core` and `@agnes/extension-api`. It details how model-generated tool calls are validated against static/dynamic policies, subjected to risk classification, gated by the `ApprovalSeam`, and safely executed within workspace boundaries.

---

## 1. Resolved Tool Call Policies and Metadata

Every tool in Agnes Harness defines a static metadata contract (`ToolMeta`) or supplies a synchronous dynamic classifier (`classify`) that resolves into a strict `ResolvedToolCallPolicy`. This policy governs whether a tool execution is read-only, destructive, replayable, or subject to human approval.

The `ResolvedToolCallPolicy` interface defines the security boundary for a validated tool invocation:

```typescript
export interface ResolvedToolCallPolicy {
  readonly isReadOnly: boolean
  readonly isDestructive: boolean
  readonly replay: ReplayPolicy
  readonly requiresApproval: RiskClass
  readonly approvalScopes: readonly string[]
}
```
*Sources: `packages/extension-api/src/tool.ts:23-29`*

Tool definitions use `defineTool` to bundle parameters, metadata, and optional policy classifiers:

```mermaid
graph TD
  "ModelCall" --> ["defineTool"|packages/extension-api/src/tool.ts]
  ["defineTool"|packages/extension-api/src/tool.ts] -->|"Static ToolMeta"| "ResolvedToolCallPolicy"
  ["defineTool"|packages/extension-api/src/tool.ts] -->|"Dynamic classify(args)"| "ResolvedToolCallPolicy"
  "ResolvedToolCallPolicy" --> ["ToolRegistry"|packages/core/src/registry/tools.ts]
```
*Sources: `packages/extension-api/src/tool.ts:55-66`, `packages/extension-api/test/tool.test-d.ts:45-73`*

* **`ToolMeta` constraints**: All base keys (`isReadOnly`, `isDestructive`, `isConcurrencySafe`, `isOpenWorld`, `replay`, `costHint`, `deferLoading`, `requiresApproval`) must be explicitly specified. Omitting keys or leaving optional fields malformed fails validation during `checkToolDef` [packages/extension-api/docs/CHANGELOG.md:48-53]().
* **`classify` function**: Dynamic tools (such as `computer_use`) evaluate arguments synchronously to return a customized `ResolvedToolCallPolicy` with specific `approvalScopes` [packages/extension-api/test/tool.test-d.ts:45-73](). Classifiers cannot mint host authority or transport states [packages/extension-api/test/tool.test-d.ts:81-122]().

*Sources: `packages/extension-api/src/tool.ts:23-66`, `packages/extension-api/test/tool.test-d.ts:45-122`*

---

## 2. Taint Tracking and Contextual Risk

Taint tracking monitors whether data originating from open-world sources (`isOpenWorld: true`, such as web fetches or unverified external documents) has entered the session state. 

* **Taint Propagation**: When an open-world tool returns untrusted content, the session or step is flagged with taint.
* **Approval Escalation**: Tools that normally require no approval or operate under lax policies are elevated to require explicit authorization when taint is present. This prevents untrusted external data from tricking the model into executing silent destructive actions.

*Sources: `packages/core/src/step/tools.ts:1-40`, `packages/core/src/effects/seams.ts:29-47`*

---

## 3. Approval Scopes, Grants, and the Approval Seam

When a tool call's resolved policy mandates approval (`requiresApproval: 'destructive'` or `'always'`), or when session taint demands it, the execution halts and dispatches an `ApprovalRequest` to the `ApprovalSeam`.

### Approval Seam Interface

The `ApprovalSeam` manages human-in-the-loop and automated guardian decisions:

```typescript
export interface ApprovalSeam {
  forWorkspace?(workspace: ApprovalWorkspaceBinding): ApprovalSeam | Promise<ApprovalSeam>
  ask(req: ApprovalRequest): Promise<Verdict | ApprovalAnswer | Pending>
  resume(ticket: string, verdict: Verdict): Promise<{ requestId: string; bindingHash: string; expiresAt: string } | null>
  guard?(req: ApprovalRequest): Promise<ApprovalGuardianDecision>
  listGrants?(query: ApprovalGrantQuery): Promise<ApprovalGrant[]>
  putGrant?(grant: ApprovalGrant): Promise<void>
  revokeGrant?(grantId: string, revokedAt: string): Promise<ApprovalGrant | null>
  onGrantRevoked?(listener: (grantId: string) => void): () => void
}
```
*Sources: `packages/core/src/effects/seams.ts:64-78`*

### Approval Data Flow

```mermaid
graph TD
  "PlannedCall" --> ["scheduleBatch"|packages/core/src/effects/scheduler.ts]
  ["scheduleBatch"|packages/core/src/effects/scheduler.ts] -->|"Check requiresApproval & Taint"| "ApprovalSeam"
  "ApprovalSeam" -->|"ask(ApprovalRequest)"| "UserOrGuardian"
  "UserOrGuardian" -->|"Verdict: allow-once / allow-session / reject"| ["approveAndExecute"|packages/core/src/step/tools.ts]
  ["approveAndExecute"|packages/core/src/step/tools.ts] -->|"Persist Grant"| "GrantStore"
```
*Sources: `packages/core/src/step/tools.ts:23-31`, `packages/core/src/effects/seams.ts:29-78`*

* **Approval Scopes**: Scopes restrict permissions granularly (e.g., `cua:click:background` or specific file path patterns) matching `APPROVAL_SCOPE_PATTERN` [packages/extension-api/src/tool.ts:32]().
* **Grants**: Grants (`newPermanentGrant`, `persistedToolApproval`) bypass repeated prompts for recurring authorized operations within matching scopes and profile hashes [packages/core/src/step/tools.ts:23-31]().

*Sources: `packages/core/src/step/tools.ts:23-31`, `packages/core/src/effects/seams.ts:14-78`, `packages/extension-api/src/tool.ts:31-38`*

---

## 4. Execution Architecture: `approveAndExecute` and Sandboxing

Once approved, tool batches are scheduled via `scheduleBatch` and processed through workspace invocation ports [packages/core/src/step/tools.ts:8-10]. 

### Example: The Shell Tool Execution Pipeline

The core shell tool (`shellTool`) illustrates how execution constraints, timeouts, and output guards interact during tool dispatch:

```mermaid
graph TD
  "ToolExecution" --> ["shellTool.execute"|packages/base/extensions/tools-core/src/tools/shell.ts]
  ["shellTool.execute"|packages/base/extensions/tools-core/src/tools/shell.ts] -->|"Clamp timeoutMs"| "SandboxExec"
  "SandboxExec" -->|"Capture stdout/stderr"| "OutputGuard"
  "OutputGuard" -->|"guardedResult"| "ToolResult"
```
*Sources: `packages/base/extensions/tools-core/src/tools/shell.ts:15-102`*

* **Timeout Enforcement**: Timeout limits are bounded between caller requests, preset defaults (`defaultTimeoutMs`), and host deployment caps (`ctx.timeoutMs`) [packages/base/extensions/tools-core/src/tools/shell.ts:66-68]().
* **Output Guards**: Long outputs are automatically truncated or offloaded to private artifact stores via `guardedResult` to prevent context window overflow [packages/base/extensions/tools-core/src/tools/shell.ts:80-97]().
* **Workspace Fencing**: All filesystem and process executions occur inside a managed workspace invocation context, ensuring path fencing and sandbox enforcement levels (`full`, `partial`, `none`) are strictly respected [packages/core/test/tools-phase.test.ts:62-129]().

*Sources: `packages/core/src/step/tools.ts:1-40`, `packages/base/extensions/tools-core/src/tools/shell.ts:15-102`, `packages/core/test/tools-phase.test.ts:62-129`*

---

# Page: Subagents: Fork and Spawn

# Subagents: Fork and Spawn

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/extensions/fs-checkpoint/test/seam.test.ts](packages/base/extensions/fs-checkpoint/test/seam.test.ts)
- [packages/core/src/child/store.ts](packages/core/src/child/store.ts)
- [packages/core/src/log/memory-storage.ts](packages/core/src/log/memory-storage.ts)
- [packages/core/test/child-creation-attempt.test.ts](packages/core/test/child-creation-attempt.test.ts)
- [packages/core/test/child-workspace-sandbox.test.ts](packages/core/test/child-workspace-sandbox.test.ts)
- [packages/core/test/helpers/child-traces.ts](packages/core/test/helpers/child-traces.ts)
- [packages/core/test/web-child-traces.slow.test.ts](packages/core/test/web-child-traces.slow.test.ts)
- [packages/host/src/adapters/child-control-sqlite.ts](packages/host/src/adapters/child-control-sqlite.ts)
- [packages/host/test/cache-prefix/fork.test.ts](packages/host/test/cache-prefix/fork.test.ts)
- [packages/host/test/task5-workspace-acceptance.test.ts](packages/host/test/task5-workspace-acceptance.test.ts)

</details>



## Purpose and Scope
This page details the implementation of subagent delegation within Agnes Harness (`@agnes/core` and `@agnes/host`). It covers the child session factory machinery, durable control stores, resource budgeting, generation depth restrictions, and workspace sandboxing enforced when parent sessions invoke `subagent_fork` or `subagent_spawn` tools.

Sources:
- `packages/core/src/child/store.ts:1-67`
- `packages/core/src/log/memory-storage.ts:1-78`

---

## 1. Child Control Store and Lifecycle Management

Child sessions are managed through the `ChildControlStore` interface, which tracks creation attempts, lifecycle states, and resource boundaries independently of the core append-only session ledger.

### Lifecycle State Machine
A child task transitions through explicit creation phases:
1. `creating`: Initial state when `createDelegatedChild` is executed.
2. `deferred`: Marked if creation is suspended prior to attachment.
3. `committed`: Successfully attached to the runtime kernel.
4. `cancelled` / `failed`: Terminated due to resource exhaustion, abort signals, or open failures.

```mermaid
graph TD
    subgraph "Code Entity Space: ChildControlStore"
    A["createDelegatedChild"] -->|"Attempt Started"| B["creating"]
    B -->|"deferCreatingChild"| C["deferred"]
    B -->|"beginChildAttempt"| D["creating"]
    B -->|"commitCreatingChild"| E["committed"]
    B -->|"cancelCreatingChild"| F["cancelled"]
    D -->|"commitCreatingChild"| E
    D -->|"cancelCreatingChild"| F
    end
```
Sources:
- `packages/core/src/child/store.ts:22-39`
- `packages/core/test/child-creation-attempt.test.ts:41-122`

The SQLite backend implementation (`sqliteChildControl`) manages table schemas, metadata validation, and uniqueness constraints for budget reservations and task records.

```mermaid
graph TD
    subgraph "Code Entity Space: Storage Backends"
    G["ChildControlStore"] --> H["MemoryStorage"]
    G --> I["sqliteChildControl"]
    I --> J["child_tasks"]
    I --> K["budget_reservations"]
    I --> L["child_control_meta"]
    end
```
Sources:
- `packages/core/src/log/memory-storage.ts:65-78`
- `packages/host/src/adapters/child-control-sqlite.ts:157-190`

Sources:
- `packages/core/src/child/store.ts:22-67`
- `packages/core/src/log/memory-storage.ts:65-78`
- `packages/host/src/adapters/child-control-sqlite.ts:157-190`
- `packages/core/test/child-creation-attempt.test.ts:41-122`

---

## 2. Budgets, Fan-Out, and Generation Depth

Subagent hierarchies are bounded by global and tree-level constraints configured in the agent preset or kernel options:
- `treeBudgetCredits`: Microcredit allocation shared across the execution tree.
- `generationLimit`: Maximum allowed nesting depth for subagent derivation.
- `maxFanOut`: Maximum concurrent active children permitted per parent session.

Exceeding `maxFanOut` or exhausting tree microcredits causes `admitFanOut` or microcredit validators to reject the child creation attempt with error codes such as `E_BUDGET` or `E_FANOUT`.

| Parameter | Type | Default / Scope | Description |
| :--- | :--- | :--- | :--- |
| `treeBudgetCredits` | `number` | Preset configuration | Total microcredits available to the session subtree. |
| `generationLimit` | `number` | Preset configuration | Maximum depth of recursive child delegation. |
| `maxFanOut` | `number` | Preset configuration | Maximum concurrent direct child sessions. |

Sources:
- `packages/core/src/log/memory-storage.ts:1-3`
- `packages/core/test/child-workspace-sandbox.test.ts:62-76`
- `packages/core/test/helpers/child-traces.ts:89-106`

---

## 3. Workspace Sandboxing for Children

Child sessions inherit or negotiate workspace sandboxing through `SandboxSeam` delegates fitted by the host environment. Unbound seams throw `E_WORKSPACE_REQUIRED`, preventing permissive fallbacks.

```mermaid
graph TD
    subgraph "Code Entity Space: Sandbox Seam Delegation"
    M["Kernel.create"] --> N["SandboxSeam"]
    N -->|"unbound"| O["E_WORKSPACE_REQUIRED"]
    N -->|"bound"| P["forWorkspace"]
    P --> Q["SandboxSeam Instance"]
    Q --> R["fsPolicy"]
    Q --> S["enforcement"]
    end
```
Sources:
- `packages/core/test/child-workspace-sandbox.test.ts:38-60`
- `packages/core/test/child-workspace-sandbox.test.ts:102-116`

When a child session initialization fails due to a missing or invalid workspace reservation, the runtime settles the child record as `failed`, releases its fan-out slot, and propagates the outcome to the `subagentEnd` hook.

Sources:
- `packages/core/test/child-workspace-sandbox.test.ts:118-179`

---

## 4. Fork vs. Spawn Semantics and Wire Prefix Inheritance

Agnes Harness distinguishes between two subagent invocation patterns:
1. `subagent_fork`: Retains the parent's message prefix and inference history up to the triggering step, preserving prompt caching tokens across model calls.
2. `subagent_spawn`: Initializes a fresh agent branch inheriting the parent's tools and system instructions, but starting a distinct conversation context.

```mermaid
graph TD
    subgraph "Code Entity Space: Wire Prefix Handling"
    T["subagent_fork"] --> U["expectExtends (Wire Capture)"]
    V["subagent_spawn"] --> W["child.tools === parent.tools"]
    V --> X["child.system === parent.system"]
    end
```
Sources:
- `packages/host/test/cache-prefix/fork.test.ts:63-121`
- `packages/host/test/cache-prefix/fork.test.ts:123-162`

---

# Page: Host Layer (@agnes/host)

# Host Layer (@agnes/host)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/test/computer-use-locked-package.test.ts](packages/base/test/computer-use-locked-package.test.ts)
- [packages/core/src/child/factory.ts](packages/core/src/child/factory.ts)
- [packages/core/src/kernel.ts](packages/core/src/kernel.ts)
- [packages/core/src/log/session-log.ts](packages/core/src/log/session-log.ts)
- [packages/core/src/step/session.ts](packages/core/src/step/session.ts)
- [packages/core/test/fork.test.ts](packages/core/test/fork.test.ts)
- [packages/core/test/kernel.test.ts](packages/core/test/kernel.test.ts)
- [packages/daemon/test/owner-lock.test.ts](packages/daemon/test/owner-lock.test.ts)
- [packages/daemon/test/runtime-target-probe.test.ts](packages/daemon/test/runtime-target-probe.test.ts)
- [packages/host/src/session.ts](packages/host/src/session.ts)
- [packages/host/test/host.test.ts](packages/host/test/host.test.ts)
- [packages/host/test/session.test.ts](packages/host/test/session.test.ts)

</details>



## Purpose and Scope
The `@agnes/host` package provides the foundational hosting and orchestration tier for Agnes Harness (AGH). It bridges the outer daemon/CLI boundary with the inner event-sourced engine (`@agnes/core`). The host layer manages workspace binding, adapter bundling, secure storage, configuration, credentials, and host-side computer-use runtimes. 

As a parent page, this document outlines the high-level responsibilities of the host layer. For deep technical details, refer to the individual child sections:
- Configuration and Credential Store: see [Configuration and Credential Store](#3.1)
- Filesystem and Sandboxing: see [Filesystem, Sandbox and Security Enforcement](#3.2)
- Storage and Artifacts: see [Storage and Artifacts](#3.3)
- Computer Use Runtimes: see [Computer Use](#3.4)

Sources: [packages/host/src/session.ts:1-25]()

---

## 3.1 Configuration and Credential Store
The configuration and credential store subsystem manages user settings, preset allowlists, profiles, and sensitive API keys or credentials. It enforces file permission rules (ensuring private access on disk) and provides configuration locking to prevent race conditions during concurrent daemon operations. 

Workspace keys and session profiles are deterministically derived using hashing functions like `sessionKey()` in `packages/host/src/session.ts:56-59`, which computes SHA-256 digests of the current working directory combined with profile and actor attributes.

For detailed information on `ConfigurationService`, `StoredConfiguration v2`, permission enforcement, and config locking, see [Configuration and Credential Store](#3.1).

Sources: [packages/host/src/session.ts:56-59](), [packages/host/test/host.test.ts:26-38]()

---

## 3.2 Filesystem, Sandbox and Security Enforcement
Security and sandboxing within the host layer rely on fenced filesystem operations (`FencedFs`), path restriction enforcement, and platform-specific isolation layers (Sandbox L0/L1). On Windows systems, this includes specific handling of DACLs and PowerShell command execution constraints. 

Preset verification checks hard requirements—such as whether a given preset demands sandbox level L1 or specific language code runtimes—via functions like `checkPresetHardRequirements()` [packages/host/src/session.ts:79-85] before initializing sessions.

For detailed coverage of `fs-io` adapters, path fencing, sandbox levels, and platform specifics, see [Filesystem, Sandbox and Security Enforcement](#3.2).

Sources: [packages/host/src/session.ts:79-118](), [packages/daemon/test/runtime-target-probe.test.ts:44-87]()

---

## 3.3 Storage and Artifacts
Persistence in the host and core tiers utilizes SQLite-backed storage adapters ensuring durability, crash recovery, and transactional append-only ledger semantics. The log facade (`SessionLogImpl.open`) validates ledger integrity chains prior to exposing replayed state [packages/core/src/log/session-log.ts:162-188]. 

Furthermore, delegated child sessions are managed via the child-control store (`KernelChildren.createWithKind`), which enforces generation depth limits, budget microcredits, and task input hashing [packages/core/src/child/factory.ts:43-128].

For detailed explanations of SQLite storage adapters, durability guarantees, the child-control store, private artifact stores, garbage collection, and replay fixtures, see [Storage and Artifacts](#3.3).

Sources: [packages/core/src/log/session-log.ts:162-188](), [packages/core/src/child/factory.ts:43-128](), [packages/core/test/fork.test.ts:62-86]()

---

## 3.4 Computer Use
The computer-use subsystem implements host-side driver runtimes, locked packages management, remote transport wiring, and workbench UI pane integration. Locked packages are verified against manifests, cryptographically signed, and atomically activated via secure store routines (e.g., `activateLockedPackage`) [packages/base/test/computer-use-locked-package.test.ts:155-176].

For detailed information on the host computer-use driver runtime, locked package verification, remote wiring, and UI panes, see [Computer Use](#3.4).

Sources: [packages/base/test/computer-use-locked-package.test.ts:155-176]()

---

## Architecture Diagrams

### Diagram 1: Host Session Assembly and Kernel Binding Flow
This diagram bridges the natural language concepts of host session creation to concrete code entities such as `HostSession`, `sessionKey()`, `checkPresetHardRequirements()`, `Kernel`, and `SessionLogImpl`.

```mermaid
graph TD
    Client["Client / CLI Request"] -->|"createSession(cwd, preset)"| HostSession["HostSession Implementation"]
    HostSession -->|"sessionKey(profile, actor, cwd)"| SessionHash["Workspace Scope Hash"]
    HostSession -->|"checkPresetHardRequirements()"| PresetCheck["Preset & Sandbox Validation"]
    PresetCheck -->|"Assembled Bundle"| KernelCreate["Kernel.create()"]
    KernelCreate -->|"SessionLogImpl.open()"| LedgerStorage["SQLite Storage Adapter"]
    LedgerStorage -->|"verifyLedger()"| ActiveSession["Active Session Instance"]

    subgraph "Code Entity Space"
      HostSession
      SessionHash
      PresetCheck
      KernelCreate
      LedgerStorage
      ActiveSession
    end
```
Sources: [packages/host/src/session.ts:56-118](), [packages/core/src/log/session-log.ts:162-188](), [packages/core/src/kernel.ts:79-132]()

### Diagram 2: Locked Package Activation and Verification Flow
This diagram maps natural language artifact provisioning to code objects like `activateLockedPackage()`, `LockedPackageManifest`, `MemoryReceiptPort`, and runtime target probing.

```mermaid
graph TD
    Source["Package Source Directory"] -->|"parseLockedPackageManifest()"| Manifest["LockedPackageManifest"]
    Manifest -->|"verifySignature()"| SignatureCheck["Cryptographic Verification"]
    SignatureCheck -->|"MemoryReceiptPort.prepare()"| ReceiptPrepare["Prepare Operation Receipt"]
    ReceiptPrepare -->|"activateLockedPackage()"| AtomicCommit["Atomic Store Selection & LKG"]
    AtomicCommit -->|"encodeRuntimeTargetArtifact()"| ProbeLauncher["Runtime Target Probe Worker"]

    subgraph "Code Entity Space"
      Manifest
      SignatureCheck
      ReceiptPrepare
      AtomicCommit
      ProbeLauncher
    end
```
Sources: [packages/base/test/computer-use-locked-package.test.ts:155-176](), [packages/daemon/test/runtime-target-probe.test.ts:16-39]()

---

# Page: Configuration and Credential Store

# Configuration and Credential Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/guide/security.md](docs/guide/security.md)
- [docs/guide/security.zh-CN.md](docs/guide/security.zh-CN.md)
- [packages/daemon/test/conversation-mcp.test.ts](packages/daemon/test/conversation-mcp.test.ts)
- [packages/host/src/adapters/credential-files.ts](packages/host/src/adapters/credential-files.ts)
- [packages/host/src/configuration-lock.ts](packages/host/src/configuration-lock.ts)
- [packages/host/src/configuration.ts](packages/host/src/configuration.ts)
- [packages/host/test/configuration-lock.test.ts](packages/host/test/configuration-lock.test.ts)
- [packages/host/test/configuration.test.ts](packages/host/test/configuration.test.ts)
- [packages/host/test/credential-store.test.ts](packages/host/test/credential-store.test.ts)
- [packages/web/src/locales/settings.ts](packages/web/src/locales/settings.ts)
- [packages/web/src/settings.ts](packages/web/src/settings.ts)
- [packages/web/test/approval-region.test.ts](packages/web/test/approval-region.test.ts)
- [packages/web/test/settings.test.ts](packages/web/test/settings.test.ts)
- [tools/ci/result.mjs](tools/ci/result.mjs)
- [tools/ci/routing.test.ts](tools/ci/routing.test.ts)
- [tools/ci/scope.mjs](tools/ci/scope.mjs)
- [vitest.shared.ts](vitest.shared.ts)

</details>



## Purpose and Scope

This page documents the configuration management and secure credential storage architecture within the Agnes Harness Host Layer (`@agnes/host`). It details the `ConfigurationService` implementation, the structure of stored configurations (`StoredConfiguration v2`), strict operating-system-level credential file permission enforcement (POSIX mode/owner and Windows ACLs), and concurrent write safety via configuration locking.

Sources: `packages/host/src/configuration.ts:1-162` [packages/host/src/configuration.ts:1-162](), `packages/host/src/adapters/credential-files.ts:1-68` [packages/host/src/adapters/credential-files.ts:1-68]()

---

## ConfigurationService and Error Model

The `ConfigurationService` interface defines the core runtime contract for managing provider accounts, verifying credentials, persisting snapshots, and generating profile input overlays for the runtime manifest [packages/host/src/configuration.ts:147-155]().

```ts
export interface ConfigurationService {
  oauth?(input: ConfigOAuthInput, owner: object, signal: AbortSignal): Promise<ConfigOAuthResult>
  get(): Promise<ConfigSnapshot>
  providers(): Promise<ConfigProvidersResult>
  test(input: ConfigTestInput): Promise<ConfigTestResult>
  save(input: ConfigSaveInput): Promise<ConfigSnapshot>
  account(input: ConfigAccountInput): Promise<ConfigSnapshot>
  profileInput(): Promise<Partial<RuntimeProfileManifest>>
}
```

When configuration operations fail, errors are categorized using a discrete set of `ConfigurationErrorCode` values [packages/host/src/configuration.ts:62-84](). These codes map to localized client messages and diagnostic states without leaking raw credentials or internal paths. The `ConfigurationError` class captures these codes alongside `ConfigurationErrorFacts` to isolate permission failures against specific credential store targets (`home`, `secrets`, `auth`, `locks`, `provider`, `file`) [packages/host/src/configuration.ts:85-145]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      ClientInput[""Client Settings Input""]
      ErrorUI[""Settings Error Presentation""]
    end
    subgraph "CodeEntitySpace"
      CS[""ConfigurationService (packages/host/src/configuration.ts)""]
      CE[""ConfigurationError (packages/host/src/configuration.ts)""]
      CT[""credentialTarget (packages/host/src/configuration.ts)""]
    end
    ClientInput --> CS
    CS -->|Throws| CE
    CE --> CT
    CT --> ErrorUI
```
*Figure 1: Configuration Service error handling and target classification.*

Sources: `packages/host/src/configuration.ts:62-155` [packages/host/src/configuration.ts:62-155]()

---

## StoredConfiguration v2 and Credential References

Public configurations and snapshot objects never store raw API keys or subscription tokens. Instead, sensitive authentication material is offloaded to private credential stores using secret references adhering to the `secret://<provider>/<name>` grammar parsed by `parseCredentialRef()` [packages/host/src/adapters/credential-files.ts:118-135]().

- **API Keys**: Stored under `AGH_HOME/secrets/<provider>/<name>` [packages/host/src/adapters/credential-files.ts:137-143]().
- **OAuth / Subscription Credential Payloads**: Stored as structured JSON files under `AGH_HOME/auth/<provider>/<name>.json` [packages/host/src/adapters/credential-files.ts:137-143]().

`resolveCredentialFile()` maps these references to absolute filesystem paths anchored securely within `AGH_HOME` [packages/host/src/adapters/credential-files.ts:137-143]().

Sources: `packages/host/src/adapters/credential-files.ts:118-143` [packages/host/src/adapters/credential-files.ts:118-143]()

---

## Credential File Permission Enforcement

To prevent unauthorized local processes from reading sensitive LLM credentials, Agnes enforces strict ownership and permission constraints on `AGH_HOME` and its subdirectories (`secrets`, `auth`, `locks`).

`credentialFileEnforcement()` inspects the current runtime platform via `PlatformBackend` [packages/host/src/adapters/credential-files.ts:51-68]():
1. **POSIX Platforms**: Verifies that directories have octal mode `0700`, files have `0600`, and that the file owner UID matches `process.getuid()` [packages/host/src/adapters/credential-files.ts:60-67]().
2. **Windows Platforms**: Utilizes native ACL helpers (`hasPrivateDaclSync`) via `@agnes/system-node` to ensure private Discretionary Access Control Lists are enforced [packages/host/src/adapters/credential-files.ts:51-59]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
      CFE[""credentialFileEnforcement (packages/host/src/adapters/credential-files.ts)""]
      CS[""CredentialStore (packages/host/src/adapters/credential-store.ts)""]
      CSE[""CredentialStoreError (packages/host/src/adapters/credential-files.ts)""]
      WP[""hasPrivateDaclSync (packages/system-node)""]
    end
    CFE -->|Win32| WP
    CFE -->|POSIX| CheckUID[""Verify UID & Mode 0700/0600""]
    CS --> CFE
    WP -->|Invalid ACL| CSE
    CheckUID -->|Mode Mismatch| CSE
```
*Figure 2: Credential file permission enforcement workflow.*

If permission validation fails, a `CredentialStoreError` with reason `'mode'`, `'owner'`, or `'symlink'` is thrown, preventing secret extraction or persistence [packages/host/src/adapters/credential-files.ts:70-89]().

Sources: `packages/host/src/adapters/credential-files.ts:34-89` [packages/host/src/adapters/credential-files.ts:34-89]()

---

## Configuration Locking

To prevent race conditions during concurrent configuration updates or multi-client edits across daemon workers and CLI tooling, persistence operations are gated by `withConfigurationLock()` [packages/host/src/configuration.ts:49]().

The locking mechanism acquires an exclusive filesystem lock under `AGH_HOME/locks` before reading or writing snapshot revisions, ensuring strict optimistic concurrency checks via `expectedRevision` counters [packages/host/src/configuration.test.ts:97]().

Sources: `packages/host/src/configuration.ts:49` [packages/host/src/configuration.ts:49](), `packages/host/test/configuration.test.ts:97` [packages/host/test/configuration.test.ts:97]()

---

# Page: Filesystem, Sandbox and Security Enforcement

# Filesystem, Sandbox and Security Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/workspace/runtime.ts](packages/core/src/workspace/runtime.ts)
- [packages/daemon/test/acp-roundtrip.test.ts](packages/daemon/test/acp-roundtrip.test.ts)
- [packages/daemon/test/attach.test.ts](packages/daemon/test/attach.test.ts)
- [packages/daemon/test/plugin-manage-requests.test.ts](packages/daemon/test/plugin-manage-requests.test.ts)
- [packages/daemon/test/surface-service-supervisor.e2e.test.ts](packages/daemon/test/surface-service-supervisor.e2e.test.ts)
- [packages/host/src/adapters/powershell.ts](packages/host/src/adapters/powershell.ts)
- [packages/host/src/assemble.ts](packages/host/src/assemble.ts)
- [packages/host/src/ext-host/activation-barrier.ts](packages/host/src/ext-host/activation-barrier.ts)
- [packages/host/test/adapters/detached-process.test.ts](packages/host/test/adapters/detached-process.test.ts)
- [packages/host/test/adapters/fs-io-contract.test.ts](packages/host/test/adapters/fs-io-contract.test.ts)
- [packages/host/test/ext-host/activation-barrier.test.ts](packages/host/test/ext-host/activation-barrier.test.ts)
- [packages/host/test/fs-enforcement.test.ts](packages/host/test/fs-enforcement.test.ts)
- [packages/host/test/sandbox-l0-integration.test.ts](packages/host/test/sandbox-l0-integration.test.ts)
- [packages/host/test/session-title.test.ts](packages/host/test/session-title.test.ts)
- [packages/host/test/subagent-open/workspace-sandbox.test.ts](packages/host/test/subagent-open/workspace-sandbox.test.ts)
- [packages/host/test/testkit.test.ts](packages/host/test/testkit.test.ts)
- [packages/system-node/native/private-dacl-policy.h](packages/system-node/native/private-dacl-policy.h)
- [packages/system-node/native/windows.cc](packages/system-node/native/windows.cc)
- [packages/system-node/src/index.ts](packages/system-node/src/index.ts)
- [packages/system-node/test/private-dacl-policy.test.ts](packages/system-node/test/private-dacl-policy.test.ts)
- [packages/web/test/conversation-region.test.ts](packages/web/test/conversation-region.test.ts)
- [packages/web/test/transcript-region.test.ts](packages/web/test/transcript-region.test.ts)
- [packages/web/test/web-dom-fixture.ts](packages/web/test/web-dom-fixture.ts)
- [tools/guards/secrets-allowlist.json](tools/guards/secrets-allowlist.json)

</details>



## Purpose and Scope

This page documents the filesystem abstraction layer, path fencing mechanics, sandbox isolation tiers (L0/L1), and OS-level security hardening (including Windows DACL and process spawning specifics) within the `agnes-harness` (@agnes/host and @agnes/system-node) codebase. The security architecture enforces a strict separation: the file system implementation that moves bytes decides whether a path is allowed, shielding the core kernel from platform-specific path traversal vulnerabilities.

Sources: `[packages/host/test/fs-enforcement.test.ts:24-33]()`, `[packages/host/test/sandbox-l0-integration.test.ts:59-64]()`

---

## 1. Filesystem Adapters and the `FsIo` Contract

The harness abstracts raw byte and directory operations behind the `FsIo` interface. Implementations include local disk operations, an in-memory virtual tree for tests, and a remote transport-backed filesystem adapter.

*   **`localFsIo`**: Executes operations directly against the host OS filesystem using Node.js `node:fs` primitives [packages/host/test/adapters/fs-io-contract.test.ts:39-40]().
*   **`memoryFsIo`**: Provides an in-memory virtual filesystem tree used for isolated unit testing and POSIX-only path sandboxing [packages/host/test/adapters/fs-io-contract.test.ts:58-63]().
*   **`createRemoteFsIo`**: Wraps a remote IPC transport to delegate filesystem operations across process or machine boundaries [packages/host/test/adapters/fs-io-contract.test.ts:81-81]().

Filesystem operations support windowed reads (line-based slicing with 1-based indexing and clamping) while preserving leading UTF-8 Byte Order Marks (BOM) [packages/host/test/adapters/fs-io-contract.test.ts:127-147](). Parent directories are automatically created when writing files to non-existent nested paths [packages/host/test/adapters/fs-io-contract.test.ts:149-154]().

```mermaid
graph TD
    subgraph "Core Execution"
      A["createFs()"] --> B["FsOps Interface"]
    end
    subgraph "Filesystem IO Adapters"
      B --> C["localFsIo\npackages/host/src/adapters/fs-io-local.ts"]
      B --> D["memoryFsIo\npackages/host/testkit/fs-io-memory.ts"]
      B --> E["createRemoteFsIo\npackages/host/src/adapters/fs-io-remote.ts"]
    end
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Filesystem IO adapter architecture linking core filesystem operations to backing stores.*

Sources: `[packages/host/test/adapters/fs-io-contract.test.ts:34-110]()`, `[packages/host/test/adapters/fs-io-contract.test.ts:127-154]()`

---

## 2. Path Fencing and Deny Lists

To prevent agents from reading or modifying critical repository metadata or credential stores, `createFs` [packages/host/test/fs-enforcement.test.ts:95-98]() applies strict path policies via `testFsPolicy` [packages/host/test/fs-enforcement.test.ts:96-96]().

### Deny Lists
*   **Workspace Deny List (`WORKSPACE_DENY`)**: Restricts access to sensitive version control directories and legacy/current secret paths [packages/host/test/fs-enforcement.test.ts:76-76]():
    ```ts
    const WORKSPACE_DENY = ['.git', '.agh/secrets', '.agnes/secrets']
    ```
*   **Data Directory Deny List (`DATA_DENY`)**: Restricts access to internal database logs, audit trails, and credential tables [packages/host/test/fs-enforcement.test.ts:77-77]():
    ```ts
    const DATA_DENY = ['secrets', 'tables', 'audit', 'sessions.db']
    ```

The enforcement layer resolves symbolic links, handles case folding (depending on platform configurations), and maintains floor integrity across workspaces and state directories [packages/host/test/fs-enforcement.test.ts:50-61]().

```mermaid
graph TD
    subgraph "Path Request"
      Req["User/Tool Path Request"] --> Fencer["testFsPolicy()\npackages/core/testkit/fenced-fs.ts"]
    end
    subgraph "Policy Enforcement"
      Fencer --> Check{"Matches Deny List?"}
      Check -->|Yes| Deny["Throw EACCES / ENOENT"]
      Check -->|No| Sym{"Resolves outside root?"}
      Sym -->|Yes| Deny
      Sym -->|No| Allow["Dispatch to FsIo adapter"]
    end
    style Req fill:none,stroke:#000,stroke-width:1px
    style Fencer fill:none,stroke:#000,stroke-width:1px
    style Check fill:none,stroke:#000,stroke-width:1px
    style Deny fill:none,stroke:#000,stroke-width:1px
    style Sym fill:none,stroke:#000,stroke-width:1px
    style Allow fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data flow for path validation and fencing.*

Sources: `[packages/host/test/fs-enforcement.test.ts:76-118]()`, `[packages/host/test/adapters/fs-io-contract.test.ts:124-126]()`

---

## 3. Sandbox Levels: L0 and L1 Integration

Sandbox enforcement ensures that tool execution and subagent sessions operate within designated boundaries. 
*   **L0 Sandbox Policy**: Compiled by `@agnes/base`'s sandbox seam (`sandboxWorkspaceProbe`) and bound by host assembly logic (`assembleWithSandbox`), L0 enforces strict root confinement on real host volumes [packages/host/test/sandbox-l0-integration.test.ts:20-22, 136-140]().
*   **Process Creation Gates**: Spawning processes or executing shell commands goes through strict no-backend gates and hook deployment verification (e.g. checking config digests and workspace roots) [packages/host/test/sandbox-l0-integration.test.ts:59-64, 147-184]().

Sources: `[packages/host/test/sandbox-l0-integration.test.ts:20-64]`, `[packages/host/test/sandbox-l0-integration.test.ts:147-184]()`

---

## 4. Windows Security: DACL, Private Descriptors, and PowerShell

On Windows platforms, the `@agnes/system-node` native addon implements security descriptor definition language (SDDL) and Discretionary Access Control List (DACL) enforcement to protect private directories and files [packages/system-node/native/windows.cc:96-110]().

### Private Security Descriptors
Files and directories created for sensitive states use explicit DACLs restricting access strictly to Local System (`SY`) and the current user SID [packages/system-node/native/windows.cc:104-104]():
```cpp
const std::wstring sddl = L"D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;" + std::wstring(rawSid) + L")";
```
The native layer validates object owners (accepting Current User or Administrators default owners) and rejects foreign access entries or unsupported ACE kinds via `privateOwnerTrusted` and `privateAceTrusted` routines [packages/system-node/native/windows.cc:18](), ensuring that unprivileged processes cannot inspect agent scratchpads or credentials.

Sources: `[packages/system-node/native/windows.cc:96-110]()`, `[packages/system-node/test/private-dacl-policy.test.ts:23-46]()`

---

# Page: Storage and Artifacts

# Storage and Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/fixtures/replay/0002-shell-then-answer.jsonl](packages/base/fixtures/replay/0002-shell-then-answer.jsonl)
- [packages/host/src/adapters/sqlite-durability.ts](packages/host/src/adapters/sqlite-durability.ts)
- [packages/host/src/adapters/storage-sqlite.ts](packages/host/src/adapters/storage-sqlite.ts)
- [packages/host/src/computer-use-artifact-gc.ts](packages/host/src/computer-use-artifact-gc.ts)
- [packages/host/src/private-artifact-store.ts](packages/host/src/private-artifact-store.ts)
- [packages/host/test/adapters/child-control-sqlite.test.ts](packages/host/test/adapters/child-control-sqlite.test.ts)
- [packages/host/test/adapters/sqlite-durability-native.test.ts](packages/host/test/adapters/sqlite-durability-native.test.ts)
- [packages/host/test/adapters/sqlite-durability.test.ts](packages/host/test/adapters/sqlite-durability.test.ts)
- [packages/host/test/adapters/storage-sqlite.test.ts](packages/host/test/adapters/storage-sqlite.test.ts)
- [packages/host/test/artifact-ref-index.test.ts](packages/host/test/artifact-ref-index.test.ts)
- [packages/host/test/computer-use-artifact-gc.test.ts](packages/host/test/computer-use-artifact-gc.test.ts)
- [packages/host/test/private-artifact-store.test.ts](packages/host/test/private-artifact-store.test.ts)
- [packages/host/test/replay.test.ts](packages/host/test/replay.test.ts)

</details>



## Purpose and Scope

This page documents the persistence, storage adapters, durability guarantees, child-control subsystems, private artifact store, garbage collection (GC), and replay verification harness within the `@agnes/host` package. Agnes Harness (AGH) utilizes Node.js native SQLite (`node:sqlite`) for append-only event ledgers, metadata stores, and cross-process coordination, coupled with a secure content-addressed storage (CAS) layout for private binaries and screenshots.

---

## 1. SQLite Storage Adapters and Durability

The host persistence layer is anchored by `SqliteStorage`, implemented in `packages/host/src/adapters/storage-sqlite.ts`. It provides an event-sourced session ledger, isolated per-package table stores, and crash recovery primitives.

### Core Architecture and Implementation

*   **`createSqliteStorage`**: Instantiates a SQLite database connection using `DatabaseSync` configured in Write-Ahead Logging (`WAL`) mode [packages/host/test/adapters/storage-sqlite.ts:21-26] [packages/host/test/adapters/storage-sqlite.ts:47].
*   **Table Isolation & Guards**: Package tables are opened via `tables(owner: string)`, backed by strict SQL guards (`packages/host/src/adapters/sql-guard.ts`) and connection-level authorizers to prevent unauthorized table traversal or `ATTACH` injection [packages/host/src/adapters/storage-sqlite.ts:72-81].
*   **WTF-8 String Encoding**: To safely round-trip JSON data containing unpaired surrogates (which standard UTF-8 replaces with replacement characters like `U+FFFD`), custom WTF-8 helper functions `keyBytes()` and `keyText()` encode arbitrary strings into `Uint8Array` database buffers [packages/host/src/adapters/storage-sqlite.ts:151-169].

```mermaid
graph TD
  A["ClientCode"] -->|"Calls open() / commit()"| B["SqliteStorage"]
  B -->|"Executes via DatabaseSync"| C["sessions.db (WAL Mode)"]
  B -->|"Isolates tables via tables(owner)"| D["TableStore / TableHandle"]
  D -->|"Checked via sql-guard.ts"| E["Authorizer & SQL Filter"]

  subsources["Sources: packages/host/src/adapters/storage-sqlite.ts:33-86"]
```
*Sources: `packages/host/src/adapters/storage-sqlite.ts:33-86`*

### Durability and Checkpoint Tuning

SQLite durability is optimized via `syncCheckpointsToMedium` in `packages/host/src/adapters/sqlite-durability.ts`. 

*   On **macOS (`darwin`)**, `checkpoint_fullfsync = ON` is enforced on read-write connections to ensure WAL checkpoints push writes past drive hardware caches using `F_FULLFSYNC` [packages/host/src/adapters/sqlite-durability.ts:11-16].
*   Commits themselves maintain `synchronous = NORMAL` performance defaults, balancing speed with power-loss crash safety [packages/host/test/adapters/sqlite-durability.ts:80-81].

```mermaid
graph TD
  A["syncCheckpointsToMedium"] -->|Platform Check| B{"os === 'darwin'?"}
  B -->|Yes| C["db.exec('PRAGMA checkpoint_fullfsync = ON')"]
  B -->|No| D["No-op (Standard fsync)"]

  subsources["Sources: packages/host/src/adapters/sqlite-durability.ts:11-16"]
```
*Sources: `packages/host/src/adapters/sqlite-durability.ts:11-16`*

---

## 2. Child-Control Store

The child-control store tracks hierarchical subagent execution states, writer generation leases, and workspace relationships directly inside the SQLite storage engine.

*   **Core Tables**: The schema migrations in `DDL` instantiate dedicated tracking relations including `child_tasks`, `child_ordinals`, `child_workspaces`, `child_writer_gens`, and `child_control_meta` [packages/host/test/adapters/storage-sqlite.ts:33-46].
*   **Crash Reclaim**: The `CrashReclaimStore` interface exposes a narrow API (`listExpired()` and `claimForReclaim()`) allowing the daemon supervisor to inspect and release expired worker leases safely within a single transaction boundary [packages/host/src/adapters/storage-sqlite.ts:43-68].

```mermaid
graph TD
  A["DaemonSupervisor"] -->|"Calls listExpired()"| B["CrashReclaimStore"]
  B -->|"Executes transactional claim"| C["writer_claims table"]
  C -->|Expired Lease| D["claimForReclaim()"]
  D -->|"Releases Lane & Clears State"| E["Active Session Queue"]

  subsources["Sources: packages/host/src/adapters/storage-sqlite.ts:43-86"]
```
*Sources: `packages/host/src/adapters/storage-sqlite.ts:43-86`*

---

## 3. Private Artifact Store and Garbage Collection (GC)

Private artifacts (such as Computer Use screenshots and binary resources) are stored securely under `<dataDir>/artifacts` using content-addressed sha256 hashing.

### Private Storage & Directory Security

*   **`createPrivateArtifactStore`**: Manages CAS writes, enforcing strict file permissions (`0o700` directories, `0o600` files on POSIX, and private DACLs via `windowsEnsurePrivateDirectorySync()` on Windows) [packages/host/src/private-artifact-store.ts:115-130] [packages/host/src/private-artifact-store.ts:181-190].
*   **Cross-Process Mutation Locking**: `withComputerUseArtifactMutation()` coordinates CAS writes and GC collections across concurrent processes using an OS-backed SQLite lock (`computer-use-artifact-mutation-lock.db`) with exponential backoff handling (`beginImmediateWithBackoff()`) [packages/host/src/private-artifact-store.ts:48-83] [packages/host/src/private-artifact-store.ts:133-150].

```mermaid
graph TD
  A["ComputerUseRuntime"] -->|"withComputerUseArtifactMutation()"| B["MUTATION_LOCK (sessions.db)"]
  B -->|"Acquires BEGIN IMMEDIATE"| C["PrivateCASStore"]
  C -->|"Validates DACLs / Permissions"| D["Write CAS Artifact (.tmp -> rename)"]
  D -->|"Commits Transaction"| E["Release Lock"]

  subsources["Sources: packages/host/src/private-artifact-store.ts:48-165"]
```
*Sources: `packages/host/src/private-artifact-store.ts:48-165`*

### Reference Index and Artifact GC

The artifact GC subsystem relies on an incremental ledger reference index (`packages/host/src/artifact-ref-index.ts`) and retention protection rules (`packages/host/src/artifact-retention-protection.ts`) to sweep orphaned or expired files.

*   **`createComputerUseArtifactGcRuntime`**: Orchestrates background GC passes, evaluating retention budgets (`globalMaxBytes`, `ttlMs`, `maxRecentPerSession`), scanning candidates (`scanComputerUseArtifactCandidates`), and physically purging expired items via platform-native deletion primitives (`deletePrivateArtifactSync`) [packages/host/src/computer-use-artifact-gc.ts:67-164].

---

## 4. Replay Fixtures and Corpus

Host durability and storage correctness are verified through a deterministic replay fixture corpus (`packages/host/test/replay.test.ts`).

*   **Replay Corpus**: Combines fixture definitions from `@agnes/base` (`packages/base/fixtures/replay/`) and host-specific recovery scenarios to test end-to-end event sourcing, tool execution, sandboxing, and session resumption after simulated host crashes [packages/host/test/replay.test.ts:39-49].
*   **Capabilities Matrix (`CAPABILITIES`)**: Fixtures explicitly claim discrete feature capabilities (e.g., `'recovery/resume-after-kill'`, `'seam/fs-policy'`, `'scheduler/tool-calls'`), ensuring that multi-subsystem integrations do not regress [packages/host/test/replay.test.ts:56-115].

```mermaid
graph TD
  A["replay.test.ts"] -->|"Loads Corpus Fixtures"| B["@agnes/base/fixtures/replay/"]
  A -->|"Executes TestHost"| C["SqliteStorage (sessions.db)"]
  C -->|"Simulates Process Kill"| D["recovery/resume-after-kill"]
  D -->|"Verifies Ledger State & Replay"| E["Test Assertion Pass"]

  subsources["Sources: packages/host/test/replay.test.ts:39-115"]
```
*Sources: `packages/host/test/replay.test.ts:39-115`*

---

# Page: Computer Use

# Computer Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/host/test/adapters/remote-wiring.test.ts](packages/host/test/adapters/remote-wiring.test.ts)
- [packages/host/test/computer-use/fake-session-runtime.test.ts](packages/host/test/computer-use/fake-session-runtime.test.ts)
- [packages/host/test/computer-use/fixtures/fake-driver-child.mjs](packages/host/test/computer-use/fixtures/fake-driver-child.mjs)
- [packages/host/test/computer-use/locked-package-mutation-runtime.test.ts](packages/host/test/computer-use/locked-package-mutation-runtime.test.ts)
- [packages/web-ui/src/settings-computer-use.tsx](packages/web-ui/src/settings-computer-use.tsx)
- [packages/web/src/computer-use-pane.tsx](packages/web/src/computer-use-pane.tsx)
- [packages/web/src/computer-use-state.ts](packages/web/src/computer-use-state.ts)
- [packages/web/src/computer-use.ts](packages/web/src/computer-use.ts)
- [packages/web/test/computer-use-locale.test.ts](packages/web/test/computer-use-locale.test.ts)
- [packages/web/test/computer-use-pane.test.ts](packages/web/test/computer-use-pane.test.ts)
- [packages/web/test/computer-use-state.test.ts](packages/web/test/computer-use-state.test.ts)

</details>



The Computer Use subsystem provides the host-level driver runtime, secure package mutation pipelines, remote sandbox transport wiring, and the browser UI pane for desktop automation capabilities. It manages external driver processes via JSON-RPC over stdio, enforces locked package verification and receipt commits, and connects the web workbench settings interface to host-side computer-use operations.

Sources: `packages/host/test/computer-use/fake-session-runtime.test.ts:1-197`(), `packages/web/src/computer-use.ts:1-167`()

---

## 1. Host Driver Runtime and Process Tree Management

The driver runtime manages external computer-use tool servers communicating over standard I/O using JSON-RPC. The host uses process group ownership and descendant tracking classes to safely spawn, observe, and terminate child processes and their descendants.

- `createFakeComputerUseSessionRuntime`: Initializes the session runtime with command execution parameters, timeouts, and signal handling (`packages/host/test/computer-use/fake-session-runtime.test.ts:37-43`()).
- `PosixRootGroupOwner`: Manages POSIX process group signals based on matched root identity (`packages/host/test/computer-use/fake-session-runtime.test.ts:136-159`()).
- `PosixDescendantTracker`: Discovers process tables and tracks descendant PIDs for coordinated cleanup (`packages/host/test/computer-use/fake-session-runtime.test.ts:163-194`()).

### Diagram: Driver Runtime Flow (Code Entity Space)

```mermaid
graph TD
    A["createFakeComputerUseSessionRuntime"] -->|spawns| B["FakeComputerUseDriverConnection"]
    B -->|transmits JSON-RPC| C["fake-driver-child.mjs"]
    C -->|responds via stdout| B
    D["PosixRootGroupOwner"] -->|signals group| E["ProcessGroup"]
    F["PosixDescendantTracker"] -->|inspects processTable| G["ChildProcesses"]
```
Sources: `packages/host/test/computer-use/fake-session-runtime.test.ts:1-197`(), `packages/host/test/computer-use/fixtures/fake-driver-child.mjs:1-195`()

---

## 2. Locked Packages and Mutation Runtime

The locked package mutation runtime handles secure installation, updates, and rollbacks of signed driver packages. It uses SQLite storage adapters and operation receipt ports to enforce atomic transitions and maintain state integrity across sessions.

- `createHostLockedPackageMutationRuntime`: Coordinates locked package mutation checks, environment validation, and activation blockers (`packages/host/test/computer-use/locked-package-mutation-runtime.test.ts:61-81`()).
- `createSqliteLockedPackageOperationReceiptPort`: Manages operation receipts, preparation, commits, and store binding validation (`packages/host/test/computer-use/locked-package-mutation-runtime.test.ts:132-164`()).

### Diagram: Locked Package Pipeline (Code Entity Space)

```mermaid
graph TD
    A["HostLockedPackageMutationEngine"] -->|activate| B["createHostLockedPackageMutationRuntime"]
    B -->|verifies signature| C["SqliteStorage"]
    B -->|records receipt| D["createSqliteLockedPackageOperationReceiptPort"]
    D -->|persists state| C
```
Sources: `packages/host/test/computer-use/locked-package-mutation-runtime.test.ts:1-170`()

---

## 3. Remote Wiring and Sandbox Transports

The host adapter layer configures workspace boundaries, sandboxing seams, and remote loopback transports.

- `openAdapters`: Sets up storage, workspace roots, and remote transports based on profile definitions (`packages/host/test/adapters/remote-wiring.test.ts:129-148`()).
- `createLoopbackTransport`: Builds local-dev loopback remote transports for testing and remote execution simulation (`packages/host/test/adapters/remote-wiring.test.ts:32-44`()).
- `remoteSandboxSeam`: Defines remote sandbox module loading and transport wiring (`packages/host/test/adapters/remote-wiring.test.ts:4-4`()).

Sources: `packages/host/test/adapters/remote-wiring.test.ts:1-164`()

---

## 4. Web Workbench UI Pane and State Control

The browser client presents computer-use status, diagnostic controls, and system permission workflows through a dedicated settings pane and reactive state model.

- `createComputerUseStatusController`: Manages DOM event listeners for buttons like refresh, permission grants, diagnostics, and driver operations (`packages/web/src/computer-use.ts:28-94`()).
- `createComputerUseState`: Implements DOM-free state management, operation polling, and immutable snapshot publishing (`packages/web/src/computer-use-state.ts:79-144`()).
- `SettingsComputerUse`: React UI component rendering the computer use settings cards and action triggers (`packages/web-ui/src/settings-computer-use.tsx:32-169`()).
- `computerUseCatalog`: Localized string registry supporting English and Simplified Chinese (`packages/web/test/computer-use-locale.test.ts:1-15`()).

Sources: `packages/web/src/computer-use.ts:1-167`(), `packages/web/src/computer-use-state.ts:1-178`(), `packages/web-ui/src/settings-computer-use.tsx:1-170`()

---

# Page: Daemon and App Server

# Daemon and App Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/local/methods/acp.ts](packages/daemon/src/local/methods/acp.ts)
- [packages/daemon/src/local/methods/agnes.ts](packages/daemon/src/local/methods/agnes.ts)
- [packages/daemon/test/session-extras.test.ts](packages/daemon/test/session-extras.test.ts)
- [packages/daemon/test/unified-app-server.e2e.test.ts](packages/daemon/test/unified-app-server.e2e.test.ts)
- [packages/host/src/host.ts](packages/host/src/host.ts)

</details>



The Daemon and App Server component provides the unified runtime infrastructure for Agnes Harness (AGH). It coordinates client connections via JSON-RPC protocols (`agnes/acp`), manages process supervision, schedules session workers, hosts web serving endpoints, and maintains durable state synchronization across local and remote boundaries. 

For implementation details, refer to the child pages covering [RPC Methods and Session Projection](#4.1), [Supervisor, Worker Pool and Registry](#4.2), [Worker Runtime](#4.3), and [Storage, Persistence and IPC Robustness](#4.4).

```mermaid
graph TD
    Client["ClientSDK"] -->|WebSocket/IPC| Endpoint["LocalEndpoint\npackages/daemon/src/local/endpoint.ts"]
    Endpoint -->|JSON-RPC| AgnesMethods["AgnesMethods\npackages/daemon/src/local/methods/agnes.ts"]
    Endpoint -->|ACP Stream| Feed["Feed\npackages/daemon/src/local/methods/acp.ts"]
    Endpoint -->|Process Supervision| Supervisor["startProductionSupervisor\npackages/daemon/src/supervisor/supervisor.ts"]
    Supervisor -->|Spawns Worker| Worker["WorkerRuntime\npackages/daemon/src/worker/main.ts"]
    Supervisor -->|Manages State| Registry["SessionRegistry\npackages/daemon/src/local/sessions.ts"]
    
    subgraph "Host Boundary"
    Supervisor --> Host["Host\npackages/host/src/host.ts"]
    end
```
Sources: `packages/daemon/src/supervisor/supervisor.ts`, `packages/daemon/src/local/endpoint.ts`, `packages/daemon/src/local/methods/agnes.ts`, `packages/daemon/src/local/methods/acp.ts`, `packages/host/src/host.ts`

---

## 4.1 RPC Methods and Session Projection

The daemon implements a dual-protocol RPC routing layer supporting standard ACP and custom `_agnes/v1` extensions [packages/daemon/test/session-extras.test.ts:114-116](). It manages session prompters, validates prompt attachments [packages/daemon/test/session-extras.test.ts:74-88](), tracks cost ledgers [packages/daemon/test/session-extras.test.ts:169-173](), and projects UI timelines (`session.projectUI`) for browser and CLI clients.

For comprehensive details on method dispatch, stream management, and UI projection schemas, see [RPC Methods and Session Projection](#4.1).

Sources: `packages/daemon/src/local/methods/agnes.ts`, `packages/daemon/src/local/methods/acp.ts`, `packages/daemon/test/session-extras.test.ts`

---

## 4.2 Supervisor, Worker Pool and Registry

Process supervision is anchored by the production supervisor [packages/daemon/test/unified-app-server.e2e.test.ts:132-143](), which orchestrates single-resident worker lifecycles [packages/daemon/test/unified-app-server.e2e.test.ts:44-48](). The supervisor coordinates worker links, tracks session registries (`SessionRegistry`), monitors skill updates, and handles remote session bindings.

For details on failure recovery, process spawning, and registry synchronization, see [Supervisor, Worker Pool and Registry](#4.2).

Sources: `packages/daemon/test/unified-app-server.e2e.test.ts`, `packages/daemon/src/supervisor/supervisor.ts`, `packages/daemon/src/local/sessions.ts`

---

## 4.3 Worker Runtime

The worker runtime executes agent sessions, handles resource reloads, manages Model Context Protocol (MCP) server rows, and renders tool execution details. Workers communicate with the daemon over isolated IPC links while executing tools inside sandboxed environments.

For information on worker commands, runtime reloads, and tool detail pagination (`readToolDetailPage`), see [Worker Runtime](#4.3).

Sources: `packages/daemon/src/local/methods/agnes.ts`, `packages/worker-runtime`

---

## 4.4 Storage, Persistence and IPC Robustness

Production storage layers ensure durability for session state, artifact registries, and ownership credentials. The daemon enforces strict IPC transport validation, truncated scan bounds, process ownership locks, and session preference settings.

For details on storage backends, persistence guarantees, and ownership enforcement, see [Storage, Persistence and IPC Robustness](#4.4).

Sources: `packages/daemon/src/storage/session-ownership.js`, `packages/daemon/src/storage/workspaces.js`

---

## Daemon Execution and Coordination Flow

```mermaid
graph TD
    Incoming["IncomingRequest"] -->|IPC_or_WS| Router["LocalEndpoint\npackages/daemon/src/local/endpoint.ts"]
    Router -->|Queue Admission| Queue["CommandQueue\npackages/daemon/src/local/command-queue.ts"]
    Queue -->|Executes| MethodHandler["AgnesContext\npackages/daemon/src/local/methods/agnes.ts"]
    MethodHandler -->|Delegates Session| HostSession["HostSession\npackages/host/src/host.ts"]
    HostSession -->|Invokes Kernel| CoreKernel["Kernel\npackages/core"]
    CoreKernel -->|Returns Events| Feed["Feed\npackages/daemon/src/local/methods/acp.ts"]
    Feed -->|Projects UI| ClientUI["UIProjection\npackages/protocol"]
```
Sources: `packages/daemon/src/local/endpoint.ts`, `packages/daemon/src/local/command-queue.ts`, `packages/daemon/src/local/methods/agnes.ts`, `packages/host/src/host.ts`

---

# Page: RPC Methods and Session Projection

# RPC Methods and Session Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/web.md](docs/guide/web.md)
- [docs/guide/web.zh-CN.md](docs/guide/web.zh-CN.md)
- [packages/core/fixtures/op-state-golden/approval-parked.jsonl](packages/core/fixtures/op-state-golden/approval-parked.jsonl)
- [packages/core/fixtures/op-state-golden/approval-sync.jsonl](packages/core/fixtures/op-state-golden/approval-sync.jsonl)
- [packages/core/src/project/ui.ts](packages/core/src/project/ui.ts)
- [packages/core/src/step/gate.ts](packages/core/src/step/gate.ts)
- [packages/core/src/step/summarize-call.ts](packages/core/src/step/summarize-call.ts)
- [packages/core/test/project-ui.test.ts](packages/core/test/project-ui.test.ts)
- [packages/core/test/summarize-call.test.ts](packages/core/test/summarize-call.test.ts)
- [packages/daemon/src/local/methods/acp.ts](packages/daemon/src/local/methods/acp.ts)
- [packages/daemon/src/local/methods/agnes.ts](packages/daemon/src/local/methods/agnes.ts)
- [packages/daemon/src/local/project.ts](packages/daemon/src/local/project.ts)
- [packages/daemon/src/local/prompter.ts](packages/daemon/src/local/prompter.ts)
- [packages/daemon/src/supervisor/remote-session.ts](packages/daemon/src/supervisor/remote-session.ts)
- [packages/daemon/test/prompter.test.ts](packages/daemon/test/prompter.test.ts)
- [packages/daemon/test/session-extras.test.ts](packages/daemon/test/session-extras.test.ts)
- [packages/daemon/test/worker-commands.test.ts](packages/daemon/test/worker-commands.test.ts)
- [packages/host/src/host.ts](packages/host/src/host.ts)
- [packages/protocol/gen/ts/agnes-v1.ts](packages/protocol/gen/ts/agnes-v1.ts)
- [packages/protocol/schema/agnes-v1.json](packages/protocol/schema/agnes-v1.json)

</details>



## Purpose and Scope

This section covers the implementation of JSON-RPC methods within Agnes Harness (AGH), focusing on the Agent Client Protocol (ACP) surface, custom Agnes extension methods (`_agnes/v1/*`), the `PrompterRouter` permission system, session and UI projection engines, and ancillary session features such as token budget ledgers and automated background title generation.

---

## 1. ACP and Agnes JSON-RPC Namespace

The Agnes daemon exposes a unified JSON-RPC endpoint supporting two distinct protocol families over WebSockets and direct local transports:
1. **ACP (Agent Client Protocol) Methods**: Standard session operations such as `session/new`, `session/prompt`, `session/load`, `session/attach`, and `session/cancel`.
2. **Agnes Extension Methods (`_agnes/v1/*`)**: Custom namespace extensions providing rich UI timeline projections, budget analysis, tool detail page reads, and advanced steering/queue management (`_agnes/v1/session.projectUI`, `_agnes/v1/session.budget`, `_agnes/v1/session.removeQueued`).

```mermaid
graph TD
  Client["Web/CLI Client"] -->|WebSocket / JSON-RPC| Ep["LocalEndpoint\npackages/daemon/src/local/endpoint.ts"]
  Ep -->|Standard ACP| Acp["ACP Handlers\npackages/daemon/src/local/methods/acp.ts"]
  Ep -->|Agnes Extensions| Agnes["Agnes Methods\npackages/daemon/src/local/methods/agnes.ts"]
  Acp --> Core["Kernel SessionImpl\npackages/core/src/step/session.ts"]
  Agnes --> Core
```
*Sources: [packages/daemon/src/local/methods/acp.ts:41-75](), [packages/daemon/src/local/methods/agnes.ts:74-110]()*

---

## 2. Prompter Subsystem and Permission Routing

When a core session encounters a sensitive tool call requiring human authorization, it dispatches an approval request to the host's `Prompter` interface. The daemon implements this via `PrompterRouter` (`packages/daemon/src/local/prompter.ts`) [packages/daemon/src/local/prompter.ts:42-119](), which inspects active client connections to locate an eligible subscriber with the `permission` capability enabled.

```mermaid
graph TD
  Req["Approval Request\nPrompter.ask()"] --> Router["PrompterRouter\npackages/daemon/src/local/prompter.ts"]
  Router --> CheckLocal{Local Prompter?}
  CheckLocal -->|Yes| LocalHandler["local.ask()"]
  CheckLocal -->|No| FindConn["Scan Connections\nwith connection.capabilities.permission"]
  FindConn --> Target["Target Endpoint\nsession/request_permission"]
  Target --> User["User Decision\nallow_once / allow_always / reject_once"]
  User --> Map["fromAcpOptionKind()\npackages/protocol"]
  Map --> Verdict["Approval Verdict\nallowed-once / rejected"]
```
*Sources: [packages/daemon/test/prompter.test.ts:36-67](), [packages/daemon/src/local/prompter.ts:42-120]*

`PrompterRouter` translates core tool call specifications into ACP permission requests (`session/request_permission`), mapping standard tool names (such as `read`, `write`, `shell`) to specific ACP prompter kinds (`read`, `edit`, `execute`, `fetch`, `other`) [packages/daemon/test/prompter.test.ts:68-80]().

---

## 3. Session and UI Projection

Clients render conversation history through streaming timeline projections. The core projection engine (`packages/core/src/project/ui.ts` and `packages/daemon/src/local/methods/agnes.ts`) constructs an aggregated `UITimeline` comprising nodes, turns, active operation states, and usage statistics [packages/core/test/project-ui.test.ts:40-74]().

### Projection Methods and Optimizations
- **`projectUI`**: Computes or reconstructs the full session timeline up to an optional sequence cut.
- **`projectUIOpening`**: Opens a bounded live tail without cloning storage, paging backward using stable historical cuts (`packages/core/test/project-ui.test.ts:110-162]`).
- **Baselines and LRU Caching**: Connections maintain bounded LRU maps of baseline projections (`uiProjectionBaselines`) to ensure diff stability and avoid redundant scans over long event ledgers [packages/daemon/src/local/methods/agnes.ts:144-175]().

```mermaid
graph TD
  ClientReq["_agnes/v1/session.projectUI"] --> DaemonHandler["agnes.ts Handle"]
  DaemonHandler --> CheckBaseline{Cached Baseline?}
  CheckBaseline -->|Yes| FastDiff["diffUITimeline()\npackages/daemon/src/local/methods/agnes.ts"]
  CheckBaseline -->|No| FullScan["Session Scan & Reduce\npackages/core/src/project/ui.ts"]
  FullScan --> StoreBaseline["Remember Baseline\nmax 32 per connection"]
  FastDiff --> ReturnTimeline["Return UITimeline"]
  StoreBaseline --> ReturnTimeline
```
*Sources: [packages/daemon/src/local/methods/agnes.ts:144-175](), [packages/core/test/project-ui.test.ts:40-74]*

---

## 4. Session Extras, Budgets, and Titles

Sessions manage auxiliary state outside the primary conversational ledger:
- **Budget Ledger**: The `_agnes/v1/session.budget` endpoint provides access to token usage ledgers and cost registers [packages/daemon/test/session-extras.test.ts:145-182](). If no prompt has occurred, the budget state is returned as `null` rather than a zero-initialized falsy object, adhering to the preflight state contract [packages/daemon/test/session-extras.test.ts:160-173]().
- **Title Generation**: Background workers asynchronously process the opening messages of a session via `startSessionTitle` (`packages/host/src/session-title.ts`) to assign contextual titles without blocking the primary agent loop.

*Sources: [packages/host/src/host.ts:35](), [packages/daemon/test/session-extras.test.ts:145-182]*

---

# Page: Supervisor, Worker Pool and Registry

# Supervisor, Worker Pool and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/supervisor/registry.ts](packages/daemon/src/supervisor/registry.ts)
- [packages/daemon/src/supervisor/skill-watcher.ts](packages/daemon/src/supervisor/skill-watcher.ts)
- [packages/daemon/test/fake-worker-entry.ts](packages/daemon/test/fake-worker-entry.ts)
- [packages/daemon/test/registry.test.ts](packages/daemon/test/registry.test.ts)
- [packages/daemon/test/resource-snapshot-notify.test.ts](packages/daemon/test/resource-snapshot-notify.test.ts)
- [packages/daemon/test/skill-watcher.test.ts](packages/daemon/test/skill-watcher.test.ts)
- [packages/daemon/test/supervisor.e2e.test.ts](packages/daemon/test/supervisor.e2e.test.ts)
- [packages/daemon/test/worker-pool.e2e.test.ts](packages/daemon/test/worker-pool.e2e.test.ts)

</details>



## Purpose and Scope
This page details the implementation of the Agnes Harness (AGH) daemon supervision tier (`packages/daemon/src/supervisor/`). This subsystem is responsible for spawning, monitoring, and communicating with isolated worker processes, managing session lifecourses via `WorkerRegistry`, coordinating artifact projection, watching skill directories for live updates (`createSkillWatcher`), and synchronizing resource state across concurrent worker boundaries (`wireResourceSnapshotNotifications`).

Sources: `packages/daemon/src/supervisor/registry.ts`, `packages/daemon/src/supervisor/skill-watcher.ts`

---

## 1. Worker Pool Architecture and Lifecycle (`WorkerPool`)

The `WorkerPool` manages child worker processes, establishing secure IPC streams (Unix domain sockets or Windows named pipes) and routing messages between client connections and worker runtimes. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Client Session Request"] --> B["Worker Pool Acquisition"]
        B --> C["Spawn Child Worker Process"]
        C --> D["Establish IPC Socket Connection"]
    end
    subgraph "Code Entity Space"
        EA["WorkerPool.acquire"] --> EB["composite-runtime-delivery.ts"]
        EB --> EC["socket.ts"]
        EC --> ED["framing.ts"]
    end
    A -.-> EA
    B -.-> EB
    C -.-> EC
    D -.-> ED
```
*Diagram 1: Worker Pool Acquisition and IPC Binding mapping natural requests to code symbols.*

Sources: `packages/daemon/test/worker-pool.e2e.test.ts:18-31`, `packages/daemon/test/supervisor.e2e.test.ts:16-18`

---

## 2. Remote Sessions and `WorkerRegistry`

`WorkerRegistry` implements the generic `Registry<RemoteEntry>` interface defined in `packages/daemon/src/registry.ts`, acting as the worker-backed analogue to `SessionRegistry`. It proxies session interactions across worker boundaries while maintaining local session metadata, listeners, and generation counters.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LS["Load Remote Session"] --> WA["WorkerRegistry.open"]
        WA --> EP["Ensure Artifact Authority"]
        EP --> DB["Deliver Event Envelope"]
    end
    subgraph "Code Entity Space"
        LSA["WorkerRegistry.open"] --> WRA["packages/daemon/src/supervisor/registry.ts"]
        WRA --> EAA["WorkerRegistry.ensureArtifactAuthority"]
        WRA --> DVB["WorkerRegistry.deliver"]
    end
    LS -.-> LSA
    WA -.-> WRA
    EP -.-> EAA
    DB -.-> DVB
```
*Diagram 2: Remote Session Management and Artifact Projection flow.*

### Key Methods and Data Structures
- `WorkerRegistry.deliver(sessionKey, e, beforePublish)`: Routes incoming worker events to registered session listeners and folds them into sequence registers `[packages/daemon/src/supervisor/registry.ts:102-128]()`.
- `WorkerRegistry.ensureArtifactAuthority(sessionKey, eventSeq)`: Awaits projected ledger rows to satisfy same-turn media reads without redundant worker scans `[packages/daemon/src/supervisor/registry.ts:131-180]()`.
- `RemoteEntry`: Tracks process generation, active abort controllers, listeners, and closing epochs `[packages/daemon/src/supervisor/registry.ts:24-34]()`.

Sources: `packages/daemon/src/supervisor/registry.ts:48-180`, `packages/daemon/test/registry.test.ts:24-67`

---

## 3. Skill Watcher and File System Monitoring

The skill watcher (`createSkillWatcher`) monitors user skill roots and workspace directories for dynamic edits, debouncing bursts of modifications and filtering out non-skill paths (`.git`, `node_modules`, deep binaries).

```mermaid
graph TD
    subgraph "Natural Language Space"
        FS["File System Mutation"] --> SF["isSkillChange Filter"]
        SF --> DB["Debounce Changes"]
        DB --> RC["Refresh Skill Resource Source"]
    end
    subgraph "Code Entity Space"
        FSA["watchFs / watchedPath"] --> IS["isSkillChange"]
        IS --> SCH["schedule"]
        SCH --> REF["refreshThroughService"]
    end
    FS -.-> FSA
    SF -.-> IS
    DB -.-> SCH
    RC -.-> REF
```
*Diagram 3: Skill Watcher Event Processing Pipeline.*

### Implementation Details
- `watchedPath(path, windows, resolveNative)`: Resolves Windows 8.3 short names (e.g., `RUNNER~1`) to long paths via native resolution to prevent libuv platform crash bugs while passing POSIX paths through unchanged `[packages/daemon/src/supervisor/skill-watcher.ts:66-77]()`.
- `isSkillChange(file)`: Validates relative file paths against depth limitations (`MAX_SEGMENTS = 5`) and ignores dot folders and `node_modules` `[packages/daemon/src/supervisor/skill-watcher.ts:36-42]()`.
- `createSkillWatcher`: Debounces modifications per target and guarantees that changes occurring during an active refresh trigger exactly one follow-up pass `[packages/daemon/src/supervisor/skill-watcher.ts:91-143]()`.

Sources: `packages/daemon/src/supervisor/skill-watcher.ts:36-190`, `packages/daemon/test/skill-watcher.test.ts:77-167`

---

## 4. Resource Stale Notifications and Synchronization

When resource-control snapshots are successfully committed, the daemon dispatches lightweight `resource.stale` commands to all live session workers via `wireResourceSnapshotNotifications()` `[packages/daemon/test/resource-snapshot-notify.test.ts:8-21]()`.

- **Lightweight Delivery**: Successful notifications instruct the worker to reload its resource state in place at the next turn boundary `[packages/daemon/test/resource-snapshot-notify.test.ts:41-66]()`.
- **Heavyweight Fallback**: If a notification fails to deliver to a specific session worker, the supervisor invokes `registry.retireSessions()` to drop and respawn the worker cleanly.
- **Epoch Fencing**: Successful rounds advance the internal resource epoch counter, fencing out workers caught mid-`acquire()` against superseded snapshots `[packages/daemon/test/resource-snapshot-notify.test.ts:75-150]()`.

Sources: `packages/daemon/test/resource-snapshot-notify.test.ts:1-150`

---

# Page: Worker Runtime

# Worker Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/api.md](docs/reference/api.md)
- [docs/reference/api.zh-CN.md](docs/reference/api.zh-CN.md)
- [packages/base/extensions/subagent/test/worktree-git.test.ts](packages/base/extensions/subagent/test/worktree-git.test.ts)
- [packages/base/test/isolation-runner-build.test.ts](packages/base/test/isolation-runner-build.test.ts)
- [packages/cli/test/dbh-m16-sessions-cwd.test.ts](packages/cli/test/dbh-m16-sessions-cwd.test.ts)
- [packages/cli/test/import-admission-flow.test.ts](packages/cli/test/import-admission-flow.test.ts)
- [packages/cli/test/local.test.ts](packages/cli/test/local.test.ts)
- [packages/daemon/test/approval-ticket-restart.test.ts](packages/daemon/test/approval-ticket-restart.test.ts)
- [packages/daemon/test/dbh-m16-storage-lister.test.ts](packages/daemon/test/dbh-m16-storage-lister.test.ts)
- [packages/daemon/test/sdk-unix-integration.test.ts](packages/daemon/test/sdk-unix-integration.test.ts)
- [packages/daemon/test/session-ownership-rpc.test.ts](packages/daemon/test/session-ownership-rpc.test.ts)
- [packages/daemon/test/session-title.test.ts](packages/daemon/test/session-title.test.ts)
- [packages/daemon/test/tool-detail.test.ts](packages/daemon/test/tool-detail.test.ts)
- [packages/host/src/adapters/fs-io-local.ts](packages/host/src/adapters/fs-io-local.ts)
- [packages/host/src/adapters/fs-io.ts](packages/host/src/adapters/fs-io.ts)
- [packages/protocol/test/ajv-parity.test.ts](packages/protocol/test/ajv-parity.test.ts)
- [packages/resource-control-runtime/test/oauth-flow.test.ts](packages/resource-control-runtime/test/oauth-flow.test.ts)
- [packages/resource-control-store/src/mcp.ts](packages/resource-control-store/src/mcp.ts)
- [packages/resource-control-store/test/mcp-control.test.ts](packages/resource-control-store/test/mcp-control.test.ts)
- [packages/worker-runtime/src/commands.ts](packages/worker-runtime/src/commands.ts)
- [packages/worker-runtime/src/tool-detail.ts](packages/worker-runtime/src/tool-detail.ts)
- [packages/worker-runtime/test/mcp-row-runtime.test.ts](packages/worker-runtime/test/mcp-row-runtime.test.ts)
- [packages/worker-runtime/test/resource-reload-process.test.ts](packages/worker-runtime/test/resource-reload-process.test.ts)
- [packages/worker-runtime/test/resource-reload.test.ts](packages/worker-runtime/test/resource-reload.test.ts)
- [packages/worker-runtime/test/tool-detail.test.ts](packages/worker-runtime/test/tool-detail.test.ts)

</details>



This page details the implementation of `@agnes/worker-runtime`, covering worker command execution, process-local admission control, resource reload semantics, MCP row runtime integration, and tool detail pagination.

---

## 1. Worker Commands and Concurrency Architecture

The worker process receives command frames dispatched from the daemon supervisor. To prevent race conditions during execution, commands pass through process-local admission gates and interact with a long-lived, mutable resource cell known as `WorkerResourceSlot` [packages/worker-runtime/src/commands.ts:31-55]().

The `WorkerResourceSlot` is created once per worker lifecycle and shared by reference across commands. This ensures that updates—such as resource stale notices—are immediately visible to ongoing or subsequent turns without write-back race conditions.

### Worker Command Admission Flow

The following diagram maps the natural language concept of worker command dispatch to code entities like `admitWorkerCommand` and `WorkerResourceSlot`.

```mermaid
title "Worker Command Admission Flow"
graph TD
    DaemonFrame["Daemon Command Frame"] --> Dispatch["dispatch()"]
    Dispatch --> Admit["admitWorkerCommand()"]
    Admit --> EnterGate["gate.enterRead()"]
    EnterGate --> ExecCmd["handleCommand()"]
    ExecCmd --> CheckStale["reloadIfStale()"]
    CheckStale --> Slot["WorkerResourceSlot"]
    
    subgraph "Code Entities"
        Dispatch
        Admit
        EnterGate
        ExecCmd
        CheckStale
        Slot
    end
```
*Sources: [packages/worker-runtime/src/commands.ts:31-118]()*

---

## 2. Resource Reload and Stale Marks

Workers manage updates to Model Context Protocol (MCP) servers and skills using monotonic version counters rather than transient timestamps [packages/worker-runtime/src/commands.ts:44-54]().

### State Tracking and Reload Triggers
- `staleMarks`: Incremented whenever a `resource.stale` notice arrives [packages/worker-runtime/src/commands.ts:62-63]().
- `reloadedMarks`: Records the mark value consumed by the last successful reload [packages/worker-runtime/src/commands.ts:64-65]().
- **Reload Condition**: A reload is triggered before the next turn whenever `staleMarks > reloadedMarks` [packages/worker-runtime/src/commands.ts:107]().

Mid-turn hot-swapping is explicitly forbidden to prevent half-published states. `admitResourceRun` holds the run admission queue, allowing active turns to drain before replacement occurs [packages/worker-runtime/src/commands.ts:121-124]().

```mermaid
title "Resource Reload Lifecycle"
graph TD
    StaleNotice["resource.stale notice"] --> IncrStale["staleMarks++"]
    IncrStale --> NextRun["Session Turn Request"]
    NextRun --> Check["reloadIfStale()"]
    Check --> Condition{staleMarks > reloadedMarks}
    Condition -- Yes --> Drain["admitResourceRun() waits for active turns"]
    Drain --> Reload["reloadWorkerResources()"]
    Reload --> Success{Success?}
    Success -- Yes --> Update["reloadedMarks = observed marks"]
    Success -- No --> Keep["Retain previous generation"]
    Condition -- No --> Proceed["Execute Turn Directly"]
    
    subgraph "Code Entities"
        IncrStale
        Check
        Drain
        Reload
        Update
    end
```
*Sources: [packages/worker-runtime/src/commands.ts:55-128](), [packages/worker-runtime/test/resource-reload.test.ts:132-150]() motivic verification.*

---

## 3. MCP Row Runtime Integration

Workers handle MCP servers dynamically by instantiating per-server row runtimes (`McpRowRuntime`) [packages/worker-runtime/src/commands.ts:61](). 

Each server connects via stdio, HTTP, or SSE transports using the `@modelcontextprotocol/sdk` [packages/worker-runtime/test/mcp-row-runtime.test.ts:43-118](). The row runtime manages:
- **Server Discovery and Tool Prefixes**: Isolated tool namespaces to prevent collisions across multiple MCP servers [packages/worker-runtime/test/mcp-row-runtime.test.ts:20-23]().
- **Health Tracking**: Maintaining connection states (`ready`, `disabled`, `needs-reconnect`) [packages/resource-control-store/src/mcp.ts:37]().
- **Resilience**: Fault containment ensures that a failing MCP server update preserves the last-known-good definition [packages/resource-control-store/test/mcp-control.test.ts:154-158]().

---

## 4. Tool Detail Rendering and Paging

To prevent large tool execution payloads (such as file reads or terminal outputs) from overflowing inter-process communication (IPC) transport frames, `@agnes/worker-runtime` provides paged tool detail retrieval via `readToolDetailPage` [packages/worker-runtime/src/tool-detail.ts:141-179]().

### Pagination and Caching Dataflow

```mermaid
title "Tool Detail Paging Dataflow"
graph TD
    ClientReq["readToolDetailPage()"] --> CheckCache["cachedBytes()"]
    CheckCache -- Miss --> ScanLedger["LedgerReader.scan()"]
    ScanLedger --> Validate["Validate toolUseId and seq"]
    Validate --> CheckSize["detailFitsByteLimit()"]
    CheckSize -- Exceeds 64MB --> Reject["Return detail-too-large"]
    CheckSize -- Valid --> Serialize["JSON.stringify() + Buffer.from()"]
    Serialize --> Cache["rememberBytes() (max 2 entries)"]
    Cache --> Page["Subarray slice (max 256KB)"]
    CheckCache -- Hit --> Page
    Page --> Result["Return ToolDetailPage with base64 data"]

    subgraph "Code Entities"
        ClientReq
        CheckCache
        ScanLedger
        Validate
        CheckSize
        Serialize
        Cache
        Page
    end
```
*Sources: [packages/worker-runtime/src/tool-detail.ts:41-179]() *

### Key Parameters and Hard Limits
- `TOOL_DETAIL_PAGE_BYTES`: Default page size of `256 * 1024` bytes (256 KiB) to keep JSON-RPC frames well below transport limits [packages/worker-runtime/src/tool-detail.ts:4]().
- `MAX_DETAIL_BYTES`: A hard ceiling of `64 * 1024 * 1024` bytes (64 MiB) per complete serialized record [packages/worker-runtime/src/tool-detail.ts:41](). Records exceeding this threshold return `detail-too-large` without exhausting memory [packages/worker-runtime/src/tool-detail.ts:161]().
- **Surrogate Pair Handling**: The `detailFitsByteLimit` function estimates encoded UTF-8 sizes incrementally while correctly preserving surrogate pairs across chunk boundaries [packages/worker-runtime/src/tool-detail.ts:90-110]().
- **Caching**: Up to `2` recently serialized details are retained in memory with a `30,000` ms idle lifetime timer to accelerate sequential paging [packages/worker-runtime/src/tool-detail.ts:42-45]().

Sources:
- [packages/worker-runtime/src/tool-detail.ts:1-179]()
- [packages/worker-runtime/test/tool-detail.test.ts:39-150]()
- [docs/reference/api.md:70]()

---

# Page: Storage, Persistence and IPC Robustness

# Storage, Persistence and IPC Robustness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/test/computer-use-locked-package.test.ts](packages/base/test/computer-use-locked-package.test.ts)
- [packages/daemon/test/owner-lock.test.ts](packages/daemon/test/owner-lock.test.ts)
- [packages/daemon/test/production-storage.e2e.test.ts](packages/daemon/test/production-storage.e2e.test.ts)
- [packages/daemon/test/runtime-target-probe.test.ts](packages/daemon/test/runtime-target-probe.test.ts)
- [packages/daemon/test/scan-truncated-ipc.test.ts](packages/daemon/test/scan-truncated-ipc.test.ts)
- [packages/host/test/host.test.ts](packages/host/test/host.test.ts)

</details>



This page details the production storage architecture, Inter-Process Communication (IPC) boundary guarantees, ledger scanning limits, daemon process ownership synchronization, and runtime target probes in Agnes Harness (AGH). These mechanisms ensure durable multi-process coordination, process-safety across restarts, and robust handling of large ledger states between workers and the daemon server.

---

## 1. Production Storage and Isolated Persistence

Agnes Harness persists state using isolated SQLite storage adapters combined with host-level configuration directories. The storage system handles session principal ownership, job queues, and authentication claims across daemon restarts [packages/daemon/test/production-storage.e2e.test.ts:145-169]().

Database instances are initialized via `createSqliteStorage`, mounting designated tables such as `session_principal_ownership` to track active execution sessions and boundaries [packages/daemon/test/production-storage.e2e.test.ts:150-168](). Host shutdown routines rely on a rollback stack and lifecycle state machine ensuring that workspace hooks and storage seams close deterministically without leaking handles [packages/host/test/host.test.ts:24-57]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        CS["createSqliteStorage()"] --> DB["sessions.db"]
        SPO["session_principal_ownership"] --> DB
        Host["createTestHost()"] --> HostClose["host.close()"]
        HostClose --> Audit["audit.events"]
    end
    
    subgraph "Natural Language Space"
        Client["Daemon Startup"] -->|Initializes| CS
        CS -->|Persists| SPO
        Host -->|Graceful Teardown| HostClose
    end
```
*Figure 1: Production Storage and Host Lifecycle Integration*

Sources: `packages/daemon/test/production-storage.e2e.test.ts:145-169`, `packages/host/test/host.test.ts:24-65`

---

## 2. Truncated IPC Scans and Paging

When workers and the daemon communicate over IPC, large ledger queries could potentially exhaust memory or bandwidth if unbounded. Agnes Harness enforces strict batch thresholds on IPC scans via the `E_SCAN_TRUNCATED` error contract [packages/daemon/test/scan-truncated-ipc.test.ts:98-103]().

When a scan matches more than the configured row limit (e.g., `pageMax = 500`), the worker adapter raises `E_SCAN_TRUNCATED`, passing the sequence range and pagination bounds back to the daemon [packages/daemon/test/scan-truncated-ipc.test.ts:98-103](). The daemon orchestrates paging recovery using `scanAll` to transparently stream through the full dataset without crashing the IPC boundary [packages/daemon/test/scan-truncated-ipc.test.ts:105-107]().

```mermaid
sequenceDiagram
    participant Daemon as "RemoteSession"
    participant Worker as "Worker IPC Boundary"
    participant Ledger as "SQLite Ledger"

    Daemon->>Worker: remote.scan(toSeq: lastSeq)
    Worker->>Ledger: Query range (start to lastSeq)
    Ledger-->>Worker: 1,232 rows matched (> 500 max)
    Worker-->>Daemon: throw E_SCAN_TRUNCATED
    Note over Daemon,Worker: Daemon catches E_SCAN_TRUNCATED and invokes paging
    loop Paged Retrieval
        Daemon->>Worker: remote.scan(paginated q)
        Worker-->>Daemon: chunk of rows (<= 500)
    end
    Daemon->>Daemon: scanAll() aggregates full sequence
```
*Title: Truncated IPC Scan and Paging Flow*
*Figure 2: IPC Truncation Recovery Sequence*

Sources: `packages/daemon/test/scan-truncated-ipc.test.ts:47-117`

---

## 3. Daemon Ownership and Mutation Locks

To prevent split-brain execution or concurrent daemons mutating the same data directory, Agnes Harness utilizes an ownership lock mechanism (`acquireOwnerLock`, `acquireDaemonMutationLock`) combined with process identity verification [packages/daemon/test/owner-lock.test.ts:7-9]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["acquireOwnerLock()"] --> B["readOwner()"]
        B --> C{"Process State Check"}
        C -->|Alive/Reused| D["Replace Stale Owner"]
        C -->|Active Confirmed| E["Throw OwnerLockError"]
        A --> F["acquireDaemonMutationLock()"]
    end
    
    subgraph "Natural Language Space"
        DaemonStart["Daemon Initialization"] -->|Acquires Lock| A
        StaleCheck["Verify PID & Start ID"] --> C
        LockConflict["Conflict Resolution"] --> E
    end
```
*Figure 3: Owner Lock Acquisition and Stale Process Replacement*

### Key Lock Behaviors:
- **Shared Mutation Exclusion**: Holding an owner lock prevents concurrent daemon mutation locks from being acquired [packages/daemon/test/owner-lock.test.ts:25-29]().
- **Stale Owner Eviction**: If an existing owner record points to a dead process or a reused PID with a mismatched start identifier, the lock safely replaces the stale record [packages/daemon/test/owner-lock.test.ts:65-80]().
- **Error Guarding**: Uncooperative identity queries or malformed owner records trigger an `OwnerLockError` and release acquisition guards without corrupting existing state [packages/daemon/test/owner-lock.test.ts:81-120]().

Sources: `packages/daemon/test/owner-lock.test.ts:1-178`

---

## 4. Session Preferences, Probes, and Locked Packages

Production environments require secure runtime sandboxing for feature plugins, computer use modules, and tool execution probes.

### Runtime Target Probes
The runtime probe launcher (`createRuntimeTargetProbeLauncher`) isolates target validation by generating private directories and strict permission checks (POSIX mode `0700`/`0600` or Windows DACLs) before spawning probe workers [packages/daemon/test/runtime-target-probe.test.ts:44-87]().

### Locked Package Activation
Computer use skills and locked packages enforce rigorous verification pipelines including cryptographic signature verification (`verifySignature`), state receipts (`LockedPackageOperationReceiptPort`), and atomic candidate selection (`activateLockedPackage`) [packages/base/test/computer-use-locked-package.test.ts:24-61, 155-176]().

Sources: `packages/daemon/test/runtime-target-probe.test.ts:1-172`, `packages/base/test/computer-use-locked-package.test.ts:1-182`

---

# Page: Protocol and SDK

# Protocol and SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/test/sdk-unix-integration.test.ts](packages/daemon/test/sdk-unix-integration.test.ts)
- [packages/daemon/test/session-title.test.ts](packages/daemon/test/session-title.test.ts)
- [packages/protocol-validation/src/attachments.ts](packages/protocol-validation/src/attachments.ts)
- [packages/protocol-validation/test/attachments.test.ts](packages/protocol-validation/test/attachments.test.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/src/validate.ts](packages/protocol/src/validate.ts)
- [packages/protocol/test/ajv-parity.test.ts](packages/protocol/test/ajv-parity.test.ts)
- [packages/protocol/test/attachments.slow.test.ts](packages/protocol/test/attachments.slow.test.ts)
- [packages/protocol/test/boundary.test.ts](packages/protocol/test/boundary.test.ts)
- [packages/resource-control-store/src/mcp.ts](packages/resource-control-store/src/mcp.ts)
- [packages/resource-control-store/test/mcp-control.test.ts](packages/resource-control-store/test/mcp-control.test.ts)
- [packages/web-units/src/composer-errors.ts](packages/web-units/src/composer-errors.ts)
- [packages/web-units/test/composer-errors.test.ts](packages/web-units/test/composer-errors.test.ts)
- [packages/worker-runtime/src/commands.ts](packages/worker-runtime/src/commands.ts)
- [packages/worker-runtime/test/resource-reload.test.ts](packages/worker-runtime/test/resource-reload.test.ts)

</details>



## Purpose and Scope

The protocol and client software development kit (SDK) layer defines the wire contracts, serialization standards, schema definitions, validation gates, and client communication interfaces used across the Agnes Harness (AGH) monorepo. Anchored by `@agnes/protocol`, `@agnes/protocol-validation`, and `@agnes/sdk`, this layer ensures strict boundary safety, type parity between TypeBox and Ajv, secure attachment handling, and reliable Unix-socket or network transport for daemon interaction.

For detailed exploration of specific protocol components, refer to the following child pages:
- [Protocol Schemas and Boundary Validation](#5.1) — covers `agnes-v1`, `session-v1`, and preset schemas, generated TypeScript outputs, Ajv parity testing, and boundary export guards.
- [Attachment and Image Validation](#5.2) — covers safe-image decoding, attachment limits, and user message image validation on both the client and core layers.
- [Session Import/Export and Bridges](#5.3) — covers import roundtrips, bridge converters from external agent formats, and session documentation specs.

---

## High-Level Architecture

The protocol boundary isolates internal kernel operations from external daemon clients, web workbenches, and remote integrations. Serialization relies on strict RFC 8785 JSON Canonicalization Scheme (`jcs`) for signature generation and state hashing (`[packages/protocol/src/index.ts:1]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A[""Client Input / SDK Prompt""] --> B[""Message & Attachment Payload""]
    end
    subgraph "Code Entity Space"
      B --> C["validateUserAttachments<br/>packages/protocol-validation/src/attachments.ts:48-89"]
      C --> D["validateEvent<br/>packages/protocol/src/validate.ts:48-77"]
      D --> E["jcs & RpcError<br/>packages/protocol/src/index.ts:1, packages/protocol/src/validate.ts:79-87"]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 5.1: Protocol validation pipeline bridging message input to canonical RPC frames.*  
Sources: `packages/protocol/src/index.ts:1-2`, `packages/protocol/src/validate.ts:48-87`, `packages/protocol-validation/src/attachments.ts:48-89`.

---

## Sub-Topic Overviews

### 5.1 Protocol Schemas and Boundary Validation

The protocol package (`@agnes/protocol`) generates static TypeScript definitions and TypeBox validators from source JSON schemas (`schema/session-v1.json`, `schema/agnes-v1.json`, `schema/model.json`). To guarantee that no unvouched types leak onto the root export surface, the codebase enforces strict boundary export checks and permanent Ajv 2020 differential testing (`[packages/protocol/test/boundary.test.ts:39-176]()`, `[packages/protocol/test/ajv-parity.test.ts:1-78]()`).

For complete details on schema compilation, TypeBox-to-Ajv parity rules, and envelope validation (`validateEvent`), see [Protocol Schemas and Boundary Validation](#5.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
      X[""Schema Definition Edit""] --> Y[""Boundary & Parity Verification""]
    end
    subgraph "Code Entity Space"
      Y --> Z["boundary.test.ts<br/>packages/protocol/test/boundary.test.ts:39-58"]
      Y --> W["ajv-parity.test.ts<br/>packages/protocol/test/ajv-parity.test.ts:1-78"]
      Z --> V["validateEvent<br/>packages/protocol/src/validate.ts:48-77"]
    end
    style X fill:none,stroke:#000,stroke-width:2px
    style Y fill:none,stroke:#000,stroke-width:2px
    style Z fill:none,stroke:#000,stroke-width:2px
    style W fill:none,stroke:#000,stroke-width:2px
    style V fill:none,stroke:#000,stroke-width:2px
```
*Figure 5.2: Schema validation and test harness gating protocol exports.*  
Sources: `packages/protocol/test/boundary.test.ts:39-176`, `packages/protocol/test/ajv-parity.test.ts:1-78`, `packages/protocol/src/validate.ts:48-77`.

---

### 5.2 Attachment and Image Validation

User messages containing files or inline images undergo rigorous pre-flight validation via `@agnes/protocol-validation`. The system enforces strict limits on aggregate payload sizes, MIME type patterns, filename safety, and base64 structural integrity (`[packages/protocol-validation/src/attachments.ts:33-89]()`). Errors are classified using specific runtime error classes like `AttachmentValidationError` and `SafeImageError`, which map directly to UI notification entries (`[packages/web-units/src/composer-errors.ts:23-44]()`).

For detailed rules on image dimensions, byte ceilings, pixel limits, and decoding logic, see [Attachment and Image Validation](#5.2).

---

### 5.3 Session Import/Export and Bridges

Sessions can be serialized, roundtripped, and converted across disparate agent execution formats via protocol bridges. These routines maintain ledger integrity, program counter state (`OpState`), and metadata alignment when importing historical records or translating external payloads into native Agnes Harness session logs.

For specifications on import roundtrips, migration maps, and format converters, see [Session Import/Export and Bridges](#5.3).

---

# Page: Protocol Schemas and Boundary Validation

# Protocol Schemas and Boundary Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/web.md](docs/guide/web.md)
- [docs/guide/web.zh-CN.md](docs/guide/web.zh-CN.md)
- [packages/core/src/project/ui.ts](packages/core/src/project/ui.ts)
- [packages/core/src/step/gate.ts](packages/core/src/step/gate.ts)
- [packages/core/src/step/preset.ts](packages/core/src/step/preset.ts)
- [packages/core/test/preset.test.ts](packages/core/test/preset.test.ts)
- [packages/core/test/project-ui.test.ts](packages/core/test/project-ui.test.ts)
- [packages/daemon/src/supervisor/remote-session.ts](packages/daemon/src/supervisor/remote-session.ts)
- [packages/daemon/test/worker-commands.test.ts](packages/daemon/test/worker-commands.test.ts)
- [packages/host/test/presets/view.test.ts](packages/host/test/presets/view.test.ts)
- [packages/protocol-validation/src/attachments.ts](packages/protocol-validation/src/attachments.ts)
- [packages/protocol-validation/test/attachments.test.ts](packages/protocol-validation/test/attachments.test.ts)
- [packages/protocol/gen/ts/agnes-v1.ts](packages/protocol/gen/ts/agnes-v1.ts)
- [packages/protocol/gen/ts/preset.ts](packages/protocol/gen/ts/preset.ts)
- [packages/protocol/schema/agnes-v1.json](packages/protocol/schema/agnes-v1.json)
- [packages/protocol/schema/preset.json](packages/protocol/schema/preset.json)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/src/validate.ts](packages/protocol/src/validate.ts)
- [packages/protocol/test/attachments.slow.test.ts](packages/protocol/test/attachments.slow.test.ts)
- [packages/protocol/test/boundary.test.ts](packages/protocol/test/boundary.test.ts)
- [packages/protocol/test/i9-auth-contracts.test.ts](packages/protocol/test/i9-auth-contracts.test.ts)
- [packages/web-units/src/composer-errors.ts](packages/web-units/src/composer-errors.ts)
- [packages/web-units/test/composer-errors.test.ts](packages/web-units/test/composer-errors.test.ts)

</details>



The `@agnes/protocol` package (`packages/protocol/`) defines wire contracts, JSON schema specifications (`agnes-v1.json`, `session-v1.json`, `preset.json`), generated TypeScript definitions, runtime type validation via TypeBox and Ajv parity rules, and rigorous boundary test suites. This page details how schema generation, runtime message validation, attachment boundaries, and export surface guards are implemented.

---

## 1. Schema Architecture and Generation Pipeline

Protocol definitions originate as JSON Schema documents located under `packages/protocol/schema/`. These schemas specify the data structures for sessions, RPC methods, models, and presets. 

The build pipeline executes `tools/gen.ts` to transform these schema specifications into generated TypeScript type modules stored in `packages/protocol/gen/ts/` [packages/protocol/gen/ts/agnes-v1.ts:1-2](). These generated modules leverage `@sinclair/typebox` to provide runtime type validation objects alongside static TypeScript types.

Custom string formats, such as `agnes-git-source` and strict RFC-compliant `date-time` validators, are registered directly into TypeBox's `FormatRegistry` during module initialization [packages/protocol/gen/ts/agnes-v1.ts:5-6]().

```mermaid
graph TD
  SchemaDir["packages/protocol/schema/"] -->| "tools/gen.ts" | GenDir["packages/protocol/gen/ts/"]
  GenDir -->| "TypeBox Static Types" | ProtocolIndex["packages/protocol/src/index.ts"]
  ProtocolIndex -->| "Export Surface" | DaemonAndSdk["Daemon, CLI, and Web SDK"]
  BoundaryTest["packages/protocol/test/boundary.test.ts"] -->| "Pins exact surface" | ProtocolIndex

  style SchemaDir fill:#none,stroke:#333,stroke-width:2px
  style GenDir fill:#none,stroke:#333,stroke-width:2px
  style ProtocolIndex fill:#none,stroke:#333,stroke-width:2px
  style BoundaryTest fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [packages/protocol/gen/ts/agnes-v1.ts:1-7](), [packages/protocol/src/index.ts:15-28](), [packages/protocol/test/boundary.test.ts:57-176]()*

---

## 2. Runtime Validation and Event Dispatch

Runtime boundary validation for events and method payloads is implemented in `packages/protocol/src/validate.ts`. The primary entry point for event stream verification is `validateEvent()`, which performs a two-stage validation check on incoming event payloads [packages/protocol/src/validate.ts:48-77]().

```mermaid
graph TD
  Input["unknown payload x"] --> ValidateEnv["validateAgainst(EventEnvelope, x)"]
  ValidateEnv --> CheckOk{"env.ok?"}
  CheckOk -- No --> ReturnErr["Return validation errors"]
  CheckOk -- Yes --> CheckDataDef["DATA_DEFS lookup by env.value.type"]
  CheckDataDef --> ExtPattern{"Is extension event x/...?"}
  ExtPattern -- Yes --> ReturnEnv["Return validated env"]
  ExtPattern -- No --> CheckDef{"Schema exists?"}
  CheckDef -- No --> MissingSchema["Return 'no data schema' error"]
  CheckDef -- Yes --> ValidateData["validateAgainst(def, env.value.data)"]
  ValidateData --> MediaCheck{"type === 'request/header'?"}
  MediaCheck -- Yes --> CheckMedia["validateRequestMedia(media)"]
  MediaCheck -- No --> FinalOk["Return validated event envelope"]
  CheckMedia --> FinalOk

  style Input fill:#none,stroke:#333,stroke-width:2px
  style ValidateEnv fill:#none,stroke:#333,stroke-width:2px
  style ReturnEnv fill:#none,stroke:#333,stroke-width:2px
  style FinalOk fill:#none,stroke:#333,stroke-width:2px
```

### Key Validation Functions

*   `validateEvent(x: unknown)`: Validates an `EventEnvelope` and dynamically looks up the corresponding data schema from `DATA_DEFS` [packages/protocol/src/validate.ts:41-77]().
*   `DATA_DEFS`: A lookup table mapping event types to generated TypeBox schemas, derived automatically from `S.X_AGNES_DATA` [packages/protocol/src/validate.ts:41-46]().
*   `toRpcError(errors: ValidationError[])`: Translates validation error arrays into standard JSON-RPC error objects (`INVALID_PARAMS` with detailed path and error code metadata) [packages/protocol/src/validate.ts:79-87]().
*   `validateOpState(x: unknown)`: Verifies program counter register cells against `S.OpState` [packages/protocol/src/validate.ts:89-92]().
*   `validateToolDef(x: unknown)`: Validates tool definition schemas [packages/protocol/src/validate.ts:94-96]().

*Sources: [packages/protocol/src/validate.ts:1-96]()*

---

## 3. Attachment and Boundary Limits

User message attachments and image inputs enforce strict protocol boundaries managed by `packages/protocol-validation/src/attachments.ts` and exported via `@agnes/protocol` [packages/protocol/src/validate.ts:17-21]().

### Attachment Limits and Error Classification

Messages are restricted by hard boundaries to protect transport channels (such as the 144 MiB WebSocket frame limit) and memory buffers:
*   `maxCount`: Maximum of 50 attachments per user message [packages/protocol-validation/src/attachments.ts:4]().
*   `maxAggregateBytes`: Maximum of 100 MiB of decoded attachment bytes per message [packages/protocol-validation/src/attachments.ts:5]().

The `AttachmentValidationError` class provides discriminable error codes for localized handling in UI components (such as the web workbench composer) [packages/protocol-validation/src/attachments.ts:8-26](), [packages/web-units/src/composer-errors.ts:23-45]():
*   `ATTACHMENT_COUNT`: Exceeds 50 attachments [packages/protocol-validation/src/attachments.ts:52-56]().
*   `ATTACHMENT_BYTES`: Exceeds the 100 MiB aggregate size limit [packages/protocol-validation/src/attachments.ts:77-87]().
*   `ATTACHMENT_DATA`: Invalid Base64 encoding or corrupted stream data [packages/protocol-validation/src/attachments.ts:59-60]().
*   `ATTACHMENT_NAME`: Invalid filename, empty name, excessive length (>256 chars), prohibited control characters, or invalid MIME type format [packages/protocol-validation/src/attachments.ts:61-73]().

*Sources: [packages/protocol-validation/src/attachments.ts:1-89](), [packages/web-units/src/composer-errors.ts:1-45]()*

---

## 4. Protocol Export Surface and Boundary Tests

To prevent accidental drift between internal module organization and public protocol promises, `@agnes/protocol` enforces strict boundary rules through `packages/protocol/test/boundary.test.ts` [packages/protocol/test/boundary.test.ts:39-176]().

### Boundary Test Assertions

1.  **Dependency Isolation**: Files within `packages/protocol/src/` are prohibited from importing any `node:*` modules or internal `@agnes/*` monorepo packages, ensuring the protocol layer remains portable [packages/protocol/test/boundary.test.ts:39-46]().
2.  **Runtime Export Surface Pinning**: An exhaustive test asserts that the runtime export object of `packages/protocol` matches a pinned list of values and functions [packages/protocol/test/boundary.test.ts:57-176](). Adding or removing an export without updating the boundary test causes test failure [packages/protocol/test/boundary.test.ts:47-50]().
3.  **Vendored ACP Isolation**: Upstream ACP (Agent Client Protocol) types remain excluded from the root export surface; packages requiring them import explicitly from `@agnes/protocol/gen/acp` [packages/protocol/src/index.ts:21-25]().

*Sources: [packages/protocol/src/index.ts:1-25](), [packages/protocol/test/boundary.test.ts:1-176]()*

---

# Page: Attachment and Image Validation

# Attachment and Image Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/request/user-message-images.ts](packages/core/src/request/user-message-images.ts)
- [packages/core/test/child-remediation.test.ts](packages/core/test/child-remediation.test.ts)
- [packages/core/test/user-message-images.slow.test.ts](packages/core/test/user-message-images.slow.test.ts)
- [packages/core/test/user-message-images.test.ts](packages/core/test/user-message-images.test.ts)
- [packages/protocol-validation/src/safe-image.ts](packages/protocol-validation/src/safe-image.ts)
- [packages/protocol-validation/test/safe-image.test.ts](packages/protocol-validation/test/safe-image.test.ts)
- [packages/web-units/src/composer.ts](packages/web-units/src/composer.ts)
- [packages/web-units/src/index.ts](packages/web-units/src/index.ts)
- [packages/web-units/src/locales/composer.ts](packages/web-units/src/locales/composer.ts)
- [packages/web-units/test/composer-images.test.ts](packages/web-units/test/composer-images.test.ts)

</details>



## Purpose and Scope

The attachment and image validation subsystem guarantees trust boundary enforcement for untrusted binary payloads (files and images) injected via user messages. Operating across the browser client (`@agnes/web-units`), protocol validation library (`@agnes/protocol-validation`), and the core kernel execution engine (`@agnes/core`), this subsystem performs rigorous pre-flight checks, canonical Base64 decoding, strict binary magic-byte inspection (PNG/JPEG), dimension verification, and aggregate resource bounding before any payload reaches durable storage or model context buffers.

Sources:
- `packages/protocol-validation/src/safe-image.ts` []()
- `packages/core/src/request/user-message-images.ts` []()
- `packages/web-units/src/composer.ts` []()

---

## 1. Safe Image Decoding Engine

The safe image decoding engine (`packages/protocol-validation/src/safe-image.ts`) provides zero-dependency binary parsing of PNG and JPEG files directly from base64 string inputs or raw byte arrays. Rather than relying on untrusted container headers or lenient decoders, it implements structural verification to prevent parser-differential vulnerabilities, memory exhaustion, and pixel-bomb attacks.

### Limits and Configuration

Images are bounded by explicit limits defined in `USER_MESSAGE_IMAGE_LIMITS`:
- `maxBytesPerImage`: 100 MiB (`packages/protocol-validation/src/safe-image.ts:11-18`)
- `maxPixelsPerImage`: $1456 \times 1456$ pixels, matching vision path edge limits (`packages/protocol-validation/src/safe-image.ts:11-18`)
- `maxAggregateBytes`: 100 MiB total per message (`packages/protocol-validation/src/safe-image.ts:11-18`)
- `maxAggregatePixels`: 8,000,000 pixels (`packages/protocol-validation/src/safe-image.ts:11-18`)

### Error Handling

Validation failures throw a typed `SafeImageError` containing specific error codes such as `'BASE64_INVALID'`, `'BYTE_LIMIT'`, `'DIMENSIONS_INVALID'`, `'FORMAT_INVALID'`, `'MIME_MISMATCH'`, or `'PIXEL_LIMIT'` (`packages/protocol-validation/src/safe-image.ts:31-45`).

### Decoding Flow Diagram

```mermaid
graph TD
    Input["SafeImageInput"] --> DecodeBase64["decodeBase64()"]
    DecodeBase64 --> CanonicalCheck["Canonical Base64 & Padding Check"]
    CanonicalCheck --> MagicBytes["Magic Byte & MIME Cross-Check"]
    MagicBytes --> FormatParser{"Image Format"}
    FormatParser -->|PNG| PngParser["parsePngChunks() & CRC Check"]
    FormatParser -->|JPEG| JpegParser["parseJpegHeader() & EOI Check"]
    PngParser --> DimCheck["dimensions() & Pixel Limit Check"]
    JpegParser --> DimCheck
    DimCheck --> Success["SafeImage Output Object"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Safe image decoding and structural verification pipeline.*

Sources:
- `packages/protocol-validation/src/safe-image.ts:1-190` []()
- `packages/protocol-validation/test/safe-image.test.ts:1-175` []()

---

## 2. Attachment Limits and Boundary Validation

General file attachments and aggregate message limits are governed by protocol-level validators (`packages/protocol-validation/src/safe-image.ts`). 

### Validation Rules
- **Base64 Canonicalization**: Attachment data must conform strictly to RFC 4648 canonical Base64 encoding without lenient padding or non-zero unused bits (`packages/protocol-validation/src/safe-image.ts:98-105`). Empty attachments are explicitly permitted (`packages/protocol-validation/src/safe-image.ts:108-112`).
- **Aggregate Bounding**: The combined size of all attachments and images within a single message cannot exceed 100 MiB.
- **Count Caps**: Individual message attachments are restricted to a maximum threshold (default 50 files, or model-specific image constraints).

Sources:
- `packages/protocol-validation/src/safe-image.ts:108-112` []()
- `packages/core/test/user-message-images.test.ts:36-56` []()

---

## 3. Core Kernel Validation (`@agnes/core`)

When a session receives a new user message turn via `session.enqueue()`, the core kernel intercepts the payload before it enters the append-only ledger or inbox state.

### Implementation Details

The function `validateUserMessageImages()` orchestrates core-level validation:
1. It invokes `validateUserAttachments(content)` to inspect general file payloads (`packages/core/src/request/user-message-images.ts:13-18`).
2. It filters image blocks and passes them to `decodeSafeImages(images, USER_MESSAGE_IMAGE_LIMITS)` (`packages/core/src/request/user-message-images.ts:19-23`).
3. Any caught `SafeImageError` is re-thrown as a core `CoreError('E_ENVELOPE', ...)` to cleanly reject malformed envelopes without crashing the daemon worker (`packages/core/src/request/user-message-images.ts:24-29`).

### Core Ingestion Architecture

```mermaid
graph TD
    Client["Client Message Payload"] --> SessionEnqueue["session.enqueue()"]
    SessionEnqueue --> ValidateFn["validateUserMessageImages()"]
    ValidateFn --> ProtocolVal["validateUserAttachments()"]
    ValidateFn --> DecodeImgs["decodeSafeImages()"]
    DecodeImgs -->|SafeImageError| CoreErr["CoreError('E_ENVELOPE', ...chern)"]
    DecodeImgs -->|Pass| InboxStore["Persist to Durable Inbox"]
    ProtocolVal -->|Fail| CoreErr

    classDef default stroke:#000,fill:none;
```
*Figure 2: Core kernel validation flow translating validation failures into envelope errors.*

Sources:
- `packages/core/src/request/user-message-images.ts:1-30` []()
- `packages/core/test/user-message-images.test.ts:36-56` []()

---

## 4. Web Client Composer Integration (`@agnes/web-units`)

The browser-side chat composer (`packages/web-units/src/composer.ts`) integrates attachment and image validation directly into the input workflow to provide immediate user feedback during file paste, drop, or selection.

### Client-Side Responsibilities
- **Pre-flight Inspection**: Uses `@agnes/protocol-validation` bindings (`packages/web-units/src/composer.ts:20-28`) to check files before generating preview blobs (`packages/web-units/test/composer-images.test.ts:204-207`).
- **Image Downscaling**: Automatically shrinks images exceeding model visual limits prior to transmission using `downscaleImageFile` (`packages/web-units/src/composer.ts:111-112`, `packages/web-units/test/composer-images.test.ts:189-194`).
- **Localization**: Renders error notices via localized string catalogs in `@agnes/web-units` (`packages/web-units/src/locales/composer.ts:6-50`), covering scenarios such as invalid base64 data, unsupported mime types, pixel count overruns, and aggregate size limits.

Sources:
- `packages/web-units/src/composer.ts:20-115` []()
- `packages/web-units/src/locales/composer.ts:6-50` []()
- `packages/web-units/test/composer-images.test.ts:1-207` []()

---

# Page: Session Import/Export and Bridges

# Session Import/Export and Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/sessions.md](docs/guide/sessions.md)
- [docs/guide/sessions.zh-CN.md](docs/guide/sessions.zh-CN.md)
- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/cli.zh-CN.md](docs/reference/cli.zh-CN.md)
- [packages/ai/src/credentials.ts](packages/ai/src/credentials.ts)
- [packages/ai/test/credentials.test.ts](packages/ai/test/credentials.test.ts)
- [packages/bridges/src/convert/import-session.ts](packages/bridges/src/convert/import-session.ts)
- [packages/bridges/test/convert/import-session.test.ts](packages/bridges/test/convert/import-session.test.ts)
- [packages/cli/launch/daemon-entry-failure.e2e.test.ts](packages/cli/launch/daemon-entry-failure.e2e.test.ts)
- [packages/cli/src/commands/import.ts](packages/cli/src/commands/import.ts)
- [packages/cli/test/import-roundtrip.test.ts](packages/cli/test/import-roundtrip.test.ts)
- [packages/cli/test/import.test.ts](packages/cli/test/import.test.ts)
- [packages/cli/test/tui/approval-integration.test.ts](packages/cli/test/tui/approval-integration.test.ts)
- [packages/protocol/gen/ts/session-v1.ts](packages/protocol/gen/ts/session-v1.ts)
- [packages/protocol/schema/session-v1.json](packages/protocol/schema/session-v1.json)

</details>



This page covers the technical architecture of session import and export routines, roundtrip constraints for native JSONL ledgers, and bridge converters that ingest external agent formats (Claude Code, Codex, Pi) into Agnes V1 event streams.

---

## 1. Native Session Export and Roundtrip Mechanics

Agnes native session exports serialize the append-only event ledger into a newline-delimited JSON (JSONL) stream. Because native event records cross-reference each other via sequence numbers (`sourceEventSeqs`, request sequences), native imports require strict sequence preservation [packages/cli/test/import-roundtrip.test.ts:37-41] (`packages/cli/test/import-roundtrip.test.ts:37-41`).

During an export, program counter register cells (`op.state`) are omitted, while execution marks (`x/core/op-mark`) are preserved to maintain re-entrancy state without leaking transient register payloads [packages/cli/test/import-roundtrip.test.ts:60-63] (`packages/cli/test/import-roundtrip.test.ts:60-63`). 

```mermaid
graph TD
    subgraph "Code Entity Space"
        CLI["packages/cli/src/commands/export.ts"] -->|Reads EventEnvelope| Ledger["Session Ledger DB"]
        Ledger -->|Serializes JSONL| File["session.jsonl"]
        File -->|importSession| Importer["packages/bridges/src/convert/import-session.ts"]
        Importer -->|passThroughAgnes| Validator["validateEvent() @agnes/protocol"]
        Validator -->|Restores Exact Sequences| TargetSession["Restored Session Key"]
    end
    
    subgraph "Natural Language Space"
        CLI_Run["CLI Export Run"] -->|Exports Raw Ledger| ExportedFile["JSONL Export File"]
        ExportedFile -->|Imports Back| Roundtrip["Roundtrip Verified Session"]
    end

    style CLI fill:#none,stroke:#333,stroke-width:2px
    style Importer fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `packages/cli/test/import-roundtrip.test.ts:37-79`, `packages/bridges/src/convert/import-session.ts:28-62`*

When importing a native stream via `passThroughAgnes()`, each row is validated against the `@agnes/protocol` schema, checked to ensure its `seq` strictly follows the previous sequence (`previousSeq + 1`), and verified to start with a valid `session/start` envelope [packages/bridges/src/convert/import-session.ts:28-62] (`packages/bridges/src/convert/import-session.ts:28-62`).

---

## 2. Bridge Converters and Multi-Format Import Architecture

When importing external formats (Claude Code, Codex, or Pi), `importSession()` detects the source structure and translates foreign chat transcripts into Agnes V1 `EventEnvelope` structures using `EnvelopeBuilder` [packages/bridges/src/convert/import-session.ts:83-125] (`packages/bridges/src/convert/import-session.ts:83-125`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        InputBytes["Uint8Array Bytes"] -->|parseJsonl| ToleranceCheck["packages/bridges/src/convert/tolerance.ts"]
        ToleranceCheck -->|JsonlRow[]| DetectSource["detectSource() @agnes/bridges"]
        DetectSource -->|Format Match| ImportersRouter["IMPORTERS Map"]
        ImportersRouter -->|claude-code| ImportClaude["importClaudeCode()"]
        ImportersRouter -->|codex| ImportCodex["importCodex()"]
        ImportersRouter -->|pi| ImportPi["importPi()"]
        ImportClaude & ImportCodex & ImportPi -->|EnvelopeBuilder| Builder["EnvelopeBuilder class"]
        Builder -->|EventEnvelope[]| FinalValidate["validateEvent()"]
        FinalValidate -->|Valid| Result["ImportResult"]
        FinalValidate -->|Invalid| Downgrade["downgrade() -> x/agnes/import/unmapped"]
    end

    style InputBytes fill:#none,stroke:#333,stroke-width:2px
    style DetectSource fill:#none,stroke:#333,stroke-width:2px
    style Builder fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `packages/bridges/src/convert/import-session.ts:16-125`, `packages/bridges/test/convert/import-session.test.ts:10-25`*

### Format Detection and Tolerance
- **Auto-detection**: `detectSource()` inspects the first 20 rows of the parsed JSONL stream to identify signatures specific to Claude Code, Codex, or Pi [packages/bridges/src/convert/import-session.ts:86-89] (`packages/bridges/src/convert/import-session.ts:86-89`).
- **Tolerance Engine**: The `Tolerance` class logs skipped lines, syntax warnings, and structural repairs (such as missing parent IDs in external chat graphs) as `x/agnes/import/repair` events [packages/bridges/src/convert/import-session.test.ts:77-94] (`packages/bridges/test/convert/import-session.test.ts:77-94`).
- **Fallback Downgrading**: If a mapped event violates the strict Agnes V1 protocol schema (e.g., oversized media types), `downgrade()` wraps the raw payload inside an `x/agnes/import/unmapped` event with `ignorable: true`, preventing ingestion failure while retaining data [packages/bridges/src/convert/import-session.ts:70-81] (`packages/bridges/src/convert/import-session.ts:70-81`).

Sources: `packages/bridges/src/convert/import-session.ts:16-125`, `packages/bridges/test/convert/import-session.test.ts:10-123`

---

## 3. Protocol Representation of Imports

Imported sessions record their lineage in the initial `session/start` event payload [packages/protocol/schema/session-v1.json:5-36] (`packages/protocol/schema/session-v1.json:5-36`).

| Field | Type | Description |
| :--- | :--- | :--- |
| `imported.source` | `string` | Origin format (`claude-code`, `codex`, `pi`, or `agnes`) [packages/protocol/gen/ts/session-v1.ts:16]() |
| `imported.sourceId` | `string` | Unique identifier extracted from the source session header [packages/protocol/gen/ts/session-v1.ts:16]() |
| `imported.cwd` | `string` | Original working directory recorded in the foreign session [packages/protocol/gen/ts/session-v1.ts:16]() |

Sources: `packages/protocol/schema/session-v1.json:5-36`, `packages/protocol/gen/ts/session-v1.ts:16-16`

---

## 4. Legacy Rejections and Validation Guards

To protect runtime integrity against corrupted or obsolete exports, the importer enforces strict structural rejections:

- **Legacy Chunk Rejection**: Exports containing obsolete `assistant/chunk` streaming rows instead of unified `assistant/output` events are rejected with an explicit error [packages/cli/test/import-roundtrip.test.ts:102-128] (`packages/cli/test/import-roundtrip.test.ts:102-128`).
- **Register State Rejection**: Ingestion rejects ledgers containing raw `op.state` rows from older builds, requiring modern `x/core/op-mark` markers [packages/cli/test/import-roundtrip.test.ts:130-147] (`packages/cli/test/import-roundtrip.test.ts:130-147`).
- **Format Labeling**: `OLDER_EXPORT_FORMAT` is reported via tolerance structures when row types are unrecogized by the current build [packages/bridges/src/convert/import-session.ts:26-46] (`packages/bridges/src/convert/import-session.ts:26-46`).

Sources: `packages/cli/test/import-roundtrip.test.ts:102-147`, `packages/bridges/src/convert/import-session.ts:26-46`

---

# Page: Web Workbench

# Web Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/web-units/test/regions.test.ts](packages/web-units/test/regions.test.ts)
- [packages/web/public/style.css](packages/web/public/style.css)
- [packages/web/src/app.ts](packages/web/src/app.ts)
- [packages/web/src/client-modules/boot.ts](packages/web/src/client-modules/boot.ts)
- [packages/web/src/locale-catalog.ts](packages/web/src/locale-catalog.ts)
- [packages/web/src/model-picker.ts](packages/web/src/model-picker.ts)
- [packages/web/src/presentation.ts](packages/web/src/presentation.ts)
- [packages/web/src/region-slots.ts](packages/web/src/region-slots.ts)
- [packages/web/src/theme-boot.ts](packages/web/src/theme-boot.ts)
- [packages/web/src/turns.ts](packages/web/src/turns.ts)
- [packages/web/test/app.test.ts](packages/web/test/app.test.ts)
- [packages/web/test/empty-state-layout.test.ts](packages/web/test/empty-state-layout.test.ts)
- [packages/web/test/skin-theme-boot.test.ts](packages/web/test/skin-theme-boot.test.ts)
- [packages/web/test/trace-panel-layout.test.ts](packages/web/test/trace-panel-layout.test.ts)
- [tools/guards/ratchet.json](tools/guards/ratchet.json)
- [tools/guards/src/ratchet.test.ts](tools/guards/src/ratchet.test.ts)

</details>



The Web Workbench package (`@agnes/web` and associated packages like `@agnes/web-ui`, `@agnes/web-units`, and `@agnes/web-client`) provides the browser-based graphical user interface for Agnes Harness (AGH). It runs as a single-page application communicating with the daemon via JSON-RPC over WebSockets (`agnes-v1`), managing sessions, conversation timelines, live agent execution traces, interactive tool call approvals, and administrative configuration panels.

Sources: [packages/web/src/app.ts:1-124](), [packages/web/src/client-modules/boot.ts:1-24]()

```mermaid
graph TD
  subgraph "Natural Language Space: Browser UI Architecture"
    A["Client App Bootstrap"] --> B["Cordis Context Tree"]
    B --> C["Slot Registry (DSH)"]
    C --> D["UI Units & React Components"]
  end

  subgraph "Code Entity Space"
  subgraph "packages/web/src"
    E["app.ts"] --> F["boot.ts:startClientModules()"]
  end
  subgraph "packages/web-client/src"
    F --> G["SlotRegistry"]
    F --> H["SessionService"]
  end
  subgraph "packages/web-units/src"
    G --> I["Conversation"]
    G --> J["Sidebar"]
    G --> K["SettingsBuiltin"]
  end
  end

  A -.-> E
  B -.-> F
  C -.-> G
  D -.-> I
```
*Diagram 1: Browser client architecture mapping natural language concepts to package modules and entry points.*
Sources: [packages/web/src/app.ts:1-124](), [packages/web/src/client-modules/boot.ts:108-167]()

---

## App Bootstrap and Shell

The web client starts in `packages/web/src/app.ts`, which initializes the network client via `createClient`, configures the persistent session transport (`agnes-v1`), and establishes DOM bindings [packages/web/src/app.ts:120-124](). It wires up live connection state supervision via `createReconnectController` and mounts the notification infrastructure using `@agnes/web-ui` [packages/web/src/app.ts:133-156]().

Client modules are loaded inside a dedicated `Cordis` context tree via `startClientModules()` [packages/web/src/client-modules/boot.ts:108-146](). This runtime provisions core client services including `AgnesClientService`, `ThemeService`, `SessionService`, `ClientResourceService`, `LocaleService`, and `CommandService` [packages/web/src/client-modules/boot.ts:151-165]().

For details, see [App Bootstrap and Shell](#6.1).

Sources: [packages/web/src/app.ts:120-156](), [packages/web/src/client-modules/boot.ts:108-167]()

---

## Region Slots and DSH

The workbench uses a Dynamic Slot Hierarchy (DSH) model provided by `@agnes/web-client` and rendered via `SlotOutlet` and `SlotRegistry` [packages/web/src/region-slots.ts:9-21](). Instead of monolithic rendering, page regions—such as the sidebar, transcript, conversation composer, approval cards, and settings panes—are dynamically mounted into named slots [packages/web/src/region-slots.ts:96-166]().

Built-in UI units from `@agnes/web-units` populate these slots, while extension packages can contribute custom UI elements by registering handlers with specific priorities.

For details, see [Region Slots and DSH](#6.2).

Sources: [packages/web/src/region-slots.ts:9-166]()

---

## Composer and Input Controls

The Composer component handles prompt authoring, user attachments, image downscaling, and permission mode selection [packages/web/src/region-slots.ts:29-37](). It integrates with `composer-memory.ts` to persist drafts and selections across reloads [packages/web/src/app.ts:41]() and coordinates submission guards, model selectors, and queue state [packages/web/src/app.ts:51-68]().

For details, see [Composer and Input Controls](#6.3).

Sources: [packages/web/src/app.ts:41-68](), [packages/web/src/region-slots.ts:29-37]()

---

## Timeline and Conversation Rendering

Conversation histories are rendered via the timeline subsystem [packages/web/src/region-slots.ts:59-61](). The timeline renderer (`createTimelineRenderer`) manages virtualized node streaming, fingerprinting, sticky-to-bottom scrolling during active generation, and Markdown rendering for assistant turns, tool invocation cards, and error states [packages/web/src/app.ts:71]().

For details, see [Timeline and Conversation Rendering](#6.4).

Sources: [packages/web/src/app.ts:71](), [packages/web/src/region-slots.ts:59-61]()

---

## Settings, Appearance and Skins

Global configurations, provider accounts, theme preferences, and localized appearance settings are managed through `createSettingsController` and rendered via dedicated settings panes [packages/web/src/app.ts:32](). The workbench supports dynamic skin packages (`skin.ts`) that fetch and cache custom CSS variables to re-theme the application interface [packages/web/src/app.ts:75-82]().

For details, see [Settings, Appearance and Skins](#6.5).

Sources: [packages/web/src/app.ts:32](), [packages/web/src/app.ts:75-82]()

---

## Trace Panel and Diagnostics

The trace panel surfaces low-level execution telemetry, inference step metrics, and tool invocation trees [packages/web/src/app.ts:56](). It provides virtualized windowing for large traces, diagnostics bundle exports with sensitive data redaction, and an interactive diagnostics dialog for troubleshooting runtime issues [packages/web/src/app.ts:43]().

For details, see [Trace Panel and Diagnostics](#6.6).

Sources: [packages/web/src/app.ts:43](), [packages/web/src/app.ts:56]()

---

## Web UI Component Library and Build

The `@agnes/web-ui` package supplies foundational React primitives such as tooltips, popovers, notification hosts, and modal dialog roots [packages/web/src/app.ts:27](). These components adhere to strict accessibility and design token rules defined in stylesheets [packages/web/public/style.css:1-160](). The build tooling packages these assets for serving via the daemon's embedded web server [packages/daemon/src/surfaces:33]().

```mermaid
sequenceDiagram
  participant B as "Browser Client app.ts"
  participant S as "SessionService"
  participant D as "Daemon RPC (agnes-v1)"
  participant T as "TimelineRenderer"

  B->>S: "loadWebSession()"
  S->>D: "projectUI()"
  D-->>S: "UITimeline"
  S->>T: "render(nodes, turns)"
  T-->>B: "DOM Update & Sticky Scroll"
```
*Diagram 2: Session loading and UI projection data flow.*
Sources: [packages/web/src/app.ts:71](), [packages/web/src/session-binding.ts:1-31]()

For details, see [Web UI Component Library and Build](#6.7).

Sources: [packages/web/src/app.ts:27](), [packages/web/public/style.css:1-160](), [packages/daemon/src/surfaces:33]()

---

# Page: App Bootstrap and Shell

# App Bootstrap and Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli-tui/src/index.ts](packages/cli-tui/src/index.ts)
- [packages/web-client/src/index.ts](packages/web-client/src/index.ts)
- [packages/web-client/src/services.ts](packages/web-client/src/services.ts)
- [packages/web-client/test/locale.test.ts](packages/web-client/test/locale.test.ts)
- [packages/web-units/src/sidebar.ts](packages/web-units/src/sidebar.ts)
- [packages/web-units/test/regions.test.ts](packages/web-units/test/regions.test.ts)
- [packages/web/public/admin.html](packages/web/public/admin.html)
- [packages/web/public/index.html](packages/web/public/index.html)
- [packages/web/public/resources.html](packages/web/public/resources.html)
- [packages/web/src/client-modules/boot.ts](packages/web/src/client-modules/boot.ts)
- [packages/web/src/locale-catalog.ts](packages/web/src/locale-catalog.ts)
- [packages/web/src/locale-preference.ts](packages/web/src/locale-preference.ts)
- [packages/web/src/locales/session.ts](packages/web/src/locales/session.ts)
- [packages/web/src/navigation.ts](packages/web/src/navigation.ts)
- [packages/web/src/reconnect.ts](packages/web/src/reconnect.ts)
- [packages/web/src/shell.ts](packages/web/src/shell.ts)
- [packages/web/src/theme-boot.ts](packages/web/src/theme-boot.ts)
- [packages/web/src/turns.ts](packages/web/src/turns.ts)
- [packages/web/test/locale-preference.test.ts](packages/web/test/locale-preference.test.ts)
- [packages/web/test/reconnect.test.ts](packages/web/test/reconnect.test.ts)
- [packages/web/test/session-actions.test.ts](packages/web/test/session-actions.test.ts)
- [packages/web/test/sidebar-breakpoint.test.ts](packages/web/test/sidebar-breakpoint.test.ts)
- [packages/web/test/sidebar-region.test.ts](packages/web/test/sidebar-region.test.ts)
- [packages/web/test/skin-theme-boot.test.ts](packages/web/test/skin-theme-boot.test.ts)

</details>



## Purpose and Scope
This page details the browser client bootstrap sequence, Cordis context wiring, client module initialization, responsive sidebar shell mechanics, navigation rendering, localization preferences, and theming services within the Agnes Harness web workbench (`@agnes/web`).

---

## 1. Application Startup and `app.ts` Bootstrap

The browser client initialization begins in the web entry point and is orchestrated through `startClientModules()`. Before the React application and Cordis context trees are fully constructed, early synchronous scripts handle theme and locale initialization to prevent layout shifts or unstyled flashes (`theme-boot.ts`).

The application start routine configures underlying SDK bindings, mounts necessary DOM regions, and sets up robust event listeners for window resizing, layout toggles, and document-level accessibility attributes.

```typescript
// Core startup entry point pattern
import { Context } from '@agnes/cordis'
import { startClientModules } from './client-modules/boot.js'
```

Sources:
- `packages/web/src/client-modules/boot.ts:1-40` [packages/web/src/client-modules/boot.ts:1-40]()
- `packages/web/src/locale-preference.ts:1-39` [packages/web/src/locale-preference.ts:1-39]()

---

## 2. Client Modules and Cordis Context Tree

`startClientModules()` creates an isolated `@agnes/cordis` `Context` instance and mounts foundational host services: `AgnesClientService`, `ThemeService`, `SessionService`, `ClientResourceService`, `LocaleService`, and `CommandService`.

```mermaid
graph TD
    subgraph "Cordis Context Tree"
        Context["Context"] --> SlotReg["SlotRegistry"]
        Context --> ClientSvc["AgnesClientService"]
        Context --> ThemeSvc["ThemeService"]
        Context --> SessionSvc["SessionService"]
        Context --> ResourceSvc["ClientResourceService"]
        Context --> LocaleSvc["LocaleService"]
        Context --> CmdSvc["CommandService"]
    end

    subgraph "Host Integration"
        HostAgnes["HostAgnesClient"] --> ClientSvc
        Storage["safeThemeStorage"] --> ThemeSvc
        Storage --> LocaleSvc
    end

    Context ==> SlotReg
    ClientSvc -.-> HostAgnes
    ThemeSvc -.-> Storage
```
*(Diagram 1: Client Services Startup and Code Mapping)*

Sources:
- `packages/web/src/client-modules/boot.ts:73-166` [packages/web/src/client-modules/boot.ts:73-166]()

---

## 3. Sidebar Shell, Navigation, and Layout

The sidebar shell handles responsive transitions between a compact desktop rail (`sidebar-collapsed`) and a mobile drawer (`sidebar-open` via `MediaQueryList`). 

### Shell Bindings and Accessibility (`bindSidebar`)
`bindSidebar()` manages keyboard dismissal (`Escape`), backdrop clicks, and DOM `inert` attributes to keep hidden off-screen drawers or collapsed tracks isolated from screen readers and keyboard navigation.

```typescript
export function bindSidebar(narrow: MediaQueryList): { close(): void; dismiss(): void; dispose(): void }
```

### Session Navigation and Workspace Grouping (`renderSessionNavigation`)
Sessions are grouped by their working directory path (`cwd`) matching workspace entries. Because navigation elements undergo full reconstruction via `replaceChildren()`, expanded/collapsed group states are preserved using a module-scoped `collapsedGroups` tracking set checked against a computed `navigationSignature(state)`.

```mermaid
graph TD
    subgraph "Sidebar & Navigation Runtime"
        Bind["bindSidebar(narrow: MediaQueryList)"] --> Sync["sync() / inert Check"]
        Bind --> EventHandlers["Event Listeners (Toggle, Backdrop, ESC)"]
        
        Nav["renderSessionNavigation()"] --> Groups["Group by Workspace cwd"]
        Nav --> Sig["navigationSignature(state)"]
        Sig --> Preserve["collapsedGroups Set Preservation"]
        
        Settings["showSettingsPane(pane)"] --> Toggle["Toggle DOM & aria-current"]
    end
```
*(Diagram 2: Sidebar State and Navigation Code Entities)*

Sources:
- `packages/web/src/shell.ts:9-87` [packages/web/src/shell.ts:9-87]()
- `packages/web/src/shell.ts:99-117` [packages/web/src/shell.ts:99-117]()
- `packages/web/src/navigation.ts:52-142` [packages/web/src/navigation.ts:52-142]()
- `packages/web-units/src/sidebar.ts:107-124` [packages/web-units/src/sidebar.ts:107-124]()

---

## 4. Localization Preference and Theming

User interface language preferences and color themes are persisted through browser storage and synchronized with document-level attributes.

### Locale Management
- **`readLocalePreference()`**: Reads `agnes-locale` from storage, falling back to `'en'` on failure or invalid strings.
- **`applyDocumentLocale()`**: Updates `document.documentElement.lang`.
- **`applyLocaleText()`**: Recursively scans nodes marked with `data-i18n`, `data-i18n-aria`, `data-i18n-placeholder`, or `data-i18n-title`, translating them dynamically using the active locale catalog.
- **`webLocaleCatalog`**: Aggregates component-specific dictionaries (composer, index-shell, session, settings, timeline) under `@agnes/web`.

### Theming
The theme manager reads user persistence (`agnes-theme`), responds to `prefers-color-scheme` media query changes, and dispatches updates via `ThemeService`.

Sources:
- `packages/web/src/locale-preference.ts:1-69` [packages/web/src/locale-preference.ts:1-68]()
- `packages/web/src/locale-catalog.ts:1-43` [packages/web/src/locale-catalog.ts:1-42]()
- `packages/web/src/client-modules/boot.ts:149-165` [packages/web/src/client-modules/boot.ts:149-165]()

---

## 5. Reconnection and Runtime Resilience

The web client maintains operational robustness through automated reconnection strategies managed via client service callers and connection monitors. When websocket or BFF streaming channels drop, the client preserves uncommitted composer buffers and re-establishes session projections transparently without losing UI state.

Sources:
- `packages/web/src/client-modules/boot.ts:108-144` [packages/web/src/client-modules/boot.ts:108-144]()

---

# Page: Region Slots and DSH

# Region Slots and DSH

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/web-client/src/outlet.tsx](packages/web-client/src/outlet.tsx)
- [packages/web-client/test/web-client.test.ts](packages/web-client/test/web-client.test.ts)
- [packages/web-units/src/conversation.ts](packages/web-units/src/conversation.ts)
- [packages/web-units/src/locales/conversation.ts](packages/web-units/src/locales/conversation.ts)
- [packages/web-units/src/locales/index.ts](packages/web-units/src/locales/index.ts)
- [packages/web-units/src/locales/settings-shell.ts](packages/web-units/src/locales/settings-shell.ts)
- [packages/web-units/src/locales/sidebar.ts](packages/web-units/src/locales/sidebar.ts)
- [packages/web-units/src/locales/tool.ts](packages/web-units/src/locales/tool.ts)
- [packages/web-units/src/locales/topbar.ts](packages/web-units/src/locales/topbar.ts)
- [packages/web-units/src/settings.ts](packages/web-units/src/settings.ts)
- [packages/web-units/src/topbar.ts](packages/web-units/src/topbar.ts)
- [packages/web-units/test/composer-usage.test.ts](packages/web-units/test/composer-usage.test.ts)
- [packages/web/test/archived-settings-lifecycle.test.ts](packages/web/test/archived-settings-lifecycle.test.ts)
- [packages/web/test/conversation-dismissal.test.ts](packages/web/test/conversation-dismissal.test.ts)
- [packages/web/test/document-preview.test.ts](packages/web/test/document-preview.test.ts)
- [packages/web/test/dsh-component-support.test.ts](packages/web/test/dsh-component-support.test.ts)
- [packages/web/test/helpers/locale.ts](packages/web/test/helpers/locale.ts)
- [packages/web/test/markdown.test.ts](packages/web/test/markdown.test.ts)
- [packages/web/test/presentation.test.ts](packages/web/test/presentation.test.ts)
- [packages/web/test/region-slots.test.ts](packages/web/test/region-slots.test.ts)
- [packages/web/test/session-menu.test.ts](packages/web/test/session-menu.test.ts)
- [packages/web/test/skin-regions.test.ts](packages/web/test/skin-regions.test.ts)
- [packages/web/test/topbar-region.test.ts](packages/web/test/topbar-region.test.ts)
- [packages/web/test/usage.test.ts](packages/web/test/usage.test.ts)

</details>



## Purpose and Scope

This document specifies the technical implementation of **DSH (Dynamic Shell)** and **Region Slots** within the Agnes Workbench client architecture. Region slots provide a modular UI composition architecture across `@agnes/web-client` and `@agnes/web-units`, enabling core components and third-party extensions (plugins) to contribute, replace, or shadow user interface elements dynamically with strict lifecycle isolation, scoping, and error boundaries.

---

## 1. Slot Registry Architecture (`SlotRegistry`)

The central coordination engine for all UI extension points is `SlotRegistry`, hosted within the Cordis container environment (`[packages/web-client/test/web-client.test.ts:53-62]()`). It maintains a registry of slot definitions and entries, enforcing validation rules and change notifications.

### Slot Kinds and Scopes
- **`single`**: Replaces the built-in view entirely when a higher-priority occupant registers.
- **`chain`**: Evaluates registered selectors sequentially against an active owner or context to determine the winning component (`[packages/web-client/src/outlet.tsx:133-181]()`).
- **`keyed`**: Binds specific business keys (such as tool types or message node kinds) to specialized renderers (`[packages/web/test/dsh-component-support.test.ts:44-59]()`).

Scopes dictate whether a slot persists globally (`root`), resets on active session changes (`session`), or handles optional session contexts (`session-maybe`) (`[packages/web-client/src/outlet.tsx:99-104]()`).

```mermaid
graph TD
    subgraph "Natural Language Space: Extension Binding"
        A["Plugin Registration Request"] --> B["SlotRegistry Service"]
        B --> C["Scope Validation: root / session / session-maybe"]
        C --> D["Kind Selection: single / chain / keyed"]
        D --> E["Version Increment & Subscriber Notification"]
    end
    subgraph "Code Entity Space"
        A --> F["clientModule()"]
        F --> G["SlotRegistry.register()"]
        G --> H["SlotRegistry.entries()"]
        H --> I["SlotOutlet"]
    end
```
*Sources: `[packages/web-client/src/outlet.tsx:99-181]()`, `[packages/web-client/test/web-client.test.ts:53-127]()`*

---

## 2. Slot Outlets and React Integration (`SlotOutlet`)

React integration is mediated through `SlotsProvider` and `SlotOutlet` (`[packages/web-client/src/outlet.tsx:31-182]()`). `SlotOutlet` subscribes to registry updates using React's `useSyncExternalStore` hook, guaranteeing synchronization with dynamic module loading and session state modifications.

```mermaid
graph TD
    subgraph "Code Entity Space: Runtime Sync"
        SP["SlotsProvider"] --> RC["SlotsContext"]
        RC --> SO["SlotOutlet"]
        SO --> SES["useSyncExternalStore(registry.subscribeBatched)"]
        SO --> SES2["useSyncExternalStore(session.subscribe)"]
        SO --> SES3["useSyncExternalStore(locale.subscribe)"]
        SES --> SEL["registry.selectChain() / entries()"]
        SEL --> SEB["SlotEntryBoundary"]
    end
```
*Sources: `[packages/web-client/src/outlet.tsx:31-182]()`*

`SlotOutlet` evaluates the current session state via `SessionService` and manages incarnation counters when transitioning between session-maybe states (`[packages/web-client/src/outlet.tsx:109-121]()`). If no valid entry matches and `hideWhenEmpty` is set, it renders a collapsed container (`[packages/web-client/src/outlet.tsx:142-148]()`). Otherwise, it renders a configurable fallback element (`[packages/web-client/src/outlet.tsx:124-131]()`).

- **Sources:** `[packages/web-client/src/outlet.tsx:31-182]`, `[packages/web-client/test/web-client.test.ts:65-109]()`

---

## 3. Error Boundaries and Resilience (`SlotEntryBoundary`)

To prevent a crashing extension from taking down the entire Agnes Workbench application, each slot entry is wrapped in an isolated error boundary (`SlotEntryBoundary`) (`[packages/web-client/src/outlet.tsx:160-172]()`).

- **`abdicateOnError`**: When a plugin component throws a runtime error during rendering, the boundary catches the exception and marks the entry as abdicated (`[packages/web-client/src/outlet.tsx:61-62]()`).
- **Fallback Promotion**: The outlet automatically retires the broken occupant and yields rendering control to the next highest-priority candidate or the default built-in unit (`[packages/web-client/src/outlet.tsx:61-62]()`).

- **Sources:** `[packages/web-client/src/outlet.tsx:61-172]`

---

## 4. DSH Shell Regions and Built-in Units

The workbench UI layout is assembled from standardized DSH regions backed by slot outlets. These include:
- **Topbar Region**: Manages session title updates, operational status indicators, and connection health states via `TopbarHandle` (`[packages/web-units/src/topbar.ts:18-54]()`, `[packages/web/test/topbar-region.test.ts:21-51]()`).
- **Sidebar Region**: Houses navigation controls, channel entries, and collapsible state toggles (`[packages/web/test/region-slots.test.ts:133-154]()`).
- **Empty-State Region**: Renders initial hero prompt workspaces (`[packages/web/test/region-slots.test.ts:80-131]()`).
- **Settings Pane Region**: Provides modular panes for model accounts, plugins, MCP resources, and general appearance preferences (`[packages/web-units/src/settings.ts:12-35]()`).

- **Sources:** `[packages/web-units/src/topbar.ts:1-110]`, `[packages/web-units/src/settings.ts:1-36]`, `[packages/web/test/region-slots.test.ts:51-167]()`, `[packages/web/test/topbar-region.test.ts:1-78]()`

---

## 5. Plugin-Contributed UI (`clientModule`)

Extensions contribute custom panels and widgets by wrapping module definitions through `clientModule` (`[packages/web-client/test/web-client.test.ts:111-127]()`). 

When a plugin fiber is initialized in the Cordis container, `cctx.slots.register` automatically binds the registered UI elements to the package's lifecycle (`[packages/web-client/test/web-client.test.ts:111-127]()`). When the plugin fiber is disposed, all associated slot registrations are purged automatically, preventing memory leaks and orphaned UI states.

- **Sources:** `[packages/web-client/test/web-client.test.ts:111-152]`

---

# Page: Composer and Input Controls

# Composer and Input Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/test/acp.test.ts](packages/cli/test/acp.test.ts)
- [packages/cli/test/tui/app.test.ts](packages/cli/test/tui/app.test.ts)
- [packages/core/src/request/derive.ts](packages/core/src/request/derive.ts)
- [packages/core/src/request/user-message-images.ts](packages/core/src/request/user-message-images.ts)
- [packages/core/test/calibrate.test.ts](packages/core/test/calibrate.test.ts)
- [packages/core/test/child-remediation.test.ts](packages/core/test/child-remediation.test.ts)
- [packages/core/test/user-message-images.slow.test.ts](packages/core/test/user-message-images.slow.test.ts)
- [packages/core/test/user-message-images.test.ts](packages/core/test/user-message-images.test.ts)
- [packages/daemon/test/bin-control.test.ts](packages/daemon/test/bin-control.test.ts)
- [packages/web-units/src/composer.ts](packages/web-units/src/composer.ts)
- [packages/web-units/src/index.ts](packages/web-units/src/index.ts)
- [packages/web-units/src/locales/composer.ts](packages/web-units/src/locales/composer.ts)
- [packages/web-units/test/composer-images.test.ts](packages/web-units/test/composer-images.test.ts)
- [packages/web/src/locales/app.ts](packages/web/src/locales/app.ts)
- [packages/web/src/permission-picker.ts](packages/web/src/permission-picker.ts)
- [packages/web/test/composer-region.test.ts](packages/web/test/composer-region.test.ts)
- [packages/web/test/model-picker.test.ts](packages/web/test/model-picker.test.ts)
- [packages/web/test/permission-picker.test.ts](packages/web/test/permission-picker.test.ts)

</details>



The composer and input controls layer provides the primary user interface for authoring prompts, managing message queues, handling file and image attachments, selecting models with configurable thinking/context budgets, and controlling session permission boundaries within the Web Workbench (`@agnes/web-units` and `@agnes/web`).

---

## 1. Composer Component Architecture and State Management

The `Composer` component serves as the central text input and control hub for an active agent session. It operates via an imperative handle pattern (`ComposerHandle`) controlled through a reactive view model (`ComposerView`) and a dependency injection interface (`ComposerDependencies`).

The component manages internal state for drafts, image previews, and active attachments while delegating lifecycle mutations to host-supplied callbacks (`ComposerRegionOptions`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User Types Prompt & Pastes Files"]
    end

    subgraph "Code Entity Space"
        UserAction --> C[ComposerComponent]
        C -->|getDraft / setDraft| H[ComposerHandle]
        C -->|render| V[ComposerView]
        C -->|resize & shortcuts| D[ComposerDependencies]
        D -->|injects translations & pickers| S[ComposerRegionOptions]
    end

    style C fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style V fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style S fill:none,stroke:#000,stroke-width:1px
```

*Key interfaces:*
- `ComposerDependencies`: Defines host adapters for locale translation (`translate`), model pickers (`createModelPicker`), permission pickers (`createPermissionPicker`), usage panels (`createUsagePanel`), image downscaling (`downscaleImageFile`), and keyboard shortcut evaluation (`isSubmitShortcut`) [packages/web-units/src/composer.ts:90-124]().
- `ComposerView`: Represents the complete render state of the composer, including connection status, model picker state, permission state, pending queue items, and send/cancel button modes [packages/web-units/src/composer.ts:126-156]().
- `ComposerHandle`: Exposes imperative methods to parents for reading/restoring attachment and image blocks, managing focus, reading drafts, and triggering resizes [packages/web-units/src/composer.ts:158-170]().

Sources:
- `packages/web-units/src/composer.ts` [packages/web-units/src/composer.ts:19-170]()
- `packages/web/test/composer-region.test.ts` [packages/web/test/composer-region.test.ts:66-128]()

---

## 2. Attachments, Image Validation, and Downscaling

User inputs may include files and images. The system enforces strict security and size boundaries before attachments enter the durable session inbox or are submitted to model providers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Paste["User Pastes Image / File"]
    end

    subgraph "Code Entity Space"
        Paste --> Downscale[downscaleImageFile]
        Downscale --> Decode[decodeSafeImageBytes]
        Decode --> Val[validateUserAttachments]
        Val --> Check{Within Limits?}
        Check -->|Yes| Enqueue[session.enqueue]
        Check -->|No| Err[attachmentErrorNotice]
    end

    style Paste fill:none,stroke:#000,stroke-width:1px
    style Downscale fill:none,stroke:#000,stroke-width:1px
    style Decode fill:none,stroke:#000,stroke-width:1px
    style Val fill:none,stroke:#000,stroke-width:1px
    style Check fill:none,stroke:#000,stroke-width:1px
    style Enqueue fill:none,stroke:#000,stroke-width:1px
    style Err fill:none,stroke:#000,stroke-width:1px
```

*Processing details:*
- **Image Policy & Downscaling**: The host evaluates images against `userImagePolicy` [packages/web-units/src/composer.ts:112](). Oversized images or those exceeding maximum dimensions undergo canvas-based downscaling via `downscaleImageFile` [packages/web-units/test/composer-images.test.ts:189]().
- **Byte and Count Constraints**: Constants such as `USER_MESSAGE_ATTACHMENT_LIMITS` and `USER_MESSAGE_IMAGE_LIMITS` cap individual and aggregate sizes (e.g., max aggregate payload of 100 MiB) [packages/web-units/src/composer.ts:25-28]().
- **Validation**: Incoming attachments are decoded safely via `decodeSafeImageBytes` and `validateUserAttachments` to reject malformed Base64 payload data or illegal MIME types [packages/core/test/user-message-images.test.ts:46-56]().

Sources:
- `packages/web-units/src/composer.ts` [packages/web-units/src/composer.ts:21-28]()
- `packages/web-units/test/composer-images.test.ts` [packages/web-units/test/composer-images.test.ts:137-201]()
- `packages/core/test/user-message-images.test.ts` [packages/core/test/user-message-images.test.ts:46-56]()

---

## 3. Message Queue and Submit Controls

When a session is busy processing a turn, user inputs can be queued rather than dropped. The composer handles queue presentation through `ComposerView['queue']`.

- **Queue Item Operations**: Queued items (`UIPendingInput`) can be explicitly sent immediately (`onSendNow`) by interrupting the current turn, or deleted from the queue (`onRemoveQueued`) [packages/web-units/src/composer.ts:143-150, 182-183]().
- **Localization Catalog**: Localized strings for queue counters, sending status, and removal prompts are maintained in the web-units locale dictionary [packages/web-units/src/locales/composer.ts:19-29]().

Sources:
- `packages/web-units/src/composer.ts` [packages/web-units/src/composer.ts:143-150]()
- `packages/web-units/src/locales/composer.ts` [packages/web-units/src/locales/composer.ts:19-29]()

---

## 4. Model Picker and Permission Picker

Model selection and execution permissions are managed via specialized popover pickers tied to trigger elements in the composer shell.

### Model Picker
The model picker provides access to available provider routes and model records. It supports optional configuration parameters:
- `ModelPickerOption`: Identifies model routes, IDs, and thinking level mappings [packages/web-units/src/composer.ts:52-58]().
- `ModelPickerSettings`: Exposes current thinking level, context window allocation, and capacity ceilings [packages/web-units/src/composer.ts:59-66]().

### Permission Picker
The permission picker controls the autonomy and access boundary of the session. The supported permission modes are defined in `PermissionMode`:
- `view`: Read-only execution mode.
- `workspace`: Changes are restricted within the target workspace directory [packages/web/src/permission-picker.ts:5]().
- `full`: Full execution capability (YOLO mode enabled when selected) [packages/web/src/permission-picker.ts:49-51]().

```mermaid
graph TD
    subgraph "Permission Selection Flow"
        Trigger["Permission Trigger Button"] -->|Click| Popover["Permission Popover Listbox"]
        Popover -->|Select Mode| ModeCheck{PermissionMode}
        ModeCheck -->|view| V[View Only]
        ModeCheck -->|workspace| W[Workspace Bound]
        ModeCheck -->|full| F[Full Access / YOLO]
        V & W & F --> Callback[options.onSelect]
    end

    style Trigger fill:none,stroke:#000,stroke-width:1px
    style Popover fill:none,stroke:#000,stroke-width:1px
    style ModeCheck fill:none,stroke:#000,stroke-width:1px
    style V fill:none,stroke:#000,stroke-width:1px
    style W fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style Callback fill:none,stroke:#000,stroke-width:1px
```

Sources:
- `packages/web-units/src/composer.ts` [packages/web-units/src/composer.ts:52-87]()
- `packages/web/src/permission-picker.ts` [packages/web/src/permission-picker.ts:5-57]()
- `packages/web/test/model-picker.test.ts` [packages/web/test/model-picker.test.ts:166-175]()

---

# Page: Timeline and Conversation Rendering

# Timeline and Conversation Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli-tui/src/commands.ts](packages/cli-tui/src/commands.ts)
- [packages/cli/test/build-local-web.test.ts](packages/cli/test/build-local-web.test.ts)
- [packages/cli/tools/build-local.ts](packages/cli/tools/build-local.ts)
- [packages/web-ui/package.json](packages/web-ui/package.json)
- [packages/web-ui/src/assistant-ui-vendor.ts](packages/web-ui/src/assistant-ui-vendor.ts)
- [packages/web-ui/src/conversation/cost-format.ts](packages/web-ui/src/conversation/cost-format.ts)
- [packages/web-ui/src/conversation/cost.tsx](packages/web-ui/src/conversation/cost.tsx)
- [packages/web-ui/src/conversation/document-preview.tsx](packages/web-ui/src/conversation/document-preview.tsx)
- [packages/web-ui/src/conversation/markdown.tsx](packages/web-ui/src/conversation/markdown.tsx)
- [packages/web-ui/src/conversation/messages.css](packages/web-ui/src/conversation/messages.css)
- [packages/web-ui/src/conversation/messages.tsx](packages/web-ui/src/conversation/messages.tsx)
- [packages/web-ui/src/conversation/runtime.ts](packages/web-ui/src/conversation/runtime.ts)
- [packages/web-ui/src/conversation/tailwind.css](packages/web-ui/src/conversation/tailwind.css)
- [packages/web-ui/src/conversation/turn-actions.tsx](packages/web-ui/src/conversation/turn-actions.tsx)
- [packages/web-ui/src/conversation/usage.tsx](packages/web-ui/src/conversation/usage.tsx)
- [packages/web-ui/src/locales/conversation.ts](packages/web-ui/src/locales/conversation.ts)
- [packages/web-ui/src/locales/index.ts](packages/web-ui/src/locales/index.ts)
- [packages/web-ui/src/ui-locale.ts](packages/web-ui/src/ui-locale.ts)
- [packages/web-ui/test/conversation-messages.test.ts](packages/web-ui/test/conversation-messages.test.ts)
- [packages/web-ui/test/conversation-runtime.test.ts](packages/web-ui/test/conversation-runtime.test.ts)
- [packages/web-units/src/conversation/tool-card.ts](packages/web-units/src/conversation/tool-card.ts)
- [packages/web/src/conversation-message-adapter.tsx](packages/web/src/conversation-message-adapter.tsx)
- [packages/web/src/document-preview.ts](packages/web/src/document-preview.ts)
- [packages/web/src/locales/composer.ts](packages/web/src/locales/composer.ts)
- [packages/web/src/locales/timeline.ts](packages/web/src/locales/timeline.ts)
- [packages/web/src/timeline.ts](packages/web/src/timeline.ts)
- [packages/web/test/conversation-assets-build.test.ts](packages/web/test/conversation-assets-build.test.ts)
- [packages/web/test/timeline.test.ts](packages/web/test/timeline.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page details the implementation of the timeline renderer, stream fingerprinting optimizations, sticky scrolling behavior, conversation React adapters (`assistant-ui` bindings), Markdown processing pipelines, and cost/usage accounting mechanisms within the Agnes Web Workbench (`packages/web` and `packages/web-ui`).

---

## 1. Timeline Renderer and Entry Lifecycle

The timeline subsystem is responsible for projecting lists of `UINode` and `UITurn` protocol objects into interactive DOM elements or embedded React components [packages/web/src/timeline.ts:1-44](). The core entry point is `createTimelineRenderer`, which manages transcript DOM elements, scroll containers, localizations, and dynamic slot outlet bindings [packages/web/src/timeline.ts:21-33]().

```mermaid
graph TD
    A["TimelineRenderInput"] --> B["createTimelineRenderer"]
    B --> C["fingerprintNode"]
    C --> D{"EntryExists?"}
    D -- Yes --> E["entry.update(node)"]
    D -- No --> F["createElement / mountSlotCard"]
    E --> G["TranscriptDOM"]
    F --> G

    sub5["Sources: packages/web/src/timeline.ts:21-44"]
    style sub5 fill:none,stroke:none
```
Sources: [packages/web/src/timeline.ts:21-44]()

Each rendered row is encapsulated inside an `Entry` lifecycle object that handles node mutations, DOM updates, thoughts rehoming, and teardown [packages/web/src/timeline.ts:51-65]().

Sources: [packages/web/src/timeline.ts:21-65]()

---

## 2. Fingerprinting and Stream Optimization

During high-frequency streaming updates (e.g., streaming assistant responses, incremental tool arguments, or partial cost accumulation), full DOM re-renders would cause severe performance degradation and reset text selections [packages/web/src/timeline.ts:115-122](). 

To prevent redundant allocations, the timeline employs a lightweight fingerprinting algorithm (`fingerprint`) that samples node states [packages/web/src/timeline.ts:124-162](). Rather than hashing complete multi-megabyte string payloads, it inspects node type, identifier, state flags, and a constant-size tail slice (`FINGERPRINT_TAIL = 64`) of text fields [packages/web/src/timeline.ts:120-123]().

```mermaid
graph TD
    A["UINodeInput"] --> B["fingerprint"]
    B --> C{"NodeKind"}
    C -- "user" --> D["sampledPartText + ImageMeta"]
    C -- "assistant" --> E["sampledThinking + sampledText + streamingFlag"]
    C -- "tool" --> F["status + summary + sampledArgs + sampledResult"]
    C -- "approval" --> G["state + decisionVerdict"]
    
    sub6["Sources: packages/web/src/timeline.ts:124-162"]
    style sub6 fill:none,stroke:none
```
Sources: [packages/web/src/timeline.ts:124-162]()

Text node updates [packages/web/src/timeline.ts:165-170]() use precise DOM mutation APIs (`Text#appendData` or `Text#replaceData`) to ensure user selections remain locked to the active node during stream growth [packages/web/src/timeline.ts:164-164]().

Sources: [packages/web/src/timeline.ts:115-170]()

---

## 3. Conversation React Adapter and assistant-ui Integration

Advanced conversation layouts leverage `@assistant-ui/react` bindings via `packages/web-ui/src/conversation/messages.tsx` [packages/web-ui/src/conversation/messages.tsx:1-3](). This bridges Agnes core event structures to rich UI components.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      NL_User["User Question & Image Attachments"]
      NL_Assistant["Assistant Reasoning & Text Generation"]
      NL_Tool["Tool Execution & Status"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      MessagesComp["ConversationMessages (messages.tsx)"]
      ToolCardComp["createConversationToolCard (tool-card.ts)"]
      RuntimeStore["ConversationProjectionStore (runtime.ts)"]
    end

    NL_User --> RuntimeStore
    NL_Assistant --> RuntimeStore
    NL_Tool --> RuntimeStore
    RuntimeStore --> MessagesComp
    MessagesComp --> ToolCardComp

    sub7["Sources: packages/web-ui/src/conversation/messages.tsx:1-50, packages/web-units/src/conversation/tool-card.ts:38-94"]
    style sub7 fill:none,stroke:none
```
Sources: [packages/web-ui/src/conversation/messages.tsx:1-50](), [packages/web-units/src/conversation/tool-card.ts:38-94]()

Tool executions are wrapped in `createConversationToolCard`, synchronizing execution status, arguments, and outcomes [packages/web-units/src/conversation/tool-card.ts:38-94]() while supporting accessible ARIA labels [packages/web-units/src/conversation/tool-card.ts:58-65]() and lifecycle unmounting via microtask queues [packages/web-units/src/conversation/tool-card.ts:87-92]().

Sources: [packages/web-units/src/conversation/tool-card.ts:38-94]()

---

## 4. Markdown Parsing, Reveal Engine, and Policy

Markdown text rendering is handled by `ConversationMarkdown` [packages/web-ui/src/conversation/markdown.tsx:163-173](), built atop `@ant-design/x-markdown` [packages/web-ui/src/conversation/markdown.tsx:1-3]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      MarkdownText["Raw Markdown Stream / Code Blocks"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      MarkdownComp["ConversationMarkdown (markdown.tsx)"]
      PolicyModule["protectEscapedMarkdownTags (markdown-policy.js)"]
      CodeBlockComp["CodeBlock (markdown.tsx)"]
    end

    MarkdownText --> PolicyModule
    PolicyModule --> MarkdownComp
    MarkdownComp --> CodeBlockComp

    sub8["Sources: packages/web-ui/src/conversation/markdown.tsx:87-173"]
    style sub8 fill:none,stroke:none
```
Sources: [packages/web-ui/src/conversation/markdown.tsx:87-173]()

Key features of the Markdown pipeline include:
* **Escaped Tag Protection**: Unsafe or malformed tags are sanitized using `protectEscapedMarkdownTags` [packages/web-ui/src/conversation/markdown.tsx:184-184]().
* **Code Blocks with Copybars**: `CodeBlock` provides language detection [packages/web-ui/src/conversation/markdown.tsx:90-94](), localized copy buttons [packages/web-ui/src/conversation/markdown.tsx:124-137](), and temporary success/failure state management [packages/web-ui/src/conversation/markdown.tsx:98-118]().
* **Horizontal Table Scrolling**: Tables are wrapped in focusable elements (`TableScroll`) to accommodate wide code outputs or datasets [packages/web-ui/src/conversation/markdown.tsx:153-161]().

Sources: [packages/web-ui/src/conversation/markdown.tsx:87-194]()

---

## 5. Cost Breakdown and Context Usage Accounting

Cost and usage visualization components (`ConversationCost` [packages/web-ui/src/conversation/cost.tsx]() and usage summaries [packages/web-ui/src/conversation/usage.tsx]()) provide transparency into token consumption, billing sources (gateway vs. estimated), and context windows [packages/web-ui/src/locales/conversation.ts:73-119]().

```
| Metric Category | Local Localization Keys | Description |
|-----------------|-------------------------|-------------|
| Token Input     | `cost.summary.input`, `cost.rows.tokensInNoCache` | Input token count excluding cache reads |
| Token Output    | `cost.summary.output`, `cost.rows.tokensOutReasoning` | Output tokens including reasoning sub-tokens |
| Cache Operations| `cost.rows.cacheRead`, `cost.rows.cacheWrite` | Prompt caching effectiveness metrics |
| Billing & USD   | `cost.billing.usd`, `cost.rows.usd` | Calculated cost or credit deduction |
```
Sources: [packages/web-ui/src/locales/conversation.ts:73-102]()

Sources: [packages/web-ui/src/locales/conversation.ts:73-119]()

---

# Page: Settings, Appearance and Skins

# Settings, Appearance and Skins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/develop/skins.md](docs/develop/skins.md)
- [docs/develop/skins.zh-CN.md](docs/develop/skins.zh-CN.md)
- [packages/daemon/src/packages/handler.ts](packages/daemon/src/packages/handler.ts)
- [packages/daemon/test/package-admin-control-plane.test.ts](packages/daemon/test/package-admin-control-plane.test.ts)
- [packages/web-ui/src/confirm.ts](packages/web-ui/src/confirm.ts)
- [packages/web-ui/src/popover.ts](packages/web-ui/src/popover.ts)
- [packages/web-ui/src/select-picker.ts](packages/web-ui/src/select-picker.ts)
- [packages/web-ui/src/settings-account-dialog.tsx](packages/web-ui/src/settings-account-dialog.tsx)
- [packages/web-ui/src/settings-accounts.tsx](packages/web-ui/src/settings-accounts.tsx)
- [packages/web-ui/src/settings-model-pane.tsx](packages/web-ui/src/settings-model-pane.tsx)
- [packages/web/src/appearance.ts](packages/web/src/appearance.ts)
- [packages/web/src/client-modules/reconcile.ts](packages/web/src/client-modules/reconcile.ts)
- [packages/web/src/session-title.ts](packages/web/src/session-title.ts)
- [packages/web/src/workspace-picker.ts](packages/web/src/workspace-picker.ts)
- [packages/web/test/appearance.test.ts](packages/web/test/appearance.test.ts)
- [packages/web/test/client-modules.runtime-status.test.ts](packages/web/test/client-modules.runtime-status.test.ts)
- [packages/web/test/settings-react.test.ts](packages/web/test/settings-react.test.ts)

</details>



This page covers the architecture and implementation of the Agnes Web Workbench settings controller, model provider account management panes, appearance and theme binding, localized preferences, and the data-only skin packaging subsystem.

---

## 1. Settings Controller, Panes, and Dialogs

The settings interface is structured around dedicated panes and modal dialogs that allow operators to configure AI provider accounts, credentials, UI scaling, and extension plugins.

### Component Structure & Management
- **`SettingsModelPane`**: Defined in `[packages/web-ui/src/settings-model-pane.tsx:5-48]()`, this component provides the container for model settings, provider account listings, and configuration slots (`beforeAccounts`, `afterAccounts`).
- **`SettingsAccounts`**: Implemented in `[packages/web-ui/src/settings-accounts.tsx:22-108]`, this renderer maps over stored account configurations (`ConfigAccount`), calculating connection health indicators via `accountStatus` (`[packages/web-ui/src/settings-accounts.tsx:17-20]()`), default state flags, and actions (`enable`, `disable`, `default`, `remove`, `edit`).
- **`SettingsAccountDialog`**: Defined in `[packages/web-ui/src/settings-account-dialog.tsx:6-108]`, this modal dialog (`<dialog data-agnes-region="dialog">`) encapsulates inputs for account names, provider choices, base URLs, secure API keys, and validation/thinking configuration fields.
- **`SelectPicker`**: Implemented in `[packages/web-ui/src/select-picker.ts:16-249]`, `createSelectPicker` intercepts native `<select>` elements, transforming them into accessible comboboxes with keyboard listbox navigation (`[packages/web-ui/src/select-picker.ts:143-150]()`) and viewport-clamped popover positioning via `positionPopover` (`[packages/web-ui/src/popover.ts:31-73]()`).
- **`ConfirmController`**: Implemented in `[packages/web-ui/src/confirm.ts:36-97]`, this controller manages modal confirmation workflows for destructive actions across admin panels, supporting custom structured facts rendering and focus restoration.

```mermaid
graph TD
    A["SettingsModelPane"] -->|Renders| B["SettingsAccounts"]
    A -->|Triggers| C["SettingsAccountDialog"]
    B -->|Calls| D["onEdit / onAction"]
    C -->|Uses| E["createSelectPicker"]
    E -->|Positions via| F["positionPopover"]
    
    sub: "Code Entity Space"
    style A stroke:#333,stroke-width:2px
    style B stroke:#333,stroke-width:2px
    style C stroke:#333,stroke-width:2px
    style E stroke:#333,stroke-width:2px
    style F stroke:#333,stroke-width:2px
```

Sources: `[packages/web-ui/src/settings-model-pane.tsx:5-48]()`, `[packages/web-ui/src/settings-accounts.tsx:17-108]`, `[packages/web-ui/src/settings-account-dialog.tsx:6-108]`, `[packages/web-ui/src/select-picker.ts:16-249]`, `[packages/web-ui/src/popover.ts:31-73]`, `[packages/web-ui/src/confirm.ts:36-97]()`.

---

## 2. Appearance and Theme Controller

The appearance subsystem manages user preferences for visual themes (`system`, `light`, `dark`), font scaling (`small`, `normal`, `large`), and UI locales, keeping state synchronized between local storage and DOM element attributes.

### Implementation and Binding
- **`bindAppearance`**: Located in `[packages/web/src/appearance.ts:43-95]`, this function wires DOM input elements (`input[name="agnes-theme"]`, `input[name="agnes-font-scale"]`, `input[name="agnes-locale"]`) to persistence storage.
- **Theme Resolution**: Changes to theme radio inputs immediately invoke `writeThemePreference` and `applyTheme`, dispatching a custom `agnes:theme-changed` event to notify other modules (`[packages/web/src/appearance.ts:70-74]()`).
- **Font Scaling & Localization**: Font scale adjustments apply scaling classes via `writeFontScale` and `applyFontScale` (`[packages/web/src/appearance.ts:77-83]()`), while locale inputs trigger dynamic text replacement via `applyLocaleText` (`[packages/web/src/appearance.ts:85-91]()`).
- **Fault Tolerance**: Storage write failures (e.g., `QuotaExceededError`) do not roll back active visual states or throw errors, ensuring transient persistence issues do not degrade runtime UX (`[packages/web/test/appearance.test.ts:117-127]()`).

Sources: `[packages/web/src/appearance.ts:21-95]()`, `[packages/web/test/appearance.test.ts:51-149]()`.

---

## 3. Skin Packages and Styling Architecture

Skins allow operators to customize the look and feel of the Agnes Web workbench and admin surfaces without executing arbitrary code (`[docs/develop/skins.md:7-8]()`).

### Skin Package Contracts
- **Data-Only Constraint**: Skin packages consist solely of stylesheets, asset files (`.woff2`, images), and optional semantic token overrides (`[docs/develop/skins.md:7-8]()`).
- **Region Hooks**: Skins rely exclusively on stable versioned CSS selector hooks (`[data-agnes-region="app"]`, `[data-agnes-region="composer"]`, `[data-agnes-region="icon"]`, etc.) rather than volatile internal classes or IDs (`[docs/develop/skins.md:47-89]()`).
- **Specificity & Cascade**: Skin stylesheets are injected via `adoptedStyleSheets` after document styles. Base component surface styles target `data-agnes-region` selectors with specificity `(0,1,0)`, ensuring skin rules take precedence cleanly without requiring `!important` declarations (`[docs/develop/skins.md:139-141]()`).
- **Skin Selection Controller**: `bindSkinGroup` (`[packages/web/src/appearance.ts:187-245]`) manages the skin radio list, rendering error states with retry options when installed package lists fail to load.

```mermaid
graph TD
    A["bindSkinGroup"] -->|Reads cache| B["readSkinCache"]
    A -->|Fetches inventory| C["options.list"]
    C -->|Returns skins| D["SkinOption[]"]
    D -->|Renders via| E["skinOptions"]
    E -->|Selects skin| F["options.select"]
    F -->|Applies CSS| G["adoptedStyleSheets"]

    sub: "Code Entity Space"
    style A stroke:#333,stroke-width:2px
    style B stroke:#333,stroke-width:2px
    style C stroke:#333,stroke-width:2px
    style E stroke:#333,stroke-width:2px
    style F stroke:#333,stroke-width:2px
    style G stroke:#333,stroke-width:2px
```

Sources: `[packages/web/src/appearance.ts:97-244]()`, `[docs/develop/skins.md:7-157]()`, `[packages/daemon/src/packages/handler.ts:12-19]()`.

---

# Page: Trace Panel and Diagnostics

# Trace Panel and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/web-ui/src/diagnostics-dialog.tsx](packages/web-ui/src/diagnostics-dialog.tsx)
- [packages/web-units/package.json](packages/web-units/package.json)
- [packages/web-units/src/diagnostics-locale.ts](packages/web-units/src/diagnostics-locale.ts)
- [packages/web-units/src/diagnostics-viewer.ts](packages/web-units/src/diagnostics-viewer.ts)
- [packages/web-units/src/trace-hierarchy.ts](packages/web-units/src/trace-hierarchy.ts)
- [packages/web-units/src/trace-locale.ts](packages/web-units/src/trace-locale.ts)
- [packages/web-units/src/trace-request-metrics.ts](packages/web-units/src/trace-request-metrics.ts)
- [packages/web-units/src/trace-timeline-density.ts](packages/web-units/src/trace-timeline-density.ts)
- [packages/web-units/src/trace-virtual-window.ts](packages/web-units/src/trace-virtual-window.ts)
- [packages/web-units/src/trace.ts](packages/web-units/src/trace.ts)
- [packages/web-units/test/diagnostics-viewer.test.ts](packages/web-units/test/diagnostics-viewer.test.ts)
- [packages/web-units/test/trace-hierarchy.test.ts](packages/web-units/test/trace-hierarchy.test.ts)
- [packages/web-units/test/trace-request-metrics.test.ts](packages/web-units/test/trace-request-metrics.test.ts)
- [packages/web-units/test/trace-timeline-density.test.ts](packages/web-units/test/trace-timeline-density.test.ts)
- [packages/web-units/test/trace-virtual-window.test.ts](packages/web-units/test/trace-virtual-window.test.ts)
- [packages/web/src/diagnostics-bundle.ts](packages/web/src/diagnostics-bundle.ts)
- [packages/web/src/diagnostics-dialog.ts](packages/web/src/diagnostics-dialog.ts)
- [packages/web/src/diagnostics-redact.ts](packages/web/src/diagnostics-redact.ts)
- [packages/web/src/locales/computer-use.ts](packages/web/src/locales/computer-use.ts)
- [packages/web/test/diagnostics-bundle.test.ts](packages/web/test/diagnostics-bundle.test.ts)
- [packages/web/test/diagnostics-dialog.test.ts](packages/web/test/diagnostics-dialog.test.ts)
- [packages/web/test/diagnostics-redact.test.ts](packages/web/test/diagnostics-redact.test.ts)
- [packages/web/test/trace-panel.test.ts](packages/web/test/trace-panel.test.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of the Trace Panel and Diagnostics systems in Agnes Harness (`@agnes/web` and `@agnes/web-units`). It covers trace hierarchy flattening, virtual window rendering, model-call metric computations, diagnostics bundle collection, privacy/secrets redaction rules, and the interactive diagnostics dialog.

---

## 1. Trace Panel Architecture and Hierarchy

The Trace Panel provides a structured, multi-pane view of conversation turns, model generation spans, tool executions, and step states. It exposes an imperative control interface (`TraceHandle`) and renders rows using `TraceRow` objects [packages/web-units/src/trace.ts:58-103]().

The trace viewer relies on hierarchy builders (`buildTraceToolHierarchy`) to collapse or expand nested tool calls and filter hidden elements [packages/web-units/src/trace.ts:17]().

```mermaid
graph TD
  sub0["Natural Language Space: Trace Panel Component"]
  sub1["Code Entity Space: trace.ts & Hierarchy"]
  
  TracePanelUI["Trace Panel UI Shell"] --> TraceHandleDef["TraceHandle Renderer<br/>packages/web-units/src/trace.ts:60"]
  TraceHandleDef --> HierarchyEngine["buildTraceToolHierarchy<br/>packages/web-units/src/trace-hierarchy.ts:1"]
  HierarchyEngine --> TraceRowData["TraceRow Projection<br/>packages/web-units/src/trace.ts:82"]

  style TracePanelUI fill:#fff,stroke:#333,stroke-width:2px
  style TraceHandleDef fill:#fff,stroke:#333,stroke-width:2px
  style HierarchyEngine fill:#fff,stroke:#333,stroke-width:2px
  style TraceRowData fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [packages/web-units/src/trace.ts:58-103](), [packages/web-units/src/trace.ts:17]()*.

---

## 2. Virtual Windowing and Request Metrics

To handle large conversation transcripts efficiently, the trace panel implements virtual windowing (`getTraceVirtualWindow`, `buildTraceVirtualLayout`) and computes performance/token metrics (`buildTraceRequestMetrics`) [packages/web-units/src/trace.ts:26-33]().

`buildTraceRequestMetrics` maps ledger-backed usage events (`UITurnCall`) to physical spans (`UISpan`), correlating request start orders, token consumption, first-token latency (`ttftMs`), and cumulative wall time [packages/web-units/src/trace-request-metrics.ts:128-153]().

```mermaid
graph TD
  sub0["Natural Language Space: Virtual Layout & Metrics"]
  sub1["Code Entity Space: trace-virtual-window.ts & trace-request-metrics.ts"]

  TurnsInput["UITurn[] / UISpan[] List"] --> MetricBuilder["buildTraceRequestMetrics<br/>packages/web-units/src/trace-request-metrics.ts:128"]
  MetricBuilder --> TokenMetrics["TraceTokenMetrics Calculation<br/>packages/web-units/src/trace-request-metrics.ts:56"]
  
  TurnsInput --> VirtualLayout["buildTraceVirtualLayout<br/>packages/web-units/src/trace-virtual-window.ts:1"]
  VirtualLayout --> VirtualWindow["getTraceVirtualWindow<br/>packages/web-units/src/trace-virtual-window.ts:29"]

  style TurnsInput fill:#fff,stroke:#333,stroke-width:2px
  style MetricBuilder fill:#fff,stroke:#333,stroke-width:2px
  style TokenMetrics fill:#fff,stroke:#333,stroke-width:2px
  style VirtualLayout fill:#fff,stroke:#333,stroke-width:2px
  style VirtualWindow fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [packages/web-units/src/trace.ts:25-33](), [packages/web-units/src/trace-request-metrics.ts:128-153]()*.

---

## 3. Diagnostics Bundle Collection and Packaging

The diagnostics subsystem packages runtime states, event ledgers, and logs into a downloadable ZIP archive via `collectDiagnostics` [packages/web/src/diagnostics-bundle.ts:136]().

Operations are bounded by strict safety limits (`DIAGNOSTICS_LIMITS`), including maximum ZIP sizes, ledger bytes, and RPC timeouts [packages/web/src/diagnostics-bundle.ts:38-45]().

```mermaid
graph TD
  sub0["Natural Language Space: Diagnostics Collection"]
  sub1["Code Entity Space: diagnostics-bundle.ts"]

  TriggerCollect["collectDiagnostics<br/>packages/web/src/diagnostics-bundle.ts:136"] --> LimitsCheck["Enforce DIAGNOSTICS_LIMITS<br/>packages/web/src/diagnostics-bundle.ts:38"]
  LimitsCheck --> LedgerPaging["Paging Ledger Events<br/>packages/web/test/diagnostics-bundle.test.ts:150"]
  LedgerPaging --> ArtifactCollector["collectArtifacts<br/>packages/web/src/diagnostics-bundle.ts:107"]
  ArtifactCollector --> ZipBuilder["buildZip Archive Assembly<br/>packages/web-units/src/diagnostics-zip.ts:1"]

  style TriggerCollect fill:#fff,stroke:#333,stroke-width:2px
  style LimitsCheck fill:#fff,stroke:#333,stroke-width:2px
  style LedgerPaging fill:#fff,stroke:#333,stroke-width:2px
  style ArtifactCollector fill:#fff,stroke:#333,stroke-width:2px
  style ZipBuilder fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [packages/web/src/diagnostics-bundle.ts:38-45](), [packages/web/src/diagnostics-bundle.ts:107-134](), [packages/web/src/diagnostics-bundle.ts:136-170]()*.

---

## 4. Privacy and Secrets Redaction

To prevent sensitive credentials from leaking into support bundles, `redactDiagnosticText` and `redactSecretField` process all text strings and structured fields prior to archive generation [packages/web/src/diagnostics-redact.ts:100-124]().

The regex rules (`EXTRA`) apply strict lookbehind assertions bounded to 16 characters for token/key assignments, avoiding exponential backtracking while catching bearer tokens, private keys, API keys (`AIza...`), and Slack tokens (`xox...`) [packages/web/src/diagnostics-redact.ts:44-63]().

```mermaid
graph TD
  sub0["Natural Language Space: Privacy & Redaction Engine"]
  sub1["Code Entity Space: diagnostics-redact.ts"]

  RawInput["Raw Text / Diagnostic Field"] --> RedactText["redactDiagnosticText<br/>packages/web/src/diagnostics-redact.ts:100"]
  RedactText --> BasePrivacy["Base Privacy Waterfall<br/>packages/web/src/diagnostics-redact.ts:65"]
  BasePrivacy --> ExtraLookbehinds["EXTRA Lookbehind Rules<br/>packages/web/src/diagnostics-redact.ts:44"]
  ExtraLookbehinds --> UrlStripper["stripUrlSecrets<br/>packages/web/src/diagnostics-redact.ts:86"]
  UrlStripper --> RedactedOutput["Sanitized Output String"]

  style RawInput fill:#fff,stroke:#333,stroke-width:2px
  style RedactText fill:#fff,stroke:#333,stroke-width:2px
  style BasePrivacy fill:#fff,stroke:#333,stroke-width:2px
  style ExtraLookbehinds fill:#fff,stroke:#333,stroke-width:2px
  style UrlStripper fill:#fff,stroke:#333,stroke-width:2px
  style RedactedOutput fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [packages/web/src/diagnostics-redact.ts:44-63](), [packages/web/src/diagnostics-redact.ts:86-93](), [packages/web/src/diagnostics-redact.ts:100-106]()*.

---

## 5. Diagnostics Dialog and Export Workflow

The interactive diagnostic workflow is managed by `createDiagnosticsDialog`, driving an Ant Design view state machine from `menu` -> `share` -> `generating` -> `ready` -> `saved` [packages/web/src/diagnostics-dialog.ts:103]().

The resulting ZIP archive includes an embedded offline viewer generated via `escapeBundleJson`, ensuring safe HTML script injection protection and standalone inspection of conversation trees and logs [packages/web-units/src/diagnostics-viewer.ts:16-21]().

```mermaid
graph TD
  sub0["Natural Language Space: Diagnostics Dialog Workflow"]
  sub1["Code Entity Space: diagnostics-dialog.ts & diagnostics-viewer.ts"]

  UserAction["User Problem Report Click"] --> DialogInit["createDiagnosticsDialog<br/>packages/web/src/diagnostics-dialog.ts:103"]
  DialogInit --> ShareStep["Configure Include Options<br/>packages/web/src/diagnostics-dialog.ts:184"]
  ShareStep --> GenerateStep["Collect & Package Data<br/>packages/web/src/diagnostics-dialog.ts:188"]
  GenerateStep --> SaveWorkflow["saveZip File Picker / Blob Download<br/>packages/web/src/diagnostics-dialog.ts:63"]
  SaveWorkflow --> OfflineViewer["escapeBundleJson HTML Viewer<br/>packages/web-units/src/diagnostics-viewer.ts:16"]

  style UserAction fill:#fff,stroke:#333,stroke-width:2px
  style DialogInit fill:#fff,stroke:#333,stroke-width:2px
  style ShareStep fill:#fff,stroke:#333,stroke-width:2px
  style GenerateStep fill:#fff,stroke:#333,stroke-width:2px
  style SaveWorkflow fill:#fff,stroke:#333,stroke-width:2px
  style OfflineViewer fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [packages/web/src/diagnostics-dialog.ts:63-101](), [packages/web/src/diagnostics-dialog.ts:103-144](), [packages/web-units/src/diagnostics-viewer.ts:16-21]()*.

---

# Page: Web UI Component Library and Build

# Web UI Component Library and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/develop/contributing.md](docs/develop/contributing.md)
- [docs/develop/contributing.zh-CN.md](docs/develop/contributing.zh-CN.md)
- [packages/cli/launch/web-command.ts](packages/cli/launch/web-command.ts)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/tools/web-local.ts](packages/cli/tools/web-local.ts)
- [packages/web-server/src/server.ts](packages/web-server/src/server.ts)
- [packages/web-ui/src/index.ts](packages/web-ui/src/index.ts)
- [packages/web-ui/src/ui/REGISTRY.md](packages/web-ui/src/ui/REGISTRY.md)
- [packages/web-ui/src/ui/notification.tsx](packages/web-ui/src/ui/notification.tsx)
- [packages/web-ui/src/ui/tooltip.tsx](packages/web-ui/src/ui/tooltip.tsx)
- [packages/web-ui/test/notification.test.tsx](packages/web-ui/test/notification.test.tsx)
- [packages/web-ui/test/ui.test.ts](packages/web-ui/test/ui.test.ts)
- [packages/web/README.md](packages/web/README.md)
- [packages/web/package.json](packages/web/package.json)
- [packages/web/tools/build.ts](packages/web/tools/build.ts)
- [packages/web/tools/dev.ts](packages/web/tools/dev.ts)

</details>



This page details the implementation and architecture of the Agnes Harness Web UI component system (`@agnes/web-ui`), the local development watcher (`@agnes/web/dev`), the production builder (`@agnes/web/tools/build.ts`), and the embedded HTTP server (`@agnes/web-server`). It covers primitive registries, design system lines (A-Line and C-Line), asset partitioning, and build pipeline choreography.

---

## 1. `@agnes/web-ui` Registry and Primitives

The `@agnes/web-ui` package exposes a curated set of React UI components consumed by the Agnes Web Workbench and administration surfaces. Components are partitioned into two architectural lines: **A-Line** primitives (backed by Ant Design with custom class overrides and wrapper contracts) and **C-Line** primitives (custom DOM components tailored for inline state manipulation without Ant Design overhead).

The public exports and layout contracts are anchored in [packages/web-ui/src/index.ts:1-74]().

### A-Line and C-Line Registry Architecture

Ant Design components are wrapped to enforce consistent baseline CSS classes (`agnes-ui-*`), CSP nonce propagation, accessibility attributes (`role="alert"`), and DOM event isolation (`stopPropagation`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A1[""A-Line Antd Wrapper""]
      A2[""C-Line Native Primitive""]
      A3[""Region Mounting""]
    end

    subgraph "Code Entity Space"
      B1["Tooltip packages/web-ui/src/ui/tooltip.tsx:9-12"]
      B2["NotificationHost packages/web-ui/src/ui/notification.tsx:28-47"]
      B3["StateLights packages/web-ui/src/ui/ui/state-lights.ts"]
      B4["mountRegion packages/web-ui/src/regions.js:29-34"]
    end

    A1 --> B1
    A1 --> B2
    A2 --> B3
    A3 --> B4
```
*Sources: [packages/web-ui/src/ui/REGISTRY.md:1-19](), [packages/web-ui/src/index.ts:1-74](), [packages/web-ui/src/ui/tooltip.tsx:9-12](), [packages/web-ui/src/ui/notification.tsx:28-47]()*, [packages/web-ui/src/regions.js:29-34]()

The primitive mapping rules are defined in [packages/web-ui/src/ui/REGISTRY.md:1-19]():
- **`Button`**: Wraps Ant Design `Button`, injecting `agnes-ui-button`. [packages/web-ui/src/index.ts:53-53]()
- **`Dialog`**: Wraps Ant Design `Modal`, injecting `agnes-ui-dialog`. [packages/web-ui/src/index.ts:54-54]()
- **`Field`**: Native label container providing semantic label, hint, and error slots. [packages/web-ui/src/index.ts:55-55]()
- **`NotificationHost`**: Wraps `antNotification.useNotification`, exposing a slim `Notifier` interface (`notify({ text, kind })`). Configures `placement: topRight`, `duration: 6`, `closable: true`, and `role: 'alert'` with the `agnes-ui-notification` base class. [packages/web-ui/src/ui/notification.tsx:19-47]()
- **`Tooltip`**: Wraps Ant Design `Tooltip`, using `rootClassName` to apply `agnes-ui-tooltip` to the popup root. [packages/web-ui/src/ui/tooltip.tsx:9-12]()
- **`StateLights` & `StateSwitch`**: C-Line native primitives adhering to skin CSS tokens (`.state-lights`, `role="switch"`) without Ant Design dependencies. [packages/web-ui/src/ui/REGISTRY.md:18-19]()

*Sources: [packages/web-ui/src/ui/REGISTRY.md:1-19](), [packages/web-ui/src/index.ts:53-73](), [packages/web-ui/src/ui/notification.tsx:19-47](), [packages/web-ui/src/ui/tooltip.tsx:9-12]()*

---

## 2. Component Implementation Details

### Tooltip and Notification Subsystems

The `Tooltip` component ensures that class names are properly assigned to the popup container rather than the trigger element by leveraging Ant Design's `rootClassName` property [packages/web-ui/src/ui/tooltip.tsx:9-12]().

```typescript
export function Tooltip({ rootClassName, ...props }: TooltipProps) {
  const classes = ['agnes-ui-tooltip', rootClassName].filter(Boolean).join(' ')
  return <AntTooltip {...props} rootClassName={classes} />
}
```
*Sources: [packages/web-ui/src/ui/tooltip.tsx:9-12]()*, [packages/web-ui/test/ui.test.ts:56-81]()

The `NotificationHost` initializes Ant Design's notification hook with standardized defaults and exposes a callback handler `onReady` using a `useLayoutEffect` to supply the `Notifier` handle immediately upon mount without waiting for a paint frame [packages/web-ui/src/ui/notification.tsx:28-47]().

*Sources: [packages/web-ui/src/ui/notification.tsx:28-47](), [packages/web-ui/test/notification.test.ts:21-44]()*, [packages/web-ui/test/ui.test.ts:18-34]()

---

## 3. Web Server (`@agnes/web-server`) & Routing

The `@agnes/web-server` package implements a local HTTP server that serves static workbench assets, handles skin and client-module resolution, and broadcasts plugin rebuild events via Server-Sent Events (SSE).

### Static Whitelisting and Asset Resolution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
      R1[""Incoming HTTP Request""]
      R2[""Admin BFF Check""]
      R3[""Static File Whitelist""]
      R4[""Skin / Plugin Resolution""]
    end

    subgraph "Code Entity Space"
      S1["createServer packages/web-server/src/server.ts:3-3"]
      S2["handleAdmin options packages/web-server/src/server.ts:96-96"]
      S3["FILES whitelist packages/web-server/src/server.ts:10-32"]
      S4["skinAsset / clientModuleAsset packages/web-server/src/server.ts:107-116"]
    end

    R1 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
```
*Sources: [packages/web-server/src/server.ts:3-116]()*, [packages/web-server/src/server.ts:79-140]()

The server enforces strict whitelists for served deliverables. Static assets under the root directory are restricted to files present in `FILES` (such as `index.html`, `app.js`, `style.css`, and `brand-mark.png`) [packages/web-server/src/server.ts:10-32](). MIME types are explicitly mapped for HTML, JavaScript, JSON source maps, CSS, and PNG images [packages/web-server/src/server.ts:33-39](). Skin assets and client modules (`/plugins/*`) have dedicated MIME validation dictionaries (`SKIN_MIME` and `CLIENT_MODULE_MIME`) to reject unknown file types before reading from disk or storage buffers [packages/web-server/src/server.ts:40-60]().

*Sources: [packages/web-server/src/server.ts:10-60]()*, [packages/web-server/src/server.ts:79-140]()

---

## 4. Build Pipeline and Development Tooling

The build system utilizes `esbuild` to compile frontend assets, isolate platform singletons into vendor bundles, and process conversation stylesheets.

### Build Architecture and Vendor Splitting

The production build script defined in `packages/web/tools/build.ts` compiles multiple entry points (`app`, `admin`, `resources`, `admin-standalone`, `resources-standalone`) into `dist/web` [packages/web/tools/build.ts:43-51](). 

To ensure React and core singletons maintain a single instance across the workbench and extension modules, external libraries are mapped into `/vendor/` chunks [packages/web/tools/build.ts:27-38](), [packages/web/tools/build.ts:65-80]():

```typescript
const platformExternals = [
  'react',
  'react/jsx-runtime',
  'react-dom',
  'react-dom/client',
  '@agnes/cordis',
  '@agnes/web-client',
  '@agnes/web-ui/assistant-ui',
  'antd',
]
```
*Sources: [packages/web/tools/build.ts:27-38]()*, [packages/web/tools/build.ts:65-80]()

The build routine also:
1. Compiles an IIFE-format theme boot script (`theme-boot.ts`) for blocking head execution to prevent theme flashing before the first paint [packages/web/tools/build.ts:111-126]().
2. Merges core stylesheets, Ant Design CSS, Tailwind conversation layers, and markdown overrides into `/style.css` [packages/web/tools/build.ts:127-152]().
3. Collects third-party license notices using `collectThirdPartyNotices` [packages/web/tools/build.ts:153-153]().

*Sources: [packages/web/tools/build.ts:23-155]()*, [packages/cli/tools/web-local.ts:1-19]()

### Local Development Watcher

The development watcher (`startWebDevBuild` in `packages/web/tools/dev.ts`) dynamically tracks dependencies through `esbuild` metafile input graphs, establishes directory watchers using `node:fs`, and debounces incremental rebuilds by 120 milliseconds before notifying connected web clients to reload [packages/web/tools/dev.ts:21-142]().

```typescript
export async function startWebDevBuild(options: { onRebuilt?: () => void } = {}) {
  // ...
  function scheduleBuild(): void {
    if (closed) return
    if (debounce !== undefined) clearTimeout(debounce)
    debounce = setTimeout(() => {
      debounce = undefined
      void rebuild()
    }, 120)
  }
  // ...
}
```
*Sources: [packages/web/tools/dev.ts:56-142]()*, [packages/cli/tools/web-local.ts:1-19]()

---

# Page: CLI and TUI

# CLI and TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/cli.zh-CN.md](docs/reference/cli.zh-CN.md)
- [packages/ai/src/credentials.ts](packages/ai/src/credentials.ts)
- [packages/ai/test/credentials.test.ts](packages/ai/test/credentials.test.ts)
- [packages/bridges/src/convert/import-session.ts](packages/bridges/src/convert/import-session.ts)
- [packages/bridges/test/convert/import-session.test.ts](packages/bridges/test/convert/import-session.test.ts)
- [packages/cli/launch/daemon-entry-failure.e2e.test.ts](packages/cli/launch/daemon-entry-failure.e2e.test.ts)
- [packages/cli/src/bin.ts](packages/cli/src/bin.ts)
- [packages/cli/src/boot/local.ts](packages/cli/src/boot/local.ts)

</details>



The `packages/cli` package provides the primary command-line interface (CLI) and terminal user interface (TUI) surface for Agnes Harness (AGH). It coordinates bootstrapping, local process supervision, daemon interactions, diagnostics, and interactive terminal sessions [packages/cli/src/bin.ts:1-43]().

For details on individual sub-topics, see:
- [Commands and Boot Path](#7.1) — `main()` routing, boot deps, ephemeral mode, serve/web launch, SEA binaries.
- [Doctor and Troubleshooting](#7.2) — `doctor` platform/profile, capability probing, safe error sanitization, troubleshooting guide.
- [Terminal UI (cli-tui)](#7.3) — TUI app, views, composer memory, usage panel, approval integration.

---

## 7.1 Commands and Boot Path

The CLI execution path begins at the executable binary entry point, which handles signal ladders, command-line argument parsing, and environment setup [packages/cli/src/bin.ts:1-43](). Depending on whether the user invokes a prompt, a control command, or a background service (`agh serve`), the bootloader initializes local configuration, profile registries, and host runtimes [packages/cli/src/boot/local.ts:151-166]().

Local boots assemble profiles and package loaders through `assembleLocalHost()` and `LocalBootDeps`, supporting standalone execution, single-file executable (SEA) packages, and ephemeral sandbox modes [packages/cli/src/boot/local.ts:65-166]().

For deep technical details, see [Commands and Boot Path](#7.1).

Sources: `packages/cli/src/bin.ts:1-43`, `packages/cli/src/boot/local.ts:65-166`

---

## 7.2 Doctor and Troubleshooting

The diagnostic subsystem (`agh doctor`) probes system capabilities, platform constraints, storage integrity, credential rules, and provider connectivity [docs/reference/cli.md:45-46](). It provides structured JSON outputs and safe error sanitization layers to ensure that sensitive tokens or environment details are never leaked through diagnostic logs or CLI error reports [packages/cli/src/bin.ts:45-122]().

For deep technical details, see [Doctor and Troubleshooting](#7.2).

Sources: `packages/cli/src/bin.ts:45-122`, `docs/reference/cli.md:45-46`

---

## 7.3 Terminal UI (cli-tui)

When executed in an interactive TTY environment without specific print flags, the CLI launches the Terminal UI via `runTui()` and `runOnboardingTui()` [packages/cli/src/bin.ts:38-39](). The TUI provides full conversation timeline rendering, composer memory, usage metrics panels, and interactive approval integrations for tool executions and resource operations.

For deep technical details, see [Terminal UI (cli-tui)](#7.3).

Sources: `packages/cli/src/bin.ts:38-42`

---

## System Architecture Diagrams

### CLI Execution and Boot Routing

The following diagram bridges natural language invocation spaces to the underlying code entities responsible for bootstrapping and routing CLI commands.

```mermaid
graph TD
  UserInvocation[""User CLI Invocation (agh serve / prompt / doctor)""] --> BinTs[""bin.ts (main / parseArgs)""]
  BinTs --> RouteCheck{"{"Command Kind"}"}
  
  RouteCheck -->|Local Boot| LocalBoot[""boot/local.ts (assembleLocalHost)""]
  RouteCheck -->|Interactive TUI| TuiMode[""modes/tui.ts (runTui)""]
  RouteCheck -->|Daemon Control| DaemonCtrl[""@agnes/daemon (runDaemonControl)""]
  
  LocalBoot --> HostAssembly[""@agnes/host (createHost)""]
  LocalBoot --> PackageWiring[""boot/local.ts (defaultPackages)""]

  subgraph CodeEntitySpace
    BinTs
    LocalBoot
    TuiMode
    DaemonCtrl
    HostAssembly
    PackageWiring
  end
```
Sources: `packages/cli/src/bin.ts:1-43`, `packages/cli/src/boot/local.ts:65-166`

### CLI Subsystem Component Mapping

This diagram illustrates how user-facing CLI requirements map directly to package architecture and internal error handling units.

```mermaid
graph TD
  CLIUser[""User Operations (Run / Doctor / Config)""] --> CLIArgs[""args.ts (parseArgs & resolveMode)""]
  CLIArgs --> CLIError[""errors.js (BootError / CommandError)""]
  CLIArgs --> CLIBin[""bin.ts (Safe Error Sanitization)""]
  
  CLIBin -->|Platform Diagnostics| DoctorSub[""doctor/ (Capability Probing)""]
  CLIBin -->|Interactive Shell| TUIApp[""cli-tui/ (Terminal UI & Composer)""]
  CLIBin -->|Resource Management| ResourceCli[""@agnes/resource-control-cli""]

  subgraph CodeEntitySpace
    CLIArgs
    CLIError
    CLIBin
    DoctorSub
    TUIApp
    ResourceCli
  end
```
Sources: `packages/cli/src/bin.ts:44-122`, `packages/cli/src/boot/local.ts:65-84`, `docs/reference/cli.md:1-69`

---

# Page: Commands and Boot Path

# Commands and Boot Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/sea/fixtures/faux-profile.yaml](packages/cli/sea/fixtures/faux-profile.yaml)
- [packages/cli/sea/smoke.test.ts](packages/cli/sea/smoke.test.ts)
- [packages/cli/src/bin.ts](packages/cli/src/bin.ts)
- [packages/cli/src/boot/local.ts](packages/cli/src/boot/local.ts)
- [packages/cli/test/acp-concurrency.e2e.test.ts](packages/cli/test/acp-concurrency.e2e.test.ts)
- [packages/cli/test/dbh-m03-print-subprocess.e2e.test.ts](packages/cli/test/dbh-m03-print-subprocess.e2e.test.ts)
- [packages/cli/test/dbh-m06-ephemeral-leak.e2e.test.ts](packages/cli/test/dbh-m06-ephemeral-leak.e2e.test.ts)
- [packages/cli/test/dbh-m07-tui-open-signal.slow.test.ts](packages/cli/test/dbh-m07-tui-open-signal.slow.test.ts)
- [packages/cli/test/dbh-verify-conc-001.slow.test.ts](packages/cli/test/dbh-verify-conc-001.slow.test.ts)
- [packages/cli/test/dbh-verify-fail-002.e2e.test.ts](packages/cli/test/dbh-verify-fail-002.e2e.test.ts)
- [packages/cli/test/dbh-verify-inv-004.slow.test.ts](packages/cli/test/dbh-verify-inv-004.slow.test.ts)
- [packages/cli/test/tui/dbh-m02-switch-queue.slow.test.ts](packages/cli/test/tui/dbh-m02-switch-queue.slow.test.ts)
- [packages/cli/test/tui/dbh-m08-queued-turn-error-replay.slow.test.ts](packages/cli/test/tui/dbh-m08-queued-turn-error-replay.slow.test.ts)
- [packages/core/test/reduce-scaling.slow.test.ts](packages/core/test/reduce-scaling.slow.test.ts)

</details>



## Purpose and Scope
This page details the initialization, command routing, and boot life cycle of the Agnes Harness (AGH) CLI package (`@agnes/cli`). It covers the central `main()` entry point routing [packages/cli/src/bin.ts:1](), local boot dependencies and profile resolution [packages/cli/src/boot/local.ts:1](), ephemeral runtime isolation [packages/cli/test/dbh-m06-ephemeral-leak.e2e.test.ts:1](), service/web launching modes, and Single Executable Application (SEA) packaging invariants [packages/cli/sea/smoke.test.ts:1]().

---

## 1. `main()` Routing and CLI Architecture
The executable binary entry point delegates directly to `main()` in `packages/cli/src/bin.ts`. The routing sequence validates input parameters using `parseArgs`, determines the execution mode via `resolveMode`, and sets up safety guards around daemon connectivity and RPC error translation.

### Control Flow and Routing
When a user invokes `agh`, Node executes the command-line bootstrap. The CLI distinguishes between direct interactive TUI sessions, headless ACP streams (`--mode acp`), single-shot print commands, and daemon orchestration commands (`daemon start`, `daemon status`).

```mermaid
graph TD
    A["cli/bin.ts:main()"] --> B["args.ts:parseArgs()"]
    B --> C["args.ts:resolveMode()"]
    C -->|"--mode acp"| D["modes/acp.ts:runAcp()"]
    C -->|"--mode print"| E["modes/print.ts:runPrint()"]
    C -->|"--mode tui"| F["modes/tui.ts:runTui()"]
    C -->|"--mode serve"| G["daemon control/serve"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `packages/cli/src/bin.ts:1-152`, `packages/cli/test/acp-concurrency.e2e.test.ts:31-62`*

### Error Sanitization and Wire Boundary Translation
To prevent raw stack traces or internal diagnostic data from leaking to the terminal or untrusted IPC boundaries, the CLI wraps expected error conditions in fixed text formatters:
- `safeResourceFailureLine`: Formats terminal resource operation failures [packages/cli/src/bin.ts:45-48]().
- `safeDaemonDisconnectLine`: Catches `TransportClosed` exceptions during daemon queries [packages/cli/src/bin.ts:50-55]().
- `safeExpectedResourceRpcFailureLine`: Intercepts `SHUTTING_DOWN` and `RESOURCE_OPERATION_TERMINAL` RPC codes [packages/cli/src/bin.ts:68-76]().
- `safeExpectedSessionRpcFailureLine`: Maps preset refusals (`PRESET_SWITCH_REJECTED`) and unconfigured providers to actionable remediation messages [packages/cli/src/bin.ts:109-122]().

*Sources: `packages/cli/src/bin.ts:44-122`*

---

## 2. Boot Path Dependencies and Profile Resolution
When booting locally without connecting to an external daemon, the CLI assembles a local `Host` instance through `assembleLocalHost` [packages/cli/src/boot/local.ts:151]().

### Local Boot Initialization
The local boot sequence processes inputs, reads configuration profiles, validates lockfiles via `verifyLockIntegrity`, and maps package directories.

```mermaid
graph TD
    A["cli/bin.ts:main()"] --> B["boot/inputs.ts:resolveHome()"]
    B --> C["boot/local.ts:assembleLocalHost()"]
    C --> D["host/index.ts:createHost()"]
    C --> E["boot/local.ts:defaultPackages()"]
    E --> F["host/index.ts:readLock()"]
    E --> G["host/index.ts:verifyLockIntegrity()"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `packages/cli/src/boot/local.ts:92-166`*

### Package Snapshots and Jiti Loading
- `defaultPackages`: Resolves package wiring using `createJitiPackageLoader` and `packageDirs` mapped from the active profile's lockfile [packages/cli/src/boot/local.ts:92-116]().
- `installedPackageSnapshots`: Validates pinned extensions against their cryptographic integrity hashes before admitting them to the runtime [packages/cli/src/boot/local.ts:125-144]().

*Sources: `packages/cli/src/boot/local.ts:92-144`*

---

## 3. Ephemeral Mode Execution
Passing `--ephemeral` instructs the CLI to initialize a temporary `AGNES_HOME` directory via `makeEphemeralHome` that is completely cleaned up upon process exit.

### Signal Ladder and Ephemeral Lifecycle
Ephemeral mode relies on `installSignalLadder` to intercept termination signals (`SIGINT`, `SIGTERM`), execute clean shutdown tasks, ensure prompt flushing of streams, and purge temporary file system artifacts.

```mermaid
graph TD
    A["cli/bin.ts:main()"] -->|"--ephemeral"| B["boot/inputs.ts:makeEphemeralHome()"]
    B --> C["boot/signals.ts:installSignalLadder()"]
    C -->|Signal Received| D["Shutdown Grace Period"]
    D --> E["Host Resource Disposal"]
    E --> F["Ephemeral Directory rmSync()"]
    F --> G["Process Exit"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `packages/cli/test/dbh-m06-ephemeral-leak.e2e.test.ts:1-107`, `packages/cli/src/bin.ts:131-141`*

Adversarial tests confirm that even under forced shutdowns or when child processes are interrupted during early boot, no application-owned entries or ephemeral directories leak onto the host machine [packages/cli/test/dbh-m06-ephemeral-leak.e2e.test.ts:109-149]().

*Sources: `packages/cli/test/dbh-m06-ephemeral-leak.e2e.test.ts:1-210`*

---

## 4. Server, Web Launch, and Modes (`serve`/`web`/`acp`/`tui`)
The CLI supports multiple operational modes resolved during argument parsing:
- **`acp` (`runAcp`)**: Agent Client Protocol mode, running JSON-RPC over `stdio` for programmatic integration [packages/cli/src/modes/acp.ts]().
- **`tui` (`runTui`)**: Terminal User Interface mode, mounting the interactive TUI shell using `@agnes/cli-tui` [packages/cli/src/modes/tui.ts]() and `NodeTerminal` [packages/cli/src/tui/terminal.ts]().
- **`print` (`runPrint`)**: Single-shot headless prompt execution [packages/cli/src/modes/print.ts]().
- **`serve`**: Daemon background process supervision and local RPC socket hosting [packages/cli/src/bin.ts]().

*Sources: `packages/cli/src/bin.ts:36-41`*

---

## 5. Single Executable Application (SEA) Binaries
Agnes Harness supports packaging into standalone Single Executable Application (SEA) binaries for distribution without external Node.js runtimes.

### SEA Detection and Root Resolution
- **Environment Detection**: SEA execution is detected via `process.getBuiltinModule('node:sea').isSea()` [packages/cli/src/boot/local.ts:60]().
- **Root Resolution**: `hostRootFrom()` resolves builtin package entries relative to `process.execPath` when running as an SEA, or relative to the compiled module location in development builds [packages/cli/src/boot/local.ts:59-63]().

### Smoke Testing and Validation
SEA integration is validated through automated smoke tests that provision faux profiles, construct private secrets files using platform-specific primitives (e.g., Windows DACL / `createPrivateDirectory`), spin up mock inference servers, and execute end-to-end binary commands [packages/cli/sea/smoke.test.ts:1-165]().

*Sources: `packages/cli/src/boot/local.ts:54-63`, `packages/cli/sea/smoke.test.ts:1-264`*

---

# Page: Doctor and Troubleshooting

# Doctor and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/troubleshooting.md](docs/guide/troubleshooting.md)
- [docs/guide/troubleshooting.zh-CN.md](docs/guide/troubleshooting.zh-CN.md)
- [packages/cli/src/commands/doctor-profile.ts](packages/cli/src/commands/doctor-profile.ts)
- [packages/cli/src/commands/doctor.ts](packages/cli/src/commands/doctor.ts)
- [packages/cli/test/doctor-profile.test.ts](packages/cli/test/doctor-profile.test.ts)
- [packages/cli/test/doctor-shell.test.ts](packages/cli/test/doctor-shell.test.ts)
- [packages/cli/test/doctor.test.ts](packages/cli/test/doctor.test.ts)
- [packages/cli/test/main.test.ts](packages/cli/test/main.test.ts)

</details>



The diagnostic and troubleshooting subsystem of Agnes Harness (AGH) provides comprehensive inspection of local platform capabilities, profile configurations, runtime storage, provider accounts, and process health. It is implemented primarily within the CLI package (`@agnes/cli`) leveraging host facilities (`@agnes/host`) and daemon utilities (`@agnes/daemon`). This page details platform probing, profile resolution, diagnostic command aggregation, safe error sanitization, and the structured troubleshooting reference.

---

## 1. Platform and Profile Doctor

The platform and profile diagnostics inspect the host environment, hardware capabilities, sandbox readiness, shell configurations (such as Windows PowerShell versions), and active profile parameters without starting a live model inference loop.

### Implementation and Data Flow
- **Platform Probing**: `doctorPlatform` initializes a `PlatformBackend`, invokes `.probe({ root })`, and evaluates capabilities against a snapshot (`packages/cli/src/commands/doctor-profile.ts:15-21`).
- **Capability Levels and Reasons**: Capabilities are reported at levels such as `full` or `unavailable`. When a capability is degraded, the diagnostic appends a corresponding `.reason` field (e.g., awaiting sandbox backend probe or shell negotiation) (`packages/cli/src/commands/doctor-profile.ts:43-55`, `packages/cli/test/doctor-profile.test.ts:46-94`).
- **Windows Shell Integration**: On `win32` platforms, `doctorPlatform` resolves the configured PowerShell interpreter (`resolveConfiguredPowerShell`), reporting its version, edition, and native arguments (`packages/cli/src/commands/doctor-profile.ts:23-40`, `packages/cli/test/doctor-shell.test.ts:32-51`).
- **Profile Resolution**: `resolveDoctorProfile` reads configuration inputs via `ConfigurationService`, maps custom cache and data directories against `AGH_HOME`, and validates preset invariants (`packages/cli/src/commands/doctor-profile.ts:66-95`).
- **Preset Invariants**: `doctorResolvedProfile` asserts that a profile's `presets.default` value exists within `presets.allowed`. If unlisted, the section fails because sessions cannot legally boot under an unlisted preset (`packages/cli/src/commands/doctor-profile.ts:107-128`, `packages/cli/test/doctor-profile.test.ts:95-118`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Run agh doctor platform"] --> B["Inspect Platform Capability Probes"]
      C["Run agh doctor profile"] --> D["Validate Default Preset & Directories"]
    end

    subgraph "Code Entity Space"
      B --> E["doctorPlatform() in packages/cli/src/commands/doctor-profile.ts:15-59"]
      E --> F["platform.probe() & platform.snapshot()"]
      E --> G["resolveConfiguredPowerShell()"]
      D --> H["resolveDoctorProfile() in packages/cli/src/commands/doctor-profile.ts:66-95"]
      H --> I["doctorResolvedProfile() in packages/cli/src/commands/doctor-profile.ts:107-128"]
    end
```

Sources: `packages/cli/src/commands/doctor-profile.ts:15-128`, `packages/cli/test/doctor-profile.test.ts:33-138`, `packages/cli/test/doctor-shell.test.ts:32-72`

---

## 2. Diagnostic Sections and Command Aggregation

The `agh doctor` command dispatches checks across a discrete set of sections defined by `DOCTOR_SECTIONS`. These cover local disk artifacts, binaries, daemon status, and host-assembled components.

### Diagnostic Sections Registry
The aggregate command `doctorCommand` processes command-line arguments and routes execution to specific inspectors (`packages/cli/src/commands/doctor.ts:22-34`):
- `platform`: Probes OS, architecture, sandboxing, and terminal capabilities.
- `provider`: Evaluates model route configurations and active credentials.
- `storage`: Tests database write/read durability using temporary probe databases.
- `credentials`: Verifies secure credential store permissions.
- `profile`: Inspects resolved profile parameters, data/cache directories, and preset boundaries.
- `extensions`: Evaluates loaded extensions and manifests.
- `daemon`: Checks daemon health, process lock status, and IPC socket connectivity (`doctorDaemon`, `packages/cli/src/commands/doctor.ts:64-86`).
- `binary`: Verifies `jiti` cache write and read capabilities (`packages/cli/test/doctor.test.ts:148-169`).
- `code-runtime`: Inspects code execution runtimes.

### Host-Backed Sections and Setup Failure Handling
Sections like `provider`, `extensions`, and `code-runtime` require a fully assembled `Host` instance (`packages/cli/src/commands/doctor.ts:36-61`). If a profile lacks any configured provider routes, `hostSectionFailure` catches `E_PRESET_UNRESOLVED` with `no-routes` and reports a warning setup step rather than a hard failure (`packages/cli/src/commands/doctor.ts:44-61`, `packages/cli/test/doctor.test.ts:171-184`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Execute agh doctor command"] --> B["Select Sections via ParsedArgs"]
      B --> C["Aggregate Local and Host-Backed Diagnostics"]
    end

    subgraph "Code Entity Space"
      B --> D["doctorCommand() in packages/cli/src/commands/doctor.ts:98-113"]
      C --> E["DOCTOR_SECTIONS in packages/cli/src/commands/doctor.ts:22-32"]
      E --> F["doctorDaemon() in packages/cli/src/commands/doctor.ts:64-86"]
      E --> G["doctorPlatform() in packages/cli/src/commands/doctor-profile.ts:15-59"]
      E --> H["hostSectionFailure() in packages/cli/src/commands/doctor.ts:52-61"]
    end
```

Sources: `packages/cli/src/commands/doctor.ts:1-243`, `packages/cli/test/doctor.test.ts:43-184`

---

## 3. Safe Error Sanitization and IPC/RPC Error Mapping

To prevent leaking internal implementation paths, environment variables, absolute directory structures, or private cryptographic tokens to the client output, AGH strictly sanitizes CLI error displays.

### Error Sanitization Functions
- **Resource Failures**: `safeResourceFailureLine` filters resource operation errors, ensuring only expected domain error codes and safe messages are formatted without bundle stack traces or absolute paths (`packages/cli/src/bin.js`, `packages/cli/test/main.test.ts:91-112`).
- **RPC Mapping**: `safeExpectedResourceRpcFailureLine` and `safeExpectedSessionRpcFailureLine` map low-level JSON-RPC error codes (e.g., `-32008`, `-32011`) into stable, human-readable user guidance messages (such as missing provider configurations or preset rejections) while stripping untrusted error payloads (`packages/cli/test/main.test.ts:114-175`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Encounter Internal RPC/Resource Error"] --> B["Sanitize Stack Traces & Absolute Paths"]
      B --> C["Render Stable Client-Facing Error Line"]
    end

    subgraph "Code Entity Space"
      B --> D["safeResourceFailureLine() in packages/cli/src/bin.js"]
      B --> E["safeExpectedResourceRpcFailureLine() in packages/cli/src/bin.js"]
      B --> F["safeExpectedSessionRpcFailureLine() in packages/cli/src/bin.js"]
      C --> G["JsonRpcError Handling in packages/cli/test/main.test.ts:114-175"]
    end
```

Sources: `packages/cli/src/bin.js`, `packages/cli/test/main.test.ts:91-175`

---

## 4. Troubleshooting Guide and Symptom Matrix

When diagnosing runtime issues, operators should collect system metadata using diagnostic commands while preserving isolation via `AGH_HOME` (`docs/guide/troubleshooting.md:1-22`):

```sh
node packages/cli/dist/local/agnes.mjs --version
node packages/cli/dist/local/agnes.mjs daemon status
node packages/cli/dist/local/agnes.mjs doctor platform --json
node packages/cli/dist/local/agnes.mjs doctor storage --json
node packages/cli/dist/local/agnes.mjs doctor provider --json
```

### Symptom and Resolution Reference

| Symptom / Error Code | Root Cause & Corrective Action |
| --- | --- |
| **Node / SQLite Module Error** | Confirm Node.js version meets requirements (`>=24.10`). Default shells and build environments may point to disparate Node binaries (`docs/guide/troubleshooting.md:25`). |
| **Missing `dist/local/agnes.mjs`** | Run full `build:local` from the repository root. Daemon termination will not recreate missing build artifacts (`docs/guide/troubleshooting.md:26`). |
| **`listen EPERM`** | Execution environment prohibits loopback/socket listeners. Ensure test runners are granted appropriate permissions without disabling product security policies (`docs/guide/troubleshooting.md:28`). |
| **`E_DAEMON_SOCKET_PATH` / Immediate Exit** | Socket path exceeds OS length limits or directory permissions are invalid. Use a short trial home directory (`/tmp/agh-*`) to isolate path constraints (`docs/guide/troubleshooting.md:29`). |
| **Windows `SECRET_UNRESOLVED` (`private-file`)** | Secret store directory lacks private permissions. Enforce explicit access control inheritance revocation (`icacls <directory> /inheritance:r`) and grant explicit user/SYSTEM rights (`docs/guide/troubleshooting.md:33`). |
| **`TOOL_ARGS_INVALID`** | Tool parameters violated schema constraints (e.g., `write` missing `path` or `content`). Retry with complete parameter payloads (`docs/guide/troubleshooting.md:35`). |
| **`max_tokens` / `OUTPUT_LIMIT`** | Model reached its output allowance. Partial text is retained, but unfinished tool calls are discarded. Increase `model.max_tokens` in preset configuration or request step-by-step continuation (`docs/guide/troubleshooting.md:36`). |
| **`RATE_LIMIT` / HTTP 429** | Provider service throttled requests. Retry after backoff or review account billing quotas (`docs/guide/troubleshooting.md:37`). |
| **`SANDBOX_UNAVAILABLE`** | Linux bwrap user namespaces or macOS system sandboxing is restricted. Preserve refusal when unprovable (`docs/guide/troubleshooting.md:39`). |
| **Tool `E_LEASE_EXPIRED`** | Worker row was unloaded, revoked, or replaced across versions. Reload session according to current runtime state (`docs/guide/troubleshooting.md:48`). |

### Audit Logs and Diagnostics
Unexpected daemon errors emit a `diagnosticId` which correlates directly with entries in `audit/daemon.jsonl` located under the selected data directory (`docs/guide/troubleshooting.md:52`). Operators should inspect audit records for method calls and error codes while verifying that private user context is redacted before sharing logs.

Sources: `docs/guide/troubleshooting.md:1-54`, `docs/guide/troubleshooting.zh-CN.md:1-53`

---

# Page: Terminal UI (cli-tui)

# Terminal UI (cli-tui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli-tui/src/app.ts](packages/cli-tui/src/app.ts)
- [packages/cli-tui/src/composer-memory.ts](packages/cli-tui/src/composer-memory.ts)
- [packages/cli-tui/src/locale-extended.ts](packages/cli-tui/src/locale-extended.ts)
- [packages/cli-tui/src/usage-details.ts](packages/cli-tui/src/usage-details.ts)
- [packages/cli-tui/src/views/theme-picker.ts](packages/cli-tui/src/views/theme-picker.ts)
- [packages/cli-tui/src/views/tool-card.ts](packages/cli-tui/src/views/tool-card.ts)
- [packages/cli-tui/src/views/usage-panel.ts](packages/cli-tui/src/views/usage-panel.ts)
- [packages/cli-tui/src/views/welcome-banner.ts](packages/cli-tui/src/views/welcome-banner.ts)
- [packages/cli-tui/test/composer-memory.test.ts](packages/cli-tui/test/composer-memory.test.ts)
- [packages/cli-tui/test/usage-details.test.ts](packages/cli-tui/test/usage-details.test.ts)
- [packages/cli/test/tui/dbh-m09-complete-readdir.test.ts](packages/cli/test/tui/dbh-m09-complete-readdir.test.ts)
- [packages/cli/test/tui/dbh-m10-late-switch-after-stop.test.ts](packages/cli/test/tui/dbh-m10-late-switch-after-stop.test.ts)

</details>



## Purpose and Scope
The `@agnes/cli-tui` package provides the interactive terminal user interface (TUI) for the Agnes Harness (AGH) codebase. It acts as a rich client over the Agnes session and client SDK, rendering projected timelines (`UINode`), managing interactive views (such as the composer, model picker, theme picker, tool cards, and usage panels), handling local composer memory persistence, and integrating user approvals and error handling.

---

## 1. TUI Architecture & App Bootstrap

The TUI entrypoint revolves around `TuiApp`, which manages the lifecycle of the terminal session, client event subscriptions, projections, and user inputs [packages/cli-tui/src/app.ts:130-138](). The application coordinates a `Renderer`, a `Terminal` driver, and projection windows [packages/cli-tui/src/projection.js]().

```mermaid
graph TD
    User[""Human User""] -->|Stdin Data| NodeTerminal[""NodeTerminal""]
    NodeTerminal -->|Key Events| Renderer[""Renderer [packages/cli-tui/src/renderer.js]""]
    Renderer -->|Dispatch Input| TuiApp[""TuiApp [packages/cli-tui/src/app.ts]""]
    TuiApp -->|Command / Prompt| Session[""Session SDK [@agnes/sdk]""]
    Session -->|Project UI Opening| TuiProjection[""TuiProjection [packages/cli-tui/src/projection.js]""]
    TuiProjection -->|UINode Stream| TuiApp
    TuiApp -->|Render Components| WelcomeBanner[""WelcomeBanner [packages/cli-tui/src/views/welcome-banner.ts]""]
    TuiApp -->|Render Components| Timeline[""Timeline [packages/cli-tui/src/views/timeline.ts]""]
    TuiApp -->|Render Components| ToolCard[""ToolCard [packages/cli-tui/src/views/tool-card.ts]""]
```
*Figure 1: TUI natural language to code entity data flow mapping.*

Sources: `packages/cli-tui/src/app.ts:1-138`, `packages/cli-tui/src/views/welcome-banner.ts:1-66`

---

## 2. Views & Rendering Subsystem

The TUI renders conversational turns and execution state through specialized component classes that conform to the `Component` interface. Key visual components include:

- **`WelcomeBanner`**: Displays the active session branding, preset, profile, and status [packages/cli-tui/src/views/welcome-banner.ts:14-66]().
- **`ToolCard`**: Formats tool invocations (`read`, `write`, `edit`, `shell`), status indicators, argument/result previews, and structured `tool.card.inline` payloads (tables and ASCII bar charts) [packages/cli-tui/src/views/tool-card.ts:23-153]().
- **`UsagePanel`**: Provides a scrollable modal overlay for viewing token counts, cache stats, and cost breakdowns without polluting the main transcript [packages/cli-tui/src/views/usage-panel.ts:8-57]().

```mermaid
graph TD
    UINode[""UINode [protocol]""] -->|Kind Selection| ComponentRouter[""Component Router""]
    ComponentRouter -->|kind: user| UserMessage[""UserMessage [packages/cli-tui/src/views/message.ts]""]
    ComponentRouter -->|kind: tool| ToolCard[""ToolCard [packages/cli-tui/src/views/tool-card.ts]""]
    ComponentRouter -->|kind: cost| CostSummary[""Cost Summary Formatter [packages/cli-tui/src/usage-details.ts]""]
    ToolCard -->|Inline Table| RenderTable[""renderTable [packages/cli-tui/src/views/tool-card.ts]""]
    ToolCard -->|Inline Bar Chart| RenderBarChart[""renderBarChart [packages/cli-tui/src/views/tool-card.ts]""]
```
*Figure 2: Component rendering hierarchy mapping `UINode` projections to concrete TUI views.*

Sources: `packages/cli-tui/src/views/tool-card.ts:9-153`, `packages/cli-tui/src/views/usage-panel.ts:8-57`, `packages/cli-tui/src/usage-details.ts:15-36`

---

## 3. Composer Memory & Session Inheritance

The TUI maintains local state across session launches through composer memory files. Functions like `readComposerMemoryFile`, `writeComposerMemoryFile`, and `inheritFreshSession` ensure that user preferences (such as the last selected model, thinking tier, and YOLO permission level) persist privately (`0o600` file permissions on POSIX systems) [packages/cli-tui/src/composer-memory.ts:15-86]().

```mermaid
graph TD
    FreshSession[""inheritFreshSession [packages/cli-tui/src/composer-memory.ts]""] -->|Read Path| ReadMem[""readComposerMemoryFile [packages/cli-tui/src/composer-memory.ts]""]
    ReadMem -->|Parse JSON| SDKSelection[""resolveNewSessionSelection [@agnes/sdk/composer-selection]""]
    SDKSelection -->|Resolved Model/YOLO| SetModel[""Session.setModel / setYolo""]
    SetModel -->|Persist Selection| WriteMem[""writeComposerMemoryFile [packages/cli-tui/src/composer-memory.ts]""]
    WriteMem -->|Chmod 0o600| FileSystem[""Private Selection File""]
```
*Figure 3: Composer memory persistence and inheritance flow.*

Sources: `packages/cli-tui/src/composer-memory.ts:1-86`, `packages/cli-tui/test/composer-memory.test.ts:39-67`

---

## 4. Approval Integration & Error Handling

The TUI integrates with the host security model through permission modals and approval cards. When execution hits policy boundaries, approval nodes drive the interactive prompts. 

Error reporting inside the TUI is sanitized via `formatTuiErrorNotice`, which maps stable transport error codes and structured failure data into readable notifications while preventing raw stack traces or opaque transport inputs from leaking into the terminal [packages/cli-tui/src/app.ts:80-128]().

| Error / Reason Code | Handling Strategy in TUI |
| :--- | :--- |
| `TURN_ERROR` | Inspects inner stable error codes (e.g., `AUTH`) and maps them to actionable user advice (e.g., re-signing or picking another model) [packages/cli-tui/src/app.ts:86-116](). |
| `SEMANTIC_REJECTED` | Matches known business rejections (such as fork boundary constraints) to plain-language directives [packages/cli-tui/src/app.ts:80-82](). |
| Generic / Untrusted | Falls back to generic safe messaging (`Request failed. Try again.`) to protect against getter/proxy injection [packages/cli-tui/src/app.ts:125-127](). |

Sources: `packages/cli-tui/src/app.ts:80-128`

---

## 5. Internationalization & Extended Locale

The `@agnes/cli-tui` package supports localized strings through an extended key dictionary (`EXTENDED_KEYS`) spanning multiple languages (`en`, `zh-CN`, etc.) [packages/cli-tui/src/locale-extended.ts:1-189](). This covers slash command descriptions, usage report labels (`formatUsageReport`), context breakdown metrics (`formatContextBreakdown`), and theme picker options [packages/cli-tui/src/views/theme-picker.ts:1-51]().

Sources: `packages/cli-tui/src/locale-extended.ts:1-401`, `packages/cli-tui/src/usage-details.ts:38-90`, `packages/cli-tui/src/views/theme-picker.ts:1-51`

---

# Page: Extensions, Tools and Plugins

# Extensions, Tools and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/extensions/tools-core/src/tools/shell.ts](packages/base/extensions/tools-core/src/tools/shell.ts)
- [packages/base/extensions/tools-core/test/shell.test.ts](packages/base/extensions/tools-core/test/shell.test.ts)
- [packages/base/fixtures/tool-schemas/HASH](packages/base/fixtures/tool-schemas/HASH)
- [packages/base/src/ecosystem.ts](packages/base/src/ecosystem.ts)
- [packages/base/testkit/tool-context.ts](packages/base/testkit/tool-context.ts)
- [packages/channels/src/runner/ref-store.ts](packages/channels/src/runner/ref-store.ts)
- [packages/channels/test/boundary.test.ts](packages/channels/test/boundary.test.ts)
- [packages/channels/test/ref-store.test.ts](packages/channels/test/ref-store.test.ts)
- [packages/core/src/step/tools.ts](packages/core/src/step/tools.ts)
- [packages/core/test/tools-phase.test.ts](packages/core/test/tools-phase.test.ts)
- [packages/daemon/test/worker-skill-context.e2e.test.ts](packages/daemon/test/worker-skill-context.e2e.test.ts)
- [packages/extension-api/docs/CHANGELOG.md](packages/extension-api/docs/CHANGELOG.md)
- [packages/extension-api/src/tool.ts](packages/extension-api/src/tool.ts)
- [packages/extension-api/test/tool.test-d.ts](packages/extension-api/test/tool.test-d.ts)

</details>



This page covers the extension API, built-in core tools, skills, Model Context Protocol (MCP) integration, package management, and resource control runtime in Agnes Harness (AGH). 

As a PARENT page, this section provides a high-level architectural overview of how extensions, tools, and plugins are defined, bounded, sandboxed, and executed. For deep technical details, refer to the individual child pages linked below.

---

## 8.1. Extension API and Seams

The extension subsystem provides a controlled API surface for authoring tools, registering hooks, and interacting with core engine seams. Extensions are isolated via structural contracts defined in `packages/extension-api/`. 

Tools are declared using `defineTool`, which binds parameter schemas (via TypeBox), metadata policies (`ToolMeta`), and asynchronous execution handlers (`execute`). The runtime hands tools a restricted execution context (`ToolContext`) containing safe filesystem operations, sandboxed execution (`ctx.exec`), and platform views, avoiding direct access to raw host node modules.

For details, see [Extension API and Seams](#8.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Define Custom Tool"] --> B["Register Seam Hook"]
    end
    subgraph "Code Entity Space"
        C["defineTool() in packages/extension-api/src/tool.ts:1-177"] --> D["ToolContext in packages/extension-api/src/tool.ts:176-177"]
        D --> E["Shell Execution in packages/base/extensions/tools-core/src/tools/shell.ts:15-30"]
    end
    A --> C
    B --> D
```
*Figure 1: Bridging natural language extension concepts to code entities.*

Sources: `packages/extension-api/src/tool.ts:1-177`, `packages/base/extensions/tools-core/src/tools/shell.ts:15-30`

---

## 8.2. Built-in Tools (tools-core / tools-search)

Core tools (`tools-core`, `tools-search`, `tools-web`) provide standard capabilities such as shell execution (`shellTool`), file reading, writing, editing, and codebase searching (`grep`). 

Built-in tools enforce strict output limits via output guards (`OUTPUT_LIMITS`, `guardedResult`) to prevent large terminal outputs or file contents from bloating model context windows. Schema hashes (e.g., `EXPECTED_SKILL_TOOL_SCHEMA_HASH`) ensure protocol parity and prevent silent tool definition drift.

For details, see [Built-in Tools (tools-core / tools-search)](#8.2).

Sources: `packages/base/extensions/tools-core/src/tools/shell.ts:1-103`, `packages/base/fixtures/tool-schemas/HASH:1-2`, `packages/daemon/test/worker-skill-context.e2e.test.ts:21-41`

---

## 8.3. Skills and MCP Integration

Skills (`skillsExtension`) and Model Context Protocol (MCP) servers allow dynamic discovery and loading of specialized instructions and capabilities into agent sessions. 

The resource control worker (`@agnes/resource-control-worker`) scans workspace directories (e.g., `.agh/skills/`) for `SKILL.md` definitions, validates capability hashes, and registers MCP supervisors. When a skill is loaded, its instructions and associated tools become available to the agent runtime loop.

For details, see [Skills and MCP Integration](#8.3).

```mermaid
graph TD
    subgraph "Natural Language Space"
        W["Workspace Skill Directory"] --> D["Discover Skills and MCP Rows"]
    end
    subgraph "Code Entity Space"
        W --> S["scanSkills() in packages/daemon/test/worker-skill-context.e2e.test.ts:70"]
        D --> B["bootstrapWorkerResources() in packages/daemon/test/worker-skill-context.e2e.test.ts:96"]
    end
    W --> S
    D --> B
```
*Figure 2: Worker skill discovery and resource bootstrap mapping.*

Sources: `packages/daemon/test/worker-skill-context.e2e.test.ts:55-108`, `packages/base/src/ecosystem.ts:18`

---

## 8.4. Package Manager and Resource Control

The package management and resource control architecture tracks desired vs. actual states for skills, extensions, and MCP servers via resource snapshots. 

Resource snapshots (`AGNES_RESOURCE_SNAPSHOT`) store trust states, revisions, and capability hashes. Isolation boundaries prevent untrusted packages from bypassing host security restrictions, while storage layers (such as SQLite worktree persistence in `@agnes/base`) manage child session environments and resource leases.

For details, see [Package Manager and Resource Control](#8.4).

Sources: `packages/daemon/test/worker-skill-context.e2e.test.ts:63-93`, `packages/base/src/ecosystem.ts:107-160`

---

## 8.5. Example Plugins and Skins

The repository includes example plugins, UI skin packages, client panels, and demonstration apps (such as the `mars-world` demo) under `examples/` and extension directories. 

These packages validate the plugin runtime, DSH (Dynamic Slot Hosting) UI extensions, hot services, and skin styling mechanisms, demonstrating how external code can integrate cleanly with the Agnes workbench shell.

For details, see [Example Plugins and Skins](#8.5).

Sources: `packages/base/src/ecosystem.ts:1-25`

---

# Page: Extension API and Seams

# Extension API and Seams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/extensions/hooks-runner/src/index.ts](packages/base/extensions/hooks-runner/src/index.ts)
- [packages/base/extensions/hooks-runner/test/extension.test.ts](packages/base/extensions/hooks-runner/test/extension.test.ts)
- [packages/base/extensions/skills/src/frontmatter.ts](packages/base/extensions/skills/src/frontmatter.ts)
- [packages/base/extensions/skills/src/page.ts](packages/base/extensions/skills/src/page.ts)
- [packages/base/extensions/skills/src/runtime.ts](packages/base/extensions/skills/src/runtime.ts)
- [packages/base/test/skills/discovery.test.ts](packages/base/test/skills/discovery.test.ts)
- [packages/base/test/skills/page.test.ts](packages/base/test/skills/page.test.ts)
- [packages/base/test/skills/runtime.test.ts](packages/base/test/skills/runtime.test.ts)
- [packages/code/test/sdk-memo.test.ts](packages/code/test/sdk-memo.test.ts)
- [packages/core/src/effects/seams.ts](packages/core/src/effects/seams.ts)
- [packages/core/test/helpers/open-session.ts](packages/core/test/helpers/open-session.ts)
- [packages/extension-api/docs/seams.md](packages/extension-api/docs/seams.md)
- [packages/host/src/adapters/exec-win32.ts](packages/host/src/adapters/exec-win32.ts)
- [packages/host/test/cache-prefix/baseline.test.ts](packages/host/test/cache-prefix/baseline.test.ts)
- [packages/host/test/cache-prefix/wire-capture.test.ts](packages/host/test/cache-prefix/wire-capture.test.ts)
- [packages/host/testkit/index.ts](packages/host/testkit/index.ts)
- [packages/host/testkit/wire-capture.ts](packages/host/testkit/wire-capture.ts)
- [packages/package-manager/test/dsh-example-package.test.ts](packages/package-manager/test/dsh-example-package.test.ts)

</details>



This leaf page details the Extension API, plugin architecture, effect seams, hooks runner, activation barriers, and testing harnesses in Agnes Harness (AGH). It defines how tools are registered, how effect seams decouple the kernel from underlying host infrastructure, how lifecycle hooks intercept agent loops, and how testkits validate extension boundaries.

---

## 1. The Extension API Surface (`defineTool` and `ToolContext`)

Extensions interact with the core engine through a tightly constrained API surface defined in `@agnes/extension-api`. The primary building blocks for tool contributions are `defineTool` and the `ToolContext` provided during execution.

Tool definitions encapsulate metadata (`ToolMeta`), parameter schemas (using TypeBox), and an asynchronous `execute` handler [packages/core/test/helpers/open-session.ts:68-82](). 

```
+-----------------------------------------------------------------+
|                       Tool Registry                             |
|  +--------------------+   +----------------------------------+  |
|  | defineTool(...)    |-->| ToolContext (fs, sandbox, log)   |  |
|  +--------------------+   +----------------------------------+  |
+-----------------------------------------------------------------+
```

Sources: `packages/core/test/helpers/open-session.ts:68-137`

---

## 2. Effect Seams and the Seam Workspace

Effect seams represent the architectural boundary between the deterministic core kernel and host-specific execution backends. As defined in `packages/core/src/effects/seams.ts`, there are eleven primary operational seams.

### The Seam Architecture

The kernel interacts with external capabilities exclusively via interfaces. Implementations are bound at session initialization based on user profiles and host constraints.

```
+---------------------------------------------------------------+
|                       Core Kernel                             |
|  +---------------------------------------------------------+  |
|  |                   SeamRuntime                           |  |
|  +---------------------------------------------------------+  |
+-------------------------------|-------------------------------+
                                | invokes
+-------------------------------v-------------------------------+
|                      Effect Seams                             |
|  - ApprovalSeam                                               |  |
|  - CheckpointSeam                                             |  |
|  - LedgerSeam                                                 |  |
|  - SandboxSeam (via SeamWorkspace)                            |  |
+---------------------------------------------------------------+
```

Sources: `packages/core/src/effects/seams.ts:1-165`, `packages/core/test/helpers/open-session.ts:180-185`

### Seam Consumption Access Control Matrix

As detailed in extension documentation, capabilities are strictly partitioned into **capabilities** (which can be lent or selectively exposed to extensions) and **decisions** (which remain exclusively within kernel control):

| # | Seam / Capability | Third-Party Extension Access | Notes |
|---|---|---|---|
| 1 | **sandbox** (`exec`, `confine`, `enforcement`) | Partial (`ctx.exec`, `ctx.sandbox.enforcement()`) | `fsPolicy` and full path resolvers are host-internal. |
| 2 | **artifacts** (`put`, `get`, `submitJob`, etc.) | Full (subject to `caps.artifacts`) | Tool context provides direct read/write channels. |
| 3 | **principals** (`authorize`) | Partial (`ctx.authorize`) | `resolve` is host-exclusive to prevent forged actor identity. |
| 4 | **ledger** (`record`, `projected`) | Read-only (`ctx.projections.readOwn`) | Direct `record` calls are forbidden; events flow via effect sandwiches. |
| 5 | **approval** / **verifier** / **repair** | None | Kernel-exclusive decisions; extensions cannot trigger raw verification prompts or overrides. |

Sources: `packages/extension-api/docs/seams.md:1-70`

---

## 3. Hooks and the Plugin Runtime (`hooks-runner`)

The hooks runner extension (`packages/base/extensions/hooks-runner`) evaluates Claude-Code compatible lifecycle hooks, dispatching events such as `tool_call`, `tool_result`, `before_step`, `UserPromptSubmit`, and `context` [packages/base/extensions/hooks-runner/test/extension.test.ts:73-91]().

### Hook Dispatch Flow

```
+---------------------------------------------------------------+
|                    Session / Agent Step                       |
|  +---------------------------------------------------------+  |
|  |                 hooksRunnerExtension                    |  |
|  +---------------------------------------------------------+  |
+-------------------------------|-------------------------------+
                                | invokes handler
+-------------------------------v-------------------------------+
|                  Subprocess / HTTP Runner                     |
|  - preparedHooksRunnerExtension()                             |  |
|  - Workspace Hook Sandbox Proxy                               |  |
+---------------------------------------------------------------+
```

Sources: `packages/base/extensions/hooks-runner/src/index.ts:1-522`, `packages/base/extensions/hooks-runner/test/extension.test.ts:1-178`

---

## 4. Activation Barriers and Security Enforcement

Extensions and tools must cross activation barriers before participating in agent execution:
1. **Manifest Validation**: Checked via `checkManifest` to ensure capabilities and schema versions match the host runtime range [packages/package-manager/test/dsh-example-package.test.ts:30-36]().
2. **Path Fencing**: Filesystem operations are strictly bound to workspace boundaries via `fencedFs` and path validation policies [packages/core/test/helpers/open-session.ts:26-35]().
3. **Execution Sandboxing**: Operating system execution primitives (such as Windows Job Objects or POSIX isolation) confine spawned subprocesses and enforce strict timeout semantics [packages/host/src/adapters/exec-win32.ts:8-88]().

Sources: `packages/package-manager/test/dsh-example-package.test.ts:1-84`, `packages/host/src/adapters/exec-win32.ts:1-88`, `packages/core/test/helpers/open-session.ts:21-36`

---

## 5. Testkits and Harness Mocking

The test infrastructure (`packages/host/testkit/`) provides robust fixtures for verifying extensions, wire caching, and seam integration without hitting live upstream providers [packages/host/testkit/index.ts:1-43]().

### Wire Capture and Test Host Architecture

```
+---------------------------------------------------------------+
|                    TestHost / Testkit                         |
|  +---------------------------------------------------------+  |
|  |                 createTestHost()                        |  |
|  +---------------------------------------------------------+  |
+-------------------------------|-------------------------------+
                                | records
+-------------------------------v-------------------------------+
|                     Wire Capture Layer                        |
|  - startWireCapture()                                         |  |
|  - expectExtends()                                            |  |
|  - sharedPrefix()                                             |  |
+---------------------------------------------------------------+
```

Sources: `packages/host/testkit/index.ts:1-163`, `packages/host/testkit/wire-capture.ts:1-180`, `packages/host/test/cache-prefix/baseline.test.ts:33-132`

---

# Page: Built-in Tools (tools-core / tools-search)

# Built-in Tools (tools-core / tools-search)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/adapters/pi/providers/agnes-ai.ts](packages/ai/src/adapters/pi/providers/agnes-ai.ts)
- [packages/ai/test/api-key-provider-registry.test.ts](packages/ai/test/api-key-provider-registry.test.ts)
- [packages/base/extensions/loop-hygiene/src/verifier.ts](packages/base/extensions/loop-hygiene/src/verifier.ts)
- [packages/base/extensions/loop-hygiene/test/verifier.test.ts](packages/base/extensions/loop-hygiene/test/verifier.test.ts)
- [packages/base/extensions/tools-core/src/guards/output.ts](packages/base/extensions/tools-core/src/guards/output.ts)
- [packages/base/extensions/tools-core/src/tools/edit.ts](packages/base/extensions/tools-core/src/tools/edit.ts)
- [packages/base/extensions/tools-core/src/tools/read.ts](packages/base/extensions/tools-core/src/tools/read.ts)
- [packages/base/extensions/tools-core/src/tools/write.ts](packages/base/extensions/tools-core/src/tools/write.ts)
- [packages/base/extensions/tools-core/test/output-guard.test.ts](packages/base/extensions/tools-core/test/output-guard.test.ts)
- [packages/base/extensions/tools-core/test/read.test.ts](packages/base/extensions/tools-core/test/read.test.ts)
- [packages/base/extensions/tools-core/test/write-edit.test.ts](packages/base/extensions/tools-core/test/write-edit.test.ts)
- [packages/base/extensions/tools-search/src/tools/grep.ts](packages/base/extensions/tools-search/src/tools/grep.ts)
- [packages/base/extensions/tools-search/test/search.test.ts](packages/base/extensions/tools-search/test/search.test.ts)
- [packages/base/fixtures/tool-schemas/HASH-tools-search](packages/base/fixtures/tool-schemas/HASH-tools-search)
- [packages/code/prompts/coding-doctrine.md](packages/code/prompts/coding-doctrine.md)
- [packages/code/test/prompts.test.ts](packages/code/test/prompts.test.ts)
- [packages/core/test/verifier-continuation.test.ts](packages/core/test/verifier-continuation.test.ts)
- [packages/core/test/verify-input.test.ts](packages/core/test/verify-input.test.ts)

</details>



The purpose and scope of `tools-core` and `tools-search` is to supply the agent harness with primitive workspace capabilities: reading files, writing/overwriting content, performing precise string-replacement edits, guarding against unbounded model output or prompt context explosion, and searching/walking repository trees (`grep`, `find`, `ls`). These tools are implemented as core extensions using the `@agnes/extension-api` `defineTool` contract [packages/base/extensions/tools-core/src/tools/write.ts:1-12](), [packages/base/extensions/tools-core/src/tools/read.ts:1-1](), [packages/base/extensions/tools-search/test/search.test.ts:88-91]().

---

## 1. Core File Tools (`tools-core`)

The `tools-core` package provides foundational file operations: `read`, `write`, and `edit`. These tools interact with the workspace filesystem through `ctx.fs` and maintain consistency using file locks and version observation guards [packages/base/extensions/tools-core/src/tools/write.ts:30-31](), [packages/base/extensions/tools-core/src/tools/read.ts:102-102]().

### The `write` Tool
`writeTool` creates or overwrites files. It enforces concurrency safety via `withFileLock`, checks for stale reads using `observedVersion` / `versionOf`, and guards against truncated outputs using `looksTruncated` [packages/base/extensions/tools-core/src/tools/write.ts:12-79]().

```mermaid
graph TD
    A["ModelCall: write"] --> B["normalizeWorkspacePath"]
    B --> C["withFileLock"]
    C --> D["ctx.fs.read (old bytes)"]
    D --> E["observedVersion check"]
    E -->|Stale| F["Return FS_STALE_VERSION Error"]
    E -->|Fresh| G["looksTruncated check"]
    G -->|Truncated| H["Return Truncation Error"]
    G -->|Valid| I["ctx.fs.write"]
    I --> J["observe session version"]
    J --> K["Return ToolResult (success)"]

    subgraph "Code Entity Space"
      B -->|Calls| L["normalizeWorkspacePath()"]
      C -->|Calls| M["withFileLock()"]
      E -->|Calls| N["observedVersion()"]
      G -->|Calls| O["looksTruncated()"]
      I -->|Calls| P["ctx.fs.write()"]
      J -->|Calls| Q["observe()"]
    end
```
*Sources: [packages/base/extensions/tools-core/src/tools/write.ts:1-105](), [packages/base/extensions/tools-core/test/write-edit.test.ts:1-86]()*

### The `edit` Tool
`editTool` applies exact string replacement patches (`oldText` to `newText`) across files [packages/base/extensions/tools-core/src/tools/edit.ts:28-71](). It ensures that every `oldText` occurs exactly once (preventing ambiguity) and verifies that the resulting text is not truncated [packages/base/extensions/tools-core/src/tools/edit.ts:64-73]().

### The `read` Tool
`readTool` reads workspace files or session attachments, returning line-numbered outputs restricted by `MAX_READ_BYTES` (4 MiB) [packages/base/extensions/tools-core/src/tools/read.ts:1-12](). It checks for binary content via `isBinary` (scanning the first 8 KiB for `NUL` bytes) and handles text wrapping and spilled artifacts [packages/base/extensions/tools-core/src/tools/read.ts:35-126]().

*Sources: [packages/base/extensions/tools-core/src/tools/write.ts:1-105](), [packages/base/extensions/tools-core/src/tools/edit.ts:1-98](), [packages/base/extensions/tools-core/src/tools/read.ts:1-126]*

---

## 2. Output Guards and Spill Mechanics

To prevent tool outputs from flooding the agent context window, `guardOutput` enforces byte and line thresholds (`OUTPUT_LIMITS`, `DEFAULT_OUTPUT_MAX_BYTES`) [packages/base/extensions/tools-core/src/guards/output.ts:1-35](). When content exceeds these limits, the full text is pushed to the artifact store, and the model receives a truncated head-and-tail summary containing an artifact locator (`artifact://<sha256>?size=<bytes>`) [packages/base/extensions/tools-core/src/guards/output.ts:37-119](), [packages/base/extensions/tools-core/test/output-guard.test.ts:46-114]().

```mermaid
graph TD
    A["Tool Execution Output"] --> B["guardOutput()"]
    B --> C{"Exceeds maxBytes or maxLines?"}
    C -->|No| D["Return full text (truncated: false)"]
    C -->|Yes| E["ctx.artifacts.put()"]
    E --> F["cutHead() & cutTail() (UTF-8 safe)"]
    F --> G["Build Spill Locator: artifact://sha256?size=bytes"]
    G --> H["Return summary with spill note (truncated: true)"]

    subgraph "Code Entity Space"
      B -->|Evaluates| I["outputLimits()"]
      E -->|Invokes| J["ctx.artifacts.put"]
      F -->|Calls| K["cutHead() / cutTail()"]
      G -->|Calls| L["spillLocator()"]
    end
```
*Sources: [packages/base/extensions/tools-core/src/guards/output.ts:1-130](), [packages/base/extensions/tools-core/test/output-guard.test.ts:1-150]()*

---

## 3. Search and Discovery Tools (`tools-search`)

The `tools-search` package implements repository exploration tools: `grep`, `find`, and `ls`, backed by a robust directory walker (`walk`) [packages/base/extensions/tools-search/test/search.test.ts:88-91]().

### Walk and Glob Matching
The `walk` generator iterates over workspace entries in a deterministic collation order (sorted by code point) while respecting ignore rules, skipping symlinks to prevent directory traversal escapes, and reporting truncation limits [packages/base/extensions/tools-search/test/search.test.ts:46-84](). Glob patterns are compiled via `globToRegExp`, ensuring literal dots and standard wildcard behaviors (`**`, `*`, `?`) [packages/base/extensions/tools-search/test/search.test.ts:30-44]().

```mermaid
graph TD
    A["Search Request: grepTool.execute"] --> B["walk() generator"]
    B --> C["Filter: skip node_modules & binary files"]
    C --> D["globToRegExp matching"]
    D --> E["RegExp test on file lines"]
    E --> F["Guard output with max matches limit"]
    F --> G["Return ToolResult (hits + context lines)"]

    subgraph "Code Entity Space"
      B -->|Invokes| H["walk()"]
      D -->|Calls| I["globToRegExp()"]
      E -->|Reads via| J["loadSpilledLines() / fs.read"]
      F -->|Guarded by| K["guardOutput()"]
    end
```
*Sources: [packages/base/extensions/tools-search/test/search.test.ts:1-149]*

---

## 4. Schema Validation and Tool Definitions

All built-in tools define their parameter schemas and metadata blocks (`meta`), specifying whether they are read-only (`isReadOnly`), destructive (`isDestructive`), concurrency-safe (`isConcurrencySafe`), or require approval (`requiresApproval`) [packages/base/extensions/tools-core/src/tools/write.ts:17-26](), [packages/base/extensions/tools-core/src/tools/read.ts:130-141](), [packages/base/extensions/tools-search/test/search.test.ts:88-91](). Schema fixtures and hashes (e.g., `HASH-tools-search`) ensure wire protocol stability across harness versions [packages/base/fixtures/tool-schemas/HASH-tools-search]().

*Sources: [packages/base/extensions/tools-core/src/tools/write.ts:12-26](), [packages/base/extensions/tools-core/src/tools/read.ts:130-141](), [packages/base/extensions/tools-search/test/search.test.ts:87-91](), [packages/base/fixtures/tool-schemas/HASH-tools-search]()*

---

# Page: Skills and MCP Integration

# Skills and MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/mcp.md](docs/guide/mcp.md)
- [docs/guide/mcp.zh-CN.md](docs/guide/mcp.zh-CN.md)
- [packages/base/extensions/hooks-runner/src/index.ts](packages/base/extensions/hooks-runner/src/index.ts)
- [packages/base/extensions/hooks-runner/test/extension.test.ts](packages/base/extensions/hooks-runner/test/extension.test.ts)
- [packages/base/extensions/mcp-server/src/supervisor.ts](packages/base/extensions/mcp-server/src/supervisor.ts)
- [packages/base/extensions/mcp-server/test/supervisor.test.ts](packages/base/extensions/mcp-server/test/supervisor.test.ts)
- [packages/base/extensions/skills/src/frontmatter.ts](packages/base/extensions/skills/src/frontmatter.ts)
- [packages/base/extensions/skills/src/page.ts](packages/base/extensions/skills/src/page.ts)
- [packages/base/extensions/skills/src/runtime.ts](packages/base/extensions/skills/src/runtime.ts)
- [packages/base/src/mcp/register.ts](packages/base/src/mcp/register.ts)
- [packages/base/test/mcp/register.test.ts](packages/base/test/mcp/register.test.ts)
- [packages/base/test/skills/discovery.test.ts](packages/base/test/skills/discovery.test.ts)
- [packages/base/test/skills/page.test.ts](packages/base/test/skills/page.test.ts)
- [packages/base/test/skills/runtime.test.ts](packages/base/test/skills/runtime.test.ts)
- [packages/cli/test/built-resource-mcp.e2e.test.ts](packages/cli/test/built-resource-mcp.e2e.test.ts)
- [packages/cli/test/dbh-verify-m-b.test.ts](packages/cli/test/dbh-verify-m-b.test.ts)
- [packages/cli/test/resume-flow.test.ts](packages/cli/test/resume-flow.test.ts)
- [packages/code/test/sdk-memo.test.ts](packages/code/test/sdk-memo.test.ts)
- [packages/daemon/test/mcp-manage-requests.test.ts](packages/daemon/test/mcp-manage-requests.test.ts)
- [packages/host/test/assemble/plugin-extension.test.ts](packages/host/test/assemble/plugin-extension.test.ts)
- [packages/package-manager/test/dsh-example-package.test.ts](packages/package-manager/test/dsh-example-package.test.ts)
- [packages/resource-control-store/test/skills-control.test.ts](packages/resource-control-store/test/skills-control.test.ts)
- [tools/test-fixtures/windows-console.py](tools/test-fixtures/windows-console.py)

</details>



The purpose of this page is to document the technical implementation of skill discovery, validation, and runtime execution, alongside the Model Context Protocol (MCP) client connection, tool registration, supervisor architecture, and resource control mechanisms within Agnes Harness (AGH).

---

## 1. Skill Discovery, Frontmatter, and Runtime

Skill packages in Agnes are structured Markdown files (`SKILL.md`) parsed for frontmatter metadata and body instructions. The discovery engine scans a fixed set of prioritized root directories known as the frozen five roots (`FIVE_SKILL_ROOTS`), enforcing path separation and deterministic identity hashing [packages/base/test/skills/discovery.test.ts:57-85]().

The discovery workflow scans workspace and user roots:
1. `workspace-agnes` (Priority 500)
2. `user-agnes` (Priority 400)
3. `user-agents` (Priority 300)
4. `user-claude` (Priority 200)
5. `user-codex` (Priority 100)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Skill Discovery Pipeline"
      A["SkillFilesystem"] --> B["discoverSkillRoot"]
      B --> C["discoverPackageSkill"]
      C --> D["frontmatterParser"]
      D --> E["SkillCatalogCandidate"]
    end
    subgraph "CodeEntitySpace: Modules"
      A --> F["packages/base/extensions/skills/src/discover.js"]
      D --> G["packages/base/extensions/skills/src/frontmatter.js"]
      E --> H["packages/resource-control-store/src/adapters.js"]
    end
```
*Sources: `packages/base/test/skills/discovery.test.ts`, `packages/base/extensions/skills/src/discover.js`*

Malformed files, oversize payloads exceeding `MAX_SKILL_FILE_BYTES` or `MAX_SKILL_BODY_BYTES`, and invalid static descriptions trigger graceful skipping without exposing internal file paths or raw secrets [packages/base/test/skills/discovery.test.ts:126-150]().

Sources: `packages/base/test/skills/discovery.test.ts`, `packages/base/extensions/skills/src/discover.js`, `packages/base/extensions/skills/src/frontmatter.js`

---

## 2. Skill Resource Control and Management

Skills are governed through the resource control subsystem (`@agnes/resource-control-store`), ensuring that refreshing catalogs, setting trust levels (`untrusted`, `trusted`), and modifying desired states (`enabled`, `disabled`) remain idempotent and auditable [packages/resource-control-store/test/skills-control.test.ts:80-143]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Resource Control Operations"
      SR["_agnes/v1/skills.refresh"] --> SC["createSkillResourceStore"]
      SC --> RC["ResourceControlService"]
      RC --> DB["DurableSnapshotStore"]
    end
    subgraph "CodeEntitySpace: Implementation"
      SR --> S1["packages/resource-control-store/test/skills-control.test.ts"]
      SC --> S2["packages/resource-control-store/src/"]
    end
```
*Sources: `packages/resource-control-store/test/skills-control.test.ts`*

The resource control store maintains admission barriers, notifying session lifecycle listeners only after successful durable publication of resource snapshots [packages/resource-control-store/test/skills-control.test.ts:160-182]().

Sources: `packages/resource-control-store/test/skills-control.test.ts`

---

## 3. Model Context Protocol (MCP) Registration and Tool Normalization

MCP integration bridges external tool servers with Agnes core. The registration engine (`registerRemoteToolsStrict`) connects to MCP servers, discovers catalog items, checks validation limits, and registers tools against the extension API (`ExtensionAPI`) [packages/base/src/mcp/register.ts:36-71, packages/base/test/mcp/register.test.ts:145-173]().

To avoid name collisions between servers whose identifiers sanitize to identical strings, tool names are prefixed using a collision-resistant local prefix function (`mcpLocalToolPrefix`) [packages/base/test/mcp/register.test.ts:139-173]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: MCP Tool Registration Flow"
      MC["McpConnection.listTools"] --> NS["mcpLocalToolPrefix"]
      NS --> CH["registerRemoteToolsStrict"]
      CH --> EX["ExtensionAPI.registerTool"]
    end
    subgraph "CodeEntitySpace: Modules"
      MC --> F1["packages/base/src/mcp/register.js"]
      NS --> F2["packages/base/src/mcp/naming.js"]
      CH --> F3["packages/base/test/mcp/register.test.js"]
    end
```
*Sources: `packages/base/src/mcp/register.ts`, `packages/base/src/mcp/naming.js`, `packages/base/test/mcp/register.test.ts`*

Media handling within MCP execution paths enforces strict limits defined by `McpMediaLimits` (bounding image bytes, dimensions, aggregate sizes, and block counts) to prevent memory exhaustion and injection of unvalidated binary objects [packages/base/src/mcp/register.ts:47-51, packages/base/test/mcp/register.test.ts:43-50]().

Sources: `packages/base/src/mcp/register.ts`, `packages/base/test/mcp/register.test.ts`

---

## 4. MCP Supervisors and Resource Control Rows

MCP servers are managed by the daemon supervisor layer (`createMcpManageRequests`), which handles proposals, commitments, permission prompts, and connection state transitions [packages/daemon/test/mcp-manage-requests.test.ts:13-73]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: MCP Supervision Lifecycle"
      REQ["createMcpManageRequests"] --> PREP["Action: prepare"]
      PREP --> CMT["Action: commit"]
      CMT --> REC["ResourceControlStore.reconcile"]
      REC --> STAT["Action: status"]
    end
    subgraph "CodeEntitySpace: Implementation"
      REQ --> M1["packages/daemon/src/supervisor/mcp-manage-requests.js"]
      REC --> M2["packages/resource-control-store/src/"]
    end
```
*Sources: `packages/daemon/test/mcp-manage-requests.test.ts`*

The supervisor validates deployment policies, checks allowlists (such as `AGNES_MCP_STDIO_ALLOWLIST`), and manages worker state snapshots without blocking active conversation turns during background reconciliation [packages/daemon/test/mcp-manage-requests.test.ts:100-178]().

Sources: `packages/daemon/test/mcp-manage-requests.test.ts`, `packages/daemon/src/supervisor/mcp-manage-requests.js`

---

# Page: Package Manager and Resource Control

# Package Manager and Resource Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/adapters/pi/codex.ts](packages/ai/src/adapters/pi/codex.ts)
- [packages/daemon/src/packages/admin-surface.ts](packages/daemon/src/packages/admin-surface.ts)
- [packages/daemon/src/storage/session-preferences.ts](packages/daemon/src/storage/session-preferences.ts)
- [packages/daemon/src/supervisor/mcp-manage-requests.ts](packages/daemon/src/supervisor/mcp-manage-requests.ts)
- [packages/daemon/src/supervisor/plugin-manage-requests.ts](packages/daemon/src/supervisor/plugin-manage-requests.ts)
- [packages/daemon/src/supervisor/worker-link.ts](packages/daemon/src/supervisor/worker-link.ts)
- [packages/daemon/test/admin-surface.test.ts](packages/daemon/test/admin-surface.test.ts)
- [packages/daemon/test/resource-admin-surface.test.ts](packages/daemon/test/resource-admin-surface.test.ts)
- [packages/host/src/codex-login.ts](packages/host/src/codex-login.ts)
- [packages/host/src/resources/skill-install.ts](packages/host/src/resources/skill-install.ts)
- [packages/package-manager/src/copy-tree.ts](packages/package-manager/src/copy-tree.ts)
- [packages/package-manager/src/manager.ts](packages/package-manager/src/manager.ts)
- [packages/package-manager/src/runtime-snapshots.ts](packages/package-manager/src/runtime-snapshots.ts)
- [packages/package-manager/src/sources.ts](packages/package-manager/src/sources.ts)
- [packages/package-manager/test/integrity.test.ts](packages/package-manager/test/integrity.test.ts)
- [packages/package-manager/test/runtime-snapshots.test.ts](packages/package-manager/test/runtime-snapshots.test.ts)
- [packages/resource-control-web/test/resource-admin-dom.test.ts](packages/resource-control-web/test/resource-admin-dom.test.ts)
- [packages/web/test/serve.test.ts](packages/web/test/serve.test.ts)

</details>



This page details the implementation of the package management subsystem, cryptographic integrity checks, runtime snapshots, execution isolation, and resource-control components (`@agnes/package-manager`, `@agnes/resource-control-store`, `@agnes/resource-control-runtime`, and admin surfaces).

---

## 1. Package Sources, Integrity and Snapshots

The package management subsystem handles external and local package sources, verifies bundle authenticity using cryptographic hashes, and manages runtime state snapshots.

Packages are retrieved from explicit sources and verified for content integrity. The package manager ensures that installed trees and snapshots are isolated from host corruption and tracked with immutable identifiers.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Package Sources"] --> B["Integrity Verification"]
      B --> C["Runtime Snapshots"]
    end
    subgraph "Code Entity Space"
      D["sources.ts"] --> E["manager.ts"]
      E --> F["runtime-snapshots.ts"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Diagram 1: Natural Language to Code Mapping for Package Management*

Sources: `[packages/package-manager/src/sources.ts]()`, `[packages/package-manager/src/manager.ts](), [packages/package-manager/src/runtime-snapshots.ts]()`

---

## 2. Admin Surfaces and BFF Routing

The daemon exposes specialized admin surfaces for plugins and resource control. These surfaces provide secure Backend-For-Frontend (BFF) endpoints that enforce exact-origin checks, CSRF defenses, payload size caps, and strict schema validation before forwarding requests to internal services.

The package admin surface (`createAdminSurface`) maps HTTP routes to canonical RPC method names via an explicit action registry:

```typescript
export const ACTIONS = {
  'catalog/list': '_agnes/v1/packages.catalog.list',
  'catalog/get': '_agnes/v1/packages.catalog.get',
  list: '_agnes/v1/packages.list',
  inspect: '_agnes/v1/packages.inspect',
  install: '_agnes/v1/packages.install',
  trust: '_agnes/v1/packages.trust',
  ...
} as const satisfies Record<string, PackageAdminMethodName>
```
`[packages/daemon/src/packages/admin-surface.ts:17-39]()`

The admin surface checks `Sec-Fetch-Site`, `Origin`, and strict content-type headers to prevent unauthorized cross-origin execution, rejecting oversized bodies (`> 1_048_576` bytes) with a `413` status code.

```mermaid
graph TD
    subgraph "Admin Surface Routing"
      Req["Incoming HTTP Request"] --> OriginCheck["Origin & Sec-Fetch-Site Check"]
      OriginCheck -->|Valid| SizeCheck["Body Size Limit Check <= 1MB"]
      SizeCheck -->|Pass| RouteMap["ACTIONS Map Lookup"]
      RouteMap --> SDKInvoke["Invoke Private Node SDK"]
    end
    OriginCheck -->|Fail| Err403["403 Forbidden"]
    SizeCheck -->|Fail| Err413["413 Payload Too Large"]
```
*Diagram 2: Admin Surface Request Routing and Security Checks*

Sources: `[packages/daemon/src/packages/admin-surface.ts:110-162](), [packages/daemon/test/admin-surface.test.ts:65-174]()`

---

## 3. Resource Control Store and Runtime

Resource control manages Model Context Protocol (MCP) server definitions, trust states, and active connections.

### MCP Management Requests
The daemon supervisor routes MCP management actions through `createMcpManageRequests`, which validates connection authority, checks deployment policies, and executes administrative RPC methods against the underlying resource control store.

```typescript
export function createMcpManageRequests(options: {
  directory: string
  profile: string
  service: ResourceControlService
  store?: ResourceControlStore
  authority?: ResourceAuthorityResolver
  ...
})
```
`[packages/daemon/src/supervisor/mcp-manage-requests.ts:62-71]()`

### Plugin Management
Similarly, plugin lifecycle actions (prepare, commit, status, cancel) are channeled through `createPluginManageRequests`, which maintains onboarding receipts under a protected directory (`plugin-onboarding`) with restricted permissions (`0o700` directories, `0o600` files).

```typescript
export function createPluginManageRequests(options: {
  directory: string
  profile: string
  service(): PackageAdminService | undefined
  current(key: string): ConnectionState | undefined
  ...
})
```
`[packages/daemon/src/supervisor/plugin-manage-requests.ts:46-53]()`

Sources: `[packages/daemon/src/supervisor/mcp-manage-requests.ts:62-82](), [packages/daemon/src/supervisor/plugin-manage-requests.ts:46-64]()`

---

## 4. Worker Integration and Framing

Workers execute isolated tool handlers and communicate with the supervisor over a newline-delimited JSON (JSONL) framing protocol. The `WorkerSessionChannel` multiplexes session-scoped commands while `WorkerLink` coordinates process-wide health and event routing.

```typescript
export class WorkerSessionChannel {
  readonly hello: Promise<SessionOpenResult>
  private closed = false

  constructor(
    readonly sessionKey: string,
    private readonly worker: WorkerLink,
    open: Readonly<{
      binding: WorkspaceBindingFrame
      preset?: string
      resume?: boolean
      parent?: { key: string; boundarySeq: number }
    }>,
    private readonly onClosed?: () => void,
  ) {
    this.hello = worker.openSession(sessionKey, open)
  }
  ...
}
```
`[packages/daemon/src/supervisor/worker-link.ts:20-37]()`

Sources: `[packages/daemon/src/supervisor/worker-link.ts:20-73]()`

---

# Page: Example Plugins and Skins

# Example Plugins and Skins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/develop/skins.md](docs/develop/skins.md)
- [docs/develop/skins.zh-CN.md](docs/develop/skins.zh-CN.md)
- [packages/base/src/ecosystem.ts](packages/base/src/ecosystem.ts)
- [packages/channels/src/runner/ref-store.ts](packages/channels/src/runner/ref-store.ts)
- [packages/channels/test/boundary.test.ts](packages/channels/test/boundary.test.ts)
- [packages/channels/test/ref-store.test.ts](packages/channels/test/ref-store.test.ts)

</details>



This page provides a comprehensive technical walkthrough of the `examples/packages` directory in Agnes Harness (AGH), focusing on client panels, Dynamic Slot Harness (DSH) examples, hot services, skin packages, and the `mars-world` demo ecosystem. Agnes plugins extend core backend capabilities, while skins provide pure data-driven styling and theming without executing arbitrary browser code.

---

## 1. Skin Architecture and Data-Only Contracts

Skins alter the appearance of the Agnes Web interface entirely through data (`docs/develop/skins.md:7`): they comprise a stylesheet, optional image or font assets, and optional semantic token overrides. A skin **does not execute code** (`docs/develop/skins.md:7`). 

Package formats register a plugin row via `package.json` and bind a data-only client descriptor (`docs/develop/skins.md:21-34`):

```json
{
  "name": "my-agh-skin",
  "version": "0.1.0",
  "type": "module",
  "exports": "./index.mjs",
  "agnes": {
    "plugins": [{ "id": "ext:my-agh-skin/main", "export": "main" }],
    "clientDescriptors": [{ "rowId": "ext:my-agh-skin/main", "path": "./extensions/main/agnes.client.json" }]
  }
}
```

The exported entry `index.mjs` yields an empty plugin row (`export const main = { apply() {} }`), while the client descriptor registers the skin metadata (`docs/develop/skins.md:36-44`):

```json
{
  "skins": [{ "id": "midnight", "name": "Midnight", "css": "./skins/midnight/skin.css" }]
}
```

### Key Skin Rules
- `clientDescriptors.rowId` must precisely match the plugin row ID (`docs/develop/skins.md:63`).
- The `css` property must point to a package-relative path starting with `./` containing no parent directory traversals (`..`), drive letters, or backslashes (`docs/develop/skins.md:64`).
- Skin IDs cannot conflict with built-in theme keywords (`light`, `dark`, `system`, `none`) and must be globally unique across installed skins (`docs/develop/skins.md:65`).

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]

    NL1["SkinPackageManifest"] --> CE1["package.json"]
    NL2["ClientDescriptor"] --> CE2["agnes.client.json"]
    NL3["SkinStylesheets"] --> CE3["skin.css"]
    NL4["StyleInjection"] --> CE4["adoptedStyleSheets"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `docs/develop/skins.md:7-44`*

Sources: `docs/develop/skins.md:7-66`

---

## 2. Region Hooks and Stable Selector Contracts

To prevent internal UI refactoring from breaking third-party skins, Agnes exposes versioned structural selectors known as **region hooks** (`data-agnes-region`) rather than relying on brittle internal class names or DOM IDs (`docs/develop/skins.md:69-71`).

| Hook | Element | Pages |
| --- | --- | --- |
| `app` | `body` | All three pages (`docs/develop/skins.md:75`) |
| `topbar` | Page `header` | All three pages (`docs/develop/skins.md:76`) |
| `dialog` | `dialog` (9 in workbench / 4 in plugin management / 3 in Skills and MCP) | All three pages (`docs/develop/skins.md:77`) |
| `sidebar` | `aside.sidebar` | Workbench (`docs/develop/skins.md:78`) |
| `conversation` | Conversation wrapper | Workbench (`docs/develop/skins.md:79`) |
| `trace` | Execution trace `aside` | Workbench (`docs/develop/skins.md:80`) |
| `rightbar` | Right extension panel `aside` | Workbench (`docs/develop/skins.md:81`) |
| `transcript` | Conversation list container | Workbench (`docs/develop/skins.md:82`) |
| `empty-state` | Empty state | Workbench (`docs/develop/skins.md:83`) |
| `approval` | Approval area | Workbench (`docs/develop/skins.md:84`) |
| `composer` | Input wrapper `form` | Workbench (`docs/develop/skins.md:85`) |
| `composer-input` | Input `textarea` | Workbench (`docs/develop/skins.md:86`) |
| `icon` | Interface icon `svg` (26 in workbench) | Workbench (`docs/develop/skins.md:87`) |
| `settings-pane` | Settings section (6 in workbench) | Workbench (`docs/develop/skins.md:88`) |

Skins apply across three primary workbench pages: the main workbench (`/`), plugin management (`/admin/plugins`), and Skills/MCP (`/admin/resources`) (`docs/develop/skins.md:90`).

### Icon Masking and Font Injection
Icons are stroke-based SVGs using `stroke: currentColor`. To replace an icon graphic while preserving theme color reactivity, skins use CSS masks (`docs/develop/skins.md:95-97`):

```css
[data-agnes-region="icon"] {
  stroke: none;
  background-color: currentColor;
  mask: url("assets/glyph.png") center / contain no-repeat;
}
.dark [data-agnes-region="icon"] {
  background-color: var(--agnes-text-primary);
}
```

Custom fonts are loaded via standard `@font-face` declarations pointing to package-relative `.woff2` files (`docs/develop/skins.md:117-132`).

Sources: `docs/develop/skins.md:69-132`

---

## 3. Specificity, Stylesheet Injection, and Semantic Tokens

Skin stylesheets are injected dynamically via `adoptedStyleSheets`, placing them strictly after document stylesheets in cascade order (`docs/develop/skins.md:138-140`). Base styles target `data-agnes-region` selectors with specificity `(0,1,0)`, matching element ID rules without requiring `!important` (`docs/develop/skins.md:138-140`).

### Semantic Token Whitelist
Semantic variables govern surface coloring and are validated against generated definitions in `packages/web/public/style.css` (`docs/develop/skins.md:158-160`). Key tokens include:
- `--agnes-brand-primary`, `--agnes-brand-focus-ring` (`docs/develop/skins.md:163-164`)
- `--agnes-text-primary`, `--agnes-text-secondary`, `--agnes-text-disabled` (`docs/develop/skins.md:166-169`)
- `--agnes-bg-page`, `--agnes-bg-surface`, `--agnes-bg-card` (`docs/develop/skins.md:173-176`)
- `--agnes-input-surface`, `--agnes-input-border` (`docs/develop/skins.md:184-187`)

```mermaid
graph TD
    sub3["NaturalLanguageSpace"]
    sub4["CodeEntitySpace"]

    NL_Skin["SkinStylesheet"] --> CE_Adopt["adoptedStyleSheets"]
    NL_Token["SemanticToken"] --> CE_Style["packages/web/public/style.css"]
    NL_Hook["RegionHookSelector"] --> CE_Region["data-agnes-region"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `docs/develop/skins.md:138-161`*

Sources: `docs/develop/skins.md:138-242`

---

## 4. Ecosystem Extension Runtime and Example Packages

Plugins and hot services integrate into the AGH daemon architecture through extension factories defined in `packages/base/src/ecosystem.ts`. The ecosystem initializer `createEcosystemExtensions()` constructs core functional components such as the hooks runner, refine queue, subagent management, and skill loaders (`packages/base/src/ecosystem.ts:79-103`).

```typescript
export function createEcosystemExtensions(init: SeamInitContext): {
  hooksRunner(deps?: HooksRunnerEcosystemDeps): ExtensionFactory
  refine(): ExtensionFactory
  subagent(): ExtensionFactory
  skills(): ExtensionFactory
} {
  return {
    hooksRunner: (deps = {}) =>
      hooksRunnerExtension(init, {
        map: deps.map ?? generatedHookMap,
        workspaceSnapshots: true,
        ...(deps.sandbox === undefined ? {} : { sandbox: deps.sandbox }),
        ...(deps.http === undefined ? {} : { http: deps.http }),
      }),
    refine: () => {
      const queue = new RefineQueue(init.adapters.storage.table('refine_queue'))
      const rawMax = (init.profile.preset.harness as { queue_max?: unknown } | undefined)?.queue_max ?? 20
      if (!Number.isSafeInteger(rawMax) || (rawMax as number) < 0)
        throw new Error('harness.queue_max must be a non-negative safe integer')
      return createRefineExtension(createRefineHarness(queue, rawMax as number))
    },
    subagent: () => defineSubagentExtension(init),
    skills: () => skillsExtension(init),
  }
}
```

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]

    NL_Eco["EcosystemExtensionHost"] --> CE_Eco["createEcosystemExtensions"]
    NL_Hooks["HooksRunnerService"] --> CE_Hooks["hooksRunnerExtension"]
    NL_Refine["RefineQueueManager"] --> CE_Refine["createRefineExtension"]
    NL_Skills["SkillsLoaderRuntime"] --> CE_Skills["skillsExtension"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `packages/base/src/ecosystem.ts:79-103`*

Sources: `packages/base/src/ecosystem.ts:79-103`

---

## 5. Persistence and Durable Refs in Extension Workflows

Client panels and channel integrations often rely on secondary stores for asynchronous task coordination and message reference mapping. For instance, `RefStore` manages durable message delivery references in SQLite with WAL mode enabled (`packages/channels/src/runner/ref-store.ts:26-39`):

```typescript
export class RefStore {
  private readonly db: DatabaseSync
  private readonly clock: () => number
  private closed = false

  constructor(path: string, options: { clock?: () => number } = {}) {
    this.clock = options.clock ?? Date.now
    this.db = new DatabaseSync(path)
    this.db.exec('PRAGMA journal_mode = WAL')
    if (darwin) this.db.exec('PRAGMA checkpoint_fullfsync = ON')
    this.migrate()
  }
...
```

This guarantees durability across server restarts, isolating session nodes and tracking content hashes reliably for extension-driven UI cards and hot services.

Sources: `packages/channels/src/runner/ref-store.ts:26-171`

---

# Page: Models, Prompts and Providers

# Models, Prompts and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/adapters/pi/index.ts](packages/ai/src/adapters/pi/index.ts)
- [packages/ai/src/adapters/pi/translate.ts](packages/ai/src/adapters/pi/translate.ts)
- [packages/ai/src/guard.ts](packages/ai/src/guard.ts)
- [packages/ai/src/provider.ts](packages/ai/src/provider.ts)
- [packages/ai/test/guard.test.ts](packages/ai/test/guard.test.ts)
- [packages/ai/test/pi-errors.test.ts](packages/ai/test/pi-errors.test.ts)
- [packages/ai/test/sent-body-matrix.test.ts](packages/ai/test/sent-body-matrix.test.ts)
- [packages/ai/test/usage.test.ts](packages/ai/test/usage.test.ts)
- [packages/code/prompts/environment.md](packages/code/prompts/environment.md)
- [packages/code/src/extensions/code-mode/environment.ts](packages/code/src/extensions/code-mode/environment.ts)
- [packages/code/src/extensions/code-mode/prompts.ts](packages/code/src/extensions/code-mode/prompts.ts)
- [packages/code/test/prompt-host.test.ts](packages/code/test/prompt-host.test.ts)
- [packages/code/test/prompt-operation.test.ts](packages/code/test/prompt-operation.test.ts)
- [packages/core/test/derive.test.ts](packages/core/test/derive.test.ts)
- [packages/host/test/cache-prefix/cross-session.test.ts](packages/host/test/cache-prefix/cross-session.test.ts)
- [packages/protocol/fixtures/events/i2-types.jsonl](packages/protocol/fixtures/events/i2-types.jsonl)
- [packages/protocol/schema/resource-control.json](packages/protocol/schema/resource-control.json)
- [packages/resource-control-contracts/src/gen/resource-control.ts](packages/resource-control-contracts/src/gen/resource-control.ts)

</details>



The Models, Prompts, and Providers subsystem handles the interface between Agnes Harness (AGH) and external Large Language Models. It manages vendor adapters (`pi`), provider registries, API keys and secure credentials, usage accounting, error classification, and deterministic prompt assembly via code mode operations.

For detailed technical references, refer to the child pages:
- [AI Provider Adapters](#9.1) — Pi adapter architecture, provider registry, credential resolution, usage accounting, guards, and error mapping.
- [Prompt Assembly and Code Mode](#9.2) — Prompt host, coding doctrine, environment prompts, presets matrix, and cache prefix behavior.

---

## 9.1 AI Provider Adapters

The AI adapter layer abstracts vendor-specific wire protocols, normalizing them into a unified stream of inference events [packages/ai/src/adapters/pi/index.ts:1-21](). Through the `PiAdapter` and `ManualRoute` configurations, Agnes routes requests to OpenAI, Anthropic, Bedrock, Vertex, or custom gateways while enforcing security invariants like absolute URL validation [packages/ai/src/adapters/pi/index.ts:106-118]() and credential separation [packages/ai/src/adapters/pi/index.ts:77-88]().

The inference lifecycle [packages/ai/src/provider.ts:47-102]() resolves routes using `resolveSelection()`, validates contracts against the `ContractStore`, and runs guarded streams that handle timeouts (`firstToken`, `total`), rate limits, and structured error mapping via `classifyPiError()` [packages/ai/test/pi-errors.test.ts:35-55]().

```mermaid
graph TD
  A["ClientRequest"] -->|req| B["runInference()"]
  B -->|resolveSelection()| C["RegistryLookup"]
  C -->|hit.adapter.stream()| D["PiAdapter"]
  D -->|Wire Protocol| E["Vendor Endpoint"]
  E -->|Raw Stream| F["classifyPiError() & Guard"]
  F -->|InferenceEvents| G["Ledger / Kernel"]

  subgraph "Code Entity Space"
    B
    C
    D
    F
  end

  subgraph "Natural Language Space"
    A["Client Request"]
    E["Vendor Endpoint"]
    G["Ledger and Turn Result"]
  end
```
*Diagram 1: Natural Language to Code Entity Mapping for Inference Routing.*

For complete implementation details, error mapping strategies, and usage accounting mechanics, see [AI Provider Adapters](#9.1).

**Sources:**
- `packages/ai/src/adapters/pi/index.ts:1-118`
- `packages/ai/src/provider.ts:47-102`
- `packages/ai/test/pi-errors.test.ts:35-55`

---

## 9.2 Prompt Assembly and Code Mode

Prompt construction in Agnes separates stable installation-wide facts from volatile request-scoped parameters to maximize prompt caching efficiency across turns and sessions [packages/code/src/extensions/code-mode/prompts.ts:72-123](). 

The `code:prompts` operation (`createPromptOperation`) divides context into two channels [packages/code/src/extensions/code-mode/prompts.ts:84-121]():
1. **Prompt Sections**: Static or semi-static markdown parts (such as `persona`, `environment` [packages/code/src/extensions/code-mode/environment.ts:8-12](), `coding-doctrine`, and SDK definitions) that maintain a byte-identical prefix across sessions [packages/host/test/cache-prefix/cross-session.test.ts:38-110]().
2. **Runtime Context**: Volatile parameters (such as `date`, `sessionKey`, `model`, `cwd`, and `enforcement` level) that are injected into a tail user-role message [packages/code/src/extensions/code-mode/environment.ts:27-37]() rather than breaking the system-prompt cache prefix [packages/code/test/prompt-host.test.ts:101-113]().

```mermaid
graph TD
  A["OpContext & PromptDeps"] -->|createPromptOperation()| B["PromptOperation"]
  B -->|promptSections| C["System Prefix Cache"]
  B -->|runtimeSnapshotFacts()| D["Tail Runtime Context Message"]
  C -->|Byte-Identical Wire Payload| E["Vendor LLM API"]
  D -->|Volatile Request Facts| E

  subgraph "Code Entity Space"
    B
    C
    D
  end

  subgraph "Natural Language Space"
    A["Agent Session and Environment"]
    E["LLM Inference Engine"]
  end
```
*Diagram 2: Natural Language to Code Entity Mapping for Prompt Assembly.*

For details on the prompt host, preset matrices, environment markdown templates [packages/code/prompts/environment.md:1-7](), and caching behavior, see [Prompt Assembly and Code Mode](#9.2) (referencing [Prompt Assembly and Code Mode](#9.2)).

**Sources:**
- `packages/code/src/extensions/code-mode/prompts.ts:72-123`
- `packages/code/src/extensions/code-mode/environment.ts:1-52`
- `packages/code/prompts/environment.md:1-8`
- `packages/code/test/prompt-host.test.ts:101-145`
- `packages/host/test/cache-prefix/cross-session.test.ts:38-110`

---

# Page: AI Provider Adapters

# AI Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/cli.zh-CN.md](docs/reference/cli.zh-CN.md)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/ai/src/adapters/pi/index.ts](packages/ai/src/adapters/pi/index.ts)
- [packages/ai/src/adapters/pi/translate.ts](packages/ai/src/adapters/pi/translate.ts)
- [packages/ai/src/credentials.ts](packages/ai/src/credentials.ts)
- [packages/ai/src/guard.ts](packages/ai/src/guard.ts)
- [packages/ai/src/provider.ts](packages/ai/src/provider.ts)
- [packages/ai/test/credentials.test.ts](packages/ai/test/credentials.test.ts)
- [packages/ai/test/guard.test.ts](packages/ai/test/guard.test.ts)
- [packages/ai/test/pi-errors.test.ts](packages/ai/test/pi-errors.test.ts)
- [packages/ai/test/sent-body-matrix.test.ts](packages/ai/test/sent-body-matrix.test.ts)
- [packages/ai/test/usage.test.ts](packages/ai/test/usage.test.ts)
- [packages/bridges/src/convert/import-session.ts](packages/bridges/src/convert/import-session.ts)
- [packages/bridges/test/convert/import-session.test.ts](packages/bridges/test/convert/import-session.test.ts)
- [packages/cli/launch/daemon-entry-failure.e2e.test.ts](packages/cli/launch/daemon-entry-failure.e2e.test.ts)
- [packages/protocol/fixtures/events/i2-types.jsonl](packages/protocol/fixtures/events/i2-types.jsonl)
- [third-party/runtime-dependencies.json](third-party/runtime-dependencies.json)

</details>



## Purpose and Scope
The `@agnes/ai` package (`packages/ai/`) provides the abstraction layer between the Agnes Harness core kernel and upstream large language model providers. It encapsulates the underlying vendor communications via the `@earendil-works/pi-ai` wire library [third-party/runtime-dependencies.json:57-64](), manages provider route registries, performs assembly-time credential resolution with strict secret shielding, tracks usage accounting and token billing, and enforces output guards and protocol error mapping.

---

## 1. The `pi` Adapter and Wire Protocol
The primary conduit to model inference is the `PiAdapter` implemented within the AI package (`packages/ai/src/adapters/pi/index.ts`). It normalizes downstream protocol streams into standardized `WireEvent` sequences [packages/ai/src/adapters/pi/index.ts:1-11]().

### Manual Routes and Endpoint Validation
Routes can be statically defined via `ManualRoute` declarations, which combine endpoint declarations with model catalogues [packages/ai/src/adapters/pi/index.ts:77-88](). Before any network request or stream is established, `requireAbsoluteHttpUrl` inspects the declared `baseUrl` to prevent unrouted or relative escapes:

```typescript
function requireAbsoluteHttpUrl(decl: RouteDecl): void {
  let url: URL
  try {
    url = new URL(decl.baseUrl)
  } catch {
    throw new AiSetupError('INVALID_BASE_URL', { route: decl.route, reason: 'not an absolute URL' })
  }
  if (url.protocol !== 'http:' && url.protocol !== 'https:')
    throw new AiSetupError('INVALID_BASE_URL', { route: decl.route, reason: 'not http or https' })
  // Userinfo is rejected to prevent inline credentials in route tables.
}
```
*Source: [packages/ai/src/adapters/pi/index.ts:106-118]*

### Deployment Configuration Notes
The adapter handles several vendor-specific constraints at runtime:
1. **AWS Bedrock**: Environment variables (`AWS_REGION`, `AWS_DEFAULT_REGION`, `AWS_PROFILE`, and endpoint overrides) dictate destination behavior when using `bedrock-converse-stream` [packages/ai/src/adapters/pi/index.ts:26-54]().
2. **Azure OpenAI**: Deployment names are pinned strictly to the model requested rather than relying on ambient environment maps (`AZURE_OPENAI_DEPLOYMENT_NAME_MAP`), while `AZURE_OPENAI_API_VERSION` continues to shape query parameters [packages/ai/src/adapters/pi/index.ts:58-74]().
3. **Vertex AI**: Templated `{location}` parameters in base URLs are strictly refused at assembly time to ensure explicit cloud region binding [packages/ai/src/adapters/pi/index.ts:66-70]().

Diagram: Pi Adapter Request Lifecycle
```mermaid
graph TD
    A["RequestBody"] --> B["requireAbsoluteHttpUrl"]
    B --> C["PiAdapter.stream"]
    C --> D["classifyPiError"]
    D --> E["WireEvent Stream"]
```
Sources: [packages/ai/src/adapters/pi/index.ts:106-118](), [packages/ai/test/pi-errors.test.ts:35-56]()

---

## 2. Provider Registry and Route Selection
The core execution engine initiates inference via `runInference` (`packages/ai/src/provider.ts`), which coordinates route resolution, context prefixing, and event stream transformation [packages/ai/src/provider.ts:47-61]().

### Selection Resolution (`resolveSelection`)
Given a request slot, route, or model identifier, the registry resolves the concrete target adapter route [packages/ai/src/provider.ts:54-61](). If a slot cannot be resolved, a `SlotUnresolved` error is caught and converted into a non-retryable error event rather than throwing an unhandled exception [packages/ai/src/provider.ts:55-60]().

```typescript
export async function* runInference(
  deps: InferenceDeps,
  req: RequestBody,
  opts: Parameters<Provider['infer']>[1],
): AsyncIterable<InferenceEvent> {
  let resolved: ReturnType<typeof resolveSelection>
  try {
    resolved = resolveSelection(deps.registry, req.slot, req.route, req.model)
  } catch (e) {
    if (e instanceof SlotUnresolved) {
      yield { type: 'error', reason: 'error', code: e.code, message: e.detail, retryable: false }
      return
    }
    throw e
  }
...
```
*Source: [packages/ai/src/provider.ts:47-61]*

Diagram: Inference Dispatch Architecture
```mermaid
graph TD
    A["runInference"] --> B["resolveSelection"]
    B --> C["Registry.lookup"]
    C --> D["PiAdapter.stream"]
    D --> E["Decode Chain step()"]
```
Sources: [packages/ai/src/provider.ts:47-135]()

---

## 3. Credential Store Integration and Security Gates
To eliminate mid-turn runtime failures and ensure secrets never cross request boundaries improperly, credentials are resolved strictly at harness assembly time (`packages/ai/src/credentials.ts`) [packages/ai/src/credentials.ts:18-22]().

### Credential Resolution and Safety Checks
`resolveCredentials` iterates over all adapter routes, queries the secrets vault callback for each `credentialRef`, validates usability, and binds the secret directly to the adapter instance [packages/ai/src/credentials.ts:67-97]().

```typescript
export function resolveCredentials(
  adapters: WireAdapter[],
  secrets: (ref: string) => string,
  options: CredentialResolutionOptions = {},
): void {
  for (const adapter of adapters) {
    for (const decl of adapter.routes()) {
      if (!decl.credentialRef) continue
      const failure = (cause: unknown = undefined) =>
        new AiSetupError('SECRET_UNRESOLVED', {
          route: decl.route,
          ref: decl.credentialRef,
          ...refusalWords(cause),
        })
      let value: string
      try {
        value = secrets(decl.credentialRef)
      } catch (error) {
        if (options.optionalRefs?.has(decl.credentialRef)) continue
        throw failure(error)
      }
      if (!isUsableCredential(value)) {
        if (options.optionalRefs?.has(decl.credentialRef)) continue
        throw failure()
      }
      adapter.bindCredential(decl.route, value)
    }
  }
}
```
*Source: [packages/ai/src/credentials.ts:67-97]*

### Credential Usability and Leak Protection
- **Usability Validation**: `isUsableCredential` checks that the string contains at least one printable character outside Unicode's `Other` category (`\P{C}`), filtering out zero-width spaces, NUL bytes, and soft hyphens [packages/ai/src/credentials.ts:14-16]().
- **Leak Sanitization**: When secret retrieval throws or fails validation, `refusalWords` strips out underlying error messages, trapping stack traces or raw values. Only structured metadata words (`private-file`, `mode`, `schema`, `bad-ref`) are permitted to travel [packages/ai/src/credentials.ts:44-65]().

---

## 4. Usage Accounting and Token Billing
Usage tracking converts raw token counts into normalized costs and ledger credits (`packages/ai/src/usage.ts`). 

### Billing and Credit Estimation
- `estimateBilling` calculates aggregate monetary cost based on input, output, cache-read, and cache-write token volumes against the selected model's pricing matrix.
- `estimateCredits` translates monetary values into ledger credits using the mandatory `creditsPerUsd` configuration parameter [packages/ai/src/provider.ts:25-32](). Requiring this parameter explicitly prevents misalignments where dollar amounts are erroneously treated as credit integers in budget caps [packages/ai/src/provider.ts:27-31]().

---

## 5. Output Guards, Response Checks, and Error Mapping
Every inference stream is filtered through response guards and error classifiers to safeguard downstream kernel loops (`packages/ai/src/guard.ts`, `packages/ai/test/pi-errors.test.ts`).

### Error Classification (`classifyPiError`)
Provider assistant error messages are mapped to standardized error codes with retry eligibility rules:
- **`401 Unauthorized`** $\rightarrow$ `AUTH` (non-retryable) [packages/ai/test/pi-errors.test.ts:37]()
- **`429 Too Many Requests`** $\rightarrow$ `RATE_LIMIT` (retryable, parsed retry-after) [packages/ai/test/pi-errors.test.ts:38-39]()
- **`402 Insufficient Credit`** $\rightarrow$ `QUOTA` (non-retryable) [packages/ai/test/pi-errors.test.ts:40]()
- **`Timeout / ECONNRESET`** $\rightarrow$ `TIMEOUT` / `TRANSPORT` (retryable) [packages/ai/test/pi-errors.test.ts:41-45]()

```typescript
describe('classifyPiError', () => {
  it.each([
    ['401 Unauthorized: invalid api key sk-abc', 'AUTH', false, undefined],
    ['429 Too Many Requests, retry-after: 7', 'RATE_LIMIT', true, 7000],
    ['402 insufficient credit', 'QUOTA', false, undefined],
    ['request timed out after 30s', 'TIMEOUT', true, undefined],
  ] as const)('%s -> %s', (text, code, retryable, retryAfterMs) => {
    const c = classifyPiError(msg(text))
    expect(c.code).toBe(code)
    expect(c.retryable).toBe(retryable)
    expect(c.message).not.toContain('sk-abc')
  })
})
```
*Source: [packages/ai/test/pi-errors.test.ts:35-55]*

### Response Checks and Guards
`checkedResponse` and `guardSequence` inspect completed response payloads and stream deltas against injection rules, structural limits, and hallucinated tool calls before committing events to the append-only ledger [packages/ai/src/provider.ts:9-10]().

---

# Page: Prompt Assembly and Code Mode

# Prompt Assembly and Code Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/adapters/pi/providers/agnes-ai.ts](packages/ai/src/adapters/pi/providers/agnes-ai.ts)
- [packages/ai/test/api-key-provider-registry.test.ts](packages/ai/test/api-key-provider-registry.test.ts)
- [packages/base/extensions/tools-core/src/tools/edit.ts](packages/base/extensions/tools-core/src/tools/edit.ts)
- [packages/base/extensions/tools-core/src/tools/write.ts](packages/base/extensions/tools-core/src/tools/write.ts)
- [packages/base/extensions/tools-core/test/write-edit.test.ts](packages/base/extensions/tools-core/test/write-edit.test.ts)
- [packages/code/prompts/coding-doctrine.md](packages/code/prompts/coding-doctrine.md)
- [packages/code/prompts/environment.md](packages/code/prompts/environment.md)
- [packages/code/src/extensions/code-mode/environment.ts](packages/code/src/extensions/code-mode/environment.ts)
- [packages/code/src/extensions/code-mode/prompts.ts](packages/code/src/extensions/code-mode/prompts.ts)
- [packages/code/test/prompt-host.test.ts](packages/code/test/prompt-host.test.ts)
- [packages/code/test/prompt-operation.test.ts](packages/code/test/prompt-operation.test.ts)
- [packages/code/test/prompts.test.ts](packages/code/test/prompts.test.ts)
- [packages/core/test/derive.test.ts](packages/core/test/derive.test.ts)
- [packages/host/test/assemble/hooks-runner-row.test.ts](packages/host/test/assemble/hooks-runner-row.test.ts)
- [packages/host/test/cache-prefix/cross-session.test.ts](packages/host/test/cache-prefix/cross-session.test.ts)
- [packages/host/test/session-switch.test.ts](packages/host/test/session-switch.test.ts)
- [packages/host/test/shipped-presets.test.ts](packages/host/test/shipped-presets.test.ts)
- [packages/protocol/schema/resource-control.json](packages/protocol/schema/resource-control.json)
- [packages/resource-control-contracts/src/gen/resource-control.ts](packages/resource-control-contracts/src/gen/resource-control.ts)

</details>



## Purpose and Scope
This page documents the prompt assembly pipeline, coding doctrines, environment prompt injection, preset configurations, and cache prefix behavior within `@agnes/code` and `@agnes/core`. It details how static system prompts, dynamic runtime context, and code execution instructions are synthesized, validated, and dispatched to AI providers while ensuring cache determinism.

---

## 1. Prompt Host and Section Registry
The prompt system relies on a strictly ordered, validated registry of prompt sections defined in `packages/code/test/prompts.test.ts` and assembled by the prompt host. Each section is assigned an integer order and an owner (`base` or `code`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["PersonaPrompt"] --> B["EnvironmentPrompt"]
      B --> C["CodingDoctrine"]
      C --> D["CodeDoctrine"]
      D --> E["ToolsAndSkills"]
    end
    subgraph "Code Entity Space"
      F["PROMPT_SECTIONS"] --> G["validateSections"]
      G --> H["sectionOrder"]
      H --> I["loadPrompt"]
    end
    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
```
*Diagram 1: Mapping prompt sections to code verification functions in `packages/code/test/prompts.test.ts`.*

Sources: `packages/code/test/prompts.test.ts:1-102`

### Section Order Table
The prompt assembly enforces a frozen relative ordering of sections to guarantee deterministic output across runs:
- `persona`: order `100` (owned by `@agnes/code`)
- `environment`: order `110` (owned by `@agnes/code`)
- `agents-md`: order `120` (owned by `@agnes/base`)
- `coding-doctrine`: order `130` (owned by `@agnes/code`)
- `code-doctrine`: order `140` (owned by `@agnes/code`)
- `tools:sdk`: order `150` (owned by `@agnes/code`)
- `skills`: order `160` (owned by `@agnes/base`)
- `channel-style`: order `170` (owned by `@agnes/code`)

Validation via `validateSections` ensures unique, strictly increasing integer orders and catches duplicate claims or unregistered owners before compilation.

Sources: `packages/code/test/prompts.test.ts:19-102`

---

## 2. Shipped Doctrine and Prompts
Prompts define the behavioral and operational constraints of the agent under "Code Mode". The doctrines guide file manipulation, incremental file generation, test execution, and safe shell interactions.

### Coding Doctrine
The coding doctrine establishes strict rules for repository interactions:
- Read files before editing; never guess paths, imports, or API signatures.
- Create generated files in the workspace relative to the current working directory (`cwd`) unless requested otherwise.
- Make small, verifiable edits using unique section markers for large files (aiming for $\le 8\text{ KiB}$ per tool call).
- Leave the workspace consistent with no half-applied edits or stray files.

Sources: `packages/code/prompts/coding-doctrine.md:1-10`, `packages/code/test/prompts.test.ts:127-131`

---

## 3. Environment Prompts and Runtime Context
Dynamic session facts—such as the working directory and session identifiers—are isolated from the static system prefix to maximize prompt cache hits.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["StaticSystemPrompt"] --> B["CachedSystemPrefix"]
      C["DynamicCwdAndSession"] --> D["TailRuntimeContextMessage"]
    end
    subgraph "Code Entity Space"
      E["deriveRequest"] --> F["envelopeCache"]
      G["runtimeContextText"] --> H["RequestBody"]
    end
    B -.-> E
    D -.-> H
```
*Diagram 2: Decoupling static prompt prefixes from dynamic runtime contexts in `packages/core/test/derive.test.ts` and `packages/code/test/prompt-host.test.ts`.*

Sources: `packages/code/test/prompt-host.test.ts:18-34`, `packages/core/test/derive.test.ts:52-67`

Rather than embedding the current working directory or session key directly into the compiled system prompt (which would invalidate prefix caches on every workspace switch), these details are injected into the tail runtime-context message of each turn.

Sources: `packages/code/test/prompt-host.test.ts:18-34`

---

## 4. Presets Matrix and Switch Rules
Deployments manage behavior via preset documents (e.g., `standard`, `claw`, `hybrid`, `code`) loaded from package definitions.

### Preset and Model Validation
Host-level gate daemons validate preset and model switches before invoking core session operations:
- `validatePresetSwitch`: Asserts that the requested preset exists in `presets.allowed` and that platform capabilities satisfy requirements (e.g., `sandbox.l1` availability for the `claw` recipe).
- `validateModelSwitch`: Confirms that the target route and model are declared and published by the current deployment profile.

Sources: `packages/host/test/shipped-presets.test.ts:23-121`, `packages/host/test/session-switch.test.ts:144-184`

---

## 5. Cache Prefix Behavior and Determinism
To optimize token consumption via provider-side prompt caching, the harness maintains byte-identity across sessions in the same workspace.

### Envelope Caching and Hashing
`deriveRequest` mints a branded, frozen request structure containing sections, messages, and tool definitions. 
- The system prefix remains constant across model switches and sessions within the same workspace.
- Tool schemas and request headers are hashed (`tool_schema_hash`, `derived_hash`) to track cache validity.
- Attempting to mutate frozen request components throws a `TypeError`, protecting the integrity of the dispatch pipeline.

Sources: `packages/code/test/prompt-host.test.ts:101-146`, `packages/core/test/derive.test.ts:106-160`

---

# Page: MHS and Channels

# MHS and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/src/ecosystem.ts](packages/base/src/ecosystem.ts)
- [packages/channels/src/runner/ref-store.ts](packages/channels/src/runner/ref-store.ts)
- [packages/channels/test/boundary.test.ts](packages/channels/test/boundary.test.ts)
- [packages/channels/test/ref-store.test.ts](packages/channels/test/ref-store.test.ts)
- [packages/mhs/test/hub-plugin.slow.test.ts](packages/mhs/test/hub-plugin.slow.test.ts)

</details>



The **MHS and Channels** module encompasses the protocols, device runtimes, and external channel adapters that operate outside the core agent loop. While the core engine [packages/base/src/ecosystem.ts:79-103]() manages sessions, inference, and tool execution, the MHS (Model Hardware Standard) and Channels layers handle external peripheral interaction, hardware device telemetry, and messaging channel delivery bridges.

This parent page provides a high-level summary of device specifications, hub services, messaging runtimes, and persistence mechanisms. For deep technical specifications, see the child pages:
- [Model Hardware Standard (MHS)](#10.1)
- [Channels Package](#10.2)

---

## 10.1 Model Hardware Standard (MHS)

The Model Hardware Standard (MHS) defines the protocol, schema, local server, and Python device SDK required to connect hardware devices and peripherals to Agnes Harness. The local hub plugin manages background listening services, port allocation, and local daemon socket communication [packages/mhs/test/hub-plugin.slow.test.ts:53-70]().

The MHS runtime exposes device tools (such as `list_devices`, `read_device`, `call_device`, `set_device`, `stop_device`, `watch_device`, and `unwatch_device`) and registers context hooks that allow agents to interact with physical sensors and controllers [packages/mhs/test/hub-plugin.slow.test.ts:110-172]().

For details, see [Model Hardware Standard (MHS)](#10.1).

### Diagram: MHS Hub Runtime and Device Tools

```mermaid
graph TD
    Client["ClientWorkspace"] -->|WebSocket| HubServer["startHub"]
    HubServer -->|Lifecycle| HubApply["hub.apply"]
    HubApply -->|Register| ToolList["list_devices / read_device"]
    HubApply -->|IPC Socket| DaemonSock["Daemon Socket owner.json"]
```

Sources: `packages/mhs/test/hub-plugin.slow.test.ts`

---

## 10.2 Channels Package

The `@agnes/channels` package provides external communication channel runners, durable message reference tracking (`RefStore`), boundary contracts, and deployment assets. Channels isolate platform-specific logic and maintain outbound progress across messaging platforms [packages/channels/src/runner/ref-store.ts:26-39]().

Persistence is managed via `RefStore`, a SQLite-backed storage engine configured with WAL journaling and platform-specific fsync tuning (`PRAGMA checkpoint_fullfsync` on macOS) [packages/channels/src/runner/ref-store.ts:26-39](). The package enforces strict boundary checks to ensure that daemon discovery and private credential file dependencies are properly contained within their designated entrypoints [packages/channels/test/boundary.test.ts:40-53]().

For details, see [Channels Package](#10.2).

### Diagram: Channels Persistence and RefStore Architecture

```mermaid
graph TD
    ChannelRunner["ChannelRunner"] -->|Upsert Ref| RefStore["RefStore"]
    RefStore -->|WAL Mode| SQLite["DatabaseSync sessions.db"]
    RefStore -->|Migration| LegacyMigrate["migrate() refs_v2"]
    BoundaryTest["boundary.test.ts"] -->|Inspect Imports| SourceFiles["sourceFiles()"]
```

Sources: `packages/channels/src/runner/ref-store.ts`, `packages/channels/test/boundary.test.ts`

---

# Page: Model Hardware Standard (MHS)

# Model Hardware Standard (MHS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/architecture.svg](docs/assets/architecture.svg)
- [docs/assets/architecture.zh-CN.svg](docs/assets/architecture.zh-CN.svg)
- [docs/develop/architecture.md](docs/develop/architecture.md)
- [docs/develop/architecture.zh-CN.md](docs/develop/architecture.zh-CN.md)
- [docs/guide/mhs.md](docs/guide/mhs.md)
- [docs/guide/mhs.zh-CN.md](docs/guide/mhs.zh-CN.md)
- [packages/mhs/test/hub-plugin.slow.test.ts](packages/mhs/test/hub-plugin.slow.test.ts)
- [tools/public-docs/render-architecture.mjs](tools/public-docs/render-architecture.mjs)

</details>



The Model Hardware Standard (MHS) is the protocol and runtime specification used by Agnes Harness (AGH) to integrate physical devices—such as robots, cameras, sensors, and actuators—into the agent ecosystem [docs/guide/mhs.md:9-10](). Operating as the "body" in the AGH architectural metaphor [docs/guide/mhs.md:11](), MHS is independent of MCP (Model Context Protocol), ROS bridges, or vendor-specific device SDKs [docs/guide/mhs.md:9](). 

This page covers the MHS protocol specifications, schema definitions, the AgnesHub plugin server implementation, the Python device SDK, and the conformance test harness (`mhs-check`) [docs/guide/mhs.md:13-35]().

---

## 1. Protocol Architecture: MHS and MOS

MHS separates commands and data into two distinct channels over WebSocket connections [docs/guide/mhs.md:27-30]():

1. **MHS (Model Hardware Standard)**: The command channel [docs/guide/mhs.md:29]() handling device registration, state reporting, tool execution calls, stop/pause directives, and manual control overrides. It borrows JSON-RPC 2.0 formatting and tool declarations from MCP [docs/guide/mhs.md:9]().
2. **MOS (Model Observation Standard)**: The data channel [docs/guide/mhs.md:30]() handling continuous high-frequency data streaming, including camera frames, lidar scans, sensor readings, and spatial metadata (maps and locations/places) [docs/guide/mhs.md:30]().

Physical devices connect to **AgnesHub**—an optional plugin (`packages/mhs`) that acts as the central device broker inside AGH [docs/guide/mhs.md:27-31]().

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Agent Brain & UI Space"]
      Brain["AGH Seven Device Tools"]
      Panel["AgnesHub Panel /ws/hub"]
    end

    subgraph CodeEntitySpace ["AgnesHub Plugin Core (packages/mhs)"]
      HubServer["startHub() / parseListen()"]
      WsMhs["WebSocket /ws/mhs"]
      WsNerve["WebSocket /ws/nerve (MOS)"]
      DaemonBridge["Daemon Socket Wakeup"]
    end

    subgraph PhysicalSpace ["Device Layer"]
      Device["Physical Device / Simulator"]
    end

    Brain --> HubServer
    Panel -->|"/ws/hub"| HubServer
    Device -->|MHS "/ws/mhs"| WsMhs
    Device -->|MOS "/ws/nerve"| WsNerve
    HubServer --> DaemonBridge
```
Sources: `docs/guide/mhs.md:17-25](), `packages/mhs/test/hub-plugin.slow.test.ts:39-120]()

---

## 2. AgnesHub Plugin Server Implementation

The AgnesHub server is initialized via the plugin lifecycle and manages network binding, background retries, static asset serving, and WebSocket route multiplexing [packages/mhs/test/hub-plugin.slow.test.ts:53-108]().

### Configuration and Binding

Hub listening options are parsed via `parseListen()`, which accepts either a full host-port pair (e.g., `0.0.0.0:4180`) or a bare port defaulting to the loopback interface (`127.0.0.1`) [packages/mhs/test/hub-plugin.slow.test.ts:47-51]():

```typescript
// Example configuration logic verified in test suite
expect(parseListen('0.0.0.0:4180')).toEqual({ host: '0.0.0.0', port: 4180 })
expect(parseListen('4191')).toEqual({ host: '127.0.0.1', port: 4191 })
```
Sources: `packages/mhs/test/hub-plugin.slow.test.ts:47-51]()

If a requested port is locked or busy during server startup, `startHub()` catches the bind error, logs retry warnings, and attempts to rebind every second until the port becomes free [packages/mhs/test/hub-plugin.slow.test.ts:72-88]().

### Data Flow and Socket Endpoints

```mermaid
flowchart TD
    subgraph RequestRouting ["HTTP & WS Router"]
      Root["GET /?theme=light"]
      DistJS["GET /dist/page.js"]
      DistCSS["GET /dist/page.css"]
      WsHub["WebSocket /ws/hub"]
      WsMhs["WebSocket /ws/mhs"]
    end

    Root -->|Returns HTML shell| HtmlResp["<div id='app'></div>"]
    DistJS -->|200 JS Payload| JsResp["Static Module"]
    DistCSS -->|200 CSS Payload| CssResp["Styles"]
    WsHub -->|Client Dashboard Sync| HubConn["Panel State"]
    WsMhs -->|Device Protocol Handler| MhsConn["Device Registry"]
```
Sources: `packages/mhs/test/hub-plugin.slow.test.ts:90-108]()

---

## 3. Device Tools and Daemon Awakening

AgnesHub exposes seven core device tools to the AGH core kernel, allowing models to interact with hardware transparently without handling low-level connection states [docs/guide/mhs.md:107-119]().

```mermaid
flowchart LR
    subgraph CoreKernel ["AGH Core Kernel Tools"]
      List["list_devices"]
      Read["read_device"]
      Call["call_device"]
      Set["set_device"]
      Stop["stop_device"]
      Watch["watch_device"]
      Unwatch["unwatch_device"]
    end

    subgraph AgnesHubContext ["AgnesHub Extension Context"]
      Reg["Tool Registry (Map<string, ToolDef>)"]
      DaemonSock["Local Daemon Socket (JSON-RPC)"]
    end

    List --> Reg
    Read --> Reg
    Call --> Reg
    Set --> Reg
    Stop --> Reg
    Watch --> Reg
    Unwatch --> Reg

    Reg -->|Long running task complete| DaemonSock
    DaemonSock -->|Wakeup Session| SessionWorker["Session Worker"]
```
Sources: `packages/mhs/test/hub-plugin.slow.test.ts:110-172](), `docs/guide/mhs.md:111-119]()

### Summary of Device Tools

| Tool Name | Description |
| --- | --- |
| `list_devices` | Enumerates all connected devices, returning IDs, types, operational health, availability, and active data sources [docs/guide/mhs.md:113](). |
| `read_device` | Inspects device state, health metrics, position, and latest data payloads from requested MOS channels (e.g., camera streams) [docs/guide/mhs.md:114](). |
| `call_device` | Dispatches tool execution commands to a device with a default timeout (up to 50 seconds); asynchronous tasks wake up the conversation upon completion [docs/guide/mhs.md:115](). |
| `set_device` | Modifies writable state registers on a target device [docs/guide/mhs.md:116](). |
| `stop_device` | Instructs specific devices or all connected hardware to halt operations [docs/guide/mhs.md:117](). |
| `watch_device` / `unwatch_device` | Sets asynchronous conditions on telemetry data (e.g., threshold crossings) to wake conversation threads when met or timed out [docs/guide/mhs.md:118](). |

Sources: `docs/guide/mhs.md:111-119]()

When long-running device calls complete, the hub communicates with the main AGH daemon over a local IPC socket (named pipe on Windows, Unix domain socket on POSIX systems specified in `owner.json`) using newline-delimited JSON-RPC to wake up paused agent sessions [packages/mhs/test/hub-plugin.slow.test.ts:110-139]().

---

## 4. Python Device SDK & Conformance Testing

To ensure hardware implementations adhere to the protocol, the repository supplies the `agnes_mhs` Python package and a comprehensive conformance testing harness (`mhs-check`) [docs/guide/mhs.md:27-34]().

### Conformance Test Profiles

The test runner `mhs-check` inspects a device's registration payload, determines applicable test profiles, and evaluates execution compliance [docs/guide/mhs.md:64-70]():

* **Core Profile**: Always applicable to any valid MHS device [docs/guide/mhs.md:66]().
* **Motion Profile**: Triggered if a device declares tools with `motion: true` [docs/guide/mhs.md:67]().
* **Perstreaming / Perception**: Triggered if data sources or camera streams are present [docs/guide/mhs.md:70-73]().
* **Maps**: Triggered if spatial positioning, local grids, or placements are declared [docs/guide/mhs.md:72]().

Test outcomes yield explicit statuses: `pass`, `fail`, `warn` (missed **SHOULD** directive), `skip`, or `manual` (requiring human operator validation) [docs/guide/mhs.md:70](). 

---
Sources:
- `packages/mhs/test/hub-plugin.slow.test.ts`
- `docs/guide/mhs.md`
- `docs/guide/mhs.zh-CN.md`
- `docs/develop/architecture.md`
- `tools/public-docs/render-architecture.mjs`

---

# Page: Channels Package

# Channels Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/src/ecosystem.ts](packages/base/src/ecosystem.ts)
- [packages/channels/src/runner/ref-store.ts](packages/channels/src/runner/ref-store.ts)
- [packages/channels/test/boundary.test.ts](packages/channels/test/boundary.test.ts)
- [packages/channels/test/ref-store.test.ts](packages/channels/test/ref-store.test.ts)

</details>



## Purpose and Scope

The Channels package (`@agnes/channels`) implements device protocols, chat adapter runtimes, and outbound state persistence outside the Agnes Harness core kernel loop. It coordinates message routing, durable progress tracking via the `RefStore`, boundary contracts, and secure configuration loading across supported communication platforms.

Sources: `packages/channels/test/boundary.test.ts:1-72`[], `packages/channels/src/runner/ref-store.ts:26-39`[]

---

## 1. Boundary Contracts and Package Architecture

The channels package enforces strict boundary rules through automated test suites to maintain isolation from core engine internals. Source files under `src/` and `testkit/` are validated for explicit dependency paths and constrained platform inspection [packages/channels/test/boundary.test.ts:6-22]().

### Dependency Restrictions

Imports from other monorepo packages are limited by architecture rules defined in boundary tests [packages/channels/test/boundary.test.ts:40-53]():
- General source files may only import `@agnes/sdk` and `@agnes/protocol` [packages/channels/test/boundary.test.ts:44]().
- `src/runner/client.ts` is permitted to import `@agnes/daemon` [packages/channels/test/boundary.test.ts:45-46]().
- `src/runner/config.ts` is permitted to import `@agnes/system-node` [packages/channels/test/boundary.test.ts:47-48]().

Platform inspection (such as checking `process.platform`, `os.platform()`, or `os.type()`) is strictly prohibited outside of designated files: the private credential reader in `src/runner/config.ts` and the `RefStore` SQLite sync logic in `src/runner/ref-store.ts` [packages/channels/test/boundary.test.ts:55-70]().

### Diagram: Natural Language Space to Code Entity Space — Boundary Enforcement

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ChannelClientModule"] -->|ResolvesDaemon| B["DaemonClientRunner"]
        C["ConfigReader"] -->|ReadsWindowsCredentials| D["SystemNodeCredentialStore"]
        E["RefStoreSync"] -->|AppliesPragmas| F["DarwinSQLiteFullFsync"]
    end

    subgraph "CodeEntitySpace"
        G["packages/channels/src/runner/client.ts"] -->|Imports| H["@agnes/daemon"]
        I["packages/channels/src/runner/config.ts"] -->|Imports| J["@agnes/system-node"]
        K["packages/channels/src/runner/ref-store.ts"] -->|Executes| L["DatabaseSync"]
    end

    A -.-> G
    C -.-> I
    E -.-> K
```

Sources: `packages/channels/test/boundary.test.ts:40-70`[], `packages/channels/src/runner/ref-store.ts:23-39`[]

---

## 2. RefStore Persistence and State Management

Outbound progress and message references are managed by the `RefStore` class, located in `packages/channels/src/runner/ref-store.ts` [packages/channels/src/runner/ref-store.ts:26-39](). It utilizes Node.js built-in SQLite bindings (`node:sqlite` `DatabaseSync`) to ensure durability across process restarts.

### Database Schema and Migration

`RefStore` initializes a WAL-mode SQLite database with automatic migration handling for legacy schemas [packages/channels/src/runner/ref-store.ts:33-98]():
- **`refs_v2` Table**: Tracks outbound message delivery state, keyed by `(session_key, session_id, node_id)` [packages/channels/src/runner/ref-store.ts:44-54](). Contains columns for `content_hash`, `parts_json`, `complete`, `is_update`, and `updated_at`.
- **`ref_sessions` Table**: Tracks active and retired session lifecycles by `(session_key, session_id)` [packages/channels/src/runner/ref-store.ts:59-64]().
- **Legacy Migration**: Automatically transforms legacy `refs` tables transactionally into `refs_v2` structures and drops the legacy table upon startup [packages/channels/src/runner/ref-store.ts:65-92]().

Platform-specific durability constraints apply when running on macOS (`darwin`), enabling `PRAGMA checkpoint_fullfsync = ON` to ensure writes survive power loss [packages/channels/src/runner/ref-store.ts:37]().

### Core Operations

The `RefStore` provides methods for querying and updating message references:
- `get(sessionKey, nodeId, sessionId)`: Retrieves a simplified `RefRow` containing the message reference and content hash [packages/channels/src/runner/ref-store.ts:101-104]().
- `getState(sessionKey, nodeId, sessionId)`: Returns the full `DeliveryRefRow` including part lists and completion flags [packages/channels/src/runner/ref-store.ts:106-113]().
- `put(...)` / `putProgress(...)`: Upserts message parts, delivery status, and update flags within an immediate transaction block [packages/channels/src/runner/ref-store.ts:115-171]().
- `retireSession(...)` & `gc(...)`: Manages session retirement and garbage collection of stale references [packages/channels/src/runner/ref-store.ts:182-240]().

### Diagram: Natural Language Space to Code Entity Space — RefStore Lifecycle

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        M["ActiveSessionMessage"] -->|UpsertsOutboundProgress| N["RefStorePutProgress"]
        O.["LegacyDatabaseTable"] -->|MigratesTransactionally| P["RefStoreV2Schema"]
        Q["SessionRetirement"] -->|GarbageCollectorCutoff| R["RefStoreGC"]
    end

    subgraph "CodeEntitySpace"
        S["packages/channels/src/runner/ref-store.ts:putProgress"] -->|ExecutesSQL| T["DatabaseSync"]
        U["packages/channels/src/runner/ref-store.ts:migrate"] -->| AltersTable | V["refs_v2"]
        W["packages/channels/src/runner/ref-store.ts:gc"] -->|DeletesExpired| X["ref_sessions"]
    end

    M -.-> S
    O. -.-> U
    Q -.-> W
```

Sources: `packages/channels/src/runner/ref-store.ts:26-241`[], `packages/channels/test/ref-store.test.ts:1-120`[]

---

## 3. Configuration and Credential Loading

Channel runners rely on configuration modules (`packages/channels/src/runner/config.ts`) to ingest credentials and profile variables. On Windows platforms (`win32`), specialized permission enforcement reads private credential files securely [packages/channels/test/boundary.test.ts:58-62]().

Sources: `packages/channels/test/boundary.test.ts:47-48`[], `packages/channels/test/boundary.test.ts:58-62`[]

---

# Page: Engineering Workflow

# Engineering Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/develop/contributing.md](docs/develop/contributing.md)
- [docs/develop/contributing.zh-CN.md](docs/develop/contributing.zh-CN.md)
- [packages/cli/launch/web-command.ts](packages/cli/launch/web-command.ts)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/tools/web-local.ts](packages/cli/tools/web-local.ts)
- [packages/daemon/test/conversation-mcp.test.ts](packages/daemon/test/conversation-mcp.test.ts)
- [packages/host/src/configuration-lock.ts](packages/host/src/configuration-lock.ts)
- [packages/host/test/configuration-lock.test.ts](packages/host/test/configuration-lock.test.ts)
- [packages/web-server/src/server.ts](packages/web-server/src/server.ts)
- [packages/web/README.md](packages/web/README.md)
- [packages/web/package.json](packages/web/package.json)
- [packages/web/test/approval-region.test.ts](packages/web/test/approval-region.test.ts)
- [tools/ci/result.mjs](tools/ci/result.mjs)
- [tools/ci/routing.test.ts](tools/ci/routing.test.ts)
- [tools/ci/scope.mjs](tools/ci/scope.mjs)
- [vitest.shared.ts](vitest.shared.ts)

</details>



## Purpose and Scope

The Engineering Workflow for Agnes Harness (AGH) encompasses continuous integration (CI) pipelines, multi-tier testing architectures, automated structural and security guards, documentation contracts, and local build/release tooling. This parent page provides a high-level overview of how changes flow from developer environments through static checks, execution tiers, and validation gates before reaching release artifacts. 

For detailed technical specifications, configuration parameters, and implementation mechanics, refer to the child pages:
- [CI Pipeline and Test Tiers](#11.1)
- [Guards and the Line-Count Ratchet](#11.2)
- [Documentation Contract and Verification](#11.3)

---

## 11.1 CI Pipeline and Test Tiers

The CI pipeline is orchestrated via GitHub Actions [.github/workflows/ci.yml:1-120]() and relies on change classification to optimize execution times. When a pull request is submitted, the `changes` job runs [tools/ci/scope.mjs:1-49]() to determine if the changes are documentation-only (`docs-only`). If true, heavy runtime tests are bypassed, skipping expensive cross-platform jobs while ensuring strict static verification passes.

When source code changes are detected, the pipeline fans out across Linux, macOS, and Windows matrix shards [.github/workflows/ci.yml:53-67](). Tests are partitioned into two distinct projects defined in `vitest.shared.ts`: the **fast** tier (running standard unit and integration tests) and the **heavy** tier (running end-to-end `*.e2e.test.*` and timer/ledger-intensive `*.slow.test.*` suites) [vitest.shared.ts:21-44](). Local development workflows mirror these execution tiers through everyday CLI commands defined in `packages/cli/package.json:27-36` and documented in `docs/develop/contributing.md:73-86`.

For detailed documentation on workflow jobs, matrix exclusions, sharding strategies, and Single Executable Application (SEA) packaging, see [CI Pipeline and Test Tiers](#11.1).

Sources:
- [.github/workflows/ci.yml:1-120]()
- [vitest.shared.ts:1-45]()
- [tools/ci/scope.mjs:1-49]()
- [docs/develop/contributing.md:73-86]()

---

## 11.2 Guards and the Line-Count Ratchet

AGH enforces strict structural constraints, architectural boundaries, and code-size limits through automated guards located in `tools/guards/src`. The line-count ratchet (`ratchet.json`) tracks metrics across packages to prevent uncontrolled code expansion and enforce modular isolation. 

Additionally, static guards enforce secrets allowlists, module import directions (preventing UI components from deep-importing Host layer internals), and test runner invariants (such as the zero-test reporter ensuring no test file executes without collecting assertions) [vitest.shared.ts:4-33](). These guards run during the `static` checks job in CI [.github/workflows/ci.yml:30-52]() and can be executed locally via root script execution.

For detailed information on ratchet schemas, allowance policies, and structural rule enforcement, see [Guards and the Line-Count Ratchet](#11.2).

Sources:
- [.github/workflows/ci.yml:30-52]()
- [vitest.shared.ts:1-45]()
- [docs/develop/contributing.md:79-84]()

---

## 11.3 Documentation Contract and Verification

Documentation in the AGH repository operates under a strict verification contract. Bilingual guidelines mandate corresponding updates across English and localized markdown guides (`docs/develop/contributing.md:1-110`, `docs/develop/contributing.zh-CN.md:1-110`). 

Automated verification scripts such as `tools/public-docs/verify.mjs` inspect documentation integrity, validate internal anchor links, check code examples (`tools/public-docs/examples.test.ts`), and verify architecture diagram consistency. Maintainers must ensure all public guides remain synchronized with core protocol schemas and CLI flags.

For detailed guidelines on bilingual documentation rules, verification script execution, and SVG asset generation, see [Documentation Contract and Verification](#11.3).

Sources:
- [.github/workflows/ci.yml:41-45]()
- [docs/develop/contributing.md:107-110]()
- [docs/develop/contributing.zh-CN.md:107-109]()

---

## Workflow Architecture and Verification Flow

The following diagrams illustrate the end-to-end engineering workflow, bridging natural language concepts to concrete code entities across CI classification, testing tiers, and guard enforcement.

### Diagram 1: CI Pipeline Job Dispatch & Test Partitioning

```mermaid
flowchart TD
  subgraph NaturalLanguage["Natural Language Space"]
    PR["Pull Request Event"]
    ScopeCheck["Change Classification"]
    FastTier["Fast Unit Testing Tier"]
    HeavyTier["Heavy E2E & Slow Test Tier"]
    SEA["Single Executable Application Build"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    Workflow[".github/workflows/ci.yml"]
    ScopeScript["tools/ci/scope.mjs"]
    SharedVitest["vitest.shared.ts"]
    CliPackage["packages/cli/package.json"]
  end

  PR --> Workflow
  Workflow -->|"Executes"| ScopeScript
  ScopeScript -->|"Outputs docs-only status"| Workflow
  Workflow -->|"Partitions projects"| SharedVitest
  SharedVitest -->|"Defines Fast/Heavy globs"| FastTier
  SharedVitest -->|"Defines E2E globs"| HeavyTier
  Workflow -->|"Packages binaries"| CliPackage
```
Sources:
- [.github/workflows/ci.yml:1-120]()
- [tools/ci/scope.mjs:1-49]()
- [vitest.shared.ts:21-45]()
- [packages/cli/package.json:27-36]()

### Diagram 2: Static Checks, Guards, and Documentation Verification

```mermaid
flowchart TD
  subgraph NaturalLanguage["Natural Language Space"]
    StaticAnalysis["Static Code Linting & Typecheck"]
    RatchetGuard["Line-Count Ratchet & Structural Guards"]
    DocVerification["Documentation Link & Example Verification"]
    WorkingTreeCheck["Clean Working Tree Validation"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    CIWorkflow[".github/workflows/ci.yml"]
    GuardSrc["tools/guards/src"]
    VerifyScript["tools/public-docs/verify.mjs"]
    ExamplesTest["tools/public-docs/examples.test.ts"]
  end

  CIWorkflow -->|"Runs pnpm lint & typecheck"| StaticAnalysis
  CIWorkflow -->|"Executes guard suite"| GuardSrc
  CIWorkflow -->|"Runs verification script"| VerifyScript
  VerifyScript -->|"Validates examples"| ExamplesTest
  CIWorkflow -->|"Asserts git diff"| WorkingTreeCheck
```
Sources:
- [.github/workflows/ci.yml:30-52]()
- [vitest.shared.ts:4-33]()
- [docs/develop/contributing.md:79-84]()

---

# Page: CI Pipeline and Test Tiers

# CI Pipeline and Test Tiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [packages/daemon/src/supervisor/discovery.ts](packages/daemon/src/supervisor/discovery.ts)
- [packages/daemon/test/conversation-mcp.test.ts](packages/daemon/test/conversation-mcp.test.ts)
- [packages/host/src/configuration-lock.ts](packages/host/src/configuration-lock.ts)
- [packages/host/test/configuration-lock.test.ts](packages/host/test/configuration-lock.test.ts)
- [packages/web/test/approval-region.test.ts](packages/web/test/approval-region.test.ts)
- [tools/acceptance/shared-local-delivery.test.ts](tools/acceptance/shared-local-delivery.test.ts)
- [tools/acceptance/windows-console.test.ts](tools/acceptance/windows-console.test.ts)
- [tools/ci/result.mjs](tools/ci/result.mjs)
- [tools/ci/routing.test.ts](tools/ci/routing.test.ts)
- [tools/ci/scope.mjs](tools/ci/scope.mjs)
- [vitest.shared.ts](vitest.shared.ts)

</details>



## Purpose and Scope
This page documents the continuous integration (CI) pipeline, change classification engine, Vitest test tier architecture, cross-platform validation strategy, acceptance test harness, and Single Executable Application (SEA) packaging workflows for the `agnes-harness` (AGH) codebase. It details how GitHub Actions jobs coordinate through `.github/workflows/ci.yml`, how documentation-only pull requests optimize CI cycles via `tools/ci/scope.mjs`, and how test suites are partitioned into fast and heavy tiers in `vitest.shared.ts`.

---

## 1. CI Workflow Topology and Job Graph

The AGH CI pipeline is defined in `.github/workflows/ci.yml`. It supports push triggers on `main`, pull requests, workflow dispatches, and a nightly cron schedule [`/.github/workflows/ci.yml:1-8](). Concurrency groups ensure that pull request runs cancel stale builds, while pushes to `main` always complete to preserve release and heavy-tier platform records [`/.github/workflows/ci.yml:10-15]().

The pipeline partitions execution into distinct sequential and matrix jobs:
1. **`changes`**: Classifies modified paths to determine if the pull request affects code or documentation exclusively [`/.github/workflows/ci.yml:17-29]() (`tools/ci/scope.mjs`).
2. **`static`**: Executes linters, public documentation checks (`tools/public-docs/verify.mjs`), repository policy tests, and structural guards [`/.github/workflows/ci.yml:30-52]().
3. **`check`**: A cross-platform test matrix running on `ubuntu-latest`, `macos-latest`, and three parallel Windows shards (`windows-latest` shards 1/3, 2/3, 3/3) [`/.github/workflows/ci.yml:53-68]() (`vitest.shared.ts`).

```mermaid
graph TD
    subgraph "CI Pipeline Topology"
        PushOrPR["GitHub Event (push / pr / schedule)"] --> ChangesJob[".github/workflows/ci.yml: changes"]
        ChangesJob --> StaticJob[".github/workflows/ci.yml: static"]
        ChangesJob --> CheckMatrix[".github/workflows/ci.yml: check matrix"]
        
        subgraph "Check Matrix Shards"
            Ubuntu["ubuntu-latest"]
            MacOS["macos-latest"]
            Win1["windows-latest shard 1/3"]
            Win2["windows-latest shard 2/3"]
            Win3["windows-latest shard 3/3"]
        end

        CheckMatrix --> Ubuntu
        CheckMatrix --> MacOS
        CheckMatrix --> Win1
        CheckMatrix --> Win2
        CheckMatrix --> Win3

        Ubuntu --> FastTier["pnpm exec vitest run --project fast"]
        MacOS --> FastTier
        Win1 --> FastTier
        Win2 --> FastTier
        Win3 --> FastTier
    end
```
*Sources: [.github/workflows/ci.yml:1-68](), [vitest.shared.ts:39-43]()*

---

## 2. Change Classification and Docs-Only Scoping

To optimize feedback loops for contributors writing prose, `tools/ci/scope.mjs` analyzes git diffs against the pull request merge base.

### Key Functions
- `isDocsOnly(paths)`: Evaluates whether every modified path belongs exclusively to root documentation (`README.md`, `CONTRIBUTING.md`, `SECURITY.md`, etc.) or Markdown files under `docs/` [/.tools/ci/scope.mjs:5-19](). Any changes to lockfiles, source code, examples, or configuration bypass docs-only scoping.
- `changedPaths(base, head, cwd)`: Executes `git diff --name-only --no-renames -z` to capture renamed or modified files safely using null-separated streams [/.tools/ci/scope.mjs:21-34](). Renaming source files into documentation paths forces full code validation.
- `detectDocsOnly(eventName, event, cwd)`: Returns `true` only for `pull_request` events meeting the docs-only criteria [/.tools/ci/scope.mjs:36-40]().

Results are validated against expectations in `tools/ci/result.mjs` and tested thoroughly in `tools/ci/routing.test.ts`.

```mermaid
graph TD
    subgraph "Change Classification Flow"
        Event["GitHub Event Data"] --> Detect["detectDocsOnly() in tools/ci/scope.mjs"]
        Detect --> CheckEvent{"Event == pull_request?"}
        CheckEvent -- "No (Push/Schedule)" --> RunFull["docs-only = false (Full CI)"]
        CheckEvent -- "Yes" --> Diff["changedPaths() via git diff"]
        Diff --> ScopeCheck["isDocsOnly() check"]
        ScopeCheck -- "Only Root Markdown & docs/*.md" --> DocsOnly["docs-only = true"]
        ScopeCheck -- "Any Code/Config/Lockfile" --> RunFull
        DocsOnly --> SkipCheck["Skip check matrix & heavy jobs"]
        RunFull --> ExecuteAll["Run static, fast, heavy, and packaging jobs"]
    end
```
*Sources: [tools/ci/scope.mjs:1-40](), [tools/ci/routing.test.ts:40-78](), [tools/ci/result.mjs:3-21]()*

---

## 3. Test Tiers: Fast vs. Heavy Projects

Test files in the monorepo are partitioned into two Vitest projects defined in `vitest.shared.ts` [/.vitest.shared.ts:21-44]():

1. **`fast` project**: Includes all standard unit and component tests (`**/*.test.{ts,tsx,jsx}`) excluding the heavy globs [/.vitest.shared.ts:41](). It runs complete protocol fixture trees and package checks.
2. **`heavy` project**: Includes end-to-end (`*.e2e.test.*`) and slow integration tests (`*.slow.test.*`) that launch real daemons, child processes, or construct large ledgers [/.vitest.shared.ts:21-28]().

```mermaid
graph TD
    subgraph "Vitest Project Partitioning"
        RootConfig["vitest.shared.ts defineConfig"] --> Projects["projects array"]
        Projects --> FastProj["fast project: **/*.test.{ts,tsx,jsx}"]
        Projects --> HeavyProj["heavy project: *.e2e.test.* & *.slow.test.*"]
        FastProj --> ExcludeHeavy["Excludes heavy globs"]
        HeavyProj --> IncludesHeavy["Includes only heavy globs"]
    end
```
*Sources: [vitest.shared.ts:21-44]()*

---

## 4. Acceptance Tests and Platform Sharding

On Windows environments, test execution is sharded across three parallel runners (`shard: 1/3`, `2/3`, `3/3`) in `.github/workflows/ci.yml` to prevent resource contention on hosted runners [/.github/workflows/ci.yml:64-66](). Certain contention-sensitive integration files (such as `packages/daemon/test/skill-install-requests.test.ts` and `packages/daemon/test/conversation-mcp.test.ts`) are held out of the main parallel run (`AGNES_TEST_EXCLUDE`) and executed individually with `--maxWorkers=1` [/.github/workflows/ci.yml:64-66,98-108]().

Acceptance tests like `tools/acceptance/shared-local-delivery.test.ts` spawn independent built CLI and Web instances against temporary workspaces to verify cross-session persistence, consent file access permissions (`hasPrivateDaclSync`), and runtime relocation [/.tools/acceptance/shared-local-delivery.test.ts:41-144]().

```mermaid
graph TD
    subgraph "Acceptance and Sharded Execution"
        CIWorkflow[".github/workflows/ci.yml"] --> WinShards["Windows Matrix Shards (1/3, 2/3, 3/3)"]
        WinShards --> ExcludeFilter["AGNES_TEST_EXCLUDE applied"]
        ExcludeFilter --> FastVitest["Run fast project tests"]
        WinShards --> IsolatedFiles["Run isolated disk integration tests: skill-install, daemon-startup, conversation-mcp"]
        IsolatedFiles --> AcceptanceTest["tools/acceptance/shared-local-delivery.test.ts"]
        AcceptanceTest --> PortableRuntime["Build portable runtime & verify CLI/Web shared state"]
    end
```
*Sources: [.github/workflows/ci.yml:60-118](), [tools/acceptance/shared-local-delivery.test.ts:41-144]()*

---

## 5. SEA Packaging and Delivery

Following successful execution of test tiers across operating systems, the CI pipeline builds local distribution artifacts and packages them into Single Executable Applications (SEA) and local runtime bundles [/.github/workflows/ci.yml:116-119](). These packages ensure that downstream distribution complies with standalone distribution guarantees and correct file permission enforcement.

---
*Sources: [.github/workflows/ci.yml:116-119]*

---

# Page: Guards and the Line-Count Ratchet

# Guards and the Line-Count Ratchet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/test/acp-roundtrip.test.ts](packages/daemon/test/acp-roundtrip.test.ts)
- [packages/daemon/test/attach.test.ts](packages/daemon/test/attach.test.ts)
- [packages/daemon/test/plugin-manage-requests.test.ts](packages/daemon/test/plugin-manage-requests.test.ts)
- [packages/host/test/adapters/fs-io-contract.test.ts](packages/host/test/adapters/fs-io-contract.test.ts)
- [packages/host/test/fs-enforcement.test.ts](packages/host/test/fs-enforcement.test.ts)
- [packages/host/test/session-title.test.ts](packages/host/test/session-title.test.ts)
- [packages/host/test/testkit.test.ts](packages/host/test/testkit.test.ts)
- [packages/web/public/style.css](packages/web/public/style.css)
- [packages/web/src/app.ts](packages/web/src/app.ts)
- [packages/web/src/model-picker.ts](packages/web/src/model-picker.ts)
- [packages/web/src/presentation.ts](packages/web/src/presentation.ts)
- [packages/web/src/region-slots.ts](packages/web/src/region-slots.ts)
- [packages/web/test/app.test.ts](packages/web/test/app.test.ts)
- [packages/web/test/empty-state-layout.test.ts](packages/web/test/empty-state-layout.test.ts)
- [packages/web/test/trace-panel-layout.test.ts](packages/web/test/trace-panel-layout.test.ts)
- [tools/guards/ratchet.json](tools/guards/ratchet.json)
- [tools/guards/secrets-allowlist.json](tools/guards/secrets-allowlist.json)
- [tools/guards/src/ratchet.test.ts](tools/guards/src/ratchet.test.ts)

</details>



The purpose and scope of this section cover the engineering guardrails implemented in Agnes Harness (AGH) under `tools/guards`. Specifically, this page details the line-count ratchet mechanism (`ratchet.json` and `ratchet.test.ts`), the secrets detection allowlist (`secrets-allowlist.json`), and the structural constraint enforcement that prevents repository bloat, accidental credential leaks, and architectural boundary violations.

Sources: `tools/guards/ratchet.json`, `tools/guards/src/ratchet.test.ts`, `tools/guards/secrets-allowlist.json`

---

## 1. The Line-Count Ratchet (`ratchet.json`)

To prevent unmonitored growth of source files and packages within the monorepo, Agnes Harness enforces a strict line-count ceiling system known as the ratchet. Every subpackage, core module, and extension directory has a hard upper bound recorded in `tools/guards/ratchet.json`. 

If a pull request introduces new code that exceeds a package's designated line count, `ratchet.test.ts` fails during CI, forcing developers to either refactor or explicitly justify and re-measure the budget adjustment in the test comments and JSON configuration.

```mermaid
title "Ratchet Verification Data Flow"
graph TD
  A["SourceTree"] --> B["countLines() in ratchet.test.ts"]
  B --> C["ratchet.json Ceilings"]
  B --> D{"Actual <= Ceiling?"}
  D -- "Yes" --> E["CI Pass"]
  D -- "No" --> F["CI Failure (Ratchet Exceeded)"]
```
Sources: `tools/guards/ratchet.json`, `tools/guards/src/ratchet.test.ts`

The entries in `tools/guards/ratchet.json` map direct monorepo paths to their maximum permitted line counts. For example:
- Core engine: `packages/core/src` `[tools/guards/ratchet.json:10-10]()`
- Protocol definitions: `packages/protocol/src` `[tools/guards/ratchet.json:13-13]()`
- Daemon service: `packages/daemon/src` `[tools/guards/ratchet.json:22-22]()`
- Host runtime: `packages/host/src` `[tools/guards/ratchet.json:54-54]()`

Historical changes and tracking notes are documented directly within the header annotations of `tools/guards/src/ratchet.test.ts`, providing a paper trail for why thresholds were adjusted during major feature integrations `[tools/guards/src/ratchet.test.ts:1-74]`.

Sources: `tools/guards/ratchet.json`, `tools/guards/src/ratchet.test.ts`

---

## 2. Secrets Allowlist (`secrets-allowlist.json`)

Agnes Harness employs automated static scan checks to prevent hardcoded credentials, API keys, private keys, and home directory paths from entering production codebases. When legitimate test fixtures or mock environments require specific patterns that trigger these secret detection rules, they must be explicitly permitted via `tools/guards/secrets-allowlist.json`.

```mermaid
title "Secrets Guard and Allowlist Flow"
graph TD
  G["StaticScanner"] --> H["Detects Rule Match (e.g. assigned-credential)"]
  H --> I{"Path & Line in secrets-allowlist.json?"}
  I -- "Yes" --> J["Allow Match & Skip Failure"]
  I -- "No" --> K["Fail Build / CI"]
```
Sources: `tools/guards/secrets-allowlist.json`

The allowlist schema contains individual exemption objects defining the file path, rule identifier, affected line numbers, and an audit reason explaining why the synthetic fixture or pattern is benign. Examples of rules enforced include:
- `posix-user-home`: Triggers on hardcoded POSIX user home paths (e.g., `/home/alice`) `[tools/guards/secrets-allowlist.json:6-8]()`.
- `assigned-credential`: Triggers on assignments resembling tokens or credentials `[tools/guards/secrets-allowlist.json:11-15]()`.
- `bearer-literal`: Detects hardcoded HTTP authorization bearer headers `[tools/guards/secrets-allowlist.json:116-120]()`.
- `private-key-block`: Detects PEM private key headers `[tools/guards/secrets-allowlist.json:141-145]()`.

Sources: `packages/host/test/fs-enforcement.test.ts`, `tools/guards/secrets-allowlist.json`

---

## 3. Structural Constraints and Boundary Enforcement

Beyond line counts and secret scans, the guard suite validates filesystem access constraints and module boundaries. For instance, path fencing and security enforcement tests (`packages/host/test/fs-enforcement.test.ts`) ensure that filesystem adapters properly fence sensitive directories (such as `.git`, `.agh/secrets`, and runtime data directories) against arbitrary traversal or path injection `[packages/host/test/fs-enforcement.test.ts:76-78]`.

```mermaid
title "Structural Constraints and Boundary Enforcement Architecture"
graph TD
  L["packages/core/src"] --> M["FileSystemFence"]
  N["packages/host/src/adapters/fs.ts"] --> M
  M --> O{"Path inside Deny List?"}
  O -- "Yes" --> P["Throw Security Violation"]
  O -- "No" --> Q["Allow Operation"]
```
Sources: `packages/host/test/fs-enforcement.test.ts`

Sources: `packages/host/test/fs-enforcement.test.ts`

---

# Page: Documentation Contract and Verification

# Documentation Contract and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.en.md](README.en.md)
- [SECURITY.md](SECURITY.md)
- [docs/README.md](docs/README.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)
- [docs/assets/architecture.svg](docs/assets/architecture.svg)
- [docs/assets/architecture.zh-CN.svg](docs/assets/architecture.zh-CN.svg)
- [docs/assets/readme/banner.png](docs/assets/readme/banner.png)
- [docs/assets/readme/banner.zh-CN.png](docs/assets/readme/banner.zh-CN.png)
- [docs/assets/readme/hero.gif](docs/assets/readme/hero.gif)
- [docs/assets/readme/hero.zh-CN.gif](docs/assets/readme/hero.zh-CN.gif)
- [docs/assets/readme/plugins.gif](docs/assets/readme/plugins.gif)
- [docs/assets/readme/plugins.zh-CN.gif](docs/assets/readme/plugins.zh-CN.gif)
- [docs/assets/readme/terminal.gif](docs/assets/readme/terminal.gif)
- [docs/assets/readme/terminal.zh-CN.gif](docs/assets/readme/terminal.zh-CN.gif)
- [docs/assets/readme/trajectory.png](docs/assets/readme/trajectory.png)
- [docs/develop/architecture.md](docs/develop/architecture.md)
- [docs/develop/architecture.zh-CN.md](docs/develop/architecture.zh-CN.md)
- [docs/develop/backend.md](docs/develop/backend.md)
- [docs/develop/backend.zh-CN.md](docs/develop/backend.zh-CN.md)
- [docs/guide/mhs.md](docs/guide/mhs.md)
- [docs/guide/mhs.zh-CN.md](docs/guide/mhs.zh-CN.md)
- [docs/maintainers/verification.md](docs/maintainers/verification.md)
- [docs/maintainers/verification.zh-CN.md](docs/maintainers/verification.zh-CN.md)
- [package.json](package.json)
- [packages/cli/test/boot-budget.test.ts](packages/cli/test/boot-budget.test.ts)
- [packages/cli/test/dbh-m14-package-profile.test.ts](packages/cli/test/dbh-m14-package-profile.test.ts)
- [tools/bench-ledger-write.ts](tools/bench-ledger-write.ts)
- [tools/public-docs/render-architecture.mjs](tools/public-docs/render-architecture.mjs)
- [tools/public-docs/verify.mjs](tools/public-docs/verify.mjs)

</details>



## Purpose and Scope

This page details the documentation contract, bilingual synchronization rules, architectural diagram generation pipelines, and verification scripts used across the Agnes Harness (AGH) codebase. Maintaining pristine technical documentation is an automated engineering requirement enforced via CI checks, repository guards [AGENTS.md:33-36](), and build-time verification scripts such as `tools/public-docs/verify.mjs`.

---

## Bilingual Documentation Rules and Link Integrity

Agnes Harness enforces a strict bilingual documentation standard where core technical guides, architecture breakdowns, and developer references must maintain parallel English (`.md`) and Simplified Chinese (`.zh-CN.md`) versions. 

### Synchronization Invariants
- **File Pairing**: Every `.md` guide in `docs/` must have a corresponding `.zh-CN.md` counterpart sharing the identical base path.
- **Cross-Language Navigation**: Each file must feature a header navigation toggle linking between English and Simplified Chinese versions [docs/develop/architecture.zh-CN.md:3]().
- **Code Symbol Parity**: Technical symbols, file paths (`packages/...`), function names, and configuration keys cited in documentation must match the exact codebase entities. Do not translate code identifiers, class names (e.g., `SessionImpl`), or package scopes (`@agnes/core`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        EN["docs/develop/architecture.md"]
        ZH["docs/develop/architecture.zh-CN.md"]
    end
    subgraph "Code Entity Space"
        CoreSession["packages/core/src/step/session.ts"]
        AiProvider["packages/ai/src"]
        ArchScript["tools/public-docs/render-architecture.mjs"]
    end
    EN -->|references| CoreSession
    ZH -->|references| CoreSession
    EN -->|references| AiProvider
    ZH -->|references| AiProvider
    ArchScript -->|generates| SVG["docs/assets/architecture.svg"]
    
    classDef default fill:#none,stroke:#333,stroke-width:1px;
```
*Diagram 1: Bilingual documentation mapping to code entities and asset generation pipelines.*

Sources: [docs/develop/architecture.md:1-25](), [docs/develop/architecture.zh-CN.md:1-25](), [tools/public-docs/render-architecture.mjs:1-40]()

---

## Architecture SVG Rendering and Animation Engine

The architecture overview vector illustrations (`docs/assets/architecture.svg` and `docs/assets/architecture.zh-CN.svg`) are programmatically compiled and rendered via the Node script `tools/public-docs/render-architecture.mjs` [tools/public-docs/render-architecture.mjs:1-15](). 

### Architecture Generator Implementation
The generator script compiles layout definitions, dictionaries for English and Simplified Chinese roles, and inline CSS/SMIL animations into responsive, self-contained SVG files [tools/public-docs/render-architecture.mjs:1-71](). 

```mermaid
sequenceDiagram
    participant CLI as "Node CLI"
    participant Script as "tools/public-docs/render-architecture.mjs"
    participant Trans as "translations dictionary"
    participant Target as "docs/assets/ architecture.svg / zh-CN.svg"

    CLI->>Script: Run render script
    Script->>Trans: Load en and zh-CN label sets
    Trans-- >>Script: Return localized role arrays & descriptions
    Script->>Target: Write compiled SVG markup with inline SMIL/CSS
    Target-- >>CLI: Complete vector assets generated
```
*Diagram 2: Flow of architecture diagram rendering and localization compilation.*

Sources: [tools/public-docs/render-architecture.mjs:1-111](), [docs/assets/architecture.svg:1-10]()

---

## Public Documentation Verification (`verify.mjs`)

Documentation integrity and link validity are programmatically verified by `tools/public-docs/verify.mjs`. This script acts as an automated guardian during the build and release pipelines, ensuring that markdown references, anchor tags, and asset paths do not break.

### Verification Responsibilities
1. **Internal Link Validation**: Scans all markdown files in `docs/` and root `.md` files to ensure relative file links point to existing targets.
2. **Anchor Link Checks**: Parses heading slugs to verify internal anchor references.
3. **Asset References**: Validates that embedded images (such as `docs/assets/architecture.svg`, `hero.gif`) exist on disk.

```mermaid
graph TD
    VerifyEntry["node tools/public-docs/verify.mjs"] --> Scan["Scan Markdown Files in docs/ & root"]
    Scan --> CheckLinks["Validate Relative Path Links"]
    Scan --> CheckAnchors["Verify Heading Anchors"]
    Scan --> CheckAssets["Validate Referenced Assets"]
    CheckLinks -->|Broken Link| Fail["Exit with Non-Zero Error"]
    CheckAnchors -->|Missing Anchor| Fail
    CheckAssets -->|Missing Asset| Fail
    CheckLinks -->|Valid| Success["Pass Verification"]
    CheckAnchors -->|Valid| Success
    CheckAssets -->|Valid| Success

    classDef default fill:#none,stroke:#333,stroke-width:1px;
```
*Diagram 3: Verification flow executed by `tools/public-docs/verify.mjs`.*

Sources: [AGENTS.md:23-36](), [package.json:16-21]()

---

## Maintainer Verification Workflow and Guides

Maintainers follow strict verification workflows prior to merging PRs or publishing releases. These procedures are documented under `docs/maintainers/verification.md` and `docs/maintainers/release.md`.

### Mandatory Validation Command Suite
Before proposing changes to public contracts, schemas, or docs, developers and maintainers must execute the verification suite:

```sh
pnpm install --frozen-lockfile
pnpm typecheck
pnpm lint
pnpm gen:check
node tools/public-docs/verify.mjs
pnpm exec vitest run tools/guards/src --maxWorkers=1
```

Any discrepancy in documentation links, generated code schemas, or guard line counts results in an immediate build refusal, upholding the strict contractual guarantees of the Agnes Harness architecture.

Sources: [AGENTS.md:25-39](), [docs/maintainers/verification.md:1-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/assets/readme/ale-leaderboard.png](docs/assets/readme/ale-leaderboard.png)
- [docs/assets/readme/trailer.webp](docs/assets/readme/trailer.webp)
- [docs/assets/readme/trailer.zh-CN.webp](docs/assets/readme/trailer.zh-CN.webp)
- [docs/maintainers/maintenance.md](docs/maintainers/maintenance.md)
- [docs/maintainers/maintenance.zh-CN.md](docs/maintainers/maintenance.zh-CN.md)
- [packages/core/src/child/factory.ts](packages/core/src/child/factory.ts)
- [packages/core/src/kernel.ts](packages/core/src/kernel.ts)
- [packages/core/src/log/session-log.ts](packages/core/src/log/session-log.ts)
- [packages/core/src/step/session.ts](packages/core/src/step/session.ts)
- [packages/core/test/fork.test.ts](packages/core/test/fork.test.ts)
- [packages/core/test/kernel.test.ts](packages/core/test/kernel.test.ts)
- [packages/host/src/session.ts](packages/host/src/session.ts)
- [packages/host/test/session.test.ts](packages/host/test/session.test.ts)
- [packages/web-client/src/outlet.tsx](packages/web-client/src/outlet.tsx)
- [packages/web-units/src/conversation.ts](packages/web-units/src/conversation.ts)
- [packages/web-units/src/locales/conversation.ts](packages/web-units/src/locales/conversation.ts)
- [packages/web-units/src/locales/index.ts](packages/web-units/src/locales/index.ts)
- [packages/web-units/src/locales/settings-shell.ts](packages/web-units/src/locales/settings-shell.ts)
- [packages/web-units/src/locales/sidebar.ts](packages/web-units/src/locales/sidebar.ts)
- [packages/web-units/src/locales/tool.ts](packages/web-units/src/locales/tool.ts)
- [packages/web-units/src/settings.ts](packages/web-units/src/settings.ts)
- [packages/web/public/style.css](packages/web/public/style.css)
- [packages/web/src/app.ts](packages/web/src/app.ts)
- [packages/web/src/model-picker.ts](packages/web/src/model-picker.ts)
- [packages/web/src/presentation.ts](packages/web/src/presentation.ts)
- [packages/web/src/region-slots.ts](packages/web/src/region-slots.ts)
- [packages/web/test/app.test.ts](packages/web/test/app.test.ts)
- [packages/web/test/empty-state-layout.test.ts](packages/web/test/empty-state-layout.test.ts)
- [packages/web/test/trace-panel-layout.test.ts](packages/web/test/trace-panel-layout.test.ts)
- [tools/guards/ratchet.json](tools/guards/ratchet.json)
- [tools/guards/src/ratchet.test.ts](tools/guards/src/ratchet.test.ts)

</details>



This page provides technical definitions, architectural roles, and exact code pointers for AGH-specific terminology across the Agnes Harness codebase.

## Purpose and Scope

This glossary serves as a definitive reference for developers working with `@agnes/core`, `@agnes/host`, `@agnes/daemon`, `@agnes/protocol`, and client packages. Each term includes its high-level conceptual definition, its runtime or data-flow role, and file paths mapping natural language concepts to concrete code entities.

---

## Core System Concepts

### AGH (Agnes Harness)
The umbrella identifier for the pluggable agent harness and runtime framework. AGH unifies the LLM inference loop, tool execution sandboxes, persistent event-sourced sessions, and pluggable UI workbenches.
- **Code Pointers**: Monorepo root layout, package manifests across `packages/` [README.md:1-35]().

### Brain, Cerebellum, Memory, and Body Model
The four-part metaphorical and architectural model dividing system responsibilities:
- **Brain (LLM)**: Inference provider integration and text/reasoning models.
- **Cerebellum (Jev)**: Structured decision routing and score coordination [README.md:80-86]().
- **Memory (Harness)**: Append-only ledger storage, session recovery, and Skills registry [README.md:80-86]().
- **Body (MHS)**: Physical device telemetry and hardware control channels [README.md:80-86]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["Brain_LLM"]
    B["Cerebellum_Jev"]
    C["Memory_Harness"]
    D["Body_MHS"]
  end
  subgraph "CodeEntitySpace"
    E["packages/ai/src"]
    F["packages/core/src/step/inference.ts"]
    G["packages/core/src/log/session-log.ts"]
    H["packages/channels/src"]
  end
  A --> E
  A --> F
  B --> F
  C --> G
  D --> H
```
*Sources: README.md:74-98, packages/core/src/step/session.ts:1-132*

---

## Architecture and Execution Terms

### Ledger
An append-only event-sourced log backing every agent session. All state mutations, tool invocations, user inputs, and model outputs are recorded as discrete ledger events (`LedgerEvent`) to guarantee deterministic replay, recovery, and inspection.
- **Implementation**: `SessionLogImpl` in `packages/core/src/log/session-log.ts` and storage adapters in `packages/host/src/adapters/storage-sqlite/` [tools/guards/ratchet.json:72-72]().
- **Code Pointers**: `packages/core/src/log/session-log.ts`, `packages/sdk/src/` [packages/core/src/step/session.ts:1-132]().

### Seam
An effect interception boundary and modular extension point (`SeamRuntime`) that allows core execution steps to delegate side effects, approvals, and tool scheduling to wrapped host environments.
- **Implementation**: Defined in `packages/core/src/effects/seams.ts` and wrapped via `packages/core/src/effects/wrap.ts`.
- **Code Pointers**: `packages/core/src/effects/seams.ts`, `packages/core/src/effects/wrap.ts` [packages/core/src/step/session.ts:35-48]().

### Ratchet
A structural code-size and line-count enforcement mechanism (`tools/guards/ratchet.json`) that prevents unintended code bloat or unauthorized module growth across monorepo packages during CI builds.
- **Implementation**: Verified via `tools/guards/ratchet.test.ts`.
- **Code Pointers**: `tools/guards/ratchet.json`, `tools/guards/ratchet.test.ts` [tools/guards/ratchet.json:1-132]().

### DSH (Dynamic Slot Hierarchy)
The modular UI extension and component-mounting framework used by the web workbench to dynamically inject slots, sidebars, panes, and tool views without hardcoding component trees.
- **Implementation**: Managed by `SlotRegistry` and `SlotOutlet` in `@agnes/web-client` and `@agnes/web-slots`.
- **Code Pointers**: `packages/web-slots/src`, `packages/web/src/region-slots.ts` [packages/web/src/region-slots.ts:1-24]().

```mermaid
graph TD
  subgraph "UIConceptSpace"
    S["DynamicSlotHierarchy_DSH"]
    T["Taint_Policy"]
    R["LineCountRatchet"]
  end
  subgraph "CodeEntitySpace"
    U["packages/web-slots/src"]
    V["packages/registry/tool-policy.ts"]
    W["tools/guards/ratchet.json"]
  end
  S --> U
  T --> V
  R --> W
```
*Sources: tools/guards/ratchet.json:1-133, packages/web/src/region-slots.ts:1-24, packages/registry/tool-policy.ts:1-90*

---

## Governance and Security Terms

### Taint
The security tracking state associated with tool calls, attachments, and data sources. Taint verification ensures that untrusted outputs (e.g., external file reads or unverified MCP resources) cannot bypass execution policies or prompt injections.
- **Implementation**: Verified through policy hash checkers (`hasAuthenticToolPolicyHash`, `hasTrustedToolCallProvenance`).
- **Code Pointers**: `packages/registry/tool-policy.ts`, `packages/core/src/step/session.ts` [packages/core/src/step/session.ts:85-90]().

### Writer Lease / Worker Lease
An exclusive concurrency lock or runtime reservation token ensuring that only one active writer or worker process can mutate a given session ledger or execute subagent tool batches at any single point in time.
- **Implementation**: Managed via execution permits (`ExecutePermitRegistry`) and scheduler leases.
- **Code Pointers**: `packages/core/src/effects/execute-permits.ts`, `packages/core/src/effects/scheduler.ts` [packages/core/src/step/session.ts:35-40]().

### Preset
A declarative configuration profile bundling model parameters, prompt behaviors, and default system settings into a reusable template.
- **Implementation**: Parsed and applied via preset view handlers.
- **Code Pointers**: `packages/core/src/step/preset.ts`, configuration schemas in `packages/protocol/src/` [packages/core/src/step/session.ts:124-126]().

---

## Hardware and Interop Terms

### MHS / MOS (Model Hardware Standard / Model Observation Standard)
Open device communication and telemetry protocols enabling AGH agents to interact with physical hardware, IoT controllers, and spatial sensors through standardized WebSocket channels (`AgnesHub`).
- **Implementation**: Channel runtimes, reference stores, and device SDK bindings.
- **Code Pointers**: `packages/channels/src`, `packages/runtime-python/src` [README.md:80-86]().