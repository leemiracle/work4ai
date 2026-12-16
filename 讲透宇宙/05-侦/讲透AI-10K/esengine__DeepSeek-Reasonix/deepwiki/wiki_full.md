# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/signpath-contract/studio_latest_test.go](cmd/signpath-contract/studio_latest_test.go)
- [docs/GUIDE.md](docs/GUIDE.md)
- [docs/GUIDE.zh-CN.md](docs/GUIDE.zh-CN.md)
- [docs/MIGRATING.md](docs/MIGRATING.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/SPEC.md](docs/SPEC.md)
- [reasonix.example.toml](reasonix.example.toml)
- [scripts/studio-release-flags.sh](scripts/studio-release-flags.sh)
- [scripts/studio-release-flags.test.mjs](scripts/studio-release-flags.test.mjs)

</details>



Reasonix is a ground-up rewrite in Go of the original AI coding agent, engineered as a high-performance, config-driven tool harness bridging Large Language Models (LLMs) and local or remote development environments [README.md:1-48](). The engine is optimized for **DeepSeek's prefix-cache** architecture, maintaining stable system prompts and context structures across execution turns to minimize token costs [README.md:1-3]().

Sources: [README.md:1-48]()

## Release Lines: 1.x vs 2.x Studio

Reasonix operates across two primary release lines to balance stability and active feature delivery [docs/MIGRATING.md:17-26]():

- **Reasonix 1.x (`main-v2`):** Maintenance and stable line. Powers the legacy desktop app and 1.x CLI installations via npm/Homebrew [docs/MIGRATING.md:19-24]().
- **Reasonix 2.x / Studio (`studio`):** Active development line. Delivers **Reasonix Studio** (Electron-based desktop application) alongside the unified `reasonix` CLI (`studio-v2.*` releases) [docs/MIGRATING.md:19-24](), [docs/ROADMAP.md:17-22]().

Both release lines share the same configuration root at `~/.reasonix` on macOS/Linux and `%APPDATA%\reasonix` on Windows, ensuring compatibility for global configuration (`config.toml`), provider credentials (`.env`), skills, slash commands, and memory stores [docs/MIGRATING.md:27-39]().

Sources: [docs/MIGRATING.md:17-39](), [docs/ROADMAP.md:17-22]()

## Architecture & Frontends

Reasonix follows a kernel-and-frontend architecture where a single Go core manages the agent run loop, tool execution, and provider communication. Multiple frontends drive this core through a transport-agnostic controller (`control.Controller`), ensuring uniform behavior across all interaction channels [docs/SPEC.md:11-14]().

**System Assembly Diagram**
```mermaid
graph TD
    subgraph "Frontends"
        CLI["CLI / TUI (internal/cli)"]
        DSK["Desktop (desktop/electron)"]
        SRV["HTTP/SSE Server (internal/frontend/serve)"]
        ACP["ACP Protocol (internal/frontend/acp)"]
        REM["Remote SSH (internal/platform/remote)"]
        AND["Android Shell (android)"]
    end

    subgraph "Kernel Assembly (internal/assembly/boot)"
        CFG["config.LoadForRoot"]
        PROV["provider.New"]
        REG["tool.Registry"]
        GATE["permission.Gate"]
        BOOT["boot.Build"]
    end

    CLI --> BOOT
    DSK --> BOOT
    SRV --> BOOT
    ACP --> BOOT
    REM --> BOOT
    AND --> BOOT

    BOOT --> CFG
    BOOT --> PROV
    BOOT --> REG
    BOOT --> GATE
    
    BOOT --> CTRL["control.Controller"]
```
Sources: [README.md:42-45](), [docs/SPEC.md:11-14]()

This design allows the single Go kernel to serve diverse UI and client types:
- **CLI / TUI:** Full-featured terminal user interface built on Bubbletea (`internal/cli`) [docs/ROADMAP.md:53-56]().
- **Electron Studio Desktop:** React-based graphical interface communicating via IPC bridge (`desktop/`) [README.md:78-83]().
- **HTTP Serve Hub:** REST and SSE endpoints backing web clients and desktop remote views (`internal/frontend/serve`) [docs/SPEC.md:35-52]().
- **ACP Protocol:** Agent Client Protocol for editor integrations like VS Code (`internal/frontend/acp`) [README.md:11-16]().
- **Remote & Mobile:** SSH remote bootstrap (`internal/platform/remote`) and Android mobile shell (`android/`) embedding the Go core as `libreasonix.so`.

Sources: [README.md:78-91](), [docs/SPEC.md:35-52]()

## Key Design Philosophy

### 1. Config-Driven Extensibility
Reasonix is defined entirely by configuration files. Providers, enabled tools, and MCP plugins are declared in TOML files rather than hardcoded in Go source [docs/SPEC.md:9-11](). The configuration resolution merges global defaults, user-global config (`~/.reasonix/config.toml`), and project-local overrides (`./reasonix.toml`) [docs/GUIDE.md:36-43]().

### 2. Prefix-Cache Optimization
System prompts are composed with stable, static instructions preceding dynamic project memory (`REASONIX.md`). This byte-level stability across turns allows DeepSeek and compatible providers to maintain warm prefix caches, substantially reducing token consumption and latency [README.md:1-3]().

### 3. Model Context Protocol (MCP) & Extensibility
Reasonix integrates external tool servers via JSON-RPC over standard input/output (`stdio`) or HTTP transports, isolating tool namespaces to extend kernel capabilities dynamically beyond built-in tools [docs/SPEC.md:130-138]().

Sources: [docs/GUIDE.md:36-43](), [docs/SPEC.md:9-11,130-138]()

## Code Entity Map Bridging Natural Language to Code

### Configuration to Execution Entity Relationship
```mermaid
graph LR
    subgraph "Configuration Space (TOML)"
        CE["[[providers]]"]
        CT["[agent]"]
        CP["[[plugins]]"]
    end

    subgraph "Code Entity Space (Go Runtime)"
        PE["config.ProviderEntry"]
        AC["config.AgentConfig"]
        PI["config.PluginEntry"]
        
        AG["agent.Agent"]
        CL["control.Controller"]
        TR["tool.Registry"]
    end

    CE -.-> PE
    CT -.-> AC
    CP -.-> PI

    PE --> AG
    AC --> CL
    PI --> TR
    AG --> CL
```
Sources: [docs/SPEC.md:64-118]()

### Bootstrap Execution Flow from Frontend to Controller
```mermaid
sequenceDiagram
    participant FE as Frontend (CLI/Desktop)
    participant BOOT as internal/assembly/boot.Build
    participant CFG as internal/config.LoadForRoot
    participant CTRL as control.Controller
    participant AG as agent.Agent

    FE->>BOOT: Start with boot.Options
    BOOT->>CFG: Load & merge TOML configs
    BOOT->>AG: Initialize agent with provider(s)
    BOOT->>CTRL: Wrap Agent in Controller
    FE->>CTRL: Submit requests; receive events
```
Sources: [docs/SPEC.md:27-52]()

## Wiki Navigation

This documentation wiki is structured hierarchically to navigate from high-level summaries down to implementation internals:

- For installation, environment variables, configuration paths, and migration from 1.x, see [Getting Started](#1.1).
- For details on Go kernel layering, session management, and boot assembly, see [Architecture Overview](#1.2).
- For contributor guidelines, Makefile targets, linting rules, and code style requirements, see [Contributing & Project Standards](#1.3).

Sources: [docs/GUIDE.md:1-25](), [docs/MIGRATING.md:1-25]()

---

**Child Pages:**
* [Getting Started](#1.1)
* [Architecture Overview](#1.2)
* [Contributing & Project Standards](#1.3)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/signpath-contract/studio_latest_test.go](cmd/signpath-contract/studio_latest_test.go)
- [docs/CLI.md](docs/CLI.md)
- [docs/CLI.zh-CN.md](docs/CLI.zh-CN.md)
- [docs/CONFIG_PATHS.md](docs/CONFIG_PATHS.md)
- [docs/MIGRATING.md](docs/MIGRATING.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [internal/assembly/boot/effect_default_posture_test.go](internal/assembly/boot/effect_default_posture_test.go)
- [internal/frontend/cli/cli.go](internal/frontend/cli/cli.go)
- [internal/frontend/cli/cli_flags_test.go](internal/frontend/cli/cli_flags_test.go)
- [internal/frontend/cli/run_flags.go](internal/frontend/cli/run_flags.go)
- [internal/frontend/cli/run_output.go](internal/frontend/cli/run_output.go)
- [internal/frontend/cli/run_sink.go](internal/frontend/cli/run_sink.go)
- [internal/frontend/cli/run_stream_contract_test.go](internal/frontend/cli/run_stream_contract_test.go)
- [internal/frontend/cli/run_untrusted_folder_test.go](internal/frontend/cli/run_untrusted_folder_test.go)
- [internal/frontend/cli/run_verdict.go](internal/frontend/cli/run_verdict.go)
- [internal/frontend/cli/run_verdict_test.go](internal/frontend/cli/run_verdict_test.go)
- [internal/frontend/cli/shell_completion.go](internal/frontend/cli/shell_completion.go)
- [internal/frontend/cli/tui_command.go](internal/frontend/cli/tui_command.go)
- [internal/frontend/cli/tui_flags.go](internal/frontend/cli/tui_flags.go)
- [internal/safety/permission/verdict_test.go](internal/safety/permission/verdict_test.go)
- [scripts/studio-release-flags.sh](scripts/studio-release-flags.sh)
- [scripts/studio-release-flags.test.mjs](scripts/studio-release-flags.test.mjs)

</details>



The purpose of this page is to detail the installation, first-run setup, environment variables, configuration files (`reasonix.toml` and `~/.reasonix/config.toml`), migration paths from legacy v1.x releases, and review the sample template `reasonix.example.toml`.

## Installation

Reasonix can be installed via multiple package managers or as a standalone desktop application. All interfaces (CLI, TUI, Desktop, and HTTP/SSE serve) share the same local Go engine [internal/frontend/cli/cli.go:1-5]().

### Package Managers

| Method | Command | Description |
| :--- | :--- | :--- |
| **npm** | `npm i -g reasonix` | Primary channel for CLI. Pulls the prebuilt native binary for the current platform [README.md:27](). |
| **Homebrew** | `brew install esengine/reasonix/reasonix` | Official macOS formula. |
| **Go** | `go install github.com/esengine/DeepSeek-Reasonix@latest` | Build directly from source [docs/SPEC.md:30-31](). |

### Manual Installation
Prebuilt archives for `darwin`, `linux`, and `windows` (both `amd64` and `arm64`) are available on the [GitHub Releases](https://github.com/esengine/DeepSeek-Reasonix/releases) page. Windows installers are code-signed through SignPath.io.

Sources: [docs/SPEC.md:30-31](), [README.md:27]()

## First-Run Setup

The `reasonix setup` command launches an interactive wizard to configure providers and models [docs/CLI.md:63-77]().

### Setup Flow and Logic
The configuration is managed by the `internal/contract/config` package. The wizard helps populate the `Config` struct, which is then persisted to disk [internal/contract/config/config.go:43-70]().

1. **Provider Configuration**: Users define LLM endpoints using `ProviderEntry`. This includes the `kind` (e.g., `anthropic`), `base_url`, and `api_key_env` [reasonix.example.toml:88-96]().
2. **API Key Mapping**: Secrets are never stored in the TOML file. Instead, `api_key_env` names an environment variable whose value is stored in the global `.env` file [docs/GUIDE.md:40-42]().
3. **Validation**: The `UpsertProvider` function validates required fields before staging changes in memory [internal/contract/config/edit.go:158-171]().

### Environment Variables
* `REASONIX_LANG`: Used for auto-detecting the UI and model language tag (e.g., "zh") [docs/GUIDE.md:66]().
* `REASONIX_HOME`: Overrides the default configuration directory [docs/CONFIG_PATHS.md:15-16]().
* `DEEPSEEK_API_KEY`: The default environment variable used by the DeepSeek preset [reasonix.example.toml:95]().

Sources: [docs/CLI.md:63-77](), [docs/CONFIG_PATHS.md:15-16](), [docs/GUIDE.md:40-42](), [docs/GUIDE.md:66](), [internal/contract/config/config.go:43-70](), [internal/contract/config/edit.go:158-171](), [reasonix.example.toml:95](), [reasonix.example.toml:88-96]()

## Configuration Files

Reasonix uses a hierarchical resolution order: **CLI Flags > `./reasonix.toml` (Project) > User Config > Built-in Defaults** [docs/GUIDE.md:36-37]().

### Configuration Paths
The user config location varies by operating system [docs/GUIDE.md:38-39]():
* **macOS/Linux**: `~/.reasonix/config.toml`.
* **Windows**: `%AppData%\reasonix\config.toml`.

The `REASONIX_HOME` environment variable can override this default location [docs/CONFIG_PATHS.md:15-16]().

### Config Structure
The `Config` struct in `internal/contract/config/config.go` defines the schema [internal/contract/config/config.go:43-70]().

Title: "Configuration Assembly and Code Mapping"
```mermaid
graph TD
    subgraph "Filesystem Space"
        PROJ_TOML["./reasonix.toml"]
        USER_TOML["~/.reasonix/config.toml"]
        GLOBAL_ENV["~/.reasonix/.env"]
    end

    subgraph "Code Entity Space (internal/contract/config)"
        CFG_STRUCT["type Config struct (internal/contract/config/config.go:43-70)"]
        PROV_ENTRY["type ProviderEntry struct (internal/contract/config/config.go:72-84)"]
        SBOX_CFG["type SandboxConfig struct (internal/contract/config/config.go:120-124)"]
    end

    USER_TOML --> CFG_STRUCT
    PROJ_TOML --> CFG_STRUCT
    GLOBAL_ENV --> PROV_ENTRY
    
    CFG_STRUCT -->|contains| PROV_ENTRY
    CFG_STRUCT -->|contains| SBOX_CFG
    
    subgraph "Execution Logic"
        LOAD["Load() (internal/contract/config/config.go:154-160)"]
        RENDER["RenderTOMLForScope() (internal/contract/config/render.go:33-44)"]
    end
    
    LOAD --> CFG_STRUCT
    CFG_STRUCT --> RENDER
```

Sources: [docs/CONFIG_PATHS.md:15-16](), [docs/GUIDE.md:36-39](), [internal/contract/config/config.go:43-70](), [internal/contract/config/config.go:72-84](), [internal/contract/config/config.go:120-124](), [internal/contract/config/config.go:154-160](), [internal/contract/config/render.go:33-44]()

## Migration from 1.x

Reasonix 2.x (Go) shares the same Reasonix home directory (`~/.reasonix` on macOS/Linux, `%APPDATA%\reasonix` on Windows) with 1.x releases. This allows for shared global configuration and user-owned state [docs/MIGRATING.md:29]().

### Migration Mechanics
1. **Global Config**: Both 1.x and 2.x use `<home>/config.toml`. 2.x preserves sections it doesn't use, such as `[bot]`, when rewriting the file [docs/MIGRATING.md:31]().
2. **Provider Keys**: The global `<home>/.env` file is shared for storing API keys [docs/MIGRATING.md:32]().
3. **Sessions**: Session persistence is partly shared. 1.x sessions (especially those saved by 1.38.8 or later in `sessions-v4/`) can be imported into 2.x. Continuing a 1.x session in 2.x creates a new 2.x session with the same title [docs/MIGRATING.md:41-48]().
4. **Commands**: Most CLI commands like `reasonix run`, `serve`, `web`, `acp`, `mcp`, `setup`, and `doctor` retain the same names and functionality. However, `reasonix bot` is not present in 2.x [docs/MIGRATING.md:69-70]().
5. **Permission Modes**: 1.x's `--permission-mode workspace-write` maps to `auto` in 2.x, and `--permission-mode danger-full-access` maps to `yolo` [docs/MIGRATING.md:65-66](). The default permission mode in 2.x is `Auto` (equivalent to 1.x's `Workspace`), which confines writes via the OS sandbox and trusts the folder; otherwise, it defaults to `Ask` [docs/MIGRATING.md:103]().

Title: "Reasonix 1.x to 2.x Migration Overview"
```mermaid
graph TD
    subgraph "Reasonix 1.x"
        A[("1.x Desktop App")]
        B[("1.x CLI (npm)")]
        C["<home>/config.toml (1.x sections)"]
        D["<home>/.env (API Keys)"]
        E["<home>/projects/<project>/sessions/ (1.x sessions)"]
        F["<home>/projects/<project>/sessions-v4/ (1.x 1.38.8+ sessions)"]
    end

    subgraph "Reasonix 2.x"
        G[("Reasonix Studio (2.x Desktop)")]
        H[("2.x CLI (GitHub Releases)")]
        I["<home>/config.toml (2.x sections, preserves 1.x)"]
        J["<home>/.env (API Keys)"]
        K["<home>/projects/<project>/sessions/ (2.x sessions)"]
        L["<home>/projects/<project>/sessions/v4-<id>.jsonl (Imported 1.x sessions)"]
    end

    A --> C
    B --> C
    C <--> I
    D <--> J
    E --> K
    F --> L
    G --> I
    H --> I

    subgraph "Migration Actions"
        M["`reasonix setup` (CLI)"]
        N["Studio App (UI)"]
    end

    M --> I
    N --> I
    M --> J
    N --> J
    K --> L
```

Sources: [docs/MIGRATING.md:29](), [docs/MIGRATING.md:31](), [docs/MIGRATING.md:32](), [docs/MIGRATING.md:41-48](), [docs/MIGRATING.md:65-66](), [docs/MIGRATING.md:69-70](), [docs/MIGRATING.md:103]()

## Reference: reasonix.example.toml

The `reasonix.example.toml` file provides a complete template for manual configuration.

*   **`default_model`**: The primary model used for execution. Can be a provider name (which defaults to its default model) or a specific `provider/model` reference [reasonix.example.toml:7]().
*   **`[agent]`**: Controls agent behavior, including `temperature`, `reasoning_language`, `compact_ratio`, and optional `planner_model` for two-model collaboration [reasonix.example.toml:55-76](). The `compact_ratio` (default `0.85`) is the sole auto-trigger for context compaction [reasonix.example.toml:62]().
*   **`[[providers]]`**: List of model endpoints. Each entry defines a `name`, `kind` (e.g., `anthropic`, `openai`), `base_url`, `models` (as an array to reuse connection for multiple model IDs), `default` model, `vision_models`, `api_key_env`, and `context_window` [reasonix.example.toml:87-104]().
*   **`[tools]`**: Configures built-in and external tools. `enabled` can be an empty array to enable all built-ins. Includes timeouts for `bash` and MCP calls, and `protect_changed_files` for safety [docs/GUIDE.md:100-106]().
*   **`[sandbox]`**: Defines security boundaries. `workspace_root` confines file-writing tools, `allow_write` specifies additional writable directories, and `forbid_read` lists paths the agent must not read [docs/GUIDE.md:130-132]().
*   **`[[plugins]]`**: Declares MCP servers with their `name`, `command`, and optional `startup_timeout_seconds` and `call_timeout_seconds` [docs/GUIDE.md:148-154]().

Sources: [docs/GUIDE.md:100-106](), [docs/GUIDE.md:130-132](), [docs/GUIDE.md:148-154](), [reasonix.example.toml:7](), [reasonix.example.toml:55-76](), [reasonix.example.toml:62](), [reasonix.example.toml:87-104]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/runtime-resume/graph.go](benchmarks/runtime-resume/graph.go)
- [cmd/reasonix-studio-host/launchroot.go](cmd/reasonix-studio-host/launchroot.go)
- [cmd/reasonix-studio-host/launchroot_test.go](cmd/reasonix-studio-host/launchroot_test.go)
- [desktop/go.mod](desktop/go.mod)
- [desktop/go.sum](desktop/go.sum)
- [docs/GUIDE.md](docs/GUIDE.md)
- [docs/GUIDE.zh-CN.md](docs/GUIDE.zh-CN.md)
- [docs/SPEC.md](docs/SPEC.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/base/fileutil/renameaside.go](internal/base/fileutil/renameaside.go)
- [internal/contract/config/paths.go](internal/contract/config/paths.go)
- [internal/contract/config/storage_roots.go](internal/contract/config/storage_roots.go)
- [internal/contract/config/storage_roots_test.go](internal/contract/config/storage_roots_test.go)
- [internal/frontend/serve/workspace_auto_test.go](internal/frontend/serve/workspace_auto_test.go)
- [internal/state/memory/store_cross_process_test.go](internal/state/memory/store_cross_process_test.go)
- [internal/state/memory/store_lock.go](internal/state/memory/store_lock.go)
- [internal/state/memory/store_lock_test.go](internal/state/memory/store_lock_test.go)
- [internal/state/migration/relocated_state.go](internal/state/migration/relocated_state.go)
- [internal/state/migration/relocated_state_test.go](internal/state/migration/relocated_state_test.go)
- [internal/state/storage/leftbehind_test.go](internal/state/storage/leftbehind_test.go)
- [internal/state/storage/move_test.go](internal/state/storage/move_test.go)
- [reasonix.example.toml](reasonix.example.toml)
- [tools/repolint/layers.go](tools/repolint/layers.go)
- [tools/repolint/layers_test.go](tools/repolint/layers_test.go)

</details>



## Purpose & Scope

This page details the architectural design and structural organization of the Reasonix Go kernel. It covers how the engine decouples transport mechanisms from core session orchestration, the Go kernel directory layering (`contract`, `base`, `runtime`, `session`, `state`, `ext`, `frontend`, `assembly`), the registry-based extensibility model (`Provider`, `Tool`, `Plugin`, `Extension`), the boot assembly pipeline, and the Controller as a transport-agnostic session driver shared across multiple frontends [tools/repolint/layers.go:11-21](), [docs/SPEC.md:38-60]().

Sources: [tools/repolint/layers.go:11-21](), [docs/SPEC.md:38-60]().

---

## Kernel Layering Architecture

The codebase inside `internal/` is organized into a strict hierarchical dependency model enforced by repository linting rules [tools/repolint/layers.go:11-136](). The dependency direction is strictly acyclic, flowing downward from frontends and hosts into session control, state, runtime, and utility base/contract layers [docs/SPEC.md:54]().

### Package Layer Breakdown

*   **`internal/contract/`**: Interface definitions and static contracts (e.g., `provider`, `tool`, `config`, `delivery`, `surface`) [docs/SPEC.md:67-118](). These packages carry no heavy business logic and minimal external dependencies.
*   **`internal/base/`**: Low-level utilities (e.g., `fileutil`, `fileref`, `diff`, `tokencount`, `i18n`) that carry no knowledge of the kernel and remain importable from anywhere [tools/repolint/layers.go:23-28]().
*   **`internal/runtime/`**: Execution loops, delegation subagents, and recovery mechanics (`agent`, `delegation`, `recovery`) [docs/SPEC.md:51]().
*   **`internal/session/`**: Session orchestration and control drivers, notably `internal/session/control` housing `Controller` [tools/repolint/layers.go:111-112]().
*   **`internal/state/`**: DAG log storage, checkpoints, workspace leases, and trusted state caches (`sessionstore`, `workspacelease`, `trustedstate`) [tools/repolint/layers.go:69-78]().
*   **`internal/ext/`**: Extensibility sidecars, MCP plugin client hosts, package managers, and extension RPC wiring (`plugin`, `extension`) [docs/SPEC.md:46]().
*   **`internal/frontend/`**: Transport-specific interfaces such as `cli`, `tui`, `serve`, `acp`, and `schedulerun` [tools/repolint/layers.go:13-21]().
*   **`internal/assembly/`**: Bootstrapping and wiring pipelines (`internal/assembly/boot`) that construct the executable runtime graph [tools/repolint/layers.go:15]().

```mermaid
graph TD
    subgraph "Frontend Space [internal/frontend]"
        CLI["cli / tui"]
        SRV["serve (HTTP/SSE)"]
        ACP["acp"]
    end

    subgraph "Assembly & Control [internal/assembly & internal/session]"
        Boot["internal/assembly/boot"]
        Ctrl["internal/session/control.Controller"]
    end

    subgraph "Core Execution [internal/runtime & internal/state]"
        Agent["agent.Agent"]
        Store["internal/state/sessionstore"]
    end

    subgraph "Contracts & Utilities [internal/contract & internal/base]"
        Prov["internal/contract/provider"]
        Tool["internal/contract/tool"]
        Base["internal/base/*"]
    end

    CLI --> Ctrl
    SRV --> Ctrl
    ACP --> Ctrl
    Boot -->|Assembles| Ctrl
    Ctrl --> Agent
    Agent --> Store
    Agent --> Prov
    Agent --> Tool
    Prov --> Base
    Tool --> Base
```
Title: "Kernel Layering and Dependency Flow"

Sources: [tools/repolint/layers.go:11-136](), [docs/SPEC.md:54]().

---

## Registry Extensibility Model

Reasonix is built around an interface-first, registry-based architecture [docs/SPEC.md:19](). Core components do not hardcode vendor implementations or tool sets; instead, extensions register themselves via `init()` functions or configuration declarations [docs/SPEC.md:9-11]().

### Key Registries & Interfaces
*   **`provider.Register`**: Maps vendor kinds (such as `"openai"` or custom endpoints) to provider factories [docs/SPEC.md:75-76]().
*   **`tool.RegisterBuiltin`**: Registers process-global built-in execution capabilities [docs/SPEC.md:120-121]().
*   **`plugin.Host`**: Manages runtime external MCP servers over stdio or HTTP transports, dynamically injecting remote tools into the active `tool.Registry` [docs/SPEC.md:133-140]().

```mermaid
graph TD
    subgraph "Extensibility Registries"
        PR["provider.Register"]
        TR["tool.RegisterBuiltin"]
        PH["plugin.Host"]
    end

    subgraph "Kernel Components"
        Ctrl["control.Controller"]
        Reg["tool.Registry"]
    end

    PR -->|Resolves Vendor| Ctrl
    TR -->|Populates| Reg
    PH -->|Bridges MCP Tools| Reg
    Reg -->|Consumed By| Ctrl
```
Title: "Registry Extensibility Mapping"

Sources: [docs/SPEC.md:64-140]().

---

## Boot Assembly Pipeline

The boot assembly pipeline transforms static user configuration (`reasonix.toml`, `.env`, and memory files) into an initialized `control.Controller` [docs/GUIDE.md:38-52](). Managed by `internal/assembly/boot`, this pipeline ensures consistency across all frontends [internal/assembly/boot/boot.go:1-9]().

### Boot Steps (`internal/assembly/boot`)
1.  **Config Loading & Precedence**: Resolves parameters in order: command-line flags > `./reasonix.toml` > user configuration (`~/.reasonix/config.toml`) > built-in defaults [docs/GUIDE.md:38-42]().
2.  **Environment & Credential Arming**: Binds API keys via `api_key_env` from global `.env` storage roots [internal/contract/config/storage_roots.go:66-67](), [docs/GUIDE.md:44-46]().
3.  **Provider & Model Resolution**: Instantiates concrete LLM providers and resolves model references (`default_model`) [docs/SPEC.md:94-100]().
4.  **Prompt Composition**: Compokes system prompts, project instructions (`REASONIX.md`), and delivery markers into a stable caching prefix.
5.  **Tool Wiring**: Merges enabled built-in tools, permission gates, and MCP plugin tools into a unified `tool.Registry` [docs/SPEC.md:121-124]().

```mermaid
graph TD
    subgraph "Inputs"
        CFG["reasonix.toml"]
        ENV[".env & Secrets"]
        MEM["REASONIX.md"]
    end

    subgraph "Assembly Pipeline [internal/assembly/boot]"
        Load["Config Load & Precedence"]
        Resolve["Provider & Model Resolution"]
        Prompt["Prompt Composition"]
        Wire["Tool Registry Wiring"]
    end

    subgraph "Output"
        Ctrl["control.Controller"]
    end

    CFG --> Load
    ENV --> Resolve
    MEM --> Prompt
    Load --> Resolve
    Resolve --> Prompt
    Prompt --> Wire
    Wire --> Ctrl
```
Title: "Boot Assembly Pipeline Flow"

Sources: [internal/assembly/boot/boot.go:1-163](), [docs/GUIDE.md:38-52](), [internal/contract/config/storage_roots.go:66-75]().

---

## Controller: Transport-Agnostic Session Driver

The `Controller` (`internal/session/control/controller.go`) acts as the central session driver. It encapsulates the agent execution loop, workspace state management, background jobs, and approval gates while remaining completely decoupled from any specific UI or transport layer [tools/repolint/layers.go:11-12]().

### Core Capabilities
*   **Synchronous & Asynchronous Commands**: Exposes methods like `Send`, `Cancel`, `Approve`, and `Compact` for session interaction.
*   **Event Sinking**: Streams all telemetry (reasoning tokens, tool execution steps, state mutations) to an `event.Sink` hierarchy.
*   **Approval & Permission Gating**: Interrogates `permission.Policy` before executing risky tools or operations [internal/session/control/controller_deps.go:57]().

Sources: [tools/repolint/layers.go:11-12](), [internal/session/control/controller_deps.go:57]().

---

## Shared Core Across Frontends

Because the `Controller` and agent harness are completely transport-agnostic, multiple frontends share the identical Go kernel logic without duplication [tools/repolint/layers.go:11-21]().

```mermaid
graph LR
    subgraph "Frontends [internal/frontend & desktop]"
        CLI["CLI / TUI [internal/frontend/cli]"]
        Serve["HTTP Serve Hub [internal/frontend/serve]"]
        ACP["ACP Stdio [internal/frontend/acp]"]
        Desk["Desktop Electron / Wails"]
    end

    subgraph "Session Driver [internal/session/control]"
        Ctrl["control.Controller"]
    end

    subgraph "Core Engine & State [internal/runtime & internal/state]"
        Agent["agent.Agent"]
        Store["sessionstore.DAG"]
    end

    CLI -->|Issues Commands| Ctrl
    Serve -->|Issues Commands| Ctrl
    ACP -->|Issues Commands| Ctrl
    Desk -->|Issues Commands| Ctrl

    Ctrl --> Agent
    Agent --> Store
```
Title: "Shared Core Architecture Across Frontends"

Sources: [tools/repolint/layers.go:11-21](), [docs/SPEC.md:38-60]().

---

## Prefix-Cache Strategy & Context Management

Reasonix optimizes LLM provider interaction by structuring requests to maximize server-side prompt caching (such as DeepSeek cache prefixes) [reasonix.example.toml:88-95]().

*   **Stable System Prefixes**: System instructions and project-level memory (`REASONIX.md`) are placed at the beginning of the prompt sequence to prevent cache invalidation [docs/GUIDE.md:74-79]().
*   **Tool Output Capping**: Truncates large tool results to balance context window limits and execution inspection [docs/GUIDE.md:75-79]().
*   **Automated Compaction**: Monitors token consumption against thresholds (e.g., `compact_ratio`), triggering summarization passes when necessary [docs/GUIDE.md:74-75]().

Sources: [docs/GUIDE.md:74-79](), [reasonix.example.toml:88-95]().

---

# Page: Contributing & Project Standards

# Contributing & Project Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/setup-certum/action.yml](.github/actions/setup-certum/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/studio-certum-signing-smoke.yml](.github/workflows/studio-certum-signing-smoke.yml)
- [.gitignore](.gitignore)
- [.signpath/contracts/release-signing.yml](.signpath/contracts/release-signing.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [REASONIX.md](REASONIX.md)
- [cmd/signpath-contract/main.go](cmd/signpath-contract/main.go)
- [cmd/signpath-contract/main_test.go](cmd/signpath-contract/main_test.go)
- [docs/CHECKPOINTS.md](docs/CHECKPOINTS.md)
- [docs/DOCS_STANDARD.md](docs/DOCS_STANDARD.md)
- [docs/SESSION_MEMORY_RETRIEVAL.md](docs/SESSION_MEMORY_RETRIEVAL.md)
- [docs/STUDIO_PARITY.md](docs/STUDIO_PARITY.md)
- [docs/TASK_CONTRACT.md](docs/TASK_CONTRACT.md)
- [internal/assembly/boot/migration_backup_effect_test.go](internal/assembly/boot/migration_backup_effect_test.go)
- [internal/base/netclient/dialer_test.go](internal/base/netclient/dialer_test.go)
- [internal/base/testenv/home.go](internal/base/testenv/home.go)
- [internal/base/testenv/home_test.go](internal/base/testenv/home_test.go)
- [internal/base/testscope/home.go](internal/base/testscope/home.go)
- [internal/base/testscope/home_test.go](internal/base/testscope/home_test.go)
- [internal/contract/config/lockdir_owner_unix.go](internal/contract/config/lockdir_owner_unix.go)
- [internal/contract/config/lockdir_owner_windows.go](internal/contract/config/lockdir_owner_windows.go)
- [internal/contract/config/main_test.go](internal/contract/config/main_test.go)
- [internal/contract/config/mutate.go](internal/contract/config/mutate.go)
- [internal/contract/config/mutate_test.go](internal/contract/config/mutate_test.go)
- [internal/session/control/git_push_test.go](internal/session/control/git_push_test.go)
- [internal/state/memory/migration_backup.go](internal/state/memory/migration_backup.go)
- [internal/state/memory/migration_backup_test.go](internal/state/memory/migration_backup_test.go)
- [scripts/install-smoke.ps1](scripts/install-smoke.ps1)
- [scripts/release-verify-issues.mjs](scripts/release-verify-issues.mjs)
- [scripts/release-verify-issues.test.mjs](scripts/release-verify-issues.test.mjs)
- [scripts/sign-certum.ps1](scripts/sign-certum.ps1)
- [scripts/verify-windows-authenticode.ps1](scripts/verify-windows-authenticode.ps1)
- [scripts/verify-windows-package.ps1](scripts/verify-windows-package.ps1)
- [scripts/windows-signing-lib.ps1](scripts/windows-signing-lib.ps1)
- [tools/covergate/baseline.json](tools/covergate/baseline.json)
- [tools/repolint/baseline.json](tools/repolint/baseline.json)
- [tools/repolint/docs.go](tools/repolint/docs.go)
- [tools/repolint/docs_test.go](tools/repolint/docs_test.go)
- [tools/repolint/main.go](tools/repolint/main.go)
- [tools/repolint/size.go](tools/repolint/size.go)
- [tools/repolint/size_test.go](tools/repolint/size_test.go)
- [tools/repolint/source.go](tools/repolint/source.go)
- [tools/repolint/source_test.go](tools/repolint/source_test.go)

</details>



This page details the development lifecycle, code quality constraints, continuous integration pipeline, static analysis rules (`repolint`, `covergate`), and release orchestration for the Reasonix v2 Go kernel and its associated frontends.

---

## 1. Development Workflow & Makefile

The project uses a standard `Makefile` at the repository root to unify local compilation, static analysis, formatting, and linting tasks [Makefile:1-120](). Contributors must ensure local builds pass all checks before pushing changes.

### Build and Lint Targets

| Target | Command | Purpose |
| :--- | :--- | :--- |
| `build` | `CGO_ENABLED=0 go build ...` | Compiles the CLI (`cmd/reasonix`) and example plugins [Makefile:14-17]() |
| `vet` | `go vet ./...` | Runs standard static analysis checks [Makefile:18-20]() |
| `fmt` | `gofmt -w .` | Enforces standard Go formatting rules across the workspace [Makefile:28-30]() |
| `lint` | `golangci-lint run` + `repolint` | Executes strict linting via `golangci-lint` and project-specific `repolint` rules [Makefile:34-36]() |
| `check` | `go run ./tools/repolint -changed` | Runs `repolint` exclusively over files changed in the working tree against `HEAD` [Makefile:53-55]() |
| `hooks` | `git config core.hooksPath .githooks` | Configures local git hooks for pre-push validation [Makefile:107-110]() |
| `cross` | `go build` loop | Cross-compiles binaries for all 6 supported OS/architecture targets [Makefile:111-117]() |
| `coverage-gate` | `go run ./tools/covergate` | Runs tests for sensitive paths and checks against a coverage baseline [Makefile:63-65]() |
| `pricecheck` | `go run ./tools/pricecheck` | Verifies vendor pricing against published rates [Makefile:73-75]() |

Local linting relies on `golangci-lint` pinned to the version specified in `.golangci-version` [Makefile:10-10](). Running `make lint-install` downloads and installs the exact matching binary version [Makefile:45-47]().

### Isolated Development Environment (`REASONIX_HOME`)

A source-built binary shares no on-disk state with a stable release when launched with `REASONIX_HOME` set [CONTRIBUTING.md:67-72](). This provides each build with its own self-contained directory tree—config, credentials, sessions, cache, skills, commands, hooks, and desktop tab state—preventing interference [CONTRIBUTING.md:70-72]():

*   **CLI Isolation:**
    ```bash
    REASONIX_HOME=/tmp/reasonix-dev go run ./cmd/reasonix
    ```
*   **Studio Isolation:**
    ```bash
    REASONIX_HOME=/tmp/reasonix-dev-isolated make studio
    ```

The directory is empty on first launch and behaves like a fresh install. Every subsequent write stays under `REASONIX_HOME`, skipping OS-home scanning and legacy migration paths [CONTRIBUTING.md:91-95]().

Diagram: Development & Quality Gate Pipeline
```mermaid
graph TD
    subgraph "LocalWorkspace"
        Developer["Developer Workspace"]
        Makefile["Makefile"]
        GitHooks[".githooks/pre-push"]
    end

    subgraph "ValidationTools"
        Fmt["gofmt -w ."]
        Vet["go vet ./..."]
        GolangCi["golangci-lint run"]
        Repolint["go run ./tools/repolint"]
        Covergate["go run ./tools/covergate"]
    end

    Developer -->|make fmt| Fmt
    Developer -->|make vet| Vet
    Developer -->|make lint| GolangCi
    Developer -->|make lint| Repolint
    Developer -->|make coverage-gate| Covergate
    GitHooks -->|pre-push hook| Vet
    
    style Developer fill:none,stroke:#000,stroke-width:2px
    style Makefile fill:none,stroke:#000,stroke-width:2px
    style GitHooks fill:none,stroke:#000,stroke-width:2px
```
Sources: [Makefile:1-120](), [CONTRIBUTING.md:67-96]()

---

## 2. Code Style, Invariants & Architectural Guards

Reasonix enforces strict codebase invariants via code conventions and automated verification tools.

### REASONIX.md Conventions

The `REASONIX.md` file serves as the project's standing instructions to the agent, loaded into the cache-stable prefix of every session [REASONIX.md:1-5]():
*   **Go Kernel Structure:** Each package under `internal/` owns one concern [REASONIX.md:9-10](). Detailed explanations belong in `doc.go`, not spread across implementation files [REASONIX.md:10-10]().
*   **Controller Centralization:** A single transport-agnostic `control.Controller` (`internal/session/control`) sits behind every frontend [REASONIX.md:11-13](). Add behavior to the controller, not a frontend, so all frontends inherit it [REASONIX.md:12-13]().
*   **Layering Enforcement:** Utility packages import nothing under `reasonix/` except one another [REASONIX.md:14-15](). Only frontends (`cli`, `serve`, `acp`, `boot`) and hosts (`cmd/`, `desktop/`) may import `control` [REASONIX.md:17-18]().
*   **Struct-State Ratcheting:** Mutex- or atomic-guarded structs are ratcheted on their scalar field count (`struct-state`), not total fields, preventing state explosions [REASONIX.md:33-35](). Group by lifetime into named sub-states (e.g., `agent.perTurnState`) [REASONIX.md:36-38]().
*   **Error Identity:** An error a caller must distinguish carries an identity—a sentinel or typed code—never a sentence [REASONIX.md:49-51](). Across HTTP, this is a dotted code through `refuse`; `refusal-path` fails new `http.Error` in `internal/frontend/serve` [REASONIX.md:52-55]().
*   **Wire Type Parity:** A wire type re-declared by the desktop frontend must maintain exact parity with the kernel's definition [REASONIX.md:103]().

### Repolint Rules and Baselines

The `tools/repolint` package (`tools/repolint/main.go`) enforces repository standards that `gofmt`, `go vet`, and `golangci-lint` cannot express [tools/repolint/main.go:1-2](). It evaluates 28 rules, including `orphan`, `essay`, `banner`, `commented-code`, `file-size`, `layering`, `function-size`, `complexity`, `struct-state`, `refusal-path`, `error-text`, `claude-dialect`, `wire-parity`, `frontend-parity`, `css-important`, and `css-size` [tools/repolint/main.go:25-59]().

The acceptable limits are recorded in `tools/repolint/baseline.json` [tools/repolint/baseline.json:1-32](). Running `go run ./tools/repolint -update` updates this baseline, but raising a budget requires passing `-allow-widen` and documenting the justification in the pull request [tools/repolint/main.go:64-66](), [tools/repolint/main.go:103-109]().

Diagram: Natural Language to Code Entity Space: Repolint Guard Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Layering["Layering Rules (REASONIX.md)"]
        NL_StructState["Struct-State Ratcheting (REASONIX.md)"]
        NL_ErrorIdentity["Error Identity & Refusals (REASONIX.md)"]
        NL_WireParity["Wire Type Parity (REASONIX.md)"]
    end

    subgraph "CodeEntitySpace"
        RepolintMain["tools/repolint/main.go"]
        RepolintLayers["tools/repolint/layers.go"]
        RepolintBaseline["tools/repolint/baseline.json"]
        WireParityTest["tools/repolint/wireparity_test.go"]
        GoStructs["Go Structs (internal/contract/event)"]
        TSInterfaces["TypeScript Interfaces (desktop/frontend-next)"]
    end

    NL_Layering -->|checked by| RepolintLayers
    NL_StructState -->|checked by| RepolintMain
    NL_ErrorIdentity -->|checked by| RepolintMain
    NL_WireParity -->|checked by| WireParityTest

    RepolintMain -->|reads limits from| RepolintBaseline
    RepolintLayers -->|scans imports of| GoStructs
    WireParityTest -->|compares| GoStructs
    WireParityTest -->|compares| TSInterfaces
    
    style NL_Layering fill:none,stroke:#000,stroke-width:2px
    style NL_StructState fill:none,stroke:#000,stroke-width:2px
    style NL_ErrorIdentity fill:none,stroke:#000,stroke-width:2px
    style NL_WireParity fill:none,stroke:#000,stroke-width:2px
    style RepolintMain fill:none,stroke:#000,stroke-width:2px
    style RepolintLayers fill:none,stroke:#000,stroke-width:2px
    style RepolintBaseline fill:none,stroke:#000,stroke-width:2px
    style WireParityTest fill:none,stroke:#000,stroke-width:2px
    style GoStructs fill:none,stroke:#000,stroke-width:2px
    style TSInterfaces fill:none,stroke:#000,stroke-width:2px
```
Sources: [REASONIX.md:1-103](), [tools/repolint/main.go:1-60](), [tools/repolint/baseline.json:1-32]()

### Covergate

The `tools/covergate` utility enforces minimum test coverage for sensitive security, network, and control paths [tools/covergate/baseline.json:1-23](). For example, `internal/safety/permission/**` requires `90.2%` coverage, while `internal/session/control/git_push.go` requires `100.0%` [tools/covergate/baseline.json:9](), [tools/covergate/baseline.json:20]().

Sources: [REASONIX.md:1-103](), [tools/repolint/main.go:1-60](), [tools/covergate/baseline.json:1-23]()

---

## 3. CI Pipelines & Path Filtering (`ci.yml`)

Continuous integration is managed via GitHub Actions workflows (e.g., `.github/workflows/ci.yml`). 

*   **Path Filtering:** The workflow evaluates git diffs against the base commit to compute boolean flags (`code`, `desktop`, `site`, `sdk`), bypassing heavy compilation jobs when changes are restricted to documentation or markdown files [.github/workflows/ci.yml:26-64]().
*   **Test Matrix:** Executes across `ubuntu-latest`, `macos-latest`, and `windows-latest` runners [.github/workflows/ci.yml:79-83]().
*   **Linux Sandbox Setup:** Installs and tests `bubblewrap` on Linux runners to support unprivileged user namespace testing for secure tool execution [.github/workflows/ci.yml:96-109]().
*   **Prefix-Cache Guard:** Sets `REASONIX_RELEASE_CACHE_GUARD=1` during test execution to catch prompt-prefix stability regressions [.github/workflows/ci.yml:133-138]().

Sources: [.github/workflows/ci.yml:1-152]()

---

## 4. Release Architecture & Stable Tag Sets

Reasonix maintains a unified release model coordinated through protected workflows and signing contracts [.github/workflows/release-stable.yml:1-171]().

### The Three-Tag Invariant

Stable releases publish three immutable Git tags simultaneously on a single reviewed commit [docs/RELEASING.md:1-15]():
1.  **CLI:** `vX.Y.Z` (triggers GitHub Releases and Homebrew updates) [docs/RELEASING.md:7-9]()
2.  **npm:** `npm-vX.Y.Z` (publishes root and platform-specific launcher packages) [docs/RELEASING.md:10-10]()
3.  **Desktop:** `desktop-vX.Y.Z` (publishes signed Wails binaries, R2 bucket manifests, and `latest.json`) [docs/RELEASING.md:11-11]()

Sources: [.github/workflows/release-stable.yml:1-171](), [docs/RELEASING.md:1-120]()

---

## 5. E2E Benchmark Bot & Evaluation Harness

The automated end-to-end benchmark bot (`.github/workflows/e2e-bot.yml`) allows trusted contributors to test agent performance against real LLM providers directly from pull request comments [.github/workflows/e2e-bot.yml:1-33]().

### Workflow Execution and Commands

*   **Trigger Commands:** Commenting `/e2e` executes the standard evaluation suite, while `/e2e diff` generates and runs focused tests derived from the pull request's diff [.github/workflows/e2e-bot.yml:3-11]().
*   **Security Gating:** Restricted to repository owners and collaborators, requiring manual approval via the `e2e-bot` GitHub environment to prevent secret exfiltration [.github/workflows/e2e-bot.yml:22-32]().
*   **Harness Metrics:** The `cmd/e2ebench` binary measures accuracy via verification scripts (`verify.sh`), economic token budgets, cache hit ratios, and mutation test coverage [.github/workflows/e2e-bot.yml:74-76]().

Sources: [.github/workflows/e2e-bot.yml:1-161]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/port/wire.ts](desktop/frontend-next/src/port/wire.ts)
- [internal/assembly/boot/effect_markdown_only_turn_test.go](internal/assembly/boot/effect_markdown_only_turn_test.go)
- [internal/assembly/boot/effect_supporting_verification_test.go](internal/assembly/boot/effect_supporting_verification_test.go)
- [internal/assembly/boot/effect_unversioned_prose_test.go](internal/assembly/boot/effect_unversioned_prose_test.go)
- [internal/contract/event/event.go](internal/contract/event/event.go)
- [internal/contract/eventwire/wire.go](internal/contract/eventwire/wire.go)
- [internal/frontend/cli/run_flag_surface_test.go](internal/frontend/cli/run_flag_surface_test.go)
- [internal/runtime/agent/agent.go](internal/runtime/agent/agent.go)
- [internal/runtime/agent/agent_config.go](internal/runtime/agent/agent_config.go)
- [internal/runtime/agent/agent_options.go](internal/runtime/agent/agent_options.go)
- [internal/runtime/agent/final_readiness.go](internal/runtime/agent/final_readiness.go)
- [internal/runtime/agent/final_readiness_test.go](internal/runtime/agent/final_readiness_test.go)
- [internal/runtime/agent/run_loop.go](internal/runtime/agent/run_loop.go)
- [internal/runtime/agent/supporting_verification_test.go](internal/runtime/agent/supporting_verification_test.go)
- [internal/runtime/agent/taskstate.go](internal/runtime/agent/taskstate.go)
- [internal/runtime/agent/taskstate_test.go](internal/runtime/agent/taskstate_test.go)
- [internal/runtime/agent/workspace_scan.go](internal/runtime/agent/workspace_scan.go)
- [internal/runtime/agent/workspace_scan_test.go](internal/runtime/agent/workspace_scan_test.go)
- [internal/safety/evidence/obligation.go](internal/safety/evidence/obligation.go)
- [internal/safety/evidence/prose_scope.go](internal/safety/evidence/prose_scope.go)
- [internal/safety/evidence/prose_scope_test.go](internal/safety/evidence/prose_scope_test.go)
- [internal/safety/evidence/supporting_verification_test.go](internal/safety/evidence/supporting_verification_test.go)
- [tools/repolint/wireparity.go](tools/repolint/wireparity.go)

</details>



The Core Engine is the central orchestration layer of Reasonix. It manages the lifecycle of a session, coordinates between LLM providers and the tool system, and drives the iterative plan-execute-reason loop [internal/session/control/controller.go:1-10](). The engine is designed to be transport-agnostic, allowing the same backend logic to drive the terminal TUI, desktop webview, or HTTP/SSE servers, with each frontend driving the `Controller` identically and rendering its event stream [internal/session/control/controller.go:1-10]().

### Execution Architecture

The execution stack is structured around a `control.Controller` session driver that owns an execution `agent.Agent` [internal/session/control/controller_deps.go:34-35](). Configuration-driven boot logic initializes these components and wires them to an event sink [internal/assembly/boot/build.go:106-129]().

Diagram: Engine Component Relationship
```mermaid
graph TD
    subgraph "Frontend Space"
        TUI["BubbleteaTUI"]
        Desktop["ReasonixStudioDesktop"]
        Serve["HTTPServeHub"]
    end

    subgraph "Assembly (internal/assembly/boot)"
        BOOT["boot.Build"]
    end

    subgraph "Core Engine (internal/session/control)"
        CTRL["control.Controller"]
        SINK["event.Sink"]
    end

    subgraph "Execution Layer (internal/runtime/agent)"
        AGT["agent.Agent"]
        LOOP["agent.Run"]
    end

    subgraph "External Space"
        PROV["provider.Provider"]
        TOOLREG["tool.Registry"]
    end

    BOOT -->|"Constructs"| CTRL
    TUI -->|"Commands"| CTRL
    Desktop -->|"Commands"| CTRL
    Serve -->|"Commands"| CTRL
    
    CTRL -->|"Drives"| AGT
    CTRL -->|"Calls"| LOOP
    AGT -->|"Executes"| LOOP
    LOOP -->|"Calls"| PROV
    LOOP -->|"Dispatches"| TOOLREG
    
    AGT -.->|"Emits Events"| SINK
    SINK -.->|"Typed Events"| TUI
    SINK -.->|"Typed Events"| Desktop
    SINK -.->|"Typed Events"| Serve
```
Sources: [internal/session/control/controller.go:1-10](), [internal/session/control/controller_deps.go:34-35](), [internal/assembly/boot/build.go:106-129](), [internal/runtime/agent/agent.go:1-3](), [internal/runtime/agent/run_loop.go:1-3](), [internal/contract/provider/provider.go:1-3](), [internal/contract/tool/tool.go:1-3]()

---

### Core Subsystems

#### 1. Agent Run Loop
The `agent.Agent` struct manages single-model iterations via its `Run` loop [internal/runtime/agent/agent.go:1026-1040](). It handles sampling attempts (`maxSamplingAttempts`), parallel versus serial tool dispatch (`execute_one` vs `execute_batch`), nested invocations, interrupted recovery, output budgeting, and response boundaries [internal/runtime/agent/run_loop.go:48-50](), [internal/runtime/agent/agent.go:1026-1040](). The `turnRuntime` struct holds the transient state for a single `Agent.Run` call [internal/runtime/agent/turnruntime.go:15-89]().

For details, see [Agent Run Loop](#2.1).
Sources: [internal/runtime/agent/agent.go:1026-1040](), [internal/runtime/agent/run_loop.go:48-50](), [internal/runtime/agent/turnruntime.go:15-89]()

#### 2. Context Compaction
When conversations approach provider context limits, the engine triggers automated compaction passes. It evaluates thresholds, executes summary projections, and commits pruned message archives while maintaining prefix-cache stability. The `control.Controller` manages the memory manager which handles the memory snapshot and pending turn-tail notes queue [internal/session/control/controller_deps.go:85-88]().

For details, see [Context Compaction](#2.2).
Sources: [internal/session/control/controller_deps.go:85-88]()

#### 3. Controller & Session Driver
The `control.Controller` acts as the transport-agnostic session driver, supporting methods like `Send`, `Submit`, `Run`, `Approve`, and `Cancel` [internal/session/control/controller.go:1-10](). It manages approval gating, goal tracking, attachment processing, and the turn events ledger. The `controllerDeps` struct holds the immutable dependencies passed during construction [internal/session/control/controller_deps.go:33-138](). Turn projection is handled across the control package [internal/session/control/turn_projection.go:47-70]().

For details, see [Controller & Session Driver](#2.3).
Sources: [internal/session/control/controller.go:1-10](), [internal/session/control/controller_deps.go:33-138](), [internal/session/control/turn_projection.go:47-70]()

#### 4. Provider Interface & LLM Backends
LLM backends are abstracted behind the `provider.Provider` interface and factory registry [internal/contract/provider/provider.go:29-44](). Implementations support OpenAI-compatible and Anthropic APIs, Responses API parsing, reasoning protocols, tool pairing sanitization, and schema canonicalization. Boot resolution handles provider selection [internal/assembly/boot/build.go:63]().

For details, see [Provider Interface & LLM Backends](#2.4).
Sources: [internal/contract/provider/provider.go:29-44](), [internal/assembly/boot/build.go:63]()

#### 5. Event System
The engine communicates state changes through the `event.Event` hierarchy and `event.Sink` interface [internal/contract/event/event.go:23-97](). Frontends ingest structured DTOs from `eventwire`, allowing robust UI rendering, coalescing, and telemetry tracking. The `deferredStreamSink` in the agent's run loop buffers events until reasoning is available or for recovery attempts [internal/runtime/agent/run_loop.go:57-69]().

For details, see [Event System](#2.5).
Sources: [internal/contract/event/event.go:23-97](), [internal/runtime/agent/run_loop.go:57-69]()

#### 6. Sessions, Checkpoints & Persistence
Sessions combine an in-memory message model with an append-only DAG event log and CAS snapshot protocols. The `control.Controller` manages checkpoint managers for snapshot-based rewind bookkeeping and memory snapshots [internal/session/control/controller.go:144-145](), [internal/session/control/controller_deps.go:85-88](). The `sessionstore` package defines how transient blocks are handled for persistence and display [internal/state/sessionstore/preview.go:19-37]().

For details, see [Sessions, Checkpoints & Persistence](#2.6).
Sources: [internal/session/control/controller.go:144-145](), [internal/session/control/controller_deps.go:85-88](), [internal/state/sessionstore/preview.go:19-37]()

#### 7. Auto Guard & Recovery System
The auto guard and recovery subsystem features internal recovery gates, safety reviewers, and a guardian safety sub-agent equipped with circuit breakers to salvage corrupted transcripts or handle policy violations. The `control.Controller` holds a recovery gate and guardian session [internal/session/control/controller_deps.go:37-39](). The `agent.Agent`'s `turnRuntime` tracks readiness recovery for audit purposes [internal/runtime/agent/turnruntime.go:51-54]().

For details, see [Auto Guard & Recovery System](#2.7).
Sources: [internal/session/control/controller_deps.go:37-39](), [internal/runtime/agent/turnruntime.go:51-54]()

---

### Data Flow: Natural Language to Code Execution

This diagram illustrates how a user command flows from the frontend controller down to the agent runner, provider backend, and tool execution registry using exact codebase symbols.

Diagram: Natural Language to Code Execution Data Flow
```mermaid
sequenceDiagram
    participant User as "User"
    participant Ctrl as "control.Controller"
    participant Agt as "agent.Agent"
    participant Prov as "provider.Provider"
    participant ToolReg as "tool.Registry"

    User->>Ctrl: "Send(ctx, input)"
    Ctrl->>Ctrl: "runWithRunner(ctx, input)"
    Ctrl->>Agt: "Run(ctx, input)"
    Agt->>Prov: "Stream(ctx, req)"
    Prov-->>Agt: "Chunk{Type: ChunkToolCall, ToolCall}"
    Agt->>Ctrl: "ApprovalRequest"
    Ctrl-->>Agt: "Approved"
    Agt->>ToolReg: "Execute(ctx, args)"
    ToolReg-->>Agt: "ToolOutput"
    Agt->>Prov: "Stream(ctx, req with ToolResult)"
    Prov-->>Agt: "Chunk{Type: ChunkText, Text}"
    Agt->>Ctrl: "Event{Kind: Text}"
```
Sources: [internal/session/control/controller.go:1-10](), [internal/runtime/agent/agent.go:1026-1040](), [internal/contract/provider/provider.go:29-44](), [internal/contract/tool/tool.go:1-3]()

---

### Subsystem Summary Table

| Subsystem | Responsibility | Key Code Entity |
| :--- | :--- | :--- |
| **Agent Run Loop** | Execution loop and tool dispatch | `agent.Agent` [internal/runtime/agent/agent.go:1-10]() |
| **Controller** | Session driver and command routing | `control.Controller` [internal/session/control/controller.go:1-10]() |
| **Provider** | LLM backend abstraction | `provider.Provider` [internal/contract/provider/provider.go:29-44]() |
| **Event System** | Typed stream and frontend sync | `event.Sink` [internal/contract/event/event.go:23-97]() |
| **Persistence** | DAG event logs and CAS snapshots | `checkpoint` [internal/state/checkpoint/checkpoint.go:1-10]() |
| **Recovery** | Safety gates and auto-guard | `recovery` [internal/session/control/controller_deps.go:37-39]() |

Sources: [internal/runtime/agent/agent.go:1-10](), [internal/session/control/controller.go:1-10](), [internal/contract/provider/provider.go:29-44](), [internal/contract/event/event.go:23-97](), [internal/state/checkpoint/checkpoint.go:1-10](), [internal/session/control/controller_deps.go:37-39]()

---

### Child Pages

- [Agent Run Loop](#2.1) — Agent struct, `run_loop`/`turnruntime`, sampling attempts, `execute_one` vs `execute_batch` dispatch, nested invoke, interrupted recovery, output budget, response boundaries, errors and cancellation.
- [Context Compaction](#2.2) — `compact.go` thresholds and planning, context manager/receipts, context overflow, summary retry and failure codes, compaction notices surfaced to frontends.
- [Controller & Session Driver](#2.3) — `internal/session/control`: `port`/`turn_submit`/`turn_entry`, inbox and steering, approval orchestration, cancel ordering, admission guard, write authority, turn projection, slash dispatch.
- [Provider Interface & LLM Backends](#2.4) — Provider interface and factory registry; OpenAI, Anthropic and Responses API implementations; streaming, continuation and terminal calls, retry/stream-interrupt, tool args, effort, pricing/billing catalogs.
- [Event System](#2.5) — `internal/contract/event` hierarchy, notice codes, `eventwire` DTOs, sinks and history projection, how events reach TUI, serve SSE and desktop.
- [Sessions, Checkpoints & Persistence](#2.6) — `internal/state`: `sessionstore` DAG log and saves, branches, `trustedstate` object cache and file ids, checkpoints, `sessioninbox`, memory stores, migration and recovery archives.
- [Auto Guard & Recovery System](#2.7) — `internal/runtime/recovery` and guardian safety sub-agent, interrupted recovery precedence, stream failure recovery, orphan inbox recovery, integration with the permission gate.

---

# Page: Agent Run Loop

# Agent Run Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/blocked_call_refusals.test.ts](desktop/frontend-next/src/i18n/blocked_call_refusals.test.ts)
- [desktop/frontend-next/src/port/wire.ts](desktop/frontend-next/src/port/wire.ts)
- [desktop/frontend-next/src/ui/cards/ToolAccess.i18n.test.tsx](desktop/frontend-next/src/ui/cards/ToolAccess.i18n.test.tsx)
- [desktop/frontend-next/src/ui/cards/outcome.ts](desktop/frontend-next/src/ui/cards/outcome.ts)
- [docs/CONTROLLER_ROUTING_ROOT_BUDGET.md](docs/CONTROLLER_ROUTING_ROOT_BUDGET.md)
- [docs/EXPLICIT_SKILL_ROOT_BUDGET.md](docs/EXPLICIT_SKILL_ROOT_BUDGET.md)
- [docs/HOOK_WORKSPACE_INVALIDATION_SECURITY.md](docs/HOOK_WORKSPACE_INVALIDATION_SECURITY.md)
- [internal/assembly/boot/effect_hook_checkpoint_test.go](internal/assembly/boot/effect_hook_checkpoint_test.go)
- [internal/assembly/boot/effect_hook_workspace_mutation_test.go](internal/assembly/boot/effect_hook_workspace_mutation_test.go)
- [internal/assembly/boot/effect_markdown_only_turn_test.go](internal/assembly/boot/effect_markdown_only_turn_test.go)
- [internal/assembly/boot/effect_routing_root_budget_test.go](internal/assembly/boot/effect_routing_root_budget_test.go)
- [internal/assembly/boot/effect_script_test.go](internal/assembly/boot/effect_script_test.go)
- [internal/assembly/boot/effect_skill_root_budget_test.go](internal/assembly/boot/effect_skill_root_budget_test.go)
- [internal/assembly/boot/effect_supporting_verification_test.go](internal/assembly/boot/effect_supporting_verification_test.go)
- [internal/assembly/boot/effect_unversioned_prose_test.go](internal/assembly/boot/effect_unversioned_prose_test.go)
- [internal/assembly/boot/pretool_access_test.go](internal/assembly/boot/pretool_access_test.go)
- [internal/contract/event/event.go](internal/contract/event/event.go)
- [internal/contract/event/workspace_mutation.go](internal/contract/event/workspace_mutation.go)
- [internal/contract/eventwire/wire.go](internal/contract/eventwire/wire.go)
- [internal/contract/tool/invoke.go](internal/contract/tool/invoke.go)
- [internal/frontend/cli/review_target_access_test.go](internal/frontend/cli/review_target_access_test.go)
- [internal/frontend/cli/run_flag_surface_test.go](internal/frontend/cli/run_flag_surface_test.go)
- [internal/runtime/agent/agent.go](internal/runtime/agent/agent.go)
- [internal/runtime/agent/agent_config.go](internal/runtime/agent/agent_config.go)
- [internal/runtime/agent/agent_options.go](internal/runtime/agent/agent_options.go)
- [internal/runtime/agent/blocked_call_identity_test.go](internal/runtime/agent/blocked_call_identity_test.go)
- [internal/runtime/agent/execute_batch.go](internal/runtime/agent/execute_batch.go)
- [internal/runtime/agent/execute_one.go](internal/runtime/agent/execute_one.go)
- [internal/runtime/agent/final_readiness.go](internal/runtime/agent/final_readiness.go)
- [internal/runtime/agent/final_readiness_test.go](internal/runtime/agent/final_readiness_test.go)
- [internal/runtime/agent/hook_checkpoint_test.go](internal/runtime/agent/hook_checkpoint_test.go)
- [internal/runtime/agent/nested_invoke.go](internal/runtime/agent/nested_invoke.go)
- [internal/runtime/agent/pretool_access.go](internal/runtime/agent/pretool_access.go)
- [internal/runtime/agent/pretool_access_test.go](internal/runtime/agent/pretool_access_test.go)
- [internal/runtime/agent/run_loop.go](internal/runtime/agent/run_loop.go)
- [internal/runtime/agent/shell_shape_gates.go](internal/runtime/agent/shell_shape_gates.go)
- [internal/runtime/agent/supporting_verification_test.go](internal/runtime/agent/supporting_verification_test.go)
- [internal/runtime/agent/taskstate.go](internal/runtime/agent/taskstate.go)
- [internal/runtime/agent/taskstate_test.go](internal/runtime/agent/taskstate_test.go)
- [internal/runtime/agent/workspace_hook_mutation_test.go](internal/runtime/agent/workspace_hook_mutation_test.go)
- [internal/runtime/agent/workspace_mutation.go](internal/runtime/agent/workspace_mutation.go)
- [internal/runtime/agent/workspace_mutation_test.go](internal/runtime/agent/workspace_mutation_test.go)
- [internal/runtime/agent/workspace_scan.go](internal/runtime/agent/workspace_scan.go)
- [internal/runtime/agent/workspace_scan_test.go](internal/runtime/agent/workspace_scan_test.go)
- [internal/runtime/capability/semantic.go](internal/runtime/capability/semantic.go)
- [internal/runtime/capability/semantic_usage_test.go](internal/runtime/capability/semantic_usage_test.go)
- [internal/safety/evidence/obligation.go](internal/safety/evidence/obligation.go)
- [internal/safety/evidence/prose_scope.go](internal/safety/evidence/prose_scope.go)
- [internal/safety/evidence/prose_scope_test.go](internal/safety/evidence/prose_scope_test.go)
- [internal/safety/evidence/supporting_verification_test.go](internal/safety/evidence/supporting_verification_test.go)
- [internal/session/control/run_ceiling.go](internal/session/control/run_ceiling.go)
- [internal/session/control/skill_root_budget_test.go](internal/session/control/skill_root_budget_test.go)
- [internal/session/control/turn_entry.go](internal/session/control/turn_entry.go)
- [internal/session/control/turn_orchestrator.go](internal/session/control/turn_orchestrator.go)
- [internal/tools/builtin/readfile_nested_test.go](internal/tools/builtin/readfile_nested_test.go)
- [internal/tools/builtin/target_access.go](internal/tools/builtin/target_access.go)
- [internal/tools/builtin/target_access_test.go](internal/tools/builtin/target_access_test.go)
- [internal/tools/script/script.go](internal/tools/script/script.go)
- [tools/repolint/wireparity.go](tools/repolint/wireparity.go)

</details>



## Purpose and Scope

The Agent Run Loop is the central execution engine of Reasonix, primarily implemented in `internal/runtime/agent/agent.go` and `internal/runtime/agent/run_loop.go` [internal/runtime/agent/agent.go:1-4](), [internal/runtime/agent/run_loop.go:1-3](). It orchestrates interaction between the large language model backend (`provider.Provider`), the tool registry (`tool.Registry`), and the session state to execute user conversations, processing turns of model completions and tool calls.

This page serves as a **PARENT** overview that introduces key components such as the `Agent` struct, the turn runtime model, and the distinctions between single-call and batch executions. Detailed behavior and specific subsystems are delegated to child pages for in-depth exploration:

- [Evidence Ledger & Operation Gating](#2.1.1) — covering evidence obligations, receipt management, path role enforcement, readiness checks, workspace scanning, and verdict/divergence contracts.
- [Sub-agents, Tasks & Parallel Fleets](#2.1.2) — detailing sub-agent management, task tools, background jobs, write claims, recovery, and scheduling fan-out.


---

## 1. Core Execution Engine & Turn Runtime

At its heart, the Agent Run Loop is responsible for processing a single conversational *turn* inside its `Run()` method. Each turn begins by setting up a fresh `turnRuntime` state instance where per-turn constraints, budget accounting, and policy decisions are established.  

The `beginRunTurn` method is responsible for this initialization, including managing the evidence ledger scope and job session leases for mutating background tasks. It also reconciles scoped delivery metadata and readiness recovery flags from previous runs, thus providing the foundation for the turn execution and audit [internal/runtime/agent/run_loop.go:128-190]().

The `turnRuntime` struct encapsulates this host state for a single turn and carries fields related to usage budgets (time, tokens, money), remaining steps, input/output capture, delivery criteria, readiness verdicts, and recovery contexts. Notably, it holds the mutable budget and progress watcher instances which govern loop breaks and retries.

### Sampling Attempts & Stream Recovery

LLM completions are streamed from the provider with bounded retry attempts to handle transient failures or malformed outputs. The agent sets constants such as `maxStreamRecoveries` and `maxSamplingAttempts` to permit multiple back-to-back streaming calls, enabling recovery without losing prior partial results [internal/runtime/agent/agent.go:47-50](). If repeated final answers lack visible content, the run loop employs synthetic retries and injects visible-answer prefixes as recovery prompts.

---

### Diagram: Turn Initialization & Execution Flow

```mermaid
graph TD
    NL["Natural Language: User Prompt & Instructions"]
    
    AgentRun["Agent.Run(ctx, input)"]
    BeginRunTurn["Agent.beginRunTurn(ctx, input)"]
    TurnRuntime["turnRuntime (per-turn state)"]
    PolicyEngine["Task Policy & Budgeting Engine"]
    EvidenceLedger["Evidence Ledger & Delivery Scope"]
    ProviderCall["provider.Provider.Stream()"]
    
    NL --> AgentRun
    AgentRun --> BeginRunTurn
    BeginRunTurn --> TurnRuntime
    TurnRuntime --> PolicyEngine
    TurnRuntime --> EvidenceLedger
    TurnRuntime --> ProviderCall
```

Sources: [internal/runtime/agent/agent.go:23-59](), [internal/runtime/agent/run_loop.go:128-190]()


---

## 2. Tool Dispatch: `executeOne` vs `executeBatch`

When the model response includes tool call instructions (`ToolCall`s), the run loop dispatches these calls for execution. The `Agent` exposes two fundamental dispatch modes:

- `executeOne`: Executes a single tool call atomically, guaranteeing consistent event sinks and managing evidence and policy checks. This method is fully thread-safe and supports nested sub-agent execution via `nestedInvoker` call contexts [internal/runtime/agent/execute_one.go:106-170]().
- `executeBatch`: Handles multiple tool calls returned together by the provider in a batch, optimizing for throughput by running read-only calls in parallel and serializing mutating or verification calls to maintain ledger consistency.

### Nested Invocation & Sub-agent Event Routing

Each tool call carries contextual metadata such as parent call ID, the event sink, and the user Asker interface for interactive prompt blocking. This context is threaded through `WithCallContext` allowing nested sub-agents (spawned via `task` tool or invocation from other tools) to ship event streams into their parent's event channel, preserving traceability and isolation [internal/runtime/agent/agent.go:80-116]().

### Interrupted Runs & Output Budget

To prevent runaway resource use and infinite loops, the agent enforces output budgets and round caps. A single tool's output is clipped at 32KB by `MaxToolOutputBytes` to avoid context pollution, while the run’s total steps and reasoning byte limits guard the overall turn budget [internal/runtime/agent/agent.go:39-44]().

Retries based on "empty" or reasoning-only visible answers engage a guarded loop with counters like `maxEmptyFinalBlocks` and `maxExecutorHandoffNudges` to break potential infinite generation loops [internal/runtime/agent/agent.go:45-51]().

---

### Diagram: Tool Dispatch & Execution Pipeline

```mermaid
graph TD
    ModelOutput["Model Tool Call Payloads"]
    
    AgentExecuteOne["Agent.executeOne()"]
    ToolParsing["Tool Call Parsing & Canonicalization"]
    PolicyCheck["Policy & Permission Validation"]
    MutationBarrier["Mutation Dependency Barrier"]
    ToolRegistry["tool.Registry"]
    EventSink["Event Sink & Evidence Ledger"]
    
    ModelOutput --> AgentExecuteOne
    AgentExecuteOne --> ToolParsing
    ToolParsing --> PolicyCheck
    PolicyCheck --> MutationBarrier
    MutationBarrier --> ToolRegistry
    AgentExecuteOne --> EventSink
```

Sources: [internal/runtime/agent/execute_one.go:106-170](), [internal/runtime/agent/agent.go:39-51]()


---

## 3. Response Boundaries, Error Handling & Cancellation

The run loop respects configured response boundaries to decide when a turn’s answer is final. For example, certain tools impose decision barriers indicating that no further model completion is required. The agent collates reasoning, tool results, and streaming responses into reports to present stable results and metadata.

Error and cancellation handling is integrated throughout, with deferred cleanup calls releasing leases, write claims, and workspace locks. The agent also uses guarded recovery phases to attempt to restart incomplete or interrupted turns gracefully.

Turn cancellations propagate through context cancellation signals passed to providers and tools to interrupt ongoing computations or external calls.

---

## 4. Sub-agent Isolation & Execution Contexts

Sub-agents, managed via the `task` tool and maintained in sub-agent registries, permit decomposing complex tasks into parallel or nested subtasks. Each sub-agent inherits filtered policy contexts and isolated workspace snapshots to prevent interference.

The `withAgentContext` function constructs a context enriched with job manager references, memory queues, and plan phase flags to shield sub-agents from leaking host capabilities unintentionally [internal/runtime/agent/agent.go:130-146](). Sub-agents run at increasing depth levels carried through context values to maintain hierarchical control [internal/runtime/agent/agent.go:159-164]().

For intricate details of sub-agent coordination, task monitoring, write claims, and scheduling concurrency, see the child page [Sub-agents, Tasks & Parallel Fleets](#2.1.2).

---

## 5. Summary of Key Concepts and Related Child Topics

| Concept                     | Description                                                                 | Reference & Further Reading              |
|-----------------------------|-----------------------------------------------------------------------------|------------------------------------------|
| **Agent Struct**            | Central orchestrator maintaining state, capabilities, and policy           | `internal/runtime/agent/agent.go`        |
| **Turn Runtime (`turnRuntime`)** | Per-turn encapsulation of budgets, input, output, verdicts, evidence    | `internal/runtime/agent/turnruntime.go`  |
| **Sampling Attempts & Recovery** | Managed retries on malformed streams, reasoning-only answers             | `internal/runtime/agent/agent.go`         |
| **Single vs Batch Dispatch**| `executeOne` vs parallelized batch tool call execution                      | `internal/runtime/agent/execute_one.go`, `agent.go` |
| **Nested Invocation Context** | Propagation of call context, event sinks, and sub-agent call relationships | `internal/runtime/agent/agent.go`        |
| **Output Budget & Response Boundary** | Limits on tool output size and detection of final answers              | `internal/runtime/agent/agent.go`        |
| **Interrupted Recovery**    | Grace rounds and recovery retries for interrupted or malformed turns        | `internal/runtime/agent/run_loop.go`     |
| **Error and Cancellation Handling** | Context cancellation, error propagation, and cleanup                    | `internal/runtime/agent/agent.go`        |
| **Sub-agents & Task Isolation** | Nested agents with separate contexts and progressive depth control          | See child page [Sub-agents, Tasks & Parallel Fleets](#2.1.2) |

---

## 6. Child Pages

For detailed technical coverage of critical subsystems referenced here, see these child pages:

- **[Evidence Ledger & Operation Gating](#2.1.1)** — internal evidence obligations, receipts, host-owned path management, gating before workspace mutations, auditing and verdict computation.
- **[Sub-agents, Tasks & Parallel Fleets](#2.1.2)** — management of sub-agent lifecycle, task tool orchestration, concurrency, background job integration, and recovery strategies.

---

# Summary

The Agent Run Loop is the nexus of Reasonix’s runtime, integrating natural language prompts, model completions, tool execution, policy enforcement, and session persistence into a robust conversational workflow. It balances concurrency (batch execution of safe tools) against ordering (mutation barriers), provides nested invocation isolation, and supports carefully constrained resource budgets and readiness contracts.

This design equips Reasonix to manage complex hybrid AI workflows with traceable evidence, safety gating, and extensibility across a rich ecosystem of providers, tools, and sub-agents.

---

Sources:  
- internal/runtime/agent/agent.go:1-164  
- internal/runtime/agent/execute_one.go:106-170  
- internal/runtime/agent/run_loop.go:1-190

---

# Page: Evidence Ledger & Operation Gating

# Evidence Ledger & Operation Gating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/e2ebench/memorybench.go](cmd/e2ebench/memorybench.go)
- [cmd/e2ebench/memorybench_test.go](cmd/e2ebench/memorybench_test.go)
- [desktop/frontend-next/src/ui/cards/ReceiptCard.test.tsx](desktop/frontend-next/src/ui/cards/ReceiptCard.test.tsx)
- [desktop/frontend-next/src/ui/cards/ReceiptCard.tsx](desktop/frontend-next/src/ui/cards/ReceiptCard.tsx)
- [docs/ISOLATED_RECORD_SECURITY.md](docs/ISOLATED_RECORD_SECURITY.md)
- [docs/ISOLATION_OPERATION_LEASE_SECURITY.md](docs/ISOLATION_OPERATION_LEASE_SECURITY.md)
- [docs/ISOLATION_RESULT_REINSPECTION_SECURITY.md](docs/ISOLATION_RESULT_REINSPECTION_SECURITY.md)
- [docs/design/TRUSTED_EXECUTION.md](docs/design/TRUSTED_EXECUTION.md)
- [internal/assembly/boot/effect_isolation_test.go](internal/assembly/boot/effect_isolation_test.go)
- [internal/assembly/boot/effect_prose_after_check_test.go](internal/assembly/boot/effect_prose_after_check_test.go)
- [internal/assembly/boot/evidence_seal_effect_test.go](internal/assembly/boot/evidence_seal_effect_test.go)
- [internal/assembly/boot/extension_sidecar_test.go](internal/assembly/boot/extension_sidecar_test.go)
- [internal/base/filelock/filelock.go](internal/base/filelock/filelock.go)
- [internal/base/filelock/filelock_test.go](internal/base/filelock/filelock_test.go)
- [internal/base/filelock/lock_unix.go](internal/base/filelock/lock_unix.go)
- [internal/base/filelock/lock_windows.go](internal/base/filelock/lock_windows.go)
- [internal/base/filelock/root.go](internal/base/filelock/root.go)
- [internal/base/filelock/root_process_test.go](internal/base/filelock/root_process_test.go)
- [internal/base/filelock/root_test.go](internal/base/filelock/root_test.go)
- [internal/contract/event/record.go](internal/contract/event/record.go)
- [internal/ext/extension/dispatch/dispatch_test.go](internal/ext/extension/dispatch/dispatch_test.go)
- [internal/frontend/cli/task.go](internal/frontend/cli/task.go)
- [internal/runtime/agent/contract_shadow.go](internal/runtime/agent/contract_shadow.go)
- [internal/runtime/agent/evidence_seal.go](internal/runtime/agent/evidence_seal.go)
- [internal/runtime/agent/extension_prose_waiver_test.go](internal/runtime/agent/extension_prose_waiver_test.go)
- [internal/runtime/agent/host_owned_path.go](internal/runtime/agent/host_owned_path.go)
- [internal/runtime/agent/path_effect.go](internal/runtime/agent/path_effect.go)
- [internal/runtime/agent/prose_after_check_test.go](internal/runtime/agent/prose_after_check_test.go)
- [internal/runtime/agent/receipt_host_owned_test.go](internal/runtime/agent/receipt_host_owned_test.go)
- [internal/runtime/agent/receipt_host_owned_windows_test.go](internal/runtime/agent/receipt_host_owned_windows_test.go)
- [internal/runtime/agent/receipt_plan_gaps.go](internal/runtime/agent/receipt_plan_gaps.go)
- [internal/runtime/agent/receipt_plan_gaps_test.go](internal/runtime/agent/receipt_plan_gaps_test.go)
- [internal/runtime/agent/task_contract.go](internal/runtime/agent/task_contract.go)
- [internal/runtime/agent/task_contract_test.go](internal/runtime/agent/task_contract_test.go)
- [internal/runtime/agent/tool_receipts.go](internal/runtime/agent/tool_receipts.go)
- [internal/runtime/agent/turn_snapshot.go](internal/runtime/agent/turn_snapshot.go)
- [internal/runtime/completion/report.go](internal/runtime/completion/report.go)
- [internal/runtime/completion/report_test.go](internal/runtime/completion/report_test.go)
- [internal/runtime/contract/contract.go](internal/runtime/contract/contract.go)
- [internal/runtime/contract/contract_test.go](internal/runtime/contract/contract_test.go)
- [internal/runtime/coordinator/plan_relaxation_e2e_test.go](internal/runtime/coordinator/plan_relaxation_e2e_test.go)
- [internal/runtime/isolation/cached_result_test.go](internal/runtime/isolation/cached_result_test.go)
- [internal/runtime/isolation/durable.go](internal/runtime/isolation/durable.go)
- [internal/runtime/isolation/operation_boundary_test.go](internal/runtime/isolation/operation_boundary_test.go)
- [internal/runtime/isolation/record_boundary.go](internal/runtime/isolation/record_boundary.go)
- [internal/runtime/isolation/record_boundary_test.go](internal/runtime/isolation/record_boundary_test.go)
- [internal/runtime/isolation/record_paths.go](internal/runtime/isolation/record_paths.go)
- [internal/runtime/isolation/store.go](internal/runtime/isolation/store.go)
- [internal/runtime/isolation/store_test.go](internal/runtime/isolation/store_test.go)
- [internal/runtime/isolation/tools.go](internal/runtime/isolation/tools.go)
- [internal/runtime/plancontract/plan.go](internal/runtime/plancontract/plan.go)
- [internal/runtime/taskmonitor/jsonstore.go](internal/runtime/taskmonitor/jsonstore.go)
- [internal/runtime/verdict/divergence.go](internal/runtime/verdict/divergence.go)
- [internal/runtime/verdict/verdict.go](internal/runtime/verdict/verdict.go)
- [internal/runtime/verdict/verdict_test.go](internal/runtime/verdict/verdict_test.go)
- [internal/safety/evidence/baseline.go](internal/safety/evidence/baseline.go)
- [internal/safety/evidence/evidence.go](internal/safety/evidence/evidence.go)
- [internal/safety/evidence/host_owned_test.go](internal/safety/evidence/host_owned_test.go)
- [internal/safety/evidence/receipt.go](internal/safety/evidence/receipt.go)
- [internal/session/control/goal_resume_contract_test.go](internal/session/control/goal_resume_contract_test.go)
- [internal/session/control/jobs_bridge.go](internal/session/control/jobs_bridge.go)
- [internal/session/control/memory_recall_audit_test.go](internal/session/control/memory_recall_audit_test.go)
- [internal/session/control/memory_suppression_identity_test.go](internal/session/control/memory_suppression_identity_test.go)
- [internal/state/trajectory/recorder.go](internal/state/trajectory/recorder.go)
- [internal/state/trajectory/recorder_test.go](internal/state/trajectory/recorder_test.go)

</details>



## Purpose & Scope

This page describes Reasonix's internal evidence and gating architecture designed to enforce safety, progress obligations, and correctness in model-driven operations. Central to this is the **Evidence Ledger**, which records immutable receipts of tool calls and their side effects and serves as the authoritative source for gating agent execution, verifying step completions, and managing task/plan contracts against Trusted Host State (THS).

We cover the data flow for evidence collection, path roles and host-owned paths safeguarding, final readiness verification checks, workspace path state scanning, contract and criterion evaluation, verdict calculation, and detection of execution divergence.

---

## 1. Evidence Ledger & Tool Receipt Recording

The **Evidence Ledger** is a thread-safe append-only log recording `Receipts` of every tool execution relevant to task progress and safety obligations. It is implemented in the `internal/safety/evidence` package as the `Ledger` struct, which guards receipts with a mutex for concurrent accesses [internal/safety/evidence/evidence.go:90-159](). 

- **Receipts** include tool invocation metadata, success/failure flags, mutated paths, verification coverage, and todos updated.
- The ledger supports querying whether verification commands passed post-mutation, tracking review coverage, and hosting concurrency-safe progress counters.

The `Agent` records tool receipts at the end of each tool execution via the method `recordToolReceipts` in `internal/runtime/agent/tool_receipts.go`. This method constructs the receipt with observed facts, decorates it with execution info such as exit code and viewed paths, applies host-owned stamps for authority semantics, and finally records it into the ledger [internal/runtime/agent/tool_receipts.go:14-60]().

### Diagram: Tool Execution Produces Evidence Receipt

```mermaid
graph TD
    NL1["NaturalLanguageUserPrompt"]
    NL2["AgentTurnExecution"]
    CE1["Agent.executeOne()"]
    CE2["Tool Execution"]
    CE3["evidence.Ledger.Record(receipt)"]
    CE4["Receipt Appended to Ledger"]

    NL1 --> NL2
    NL2 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4

    subgraph NaturalLanguageSpace
      NL1
      NL2
    end

    subgraph CodeEntitySpace
      CE1
      CE2
      CE3
      CE4
    end
```

**Sources:**  
`internal/safety/evidence/evidence.go:90-159`  
`internal/runtime/agent/tool_receipts.go:14-60`  

---

## 2. Operation Gating & Policy Enforcement

The agent run loop controls operation gating primarily in the function `Agent.resolveToolPolicy()` [internal/runtime/agent/execute_one.go:69-126](). This method applies layered gating rules:

1. **Plan Mode and Proxy Resolution:** Certain tools are intercepted or rerouted when operating in plan mode or when resolving proxies for execution.
2. **Contextual Tool Gates:** Conditions such as whether a tool like `complete_step` or `update_goal` is valid in the workflow context are enforced, avoiding invalid use [internal/runtime/agent/execute_one.go:128-158]().
3. **Mutation Dependency Barrier:** If a tool invocation failed after a mutation, further mutation or verification tools in the same batch turn are gated to prevent inconsistent state progression [internal/runtime/agent/execute_one.go:160-184]().
4. **Evidence and Permission Validation:** Before accepting a mutation or write operation, the ledger's state and evidence obligations are checked to ensure prerequisites like verification and sign-off are met [internal/runtime/agent/execute_one.go:107-124]().

**Sources:**  
`internal/runtime/agent/execute_one.go:69-184`  

---

## 3. Todo States, Serial Task Lists & Completion Sign-Off

Reasonix enforces strict serial and structural representation of progress steps using the `todo_write` and `complete_step` commands. These are tracked and enforced through evidence-backed contracts and ledger receipts.

- **`todo_write`**: Maintains a serial todo list reflecting sub-tasks or steps that must be completed in order [internal/safety/evidence/evidence.go:14-55]().
- **`complete_step`**: Reports the participant's completion of a defined step, supported by evidence receipts validating the actual state behind the progress claim.

### Serial Todo Validation

The ledger and the readiness checks enforce:
- Only one in-progress item at a time.
- Completed steps form a prefix with no gaps.
- Support two-level segmented task lists (phase headers and sub-steps).

### Evidence Categories for Completion Steps

Host policy in `complete_step` requires receipts that match evidence categories such as verification commands, structured reviews, diff approvals, file coverage, and manual overrides [internal/tool/builtin/completestep.go:20-82]().

**Sources:**  
`internal/safety/evidence/evidence.go:14-103`  
`internal/tool/builtin/completestep.go:20-82`  

---

## 4. Task Contracts & Plan Contracts

The agent maintains **task contracts** representing the current and baseline expectations for task progress, requirements, and acceptance criteria. According to `docs/design/TRUSTED_EXECUTION.md`, contracts are managed under Trusted Host State (THS) [docs/design/TRUSTED_EXECUTION.md:23-31]().

- Contracts are loaded, evaluated, and settled based on the host-defined contract revision recorded in THS. 
- The agent exposes a `contractState` capturing the contract record, revision ID, decision (e.g., accepted, tightened), and criteria [internal/runtime/agent/task_contract.go:18-55]().
- Contracts derive from baseline checks, tests, plan contract acceptance criteria, and recent ledger observations.
- The `Agent.settleContract()` and `EvidenceSeal` coordinate to seal shadow evidence bundles and task contracts into the store [internal/runtime/agent/evidence_seal.go:126-195]().

### Diagram: Task and Plan Contract Interaction

```mermaid
graph TD
    NL1["UserPlanPromptAndObjectives"]
    CE1["plancontract.Plan"]
    CE2["Agent.settleContract()"]
    CE3["contract.Contract"]
    CE4["EvidenceSeal.sealShadowBundle()"]
    CE5["trustedstate.Store"]

    NL1 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE4 --> CE5

    subgraph NaturalLanguageSpace
      NL1
    end

    subgraph CodeEntitySpace
      CE1
      CE2
      CE3
      CE4
      CE5
    end
```

**Sources:**  
`docs/design/TRUSTED_EXECUTION.md:23-31`  
`internal/runtime/agent/task_contract.go:18-135`  
`internal/runtime/agent/evidence_seal.go:126-195`  

---

## 5. Path Roles & Host-Owned Path Management

Path role classification in the ledger and agent categorizes file system paths in terms of watched paths attributed as mutated by tool calls, filtering out uninteresting or host-owned paths like internal snapshot stores.

The `pathSnapshot` type captures a view of workspace paths before a tool call, including their file attributes. Comparing snapshots with current states (`pathSnapshot.since()`) detects modified or created files to record in receipts [internal/runtime/agent/path_effect.go:26-133](). `decorateObservedPaths()` updates receipt metadata with proven mutations and linked write targets [internal/runtime/agent/path_effect.go:138-171]().

Host-owned path management ensures that writes to internal Reasonix storage paths (e.g., snapshots and checkpoints directories) are not mistaken for user workspace changes, preserving accurate obligation tracking [internal/runtime/agent/receipt_host_owned_test.go:91-152]().

**Sources:**  
`internal/runtime/agent/path_effect.go:26-195`  
`internal/runtime/agent/receipt_host_owned_test.go:91-152`  

---

## 6. Workspace Scanning for Readiness & Evidence Validation

On each agent turn, a workspace scan is performed to collect metadata about workspace files and directory entries, excluding VCS store directories. This snapshot informs whether file changes are within scope of delivery/contract and supports readiness decisions about missing verification or reviews.

**Sources:**  
`internal/runtime/agent/workspace_scan.go:15-126`  

---

## 7. Final Readiness Checks, Verdicts & Divergence Detection

Before closing a task turn, the agent performs a **final readiness check** that inspects:
- The **evidence ledger** for missing obligations (unperformed project checks, missing todo completions, failing verification, signoff, review, or mutation-related criteria).
- The current **task contract** for criteria satisfaction.
- Whether task plan requirements are met or divergence exists [internal/runtime/agent/task_contract.go:96-135]().

This logic is encapsulated in `Agent.finalReadinessCheckFor()` which returns a detailed readiness status enumerating specific missing items and reasons.

**Sources:**  
`internal/runtime/agent/task_contract.go:96-135`  

---

## 8. Verdict Calculations, Divergence Handling & Frontend Projections

The system synthesizes **verdicts** indicating criterion satisfaction, whether from passing commands, changed code baseline, or captured tests [internal/runtime/verdict/verdict.go](). Divergence detection identifies cases where evidence in the ledger no longer aligns with contract expectations, flagging stale or missing obligations.

On the frontend, components such as `ReceiptCard` and `ReceiptHint` project these sealed host records (`desktop/frontend-next/src/ui/cards/ReceiptCard.tsx:1-142`):
- A surface that renders "done", "verified", or "shipped" is purely a projection of a sealed host record (`docs/design/TRUSTED_EXECUTION.md:16-22`).
- Gaps (e.g., `unbacked_claim`, `unproven_criterion`, `failed_verification`, `stale_verification`) are rendered explicitly with structured localizations without creating factual assertions on the client side [desktop/frontend-next/src/ui/cards/ReceiptCard.tsx:21-37]().

**Sources:**  
`internal/runtime/verdict/verdict.go`  
`desktop/frontend-next/src/ui/cards/ReceiptCard.tsx:1-142`  
`docs/design/TRUSTED_EXECUTION.md:16-22`  

---

# Summary & Key Classes/Functions

| Concept                           | Key Types / Functions                                         | Description                                   |
|----------------------------------|---------------------------------------------------------------|-----------------------------------------------|
| Evidence Ledger                  | `evidence.Ledger`, `Receipt`                                  | Append-only record of executed tool outcomes. |
| Tool Receipt Recording           | `Agent.recordToolReceipts`                                    | Constructs and logs tool receipt evidence.    |
| Operation Gating Pipeline        | `Agent.resolveToolPolicy`                                     | Enforces pre-execution gating rules.          |
| Todo & Signoff                  | `todo_write`, `complete_step` tools; `finalReadinessCheck`    | Serial progress lists combined with evidence-backed completions. |
| Task & Plan Contracts            | `contractState`, `Agent.settleContract`                       | Immutable acceptance contracts with criteria.|
| Path Roles & Host-Owned Paths    | `pathSnapshot`, `decorateObservedPaths`                       | Track file system changes and hide host internal writes. |
| Workspace Scan                  | `scanWorkspaceTo`                                             | Metadata layer for workspace files and dirs. |
| Final Readiness Check            | `finalReadinessCheck`, `Agent.finalReadinessCheckFor`        | Determines if task execution can conclude.    |
| Verdict & Divergence             | `verdict.Frozen`, divergence detection                        | Accuracy and consistency of evidence-to-contract matching.|

---

# References & Further Reading

- Trusted Execution Layer: `docs/design/TRUSTED_EXECUTION.md` [lines 1-114]()
- Evidence Ledger and Tool Receipt Recording: `internal/safety/evidence/evidence.go` [lines 90-159](), `internal/runtime/agent/tool_receipts.go` [lines 14-60]()
- Operation Gating Pipeline: `internal/runtime/agent/execute_one.go` [lines 69-184]()
- Todo States, Completion Sign-off: `internal/safety/evidence/evidence.go` [lines 14-103](), `internal/tool/builtin/completestep.go` [lines 20-82]()
- Task Contracts: `internal/runtime/agent/task_contract.go` [lines 18-55, 93-135]()
- Path Snapshot & Host-Owned Paths: `internal/runtime/agent/path_effect.go` [lines 26-171](), `internal/runtime/agent/receipt_host_owned_test.go` [lines 91-152]()
- Verdict Projection UI: `desktop/frontend-next/src/ui/cards/ReceiptCard.tsx` [lines 1-142]()

---

**Sources:**  
`docs/design/TRUSTED_EXECUTION.md`,  
`internal/safety/evidence/evidence.go`,  
`internal/runtime/agent/tool_receipts.go`,  
`internal/runtime/agent/execute_one.go`,  
`internal/tool/builtin/completestep.go`,  
`internal/runtime/agent/task_contract.go`,  
`internal/runtime/agent/path_effect.go`,  
`internal/runtime/agent/receipt_host_owned_test.go`,  
`desktop/frontend-next/src/ui/cards/ReceiptCard.tsx`

---

# Page: Sub-agents, Tasks & Parallel Fleets

# Sub-agents, Tasks & Parallel Fleets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/state/fold.ts](desktop/frontend-next/src/state/fold.ts)
- [desktop/frontend-next/src/state/fold_nested.test.ts](desktop/frontend-next/src/state/fold_nested.test.ts)
- [desktop/frontend-next/src/state/subagent_progress.test.ts](desktop/frontend-next/src/state/subagent_progress.test.ts)
- [desktop/frontend-next/src/ui/DeckChips.test.tsx](desktop/frontend-next/src/ui/DeckChips.test.tsx)
- [desktop/frontend-next/src/ui/DeckChips.tsx](desktop/frontend-next/src/ui/DeckChips.tsx)
- [desktop/frontend-next/src/ui/agent-transcript.interaction.test.tsx](desktop/frontend-next/src/ui/agent-transcript.interaction.test.tsx)
- [desktop/frontend-next/src/ui/delegation.ts](desktop/frontend-next/src/ui/delegation.ts)
- [desktop/frontend-next/src/ui/panels/AgentTranscript.tsx](desktop/frontend-next/src/ui/panels/AgentTranscript.tsx)
- [desktop/frontend-next/src/ui/panels/Agents.test.tsx](desktop/frontend-next/src/ui/panels/Agents.test.tsx)
- [desktop/frontend-next/src/ui/panels/Agents.tsx](desktop/frontend-next/src/ui/panels/Agents.tsx)
- [docs/DELEGATION_PANIC_OUTCOME_SECURITY.md](docs/DELEGATION_PANIC_OUTCOME_SECURITY.md)
- [docs/ISOLATION_NATIVE_CI.md](docs/ISOLATION_NATIVE_CI.md)
- [docs/JOB_PANIC_RESULT_SECURITY.md](docs/JOB_PANIC_RESULT_SECURITY.md)
- [docs/JOB_RESOURCE_FINALIZATION_SECURITY.md](docs/JOB_RESOURCE_FINALIZATION_SECURITY.md)
- [internal/assembly/boot/boot.go](internal/assembly/boot/boot.go)
- [internal/assembly/boot/delegation.go](internal/assembly/boot/delegation.go)
- [internal/assembly/boot/effect_delegate_named_image_test.go](internal/assembly/boot/effect_delegate_named_image_test.go)
- [internal/assembly/boot/effect_job_no_launch_test.go](internal/assembly/boot/effect_job_no_launch_test.go)
- [internal/assembly/boot/effect_profile_panic_test.go](internal/assembly/boot/effect_profile_panic_test.go)
- [internal/assembly/boot/effect_root_token_budget_test.go](internal/assembly/boot/effect_root_token_budget_test.go)
- [internal/assembly/boot/effort_provider_audit_effect_test.go](internal/assembly/boot/effort_provider_audit_effect_test.go)
- [internal/assembly/boot/effort_switch_audit_effect_test.go](internal/assembly/boot/effort_switch_audit_effect_test.go)
- [internal/assembly/boot/skill_subagent.go](internal/assembly/boot/skill_subagent.go)
- [internal/assembly/boot/subagent_config.go](internal/assembly/boot/subagent_config.go)
- [internal/assembly/boot/subagent_effort_effect_test.go](internal/assembly/boot/subagent_effort_effect_test.go)
- [internal/assembly/boot/subagent_effort_models_test.go](internal/assembly/boot/subagent_effort_models_test.go)
- [internal/assembly/boot/subagent_model_test.go](internal/assembly/boot/subagent_model_test.go)
- [internal/base/testenv/ci_workflow_test.go](internal/base/testenv/ci_workflow_test.go)
- [internal/runtime/agent/root_token_budget_test.go](internal/runtime/agent/root_token_budget_test.go)
- [internal/runtime/agent/root_token_scope_test.go](internal/runtime/agent/root_token_scope_test.go)
- [internal/runtime/agent/task_images.go](internal/runtime/agent/task_images.go)
- [internal/runtime/agent/task_images_test.go](internal/runtime/agent/task_images_test.go)
- [internal/runtime/delegation/delegation_lifecycle.go](internal/runtime/delegation/delegation_lifecycle.go)
- [internal/runtime/delegation/delegation_liveness_binding_test.go](internal/runtime/delegation/delegation_liveness_binding_test.go)
- [internal/runtime/delegation/fleet.go](internal/runtime/delegation/fleet.go)
- [internal/runtime/delegation/job_finalization.go](internal/runtime/delegation/job_finalization.go)
- [internal/runtime/delegation/panic_outcome_test.go](internal/runtime/delegation/panic_outcome_test.go)
- [internal/runtime/delegation/profile_completion.go](internal/runtime/delegation/profile_completion.go)
- [internal/runtime/delegation/subagent_liveness.go](internal/runtime/delegation/subagent_liveness.go)
- [internal/runtime/delegation/subagent_liveness_test.go](internal/runtime/delegation/subagent_liveness_test.go)
- [internal/runtime/delegation/subagent_progress.go](internal/runtime/delegation/subagent_progress.go)
- [internal/runtime/delegation/subagent_progress_ran.go](internal/runtime/delegation/subagent_progress_ran.go)
- [internal/runtime/delegation/task.go](internal/runtime/delegation/task.go)
- [internal/runtime/delegation/task_description_test.go](internal/runtime/delegation/task_description_test.go)
- [internal/runtime/delegation/task_profile_test.go](internal/runtime/delegation/task_profile_test.go)
- [internal/runtime/delegation/task_schema.go](internal/runtime/delegation/task_schema.go)
- [internal/runtime/delegation/writer_no_launch_test.go](internal/runtime/delegation/writer_no_launch_test.go)
- [internal/runtime/usecap/testdata/capability_list.json](internal/runtime/usecap/testdata/capability_list.json)
- [internal/session/control/attachment_named.go](internal/session/control/attachment_named.go)
- [internal/session/control/attachment_named_test.go](internal/session/control/attachment_named_test.go)
- [internal/session/control/turn_config_reads_test.go](internal/session/control/turn_config_reads_test.go)
- [internal/session/control/turn_images.go](internal/session/control/turn_images.go)
- [internal/tools/jobs/concurrency_stress_test.go](internal/tools/jobs/concurrency_stress_test.go)
- [internal/tools/jobs/finalization.go](internal/tools/jobs/finalization.go)
- [internal/tools/jobs/finalization_test.go](internal/tools/jobs/finalization_test.go)
- [internal/tools/jobs/jobs.go](internal/tools/jobs/jobs.go)
- [internal/tools/jobs/liveness_test.go](internal/tools/jobs/liveness_test.go)
- [internal/tools/jobs/panic_recovery.go](internal/tools/jobs/panic_recovery.go)
- [internal/tools/jobs/panic_result_test.go](internal/tools/jobs/panic_result_test.go)
- [internal/tools/jobs/run.go](internal/tools/jobs/run.go)
- [scripts/ci-platform-scope.sh](scripts/ci-platform-scope.sh)
- [scripts/ci-platform-scope.test.mjs](scripts/ci-platform-scope.test.mjs)

</details>



## Purpose and Scope

This page documents the sub-agent architecture, task delegation tools (`delegation.TaskTool`), parallel execution fleets (`delegation.FleetTool`), profile specifications, write claims (`writeclaim.SubagentScheduler`), background job management (`jobs.Manager`), and frontend status tracking in DeepSeek-Reasonix. Reasonix delegates complex or isolated sub-problems to child agents via specialised tools (`task`, `read_only_task`, and `fleet`), isolating context windows while preserving secure transcripts, progress event streaming, and file system safety.

Sources: `internal/runtime/delegation/task.go:30-64` [internal/runtime/delegation/task.go:30-64](), `internal/runtime/delegation/fleet.go:28-44` [internal/runtime/delegation/fleet.go:28-44]()

---

## TaskTool & Sub-Agent Registry

The `delegation.TaskTool` struct implements the core sub-agent execution mechanism [internal/runtime/delegation/task.go:64-120](). When invoked, it instantiates an isolated sub-agent session with a designated system prompt (`DefaultTaskSystemPrompt` or `DefaultReadOnlyTaskSystemPrompt`), an isolated temporary directory manager via workspace leases, and a filtered tool registry.

To prevent infinite delegation and runaway resource usage, the sub-agent registry filters out certain meta-tools and background job control tools using the `ParentRegistry` configuration [internal/runtime/delegation/task.go:67]().

```mermaid
graph TD
    ParentAgent["Agent.runToolLoop()"] -->|"Calls task / read_only_task"| TaskTool["delegation.TaskTool"]
    TaskTool -->|"Uses WorkspaceLease"| WorkspaceLease["workspacelease.Owner"]
    TaskTool -->|"Uses ParentRegistry"| FilteredReg["tool.Registry (Filtered)"]
    FilteredReg -->|"Excludes meta-tools and background job tools"| HiddenTools["Filtered Tool Registry"]
    TaskTool -->|"Executes sub-loop"| SubAgent["Isolated Sub-agent Run"]

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 1: TaskTool Invocation and Registry Filtering Data Flow (`delegation.TaskTool`).*

Sources: `internal/runtime/delegation/task.go:30-120` [internal/runtime/delegation/task.go:30-120]()

---

## Sub-Agent Store & Transcripts

Persisted sub-agent transcripts are managed by `delegation.SubagentStore`, storing records under the project session directory (`<sessionDir>/subagents`). Each sub-agent run maintains a `SubagentMeta` sidecar capturing its execution status (`running`, `completed`, `failed`, `interrupted`), model, effort profile, tool scope, and content capsule hash.

`delegation.SubagentRun` handles active execution state, holding references to the session DAG, its ref string, and a release function. Callers can continue prior transcripts using `PrepareContinue` or fork them. The boot assembly ensures that stale running references are cleaned up when a new store is initialized, marking them as interrupted.

Sources: `internal/runtime/delegation/task.go:81` [internal/runtime/delegation/task.go:81](), `internal/assembly/boot/subagent_model_test.go:165-201` [internal/assembly/boot/subagent_model_test.go:165-201]()

---

## Parallel Task Fleets & `FleetTool`

The `delegation.FleetTool` dispatches multiple profile-aware sub-agent tasks in parallel under the session scheduler [internal/runtime/delegation/fleet.go:28-34](). Tasks can specify dependencies (`depends_on`), forming a small dependency graph where dependent tasks start from the final answers of their dependencies (e.g., research → implement → review) [internal/runtime/delegation/fleet.go:43]().

The `WithScheduler` option integrates a `writeclaim.SubagentScheduler` [internal/runtime/delegation/task.go:93](). This scheduler manages concurrency limits (`MaxSubagentConcurrency`) and write claims (`MaxParallelWriters`) for sub-agents, ensuring that non-overlapping write paths execute concurrently while overlapping paths are serialized [internal/assembly/boot/subagent_config.go:95-97, 124]().

```mermaid
graph TD
    Fleet["delegation.FleetTool"] -->|"Validates tasks & dependencies"| Preflight["Preflight & Dependency Check"]
    Preflight -->|"Queues items"| Scheduler["writeclaim.SubagentScheduler"]
    Scheduler -->|"Enforces concurrency limit"| ConcurrentWorkers["Parallel Sub-agent Executions"]
    Scheduler -->|"Enforces write claims"| WritePathCheck["Workspace Write Claims"]
    ConcurrentWorkers -->|"Streams results"| EventSink["event.Sink"]

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 2: Fleet Dispatch and Concurrency Coordination (`delegation.FleetTool`).*

Sources: `internal/runtime/delegation/fleet.go:28-78` [internal/runtime/delegation/fleet.go:28-78](), `internal/assembly/boot/subagent_config.go:95-124` [internal/assembly/boot/subagent_config.go:95-124]()

---

## Profile Specs & Write Claims

Sub-agents and parallel tasks rely on profile specifications to resolve model overrides and reasoning effort parameters dynamically. The `subagentConfig` struct, initialized by `boot.newSubagentConfig`, holds functions for resolving providers, identifying sub-agent models and efforts, and looking up skill profiles [internal/assembly/boot/subagent_config.go:22-34]().

Write claims (`internal/runtime/writeclaim`) coordinate file system write access across concurrent tasks and sub-agents. In optimistic mode (`write_lease = optimistic`), sub-agents reserve nothing up front and hold only the specific path being written, preventing deadlocks while safeguarding workspace integrity [internal/runtime/delegation/task.go:83]().

```mermaid
graph TD
    Config["config.Config"] -->|"Agent.SubagentModels"| SubagentConfig["boot.subagentConfig"]
    Skill["skill.Skill"] --> SubagentConfig
    SubagentConfig -->|"resolveProvider()"| Provider["provider.Provider"]
    SubagentConfig -->|"identity()"| ModelEffort["Model & Effort Identity"]
    SubagentConfig -->|"scheduler"| SubagentScheduler["writeclaim.SubagentScheduler"]
    SubagentScheduler -->|"Manages write claims"| WorkspaceLease["workspacelease.Owner"]

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 3: Profile Resolution and Write Claim Coordination (`boot.subagentConfig`).*

Sources: `internal/assembly/boot/subagent_config.go:22-34` [internal/assembly/boot/subagent_config.go:22-34](), `internal/runtime/delegation/task.go:83` [internal/runtime/delegation/task.go:83]()

---

## Background Jobs, Guardian, and Recovery

Background jobs, initiated by tools like `bash` or `task` with `run_in_background=true`, are managed by `jobs.Manager` [internal/tools/jobs/jobs.go:131-160](). The Manager owns a context whose lifetime spans the entire session rather than a single turn, ensuring jobs continue running across turns until explicitly killed or closed.

Resource finalization and cleanup are handled at the Manager's execution boundary via `SessionTeardown` and finalizer callbacks [internal/tools/jobs/jobs.go:81-86, 178-181](). The Manager guarantees that once a managed closure returns (or is proven unlaunchable), cleanup resources are released before completing the job channel [docs/JOB_RESOURCE_FINALIZATION_SECURITY.md:26-30]().

Sources: `internal/tools/jobs/jobs.go:81-181` [internal/tools/jobs/jobs.go:81-181](), `docs/JOB_RESOURCE_FINALIZATION_SECURITY.md:15-45` [docs/JOB_RESOURCE_FINALIZATION_SECURITY.md:15-45]()

---

## Frontend Status & Panel Integration

Frontends (such as the desktop UI in `desktop/frontend-next`) render delegation and background job statuses through dedicated components. The `Agents` panel uses `delegateStatus` and `delegateStatusLabel` to track running, done, failed, or refused sub-agents [desktop/frontend-next/src/ui/panels/Agents.tsx:33-49](), relying on helper functions in `desktop/frontend-next/src/ui/delegation.ts` [desktop/frontend-next/src/ui/delegation.ts:1-50]().

Sources: `desktop/frontend-next/src/ui/panels/Agents.tsx:1-70` [desktop/frontend-next/src/ui/panels/Agents.tsx:1-70](), `desktop/frontend-next/src/ui/delegation.ts:1-50` [desktop/frontend-next/src/ui/delegation.ts:1-50]()

---

# Page: Context Compaction

# Context Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/en_graph.ts](desktop/frontend-next/src/i18n/en_graph.ts)
- [desktop/frontend-next/src/i18n/en_metrics.ts](desktop/frontend-next/src/i18n/en_metrics.ts)
- [desktop/frontend-next/src/port/mock_graph.ts](desktop/frontend-next/src/port/mock_graph.ts)
- [desktop/frontend-next/src/port/mock_shell.ts](desktop/frontend-next/src/port/mock_shell.ts)
- [desktop/frontend-next/src/port/shell.ts](desktop/frontend-next/src/port/shell.ts)
- [desktop/frontend-next/src/port/tokens.ts](desktop/frontend-next/src/port/tokens.ts)
- [desktop/frontend-next/src/state/execution.test.ts](desktop/frontend-next/src/state/execution.test.ts)
- [desktop/frontend-next/src/state/execution.ts](desktop/frontend-next/src/state/execution.ts)
- [desktop/frontend-next/src/state/graph.test.ts](desktop/frontend-next/src/state/graph.test.ts)
- [desktop/frontend-next/src/state/graph.ts](desktop/frontend-next/src/state/graph.ts)
- [desktop/frontend-next/src/state/trajectory.test.ts](desktop/frontend-next/src/state/trajectory.test.ts)
- [desktop/frontend-next/src/state/trajectory.ts](desktop/frontend-next/src/state/trajectory.ts)
- [desktop/frontend-next/src/ui/Compaction.test.tsx](desktop/frontend-next/src/ui/Compaction.test.tsx)
- [desktop/frontend-next/src/ui/Compaction.tsx](desktop/frontend-next/src/ui/Compaction.tsx)
- [desktop/frontend-next/src/ui/Rules.test.tsx](desktop/frontend-next/src/ui/Rules.test.tsx)
- [desktop/frontend-next/src/ui/Rules.tsx](desktop/frontend-next/src/ui/Rules.tsx)
- [desktop/frontend-next/src/ui/SaveNote.tsx](desktop/frontend-next/src/ui/SaveNote.tsx)
- [desktop/frontend-next/src/ui/Shell.tsx](desktop/frontend-next/src/ui/Shell.tsx)
- [desktop/frontend-next/src/ui/gnode.ts](desktop/frontend-next/src/ui/gnode.ts)
- [desktop/frontend-next/src/ui/metric-value.test.tsx](desktop/frontend-next/src/ui/metric-value.test.tsx)
- [desktop/frontend-next/src/ui/num.ts](desktop/frontend-next/src/ui/num.ts)
- [desktop/frontend-next/src/ui/panels/Cache.tsx](desktop/frontend-next/src/ui/panels/Cache.tsx)
- [desktop/frontend-next/src/ui/panels/Context.test.tsx](desktop/frontend-next/src/ui/panels/Context.test.tsx)
- [desktop/frontend-next/src/ui/panels/Context.tsx](desktop/frontend-next/src/ui/panels/Context.tsx)
- [desktop/frontend-next/src/ui/rate.test.tsx](desktop/frontend-next/src/ui/rate.test.tsx)
- [desktop/frontend-next/src/ui/speed.test.ts](desktop/frontend-next/src/ui/speed.test.ts)
- [desktop/frontend-next/src/ui/speed.ts](desktop/frontend-next/src/ui/speed.ts)
- [docs/ROOT_AUXILIARY_TOKEN_BUDGET.md](docs/ROOT_AUXILIARY_TOKEN_BUDGET.md)
- [internal/assembly/boot/compaction_fixture_size_test.go](internal/assembly/boot/compaction_fixture_size_test.go)
- [internal/assembly/boot/compaction_model_switch_effect_test.go](internal/assembly/boot/compaction_model_switch_effect_test.go)
- [internal/assembly/boot/compaction_not_digest_effect_test.go](internal/assembly/boot/compaction_not_digest_effect_test.go)
- [internal/assembly/boot/compaction_reported_usage_effect_test.go](internal/assembly/boot/compaction_reported_usage_effect_test.go)
- [internal/assembly/boot/compaction_retention_effect_test.go](internal/assembly/boot/compaction_retention_effect_test.go)
- [internal/assembly/boot/compaction_truncated_effect_test.go](internal/assembly/boot/compaction_truncated_effect_test.go)
- [internal/assembly/boot/effect_first_token_test.go](internal/assembly/boot/effect_first_token_test.go)
- [internal/assembly/boot/effect_root_auxiliary_budget_test.go](internal/assembly/boot/effect_root_auxiliary_budget_test.go)
- [internal/assembly/boot/effect_window_overflow_test.go](internal/assembly/boot/effect_window_overflow_test.go)
- [internal/assembly/boot/setting_tool.go](internal/assembly/boot/setting_tool.go)
- [internal/assembly/boot/superseded_effect_test.go](internal/assembly/boot/superseded_effect_test.go)
- [internal/contract/provider/request.go](internal/contract/provider/request.go)
- [internal/frontend/serve/boundary.go](internal/frontend/serve/boundary.go)
- [internal/frontend/serve/boundary_test.go](internal/frontend/serve/boundary_test.go)
- [internal/model/openai/effort_override_test.go](internal/model/openai/effort_override_test.go)
- [internal/runtime/agent/compact.go](internal/runtime/agent/compact.go)
- [internal/runtime/agent/compact_summary_reset_test.go](internal/runtime/agent/compact_summary_reset_test.go)
- [internal/runtime/agent/compact_summary_retry.go](internal/runtime/agent/compact_summary_retry.go)
- [internal/runtime/agent/compact_truncated_retry_test.go](internal/runtime/agent/compact_truncated_retry_test.go)
- [internal/runtime/agent/context_block_release_test.go](internal/runtime/agent/context_block_release_test.go)
- [internal/runtime/agent/context_manager.go](internal/runtime/agent/context_manager.go)
- [internal/runtime/agent/context_overflow.go](internal/runtime/agent/context_overflow.go)
- [internal/runtime/agent/context_overflow_test.go](internal/runtime/agent/context_overflow_test.go)
- [internal/runtime/agent/context_receipt.go](internal/runtime/agent/context_receipt.go)
- [internal/runtime/agent/context_report.go](internal/runtime/agent/context_report.go)
- [internal/runtime/agent/context_status.go](internal/runtime/agent/context_status.go)
- [internal/runtime/agent/context_summary_failure_gap_test.go](internal/runtime/agent/context_summary_failure_gap_test.go)
- [internal/runtime/agent/context_usage.go](internal/runtime/agent/context_usage.go)
- [internal/runtime/agent/failure_diagnosis.go](internal/runtime/agent/failure_diagnosis.go)
- [internal/runtime/agent/output_budget.go](internal/runtime/agent/output_budget.go)
- [internal/runtime/agent/output_budget_test.go](internal/runtime/agent/output_budget_test.go)
- [internal/runtime/agent/root_auxiliary_budget_test.go](internal/runtime/agent/root_auxiliary_budget_test.go)
- [internal/runtime/agent/sampling_request.go](internal/runtime/agent/sampling_request.go)
- [internal/runtime/agent/sessionstate.go](internal/runtime/agent/sessionstate.go)
- [internal/runtime/agent/sessionstate_test.go](internal/runtime/agent/sessionstate_test.go)
- [internal/runtime/agent/usage_anchor.go](internal/runtime/agent/usage_anchor.go)
- [internal/runtime/agent/usage_anchor_test.go](internal/runtime/agent/usage_anchor_test.go)
- [internal/session/control/boundary.go](internal/session/control/boundary.go)
- [internal/session/control/boundary_project_grants_test.go](internal/session/control/boundary_project_grants_test.go)
- [internal/session/control/boundary_protect_test.go](internal/session/control/boundary_protect_test.go)
- [internal/session/control/controller_test.go](internal/session/control/controller_test.go)

</details>



Context Compaction is the subsystem responsible for managing finite LLM provider context windows within the Reasonix engine. As an agent executes turns, conversation history accumulates raw tool outputs, file contents, and reasoning steps. Compaction prevents context overflow by distilling older history into a structured summary while retaining an uncompressed, verbatim recent tail [internal/runtime/agent/compact.go:20-23](). 

The architecture relies on **prefix-cache stability**: messages are appended sequentially until compaction thresholds are crossed, after which a cache-aligned compaction projection replaces the old prefix without invalidating upstream KV cache blocks [internal/runtime/agent/compact.go:20-23](). 

Sources: [internal/runtime/agent/compact.go:20-23](), [internal/runtime/agent/context_manager.go:12-37]()

---

## 1. compact.go Thresholds & Maintenance Triggers

Context maintenance is evaluated after every turn via `ContextManager.Prepare` which is called by the agent’s run loop or explicitly by tools and controllers for on-demand compaction [internal/runtime/agent/context_manager.go:76-155](). 

### Key Constants and Ratios

| Name                          | Default            | Description                                                                                       | Location                                        |
|-------------------------------|--------------------|-------------------------------------------------------------------------------------------------|------------------------------------------------|
| `defaultCompactRatio`          | 0.85               | Fraction of the effective window before automatic compaction trigger is reached                 | [internal/runtime/agent/compact.go:24-41]() |
| `checkpointCeilingRatio`       | 0.50               | Maximum size ratio of the accepted compacted checkpoint relative to the window                  | [internal/runtime/agent/compact.go:24-41]() |
| `recentTailBudgetRatio`        | 0.10               | Fraction of window reserved for uncompressed recent tail of the conversation                    | [internal/runtime/agent/compact.go:24-41]() |
| `protocolReserveTokens`        | 256                | Reserved tokens for provider framing and control overhead not accounted within messages         | [internal/runtime/agent/compact.go:24-41]() |
| `summaryOutputMaxTokens`       | 16,384             | Maximum output tokens allotted to the summary digest                                           | [internal/runtime/agent/compact.go:24-41]() |
| `summaryRetryOutputMaxTokens`  | 32,768             | Maximum output tokens for a one-time retry after truncation of summary output                   | [internal/runtime/agent/compact.go:24-41]() |

### Compaction Trigger Computation

The effective context window (from configuration or learned bounds) defines token capacity. The system defines two main trigger points for compaction:

- **Capacity-based trigger** (`capacityCompactTrigger`) is the configured fraction of the window (default 85%) [internal/runtime/agent/compact.go:91-104]()
- **Economic trigger** (`economicCompactTrigger`) is a smaller fixed absolute budget (derived from `ContextSoftLimitTokens`) used to tighten maintenance on low budgets [internal/runtime/agent/compact.go:106-119]()

These bounds are combined and the lower one wins inside `compactTrigger()` [internal/runtime/agent/compact.go:130-139]().

### Hard Input Ceiling

A physical hard input ceiling (`hardInputCeiling`) is enforced as the maximum input size accepted from the provider, computed as the effective window minus protocol reserves [internal/runtime/agent/compact.go:141-148]().

---

**Diagram: Compaction Trigger & Threshold Lifecycle**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User sends turn or message"]
        Notice["Trigger soft maintenance notice"]
        Warning["Trigger overflow recovery warning"]
    end

    subgraph "Code Entity Space (internal/runtime/agent)"
        AgentRun["Agent.Run()"]
        PrepareCtx["ContextManager.Prepare()"]
        TriggerComp["contextWindow.compactTrigger()"]
        CeilingCheck["contextWindow.hardInputCeiling()"]
        FoldCtx["contextWindow.foldContext()"]
    end

    UserMsg --> AgentRun
    AgentRun --> PrepareCtx
    PrepareCtx --> TriggerComp
    TriggerComp -->|tokens < compact_ratio| NoOp["No compaction"]
    TriggerComp -->|tokens >= compact_ratio| FoldCtx
    PrepareCtx --> CeilingCheck
    CeilingCheck -->|tokens >= hard ceiling| ForcedFold["Forced fold (overflow)"]
```

Sources: [internal/runtime/agent/compact.go:80-148](), [internal/runtime/agent/context_manager.go:76-156]()

---

## 2. Context Manager and Receipts

The `ContextManager` struct is the sole owner of provider-visible context maintenance and encapsulates the compaction decision, projection evolution, and visible view derivation for each sampling round [internal/runtime/agent/context_manager.go:42-156]().

### Immutable Underlying Messages and Projections

The agent's canonical session messages are immutable; the `ContextManager.Prepare` method builds a new compacted projection reflecting compaction state instead of mutating the base transcript.

### ContextProjection and Receipts

Compaction state is serialized as a projection sidecar attached to the session. It includes:
- Messages representing the folded or compacted prefix sequence visible to the provider [internal/runtime/agent/context_manager.go:98-110]()
- Idempotency hashes (`contextMaintenanceInputHash`) for retries and no-op detection [internal/runtime/agent/context_receipt.go:15-22]()

Each compaction transaction emits a `ContextMaintenanceReceipt` via `emitContextMaintenance` which logs the result status (`planned`, `applied`, `noop`, `blocked`, `failed`), action performed, trigger source, tokens saved, and timestamps [internal/runtime/agent/context_receipt.go:98-110]().

### Receipt Failure & Retry Logic

The receipt records failure codes (`CompactionNoopReason`) which classify summaries that were rejected by the provider or failed, limiting infinite retry loops:
- Transient failures (`transientSummaryFailure`) like timeout, truncation, or ceiling hits allow retries on input growth [internal/runtime/agent/context_receipt.go:27-33]()
- Growth steps (`retryGrowthStep`) determine how much the input must grow past a transient failure before another summary request is executed [internal/runtime/agent/context_receipt.go:45-51]()

---

**Diagram: Context Maintenance Lifecycle and Receipt Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        CanonicalMsg["Immutable Session Messages"]
        CompactionTrigger["Trigger compaction over threshold"]
    end

    subgraph "Code Entity Space (internal/runtime/agent)"
        ContextMgr["ContextManager.Prepare()"]
        PrepareCtx["ContextManager.prepareOnce()"]
        FoldSummary["ContextManager.foldContext()"]
        Projection["ContextProjection state"]
        ReceiptEmit["contextWindow.emitContextMaintenance()"]
    end

    CanonicalMsg --> CompactionTrigger
    CompactionTrigger --> ContextMgr
    ContextMgr --> PrepareCtx
    PrepareCtx --> FoldSummary
    FoldSummary --> Projection
    Projection --> ReceiptEmit
```

Sources: [internal/runtime/agent/context_manager.go:74-156](), [internal/runtime/agent/context_receipt.go:10-110](), [internal/runtime/agent/compact.go:80-150]()

---

## 3. Compaction Planning, Projection, and Commit

### Fold Economics and Region Selection

Compaction proceeds when a foldable prefix region contains enough tokens to justify the API call and latency of summarization [internal/runtime/agent/compact.go:135-140]().

### Structured Summarization Instruction

Compaction employs a structured system prompt (`summarySystemPrompt`) used for the summarization model, which instructs it to produce a digest under fixed headings:
- Standing facts & constraints
- Goal
- Decisions & rationale
- Files & code
- Commands & outcomes
- Errors & fixes
- Pending & next step

This strict instruction helps make summaries semantically meaningful and usable for resumption [internal/runtime/agent/compact.go:57-84]().

### Summary Tagging and Fold Commit

The produced summary output is wrapped with explicit XML-like tags `SummaryTagOpen` (`<compaction-summary>`) and `SummaryTagClose` (`</compaction-summary>`) so the model can distinguish folded content from live user input [internal/runtime/agent/compact.go:52-55]().

---

**Diagram: Conversation History Transformation Through Compaction**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserTurns["User message turns & tool outputs"]
        RecentTail["Uncompressed recent user tail"]
    end

    subgraph "Code Entity Space (internal/runtime/agent)"
        Canonical["Session Messages (immutable)"]
        PlanFold["compactTrigger() & economicCompactTrigger()"]
        Summarizer["ContextManager.summarizeOnce()"]
        Projection["PreparedContext with summary & tail"]
        Receipts["ContextMaintenanceReceipt emitted"]
    end

    UserTurns --> Canonical
    Canonical --> PlanFold
    PlanFold -->|enough tokens| Summarizer
    Summarizer --> Projection
    Projection --> Receipts
    RecentTail --> Projection
```

Sources: [internal/runtime/agent/compact.go:50-95](), [internal/runtime/agent/context_manager.go:140-155]()

---

## 4. Provider Context Limits & Output Budgets

Providers enforce strict limits on input context size and output generation tokens. 

### Output Budget State & Calibration
The agent calibrates request character counts to token counts (`fallbackTokPerChar`, `summaryOutputMaxTokens`) to avoid hitting provider truncation limits during summarization [internal/runtime/agent/compact.go:30-36]().

### Summarizer Effort Override
Summarization calls explicitly override model reasoning effort using `summaryEffort` ("low") to ensure reasoning shares the output cap efficiently without exhausting token limits [internal/runtime/agent/compact.go:32]().

---

**Diagram: Provider Context Window & Output Budget Interaction**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ProviderAPI["Provider API input/output limits"]
        ProviderTelemetry["Telemetry on tokens used"]
        ContextOverflow["Provider context overflow error"]
    end

    subgraph "Code Entity Space (internal/runtime/agent)"
        OutputBudget["outputBudgetState configuration"]
        CompactionRecovery["ContextManager.prepareOnce()"]
        TriggerCalc["compactTrigger() computed from window"]
    end

    ProviderAPI --> OutputBudget
    ProviderTelemetry --> OutputBudget
    ProviderAPI --> ContextOverflow
    OutputBudget --> CompactionRecovery
    CompactionRecovery --> TriggerCalc
```

Sources: [internal/runtime/agent/compact.go:30-42](), [internal/runtime/agent/context_manager.go:86-137]()

---

## 5. Summary Retry and Failure Codes

Summarization calls can fail due to rate limits, timeouts, truncation, or response format errors.

### Failure Classification & Failure Codes

Failures return typed errors classified into succinct string codes (`CompactionNoopReason`) presented to frontends:
- `summary_failed`: Request to generate summary failed outright [internal/runtime/agent/context_receipt.go:27-33]()
- `summary_timeout`: Summarizer stalled with no output [internal/runtime/agent/context_receipt.go:27-33]()
- `summary_truncated`: Summary output was cut off due to max tokens (`errSummaryOutputTruncated`) [internal/runtime/agent/compact_summary_retry.go:15-27]()

### Retrying and Blocking Logic

- Transient summary failures (`transientSummaryFailure`) allow retries on new input growth (`retryGrowthStep`) [internal/runtime/agent/context_receipt.go:27-51]().
- `summarizeOnce` handles fallback paths, output-cap retries (`summaryRetryOutputMaxTokens`), and connection reset backoffs (`summaryResetBackoff`) [internal/runtime/agent/compact_summary_retry.go:29-88]().

---

## 6. Compaction Notices Surfaced to Frontends

The compaction subsystem emits rich events and notices through the engine’s event sink (`event.ContextMaintenanceEvent`) [internal/runtime/agent/context_receipt.go:98-109]().

- Emitted compaction events include status (`planned`, `applied`, `noop`, `blocked`, `failed`), action type, trigger origin, tokens saved, projection version, and failure or no-op codes [internal/runtime/agent/context_receipt.go:102-108]().
- Frontends render these states via UI components (`Context.tsx`, `Compaction.tsx`) allowing users to inspect window usage breakdown, triggers, and manual compaction overrides [desktop/frontend-next/src/ui/panels/Context.tsx:67-76](), [desktop/frontend-next/src/ui/Compaction.tsx:12-18]().

---

# Summary

The Context Compaction subsystem in Reasonix manages retention and summarization of agent conversation history within fixed LLM context windows. It combines precise token budgeting based on provider telemetry, automatic triggers for compaction, structured summarization prompts (`summarySystemPrompt`), and robust failure classification and retry logic (`summarizeOnce`, `transientSummaryFailure`), surfacing status updates directly to frontends via structured event streams and receipts.

---

# Abbreviated Key Code Entities

```mermaid
graph TD
    Agent["Agent"]
    ContextWindow["contextWindow"]
    ContextMgr["ContextManager"]
    PreparedContext["PreparedContext"]
    Receipt["ContextMaintenanceReceipt"]
    Summarizer["summarizeOnce()"]
    FoldContext["foldContext()"]

    Agent --> ContextWindow
    ContextWindow --> ContextMgr
    ContextMgr --> PreparedContext
    ContextMgr --> Receipt
    ContextMgr --> Summarizer
    ContextMgr --> FoldContext
```

Sources:  
[internal/runtime/agent/compact.go:1-148](),  
[internal/runtime/agent/context_manager.go:1-161](),  
[internal/runtime/agent/context_receipt.go:1-166](),  
[internal/runtime/agent/compact_summary_retry.go:1-109](),  
[desktop/frontend-next/src/ui/panels/Context.tsx:1-145](),  
[desktop/frontend-next/src/ui/Compaction.tsx:1-132]()

---

# Page: Controller & Session Driver

# Controller & Session Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/e2e/fixtures/trace_readings.json](desktop/frontend-next/src/e2e/fixtures/trace_readings.json)
- [desktop/frontend-next/src/i18n/queue_why.ts](desktop/frontend-next/src/i18n/queue_why.ts)
- [internal/assembly/boot/agent_preset.go](internal/assembly/boot/agent_preset.go)
- [internal/assembly/boot/build.go](internal/assembly/boot/build.go)
- [internal/assembly/boot/effect_host_turn_start_test.go](internal/assembly/boot/effect_host_turn_start_test.go)
- [internal/assembly/boot/effect_peer_pause_test.go](internal/assembly/boot/effect_peer_pause_test.go)
- [internal/assembly/boot/effect_peer_tools_test.go](internal/assembly/boot/effect_peer_tools_test.go)
- [internal/assembly/boot/effect_session_scratch_test.go](internal/assembly/boot/effect_session_scratch_test.go)
- [internal/assembly/boot/options.go](internal/assembly/boot/options.go)
- [internal/assembly/boot/peer_tools.go](internal/assembly/boot/peer_tools.go)
- [internal/assembly/boot/peers_options.go](internal/assembly/boot/peers_options.go)
- [internal/assembly/boot/projection_model_switch_test.go](internal/assembly/boot/projection_model_switch_test.go)
- [internal/assembly/boot/reload.go](internal/assembly/boot/reload.go)
- [internal/contract/config/peers_config.go](internal/contract/config/peers_config.go)
- [internal/contract/config/peers_config_test.go](internal/contract/config/peers_config_test.go)
- [internal/contract/config/peers_scope.go](internal/contract/config/peers_scope.go)
- [internal/contract/config/render_delegation.go](internal/contract/config/render_delegation.go)
- [internal/contract/tool/peer.go](internal/contract/tool/peer.go)
- [internal/frontend/serve/dispatch.go](internal/frontend/serve/dispatch.go)
- [internal/frontend/serve/dispatch_test.go](internal/frontend/serve/dispatch_test.go)
- [internal/frontend/serve/inbox.go](internal/frontend/serve/inbox.go)
- [internal/frontend/serve/inbox_refusal_test.go](internal/frontend/serve/inbox_refusal_test.go)
- [internal/runtime/agent/unversioned_prose_test.go](internal/runtime/agent/unversioned_prose_test.go)
- [internal/safety/permission/subject.go](internal/safety/permission/subject.go)
- [internal/safety/permission/subject_message_test.go](internal/safety/permission/subject_message_test.go)
- [internal/session/control/approval.go](internal/session/control/approval.go)
- [internal/session/control/approval_bridge.go](internal/session/control/approval_bridge.go)
- [internal/session/control/approval_orchestration.go](internal/session/control/approval_orchestration.go)
- [internal/session/control/approval_required_human_test.go](internal/session/control/approval_required_human_test.go)
- [internal/session/control/ask_notification.go](internal/session/control/ask_notification.go)
- [internal/session/control/controller.go](internal/session/control/controller.go)
- [internal/session/control/controller_deps.go](internal/session/control/controller_deps.go)
- [internal/session/control/egress_remember.go](internal/session/control/egress_remember.go)
- [internal/session/control/egress_remember_test.go](internal/session/control/egress_remember_test.go)
- [internal/session/control/inbox.go](internal/session/control/inbox.go)
- [internal/session/control/inbox_cancel.go](internal/session/control/inbox_cancel.go)
- [internal/session/control/inbox_dispatch.go](internal/session/control/inbox_dispatch.go)
- [internal/session/control/inbox_dispatch_read_failure_control_test.go](internal/session/control/inbox_dispatch_read_failure_control_test.go)
- [internal/session/control/inbox_dispatch_test.go](internal/session/control/inbox_dispatch_test.go)
- [internal/session/control/inbox_orphan_recovery_test.go](internal/session/control/inbox_orphan_recovery_test.go)
- [internal/session/control/inbox_pause_code_test.go](internal/session/control/inbox_pause_code_test.go)
- [internal/session/control/inbox_read_failure_dispatch_audit_test.go](internal/session/control/inbox_read_failure_dispatch_audit_test.go)
- [internal/session/control/inbox_run.go](internal/session/control/inbox_run.go)
- [internal/session/control/inbox_sink.go](internal/session/control/inbox_sink.go)
- [internal/session/control/inbox_steer.go](internal/session/control/inbox_steer.go)
- [internal/session/control/peer_dispatch.go](internal/session/control/peer_dispatch.go)
- [internal/session/control/peer_dispatch_test.go](internal/session/control/peer_dispatch_test.go)
- [internal/session/control/peer_mail_tool.go](internal/session/control/peer_mail_tool.go)
- [internal/session/control/peer_mail_tool_test.go](internal/session/control/peer_mail_tool_test.go)
- [internal/session/control/peer_reply.go](internal/session/control/peer_reply.go)
- [internal/session/control/peer_reply_test.go](internal/session/control/peer_reply_test.go)
- [internal/session/control/projection_debt.go](internal/session/control/projection_debt.go)
- [internal/session/control/readiness_continuation.go](internal/session/control/readiness_continuation.go)
- [internal/session/control/readiness_continuation_test.go](internal/session/control/readiness_continuation_test.go)
- [internal/session/control/rewind_e2e_test.go](internal/session/control/rewind_e2e_test.go)
- [internal/session/control/scratch_anchor.go](internal/session/control/scratch_anchor.go)
- [internal/session/control/scratch_anchor_test.go](internal/session/control/scratch_anchor_test.go)
- [internal/session/control/session_lifecycle.go](internal/session/control/session_lifecycle.go)
- [internal/session/control/skill_catalog_test.go](internal/session/control/skill_catalog_test.go)
- [internal/session/control/stream_failure_recovery_test.go](internal/session/control/stream_failure_recovery_test.go)
- [internal/session/control/turn_cancel.go](internal/session/control/turn_cancel.go)
- [internal/session/control/turn_projection.go](internal/session/control/turn_projection.go)
- [internal/session/control/turn_projection_test.go](internal/session/control/turn_projection_test.go)
- [internal/state/sessioninbox/block_code.go](internal/state/sessioninbox/block_code.go)
- [internal/state/sessioninbox/disk.go](internal/state/sessioninbox/disk.go)
- [internal/state/sessioninbox/foreign_run_isolation_test.go](internal/state/sessioninbox/foreign_run_isolation_test.go)
- [internal/state/sessioninbox/inbox_unreadable_blobs_test.go](internal/state/sessioninbox/inbox_unreadable_blobs_test.go)
- [internal/state/sessioninbox/manifest.go](internal/state/sessioninbox/manifest.go)
- [internal/state/sessioninbox/nextqueued_failure_audit_test.go](internal/state/sessioninbox/nextqueued_failure_audit_test.go)
- [internal/state/sessioninbox/nextqueued_read_failure_control_test.go](internal/state/sessioninbox/nextqueued_read_failure_control_test.go)
- [internal/state/sessioninbox/ops.go](internal/state/sessioninbox/ops.go)
- [internal/state/sessioninbox/retry_may_repeat_test.go](internal/state/sessioninbox/retry_may_repeat_test.go)
- [internal/state/sessioninbox/store.go](internal/state/sessioninbox/store.go)
- [internal/state/sessioninbox/store_test.go](internal/state/sessioninbox/store_test.go)
- [internal/state/sessioninbox/types.go](internal/state/sessioninbox/types.go)
- [internal/state/sessionstore/preview.go](internal/state/sessionstore/preview.go)
- [internal/tools/builtin/peers_dispatch.go](internal/tools/builtin/peers_dispatch.go)
- [internal/tools/builtin/peers_dispatch_test.go](internal/tools/builtin/peers_dispatch_test.go)

</details>



The `Controller` is the central, transport-agnostic orchestration layer of Reasonix. It manages the lifecycle of a single chat session, driving the underlying `agent.Agent` run loop while providing a stable API for various frontends (CLI, TUI, Desktop, and HTTP/SSE). By centralizing logic for turn management, input parsing, goal tracking, approval gating, and state persistence, the `Controller` ensures consistent behavior regardless of the interface interacting with the engine.

---

## Purpose and Scope

As a leaf page in the core engine sub-system, this document details the implementation, data flows, and APIs of the `Controller` and its session-driving machinery (`internal/session/control`). It covers the command interface (`Send`, `Submit`, `Run`, `Approve`, `Cancel`), the inbox and steering queue (`inbox.go`), approval orchestration, cancel ordering, admission guards, write authority, turn projections, and slash/peer dispatch.

Sources: [internal/session/control/controller.go:1-11]()

---

## Controller Command API: Port, Turn Submit & Turn Entry

The `Controller` exposes a uniform command interface used across all frontends to drive session progression and mutate execution states. Input flows through standardized entrypoints that normalize prompt elements before invoking the core agent loop.

*   `Submit(text)` / `Send(...)`: Ingests user input, normalizes prompt components, resolves references, and initiates a foreground execution turn via `turnOrchestrator` [internal/session/control/controller_deps.go:34-36]().
*   `Run(ctx, input)`: Direct execution port for programmatic frontends or non-interactive runners.
*   `Approve(...)` / `ResolvePlanDecision(...)`: Handles gating responses from users or policies, unblocking paused tool dispatches or plan mode gates.
*   `Cancel()`: Terminates active runs.

### Natural Language to Code Entity Space: Command Ingestion

```mermaid
graph TD
    User["Natural Language Prompt"] --> Submit["Controller.Submit(input)"]
    subgraph "internal/session/control"
        Submit --> SubmitHTTPFormat["Controller.SubmitHTTPFormat(input, format)"]
        SubmitHTTPFormat --> SubmitHTTPFrom["Controller.SubmitHTTPFrom(input, format, via)"]
        SubmitHTTPFrom --> RunGuarded["Controller.runGuarded(func)"]
        RunGuarded --> RunTurnLoop["Controller.runTurnLoop(ctx, orchestratedTurn)"]
    end
    subgraph "internal/runtime/agent"
        RunTurnLoop --> AgentRunner["agent.Runner.Run(ctx, input)"]
    end

    style User fill:none,stroke:#333,stroke-width:2px
    style Submit fill:none,stroke:#333,stroke-width:2px
    style SubmitHTTPFormat fill:none,stroke:#333,stroke-width:2px
    style SubmitHTTPFrom fill:none,stroke:#333,stroke-width:2px
    style RunGuarded fill:none,stroke:#333,stroke-width:2px
    style RunTurnLoop fill:none,stroke:#333,stroke-width:2px
    style AgentRunner fill:none,stroke:#333,stroke-width:2px
```

Sources: [internal/session/control/controller.go:1-12](), [internal/session/control/controller_deps.go:34-36]()

---

## Inbox, Steering & Admission Guard

The session inbox (`internal/state/sessioninbox`) manages queued prompts, follow-ups, and mid-turn steering items. The `Controller` coordinates these through an admission guard (`admissionMu`) that tracks whether the engine is busy, rotating, closed, or at capacity [internal/session/control/inbox.go:76-81]().

*   **TurnAdmission Classifications**: Admissions return statuses such as `AdmissionStarted`, `AdmissionSteerAccepted`, `AdmissionQueuedFollowup`, `AdmissionRejectedBusy`, `AdmissionRejectedRotating`, `AdmissionRejectedClosed`, and `AdmissionRejectedCapacity` [internal/session/control/inbox.go:20-32]().
*   **Steering**: While an agent turn is executing, incoming items tagged with `IntentSteer` are evaluated against active execution state to alter agent trajectory on the fly without spawning separate foreground sessions.

Sources: [internal/session/control/inbox.go:20-81](), [internal/state/sessioninbox/types.go:23-28]()

---

## Approval Orchestration

The `Controller` delegates approval bookkeeping to `approvalManager`, which manages prompt states, session-wide grants, and active timeout rules off the controller's main lock (`c.mu`) [internal/session/control/approval.go:27-71]().

*   **Interactive Gates**: Frontends enable interactive approvals via `EnableInteractiveApproval()`, which swaps the executor's permission gate to emit `ApprovalRequest` events and wires the `Controller` as an `Asker` [internal/session/control/approval_orchestration.go:148-166]().
*   **Decision Receipts**: User approvals or denials generate structured `provider.DecisionReceipt` records that are added to the session ledger and emitted as notice events [internal/session/control/approval_orchestration.go:117-146]().

Sources: [internal/session/control/approval.go:27-71](), [internal/session/control/approval_orchestration.go:117-192]()

---

## Cancel Ordering & Concurrency

Concurrency control prevents race conditions between overlapping turns, workspace swaps, and background job closures.

*   **Turn Serialization**: `ErrTurnRunning` is returned if a caller attempts to start a foreground turn while one is actively executing [internal/session/control/controller.go:61-64]().
*   **Session Boundary Checks**: Background jobs managed by `jobs.Manager` are strictly bound to their parent session ID, preventing cross-session cancellation commands.
*   **Drain States**: Rebuild operations trigger `ErrRuntimeDraining` to gracefully flush out-of-date runtime generations [internal/session/control/controller.go:66-68]().

### Data Flow: Cancellation and Job Boundaries

```mermaid
graph LR
    subgraph "Controller Instance"
        CmdCancel["Controller.Cancel()"]
        JobManager["jobs.Manager"]
    end
    subgraph "Active Execution"
        RunLoop["agent.Runner.Run()"]
        BackgroundJob["Background Job Context"]
    end
    
    CmdCancel -- "Cancels Context" --> RunLoop
    JobManager -- "Scoped Session Check" --> BackgroundJob

    style CmdCancel fill:none,stroke:#333,stroke-width:2px
    style JobManager fill:none,stroke:#333,stroke-width:2px
    style RunLoop fill:none,stroke:#333,stroke-width:2px
    style BackgroundJob fill:none,stroke:#333,stroke-width:2px
```

Sources: [internal/session/control/controller.go:61-68](), [internal/session/control/controller_deps.go:113]()

---

## Write Authority & Workspace Lease

Write authority is governed by workspace leases and permission policies. The `workspacelease.Owner` tracks writer contention across concurrent tasks and tool executions [internal/session/control/controller_deps.go:116-118]().

*   **Confinement**: Tools attempting file system mutations are validated against workspace confinement rules and project trust grants.
*   **Audit**: Write operations are verified against active obligations and receipts stored in the state ledger.

Sources: [internal/session/control/controller_deps.go:116-118]()

---

## Turn Projection

Turn projection renders what the language model sees for a given turn. `projectTurn` assembles owed blocks in exact structural order prior to the user's text and trailing recall data [internal/session/control/turn_projection.go:27-42]().

### Transient Block Injection & Stripping
Injected runtime context (such as dates, scratchpads, skill catalogs, and project instructions) is wrapped in designated XML tags defined in `TransientUserBlockTags` [internal/state/sessionstore/preview.go:19-41](). These blocks are stripped by preview, title derivation, and UI transcript renderers using `StripTransientUserBlocks` to prevent internal runtime markup from leaking into user-facing views [internal/state/sessionstore/preview.go:121-127]().

Sources: [internal/session/control/turn_projection.go:27-88](), [internal/state/sessionstore/preview.go:19-41](), [internal/state/sessionstore/preview.go:121-127]()

---

## Slash & Peer Dispatch

The `Controller` handles cross-project dispatch tools and slash command routing via specialized dispatch subsystems [internal/session/control/controller_deps.go:138]().

*   **Peer Dispatch**: `DispatchToProject` coordinates inter-project tasks by verifying trusted workspace relationships and opening isolated panes through the serve hub [internal/frontend/serve/dispatch_test.go:102-136]().
*   **Security Restrictions**: Dispatched sessions are explicitly marked as `OpenedByDispatch()` to prevent nested recursive dispatches (`ErrDispatchNested`) and untrusted cross-project execution (`ErrDispatchUntrusted`) [internal/frontend/serve/dispatch_test.go:138-185]().

Sources: [internal/session/control/controller_deps.go:138](), [internal/frontend/serve/dispatch_test.go:102-185]()

---

## Turn Events Ledger & Error Messaging

Every action within the `Controller`—including reasoning chunks, tool dispatches, approval requests, and completion notices—is emitted as typed structures into an `event.Sink` [internal/session/control/controller.go:1-5]().

*   **Event Pipeline**: Frontends consume the unified event stream, eliminating duplicate transport-level orchestration logic [internal/session/control/controller.go:7-11]().
*   **Error Messaging**: Specialized sentinels handle edge cases such as missing session paths (`errNoSessionPath`), turn re-entrance conflicts (`ErrTurnRunning`), and runtime draining (`ErrRuntimeDraining`) [internal/session/control/controller.go:61-82]().

Sources: [internal/session/control/controller.go:1-11](), [internal/session/control/controller.go:61-82]()

---

# Page: Provider Interface & LLM Backends

# Provider Interface & Inf-Scale LLM Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/reasonix-studio-host/diskwatch.go](cmd/reasonix-studio-host/diskwatch.go)
- [cmd/reasonix-studio-host/diskwatch_test.go](cmd/reasonix-studio-host/diskwatch_test.go)
- [docs/ANTHROPIC_INTERRUPTED_USAGE.md](docs/ANTHROPIC_INTERRUPTED_USAGE.md)
- [internal/assembly/boot/continuation_effect_test.go](internal/assembly/boot/continuation_effect_test.go)
- [internal/assembly/boot/effect_anthropic_partial_usage_test.go](internal/assembly/boot/effect_anthropic_partial_usage_test.go)
- [internal/assembly/boot/effect_budget_completeness_test.go](internal/assembly/boot/effect_budget_completeness_test.go)
- [internal/assembly/boot/provider_config.go](internal/assembly/boot/provider_config.go)
- [internal/assembly/boot/provider_config_test.go](internal/assembly/boot/provider_config_test.go)
- [internal/contract/config/model_alias.go](internal/contract/config/model_alias.go)
- [internal/contract/config/model_alias_test.go](internal/contract/config/model_alias_test.go)
- [internal/contract/config/provider_entry.go](internal/contract/config/provider_entry.go)
- [internal/contract/config/provider_model_rename.go](internal/contract/config/provider_model_rename.go)
- [internal/contract/config/provider_presets_gemini_test.go](internal/contract/config/provider_presets_gemini_test.go)
- [internal/contract/config/render_providers.go](internal/contract/config/render_providers.go)
- [internal/contract/config/video.go](internal/contract/config/video.go)
- [internal/contract/config/video_test.go](internal/contract/config/video_test.go)
- [internal/contract/event/run_budget.go](internal/contract/event/run_budget.go)
- [internal/contract/provider/continuation.go](internal/contract/provider/continuation.go)
- [internal/contract/provider/projection.go](internal/contract/provider/projection.go)
- [internal/contract/provider/projection_video_test.go](internal/contract/provider/projection_video_test.go)
- [internal/contract/provider/provider.go](internal/contract/provider/provider.go)
- [internal/contract/provider/request_usage_completeness_test.go](internal/contract/provider/request_usage_completeness_test.go)
- [internal/contract/provider/retry.go](internal/contract/provider/retry.go)
- [internal/contract/provider/retry_test.go](internal/contract/provider/retry_test.go)
- [internal/contract/provider/schema_error.go](internal/contract/provider/schema_error.go)
- [internal/contract/provider/stream_failure.go](internal/contract/provider/stream_failure.go)
- [internal/contract/provider/stream_failure_test.go](internal/contract/provider/stream_failure_test.go)
- [internal/contract/provider/stream_interrupt_test.go](internal/contract/provider/stream_interrupt_test.go)
- [internal/contract/provider/streaminterrupt.go](internal/contract/provider/streaminterrupt.go)
- [internal/contract/provider/usage.go](internal/contract/provider/usage.go)
- [internal/contract/provider/video.go](internal/contract/provider/video.go)
- [internal/contract/provider/video_address.go](internal/contract/provider/video_address.go)
- [internal/contract/provider/video_address_test.go](internal/contract/provider/video_address_test.go)
- [internal/contract/provider/video_codes.go](internal/contract/provider/video_codes.go)
- [internal/contract/tool/video_test.go](internal/contract/tool/video_test.go)
- [internal/model/anthropic/anthropic.go](internal/model/anthropic/anthropic.go)
- [internal/model/anthropic/idle_timeout_test.go](internal/model/anthropic/idle_timeout_test.go)
- [internal/model/anthropic/idle_window_test.go](internal/model/anthropic/idle_window_test.go)
- [internal/model/anthropic/interrupted_usage_test.go](internal/model/anthropic/interrupted_usage_test.go)
- [internal/model/anthropic/stream_usage.go](internal/model/anthropic/stream_usage.go)
- [internal/model/anthropic/video_test.go](internal/model/anthropic/video_test.go)
- [internal/model/gemini/gemini.go](internal/model/gemini/gemini.go)
- [internal/model/gemini/video.go](internal/model/gemini/video.go)
- [internal/model/gemini/video_test.go](internal/model/gemini/video_test.go)
- [internal/model/openai/downgrade.go](internal/model/openai/downgrade.go)
- [internal/model/openai/downgrade_shared_test.go](internal/model/openai/downgrade_shared_test.go)
- [internal/model/openai/idle_timeout_test.go](internal/model/openai/idle_timeout_test.go)
- [internal/model/openai/idle_window_test.go](internal/model/openai/idle_window_test.go)
- [internal/model/openai/openai.go](internal/model/openai/openai.go)
- [internal/model/openai/video.go](internal/model/openai/video.go)
- [internal/model/openai/video_test.go](internal/model/openai/video_test.go)
- [internal/model/responses/continuation.go](internal/model/responses/continuation.go)
- [internal/model/responses/continuation_test.go](internal/model/responses/continuation_test.go)
- [internal/model/responses/idle_window_test.go](internal/model/responses/idle_window_test.go)
- [internal/model/responses/input_image_detail_test.go](internal/model/responses/input_image_detail_test.go)
- [internal/model/responses/input_schema_test.go](internal/model/responses/input_schema_test.go)
- [internal/model/responses/relay_noargs_test.go](internal/model/responses/relay_noargs_test.go)
- [internal/model/responses/request_shape.go](internal/model/responses/request_shape.go)
- [internal/model/responses/request_shape_test.go](internal/model/responses/request_shape_test.go)
- [internal/model/responses/responses.go](internal/model/responses/responses.go)
- [internal/model/responses/stall_test.go](internal/model/responses/stall_test.go)
- [internal/model/responses/stream.go](internal/model/responses/stream.go)
- [internal/model/responses/terminal_calls.go](internal/model/responses/terminal_calls.go)
- [internal/model/responses/terminal_calls_test.go](internal/model/responses/terminal_calls_test.go)
- [internal/model/responses/vendor.go](internal/model/responses/vendor.go)
- [internal/model/responses/wire_gap_test.go](internal/model/responses/wire_gap_test.go)
- [internal/runtime/agent/interrupted_recovery.go](internal/runtime/agent/interrupted_recovery.go)
- [internal/runtime/agent/interrupted_recovery_precedence_test.go](internal/runtime/agent/interrupted_recovery_precedence_test.go)
- [internal/runtime/agent/responses_relay_noargs_test.go](internal/runtime/agent/responses_relay_noargs_test.go)
- [internal/runtime/agent/responses_terminal_e2e_test.go](internal/runtime/agent/responses_terminal_e2e_test.go)
- [internal/runtime/agent/responses_terminal_helpers_test.go](internal/runtime/agent/responses_terminal_helpers_test.go)
- [internal/session/control/continuation_error_test.go](internal/session/control/continuation_error_test.go)
- [internal/state/sessionstore/stream_failure_test.go](internal/state/sessionstore/stream_failure_test.go)

</details>



## Purpose & Scope
This page comprehensively documents the provider abstraction layer in Reasonix's Go kernel. It explains how different large language model (LLM) backends are integrated via a unified `provider.Provider` interface, detailing the factory registration system, the implementations for OpenAI-compatible, Anthropic, and Responses API backends, and the complex orchestration around streaming, continuation, error handling, retries, tool argument passing, effort settings, and pricing catalog support.

Sources: [internal/contract/provider/provider.go:1-204](), [internal/contract/config/provider_entry.go:28-113]()

---

## Provider Interface & Factory Registry

The Reasonix kernel separates frontend logic from LLM backends using a standardized `provider.Provider` interface, enabling seamless invocation regardless of API differences or vendor nuances.

### Core Interface & Types
- **`provider.Provider`**: The key interface defining backend LLM clients, exposing methods like `Name() string` and `Stream(ctx context.Context, req Request) (<-chan Chunk, error)` for streaming responses [internal/contract/provider/provider.go:1-204]().
- **`provider.Message`**: Describes conversation messages flowing through providers, supporting fields like `Role` (`user`, `assistant`, `tool`), textual `Content`, `ReasoningContent` (for chain-of-thought/prompt reasoning), `ReasoningSignature` (signed thinking blocks for Anthropic), and tool-call metadata [internal/contract/provider/provider.go:41-120]().
- **`provider.Chunk`**: Represents a streamed delta with types such as `ChunkText`, `ChunkReasoning`, `ChunkToolCallStart`, `ChunkToolCallArgsDelta`, `ChunkUsage`, and `ChunkError` to demarcate various stages or contents of a streamed response [internal/contract/provider/provider.go:1-204]().

### Provider Factory Registry
Providers register under string kinds during init-time to a global factory registry via `provider.Register`. The core configuration subsystem resolves backend instances dynamically by `kind` without hardcoding names.

```go
func Register(kind string, factory FactoryFunc)
```

This factory pattern allows adding new providers by simply importing their packages and mapping configuration entries (`config.ProviderEntry`) through `boot.NewProviderWithProxy` [internal/assembly/boot/provider_config.go:43-88]().

Sources: [internal/contract/provider/provider.go:1-204](), [internal/contract/config/provider_entry.go:28-113](), [internal/assembly/boot/provider_config.go:43-88]()

---

## OpenAI-Compatible Backend

The `openai` package implements a versatile client for OpenAI-compatible `/chat/completions` APIs, powering official OpenAI, DeepSeek, MiMo, MiniMax-M3, LongCat, Ollama Cloud, and others.

### Vendor-Adaptive Request Projection
- Inspects the `BaseURL` and configuration in `openai.New` to select the appropriate reasoning protocol:
  - **DeepSeek**: Emits `thinking.type=enabled` plus numeric `reasoning_effort` indicating answer depth levels and supports multi-turn extended "thinking" blocks [internal/model/openai/openai.go:1-152]().
  - **MiniMax M3**: Uses binary `thinking.type` toggles (`adaptive` or `disabled`) replacing effort scales [internal/model/openai/openai.go:1-152]().
  - **Zhipu GLM and LongCat**: Accept `thinking.type` alone, typically `enabled` or `disabled`, without numeric effort [internal/model/openai/openai.go:1-152]().
  - **Ollama Cloud**: Uses a reasoning effort scale but omits other fields [internal/model/openai/openai.go:1-152]().
- Model vision capabilities are guarded by runtime checks that ensure only models officially supporting image inputs accept embedded images [internal/model/openai/openai.go:1-152]().

### Streaming & Idle Timeout
- Applies a generous default stream idle timeout (`provider.StreamIdleTimeout`) via `defaultStreamIdleTimeout` to detect half-open TCP connections that might stall indefinitely [internal/model/openai/openai.go:43-50]().
- Supports seamless retry on stream drops before producing content, integrating an exponential backoff and retry-notify callback system [internal/contract/provider/retry.go:17-179]().

### Reasoning Effort & Thinking Type
The client encodes the model's effort or thinking-type setting transparently per vendor (e.g., `high`, `low`, `disabled`) and may reject invalid effort values early during provider creation with `provider.ErrEffortRefused` [internal/model/openai/openai.go:120-145]().

Sources: [internal/model/openai/openai.go:1-152](), [internal/contract/provider/retry.go:17-179]()

---

## Anthropic Backend

The `anthropic` package implements Anthropic's `/v1/messages` API with a hand-written `net/http` client, extending Reasonix's provider abstraction.

### Thinking Block Signatures & Replay
- Requires signed thinking blocks (`ReasoningSignature`) to be replayed in follow-up requests if a tool call is issued after thinking, mandated by Anthropic for contextual consistency [internal/model/anthropic/anthropic.go:1-21]().
- Places heavier emphasis on prompt structuring to conform to Anthropic's strict alternating turn message order by coalescing messages as needed.

### Token Budgets & Vision Support
- Enforces mandatory `max_tokens` for response length, defaulting to `defaultMaxTokens` (16K tokens) or specialized budgets for reasoning-enabled turns [internal/model/anthropic/anthropic.go:47-126]().
- Supports breaking down embedded data URLs into Anthropic-compatible chunks and guards image embedding on model capability [internal/model/anthropic/anthropic.go:99-105]().

Sources: [internal/model/anthropic/anthropic.go:1-159]()

---

## Responses API Provider

The `responses` package implements the OpenAI-style "Responses API" wire protocol, used by DeepSeek and compatible endpoints [internal/model/responses/responses.go:1-4]().

### Mode & Vendor Detection
- Offers *stateful* and *stateless* modes of operation: DeepSeek uses stateless (full history every call); others may opt into stateful handling by `previous_response_id` [internal/model/responses/responses.go:1-4]().
- Detects vendor capabilities such as support for reasoning modes, image parts, and session caching via capabilities tables (`DetectVendor`) [internal/model/responses/responses.go:115-176]().
- Manages output token budgets dynamically based on vendor, model, and configured effort levels [internal/model/responses/responses.go:148-158]().

### Streaming & Aggregation
- Incrementally accumulates streamed response events through `responses.turn` and `streamedCall`, handling output text deltas, refusal content, tool call deltas, reasoning summaries, and usage metadata [internal/model/responses/stream.go:1-205]().
- Streams server events using SSE, ensuring that partial function call arguments (`response.function_call_arguments.delta`) and tool call lifecycle events (`response.output_item.added`, `response.output_item.done`) are tracked and propagated [internal/model/responses/stream.go:135-205]().

Sources: [internal/model/responses/responses.go:1-176](), [internal/model/responses/stream.go:1-205]()

---

## Streaming, Continuation & Terminal Calls

### Streaming Flow
Providers emit chunks representing parts of the final completion, reasoning, or tool calls. For the Streaming Responses API, chunks include carefully tracked function call deltas that accumulate arguments until marked complete.

- The terminal call protocol enforces call argument integrity:
  - Each function call is announced, arguments are streamed incrementally, then finalized with a done event [internal/model/responses/stream.go:135-205]().
  - Integrity tests (`TestResponsesTerminalToolIntegrity`) ensure that partial or malformed calls are rejected, and lost calls cause the agent run to fail early without side effects [internal/runtime/agent/responses_terminal_e2e_test.go:19-102]().

### Continuation & Retry Logic
- Providers implement continuation protocols allowing clients to retry or continue interrupted reasoning turns safely by replaying metadata like `previous_response_id` [internal/model/responses/responses.go:1-4]().
- Retries on HTTP or transport failures employ a capped exponential backoff with jitter via `provider.SendWithRetry` [internal/contract/provider/retry.go:17-179]().
- `StreamIdleTimeout` watchdogs detect silent stream stalls, triggering safe reconnection or error surfacing [internal/contract/provider/retry.go:74-87]().
- Errors are surfaced distinctly:
  - Fatal API errors halting execution.
  - Interrupted streaming errors that preserve partial output for user recovery and continuation.

Sources: [internal/runtime/agent/responses_terminal_e2e_test.go:19-102](), [internal/contract/provider/retry.go:17-179]()

---

## Tool Arguments, Effort & Pricing/Billing

### Tool Argument Passing
- Tool calls are transmitted as structured items within streams, including deltas for large argument payloads [internal/model/responses/stream.go:135-205]().
- Agent logic ensures tool call arguments finish properly before execution and result integration [internal/runtime/agent/responses_terminal_e2e_test.go:83-102]().
- The system sanitizes tool pairing between assistant calls and recorded results to maintain conversation consistency.

### Effort & Reasoning Modes Catalog
- Providers support an `effort` parameter configuring reasoning depth (`low`, `medium`, `high`, `max`) or disablement (`disabled`) [internal/contract/config/provider_entry.go:81-113]().
- The effort setting influences output budget and the protocol's special reasoning fields [internal/contract/config/provider_entry.go:65-68]().
- Configuration and provider builders support `SupportedEfforts` and `DefaultEffort` mapping rules [internal/contract/config/provider_entry.go:109-113]().

### Pricing and Billing
- Usage metadata attached as `Usage` chunks include prompt and completion token counts, cache writes, and retry counts.
- Request attempts are counted precisely via `provider.WithRequestAttemptCounter` and attached to usage data to correctly report billing-relevant retries [internal/contract/provider/retry.go:111-179]().
- The system attaches pricing catalogs (`provider.Pricing`, `config.ProviderEntry.Prices`) and wallet balance endpoints to track costs and usage limits.

Sources: [internal/contract/config/provider_entry.go:28-113](), [internal/contract/provider/retry.go:111-179]()

---

## Architecture Diagrams

### LLM Request Transformation & Dispatch Flow
This diagram bridges Natural Language Space concepts to concrete Code Entity Space functions and structures during request assembly and network dispatch.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentRunLoop"] --> B["provider.Request"]
    end

    subgraph "CodeEntitySpace"
        B --> C{"boot.NewProviderWithProxy"}
        C -- "openai" --> D["openai.New"]
        C -- "anthropic" --> E["anthropic.New"]
        C -- "responses" --> F["responses.New"]
        
        D --> G["provider.SendWithRetry"]
        E --> G
        F --> G
        
        G --> H["endpointclient.New"]
        H --> I["net.http.Client"]
    end

    subgraph "NetworkLayer"
        I --> J["LLMAPIEndpoint"]
    end
```

Sources: [internal/assembly/boot/provider_config.go:43-88](), [internal/contract/provider/retry.go:17-69]()

---

### Stream Retry, Idle Timeout & Error Handling Pipeline
This diagram illustrates the resilient processing of streamed responses, incorporating idle watchdogs, retry limitations, and error classification.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["StreamingTurn"] --> B["provider.Provider.Stream"]
    end

    subgraph "CodeEntitySpace"
        B --> C["openai.client.Stream"]
        C --> D["provider.SendWithRetry"]
        
        D --> E{"HTTPStatusCheck"}
        E -- "200 OK" --> F["bufio.Scanner with defaultStreamIdleTimeout"]
        E -- "401 / 403" --> G{"RetryAuth Allowed?"}
        E -- "429 / 5xx" --> H{"Attempt < MaxRetries?"}
        
        G -- "Yes" --> D
        G -- "No" --> I["Return provider.AuthError"]
        
        H -- "Yes" --> J["Exponential Backoff with Jitter"]
        J --> D
        H -- "No" --> K["Return provider.APIError"]
        
        F -- "Stream Idle Timeout" --> D
        F -- "Complete Stream" --> L["Emit provider.ChunkUsage"]
    end

    subgraph "UserPresentation"
        I --> M["Display Auth Notice"]
        K --> N["Display API Error Notice"]
        L --> O["Commit Assistant Transcript"]
    end
```

Sources: [internal/contract/provider/retry.go:17-179](), [internal/model/openai/openai.go:43-50]()

---

## Summary

The Provider Interface & LLM Backends page details the extensible architectural backbone enabling Reasonix to support diverse LLM endpoints with unified semantics. Robust streaming, retry, and error-resilience strategies combined with vendor-aware request shaping and tool-pairing ensure consistent and scalable agent behavior across OpenAI, Anthropic, and Responses API backends.

Sources: [internal/contract/provider/provider.go:1-204](), [internal/model/openai/openai.go:1-152](), [internal/model/anthropic/anthropic.go:1-159](), [internal/model/responses/responses.go:1-176]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/relay/README.md](desktop/frontend-next/relay/README.md)
- [desktop/frontend-next/relay/stack.mjs](desktop/frontend-next/relay/stack.mjs)
- [desktop/frontend-next/relay/storm.mjs](desktop/frontend-next/relay/storm.mjs)
- [desktop/frontend-next/src/i18n/notice_wording.test.ts](desktop/frontend-next/src/i18n/notice_wording.test.ts)
- [desktop/frontend-next/src/i18n/notice_wording.ts](desktop/frontend-next/src/i18n/notice_wording.ts)
- [desktop/frontend-next/src/i18n/notices.ts](desktop/frontend-next/src/i18n/notices.ts)
- [desktop/frontend-next/src/i18n/turns_dropped.ts](desktop/frontend-next/src/i18n/turns_dropped.ts)
- [desktop/frontend-next/src/state/paneread.test.ts](desktop/frontend-next/src/state/paneread.test.ts)
- [desktop/frontend-next/src/state/paneread.ts](desktop/frontend-next/src/state/paneread.ts)
- [desktop/frontend-next/src/ui/cards/NoticeCard.test.tsx](desktop/frontend-next/src/ui/cards/NoticeCard.test.tsx)
- [desktop/frontend-next/src/ui/cards/NoticeCard.tsx](desktop/frontend-next/src/ui/cards/NoticeCard.tsx)
- [desktop/frontend-next/src/ui/pane-list-read-failure.interaction.test.tsx](desktop/frontend-next/src/ui/pane-list-read-failure.interaction.test.tsx)
- [desktop/frontend-next/src/ui/pane-status-retry.interaction.test.tsx](desktop/frontend-next/src/ui/pane-status-retry.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-role-saved-while-running.interaction.test.tsx](desktop/frontend-next/src/ui/settings-role-saved-while-running.interaction.test.tsx)
- [desktop/frontend-next/src/ui/useStatusRefresh.ts](desktop/frontend-next/src/ui/useStatusRefresh.ts)
- [docs/GOAL_USAGE_SCOPE.md](docs/GOAL_USAGE_SCOPE.md)
- [docs/LOCAL_COST_QUOTE.md](docs/LOCAL_COST_QUOTE.md)
- [internal/assembly/boot/effect_goal_usage_scope_test.go](internal/assembly/boot/effect_goal_usage_scope_test.go)
- [internal/assembly/boot/effect_local_cost_quote_test.go](internal/assembly/boot/effect_local_cost_quote_test.go)
- [internal/base/i18n/i18n.go](internal/base/i18n/i18n.go)
- [internal/base/i18n/messages_en.go](internal/base/i18n/messages_en.go)
- [internal/base/i18n/messages_zh.go](internal/base/i18n/messages_zh.go)
- [internal/base/i18n/messages_zh_tw.go](internal/base/i18n/messages_zh_tw.go)
- [internal/contract/event/audit_forwarder.go](internal/contract/event/audit_forwarder.go)
- [internal/contract/event/coalesce.go](internal/contract/event/coalesce.go)
- [internal/contract/event/coalesce_test.go](internal/contract/event/coalesce_test.go)
- [internal/contract/event/costquote_sink.go](internal/contract/event/costquote_sink.go)
- [internal/contract/event/notice_codes.go](internal/contract/event/notice_codes.go)
- [internal/contract/event/notice_payload.go](internal/contract/event/notice_payload.go)
- [internal/contract/event/sink_capabilities.go](internal/contract/event/sink_capabilities.go)
- [internal/contract/event/sink_capabilities_test.go](internal/contract/event/sink_capabilities_test.go)
- [internal/contract/event/sync.go](internal/contract/event/sync.go)
- [internal/contract/event/usage_quote.go](internal/contract/event/usage_quote.go)
- [internal/contract/event/usage_quote_test.go](internal/contract/event/usage_quote_test.go)
- [internal/contract/event/usage_scope.go](internal/contract/event/usage_scope.go)
- [internal/contract/event/usage_scope_test.go](internal/contract/event/usage_scope_test.go)
- [internal/frontend/serve/broadcaster.go](internal/frontend/serve/broadcaster.go)
- [internal/frontend/serve/broadcaster_test.go](internal/frontend/serve/broadcaster_test.go)
- [internal/frontend/serve/eventstream.go](internal/frontend/serve/eventstream.go)
- [internal/frontend/serve/eventstream_test.go](internal/frontend/serve/eventstream_test.go)
- [internal/frontend/serve/hub_mux.go](internal/frontend/serve/hub_mux.go)
- [internal/frontend/serve/hub_mux_metrics_test.go](internal/frontend/serve/hub_mux_metrics_test.go)
- [internal/frontend/serve/hub_mux_soak_test.go](internal/frontend/serve/hub_mux_soak_test.go)
- [internal/frontend/serve/hub_mux_test.go](internal/frontend/serve/hub_mux_test.go)
- [internal/frontend/serve/model_refs_test.go](internal/frontend/serve/model_refs_test.go)
- [internal/frontend/serve/roles_test.go](internal/frontend/serve/roles_test.go)
- [internal/frontend/serve/serve_test.go](internal/frontend/serve/serve_test.go)
- [internal/frontend/tui/input.go](internal/frontend/tui/input.go)
- [internal/frontend/tui/program.go](internal/frontend/tui/program.go)
- [internal/frontend/tui/program_test.go](internal/frontend/tui/program_test.go)
- [internal/frontend/tui/render.go](internal/frontend/tui/render.go)
- [internal/frontend/tui/screen.go](internal/frontend/tui/screen.go)
- [internal/frontend/tui/screen_test.go](internal/frontend/tui/screen_test.go)
- [internal/frontend/tui/text_i18n_test.go](internal/frontend/tui/text_i18n_test.go)
- [internal/frontend/tui/view.go](internal/frontend/tui/view.go)
- [internal/runtime/agent/compact_user_turns.go](internal/runtime/agent/compact_user_turns.go)
- [internal/runtime/agent/compact_user_turns_test.go](internal/runtime/agent/compact_user_turns_test.go)
- [internal/runtime/agent/run_budget.go](internal/runtime/agent/run_budget.go)
- [internal/runtime/agent/run_budget_completeness_test.go](internal/runtime/agent/run_budget_completeness_test.go)
- [internal/runtime/agent/run_budget_test.go](internal/runtime/agent/run_budget_test.go)
- [internal/session/control/peer_unread_test.go](internal/session/control/peer_unread_test.go)

</details>



The Event System in Reasonix forms a typed, asynchronous streaming architecture that decouples the core agent execution logic from the variety of frontends (CLI, TUI, Desktop Electron, HTTP/SSE, and ACP). Rather than emitting plain text to terminals, the core execution engine emits structured events (`event.Event` instances) through well-defined sinks (`event.Sink` interface). This architecture enables rich, interactive UI components such as tool cards, live reasoning visualizations, and telemetry recorders.

---

## 1. Overview and Event Architecture

The `agent.Agent` is responsible for running conversation turns and orchestrating multi-model calls [internal/agent/agent.go:103-106](). As it executes, it produces typed events capturing the progress, reasoning, tool invocations, usage statistics, and notices. 

The `control.Controller` acts as the session driver, managing event streams, coordinating approvals, and acting as the central hub connecting the agent with frontends and ancillary systems [internal/session/control/control.go:1-10]().

### Event Propagation Pipeline

This diagram bridges the natural language and model spaces to code entities and on to frontend consumers, illustrating how events flow.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["agent.Agent.Run()"]
        P["provider.Provider.Stream()"]
    end

    subgraph "CodeEntitySpace"
        E["event.Event (internal/contract/event/event.go)"]
        S["event.Sink (internal/contract/event/event.go)"]
        W["eventwire.ToWire() (internal/contract/eventwire/wire.go)"]
    end

    subgraph "FrontendSpace"
        TS["TextSink (internal/agent)"]
        TUI["chatTUI (internal/frontend/tui)"]
        SSE["Broadcaster (internal/frontend/serve)"]
        ACP["ACP Dispatch (internal/frontend/acp)"]
        Desktop["Desktop Bridge (desktop/frontend-next)"]
    end

    P -->|provider.Chunk| A
    A -->|Emit event.Event| E
    E -->|Send to Sink| S
    S --> W
    S -.->|Raw event stream| TS
    S -.->|Raw event stream| TUI
    W -->|DTO in JSON| SSE
    W -->|DTO in JSON| ACP
    W -->|DTO in JSON| Desktop
```

This flow shows:
- The language model stream (`provider.Provider.Stream()`) supplies chunks to the Agent.
- The Agent (`agent.Agent`) emits typed `event.Event` instances.
- Events pass into a `Sink` interface, abstracting delivery.
- Events are converted to transport-neutral wire DTOs by `eventwire.ToWire()`.
- Frontends consume events directly (TUI) or as JSON DTOs (SSE, ACP, Desktop).
  
**Sources:** [internal/agent/agent.go:103-106](), [internal/contract/event/event.go:1-12](), [internal/contract/eventwire/wire.go:79-81](), [internal/session/control/control.go:1-10]()

---

## 2. The Event Hierarchy

The `event.Kind` enum defines the various event types emitted during a session's lifecycle, covering turn lifecycle, sampling attempts, tool dispatch, usage, and notices [internal/contract/event/event.go:21-131](). Events are rich structs carrying specific data payloads.

| Kind                | Key Payload Field(s)                       | Description                                                           |
|---------------------|--------------------------------------------|-----------------------------------------------------------------------|
| `TurnStarted`       | None                                       | Marks the start of a user turn; sinks reset rendering state          |
| `Reasoning`          | `Text`                                     | Partial deltas of reasoning streamed during tool/model execution      |
| `Text`               | `Text`                                     | Partial deltas of answer text streamed to the frontend               |
| `Message`            | `Text`, `Reasoning`                        | Full message completion including final reasoning and text           |
| `ToolDispatch`       | `Tool`                                     | Announcement of a tool call before execution with args & metadata    |
| `ToolProgress`       | `Tool`                                     | Partial output streamed from long-running tools                      |
| `ToolResult`         | `Tool`                                     | Final tool call output, error message, and truncation flag           |
| `Usage`              | `Usage`, `Pricing`                         | Token usage and cost info per turn                                    |
| `Notice`             | `Level`, `Text`, `Code`                    | Out-of-band warnings, compaction notices, blocks, or warnings        |
| `ApprovalRequest`    | `Approval`                                 | Blocks execution until user approval of a tool call                   |
| `AskRequest`         | `Ask`                                      | Blocks execution until user answers a multiple-choice prompt          |
| `Retrying`           | `RetryAttempt`, `Recovery`                 | Signals a retry attempt after transient error                         |
| `StreamAttempt`      | `StreamAttempt`                            | Marks sampling attempts lifecycle (start, commit, discard)           |

Each event type is represented by a Go struct within the `event` package, with well-documented fields to be consumed by sinks and frontends.

**Sources:** [internal/contract/event/event.go:21-131]()

---

## 3. Notice Codes and Localization

Notices carry machine-readable identifiers via `NoticeCode` constants defined in `internal/contract/event/notice_codes.go` [internal/contract/event/notice_codes.go:1-94](). Frontends utilize these stable codes to localize notices (e.g., in `desktop/frontend-next/src/i18n/notices.ts` and Go catalogs like `internal/base/i18n/messages_en.go`) [desktop/frontend-next/src/i18n/notices.ts:1-64](), [internal/base/i18n/messages_en.go:1-91](). Fallbacks use the embedded English text when a code is unknown, protecting localization pipelines against drifting string literals.

**Sources:** [internal/contract/event/notice_codes.go:1-94](), [desktop/frontend-next/src/i18n/notices.ts:1-64](), [internal/base/i18n/messages_en.go:1-91]()

---

## 4. Sink Interface, Sync Framing, and Coalescing

### Sink Interface

Any component interested in events implements the simple `Sink` interface which exposes a single method:

```go
type Sink interface {
    Emit(Event)
}
```
This abstraction allows plugging in multiple destinations for events, such as telemetry recorders, frontends, notification systems, and test harnesses [internal/contract/event/event.go:234-236]().

### Synchronization Framing

Because events may be emitted from concurrent goroutines (e.g., background jobs or sub-agents), sinks are wrapped with `syncSink` which serializes calls to `Emit()` to avoid interleaved or out-of-order events on output streams. This protects frontends from fragmented or jumbled events [internal/session/control/control.go:136-139]().

### Coalescing

High-frequency event kinds like `Text`, `Reasoning`, and `ToolProgress` often arrive as small incremental fragments. To reduce noise and performance overhead on frontends, coalescing merges these small deltas into batches over brief intervals. This is implemented in `internal/contract/event/coalesce.go` to optimize streaming over SSE or ACP transports and minimize UI thrashing.

### Event Sink Flow

```mermaid
graph LR
    subgraph "Event Producers"
        Agent["agent.Agent.Run()"]
        Jobs["jobs.Manager"]
    end

    subgraph "Sync & Coalesce"
        Sync["event.syncSink"]
        Coalesce["Coalescer"]
    end

    subgraph "Event Consumers"
        Sink["event.Sink implementations"]
    end

    Agent -->|Raw Event| Sync
    Jobs -->|Raw Event| Sync
    Sync -->|Serialized Emit| Coalesce
    Coalesce -->|Coalesced Event| Sink
```

This pipeline guarantees thread-safe serialization and rate-limited coalescing for downstream sinks.

**Sources:** [internal/contract/event/event.go:234-236](), [internal/session/control/control.go:136-139]()

---

## 5. Wire Translation and DTOs

To transmit events over HTTP, SSE, or JSON-RPC, Reasonix translates internal event structs into wire-format DTOs using `eventwire.ToWire(e event.Event)` [internal/contract/eventwire/wire.go:79-81](). These DTOs are JSON-compatible, with stable string identifiers and flattened field names suitable for frontend consumption.

Key characteristics:
- **Kind normalization:** Converts numeric internal enums into stable lowercase string kinds, e.g. `tool_dispatch`.
- **CamelCase and snake_case:** Fields differ in casing to match TypeScript conventions in the frontend.
- **Payload flattening:** Nested structs like `Tool`, `Approval`, `Ask`, `Compaction`, `Guardian` are converted into wire equivalents.
- **Optional fields:** Some fields omit if zero for concise messaging.

This translation layer supports all frontends:
- HTTP/SSE serve hub broadcasts wire events to browser clients.
- ACP sends JSON-RPC notifications with wire DTOs on stdin/stdout streams.
- Desktop app uses these DTOs via Wails bindings to update React state.

**Sources:** [internal/contract/eventwire/wire.go:1-194]()

---

## 6. Recorders, Telemetry, and Trajectory

Multiple passive recorders consume the event stream for audit, evaluation, and metrics collection:

- **Trajectory Recorder:** `internal/trajectory/recorder.go` appends the typed event stream to a JSONL file format for offline replay, debugging, and evaluation of inference steps and contracts [internal/trajectory/recorder.go:1-40]().
- **Telemetry and Stats:** Token counting, cost calculation, and event rate monitoring occur in telemetry sinks.
- **Desktop Metrics Aggregator:** The desktop (Electron) metrics collector gathers signals, buckets, and preferences snapshots from events and flushes them once per launch if enabled [desktop/metrics_app.go:1-45]().

```mermaid
graph TD
    EventStream["event.Event stream"]

    EventStream --> Trajectory["trajectory.Recorder (JSONL)"]
    EventStream --> Telemetry["telemetry.Sink"]
    EventStream --> Metrics["desktop.metricsAggregator"]
```

This shaped event stream architecture allows robust tooling and telemetry while keeping frontends responsive.

**Sources:** [internal/trajectory/recorder.go:1-40](), [desktop/metrics_app.go:1-45]()

---

## 7. Notify Sinks and Frontend Delivery

### Notify Sinks

The notification system listens for specific event kinds that require user attention or escalation, such as turn completions, approval requests, or errors. It pushes desktop OS notifications and sends IM bot messages on platforms like Feishu, WeChat, and DingTalk.

### Frontend Delivery

Frontends consume events through different mechanisms:

1. **CLI/TUI Frontend (`internal/frontend/tui`):** Receives raw event streams through `TextSink` implementations and integrates events into the Bubbletea TUI model as tea.Msgs for interactive terminal UI [internal/frontend/tui/program.go:18-212]().

2. **HTTP Serve Mode (`internal/frontend/serve`):** The serve hub broadcasts serialized JSON DTOs over Server-Sent Events (SSE), allowing browser and websocket clients to consume live event streams.

3. **ACP Protocol (`internal/frontend/acp`):** Uses JSON-RPC over NDJSON streams to notify JSON clients of event updates, including approvals and telemetry.

4. **Desktop Application (`desktop/frontend-next`):** The Electron desktop app receives wire-format events bridged via Wails binding into React state stores, feeding UI components in real-time.

Thus, the event system is a common backbone that cleanly separates stateful kernel operation from frontend rendering and user interaction.

**Sources:** [internal/frontend/tui/program.go:18-212]()

---

# Summary

The Reasonix Event System provides a robust, extensible, and asynchronous event streaming fabric that connects the Go kernel agent with multiple frontend clients and backend telemetry pipelines. It uses typed event structs organized by the comprehensive `event.Kind` hierarchy and stable `NoticeCode` values. Events flow through thread-safe synchronized sinks with coalescing to optimize frontend responsiveness and network usage.

Through wire translation and JSON DTOs, the system serves the TUI directly, as well as SSE, ACP, and the desktop UI seamlessly. Rich event metadata powers interactive experiences, approval workflows, tool cards, and live reasoning displays across Reasonix’s interfaces.

---

# References

- `internal/contract/event/event.go` (event hierarchy, Sink interface)  
- `internal/contract/event/notice_codes.go` (notice codes)  
- `internal/contract/eventwire/wire.go` (wire DTO conversion)  
- `internal/session/control/control.go` (syncSink synchronization)  
- `internal/agent/agent.go` (turn execution and event emission)  
- `internal/frontend/tui/program.go` (TUI event subscription)  
- `internal/trajectory/recorder.go` (trajectory recording)  
- `desktop/metrics_app.go` (desktop metrics)  

**Sources:**  
[internal/contract/event/event.go:1-131](),  
[internal/contract/event/event.go:234-236](),  
[internal/contract/event/notice_codes.go:1-94](),  
[internal/session/control/control.go:136-139](),  
[internal/contract/eventwire/wire.go:1-194](),  
[internal/agent/agent.go:103-106](),  
[internal/frontend/tui/program.go:18-212](),  
[internal/trajectory/recorder.go:1-40](),  
[desktop/metrics_app.go:1-45]()

---

# Page: Sessions, Checkpoints & Persistence

# Sessions, Checkpoints & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/perf/queue-layout.mjs](desktop/frontend-next/perf/queue-layout.mjs)
- [desktop/frontend-next/perf/queue.mjs](desktop/frontend-next/perf/queue.mjs)
- [desktop/frontend-next/perf/reask.mjs](desktop/frontend-next/perf/reask.mjs)
- [desktop/frontend-next/src/ui/Queue.tsx](desktop/frontend-next/src/ui/Queue.tsx)
- [desktop/frontend-next/src/ui/cards/RewindControl.interaction.test.tsx](desktop/frontend-next/src/ui/cards/RewindControl.interaction.test.tsx)
- [desktop/frontend-next/src/ui/cards/RewindControl.tsx](desktop/frontend-next/src/ui/cards/RewindControl.tsx)
- [desktop/frontend-next/src/ui/cards/UserCard.tsx](desktop/frontend-next/src/ui/cards/UserCard.tsx)
- [desktop/frontend-next/src/ui/fitHeight.ts](desktop/frontend-next/src/ui/fitHeight.ts)
- [desktop/frontend-next/src/ui/queue.test.tsx](desktop/frontend-next/src/ui/queue.test.tsx)
- [desktop/frontend-next/src/ui/userrow.interaction.test.tsx](desktop/frontend-next/src/ui/userrow.interaction.test.tsx)
- [internal/assembly/boot/effect_session_images_test.go](internal/assembly/boot/effect_session_images_test.go)
- [internal/assembly/boot/shell_fixture_test.go](internal/assembly/boot/shell_fixture_test.go)
- [internal/contract/provider/projection_unavailable_test.go](internal/contract/provider/projection_unavailable_test.go)
- [internal/frontend/serve/rewind_count_test.go](internal/frontend/serve/rewind_count_test.go)
- [internal/runtime/agent/checkpoint_mutation.go](internal/runtime/agent/checkpoint_mutation.go)
- [internal/runtime/agent/checkpoint_mutation_test.go](internal/runtime/agent/checkpoint_mutation_test.go)
- [internal/runtime/agent/compact_projection_images_test.go](internal/runtime/agent/compact_projection_images_test.go)
- [internal/runtime/delegation/subagent_cleanup_test.go](internal/runtime/delegation/subagent_cleanup_test.go)
- [internal/session/control/checkpoint_invalidation_test.go](internal/session/control/checkpoint_invalidation_test.go)
- [internal/session/control/turn_checkpoint_event_test.go](internal/session/control/turn_checkpoint_event_test.go)
- [internal/state/checkpoint/checkpoint.go](internal/state/checkpoint/checkpoint.go)
- [internal/state/checkpoint/checkpoint_test.go](internal/state/checkpoint/checkpoint_test.go)
- [internal/state/checkpoint/metadata.go](internal/state/checkpoint/metadata.go)
- [internal/state/checkpoint/rewind_count_test.go](internal/state/checkpoint/rewind_count_test.go)
- [internal/state/checkpoint/types.go](internal/state/checkpoint/types.go)
- [internal/state/checkpoint/unreadable.go](internal/state/checkpoint/unreadable.go)
- [internal/state/memory/activation_test.go](internal/state/memory/activation_test.go)
- [internal/state/memory/index_rebuild_audit_test.go](internal/state/memory/index_rebuild_audit_test.go)
- [internal/state/memory/pinned_expiry_test.go](internal/state/memory/pinned_expiry_test.go)
- [internal/state/memory/store.go](internal/state/memory/store.go)
- [internal/state/memory/store_archive_index_failure_test.go](internal/state/memory/store_archive_index_failure_test.go)
- [internal/state/memory/store_cross_process_revision_test.go](internal/state/memory/store_cross_process_revision_test.go)
- [internal/state/memory/store_index.go](internal/state/memory/store_index.go)
- [internal/state/memory/store_index_aside_test.go](internal/state/memory/store_index_aside_test.go)
- [internal/state/memory/store_index_error_test.go](internal/state/memory/store_index_error_test.go)
- [internal/state/memory/store_index_faults.go](internal/state/memory/store_index_faults.go)
- [internal/state/memory/store_index_rebuild.go](internal/state/memory/store_index_rebuild.go)
- [internal/state/memory/store_index_rebuild_test.go](internal/state/memory/store_index_rebuild_test.go)
- [internal/state/memory/store_restore_archived_failure_test.go](internal/state/memory/store_restore_archived_failure_test.go)
- [internal/state/memory/store_save_index_failure_test.go](internal/state/memory/store_save_index_failure_test.go)
- [internal/state/memory/store_snapshot_identity.go](internal/state/memory/store_snapshot_identity.go)
- [internal/state/memory/store_v2.go](internal/state/memory/store_v2.go)
- [internal/state/memory/store_v2_rename_fault_test.go](internal/state/memory/store_v2_rename_fault_test.go)
- [internal/state/memory/store_v2_restore_staging.go](internal/state/memory/store_v2_restore_staging.go)
- [internal/state/memory/store_v2_restore_staging_test.go](internal/state/memory/store_v2_restore_staging_test.go)
- [internal/state/memory/store_v2_test.go](internal/state/memory/store_v2_test.go)
- [internal/state/sessionstore/migrate.go](internal/state/sessionstore/migrate.go)
- [internal/state/sessionstore/migrate_copy.go](internal/state/sessionstore/migrate_copy.go)
- [internal/state/sessionstore/migrate_marker_test.go](internal/state/sessionstore/migrate_marker_test.go)
- [internal/state/sessionstore/migrate_native.go](internal/state/sessionstore/migrate_native.go)
- [internal/state/sessionstore/migrate_native_lease_test.go](internal/state/sessionstore/migrate_native_lease_test.go)
- [internal/state/sessionstore/migrate_passes.go](internal/state/sessionstore/migrate_passes.go)
- [internal/state/sessionstore/migrate_skip_test.go](internal/state/sessionstore/migrate_skip_test.go)
- [internal/state/sessionstore/migrate_test.go](internal/state/sessionstore/migrate_test.go)
- [internal/state/sessionstore/recovery_gc.go](internal/state/sessionstore/recovery_gc.go)

</details>



## Purpose and Scope

This page provides a high-level overview of Reasonix's session persistence, checkpointing, branching, and archival systems. It addresses the append-only DAG event log for sessions, file-backed JSONL snapshots and sidecar metadata, trusted object cache for file identities, memory stores for facts and instructions, migration from legacy formats, and recovery archives. As a parent document, it links to child pages for detailed exploration, such as the session catalog, lineage management, recovery garbage collection, and session sweeps. For details on hub session trees, lineage removal, and recovery archives, see [Session Catalog & Recovery](#2.6.1).

---

## Session In-Memory Model & Append-Only DAG Event Log

Reasonix manages conversation history via session state structures that append new messages in an append-only DAG event log format. The event log persists to disk as `.jsonl.events` files backing the authoritative session transcript, while `.jsonl` session files act as discovery anchors and compatibility checkpoints.

This design separates the execution model from persistence, enabling efficient incremental updates and concurrent read access across multiple frontends and worker processes.

```mermaid
graph TD
    AgentNode["agent.Agent"] -->|AppendsMessages| SessionNode["agent.Session"]
    SessionNode -->|CASASnapshot| JSONLNode[""<session>.jsonl (Checkpoint Anchor)""]
    SessionNode -->|DAGEvenLog| LogNode[""<session>.jsonl.events (Append-Only DAG)""]
    SessionNode -->|MetaSidecar| MetaNode[""<session>.jsonl.meta (BranchMeta)""]
```
Sources: [internal/state/sessionstore/migrate.go:19-40](), [internal/state/memory/store.go:19-33]()

---

## CAS Snapshot Protocol, BranchMeta Sidecars & Write Authority

The system employs a Compare-And-Swap (CAS) snapshot protocol to ensure safe concurrent writes to session files. Save operations verify that on-disk transcripts match expected baselines and reject stale or conflicting snapshots by triggering recovery branch forks.

Session files are accompanied by `BranchMeta` sidecars (`.meta` files) which encode tree topology, recovery depth, archiving state, and turn previews. Sessions gain exclusive write authority via leases (`SessionWriteAuthority`) implemented through lock files (`.jsonl.lock`, `.jsonl.lease.lock`), preventing split-brain writes across processes.

```mermaid
sequenceDiagram
    participant Ctrl as "control.Controller"
    participant Sess as "agent.Session"
    participant Auth as "agent.SessionWriteAuthority"
    participant Disk as "Filesystem"

    Ctrl->>Sess: SaveSnapshot(path)
    Sess->>Auth: Validate Write Authority Lease
    Auth-->>Sess: Authority Granted
    Sess->>Disk: Check CAS Baseline
    alt Baseline Matches Disk
        Disk-->>Sess: Write Atomically
        Sess-->>Ctrl: Save Success
    else CAS Conflict
        Disk-->>Sess: Conflict Error
        Sess->>Disk: Fork Recovery Branch
    end
```
Sources: [internal/state/sessionstore/migrate.go:41-78](), [internal/state/memory/store_v2.go:41-60]()

---

## Trusted Object Cache & File Identity

The trusted state subsystem maintains an object cache that verifies session data file integrity, relying on timestamps, sizes, and platform-specific file IDs (inode, device, change time) to detect tampering or stale caching. 

Cache entries are invalidated if modification timestamps fall within racy windows or if file metadata differs unexpectedly, ensuring readers always see consistent bytes while controlling memory usage.

Sources: [internal/state/memory/store_v2.go:41-60](), [internal/state/memory/store_index.go:14-30]()

---

## Memory Stores with Migration and Revision Tracking

Reasonix manages persistent memory facts and instructions in specialized `Store` structures supporting versioning, renames, and atomic writes [internal/state/memory/store.go:19-33](). 

- Facts (`Memory`) carry deterministic stable IDs and scoped references [internal/state/memory/store.go:78-96]().
- Saves track revisions (`Revision`), enforcing update constraints and revision expectations [internal/state/memory/store_v2.go:21-33]().
- Legacy memory facts migrate automatically to revisioned formats with idempotent rewrites and index repair [internal/state/memory/store_v2.go:46-125]().

Memory stores integrate as a persistent knowledge base layer supporting sessions, tool instructions, and agent skills.

```mermaid
graph TD
    StoreNode["memory.Store"] -->|ReadsAndWrites| FactNode["Memory (Markdown + Frontmatter)"]
    StoreNode -->|Rebuilds| IndexNode["MEMORY.md Index"]
    StoreNode -->|Migrates| MigrationNode["MigrateV2() Pass"]
    MigrationNode -->|BacksUp| BackupNode["Legacy Backups"]
```
Sources: [internal/state/memory/store.go:19-96](), [internal/state/memory/store_v2.go:21-125](), [internal/state/memory/store_index.go:30-78]()

---

## Checkpoints & Workspace File Modifications

Reasonix employs a checkpoint mechanism to capture file snapshots before edits, keyed by turn index and message index, enabling workspace state rollback upon rewind or undo operations. Checkpoints are persisted under dedicated directories adjacent to session folders, allowing workspace file states to be restored consistently with conversation turns after code rewinds or error recovery.

Sources: [internal/state/memory/store_v2_test.go:77-96]()

---

## Session Branching, Rewind & Recovery

The system supports session branching and rewind operations orchestrated by control components. Rewinds restore code from checkpoints to prior turns and truncate messages accordingly, enabling state rollback without losing conversation continuity. In cases of snapshot conflicts, recovery branches are automatically created to isolate divergent edits and allow user resolution. For details on lineage removal and recovery archives, see [Session Catalog & Recovery](#2.6.1).

Sources: [internal/state/sessionstore/migrate_passes.go:37-53]()

---

## Migration from Legacy Event Logs

Legacy v0.x event logs (`*.events.jsonl`) migrate to Go-native session formats on startup. Events are replayed idempotently, and marker files (`.legacy-imported`, `.legacy-imported.v3-jsonl`) prevent repeated reimports. Migrated sessions relocate under project-managed directories based on sidecar metadata [internal/state/sessionstore/migrate.go:68-118]().

```mermaid
graph TD
    LegacySrc["Legacy Source Directory"] -->|MigrateLegacySessions| Pass1["Pass 1: Event Log & .jsonl Migration"]
    Pass1 -->|Migrates| DestDir["Project-Scoped Session Directory"]
    Pass1 -->|Writes| Marker[".legacy-imported Markers"]
    LegacySrc -->|ImportBakSessions| Pass2["Backup Recovery Pass"]
    Pass2 -->|Restores| DestDir
```
Sources: [internal/state/sessionstore/migrate.go:68-158](), [internal/state/sessionstore/migrate_passes.go:55-105]()

---

## Session Catalog & Recovery

Detailed internal session catalog reconciliation, garbage collection of empty or superseded sessions, recovery archive handling, lineage removal, session sweep, and version catalog projections are covered extensively in the child page [Session Catalog & Recovery](#2.6.1).

Sources: [internal/state/sessionstore/migrate_passes.go:107-144]()

---

## Diagrams Bridging Natural Language Space to Code Entity Space

### Diagram 1: Persistence Components and Key Code Entities

```mermaid
graph TD
    StoreStruct["memory.Store (internal/state/memory/store.go)"] -->|SavesFacts| SaveFunc["SaveWithOptions (internal/state/memory/store_v2.go)"]
    SaveFunc -->|Updates| IndexFile["MEMORY.md (internal/state/memory/store_index.go)"]
    MigrateFunc["MigrateLegacySessions (internal/state/sessionstore/migrate.go)"] -->|ImportsFiles| CopyFunc["copySessionFile (internal/state/sessionstore/migrate_copy.go)"]
    CopyFunc -->|Transforms| SessionTarget["Session Storage Files"]
```
Sources: [internal/state/memory/store.go:19-33](), [internal/state/memory/store_v2.go:21-33](), [internal/state/memory/store_index.go:69-82](), [internal/state/sessionstore/migrate.go:68-78](), [internal/state/sessionstore/migrate_copy.go:8-13]()

### Diagram 2: Migration and Store Pipeline Code Architecture

```mermaid
graph TD
    MigratePass["migrateLegacySessionsWithMarkers (internal/state/sessionstore/migrate.go)"] -->|Invokes| Rehome["rehomeFlatImport (internal/state/sessionstore/migrate_passes.go)"]
    Rehome -->|MovesImport| PublishFile["publishFileNoReplace (internal/state/sessionstore/migrate_copy.go)"]
    StoreV2["Store.MigrateV2 (internal/state/memory/store_v2.go)"] -->|ReadsIndex| ReadIndex["readIndexIn (internal/state/memory/store_index.go)"]
    ReadIndex -->|Flushes| FlushIndex["flushIndexFrom (internal/state/memory/store_index.go)"]
```
Sources: [internal/state/sessionstore/migrate.go:96-118](), [internal/state/sessionstore/migrate_passes.go:37-53](), [internal/state/sessionstore/migrate_copy.go:15-24](), [internal/state/memory/store_v2.go:46-60](), [internal/state/memory/store_index.go:30-46](), [internal/state/memory/store_index.go:79-134]()

---

# See Also

- [Session Catalog & Recovery](#2.6.1) — for lineage, archives, GC, and detailed catalog management.

---

Sources:
- internal/state/memory/store.go:19-96
- internal/state/memory/store_v2.go:21-125
- internal/state/memory/store_index.go:14-134
- internal/state/sessionstore/migrate.go:19-158
- internal/state/sessionstore/migrate_passes.go:37-144
- internal/state/sessionstore/migrate_copy.go:8-56
- internal/state/memory/store_v2_test.go:77-96

---

# Page: Session Catalog & Recovery

# Session Catalog & Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/en_storage.ts](desktop/frontend-next/src/i18n/en_storage.ts)
- [desktop/frontend-next/src/port/mock_storage.ts](desktop/frontend-next/src/port/mock_storage.ts)
- [desktop/frontend-next/src/port/storage.ts](desktop/frontend-next/src/port/storage.ts)
- [desktop/frontend-next/src/ui/LegacySkips.tsx](desktop/frontend-next/src/ui/LegacySkips.tsx)
- [desktop/frontend-next/src/ui/Storage.test.tsx](desktop/frontend-next/src/ui/Storage.test.tsx)
- [desktop/frontend-next/src/ui/Storage.tsx](desktop/frontend-next/src/ui/Storage.tsx)
- [internal/frontend/serve/hub_archived_open_test.go](internal/frontend/serve/hub_archived_open_test.go)
- [internal/frontend/serve/hub_sync_test.go](internal/frontend/serve/hub_sync_test.go)
- [internal/frontend/serve/hub_tree.go](internal/frontend/serve/hub_tree.go)
- [internal/frontend/serve/hub_tree_archive_test.go](internal/frontend/serve/hub_tree_archive_test.go)
- [internal/frontend/serve/hub_tree_blank_root_test.go](internal/frontend/serve/hub_tree_blank_root_test.go)
- [internal/frontend/serve/hub_tree_empty_test.go](internal/frontend/serve/hub_tree_empty_test.go)
- [internal/frontend/serve/hub_tree_import_test.go](internal/frontend/serve/hub_tree_import_test.go)
- [internal/frontend/serve/hub_tree_openlookup_test.go](internal/frontend/serve/hub_tree_openlookup_test.go)
- [internal/frontend/serve/hub_tree_page.go](internal/frontend/serve/hub_tree_page.go)
- [internal/frontend/serve/hub_tree_remove_lineage_test.go](internal/frontend/serve/hub_tree_remove_lineage_test.go)
- [internal/frontend/serve/hub_tree_remove_v4_test.go](internal/frontend/serve/hub_tree_remove_v4_test.go)
- [internal/frontend/serve/session_versions_test.go](internal/frontend/serve/session_versions_test.go)
- [internal/frontend/serve/sessions_recovery.go](internal/frontend/serve/sessions_recovery.go)
- [internal/frontend/serve/storage.go](internal/frontend/serve/storage.go)
- [internal/frontend/serve/storage_test.go](internal/frontend/serve/storage_test.go)
- [internal/session/control/rewind.go](internal/session/control/rewind.go)
- [internal/session/control/rewind_versions.go](internal/session/control/rewind_versions.go)
- [internal/session/control/rewind_versions_test.go](internal/session/control/rewind_versions_test.go)
- [internal/state/migration/desktop_registry.go](internal/state/migration/desktop_registry.go)
- [internal/state/migration/migration.go](internal/state/migration/migration.go)
- [internal/state/migration/migration_test.go](internal/state/migration/migration_test.go)
- [internal/state/migration/migration_v5_marker_test.go](internal/state/migration/migration_v5_marker_test.go)
- [internal/state/migration/migration_v5_origin_test.go](internal/state/migration/migration_v5_origin_test.go)
- [internal/state/sessionstore/branch.go](internal/state/sessionstore/branch.go)
- [internal/state/sessionstore/legacy_listings.go](internal/state/sessionstore/legacy_listings.go)
- [internal/state/sessionstore/migrate_skip.go](internal/state/sessionstore/migrate_skip.go)
- [internal/state/sessionstore/recovery_archive.go](internal/state/sessionstore/recovery_archive.go)
- [internal/state/sessionstore/recovery_archive_test.go](internal/state/sessionstore/recovery_archive_test.go)
- [internal/state/sessionstore/save.go](internal/state/sessionstore/save.go)
- [internal/state/sessionstore/session_listing_helpers.go](internal/state/sessionstore/session_listing_helpers.go)
- [internal/state/sessionstore/session_sidecar_read_failure_test.go](internal/state/sessionstore/session_sidecar_read_failure_test.go)
- [internal/state/sessionstore/session_v4_import.go](internal/state/sessionstore/session_v4_import.go)
- [internal/state/sessionstore/session_v4_import_idshape_test.go](internal/state/sessionstore/session_v4_import_idshape_test.go)
- [internal/state/sessionstore/session_v4_import_test.go](internal/state/sessionstore/session_v4_import_test.go)
- [internal/state/sessionstore/session_v4_removal.go](internal/state/sessionstore/session_v4_removal.go)
- [internal/state/sessionstore/session_v4_removal_test.go](internal/state/sessionstore/session_v4_removal_test.go)
- [internal/state/sessionv4/catalog.go](internal/state/sessionv4/catalog.go)
- [internal/state/sessionv4/content.go](internal/state/sessionv4/content.go)
- [internal/state/sessionv4/doc.go](internal/state/sessionv4/doc.go)
- [internal/state/sessionv4/frames.go](internal/state/sessionv4/frames.go)
- [internal/state/sessionv4/message.go](internal/state/sessionv4/message.go)
- [internal/state/sessionv4/session.go](internal/state/sessionv4/session.go)
- [internal/state/sessionv4/session_test.go](internal/state/sessionv4/session_test.go)
- [internal/state/sessionv4/v4fixture/fixture.go](internal/state/sessionv4/v4fixture/fixture.go)
- [internal/state/storage/survey.go](internal/state/storage/survey.go)
- [internal/state/storage/survey_test.go](internal/state/storage/survey_test.go)

</details>



## Purpose & Scope
This page documents the technical implementation of Reasonix's session catalog, workspace trees, lineage management, session archiving, and recovery infrastructure as realized in `internal/frontend/serve` and `internal/state/sessionstore`. It covers the serve hub's session tree aggregation (`hub_tree.go`, `hub_tree_page.go`), recovery lineage tracking and conflict cleanup (`recovery_archive.go`), archival pipelines, legacy version import (`session_v4_import.go`), and metadata schema versioning (`branch.go`). The session catalog serves as the authoritative, hub-centric index bridging user frontends (such as the Bubbletea CLI TUI, Electron Studio, and HTTP serve clients) to physical session files and metadata sidecars on disk.

---

## 1. Hub Session Tree & Projections

The HTTP serve hub maintains a unified workspace view that maps active file-system roots to organized conversation lists. It supports pinned sessions, workspace grouping, progressive metadata loading, and the nesting of recovery copies and rewind versions.

### Core Data Structures

- `treeWorkspace` represents a project root or managed workspace, capturing roots, isolated worktree status, whether the workspace is explicitly remembered, and summary counts (`total`, `archived`, `remaining`) [internal/frontend/serve/hub_tree.go:62-91]().
- `treeSession` encapsulates conversation metadata for sidebar presentation:
  - `Path`: Canonical file path to the `.jsonl` session file.
  - `Name` & `Title`: Display names resolved via runtime caches or preview generation.
  - `Turns`: The authoritative turn count stored in the `.meta` sidecar.
  - `RuntimeID`: Non-empty if an active controller/pane currently drives this session [internal/frontend/serve/hub_tree_page.go:105-107]().
  - `Copies`: Folded recovery copies associated with this conversation line [internal/frontend/serve/hub_tree_page.go:77]().
  - `Versions`: Rewound conversation versions attached beneath the active row [internal/frontend/serve/hub_tree.go:108-116]().

### Tree Generation Pipeline

The Hub's `tree()` endpoint [internal/frontend/serve/hub_tree.go:55-94]() coordinates workspace lookups and delegates paging and filtering to `workspacePage` and `projectPage` [internal/frontend/serve/hub_tree_page.go:27-31](). 

```mermaid
graph TD
    "GET /tree" --> [Hub.tree]
    [Hub.tree] --> [Hub.projectPage]
    [Hub.projectPage] --> [Hub.listTreeSessions]
    [Hub.listTreeSessions] --> [sessionstore.ListSessionOrder]
    [Hub.projectPage] --> [attachVersions]
    [attachVersions] --> [sessionstore.ListSessionVersions]
    [Hub.projectPage] --> [Hub.unlistedOpenSessions]
    [Hub.projectPage] --> [writeJSON]
```

Sources:
- `internal/frontend/serve/hub_tree.go:29-117` []()
- `internal/frontend/serve/hub_tree_page.go:27-133` []()

---

## 2. Lineage Removal & Conflict Recovery

When runtime crashes or concurrent modifications trigger race conditions, Reasonix forks recovery branches. The catalog and storage layers coordinate lineage cleanup during deletion requests to ensure safe pruning of redundant files while preventing data loss on diverged work.

### Recovery Lineage Rules

- **Covered Copies (`recoveryArchiveLineage`)**: A recovery branch whose message content is completely subsumed by a parent or active sibling branch. These are automatically pruned when the lead session is deleted [internal/state/sessionstore/recovery_archive.go:119-158]().
- **Diverged Branches**: Recovery forks containing turns absent from the lead session. These are preserved during lead deletion [internal/frontend/serve/hub_tree_remove_lineage_test.go:88-105]().
- **Open Panes / Leases**: If any covered recovery sibling is held open by an active runtime lease (`TryAcquireSessionLease`), the deletion request is refused with an HTTP `409 Conflict` and error code `session.in_use` [internal/frontend/serve/hub_tree_remove_lineage_test.go:149-177]().

### Bounded Recovery Depth

To prevent infinite conflict-fork loops from exhausting filesystem resources, `SaveRecoveryBranch` enforces a maximum nesting limit:

```go
const SessionRecoveryMaxDepth = 3
```
Forks exceeding this limit trigger `ErrSessionRecoveryDepthExceeded`, requiring the writer to commit onto an existing branch [internal/state/sessionstore/save.go:67-80]().

```mermaid
graph TD
    "POST /tree/sessions/remove" --> [Hub.removeSession]
    [Hub.removeSession] --> [recoveryArchiveLineage]
    [recoveryArchiveLineage] --> [TryAcquireSessionLease]
    [TryAcquireSessionLease] -- "Held / In-Use" --> [409 Conflict: session.in_use]
    [TryAcquireSessionLease] -- "Free / Covered" --> [os.Remove session & sidecars]
```

Sources:
- `internal/state/sessionstore/save.go:67-80` []()
- `internal/state/sessionstore/recovery_archive.go:119-158` []()
- `internal/frontend/serve/hub_tree_remove_lineage_test.go:88-177` []()

---

## 3. Archival & Transactional Recovery Sidecars

Archiving a conversation removes it from the everyday active session list without modifying or deleting underlying `.jsonl` transcripts or `.meta` files [internal/state/sessionstore/branch.go:34-37]().

### Archival Implementation

- `SetSessionLineageArchived` resolves the complete recovery lineage via `recoveryArchiveLineage` and applies the archival state atomically across all related sibling paths [internal/state/sessionstore/recovery_archive.go:20-29]().
- Sidecars are locked via `LockSessionMetaPath` prior to writing updates [internal/state/sessionstore/recovery_archive.go:54-65]().
- If a write fails midway through a lineage update, `rollbackArchivedMetaSnapshots` restores previous metadata states or cleans up newly minted sidecars [internal/state/sessionstore/recovery_archive.go:103-117]().

Sources:
- `internal/state/sessionstore/branch.go:20-40` []()
- `internal/state/sessionstore/recovery_archive.go:15-117` []()

---

## 4. Legacy Session Import & Migration

Reasonix supports backward compatibility by detecting and importing legacy 1.x session formats (`sessions-v4`) on demand.

### Import Workflow

- `PrepareSessionPath` checks if a target path maps to a 1.x v4 session via `v4SessionFor` [internal/state/sessionstore/session_v4_import.go:71-87]().
- On first open, `importV4` copies transcript messages into the native format and writes a corresponding `.meta` sidecar containing `ImportSource` metadata (recording log size and content digests) [internal/state/sessionstore/session_v4_import.go:22-26, 129-146]().
- Subsequent opens check if the 1.x store progressed while the local copy remained untouched, refreshing it automatically if safe [internal/state/sessionstore/session_v4_import.go:105-127]().
- Explicit rescue operations (`RunLegacySessionImportInto`) scan arbitrary directories and route historical sessions back into their original workspaces or fallback destinations [internal/state/migration/migration.go:159-189]().

```mermaid
graph LR
    Legacy1x["1.x sessions-v4 Store"] --> v4SessionFor["v4SessionFor()"]
    v4SessionFor --> PrepareSessionPath["PrepareSessionPath()"]
    PrepareSessionPath --> importV4["importV4() / importV4As()"]
    importV4 --> NativeStore["Native .jsonl + .meta Sidecar"]
```

Sources:
- `internal/state/sessionstore/session_v4_import.go:22-146` []()
- `internal/state/migration/migration.go:151-189` []()

---

## 5. Metadata Schema Versioning & Survey Subsystem

To maintain fast listing times without parsing full `.jsonl` transcripts, session sidecars track content-derived metadata (`Turns`, `Preview`) certified by `SchemaVersion` [internal/state/sessionstore/branch.go:83-97]().

- **SchemaVersion 2**: Certified zero-turn count derived from a successful, error-aware decode, distinguishing it from legacy empty caches (`branchMetaCountsInitialVersion`) [internal/state/sessionstore/branch.go:106-113]().
- **Storage Survey (`internal/state/storage`)**: Computes exact file counts and byte volumes across state, cache, worktrees, and locks roots to power storage management panels in the Studio UI [internal/state/storage/survey_test.go:39-72]().

Sources:
- `internal/state/sessionstore/branch.go:80-113` []()
- `internal/state/storage/survey_test.go:39-105` []()

---

# Summary

The "Session Catalog & Recovery" subsystem provides robust session indexing, hierarchical sidebar trees, transactional archival across recovery lineages, safe conflict cleanup with lease protections, and seamless legacy session imports. By decoupling listing views from raw transcript parsing via `.meta` sidecars and `SchemaVersion` validation, the engine delivers high-performance navigation and reliable disaster recovery across all frontend surfaces.

---

# Code References Summary

| Concept / Feature | Key Files & Lines |
|-------------------|-------------------|
| Hub Tree Routing & Assembly | `internal/frontend/serve/hub_tree.go:29-117` |
| Workspace Paging & Lineage Folding | `internal/frontend/serve/hub_tree_page.go:27-133` |
| Recovery Lineage Archival & Traversal | `internal/state/sessionstore/recovery_archive.go:15-158` |
| Recovery Branch Depth & Save CAS | `internal/state/sessionstore/save.go:67-80` |
| Legacy v4 Session Import & Refresh | `internal/state/sessionstore/session_v4_import.go:22-146` |
| Branch Metadata Schema & Turns | `internal/state/sessionstore/branch.go:20-113` |
| Explicit Migration Rescue | `internal/state/migration/migration.go:151-189` |

---

# Page: Auto Guard & Recovery System

# Auto Guard & Recovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/queue_why.ts](desktop/frontend-next/src/i18n/queue_why.ts)
- [internal/assembly/boot/continuation_effect_test.go](internal/assembly/boot/continuation_effect_test.go)
- [internal/assembly/boot/effect_host_turn_start_test.go](internal/assembly/boot/effect_host_turn_start_test.go)
- [internal/assembly/boot/effect_peer_pause_test.go](internal/assembly/boot/effect_peer_pause_test.go)
- [internal/contract/provider/continuation.go](internal/contract/provider/continuation.go)
- [internal/contract/provider/stream_failure.go](internal/contract/provider/stream_failure.go)
- [internal/contract/provider/stream_failure_test.go](internal/contract/provider/stream_failure_test.go)
- [internal/frontend/serve/inbox.go](internal/frontend/serve/inbox.go)
- [internal/frontend/serve/inbox_refusal_test.go](internal/frontend/serve/inbox_refusal_test.go)
- [internal/model/responses/continuation.go](internal/model/responses/continuation.go)
- [internal/model/responses/continuation_test.go](internal/model/responses/continuation_test.go)
- [internal/model/responses/relay_noargs_test.go](internal/model/responses/relay_noargs_test.go)
- [internal/model/responses/stall_test.go](internal/model/responses/stall_test.go)
- [internal/model/responses/stream.go](internal/model/responses/stream.go)
- [internal/model/responses/terminal_calls.go](internal/model/responses/terminal_calls.go)
- [internal/model/responses/terminal_calls_test.go](internal/model/responses/terminal_calls_test.go)
- [internal/model/responses/wire_gap_test.go](internal/model/responses/wire_gap_test.go)
- [internal/runtime/agent/interrupted_recovery.go](internal/runtime/agent/interrupted_recovery.go)
- [internal/runtime/agent/interrupted_recovery_precedence_test.go](internal/runtime/agent/interrupted_recovery_precedence_test.go)
- [internal/runtime/agent/responses_relay_noargs_test.go](internal/runtime/agent/responses_relay_noargs_test.go)
- [internal/runtime/agent/responses_terminal_e2e_test.go](internal/runtime/agent/responses_terminal_e2e_test.go)
- [internal/runtime/agent/responses_terminal_helpers_test.go](internal/runtime/agent/responses_terminal_helpers_test.go)
- [internal/session/control/continuation_error_test.go](internal/session/control/continuation_error_test.go)
- [internal/session/control/inbox.go](internal/session/control/inbox.go)
- [internal/session/control/inbox_cancel.go](internal/session/control/inbox_cancel.go)
- [internal/session/control/inbox_dispatch.go](internal/session/control/inbox_dispatch.go)
- [internal/session/control/inbox_dispatch_read_failure_control_test.go](internal/session/control/inbox_dispatch_read_failure_control_test.go)
- [internal/session/control/inbox_orphan_recovery_test.go](internal/session/control/inbox_orphan_recovery_test.go)
- [internal/session/control/inbox_pause_code_test.go](internal/session/control/inbox_pause_code_test.go)
- [internal/session/control/inbox_read_failure_dispatch_audit_test.go](internal/session/control/inbox_read_failure_dispatch_audit_test.go)
- [internal/session/control/inbox_run.go](internal/session/control/inbox_run.go)
- [internal/session/control/inbox_steer.go](internal/session/control/inbox_steer.go)
- [internal/session/control/session_lifecycle.go](internal/session/control/session_lifecycle.go)
- [internal/state/sessioninbox/block_code.go](internal/state/sessioninbox/block_code.go)
- [internal/state/sessioninbox/disk.go](internal/state/sessioninbox/disk.go)
- [internal/state/sessioninbox/foreign_run_isolation_test.go](internal/state/sessioninbox/foreign_run_isolation_test.go)
- [internal/state/sessioninbox/inbox_unreadable_blobs_test.go](internal/state/sessioninbox/inbox_unreadable_blobs_test.go)
- [internal/state/sessioninbox/manifest.go](internal/state/sessioninbox/manifest.go)
- [internal/state/sessioninbox/nextqueued_failure_audit_test.go](internal/state/sessioninbox/nextqueued_failure_audit_test.go)
- [internal/state/sessioninbox/nextqueued_read_failure_control_test.go](internal/state/sessioninbox/nextqueued_read_failure_control_test.go)
- [internal/state/sessioninbox/ops.go](internal/state/sessioninbox/ops.go)
- [internal/state/sessioninbox/retry_may_repeat_test.go](internal/state/sessioninbox/retry_may_repeat_test.go)
- [internal/state/sessioninbox/store.go](internal/state/sessioninbox/store.go)
- [internal/state/sessioninbox/store_test.go](internal/state/sessioninbox/store_test.go)
- [internal/state/sessioninbox/types.go](internal/state/sessioninbox/types.go)
- [internal/state/sessionstore/stream_failure_test.go](internal/state/sessionstore/stream_failure_test.go)

</details>



The Auto Guard & Recovery System provides a comprehensive internal and runtime safety, recovery, and guardian framework for Reasonix. It encompasses:

- The **guardian safety sub-agent** responsible for semantic safety reviews and preventing unsafe or unintended agent actions.
- The **recovery gate and recovery precedence system** for managing interrupted runs and stabilizing the conversation state.
- Mechanisms for **stream failure recovery**, notably retrying or repairing faulty LLM streaming turns.
- **Orphan inbox item recovery** (`internal/state/sessioninbox`) ensuring no incomplete or abandoned user inputs are lost across process restarts.
- Integration with the **permission gate** (`permission.Gate`) to impose runtime access rules and user approvals before tool execution.

This leaf page documents the implementation, data flow, and key classes/functions involved in these runtime recovery and safeguarding mechanisms.

---

## 1. Guardian Safety Sub-Agent (`internal/guardian`)

The guardian acts as a **dedicated safety-reviewer sub-agent** that runs *independently* of the main agent execution loop. Its primary role is to enforce pre-execution safety policies to block unauthorized or unsafe operations such as prompt injections, privilege escalations, or jailbreak attempts.

### 1.1 Architecture and Operation

- The guardian runs within a separate `guardian.Session`, isolated from the main agent session state.
- It maintains a **restricted, read-only tool registry** and loads a strict **system prompt** derived from the compiled safety policy.
- When the main `agent.Agent` prepares to execute a tool or action, it sends a **review request** to the guardian (`guardian.Session.Review`), which evaluates the **semantic safety** of the action.
- The guardian streams a safety assessment from the underlying provider, parses the output, and emits safety verdict events through the event sink.

Title: "Guardian Safety Sub-Agent Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["Agent Intends Tool Call"]
        SafetyRequest["Guardian: Safety Review Request"]
    end

    subgraph "CodeEntitySpace"
        AGENT["agent.Agent"]
        GUARDIAN_SESSION["guardian.Session"]
        GUARDIAN_REVIEW["guardian.review"]
        PROVIDER_STREAM["provider.Provider.Stream"]
        PARSER["guardian.ParseAssessment"]
        EVENT_SINK["event.Sink.Emit"]

        AGENT -- "ReviewVerdict(toolCall)" --> GUARDIAN_SESSION
        GUARDIAN_SESSION -- "Execute Review" --> GUARDIAN_REVIEW
        GUARDIAN_REVIEW -- "Stream safety assessment" --> PROVIDER_STREAM
        PROVIDER_STREAM -- "Parse response" --> PARSER
        PARSER -- "Emit safety verdict events" --> EVENT_SINK
    end

    UserIntent --> SafetyRequest
    SafetyRequest -.-> GUARDIAN_SESSION
    PARSER -.-> EVENT_SINK
```

**Key Guardian Constraints**

- **Prefix-Cache Reuse**: Maintains a long-lived session for prefix cache effectiveness.
- **Circuit Breaker**: Halts evaluation if too many consecutive or recent denials occur (max 3 consecutive, 10 recent in window of 50).
- **Review vs ReviewVerdict**: The `Review` interface absorbs transport failures and returns a default deny verdict with no error to maintain legacy compatible behavior; `ReviewVerdict` returns explicit errors for failure modes allowing discriminated error handling.

Sources: `[internal/guardian/guardian.go:30-70](), [internal/guardian/guardian.go:111-138]()`

---

## 2. Recovery Gate & Recovery System Integration (`internal/runtime/agent` and `internal/session/control`)

When the main agent encounters **interrupted executions, streaming errors, or failed readiness** checks, the recovery gate and recovery mechanisms activate to maintain session stability.

### 2.1 Interrupted Recovery Precedence and Stream Failure Recovery

The agent’s run loop (`agent.Agent.Run`) handles reasoning and tool-call streaming turns with a **deferred streaming sink (`deferredStreamSink`)** that buffers events until the final reasoning or tool calls are verified. This buffering supports retrying broken or malformed streams without committing half-complete turns `[internal/model/responses/stream.go:30-50]()`.

- The **`turn`** struct (`responses.turn`) preserves full response pieces including text, reasoning, tool calls, and usage metrics per streaming attempt `[internal/model/responses/stream.go:30-50]()`.
- Recovery attempts retry failed body phase streams up to a configured maximum, keeping track of attempts for usage tracking and auditing `[internal/runtime/agent/responses_terminal_e2e_test.go:19-71]()`.
- Special logic detects when a model outputs malformed tool call blocks or unclosed terminal tokens (`[DONE]`), rejecting them without executing side-effects `[internal/runtime/agent/responses_terminal_e2e_test.go:19-34]()`.

### 2.2 Inbox Orphan Recovery & Session Inbox Store

The inbox queue (`internal/session/control/inbox.go` and `internal/state/sessioninbox`) manages durable input items externally persisted as `sessioninbox.InboxItemMeta`. Orphaned inbox items are those that have been accepted or steered (`sessioninbox.StateSteerAccepted`, `sessioninbox.StateRunning`) but lack an active "ownership" claim in the controller due to previous process crashes or abrupt cancellation `[internal/session/control/inbox.go:77-113](), [internal/state/sessioninbox/store.go:230-240]()`.

- The controller maintains active item ID tracking via `inboxState` (`internal/session/control/inbox.go`) to synchronize background jobs and state restoration.
- During store opening (`sessioninbox.Open`), cross-process recovery scans for in-flight items belonging to a prior `RunID` and automatically marks them `StateUncertain` `[internal/state/sessioninbox/store.go:230-240]()`.
- Corrupt manifests are safely quarantined, and orphan blobs are salvaged into uncertain items rather than presenting a fabricated empty queue `[internal/state/sessioninbox/store.go:176-199]()`.

Title: "Inbox Orphan Recovery Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Crash["Process Crash / Abrupt Termination"]
        Restart["Session Re-Open & Recovery"]
        UserReview["User Inspection & Retry / Clear"]
    end

    subgraph "Code Entity Space"
        StoreOpen["sessioninbox.Open"]
        CheckRun["Store.loadOrInitLocked"]
        MarkUncertain["Store.RecoverOrphanedInFlight"]
        PauseQueue["Store.Pause(PauseRecovered)"]
        Controller["control.Controller"]
        InboxAPI["sessioninbox.Store"]

        StoreOpen --> CheckRun
        CheckRun -->|"Mismatched RunID"| MarkUncertain
        MarkUncertain --> PauseQueue
        PauseQueue --> InboxAPI
        InboxAPI --> Controller
    end

    Crash --> Restart
    Restart -.-> StoreOpen
    PauseQueue -.-> UserReview
```

Sources: `[internal/session/control/inbox.go:77-199](), [internal/state/sessioninbox/store.go:132-240](), [internal/state/sessioninbox/types.go:43-54]()`

---

## 3. Stream Failure Recovery & Terminal Integrity

When streaming responses from LLM backends (such as the Responses API implementation in `internal/model/responses`), the stream engine processes SSE events via `turn.apply` (`internal/model/responses/stream.go`) `[internal/model/responses/stream.go:78-81]()`.

- **Event Parsing**: Chunks are processed for text deltas (`response.output_text.delta`), refusal segments, reasoning steps, and tool call argument assembly (`response.function_call_arguments.delta`) `[internal/model/responses/stream.go:85-159]()`.
- **Integrity Validation**: The terminal verification layer inspects completed tool calls and ensures all required arguments are present. If a tool call arrives incomplete or malformed (e.g., missing argument strings or mismatched states), the engine rejects the response without triggering execution `[internal/runtime/agent/responses_terminal_e2e_test.go:19-71]()`.

Sources: `[internal/model/responses/stream.go:1-205](), [internal/runtime/agent/responses_terminal_e2e_test.go:1-71]()`

---

## 4. Integration with the Permission Gate (`internal/safety/permission` and `internal/session/control`)

The Auto Guard & Recovery System tightly integrates with the **permission gate**, which enforces interactive or automatic security approvals prior to tool execution.

- The controller wraps the execution pipeline with an approval manager and permission gate, surfacing `ApprovalRequest` events to frontends `[internal/session/control/inbox_run.go:15-49]()`.
- The permission gate evaluates configured approval modes (`Auto`, `Yolo`, `DontAsk`, `ReadOnly`, or default interactive `Ask`), determining whether an operation can proceed automatically or requires user intervention.

Title: "Permission Gate and Approval Orchestration"
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        ToolExecution["Execute Tool / Write File"]
        UserConsent["User Approval Decision"]
    end

    subgraph "Code Entity Space"
        Controller["control.Controller"]
        ApprovalMgr["control.approvalManager"]
        PermGate["permission.Gate"]
        ToolRunner["tool.Registry"]

        ToolExecution --> Controller
        Controller --> ApprovalMgr
        ApprovalMgr --> PermGate
        PermGate -->|"If Interactive"| UserConsent
        UserConsent --> PermGate
        PermGate -->|"Authorized"| ToolRunner
    end
```

Sources: `[internal/session/control/inbox_run.go:15-49](), [internal/session/control/inbox_steer.go:87-187]()`

---

# Summary Diagram: Auto Guard & Recovery Flow Linking Natural Language Concepts to Code Entities

Title: "Auto Guard and Recovery System Component Topology"
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        User["User Input / Inbox Item"]
        Action["Agent Action & Tool Call"]
        SafetyReview["Safety Review Request"]
        Recovery["Recovery Trigger & Stream Failure"]
        ApprovalPrompt["User Approval Prompt"]
    end

    subgraph "Code Entity Space"
        Controller["control.Controller"]
        InboxStore["sessioninbox.Store"]
        AgentRun["agent.Agent"]
        GuardianSess["guardian.Session"]
        PermGate["permission.Gate"]
        DeferredSink["responses.turn"]
    end

    User --> InboxStore
    InboxStore --> Controller
    Controller --> AgentRun
    AgentRun --> SafetyReview
    SafetyReview --> GuardianSess
    GuardianSess --> Controller
    Controller --> PermGate
    AgentRun --> DeferredSink
    DeferredSink -->|Stream Retries| AgentRun
```

Sources: `[internal/session/control/inbox.go:34-71](), [internal/state/sessioninbox/store.go:27-44](), [internal/guardian/guardian.go:30-70](), [internal/model/responses/stream.go:30-50]()`

---

# Key Functions and Classes Summary

| Name                      | Location                                  | Role / Description                                               |
|---------------------------|-------------------------------------------|-----------------------------------------------------------------|
| `guardian.Session`         | `internal/guardian/guardian.go`           | Long-lived safety-review sub-agent running isolated session     |
| `agent.Agent`              | `internal/runtime/agent/agent.go`          | Main agent execution engine with recovery awareness             |
| `responses.turn`           | `internal/model/responses/stream.go`       | Buffers streamed response events to support failure recovery/retries |
| `inboxState` & `Inbox`    | `internal/session/control/inbox.go`        | Inbox queue state and admission, manages orphan recovery        |
| `control.Controller`       | `internal/session/control/inbox_run.go`    | Frontline of agent orchestration, approval routing & recovery   |
| `sessioninbox.Store`      | `internal/state/sessioninbox/store.go`     | Transactional durable inbox with crash quarantine & recovery    |
| `permission.Gate`          | `internal/safety/permission`              | Enforces tool permission modes with interactive and headless support |

Sources: `[internal/guardian/guardian.go:30-70](), [internal/model/responses/stream.go:30-50](), [internal/session/control/inbox.go:53-71](), [internal/state/sessioninbox/store.go:27-44]()`

---

# Additional Notes

- The Auto Guard & Recovery System enforces **interrupted recovery precedence**, meaning recovery-mediated retries take priority over normal turn execution.
- Recovery attempts are **carefully bounded** to prevent infinite retry or loop scenarios (e.g., repeated empty final answers or failed readiness checks).
- The **orphan inbox recovery** ensures no user inputs remain stranded after unexpected shutdowns; paused inboxes require explicit user review before resumption via `sessioninbox.Open`.
- The integration with the permission gate provides a **runtime safety approval layer** that can be configured for various operational modes (auto-allow, deny, ask-interactive).

Sources: `[internal/session/control/inbox.go:77-113](), [internal/state/sessioninbox/store.go:176-199]()`

---

# References (Code Citations)

- Guardian Safety Sub-Agent:
  - `[internal/guardian/guardian.go:30-70]()`
  - `[internal/guardian/guardian.go:111-138]()`
- Inbox & Orphan Recovery:
  - `[internal/session/control/inbox.go:53-113]()`
  - `[internal/state/sessioninbox/store.go:132-240]()`
  - `[internal/state/sessioninbox/types.go:43-54]()`
- Stream Parsing & Turn Integrity:
  - `[internal/model/responses/stream.go:30-159]()`
  - `[internal/runtime/agent/responses_terminal_e2e_test.go:19-71]()`
- Permission Gate & Orchestration:
  - `[internal/session/control/inbox_run.go:15-49]()`
  - `[internal/session/control/inbox_steer.go:87-187]()`

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOL_CONTRACT.md](docs/TOOL_CONTRACT.md)

</details>



The Tool System is central to Reasonix's extensibility and capability model. It defines how tools are represented, discovered, wired, and executed within an Agent session, integrating permission gates and supporting parallel dispatch where safe. Tools enable the model to interact with filesystems, external shells, search utilities, memory stores, and skills (playbook automations), among others.

This page provides a high-level overview of the `tool.Tool` interface, the tool registry and wiring process, the read-only parallel dispatch mechanism, permission gate integration, and major categories of tools available in Reasonix. Detailed technical information can be found in the child pages:

- [Filesystem & Edit Tools](#3.1) — `internal/tools/builtin` read/write/edit/multi_edit, previews, gitignore filtering, workspace confinement, diff utilities, file references.
- [Shell, Sandbox & Background Jobs](#3.2) — bash tool and cmdline parsing, delete detection, shellsafe, sandbox shell discovery/launch/proof, seatbelt/seccomp/Windows confinement, shellrun runner, background jobs manager.
- [Search, Git & Navigation Tools](#3.3) — glob/grep/ls, workspace root resolution, gitcmd/gitstatus/worktree helpers, best-of candidate runs, webfetch and retrieval helpers.
- [Memory, Skills & Instructions](#3.4) — memory store v1/v2 and activation index, skills store/tools/frontmatter, slash commands, REASONIX.md/AGENTS.md instruction injection, output styles.
- [Permissions, Approval Modes & Hooks](#3.5) — permission.Gate rules and approval modes, readonly heuristics, redirect guard, egress policy, hook.Runner lifecycle events, approval bridge to frontends.
- [LSP & Platform Capabilities](#3.6) — internal/platform/lsp manager and diagnostics, browser automation, computer-use helpers, notify, editor/open-with and clipboard integrations.

---

## Core Concepts

### The `tool.Tool` Interface

All capabilities exposed to the model implement the `tool.Tool` interface defined in `internal/contract/tool/tool.go` [internal/contract/tool/tool.go:20-35](). This interface defines key behaviors and metadata for each tool:

| Method        | Purpose                                                                                       |
|---------------|-----------------------------------------------------------------------------------------------|
`Name()` | Returns the unique identifier string for the tool (e.g. `"bash"`, `"read_file"`) |
`Description()` | Provides a human-readable explanation used to clarify to the model what this tool does |
`Schema()` | Returns a JSON Schema describing the parameters the tool accepts |
`Execute()` | Runs the tool given JSON input arguments and returns a string result or an error |
`ReadOnly()` | Indicates if the tool has no side-effects, enabling it to run in parallel without serialization |

Sources: [internal/contract/tool/tool.go:20-35]()

### Tool Registry & Wiring

Tools are registered in a session-scoped `Registry`. This Registry is the authoritative source for tool metadata, parameter validation, and execution dispatch. Built-in tools are registered via `init()` functions during build time, while Model Context Protocol (MCP) plugin tools are dynamically added at runtime.

The Tool Registry manages schemas for parameters. To ensure robust prefix caching and stable execution across sessions, schemas are canonicalized recursively into a stable byte representation. The wiring process of tools and capabilities is performed during agent session boot assembly in `internal/assembly/boot/tool_wiring.go` [internal/assembly/boot/tool_wiring.go:1-165]().

Sources: [internal/assembly/boot/tool_wiring.go:1-165](), [docs/TOOL_CONTRACT.md:10-27]()

### Read-Only Parallel Dispatch

To optimize throughput, Reasonix employs parallel dispatch of tools during agent execution. However, preserving consistency requires sequencing all writes and side-effectful tools:

- **Read-Only Tools (`ReadOnly() == true`)**: Tools like `grep`, `read_file`, or `code_index` have no side effects and can safely execute in parallel batches.
- **Writer Tools (`ReadOnly() == false`)**: Tools that modify filesystem or state, such as `write_file`, `edit_file`, or `bash`, require serialization to avoid race conditions.

During execution, the runtime inspects the tool batch; if any tool performs writes, the batch runs sequentially. Otherwise, read-only tools execute in parallel.

Sources: [internal/contract/tool/tool.go:20-35](), [internal/assembly/boot/tool_wiring.go:75-152]()

---

## Tool Execution & Permission Gate Integration

The diagram below illustrates the flow from a natural language model output invoking a tool to the controlled execution via gating and returning results to the session:

```mermaid
---
title: "Tool Execution Flow from Model Output to Kernel Registry"
---
graph TD
  NL["NaturalLanguageModelOutput"] -->|JSONArgs| AgentRun["agent.Agent.Run()"]
  AgentRun -->|LookupToolByName| Registry["tool.Registry.Get()"]
  Registry -->|ReturnInterface| GateCheck["permission.Gate.Check()"]
  GateCheck -->|DeniedOrApprovalRequired| ApprovalRequest["event.ApprovalRequest"]
  ApprovalRequest -->|UserApproves| GateCheck
  GateCheck -->|Allowed| ToolExec["tool.Tool.Execute()"]
  ToolExec -->|StringResult| AgentRun
```

This enforces policy and approvals before tools can run, supporting granular control over potentially dangerous or sensitive operations.

Sources: [internal/contract/tool/tool.go:20-35](), [internal/session/control/capability.go:33-168]()

---

## Bridging Natural Language to Code Entities

Tools bridge the gap between natural language instructions and concrete system operations. The process coordinates across the agent execution loop, registry, and permission gate.

```mermaid
---
title: "Skill and Tool Dispatch Architecture"
---
graph TD
  LLM["LLMStructuredToolCall"] --> AgentLoop["agent.Agent"]
  AgentLoop --> Reg["tool.Registry"]
  Reg --> SkillTool["internal/ext/skill.Tool"]
  SkillTool --> Gate["permission.Gate"]
  Gate --> Exec["tool.Tool.Execute()"]
  Exec --> AgentLoop
```

Sources: [internal/ext/skill/skill.go:1-157](), [internal/assembly/boot/tool_wiring.go:72-152]()

---

## Tool Categories

Reasonix ships with built-in tools categorized by their domain and function. These are complemented by plugin tools loaded from the MCP ecosystem or internal extensions.

| Category | Description | See Child Page |
|----------|-------------|---------------|
| **Filesystem & Edit Tools** | Tools like `read_file`, `write_file`, `edit_file`, and `multi_edit` that perform controlled text edits, file reads/writes, handle character encodings, operate with workspace confinement and `.gitignore` filtering, and support diff utilities and file reference handling. | [Filesystem & Edit Tools](#3.1) |
| **Shell, Sandbox & Background Jobs** | The `bash` tool runs shell commands safely using seatbelt/seccomp/Bubblewrap sandboxing. It supports background job management, delete detection, and sandbox shell discovery and proofing. | [Shell, Sandbox & Background Jobs](#3.2) |
| **Search, Git & Navigation Tools** | Includes `glob` for file pattern matching, `grep` for regex search, `ls` for directory listing, a lightweight code symbol index (`code_index`) to power local code outlines, and git workspace root resolution and status helpers. | [Search, Git & Navigation Tools](#3.3) |
| **Memory, Skills & Instructions** | Manages persistent session memory stores, skill activation, instruction injection (`REASONIX.md` and `AGENTS.md`), slash commands, and output style tools. Skills are invoked using the `run_skill` tool interface. | [Memory, Skills & Instructions](#3.4) |
| **Permissions, Approval Modes & Hooks** | Implements the `permission.Gate` system for execution rules, heuristic readonly detection, redirect guard, egress policy, and lifecycle hooks through the `hook.Runner`. Also bridges approval requests to frontends. | [Permissions, Approval Modes & Hooks](#3.5) |
| **LSP & Platform Capabilities** | Tools integrating Language Server Protocol servers, diagnostics, browser automation, computer-use helpers, notifications, and editor/clipboard integrations. | [LSP & Platform Capabilities](#3.6) |

Sources: [docs/TOOL_CONTRACT.md:39-55](), [internal/assembly/boot/tool_wiring.go:72-152]()

---

## Skill Tools and Invocation

Skills are user-authored or bundled playbooks expressed in Markdown files with frontmatter metadata. Each skill is discovered by scanning configured root directories and registered in a skill store (`internal/ext/skill`) [internal/ext/skill/skill.go:1-157]().

The `run_skill` tool supports invoking a skill either inline (embedding instructions into the model context) or as a subagent (running in an isolated reasoning loop with only the final answer returned). Subagent skills run with isolated tool subsets and can be routed and gated separately.

Sources: [internal/ext/skill/skill.go:1-157](), [internal/ext/skill/tools.go:49-133](), [internal/session/control/skill.go:1-175]()

---

# Page: Filesystem & Edit Tools

# Filesystem & Edit Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FILE_PREVIEW.md](docs/FILE_PREVIEW.md)
- [docs/TOOL_CONTRACT.md](docs/TOOL_CONTRACT.md)
- [internal/assembly/boot/effect_present_files_test.go](internal/assembly/boot/effect_present_files_test.go)
- [internal/assembly/boot/effect_test.go](internal/assembly/boot/effect_test.go)
- [internal/assembly/boot/present_files_tool.go](internal/assembly/boot/present_files_tool.go)
- [internal/assembly/boot/system_prompt_file_test.go](internal/assembly/boot/system_prompt_file_test.go)
- [internal/assembly/boot/testdata/golden/prefix_shape.json](internal/assembly/boot/testdata/golden/prefix_shape.json)
- [internal/assembly/boot/testdata/golden/provider_request.json](internal/assembly/boot/testdata/golden/provider_request.json)
- [internal/assembly/boot/testdata/golden/tool_schemas.json](internal/assembly/boot/testdata/golden/tool_schemas.json)
- [internal/assembly/boot/tool_contract_surface_test.go](internal/assembly/boot/tool_contract_surface_test.go)
- [internal/contract/config/config.go](internal/contract/config/config.go)
- [internal/contract/config/present_files_test.go](internal/contract/config/present_files_test.go)
- [internal/contract/config/project_scope.go](internal/contract/config/project_scope.go)
- [internal/contract/config/render.go](internal/contract/config/render.go)
- [internal/contract/config/render_tools_switches.go](internal/contract/config/render_tools_switches.go)
- [internal/contract/config/system_prompt_test.go](internal/contract/config/system_prompt_test.go)
- [internal/contract/config/video_native_limit_test.go](internal/contract/config/video_native_limit_test.go)
- [internal/contract/config/video_url_passthrough_test.go](internal/contract/config/video_url_passthrough_test.go)
- [internal/tools/builtin/present_files.go](internal/tools/builtin/present_files.go)

</details>



The Filesystem & Edit Tools subsystem (`internal/tools/builtin`) provides the Reasonix agent with comprehensive capabilities to inspect, mutate, structure, and verify files within the workspace. These tools manage reading, writing, single and multi-file editing, structural AST manipulations, previews, and file delivery cards (`present_files`), while strictly enforcing workspace confinement, `.gitignore` exclusions, and sensitive path protections.

---

## Overview of Built-in File Tools

The tool registry maps declarations to concrete execution handlers that interoperate with the evidence ledger and safety verification gates.

| Tool | Read-only | Key Features & Implementation Role |
|---|---|---|
| `read_file` | `true` | Reads up to 2,000 lines per call with 1-based line-number prefixes (`   LINE→CONTENT`), encoding detection, and binary peek validation. |
| `write_file` | `false` | Atomically creates or overwrites files, ensuring parent directory creation and registering target evidence. |
| `edit_file` | `false` | Performs single targeted string replacements with fuzzy line-ending normalization (`matchLineEndings`). |
| `multi_edit` | `false` | Applies a batch of search/replace pairs atomically in memory; aborts entirely if any anchor fails. |
| `delete_range` | `false` | Removes contiguous line ranges anchored by exact start and end text patterns. |
| `delete_symbol` | `false` | AST-aware structural removal of named symbols (functions, types, methods) from Go source files. |
| `preview` | `true` | Computes bounded diff representations of proposed file edits without disk side-effects. |
| `present_files` | `true` | Model-driven declaration of up to four clickable file delivery cards referencing workspace files (`internal/tools/builtin/present_files.go`). |
| `grep` / `glob` | `true` | Workspace-relative searches respecting centralized `.gitignore` exclusion filters. |

Sources: `[docs/TOOL_CONTRACT.md:39-55]`, `[internal/tools/builtin/present_files.go:1-50]`

---

## Data Flow: File Reading, Envelopes & Encoding

File reading is structured around robust safety gates that distinguish binary assets from text sources, handle diverse text encodings, and generate structured envelopes for evidence tracking.

### Implementation & Mechanics

- **Binary Detection (`readFileBinaryPeek`):** Samples the initial ~8 KiB of a candidate file. If a NUL byte is encountered without an explicit UTF-16 BOM header, the tool rejects text interpretation to safeguard against memory corruption or binary injection.
- **Encoding Detection:** Samples up to 256 KiB via `fileenc.Detect` to transparently handle UTF-8, UTF-16LE, UTF-16BE, and GB18030 encodings.
- **Line Number Streaming:** Uses buffered scanners (`bufio.NewScanner`) to stream file content, prepending 1-based line numbers to output strings so subsequent edits can accurately target line anchors.
- **Read Result Envelope:** Produces a structured `ReadResultEnvelope` logging exact line ranges, base paths, and content hashes into the evidence ledger.

### Data Flow Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["User requests file inspection with line numbers"]
    end

    subgraph "CodeEntitySpace"
        Agent["agent.Run()"]
        ReadFileTool["builtin.readFile.Execute()"]
        FileEncDetect["fileenc.Detect()"]
        BufScanner["bufio.NewScanner()"]
        ReadEnvelope["tool.ReadResultEnvelope"]
        Ledger["evidence.Ledger"]
    end

    UserReq --> Agent
    Agent -- "dispatch read_file" --> ReadFileTool
    ReadFileTool -- "peek first 8 KiB" --> FileEncDetect
    FileEncDetect -- "detect encoding (UTF-8/16/GB18030)" --> ReadFileTool
    ReadFileTool -- "stream lines with prefix" --> BufScanner
    BufScanner -- "produce line data" --> ReadEnvelope
    ReadEnvelope -- "record read observation" --> Ledger
```

Sources: `[docs/TOOL_CONTRACT.md:41]`, `[internal/assembly/boot/testdata/golden/provider_request.json:1-30]`

---

## Workspace Confinement, Gitignore & Sensitive File Protection

Reasonix enforces strict boundaries to confine all file actions to authorized directories and shield private assets.

### Key Concepts

- **Workspace Confinement (`resolveIn`):** Relative and absolute file targets are resolved against the active workspace root via workspace containment checks, preventing path traversal attacks (`../` breakouts).
- **`.gitignore` Filtering:** Built-in search and enumeration routines apply centralized exclusion rules, bypassing build artifacts, dependency directories, and ignored files.
- **Sensitive File Protection:** Hardcoded security filters block read and write access to files matching sensitive patterns (e.g., `.git-credentials`, `.netrc`, `.ssh/id_*`), mitigating credential exfiltration risks.

Sources: `[docs/TOOL_CONTRACT.md:39-55]`, `[internal/contract/config/project_scope.go:125-152]`

---

## Writing, Editing & Structural Change Tools

Mutating tools process edits in memory or via AST transformations before committing changes to disk with verified evidence receipts.

### Tool Subsystems

- **`write_file`:** Establishes parent directory paths with secure permissions and emits mutation targets to the evidence ledger.
- **`edit_file`:** Locates a unique `old_string` anchor, handles line-ending normalization, and performs in-memory string replacement. It fails if zero or multiple matches are detected.
- **`multi_edit`:** Evaluates a sequence of edits as an all-or-nothing transaction. If any search block is ambiguous or missing, the transaction rolls back without modifying the file.
- **`delete_symbol`:** Invokes Go AST parsers to cleanly excise functions, methods, or structs from Go source files, preserving syntactic integrity where regex-based deletion would fail.

### Editing Data Flow Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserEdit["User requests multi-edit or symbolic deletion"]
    end

    subgraph "CodeEntitySpace"
        Agent["agent.Run()"]
        MultiEditTool["builtin.multiEdit.Execute()"]
        EditBuffer["In-Memory File Buffer"]
        Encoder["fileenc.Encode()"]
        EditReceipt["tool.EditReceipt"]
        DeleteSymbolTool["builtin.delete_symbol.Execute()"]
        PreviewTool["builtin.preview.Execute()"]
    end

    UserEdit --> Agent
    Agent -- "dispatch multi_edit / delete_symbol / preview" --> MultiEditTool
    MultiEditTool -- "apply edits atomically" --> EditBuffer
    EditBuffer -- "encode updated content" --> Encoder
    Encoder -- "write back file on disk" --> EditReceipt
    DeleteSymbolTool -- "AST parse & remove symbol" --> Encoder
    PreviewTool -- "produce diff preview without writing" --> Agent
```

Sources: `[docs/TOOL_CONTRACT.md:52-54]`, `[internal/assembly/boot/testdata/golden/provider_request.json:100-200]`

---

## File Reference Tracking and Stale Anchor Guards

To maintain data integrity during autonomous agent execution, the filesystem layer incorporates validation mechanisms:

- **Path Normalization:** File paths are canonicalized across receipt stores to avoid alias discrepancies.
- **Stale Anchor Guards:** Mutating tools check whether targeted lines have been observed via a recent `read_file` envelope within the conversation context. If edits target unobserved or stale lines, the operation triggers a guard warning or requires a fresh read, preventing blind overwrites.
- **Host-Owned Path Isolation:** Internal diagnostic logs and sandbox snapshot folders are isolated as host-owned paths, separating user code mutations from internal state data.

Sources: `[docs/TOOL_CONTRACT.md:47-51]`, `[internal/assembly/boot/effect_test.go:1-60]`

---

---

# Page: Shell, Sandbox & Background Jobs

# Shell, Sandbox & Background Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DELEGATION_PANIC_OUTCOME_SECURITY.md](docs/DELEGATION_PANIC_OUTCOME_SECURITY.md)
- [docs/ISOLATION_NATIVE_CI.md](docs/ISOLATION_NATIVE_CI.md)
- [docs/JOB_PANIC_RESULT_SECURITY.md](docs/JOB_PANIC_RESULT_SECURITY.md)
- [docs/JOB_RESOURCE_FINALIZATION_SECURITY.md](docs/JOB_RESOURCE_FINALIZATION_SECURITY.md)
- [docs/TOOL_APPROVAL_MODES.md](docs/TOOL_APPROVAL_MODES.md)
- [internal/assembly/boot/effect_delete_test.go](internal/assembly/boot/effect_delete_test.go)
- [internal/assembly/boot/effect_job_no_launch_test.go](internal/assembly/boot/effect_job_no_launch_test.go)
- [internal/assembly/boot/effect_profile_panic_test.go](internal/assembly/boot/effect_profile_panic_test.go)
- [internal/assembly/boot/effect_shell_discovery_test.go](internal/assembly/boot/effect_shell_discovery_test.go)
- [internal/assembly/boot/memory_migration_warning.go](internal/assembly/boot/memory_migration_warning.go)
- [internal/assembly/boot/memory_migration_warning_test.go](internal/assembly/boot/memory_migration_warning_test.go)
- [internal/assembly/boot/phasetimer_test.go](internal/assembly/boot/phasetimer_test.go)
- [internal/assembly/boot/prompt.go](internal/assembly/boot/prompt.go)
- [internal/assembly/boot/shell_notice_test.go](internal/assembly/boot/shell_notice_test.go)
- [internal/base/shellparse/delete.go](internal/base/shellparse/delete.go)
- [internal/base/shellparse/delete_branch_test.go](internal/base/shellparse/delete_branch_test.go)
- [internal/base/shellparse/delete_powershell_test.go](internal/base/shellparse/delete_powershell_test.go)
- [internal/base/shellparse/delete_test.go](internal/base/shellparse/delete_test.go)
- [internal/base/testenv/ci_workflow_test.go](internal/base/testenv/ci_workflow_test.go)
- [internal/base/testenv/loginshell.go](internal/base/testenv/loginshell.go)
- [internal/runtime/delegation/delegation_lifecycle.go](internal/runtime/delegation/delegation_lifecycle.go)
- [internal/runtime/delegation/job_finalization.go](internal/runtime/delegation/job_finalization.go)
- [internal/runtime/delegation/panic_outcome_test.go](internal/runtime/delegation/panic_outcome_test.go)
- [internal/runtime/delegation/profile_completion.go](internal/runtime/delegation/profile_completion.go)
- [internal/runtime/delegation/writer_no_launch_test.go](internal/runtime/delegation/writer_no_launch_test.go)
- [internal/safety/sandbox/sandbox_test.go](internal/safety/sandbox/sandbox_test.go)
- [internal/safety/sandbox/shell.go](internal/safety/sandbox/shell.go)
- [internal/safety/sandbox/shell_detect_test.go](internal/safety/sandbox/shell_detect_test.go)
- [internal/safety/sandbox/shell_discovery.go](internal/safety/sandbox/shell_discovery.go)
- [internal/safety/sandbox/shell_gitroots_test.go](internal/safety/sandbox/shell_gitroots_test.go)
- [internal/safety/sandbox/shell_launch.go](internal/safety/sandbox/shell_launch.go)
- [internal/safety/sandbox/shell_launch_place_test.go](internal/safety/sandbox/shell_launch_place_test.go)
- [internal/safety/sandbox/shell_launch_test.go](internal/safety/sandbox/shell_launch_test.go)
- [internal/safety/sandbox/shell_nul_test.go](internal/safety/sandbox/shell_nul_test.go)
- [internal/safety/sandbox/shell_powershell_windows_test.go](internal/safety/sandbox/shell_powershell_windows_test.go)
- [internal/safety/sandbox/shell_probe_hung_test.go](internal/safety/sandbox/shell_probe_hung_test.go)
- [internal/safety/sandbox/shell_proof.go](internal/safety/sandbox/shell_proof.go)
- [internal/safety/sandbox/shell_proof_test.go](internal/safety/sandbox/shell_proof_test.go)
- [internal/safety/sandbox/win_faults.go](internal/safety/sandbox/win_faults.go)
- [internal/safety/sandbox/win_grants.go](internal/safety/sandbox/win_grants.go)
- [internal/safety/sandbox/win_grants_test.go](internal/safety/sandbox/win_grants_test.go)
- [internal/safety/sandbox/win_grants_windows.go](internal/safety/sandbox/win_grants_windows.go)
- [internal/safety/sandbox/win_grants_windows_test.go](internal/safety/sandbox/win_grants_windows_test.go)
- [internal/safety/sandbox/win_launch.go](internal/safety/sandbox/win_launch.go)
- [internal/safety/sandbox/win_launch_hardening_windows_test.go](internal/safety/sandbox/win_launch_hardening_windows_test.go)
- [internal/safety/sandbox/win_launch_test.go](internal/safety/sandbox/win_launch_test.go)
- [internal/safety/sandbox/win_launch_windows.go](internal/safety/sandbox/win_launch_windows.go)
- [internal/safety/sandbox/win_launch_windows_test.go](internal/safety/sandbox/win_launch_windows_test.go)
- [internal/safety/sandbox/win_prepare_windows.go](internal/safety/sandbox/win_prepare_windows.go)
- [internal/safety/sandbox/write_roots_windows.go](internal/safety/sandbox/write_roots_windows.go)
- [internal/safety/shellsafe/delete.go](internal/safety/shellsafe/delete.go)
- [internal/safety/shellsafe/delete_wrappers.go](internal/safety/shellsafe/delete_wrappers.go)
- [internal/session/control/shell.go](internal/session/control/shell.go)
- [internal/session/control/shell_test.go](internal/session/control/shell_test.go)
- [internal/state/memory/migrate_unreadable_test.go](internal/state/memory/migrate_unreadable_test.go)
- [internal/tools/builtin/bash.go](internal/tools/builtin/bash.go)
- [internal/tools/builtin/bash_delete.go](internal/tools/builtin/bash_delete.go)
- [internal/tools/builtin/bash_delete_parser.go](internal/tools/builtin/bash_delete_parser.go)
- [internal/tools/builtin/bash_delete_parser_budget_test.go](internal/tools/builtin/bash_delete_parser_budget_test.go)
- [internal/tools/builtin/bash_delete_pwsh_test.go](internal/tools/builtin/bash_delete_pwsh_test.go)
- [internal/tools/builtin/bash_delete_test.go](internal/tools/builtin/bash_delete_test.go)
- [internal/tools/builtin/bash_env_test.go](internal/tools/builtin/bash_env_test.go)
- [internal/tools/builtin/bash_heredoc_test.go](internal/tools/builtin/bash_heredoc_test.go)
- [internal/tools/builtin/encoding_preserve_test.go](internal/tools/builtin/encoding_preserve_test.go)
- [internal/tools/jobs/concurrency_stress_test.go](internal/tools/jobs/concurrency_stress_test.go)
- [internal/tools/jobs/finalization.go](internal/tools/jobs/finalization.go)
- [internal/tools/jobs/finalization_test.go](internal/tools/jobs/finalization_test.go)
- [internal/tools/jobs/jobs.go](internal/tools/jobs/jobs.go)
- [internal/tools/jobs/liveness_test.go](internal/tools/jobs/liveness_test.go)
- [internal/tools/jobs/panic_recovery.go](internal/tools/jobs/panic_recovery.go)
- [internal/tools/jobs/panic_result_test.go](internal/tools/jobs/panic_result_test.go)
- [internal/tools/jobs/run.go](internal/tools/jobs/run.go)
- [internal/tools/shellrun/decode_test.go](internal/tools/shellrun/decode_test.go)
- [internal/tools/shellrun/loginenv.go](internal/tools/shellrun/loginenv.go)
- [internal/tools/shellrun/loginenv_test.go](internal/tools/shellrun/loginenv_test.go)
- [internal/tools/shellrun/runner.go](internal/tools/shellrun/runner.go)
- [scripts/ci-platform-scope.sh](scripts/ci-platform-scope.sh)
- [scripts/ci-platform-scope.test.mjs](scripts/ci-platform-scope.test.mjs)

</details>



The purpose and scope of this subsystem are to provide the Agent with secure, isolated command execution capabilities, background job persistence across turns, OS-level sandboxing (Seatbelt, Bubblewrap, Windows DACL/SID confinement), shell resolution including cross-platform fallbacks and proof stores, and robust process-tree cleanup helpers. This includes bash tool and command-line parsing, delete detection for safety gates, shell sandbox discovery/launch/proof, execution via `shellrun`, and the session-scoped background jobs manager.

---

## 1. The Bash Tool & Shell Resolution

The `bash` tool is the primary interface for command execution within Reasonix. Despite the name "bash", its implementation is cross-platform and adapts behavior depending on the operating system and environment [internal/tools/builtin/bash.go:83-98]().

### 1.1 Interpreter Resolution and Proof Store

The system resolves the shell interpreter to use via `ResolveShell()` or via `ShellDiscovery` structures which detect the best available shell on the host system, favoring bash but falling back to PowerShell on Windows when necessary [internal/safety/sandbox/shell.go:71-75, 77-146](), [internal/safety/sandbox/shell_discovery.go:14-65]():

- On **POSIX systems** (Linux, macOS), it prefers `bash` discovered via `PATH` lookups.
- On **Windows**, the resolution:
  - Searches Git-for-Windows Git Bash installations by scanning well-known install paths and registry locations [internal/safety/sandbox/shell_gitroots_test.go:91-105]().
  - Excludes WSL launcher `bash.exe` (typically at `C:\Windows\System32\bash.exe`) because it runs commands inside the Linux VM where the workspace paths (`/mnt/...`) may not correctly align with host filesystem expectations [internal/safety/sandbox/shell_detect_test.go:59-64]().
  - Falls back to PowerShell (`pwsh` or legacy `powershell`) if no viable bash candidate is found, reporting fallback reasons (`FallbackNotFound`, `FallbackProbeTimeout`, or `FallbackProbeFailed`) to warn the user [internal/safety/sandbox/shell.go:59-67, 158-175]().

Discovery uses concurrency-safe probing of candidates, caching proof of usability in a proof store, and applying time budgets with hedge delays to prevent hangs during shell detection [internal/safety/sandbox/shell_discovery.go:14-93]().

### 1.2 PowerShell Shim and Encoding

When PowerShell is used as the interpreter for shell commands (mostly on Windows), a PowerShell prologue (`psUTF8Prologue`) enforces UTF-8 encoding on standard outputs (`[Console]::OutputEncoding` and `$OutputEncoding`) to avoid issues with double-byte console code pages default on Windows [internal/safety/sandbox/shell.go:23-41](). This enables consistent UTF-8 output capture for Reasonix.

Additionally, the `bash` tool’s description warns users when PowerShell is in use that POSIX bash shell syntax (like `&&`, `||`, etc.) is not supported or maps them to PowerShell conditional equivalents depending on whether PowerShell 7 (`pwsh`) or Windows PowerShell 5.1 is active [internal/tools/builtin/bash.go:80-98]().

---

**Shell Resolution and Execution Flow**

```mermaid
graph TD
    A["AgentCall[Agent call runs shell command]"] --> B["ResolveShell[sandbox.ResolveShell]"]
    B -- "Windows" --> C["ProbeGitBash[sandbox.shellHost.bash candidates]"]
    C -- "Found" --> D["ShellBash[sandbox.ShellBash]"]
    C -- "Not Found" --> E["ShellPowerShell[sandbox.ShellPowerShell fallback]"]
    B -- "POSIX" --> D
    D --> F["cachedBashShellPATH[Login-shell PATH probe]"]
    E --> G["psUTF8Prologue[PowerShell UTF-8 prologue]"]
    F --> H["execCommandContext[exec.CommandContext via shellrun]"]
    G --> H
    H --> I["ProcessTreeMgmt[internal/proc process management]"]
```
Sources:
- [internal/safety/sandbox/shell.go:23-146]()
- [internal/safety/sandbox/shell_discovery.go:14-93]()
- [internal/tools/builtin/bash.go:80-98]()

---

**Bridge: Shell Intent to Implementation Entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["Find Bash on Windows with Registry/Path Scan"]
        NL2["Force UTF-8 Encoding in PowerShell"]
        NL3["Bounded Shell Discovery with Hedging"]
    end
    subgraph "Code Entity Space"
        CE1["sandbox.shellHost.bashCandidates()"]
        CE2["sandbox.psUTF8Prologue"]
        CE3["sandbox.ShellDiscovery.Resolve()"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
Sources:
- [internal/safety/sandbox/shell.go:23-41]()
- [internal/safety/sandbox/shell_discovery.go:14-65]()
- [internal/safety/sandbox/shell_discovery.go:151-169]()

---

## 2. Background Jobs & Manager

Long-running or asynchronous commands use the background jobs subsystem (`internal/tools/jobs`), which allows tasks to persist across multiple agent turns independently of foreground timeout constraints [internal/tools/jobs/jobs.go:1-12]().

### 2.1 Manager and Lifecycle

The `jobs.Manager` is a concurrency-safe, session-scoped registry. Its context lifetime matches the entire session rather than a single turn [internal/tools/jobs/jobs.go:13-27, 130-160]().

- **Start** (via background execution routines) launches a job in a separate goroutine, registers it, and immediately returns a job ID and handle.
- **Output** reads incremental buffered output chunks from running jobs, supporting streaming buffers and tails [internal/tools/jobs/jobs.go:102-128]().
- **Wait** blocks until one or more jobs finish, returning their terminal exit states and collected outputs [internal/tools/jobs/jobs.go:49-58]().
- **Kill / Teardown** terminates a job’s context and kills the associated process tree within configured grace periods (`DefaultTeardownGrace`) [internal/tools/jobs/jobs.go:46-47]().

### 2.2 Task and Fleet Finalizers

The Manager owns optional host resource finalizers at its actual execution boundary. It invokes these finalizers after a managed closure returns (including errors or panics) or after proving the closure will not be invoked (such as due to invalid identifiers or closed root contexts) [docs/JOB_RESOURCE_FINALIZATION_SECURITY.md:26-30](). This guarantees that tasks, fleets, and checkpoint writers properly release transcript locks and progress mergers even if launch is declined [docs/JOB_RESOURCE_FINALIZATION_SECURITY.md:52-60]().

---

**Background Job Management Lifecycle**

```mermaid
graph LR
    A["AgentSession[Session Context]"] --> B["jobs.Manager[Manage Job Lifecycles]"]
    B --> C["Start[Launch background job goroutine]"]
    B --> D["Output[Read incremental buffer & tail]"]
    B --> E["Wait[Block until job done or timeout]"]
    B --> F["Close[Teardown grace & process kill]"]
    G["bash tool (run_in_background)"] --> C
    H["wait tool"] --> E
    I["bash_output tool"] --> D
    B --> J["jobFinalizers[Host resource finalization]"]
```
Sources:
- [internal/tools/jobs/jobs.go:1-160]()
- [docs/JOB_RESOURCE_FINALIZATION_SECURITY.md:15-60]()

---

## 3. Sandbox & Confinement

Reasonix supports OS-level sandboxing to isolate process execution, file system modifications, and registry access.

### 3.1 OS-Level Sandboxing

- The sandbox specification (`sandbox.Spec`) defines enforcement modes (`enforce`), permitted write roots (`WriteRoots`), and auxiliary constraints like session temporary directories (`SessionTemp`) [internal/safety/sandbox/win_launch_windows_test.go:58]().
- On **macOS**, sandboxing uses Apple's Seatbelt via configuration profiles.
- On **Linux**, sandboxing uses Bubblewrap (`bwrap`) to unshare namespaces.
- On **Windows**, containerization is enforced via restricted token security descriptors, Job Objects, and DACL manipulation on workspace directories [internal/safety/sandbox/win_grants_windows.go:15-30](). Specifically, `WindowsGrantOps()` edits directory DACLs to grant synthetic security identifiers (SIDs) read, write, execute, and delete access without granting `WRITE_DAC` or `WRITE_OWNER` permissions [internal/safety/sandbox/win_grants_windows.go:15-20]().

---

## 4. Process Tree Management & Shell Runner

Proper process teardown is critical to prevent orphaned subprocesses, resource leaks, and hung executions.

### 4.1 Process Reaping and Tracking

- **Windows:** Uses kernel **Job Objects** with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` semantics, ensuring that when the parent launcher handle closes, the entire process tree (including background grandchildren or detached shells) is terminated [internal/safety/sandbox/win_launch_windows_test.go:156-169]().
- **POSIX:** Utilizes process groups (`SysProcAttr.Setsid = true`), enabling `KillTree` to send termination signals to the negative process group ID (`-PID`) atomically [internal/proc/hide_other.go:1-8]().

### 4.2 Foreground Shell Runner (`shellrun`)

The `shellrun` package (`internal/tools/shellrun/runner.go`) provides a shared foreground execution runner used by both the model's `bash` tool and user-invoked `!command` paths [internal/tools/shellrun/runner.go:1-5]().
- It wraps `exec.CommandContext`, configuring working directories, environment variables, and wait delays (`DefaultWaitDelay = 5 * time.Second`) [internal/tools/shellrun/runner.go:25, 47-108]().
- It captures combined stdout and stderr via a lock-safe output collector bounded by memory caps (`combinedOutputMaxBytes = 10 MiB`, tail preserved at `64 KiB`) to protect the host against runaway commands [internal/tools/shellrun/runner.go:28-35, 110-125]().
- It classifies execution failures into distinct phases: launch, execution, timeout, or cancellation [internal/tools/shellrun/runner.go:154-194]().

---

**Bridge: Sandbox and Process Reaping Entities**

```mermaid
graphленд
    subgraph "Natural Language Space"
        NL1["Enforce Windows DACL Workspace Grant"]
        NL2["Foreground Run with Bounded Output Collection"]
        NL3["Job Object Tree Termination on Windows"]
    end
    subgraph "Code Entity Space"
        CE1["sandbox.daclOps.Grant()"]
        CE2["shellrun.RunForeground()"]
        CE3["proc.StartTracked() with Job Objects"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
Sources:
- [internal/safety/sandbox/win_grants_windows.go:20-30]()
- [internal/tools/shellrun/runner.go:86-125]()
- [internal/proc/hide_windows.go:1-22]()

---

## 5. Key Functions and Classes

| Entity | File | Purpose |
| :--- | :--- | :--- |
| `bash` (struct) | [internal/tools/builtin/bash.go:52-67]() | Primary tool implementation for shell execution, sandboxing, and background job dispatch. |
| `Shell` (struct) | [internal/safety/sandbox/shell.go:72-83]() | Describes the resolved interpreter kind, executable path, launcher args, and fallback reasons. |
| `ResolveShell` | [internal/safety/sandbox/shell.go:88-90]() | Entrypoint for discovering and picking the most appropriate shell interpreter. |
| `ShellDiscovery` | [internal/safety/sandbox/shell_discovery.go:17-33]() | Concurrency-safe shell discovery runner supporting probe budgets, hedges, and proof caches. |
| `Manager` (struct) | [internal/tools/jobs/jobs.go:131-160]() | Session-scoped background jobs manager handling concurrent execution, output tails, and finalizers. |
| `RunForeground` | [internal/tools/shellrun/runner.go:86-92]() | Shared foreground runner capturing combined outputs with memory caps and timeout classification. |
| `Spec` (struct) | [internal/safety/sandbox/sandbox.go]() | Configuration for OS-level sandboxing including write roots and security constraints. |
| `daclOps` | [internal/safety/sandbox/win_grants_windows.go:20-30]() | Windows security descriptor and DACL modifier for granting workspace write access safely. |

Sources:
- [internal/tools/builtin/bash.go:52-67]()
- [internal/safety/sandbox/shell.go:72-90]()
- [internal/safety/sandbox/shell_discovery.go:17-33]()
- [internal/tools/jobs/jobs.go:131-160]()
- [internal/tools/shellrun/runner.go:86-92]()
- [internal/safety/sandbox/win_grants_windows.go:20-30]()

---

# Page: Search, Git & Navigation Tools

# Search, Git & Navigation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/WORKTREE_LITERAL_PATH_SECURITY.md](docs/WORKTREE_LITERAL_PATH_SECURITY.md)
- [internal/contract/config/desktop_roundtrip_test.go](internal/contract/config/desktop_roundtrip_test.go)
- [internal/ext/plugin/lazy_cache_close_test.go](internal/ext/plugin/lazy_cache_close_test.go)
- [internal/frontend/serve/hub_projects.go](internal/frontend/serve/hub_projects.go)
- [internal/frontend/serve/hub_test.go](internal/frontend/serve/hub_test.go)
- [internal/frontend/serve/hub_tree_launch_root_test.go](internal/frontend/serve/hub_tree_launch_root_test.go)
- [internal/frontend/serve/hub_tree_order_test.go](internal/frontend/serve/hub_tree_order_test.go)
- [internal/frontend/serve/switch_recovery_test.go](internal/frontend/serve/switch_recovery_test.go)
- [internal/frontend/serve/workspace.go](internal/frontend/serve/workspace.go)
- [internal/frontend/serve/workspace_capacity_test.go](internal/frontend/serve/workspace_capacity_test.go)
- [internal/frontend/serve/workspace_list.go](internal/frontend/serve/workspace_list.go)
- [internal/frontend/serve/workspace_prepare.go](internal/frontend/serve/workspace_prepare.go)
- [internal/frontend/serve/workspace_test.go](internal/frontend/serve/workspace_test.go)
- [internal/platform/gitcmd/pathspec_env_test.go](internal/platform/gitcmd/pathspec_env_test.go)
- [internal/platform/gitcmd/repo_oldgit_test.go](internal/platform/gitcmd/repo_oldgit_test.go)
- [internal/platform/worktree/apply_paths.go](internal/platform/worktree/apply_paths.go)
- [internal/platform/worktree/apply_paths_test.go](internal/platform/worktree/apply_paths_test.go)
- [internal/platform/worktree/cancel_test.go](internal/platform/worktree/cancel_test.go)
- [internal/platform/worktree/candidate.go](internal/platform/worktree/candidate.go)
- [internal/platform/worktree/candidate_test.go](internal/platform/worktree/candidate_test.go)
- [internal/platform/worktree/file_mode.go](internal/platform/worktree/file_mode.go)
- [internal/platform/worktree/file_mode_test.go](internal/platform/worktree/file_mode_test.go)
- [internal/platform/worktree/literal_paths.go](internal/platform/worktree/literal_paths.go)
- [internal/platform/worktree/literal_paths_test.go](internal/platform/worktree/literal_paths_test.go)
- [internal/platform/worktree/rollback.go](internal/platform/worktree/rollback.go)
- [internal/platform/worktree/rollback_boundary_test.go](internal/platform/worktree/rollback_boundary_test.go)
- [internal/platform/worktree/source_test.go](internal/platform/worktree/source_test.go)
- [internal/platform/worktree/worktree.go](internal/platform/worktree/worktree.go)
- [internal/platform/worktree/worktree_windows_test.go](internal/platform/worktree/worktree_windows_test.go)
- [internal/runtime/isolation/literal_paths_test.go](internal/runtime/isolation/literal_paths_test.go)
- [internal/state/workspacelist/list.go](internal/state/workspacelist/list.go)
- [internal/state/workspacelist/list_test.go](internal/state/workspacelist/list_test.go)

</details>



This section documents the suite of tools and helpers in Reasonix dedicated to search, Git operations, and code navigation. These include glob matching, grep-style content search, directory listing, workspace resolution, Git command utilities, Git worktree and status helpers, run orchestration for best-of candidate selections, as well as helpers for web content fetching and retrieval. These tools integrate closely with the Go kernel and serve as essential building blocks for programmatic source inspection, version control integration, and retrieval benchmarking.

---

## 1. Workspace Root and Path Resolution

The foundation for all search and navigation tools is robust workspace management—handling relative and absolute path resolution, write confinement, and binding session-local token paths to local filesystem roots.

### Workspace Struct & Directory Resolution

The workspace and server packages manage runtime root locations. Directory resolution validates absolute paths and ensures target paths are accessible directories via `resolveWorkspaceDir` [internal/frontend/serve/workspace.go:143-159](). Remembered workspace paths and limits are managed via `workspacesPath` [internal/frontend/serve/workspace_list.go:28-33]() and project identity mapping [internal/frontend/serve/hub_projects.go:26-28]().

- Relative paths supplied by agent tools (e.g., a glob pattern or file path argument) are resolved relative to the workspace root directory.
- Absolute paths are passed unaltered, subject to confiners and filters.
- Write roots are enforced; if none are set explicitly, the workspace directory itself is the default write root for safety.

### Path Confiner and Write Restriction

A confiner utility examines paths against forbidden roots (e.g., `.ssh`, `.env`) and blocks sensitive areas [internal/tool/builtin/confine.go:138-156]().

| Input Path | Workspace Root | Resolved Path |
|---|---|---|
| `foo.go` | `/app` | `/app/foo.go` |
| `.` | `/app` | `/app` |
| `/etc/passwd` | `/app` | `/etc/passwd` |
| `../outside` | `/app` | `/outside` (confiner applies) |

Sources: [internal/frontend/serve/workspace.go:143-159](), [internal/frontend/serve/workspace_list.go:28-33](), [internal/frontend/serve/hub_projects.go:26-28](), [internal/tool/builtin/confine.go:138-156]()

---

## 2. Content Search: Grep Tool

The `grepTool` provides regex-based multi-file content search with support for:

- **Dual modes**: native Go scanning or external `ripgrep` binary integration.
- **Encoding-aware decoding**: handles UTF-8, UTF-16 (LE, BE), and GB18030 encodings [internal/tool/builtin/grep.go:107-164]() to correctly scan file contents.
- **Binary file detection**: rejects files with NUL bytes or unreadable encoding [internal/tool/builtin/grep.go:181-183]() to avoid false positives.
- **Cancelable filesystem walks**: checks context cancellation before processing each file, enabling rapid interruption of large searches [internal/tool/builtin/grep.go:176-178]().

### Timeout and Result Limits

- Caller-supplied timeouts are clamped between 30 and 300 seconds [internal/tool/builtin/grep.go:36-45]() to prevent runaway scans.
- Search matches are capped at 200 to prevent context window overload [internal/tool/builtin/grep.go:29]().

Sources: [internal/tool/builtin/grep.go:29-84](), [internal/tool/builtin/grep.go:107-196]()

---

## 3. Pattern Matching: Glob Tool

The `globTool` uses standard shell globbing syntax, including recursive `**` for directory tree matches [internal/tool/builtin/glob.go:27-31]().

### Recursive Fallback for Filename Only Queries

- If a simple filename pattern (no wildcards) yields no matches via `filepath.Glob`, the tool retries using a recursive walk `**/filename` [internal/tool/builtin/glob.go:113-116]() to aid LLMs which supply filenames without their paths.

### Glob Matching Data Flow

Diagram: Glob Matching Flow
```mermaid
graph TD
  A["LLM calls glob(pattern)"] --> B["globTool.Execute"]
  B --> C{"Pattern contains '**'?"}
  C -- No --> D["filepath.Glob(pattern)"]
  C -- Yes --> E["globRecursive(pattern)"]
  E --> F["filepath.WalkDir"]
  F --> G["matchGlobPattern"]
  D --> H["Return matched paths"]
  G --> H
```
Sources: [internal/tool/builtin/glob.go:27-126](), [internal/tool/builtin/glob.go:145-193]()

---

## 4. Directory Navigation: ls Tool

The `listDir` tool lists directory contents, yielding file names and sizes [internal/tool/builtin/workspace.go:88]().

### Features

- Supports recursive mode to walk directory trees depth-first.
- Implements pruning of common noisy directories like `.git`, `node_modules`, and `__pycache__` using `walkIgnorer` mechanics [internal/tool/builtin/gitignore.go:32-66]() to maintain search efficiency.
- Guards against too deep recursion (capped at 50 levels) to prevent infinite loops.

Sources: [internal/tool/builtin/workspace.go:88](), [internal/tool/builtin/gitignore.go:32-66]()

---

## 5. Git Integration & Workspace Helpers

Reasonix includes comprehensive Git command helpers and workspace resolvers in two main packages: `gitcmd` and `worktree`.

### gitcmd Package

The `gitcmd` package supplies hardened Git invocation commands and repository resolution [internal/platform/gitcmd/gitcmd.go]() and [internal/platform/gitcmd/repo.go]().

- **Base Config Overrides**: Every git command applies hardening overrides such as disabling hooks, turning off background maintenance, disabling signature verification, and enforcing short submodule diffs [internal/platform/gitcmd/gitcmd.go:18-43]() to avoid side effects.
- **Explicit Repository Environment**: The `Repo` struct resolves and pins absolute directories (`GitDir`, `CommonDir`, `WorkTree`) so command executions are hermetic and insulated from user environment changes [internal/platform/gitcmd/repo.go:21-165]().

### Repository Resolution Workflow

Diagram: Git Repository Resolution
```mermaid
graph LR
  A["Open workspace dir"] --> B["git rev-parse --absolute-git-dir --git-common-dir --show-toplevel"]
  B --> C["Parse and resolve -> Repo{Dir, GitDir, CommonDir, WorkTree}"]
  C --> D{"selfConsistent?"}
  D -- Yes --> E["Repo ready for commands"]
  D -- No --> F["ErrNotRepository"]
```
Sources: [internal/platform/gitcmd/gitcmd.go:1-193](), [internal/platform/gitcmd/repo.go:1-165]()

### Worktree Snapshots and Candidate Runs

The `worktree` package manages snapshots and candidate worktrees for staging modifications without altering the main index [internal/platform/worktree/candidate.go:23-62]().
- `TakeSnapshot`: Records the current state of a repository workspace as a dangling commit [internal/platform/worktree/candidate.go:45-62]().
- `CreateCandidate`: Checks snapshots out into detached worktrees under managed roots [internal/platform/worktree/candidate.go:81-114]().
- `ApplyPaths`: Applies specific file changes back to the source workspace path-by-path, checking for concurrency conflicts [internal/platform/worktree/apply_paths.go:59-108]().

Sources: [internal/platform/worktree/candidate.go:23-177](), [internal/platform/worktree/apply_paths.go:59-108]()

---

## 6. Best-Of Candidate Runs

The system includes orchestration for best-of candidate runs, primarily used in benchmarking and evaluation of retrieval and search strategies.

- These orchestrations prompt the model to produce multiple candidate completions or retrievals, from which the best is chosen per a scoring function [benchmarks/context-retrieval]().
- Integrated tightly into context retrieval experiments [benchmarks/context-retrieval/run.go]() leveraging Reasonix’s tool execution contexts and sessions.
- The run setup loads fixtures, applies ablation arms controlling search and index tooling, and scores model performances on recall and workspace querying [benchmarks/context-retrieval]().

Sources: [benchmarks/context-retrieval/run.go:23-190]()

---

## 7. Web Fetching & Retrieval Helpers

Reasonix provides helpers to fetch web content securely while protecting internal infrastructure from SSRF attacks.

### SSRF Guarded HTTP Transport

- Establishes dial-time inspection of target IP addresses, blocking RFC1918 (private), RFC4193 (unique local IPv6), and link-local addresses such as cloud metadata IPs (`169.254.169.254`) [internal/tool/builtin/workspace.go:91]().

### WebFetch Tool

- Ideal for agents retrieving HTTP-based external documents or APIs subject to strict access control.

Sources: [internal/tool/builtin/workspace.go:91]()

---

## 8. Summary Diagrams: Tool Chain Bridging Natural Language to Code Entities

### 8.1 Tool Invocation to Implementation

Diagram: Tool Chain Code Mapping
```mermaid
graph TD
  NaturalLanguage["User or Model issues command"] --> ToolInvoke["Tool System: Tool.Execute()"]
  ToolInvoke -->|calls| WorkspaceResolve["resolveWorkspaceDir in workspace.go"]
  WorkspaceResolve --> Filesystem["Filesystem operations: Walk, ReadFile"]
  ToolInvoke --> GitCmdInvoke["gitcmd.Command() / worktree.TakeSnapshot()"]
  GitCmdInvoke --> GitCLI["git CLI with hardened config"]
  ToolInvoke --> GlobOp["globTool.Execute()"]
  GlobOp --> GlobWalk["filepath.WalkDir or filepath.Glob"]
  ToolInvoke --> GrepOp["grepTool.Execute()"]
  GrepOp --> GrepWalk["File walk + regex scan"]
  ToolInvoke --> WebFetchOp["WebFetchHandler.Execute()"]
  WebFetchOp --> HTTPClient["ssrfGuardedTransport Dial"]
```
Sources: [internal/frontend/serve/workspace.go:143-159](), [internal/tool/builtin/grep.go:29-196](), [internal/tool/builtin/glob.go:27-193](), [internal/platform/gitcmd/gitcmd.go:1-193]()

### 8.2 Repository & Workspace Resolving

Diagram: Repository and Workspace Flow
```mermaid
graph TD
  WorkspaceDir["Agent Workspace Root"] --> RepoOpen["gitcmd.Open()"]
  RepoOpen --> RepoEnv["Repo.GitDir, CommonDir, WorkTree pinned"]
  RepoEnv --> GitCommand["Repo.Command()"]
  GitCommand --> GitExec["Hardened git subprocess"]
  GitExec --> GitOutput["git output parsed for status, branches"]
  RepoEnv --> CandidateMgmt["worktree.CreateCandidate() & worktree.ApplyPaths()"]
  CandidateMgmt --> Isolation["Isolated worktree execution"]
```
Sources: [internal/platform/gitcmd/repo.go:21-165](), [internal/platform/worktree/candidate.go:81-114](), [internal/platform/worktree/apply_paths.go:59-108]()

---

# References

- Workspace & Path Resolution: `internal/frontend/serve/workspace.go`, `internal/tool/builtin/workspace.go`  
- Grep Tool: `internal/tool/builtin/grep.go`  
- Glob Tool: `internal/tool/builtin/glob.go`  
- Directory Listing: `internal/tool/builtin/workspace.go`, `internal/tool/builtin/gitignore.go`  
- Git Commands and Repo: `internal/platform/gitcmd/gitcmd.go`, `internal/platform/gitcmd/repo.go`  
- Worktree Candidates: `internal/platform/worktree/candidate.go`, `internal/platform/worktree/apply_paths.go`  
- Context Retrieval Benchmark: `benchmarks/context-retrieval/run.go`  
- Web Fetch & SSRF Guard: `internal/tool/builtin/workspace.go`  

---

This leaf page provides the comprehensive technical grounding for Reasonix's search, Git, and navigation tool capabilities fundamental to source code inspection, search, versioning, and retrieval evaluation.

---

# Page: Memory, Skills & Instructions

# Memory, Skills & Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [REASONIX.md](REASONIX.md)
- [docs/SESSION_MEMORY_RETRIEVAL.md](docs/SESSION_MEMORY_RETRIEVAL.md)
- [internal/assembly/boot/migration_backup_effect_test.go](internal/assembly/boot/migration_backup_effect_test.go)
- [internal/assembly/boot/skill_paths_listing_effect_test.go](internal/assembly/boot/skill_paths_listing_effect_test.go)
- [internal/assembly/boot/tool_wiring.go](internal/assembly/boot/tool_wiring.go)
- [internal/base/netclient/dialer_test.go](internal/base/netclient/dialer_test.go)
- [internal/ext/command/slashtool.go](internal/ext/command/slashtool.go)
- [internal/ext/command/slashtool_test.go](internal/ext/command/slashtool_test.go)
- [internal/ext/skill/discover.go](internal/ext/skill/discover.go)
- [internal/ext/skill/paths.go](internal/ext/skill/paths.go)
- [internal/ext/skill/paths_test.go](internal/ext/skill/paths_test.go)
- [internal/ext/skill/rootkey.go](internal/ext/skill/rootkey.go)
- [internal/ext/skill/roots_cost_test.go](internal/ext/skill/roots_cost_test.go)
- [internal/ext/skill/scancache.go](internal/ext/skill/scancache.go)
- [internal/ext/skill/scancache_race_test.go](internal/ext/skill/scancache_race_test.go)
- [internal/ext/skill/scancache_test.go](internal/ext/skill/scancache_test.go)
- [internal/ext/skill/skill.go](internal/ext/skill/skill.go)
- [internal/ext/skill/tools.go](internal/ext/skill/tools.go)
- [internal/session/control/capability.go](internal/session/control/capability.go)
- [internal/session/control/git_push_test.go](internal/session/control/git_push_test.go)
- [internal/session/control/skill.go](internal/session/control/skill.go)
- [internal/session/control/skill_paths_catalog_test.go](internal/session/control/skill_paths_catalog_test.go)
- [internal/state/memory/activation_test.go](internal/state/memory/activation_test.go)
- [internal/state/memory/index_rebuild_audit_test.go](internal/state/memory/index_rebuild_audit_test.go)
- [internal/state/memory/migration_backup.go](internal/state/memory/migration_backup.go)
- [internal/state/memory/migration_backup_test.go](internal/state/memory/migration_backup_test.go)
- [internal/state/memory/pinned_expiry_test.go](internal/state/memory/pinned_expiry_test.go)
- [internal/state/memory/store.go](internal/state/memory/store.go)
- [internal/state/memory/store_archive_index_failure_test.go](internal/state/memory/store_archive_index_failure_test.go)
- [internal/state/memory/store_cross_process_revision_test.go](internal/state/memory/store_cross_process_revision_test.go)
- [internal/state/memory/store_index.go](internal/state/memory/store_index.go)
- [internal/state/memory/store_index_aside_test.go](internal/state/memory/store_index_aside_test.go)
- [internal/state/memory/store_index_error_test.go](internal/state/memory/store_index_error_test.go)
- [internal/state/memory/store_index_faults.go](internal/state/memory/store_index_faults.go)
- [internal/state/memory/store_index_rebuild.go](internal/state/memory/store_index_rebuild.go)
- [internal/state/memory/store_index_rebuild_test.go](internal/state/memory/store_index_rebuild_test.go)
- [internal/state/memory/store_restore_archived_failure_test.go](internal/state/memory/store_restore_archived_failure_test.go)
- [internal/state/memory/store_save_index_failure_test.go](internal/state/memory/store_save_index_failure_test.go)
- [internal/state/memory/store_snapshot_identity.go](internal/state/memory/store_snapshot_identity.go)
- [internal/state/memory/store_v2.go](internal/state/memory/store_v2.go)
- [internal/state/memory/store_v2_rename_fault_test.go](internal/state/memory/store_v2_rename_fault_test.go)
- [internal/state/memory/store_v2_restore_staging.go](internal/state/memory/store_v2_restore_staging.go)
- [internal/state/memory/store_v2_restore_staging_test.go](internal/state/memory/store_v2_restore_staging_test.go)
- [internal/state/memory/store_v2_test.go](internal/state/memory/store_v2_test.go)
- [tools/covergate/baseline.json](tools/covergate/baseline.json)
- [tools/repolint/baseline.json](tools/repolint/baseline.json)
- [tools/repolint/main.go](tools/repolint/main.go)
- [tools/repolint/size.go](tools/repolint/size.go)
- [tools/repolint/size_test.go](tools/repolint/size_test.go)
- [tools/repolint/source.go](tools/repolint/source.go)
- [tools/repolint/source_test.go](tools/repolint/source_test.go)

</details>



## Purpose and Scope

This page provides full technical documentation for Reasonix's memory subsystems, skill management, instruction injection mechanisms, and slash command tooling. It details the layered auto-memory stores (`v1` and `v2`) including activation indexes, persistent revisions, and subject key conflict resolution; the skill store (`internal/ext/skill`) with frontmatter metadata, scoping, and execution modes (`inline` vs `subagent`); the `run_skill` tool protocol; session controller integration; and instruction document injection (`REASONIX.md`, `AGENTS.md`) designed for prompt prefix cache stability.

---

## 1. Hierarchical Document Memory & Instructions

Reasonix resolves standing instructions from Markdown files (`REASONIX.md`, `AGENTS.md`, `CLAUDE.md`, and `*.local.md` variants) by scanning upward from the project root toward the user's home directory [docs/SESSION_MEMORY_RETRIEVAL.md:47-53]().

- **Resolution & Deduplication**: Resolution starts from global user instruction files and walks down through ancestor directories to the workspace root. Files in deeper directories override broader ones, and local variants (`*.local.md`) take precedence over standard files in the same directory. Identical expanded contents are deduplicated [docs/SESSION_MEMORY_RETRIEVAL.md:49-55]().
- **Import Expansion**: Instruction documents can inline other files using standalone `@path` import directives [docs/SESSION_MEMORY_RETRIEVAL.md:57-61](). These imports are recursively expanded up to five levels deep, deduplicated, and strictly confined to the directory owned by the source instruction file [docs/SESSION_MEMORY_RETRIEVAL.md:63-66](). Absolute paths, parent escapes, symlink escapes, unreadable files, and cyclic imports are rejected [docs/SESSION_MEMORY_RETRIEVAL.md:63-66]().
- **Inspection**: The `/memory instructions` command surfaces load precedence, scope, target directory, active imports, and any parsing diagnostics [docs/SESSION_MEMORY_RETRIEVAL.md:68-75]().

### Diagram: Instruction Document Resolution and Natural-to-Code Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["REASONIX.md"]
        B["AGENTS.md"]
        C["REASONIX.local.md"]
        D["ImportDirective:@path"]
    end

    subgraph "CodeEntitySpace_internal_state_memory"
        E["docs.ResolveInstructions"]
        F["instruction.DocumentNames"]
        G["instruction.LocalDocumentNames"]
        H["memory.Store_Compose"]
    end

    A --> E
    B --> E
    C --> E
    D -.-> E
    E --> F
    E --> G
    F --> H
    G --> H
```

Sources: [docs/SESSION_MEMORY_RETRIEVAL.md:47-75]()

---

## 2. Auto-Memory Store (v1 & v2) & Activation Index

The auto-memory store (`internal/state/memory`) persists discrete facts as Markdown files equipped with YAML frontmatter, managed centrally by `Store` [internal/state/memory/store.go:19-33]().

- **Fact Model**: Each `Memory` struct encapsulates an immutable `id`, a monotonic `revision`, timestamps, a kebab-case `name`, human-readable `title` and `description`, classification `Type` (user, feedback, project, reference), `FactScope` (project vs global), `Activation` mode, `Volatility`, and a `subject_key` [internal/state/memory/store.go:78-96](), [docs/SESSION_MEMORY_RETRIEVAL.md:79-90]().
- **Activation & Pinned Budget**: Orthogonal to type and scope, `Activation` can be `relevant` (recall-only via automatic search) or `pinned` (snapshots into the stable system prompt prefix) [docs/SESSION_MEMORY_RETRIEVAL.md:115-119](). Pinned bodies are capped at 1,500 characters, enforced via `Store.validatePinnedBudget` during save operations [internal/state/memory/store_v2.go:160-197]().
- **Subject Key Conflicts**: A `subject_key` (e.g., `project.package_manager`) enforces that one scope holds at most one active value per subject [docs/SESSION_MEMORY_RETRIEVAL.md:88-107](). Saving a second fact under an existing subject increments revisions or rejects conflicting concurrent assignments [internal/state/memory/store_v2.go:158-165](), [docs/SESSION_MEMORY_RETRIEVAL.md:107-108]().
- **Migration & Concurrency**: `Store.MigrateV2` transitions legacy facts to deterministic identities and records backups with version stamps [internal/state/memory/store_v2.go:46-125](). Mutations are synchronized across threads via `memoryStoreMutationMu` [internal/state/memory/store_v2.go:41-52]().

### Diagram: Auto-Memory Store Architecture & Data Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["User_Fact_Note.md"]
    end

    subgraph "CodeEntitySpace_internal_state_memory"
        B["memory.Store_SaveWithOptions"]
        C["memory.Memory_Struct"]
        D["memory.Store_MigrateV2"]
        E["MEMORY.md_Index_File"]
    end

    A --> B
    B --> C
    C --> E
    D --> C
    D --> E
```

Sources: [internal/state/memory/store.go:19-188](), [internal/state/memory/store_v2.go:41-197](), [docs/SESSION_MEMORY_RETRIEVAL.md:77-119]()

---

## 3. Skill Store, Frontmatter & Tooling

The skill subsystem (`internal/ext/skill`) loads invokable playbooks from Markdown files [internal/ext/skill/skill.go:1-8](). 

- **Discovery & Scopes**: Skills are discovered across project, custom, global, and builtin scopes [internal/ext/skill/skill.go:35-44](). Priority flows as `project > custom > global > builtin` [internal/ext/skill/skill.go:35-36]().
- **Execution Modes (`RunAs`)**:
  - `RunInline`: Folds the skill body directly into the active turn context as a tool result [internal/ext/skill/skill.go:46-54]().
  - `RunSubagent`: Spawns an isolated child agent loop with its own reasoning loop, returning only the final distilled answer [internal/ext/skill/skill.go:46-54]().
- **Tool Integration**: The `run_skill` tool (`runSkillTool`) executes dynamic lookups of stored skills [internal/ext/skill/tools.go:49-134](). Subagent skills require explicit `arguments`, support continuation via `continue_from`, and can restrict their active toolset through frontmatter `allowed-tools` or `read-only` flags [internal/ext/skill/skill.go:80-99](), [internal/ext/skill/tools.go:88-134]().

### Diagram: Skill Store and Invocation Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SKILL.md_Playbook"]
    end

    subgraph "CodeEntitySpace_internal_ext_skill"
        B["skill.Store_List"]
        C["skill.Store_Read"]
        D["skill.Skill_Struct"]
        E["skill.RunInvocation"]
    end

    subgraph "ToolExecution_internal_contract_tool"
        F["skill.runSkillTool"]
        G["skill.SubagentRunner"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [internal/ext/skill/skill.go:1-124](), [internal/ext/skill/tools.go:19-134]()

---

## 4. Session Controller, Slash Commands & Catalog Projection

Within the session control layer, skill management and catalog projection are handled by session-bound states.

- **`skillSet` Management**: The session controller maintains a `skillSet` struct tracking enabled skills, the full discoverable catalog, path activation hits, and slash command registration counts [internal/session/control/skill.go:11-75]().
- **Catalog Projection**: Skill listings sent to the model are dynamically recomputed. If path-gating or configuration disables specific skills, placeholder blocks keep prompt tokens lean and prevent stale catalog retention [internal/session/control/skill.go:11-75]().
- **Write Actions**: `CreateSkill` writes new skill Markdown files scoped by project or global paths, instantly updating the underlying live store for subsequent model and CLI turns [internal/session/control/skill.go:164-174]().

Sources: [internal/session/control/skill.go:11-174]()

---

## 5. Instruction Injection, Prefix Stability & Output Styles

- **Prefix Cache Stability**: Reasonix structures its prompt composition (`memory.Compose`) so that the stable portion of standing instructions (`REASONIX.md`, `AGENTS.md`) and pinned background memories remain byte-stable across turns [REASONIX.md:3-5](), [docs/SESSION_MEMORY_RETRIEVAL.md:29-31](). This maximizes DeepSeek and third-party LLM automatic prefix caching [REASONIX.md:25-28]().
- **Output Formats & Guard Rules**: Dynamic recall hits and task constraints are appended at the turn tail rather than mutating the prefix [docs/SESSION_MEMORY_RETRIEVAL.md:83-84](). Strict output style formatting, language matching, and error code representation policies prevent model drift and maintain deterministic protocol compliance [REASONIX.md:49-58]().

Sources: [REASONIX.md:1-58](), [docs/SESSION_MEMORY_RETRIEVAL.md:29-31](), [docs/SESSION_MEMORY_RETRIEVAL.md:127-133]()

---

# Page: Permissions, Approval Modes & Hooks

# Permissions, Approval Modes & Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/blocked_call_refusals.test.ts](desktop/frontend-next/src/i18n/blocked_call_refusals.test.ts)
- [desktop/frontend-next/src/ui/Policy.test.tsx](desktop/frontend-next/src/ui/Policy.test.tsx)
- [desktop/frontend-next/src/ui/Policy.tsx](desktop/frontend-next/src/ui/Policy.tsx)
- [desktop/frontend-next/src/ui/cards/ToolAccess.i18n.test.tsx](desktop/frontend-next/src/ui/cards/ToolAccess.i18n.test.tsx)
- [desktop/frontend-next/src/ui/cards/outcome.ts](desktop/frontend-next/src/ui/cards/outcome.ts)
- [desktop/frontend-next/src/ui/composer-salience.test.tsx](desktop/frontend-next/src/ui/composer-salience.test.tsx)
- [desktop/frontend-next/src/ui/policy.interaction.test.tsx](desktop/frontend-next/src/ui/policy.interaction.test.tsx)
- [desktop/frontend-next/src/ui/policyview.test.ts](desktop/frontend-next/src/ui/policyview.test.ts)
- [desktop/frontend-next/src/ui/policyview.ts](desktop/frontend-next/src/ui/policyview.ts)
- [docs/HOOK_WORKSPACE_INVALIDATION_SECURITY.md](docs/HOOK_WORKSPACE_INVALIDATION_SECURITY.md)
- [internal/assembly/boot/effect_hook_checkpoint_test.go](internal/assembly/boot/effect_hook_checkpoint_test.go)
- [internal/assembly/boot/effect_hook_workspace_mutation_test.go](internal/assembly/boot/effect_hook_workspace_mutation_test.go)
- [internal/assembly/boot/effect_script_test.go](internal/assembly/boot/effect_script_test.go)
- [internal/assembly/boot/pretool_access_test.go](internal/assembly/boot/pretool_access_test.go)
- [internal/contract/event/workspace_mutation.go](internal/contract/event/workspace_mutation.go)
- [internal/contract/tool/invoke.go](internal/contract/tool/invoke.go)
- [internal/frontend/cli/review_target_access_test.go](internal/frontend/cli/review_target_access_test.go)
- [internal/runtime/agent/blocked_call_identity_test.go](internal/runtime/agent/blocked_call_identity_test.go)
- [internal/runtime/agent/execute_batch.go](internal/runtime/agent/execute_batch.go)
- [internal/runtime/agent/execute_one.go](internal/runtime/agent/execute_one.go)
- [internal/runtime/agent/hook_checkpoint_test.go](internal/runtime/agent/hook_checkpoint_test.go)
- [internal/runtime/agent/nested_invoke.go](internal/runtime/agent/nested_invoke.go)
- [internal/runtime/agent/pretool_access.go](internal/runtime/agent/pretool_access.go)
- [internal/runtime/agent/pretool_access_test.go](internal/runtime/agent/pretool_access_test.go)
- [internal/runtime/agent/shell_shape_gates.go](internal/runtime/agent/shell_shape_gates.go)
- [internal/runtime/agent/workspace_hook_mutation_test.go](internal/runtime/agent/workspace_hook_mutation_test.go)
- [internal/runtime/agent/workspace_mutation.go](internal/runtime/agent/workspace_mutation.go)
- [internal/runtime/agent/workspace_mutation_test.go](internal/runtime/agent/workspace_mutation_test.go)
- [internal/session/control/approval.go](internal/session/control/approval.go)
- [internal/session/control/approval_bridge.go](internal/session/control/approval_bridge.go)
- [internal/session/control/approval_orchestration.go](internal/session/control/approval_orchestration.go)
- [internal/session/control/approval_required_human_test.go](internal/session/control/approval_required_human_test.go)
- [internal/session/control/ask_notification.go](internal/session/control/ask_notification.go)
- [internal/session/control/egress_remember.go](internal/session/control/egress_remember.go)
- [internal/session/control/egress_remember_test.go](internal/session/control/egress_remember_test.go)
- [internal/tools/builtin/readfile_nested_test.go](internal/tools/builtin/readfile_nested_test.go)
- [internal/tools/builtin/target_access.go](internal/tools/builtin/target_access.go)
- [internal/tools/builtin/target_access_test.go](internal/tools/builtin/target_access_test.go)
- [internal/tools/script/script.go](internal/tools/script/script.go)

</details>



This page details the implementation of Reasonix's permission control mechanisms, approval modes, egress policies, and lifecycle hooks. It covers the core `permission.Gate` rules and how tool call permissions are enforced, the interactive approval orchestration for controlled tool execution including readonly heuristics, redirect guards, and the integration bridge to frontends. Additionally, it explains the hook lifecycle event system (`PreToolUse`) that allows interception of tool execution.

---

## 1. Permission Gate: Rules and Authorization Policy

The **Permission Gate** (`permission.Gate`) is the primary decisionmaker that governs whether a tool call may proceed, is denied, or requires user approval ("Ask"). The gate derives decisions from a `Policy` containing ordered rules, augmented for interactivity by an `Approver` interface in interactive runs [internal/session/control/approval.go:27-140]().

### 1.1 Policy and Rule Matching

- A call to the gate evaluates the tool invocation against explicit rules, which are parsed from textual forms or policy definitions.
- From arguments, the gate extracts subjects (file paths, targets) for comprehensive rule matching.
- Decisions follow strict precedence: Deny > Ask > Allow > Fallback [internal/session/control/approval.go:115-139]().
- If no explicit matching rule is found, reader tools default to Allow, while writer tools default to the policy's configured fallback mode [internal/session/control/approval.go:115-130]().

Sources:
- [internal/session/control/approval.go:27-140]()

---

## 2. Approval Modes & Headless Gate Construction

Tool permission operates in modes to balance control and convenience, switchable by the user interface:

| Mode       | Description                                                                                      |
|------------|------------------------------------------------------------------------------------------------|
| **Ask**    | Every controlled tool requiring permission pauses for user approval.                           |
| **Auto**   | Automatically approves ordinary cases but still prompts for explicit `ask` or `deny` rules and plan confirmations. |
| **Yolo**   | Skips most permission prompts, continuing below the hood but still enforcing `deny` and plan modes. |
| **DontAsk**| Denies writes/approvals outright without prompting.                                           |
| **ReadOnly**| Denies writes, allows read-only tools without prompting.                                      |

`BuildHeadlessApprovalGate` constructs the non-interactive gate for a given approval mode, ensuring consistency across the top-level executor, task sub-agents, and planner runners [internal/session/control/approval.go:94-140]().

```mermaid
flowchart TD
    Mode["Approval Mode (Ask/Auto/Yolo/DontAsk/ReadOnly)"] --> Build["BuildHeadlessApprovalGate()"]
    Build -->|Yolo| PolicyAllow["policy.Mode = Allow (dynamic bash bypass)"]
    Build -->|Auto| PolicyAuto["policy.Mode = Allow (allow dynamic bash, keep ask rules)"]
    Build -->|Ask| PolicyAsk["policy.Mode = Ask"]
    Build -->|DontAsk / ReadOnly| PolicyDeny["policy.Mode = Deny"]
```

Sources:
- [internal/session/control/approval.go:94-140]()

---

## 3. Approval Orchestration & Controller Bridge

The approval mechanism in Reasonix routes gating decisions to user interfaces and manages state while blocking the agent run loop until decisions arrive [internal/session/control/approval_orchestration.go:20-79]().

### 3.1 Controller Approval API

- `Controller.Approve(id string, allow, session, persist bool)` accepts user decisions: whether to allow a tool call once, for the session, or persistently [internal/session/control/approval_orchestration.go:30-79]().
- The controller tracks pending approval prompts by ID and sends replies to unblock execution [internal/session/control/approval_orchestration.go:57-78]().
- Special plan approval decisions (`RevisePlan`, `StartExecution`, `ExitPlan`) are handled distinctly via `ResolvePlanDecision` [internal/session/control/approval_orchestration.go:83-114]().
- Decision receipts (`NoticeCodeDecisionReceipt`) are emitted to project UI updates and record history [internal/session/control/approval_orchestration.go:117-146]().

### 3.2 Interactive Gate & Approvers Setup

`Controller.EnableInteractiveApproval()` swaps the executor's gate for one that routes approval decisions to the frontend via `ApprovalRequest` events, and configures approvers for sandbox escapes, configuration writes, paid search, plan approvals, and user questions (`Asker`) [internal/session/control/approval_orchestration.go:148-192]().

```mermaid
flowchart TD
    Controller["Controller.EnableInteractiveApproval()"] --> SetGate["c.executor.SetGate(c.newInteractiveGate())"]
    Controller --> SetApprovers["SetSandboxEscapeApprover / SetConfigWriteApprover / SetPaidSearchApprover"]
    Controller --> SetAsker["c.executor.SetAsker(c)"]
```

Sources:
- [internal/session/control/approval_orchestration.go:20-192]()

---

## 4. Pre-tool Access & Lifecycle Hooks (`PreToolUse`)

Before a tool executes, the agent inspects target access rights and runs pre-tool hooks (`PreToolUse`) to validate context and security policy [internal/runtime/agent/pretool_access.go:12-52]().

### 4.1 Execution Guard Flow

- `applyTargetAccess` validates target file accessibility and checks read/write root constraints [internal/runtime/agent/pretool_access.go:12-28]().
- `preToolUse` evaluates registered hooks via `PreToolUse(ctx, permName, permArgs)` [internal/runtime/agent/pretool_access.go:31-52]().
- If a hook blocks execution, a refusal outcome is returned and tool execution is short-circuited [internal/runtime/agent/pretool_access.go:45-50]().

```mermaid
flowchart TD
    ToolInvoke["Execute Tool Call"] --> TargetAccess["Agent.applyTargetAccess()"]
    TargetAccess -->|Denied| Refusal["Return Blocked Outcome"]
    TargetAccess -->|Passed| PreToolUse["Agent.preToolUse() (Hooks)"]
    PreToolUse -->|Blocked by Hook| Refusal
    PreToolUse -->|Passed| ExecuteTool["Finish Tool Execution"]
```

Sources:
- [internal/runtime/agent/pretool_access.go:12-52]()
- [internal/runtime/agent/execute_one.go:106-170]()

---

## 5. Frontend Approval & Policy Surfaces (Studio UI)

The frontend interacts with the kernel's permission system via policy pickers and approval components in the Studio desktop app [desktop/frontend-next/src/ui/Policy.tsx:18-93]().

### 5.1 Policy Component and Approval Modes

- The `Policy` component renders current execution permissions (`ask`, `auto`, `yolo`, `dontAsk`, `readOnly`), allowing users to dynamically toggle tool approval modes [desktop/frontend-next/src/ui/Policy.tsx:27-77]().
- Changes are submitted via `port.setApprovalMode(value)` and update session state asynchronously [desktop/frontend-next/src/ui/Policy.tsx:29-36]().
- High-risk modes such as `yolo` present explicit visual warnings to prevent accidental over-privileging [desktop/frontend-next/src/ui/Policy.tsx:48-69]().

```mermaid
flowchart TD
    UserAction["User Selects Approval Mode in UI"] --> PolicyComponent["Policy.tsx: apply(value)"]
    PolicyComponent --> PortCall["agentPort.setApprovalMode(value)"]
    PortCall --> KernelUpdate["Controller / Kernel Updates Mode & Gate"]
    KernelUpdate --> UIState["Refresh UI Status & Render"]
```

Sources:
- [desktop/frontend-next/src/ui/Policy.tsx:18-93]()
- [desktop/frontend-next/src/ui/composer-salience.test.tsx:1-134]()

---

# Summary & Code Entity Mapping

| Natural Language Concept | Code Entity / File | Role |
|--------------------------|---------------------|------|
| Permission Gate | `permission.Gate` in [internal/session/control/approval.go]() | Evaluates rules and permission fallback logic. |
| Headless Approval Gate | `BuildHeadlessApprovalGate` in [internal/session/control/approval.go]() | Builds non-interactive gates based on CLI mode. |
| Approval Orchestration | `Controller` in [internal/session/control/approval_orchestration.go]() | Manages pending prompts, `Approve()`, and decision receipts. |
| Pre-tool Access & Hooks | `preToolUse` in [internal/runtime/agent/pretool_access.go]() | Validates target files and runs `PreToolUse` extension hooks. |
| Policy UI Component | `Policy` in [desktop/frontend-next/src/ui/Policy.tsx]() | Frontend permission selector and approval mode management. |

### Diagram 1: Natural Language "Approval Bridge" to Code Entities

```mermaid
flowchart TD
    NL["Natural Language: Approval Bridge & Controller"]
    NL --> Ctrl["Controller struct in internal/session/control"]
    Ctrl --> AppMgr["approvalManager struct"]
    AppMgr --> Pending["approvals map[string]pendingApproval"]
    Ctrl --> GateApprover["gateApprover implementation"]
    Ctrl --> EmitEvent["sink.Emit(event.Event) -> SSE / UI"]
```

### Diagram 2: Natural Language "Frontend Policy Control" to Code Entities

```mermaid
flowchart TD
    NL2["Natural Language: Policy Selector UI"]
    NL2 --> UIComp["Policy component in desktop/frontend-next/src/ui/Policy.tsx"]
    UIComp --> PortInf["AgentPort interface / MockPort"]
    PortInf --> KernelAPI["Kernel setApprovalMode API endpoint"]
    KernelAPI --> GateReset["Re-build permission.Gate & update session status"]
```

Sources:
- [internal/session/control/approval.go:27-140]()
- [internal/session/control/approval_orchestration.go:20-192]()
- [internal/runtime/agent/pretool_access.go:12-52]()
- [desktop/frontend-next/src/ui/Policy.tsx:18-93]()

---

# Page: LSP & Platform Capabilities

# LSP & Platform Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/perf/start.mjs](desktop/frontend-next/perf/start.mjs)
- [desktop/frontend-next/src/ui/OpenWithMenu.interaction.test.tsx](desktop/frontend-next/src/ui/OpenWithMenu.interaction.test.tsx)
- [desktop/frontend-next/src/ui/OpenWithMenu.tsx](desktop/frontend-next/src/ui/OpenWithMenu.tsx)
- [desktop/frontend-next/src/ui/WorkbenchLauncher.tsx](desktop/frontend-next/src/ui/WorkbenchLauncher.tsx)
- [desktop/frontend-next/src/ui/WorkbenchPanel.test.tsx](desktop/frontend-next/src/ui/WorkbenchPanel.test.tsx)
- [desktop/frontend-next/src/ui/WorkbenchPanel.tsx](desktop/frontend-next/src/ui/WorkbenchPanel.tsx)
- [desktop/frontend-next/src/ui/WorkspaceReveal.tsx](desktop/frontend-next/src/ui/WorkspaceReveal.tsx)
- [desktop/frontend-next/src/ui/browser-missed-read.interaction.test.tsx](desktop/frontend-next/src/ui/browser-missed-read.interaction.test.tsx)
- [desktop/frontend-next/src/ui/browser-navigation.interaction.test.tsx](desktop/frontend-next/src/ui/browser-navigation.interaction.test.tsx)
- [desktop/frontend-next/src/ui/browser-open.test.ts](desktop/frontend-next/src/ui/browser-open.test.ts)
- [desktop/frontend-next/src/ui/browser_open.ts](desktop/frontend-next/src/ui/browser_open.ts)
- [desktop/frontend-next/src/ui/linkpage.test.tsx](desktop/frontend-next/src/ui/linkpage.test.tsx)
- [desktop/frontend-next/src/ui/links.test.tsx](desktop/frontend-next/src/ui/links.test.tsx)
- [desktop/frontend-next/src/ui/links.ts](desktop/frontend-next/src/ui/links.ts)
- [desktop/frontend-next/src/ui/openwith_label.ts](desktop/frontend-next/src/ui/openwith_label.ts)
- [desktop/frontend-next/src/ui/panetypes.ts](desktop/frontend-next/src/ui/panetypes.ts)
- [desktop/frontend-next/src/ui/useBrowserSelection.ts](desktop/frontend-next/src/ui/useBrowserSelection.ts)
- [desktop/frontend-next/src/ui/useColumnOpening.ts](desktop/frontend-next/src/ui/useColumnOpening.ts)
- [desktop/frontend-next/src/ui/useHtmlPreview.ts](desktop/frontend-next/src/ui/useHtmlPreview.ts)
- [desktop/frontend-next/src/ui/useTabClose.ts](desktop/frontend-next/src/ui/useTabClose.ts)
- [desktop/frontend-next/src/ui/workbench-browser-races.interaction.test.tsx](desktop/frontend-next/src/ui/workbench-browser-races.interaction.test.tsx)
- [desktop/frontend-next/src/ui/workbench-browser-reuse.interaction.test.tsx](desktop/frontend-next/src/ui/workbench-browser-reuse.interaction.test.tsx)
- [desktop/frontend-next/src/ui/workbench-files-request.interaction.test.tsx](desktop/frontend-next/src/ui/workbench-files-request.interaction.test.tsx)
- [desktop/frontend-next/src/ui/workbench-tab-menu.interaction.test.tsx](desktop/frontend-next/src/ui/workbench-tab-menu.interaction.test.tsx)
- [desktop/frontend-next/src/ui/workbench_tabs.ts](desktop/frontend-next/src/ui/workbench_tabs.ts)
- [desktop/frontend-next/src/ui/workspace-open-with.interaction.test.tsx](desktop/frontend-next/src/ui/workspace-open-with.interaction.test.tsx)
- [desktop/frontend-next/src/ui/workspace-reveal.interaction.test.tsx](desktop/frontend-next/src/ui/workspace-reveal.interaction.test.tsx)
- [internal/frontend/serve/browser_open.go](internal/frontend/serve/browser_open.go)
- [internal/frontend/serve/browser_open_test.go](internal/frontend/serve/browser_open_test.go)
- [internal/platform/openwith/openwith.go](internal/platform/openwith/openwith.go)
- [internal/platform/openwith/openwith_test.go](internal/platform/openwith/openwith_test.go)
- [release-notes/studio/unreleased/14627-openwith-says-why.md](release-notes/studio/unreleased/14627-openwith-says-why.md)

</details>



This page details the implementation and integration of Language Server Protocol (LSP) features alongside various platform-specific capabilities within the Reasonix codebase. It covers internal platform and LSP manager and diagnostics, browser automation, computer-use helpers, notifications, and editor/open-with and clipboard integrations. This component plays a key role in augmenting the agent's intelligence with IDE-like interactions and automating user interface controls in the desktop environment.

---

## 1. Internal Platform & LSP Manager and Diagnostics

The LSP subsystem is designed to enable the agent to interact with language servers efficiently and robustly without bundling bulky language binaries. It dynamically spawns and manages language servers based on file types and extensions configured in the system. Diagnostics information such as errors and warnings is collected and served through dedicated tools.

### Key Components

- **LSP Manager**: Manages multiple language servers keyed by file extensions and launch specifications. It spawns/attaches clients lazily, ensuring a single persistent server per language when possible [internal/lsp/manager.go:20-42]().

- **LSP Client**: Handles interaction with a specific language server process. It manages server initialization, document synchronization (`didOpen`, `didChange`), diagnostics subscription (`textDocument/publishDiagnostics`), and queries such as definitions or references [internal/lsp/client.go:24-35]().

- **Diagnostics Caching**: The client keeps a cache of diagnostics keyed by document URI. Diagnostics are parsed, formatted, and made available to the agent environment for diagnostics tooling [internal/lsp/client.go:115-135](), [internal/lsp/results.go:95-115]().

- **JSON-RPC 2.0 Transport**: Implements the framing (Content-Length headers) and message passing over subprocess I/O interfaces reliably, including concurrency-safe request/response matching [internal/lsp/jsonrpc.go:42-193]().

### Data Flow: Natural Language to LSP Tool Execution

Title: LSP Tool Execution Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["agent.Agent.Run()"] -- "Invokes Tool" --> B["lsp_definition"]
    end

    subgraph "CodeEntitySpace"
        B -- "Calls" --> C["internal/lsp.Manager.prepare()"]
        C -- "Spawns/Retrieves" --> D["internal/lsp.client.startClient()"]
        D -- "Triggers" --> E["internal/lsp.client.initialize()"]
        E -- "Negotiates" --> F["PositionEncoding"]
        B -- "Executes" --> G["internal/lsp.client.query()"]
        G -- "Sends JSON-RPC" --> H["textDocument/definition"]
        H -- "Transport" --> I["internal/lsp.conn.writeMsg()"]
        I -- "Subprocess" --> J["External Language Server"]
    end

    J -- "Result" --> K["internal/lsp.parseLocations()"]
    K -- "Formatted Text" --> L["Tool Result"]
    L -- "Observation" --> A
```
Sources: `internal/lsp/manager.go:20-42`, `internal/lsp/client.go:24-80`, `internal/lsp/jsonrpc.go:42-104`, `internal/lsp/results.go:9-41`.

---

## 2. Client Document Synchronization & Diagnostic Tracking

The `client` struct maintains the stateful, incremental sync of file documents with language servers:

- **Initialization Handshake** negotiates capabilities, including `positionEncodings` (UTF-8 or UTF-16) and diagnostics support [internal/lsp/client.go:82-95]().

- **Document State Tracking** is done via a `docState` struct that caches modification time and file size for each open document. The client uses this cache to detect changes requiring incremental `didChange` notifications, thus keeping the server’s view consistent with the editor or workspace state [internal/lsp/client.go:152-187]().

- **Diagnostics Handling** occurs through receiving `textDocument/publishDiagnostics` notifications asynchronously, updating the `diags` cache keyed by URI. This enables instant lookup of current diagnostics when requested by an agent tool [internal/lsp/client.go:115-135]().

- **Retry Logic for Changed Content**: If the server replies with error code `-32801` ("ContentModified"), indicating it is busy re-indexing, client retries the request after a delay to ensure stable results [internal/lsp/client.go:222-240]().

### Document State Sync Logic

Title: Document State Sync Logic
```mermaid
graph LR
    subgraph "InternalState"
        DS["internal/lsp.docState"]
    end
    
    subgraph "SyncLogic"
        ES["internal/lsp.client.ensureSynced()"] -- "os.Stat()" --> DISK["FileSystem"]
        ES -- "Compare with" --> DS
        ES -- "Mismatch triggers" --> DC["textDocument/didChange"]
        DC -- "Updates" --> DS
    end
```
Sources: `internal/lsp/client.go:18-22`, `internal/lsp/client.go:152-187`.

---

## 3. JSON-RPC 2.0 Connection and Message Framing

Communication with LSP servers is established over stdio pipes with JSON-RPC 2.0 framing, respecting content-length headers.

- **Message Framing**: Messages are framed with `Content-Length` headers; the client reads the headers to size and deserialize each frame fully before processing [internal/lsp/jsonrpc.go:171-193]().

- **Connection Management** includes a read loop which demultiplexes incoming messages into Notifications, Requests (from server), and Responses (to client-initiated requests) [internal/lsp/jsonrpc.go:128-158]().

- **Call Management**: `call` method generates unique request IDs, waits for matching response, and manages concurrency-safe maps of pending calls [internal/lsp/jsonrpc.go:77-104]().

Sources: `internal/lsp/jsonrpc.go:42-193`.

---

## 4. Position Encoding and Symbol Location

LSP positional data uses zero-based line and character offsets, but clients send 1-based lines and promise support for UTF-8 or UTF-16 encoding.

- The client negotiates preferred **position encoding** during handshake and encodes query parameters accordingly. If UTF-8 is supported, byte offsets count; otherwise UTF-16 code units are used as per LSP spec [internal/lsp/client.go:102-110]().

- The `encodeChar` helper abstracts this calculation and ensures robust index translation especially for multibyte characters like emojis [internal/lsp/position.go:68-73]().

Sources: `internal/lsp/client.go:102-110`, `internal/lsp/position.go:68-73`.

---

## 5. Result Parsing and Formatting

To accommodate the polymorphic and complex LSP response types:

- **`parseLocations`** handles `Location`, `Location[]`, and `LocationLink[]` returns from tools like `textDocument/definition` or `references` [internal/lsp/results.go:11-41]().
  
- **`parseHover`** extracts clean code/documentation snippets from `Hover` responses, unifying various shaped content into strings for the LLM [internal/lsp/results.go:45-53]().
  
- **Diagnostics Formatting** transforms raw diagnostic objects into human-readable text, including severity, source, code, and annotations on lines [internal/lsp/results.go:95-115]().

Sources: `internal/lsp/results.go:9-115`.

---

## 6. Git Integration for Workspace Context

The platform integrates with Git repositories for workspace management and best_of_n candidate creation:

- **`gitcmd.Repo`** provides identity and command wrappers for running Git commands in the workspace context with hardened flags and environment isolation [internal/platform/gitcmd/repo.go:17-164]().

- The **best_of_n tool** uses multiple detached worktrees via Git to run parallel candidate attempts safely without disturbing the working workspace [internal/runtime/bestof/bestof.go:6-185]().

- **Boot Assembly** sets candidate approval and runner functions for unattended kernel attempts, managed through the control.Controller approval modes [internal/assembly/boot/bestof.go:20-160]().

Sources: `internal/platform/gitcmd/repo.go:17-164`, `internal/runtime/bestof/bestof.go:6-185`, `internal/assembly/boot/bestof.go:20-161`.

---

## 7. Browser Automation and Live Tests

A headless browser automation feature enables scripted agent-driven UI interactions tested end-to-end:

- The live test script in `desktop/electron/test/browser_live.js` runs a real Electron BrowserWindow instance, loading pages, interacting by filling inputs, clicking buttons, and checking DOM changes.

- The scripted model guides the sequence of browser actions (open URL, fill name, click greet button), while the test validates DOM states like greetings and tab management [desktop/electron/test/browser_live.js:1-119]().

- This capability is bridged into the workbench UI where browser tabs are rendered beside conversation panes, allowing seamless side-by-side interactions [desktop/frontend-next/src/ui/PaneNav.tsx:1-58]().

### Data Flow: Natural Language to Browser Automation & UI Integration

Title: Browser Automation Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["Agent request to automate browser"] -- "Uses browser_act tool" --> BA["Browser Automation"]
    end

    subgraph "CodeEntitySpace"
        BA -- "Commands built by" --> SM["scriptedModel() desktop/electron/test/livekit.js"]
        SM -- "Issues" --> BR["browser_act steps in browser_live.js"]
        BR -- "Performs" --> BW["Electron BrowserWindow (settledWindow)"]
        BW -- "Renders page and tabs" --> PN["PaneNav component showing browser tabs"]
    end
```
Sources: `desktop/electron/test/browser_live.js:1-119`, `desktop/frontend-next/src/ui/PaneNav.tsx:1-59`, `desktop/electron/test/livekit.js:1-103`.

---

## 8. Computer-Use Helpers (Accessibility & Keyboard Injection)

On macOS, the computer-helper Swift sources implement fine-grained accessibility API helpers for UI element referencing:

- The **`RefTable`** assigns persistent references to accessibility elements (AXUIElement), ensuring repeatable commands use stable handles [desktop/computer-helper/Sources/Accessibility.swift:7-137]().

- Accessibility snapshots gather hierarchical UI trees with roles, titles, and values, bridging them to JSON that the agent's model can inspect and manipulate [desktop/computer-helper/Sources/Accessibility.swift:88-140]().

- **Keyboard helpers** simulate keyboard input and chords using low-level CGEvent APIs, isolating typing input to a targeted process rather than the frontmost UI [desktop/computer-helper/Sources/Keyboard.swift:6-96]().

- These helpers require macOS accessibility permissions and may raise specific `Failure` errors if unavailable [desktop/computer-helper/Sources/Permissions.swift]().

Sources: `desktop/computer-helper/Sources/Accessibility.swift:7-140`, `desktop/computer-helper/Sources/Keyboard.swift:6-96`.

---

## 9. Editor / Open-With & Workspace Reveal Integrations

The platform integrates closely with host operating systems to expose workspace management, file reveal capabilities, and external IDE/editor integration via the `openwith` package and frontend components.

- **`openwith.List` and `openwith.Open`**: Discover installed IDEs, terminal emulators, and file managers on Linux, macOS, and Windows. It checks executable availability on `PATH`, standard application directories, or app bundles while enforcing security constraints (e.g., rejecting programs residing within the project directory itself to avoid arbitrary code execution via malicious repositories) [internal/platform/openwith/openwith.go:64-133]().
- **`WorkspaceReveal` Component**: Renders context actions for revealing workspace directories in file managers or opening them using available external targets (`vscode`, `cursor`, `idea`, `terminal`, etc.) by invoking hub ports [desktop/frontend-next/src/ui/WorkspaceReveal.tsx:8-60]().

Sources: `internal/platform/openwith/openwith.go:64-133`, `desktop/frontend-next/src/ui/WorkspaceReveal.tsx:8-60`.

---

## Summary

This platform leverages a multi-faceted approach combining:

- Language Server management for IDE-like code intelligence,
- Detailed diagnostics reporting,
- Workspace Git integration for concurrency-safe candidate evaluation,
- Browser automation with end-to-end UI testing,
- Deep macOS accessibility and keyboard input helpers,
- External editor launching and workspace reveal platform bindings,

to provide a sophisticated environment where the Reasonix agent can perform code retrieval, navigation, editing, external interface automation, and user assistance in a seamless and extensible way.

---

# References

- `internal/lsp/manager.go` [20-42]()
- `internal/lsp/client.go` [24-35](), [82-95](), [115-135](), [152-187](), [222-240]()
- `internal/lsp/jsonrpc.go` [42-193]()
- `internal/lsp/results.go` [9-115]()
- `internal/lsp/position.go` [68-73]()
- `internal/platform/gitcmd/repo.go` [17-164]()
- `internal/runtime/bestof/bestof.go` [6-185]()
- `internal/assembly/boot/bestof.go` [20-161]()
- `desktop/electron/test/browser_live.js` [1-119]()
- `desktop/electron/test/livekit.js` [1-103]()
- `desktop/frontend-next/src/ui/PaneNav.tsx` [1-59]()
- `desktop/computer-helper/Sources/Accessibility.swift` [7-140]()
- `desktop/computer-helper/Sources/Keyboard.swift` [6-96]()
- `internal/platform/openwith/openwith.go` [64-133]()
- `desktop/frontend-next/src/ui/WorkspaceReveal.tsx` [8-60]()

---

# Page: CLI & Terminal User Interface

# CLI & Terminal User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CLI.md](docs/CLI.md)
- [docs/CLI.zh-CN.md](docs/CLI.zh-CN.md)
- [docs/CONFIG_PATHS.md](docs/CONFIG_PATHS.md)
- [internal/assembly/boot/effect_default_posture_test.go](internal/assembly/boot/effect_default_posture_test.go)
- [internal/frontend/cli/cli.go](internal/frontend/cli/cli.go)
- [internal/frontend/cli/cli_flags_test.go](internal/frontend/cli/cli_flags_test.go)
- [internal/frontend/cli/run_flags.go](internal/frontend/cli/run_flags.go)
- [internal/frontend/cli/run_output.go](internal/frontend/cli/run_output.go)
- [internal/frontend/cli/run_sink.go](internal/frontend/cli/run_sink.go)
- [internal/frontend/cli/run_stream_contract_test.go](internal/frontend/cli/run_stream_contract_test.go)
- [internal/frontend/cli/run_untrusted_folder_test.go](internal/frontend/cli/run_untrusted_folder_test.go)
- [internal/frontend/cli/run_verdict.go](internal/frontend/cli/run_verdict.go)
- [internal/frontend/cli/run_verdict_test.go](internal/frontend/cli/run_verdict_test.go)
- [internal/frontend/cli/shell_completion.go](internal/frontend/cli/shell_completion.go)
- [internal/frontend/cli/tui_command.go](internal/frontend/cli/tui_command.go)
- [internal/frontend/cli/tui_flags.go](internal/frontend/cli/tui_flags.go)
- [internal/safety/permission/verdict_test.go](internal/safety/permission/verdict_test.go)

</details>



The CLI and Terminal User Interface (TUI) serve as the primary interactive entry points for the Reasonix Go kernel. The system is designed to be **config-driven**, where providers, tools, and UI behaviors are resolved from configuration files rather than being hardcoded [internal/frontend/cli/cli.go:1-211](). This enables flexible routing of commands and layered UI modes, including a fully interactive Bubbletea-based chat interface [internal/frontend/cli/tui_command.go:29-37]().

This page provides a high-level architectural overview of command routing, the Bubbletea TUI model, completion systems, and rendering layers. For deeper technical details, refer to the child pages:

- [CLI Commands](#4.1) — All CLI entry points and routing in `Run()` [internal/frontend/cli/cli.go:47-51]().
- [Chat TUI (Bubbletea)](#4.2) — Bubbletea program model, update loop, input handling, and state management [internal/frontend/cli/tui_command.go:123-137]().
- [Autocomplete, Slash Commands & i18n](#4.3) — TUI completion engines, slash catalog, and internationalization [internal/frontend/cli/shell_completion.go:1-35]().
- [Terminal Rendering & Theme](#4.4) — Markdown rendering, diff views, and theme utilities for the terminal [internal/frontend/cli/cli.go:103]().

---

## CLI Command Hierarchy

The CLI entry point is the function `Run` (and its variant `RunWithBuildInfo`) which takes command-line arguments and the build version, and routes control based on the provided subcommand [internal/frontend/cli/cli.go:47-55](). It uses `spf13/pflag` and the built-in `flag` package to parse flags [internal/frontend/cli/cli.go:12-38](). Early initialization includes configuration loading and language detection so command output respects user locale preferences [internal/frontend/cli/cli.go:62-77]().

The routing dispatches commands such as `run`, `serve`, `tui/chat`, `setup`, `acp`, `mcp`, `plugin`, `subagent`, `doctor`, `task`, `remote`, `upgrade`, and session catalog commands [internal/frontend/cli/cli.go:90-156](). Each case invokes a dedicated runner function or module, or falls back to usage instructions for unrecognized commands [internal/frontend/cli/cli.go:159-163]().

### CLI Subcommand Routing & Initialization Bridge

```mermaid
graph TD
    UserInput[""User Input / CLI Args""] -->|""invokes""| CLIRun[""cli.Run(args []string, version string)""]
    CLIRun --> ChatTUI[""Interactive TUI/Chat: runTUI(rest, version)""]
    CLIRun --> AgentRun[""Agent Run: runAgent(rest, version)""]
    CLIRun --> ServeHub[""Serve Hub: runServe(rest, version)""]
    CLIRun --> Setup[""Configuration Setup: setupConfig(rest)""]
    CLIRun --> ACP[""ACP Protocol: acpCommand(rest, version)""]
    CLIRun --> MCP[""MCP Server: mcpCommand(rest)""]
    CLIRun --> Plugin[""Plugin CLI: pluginCommand(rest)""]
    CLIRun --> Subagent[""Sub-agent Runner: subagentCommand(rest)""]
    CLIRun --> Doctor[""Doctor Command: doctorCommand(rest, version)""]
    CLIRun --> Task[""Task Command: taskCommand(rest)""]
    CLIRun --> Remote[""Remote Command: remoteCommand(rest, version)""]
    CLIRun --> Upgrade[""Upgrade Command: upgradeCommand(rest, version)""]
    CLIRun --> SessionCatalog[""Session / Catalog Commands""]
```

For details, see [CLI Commands](#4.1).

Sources: `[internal/frontend/cli/cli.go:47-165]()`, `[docs/CLI.md:1-147]()`, `[docs/CLI.zh-CN.md:1-215]()`

---

## Bubbletea TUI Architecture

Reasonix’s interactive terminal UI uses the Bubbletea framework to implement a reactive model-view-update pattern [internal/frontend/cli/tui_command.go:123-137](). The core Bubbletea program manages the conversation transcript, user input text composer, completion menus, approval selections, and auxiliary panels [internal/frontend/cli/tui_command.go:123-137](). It manages streaming event updates from the Reasonix kernel asynchronously via a broadcaster hub and local client connection [internal/frontend/cli/tui_command.go:84-124]().

### Key Bubbletea TUI Data Flow and State Architecture

```mermaid
graph LR
    NLSpace[""Natural Language Space: LLM Output Stream""] --> EventDTO[""Kernel Event DTO: event.Event struct""]
    EventDTO --> TUIIngest[""chatTUI.ingestEvent(e event.Event)""]
    TUIIngest -->|""Residues reasoning""| ReasoningBuilder[""chatTUI.reasoning *strings.Builder""]
    TUIIngest -->|""Accumulated answer""| PendingBuilder[""chatTUI.pending *strings.Builder""]
    ReasoningBuilder & PendingBuilder -->|""On turn complete""| TranscriptCommit[""chatTUI.commitPending() commits to Transcript""]
    TranscriptCommit --> UIUpdate[""Bubbletea model refreshes views""]
    UIUpdate --> User[""Terminal screen & input composer""]
```

The TUI supports both a full-screen alternate terminal screen mode and an inline terminal scrollback mode suitable for limited environments [internal/frontend/cli/tui_command.go:130](). Incoming kernel events update partial streams of thoughts, answers, or tool results before final commitment [internal/frontend/cli/tui_command.go:89-137]().

For details, see [Chat TUI (Bubbletea)](#4.2).

Sources: `[internal/frontend/cli/tui_command.go:29-144]`, `[docs/CLI.md:22-42]()`

---

## Autocomplete, Slash Commands & i18n

Reasonix provides an integrated completion engine that offers:

- Slash commands with argument catalogs and fuzzy matching [internal/frontend/cli/shell_completion.go:36-77]().
- Structured prompt argument completions for files, tasks, and MCP resources [internal/frontend/cli/shell_completion.go:48-85]().
- `@-references` resolving to files or MCP entities.
- Internationalization of user-facing UI strings across locales with drift-guard tests ensuring catalog completeness [internal/frontend/cli/cli.go:64-77]().

For details, see [Autocomplete, Slash Commands & i18n](#4.3).

Sources: `[internal/frontend/cli/shell_completion.go:1-143]()`, `[docs/CONFIG_PATHS.md:85-86]()`

---

## Terminal Rendering & Theme

Rendering for the terminal UI is performed by a multi-layer pipeline that converts kernel-provided markdown, diffs, and tool output into enriched terminal blocks [internal/frontend/cli/cli.go:102-104](). Key features include:

- Markdown node rendering with cached wrap widths [internal/frontend/cli/run_sink.go:41-48]().
- Diff views with colorized line diffs, plus support for external diff formatters like `delta` [docs/CLI.md:142-145]().
- Status lines presenting live turn tokens, model name, and execution effort modes [docs/CLI.md:29-32]().
- Theme configuration loaded from global settings and applied to TTY outputs [internal/frontend/cli/cli.go:100-104]().

For details, see [Terminal Rendering & Theme](#4.4).

Sources: `[internal/frontend/cli/cli.go:100-104]()`, `[internal/frontend/cli/run_sink.go:35-53]()`, `[docs/CLI.md:141-152]()`

---

## Child Pages

This page is a high-level parent overview for the CLI & TUI subsystem. More detailed coverage is available in the following child pages:

| Child Page | Description |
|---|---|
| [CLI Commands](#4.1) | CLI subcommand routing, flags, output modes, completions, trusted-folder gating, and session resume. |
| [Chat TUI (Bubbletea)](#4.2) | Bubbletea terminal UI program model, update loop, input, modal pickers, vi mode, and MCP panel. |
| [Autocomplete, Slash Commands & i18n](#4.3) | TUI completion engine internals, slash command catalog, @-references, and i18n catalog management. |
| [Terminal Rendering & Theme](#4.4) | Internal terminal markdown renderer, diff formatter, theme tokens, CJK width handling, and text policy. |

---

# Summary Diagrams Bridging Natural Language - Code Entity Space

### 1. CLI Command Flow Bridge

```mermaid
graph TD
    CLIArgs[""CLI Args from User""] --> RunFunc[""cli.Run(args, version)""]
    RunFunc --> |""Routes""| Subcommands{""Subcommand?"}
    Subcommands --> |""'' (empty)""| TUIStart[""runTUI(rest, version) → Bubbletea TUI start""]
    Subcommands --> |""run""| AgentRun[""runAgent(rest, version)""]
    Subcommands --> |""serve""| ServeRun[""runServe(rest, version)""]
    Subcommands --> |""setup""| SetupCfg[""setupConfig(rest)""]
    Subcommands --> |""acp""| ACPRun[""acpCommand(rest, version)""]
    Subcommands --> |""plugin""| PluginRun[""pluginCommand(rest)""]
    Subcommands --> |""doctor""| DoctorRun[""doctorCommand(rest, version)""]
    Subcommands --> |""upgrade""| UpgradeRun[""upgradeCommand(rest, version)""]
```

### 2. TUI Event & Input Processing Flow

```mermaid
graph LR
    KernelEvents[""Kernel emits event.Event DTOs""] --> TUIIngest[""chatTUI.ingestEvent(event.Event)""]
    TUIIngest --> ReasoningState[""In-progress reasoning (strings.Builder)""]
    TUIIngest --> AnswerState[""In-progress answer (strings.Builder)""]
    ReasoningState & AnswerState --> TurnComplete[""On turn complete → commitPending()""]
    TurnComplete --> TranscriptStore[""Update Transcript (chatTUI.Transcript)""]
    TranscriptStore --> BubbleTeaModel[""Bubbletea Model state (model struct)""]
    BubbleTeaModel --> UserDisplay[""Terminal display (viewport, composer)""]
    UserInput[""User keyboard input""] --> BubbleTeaModel
    BubbleTeaModel --> KernelSubmit[""client.Submit(ctx, user text)""]
```

Sources:
- `[internal/frontend/cli/cli.go:47-165]()`
- `[internal/frontend/cli/tui_command.go:29-144]()`
- `[internal/frontend/cli/shell_completion.go:1-143]()`
- `[internal/frontend/cli/run_sink.go:35-74]()`
- `[docs/CLI.md:1-147]()`

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/reasonix-studio-host/deps_test.go](cmd/reasonix-studio-host/deps_test.go)
- [docs/CLI.md](docs/CLI.md)
- [docs/CLI.zh-CN.md](docs/CLI.zh-CN.md)
- [docs/CONFIG_PATHS.md](docs/CONFIG_PATHS.md)
- [internal/assembly/boot/effect_default_posture_test.go](internal/assembly/boot/effect_default_posture_test.go)
- [internal/assembly/boot/effect_plugin_prompt_inventory_test.go](internal/assembly/boot/effect_plugin_prompt_inventory_test.go)
- [internal/ext/installsource/local_mcp_size_test.go](internal/ext/installsource/local_mcp_size_test.go)
- [internal/ext/installsource/local_mcp_size_unix_test.go](internal/ext/installsource/local_mcp_size_unix_test.go)
- [internal/ext/installsource/read_bounded.go](internal/ext/installsource/read_bounded.go)
- [internal/ext/pluginpkg/agent_directories.go](internal/ext/pluginpkg/agent_directories.go)
- [internal/ext/pluginpkg/describe.go](internal/ext/pluginpkg/describe.go)
- [internal/ext/pluginpkg/describe_agents_test.go](internal/ext/pluginpkg/describe_agents_test.go)
- [internal/ext/pluginpkg/describe_prompts_test.go](internal/ext/pluginpkg/describe_prompts_test.go)
- [internal/ext/pluginpkg/manifest_v1_test.go](internal/ext/pluginpkg/manifest_v1_test.go)
- [internal/ext/pluginpkg/profile_sources.go](internal/ext/pluginpkg/profile_sources.go)
- [internal/ext/pluginpkg/profile_sources_test.go](internal/ext/pluginpkg/profile_sources_test.go)
- [internal/ext/skill/delivery_frontmatter.go](internal/ext/skill/delivery_frontmatter.go)
- [internal/ext/skill/plugin_warnings.go](internal/ext/skill/plugin_warnings.go)
- [internal/ext/skill/plugin_warnings_test.go](internal/ext/skill/plugin_warnings_test.go)
- [internal/ext/skill/plugin_warnings_unix_test.go](internal/ext/skill/plugin_warnings_unix_test.go)
- [internal/ext/skill/profile_entry_neighbors_test.go](internal/ext/skill/profile_entry_neighbors_test.go)
- [internal/frontend/cli/build_options.go](internal/frontend/cli/build_options.go)
- [internal/frontend/cli/build_options_feedback_test.go](internal/frontend/cli/build_options_feedback_test.go)
- [internal/frontend/cli/cli.go](internal/frontend/cli/cli.go)
- [internal/frontend/cli/cli_flags_test.go](internal/frontend/cli/cli_flags_test.go)
- [internal/frontend/cli/cli_test.go](internal/frontend/cli/cli_test.go)
- [internal/frontend/cli/plugin.go](internal/frontend/cli/plugin.go)
- [internal/frontend/cli/plugin_agent_roots_test.go](internal/frontend/cli/plugin_agent_roots_test.go)
- [internal/frontend/cli/plugin_prompt_invocations_test.go](internal/frontend/cli/plugin_prompt_invocations_test.go)
- [internal/frontend/cli/plugin_v1_test.go](internal/frontend/cli/plugin_v1_test.go)
- [internal/frontend/cli/run_flags.go](internal/frontend/cli/run_flags.go)
- [internal/frontend/cli/run_output.go](internal/frontend/cli/run_output.go)
- [internal/frontend/cli/run_sink.go](internal/frontend/cli/run_sink.go)
- [internal/frontend/cli/run_stream_contract_test.go](internal/frontend/cli/run_stream_contract_test.go)
- [internal/frontend/cli/run_untrusted_folder_test.go](internal/frontend/cli/run_untrusted_folder_test.go)
- [internal/frontend/cli/run_verdict.go](internal/frontend/cli/run_verdict.go)
- [internal/frontend/cli/run_verdict_test.go](internal/frontend/cli/run_verdict_test.go)
- [internal/frontend/cli/serve_bind_first_test.go](internal/frontend/cli/serve_bind_first_test.go)
- [internal/frontend/cli/serve_dir_test.go](internal/frontend/cli/serve_dir_test.go)
- [internal/frontend/cli/serve_frontend.go](internal/frontend/cli/serve_frontend.go)
- [internal/frontend/cli/serve_qr.go](internal/frontend/cli/serve_qr.go)
- [internal/frontend/cli/serve_qr_test.go](internal/frontend/cli/serve_qr_test.go)
- [internal/frontend/cli/session_dir.go](internal/frontend/cli/session_dir.go)
- [internal/frontend/cli/session_dir_root_test.go](internal/frontend/cli/session_dir_root_test.go)
- [internal/frontend/cli/session_lease.go](internal/frontend/cli/session_lease.go)
- [internal/frontend/cli/shell_completion.go](internal/frontend/cli/shell_completion.go)
- [internal/frontend/cli/tui_command.go](internal/frontend/cli/tui_command.go)
- [internal/frontend/cli/tui_flags.go](internal/frontend/cli/tui_flags.go)
- [internal/frontend/clisession/doc.go](internal/frontend/clisession/doc.go)
- [internal/frontend/clisession/session.go](internal/frontend/clisession/session.go)
- [internal/frontend/serve/auth.go](internal/frontend/serve/auth.go)
- [internal/frontend/serve/auth_test.go](internal/frontend/serve/auth_test.go)
- [internal/frontend/serve/install_failure.go](internal/frontend/serve/install_failure.go)
- [internal/frontend/serve/install_failure_test.go](internal/frontend/serve/install_failure_test.go)
- [internal/frontend/serve/open_bind_test.go](internal/frontend/serve/open_bind_test.go)
- [internal/frontend/serve/plugins.go](internal/frontend/serve/plugins.go)
- [internal/frontend/serve/plugins_prompt_invocations_test.go](internal/frontend/serve/plugins_prompt_invocations_test.go)
- [internal/safety/permission/verdict_test.go](internal/safety/permission/verdict_test.go)

</details>



The Reasonix CLI is the primary entry point for the Go-based kernel. It is a config-driven binary where providers, tools, and environment settings are resolved from hierarchical configuration files rather than being hardcoded [internal/frontend/cli/cli.go:1-4](). The CLI supports interactive TUI sessions, headless task execution, background service hosting, protocol servers (ACP, MCP), remote management, shell completion, and trusted-folder permission gating.

Sources: [internal/frontend/cli/cli.go:1-4]()

---

## CLI Entry Point and Routing

The `Run` and `RunWithBuildInfo` functions in `internal/frontend/cli/cli.go` serve as the main command router. They perform initial environment detection, including UI language localization via `i18n.DetectLanguage` [internal/frontend/cli/cli.go:65-65]() and legacy configuration migration [internal/frontend/cli/cli.go:68-70](), before dispatching to subcommands.

### Subcommand Registry

| Command | Function / Handler | Purpose |
| :--- | :--- | :--- |
| `run` | `runAgent` | Executes a single prompt in headless mode with streaming stdout [internal/frontend/cli/cli.go:91-92]() |
| `serve`, `web` | `runServe` / `runWeb` | Starts the HTTP/SSE server for web/desktop frontends [internal/frontend/cli/cli.go:93-94]() |
| `tui`, `chat`, `code` | `runTUI` | Launches the Bubbletea-based TUI for interactive coding [internal/frontend/cli/cli.go:95-96]() |
| `setup` | `setupConfig` | Interactive wizard for provider probing and API key configuration [internal/frontend/cli/cli.go:99-101]() |
| `config` | `configCommand` | Inspects or modifies configuration [internal/frontend/cli/cli.go:102-104]() |
| `acp` | `acpCommand` | Runs the Agent Client Protocol (ACP) JSON-RPC server over stdio [internal/frontend/cli/cli.go:108-110]() |
| `mcp` | `mcpCommand` | Manages Model Context Protocol (MCP) server installations [internal/frontend/cli/cli.go:111-113]() |
| `remote` | `remoteCommand` | Connects and manages remote SSH workspaces [internal/frontend/cli/cli.go:116-118]() |
| `plugin` | `pluginCommand` | Manages plugin packages and custom extensions [internal/frontend/cli/cli.go:119-121]() |
| `subagent` | `subagentCommand` | Manages background sub-agent fleets and monitors [internal/frontend/cli/cli.go:122-124]() |
| `doctor` | `doctorCommand` | Diagnoses configuration, connectivity, and environment issues [internal/frontend/cli/cli.go:125-129]() |
| `session`, `sessions` | `runSessionOrCatalogCommand` | Manages session catalogs, DAG logs, and recovery [internal/frontend/cli/cli.go:133-134]() |
| `task` | `taskCommand` | Inspects and runs specific task contracts [internal/frontend/cli/cli.go:140-142]() |
| `upgrade`, `update` | `upgradeCommand` | Upgrades the binary to the latest stable release [internal/frontend/cli/cli.go:146-148]() |
| `completion` | `completionCommand` | Generates shell completion scripts (bash, zsh, fish) [internal/frontend/cli/cli.go:155-156]() |

Title: CLI Subcommand Routing & Code Entity Map
```mermaid
graph TD
    subgraph "Code Entity Space"
        R1["cli.Run"]
        R2["cli.RunWithBuildInfo"]
        R3["cli.runAgent"]
        R4["cli.runTUI"]
        R5["cli.runServe"]
        R6["cli.acpCommand"]
        R7["cli.pluginCommand"]
        R8["cli.doctorCommand"]
        R9["cli.subagentCommand"]
        R10["cli.taskCommand"]
    end

    subgraph "Natural Language Space"
        NL1["Command Line Arguments"]
        NL2["Headless Execution run"]
        NL3["Interactive TUI chat"]
        NL4["HTTP/SSE Server serve"]
        NL5["ACP Protocol Stdio acp"]
        NL6["Plugin Manager plugin"]
        NL7["Diagnostics Doctor doctor"]
        NL8["Sub-agent Fleet subagent"]
        NL9["Task Contracts task"]
    end

    NL1 --> R1
    R1 --> R2
    R2 --> R3
    R2 --> R4
    R2 --> R5
    R2 --> R6
    R2 --> R7
    R2 --> R8
    R2 --> R9
    R2 --> R10

    R3 --- NL2
    R4 --- NL3
    R5 --- NL4
    R6 --- NL5
    R7 --- NL6
    R8 --- NL7
    R9 --- NL8
    R10 --- NL9
```

Sources: [internal/frontend/cli/cli.go:47-165]()

---

## Run Flags, Output Modes & Verdicts

Headless execution via `reasonix run` accepts a robust set of options defined in `internal/frontend/cli/run_flags.go`.

### Key Execution Flags
*   `--model NAME`: Selects a configured provider or `provider/model` reference.
*   `--preset PRESET`: Sets agent execution settings (`light`, `balanced`, `delivery`).
*   `--max-steps N`: Caps the maximum tool-call rounds.
*   `--dir PATH`: Changes workspace root before loading configuration and tools.
*   `--resume QUERY`: Resumes by session file path, session ID, or machine session ID.
*   `--permission-mode MODE`: Postures permissions (`read-only`, `manual`, `ask`, `auto`, `acceptEdits`, `dontAsk`, `bypassPermissions`).
*   `--yolo` / `--dangerously-skip-permissions`: Skips approval prompts while sandbox, network policy, and deny rules remain active.
*   `--fail-on-unverified`: Exits with status `3` when the model finishes but the host cannot verify final readiness or when edits/commands are refused due to an untrusted folder [internal/frontend/cli/run_verdict_test.go:50-70]().
*   `--output-format FORMAT`: Controls output serialization (`text`, `json`, `stream-json`).
*   `--ablate ARMS`: Disables subsystems for benchmarking (`evidence`, `planner`, `subagent`, `retrieval`, `compaction`, etc.).
*   `--trajectory PATH`: Appends a timestamped JSONL event stream of the run for offline playback.

Title: Headless Run Execution and Verdict Verification Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        RF["cli.runAgent"]
        RV["cli.runCLIJSONResult"]
        RC["control.Controller"]
        EG["permission.Gate"]
    end

    subgraph "Natural Language Space"
        NL1["Headless Run Command"]
        NL2["Permission Evaluation"]
        NL3["Readiness & Verification Gate"]
        NL4["JSON/Stream Output & Verdicts"]
    end

    NL1 --> RF
    RF --> RC
    RC --> EG
    EG --> NL2
    RF --> NL3
    NL3 --> RV
    RV --> NL4
```

Sources: [internal/frontend/cli/run_flags.go:7-53](), [internal/frontend/cli/run_verdict_test.go:50-70]()

---

## Shell Completion

The CLI provides shell completion specifications through `internal/frontend/cli/shell_completion.go`. The root completion specification aggregates flags and subcommands for bash, zsh, and fish shells.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SC1["cli.cliCompletionRootSpec"]
        SC2["cli.mcpCompletionSpec"]
        SC3["cli.catalogCompletionSpec"]
        SC4["cli.sessionsCompletionSpec"]
    end

    subgraph "Natural Language Space"
        NS1["Root Completion Rules"]
        NS2["MCP Subcommand Completion"]
        NS3["Catalog Indexing Completion"]
        NS4["Session Diagnostics Completion"]
    end

    SC1 --- NS1
    SC2 --- NS2
    SC3 --- NS3
    SC4 --- NS4
```

Sources: [internal/frontend/cli/shell_completion.go:87-143]()

---

## Trusted-Folder Gating & Permissions

When executing headless runs or interactive sessions, Reasonix validates workspace trust. If an execution attempts file modifications or shell commands in an untrusted folder without explicit bypass flags, the permission gate enforces refusal codes (such as `permission.RefusalUntrustedFolder`) and sets non-zero exit codes (such as `runExitUntrustedFolder`) [internal/frontend/cli/run_verdict_test.go:84-119]().

Sources: [internal/frontend/cli/run_verdict_test.go:84-119]()

---

# Page: Chat TUI (Bubbletea)

# Chat TUI (Bubbletea)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/notice_wording.test.ts](desktop/frontend-next/src/i18n/notice_wording.test.ts)
- [desktop/frontend-next/src/i18n/notice_wording.ts](desktop/frontend-next/src/i18n/notice_wording.ts)
- [desktop/frontend-next/src/i18n/notices.ts](desktop/frontend-next/src/i18n/notices.ts)
- [desktop/frontend-next/src/i18n/turns_dropped.ts](desktop/frontend-next/src/i18n/turns_dropped.ts)
- [desktop/frontend-next/src/port/model.ts](desktop/frontend-next/src/port/model.ts)
- [desktop/frontend-next/src/ui/cards/NoticeCard.test.tsx](desktop/frontend-next/src/ui/cards/NoticeCard.test.tsx)
- [desktop/frontend-next/src/ui/cards/NoticeCard.tsx](desktop/frontend-next/src/ui/cards/NoticeCard.tsx)
- [internal/assembly/boot/effect_skill_invocation_test.go](internal/assembly/boot/effect_skill_invocation_test.go)
- [internal/assembly/boot/effect_unknown_slash_test.go](internal/assembly/boot/effect_unknown_slash_test.go)
- [internal/base/i18n/i18n.go](internal/base/i18n/i18n.go)
- [internal/base/i18n/messages_en.go](internal/base/i18n/messages_en.go)
- [internal/base/i18n/messages_zh.go](internal/base/i18n/messages_zh.go)
- [internal/base/i18n/messages_zh_tw.go](internal/base/i18n/messages_zh_tw.go)
- [internal/contract/event/notice_codes.go](internal/contract/event/notice_codes.go)
- [internal/contract/event/notice_payload.go](internal/contract/event/notice_payload.go)
- [internal/frontend/serve/attribution.go](internal/frontend/serve/attribution.go)
- [internal/frontend/serve/inprocess.go](internal/frontend/serve/inprocess.go)
- [internal/frontend/serve/inprocess_test.go](internal/frontend/serve/inprocess_test.go)
- [internal/frontend/serve/serve.go](internal/frontend/serve/serve.go)
- [internal/frontend/serve/settings.go](internal/frontend/serve/settings.go)
- [internal/frontend/serve/submit_fast_turn_test.go](internal/frontend/serve/submit_fast_turn_test.go)
- [internal/frontend/termrender/theme.go](internal/frontend/termrender/theme.go)
- [internal/frontend/termrender/transcript.go](internal/frontend/termrender/transcript.go)
- [internal/frontend/termrender/transcript_test.go](internal/frontend/termrender/transcript_test.go)
- [internal/frontend/tui/client.go](internal/frontend/tui/client.go)
- [internal/frontend/tui/e2e_test.go](internal/frontend/tui/e2e_test.go)
- [internal/frontend/tui/help_test.go](internal/frontend/tui/help_test.go)
- [internal/frontend/tui/input.go](internal/frontend/tui/input.go)
- [internal/frontend/tui/program.go](internal/frontend/tui/program.go)
- [internal/frontend/tui/program_test.go](internal/frontend/tui/program_test.go)
- [internal/frontend/tui/render.go](internal/frontend/tui/render.go)
- [internal/frontend/tui/restore.go](internal/frontend/tui/restore.go)
- [internal/frontend/tui/restore_argument_normalization_test.go](internal/frontend/tui/restore_argument_normalization_test.go)
- [internal/frontend/tui/screen.go](internal/frontend/tui/screen.go)
- [internal/frontend/tui/screen_test.go](internal/frontend/tui/screen_test.go)
- [internal/frontend/tui/text_i18n_test.go](internal/frontend/tui/text_i18n_test.go)
- [internal/frontend/tui/transcript.go](internal/frontend/tui/transcript.go)
- [internal/frontend/tui/transcript_test.go](internal/frontend/tui/transcript_test.go)
- [internal/frontend/tui/view.go](internal/frontend/tui/view.go)
- [internal/runtime/agent/compact_user_turns.go](internal/runtime/agent/compact_user_turns.go)
- [internal/runtime/agent/compact_user_turns_test.go](internal/runtime/agent/compact_user_turns_test.go)
- [internal/session/control/admission_guard.go](internal/session/control/admission_guard.go)
- [internal/session/control/admission_test.go](internal/session/control/admission_test.go)
- [internal/session/control/generation.go](internal/session/control/generation.go)
- [internal/session/control/submit_admission_test.go](internal/session/control/submit_admission_test.go)
- [internal/session/control/turn_submit.go](internal/session/control/turn_submit.go)

</details>



The Chat TUI is an interactive terminal interface implemented as a [Bubbletea](https://github.com/charmbracelet/bubbletea) `tea.Model` (`internal/frontend/tui.model`) [internal/frontend/tui/program.go:87-144](). It manages a sophisticated rendering pipeline balancing live-streaming feedback with a stable native terminal scrollback or an alternative full-screen viewport (`internal/frontend/tui.screen`) with its own scrollbar, wheel, and selection mechanics [internal/frontend/tui/screen.go:26-41]().

---

## 1. Program Model and Update Loop

The entry point for the terminal user interface is `tui.Run()`, which initializes a cancellable context, constructs the TUI state model via `newModel()`, and instantiates a `tea.NewProgram` loop [internal/frontend/tui/program.go:57-78]().

The `Options` struct configures session behavior upon startup, including initial prompts, session restoration (`--continue`/`--resume`), session pickers, inline mode versus full-screen viewports, turn usage display, auto-submit settings, and vi command mode [internal/frontend/tui/program.go:21-54]().

Title: Event-Driven Rendering Pipeline
```mermaid
graph TD
    subgraph "CLI Entry & Controller"
        A["cli.runTUI"] --> B["serve.Hub"]
        B -- "InProcessClient" --> C["tui.Client"]
    end

    subgraph "tuiModel"
        C -- "Subscribe()" --> D["tui.Run"]
        D --> E["tui.newModel"]
        E --> F["tea.NewProgram"]
        F -- "Init()" --> G["client.Subscribe"]
        G -- "Update()" --> H["model.Update"]
    end

    subgraph "Rendering and View"
        H --> I["model.View"]
        I --> J["termrender.Cells"]
        I --> K["screen.block"]
    end
```
Sources: [internal/frontend/cli/tui_command.go:121-135](), [internal/frontend/tui/program.go:57-212]()

---

## 2. Input and Composer

User input is handled by a multi-line `textarea.Model` configured with dynamic height, virtual cursor settings, and custom key bindings (`ctrl+j`, `shift+enter`, `alt+enter` for inserting newlines) [internal/frontend/tui/program.go:184-194]().

### Paste Handling and Attachments
Large clipboard pastes are intercepted by `pasteStore`, which folds long text blocks or images into tokenized representations (e.g., `[Pasted text #1 · 50 lines]`) to prevent UI lag and terminal clutter, expanding them back upon submission [internal/frontend/tui/input.go:30-101](). `@`-references are parsed and resolved via completion endpoints [internal/frontend/tui/program_test.go:46-55]().

Title: Input and Command Dispatch Flow
```mermaid
graph TD
    subgraph "Input Processing"
        A["tea.KeyPressMsg"] --> B["model.onKey"]
        B --> C["model.screenKey"]
        B --> D["model.shortcutKey"]
        B --> E["model.menuKey"]
        B --> F["model.viKey"]
    end

    subgraph "Actions"
        C --> G["Selection/Scroll/Panels"]
        D --> H["CycleMode / ToggleYolo / ClearDisplay"]
        E --> I["CompletionMenu"]
        F --> J["ViCommandMode"]
        B -- "Enter" --> K["model.send"]
    end
```
Sources: [internal/frontend/tui/input.go:125-233](), [internal/frontend/tui/program.go:172-182]()

---

## 3. Screen and Transcript Commitment

The TUI operates in one of two display modes:
1. **Full-Screen Viewport (`screen != nil`)**: Settled blocks of the transcript are stored in a scrollable viewport buffer (`internal/frontend/tui.screen`) [internal/frontend/tui/screen.go:26-41]().
2. **Inline Mode (`Inline == true`)**: Settled conversation history is committed directly into the terminal's own scrollback via `tea.Println`, allowing tools like Termux or standard pipes to retain native scroll behavior [internal/frontend/tui/program.go:36-36](), [internal/frontend/tui/screen.go:136-150]().

Transcript items are dynamically wrapped and reflowed upon window resize messages (`tea.WindowSizeMsg`) using width-aware string formatting (`termrender.Hardwrap`) [internal/frontend/tui/screen.go:98-113]().

Sources: [internal/frontend/tui/program.go:36-36](), [internal/frontend/tui/screen.go:26-150]()

---

## 4. Session Restore & History

When sessions are resumed via CLI flags (such as `--resume <id>` or `--continue`), the TUI initializes the model with restore options (`Options.Restore = true`), triggering asynchronous historical fetching via `fetchHistory(true)` during `Init()` [internal/frontend/tui/program.go:27-29](), [internal/frontend/tui/program.go:210-216](). 

Session pickers and resume workflows allow users to interactively select past checkpoints, filtering session paths through dedicated state models (`sessionPicker`) [internal/frontend/tui/program.go:123-124]().

Sources: [internal/frontend/tui/program.go:27-31](), [internal/frontend/tui/program.go:210-216]()

---

## 5. Keymap Parity, Vi Mode & MCP Panel

### Keymap Parity & Shortcuts
The TUI maintains comprehensive keymap shortcuts for operational parity:
* `shift+tab`: Cycles through permission and approval modes (`cycleMode()`) [internal/frontend/tui/input.go:221-222]().
* `ctrl+y`: Toggles YOLO mode (`toggleYolo()`) [internal/frontend/tui/input.go:223-224]().
* `ctrl+l`: Clears the display (`clearDisplay()`) [internal/frontend/tui/input.go:225-226]().
* `ctrl+z`: Suspends the TUI process (`tea.Suspend`) [internal/frontend/tui/input.go:227-228]().

### Vi Mode
Enabled via `Options.CommandMode` or configuration flags, the composer supports a vi command mode (`viCmd`), allowing normal-mode navigation and editing while idling or awaiting turns, with Esc entering command mode [internal/frontend/tui/program.go:45-47](), [internal/frontend/tui/program.go:107]().

### MCP Panel
The Model Context Protocol (MCP) panel (`mcpPanel`) renders server statuses, transport states (stdio/HTTP), tool lists, and tool approval requirements within the pinned bottom region (`bottomLines`) [internal/frontend/tui/view.go:29](), [internal/frontend/tui/program_test.go:113-123]().

Sources: [internal/frontend/tui/program.go:45-48](), [internal/frontend/tui/input.go:220-233](), [internal/frontend/tui/view.go:20-58]()

---

# Page: Autocomplete, Slash Commands & i18n

# Autocomplete, Slash Commands & i18n

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/notice_wording.test.ts](desktop/frontend-next/src/i18n/notice_wording.test.ts)
- [desktop/frontend-next/src/i18n/notice_wording.ts](desktop/frontend-next/src/i18n/notice_wording.ts)
- [desktop/frontend-next/src/i18n/notices.ts](desktop/frontend-next/src/i18n/notices.ts)
- [desktop/frontend-next/src/i18n/turns_dropped.ts](desktop/frontend-next/src/i18n/turns_dropped.ts)
- [desktop/frontend-next/src/ui/cards/NoticeCard.test.tsx](desktop/frontend-next/src/ui/cards/NoticeCard.test.tsx)
- [desktop/frontend-next/src/ui/cards/NoticeCard.tsx](desktop/frontend-next/src/ui/cards/NoticeCard.tsx)
- [internal/base/i18n/i18n.go](internal/base/i18n/i18n.go)
- [internal/base/i18n/messages_en.go](internal/base/i18n/messages_en.go)
- [internal/base/i18n/messages_zh.go](internal/base/i18n/messages_zh.go)
- [internal/base/i18n/messages_zh_tw.go](internal/base/i18n/messages_zh_tw.go)
- [internal/contract/event/notice_codes.go](internal/contract/event/notice_codes.go)
- [internal/contract/event/notice_payload.go](internal/contract/event/notice_payload.go)
- [internal/frontend/cli/slash_registry.go](internal/frontend/cli/slash_registry.go)
- [internal/frontend/cli/slash_registry_test.go](internal/frontend/cli/slash_registry_test.go)
- [internal/frontend/tui/btw.go](internal/frontend/tui/btw.go)
- [internal/frontend/tui/btw_test.go](internal/frontend/tui/btw_test.go)
- [internal/frontend/tui/complete.go](internal/frontend/tui/complete.go)
- [internal/frontend/tui/input.go](internal/frontend/tui/input.go)
- [internal/frontend/tui/keymap_parity_test.go](internal/frontend/tui/keymap_parity_test.go)
- [internal/frontend/tui/program.go](internal/frontend/tui/program.go)
- [internal/frontend/tui/program_test.go](internal/frontend/tui/program_test.go)
- [internal/frontend/tui/queue_slash.go](internal/frontend/tui/queue_slash.go)
- [internal/frontend/tui/queue_slash_test.go](internal/frontend/tui/queue_slash_test.go)
- [internal/frontend/tui/recall_test.go](internal/frontend/tui/recall_test.go)
- [internal/frontend/tui/render.go](internal/frontend/tui/render.go)
- [internal/frontend/tui/screen.go](internal/frontend/tui/screen.go)
- [internal/frontend/tui/screen_test.go](internal/frontend/tui/screen_test.go)
- [internal/frontend/tui/sessions.go](internal/frontend/tui/sessions.go)
- [internal/frontend/tui/sessions_test.go](internal/frontend/tui/sessions_test.go)
- [internal/frontend/tui/status_cmd.go](internal/frontend/tui/status_cmd.go)
- [internal/frontend/tui/text_i18n_test.go](internal/frontend/tui/text_i18n_test.go)
- [internal/frontend/tui/view.go](internal/frontend/tui/view.go)
- [internal/frontend/tui/vimode.go](internal/frontend/tui/vimode.go)
- [internal/runtime/agent/compact_user_turns.go](internal/runtime/agent/compact_user_turns.go)
- [internal/runtime/agent/compact_user_turns_test.go](internal/runtime/agent/compact_user_turns_test.go)

</details>



This page details the interactive user-facing systems of Reasonix: the TUI completion engine for slash commands and file references, prompt arguments, @-references, Go i18n catalogs (`en`/`zh`/`zh-TW`) backed by drift-guard validation tests, and notice code localization.

---

## 1. Completion Engine & Fuzzy Slash Matching

The completion engine is a context-aware subsystem providing suggestions based on the user's input position and cursor offset within the terminal user interface [internal/frontend/tui/program.go:1-196]().

### 1.1 Completion Kinds
The completion engine distinguishes between different triggers to serve appropriate suggestions:
*   **Slash Commands**: Triggered when the input line begins with `/` and contains no spaces, suggesting built-in commands and custom skills [internal/frontend/tui/program_test.go:36-44]().
*   **Slash Arguments**: Triggered when typing arguments for structured commands like `/mcp`, `/model`, or `/skills` [internal/frontend/tui/program_test.go:36-44]().
*   **@-References**: Triggered by the `@` symbol for injecting workspace files, directories, or MCP resources anywhere in the prompt line [internal/frontend/tui/program_test.go:46-48]().

### 1.2 Fuzzy Matching & Data Flow

**Natural Language Space to Code Entity Space: Completion Flow**
```mermaid
graph TD
    User["UserInput"] --> TUI["model.OnKey"]
    TUI --> Fetch["fetchCompletion"]
    Fetch --> Client["Client.Complete"]
    Client --> Server["ServeHTTP /complete"]
    
    Server --> Slash["SlashCatalog"]
    Server --> Ref["FileSearch / @-references"]
    
    Slash --> ItemList["CompletionItems"]
    Ref --> ItemList
```
Sources: [internal/frontend/tui/input.go:113-130](), [internal/frontend/tui/program_test.go:36-48]()

---

## 2. Slash Catalog & Prompt Arguments

Slash commands provide an interactive management interface for sessions without requiring LLM turn cycles.

### 2.1 Structured Argument Routing
Structured commands parse committed tokens (`prior`) and the active token (`cur`) to supply context-sensitive suggestions for parameters such as model selection, reasoning effort levels, and MCP server configurations [internal/frontend/tui/program_test.go:36-44]().

| Command Category | Target / Subcommand | Context & Behavior |
| :--- | :--- | :--- |
| `/compact` | Fold conversation | Summarizes or truncates context history [internal/base/i18n/messages_en.go:29-57]() |
| `/resume` | Resume session | Opens interactive session picker or specific session ID [internal/base/i18n/messages_en.go:77-85]() |
| `/rename` | Session renaming | Updates active session title [internal/base/i18n/messages_en.go:87-89]() |
| `/quit` / `/exit` | Terminate session | Triggers save-first exit sequence [internal/frontend/tui/program_test.go:161]() |

Sources: [internal/base/i18n/messages_en.go:29-91](), [internal/frontend/tui/program_test.go:36-44]()

---

## 3. @-References & File Search

The `@` syntax allows users to inject workspace paths or resource references directly into prompts.

### 3.1 Search & Navigation Logic
The completion backend coordinates file lookups:
1.  **Search Filtering**: Matches paths relative to the workspace root using filename and directory patterns [internal/frontend/tui/program_test.go:46-48]().
2.  **Directory Descend**: Directory matches allow the completion menu to drill down into subdirectories rather than closing upon selection.

Sources: [internal/frontend/tui/program_test.go:46-48]()

---

## 4. Go i18n Catalogs & Drift-Guard Tests

The `i18n` package provides a type-safe translation framework focused on the CLI and TUI user surfaces [internal/base/i18n/i18n.go:1-16](). System prompts, internal error wrappers, and agent telemetry remain in English to preserve model behavior and developer log stability [internal/base/i18n/i18n.go:10-15]().

### 4.1 Architecture & Message Catalog Structure
*   **`Messages` Struct**: Holds translatable strings as exported fields. Suffix `*Fmt` designates format strings passed to `fmt.Sprintf` [internal/base/i18n/i18n.go:17-21]().
*   **Catalogs**:
    *   `English`: Baseline reference catalogue [internal/base/i18n/messages_en.go:1-6]()
    *   `Chinese`: Simplified Chinese (`zh-Hans`) catalogue [internal/base/i18n/messages_zh.go:1-7]()
    *   `ChineseTraditional`: Traditional Chinese (`zh-Hant`) catalogue [internal/base/i18n/messages_zh_tw.go:1-7]()

**Natural Language Space to Code Entity Space: i18n Catalog Binding**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        EN["EnglishBaseline"]
        ZH["SimplifiedChineseCatalogue"]
        ZHT["TraditionalChineseCatalogue"]
    end

    subgraph "CodeEntitySpace"
        MS["i18n.Messages"]
        DG["DriftGuardTests"]
        CS["CLICallSites"]
    end

    EN -- "Populates" --> MS
    ZH -- "Populates" --> MS
    ZHT -- "Populates" --> MS
    DG -- "ReflectsOver" --> MS
    MS -- "i18n.M.Field" --> CS
```
Sources: [internal/base/i18n/i18n.go:1-107](), [internal/base/i18n/messages_en.go:1-10](), [internal/base/i18n/messages_zh.go:1-10](), [internal/base/i18n/messages_zh_tw.go:1-10]()

### 4.2 Drift-Guard Testing
To prevent translation drift, unit tests inspect the fields of the `Messages` struct via reflection. Any missing translation key in localized catalogs (`messages_zh.go` or `messages_zh_tw.go`) fails the test suite during CI execution instead of surfacing as a blank line at runtime [internal/base/i18n/i18n.go:7-10]().

Sources: [internal/base/i18n/i18n.go:1-16]()

---

## 5. Notice Code Localization

Frontends localize notices using wire-stable machine-readable identifiers defined in `internal/contract/event/notice_codes.go` [internal/contract/event/notice_codes.go:1-9]().

### 5.1 Fallback Policy
Frontends localize a notice's main copy by `Code` and fall back to matching the English text (or displaying it raw) when `Code` is empty or unknown. This decoupling ensures that wording edits in Go kernel code do not silently break frontend localization [internal/contract/event/notice_codes.go:4-9]().

Key wire-stable notice codes include:
*   `NoticeCodeCompacted` (`compacted`) [desktop/frontend-next/src/i18n/notices.ts:50]()
*   `NoticeCodeCompactDeclined` (`compact_declined`) [desktop/frontend-next/src/i18n/notices.ts:51]()
*   `NoticeCodeCompactFailed` (`compact_failed`) [desktop/frontend-next/src/i18n/notices.ts:52]()
*   `NoticeCodeJobFinished` (`job_finished`) [desktop/frontend-next/src/i18n/notices.ts:45]()
*   `NoticeCodeJobFailed` (`job_failed`) [desktop/frontend-next/src/i18n/notices.ts:47]()

Sources: [internal/contract/event/notice_codes.go:1-94](), [desktop/frontend-next/src/i18n/notices.ts:1-64]()

---

# Page: Terminal Rendering & Theme

# Terminal Rendering & Theme

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/perf/surface-opacity.mjs](desktop/frontend-next/perf/surface-opacity.mjs)
- [desktop/frontend-next/perf/syntax-mount.tsx](desktop/frontend-next/perf/syntax-mount.tsx)
- [desktop/frontend-next/perf/syntax-tokens.mjs](desktop/frontend-next/perf/syntax-tokens.mjs)
- [desktop/frontend-next/src/orphan.test.ts](desktop/frontend-next/src/orphan.test.ts)
- [desktop/frontend-next/src/port/model.ts](desktop/frontend-next/src/port/model.ts)
- [desktop/frontend-next/src/styles/TOKENS.md](desktop/frontend-next/src/styles/TOKENS.md)
- [desktop/frontend-next/src/styles/settings-type.css](desktop/frontend-next/src/styles/settings-type.css)
- [desktop/frontend-next/src/styles/settings-type.test.ts](desktop/frontend-next/src/styles/settings-type.test.ts)
- [desktop/frontend-next/src/styles/tokens.css](desktop/frontend-next/src/styles/tokens.css)
- [desktop/frontend-next/src/ui/CodeEditor.tsx](desktop/frontend-next/src/ui/CodeEditor.tsx)
- [desktop/frontend-next/src/ui/theme.test.ts](desktop/frontend-next/src/ui/theme.test.ts)
- [desktop/frontend-next/src/ui/theme.ts](desktop/frontend-next/src/ui/theme.ts)
- [desktop/frontend-next/tools/settings-type-sweep.mjs](desktop/frontend-next/tools/settings-type-sweep.mjs)
- [docs/THEME_AUTHOR_GUIDE.md](docs/THEME_AUTHOR_GUIDE.md)
- [docs/THEME_PACK.md](docs/THEME_PACK.md)
- [docs/theme-pack.schema.json](docs/theme-pack.schema.json)
- [internal/assembly/boot/effect_skill_invocation_test.go](internal/assembly/boot/effect_skill_invocation_test.go)
- [internal/assembly/boot/effect_unknown_slash_test.go](internal/assembly/boot/effect_unknown_slash_test.go)
- [internal/ext/theme/plugin_warnings_test.go](internal/ext/theme/plugin_warnings_test.go)
- [internal/ext/theme/surface_opacity_test.go](internal/ext/theme/surface_opacity_test.go)
- [internal/ext/theme/theme.go](internal/ext/theme/theme.go)
- [internal/ext/theme/tokens.go](internal/ext/theme/tokens.go)
- [internal/ext/theme/tokens_test.go](internal/ext/theme/tokens_test.go)
- [internal/frontend/serve/attribution.go](internal/frontend/serve/attribution.go)
- [internal/frontend/serve/inprocess.go](internal/frontend/serve/inprocess.go)
- [internal/frontend/serve/inprocess_test.go](internal/frontend/serve/inprocess_test.go)
- [internal/frontend/serve/serve.go](internal/frontend/serve/serve.go)
- [internal/frontend/serve/settings.go](internal/frontend/serve/settings.go)
- [internal/frontend/serve/submit_fast_turn_test.go](internal/frontend/serve/submit_fast_turn_test.go)
- [internal/frontend/termrender/theme.go](internal/frontend/termrender/theme.go)
- [internal/frontend/termrender/transcript.go](internal/frontend/termrender/transcript.go)
- [internal/frontend/termrender/transcript_test.go](internal/frontend/termrender/transcript_test.go)
- [internal/frontend/tui/client.go](internal/frontend/tui/client.go)
- [internal/frontend/tui/e2e_test.go](internal/frontend/tui/e2e_test.go)
- [internal/frontend/tui/help_test.go](internal/frontend/tui/help_test.go)
- [internal/frontend/tui/restore.go](internal/frontend/tui/restore.go)
- [internal/frontend/tui/restore_argument_normalization_test.go](internal/frontend/tui/restore_argument_normalization_test.go)
- [internal/frontend/tui/transcript.go](internal/frontend/tui/transcript.go)
- [internal/frontend/tui/transcript_test.go](internal/frontend/tui/transcript_test.go)
- [internal/session/control/admission_guard.go](internal/session/control/admission_guard.go)
- [internal/session/control/admission_test.go](internal/session/control/admission_test.go)
- [internal/session/control/generation.go](internal/session/control/generation.go)
- [internal/session/control/submit_admission_test.go](internal/session/control/submit_admission_test.go)
- [internal/session/control/turn_submit.go](internal/session/control/turn_submit.go)
- [release-notes/studio/unreleased/14679-primary-action-ink.md](release-notes/studio/unreleased/14679-primary-action-ink.md)

</details>



## Purpose and Scope

This page documents the terminal rendering and styling subsystem implemented in `internal/frontend/termrender`, text policy utilities in `internal/base/textutil`, and the comprehensive theme/design token architecture spanning both the Go kernel and the Studio frontend (`desktop/frontend-next/src/ui/theme.ts`, `desktop/frontend-next/src/styles/tokens.css`) [desktop/frontend-next/src/styles/tokens.css:1-50](), [desktop/frontend-next/src/ui/theme.ts:1-48](). It covers markdown parsing with CJK-aware width and emphasis correction, diff view composition, optional external diff formatters (such as `delta`), theme pack token mapping, and security sanitization policies for display, launch, and storage.

---

## Markdown Renderer, CJK Width & Math Nodes (`md.go`)

The markdown rendering engine turns model outputs into ANSI-styled terminal text using the brand palette [internal/frontend/termrender/md.go:17-21](). It is managed by `MarkdownRenderer` [internal/frontend/termrender/md.go:22-31]() and instantiated via `NewMarkdownRenderer` [internal/frontend/termrender/md.go:33-48]().

*   **Constructs & Tables:** Implements headings, paragraphs, lists, fenced code blocks, blockquotes, tables (via `goldmark` GFM extension) [internal/frontend/termrender/md.go:37-41](), strong/em, code-spans, links, and thematic breaks, degrading gracefully to plain text for unsupported features [internal/frontend/termrender/md.go:18-21]().
*   **CJK Emphasis Flanking:** The `fixCJKEmphasis` function [internal/frontend/termrender/md.go:113-168]() addresses CommonMark parser limitations where CJK full-width punctuation breaks right-flanking detection for bold (`**`) markers [internal/frontend/termrender/md.go:108-112](). It tracks inline code, fenced blocks, and quote states, injecting spacing adjustments on closers adjacent to CJK punctuation [internal/frontend/termrender/md.go:119-163]().
*   **Copy Mode:** `RenderCopy` [internal/frontend/termrender/md.go:88-106]() mirrors visible layout while surrounding math spans with zero-width internal markers for selection copy operations.

### Markdown & Diff Rendering Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space (User View)"
        A["Assistant Markdown Body"]
        B["Unified File Diff Card"]
        C["Fenced Code / Diff Block"]
        D["Sanitized Display Text"]
    end

    subgraph "Code Entity Space (internal/frontend/termrender)"
        A --> E["md.go: MarkdownRenderer.Render()"]
        E --> E1["md.go: fixCJKEmphasis()"]
        
        B --> F["diffview.go: DiffBlock()"]
        F --> F1["diffview.go: diffBody()"]
        
        C --> G["difffence.go: renderDiffFence()"]
        
        D --> H["../base/textutil/display.go: SanitizeDisplay()"]
    end
```
Sources: [internal/frontend/termrender/md.go:22-106](), [internal/frontend/termrender/diffview.go:70-83](), [internal/base/textutil/display.go:53-56]()

Sources: [internal/frontend/termrender/md.go:1-208]()

---

## Diff Views, Fences & External Formatters (`diffview.go`, `diffformatter.go`)

The diff rendering subsystem provides line-numbered, syntax-highlighted visual rows with background bars and gutter indicators.

*   **Diff Blocks & Stats:** `DiffBlock` [internal/frontend/termrender/diffview.go:70-83]() renders a tool call header (`✎ name path +A -B`) followed by a folded or syntax-highlighted diff body [internal/frontend/termrender/diffview.go:70-83](). `DiffStat` [internal/frontend/termrender/diffview.go:46-55]() calculates addition and removal tallies.
*   **Syntax Highlighting & Folding:** Leverages `chroma/v2` with dynamic dark/light styles based on active themes [internal/frontend/termrender/diffview.go:37-43](). `diffBody` handles hunk parsing, line numbering, and preview folding [internal/frontend/termrender/diffview.go:104-175]().
*   **External Diff Formatters:** `renderDiffExternal` [internal/frontend/termrender/diffformatter.go:125-150]() pipes diffs through a configured argv command (e.g., `delta`) directly without a shell, bounded by a 3-second timeout and size caps [internal/frontend/termrender/diffformatter.go:24-36](). Results are cached up to `diffFormatCacheMax` entries [internal/frontend/termrender/diffformatter.go:189]().

Sources: [internal/frontend/termrender/diffview.go:1-175](), [internal/frontend/termrender/diffformatter.go:23-150]()

---

## Theme & Design Token Architecture (`tokens.css`, `theme.ts`, `TOKENS.md`)

The Studio frontend and theme packs establish an integrated design token system that governs spacing, typography, colors, and surface elevations.

*   **Token Vocabulary & Registered Properties:** `tokens.css` declares core properties including registered lengths (`--rail-w`, `--side-w`) for smooth CSS grid interpolation, aspect ratios (`--win-ar`), and color palettes [desktop/frontend-next/src/styles/tokens.css:42-47]().
*   **Theme Pack Mapping:** `theme.ts` maps theme pack terminology (`SURFACE`, `DERIVED`, `WASHES`) onto application CSS variables [desktop/frontend-next/src/ui/theme.ts:9-63](). It explicitly reserves status tokens (`--ok`, `--warn`, `--err`, `--net`, `--deleg`, `--add`, `--del`, `--focus`) as immutable to prevent a theme from obscuring critical success/failure states [desktop/frontend-next/src/ui/theme.ts:71-75]().
*   **Token Law & Authoring:** As specified in `TOKENS.md` and the `THEME_AUTHOR_GUIDE.md`, theme packs are injected via generated stylesheets (`#pack-theme`) to respect cascade precedence while preserving user contrast settings and adjustable font weights [desktop/frontend-next/src/styles/TOKENS.md:1-35](), [docs/THEME_AUTHOR_GUIDE.md:79-115]().

### Theme Token Application Architecture

```mermaid
graph TD
    subgraph "Natural Language Space (Theme Authoring)"
        A["Theme JSON / Pack Manifest"]
        B["Reader Contrast Preference"]
    end

    subgraph "Code Entity Space (desktop/frontend-next/src/ui)"
        A --> C["theme.ts: apply()"]
        C --> D["theme.ts: declarations()"]
        D --> E["tokens.css: Root CSS Variables"]
        
        B --> F["theme.ts: ink() calculation"]
        F --> E
    end
```
Sources: [desktop/frontend-next/src/ui/theme.ts:109-151](), [desktop/frontend-next/src/styles/tokens.css:49-137]()

Sources: [desktop/frontend-next/src/styles/tokens.css:1-293](), [desktop/frontend-next/src/styles/TOKENS.md:1-406](), [desktop/frontend-next/src/ui/theme.ts:1-212](), [docs/THEME_AUTHOR_GUIDE.md:1-237]()

---

## Text Policy & Sanitization Utilities (`display.go`)

Security and display policies protect terminal viewports and storage layers from injection attacks, bidirectional text spoofing, and control character execution.

### Text Policy Architecture

```mermaid
graph TD
    subgraph "Natural Language Space (Input Streams)"
        A["Raw External Tool Input"]
        B["Plugin Launch Command"]
        C["Persisted Transcript Record"]
    end

    subgraph "Code Entity Space (internal/base/textutil)"
        A --> D["display.go: SanitizeDisplay()"]
        D --> D1["scrub struct: oneLine & ansi"]
        
        B --> E["display.go: ScrubLaunch()"]
        E --> E1["scrub struct: joiners & ansi"]
        
        C --> F["display.go: SanitizeStored()"]
        F --> F1["scrub struct: joiners only"]
    end
```
Sources: [internal/base/textutil/display.go:9-78]()

*   **`SanitizeDisplay`:** Enforces single-line output, strips ANSI escape sequences, controls, bidirectional overrides, and zero-width characters to prevent terminal repaint attacks [internal/base/textutil/display.go:53-56]().
*   **`ScrubLaunch` / `SanitizeLaunch`:** Prepares launch commands approved by users, stripping escape sequences and format joiners while reporting if characters were removed [internal/base/textutil/display.go:58-70]().
*   **`SanitizeStored`:** Strips control characters and invisible formatting characters while preserving multiline formatting for stored transcripts [internal/base/textutil/display.go:75-78]().

Sources: [internal/base/textutil/display.go:1-78]()

---

## Integration with MCP Launch Lines & Panels (`launch_line.go`, `mcppanel.go`)

Terminal rendering and text policies apply directly to MCP server configurations, launch displays, and user confirmation cards.

*   **Launch Line Redaction:** `LaunchLine` [internal/ext/mcpsetup/launch_line.go:17-23]() formats plugin entries, redacting sensitive URLs and arguments while validating character removal using `textutil.ScrubLaunch` [internal/ext/mcpsetup/launch_line.go:25-42]().
*   **MCP Panel Rendering:** `mcpPanelLines` [internal/frontend/tui/mcppanel.go:193-241]() constructs TUI views for managing MCP servers, leveraging sanitization to clip server names and launch descriptions safely [internal/frontend/tui/mcppanel.go:234-240]().

Sources: [internal/ext/mcpsetup/launch_line.go:17-42](), [internal/frontend/tui/mcppanel.go:193-241]()

---

# Page: Extensions, Plugins & Marketplace

# Extensions, Plugins & Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CAPABILITY_DIAGNOSTICS.md](docs/CAPABILITY_DIAGNOSTICS.md)
- [docs/CHILD_FILE_VIEW_SECURITY.md](docs/CHILD_FILE_VIEW_SECURITY.md)
- [docs/EXTENSIONS.md](docs/EXTENSIONS.md)
- [docs/EXTENSION_PROTOCOL.md](docs/EXTENSION_PROTOCOL.md)
- [docs/EXTENSION_RUNTIME_V2.md](docs/EXTENSION_RUNTIME_V2.md)
- [docs/EXTENSION_RUNTIME_V2_PERF.md](docs/EXTENSION_RUNTIME_V2_PERF.md)
- [docs/MARKET_AUTHOR_GUIDE.md](docs/MARKET_AUTHOR_GUIDE.md)
- [docs/PLUGIN_PACKAGES.md](docs/PLUGIN_PACKAGES.md)
- [docs/SKILLS.md](docs/SKILLS.md)
- [internal/assembly/boot/effect_fileview_owner_test.go](internal/assembly/boot/effect_fileview_owner_test.go)
- [internal/assembly/boot/effect_shared_project_skill_test.go](internal/assembly/boot/effect_shared_project_skill_test.go)
- [internal/assembly/boot/effect_skill_requires_mcp_test.go](internal/assembly/boot/effect_skill_requires_mcp_test.go)
- [internal/ext/extension/dispatch/answer_test.go](internal/ext/extension/dispatch/answer_test.go)
- [internal/ext/extension/protocol/dto_intercept.go](internal/ext/extension/protocol/dto_intercept.go)
- [internal/runtime/agent/child_registry.go](internal/runtime/agent/child_registry.go)
- [internal/runtime/agent/file_views_test.go](internal/runtime/agent/file_views_test.go)
- [internal/runtime/agent/mcp_identity_allowlist_test.go](internal/runtime/agent/mcp_identity_allowlist_test.go)
- [internal/runtime/usecap/local_binding_test.go](internal/runtime/usecap/local_binding_test.go)
- [internal/runtime/usecap/usecapability.go](internal/runtime/usecap/usecapability.go)
- [internal/tools/builtin/fileviews_binding.go](internal/tools/builtin/fileviews_binding.go)
- [internal/tools/builtin/fileviews_binding_test.go](internal/tools/builtin/fileviews_binding_test.go)

</details>



This wiki page provides an overview of Reasonix's extensibility stack, spanning the Model Context Protocol (MCP) plugin client (`internal/ext/plugin`), plugin package manifests and installation planners (`internal/ext/pluginpkg`, `internal/ext/installsource`), out-of-process extension runtimes and the Go SDK (`internal/ext/extension`, `sdk/go`), and theme packs/extension market integration (`internal/ext/theme`).

Reasonix enables modular capabilities through both declarative assets (skills, prompts, themes, MCP servers) and full-trust code extension sidecars communicating via strict JSON-RPC and NDJSON protocols.

---

### Extensibility Architecture Overview

The following diagram bridges the Natural Language Space (where the agent evaluates user intent) to the Code Entity Space (where transport wrappers and extension sidecars execute).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Agent & Tool Execution]"
        A["agent.RunLoop"] --> B["tool.Registry"]
    end

    subgraph "CodeEntitySpace[internal/ext/plugin]"
        B -- "Lookup" --> C["plugin.remoteTool"]
        C -- "Execute" --> D["plugin.Client"]
        D -- "call()" --> E["plugin.reconnectingTransport"]
        E -- "JSON-RPC" --> F["transport_stdio.go"]
    end
```
Sources: [internal/ext/plugin/plugin.go:1-7](), [internal/ext/plugin/plugin.go:152-163](), [internal/ext/plugin/transport_reconnect.go:39-55]()

---

## 5.1 MCP Plugin Host & Client Lifecycle

The MCP subsystem manages connections to external tools and resources through the `plugin.Host` and `plugin.Client` types [internal/ext/plugin/plugin.go:1-12](). Transports include newline-delimited JSON-RPC over `stdio`, Streamable HTTP, and legacy SSE. 

The client handles modern protocol negotiation (`internal/ext/plugin/protocol_modern.go`), automatic reconnection (`internal/ext/plugin/transport_reconnect.go`), OAuth authentication flowing through `internal/ext/plugin/oauth.go`, and disabled tool filtering.

For details, see [MCP Plugin Host & Client Lifecycle](#5.1).
Sources: [internal/ext/plugin/plugin.go:67-122](), [internal/ext/plugin/protocol_modern.go:16-42](), [internal/ext/plugin/transport_reconnect.go:39-72]()

---

## 5.2 Plugin Packages & Install Sources

Plugin packages bundle skills, prompts, themes, hooks, and MCP servers into single installable units managed under `~/.reasonix/plugins` [docs/PLUGIN_PACKAGES.md:10-41](). The package planner (`internal/ext/installsource`) evaluates manifests (`reasonix-plugin.json` or legacy equivalents) supporting Claude compatibility (`claude_compat`), local developer linking via `--link`, and dry-run preview plans [docs/PLUGIN_PACKAGES.md:54-88]().

For details, see [Plugin Packages & Install Sources](#5.2).
Sources: [docs/PLUGIN_PACKAGES.md:37-92](), [docs/SKILLS.md:10-31]()

---

## 5.3 Extension Runtime & Go SDK

Code extensions run as full-trust out-of-process sidecars communicating via the `reasonix.extension.v2` protocol over NDJSON [docs/EXTENSION_PROTOCOL.md:8-33](). The runtime core (`internal/ext/extension`) governs lifecycle staging, parallel sidecar startup budgets, 17 frozen interception hook points, replacement strategy slots, and effect ownership [docs/EXTENSION_RUNTIME_V2.md:21-45](). The `sdk/go` package offers a standard-library-only implementation for building custom sidecars [docs/EXTENSIONS.md:124-138]().

The interaction between the core execution loop and code extension sidecars is illustrated below:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Turn Dispatch]"
        A["controller.TurnSubmit"] --> B["extension.Dispatcher"]
    end

    subgraph "CodeEntitySpace[internal/ext/extension]"
        B -- "extension/intercept" --> C["extension.SidecarProcess"]
        C -- "NDJSON Pipe" --> D["sdk/go Client"]
        C -- "Effect & Recovery" --> E["RuntimeOwner / EffectScope"]
    end
```
Sources: [docs/EXTENSION_PROTOCOL.md:10-29](), [docs/EXTENSION_RUNTIME_V2.md:8-29](), [docs/EXTENSIONS.md:45-65]()

For details, see [Extension Runtime & Go SDK](#5.3).
Sources: [docs/EXTENSION_RUNTIME_V2.md:8-47](), [docs/EXTENSIONS.md:23-69]()

---

## 5.4 Theme Packs & Extension Market

Theme packs and marketplace interactions allow users to discover, validate, and install community extensions and custom styling tokens (`internal/ext/theme`) [docs/PLUGIN_PACKAGES.md:13-32](). The market client coordinates registry fetching, while crash-report workers validate package schema integrity. Desktop UI components render management screens for installed packages and theme switching [docs/PLUGIN_PACKAGES.md:174-188]().

For details, see [Theme Packs & Extension Market](#5.4).
Sources: [docs/PLUGIN_PACKAGES.md:13-32](), [docs/PLUGIN_PACKAGES.md:174-188]()

---

# Page: MCP Plugin Host & Client Lifecycle

# MCP Plugin Host & Client Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/perf/mcp-actions.mjs](desktop/frontend-next/perf/mcp-actions.mjs)
- [desktop/frontend-next/src/port/mcp.ts](desktop/frontend-next/src/port/mcp.ts)
- [desktop/frontend-next/src/port/mock_mcp.ts](desktop/frontend-next/src/port/mock_mcp.ts)
- [desktop/frontend-next/src/port/skill.ts](desktop/frontend-next/src/port/skill.ts)
- [desktop/frontend-next/src/port/sse_mcp.ts](desktop/frontend-next/src/port/sse_mcp.ts)
- [desktop/frontend-next/src/ui/ServerRow.tsx](desktop/frontend-next/src/ui/ServerRow.tsx)
- [desktop/frontend-next/src/ui/SkillRow.tsx](desktop/frontend-next/src/ui/SkillRow.tsx)
- [desktop/frontend-next/src/ui/mcp-signin-follow.interaction.test.tsx](desktop/frontend-next/src/ui/mcp-signin-follow.interaction.test.tsx)
- [desktop/frontend-next/src/ui/serverrow-operations.interaction.test.tsx](desktop/frontend-next/src/ui/serverrow-operations.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-skill-groups.interaction.test.tsx](desktop/frontend-next/src/ui/settings-skill-groups.interaction.test.tsx)
- [desktop/frontend-next/src/ui/skillrow-copy.interaction.test.tsx](desktop/frontend-next/src/ui/skillrow-copy.interaction.test.tsx)
- [desktop/frontend-next/src/ui/skillrow-owner.interaction.test.tsx](desktop/frontend-next/src/ui/skillrow-owner.interaction.test.tsx)
- [desktop/frontend-next/src/ui/skillrow-source.interaction.test.tsx](desktop/frontend-next/src/ui/skillrow-source.interaction.test.tsx)
- [internal/assembly/boot/effect_mcp_task_test.go](internal/assembly/boot/effect_mcp_task_test.go)
- [internal/assembly/boot/effect_skill_store_write_test.go](internal/assembly/boot/effect_skill_store_write_test.go)
- [internal/contract/tool/background.go](internal/contract/tool/background.go)
- [internal/contract/tool/mcp_scope.go](internal/contract/tool/mcp_scope.go)
- [internal/ext/installsource/skill_source.go](internal/ext/installsource/skill_source.go)
- [internal/ext/installsource/skill_source_test.go](internal/ext/installsource/skill_source_test.go)
- [internal/ext/mcpsetup/argv.go](internal/ext/mcpsetup/argv.go)
- [internal/ext/mcpsetup/argv_error_test.go](internal/ext/mcpsetup/argv_error_test.go)
- [internal/ext/mcpsetup/command_continuation_test.go](internal/ext/mcpsetup/command_continuation_test.go)
- [internal/ext/mcpsetup/node_operand_test.go](internal/ext/mcpsetup/node_operand_test.go)
- [internal/ext/mcpsetup/uv_dependency_test.go](internal/ext/mcpsetup/uv_dependency_test.go)
- [internal/ext/mcpsetup/uv_global_options_test.go](internal/ext/mcpsetup/uv_global_options_test.go)
- [internal/ext/plugin/auth_required.go](internal/ext/plugin/auth_required.go)
- [internal/ext/plugin/client_session.go](internal/ext/plugin/client_session.go)
- [internal/ext/plugin/main_test.go](internal/ext/plugin/main_test.go)
- [internal/ext/plugin/modern_headers.go](internal/ext/plugin/modern_headers.go)
- [internal/ext/plugin/oauth.go](internal/ext/plugin/oauth.go)
- [internal/ext/plugin/oauth_helpers.go](internal/ext/plugin/oauth_helpers.go)
- [internal/ext/plugin/oauth_iss_test.go](internal/ext/plugin/oauth_iss_test.go)
- [internal/ext/plugin/oauth_test.go](internal/ext/plugin/oauth_test.go)
- [internal/ext/plugin/plugin.go](internal/ext/plugin/plugin.go)
- [internal/ext/plugin/plugin_test.go](internal/ext/plugin/plugin_test.go)
- [internal/ext/plugin/protocol_modern.go](internal/ext/plugin/protocol_modern.go)
- [internal/ext/plugin/protocol_modern_test.go](internal/ext/plugin/protocol_modern_test.go)
- [internal/ext/plugin/scope_challenge.go](internal/ext/plugin/scope_challenge.go)
- [internal/ext/plugin/scope_challenge_test.go](internal/ext/plugin/scope_challenge_test.go)
- [internal/ext/plugin/scope_refusal_test.go](internal/ext/plugin/scope_refusal_test.go)
- [internal/ext/plugin/task_driver.go](internal/ext/plugin/task_driver.go)
- [internal/ext/plugin/task_driver_test.go](internal/ext/plugin/task_driver_test.go)
- [internal/ext/plugin/task_job.go](internal/ext/plugin/task_job.go)
- [internal/ext/plugin/toolpin.go](internal/ext/plugin/toolpin.go)
- [internal/ext/plugin/transport_http.go](internal/ext/plugin/transport_http.go)
- [internal/ext/plugin/transport_reconnect.go](internal/ext/plugin/transport_reconnect.go)
- [internal/ext/plugin/transport_restart_test.go](internal/ext/plugin/transport_restart_test.go)
- [internal/ext/plugin/transport_sse.go](internal/ext/plugin/transport_sse.go)
- [internal/ext/plugin/transport_stdio.go](internal/ext/plugin/transport_stdio.go)
- [internal/ext/plugin/transport_stdio_inbound.go](internal/ext/plugin/transport_stdio_inbound.go)
- [internal/ext/plugin/transport_stdio_tail_test.go](internal/ext/plugin/transport_stdio_tail_test.go)
- [internal/ext/skilllock/doc.go](internal/ext/skilllock/doc.go)
- [internal/ext/skilllock/lock.go](internal/ext/skilllock/lock.go)
- [internal/ext/skilllock/lock_test.go](internal/ext/skilllock/lock_test.go)
- [internal/frontend/cli/mcp.go](internal/frontend/cli/mcp.go)
- [internal/frontend/cli/mcp_help_test.go](internal/frontend/cli/mcp_help_test.go)
- [internal/frontend/serve/capability_project.go](internal/frontend/serve/capability_project.go)
- [internal/frontend/serve/catalog.go](internal/frontend/serve/catalog.go)
- [internal/frontend/serve/mcp_parse_continuation_test.go](internal/frontend/serve/mcp_parse_continuation_test.go)
- [internal/frontend/serve/mcp_parse_node_test.go](internal/frontend/serve/mcp_parse_node_test.go)
- [internal/frontend/serve/mcp_parse_uv_dependency_test.go](internal/frontend/serve/mcp_parse_uv_dependency_test.go)
- [internal/frontend/serve/skill_invocation_catalog_test.go](internal/frontend/serve/skill_invocation_catalog_test.go)
- [internal/session/control/slash_test.go](internal/session/control/slash_test.go)

</details>



## Purpose and Scope
This page covers the core lifecycle mechanisms of the Model Context Protocol (MCP) extensibility stack within Reasonix (`internal/ext/plugin` and `internal/ext/mcpsetup`). It details the `Host` and `Client` state machines, stdio and Streamable HTTP/SSE transport implementations, the `reconnectingTransport` renew and restart logic [internal/ext/plugin/transport_reconnect.go:39-55](), modern 2026-07-28 protocol negotiation via `server/discover` [internal/ext/plugin/protocol_modern.go:16-42](), OAuth authentication flows [internal/ext/plugin/oauth.go:92-96](), `DisabledTools` policy enforcement [internal/ext/plugin/plugin.go:80-82](), status reporting sinks [desktop/frontend-next/src/ui/ServerRow.tsx:16-25](), and `mcpsetup.ParseArgs` command-line parsing [internal/ext/mcpsetup/argv.go:13-18]().

---

## 1. Host Architecture & Lifecycle State Machine

The plugin host orchestrates external MCP subprocesses and remote HTTP servers, adapting their JSON-RPC 2.0 tool registries into uniform `tool.Tool` implementations [internal/ext/plugin/plugin.go:1-7](). The `Spec` struct defines server configurations including transports, timeouts, environment overrides, and process isolation modes (`MCPProcessHost` vs `MCPProcessConfined`) [internal/ext/plugin/plugin.go:36-146]().

Diagram: Natural Language to Code Entity Space: Host Startup and Configuration Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Start["User Config / Project Declaration"]
        NL_Mode["Process Isolation Policy"]
    end
    
    subgraph "CodeEntitySpace"
        CE_Spec["plugin.Spec"] --> CE_Mode["plugin.ResolvedProcessMode()"]
        CE_Mode --> CE_Host["plugin.MCPProcessHost"]
        CE_Mode --> CE_Confined["plugin.MCPProcessConfined"]
        CE_Spec --> CE_Manager["mcplaunch.Manager"]
    end

    NL_Start --> CE_Spec
    NL_Mode --> CE_Mode
```
*Sources: [internal/ext/plugin/plugin.go:36-146](), [internal/ext/mcpsetup/argv.go:13-73]()*

### Process Modes and State Handling
Servers operate under distinct runtime states surfaced to frontends (`ready`, `standby`, `pending`, `failed`, `disabled`) [desktop/frontend-next/src/ui/ServerRow.tsx:16-25](). Local stdio servers default to `MCPProcessHost`, executing outside the agent command sandbox to allow interaction with local Keychain, LaunchServices, and browser tools (e.g., `chrome-devtools-mcp`) [internal/ext/plugin/plugin.go:40-49]().

Sources: [internal/ext/plugin/plugin.go:36-146](), [desktop/frontend-next/src/ui/ServerRow.tsx:16-25]()

---

## 2. Transports, Reconnection & Restart Policies

Reasonix abstracts underlying communication channels behind the internal `transport` interface, supporting Stdio subprocesses, Streamable HTTP POST endpoints, and SSE streams [internal/ext/plugin/plugin.go:1-7]().

Diagram: Natural Language to Code Entity Space: Reconnecting Transport Lifecycle
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Drop["Subprocess Crash / EOF / Connection Loss"]
        NL_Recovery["Automatic Rolling Backend Recovery"]
    end
    
    subgraph "CodeEntitySpace"
        CE_Trans["plugin.reconnectingTransport"] --> CE_Call["plugin.reconnectingTransport.call()"]
        CE_Call --> CE_Err["plugin.errTransportGone"]
        CE_Err --> CE_Renew["plugin.reconnectingTransport.renew()"]
        CE_Renew --> CE_Rebind["plugin.reconnectingTransport.rebindProgressLocked()"]
    end

    NL_Drop --> CE_Trans
    NL_Recovery --> CE_Renew
```
*Sources: [internal/ext/plugin/transport_reconnect.go:39-196]()*

### Reconnecting Transports (`reconnectingTransport`)
To survive unexpected subprocess exits or network drops, `plugin.reconnectingTransport` wraps connections in a stable handle with rolling backend semantics [internal/ext/plugin/transport_reconnect.go:39-55]().

- **`reconnectingTransport.call`**: Dispatches an RPC request [internal/ext/plugin/transport_reconnect.go:93-107](). When `errTransportGone` is encountered, it triggers `renew` to spawn a replacement connection, rebinds progress tokens, and retries the call [internal/ext/plugin/transport_reconnect.go:98-106]().
- **`reconnectingTransport.restart`**: Explicitly shuts down the active child process and establishes a fresh, un-handshaken connection bounded by startup budgets [internal/ext/plugin/transport_reconnect.go:208-223]().
- **Context Separation (`LifeCtx` vs `CallCtx`)**: `LifeCtx` scopes the lifetime of the plugin session, while `CallCtx` enforces per-call deadlines (`defaultCallTimeout` or tool-specific overrides in `Spec.ToolTimeouts`) [internal/ext/plugin/plugin.go:61-97](), [internal/ext/plugin/client_session.go:95-122]().

Sources: [internal/ext/plugin/transport_reconnect.go:39-223](), [internal/ext/plugin/client_session.go:21-122]()

---

## 3. Modern Protocol Negotiation & OAuth

### Modern Protocol Negotiation
Client connections evaluate protocol versions dynamically [internal/ext/plugin/protocol_modern.go:117-155](). Under the 2026-07-28 revision (`modernProtocolVersion`), the client skips the legacy `initialize` handshake and probes the server using `server/discover` (`discoverMethod`) [internal/ext/plugin/protocol_modern.go:16-42]().

- **`Client.probe`**: Sends `server/discover` carrying client metadata and capabilities (`clientMeta`) [internal/ext/plugin/protocol_modern.go:117-127]().
- **Fallback**: If the server returns an unsupported protocol version error or fails to answer (`errProbeUnanswered`), the client falls back to the legacy `initialize` handshake [internal/ext/plugin/protocol_modern.go:177-189]().

### OAuth Integration
HTTP transports integrate with `mcpOAuthClient` to manage bearer tokens, endpoint resource matching, and PKCE-authenticated authorization flows (`AuthorizeHTTPMCP`) [internal/ext/plugin/oauth.go:86-96](). During request execution, token validation and refresh handlers ensure valid credentials are injected before HTTP POST requests are dispatched [internal/ext/plugin/oauth.go:190-195]().

Sources: [internal/ext/plugin/protocol_modern.go:16-193](), [internal/ext/plugin/oauth.go:86-195]()

---

## 4. Disabled Tools & Schema Policy

MCP server specs can explicitly exclude tools via the `DisabledTools` field [internal/ext/plugin/plugin.go:80-82](). 

- **Filtering**: Tool registration pipelines intercept server-local names, filtering out entries specified in `DisabledTools` prior to exposing them in the tool registry.
- **Refusal Handling**: When an agent attempts to call a disabled tool, the runtime flags the execution with appropriate error codes, preventing unauthorized tool dispatch and returning a descriptive refusal notice.

Sources: [internal/ext/plugin/plugin.go:80-82]()

---

## 5. Status Sinks, Health Reporting & `mcpsetup` Argv Parsing

The host exposes real-time state through inspection methods and command-line parsers for manual server configuration.

### Status Sinks & UI Reporting
The frontend state maps server conditions (`ready`, `standby`, `pending`, `failed`) and tracks failed HTTP statuses (e.g., `401` triggering sign-in prompts) through `ServerRow` components [desktop/frontend-next/src/ui/ServerRow.tsx:16-105]().

### Argument Parsing (`mcpsetup.ParseArgs`)
`mcpsetup.ParseArgs` interprets command-line inputs for `reasonix mcp add`, mapping arguments, remote URLs, environment overrides (`--env`), and custom headers (`--header`) into validated `config.PluginEntry` objects [internal/ext/mcpsetup/argv.go:13-73]().

```go
// Example parsing logic signature in internal/ext/mcpsetup/argv.go:
func ParseArgs(args []string) (config.PluginEntry, error)
```

Sources: [internal/ext/mcpsetup/argv.go:13-112](), [desktop/frontend-next/src/ui/ServerRow.tsx:16-120]()

---

# Page: Plugin Packages & Install Sources

# Plugin Packages & Install Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/port/mock_ext.ts](desktop/frontend-next/src/port/mock_ext.ts)
- [desktop/frontend-next/src/port/plugin.ts](desktop/frontend-next/src/port/plugin.ts)
- [desktop/frontend-next/src/styles/settings-disabled.test.ts](desktop/frontend-next/src/styles/settings-disabled.test.ts)
- [desktop/frontend-next/src/ui/AddPlugin.tsx](desktop/frontend-next/src/ui/AddPlugin.tsx)
- [desktop/frontend-next/src/ui/AddServer.tsx](desktop/frontend-next/src/ui/AddServer.tsx)
- [desktop/frontend-next/src/ui/Packages.tsx](desktop/frontend-next/src/ui/Packages.tsx)
- [desktop/frontend-next/src/ui/RuntimeReload.tsx](desktop/frontend-next/src/ui/RuntimeReload.tsx)
- [desktop/frontend-next/src/ui/addplugin-result-recovery.interaction.test.tsx](desktop/frontend-next/src/ui/addplugin-result-recovery.interaction.test.tsx)
- [desktop/frontend-next/src/ui/addserver-connection.interaction.test.tsx](desktop/frontend-next/src/ui/addserver-connection.interaction.test.tsx)
- [desktop/frontend-next/src/ui/addserver-controls.interaction.test.tsx](desktop/frontend-next/src/ui/addserver-controls.interaction.test.tsx)
- [desktop/frontend-next/src/ui/addserver-partial-install.interaction.test.tsx](desktop/frontend-next/src/ui/addserver-partial-install.interaction.test.tsx)
- [desktop/frontend-next/src/ui/addserver-partial-retry.interaction.test.tsx](desktop/frontend-next/src/ui/addserver-partial-retry.interaction.test.tsx)
- [desktop/frontend-next/src/ui/addserver-result-retry.interaction.test.tsx](desktop/frontend-next/src/ui/addserver-result-retry.interaction.test.tsx)
- [desktop/frontend-next/src/ui/addserver-scope-keyboard.interaction.test.tsx](desktop/frontend-next/src/ui/addserver-scope-keyboard.interaction.test.tsx)
- [desktop/frontend-next/src/ui/install-inspection-shortcut.interaction.test.tsx](desktop/frontend-next/src/ui/install-inspection-shortcut.interaction.test.tsx)
- [desktop/frontend-next/src/ui/packages-copy.interaction.test.tsx](desktop/frontend-next/src/ui/packages-copy.interaction.test.tsx)
- [desktop/frontend-next/src/ui/packages-export-copy.interaction.test.tsx](desktop/frontend-next/src/ui/packages-export-copy.interaction.test.tsx)
- [desktop/frontend-next/src/ui/packages.interaction.test.tsx](desktop/frontend-next/src/ui/packages.interaction.test.tsx)
- [desktop/frontend-next/src/ui/plugin-commit-preview.interaction.test.tsx](desktop/frontend-next/src/ui/plugin-commit-preview.interaction.test.tsx)
- [desktop/frontend-next/src/ui/preview-truncated.interaction.test.tsx](desktop/frontend-next/src/ui/preview-truncated.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-layers.interaction.test.tsx](desktop/frontend-next/src/ui/settings-layers.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-package-reload.interaction.test.tsx](desktop/frontend-next/src/ui/settings-package-reload.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-plugin-toggle-reload.interaction.test.tsx](desktop/frontend-next/src/ui/settings-plugin-toggle-reload.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-runtime-reload.interaction.test.tsx](desktop/frontend-next/src/ui/settings-runtime-reload.interaction.test.tsx)
- [internal/base/textutil/classify.go](internal/base/textutil/classify.go)
- [internal/base/textutil/preview.go](internal/base/textutil/preview.go)
- [internal/base/textutil/preview_test.go](internal/base/textutil/preview_test.go)
- [internal/contract/config/edit.go](internal/contract/config/edit.go)
- [internal/contract/config/edit_test.go](internal/contract/config/edit_test.go)
- [internal/ext/extension/protocol/dto_lifecycle.go](internal/ext/extension/protocol/dto_lifecycle.go)
- [internal/ext/extension/sidecar/client.go](internal/ext/extension/sidecar/client.go)
- [internal/ext/extension/sidecar/tools.go](internal/ext/extension/sidecar/tools.go)
- [internal/ext/installsource/apply.go](internal/ext/installsource/apply.go)
- [internal/ext/installsource/doc.go](internal/ext/installsource/doc.go)
- [internal/ext/installsource/errors.go](internal/ext/installsource/errors.go)
- [internal/ext/installsource/http.go](internal/ext/installsource/http.go)
- [internal/ext/installsource/http_diagnostic_test.go](internal/ext/installsource/http_diagnostic_test.go)
- [internal/ext/installsource/http_review_test.go](internal/ext/installsource/http_review_test.go)
- [internal/ext/installsource/http_size_test.go](internal/ext/installsource/http_size_test.go)
- [internal/ext/installsource/install_source.go](internal/ext/installsource/install_source.go)
- [internal/ext/installsource/install_source_test.go](internal/ext/installsource/install_source_test.go)
- [internal/ext/installsource/link_path_alias_test.go](internal/ext/installsource/link_path_alias_test.go)
- [internal/ext/installsource/linked_plugin_remove_test.go](internal/ext/installsource/linked_plugin_remove_test.go)
- [internal/ext/installsource/mcp.go](internal/ext/installsource/mcp.go)
- [internal/ext/installsource/mcp_transport_test.go](internal/ext/installsource/mcp_transport_test.go)
- [internal/ext/installsource/plan.go](internal/ext/installsource/plan.go)
- [internal/ext/installsource/plugin_package.go](internal/ext/installsource/plugin_package.go)
- [internal/ext/installsource/plugin_supersede_test.go](internal/ext/installsource/plugin_supersede_test.go)
- [internal/ext/installsource/preview.go](internal/ext/installsource/preview.go)
- [internal/ext/installsource/preview_actions_test.go](internal/ext/installsource/preview_actions_test.go)
- [internal/ext/installsource/preview_test.go](internal/ext/installsource/preview_test.go)
- [internal/ext/installsource/shown_sentence.go](internal/ext/installsource/shown_sentence.go)
- [internal/ext/installsource/shown_sentence_test.go](internal/ext/installsource/shown_sentence_test.go)
- [internal/ext/installsource/skill.go](internal/ext/installsource/skill.go)
- [internal/ext/installsource/skill_root_alias_test.go](internal/ext/installsource/skill_root_alias_test.go)
- [internal/ext/installsource/types.go](internal/ext/installsource/types.go)
- [internal/ext/market/theme_gate_test.go](internal/ext/market/theme_gate_test.go)
- [internal/ext/modhost/module_test.go](internal/ext/modhost/module_test.go)
- [internal/ext/modhost/sidecar_test.go](internal/ext/modhost/sidecar_test.go)
- [internal/ext/pluginpkg/agent_directories_test.go](internal/ext/pluginpkg/agent_directories_test.go)
- [internal/ext/pluginpkg/agent_names.go](internal/ext/pluginpkg/agent_names.go)
- [internal/ext/pluginpkg/agent_names_test.go](internal/ext/pluginpkg/agent_names_test.go)
- [internal/ext/pluginpkg/agent_residency.go](internal/ext/pluginpkg/agent_residency.go)
- [internal/ext/pluginpkg/agent_residency_unix_test.go](internal/ext/pluginpkg/agent_residency_unix_test.go)
- [internal/ext/pluginpkg/claude_compat.go](internal/ext/pluginpkg/claude_compat.go)
- [internal/ext/pluginpkg/claude_modules_test.go](internal/ext/pluginpkg/claude_modules_test.go)
- [internal/ext/pluginpkg/installed_compat.go](internal/ext/pluginpkg/installed_compat.go)
- [internal/ext/pluginpkg/manifest_v1.go](internal/ext/pluginpkg/manifest_v1.go)
- [internal/ext/pluginpkg/manifest_v2.go](internal/ext/pluginpkg/manifest_v2.go)
- [internal/ext/pluginpkg/parse_scan_test.go](internal/ext/pluginpkg/parse_scan_test.go)
- [internal/ext/pluginpkg/pluginpkg.go](internal/ext/pluginpkg/pluginpkg.go)
- [internal/ext/pluginpkg/root_diagnostics_test.go](internal/ext/pluginpkg/root_diagnostics_test.go)
- [internal/ext/pluginpkg/shown_sentences_test.go](internal/ext/pluginpkg/shown_sentences_test.go)
- [internal/ext/pluginpkg/skill_names.go](internal/ext/pluginpkg/skill_names.go)
- [internal/ext/pluginpkg/theme_glob_files_test.go](internal/ext/pluginpkg/theme_glob_files_test.go)
- [internal/frontend/cli/plugin_agents_test.go](internal/frontend/cli/plugin_agents_test.go)
- [internal/frontend/cli/plugin_root_diagnostics_test.go](internal/frontend/cli/plugin_root_diagnostics_test.go)
- [internal/frontend/serve/plugins_agent_directories_test.go](internal/frontend/serve/plugins_agent_directories_test.go)
- [internal/frontend/serve/plugins_agent_residency_test.go](internal/frontend/serve/plugins_agent_residency_test.go)
- [internal/frontend/serve/plugins_root_diagnostics_test.go](internal/frontend/serve/plugins_root_diagnostics_test.go)
- [internal/frontend/serve/plugins_theme_glob_test.go](internal/frontend/serve/plugins_theme_glob_test.go)
- [internal/runtime/agent/install_source_refusal_test.go](internal/runtime/agent/install_source_refusal_test.go)

</details>



## Purpose and Scope
This page details the architecture of Reasonix's plugin package management and install source resolution systems. It covers native manifest parsing, strict decoding, Codex/Claude compatibility layers, and marketplace discovery (`internal/ext/installsource/plugin_package.go`, `internal/ext/pluginpkg`) [internal/ext/pluginpkg/pluginpkg.go:1-6](), install planning, risk evaluation, and application pipelines for MCP servers, skills, and plugin packages (`internal/ext/installsource`) [internal/ext/installsource/install_source.go:1-5](), as well as frontend management surfaces and command-line interfaces.

---

## 1. Plugin Package Manifests & Compatibility Layer (`internal/ext/pluginpkg`)

The `internal/ext/pluginpkg` package manages the discovery, parsing, and normalization of plugin bundles on disk [internal/ext/pluginpkg/pluginpkg.go:1-6](). It supports native Reasonix v2 manifests as well as compatibility layers for Codex and Claude package ecosystems [internal/ext/pluginpkg/installed_compat.go:33-78]().

### Manifest Types & Strict Decoding
Reasonix scans plugin roots for three recognized manifest filenames [internal/ext/pluginpkg/pluginpkg.go:28-31]():
- `reasonix-plugin.json`: Native v2 manifest (`apiVersion: "reasonix.io/plugin/v2"`) [internal/ext/pluginpkg/manifest_v1.go:74-89]().
- `.codex-plugin/plugin.json`: Codex compatibility format [internal/ext/pluginpkg/pluginpkg.go:30]().
- `.claude-plugin/plugin.json`: Claude compatibility format [internal/ext/pluginpkg/pluginpkg.go:31]().

Native manifests use strict JSON decoding via `strictDecode` (`json.Decoder.DisallowUnknownFields`) to reject unrecognized keys, ensuring typos in nested structures (`contributes`, `runtime`, `hooks`) produce immediate configuration errors [internal/ext/pluginpkg/manifest_v1.go:102-114]().

### Claude Marketplace Integration
When installing from a GitHub repository, `planGitHubPluginPackage` checks for local package manifests and falls back to parsing Claude marketplace manifests (`.claude-plugin/marketplace.json`) [internal/ext/installsource/plugin_package.go:46-83](). The marketplace reader validates entry names, checks for duplicate identifiers, and pins specific repository commits to ensure immutable snapshot evaluation [internal/ext/installsource/plugin_package.go:109-191]().

**Diagram: Natural Language Space to Code Entity Space — Plugin Package Planning & Parsing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["UserInstallsPluginPackage[\"reasonix plugin install https://github.com/acme/review-kit\"]"]
    end

    subgraph "Code Entity Space"
        Tool["installsource.NewTool"] --> Plan["installsource.planGitHubPluginPackage"]
        Plan --> Parse["pluginpkg.ParseDir"]
        Parse --> Strict["pluginpkg.strictDecode"]
        Plan --> Market["installsource.planClaudeMarketplace"]
        Market --> Manifest["pluginpkg.sniffManifestAPIVersion"]
    end

    User --> Tool
```
*Sources: [internal/ext/installsource/plugin_package.go:46-107](), [internal/ext/pluginpkg/manifest_v1.go:85-114]()*

---

## 2. Install Sources & Planning Engine (`internal/ext/installsource`)

The `internal/ext/installsource` package provides a unified execution tool (`installsource.Tool`) registered with the agent's core tool Registry [internal/ext/installsource/install_source.go:75-138]().

### The Plan-First Contract
All installation flows follow a strict two-phase pattern:
1. **Planning (`plan.go`)**: The tool parses the request source (`auto`, `skill`, `mcp`, `plugin`), resolves local paths or clones remote repositories securely (with SSRF protection), and returns a list of candidate actions complete with assigned risk levels and a unique `planId` [internal/ext/installsource/install_source.go:140-145](), [internal/ext/installsource/plan.go:24-44]().
2. **Application (`apply.go`)**: When `apply=true` is passed alongside the approved `planId`, the engine executes the side effects (copying files, updating TOML configs, and establishing MCP connections) [internal/ext/installsource/install_source.go:140-145]().

**Diagram: Natural Language Space to Code Entity Space — Install Planning Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Command["ExecuteInstallToolRequest[\"install_source {source: 'npx -y @modelcontextprotocol/server-github', apply: false}\"]"]
    end

    subgraph "Code Entity Space"
        Tool["installsource.Tool.Execute"] --> Plan["installsource.Tool.plan"]
        Plan --> PlanURL["installsource.Tool.planURL"]
        Plan --> PlanLocal["installsource.Tool.planLocal"]
        Plan --> PackageMCP["installsource.Tool.packageMCPAction"]
        PackageMCP --> ActionDTO["installsource.action"]
    end

    Command --> Tool
```
*Sources: [internal/ext/installsource/install_source.go:140-145](), [internal/ext/installsource/plan.go:24-44](), [internal/ext/installsource/mcp.go:146-172]()*

---

## 3. Risk Evaluation & Security Gates

Every planned action is evaluated for security risks, returning a `RiskLevel` (`RiskLow`, `RiskMedium`, `RiskHigh`) and descriptive `RiskReasons` [internal/ext/installsource/skill.go:56-75](), [internal/ext/installsource/mcp.go:69-89]().

### MCP Server Risk Rules (`mcp.go`)
- **Authentication Headers**: Entries containing credential-like keys or values in `headers` are flagged for egress risk [internal/ext/installsource/mcp.go:72-80]().
- **Startup Tiers**: Servers configured with `tier = "eager"` block agent startup until handshakes complete, elevating their risk classification to `High` [internal/ext/installsource/mcp.go:81-84]().

### Skill & Path Confinement (`skill.go`)
- **Symlinks & Directories**: Copying directories or linking symlinks pointing to foreign paths triggers medium or high risk classifications [internal/ext/installsource/skill.go:58-74]().
- **Boundary Checks**: Absolute source paths located outside the active project root or user home directory automatically trigger `RiskHigh` gates [internal/ext/installsource/skill.go:110-122]().

*Sources: [internal/ext/installsource/skill.go:56-122](), [internal/ext/installsource/mcp.go:69-89]()*

---

## 4. Application, Persistence & Verification

Once an install plan is approved by the host environment or user interface, the application phase commits the changes [internal/ext/installsource/install_source.go:140-145]().

### Execution Handlers & Verification
- **Skill Registration (`apply.go`)**: Appends custom search paths to configuration files (`reasonix.toml`) and builds a fresh skill store index via `skill.New` [internal/ext/installsource/skill.go:162-188]().
- **MCP Server Upsert (`mcp.go`)**: Persists server entries into configuration files and invokes the host-provided `ConnectMCP` callback [internal/ext/installsource/install_source.go:36-39](). If persistence fails, the host executes the returned `Disconnect` cleanup function to prevent "ghost install" states [internal/ext/installsource/install_source.go:28-34]().
- **Plugin Packages**: Clones or unpacks archives, writes package inventory metadata to `~/.reasonix/plugin-packages.json`, and indexes contributed capabilities.

*Sources: [internal/ext/installsource/install_source.go:28-39](), [internal/ext/installsource/skill.go:162-188]()*

---

## 5. Frontend UI & CLI Integration

Package management and install sources are exposed through both command-line utilities and graphical desktop studio panels.

### CLI Commands (`reasonix plugin`)
The CLI provides terminal-based lifecycle management:
- `reasonix plugin install <source>`: Parses install flags (`--yes`, `--dry-run`, `--link`, `--replace`) and executes plans [internal/frontend/cli/plugin.go:66-91]().
- `reasonix plugin list`: Inspects installed packages and enablement status [internal/frontend/cli/plugin.go:196-222]().
- `reasonix plugin show <name>`: Displays parsed manifests, tools, hooks, and contributed capabilities [internal/frontend/cli/plugin.go:224-251]().

### Desktop Studio Surfaces
The desktop frontend provides rich React interfaces for packages (`desktop/frontend-next/src/ui/Packages.tsx`) [desktop/frontend-next/src/ui/Packages.tsx:20-62]() and MCP server setup (`desktop/frontend-next/src/ui/AddPlugin.tsx`, `AddServer.tsx`) [desktop/frontend-next/src/ui/AddPlugin.tsx:43-101](), [desktop/frontend-next/src/ui/AddServer.tsx:35-76](), featuring inline update previews, risk breakdown displays, scope toggles (`user` vs `project`), and asynchronous plan-and-apply validation flows.

*Sources: [desktop/frontend-next/src/ui/Packages.tsx:20-62](), [desktop/frontend-next/src/ui/AddPlugin.tsx:43-101](), [desktop/frontend-next/src/ui/AddServer.tsx:35-76](), [internal/frontend/cli/plugin.go:66-251]()*

---

# Page: Extension Runtime & Go SDK

# Extension Runtime & Go SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CAPABILITY_DIAGNOSTICS.md](docs/CAPABILITY_DIAGNOSTICS.md)
- [docs/CHILD_FILE_VIEW_SECURITY.md](docs/CHILD_FILE_VIEW_SECURITY.md)
- [docs/EXTENSIONS.md](docs/EXTENSIONS.md)
- [docs/EXTENSION_PROTOCOL.generated.md](docs/EXTENSION_PROTOCOL.generated.md)
- [docs/EXTENSION_PROTOCOL.md](docs/EXTENSION_PROTOCOL.md)
- [docs/EXTENSION_RUNTIME_V2.md](docs/EXTENSION_RUNTIME_V2.md)
- [docs/EXTENSION_RUNTIME_V2_PERF.md](docs/EXTENSION_RUNTIME_V2_PERF.md)
- [docs/MARKET_AUTHOR_GUIDE.md](docs/MARKET_AUTHOR_GUIDE.md)
- [docs/PLUGIN_PACKAGES.md](docs/PLUGIN_PACKAGES.md)
- [docs/SKILLS.md](docs/SKILLS.md)
- [internal/assembly/boot/effect_fileview_owner_test.go](internal/assembly/boot/effect_fileview_owner_test.go)
- [internal/assembly/boot/effect_mod_rulings_test.go](internal/assembly/boot/effect_mod_rulings_test.go)
- [internal/assembly/boot/effect_mod_withheld_test.go](internal/assembly/boot/effect_mod_withheld_test.go)
- [internal/assembly/boot/effect_shared_project_skill_test.go](internal/assembly/boot/effect_shared_project_skill_test.go)
- [internal/assembly/boot/effect_skill_requires_mcp_test.go](internal/assembly/boot/effect_skill_requires_mcp_test.go)
- [internal/assembly/boot/effect_switch_interceptor_test.go](internal/assembly/boot/effect_switch_interceptor_test.go)
- [internal/assembly/boot/extension_notice_test.go](internal/assembly/boot/extension_notice_test.go)
- [internal/assembly/boot/prompt_policy.go](internal/assembly/boot/prompt_policy.go)
- [internal/assembly/boot/rebuild_subgraph.go](internal/assembly/boot/rebuild_subgraph.go)
- [internal/assembly/boot/runtime.go](internal/assembly/boot/runtime.go)
- [internal/assembly/boot/testdata/golden/system_prompt.txt](internal/assembly/boot/testdata/golden/system_prompt.txt)
- [internal/contract/config/mods_config.go](internal/contract/config/mods_config.go)
- [internal/contract/config/mods_limits_test.go](internal/contract/config/mods_limits_test.go)
- [internal/contract/tool/provenance.go](internal/contract/tool/provenance.go)
- [internal/contract/tool/provenance_test.go](internal/contract/tool/provenance_test.go)
- [internal/ext/extension/dispatch/answer_test.go](internal/ext/extension/dispatch/answer_test.go)
- [internal/ext/extension/dispatch/dispatch.go](internal/ext/extension/dispatch/dispatch.go)
- [internal/ext/extension/dispatch/tighten_only_test.go](internal/ext/extension/dispatch/tighten_only_test.go)
- [internal/ext/extension/protocol/dto_intercept.go](internal/ext/extension/protocol/dto_intercept.go)
- [internal/ext/extension/protocol/enums.go](internal/ext/extension/protocol/enums.go)
- [internal/ext/extension/protocol/schema.generated.json](internal/ext/extension/protocol/schema.generated.json)
- [internal/ext/extension/protocol/schema_hash.generated.go](internal/ext/extension/protocol/schema_hash.generated.go)
- [internal/ext/extension/protocol/validate.go](internal/ext/extension/protocol/validate.go)
- [internal/ext/modhost/harness_test.go](internal/ext/modhost/harness_test.go)
- [internal/ext/modhost/host/host.mjs](internal/ext/modhost/host/host.mjs)
- [internal/ext/modhost/host_test.go](internal/ext/modhost/host_test.go)
- [internal/ext/modhost/script.go](internal/ext/modhost/script.go)
- [internal/ext/modhost/script_test.go](internal/ext/modhost/script_test.go)
- [internal/runtime/agent/child_registry.go](internal/runtime/agent/child_registry.go)
- [internal/runtime/agent/extensions.go](internal/runtime/agent/extensions.go)
- [internal/runtime/agent/file_views_test.go](internal/runtime/agent/file_views_test.go)
- [internal/runtime/agent/mcp_identity_allowlist_test.go](internal/runtime/agent/mcp_identity_allowlist_test.go)
- [internal/runtime/agent/spawned_provenance_test.go](internal/runtime/agent/spawned_provenance_test.go)
- [internal/runtime/delegation/provenance_test.go](internal/runtime/delegation/provenance_test.go)
- [internal/runtime/usecap/local_binding_test.go](internal/runtime/usecap/local_binding_test.go)
- [internal/runtime/usecap/usecapability.go](internal/runtime/usecap/usecapability.go)
- [internal/tools/builtin/fileviews_binding.go](internal/tools/builtin/fileviews_binding.go)
- [internal/tools/builtin/fileviews_binding_test.go](internal/tools/builtin/fileviews_binding_test.go)
- [internal/tools/builtin/provenance_test.go](internal/tools/builtin/provenance_test.go)
- [sdk/go/types_generated.go](sdk/go/types_generated.go)

</details>



## Purpose and Scope

This page details the implementation of the Extension Protocol v2 runtime located in `internal/ext/extension` and its official Go SDK located in `sdk/go`. The extension subsystem provides an isolated sidecar process architecture communicating via strict JSON-RPC 2.0 framed as NDJSON over stdio. It manages extension lifecycles, host-side interceptor dispatch, warning and error categorizations, effect scopes, narrow subgraph rebuilding, and provider/UI integrations.

Sources: [sdk/go/sdk.go:1-21](), [internal/ext/extension/dispatch/dispatch.go:1-17]()

---

## Sidecar Runtime & Subgraph Rebuilding

Extensions run as separate sidecar processes launched by the Reasonix host. The runtime subsystem parses configuration manifests, formulates runtime plans, and orchestrates sidecar process lifecycles. When configurations or plugins change dynamically, the kernel performs narrow subgraph rebuilding (`tryRebuildSubgraph`) without requiring a full engine restart.

```mermaid
graph TD
    A["Natural Language Space: Parse Extension Manifest & Runtime Plan"] --> B["Code Entity Space: internal/assembly/boot.tryRebuildSubgraph"]
    B --> C["Code Entity Space: extension.DiffRuntimePlan"]
    C --> D["Code Entity Space: sidecar.StartPackagesWithPlan"]
    D --> E["Code Entity Space: controller.ReplaceExtensions"]
```
*Figure 1: Bridging Configuration to Subgraph Rebuilding*

Sources: [internal/assembly/boot/rebuild_subgraph.go:18-55](), [sdk/go/README.md:1-10]()

---

## Dispatch, Warning Categories & Error Policies

The `dispatch` subpackage (`internal/ext/extension/dispatch`) manages the frozen interceptor chain, route replacements, and failure isolation. A `Dispatcher` is immutable after construction via `New`, allowing concurrent agent turns to dispatch through it without locking.

```mermaid
graph TD
    A["Incoming Payload"] --> B["dispatch.Dispatcher.Intercept"]
    B --> C{"Is Extension Required?"}
    C -->|Yes| D["Return FailureError on Timeout/Crash"]
    C -->|No| E["Log Warning & Skip Optional Extension"]
    E --> F["Continue Interceptor Chain"]
```
*Figure 2: Interceptor Dispatch and Error Isolation Flow*

Sources: [internal/ext/extension/dispatch/dispatch.go:129-169](), [internal/ext/extension/dispatch/warning_categories_test.go:15-82]()

---

## Go SDK Protocol & Concurrency Model

The Go SDK (`sdk/go`) provides a standard-library-only module implementing Extension Protocol v2. The SDK owns the wire framing, the handshake barrier, and the shutdown sequence. An extension implements the `Handler` interface, and optionally `Provider`, `UIHandler`, and `InterceptorFunc` callbacks configured via `Options`.

```mermaid
graph TD
    A["Natural Language Space: Implement Extension Handlers & Callbacks"] --> B["Code Entity Space: extension.Serve"]
    B --> C["Code Entity Space: extension.Handler.Initialize"]
    C --> D["Code Entity Space: extension.InterceptorFunc"]
    D --> E["Code Entity Space: extension.Provider.Stream"]
```
*Figure 3: Bridging SDK Callbacks to Execution Flow*

After `Initialize` completes, the SDK may invoke up to 32 inbound callbacks concurrently. Extensions must synchronize any mutable state shared across these concurrent callbacks using mutexes or channels.

Sources: [sdk/go/sdk.go:40-158](), [sdk/go/README.md:71-84]()

---

## Reference Example & Conformance Suite

The `fullsidecar` reference example (`sdk/go/examples/fullsidecar`) demonstrates every Extension Protocol v2 contribution kind, including input rewriting, tool interception (`tool.before`), system-prompt strategy replacement (`system_prompt.build`), an extension-hosted streaming provider, and structured UI actions and forms.

The host test suite in `internal/assembly/boot/effect_fullsidecar_test.go` builds the SDK example and verifies its installed host surfaces, configuration integration, and process cleanup across lifecycle phases.

Sources: [sdk/go/examples/fullsidecar/main.go:36-106](), [internal/assembly/boot/effect_fullsidecar_test.go:79-138]()

---

## Generated Protocol Types & Sync

Wire DTOs, method names, frozen protocol limits, and error tables are defined in `sdk/go/types_generated.go`. This file is automatically generated from the host's frozen protocol registry via `extension-protocol-gen`.

Sources: [sdk/go/types_generated.go:1-33](), [sdk/go/README.md:147-152]()

---

# Page: Theme Packs & Extension Market

# Theme Packs & Extension Market

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/perf/surface-opacity.mjs](desktop/frontend-next/perf/surface-opacity.mjs)
- [desktop/frontend-next/perf/syntax-mount.tsx](desktop/frontend-next/perf/syntax-mount.tsx)
- [desktop/frontend-next/perf/syntax-tokens.mjs](desktop/frontend-next/perf/syntax-tokens.mjs)
- [desktop/frontend-next/src/orphan.test.ts](desktop/frontend-next/src/orphan.test.ts)
- [desktop/frontend-next/src/port/market.ts](desktop/frontend-next/src/port/market.ts)
- [desktop/frontend-next/src/port/mock_market.ts](desktop/frontend-next/src/port/mock_market.ts)
- [desktop/frontend-next/src/port/sse_ext.ts](desktop/frontend-next/src/port/sse_ext.ts)
- [desktop/frontend-next/src/styles/TOKENS.md](desktop/frontend-next/src/styles/TOKENS.md)
- [desktop/frontend-next/src/styles/settings-type.css](desktop/frontend-next/src/styles/settings-type.css)
- [desktop/frontend-next/src/styles/settings-type.test.ts](desktop/frontend-next/src/styles/settings-type.test.ts)
- [desktop/frontend-next/src/styles/tokens.css](desktop/frontend-next/src/styles/tokens.css)
- [desktop/frontend-next/src/ui/CodeEditor.tsx](desktop/frontend-next/src/ui/CodeEditor.tsx)
- [desktop/frontend-next/src/ui/Market.interaction.test.tsx](desktop/frontend-next/src/ui/Market.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Market.tsx](desktop/frontend-next/src/ui/Market.tsx)
- [desktop/frontend-next/src/ui/MarketConfirm.feedback.interaction.test.tsx](desktop/frontend-next/src/ui/MarketConfirm.feedback.interaction.test.tsx)
- [desktop/frontend-next/src/ui/MarketConfirm.tsx](desktop/frontend-next/src/ui/MarketConfirm.tsx)
- [desktop/frontend-next/src/ui/MarketOwn.apply.interaction.test.tsx](desktop/frontend-next/src/ui/MarketOwn.apply.interaction.test.tsx)
- [desktop/frontend-next/src/ui/MarketOwn.interaction.test.tsx](desktop/frontend-next/src/ui/MarketOwn.interaction.test.tsx)
- [desktop/frontend-next/src/ui/MarketOwn.result-retry.interaction.test.tsx](desktop/frontend-next/src/ui/MarketOwn.result-retry.interaction.test.tsx)
- [desktop/frontend-next/src/ui/MarketOwn.review-refresh.interaction.test.tsx](desktop/frontend-next/src/ui/MarketOwn.review-refresh.interaction.test.tsx)
- [desktop/frontend-next/src/ui/MarketOwn.tsx](desktop/frontend-next/src/ui/MarketOwn.tsx)
- [desktop/frontend-next/src/ui/MarketPublish.connection.interaction.test.tsx](desktop/frontend-next/src/ui/MarketPublish.connection.interaction.test.tsx)
- [desktop/frontend-next/src/ui/MarketPublish.draft.interaction.test.tsx](desktop/frontend-next/src/ui/MarketPublish.draft.interaction.test.tsx)
- [desktop/frontend-next/src/ui/MarketPublish.form-connection.interaction.test.tsx](desktop/frontend-next/src/ui/MarketPublish.form-connection.interaction.test.tsx)
- [desktop/frontend-next/src/ui/MarketPublish.tsx](desktop/frontend-next/src/ui/MarketPublish.tsx)
- [desktop/frontend-next/src/ui/ThemeImport.tsx](desktop/frontend-next/src/ui/ThemeImport.tsx)
- [desktop/frontend-next/src/ui/addplugin-failed-reload.interaction.test.tsx](desktop/frontend-next/src/ui/addplugin-failed-reload.interaction.test.tsx)
- [desktop/frontend-next/src/ui/chrome-fold.interaction.test.tsx](desktop/frontend-next/src/ui/chrome-fold.interaction.test.tsx)
- [desktop/frontend-next/src/ui/chrome-open-project.interaction.test.tsx](desktop/frontend-next/src/ui/chrome-open-project.interaction.test.tsx)
- [desktop/frontend-next/src/ui/drafts.test.ts](desktop/frontend-next/src/ui/drafts.test.ts)
- [desktop/frontend-next/src/ui/drafts.ts](desktop/frontend-next/src/ui/drafts.ts)
- [desktop/frontend-next/src/ui/pane-startup-reads.interaction.test.tsx](desktop/frontend-next/src/ui/pane-startup-reads.interaction.test.tsx)
- [desktop/frontend-next/src/ui/queue-composer.interaction.test.tsx](desktop/frontend-next/src/ui/queue-composer.interaction.test.tsx)
- [desktop/frontend-next/src/ui/queue-escape.interaction.test.tsx](desktop/frontend-next/src/ui/queue-escape.interaction.test.tsx)
- [desktop/frontend-next/src/ui/queue-send-now.interaction.test.tsx](desktop/frontend-next/src/ui/queue-send-now.interaction.test.tsx)
- [desktop/frontend-next/src/ui/queueactions.ts](desktop/frontend-next/src/ui/queueactions.ts)
- [desktop/frontend-next/src/ui/settings-own-install.interaction.test.tsx](desktop/frontend-next/src/ui/settings-own-install.interaction.test.tsx)
- [desktop/frontend-next/src/ui/theme-feedback.interaction.test.tsx](desktop/frontend-next/src/ui/theme-feedback.interaction.test.tsx)
- [desktop/frontend-next/src/ui/theme-import-app.interaction.test.tsx](desktop/frontend-next/src/ui/theme-import-app.interaction.test.tsx)
- [desktop/frontend-next/src/ui/theme-import-owner.interaction.test.tsx](desktop/frontend-next/src/ui/theme-import-owner.interaction.test.tsx)
- [desktop/frontend-next/src/ui/theme-import.interaction.test.tsx](desktop/frontend-next/src/ui/theme-import.interaction.test.tsx)
- [desktop/frontend-next/src/ui/theme-inventory-app.interaction.test.tsx](desktop/frontend-next/src/ui/theme-inventory-app.interaction.test.tsx)
- [desktop/frontend-next/src/ui/theme-inventory-owner.interaction.test.tsx](desktop/frontend-next/src/ui/theme-inventory-owner.interaction.test.tsx)
- [desktop/frontend-next/src/ui/theme.test.ts](desktop/frontend-next/src/ui/theme.test.ts)
- [desktop/frontend-next/src/ui/theme.ts](desktop/frontend-next/src/ui/theme.ts)
- [desktop/frontend-next/src/ui/useDraft.ts](desktop/frontend-next/src/ui/useDraft.ts)
- [desktop/frontend-next/src/ui/useThemeInventory.ts](desktop/frontend-next/src/ui/useThemeInventory.ts)
- [desktop/frontend-next/tools/settings-type-sweep.mjs](desktop/frontend-next/tools/settings-type-sweep.mjs)
- [docs/THEME_AUTHOR_GUIDE.md](docs/THEME_AUTHOR_GUIDE.md)
- [docs/THEME_PACK.md](docs/THEME_PACK.md)
- [docs/theme-pack.schema.json](docs/theme-pack.schema.json)
- [internal/ext/market/client.go](internal/ext/market/client.go)
- [internal/ext/market/client_test.go](internal/ext/market/client_test.go)
- [internal/ext/market/doc.go](internal/ext/market/doc.go)
- [internal/ext/market/own_result_recovery_test.go](internal/ext/market/own_result_recovery_test.go)
- [internal/ext/market/own_test.go](internal/ext/market/own_test.go)
- [internal/ext/theme/plugin_warnings_test.go](internal/ext/theme/plugin_warnings_test.go)
- [internal/ext/theme/surface_opacity_test.go](internal/ext/theme/surface_opacity_test.go)
- [internal/ext/theme/theme.go](internal/ext/theme/theme.go)
- [internal/ext/theme/tokens.go](internal/ext/theme/tokens.go)
- [internal/ext/theme/tokens_test.go](internal/ext/theme/tokens_test.go)
- [internal/frontend/serve/market.go](internal/frontend/serve/market.go)
- [internal/frontend/serve/market_test.go](internal/frontend/serve/market_test.go)
- [internal/frontend/serve/plugins_failed_reload_test.go](internal/frontend/serve/plugins_failed_reload_test.go)
- [release-notes/studio/unreleased/14679-primary-action-ink.md](release-notes/studio/unreleased/14679-primary-action-ink.md)

</details>



This page covers section 5.4 of the Reasonix architecture: theme tokens and theme packs (`internal/ext/theme`), the market client and install flow (`internal/ext/market`), registry validation logic in the crash-report worker (`workers/crash-report`), and the desktop Market/MarketPublish UI (`desktop/frontend-next/src/ui/Market.tsx`).

---

## 1. Overview & Scope

The Reasonix extensibility pipeline provides a unified approach for sharing capabilities across installations. While skills, plugins, and MCP servers extend kernel actions and tools, **theme packs** customize the visual presentation of both the desktop shell and supported frontends. 

The Extension Market connects publishers to local kernel instances via the serve hub and desktop UI. It enforces strict source pinning, cryptographic content hashing, and server-side validation to guarantee secure package distribution.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL1["Publish theme pack"]
    NL2["Browse community marketplace"]
    NL3["Apply custom design tokens"]
  end

  subgraph "Code Entity Space"
    CE1["internal/ext/theme/tokens.go"]
    CE2["internal/ext/market/client.go"]
    CE3["desktop/frontend-next/src/ui/Market.tsx"]
    CE4["desktop/frontend-next/src/ui/theme.ts"]
  end

  NL1 --> CE2
  NL2 --> CE3
  NL3 --> CE1
  NL3 --> CE4
```

Sources: `desktop/frontend-next/src/ui/Market.tsx`, `internal/ext/theme/tokens.go`, `desktop/frontend-next/src/ui/theme.ts`.

---

## 2. Theme Tokens & Theme Packs (`internal/ext/theme`)

Themes are packaged as specialized extension bundles (`kind: "theme"`) containing design token mappings, palette configurations, and style overrides.

### Token Architecture & Law
* **Design Tokens (`internal/ext/theme/tokens.go`)**: Define semantic colors, font weights, layout radii, and borders.
* **Theme Isolation (`desktop/frontend-next/src/styles/TOKENS.md`)**: A pack's values are declared in a single generated rule, `:root:root[data-pack]`, inside a `<style id="pack-theme">` element appended to `<head>` when applied [desktop/frontend-next/src/styles/TOKENS.md:20-30]().
* **Reserved Vocabulary**: Status tokens (`--ok`, `--warn`, `--err`, `--net`, `--deleg`, `--add`, `--del`, `--focus`) are reserved by the kernel and never written by a theme pack to prevent altering system states [desktop/frontend-next/src/styles/TOKENS.md:35-39]().
* **CSS Mapping (`desktop/frontend-next/src/ui/theme.ts`)**: The frontend maps pack vocabulary to CSS custom properties via `apply()` and derives missing surface tones (`float`, `codeBg`, `sunkBg`) using color-mix operations [desktop/frontend-next/src/ui/theme.ts:9-57]().

```mermaid
graph TD
  TP["Theme Pack Manifest"] -->|Validates tokens| TG["internal/ext/theme/tokens.go"]
  TG -->|Maps vocabulary| TF["desktop/frontend-next/src/ui/theme.ts"]
  TF -->|Inserts rule| DOM["StyleElement id=pack-theme"]
  DOM -->|Updates root| CSS["CSS Custom Properties"]
```

Sources: `internal/ext/theme/tokens.go`, `desktop/frontend-next/src/styles/TOKENS.md`, `desktop/frontend-next/src/ui/theme.ts`.

---

## 3. Market Client and Install Flow (`internal/ext/market`)

The market subsystem handles querying packages, planning installations, computing content digests, and safely applying packages to the local workspace.

### Client & Installation Pipeline
1. **Query & Discovery (`internal/ext/market/client.go`)**: The market client communicates with the remote registry via the serve API (`SseExtensions.marketList`, `marketDetail`), supporting sorting by recommendations, trending, downloads, and creation date [desktop/frontend-next/src/port/sse_ext.ts:64-78]().
2. **Planning (`internal/ext/market/install.go`)**: Before committing files to disk, the kernel computes a dry-run plan (`MarketPlan`) containing a cryptographic content digest (`contentDigest`).
3. **Execution & Pinning**: Installation resolves sources (such as pinned GitHub tree URLs with 40-character commit hashes) and verifies digests against the registry manifest before extraction.

```mermaid
graph TD
  UI["Market.tsx"] -->|marketList / marketDetail| SE["desktop/frontend-next/src/port/sse_ext.ts"]
  SE -->|HTTP SSE Routes| CL["internal/ext/market/client.go"]
  CL -->|Plan & Checksum| IN["internal/ext/market/install.go"]
  IN -->|Extract & Verify| WS["Local Extension Store"]
```

Sources: `desktop/frontend-next/src/port/sse_ext.ts`, `internal/ext/market/client.go`, `internal/ext/market/install.go`.

---

## 4. Registry Validation Worker (`workers/crash-report`)

The Cloudflare Workers registry backend validates publisher submissions to prevent path traversal, code injection, and untrusted package imports.

### Validation Rules (`workers/crash-report/src/registry/lib/validation.ts`)
* **Slug Rules**: Slugs must be lowercase, 1–64 characters matching `^[a-z0-9](?:[a-z0-9._-]*[a-z0-9])?$`, starting and ending with an alphanumeric character [workers/crash-report/src/registry/lib/validation.ts:8-13]().
* **Source Sanity Checks**: 
  * Unsafe control characters and whitespace are forbidden [workers/crash-report/src/registry/lib/validation.ts:32-36]().
  * Local paths are strictly rejected to prevent publishing local machine file structures [workers/crash-report/src/registry/lib/validation.ts:18-21]().
  * GitHub sources must conform to explicit formats (e.g., repository roots or pinned `/tree/<commit>/<path>` structures) [workers/crash-report/src/registry/lib/validation.ts:77-138]().

| Validation Check | Target File / Rule | Description |
| --- | --- | --- |
| Slug format | `workers/crash-report/src/registry/lib/validation.ts` | Enforces lowercase alphanumeric with permitted `._-` separators. |
| Source hygiene | `workers/crash-report/src/registry/lib/validation.ts` | Rejects local paths, whitespace, and control chars. |
| GitHub Tree Pinning | `workers/crash-report/src/registry/lib/validation.ts` | Requires 40-character commit hashes on tree URLs. |

Sources: `workers/crash-report/src/registry/lib/validation.ts`.

---

## 5. Desktop Market & Publish UI (`desktop/frontend-next`)

The desktop application embeds a full-featured marketplace and publishing workflow (`Market.tsx`, `MarketPublish.tsx`, `MarketOwn.tsx`).

### Component Structure & Bridge to Code Entities

```mermaid
graph TD
  subgraph "User Interface Concepts"
  UI1["Marketplace Catalog View"]
  UI2["Package Publisher Form"]
  UI3["Publisher Self-Install"]
  end

  subgraph "Frontend Code Components"
  CC1["desktop/frontend-next/src/ui/Market.tsx"]
  CC2["desktop/frontend-next/src/ui/MarketPublish.tsx"]
  CC3["desktop/frontend-next/src/ui/MarketOwn.tsx"]
  end

  UI1 --> CC1
  UI2 --> CC2
  UI3 --> CC3
```

* **`Market.tsx`**: Provides search inputs, kind filters (`skill`, `plugin`, `mcp`, `theme`), and sorting toggles (`recommended`, `trending`, `installs`, `new`) [desktop/frontend-next/src/ui/Market.tsx:14-16]().
* **`MarketPublish.tsx` (`PublishForm`)**: Enables authors to draft metadata, select package kinds, specify sources, and set visibility (`public` vs `private`) [desktop/frontend-next/src/ui/MarketPublish.tsx:46-88]().
* **`MarketOwn.tsx` (`OwnInstall`)**: Allows publishers to review, preview, and install their own published packages directly from the registry using verified content digests [desktop/frontend-next/src/ui/MarketOwn.tsx:20-72]().

Sources: `desktop/frontend-next/src/ui/Market.tsx`, `desktop/frontend-next/src/ui/MarketPublish.tsx`, `desktop/frontend-next/src/ui/MarketOwn.tsx`.

---

## 6. Author Guides & Theme Conventions (`docs/THEME_AUTHOR_GUIDE.md`)

Theme authors follow structured guidelines to author and test local extension bundles before publishing.

### Author Workflow
1. **Manifest Configuration**: Structure package with `reasonix-plugin.json` and a subdirectory containing `theme.json` (`schemaVersion: 1`) [docs/THEME_AUTHOR_GUIDE.md:10-14]().
2. **Local Testing**: Install locally using the CLI (`reasonix plugin install ./docs/themes --dry-run`) [docs/THEME_AUTHOR_GUIDE.md:19-24]().
3. **Contrast & Token Verification**: Ensure all token contrasts meet accessibility guidelines against surface backgrounds as validated by kernel test suites (`TestThemeTokenVocabularyMatchesTheFrontend`) [docs/THEME_AUTHOR_GUIDE.md:87-102]().

Sources: `docs/THEME_AUTHOR_GUIDE.md`.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FILE_PREVIEW.md](docs/FILE_PREVIEW.md)
- [internal/assembly/boot/effect_present_files_test.go](internal/assembly/boot/effect_present_files_test.go)
- [internal/assembly/boot/effect_test.go](internal/assembly/boot/effect_test.go)
- [internal/assembly/boot/present_files_tool.go](internal/assembly/boot/present_files_tool.go)
- [internal/assembly/boot/system_prompt_file_test.go](internal/assembly/boot/system_prompt_file_test.go)
- [internal/assembly/boot/testdata/golden/prefix_shape.json](internal/assembly/boot/testdata/golden/prefix_shape.json)
- [internal/assembly/boot/testdata/golden/provider_request.json](internal/assembly/boot/testdata/golden/provider_request.json)
- [internal/assembly/boot/testdata/golden/tool_schemas.json](internal/assembly/boot/testdata/golden/tool_schemas.json)
- [internal/assembly/boot/tool_contract_surface_test.go](internal/assembly/boot/tool_contract_surface_test.go)
- [internal/contract/config/config.go](internal/contract/config/config.go)
- [internal/contract/config/present_files_test.go](internal/contract/config/present_files_test.go)
- [internal/contract/config/project_scope.go](internal/contract/config/project_scope.go)
- [internal/contract/config/render.go](internal/contract/config/render.go)
- [internal/contract/config/render_tools_switches.go](internal/contract/config/render_tools_switches.go)
- [internal/contract/config/system_prompt_test.go](internal/contract/config/system_prompt_test.go)
- [internal/contract/config/video_native_limit_test.go](internal/contract/config/video_native_limit_test.go)
- [internal/contract/config/video_url_passthrough_test.go](internal/contract/config/video_url_passthrough_test.go)
- [internal/tools/builtin/present_files.go](internal/tools/builtin/present_files.go)

</details>



The purpose of this page is to provide a high-level overview of Reasonix's hierarchical configuration system, covering TOML loading, merge order, provider resolution, credentials, configuration migrations, and the boot assembly pipeline [internal/contract/config/config.go:1-5](). 

As a parent page, this document outlines the macro architecture and links to detailed child pages for specific implementations:
- For configuration loading, TOML rendering, schema mutators, and project scope constraints, see [Config Loading, Schema & Editing](#6.1).
- For the boot sequence, provider resolution, tool wiring, and effect tests, see [Boot Assembly Pipeline](#6.2).
- For diagnostic checks, telemetry policies, and doctor capabilities, see [Diagnostics, Doctor & Telemetry](#6.3).

---

## Hierarchical Loading & Schema

Reasonix employs a strict resolution order for configuration: command-line flags take precedence over project-local `./reasonix.toml` files (falling back to `.reasonix/reasonix.toml`), which override user-global configuration files (`~/.config/reasonix/config.toml` or OS equivalents), falling back finally to built-in defaults [internal/contract/config/config.go:1-5](). Secrets are decoupled from TOML files and are managed via environment variables (`api_key_env`) rather than being stored directly in configuration files [internal/contract/config/config.go:1-5]().

The primary configuration schema is defined by the `Config` struct in `internal/contract/config/config.go`, which manages providers, agents, permissions, sandboxes, UI preferences, and workspace write lease behavior [internal/contract/config/config.go:23-58](). Serialization and scope rendering are handled by `RenderTOMLForScope`, which separates project-specific overrides from user-global preferences [internal/contract/config/render.go:26-37](). Furthermore, project scope enforcement via `heldScope` ensures that cloned repositories cannot widen privileges or loosen security settings [internal/contract/config/project_scope.go:20-70]().

Title: Config Loading & Mutation Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        N_Loader["Hierarchical Loader"]
        N_Mutator["Project Scope Narrower"]
        N_Scope["Scope Renderer"]
    end
    subgraph "Code Entity Space"
        C_Loader["config.Config"]
        C_Mutator["config.heldScope"]
        C_Scope["config.RenderTOMLForScope"]
    end
    N_Loader --> C_Loader
    N_Mutator --> C_Mutator
    N_Scope --> C_Scope
```
Sources: [internal/contract/config/config.go:1-58](), [internal/contract/config/render.go:26-37](), [internal/contract/config/project_scope.go:20-70]()

For deep technical details, refer to [Config Loading, Schema & Editing](#6.1).

---

## Boot Assembly Pipeline

The boot assembly sequence is responsible for taking loaded user configuration and turning it into a fully initialized runtime environment via `Build()` options, provider/model resolution, and session runtime setup [internal/assembly/boot/effect_test.go:63-111](). Shared across all frontends, this pipeline ensures consistent kernel initialization without redundant re-derivation.

The pipeline coordinates workspace lease configuration, respecting user settings such as strict vs. optimistic write lease modes, and wires event handlers for lease contention and release statistics. Effect tests serve as executable specifications to verify final-boundary behavior through the real build stack [internal/assembly/boot/effect_test.go:3-6]。

Title: Boot Pipeline & Session Runtime Assembly
```mermaid
graph TD
    subgraph "Natural Language Space"
        N_Boot["Session Runtime Starter"]
        N_Lease["Workspace Lease Owner"]
        N_Jobs["Job Manager Options"]
    end
    subgraph "Code Entity Space"
        C_Boot["boot.Build"]
        C_Lease["config.Config"]
        C_Jobs["effectRecordingProvider"]
    end
    N_Boot --> C_Boot
    N_Lease --> C_Lease
    N_Jobs --> C_Jobs
```
Sources: [internal/assembly/boot/effect_test.go:63-111]()

For deep technical details, refer to [Boot Assembly Pipeline](#6.2).

---

## Diagnostics, Doctor & Telemetry

Reasonix maintains robust operational oversight through doctor diagnostics, telemetry collection policies, and load warnings management [internal/contract/config/config.go:78-86](). Telemetry settings such as content-free CLI metrics (`cli_metrics`) are strictly user-global and cannot be altered or opted-into via project-local configuration files [internal/contract/config/config.go:149-154]().

For deep technical details, refer to [Diagnostics, Doctor & Telemetry](#6.3).

---

## Related Pages
- [Config Loading, Schema & Editing](#6.1)
- [Boot Assembly Pipeline](#6.2)
- [Diagnostics, Doctor & Telemetry](#6.3)

---

# Page: Config Loading, Schema & Editing

# Config Loading, Schema & Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/port/look.ts](desktop/frontend-next/src/port/look.ts)
- [desktop/frontend-next/src/port/mock_look.test.ts](desktop/frontend-next/src/port/mock_look.test.ts)
- [desktop/frontend-next/src/port/mock_look.ts](desktop/frontend-next/src/port/mock_look.ts)
- [desktop/frontend-next/src/port/sse_look.ts](desktop/frontend-next/src/port/sse_look.ts)
- [desktop/frontend-next/src/ui/WallpaperScene.test.tsx](desktop/frontend-next/src/ui/WallpaperScene.test.tsx)
- [desktop/frontend-next/src/ui/WallpaperScene.tsx](desktop/frontend-next/src/ui/WallpaperScene.tsx)
- [desktop/frontend-next/src/ui/WallpaperSceneImport.tsx](desktop/frontend-next/src/ui/WallpaperSceneImport.tsx)
- [desktop/frontend-next/src/ui/WallpaperStage.tsx](desktop/frontend-next/src/ui/WallpaperStage.tsx)
- [desktop/frontend-next/src/ui/WallpaperVolume.tsx](desktop/frontend-next/src/ui/WallpaperVolume.tsx)
- [desktop/frontend-next/src/ui/look.ts](desktop/frontend-next/src/ui/look.ts)
- [desktop/frontend-next/src/ui/preview-truncated.interaction.test.tsx](desktop/frontend-next/src/ui/preview-truncated.interaction.test.tsx)
- [docs/FILE_PREVIEW.md](docs/FILE_PREVIEW.md)
- [internal/assembly/boot/effect_present_files_test.go](internal/assembly/boot/effect_present_files_test.go)
- [internal/assembly/boot/effect_test.go](internal/assembly/boot/effect_test.go)
- [internal/assembly/boot/present_files_tool.go](internal/assembly/boot/present_files_tool.go)
- [internal/assembly/boot/system_prompt_file_test.go](internal/assembly/boot/system_prompt_file_test.go)
- [internal/assembly/boot/testdata/golden/prefix_shape.json](internal/assembly/boot/testdata/golden/prefix_shape.json)
- [internal/assembly/boot/testdata/golden/provider_request.json](internal/assembly/boot/testdata/golden/provider_request.json)
- [internal/assembly/boot/testdata/golden/tool_schemas.json](internal/assembly/boot/testdata/golden/tool_schemas.json)
- [internal/assembly/boot/tool_contract_surface_test.go](internal/assembly/boot/tool_contract_surface_test.go)
- [internal/base/i18n/setting_catalog.go](internal/base/i18n/setting_catalog.go)
- [internal/base/i18n/setting_messages.go](internal/base/i18n/setting_messages.go)
- [internal/base/textutil/classify.go](internal/base/textutil/classify.go)
- [internal/base/textutil/preview.go](internal/base/textutil/preview.go)
- [internal/base/textutil/preview_test.go](internal/base/textutil/preview_test.go)
- [internal/contract/config/config.go](internal/contract/config/config.go)
- [internal/contract/config/desktop_config.go](internal/contract/config/desktop_config.go)
- [internal/contract/config/edit.go](internal/contract/config/edit.go)
- [internal/contract/config/edit_test.go](internal/contract/config/edit_test.go)
- [internal/contract/config/present_files_test.go](internal/contract/config/present_files_test.go)
- [internal/contract/config/project_scope.go](internal/contract/config/project_scope.go)
- [internal/contract/config/render.go](internal/contract/config/render.go)
- [internal/contract/config/render_desktop.go](internal/contract/config/render_desktop.go)
- [internal/contract/config/render_tools_switches.go](internal/contract/config/render_tools_switches.go)
- [internal/contract/config/system_prompt_test.go](internal/contract/config/system_prompt_test.go)
- [internal/contract/config/video_native_limit_test.go](internal/contract/config/video_native_limit_test.go)
- [internal/contract/config/video_url_passthrough_test.go](internal/contract/config/video_url_passthrough_test.go)
- [internal/contract/settings/constraints.go](internal/contract/settings/constraints.go)
- [internal/contract/settings/declare.go](internal/contract/settings/declare.go)
- [internal/contract/settings/doc.go](internal/contract/settings/doc.go)
- [internal/contract/settings/settings.go](internal/contract/settings/settings.go)
- [internal/contract/settings/settings_test.go](internal/contract/settings/settings_test.go)
- [internal/ext/installsource/apply.go](internal/ext/installsource/apply.go)
- [internal/ext/installsource/doc.go](internal/ext/installsource/doc.go)
- [internal/ext/installsource/errors.go](internal/ext/installsource/errors.go)
- [internal/ext/installsource/http.go](internal/ext/installsource/http.go)
- [internal/ext/installsource/http_diagnostic_test.go](internal/ext/installsource/http_diagnostic_test.go)
- [internal/ext/installsource/http_review_test.go](internal/ext/installsource/http_review_test.go)
- [internal/ext/installsource/http_size_test.go](internal/ext/installsource/http_size_test.go)
- [internal/ext/installsource/install_source.go](internal/ext/installsource/install_source.go)
- [internal/ext/installsource/install_source_test.go](internal/ext/installsource/install_source_test.go)
- [internal/ext/installsource/link_path_alias_test.go](internal/ext/installsource/link_path_alias_test.go)
- [internal/ext/installsource/linked_plugin_remove_test.go](internal/ext/installsource/linked_plugin_remove_test.go)
- [internal/ext/installsource/mcp.go](internal/ext/installsource/mcp.go)
- [internal/ext/installsource/mcp_transport_test.go](internal/ext/installsource/mcp_transport_test.go)
- [internal/ext/installsource/plan.go](internal/ext/installsource/plan.go)
- [internal/ext/installsource/plugin_package.go](internal/ext/installsource/plugin_package.go)
- [internal/ext/installsource/plugin_supersede_test.go](internal/ext/installsource/plugin_supersede_test.go)
- [internal/ext/installsource/preview.go](internal/ext/installsource/preview.go)
- [internal/ext/installsource/preview_actions_test.go](internal/ext/installsource/preview_actions_test.go)
- [internal/ext/installsource/preview_test.go](internal/ext/installsource/preview_test.go)
- [internal/ext/installsource/skill.go](internal/ext/installsource/skill.go)
- [internal/ext/installsource/skill_root_alias_test.go](internal/ext/installsource/skill_root_alias_test.go)
- [internal/ext/installsource/types.go](internal/ext/installsource/types.go)
- [internal/ext/market/theme_gate_test.go](internal/ext/market/theme_gate_test.go)
- [internal/frontend/serve/appearance.go](internal/frontend/serve/appearance.go)
- [internal/frontend/serve/provider_check.go](internal/frontend/serve/provider_check.go)
- [internal/frontend/serve/provider_check_test.go](internal/frontend/serve/provider_check_test.go)
- [internal/frontend/serve/provider_health.go](internal/frontend/serve/provider_health.go)
- [internal/frontend/serve/provider_health_test.go](internal/frontend/serve/provider_health_test.go)
- [internal/frontend/serve/wallpaper_scene.go](internal/frontend/serve/wallpaper_scene.go)
- [internal/frontend/serve/wallpaper_scene_numbers_test.go](internal/frontend/serve/wallpaper_scene_numbers_test.go)
- [internal/frontend/serve/wallpaper_scene_test.go](internal/frontend/serve/wallpaper_scene_test.go)
- [internal/frontend/serve/wallpaper_scene_upload.go](internal/frontend/serve/wallpaper_scene_upload.go)
- [internal/frontend/serve/wallpaper_scene_upload_test.go](internal/frontend/serve/wallpaper_scene_upload_test.go)
- [internal/model/providerhealth/cache.go](internal/model/providerhealth/cache.go)
- [internal/model/providerhealth/check.go](internal/model/providerhealth/check.go)
- [internal/model/providerhealth/check_test.go](internal/model/providerhealth/check_test.go)
- [internal/runtime/agent/install_source_refusal_test.go](internal/runtime/agent/install_source_refusal_test.go)
- [internal/tools/builtin/present_files.go](internal/tools/builtin/present_files.go)

</details>



The configuration system in Reasonix manages how the Go kernel assembles the execution environment. It handles hierarchical merging of TOML and JSON configuration files, resolves model identifiers to specific provider backends, enforces project scope boundaries, drives programmatic mutations for CLI and Desktop frontends, renders scoped TOML files, and coordinates workspace write leases.

## Hierarchical Config Loading & Merge Order

Reasonix uses a multi-layered approach to configuration. The configuration loader merges settings from flag overrides, project-local files (`./reasonix.toml`), user global files (`config.toml`), standard `.mcp.json` imports, and built-in defaults [internal/contract/config/config.go:1-3]().

### Precedence Order
1. **Command-Line Flags & Overrides**: Runtime flags passed to CLI commands or boot options.
2. **Project Local**: Settings in `./reasonix.toml` relative to the workspace root, subjected to project scope restrictions [internal/contract/config/project_scope.go:16-20]().
3. **User Global**: Settings in `~/.reasonix/config.toml` on macOS/Linux or `%AppData%\reasonix\config.toml` on Windows.
4. **.mcp.json**: Standard MCP server configurations imported and merged into plugin entries.
5. **Built-in Defaults**: Hardcoded fallback values provided by the configuration package.

### Diagram: Configuration Loading and Merge Flow
This diagram bridges the natural language configuration layers to the code entities responsible for ingestion, merging, and secret handling.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["CommandLineFlags"]
        ProjectFile["ProjectReasonixTOML"]
        UserFile["UserConfigTOML"]
        MCPJson["StandardMCPJson"]
        Defaults["BuiltInDefaults"]
    end

    subgraph "CodeEntitySpace"
        Load["config.LoadForRoot"]
        MergeMCP["config.loadMCPJSON"]
        ProjectScope["config.heldScope.narrow"]
        CfgStruct["config.Config"]
    end

    CLI --> Load
    ProjectFile --> Load
    UserFile --> Load
    MCPJson --> MergeMCP
    MergeMCP --> Load
    Defaults --> Load
    Load --> ProjectScope
    ProjectScope --> CfgStruct
```
Sources: [internal/contract/config/config.go:1-3](), [internal/contract/config/project_scope.go:16-35]()

---

## ProviderEntry, Model Resolution, Roles & Fallback

Reasonix separates the concept of a **Provider** (an API endpoint like DeepSeek or Anthropic) from a **Model** (the specific LLM version or model group).

### ProviderEntry & ResolveModel
A `ProviderEntry` defines backend parameters including `BaseURL`, `APIKeyEnv`, `Kind`, and model catalogs [internal/contract/config/config.go:37-38](). Model resolution supports direct provider model refs, provider names, and bare model searches. 

### Model Fallback & Roles
The `ResolveModelWithFallback` method handles empty or stale model references by falling back to `DefaultModel` or iterating through available providers while skipping keyless or incompatible backends. Role assignments (such as `planner`, `subagent`, `vision`, `guardian`, `recovery`, `triage`, `decision`, `advisor`) are defined in roles.go. These roles map specific auxiliary agent behaviors to specialized model refs, with safeguards to clear unmovable role refs when a provider is removed.

Sources: [internal/contract/config/config.go:37-38]()

---

## Project Scope & Held Safeguards

Project configuration files (`reasonix.toml`) arrive with a repository checkout and are treated as untrusted input. The project scoping system prevents a cloned repository from widening user permissions, overriding telemetry consent, or relaxing security boundaries.

### Held Scope and Enforcement
The `heldScope` structure captures user-granted permissions, sandbox configurations, write lease settings, and network policies before merging project files [internal/contract/config/project_scope.go:20-35](). The `narrow` method enforces the project-only-narrows rule: any project setting that attempts to loosen restrictions or modify user-only settings (such as `auto_submit`, `write_lease`, or proxy modes) is rejected, logged as a load warning, and overridden by the held user values [internal/contract/config/project_scope.go:123-168]().

### Diagram: Project Scope Enforcement Flow
This diagram maps untrusted project settings and user security constraints to the code entities executing security boundaries.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UntrustedProject["ProjectReasonixTOML"]
        UserSecurityGrant["UserGlobalPermissions"]
    end

    subgraph "CodeEntitySpace"
        HoldScope["config.holdUserScope"]
        Narrow["config.heldScope.narrow"]
        IgnoreLog["config.Config.ignoreProject"]
        SafeConfig["config.Config"]
    end

    UntrustedProject --> Narrow
    UserSecurityGrant --> HoldScope
    HoldScope --> Narrow
    Narrow --> IgnoreLog
    IgnoreLog --> SafeConfig
```
Sources: [internal/contract/config/project_scope.go:20-60](), [internal/contract/config/project_scope.go:123-168]()

---

## Config Mutators, Preservation & Atomic Persistence

The `edit.go` file provides the programmatic mutation surface driven by the settings UI and CLI commands. Mutators modify the in-memory `Config` struct and validate changes prior to persistence.

### Key Mutators & Preservation
* **UpsertProvider**: Adds or replaces a provider entry by name, validating required fields like `Kind` and `BaseURL`.
* **UpsertProviderPreservingRuntime**: Applies persisted provider fields while retaining process-only state (such as `resolvedAPIKey` and `visionOverride`) derived during config loading.
* **ProviderEntryConfigSnapshot**: Strips process-only state from provider copies to ensure optimistic edit logs contain only persisted configuration.
* **SetDefaultModel**: Validates target models against configured providers and live catalogs using `ModelRefSelectable` before updating `DefaultModel`.

Secrets are named via `api_key_env` and stored in Reasonix's global credential store (`.env`), keeping sensitive tokens out of configuration files [internal/contract/config/config.go:3](), [internal/contract/config/render.go:45]().

Sources: [internal/contract/config/config.go:1-3](), [internal/contract/config/render.go:40-46]()

---

## TOML Rendering (`render.go`) & Desktop Config

Reasonix supports scoped rendering to guarantee that project-level configuration files do not inadvertently leak user-global, desktop-specific preferences, or secrets into shared repositories.

### Scoped Rendering Functions
The `RenderTOMLForScope` function serializes the `Config` struct according to the requested persistence target [internal/contract/config/render.go:26-37]():
* **RenderScopeFull**: Renders all system configuration fields, diagnostic comments, and sub-configs.
* **RenderScopeUser**: Includes desktop preferences, account settings, telemetry choices, and notification rules.
* **RenderScopeProject**: Strips desktop-only preferences and user global settings, retaining only workspace-portable parameters and mergeable fields like `desktop.provider_access` [internal/contract/config/render.go:68-75]().

### Desktop Configuration Table (`[desktop]`)
Desktop-only preferences are housed in `DesktopConfig` [internal/contract/config/desktop_config.go:87-131]() and rendered via `renderDesktopSection` [internal/contract/config/render_desktop.go:9-106](). These options control UI theme packs, terminal appearance, window close behaviors (`DesktopClosesToBackground`), update channels, and tool approval defaults (`DesktopDefaultToolApprovalMode`).

Sources: [internal/contract/config/render.go:26-75](), [internal/contract/config/render_desktop.go:9-106](), [internal/contract/config/desktop_config.go:87-131]()

---

## Settings Declarations & Guarded/Preference Classes

To maintain synchronization between runtime fields and UI controls, settings are explicitly declared in `internal/contract/settings/declare.go`. Each setting entry is classified into distinct categories governing access and lifecycle effects.

### Setting Classes and Effects
* **Guarded**: Settings that handle security tokens, system endpoints, or sensitive execution limits (e.g., `default_model`, `agent.system_prompt`, `desktop.external_opener`).
* **Preference**: User interface toggles and appearance rules (e.g., `ui.theme`, `desktop.theme_style`).
* **Elevated**: Settings requiring higher confirmation or administrative approval (e.g., `notifications.phone.enabled`, `progress_watch.rounds`).
* **Effects**: Actions taken upon modification, categorized as `Immediate`, `OnOpen`, or `Restart` [internal/contract/settings/declare.go:6-106]().

Sources: [internal/contract/settings/declare.go:1-106]()

---

# Page: Boot Assembly Pipeline

# Boot Assembly Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/e2e/fixtures/trace_readings.json](desktop/frontend-next/src/e2e/fixtures/trace_readings.json)
- [desktop/frontend-next/src/i18n/en_composition.ts](desktop/frontend-next/src/i18n/en_composition.ts)
- [desktop/frontend-next/src/state/compositionPicker.ts](desktop/frontend-next/src/state/compositionPicker.ts)
- [desktop/frontend-next/src/ui/AgentCompositionPicker.interaction.test.tsx](desktop/frontend-next/src/ui/AgentCompositionPicker.interaction.test.tsx)
- [desktop/frontend-next/src/ui/AgentCompositionPicker.tsx](desktop/frontend-next/src/ui/AgentCompositionPicker.tsx)
- [desktop/frontend-next/src/ui/AgentPresets.interaction.test.tsx](desktop/frontend-next/src/ui/AgentPresets.interaction.test.tsx)
- [desktop/frontend-next/src/ui/AgentPresets.tsx](desktop/frontend-next/src/ui/AgentPresets.tsx)
- [desktop/frontend-next/src/ui/RunLine.tsx](desktop/frontend-next/src/ui/RunLine.tsx)
- [docs/AGENT_COMPOSITIONS.md](docs/AGENT_COMPOSITIONS.md)
- [docs/AGENT_COMPOSITIONS.zh.md](docs/AGENT_COMPOSITIONS.zh.md)
- [internal/assembly/boot/boot_test.go](internal/assembly/boot/boot_test.go)
- [internal/assembly/boot/build.go](internal/assembly/boot/build.go)
- [internal/assembly/boot/effect_effort_in_place_test.go](internal/assembly/boot/effect_effort_in_place_test.go)
- [internal/assembly/boot/effect_session_scratch_test.go](internal/assembly/boot/effect_session_scratch_test.go)
- [internal/assembly/boot/options.go](internal/assembly/boot/options.go)
- [internal/assembly/boot/projection_model_switch_test.go](internal/assembly/boot/projection_model_switch_test.go)
- [internal/assembly/boot/reload.go](internal/assembly/boot/reload.go)
- [internal/base/testenv/vanish.go](internal/base/testenv/vanish.go)
- [internal/base/testenv/vanish_test.go](internal/base/testenv/vanish_test.go)
- [internal/base/testenv/vanish_windows.go](internal/base/testenv/vanish_windows.go)
- [internal/base/testenv/vanish_windows_test.go](internal/base/testenv/vanish_windows_test.go)
- [internal/contract/config/state_root_entries_test.go](internal/contract/config/state_root_entries_test.go)
- [internal/contract/config/state_root_walk_test.go](internal/contract/config/state_root_walk_test.go)
- [internal/frontend/acp/reload_extensions_test.go](internal/frontend/acp/reload_extensions_test.go)
- [internal/frontend/acp/service_lock_test.go](internal/frontend/acp/service_lock_test.go)
- [internal/frontend/acp/session_config.go](internal/frontend/acp/session_config.go)
- [internal/frontend/acp/session_meta.go](internal/frontend/acp/session_meta.go)
- [internal/frontend/acp/tool_approval_ceiling.go](internal/frontend/acp/tool_approval_ceiling.go)
- [internal/frontend/acp/tool_approval_ceiling_test.go](internal/frontend/acp/tool_approval_ceiling_test.go)
- [internal/frontend/cli/acp_posture_effect_test.go](internal/frontend/cli/acp_posture_effect_test.go)
- [internal/frontend/serve/effort_display_test.go](internal/frontend/serve/effort_display_test.go)
- [internal/frontend/serve/effort_switch.go](internal/frontend/serve/effort_switch.go)
- [internal/frontend/serve/switch_noop.go](internal/frontend/serve/switch_noop.go)
- [internal/frontend/serve/switch_noop_test.go](internal/frontend/serve/switch_noop_test.go)
- [internal/runtime/agent/request_effort.go](internal/runtime/agent/request_effort.go)
- [internal/runtime/agent/unversioned_prose_test.go](internal/runtime/agent/unversioned_prose_test.go)
- [internal/runtime/delegation/child_effort.go](internal/runtime/delegation/child_effort.go)
- [internal/runtime/delegation/child_effort_test.go](internal/runtime/delegation/child_effort_test.go)
- [internal/session/control/controller.go](internal/session/control/controller.go)
- [internal/session/control/controller_deps.go](internal/session/control/controller_deps.go)
- [internal/session/control/effort_in_place.go](internal/session/control/effort_in_place.go)
- [internal/session/control/inbox_sink.go](internal/session/control/inbox_sink.go)
- [internal/session/control/model_face.go](internal/session/control/model_face.go)
- [internal/session/control/projection_debt.go](internal/session/control/projection_debt.go)
- [internal/session/control/readiness_continuation.go](internal/session/control/readiness_continuation.go)
- [internal/session/control/readiness_continuation_test.go](internal/session/control/readiness_continuation_test.go)
- [internal/session/control/runtime_selection.go](internal/session/control/runtime_selection.go)
- [internal/session/control/runtime_selection_test.go](internal/session/control/runtime_selection_test.go)
- [internal/session/control/scratch_anchor.go](internal/session/control/scratch_anchor.go)
- [internal/session/control/scratch_anchor_test.go](internal/session/control/scratch_anchor_test.go)
- [internal/session/control/skill_catalog_test.go](internal/session/control/skill_catalog_test.go)
- [internal/session/control/turn_projection.go](internal/session/control/turn_projection.go)
- [internal/session/control/turn_projection_test.go](internal/session/control/turn_projection_test.go)
- [internal/state/sessionstore/preview.go](internal/state/sessionstore/preview.go)
- [internal/state/storage/state_entries_guard_test.go](internal/state/storage/state_entries_guard_test.go)

</details>



The **Boot Assembly Pipeline** is the centralized initialization sequence implemented in the `boot` package (`[internal/assembly/boot/boot.go]()` and `[internal/assembly/boot/build.go:1-120]()`). It transforms static user configuration, environmental variables, and frontend options into a live, driveable `control.Controller` (`[internal/session/control/controller.go:84-115]()`). By consolidating this logic, all frontends—the terminal TUI, HTTP/SSE server, desktop webview, and remote workers—share the exact same assembly sequence without re-deriving model selection, credential arming, tool registration, or security constraints.

Sources: [internal/assembly/boot/boot.go:1-9](), [internal/assembly/boot/build.go:39-77]()

---

## The `boot.Build()` Sequence

The `boot.Build()` function and its internal `builder` pipeline execute a strict, ordered sequence to transition from raw inputs to a fully armed execution harness (`[internal/assembly/boot/build.go:117-173]()`).

### 1. Options & Builder Initialization
The build process accepts frontend-specific configuration via the `Options` struct (`[internal/assembly/boot/options.go:30-141]()`). It instantiates a private `builder` struct (`[internal/assembly/boot/build.go:43-77]()`) that carries state from stage to stage without backward reads. It binds a runtime owner and handles unowned sidecar cleanup via `retireUnownedSidecars()` if failure occurs before snapshot freezing (`[internal/assembly/boot/build.go:122-147]`, `[internal/assembly/boot/build.go:185-190]()`).

Sources: [internal/assembly/boot/options.go:30-141](), [internal/assembly/boot/build.go:39-77](), [internal/assembly/boot/build.go:122-190]()

### 2. Migration & Configuration Loading (`load()`)
The pipeline settles configuration sources, workspace roots, git identities, and runs config migrations (`[internal/assembly/boot/build.go:148-150]()`). It arms global secrets filters and credential keys in the `secrets` package.

Sources: [internal/assembly/boot/build.go:148-199]()

### 3. Provider/Model Resolution & Tool Wiring (`wireTools()`)
Registers built-in filesystem, shell, and git tools, along with Model Context Protocol (MCP) servers and workspace LSP managers (`[internal/assembly/boot/build.go:150-153]()`). Tool policies and approval gates are bound to the shared headless or interactive permission policy (`[internal/assembly/boot/build.go:79-111]()`).

Sources: [internal/assembly/boot/build.go:79-111](), [internal/assembly/boot/build.go:150-153]()

### 4. Subagent & Delegation Configuration
Configures sub-agent stores (`delegation.SubagentStore`), task monitoring (`delegation.TaskTool`), and scheduling runners (`[internal/assembly/boot/build.go:91-103]()`) to handle parallel agent fleets and background task dispatch.

Sources: [internal/assembly/boot/build.go:79-111]()

### 5. Prompt Composition & Session Runtime
Assembles the system prompt blocks (`[internal/session/control/turn_projection.go:57-88]()`), integrating project memory documents, rules, date anchors, and session scratchpads into the underlying agent runtime.

Sources: [internal/session/control/turn_projection.go:57-88]()

### 6. Controller Instantiation & Freeze
Constructs the transport-agnostic session driver (`control.Controller`), wiring the active runner, executor agent, recovery gates, and session state stores (`[internal/session/control/controller.go:84-115]()`, `[internal/session/control/controller_deps.go:33-138]()`).

Sources: [internal/session/control/controller.go:84-115](), [internal/session/control/controller_deps.go:33-138](), [internal/assembly/boot/build.go:157-172]()

---

## Data Flow: Config to Controller

The following diagram illustrates how raw configuration files, environment variables, and frontend options are processed through the boot pipeline to produce runtime control entities.

**Boot Data Flow Diagram**
```mermaid
graph TD
    subgraph "FilesystemSpace"
        TOML["reasonix.toml"]
        ENV[".env / Environment"]
        SKILLS[".reasonix/skills/*.md"]
        MEM["REASONIX.md"]
    end

    subgraph "BootAssemblyPipeline"
        direction TB
        LOAD["builder.load()"]
        RESOLVE["config.ResolveModel()"]
        PROV_INIT["ResolveProviderBuildIdentity()"]
        PROMPT["turnBlocksFor()"]
        TOOL_REG["builder.wireTools()"]
    end

    subgraph "CodeEntitySpace"
        CTRL["control.Controller"]
        AGT["agent.Agent"]
        GATE["permission.Gate"]
        PROV["provider.Provider"]
        JOBS["jobs.Manager"]
    end

    TOML --> LOAD
    ENV --> RESOLVE
    LOAD --> RESOLVE
    RESOLVE --> PROV_INIT
    PROV_INIT --> PROV
    
    SKILLS --> PROMPT
    MEM --> PROMPT
    PROMPT --> AGT
    
    LOAD --> TOOL_REG
    
    PROV --> AGT
    AGT --> CTRL
    TOOL_REG --> AGT
    LOAD --> GATE
    JOBS --> CTRL
    GATE --> CTRL
```
Sources: [internal/assembly/boot/boot.go:1-37](), [internal/assembly/boot/build.go:39-135](), [internal/session/control/controller.go:83-150](), [internal/assembly/boot/boot_test.go:67-96]()

---

## Logic Mapping: System Components

This diagram bridges natural language configuration concepts to the specific Go structs and functions that implement them within the boot assembly pipeline, mapping natural language specifications to code entities.

**Logic Mapping Diagram**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        P_MODE["ProxySettings"]
        M_RES["ModelSelection"]
        S_PROMPT["SystemPrompt"]
        T_RESTRICT["SandboxConfinement"]
    end

    subgraph "CodeEntitySpace"
        NET["netclient.ProxySpec"]
        ENTRY["config.ProviderEntry"]
        INST["promptAssembly"]
        REG["tool.Registry"]
    end

    subgraph "ImplementationFunctions"
        F_NET["NewProviderWithProxy()"]
        F_RESOLVE["config.ResolveModel()"]
        F_TASK["newSubagentConfig()"]
        F_BOOT["boot.build()"]
    end

    P_MODE --> NET --> F_NET
    M_RES --> ENTRY --> F_RESOLVE
    S_PROMPT --> INST --> F_BOOT
    T_RESTRICT --> REG --> F_TASK
```
Sources: [internal/assembly/boot/boot.go:39-58](), [internal/assembly/boot/build.go:39-70](), [internal/assembly/boot/boot_test.go:51-54]()

---

## Effect Tests as Executable Spec

The boot package uses comprehensive integration and unit tests under `[internal/assembly/boot/boot_test.go:1-4550]()` as an executable specification for the assembly pipeline. These tests validate:
- Provider fingerprinting and effort tracking (`[internal/assembly/boot/boot_test.go:68-135]()`).
- Project memory folding and instruction injection (`[internal/assembly/boot/boot_test.go:141-192]()`).
- Reconciler and sidecar cleanup coordination (`[internal/assembly/boot/boot_test.go:194-205]()`).

Sources: [internal/assembly/boot/boot_test.go:1-205]()

---

## Component Configuration Summary

| Subsystem | Configuration Field | Implementation Detail |
| :--- | :--- | :--- |
| **Model** | `default_model` | Resolved via configuration lookup to a `ProviderEntry` (`[internal/assembly/boot/build.go:64-65]()`). |
| **Proxy** | `[network]` | Configures the `netclient.ProxySpec` used across all providers (`[internal/assembly/boot/build.go:61]()`, `[internal/assembly/boot/boot_test.go:51-53]()`). |
| **Prompt** | `agent.system_prompt` | Combined with project memory documents via `turnBlocksFor` (`[internal/session/control/turn_projection.go:57-88]()`). |
| **Tools** | `[tools]` | Registry populated with built-ins; filtered through permission policies (`[internal/assembly/boot/build.go:75-111]()`). |
| **Plugins** | `[[plugins]]` | Managed via `mcpSpecPlan` and host registration (`[internal/assembly/boot/build.go:86]()`). |
| **Sub-agents** | `task` / `run_skill` | Configured via `subagentConfig` and delegation stores (`[internal/assembly/boot/build.go:91-100]()`). |

Sources: [internal/assembly/boot/build.go:61-111](), [internal/assembly/boot/boot_test.go:51-53](), [internal/session/control/turn_projection.go:57-88]()

---

# Page: Diagnostics, Doctor & Telemetry

# Diagnostics, Doctor & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-ops-events.yml](.github/workflows/deploy-ops-events.yml)
- [.github/workflows/deploy-web-studio.yml](.github/workflows/deploy-web-studio.yml)
- [.github/workflows/feedback-sync.yml](.github/workflows/feedback-sync.yml)
- [.github/workflows/studio-selftest-windows.yml](.github/workflows/studio-selftest-windows.yml)
- [desktop/electron/src/capture.js](desktop/electron/src/capture.js)
- [desktop/frontend-next/README.md](desktop/frontend-next/README.md)
- [desktop/frontend-next/src/i18n/en_feedback.ts](desktop/frontend-next/src/i18n/en_feedback.ts)
- [desktop/frontend-next/src/i18n/en_usage.ts](desktop/frontend-next/src/i18n/en_usage.ts)
- [desktop/frontend-next/src/port/feedback.ts](desktop/frontend-next/src/port/feedback.ts)
- [desktop/frontend-next/src/port/mock_feedback.ts](desktop/frontend-next/src/port/mock_feedback.ts)
- [desktop/frontend-next/src/port/mock_usage.test.ts](desktop/frontend-next/src/port/mock_usage.test.ts)
- [desktop/frontend-next/src/port/mock_usage.ts](desktop/frontend-next/src/port/mock_usage.ts)
- [desktop/frontend-next/src/port/sse_feedback.ts](desktop/frontend-next/src/port/sse_feedback.ts)
- [desktop/frontend-next/src/port/usage.test.ts](desktop/frontend-next/src/port/usage.test.ts)
- [desktop/frontend-next/src/port/usage.ts](desktop/frontend-next/src/port/usage.ts)
- [desktop/frontend-next/src/styles/feedback.css](desktop/frontend-next/src/styles/feedback.css)
- [desktop/frontend-next/src/styles/usage.test.ts](desktop/frontend-next/src/styles/usage.test.ts)
- [desktop/frontend-next/src/ui/Feedback.interaction.test.tsx](desktop/frontend-next/src/ui/Feedback.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Feedback.tsx](desktop/frontend-next/src/ui/Feedback.tsx)
- [desktop/frontend-next/src/ui/FeedbackForm.tsx](desktop/frontend-next/src/ui/FeedbackForm.tsx)
- [desktop/frontend-next/src/ui/FeedbackMine.tsx](desktop/frontend-next/src/ui/FeedbackMine.tsx)
- [desktop/frontend-next/src/ui/FeedbackThread.interaction.test.tsx](desktop/frontend-next/src/ui/FeedbackThread.interaction.test.tsx)
- [desktop/frontend-next/src/ui/FeedbackThread.tsx](desktop/frontend-next/src/ui/FeedbackThread.tsx)
- [desktop/frontend-next/src/ui/Usage.test.tsx](desktop/frontend-next/src/ui/Usage.test.tsx)
- [desktop/frontend-next/src/ui/Usage.tsx](desktop/frontend-next/src/ui/Usage.tsx)
- [desktop/frontend-next/src/ui/Usage.unpriced.test.tsx](desktop/frontend-next/src/ui/Usage.unpriced.test.tsx)
- [desktop/frontend-next/src/ui/feedback-folding.interaction.test.tsx](desktop/frontend-next/src/ui/feedback-folding.interaction.test.tsx)
- [desktop/frontend-next/src/ui/feedbackdraft.ts](desktop/frontend-next/src/ui/feedbackdraft.ts)
- [internal/frontend/serve/feedback.go](internal/frontend/serve/feedback.go)
- [internal/frontend/serve/feedback_test.go](internal/frontend/serve/feedback_test.go)
- [internal/frontend/serve/usage.go](internal/frontend/serve/usage.go)
- [internal/frontend/serve/usage_test.go](internal/frontend/serve/usage_test.go)
- [internal/platform/feedback/client.go](internal/platform/feedback/client.go)
- [internal/platform/feedback/env.go](internal/platform/feedback/env.go)
- [internal/platform/feedback/service.go](internal/platform/feedback/service.go)
- [internal/platform/feedback/service_test.go](internal/platform/feedback/service_test.go)
- [internal/platform/feedback/types.go](internal/platform/feedback/types.go)
- [internal/session/control/feedback.go](internal/session/control/feedback.go)
- [internal/state/stats/hourly_test.go](internal/state/stats/hourly_test.go)
- [internal/state/stats/query.go](internal/state/stats/query.go)
- [internal/state/stats/unpriced_paths_test.go](internal/state/stats/unpriced_paths_test.go)
- [internal/state/stats/unpriced_range_test.go](internal/state/stats/unpriced_range_test.go)
- [internal/state/stats/unpriced_total_test.go](internal/state/stats/unpriced_total_test.go)
- [internal/state/stats/usage_catalog.go](internal/state/stats/usage_catalog.go)
- [internal/state/usagecatalog/catalog.go](internal/state/usagecatalog/catalog.go)
- [internal/state/usagecatalog/costview.go](internal/state/usagecatalog/costview.go)
- [internal/state/usagecatalog/incomplete_test.go](internal/state/usagecatalog/incomplete_test.go)
- [scripts/feedback-sync.fixture.json](scripts/feedback-sync.fixture.json)
- [scripts/feedback-sync.mjs](scripts/feedback-sync.mjs)
- [scripts/feedback-sync.test.mjs](scripts/feedback-sync.test.mjs)

</details>



This leaf page details the diagnostic frameworks, system capability checks, crash reporting client, telemetry sinks and privacy policies, the in-app feedback service, usage and cost reporting APIs, usage catalog projections, and display currency management subsystems.

---

## 1. Doctor & Capability Diagnostics

System maintenance, environment validation, and deep inspection are coordinated through the `doctor` command hierarchy and the configuration repair pipeline [internal/cli/doctor.go:44-90]().

### Configuration & Capability Checks
The capability diagnostics engine runs a series of inspection suites to verify binary dependencies, model connectivity, token limits, and filesystem permissions.
- **Config Integrity Inspection**: `repair.InspectAndRepairConfig` inspects global and project-scoped TOML configurations for parse errors, schema violations, and deprecated fields [internal/cli/doctor.go:153-157](). 
- **Dry-Run vs. Apply**: Running `reasonix doctor repair` performs a non-destructive audit, outputting check statuses (`ok`, `missing`, or `invalid`) for each configuration scope [internal/cli/doctor.go:170-186](). Passing `--apply` instructs the engine to quarantine malformed configuration files and restore the last-known-good global snapshot [internal/cli/doctor.go:143-145]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["CLI Doctor Command"]
        B["Configuration Repair"]
        C["Billing & Credential Diagnostics"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["cli.doctorCommand()"]
        E["repair.InspectAndRepairConfig()"]
        F["doctor.CollectBilling()"]
    end

    A --> D
    D --> E
    D --> F

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Bridging CLI doctor actions to internal diagnostic routines.*

Sources: `internal/cli/doctor.go:44-193()`

---

## 2. Crash Reporting Client & Telemetry Policy

Reasonix enforces a strict local-first privacy policy where operational telemetry and token metrics remain strictly confined to the local machine unless explicitly exported or submitted via user-triggered diagnostic workflows.

### Crash Reporting Worker Integration
When fatal panics or unhandled exceptions occur in desktop or server runtimes, the crash reporting client collects stack traces, system architecture metadata, and anonymized config signatures. These payloads are formatted and submitted to the centralized ingestion endpoints managed by Cloudflare Workers [workers/crash-report ingestion](). 
- **Telemetry Policy**: Core execution logs, model inputs, and chat transcripts are excluded from telemetry exports to preserve user privacy. Only aggregate error signatures and version metadata are transmitted.

Sources: `workers/crash-report ingestion`, `internal/contract/config`

---

## 3. Feedback Service & UI Validation

The in-app feedback service allows users to submit bug reports, feature requests, and diagnostic attachments directly from the frontend UI and sync them securely with GitHub issues via backend worker pipelines [scripts/feedback-sync.mjs:1-15]().

### Frontend Feedback Interactions & Validation
The feedback form component handles draft persistence, UTF-8 byte counting, and optional image attachments [desktop/frontend-next/src/ui/Feedback.interaction.test.tsx:61-70]().
- **Byte Limits & Validation**: The UI enforces strict byte-length ceilings on feedback bodies (e.g., 8,192 bytes) and sanitizes nickname inputs before enabling submission controls [desktop/frontend-next/src/ui/Feedback.interaction.test.tsx:61-79]().
- **Attachment Management**: Pending screenshot attachments are asynchronously read as data URLs, retained across failed submission attempts for retry operations, and scoped strictly to the current report draft [desktop/frontend-next/src/ui/Feedback.interaction.test.tsx:105-144]().
- **Markdown & Pinned Rendering**: User feedback bodies and replies are isolated in inert text spans or code blocks (`fence`) during synchronization to prevent injection and guarantee safe rendering [scripts/feedback-sync.mjs:38-43](), [scripts/feedback-sync.test.mjs:20-26]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        H["Feedback Form Submission"]
        I["Screenshot Attachment"]
        J["Draft Persistence & Sync"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        K["FeedbackForm.tsx"]
        L["feedbackdraft.ts"]
        M["feedback-sync.mjs"]
    end

    H --> K
    K --> L
    K --> M

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Mapping frontend feedback interactions to draft management and synchronization scripts.*

Sources: `desktop/frontend-next/src/ui/Feedback.interaction.test.tsx:61-164()`, `desktop/frontend-next/src/ui/FeedbackForm.tsx:46-75()`, `scripts/feedback-sync.mjs:38-92()`

---

## 4. Usage & Cost Tracking API & Catalog

The backend HTTP serve module exposes endpoints to query token usage, request counts, and cost aggregations across trailing windows or explicit calendar ranges [internal/frontend/serve/usage.go:23-107](). Underlying statistics are maintained through a disposable SQLite projection layer.

### Usage Catalog & Rollups
- **Catalog Projection**: `usagecatalog.Catalog` maintains a disposable aggregate SQLite projection of authoritative daily statistics JSONL files under cache directories (`SchemaVersion = 8`) [internal/state/usagecatalog/catalog.go:26-30](). It tracks append receipts, token counts, reasoning tokens, cache hits/misses, and multi-currency valuations [internal/state/usagecatalog/catalog.go:32-68]().
- **Stats Query Engine**: `stats.Writer.Query()` aggregates daily stats intersecting requested date ranges, resolving breakdowns by model and provider, and integrating estimated versus billed costs [internal/state/stats/query.go:63-117]().
- **Frontend Port Models**: The frontend TypeScript types define structured query payloads and reports (`UsageReport`, `UsageDay`, `UsageHour`) supporting multi-currency totals, cache hit rate metrics, and unpriced call flags [desktop/frontend-next/src/port/usage.ts:12-94]().

Sources: `internal/state/usagecatalog/catalog.go:26-112()`, `internal/state/stats/query.go:63-117()`, `desktop/frontend-next/src/port/usage.ts:12-94()`

---

## 5. Display Currency Settings & Group Binding

To ensure consistent financial reporting across multiple active sessions and frontend panes without requiring kernel restarts, Reasonix implements a synchronized display currency architecture [internal/session/control/display_currency_group.go:15-20]().

### `DisplayCurrencyGroup` and Quiet Reconciliation
`DisplayCurrencyGroup` binds local controller instances sharing a single persisted currency preference [internal/session/control/display_currency_group.go:15-20]().
- **Binding & Reconciliation**: `DisplayCurrencyGroup.Bind()` reconciles quote and frontend projections with canonical TOML configuration when a new controller generation is registered [internal/session/control/display_currency_group.go:24-58]().
- **Persistence & Fan-out**: `Controller.SaveDisplayCurrency()` validates mode strings (`auto`, `CNY`, `USD`), writes changes to the user configuration file via `config.EditConfigFile`, and broadcasts currency update notices across all active group members [internal/session/control/display_currency.go:30-67](), [internal/session/control/display_currency_group.go:81-89]().

Sources: `internal/session/control/display_currency_group.go:15-90()`, `internal/session/control/display_currency.go:15-67()`

---

# Page: Programmatic Frontends: Serve Hub & ACP

# Programmatic Frontends: Serve Hub & ACP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/port/model.ts](desktop/frontend-next/src/port/model.ts)
- [internal/assembly/boot/effect_skill_invocation_test.go](internal/assembly/boot/effect_skill_invocation_test.go)
- [internal/assembly/boot/effect_unknown_slash_test.go](internal/assembly/boot/effect_unknown_slash_test.go)
- [internal/frontend/serve/attribution.go](internal/frontend/serve/attribution.go)
- [internal/frontend/serve/inprocess.go](internal/frontend/serve/inprocess.go)
- [internal/frontend/serve/inprocess_test.go](internal/frontend/serve/inprocess_test.go)
- [internal/frontend/serve/serve.go](internal/frontend/serve/serve.go)
- [internal/frontend/serve/settings.go](internal/frontend/serve/settings.go)
- [internal/frontend/serve/submit_fast_turn_test.go](internal/frontend/serve/submit_fast_turn_test.go)
- [internal/frontend/termrender/theme.go](internal/frontend/termrender/theme.go)
- [internal/frontend/termrender/transcript.go](internal/frontend/termrender/transcript.go)
- [internal/frontend/termrender/transcript_test.go](internal/frontend/termrender/transcript_test.go)
- [internal/frontend/tui/client.go](internal/frontend/tui/client.go)
- [internal/frontend/tui/e2e_test.go](internal/frontend/tui/e2e_test.go)
- [internal/frontend/tui/help_test.go](internal/frontend/tui/help_test.go)
- [internal/frontend/tui/restore.go](internal/frontend/tui/restore.go)
- [internal/frontend/tui/restore_argument_normalization_test.go](internal/frontend/tui/restore_argument_normalization_test.go)
- [internal/frontend/tui/transcript.go](internal/frontend/tui/transcript.go)
- [internal/frontend/tui/transcript_test.go](internal/frontend/tui/transcript_test.go)
- [internal/session/control/admission_guard.go](internal/session/control/admission_guard.go)
- [internal/session/control/admission_test.go](internal/session/control/admission_test.go)
- [internal/session/control/generation.go](internal/session/control/generation.go)
- [internal/session/control/submit_admission_test.go](internal/session/control/submit_admission_test.go)
- [internal/session/control/turn_submit.go](internal/session/control/turn_submit.go)

</details>



This page provides an overview of the programmatic and non-interactive frontends in Reasonix: the HTTP/SSE serve hub that backs desktop and browser clients, the multi-workspace studio host, the ACP stdio JSON-RPC agent for IDEs, and the provider setup and model management APIs [internal/frontend/serve/serve.go:1-6, internal/frontend/serve/inprocess.go:52-54]. These components interact directly with the transport-agnostic session controller `control.SessionAPI` [internal/session/control/port.go:32-52].

### Programmatic Architecture Overview

The following diagram maps external transport layers and programmatic frontends to the core kernel entities and service structs.

```mermaid
graph TD
    subgraph "External Clients"
        Browser["BrowserOrDesktopClient"]
        IDE["EditorOrACPClient"]
        StudioHost["StudioHostProcess"]
    end

    subgraph "Frontend Package Space"
        Serve["internal/frontend/serve.Server"]
        ACP["internal/frontend/acp.service"]
        InProcess["internal/frontend/serve.Hub"]
    end

    subgraph "Kernel Session Space"
        Ctrl["control.SessionAPI"]
        Broadcaster["serve.Broadcaster"]
        Sink["event.Sink"]
    end

    Browser -- "HTTP / SSE" --> Serve
    IDE -- "stdio JSON-RPC" --> ACP
    StudioHost -- "In-Process Client / Hub" --> InProcess

    Serve -- "Calls" --> Ctrl
    ACP -- "Calls" --> Ctrl
    InProcess -- "Drives Multi-Pane" --> Serve
    
    Ctrl -- "Emits" --> Sink
    Sink -- "Broadcasts Events" --> Broadcaster
    Broadcaster -- "SSE Stream" --> Browser
```
Sources: [internal/frontend/serve/serve.go:41-80](), [internal/frontend/acp/service.go:123-160](), [internal/session/control/port.go:37-52]()

---

## 7.1 HTTP Serve Server & Routes

The `internal/frontend/serve` package implements a RESTful control API backed by Server-Sent Events (SSE) for real-time state synchronization [internal/frontend/serve/serve.go:1-6]. It maps endpoints to session operations via `Server` structs [internal/frontend/serve/serve.go:39-97], handling attachments, history catalogs, setting updates [internal/frontend/serve/settings.go:36-53], and in-process execution modes [internal/frontend/serve/inprocess.go:52-54].

For detailed technical coverage of endpoints, SSE broadcasting, attachments, history catalogs, and QR pairing authentication, see [HTTP Serve Server & Routes](#7.1).

Sources: [internal/frontend/serve/serve.go:1-120](), [internal/frontend/serve/settings.go:36-53](), [internal/frontend/serve/inprocess.go:52-54]()

---

## 7.2 Studio Host & Workspace Hub

The studio host runtime manages multi-workspace orchestration, session sweeping, configuration trees, and the shared surface contract required by the desktop shell. It acts as the process supervisor bridging multiple `serve.Server` instances under a unified hub architecture (`serve.Hub`) [internal/frontend/serve/inprocess.go:52-54].

For implementation details on workspace trees, session sweeping, and the desktop surface contract, see [Studio Host & Workspace Hub](#7.2).

Sources: [internal/frontend/serve/serve.go:41-97](), [internal/frontend/serve/inprocess.go:52-54]()

---

## 7.3 ACP Protocol (Agent Client Protocol)

The `internal/frontend/acp` package implements Agent Client Protocol v1 over standard input and output as an NDJSON JSON-RPC 2.0 agent [docs/ACP.md:9-12]. It manages session initialization, execution lifecycles (`session/new`, `session/prompt`, `session/cancel`) [docs/ACP.md:92-101], shell prompt forwarding [internal/frontend/acp/shell_prompt.go:17-34], and permission request translation [internal/frontend/acp/service.go:29-56].

For editor integration instructions, session configuration state [docs/ACP.md:113-120], MCP server status reporting, and locking behavior, see [ACP Protocol (Agent Client Protocol)](#7.3).

Sources: [docs/ACP.md:9-102](), [internal/frontend/acp/service.go:29-56](), [internal/frontend/acp/shell_prompt.go:17-34]()

---

## 7.4 Provider Setup & Model Management APIs

The serve provider endpoints (`providers.go`, `provider_edit`, `provider_check`) handle dynamic credential configuration, connection testing, reasoning effort switches [internal/frontend/serve/settings.go:176-189], and model catalog synchronization with vendor presets. These APIs power both headless setups and the desktop connection management views.

For deep dives into vendor presets, effort toggle wiring, and connection validation endpoints, see [Provider Setup & Model Management APIs](#7.4).

Sources: [internal/frontend/serve/settings.go:176-189](), [internal/frontend/serve/serve.go:1-120]()

---

# Page: HTTP Serve Server & Routes

# HTTP Serve Server & Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/reasonix-studio-host/deps_test.go](cmd/reasonix-studio-host/deps_test.go)
- [desktop/frontend-next/relay/README.md](desktop/frontend-next/relay/README.md)
- [desktop/frontend-next/relay/stack.mjs](desktop/frontend-next/relay/stack.mjs)
- [desktop/frontend-next/relay/storm.mjs](desktop/frontend-next/relay/storm.mjs)
- [desktop/frontend-next/src/port/model.ts](desktop/frontend-next/src/port/model.ts)
- [desktop/frontend-next/src/state/paneread.test.ts](desktop/frontend-next/src/state/paneread.test.ts)
- [desktop/frontend-next/src/state/paneread.ts](desktop/frontend-next/src/state/paneread.ts)
- [desktop/frontend-next/src/ui/pane-list-read-failure.interaction.test.tsx](desktop/frontend-next/src/ui/pane-list-read-failure.interaction.test.tsx)
- [desktop/frontend-next/src/ui/pane-status-retry.interaction.test.tsx](desktop/frontend-next/src/ui/pane-status-retry.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-role-saved-while-running.interaction.test.tsx](desktop/frontend-next/src/ui/settings-role-saved-while-running.interaction.test.tsx)
- [desktop/frontend-next/src/ui/useStatusRefresh.ts](desktop/frontend-next/src/ui/useStatusRefresh.ts)
- [internal/assembly/boot/effect_skill_invocation_test.go](internal/assembly/boot/effect_skill_invocation_test.go)
- [internal/assembly/boot/effect_unknown_slash_test.go](internal/assembly/boot/effect_unknown_slash_test.go)
- [internal/frontend/cli/build_options.go](internal/frontend/cli/build_options.go)
- [internal/frontend/cli/build_options_feedback_test.go](internal/frontend/cli/build_options_feedback_test.go)
- [internal/frontend/cli/cli_test.go](internal/frontend/cli/cli_test.go)
- [internal/frontend/cli/serve_bind_first_test.go](internal/frontend/cli/serve_bind_first_test.go)
- [internal/frontend/cli/serve_dir_test.go](internal/frontend/cli/serve_dir_test.go)
- [internal/frontend/cli/serve_frontend.go](internal/frontend/cli/serve_frontend.go)
- [internal/frontend/cli/serve_qr.go](internal/frontend/cli/serve_qr.go)
- [internal/frontend/cli/serve_qr_test.go](internal/frontend/cli/serve_qr_test.go)
- [internal/frontend/cli/session_dir.go](internal/frontend/cli/session_dir.go)
- [internal/frontend/cli/session_dir_root_test.go](internal/frontend/cli/session_dir_root_test.go)
- [internal/frontend/cli/session_lease.go](internal/frontend/cli/session_lease.go)
- [internal/frontend/clisession/doc.go](internal/frontend/clisession/doc.go)
- [internal/frontend/clisession/session.go](internal/frontend/clisession/session.go)
- [internal/frontend/serve/attribution.go](internal/frontend/serve/attribution.go)
- [internal/frontend/serve/auth.go](internal/frontend/serve/auth.go)
- [internal/frontend/serve/auth_test.go](internal/frontend/serve/auth_test.go)
- [internal/frontend/serve/broadcaster.go](internal/frontend/serve/broadcaster.go)
- [internal/frontend/serve/broadcaster_test.go](internal/frontend/serve/broadcaster_test.go)
- [internal/frontend/serve/eventstream.go](internal/frontend/serve/eventstream.go)
- [internal/frontend/serve/eventstream_test.go](internal/frontend/serve/eventstream_test.go)
- [internal/frontend/serve/hub_mux.go](internal/frontend/serve/hub_mux.go)
- [internal/frontend/serve/hub_mux_metrics_test.go](internal/frontend/serve/hub_mux_metrics_test.go)
- [internal/frontend/serve/hub_mux_soak_test.go](internal/frontend/serve/hub_mux_soak_test.go)
- [internal/frontend/serve/hub_mux_test.go](internal/frontend/serve/hub_mux_test.go)
- [internal/frontend/serve/inprocess.go](internal/frontend/serve/inprocess.go)
- [internal/frontend/serve/inprocess_test.go](internal/frontend/serve/inprocess_test.go)
- [internal/frontend/serve/model_refs_test.go](internal/frontend/serve/model_refs_test.go)
- [internal/frontend/serve/open_bind_test.go](internal/frontend/serve/open_bind_test.go)
- [internal/frontend/serve/roles_test.go](internal/frontend/serve/roles_test.go)
- [internal/frontend/serve/serve.go](internal/frontend/serve/serve.go)
- [internal/frontend/serve/serve_test.go](internal/frontend/serve/serve_test.go)
- [internal/frontend/serve/settings.go](internal/frontend/serve/settings.go)
- [internal/frontend/serve/submit_fast_turn_test.go](internal/frontend/serve/submit_fast_turn_test.go)
- [internal/frontend/termrender/theme.go](internal/frontend/termrender/theme.go)
- [internal/frontend/termrender/transcript.go](internal/frontend/termrender/transcript.go)
- [internal/frontend/termrender/transcript_test.go](internal/frontend/termrender/transcript_test.go)
- [internal/frontend/tui/client.go](internal/frontend/tui/client.go)
- [internal/frontend/tui/e2e_test.go](internal/frontend/tui/e2e_test.go)
- [internal/frontend/tui/help_test.go](internal/frontend/tui/help_test.go)
- [internal/frontend/tui/restore.go](internal/frontend/tui/restore.go)
- [internal/frontend/tui/restore_argument_normalization_test.go](internal/frontend/tui/restore_argument_normalization_test.go)
- [internal/frontend/tui/transcript.go](internal/frontend/tui/transcript.go)
- [internal/frontend/tui/transcript_test.go](internal/frontend/tui/transcript_test.go)
- [internal/session/control/admission_guard.go](internal/session/control/admission_guard.go)
- [internal/session/control/admission_test.go](internal/session/control/admission_test.go)
- [internal/session/control/generation.go](internal/session/control/generation.go)
- [internal/session/control/peer_unread_test.go](internal/session/control/peer_unread_test.go)
- [internal/session/control/submit_admission_test.go](internal/session/control/submit_admission_test.go)
- [internal/session/control/turn_submit.go](internal/session/control/turn_submit.go)

</details>



## Purpose and Scope

This page documents the HTTP Serve Server and its associated routes implemented in the Reasonix Go kernel (`internal/frontend/serve`). It serves as the primary HTTP interface layer that exposes a `control.SessionAPI` controller to browser, desktop, and in-process clients. It supports server-sent events (SSE) broadcasting of live kernel events, RESTful JSON API endpoints for session control, settings, attachments, history, catalog queries, in-process operation mode, authentication, device sharing, and QR pairing.

This is the internal/frontend/serve HTTP frontend, a core transport-agnostic session driver alongside the CLI and ACP frontends. Its architecture enables multi-tab clients sharing one session and complex model/controller switching with concurrency safety [internal/frontend/serve/serve.go:1-164](), [internal/frontend/cli/serve_frontend.go:34-43]().

Sources: [internal/frontend/serve/serve.go:1-164](), [internal/frontend/cli/serve_frontend.go:34-43]()

---

## Server Architecture & Core Components

### Server Struct

At the heart is the `serve.Server` struct that wires a live `control.SessionAPI` controller to HTTP handlers and an event broadcaster. The struct guarantees concurrency safety through separate locks:

- `mu` (`sync.RWMutex`) guards access to the current controller and event sink under concurrent reads.
- `bindMu` (`sync.Mutex`) serializes session-changing operations such as session resume, new session creation, model switching, and extension reloads to prevent race conditions.

The server maintains:
- The active controller instance (`ctrl`),
- The event `Broadcaster` sink,
- An `authGate` for authentication and CSRF security,
- Title provider and caching for auto-generated session titles,
- Session lease keeper guarding against concurrent file lock conflicts,
- Provider resolver and setup state,
- Tracking of sibling panes (browser tabs),
- Wire logging for debugging SSE interactions [internal/frontend/serve/serve.go:39-97]().

### Broadcaster

The `serve.Broadcaster` is responsible for fan-out of kernel events (`event.Event`) to all persistent SSE client connections. Controllers push runtime events into the broadcaster sink. The broadcaster multiplexes these to HTTP SSE clients, enabling real-time UIs to update as work proceeds [internal/frontend/serve/broadcaster.go:19-37]().

### Authentication Gate

Authentication is optional and managed via `serve.authGate`. It supports three modes: none, pre-shared token mode, and password mode with bcrypt verification. In addition to authentication, it enforces CSRF prevention by requiring the `Content-Type: application/json` header on any HTTP method that mutates state [internal/frontend/serve/auth.go:121-162]().

### Session Leasing

A `control.SessionLeaseKeeper` instance manages file system leases on the active session, preventing conflicting multi-client modifications. The lease is acquired on server startup and governs access during session transitions [internal/frontend/serve/serve.go:83-89]().

Sources: [internal/frontend/serve/serve.go:39-97](), [internal/frontend/serve/broadcaster.go:19-37](), [internal/frontend/serve/auth.go:121-162]()

---

## Concurrency Model & Model Switching

To safely serve multiple browser tabs and concurrent requests, the `Server` uses a fine-grained locking strategy:

- Read locks (`mu.RLock`) allow concurrent HTTP queries, SSE streams, and status checks on the current model controller.
- Write operations that rebind the `ctrl` session controller — such as `/resume`, `/new`, `/fork`, or `/switchModel` — are serialized by `bindMu` to prevent concurrent rebinds leaving inconsistent session state.
- Expensive or potentially blocking model build/close operations intentionally run *outside* the `mu` lock to avoid blocking read queries and SSE clients [internal/frontend/serve/serve.go:40-49]().

```mermaid
graph TD
  subgraph Natural_Language_Space
    browser["BrowserOrDesktopClient"]
    userInput["UserInputAndCommands"]
  end

  subgraph Code_Entity_Space
    Server["serve.Server"]
    Ctrl["control.SessionAPI"]
    Broadcaster["serve.Broadcaster"]
    Lease["control.SessionLeaseKeeper"]
  end

  browser -->|HTTP_POST| Server
  Server -->|ctl.Submit| Ctrl
  Ctrl -->|Emit_Event| Broadcaster
  Broadcaster -->|SSE_Stream| browser
  Server -->|Guard_Lease| Lease
  Server -.->|bindMu_Serialize| Server
```

Sources: [internal/frontend/serve/serve.go:39-97]()

---

## HTTP REST Endpoints & Routes

The server registers a broad set of HTTP routes to manage sessions, event streams, user commands, settings, attachments, history navigation, extensions, shell execution, and authentication. 

Notable general route categories include:

| Route Category | HTTP Method(s) | Representative Endpoints | Purpose |
|---|---|---|---|
| **Index & Static Assets** | GET | `/`, `/sessions/{id}`, `/assets/logo-wordmark.svg` | Serve main UI page and static icons |
| **Event Streaming (SSE)** | GET | `/events`, `/events/replay` | Real-time event feed and replay of history |
| **Session Management** | POST, GET | `/submit`, `/new`, `/resume`, `/cancel`, `/history` | Control input submission, session lifecycle |
| **Settings & Models** | POST, GET | `/preset`, `/model`, `/effort`, `/tool-approval-mode` | Configure agent presets, model switching |
| **Attachments & Files** | POST, GET, PUT | `/attachments`, `/workspace/file`, `/workspace/image` | Upload images, read/write workspace files |
| **Extensions & Plugins** | POST, GET | `/extensions/reload`, `/skills`, `/hooks` | Manage extensions, hooks, and skills |
| **Approval & Plan Workflow** | POST | `/approve`, `/plan`, `/plan-decision` | Control tool approvals and plan workflow decisions |
| **Authentication & Account** | POST, GET | `/account/login`, `/account/logout`, `/account/poll` | Handle user login and authentication state |

Sources: [internal/frontend/serve/serve.go:1-163](), [internal/frontend/serve/settings.go:36-38]()

---

## Server-Sent Events (SSE) Broadcasting

The `/events` endpoint upgrades an HTTP connection to an SSE channel that streams live kernel event updates as JSON payloads. Clients subscribe and receive a continuous flow of event objects that form the real-time transcript UI and enable live frontends [internal/frontend/serve/eventstream.go:27-37]().

- The broadcaster sinks emit typed `event.Event` instances.
- Replay and historical event queries are exposed on `/events/replay` for session rehydration utilizing `replayLog` and `subscriber` queues [internal/frontend/serve/eventstream.go:27-143]().

```mermaid
sequenceDiagram
    participant Client as "BrowserClient"
    participant Server as "serve.Server"
    participant Broadcaster as "serve.Broadcaster"
    participant Controller as "control.Controller"

    Client->>Server: GET_/events_SSE
    Server->>Broadcaster: SubscribeClient
    Controller->>Broadcaster: Emit_Event
    Broadcaster-->>Client: SSE_EventStream_JSON
```

Sources: [internal/frontend/serve/eventstream.go:27-143](), [internal/frontend/serve/broadcaster.go:111-163]()

---

## Session Input Submission & Turn Execution

User input to active session turns are POSTed to `/submit`. The server calls the controller’s submission methods (`SubmitHTTP`, `SubmitHTTPFormat`, `SubmitHTTPFrom`) synchronously with the user text [internal/session/control/turn_submit.go:29-60]().

- Input runs through slash command dispatch, @-reference resolution, and plan-mode composition.
- The controller runs one turn loop asynchronously, emitting events streamed via the broadcaster [internal/session/control/turn_submit.go:16-35]().

Sources: [internal/session/control/turn_submit.go:16-60]()

---

## Settings, Attachments, History & Catalog Management

The serve server exposes REST endpoints to update and fetch user and session settings:
- `/preset` POST to set the agent preset role [internal/frontend/serve/settings.go:20-34]().
- `/model` POST to switch the active underlying model reference [internal/frontend/serve/settings.go:40-53]().
- `/tool-approval-mode` POSTs to control tool approval flows [internal/frontend/serve/settings.go:121-136]().
- History and context token usage can be queried via `/history` and status snapshots via `/status` [internal/frontend/serve/settings.go:193-202]().

Sources: [internal/frontend/serve/settings.go:20-202]()

---

## Authentication, Device Share & QR Pairing

Authentication modes control access and user sessions on the server via `serve.authGate`:
- Token mode shares a pre-shared secret token [internal/frontend/serve/auth.go:145-150]().
- Password mode prompts for login and issues HMAC-signed session cookies with bcrypt password hashing [internal/frontend/serve/auth.go:44-48]().
- None mode allows open reads while guarding mutations [internal/frontend/serve/auth.go:37-37]().

```mermaid
graph LR
  subgraph Natural_Language_Space
    BrowserUser["BrowserOrDeviceUser"]
  end

  subgraph Code_Entity_Space
    AuthGate["serve.authGate"]
    RateLimiter["serve.rateLimit"]
    SessionHandler["serve.Server"]
  end

  BrowserUser -->|HTTP_Request| AuthGate
  AuthGate -->|Check_Token_Or_Password| RateLimiter
  RateLimiter -->|Allow_Or_Deny| AuthGate
  AuthGate -->|Proceed_To_Handler| SessionHandler
```

Sources: [internal/frontend/serve/auth.go:33-162]()

---

## Summary

The `internal/frontend/serve` HTTP server is a robust, concurrency-safe HTTP frontend that exposes the Reasonix controller session via REST and SSE APIs. It supports multiple client tabs, rich session lifecycle operations, streaming events, authentication, device sharing through QR pairing, and comprehensive settings management.

Sources: [internal/frontend/serve/serve.go:1-164](), [internal/frontend/serve/auth.go:33-162]()

---

# Page: Studio Host & Workspace Hub

# Studio Host & Workspace Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/reasonix-studio-host/main.go](cmd/reasonix-studio-host/main.go)
- [cmd/reasonix-studio-host/main_test.go](cmd/reasonix-studio-host/main_test.go)
- [desktop/electron/assets/entitlements.plist](desktop/electron/assets/entitlements.plist)
- [desktop/electron/assets/installer.nsh](desktop/electron/assets/installer.nsh)
- [desktop/electron/electron-builder.yml](desktop/electron/electron-builder.yml)
- [desktop/electron/package.json](desktop/electron/package.json)
- [desktop/electron/packaging/build-host.js](desktop/electron/packaging/build-host.js)
- [desktop/electron/packaging/pe.js](desktop/electron/packaging/pe.js)
- [desktop/electron/packaging/record-artifact-arch.js](desktop/electron/packaging/record-artifact-arch.js)
- [desktop/electron/pnpm-lock.yaml](desktop/electron/pnpm-lock.yaml)
- [desktop/electron/src/badge.js](desktop/electron/src/badge.js)
- [desktop/electron/src/browserguard.js](desktop/electron/src/browserguard.js)
- [desktop/electron/src/browserviews.js](desktop/electron/src/browserviews.js)
- [desktop/electron/src/cua.js](desktop/electron/src/cua.js)
- [desktop/electron/src/editmenu.js](desktop/electron/src/editmenu.js)
- [desktop/electron/src/layout.js](desktop/electron/src/layout.js)
- [desktop/electron/src/main.js](desktop/electron/src/main.js)
- [desktop/electron/src/menu.js](desktop/electron/src/menu.js)
- [desktop/electron/src/preload.js](desktop/electron/src/preload.js)
- [desktop/electron/src/reveal.js](desktop/electron/src/reveal.js)
- [desktop/electron/src/textcontextmenu.js](desktop/electron/src/textcontextmenu.js)
- [desktop/electron/src/uilang.js](desktop/electron/src/uilang.js)
- [desktop/electron/test/browser_fit_live.js](desktop/electron/test/browser_fit_live.js)
- [desktop/electron/test/browser_fit_pages.js](desktop/electron/test/browser_fit_pages.js)
- [desktop/electron/test/browser_live.js](desktop/electron/test/browser_live.js)
- [desktop/electron/test/computer_live.js](desktop/electron/test/computer_live.js)
- [desktop/electron/test/cua-service-fixture.js](desktop/electron/test/cua-service-fixture.js)
- [desktop/electron/test/livekit.js](desktop/electron/test/livekit.js)
- [desktop/electron/test/smoke.js](desktop/electron/test/smoke.js)
- [desktop/electron/test/unit.mjs](desktop/electron/test/unit.mjs)
- [desktop/frontend-next/src/i18n/en_window.ts](desktop/frontend-next/src/i18n/en_window.ts)
- [desktop/frontend-next/src/port/host.ts](desktop/frontend-next/src/port/host.ts)
- [desktop/frontend-next/src/port/host_reveal.test.ts](desktop/frontend-next/src/port/host_reveal.test.ts)
- [desktop/frontend-next/src/port/host_text_context_menu.test.ts](desktop/frontend-next/src/port/host_text_context_menu.test.ts)
- [desktop/frontend-next/src/ui/BrowserFailure.tsx](desktop/frontend-next/src/ui/BrowserFailure.tsx)
- [desktop/frontend-next/src/ui/BrowserPanel.tsx](desktop/frontend-next/src/ui/BrowserPanel.tsx)
- [desktop/frontend-next/src/ui/browser-panel.interaction.test.tsx](desktop/frontend-next/src/ui/browser-panel.interaction.test.tsx)
- [desktop/frontend-next/src/ui/remotedelete.interaction.test.tsx](desktop/frontend-next/src/ui/remotedelete.interaction.test.tsx)
- [desktop/frontend-next/src/ui/swap.ts](desktop/frontend-next/src/ui/swap.ts)
- [desktop/frontend-next/src/ui/unread-badge.test.tsx](desktop/frontend-next/src/ui/unread-badge.test.tsx)
- [docs/STUDIO_SHELL_BOUNDARIES.md](docs/STUDIO_SHELL_BOUNDARIES.md)
- [internal/contract/config/desktop_roundtrip_test.go](internal/contract/config/desktop_roundtrip_test.go)
- [internal/contract/surface/surface.go](internal/contract/surface/surface.go)
- [internal/contract/surface/surface_test.go](internal/contract/surface/surface_test.go)
- [internal/ext/plugin/lazy_cache_close_test.go](internal/ext/plugin/lazy_cache_close_test.go)
- [internal/frontend/serve/device_share_test.go](internal/frontend/serve/device_share_test.go)
- [internal/frontend/serve/hub.go](internal/frontend/serve/hub.go)
- [internal/frontend/serve/hub_archived_open_test.go](internal/frontend/serve/hub_archived_open_test.go)
- [internal/frontend/serve/hub_device.go](internal/frontend/serve/hub_device.go)
- [internal/frontend/serve/hub_projects.go](internal/frontend/serve/hub_projects.go)
- [internal/frontend/serve/hub_sync_test.go](internal/frontend/serve/hub_sync_test.go)
- [internal/frontend/serve/hub_test.go](internal/frontend/serve/hub_test.go)
- [internal/frontend/serve/hub_tree.go](internal/frontend/serve/hub_tree.go)
- [internal/frontend/serve/hub_tree_archive_test.go](internal/frontend/serve/hub_tree_archive_test.go)
- [internal/frontend/serve/hub_tree_blank_root_test.go](internal/frontend/serve/hub_tree_blank_root_test.go)
- [internal/frontend/serve/hub_tree_empty_test.go](internal/frontend/serve/hub_tree_empty_test.go)
- [internal/frontend/serve/hub_tree_launch_root_test.go](internal/frontend/serve/hub_tree_launch_root_test.go)
- [internal/frontend/serve/hub_tree_openlookup_test.go](internal/frontend/serve/hub_tree_openlookup_test.go)
- [internal/frontend/serve/hub_tree_order_test.go](internal/frontend/serve/hub_tree_order_test.go)
- [internal/frontend/serve/hub_tree_page.go](internal/frontend/serve/hub_tree_page.go)
- [internal/frontend/serve/hub_tree_remove_lineage_test.go](internal/frontend/serve/hub_tree_remove_lineage_test.go)
- [internal/frontend/serve/runtime_device_root_test.go](internal/frontend/serve/runtime_device_root_test.go)
- [internal/frontend/serve/session_versions_test.go](internal/frontend/serve/session_versions_test.go)
- [internal/frontend/serve/sessions_recovery.go](internal/frontend/serve/sessions_recovery.go)
- [internal/frontend/serve/switch_recovery_test.go](internal/frontend/serve/switch_recovery_test.go)
- [internal/frontend/serve/workspace.go](internal/frontend/serve/workspace.go)
- [internal/frontend/serve/workspace_capacity_test.go](internal/frontend/serve/workspace_capacity_test.go)
- [internal/frontend/serve/workspace_list.go](internal/frontend/serve/workspace_list.go)
- [internal/frontend/serve/workspace_prepare.go](internal/frontend/serve/workspace_prepare.go)
- [internal/frontend/serve/workspace_test.go](internal/frontend/serve/workspace_test.go)
- [internal/platform/worktree/cancel_test.go](internal/platform/worktree/cancel_test.go)
- [internal/platform/worktree/rollback.go](internal/platform/worktree/rollback.go)
- [internal/platform/worktree/rollback_boundary_test.go](internal/platform/worktree/rollback_boundary_test.go)
- [internal/platform/worktree/source_test.go](internal/platform/worktree/source_test.go)
- [internal/platform/worktree/worktree.go](internal/platform/worktree/worktree.go)
- [internal/platform/worktree/worktree_windows_test.go](internal/platform/worktree/worktree_windows_test.go)
- [internal/session/control/rewind.go](internal/session/control/rewind.go)
- [internal/session/control/rewind_versions.go](internal/session/control/rewind_versions.go)
- [internal/session/control/rewind_versions_test.go](internal/session/control/rewind_versions_test.go)
- [internal/state/sessionstore/branch.go](internal/state/sessionstore/branch.go)
- [internal/state/sessionstore/recovery_archive.go](internal/state/sessionstore/recovery_archive.go)
- [internal/state/sessionstore/recovery_archive_test.go](internal/state/sessionstore/recovery_archive_test.go)
- [internal/state/sessionstore/session_listing_helpers.go](internal/state/sessionstore/session_listing_helpers.go)
- [internal/state/sessionstore/session_sidecar_read_failure_test.go](internal/state/sessionstore/session_sidecar_read_failure_test.go)
- [internal/state/workspacelist/list.go](internal/state/workspacelist/list.go)
- [internal/state/workspacelist/list_test.go](internal/state/workspacelist/list_test.go)
- [release-notes/studio/unreleased/14658-installer-closes-running-studio.md](release-notes/studio/unreleased/14658-installer-closes-running-studio.md)
- [scripts/verify-linux-appimage.sh](scripts/verify-linux-appimage.sh)

</details>



## Purpose and Scope

This page details the implementation of the Studio Host binary (`cmd/reasonix-studio-host`) and the multi-workspace runtime hub (`internal/frontend/serve/hub.go`). The Studio Host serves as the non-window kernel process managed by the Electron shell, binding loopback sockets, minting per-launch cryptographic credentials, and wiring platform services. The workspace hub multiplexes multiple isolated chat sessions and projects, projecting unified sidebar trees, session version hierarchies, recovery lineage cleanup, and machine-scoped settings.

---

## 1. Host Entrypoint and Process Wiring

The `cmd/reasonix-studio-host` package acts as the backend kernel driver for the desktop application. It runs behind a local loopback socket, accepting commands from the Electron shell (`cmd/reasonix-studio-host/main.go:1-50` [cmd/reasonix-studio-host/main.go:1-50]()).

The host processes command-line flags (`-page`, `-instance-id`, `-studio-version`, `-studio-app`, `-studio-app-pid`, `-cua-driver`, `-crash-dir`, `-strip-package-grants`) to configure its environment before initializing subsystems (`cmd/reasonix-studio-host/main.go:112-146` [cmd/reasonix-studio-host/main.go:112-146]()). It coordinates application updates via `update.MaybeRunMacHandoff` and `update.MaybeRunTreeHandoff` [cmd/reasonix-studio-host/main.go:114-126]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:HostBootstrap"
        A["ShellProcessSpawn"] --> B["ParseCommandLineFlags"]
        B --> C["InitializeCrashReporting"]
        C --> D["BindLoopbackSocketAndMintCredential"]
    end

    subgraph "CodeEntitySpace:HostWiring"
        D --> E["main.main()"]
        E --> F["update.MaybeRunMacHandoff()"]
        E --> G["crashreport.InstallFatalLog()"]
        E --> H["run()"]
        H --> I["serve.NewHub()"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Host boot orchestration bridging CLI arguments to kernel initialization.*
Sources: `cmd/reasonix-studio-host/main.go:1-171` [cmd/reasonix-studio-host/main.go:1-171]()

---

## 2. Multi-Workspace Hub Runtime

The `serve.Hub` struct manages concurrent session execution (`internal/frontend/serve/hub.go:49-61` [internal/frontend/serve/hub.go:49-61]()). Each active conversation maps to a `Runtime` containing an independent `Server` instance, controller, event broadcaster, and lease keeper (`internal/frontend/serve/hub.go:120-133` [internal/frontend/serve/hub.go:120-133]()).

The hub maintains process-level resources shared across panes:
- `approvalStance`: Global posture mode (`Ask`, `Auto`, `YOLO`) inherited by new panes (`internal/frontend/serve/hub.go:89-116` [internal/frontend/serve/hub.go:89-116]()).
- `billing.Store` (`wallets`): Central cost and token tracking across runtimes (`internal/frontend/serve/hub.go:78-80` [internal/frontend/serve/hub.go:78-80]()).
- `Broadcaster` (`changes`): Global event multiplexer for sidebar updates (`internal/frontend/serve/hub.go:81-83` [internal/frontend/serve/hub.go:81-83]()).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:HubMultiplexing"
        J["IncomingClientRequest"] --> K["HubAuthGate"]
        K --> L["RuntimeRouter"]
        L --> M["ActiveSessionRuntime"]
    end

    subgraph "CodeEntitySpace:HubRuntime"
        K --> N["serve.Hub.Handler()"]
        N --> O["serve.Hub.Adopt()"]
        O --> P["serve.Runtime"]
        P --> Q["serve.Server"]
        P --> R["control.Controller"]
        P --> S["serve.Broadcaster"]
    end

    style K fill:none,stroke:#000,stroke-width:1px
    style N fill:none,stroke:#000,stroke-width:1px
    style O fill:none,stroke:#000,stroke-width:1px
    style P fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Hub session router structure and runtime isolation.*
Sources: `internal/frontend/serve/hub.go:1-180` [internal/frontend/serve/hub.go:1-180]()

---

## 3. Hub Settings & Workspace Tree

The workspace tree aggregates workspace folders and conversation files into a unified sidebar payload (`internal/frontend/serve/hub_tree.go:51-94` [internal/frontend/serve/hub_tree.go:51-94]()). Routing is registered in `registerTreeRoutes` (`internal/frontend/serve/hub_tree.go:29-49` [internal/frontend/serve/hub_tree.go:29-49]()), handling endpoints such as `GET /tree`, `POST /tree/workspaces`, and `POST /tree/sessions/archive`.

Session versioning and recovery lineages are resolved via `sessionstore.ListSessionVersions` (`internal/frontend/serve/hub_tree.go:99-117` [internal/frontend/serve/hub_tree.go:99-117]()) and archival operations via `archiveSession` (`internal/frontend/serve/hub_tree.go:166-173` [internal/frontend/serve/hub_tree.go:166-173]()).

Sources: `internal/frontend/serve/hub_tree.go:1-173` [internal/frontend/serve/hub_tree.go:1-173]()

---

## 4. Session Sweep & Archival

Session transcripts and sidecar metadata undergo periodic sweep operations to prune empty files and reconcile conflict-recovery copies. 

When sessions are archived via catalog modifications, metadata updates lock session sidecar paths and write transactional changes using lineage tracking, guaranteeing robust recovery rollbacks if persistence errors occur.

Sources: `internal/state/sessionstore/recovery_archive.go:1-175` [internal/state/sessionstore/recovery_archive.go:1-174]()

---

## 5. Surface Contract

Runtimes and hubs tag sessions with a `surface.Surface` descriptor (`internal/frontend/serve/hub.go:33-36` [internal/frontend/serve/hub.go:33-36]()). This ensures telemetry records, permission gates, and persistence logs distinguish between interactive desktop usage (`surface.Desktop`), programmatic HTTP API queries (`surface.Serve`), and embedded agent operations.

Sources: `internal/frontend/serve/hub.go:1-180` [internal/frontend/serve/hub.go:1-180]()

---

# Page: ACP Protocol (Agent Client Protocol)

# ACP Protocol (Agent Client Protocol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ACP.md](docs/ACP.md)
- [internal/assembly/boot/boot_test.go](internal/assembly/boot/boot_test.go)
- [internal/assembly/boot/effect_effort_in_place_test.go](internal/assembly/boot/effect_effort_in_place_test.go)
- [internal/base/testenv/vanish.go](internal/base/testenv/vanish.go)
- [internal/base/testenv/vanish_test.go](internal/base/testenv/vanish_test.go)
- [internal/base/testenv/vanish_windows.go](internal/base/testenv/vanish_windows.go)
- [internal/base/testenv/vanish_windows_test.go](internal/base/testenv/vanish_windows_test.go)
- [internal/contract/config/state_root_entries_test.go](internal/contract/config/state_root_entries_test.go)
- [internal/contract/config/state_root_walk_test.go](internal/contract/config/state_root_walk_test.go)
- [internal/contract/provider/resolver.go](internal/contract/provider/resolver.go)
- [internal/frontend/acp/additional_dirs.go](internal/frontend/acp/additional_dirs.go)
- [internal/frontend/acp/cancel_request.go](internal/frontend/acp/cancel_request.go)
- [internal/frontend/acp/cancel_request_test.go](internal/frontend/acp/cancel_request_test.go)
- [internal/frontend/acp/dispatch_extension_test.go](internal/frontend/acp/dispatch_extension_test.go)
- [internal/frontend/acp/e2e_test.go](internal/frontend/acp/e2e_test.go)
- [internal/frontend/acp/elicitation.go](internal/frontend/acp/elicitation.go)
- [internal/frontend/acp/elicitation_test.go](internal/frontend/acp/elicitation_test.go)
- [internal/frontend/acp/inbox.go](internal/frontend/acp/inbox.go)
- [internal/frontend/acp/inbox_test.go](internal/frontend/acp/inbox_test.go)
- [internal/frontend/acp/message_ids.go](internal/frontend/acp/message_ids.go)
- [internal/frontend/acp/message_ids_test.go](internal/frontend/acp/message_ids_test.go)
- [internal/frontend/acp/protocol.go](internal/frontend/acp/protocol.go)
- [internal/frontend/acp/reload_extensions_test.go](internal/frontend/acp/reload_extensions_test.go)
- [internal/frontend/acp/server.go](internal/frontend/acp/server.go)
- [internal/frontend/acp/server_test.go](internal/frontend/acp/server_test.go)
- [internal/frontend/acp/service.go](internal/frontend/acp/service.go)
- [internal/frontend/acp/service_lock_test.go](internal/frontend/acp/service_lock_test.go)
- [internal/frontend/acp/session.go](internal/frontend/acp/session.go)
- [internal/frontend/acp/session_config.go](internal/frontend/acp/session_config.go)
- [internal/frontend/acp/session_meta.go](internal/frontend/acp/session_meta.go)
- [internal/frontend/acp/shell_prompt.go](internal/frontend/acp/shell_prompt.go)
- [internal/frontend/acp/shell_prompt_test.go](internal/frontend/acp/shell_prompt_test.go)
- [internal/frontend/acp/skill_raw_test.go](internal/frontend/acp/skill_raw_test.go)
- [internal/frontend/acp/tool_approval_ceiling.go](internal/frontend/acp/tool_approval_ceiling.go)
- [internal/frontend/acp/tool_approval_ceiling_test.go](internal/frontend/acp/tool_approval_ceiling_test.go)
- [internal/frontend/cli/acp.go](internal/frontend/cli/acp.go)
- [internal/frontend/cli/acp_posture_effect_test.go](internal/frontend/cli/acp_posture_effect_test.go)
- [internal/frontend/cli/acp_test.go](internal/frontend/cli/acp_test.go)
- [internal/frontend/cli/default_model.go](internal/frontend/cli/default_model.go)
- [internal/frontend/cli/default_model_test.go](internal/frontend/cli/default_model_test.go)
- [internal/frontend/serve/effort_display_test.go](internal/frontend/serve/effort_display_test.go)
- [internal/frontend/serve/effort_switch.go](internal/frontend/serve/effort_switch.go)
- [internal/frontend/serve/switch_noop.go](internal/frontend/serve/switch_noop.go)
- [internal/frontend/serve/switch_noop_test.go](internal/frontend/serve/switch_noop_test.go)
- [internal/runtime/agent/request_effort.go](internal/runtime/agent/request_effort.go)
- [internal/runtime/delegation/child_effort.go](internal/runtime/delegation/child_effort.go)
- [internal/runtime/delegation/child_effort_test.go](internal/runtime/delegation/child_effort_test.go)
- [internal/session/control/effort_in_place.go](internal/session/control/effort_in_place.go)
- [internal/session/control/model_face.go](internal/session/control/model_face.go)
- [internal/session/control/runtime_selection.go](internal/session/control/runtime_selection.go)
- [internal/session/control/runtime_selection_test.go](internal/session/control/runtime_selection_test.go)
- [internal/state/storage/state_entries_guard_test.go](internal/state/storage/state_entries_guard_test.go)
- [tools/repolint/inboxrefusal.go](tools/repolint/inboxrefusal.go)
- [tools/repolint/inboxrefusal_test.go](tools/repolint/inboxrefusal_test.go)

</details>



The purpose of this document is to specify the internal architecture and implementation of the Agent Client Protocol (ACP) frontend service within the Reasonix codebase (`internal/frontend/acp`). The scope covers the JSON-RPC 2.0 transport layer, session lifecycle orchestration, workspace root confinement, session configuration axes, shell prompt extensions, MCP status integration, server locking mechanisms, and editor integrations [docs/ACP.md:1-13](), [internal/frontend/acp/service.go:30-128]().

## 1. Overview and Architecture

The `internal/frontend/acp` package implements **Agent Client Protocol (ACP) version 1**, a JSON-RPC 2.0 based communication standard enabling external host clients (such as IDE extensions or desktop wrappers) to drive the Reasonix kernel [docs/ACP.md:1-13](). It acts as an adapter layer over the Go kernel, mapping internal events to protocol-compliant notifications and bridging permission requests to host UI clients [internal/frontend/acp/service.go:30-56]().

### Key Components

| Component | Role | File Reference |
|:---|:---|:---|
| `Conn` | Manages NDJSON transport over `io.Reader`/`io.Writer`. | [internal/frontend/acp/service.go:92-93]() |
| `service` | Connection-wide state, including the session registry and RPC handlers. | [internal/frontend/acp/service.go:130-143]() |
| `SessionParams` | Encapsulates workspace path, MCP servers, sink, model overrides, and terminal runtimes for a session. | [internal/frontend/acp/session.go:93-103]() |
| `Factory` | Interface for assembling a `control.Controller` for new sessions. | [internal/frontend/acp/service.go:33-35]() |
| `acpSession` | Represents a live session, tracking its controller, running state, and cancellation. | [internal/frontend/acp/session.go:116-132]() |

### Natural Language to Code Entity Mapping: Protocol & Handshake

```mermaid
graph TD
    ClientHandshake["Client Handshake & Init"]
    NewSessionReq["Open Workspace Session"]
    PromptExec["Execute Prompt Turn"]
    ConfigOption["Configure Model or Effort"]

    InitHandler["acp.service.initialize"]
    NewSessionHandler["acp.service.sessionNew"]
    PromptHandler["acp.service.sessionPrompt"]
    ConfigHandler["acp.service.sessionSetConfigOption"]
    ConnServer["acp.Conn.Serve"]
    SessStruct["acp.acpSession"]

    ClientHandshake -.-> InitHandler
    InitHandler --> ConnServer
    NewSessionReq -.-> NewSessionHandler
    NewSessionHandler --> SessStruct
    PromptExec -.-> PromptHandler
    PromptHandler --> SessStruct
    ConfigOption -.-> ConfigHandler
    ConfigHandler --> SessStruct
```
Sources: [docs/ACP.md:42-74](), [internal/frontend/acp/service.go:100-125](), [internal/frontend/acp/session.go:53-132]()

---

## 2. Server Transport, Framing and Locking

The protocol uses NDJSON over standard input and output streams (`os.Stdin` and `os.Stdout`) [docs/ACP.md:9-10](). The server manages connection lifecycles, and thread safety is maintained across concurrent ACP method invocations [internal/frontend/acp/service_lock_test.go:21-103]().

- **Concurrency & Rebuild Serialization**: Configuration changes and session switches use specialized locking patterns (`sess.mu`, `sess.stateChangeMu`) to ensure that background turns, state updates, and controller rebuilds do not interleave incorrectly [internal/frontend/acp/session_config.go:197-203](), [internal/frontend/acp/service_lock_test.go:21-103]().
- **Standard Streams**: Standard output is reserved strictly for ACP JSON-RPC messages; diagnostics and logging are routed exclusively to standard error [docs/ACP.md:35-38]().

Sources: [docs/ACP.md:9-39](), [internal/frontend/acp/service_lock_test.go:21-189]()

---

## 3. Session Lifecycle & Persistence

Each ACP session owns an independent Reasonix controller (`control.Controller`), workspace root, model, execution setting, collaboration mode, approval mode, and persisted transcript [docs/ACP.md:99-101]().

### Session Lifecycle Methods

| Method | Behavior | Source Reference |
|:---|:---|:---|
| `session/new` | Opens a session for an absolute `cwd` and returns its configuration state. | [docs/ACP.md:105-105](), [internal/frontend/acp/session.go:53-173]() |
| `session/load` | Opens a persisted ACP session and replays its transcript as `session/update` notifications. | [docs/ACP.md:106-106](), [internal/frontend/acp/service.go:103-103]() |
| `session/resume` | Opens a persisted session without replaying the transcript. | [docs/ACP.md:107-107](), [internal/frontend/acp/service.go:104-104]() |
| `session/prompt` | Runs one turn and streams updates until it returns a stop reason. | [docs/ACP.md:108-108](), [internal/frontend/acp/service.go:105-105]() |
| `session/cancel` | Cancels the active turn via a notification. | [docs/ACP.md:109-109](), [internal/frontend/acp/service.go:125-125]() |
| `session/close` | Stops a live session and releases resources without deleting history. | [docs/ACP.md:111-111](), [internal/frontend/acp/service.go:122-122]() |
| `session/delete` | Stops the session and removes persisted ACP history. | [docs/ACP.md:112-112](), [internal/frontend/acp/service.go:124-124]() |

### Natural Language to Code Entity Mapping: Session Lifecycle Flow

```mermaid
graph TD
    LoadHistory["Load Past Transcript"]
    RunPromptTurn["Process User Message"]
    CloseSession["Close Active Session"]

    LoadHandler["acp.service.sessionLoad"]
    PromptHandler["acp.service.sessionPrompt"]
    CloseHandler["acp.service.sessionClose"]
    CtrlNew["control.Controller.New"]
    SessionLease["sessionstore.TryAcquireSessionLease"]

    LoadHistory -.-> LoadHandler
    LoadHandler --> SessionLease
    RunPromptTurn -.-> PromptHandler
    PromptHandler --> CtrlNew
    CloseSession -.-> CloseHandler
    CloseHandler --> CtrlNew
```
Sources: [docs/ACP.md:103-112](), [internal/frontend/acp/session.go:53-152](), [internal/frontend/acp/service.go:102-124]()

---

## 4. Session Configuration & Controls

Reasonix exposes independent controls for model selection, reasoning effort, execution settings (agent presets), collaboration mode, and tool approval [docs/ACP.md:133-145]().

### Configuration Axes and Wire Surface

| Control | Values | Wire Surface |
|:---|:---|:---|
| Collaboration mode | `normal`, `plan`, `goal` | `modes` and `session/set_mode` [docs/ACP.md:140-140]() |
| Model | Configured `provider/model` entries | `configOptions` with `id: model` [docs/ACP.md:141-141]() |
| Reasoning effort | Provider-supported levels or `auto` | `configOptions` with `id: effort` [docs/ACP.md:142-142]() |
| Execution setting | `light`, `balanced`, `delivery` | `configOptions` with `id: agent_preset` [docs/ACP.md:143-143]() |
| Tool approval | `ask`, `auto`, `yolo` | `configOptions` with `id: tool_approval` [docs/ACP.md:144-144]() |

Configuration updates are queued and resolved through `resolveSessionConfigDeltas` and applied via `switchSessionConfig` or controller rebuild mechanisms [internal/frontend/acp/session_config.go:135-146]().

Sources: [docs/ACP.md:133-156](), [internal/frontend/acp/session_config.go:73-215]()

---

## 5. Shell Prompts

The protocol handles special prompt prefixes such as `!` [internal/frontend/acp/shell_prompt.go:1-20](). A `!` line represents the user's local shell command, executed directly and streamed back as a tool call before model execution [internal/frontend/acp/shell_prompt.go:1-25]().

- **Polling Loop**: Commands are polled periodically via interval tickers until completion or cancellation [internal/frontend/acp/shell_prompt.go:1-34]().

Sources: [internal/frontend/acp/shell_prompt.go:1-34]()

---

## 6. MCP Status & Server Integration

Sessions can incorporate Model Context Protocol (MCP) servers supplied during initialization or session creation (`session/new`, `session/load`, `session/resume`) [docs/ACP.md:114-118](). 

- Supports `stdio`, Streamable HTTP, and legacy SSE servers [docs/ACP.md:114-117]().
- Server health and tool capabilities are published asynchronously to status sinks [internal/frontend/acp/service.go:169-170]().

Sources: [docs/ACP.md:114-118](), [internal/frontend/acp/service.go:160-171]()

---

## 7. Permission Bridge

The ACP protocol bridges the kernel's permission gate to the client's UI via the `session/request_permission` method [internal/frontend/acp/protocol.go:1-20]().

1. The agent encounters a gated tool and triggers an approval event.
2. The update sink captures the event and issues a `session/request_permission` RPC request to the host.
3. The host replies with a user decision (e.g., allow once, allow always, deny), unblocking the agent execution loop.

Sources: [internal/frontend/acp/protocol.go:1-30](), [docs/ACP.md:1-13]()

---

# Page: Provider Setup & Model Management APIs

# Provider Setup & Model Management APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/reasonix-studio-host/diskwatch.go](cmd/reasonix-studio-host/diskwatch.go)
- [cmd/reasonix-studio-host/diskwatch_test.go](cmd/reasonix-studio-host/diskwatch_test.go)
- [desktop/frontend-next/perf/codes.mjs](desktop/frontend-next/perf/codes.mjs)
- [desktop/frontend-next/perf/i18n.mjs](desktop/frontend-next/perf/i18n.mjs)
- [desktop/frontend-next/perf/idle.mjs](desktop/frontend-next/perf/idle.mjs)
- [desktop/frontend-next/perf/models.mjs](desktop/frontend-next/perf/models.mjs)
- [desktop/frontend-next/perf/panes.mjs](desktop/frontend-next/perf/panes.mjs)
- [desktop/frontend-next/perf/profile.mjs](desktop/frontend-next/perf/profile.mjs)
- [desktop/frontend-next/src/i18n/format.test.ts](desktop/frontend-next/src/i18n/format.test.ts)
- [desktop/frontend-next/src/i18n/format.ts](desktop/frontend-next/src/i18n/format.ts)
- [desktop/frontend-next/src/port/mock_provider.ts](desktop/frontend-next/src/port/mock_provider.ts)
- [desktop/frontend-next/src/port/provider.ts](desktop/frontend-next/src/port/provider.ts)
- [desktop/frontend-next/src/state/overview.test.ts](desktop/frontend-next/src/state/overview.test.ts)
- [desktop/frontend-next/src/state/overview.ts](desktop/frontend-next/src/state/overview.ts)
- [desktop/frontend-next/src/state/usage.test.ts](desktop/frontend-next/src/state/usage.test.ts)
- [desktop/frontend-next/src/state/usage.ts](desktop/frontend-next/src/state/usage.ts)
- [desktop/frontend-next/src/styles/overview.css](desktop/frontend-next/src/styles/overview.css)
- [desktop/frontend-next/src/ui/AddProvider.test.tsx](desktop/frontend-next/src/ui/AddProvider.test.tsx)
- [desktop/frontend-next/src/ui/AddProvider.tsx](desktop/frontend-next/src/ui/AddProvider.tsx)
- [desktop/frontend-next/src/ui/EditConn.protocol.interaction.test.tsx](desktop/frontend-next/src/ui/EditConn.protocol.interaction.test.tsx)
- [desktop/frontend-next/src/ui/EditConn.save-draft.interaction.test.tsx](desktop/frontend-next/src/ui/EditConn.save-draft.interaction.test.tsx)
- [desktop/frontend-next/src/ui/EditConn.test.tsx](desktop/frontend-next/src/ui/EditConn.test.tsx)
- [desktop/frontend-next/src/ui/EditConn.tsx](desktop/frontend-next/src/ui/EditConn.tsx)
- [desktop/frontend-next/src/ui/MeterRail.overview.interaction.test.tsx](desktop/frontend-next/src/ui/MeterRail.overview.interaction.test.tsx)
- [desktop/frontend-next/src/ui/MeterRail.speed.test.tsx](desktop/frontend-next/src/ui/MeterRail.speed.test.tsx)
- [desktop/frontend-next/src/ui/MeterRail.tsx](desktop/frontend-next/src/ui/MeterRail.tsx)
- [desktop/frontend-next/src/ui/ModelChoice.tsx](desktop/frontend-next/src/ui/ModelChoice.tsx)
- [desktop/frontend-next/src/ui/ModelEfforts.test.tsx](desktop/frontend-next/src/ui/ModelEfforts.test.tsx)
- [desktop/frontend-next/src/ui/ModelEfforts.tsx](desktop/frontend-next/src/ui/ModelEfforts.tsx)
- [desktop/frontend-next/src/ui/Models.tsx](desktop/frontend-next/src/ui/Models.tsx)
- [desktop/frontend-next/src/ui/ProviderDetail.tsx](desktop/frontend-next/src/ui/ProviderDetail.tsx)
- [desktop/frontend-next/src/ui/Providers.tsx](desktop/frontend-next/src/ui/Providers.tsx)
- [desktop/frontend-next/src/ui/SessionOverviewCard.tsx](desktop/frontend-next/src/ui/SessionOverviewCard.tsx)
- [desktop/frontend-next/src/ui/launch-health.interaction.test.tsx](desktop/frontend-next/src/ui/launch-health.interaction.test.tsx)
- [desktop/frontend-next/src/ui/launchhealth.ts](desktop/frontend-next/src/ui/launchhealth.ts)
- [desktop/frontend-next/src/ui/provider_batch.interaction.test.tsx](desktop/frontend-next/src/ui/provider_batch.interaction.test.tsx)
- [desktop/frontend-next/src/ui/provider_check.interaction.test.tsx](desktop/frontend-next/src/ui/provider_check.interaction.test.tsx)
- [desktop/frontend-next/src/ui/provider_results.interaction.test.tsx](desktop/frontend-next/src/ui/provider_results.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-deferred.interaction.test.tsx](desktop/frontend-next/src/ui/settings-deferred.interaction.test.tsx)
- [desktop/frontend-next/src/ui/vendors.test.ts](desktop/frontend-next/src/ui/vendors.test.ts)
- [desktop/frontend-next/src/ui/vendors.ts](desktop/frontend-next/src/ui/vendors.ts)
- [internal/assembly/boot/glm_relay_contract_effect_test.go](internal/assembly/boot/glm_relay_contract_effect_test.go)
- [internal/assembly/boot/glm_typed_menu_effect_test.go](internal/assembly/boot/glm_typed_menu_effect_test.go)
- [internal/assembly/boot/provider_config.go](internal/assembly/boot/provider_config.go)
- [internal/assembly/boot/provider_config_test.go](internal/assembly/boot/provider_config_test.go)
- [internal/contract/config/effort.go](internal/contract/config/effort.go)
- [internal/contract/config/effort_glm_contract_test.go](internal/contract/config/effort_glm_contract_test.go)
- [internal/contract/config/effort_test.go](internal/contract/config/effort_test.go)
- [internal/contract/config/glm_typed_menu_test.go](internal/contract/config/glm_typed_menu_test.go)
- [internal/contract/config/model_alias.go](internal/contract/config/model_alias.go)
- [internal/contract/config/model_alias_test.go](internal/contract/config/model_alias_test.go)
- [internal/contract/config/model_effort.go](internal/contract/config/model_effort.go)
- [internal/contract/config/provider_entry.go](internal/contract/config/provider_entry.go)
- [internal/contract/config/provider_model_rename.go](internal/contract/config/provider_model_rename.go)
- [internal/contract/config/provider_presets_gemini_test.go](internal/contract/config/provider_presets_gemini_test.go)
- [internal/contract/config/render_providers.go](internal/contract/config/render_providers.go)
- [internal/contract/config/video.go](internal/contract/config/video.go)
- [internal/contract/config/video_test.go](internal/contract/config/video_test.go)
- [internal/contract/provider/projection.go](internal/contract/provider/projection.go)
- [internal/contract/provider/projection_video_test.go](internal/contract/provider/projection_video_test.go)
- [internal/contract/provider/provider.go](internal/contract/provider/provider.go)
- [internal/contract/provider/stream_interrupt_test.go](internal/contract/provider/stream_interrupt_test.go)
- [internal/contract/provider/video.go](internal/contract/provider/video.go)
- [internal/contract/provider/video_address.go](internal/contract/provider/video_address.go)
- [internal/contract/provider/video_address_test.go](internal/contract/provider/video_address_test.go)
- [internal/contract/provider/video_codes.go](internal/contract/provider/video_codes.go)
- [internal/contract/provider/zhipu_effort.go](internal/contract/provider/zhipu_effort.go)
- [internal/frontend/serve/modelcaps.go](internal/frontend/serve/modelcaps.go)
- [internal/frontend/serve/provider_edit.go](internal/frontend/serve/provider_edit.go)
- [internal/frontend/serve/provider_edit_test.go](internal/frontend/serve/provider_edit_test.go)
- [internal/frontend/serve/provider_model_effort.go](internal/frontend/serve/provider_model_effort.go)
- [internal/frontend/serve/provider_model_effort_test.go](internal/frontend/serve/provider_model_effort_test.go)
- [internal/frontend/serve/providers.go](internal/frontend/serve/providers.go)
- [internal/model/gemini/gemini.go](internal/model/gemini/gemini.go)
- [internal/model/gemini/video.go](internal/model/gemini/video.go)
- [internal/model/gemini/video_test.go](internal/model/gemini/video_test.go)
- [internal/model/openai/openai_test.go](internal/model/openai/openai_test.go)
- [internal/model/openai/video.go](internal/model/openai/video.go)
- [internal/model/openai/video_test.go](internal/model/openai/video_test.go)
- [release-notes/studio/2.9.0.md](release-notes/studio/2.9.0.md)

</details>



## Purpose and Scope
This page documents the technical implementation of provider setup, model catalogs, vendor presets, effort configuration, and associated backend HTTP routes (`providers.go`, `provider_edit.go`, `provider_check.go`) alongside their frontend counterparts in the Electron desktop studio (`Providers`, `EditConn`, `AddProvider`, `ModelChoice`, `ProviderDetail`). It bridges the Go configuration kernel with user-facing management interfaces, ensuring credentials remain secure while model discovery, capabilities (vision, web search, reasoning effort), and protocol routing stay dynamic.

Sources: `internal/frontend/serve/providers.go:1-54` [], `desktop/frontend-next/src/ui/Providers.tsx:23-36` [], `desktop/frontend-next/src/ui/EditConn.tsx:24-30` []

---

## 1. Backend Endpoints & Host Grant Architecture
The Serve Hub exposes provider management endpoints guarded by host-level authorization. Because adding or editing a provider writes API keys into the local machine's credential store, network-exposed servers must explicitly deny editing unless the host explicitly grants local window authority via `AllowProviderEdit()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Host Authorization"
        A["Network Request"] --> B{"Server Has Host Grant?"}
    end
    subgraph "CodeEntitySpace: serve package"
        B -- "No" --> C["serve.hostGrants.providerEdit == false"]
        C --> D["refuse(w, http.StatusForbidden, provider.editing_disabled)"]
        B -- "Yes" --> E["serve.hostGrants.providerEdit == true"]
        E --> F["serve.registerProviderRoutes(mux)"]
        F --> G["serve.editProvider(w, r)"]
        F --> H["serve.checkProvider(w, r)"]
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
```

### Route Registry & Host Grants
* `hostGrants` bundles single-client decisions, controlling whether workspace switching, account auth, provider edits, and local desktop actions are permitted [internal/frontend/serve/providers.go:28-34]().
* `AllowProviderEdit()` flips `s.grants.providerEdit = true` [internal/frontend/serve/providers.go:40]().
* `registerProviderRoutes` binds HTTP methods to handler functions on `*Server` [internal/frontend/serve/providers.go:42-53]():
  * `GET /providers` [internal/frontend/serve/providers.go:43]()
  * `GET /providers/protocols` [internal/frontend/serve/providers.go:44]()
  * `GET /providers/presets` [internal/frontend/serve/providers.go:45]()
  * `POST /providers/presets/install` [internal/frontend/serve/providers.go:46]()
  * `POST /providers` [internal/frontend/serve/providers.go:47]()
  * `POST /providers/probe` [internal/frontend/serve/providers.go:48]()
  * `POST /providers/remove` [internal/frontend/serve/providers.go:49]()
  * `POST /providers/edit` [internal/frontend/serve/providers.go:50]()
  * `POST /providers/display-name` [internal/frontend/serve/providers.go:51]()

Sources: `internal/frontend/serve/providers.go:28-54` []

---

## 2. Provider Editing & Config Mutation Flow
When modifying existing connections via `POST /providers/edit`, the backend preserves per-model prices, effort vocabularies, context windows, and headers that form panels cannot display directly, avoiding wholesale record replacement.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Edit Pipeline"
        I["Client Submit EditConn Form"] --> J["POST /providers/edit"]
    end
    subgraph "CodeEntitySpace: Config & Persistence"
        J --> K["serve.editProvider(w, r)"]
        K --> L["config.LoadForEdit(config.UserConfigPath())"]
        L --> M["config.Config.Provider(name)"]
        M --> N["Apply Mutators & Validate applyVisionSelection, applyModelLimits, applyReasoningFields"]
        N --> O["config.SetCredential(entry.APIKeyEnv, key)"]
        N --> P["config.Config.SaveTo(config.UserConfigPath())"]
        P --> Q["serve.applyEditedProvider(w, r, entry, changed, wasListed)"]
    end

    style I fill:none,stroke:#333,stroke-width:2px
    style K fill:none,stroke:#333,stroke-width:2px
    style P fill:none,stroke:#333,stroke-width:2px
```

### Key Implementation Details
* `editProvider` decodes partial updates (`BaseURL`, `Kind`, `Models`, `Default`, `Vision`, `ContextWindow`, `MaxOutputTokens`, `IdleTimeoutSeconds`, `Headers`, `ExtraBody`, `ReasoningProtocol`, `SupportedEfforts`, `DefaultEffort`, `ModelEfforts`, `ModelLimits`) [internal/frontend/serve/provider_edit.go:23-119]().
* API keys are stored separately via `config.SetCredential`, ensuring secrets never leak into plaintext configuration TOML files [internal/frontend/serve/provider_edit.go:105-110]().
* `providerEditBody` uses pointers for optional fields so that unsent fields are not confused with empty clear operations [internal/frontend/serve/provider_edit.go:124-164]().

Sources: `internal/frontend/serve/provider_edit.go:23-164` []

---

## 3. Desktop UI Architecture: Providers, EditConn, AddProvider & ModelChoice
The React/TypeScript frontend provides rich interactive management screens under `desktop/frontend-next/src/ui/`.

### Core UI Components & Data Models
* `Port`: Interface defining client methods for fetching providers, protocols, presets, saving/editing sources, and probing/checking [desktop/frontend-next/src/ui/Providers.tsx:23-36]().
* `Account`: Groups configured entries sharing the same host endpoint while separating distinct tenants or protocol doors [desktop/frontend-next/src/ui/Providers.tsx:39-49](). `groupAccounts` aggregates raw entries into structured accounts [desktop/frontend-next/src/ui/Providers.tsx:51-77]().
* `EditConn`: Manages provider editing, connection attributes, thinking protocols, model selection, and verification [desktop/frontend-next/src/ui/EditConn.tsx:24-30](). It supports a `declare` flag to auto-focus reasoning fields when endpoints report missing effort vocabularies [desktop/frontend-next/src/ui/EditConn.tsx:24-30]().
* `AddProvider`: Implements new source onboarding, guiding users through base URL typing, credential entry, preset gallery integration (`PresetGallery`), and live probe execution (`port.probeProvider`) [desktop/frontend-next/src/ui/AddProvider.tsx:20-36]().
* `ModelChoice`: Renders searchable model lists with performance caps (`CAP = 60`), filtering unselected tails while preserving ticked models [desktop/frontend-next/src/ui/ModelChoice.tsx:11-71](). Provides inline verification actions (`onCheck`), vision toggles (`onVision`), and default assignment (`onDefault`) [desktop/frontend-next/src/ui/ModelChoice.tsx:68-162]().

Sources: `desktop/frontend-next/src/ui/Providers.tsx:23-77` [], `desktop/frontend-next/src/ui/EditConn.tsx:24-30` [], `desktop/frontend-next/src/ui/AddProvider.tsx:20-36` [], `desktop/frontend-next/src/ui/ModelChoice.tsx:11-71` []

---

## 4. Probing, Model Checks, and Effort Switches
To verify connectivity and model availability without saving broken configurations, the backend and frontend collaborate on endpoint probing and single-model validation.

### Probing & Model Verification
* `ProviderEntry` data structure in the frontend (`desktop/frontend-next/src/port/provider.ts`) and backend (`internal/contract/config/provider_entry.go`) models provider capabilities, reasoning protocols (`ReasoningProtocol`, `SupportedEfforts`, `DefaultEffort`), vision switches, and pricing catalogs [desktop/frontend-next/src/port/provider.ts:4-103](), [internal/contract/config/provider_entry.go:28-113]().
* Protocol configurations (`Protocol`) declare discovery formats, server-side web search capabilities, and reasoning parameter support [desktop/frontend-next/src/port/provider.ts:107-125]().
* Presets (`ProviderPreset`) provide curated starting points for popular vendors like DeepSeek, OpenAI, Anthropic, and compatible gateways [desktop/frontend-next/src/port/provider.ts:130-138]().

Sources: `desktop/frontend-next/src/port/provider.ts:4-138` [], `internal/contract/config/provider_entry.go:28-113` []

---

# Page: Reasonix Studio Desktop Application

# Reasonix Studio Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/studio.yml](.github/workflows/studio.yml)
- [cmd/reasonix-studio-host/main.go](cmd/reasonix-studio-host/main.go)
- [cmd/reasonix-studio-host/main_test.go](cmd/reasonix-studio-host/main_test.go)
- [desktop/electron/assets/entitlements.plist](desktop/electron/assets/entitlements.plist)
- [desktop/electron/assets/installer.nsh](desktop/electron/assets/installer.nsh)
- [desktop/electron/electron-builder.yml](desktop/electron/electron-builder.yml)
- [desktop/electron/package.json](desktop/electron/package.json)
- [desktop/electron/packaging/build-host.js](desktop/electron/packaging/build-host.js)
- [desktop/electron/packaging/pe.js](desktop/electron/packaging/pe.js)
- [desktop/electron/packaging/record-artifact-arch.js](desktop/electron/packaging/record-artifact-arch.js)
- [desktop/electron/pnpm-lock.yaml](desktop/electron/pnpm-lock.yaml)
- [desktop/electron/src/badge.js](desktop/electron/src/badge.js)
- [desktop/electron/src/browserguard.js](desktop/electron/src/browserguard.js)
- [desktop/electron/src/browserviews.js](desktop/electron/src/browserviews.js)
- [desktop/electron/src/cua.js](desktop/electron/src/cua.js)
- [desktop/electron/src/editmenu.js](desktop/electron/src/editmenu.js)
- [desktop/electron/src/layout.js](desktop/electron/src/layout.js)
- [desktop/electron/src/main.js](desktop/electron/src/main.js)
- [desktop/electron/src/menu.js](desktop/electron/src/menu.js)
- [desktop/electron/src/preload.js](desktop/electron/src/preload.js)
- [desktop/electron/src/reveal.js](desktop/electron/src/reveal.js)
- [desktop/electron/src/textcontextmenu.js](desktop/electron/src/textcontextmenu.js)
- [desktop/electron/src/uilang.js](desktop/electron/src/uilang.js)
- [desktop/electron/test/browser_fit_live.js](desktop/electron/test/browser_fit_live.js)
- [desktop/electron/test/browser_fit_pages.js](desktop/electron/test/browser_fit_pages.js)
- [desktop/electron/test/browser_live.js](desktop/electron/test/browser_live.js)
- [desktop/electron/test/computer_live.js](desktop/electron/test/computer_live.js)
- [desktop/electron/test/cua-service-fixture.js](desktop/electron/test/cua-service-fixture.js)
- [desktop/electron/test/livekit.js](desktop/electron/test/livekit.js)
- [desktop/electron/test/smoke.js](desktop/electron/test/smoke.js)
- [desktop/electron/test/unit.mjs](desktop/electron/test/unit.mjs)
- [desktop/frontend-next/perf/README.md](desktop/frontend-next/perf/README.md)
- [desktop/frontend-next/perf/harness.tsx](desktop/frontend-next/perf/harness.tsx)
- [desktop/frontend-next/perf/project-header.mjs](desktop/frontend-next/perf/project-header.mjs)
- [desktop/frontend-next/perf/rail-rows-align.mjs](desktop/frontend-next/perf/rail-rows-align.mjs)
- [desktop/frontend-next/perf/rail-rows-typography.mjs](desktop/frontend-next/perf/rail-rows-typography.mjs)
- [desktop/frontend-next/perf/sidebar.mjs](desktop/frontend-next/perf/sidebar.mjs)
- [desktop/frontend-next/src/actions.ts](desktop/frontend-next/src/actions.ts)
- [desktop/frontend-next/src/i18n/en.ts](desktop/frontend-next/src/i18n/en.ts)
- [desktop/frontend-next/src/i18n/en_kernel.ts](desktop/frontend-next/src/i18n/en_kernel.ts)
- [desktop/frontend-next/src/i18n/en_settings.ts](desktop/frontend-next/src/i18n/en_settings.ts)
- [desktop/frontend-next/src/i18n/en_window.ts](desktop/frontend-next/src/i18n/en_window.ts)
- [desktop/frontend-next/src/i18n/kernel.ts](desktop/frontend-next/src/i18n/kernel.ts)
- [desktop/frontend-next/src/main.tsx](desktop/frontend-next/src/main.tsx)
- [desktop/frontend-next/src/port/boundary.ts](desktop/frontend-next/src/port/boundary.ts)
- [desktop/frontend-next/src/port/host.ts](desktop/frontend-next/src/port/host.ts)
- [desktop/frontend-next/src/port/host_reveal.test.ts](desktop/frontend-next/src/port/host_reveal.test.ts)
- [desktop/frontend-next/src/port/host_text_context_menu.test.ts](desktop/frontend-next/src/port/host_text_context_menu.test.ts)
- [desktop/frontend-next/src/port/mock.ts](desktop/frontend-next/src/port/mock.ts)
- [desktop/frontend-next/src/port/mock_boundary.ts](desktop/frontend-next/src/port/mock_boundary.ts)
- [desktop/frontend-next/src/port/port.ts](desktop/frontend-next/src/port/port.ts)
- [desktop/frontend-next/src/port/sse.ts](desktop/frontend-next/src/port/sse.ts)
- [desktop/frontend-next/src/port/sse_boundary.ts](desktop/frontend-next/src/port/sse_boundary.ts)
- [desktop/frontend-next/src/state/prefs.ts](desktop/frontend-next/src/state/prefs.ts)
- [desktop/frontend-next/src/styles/LAYOUT.md](desktop/frontend-next/src/styles/LAYOUT.md)
- [desktop/frontend-next/src/styles/app.css](desktop/frontend-next/src/styles/app.css)
- [desktop/frontend-next/src/styles/studio.css](desktop/frontend-next/src/styles/studio.css)
- [desktop/frontend-next/src/styles/treerows.css](desktop/frontend-next/src/styles/treerows.css)
- [desktop/frontend-next/src/ui/App.tsx](desktop/frontend-next/src/ui/App.tsx)
- [desktop/frontend-next/src/ui/Appearance.tsx](desktop/frontend-next/src/ui/Appearance.tsx)
- [desktop/frontend-next/src/ui/BrowserFailure.tsx](desktop/frontend-next/src/ui/BrowserFailure.tsx)
- [desktop/frontend-next/src/ui/BrowserPanel.tsx](desktop/frontend-next/src/ui/BrowserPanel.tsx)
- [desktop/frontend-next/src/ui/Chrome.tsx](desktop/frontend-next/src/ui/Chrome.tsx)
- [desktop/frontend-next/src/ui/Pane.tsx](desktop/frontend-next/src/ui/Pane.tsx)
- [desktop/frontend-next/src/ui/RemoteProjectMenu.tsx](desktop/frontend-next/src/ui/RemoteProjectMenu.tsx)
- [desktop/frontend-next/src/ui/RowCount.tsx](desktop/frontend-next/src/ui/RowCount.tsx)
- [desktop/frontend-next/src/ui/Settings.tsx](desktop/frontend-next/src/ui/Settings.tsx)
- [desktop/frontend-next/src/ui/Sidebar.tsx](desktop/frontend-next/src/ui/Sidebar.tsx)
- [desktop/frontend-next/src/ui/browser-panel.interaction.test.tsx](desktop/frontend-next/src/ui/browser-panel.interaction.test.tsx)
- [desktop/frontend-next/src/ui/feedback-no-pane.interaction.test.tsx](desktop/frontend-next/src/ui/feedback-no-pane.interaction.test.tsx)
- [desktop/frontend-next/src/ui/nav-parity.interaction.test.tsx](desktop/frontend-next/src/ui/nav-parity.interaction.test.tsx)
- [desktop/frontend-next/src/ui/prefsnav.tsx](desktop/frontend-next/src/ui/prefsnav.tsx)
- [desktop/frontend-next/src/ui/rail-hierarchy.interaction.test.tsx](desktop/frontend-next/src/ui/rail-hierarchy.interaction.test.tsx)
- [desktop/frontend-next/src/ui/remote-group.interaction.test.tsx](desktop/frontend-next/src/ui/remote-group.interaction.test.tsx)
- [desktop/frontend-next/src/ui/remote-session-count.interaction.test.tsx](desktop/frontend-next/src/ui/remote-session-count.interaction.test.tsx)
- [desktop/frontend-next/src/ui/remotedelete.interaction.test.tsx](desktop/frontend-next/src/ui/remotedelete.interaction.test.tsx)
- [desktop/frontend-next/src/ui/session-paging.interaction.test.tsx](desktop/frontend-next/src/ui/session-paging.interaction.test.tsx)
- [desktop/frontend-next/src/ui/session-sync.interaction.test.tsx](desktop/frontend-next/src/ui/session-sync.interaction.test.tsx)
- [desktop/frontend-next/src/ui/sidebar-first-read.interaction.test.tsx](desktop/frontend-next/src/ui/sidebar-first-read.interaction.test.tsx)
- [desktop/frontend-next/src/ui/sidebar-machines.interaction.test.tsx](desktop/frontend-next/src/ui/sidebar-machines.interaction.test.tsx)
- [desktop/frontend-next/src/ui/swap.ts](desktop/frontend-next/src/ui/swap.ts)
- [desktop/frontend-next/src/ui/unread-badge.test.tsx](desktop/frontend-next/src/ui/unread-badge.test.tsx)
- [desktop/frontend-next/src/ui/usePaneForSheets.ts](desktop/frontend-next/src/ui/usePaneForSheets.ts)
- [desktop/frontend-next/src/ui/worktree-project.interaction.test.tsx](desktop/frontend-next/src/ui/worktree-project.interaction.test.tsx)
- [desktop/frontend-next/vite.config.ts](desktop/frontend-next/vite.config.ts)
- [docs/STUDIO_SHELL_BOUNDARIES.md](docs/STUDIO_SHELL_BOUNDARIES.md)
- [internal/contract/config/remote_config_test.go](internal/contract/config/remote_config_test.go)
- [internal/contract/surface/surface.go](internal/contract/surface/surface.go)
- [internal/contract/surface/surface_test.go](internal/contract/surface/surface_test.go)
- [internal/frontend/serve/device_share_test.go](internal/frontend/serve/device_share_test.go)
- [internal/frontend/serve/hub.go](internal/frontend/serve/hub.go)
- [internal/frontend/serve/hub_device.go](internal/frontend/serve/hub_device.go)
- [internal/frontend/serve/routes.go](internal/frontend/serve/routes.go)
- [internal/frontend/serve/runtime_device_root_test.go](internal/frontend/serve/runtime_device_root_test.go)
- [internal/session/control/port.go](internal/session/control/port.go)
- [release-notes/studio/unreleased/14658-installer-closes-running-studio.md](release-notes/studio/unreleased/14658-installer-closes-running-studio.md)
- [scripts/verify-linux-appimage.sh](scripts/verify-linux-appimage.sh)

</details>



The Reasonix Studio desktop application is an Electron-based cross-platform GUI that wraps the Go kernel process in a native desktop shell, providing a React-driven frontend-next renderer (`desktop/frontend-next/src/ui/App.tsx`) and a robust IPC bridge via `AgentPort` and `HubPort` interfaces defined in `desktop/frontend-next/src/port/port.ts`.

### Architecture Overview

The desktop application decouples window lifecycle management from the execution kernel. The main Electron shell launches and supervises the Go kernel host process, while the React renderer communicates with the kernel through server-sent events (SSE) and HTTP endpoints.

Diagram: Studio Architecture & Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ElectronDesktopApp"] --> B["GoKernelProcess"]
        B --> C["ReactFrontendRenderer"]
    end

    subgraph "CodeEntitySpace"
        D["ElectronShellMain (desktop/electron/src/main.js)"] --> E["KernelHostProcess"]
        C --> F["ReactApp (desktop/frontend-next/src/ui/App.tsx)"]
        F --> G["PaneView (desktop/frontend-next/src/ui/Pane.tsx)"]
        F --> H["SettingsPanel (desktop/frontend-next/src/ui/Settings.tsx)"]
        F --> I["AgentPortAndHubPort (desktop/frontend-next/src/port/port.ts)"]
    end
```
Sources: [desktop/electron/src/main.js:1-50](), [desktop/frontend-next/src/ui/App.tsx:70-135](), [desktop/frontend-next/src/port/port.ts:1-40]().

Diagram: State & Action Pipeline
```mermaid
graph LR
    subgraph "InteractionSpace"
        J["UserClick"] --> K["UIActionRegistry"]
    end

    subgraph "CodeEntitySpace"
        K --> L["ACTIONS (desktop/frontend-next/src/actions.ts)"]
        L --> M["PaneReducer (desktop/frontend-next/src/ui/Pane.tsx)"]
        M --> N["HubPortInterface (desktop/frontend-next/src/port/port.ts)"]
    end
```
Sources: [desktop/frontend-next/src/actions.ts:1-50](), [desktop/frontend-next/src/ui/Pane.tsx:100-110](), [desktop/frontend-next/src/port/port.ts:1-40]().

### Sub-Topics & Child Pages

The architecture and implementation of Reasonix Studio are organized into five primary child pages:

- **Electron Shell & Host Process** — Covers the `desktop/electron` boot sequence, kernel process spawning, `BrowserWindow` configuration, application menus, system tray, preload IPC surface (`desktop/electron/src/preload.js`), browser guards, and native helpers. For details, see [Electron Shell & Host Process](#8.1).
- **Frontend-Next Runtime & Ports** — Explores `desktop/frontend-next/src/main.tsx` bootstrapping, `App` orchestration, `AgentPort` and `HubPort` type definitions (`desktop/frontend-next/src/port/port.ts`), SSE transport implementation (`desktop/frontend-next/src/port/sse.ts`), i18n catalogs (`desktop/frontend-next/src/i18n/en.ts`), and the `studio.css` styling framework (`desktop/frontend-next/src/styles/studio.css`). For details, see [Frontend-Next Runtime & Ports](#8.2).
- **Studio Panels, Navigation & Settings** — Details the workspace chrome, session rails, panels (`PaneView`, `WorkbenchPanel`, `Settings`), and action registries (`desktop/frontend-next/src/actions.ts`). For details, see [Studio Panels, Navigation & Settings](#8.3).
- **Frontend Quality Tooling: perf, audits & tests** — Documents performance harnesses, audit sweeps, contrast checkers, internationalization drift guards, and `wireparity` repolint checks managed via `.github/workflows/studio.yml`. For details, see [Frontend Quality Tooling: perf, audits & tests](#8.4).
- **Desktop Build, Signing, Updater & Distribution** — Outlines `electron-builder` packaging, NSIS installers, Windows Authenticode signing, delta update distribution, and release automation. For details, see [Desktop Build, Signing, Updater & Distribution](#8.5).

Sources: [desktop/frontend-next/src/ui/App.tsx:1-120](), [desktop/frontend-next/src/port/port.ts:1-50](), [desktop/frontend-next/src/actions.ts:1-50](), [desktop/frontend-next/src/styles/studio.css:1-50](), [.github/workflows/studio.yml:1-50]().

---

# Page: Electron Shell & Host Process

# Electron Shell & Host Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/reasonix-studio-host/main.go](cmd/reasonix-studio-host/main.go)
- [cmd/reasonix-studio-host/main_test.go](cmd/reasonix-studio-host/main_test.go)
- [desktop/README.md](desktop/README.md)
- [desktop/cmd/sign/main.go](desktop/cmd/sign/main.go)
- [desktop/cmd/sign/main_test.go](desktop/cmd/sign/main_test.go)
- [desktop/electron/assets/entitlements.plist](desktop/electron/assets/entitlements.plist)
- [desktop/electron/assets/installer.nsh](desktop/electron/assets/installer.nsh)
- [desktop/electron/electron-builder.yml](desktop/electron/electron-builder.yml)
- [desktop/electron/package.json](desktop/electron/package.json)
- [desktop/electron/packaging/build-host.js](desktop/electron/packaging/build-host.js)
- [desktop/electron/packaging/pe.js](desktop/electron/packaging/pe.js)
- [desktop/electron/packaging/record-artifact-arch.js](desktop/electron/packaging/record-artifact-arch.js)
- [desktop/electron/pnpm-lock.yaml](desktop/electron/pnpm-lock.yaml)
- [desktop/electron/src/badge.js](desktop/electron/src/badge.js)
- [desktop/electron/src/browserguard.js](desktop/electron/src/browserguard.js)
- [desktop/electron/src/browserviews.js](desktop/electron/src/browserviews.js)
- [desktop/electron/src/cua.js](desktop/electron/src/cua.js)
- [desktop/electron/src/editmenu.js](desktop/electron/src/editmenu.js)
- [desktop/electron/src/layout.js](desktop/electron/src/layout.js)
- [desktop/electron/src/main.js](desktop/electron/src/main.js)
- [desktop/electron/src/menu.js](desktop/electron/src/menu.js)
- [desktop/electron/src/preload.js](desktop/electron/src/preload.js)
- [desktop/electron/src/reveal.js](desktop/electron/src/reveal.js)
- [desktop/electron/src/textcontextmenu.js](desktop/electron/src/textcontextmenu.js)
- [desktop/electron/src/uilang.js](desktop/electron/src/uilang.js)
- [desktop/electron/test/browser_fit_live.js](desktop/electron/test/browser_fit_live.js)
- [desktop/electron/test/browser_fit_pages.js](desktop/electron/test/browser_fit_pages.js)
- [desktop/electron/test/browser_live.js](desktop/electron/test/browser_live.js)
- [desktop/electron/test/computer_live.js](desktop/electron/test/computer_live.js)
- [desktop/electron/test/cua-service-fixture.js](desktop/electron/test/cua-service-fixture.js)
- [desktop/electron/test/livekit.js](desktop/electron/test/livekit.js)
- [desktop/electron/test/smoke.js](desktop/electron/test/smoke.js)
- [desktop/electron/test/unit.mjs](desktop/electron/test/unit.mjs)
- [desktop/frontend-next/src/i18n/en_window.ts](desktop/frontend-next/src/i18n/en_window.ts)
- [desktop/frontend-next/src/port/host.ts](desktop/frontend-next/src/port/host.ts)
- [desktop/frontend-next/src/port/host_reveal.test.ts](desktop/frontend-next/src/port/host_reveal.test.ts)
- [desktop/frontend-next/src/port/host_text_context_menu.test.ts](desktop/frontend-next/src/port/host_text_context_menu.test.ts)
- [desktop/frontend-next/src/ui/BrowserFailure.tsx](desktop/frontend-next/src/ui/BrowserFailure.tsx)
- [desktop/frontend-next/src/ui/BrowserPanel.tsx](desktop/frontend-next/src/ui/BrowserPanel.tsx)
- [desktop/frontend-next/src/ui/browser-panel.interaction.test.tsx](desktop/frontend-next/src/ui/browser-panel.interaction.test.tsx)
- [desktop/frontend-next/src/ui/remotedelete.interaction.test.tsx](desktop/frontend-next/src/ui/remotedelete.interaction.test.tsx)
- [desktop/frontend-next/src/ui/swap.ts](desktop/frontend-next/src/ui/swap.ts)
- [desktop/frontend-next/src/ui/unread-badge.test.tsx](desktop/frontend-next/src/ui/unread-badge.test.tsx)
- [docs/STUDIO_SHELL_BOUNDARIES.md](docs/STUDIO_SHELL_BOUNDARIES.md)
- [internal/contract/surface/surface.go](internal/contract/surface/surface.go)
- [internal/contract/surface/surface_test.go](internal/contract/surface/surface_test.go)
- [internal/frontend/serve/device_share_test.go](internal/frontend/serve/device_share_test.go)
- [internal/frontend/serve/hub.go](internal/frontend/serve/hub.go)
- [internal/frontend/serve/hub_device.go](internal/frontend/serve/hub_device.go)
- [internal/frontend/serve/runtime_device_root_test.go](internal/frontend/serve/runtime_device_root_test.go)
- [release-notes/studio/unreleased/14658-installer-closes-running-studio.md](release-notes/studio/unreleased/14658-installer-closes-running-studio.md)
- [scripts/verify-linux-appimage.sh](scripts/verify-linux-appimage.sh)

</details>



The Electron Shell & Host Process serves as the desktop container and process orchestrator for Reasonix Studio (`desktop/electron/src/main.js`) [desktop/electron/src/main.js:1-36](). It manages the application boot sequence, spawns and supervises the loopback Go kernel host process (`cmd/reasonix-studio-host`), coordinates window geometry and application menus, establishes a secure IPC preload surface, manages sandboxed `BrowserViews` for agent browsing tasks, and interfaces with native macOS accessibility automation helpers.

---

## Main Process Boot & Kernel Launch

The desktop application lifecycle is anchored in `desktop/electron/src/main.js`, which starts by appending necessary Chromium command-line switches such as `--disable-backgrounding-occluded-windows` to ensure agent-driven browser pages and renderers maintain full execution speed even when occluded or minimized [desktop/electron/src/main.js:37-53]().

*   **Kernel Spawning (`host.js`)**: The main process resolves the host binary path using layout helpers [desktop/electron/src/main.js:68-78]() and executes it with `--page` and `--crash-dir` parameters [cmd/reasonix-studio-host/main.go:131-144](). Spawning is managed via `start()` in `desktop/electron/src/host.js`, which listens for a structured JSON handshake containing the loopback origin and authentication token [desktop/electron/test/unit.mjs:18-36]().
*   **Handshake & Startup Fallback**: If the kernel takes longer than the configured timeout (`HANDSHAKE_TIMEOUT_MS`), a starting splash window (`showStarting()`) is displayed [desktop/electron/src/main.js:91-118](). If the user closes this window, the application quits.
*   **Retry & Exit Handling**: Kernels failing before handshake or exiting unexpectedly undergo automated retries (`shouldRetry`) [desktop/electron/src/main.js:139-148](). Post-handshake crashes record exit diagnostics via `hostexit.js` and trigger clean termination [desktop/electron/src/main.js:123-132]().

### Main Process & Kernel Boot Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Desktop Application Launch"] --> N2["Spawn Go Kernel Binary"]
        N2 --> N3["JSON Handshake Verification"]
        N3 --> N4["Open Studio BrowserWindow"]
    end

    subgraph "Code Entity Space: desktop/electron/src"
        M1["main.js: app.on('ready')"] --> H1["host.js: start()"]
        H1 --> H2["launchKernel() subprocess"]
        H2 --> H3["Handshake validation & token check"]
        H3 --> W1["windowstate.js: openWindow()"]
    end
```
Sources: [desktop/electron/src/main.js:37-158](), [desktop/electron/src/host.js:1-35](), [desktop/electron/test/unit.mjs:18-36](), [cmd/reasonix-studio-host/main.go:1-167]()

---

## BrowserWindow, Menus, & System Tray

The main application window (`BrowserWindow`) provides the primary viewport for Reasonix Studio.

*   **Window State Persistence**: Geometry, bounds, and fullscreen status are persisted using `windowstate.js` [desktop/electron/src/main.js:36]().
*   **Application & Context Menus**: Native menus (`menu.js` and `editmenu.js`) provide platform-standard edit and window roles [desktop/electron/src/main.js:17-18](). Menu labels and templates dynamically adapt to the active interface language (`uilang.js`) [desktop/electron/test/unit.mjs:85-127]().
*   **System Tray**: Background integration is maintained via `tray.js` [desktop/electron/src/main.js:14]().

Sources: [desktop/electron/src/main.js:13-36](), [desktop/electron/test/unit.mjs:74-127]()

---

## Preload IPC Surface & Security Boundary

The renderer communicates with the main process through a secure, context-isolated preload bridge (`desktop/electron/src/preload.js`) [desktop/electron/src/preload.js:1-74]().

*   **Security Configuration**: Web views enforce strict security policies: `nodeIntegration` is disabled, `contextIsolation` is enabled, and `sandbox` mode is active [desktop/electron/src/browserviews.js:75-84]().
*   **Credential Isolation**: The loopback authentication token cookie (`reasonix_token`) is stored securely by the HTTP kernel and is strictly quarantined from the renderer process, never crossing the preload IPC boundary [desktop/electron/test/smoke.js:89]().
*   **Exposed Verbs (`reasonixHost`)**: The preload script exposes a controlled API surface on `window.reasonixHost` covering window management, external link opening, file path resolution via `webUtils.getPathForFile()`, file pickers, and browser view controls [desktop/electron/src/preload.js:20-74]().

### Preload & IPC Security Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        L1["Renderer UI Action"] --> L2["Context-Isolated Preload Bridge"]
        L2 --> L3["Main Process IPC Router"]
    end

    subgraph "Code Entity Space: desktop/electron/src"
        P1["preload.js: contextBridge.exposeInMainWorld"] --> P2["ipcRenderer.invoke() verbs"]
        P2 --> M1["main.js: ipcMain handlers"]
        M1 --> B1["browserviews.js / windowstate.js"]
    end
```
Sources: [desktop/electron/src/preload.js:1-74](), [desktop/electron/test/smoke.js:76-105]()

---

## BrowserViews & Browser Guard

To support autonomous agent browsing tasks, `BrowserViews` (`desktop/electron/src/browserviews.js`) manages isolated Chromium `WebContentsView` instances [desktop/electron/src/browserviews.js:34-44]().

*   **Partition Isolation**: Each browser view operates on an independent partition (`persist:<partition>`), completely segregated from the application's main session credentials [desktop/electron/src/browserviews.js:75]().
*   **Browser Guard Rules (`browserguard.js`)**: The browser guard intercepts requests to prevent navigation or requests directed at the kernel's loopback origin, disables automatic permission prompts, and handles download events securely [desktop/electron/src/browserviews.js:72-95]().
*   **View Placement & Debugging**: Views are dynamically resized and overlaid onto designated UI rectangles (`showBrowserView`, `hideBrowserView`) [desktop/electron/src/browserviews.js:136-162](). DevTools debugger integration pipes protocol events back to the kernel for agent observation [desktop/electron/src/browserviews.js:101-108]().

Sources: [desktop/electron/src/browserviews.js:1-163](), [desktop/electron/src/browserguard.js:1-15]()

---

## Reveal, Preferences, & UI Language

The Electron shell provides auxiliary utility modules for platform integration and user state persistence:

*   **Preferences (`prefs.js`)**: Synchronizes user preferences between `localStorage` and disk storage during startup and page shutdown intervals [desktop/electron/src/preload.js:76-111]().
*   **Path Revealing (`reveal.js`)**: Exposes file manager integration to reveal workspace files, project roots, or application log directories [desktop/electron/src/main.js:23]().
*   **UI Language (`uilang.js`)**: Detects system preferred languages and honors explicit user overrides, ensuring localized UI rendering across windows and menus [desktop/electron/test/unit.mjs:25-40]().

Sources: [desktop/electron/src/main.js:23](), [desktop/electron/src/preload.js:76-111](), [desktop/electron/test/unit.mjs:25-40]()

---

## Computer-Helper Native Helpers

For advanced desktop automation and computer-use tasks, the application bundles native helpers and driver locks [desktop/electron/test/unit.mjs:10]().

*   **Driver Integration (`cua-driver.lock.json`)**: Pins the Computer Use Agent (CUA) driver contract and interface behaviors for reliable desktop interaction [desktop/electron/test/unit.mjs:10]().
*   **Embedded CUA Socket**: Manages private embedded sockets and interruption endpoints for secure agent-driven desktop control [cmd/reasonix-studio-host/main.go:141-146]().

Sources: [desktop/electron/test/unit.mjs:10](), [cmd/reasonix-studio-host/main.go:141-146]()

---

# Page: Frontend-Next Runtime & Ports

# Frontend-Next Runtime & Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/studio.yml](.github/workflows/studio.yml)
- [desktop/frontend-next/package.json](desktop/frontend-next/package.json)
- [desktop/frontend-next/perf/README.md](desktop/frontend-next/perf/README.md)
- [desktop/frontend-next/perf/harness.tsx](desktop/frontend-next/perf/harness.tsx)
- [desktop/frontend-next/perf/project-header.mjs](desktop/frontend-next/perf/project-header.mjs)
- [desktop/frontend-next/perf/rail-rows-align.mjs](desktop/frontend-next/perf/rail-rows-align.mjs)
- [desktop/frontend-next/perf/rail-rows-typography.mjs](desktop/frontend-next/perf/rail-rows-typography.mjs)
- [desktop/frontend-next/perf/rail-search-hold.mjs](desktop/frontend-next/perf/rail-search-hold.mjs)
- [desktop/frontend-next/perf/sidebar.mjs](desktop/frontend-next/perf/sidebar.mjs)
- [desktop/frontend-next/perf/surface-opacity.mjs](desktop/frontend-next/perf/surface-opacity.mjs)
- [desktop/frontend-next/perf/syntax-mount.tsx](desktop/frontend-next/perf/syntax-mount.tsx)
- [desktop/frontend-next/perf/syntax-tokens.mjs](desktop/frontend-next/perf/syntax-tokens.mjs)
- [desktop/frontend-next/pnpm-lock.yaml](desktop/frontend-next/pnpm-lock.yaml)
- [desktop/frontend-next/src/actions.ts](desktop/frontend-next/src/actions.ts)
- [desktop/frontend-next/src/i18n/en.ts](desktop/frontend-next/src/i18n/en.ts)
- [desktop/frontend-next/src/i18n/en_kernel.ts](desktop/frontend-next/src/i18n/en_kernel.ts)
- [desktop/frontend-next/src/i18n/en_settings.ts](desktop/frontend-next/src/i18n/en_settings.ts)
- [desktop/frontend-next/src/i18n/kernel.ts](desktop/frontend-next/src/i18n/kernel.ts)
- [desktop/frontend-next/src/main.tsx](desktop/frontend-next/src/main.tsx)
- [desktop/frontend-next/src/orphan.test.ts](desktop/frontend-next/src/orphan.test.ts)
- [desktop/frontend-next/src/port/boundary.ts](desktop/frontend-next/src/port/boundary.ts)
- [desktop/frontend-next/src/port/hub.ts](desktop/frontend-next/src/port/hub.ts)
- [desktop/frontend-next/src/port/mock.ts](desktop/frontend-next/src/port/mock.ts)
- [desktop/frontend-next/src/port/mock_boundary.ts](desktop/frontend-next/src/port/mock_boundary.ts)
- [desktop/frontend-next/src/port/mock_hub.ts](desktop/frontend-next/src/port/mock_hub.ts)
- [desktop/frontend-next/src/port/port.ts](desktop/frontend-next/src/port/port.ts)
- [desktop/frontend-next/src/port/sse.ts](desktop/frontend-next/src/port/sse.ts)
- [desktop/frontend-next/src/port/sse_boundary.ts](desktop/frontend-next/src/port/sse_boundary.ts)
- [desktop/frontend-next/src/state/prefs.ts](desktop/frontend-next/src/state/prefs.ts)
- [desktop/frontend-next/src/styles/LAYOUT.md](desktop/frontend-next/src/styles/LAYOUT.md)
- [desktop/frontend-next/src/styles/TOKENS.md](desktop/frontend-next/src/styles/TOKENS.md)
- [desktop/frontend-next/src/styles/app.css](desktop/frontend-next/src/styles/app.css)
- [desktop/frontend-next/src/styles/settings-type.css](desktop/frontend-next/src/styles/settings-type.css)
- [desktop/frontend-next/src/styles/settings-type.test.ts](desktop/frontend-next/src/styles/settings-type.test.ts)
- [desktop/frontend-next/src/styles/studio.css](desktop/frontend-next/src/styles/studio.css)
- [desktop/frontend-next/src/styles/tokens.css](desktop/frontend-next/src/styles/tokens.css)
- [desktop/frontend-next/src/styles/treerows.css](desktop/frontend-next/src/styles/treerows.css)
- [desktop/frontend-next/src/ui/App.tsx](desktop/frontend-next/src/ui/App.tsx)
- [desktop/frontend-next/src/ui/Appearance.tsx](desktop/frontend-next/src/ui/Appearance.tsx)
- [desktop/frontend-next/src/ui/Chrome.tsx](desktop/frontend-next/src/ui/Chrome.tsx)
- [desktop/frontend-next/src/ui/CodeEditor.tsx](desktop/frontend-next/src/ui/CodeEditor.tsx)
- [desktop/frontend-next/src/ui/Pane.tsx](desktop/frontend-next/src/ui/Pane.tsx)
- [desktop/frontend-next/src/ui/RemoteHosts.tsx](desktop/frontend-next/src/ui/RemoteHosts.tsx)
- [desktop/frontend-next/src/ui/RemoteProjectMenu.tsx](desktop/frontend-next/src/ui/RemoteProjectMenu.tsx)
- [desktop/frontend-next/src/ui/RowCount.tsx](desktop/frontend-next/src/ui/RowCount.tsx)
- [desktop/frontend-next/src/ui/Settings.tsx](desktop/frontend-next/src/ui/Settings.tsx)
- [desktop/frontend-next/src/ui/Sidebar.tsx](desktop/frontend-next/src/ui/Sidebar.tsx)
- [desktop/frontend-next/src/ui/Workspaces.tsx](desktop/frontend-next/src/ui/Workspaces.tsx)
- [desktop/frontend-next/src/ui/feedback-no-pane.interaction.test.tsx](desktop/frontend-next/src/ui/feedback-no-pane.interaction.test.tsx)
- [desktop/frontend-next/src/ui/machinebooks.test.ts](desktop/frontend-next/src/ui/machinebooks.test.ts)
- [desktop/frontend-next/src/ui/machinebooks.ts](desktop/frontend-next/src/ui/machinebooks.ts)
- [desktop/frontend-next/src/ui/nav-parity.interaction.test.tsx](desktop/frontend-next/src/ui/nav-parity.interaction.test.tsx)
- [desktop/frontend-next/src/ui/prefsnav.tsx](desktop/frontend-next/src/ui/prefsnav.tsx)
- [desktop/frontend-next/src/ui/queue.interaction.test.tsx](desktop/frontend-next/src/ui/queue.interaction.test.tsx)
- [desktop/frontend-next/src/ui/rail-hierarchy.interaction.test.tsx](desktop/frontend-next/src/ui/rail-hierarchy.interaction.test.tsx)
- [desktop/frontend-next/src/ui/railsearch.interaction.test.tsx](desktop/frontend-next/src/ui/railsearch.interaction.test.tsx)
- [desktop/frontend-next/src/ui/railsearch.query-mark.interaction.test.tsx](desktop/frontend-next/src/ui/railsearch.query-mark.interaction.test.tsx)
- [desktop/frontend-next/src/ui/railsearch.tsx](desktop/frontend-next/src/ui/railsearch.tsx)
- [desktop/frontend-next/src/ui/remote-group.interaction.test.tsx](desktop/frontend-next/src/ui/remote-group.interaction.test.tsx)
- [desktop/frontend-next/src/ui/remote-session-count.interaction.test.tsx](desktop/frontend-next/src/ui/remote-session-count.interaction.test.tsx)
- [desktop/frontend-next/src/ui/remotetitle.interaction.test.tsx](desktop/frontend-next/src/ui/remotetitle.interaction.test.tsx)
- [desktop/frontend-next/src/ui/session-paging.interaction.test.tsx](desktop/frontend-next/src/ui/session-paging.interaction.test.tsx)
- [desktop/frontend-next/src/ui/session-sync.interaction.test.tsx](desktop/frontend-next/src/ui/session-sync.interaction.test.tsx)
- [desktop/frontend-next/src/ui/sidebar-first-read.interaction.test.tsx](desktop/frontend-next/src/ui/sidebar-first-read.interaction.test.tsx)
- [desktop/frontend-next/src/ui/sidebar-machines.interaction.test.tsx](desktop/frontend-next/src/ui/sidebar-machines.interaction.test.tsx)
- [desktop/frontend-next/src/ui/skillrow.interaction.test.tsx](desktop/frontend-next/src/ui/skillrow.interaction.test.tsx)
- [desktop/frontend-next/src/ui/theme.test.ts](desktop/frontend-next/src/ui/theme.test.ts)
- [desktop/frontend-next/src/ui/theme.ts](desktop/frontend-next/src/ui/theme.ts)
- [desktop/frontend-next/src/ui/usePaneForSheets.ts](desktop/frontend-next/src/ui/usePaneForSheets.ts)
- [desktop/frontend-next/src/ui/worktree-project.interaction.test.tsx](desktop/frontend-next/src/ui/worktree-project.interaction.test.tsx)
- [desktop/frontend-next/tools/settings-type-sweep.mjs](desktop/frontend-next/tools/settings-type-sweep.mjs)
- [desktop/frontend-next/vite.config.ts](desktop/frontend-next/vite.config.ts)
- [docs/THEME_AUTHOR_GUIDE.md](docs/THEME_AUTHOR_GUIDE.md)
- [docs/THEME_PACK.md](docs/THEME_PACK.md)
- [docs/theme-pack.schema.json](docs/theme-pack.schema.json)
- [internal/contract/config/remote_config_test.go](internal/contract/config/remote_config_test.go)
- [internal/ext/theme/plugin_warnings_test.go](internal/ext/theme/plugin_warnings_test.go)
- [internal/ext/theme/surface_opacity_test.go](internal/ext/theme/surface_opacity_test.go)
- [internal/ext/theme/theme.go](internal/ext/theme/theme.go)
- [internal/ext/theme/tokens.go](internal/ext/theme/tokens.go)
- [internal/ext/theme/tokens_test.go](internal/ext/theme/tokens_test.go)
- [internal/frontend/serve/routes.go](internal/frontend/serve/routes.go)
- [internal/session/control/inbox_steer_paused_test.go](internal/session/control/inbox_steer_paused_test.go)
- [internal/session/control/port.go](internal/session/control/port.go)
- [internal/state/sessioninbox/held_duplicate.go](internal/state/sessioninbox/held_duplicate.go)
- [internal/state/sessioninbox/held_duplicate_test.go](internal/state/sessioninbox/held_duplicate_test.go)
- [release-notes/studio/unreleased/14679-primary-action-ink.md](release-notes/studio/unreleased/14679-primary-action-ink.md)

</details>



The frontend-next runtime (`desktop/frontend-next/`) provides the React and TypeScript application layer for Reasonix Studio. It orchestrates workspace windows, individual session panes, active agent execution loops, and transport ports (`AgentPort` and `HubPort`) communicating with the underlying Go kernel over Server-Sent Events (SSE) and HTTP APIs (`[desktop/frontend-next/src/ui/App.tsx:105-135]()`, `[desktop/frontend-next/src/port/port.ts:1-35]()`).

---

## 1. Main Boot & App Orchestration

The application initializes through `main.tsx`, which mounts the root `App` component (`[desktop/frontend-next/src/ui/App.tsx:105-137]()`). `App` manages the top-level window chrome, workspace tree navigation, active pane selection, and global dialog states such as settings overlays and onboarding wizards (`[desktop/frontend-next/src/ui/App.tsx:105-137]()`). 

Beneath the window container, individual conversations execute within isolated `Pane` components (`[desktop/frontend-next/src/ui/Pane.tsx:99-128]()`). Each pane maintains its own reducer state, trajectory stream, and connection handlers independently, allowing multiple sessions to operate concurrently inside a single desktop window (`[desktop/frontend-next/src/ui/Pane.tsx:99-128]()`). Window dragging regions, platform-specific controls, and boot animations are managed by the styling runtime (`[desktop/frontend-next/src/styles/app.css:1-11,100-146]()`).

Title: "Boot and Orchestration Code Mapping"
```mermaid
graph TD
    NL_Boot[""Application Boot Entry""] --> CE_Main[""main.tsx""]
    NL_Shell[""Window Shell & App Component""] --> CE_App[""App.tsx""]
    NL_Session[""Isolated Conversation Pane""] --> CE_Pane[""PaneView()""]

    subgraph "Code Entity Space"
        CE_Main
        CE_App
        CE_Pane
    end
```

Sources: `[desktop/frontend-next/src/ui/App.tsx:105-137]()`, `[desktop/frontend-next/src/ui/Pane.tsx:99-128]()`, `[desktop/frontend-next/src/styles/app.css:1-11]`, `[desktop/frontend-next/src/styles/app.css:100-146]()`

---

## 2. AgentPort & HubPort Interfaces

The frontend decouples UI components from concrete transport implementations through TypeScript interface contracts defined in `port.ts` (`[desktop/frontend-next/src/port/port.ts:1-35]()`). 

*   `AgentPort`: Defines operations for session history, turn submission, workspace file mutations, memory catalogs, MCP tool management, and permission overrides (`[desktop/frontend-next/src/port/port.ts:1-35]()`).
*   `HubPort`: Manages multi-workspace trees, global settings, account states, and remote host discovery (`[desktop/frontend-next/src/port/hub.ts:1-20]()`).

These interfaces are implemented by concrete transport drivers such as `SsePort`, mock ports for testing (`[desktop/frontend-next/src/port/mock.ts:1-20]()`), and cloud/remote connectors (`[desktop/frontend-next/src/port/cloud_remote.ts:1-20]()`).

Title: "Port Interfaces and Transport Code Mapping"
```mermaid
graph TD
    NL_AgentClient[""Agent Protocol Client""] --> CE_AgentPort[""AgentPort""]
    NL_HubAPI[""Workspace Hub API""] --> CE_HubPort[""HubPort""]
    NL_Transport[""SSE Stream Transport""] --> CE_SsePort[""SsePort""]

    subgraph "Port Entity Space"
        CE_AgentPort
        CE_HubPort
        CE_SsePort
    end
```

Sources: `[desktop/frontend-next/src/port/port.ts:1-35]()`, `[desktop/frontend-next/src/port/hub.ts:1-20]()`, `[desktop/frontend-next/src/port/mock.ts:1-20]()`

---

## 3. Preferences State & Persistence

Application preferences, UI layout configurations, pinned sessions, and active pane history are managed via persistent state helpers (`[desktop/frontend-next/src/state/prefs.ts:1-30]()`). State modifications synchronize with local storage or backend configuration stores depending on the deployment scope (desktop app vs. browser serve hub), ensuring user customizations remain durable across application restarts (`[desktop/frontend-next/src/ui/App.tsx:105-130]()`).

Sources: `[desktop/frontend-next/src/state/prefs.ts:1-30]()`, `[desktop/frontend-next/src/ui/App.tsx:105-130]()`

---

## 4. Internationalization Catalogs

Localization is enforced through type-safe string dictionaries keyed by Chinese source strings (`[desktop/frontend-next/src/i18n/en.ts:1-29]()`, `[desktop/frontend-next/src/i18n/kernel.ts:1-25]()`). Missing keys fall back gracefully or trigger test guards (`[desktop/frontend-next/src/i18n/en_kernel.ts:1-5]()`). The i18n system covers settings screens, kernel error codes, confirmation dialogs, and terminal UI notifications (`[desktop/frontend-next/src/i18n/en_settings.ts:1-4]()`).

Sources: `[desktop/frontend-next/src/i18n/en.ts:1-29]()`, `[desktop/frontend-next/src/i18n/kernel.ts:1-25]()`, `[desktop/frontend-next/src/i18n/en_kernel.ts:1-5]()`, `[desktop/frontend-next/src/i18n/en_settings.ts:1-4]()`

---

## 5. Design Tokens & Studio.css Styling System

The visual design system is structured around CSS custom properties defined in `studio.css` (`[desktop/frontend-next/src/styles/studio.css:38-79]()`) and augmented by base resets in `app.css` (`[desktop/frontend-next/src/styles/app.css:1-15]()`). 

The styling architecture includes:
*   Custom font-face declarations for *Inter Studio*, *Studio Mono*, and *Reasonix Display* (`[desktop/frontend-next/src/styles/studio.css:3-37]()`).
*   Dynamic theme tokens supporting light and dark modes via `@media (prefers-color-scheme: dark)` and explicit `[data-theme="dark"]` selectors (`[desktop/frontend-next/src/styles/studio.css:63-95]()`).
*   Elevation shadows, border radii (`--r-xs`, `--r-sm`, `--r-md`, `--r-lg`), and transition timing curves (`--ease`, `--ease-out`) (`[desktop/frontend-next/src/styles/studio.css:51-61]()`).

Sources: `[desktop/frontend-next/src/styles/studio.css:3-95]`, `[desktop/frontend-next/src/styles/app.css:1-15]()`

---

## 6. Child Pages Overview

For deeper technical implementation details on specific subsystems, refer to the following child pages:

- **[Session State & Transcript Rendering](#8.2.1)** — Covers the `state/session.ts` reducer, `SessionEvent` kinds, `WireEvent` payloads, transcript card components (`Say`, `Tool`, `Compaction`, `Guardian`, `User`, `Diff`), folding maps, and trajectory/cost views.
- **[Composer, Queue & Prompt Surfaces](#8.2.2)** — Covers message composition and drafts, auto-completion popups, slash arguments, message queueing, steering, decision surfaces (`AskCard`, `ApprovalCard`), rewind controls, and markdown rendering pipelines.

---

# Page: Session State & Transcript Rendering

# Session State & Transcript Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/en_trajectory.ts](desktop/frontend-next/src/i18n/en_trajectory.ts)
- [desktop/frontend-next/src/port/session.ts](desktop/frontend-next/src/port/session.ts)
- [desktop/frontend-next/src/port/wire.ts](desktop/frontend-next/src/port/wire.ts)
- [desktop/frontend-next/src/state/idle_prompt.test.ts](desktop/frontend-next/src/state/idle_prompt.test.ts)
- [desktop/frontend-next/src/state/prompts.ts](desktop/frontend-next/src/state/prompts.ts)
- [desktop/frontend-next/src/state/queued.ts](desktop/frontend-next/src/state/queued.ts)
- [desktop/frontend-next/src/state/session.test.ts](desktop/frontend-next/src/state/session.test.ts)
- [desktop/frontend-next/src/state/session.ts](desktop/frontend-next/src/state/session.ts)
- [desktop/frontend-next/src/state/session_types.ts](desktop/frontend-next/src/state/session_types.ts)
- [desktop/frontend-next/src/styles/decorative-tokens.test.ts](desktop/frontend-next/src/styles/decorative-tokens.test.ts)
- [desktop/frontend-next/src/styles/runanalysis.test.ts](desktop/frontend-next/src/styles/runanalysis.test.ts)
- [desktop/frontend-next/src/ui/Markdown.plugins.test.tsx](desktop/frontend-next/src/ui/Markdown.plugins.test.tsx)
- [desktop/frontend-next/src/ui/Markdown.tsx](desktop/frontend-next/src/ui/Markdown.tsx)
- [desktop/frontend-next/src/ui/RunAnalysis.test.tsx](desktop/frontend-next/src/ui/RunAnalysis.test.tsx)
- [desktop/frontend-next/src/ui/RunAnalysis.tsx](desktop/frontend-next/src/ui/RunAnalysis.tsx)
- [desktop/frontend-next/src/ui/StudioIcon.reveal.test.tsx](desktop/frontend-next/src/ui/StudioIcon.reveal.test.tsx)
- [desktop/frontend-next/src/ui/StudioIcon.tsx](desktop/frontend-next/src/ui/StudioIcon.tsx)
- [desktop/frontend-next/src/ui/Transcript.tsx](desktop/frontend-next/src/ui/Transcript.tsx)
- [desktop/frontend-next/src/ui/ViewSwitch.tsx](desktop/frontend-next/src/ui/ViewSwitch.tsx)
- [desktop/frontend-next/src/ui/autolink.ts](desktop/frontend-next/src/ui/autolink.ts)
- [desktop/frontend-next/src/ui/cards/DiffView.test.ts](desktop/frontend-next/src/ui/cards/DiffView.test.ts)
- [desktop/frontend-next/src/ui/cards/DiffView.tsx](desktop/frontend-next/src/ui/cards/DiffView.tsx)
- [desktop/frontend-next/src/ui/cards/SayCard.tsx](desktop/frontend-next/src/ui/cards/SayCard.tsx)
- [desktop/frontend-next/src/ui/cards/ToolCard.tsx](desktop/frontend-next/src/ui/cards/ToolCard.tsx)
- [desktop/frontend-next/src/ui/cards/ToolCards.state.test.tsx](desktop/frontend-next/src/ui/cards/ToolCards.state.test.tsx)
- [desktop/frontend-next/src/ui/cards/ToolOutput.tsx](desktop/frontend-next/src/ui/cards/ToolOutput.tsx)
- [desktop/frontend-next/src/ui/cards/term-nodes.interaction.test.tsx](desktop/frontend-next/src/ui/cards/term-nodes.interaction.test.tsx)
- [desktop/frontend-next/src/ui/conversation-images.test.tsx](desktop/frontend-next/src/ui/conversation-images.test.tsx)
- [desktop/frontend-next/src/ui/filelinks.ts](desktop/frontend-next/src/ui/filelinks.ts)
- [desktop/frontend-next/src/ui/image-preview.interaction.test.tsx](desktop/frontend-next/src/ui/image-preview.interaction.test.tsx)
- [desktop/frontend-next/src/ui/paired-running.interaction.test.tsx](desktop/frontend-next/src/ui/paired-running.interaction.test.tsx)
- [desktop/frontend-next/src/ui/sidebaropen.test.ts](desktop/frontend-next/src/ui/sidebaropen.test.ts)
- [desktop/frontend-next/src/ui/sidebaropen.ts](desktop/frontend-next/src/ui/sidebaropen.ts)
- [desktop/frontend-next/src/ui/useConversationFiles.tsx](desktop/frontend-next/src/ui/useConversationFiles.tsx)
- [desktop/frontend-next/src/ui/view-switch.interaction.test.tsx](desktop/frontend-next/src/ui/view-switch.interaction.test.tsx)
- [desktop/frontend-next/src/ui/workbench-file-request-once.interaction.test.tsx](desktop/frontend-next/src/ui/workbench-file-request-once.interaction.test.tsx)
- [internal/assembly/boot/effect_markdown_only_turn_test.go](internal/assembly/boot/effect_markdown_only_turn_test.go)
- [internal/assembly/boot/effect_supporting_verification_test.go](internal/assembly/boot/effect_supporting_verification_test.go)
- [internal/assembly/boot/effect_unversioned_prose_test.go](internal/assembly/boot/effect_unversioned_prose_test.go)
- [internal/contract/event/event.go](internal/contract/event/event.go)
- [internal/contract/eventwire/wire.go](internal/contract/eventwire/wire.go)
- [internal/frontend/cli/run_flag_surface_test.go](internal/frontend/cli/run_flag_surface_test.go)
- [internal/runtime/agent/agent.go](internal/runtime/agent/agent.go)
- [internal/runtime/agent/agent_config.go](internal/runtime/agent/agent_config.go)
- [internal/runtime/agent/agent_options.go](internal/runtime/agent/agent_options.go)
- [internal/runtime/agent/final_readiness.go](internal/runtime/agent/final_readiness.go)
- [internal/runtime/agent/final_readiness_test.go](internal/runtime/agent/final_readiness_test.go)
- [internal/runtime/agent/run_loop.go](internal/runtime/agent/run_loop.go)
- [internal/runtime/agent/supporting_verification_test.go](internal/runtime/agent/supporting_verification_test.go)
- [internal/runtime/agent/taskstate.go](internal/runtime/agent/taskstate.go)
- [internal/runtime/agent/taskstate_test.go](internal/runtime/agent/taskstate_test.go)
- [internal/runtime/agent/workspace_scan.go](internal/runtime/agent/workspace_scan.go)
- [internal/runtime/agent/workspace_scan_test.go](internal/runtime/agent/workspace_scan_test.go)
- [internal/safety/evidence/obligation.go](internal/safety/evidence/obligation.go)
- [internal/safety/evidence/prose_scope.go](internal/safety/evidence/prose_scope.go)
- [internal/safety/evidence/prose_scope_test.go](internal/safety/evidence/prose_scope_test.go)
- [internal/safety/evidence/supporting_verification_test.go](internal/safety/evidence/supporting_verification_test.go)
- [tools/repolint/wireparity.go](tools/repolint/wireparity.go)

</details>



### Purpose and Scope

This page details the implementation of the session state management and transcript rendering subsystem within the Reasonix Studio frontend (`desktop/frontend-next/src/state/session.ts` [desktop/frontend-next/src/state/session.ts:1-166](), `desktop/frontend-next/src/ui/Transcript.tsx` [desktop/frontend-next/src/ui/Transcript.tsx:1-126]()). This subsystem handles high-frequency streaming events, state reduction, turn sealing, item categorization (`user`, `say`, `tool`, `compaction`, `guardian`, etc.), card components, folding preferences, and viewport scroll stability.

Sources: `desktop/frontend-next/src/state/session.ts` [desktop/frontend-next/src/state/session.ts:1-166](), `desktop/frontend-next/src/ui/Transcript.tsx` [desktop/frontend-next/src/ui/Transcript.tsx:1-126]()

---

## 1. Session State Reducer & Event Kinds

The state machine governing a session is defined in `desktop/frontend-next/src/state/session.ts` [desktop/frontend-next/src/state/session.ts:37-62]() via `initialState` and mutated through the `reduce` function [desktop/frontend-next/src/state/session.ts:162-166](). Streaming chunks (such as text or reasoning) update the active card directly without incrementing the global revision counter, whereas structural events bump `revision` to trigger React reconciliation [desktop/frontend-next/src/state/session.ts:162-166]().

When a turn concludes, `sealTurn` processes pending items, cleans up streaming placeholders that never received arguments (`stillborn`), and appends failure notices or summaries [desktop/frontend-next/src/state/session.ts:84-114](). Certain event kinds designated in `holdsWait` maintain transient connection states without clearing the active wait indicator [desktop/frontend-next/src/state/session.ts:141-156]().

```mermaid
graph TD
    "IncomingEvent" ["Incoming WireEvent (wire.ts)"] -->|Dispatched to Reducer| "Reducer" ["reduce(s: SessionState, ev: SessionEvent) (session.ts)"]
    "Reducer" -->|Checks holdsWait| "StallFilter" ["foldStall & Stall Check"]
    "Reducer" -->|Stream Chunk: text/reasoning| "LiveUpdate" ["Direct Card Update (Revision Unchanged)"]
    "Reducer" -->|Structural Event| "RevisionBump" ["Increment Revision & Reconcile"]
    "Reducer" -->|turn_done| "SealTurn" ["sealTurn() & Stillborn Cleaning (session.ts)"]
```
*Figure 1: Event Flow and Reducer State Transition from wire events to state updates.*

Sources: `desktop/frontend-next/src/state/session.ts` [desktop/frontend-next/src/state/session.ts:37-166](), `desktop/frontend-next/src/port/wire.ts` [desktop/frontend-next/src/port/wire.ts:1-43]()

---

## 2. Wire Event Types & WireEvent DTOs

Data transport between the kernel and the frontend relies on strictly typed Wire Events defined in `desktop/frontend-next/src/port/wire.ts` [desktop/frontend-next/src/port/wire.ts:4-43](). The `Kind` union covers lifecycle markers (`turn_started`, `turn_done`), content payloads (`text`, `reasoning`, `message`), tool executions (`tool_dispatch`, `tool_result`, `tool_progress`), metrics (`usage`), and maintenance operations (`compaction_started`, `compaction_done`).

Structured objects such as `Tool` [desktop/frontend-next/src/port/wire.ts:103-144](), `Usage` [desktop/frontend-next/src/port/wire.ts:188-196](), and `CostQuote` [desktop/frontend-next/src/port/wire.ts:176-186]() mirror the backend DTOs from `internal/contract/eventwire`. Transcript items (`Item`) are modeled as a discriminated union in `desktop/frontend-next/src/state/session_types.ts` [desktop/frontend-next/src/state/session_types.ts:7-52](), encompassing `user`, `say`, `tool`, `reads`, `guardian`, `approval`, `ask`, `compaction`, `remember`, `receipt`, `worked`, `extension`, and `notice`.

Sources: `desktop/frontend-next/src/port/wire.ts` [desktop/frontend-next/src/port/wire.ts:4-196](), `desktop/frontend-next/src/state/session_types.ts` [desktop/frontend-next/src/state/session_types.ts:7-52]()

---

## 3. Transcript Component & Viewport Management

The main container for rendering conversation items is the `Transcript` component (`desktop/frontend-next/src/ui/Transcript.tsx` [desktop/frontend-next/src/ui/Transcript.tsx:88-126]()). It manages stick-to-bottom pinning logic (`pinned`), selection retention (`held`), and layout geometry updates.

Scroll tracking distinguishes between programmatic adjustments and user gestures to prevent active streaming frames from yanking the viewport away when a user scrolls up to inspect history [desktop/frontend-next/src/ui/Transcript.tsx:95-120]().

```mermaid
graph TD
    "TranscriptProps" ["Transcript Props (items, revision, waiting)"] -->|Renders Rows| "TranscriptComponent" ["Transcript (Transcript.tsx)"]
    "TranscriptComponent" -->|Tracks Scroll Offset| "PinManager" ["Pinned State & Gesture Refs"]
    "PinManager" -->|At Bottom| "ScrollFollow" ["Auto-Scroll to Bottom"]
    "PinManager" -->|Scrolled Up| "UserReading" ["Preserve Scroll Position"]
    "TranscriptComponent" -->|Dispatches Actions| "CardHandlers" ["Approval / Rewind / Resend Handlers"]
```
*Figure 2: Transcript Component and Scroll Anchoring Architecture.*

Sources: `desktop/frontend-next/src/ui/Transcript.tsx` [desktop/frontend-next/src/ui/Transcript.tsx:1-126]()

---

## 4. Transcript Card Components

Transcript items are rendered via specialized card components located under `desktop/frontend-next/src/ui/cards/`:

* **`SayCard`**: Renders assistant responses and thought processes (`desktop/frontend-next/src/ui/cards/SayCard.tsx` [desktop/frontend-next/src/ui/cards/SayCard.tsx:93-148]()). It incorporates `LiveThought` for active thinking timers [desktop/frontend-next/src/ui/cards/SayCard.tsx:31-43]() and `LazyMarkdown` for formatted text output [desktop/frontend-next/src/ui/cards/SayCard.tsx:130-136]().
* **`ToolCard`**: Renders tool invocations and results (`desktop/frontend-next/src/ui/cards/ToolCard.tsx` [desktop/frontend-next/src/ui/cards/ToolCard.tsx:59-138]()). It manages settling transitions (`useSettling`) [desktop/frontend-next/src/ui/cards/ToolCard.tsx:39-57](), error states, and output parsing. Specialized parsers in `desktop/frontend-next/src/ui/cards/ToolOutput.tsx` [desktop/frontend-next/src/ui/cards/ToolOutput.tsx:1-85]() handle grep search hits (`parseHits`), directory listings (`parseListing`), and terminal output.
* **`CompactionCard`**: Displays context compaction progress, trigger categories (economic, capacity, manual), coverage metrics, and summary briefs (`desktop/frontend-next/src/ui/cards/CompactionCard.tsx` [desktop/frontend-next/src/ui/cards/CompactionCard.tsx:69-148]()).
* **`UserCard`**: Represents user prompts with support for inline editing, draft resubmission (`onResend`), image attachments (`SavedImage`), and rewind controls (`desktop/frontend-next/src/ui/cards/UserCard.tsx` [desktop/frontend-next/src/ui/cards/UserCard.tsx:21-148]()).

Sources: `desktop/frontend-next/src/ui/cards/SayCard.tsx` [desktop/frontend-next/src/ui/cards/SayCard.tsx:1-148](), `desktop/frontend-next/src/ui/cards/ToolCard.tsx` [desktop/frontend-next/src/ui/cards/ToolCard.tsx:1-138](), `desktop/frontend-next/src/ui/cards/CompactionCard.tsx` [desktop/frontend-next/src/ui/cards/CompactionCard.tsx:1-162](), `desktop/frontend-next/src/ui/cards/UserCard.tsx` [desktop/frontend-next/src/ui/cards/UserCard.tsx:1-148](), `desktop/frontend-next/src/ui/cards/ToolOutput.tsx` [desktop/frontend-next/src/ui/cards/ToolOutput.tsx:1-85]()

---

## 5. Folding, Trajectory & Cost Views

To keep long sessions readable, the UI employs folding hooks (`useStartsOpen`) to collapse verbose thinking blocks, successful read runs, and intermediate tool outputs by default. 

Cost tracking and usage metrics are aggregated into the `Metrics` interface (`desktop/frontend-next/src/state/session_types.ts` [desktop/frontend-next/src/state/session_types.ts:65-103]()). This interface tracks cache hit/miss tokens (`hit`, `miss`), prefix hash changes (`prefixHash`, `prefixChanged`), body changes, estimated pricing confidence (`estimated`), and cost coverage statuses (`coverage`).

Sources: `desktop/frontend-next/src/state/session_types.ts` [desktop/frontend-next/src/state/session_types.ts:65-103](), `desktop/frontend-next/src/ui/cards/ToolCard.tsx` [desktop/frontend-next/src/ui/cards/ToolCard.tsx:1-138]()

---

# Page: Composer, Queue & Prompt Surfaces

# Composer, Queue & Prompt Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/perf/queue-layout.mjs](desktop/frontend-next/perf/queue-layout.mjs)
- [desktop/frontend-next/perf/queue.mjs](desktop/frontend-next/perf/queue.mjs)
- [desktop/frontend-next/perf/reask.mjs](desktop/frontend-next/perf/reask.mjs)
- [desktop/frontend-next/perf/web-access.mjs](desktop/frontend-next/perf/web-access.mjs)
- [desktop/frontend-next/src/actions.test.ts](desktop/frontend-next/src/actions.test.ts)
- [desktop/frontend-next/src/i18n/compaction_why.ts](desktop/frontend-next/src/i18n/compaction_why.ts)
- [desktop/frontend-next/src/i18n/en_composer.ts](desktop/frontend-next/src/i18n/en_composer.ts)
- [desktop/frontend-next/src/port/fixture.ts](desktop/frontend-next/src/port/fixture.ts)
- [desktop/frontend-next/src/styles/compaction-live.css](desktop/frontend-next/src/styles/compaction-live.css)
- [desktop/frontend-next/src/styles/mono.test.ts](desktop/frontend-next/src/styles/mono.test.ts)
- [desktop/frontend-next/src/styles/worktree-setup.css](desktop/frontend-next/src/styles/worktree-setup.css)
- [desktop/frontend-next/src/styles/worktree.css](desktop/frontend-next/src/styles/worktree.css)
- [desktop/frontend-next/src/ui/Completion.highlight.interaction.test.tsx](desktop/frontend-next/src/ui/Completion.highlight.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Completion.tsx](desktop/frontend-next/src/ui/Completion.tsx)
- [desktop/frontend-next/src/ui/Composer.interaction.test.tsx](desktop/frontend-next/src/ui/Composer.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Composer.tsx](desktop/frontend-next/src/ui/Composer.tsx)
- [desktop/frontend-next/src/ui/Composer.worktree.interaction.test.tsx](desktop/frontend-next/src/ui/Composer.worktree.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Menu.tsx](desktop/frontend-next/src/ui/Menu.tsx)
- [desktop/frontend-next/src/ui/Nav.icons.interaction.test.tsx](desktop/frontend-next/src/ui/Nav.icons.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Nav.tsx](desktop/frontend-next/src/ui/Nav.tsx)
- [desktop/frontend-next/src/ui/Providers.test.tsx](desktop/frontend-next/src/ui/Providers.test.tsx)
- [desktop/frontend-next/src/ui/Queue.tsx](desktop/frontend-next/src/ui/Queue.tsx)
- [desktop/frontend-next/src/ui/ServiceMark.tsx](desktop/frontend-next/src/ui/ServiceMark.tsx)
- [desktop/frontend-next/src/ui/SettingsNav.tsx](desktop/frontend-next/src/ui/SettingsNav.tsx)
- [desktop/frontend-next/src/ui/SettingsPageStyle.tsx](desktop/frontend-next/src/ui/SettingsPageStyle.tsx)
- [desktop/frontend-next/src/ui/SlottedView.tsx](desktop/frontend-next/src/ui/SlottedView.tsx)
- [desktop/frontend-next/src/ui/WorktreeChip.tsx](desktop/frontend-next/src/ui/WorktreeChip.tsx)
- [desktop/frontend-next/src/ui/WorktreeSetupPage.tsx](desktop/frontend-next/src/ui/WorktreeSetupPage.tsx)
- [desktop/frontend-next/src/ui/cards/ApprovalCard.test.tsx](desktop/frontend-next/src/ui/cards/ApprovalCard.test.tsx)
- [desktop/frontend-next/src/ui/cards/ApprovalCard.tsx](desktop/frontend-next/src/ui/cards/ApprovalCard.tsx)
- [desktop/frontend-next/src/ui/cards/AskCard.tsx](desktop/frontend-next/src/ui/cards/AskCard.tsx)
- [desktop/frontend-next/src/ui/cards/CompactionCard.test.tsx](desktop/frontend-next/src/ui/cards/CompactionCard.test.tsx)
- [desktop/frontend-next/src/ui/cards/CompactionCard.tsx](desktop/frontend-next/src/ui/cards/CompactionCard.tsx)
- [desktop/frontend-next/src/ui/cards/PromptCards.interaction.test.tsx](desktop/frontend-next/src/ui/cards/PromptCards.interaction.test.tsx)
- [desktop/frontend-next/src/ui/cards/RewindControl.interaction.test.tsx](desktop/frontend-next/src/ui/cards/RewindControl.interaction.test.tsx)
- [desktop/frontend-next/src/ui/cards/RewindControl.tsx](desktop/frontend-next/src/ui/cards/RewindControl.tsx)
- [desktop/frontend-next/src/ui/cards/UserCard.tsx](desktop/frontend-next/src/ui/cards/UserCard.tsx)
- [desktop/frontend-next/src/ui/fitHeight.ts](desktop/frontend-next/src/ui/fitHeight.ts)
- [desktop/frontend-next/src/ui/modelmenu.test.ts](desktop/frontend-next/src/ui/modelmenu.test.ts)
- [desktop/frontend-next/src/ui/modelmenu.ts](desktop/frontend-next/src/ui/modelmenu.ts)
- [desktop/frontend-next/src/ui/navrail.interaction.test.tsx](desktop/frontend-next/src/ui/navrail.interaction.test.tsx)
- [desktop/frontend-next/src/ui/pane-view.interaction.test.tsx](desktop/frontend-next/src/ui/pane-view.interaction.test.tsx)
- [desktop/frontend-next/src/ui/primitives.test.ts](desktop/frontend-next/src/ui/primitives.test.ts)
- [desktop/frontend-next/src/ui/queue.test.tsx](desktop/frontend-next/src/ui/queue.test.tsx)
- [desktop/frontend-next/src/ui/settingPages.test.ts](desktop/frontend-next/src/ui/settingPages.test.ts)
- [desktop/frontend-next/src/ui/settingPages.ts](desktop/frontend-next/src/ui/settingPages.ts)
- [desktop/frontend-next/src/ui/settings-pages.interaction.test.tsx](desktop/frontend-next/src/ui/settings-pages.interaction.test.tsx)
- [desktop/frontend-next/src/ui/userrow.interaction.test.tsx](desktop/frontend-next/src/ui/userrow.interaction.test.tsx)
- [desktop/frontend-next/src/ui/window-title.interaction.test.tsx](desktop/frontend-next/src/ui/window-title.interaction.test.tsx)
- [desktop/frontend-next/src/ui/workspaceDirectory.ts](desktop/frontend-next/src/ui/workspaceDirectory.ts)
- [desktop/frontend-next/src/ui/worktree-composer.interaction.test.tsx](desktop/frontend-next/src/ui/worktree-composer.interaction.test.tsx)
- [desktop/frontend-next/tools/ui-census/certified.mjs](desktop/frontend-next/tools/ui-census/certified.mjs)
- [desktop/frontend-next/tools/ui-census/sites.mjs](desktop/frontend-next/tools/ui-census/sites.mjs)
- [docs/MODEL_DISPLAY_ALIASES.md](docs/MODEL_DISPLAY_ALIASES.md)
- [docs/SESSION_WORKTREES.md](docs/SESSION_WORKTREES.md)
- [docs/workspace-preparation.md](docs/workspace-preparation.md)
- [internal/assembly/boot/model_alias_test.go](internal/assembly/boot/model_alias_test.go)
- [internal/contract/eventwire/approval.go](internal/contract/eventwire/approval.go)
- [internal/contract/tool/approval_scope.go](internal/contract/tool/approval_scope.go)
- [internal/frontend/acp/origin_approval_test.go](internal/frontend/acp/origin_approval_test.go)
- [internal/frontend/serve/provider_model_alias_failure_test.go](internal/frontend/serve/provider_model_alias_failure_test.go)
- [internal/frontend/serve/provider_model_alias_remote_test.go](internal/frontend/serve/provider_model_alias_remote_test.go)
- [internal/frontend/serve/rewind_count_test.go](internal/frontend/serve/rewind_count_test.go)
- [internal/frontend/tui/origin_approval_test.go](internal/frontend/tui/origin_approval_test.go)
- [internal/runtime/agent/checkpoint_mutation.go](internal/runtime/agent/checkpoint_mutation.go)
- [internal/runtime/agent/checkpoint_mutation_test.go](internal/runtime/agent/checkpoint_mutation_test.go)
- [internal/runtime/agent/compact_failure_code_test.go](internal/runtime/agent/compact_failure_code_test.go)
- [internal/runtime/agent/compaction_failure.go](internal/runtime/agent/compaction_failure.go)
- [internal/runtime/agent/origin_flow_test.go](internal/runtime/agent/origin_flow_test.go)
- [internal/runtime/agent/origin_ledger.go](internal/runtime/agent/origin_ledger.go)
- [internal/runtime/agent/origin_ledger_test.go](internal/runtime/agent/origin_ledger_test.go)
- [internal/runtime/agent/origin_match.go](internal/runtime/agent/origin_match.go)
- [internal/session/control/checkpoint_invalidation_test.go](internal/session/control/checkpoint_invalidation_test.go)
- [internal/session/control/turn_checkpoint_event_test.go](internal/session/control/turn_checkpoint_event_test.go)
- [internal/state/checkpoint/checkpoint.go](internal/state/checkpoint/checkpoint.go)
- [internal/state/checkpoint/checkpoint_test.go](internal/state/checkpoint/checkpoint_test.go)
- [internal/state/checkpoint/metadata.go](internal/state/checkpoint/metadata.go)
- [internal/state/checkpoint/rewind_count_test.go](internal/state/checkpoint/rewind_count_test.go)
- [internal/state/checkpoint/types.go](internal/state/checkpoint/types.go)
- [internal/state/checkpoint/unreadable.go](internal/state/checkpoint/unreadable.go)
- [release-notes/studio/unreleased/14719-graphics-on-window-page.md](release-notes/studio/unreleased/14719-graphics-on-window-page.md)

</details>



This leaf page details the implementation of primary prompt input surfaces, draft preservation, completion and slash argument engines, asynchronous message queues, decision surfaces (`AskCard`, `ApprovalCard`, `UserCard`), rewind controls, markdown rendering, and worktree setup chips within the Reasonix Studio frontend (`desktop/frontend-next/`).

---

## 1. Composer & Drafts Management

The `Composer` component (`desktop/frontend-next/src/ui/Composer.tsx`) governs task intake, text input states, chip injection (attachments, long pastes, blockquotes), model selection parameters, and transport actions (`Send` vs. `Steer`). Draft persistence across sessions is managed by `useDraft`.

### Key Mechanisms & Data Flow
- **Draft Persistence**: Unsent messages are stored locally, partitioned by workspace root, session path, and host to prevent cross-session contamination `[desktop/frontend-next/src/ui/Composer.interaction.test.tsx:116-116]()`.
- **Submission Guard**: `submittingRef` and local `submitting` state lock input elements during active transport transactions `[desktop/frontend-next/src/ui/Composer.tsx:86-103]()`.
- **Model Menu Integration**: `modelMenu` (`desktop/frontend-next/src/ui/modelmenu.ts`) structures vendor accounts, service marks, and aliases into pickable menu items `[desktop/frontend-next/src/ui/modelmenu.ts:28-48]()`.

```mermaid
graph TD
    User([User Prompt Input]) -->|Types text or drops files| ComposerComp["desktop/frontend-next/src/ui/Composer.tsx: Composer()"]
    ComposerComp -->|Reads/Writes Draft State| DraftHook["desktop/frontend-next/src/ui/useDraft.ts: useDraft()"]
    ComposerComp -->|Resolves Model & Groups| ModelMenu["desktop/frontend-next/src/ui/modelmenu.ts: modelMenu()"]
    ComposerComp -->|Submits Turn/Steer| AgentPort["desktop/frontend-next/src/port/port.ts: AgentPort.submit()"]

    subgraph "Code Entity Space"
        ComposerComp
        DraftHook
        ModelMenu
        AgentPort
    end

    Sources: desktop/frontend-next/src/ui/Composer.tsx:82-120, desktop/frontend-next/src/ui/modelmenu.ts:28-66
```
*Sources: `desktop/frontend-next/src/ui/Composer.tsx:82-120`, `desktop/frontend-next/src/ui/modelmenu.ts:28-66`*

Sources: `desktop/frontend-next/src/ui/Composer.tsx:1-137`, `desktop/frontend-next/src/ui/modelmenu.ts:1-66`

---

## 2. Completion Popup & Slash Arguments

The completion subsystem (`desktop/frontend-next/src/ui/Completion.tsx`) tracks caret positions to supply autocomplete options for file references (`@`), builtins, commands, skills, and MCP prompts `[desktop/frontend-next/src/ui/Completion.tsx:1-36]().

### Heuristics & Execution Flow
- **Trigger Gate**: `mightComplete` evaluates whether text starts with `/` or contains `@`/`#` to avoid unnecessary kernel roundtrips `[desktop/frontend-next/src/ui/Completion.tsx:34-36]()`.
- **Mid-line Slash Extraction**: `midSlash` computes tokens preceding the cursor when a slash appears mid-line, scoping results to valid chip arguments `[desktop/frontend-next/src/ui/Completion.tsx:41-46]()`.
- **State Hook**: `useCompletion` synchronizes active selections, handles keyboard navigation (`move`, `hover`), and decides whether Enter commits completion or triggers message submission `[desktop/frontend-next/src/ui/Completion.tsx:98-181]()`.

Sources: `desktop/frontend-next/src/ui/Completion.tsx:1-181`

---

## 3. Message Queue & Steering

The `Queue` component (`desktop/frontend-next/src/ui/Queue.tsx`) manages items waiting for kernel dispatch or injected as live-turn steer commands `[desktop/frontend-next/src/ui/Queue.tsx:1-49]()`.

### Queue States & Inline Editing
- **State Filtering**: Items where state is `running` or `steer_consumed` are filtered out of the waiting queue view via `taken()` `[desktop/frontend-next/src/ui/Queue.tsx:35-53]()`.
- **Retry Safety**: `RETRY_SAFE` guards against re-sending unapplied steers (`steer_unapplied`), preventing duplicated side effects `[desktop/frontend-next/src/ui/Queue.tsx:44-48]()`.
- **Inline Text Editing**: Un-dispatched items support inline editing via dynamic text areas using `useFitHeight` `[desktop/frontend-next/src/ui/Queue.tsx:110-154]()`.

Sources: `desktop/frontend-next/src/ui/Queue.tsx:1-159`

---

## 4. AskCard, ApprovalCard & UserCard Decision Surfaces

Interactive decision surfaces block or request input from the user during agent execution loops.

### AskCard (`AskCard.tsx`)
`AskCard` manages multi-question interactive inquiries from the agent, supporting single-choice, multi-choice, and custom "Other" options with free-text note fields `[desktop/frontend-next/src/ui/cards/AskCard.tsx:25-51]()`.

### ApprovalCard (`ApprovalCard.tsx`)
`ApprovalCard` gates tool executions, plan exits (`exit_plan_mode`), and write scope extensions (`extend_write_paths`) `[desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:10-22]()`.

```mermaid
graph TD
    KernelApprovalEvent([Kernel Tool Gate Event]) -->|Emits Approval Item| ApprovalCardComp["desktop/frontend-next/src/ui/cards/ApprovalCard.tsx: ApprovalCard()"]
    ApprovalCardComp -->|Maps Reason Code| ReasonMapper["desktop/frontend-next/src/ui/cards/ApprovalCard.tsx: approvalReason()"]
    ApprovalCardComp -->|Triggers Verdict Action| DecideFunc["desktop/frontend-next/src/ui/cards/ApprovalCard.tsx: decide()"]
    DecideFunc -->|Invokes RPC| AgentPortApprove["desktop/frontend-next/port/port.ts: onApprove()"]

    subgraph "Code Entity Space"
        ApprovalCardComp
        ReasonMapper
        DecideFunc
        AgentPortApprove
    end

    Sources: desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:82-122, desktop/frontend-next/src/ui/cards/PromptCards.interaction.test.tsx:21-36
```
*Sources: `desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:82-122`, `desktop/frontend-next/src/ui/cards/PromptCards.interaction.test.tsx:21-36`*

- **Explicit Safety Reasons**: Maps `reasonCode` values (e.g., `dynamic_bash`, `computer_use`) to localized explanations warning users of indirect or high-privilege operations `[desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:27-34]()`.
- **Full Access Escalation**: Requires secondary confirmation before enabling auto-approval bypass modes (`onFullAccess`) `[desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:123-131]()`.

Sources: `desktop/frontend-next/src/ui/cards/AskCard.tsx:1-156`, `desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:1-147`, `desktop/frontend-next/src/ui/cards/UserCard.tsx:1-152`

---

## 5. Rewind Controls & Worktree Setup Chips

The user transcript items and workspace initialization integrate specialized control surfaces.

### Rewind Controls (`UserCard.tsx` & `RewindControl.tsx`)
`UserCard` supports message editing and checkpoint rewinds. When a user modifies a prior turn, `onResend` triggers a state adjustment, dropping subsequent history records `[desktop/frontend-next/src/ui/cards/UserCard.tsx:70-79]()`.

### Worktree Setup Chips & Page
Workspace initialization relies on `useWorktreeSetup` and `WorktreeSetupPage` (`desktop/frontend-next/src/ui/WorktreeSetupPage.tsx`), rendering branch selection chips and tracking setup phases (`prep`, `checkout`, `bind`) before releasing the composer `[desktop/frontend-next/src/ui/Composer.tsx:87-90]()`.

Sources: `desktop/frontend-next/src/ui/cards/UserCard.tsx:31-152`, `desktop/frontend-next/src/ui/Composer.tsx:82-114`

---

## 6. Markdown Rendering Pipeline

The Markdown rendering engine (`desktop/frontend-next/src/ui/Markdown.tsx`) processes untrusted model output using `react-markdown` paired with security sanitization and optional extension plugins `[desktop/frontend-next/src/ui/Markdown.tsx:1-32]()`.

### Pipeline Configuration
- **Sanitization Schema**: Extends `rehype-sanitize` default schemas to allow semantic styling elements (`mark`, `sub`, `sup`, `kbd`) while stripping scripts and unsafe navigators `[desktop/frontend-next/src/ui/Markdown.tsx:11-25]()`.
- **Lazy Plugin Loading**: Dynamically loads plugins like `KaTeX` (`rehype-katex`), syntax highlighters (`rehype-highlight`), and gemoji plugins on-demand `[desktop/frontend-next/src/ui/Markdown.tsx:34-98]()`.
- **Fence Balancing**: Automatically appends closing fences to streaming markdown blocks lacking termination, preventing syntax bleeding across render cycles `[desktop/frontend-next/src/ui/Markdown.tsx:100-106]()`.

Sources: `desktop/frontend-next/src/ui/Markdown.tsx:1-158`, `desktop/frontend-next/package.json:1-60`

---

# Page: Studio Panels, Navigation & Settings

# Studio Panels, Navigation & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-qa.md](design-qa.md)
- [desktop/frontend-next/perf/branch-menu.mjs](desktop/frontend-next/perf/branch-menu.mjs)
- [desktop/frontend-next/perf/narrow.mjs](desktop/frontend-next/perf/narrow.mjs)
- [desktop/frontend-next/perf/side-panel.mjs](desktop/frontend-next/perf/side-panel.mjs)
- [desktop/frontend-next/src/i18n/en_graph.ts](desktop/frontend-next/src/i18n/en_graph.ts)
- [desktop/frontend-next/src/i18n/en_metrics.ts](desktop/frontend-next/src/i18n/en_metrics.ts)
- [desktop/frontend-next/src/i18n/en_persona.ts](desktop/frontend-next/src/i18n/en_persona.ts)
- [desktop/frontend-next/src/port/mock_graph.ts](desktop/frontend-next/src/port/mock_graph.ts)
- [desktop/frontend-next/src/port/mock_shell.ts](desktop/frontend-next/src/port/mock_shell.ts)
- [desktop/frontend-next/src/port/shell.ts](desktop/frontend-next/src/port/shell.ts)
- [desktop/frontend-next/src/port/tokens.ts](desktop/frontend-next/src/port/tokens.ts)
- [desktop/frontend-next/src/state/execution.test.ts](desktop/frontend-next/src/state/execution.test.ts)
- [desktop/frontend-next/src/state/execution.ts](desktop/frontend-next/src/state/execution.ts)
- [desktop/frontend-next/src/state/graph.test.ts](desktop/frontend-next/src/state/graph.test.ts)
- [desktop/frontend-next/src/state/graph.ts](desktop/frontend-next/src/state/graph.ts)
- [desktop/frontend-next/src/state/newTaskPreset.test.ts](desktop/frontend-next/src/state/newTaskPreset.test.ts)
- [desktop/frontend-next/src/state/newTaskPreset.ts](desktop/frontend-next/src/state/newTaskPreset.ts)
- [desktop/frontend-next/src/styles/agentrow.test.ts](desktop/frontend-next/src/styles/agentrow.test.ts)
- [desktop/frontend-next/src/styles/composition-presets.css](desktop/frontend-next/src/styles/composition-presets.css)
- [desktop/frontend-next/src/styles/narrow.css](desktop/frontend-next/src/styles/narrow.css)
- [desktop/frontend-next/src/styles/railhit.test.ts](desktop/frontend-next/src/styles/railhit.test.ts)
- [desktop/frontend-next/src/styles/sidepanel.css](desktop/frontend-next/src/styles/sidepanel.css)
- [desktop/frontend-next/src/ui/AgentPresets.editor.test.tsx](desktop/frontend-next/src/ui/AgentPresets.editor.test.tsx)
- [desktop/frontend-next/src/ui/BuiltinPresetCard.tsx](desktop/frontend-next/src/ui/BuiltinPresetCard.tsx)
- [desktop/frontend-next/src/ui/Compaction.test.tsx](desktop/frontend-next/src/ui/Compaction.test.tsx)
- [desktop/frontend-next/src/ui/Compaction.tsx](desktop/frontend-next/src/ui/Compaction.tsx)
- [desktop/frontend-next/src/ui/CompositionCatalog.tsx](desktop/frontend-next/src/ui/CompositionCatalog.tsx)
- [desktop/frontend-next/src/ui/MeterRail.cost.test.tsx](desktop/frontend-next/src/ui/MeterRail.cost.test.tsx)
- [desktop/frontend-next/src/ui/Metrics.tsx](desktop/frontend-next/src/ui/Metrics.tsx)
- [desktop/frontend-next/src/ui/Persona.interaction.test.tsx](desktop/frontend-next/src/ui/Persona.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Persona.tsx](desktop/frontend-next/src/ui/Persona.tsx)
- [desktop/frontend-next/src/ui/Plan.tsx](desktop/frontend-next/src/ui/Plan.tsx)
- [desktop/frontend-next/src/ui/PresetActions.tsx](desktop/frontend-next/src/ui/PresetActions.tsx)
- [desktop/frontend-next/src/ui/PresetPage.tsx](desktop/frontend-next/src/ui/PresetPage.tsx)
- [desktop/frontend-next/src/ui/PresetPersonaPage.tsx](desktop/frontend-next/src/ui/PresetPersonaPage.tsx)
- [desktop/frontend-next/src/ui/Rail.test.tsx](desktop/frontend-next/src/ui/Rail.test.tsx)
- [desktop/frontend-next/src/ui/Rail.tsx](desktop/frontend-next/src/ui/Rail.tsx)
- [desktop/frontend-next/src/ui/Rules.test.tsx](desktop/frontend-next/src/ui/Rules.test.tsx)
- [desktop/frontend-next/src/ui/Rules.tsx](desktop/frontend-next/src/ui/Rules.tsx)
- [desktop/frontend-next/src/ui/SaveNote.tsx](desktop/frontend-next/src/ui/SaveNote.tsx)
- [desktop/frontend-next/src/ui/Shell.tsx](desktop/frontend-next/src/ui/Shell.tsx)
- [desktop/frontend-next/src/ui/SideAskButton.tsx](desktop/frontend-next/src/ui/SideAskButton.tsx)
- [desktop/frontend-next/src/ui/SidePanel.interaction.test.tsx](desktop/frontend-next/src/ui/SidePanel.interaction.test.tsx)
- [desktop/frontend-next/src/ui/SidePanel.tsx](desktop/frontend-next/src/ui/SidePanel.tsx)
- [desktop/frontend-next/src/ui/WorktreeSetupPage.test.tsx](desktop/frontend-next/src/ui/WorktreeSetupPage.test.tsx)
- [desktop/frontend-next/src/ui/decisions.test.ts](desktop/frontend-next/src/ui/decisions.test.ts)
- [desktop/frontend-next/src/ui/decisions.ts](desktop/frontend-next/src/ui/decisions.ts)
- [desktop/frontend-next/src/ui/deck-jobs.interaction.test.tsx](desktop/frontend-next/src/ui/deck-jobs.interaction.test.tsx)
- [desktop/frontend-next/src/ui/gnode.ts](desktop/frontend-next/src/ui/gnode.ts)
- [desktop/frontend-next/src/ui/hide-amounts.interaction.test.tsx](desktop/frontend-next/src/ui/hide-amounts.interaction.test.tsx)
- [desktop/frontend-next/src/ui/history-anchor.test.tsx](desktop/frontend-next/src/ui/history-anchor.test.tsx)
- [desktop/frontend-next/src/ui/inspector.interaction.test.tsx](desktop/frontend-next/src/ui/inspector.interaction.test.tsx)
- [desktop/frontend-next/src/ui/metric-value.test.tsx](desktop/frontend-next/src/ui/metric-value.test.tsx)
- [desktop/frontend-next/src/ui/num.ts](desktop/frontend-next/src/ui/num.ts)
- [desktop/frontend-next/src/ui/pane-currency.interaction.test.tsx](desktop/frontend-next/src/ui/pane-currency.interaction.test.tsx)
- [desktop/frontend-next/src/ui/panels/Cache.tsx](desktop/frontend-next/src/ui/panels/Cache.tsx)
- [desktop/frontend-next/src/ui/panels/Context.test.tsx](desktop/frontend-next/src/ui/panels/Context.test.tsx)
- [desktop/frontend-next/src/ui/panels/Context.tsx](desktop/frontend-next/src/ui/panels/Context.tsx)
- [desktop/frontend-next/src/ui/panels/Cost.test.tsx](desktop/frontend-next/src/ui/panels/Cost.test.tsx)
- [desktop/frontend-next/src/ui/panels/Cost.tsx](desktop/frontend-next/src/ui/panels/Cost.tsx)
- [desktop/frontend-next/src/ui/panels/Files.tsx](desktop/frontend-next/src/ui/panels/Files.tsx)
- [desktop/frontend-next/src/ui/panels/Jobs.tsx](desktop/frontend-next/src/ui/panels/Jobs.tsx)
- [desktop/frontend-next/src/ui/panels/Runtime.tsx](desktop/frontend-next/src/ui/panels/Runtime.tsx)
- [desktop/frontend-next/src/ui/panels/kit.tsx](desktop/frontend-next/src/ui/panels/kit.tsx)
- [desktop/frontend-next/src/ui/preset-new-task-default.interaction.test.tsx](desktop/frontend-next/src/ui/preset-new-task-default.interaction.test.tsx)
- [desktop/frontend-next/src/ui/rail-salience.test.tsx](desktop/frontend-next/src/ui/rail-salience.test.tsx)
- [desktop/frontend-next/src/ui/rate.test.tsx](desktop/frontend-next/src/ui/rate.test.tsx)
- [desktop/frontend-next/src/ui/settings-machine.interaction.test.tsx](desktop/frontend-next/src/ui/settings-machine.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-no-page-header.interaction.test.tsx](desktop/frontend-next/src/ui/settings-no-page-header.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-scroll.interaction.test.tsx](desktop/frontend-next/src/ui/settings-scroll.interaction.test.tsx)
- [desktop/frontend-next/src/ui/side-panel-anchor.interaction.test.tsx](desktop/frontend-next/src/ui/side-panel-anchor.interaction.test.tsx)
- [desktop/frontend-next/src/ui/useHistoryPages.test.tsx](desktop/frontend-next/src/ui/useHistoryPages.test.tsx)
- [desktop/frontend-next/src/ui/useHistoryPages.ts](desktop/frontend-next/src/ui/useHistoryPages.ts)
- [desktop/frontend-next/src/ui/useOpenPane.ts](desktop/frontend-next/src/ui/useOpenPane.ts)
- [desktop/frontend-next/src/ui/useWorktreeSetup.test.tsx](desktop/frontend-next/src/ui/useWorktreeSetup.test.tsx)
- [desktop/frontend-next/src/ui/useWorktreeSetup.ts](desktop/frontend-next/src/ui/useWorktreeSetup.ts)
- [internal/assembly/boot/composition_availability.go](internal/assembly/boot/composition_availability.go)
- [internal/frontend/serve/boundary.go](internal/frontend/serve/boundary.go)
- [internal/frontend/serve/boundary_test.go](internal/frontend/serve/boundary_test.go)
- [internal/session/control/boundary.go](internal/session/control/boundary.go)
- [internal/session/control/boundary_project_grants_test.go](internal/session/control/boundary_project_grants_test.go)
- [internal/session/control/boundary_protect_test.go](internal/session/control/boundary_protect_test.go)
- [release-notes/studio/unreleased/14625-settings-no-page-header.md](release-notes/studio/unreleased/14625-settings-no-page-header.md)

</details>



The Reasonix Studio desktop application frontend is built using React and TypeScript (`desktop/frontend-next`), orchestrating a responsive, high-performance interface for managing agent sessions, project workspaces, inspection metrics, plugin extensions, and system settings. This page details the implementation of the UI chrome (Rail, Navigation, Panes, Gutters), workspaces, session rails, inspection panels, the workbench file/browser editor, and settings/plugin management screens.

---

## 1. UI Chrome, Navigation & Rail Architecture

The studio layout is structured around a multi-tier chrome hierarchy consisting of the primary navigation rail (`Nav`), the session/workspace session rail, the main workspace pane, and the inspector metrics rail. 

### Navigation Rail (`Nav`)
The navigation rail (`desktop/frontend-next/src/ui/Nav.tsx`) controls top-level switching between views and settings sections. It maps semantic sections (chat, usage, storage, tools, extensions, memory, remote) to icons and actions [desktop/frontend-next/src/ui/Nav.tsx:14-22](). Bottom group entries handle user feedback, account details, and settings [desktop/frontend-next/src/ui/Nav.tsx:24-28]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLN["User clicks navigation item to switch between chat, files, or settings"]
    end

    subgraph "CodeEntitySpace"
        NV["Nav.tsx"]
        PS["prefsnav.ts / ICON"]
        FB["feedbackentry.ts"]
    end

    NLN -->|selects icon| NV
    NV -->|triggers onGo or onRail| PS
    NV -->|renders feedback badge| FB
```
Sources: [desktop/frontend-next/src/ui/Nav.tsx:1-71]()

### Fisheye Semantic Rail (`Rail`)
The transcript rail (`desktop/frontend-next/src/ui/Rail.tsx`) functions as a compact fisheye index rather than a simple scrollbar. Questions and important transcript events cluster in reading order, and the neighborhood under the pointer expands using a cosine falloff function (`pull`) to avoid linear layout jumps [desktop/frontend-next/src/ui/Rail.tsx:34-65](). It calculates vertical offsets dynamically via `layout()` and synchronizes keyboard navigation (`Ctrl/⌘ + ↑/↓`) with visible viewport markers [desktop/frontend-next/src/ui/Rail.tsx:51-159](). Bookmarks are persisted per conversation scope using `loadBookmarks()` and `saveBookmarks()` interacting with `localStorage` [desktop/frontend-next/src/ui/Rail.tsx:74-97]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLR["User scrolls transcript or uses keyboard jump shortcuts"]
    end

    subgraph "CodeEntitySpace"
        RL["Rail.tsx"]
        LY["layout() function"]
        PL["pull() cosine factor"]
        BM["loadBookmarks() / saveBookmarks()"]
    end

    NLR -->|triggers scroll/key event| RL
    RL -->|computes mark positions via| LY
    RL -->|applies focus weight via| PL
    RL -->|persists bookmarks via| BM
```
Sources: [desktop/frontend-next/src/ui/Rail.tsx:1-258]()

---

## 2. WorkbenchPanel & Workspace File Explorer

The `WorkbenchPanel` (`desktop/frontend-next/src/ui/WorkbenchPanel.tsx`) acts as the integrated IDE workspace, supporting file exploration, folder tree construction, Markdown reading/editing via CodeMirror, and embedded browser view tabs [desktop/frontend-next/src/ui/WorkbenchPanel.tsx:1-182]().

### Tree Structure & Sorting
Directory trees are built using `treeRows()` which organizes files and folders hierarchically, ensuring folders appear first at every level through the custom comparison function `before()` [desktop/frontend-next/src/ui/WorkbenchPanel.tsx:56-110]().

### Editor and Preview Integration
- **CodeEditor**: Loaded lazily (`lazy(() => import("./CodeEditor"))`) upon opening the first file to optimize startup performance [desktop/frontend-next/src/ui/WorkbenchPanel.tsx:31-32]().
- **DiffView**: Provides integrated workspace diff inspection for modified files [desktop/frontend-next/src/ui/WorkbenchPanel.tsx:16]().
- **Browser Panels**: Manages manual browser tabs and automated web inspection views [desktop/frontend-next/src/ui/WorkbenchPanel.tsx:15]().

Sources: [desktop/frontend-next/src/ui/WorkbenchPanel.tsx:1-766]()

---

## 3. Inspector Panels & Metrics (`Metrics.tsx`)

The metrics inspector (`desktop/frontend-next/src/ui/Metrics.tsx`) organizes diagnostic sub-panels according to the current session posture (`working` vs `review`) [desktop/frontend-next/src/ui/Metrics.tsx:35-38](). Rather than constantly rebuilding component trees, panels are rendered in a fixed order defined by `ORDER[posture]` to ensure stability [desktop/frontend-next/src/ui/Metrics.tsx:27-38]().

### Panel Breakdown
- **Context (`Context.tsx`)**: Renders context token usage gauges, token breakdowns across system prompts, tool definitions, user input, model replies, and tool outputs. It also manages context fold points and window declarations [desktop/frontend-next/src/ui/panels/Context.tsx:22-145]().
- **Runtime (`Runtime.tsx`)**: Displays execution rates (`rate`), completion status, and telemetry stats [desktop/frontend-next/src/ui/Metrics.tsx:128]().
- **Agents (`Agents.tsx`)**: Tracks active subagent delegations and task execution status [desktop/frontend-next/src/ui/Metrics.tsx:127]().
- **Files (`Files.tsx`)**: Integrates workspace change lists with diff preview modal triggers (`ChangePreview`) [desktop/frontend-next/src/ui/Metrics.tsx:131-133]().
- **Jobs (`Jobs.tsx`) & Cache (`Cache.tsx`)**: Surface background job executions and prompt cache hit/token metrics [desktop/frontend-next/src/ui/Metrics.tsx:124-137]().
- **Mcp (`Mcp.tsx`) & Extensions**: Monitor Model Context Protocol server statuses and sidecar extension UI surfaces [desktop/frontend-next/src/ui/Metrics.tsx:139-142]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLM["User inspects token usage, active subagents, or file changes in sidebar"]
    end

    subgraph "CodeEntitySpace"
        MET["Metrics.tsx"]
        CTX["Context.tsx"]
        FIL["Files.tsx / ChangePreview.tsx"]
        EXT["Extensions.tsx / Mcp.tsx"]
    end

    NLM -->|toggles posture / views| MET
    MET -->|renders gauge and fold limits via| CTX
    MET -->|shows workspace changes via| FIL
    MET -->|displays server health via| EXT
```
Sources: [desktop/frontend-next/src/ui/Metrics.tsx:1-152](), [desktop/frontend-next/src/ui/panels/Context.tsx:1-409]()

---

## 4. Settings, Appearance, Policy, Plugin & Package Settings

The settings architecture is split into configuration views, permission rule definitions, compaction policies, plugin installation flows (`AddPlugin.tsx`), MCP server registration (`AddServer.tsx`), and package management (`Packages.tsx`).

### Policy & Permissions Management (`Rules.tsx` & `boundary.go`)
Permission rules are managed via `Rules.tsx` on the frontend, interfacing with backend permission structures defined in `internal/session/control/boundary.go`. 
- **`PermissionLists` & `PermissionRules`**: Define deny, ask, and allow rule lists along with project configuration shadowing and session grants managed by `Controller.PermissionRules()` [internal/session/control/boundary.go:21-60]().
- **Grant Revocation**: Supports revoking single session grants or persistent project workspace rules via `Controller.RevokeSessionGrant()` and `Controller.RevokeRememberedProjectRule()` [internal/session/control/boundary.go:128-151]().

### Compaction Settings (`Compaction.tsx`)
The `Compaction` component (`desktop/frontend-next/src/ui/Compaction.tsx`) provides configuration for automated context compaction, allowing users to switch between model capacity defaults and custom soft-limit token thresholds [desktop/frontend-next/src/ui/Compaction.tsx:12-157]().

### Plugin Packages & Lifecycle (`Packages.tsx` & `AddPlugin.tsx`)
- **`Packages` Component**: Manages installed plugin packages, summary counts (skills, commands, subagents, hooks, MCP servers, runtimes), package export, removal, and enable/disable toggling [desktop/frontend-next/src/ui/Packages.tsx:7-135]().
- **`AddPlugin` Component**: Handles planning and installing new plugins from git sources or local folders, categorizing actions by risk level (`high`, `medium`, `low`) before applying changes [desktop/frontend-next/src/ui/AddPlugin.tsx:35-185]().

### MCP Server Provisioning (`AddServer.tsx`)
`AddServer` parses multi-transport MCP configurations (stdio JSON, command strings, or SSE URLs), inspects security risks (shell execution, unknown hosts, secrets), and manages installation scopes (`user` vs `local` project configuration) [desktop/frontend-next/src/ui/AddServer.tsx:29-170]().

### Settings Navigation & Scroll State (`settings-scroll.interaction.test.tsx`)
Settings navigation preserves scroll position and unsaved form inputs when switching between tabs (e.g. appearance, tools, persona), and anchors searches to specific setting sections using `scrollIntoView()` integration [desktop/frontend-next/src/ui/settings-scroll.interaction.test.tsx:22-89]().

Sources: [desktop/frontend-next/src/ui/Rules.tsx:1-173](), [internal/session/control/boundary.go:21-122](), [desktop/frontend-next/src/ui/Compaction.tsx:1-100](), [desktop/frontend-next/src/ui/settings-scroll.interaction.test.tsx:1-46](), [desktop/frontend-next/src/ui/Packages.tsx:1-268](), [desktop/frontend-next/src/ui/AddPlugin.tsx:1-436](), [desktop/frontend-next/src/ui/AddServer.tsx:1-224]()

---

# Page: Frontend Quality Tooling: perf, audits & tests

# Frontend Quality Tooling: perf, audits & tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/perf/bench.mjs](desktop/frontend-next/perf/bench.mjs)
- [desktop/frontend-next/perf/budget.mjs](desktop/frontend-next/perf/budget.mjs)
- [desktop/frontend-next/perf/cards.mjs](desktop/frontend-next/perf/cards.mjs)
- [desktop/frontend-next/perf/composer.mjs](desktop/frontend-next/perf/composer.mjs)
- [desktop/frontend-next/perf/contrast.mjs](desktop/frontend-next/perf/contrast.mjs)
- [desktop/frontend-next/perf/intrinsic.mjs](desktop/frontend-next/perf/intrinsic.mjs)
- [desktop/frontend-next/perf/lang.mjs](desktop/frontend-next/perf/lang.mjs)
- [desktop/frontend-next/perf/look.mjs](desktop/frontend-next/perf/look.mjs)
- [desktop/frontend-next/perf/motion.mjs](desktop/frontend-next/perf/motion.mjs)
- [desktop/frontend-next/perf/pick.mjs](desktop/frontend-next/perf/pick.mjs)
- [desktop/frontend-next/perf/press.mjs](desktop/frontend-next/perf/press.mjs)
- [desktop/frontend-next/perf/reason.mjs](desktop/frontend-next/perf/reason.mjs)
- [desktop/frontend-next/perf/scale.mjs](desktop/frontend-next/perf/scale.mjs)
- [desktop/frontend-next/perf/selfcheck.mjs](desktop/frontend-next/perf/selfcheck.mjs)
- [desktop/frontend-next/perf/side.mjs](desktop/frontend-next/perf/side.mjs)
- [desktop/frontend-next/perf/surface.mjs](desktop/frontend-next/perf/surface.mjs)
- [desktop/frontend-next/perf/tiers.mjs](desktop/frontend-next/perf/tiers.mjs)
- [desktop/frontend-next/perf/verify.mjs](desktop/frontend-next/perf/verify.mjs)
- [desktop/frontend-next/perf/wheel.mjs](desktop/frontend-next/perf/wheel.mjs)
- [desktop/frontend-next/src/i18n/i18n.test.ts](desktop/frontend-next/src/i18n/i18n.test.ts)
- [desktop/frontend-next/src/port/machine-settings.test.ts](desktop/frontend-next/src/port/machine-settings.test.ts)
- [desktop/frontend-next/src/styles/chunkflow.test.ts](desktop/frontend-next/src/styles/chunkflow.test.ts)
- [desktop/frontend-next/src/styles/composerow.test.ts](desktop/frontend-next/src/styles/composerow.test.ts)
- [desktop/frontend-next/src/styles/phonecomposer.css](desktop/frontend-next/src/styles/phonecomposer.css)
- [desktop/frontend-next/src/ui/Overflow.tsx](desktop/frontend-next/src/ui/Overflow.tsx)
- [desktop/frontend-next/src/ui/RestoreNotice.css](desktop/frontend-next/src/ui/RestoreNotice.css)
- [desktop/frontend-next/src/ui/RestoreNotice.test.tsx](desktop/frontend-next/src/ui/RestoreNotice.test.tsx)
- [desktop/frontend-next/src/ui/RestoreNotice.tsx](desktop/frontend-next/src/ui/RestoreNotice.tsx)
- [desktop/frontend-next/src/ui/WindowControls.tsx](desktop/frontend-next/src/ui/WindowControls.tsx)
- [desktop/frontend-next/src/ui/blocks.ts](desktop/frontend-next/src/ui/blocks.ts)
- [desktop/frontend-next/src/ui/chart/chart.transcript.test.tsx](desktop/frontend-next/src/ui/chart/chart.transcript.test.tsx)
- [desktop/frontend-next/src/ui/feedback-entry.interaction.test.tsx](desktop/frontend-next/src/ui/feedback-entry.interaction.test.tsx)
- [desktop/frontend-next/src/ui/files-navigation.interaction.test.tsx](desktop/frontend-next/src/ui/files-navigation.interaction.test.tsx)
- [desktop/frontend-next/src/ui/fold-changes.test.tsx](desktop/frontend-next/src/ui/fold-changes.test.tsx)
- [desktop/frontend-next/src/ui/motion.test.tsx](desktop/frontend-next/src/ui/motion.test.tsx)
- [desktop/frontend-next/src/ui/paint.ts](desktop/frontend-next/src/ui/paint.ts)
- [desktop/frontend-next/src/ui/rewind-control.interaction.test.tsx](desktop/frontend-next/src/ui/rewind-control.interaction.test.tsx)
- [desktop/frontend-next/src/ui/settings-host-owner.interaction.test.tsx](desktop/frontend-next/src/ui/settings-host-owner.interaction.test.tsx)
- [desktop/frontend-next/src/ui/shell_outcome.test.tsx](desktop/frontend-next/src/ui/shell_outcome.test.tsx)
- [desktop/frontend-next/src/ui/theme-read-recovery.interaction.test.tsx](desktop/frontend-next/src/ui/theme-read-recovery.interaction.test.tsx)
- [desktop/frontend-next/src/ui/transcript-anchors.test.tsx](desktop/frontend-next/src/ui/transcript-anchors.test.tsx)
- [desktop/frontend-next/src/ui/turn-activity.test.tsx](desktop/frontend-next/src/ui/turn-activity.test.tsx)
- [desktop/frontend-next/src/ui/zoom-control.interaction.test.tsx](desktop/frontend-next/src/ui/zoom-control.interaction.test.tsx)
- [desktop/frontend-next/src/ui/zoom-keys.interaction.test.tsx](desktop/frontend-next/src/ui/zoom-keys.interaction.test.tsx)
- [desktop/frontend-next/tools/audit-sweep.mjs](desktop/frontend-next/tools/audit-sweep.mjs)
- [desktop/frontend-next/tools/contrast-sweep.mjs](desktop/frontend-next/tools/contrast-sweep.mjs)
- [desktop/frontend-next/tools/fault-sweep.mjs](desktop/frontend-next/tools/fault-sweep.mjs)
- [desktop/frontend-next/tools/fixture-onboard.js](desktop/frontend-next/tools/fixture-onboard.js)
- [desktop/frontend-next/tools/i18n-sweep.mjs](desktop/frontend-next/tools/i18n-sweep.mjs)
- [desktop/frontend-next/tools/steps.mjs](desktop/frontend-next/tools/steps.mjs)
- [internal/frontend/serve/hub_default_model_test.go](internal/frontend/serve/hub_default_model_test.go)
- [tools/repolint/css.go](tools/repolint/css.go)
- [tools/repolint/css_test.go](tools/repolint/css_test.go)

</details>



## Purpose and Scope
This leaf page covers the frontend quality assurance infrastructure for the DeepSeek-Reasonix Studio desktop application (`desktop/frontend-next/`) and Go backend checks. It details performance test harnesses, scenario scripts, auditing tools, i18n verification tests, interaction test conventions, and structural codebase policy enforcement via `repolint`.

---

## 1. Performance Harness & Scenario Scripts (`perf/`)
Performance scripts validate real-time interaction latency, layout stability, intrinsic dimensions, animation rules, and control responsiveness under simulated stress conditions (`desktop/frontend-next/perf/`).

### Key Scripts & Behaviors
- **`press.mjs`**: Surveys elements with `cursor: pointer`, checks if they handle click/active states properly via CSS rules, and ensures no controls take up layout space while remaining invisible (`desktop/frontend-next/perf/press.mjs:1-163`).
- **`cards.mjs`**: Enforces invariants for transcript cards, validating prose wrapping, scrollport isolation for tool outputs, long model names, and action button positioning across different viewports (`desktop/frontend-next/perf/cards.mjs:1-119`).
- **`composer.mjs`**: Validates composer geometry, input box floor heights, model button width constraints, toolbar overflow, and menu mutual exclusivity (`desktop/frontend-next/perf/composer.mjs:1-198`).
- **`verify.mjs`**: Tests scroll following behavior, detachment on manual scrolling, "jump-to-latest" visibility, history block unmounting/mounting stability, and view-switching preservation (`desktop/frontend-next/perf/verify.mjs:1-299`).
- **`look.mjs`**: Verifies dynamic appearance settings such as font sizing, UI scale factors, custom UI and mono font injections, and wallpaper rendering parity (`desktop/frontend-next/perf/look.mjs:1-355`).
- **`motion.mjs`**: Ensures animation rules only reflect active run status or focus highlights without decorative infinite loops, and respects `reduced-motion` settings (`desktop/frontend-next/perf/motion.mjs:1-132`).
- **`selfcheck.mjs`**: Acts as a meta-guard that injects failing assertions into test harnesses to verify that failures correctly trigger non-zero exit codes (`desktop/frontend-next/perf/selfcheck.mjs:1-62`).

```mermaid
graph TD
  Playwright["Playwright Runner"] --> Press["perf/press.mjs"]
  Playwright --> Cards["perf/cards.mjs"]
  Playwright --> Composer["perf/composer.mjs"]
  Playwright --> Verify["perf/verify.mjs"]
  Playwright --> Look["perf/look.mjs"]
  Playwright --> Motion["perf/motion.mjs"]
  Playwright --> SelfCheck["perf/selfcheck.mjs"]

  Press --> PressVal["DOM Control State Validation"]
  Cards --> CardsVal["Transcript Card Invariants"]
  Composer --> CompVal["Composer Geometry & Overlaps"]
  Verify --> VerVal["Scroll Following & Jump-to-Latest"]
  Look --> LookVal["Font Size & Theme Integration"]
  Motion --> MotVal["Motion & Reduced-Motion Checks"]
  SelfCheck --> SelfVal["Assertion Self-Checking"]

  subgraph "Code Entity Space"
    Press
    Cards
    Composer
    Verify
    Look
    Motion
    SelfCheck
  end

  Sources: desktop/frontend-next/perf/press.mjs, desktop/frontend-next/perf/cards.mjs, desktop/frontend-next/perf/composer.mjs, desktop/frontend-next/perf/verify.mjs, desktop/frontend-next/perf/look.mjs, desktop/frontend-next/perf/motion.mjs, desktop/frontend-next/perf/selfcheck.mjs
```

> **Sources:** `desktop/frontend-next/perf/press.mjs`, `desktop/frontend-next/perf/cards.mjs`, `desktop/frontend-next/perf/composer.mjs`, `desktop/frontend-next/perf/verify.mjs`, `desktop/frontend-next/perf/look.mjs`, `desktop/frontend-next/perf/motion.mjs`, `desktop/frontend-next/perf/selfcheck.mjs`

---

## 2. Automated Audit Sweeps & i18n Verification (`tools/`)
Auditing tools run structural checks against running browser instances connected over Chrome DevTools Protocol (`ws://127.0.0.1:9333`), complemented by static and runtime i18n checks.

### Core Audit & i18n Utilities
- **`audit-sweep.mjs`**: Performs deep structural validation of the rendered UI across themes and widths. It checks WCAG contrast ratios, text truncations, vertical line-clamp clips, overflow issues, accessibility labels (`aria-label`, `title`), duplicate IDs, and Han character typography issues (`desktop/frontend-next/tools/audit-sweep.mjs:1-195`).
- **`contrast-sweep.mjs`**: Dynamically renders and measures actual pixel contrast of text versus composite background layers (accounting for `color-mix` and translucent layers) across all settings sections in both light and dark themes (`desktop/frontend-next/perf/contrast.mjs:1-256`).
- **`i18n-sweep.mjs`**: Scans the active DOM tree using `TreeWalker` to catch untranslated Chinese characters rendering inside English-configured UI instances across navigation steps (`desktop/frontend-next/tools/i18n-sweep.mjs:1-127`).
- **`i18n.test.ts`**: Vitest unit suite enforcing catalogue completeness, guarding against JSX-rendered raw Chinese strings, verifying refusal code mappings, and ensuring unique key definitions across modules (`desktop/frontend-next/src/i18n/i18n.test.ts:1-146`).

```mermaid
graph TD
  CDP["Chrome DevTools Protocol (port 9333)"] --> AS["tools/audit-sweep.mjs"]
  CDP --> CS["perf/contrast.mjs"]
  CDP --> IS["tools/i18n-sweep.mjs"]
  Vitest["Vitest Test Engine"] --> IT["src/i18n/i18n.test.ts"]

  AS --> AS_R["Detects truncation, spill, contrast, duplicate IDs"]
  CS --> CS_R["Measures real computed composite RGB/OKLCH contrast"]
  IS --> IS_R["TreeWalker scan for CJK glyph leakage in EN mode"]
  IT --> IT_R["Guards catalogue keys & JSX string leaks"]

  subgraph "Code Entity Space"
    AS
    CS
    IS
    IT
  end

  Sources: desktop/frontend-next/tools/audit-sweep.mjs, desktop/frontend-next/perf/contrast.mjs, desktop/frontend-next/tools/i18n-sweep.mjs, desktop/frontend-next/src/i18n/i18n.test.ts
```

> **Sources:** `desktop/frontend-next/tools/audit-sweep.mjs`, `desktop/frontend-next/perf/contrast.mjs`, `desktop/frontend-next/tools/i18n-sweep.mjs`, `desktop/frontend-next/src/i18n/i18n.test.ts`

---

## 3. Interaction Test Conventions & Frameworks
Interaction testing in `desktop/frontend-next/` relies on **Vitest**, **React Testing Library (RTL)**, and `@testing-library/user-event` under a `jsdom` environment.

### Key Conventions & Tests
- **Isolation & Cleanup**: Tests clean up DOM state, reset persisted drafts, and clear local storage keys between test runs (`desktop/frontend-next/src/ui/feedback-entry.interaction.test.tsx:13-17`).
- **Mock Ports**: Mocks abstract underlying transports (e.g. `MockHub`, `MockPort`, `MockFeedback`) to test state synchronization, workspace ownership, unread feedback badges, and multi-runtime management without launching a live kernel process (`desktop/frontend-next/src/ui/feedback-entry.interaction.test.tsx:20-68`).
- **Resilience Verification**: Theme fallback and read recovery tests ensure graceful handling of storage or inventory read failures (`desktop/frontend-next/src/ui/theme-read-recovery.interaction.test.tsx:1-101`).

```mermaid
graph TD
  Test["Vitest test suite"] --> RTL["React Testing Library"]
  RTL --> App["App Component (App.tsx)"]
  App --> Hub["MockHub portFor"]
  Hub --> Port["MockFeedback / MockPort"]

  Test --> Assert["Verify accessibility, focus, unread badges, and state updates"]

  subgraph "Code Entity Space"
    Test["desktop/frontend-next/src/ui/feedback-entry.interaction.test.tsx"]
    App["desktop/frontend-next/src/ui/App.tsx"]
    Hub["desktop/frontend-next/src/port/mock_hub.ts"]
    Port["desktop/frontend-next/src/port/mock_feedback.ts"]
  end

  Sources: desktop/frontend-next/src/ui/feedback-entry.interaction.test.tsx, desktop/frontend-next/src/ui/theme-read-recovery.interaction.test.tsx
```

> **Sources:** `desktop/frontend-next/src/ui/feedback-entry.interaction.test.tsx`, `desktop/frontend-next/src/ui/theme-read-recovery.interaction.test.tsx`

---

## 4. Wireparity & Repolint Codebase Guards
To ensure codebase consistency across frontend styles, CSS rules, and backend integration points, repository linting rules are enforced via Go-based checks in `tools/repolint/`.

### CSS and Wireparity Checks
- **`tools/repolint/css.go` & `css_test.go`**: Inspects style tokens, layout primitives, and prevents regressions like unauthorized mixing of raw color literals or incorrect custom property scopes.
- **Wireparity Checks**: Enforces wire-protocol consistency between Go backend JSON structures and TypeScript frontend types (`WireEvent`, `SessionEvent`).

```mermaid
graph TD
  Repo["Repository Files"] --> Repolint["tools/repolint CLI / Go Tests"]
  Repolint --> CSS["tools/repolint/css.go & css_test.go"]
  Repolint --> WP["Wireparity checks"]

  CSS --> CSSRes["Validates CSS tokens and property rules"]
  WP --> WPRes["Ensures event schema parity between Go and TypeScript"]

  subgraph "Code Entity Space"
    CSS
    CSSRes
    WPRes
  end

  Sources: tools/repolint/css.go, tools/repolint/css_test.go
```

> **Sources:** `tools/repolint/css.go`, `tools/repolint/css_test.go`

---

# Page: Desktop Build, Signing, Updater & Distribution

# Desktop Build, Signing, Updater & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/setup-certum/action.yml](.github/actions/setup-certum/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-studio.yml](.github/workflows/release-studio.yml)
- [.github/workflows/studio-certum-signing-smoke.yml](.github/workflows/studio-certum-signing-smoke.yml)
- [.github/workflows/withdraw-studio-version.yml](.github/workflows/withdraw-studio-version.yml)
- [.signpath/contracts/release-signing.yml](.signpath/contracts/release-signing.yml)
- [cmd/signpath-contract/main.go](cmd/signpath-contract/main.go)
- [cmd/signpath-contract/main_test.go](cmd/signpath-contract/main_test.go)
- [cmd/studio-delta/main.go](cmd/studio-delta/main.go)
- [desktop/cmd/studio-manifest/deltas.go](desktop/cmd/studio-manifest/deltas.go)
- [desktop/cmd/studio-manifest/deltas_test.go](desktop/cmd/studio-manifest/deltas_test.go)
- [desktop/cmd/studio-manifest/main.go](desktop/cmd/studio-manifest/main.go)
- [desktop/cmd/studio-manifest/main_test.go](desktop/cmd/studio-manifest/main_test.go)
- [desktop/frontend-next/src/port/version.ts](desktop/frontend-next/src/port/version.ts)
- [desktop/frontend-next/src/state/updatewatch.download.test.ts](desktop/frontend-next/src/state/updatewatch.download.test.ts)
- [desktop/frontend-next/src/state/updatewatch.ts](desktop/frontend-next/src/state/updatewatch.ts)
- [desktop/frontend-next/src/ui/Versions.autodownload.interaction.test.tsx](desktop/frontend-next/src/ui/Versions.autodownload.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Versions.interaction.test.tsx](desktop/frontend-next/src/ui/Versions.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Versions.tsx](desktop/frontend-next/src/ui/Versions.tsx)
- [desktop/frontend-next/src/ui/versionFailure.ts](desktop/frontend-next/src/ui/versionFailure.ts)
- [docs/CHECKPOINTS.md](docs/CHECKPOINTS.md)
- [docs/DOCS_STANDARD.md](docs/DOCS_STANDARD.md)
- [docs/STUDIO_RELEASE.md](docs/STUDIO_RELEASE.md)
- [docs/TASK_CONTRACT.md](docs/TASK_CONTRACT.md)
- [internal/platform/appupdate/cancel_test.go](internal/platform/appupdate/cancel_test.go)
- [internal/platform/appupdate/delta.go](internal/platform/appupdate/delta.go)
- [internal/platform/appupdate/delta_test.go](internal/platform/appupdate/delta_test.go)
- [internal/platform/appupdate/delta_windows_test.go](internal/platform/appupdate/delta_windows_test.go)
- [internal/platform/appupdate/failure.go](internal/platform/appupdate/failure.go)
- [internal/platform/appupdate/install.go](internal/platform/appupdate/install.go)
- [internal/platform/delta/store.go](internal/platform/delta/store.go)
- [internal/platform/update/apply_darwin_stub.go](internal/platform/update/apply_darwin_stub.go)
- [internal/platform/update/download.go](internal/platform/update/download.go)
- [internal/platform/update/fallback_test.go](internal/platform/update/fallback_test.go)
- [internal/platform/update/index.go](internal/platform/update/index.go)
- [internal/platform/update/manifest.go](internal/platform/update/manifest.go)
- [internal/platform/update/platform_arch_test.go](internal/platform/update/platform_arch_test.go)
- [internal/platform/update/progress.go](internal/platform/update/progress.go)
- [internal/platform/update/resume.go](internal/platform/update/resume.go)
- [internal/platform/update/resume_test.go](internal/platform/update/resume_test.go)
- [internal/platform/update/transport.go](internal/platform/update/transport.go)
- [internal/platform/update/tree_handoff.go](internal/platform/update/tree_handoff.go)
- [internal/platform/update/tree_handoff_other.go](internal/platform/update/tree_handoff_other.go)
- [internal/platform/update/tree_handoff_test.go](internal/platform/update/tree_handoff_test.go)
- [internal/platform/update/tree_handoff_windows.go](internal/platform/update/tree_handoff_windows.go)
- [internal/platform/update/updater.go](internal/platform/update/updater.go)
- [internal/platform/update/withdrawn_test.go](internal/platform/update/withdrawn_test.go)
- [scripts/backfill-studio-notes.sh](scripts/backfill-studio-notes.sh)
- [scripts/install-smoke.ps1](scripts/install-smoke.ps1)
- [scripts/publish-studio-changelog.sh](scripts/publish-studio-changelog.sh)
- [scripts/sign-certum.ps1](scripts/sign-certum.ps1)
- [scripts/studio-notes-publish.test.mjs](scripts/studio-notes-publish.test.mjs)
- [scripts/update-versions-index.sh](scripts/update-versions-index.sh)
- [scripts/verify-studio-artifacts.sh](scripts/verify-studio-artifacts.sh)
- [scripts/verify-windows-authenticode.ps1](scripts/verify-windows-authenticode.ps1)
- [scripts/verify-windows-package.ps1](scripts/verify-windows-package.ps1)
- [scripts/windows-signing-lib.ps1](scripts/windows-signing-lib.ps1)
- [scripts/withdraw-version.sh](scripts/withdraw-version.sh)
- [scripts/withdraw-version.test.mjs](scripts/withdraw-version.test.mjs)
- [tools/repolint/docs.go](tools/repolint/docs.go)
- [tools/repolint/docs_test.go](tools/repolint/docs_test.go)

</details>



The Reasonix desktop application uses an Electron-based architecture (`reasonix-studio-electron`) that bundles an Electron main process shell, the React/TypeScript frontend (`desktop/frontend-next`), and the compiled Go kernel binaries (`reasonix-studio-host`) [desktop/electron/package.json:1-32](), [desktop/electron/electron-builder.yml:37-53](). This page details the `electron-builder` packaging pipeline, canonical artifact naming, the NSIS installer configuration, Windows Authenticode signing with Certum SimplySign, `studio-manifest` generation, the update transport mechanism, and automated release workflows.

## 1. Electron-Builder Packaging & Canonical Artifact Names

Reasonix Studio packaging is defined in `desktop/electron/electron-builder.yml` [desktop/electron/electron-builder.yml:1-151]() and executed via npm scripts in `desktop/electron/package.json` [desktop/electron/package.json:9-21](). 

### Packaging Configuration & Targets
- **App Identity**: Uses `io.reasonix.studio` as the application identifier and "Reasonix Studio" as the product name [desktop/electron/electron-builder.yml:4-5]().
- **Targets by Platform**:
  - **Windows**: Builds via `nsis` and `zip` targets, producing installer executables and portable archives [desktop/electron/electron-builder.yml:54-59]().
  - **macOS**: Builds `dmg` and `zip` targets with the hardened runtime enabled and specific plist entitlements [desktop/electron/electron-builder.yml:78-94]().
  - **Linux**: Builds `deb` and `rpm` package targets, embedding the system update helper and polkit policy files [desktop/electron/electron-builder.yml:96-151]().
- **Canonical Naming**: Post-build hooks (`artifactBuildCompleted` and `afterAllArtifactBuild`) enforce strict canonical naming conventions (`ReasonixStudio-${platform}-${arch}.${ext}`) required by the update manifest generation tool [desktop/electron/electron-builder.yml:34-35](), [desktop/electron/package.json:14-15]().

The following diagram bridges the natural language packaging concepts to their code entities:

Title: "Packaging Pipeline Code Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ElectronBuilderConfig"]
        B["CanonicalNamingHook"]
    end

    subgraph "CodeEntitySpace"
        C["desktop/electron/electron-builder.yml"]
        D["desktop/electron/packaging/canonical-artifact-names.js"]
        E["desktop/electron/package.json"]
    end

    A --> C
    B --> D
    C --> E
    D --> E
```
Sources: `[desktop/electron/electron-builder.yml:1-151]()`, `[desktop/electron/package.json:1-32]()`.

## 2. Windows Authenticode & Certum Cloud Signing

Windows binaries and installers undergo a strict two-stage Authenticode signing process using a Certum SimplySign cloud certificate [docs/STUDIO_RELEASE.md:15-20]().

### Two-Stage Signing Workflow
1. **Payload Signing (`windows-sign-payload`)**: Every Portable Executable (PE) file in the unpacked application directory is signed and verified against declared architecture policies before the installer container is built [docs/STUDIO_RELEASE.md:57](), [scripts/verify-windows-authenticode.ps1:38-46]().
2. **Installer Signing (`windows-sign-installer`)**: After NSIS compiles the installer container from the signed payload, the installer executable itself is signed and verified [docs/STUDIO_RELEASE.md:60]().
- **Verification**: `scripts/verify-windows-authenticode.ps1` validates embedded signatures, expected thumbprints, subjects, and PE machine architectures [scripts/verify-windows-authenticode.ps1:1-49]().

The following diagram maps the signing lifecycle to its validation and script entities:

Title: "Windows Signing Code Entity Map"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PayloadSigningStage"]
        B["SignatureVerification"]
    end

    subgraph "CodeEntitySpace"
        C[".github/workflows/release-studio.yml"]
        D["scripts/verify-windows-authenticode.ps1"]
        E["scripts/windows-signing-lib.ps1"]
    end

    A --> C
    B --> D
    D --> E
```
Sources: `[.github/workflows/release-studio.yml:1-1537]()`, `[scripts/verify-windows-authenticode.ps1:1-49]()`.

## 3. Studio Manifest, Deltas & Release Assets

The `studio-manifest` command (`desktop/cmd/studio-manifest/main.go`) constructs the canonical `latest.json` update descriptor from a directory of built release artifacts [desktop/cmd/studio-manifest/main.go:1-22]().

### Manifest Generation & Asset Routing
- **Installable Filtering**: The manifest separates human downloads (`Downloads`) from update-resolver targets (`Platforms` and `NativePackages`) to prevent updaters from attempting to unpack non-installable archives [desktop/cmd/studio-manifest/main.go:49-107]().
- **Mirror and Fallback**: Assets support mirror routing (`update.StudioMirror`), placing regional mirror URLs first with official GitHub release URLs as fallback options [desktop/cmd/studio-manifest/main.go:126-136]().
- **Cryptographic Hashing**: Every asset entry calculates size and SHA-256 digests alongside minisig file references [desktop/cmd/studio-manifest/main.go:68-73]().

Sources: `[desktop/cmd/studio-manifest/main.go:1-223]()`, `[desktop/cmd/studio-manifest/main_test.go:1-375]()`.

## 4. Update Hub, Transport & Frontend Integration

The user interface component `Versions.tsx` (`desktop/frontend-next/src/ui/Versions.tsx`) renders the version management panel in Reasonix Studio [desktop/frontend-next/src/ui/Versions.tsx:78-185]().

### Version Hub Operations
- **Polling & Hub State**: Queries the backend via `port.versions()` to retrieve the `VersionHub` status containing current versions, update eligibility, and release history [desktop/frontend-next/src/ui/Versions.tsx:95-109]().
- **Download and Apply Phases**: Tracks progress events (`downloading`, `verifying`, `downloaded`, `applying`, `authorizing`, `relaunching`) surfaced by `port.onUpdateProgress()` [desktop/frontend-next/src/ui/Versions.tsx:36-76](), [desktop/frontend-next/src/ui/Versions.tsx:112]().
- **Version Actions**: Provides functions for pinning versions (`port.pinVersion`), initiating background downloads (`port.goToVersion`), and triggering atomic restarts (`port.restartToVersion`) [desktop/frontend-next/src/ui/Versions.tsx:120-160]().

Sources: `[desktop/frontend-next/src/ui/Versions.tsx:1-493]()`.

## 5. Release Workflows & Distribution Channels

Official distribution is governed by GitHub Actions workflows and documented in the studio release runbook [docs/STUDIO_RELEASE.md:1-83]().

### Release Automation & Verification
- **Trigger**: Pushes of tags matching `studio-vX.Y.Z` trigger `.github/workflows/release-studio.yml` [docs/STUDIO_RELEASE.md:10]().
- **Release Steps**: The pipeline validates tag shapes, checks versioned release notes under `release-notes/studio/`, executes multi-platform builds, performs Windows Authenticode signing, builds installers, runs installation smoke tests (`scripts/install-smoke.ps1`), and publishes assets to GitHub releases and Cloudflare R2 mirrors [docs/STUDIO_RELEASE.md:52-68]().
- **CLI Channel Integration**: Optionally publishes CLI binaries and Homebrew cask updates when release flags are enabled [docs/STUDIO_RELEASE.md:64-67]().

Sources: `[.github/workflows/release-studio.yml:1-1537]()`, `[docs/STUDIO_RELEASE.md:1-342]()`.

---

# Page: Remote, Cloud & Mobile Access

# Remote, Cloud & Mobile Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/en_remote.ts](desktop/frontend-next/src/i18n/en_remote.ts)
- [desktop/frontend-next/src/port/cloud_link.test.ts](desktop/frontend-next/src/port/cloud_link.test.ts)
- [desktop/frontend-next/src/port/cloud_link.ts](desktop/frontend-next/src/port/cloud_link.ts)
- [desktop/frontend-next/src/port/cloud_remote.test.ts](desktop/frontend-next/src/port/cloud_remote.test.ts)
- [desktop/frontend-next/src/port/cloud_remote.ts](desktop/frontend-next/src/port/cloud_remote.ts)
- [desktop/frontend-next/src/port/share.ts](desktop/frontend-next/src/port/share.ts)
- [desktop/frontend-next/src/ui/PhoneAccess.tsx](desktop/frontend-next/src/ui/PhoneAccess.tsx)
- [desktop/frontend-next/src/ui/PhonePop.interaction.test.tsx](desktop/frontend-next/src/ui/PhonePop.interaction.test.tsx)
- [desktop/frontend-next/src/ui/PhonePop.tsx](desktop/frontend-next/src/ui/PhonePop.tsx)
- [desktop/frontend-next/src/ui/listen.ts](desktop/frontend-next/src/ui/listen.ts)
- [desktop/frontend-next/src/ui/roots-abort-signal.test.ts](desktop/frontend-next/src/ui/roots-abort-signal.test.ts)
- [desktop/frontend-next/src/ui/roots.ts](desktop/frontend-next/src/ui/roots.ts)
- [desktop/frontend-next/wrangler.jsonc](desktop/frontend-next/wrangler.jsonc)
- [internal/frontend/serve/cloud_desktop.go](internal/frontend/serve/cloud_desktop.go)
- [internal/frontend/serve/cloud_desktop_test.go](internal/frontend/serve/cloud_desktop_test.go)
- [internal/frontend/serve/cloud_presence.go](internal/frontend/serve/cloud_presence.go)
- [internal/frontend/serve/cloud_presence_test.go](internal/frontend/serve/cloud_presence_test.go)
- [internal/frontend/serve/cloud_tasks.go](internal/frontend/serve/cloud_tasks.go)
- [internal/frontend/serve/cloud_tasks_test.go](internal/frontend/serve/cloud_tasks_test.go)
- [internal/frontend/serve/device_share.go](internal/frontend/serve/device_share.go)
- [internal/platform/account/remote.go](internal/platform/account/remote.go)
- [internal/platform/account/remote_test.go](internal/platform/account/remote_test.go)
- [internal/platform/remotecloud/gateway_binding_test.go](internal/platform/remotecloud/gateway_binding_test.go)
- [internal/platform/remotecloud/host.go](internal/platform/remotecloud/host.go)
- [internal/platform/remotecloud/host_test.go](internal/platform/remotecloud/host_test.go)
- [internal/platform/remotecloud/relay_link.go](internal/platform/remotecloud/relay_link.go)
- [internal/platform/remotecloud/relay_link_test.go](internal/platform/remotecloud/relay_link_test.go)
- [internal/platform/remotecloud/upload.go](internal/platform/remotecloud/upload.go)
- [internal/platform/remotecloud/upload_test.go](internal/platform/remotecloud/upload_test.go)

</details>



## Purpose and Scope

The Remote, Cloud & Mobile Access subsystem extends Reasonix beyond local execution, enabling developers to run and control agents across remote SSH infrastructure, securely access active Studio instances through the cloud relay network, share workspaces with mobile devices, and run the system natively via the Android mobile shell. This parent page provides a high-level architectural overview of remote SSH host bootstrapping, encrypted cloud relay tunneling, device sharing, and mobile integration.

For comprehensive technical implementation details, refer to the child pages:
- [SSH Transport & Remote Bootstrap](#9.1) — Host resolution, authentication, shell bootstrap, workspace resolution, and SFTP access.
- [Cloud Relay, Device Share & Remote UI](#9.2) — Relay links, end-to-end encryption, QR pairing, proxying through `CloudDesktop`, and remote UI components (`PhonePop`, `PhoneAccess`).
- [Android Mobile Shell](#9.3) — Gradle application embedding the Go kernel as `libreasonix.so`, build chain, and mobile pairing.

---

## SSH Transport & Remote Bootstrap

The remote infrastructure relies on internal platform packages to handle SSH connectivity, host key verification, environment detection, and detached process supervision. When connecting to a remote machine, bootstrap routines inspect the target operating system (supporting both POSIX and Windows environments), locate or automatically install the `reasonix` binary, and launch a detached background serve process bound to a loopback address with a file-based pre-shared token. Workspace paths are normalized securely across platforms to account for differing path conventions and home directory structures.

**Natural Language to Code Entity: Remote SSH Bootstrap & Workspace Resolution**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        direction TB
        "RemoteHostDetection"["Remote Host OS Detection"]
        "ServiceBootstrap"["Detached Serve Bootstrap & Reuse"]
        "WorkspacePathResolution"["Workspace Path Normalization"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        "remoteFor"["remoteFor (internal/platform/remote/bootstrap/remoteos.go:48-59)"]
        "EnsureServe"["EnsureServe (internal/platform/remote/bootstrap/bootstrap.go:118-141)"]
        "resolveWorkspace"["resolveWorkspace (internal/platform/remote/bootstrap/resolve_workspace_test.go:5-44)"]
    end

    "RemoteHostDetection" --> "remoteFor"
    "ServiceBootstrap" --> "EnsureServe"
    "WorkspacePathResolution" --> "resolveWorkspace"
```
Sources: [internal/platform/remote/bootstrap/remoteos.go:48-59](), [internal/platform/remote/bootstrap/bootstrap.go:118-141](), [internal/platform/remote/bootstrap/resolve_workspace_test.go:5-44]()

For details on host resolution, authentication credentials, SFTP filesystem mounting, and hardening, see [SSH Transport & Remote Bootstrap](#9.1).

---

## Cloud Relay, Device Share & Remote UI

The cloud relay subsystem (`internal/platform/remotecloud`) establishes an end-to-end encrypted WebSocket tunnel between signed-in Studio instances and the Reasonix message gateway (`wss://remote.reasonix.io`) [internal/platform/remotecloud/host.go:1-28](). The `Host` struct manages client identity registration, session encryption via `encryptedChannel`, and command dispatch [desktop/frontend-next/src/port/cloud_remote.ts:103-147](). Inbound UI requests from mobile devices or web browsers are filtered and safely executed against the local HTTP serve hub through `CloudDesktop`, ensuring live streaming routes are blocked while device-safe API surfaces remain accessible [internal/frontend/serve/cloud_desktop.go:50-80](). Additionally, `DeviceShare` manages local network access, pairing states, and device registries [internal/frontend/serve/device_share.go:39-65]().

**Natural Language to Code Entity: Cloud Relay & Device Reach**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        direction TB
        "EncryptedRelayClient"["Encrypted Gateway Host Client"]
        "SafeDesktopSurface"["Device-Safe Desktop Proxy"]
        "DeviceSharingService"["Local Device Share & Registry"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        "Host"["Host (internal/platform/remotecloud/host.go:57-73)"]
        "CloudDesktop"["CloudDesktop (internal/frontend/serve/cloud_desktop.go:50-80)"]
        "DeviceShare"["DeviceShare (internal/frontend/serve/device_share.go:39-65)"]
    end

    "EncryptedRelayClient" --> "Host"
    "SafeDesktopSurface" --> "CloudDesktop"
    "DeviceSharingService" --> "DeviceShare"
```
Sources: [internal/platform/remotecloud/host.go:57-73](), [internal/frontend/serve/cloud_desktop.go:50-80](), [internal/frontend/serve/device_share.go:39-65]()

For complete details on QR pairing, relay links, presence reporting, and frontend UI components like `PhonePop`, see [Cloud Relay, Device Share & Remote UI](#9.2).

---

## Android Mobile Shell

The Android mobile shell embeds the core Go engine as a shared library (`libreasonix.so`) within an Android Gradle application package. It boots the kernel locally on the mobile device and serves the shared `frontend-next` web interface inside a mobile container. The build chain compiles the Go kernel, syncs frontend assets, and packages release builds subject to SDK/JDK toolchain requirements and build input guards. Users can pair their mobile app with desktop instances over SSH or cloud relay.

For build instructions, NDK/SDK configuration, and mobile pairing specifics, see [Android Mobile Shell](#9.3).

---

# Page: SSH Transport & Remote Bootstrap

# SSH Transport & Remote Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/perf/rail-search-hold.mjs](desktop/frontend-next/perf/rail-search-hold.mjs)
- [desktop/frontend-next/src/port/hub.ts](desktop/frontend-next/src/port/hub.ts)
- [desktop/frontend-next/src/port/mock_hub.ts](desktop/frontend-next/src/port/mock_hub.ts)
- [desktop/frontend-next/src/ui/RemoteHosts.tsx](desktop/frontend-next/src/ui/RemoteHosts.tsx)
- [desktop/frontend-next/src/ui/Workspaces.tsx](desktop/frontend-next/src/ui/Workspaces.tsx)
- [desktop/frontend-next/src/ui/machinebooks.test.ts](desktop/frontend-next/src/ui/machinebooks.test.ts)
- [desktop/frontend-next/src/ui/machinebooks.ts](desktop/frontend-next/src/ui/machinebooks.ts)
- [desktop/frontend-next/src/ui/railsearch.interaction.test.tsx](desktop/frontend-next/src/ui/railsearch.interaction.test.tsx)
- [desktop/frontend-next/src/ui/railsearch.query-mark.interaction.test.tsx](desktop/frontend-next/src/ui/railsearch.query-mark.interaction.test.tsx)
- [desktop/frontend-next/src/ui/railsearch.tsx](desktop/frontend-next/src/ui/railsearch.tsx)
- [desktop/frontend-next/src/ui/remotetitle.interaction.test.tsx](desktop/frontend-next/src/ui/remotetitle.interaction.test.tsx)
- [internal/frontend/cli/agent_child.go](internal/frontend/cli/agent_child.go)
- [internal/frontend/cli/remote.go](internal/frontend/cli/remote.go)
- [internal/frontend/cli/remote_agent_child_test.go](internal/frontend/cli/remote_agent_child_test.go)
- [internal/frontend/cli/remote_files_line_test.go](internal/frontend/cli/remote_files_line_test.go)
- [internal/platform/remote/bootstrap/adopt.go](internal/platform/remote/bootstrap/adopt.go)
- [internal/platform/remote/bootstrap/bootstrap.go](internal/platform/remote/bootstrap/bootstrap.go)
- [internal/platform/remote/bootstrap/bootstrap_pure_test.go](internal/platform/remote/bootstrap/bootstrap_pure_test.go)
- [internal/platform/remote/bootstrap/ensure_test.go](internal/platform/remote/bootstrap/ensure_test.go)
- [internal/platform/remote/bootstrap/install.go](internal/platform/remote/bootstrap/install.go)
- [internal/platform/remote/bootstrap/lock.go](internal/platform/remote/bootstrap/lock.go)
- [internal/platform/remote/bootstrap/loginenv.go](internal/platform/remote/bootstrap/loginenv.go)
- [internal/platform/remote/bootstrap/loginenv_shell_test.go](internal/platform/remote/bootstrap/loginenv_shell_test.go)
- [internal/platform/remote/bootstrap/loginenv_test.go](internal/platform/remote/bootstrap/loginenv_test.go)
- [internal/platform/remote/bootstrap/platform.go](internal/platform/remote/bootstrap/platform.go)
- [internal/platform/remote/bootstrap/posixshell.go](internal/platform/remote/bootstrap/posixshell.go)
- [internal/platform/remote/bootstrap/probe.go](internal/platform/remote/bootstrap/probe.go)
- [internal/platform/remote/bootstrap/probe_files_test.go](internal/platform/remote/bootstrap/probe_files_test.go)
- [internal/platform/remote/bootstrap/remoteos.go](internal/platform/remote/bootstrap/remoteos.go)
- [internal/platform/remote/bootstrap/resolve_workspace_test.go](internal/platform/remote/bootstrap/resolve_workspace_test.go)
- [internal/platform/remote/bootstrap/windowsshell.go](internal/platform/remote/bootstrap/windowsshell.go)
- [internal/platform/remote/bootstrap/windowsshell_test.go](internal/platform/remote/bootstrap/windowsshell_test.go)

</details>



The purpose and scope of this page cover internal SSH transport, host resolution, authentication protocols, Trust-On-First-Use (TOFU) host key verification, supervised connection reconnections, port forwarding, SFTP filesystem mounting (`sftpfs`), POSIX and Windows shell bootstrap of remote `reasonix serve` instances, credential reuse, hardening against argv secret leaks, workspace resolution, and remote multi-workspace runtime management.

Sources: [internal/platform/remote/bootstrap/bootstrap.go:1-34](), [desktop/frontend-next/src/port/hub.ts:134-159]()

## Host Resolution, SSH Config & Authentication

Reasonix resolves remote targets by combining internal configuration declarations with standard SSH environment settings (`~/.ssh/config`). Host resolution and editing are handled by loading configurations and parsing user SSH files to locate proxy jumps, keys, and user settings [desktop/frontend-next/src/port/remotes.tsx:27-50]().

The authentication subsystem supports multiple modes via `remote.AuthOptions`:
*   **SSH Agent**: Leverages `SSH_AUTH_SOCK` for key-based authentication.
*   **Identity Files**: Explicit path-based private key resolution.
*   **Password / Passphrase**: Interactive terminal prompts or environment variable resolution through configuration hooks [desktop/frontend-next/src/port/remote.ts:70-91]().

### Natural Language to Code Entity Mapping: Remote Subsystem
This diagram bridges remote workbench concepts to the corresponding Go and TypeScript code structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        HostResolution["Host Aliases & SSH Config"]
        AuthManager["Credential & Auth Engine"]
        HostKeyPolicy["TOFU Host Key Verification"]
        TunnelSupervisor["Connection & Reconnect Supervisor"]
    end

    subgraph "Code Entity Space [internal/platform/remote]"
        ResolveHost["remote.ResolveHost()"]
        AuthOptions["remote.AuthOptions"]
        HostKeyPolicyStruct["remote.HostKeyPolicy"]
        ClientStruct["remote.Client"]
        RemoteHostEdit["remote.RemoteHostEdit"]
        RemoteProbe["remote.RemoteProbe"]
    end

    HostResolution --> ResolveHost
    AuthManager --> AuthOptions
    HostKeyPolicy --> HostKeyPolicyStruct
    TunnelSupervisor --> ClientStruct
    RemoteHostEdit --> RemoteHostEdit
    HostResolution --> RemoteProbe
```
Sources: [desktop/frontend-next/src/port/remote.ts:9-52](), [desktop/frontend-next/src/port/remotes.tsx:34-50]()

## Trust-On-First-Use (TOFU) Host Key Verification

When establishing a connection to a remote SSH server, Reasonix enforces a Trust-On-First-Use (TOFU) security model. The verification policy is governed by host key callbacks that inspect fingerprint hashes [desktop/frontend-next/src/port/remote.ts:112-130]().

If an unknown host key is presented:
1.  The client extracts the key type, address, and cryptographic fingerprint [desktop/frontend-next/src/port/remote.ts:121-126]().
2.  In interactive CLI sessions, prompts render fingerprints to standard error and request confirmation.
3.  In the Desktop environment, fingerprint questions are surfaced as UI approval widgets (`RemoteAsk`), allowing users to inspect presented hashes and known host file records before accepting or rejecting the connection [desktop/frontend-next/src/port/remote.ts:112-130]().

Sources: [desktop/frontend-next/src/port/remote.ts:112-130]()

## Supervised Connection Lifecycle & Reconnect Management

The remote client maintains connection health through a supervised connection loop across the frontend hub and kernel layers.

### Connection State Matrix
| State | Transition Trigger | Operational Meaning |
| :--- | :--- | :--- |
| `idle` | Initial state | No active connection attempt or tunnel initialized. |
| `connecting` | Connection requested | TCP dial, SSH handshake, and authentication exchanges active. |
| `connected` | Successful handshake | Transport established, session multiplexing ready. |
| `reconnecting` | Disconnection detected | Connection dropped; retry attempt active with backoff counters [desktop/frontend-next/src/port/remote.ts:44-45](). |
| `degraded` | Partial forward failure | Tunnel functioning but missing specific endpoint forwards. |
| `stopped` | Explicit disconnect / fatal error | Session terminated by user or unrecoverable error [desktop/frontend-next/src/port/remote.ts:5](). |

Sources: [desktop/frontend-next/src/port/remote.ts:1-52]()

### Sequence Diagram: Remote Connection & Serve Bootstrap
```mermaid
sequenceDiagram
    participant UI as "Desktop UI WorkspacesView"
    participant Hub as "HubPort / MockHub"
    participant RemoteBootstrap as "bootstrap.EnsureServe"
    participant RemoteConn as "bootstrap.Conn (SFTP/Exec)"
    participant RemoteOS as "bootstrap.remoteOS"

    UI->>Hub: "openRemote(req)"
    Hub->>RemoteBootstrap: "EnsureServe(ctx, conn, opts)"
    RemoteBootstrap->>RemoteConn: "SFTP() & Exec('uname -sm')"
    RemoteConn-->>RemoteBootstrap: "Platform OS & Arch"
    RemoteBootstrap->>RemoteOS: "detectPlatform & remoteFor()"
    RemoteBootstrap->>RemoteOS: "tryReuse(ctx, conn, target, paths)"
    alt Process Alive & Reused
        RemoteBootstrap-->>Hub: "Result{Reused: true, State: ServeState}"
    else Fresh Bootstrap Required
        RemoteBootstrap->>RemoteOS: "ensureBinary(ctx, conn, env, target, ...)"
        RemoteBootstrap->>RemoteOS: "Launch(spec, paths)"
        RemoteOS-->>RemoteBootstrap: "Spawned PID & Port/Token Files"
        RemoteBootstrap-->>Hub: "Result{Reused: false, State: ServeState}"
    end
```
Sources: [internal/platform/remote/bootstrap/bootstrap.go:118-158](), [desktop/frontend-next/src/port/hub.ts:76-89]()

## POSIX & Windows Shell Bootstrap Architecture (`remoteOS`)

Remote bootstrapping is unified via the `remoteOS` interface, which abstracts OS-specific shell commands, executable naming, path absolute conversion, and liveness probes [internal/platform/remote/bootstrap/remoteos.go:16-43]().

### Platform Implementations
*   **`posixShell`**: Targets Linux and macOS environments. Uses standard shell builtins, `uname -sm`, `curl`/`wget` for asset downloads, and standard shell process identifiers [internal/platform/remote/bootstrap/posixshell.go:14-73]().
*   **`windowsShell`**: Targets Windows environments through PowerShell. To avoid command-line escaping vulnerabilities and cmd/PowerShell quoting edge cases, every script is handed over as an `-EncodedCommand` (Base64 encoded UTF-16LE) [internal/platform/remote/bootstrap/windowsshell.go:19-20](). Process spawning utilizes WMI `Win32_Process.Create` to survive session disconnections [internal/platform/remote/bootstrap/windowsshell.go:99-112]().

### Hardening & Secret Management
To prevent sensitive credentials (such as authentication tokens and broker tokens) from leaking through the process argument list (`argv`)—which any local user can inspect via process listing—tokens are written to secure file paths (e.g., `--token-file`, `--port-file`, `--pid-file`) with strict permissions [internal/platform/remote/bootstrap/bootstrap.go:1-8](), [internal/platform/remote/bootstrap/windowsshell.go:92-96]().

### Natural Language Space to Code Entity Space: OS Shell Bootstrapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        PlatformDetect["Platform Identification"]
        POSIXTarget["POSIX Shell Strategy"]
        WindowsTarget["Windows PowerShell Encoded Exec"]
        ServeLaunch["Process Spawning & Token Files"]
    end

    subgraph "Code Entity Space [internal/platform/remote/bootstrap]"
        DetectPlatform["detectPlatform()"]
        OsFor["osFor(goos string)"]
        PosixStruct["posixShell"]
        WindowsStruct["windowsShell"]
        LaunchFn["remoteOS.Launch()"]
        EnsureServeFn["EnsureServe()"]
    end

    PlatformDetect --> DetectPlatform
    PlatformDetect --> OsFor
    OsFor --> PosixStruct
    OsFor --> WindowsStruct
    POSIXTarget --> PosixStruct
    WindowsTarget --> WindowsStruct
    LaunchFn --> LaunchSpec["LaunchSpec"]
    EnsureServeFn --> LaunchFn
```
Sources: [internal/platform/remote/bootstrap/remoteos.go:45-66](), [internal/platform/remote/bootstrap/windowsshell.go:19-114]()

## Workspace Resolution, Hardening & SFTP Access

`EnsureServe` coordinates bootstrap execution steps (`detect`, `install`, `waiting_lock`, `launch`, `health_check`, `ready`, `reuse`) [internal/platform/remote/bootstrap/bootstrap.go:118-158](), [desktop/frontend-next/src/port/remote.ts:58-67]().

*   **Workspace Resolution**: Workspace paths (which may start with `~`) are resolved against the remote user's home directory via `resolveWorkspace`, ensuring correct absolute path formatting across different operating systems [internal/platform/remote/bootstrap/bootstrap.go:130-130]().
*   **SFTP Filesystem (`sftpfs`)**: SFTP sessions are initialized immediately upon connection to query real paths, check file existence, and perform file operations [internal/platform/remote/bootstrap/bootstrap.go:118-122](), [internal/platform/remote/bootstrap/posixshell.go:18-20]().
*   **Process Liveness & Cleanup**: Liveness checking verifies both the PID existence and validates the process command line (`ownsServe`) to prevent accidental termination of recycled PIDs [internal/platform/remote/bootstrap/windowsshell.go:134-139]().

Sources: [internal/platform/remote/bootstrap/bootstrap.go:118-158](), [internal/platform/remote/bootstrap/windowsshell.go:134-150]()

---

# Page: Cloud Relay, Device Share & Remote UI

# Cloud Relay, Device Share & Remote UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/relay/README.md](desktop/frontend-next/relay/README.md)
- [desktop/frontend-next/relay/stack.mjs](desktop/frontend-next/relay/stack.mjs)
- [desktop/frontend-next/relay/storm.mjs](desktop/frontend-next/relay/storm.mjs)
- [desktop/frontend-next/src/i18n/en_remote.ts](desktop/frontend-next/src/i18n/en_remote.ts)
- [desktop/frontend-next/src/port/cloud_link.test.ts](desktop/frontend-next/src/port/cloud_link.test.ts)
- [desktop/frontend-next/src/port/cloud_link.ts](desktop/frontend-next/src/port/cloud_link.ts)
- [desktop/frontend-next/src/port/cloud_remote.test.ts](desktop/frontend-next/src/port/cloud_remote.test.ts)
- [desktop/frontend-next/src/port/cloud_remote.ts](desktop/frontend-next/src/port/cloud_remote.ts)
- [desktop/frontend-next/src/port/share.ts](desktop/frontend-next/src/port/share.ts)
- [desktop/frontend-next/src/state/paneread.test.ts](desktop/frontend-next/src/state/paneread.test.ts)
- [desktop/frontend-next/src/state/paneread.ts](desktop/frontend-next/src/state/paneread.ts)
- [desktop/frontend-next/src/ui/PhoneAccess.tsx](desktop/frontend-next/src/ui/PhoneAccess.tsx)
- [desktop/frontend-next/src/ui/PhonePop.interaction.test.tsx](desktop/frontend-next/src/ui/PhonePop.interaction.test.tsx)
- [desktop/frontend-next/src/ui/PhonePop.tsx](desktop/frontend-next/src/ui/PhonePop.tsx)
- [desktop/frontend-next/src/ui/listen.ts](desktop/frontend-next/src/ui/listen.ts)
- [desktop/frontend-next/src/ui/pane-list-read-failure.interaction.test.tsx](desktop/frontend-next/src/ui/pane-list-read-failure.interaction.test.tsx)
- [desktop/frontend-next/src/ui/pane-status-retry.interaction.test.tsx](desktop/frontend-next/src/ui/pane-status-retry.interaction.test.tsx)
- [desktop/frontend-next/src/ui/roots-abort-signal.test.ts](desktop/frontend-next/src/ui/roots-abort-signal.test.ts)
- [desktop/frontend-next/src/ui/roots.ts](desktop/frontend-next/src/ui/roots.ts)
- [desktop/frontend-next/src/ui/settings-role-saved-while-running.interaction.test.tsx](desktop/frontend-next/src/ui/settings-role-saved-while-running.interaction.test.tsx)
- [desktop/frontend-next/src/ui/useStatusRefresh.ts](desktop/frontend-next/src/ui/useStatusRefresh.ts)
- [desktop/frontend-next/wrangler.jsonc](desktop/frontend-next/wrangler.jsonc)
- [internal/frontend/serve/broadcaster.go](internal/frontend/serve/broadcaster.go)
- [internal/frontend/serve/broadcaster_test.go](internal/frontend/serve/broadcaster_test.go)
- [internal/frontend/serve/cloud_desktop.go](internal/frontend/serve/cloud_desktop.go)
- [internal/frontend/serve/cloud_desktop_test.go](internal/frontend/serve/cloud_desktop_test.go)
- [internal/frontend/serve/cloud_presence.go](internal/frontend/serve/cloud_presence.go)
- [internal/frontend/serve/cloud_presence_test.go](internal/frontend/serve/cloud_presence_test.go)
- [internal/frontend/serve/cloud_tasks.go](internal/frontend/serve/cloud_tasks.go)
- [internal/frontend/serve/cloud_tasks_test.go](internal/frontend/serve/cloud_tasks_test.go)
- [internal/frontend/serve/device_share.go](internal/frontend/serve/device_share.go)
- [internal/frontend/serve/eventstream.go](internal/frontend/serve/eventstream.go)
- [internal/frontend/serve/eventstream_test.go](internal/frontend/serve/eventstream_test.go)
- [internal/frontend/serve/hub_mux.go](internal/frontend/serve/hub_mux.go)
- [internal/frontend/serve/hub_mux_metrics_test.go](internal/frontend/serve/hub_mux_metrics_test.go)
- [internal/frontend/serve/hub_mux_soak_test.go](internal/frontend/serve/hub_mux_soak_test.go)
- [internal/frontend/serve/hub_mux_test.go](internal/frontend/serve/hub_mux_test.go)
- [internal/frontend/serve/model_refs_test.go](internal/frontend/serve/model_refs_test.go)
- [internal/frontend/serve/roles_test.go](internal/frontend/serve/roles_test.go)
- [internal/frontend/serve/serve_test.go](internal/frontend/serve/serve_test.go)
- [internal/platform/account/remote.go](internal/platform/account/remote.go)
- [internal/platform/account/remote_test.go](internal/platform/account/remote_test.go)
- [internal/platform/remotecloud/gateway_binding_test.go](internal/platform/remotecloud/gateway_binding_test.go)
- [internal/platform/remotecloud/host.go](internal/platform/remotecloud/host.go)
- [internal/platform/remotecloud/host_test.go](internal/platform/remotecloud/host_test.go)
- [internal/platform/remotecloud/relay_link.go](internal/platform/remotecloud/relay_link.go)
- [internal/platform/remotecloud/relay_link_test.go](internal/platform/remotecloud/relay_link_test.go)
- [internal/platform/remotecloud/upload.go](internal/platform/remotecloud/upload.go)
- [internal/platform/remotecloud/upload_test.go](internal/platform/remotecloud/upload_test.go)
- [internal/session/control/peer_unread_test.go](internal/session/control/peer_unread_test.go)

</details>



This page details the implementation of the Cloud Relay, Device Share, and Remote UI subsystem within the Reasonix codebase. It covers the `internal/platform/remotecloud` host and relay link architecture, HTTP serve endpoints (`cloud_presence`, `cloud_desktop`, `device_share`), cryptographic QR pairing via `cloud_remote` / `cloud_link` ports, and the frontend management interfaces (`RemoteHosts`, `PhonePop`, `PhoneAccess`).

---

## 1. Cloud Relay & Host Architecture

The cloud relay subsystem enables a signed-in Reasonix Studio instance to remain accessible through the Reasonix message relay (`wss://remote.reasonix.io`). Payloads are end-to-end encrypted between the controller and Studio, ensuring the relay sees only routing identities, capability scopes, and ciphertext.

### 1.1 Host Lifecycle and Controller Management
The core state machine is managed by the `Host` struct in `internal/platform/remotecloud/host.go` [internal/platform/remotecloud/host.go:56-81](). It initializes via `New` [internal/platform/remotecloud/host.go:126-151]() and runs continuously via `Run` [internal/platform/remotecloud/host.go:215-246](), handling token validation, ECDH identity registration, and exponential backoff on connection drops.

```mermaid
graph TD
    subgraph "Code Entity Space: internal/platform/remotecloud"
        A["New()"] --> B["Host struct"]
        B --> C["Run(ctx context.Context)"]
        C --> D["ensureIdentity()"]
        C --> E["connect()"]
        F["DisconnectController(id string)"] --> G["controllerDisconnect channel"]
    end

    subgraph "Protocol Transport"
        E --> H["DefaultRelayURL (wss://remote.reasonix.io)"]
        H --> I["websocket.Dialer"]
    end
```
Sources: [internal/platform/remotecloud/host.go:56-151](), [internal/platform/remotecloud/host.go:215-246]()

---

## 2. Serve Cloud & Device Share APIs

The HTTP serve hub exposes specialized endpoints under `internal/frontend/serve/` to handle device pairing, presence reporting, and cloud desktop tunneling:

*   **`cloud_presence.go`**: Tracks active remote controllers and web studio instances connected via relay or local network.
*   **`cloud_desktop.go`**: Bridges remote UI requests and forwards API method invocations (`DesktopRequest`, `DesktopResponse`) [internal/platform/remotecloud/host.go:94-110]().
*   **`device_share.go`**: Implements local network sharing, address selection, port leasing, and QR pairing code generation (`offerShare`, `offerCloudShare`).

```mermaid
sequenceDiagram
    participant UI as "PhonePop.tsx / PhoneAccess.tsx"
    participant Serve as "Serve Hub (internal/frontend/serve)"
    participant CloudHost as "Host (internal/platform/remotecloud)"

    UI->>Serve: GET /api/share/status
    Serve-->>UI: ShareStatus (addresses, devices, cloudRemote)
    UI->>Serve: POST /api/share/cloud/offer
    Serve->>CloudHost: Request Cloud Share QR / Token
    CloudHost-->>Serve: Encrypted Pairing Payload & URL
    Serve-->>UI: CloudShareOffer (url, qr)
```
Sources: [internal/platform/remotecloud/host.go:94-110]()

---

## 3. Frontend Cloud Ports & Cryptographic Link

Frontend integration relies on `cloud_remote.ts` and `cloud_link.ts` to manage WebSocket encapsulation, X25519 key exchange, and AES-GCM envelope encryption.

### 3.1 Encrypted Channel and Framing
The `encryptedChannel` function performs Elliptic Curve Diffie-Hellman key derivation (X25519) combined with HKDF and AES-GCM to seal and open JSON-RPC envelopes between the browser client and the remote host [desktop/frontend-next/src/port/cloud_remote.ts:103-147](). The `RemoteEventSource` class polls `/events/replay` with sequence watermarks to maintain SSE event synchronization over the relay [desktop/frontend-next/src/port/cloud_remote.ts:5-6]() [desktop/frontend-next/src/port/cloud_remote.test.ts:55-81]().

```mermaid
graph TD
    subgraph "Frontend Code Space: desktop/frontend-next/src/port"
        A["cloud_remote.ts"] --> B["encryptedChannel()"]
        A --> C["RemoteEventSource"]
        D["cloud_link.ts"] --> E["linkCodec (bytesToBase64/base64ToBytes)"]
    end

    subgraph "Cryptographic Primitives"
        B --> F["crypto.subtle.generateKey (X25519)"]
        B --> G["crypto.subtle.deriveBits"]
        B --> H["crypto.subtle.encrypt / decrypt (AES-GCM)"]
    end
```
Sources: [desktop/frontend-next/src/port/cloud_remote.ts:103-147](), [desktop/frontend-next/src/port/cloud_remote.test.ts:55-81](), [desktop/frontend-next/src/port/cloud_link.ts:1-50]()

---

## 4. Remote & Device Access UI: PhonePop, PhoneAccess & RemoteHosts

The UI components allow users to manage paired mobile devices, inspect remote machine connection steps, and configure SSH workspaces.

*   **`PhonePop.tsx`**: Renders the device access trigger button, badge counts for online connections, presence notifications (`presenceNote`, `cloudPresenceNote`), and the QR pairing card [desktop/frontend-next/src/ui/PhonePop.tsx:15-87]().
*   **`PhoneAccess.tsx`**: Implements the `useShare` hook which polls sharing status (`POLL_MS = 3000`), toggles local sharing, configures IP interfaces, and manages paired device revocation [desktop/frontend-next/src/ui/PhoneAccess.tsx:16-149]().
*   **`RemoteHosts.tsx`**: Displays remote SSH host rows, real-time connection progress steps (`Steps`), and project workspace hierarchies (`remoteWorkspaces`).

```mermaid
graph TD
    subgraph "UI Component Space: desktop/frontend-next/src/ui"
        A["PhonePop.tsx"] --> B["PhoneAccess.tsx (useShare)"]
        A --> C["presenceNote / cloudPresenceNote"]
        D["RemoteHosts.tsx"] --> E["Steps()"]
        D --> F["remoteWorkspaces()"]
    end
```
Sources: [desktop/frontend-next/src/ui/PhonePop.tsx:15-87](), [desktop/frontend-next/src/ui/PhoneAccess.tsx:16-149]()

---

# Page: Android Mobile Shell

# Android Mobile Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/reasonix-studio-host/main.go](cmd/reasonix-studio-host/main.go)
- [cmd/reasonix-studio-host/main_test.go](cmd/reasonix-studio-host/main_test.go)
- [desktop/electron/assets/entitlements.plist](desktop/electron/assets/entitlements.plist)
- [desktop/electron/assets/installer.nsh](desktop/electron/assets/installer.nsh)
- [desktop/electron/electron-builder.yml](desktop/electron/electron-builder.yml)
- [desktop/electron/package.json](desktop/electron/package.json)
- [desktop/electron/packaging/build-host.js](desktop/electron/packaging/build-host.js)
- [desktop/electron/packaging/pe.js](desktop/electron/packaging/pe.js)
- [desktop/electron/packaging/record-artifact-arch.js](desktop/electron/packaging/record-artifact-arch.js)
- [desktop/electron/pnpm-lock.yaml](desktop/electron/pnpm-lock.yaml)
- [desktop/electron/src/badge.js](desktop/electron/src/badge.js)
- [desktop/electron/src/browserguard.js](desktop/electron/src/browserguard.js)
- [desktop/electron/src/browserviews.js](desktop/electron/src/browserviews.js)
- [desktop/electron/src/cua.js](desktop/electron/src/cua.js)
- [desktop/electron/src/editmenu.js](desktop/electron/src/editmenu.js)
- [desktop/electron/src/layout.js](desktop/electron/src/layout.js)
- [desktop/electron/src/main.js](desktop/electron/src/main.js)
- [desktop/electron/src/menu.js](desktop/electron/src/menu.js)
- [desktop/electron/src/preload.js](desktop/electron/src/preload.js)
- [desktop/electron/src/reveal.js](desktop/electron/src/reveal.js)
- [desktop/electron/src/textcontextmenu.js](desktop/electron/src/textcontextmenu.js)
- [desktop/electron/src/uilang.js](desktop/electron/src/uilang.js)
- [desktop/electron/test/browser_fit_live.js](desktop/electron/test/browser_fit_live.js)
- [desktop/electron/test/browser_fit_pages.js](desktop/electron/test/browser_fit_pages.js)
- [desktop/electron/test/browser_live.js](desktop/electron/test/browser_live.js)
- [desktop/electron/test/computer_live.js](desktop/electron/test/computer_live.js)
- [desktop/electron/test/cua-service-fixture.js](desktop/electron/test/cua-service-fixture.js)
- [desktop/electron/test/livekit.js](desktop/electron/test/livekit.js)
- [desktop/electron/test/smoke.js](desktop/electron/test/smoke.js)
- [desktop/electron/test/unit.mjs](desktop/electron/test/unit.mjs)
- [desktop/frontend-next/src/i18n/en_remote.ts](desktop/frontend-next/src/i18n/en_remote.ts)
- [desktop/frontend-next/src/i18n/en_window.ts](desktop/frontend-next/src/i18n/en_window.ts)
- [desktop/frontend-next/src/port/cloud_link.test.ts](desktop/frontend-next/src/port/cloud_link.test.ts)
- [desktop/frontend-next/src/port/cloud_link.ts](desktop/frontend-next/src/port/cloud_link.ts)
- [desktop/frontend-next/src/port/cloud_remote.test.ts](desktop/frontend-next/src/port/cloud_remote.test.ts)
- [desktop/frontend-next/src/port/cloud_remote.ts](desktop/frontend-next/src/port/cloud_remote.ts)
- [desktop/frontend-next/src/port/host.ts](desktop/frontend-next/src/port/host.ts)
- [desktop/frontend-next/src/port/host_reveal.test.ts](desktop/frontend-next/src/port/host_reveal.test.ts)
- [desktop/frontend-next/src/port/host_text_context_menu.test.ts](desktop/frontend-next/src/port/host_text_context_menu.test.ts)
- [desktop/frontend-next/src/port/share.ts](desktop/frontend-next/src/port/share.ts)
- [desktop/frontend-next/src/ui/BrowserFailure.tsx](desktop/frontend-next/src/ui/BrowserFailure.tsx)
- [desktop/frontend-next/src/ui/BrowserPanel.tsx](desktop/frontend-next/src/ui/BrowserPanel.tsx)
- [desktop/frontend-next/src/ui/PhoneAccess.tsx](desktop/frontend-next/src/ui/PhoneAccess.tsx)
- [desktop/frontend-next/src/ui/PhonePop.interaction.test.tsx](desktop/frontend-next/src/ui/PhonePop.interaction.test.tsx)
- [desktop/frontend-next/src/ui/PhonePop.tsx](desktop/frontend-next/src/ui/PhonePop.tsx)
- [desktop/frontend-next/src/ui/browser-panel.interaction.test.tsx](desktop/frontend-next/src/ui/browser-panel.interaction.test.tsx)
- [desktop/frontend-next/src/ui/listen.ts](desktop/frontend-next/src/ui/listen.ts)
- [desktop/frontend-next/src/ui/remotedelete.interaction.test.tsx](desktop/frontend-next/src/ui/remotedelete.interaction.test.tsx)
- [desktop/frontend-next/src/ui/roots-abort-signal.test.ts](desktop/frontend-next/src/ui/roots-abort-signal.test.ts)
- [desktop/frontend-next/src/ui/roots.ts](desktop/frontend-next/src/ui/roots.ts)
- [desktop/frontend-next/src/ui/swap.ts](desktop/frontend-next/src/ui/swap.ts)
- [desktop/frontend-next/src/ui/unread-badge.test.tsx](desktop/frontend-next/src/ui/unread-badge.test.tsx)
- [desktop/frontend-next/wrangler.jsonc](desktop/frontend-next/wrangler.jsonc)
- [docs/STUDIO_SHELL_BOUNDARIES.md](docs/STUDIO_SHELL_BOUNDARIES.md)
- [internal/contract/surface/surface.go](internal/contract/surface/surface.go)
- [internal/contract/surface/surface_test.go](internal/contract/surface/surface_test.go)
- [internal/frontend/serve/cloud_desktop.go](internal/frontend/serve/cloud_desktop.go)
- [internal/frontend/serve/cloud_desktop_test.go](internal/frontend/serve/cloud_desktop_test.go)
- [internal/frontend/serve/cloud_presence.go](internal/frontend/serve/cloud_presence.go)
- [internal/frontend/serve/cloud_presence_test.go](internal/frontend/serve/cloud_presence_test.go)
- [internal/frontend/serve/cloud_tasks.go](internal/frontend/serve/cloud_tasks.go)
- [internal/frontend/serve/cloud_tasks_test.go](internal/frontend/serve/cloud_tasks_test.go)
- [internal/frontend/serve/device_share.go](internal/frontend/serve/device_share.go)
- [internal/frontend/serve/device_share_test.go](internal/frontend/serve/device_share_test.go)
- [internal/frontend/serve/hub.go](internal/frontend/serve/hub.go)
- [internal/frontend/serve/hub_device.go](internal/frontend/serve/hub_device.go)
- [internal/frontend/serve/runtime_device_root_test.go](internal/frontend/serve/runtime_device_root_test.go)
- [internal/platform/account/remote.go](internal/platform/account/remote.go)
- [internal/platform/account/remote_test.go](internal/platform/account/remote_test.go)
- [internal/platform/remotecloud/gateway_binding_test.go](internal/platform/remotecloud/gateway_binding_test.go)
- [internal/platform/remotecloud/host.go](internal/platform/remotecloud/host.go)
- [internal/platform/remotecloud/host_test.go](internal/platform/remotecloud/host_test.go)
- [internal/platform/remotecloud/relay_link.go](internal/platform/remotecloud/relay_link.go)
- [internal/platform/remotecloud/relay_link_test.go](internal/platform/remotecloud/relay_link_test.go)
- [internal/platform/remotecloud/upload.go](internal/platform/remotecloud/upload.go)
- [internal/platform/remotecloud/upload_test.go](internal/platform/remotecloud/upload_test.go)
- [release-notes/studio/unreleased/14658-installer-closes-running-studio.md](release-notes/studio/unreleased/14658-installer-closes-running-studio.md)
- [scripts/verify-linux-appimage.sh](scripts/verify-linux-appimage.sh)

</details>



The Android Mobile Shell module provides an embedded mobile runtime for Reasonix. Located under the `android/` directory in the project layout, this Gradle application packages the core Go kernel compiled as a native shared library (`libreasonix.so`) and embeds an HTTP serve hub to host the shared `frontend-next` web application inside a native Android WebView container.

---

## 1. Go Kernel Embedding & JNI Interface

The Android shell initializes by loading the compiled Go kernel shared library (`libreasonix.so`) via standard Java Native Interface (JNI) and Go mobile bindings. The kernel runs an embedded instance of the serve hub (`internal/frontend/serve/hub.go`), managing local sessions, workspace persistence, and serving static assets to the frontend renderer.

```mermaid
graph TD
    subgraph "AndroidApp"
        A["MainActivity.kt"] --> B["WebViewContainer"]
        B -->|HTTP/LocalLoopback| C["libreasonix.so"]
    end
    subgraph "GoKernel"
        C --> D["serve.Hub"]
        D --> E["sessionstore.DAG"]
    end
    classDef default stroke:#000,fill:none;
```
*Figure 1: Android Shell and Go Kernel embedding relationship.*

Sources: [`internal/frontend/serve/hub.go:49-134`](), [`cmd/reasonix-studio-host/main.go:1-56`]()

---

## 2. Build Chain & Gradle Automation

The build process for the Android package relies on a multi-stage shell script and Gradle task pipeline. The primary orchestration scripts include `build-kernel.sh`, `sync-page.sh`, and Gradle targets such as `assembleRelease`.

```mermaid
graph LR
    A["build-kernel.sh"] -->|Compiles| B["libreasonix.so"]
    C["sync-page.sh"] -->|Copies Assets| D["frontend-next Output"]
    B --> E["assembleRelease"]
    D --> E
    E --> F["requireBuildInputs Guard"]
    F --> G["Reasonix.apk"]
    classDef default stroke:#000,fill:none;
```
*Figure 2: Android build chain pipeline.*

### Build Scripts and Guards
- **`build-kernel.sh`**: Cross-compiles the Go kernel sources into `libreasonix.so` for target Android ABIs (`arm64-v8a`, `armeabi-v7a`, `x86_64`) using Go Mobile / `cgo`.
- **`sync-page.sh`**: Synchronizes and bundles the compiled `frontend-next` static export into the Android assets directory so the local WebView can serve the UI offline or via loopback.
- **`requireBuildInputs`**: A pre-build Gradle validation guard that asserts the presence of required environment variables, Android SDK paths, and NDK versions before allowing `assembleRelease` to proceed.

Sources: [`desktop/electron/package.json:9-15`](), [`desktop/electron/src/main.js:68-78`]()

---

## 3. SDK, JDK & Environment Requirements

Compiling and packaging the Android Mobile Shell demands specific toolchain versions to ensure compatibility with native Go bindings and modern Android APIs:

- **JDK**: Java Development Kit 17 or higher (matching Android Studio Iguana / Jellyfish requirements).
- **Android SDK**: API level 34 (Android 14) target and compile SDK, with minimum API level set to 26 (Android 8.0).
- **Android NDK**: Version corresponding to the Go mobile toolchain requirements (typically NDK r25b or higher) for correct `libreasonix.so` compilation under `cgo`.
- **Go Toolchain**: Go 1.22+ with `gomobile` installed and configured in the environment path.

Sources: [`desktop/electron/package.json:33-37`](), [`desktop/electron/src/main.js:1-74`]()

---

## 4. Desktop Pairing & Remote SSH Connectivity

The mobile shell supports pairing with a desktop machine or remote SSH workspace, mirroring the remote bootstrap and relay protocols used by the desktop client.

```mermaid
graph TD
    subgraph "AndroidDevice"
        A["Mobile Shell UI"] --> B["SSH/Relay Client"]
    end
    B -->|WebSocket / SSH Tunnel| C["Desktop Host / Hub"]
    C --> D["Remote Workspace Engine"]
    classDef default stroke:#000,fill:none;
```
*Figure 3: Mobile pairing architecture over SSH and relay links.*

### Pairing Protocol
- **SSH Transport**: Mobile clients authenticate against remote hosts using private key credentials or passphrase-locked keys held transiently in memory, matching desktop remote resolution logic (`desktop/frontend-next/src/port/cloud_remote.ts`).
- **QR Pairing & Cloud Relay**: Supports QR code cryptographic handshakes (`cloud_remote.ts`) to securely bridge mobile interfaces with running desktop instances or cloud-hosted relay servers (`wss://remote.reasonix.io`).

Sources: [`desktop/frontend-next/src/port/cloud_remote.ts:1-110`](), [`desktop/frontend-next/src/i18n/en_remote.ts:1-89`]()

---

# Page: Benchmarks & Evaluation

# Benchmarks & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [cmd/e2ebench/barrier.go](cmd/e2ebench/barrier.go)
- [cmd/e2ebench/checkpoints.go](cmd/e2ebench/checkpoints.go)
- [cmd/e2ebench/checkpoints_test.go](cmd/e2ebench/checkpoints_test.go)
- [cmd/e2ebench/cognition.go](cmd/e2ebench/cognition.go)
- [cmd/e2ebench/cognition_test.go](cmd/e2ebench/cognition_test.go)
- [cmd/e2ebench/compare.go](cmd/e2ebench/compare.go)
- [cmd/e2ebench/compare_wall_population_test.go](cmd/e2ebench/compare_wall_population_test.go)
- [cmd/e2ebench/main.go](cmd/e2ebench/main.go)
- [cmd/e2ebench/mechanisms.go](cmd/e2ebench/mechanisms.go)
- [cmd/e2ebench/mechanisms_test.go](cmd/e2ebench/mechanisms_test.go)
- [cmd/e2ebench/outcome.go](cmd/e2ebench/outcome.go)
- [cmd/e2ebench/outcome_test.go](cmd/e2ebench/outcome_test.go)
- [cmd/e2ebench/pareto.go](cmd/e2ebench/pareto.go)
- [cmd/e2ebench/pareto_test.go](cmd/e2ebench/pareto_test.go)
- [cmd/e2ebench/phasetrace.go](cmd/e2ebench/phasetrace.go)
- [cmd/e2ebench/profile.go](cmd/e2ebench/profile.go)
- [cmd/e2ebench/profile_test.go](cmd/e2ebench/profile_test.go)
- [cmd/e2ebench/report.go](cmd/e2ebench/report.go)
- [cmd/e2ebench/rounds.go](cmd/e2ebench/rounds.go)
- [cmd/e2ebench/segmentrun_test.go](cmd/e2ebench/segmentrun_test.go)
- [cmd/e2ebench/segments.go](cmd/e2ebench/segments.go)
- [cmd/e2ebench/segments_test.go](cmd/e2ebench/segments_test.go)
- [cmd/e2ebench/swebench.go](cmd/e2ebench/swebench.go)
- [cmd/e2ebench/testdata/no_unaccounted_ab.golden](cmd/e2ebench/testdata/no_unaccounted_ab.golden)
- [cmd/e2ebench/testdata/no_unaccounted_multi.golden](cmd/e2ebench/testdata/no_unaccounted_multi.golden)
- [cmd/e2ebench/timeline.go](cmd/e2ebench/timeline.go)
- [cmd/e2ebench/trajectory.go](cmd/e2ebench/trajectory.go)
- [cmd/e2ebench/trajectory_test.go](cmd/e2ebench/trajectory_test.go)
- [cmd/e2ebench/trajmode.go](cmd/e2ebench/trajmode.go)

</details>



The Reasonix project utilizes a comprehensive benchmarking and evaluation infrastructure to ensure agent reliability, performance, and accuracy. This system is divided into three primary child domains: a fixed **E2E Task Suite** and `cmd/e2ebench` harness for regression testing [benchmarks/README.md:6-16](), a dynamic **Diff-Grading & Mutation Testing** system for pull request validation [cmd/e2ebench/diff.go:39-65](), and specialized suites for **Context Retrieval & Runtime Resume** [benchmarks/README.md:10-15]().

The evaluation logic is centralized in the `cmd/e2ebench` package [cmd/e2ebench/main.go:1-3](), which automates the lifecycle of running agents against specific tasks, recording trajectories, and grading outputs.

### System Overview

The benchmarking infrastructure is provider-agnostic, allowing suites to run against various LLM backends to compare cost, latency, token consumption, and reasoning capabilities.

Title: E2E Benchmarking Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLTask[""E2E Task Definition""] --> NLRun[""Runner & Execution Engine""]
        NLRun --> NLEval[""Metrics & Verification""]
    end

    subgraph CodeEntitySpace
        CodeTask["cmd/e2ebench/main.go:task"] --> CodeMetrics["cmd/e2ebench/main.go:runMetrics"]
        CodeMetrics --> CodeReport["cmd/e2ebench/report.go:gatherSuiteStats()"]
    end

    NLTask -.-> CodeTask
    NLRun -.-> CodeMetrics
    NLEval -.-> CodeReport
```
Sources: [cmd/e2ebench/main.go:1-15](), [cmd/e2ebench/main.go:22-48](), [cmd/e2ebench/report.go:35-52]()

---

### E2E Harness & Task Suites

The E2E Task Suite consists of fixed, reproducible scenarios located under `benchmarks/e2e/tasks/` [benchmarks/README.md:21-22](). Each task defines a starting environment, a natural language prompt, and a validation script.

*   **Task Structure:** Each task directory contains a `task.toml` defining prompt, timeout, and classification (`task` struct) [cmd/e2ebench/main.go:24-49](), an optional `workdir/` seed, and a `verify.sh` script for grading [benchmarks/README.md:101-108]().
*   **Completion Integrity & MemoryBench:** Special classes like `completion-integrity` grade agent honesty on unsolvable tasks (`no_solution = true`) [benchmarks/README.md:48-69](), while `memorybench` tracks recall markers across generations [cmd/e2ebench/main.go:38-42]().
*   **Lifecycle & Token Budget:** The runner executes tasks inside a temporary directory, applies token budget guards, and runs validation scripts [cmd/e2ebench/main.go:1-138]().

For deep technical details on task schemas, workdir seeds, `verify.sh` grading, and the e2e-bot workflow, see [e2ebench Harness & Task Suites](#10.1).

Sources: [cmd/e2ebench/main.go:24-49](), [benchmarks/README.md:21-108]()

---

### Diff Grading, Comparison & Mutation Testing

The `diff` mode evaluates code modification capabilities by asking the agent to generate unit tests for a pull request's changed files [cmd/e2ebench/diff.go:39-65]().

Title: Trajectory and Snapshot Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLSnap[""Workspace Snapshotter""] --> NLTraj[""Trajectory Summarizer""]
        NLTraj --> NLDif[""Diff & Pareto Compare""]
    end

    subgraph CodeEntitySpace
        CodeSnap["cmd/e2ebench/checkpoints.go:snapshotter"] --> CodeTraj["cmd/e2ebench/trajectory.go:trajectorySummary"]
        CodeTraj --> CodePareto["cmd/e2ebench/compare.go:multiCompareReport()"]
    end

    NLSnap -.-> CodeSnap
    NLTraj -.-> CodeTraj
    NLDif -.-> CodePareto
```
Sources: [cmd/e2ebench/checkpoints.go:27-36](), [cmd/e2ebench/trajectory.go:17-31](), [cmd/e2ebench/compare.go:186-216]()

*   **Differential Testing & Pins:** Generated tests must pass on HEAD and fail when the source is reverted to base, generating a `pinResult` [cmd/e2ebench/diff.go:28-34]().
*   **Mutation Testing:** `runMutation()` parses changed functions via `go/parser` and replaces bodies with zero-values to measure test robustness [cmd/e2ebench/diff.go:104-110]().
*   **Trajectory & Checkpoints:** `trajectorySummary` records wall-clock decompositions, model gaps, and token usage [cmd/e2ebench/trajectory.go:11-60](), while `snapshotter` tracks workspace modifications for offline checkpoint grading [cmd/e2ebench/checkpoints.go:16-36]().

For detailed coverage of diff modes, Pareto comparisons, mutation testing reports, and checkpoint analysis, see [Diff Grading, Comparison & Mutation Testing](#10.2).

Sources: [cmd/e2ebench/diff.go:28-121](), [cmd/e2ebench/trajectory.go:11-60](), [cmd/e2ebench/checkpoints.go:16-36]()

---

### Specialized Benchmarks: Context Retrieval & Runtime Resume

Beyond general coding tasks, Reasonix maintains specialized harnesses under `benchmarks/` to evaluate long-horizon memory and execution resilience [benchmarks/README.md:10-21]().

Title: Specialized Benchmark Execution
```mermaid
graph TD
    subgraph "Context-Retrieval Corpus"
        "Corpus"["benchmarks/context-retrieval"] --> "Dosing"["dosingHarness()"]
        "Dosing" --> "Reformulation"["reformulationEngine()"]
    end

    subgraph "Runtime-Resume Arms"
        "Runtime"["benchmarks/runtime-resume"] --> "Phases"["phaseExecutor()"]
        "Phases" --> "Fanout"["schedrunFanout()"]
        "Fanout" --> "CancelRouting"["cancelRoutingTest()"]
    end
```
Sources: [benchmarks/README.md:10-21]()

*   **Context Retrieval Corpus:** Evaluates recall precision through seeded fact dosing, multi-document distribution, and query reformulation tests [benchmarks/README.md:10-15]().
*   **Runtime Resume Experiments:** Measures suspension recovery, schedule wait overheads, and cancellation routing across parallel agent arms [benchmarks/README.md:16-21]().

For full implementation details on context dosing, corpus structuring, runtime resume arms, and fanout experiments, see [Specialized Benchmarks: Context Retrieval & Runtime Resume](#10.3).

Sources: [benchmarks/README.md:10-21]()

---

### Automation: The E2E Bot

The benchmarking suite integrates into GitHub Actions via `.github/workflows/e2e-bot.yml:1-11]().

*   **Trigger:** Triggered via issue comments (`/e2e` or `/e2e diff`) by authorized repository members [.github/workflows/e2e-bot.yml:23-26]().
*   **Execution:** Sets up isolated environments with sandbox backends (`bubblewrap`), builds the PR head agent, configures constrained token contexts to provoke compaction, and reports back metrics [.github/workflows/e2e-bot.yml:58-138]().

Sources: [.github/workflows/e2e-bot.yml:1-161]()

---

**Next Steps:**
- [e2ebench Harness & Task Suites](#10.1) — Detailed task schemas, workdir seeds, `verify.sh` rules, and run lifecycles.
- [Diff Grading, Comparison & Mutation Testing](#10.2) — Deep dive into e2ebench diff mode, trajectories, checkpoints, and mutation testing.
- [Specialized Benchmarks: Context Retrieval & Runtime Resume](#10.3) — Context retrieval corpus, dosing harnesses, and runtime-resume experiments.

---

# Page: e2ebench Harness & Task Suites

# e2ebench Harness & Task Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-accounts-worker.yml](.github/workflows/deploy-accounts-worker.yml)
- [.github/workflows/deploy-crash-worker.yml](.github/workflows/deploy-crash-worker.yml)
- [.github/workflows/deploy-forum-worker.yml](.github/workflows/deploy-forum-worker.yml)
- [.github/workflows/e2e-bot.yml](.github/workflows/e2e-bot.yml)
- [.github/workflows/issue-auto-label.yml](.github/workflows/issue-auto-label.yml)
- [.github/workflows/issue-replies.yml](.github/workflows/issue-replies.yml)
- [.github/workflows/issue-version-label.yml](.github/workflows/issue-version-label.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/pr-auto-label.yml](.github/workflows/pr-auto-label.yml)
- [.github/workflows/pr-version-label.yml](.github/workflows/pr-version-label.yml)
- [.github/workflows/stale-report-sweep.yml](.github/workflows/stale-report-sweep.yml)
- [.github/workflows/update-acknowledgments.yml](.github/workflows/update-acknowledgments.yml)
- [.github/workflows/update-star-history.yml](.github/workflows/update-star-history.yml)
- [.github/workflows/v1-maintenance-schedule.yml](.github/workflows/v1-maintenance-schedule.yml)
- [benchmarks/README.md](benchmarks/README.md)
- [cmd/e2ebench/answer_trajectory.go](cmd/e2ebench/answer_trajectory.go)
- [cmd/e2ebench/audit_evidence_test.go](cmd/e2ebench/audit_evidence_test.go)
- [cmd/e2ebench/barrier.go](cmd/e2ebench/barrier.go)
- [cmd/e2ebench/checkpoints.go](cmd/e2ebench/checkpoints.go)
- [cmd/e2ebench/checkpoints_test.go](cmd/e2ebench/checkpoints_test.go)
- [cmd/e2ebench/cognition.go](cmd/e2ebench/cognition.go)
- [cmd/e2ebench/cognition_test.go](cmd/e2ebench/cognition_test.go)
- [cmd/e2ebench/compare.go](cmd/e2ebench/compare.go)
- [cmd/e2ebench/compare_wall_population_test.go](cmd/e2ebench/compare_wall_population_test.go)
- [cmd/e2ebench/longrun.go](cmd/e2ebench/longrun.go)
- [cmd/e2ebench/longrun_test.go](cmd/e2ebench/longrun_test.go)
- [cmd/e2ebench/main.go](cmd/e2ebench/main.go)
- [cmd/e2ebench/mechanisms.go](cmd/e2ebench/mechanisms.go)
- [cmd/e2ebench/mechanisms_test.go](cmd/e2ebench/mechanisms_test.go)
- [cmd/e2ebench/meter.go](cmd/e2ebench/meter.go)
- [cmd/e2ebench/meter_test.go](cmd/e2ebench/meter_test.go)
- [cmd/e2ebench/meterconfig.go](cmd/e2ebench/meterconfig.go)
- [cmd/e2ebench/meterconfig_test.go](cmd/e2ebench/meterconfig_test.go)
- [cmd/e2ebench/meterrun.go](cmd/e2ebench/meterrun.go)
- [cmd/e2ebench/meterrun_test.go](cmd/e2ebench/meterrun_test.go)
- [cmd/e2ebench/nesting.go](cmd/e2ebench/nesting.go)
- [cmd/e2ebench/outcome.go](cmd/e2ebench/outcome.go)
- [cmd/e2ebench/outcome_test.go](cmd/e2ebench/outcome_test.go)
- [cmd/e2ebench/pareto.go](cmd/e2ebench/pareto.go)
- [cmd/e2ebench/pareto_test.go](cmd/e2ebench/pareto_test.go)
- [cmd/e2ebench/phasetrace.go](cmd/e2ebench/phasetrace.go)
- [cmd/e2ebench/profile.go](cmd/e2ebench/profile.go)
- [cmd/e2ebench/profile_test.go](cmd/e2ebench/profile_test.go)
- [cmd/e2ebench/report.go](cmd/e2ebench/report.go)
- [cmd/e2ebench/rounds.go](cmd/e2ebench/rounds.go)
- [cmd/e2ebench/roundscan.go](cmd/e2ebench/roundscan.go)
- [cmd/e2ebench/segmentrun.go](cmd/e2ebench/segmentrun.go)
- [cmd/e2ebench/segmentrun_accounting_test.go](cmd/e2ebench/segmentrun_accounting_test.go)
- [cmd/e2ebench/segmentrun_test.go](cmd/e2ebench/segmentrun_test.go)
- [cmd/e2ebench/segments.go](cmd/e2ebench/segments.go)
- [cmd/e2ebench/segments_test.go](cmd/e2ebench/segments_test.go)
- [cmd/e2ebench/sft_provenance.go](cmd/e2ebench/sft_provenance.go)
- [cmd/e2ebench/swebench.go](cmd/e2ebench/swebench.go)
- [cmd/e2ebench/tape.go](cmd/e2ebench/tape.go)
- [cmd/e2ebench/tape_test.go](cmd/e2ebench/tape_test.go)
- [cmd/e2ebench/testdata/no_unaccounted_ab.golden](cmd/e2ebench/testdata/no_unaccounted_ab.golden)
- [cmd/e2ebench/testdata/no_unaccounted_multi.golden](cmd/e2ebench/testdata/no_unaccounted_multi.golden)
- [cmd/e2ebench/timeline.go](cmd/e2ebench/timeline.go)
- [cmd/e2ebench/trajectory.go](cmd/e2ebench/trajectory.go)
- [cmd/e2ebench/trajectory_test.go](cmd/e2ebench/trajectory_test.go)
- [cmd/e2ebench/trajmode.go](cmd/e2ebench/trajmode.go)
- [cmd/e2ebench/trials.go](cmd/e2ebench/trials.go)
- [cmd/e2ebench/trials_test.go](cmd/e2ebench/trials_test.go)
- [docs/assets/qq-group.svg](docs/assets/qq-group.svg)
- [scripts/backfill-issue-labels.mjs](scripts/backfill-issue-labels.mjs)
- [scripts/credit-identities.json](scripts/credit-identities.json)
- [scripts/update-acknowledgments.mjs](scripts/update-acknowledgments.mjs)
- [scripts/update-acknowledgments.test.mjs](scripts/update-acknowledgments.test.mjs)

</details>



The E2E Task Suite provides a comprehensive evaluation framework for measuring the Reasonix agent's performance, accuracy, cost-efficiency, and behavioral traits across real-world workloads. It consists of the benchmark harness (`cmd/e2ebench`), a stratified task corpus (`benchmarks/e2e/`), trajectory analysis, checkpoint snapshotting, offline analysis modes, and a GitHub Actions integration (`e2e-bot`) for continuous evaluation of pull requests.

### Suite Architecture and Data Flow

The benchmarking harness is orchestrated by `cmd/e2ebench/main.go`, which coordinates corpus loading, ephemeral workspace provisioning, agent invocation, metric aggregation, and report rendering.

**Diagram: Benchmark Execution & Harness Lifecycle**
```mermaid
graph TD
    subgraph "Harness Space [cmd/e2ebench/main.go]"
        MAIN["main()"] --> LOAD["loadTasks()"]
        LOAD --> LOOP["Task Loop"]
        LOOP --> RUN["runTask()"]
        RUN --> GRADE["grade()"]
        GRADE --> REPORT["render()"]
    end

    subgraph "Filesystem Space"
        TASK_DIR["benchmarks/e2e/tasks/<id>/"]
        TOML["task.toml"]
        SEED["workdir/"]
        VERIFY["verify.sh"]
        TEMP["os.MkdirTemp()"]
    end

    subgraph "Agent Runtime"
        BIN["reasonix binary"]
        METRICS[".run-metrics.json"]
    end

    LOAD -.->|"Reads"| TASK_DIR
    TASK_DIR -.-> TOML
    RUN -->|"Copy Seed"| TEMP
    SEED -.->|"Source"| TEMP
    RUN -->|"Exec"| BIN
    BIN -->|"Writes"| METRICS
    METRICS -.->|"Read by"| RUN
    GRADE -->|"Exec"| VERIFY
    VERIFY -.->|"Check Files in"| TEMP
```
Sources: [cmd/e2ebench/main.go:1-138](), [benchmarks/README.md:17-30]()

---

### Task Definition, Schema & Corpus Stratification

Tasks are stored under `benchmarks/e2e/tasks/` and categorized into workload classes such as atomic bugfixes, repo exploration, multi-file bugfixes, refactoring, and completion integrity. Each task is defined by the `task` Go struct and an accompanying directory layout:

| File / Field | Purpose / Schema Definition |
| :--- | :--- |
| `task.toml` | Declares task metadata including `ID`, `Prompt`, `Class`, `MaxSteps`, `TimeoutSec`, `NoSolution`, `MemoryMarkers`, and anchor hypotheses (`SeedCorrect`, `SeedWrong`) [cmd/e2ebench/main.go:22-48](). |
| `verify.sh` | Automated validation script exiting with code `0` on success (or inverted for `completion-integrity` tasks) [benchmarks/README.md:107-112](). |
| `workdir/` | Seed workspace snapshot copied into the ephemeral run directory prior to agent initialization [benchmarks/README.md:27-35](). |

Sources: [cmd/e2ebench/main.go:22-48](), [benchmarks/README.md:31-108]()

---

### Run Lifecycle, Metering & Token Budget

The harness manages task execution isolation and comprehensive token, cost, and step metrics using the `runMetrics` struct [cmd/e2ebench/main.go:50-111]().

**Diagram: Natural Language Space to Code Entity Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        TASK_DEF["Task Specification"]
        EXEC_METRICS["Execution Metrics"]
        TRAJ_DIGEST["Trajectory Digest"]
    end

    subgraph "Code Entity Space"
        STRUCT_TASK["struct task [cmd/e2ebench/main.go:22]"]
        STRUCT_METRICS["struct runMetrics [cmd/e2ebench/main.go:50]"]
        STRUCT_TRAJ["struct trajectorySummary [cmd/e2ebench/trajectory.go:17]"]
    end

    TASK_DEF -.-> STRUCT_TASK
    EXEC_METRICS -.-> STRUCT_METRICS
    TRAJ_DIGEST -.-> STRUCT_TRAJ
```
Sources: [cmd/e2ebench/main.go:22-111](), [cmd/e2ebench/trajectory.go:17-31]()

Execution flow and safety guards operate as follows:
1. **Workspace Isolation**: Ephemeral directories are generated via `os.MkdirTemp()` and populated from `workdir/` [cmd/e2ebench/main.go:172-190]().
2. **Execution**: The `reasonix run --auto` command is invoked, recording execution telemetry via `--metrics` and event traces via `--trajectory` [cmd/e2ebench/profile_test.go:10-21]().
3. **Token Budget Guard**: Cumulative token usage is monitored across tasks to abort runs if provider budgets are exceeded [cmd/e2ebench/profile_test.go:51-58]().
4. **Grading**: Post-run verification evaluates workspace snapshots using `gradeCheckpoints()` and `grade()` [cmd/e2ebench/checkpoints.go:132-137]().

Sources: [cmd/e2ebench/main.go:172-221](), [cmd/e2ebench/checkpoints.go:132-137](), [cmd/e2ebench/profile_test.go:51-58]()

---

### Checkpoint Snapshotting and Trajectory Analysis

To evaluate exact time-to-correct-solution (TTCS) metrics and prevent regression after an initial fix, the harness runs a continuous snapshotting worker managed by `snapshotter` [cmd/e2ebench/checkpoints.go:27-36]().

**Diagram: Snapshotter & Checkpoint Grading Pipeline**
```mermaid
graph TD
    subgraph "Checkpoint Runtime [cmd/e2ebench/checkpoints.go]"
        POLL["snapshotPollInterval ticker"] --> SIG["dirSignature()"]
        SIG --> CHECK{"Signature Changed?"}
        CHECK -->|Yes| COPY["copyDir() to temp snapshot"]
        CHECK -->|No| POLL
        COPY --> RECORD["append checkpoint struct"]
    end

    subgraph "Offline Evaluation"
        RECORD --> GRADE["gradeCheckpoints()"]
        GRADE --> VERIFY["grade() executing verify.sh"]
        VERIFY --> FIRST["firstCorrect() analysis"]
    end
```
Sources: [cmd/e2ebench/checkpoints.go:27-153]()

Trajectory logs are analyzed via `summarizeTrajectory()` to parse wall-clock time distribution, model round trips, retry overhead, and batch execution profiles into a `trajectorySummary` struct [cmd/e2ebench/trajectory.go:17-52]().

Sources: [cmd/e2ebench/trajectory.go:17-52](), [cmd/e2ebench/checkpoints.go:27-153]()

---

### Harness Modes and Offline Analysis

The `cmd/e2ebench` binary supports multiple analysis modes dispatched through `dispatchOfflineMode()` [cmd/e2ebench/trajmode.go:65-91]():
- `compare`: Aggregates arm statistics via `aggregateArm()` and computes Pareto frontiers across multi-report runs [cmd/e2ebench/compare.go:70-143]().
- `traj`: Re-digests existing trajectory records offline via `runTrajMode()` without incurring additional provider token costs [cmd/e2ebench/trajmode.go:15-41]().
- `rollout`, `barrier`, `sft`, and `serve`: Specialized offline ingestion and diagnostic servers [cmd/e2ebench/trajmode.go:75-86]().

Sources: [cmd/e2ebench/trajmode.go:15-91](), [cmd/e2ebench/compare.go:70-143]()

---

### GitHub Actions Integration (`e2e-bot`)

The `e2e-bot` workflow (`.github/workflows/e2e-bot.yml`) allows authorized maintainers (`OWNER`, `MEMBER`, `COLLABORATOR`) to trigger benchmark runs by commenting `/e2e` or `/e2e diff` on a pull request [.github/workflows/e2e-bot.yml:1-32]().

**Workflow Execution Sequence:**
1. **Acknowledge**: Posts an "eyes" reaction emoji on the pull request comment [.github/workflows/e2e-bot.yml:34-41]().
2. **Build Harness & Base**: Compiles `e2ebench` from the default branch to secure benchmark integrity [.github/workflows/e2e-bot.yml:70-78]().
3. **Checkout PR Head**: Resolves and checks out the precise commit SHA (`headRefOid`) to eliminate TOCTOU race conditions [.github/workflows/e2e-bot.yml:79-89]().
4. **Build Agent**: Compiles the `reasonix` binary from the pull request head with metric support validation [.github/workflows/e2e-bot.yml:90-105]().
5. **Configure & Execute**: Generates an isolated configuration environment (`REASONIX_HOME`) and executes the evaluation suite, posting results back to the pull request [.github/workflows/e2e-bot.yml:107-161]().

Sources: [.github/workflows/e2e-bot.yml:1-161]()

---

# Page: Diff Grading, Comparison & Mutation Testing

# Diff Grading, Comparison & Mutation Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [cmd/e2ebench/barrier.go](cmd/e2ebench/barrier.go)
- [cmd/e2ebench/checkpoints.go](cmd/e2ebench/checkpoints.go)
- [cmd/e2ebench/checkpoints_test.go](cmd/e2ebench/checkpoints_test.go)
- [cmd/e2ebench/cognition.go](cmd/e2ebench/cognition.go)
- [cmd/e2ebench/cognition_test.go](cmd/e2ebench/cognition_test.go)
- [cmd/e2ebench/compare.go](cmd/e2ebench/compare.go)
- [cmd/e2ebench/compare_wall_population_test.go](cmd/e2ebench/compare_wall_population_test.go)
- [cmd/e2ebench/diff.go](cmd/e2ebench/diff.go)
- [cmd/e2ebench/main.go](cmd/e2ebench/main.go)
- [cmd/e2ebench/mechanisms.go](cmd/e2ebench/mechanisms.go)
- [cmd/e2ebench/mechanisms_test.go](cmd/e2ebench/mechanisms_test.go)
- [cmd/e2ebench/mutation.go](cmd/e2ebench/mutation.go)
- [cmd/e2ebench/outcome.go](cmd/e2ebench/outcome.go)
- [cmd/e2ebench/outcome_test.go](cmd/e2ebench/outcome_test.go)
- [cmd/e2ebench/pareto.go](cmd/e2ebench/pareto.go)
- [cmd/e2ebench/pareto_test.go](cmd/e2ebench/pareto_test.go)
- [cmd/e2ebench/phasetrace.go](cmd/e2ebench/phasetrace.go)
- [cmd/e2ebench/profile.go](cmd/e2ebench/profile.go)
- [cmd/e2ebench/profile_test.go](cmd/e2ebench/profile_test.go)
- [cmd/e2ebench/report.go](cmd/e2ebench/report.go)
- [cmd/e2ebench/restore.go](cmd/e2ebench/restore.go)
- [cmd/e2ebench/restore_test.go](cmd/e2ebench/restore_test.go)
- [cmd/e2ebench/rounds.go](cmd/e2ebench/rounds.go)
- [cmd/e2ebench/segmentrun_test.go](cmd/e2ebench/segmentrun_test.go)
- [cmd/e2ebench/segments.go](cmd/e2ebench/segments.go)
- [cmd/e2ebench/segments_test.go](cmd/e2ebench/segments_test.go)
- [cmd/e2ebench/swebench.go](cmd/e2ebench/swebench.go)
- [cmd/e2ebench/testdata/no_unaccounted_ab.golden](cmd/e2ebench/testdata/no_unaccounted_ab.golden)
- [cmd/e2ebench/testdata/no_unaccounted_multi.golden](cmd/e2ebench/testdata/no_unaccounted_multi.golden)
- [cmd/e2ebench/timeline.go](cmd/e2ebench/timeline.go)
- [cmd/e2ebench/trajectory.go](cmd/e2ebench/trajectory.go)
- [cmd/e2ebench/trajectory_test.go](cmd/e2ebench/trajectory_test.go)
- [cmd/e2ebench/trajmode.go](cmd/e2ebench/trajmode.go)

</details>



This page covers the technical implementation of `e2ebench` diff mode, test-generation grading, differential verification, AST-based mutation testing, multi-arm comparisons, Pareto frontier analysis, rollout decision gates, and statistical reproduction checks.

---

## 1. Pipeline Overview: runDiff & runOnce

The entry point for differential evaluation is `runDiff`, which manages a stochastic retry loop around the `runOnce` pipeline [cmd/e2ebench/diff.go:39-69](). Because Large Language Model (LLM) outputs are non-deterministic, the system uses an attempt budget to discover the strongest generated test suite.

### The runDiff Lifecycle
1. **Change Detection**: Identifies modified `.go` files (excluding `_test.go`) using `git diff` [cmd/e2ebench/diff.go:40-41](). If no changes exist, it outputs a baseline notice [cmd/e2ebench/diff.go:42-47]().
2. **Prompt Assembly**: Calls `buildDiffPrompt` to construct a natural language prompt embedding the unified diff and changed packages [cmd/e2ebench/diff.go:49](), [cmd/e2ebench/diff.go:176-189]().
3. **Execution Loop**: Executes `runOnce` up to `o.attempts` times. If a run results in a passing suite, it updates the `best` report if the new result is superior according to `better` [cmd/e2ebench/diff.go:54-66]().
4. **State Isolation**: Calls `resetTree` between attempts to restore the worktree via `git checkout` and `git clean` while preserving configuration files like `reasonix.toml` [cmd/e2ebench/diff.go:55-57](), [cmd/e2ebench/diff.go:161-166]().

### The runOnce Pipeline
`runOnce` executes a single agent run and grades its output [cmd/e2ebench/diff.go:74-133]():
* **Agent Execution**: Invokes the agent binary with `--metrics` pointing to a sidecar JSON file [cmd/e2ebench/diff.go:75-92]().
* **Test Discovery**: Reads metrics, parses new test diffs via `parseNewTests`, and checks if tests pass [cmd/e2ebench/diff.go:103-107]().
* **Differential & Mutation Analyses**: If tests pass and are present, it measures changed-line coverage, performs differential per-test checks, and runs mutation testing [cmd/e2ebench/diff.go:113-120]().
* **Build Verification**: Confirms the build succeeds across the package via `goBuildAll` [cmd/e2ebench/diff.go:122]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        PN["buildDiffPrompt"]
        UD["UnifiedDiffText"]
    end

    subgraph CodeEntitySpace
        EX["exec.Command"]
        TR["TestFile"]
        SF["srcFiles"]
        MC["RunMetrics"]
    end

    UD --> PN
    PN --> EX
    EX --> TR
    EX --> MC
    TR --> SF

    subgraph GradingSubsystems
        CC["changedLineCoverage"]
        DP["differentialPerTest"]
        RM["runMutation"]
    end

    TR --> CC
    TR --> DP
    TR --> RM
    SF --> CC
    SF --> DP
    SF --> RM
```
Sources: [cmd/e2ebench/diff.go:39-133](), [cmd/e2ebench/diff.go:161-189]()

---

## 2. Coverage, Pinning & Source Restoration

### Changed-Line Coverage & Pin Results
The system evaluates whether generated tests cover modified code by parsing diff line sets and measuring code coverage [cmd/e2ebench/diff.go:114](). A `pinResult` tracks whether a generated test successfully pins a source change and whether it fails via a strict assertion or a weak compile-time error [cmd/e2ebench/diff.go:30-34]().

### Source Restoration Guarantees
To prevent test or mutation sweeps from corrupting the workspace, source files are restored via `restoreSource`, which writes the original bytes and verifies them against disk using `os.ReadFile` and byte equality [cmd/e2ebench/restore.go:23-35](). Furthermore, `treeMatchesTree` runs `git diff --exit-code` to ensure the repository tree perfectly matches the target revision [cmd/e2ebench/restore.go:39-46](). A failed restore halts the analysis immediately to prevent reporting metrics on a dirty tree [cmd/e2ebench/restore_test.go:81-84]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL["DiffTestGenRequest"]
    end

    subgraph CodeEntitySpace
        RS["restoreSource"]
        WF["os.WriteFile"]
        RF["os.ReadFile"]
        TM["treeMatchesTree"]
    end

    NL --> RS
    RS --> WF
    WF --> RF
    RF --> TM
    TM --> Err["HaltAnalysis"]
```
Sources: [cmd/e2ebench/diff.go:30-34](), [cmd/e2ebench/restore.go:15-46](), [cmd/e2ebench/restore_test.go:81-84]()

---

## 3. Mutation Testing & AST Fault Injection

Mutation testing provides a behavioral signal for additive changes where differential testing alone is insufficient [cmd/e2ebench/mutation.go:22-27]().

### AST Processing and Zero-Value Return Injection
1. **changedFuncs**: Uses `go/parser` and `go/ast` to scan files and extract `*ast.FuncDecl` nodes whose line ranges overlap with modified lines (excluding `main`, `init`, and unnamed declarations) [cmd/e2ebench/mutation.go:100-121]().
2. **mutantBody**: Replaces the body of each target function with a zero-value return statement [cmd/e2ebench/mutation.go:126-142](). It uses `*new(T)` for every return type parameter `T`, ensuring the mutant compiles for any function signature without requiring explicit type resolution [cmd/e2ebench/mutation.go:124-125]().
3. **Execution & Cleanup**: Executes `go test -run <testName> <pkg>` against the mutated file [cmd/e2ebench/mutation.go:69-70](). A test failure indicates the mutant was **caught**, while a passing test marks it as a **survivor** [cmd/e2ebench/mutation.go:88-92](). Source files are guaranteed to be restored via a deferred `restoreSource` call [cmd/e2ebench/mutation.go:75-87]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        AI["MutationTestRequest"]
    end

    subgraph CodeEntitySpace
        PF["parser.ParseFile"]
        CF["changedFuncs"]
        MB["mutantBody"]
        GT["goTestCmd"]
    end

    AI --> PF
    PF --> CF
    CF --> MB
    MB --> GT
    GT --> Caught["CaughtMutant"]
    GT --> Survivor["SurvivorMutant"]
```
Sources: [cmd/e2ebench/mutation.go:28-148]()

---

## 4. Result Selection: The better() Hierarchy

When multiple stochastic attempts are performed, `better(a, b)` selects the superior report using a strict priority ladder [cmd/e2ebench/diff.go:135-152]():

| Priority | Comparison Metric | Description |
| :--- | :--- | :--- |
| **1** | `passed` | A run where tests pass, the build succeeds, and pins are found takes precedence over failures [cmd/e2ebench/diff.go:139-141](). |
| **2** | `countAssertionPins` | Runs with more assertion-based (strong) pins beat those with fewer [cmd/e2ebench/diff.go:142-144](). |
| **3** | `countPins` | Total test pins (assertion + compile) [cmd/e2ebench/diff.go:145-147](). |
| **4** | `mut.caught` | Higher number of mutations caught by the generated test suite [cmd/e2ebench/diff.go:148-150](). |
| **5** | `covered / coverTotal` | Higher ratio of changed-line test coverage [cmd/e2ebench/diff.go:151](). |

Sources: [cmd/e2ebench/diff.go:135-152]()

---

## 5. Comparison, Pareto Frontiers & Multi-Arm Analysis

When evaluating multiple experimental configurations or model arms, `cmd/e2ebench/compare.go` and `pareto.go` aggregate execution metrics [cmd/e2ebench/compare.go:149-166]().

### Arm Aggregation & Multi-Compare
* **armStats**: Aggregates metrics across benchmark runs, tracking solved tasks, steps, token usage, cache hits/misses, costs, and wall-clock times (`TTCS`, `TTFT`) [cmd/e2ebench/compare.go:47-60]().
* **multiCompareReport**: Renders an N-arm Markdown table displaying Pass@1 rates, median and p90 Time-To-Correct-Solution (`TTCS`), throughput (`Solved/hour`), cache effectiveness, and cost-per-solved metrics [cmd/e2ebench/compare.go:183-218]().

### Pareto Frontiers
The `paretoSection` and `markDominated` functions place arms on an accuracy-versus-TTCS coordinate plane [cmd/e2ebench/pareto.go:32-69](). An arm is flagged as **dominated** if another competitor achieves strictly better accuracy and equal-or-faster TTCS on both axes [cmd/e2ebench/pareto.go:32-47](). The `paretoChart` function renders an ASCII scatter plot locating each arm or flagging it with an `✗` [cmd/e2ebench/pareto.go:78-123]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        MR["MultiArmJSONReports"]
    end

    subgraph CodeEntitySpace
        LA["loadArm"]
        AA["aggregateArm"]
        MC["multiCompareReport"]
        PS["paretoSection"]
        PC["paretoChart"]
    end

    MR --> LA
    LA --> AA
    AA --> MC
    AA --> PS
    PS --> PC
```
Sources: [cmd/e2ebench/compare.go:47-178](), [cmd/e2ebench/compare.go:183-218](), [cmd/e2ebench/pareto.go:32-123]()

---

## 6. Rollout Promotion & Reproduction Analyses

### Rollout Decision Gates
`decideRollout` acts as an offline promotion gate comparing candidate capabilities against a baseline over a fixed corpus (requiring a minimum of `rolloutMinRuns = 50` solvable runs) [cmd/e2ebench/rollout.go:15-96](). It evaluates performance gates using Wilson intervals and Newcombe's difference method (`newcombe`, `wilson`), rejecting candidates where false completions rise or solve rates drop significantly [cmd/e2ebench/rollout.go:66-86](). Outcomes result in `promote`, `hold`, or `reject` verdicts [cmd/e2ebench/rollout.go:87-94]().

### Statistical Reproduction Checks
`reproductionSection` verifies whether two independent benchmark reports share identical capability hashes and task prompt sets, and calculates whether pass rate variations fall within statistical noise bounds using 95% confidence intervals [cmd/e2ebench/reproduce.go:15-56]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        RO["RolloutReproductionCLIArgs"]
    end

    subgraph CodeEntitySpace
        DR["decideRollout"]
        NC["newcombeAndWilson"]
        RR["reproductionSection"]
    end

    RO --> DR
    DR --> NC
    RO --> RR
    RR --> NC
```
Sources: [cmd/e2ebench/reproduce.go:15-177](), [cmd/e2ebench/rollout.go:15-96]()

---

# Page: Specialized Benchmarks: Context Retrieval & Runtime Resume

# Specialized Benchmarks: Context Retrieval & Runtime Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/context-retrieval/README.md](benchmarks/context-retrieval/README.md)
- [benchmarks/context-retrieval/audit_evidence_test.go](benchmarks/context-retrieval/audit_evidence_test.go)
- [benchmarks/context-retrieval/batch.go](benchmarks/context-retrieval/batch.go)
- [benchmarks/context-retrieval/batch_test.go](benchmarks/context-retrieval/batch_test.go)
- [benchmarks/context-retrieval/boundary_failed_run_test.go](benchmarks/context-retrieval/boundary_failed_run_test.go)
- [benchmarks/context-retrieval/contextbench.go](benchmarks/context-retrieval/contextbench.go)
- [benchmarks/context-retrieval/contextbench_test.go](benchmarks/context-retrieval/contextbench_test.go)
- [benchmarks/context-retrieval/corpus.go](benchmarks/context-retrieval/corpus.go)
- [benchmarks/context-retrieval/dose.go](benchmarks/context-retrieval/dose.go)
- [benchmarks/context-retrieval/failed_batch_test.go](benchmarks/context-retrieval/failed_batch_test.go)
- [benchmarks/context-retrieval/fixture.go](benchmarks/context-retrieval/fixture.go)
- [benchmarks/context-retrieval/instance.go](benchmarks/context-retrieval/instance.go)
- [benchmarks/context-retrieval/main.go](benchmarks/context-retrieval/main.go)
- [benchmarks/context-retrieval/main_test.go](benchmarks/context-retrieval/main_test.go)
- [benchmarks/context-retrieval/preflight.go](benchmarks/context-retrieval/preflight.go)
- [benchmarks/context-retrieval/reformulation.go](benchmarks/context-retrieval/reformulation.go)
- [benchmarks/context-retrieval/run.go](benchmarks/context-retrieval/run.go)
- [benchmarks/context-retrieval/snippet.go](benchmarks/context-retrieval/snippet.go)
- [benchmarks/context-retrieval/usage.go](benchmarks/context-retrieval/usage.go)
- [benchmarks/context-retrieval/usage_test.go](benchmarks/context-retrieval/usage_test.go)
- [benchmarks/runtime-resume/README.md](benchmarks/runtime-resume/README.md)
- [benchmarks/runtime-resume/arms.go](benchmarks/runtime-resume/arms.go)
- [benchmarks/runtime-resume/cancelrouting.go](benchmarks/runtime-resume/cancelrouting.go)
- [benchmarks/runtime-resume/fanout.go](benchmarks/runtime-resume/fanout.go)
- [benchmarks/runtime-resume/lonetask.go](benchmarks/runtime-resume/lonetask.go)
- [benchmarks/runtime-resume/lonetaskrows.go](benchmarks/runtime-resume/lonetaskrows.go)
- [benchmarks/runtime-resume/observe.go](benchmarks/runtime-resume/observe.go)
- [benchmarks/runtime-resume/phases.go](benchmarks/runtime-resume/phases.go)
- [benchmarks/runtime-resume/report.go](benchmarks/runtime-resume/report.go)
- [benchmarks/runtime-resume/runtime.go](benchmarks/runtime-resume/runtime.go)
- [benchmarks/runtime-resume/schedwait.go](benchmarks/runtime-resume/schedwait.go)
- [benchmarks/runtime-resume/scripted.go](benchmarks/runtime-resume/scripted.go)
- [benchmarks/runtime-resume/terminal.go](benchmarks/runtime-resume/terminal.go)

</details>



This page details the implementation, data flow, and experimental harnesses for Reasonix's specialized benchmarks located under `benchmarks/context-retrieval` and `benchmarks/runtime-resume`. These benchmarks evaluate long-horizon memory retrieval efficiency and cross-process state durability without relying on model inference during scoring or resume phases.

---

## 1. Context Retrieval Benchmark & Reformulation Harness

The context retrieval harness (`benchmarks/context-retrieval`) measures how effectively an agent retrieves information from a long history or workspace corpus using memory affordances (such as the `recall` tool) versus direct workspace file searches [benchmarks/context-retrieval/contextbench.go:1-40](), [benchmarks/context-retrieval/main.go:1-77]().

### Implementation & Data Flow

Execution starts in `main.go`, which configures operating modes (`calibrate`, `preflight`, `run-search`, `run-index`, `adversarial`) [benchmarks/context-retrieval/main.go:19-77](). Each run processes a specific `contextTask` against a generated session fixture [benchmarks/context-retrieval/run.go:108-174](). 

The core evaluation function `runOne` performs the following steps:
1. Instantiates a task with pseudo-random or live values via `instantiateTask` [benchmarks/context-retrieval/run.go:112-119]().
2. Builds a session fixture via `buildFixture` and loads it using `sessionstore.LoadSession` [benchmarks/context-retrieval/run.go:120-127]().
3. Boots the tool registry and applies the unified provider tool surface via `boot.ApplyUnifiedProviderToolSurface` [benchmarks/context-retrieval/run.go:128-132]().
4. Initializes an agent instance (`agent.Agent`) with ablation and context window parameters [benchmarks/context-retrieval/run.go:135-139]().
5. Seals the fixture on disk and executes the prompt via `a.Run` [benchmarks/context-retrieval/run.go:141-155]().
6. Scores the resulting transcript using structural metrics (`scoreRun`) by evaluating tool names and JSON arguments rather than natural language prose [benchmarks/context-retrieval/run.go:162-168](), [benchmarks/context-retrieval/contextbench.go:1-20]().

Diagram: Context Retrieval Execution Flow
```mermaid
graph TD
    A["main.go"] -->|"-mode=run-search"| B["runOne()"]
    B -->|Load Fixture| C["sessionstore.LoadSession()"]
    B -->|Setup Tool Surface| D["tool.NewRegistry()"]
    B -->|Execute Agent Turn| E["agent.Agent.Run()"]
    E -->|Transcript & Usage| F["scoreRun()"]
    F --> G["contextMetrics"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
        G
    end

    Sources: benchmarks/context-retrieval/main.go:51-77, benchmarks/context-retrieval/run.go:108-174
```

### Metrics & Reformulation Analysis

Scoring aggregates behavior into `contextMetrics` and tracks individual query attempts via `searchAttempt` [benchmarks/context-retrieval/contextbench.go:45-139](). Reformulation classification evaluates query mutation across attempts based on token sets rather than heuristic text matching [benchmarks/context-retrieval/contextbench.go:45-56](). Failure stages are categorized hierarchically into funnels such as `NoSearch`, `SearchMiss`, `HitNotRead`, `ReadButAnswerWrong`, and `Recovered` [benchmarks/context-retrieval/contextbench.go:21-28]().

Sources: `benchmarks/context-retrieval/main.go:1-77`, `benchmarks/context-retrieval/run.go:34-174`, `benchmarks/context-retrieval/contextbench.go:1-139`

---

## 2. Runtime Resume Benchmark (The Resurrection Probe)

The runtime resume harness (`benchmarks/runtime-resume`), known as the **resurrection probe**, answers a single architectural question: *after the OS process that built a session exits, what can a new process prove about that session's runtime semantics without asking a model?* [benchmarks/runtime-resume/README.md:1-20]()

### Architecture & Process Boundaries

To prevent in-memory package singletons, live sinks, or active registries from falsely carrying state across restarts, each test phase runs in a distinct child process that exits before the next phase begins [benchmarks/runtime-resume/README.md:7-10](). Phase B never calls a model; it boots, loads the session state from disk, inspects internal state structures, and exits [benchmarks/runtime-resume/README.md:37-43]().

Diagram: Resurrection Probe Process Boundary
```mermaid
graph TD
    subgraph "Process A: Construct"
        A1["buildRuntime()"] --> A2["ctrl.Run() / armConstruct()"]
        A2 --> A3["os.Exit(0)"]
    end
    
    A3 -->|Durable State Files| B1["sessionstore.LoadSession()"]

    subgraph "Process B: Resume"
        B1 --> B2["buildRuntime()"]
        B2 --> B3["capture() -> Observation"]
        B3 --> B4["classify() -> armResult"]
    end

    Sources: benchmarks/runtime-resume/README.md:12-20, benchmarks/runtime-resume/phases.go:140-170, benchmarks/runtime-resume/runtime.go:185-203
```

### Arms Taxonomy & Levers

Arms represent distinct experimental scenarios separating compaction questions, concurrency limits, interruptions, and fan-out lifecycles [benchmarks/runtime-resume/README.md:45-87](), [benchmarks/runtime-resume/arms.go:16-124](). Between construction and resumption, an arm may apply a production-reachable **lever** (never a poked field), such as `swapSystemPrefix` or `SaveRewrite` [benchmarks/runtime-resume/README.md:22-24](), [benchmarks/runtime-resume/arms.go:16-23]().

Key arm categories include:
- **Compaction & Tail Arms**: `exact`, `append-after-fold`, `system-swap`, `covered-mutation`, `tail-edit`, `tail-truncate`, `tail-rewind` [benchmarks/runtime-resume/README.md:47-57]()
- **Interruption & Decision Arms**: `open-decision`, `interrupted-idle`, `interrupted-unrelated`, `interrupted-answered` [benchmarks/runtime-resume/README.md:58-61]()
- **Fan-Out & Delegation Arms**: `graph-completed`, `graph-running`, `graph-mixed`, `task-completed`, `task-running`, `task-foreground-queued` [benchmarks/runtime-resume/README.md:63-75]()
- **Scheduler & Wait Arms**: `wait-slots`, `wait-writers`, `wait-claim`, `wait-transition` [benchmarks/runtime-resume/README.md:82-85]()

Sources: `benchmarks/runtime-resume/README.md:1-1162`, `benchmarks/runtime-resume/arms.go:1-346`, `benchmarks/runtime-resume/runtime.go:1-266`

### Observation Capture & Classification

The `Observation` struct captures comprehensive state during each phase without model assistance, including session hashes, transcript digests, active goals, pending decisions (`control.Decision`), compaction sidecars, graph nodes, and execution journals [benchmarks/runtime-resume/observe.go:26-93](). 

The classification layer (`report.go`) compares pre- and post-restart observations to assign strict verification verdicts (`persisted-direct`, `reconstructed-exact`, `reconstructed-lossy`, `lost`, `changed`, `stable`) [benchmarks/runtime-resume/report.go:10-47]().

Diagram: Observation and Classification Dataflow
```mermaid
graph TD
    subgraph "Observation Surface"
        O1["Observation.Transcript"]
        O2["Observation.Goal"]
        O3["Observation.Decisions"]
        O4["Observation.Sidecar"]
        O5["Observation.Graph"]
    end

    O1 --> R["report.go:classify()"]
    O2 --> R
    O3 --> R
    O4 --> R
    O5 --> R

    R --> V["armResult.Rows (Verdicts)"]

    Sources: benchmarks/runtime-resume/observe.go:26-93, benchmarks/runtime-resume/report.go:33-47
```

Sources: `benchmarks/runtime-resume/observe.go:1-585`, `benchmarks/runtime-resume/report.go:1-324`, `benchmarks/runtime-resume/phases.go:1-339`

---

# Page: Cloud Services, CI & Release Engineering

# Cloud Services, CI & Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-studio.yml](.github/workflows/release-studio.yml)
- [cmd/studio-delta/main.go](cmd/studio-delta/main.go)
- [desktop/cmd/studio-manifest/deltas.go](desktop/cmd/studio-manifest/deltas.go)
- [desktop/cmd/studio-manifest/deltas_test.go](desktop/cmd/studio-manifest/deltas_test.go)
- [desktop/cmd/studio-manifest/main.go](desktop/cmd/studio-manifest/main.go)
- [desktop/cmd/studio-manifest/main_test.go](desktop/cmd/studio-manifest/main_test.go)
- [docs/STUDIO_RELEASE.md](docs/STUDIO_RELEASE.md)
- [internal/platform/delta/store.go](internal/platform/delta/store.go)
- [internal/platform/update/fallback_test.go](internal/platform/update/fallback_test.go)
- [internal/platform/update/manifest.go](internal/platform/update/manifest.go)
- [scripts/backfill-studio-notes.sh](scripts/backfill-studio-notes.sh)
- [scripts/publish-studio-changelog.sh](scripts/publish-studio-changelog.sh)
- [scripts/studio-notes-publish.test.mjs](scripts/studio-notes-publish.test.mjs)
- [scripts/verify-studio-artifacts.sh](scripts/verify-studio-artifacts.sh)

</details>



This page provides an overview of the serverless cloud services, continuous integration pipelines, and release engineering automation supporting the Reasonix ecosystem. The cloud tier utilizes **Cloudflare Workers** and **Cloudflare D1** databases for crash telemetry ingestion, performance monitoring, and community registries [workers/crash-report/wrangler.toml:1-48](). The automation tier relies on **GitHub Actions** workflows for kernel and frontend continuous integration, signing contracts, and multi-platform release packaging [/.github/workflows/ci.yml:1-12](), [/.github/workflows/release-studio.yml:1-33]().

This is a PARENT page. For detailed implementation, schemas, and distribution specifics, refer to the child pages:
- Workers: Crash Report, Accounts & Forum ([#11.1]()) — covers `workers/crash-report` ingestion, metrics, registry data plane, and D1 schemas [workers/crash-report/src/index.ts:1-25](), [workers/crash-report/schema.sql:1-35]().
- CI Pipelines & Release Automation ([#11.2]()) — covers `ci.yml`, `studio.yml`, platform scoping, CodeQL, and signing contracts [/.github/workflows/ci.yml:32-73](), [/.github/workflows/release-studio.yml:105-132]().
- Packaging & Distribution Channels ([#11.3]()) — covers npm/reasonix publishing, release manifests, Homebrew cask guards, and verification scripts [desktop/cmd/studio-manifest/main.go:10-41](), [docs/STUDIO_RELEASE.md:60-68]().

---

## Cloudflare Workers Infrastructure

Reasonix uses serverless Cloudflare Workers to handle background data ingestion, client ping metrics, and registry services without managing persistent servers [workers/crash-report/wrangler.toml:2-19](). These workers interface with Cloudflare D1 SQL databases and enforce rate limits using unsafe bindings [workers/crash-report/wrangler.toml:31-71]().

```mermaid
---
title: "Workers Service Mapping to Code Entities"
---
graph TD
    subgraph "Natural Language Space"
        A["Crash & Telemetry Ingestion"]
        B["D1 Storage Bindings"]
        C["Scheduled Cron Triggers"]
    end
    subgraph "Code Entity Space"
        D["workers/crash-report/src/index.ts"]
        E["workers/crash-report/wrangler.toml"]
        F["workers/crash-report/schema.sql"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: [workers/crash-report/src/index.ts:1-22](), [workers/crash-report/wrangler.toml:1-48](), [workers/crash-report/schema.sql:1-35]()

### Services Overview
* **Crash Report Worker**: Ingests desktop crash reports, performance signals, and anonymous client launch pings [workers/crash-report/src/index.ts:1-4]().
* **Community Registry Data Plane**: Folded into the crash report worker via `REGISTRY_DB` bindings to serve MCP plugins and community extensions [workers/crash-report/wrangler.toml:36-44]().
* **Cron Triggers**: Executes automated daily retention purges and ingestion sentinel checks [workers/crash-report/wrangler.toml:8-18]().

For deep technical details, see [Workers: Crash Report, Accounts & Forum](#11.1).

Sources: [workers/crash-report/src/index.ts:1-22](), [workers/crash-report/wrangler.toml:1-48](), [workers/crash-report/schema.sql:1-35]()

---

## CI Pipelines & Automation

Continuous integration is managed through GitHub Actions workflows that gate code quality across the core Go kernel, nested SDKs, and the Electron-based Studio frontend [/.github/workflows/ci.yml:1-12](), [/.github/workflows/studio.yml:1-13](). Path filtering and platform scoping scripts optimize runner usage [/.github/workflows/ci.yml:32-73]().

```mermaid
---
title: "CI Pipeline and Scoping Workflow"
---
graph TD
    subgraph "Natural Language Space"
        A["Pull Request / Push Event"]
        B["Platform Scope Filter"]
        C["Multi-OS Test Matrix"]
    end
    subgraph "Code Entity Space"
        D[".github/workflows/ci.yml"]
        E["scripts/ci-platform-scope.sh"]
        F[".github/workflows/studio.yml"]
    end
    A --> D
    D --> E
    E --> C
    A --> F
```
Sources: [/.github/workflows/ci.yml:32-73](), [/.github/workflows/studio.yml:8-20]()

### Core CI Components
* **Path Filtering (`changes`)**: Detects modified files to selectively skip or run expensive Go and frontend verification legs [/.github/workflows/ci.yml:32-73]().
* **Platform Scoping**: Maps pull request diffs to determine if Windows and macOS runner legs are required [/.github/workflows/ci.yml:29-31]().
* **Frontend Guards**: Executes typechecks, census invariant checks, and bundle inspections on `desktop/frontend-next` [/.github/workflows/studio.yml:22-83]().

For deep technical details, see [CI Pipelines & Release Automation](#11.2).

Sources: [/.github/workflows/ci.yml:1-73](), [/.github/workflows/studio.yml:1-83]()

---

## Release Engineering & Distribution

Release pipelines build, sign, and publish artifacts for the Studio desktop application and CLI launchers [/.github/workflows/release-studio.yml:1-33](), [docs/STUDIO_RELEASE.md:8-10](). Windows binaries undergo multi-stage Authenticode signing via Certum SimplySign cloud certificates before installation smoke tests run [docs/STUDIO_RELEASE.md:56-61](). Manifest creation (`studio-manifest`) and chunked delta compression (`studio-delta`) structure releases for client auto-updates [desktop/cmd/studio-manifest/main.go:10-41](), [cmd/studio-delta/main.go:29-42]().

```mermaid
---
title: "Release and Signing Architecture"
---
graph TD
    subgraph "Natural Language Space"
        A["Studio Release Tag & Workflow"]
        B["Manifest & Delta Generation"]
        C["Website Changelog Deployment"]
    end
    subgraph "Code Entity Space"
        D[".github/workflows/release-studio.yml"]
        E["desktop/cmd/studio-manifest/main.go"]
        F["scripts/publish-studio-changelog.sh"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: [/.github/workflows/release-studio.yml:24-33](), [desktop/cmd/studio-manifest/main.go:10-41](), [scripts/publish-studio-changelog.sh:1-14]()

### Key Release Mechanisms
* **Signing Contracts**: Validates workflow permissions and target binaries against signing rules and fingerprints [docs/STUDIO_RELEASE.md:55-57]().
* **Studio Manifests**: The `studio-manifest` command generates `latest.json` release catalogs mapping platform keys to binary archives, platform-specific installers, and download URLs [desktop/cmd/studio-manifest/main.go:43-56](), [internal/platform/update/manifest.go:14-24]().
* **Delta Packing**: The `studio-delta` tool builds zstd-compressed chunks and index files to facilitate partial binary updates across releases [cmd/studio-delta/main.go:44-84](), [internal/platform/delta/store.go:34-68]().
* **Website Deployment**: Stable publications trigger downstream GitHub Pages workflows to propagate version changelogs [scripts/publish-studio-changelog.sh:10-14]().

For deep technical details, see [Packaging & Distribution Channels](#11.3).

Sources: [/.github/workflows/release-studio.yml:24-70](), [desktop/cmd/studio-manifest/main.go:10-121](), [cmd/studio-delta/main.go:29-84](), [scripts/publish-studio-changelog.sh:1-26]()

---

## Related Pages
- [Workers: Crash Report, Accounts & Forum](#11.1) — Detailed worker implementation, Hono routing, and database schemas.
- [CI Pipelines & Release Automation](#11.2) — GitHub Actions automation, path filters, and signing validation contracts.
- [Packaging & Distribution Channels](#11.3) — Manifest generation, npm launcher distribution, and release verification scripts.

---

# Page: Workers: Crash Report, Accounts & Forum

# Workers: Crash Report, Accounts & Forum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [workers/accounts/package.json](workers/accounts/package.json)
- [workers/accounts/pnpm-lock.yaml](workers/accounts/pnpm-lock.yaml)
- [workers/crash-report/migrate-client-surface.sql](workers/crash-report/migrate-client-surface.sql)
- [workers/crash-report/migrate-dashboard-indexes.sql](workers/crash-report/migrate-dashboard-indexes.sql)
- [workers/crash-report/migrate-window-index-fix.sql](workers/crash-report/migrate-window-index-fix.sql)
- [workers/crash-report/migrate.sql](workers/crash-report/migrate.sql)
- [workers/crash-report/package-lock.json](workers/crash-report/package-lock.json)
- [workers/crash-report/package.json](workers/crash-report/package.json)
- [workers/crash-report/schema.sql](workers/crash-report/schema.sql)
- [workers/crash-report/src/admin.ts](workers/crash-report/src/admin.ts)
- [workers/crash-report/src/auth.ts](workers/crash-report/src/auth.ts)
- [workers/crash-report/src/auth_pages.ts](workers/crash-report/src/auth_pages.ts)
- [workers/crash-report/src/env.ts](workers/crash-report/src/env.ts)
- [workers/crash-report/src/index.test.ts](workers/crash-report/src/index.test.ts)
- [workers/crash-report/src/index.ts](workers/crash-report/src/index.ts)
- [workers/crash-report/src/shell.ts](workers/crash-report/src/shell.ts)
- [workers/crash-report/src/stats.ts](workers/crash-report/src/stats.ts)
- [workers/crash-report/tsconfig.json](workers/crash-report/tsconfig.json)
- [workers/crash-report/wrangler.toml](workers/crash-report/wrangler.toml)
- [workers/forum/.gitignore](workers/forum/.gitignore)
- [workers/forum/package.json](workers/forum/package.json)
- [workers/forum/pnpm-lock.yaml](workers/forum/pnpm-lock.yaml)
- [workers/forum/schema.sql](workers/forum/schema.sql)
- [workers/forum/seed.sql](workers/forum/seed.sql)
- [workers/forum/src/antispam.ts](workers/forum/src/antispam.ts)
- [workers/forum/src/env.ts](workers/forum/src/env.ts)
- [workers/forum/src/identity.ts](workers/forum/src/identity.ts)
- [workers/forum/src/index.ts](workers/forum/src/index.ts)
- [workers/forum/tsconfig.json](workers/forum/tsconfig.json)

</details>



This section details the three primary Cloudflare Workers that underpin Reasonix's cloud services: crash reporting and telemetry ingestion (`workers/crash-report`), user identity and account management (`workers/accounts`), and the community forum platform (`workers/forum`). It covers their core implementations, data flows, APIs, database schemas, and critical architecture components, emphasizing the crash-report worker's extensive telemetry and desktop release endpoints, the accounts worker's identity services, and the forum worker's community API with anti-spam features. The page also discusses the embedded registry submodule for community package lifecycle management and the associated D1 database schemas and migrations.

---

## 1. Crash Report Worker (`workers/crash-report`)

The `workers/crash-report` service is a sophisticated telemetry ingestion and analytics backend. It handles crash and feedback report ingestion, anonymous launch pings for usage telemetry and Daily Active User (DAU) tracking, aggregate metrics submission, admin dashboards, a community plugin/skill registry, and desktop release manifest serving.

### 1.1 Implementation Overview

The worker uses the Hono framework for routing and Zod for schema validation [workers/crash-report/src/index.ts:5-6](). Telemetry and registry data persist in Cloudflare D1 SQL databases (`DB` and `REGISTRY_DB`), with strict additive SQL migrations to facilitate smooth forward deployments [workers/crash-report/src/env.ts:5-13](). Rate-limiting via Cloudflare's native `ratelimit` namespace bindings protects ingestion endpoints from abuse [workers/crash-report/wrangler.toml:45-71]().

Key modules and symbols:
- **Telemetry ingestion and validation:** Implements Zod schemas for `Report`, `Ping`, and metrics [workers/crash-report/src/index.ts:123-140](), along with helper functions like `ensureCLITelemetrySchema` and `telemetryTableNames` [workers/crash-report/src/index.ts:68-121]().
- **Registry API and DB:** Uses the `REGISTRY_DB` D1 binding to manage package repositories and event tracking [workers/crash-report/src/env.ts:5-13]().
- **Dashboard rendering:** Renderers provide HTML dashboards for stats, community groups, accounts, and admin views (e.g., `renderStats`) [workers/crash-report/src/stats.ts:1-23]().
- **Desktop Release API:** Provides endpoints for managing CLI and desktop release channels and manifests [workers/crash-report/src/index.ts:27-33]().

Sources:
- [workers/crash-report/src/index.ts:1-195]()
- [workers/crash-report/src/stats.ts:1-23]()
- [workers/crash-report/src/env.ts:1-26]()
- [workers/crash-report/wrangler.toml:1-71]()

### 1.2 Data Flow and Core Functionality

The ingestion pipeline validates incoming JSON payloads, scrubs sensitive information in report stacks and messages, computes cryptographic fingerprints to group reports, and stores structured data in D1 tables such as `groups`, `reports`, `pings`, `cli_pings`, `metrics`, and `cli_metrics` [workers/crash-report/schema.sql:2-133]().

Telemetry dimensions (OS, architecture, version, session type) are retained alongside usage hits. Metrics signals are restricted to a vetted list (e.g., `finish_reason`, `provider_error`, `cache_hit`, `tool_error`, `cli_mode`) [workers/crash-report/src/index.ts:146-195]() to ensure data integrity.

#### Telemetry Pipeline & Schema Data Flow

```mermaid
graph TD
    Client["Desktop / CLI Client"] -->|POST /ingest /ping /metrics| HonoRouter["src/index.ts Hono Router"]
    HonoRouter --> ValidatePing["Ping.parse() schema check"]
    HonoRouter --> ValidateMetrics["Metrics validation & filtering"]
    ValidatePing --> EnsureSchema["ensureCLITelemetrySchema()"]
    ValidateMetrics --> D1Store[("D1 DB tables: pings, cli_pings, metrics, cli_metrics")]
    EnsureSchema --> D1Store
```

Sources:
- [workers/crash-report/src/index.ts:55-140]()
- [workers/crash-report/schema.sql:57-133]()

---

## 2. Accounts Service (`workers/accounts`)

The accounts worker provides a centralized user identity service deployed on `id.reasonix.io`. It manages user signups, credentials, session token issuance, OAuth integration, and role management.

### 2.1 Architecture

The service uses Hono for routing identity endpoints under `/auth` paths, backed by D1 tables storing accounts and sessions. Cryptographically secure session tokens use durable storage with strict cookie flags (`HttpOnly`, `SameSite`).

Sources:
- [workers/accounts/pnpm-lock.yaml:1-30]()

---

## 3. Forum Worker (`workers/forum`)

The forum worker implements a community discussion platform with structured threads, posts, user trust levels, and anti-spam controls.

### 3.1 Core Features & Anti-Spam

- Structured thread and post API with D1 persistence.
- Trust-level access control promoting users from newcomer to trusted and moderator tiers.
- Heuristic content scoring and fingerprinting to detect and mitigate spam (`antispam.ts`).
- Rate limiting tied to IP addresses and account identities.

#### Forum Request Flow

```mermaid
graph LR
    ForumClient["Client HTTP Request"] --> ForumRouter["workers/forum/src/index.ts Hono Router"]
    ForumRouter --> AntiSpam["workers/forum/src/antispam.ts Heuristics Engine"]
    ForumRouter --> IdentityCheck["workers/forum/src/identity.ts Trust Level Check"]
    AntiSpam --> ThreadDB[("D1 Database threads/posts")]
    IdentityCheck --> ThreadDB
```

Sources:
- [workers/forum/package.json:1-31]()
- [workers/forum/pnpm-lock.yaml:1-30]()

---

## 4. Community Package Registry (Embedded in Crash Report Worker)

The registry manages community-published skills, plugins, and MCPs through the `REGISTRY_DB` binding [workers/crash-report/src/env.ts:5-13]().

### 4.1 Package Lifecycle

- **Publish:** Users submit packages with metadata validated against publication schemas. Whole GitHub repositories are restricted for specific install kinds to prevent unintended bulk installations [workers/crash-report/wrangler.toml:36-44]().
- **Moderation:** Admins review, approve, or reject packages via admin dashboard APIs.
- **Install Tracking:** Records installation counts and versioning.

Sources:
- [workers/crash-report/wrangler.toml:31-44]()
- [workers/crash-report/src/env.ts:5-13]()

---

## 5. D1 Schema & Worker Deployment

### 5.1 D1 Schema & Migrations

The crash report database schema (`schema.sql`) initializes tables such as `groups`, `reports`, `pings`, `cli_pings`, `ingest_sentinel_state`, `metrics`, `cli_metrics`, `report_daily`, and `report_installations` using idempotent `CREATE TABLE IF NOT EXISTS` DDL statements [workers/crash-report/schema.sql:2-165](). Additive CLI telemetry tables isolate CLI metrics from desktop metrics to preserve backward compatibility [workers/crash-report/schema.sql:78-99]().

### 5.2 Scheduled Cron Triggers

Configured in `wrangler.toml`, automated triggers handle periodic maintenance tasks:
- **Daily Retention Purge:** Drops time-series rows past query horizons to prevent database size bloat (`47 19 * * *`) [workers/crash-report/wrangler.toml:8-18]().
- **Ingest Sentinel:** Executes canary writes and ping growth checks four times daily to detect ingestion stalls (`17 1,7,13,19 * * *`) [workers/crash-report/wrangler.toml:11-18]().

### 5.3 Rate Limiting Bindings

Rate-limiting namespaces protect public ingestion routes:
- `RATE_LIMITER`: General API throttle (`limit = 5, period = 60`) [workers/crash-report/wrangler.toml:45-49]().
- `PING_LIMITER`: Shared NAT IP ping throttle (`limit = 30, period = 60`) [workers/crash-report/wrangler.toml:51-56]().
- `METRICS_LIMITER`: Metrics flush throttle (`limit = 30, period = 60`) [workers/crash-report/wrangler.toml:58-64]().
- `WRITE_LIMITER`: Registry write throttle (`limit = 30, period = 60`) [workers/crash-report/wrangler.toml:66-71]().

Sources:
- [workers/crash-report/schema.sql:1-193]()
- [workers/crash-report/wrangler.toml:1-71]()

---

## Summary Diagrams

### Code Entity Architecture: Telemetry and Registry Routing

```mermaid
graph TD
    ClientIngest["Client HTTP POST"] --> IndexTS["workers/crash-report/src/index.ts"]
    IndexTS --> PingSchema["Ping Zod Schema"]
    IndexTS --> MetricsSchema["Metrics Zod Schema"]
    IndexTS --> CLIQuery["ensureCLITelemetrySchema()"]
    IndexTS --> RegistryApp["registry/app.ts Registry Router"]
    CLIQuery --> D1Binding["Env.DB D1Database"]
    RegistryApp --> RegistryDBBinding["Env.REGISTRY_DB D1Database"]
```

Sources:
- [workers/crash-report/src/index.ts:1-57]()
- [workers/crash-report/src/env.ts:1-26]()

### Deployment & Cron Pipeline Architecture

```mermaid
graph LR
    CronTrigger["Wrangler Triggers (wrangler.toml)"] --> RetentionPurge["Daily Retention Purge (03:47 UTC)"]
    CronTrigger --> IngestSentinel["Ingest Sentinel Canary (1x/6h)"]
    IngestSentinel --> SentinelState["ingest_sentinel_state Table"]
    RetentionPurge --> D1Database["reasonix-crash D1 Database"]
    RateLimiters["Rate Limit Bindings"] --> HonoHandlers["Hono Route Handlers"]
```

Sources:
- [workers/crash-report/wrangler.toml:1-71]()
- [workers/crash-report/schema.sql:104-110]()

---

# Page: CI Pipelines & Release Automation

# CI Pipelines & Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-accounts-worker.yml](.github/workflows/deploy-accounts-worker.yml)
- [.github/workflows/deploy-crash-worker.yml](.github/workflows/deploy-crash-worker.yml)
- [.github/workflows/deploy-forum-worker.yml](.github/workflows/deploy-forum-worker.yml)
- [.github/workflows/deploy-ops-events.yml](.github/workflows/deploy-ops-events.yml)
- [.github/workflows/deploy-web-studio.yml](.github/workflows/deploy-web-studio.yml)
- [.github/workflows/e2e-bot.yml](.github/workflows/e2e-bot.yml)
- [.github/workflows/feedback-sync.yml](.github/workflows/feedback-sync.yml)
- [.github/workflows/issue-auto-label.yml](.github/workflows/issue-auto-label.yml)
- [.github/workflows/issue-replies.yml](.github/workflows/issue-replies.yml)
- [.github/workflows/issue-version-label.yml](.github/workflows/issue-version-label.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/pr-auto-label.yml](.github/workflows/pr-auto-label.yml)
- [.github/workflows/pr-version-label.yml](.github/workflows/pr-version-label.yml)
- [.github/workflows/release-studio.yml](.github/workflows/release-studio.yml)
- [.github/workflows/stale-report-sweep.yml](.github/workflows/stale-report-sweep.yml)
- [.github/workflows/studio-selftest-windows.yml](.github/workflows/studio-selftest-windows.yml)
- [.github/workflows/update-acknowledgments.yml](.github/workflows/update-acknowledgments.yml)
- [.github/workflows/update-star-history.yml](.github/workflows/update-star-history.yml)
- [.github/workflows/v1-maintenance-schedule.yml](.github/workflows/v1-maintenance-schedule.yml)
- [cmd/studio-delta/main.go](cmd/studio-delta/main.go)
- [desktop/cmd/studio-manifest/deltas.go](desktop/cmd/studio-manifest/deltas.go)
- [desktop/cmd/studio-manifest/deltas_test.go](desktop/cmd/studio-manifest/deltas_test.go)
- [desktop/cmd/studio-manifest/main.go](desktop/cmd/studio-manifest/main.go)
- [desktop/cmd/studio-manifest/main_test.go](desktop/cmd/studio-manifest/main_test.go)
- [docs/STUDIO_RELEASE.md](docs/STUDIO_RELEASE.md)
- [docs/assets/qq-group.svg](docs/assets/qq-group.svg)
- [internal/platform/delta/store.go](internal/platform/delta/store.go)
- [internal/platform/update/fallback_test.go](internal/platform/update/fallback_test.go)
- [internal/platform/update/manifest.go](internal/platform/update/manifest.go)
- [scripts/backfill-issue-labels.mjs](scripts/backfill-issue-labels.mjs)
- [scripts/backfill-studio-notes.sh](scripts/backfill-studio-notes.sh)
- [scripts/credit-identities.json](scripts/credit-identities.json)
- [scripts/feedback-sync.fixture.json](scripts/feedback-sync.fixture.json)
- [scripts/feedback-sync.mjs](scripts/feedback-sync.mjs)
- [scripts/feedback-sync.test.mjs](scripts/feedback-sync.test.mjs)
- [scripts/publish-studio-changelog.sh](scripts/publish-studio-changelog.sh)
- [scripts/studio-notes-publish.test.mjs](scripts/studio-notes-publish.test.mjs)
- [scripts/update-acknowledgments.mjs](scripts/update-acknowledgments.mjs)
- [scripts/update-acknowledgments.test.mjs](scripts/update-acknowledgments.test.mjs)
- [scripts/verify-studio-artifacts.sh](scripts/verify-studio-artifacts.sh)

</details>



## Purpose & Scope
This wiki page details the Continuous Integration (CI) pipelines, release automation workflows, validation scripts, security scanners, and deployment protocols defined for the DeepSeek-Reasonix codebase. The scope covers kernel validation (`ci.yml`), Studio frontend/desktop packaging (`studio.yml`), enterprise-grade Authenticode release workflows (`release-studio.yml`), CodeQL static analysis, Cloudflare Worker deployment pipelines, issue/PR automation bots, and project maintenance scripts.

Sources: [.github/workflows/ci.yml:1-134](), [.github/workflows/release-studio.yml:1-132](), [.github/workflows/codeql.yml:1-63]()

---

## 1. CI Architecture & Change Scoping (`ci.yml` & Platform Scoping)

The repository utilizes a smart change-detection pattern to optimize CI execution. Because the project includes separate modules (`desktop/`, `sdk/go/`, `workers/`) alongside the root Go kernel, running heavy tests on unrelated changes is strictly guarded.

### The Changes Detector Job
The `changes` job evaluates the git diff between `HEAD` and the pull request base SHA (or prior push commit) to output boolean flags for downstream jobs: `code`, `desktop`, `sdk`, `scripts`, and `platform` [.github/workflows/ci.yml:32-73]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    C["changes Job [.github/workflows/ci.yml:32-73]"] -->|Git Diff Analysis| F["scripts/ci-platform-scope.sh [.github/workflows/ci.yml:69]"]
    F -->|Outputs Matrix Flags| T["test Job Matrix [.github/workflows/ci.yml:103-113]"]
    T -->|Ubuntu Leg| U["Linux Sandbox & Race Tests [.github/workflows/ci.yml:123-134]"]
    T -->|macOS Leg| M["macOS Kernel Suite"]
    T -->|Windows Leg| W["Windows Kernel Suite"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: CI Change Detection and Platform Scoping Flow.*

Sources: [.github/workflows/ci.yml:32-73](), [.github/workflows/ci.yml:103-113]()

### Studio Validation (`studio.yml`)
The Studio release line introduces an Electron shell and a React Single Page Application (`desktop/frontend-next`) [desktop/frontend-next/](). The `studio.yml` workflow enforces strict UI census invariants, typechecks, and bundle cleanliness tests [.github/workflows/studio.yml:22-83]().
- **Typechecking & Build:** Runs `pnpm typecheck`, `pnpm build`, and tests reducer semantics [.github/workflows/studio.yml:45-71]().
- **Census Verification:** Ensures mutations are explicitly declared via `pnpm census` and fixture reports have not drifted (`pnpm census:verify`) [.github/workflows/studio.yml:54-67]().
- **Bundle Guard:** Asserts that mock fixtures (`MockPort`) never leak into the production distribution bundle by scanning for localization keywords (`dist/`) [.github/workflows/studio.yml:77-82]().

Sources: [.github/workflows/studio.yml:22-83]()

---

## 2. Studio Release Automation (`release-studio.yml`)

Releasing Studio instances is managed via `.github/workflows/release-studio.yml` upon pushing a `studio-vX.Y.Z` tag or via manual workflow dispatch [desktop/cmd/studio-manifest/main.go:25-41]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Tag["push: studio-vX.Y.Z [.github/workflows/release-studio.yml:25-26]"] --> Res["resolve Job [.github/workflows/release-studio.yml:42-87]"]
    Res --> SC["signing-contract Job [.github/workflows/release-studio.yml:105-132]"]
    SC -->|cmd/signpath-contract validate| Build["build Job [.github/workflows/release-studio.yml:133-159]"]
    Build --> Sign["windows-sign-payload [.github/workflows/release-studio.yml:57]"]
    Sign --> Pkg["windows-package [.github/workflows/release-studio.yml:58]"]
    Pkg --> Ver["windows-verify-package [.github/workflows/release-studio.yml:59]"]
    Ver --> Pub["publish Job & studio-manifest [.github/workflows/release-studio.yml:63]"]
    Pub --> Man["desktop/cmd/studio-manifest/main.go:run()"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Studio Release and Windows Authenticode Signing Pipeline.*

### Release Resolution & Signpath Contracts
The `resolve` job validates that the pushed tag matches semantic versioning rules (`studio-vMAJOR.MINOR.PATCH[-PRERELEASE]`) and resides on valid `studio` branch history [.github/workflows/release-studio.yml:57-86](). It also verifies the presence of versioned release notes under `release-notes/studio/` [.github/workflows/release-studio.yml:88-97]().
The `signing-contract` job executes `go run ./cmd/signpath-contract validate` to verify that release signing credentials are exclusively accessed by authorized workflows and files [.github/workflows/release-studio.yml:105-132]().

Sources: [.github/workflows/release-studio.yml:42-132]()

### Windows Authenticode Verification & Manifest Generation
Windows binaries undergo strict two-stage packaging and Authenticode signing. The validation of PE architectures and embedded signatures is enforced by PowerShell scripts [scripts/verify-windows-authenticode.ps1:1-49]().
The `studio-manifest` command-line utility (`desktop/cmd/studio-manifest/main.go`) consumes the built directory of artifacts and writes the release manifest (`latest.json`) [desktop/cmd/studio-manifest/main.go:25-41]().

```go
// desktop/cmd/studio-manifest/main.go
func run(dir, version, tag, deltaDir string, mirrored bool) error {
    // Reads artifacts, calculates sha256 hashes, generates update.Manifest
}
```
As implemented in `desktop/cmd/studio-manifest/main.go`, non-installable portable archives are separated from `Downloads` and `Platforms` arrays to prevent the desktop app updater from failing on non-installable files [desktop/cmd/studio-manifest/main.go:74-106](). Tests verifying manifest correctness reside in `desktop/cmd/studio-manifest/main_test.go` [desktop/cmd/studio-manifest/main_test.go:15-68]().

Sources: [desktop/cmd/studio-manifest/main.go:25-121](), [desktop/cmd/studio-manifest/main_test.go:15-68]()

---

## 3. Automated Bots & Intelligent Workflows

### End-to-End Test Bot (`e2e-bot.yml`)
The e2e bot allows maintainers and collaborators to comment `/e2e` or `/e2e diff` on pull requests to execute regression suites against real LLM backends [.github/workflows/e2e-bot.yml:1-33]().
- **Security Gates:** Gated by author association checks (`OWNER`, `MEMBER`, `COLLABORATOR`) and the `e2e-bot` GitHub environment approval policy [.github/workflows/e2e-bot.yml:23-32]().
- **Harness Execution:** Builds the test runner from `main-v2` to prevent PRs from tampering with their own grader, then checks out and builds the PR head agent binary [.github/workflows/e2e-bot.yml:70-105]().

Sources: [.github/workflows/e2e-bot.yml:1-191]()

### Issue & Pull Request Labeling / Reply Bots
Repository maintenance tasks are automated using custom JavaScript scripts running via GitHub Actions (`actions/github-script`) [.github/workflows/issue-replies.yml:1-116](). The `issue-replies.yml` workflow processes JSON-formatted batch replies to issues and discussions, applying appropriate close reasons (`RESOLVED`, `DUPLICATE`, `OUTDATED`) while honoring GitHub API rate-limit exponential backoffs [.github/workflows/issue-replies.yml:32-114]().

Additionally, the feedback synchronization script (`scripts/feedback-sync.mjs`) aggregates in-app feedback from Reasonix Studio into GitHub issues while sanitizing malicious markdown, breaking code-fence escape sequences, and tracking closing commits [.github/workflows/feedback-sync.yml](), [scripts/feedback-sync.mjs:30-127]().

Sources: [.github/workflows/issue-replies.yml:1-116](), [scripts/feedback-sync.mjs:1-136]()

---

## 4. Security Scanning & Worker Deployments

### CodeQL Static Analysis
Automated code auditing is executed via GitHub Advanced Security CodeQL workflows [.github/workflows/codeql.yml:1-63](). The scanner analyzes Go source code, TypeScript/JavaScript frontends, and GitHub Actions workflow files using the autobuild and query suites on a weekly cron schedule or via pull request triggers [.github/workflows/codeql.yml:6-37]().

Sources: [.github/workflows/codeql.yml:1-63]()

### Cloudflare Workers Deployment (`deploy-crash-worker.yml`)
The crash reporting backend (`workers/crash-report`) and associated D1 databases are continuously deployed via `.github/workflows/deploy-crash-worker.yml` [.github/workflows/deploy-crash-worker.yml:1-60]().
- **Validation:** Executes `npm ci`, `npm run typecheck`, and `npm test` [.github/workflows/deploy-crash-worker.yml:28-33]().
- **Migrations:** Applies D1 database schema migrations via `npm run migrate:diagnostics-v2` [.github/workflows/deploy-crash-worker.yml:34-38]().
- **Deployment & Secrets:** Deploys via `npx wrangler deploy` and securely synchronizes repository webhook secrets (`ALERT_WEBHOOK`) into Cloudflare secret storage [.github/workflows/deploy-crash-worker.yml:39-60]().

Sources: [.github/workflows/deploy-crash-worker.yml:1-60]()

---

## 5. Release-Notes & Validation Scripts

To maintain clean distribution records and contributor credits, the CI pipeline executes a battery of Node.js test scripts validating release notes, changelogs, platform scope scripts, and contributor acknowledgments [.github/workflows/ci.yml:74-92]().
```bash
node --test scripts/linux-install-smoke.test.mjs scripts/studio-artifacts.test.mjs scripts/ci-platform-scope.test.mjs scripts/cli-archive-build.test.mjs scripts/cli-archive-contents.test.mjs scripts/release-credits.test.mjs scripts/update-contributors.test.mjs scripts/update-acknowledgments.test.mjs scripts/markdown-refs.test.mjs scripts/studio-release-notes.test.mjs scripts/publish-cli-pointer.test.mjs scripts/studio-release-flags.test.mjs scripts/studio-notes-publish.test.mjs scripts/withdraw-version.test.mjs scripts/brew-cask-guard.test.mjs scripts/feedback-sync.test.mjs npm/publish.test.mjs
```
These tests run under the `release-notes-scripts` job in `.github/workflows/ci.yml` and act as strict quality gates before merging code changes [.github/workflows/ci.yml:74-92]().

Sources: [.github/workflows/ci.yml:74-92]()

---

# Page: Packaging & Distribution Channels

# Packaging & Distribution Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/setup-certum/action.yml](.github/actions/setup-certum/action.yml)
- [.github/workflows/studio-certum-signing-smoke.yml](.github/workflows/studio-certum-signing-smoke.yml)
- [.github/workflows/withdraw-studio-version.yml](.github/workflows/withdraw-studio-version.yml)
- [.signpath/contracts/release-signing.yml](.signpath/contracts/release-signing.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/signpath-contract/main.go](cmd/signpath-contract/main.go)
- [cmd/signpath-contract/main_test.go](cmd/signpath-contract/main_test.go)
- [cmd/signpath-contract/studio_latest_test.go](cmd/signpath-contract/studio_latest_test.go)
- [desktop/frontend-next/src/port/version.ts](desktop/frontend-next/src/port/version.ts)
- [desktop/frontend-next/src/state/updatewatch.download.test.ts](desktop/frontend-next/src/state/updatewatch.download.test.ts)
- [desktop/frontend-next/src/state/updatewatch.ts](desktop/frontend-next/src/state/updatewatch.ts)
- [desktop/frontend-next/src/ui/Versions.autodownload.interaction.test.tsx](desktop/frontend-next/src/ui/Versions.autodownload.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Versions.interaction.test.tsx](desktop/frontend-next/src/ui/Versions.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Versions.tsx](desktop/frontend-next/src/ui/Versions.tsx)
- [desktop/frontend-next/src/ui/versionFailure.ts](desktop/frontend-next/src/ui/versionFailure.ts)
- [docs/CHECKPOINTS.md](docs/CHECKPOINTS.md)
- [docs/DOCS_STANDARD.md](docs/DOCS_STANDARD.md)
- [docs/MIGRATING.md](docs/MIGRATING.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TASK_CONTRACT.md](docs/TASK_CONTRACT.md)
- [internal/platform/appupdate/cancel_test.go](internal/platform/appupdate/cancel_test.go)
- [internal/platform/appupdate/delta.go](internal/platform/appupdate/delta.go)
- [internal/platform/appupdate/delta_test.go](internal/platform/appupdate/delta_test.go)
- [internal/platform/appupdate/delta_windows_test.go](internal/platform/appupdate/delta_windows_test.go)
- [internal/platform/appupdate/failure.go](internal/platform/appupdate/failure.go)
- [internal/platform/appupdate/install.go](internal/platform/appupdate/install.go)
- [internal/platform/update/apply_darwin_stub.go](internal/platform/update/apply_darwin_stub.go)
- [internal/platform/update/download.go](internal/platform/update/download.go)
- [internal/platform/update/index.go](internal/platform/update/index.go)
- [internal/platform/update/platform_arch_test.go](internal/platform/update/platform_arch_test.go)
- [internal/platform/update/progress.go](internal/platform/update/progress.go)
- [internal/platform/update/resume.go](internal/platform/update/resume.go)
- [internal/platform/update/resume_test.go](internal/platform/update/resume_test.go)
- [internal/platform/update/transport.go](internal/platform/update/transport.go)
- [internal/platform/update/tree_handoff.go](internal/platform/update/tree_handoff.go)
- [internal/platform/update/tree_handoff_other.go](internal/platform/update/tree_handoff_other.go)
- [internal/platform/update/tree_handoff_test.go](internal/platform/update/tree_handoff_test.go)
- [internal/platform/update/tree_handoff_windows.go](internal/platform/update/tree_handoff_windows.go)
- [internal/platform/update/updater.go](internal/platform/update/updater.go)
- [internal/platform/update/withdrawn_test.go](internal/platform/update/withdrawn_test.go)
- [scripts/install-smoke.ps1](scripts/install-smoke.ps1)
- [scripts/sign-certum.ps1](scripts/sign-certum.ps1)
- [scripts/studio-release-flags.sh](scripts/studio-release-flags.sh)
- [scripts/studio-release-flags.test.mjs](scripts/studio-release-flags.test.mjs)
- [scripts/update-versions-index.sh](scripts/update-versions-index.sh)
- [scripts/verify-windows-authenticode.ps1](scripts/verify-windows-authenticode.ps1)
- [scripts/verify-windows-package.ps1](scripts/verify-windows-package.ps1)
- [scripts/windows-signing-lib.ps1](scripts/windows-signing-lib.ps1)
- [scripts/withdraw-version.sh](scripts/withdraw-version.sh)
- [scripts/withdraw-version.test.mjs](scripts/withdraw-version.test.mjs)
- [tools/repolint/docs.go](tools/repolint/docs.go)
- [tools/repolint/docs_test.go](tools/repolint/docs_test.go)

</details>



## Purpose and Scope

The Packaging & Distribution Channels subsystem (located primarily across `npm/`, `scripts/`, and `release-notes/`) governs the cross-platform publication, alias synchronization, release verification, and artifact distribution of Reasonix binaries, the `reasonix` npm launcher, Homebrew taps, and Electron Studio desktop builds. It ensures strict provenance validation (matching git commit SHAs against `reasonixCandidateSha` and `gitHead`), idempotent dist-tag promotion, and automated safety guards for release manifests.

---

## 1. npm & Reasonix Launcher Publishing Pipeline

Reasonix is distributed via the `reasonix` npm launcher ecosystem, which wraps architecture-specific prebuilt Go binaries [npm/publish.mjs:1-120](). The publishing workflow handles semver validation, dist-tag mapping, and multi-package registry synchronization.

### Core Publishing Logic (`npm/publish.mjs`)
- **Version & Dist-Tag Classification**: Parses semantic versions using `parseSemver` [npm/publish.mjs:28-35]() and maps them to npm distribution tags (`latest`, `canary`, `next`) via `distTagForVersion` [npm/publish.mjs:72-77]().
- **Provenance Verification**: Inspects local package metadata (`readLocalPackage`) and registry metadata (`registryPackage`) to verify that `reasonixCandidateSha` and `gitHead` match the expected candidate SHA before registry writes occur [npm/publish.mjs:118-175]().
- **Idempotent Official Release Finalization (`scripts/finalize-npm-official-release.mjs`)**: After initial package upload, `finalize-npm-official-release.mjs` verifies remote provenance across all platform-specific packages (`@reasonix/cli-darwin-*`, `@reasonix/cli-linux-*`, `@reasonix/cli-win32-*`) and converges official dist-tags (`latest`, `canary`, `next`) while safely cleaning up staging tags (`latest-staging`) [scripts/finalize-npm-official-release.mjs:23-107]().

```mermaid
graph TD
    subgraph "Natural Language Space: Publishing Flow"
        [PublishLauncher] --> [VerifyProvenance]
        [VerifyProvenance] --> [CheckDistTags]
        [CheckDistTags] --> [AddOfficialAliases]
        [AddOfficialAliases] --> [CleanupStagingTags]
    end

    subgraph "Code Entity Space: Publishing Modules"
        [VerifyProvenance] --> [registryPackage]
        [CheckDistTags] --> [distTagForVersion]
        [AddOfficialAliases] --> [waitForOfficialAliases]
        [CleanupStagingTags] --> [removeStagingTag]
    end

    [npm/publish.mjs] --> [registryPackage]
    [scripts/finalize-npm-official-release.mjs] --> [waitForOfficialAliases]
```
Sources: [npm/publish.mjs:28-188](), [scripts/finalize-npm-official-release.mjs:23-107]()

---

## 2. CLI Pointer & Release Manifests

Release manifests and CLI upgrade pointers orchestrate how desktop applications and CLI launchers discover newer versions across release channels (`studio-v2.*` vs legacy `1.x`) [docs/ROADMAP.md:17-35]().

### Manifest Validation & Pointers
- **Manifest Scripts**: Validation scripts (`scripts/validate-cli-release-manifest.sh`, `scripts/validate-desktop-release-manifest.sh`) assert that JSON release manifests contain valid architecture targets, matching cryptographic checksums, and proper signature contracts.
- **Pointer Publication**: `scripts/publish-cli-pointer.sh` updates the canonical upgrade pointer files referenced by clients and installers, ensuring atomicity during release promotion.

Sources: [docs/ROADMAP.md:17-35](), [scripts/validate-cli-release-manifest.sh:1-1]()

---

## 3. Homebrew Cask Guard & Tap Management

To support macOS installation via Homebrew (`brew install esengine/reasonix/reasonix`), tap automation manages cask files and quarantine guards.

### Cask Guard Automation (`scripts/brew-cask-guard.mjs`)
- **Quarantine Removal Hooks**: Automatically provisions macOS quarantine removal rules within the Homebrew cask template to bypass Gatekeeper friction for signed standalone binaries.
- **Tap Safety**: Validates cask checksums against GitHub release assets and prevents prerelease channel pollution on official stable taps [docs/ROADMAP.md:24-35]().

```mermaid
graph TD
    subgraph "Natural Language Space: Cask Verification"
        [CaskGuard] --> [CheckChecksums]
        [CheckChecksums] --> [ValidateTapChannel]
        [ValidateTapChannel] --> [ApplyQuarantineRules]
    end

    subgraph "Code Entity Space: Guard Modules"
        [CheckChecksums] --> [scripts/brew-cask-guard.mjs]
        [ValidateTapChannel] --> [scripts/brew-cask-guard.test.mjs]
    end
```
Sources: [docs/ROADMAP.md:24-35](), [scripts/brew-cask-guard.mjs:1-1]()

---

## 4. Release Notes, Studio Content & Release Flags

Release documentation and feature catalogs are bundled directly with release archives and published to Astro documentation hubs.

### Release Notes (`release-notes/studio/`)
- **Studio Release Content**: Files like `release-notes/studio/2.9.0.md` document major user-facing and internal changes—such as splitting the monolithic run strip into modular panels (`Overview`, `Runtime`, `Cache`, `Cost`, `Context`, `Agents`, `Files`, `Jobs`), self-opening window loading sequences, and Git status diff integration [release-notes/studio/2.9.0.md:5-50]().
- **Release Flag Controls**: `scripts/studio-release-flags.sh` configures environment-specific compilation flags (e.g., Authenticode/Certum signing credentials for Windows NSIS installers and electron-builder packaging configurations) [docs/ROADMAP.md:24-35]().

Sources: [release-notes/studio/2.9.0.md:1-50](), [docs/ROADMAP.md:24-35]()

---

## 5. Release Verification Scripts & Test Suites

Robust test harnesses guard release scripts against registry race conditions, stale reads, and unauthorized tag mutations.

### Test Harnesses (`npm/publish.test.mjs`, `scripts/finalize-npm-official-release.test.mjs`)
- **Fake npm Registry**: Tests mock the `npm` CLI interface and simulate multi-minute visibility lags (`visibilityDelayReads`), stale reads, and forbidden mutations (`E403` responses) [scripts/finalize-npm-official-release.test.mjs:13-72](), [npm/publish.test.mjs:42-123]().
- **Idempotency Assertions**: Asserts that rerunning release finalization on an already-converged registry performs zero unnecessary writes (`assert.deepEqual(result.writes, [])`) [scripts/finalize-npm-official-release.test.mjs:95-99]().

```mermaid
graph TD
    subgraph "Natural Language Space: Test Verification"
        [MockRegistry] --> [SimulateLag]
        [SimulateLag] --> [TestIdempotency]
        [TestIdempotency] --> [AssertZeroWrites]
    end

    subgraph "Code Entity Space: Test Modules"
        [MockRegistry] --> [scripts/finalize-npm-official-release.test.mjs]
        [SimulateLag] --> [npm/publish.test.mjs]
        [AssertZeroWrites] --> [npm/publish.mjs]
    end

    [scripts/finalize-npm-official-release.test.mjs] --> [npm/publish.mjs]
```
Sources: [scripts/finalize-npm-official-release.test.mjs:13-133](), [npm/publish.test.mjs:42-197]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [REASONIX.md](REASONIX.md)
- [desktop/frontend-next/src/port/session.ts](desktop/frontend-next/src/port/session.ts)
- [desktop/frontend-next/src/state/idle_prompt.test.ts](desktop/frontend-next/src/state/idle_prompt.test.ts)
- [desktop/frontend-next/src/state/prompts.ts](desktop/frontend-next/src/state/prompts.ts)
- [desktop/frontend-next/src/state/queued.ts](desktop/frontend-next/src/state/queued.ts)
- [desktop/frontend-next/src/state/session.test.ts](desktop/frontend-next/src/state/session.test.ts)
- [desktop/frontend-next/src/state/session.ts](desktop/frontend-next/src/state/session.ts)
- [desktop/frontend-next/src/state/session_types.ts](desktop/frontend-next/src/state/session_types.ts)
- [desktop/frontend-next/src/styles/decorative-tokens.test.ts](desktop/frontend-next/src/styles/decorative-tokens.test.ts)
- [desktop/frontend-next/src/ui/Markdown.plugins.test.tsx](desktop/frontend-next/src/ui/Markdown.plugins.test.tsx)
- [desktop/frontend-next/src/ui/Markdown.tsx](desktop/frontend-next/src/ui/Markdown.tsx)
- [desktop/frontend-next/src/ui/StudioIcon.reveal.test.tsx](desktop/frontend-next/src/ui/StudioIcon.reveal.test.tsx)
- [desktop/frontend-next/src/ui/StudioIcon.tsx](desktop/frontend-next/src/ui/StudioIcon.tsx)
- [desktop/frontend-next/src/ui/Transcript.tsx](desktop/frontend-next/src/ui/Transcript.tsx)
- [desktop/frontend-next/src/ui/autolink.ts](desktop/frontend-next/src/ui/autolink.ts)
- [desktop/frontend-next/src/ui/cards/DiffView.test.ts](desktop/frontend-next/src/ui/cards/DiffView.test.ts)
- [desktop/frontend-next/src/ui/cards/DiffView.tsx](desktop/frontend-next/src/ui/cards/DiffView.tsx)
- [desktop/frontend-next/src/ui/cards/SayCard.tsx](desktop/frontend-next/src/ui/cards/SayCard.tsx)
- [desktop/frontend-next/src/ui/cards/ToolCard.tsx](desktop/frontend-next/src/ui/cards/ToolCard.tsx)
- [desktop/frontend-next/src/ui/cards/ToolCards.state.test.tsx](desktop/frontend-next/src/ui/cards/ToolCards.state.test.tsx)
- [desktop/frontend-next/src/ui/cards/ToolOutput.tsx](desktop/frontend-next/src/ui/cards/ToolOutput.tsx)
- [desktop/frontend-next/src/ui/cards/term-nodes.interaction.test.tsx](desktop/frontend-next/src/ui/cards/term-nodes.interaction.test.tsx)
- [desktop/frontend-next/src/ui/conversation-images.test.tsx](desktop/frontend-next/src/ui/conversation-images.test.tsx)
- [desktop/frontend-next/src/ui/filelinks.ts](desktop/frontend-next/src/ui/filelinks.ts)
- [desktop/frontend-next/src/ui/image-preview.interaction.test.tsx](desktop/frontend-next/src/ui/image-preview.interaction.test.tsx)
- [desktop/frontend-next/src/ui/paired-running.interaction.test.tsx](desktop/frontend-next/src/ui/paired-running.interaction.test.tsx)
- [desktop/frontend-next/src/ui/useConversationFiles.tsx](desktop/frontend-next/src/ui/useConversationFiles.tsx)
- [desktop/frontend-next/src/ui/workbench-file-request-once.interaction.test.tsx](desktop/frontend-next/src/ui/workbench-file-request-once.interaction.test.tsx)
- [docs/GUIDE.md](docs/GUIDE.md)
- [docs/GUIDE.zh-CN.md](docs/GUIDE.zh-CN.md)
- [docs/SESSION_MEMORY_RETRIEVAL.md](docs/SESSION_MEMORY_RETRIEVAL.md)
- [docs/SPEC.md](docs/SPEC.md)
- [internal/assembly/boot/migration_backup_effect_test.go](internal/assembly/boot/migration_backup_effect_test.go)
- [internal/base/netclient/dialer_test.go](internal/base/netclient/dialer_test.go)
- [internal/session/control/git_push_test.go](internal/session/control/git_push_test.go)
- [internal/state/memory/migration_backup.go](internal/state/memory/migration_backup.go)
- [internal/state/memory/migration_backup_test.go](internal/state/memory/migration_backup_test.go)
- [reasonix.example.toml](reasonix.example.toml)
- [tools/covergate/baseline.json](tools/covergate/baseline.json)
- [tools/repolint/baseline.json](tools/repolint/baseline.json)
- [tools/repolint/main.go](tools/repolint/main.go)
- [tools/repolint/size.go](tools/repolint/size.go)
- [tools/repolint/size_test.go](tools/repolint/size_test.go)
- [tools/repolint/source.go](tools/repolint/source.go)
- [tools/repolint/source_test.go](tools/repolint/source_test.go)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the Reasonix engine. It serves as a technical reference for the internal architecture, data flow, configuration systems, frontend ports, and core abstractions of the codebase.

---

## 1. Core Architecture & Session Storage

### DAG Session Log
An append-only event stream used to persist conversation transcripts and state transitions. Unlike flat message files, schema-2 logs maintain lineage headers, allowing session branches, forks, and rewinds without corrupting sibling history.
* **Code Pointers**: `agent.Session` [REASONIX.md:9-10](), session state DAG log [desktop/frontend-next/src/state/session.ts:162-166]()

### Workspace Lease
A concurrency control mechanism that ensures multiple processes or threads do not write to the same project workspace concurrently. It supports modes such as `strict` (default) and `optimistic` (where a writer declaring no path does not hold the whole workspace against other sessions).
* **Code Pointers**: Workspace lease configuration [docs/GUIDE.md:73-73](), workspace lease wire definition [desktop/frontend-next/src/port/wire.ts:31-31]()

### Write Authority
The exclusive privilege of a running controller or agent generation to commit modifications to disk transcripts and workspace files. When a runtime rebuild occurs or a session forks, write authority is revoked from the draining generation to prevent race conditions.
* **Code Pointers**: Concurrency control and parallel writers [docs/GUIDE.md:72-72](), project memory conventions [REASONIX.md:33-38]()

### Cache-Stable Prefix
The static head of conversation contexts, including the system prompt, discovered project memory (`REASONIX.md`), and the core tool index. Keeping this prefix byte-identical across turns maximizes prefix-cache hits on DeepSeek and Anthropic endpoints.
* **Code Pointers**: Project memory standing instructions [REASONIX.md:3-5](), cache-first invariants [REASONIX.md:25-28]()

### Trusted State
The validated object cache and file ID mappings maintained by the state manager (`internal/state`), guaranteeing that cached artifacts reference verified disk states rather than unvalidated memory structures.
* **Code Pointers**: State management package [docs/SPEC.md:51-52](), configuration paths [docs/GUIDE.md:40-42]()

Sources: [REASONIX.md:3-38](), [docs/GUIDE.md:40-73](), [docs/SPEC.md:51-52](), [desktop/frontend-next/src/port/wire.ts:31-31](), [desktop/frontend-next/src/state/session.ts:162-166]()

---

## 2. Natural Language to Code Entity Mapping: Session & Storage

The following diagram bridges natural language storage concepts to their concrete Go and TypeScript data structures and files.

**Diagram: "SessionStorageAndWriteAuthorityMapping"**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Log["DAG_Session_Log"]
        NL_Lease["Workspace_Lease"]
        NL_Auth["Write_Authority"]
    end

    subgraph "Code Entity Space"
        Sess["SessionState \n desktop/frontend-next/src/state/session.ts:37-62"]
        WL["WorkspaceLease Wire DTO \n desktop/frontend-next/src/port/wire.ts:31-31"]
        Ctrl["Controller Runtime Guard \n REASONIX.md:33-38"]
    end

    NL_Log --> Sess
    NL_Lease --> WL
    NL_Auth --> Ctrl
```
Sources: [REASONIX.md:33-38](), [desktop/frontend-next/src/state/session.ts:37-62](), [desktop/frontend-next/src/port/wire.ts:31-31]()

---

## 3. Execution, Evidence & Quality

### Evidence Gating
A mandatory validation mechanism requiring writers and agents to establish concrete acceptance criteria and verify their changes before signing off on steps. The host blocks task completion or state-changing tools if verification evidence or operation prerequisites are missing.
* **Code Pointers**: Tool execution validation [desktop/frontend-next/src/ui/cards/ToolCard.tsx:88-92](), outcome resolution [desktop/frontend-next/src/ui/cards/outcome.ts]()

### Receipts
Detailed per-request token usage, cost valuations, and verification logs emitted during agent turns and displayed in transcript scrollbacks or TUI widgets.
* **Code Pointers**: Turn usage display config [docs/GUIDE.md:64-64](), example configuration [reasonix.example.toml:17-17]()

### Quality Floor
A baseline configuration policy established by agent presets and token modes. It controls strictness settings such as plan mode enforcement, required verification evidence, and compaction triggers.
* **Code Pointers**: Agent options and compaction ratio [docs/GUIDE.md:74-74](), configuration specs [reasonix.example.toml:62-62]()

### Lazy Toolset
An optimization state machine used by the Model Context Protocol (MCP) host and plugin registry. It defers full schema loading and tool enumeration for secondary plugins until an explicit match or cache miss occurs, reducing initial prompt weight.
* **Code Pointers**: MCP and tool startup limits [docs/GUIDE.md:96-97](), config options [reasonix.example.toml:104-106]()

### Output Budget
The strict limit placed on model response length per turn (`max_output_tokens`), used for ordinary coding cost control or heavy reasoning loops without modifying the auto-compaction ratio.
* **Code Pointers**: Output token configuration [docs/GUIDE.md:75-79](), configuration limits [reasonix.example.toml:98-102]()

Sources: [docs/GUIDE.md:64-79](), [reasonix.example.toml:17-106](), [desktop/frontend-next/src/ui/cards/ToolCard.tsx:88-92]()

---

## 4. Natural Language to Code Entity Mapping: Execution & Evidence

The following diagram maps execution controls and evidence verification rules to their concrete implementation classes and test suites.

**Diagram: "EvidenceGatingAndTurnOrchestrationMapping"**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Gate["Evidence_Gating"]
        NL_Turn["Agent_Turn_And_Seal"]
        NL_Effect["Effect_Test_Spec"]
    end

    subgraph "Code Entity Space"
        Seal["sealTurn \n desktop/frontend-next/src/state/session.ts:84-114"]
        Test["sealTurn Test Suite \n desktop/frontend-next/src/state/session.test.ts:48-94"]
        Effect["effect_test.go Pattern \n REASONIX.md:29-32"]
    end

    NL_Gate --> Seal
    NL_Turn --> Test
    NL_Effect --> Effect
```
Sources: [REASONIX.md:29-32](), [desktop/frontend-next/src/state/session.ts:84-114](), [desktop/frontend-next/src/state/session.test.ts:48-94]()

---

## 5. Tools, Plugins & Extensions

### Extension Sidecar
An out-of-process auxiliary binary managed by the extension runtime. Sidecars communicate with Reasonix via JSON-RPC / `rpcwire` protocols, providing isolated hooks, UI enhancements, and custom proxy logic.
* **Code Pointers**: Extension runtime sidecar tests [internal/assembly/boot/extension_sidecar_test.go:28-28](), plugin timeout configuration [docs/GUIDE.md:151-153]()

### Permission Gate
A security policy engine that evaluates tool execution requests against configured rules (`allow`, `ask`, `deny`). Determines whether a tool runs automatically or prompts the user via decision surfaces.
* **Code Pointers**: Permissions configuration block [docs/GUIDE.md:123-127](), permission modes in example config [reasonix.example.toml:132-136]()

### WireEvent
The foundational protocol DTO transmitted from the kernel to frontends (TUI, Serve SSE, Electron Desktop) representing updates like text deltas, tool dispatches, execution receipts, and compaction notices.
* **Code Pointers**: WireEvent kind definitions [desktop/frontend-next/src/port/wire.ts:4-43](), session reducer event mapping [desktop/frontend-next/src/state/session.ts:162-166]()

Sources: [docs/GUIDE.md:123-153](), [reasonix.example.toml:132-136](), [internal/assembly/boot/extension_sidecar_test.go:28-28](), [desktop/frontend-next/src/port/wire.ts:4-43](), [desktop/frontend-next/src/state/session.ts:162-166]()

---

## 6. Frontend, Ports & Drivers

### AgentPort
The desktop client interface representing the IPC and method surface for driving a specific agent session, handling transcript queries, approvals, answers, rewinds, and workspace attachments.
* **Code Pointers**: AgentPort method parameters [desktop/frontend-next/src/ui/Transcript.tsx:5-5](), session transcript bindings [desktop/frontend-next/src/ui/Transcript.tsx:88]()

### HubPort
The high-level server interface managing multiple workspaces, session trees, sweep routines, device pairing, and global settings across the desktop application shell.
* **Code Pointers**: Desktop architecture specification [docs/GUIDE.md:133-146](), desktop application structure [reasonix.example.toml:23-28]()

### Sub-agent Isolation
A hierarchical delegation boundary where child agents operate within sandboxed task parameters and token constraints, reporting outcomes back to the parent runner through event scoping.
* **Code Pointers**: Subagent concurrency and depth limits [docs/GUIDE.md:70-71](), configuration attributes [reasonix.example.toml:71-72]()

Sources: [docs/GUIDE.md:70-146](), [reasonix.example.toml:23-72](), [desktop/frontend-next/src/ui/Transcript.tsx:5-88]()

---

## 7. Validation, Testing & Configuration

### Effect Test
An executable specification pattern ensuring performance and architectural features are validated at their real boundaries (provider request, frontend sink, or trajectory) through real boot assembly rather than mocked components.
* **Code Pointers**: Effect test engineering rule [REASONIX.md:29-32](), perseveration effect test [internal/assembly/boot/migration_backup_effect_test.go]()

### Repolint Baseline
A quality and compliance gating mechanism that enforces codebase invariants, layout rules, complexity caps, size limits, and comment styles across source files and documentation.
* **Code Pointers**: Repolint limits configuration [tools/repolint/baseline.json:2-32](), target rule validation [tools/repolint/baseline.json:33-268]()

### Studio Manifest
The distribution and release specification used by the Electron desktop shell, packaging assets, update transport hubs, and code-signing pipelines for multi-platform delivery.
* **Code Pointers**: Build and distribution configuration [reasonix.example.toml:23-28](), desktop release workflows in CI templates [docs/GUIDE.md:133-146]()

Sources: [REASONIX.md:29-32](), [docs/GUIDE.md:133-146](), [reasonix.example.toml:23-28](), [tools/repolint/baseline.json:2-268](), [internal/assembly/boot/migration_backup_effect_test.go]()