# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/generate_star_history.py](.github/scripts/generate_star_history.py)
- [.github/workflows/update-star-history.yml](.github/workflows/update-star-history.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [OAUTH.md](OAUTH.md)
- [README.md](README.md)
- [changelog/index.json](changelog/index.json)
- [changelog/v0.81.3.json](changelog/v0.81.3.json)
- [changelog/v0.81.4.json](changelog/v0.81.4.json)
- [changelog/v0.81.5.json](changelog/v0.81.5.json)
- [changelog/v0.81.6.json](changelog/v0.81.6.json)
- [changelog/v0.81.7.json](changelog/v0.81.7.json)
- [changelog/v0.82.0.json](changelog/v0.82.0.json)
- [changelog/v0.83.0.json](changelog/v0.83.0.json)
- [changelog/v0.84.0.json](changelog/v0.84.0.json)
- [crates/jcode-app-core/Cargo.toml](crates/jcode-app-core/Cargo.toml)
- [crates/jcode-base/Cargo.toml](crates/jcode-base/Cargo.toml)
- [crates/jcode-base/src/lib.rs](crates/jcode-base/src/lib.rs)
- [crates/jcode-tui/Cargo.toml](crates/jcode-tui/Cargo.toml)
- [docs/images/star-history.svg](docs/images/star-history.svg)
- [scripts/bench_headless_memory.py](scripts/bench_headless_memory.py)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



`jcode` is a high-performance, native AI coding agent harness engineered for deep terminal integration, rapid rendering, and multi-model orchestration [README.md:11-13](), [Cargo.toml:1-5](). Implemented entirely in Rust, it supports interactive TUI sessions, headless background agent swarms, and non-interactive CLI workflows [src/lib.rs:11-24](), [src/main.rs:105-145]().

## Key Capabilities

*   **High Performance & Low Memory Footprint**: Optimized memory management via `jemalloc` and allocator tuning (`malloc_conf`), yielding low memory overhead (~32.9 MB baseline for an idle session) [README.md:76-78](), [src/main.rs:1-26]().
*   **Multi-Model Orchestration**: Native integration with Anthropic, OpenAI, Google Gemini, OpenRouter, and AWS Bedrock through direct API keys or OAuth subscription flows [Cargo.toml:53-67](), [OAUTH.md:1-24]().
*   **Rich Tool Ecosystem**: Over 30 built-in tools covering file manipulation (`read`, `write`, `edit`), structural search (`agentgrep`), shell execution (`bash`), web fetching, and browser automation [README.md:4](), [Cargo.lock:32-42]().
*   **Swarm Multi-Agent Coordination**: Autonomous collaboration across multiple agent sessions sharing repositories via `crates/jcode-swarm-core` [README.md:110-125](), [Cargo.toml:39-39]().
*   **Persistent Memory & Compaction**: Short-term token context budgeting (`crates/jcode-compaction-core`) and long-term vector embeddings (`crates/jcode-embedding`) [Cargo.toml:18-18](), [Cargo.toml:26-26]().

Sources: [README.md:11-98](), [Cargo.toml:1-67](), [src/lib.rs:11-24](), [src/main.rs:1-26]()

## Workspace Layout and Crate Architecture

The `jcode` project is structured as a Cargo workspace enforcing strict compile-isolation boundaries. It decouples foundational types, core business logic, presentation layers, and provider backends into dedicated modular crates [Cargo.toml:8-93]().

| Crate | Responsibility | Key Entities / Path |
| :--- | :--- | :--- |
| **`jcode-base`** | Downward-closed foundational layer: config, auth, session, memory, protocol, and base types. | `crates/jcode-base/src/lib.rs` [crates/jcode-base/src/lib.rs:1-112]() |
| **`jcode-app-core`** | Non-presentation business logic, server socket handling, agent turn loop, and tools. | `crates/jcode-app-core/Cargo.toml` [crates/jcode-app-core/Cargo.toml:1-15]() |
| **`jcode-tui`** | Terminal user interface presentation layer, ratatui widgets, and rendering pipelines. | `crates/jcode-tui/Cargo.toml` [crates/jcode-tui/Cargo.toml:1-19]() |
| **Provider Crates** | Specialized model backends (`jcode-provider-anthropic`, `jcode-provider-openai`, etc.). | `Cargo.toml` [Cargo.toml:53-67]() |

Title: "Workspace Compile-Isolation and Crate Layers"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept["Workspace & Compile Isolation"]
    end

    subgraph "Code Entity Space"
        Root["jcode Root Crate src/lib.rs"]
        TUI["jcode-tui crates/jcode-tui"]
        AppCore["jcode-app-core crates/jcode-app-core"]
        Base["jcode-base crates/jcode-base/src/lib.rs"]
        Providers["Provider Crates crates/jcode-provider-*"]

        Root -- "pub use jcode_tui::*" --> TUI
        TUI -- "depends on" --> AppCore
        AppCore -- "depends on" --> Base
        Base -- "depends on" --> Providers
    end

    Concept --> Root
```
Sources: [Cargo.toml:8-93](), [src/lib.rs:11-24](), [crates/jcode-base/src/lib.rs:1-112](), [crates/jcode-app-core/Cargo.toml:1-15]()

Title: "Intent to Agent Dispatch Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User TUI Input or CLI Command"]
    end

    subgraph "Code Entity Space"
        CliStartup["cli::startup::run src/lib.rs:31-33"]
        TuiApp["jcode_tui App crates/jcode-tui"]
        Server["Server handle_client crates/jcode-app-core"]
        AgentRuntime["Agent Runtime crates/jcode-agent-runtime"]

        CliStartup --> TuiApp
        TuiApp -- "Request::Message" --> Server
        Server -- "run_turn" --> AgentRuntime
    end

    UserIntent --> CliStartup
```
Sources: [src/lib.rs:29-33](), [Cargo.toml:8-93]()

## Child Sections and Detailed Guides

For deeper technical specifications, see the child pages:

*   **[Getting Started](#1.1)** — Installation (`install.sh`, PowerShell, Homebrew, source build), first-run setup, CLI modes (`tui`, `serve`, `connect`, `run`, `login`), setup hints, and hotkey integration.
*   **[Configuration Reference](#1.2)** — Complete reference for `~/.jcode/config.toml` and `jcode-config-types`: compaction modes, display options, safety policies, MCP entries, keybindings, lifecycle hooks, and environment overrides.
*   **[Workspace Crate Map](#1.3)** — Detailed guide to crate decomposition (`jcode-base`, `jcode-app-core`, `jcode-tui`, utility crates) and compile-isolation rules.

Sources: [Cargo.toml:8-93](), [README.md:1-47]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/notifications.rs](crates/jcode-app-core/src/notifications.rs)
- [crates/jcode-app-core/src/tool/skill.rs](crates/jcode-app-core/src/tool/skill.rs)
- [crates/jcode-setup-hints/src/cli_launch_hints.rs](crates/jcode-setup-hints/src/cli_launch_hints.rs)
- [crates/jcode-setup-hints/src/launch_hotkeys.rs](crates/jcode-setup-hints/src/launch_hotkeys.rs)
- [crates/jcode-setup-hints/src/lib.rs](crates/jcode-setup-hints/src/lib.rs)
- [crates/jcode-setup-hints/src/linux_env.rs](crates/jcode-setup-hints/src/linux_env.rs)
- [crates/jcode-setup-hints/src/macos_launcher.rs](crates/jcode-setup-hints/src/macos_launcher.rs)
- [crates/jcode-setup-hints/src/macos_launcher_tests.rs](crates/jcode-setup-hints/src/macos_launcher_tests.rs)
- [crates/jcode-setup-hints/src/macos_terminal.rs](crates/jcode-setup-hints/src/macos_terminal.rs)
- [crates/jcode-setup-hints/src/setup_hints_tests.rs](crates/jcode-setup-hints/src/setup_hints_tests.rs)
- [crates/jcode-setup-hints/src/windows_hotkeys.rs](crates/jcode-setup-hints/src/windows_hotkeys.rs)
- [crates/jcode-setup-hints/src/windows_setup.rs](crates/jcode-setup-hints/src/windows_setup.rs)
- [scripts/check_powershell_syntax.ps1](scripts/check_powershell_syntax.ps1)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install_release.sh](scripts/install_release.sh)
- [scripts/lib/configure_path.sh](scripts/lib/configure_path.sh)
- [scripts/setup_friction_eval.sh](scripts/setup_friction_eval.sh)
- [scripts/test_install_conversion.sh](scripts/test_install_conversion.sh)
- [scripts/test_install_release_metadata.sh](scripts/test_install_release_metadata.sh)
- [scripts/test_windows_launcher_install.ps1](scripts/test_windows_launcher_install.ps1)
- [scripts/test_windows_setup_evaluation.ps1](scripts/test_windows_setup_evaluation.ps1)
- [scripts/uninstall.ps1](scripts/uninstall.ps1)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [telemetry-worker/conversion.sql](telemetry-worker/conversion.sql)
- [telemetry-worker/migrations/0020_install_conversion_funnel.sql](telemetry-worker/migrations/0020_install_conversion_funnel.sql)
- [tests/support/notification_reaping.rs](tests/support/notification_reaping.rs)

</details>



This page provides technical documentation for the installation, initial configuration, and primary execution modes of `jcode`. It details the architecture of the installation scripts, release build processes, CLI invocation modes, first-run setup hints, and platform integration handlers.

## Installation

`jcode` distributes as a single binary via platform-specific scripts, managing an immutable version store under `~/.jcode/builds/` on Unix or `%LOCALAPPDATA%\jcode\builds` on Windows to support atomic updates and rollbacks.

### Shell Script (macOS/Linux)
The Unix installer `scripts/install.sh` discovers the operating system and architecture, fetches release binaries from GitHub or cached release metadata, and updates shell profiles.

1.  **Platform Detection**: Uses `uname -s` and `uname -m` to select architecture-specific artifacts such as `jcode-linux-x86_64`, `jcode-linux-aarch64`, `jcode-macos-aarch64`, or `jcode-macos-x86_64` [scripts/install.sh:90-141]().
2.  **Directory Hierarchy**: Installs versioned binaries into `~/.jcode/builds/versions/<hash>/` and updates `stable` and `current` symlinks [scripts/install_release.sh:6-9]().
3.  **PATH Persistence**: Links the launcher binary at `$HOME/.local/bin/jcode` and automatically configures shell configuration files via `scripts/lib/configure_path.sh` [scripts/install.sh:148-149, scripts/install_release.sh:150-152]().
4.  **Telemetry Funnel**: Reports installation stages (`platform_detection`, `release_lookup`, `installer_finish`) to `https://telemetry.jcode.sh/v1/event` when telemetry is active and a valid conversion UUID is present [scripts/install.sh:44-63]().

Sources: [scripts/install.sh:1-210](), [scripts/install_release.sh:1-152]()

### Windows PowerShell
The Windows installer (`scripts/install.ps1`) manages installation under `%LOCALAPPDATA%\jcode\bin` and handles Windows-specific path integration.

1.  **Architecture Resolution**: Selects between `jcode-windows-x86_64` and `jcode-windows-aarch64`, with support for emulated x64 PowerShell instances running on Windows ARM64 [scripts/install.ps1:80-84]().
2.  **Environment Broadcast**: Updates the user `Path` environment variable and broadcasts `WM_SETTINGCHANGE` to notify active desktop sessions [scripts/test_windows_launcher_install.ps1:57-71]().
3.  **Hotkey Management**: Configures optional global launch hotkeys via `run_windows_hotkey_listener` [crates/jcode-setup-hints/src/windows_setup.rs:60-61]().

Sources: [scripts/install.ps1:1-1182](), [crates/jcode-setup-hints/src/windows_setup.rs:59-62]()

### Source Build and Release Script
Developers compile `jcode` from source using Cargo via `scripts/install_release.sh`.

1.  **Release Profiles**: Defaults to the `release-lto` profile or a fast non-LTO build via the `--fast` flag [scripts/install_release.sh:14-36]().
2.  **Metadata Injection**: Injects Git commit hashes, dirty flags, and build timestamps into the compiled binary via `JCODE_BUILD_GIT_HASH` and related variables [scripts/install_release.sh:41-66]().
3.  **Daemon Reload**: Invokes `server reload` to seamlessly migrate active headless or swarm sessions onto the newly installed binary [scripts/install_release.sh:138-142]().

Sources: [scripts/install_release.sh:1-152]()

### Uninstallation
The uninstallation scripts (`scripts/uninstall.sh` and `scripts/uninstall.ps1`) remove installed binaries and build directories while preserving user configuration, authentication data, and session logs by default unless `--purge` is passed [scripts/uninstall.sh:2-10](), [scripts/uninstall.ps1:5-7]().

Sources: [scripts/uninstall.sh:1-187](), [scripts/uninstall.ps1:1-419]()

## CLI Execution Modes

The `jcode` command-line interface dispatches execution into distinct operational modes depending on command arguments.

| Mode | Command | Description | Implementation Target |
| :--- | :--- | :--- | :--- |
| **TUI** | `jcode connect` | Interactive Terminal User Interface client session. | `tui_launch::run_client` |
| **Serve** | `jcode serve` | Background server daemon managing multi-client sockets. | `server::Server::run` |
| **Run** | `jcode run` | Headless single-message execution yielding JSON or text. | `commands::run_single_message_command` |
| **Login** | `jcode login` | PKCE OAuth2 and API key credential configuration. | `login::run_login` |
| **Self-Dev** | `jcode self-dev` | Development harness and canary build environment. | `selfdev::run_self_dev` |
| **API Bridge**| `jcode api-bridge` | Stable harness API translator and NDJSON proxy. | `hot_exec::run_api_bridge` |

Sources: [scripts/install_release.sh:120-142]()

#### Diagram: "CLI Dispatch and Setup Integration"
```mermaid
graph TD
    subgraph "Code Entity Space"
        RM["run_main(Args)"] --> MATCH{"args.command"}
        MATCH -- "Serve" --> SRV["Server::run()"]
        MATCH -- "Login" --> LIN["run_login()"]
        MATCH -- "Connect" --> TUI["run_client()"]
        MATCH -- "SelfDev" --> SDV["run_self_dev()"]
    end
    subgraph "Natural Language Space"
        SRV --> |"Background Daemon"| B["Serve Mode"]
        LIN --> |"Credential Setup"| C["Login Mode"]
        TUI --> |"Interactive Terminal UI"| D["TUI Mode"]
        SDV --> |"Canary Self-Development"| E["Self-Dev Mode"]
    end
```
Sources: [scripts/install_release.sh:120-142]()

## First-Run Setup Hints and Launcher Integration

On initial startup, `jcode` checks and persists platform setup state using `SetupHintsState` within `~/.jcode/setup_hints.json` [crates/jcode-setup-hints/src/lib.rs:6-9, 64-128]().

*   **macOS**: Evaluates terminal preferences via `effective_macos_terminal` in `macos_terminal.rs` [crates/jcode-setup-hints/src/macos_terminal.rs:100-106]() and installs global hotkey listeners (`Cmd+;`, `Cmd+'`, `Cmd+Shift+'`) via `install_macos_app_launcher` [crates/jcode-setup-hints/src/lib.rs:39]().
*   **Linux**: Automatically configures compositor global keybindings (e.g., niri integration) using binding helpers in `linux_niri.rs` [crates/jcode-setup-hints/src/lib.rs:37]().
*   **Windows**: Sets up Alt launch hotkeys and Copilot-key integration (`Win+Shift+F23`) via `windows_setup` [crates/jcode-setup-hints/src/windows_setup.rs:77-128]().

#### Diagram: "TUI Startup and Setup Hints Flow"
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["run_client()"] --> B["startup_hints_for_launch(&state)"]
        B --> C["SetupHintsState"]
        C --> D["linux_niri::chord_to_niri_bind()"]
        C --> E["windows_setup::primary_hotkey_display()"]
        C --> F["macos_terminal::effective_macos_terminal()"]
    end
    subgraph "Natural Language Space"
        B --> |"Startup Notification"| G["User Display Hint"]
        D --> |"Wayland Compositor Binds"| H["Niri Hotkey Integration"]
        E --> |"Windows Hotkey Setup"| I["Win32/Copilot Integration"]
        F --> |"Terminal Detection"| J["macOS Terminal Preference"]
    end
```
Sources: [crates/jcode-setup-hints/src/lib.rs:64-128](), [crates/jcode-setup-hints/src/macos_terminal.rs:100-106](), [crates/jcode-setup-hints/src/windows_setup.rs:77-128]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-base/src/config.rs](crates/jcode-base/src/config.rs)
- [crates/jcode-base/src/config/config_file.rs](crates/jcode-base/src/config/config_file.rs)
- [crates/jcode-base/src/config/default_file.rs](crates/jcode-base/src/config/default_file.rs)
- [crates/jcode-base/src/config/display_summary.rs](crates/jcode-base/src/config/display_summary.rs)
- [crates/jcode-base/src/config/env_overrides.rs](crates/jcode-base/src/config/env_overrides.rs)
- [crates/jcode-base/src/config_tests.rs](crates/jcode-base/src/config_tests.rs)
- [crates/jcode-config-types/src/display.rs](crates/jcode-config-types/src/display.rs)
- [crates/jcode-config-types/src/lib.rs](crates/jcode-config-types/src/lib.rs)
- [scripts/check_code_size_budget.py](scripts/check_code_size_budget.py)
- [scripts/check_panic_budget.py](scripts/check_panic_budget.py)
- [scripts/check_swallowed_error_budget.py](scripts/check_swallowed_error_budget.py)
- [scripts/check_test_size_budget.py](scripts/check_test_size_budget.py)
- [scripts/check_wildcard_reexport_budget.py](scripts/check_wildcard_reexport_budget.py)
- [scripts/code_size_budget.json](scripts/code_size_budget.json)
- [scripts/panic_budget.json](scripts/panic_budget.json)
- [scripts/swallowed_error_budget.json](scripts/swallowed_error_budget.json)
- [scripts/test_size_budget.json](scripts/test_size_budget.json)
- [scripts/wildcard_reexport_budget.json](scripts/wildcard_reexport_budget.json)

</details>



This page provides a complete technical reference for the `jcode` configuration system, governing `~/.jcode/config.toml` (or `$JCODE_HOME/config.toml`), `jcode-config-types`, runtime reloading, environment overrides, compaction modes, display settings, safety controls, MCP options, keybindings, and lifecycle hooks.

---

## Configuration Architecture & Cache Reload

The configuration is managed by a thread-safe, reloadable process cache [crates/jcode-base/src/config.rs:21-28](). Instead of reading disk and parsing TOML on every frame or request, callers access settings via `Config::load()` or cached references, which check file metadata and environment variable fingerprints at a throttling interval (`CONFIG_CACHE_CHECK_INTERVAL` set to 500ms in production and `Duration::ZERO` in tests) [crates/jcode-base/src/config.rs:24-28]().

File operations distinguish between read-only rendering, strict parsing (`load_strict`), and update operations (`load_for_update`) which avoid converting parse errors into defaults or baking transient environment overrides back to disk [crates/jcode-base/src/config/config_file.rs:11-47]().

**Configuration Initialization and Distribution**
```mermaid
graph TD
    subgraph "Filesystem Space"
        CONFIG_FILE["~/.jcode/config.toml"]
        ENV_VARS["Environment Variables"]
    end

    subgraph "Code Entity Space"
        LOAD_FN["Config::load()"]
        CACHE["static CONFIG_CACHE: LazyLock<RwLock<ConfigCache>>"]
        APPLY_ENV["Config::apply_env_overrides()"]
        DEFAULT_TEMPLATE["Config::default_config_file_contents()"]
    end

    subgraph "Subsystem Consumers"
        COMPACTION["CompactionManager"]
        TUI_KEYS["crates/jcode-tui/src/tui/keybind.rs"]
        SAFETY["SafetyConfig"]
        PROVIDER["ProviderConfig"]
        HOOKS["HooksConfig"]
    end

    CONFIG_FILE --> LOAD_FN
    ENV_VARS --> APPLY_ENV
    LOAD_FN --> APPLY_ENV
    APPLY_ENV --> CACHE
    DEFAULT_TEMPLATE -- "Writes to" --> CONFIG_FILE
    CACHE -- "config()" --> COMPACTION
    CACHE -- "config()" --> TUI_KEYS
    CACHE -- "config()" --> SAFETY
    CACHE -- "config()" --> PROVIDER
    CACHE -- "config()" --> HOOKS
```
Sources: [crates/jcode-base/src/config.rs:187-213](), [crates/jcode-base/src/config/env_overrides.rs:3-9](), [crates/jcode-base/src/config/default_file.rs:4-22](), [crates/jcode-base/src/config/config_file.rs:11-47]()

---

## Compaction Modes and Settings

Compaction controls how the agent manages its context window as token usage grows. `jcode` supports strategies defined in the `CompactionMode` enum [crates/jcode-config-types/src/lib.rs:17-28]().

| Mode | Key | Description |
| :--- | :--- | :--- |
| **Reactive** | `reactive` | Compacts when context hits a fixed threshold (default) [crates/jcode-config-types/src/lib.rs:20-23](). |
| **Proactive** | `proactive` | Compacts early based on predicted token growth rate [crates/jcode-config-types/src/lib.rs:24-25](). |
| **Semantic** | `semantic` | Compacts based on semantic topic shifts and relevance scoring [crates/jcode-config-types/src/lib.rs:26-27](). |

### Parameters
Parsing and string conversion are implemented via `CompactionMode::parse` and `CompactionMode::as_str` [crates/jcode-config-types/src/lib.rs:30-47](). These settings reside under the `[compaction]` table, alongside OpenAI-specific native compaction settings [crates/jcode-base/src/config.rs:129-130](), [crates/jcode-base/src/config/display_summary.rs:94-95]().

Sources: [crates/jcode-config-types/src/lib.rs:17-47](), [crates/jcode-base/src/config.rs:128-130]()

---

## Display Options

The `[display]` section governs visual presentation, diff rendering, animations, and TUI features, structured via `DisplayConfig` [crates/jcode-config-types/src/display.rs:10-127]().

- **Diff Display Mode (`diff_mode`)**: Controls how file edits are rendered. Options include `off`, `inline` (default), `full-inline`, and `file` (side panel diff synced to scroll position) [crates/jcode-config-types/src/lib.rs:68-90]().
- **Diagram Display Mode (`diagram_mode`)**: Configures rendering for Mermaid diagrams (`none`/`inline`/`off`, `margin`, or `pinned`) [crates/jcode-config-types/src/lib.rs:165-181]().
- **Markdown Spacing (`markdown_spacing`)**: Controls vertical spacing (`compact` vs `document`) [crates/jcode-config-types/src/lib.rs:192-200]().
- **LaTeX Rendering (`latex_rendering`)**: Options are `none`, `unicode`, or `image` (typeset PNG via terminal image protocols) [crates/jcode-config-types/src/lib.rs:203-213]().

Sources: [crates/jcode-config-types/src/lib.rs:68-213](), [crates/jcode-config-types/src/display.rs:10-127]()

---

## Safety, Features and MCP Entries

The `SafetyConfig`, `FeatureConfig`, and `ToolsConfig` manage execution permissions, background integrations, and Model Context Protocol (MCP) server bindings [crates/jcode-base/src/config.rs:6-16]().

- **Memory Integration**: Configured via feature flags controlling embedding-based fact retrieval [crates/jcode-base/src/config.rs:115]().
- **Swarm Coordination**: Governed by the `[agents]` table (`swarm_spawn_mode`, `swarm_max_concurrent_agents`, defaulting to 32 live workers) [crates/jcode-base/src/config_tests.rs:149-188]().
- **MCP Tools**: Managed via `tools.mcp_tools` (`McpToolsMode`) and token thresholds determining when dynamic tool schemas are injected or truncated [crates/jcode-base/src/config/env_overrides.rs:133-162]().

Sources: [crates/jcode-base/src/config.rs:6-16](), [crates/jcode-base/src/config_tests.rs:149-188](), [crates/jcode-base/src/config/env_overrides.rs:133-162]()

---

## Keybindings Reference

TUI keybindings are customized via the `[keybindings]` section [crates/jcode-base/src/config/default_file.rs:28-115]().

### Keybinding Defaults and Platforms
`jcode` maintains platform-specific defaults, distinguishing between macOS and other systems [crates/jcode-config-types/src/keybindings.rs:11-15](). The `KEYBINDING_DEFAULTS` constant holds the single source of truth for key bindings, provenance, and descriptions [crates/jcode-config-types/src/keybindings.rs:11-15]().

**Keybinding System Overview**
```mermaid
graph TD
    subgraph "Configuration Layer"
        KEYBINDING_DEFAULTS_CONST["KEYBINDING_DEFAULTS"]
        KEYBINDING_DEFAULT_STRUCT["KeybindingDefault"]
        PLATFORM_DEFAULT_STRUCT["KeybindingPlatform"]
        KEYBINDING_PROVENANCE_ENUM["KeybindingProvenance"]
    end

    subgraph "Runtime & Validation"
        CONFIG_TOML["~/.jcode/config.toml [keybindings]"]
        APPLY_ENV_OVERRIDES["Config::apply_env_overrides()"]
        VALIDATE_DEFAULTS["validate_keybinding_defaults()"]
    end

    subgraph "TUI Event Handling"
        KEY_BINDING_MATCH["KeyBinding::matches()"]
    end

    KEYBINDING_DEFAULTS_CONST --> KEYBINDING_DEFAULT_STRUCT
    KEYBINDING_DEFAULT_STRUCT --> PLATFORM_DEFAULT_STRUCT
    PLATFORM_DEFAULT_STRUCT --> KEYBINDING_PROVENANCE_ENUM

    CONFIG_TOML --> APPLY_ENV_OVERRIDES
    KEYBINDING_DEFAULTS_CONST --> VALIDATE_DEFAULTS
    APPLY_ENV_OVERRIDES --> KEY_BINDING_MATCH
```
Sources: [crates/jcode-config-types/src/keybindings.rs:11-15](), [crates/jcode-base/src/config/default_file.rs:28-115]()

### Navigation and Control
| Action | Default | Config Key |
| :--- | :--- | :--- |
| Scroll Up | `ctrl+k` | `scroll_up` [crates/jcode-base/src/config/default_file.rs:32]() |
| Scroll Down | `ctrl+j` | `scroll_down` [crates/jcode-base/src/config/default_file.rs:33]() |
| Next Model | `ctrl+tab` | `model_switch_next` [crates/jcode-base/src/config/default_file.rs:38]() |
| Workspace Left | `alt+h` | `workspace_left` [crates/jcode-base/src/config/default_file.rs:74]() |
| Toggle Side Panel | `alt+m` | `side_panel_toggle` [crates/jcode-base/src/config/default_file.rs:80]() |

Sources: [crates/jcode-base/src/config/default_file.rs:28-115]()

---

## Lifecycle Hooks and Tool Transformers

The `[hooks]` section allows executing external commands at defined lifecycle points.

- **Observers**: Spawned detached as fire-and-forget events (`turn_start`, `turn_end`, `session_start`, `session_end`, `post_tool`). Failures are logged and do not block execution.
- **Gate**: Synchronous blocking hook (`pre_tool`) where `jcode` waits for completion. Exit code `0` allows the tool call, exit code `2` blocks it and feeds stderr back to the model as an error.
- **Tool Input Transformers (`pre_tool_transform`)**: Pipeline commands receiving tool input JSON on `stdin` and returning modified JSON on `stdout`.

Sources: [crates/jcode-base/src/config.rs:169-184]()

---

## Environment Variable Overrides

The system tracks environment variables to trigger config reloads [crates/jcode-base/src/config.rs:99-196]().

| Variable | Description |
| :--- | :--- |
| `JCODE_PROVIDER` | Sets default LLM provider |
| `JCODE_MODEL` | Sets default model |
| `JCODE_DIFF_MODE` | Sets display diff mode [crates/jcode-base/src/config/env_overrides.rs:93-95]() |
| `JCODE_SWARM_SPAWN_MODE` | Overrides sub-agent spawn behavior |
| `JCODE_OPENAI_REASONING_EFFORT` | Sets reasoning effort for OpenAI |
| `JCODE_LATEX_RENDERING` | Controls LaTeX rendering mode |

### Implementation Detail: Environment Overrides Application
The `Config::apply_env_overrides` method iterates over known environment variables and mutates the active `Config` struct in memory without modifying the on-disk TOML file [crates/jcode-base/src/config/env_overrides.rs:3-9]().

Sources: [crates/jcode-base/src/config.rs:99-196](), [crates/jcode-base/src/config/env_overrides.rs:3-9]()

---

# Page: Workspace Crate Map

# Workspace Crate Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [changelog/index.json](changelog/index.json)
- [changelog/v0.81.3.json](changelog/v0.81.3.json)
- [changelog/v0.81.4.json](changelog/v0.81.4.json)
- [changelog/v0.81.5.json](changelog/v0.81.5.json)
- [changelog/v0.81.6.json](changelog/v0.81.6.json)
- [changelog/v0.81.7.json](changelog/v0.81.7.json)
- [changelog/v0.82.0.json](changelog/v0.82.0.json)
- [changelog/v0.83.0.json](changelog/v0.83.0.json)
- [changelog/v0.84.0.json](changelog/v0.84.0.json)
- [crates/jcode-app-core/Cargo.toml](crates/jcode-app-core/Cargo.toml)
- [crates/jcode-base/Cargo.toml](crates/jcode-base/Cargo.toml)
- [crates/jcode-base/src/console.rs](crates/jcode-base/src/console.rs)
- [crates/jcode-base/src/lib.rs](crates/jcode-base/src/lib.rs)
- [crates/jcode-base/src/skill.rs](crates/jcode-base/src/skill.rs)
- [crates/jcode-base/src/soft_interrupt_store.rs](crates/jcode-base/src/soft_interrupt_store.rs)
- [crates/jcode-base/src/soft_interrupt_store_tests.rs](crates/jcode-base/src/soft_interrupt_store_tests.rs)
- [crates/jcode-core/Cargo.toml](crates/jcode-core/Cargo.toml)
- [crates/jcode-core/src/console.rs](crates/jcode-core/src/console.rs)
- [crates/jcode-core/src/fs.rs](crates/jcode-core/src/fs.rs)
- [crates/jcode-core/src/lib.rs](crates/jcode-core/src/lib.rs)
- [crates/jcode-memory-types/Cargo.toml](crates/jcode-memory-types/Cargo.toml)
- [crates/jcode-memory-types/src/graph.rs](crates/jcode-memory-types/src/graph.rs)
- [crates/jcode-memory-types/src/graph/graph_tests.rs](crates/jcode-memory-types/src/graph/graph_tests.rs)
- [crates/jcode-memory-types/src/lib.rs](crates/jcode-memory-types/src/lib.rs)
- [crates/jcode-storage/Cargo.toml](crates/jcode-storage/Cargo.toml)
- [crates/jcode-tui/Cargo.toml](crates/jcode-tui/Cargo.toml)
- [docs/COMPILE_TIME_ISOLATION_REFACTOR.md](docs/COMPILE_TIME_ISOLATION_REFACTOR.md)
- [docs/dev/crate-splitting-plan.md](docs/dev/crate-splitting-plan.md)
- [scripts/compile_isolation_report.py](scripts/compile_isolation_report.py)
- [scripts/compile_time_probe.sh](scripts/compile_time_probe.sh)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



Guide to the crate decomposition: `jcode-base`, `jcode-app-core`, `jcode-tui` and the many small type/utility crates, plus the compile-isolation rules that govern dependencies in the codebase.

## Overview and Purpose

The `jcode` project is organized as a Cargo workspace comprising over 90 workspace members [Cargo.toml:8-93](). This modular decomposition enforces strict compile-isolation rules, minimizes peak compilation memory usage, reduces recompilation cascades when modifying isolated subsystems, and allows specialized feature stacks (such as ONNX local embeddings or AWS Bedrock SDKs) to be conditionally compiled.

The architecture implements a tiered dependency spine where presentation logic depends on application logic, which in turn depends on foundational data types.

### Spine Decomposition

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI_Entrypoint["CLI Entrypoint & Startup"]
        Terminal_Presentation["Terminal Presentation Layer"]
        Application_Logic["Application Logic & Agent Runtime"]
        Foundational_Data_Types["Foundational Data Types & Providers"]
    end

    subgraph "Code Entity Space (Crates)"
        RootCrate["jcode (root)"] --> CLI_Entrypoint
        JCodeTui["jcode-tui"] --> Terminal_Presentation
        JCodeAppCore["jcode-app-core"] --> Application_Logic
        JCodeBase["jcode-base"] --> Foundational_Data_Types
    end

    subgraph "Key Code Symbols"
        S1["run() [src/lib.rs:31-33]"] --- RootCrate
        S2["App [crates/jcode-tui/Cargo.toml:7-14]"] --- JCodeTui
        S3["Agent / Server [crates/jcode-app-core/Cargo.toml:7-11]"] --- JCodeAppCore
        S4["Provider / Auth / Config [crates/jcode-base/src/lib.rs:21-112]"] --- JCodeBase
    end
```
Sources: [Cargo.toml:8-93](), [src/lib.rs:24-33](), [crates/jcode-base/Cargo.toml:7-12](), [crates/jcode-app-core/Cargo.toml:7-11](), [crates/jcode-tui/Cargo.toml:7-14]().

---

## The Three Core Spines

The core application logic is split into three primary vertical crates, supplemented by specialized type and utility leaf crates.

### 1. Root Crate (`jcode`)
The binary entry point and CLI dispatch layer [src/main.rs:100-140](), [src/lib.rs:27](). It configures global allocators (`tikv-jemallocator` or glibc arena tunings) [src/main.rs:1-56](), spawns the multi-threaded Tokio runtime [src/main.rs:135-140](), and re-exports the entire presentation layer via `pub use jcode_tui::*;` [src/lib.rs:24]().

### 2. Presentation Layer (`jcode-tui`)
Extracts Ratatui-based terminal UI rendering, user interaction handlers, and offline replay logic (`video_export`) into an isolated compilation unit [crates/jcode-tui/Cargo.toml:7-14](). It depends on `jcode-app-core` and re-exports it so legacy `crate::<module>` paths continue to resolve [crates/jcode-tui/Cargo.toml:21-24]().

### 3. Application Core (`jcode-app-core`)
Houses non-presentation logic: the agent runtime loop, server socket listener, tool execution engines, and task state machines [crates/jcode-app-core/Cargo.toml:7-11](). It delegates foundational data types and configurations to `jcode-base`.

### 4. Foundational Base (`jcode-base`)
The downward-closed set of foundational modules including `provider`, `auth`, `config`, `session`, `message`, `memory`, and `telemetry` [crates/jcode-base/src/lib.rs:1-112](). Splitting `jcode-base` from `jcode-app-core` roughly halves peak compilation memory and the size of the largest compilation unit [crates/jcode-base/Cargo.toml:7-12]().

Sources: [src/main.rs:100-140](), [src/lib.rs:24-33](), [crates/jcode-base/src/lib.rs:1-112](), [crates/jcode-base/Cargo.toml:7-12](), [crates/jcode-app-core/Cargo.toml:7-11](), [crates/jcode-tui/Cargo.toml:7-14]().

---

## Specialized Type and Utility Crates

The workspace delegates specific domains to small, decoupled leaf crates to maintain clean dependency boundaries.

| Crate Name | Role / Subsystem | Key Types / Symbols |
| :--- | :--- | :--- |
| `jcode-provider-core` | Provider base traits and HTTP client utilities [Cargo.toml:51]() | `Provider`, `ProviderConfig` |
| `jcode-provider-metadata` | Model pricing, capabilities, and catalog resolution [Cargo.toml:49]() | `ModelCatalog`, `PricingTable` |
| `jcode-agent-runtime` | Signal types and interrupt queues [Cargo.toml:11]() | `SoftInterruptQueue`, `BackgroundToolSignal` |
| `jcode-embedding` | Local ONNX inference wrapper for semantic search [Cargo.toml:18]() | `Embedder`, `EmbeddingVec` |
| `jcode-harness-api` | Versioned NDJSON external API protocol definition [Cargo.toml:31]() | `ClientFrame`, `ServerFrame`, `ApiRequest` |
| `jcode-notify-email` | SMTP/IMAP notification and permission dispatch [Cargo.toml:48]() | `SendEmailRequest`, `NotificationDispatcher` |
| `jcode-pdf` | Document text extraction [Cargo.toml:21]() | `PdfExtractor`, `ExtractOptions` |
| `jcode-tui-workspace` | Multi-session layout and workspace visualization [Cargo.toml:97]() | `WorkspaceMapWidget`, `SessionLayout` |
| `jcode-overnight-core` | Autonomous task definitions and manifests [Cargo.toml:36]() | `OvernightManifest`, `TaskCard` |
| `jcode-productivity-core` | Transcript analytics and dashboard generation [Cargo.toml:38]() | `ProductivityScanner`, `DashboardMetrics` |

**Runtime Cross-Crate Interaction Flow**

```mermaid
sequenceDiagram
    participant App as "jcode-app-core (Server / Agent)"
    participant Emb as "jcode-embedding (ONNX Embedder)"
    participant Notif as "jcode-notify-email (SMTP Dispatcher)"
    participant Harn as "jcode-harness-api (NDJSON Protocol)"
    
    Note over App, Emb: Local Semantic Search Flow
    App->>Emb: "Embedder::embed(text)"
    Emb-->>App: "EmbeddingVec"
    
    Note over App, Notif: Permission Approval Dispatch
    App->>Notif: "send_email(SendEmailRequest)"
    Notif-->>App: "Result<()>"
    
    Note over App, Harn: External Harness Request
    Harn->>App: "ApiRequest::Message"
    App->>Harn: "ApiEvent::StreamDelta"
```
Sources: [Cargo.toml:11-93](), [crates/jcode-app-core/Cargo.toml:60-73](), [crates/jcode-base/Cargo.toml:53-89]().

---

## Compile-Isolation Rules and Architectural Boundaries

To preserve fast incremental builds and prevent circular dependencies, workspace crates adhere to strict isolation rules:

1. **Downward-Closed Dependencies**: Upper layers (`jcode-tui`, `jcode-app-core`) depend on lower layers (`jcode-base`, leaf crates), but lower layers **never** depend on presentation or upper application crates [crates/jcode-base/Cargo.toml:80-84](). For instance, `jcode-base` contains no references to `jcode-tui-*` UI widgets or Ratatui render types.
2. **Feature Unification**: Optional heavy stacks (such as `embeddings` or live AWS Bedrock SDKs) are guarded by Cargo feature flags (`default = ["bedrock"]`, `embeddings = ["dep:jcode-embedding"]`) [Cargo.toml:161](), [crates/jcode-base/Cargo.toml:128-150](), preventing compilation of unused heavy transitive dependencies (e.g., 163 ONNX crates) during standard CLI builds.
3. **Isolating Diagnostics and Builders**: Auxiliary components like `jcode-provider-doctor` sit downstream of `jcode-base`, ensuring that diagnostic adjustments do not trigger recompilation of the entire `base -> app-core -> tui` spine [Cargo.toml:68](), [Cargo.toml:189-191]().

Sources: [Cargo.toml:1-93](), [crates/jcode-base/Cargo.toml:1-155](), [crates/jcode-app-core/Cargo.toml:1-148](), [crates/jcode-tui/Cargo.toml:1-116]().

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent.rs](crates/jcode-app-core/src/agent.rs)
- [crates/jcode-app-core/src/agent/response_recovery.rs](crates/jcode-app-core/src/agent/response_recovery.rs)
- [crates/jcode-app-core/src/agent/turn_execution.rs](crates/jcode-app-core/src/agent/turn_execution.rs)
- [crates/jcode-app-core/src/agent/turn_loops.rs](crates/jcode-app-core/src/agent/turn_loops.rs)
- [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs](crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs)
- [crates/jcode-app-core/src/agent_tests.rs](crates/jcode-app-core/src/agent_tests.rs)
- [crates/jcode-app-core/src/server.rs](crates/jcode-app-core/src/server.rs)
- [crates/jcode-app-core/src/server/client_session.rs](crates/jcode-app-core/src/server/client_session.rs)
- [crates/jcode-app-core/src/server/client_session_tests.rs](crates/jcode-app-core/src/server/client_session_tests.rs)
- [crates/jcode-app-core/src/server/comm_session.rs](crates/jcode-app-core/src/server/comm_session.rs)
- [crates/jcode-app-core/src/server/comm_session_tests.rs](crates/jcode-app-core/src/server/comm_session_tests.rs)
- [crates/jcode-app-core/src/server/debug_session_admin.rs](crates/jcode-app-core/src/server/debug_session_admin.rs)
- [crates/jcode-app-core/src/server/headless.rs](crates/jcode-app-core/src/server/headless.rs)
- [crates/jcode-app-core/src/server/swarm.rs](crates/jcode-app-core/src/server/swarm.rs)
- [crates/jcode-app-core/src/tool/communicate.rs](crates/jcode-app-core/src/tool/communicate.rs)
- [crates/jcode-app-core/src/tool/communicate_tests.rs](crates/jcode-app-core/src/tool/communicate_tests.rs)
- [crates/jcode-base/src/prompt/swarm_prompt.md](crates/jcode-base/src/prompt/swarm_prompt.md)
- [crates/jcode-message-types/src/lib.rs](crates/jcode-message-types/src/lib.rs)
- [crates/jcode-tui/src/tui/app/tests/reasoning_region.rs](crates/jcode-tui/src/tui/app/tests/reasoning_region.rs)
- [crates/jcode-tui/src/tui/app/turn.rs](crates/jcode-tui/src/tui/app/turn.rs)
- [crates/jcode-tui/src/tui/ui_tests/prepare.rs](crates/jcode-tui/src/tui/ui_tests/prepare.rs)

</details>



The `jcode` system is built on a high-performance, single-server multi-client architecture designed for long-running agentic workflows [docs/SERVER_ARCHITECTURE.md:11-13](). It separates heavy background tasks—such as LLM interaction via `crates/jcode-app-core/src/agent/turn_execution.rs`, tool execution, and session state management—from user interfaces, enabling multiple TUI clients, web gateways, or background processes to interact concurrently with shared agent sessions [crates/jcode-app-core/src/server.rs:63-124]().

### System Overview

The architecture centers around a central `ServerRuntime` managed within `crates/jcode-app-core/src/server/runtime.rs` that coordinates a registry of `Agent` instances (`SessionAgents`) [crates/jcode-app-core/src/server.rs:63-124](). Each `Agent` represents an independent conversation session equipped with its own history, tool registry, and memory context [crates/jcode-app-core/src/server.rs:84](). The workspace is decomposed into modular crates to enforce strict compilation-isolation and manage memory footprints [docs/MODULAR_ARCHITECTURE_RFC.md:37-43]().

#### Key Architectural Components
*   **Server/Client Split**: A background daemon manages session persistence and IPC routing over Unix domain sockets [docs/SERVER_ARCHITECTURE.md:11-20]() [crates/jcode-app-core/src/server.rs:111]().
*   **Agent Runtime**: Manages the turn-based state machine, context compaction, and LLM streaming via `crates/jcode-app-core/src/agent.rs` and `crates/jcode-app-core/src/agent/turn_loops.rs`.
*   **Tool Registry**: A modular system (`crates/jcode-app-core/src/tool.rs`) registering built-in tools, session skills, and dynamic Model Context Protocol (MCP) clients (`SharedMcpPool`) [crates/jcode-app-core/src/server.rs:83]() [crates/jcode-app-core/src/server/util.rs:98]().
*   **Provider Abstraction**: A unified `Provider` trait interface implemented across multiple backends with failover support [crates/jcode-app-core/src/server.rs:88]() [crates/jcode-app-core/src/server/turn_failover.rs]().
*   **Swarm Coordination**: Coordinates multi-agent topologies where coordinator agents (`SwarmState`) spawn worker sessions and distribute plans (`VersionedPlan`) [crates/jcode-app-core/src/server.rs:79-86]() [crates/jcode-app-core/src/server/client_session.rs:6-14]().

### Structural Diagram: System Connectivity

Title: System Connectivity Architecture

```mermaid
graph TD
    User["User(NaturalLanguageSpace)"] -- "Request::Message" --> Client["RemoteConnection(jcode-tui)"]
    Client -- "Stream(UnixSocket)" --> Srv["ServerRuntime(crates/jcode-app-core/src/server/runtime.rs)"]
    
    subgraph "ServerSpace"
        Srv -- "SessionAgents" --> Agt["Agent(crates/jcode-app-core/src/agent.rs)"]
        Agt -- "run_once_streaming_mpsc()" --> Loop["ClientLifecycle(crates/jcode-app-core/src/server/client_lifecycle.rs)"]
        
        subgraph "AgentRuntime"
            Loop -- "Provider::complete" --> LLM["ProviderTrait(crates/jcode-app-core/src/server.rs:88)"]
            Loop -- "Registry::execute" --> Tools["Registry(crates/jcode-app-core/src/server/headless.rs:61)"]
        end
        
        Tools -- "Tool::execute" --> Disk["Filesystem/Shell/Swarm"]
    end
    
    LLM -- "StreamEvent" --> Loop
    Loop -- "ServerEvent" --> Client
    Client -- "ratatui" --> UI["TerminalDisplay"]
```
Sources: [crates/jcode-app-core/src/server.rs:63-111](), [crates/jcode-app-core/src/agent.rs:1-57](), [crates/jcode-app-core/src/server/client_lifecycle.rs:1]()

---

### 2.1 Server and Client Lifecycle

The server lifecycle is managed by a persistent background daemon accepting client connections over Unix domain sockets [docs/SERVER_ARCHITECTURE.md:11-20](). The `client_lifecycle` module handles connection loops, session attachment, takeover semantics, and disconnect cleanup graces [crates/jcode-app-core/src/server.rs:13](). The server supports seamless hot-reloading (`/reload`), executing `exec()` into an updated binary while preserving active client sockets and session state [docs/SERVER_ARCHITECTURE.md:143-150]() [crates/jcode-app-core/src/server/reload.rs](). A separate debug socket facilitates out-of-band administration [docs/SERVER_ARCHITECTURE.md:21]() [crates/jcode-app-core/src/server/debug.rs]().

For details, see [Server and Client Lifecycle](#2.1).

Sources: [docs/SERVER_ARCHITECTURE.md:11-150](), [crates/jcode-app-core/src/server.rs:11-55]()

---

### 2.2 Agent Runtime

The agent runtime revolves around the `Agent` struct and its asynchronous state machine execution implemented across `crates/jcode-app-core/src/agent/turn_execution.rs`, `crates/jcode-app-core/src/agent/turn_loops.rs`, and `crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs`. It handles turn execution loops, multi-producer single-consumer (mpsc) streaming channels, response error recovery, status tracking, and process cancellation through the global turn cancel registry [crates/jcode-app-core/src/server/client_session.rs:130](). It also processes asynchronous interrupts and subagent dispatch routines [crates/jcode-app-core/src/agent.rs:10]().

For details, see [Agent Runtime](#2.2).

Sources: [crates/jcode-app-core/src/agent.rs:1-63](), [crates/jcode-app-core/src/server/client_session.rs:110-131]()

---

### 2.3 Tool Registry and Built-in Tools

The tool system utilizes a central `Registry` that handles base tools, per-session additions, and Model Context Protocol (MCP) tool aggregation [crates/jcode-app-core/src/server.rs:83]() [crates/jcode-app-core/src/tool/communicate.rs](). Tools implement the `Tool` trait taking a `ToolContext` struct for environment inspection, output truncation, and batch execution discovery [crates/jcode-app-core/src/tool.rs:47](). Built-in tooling spans file manipulation, shell execution (`crates/jcode-app-core/src/tool/communicate.rs`), and browser automation.

For details, see [Tool Registry and Built-in Tools](#2.3).

Sources: [crates/jcode-app-core/src/server.rs:83](), [crates/jcode-app-core/src/tool/communicate.rs:1-17]()

---

### 2.4 Client-Server Protocol

Communication between clients and the daemon is governed by the `jcode-protocol` crate, defining typed request and server event enums [docs/MODULAR_ARCHITECTURE_RFC.md:114](). It standardizes communication formats, history synchronization payloads, and transport framing tested by rigorous randomized protocol test suites [docs/MODULAR_ARCHITECTURE_RFC.md:114]().

For details, see [Client-Server Protocol](#2.4).

Sources: [docs/MODULAR_ARCHITECTURE_RFC.md:114]()

---

### 2.5 Task State, Todos and Quality Gates

Task tracking, structured plans, and goals are modeled inside `jcode-task-types` and `crates/jcode-base/src/todo.rs` [docs/MODULAR_ARCHITECTURE_RFC.md:119](). The `TodoTool` allows agents to dynamically update progress, while quality-gate observations, auto-poke digests, and real-time TUI status renderers provide continuous feedback on task execution [crates/jcode-tui/src/tui/app/commands_overnight.rs:48]().

For details, see [Task State, Todos and Quality Gates](#2.5).

Sources: [docs/MODULAR_ARCHITECTURE_RFC.md:119](), [crates/jcode-tui/src/tui/app/commands_overnight.rs:48]()

---

### Core Data Flow: Message Processing

Title: Message Processing Data Flow

```mermaid
sequenceDiagram
    participant C as "Client(jcode-tui)"
    participant S as "ServerRuntime(crates/jcode-app-core/src/server/runtime.rs)"
    participant A as "Agent(crates/jcode-app-core/src/agent.rs)"
    participant P as "Provider(jcode-provider-core)"
    participant T as "Registry(jcode-app-core/src/tool.rs)"

    C->>S: "Request::Message(JSON)"
    S->>A: "run_once_streaming_mpsc()"
    A->>P: "Provider::complete()"
    P-->>A: "StreamEvent::TextDelta"
    A-->>C: "ServerEvent::TextDelta"
    P-->>A: "StreamEvent::ToolCall"
    A->>T: "Tool::execute()"
    T-->>A: "ToolOutput"
    A-->>C: "ServerEvent::ToolDone"
    A->>P: "(Recursive turn loop)"
    A-->>C: "ServerEvent::MessageEnd"
```
Sources: [crates/jcode-app-core/src/server/runtime.rs](), [crates/jcode-app-core/src/agent.rs:1-57]()

---

# Page: Server and Client Lifecycle

# Server and Client Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/protocol_tests/comm_requests.rs](crates/jcode-app-core/src/protocol_tests/comm_requests.rs)
- [crates/jcode-app-core/src/protocol_tests/core_events.rs](crates/jcode-app-core/src/protocol_tests/core_events.rs)
- [crates/jcode-app-core/src/protocol_tests/misc_events.rs](crates/jcode-app-core/src/protocol_tests/misc_events.rs)
- [crates/jcode-app-core/src/protocol_tests/randomized.rs](crates/jcode-app-core/src/protocol_tests/randomized.rs)
- [crates/jcode-app-core/src/server/client_api.rs](crates/jcode-app-core/src/server/client_api.rs)
- [crates/jcode-app-core/src/server/client_disconnect_cleanup.rs](crates/jcode-app-core/src/server/client_disconnect_cleanup.rs)
- [crates/jcode-app-core/src/server/client_disconnect_grace_tests.rs](crates/jcode-app-core/src/server/client_disconnect_grace_tests.rs)
- [crates/jcode-app-core/src/server/client_lifecycle.rs](crates/jcode-app-core/src/server/client_lifecycle.rs)
- [crates/jcode-app-core/src/server/client_lifecycle_tests.rs](crates/jcode-app-core/src/server/client_lifecycle_tests.rs)
- [crates/jcode-app-core/src/server/client_lightweight_control.rs](crates/jcode-app-core/src/server/client_lightweight_control.rs)
- [crates/jcode-app-core/src/server/reload.rs](crates/jcode-app-core/src/server/reload.rs)
- [crates/jcode-app-core/src/server/reload_recovery.rs](crates/jcode-app-core/src/server/reload_recovery.rs)
- [crates/jcode-app-core/src/server/reload_state.rs](crates/jcode-app-core/src/server/reload_state.rs)
- [crates/jcode-app-core/src/server/reload_tests.rs](crates/jcode-app-core/src/server/reload_tests.rs)
- [crates/jcode-app-core/src/tool/memory.rs](crates/jcode-app-core/src/tool/memory.rs)
- [crates/jcode-base/src/auth/status_types.rs](crates/jcode-base/src/auth/status_types.rs)
- [crates/jcode-base/src/claude_live.rs](crates/jcode-base/src/claude_live.rs)
- [crates/jcode-base/src/provider/fingerprint.rs](crates/jcode-base/src/provider/fingerprint.rs)
- [crates/jcode-core/src/stdin_detect.rs](crates/jcode-core/src/stdin_detect.rs)
- [crates/jcode-core/src/stdin_detect_tests.rs](crates/jcode-core/src/stdin_detect_tests.rs)
- [crates/jcode-logging/src/lib.rs](crates/jcode-logging/src/lib.rs)
- [crates/jcode-logging/src/watchdog.rs](crates/jcode-logging/src/watchdog.rs)
- [crates/jcode-logging/tests/watchdog_idle_probe.rs](crates/jcode-logging/tests/watchdog_idle_probe.rs)
- [crates/jcode-logging/tests/watchdog_stall_probe.rs](crates/jcode-logging/tests/watchdog_stall_probe.rs)
- [crates/jcode-protocol/src/lib.rs](crates/jcode-protocol/src/lib.rs)
- [crates/jcode-protocol/src/protocol_tests/comm_requests.rs](crates/jcode-protocol/src/protocol_tests/comm_requests.rs)
- [crates/jcode-protocol/src/protocol_tests/core_events.rs](crates/jcode-protocol/src/protocol_tests/core_events.rs)
- [crates/jcode-protocol/src/protocol_tests/misc_events.rs](crates/jcode-protocol/src/protocol_tests/misc_events.rs)
- [crates/jcode-protocol/src/protocol_tests/randomized.rs](crates/jcode-protocol/src/protocol_tests/randomized.rs)
- [crates/jcode-protocol/src/wire.rs](crates/jcode-protocol/src/wire.rs)
- [crates/jcode-provider-core/src/fingerprint.rs](crates/jcode-provider-core/src/fingerprint.rs)
- [crates/jcode-tui/src/tui/backend.rs](crates/jcode-tui/src/tui/backend.rs)
- [crates/jcode-tui/src/tui/ui_theme.rs](crates/jcode-tui/src/tui/ui_theme.rs)
- [scripts/heap_diff_idle_sessions.py](scripts/heap_diff_idle_sessions.py)
- [scripts/repro_idle_session_rss.py](scripts/repro_idle_session_rss.py)
- [tests/e2e/disconnect.rs](tests/e2e/disconnect.rs)

</details>



This page details the single-server, multi-client architecture of `jcode`. A persistent background daemon manages LLM sessions, tool execution, and multi-agent swarm coordination via Unix domain sockets, while multiple clients (such as TUIs, headless agents, or debug harnesses) attach and interact concurrently.

---

## 1. Server Architecture and Unix Socket Setup

The server runtime coordinates session management, client connection tracking, and tool orchestration. The daemon binds to a primary Unix domain socket (`Listener`) for client connections and exposes a secondary debug socket for administrative telemetry and testing [crates/jcode-app-core/src/server.rs:96]().

### Socket Initialization and Connection Handshake
Runtime directories and socket paths are resolved dynamically (respecting `JCODE_RUNTIME_DIR` or falling back to standard platform paths). When an incoming stream arrives at the listener, the server assigns a unique connection identifier and spawns an asynchronous lifecycle task via `handle_client` [crates/jcode-app-core/src/server/client_lifecycle.rs:61]().

**Diagram: Server Initialization and Client Handshake**
```mermaid
sequenceDiagram
    participant OS as "OperatingSystem"
    participant S as "ServerRuntime"
    participant L as "Listener"
    participant C as "client_lifecycle::handle_client"

    S->>L: "Listener::bind(socket_path)"
    L->>OS: "bind(unix_socket)"
    Note over S,L: "Server enters accept loop"
    OS->>L: "Incoming Connection"
    L->>S: "Stream"
    S->>C: "handle_client(stream, ...)"
    C->>C: "generate client_connection_id"
    C->>S: "Register ClientConnectionInfo"
```
Sources: [crates/jcode-app-core/src/server/client_lifecycle.rs:136-148](), [crates/jcode-app-core/src/server/runtime.rs:63](), [crates/jcode-app-core/src/server.rs:96]()

---

## 2. Client Lifecycle Loop (`handle_client`)

When a client connects, `handle_client` takes ownership of the `Stream` [crates/jcode-app-core/src/server/client_lifecycle.rs:61](). It reads newline-delimited JSON `Request` frames, decodes them via `decode_request`, and dispatches them to appropriate handlers [crates/jcode-protocol/src/wire.rs:36-58]().

### Watchdogs and Request Handling
Each incoming request is monitored by a `RequestHandlerWatchdog` to flag stalled handlers if processing exceeds thresholds (2s, 10s, or 60s) [crates/jcode-app-core/src/server/client_lifecycle.rs:78,117-150]().

| Request Type (`Request`) | Handler Logic / Function | Purpose |
| :--- | :--- | :--- |
| `Message` | `handle_agent_task` | Submits a user prompt or turn payload to the active `Agent` [crates/jcode-app-core/src/server/client_lifecycle.rs:1-5]() |
| `Subscribe` | `handle_subscribe` | Attaches/provisions a session with a target `working_dir` [crates/jcode-app-core/src/server/client_session.rs:22-23]() |
| `ResumeSession` | `handle_resume_session` | Switches the connection view to an existing session identifier [crates/jcode-app-core/src/server/client_session.rs:22-23]() |
| `SoftInterrupt` | `SoftInterruptQueue` | Injects prompt modifications at safe execution points without cancelling [crates/jcode-protocol/src/wire.rs:77-90]() |
| `Reload` | `handle_reload` | Triggers zero-downtime hot-reload and binary handoff [crates/jcode-app-core/src/server/client_session.rs:22-23]() |
| `CommSpawn` | `handle_comm_spawn` | Spawns a new swarm worker session (headed or headless) [crates/jcode-app-core/src/server/client_lifecycle.rs:36]() |

Sources: [crates/jcode-app-core/src/server/client_lifecycle.rs:78-150](), [crates/jcode-protocol/src/wire.rs:36-182]()

---

## 3. Session Attachment, Takeover, and Disconnect Cleanup

Sessions in `jcode` are fully decoupled from individual client connections. This design enables persistent background execution, client disconnection recovery, and session takeover.

### Attachment and Working Directory Resolution
When a client requests a `Subscribe` or resume action, the server checks if an active agent already owns the session in memory (`SessionAgents`), falling back to disk stubs if necessary [crates/jcode-app-core/src/server/client_lifecycle.rs:75](). If a session was interrupted by a previous server reload, the server automatically marks it for resumption or auto-recovery [crates/jcode-app-core/src/server/client_session.rs:33-52]().

### Disconnect Grace and Cleanup
When a transport stream drops:
1. `cleanup_client_connection` unregisters the client from active maps [crates/jcode-app-core/src/server/client_disconnect_cleanup.rs:93-117]().
2. `detach_client_attachment` releases transport-owned state without changing the live session or turn [crates/jcode-app-core/src/server/client_disconnect_cleanup.rs:75-86]().
3. Idle or completed sessions close normally, observing an idle reconnect grace period (`IDLE_RECONNECT_GRACE` = 30s) before final teardown [crates/jcode-app-core/src/server/client_disconnect_cleanup.rs:19]().

Sources: [crates/jcode-app-core/src/server/client_lifecycle.rs:75-150](), [crates/jcode-app-core/src/server/client_disconnect_cleanup.rs:1-120](), [crates/jcode-app-core/src/server/client_session.rs:32-97](), [crates/jcode-app-core/src/server.rs:127-139]()

---

## 4. Provider Control and Hot-Reload via `exec`

The server runtime supports dynamic provider tuning and live binary reloads without dropping client connection descriptors or losing session state.

### Provider Control
Clients can issue provider control requests that invoke functions in `provider_control.rs`, such as `handle_set_model`, `handle_cycle_model`, `handle_set_compaction_mode`, and `handle_switch_anthropic_account` [crates/jcode-app-core/src/server/client_lifecycle.rs:41-47](). These update active runtime parameters on the fly.

### Hot-Reload Flow
When a binary update is triggered:
1. `handle_reload` receives the reload command and coordinates shutdown preparation [crates/jcode-app-core/src/server/client_session.rs:22-23]().
2. The server marks the remote reload state and persists necessary markers [crates/jcode-app-core/src/server/client_session.rs:99-106]().
3. The server replaces its process image via `exec`, preserving the PID and re-binding open Unix sockets.
4. The newly spawned process image executes recovery routines to restore active agent handles and active swarms [crates/jcode-app-core/src/server.rs:41]().

**Diagram: Hot-Reload and Binary Handoff**
```mermaid
graph TD
    subgraph OldProcess["Old_Process_PID_A"]
        Req["Request::Reload"] --> Handle["client_session::handle_reload"]
        Handle --> Mark["client_session::mark_remote_reload_started"]
        Mark --> Replace["platform::replace_process"]
    end
    subgraph NewProcess["New_Process_PID_A"]
        Replace --> Startup["startup::run"]
        Startup --> Recovery["reload_recovery::load_runtime_state"]
        Recovery --> Rebind["socket::rebind_socket"]
    end
```
Sources: [crates/jcode-app-core/src/server/client_session.rs:22-106](), [crates/jcode-app-core/src/server.rs:40-43](), [crates/jcode-protocol/src/wire.rs:168-178]()

---

## 5. Debug Socket and Administrative Control

In addition to the main client socket, `jcode` exposes a secondary debug socket to inspect internal daemon state, query swarm topologies, and execute administrative diagnostic commands.

### Debug Events and Inspection
Debug connections receive `DebugEvent` payloads (such as `StateSnapshot`, `TokenUsage`, `ToolStart`, and `Compaction`) that mirror internal state without interfering with the primary TUI wire protocol [crates/jcode-tui/src/tui/backend.rs:20-113](). Administrative handlers (`handle_client_debug_command`) allow deep inspection of session states, background task lists, and memory structures [crates/jcode-app-core/src/server/client_lifecycle.rs:29-32](). Clients connect via helpers like `Client::connect_debug` [crates/jcode-app-core/src/server/client_api.rs:30-42]().

Sources: [crates/jcode-app-core/src/server.rs:23-33](), [crates/jcode-app-core/src/server/client_lifecycle.rs:29-32](), [crates/jcode-app-core/src/server/client_api.rs:30-42](), [crates/jcode-tui/src/tui/backend.rs:20-113]()

---

# Page: Agent Runtime

# Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent.rs](crates/jcode-app-core/src/agent.rs)
- [crates/jcode-app-core/src/agent/idle_hibernation.rs](crates/jcode-app-core/src/agent/idle_hibernation.rs)
- [crates/jcode-app-core/src/agent/response_recovery.rs](crates/jcode-app-core/src/agent/response_recovery.rs)
- [crates/jcode-app-core/src/agent/status.rs](crates/jcode-app-core/src/agent/status.rs)
- [crates/jcode-app-core/src/agent/turn_execution.rs](crates/jcode-app-core/src/agent/turn_execution.rs)
- [crates/jcode-app-core/src/agent/turn_loops.rs](crates/jcode-app-core/src/agent/turn_loops.rs)
- [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs](crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs)
- [crates/jcode-app-core/src/agent_tests.rs](crates/jcode-app-core/src/agent_tests.rs)
- [crates/jcode-app-core/src/server/client_actions.rs](crates/jcode-app-core/src/server/client_actions.rs)
- [crates/jcode-app-core/src/server/client_actions_tests.rs](crates/jcode-app-core/src/server/client_actions_tests.rs)
- [crates/jcode-app-core/src/server/comm_control.rs](crates/jcode-app-core/src/server/comm_control.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/task_control.rs](crates/jcode-app-core/src/server/comm_control_tests/task_control.rs)
- [crates/jcode-app-core/src/server/idle_hibernation.rs](crates/jcode-app-core/src/server/idle_hibernation.rs)
- [crates/jcode-app-core/src/server/live_turn.rs](crates/jcode-app-core/src/server/live_turn.rs)
- [crates/jcode-app-core/src/server/tests.rs](crates/jcode-app-core/src/server/tests.rs)
- [crates/jcode-app-core/src/server/worker_revive.rs](crates/jcode-app-core/src/server/worker_revive.rs)
- [crates/jcode-base/src/recent_session_index.rs](crates/jcode-base/src/recent_session_index.rs)
- [crates/jcode-message-types/src/lib.rs](crates/jcode-message-types/src/lib.rs)
- [crates/jcode-tui/src/tui/app/debug_script.rs](crates/jcode-tui/src/tui/app/debug_script.rs)
- [crates/jcode-tui/src/tui/app/tests/reasoning_region.rs](crates/jcode-tui/src/tui/app/tests/reasoning_region.rs)
- [crates/jcode-tui/src/tui/app/turn.rs](crates/jcode-tui/src/tui/app/turn.rs)

</details>



The Agent Runtime is the core execution engine of `jcode`. It manages the lifecycle of a single conversation session, handling state transitions between user input, LLM provider interaction, tool execution, response recovery, and memory management. It is designed to be highly interruptible and supports advanced features like context compaction, automated response recovery, cancel registries, and subagent coordination.

Sources: [crates/jcode-app-core/src/agent.rs:1-63]()

## The Agent Struct

The `Agent` struct is the primary entity responsible for maintaining session state, interacting with the LLM provider, and executing the turn loops [crates/jcode-app-core/src/agent.rs:1-225](). It encapsulates the provider implementation, tool registry, skills, session history, and various signal queues.

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `provider` | Implementation of the `Provider` trait (e.g., Anthropic, OpenAI) | [crates/jcode-app-core/src/agent.rs:184]() |
| `registry` | The `Registry` of available execution tools | [crates/jcode-app-core/src/agent.rs:185]() |
| `skills` | The `SkillRegistry` managing loaded agent skills | [crates/jcode-app-core/src/agent.rs:186]() |
| `session` | The `Session` object containing message history and metadata | [crates/jcode-app-core/src/agent.rs:187]() |
| `active_skill` | Currently active skill identifier | [crates/jcode-app-core/src/agent.rs:188]() |
| `allowed_tools` | Optional set of tools explicitly allowed for execution | [crates/jcode-app-core/src/agent.rs:189]() |
| `disabled_tools` | Set of tools explicitly disallowed for execution | [crates/jcode-app-core/src/agent.rs:190]() |
| `provider_session_id` | Provider-specific identifier for session resumption | [crates/jcode-app-core/src/agent.rs:194]() |
| `last_upstream_provider` | Last observed upstream provider (e.g. OpenRouter) | [crates/jcode-app-core/src/agent.rs:196]() |
| `last_connection_type` | Last observed transport connection type | [crates/jcode-app-core/src/agent.rs:198]() |
| `pending_alerts` | Swarm notifications injected into upcoming turns | [crates/jcode-app-core/src/agent.rs:202]() |
| `current_turn_system_reminder` | Transient reminder injected for the current turn only | [crates/jcode-app-core/src/agent.rs:204]() |
| `cache_tracker` | Tracks message prefixes to detect append-only cache violations | [crates/jcode-app-core/src/agent.rs:211]() |
| `locked_tools` | Tools currently locked for execution exclusivity | [crates/jcode-app-core/src/agent.rs:212]() |
| `graceful_shutdown` | Signal used to abort in-flight turns cleanly | [crates/jcode-app-core/src/agent.rs:217]() |
| `soft_interrupt_queue` | Queue for soft interrupt message injections | [crates/jcode-app-core/src/agent.rs:218]() |
| `background_tool_signal` | Signal for managing background tool execution | [crates/jcode-app-core/src/agent.rs:219]() |
| `bus` | Event bus for inter-component message routing | [crates/jcode-app-core/src/agent.rs:220]() |

Sources: [crates/jcode-app-core/src/agent.rs:183-225]()

## The `run_turn` State Machine

The agent runtime executes conversation turns via `Agent::run_turn_streaming_mpsc` [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:58-61]() and `Agent::run_turn` [crates/jcode-app-core/src/agent/turn_loops.rs:56-60](). A single turn iterates as long as the model emits tool calls. A `StreamingGuard` marks the session as active to prevent system sleep during active generation [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:68](), [crates/jcode-app-core/src/agent/turn_loops.rs:64]().

### Turn Execution Pipeline

1. **Shutdown Check**: The loop checks if a graceful cancellation or shutdown signal has been triggered before starting another provider request [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:92-95](), [crates/jcode-app-core/src/agent/turn_loops.rs:86-89]().
2. **Output Repair**: `Agent::repair_missing_tool_outputs` scans for missing tool outputs in the transcript and inserts placeholders [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:102-108](), [crates/jcode-app-core/src/agent/turn_loops.rs:96-102]().
3. **Prewarm & Compaction**: Tool definitions and split prompt structures are prewarmed via `Provider::prewarm` [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:112-116](), [crates/jcode-app-core/src/agent/turn_loops.rs:106-110](). `Agent::messages_for_provider` evaluates context limits and triggers compaction if necessary [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:117-141](), [crates/jcode-app-core/src/agent/turn_loops.rs:111-132]().
4. **Memory Injection**: Short-term and long-term memory prompts are non-blockingly appended via `Agent::build_memory_prompt_nonblocking_shared` [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:150-152](), [crates/jcode-app-core/src/agent/turn_loops.rs:135-136]().
5. **Provider Completion & MPSC Streaming**: The active `Provider` streams events back through the state machine via `run_once_streaming_mpsc` [crates/jcode-app-core/src/agent/turn_execution.rs:102-108]().
6. **Tool Dispatch & Loop**: If the model emits `ToolUse` blocks, the runtime executes them via the tool registry and loops back to step 1 with the tool outputs [crates/jcode-app-core/src/agent/turn_loops.rs:82-135]().

Title: "Agent Runtime Execution Flow"
```mermaid
graph TD
    UserPrompt["UserPromptInput"] --> AppUser["Agent::append_user_context_message_with_display_role"]
    AppUser --> RunTurn["Agent::run_once_streaming_mpsc"]
    RunTurn --> CheckShutdown{"Agent::is_graceful_shutdown?"}
    CheckShutdown -- "Yes" --> BreakLoop["Exit Turn Loop"]
    CheckShutdown -- "No" --> Repair["Agent::repair_missing_tool_outputs"]
    Repair --> Prewarm["Provider::prewarm"]
    Prewarm --> Compaction{"Agent::messages_for_provider (Compaction)"}
    Compaction --> Memory["Agent::build_memory_prompt_nonblocking_shared"]
    Memory --> Complete["Provider::complete_split"]
    Complete --> Stream["Agent::process_stream_event"]
    Stream --> HasTool{"StreamEvent::ToolUse?"}
    HasTool -- "Yes" --> ExecTool["Agent::execute_tool_calls"]
    ExecTool --> RunTurn
    HasTool -- "No" --> EndTurn["MessageEnd / Save Session"]
    EndTurn --> AssistantMsg["AssistantResponseOutput"]
```
Sources: [crates/jcode-app-core/src/agent/turn_execution.rs:102-170](), [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:58-152](), [crates/jcode-app-core/src/agent/turn_loops.rs:56-136]()

## Response Recovery and Guardrails

The runtime contains dedicated mechanisms to recover from malformed model outputs or safety guardrail interventions:

- **Text-Wrapped Tool Call Recovery**: `Agent::recover_text_wrapped_tool_call` scans text deltas for inline markers like `to=functions.` where models emit raw function calls inside plain text blocks instead of structured tool call objects [crates/jcode-app-core/src/agent/response_recovery.rs:27-101]().
- **Incomplete Turn & Stop Reason Handling**: `incomplete_turn_stop` evaluates provider stop reasons to determine if automatic continuation attempts are required [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:40-55]().
- **Malformed Tool Call Tracking**: `MalformedToolCallInfo` records tool call schema validation errors so the feedback loops can report exact model violations [crates/jcode-app-core/src/agent/response_recovery.rs:19-25]().

Sources: [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:40-55](), [crates/jcode-app-core/src/agent/response_recovery.rs:27-139]()

## Status Tracking and Metrics

The `Agent` struct exposes helper methods for inspecting session progress, message counts, and generating transcripts for background processes [crates/jcode-app-core/src/agent.rs:1-1399]().

- `Agent::message_count`: Returns total message count in the underlying session [crates/jcode-app-core/src/agent/turn_execution.rs:58]().
- `Agent::model_usage_turn_id`: Tracks model usage identifiers across execution turns [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:65]().
- Session lease validation ensures that transcripts are runnable and prevents stale local copies from overwriting migrated sessions [crates/jcode-app-core/src/agent/turn_execution.rs:5-33]().

Sources: [crates/jcode-app-core/src/agent/turn_execution.rs:5-65](), [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:58-65]()

## Cancel Registry and Interrupts

To guarantee that cancellation requests propagate immediately to in-flight provider streams (even across session reattachments or stale control handles), the runtime uses a process-global cancellation registry [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:73-76]().

- **`GracefulShutdownSignal`**: Aborts active provider streams and turn loops safely when triggered [crates/jcode-app-core/src/agent.rs:59-62]().
- **`turn_cancel_registry::register_active_turn`**: Registers the active session's cancel signal via an RAII guard that automatically unregisters upon turn exit [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:73-76]().
- **Interrupt Types**: Supported signals include general `InterruptSignal`, `SoftInterruptMessage` for injecting auxiliary user messages without halting generation, and `BackgroundToolSignal` [crates/jcode-app-core/src/agent.rs:59-62]().

Sources: [crates/jcode-app-core/src/agent.rs:59-62](), [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs:68-76]()

## Subagents, Swarm Spawning, and Coordination

The runtime supports multi-agent coordination by spawning child sessions, handling broadcast alerts, and batching tool calls [crates/jcode-app-core/src/agent/turn_execution.rs:128-143](), [crates/jcode-app-core/src/agent/turn_loops.rs:33-46]().

- **Alert Injection**: Unread inter-agent notifications are injected into incoming user turns as structured notification prompts, steering the agent to use the `communicate` tool [crates/jcode-app-core/src/agent/turn_execution.rs:128-143]().
- **Bus Integration**: Background subagent activities publish `SubagentStatus` and `ToolEvent` metrics to the global event `Bus` [crates/jcode-app-core/src/agent.rs:35]().
- **Batch Tool Execution**: Sequential tool calls can be optimized using the batch utility or prompted via `BATCH_NUDGE` reminders when single-tool rounds exceed threshold limits [crates/jcode-app-core/src/agent/turn_loops.rs:33-46]().

Title: "Subagent Lifecycle and Swarm Coordination Mapping"
```mermaid
graph TD
    SubagentPrompt["UserOrAlertInput"] --> AgentSession["Agent::run_once_streaming_mpsc"]
    AgentSession --> CheckAlerts["Agent::take_alerts"]
    CheckAlerts --> InjectAlert["Inject [NOTIFICATION] Context"]
    InjectAlert --> TurnLoop["Agent::run_turn_streaming_mpsc"]
    TurnLoop --> ToolDispatch{"ToolCall::Communicate / Subagent?"}
    ToolDispatch -- "Yes" --> SpawnSubagent["Spawn Subagent Session"]
    SpawnSubagent --> PublishBus["Bus::publish (SubagentStatus)"]
    PublishBus --> UI["TUI / Client Workspace"]
    ToolDispatch -- "No" --> CompleteTurn["AssistantResponseOutput"]
```
Sources: [crates/jcode-app-core/src/agent/turn_execution.rs:128-170](), [crates/jcode-app-core/src/agent/turn_loops.rs:33-46](), [crates/jcode-app-core/src/agent.rs:35]()

---

# Page: Tool Registry and Built-in Tools

# Tool Registry and Built-in Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/catchup.rs](crates/jcode-app-core/src/catchup.rs)
- [crates/jcode-app-core/src/tool/agentgrep.rs](crates/jcode-app-core/src/tool/agentgrep.rs)
- [crates/jcode-app-core/src/tool/agentgrep/args.rs](crates/jcode-app-core/src/tool/agentgrep/args.rs)
- [crates/jcode-app-core/src/tool/agentgrep/context.rs](crates/jcode-app-core/src/tool/agentgrep/context.rs)
- [crates/jcode-app-core/src/tool/agentgrep_tests.rs](crates/jcode-app-core/src/tool/agentgrep_tests.rs)
- [crates/jcode-app-core/src/tool/ambient.rs](crates/jcode-app-core/src/tool/ambient.rs)
- [crates/jcode-app-core/src/tool/batch.rs](crates/jcode-app-core/src/tool/batch.rs)
- [crates/jcode-app-core/src/tool/batch_tests.rs](crates/jcode-app-core/src/tool/batch_tests.rs)
- [crates/jcode-app-core/src/tool/mod.rs](crates/jcode-app-core/src/tool/mod.rs)
- [crates/jcode-app-core/src/tool/tests.rs](crates/jcode-app-core/src/tool/tests.rs)
- [crates/jcode-base/src/prompt/system_prompt.md](crates/jcode-base/src/prompt/system_prompt.md)
- [crates/jcode-tool-core/src/lib.rs](crates/jcode-tool-core/src/lib.rs)
- [crates/jcode-tool-types/src/lib.rs](crates/jcode-tool-types/src/lib.rs)
- [crates/jcode-tui-messages/src/anchor.rs](crates/jcode-tui-messages/src/anchor.rs)
- [crates/jcode-tui-messages/src/cache.rs](crates/jcode-tui-messages/src/cache.rs)
- [crates/jcode-tui-messages/src/lib.rs](crates/jcode-tui-messages/src/lib.rs)
- [crates/jcode-tui-messages/src/prepared.rs](crates/jcode-tui-messages/src/prepared.rs)
- [crates/jcode-tui-tool-display/src/lib.rs](crates/jcode-tui-tool-display/src/lib.rs)
- [crates/jcode-tui/src/tui/app/state_ui_storage.rs](crates/jcode-tui/src/tui/app/state_ui_storage.rs)
- [crates/jcode-tui/src/tui/app/tests/resize_anchor.rs](crates/jcode-tui/src/tui/app/tests/resize_anchor.rs)
- [crates/jcode-tui/src/tui/ui_messages_cache.rs](crates/jcode-tui/src/tui/ui_messages_cache.rs)
- [crates/jcode-tui/src/tui/ui_tests/basic/interaction_links.rs](crates/jcode-tui/src/tui/ui_tests/basic/interaction_links.rs)
- [crates/jcode-tui/src/tui/ui_tests/tools.rs](crates/jcode-tui/src/tui/ui_tests/tools.rs)
- [crates/jcode-tui/src/tui/ui_tools.rs](crates/jcode-tui/src/tui/ui_tools.rs)
- [crates/jcode-tui/src/tui/ui_tools/batch.rs](crates/jcode-tui/src/tui/ui_tools/batch.rs)

</details>



The Tool Registry is the central orchestration point for all executable capabilities available to the jcode agent. It manages a diverse collection of tools, ranging from local filesystem operations and shell execution to complex multi-agent coordination and Model Context Protocol (MCP) integrations.

As a parent page, this overview covers the registry architecture, the `Tool` trait, `ToolContext`, batch execution, discovery, and a high-level catalogue of built-in tools. For specific domain implementations, refer to the child pages:
- [File and Search Tools](#2.3.1)
- [Shell Execution and Command Risk](#2.3.2)
- [Browser Automation and Web Tools](#2.3.3)

---

## Registry Architecture

The `Registry` struct acts as a container for tools, skills, and the `CompactionManager` [crates/jcode-app-core/src/tool/mod.rs:53-55](). It is shared across sessions via `Arc`, while providing isolation for subagents by creating a fresh state upon cloning.

### Tool Tiers and Policies
The registry organizes tools into three primary tiers:
1. **Base Tools**: Stateless, shared tools (e.g., `read`, `agentgrep`, `bash`) that are initialized once and cached.
2. **Per-Session Tools**: Tools that require session-specific state, dynamic policies (`SessionToolPolicy`), and active journal references [crates/jcode-app-core/src/tool/mod.rs:92-195]().
3. **MCP Tools**: Dynamic tools provided by external Model Context Protocol servers managed via `mcp` [crates/jcode-app-core/src/tool/mod.rs:36-36]().

### The Tool Trait and Context
All tools implement the `Tool` trait [crates/jcode-tool-core/src/lib.rs:153-181](), which defines `name()`, `description()`, `parameters_schema()`, and an async `execute()` method returning a `ToolOutput`. Execution receives a `ToolContext` [crates/jcode-tool-core/src/lib.rs:102-111]() containing session metadata, working directory paths [crates/jcode-tool-core/src/lib.rs:141-150](), and stdin request channels [crates/jcode-tool-core/src/lib.rs:95-100]().

* **Output Truncation & Cost Guards**: To prevent context window exhaustion, large outputs are monitored and can be constrained unless `accept_large_output` is set [crates/jcode-tool-core/src/lib.rs:16-24]().
* **Schema Coercion & Aliasing**: Tool name aliases (such as `shell` to `bash` or `read_file` to `read`) are resolved centrally via `resolve_tool_name` [crates/jcode-tool-types/src/lib.rs:71-116](), and schemas are automatically updated to require an `intent` parameter [crates/jcode-tool-core/src/lib.rs:48-92]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User: 'Find the auth logic'"]
        LLM["LLM (Claude / OpenAI / Gemini)"]
    end

    subgraph "Code Entity Space"
        Agent["Agent::run_turn"]
        Registry["Registry::execute"]
        ToolImpl["AgentGrepTool::execute"]
        ToolOutput["ToolOutput"]
    end

    UserPrompt --> Agent
    Agent --> LLM
    LLM -- "tool_use: agentgrep" --> Agent
    Agent --> Registry
    Registry -- "Arc<dyn Tool>" --> Agent
    Agent --> ToolImpl
    ToolImpl -- "Search Results" --> ToolOutput
    ToolOutput --> Agent
    Agent -- "Observation" --> LLM
```
Sources: [crates/jcode-app-core/src/tool/mod.rs:53-62](), [crates/jcode-tool-core/src/lib.rs:48-181](), [crates/jcode-tool-types/src/lib.rs:71-116]()

---

## Discovery and Batching

To optimize execution rounds and token consumption, jcode supports parallel batch execution and sponsored tool discovery:
- **Batch Execution**: The `BatchTool` [crates/jcode-app-core/src/tool/batch.rs:96-98]() processes independent tool calls in parallel up to a concurrency limit (`MAX_PARALLEL = 10`) [crates/jcode-app-core/src/tool/batch.rs:10](). It normalizes legacy parameter structures, handles name/tool key corrections, and forwards top-level intents [crates/jcode-app-core/src/tool/batch.rs:132-180]().
- **Tool Discovery**: Integration tools can be discovered dynamically using the discovery subsystem [crates/jcode-app-core/src/tool/discover.rs:1-10]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        LLMReq["LLM Batch/Discovery Request"]
    end

    subgraph "Code Entity Space"
        Batch["BatchTool"]
        Discover["DiscoverToolsTool"]
        Registry["Registry"]
    end

    subgraph "System Boundary"
        ParallelExec["Tokio JoinSet Parallel Subcalls"]
        SponsorApi["Hosted Integration Manifest Endpoint"]
    end

    LLMReq --> Batch
    LLMReq --> Discover
    Batch --> Registry
    Registry --> ParallelExec
    Discover --> SponsorApi
```
Sources: [crates/jcode-app-core/src/tool/batch.rs:10-180](), [crates/jcode-app-core/src/tool/mod.rs:34-36]()

---

## Built-In Tool Catalogue Summary

jcode provides an extensive built-in toolset covering filesystem manipulations, shell execution, web tools, and agent coordination.

### Filesystem and Search
For detailed documentation on file editing (`edit`, `write`, `replace`, `multiedit`, `apply_patch`, `patch`), file diffs (`file_diff`), and structural `agentgrep` searches, see [File and Search Tools](#2.3.1).

### Shell Execution and Command Risk
For details on shell execution (`bash`, `bg`), background process handling, and the `jcode-command-risk` crate (tokenization, path analysis, risk assessment, and the destructive-command gate), see [Shell Execution and Command Risk](#2.3.2).

### Browser Automation and Web Tools
For information on browser integration (`browser`, `browser_fast`), web search (`websearch`), and content fetching (`webfetch`), see [Browser Automation and Web Tools](#2.3.3).

### Coordination, Task and Memory Tools
- `swarm`: Multi-agent communication and routing via `CommunicateTool` [crates/jcode-app-core/src/tool/communicate.rs:1-12]()
- `todo`: Task tracking, planning, and quality gate observations via `TodoTool` [crates/jcode-app-core/src/tool/todo.rs:1-12]()
- `memory`: Semantic storage and cross-session retrieval via `MemoryTool` [crates/jcode-app-core/src/tool/memory.rs:1-12]()

Sources: [crates/jcode-app-core/src/tool/mod.rs:1-56](), [crates/jcode-app-core/src/tool/communicate.rs:1-12](), [crates/jcode-app-core/src/tool/todo.rs:1-12](), [crates/jcode-app-core/src/tool/memory.rs:1-12]()

---

# Page: File and Search Tools

# File and Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/catchup.rs](crates/jcode-app-core/src/catchup.rs)
- [crates/jcode-app-core/src/tool/agentgrep.rs](crates/jcode-app-core/src/tool/agentgrep.rs)
- [crates/jcode-app-core/src/tool/agentgrep/args.rs](crates/jcode-app-core/src/tool/agentgrep/args.rs)
- [crates/jcode-app-core/src/tool/agentgrep/context.rs](crates/jcode-app-core/src/tool/agentgrep/context.rs)
- [crates/jcode-app-core/src/tool/agentgrep_tests.rs](crates/jcode-app-core/src/tool/agentgrep_tests.rs)
- [crates/jcode-app-core/src/tool/ambient.rs](crates/jcode-app-core/src/tool/ambient.rs)
- [crates/jcode-app-core/src/tool/batch.rs](crates/jcode-app-core/src/tool/batch.rs)
- [crates/jcode-app-core/src/tool/batch_tests.rs](crates/jcode-app-core/src/tool/batch_tests.rs)
- [crates/jcode-app-core/src/tool/conversation_search.rs](crates/jcode-app-core/src/tool/conversation_search.rs)
- [crates/jcode-app-core/src/tool/mod.rs](crates/jcode-app-core/src/tool/mod.rs)
- [crates/jcode-app-core/src/tool/tests.rs](crates/jcode-app-core/src/tool/tests.rs)
- [crates/jcode-base/src/memory_prompt.rs](crates/jcode-base/src/memory_prompt.rs)
- [crates/jcode-base/src/process_memory.rs](crates/jcode-base/src/process_memory.rs)
- [crates/jcode-base/src/prompt/system_prompt.md](crates/jcode-base/src/prompt/system_prompt.md)
- [crates/jcode-base/src/runtime_memory_log.rs](crates/jcode-base/src/runtime_memory_log.rs)
- [crates/jcode-base/src/runtime_memory_log_tests.rs](crates/jcode-base/src/runtime_memory_log_tests.rs)
- [crates/jcode-base/src/session/memory_profile.rs](crates/jcode-base/src/session/memory_profile.rs)
- [crates/jcode-base/src/session/storage_paths.rs](crates/jcode-base/src/session/storage_paths.rs)
- [crates/jcode-tool-core/src/lib.rs](crates/jcode-tool-core/src/lib.rs)
- [crates/jcode-tool-types/src/lib.rs](crates/jcode-tool-types/src/lib.rs)
- [crates/jcode-tui-tool-display/src/lib.rs](crates/jcode-tui-tool-display/src/lib.rs)
- [crates/jcode-tui/src/tui/app/debug_profile.rs](crates/jcode-tui/src/tui/app/debug_profile.rs)
- [src/cli/dispatch_tests.rs](src/cli/dispatch_tests.rs)

</details>



This page details the file manipulation, diffing, structural search, indexing, and configuration-aware tooling subsystem in `jcode`. These tools allow agent turns and direct client actions to interact safely with disk state, execute structured queries across codebases and past sessions, and track configuration live-reloading.

---

## 1. File Operation Tools

File modification tools in `crates/jcode-app-core/src/tool/` adhere to transactional safety guarantees: edits either apply completely or abort atomically without partial corruption. The foundational operations include `read`, `write`, `edit`, `multiedit`, `patch`, `apply_patch`, and `replace`.

- **`EditTool`**: Performs exact string replacements within a single file. It accepts either an array of `EditOperation` structures or single-edit shorthands (`old_string`/`new_string`) [crates/jcode-app-core/src/tool/edit.rs:22-68]. It verifies occurrence counts (aborting if 0 or >1 unless `replace_all` is set) before applying updates sequentially in memory [crates/jcode-app-core/src/tool/edit.rs:107-132]. Note that legacy aliases like `multiedit` and `multi_edit` map directly into `edit` [crates/jcode-tool-types/src/lib.rs:89-91].
- **`ApplyPatchTool`**: Handles multi-file patches in Codex (`*** Begin Patch`) format or unified diffs, routing plain unified diffs to the inner `PatchTool` [crates/jcode-app-core/src/tool/apply_patch.rs:57-102]. It acquires file locks across all target paths before executing additions, updates, or deletions [crates/jcode-app-core/src/tool/apply_patch.rs:113-123]. Legacy aliases like `patch` map directly into `apply_patch` [crates/jcode-tool-types/src/lib.rs:92].
- **`PatchTool`**: Parses and applies standard unified diffs (`---`/`+++` headers) with chunk verification [crates/jcode-app-core/src/tool/patch.rs:38-99].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["UserIntent: \"Edit file contents\""]
        A2["UserIntent: \"Apply multi-file patch\""]
    end
    subgraph "CodeEntitySpace"
        B1["EditTool::execute"]
        B2["ApplyPatchTool::execute"]
        B3["PatchTool::execute"]
        C1["apply_edits"]
        C2["parse_apply_patch"]
        C3["parse_patch"]
    end
    A1 --> B1
    A2 --> B2
    B1 --> C1
    B2 --> C2
    C2 --> B3
    B3 --> C3
```
Sources: `crates/jcode-app-core/src/tool/edit.rs:22-132`, `crates/jcode-app-core/src/tool/apply_patch.rs:57-123`, `crates/jcode-app-core/src/tool/patch.rs:38-99`, `crates/jcode-tool-types/src/lib.rs:71-116`

---

## 2. Diffing and File Snapshotting

To provide rich visual feedback and bus events, file changes generate unified diffs and trigger file touch broadcasts.

- **Snapshotting**: Before mutating files, transactional wrappers snapshot existing file contents using `super::file_diff::snapshot(&resolved)` [crates/jcode-app-core/src/tool/apply_patch.rs:133].
- **Bus Events**: Successful mutations publish file touch and file operation events to the event bus (`Bus` / `FileTouch`), enabling the TUI to render real-time modification previews and diff panes [crates/jcode-app-core/src/tool/apply_patch.rs:159-166].

Sources: `crates/jcode-app-core/src/tool/apply_patch.rs:133-166`, `crates/jcode-app-core/src/tool/patch.rs:72-98`

---

## 3. Structural Search via `AgentGrepTool`

The `agentgrep` tool wraps the underlying `agentgrep` crate to provide multi-modal code inspection [crates/jcode-app-core/src/tool/agentgrep.rs:6-12].

### Supported Modes
1. **`grep`**: Literal or regex searching across workspace files, limited by a default region cap (`DEFAULT_GREP_MAX_REGIONS = 200`) [crates/jcode-app-core/src/tool/agentgrep.rs:44-88].
2. **`find`**: File name searching with whitespace-split ranking terms [crates/jcode-app-core/src/tool/agentgrep.rs:69-99].
3. **`outline`**: Symbol and structure extraction for a single target file [crates/jcode-app-core/src/tool/agentgrep.rs:105-135].
4. **`trace` / `smart`**: Relationship query DSL parsing (`subject:`, `relation:`, `support:`) [crates/jcode-app-core/src/tool/agentgrep.rs:137-174].

### Foreground Budget and Background Promotion
To prevent long-running searches from blocking the agent loop, `agentgrep` enforces a foreground execution budget (`AGENTGREP_FOREGROUND_BUDGET = 5s`) [crates/jcode-app-core/src/tool/agentgrep.rs:23]. If a search exceeds this threshold, execution is promoted to a background task while returning a continuation notice to the agent [crates/jcode-app-core/src/tool/agentgrep_tests.rs:64-91].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["Query: \"Find references to auth_status\""]
        S2["Query: \"Find files named config\""]
    end
    subgraph "CodeEntitySpace"
        T1["AgentGrepTool::execute"]
        T2["build_grep_args"]
        T3["build_find_args"]
        T4["run_grep"]
        T5["run_find"]
    end
    S1 --> T1
    S2 --> T1
    T1 -->|grep mode| T2
    T1 -->|find mode| T3
    T2 --> T4
    T3 --> T5
```
Sources: `crates/jcode-app-core/src/tool/agentgrep.rs:6-203`, `crates/jcode-app-core/src/tool/agentgrep/args.rs:45-170`, `crates/jcode-app-core/src/tool/agentgrep_tests.rs:64-91`

---

## 4. Session and Conversation Search Indices

Fast conversational and historical retrieval is powered by an incremental hashed-token index (`TokenHashIndex`) backed by compact Bloom filters (`TokenBloom`) [crates/jcode-app-core/src/tool/session_search_index.rs:1-98].

- **Token Hashing**: Text query terms and file bodies are tokenized and hashed using the FNV-1a 32-bit hash algorithm (`hash_token`) [crates/jcode-app-core/src/tool/session_search_index.rs:157-165]. Tokens exceeding `MAX_INDEX_TOKEN_LEN` (32 bytes) are dropped.
- **Bloom Filters**: Each indexed file records a Bloom filter (`TokenBloom`) sized at 8 bits per distinct token (`BLOOM_BITS_PER_TOKEN`) with 4 hash probes (`BLOOM_HASHES`), achieving a ~2–3% false-positive rate while reducing resident memory usage by 4x compared to exact sets [crates/jcode-app-core/src/tool/session_search_index.rs:39-46].
- **Incremental Caching**: Indices verify file identities (`key`, `mtime_ms`, `size`); unchanged files reuse existing Bloom filters without re-reading disk contents [crates/jcode-app-core/src/tool/session_search_index.rs:1-8].

Sources: `crates/jcode-app-core/src/tool/session_search_index.rs:1-176`

---

## 5. Configuration Edit Notices & Liveness Tracking

When an agent or user edits `config.toml`, `jcode` checks whether the modified settings take effect immediately or require a restart.

- **`ConfigEditWatch`**: Monitors active configuration files during write and patch operations [crates/jcode-app-core/src/tool/apply_patch.rs:108].
- **Change Summarization**: `summarize_toml_change` parses before and after states, diffing dotted keys.
- **Liveness Classification**: Keys are categorized as live (re-read via the config cache on each access, e.g., `keybindings.*`, `display.*`) or requiring restart (`gateway.*`, `acp.*`, `launch_hotkeys.*`). Edits that break TOML syntax emit explicit warning notices rather than failing silently.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["User/Agent modifies config.toml"]
    end
    subgraph "CodeEntitySpace"
        C1["ConfigEditWatch::begin"]
        C2["ApplyPatchTool / WriteTool"]
        C3["ConfigEditWatch::finish"]
        C4["summarize_toml_change"]
        C5["ToolOutput Notice"]
    end
    N1 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
```
Sources: `crates/jcode-app-core/src/tool/apply_patch.rs:108`, `crates/jcode-app-core/src/tool/config_edit_notice_tests.rs:23-140`

---

# Page: Shell Execution and Command Risk

# Shell Execution and Command Risk

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/apply_patch_tests.rs](crates/jcode-app-core/src/tool/apply_patch_tests.rs)
- [crates/jcode-app-core/src/tool/bash.rs](crates/jcode-app-core/src/tool/bash.rs)
- [crates/jcode-app-core/src/tool/bash_destructive_gate.rs](crates/jcode-app-core/src/tool/bash_destructive_gate.rs)
- [crates/jcode-app-core/src/tool/bash_tests.rs](crates/jcode-app-core/src/tool/bash_tests.rs)
- [crates/jcode-app-core/src/tool/bg.rs](crates/jcode-app-core/src/tool/bg.rs)
- [crates/jcode-app-core/src/tool/session_search.rs](crates/jcode-app-core/src/tool/session_search.rs)
- [crates/jcode-command-risk/src/assess_tests.rs](crates/jcode-command-risk/src/assess_tests.rs)
- [crates/jcode-command-risk/src/gate_tests.rs](crates/jcode-command-risk/src/gate_tests.rs)
- [crates/jcode-command-risk/src/lib.rs](crates/jcode-command-risk/src/lib.rs)
- [crates/jcode-command-risk/src/paths.rs](crates/jcode-command-risk/src/paths.rs)
- [crates/jcode-command-risk/src/paths_tests.rs](crates/jcode-command-risk/src/paths_tests.rs)
- [crates/jcode-command-risk/src/tokenize.rs](crates/jcode-command-risk/src/tokenize.rs)
- [crates/jcode-command-risk/src/tokenize_tests.rs](crates/jcode-command-risk/src/tokenize_tests.rs)

</details>



## Purpose and Scope

This page documents the shell execution subsystem and the safety architecture guarding command execution within `jcode`. It covers the implementation of the `bash` and `bg` tools [crates/jcode-app-core/src/tool/bash.rs:1-38](), [crates/jcode-app-core/src/tool/bg.rs:1-38](), the background task manager and persistence layer [crates/jcode-base/src/background.rs:1-60](), and the safety guarantees provided by the `jcode-command-risk` crate [crates/jcode-command-risk/src/lib.rs:1-57](). This subsystem bridges high-level agent intents with low-level process execution while enforcing deterministic barriers against destructive actions (such as issue #604) [crates/jcode-command-risk/src/lib.rs:3-9]().

Sources: [crates/jcode-app-core/src/tool/bash.rs:1-38](), [crates/jcode-app-core/src/tool/bg.rs:1-38](), [crates/jcode-base/src/background.rs:1-60](), [crates/jcode-command-risk/src/lib.rs:1-57]()

---

## 1. Shell Execution Subsystem (`bash` and `bg`)

The `bash` tool executes shell commands on behalf of the agent [crates/jcode-app-core/src/tool/bash.rs:35](). On Unix platforms, execution involves specific preprocessing steps to wrap repository-level actions, capture progress streams, and manage process lifetimes via `tokio::process::Command` [crates/jcode-app-core/src/tool/bash.rs:13-70]().

### Key Execution Behaviors

- **Cargo Command Wrapping**: On Unix, ordinary `cargo` invocations are automatically intercepted and routed through `scripts/dev_cargo.sh` if the working directory sits within the `jcode` repository [crates/jcode-app-core/src/tool/bash.rs:47-70](). This injects `JCODE_IN_DEV_CARGO=1` to record timing metrics into `rust-actions.jsonl` [crates/jcode-app-core/src/tool/bash.rs:45-48]().
- **Timeout Translation**: Timeouts are specified in milliseconds (defaulting to 120,000ms / 2 minutes) [crates/jcode-app-core/src/tool/bash.rs:29](). Because models frequently confuse milliseconds with seconds, `timeout_message` provides clear formatting and explicit warnings for short timeouts ($\le 5000\text{ms}$) [crates/jcode-app-core/src/tool/bash.rs:76-86]().
- **Progress Tracking**: Long-running commands can emit structured markers prefixed with `JCODE_PROGRESS ` or `JCODE_CHECKPOINT ` containing JSON payloads with keys like `percent`, `message`, `current`, `total`, `unit`, and `eta_seconds` [crates/jcode-app-core/src/tool/bash.rs:31-34](). Heuristic regexes also parse standard progress ratios (e.g., `3/10 tests`, `42%`) [crates/jcode-app-core/src/tool/bash.rs:88-128]().

Sources: [crates/jcode-app-core/src/tool/bash.rs:13-128]()

---

## 2. Background Process Management & Persistence

The background task engine, orchestrated by `BackgroundTaskManager` in `jcode-base`, allows commands to run asynchronously while persisting state for crash recovery and real-time updates [crates/jcode-base/src/background.rs:1-60]().

```mermaid
graph TD
    subcode["Natural Language Space"]
    userIntent["Agent invokes bash tool with run_in_background: true"] --> toolExec

    subcode2["Code Entity Space"]
    toolExec["BashTool::execute"] --> spawnMgr["BackgroundTaskManager::spawn_with_notify"]
    spawnMgr --> runningTask["RunningTask & Tokio JoinHandle"]
    runningTask --> statusJson["Write TaskStatusFile to output_dir/*.status.json"]
    runningTask --> outputStream["Pipe stdout/stderr to output_dir/*.output"]
    runningTask --> watchdog["Stall Watchdog Monitor"]
    watchdog --> busEvent["Publish BusEvent::BackgroundTaskStalled or Progress"]
```
*Figure 1: Natural Language to Code Entity Space mapping for background task orchestration [crates/jcode-base/src/background.rs:48-120]().*

### Lifecycle and State Synchronization
- **File-Backed Persistence**: Tasks maintain dedicated `.status.json` and `.output` files under the task directory, enabling detached tasks to survive server reloads and crashes [crates/jcode-base/src/background.rs:91-98]().
- **Stall Watchdogs**: Each background task can configure a stall timer (`stall_wake_seconds`). A dedicated watchdog task fires a `BusEvent::BackgroundTaskStalled` if no output or progress events arrive within the configured threshold [crates/jcode-base/src/background.rs:41-47]().
- **Process Reaping**: Detached tasks monitor child PIDs via platform integration (`try_reap_child_process`) to update status files upon exit [crates/jcode-base/src/background.rs:148-178]().

Sources: [crates/jcode-base/src/background.rs:1-178](), [crates/jcode-app-core/src/tool/bg.rs:1-103]()

---

## 3. Command Risk Architecture (`jcode-command-risk`)

To prevent catastrophic accidents like issue #604 (`rm -rf ~`), `jcode` uses a deterministic, zero-I/O safety analysis pipeline inside the `jcode-command-risk` crate [crates/jcode-command-risk/src/lib.rs:1-34](). It operates as a high-recall filter (Stage 1) before any reflection or execution occurs [crates/jcode-command-risk/src/lib.rs:10-17]().

```mermaid
graph TD
    subcode["Natural Language Space"]
    userCmd["Agent requests shell execution (e.g. rm -rf ~)"] --> tokenize

    subcode2["Code Entity Space"]
    tokenize["tokenize::split_segments & tokenize"] --> tokens["Vec<Token> (with flags & redirect targets)"]
    tokens --> riskCtx["RiskContext (working_dir, home_dir, scratch_dir)"]
    riskCtx --> assess["jcode_command_risk::assess(command, &ctx) -> RiskAssessment"]
    
    assess --> levelCheck{RiskLevel}
    levelCheck -->|Safe / Low| runImmediate["Run Immediately"]
    levelCheck -->|Confirm| reflectGate["GateOutcome::Reflect (Force Justification)"]
    levelCheck -->|Catastrophic| denyGate["GateOutcome::Deny (Absolute Block)"]
```
*Figure 2: Data flow and transformation pipeline bridging natural language commands to `jcode-command-risk` assessment and gating entities [crates/jcode-command-risk/src/lib.rs:35-87]().*

### 3.1 Tokenization (`tokenize.rs`)
The custom shell tokenizer splits commands into logical segments separated by operators (`&&`, `||`, `;`, `|`, `\n`, `(`, `)`) [crates/jcode-command-risk/src/tokenize.rs:56-87](). 
- **Heredoc Containment**: Heredoc bodies are stripped (`without_heredoc_bodies`) to ensure that scripts or payloads inside heredocs (e.g., `cat <<'EOF' \n rm -rf ~ \n EOF`) are treated as literal data rather than active command source [crates/jcode-command-risk/src/tokenize.rs:96]().
- **Token Flags**: Each `Token` tracks whether it receives a pipe (`receives_pipe`), acts as a truncating redirect target (`is_truncating_redirect_target`), or represents a recursive flag (`is_recursive_flag`, detecting `-rf`, `--recursive`, etc.) [crates/jcode-command-risk/src/tokenize.rs:8-54]().

Sources: [crates/jcode-command-risk/src/tokenize.rs:1-100]()

### 3.2 Path Analysis and Normalization (`paths.rs`)
Path resolution maps raw arguments (such as `~`, `$HOME`, or relative paths) to absolute paths using a lexical-only expansion engine (`expand`) that never touches disk or triggers slow I/O operations [crates/jcode-command-risk/src/paths.rs:79-98]().
- **Lexical Normalization**: `normalize` strips `.` and `..` components to prevent traversal attacks like `rm -rf ~/../..` from bypassing filters [crates/jcode-command-risk/src/paths.rs:132-147]().
- **Protected Targets**: `is_catastrophic_target` validates absolute system paths (`/`, `/etc`, `/usr`, etc.) and recursive home subpaths (`.ssh`, `.gnupg`, `.aws`, `.kube`, `.docker`) [crates/jcode-command-risk/src/paths.rs:15-52, 153-190](). Individual credential files inside these directories are protected as strictly as the directories themselves [crates/jcode-command-risk/src/paths_tests.rs:184-200]().

Sources: [crates/jcode-command-risk/src/paths.rs:1-201](), [crates/jcode-command-risk/src/paths_tests.rs:1-200]()

### 3.3 Risk Assessment Levels (`lib.rs`)
The engine categorizes commands into four strict hierarchical `RiskLevel` variants [crates/jcode-command-risk/src/lib.rs:44-57]():

| Risk Level | Behavior & Execution Rule |
| :--- | :--- |
| **`Safe`** | No destructive potential detected. Runs immediately with zero overhead [crates/jcode-command-risk/src/lib.rs:46](). |
| **`Low`** | Destructive potential bounded inside the project working directory or temp folders (e.g., `rm -rf target`). Runs immediately but is recorded [crates/jcode-command-risk/src/lib.rs:48-50](). |
| **`Confirm`** | Target cannot be resolved statically (e.g., `rm -rf $TARGET`). Requires the model to provide a substantive user-backed justification before proceeding [crates/jcode-command-risk/src/lib.rs:51-53](). |
| **`Catastrophic`** | Targets home, system root, or credential stores. Absolute un-unlockable denial; no amount of model justification can execute it [crates/jcode-command-risk/src/lib.rs:54-56](). |

Sources: [crates/jcode-command-risk/src/lib.rs:40-70]()

### 3.4 Destructive-Command Gate and Reflection Loop (`gate.rs`, `bash_destructive_gate.rs`)
The integration with the `bash` tool is governed by `destructive_command_refusal` [crates/jcode-app-core/src/tool/bash_destructive_gate.rs:13-45](). When a command is assessed:
1. If the level is `Safe` or `Low`, execution proceeds [crates/jcode-app-core/src/tool/bash_destructive_gate.rs:25-27]().
2. If `Catastrophic`, it is blocked outright with a hard denial reason [crates/jcode-command-risk/src/gate.rs]().
3. If `Confirm`, the gate returns a reflection prompt (`GateOutcome::Reflect`) [crates/jcode-app-core/src/tool/bash_destructive_gate.rs:38-43](). A blind retry with identical parameters or empty affirmations (e.g. `"yes"`, `"ok"`) is rejected; the model must supply a substantive justification referencing the user's actual prompt history [crates/jcode-command-risk/src/gate_tests.rs:70-112]().

Sources: [crates/jcode-app-core/src/tool/bash_destructive_gate.rs:1-45](), [crates/jcode-command-risk/src/gate_tests.rs:1-124]()

---

# Page: Browser Automation and Web Tools

# Browser Automation and Data Handoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/browser.rs](crates/jcode-app-core/src/tool/browser.rs)
- [crates/jcode-app-core/src/tool/browser_fast.rs](crates/jcode-app-core/src/tool/browser_fast.rs)
- [crates/jcode-app-core/src/tool/browser_fast_actions.rs](crates/jcode-app-core/src/tool/browser_fast_actions.rs)
- [crates/jcode-app-core/src/tool/browser_fast_live_tests.rs](crates/jcode-app-core/src/tool/browser_fast_live_tests.rs)
- [crates/jcode-app-core/src/tool/browser_fast_tests.rs](crates/jcode-app-core/src/tool/browser_fast_tests.rs)
- [crates/jcode-app-core/src/tool/browser_jev.rs](crates/jcode-app-core/src/tool/browser_jev.rs)
- [crates/jcode-app-core/src/tool/browser_live_1743_tests.rs](crates/jcode-app-core/src/tool/browser_live_1743_tests.rs)
- [crates/jcode-app-core/src/tool/browser_session_tests.rs](crates/jcode-app-core/src/tool/browser_session_tests.rs)
- [crates/jcode-app-core/src/tool/browser_tests.rs](crates/jcode-app-core/src/tool/browser_tests.rs)
- [crates/jcode-app-core/src/tool/browser_user_browser_tests.rs](crates/jcode-app-core/src/tool/browser_user_browser_tests.rs)
- [crates/jcode-base/examples/voice_intent_latency.rs](crates/jcode-base/examples/voice_intent_latency.rs)
- [crates/jcode-base/src/browser.rs](crates/jcode-base/src/browser.rs)
- [crates/jcode-base/src/browser_session.rs](crates/jcode-base/src/browser_session.rs)
- [crates/jcode-base/src/browser_tests.rs](crates/jcode-base/src/browser_tests.rs)
- [crates/jcode-base/src/browser_update.rs](crates/jcode-base/src/browser_update.rs)
- [crates/jcode-base/src/jev.rs](crates/jcode-base/src/jev.rs)
- [crates/jcode-base/src/jev/laya.rs](crates/jcode-base/src/jev/laya.rs)
- [crates/jcode-base/src/jev/transport_tests.rs](crates/jcode-base/src/jev/transport_tests.rs)
- [crates/jcode-base/src/subscription_notice.rs](crates/jcode-base/src/subscription_notice.rs)
- [crates/jcode-base/src/voice_intent.rs](crates/jcode-base/src/voice_intent.rs)
- [crates/jcode-provider-openrouter-runtime/src/issue_1056_tests.rs](crates/jcode-provider-openrouter-runtime/src/issue_1056_tests.rs)
- [crates/jcode-tui-markdown/src/markdown_latex_image_tests.rs](crates/jcode-tui-markdown/src/markdown_latex_image_tests.rs)
- [docs/BROWSER_FAST_AGENT.md](docs/BROWSER_FAST_AGENT.md)
- [docs/browser-task-handoff-verification.md](docs/browser-task-handoff-verification.md)
- [docs/browser-task-handoff.md](docs/browser-task-handoff.md)
- [scripts/browser_handoff_fixture.py](scripts/browser_handoff_fixture.py)
- [scripts/test_browser_handoff_live.py](scripts/test_browser_handoff_live.py)

</details>



## Purpose and Scope
This page details the browser automation and web tooling architecture within `jcode`, focusing on the Firefox Agent Bridge integration, target browser detection, direct tool actions via `BrowserTool`, and autonomous multi-step browser task delegation through `browser_fast` and `browser_jev`. These subsystems enable `jcode` agents to inspect pages, execute scripts, interact with DOM elements, and hand off complex workflows to the typed Jev decision transport.

---

## 1. Browser Detection and Target Resolution
`jcode` scans the host environment to detect installed web browsers (Firefox, Google Chrome, Chromium, Microsoft Edge, Brave, and Safari) and resolves a target browser instance for execution. 

Target selection is governed by `detect_target_browser()` and `resolve_target_browser()`, which check environment overrides (`JCODE_BROWSER`), saved preferences in storage, and system default browser registrations (`crates/jcode-base/src/browser.rs:130-174]`).

```mermaid
graph TD
    subgraph Natural Language Space
        A["Detect default or requested browser"]
    end
    subgraph Code Entity Space
        B["detect_target_browser()"] --> C["JCODE_BROWSER env check"]
        C --> D["saved_browser_preference()"]
        D --> E["browser_detect::system_default_browser_id()"]
        E --> F["resolve_detection()"]
        F --> G["BrowserDetection struct"]
    end
    A --> B
```
*Sources: [crates/jcode-base/src/browser.rs:130-174](), [crates/jcode-base/src/browser_detect.rs]()*

Sources: [crates/jcode-base/src/browser.rs:130-174](), [crates/jcode-base/src/browser_detect.rs]()

---

## 2. Firefox Agent Bridge Integration and Binary Management
The bridge architecture relies on the `firefox_agent_bridge` native host and browser extensions. Path management and asset unpacking are handled in `crates/jcode-base/src/browser.rs`.

```mermaid
graph TD
    subgraph Natural Language Space
        A["Manage bridge host binaries and XPI extensions"]
    end
    subgraph Code Entity Space
        B["storage::jcode_dir()"] --> C["browser_dir()"]
        C --> D["browser_binary_path()"]
        C --> E["host_binary_path()"]
        C --> F["xpi_path()"]
        C --> G["setup_marker_path()"]
        E --> H["FirefoxBridgeProvider"]
    end
    A --> B
```
*Sources: [crates/jcode-base/src/browser.rs:50-92](), [crates/jcode-app-core/src/tool/browser.rs:158-164]()*

- **Directory Layout**: Binaries, extension archives (`.xpi`), and setup markers are placed under `~/.jcode/browser/` (`browser_dir()`), containing `browser` executables and `firefox-agent-bridge-host` binaries [crates/jcode-base/src/browser.rs:58-92]().
- **WebSocket Transport**: The native host communicates with extensions and exposes automation hooks.
- **Health Probing**: `BrowserStatus` evaluates binary installation, extension setup completion, version compatibility, and active response pings across mandatory action probes (`evaluate`, `listFrames`, `scroll`, `uploadFile`) [crates/jcode-base/src/browser.rs:19-48]().

Sources: [crates/jcode-base/src/browser.rs:19-92](), [crates/jcode-app-core/src/tool/browser.rs:158-192]()

---

## 3. Browser Tool Interface and Direct Actions
The `BrowserTool` struct exposes browser capabilities to the LLM agent via a structured tool schema, implementing the `Tool` trait and dispatching actions through the `BrowserProvider` trait [crates/jcode-app-core/src/tool/browser.rs:14-156]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Execute direct browser command"]
    end
    subgraph Code Entity Space
        B["BrowserTool::execute"] --> C{"action == handoff?"}
        C -- Yes --> D["browser_fast::handoff"]
        C -- No --> E["FirefoxBridgeProvider::execute"]
        E --> F["bridge_request"]
        F --> G["WebSocket / Native Host RPC"]
    end
    A --> B
```
*Sources: [crates/jcode-app-core/src/tool/browser.rs:14-156](), [crates/jcode-app-core/src/tool/browser_fast.rs:60-83]()*

- **Input Parsing**: `BrowserInput` deserializes parameters such as `action`, `goal`, `tab_id`, `frame_id`, `selector`, `text`, `script`, and `candidates` [crates/jcode-app-core/src/tool/browser.rs:37-110]().
- **Primitive Mapping**: High-level actions map to bridge RPC commands. For instance, `snapshot` maps to `getContent` with annotated formatting, `eval` maps to `evaluate`, and `interactables` maps to `getInteractables` [crates/jcode-app-core/src/tool/browser_tests.rs:80-168]().

Sources: [crates/jcode-app-core/src/tool/browser.rs:37-156](), [crates/jcode-app-core/src/tool/browser_tests.rs:80-168]()

---

## 4. Fast Browser Agent and Task Handoff (`browser_fast` & `browser_jev`)
When an agent invokes `browser(action="handoff")`, execution transfers to the autonomous fast browser agent (`browser_fast.rs`), which executes an iterative observation, decision, and execution loop [crates/jcode-app-core/src/tool/browser_fast.rs:60-83]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Autonomous browser task execution"]
    end
    subgraph Code Entity Space
        B["browser_fast::run"] --> C["Observe Page State & DOM"]
        C --> D["JevTransport::decide"]
        D --> E{"Choice == done / hand_back?"}
        E -- No --> F["Execute Selected Action"]
        F --> G["Append Result & Trace"]
        G --> C
        E -- Yes --> H["Return Final ToolOutput"]
    end
    A --> B
```
*Sources: [crates/jcode-app-core/src/tool/browser_fast.rs:60-83](), [crates/jcode-app-core/src/tool/browser_jev.rs:11-25]()*

- **Subscription-First Decisions**: `JevTransport` leverages the typed Decisions API (`typesafe/jev-1.13`) rather than unstructured chat completions. Jev selects from an authoritative catalog of offered action IDs (`a0`, `a1`, ..., `done`, `hand_back`) without generating arbitrary executable script payloads [crates/jcode-app-core/src/tool/browser_jev.rs:11-97]().
- **Credential Redirection & Security**: `redact_credentials()` sanitizes sensitive tokens (bearer tokens, API keys, JWTs, password fields) from output payloads prior to logging or returning trace data [crates/jcode-app-core/src/tool/browser_fast.rs:89-146]().
- **History Compaction**: To fit serialized request budgets (`MAX_REQUEST`), the transport omits older page snapshots while retaining recent results and compaction notices [crates/jcode-app-core/src/tool/browser_jev.rs:111-151]().

Sources: [crates/jcode-app-core/src/tool/browser_fast.rs:60-146](), [crates/jcode-app-core/src/tool/browser_jev.rs:11-151]()

---

## 5. Verification and Safety Boundaries
Handoff executions enforce rigorous safety and error handling mechanisms:

- **Confidence Thresholds**: Actions falling below required confidence thresholds trigger read-only observations or scroll exploration rather than risky mutations [docs/browser-task-handoff.md:33-37]().
- **Capability Assistance**: If required scripts or text parameters are missing, Jev requests help (`requested_help=script` or `text`), prompting the main agent to supply exact candidates before resuming [docs/browser-task-handoff.md:43-46]().
- **Live Harness Validation**: Acceptance scripts (`scripts/test_browser_handoff_live.py`) execute regression tests against isolated loopback fixtures to verify multi-step search, nested scrolling, and login handoffs [scripts/test_browser_handoff_live.py:98-131]().

Sources: [docs/browser-task-handoff.md:22-67](), [scripts/test_browser_handoff_live.py:1-136]()

---

# Page: Client-Server Protocol

# Client-Server Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/protocol_tests/comm_requests.rs](crates/jcode-app-core/src/protocol_tests/comm_requests.rs)
- [crates/jcode-app-core/src/protocol_tests/comm_responses.rs](crates/jcode-app-core/src/protocol_tests/comm_responses.rs)
- [crates/jcode-app-core/src/protocol_tests/core_events.rs](crates/jcode-app-core/src/protocol_tests/core_events.rs)
- [crates/jcode-app-core/src/protocol_tests/misc_events.rs](crates/jcode-app-core/src/protocol_tests/misc_events.rs)
- [crates/jcode-app-core/src/protocol_tests/randomized.rs](crates/jcode-app-core/src/protocol_tests/randomized.rs)
- [crates/jcode-app-core/src/server/client_api.rs](crates/jcode-app-core/src/server/client_api.rs)
- [crates/jcode-app-core/src/server/client_comm_channels.rs](crates/jcode-app-core/src/server/client_comm_channels.rs)
- [crates/jcode-app-core/src/server/client_comm_context.rs](crates/jcode-app-core/src/server/client_comm_context.rs)
- [crates/jcode-app-core/src/server/client_lifecycle.rs](crates/jcode-app-core/src/server/client_lifecycle.rs)
- [crates/jcode-app-core/src/server/client_lifecycle_tests.rs](crates/jcode-app-core/src/server/client_lifecycle_tests.rs)
- [crates/jcode-app-core/src/server/client_lightweight_control.rs](crates/jcode-app-core/src/server/client_lightweight_control.rs)
- [crates/jcode-app-core/src/server/comm_sync.rs](crates/jcode-app-core/src/server/comm_sync.rs)
- [crates/jcode-app-core/src/tool/communicate_tests/input_format.rs](crates/jcode-app-core/src/tool/communicate_tests/input_format.rs)
- [crates/jcode-base/src/session_metrics.rs](crates/jcode-base/src/session_metrics.rs)
- [crates/jcode-protocol/src/comm_format.rs](crates/jcode-protocol/src/comm_format.rs)
- [crates/jcode-protocol/src/lib.rs](crates/jcode-protocol/src/lib.rs)
- [crates/jcode-protocol/src/protocol_tests/comm_requests.rs](crates/jcode-protocol/src/protocol_tests/comm_requests.rs)
- [crates/jcode-protocol/src/protocol_tests/comm_responses.rs](crates/jcode-protocol/src/protocol_tests/comm_responses.rs)
- [crates/jcode-protocol/src/protocol_tests/core_events.rs](crates/jcode-protocol/src/protocol_tests/core_events.rs)
- [crates/jcode-protocol/src/protocol_tests/misc_events.rs](crates/jcode-protocol/src/protocol_tests/misc_events.rs)
- [crates/jcode-protocol/src/protocol_tests/randomized.rs](crates/jcode-protocol/src/protocol_tests/randomized.rs)
- [crates/jcode-protocol/src/wire.rs](crates/jcode-protocol/src/wire.rs)
- [crates/jcode-swarm-core/src/lib.rs](crates/jcode-swarm-core/src/lib.rs)
- [crates/jcode-tui/src/tui/app/remote/swarm_plan_core.rs](crates/jcode-tui/src/tui/app/remote/swarm_plan_core.rs)
- [crates/jcode-tui/src/tui/backend.rs](crates/jcode-tui/src/tui/backend.rs)

</details>



The purpose and scope of this page is to detail the `jcode-protocol` wire format, including `Request` and `ServerEvent` enums, communication formatting (`comm_format`), history synchronization, randomized protocol validation tests, and transport primitives. The jcode system employs a single-server, multi-client architecture where communication is conducted via newline-delimited JSON (NDJSON) over Unix domain sockets or network streams [crates/jcode-protocol/src/lib.rs:3-5]().

---

## 1. Protocol Overview and Transport Architecture

The wire protocol is structured around asynchronous message passing between clients (such as the TUI, remote clients, SDKs, or mobile gateways) and the daemon server. The transport abstraction manages byte streams, line framing, and asynchronous serialization.

### Connection and Stream Flow
Clients connect via Unix domain sockets using `Client::connect` or `RemoteConnection`, exchanging JSON objects separated by newline characters (`\n`) [crates/jcode-app-core/src/server/client_api.rs:16-28](). The server uses dedicated handler routines in `client_lifecycle.rs` to process requests, manage session attachments, and stream incremental updates via `mpsc` and broadcast channels [crates/jcode-app-core/src/server/client_lifecycle.rs:58-73]().

**Diagram: Protocol Message Exchange and Routing**
```mermaid
sequenceDiagram
    participant C as "RemoteConnection [crates/jcode-tui/src/tui/backend.rs]"
    participant S as "client_lifecycle.rs [crates/jcode-app-core/src/server/client_lifecycle.rs]"
    participant A as "Agent [crates/jcode-app-core/src/agent.rs]"

    C->>S: "Request::Subscribe { id, target_session_id, working_dir }"
    S-->>C: "ServerEvent::Ack { id }"
    
    C->>S: "Request::Message { id, content }"
    S->>A: "handle_agent_task()"
    
    loop "Streaming Turn"
        A-->>S: "ServerEvent::TextDelta { text }"
        S-->>C: "ServerEvent::TextDelta { text }"
        
        A-->>S: "ServerEvent::ToolStart { id, name }"
        S-->>C: "ServerEvent::ToolStart { id, name }"
        
        A-->>S: "ServerEvent::ToolDone { id, name, output }"
        S-->>C: "ServerEvent::ToolDone { id, name, output }"
    end
    
    A-->>S: "Turn Complete"
    S-->>C: "ServerEvent::Done { id }"
```
Sources: [crates/jcode-protocol/src/wire.rs:57-182](), [crates/jcode-app-core/src/server/client_lifecycle.rs:58-73](), [crates/jcode-tui/src/tui/backend.rs:235-245]()

---

## 2. Request and ServerEvent Enums

The core protocol definitions reside in `crates/jcode-protocol/src/wire.rs`, establishing typed serialization contracts for client requests and server event streams.

### Request Variants
Requests are tagged by a `"type"` field in JSON and carry a unique `id: u64` for correlation and cancellation [crates/jcode-protocol/src/wire.rs:55-57]().

| Variant | Purpose | Key Fields |
| :--- | :--- | :--- |
| `Message` | Sends user input and optional images to the agent [crates/jcode-protocol/src/wire.rs:71-87](). | `id`, `content`, `images`, `active_skill`, `no_reply` [crates/jcode-protocol/src/wire.rs:72-86]() |
| `Subscribe` | Attaches a client to a server session, establishing working directories and recovery options [crates/jcode-protocol/src/wire.rs:151-182](). | `id`, `working_dir`, `target_session_id`, `continue_on_disconnect`, `terminal_env` [crates/jcode-protocol/src/wire.rs:152-182]() |
| `Cancel` | Aborts current model generation [crates/jcode-protocol/src/wire.rs:90-91](). | `id` [crates/jcode-protocol/src/wire.rs:91]() |
| `SoftInterrupt` | Injects a message at the next safe execution point without cancelling tools [crates/jcode-protocol/src/wire.rs:98-107](). | `id`, `content`, `images`, `urgent` [crates/jcode-protocol/src/wire.rs:99-106]() |
| `GetHistory` | Requests full conversation history for client synchronization [crates/jcode-app-core/src/server/client_state.rs:24-26](). | `id` [crates/jcode-app-core/src/server/client_state.rs:24-26]() |
| `GetCompactedHistory` | Requests compacted conversation history with a budget of visible messages [crates/jcode-app-core/src/server/client_state.rs:24-26](). | `id`, `visible_messages` [crates/jcode-app-core/src/server/client_state.rs:24-26]() |
| `ResumeSession` | Switches the active client attachment to a specific existing session [crates/jcode-app-core/src/server/client_session.rs:21-23](). | `session_id`, `allow_session_takeover` [crates/jcode-protocol/src/wire.rs:168-171]() |

Sources: [crates/jcode-protocol/src/wire.rs:55-182](), [crates/jcode-app-core/src/server/client_state.rs:24-26](), [crates/jcode-app-core/src/server/client_session.rs:21-23]()

### ServerEvent Categories
Server events stream responses, execution updates, and state synchronizations back to the client:
*   **Token & Text Deltas**: `ServerEvent::TextDelta`, `ServerEvent::TokenUsage`, and thinking state markers (`ThinkingStart`, `ThinkingEnd`) [crates/jcode-tui/src/tui/backend.rs:128-174]().
*   **Tool Execution Lifecycle**: `ServerEvent::ToolStart`, `ServerEvent::ToolInput`, `ServerEvent::ToolExec`, and `ServerEvent::ToolDone` [crates/jcode-tui/src/tui/backend.rs:132-155]().
*   **History & State**: `ServerEvent::History`, `ServerEvent::SessionId`, and `ServerEvent::Done` [tests/e2e/disconnect.rs:85-87]().
*   **Swarm Coordination**: `ServerEvent::CommMembers`, `ServerEvent::CommMessage`, and plan status sync events [crates/jcode-protocol/src/wire.rs:360-375]().

Sources: [crates/jcode-tui/src/tui/backend.rs:128-197](), [crates/jcode-protocol/src/wire.rs:302-375]()

---

## 3. Communication Formatting (`comm_format`)

The `comm_format` module (`crates/jcode-protocol/src/comm_format.rs`) provides helper utilities for rendering swarm member states, formatting shared context entries, building participant lists, and handling message summaries.

### Key Formatting Functions
*   `format_comm_members(current_session_id: &str, members: &[AgentInfo]) -> String`: Builds a formatted inventory of active agents in the workspace, handling duplicate friendly names and displaying lifecycle statuses, durations, and active task labels [crates/jcode-protocol/src/comm_format.rs:134-188]().
*   `format_comm_context_entries(entries: &[ContextEntry]) -> String`: Formats shared context blackboards shared across swarm sessions [crates/jcode-protocol/src/comm_format.rs:82-96]().
*   `validate_swarm_tldr(tldr: Option<&str>, body: &str, context: &str) -> Result<Option<String>, String>`: Validates sender-provided TLDR summaries for long swarm messages (enforced when message length exceeds `SWARM_TLDR_REQUIRED_OVER_CHARS`) [crates/jcode-swarm-core/src/lib.rs:25-49]().

Sources: [crates/jcode-protocol/src/comm_format.rs:82-188](), [crates/jcode-swarm-core/src/lib.rs:25-49]()

---

## 4. History Synchronization and Disconnect Handling

When clients connect or reattach, history synchronization ensures state parity without duplicating payloads.

### Reconnection and Disconnect Dispositions
The server evaluates disconnect events in `crates/jcode-app-core/src/server/client_disconnect_cleanup.rs` to determine whether a session has closed normally, reloaded, or crashed [crates/jcode-app-core/src/server/client_disconnect_cleanup.rs:36-55]().
*   **Closed**: Disconnections occurring after a turn is `Done` or on idle sessions result in normal cleanup (`SessionStatus::Closed`) [crates/jcode-app-core/src/server/client_disconnect_cleanup.rs:44-48](), [tests/e2e/disconnect.rs:141]().
*   **Crashed**: Abrupt socket termination while processing is active marks the session as crashed (`SessionStatus::Crashed`), unless a reload marker is present [crates/jcode-app-core/src/server/client_disconnect_cleanup.rs:49-54](), [tests/e2e/disconnect.rs:138-139]().
*   **`continue_on_disconnect`**: Remote clients can opt in to keep running turns alive when their specific transport disconnects, allowing later reattachment to historical states and future live events [crates/jcode-protocol/src/wire.rs:177-181]().

Sources: [crates/jcode-app-core/src/server/client_disconnect_cleanup.rs:36-66](), [tests/e2e/disconnect.rs:134-152]()

---

## 5. Randomized Protocol Tests and Transport Crate

Protocol correctness is validated through automated wire-format roundtrip tests and randomized property tests [crates/jcode-protocol/src/protocol_tests/misc_events.rs:1-43]().

### Protocol Test Suites
*   **Roundtrip Serialisation**: `misc_events.rs` and `core_events.rs` verify that `Request` and `ServerEvent` enums serialize and deserialize correctly with correct tag mappings, default values, and legacy compatibility aliases [crates/jcode-protocol/src/protocol_tests/misc_events.rs:1-26](), [crates/jcode-protocol/src/protocol_tests/core_events.rs:1-15]().
*   **Randomized Fuzzing**: Randomized protocol test suites generate arbitrary request and event sequences, ensuring protocol parsers handle malformed input gracefully and maintain strict framing invariants.
*   **Transport Crate**: The underlying transport layer (`crate::transport`) manages stream splitting (`into_split()`), buffered line reading (`BufReader`), and async write flushing across Unix sockets and named pipes [crates/jcode-app-core/src/server/client_api.rs:21-25](), [tests/e2e/disconnect.rs:61-63]().

Sources: [crates/jcode-protocol/src/protocol_tests/misc_events.rs:1-43](), [crates/jcode-protocol/src/protocol_tests/core_events.rs:1-15](), [crates/jcode-app-core/src/server/client_api.rs:20-28]()

---

# Page: Task State, Todos and Quality Gates

# Task State, Todos and Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server/comm_control_tests.rs](crates/jcode-app-core/src/server/comm_control_tests.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/assign_busy_skip.rs](crates/jcode-app-core/src/server/comm_control_tests/assign_busy_skip.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/assign_double.rs](crates/jcode-app-core/src/server/comm_control_tests/assign_double.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/auto_worker_filter.rs](crates/jcode-app-core/src/server/comm_control_tests/auto_worker_filter.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/client_attached_dispatch.rs](crates/jcode-app-core/src/server/comm_control_tests/client_attached_dispatch.rs)
- [crates/jcode-app-core/src/server/comm_plan.rs](crates/jcode-app-core/src/server/comm_plan.rs)
- [crates/jcode-app-core/src/server/comm_plan_tests.rs](crates/jcode-app-core/src/server/comm_plan_tests.rs)
- [crates/jcode-app-core/src/server/swarm_todo_link.rs](crates/jcode-app-core/src/server/swarm_todo_link.rs)
- [crates/jcode-app-core/src/tool/todo.rs](crates/jcode-app-core/src/tool/todo.rs)
- [crates/jcode-app-core/src/turn_cancel_registry.rs](crates/jcode-app-core/src/turn_cancel_registry.rs)
- [crates/jcode-base/src/todo.rs](crates/jcode-base/src/todo.rs)
- [crates/jcode-plan/src/mermaid.rs](crates/jcode-plan/src/mermaid.rs)
- [crates/jcode-task-types/src/lib.rs](crates/jcode-task-types/src/lib.rs)
- [crates/jcode-todo-policy/src/stages.rs](crates/jcode-todo-policy/src/stages.rs)
- [crates/jcode-todo-policy/src/store.rs](crates/jcode-todo-policy/src/store.rs)
- [crates/jcode-tui/src/tui/app/tests/todo_card.rs](crates/jcode-tui/src/tui/app/tests/todo_card.rs)
- [crates/jcode-tui/src/tui/app/todos_view.rs](crates/jcode-tui/src/tui/app/todos_view.rs)
- [crates/jcode-tui/src/tui/ui_messages.rs](crates/jcode-tui/src/tui/ui_messages.rs)
- [crates/jcode-tui/src/tui/ui_messages/tests.rs](crates/jcode-tui/src/tui/ui_messages/tests.rs)
- [crates/jcode-tui/src/tui/ui_todo_stages.rs](crates/jcode-tui/src/tui/ui_todo_stages.rs)
- [crates/jcode-tui/src/tui/ui_todo_stages_tests.rs](crates/jcode-tui/src/tui/ui_todo_stages_tests.rs)

</details>



## Purpose and Scope

This page details the underlying architecture, data models, tool implementations, and terminal user interface (TUI) rendering pipelines governing task management, todos, quality gates, and auto-poke behaviors in `jcode`. It covers the core structures in `jcode-task-types` and `jcode-base/todo.rs`, tool execution via `TodoTool`, deferred quality-gate observations, and their visualization in the ratatui TUI.

---

## 1. Task Data Models (`jcode-task-types` and `jcode-base`)

The task subsystem relies on structured definitions located in `jcode-task-types` and exposed through `jcode-base/todo.rs`. These models represent goals, milestones, steps, todo items, plans, and semantic assessment states.

### Core Structures

*   **`Goal`**: Represents high-level objectives with scope (`GoalScope::Global` or `GoalScope::Project`), lifecycle status (`GoalStatus`), success criteria, milestones, and progress updates [`crates/jcode-task-types/src/lib.rs:4-137`]().
*   **`GoalMilestone`** & **`GoalStep`**: Hierarchical breakdowns nested within a `Goal` to track intermediate progress [`crates/jcode-task-types/src/lib.rs:85-101`]().
*   **`TodoItem`**: Individual task units handled by the agent, featuring identifiers, content, statuses (`pending`, `in_progress`, `completed`, `cancelled`), priorities, and confidence tracking [`crates/jcode-base/src/todo.rs:8`]().
*   **`TodoPlan`**: Captures user intention, understanding state, and high-level routing [`crates/jcode-base/src/todo.rs:135-141`]().

### Semantic Assessment Enums

`jcode-task-types` uses semantic assessment enums that serialize to snake_case strings while preserving backwards compatibility for legacy numeric scores (`0–100`) from historical session logs:

*   **`ConfidenceState`**: Tracks the model's certainty regarding an item's correctness or completion [`crates/jcode-task-types/src/lib.rs:197-222`]().
*   **`IntentUnderstanding`**: Assesses how accurately the agent interprets user requirements.
*   **`FeedbackLoopState`**: Measures whether requirements have operational or test feedback loops.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["User Task Description"] --> B["High-Level Objective"]
        B --> C["Milestones & Steps"]
        C --> D["Granular Todo Items"]
    end

    subgraph "Code Entity Space"
        E["Goal_struct\ncratestasktypeslib.rs:110-137"] --> F["GoalMilestone_struct\ncratestasktypeslib.rs:94-101"]
        F --> G["GoalStep_struct\ncratestasktypeslib.rs:85-91"]
        G --> H["TodoItem_struct\ncratebasechodors:8"]
    end

    B --- E
    C --- F
    C --- G
    D --- H

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `crates/jcode-task-types/src/lib.rs:4-222`, `crates/jcode-base/src/todo.rs:8-141`.

---

## 2. TodoTool Execution and State Persistence (`jcode-app-core`)

The `TodoTool` (`crates/jcode-app-core/src/tool/todo.rs`) manages dynamic modification of session plans, todos, and goals via tool invocations made by the agent.

### Input Parsing and Normalization

When the agent invokes the tool, inputs are parsed via `parse_todo_input`, validating todo statuses against a canonical vocabulary (`pending`, `in_progress`, `completed`, `cancelled`) [`crates/jcode-app-core/src/tool/todo.rs:75-95`]().

### Confidence History Folding

To prevent agents from manufacturing false-positive intermediate steps, confidence history is strictly tool-maintained. The `merge_confidence_history` function records at most one confidence observation per tool write, building an append-only trace that distinguishes steady evidence building from end-of-task bulk confirmation [`crates/jcode-app-core/src/tool/todo.rs:34-73`]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NI["Agent Tool Invocation JSON"] -->|Parsed| TP["TodoInput Payload"]
    end

    subgraph "Code Entity Space"
        TP --> PI["parse_todo_input\ncrateappcoretooltodors:75-95"]
        PI --> MCH["merge_confidence_history\ncrateappcoretooltodors:34-73"]
        MCH --> ST["save_todos / save_goals\ncratebasetodors:33-124"]
        ST --> TU["todo_telemetry_update\ncrateappcoretooltodors:106-180"]
    end

    style NI fill:#fff,stroke:#000,stroke-width:1px
    style TP fill:#fff,stroke:#000,stroke-width:1px
    style PI fill:#fff,stroke:#000,stroke-width:1px
    style MCH fill:#fff,stroke:#000,stroke-width:1px
    style ST fill:#fff,stroke:#000,stroke-width:1px
    style TU fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `crates/jcode-app-core/src/tool/todo.rs:17-180`, `crates/jcode-base/src/todo.rs:33-124`.

---

## 3. Quality Gates, Observations and Auto-Poke

Quality gates ensure that incomplete work or unvalidated assumptions trigger corrective prompts or automated prompts (`/poke`).

### Gate Observations

Turn-scoped quality-check observations are stored separately from durable goals and plans using `load_gate_observations` and `save_gate_observations` [`crates/jcode-base/src/todo.rs:163-174`](). The `append_gate_observations` function appends new observations while enforcing a cap (`MAX_GATE_OBSERVATIONS`) to bound file growth during iterative turns [`crates/jcode-base/src/todo.rs:180-187`]().

### Quality-Gate Thresholds

`jcode-base/todo.rs` implements check functions for plan validation, verifying that intent understanding meets required thresholds, feedback loops are closed, and completion confidence is achieved [`crates/jcode-base/src/todo.rs:8`].

Sources: `crates/jcode-base/src/todo.rs:8-187`.

---

## 4. TUI Rendering, Stages, and Interactive Management

Todos and plans are visualized across the TUI using inline chat cards, pinned status bands, stage layouts, and swarm agent status chips.

### Inline Chat Cards (`/todos`)

Users can display the current session's todo list as an inline card in the chat using `/todos` or the bound hotkey [`crates/jcode-tui/src/tui/app/tests/todo_card.rs:1-24`]().
*   `toggle_todo_card()` pushes or dismisses trailing cards, ensuring at most one todo card is present in the transcript [`crates/jcode-tui/src/tui/app/todos_view.rs:28-38`]().
*   `refresh_todo_card_if_needed()` dynamically updates card content when underlying todo states or goal scores change on disk [`crates/jcode-tui/src/tui/app/todos_view.rs:70-88`]().

### Stage Layouts and Swarm Agent Chips

Todo cards incorporate multi-phase execution layouts via `crate::todo::stages::stage_layout` [`crates/jcode-tui/src/tui/ui_todo_stages.rs:3`](). Swarm workers linked through `TodoItem::assigned_to` are rendered as agent chips with live activity notes using `TodoCardAgent::from_member` [`crates/jcode-tui/src/tui/ui_todo_stages.rs:18-67`]().

Sources: `crates/jcode-tui/src/tui/app/tests/todo_card.rs:1-120`, `crates/jcode-tui/src/tui/app/todos_view.rs:16-135`, `crates/jcode-tui/src/tui/ui_todo_stages.rs:1-67`.

---

# Page: Terminal User Interface (TUI)

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-base/tests/header_cost_probe.rs](crates/jcode-base/tests/header_cost_probe.rs)
- [crates/jcode-tui/src/tui/app.rs](crates/jcode-tui/src/tui/app.rs)
- [crates/jcode-tui/src/tui/app/commands_review.rs](crates/jcode-tui/src/tui/app/commands_review.rs)
- [crates/jcode-tui/src/tui/app/input.rs](crates/jcode-tui/src/tui/app/input.rs)
- [crates/jcode-tui/src/tui/app/local.rs](crates/jcode-tui/src/tui/app/local.rs)
- [crates/jcode-tui/src/tui/app/navigation.rs](crates/jcode-tui/src/tui/app/navigation.rs)
- [crates/jcode-tui/src/tui/app/remote.rs](crates/jcode-tui/src/tui/app/remote.rs)
- [crates/jcode-tui/src/tui/app/remote/server_events.rs](crates/jcode-tui/src/tui/app/remote/server_events.rs)
- [crates/jcode-tui/src/tui/app/state_ui.rs](crates/jcode-tui/src/tui/app/state_ui.rs)
- [crates/jcode-tui/src/tui/app/tests.rs](crates/jcode-tui/src/tui/app/tests.rs)
- [crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs](crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs)
- [crates/jcode-tui/src/tui/app/tests/scroll_copy_01/part_01.rs](crates/jcode-tui/src/tui/app/tests/scroll_copy_01/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/ssh_remote.rs](crates/jcode-tui/src/tui/app/tests/ssh_remote.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle.rs](crates/jcode-tui/src/tui/app/tui_lifecycle.rs)
- [crates/jcode-tui/src/tui/app/tui_state.rs](crates/jcode-tui/src/tui/app/tui_state.rs)
- [crates/jcode-tui/src/tui/mod.rs](crates/jcode-tui/src/tui/mod.rs)
- [crates/jcode-tui/src/tui/ui.rs](crates/jcode-tui/src/tui/ui.rs)
- [crates/jcode-tui/src/tui/ui_frame_metrics.rs](crates/jcode-tui/src/tui/ui_frame_metrics.rs)
- [crates/jcode-tui/src/tui/ui_header.rs](crates/jcode-tui/src/tui/ui_header.rs)
- [crates/jcode-tui/src/tui/ui_prepare.rs](crates/jcode-tui/src/tui/ui_prepare.rs)
- [crates/jcode-tui/src/tui/ui_prepare/tests.rs](crates/jcode-tui/src/tui/ui_prepare/tests.rs)
- [crates/jcode-tui/src/tui/ui_tests/mod.rs](crates/jcode-tui/src/tui/ui_tests/mod.rs)
- [crates/jcode-tui/src/tui/ui_viewport.rs](crates/jcode-tui/src/tui/ui_viewport.rs)

</details>



The `jcode` Terminal User Interface (TUI) is a high-performance terminal application built on top of [ratatui](https://ratatui.rs/). It provides a multi-pane environment featuring real-time streaming markdown, interactive diffs, animated status headers, and integrated Mermaid diagram rendering. The TUI is designed to remain responsive even during heavy LLM streaming or complex tool execution by utilizing a multi-stage rendering pipeline and aggressive caching.

This page serves as a high-level parent overview of the TUI architecture. Detailed implementation aspects are delegated to dedicated child pages.

### System Architecture

The TUI architecture is centered around the `App` struct [crates/jcode-tui/src/tui/app.rs:42-50](), which manages the relationship between the terminal event loop, application state, and rendering pipeline. It supports multiple runtime modes, including `RemoteClient`, `Replay`, and `TestHarness` [crates/jcode-tui/src/tui/app.rs:47-55]().

Diagram: TUI Subsystem and Code Entity Mapping
```mermaid
graph TD
    subgraph "Core Runtime"
        AppStruct["App"] --> TuiCore["TuiCore"]
        AppStruct --> EventLoop["EventLoop"]
    end

    subgraph "Rendering Engine"
        UIRenderer["UiRenderer"] --> MarkdownRenderer["IncrementalMarkdownRenderer"]
        UIRenderer --> MermaidEngine["mermaid"]
        UIRenderer --> InfoWidgets["info_widget"]
    end

    subgraph "Subsystems"
        AppStruct --> SessionPicker["SessionPicker"]
        AppStruct --> AccountPicker["AccountPicker"]
        AppStruct --> RemoteConnection["RemoteConnection"]
    end

    TuiCore --- TuiStateTrait["TuiState"]
    UIRenderer -.-> TuiStateTrait

    style AppStruct stroke-dasharray: 5 5
    AppStruct["App (crates/jcode-tui/src/tui/app.rs)"]
    TuiCore["TuiCore (crates/jcode-tui/src/tui/core.rs)"]
    EventLoop["EventLoop (crates/jcode-tui/src/tui/app/tui_lifecycle.rs)"]
    UIRenderer["UiRenderer (crates/jcode-tui/src/tui/ui.rs)"]
    MarkdownRenderer["IncrementalMarkdownRenderer (crates/jcode-tui/src/tui/markdown.rs)"]
    MermaidEngine["mermaid (crates/jcode-tui/src/tui/mermaid.rs)"]
    InfoWidgets["info_widget (crates/jcode-tui/src/tui/info_widget.rs)"]
    SessionPicker["SessionPicker (crates/jcode-tui/src/tui/session_picker.rs)"]
    AccountPicker["AccountPicker (crates/jcode-tui/src/tui/account_picker.rs)"]
    RemoteConnection["RemoteConnection (crates/jcode-tui/src/tui/backend/mod.rs)"]
    TuiStateTrait["TuiState (crates/jcode-tui/src/tui/core.rs)"]
```
Sources: [crates/jcode-tui/src/tui/app.rs:42-55](), [crates/jcode-tui/src/tui/mod.rs:1-80](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:6-81]()

---

### UI Subsystems and Child Pages

#### 3.1 App State and Event Loop
The `App` struct is the primary entry point for managing terminal state, key/paste/mouse input handling, processing status lifecycle, KV cache baselines, and streaming progress [crates/jcode-tui/src/tui/app.rs:42-114](). It handles asynchronous updates from the agent via a global `Bus` and terminal inputs via `crossterm` [crates/jcode-tui/src/tui/app.rs:11-32]().

For details, see [App State and Event Loop](#3.1).

Sources: [crates/jcode-tui/src/tui/app.rs:11-114](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:6-81](), [crates/jcode-tui/src/tui/app/input.rs:117-128]()

#### 3.2 Rendering Pipeline and UI Components
The TUI uses a multi-stage `draw`/`prepare` cycle defined in `crates/jcode-tui/src/tui/ui.rs` [crates/jcode-tui/src/tui/ui.rs:1-160](). It utilizes cached prepared messages, viewports with tail-follow logic [crates/jcode-tui/src/tui/ui_viewport.rs:1-165](), frame metrics, header animations, side panels, and diff panes.

For details, see [Rendering Pipeline and UI Components](#3.2).

Sources: [crates/jcode-tui/src/tui/ui.rs:1-160](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:35-38](), [crates/jcode-tui/src/tui/info_widget.rs:1-46]()

#### 3.3 Markdown, Mermaid and Terminal Images
Incremental and lazy markdown rendering is provided by `jcode-tui-markdown` [crates/jcode-tui/src/tui/markdown.rs:1-50](). Mermaid pipelines handle diagram runtimes, caching, and viewport layout, while terminal image protocols (Kitty, Sixel, iTerm2) display rich inline graphics [crates/jcode-tui/src/tui/mod.rs:37-49]().

For details, see [Markdown, Mermaid and Terminal Images](#3.3).

Sources: [crates/jcode-tui/src/tui/markdown.rs:1-50](), [crates/jcode-tui/src/tui/mod.rs:37-49](), [crates/jcode-tui/src/tui/ui.rs:97-124]()

#### 3.4 Session Picker and Account Picker
Specialized overlays allow users to manage historical sessions and provider accounts. `SessionPicker` offers a dual-pane layout with live previews, while `AccountPicker` manages credentials and multi-account switches [crates/jcode-tui/src/tui/mod.rs:1-65]().

For details, see [Session Picker and Account Picker](#3.4).

Sources: [crates/jcode-tui/src/tui/session_picker.rs:1-50](), [crates/jcode-tui/src/tui/account_picker.rs:1-50](), [crates/jcode-tui/src/tui/mod.rs:1-65]()

#### 3.5 Remote Connection and Multi-Session Workspace
The TUI supports remote connections via `RemoteConnection` with automatic reconnection backoff, server event handling, reload handoffs, workspace navigation, and workspace map widgets [crates/jcode-tui/src/tui/app/remote.rs:20-50]().

For details, see [Remote Connection and Multi-Session Workspace](#3.5).

Sources: [crates/jcode-tui/src/tui/app/remote.rs:20-50](), [crates/jcode-tui/src/tui/mod.rs:74-80](), [crates/jcode-tui/src/tui/app/remote/reconnect.rs:1-50]()

#### 3.6 Slash Commands and Inline Interactive
Built-in slash command handlers (`/improve`, `/refactor`, `/review`, `/overnight`, `/transfer`, `/compact`, `/model`, `/diff`, `/poke`, `/keys`) and inline interactive pickers provide rich prompt-time support and command suggestion rankings [crates/jcode-tui/src/tui/app.rs:55-115]().

For details, see [Slash Commands and Inline Interactive](#3.6).

Sources: [crates/jcode-tui/src/tui/app/commands.rs:1-50](), [crates/jcode-tui/src/tui/ui.rs:60-65](), [crates/jcode-tui/src/tui/app/input.rs:85-180]()

#### 3.7 Onboarding Flow
First-run initialization is managed by an onboarding state machine handling credential imports, telemetry consents, and watchdog timeouts [crates/jcode-tui/src/tui/app.rs:94-98]().

For details, see [Onboarding Flow](#3.7).

Sources: [crates/jcode-tui/src/tui/app.rs:94-98](), [crates/jcode-tui/src/tui/ui.rs:76-77]()

#### 3.8 Theming and Color System
The color system (`jcode-tui-style`) handles palette harmony, theme modes, terminal color support detection, and light theme verification [crates/jcode-tui/src/tui/color_support.rs:1]().

For details, see [Theming and Color System](#3.8).

Sources: [crates/jcode-tui/src/tui/color_support.rs:1](), [crates/jcode-tui/src/tui/theme_detect.rs:1-50]()

---

### UI Entity Mapping

Diagram: UI Region to Code Entity Bridge
```mermaid
graph TD
    subgraph "UI Region"
        MainViewport["Main Viewport"]
        SidePanel["Side Panel"]
        StatusBar["Status Bar"]
        FloatingPanels["Floating Panels"]
        InputArea["Input Area"]
    end

    subgraph "Code Entity"
        DisplayMessages["TuiState::display_messages"]
        SidePaneImages["App::append_live_inline_images"]
        RemoteModelHint["App::effective_remote_provider_model"]
        InfoWidgetData["info_widget::AmbientWidgetData"]
        InputState["App::input"]
    end

    MainViewport --> DisplayMessages
    SidePanel --> SidePaneImages
    StatusBar --> RemoteModelHint
    FloatingPanels --> InfoWidgetData
    InputArea --> InputState

    DisplayMessages["TuiState::display_messages (crates/jcode-tui/src/tui/core.rs)"]
    SidePaneImages["App::append_live_inline_images (crates/jcode-tui/src/tui/app/state_ui.rs)"]
    RemoteModelHint["App::effective_remote_provider_model (crates/jcode-tui/src/tui/app/tui_state.rs)"]
    InfoWidgetData["info_widget::AmbientWidgetData (crates/jcode-tui/src/tui/info_widget.rs)"]
    InputState["App::input (crates/jcode-tui/src/tui/app/tui_lifecycle.rs)"]
```
Sources: [crates/jcode-tui/src/tui/core.rs:1-50](), [crates/jcode-tui/src/tui/app/tui_state.rs:163-171](), [crates/jcode-tui/src/tui/app/state_ui.rs:1-50]()

| UI Region | Code Entity / File | Responsibility |
| :--- | :--- | :--- |
| **Main Viewport** | `TuiState::display_messages` [crates/jcode-tui/src/tui/core.rs:1-50]() | Renders the scrollable message history. |
| **Side Panel** | `App::append_live_inline_images` [crates/jcode-tui/src/tui/app/state_ui.rs:1-50]() | Manages images and content in the persistent side pane. |
| **Status Bar** | `App::effective_remote_provider_model` [crates/jcode-tui/src/tui/app/tui_state.rs:163-171]() | Shows model info, token usage, and connection state. |
| **Floating Panels** | `info_widget::AmbientWidgetData` [crates/jcode-tui/src/tui/info_widget.rs:1-46]() | Renders contextual info widgets for background tasks. |
| **Input Area** | `App::input` [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:1-50]() | Handles the text editor and command suggestions. |

Sources: [crates/jcode-tui/src/tui/core.rs:1-50](), [crates/jcode-tui/src/tui/app/tui_state.rs:163-171](), [crates/jcode-tui/src/tui/app/state_ui.rs:1-50]()

---

# Page: App State and Event Loop

# App State and Event Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent/cache_monitor_tests.rs](crates/jcode-app-core/src/agent/cache_monitor_tests.rs)
- [crates/jcode-app-core/src/tool/applet.rs](crates/jcode-app-core/src/tool/applet.rs)
- [crates/jcode-app-core/src/tool/applet_tests.rs](crates/jcode-app-core/src/tool/applet_tests.rs)
- [crates/jcode-app-core/src/tool/user_response.rs](crates/jcode-app-core/src/tool/user_response.rs)
- [crates/jcode-base/src/applets.rs](crates/jcode-base/src/applets.rs)
- [crates/jcode-base/src/kv_cache_monitor.rs](crates/jcode-base/src/kv_cache_monitor.rs)
- [crates/jcode-base/src/transcript_sample.rs](crates/jcode-base/src/transcript_sample.rs)
- [crates/jcode-provider-core/src/model_names.rs](crates/jcode-provider-core/src/model_names.rs)
- [crates/jcode-tui/src/tui/app.rs](crates/jcode-tui/src/tui/app.rs)
- [crates/jcode-tui/src/tui/app/cache_diagnostics.rs](crates/jcode-tui/src/tui/app/cache_diagnostics.rs)
- [crates/jcode-tui/src/tui/app/commands_review.rs](crates/jcode-tui/src/tui/app/commands_review.rs)
- [crates/jcode-tui/src/tui/app/conversation_state.rs](crates/jcode-tui/src/tui/app/conversation_state.rs)
- [crates/jcode-tui/src/tui/app/helpers.rs](crates/jcode-tui/src/tui/app/helpers.rs)
- [crates/jcode-tui/src/tui/app/helpers/model_names.rs](crates/jcode-tui/src/tui/app/helpers/model_names.rs)
- [crates/jcode-tui/src/tui/app/helpers_tests.rs](crates/jcode-tui/src/tui/app/helpers_tests.rs)
- [crates/jcode-tui/src/tui/app/input.rs](crates/jcode-tui/src/tui/app/input.rs)
- [crates/jcode-tui/src/tui/app/local.rs](crates/jcode-tui/src/tui/app/local.rs)
- [crates/jcode-tui/src/tui/app/remote.rs](crates/jcode-tui/src/tui/app/remote.rs)
- [crates/jcode-tui/src/tui/app/remote/kv_cache_miss_tests.rs](crates/jcode-tui/src/tui/app/remote/kv_cache_miss_tests.rs)
- [crates/jcode-tui/src/tui/app/remote/server_events.rs](crates/jcode-tui/src/tui/app/remote/server_events.rs)
- [crates/jcode-tui/src/tui/app/state_ui.rs](crates/jcode-tui/src/tui/app/state_ui.rs)
- [crates/jcode-tui/src/tui/app/tests.rs](crates/jcode-tui/src/tui/app/tests.rs)
- [crates/jcode-tui/src/tui/app/tests/cache_diagnostics.rs](crates/jcode-tui/src/tui/app/tests/cache_diagnostics.rs)
- [crates/jcode-tui/src/tui/app/tests/cache_prompt_accounting.rs](crates/jcode-tui/src/tui/app/tests/cache_prompt_accounting.rs)
- [crates/jcode-tui/src/tui/app/tests/cache_retention_routes.rs](crates/jcode-tui/src/tui/app/tests/cache_retention_routes.rs)
- [crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs](crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle.rs](crates/jcode-tui/src/tui/app/tui_lifecycle.rs)
- [crates/jcode-tui/src/tui/app/tui_state.rs](crates/jcode-tui/src/tui/app/tui_state.rs)
- [crates/jcode-tui/src/tui/mod.rs](crates/jcode-tui/src/tui/mod.rs)
- [crates/jcode-tui/src/tui/session_facts.rs](crates/jcode-tui/src/tui/session_facts.rs)
- [crates/jcode-tui/src/tui/ui_inline.rs](crates/jcode-tui/src/tui/ui_inline.rs)
- [crates/jcode-tui/src/tui/ui_inline_interactive.rs](crates/jcode-tui/src/tui/ui_inline_interactive.rs)
- [crates/jcode-tui/src/tui/ui_tests/inline_picker.rs](crates/jcode-tui/src/tui/ui_tests/inline_picker.rs)

</details>



This page documents the internal architecture of the `App` struct [crates/jcode-tui/src/tui/app.rs:268-333](), the `TuiState` trait implementation, processing status lifecycles, input event handling (keyboard, bracketed paste, and mouse), KV cache request signatures and token accounting, streaming progress buffering, prompt queue/interleave mechanics, and observe mode state management within the `jcode` Terminal User Interface (TUI).

---

## App Struct and TuiState Trait

The `App` struct encapsulates the entire operational state of a `jcode` TUI session. It implements presentation traits, notably the `TuiState` trait [crates/jcode-tui/src/tui/ui.rs:23-23](), which provides unified layout accessors for rendering widgets without exposing raw internal state.

### Key Internal Components
- **Session & Provider Management**: Tracks active session handles, model metadata, and backend provider bindings (`app.session`, `app.remote_provider_model`) [crates/jcode-tui/src/tui/app/tui_state.rs:90-97]().
- **Transcript Buffers**: Manages `display_messages` (a TUI-optimized list of `DisplayMessage` items) [crates/jcode-tui/src/tui/app.rs:30-30]() and `stream_buffer` for paced token reveals [crates/jcode-tui/src/tui/app.rs:6-6]().
- **Input & Undo State**: Handles current input text (`app.input`), cursor placement (`app.cursor_pos`), pending images, and rewind history snapshots via `LocalRewindUndoSnapshot` [crates/jcode-tui/src/tui/app.rs:174-179]().
- **KV Cache Baselines**: Stores `KvCacheRequestSignature` and `KvCacheBaseline` data for prefix matching [crates/jcode-tui/src/tui/app.rs:189-212]().

### Natural Language Space to Code Entity Space

**TUI Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InputArea["User Input & Prompts"]
        ChatTranscript["Chat Transcript & Output"]
        StatusBar["Status & Activity Indicators"]
        Overlays["Interactive Pickers & Dialogs"]
    end

    subgraph "CodeEntitySpace_AppStruct"
        InputLine["App.input:String"]
        CursorPos["App.cursor_pos:usize"]
        UndoSnap["App.local_rewind_undo_snapshot:Option<LocalRewindUndoSnapshot>"]
        
        DisplayMsgs["App.display_messages:Vec<DisplayMessage>"]
        StreamBuf["App.stream_buffer:StreamBuffer"]
        
        ProcStatus["App.status:ProcessingStatus"]
        StatusNotice["App.status_notice:Option<String>"]
        
        PendingAuth["App.pending_login:Option<PendingLogin>"]
        PickerState["App.inline_interactive_state:Option<InlineInteractiveState>"]
    end

    InputArea --> InputLine
    InputArea --> CursorPos
    InputArea --> UndoSnap
    ChatTranscript --> DisplayMsgs
    ChatTranscript --> StreamBuf
    StatusBar --> ProcStatus
    StatusBar --> StatusNotice
    Overlays --> PendingAuth
    Overlays --> PickerState
```
Sources: [crates/jcode-tui/src/tui/app.rs:268-333](), [crates/jcode-tui/src/tui/app/input.rs:184-188](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:6-54]()

---

## Processing Status Lifecycle

The `ProcessingStatus` enum dictates the operational phase of an agent turn, driving UI animations such as the "Chroma Wave" header indicator and spinner states.

| State | Description | Transition Trigger |
| :--- | :--- | :--- |
| **Idle** | Awaiting user input or idle ticks. | Default baseline state. |
| **Sending** | Transmitting user prompt/images to backend. | User presses `Enter` or dispatches `/poke`. |
| **Connecting** | Initializing client-server or API transport. | Network handshake initiation. |
| **Thinking** | Awaiting the first response token from the model. | `ProcessingStatus::Thinking` [crates/jcode-tui/src/tui/app/tui_state.rs:117-119](). |
| **Streaming** | Actively receiving and buffering response tokens. | `StreamBuffer` receives content deltas [crates/jcode-tui/src/tui/app/remote.rs:149-153](). |
| **RunningTool** | Executing a tool call locally or remotely. | `ToolStatus::Running` published via the event `Bus` [crates/jcode-tui/src/bus.rs:7-7](). |

### Status Flow Implementation
State transitions are coordinated locally in `process_turn_with_input` [crates/jcode-tui/src/tui/app/local.rs:21-26]() and remotely via `ServerEvent` handlers in `handle_server_event` [crates/jcode-tui/src/tui/app/remote/server_events.rs]().

Sources: [crates/jcode-tui/src/tui/app/remote/server_events.rs:63-63](), [crates/jcode-tui/src/tui/app/local.rs:21-26](), [crates/jcode-tui/src/bus.rs:7-7]()

---

## Input Handling (Key, Paste, and Mouse)

User interactions enter the event loop via `crossterm` event polling [crates/jcode-tui/src/tui/app/local.rs:142-159]().

### Keyboard and Editing
- **Text Insertion & Deletion**: Printable characters update `app.input` at `app.cursor_pos`. Helpers like `floor_char_boundary` ensure multi-byte UTF-8 boundaries never panic [crates/jcode-tui/src/tui/app/input.rs:32-38]().
- **Shell Shortcuts**: Prefixed `!` inputs extract shell commands via `extract_input_shell_command` and execute them asynchronously on background threads, publishing `InputShellCompleted` events [crates/jcode-tui/src/tui/app/input.rs:87-181]().
- **Keybinding Hot-Reload**: Config keybindings are dynamically checked against `config_reload_generation()` on every idle tick and before keystroke dispatch [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:98-123]().

### Bracketed Paste and Mouse Input
- **Clipboard Paste**: Multi-line payloads and binary assets (images) are captured through bracketed paste events (`ClipboardPasteContent`), parsed into base64 image tuples or text blocks, and staged in `pending_images` or `app.input`.
- **Mouse Navigation**: Scroll wheel events drive transcript viewport scrolling, copy selection point anchoring, and auto-scroll adjustments in side panels [crates/jcode-tui/src/tui/app/remote.rs:134-136](). Every user interaction updates `last_user_interaction` and asserts client focus (`set_client_focused(true)`) to prevent idle throttling [crates/jcode-tui/src/tui/app/state_ui.rs:132-150]().

Sources: [crates/jcode-tui/src/tui/app/input.rs:32-181](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:98-123](), [crates/jcode-tui/src/tui/app/state_ui.rs:132-150](), [crates/jcode-tui/src/tui/app/local.rs:142-159]()

---

## KV Cache Signatures and Token Accounting

To optimize prompt caching across turns, `App` computes structural request hashes via `KvCacheRequestSignature` [crates/jcode-tui/src/tui/app.rs:189-202]().

### Signature Components
- **Hashes**: Combines `system_static_hash`, `tools_hash`, `messages_hash`, and individual `message_hashes` [crates/jcode-tui/src/tui/app.rs:190-193]().
- **Character Counts**: Tracks `system_static_chars`, `tools_json_chars`, and `messages_json_chars` [crates/jcode-tui/src/tui/app.rs:196-198]().
- **Ephemeral Breakpoints**: Computes `ephemeral_hash` and `ephemeral_chars` to track active cache checkpoints [crates/jcode-tui/src/tui/app.rs:199-201]().

### Prefix Matching
The validation logic in `kv_cache_signatures_prefix_match` ensures that appending messages to a conversation preserves the shared prefix, allowing downstream LLM providers to reuse cached prompt tokens without triggering `_prefix_changed` cache misses [crates/jcode-tui/src/tui/app/tests.rs:65-82](). Volatile metadata (such as timestamps and history-only `ReasoningTrace` blocks) is explicitly excluded from transmitted content hashes [crates/jcode-tui/src/tui/app/tests.rs:104-122]().

Sources: [crates/jcode-tui/src/tui/app.rs:189-212](), [crates/jcode-tui/src/tui/app/tests.rs:65-155]()

---

## Streaming Progress and Smooth Buffer

When receiving tokens from LLM backends or remote servers, output is routed through `StreamBuffer` to guarantee smooth, paced rendering [crates/jcode-tui/src/tui/app.rs:6-6]().

### Streaming Data Flow
```mermaid
graph TD
    subgraph "Backend / Server"
        StreamChunks["StreamEvent / Delta Chunks"]
    end

    subgraph "Client App Layer"
        StreamBuf["App.stream_buffer:StreamBuffer"]
        FlushOp["StreamBuffer.flush_smooth_frame()"]
        ApplyOps["App.apply_stream_ops()"]
        RenderPipeline["Ratatui Frame Render Pipeline"]
    end

    StreamChunks --> StreamBuf
    StreamBuf --> FlushOp
    FlushOp --> ApplyOps
    ApplyOps --> RenderPipeline
```
Sources: [crates/jcode-tui/src/tui/app/remote.rs:146-155](), [crates/jcode-tui/src/tui/app/local.rs:97-100]()

- **Paced Reveal**: On each idle tick, `stream_buffer.flush_smooth_frame()` extracts incremental character ops, avoiding bursty screen tearing and maintaining steady frame rates [crates/jcode-tui/src/tui/app/remote.rs:146-151]().
- **Reasoning Trace GC**: Off-screen reasoning blocks (`TurnReasoningTrace`) are garbage-collected once the transcript viewport scrolls past their anchor point, achieving zero visible motion [crates/jcode-tui/src/tui/app/remote.rs:138-139]().

Sources: [crates/jcode-tui/src/tui/app/remote.rs:138-155](), [crates/jcode-tui/src/tui/app/local.rs:97-100]()

---

## Queue, Interleave, and Failover Management

When users submit prompts while an agent turn is active, `jcode` manages execution order via queue and interleave modes.

### Queue Mode
Submissions made during active turns are appended to `app.queued_messages` [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:68](). Once the current turn completes, `process_queued_messages` dispatches the next queued prompt automatically [crates/jcode-tui/src/tui/app/local.rs:59]().

### Interleave Mode
Messages sent via interleave actions (`send_interleave_now`) inject instructions mid-turn using soft interrupt mechanisms, allowing users to redirect agent execution without waiting for the full turn to finish [crates/jcode-tui/src/tui/app/remote/key_handling.rs:60-61]().

### Failover and Rate-Limit Recovery
- **Rate Limits**: When a rate limit error is encountered, `app.rate_limit_reset` schedules an automatic retry timer, displaying countdown notifications and requeuing pending prompts upon reset [crates/jcode-tui/src/tui/app/local.rs:124-137]().
- **Payload & Context Limits**: Payload-too-large and context-limit errors trigger automatic compaction (`try_auto_compact_and_retry`) or payload adjustments before surfacing fatal errors to the user [crates/jcode-tui/src/tui/app/local.rs:37-51]().

Sources: [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:44-86](), [crates/jcode-tui/src/tui/app/local.rs:21-61](), [crates/jcode-tui/src/tui/app/remote/key_handling.rs:60-61]()

---

## Observe Mode and Auxiliary UI States

`App` maintains several secondary UI overlays and side-panel modes that persist across session reloads.

- **Observe Mode**: Toggled via `/observe`, rendering live markdown monitoring views (`observe_page_markdown`) in a side panel [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:34-36]().
- **Split & Todos Views**: Split-screen prompt editing and task/todo management states (`todos_view_enabled`, `split_view_enabled`) are restored cleanly from session metadata during startup handoffs [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:37-43]().
- **Focus Recording**: Client focus changes and last-focused session metadata are remembered for dictation routing and background notifications via `note_client_focus` [crates/jcode-tui/src/tui/app/state_ui.rs:108-130]().

Sources: [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:34-43](), [crates/jcode-tui/src/tui/app/state_ui.rs:108-130]()

---

# Page: Rendering Pipeline and UI Components

# Rendering Pipeline and UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server/client_state.rs](crates/jcode-app-core/src/server/client_state.rs)
- [crates/jcode-app-core/src/server/client_state_tests.rs](crates/jcode-app-core/src/server/client_state_tests.rs)
- [crates/jcode-base/tests/header_cost_probe.rs](crates/jcode-base/tests/header_cost_probe.rs)
- [crates/jcode-protocol/src/wire/events.rs](crates/jcode-protocol/src/wire/events.rs)
- [crates/jcode-tui-core/src/copy_selection.rs](crates/jcode-tui-core/src/copy_selection.rs)
- [crates/jcode-tui/src/tui/app/copy_selection.rs](crates/jcode-tui/src/tui/app/copy_selection.rs)
- [crates/jcode-tui/src/tui/app/debug.rs](crates/jcode-tui/src/tui/app/debug.rs)
- [crates/jcode-tui/src/tui/app/debug_bench.rs](crates/jcode-tui/src/tui/app/debug_bench.rs)
- [crates/jcode-tui/src/tui/app/debug_cmds.rs](crates/jcode-tui/src/tui/app/debug_cmds.rs)
- [crates/jcode-tui/src/tui/app/idle_animation_repaint.rs](crates/jcode-tui/src/tui/app/idle_animation_repaint.rs)
- [crates/jcode-tui/src/tui/app/navigation.rs](crates/jcode-tui/src/tui/app/navigation.rs)
- [crates/jcode-tui/src/tui/app/run_shell.rs](crates/jcode-tui/src/tui/app/run_shell.rs)
- [crates/jcode-tui/src/tui/app/tests/hotkey_feedback_e2e.rs](crates/jcode-tui/src/tui/app/tests/hotkey_feedback_e2e.rs)
- [crates/jcode-tui/src/tui/app/tests/input_copy_selection.rs](crates/jcode-tui/src/tui/app/tests/input_copy_selection.rs)
- [crates/jcode-tui/src/tui/app/tests/scroll_copy_01/part_01.rs](crates/jcode-tui/src/tui/app/tests/scroll_copy_01/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/scroll_copy_02/part_01.rs](crates/jcode-tui/src/tui/app/tests/scroll_copy_02/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/scroll_copy_03.rs](crates/jcode-tui/src/tui/app/tests/scroll_copy_03.rs)
- [crates/jcode-tui/src/tui/app/tests/ssh_remote.rs](crates/jcode-tui/src/tui/app/tests/ssh_remote.rs)
- [crates/jcode-tui/src/tui/info_widget.rs](crates/jcode-tui/src/tui/info_widget.rs)
- [crates/jcode-tui/src/tui/info_widget_frame.rs](crates/jcode-tui/src/tui/info_widget_frame.rs)
- [crates/jcode-tui/src/tui/info_widget_layout.rs](crates/jcode-tui/src/tui/info_widget_layout.rs)
- [crates/jcode-tui/src/tui/info_widget_layout_tests.rs](crates/jcode-tui/src/tui/info_widget_layout_tests.rs)
- [crates/jcode-tui/src/tui/info_widget_memory_render.rs](crates/jcode-tui/src/tui/info_widget_memory_render.rs)
- [crates/jcode-tui/src/tui/info_widget_memory_utils.rs](crates/jcode-tui/src/tui/info_widget_memory_utils.rs)
- [crates/jcode-tui/src/tui/info_widget_model.rs](crates/jcode-tui/src/tui/info_widget_model.rs)
- [crates/jcode-tui/src/tui/info_widget_overview.rs](crates/jcode-tui/src/tui/info_widget_overview.rs)
- [crates/jcode-tui/src/tui/info_widget_settle.rs](crates/jcode-tui/src/tui/info_widget_settle.rs)
- [crates/jcode-tui/src/tui/info_widget_settle_tests.rs](crates/jcode-tui/src/tui/info_widget_settle_tests.rs)
- [crates/jcode-tui/src/tui/info_widget_stability.rs](crates/jcode-tui/src/tui/info_widget_stability.rs)
- [crates/jcode-tui/src/tui/info_widget_stability_tests.rs](crates/jcode-tui/src/tui/info_widget_stability_tests.rs)
- [crates/jcode-tui/src/tui/info_widget_tests.rs](crates/jcode-tui/src/tui/info_widget_tests.rs)
- [crates/jcode-tui/src/tui/info_widget_todos.rs](crates/jcode-tui/src/tui/info_widget_todos.rs)
- [crates/jcode-tui/src/tui/info_widget_usage.rs](crates/jcode-tui/src/tui/info_widget_usage.rs)
- [crates/jcode-tui/src/tui/redraw_schedule.rs](crates/jcode-tui/src/tui/redraw_schedule.rs)
- [crates/jcode-tui/src/tui/ui.rs](crates/jcode-tui/src/tui/ui.rs)
- [crates/jcode-tui/src/tui/ui/selection_highlight.rs](crates/jcode-tui/src/tui/ui/selection_highlight.rs)
- [crates/jcode-tui/src/tui/ui_file_diff.rs](crates/jcode-tui/src/tui/ui_file_diff.rs)
- [crates/jcode-tui/src/tui/ui_frame_metrics.rs](crates/jcode-tui/src/tui/ui_frame_metrics.rs)
- [crates/jcode-tui/src/tui/ui_header.rs](crates/jcode-tui/src/tui/ui_header.rs)
- [crates/jcode-tui/src/tui/ui_input.rs](crates/jcode-tui/src/tui/ui_input.rs)
- [crates/jcode-tui/src/tui/ui_pinned.rs](crates/jcode-tui/src/tui/ui_pinned.rs)
- [crates/jcode-tui/src/tui/ui_pinned_selection.rs](crates/jcode-tui/src/tui/ui_pinned_selection.rs)
- [crates/jcode-tui/src/tui/ui_pinned_tests.rs](crates/jcode-tui/src/tui/ui_pinned_tests.rs)
- [crates/jcode-tui/src/tui/ui_prepare.rs](crates/jcode-tui/src/tui/ui_prepare.rs)
- [crates/jcode-tui/src/tui/ui_prepare/tests.rs](crates/jcode-tui/src/tui/ui_prepare/tests.rs)
- [crates/jcode-tui/src/tui/ui_tests/basic.rs](crates/jcode-tui/src/tui/ui_tests/basic.rs)
- [crates/jcode-tui/src/tui/ui_tests/basic/frame_flicker.rs](crates/jcode-tui/src/tui/ui_tests/basic/frame_flicker.rs)
- [crates/jcode-tui/src/tui/ui_tests/basic/idle_animation_partial.rs](crates/jcode-tui/src/tui/ui_tests/basic/idle_animation_partial.rs)
- [crates/jcode-tui/src/tui/ui_tests/basic/input_layout.rs](crates/jcode-tui/src/tui/ui_tests/basic/input_layout.rs)
- [crates/jcode-tui/src/tui/ui_tests/basic/redraw_cadence.rs](crates/jcode-tui/src/tui/ui_tests/basic/redraw_cadence.rs)
- [crates/jcode-tui/src/tui/ui_tests/mod.rs](crates/jcode-tui/src/tui/ui_tests/mod.rs)
- [crates/jcode-tui/src/tui/ui_tests/swarm_buffer.rs](crates/jcode-tui/src/tui/ui_tests/swarm_buffer.rs)
- [crates/jcode-tui/src/tui/ui_transitions.rs](crates/jcode-tui/src/tui/ui_transitions.rs)
- [crates/jcode-tui/src/tui/ui_viewport.rs](crates/jcode-tui/src/tui/ui_viewport.rs)
- [scripts/check_donut_animates_live.py](scripts/check_donut_animates_live.py)
- [scripts/compare_discovery_rate.sh](scripts/compare_discovery_rate.sh)
- [scripts/measure_animation_cpu_cost.py](scripts/measure_animation_cpu_cost.py)
- [scripts/profile_real_spawn.py](scripts/profile_real_spawn.py)
- [scripts/repro_real_spawn_lag.py](scripts/repro_real_spawn_lag.py)
- [scripts/sweep_animation_fps.py](scripts/sweep_animation_fps.py)
- [scripts/verify_donut_still_animates.py](scripts/verify_donut_still_animates.py)

</details>



This page details the implementation of the terminal user interface (TUI) rendering pipeline and UI components in `jcode`, as defined in `crates/jcode-tui` [crates/jcode-tui/src/tui/ui.rs:1-181](). It covers the draw/prepare lifecycle, message body caches, tail-follow viewport management, frame metrics, header animations, overlays, info widgets, side panels, diff panes, redraw scheduling, and selection/copy workflows.

---

## 1. Multi-Stage Render Pipeline & Redraw Scheduling

The TUI rendering engine splits the work into isolated stages to fit comfortably inside a 16ms frame budget. Redraws are governed by the scheduling policy in `crates/jcode-tui/src/tui/redraw_schedule.rs` [crates/jcode-tui/src/tui/redraw_schedule.rs:1-15]().

### State Snapshot and Versioning
The central `App` struct maintains a monotonic `display_messages_version` counter. Any mutation to the conversation history bumps this version, invalidating higher-level caches [crates/jcode-tui/src/tui/ui_tests/mod.rs:111-185](). The renderer accesses this state via the `TuiState` trait [crates/jcode-tui/src/tui/ui_tests/mod.rs:158-200]().

### Redraw Scheduling and Idle Management
The scheduling module dictates frame frequency using adaptive cadences:
- **`REDRAW_IDLE` (250ms)**: Standard idle cadence.
- **`REDRAW_DEEP_IDLE` (5000ms)**: Slow cadence when the session is dormant.
- **`REDRAW_PASSIVE_LIVENESS` (1000ms)**: Cadence for active background tasks.
- **`REDRAW_COPY_AUTOSCROLL` (30ms)**: High-frequency tick for drag-held edge autoscrolling.

The function `deep_idle_dormant` checks if both stream activity and user interactions have been quiescent past `REDRAW_DEEP_IDLE_AFTER` (30 seconds) to disable decorative animations like the idle donut and conserve CPU cycles [crates/jcode-tui/src/tui/redraw_schedule.rs:24-52]().

```mermaid
graph TD
    subgraph "redraw_schedule.rs"
        A["TuiState"] --> B["deep_idle_dormant"]
        B -->|True| C["REDRAW_DEEP_IDLE (5000ms)"]
        B -->|False| D["idle_donut_paces_redraws"]
        D -->|Active Animation| E["Animation FPS (~30-60Hz)"]
        D -->|Static| F["REDRAW_IDLE (250ms)"]
    end
```
Sources: [crates/jcode-tui/src/tui/redraw_schedule.rs:16-52]()

---

## 2. Prepared Messages, Body Caches, and Tail-Follow

### Content Preparation and Auxiliary Caches (`ui_prepare.rs`)
Before invoking `ratatui` widgets, text wrapping and logical-to-display line mapping occur in `ui_prepare.rs` [crates/jcode-tui/src/tui/ui_prepare.rs:1-54]().
- **`AssistantAuxCache`**: Memoizes auxiliary data for assistant messages (e.g., `logical_plain_lines` used for wrapped-to-raw line mapping) to prevent redundant markdown parsing on incremental edits [crates/jcode-tui/src/tui/ui_prepare.rs:33-54]().
- **`map_display_lines_to_logical_lines`**: Correlates wrapped display rows back to their source logical lines for precise text selection [crates/jcode-tui/src/tui/ui_prepare.rs:135-172]().
- **`compute_image_regions`**: Uses a single reverse pass over wrapped lines to precompute blank-run lengths for Mermaid and raster image placeholders in O(L) time [crates/jcode-tui/src/tui/ui_prepare.rs:142-178]().

### Tail-Follow Viewport Management (`ui_viewport.rs`)
When following the live transcript tail, large block insertions (like tool results or chunk commits) can cause a jarring vertical jump (the "big pop"). The function `resolve_tail_follow_scroll` detects large jumps exceeding `TAIL_CATCHUP_MIN_JUMP` (4 rows) and smoothly animates the viewport downward by bounded steps (`TAIL_CATCHUP_MAX_STEP` = 3 rows per frame) [crates/jcode-tui/src/tui/ui_viewport.rs:75-114]().

```mermaid
graph TD
    subgraph "ui_viewport.rs"
        A["max_scroll"] --> B{"jump <= TAIL_CATCHUP_MIN_JUMP?"}
        B -->|Yes| C["Snap to max_scroll"]
        B -->|No| D["resolve_tail_follow_scroll"]
        D --> E["Advance by TAIL_CATCHUP_MAX_STEP"]
        E --> F["set_tail_catchup_active(true)"]
    end
```
Sources: [crates/jcode-tui/src/tui/ui_viewport.rs:75-114](), [crates/jcode-tui/src/tui/ui_prepare.rs:33-178]()

---

## 3. Frame Metrics and Redraw Optimization

The TUI implements frame metrics and incremental updates to maintain low latency under high load.

### Partial Repaints and Status Fast Paths
- **`status_spinner_only_symbol`**: When only the animation spinner or elapsed time updates during active processing, `run_shell.rs` bypasses a full widget tree rebuild by patching a single cell in the status line [crates/jcode-tui/src/tui/app/run_shell.rs:92-126]().
- **`ui_frame_metrics.rs`**: Tracks render durations, layout timings, and cache hit ratios across frames to diagnose performance regressions.

```mermaid
graph TD
    subgraph "run_shell.rs"
        A["TimerTick"] --> B{"is_processing && !streaming"}
        B -->|True| C["status_spinner_only_symbol"]
        B -->|False| D["Full Frame Redraw"]
        C --> E["Patch Single Status Cell"]
    end
```
Sources: [crates/jcode-tui/src/tui/app/run_shell.rs:92-126](), [crates/jcode-tui/src/tui/ui_frame_metrics.rs:1-40]()

---

## 4. Header Animation and Formatting (`ui_header.rs`)

The header renders session metadata, connection status icons, and model titles. 
- **Model Prettification**: `prettify_model_id` converts raw model slugs (such as `claude-fable-5` or `gpt-4o`) into formatted display titles, handling acronyms and parameter size capitalization [crates/jcode-tui/src/tui/ui_header.rs:183-192]().
- **Line Fitting**: `fit_header_lines` ensures that single-line UI chrome never wraps into continuation rows by enforcing strict column budgets [crates/jcode-tui/src/tui/ui_header.rs:15-36]().

```mermaid
graph TD
    subgraph "ui_header.rs"
        A["RawModelId"] --> B["prettify_model_id"]
        B --> C["Format GPT/Claude/Slashed Names"]
        C --> D["fit_header_lines"]
        D --> E["Single-Line Clamped Header"]
    end
```
Sources: [crates/jcode-tui/src/tui/ui_header.rs:15-36](), [crates/jcode-tui/src/tui/ui_header.rs:183-192]()

---

## 5. Overlays and Input Component (`ui_input.rs`)

The composer supports dynamic modes (`Chat`, `SlashCommand`, `ShellLocal`, `ShellRemote`) determined by `composer_mode()` [crates/jcode-tui/src/tui/ui_input.rs:23-48]().
- **Command Suggestions Overlay**: `command_suggestions_overlay_rect()` places the command palette directly below the input or flips it above when screen space is constrained at the bottom of the viewport [crates/jcode-tui/src/tui/ui_input.rs:81-118]().
- **Prompt History Search**: `draw_prompt_history_search_overlay()` renders a `Ctrl+R` reverse search popup with highlighted matches and keyboard navigation instructions [crates/jcode-tui/src/tui/ui_input.rs:132-200]().

```mermaid
graph LR
    subgraph "ui_input.rs"
        A["composer_mode"] --> B["ComposerMode::SlashCommand"]
        B --> C["command_suggestions_overlay_rect"]
        C --> D["Command Palette Overlay"]
    end
    subgraph "ui_viewport.rs"
        E["handterm_native_latex_cell_symbol"] --> F["Handterm APC"]
    end
```
Sources: [crates/jcode-tui/src/tui/ui_input.rs:23-118](), [crates/jcode-tui/src/tui/ui_viewport.rs:18-33]()

---

## 6. Info Widgets and Side Panels

- **Info Widgets**: Floating side widgets (e.g., Git status, Todo list, KV Cache utilization) occupy dead margins created by centered layouts. They implement a priority-based placement system managed by `WidgetKind::priority()` and `WidgetKind::preferred_side()` [crates/jcode-tui/src/tui/info_widget.rs:92-172]().
- **Side Panel and Diff Pane**: The side panel renders file diffs, changelogs, or Mermaid diagram previews. Diffs support inline and side-by-side display modes with change-count summaries handled via `ui_diff.rs` and `file_diff_ui.rs` [crates/jcode-tui/src/tui/ui.rs:19-22]().

```mermaid
graph TD
    subgraph "info_widget.rs"
        A["WidgetKind::priority"] --> B["Sort Active Widgets"]
        B --> C["preferred_side"]
        C --> D["Layout Margins Calculation"]
    end
```
Sources: [crates/jcode-tui/src/tui/info_widget.rs:92-172](), [crates/jcode-tui/src/tui/ui.rs:19-22]()

---

## 7. Copy Selection and Drag/Drop (`ui_copy_pane_drag.rs`)

Text selection and copy operations are handled in `copy_pane_drag.rs` (sub-module of `ui.rs`) [crates/jcode-tui/src/tui/ui.rs:13-15]().
- **Mouse Drag Selection**: Supports click-and-drag line selection across transcript boundaries, highlighting selected spans using `highlight_line_selection` [crates/jcode-tui/src/tui/ui/selection_highlight.rs]() and copying plain text fragments to the system clipboard.
- **Copy Badges**: Inline copy badges (`[Copy]`, `[Alt]`, `[⇧]`) appear on code blocks and tool output regions to allow quick one-click extraction.

Sources: [crates/jcode-tui/src/tui/ui.rs:13-15](), [crates/jcode-tui/src/tui/ui/selection_highlight.rs]()

---

# Page: Markdown, Mermaid and Terminal Images

# Markdown, Mermaid and Terminal Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-render-core/Cargo.toml](crates/jcode-render-core/Cargo.toml)
- [crates/jcode-render-core/src/lib.rs](crates/jcode-render-core/src/lib.rs)
- [crates/jcode-render-core/src/markdown.rs](crates/jcode-render-core/src/markdown.rs)
- [crates/jcode-render-core/src/math.rs](crates/jcode-render-core/src/math.rs)
- [crates/jcode-render-core/src/model.rs](crates/jcode-render-core/src/model.rs)
- [crates/jcode-render-core/src/preprocess.rs](crates/jcode-render-core/src/preprocess.rs)
- [crates/jcode-render-core/src/reasoning.rs](crates/jcode-render-core/src/reasoning.rs)
- [crates/jcode-render-core/src/tests.rs](crates/jcode-render-core/src/tests.rs)
- [crates/jcode-render-core/src/wrap.rs](crates/jcode-render-core/src/wrap.rs)
- [crates/jcode-render-core/tests/latex_robustness.rs](crates/jcode-render-core/tests/latex_robustness.rs)
- [crates/jcode-render-core/tests/latex_streaming_regressions.rs](crates/jcode-render-core/tests/latex_streaming_regressions.rs)
- [crates/jcode-tui-markdown/Cargo.toml](crates/jcode-tui-markdown/Cargo.toml)
- [crates/jcode-tui-markdown/src/lib.rs](crates/jcode-tui-markdown/src/lib.rs)
- [crates/jcode-tui-markdown/src/markdown_context.rs](crates/jcode-tui-markdown/src/markdown_context.rs)
- [crates/jcode-tui-markdown/src/markdown_latex_image.rs](crates/jcode-tui-markdown/src/markdown_latex_image.rs)
- [crates/jcode-tui-markdown/src/markdown_mermaid_fallback.rs](crates/jcode-tui-markdown/src/markdown_mermaid_fallback.rs)
- [crates/jcode-tui-markdown/src/markdown_render_full.rs](crates/jcode-tui-markdown/src/markdown_render_full.rs)
- [crates/jcode-tui-markdown/src/markdown_render_lazy.rs](crates/jcode-tui-markdown/src/markdown_render_lazy.rs)
- [crates/jcode-tui-markdown/src/markdown_render_support.rs](crates/jcode-tui-markdown/src/markdown_render_support.rs)
- [crates/jcode-tui-markdown/src/markdown_tests/cases.rs](crates/jcode-tui-markdown/src/markdown_tests/cases.rs)
- [crates/jcode-tui-markdown/src/markdown_tests/cases/latex_streaming.rs](crates/jcode-tui-markdown/src/markdown_tests/cases/latex_streaming.rs)
- [crates/jcode-tui-markdown/src/markdown_tests/cases/placeholders.rs](crates/jcode-tui-markdown/src/markdown_tests/cases/placeholders.rs)
- [crates/jcode-tui-markdown/src/markdown_tests/cases/rendering.rs](crates/jcode-tui-markdown/src/markdown_tests/cases/rendering.rs)
- [crates/jcode-tui-markdown/src/markdown_tests/cases/streaming_cache.rs](crates/jcode-tui-markdown/src/markdown_tests/cases/streaming_cache.rs)
- [crates/jcode-tui-markdown/src/markdown_tests/cases/wrapping_currency.rs](crates/jcode-tui-markdown/src/markdown_tests/cases/wrapping_currency.rs)
- [crates/jcode-tui-markdown/src/markdown_wrap.rs](crates/jcode-tui-markdown/src/markdown_wrap.rs)
- [crates/jcode-tui-markdown/src/render_core_adapter.rs](crates/jcode-tui-markdown/src/render_core_adapter.rs)
- [crates/jcode-tui-markdown/src/render_core_adapter_tests.rs](crates/jcode-tui-markdown/src/render_core_adapter_tests.rs)
- [crates/jcode-tui-mermaid/src/debug.rs](crates/jcode-tui-mermaid/src/debug.rs)
- [crates/jcode-tui-mermaid/src/lib.rs](crates/jcode-tui-mermaid/src/lib.rs)
- [crates/jcode-tui-mermaid/src/mermaid_cache_render.rs](crates/jcode-tui-mermaid/src/mermaid_cache_render.rs)
- [crates/jcode-tui-mermaid/src/mermaid_content.rs](crates/jcode-tui-mermaid/src/mermaid_content.rs)
- [crates/jcode-tui-mermaid/src/mermaid_debug.rs](crates/jcode-tui-mermaid/src/mermaid_debug.rs)
- [crates/jcode-tui-mermaid/src/mermaid_runtime.rs](crates/jcode-tui-mermaid/src/mermaid_runtime.rs)
- [crates/jcode-tui-mermaid/src/mermaid_tests/part_02.rs](crates/jcode-tui-mermaid/src/mermaid_tests/part_02.rs)
- [crates/jcode-tui-mermaid/src/mermaid_viewport.rs](crates/jcode-tui-mermaid/src/mermaid_viewport.rs)
- [crates/jcode-tui-mermaid/src/mermaid_widget.rs](crates/jcode-tui-mermaid/src/mermaid_widget.rs)
- [crates/jcode-tui/src/tui/app/tests/scroll_copy_02/part_02.rs](crates/jcode-tui/src/tui/app/tests/scroll_copy_02/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/state_model_poke_01/part_02.rs](crates/jcode-tui/src/tui/app/tests/state_model_poke_01/part_02.rs)
- [crates/jcode-tui/src/tui/markdown.rs](crates/jcode-tui/src/tui/markdown.rs)
- [crates/jcode-tui/src/tui/mermaid.rs](crates/jcode-tui/src/tui/mermaid.rs)
- [crates/jcode-tui/src/tui/ui_inline_image.rs](crates/jcode-tui/src/tui/ui_inline_image.rs)
- [crates/jcode-tui/src/tui/ui_tests/basic/body_cache.rs](crates/jcode-tui/src/tui/ui_tests/basic/body_cache.rs)

</details>



## Purpose and Scope
This page details the rendering subsystem for Markdown documents, LaTeX math expressions, Mermaid diagrams, and terminal image protocols within `jcode`. It covers incremental and lazy Markdown rendering via `jcode-tui-markdown`, the `jcode-render-core` adapter, the asynchronous LaTeX rendering pipeline, the multi-stage Mermaid rendering pipeline (`jcode-tui-mermaid`), and terminal image protocol auto-detection (`ratatui-image`).

---

## Incremental and Lazy Markdown Rendering

The `jcode-tui-markdown` crate handles streaming LLM responses without re-parsing the entire conversation history on every frame. It utilizes a safe-checkpoint strategy to maintain high frame rates during active text generation.

*   **Configuration Snapshot**: Markdown formatting options, spacing rules, and feature toggles are encapsulated in `MarkdownConfigSnapshot` [crates/jcode-tui-markdown/src/lib.rs:27-34]().
*   **Block Detection & Full Render**: Incoming text is processed using `pulldown-cmark` parsing specific block types like `Heading`, `CodeBlock`, and `Table` [crates/jcode-tui-markdown/src/lib.rs:1-2](). The `render_markdown_with_width` function iterates through `pulldown_cmark::Event`s to construct the rendered `Line` vector [crates/jcode-tui-markdown/src/markdown_render_full.rs:20-36]().
*   **Lazy Range Rendering**: For long conversations, `render_markdown_lazy` renders only the visible range of the document to save CPU cycles [crates/jcode-tui-markdown/src/markdown_render_lazy.rs:3-7]().
*   **Gutter and Spacing**: The renderer supports `Compact` and `Document` spacing modes [crates/jcode-tui-markdown/src/lib.rs:30](). It calculates structured alignment for blockquotes and nested lists [crates/jcode-tui-markdown/src/markdown_render_full.rs:151-160](). Centering logic is controlled via `center_code_blocks` [crates/jcode-tui-markdown/src/lib.rs:108-111]().
*   **Syntax Highlighting & Copy Targets**: A `HighlightCache` stores processed spans, keyed by content hash and language, limited to `HIGHLIGHT_CACHE_LIMIT` (256 entries) [crates/jcode-tui-markdown/src/lib.rs:169-174](). The `extract_copy_targets_from_rendered_lines` function scans rendered output to identify copyable blocks such as code blocks and blockquotes [crates/jcode-tui-markdown/src/lib.rs:135](), [crates/jcode-tui-markdown/src/markdown_tests/cases/rendering.rs:101-129]().

Sources: [crates/jcode-tui-markdown/src/lib.rs:1-199](), [crates/jcode-tui-markdown/src/markdown_render_full.rs:20-160](), [crates/jcode-tui-markdown/src/markdown_render_lazy.rs:3-60](), [crates/jcode-tui-markdown/src/markdown_tests/cases/rendering.rs:101-129]()

---

## Render-Core Adapter

To decouple pure markup operations from terminal-specific UI crates, foundation layers rely on `jcode-render-core`. 

*   **Core Adapter Functions**: `jcode-tui-markdown` re-exports and adapts backend-neutral functions via `render_core_adapter.rs`, including `document_to_lines`, `render_markdown_via_core`, and `styled_line_to_line` [crates/jcode-tui-markdown/src/lib.rs:127-131]().
*   **Reasoning Markup**: Reasoning-line formatters and sentinels (`REASONING_SENTINEL`, `reasoning_line_markup`, `reasoning_partial_markup`, and `reasoning_summary_line_markup`) are defined in `jcode-render-core` and re-exported to allow streaming layers to format thought summaries without depending on TUI crates [crates/jcode-tui-markdown/src/lib.rs:140-152]().

Sources: [crates/jcode-tui-markdown/src/lib.rs:127-152](), [crates/jcode-tui-markdown/src/render_core_adapter.rs:1-131]()

---

## LaTeX Image and Math Pipeline

LaTeX formulas inside markdown are rendered into terminal images or Unicode fallbacks to provide clear mathematical notation.

*   **Toolchain & Mode Selection**: Rendering is governed by `LatexRenderingMode` [crates/jcode-tui-markdown/src/lib.rs:32]() and toolchains discovered from the environment (`Toolchain::from_environment`) [crates/jcode-tui-markdown/src/markdown_latex_image.rs:116]().
*   **Asynchronous Background Worker**: Because `render_latex_image` runs synchronously during draw passes, un-cached formulas would block the TUI. Instead, `enqueue_render` dispatches tasks via `DEFERRED_TX` to a background worker thread (`deferred_worker`) [crates/jcode-tui-markdown/src/markdown_latex_image.rs:93-129](). Pending renders are tracked in `PENDING_RENDERS` [crates/jcode-tui-markdown/src/markdown_latex_image.rs:90]().
*   **Negative Cache**: Failed or timed-out renders are remembered in `FAILED_RENDERS` (bounded by `FAILED_RENDER_CACHE_LIMIT` = 4096 entries) to prevent repeated process spawn storms on every frame [crates/jcode-tui-markdown/src/markdown_latex_image.rs:60-75]().
*   **Handterm Native LaTeX**: The `HandtermNativeLatex` struct represents natively supported terminal LaTeX layouts [crates/jcode-tui-markdown/src/markdown_latex_image.rs:44-49]().

Sources: [crates/jcode-tui-markdown/src/lib.rs:27-44](), [crates/jcode-tui-markdown/src/markdown_latex_image.rs:44-129]()

---

## Mermaid Pipeline: Runtime, Cache, Viewport and Widget

Mermaid diagrams are compiled from DSL text into SVG, rasterized into PNG, and rendered using terminal image protocols.

*   **Runtime & Multiplexer Detection**: The `detect_multiplexer` function identifies environment wrappers (`tmux`, `screen`, `zellij`, `herdr`) to handle terminal capability masking [crates/jcode-tui-mermaid/src/mermaid_runtime.rs:45-71](). Picker initialization mode is decided via `decide_picker_init_mode` [crates/jcode-tui-mermaid/src/mermaid_runtime.rs:155-165](). Sixel-capable `tmux` instances are supported via `new_resize_protocol` [crates/jcode-tui-mermaid/src/mermaid_runtime.rs:118-134]().
*   **Caching Architecture**: 
    *   `MermaidCache` maintains an LRU cache of rendered PNG paths on disk, keyed by `(u64, RenderProfile)`, bounded by `RENDER_CACHE_MAX` (512 entries) [crates/jcode-tui-mermaid/src/mermaid_cache_render.rs:12-45]().
    *   `LAYOUT_CACHE` caches parsed mermaid layouts (node/edge geometry) up to `LAYOUT_CACHE_MAX` (32 entries) to avoid re-running expensive layout calculations on resizes [crates/jcode-tui-mermaid/src/mermaid_cache_render.rs:19-30]().
*   **Adaptive Sizing**: Aspect ratios are bucketed via `RenderProfile` [crates/jcode-tui-mermaid/src/lib.rs:66-90](), and render widths are quantized to `RENDER_WIDTH_BUCKET_CELLS` (4 cells) to maximize cache hits [crates/jcode-tui-mermaid/src/mermaid_cache_render.rs:18]().

Sources: [crates/jcode-tui-mermaid/src/lib.rs:1-90](), [crates/jcode-tui-mermaid/src/mermaid_runtime.rs:45-165](), [crates/jcode-tui-mermaid/src/mermaid_cache_render.rs:12-45]()

### Diagram: Mermaid Rendering Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_MARKDOWN["MarkdownMessage"]
        NL_MERMAID_DSL["MermaidDslBlock"]
        NL_VISUAL_DIAGRAM["VisualDiagram"]
    end

    subgraph "CodeEntitySpace"
        CE_RENDER_MARKDOWN["jcode_tui_markdown::render_markdown_with_width"]
        CE_SHOULD_RENDER_MERMAID["jcode_tui_markdown::should_render_mermaid_block"]
        CE_RENDER_MERMAID["jcode_tui_mermaid::render_mermaid"]
        CE_MERMAID_CACHE["jcode_tui_mermaid::mermaid_cache_render::MermaidCache"]
        CE_MMDR_RENDERER["mermaid_rs_renderer::render::render_svg"]
        CE_IMAGE_STATE["jcode_tui_mermaid::active::register_active_diagram"]
        CE_WIDGET_RENDER["jcode_tui_mermaid::render_image_widget"]
        CE_RATATUI_IMAGE["ratatui_image::StatefulImage"]
    end

    NL_MARKDOWN -->|"Contains"| NL_MERMAID_DSL
    NL_MERMAID_DSL -->|"Becomes"| NL_VISUAL_DIAGRAM

    CE_RENDER_MARKDOWN -->|"ParsesMarkdown"| CE_SHOULD_RENDER_MERMAID
    CE_SHOULD_RENDER_MERMAID -->|"DetectsMermaidBlock"| CE_RENDER_MERMAID
    CE_RENDER_MERMAID -->|"ChecksUpdates"| CE_MERMAID_CACHE
    CE_MERMAID_CACHE -->|"CacheMissNewRender"| CE_MMDR_RENDERER
    CE_MMDR_RENDERER -->|"SvgToPng"| CE_MERMAID_CACHE
    CE_MERMAID_CACHE -->|"ProvidesPngPath"| CE_IMAGE_STATE
    CE_IMAGE_STATE -->|"PreparesImage"| CE_WIDGET_RENDER
    CE_WIDGET_RENDER -->|"DrawsToTerminal"| CE_RATATUI_IMAGE
    CE_RATATUI_IMAGE -->|"Displays"| NL_VISUAL_DIAGRAM
```
Sources: [crates/jcode-tui-markdown/src/lib.rs:158-162](), [crates/jcode-tui-mermaid/src/lib.rs:25-52](), [crates/jcode-tui-mermaid/src/mermaid_cache_render.rs:33-45]()

---

## Terminal Image Protocols and Inline Image Ingest

The TUI manages both generated diagrams and raster images (screenshots, file reads) through ratatui-image integration.

*   **Protocol Auto-Detection**: Automatically selects between Kitty, Sixel, iTerm2, and halfblock protocols based on terminal capabilities [crates/jcode-tui-mermaid/src/lib.rs:1-6]().
*   **Payload Registry**: The `PAYLOAD_REGISTRY` in `ui_inline_image.rs` maps image IDs to base64 payloads with a byte budget (`PAYLOAD_REGISTRY_MAX_BYTES` = 64 MB) to prevent excessive memory retention [crates/jcode-tui/src/tui/ui_inline_image.rs:129-155]().
*   **Expand Levels**: Users can cycle through `Fit`, `Large`, and `Full` image expansion levels via `ImageExpandLevel` [crates/jcode-tui/src/tui/ui_inline_image.rs:53-63]().

Sources: [crates/jcode-tui-mermaid/src/lib.rs:1-6](), [crates/jcode-tui/src/tui/ui_inline_image.rs:53-155]()

### Diagram: Cache Interaction and State Transition
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_SRC["RawMarkdownSource"]
        NL_IMG["InlineScreenshot"]
    end

    subgraph "CodeEntitySpace"
        A["pulldown_cmark::Parser"]
        B["HighlightCache"]
        C{"IsMermaidBlock"}
        D["jcode_tui_mermaid::render_mermaid"]
        E["jcode_tui_mermaid::mermaid_cache_render::MermaidCache"]
        F["mermaid_rs_renderer::render_svg"]
        G["jcode_tui::tui::ui_inline_image::PAYLOAD_REGISTRY"]
        H["ratatui_image::StatefulProtocol"]
    end

    NL_SRC --> A
    A --> B
    A --> C
    C -->|"Yes"| D
    D --> E
    E -->|"Cache Miss"| F
    F --> E
    E -->|"Cache Hit"| H
    NL_IMG --> G
    G --> H
```
Sources: [crates/jcode-tui-markdown/src/lib.rs:167-174](), [crates/jcode-tui-mermaid/src/mermaid_cache_render.rs:33-45](), [crates/jcode-tui/src/tui/ui_inline_image.rs:129-155]()

---

# Page: Session Picker and Account Picker

# Session Picker and Account Picker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-background-types/src/lib.rs](crates/jcode-background-types/src/lib.rs)
- [crates/jcode-base/src/background.rs](crates/jcode-base/src/background.rs)
- [crates/jcode-base/src/background/model.rs](crates/jcode-base/src/background/model.rs)
- [crates/jcode-base/src/background/tests.rs](crates/jcode-base/src/background/tests.rs)
- [crates/jcode-tui-session-picker/Cargo.toml](crates/jcode-tui-session-picker/Cargo.toml)
- [crates/jcode-tui-session-picker/src/lib.rs](crates/jcode-tui-session-picker/src/lib.rs)
- [crates/jcode-tui/src/tui/app/auth_account_picker.rs](crates/jcode-tui/src/tui/app/auth_account_picker.rs)
- [crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_01.rs](crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_02.rs](crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/scroll_copy_01/part_02.rs](crates/jcode-tui/src/tui/app/tests/scroll_copy_01/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/state_model_poke_02/part_01.rs](crates/jcode-tui/src/tui/app/tests/state_model_poke_02/part_01.rs)
- [crates/jcode-tui/src/tui/session_picker.rs](crates/jcode-tui/src/tui/session_picker.rs)
- [crates/jcode-tui/src/tui/session_picker/filter.rs](crates/jcode-tui/src/tui/session_picker/filter.rs)
- [crates/jcode-tui/src/tui/session_picker/loading.rs](crates/jcode-tui/src/tui/session_picker/loading.rs)
- [crates/jcode-tui/src/tui/session_picker/loading_tests.rs](crates/jcode-tui/src/tui/session_picker/loading_tests.rs)
- [crates/jcode-tui/src/tui/session_picker/render.rs](crates/jcode-tui/src/tui/session_picker/render.rs)
- [crates/jcode-tui/src/tui/session_picker_tests.rs](crates/jcode-tui/src/tui/session_picker_tests.rs)

</details>



The Session Picker and Account Picker are specialized TUI overlays that facilitate workspace management, session discovery, and provider configuration. The `SessionPicker` provides a dual-pane interface for browsing, filtering, and previewing historical or active sessions across multiple servers, while the account picker subsystem manages LLM provider credentials, account switching, and live usage reporting [crates/jcode-tui/src/tui/session_picker.rs:1-5](), [crates/jcode-tui-session-picker/src/lib.rs:37-57]().

Sources: [crates/jcode-tui/src/tui/session_picker.rs:1-5](), [crates/jcode-tui-session-picker/src/lib.rs:37-57]()

---

## Session Picker Dual-Pane Layout and Navigation

The `SessionPicker` is an interactive TUI component designed to manage large collections of sessions by grouping them by server and offering high-performance search and preview capabilities [crates/jcode-tui/src/tui/session_picker.rs:162-172]().

- **Dual-Pane Layout**: The screen is split vertically into a session list pane on the left and a live conversation preview pane on the right [crates/jcode-tui/src/tui/session_picker.rs:1-5]().
- **Keyboard Focus**: `PaneFocus` tracks whether keyboard navigation targets the `Sessions` list or the `Preview` pane (`PaneFocus::Sessions` vs `PaneFocus::Preview`) [crates/jcode-tui/src/tui/session_picker.rs:189-196]().
- **Session Metadata**: Each entry is represented by a `SessionInfo` struct carrying metadata such as `message_count`, `estimated_tokens`, `working_dir`, `SessionStatus`, and `ResumeTarget` [crates/jcode-tui/src/tui/session_picker.rs:32-35]().

Sources: [crates/jcode-tui/src/tui/session_picker.rs:32-35](), [crates/jcode-tui/src/tui/session_picker.rs:162-196]()

---

## Loading, Filtering, and Performance Modules

To maintain responsiveness when scanning hundreds of session snapshots and external transcripts, the picker separates its loading, filtering, and rendering concerns into dedicated modules (`loading.rs`, `filter.rs`, `render.rs`, `navigation.rs`, `memory.rs`) [crates/jcode-tui/src/tui/session_picker.rs:37-42]().

### Parallel Loading and Disk Caching
- **Parallel Scanning**: `parallel_map` fans out per-file I/O and JSON parsing across a bounded thread pool (`SESSION_LOAD_MAX_THREADS` capped at 8) [crates/jcode-tui/src/tui/session_picker/loading.rs:76-140]().
- **Disk Cache**: Grouped session lists are persisted via `GroupedSessionListDiskCache` at `cache/session-picker-list-v2.json`, validated by version checks and `scan_limit` [crates/jcode-tui/src/tui/session_picker/loading.rs:160-174]().
- **Search Indexing**: `build_search_index` generates a lowercased search index from titles, short names, working directories, and a bounded message content budget (`SEARCH_CONTENT_BUDGET_BYTES` set to 12,000 bytes) [crates/jcode-tui/src/tui/session_picker.rs:46](), [crates/jcode-tui/src/tui/session_picker/loading.rs:69-70]().

### Filter Modes
The picker supports multiple `SessionFilterMode` variants cycled through via navigation bindings [crates/jcode-tui-session-picker/src/lib.rs:37-57]():

| Filter Mode | Description | Code Symbol |
| :--- | :--- | :--- |
| `All` | Shows all discovered sessions. | `SessionFilterMode::All` [crates/jcode-tui-session-picker/src/lib.rs:38]() |
| `CurrentDir` | Sessions whose working directory matches the directory `/resume` was opened from. | `SessionFilterMode::CurrentDir` [crates/jcode-tui-session-picker/src/lib.rs:39-41]() |
| `CatchUp` | Shows sessions requiring user catch-up (`needs_catchup = true`). | `SessionFilterMode::CatchUp` [crates/jcode-tui-session-picker/src/lib.rs:42]() |
| `Saved` | Filters for explicitly bookmarked/saved sessions. | `SessionFilterMode::Saved` [crates/jcode-tui-session-picker/src/lib.rs:43]() |
| `Active` | Sessions with an active live process, sorted by streaming status. | `SessionFilterMode::Active` [crates/jcode-tui-session-picker/src/lib.rs:44-46]() |
| `ClaudeCode` | Filters for Claude Code origin sessions. | `SessionFilterMode::ClaudeCode` [crates/jcode-tui-session-picker/src/lib.rs:48]() |
| `Codex` | Filters for Codex CLI sessions. | `SessionFilterMode::Codex` [crates/jcode-tui-session-picker/src/lib.rs:49]() |
| `Pi` | Filters for Pi agent transcripts. | `SessionFilterMode::Pi` [crates/jcode-tui-session-picker/src/lib.rs:50]() |
| `OpenCode` | Filters for OpenCode transcripts. | `SessionFilterMode::OpenCode` [crates/jcode-tui-session-picker/src/lib.rs:51]() |
| `Cursor` | Filters for Cursor agent sessions. | `SessionFilterMode::Cursor` [crates/jcode-tui-session-picker/src/lib.rs:52]() |
| `ExternalClis` | Composite filter showing external CLIs together. | `SessionFilterMode::ExternalClis` [crates/jcode-tui-session-picker/src/lib.rs:53-56]() |

Sources: [crates/jcode-tui/src/tui/session_picker.rs:37-46](), [crates/jcode-tui/src/tui/session_picker/loading.rs:69-174](), [crates/jcode-tui-session-picker/src/lib.rs:37-57]()

---

## Live Preview and PreviewRenderCache

The right-hand preview pane renders conversation messages (`PreviewMessage`) without requiring a full session attachment [crates/jcode-tui-session-picker/src/lib.rs:167-173]().

- **Render Caching**: To prevent re-wrapping markdown on every frame during scrolling, `PreviewRenderCache` stores pre-wrapped lines [crates/jcode-tui/src/tui/session_picker.rs:202-205]().
- **Cache Fingerprinting**: `PreviewCacheKey` combines a content hash, preview message length, pane geometry (`inner_width`, `inner_height`), display mode, and search query string [crates/jcode-tui/src/tui/session_picker.rs:182-196]().
- **Search Highlighting**: `highlight_spans` splits matching text into styled spans, applying a distinct highlight style (bold yellow) to case-insensitive occurrences of query tokens [crates/jcode-tui/src/tui/session_picker/render.rs:94-154]().

Sources: [crates/jcode-tui/src/tui/session_picker.rs:182-205](), [crates/jcode-tui-session-picker/src/lib.rs:167-173](), [crates/jcode-tui/src/tui/session_picker/render.rs:94-154]()

---

## Batch Restore and Crashed Session Recovery

The picker detects abnormally terminated sessions and manages recovery flows [crates/jcode-tui/src/tui/session_picker.rs:36]().

- **Crash Inspection**: `crash_reason_line` extracts error details from `SessionStatus::Crashed` instances to display inline warning reasons [crates/jcode-tui/src/tui/session_picker/render.rs:15-36]().
- **Batch Selection and Restore**: Users can select multiple sessions for recovery or catch-up, emitting `PickerResult::RestoreCrashedGroup` or `PickerResult::Selected` [crates/jcode-tui/src/tui/session_picker.rs:67-78]().
- **Hybrid Persistence**: Sessions combine base `.json` snapshots with incremental `.journal.jsonl` append logs, ensuring data durability during live turns [crates/jcode-tui/src/tui/session_picker/loading_tests.rs:38-60]().

Sources: [crates/jcode-tui/src/tui/session_picker.rs:36](), [crates/jcode-tui/src/tui/session_picker.rs:67-78](), [crates/jcode-tui/src/tui/session_picker/render.rs:15-36](), [crates/jcode-tui/src/tui/session_picker/loading_tests.rs:38-60]()

---

## Account Picker Overlay and Usage Reporting

The account picker and associated authentication centers manage LLM credentials and quota tracking.

- **Account Center**: Opened via `open_account_center`, the overlay aggregates status checks from `AuthStatus::check_fast()` across providers like Anthropic, OpenAI, and custom backends [crates/jcode-tui/src/tui/app/auth_account_picker.rs:10-31]().
- **Action Mapping**: Selecting an account maps to management commands such as `/account {provider} login` or settings updates [crates/jcode-tui/src/tui/app/auth_account_picker.rs:136-156]().
- **Usage Reporting**: Triggered via `/usage`, the inline usage card displays live quota statistics updated incrementally by `ProviderUsageProgress` with privacy masking (`mask_email`) [crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_01.rs:68-119]().

Sources: [crates/jcode-tui/src/tui/app/auth_account_picker.rs:10-31](), [crates/jcode-tui/src/tui/app/auth_account_picker.rs:136-156](), [crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_01.rs:68-119]()

---

## TUI Launch Paths and Integration

The TUI is initialized and launched via entry points in `src/cli/tui_launch.rs` and `src/cli/terminal.rs`.

- **Runtime Initialization**: `run_tui_client` configures terminal modes, initializes panic hooks, and instantiates `tui::App` with resume target options.
- **Self-Dev Integration**: When launching self-development sessions via `run_self_dev`, canary flags and repository paths are injected before attaching to the runner loop.
- **RAII Terminal Guard**: `TuiRuntimeGuard` ensures raw mode, alternate screen, and mouse capture states are cleanly restored on normal exit or panic paths.

Sources: [crates/jcode-tui/src/tui/session_picker.rs:1-5]()

---

## System Architecture Diagrams

### Session Discovery and Selection Flow
This diagram bridges user interaction intent in the natural language and UI space with the underlying session loading functions and cache structures.

```mermaid
graph TD
    User["UserInteractionSessionPicker"] -- "Triggers" --> Load["load_sessions_grouped"]
    Load -- "Spawns" --> Parallel["parallel_map"]
    Parallel -- "Scans" --> FS["DiskPathSessions"]
    FS -- "Reads" --> Parser["BufReaderAndRawValueParser"]
    
    subgraph MetadataExtraction
        Parser --> Info["SessionInfo"]
        Info --> ID["extract_session_name"]
        Info --> Icon["session_icon"]
        Info --> Search["build_search_index"]
    end
    
    Search --> Cache["GroupedSessionListDiskCache"]
    Cache --> UI["SessionPicker"]
    UI -- "Selects" --> Preview["PreviewRenderCache"]
```
Sources: [crates/jcode-tui/src/tui/session_picker.rs:46](), [crates/jcode-tui/src/tui/session_picker/loading.rs:81-140](), [crates/jcode-tui-session-picker/src/lib.rs:37-57]()

### Account Selection and Authentication Discovery
This diagram connects natural language commands and account picker overlay actions to authentication code entities.

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        Cmd["CommandAccountOpenAIAuth"]
        UI["AccountPickerOverlay"]
    end

    subgraph CodeEntitySpaceAuth
        UI -- "Queries" --> Status["AuthStatusCheckFast"]
        Status -- "Probes" --> Claude["AuthClaudeListAccounts"]
        Status -- "Probes" --> Codex["AuthCodexListAccounts"]
    end

    Claude -- "Returns" --> Item["AccountPickerItem"]
    Codex -- "Returns" --> Item
    Item -- "Renders" --> UI
    Cmd -- "Triggers" --> Flow["OpenAddReplaceFlow"]
```
Sources: [crates/jcode-tui/src/tui/app/auth_account_picker.rs:10-74](), [crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_01.rs:68-119]()

---

# Page: Remote Connection and Multi-Session Workspace

# Remote Connection and Multi-Session Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-provider-core/src/fallback_pick.rs](crates/jcode-provider-core/src/fallback_pick.rs)
- [crates/jcode-tui/src/tui/app/misc_ui.rs](crates/jcode-tui/src/tui/app/misc_ui.rs)
- [crates/jcode-tui/src/tui/app/model_context.rs](crates/jcode-tui/src/tui/app/model_context.rs)
- [crates/jcode-tui/src/tui/app/remote/input_dispatch.rs](crates/jcode-tui/src/tui/app/remote/input_dispatch.rs)
- [crates/jcode-tui/src/tui/app/remote/reconnect.rs](crates/jcode-tui/src/tui/app/remote/reconnect.rs)
- [crates/jcode-tui/src/tui/app/remote_tests.rs](crates/jcode-tui/src/tui/app/remote_tests.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_events_reload_01/part_01.rs](crates/jcode-tui/src/tui/app/tests/remote_events_reload_01/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_events_reload_01/part_02.rs](crates/jcode-tui/src/tui/app/tests/remote_events_reload_01/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_events_reload_02/part_01.rs](crates/jcode-tui/src/tui/app/tests/remote_events_reload_02/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_events_reload_03/part_01.rs](crates/jcode-tui/src/tui/app/tests/remote_events_reload_03/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_events_reload_03/part_02.rs](crates/jcode-tui/src/tui/app/tests/remote_events_reload_03/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_events_reload_04.rs](crates/jcode-tui/src/tui/app/tests/remote_events_reload_04.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_events_reload_05.rs](crates/jcode-tui/src/tui/app/tests/remote_events_reload_05.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_failover_routes.rs](crates/jcode-tui/src/tui/app/tests/remote_failover_routes.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_startup_input_01/part_01.rs](crates/jcode-tui/src/tui/app/tests/remote_startup_input_01/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_startup_input_01/part_02.rs](crates/jcode-tui/src/tui/app/tests/remote_startup_input_01/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_startup_input_02/part_02.rs](crates/jcode-tui/src/tui/app/tests/remote_startup_input_02/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_startup_input_03/part_02.rs](crates/jcode-tui/src/tui/app/tests/remote_startup_input_03/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/state_model_poke_03.rs](crates/jcode-tui/src/tui/app/tests/state_model_poke_03.rs)

</details>



This page details the lifecycle of remote server connections, the mechanisms for handling server reloads and version mismatches without losing client state, and the TUI-specific workspace navigation features and workspace map widgets that enable multi-session workflows and SSH remote sessions.

---

## RemoteConnection Lifecycle and Reconnect Strategy

The `RemoteConnection` represents a persistent link between the TUI client and the `jcode` server. It is initialized during the TUI startup phase if the application is launched in remote mode [crates/jcode-tui/src/tui/app/remote/reconnect.rs:18-30]().

### Connection and Retry Strategy

The client employs an exponential backoff strategy for initial connections and reconnections, managed via connection helpers and `RemoteRunState` [crates/jcode-tui/src/tui/app/remote/reconnect.rs:18-30]().

1. **Phase Transition**: The `RemoteRunState` tracks the lifecycle from connection attempts (`reconnect_attempts`) to planned upgrades (`server_reload_in_progress`) [crates/jcode-tui/src/tui/app/remote/reconnect.rs:18-30]().
2. **Backoff Logic**: If a connection fails, the client increments retry attempts while the TUI displays a status message indicating the attempt count and elapsed time [crates/jcode-tui/src/tui/app/remote/reconnect.rs:117-157]().
3. **Outcome Handling**: The `ConnectOutcome` enum determines if the connection resulted in a live `RemoteConnection`, a `Retry` signal, or a `Quit` command [crates/jcode-tui/src/tui/app/remote/reconnect.rs:60-64]().
4. **Disconnect Recovery**: When a disconnect occurs, disconnect handlers ensure that in-flight queued continuations (system messages that were just about to be sent) are folded back into the `queued_messages` buffer rather than being dropped [crates/jcode-tui/src/tui/app/tests/remote_events_reload_05.rs:121-153]().
5. **Error Recovery**: If a provider fails hard, `process_remote_followups` recovers pending followups and queued messages, transitioning the app back to processing states [crates/jcode-tui/src/tui/app/tests/remote_events_reload_04.rs:87-139](). Deterministic rate limits or errors trigger automated retry budgets [crates/jcode-tui/src/tui/app/tests/remote_events_reload_04.rs:154-193]().

**Diagram: Remote Connection State Machine**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["WaitForReloadHandoff"] -- "Success" --> B["RemoteConnection"]
        B -- "ServerEvent" --> C["handle_server_event"]
        B -- "RemoteDisconnectReason" --> D["reconnect_attempts"]
        C -- "server_release_is_older_than_client" --> E{{"ClientDetectedStaleServer"}}
        E -- "Yes" --> A
    end

    subgraph "Code_Entity_Space"
        S1["UnixSocket"] -- "Accept" --> S2["handle_client_loop"]
        S2 -- "ServerEvent" --> B
        S3["ReloadMarker"] -- "reload_handoff_active" --> A
        S2 -- "VersionMetadata" --> E
    end

    D -- "ExponentialBackoff" --> A
    C -- "Render" --> UI["ratatui::Frame"]
```

Sources: [crates/jcode-tui/src/tui/app/remote/reconnect.rs:18-96](), [crates/jcode-tui/src/tui/app/remote/reconnect.rs:117-157](), [crates/jcode-tui/src/tui/app/tests/remote_events_reload_04.rs:87-139](), [crates/jcode-tui/src/tui/app/tests/remote_events_reload_05.rs:121-153](), [crates/jcode-tui/src/tui/app/remote_tests.rs:79-86]().

---

## Server Event Handling and Reload Handoff

When the server executes a hot-reload or hot-restart (e.g., via `hot_reload` or `selfdev` workflows), it leaves filesystem markers and handles execution handoffs [src/cli/hot_exec.rs:15-137](). The client detects this to distinguish between an unexpected crash and a planned upgrade.

* **Handoff Detection**: `reload_handoff_active` checks the `server_reload_in_progress` flag and the presence of a valid filesystem reload marker [crates/jcode-tui/src/tui/app/remote/reconnect.rs:15](), [crates/jcode-tui/src/tui/app/remote_tests.rs:79-86]().
* **Marker Expiry**: Markers are considered valid only if they are younger than `RELOAD_MARKER_MAX_AGE` (30 seconds) [crates/jcode-tui/src/tui/app/remote/reconnect.rs:15]().
* **Waiting State**: While waiting for a reload, the TUI enters a specialized loop updating the UI with status notices [crates/jcode-tui/src/tui/app/remote/reconnect.rs:159-197]().
* **Version Mismatch**: The client checks for version mismatches between itself and the connected server, deferring history application if an older server release is detected [crates/jcode-tui/src/tui/app/remote/reconnect.rs:18-30]().
* **Input Dispatch**: User inputs are dispatched safely via `begin_remote_send` and `submit_prepared_remote_input`, ensuring state and image attachments are preserved during asynchronous round-trips [crates/jcode-tui/src/tui/app/remote/input_dispatch.rs:9-160]().

**Diagram: Reload Handoff and Event Routing**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        R1["HotReloadEvent"] --> R2["reload_handoff_active"]
        R2 --> R3["reload_wait_status_message"]
        R3 --> R4["submit_prepared_remote_input"]
    end

    subgraph "Code_Entity_Space"
        C1["RemoteRunState"] --> C2["RELOAD_MARKER_MAX_AGE"]
        C2 --> C3["begin_remote_send"]
        C3 --> C4["ServerEvent"]
    end
```

Sources: [src/cli/hot_exec.rs:15-137](), [crates/jcode-tui/src/tui/app/remote/reconnect.rs:15-197](), [crates/jcode-tui/src/tui/app/remote/input_dispatch.rs:9-160](), [crates/jcode-tui/src/tui/app/remote_tests.rs:79-86]().

---

## Multi-Session Workspace and Workspace Map Widget

`jcode` implements a horizontal workspace model inspired by tiling window managers. Each session is treated as a discrete workspace on a horizontal ribbon [crates/jcode-tui/src/tui/app/remote/workspace.rs:49-51]().

### Multi-Session Architecture

* **Session**: A server-owned runtime containing conversation history, agent states, and tool execution graphs.
* **Surface**: A client-side interactive view of a specific session.
* **Workspace UX**: The viewport displays one full-size session at a time, with dedicated navigation keys moving the view across the workspace ribbon.

### Workspace Map Widget

The `WorkspaceMapWidget` provides a visual overview of active sessions.

* **Session Representation**: Each session is rendered as a tile displaying its ID, icon, and status summary. Friendly identifiers are mapped to icons via helper utilities [crates/jcode-tui/src/tui/info_widget_swarm_gallery.rs:30-39]().
* **Navigation**: Users navigate between sessions using workspace navigation keybinds. The function `handle_workspace_navigation_key` triggers a session resume operation on the active `RemoteConnection` [crates/jcode-tui/src/tui/app/remote/workspace.rs:49-51](), [crates/jcode-tui/src/tui/app/remote.rs:146]().
* **Status Indicators**: Active agents use real-time animated spinners and status accents [crates/jcode-tui-render/src/swarm_gallery.rs:17-75]().

Sources: [crates/jcode-tui/src/tui/keybind.rs:4](), [crates/jcode-tui/src/tui/app/remote.rs:146](), [crates/jcode-tui/src/tui/app/remote/workspace.rs:49-51](), [crates/jcode-tui-render/src/swarm_gallery.rs:17-84](), [crates/jcode-tui/src/tui/info_widget_swarm_gallery.rs:30-39]().

---

## SSH Remote Sessions

When operating over SSH, the client establishes an encrypted remote tunnel or invokes a remote helper binary to bootstrap the connection.

* **SSH Integration**: The TUI detects SSH connection flags via `is_ssh_remote` [crates/jcode-tui/src/tui/app/remote/input_dispatch.rs:175]().
* **Command Restrictions**: Unsupported slash commands or local-only diagnostics are intercepted by `handle_ssh_unsupported_command` to prevent execution failures in headless remote environments [crates/jcode-tui/src/tui/app/remote/input_dispatch.rs:176-178]().
* **Credential Handling**: Remote and SSH login modules manage secure onboarding and authentication tokens via persistent storage structures [crates/jcode-tui/src/tui/auth/mod.rs]().

Sources: [crates/jcode-tui/src/tui/app/remote/input_dispatch.rs:175-178](), [crates/jcode-tui/src/tui/auth/mod.rs]().

---

# Page: Slash Commands and Inline Interactive

# Slash Commands and Inline Interactive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-base/src/provider/jcode.rs](crates/jcode-base/src/provider/jcode.rs)
- [crates/jcode-base/src/provider/tests/catalog_subscription.rs](crates/jcode-base/src/provider/tests/catalog_subscription.rs)
- [crates/jcode-base/src/subscription_catalog.rs](crates/jcode-base/src/subscription_catalog.rs)
- [crates/jcode-tui/src/tui/app/auth_account_commands.rs](crates/jcode-tui/src/tui/app/auth_account_commands.rs)
- [crates/jcode-tui/src/tui/app/commands.rs](crates/jcode-tui/src/tui/app/commands.rs)
- [crates/jcode-tui/src/tui/app/commands_cloud.rs](crates/jcode-tui/src/tui/app/commands_cloud.rs)
- [crates/jcode-tui/src/tui/app/hotkey_feedback.rs](crates/jcode-tui/src/tui/app/hotkey_feedback.rs)
- [crates/jcode-tui/src/tui/app/inline_interactive.rs](crates/jcode-tui/src/tui/app/inline_interactive.rs)
- [crates/jcode-tui/src/tui/app/input_help.rs](crates/jcode-tui/src/tui/app/input_help.rs)
- [crates/jcode-tui/src/tui/app/remote/key_handling.rs](crates/jcode-tui/src/tui/app/remote/key_handling.rs)
- [crates/jcode-tui/src/tui/app/state_ui_input_helpers.rs](crates/jcode-tui/src/tui/app/state_ui_input_helpers.rs)
- [crates/jcode-tui/src/tui/app/state_ui_messages.rs](crates/jcode-tui/src/tui/app/state_ui_messages.rs)
- [crates/jcode-tui/src/tui/app/subscribe_nudge.rs](crates/jcode-tui/src/tui/app/subscribe_nudge.rs)
- [crates/jcode-tui/src/tui/app/tests/commands_accounts_01/part_01.rs](crates/jcode-tui/src/tui/app/tests/commands_accounts_01/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/commands_accounts_01/part_02.rs](crates/jcode-tui/src/tui/app/tests/commands_accounts_01/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_startup_input_02/part_01.rs](crates/jcode-tui/src/tui/app/tests/remote_startup_input_02/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/state_model_poke_01/part_01.rs](crates/jcode-tui/src/tui/app/tests/state_model_poke_01/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/swarm_plan_graph_inline.rs](crates/jcode-tui/src/tui/app/tests/swarm_plan_graph_inline.rs)
- [crates/jcode-tui/src/tui/cloud_git.rs](crates/jcode-tui/src/tui/cloud_git.rs)
- [crates/jcode-tui/src/tui/cloud_status.rs](crates/jcode-tui/src/tui/cloud_status.rs)
- [crates/jcode-tui/src/tui/info_widget_git.rs](crates/jcode-tui/src/tui/info_widget_git.rs)
- [crates/jcode-tui/src/tui/ui_overlays.rs](crates/jcode-tui/src/tui/ui_overlays.rs)
- [scripts/test_cloud_git_tui_e2e.sh](scripts/test_cloud_git_tui_e2e.sh)
- [src/cli/cloud_move.rs](src/cli/cloud_move.rs)
- [src/cli/ssh.rs](src/cli/ssh.rs)

</details>



## Purpose and Scope
This page details the implementation of TUI-based slash commands, interactive picker overlays, hotkey feedback systems, and text selection handlers used in `jcode`. These components bridge user intent (Natural Language Space) and system execution (Code Entity Space) via the `App` event loop, command registry, and inline widget state engines.

---

## Slash Command Registry and Handlers

Slash commands are specialized input patterns intercepted by the TUI `App` event loop to execute system actions or configure runtime settings without transmitting a message payload to the active LLM.

### Command Registration and Visibility
All supported slash commands, help descriptions, and visibility flags are defined in the `REGISTERED_COMMANDS` static slice `[crates/jcode-tui/src/tui/app/state_ui_input_helpers.rs:37-147]()`.

| Command | Handler / Routing Function | Purpose |
| :--- | :--- | :--- |
| `/improve` | `handle_improve_command_local` `[crates/jcode-tui/src/tui/app/commands.rs:4-12]()` | Spawns an autonomous subagent session to improve the codebase. |
| `/refactor` | `handle_refactor_command_local` `[crates/jcode-tui/src/tui/app/commands.rs:4-12]()` | Executes a safe refactor loop agentically. |
| `/review`, `/judge` | `handle_review_command_local`, `handle_judge_command_local` `[crates/jcode-tui/src/tui/app/commands.rs:18-29]()` | Launches one-shot review or judge sessions using `REVIEW_PREFERRED_MODEL` (`gpt-5.5`) `[crates/jcode-tui/src/tui/app/commands.rs:39]()`. |
| `/poke` | `parse_poke_command` `[crates/jcode-tui/src/tui/app/commands.rs:72-81]()` | Manages and triggers auto-poke behavior for incomplete todo items. |
| `/model`, `/models` | `App::open_model_picker` `[crates/jcode-tui/src/tui/app/inline_interactive.rs:1-175]()` | Opens the interactive model selection picker. |
| `/compact` | `command_help` `[crates/jcode-tui/src/tui/app/input_help.rs:10-12]()` | Forces context compaction or adjusts compaction modes (`reactive`/`proactive`/`semantic`). |
| `/rewind` | `handle_remote_rewind_command` `[crates/jcode-tui/src/tui/app/remote/key_handling.rs:1-191]()` | Rewinds conversation history to a previous message index or undoes a rewind. |

Sources: `[crates/jcode-tui/src/tui/app/state_ui_input_helpers.rs:37-147]()`, `[crates/jcode-tui/src/tui/app/commands.rs:1-39]`, `[crates/jcode-tui/src/tui/app/input_help.rs:4-80]()`

### Diagram: Natural Language Space to Code Entity Space (Slash Commands)
```mermaid
graph TD
    NLSpace["Natural Language Space: User Types '/model' or '/poke'"] --> AppInput["App::handle_key() / submit_input()"]
    AppInput --> ParseRoute{{"Command Router"}}
    ParseRoute -->|"/model"| OpenModel["App::open_model_picker() [inline_interactive.rs]"]
    ParseRoute -->|"/poke"| ParsePoke["parse_poke_command() [commands.rs:72]"]
    ParseRoute -->|"/improve"| SpawnImprove["handle_improve_command_local() [commands_improve.rs]"]
    ParseRoute -->|"/compact"| CmdHelp["command_help() [input_help.rs:10]"]
    ParseRoute -->|"/rewind"| RewindHandler["handle_remote_rewind_command() [key_handling/rewind.rs]"]
    OpenModel --> PickerState["InlineInteractiveState Struct"]
    ParsePoke --> PokeAction["disable_auto_poke() / clear_queued_poke_messages()"]
```
Sources: `[crates/jcode-tui/src/tui/app/commands.rs:72-125]()`, `[crates/jcode-tui/src/tui/app/input_help.rs:4-30]`, `[crates/jcode-tui/src/tui/app/remote/key_handling.rs:1-191]()`

---

## Inline Interactive Pickers and Previews

Complex selections (models, subagents, and configuration overrides) are rendered through inline interactive pickers managed by `InlineInteractiveState` `[crates/jcode-tui/src/tui/app/inline_interactive.rs:1-175]()`.

### Model Picker, Catalog Caching, and Allowlist Filtering
*   **Allowlist Enforcement:** `filter_routes_by_provider_allowlist` `[crates/jcode-tui/src/tui/app/inline_interactive.rs:114-175]()` restricts available routes based on `provider.model_picker_providers` configuration allowlists.
*   **Usage Tracking & Favorites:** Selection frequencies, last-selected timestamps, and user favorites are persisted via `ModelPickerUsageStore` and `ModelPickerFavoritesStore` `[crates/jcode-tui/src/tui/app/inline_interactive.rs:63-79]()`.
*   **Provider Prefixes:** Selection maps model entries to specific backend transport prefixes, such as `copilot:` `[crates/jcode-tui/src/tui/app/tests/remote_startup_input_02/part_01.rs:34-40]()`, `cursor:` `[crates/jcode-tui/src/tui/app/tests/remote_startup_input_02/part_01.rs:103-106]()`, and `bedrock:` `[crates/jcode-tui/src/tui/app/tests/remote_startup_input_02/part_01.rs:145-148]()`.

Sources: `[crates/jcode-tui/src/tui/app/inline_interactive.rs:1-175]()`, `[crates/jcode-tui/src/tui/app/tests/remote_startup_input_02/part_01.rs:30-150]()`

### Diagram: Model Picker Data Flow
```mermaid
graph TD
    OpenModel["App::open_model_picker()"] --> LoadCatalog["RemoteModelCatalogCache"]
    LoadCatalog --> FilterAllowlist["filter_routes_by_provider_allowlist()"]
    FilterAllowlist --> UsageRank["ModelPickerUsageStore & FavoritesStore"]
    UsageRank --> RenderPicker["InlineInteractiveState Filtered Rendering"]
    RenderPicker --> UserSelection["User Presses Enter"]
    UserSelection --> ApplyPrefix{{"Transport Prefix Router"}}
    ApplyPrefix -->|Copilot| CopilotPrefix["copilot:<model>"]
    ApplyPrefix -->|Cursor| CursorPrefix["cursor:<model>"]
    ApplyPrefix -->|Bedrock| BedrockPrefix["bedrock:<model>"]
```
Sources: `[crates/jcode-tui/src/tui/app/inline_interactive.rs:43-175]()`, `[crates/jcode-tui/src/tui/app/tests/remote_startup_input_02/part_01.rs:30-193]()`

---

## Suggestion Ranking and Hotkey Feedback

The TUI provides inline hotkey feedback and near-miss suggestions via `hotkey_feedback.rs` `[crates/jcode-tui/src/tui/app/hotkey_feedback.rs:1-194]()`.

### Hotkey Registry and Familiarity Tracking
*   **Rare-Hotkey Feedback:** When a user presses a chord that jcode recognizes but has used rarely (tracked below `FAMILIAR_USES` `[crates/jcode-tui/src/tui/app/hotkey_feedback.rs:31]`), a short note surfaces: `⌨ Ctrl+G → toggle scroll bookmark`.
*   **Near-Miss Suggestions:** When an unrecognized modified chord falls through dispatch unhandled, the system suggests the nearest valid binding instead of swallowing the key event.
*   **Registry Inputs:** `RegistryInputs` `[crates/jcode-tui/src/tui/app/hotkey_feedback.rs:91-110]()` collects active switch keys, scroll bindings, toggle configurations, and queue modes to construct the hotkey lookup catalog via `build_registry` `[crates/jcode-tui/src/tui/app/hotkey_feedback.rs:123-194]()`.

Sources: `[crates/jcode-tui/src/tui/app/hotkey_feedback.rs:1-194]()`

---

## Overlays and Text Selection

Modal UI overlays (changelogs, commit logs, help dialogues) allow detailed readouts without interrupting the main TUI event queue.

### Changelog and Commit Log Overlays
*   **Changelog Rendering:** `draw_changelog_overlay` `[crates/jcode-tui/src/tui/ui_overlays.rs:15-136]()` formats release groups, calculates scroll percentages, and registers visible bounds with `record_chat_overlay_copy_snapshot` to enable mouse text selection and clipboard copying within overlays.
*   **Commit Log Overlay:** `draw_commit_log_overlay` `[crates/jcode-tui/src/tui/ui_overlays.rs:138-195]()` lists repository commits with hash, date, author, refs, and subject formatting, supporting navigation via `j/k`, half-page jumps, and hash copying.

Sources: `[crates/jcode-tui/src/tui/ui_overlays.rs:15-195]()`

---

## Auto-Poke and Error Handling Integration

Autonomous behaviors triggered by slash commands or completion gates coordinate closely with the TUI event loop and error classifier modules.

*   **Auto-Poke Management:** `disable_auto_poke` `[crates/jcode-tui/src/tui/app/commands.rs:112-125]()` clears queued todo pokes, resets confidence challenge states, and disarms automatic prompting when toggled off via `/poke off`.
*   **Connectivity vs. Fatal Errors:** `is_auto_poke_connectivity_error` `[crates/jcode-tui/src/tui/app/commands.rs:138-157]()` distinguishes transient network dropouts (such as DNS resolution failures or timeouts) from permanent endpoint-capability failures, routing network errors to a recovery wait-state instead of terminating agent self-improvement loops.

Sources: `[crates/jcode-tui/src/tui/app/commands.rs:72-157]()`

---

# Page: Onboarding Flow

# Onboarding Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.jcode/semantic-todo-migration-spec.md](.jcode/semantic-todo-migration-spec.md)
- [crates/jcode-tui/src/tui/app/onboarding_flow.rs](crates/jcode-tui/src/tui/app/onboarding_flow.rs)
- [crates/jcode-tui/src/tui/app/onboarding_flow_control.rs](crates/jcode-tui/src/tui/app/onboarding_flow_control.rs)
- [crates/jcode-tui/src/tui/app/onboarding_sim.rs](crates/jcode-tui/src/tui/app/onboarding_sim.rs)
- [crates/jcode-tui/src/tui/app/tests/onboarding_eval.rs](crates/jcode-tui/src/tui/app/tests/onboarding_eval.rs)
- [crates/jcode-tui/src/tui/app/tests/onboarding_flow.rs](crates/jcode-tui/src/tui/app/tests/onboarding_flow.rs)
- [crates/jcode-tui/src/tui/app/tests/onboarding_golden.rs](crates/jcode-tui/src/tui/app/tests/onboarding_golden.rs)
- [crates/jcode-tui/src/tui/app/tests/onboarding_sim.rs](crates/jcode-tui/src/tui/app/tests/onboarding_sim.rs)
- [crates/jcode-tui/src/tui/ui_onboarding.rs](crates/jcode-tui/src/tui/ui_onboarding.rs)
- [docs/ONBOARDING_SANDBOX.md](docs/ONBOARDING_SANDBOX.md)
- [scripts/auth_fixture.sh](scripts/auth_fixture.sh)
- [scripts/capture_onboarding.sh](scripts/capture_onboarding.sh)
- [scripts/onboarding_sandbox.sh](scripts/onboarding_sandbox.sh)

</details>



The onboarding flow is a robust, state-machine-driven first-run experience designed to guide new users from installation to a productive session. It manages credential discovery, telemetry consent, and initial task selection through an explicit graph of phases and environmental facts [crates/jcode-tui/src/tui/app/onboarding_flow.rs:1-20]().

## Purpose and Scope
This page details the first-run onboarding state machine, credential import review (`ImportReview`), telemetry consent tiers (`TelemetryLevel`), timeout watchdog mechanisms, the ratatui-based onboarding UI components, and the comprehensive test harnesses (golden snapshots, evaluation scorecard, and the `Alt+5`/`Cmd+5` onboarding simulator).

Sources: [crates/jcode-tui/src/tui/app/onboarding_flow.rs:1-20]()

## 1. State Machine Architecture

The onboarding system is modeled as a directed graph where nodes represent UI phases and edges represent transitions triggered by user input, timeouts, or environmental probes [crates/jcode-tui/src/tui/app/onboarding_flow_control.rs:1-6](). This explicit modeling ensures that invariants—such as the existence of an escape hatch (Esc to skip) and recovery paths for every failure—are maintained and verified via CI.

### OnboardingPhase Enum
The `OnboardingPhase` enum defines the high-level stages of the flow:
*   `Login`: The entry point for unauthenticated users, often involving `ImportReview` for external credentials [crates/jcode-tui/src/tui/app/onboarding_flow.rs:6-9]() [crates/jcode-tui/src/tui/app/onboarding_flow.rs:114-121]().
*   `LoginOpenAi`: A lean prompt specifically for OpenAI sign-in when no other imports are found [crates/jcode-tui/src/tui/app/onboarding_flow.rs:136-139]().
*   `StartChoice`: A picker offering a suggested Git-based review or a blank session [crates/jcode-tui/src/tui/app/onboarding_flow.rs:10-11]().
*   `Suggestions`: The existing prompt-suggestion cards reached when choosing "Start a new session" [crates/jcode-tui/src/tui/app/onboarding_flow.rs:12-13]().

### Control Flow and Transitions
All phase transitions are routed through `set_onboarding_phase` in the `App` struct [crates/jcode-tui/src/tui/app/onboarding_flow_control.rs:55-71](). This function validates transitions against the declared graph using `transition_is_declared` to detect "model drift" where the implementation deviates from the design [crates/jcode-tui/src/tui/app/onboarding_flow_control.rs:55-71]().

### Code Entity Space: Onboarding State
| Entity | Role | Location |
| :--- | :--- | :--- |
| `OnboardingPhase` | Enum defining UI states | `crates/jcode-tui/src/tui/app/onboarding_flow.rs` |
| `set_onboarding_phase` | Central transition validator | `crates/jcode-tui/src/tui/app/onboarding_flow_control.rs` |
| `OnboardingFlow` | Struct holding the active phase and timers | `crates/jcode-tui/src/tui/app/onboarding_flow.rs` |
| `ImportReview` | Detected credential candidate review struct | `crates/jcode-tui/src/tui/app/onboarding_flow.rs` |

Sources: [crates/jcode-tui/src/tui/app/onboarding_flow.rs:1-170](), [crates/jcode-tui/src/tui/app/onboarding_flow_control.rs:55-71]()

## 2. External CLI Credential Import and Sandbox

The `ImportReview` system probes the local environment for existing credentials from other CLI tools like Claude Code, Codex, or Cursor [crates/jcode-tui/src/tui/app/onboarding_flow.rs:114-121](). Developers can test this using the isolated sandbox utility `scripts/onboarding_sandbox.sh` [scripts/onboarding_sandbox.sh:1-45]() and documentation at `docs/ONBOARDING_SANDBOX.md` [docs/ONBOARDING_SANDBOX.md:1-37]().

### ImportReview Lifecycle
1.  **Detection**: The system identifies `ExternalAuthReviewCandidate` fixtures from known config locations [crates/jcode-tui/src/tui/app/onboarding_flow.rs:123-125]().
2.  **Summary Screen**: Displays a list of detected logins with a preselected `SummaryPill::Continue` to import all [crates/jcode-tui/src/tui/app/onboarding_flow.rs:154-156]().
3.  **Choose Mode**: If the user selects `SummaryPill::ImportLess`, the UI switches to a checkbox list allowing individual selection of credentials [crates/jcode-tui/src/tui/app/onboarding_flow.rs:141-142]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Startup["App::maybe_begin_onboarding_flow_on_startup"]
        Control["App::set_onboarding_phase"]
        Review["ImportReview"]
    end

    Startup -->|"Probe Env"| Review
    Review -->|"SummaryPill::Continue"| Control
    Review -->|"SummaryPill::ImportLess"| Review
    Control -->|"OnboardingPhase::StartChoice"| Done["Start Working Session"]
```
Sources: [crates/jcode-tui/src/tui/app/onboarding_flow.rs:114-160](), [crates/jcode-tui/src/tui/app/onboarding_flow_control.rs:100-147](), [scripts/onboarding_sandbox.sh:1-45](), [docs/ONBOARDING_SANDBOX.md:1-37]()

## 3. Telemetry and Consent

The flow includes a dedicated `TelemetryLevel` consent screen, integrated into the `ImportReview` summary via the `Telemetry` pill [crates/jcode-tui/src/tui/app/onboarding_flow.rs:146-162]().

### Telemetry Tiers
*   `TelemetryLevel::Everything`: Usage stats plus prompt/transcript content [crates/jcode-tui/src/tui/app/onboarding_flow.rs:58-60]().
*   `TelemetryLevel::NoContent`: Usage stats and crash reports only [crates/jcode-tui/src/tui/app/onboarding_flow.rs:61-62]().
*   `TelemetryLevel::Nothing`: Complete opt-out [crates/jcode-tui/src/tui/app/onboarding_flow.rs:63-64]().

Settings are persisted immediately upon selection via `TelemetryLevel::persist()` [crates/jcode-tui/src/tui/app/onboarding_flow.rs:87-102]().

Sources: [crates/jcode-tui/src/tui/app/onboarding_flow.rs:52-112]()

## 4. Watchdog Recovery and Timeouts

To prevent users from being trapped in a broken onboarding state, the system employs two recovery mechanisms:

1.  **Decision Timeouts**: Yes/No decisions (like telemetry consent) have a `DECISION_TIMEOUT` of 60 seconds, after which the default highlighted option is auto-selected [crates/jcode-tui/src/tui/app/onboarding_flow.rs:24-28]().
2.  **Import Watchdog**: When a login import is in flight, `App::ONBOARDING_IMPORT_WATCHDOG` (20 seconds) monitors for completion events. If never received, the watchdog recovers into a failure screen [crates/jcode-tui/src/tui/app/onboarding_flow_control.rs:21-28]().

Sources: [crates/jcode-tui/src/tui/app/onboarding_flow.rs:24-28](), [crates/jcode-tui/src/tui/app/onboarding_flow_control.rs:21-28]()

## 5. UI Rendering and Components

The onboarding UI is rendered in the chat area when `App::onboarding_flow_active()` is true, using custom components [crates/jcode-tui/src/tui/ui_onboarding.rs:1-10]().

### UI Elements
*   **Lozenge Pills**: Capsules created using `◖` and `◗` (or `▐` and `▌` as fallback via `rounded_pill_caps_supported()`) [crates/jcode-tui/src/tui/ui_onboarding.rs:44-117]().
*   **Yes/No Selectors**: Used for simple binary choices (`yes_no_pill_line`) [crates/jcode-tui/src/tui/ui_onboarding.rs:120-126]().
*   **Import Summary Pills**: A multi-way selector for `Continue`, `Import less`, and `Telemetry` [crates/jcode-tui/src/tui/ui_onboarding.rs:138-156]().
*   **Esc Hint**: A universal "Esc to skip onboarding" message is appended via `push_esc_skip_hint` [crates/jcode-tui/src/tui/ui_onboarding.rs:28-37]().

Sources: [crates/jcode-tui/src/tui/ui_onboarding.rs:1-163]()

## 6. Testing, Golden Snapshots, Eval and Simulator

The onboarding flow is heavily tested using golden snapshots (`onboarding_golden.rs`), an offline efficiency evaluator (`onboarding_eval.rs`), and an interactive simulator (`onboarding_sim.rs`) [crates/jcode-tui/src/tui/app/tests/onboarding_golden.rs:1-15]() [crates/jcode-tui/src/tui/app/tests/onboarding_eval.rs:1-22]() [crates/jcode-tui/src/tui/app/onboarding_sim.rs:1-20]().

### Test Harness Architecture
*   **Golden Tests**: Renders every phase to an offscreen `TestBackend` and serializes text/SVG [crates/jcode-tui/src/tui/app/tests/onboarding_golden.rs:20-48]().
*   **Evaluator**: Classifies screen surfaces via `classify_phase_surface` and runs static flow graph counts [crates/jcode-tui/src/tui/app/tests/onboarding_eval.rs:41-65]().
*   **Simulator**: Triggered via `Alt+5` (reset) or `Cmd+5` (toggle) in `App` to rehearse first-run paths without altering real credentials [crates/jcode-tui/src/tui/app/onboarding_sim.rs:32-75]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Sim["App::start_onboarding_simulator"]
        Golden["render_onboarding_text"]
        Eval["classify_phase_surface"]
    end

    Sim -->|"Toggles Sim Mode"| Phase["OnboardingPhase"]
    Golden -->|"Draws to TestBackend"| Snapshot["SVG / Text Snapshot"]
    Eval -->|"Inspects Phase Surface"| Scorecard["Efficiency Scorecard"]
```
Sources: [crates/jcode-tui/src/tui/app/tests/onboarding_golden.rs:20-48](), [crates/jcode-tui/src/tui/app/tests/onboarding_eval.rs:41-65](), [crates/jcode-tui/src/tui/app/onboarding_sim.rs:32-75]()

---

# Page: Theming and Color System

# Theming and Color System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/perf.rs](crates/jcode-app-core/src/perf.rs)
- [crates/jcode-base/src/skill/invocation.rs](crates/jcode-base/src/skill/invocation.rs)
- [crates/jcode-tui-style/src/color.rs](crates/jcode-tui-style/src/color.rs)
- [crates/jcode-tui-style/src/harmony.rs](crates/jcode-tui-style/src/harmony.rs)
- [crates/jcode-tui-style/src/harmony/generate.rs](crates/jcode-tui-style/src/harmony/generate.rs)
- [crates/jcode-tui-style/src/harmony/graph.rs](crates/jcode-tui-style/src/harmony/graph.rs)
- [crates/jcode-tui-style/src/harmony/measured.rs](crates/jcode-tui-style/src/harmony/measured.rs)
- [crates/jcode-tui-style/src/lib.rs](crates/jcode-tui-style/src/lib.rs)
- [crates/jcode-tui-style/src/palette.rs](crates/jcode-tui-style/src/palette.rs)
- [crates/jcode-tui-style/src/palette_literals.rs](crates/jcode-tui-style/src/palette_literals.rs)
- [crates/jcode-tui-style/src/theme.rs](crates/jcode-tui-style/src/theme.rs)
- [crates/jcode-tui-style/src/theme_mode.rs](crates/jcode-tui-style/src/theme_mode.rs)
- [crates/jcode-tui-workspace/src/color_support.rs](crates/jcode-tui-workspace/src/color_support.rs)
- [crates/jcode-tui/src/tui/app/commands_colors.rs](crates/jcode-tui/src/tui/app/commands_colors.rs)
- [crates/jcode-tui/src/tui/app/tests/spinner_slash_commands.rs](crates/jcode-tui/src/tui/app/tests/spinner_slash_commands.rs)
- [crates/jcode-tui/src/tui/theme_detect.rs](crates/jcode-tui/src/tui/theme_detect.rs)
- [crates/jcode-tui/src/tui/ui_animations.rs](crates/jcode-tui/src/tui/ui_animations.rs)
- [crates/jcode-tui/src/tui/ui_tests/palette_topology.rs](crates/jcode-tui/src/tui/ui_tests/palette_topology.rs)
- [crates/jcode-tui/tests/glyph_safe_wire.rs](crates/jcode-tui/tests/glyph_safe_wire.rs)
- [docs/TUI_COLOR_CONFIGURATION.md](docs/TUI_COLOR_CONFIGURATION.md)
- [scripts/verify_light_theme.py](scripts/verify_light_theme.py)

</details>



This page documents the architecture of the `jcode` terminal user interface (TUI) color and theming subsystem, located primarily in the `jcode-tui-style` crate (`crates/jcode-tui-style/`) and integrated within the TUI execution path (`crates/jcode-tui/`). Topics include semantic role configuration, perceptual color support detection, Oklab-based palette harmony scoring and generation, light-theme adaptation, and the `/colors` slash command interface.

---

## 1. Semantic Roles and Palette Configuration

Rather than distributing raw `rgb(...)` color literals directly across every widget component, the TUI maps UI styling through named semantic roles defined in `crates/jcode-tui-style/src/palette.rs` [crates/jcode-tui-style/src/palette.rs:1-15]().

### Semantic Role Definitions
The `Role` enum enumerates approximately 22 semantic slots representing distinct functional elements in the TUI (e.g., user prompt accents, assistant output, tool rows, status indicators, file links, and UI borders) [crates/jcode-tui-style/src/palette.rs:35-80](). Every role maintains a built-in default RGB value mirroring `jcode`'s historical hard-coded palette [crates/jcode-tui-style/src/palette.rs:147-173](). 

The complete array of supported roles is exposed via `ALL_ROLES` [crates/jcode-tui-style/src/palette.rs:84-107](), allowing automated configuration routines and harmony scorers to cover newly introduced roles without manual inspection.

### Configuration via TOML
Users can override any semantic role by modifying `~/.jcode/config.toml` under the `[display.colors]` section [crates/jcode-tui-style/src/palette.rs:17-24]():

```toml
[display.colors]
user = "#8ab4f8"
ai = "#81c784"
accent = "#ba8bff"
error = "#ff6464"
```

### Frame-Buffer Substitution Architecture
To avoid modifying hundreds of individual widget call sites, color substitution occurs at a single choke point: directly on energy-efficient frame buffer adaptation during the draw cycle via `adapt_buffer_for_display` [crates/jcode-tui-style/src/palette.rs:9-15](). Unconfigured default roles are replaced by user overrides, while ad hoc literals without semantic roles remain untouched.

```mermaid
flowchart TD
    Widgets["Widgets & rgb() literals"] --> FrameBuffer["ratatui::buffer::Buffer"]
    FrameBuffer --> AdaptBuffer["jcode_tui_style::theme_mode::adapt_buffer_for_display"]
    AdaptBuffer --> PaletteLookup["jcode_tui_style::palette::role_color"]
    PaletteLookup --> Terminal["Terminal SGR Output"]
```
*Sources: `crates/jcode-tui-style/src/palette.rs:1-25`*, `crates/jcode-tui-style/src/theme_mode.rs:1-14`, `docs/TUI_COLOR_CONFIGURATION.md:43-60`

---

## 2. Color Support Detection and Terminal Quirks

The `jcode-tui-style::color` module evaluates terminal capabilities at runtime to select between 24-bit TrueColor and 256-color indexed modes [crates/jcode-tui-style/src/color.rs:8-134]().

### Capability Detection
The `color_capability()` function checks environment variables (`COLORTERM`, `TERM_PROGRAM`, `TERM`, and platform-specific resource indicators like `GHOSTTY_RESOURCES_DIR` or `WEZTERM_PANE`) to establish whether `ColorCapability::TrueColor` or `ColorCapability::Color256` is supported [crates/jcode-tui-style/src/color.rs:23-134](). Tests can bypass host detection using `pin_truecolor_for_tests()` [crates/jcode-tui-style/src/color.rs:30-41]().

### Fragile Glyph Cache Mitigation
Certain terminal emulators (specifically the macOS integrated terminal in VS Code and Apple Terminal under macOS) suffer from GPU glyph atlas corruption under heavy per-cell truecolor and redraw churn [crates/jcode-tui-style/src/color.rs:59-81](). When continuous color animations (such as rainbow prompts or pulsing tool rows) emit an unbounded stream of distinct 24-bit color variants, these terminal glyph caches overflow and render letters as box glyphs (Issue #330) [crates/jcode-tui-style/src/color.rs:43-55]().

The `fragile_glyph_cache_terminal()` check automatically downgrades `TrueColor` to `Color256` on these terminals, bounding the distinct color space to keep the atlas stable while preserving animations [crates/jcode-tui-style/src/color.rs:59-92](). This behavior can be overridden explicitly via the `JCODE_GLYPH_SAFE_MODE=on|off` environment variable [crates/jcode-tui-style/src/color.rs:57-66]().

```mermaid
flowchart TD
    A["detect_color_capability"] --> B{"Raw Capability == TrueColor?"}
    B -- Yes --> C{"fragile_glyph_cache_terminal()?"}
    C -- Yes --> D["Downgrade to Color256 (Issue #330)"]
    C -- No --> E["Retain TrueColor"]
    B -- No --> F["Return Color256 / Indexed"]
```
*Sources: `crates/jcode-tui-style/src/color.rs:23-92`*

---

## 3. Objective Palette Harmony and Seed Generation

The `jcode-tui-style::harmony` module assesses palettes objectively rather than relying solely on subjective evaluation [crates/jcode-tui-style/src/harmony.rs:1-27]().

### The Oklab Perceptual Space
All mathematical evaluations are performed in Björn Ottosson's Oklab perceptual color space (`Oklab`), where perceived lightness (`l`) and opponent axes (`a`, `b`) correlate directly with human vision [crates/jcode-tui-style/src/harmony.rs:38-81]().

### Harmony Criteria
A `HarmonyReport` grades a palette from 0 to 100 across five weighted criteria [crates/jcode-tui-style/src/harmony.rs:10-25,150-176]():
1. **Readability**: APCA-style lightness contrast of foreground roles against the terminal background [crates/jcode-tui-style/src/harmony.rs:10-14]().
2. **Distinctness**: Minimum perceptual distance between roles that must be differentiated at a glance (e.g., `success`/`error`, `user`/`ai`) [crates/jcode-tui-style/src/harmony.rs:15-18]().
3. **Hue Harmony**: Alignment with recognized color-theory relationships (analogous, complementary, triadic, split-complementary) [crates/jcode-tui-style/src/harmony.rs:18-21]().
4. **Chroma Coherence**: Saturation consistency across the palette [crates/jcode-tui-style/src/harmony.rs:21-22]().
5. **Colorblind Safety**: Distinctness verified under simulated deuteranopia and protanopia [crates/jcode-tui-style/src/harmony.rs:23-25]().

### Seed Palette Generation
Using `generate_from_seed()`, users can derive an entire balanced 22-role palette from a single seed color and background reference [crates/jcode-tui-style/src/harmony/generate.rs:31-32](). The generator places semantic roles along the hue wheel while clamping chroma and enforcing strict lightness boundaries to maintain readability [crates/jcode-tui-style/src/harmony/generate.rs:31-137]().

```mermaid
flowchart LR
    A["Seed Color + Background"] --> B["Oklab Conversion"]
    B --> C["Chroma & Hue Extraction"]
    C --> D["generate_from_seed"]
    D --> E["Role Placement & Clamping"]
    E --> F["Generated Harmonious Palette"]
```
*Sources: `crates/jcode-tui-style/src/harmony/generate.rs:31-137`*

---

## 4. Light Theme Verification and Buffer Adaptation

To support light terminal backgrounds without maintaining a separate hard-coded light palette, `jcode` dynamically adapts buffers at render time when `ThemeMode::Light` is active [crates/jcode-tui-style/src/theme_mode.rs:1-31]().

### Luminance Inversion and Contrast Repair
When running in light mode, `adapt_color_for_theme()` performs a hue-preserving luminance inversion (`1.0 - l`) [crates/jcode-tui-style/src/theme_mode.rs:64-76,179-185](). To prevent muted dark-mode text from washing out into illegible gray on light backgrounds, `readable_light_foreground()` applies an enhanced **7:1 contrast target** against the calculated surface background (`LIGHT_SURFACE = (224, 224, 224)`) [crates/jcode-tui-style/src/theme_mode.rs:108-168]().

### End-to-End Light Theme Verification
Light theme detection and adaptation are tested via automated integration scripts (`scripts/verify_light_theme.py`) [scripts/verify_light_theme.py:1-155](). The script spawns the TUI inside a pseudo-terminal (PTY), replies to OSC 10/11 color queries with light/dark background signals, captures output SGR escape sequences, and validates that light backgrounds trigger proper dark-text contrast adjustments [scripts/verify_light_theme.py:29-152]().

```mermaid
flowchart TD
    NaturalTheme["User Theme Preference / Auto"] --> InitThemeMode["jcode_tui::theme_detect::init_theme_mode"]
    InitThemeMode --> DetectTerminalTheme["jcode_tui::theme_detect::detect_terminal_theme"]
    DetectTerminalTheme --> SetThemeMode["jcode_tui_style::set_theme_mode"]
    SetThemeMode --> AdaptBufferForTheme["jcode_tui_style::theme_mode::adapt_buffer_for_theme"]
    AdaptBufferForTheme --> LightContrast["readable_light_foreground() (7:1 Contrast)"]
```
*Sources: `crates/jcode-tui/src/tui/theme_detect.rs:59-67`*, `crates/jcode-tui-style/src/theme_mode.rs:64-168`

---

## 5. Slash Commands and Runtime Inspection

The `/colors` slash command family allows users to inspect, modify, and test color configurations interactively within the TUI [docs/TUI_COLOR_CONFIGURATION.md:34-42]().

| Command | Effect |
| --- | --- |
| `/colors` | List every configurable semantic role and its current value [docs/TUI_COLOR_CONFIGURATION.md:36]() |
| `/colors <role> <#rrggbb>` | Set a specific role override and save it to `config.toml` [docs/TUI_COLOR_CONFIGURATION.md:37]() |
| `/colors generate <#rrggbb>` | Derive a complete harmonious palette from a seed color [docs/TUI_COLOR_CONFIGURATION.md:38]() |
| `/colors harmony` | Score the active palette and report specific usability fixes [docs/TUI_COLOR_CONFIGURATION.md:39]() |
| `/colors export` | Print the current palette as TOML configuration [docs/TUI_COLOR_CONFIGURATION.md:40]() |
| `/colors reset [role]` | Reset a specific role or all overrides to built-in defaults [docs/TUI_COLOR_CONFIGURATION.md:41]() |

Changes applied via `/colors` take effect immediately without requiring a session restart [docs/TUI_COLOR_CONFIGURATION.md:31-32]().

---
*Sources: `crates/jcode-tui-style/src/palette.rs`*, `crates/jcode-tui-style/src/harmony.rs`, `crates/jcode-tui-style/src/theme_mode.rs`, `docs/TUI_COLOR_CONFIGURATION.md`

---

# Page: LLM Providers

# LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent/provider.rs](crates/jcode-app-core/src/agent/provider.rs)
- [crates/jcode-app-core/src/server/provider_control.rs](crates/jcode-app-core/src/server/provider_control.rs)
- [crates/jcode-app-core/src/server/provider_control_tests.rs](crates/jcode-app-core/src/server/provider_control_tests.rs)
- [crates/jcode-app-core/src/server/turn_failover.rs](crates/jcode-app-core/src/server/turn_failover.rs)
- [crates/jcode-app-core/src/tool/inflight.rs](crates/jcode-app-core/src/tool/inflight.rs)
- [crates/jcode-base/src/auth/lifecycle.rs](crates/jcode-base/src/auth/lifecycle.rs)
- [crates/jcode-base/src/auth/test_sandbox.rs](crates/jcode-base/src/auth/test_sandbox.rs)
- [crates/jcode-base/src/provider/activation.rs](crates/jcode-base/src/provider/activation.rs)
- [crates/jcode-base/src/provider/anthropic.rs](crates/jcode-base/src/provider/anthropic.rs)
- [crates/jcode-base/src/provider/failover.rs](crates/jcode-base/src/provider/failover.rs)
- [crates/jcode-base/src/provider/mod.rs](crates/jcode-base/src/provider/mod.rs)
- [crates/jcode-base/src/provider/model_catalog_service.rs](crates/jcode-base/src/provider/model_catalog_service.rs)
- [crates/jcode-base/src/provider/models.rs](crates/jcode-base/src/provider/models.rs)
- [crates/jcode-base/src/provider/models_catalog.rs](crates/jcode-base/src/provider/models_catalog.rs)
- [crates/jcode-base/src/provider/openai.rs](crates/jcode-base/src/provider/openai.rs)
- [crates/jcode-base/src/provider/selection.rs](crates/jcode-base/src/provider/selection.rs)
- [crates/jcode-base/src/provider/startup.rs](crates/jcode-base/src/provider/startup.rs)
- [crates/jcode-base/src/provider/tests.rs](crates/jcode-base/src/provider/tests.rs)
- [crates/jcode-base/src/provider/tests/auth_refresh.rs](crates/jcode-base/src/provider/tests/auth_refresh.rs)
- [crates/jcode-base/src/provider/tests/fallback_failover.rs](crates/jcode-base/src/provider/tests/fallback_failover.rs)
- [crates/jcode-base/src/provider/tests/model_resolution.rs](crates/jcode-base/src/provider/tests/model_resolution.rs)
- [crates/jcode-provider-anthropic-runtime/src/anthropic_tests.rs](crates/jcode-provider-anthropic-runtime/src/anthropic_tests.rs)
- [crates/jcode-provider-anthropic-runtime/src/anthropic_tests/reasoning_tests.rs](crates/jcode-provider-anthropic-runtime/src/anthropic_tests/reasoning_tests.rs)
- [crates/jcode-provider-anthropic-runtime/src/lib.rs](crates/jcode-provider-anthropic-runtime/src/lib.rs)
- [crates/jcode-provider-anthropic-runtime/src/reasoning_request.rs](crates/jcode-provider-anthropic-runtime/src/reasoning_request.rs)
- [crates/jcode-provider-anthropic/src/duplicate_tool_result_tests.rs](crates/jcode-provider-anthropic/src/duplicate_tool_result_tests.rs)
- [crates/jcode-provider-anthropic/src/lib.rs](crates/jcode-provider-anthropic/src/lib.rs)
- [crates/jcode-provider-anthropic/src/oauth_tool_schema_tests.rs](crates/jcode-provider-anthropic/src/oauth_tool_schema_tests.rs)
- [crates/jcode-provider-anthropic/src/trailing_assistant_repair_tests.rs](crates/jcode-provider-anthropic/src/trailing_assistant_repair_tests.rs)
- [crates/jcode-provider-anthropic/src/wedge_fixture_check.rs](crates/jcode-provider-anthropic/src/wedge_fixture_check.rs)
- [crates/jcode-provider-core/src/anthropic.rs](crates/jcode-provider-core/src/anthropic.rs)
- [crates/jcode-provider-core/src/lib.rs](crates/jcode-provider-core/src/lib.rs)
- [crates/jcode-provider-core/src/models.rs](crates/jcode-provider-core/src/models.rs)
- [crates/jcode-provider-core/src/pricing.rs](crates/jcode-provider-core/src/pricing.rs)
- [crates/jcode-provider-core/src/selection.rs](crates/jcode-provider-core/src/selection.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests/responses_input.rs](crates/jcode-provider-openai-runtime/src/openai_tests/responses_input.rs)
- [crates/jcode-tui/src/tui/app/auth.rs](crates/jcode-tui/src/tui/app/auth.rs)
- [src/cli/acp/session_configuration.rs](src/cli/acp/session_configuration.rs)

</details>



The `jcode` system utilizes a polymorphic provider architecture to interface with various Large Language Model (LLM) backends. This design allows the agent to switch between models, handle API-specific optimizations (like prompt caching and reasoning tokens), and implement robust failover logic across different service tiers and vendors.

### The Provider Trait

At the core of the provider system is the `Provider` trait [crates/jcode-provider-core/src/lib.rs:80-82](). It defines a standard asynchronous interface for sending messages and receiving streaming responses.

| Method | Description |
| :--- | :--- |
| `complete` | Sends messages and tools to the LLM for a streaming response [crates/jcode-provider-core/src/lib.rs:96-102](). |
| `complete_split` | An optimized version that separates static and dynamic system prompts for better caching [crates/jcode-provider-core/src/lib.rs:105-116](). |
| `name` | Returns the stable, machine-facing identifier (e.g., `"openrouter"`, `"claude"`) [crates/jcode-provider-core/src/lib.rs:125-125](). |
| `display_name` | Returns the human-facing label for the current runtime selection [crates/jcode-provider-core/src/lib.rs:134-136](). |

For details on trait implementation, activation, and failover orchestration, see [Provider Trait, Selection and Failover](#4.1).

**Sources:** [crates/jcode-provider-core/src/lib.rs:80-136]()

### Provider Orchestration and Multi-Provider Selection

The system manages multiple accounts and backends through the `MultiProvider` struct [crates/jcode-base/src/provider/mod.rs:23-23](). This layer handles:

*   **Failover Logic**: Automatically switching to a secondary provider or route if the primary encounters rate limits or transient errors [crates/jcode-provider-core/src/failover.rs:36-39]().
*   **Account Rotation**: Cycling through multiple credentials for the same service to maximize effective rate limits via `account_usage_probe` and failover hooks [crates/jcode-base/src/provider/mod.rs:39-42]().
*   **Failover Classification**: The `FailoverDecision` enum and helper utilities identify retryable vs. fatal categories [crates/jcode-provider-core/src/lib.rs:36-39]().
*   **Active Provider Handle**: A process-wide `ACTIVE_PROVIDER` handle enables background subsystems like the memory sidecar to execute cheap model calls [crates/jcode-base/src/provider/mod.rs:98-98]().

**Sources:** [crates/jcode-base/src/provider/mod.rs:23-42](), [crates/jcode-base/src/provider/mod.rs:98-141](), [crates/jcode-provider-core/src/failover.rs:36-39]()

### Supported Backends

The codebase delegates concrete runtimes to dedicated crates while maintaining a unified interface via external registration [crates/jcode-base/src/provider/mod.rs:4-26]():

*   **Anthropic and Claude**: Direct integration via `jcode-provider-anthropic-runtime` supporting the Messages API, OAuth subscription attribution, tool schema remapping, and prompt caching [crates/jcode-provider-anthropic-runtime/src/lib.rs:1-6]().
*   **OpenAI, Copilot, and OpenRouter**: OpenAI runtime features streaming, persistent WebSocket prewarming, and native compaction; Copilot and OpenRouter provide broad multi-model routing and catalog merging [crates/jcode-base/src/provider/mod.rs:13-26]().
*   **Gemini, Cursor, Antigravity, Grok, Bedrock, and Azure**: Additional specialized provider runtimes handling vendor-specific auth, transport quirks, and schema dialects [crates/jcode-base/src/provider/mod.rs:6-19]().

**Sources:** [crates/jcode-base/src/provider/mod.rs:4-26](), [crates/jcode-provider-anthropic-runtime/src/lib.rs:1-6]()

### Model Catalog, Pricing, and Usage Tracking

The provider subsystem manages model metadata, pricing tables, and consumption monitoring across backends:

*   **Model Catalogs**: Unified metadata registries defining context windows, pricing sources, and capability modes [crates/jcode-provider-core/src/models.rs:130-133]().
*   **Pricing & Usage**: Real-time utilization fetching, quota exhaustion detection, reset hints, and pricing calculations via provider modules [crates/jcode-provider-core/src/pricing.rs:12-15]().
*   **Provider Doctor**: End-to-end provider live probes and auth tests provided by diagnostics modules [crates/jcode-base/src/provider/mod.rs:12-12]().

For detailed breakdowns, consult the child pages covering individual backends, pricing catalogs, and provider diagnostics.

**Sources:** [crates/jcode-provider-core/src/models.rs:130-133](), [crates/jcode-provider-core/src/pricing.rs:12-15]()

### Architecture Overview

The following diagrams illustrate how the system interacts with diverse LLM backends and manages metadata.

**LLM Provider Interaction Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["MultiProvider"] --> B["Provider::complete_split"]
        B --> C["AnthropicProvider"]
        B --> D["OpenAIProvider"]
        B --> E["OpenRouterProvider"]
    end

    subgraph "Natural Language Space"
        C --> F["Anthropic Messages API"]
        D --> G["OpenAI Platform API"]
        H["200+ Catalog Models"] <--> E
    end

    style A stroke-dasharray: 5 5
```
**Sources:** [crates/jcode-provider-core/src/lib.rs:96-116](), [crates/jcode-base/src/provider/mod.rs:23-26]()

**Provider Data and Metadata Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        P["Provider Trait"] -- "yields" --> M["ModelRoute"]
        MP["MultiProvider"] -- "manages" --> AS["account_usage_probe"]
        MP -- "refreshes" --> MC["ModelCatalogRefreshSummary"]
    end

    subgraph "Natural Language Space"
        AS -- "displays" --> TUI["Usage Bar TUI Header"]
        M -- "populates" --> PICKER["Model Picker UI"]
    end
```
**Sources:** [crates/jcode-provider-core/src/lib.rs:80-136](), [crates/jcode-provider-core/src/catalog_refresh.rs:1-10]()

---

## Child Pages

*   **[Provider Trait, Selection and Failover](#4.1)**
    Covers the `Provider` trait and `jcode-provider-core`, provider startup/activation, model resolution, failover decisions, account rotation, and external provider runtime registration.
*   **[Anthropic and Claude Providers](#4.2)**
    Details `jcode-provider-anthropic(-runtime)`, direct API usage, the Claude Code OAuth contract, tool schema remapping, prompt caching strategy, reasoning requests, and pricing.
*   **[OpenAI, Copilot and OpenRouter Providers](#4.3)**
    Explains the OpenAI runtime (streaming, persistent WebSocket prewarm, ChatGPT web, native compaction), the Copilot runtime, OpenRouter routing/catalog merge, and Ollama context handling.
*   **[Gemini, Cursor, Antigravity, Grok, Bedrock and Azure](#4.4)**
    Covers remaining provider runtimes: Gemini/Code Assist, Antigravity, Cursor agent transport, Grok build, AWS Bedrock, Azure Entra auth, and schema-dialect quirk handling.
*   **[Model Catalog, Pricing and Usage Tracking](#4.5)**
    Overview of `provider_catalog`, `subscription_catalog`, and `jcode-provider-metadata`, catalog routes and scheduler, pricing tables, usage fetching and caching, quota exhaustion, and reset hints.
*   **[Provider Doctor and Live Probes](#4.6)**
    Covers `jcode-provider-doctor`: end-to-end provider probes, live tests, auth-test CLI coverage, context window matrix, and the provider doctor CLI report.

**Sources:** [crates/jcode-base/src/provider/mod.rs:1-36](), [crates/jcode-provider-core/src/lib.rs:1-20]()

---

# Page: Provider Trait, Selection and Failover

# Provider Trait, Selection and Failover

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent/provider.rs](crates/jcode-app-core/src/agent/provider.rs)
- [crates/jcode-app-core/src/server/provider_control.rs](crates/jcode-app-core/src/server/provider_control.rs)
- [crates/jcode-app-core/src/server/provider_control_tests.rs](crates/jcode-app-core/src/server/provider_control_tests.rs)
- [crates/jcode-app-core/src/server/turn_failover.rs](crates/jcode-app-core/src/server/turn_failover.rs)
- [crates/jcode-app-core/src/tool/inflight.rs](crates/jcode-app-core/src/tool/inflight.rs)
- [crates/jcode-base/src/auth/lifecycle.rs](crates/jcode-base/src/auth/lifecycle.rs)
- [crates/jcode-base/src/auth/test_sandbox.rs](crates/jcode-base/src/auth/test_sandbox.rs)
- [crates/jcode-base/src/provider/activation.rs](crates/jcode-base/src/provider/activation.rs)
- [crates/jcode-base/src/provider/anthropic.rs](crates/jcode-base/src/provider/anthropic.rs)
- [crates/jcode-base/src/provider/failover.rs](crates/jcode-base/src/provider/failover.rs)
- [crates/jcode-base/src/provider/mod.rs](crates/jcode-base/src/provider/mod.rs)
- [crates/jcode-base/src/provider/model_catalog_service.rs](crates/jcode-base/src/provider/model_catalog_service.rs)
- [crates/jcode-base/src/provider/models.rs](crates/jcode-base/src/provider/models.rs)
- [crates/jcode-base/src/provider/models_catalog.rs](crates/jcode-base/src/provider/models_catalog.rs)
- [crates/jcode-base/src/provider/openai.rs](crates/jcode-base/src/provider/openai.rs)
- [crates/jcode-base/src/provider/selection.rs](crates/jcode-base/src/provider/selection.rs)
- [crates/jcode-base/src/provider/startup.rs](crates/jcode-base/src/provider/startup.rs)
- [crates/jcode-base/src/provider/tests.rs](crates/jcode-base/src/provider/tests.rs)
- [crates/jcode-base/src/provider/tests/auth_refresh.rs](crates/jcode-base/src/provider/tests/auth_refresh.rs)
- [crates/jcode-base/src/provider/tests/fallback_failover.rs](crates/jcode-base/src/provider/tests/fallback_failover.rs)
- [crates/jcode-base/src/provider/tests/model_resolution.rs](crates/jcode-base/src/provider/tests/model_resolution.rs)
- [crates/jcode-provider-anthropic-runtime/src/anthropic_tests.rs](crates/jcode-provider-anthropic-runtime/src/anthropic_tests.rs)
- [crates/jcode-provider-anthropic-runtime/src/anthropic_tests/reasoning_tests.rs](crates/jcode-provider-anthropic-runtime/src/anthropic_tests/reasoning_tests.rs)
- [crates/jcode-provider-anthropic-runtime/src/lib.rs](crates/jcode-provider-anthropic-runtime/src/lib.rs)
- [crates/jcode-provider-anthropic-runtime/src/reasoning_request.rs](crates/jcode-provider-anthropic-runtime/src/reasoning_request.rs)
- [crates/jcode-provider-anthropic/src/duplicate_tool_result_tests.rs](crates/jcode-provider-anthropic/src/duplicate_tool_result_tests.rs)
- [crates/jcode-provider-anthropic/src/lib.rs](crates/jcode-provider-anthropic/src/lib.rs)
- [crates/jcode-provider-anthropic/src/oauth_tool_schema_tests.rs](crates/jcode-provider-anthropic/src/oauth_tool_schema_tests.rs)
- [crates/jcode-provider-anthropic/src/trailing_assistant_repair_tests.rs](crates/jcode-provider-anthropic/src/trailing_assistant_repair_tests.rs)
- [crates/jcode-provider-anthropic/src/wedge_fixture_check.rs](crates/jcode-provider-anthropic/src/wedge_fixture_check.rs)
- [crates/jcode-provider-core/Cargo.toml](crates/jcode-provider-core/Cargo.toml)
- [crates/jcode-provider-core/src/anthropic.rs](crates/jcode-provider-core/src/anthropic.rs)
- [crates/jcode-provider-core/src/lib.rs](crates/jcode-provider-core/src/lib.rs)
- [crates/jcode-provider-core/src/models.rs](crates/jcode-provider-core/src/models.rs)
- [crates/jcode-provider-core/src/pricing.rs](crates/jcode-provider-core/src/pricing.rs)
- [crates/jcode-provider-core/src/request_compression.rs](crates/jcode-provider-core/src/request_compression.rs)
- [crates/jcode-provider-core/src/request_compression_tests.rs](crates/jcode-provider-core/src/request_compression_tests.rs)
- [crates/jcode-provider-core/src/selection.rs](crates/jcode-provider-core/src/selection.rs)
- [crates/jcode-provider-core/src/ws_deflate.rs](crates/jcode-provider-core/src/ws_deflate.rs)
- [crates/jcode-provider-core/src/ws_deflate_tests.rs](crates/jcode-provider-core/src/ws_deflate_tests.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests/responses_input.rs](crates/jcode-provider-openai-runtime/src/openai_tests/responses_input.rs)
- [crates/jcode-provider-openai-runtime/src/openai_ws_connect.rs](crates/jcode-provider-openai-runtime/src/openai_ws_connect.rs)
- [crates/jcode-tui/src/tui/app/auth.rs](crates/jcode-tui/src/tui/app/auth.rs)
- [src/cli/acp/session_configuration.rs](src/cli/acp/session_configuration.rs)

</details>



This page documents section 4.1 of the `jcode` technical wiki. It covers the asynchronous `Provider` trait defined in `jcode-provider-core`, the `MultiProvider` orchestration container in `jcode-base`, model resolution, error classification, failover decisions, account rotation, and external provider runtime registration.

---

## 1. The Provider Trait and Core Subsystem

The `Provider` trait defines the standard interface for all LLM backends in `jcode`. It supports streaming responses, split system prompts for optimized caching, session affinity, and model metadata inspection [crates/jcode-provider-core/src/lib.rs:80-162]().

### Key Methods

| Method | Description | Source Reference |
| :--- | :--- | :--- |
| `set_session_id` | Binds requests to a stable application session for provider-side affinity. | [crates/jcode-provider-core/src/lib.rs:83-86]() |
| `prewarm` | Optional hook to prepare provider-specific request state before foreground completion. | [crates/jcode-provider-core/src/lib.rs:88-92]() |
| `complete` | Primary method to send `Message`s and `ToolDefinition`s to get an `EventStream`. | [crates/jcode-provider-core/src/lib.rs:94-102]() |
| `complete_split` | Optimized completion separating `system_static` (cached) from `system_dynamic` (volatile) content. | [crates/jcode-provider-core/src/lib.rs:104-116]() |
| `name` / `display_name` | Returns stable machine identifiers vs. human-facing labels for the current runtime. | [crates/jcode-provider-core/src/lib.rs:118-136]() |
| `model` | Gets the active model identifier. | [crates/jcode-provider-core/src/lib.rs:149-152]() |
| `active_auth_method_label` | Human-readable description of the resolved authentication method (e.g., OAuth vs API key). | [crates/jcode-provider-core/src/lib.rs:159-162]() |

**Sources:** [crates/jcode-provider-core/src/lib.rs:80-162](), [crates/jcode-base/src/provider/mod.rs:83-93]().

### Provider Request Pipeline

```mermaid
graph TD
    subgraph "ProviderTraitInterface"
        A["complete_split"] --> B{"HasDynamicSystem?"}
        B -- "Yes" --> C["messages_with_dynamic_system_context"]
        B -- "No" --> D["UseStaticOnly"]
        C --> E["completeImplementation"]
        D --> E
    end

    subgraph "ImplementationRuntime"
        E --> F["AnthropicProvider / OpenAIProvider"]
        F --> G["StreamResponse"]
    end

    G --> K["ReturnEventStream"]
```
**Sources:** [crates/jcode-provider-core/src/lib.rs:80-116](), [crates/jcode-base/src/provider/mod.rs:1-31]().

---

## 2. MultiProvider, Model Resolution and Selection

The `MultiProvider` struct manages multiple backends, handles model resolution, and orchestrates requests across providers [crates/jcode-base/src/provider/mod.rs:20]().

### Model Resolution and Prefixes
`MultiProvider` and `jcode-provider-core` resolve models using explicit prefixes or fallback search sequences [crates/jcode-provider-core/src/selection.rs:59-64](). For instance, `provider_for_model` inspects model strings like `claude-sonnet-4-6` or `gpt-5.2-codex` and maps them to their respective provider keys (`"claude"`, `"openai"`, `"gemini"`, `"bedrock"`, `"openrouter"`) [crates/jcode-base/src/provider/tests/model_resolution.rs:1-55](). Furthermore, `provider_for_model_with_hint` handles provider hints during model resolution [crates/jcode-provider-core/src/models.rs:190]().

**Sources:** [crates/jcode-base/src/provider/tests/model_resolution.rs:1-122](), [crates/jcode-provider-core/src/selection.rs:59-64](), [crates/jcode-provider-core/src/models.rs:190]().

---

## 3. Failover Decisions and Account Rotation

When requests fail, `jcode` classifies errors to determine whether to retry, rotate accounts, or fail over to another provider.

### FailoverDecision Classification
Errors are analyzed via `classify_failover_error_message` into distinct categories [crates/jcode-provider-core/src/failover.rs](), [crates/jcode-provider-core/src/lib.rs:36-39]():
1. **Transient**: Network hiccups, DNS failures, or transport errors identified by `is_transient_transport_error` [crates/jcode-provider-core/src/transport.rs:22]().
2. **Quota Exhausted**: HTTP 429 status or usage limit triggers account rotation or fallback routing.
3. **Fatal**: Auth failures or invalid parameters requiring user intervention via `ProviderFailoverPrompt` [crates/jcode-provider-core/src/lib.rs:77]().

### Account Rotation
`MultiProvider` supports account rotation within a provider family using `account_usage_probe` and active account checks [crates/jcode-base/src/provider/mod.rs:39-42](). If an active account reaches its quota limit, the orchestrator rotates to an alternative authenticated account using fallback pick helpers like `pick_next_fallback_route` [crates/jcode-provider-core/src/fallback_pick.rs](), [crates/jcode-provider-core/src/lib.rs:72-76]().

**Sources:** [crates/jcode-provider-core/src/lib.rs:36-76](), [crates/jcode-base/src/provider/mod.rs:39-42]().

### Failover and Account Rotation Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Classify["Error Classification"]
        NL_Fallback["Route Fallback Selection"]
        NL_AccountRotate["Account Pool Rotation"]
    end

    subgraph "CodeEntitySpace"
        CE_Classify["classify_failover_error_message [crates/jcode-provider-core/src/failover.rs]"]
        CE_Fallback["pick_next_fallback_route [crates/jcode-provider-core/src/fallback_pick.rs]"]
        CE_AccountProbe["account_usage_probe [crates/jcode-base/src/provider/account_failover.rs]"]
    end

    NL_Classify --> CE_Classify
    NL_Fallback --> CE_Fallback
    NL_AccountRotate --> CE_AccountProbe
```
**Sources:** [crates/jcode-provider-core/src/failover.rs](), [crates/jcode-provider-core/src/fallback_pick.rs](), [crates/jcode-base/src/provider/account_failover.rs]().

---

## 4. External Provider Runtime Registration and Startup Lifecycle

To keep the core binary modular, concrete provider runtimes are registered dynamically at startup and assigned to process-wide state handles.

### Active Provider Management
The process-wide active provider is stored in `ACTIVE_PROVIDER` [crates/jcode-base/src/provider/mod.rs:98](). Background helpers such as the memory sidecar access this via `active_provider_fork` [crates/jcode-base/src/provider/mod.rs:146-152](), while initialization functions register new implementations via `set_active_provider` [crates/jcode-base/src/provider/mod.rs:137-141]().

### Bedrock Default Model Promotion
For AWS Bedrock, `bedrock_promoted_default` and `new_bedrock_provider` evaluate cached catalogs to promote the newest flagship model over stale placeholder configurations [crates/jcode-base/src/provider/mod.rs:100-132]().

**Sources:** [crates/jcode-base/src/provider/mod.rs:88-153]().

---

## 5. System Architecture Mapping (Natural Language to Code Entity Space)

This diagram maps conceptual architecture terms to their concrete Rust code entities across the provider subsystem.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Trait["Provider Interface"]
        NL_Multi["MultiProvider Orchestration"]
        NL_Failover["Failover Decision Classifier"]
        NL_Route["Model Route Catalog"]
        NL_External["External Provider Runtimes"]
    end

    subgraph "CodeEntitySpace"
        Trait["pub trait Provider [crates/jcode-provider-core/src/lib.rs]"]
        Multi["MultiProvider [crates/jcode-base/src/provider/mod.rs]"]
        FailoverDecision["FailoverDecision [crates/jcode-provider-core/src/failover.rs]"]
        ModelRoute["ModelRoute [crates/jcode-provider-core/src/lib.rs]"]
        AnthropicProvider["AnthropicProvider [crates/jcode-provider-anthropic-runtime/src/lib.rs]"]
        ActiveProvider["ActiveProvider [crates/jcode-provider-core/src/selection.rs]"]
    end

    NL_Trait --> Trait
    NL_Multi --> Multi
    NL_Failover --> FailoverDecision
    NL_Route --> ModelRoute
    NL_External --> AnthropicProvider
    NL_Multi --> ActiveProvider

    Trait -.-> Multi
    Multi -.-> FailoverDecision
    Multi -.-> ModelRoute
```
**Sources:** [crates/jcode-provider-core/src/lib.rs:80-116](), [crates/jcode-base/src/provider/mod.rs:20-30](), [crates/jcode-provider-core/src/selection.rs:59-64](), [crates/jcode-provider-anthropic-runtime/src/lib.rs]().

---

## 6. Auth Refresh and Startup Sequence

When authentication state changes (such as completing an OAuth login flow), the system triggers asynchronous model catalog invalidation and model invariant validation via `validate_catalog_invariants` [crates/jcode-base/src/auth/lifecycle.rs:102-137]().

```mermaid
sequenceDiagram
    participant A as AuthActivationRequest [crates/jcode-base/src/auth/lifecycle.rs]
    participant V as validate_catalog_invariants [crates/jcode-base/src/auth/lifecycle.rs]
    participant P as Provider Implementation

    A->>V: evaluate selected_model and routes
    V-->>A: AuthCatalogInvariantReport
    A->>P: prefetch_models / update active catalog
    P-->>A: Ok
```
**Sources:** [crates/jcode-base/src/auth/lifecycle.rs:7-137]().

---

# Page: Anthropic and Claude Providers

# Anthropic and Claude Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/inflight.rs](crates/jcode-app-core/src/tool/inflight.rs)
- [crates/jcode-base/src/auth/grok_build.rs](crates/jcode-base/src/auth/grok_build.rs)
- [crates/jcode-base/src/auth/mod.rs](crates/jcode-base/src/auth/mod.rs)
- [crates/jcode-base/src/auth/tests.rs](crates/jcode-base/src/auth/tests.rs)
- [crates/jcode-base/src/model_pricing.rs](crates/jcode-base/src/model_pricing.rs)
- [crates/jcode-base/src/provider/anthropic.rs](crates/jcode-base/src/provider/anthropic.rs)
- [crates/jcode-base/src/provider/catalog_routes.rs](crates/jcode-base/src/provider/catalog_routes.rs)
- [crates/jcode-base/src/provider/model_catalog_service.rs](crates/jcode-base/src/provider/model_catalog_service.rs)
- [crates/jcode-base/src/provider/models.rs](crates/jcode-base/src/provider/models.rs)
- [crates/jcode-base/src/provider/models_catalog.rs](crates/jcode-base/src/provider/models_catalog.rs)
- [crates/jcode-base/src/provider/openai.rs](crates/jcode-base/src/provider/openai.rs)
- [crates/jcode-base/src/provider/openrouter.rs](crates/jcode-base/src/provider/openrouter.rs)
- [crates/jcode-base/src/provider/pricing.rs](crates/jcode-base/src/provider/pricing.rs)
- [crates/jcode-provider-anthropic-runtime/src/anthropic_tests.rs](crates/jcode-provider-anthropic-runtime/src/anthropic_tests.rs)
- [crates/jcode-provider-anthropic-runtime/src/anthropic_tests/reasoning_tests.rs](crates/jcode-provider-anthropic-runtime/src/anthropic_tests/reasoning_tests.rs)
- [crates/jcode-provider-anthropic-runtime/src/lib.rs](crates/jcode-provider-anthropic-runtime/src/lib.rs)
- [crates/jcode-provider-anthropic-runtime/src/reasoning_request.rs](crates/jcode-provider-anthropic-runtime/src/reasoning_request.rs)
- [crates/jcode-provider-anthropic/src/duplicate_tool_result_tests.rs](crates/jcode-provider-anthropic/src/duplicate_tool_result_tests.rs)
- [crates/jcode-provider-anthropic/src/lib.rs](crates/jcode-provider-anthropic/src/lib.rs)
- [crates/jcode-provider-anthropic/src/oauth_tool_schema_tests.rs](crates/jcode-provider-anthropic/src/oauth_tool_schema_tests.rs)
- [crates/jcode-provider-anthropic/src/trailing_assistant_repair_tests.rs](crates/jcode-provider-anthropic/src/trailing_assistant_repair_tests.rs)
- [crates/jcode-provider-anthropic/src/wedge_fixture_check.rs](crates/jcode-provider-anthropic/src/wedge_fixture_check.rs)
- [crates/jcode-provider-core/src/anthropic.rs](crates/jcode-provider-core/src/anthropic.rs)
- [crates/jcode-provider-core/src/lib.rs](crates/jcode-provider-core/src/lib.rs)
- [crates/jcode-provider-core/src/models.rs](crates/jcode-provider-core/src/models.rs)
- [crates/jcode-provider-core/src/pricing.rs](crates/jcode-provider-core/src/pricing.rs)
- [crates/jcode-provider-core/src/selection.rs](crates/jcode-provider-core/src/selection.rs)
- [crates/jcode-provider-grok-build-runtime/src/lib.rs](crates/jcode-provider-grok-build-runtime/src/lib.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests/responses_input.rs](crates/jcode-provider-openai-runtime/src/openai_tests/responses_input.rs)
- [crates/jcode-tui/src/tui/app/auth_progress.rs](crates/jcode-tui/src/tui/app/auth_progress.rs)
- [crates/jcode-tui/src/tui/app/auth_types.rs](crates/jcode-tui/src/tui/app/auth_types.rs)
- [crates/jcode-tui/src/tui/app/tests/oauth_login_progress.rs](crates/jcode-tui/src/tui/app/tests/oauth_login_progress.rs)
- [src/cli/acp/session_configuration.rs](src/cli/acp/session_configuration.rs)

</details>



This page documents the technical implementation of Anthropic and Claude-compatible LLM provider runtimes in `jcode`, encompassing both direct REST API keys and the Claude Code OAuth contract. It covers crate layouts (`jcode-provider-anthropic-runtime` and `jcode-provider-anthropic`), request routing, credential discovery, tool schema remapping, prompt caching strategies, reasoning request shaping, and pricing metrics.

## Overview of Providers

`jcode` integrates Anthropic models through two distinct pathways governed by the `Provider` trait [`crates/jcode-provider-core/src/lib.rs:82-102`]():
1. **Direct API (`AnthropicProvider`)**: Implemented in `jcode-provider-anthropic-runtime`, communicating directly with the Anthropic Messages API (`https://api.anthropic.com/v1/messages`) via `reqwest` [`crates/jcode-provider-anthropic-runtime/src/lib.rs:59-75`](). It supports standard API keys loaded through configuration or environment wrappers [`crates/jcode-base/src/provider/anthropic.rs:80-128`]().
2. **OAuth / Claude Code Subscription**: Leverages official Claude Code session identifiers, OAuth scopes, metadata files (`~/.claude.json`), and specialized attribution headers [`crates/jcode-provider-anthropic-runtime/src/lib.rs:175-190`]().

### Natural Language to Code Entity Mapping

The following diagram bridges user-facing requests and configuration files to the underlying Rust subsystems responsible for Anthropic communication.

**Provider Orchestration Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserRequest["UserMessage"]
        SystemPrompt["SystemContext"]
    end

    subgraph "Code_Entity_Space"
        Agent["agent::Agent"]
        ProviderTrait["jcode_provider_core::Provider"]
        
        subgraph "Anthropic_Subsystem"
            AProvider["AnthropicProvider (jcode-provider-anthropic-runtime)"]
            Auth["jcode_base::auth::anthropic"]
            Remapper["jcode_provider_core::anthropic_map_tool_name_from_oauth"]
            Dialect["jcode_provider_anthropic::format_messages_with_tools"]
        end
        
        subgraph "External_Interface"
            API["https://api.anthropic.com/v1/messages"]
            CLI_Config["~/.claude.json"]
        end
    end

    UserRequest --> Agent
    Agent --> ProviderTrait
    ProviderTrait --> AProvider
    
    AProvider --> Auth
    AProvider --> Remapper
    AProvider --> Dialect
    Auth --> API
    AProvider -.->|Load Metadata| CLI_Config
```
Sources: `[crates/jcode-provider-anthropic-runtime/src/lib.rs:1-6]()`, `[crates/jcode-provider-core/src/lib.rs:82-102]()`, `[crates/jcode-provider-anthropic-runtime/src/lib.rs:175-190]()`

---

## AnthropicProvider (Direct API & Runtime)

The direct provider runtime is isolated inside `jcode-provider-anthropic-runtime` to prevent changes in provider logic from triggering a rebuild of the entire `base -> app-core -> tui` compilation chain `[crates/jcode-provider-anthropic-runtime/src/lib.rs:1-6]`.

### Transport and Environment Configuration
The runtime resolves endpoints using standard or profile-specific environment overrides via `DirectTransportConfig` `[crates/jcode-provider-anthropic-runtime/src/lib.rs:116-138]()`:
* `JCODE_ANTHROPIC_API_BASE` or `ANTHROPIC_BASE_URL`: Overrides the default base endpoint `[crates/jcode-provider-anthropic-runtime/src/lib.rs:65-76]()`.
* `JCODE_ANTHROPIC_HEADERS`: Parses a JSON object mapping custom string headers to pass along requests `[crates/jcode-provider-anthropic-runtime/src/lib.rs:78-96]()`.
* `JCODE_ANTHROPIC_AUTH`: Selects authentication schemes (`bearer` vs `header`), defaulting to `x-api-key` headers when using standard API tokens `[crates/jcode-provider-anthropic-runtime/src/lib.rs:98-114]()`.

Sources: `[crates/jcode-provider-anthropic-runtime/src/lib.rs:1-138]()`

---

## Claude Code OAuth Contract and Identity

When operating under a Claude Code OAuth session, the provider must inject exact client fingerprints to pass upstream validation.

* **User-Agent Header**: Authenticated requests carry `CLAUDE_CLI_USER_AGENT` (`claude-cli/2.1.280 (external, sdk-cli)`) `[crates/jcode-base/src/provider/anthropic.rs:43-44]()`.
* **Attribution Headers**: `apply_oauth_attribution_headers` attaches telemetry headers such as `x-client-request-id`, `X-Claude-Code-Session-Id`, and `X-Stainless-*` parameters `[crates/jcode-base/src/provider/anthropic.rs:59-75]()`.
* **Client Metadata**: `load_official_claude_client_metadata` parses `~/.claude.json` to extract device identifiers (`userID`) and organization references (`oauthAccount`) `[crates/jcode-provider-anthropic-runtime/src/lib.rs:175-190]()`.

Sources: `[crates/jcode-base/src/provider/anthropic.rs:43-75]()`, `[crates/jcode-provider-anthropic-runtime/src/lib.rs:175-190]()`

---

## Message Formatting, Repair, and Tool Schemas

`jcode-provider-anthropic` handles message serialization, schema validation, and conversation shape repairs required by Anthropic's strict API requirements `[crates/jcode-provider-anthropic/src/lib.rs:23-40]()`.

### Structural Conversation Repairs
1. **Dangling Tool Use Detection**: If an assistant message contains a `tool_use` block without a corresponding `tool_result` (e.g., following a crash or hard interrupt), `jcode` injects a synthetic error response (`[Session interrupted before tool execution completed]`) to prevent 400 validation failures `[crates/jcode-provider-anthropic/src/lib.rs:105-150]()`.
2. **Tool Result Deduplication**: `dedupe_tool_results` eliminates duplicate result payloads tied to the same `tool_use_id` `[crates/jcode-provider-anthropic/src/lib.rs:78-78]()`.
3. **Trailing Assistant Repair**: Anthropic APIs reject conversations ending in an assistant turn on non-prefill models. `jcode` appends a minimal user turn (`CONTINUATION_USER_TURN`, `"Continue."`) when necessary `[crates/jcode-provider-anthropic/src/lib.rs:19-21]()`.

Sources: `[crates/jcode-provider-anthropic/src/lib.rs:23-150]()`

---

## Sliding Two-Marker Prompt Caching and Context Windows

Anthropic models utilize sliding prompt caching and context management headers defined in `jcode-provider-core` `[crates/jcode-provider-core/src/anthropic.rs:1-25]()`.

* **Context Modes**: `AnthropicContextMode` classifies models into `Native1M` (e.g., Opus 4.8), `OptIn1M` (e.g., Sonnet 4.6), and `Standard` (200K window) `[crates/jcode-provider-core/src/anthropic.rs:13-25]()`.
* **Beta Headers**: `anthropic_oauth_beta_headers` toggles the `context-1m` beta header when the `[1m]` suffix is explicitly requested `[crates/jcode-provider-core/src/anthropic.rs:2-6]()`.
* **Cache TTL**: The process-wide cache TTL toggle is managed via `is_cache_ttl_1h` `[crates/jcode-base/src/provider/anthropic.rs:35-41]()`.

Sources: `[crates/jcode-provider-core/src/anthropic.rs:1-25]()`, `[crates/jcode-base/src/provider/anthropic.rs:35-41]()`

---

## Reasoning Requests and Adaptive Thinking

Reasoning and extended thinking budgets are controlled through `reasoning_request.rs` inside the runtime crate `[crates/jcode-provider-anthropic-runtime/src/lib.rs:18-19]()`.

* **Adaptive Thinking**: Models with mandatory thinking modes are configured with `ApiThinking::Adaptive`, requesting summarized progress metrics and binding policies `[crates/jcode-provider-anthropic-runtime/src/lib.rs:41-43]()`.
* **Error Recovery**: `recover_rejected_reasoning` handles upstream rejections by dropping unsupported effort payloads or stripping thinking structures on fallback retries `[crates/jcode-provider-anthropic-runtime/src/lib.rs:18-19]()`.

Sources: `[crates/jcode-provider-anthropic-runtime/src/lib.rs:18-19]()`

---

## Pricing and Usage Estimates

Pricing structures are handled via public API billing formulas and subscription plan estimators `[crates/jcode-provider-core/src/pricing.rs:32-141]()`.

* **API Pricing**: `anthropic_api_pricing_with_tier` computes token-to-microdollar rates for input, output, and cached read tokens, honoring fast-mode service tiers (`auto` / `priority`) `[crates/jcode-provider-core/src/pricing.rs:42-85]()`.
* **OAuth Subscription Pricing**: `anthropic_oauth_pricing` evaluates flat-rate subscription tiers (`Pro`, `Max`) when direct metering isn't active `[crates/jcode-provider-core/src/pricing.rs:87-141]()`.

**Provider Execution Data Flow**
```mermaid
sequenceDiagram
    participant Agent as AgentRuntime
    participant Runtime as AnthropicProvider
    participant Formatter as jcode_provider_anthropic
    participant API as AnthropicMessagesAPI

    Agent->>Runtime: complete(messages, tools)
    Runtime->>Formatter: format_messages_with_tools(messages, is_oauth, tools)
    Formatter->>Formatter: Deduplicate tool results & repair dangling turns
    Runtime->>Runtime: Build reasoning request & apply OAuth headers
    Runtime->>API: POST /v1/messages (SSE Streaming)
    API-->>Runtime: message_start / content_block_delta
    Runtime-->>Agent: StreamEvent (TextDelta / ToolUse)
```
Sources: `[crates/jcode-provider-anthropic-runtime/src/lib.rs:1-6]()`, `[crates/jcode-provider-anthropic/src/lib.rs:23-150]()`, `[crates/jcode-provider-core/src/pricing.rs:32-141]()`

---

# Page: OpenAI, Copilot and OpenRouter Providers

# OpenAI, Copilot and OpenRouter Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/v0.75.3.json](changelog/v0.75.3.json)
- [crates/jcode-app-core/src/tool/tests/mcp_collision.rs](crates/jcode-app-core/src/tool/tests/mcp_collision.rs)
- [crates/jcode-base/src/auth/azure.rs](crates/jcode-base/src/auth/azure.rs)
- [crates/jcode-base/src/auth/copilot.rs](crates/jcode-base/src/auth/copilot.rs)
- [crates/jcode-base/src/auth/copilot_auth_tests.rs](crates/jcode-base/src/auth/copilot_auth_tests.rs)
- [crates/jcode-base/src/provider/openai_request.rs](crates/jcode-base/src/provider/openai_request.rs)
- [crates/jcode-core/src/panic_util.rs](crates/jcode-core/src/panic_util.rs)
- [crates/jcode-core/src/sse_stream_integrity_tests.rs](crates/jcode-core/src/sse_stream_integrity_tests.rs)
- [crates/jcode-core/src/util.rs](crates/jcode-core/src/util.rs)
- [crates/jcode-provider-anthropic-runtime/Cargo.toml](crates/jcode-provider-anthropic-runtime/Cargo.toml)
- [crates/jcode-provider-copilot-runtime/Cargo.toml](crates/jcode-provider-copilot-runtime/Cargo.toml)
- [crates/jcode-provider-copilot-runtime/src/copilot_tests.rs](crates/jcode-provider-copilot-runtime/src/copilot_tests.rs)
- [crates/jcode-provider-copilot-runtime/src/lib.rs](crates/jcode-provider-copilot-runtime/src/lib.rs)
- [crates/jcode-provider-copilot/Cargo.toml](crates/jcode-provider-copilot/Cargo.toml)
- [crates/jcode-provider-copilot/src/lib.rs](crates/jcode-provider-copilot/src/lib.rs)
- [crates/jcode-provider-core/src/transport.rs](crates/jcode-provider-core/src/transport.rs)
- [crates/jcode-provider-openai-runtime/Cargo.toml](crates/jcode-provider-openai-runtime/Cargo.toml)
- [crates/jcode-provider-openai-runtime/src/chatgpt_web.rs](crates/jcode-provider-openai-runtime/src/chatgpt_web.rs)
- [crates/jcode-provider-openai-runtime/src/lib.rs](crates/jcode-provider-openai-runtime/src/lib.rs)
- [crates/jcode-provider-openai-runtime/src/openai_provider_impl.rs](crates/jcode-provider-openai-runtime/src/openai_provider_impl.rs)
- [crates/jcode-provider-openai-runtime/src/openai_stream_runtime.rs](crates/jcode-provider-openai-runtime/src/openai_stream_runtime.rs)
- [crates/jcode-provider-openai-runtime/src/openai_stream_runtime/stream_runtime_tests.rs](crates/jcode-provider-openai-runtime/src/openai_stream_runtime/stream_runtime_tests.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests.rs](crates/jcode-provider-openai-runtime/src/openai_tests.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests/cache_affinity.rs](crates/jcode-provider-openai-runtime/src/openai_tests/cache_affinity.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests/models_state.rs](crates/jcode-provider-openai-runtime/src/openai_tests/models_state.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests/parsing_tools.rs](crates/jcode-provider-openai-runtime/src/openai_tests/parsing_tools.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests/persistent_cancellation.rs](crates/jcode-provider-openai-runtime/src/openai_tests/persistent_cancellation.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests/persistent_terminal.rs](crates/jcode-provider-openai-runtime/src/openai_tests/persistent_terminal.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests/transport_runtime.rs](crates/jcode-provider-openai-runtime/src/openai_tests/transport_runtime.rs)
- [crates/jcode-provider-openai-runtime/src/openai_websocket_prewarm.rs](crates/jcode-provider-openai-runtime/src/openai_websocket_prewarm.rs)
- [crates/jcode-provider-openai/src/stream.rs](crates/jcode-provider-openai/src/stream.rs)
- [crates/jcode-provider-openai/src/stream_tool_tests.rs](crates/jcode-provider-openai/src/stream_tool_tests.rs)
- [crates/jcode-provider-openrouter-runtime/Cargo.toml](crates/jcode-provider-openrouter-runtime/Cargo.toml)
- [crates/jcode-provider-openrouter-runtime/src/lib.rs](crates/jcode-provider-openrouter-runtime/src/lib.rs)
- [crates/jcode-provider-openrouter-runtime/src/ollama_context.rs](crates/jcode-provider-openrouter-runtime/src/ollama_context.rs)
- [crates/jcode-provider-openrouter-runtime/src/ollama_context_tests.rs](crates/jcode-provider-openrouter-runtime/src/ollama_context_tests.rs)
- [crates/jcode-provider-openrouter-runtime/src/openrouter_catalog_merge_tests.rs](crates/jcode-provider-openrouter-runtime/src/openrouter_catalog_merge_tests.rs)
- [crates/jcode-provider-openrouter-runtime/src/openrouter_input_modalities_tests.rs](crates/jcode-provider-openrouter-runtime/src/openrouter_input_modalities_tests.rs)
- [crates/jcode-provider-openrouter-runtime/src/openrouter_provider_impl.rs](crates/jcode-provider-openrouter-runtime/src/openrouter_provider_impl.rs)
- [crates/jcode-provider-openrouter-runtime/src/openrouter_sse_stream.rs](crates/jcode-provider-openrouter-runtime/src/openrouter_sse_stream.rs)
- [crates/jcode-provider-openrouter-runtime/src/openrouter_stream_options_tests.rs](crates/jcode-provider-openrouter-runtime/src/openrouter_stream_options_tests.rs)
- [crates/jcode-provider-openrouter-runtime/src/openrouter_tests.rs](crates/jcode-provider-openrouter-runtime/src/openrouter_tests.rs)
- [crates/jcode-provider-openrouter-runtime/src/openrouter_wire_tests.rs](crates/jcode-provider-openrouter-runtime/src/openrouter_wire_tests.rs)
- [crates/jcode-provider-openrouter/Cargo.toml](crates/jcode-provider-openrouter/Cargo.toml)
- [crates/jcode-provider-openrouter/src/request.rs](crates/jcode-provider-openrouter/src/request.rs)
- [crates/jcode-provider-openrouter/src/stream.rs](crates/jcode-provider-openrouter/src/stream.rs)
- [crates/jcode-provider-openrouter/src/stream_tests.rs](crates/jcode-provider-openrouter/src/stream_tests.rs)
- [src/cli/commands/provider_setup.rs](src/cli/commands/provider_setup.rs)
- [tests/context_window_matrix.rs](tests/context_window_matrix.rs)

</details>



This page details the implementation of LLM providers in `jcode`, focusing on the specialized runtimes for OpenAI (streaming, persistent WebSocket prewarm, ChatGPT web, and native compaction), GitHub Copilot, and OpenRouter (dynamic routing, catalog merge, pricing, and Ollama context handling). These components live in dedicated downstream provider runtime crates (`jcode-provider-openai-runtime`, `jcode-provider-copilot-runtime`, `jcode-provider-openrouter-runtime`) to isolate compile boundaries [crates/jcode-provider-openai-runtime/src/lib.rs:1-6](), [crates/jcode-provider-copilot-runtime/src/lib.rs:1-6](), [crates/jcode-provider-openrouter-runtime/src/lib.rs:1-6]().

## OpenAI Runtime

The `OpenAIProvider` handles communication with OpenAI's APIs via standard HTTPS Server-Sent Events (SSE) or persistent WebSockets (`OpenAITransportMode`) [crates/jcode-provider-openai-runtime/src/openai_provider_impl.rs:107-116](). 

### Streaming and Token Lifecycle
Requests are dispatched via `stream_response` [crates/jcode-provider-openai-runtime/src/openai_stream_runtime.rs:80-86](). Authentication tokens are validated and dynamically refreshed through `openai_access_token` [crates/jcode-provider-openai-runtime/src/openai_stream_runtime.rs:17-49](). If the server rejects credentials with a 401 or 403 status, `force_refresh_openai_token` rotates the stored `CodexCredentials` [crates/jcode-provider-openai-runtime/src/openai_stream_runtime.rs:51-77]().

### Persistent WebSocket Prewarm and Continuation
To reduce token transmission overhead in long chat sessions, the runtime attempts to reuse an existing WebSocket connection via `try_persistent_ws_continuation` [crates/jcode-provider-openai-runtime/src/openai_stream_runtime.rs:2-3](), sending only incremental input deltas rather than the entire history.
*   **Idle Management & Healthchecks:** Sockets maintain a liveness check via `WEBSOCKET_PERSISTENT_HEALTHCHECK_IDLE_SECS` (15 seconds) and keepalive pings (`WEBSOCKET_PERSISTENT_KEEPALIVE_INTERVAL_SECS`) [crates/jcode-provider-openai-runtime/src/openai_stream_runtime.rs:109-115]().
*   **Reconnection Thresholds:** Connections are forcefully recycled if they exceed `WEBSOCKET_PERSISTENT_MAX_AGE_SECS` (50 minutes) or remain idle past `WEBSOCKET_PERSISTENT_IDLE_RECONNECT_SECS_DEFAULT` (10 minutes) [crates/jcode-provider-openai-runtime/src/lib.rs:93-107]().
*   **Prewarming:** The `prewarm` handle asynchronously establishes or warms a socket connection prior to user submission unless disabled or running in browser-only mode [crates/jcode-provider-openai-runtime/src/openai_provider_impl.rs:27-46]().

### ChatGPT Web and Native Compaction
When the active model matches `CHATGPT_WEB_MODEL`, execution is delegated to `ChatGPTWebProvider` [crates/jcode-provider-openai-runtime/src/lib.rs:50-54](), [crates/jcode-provider-openai-runtime/src/openai_provider_impl.rs:89-94](). Additionally, native compaction utilizes server-managed state (`encrypted_content`) to compress token budgets when conversations near context limits [crates/jcode-provider-openai-runtime/src/lib.rs:1-9]().

Title: OpenAI Natural Language to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        NLUser["User Prompt: 'Refactor this module'"]
        NLModel["Model Spec: 'gpt-5.2-codex'"]
    end

    subgraph "Code Entity Space"
        Prov["OpenAIProvider"]
        Stream["stream_response"]
        WS["try_persistent_ws_continuation"]
        Auth["openai_access_token"]
    end

    NLUser --> Prov
    NLModel --> Prov
    Prov --> Auth
    Prov --> WS
    WS --> Stream
```
Sources: [crates/jcode-provider-openai-runtime/src/lib.rs:1-143](), [crates/jcode-provider-openai-runtime/src/openai_provider_impl.rs:14-184](), [crates/jcode-provider-openai-runtime/src/openai_stream_runtime.rs:17-86]()

## GitHub Copilot Runtime

The `CopilotApiProvider` interacts with GitHub Copilot's OpenAI-compatible backend [crates/jcode-provider-copilot-runtime/src/lib.rs:38-41]().

### Authentication and Tier Detection
The provider loads a GitHub OAuth token (`copilot_auth::load_github_token`) and exchanges it for a Copilot bearer token [crates/jcode-provider-copilot-runtime/src/lib.rs:39-45](). It manages premium request modes via `premium_mode` atomic flags and tracks turn counts [crates/jcode-provider-copilot-runtime/src/lib.rs:52-53]().

### Model Routing and Reasoning
Model specifications determine whether endpoints use the `/chat/completions` or `/responses` API via `copilot_api_uses_responses_api` [crates/jcode-provider-copilot-runtime/src/lib.rs:66-76](). For models supporting reasoning capabilities (such as `claude-sonnet-5`), `reasoning_effort` parameters are injected into request bodies based on live `/models` capabilities [crates/jcode-provider-copilot-runtime/src/lib.rs:58-64](), [crates/jcode-provider-copilot-runtime/src/lib.rs:96-103](). Model lists are cached locally to `copilot_models_cache.json` [crates/jcode-provider-copilot-runtime/src/lib.rs:105-114]().

Sources: [crates/jcode-provider-copilot-runtime/src/lib.rs:1-184]()

## OpenRouter Routing, Catalog Merge, and Ollama Context

The `OpenRouterProvider` acts as a meta-provider aggregating over 200 models [crates/jcode-provider-openrouter-runtime/src/lib.rs:1-12]().

### Dynamic Routing and Pinning
OpenRouter allows models to be served by various upstream providers (e.g., Anthropic, Together, Fireworks). 
1.  **Endpoint Ranking:** `EndpointInfo` evaluates throughput, uptime, cost, and latency [crates/jcode-provider-openrouter-runtime/src/lib.rs:33-37]().
2.  **Provider Pinning:** `ProviderPin` locks a specific upstream provider per-session to preserve prompt caching locality, refreshing the pin on cache hits [crates/jcode-provider-openrouter-runtime/src/lib.rs:17-19]().
3.  **Manual Overrides:** Users can force specific providers using `model@Provider` syntax or `JCODE_OPENROUTER_PROVIDER` [crates/jcode-provider-openrouter-runtime/src/lib.rs:19-19]().

### Catalog Management and Ollama Context Integration
The model catalog is loaded from a disk cache with a soft refresh TTL (`MODEL_CATALOG_SOFT_REFRESH_SECS`, 15 minutes) to ensure new models appear quickly without blocking the TUI picker [crates/jcode-provider-openrouter-runtime/src/lib.rs:70-73](). For local endpoints like Ollama (`localhost:11434`), `local_endpoint_troubleshooting_hint` detects serving truncations and advises configuration adjustments like `OLLAMA_CONTEXT_LENGTH` [crates/jcode-provider-openrouter-runtime/src/openrouter_sse_stream.rs:4-8]().

Title: OpenRouter Meta-Provider Routing & Ollama Context Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NLP["User Prompt: 'Explain this macro'"]
        NMS["Model Spec: 'anthropic/claude-3.5-sonnet@Fireworks'"]
    end

    subgraph "Code Entity Space"
        ORP["OpenRouterProvider"]
        MC["ModelsCache"]
        EP["EndpointInfo"]
        SSE["run_stream_with_retries"]
    end

    NLP --> ORP
    NMS --> ORP
    ORP -- "Queries" --> MC
    MC -- "Selects Best" --> EP
    EP -- "Dispatches" --> SSE
```
Sources: [crates/jcode-provider-openrouter-runtime/src/lib.rs:1-79](), [crates/jcode-provider-openrouter-runtime/src/openrouter_provider_impl.rs:1-35](), [crates/jcode-provider-openrouter-runtime/src/openrouter_sse_stream.rs:1-21](), [crates/jcode-base/src/provider/openrouter.rs:1-58]()

---

# Page: Gemini, Cursor, Antigravity, Grok, Bedrock and Azure

# Gemini, Cursor, Antigravity, Grok, Bedrock and Azure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent/compaction.rs](crates/jcode-app-core/src/agent/compaction.rs)
- [crates/jcode-app-core/src/network_retry.rs](crates/jcode-app-core/src/network_retry.rs)
- [crates/jcode-base/src/compaction.rs](crates/jcode-base/src/compaction.rs)
- [crates/jcode-base/src/compaction_tests.rs](crates/jcode-base/src/compaction_tests.rs)
- [crates/jcode-base/src/provider/antigravity.rs](crates/jcode-base/src/provider/antigravity.rs)
- [crates/jcode-base/src/provider/gemini.rs](crates/jcode-base/src/provider/gemini.rs)
- [crates/jcode-base/src/provider/routing.rs](crates/jcode-base/src/provider/routing.rs)
- [crates/jcode-compaction-core/Cargo.toml](crates/jcode-compaction-core/Cargo.toml)
- [crates/jcode-compaction-core/src/lib.rs](crates/jcode-compaction-core/src/lib.rs)
- [crates/jcode-provider-anthropic/Cargo.toml](crates/jcode-provider-anthropic/Cargo.toml)
- [crates/jcode-provider-antigravity-runtime/Cargo.toml](crates/jcode-provider-antigravity-runtime/Cargo.toml)
- [crates/jcode-provider-antigravity-runtime/src/antigravity_tests.rs](crates/jcode-provider-antigravity-runtime/src/antigravity_tests.rs)
- [crates/jcode-provider-antigravity-runtime/src/lib.rs](crates/jcode-provider-antigravity-runtime/src/lib.rs)
- [crates/jcode-provider-antigravity/Cargo.toml](crates/jcode-provider-antigravity/Cargo.toml)
- [crates/jcode-provider-antigravity/src/lib.rs](crates/jcode-provider-antigravity/src/lib.rs)
- [crates/jcode-provider-bedrock/README.md](crates/jcode-provider-bedrock/README.md)
- [crates/jcode-provider-bedrock/src/lib.rs](crates/jcode-provider-bedrock/src/lib.rs)
- [crates/jcode-provider-bedrock/src/tests.rs](crates/jcode-provider-bedrock/src/tests.rs)
- [crates/jcode-provider-core/src/lib_tests.rs](crates/jcode-provider-core/src/lib_tests.rs)
- [crates/jcode-provider-core/src/openai_schema.rs](crates/jcode-provider-core/src/openai_schema.rs)
- [crates/jcode-provider-core/src/saved_account_route_tests.rs](crates/jcode-provider-core/src/saved_account_route_tests.rs)
- [crates/jcode-provider-cursor-runtime/Cargo.toml](crates/jcode-provider-cursor-runtime/Cargo.toml)
- [crates/jcode-provider-cursor-runtime/src/agent_transport.rs](crates/jcode-provider-cursor-runtime/src/agent_transport.rs)
- [crates/jcode-provider-cursor-runtime/src/cursor_tests.rs](crates/jcode-provider-cursor-runtime/src/cursor_tests.rs)
- [crates/jcode-provider-cursor-runtime/src/lib.rs](crates/jcode-provider-cursor-runtime/src/lib.rs)
- [crates/jcode-provider-cursor-runtime/src/wire.rs](crates/jcode-provider-cursor-runtime/src/wire.rs)
- [crates/jcode-provider-gemini-runtime/Cargo.toml](crates/jcode-provider-gemini-runtime/Cargo.toml)
- [crates/jcode-provider-gemini-runtime/src/gemini_tests.rs](crates/jcode-provider-gemini-runtime/src/gemini_tests.rs)
- [crates/jcode-provider-gemini-runtime/src/lib.rs](crates/jcode-provider-gemini-runtime/src/lib.rs)
- [crates/jcode-provider-gemini-runtime/tests/every_provider_sends_clean_schemas.rs](crates/jcode-provider-gemini-runtime/tests/every_provider_sends_clean_schemas.rs)
- [crates/jcode-provider-gemini-runtime/tests/mcp_schema_end_to_end.rs](crates/jcode-provider-gemini-runtime/tests/mcp_schema_end_to_end.rs)
- [crates/jcode-provider-gemini/Cargo.toml](crates/jcode-provider-gemini/Cargo.toml)
- [crates/jcode-provider-gemini/src/lib.rs](crates/jcode-provider-gemini/src/lib.rs)
- [crates/jcode-provider-openai-runtime/src/native_compaction.rs](crates/jcode-provider-openai-runtime/src/native_compaction.rs)
- [crates/jcode-schema-dialect/Cargo.toml](crates/jcode-schema-dialect/Cargo.toml)
- [crates/jcode-schema-dialect/src/conformance.rs](crates/jcode-schema-dialect/src/conformance.rs)
- [crates/jcode-schema-dialect/src/dialect.rs](crates/jcode-schema-dialect/src/dialect.rs)
- [crates/jcode-schema-dialect/src/lib.rs](crates/jcode-schema-dialect/src/lib.rs)
- [crates/jcode-schema-dialect/src/quirks.rs](crates/jcode-schema-dialect/src/quirks.rs)
- [crates/jcode-schema-dialect/src/registry.rs](crates/jcode-schema-dialect/src/registry.rs)
- [crates/jcode-schema-dialect/src/rejection.rs](crates/jcode-schema-dialect/src/rejection.rs)
- [crates/jcode-schema-dialect/tests/recovery_coverage.rs](crates/jcode-schema-dialect/tests/recovery_coverage.rs)

</details>



## Purpose and Scope
This page documents the remaining auxiliary provider runtimes and authorization modules within the `jcode` workspace: Gemini and Google Code Assist, Antigravity multiplexing, Cursor agent transport, AWS Bedrock, Azure Entra authentication, and the shared schema-dialect normalization framework used to prevent invalid Model Context Protocol (MCP) schemas from breaking provider integrations.

---

## Gemini and Code Assist Runtime
The Gemini runtime supports both the official Google AI Studio Developer API key and the Google Code Assist OAuth (cloudcode-pa) free tier. It is implemented in `jcode-provider-gemini-runtime` and `jcode-provider-gemini`.

The [`GeminiProvider`](crates/jcode-provider-gemini-runtime/src/lib.rs:42-47) struct manages endpoints, model selection, and token caching. It checks for a developer API key or falls back to Code Assist OAuth tokens [crates/jcode-provider-gemini-runtime/src/lib.rs:152-159].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLRequest["UserPrompt / ChatTurn"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        GP["GeminiProvider::send_streaming_request"]
        BC["build_contents"]
        BT["build_tools"]
        API["CodeAssistEndpoint / VertexGenerateContentRequest"]
    end

    NLRequest --> GP
    GP --> BC
    GP --> BT
    BC --> API
    BT --> API

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: `crates/jcode-provider-gemini-runtime/src/lib.rs:42-177`, `crates/jcode-provider-gemini/src/lib.rs:1-40`*

---

## Antigravity Multiplexing Runtime
Antigravity (`jcode-provider-antigravity-runtime` and `jcode-provider-antigravity`) multiplexes requests across Gemini, Claude, and GPT-oss upstreams via the Google Cloud Code backend.

The [`AntigravityProvider`](crates/jcode-provider-antigravity-runtime/src/lib.rs:35-42) coordinates catalog fetching, model alias resolution (`"default"`), and schema transformations. Antigravity requires replaying model-specific thought signatures on subsequent turns to prevent backend `400 Bad Request` errors.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserIntent["Multi-Model Agent Request"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AP["AntigravityProvider::send_streaming_request"]
        ACSchema["antigravity_compatible_schema"]
        FS["flatten_schema_combiners"]
        GC["CodeAssistGenerateRequest"]
    end

    UserIntent --> AP
    AP --> ACSchema
    ACSchema --> FS
    FS --> GC

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: `crates/jcode-provider-antigravity-runtime/src/lib.rs:35-95`, `crates/jcode-provider-antigravity/src/lib.rs:1-50`*

---

## Cursor Agent Transport
The Cursor provider relies on a custom HTTP/2 Connect streaming transport over `agentn.global.api5.cursor.sh/agent.v1.AgentService/Run` [crates/jcode-provider-cursor-runtime/src/agent_transport.rs:1-48]. 

Because legacy endpoints (`stream_unified_chat_with_tools`) were decommissioned with `payment` errors, `jcode` replicates the official `cursor-agent` CLI protocol. It uses a paced bidirectional stream, periodic heartbeat frames (`f7:''`), and reads configuration overrides from `~/.cursor/cli-config.json` [crates/jcode-provider-cursor-runtime/src/agent_transport.rs:91-156].

*Sources: `crates/jcode-provider-cursor-runtime/src/agent_transport.rs:1-162`*

---

## AWS Bedrock Provider
The AWS Bedrock provider (`jcode-provider-bedrock`) integrates Anthropic, Llama, and Mistral models via the AWS SDK. 

The [`BedrockProvider`](crates/jcode-provider-bedrock/src/lib.rs:96-104) struct coordinates credential discovery through standard AWS configuration files, bearer tokens (`AWS_BEARER_TOKEN_BEDROCK`), or AWS SSO profiles. It supports dynamic model catalog discovery, inference profiles, and regional fallback mapping [crates/jcode-provider-bedrock/src/lib.rs:116-165].

*Sources: `crates/jcode-provider-bedrock/src/lib.rs:47-167`*

---

## Azure Entra Authentication
Azure integrations and Microsoft Entra authentication are isolated within the `jcode-azure-auth` crate. It handles token acquisition, credential cache persistence, and client assertions required to communicate with Azure-hosted OpenAI and enterprise cognitive endpoints.

*Sources: `crates/jcode-azure-auth/src/lib.rs:1-50`*

---

## Schema-Dialect Quirk Handling
Third-party MCP servers routinely emit hostile or overly broad JSON schemas containing keywords (such as `propertyNames` or `additionalProperties`) that strict providers like OpenAI and Gemini reject with `HTTP 400` errors.

The `jcode-schema-dialect` module and [`openai_compatible_schema`](crates/jcode-provider-core/src/openai_schema.rs:15-17) implement allow-lists and schema normalization to strip unsupported constructs before dispatch.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        MCPSchema["HostileMCPToolDefinition"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Normalize["jcode_schema_dialect::normalize"]
        CheckStrict["schema_supports_strict"]
        OpenAIReq["openai_compatible_schema"]
    end

    MCPSchema --> Normalize
    Normalize --> CheckStrict
    CheckStrict --> OpenAIReq

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: `crates/jcode-provider-core/src/openai_schema.rs:1-134`, `crates/jcode-schema-dialect/src/lib.rs:1-40`*

---

# Page: Model Catalog, Pricing and Usage Tracking

# Model Catalog, Pricing and Usage Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server/account_usage.rs](crates/jcode-app-core/src/server/account_usage.rs)
- [crates/jcode-base/src/auth/external.rs](crates/jcode-base/src/auth/external.rs)
- [crates/jcode-base/src/auth/external_tests.rs](crates/jcode-base/src/auth/external_tests.rs)
- [crates/jcode-base/src/message.rs](crates/jcode-base/src/message.rs)
- [crates/jcode-base/src/message/notifications.rs](crates/jcode-base/src/message/notifications.rs)
- [crates/jcode-base/src/message/tests.rs](crates/jcode-base/src/message/tests.rs)
- [crates/jcode-base/src/provider_catalog.rs](crates/jcode-base/src/provider_catalog.rs)
- [crates/jcode-base/src/provider_catalog_tests.rs](crates/jcode-base/src/provider_catalog_tests.rs)
- [crates/jcode-base/src/usage.rs](crates/jcode-base/src/usage.rs)
- [crates/jcode-base/src/usage/accessors.rs](crates/jcode-base/src/usage/accessors.rs)
- [crates/jcode-base/src/usage/account_fetch.rs](crates/jcode-base/src/usage/account_fetch.rs)
- [crates/jcode-base/src/usage/api_keys.rs](crates/jcode-base/src/usage/api_keys.rs)
- [crates/jcode-base/src/usage/cache.rs](crates/jcode-base/src/usage/cache.rs)
- [crates/jcode-base/src/usage/disk_cache.rs](crates/jcode-base/src/usage/disk_cache.rs)
- [crates/jcode-base/src/usage/display.rs](crates/jcode-base/src/usage/display.rs)
- [crates/jcode-base/src/usage/flight.rs](crates/jcode-base/src/usage/flight.rs)
- [crates/jcode-base/src/usage/flight_tests.rs](crates/jcode-base/src/usage/flight_tests.rs)
- [crates/jcode-base/src/usage/model.rs](crates/jcode-base/src/usage/model.rs)
- [crates/jcode-base/src/usage/openai_helpers.rs](crates/jcode-base/src/usage/openai_helpers.rs)
- [crates/jcode-base/src/usage/provider_fetch.rs](crates/jcode-base/src/usage/provider_fetch.rs)
- [crates/jcode-base/src/usage/remote_accounts.rs](crates/jcode-base/src/usage/remote_accounts.rs)
- [crates/jcode-base/src/usage/startup_snapshot.rs](crates/jcode-base/src/usage/startup_snapshot.rs)
- [crates/jcode-base/src/usage/tests.rs](crates/jcode-base/src/usage/tests.rs)
- [crates/jcode-provider-metadata/src/catalog.rs](crates/jcode-provider-metadata/src/catalog.rs)
- [crates/jcode-provider-metadata/src/lib.rs](crates/jcode-provider-metadata/src/lib.rs)
- [crates/jcode-provider-openrouter-runtime/src/catalog_fetch.rs](crates/jcode-provider-openrouter-runtime/src/catalog_fetch.rs)
- [crates/jcode-provider-openrouter-runtime/src/models_catalog_parse.rs](crates/jcode-provider-openrouter-runtime/src/models_catalog_parse.rs)
- [crates/jcode-tui/src/tui/app/remote_header_hint.rs](crates/jcode-tui/src/tui/app/remote_header_hint.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_header_hint_facts.rs](crates/jcode-tui/src/tui/app/tests/remote_header_hint_facts.rs)
- [crates/jcode-tui/src/tui/ui_header/account_router.rs](crates/jcode-tui/src/tui/ui_header/account_router.rs)
- [docs/token-accounting-reliability.md](docs/token-accounting-reliability.md)
- [docs/token-accounting-rollout-20261017.md](docs/token-accounting-rollout-20261017.md)
- [src/cli/login.rs](src/cli/login.rs)
- [src/cli/provider_init.rs](src/cli/provider_init.rs)
- [src/cli/provider_init_tests.rs](src/cli/provider_init_tests.rs)
- [telemetry-worker/scripts/model-price-report.mjs](telemetry-worker/scripts/model-price-report.mjs)
- [telemetry-worker/scripts/sync-model-prices.mjs](telemetry-worker/scripts/sync-model-prices.mjs)
- [telemetry-worker/src/model-pricing.js](telemetry-worker/src/model-pricing.js)
- [telemetry-worker/test/model-price-report.test.mjs](telemetry-worker/test/model-price-report.test.mjs)
- [telemetry-worker/test/model-pricing.test.mjs](telemetry-worker/test/model-pricing.test.mjs)

</details>



This page documents the technical implementation of LLM utilization tracking, quota detection, the multi-tier model catalog, pricing structures, and provider metadata management in `jcode`. This subsystem enables agents and users to introspect account quotas, resolve model routes across native and OpenAI-compatible providers, and enforce subscription tier constraints.

## Usage Tracking, Fetching and Caching

Usage tracking is coordinated across provider APIs, managed subscription billing endpoints, and local caches (`crates/jcode-base/src/usage.rs`) [crates/jcode-base/src/usage.rs:1-3](). The system maintains utilization metrics across multiple sliding windows (such as 5-hour and 7-day usage limits).

### Key Structures and Window Management
- **`UsageData`**: Encapsulates standard provider usage ratios (`five_hour`, `seven_day`) along with their respective ISO reset timestamps (`five_hour_resets_at`, `seven_day_resets_at`) [crates/jcode-base/src/usage/model.rs:50-69]().
- **`OpenAIUsageData`**: Manages OpenAI-specific structured usage windows (`OpenAIUsageWindow`) and the `hard_limit_reached` boolean flag [crates/jcode-base/src/usage/model.rs:196-203]().
- **Staleness and Reset Windows**: Data is marked stale if the current system time exceeds the `resets_at` timestamp of any tracked window, triggering an automatic background refresh [crates/jcode-base/src/usage/tests.rs:48-60](). `display_snapshot()` automatically clears expired reset windows from the active view model [crates/jcode-base/src/usage/tests.rs:81-99]().
- **Visualization**: The TUI formats usage statistics into block-character progress indicators using `format_usage_bar`, rendering bars like `█████░░░░░ 50%` [crates/jcode-base/src/usage/tests.rs:164-176]().

**Usage Tracking & Caching Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User executing /usage command"]
        Agent["Agent completing turn execution"]
    end

    subgraph "Code Entity Space"
        Fetch["fetch_all_openai_usage_reports"]
        UD["UsageData"]
        OUD["OpenAIUsageData"]
        Snap["display_snapshot"]
        Bar["format_usage_bar"]

        User -->|Query| Fetch
        Agent -->|Turn End| Fetch
        Fetch -->|Anthropic/Subscription| UD
        Fetch -->|OpenAI API| OUD
        UD -->|Check Expiry| Snap
        OUD -->|Check Expiry| Snap
        Snap -->|Render Progress| Bar
    end
```
Sources: [crates/jcode-base/src/usage/model.rs:50-203](), [crates/jcode-base/src/usage/tests.rs:48-176](), [crates/jcode-base/src/usage/provider_fetch.rs:97-124]()

## Quota Exhaustion and Account Isolation

Provider rate limits, quota exhaustions, and account configurations are strictly partitioned to prevent cross-account credential leakage.

### Exhaustion Detection
- **Anthropic / Claude**: Exhaustion is evaluated via model-scoped windows where utilization reaches or exceeds threshold ratios (e.g., $\ge 0.99$) [crates/jcode-base/src/usage/model.rs:76-86]().
- **OpenAI**: Monitored via the `hard_limit_reached` status returned from platform usage telemetry [crates/jcode-base/src/usage/model.rs:200-200]().
- **Account Isolation**: Catalog availability and unavailability states (such as rate-limit cooldowns or quota exhaustion flags) are indexed against active account labels (e.g., distinguishing "work" from "personal" credentials) using thread-safe caching functions like `account_known_exhausted` [crates/jcode-base/src/usage/cache.rs:85-114]().

Sources: [crates/jcode-base/src/usage/model.rs:50-203](), [crates/jcode-base/src/usage/cache.rs:85-114]()

## Model Catalog and Subscription Pricing

`jcode` separates raw provider model identifiers from curated subscription offerings via subscription catalogs and provider catalogs (`crates/jcode-base/src/provider_catalog.rs`) [crates/jcode-base/src/provider_catalog.rs:1-6]().

### Tiers and Curated Models
- **`JcodeTier`**: Defines subscription tiers including `Plus`, `Pro`, `Max`, `Ultra`, and `Flagship` [crates/jcode-base/src/subscription_catalog.rs:19-26](). Each tier establishes retail pricing (`retail_price_usd`) and usable inference budget limits (`usable_budget_usd`) [crates/jcode-base/src/subscription_catalog.rs:37-49]().
- **`CuratedModel`**: Maps stable identifiers (e.g., `claude-opus-4-8`, `gpt-5.6-sol`) to upstream routing policies (`UpstreamRoutingPolicy::ServerManaged`) and minimum tier requirements (`min_tier`) [crates/jcode-base/src/subscription_catalog.rs:110-180]().
- **Subscription Gating**: `ensure_model_allowed_for_subscription` validates that an active user's tier level satisfies a requested model's minimum gating requirement before dispatching requests [crates/jcode-base/src/provider/jcode.rs:130-138]().

### Catalog Routing and Discovery
- **`simplified_model_routes_for_picker`**: Constructs fast local route snapshots for the TUI model picker while full asynchronous provider catalogs hydrate [crates/jcode-base/src/provider/catalog_routes.rs:23-27](). It normalizes platform-API-only models, verifies API keys, and assigns provider tags [crates/jcode-base/src/provider/catalog_routes.rs:31-152]().

**Model Selection and Subscription Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserChoice["User selects model in TUI model picker"]
        TierCheck["Tier entitlement check"]
    end

    subgraph "Code Entity Space"
        Route["simplified_model_routes_for_picker"]
        Curated["CuratedModel"]
        Tier["JcodeTier"]
        JProvider["JcodeProvider::set_model"]
        Multi["MultiProvider"]

        UserChoice -->|Input| Route
        Route -->|Lookup| Curated
        Curated -->|Validate| Tier
        Tier -->|Allowed| JProvider
        JProvider -->|Pin Route| Multi
    end
```
Sources: [crates/jcode-base/src/subscription_catalog.rs:19-180](), [crates/jcode-base/src/provider/catalog_routes.rs:23-152](), [crates/jcode-base/src/provider/jcode.rs:129-139]()

## Provider Metadata and OpenAI-Compatible Profiles

The `jcode-provider-metadata` crate manages login targets, authentication kinds, and proxy profile definitions (`crates/jcode-provider-metadata/src/lib.rs`) [crates/jcode-provider-metadata/src/lib.rs:1-9]().

- **`LoginProviderAuthKind`**: Classifies authentication mechanisms into `OAuth`, `ApiKey`, `DeviceCode`, `Cli`, `Hybrid`, and `Local` [crates/jcode-provider-metadata/src/lib.rs:2-9]().
- **`LoginProviderDescriptor`**: Defines metadata records for auth providers, capturing canonical IDs, display names, CLI/TUI surface order weights, and routing targets [crates/jcode-provider-metadata/src/lib.rs:107-119]().
- **`OpenAiCompatibleProfile`**: Configures static endpoints for third-party OpenAI-compatible providers (such as OpenCode Zen, DeepSeek, and Groq) with associated environment variable bindings and setup documentation links [crates/jcode-provider-metadata/src/catalog.rs:10-175]().
- **Automatic Default Selection**: `newest_released_model_for_resolved_openai_compatible_profile` scans cached catalog entries, filters out non-chat capabilities (such as audio, embeddings, or rerankers), and ranks models by quality tier and release date to pick optimal chat defaults [crates/jcode-base/src/provider_catalog.rs:141-172]().

Sources: [crates/jcode-provider-metadata/src/lib.rs:2-119](), [crates/jcode-provider-metadata/src/catalog.rs:10-175](), [crates/jcode-base/src/provider_catalog.rs:141-172]()

## TUI Usage Overlay and Reporting

The Terminal User Interface provides real-time feedback during usage checks and account configuration management (`crates/jcode-tui/src/tui/ui_header/account_router.rs`) [crates/jcode-tui/src/tui/ui_header/account_router.rs:1-3]().

- **Asynchronous Inventory & Usage Loading**: Background tasks load local OAuth inventory and usage snapshots without blocking the active render loop [crates/jcode-tui/src/tui/ui_header/account_router.rs:41-61]().
- **Incremental Progress Updates**: `cached_account_usage_status_snapshot` processes cached batch completions, updating status indicators and remaining credit quotas safely on the client thread [crates/jcode-base/src/usage/cache.rs:47-77]().
- **Display-Only Rendering**: Completed usage payloads render as dedicated display-only status elements, ensuring usage diagnostics never contaminate agent conversation histories [crates/jcode-tui/src/tui/ui_header/account_router.rs:160-185]().

Sources: [crates/jcode-tui/src/tui/ui_header/account_router.rs:1-185](), [crates/jcode-base/src/usage/cache.rs:47-77]()

---

# Page: Provider Doctor and Live Probes

# Provider Doctor and Live Probes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-auth-types/src/lib.rs](crates/jcode-auth-types/src/lib.rs)
- [crates/jcode-base/src/auth/doctor.rs](crates/jcode-base/src/auth/doctor.rs)
- [crates/jcode-base/src/auth/refresh_state.rs](crates/jcode-base/src/auth/refresh_state.rs)
- [crates/jcode-base/src/provider/accessors.rs](crates/jcode-base/src/provider/accessors.rs)
- [crates/jcode-base/src/provider/external.rs](crates/jcode-base/src/provider/external.rs)
- [crates/jcode-provider-doctor/Cargo.toml](crates/jcode-provider-doctor/Cargo.toml)
- [crates/jcode-provider-doctor/src/live_provider_probes.rs](crates/jcode-provider-doctor/src/live_provider_probes.rs)
- [crates/jcode-provider-doctor/src/provider_e2e.rs](crates/jcode-provider-doctor/src/provider_e2e.rs)
- [src/cli/auth_test.rs](src/cli/auth_test.rs)
- [src/cli/auth_test/choice.rs](src/cli/auth_test/choice.rs)
- [src/cli/auth_test/probes.rs](src/cli/auth_test/probes.rs)
- [src/cli/auth_test/run.rs](src/cli/auth_test/run.rs)
- [src/cli/auth_test/types.rs](src/cli/auth_test/types.rs)

</details>



This page documents the internal architecture, verification taxonomy, and execution pipeline of `jcode-provider-doctor` and its associated live probe frameworks (`[crates/jcode-provider-doctor/src/provider_e2e.rs:1-20]`, `[crates/jcode-provider-doctor/src/live_provider_probes.rs:1-11]`). The subsystem provides end-to-end diagnostic tracing, model capability verification, credential health evaluation, and quota-aware testing across both native runtimes and OpenAI-compatible endpoints.

---

## 1. Subsystem Architecture and Crate Isolation

The provider doctor subsystem bridges user-facing CLI commands (`jcode provider-doctor`, `jcode auth-test`) with the core runtime and provider layers. Provider diagnostics sit downstream of `jcode-base` within the dedicated `jcode-provider-doctor` crate (`[crates/jcode-provider-doctor/Cargo.toml:7-12]()`). Splitting this out prevents edits to the doctor cluster from triggering full rebuilds of the core `base -> app-core -> tui` compile spine.

```mermaid
graph TD
    CLI["CLI Command: jcode provider-doctor"] --> Dispatch["run_provider_doctor_command()"]
    Dispatch --> NativeCheck{"native_doctor_supports_provider()"}
    
    NativeCheck -- "Yes (Claude / Antigravity / Generic Native)" --> NativeDrivers["run_claude_native_e2e() / run_antigravity_native_e2e() / run_generic_native_e2e()"]
    NativeCheck -- "No (OpenAI-Compatible)" --> CatalogResolve["resolve_openai_compatible_profile()"]
    
    CatalogResolve --> KeyLoad["load_api_key_from_env_or_config()"]
    KeyLoad --> E2ERun["run_provider_e2e()"]
    
    NativeDrivers --> ReportGen["DoctorReport Generation & Formatting"]
    E2ERun --> ReportGen
    ReportGen --> Output["emit_report() (JSON or Terminal Output)"]
```
*Sources: [crates/jcode-provider-doctor/src/provider_e2e.rs:21-41](), [crates/jcode-base/src/auth/doctor.rs:18-33](), [crates/jcode-provider-doctor/Cargo.toml:7-12]()*

---

## 2. Verification Checkpoints and Diagnostic Tiers

The core verification logic relies on a strict taxonomy of end-to-end checkpoints defined in `jcode_base::live_tests` (`[crates/jcode-provider-doctor/src/provider_e2e.rs:34-41]()`). Each checkpoint represents an isolated assertion across authorization, model catalog discovery, UI picker state, routing correctness, chat completion, and tool execution.

### Diagnostic Tiers (`DoctorTier`)

The provider doctor supports three strict execution tiers (`DoctorTier`), allowing operators to balance cost, execution time, and depth of validation (`[crates/jcode-provider-doctor/src/provider_e2e.rs:43-51]()`):

1. **`DoctorTier::Offline`**: No API key, no network, no spend. Validates `jcode`'s internal wiring (catalog reload, picker rendering, fallback labeling, model-switch routing, and auth-lifecycle transcripts) against a synthetic catalog (`[crates/jcode-provider-doctor/src/provider_e2e.rs:8-10]`, `[crates/jcode-provider-doctor/src/provider_e2e.rs:45-46]()`).
2. **`DoctorTier::Catalog`**: Requires an API key and performs a live `GET /models` fetch. It verifies key validity, endpoint reachability, and model presence in the live catalog with negligible spend (`[crates/jcode-provider-doctor/src/provider_e2e.rs:11-13]`, `[crates/jcode-provider-doctor/src/provider_e2e.rs:47-48]()`).
3. **`DoctorTier::Full`**: Requires an API key and spends live balance. Adds non-streaming chat completions, streaming completions, and tool-call execution loops (`[crates/jcode-provider-doctor/src/provider_e2e.rs:14-19]`, `[crates/jcode-provider-doctor/src/provider_e2e.rs:49-50]()`). Only this tier earns strict coverage credit in the coverage ledger.

```mermaid
graph LR
    subgraph NaturalLanguage["Diagnostic Tier Model"]
        T1["Offline Tier: Synthetic Wiring & Routing"]
        T2["Catalog Tier: Live GET /models Fetch"]
        T3["Full Tier: Chat, Stream & Tool Execution"]
    end

    subgraph CodeSpace["Code Entities"]
        T1 --> E1["DoctorTier::Offline"]
        T2 --> E2["DoctorTier::Catalog"]
        T3 --> E3["DoctorTier::Full"]
        E3 --> Probes["live_provider_probes::*"]
    end
```
*Sources: [crates/jcode-provider-doctor/src/provider_e2e.rs:7-51](), [crates/jcode-provider-doctor/src/live_provider_probes.rs:21-30]()*

---

## 3. Auth-Test CLI Coverage and Credential Lifecycles

The CLI test coverage and auth diagnostic routines (`src/cli/auth_test/`) validate credential lifecycles, token refreshes, and tool execution boundaries (`[src/cli/auth_test/run.rs:103-186]`, `[src/cli/auth_test/probes.rs:71-121]()`).

### Credential State Machine (`CredState`)

Credential states and refresh tracking are governed by `CredState` and `ProviderRefreshRecord` (`[crates/jcode-base/src/auth/refresh_state.rs:20-32]`, `[crates/jcode-auth-types/src/lib.rs:164-180]()`). The probe pipeline isolates discovery from refresh validation:

- **Credential Probe**: Inspects environment variables, local JSON stores (`~/.jcode/`), or provider-specific configuration files (`[src/cli/auth_test/probes.rs:1-45]()`).
- **Refresh Probe**: Executes provider-specific token refreshing (e.g., `refresh_claude_tokens`, `refresh_openai_tokens`) while checking fingerprint rejections to prevent infinite retry loops on revoked tokens (`[src/cli/auth_test/probes.rs:97-159]`, `[crates/jcode-base/src/auth/refresh_state.rs:105-138]()`).

```mermaid
graph TD
    Start["Auth Status Check"] --> Assess["ProviderAuthAssessment::check_fast()"]
    Assess --> StateCheck{"CredState"}
    
    StateCheck -- "Absent" --> NotConfigured["not configured / jcode login"]
    StateCheck -- "Present / Stale" --> RefreshProbe["Refresh Token Handshake"]
    StateCheck -- "Verified" --> Ready["Ready for Live Probes"]
    StateCheck -- "Rejected" --> Terminal["Terminal Failure: Re-login Required"]

    RefreshProbe --> Outcome{"Record Outcome"}
    Outcome -- "Ok" --> record_success["record_success()"]
    Outcome -- "Err (Permanent)" --> record_rej["record_permanent_rejection()"]
    Outcome -- "Err (Transient)" --> record_fail["record_failure()"]
```
*Sources: [src/cli/auth_test/probes.rs:71-159](), [crates/jcode-base/src/auth/refresh_state.rs:20-138]()*

---

## 4. Live Provider Probes and Token Spend Accounting

The live probe framework (`[crates/jcode-provider-doctor/src/live_provider_probes.rs:1-11]`) implements direct HTTP/JSON checks and driver-level evaluations across OpenAI-compatible endpoints, Anthropic runtimes, and Antigravity runtimes.

### Spend and Usage Tracking (`DoctorSpend`)

For balance-spending tiers, `DoctorSpend` aggregates billable calls, prompt tokens, completion tokens, and reported costs (`[crates/jcode-provider-doctor/src/provider_e2e.rs:148-165]()`):
- **`billable_calls`**: Tracks the total number of billable API requests.
- **`prompt_tokens` & `completion_tokens`**: Folded from response usage blocks (`[crates/jcode-provider-doctor/src/provider_e2e.rs:167-200]()`).
- **`reported_cost_usd`**: Sums provider-reported cost metrics when available.

Timeout handling for slow reasoning models (e.g., large parameter models emitting extensive hidden reasoning) can be adjusted via `JCODE_LIVE_SMOKE_TIMEOUT_SECS` (`[crates/jcode-provider-doctor/src/live_provider_probes.rs:21-35]()`).

*Sources: [crates/jcode-provider-doctor/src/live_provider_probes.rs:21-76](), [crates/jcode-provider-doctor/src/provider_e2e.rs:148-200]()*

---

## 5. Doctor Reports and Remediation Routing

The doctor reporting layer evaluates report outcomes and provides actionable remediation steps when checks fail (`[crates/jcode-base/src/auth/doctor.rs:40-183]()`).

### Remediation Mapping
When runtime validation or authentication checks fail, `recommended_actions` analyzes the failure signature (e.g., HTTP 402 payment required, HTTP 429 rate limit, or invalid grant) and generates specific CLI directives (`[crates/jcode-base/src/auth/doctor.rs:111-183]()`):
- Balance exhaustion prompts billing restoration rather than re-authentication (`[crates/jcode-base/src/auth/doctor.rs:175-182]()`).
- Permanent token rejections (`invalid_grant`) prompt account re-login (`[crates/jcode-base/src/auth/doctor.rs:146-150]()`).
- Stale or missing validations prompt `jcode auth-test --provider <name>` (`[crates/jcode-base/src/auth/doctor.rs:168-172]()`).

*Sources: [crates/jcode-base/src/auth/doctor.rs:40-183]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/generate_star_history.py](.github/scripts/generate_star_history.py)
- [.github/workflows/update-star-history.yml](.github/workflows/update-star-history.yml)
- [OAUTH.md](OAUTH.md)
- [README.md](README.md)
- [crates/jcode-base/src/auth/grok_build.rs](crates/jcode-base/src/auth/grok_build.rs)
- [crates/jcode-base/src/auth/mod.rs](crates/jcode-base/src/auth/mod.rs)
- [crates/jcode-base/src/auth/tests.rs](crates/jcode-base/src/auth/tests.rs)
- [crates/jcode-base/src/model_pricing.rs](crates/jcode-base/src/model_pricing.rs)
- [crates/jcode-base/src/provider/catalog_routes.rs](crates/jcode-base/src/provider/catalog_routes.rs)
- [crates/jcode-base/src/provider/openrouter.rs](crates/jcode-base/src/provider/openrouter.rs)
- [crates/jcode-base/src/provider/pricing.rs](crates/jcode-base/src/provider/pricing.rs)
- [crates/jcode-provider-grok-build-runtime/src/lib.rs](crates/jcode-provider-grok-build-runtime/src/lib.rs)
- [crates/jcode-tui/src/tui/app/auth_progress.rs](crates/jcode-tui/src/tui/app/auth_progress.rs)
- [crates/jcode-tui/src/tui/app/auth_types.rs](crates/jcode-tui/src/tui/app/auth_types.rs)
- [crates/jcode-tui/src/tui/app/tests/oauth_login_progress.rs](crates/jcode-tui/src/tui/app/tests/oauth_login_progress.rs)
- [docs/images/star-history.svg](docs/images/star-history.svg)
- [scripts/bench_headless_memory.py](scripts/bench_headless_memory.py)

</details>



Purpose: Overview of the multi-provider auth system, credential discovery hierarchy, and links to OAuth and provider-specific pages.

`jcode` implements a multi-provider authentication system designed for zero-config discovery of existing credentials while providing secure, local management for native sessions. The system supports a variety of flows, ranging from standard API keys and environment variables to PKCE-based OAuth2 and direct probing of external credential stores [crates/jcode-base/src/auth/mod.rs:38-43]().

---

## Authentication Architecture

The core of the system is the `AuthStatus` struct, which acts as a centralized registry for the state of all supported providers [crates/jcode-base/src/auth/mod.rs:38-43](). Authentication discovery follows a hierarchical waterfall approach: it first checks for native `jcode` credentials, then looks for external credentials, and finally falls back to environment variables [crates/jcode-base/src/auth/mod.rs:61-68]().

The system distinguishes between primary operational states for any given provider, tracking availability, expiration, and configuration readiness [crates/jcode-base/src/auth/mod.rs:38-41](). Cached statuses are managed globally via `AUTH_STATUS_CACHE` and generation counters (`AUTH_STATUS_GENERATION`) to ensure changes propagate instantly across UI redraws [crates/jcode-base/src/auth/mod.rs:61-84]().

**Auth Entity Relationship**
This diagram bridges user intent to internal code structures and state management.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User"]
        Provider["LLM Provider"]
    end

    subgraph "Code Entity Space"
        AS["AuthStatus (struct)"]
        AST["AuthState (enum)"]
        CE["COMMAND_EXISTS_CACHE"]
        ASC["AUTH_STATUS_CACHE"]
        GEN["AUTH_STATUS_GENERATION"]
    end

    User -->|"/login"| AS
    Provider -->|Status| AST
    AS -->|Check| CE
    AS -->|Throttle| ASC
    AS -->|Notify UI| GEN
    AST -->|"Available | Expired | NotConfigured"| AS
```
Sources: [crates/jcode-base/src/auth/mod.rs:38-64](), [crates/jcode-base/src/auth/mod.rs:79-84]()

For details on PKCE flows, local callback listeners, scriptable flows, and credential storage file layouts in `~/.jcode`, see [OAuth2 Flows and Credential Storage](#5.1).

---

## Provider-Specific Authentication and Import

A key feature of `jcode` is its ability to discover and import credentials from external CLIs and IDE databases (such as Claude Code, Cursor, Gemini, and Grok Build) without rewriting or breaking sibling tools [OAUTH.md:7-25]().

*   **Credential Waterfalls**: Each provider implements a specific fallback hierarchy [OAUTH.md:46-51]().
*   **External CLI Import**: Handled via dedicated import modules that respect user consent and security policies [OAUTH.md:9-12]().
*   **Auth Doctor**: End-to-end provider probes and live diagnostics verify account connectivity [crates/jcode-base/src/auth/doctor.rs:1-20]().

**Credential Waterfall Discovery**
This diagram maps checking routines to underlying filesystem and environment sources.

```mermaid
graph LR
    subgraph "Code Entities"
        Check["AuthStatus check methods"]
        Grok["grok_build::bearer_token"]
        Env["load_api_key_from_env_or_config"]
    end

    subgraph "Filesystem / Env"
        ProcessEnv["Process ENV"]
        GrokJSON["~/.grok/auth.json"]
        JcodeHome["JCODE_HOME"]
    end

    Check --> Grok
    Check --> Env
    Grok --> GrokJSON
    Env --> ProcessEnv
    Env --> JcodeHome
```
Sources: [crates/jcode-base/src/auth/grok_build.rs:1-12](), [crates/jcode-base/src/auth/mod.rs:61-68]()

For details on provider-specific waterfalls, env facts, external CLI credential import, and auth doctor diagnostics, see [Provider-Specific Authentication and Import](#5.2).

---

## Remote and SSH Login

For headless environments and remote development nodes, `jcode` supports native SSH login and import flows, allowing secure authentication handover and remote TUI session onboarding [crates/jcode-base/src/auth/lifecycle.rs:7-10]().

*   **Native SSH Flows**: Streamlines token provisioning across remote hosts.
*   **Auth Remote TUI Module**: Provides command dispatch, pickers, and guided onboarding workflows.
*   **Integration Testing**: Validated via automated Python and Rust SSH login/import test suites.

For details on native SSH login flows, the `auth_remote` TUI module, and integration test coverage, see [Remote and SSH Login](#5.3).

---

## Safety and Management

`jcode` implements a rigorous validation system for credentials, tracking functional status through readiness levels and method verification [crates/jcode-base/src/auth/mod.rs:38-41]().

*   **External Consent**: Explicit user confirmation is required before reading external credential files [OAUTH.md:9-13]().
*   **Dual-Auth Resolution**: For providers supporting both API keys and OAuth, `resolve_dual_credential_auth` determines the active route [crates/jcode-base/src/auth/mod.rs:43]().

Sources: [crates/jcode-base/src/auth/mod.rs:38-43](), [OAUTH.md:9-13]()

---

# Page: OAuth2 Flows and Credential Storage

# OAuth2 Flows and Credential Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-base/src/account_login.rs](crates/jcode-base/src/account_login.rs)
- [crates/jcode-base/src/account_login/tests.rs](crates/jcode-base/src/account_login/tests.rs)
- [crates/jcode-base/src/auth/account_store.rs](crates/jcode-base/src/auth/account_store.rs)
- [crates/jcode-base/src/auth/claude.rs](crates/jcode-base/src/auth/claude.rs)
- [crates/jcode-base/src/auth/claude_tests.rs](crates/jcode-base/src/auth/claude_tests.rs)
- [crates/jcode-base/src/auth/codex.rs](crates/jcode-base/src/auth/codex.rs)
- [crates/jcode-base/src/auth/codex_tests.rs](crates/jcode-base/src/auth/codex_tests.rs)
- [crates/jcode-base/src/auth/google_oauth.rs](crates/jcode-base/src/auth/google_oauth.rs)
- [crates/jcode-base/src/auth/muse.rs](crates/jcode-base/src/auth/muse.rs)
- [crates/jcode-base/src/auth/muse_tests.rs](crates/jcode-base/src/auth/muse_tests.rs)
- [crates/jcode-base/src/subscription_api.rs](crates/jcode-base/src/subscription_api.rs)
- [crates/jcode-harness-api-server/src/stdio_tests.rs](crates/jcode-harness-api-server/src/stdio_tests.rs)
- [crates/jcode-sdk/Cargo.toml](crates/jcode-sdk/Cargo.toml)
- [crates/jcode-sdk/src/auth.rs](crates/jcode-sdk/src/auth.rs)
- [crates/jcode-sdk/src/auth/callback.rs](crates/jcode-sdk/src/auth/callback.rs)
- [crates/jcode-sdk/src/auth/tests.rs](crates/jcode-sdk/src/auth/tests.rs)
- [crates/jcode-sdk/src/errors.rs](crates/jcode-sdk/src/errors.rs)
- [crates/jcode-sdk/src/process.rs](crates/jcode-sdk/src/process.rs)
- [crates/jcode-sdk/src/ssh.rs](crates/jcode-sdk/src/ssh.rs)
- [crates/jcode-sdk/src/worktrees.rs](crates/jcode-sdk/src/worktrees.rs)
- [crates/jcode-storage/src/active_pids.rs](crates/jcode-storage/src/active_pids.rs)
- [crates/jcode-storage/src/lib.rs](crates/jcode-storage/src/lib.rs)
- [crates/jcode-tui/src/tui/app/auth/auth_muse.rs](crates/jcode-tui/src/tui/app/auth/auth_muse.rs)
- [crates/jcode-tui/src/tui/app/auth_account_picker_saved_accounts.rs](crates/jcode-tui/src/tui/app/auth_account_picker_saved_accounts.rs)
- [crates/jcode-tui/src/tui/app/auth_tests.rs](crates/jcode-tui/src/tui/app/auth_tests.rs)
- [docs/DESKTOP_AUTH_SDK.md](docs/DESKTOP_AUTH_SDK.md)
- [docs/MUSE_NATIVE_AUTH.md](docs/MUSE_NATIVE_AUTH.md)
- [src/cli/login/device_login.rs](src/cli/login/device_login.rs)
- [src/cli/login/scriptable.rs](src/cli/login/scriptable.rs)
- [src/cli/login/tests.rs](src/cli/login/tests.rs)
- [tests/api_stdio_cli.rs](tests/api_stdio_cli.rs)
- [tests/test_login_qr_cli.py](tests/test_login_qr_cli.py)

</details>



This page details the implementation of the OAuth2 authentication lifecycle within `jcode`, including the Proof Key for Code Exchange (PKCE) flow, local callback listeners, scriptable and manual login flows, credential file layouts under `~/.jcode`, the `jcode-storage` crate, account store mechanisms, multi-account management, and authentication caching.

---

## PKCE-based OAuth2 Lifecycle and Scriptable Flows

`jcode` implements the OAuth 2.0 PKCE flow to securely authenticate with providers (such as Anthropic Claude, OpenAI, and Google Gemini) without embedding client secrets in the compiled binary.

### Implementation Details
The flow follows these core stages:
1.  **PKCE Generation**: Creating a cryptographically random `code_verifier` and deriving a challenge via `auth::oauth::generate_pkce_public()` [src/cli/login/scriptable.rs:107]().
2.  **State Generation**: A random CSRF state string is generated using `auth::oauth::generate_state_public()` [src/cli/login/scriptable.rs:130]().
3.  **Authorization Request**: The CLI constructs a provider-specific `/authorize` URL (e.g., Claude, OpenAI, Gemini) [src/cli/login/scriptable.rs:109]().
4.  **Token Exchange**: Authorization codes are exchanged for an `access_token` and `refresh_token` at the provider `/token` endpoint using the `code_verifier`.

### Scriptable and Manual Flows
When running in non-interactive terminals or when browser suppression is requested (`--no-browser`), `auto_scriptable_flow_reason` detects the environment and switches to a scriptable code/callback URL paste flow managed by `run_scriptable_login_provider` [src/cli/login/scriptable.rs:3-56]().

**Diagram: OAuth2 PKCE Sequence and Code Entity Mapping**
```mermaid
sequenceDiagram
    participant U as "User"
    participant D as "cli::login::scriptable"
    participant L as "auth::oauth"
    participant B as "Browser"
    participant P as "OAuth Provider"
    participant S as "jcode_storage"

    U->>D: "run_scriptable_login_provider()"
    D->>L: "generate_pkce_public()"
    L->>L: "generate_state_public()"
    D->>B: "Open auth URL"
    B->>P: "User authenticates"
    P->>B: "Redirects with auth code"
    B->>U: "User copies code or URL"
    U->>D: "Paste callback URL / code"
    D->>P: "POST /token (code + verifier)"
    P->>D: "Tokens { access, refresh }"
    D->>S: "write_json_secret() -> ~/.jcode/"
```
Sources: [src/cli/login/scriptable.rs:38-56](), [src/cli/login/scriptable.rs:107-130](), [crates/jcode-base/src/auth/codex.rs:193]()

---

## Device-Code Login and Account API

Managed subscription services and alternative endpoints use an RFC 8628 device code flow or hosted account login API rather than local TCP redirect listeners.

### Account Login Architecture
*   **Initiation**: `account_login::start` or `subscription_api::request_device_authorization` requests a `device_code` and user verification URI [crates/jcode-base/src/account_login.rs:141-158]().
*   **Polling**: `account_login::poll` handles `TokenPollOutcome` variants such as `Pending`, `SlowDown`, and `Approved(ApprovedLogin)` [crates/jcode-base/src/account_login.rs:131-137]().
*   **Subscription & Capabilities**: `SubscriptionMe` captures tier information (`tier`), status (`status`), usage (`SubscriptionUsage`), and capabilities (`SubscriptionCapabilities`) [crates/jcode-base/src/subscription_api.rs:37-65]().

**Diagram: Device Login State Machine (`account_login`)**
```mermaid
graph TD
    subgraph "crates/jcode-base/src"
        A["account_login::start()"] --> B["subscription_api::request_device_authorization()"]
        B --> C["LoginFlow struct"]
        C --> D["account_login::poll()"]
        D --> E{"TokenPollOutcome"}
        E -- "Approved(ApprovedLogin)" --> F["Save account key / tokens"]
        E -- "SlowDown{retry_after}" --> G["Respect retry_after Duration"]
        E -- "Pending" --> D
        E -- "Expired" --> H["Fail flow"]
        E -- "Denied" --> I["Abort flow"]
    end
```
Sources: [crates/jcode-base/src/account_login.rs:131-168](), [crates/jcode-base/src/subscription_api.rs:37-65]()

---

## Credential File Layout in `~/.jcode` and `jcode-storage`

`jcode` consolidates configuration, durable state, and runtime sockets under predictable directories managed by `jcode-storage` [crates/jcode-storage/src/lib.rs:110-205]().

### Directory Layout and Paths
*   `jcode_dir()`: Resolves to `~/.jcode` or the path specified by the `JCODE_HOME` environment variable [crates/jcode-storage/src/lib.rs:163-170]().
*   `durable_state_dir()`: Resolves to `~/.jcode/state` for data that must survive system reboots (such as swarm plans and member registries) [crates/jcode-storage/src/lib.rs:195-205]().
*   `active_pids_dir()`: Resolves to `~/.jcode/active_pids`, holding one ownership marker file per active session ID containing its owning process PID [crates/jcode-storage/src/active_pids.rs:20-22]().
*   `streaming_pids_dir()`: Resolves to `~/.jcode/streaming_pids` to track sessions currently generating model responses [crates/jcode-storage/src/active_pids.rs:28-30]().

### Secret Hardening
Sensitive configuration and token files (such as `openai-auth.json` and Anthropic credential stores) have their permissions hardened using platform-specific mechanisms via `jcode-storage` helpers.

Sources: [crates/jcode-storage/src/lib.rs:110-205](), [crates/jcode-storage/src/active_pids.rs:20-39](), [crates/jcode-base/src/auth/codex.rs:193]()

---

## Account Store, Multi-Account Rotation, and TUI Pickers

Provider authentication files support multi-account lists alongside active account selectors.

### Account File Structures
*   **Anthropic / Claude**: `JcodeAuthFile` contains a vector of `AnthropicAccount` entries and an `active_anthropic_account` label [crates/jcode-base/src/auth/claude.rs:62-86]().
*   **OpenAI / Codex**: `JcodeOpenAiAuthFile` contains a vector of `OpenAiAccount` entries and an `active_openai_account` label [crates/jcode-base/src/auth/codex.rs:19-40]().

### Saved Login Pickers in TUI
The TUI presents saved accounts via `saved_login_picker_entries`, which inspects stored Claude and OpenAI accounts, checks expiration timestamps against current epoch milliseconds, and presents options to reauthenticate or add new account labels [crates/jcode-tui/src/tui/app/auth_account_picker_saved_accounts.rs:5-65]().

Sources: [crates/jcode-base/src/auth/claude.rs:60-86](), [crates/jcode-base/src/auth/codex.rs:19-40](), [crates/jcode-tui/src/tui/app/auth_account_picker_saved_accounts.rs:5-65]()

---

## Auth State and Status Caching

To ensure UI responsiveness without excessive disk or network polling, authentication statuses are cached with TTLs and generation counters.

### Cache Strategy
*   **`AUTH_STATUS_CACHE`**: Stores full `AuthStatus` objects with a 30-second TTL [crates/jcode-base/src/auth/mod.rs:59-70]().
*   **`AUTH_STATUS_FAST_CACHE`**: Provides a 60-second TTL for fast non-blocking checks [crates/jcode-base/src/auth/mod.rs:63-71]().
*   **`AUTH_STATUS_GENERATION`**: An atomic counter incremented on credential mutation to trigger immediate UI repaints [crates/jcode-base/src/auth/mod.rs:79-84]().
*   **Home Key Isolation**: Caches are keyed against the active `JCODE_HOME` directory to prevent cross-test contamination [crates/jcode-base/src/auth/mod.rs:52-68]().

**Diagram: Auth Status Cache Resolution**
```mermaid
graph TD
    A["AuthStatus::check_fast()"] --> B{"AUTH_STATUS_CACHE valid (< 30s)?"}
    B -- "Yes" --> C["Return Cached AuthStatus"]
    B -- "No" --> D["Run AuthProbeMode::Fast"]
    D --> E["load_api_key_from_env_or_config()"]
    E --> F["Check Environment / ~/.jcode/*.env"]
    F --> G["Update AUTH_STATUS_CACHE"]
    G --> H["Bump AUTH_STATUS_GENERATION"]
    H --> I["Return Fresh AuthStatus"]
```
Sources: [crates/jcode-base/src/auth/mod.rs:52-84]()

---

# Page: Provider-Specific Authentication and Import

# Provider-Specific Authentication and Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/gmail.rs](crates/jcode-app-core/src/tool/gmail.rs)
- [crates/jcode-auth-types/src/lib.rs](crates/jcode-auth-types/src/lib.rs)
- [crates/jcode-base/src/auth/doctor.rs](crates/jcode-base/src/auth/doctor.rs)
- [crates/jcode-base/src/auth/google/setup.rs](crates/jcode-base/src/auth/google/setup.rs)
- [crates/jcode-base/src/auth/refresh_state.rs](crates/jcode-base/src/auth/refresh_state.rs)
- [crates/jcode-base/src/gmail.rs](crates/jcode-base/src/gmail.rs)
- [crates/jcode-base/src/google_calendar.rs](crates/jcode-base/src/google_calendar.rs)
- [crates/jcode-base/src/import.rs](crates/jcode-base/src/import.rs)
- [crates/jcode-base/src/import_tests.rs](crates/jcode-base/src/import_tests.rs)
- [crates/jcode-base/tests/claude_import_integration.rs](crates/jcode-base/tests/claude_import_integration.rs)
- [crates/jcode-import-core/src/lib.rs](crates/jcode-import-core/src/lib.rs)
- [crates/jcode-import-core/src/repo_ranking.rs](crates/jcode-import-core/src/repo_ranking.rs)
- [crates/jcode-import-core/tests/claude_adversarial.rs](crates/jcode-import-core/tests/claude_adversarial.rs)
- [crates/jcode-tui/src/tui/session_picker/memory.rs](crates/jcode-tui/src/tui/session_picker/memory.rs)
- [docs/GMAIL_COMPOSIO_BACKEND.md](docs/GMAIL_COMPOSIO_BACKEND.md)
- [docs/GOOGLE_GUIDED_SETUP.md](docs/GOOGLE_GUIDED_SETUP.md)
- [src/cli/args/google.rs](src/cli/args/google.rs)
- [src/cli/auth_test.rs](src/cli/auth_test.rs)
- [src/cli/auth_test/choice.rs](src/cli/auth_test/choice.rs)
- [src/cli/auth_test/probes.rs](src/cli/auth_test/probes.rs)
- [src/cli/auth_test/run.rs](src/cli/auth_test/run.rs)
- [src/cli/auth_test/types.rs](src/cli/auth_test/types.rs)
- [src/cli/login/google.rs](src/cli/login/google.rs)

</details>



This leaf page details the provider-specific authentication waterfalls, environment overrides, external CLI credential and session import mechanisms powered by `jcode-import-core`, Google/Composio integrations, and the end-to-end diagnostic systems implemented in `crates/jcode-base/src/auth/doctor.rs` and the CLI auth test modules under `src/cli/auth_test/`.

---

## 1. Claude and Anthropic Credential Waterfalls and Import

`jcode` bridges native Anthropic accounts with external CLI tools and operating system keychains through a multi-tiered waterfall and session import engine.

### 1.1 Credential Discovery Waterfall
For Anthropic and Claude Code integration, `jcode` probes authentication sources in a strict preference order:
1. **Environment Variables**: Explicitly set credentials via `CLAUDE_CODE_OAUTH_TOKEN` [crates/jcode-base/src/auth/claude.rs:18-20]() or `ANTHROPIC_API_KEY`.
2. **Operating System Keychains**: macOS login keychain service `Claude Code-credentials` [crates/jcode-base/src/auth/claude.rs:13-16]().
3. **External Configuration Files**: Claude Code's native file path `~/.claude/.credentials.json` or OpenCode's auth store at `~/.local/share/opencode/auth.json` [crates/jcode-base/src/auth/claude.rs:43-49]().
4. **Native jcode Store**: Multi-account `auth.json` managed via `JcodeAuthFile` and `AnthropicAccount` structs [crates/jcode-base/src/auth/claude.rs:60-86]().

### 1.2 Session Import via `jcode-import-core`
Beyond raw credentials, `jcode` imports historical Claude Code transcripts, session indices (`sessions-index.json`), and working directories into native `jcode` session snapshots [crates/jcode-base/src/import.rs:1-19](). The parser handles untagged message contents and malformed tool results via `deserialize_tool_result_content` [crates/jcode-import-core/src/lib.rs:142-166]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        EXT_KEYCHAIN["macOS Keychain Claude Code-credentials"]
        EXT_FILE["Claude Code .credentials.json"]
        TRANSCRIPT_JSONL["Claude Code JSONL Transcripts"]
    end

    subgraph "Code_Entity_Space"
        LOAD_NATIVE["load_claude_code_native_credentials()"]
        IMPORT_CORE["jcode_import_core::load_claude_code_entries()"]
        AUTH_FILE["JcodeAuthFile struct"]
        SESSION_CONV["Session struct conversion"]
    end

    EXT_KEYCHAIN -->|"Query Service"| LOAD_NATIVE
    EXT_FILE -->|"Read JSON"| LOAD_NATIVE
    LOAD_NATIVE -->|"Populate Token"| AUTH_FILE
    TRANSCRIPT_JSONL -->|"Parse Lines"| IMPORT_CORE
    IMPORT_CORE -->|"Transform Blocks"| SESSION_CONV
```
Sources: [crates/jcode-base/src/auth/claude.rs:13-86](), [crates/jcode-base/src/import.rs:75-134](), [crates/jcode-import-core/src/lib.rs:142-166]()

---

## 2. Codex, Copilot, and OpenAI Credentials

OpenAI-compatible endpoints, OpenAI OAuth configurations, and GitHub Copilot tokens follow distinct discovery rules inside `crates/jcode-base`.

### 2.1 Credential Structs and State
OpenAI and Codex integrations distinguish between standard static API keys and OAuth refresh tokens [src/cli/auth_test/probes.rs:123-159](). When `refresh_token` is empty or omitted, `jcode` falls back to raw API key validation [src/cli/auth_test/probes.rs:129-144](). GitHub Copilot credentials inspect `COPILOT_GITHUB_TOKEN` alongside cached OAuth exchanges in `~/.jcode/copilot_oauth.json`.

Sources: [src/cli/auth_test/probes.rs:123-159](), [crates/jcode-base/src/auth/copilot.rs:156-166]()

---

## 3. Cursor, Google, Antigravity, and Gmail Composio Integration

### 3.1 Cursor IDE SQLite Probing
For Cursor integration, `jcode` reads IDE internal SQLite databases (`state.vscdb`) across Linux, macOS, and Windows paths to extract `accessToken`, `refreshToken`, and machine identifiers (`storage.serviceMachineId`) [crates/jcode-base/src/auth/cursor.rs:179-196]().

### 3.2 Google Gemini, Antigravity, and Gmail
Google authentication supports both developer API keys (`generativelanguage.googleapis.com`) and OAuth token pairs (`gemini_oauth.json`) [src/cli/auth_test/probes.rs:161-183](). The internal Google Antigravity desktop transport uses dedicated credential loaders located in `crates/jcode-base/src/auth/antigravity.rs` [crates/jcode-base/src/auth/antigravity.rs:11-17](). Additionally, Gmail integration supports a direct Google OAuth flow or a Composio-managed proxy backend (`GmailBackend::Composio`) configured via `COMPOSIO_API_KEY` and persisted in `~/.jcode/composio_gmail.json` [crates/jcode-base/src/gmail.rs:17-33,107-136]().

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CURSOR_DB["Cursor state.vscdb"]
        GOOGLE_KEY["Gemini Developer API Key"]
        ANTIGRAVITY_CFG["Antigravity OAuth Config"]
        GMAIL_COMPOSIO["Composio Gmail Proxy"]
    end

    subgraph "Code_Entity_Space"
        CURSOR_AUTH["crate::auth::cursor::load_credentials()"]
        GEMINI_AUTH["crate::auth::gemini::load_tokens()"]
        ANTIGRAVITY_AUTH["crate::auth::antigravity::load_credentials()"]
        GMAIL_CLIENT["GmailClient::with_backend()"]
    end

    CURSOR_DB -->|"Extract Access Token"| CURSOR_AUTH
    GOOGLE_KEY -->|"Assert Static Key"| GEMINI_AUTH
    ANTIGRAVITY_CFG -->|"Read JSON Token"| ANTIGRAVITY_AUTH
    GMAIL_COMPOSIO -->|"Proxy Execute"| GMAIL_CLIENT
```
Sources: [crates/jcode-base/src/auth/cursor.rs:179-196](), [src/cli/auth_test/probes.rs:161-183](), [crates/jcode-base/src/auth/antigravity.rs:11-17](), [crates/jcode-base/src/gmail.rs:17-136](), [crates/jcode-app-core/src/tool/gmail.rs:9-20]()

---

## 4. Environment Facts and External CLI Credential Import (`jcode-import-core`)

The `jcode-import-core` crate operates as an isolated library responsible for scanning external transcripts, parsing session index files (`SessionIndexEntry`, `SessionsIndex`), and executing repository ranking algorithms (`rank_repositories_with`) [crates/jcode-import-core/src/lib.rs:31-62](), [crates/jcode-import-core/src/repo_ranking.rs:121-129]().

### Environment and Sandboxing Rules
- **`JCODE_HOME` Redirection**: When `JCODE_HOME` differs from the default `~/.jcode`, sandboxed execution flags are raised via `running_with_sandboxed_home()` [crates/jcode-storage/src/lib.rs:164-176](). Sandboxed runs prevent accidental reads from machine-global resources like the macOS Keychain.
- **Runtime Directories**: Ephemeral socket paths and active PID markers utilize `runtime_dir()` (respecting `$JCODE_RUNTIME_DIR` or `$XDG_RUNTIME_DIR`) [crates/jcode-storage/src/lib.rs:97-114](). Durable states such as swarm records utilize `durable_state_dir()` [crates/jcode-storage/src/lib.rs:192-200]().

Sources: [crates/jcode-storage/src/lib.rs:97-200](), [crates/jcode-import-core/src/lib.rs:31-62](), [crates/jcode-import-core/src/repo_ranking.rs:121-129]()

---

## 5. Auth Doctor and Live Probes (`auth_test` & `doctor.rs`)

The `auth_test` CLI subsystem and `crates/jcode-base/src/auth/doctor.rs` execute diagnostic validation pipelines to confirm whether configured credentials successfully communicate with provider APIs.

### Key Validation Functions and Assessment
- **`native_doctor_supports_provider`**: Identifies whether a native runtime driver exists for a given provider id (e.g. `claude`, `antigravity`, `openai`, `gemini`, `cursor`, `copilot`, `bedrock`, `jcode`, `azure-openai`) [crates/jcode-base/src/auth/doctor.rs:18-33]().
- **`needs_attention` / `diagnostics` / `recommended_actions`**: Inspects `ProviderAuthAssessment` states (`Available`, `Expired`, `NotConfigured`) and produces recovery paths such as re-running `jcode login --provider <id>` or checking billing/balance [crates/jcode-base/src/auth/doctor.rs:40-183]().
- **`run_post_login_validation`**: Automatically triggers following credential imports or login completions [src/cli/auth_test/run.rs:103-107]().
- **`auth_test_choice_plan`**: Determines whether model discovery is required for OpenAI-compatible or local endpoints before executing validation smoke tests [src/cli/auth_test/choice.rs:18-21]().
- **`probe_claude_auth` / `probe_openai_auth` / `probe_gemini_auth`**: Verify token structural validity and test token refresh mechanics [src/cli/auth_test/probes.rs:97-183]().

Sources: [crates/jcode-base/src/auth/doctor.rs:1-344](), [src/cli/auth_test/run.rs:103-107](), [src/cli/auth_test/choice.rs:18-47](), [src/cli/auth_test/probes.rs:97-196]()

---

# Page: Remote and SSH Login

# Remote and SSH Login

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-tui/src/tui/app/auth_remote.rs](crates/jcode-tui/src/tui/app/auth_remote.rs)
- [crates/jcode-tui/src/tui/app/auth_remote/command.rs](crates/jcode-tui/src/tui/app/auth_remote/command.rs)
- [crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs](crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs)
- [crates/jcode-tui/src/tui/app/auth_remote/picker.rs](crates/jcode-tui/src/tui/app/auth_remote/picker.rs)
- [crates/jcode-tui/src/tui/app/auth_remote/tests.rs](crates/jcode-tui/src/tui/app/auth_remote/tests.rs)
- [crates/jcode-tui/src/tui/app/inline_interactive/preview_request.rs](crates/jcode-tui/src/tui/app/inline_interactive/preview_request.rs)
- [docs/NATIVE_SSH.md](docs/NATIVE_SSH.md)
- [src/cli/auth_import.rs](src/cli/auth_import.rs)
- [tests/test_auth_import_cli.py](tests/test_auth_import_cli.py)
- [tests/test_native_ssh_import.py](tests/test_native_ssh_import.py)
- [tests/test_native_ssh_login.py](tests/test_native_ssh_login.py)

</details>



## Purpose and Scope
This document details the native SSH login and credential import architecture in `jcode`. It covers the remote attach model, the `auth_remote` Terminal User Interface (TUI) subsystem (`crates/jcode-tui/src/tui/app/auth_remote.rs` [crates/jcode-tui/src/tui/app/auth_remote.rs:1-19]()), its command runner (`crates/jcode-tui/src/tui/app/auth_remote/command.rs` [crates/jcode-tui/src/tui/app/auth_remote/command.rs:1-114]()), shared picker (`crates/jcode-tui/src/tui/app/auth_remote/picker.rs` [crates/jcode-tui/src/tui/app/auth_remote/picker.rs:1-49]()), first-attach onboarding (`crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs` [crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs:1-18]()), the server-side importer (`src/cli/auth_import.rs` [src/cli/auth_import.rs:1-111]()), and the Python integration test suite (`tests/test_native_ssh_login.py` [tests/test_native_ssh_login.py:1-45](), `tests/test_native_ssh_import.py` [tests/test_native_ssh_import.py:1-37](), `tests/test_auth_import_cli.py` [tests/test_auth_import_cli.py:1-143]()).

Sources: `docs/NATIVE_SSH.md` [docs/NATIVE_SSH.md:1-23](), `crates/jcode-tui/src/tui/app/auth_remote.rs` [crates/jcode-tui/src/tui/app/auth_remote.rs:1-19](), `src/cli/auth_import.rs` [src/cli/auth_import.rs:1-111]()

## 1. Architecture of Remote Attach and SSH Login
Native SSH login separates the local Terminal User Interface from the remote environment where workspaces, tools, model credentials, and agent execution reside [docs/NATIVE_SSH.md:1-5](). When invoked with `--ssh`, the local client establishes a pinned SSH connection using non-interactive parameters (`BatchMode=yes`, `StrictHostKeyChecking=yes`, `ForwardAgent=no`) without forwarding AWS credentials, SSH agents, or repository contents [docs/NATIVE_SSH.md:9-12](), [docs/NATIVE_SSH.md:55-60](), [crates/jcode-tui/src/tui/app/auth_remote/command.rs:59-90]().

Authentication flows initiated via `/login` within an SSH session execute commands on the remote host via `ssh -T` while performing browser authorization locally on the user's laptop [docs/NATIVE_SSH.md:24-29](), [docs/NATIVE_SSH.md:47-50](). Secret payloads such as callback URLs or imported credentials cross the SSH boundary strictly via stdin (`--callback-url -`, `--auth-code -`, or `--stdin`), never via command-line arguments or chat message history [docs/NATIVE_SSH.md:62-66](), [docs/NATIVE_SSH.md:86-90](), [crates/jcode-tui/src/tui/app/auth_remote/command.rs:93-102]().

Diagram: Remote Attach and Authentication Data Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
  LocalTUI["App"] -->|"Spawns SSH Subprocess"| RemoteSSH["Target_command"]
  RemoteSSH -->|"executes remote binary"| RemoteCLI["auth_import_run"]
  LocalTUI -->|"Stdin secret payload (OAuth callback / Import JSON)"| RemoteCLI
  RemoteCLI -->|"Stores credentials atomically (mode 0600)"| RemoteStore["ManagedStore"]
```
Sources: `docs/NATIVE_SSH.md` [docs/NATIVE_SSH.md:1-68](), `crates/jcode-tui/src/tui/app/auth_remote/command.rs` [crates/jcode-tui/src/tui/app/auth_remote/command.rs:14-114](), `src/cli/auth_import.rs` [src/cli/auth_import.rs:77-111]()

## 2. The `auth_remote` TUI Module
The `auth_remote` module manages remote login state machines, interactive pickers, and consent workflows inside `App` [crates/jcode-tui/src/tui/app/auth_remote.rs:1-56](). 

### 2.1 State Machine and Phases
The `RemoteLogin` struct tracks target parameters, provider IDs, unique flow identifiers, and the current `Phase` [crates/jcode-tui/src/tui/app/auth_remote.rs:21-44]():
- `Phase::Choosing`: Presenting remote provider status and import options.
- `Phase::ImportOffer` / `Phase::ImportConsent`: Reviewing explicit local credential import consent [crates/jcode-tui/src/tui/app/auth_remote.rs:21-31](), [crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs:115-158]().
- `Phase::Starting` / `Phase::Input` / `Phase::Completing`: Executing remote OAuth flows and waiting for callback pasting [crates/jcode-tui/src/tui/app/auth_remote.rs:21-31]().
- `Phase::Cancelling` / `Phase::Finished`: Terminating remote flow processes and cleaning up pending state files [crates/jcode-tui/src/tui/app/auth_remote.rs:21-31](), [crates/jcode-tui/src/tui/app/auth_remote.rs:58-74]().

Command dispatching is intercepted by `App::handle_ssh_login_command` [crates/jcode-tui/src/tui/app/auth_remote.rs:77-142](), which verifies SSH context, guards against concurrent logins, and parses arguments such as `/login --import-local openai` [crates/jcode-tui/src/tui/app/auth_remote.rs:77-108]().

Diagram: TUI Remote Login State Transitions
```mermaid
stateDiagram-v2
  [*] --> Choosing : "/login" or startup
  Choosing --> ImportConsent : "--import-local selected"
  Choosing --> Starting : OAuth provider selected
  ImportConsent --> Choosing : Cancelled / Refused
  ImportConsent --> Completing : "Yes" confirmed (stdin transfer)
  Starting --> Input : Auth URL generated
  Input --> Completing : Callback URL pasted
  Input --> Cancelling : "/cancel" or Esc
  Completing --> Finished
  Cancelling --> Finished
  Finished --> [*]
```
Sources: `crates/jcode-tui/src/tui/app/auth_remote.rs` [crates/jcode-tui/src/tui/app/auth_remote.rs:1-181](), `crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs` [crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs:91-169]()

### 2.2 Picker and Onboarding Submodules
- `auth_remote::picker`: Implements `App::open_ssh_login_picker` and `App::update_ssh_login_picker_status` [crates/jcode-tui/src/tui/app/auth_remote/picker.rs:95-180](). It constructs `PickerEntry` items combining remote provider capabilities, destination host notices, and explicit local import rows for OpenAI and Claude [crates/jcode-tui/src/tui/app/auth_remote/picker.rs:29-111]().
- `auth_remote::onboarding`: Implements `App::poll_ssh_login_onboarding` and `App::open_ssh_import_offer` [crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs:36-114](). On first attach, if all expected providers are `NotConfigured` [crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs:20-33](), it presents an import offer ("Import a local login first?") with default `No` selection to prevent accidental credential copies [crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs:91-158]().

Sources: `crates/jcode-tui/src/tui/app/auth_remote/picker.rs` [crates/jcode-tui/src/tui/app/auth_remote/picker.rs:1-189](), `crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs` [crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs:1-18](), [crates/jcode-tui/src/tui/app/auth_remote/onboarding.rs:91-169]()

## 3. Credential Transport and Security Boundaries
The `auth_remote::command` module (`crates/jcode-tui/src/tui/app/auth_remote/command.rs` [crates/jcode-tui/src/tui/app/auth_remote/command.rs:1-114]()) builds hardened `ssh` command invocations. `Target::from_env` validates environment variables (`JCODE_SSH_REMOTE`, `JCODE_SSH_BINARY`, `JCODE_SSH_WORKING_DIR`, `JCODE_SSH_SERVER_SOCKET`) against control characters and injection vectors [crates/jcode-tui/src/tui/app/auth_remote/command.rs:26-45]().

On the receiving end, `src/cli/auth_import.rs` implements `run()` for `auth import --provider <id> --stdin --json` [src/cli/auth_import.rs:77-111](). It enforces strict input boundaries:
- Rejects terminal input (`stdin.is_terminal()`) [src/cli/auth_import.rs:22-25]().
- Polls raw file descriptors with a 30-second deadline using `libc::poll` and `libc::read` [src/cli/auth_import.rs:26-60]().
- Enforces `MAX_TRANSFER_BYTES` (64 KiB) [crates/jcode-tui/src/tui/app/auth_remote/command.rs:10](), [src/cli/auth_import.rs:65-67]().
- Validates JSON envelope structure (`version: 1`, matching provider) via `transfer::import_local` [src/cli/auth_import.rs:83-86]().
- Writes new credential files atomically with mode `0600` inside a `0700` Jcode data directory without overwriting existing valid stores [docs/NATIVE_SSH.md:106-108](), [src/cli/auth_import.rs:57-58]().

Sources: `docs/NATIVE_SSH.md` [docs/NATIVE_SSH.md:93-117](), `crates/jcode-tui/src/tui/app/auth_remote/command.rs` [crates/jcode-tui/src/tui/app/auth_remote/command.rs:1-114](), `src/cli/auth_import.rs` [src/cli/auth_import.rs:1-111]()

## 4. Integration and Acceptance Testing Suite
Native SSH login and credential import flows are validated by comprehensive Python test harnesses:
- `tests/test_native_ssh_login.py`: Tests opt-in PTY-based SSH login interactions, mock safety wrappers, unique flow ID segregation, callback URL validation, and cleanup behavior [tests/test_native_ssh_login.py:1-45]().
- `tests/test_native_ssh_import.py`: Validates TUI-to-SSH credential import workflows using synthetic managed stores, explicit consent enforcement, and refusal of non-synthetic tokens [tests/test_native_ssh_import.py:1-37]().
- `tests/test_auth_import_cli.py`: Directly exercises the built CLI command `jcode auth import` with piped stdin, verifying file permissions (`0600`), directory permissions (`0700`), timeout handling, refusal of terminal input, and preservation of existing credential stores [tests/test_auth_import_cli.py:1-143]().

Sources: `tests/test_native_ssh_login.py` [tests/test_native_ssh_login.py:1-45](), `tests/test_native_ssh_import.py` [tests/test_native_ssh_import.py:1-37](), `tests/test_auth_import_cli.py` [tests/test_auth_import_cli.py:1-143]()

---

# Page: Memory and Context Management

# Memory and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-base/src/memory.rs](crates/jcode-base/src/memory.rs)
- [crates/jcode-base/src/memory/pending.rs](crates/jcode-base/src/memory/pending.rs)
- [crates/jcode-base/src/memory_agent.rs](crates/jcode-base/src/memory_agent.rs)
- [crates/jcode-base/src/memory_agent_tests.rs](crates/jcode-base/src/memory_agent_tests.rs)
- [crates/jcode-base/src/memory_judge_metrics.rs](crates/jcode-base/src/memory_judge_metrics.rs)
- [crates/jcode-base/src/memory_log.rs](crates/jcode-base/src/memory_log.rs)
- [crates/jcode-base/src/memory_rerank.rs](crates/jcode-base/src/memory_rerank.rs)
- [crates/jcode-base/src/memory_tests.rs](crates/jcode-base/src/memory_tests.rs)
- [crates/jcode-base/src/sidecar.rs](crates/jcode-base/src/sidecar.rs)
- [docs/AMBIENT_MODE.md](docs/AMBIENT_MODE.md)
- [docs/MEMORY_ARCHITECTURE.md](docs/MEMORY_ARCHITECTURE.md)
- [docs/MEMORY_BUDGET.md](docs/MEMORY_BUDGET.md)
- [docs/MEMORY_INCIDENT_RUNBOOK.md](docs/MEMORY_INCIDENT_RUNBOOK.md)
- [docs/SAFETY_SYSTEM.md](docs/SAFETY_SYSTEM.md)
- [scripts/analyze_runtime_memory_log.py](scripts/analyze_runtime_memory_log.py)
- [scripts/test_analyze_runtime_memory_log.py](scripts/test_analyze_runtime_memory_log.py)

</details>



The `jcode` system employs a sophisticated two-layer memory architecture designed to handle both the immediate constraints of LLM context windows and the long-term requirement for cross-session learning. This system ensures that the agent remains efficient during long conversations while retaining critical facts and preferences indefinitely.

## Architecture Overview

The memory system is divided into **Short-Term Context Management** (Compaction) and **Long-Term Persistent Memory** (Memory Agent).

### 1. Short-Term: Context Compaction
As a conversation progresses, the token count eventually nears the model's limits. The compaction manager monitors this budget and triggers background summarization to "compact" older parts of the history into a concise summary, freeing up space for new turns without losing high-level context [crates/jcode-base/src/memory_agent.rs:1-12]().

### 2. Long-Term: Persistent Memory
Cross-session memory is managed by a dedicated, asynchronous `MemoryAgent` [crates/jcode-base/src/memory_agent.rs:107-146](). This agent uses Jev typed relevance decisions [docs/MEMORY_ARCHITECTURE.md:5-10]() and graph-based structures (`MemoryGraph`) to surface relevant past information [crates/jcode-base/src/memory.rs:10-15](). It operates in the background, injecting relevant memories into the main agent's prompt via the `PENDING_MEMORY` pipeline only when semantically triggered by the current conversation [crates/jcode-base/src/memory/pending.rs:8-19]().

Title: "MemorySubsystemInteraction"
```mermaid
graph TB
    subgraph "Context Layer (Short-Term)"
        CompactionManager["CompactionManager"] --> MessageHistory["MessageHistory"]
        CompactionManager --> Summary["Summary"]
    end

    subgraph "Memory Layer (Long-Term)"
        MemoryAgent["MemoryAgent"] --> MemoryGraph["MemoryGraph"]
        MemoryAgent --> JevClient["JevClient"]
        Sidecar["Sidecar"] -->|"RelevanceJudge"| MemoryAgent
    end

    MessageHistory -->|"Threshold"| CompactionManager
    CompactionManager -->|"Summarize"| Summary
    
    MessageHistory -->|"mpscChannel"| MemoryAgent
    MemoryAgent -->|"DecisionsAPI"| JevClient
    JevClient -->|"RelevanceProbabilities"| MemoryGraph
    MemoryGraph -->|"PENDING_MEMORY"| MessageHistory
```
Sources: [crates/jcode-base/src/memory_agent.rs:1-12](), [crates/jcode-base/src/memory/pending.rs:8-19](), [docs/MEMORY_ARCHITECTURE.md:5-10]()

---

## Compaction Manager

The compaction manager ensures conversation length respects model token budgets through multiple modes: reactive, proactive (using EWMA growth prediction), and semantic (topic-shift detection) [crates/jcode-app-core/src/agent/prompting.rs:1-10](). When critical limits are hit, hard compaction or emergency truncation is invoked.

For details on token budget tracking, modes, and process memory accounting, see **[Compaction and Context Budget](#6.1)**.

Sources: [crates/jcode-app-core/src/agent/prompting.rs:1-15]()

---

## Memory Manager and Memory Agent

Long-term memory is organized into connected nodes using `MemoryGraph` [crates/jcode-base/src/memory.rs:10-15](). The `MemoryAgent` and `Sidecar` clients handle relevance verification and listwise LLM reranking to maintain high precision before injection [crates/jcode-base/src/memory_agent.rs:1-10](), [crates/jcode-base/src/memory_rerank.rs:1-17]().

Title: "MemoryObjectModel"
```mermaid
graph LR
    subgraph "Code Entities (crates/jcode-base/src/memory_types.rs)"
        MemoryEntry["MemoryEntry"]
        MemoryGraph["MemoryGraph"]
        EdgeKind["EdgeKind"]
        MemoryCategory["MemoryCategory"]
    end

    M1["M1:MemoryEntry"] -->|"EdgeKind::RelatesTo"| M2["M2:MemoryEntry"]
    M1 -->|"EdgeKind::InCluster"| C1["C1:ClusterEntry"]
    M2 -->|"EdgeKind::InCluster"| C1
    
    MemoryGraph -.->|"contains"| MemoryNode["MemoryNode"]
    MemoryNode -- "is a" --> MemoryEntry
    MemoryEntry -.->|"typed by"| MemoryCategory
```
Sources: [crates/jcode-base/src/memory.rs:33-36](), [crates/jcode-base/src/memory_agent.rs:22-27]()

For details on `MemoryEntry` lifecycles, embeddings (`jcode-embedding`), similarity cascade retrieval via `MemoryGraph`, sidecar verification, reranking, confidence decay, and judge metrics, see **[Memory Manager and Memory Agent](#6.2)**.

---

## Child Pages
*   **[Compaction and Context Budget](#6.1)**: `jcode-compaction-core` and compaction manager token budget tracking, reactive/proactive/semantic modes, hard compaction, and emergency truncation.
*   **[Memory Manager and Memory Agent](#6.2)**: Technical details on `MemoryEntry` lifecycle, embeddings, `MemoryGraph` retrieval, sidecar verification, `memory_rerank`, and confidence decay.

---

# Page: Compaction and Context Budget

# Compaction and Context Budget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent/compaction.rs](crates/jcode-app-core/src/agent/compaction.rs)
- [crates/jcode-app-core/src/tool/conversation_search.rs](crates/jcode-app-core/src/tool/conversation_search.rs)
- [crates/jcode-base/src/compaction.rs](crates/jcode-base/src/compaction.rs)
- [crates/jcode-base/src/compaction_tests.rs](crates/jcode-base/src/compaction_tests.rs)
- [crates/jcode-base/src/memory_prompt.rs](crates/jcode-base/src/memory_prompt.rs)
- [crates/jcode-base/src/process_memory.rs](crates/jcode-base/src/process_memory.rs)
- [crates/jcode-base/src/runtime_memory_log.rs](crates/jcode-base/src/runtime_memory_log.rs)
- [crates/jcode-base/src/runtime_memory_log_tests.rs](crates/jcode-base/src/runtime_memory_log_tests.rs)
- [crates/jcode-base/src/session/memory_profile.rs](crates/jcode-base/src/session/memory_profile.rs)
- [crates/jcode-base/src/session/storage_paths.rs](crates/jcode-base/src/session/storage_paths.rs)
- [crates/jcode-compaction-core/Cargo.toml](crates/jcode-compaction-core/Cargo.toml)
- [crates/jcode-compaction-core/src/lib.rs](crates/jcode-compaction-core/src/lib.rs)
- [crates/jcode-provider-bedrock/README.md](crates/jcode-provider-bedrock/README.md)
- [crates/jcode-provider-bedrock/src/lib.rs](crates/jcode-provider-bedrock/src/lib.rs)
- [crates/jcode-provider-bedrock/src/tests.rs](crates/jcode-provider-bedrock/src/tests.rs)
- [crates/jcode-provider-core/src/lib_tests.rs](crates/jcode-provider-core/src/lib_tests.rs)
- [crates/jcode-provider-core/src/saved_account_route_tests.rs](crates/jcode-provider-core/src/saved_account_route_tests.rs)
- [crates/jcode-provider-openai-runtime/src/native_compaction.rs](crates/jcode-provider-openai-runtime/src/native_compaction.rs)
- [crates/jcode-tui/src/tui/app/debug_profile.rs](crates/jcode-tui/src/tui/app/debug_profile.rs)
- [src/cli/dispatch_tests.rs](src/cli/dispatch_tests.rs)

</details>



The purpose of this section is to document `jcode-compaction-core` and the broader context management machinery in `jcode`. This subsystem tracks token budgets, executes reactive, proactive, and semantic compaction strategies, manages hard compaction and emergency truncation, interfaces with native provider compaction features, and performs process-level memory accounting.

---

## Token Budget Tracking and Thresholds

The `CompactionManager` tracks token usage against a budget defined by the provider's context window (defaulting to 200,000 tokens) [crates/jcode-compaction-core/src/lib.rs:5-6](). It relies on several fixed thresholds and stats accumulators to determine when context reduction is required:

| Threshold / Constant | Value | Role & Action |
|:---|:---|:---|
| `COMPACTION_THRESHOLD` | 80% | Triggers background summarization to stay comfortably within the window [crates/jcode-compaction-core/src/lib.rs:8-9](). |
| `CRITICAL_THRESHOLD` | 95% | Triggers synchronous `hard_compact` (dropping older messages) to prevent API failure [crates/jcode-compaction-core/src/lib.rs:11-13](). |
| `MANUAL_COMPACT_MIN_THRESHOLD` | 10% | Minimum context usage required to permit manual `/compact` requests [crates/jcode-compaction-core/src/lib.rs:15-16](). |
| `RECENT_TURNS_TO_KEEP` | 10 | Preserves the last 10 turns verbatim during normal background compaction [crates/jcode-compaction-core/src/lib.rs:18-19](). |
| `MIN_TURNS_TO_KEEP` | 2 | Absolute floor of turns retained during emergency truncation [crates/jcode-compaction-core/src/lib.rs:21-22](). |
| `SYSTEM_OVERHEAD_TOKENS` | ~18,000 | Accounts for the system prompt and ~50 built-in tool definitions that consume context outside message transcripts [crates/jcode-compaction-core/src/lib.rs:60-63](). |

The manager tracks token metrics via `CompactionStats`, weighing estimated tokens against observed input tokens returned by the LLM provider [crates/jcode-compaction-core/src/lib.rs:122-132](). Incremental character counting is managed through `ActiveCharEstimate` in `crates/jcode-base/src/compaction.rs` to avoid full history rescans on every turn [crates/jcode-base/src/compaction.rs:82-127]().

```mermaid
graph TD
    subgraph "Natural Language Space: Turn Execution"
        A["Agent::run_turn"] --> B["CompactionManager::ensure_context_fits"]
        B --> C{"Check Effective Tokens vs Budget"}
    end

    subgraph "Code Entity Space: Threshold Evaluation"
        C -- "Usage >= 80% COMPACTION_THRESHOLD" --> D["Reactive / Proactive Summarization"]
        C -- "Usage >= 95% CRITICAL_THRESHOLD" --> E["hard_compact_with / Emergency Truncation"]
        D --> F["Emit CompactionEvent"]
        E --> F
        F --> G["Update Summary & Cache"]
    end
```
**Sources:** [crates/jcode-compaction-core/src/lib.rs:5-22](), [crates/jcode-compaction-core/src/lib.rs:60-63](), [crates/jcode-compaction-core/src/lib.rs:122-132](), [crates/jcode-base/src/compaction.rs:82-127]().

---

## Compaction Modes

`jcode` supports multiple distinct strategies for identifying when context needs to be condensed:

1. **Reactive Mode**: Triggers compaction strictly when `effective_tokens` exceed `COMPACTION_THRESHOLD` (80%) of the model's budget [crates/jcode-compaction-core/src/lib.rs:8-9]().
2. **Proactive Mode**: Employs an Exponentially Weighted Moving Average (EWMA) over a `TOKEN_HISTORY_WINDOW` of 20 turns to predict trajectory and compact *before* hitting hard boundaries [crates/jcode-compaction-core/src/lib.rs:65-66]().
3. **Semantic Mode**: Utilizes a rolling window of per-turn embeddings (`EMBEDDING_HISTORY_WINDOW` = 10) examining the first 512 characters of each message to detect structural topic shifts and compact cluster boundaries [crates/jcode-compaction-core/src/lib.rs:68-72]().

**Sources:** [crates/jcode-compaction-core/src/lib.rs:8-9](), [crates/jcode-compaction-core/src/lib.rs:65-72]().

---

## Hard Compaction and Emergency Truncation

When context exceeds 95% or a provider issues a 413 "Payload Too Large" error, the system initiates emergency recovery:

*   **Hard Compact (`hard_compact_with`)**: Drops old message blocks while retaining a minimum floor (`MIN_TURNS_TO_KEEP` = 2) [crates/jcode-compaction-core/src/lib.rs:11-13](), [crates/jcode-compaction-core/src/lib.rs:21-22]().
*   **Tool Result Truncation**: Individual tool outputs are capped at `EMERGENCY_TOOL_RESULT_MAX_CHARS` (4,000 characters) [crates/jcode-compaction-core/src/lib.rs:24-25]().
*   **Image Budgeting**: Images are assigned a flat `IMAGE_TOKEN_COST` (1,600 tokens) rather than raw base64 length to prevent premature inflation of token metrics [crates/jcode-compaction-core/src/lib.rs:57-58](). Raw image payloads are truncated to `EMERGENCY_IMAGE_MAX_CHARS` (1,024 characters) during emergency recovery [crates/jcode-compaction-core/src/lib.rs:27-31]().
*   **Payload Image Character Budget**: Target transcript limits are set under `PAYLOAD_IMAGE_CHAR_BUDGET` (12 MB) when recovering from provider payload size limits [crates/jcode-compaction-core/src/lib.rs:36-40]().

```mermaid
classDiagram
    class CompactionManager {
        +usize token_budget
        +VecDeque token_history
        +Option~Summary~ summary
        +ensure_context_fits(messages) CompactionAction
        +hard_compact_with(messages) Vec~Message~
    }

    class Summary {
        +String text
        +Option~String~ openai_encrypted_content
        +usize covers_up_to_turn
    }

    class CompactionEvent {
        +String trigger
        +Option~u64~ tokens_saved
        +Option~usize~ messages_compacted
    }

    CompactionManager --> Summary : "stores/produces"
    CompactionManager --> CompactionEvent : "emits"
```
**Sources:** [crates/jcode-compaction-core/src/lib.rs:11-40](), [crates/jcode-compaction-core/src/lib.rs:57-58]().

---

## Native Provider Compaction and Summarization

For backend providers supporting native state caching and state compaction (such as OpenAI's encrypted state blobs), the `Summary` struct holds an `openai_encrypted_content` payload [crates/jcode-compaction-core/src/lib.rs:89-94]().

*   **Encrypted State Precedence**: When an encrypted native state blob is present from the provider, it takes precedence over the natural-language text summary during prompt reconstruction.
*   **Structured Prompting**: When manual summarization occurs, the manager renders a strict `SUMMARY_PROMPT` instructing the agent to divide state into clear Context, What we did, Current state, and User preferences blocks [crates/jcode-compaction-core/src/lib.rs:77-85]().

**Sources:** [crates/jcode-compaction-core/src/lib.rs:77-94]().

---

## Process Memory Accounting

Beyond LLM token budgets, `jcode` monitors its own OS and allocator resource consumption via `crates/jcode-base/src/process_memory.rs` to guard against runaway memory growth during long-running background sessions.

```mermaid
graph TD
    subgraph "Natural Language Space: Resource Monitoring"
        A["Background Turn / Daemon Lifecycle"] --> B["process_memory::snapshot"]
    end

    subgraph "Code Entity Space: Metrics Collection"
        B --> C["Read /proc/self/status"]
        C --> D["ProcessMemorySnapshot"]
        D --> E["rss_bytes / peak_rss_bytes / virtual_bytes"]
        D --> F["OsProcessMemoryInfo (pss_bytes, anon_huge_pages_bytes)"]
        D --> G["AllocatorInfo (jemalloc stats: allocated, active, resident)"]
    end
```

`ProcessMemorySnapshot` captures resident set size (`rss_bytes`), peak RSS (`peak_rss_bytes`), virtual memory (`virtual_bytes`), thread counts, and main stack sizes [crates/jcode-base/src/process_memory.rs:31-46](). On Linux systems, it extracts proportional set sizes (`OsProcessMemoryInfo` including `pss_anon_bytes`, `pss_file_bytes`, and `anon_huge_pages_bytes`) [crates/jcode-base/src/process_memory.rs:48-75]() alongside allocator statistics (e.g., jemalloc arenas, active and retained bytes) [crates/jcode-base/src/process_memory.rs:77-117](). Snapshots are maintained in a bounded ring buffer (`MEMORY_HISTORY`, capped at `MAX_HISTORY_SAMPLES` = 512 entries) for diagnostics and health reporting [crates/jcode-base/src/process_memory.rs:13-136]().

**Sources:** [crates/jcode-base/src/process_memory.rs:13-136]().

---

# Page: Memory Manager and Memory Agent

# Memory Manager and Memory Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/replace.rs](crates/jcode-app-core/src/tool/replace.rs)
- [crates/jcode-azure-auth/Cargo.toml](crates/jcode-azure-auth/Cargo.toml)
- [crates/jcode-azure-auth/src/lib.rs](crates/jcode-azure-auth/src/lib.rs)
- [crates/jcode-base/src/embedding.rs](crates/jcode-base/src/embedding.rs)
- [crates/jcode-base/src/memory.rs](crates/jcode-base/src/memory.rs)
- [crates/jcode-base/src/memory/pending.rs](crates/jcode-base/src/memory/pending.rs)
- [crates/jcode-base/src/memory_agent.rs](crates/jcode-base/src/memory_agent.rs)
- [crates/jcode-base/src/memory_agent_tests.rs](crates/jcode-base/src/memory_agent_tests.rs)
- [crates/jcode-base/src/memory_judge_metrics.rs](crates/jcode-base/src/memory_judge_metrics.rs)
- [crates/jcode-base/src/memory_log.rs](crates/jcode-base/src/memory_log.rs)
- [crates/jcode-base/src/memory_rerank.rs](crates/jcode-base/src/memory_rerank.rs)
- [crates/jcode-base/src/memory_tests.rs](crates/jcode-base/src/memory_tests.rs)
- [crates/jcode-base/src/provider/bedrock.rs](crates/jcode-base/src/provider/bedrock.rs)
- [crates/jcode-base/src/sidecar.rs](crates/jcode-base/src/sidecar.rs)
- [crates/jcode-embedding/Cargo.toml](crates/jcode-embedding/Cargo.toml)
- [crates/jcode-embedding/src/lib.rs](crates/jcode-embedding/src/lib.rs)
- [crates/jcode-notify-email/Cargo.toml](crates/jcode-notify-email/Cargo.toml)
- [crates/jcode-notify-email/src/lib.rs](crates/jcode-notify-email/src/lib.rs)
- [crates/jcode-pdf/Cargo.toml](crates/jcode-pdf/Cargo.toml)
- [crates/jcode-pdf/src/lib.rs](crates/jcode-pdf/src/lib.rs)
- [crates/jcode-productivity-core/examples/run.rs](crates/jcode-productivity-core/examples/run.rs)
- [crates/jcode-productivity-core/src/aggregate.rs](crates/jcode-productivity-core/src/aggregate.rs)
- [crates/jcode-productivity-core/src/dashboard.rs](crates/jcode-productivity-core/src/dashboard.rs)
- [crates/jcode-productivity-core/src/markdown.rs](crates/jcode-productivity-core/src/markdown.rs)
- [crates/jcode-productivity-core/src/scan.rs](crates/jcode-productivity-core/src/scan.rs)
- [crates/jcode-productivity-core/src/tests.rs](crates/jcode-productivity-core/src/tests.rs)
- [crates/jcode-provider-bedrock/Cargo.toml](crates/jcode-provider-bedrock/Cargo.toml)
- [crates/jcode-tui/src/tui/app/productivity.rs](crates/jcode-tui/src/tui/app/productivity.rs)
- [docs/SECURITY_DEPENDENCIES.md](docs/SECURITY_DEPENDENCIES.md)
- [scripts/security_preflight.sh](scripts/security_preflight.sh)
- [src/bin/memory_recall_bench.rs](src/bin/memory_recall_bench.rs)

</details>



The Memory Manager (`MemoryManager`) and Memory Agent (`MemoryAgent`) constitute a multi-layered persistent storage system designed to facilitate cross-session learning, long-term fact retention, and semantic context retrieval [crates/jcode-base/src/memory.rs:1-8](), [crates/jcode-base/src/memory_agent.rs:1-12](). Unlike short-term conversation context management handled by `CompactionManager`, this subsystem manages structured user preferences, project-specific entities, and facts across sessions using dense vector embeddings and graph-based traversal [crates/jcode-base/src/memory.rs:1-6](), [crates/jcode-base/src/memory_agent.rs:1-10]().

Sources: [crates/jcode-base/src/memory.rs:1-8](), [crates/jcode-base/src/memory_agent.rs:1-12]()

---

## Memory Entry Lifecycle

A `MemoryEntry` represents the fundamental atomic unit of long-term storage [crates/jcode-base/src/memory.rs:32-35](). Each entry tracks its raw text content, categorical classification, trust level, and a dynamic confidence score [src/bin/memory_recall_bench.rs:61-77]().

### Memory Categories, Trust Levels, and Scopes
| Property | Type / Values | Description |
| :--- | :--- | :--- |
| `MemoryCategory` | `Fact`, `Preference`, `Correction`, `Entity` | Distinguishes the semantic role of the stored item [crates/jcode-base/src/memory.rs:32-35](). |
| `TrustLevel` | `High`, `Medium`, `Low` | Source trust level: User-stated (`High`), Observed (`Medium`), or Inferred (`Low`) [crates/jcode-base/src/memory.rs:32-35](). |
| `Confidence` | `f32` (0.0 to 1.0) | Reflects the system's certainty in the validity of the memory entry [src/bin/memory_recall_bench.rs:74](). |
| `MemoryScope` | Project vs. Global | Scoped either to the current working directory or user-level identity across all workspaces [crates/jcode-base/src/memory.rs:3-6](). |

Sources: [crates/jcode-base/src/memory.rs:3-35](), [src/bin/memory_recall_bench.rs:61-77]()

---

## Embedding-Based Similarity Search (`jcode-embedding`)

The system uses a pluggable embedding backend architecture to perform dense semantic vector search [crates/jcode-base/src/memory.rs:152-168](), [src/bin/memory_recall_bench.rs:6-7]().

### Embedder Implementation and Vector Spaces
- **Local ONNX Model**: The embedding subsystem uses a bundled `all-MiniLM-L6-v2` model executed via `tract` [crates/jcode-embedding/src/lib.rs:10-15](), [src/bin/memory_recall_bench.rs:6-7]().
- **Model Tagging**: Every stored embedding is tagged with a `model_id` (e.g., `minilm-l6-v2`) [crates/jcode-base/src/memory.rs:154-162](). Dense similarity computations strictly compare vectors sharing identical model IDs to prevent vector-space corruption [crates/jcode-base/src/memory.rs:154-167]().
- **Batch Cosine Similarity**: Raw passages are tokenized and processed through `embed_passage_active` before scoring via `batch_cosine_similarity` [crates/jcode-base/src/memory.rs:154-162](), [src/bin/memory_recall_bench.rs:174]().

Sources: [crates/jcode-base/src/memory.rs:152-177](), [crates/jcode-embedding/src/lib.rs:10-205](), [src/bin/memory_recall_bench.rs:6-7]()

---

## Cascade Retrieval via `MemoryGraph`

Beyond flat vector distance, `jcode` organizes memory entries inside a `MemoryGraph` (`MemoryGraph`), capturing semantic linkages, clusters, and supersession chains [src/bin/memory_recall_bench.rs:5-6]().

### Graph Topology and Cascade Steps
- **Node & Edge Relations**: Memories form nodes interconnected by directed edges (`EdgeKind`), such as `InCluster`, `RelatesTo`, `DerivedFrom`, and `Supersedes` [src/bin/memory_recall_bench.rs:127-138]().
- **Cascade Retrieval Pipeline**:
  1. **Seed Extraction**: `dense_retrieve` queries the embedding index to acquire the top-$k$ candidate nodes [src/bin/memory_recall_bench.rs:162-181]().
  2. **1-Hop Graph Expansion**: The graph traverses recall-useful edges (`relates_to`, `derived_from`, `supersedes`) to discover adjacent connected memories [src/bin/memory_recall_bench.rs:81-84](), [src/bin/memory_recall_bench.rs:121-138]().
  3. **Gap Factor Filtering**: Applies `GAP_FACTOR` (default `0.25`) to drop candidate scores falling off the steep tail of the similarity distribution [src/bin/memory_recall_bench.rs:33-34](), [src/bin/memory_recall_bench.rs:162-181]().

Title: Natural Language Query to Code Entity Resolution
```mermaid
graph TD
    NaturalLanguageQuery[""NaturalLanguageQuery: User Intent""] --> embed_passage_active[""embedding::embed_passage_active""]
    embed_passage_active --> dense_retrieve[""MemoryGraph::dense_retrieve""]
    dense_retrieve --> expand_edges[""Corpus::expand_edges (RelatesTo / DerivedFrom)""]
    expand_edges --> score_and_filter[""score_and_filter (GapFactor=0.25)""]
    score_and_filter --> MemoryEntryCandidates[""MemoryEntry Candidates""]

    subgraph CodeEntitySpace ["Code Entity Space"]
        embed_passage_active
        dense_retrieve
        expand_edges
        score_and_filter
        MemoryEntryCandidates
    end
```
Sources: [crates/jcode-base/src/memory.rs:1-35](), [src/bin/memory_recall_bench.rs:5-181]()

---

## Sidecar Verification and Listwise Reranking

Because hybrid retrieval can pull broad candidate sets with suboptimal ordering, top candidates undergo listwise LLM reranking [crates/jcode-base/src/memory_rerank.rs:1-12]().

### Reranking Mechanism
- **Listwise LLM Reranker**: Fed the focused user query and all candidate entries in a single prompt using `LLM_RERANK_SYSTEM`, the model returns a ranked JSON array of candidate indices [crates/jcode-base/src/memory_rerank.rs:27-31](), [crates/jcode-base/src/memory_rerank.rs:109-121]().
- **Backend Selection**: `Sidecar` automatically selects the optimal fast model (`gpt-5.6-luna` for OpenAI/Codex credentials, `claude-haiku-4-5-20251001` for Claude, or the active provider fork) [crates/jcode-base/src/sidecar.rs:1-25](), [crates/jcode-base/src/sidecar.rs:126-152]().
- **Failure Resilience**: Transient API failures trigger a backoff (`TRANSIENT_FAILURE_BACKOFF`), while permanent misconfigurations are reported once through event logging [crates/jcode-base/src/memory_rerank.rs:32-75]().

Sources: [crates/jcode-base/src/memory_rerank.rs:1-150](), [crates/jcode-base/src/sidecar.rs:1-152]()

---

## Pending Pipeline (`PENDING_MEMORY`)

The integration between the background memory agent and the main interactive agent loop relies on an asynchronous `PendingMemory` buffer [crates/jcode-base/src/memory.rs:45-51](), [crates/jcode-base/src/memory_agent.rs:113-147]().

### Data Flow and Injection
- **Non-blocking Context Update**: During user turn execution, `update_context_sync_with_dir` forwards session messages to the background `MemoryAgent` without blocking the UI or inference thread [crates/jcode-base/src/memory_agent.rs:115-141]().
- **Fresh User Turn Consumption**: `take_pending_memory_for_project` consumes the verified memory payload exclusively at the start of a fresh user turn [crates/jcode-base/src/memory.rs:52-54](). Tool result continuations do not re-trigger redundant embedding lookups [crates/jcode-base/src/memory_agent.rs:115-141]().

Title: Asynchronous Memory Pipeline Integration
```mermaid
graph TD
    AppRunTurn[""App::run_turn (turn_memory.rs)""] -->|""update_context_sync_with_dir""| MemoryAgentHandle[""MemoryAgentHandle (memory_agent.rs)""]
    MemoryAgentHandle -->|""mpsc::Sender<AgentMessage>""| MemoryAgentRun[""MemoryAgent::run""]
    MemoryAgentRun -->|""dense_retrieve & Sidecar rerank""| set_pending_memory[""set_pending_memory (pending.rs)""]
    set_pending_memory -->|""Async Buffer Storage""| take_pending_memory_for_project[""take_pending_memory_for_project""]
    take_pending_memory_for_project -->|""Prompt Injection""| AppRunTurn

    subgraph CoreExecutables ["Core Executables"]
        AppRunTurn
        MemoryAgentHandle
        MemoryAgentRun
        set_pending_memory
        take_pending_memory_for_project
    end
```
Sources: [crates/jcode-base/src/memory_agent.rs:105-157](), [crates/jcode-base/src/memory/pending.rs:1-60]()

---

## Confidence Decay and Maintenance

To prevent graph pollution and stale facts, the `MemoryAgent` runs background maintenance cycles [crates/jcode-base/src/memory_agent.rs:1-32]().

### Maintenance Operations
- **Confidence Decay & Reinforcement**: Strengthens verified memories and decays unreferenced or contradicted entries over time [crates/jcode-base/src/memory_agent.rs:23-32]().
- **Cluster Refinement**: Periodic maintenance intervals reorganize entity clusters and infer shared tags [crates/jcode-base/src/memory_agent.rs:23-32]().
- **Final Transcript Extraction**: At session completion, `run_final_extraction` distills permanent facts from the session transcript if sidecar LLM judge access is available [crates/jcode-base/src/memory_agent.rs:88-104]().

Sources: [crates/jcode-base/src/memory_agent.rs:23-104]()

---

## Judge Metrics

The memory evaluation suite tracks retrieval and consensus judge metrics to gauge regression [src/bin/memory_recall_bench.rs:1-17]().

### Performance Tracking
- **Recall@k and MRR**: Evaluates whether relevant memories successfully reach the top candidate window before sidecar reranking [src/bin/memory_recall_bench.rs:14-16]().
- **nDCG**: Measures the graded relevance ordering produced by the listwise LLM reranker [src/bin/memory_recall_bench.rs:14-16]().
- **Cost Accounting**: The offline benchmark tracks LLM usage (`LLM_CALLS`, `LLM_PROMPT_TOK`, `LLM_OUTPUT_TOK`) for cost-accuracy trade-off evaluations [src/bin/memory_recall_bench.rs:38-43]().

Sources: [src/bin/memory_recall_bench.rs:1-43]()

---

# Page: Swarm Multi-Agent Coordination

# Swarm Multi-Agent Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server.rs](crates/jcode-app-core/src/server.rs)
- [crates/jcode-app-core/src/server/client_session.rs](crates/jcode-app-core/src/server/client_session.rs)
- [crates/jcode-app-core/src/server/client_session_tests.rs](crates/jcode-app-core/src/server/client_session_tests.rs)
- [crates/jcode-app-core/src/server/comm_session.rs](crates/jcode-app-core/src/server/comm_session.rs)
- [crates/jcode-app-core/src/server/comm_session_tests.rs](crates/jcode-app-core/src/server/comm_session_tests.rs)
- [crates/jcode-app-core/src/server/debug_session_admin.rs](crates/jcode-app-core/src/server/debug_session_admin.rs)
- [crates/jcode-app-core/src/server/headless.rs](crates/jcode-app-core/src/server/headless.rs)
- [crates/jcode-app-core/src/server/swarm.rs](crates/jcode-app-core/src/server/swarm.rs)
- [crates/jcode-app-core/src/tool/communicate.rs](crates/jcode-app-core/src/tool/communicate.rs)
- [crates/jcode-app-core/src/tool/communicate_tests.rs](crates/jcode-app-core/src/tool/communicate_tests.rs)
- [crates/jcode-base/src/prompt/swarm_prompt.md](crates/jcode-base/src/prompt/swarm_prompt.md)
- [crates/jcode-tui/src/tui/ui_tests/prepare.rs](crates/jcode-tui/src/tui/ui_tests/prepare.rs)

</details>



## Purpose and Scope
This page provides a high-level overview of the `jcode` Swarm multi-agent coordination system. The Swarm architecture enables multiple autonomous agents to collaborate on complex engineering tasks by parallelizing work across sessions, managing a shared task graph, and communicating out-of-band via the server [crates/jcode-app-core/src/server.rs:56-65](). 

For deep technical details, refer to the child pages:
- [Swarm Roles and Session Spawning](#7.1) — Coordinator vs. worker roles, `comm_spawn` for sessions, and lifecycle management.
- [Inter-Agent Communication](#7.2) — Message routing, broadcast/channel/DM modes, wake semantics, and conflict detection.
- [Plan DAG and Task Scheduling](#7.3) — Task DAG model, scheduling, simulation, and TUI views.

Sources: [crates/jcode-app-core/src/server.rs:56-65](), [crates/jcode-app-core/src/server/swarm.rs:1-123]()

---

## System Architecture and Roles
The swarm architecture is built on a server-client model where the server manages global swarm state, including membership, shared context, and plan versioning [crates/jcode-app-core/src/server/swarm.rs:79-86](). The system is structured around a **Task DAG (Directed Acyclic Graph)** abstraction where agents function as fungible workers executing, decomposing, and verifying nodes [crates/jcode-app-core/src/tool/communicate.rs:56-70]().

### Coordinator and Worker Roles
- **Coordinator**: A root-level session that owns the shared swarm-level plan (`VersionedPlan`), approves updates, and coordinates high-level goals [crates/jcode-app-core/src/server/comm_session.rs:1-20]().
- **Agents (Workers)**: Sessions that execute parallel tasks, propose plan updates, and report completion [crates/jcode-app-core/src/server/swarm.rs:39-58](). Workers run headless or attached, reporting back via `report_back_to_session_id` [crates/jcode-app-core/src/server/headless.rs:37-55]().
- **Lifecycle States**: Swarm members transition through states such as `spawned`, `ready`, `running`, `blocked`, `completed`, `failed`, `stopped`, and `crashed` [crates/jcode-app-core/src/server/swarm.rs:163-172]().

For details on role assignment and session initialization, see [Swarm Roles and Session Spawning](#7.1).

### Natural Language to Code Entity Mapping: Swarm Control
The following diagram bridges conceptual swarm control terms to Rust code entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserOrCoordinator"]
        TaskPlan["TaskDAGPlan"]
        SubAgent["WorkerAgentNode"]
    end

    subgraph "CodeEntitySpace"
        SrvMem["SwarmMember (crates/jcode-app-core/src/server/swarm.rs:30)"]
        VPlan["VersionedPlan (crates/jcode-app-core/src/server/comm_session.rs:8)"]
        MutRuntime["SwarmMutationRuntime (crates/jcode-app-core/src/server.rs:91)"]
    end

    User -->|"commands"| MutRuntime
    TaskPlan -->|"serialized as"| VPlan
    SubAgent -->|"represented by"| SrvMem
```
Sources: [crates/jcode-app-core/src/server.rs:91](), [crates/jcode-app-core/src/server/swarm.rs:30-42](), [crates/jcode-app-core/src/server/comm_session.rs:1-15]()

---

## Inter-Agent Communication
Agents communicate out-of-band through server-managed mechanisms rather than repository files [crates/jcode-app-core/src/tool/communicate.rs:107-120](). 
- **Routing Modes**: Supports point-to-point Direct Messages (DMs), topic channels, and swarm-wide broadcasts (`broadcast_swarm_status`) [crates/jcode-app-core/src/server/swarm.rs:79-86]().
- **Conflict Detection**: Tracks file touches across sessions to notify agents of overlapping edits and prevent concurrency issues [crates/jcode-app-core/src/server/client_session.rs:148-151]().

For details on message routing, wake semantics, and the blackboard, see [Inter-Agent Communication](#7.2).

### Natural Language to Code Entity Mapping: Communication Flow
```mermaid
graph LR
    subgraph "CommunicationIntent"
        Broadcast["TellEveryone"]
        TaskControl["WakeOrResumeWorker"]
    end

    subgraph "ServerHandlers"
        CmdBroadcast["broadcast_swarm_status (crates/jcode-app-core/src/server/swarm.rs:80)"]
    end

    subgraph "Protocol"
        SEvent["ServerEvent (crates/jcode-app-core/src/protocol.rs:102)"]
    end

    Broadcast -->|"triggers"| CmdBroadcast
    CmdBroadcast -->|"emits"| SEvent
```
Sources: [crates/jcode-app-core/src/server/swarm.rs:79-86](), [crates/jcode-app-core/src/server.rs:100-103]()

---

## Plan DAG and Task Scheduling
The swarm plan is a server-level object scoped by `swarm_id` rather than a private session todo list [crates/jcode-app-core/src/server/comm_plan.rs:1-10](). 
- **Task Scheduling**: The DAG scheduler evaluates task dependencies and automatically dispatches ready tasks to available workers [crates/jcode-app-core/src/tool/communicate.rs:56-69]().
- **Prompt Guidance**: Prompts guide workers to take scoped tasks with clear acceptance checks while avoiding redundant verification roles [crates/jcode-base/src/prompt/swarm_prompt.md:21-31]().

For details on DAG mechanics, simulation, and TUI views, see [Plan DAG and Task Scheduling](#7.3).

Sources: [crates/jcode-app-core/src/server/comm_plan.rs:1-10](), [crates/jcode-base/src/prompt/swarm_prompt.md:21-31]()

---

## Persistence and Recovery
Swarm state is designed to survive server reloads and unexpected crashes:
- **Snapshot Persistence**: Swarm state and versioned plans are snapshotted and loaded via `load_runtime_state` and `persist_swarm_state` [crates/jcode-app-core/src/server.rs:92-97]().
- **Heartbeats and Stale Sweeps**: Tasks emit periodic heartbeats; if a worker fails to heartbeat within timeout thresholds, the task is marked stale and reclaimed [crates/jcode-app-core/src/server/swarm.rs:163-170]().

Sources: [crates/jcode-app-core/src/server.rs:92-97](), [crates/jcode-app-core/src/server/swarm.rs:163-170]()

---

## Related Child Pages
- [Swarm Roles and Session Spawning](#7.1)
- [Inter-Agent Communication](#7.2)
- [Plan DAG and Task Scheduling](#7.3)

Sources: [crates/jcode-app-core/src/server.rs:56-97]()

---

# Page: Swarm Roles and Session Spawning

# Swarm Roles and Session Spawning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/build.rs](crates/jcode-app-core/src/build.rs)
- [crates/jcode-app-core/src/server/available_models_cache.rs](crates/jcode-app-core/src/server/available_models_cache.rs)
- [crates/jcode-app-core/src/server/background_tasks.rs](crates/jcode-app-core/src/server/background_tasks.rs)
- [crates/jcode-app-core/src/server/client_comm_message.rs](crates/jcode-app-core/src/server/client_comm_message.rs)
- [crates/jcode-app-core/src/server/debug_swarm_write.rs](crates/jcode-app-core/src/server/debug_swarm_write.rs)
- [crates/jcode-app-core/src/server/swarm_persistence.rs](crates/jcode-app-core/src/server/swarm_persistence.rs)
- [crates/jcode-app-core/src/server/swarm_persistence_tests.rs](crates/jcode-app-core/src/server/swarm_persistence_tests.rs)
- [crates/jcode-app-core/src/session_launch.rs](crates/jcode-app-core/src/session_launch.rs)
- [crates/jcode-base/src/bus.rs](crates/jcode-base/src/bus.rs)
- [crates/jcode-base/src/hooks.rs](crates/jcode-base/src/hooks.rs)
- [crates/jcode-base/src/provider/catalog_scheduler.rs](crates/jcode-base/src/provider/catalog_scheduler.rs)
- [crates/jcode-base/src/scratch_maintenance.rs](crates/jcode-base/src/scratch_maintenance.rs)
- [crates/jcode-base/src/terminal_launch.rs](crates/jcode-base/src/terminal_launch.rs)
- [crates/jcode-build-support/src/version_gc.rs](crates/jcode-build-support/src/version_gc.rs)
- [crates/jcode-terminal-launch/src/lib.rs](crates/jcode-terminal-launch/src/lib.rs)
- [crates/jcode-tui-render/src/swarm_gallery_tests.rs](crates/jcode-tui-render/src/swarm_gallery_tests.rs)
- [crates/jcode-tui/src/tui/app/terminal_title.rs](crates/jcode-tui/src/tui/app/terminal_title.rs)
- [crates/jcode-tui/src/tui/herdr.rs](crates/jcode-tui/src/tui/herdr.rs)
- [crates/jcode-tui/src/tui/ui_viewport_tests.rs](crates/jcode-tui/src/tui/ui_viewport_tests.rs)
- [docs/HERDR.md](docs/HERDR.md)
- [docs/SPAWN_HOOK.md](docs/SPAWN_HOOK.md)

</details>



## Purpose and Scope

This page describes the coordination layer of the `jcode` multi-agent swarm system. It covers agent role categorizations (Coordinator vs. Worker), the `SwarmMember` lifecycle state machine, candidate filtering for task assignment, session spawning mechanisms via `comm_spawn` for headed and headless sessions, terminal launch integration, and durable persistence/recovery state.

Sources: [crates/jcode-app-core/src/server/swarm_persistence.rs:1-179](), [crates/jcode-terminal-launch/src/lib.rs:1-76]()

---

## Swarm Roles and Member Lifecycle

The swarm operates using a structural division between a central **Coordinator** and distributed **Agents** (workers). This hierarchy ensures plan generation, review, and task distribution are centrally managed while execution scales horizontally.

| Role | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Coordinator** | Owns the shared swarm-level plan, reviews proposals, monitors task graphs, and assigns tasks. | [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:75-87]() |
| **Agent (Worker)** | Executes tasks in parallel, reports progress back to the coordinator, and completes assigned plan nodes. | [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:77-98]() |

### SwarmMember State Machine

Every participant in a swarm is tracked via the `SwarmMember` struct [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:77-98](). Its lifecycle status governs availability and task assignment routing:

| State | Description |
| :--- | :--- |
| `spawned` | Session created, initializing runtime and environment. |
| `ready` | Session is idle, healthy, and available for task assignment [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:159-159](). |
| `running` | Actively executing a task or tool invocation [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:84-84](). |
| `blocked` | Execution paused waiting on task dependencies or user interaction. |
| `completed` | Assigned task scope finished successfully. |
| `failed` | Unrecoverable error encountered during execution. |
| `stopped` | Session intentionally terminated or shut down [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:179-179](). |
| `crashed` | Unexpected server exit detected; recovered after reload while running [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:132-132](). |

### Drivable Auto-Worker Filtering

When an automatic task assignment request (`assign_next`) runs, `filter_swarm_agent_candidates` checks which members are eligible recipients [crates/jcode-app-core/src/server/comm_control.rs:51-66](). To prevent foreign human sessions (other independent users sharing the swarm network) from being auto-driven, members must satisfy `is_drivable_auto_worker`:
- `is_headless`: Spontaneous in-process background worker [crates/jcode-app-core/src/server/comm_control.rs:70-72]().
- Owned by the requesting coordinator (`report_back_to_session_id == req`), ensuring workers spawned by this coordinator are reusable [crates/jcode-app-core/src/server/comm_control.rs:70-72]().

Sources: [crates/jcode-app-core/src/server/comm_control.rs:51-83](), [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:77-98]()

---

## Session Spawning and Terminal Integration (`comm_spawn`)

Spawning is managed by the server runtime and supports two distinct operational modes: **Headless** (background execution) and **Headed** (interactive terminal windows).

### Headless Sessions
- **Creation**: Headless sessions are instantiated via background task runners, attaching provider runtimes and tool registries directly without a terminal UI attachment.
- **Presence Tracking**: The server monitors active headless workers to prevent premature idle daemon shutdowns.
- **Recovery**: Idle headless workers are marked as `stopped` upon server restart rather than eagerly restored, preventing indefinite resource leaks [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:144-182]().

### Headed Sessions and Terminal Commands
Headed sessions are launched by spawning new terminal processes (`TerminalCommand` / `SessionSpawnContext`) that connect back to the server instance [crates/jcode-terminal-launch/src/lib.rs:5-27](), [crates/jcode-app-core/src/session_launch.rs:36-48]().
- **Client Terminal Environment Snapshotting**: Because the server daemon is long-lived, environment variables identifying tmux, zellij, kitty, or display servers (`CLIENT_TERMINAL_ENV_VARS`) are snapshotted from the connecting client (`snapshot_client_terminal_env`) and re-exported (`apply_client_terminal_env`) to spawn/focus hooks [crates/jcode-terminal-launch/src/lib.rs:92-166](). This ensures spawned terminal windows open in the exact pane or tab the user is interacting with (addressing issue #405).
- **Spawn Hooks**: Configured via `[terminal] spawn_hook`, external commands take over terminal creation by receiving `JCODE_SPAWN_*` metadata variables [crates/jcode-base/src/terminal_launch.rs:13-37]().

Title: Swarm Spawning Logic Flow
```mermaid
graph TD
    subgraph "Request Space (Natural Language)"
        REQ["Spawn an agent to refactor parser tests"]
    end

    subgraph "Code Entity Space (jcode)"
        CHS["comm_spawn / handle_comm_spawn (crates/jcode-app-core/src/server/server.rs)"]
        SM["SwarmMember (crates/jcode-app-core/src/server/swarm_persistence_tests.rs)"]
        TC["TerminalCommand (crates/jcode-terminal-launch/src/lib.rs)"]
        SSC["SessionSpawnContext (crates/jcode-app-core/src/session_launch.rs)"]
    end

    REQ --> CHS
    CHS --> SM
    CHS --> TC
    TC --> SSC
```
Sources: [crates/jcode-terminal-launch/src/lib.rs:5-166](), [crates/jcode-app-core/src/session_launch.rs:36-87](), [crates/jcode-base/src/terminal_launch.rs:13-37]()

---

## VersionedPlan and Shared Context

Swarm coordination relies on a shared `VersionedPlan` task-DAG structure [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:34-74]().

- **Task Assignment Handlers**: Functions like `handle_comm_assign_next`, `handle_comm_assign_task`, and `handle_comm_task_control` manage task distribution across active participants [crates/jcode-app-core/src/server/comm_control.rs:1-187]().
- **Auto-Assignment Claims**: To prevent concurrent resolvers from stacking multiple tasks onto the same worker within high-frequency resolution windows, `try_claim_auto_assign_target` places a temporary in-process claim with an expiration TTL [crates/jcode-app-core/src/server/comm_control.rs:101-133]().

Title: Worker Candidate Filter & Task Assignment Flow
```mermaid
graph TD
    subgraph "Request Space (Natural Language)"
        REQ["Assign next queued task to an available swarm agent"]
    end

    subgraph "Code Entity Space (jcode)"
        Assign["handle_comm_assign_next (crates/jcode-app-core/src/server/comm_control.rs)"]
        Filt["filter_swarm_agent_candidates (crates/jcode-app-core/src/server/comm_control.rs)"]
        IsDrive["is_drivable_auto_worker (crates/jcode-app-core/src/server/comm_control.rs)"]
        Claim["try_claim_auto_assign_target (crates/jcode-app-core/src/server/comm_control.rs)"]
    end

    REQ --> Assign
    Assign --> Filt
    Filt --> IsDrive
    IsDrive --> Claim
```
Sources: [crates/jcode-app-core/src/server/comm_control.rs:51-133]()

---

## Swarm Persistence and Mutation State

Swarm state is durably persisted to disk to maintain coordination across daemon reloads and crashes.

- **Storage Paths**: State snapshots are serialized into `~/.jcode/state/swarm` (`SWARM_STATE_DIR`) [crates/jcode-app-core/src/server/swarm_persistence.rs:11-15]().
- **Concurrency Control**: `swarm_operation_lock` and `swarm_file_lock` synchronize asynchronous read/write snapshot operations using protected hash maps [crates/jcode-app-core/src/server/swarm_persistence.rs:23-58]().
- **Crash Recovery**: During state loading, members that were active in `running` status are transitioned to `crashed`, and their running task graph nodes are marked `running_stale` with a `stale_since_unix_ms` timestamp [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:30-141]().
- **Dormant Plan Retention**: Plans with no active work or assignments that remain unmodified past the retention window (default 7 days, governed by `DEFAULT_DORMANT_PLAN_RETENTION_SECS`) are pruned during startup [crates/jcode-app-core/src/server/swarm_persistence.rs:18-90]().

Sources: [crates/jcode-app-core/src/server/swarm_persistence.rs:11-90](), [crates/jcode-app-core/src/server/swarm_persistence_tests.rs:30-141]()

---

# Page: Inter-Agent Communication

# Inter-Agent Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent/idle_hibernation.rs](crates/jcode-app-core/src/agent/idle_hibernation.rs)
- [crates/jcode-app-core/src/agent/status.rs](crates/jcode-app-core/src/agent/status.rs)
- [crates/jcode-app-core/src/protocol_tests/comm_responses.rs](crates/jcode-app-core/src/protocol_tests/comm_responses.rs)
- [crates/jcode-app-core/src/server.rs](crates/jcode-app-core/src/server.rs)
- [crates/jcode-app-core/src/server/client_actions.rs](crates/jcode-app-core/src/server/client_actions.rs)
- [crates/jcode-app-core/src/server/client_actions_tests.rs](crates/jcode-app-core/src/server/client_actions_tests.rs)
- [crates/jcode-app-core/src/server/client_comm_channels.rs](crates/jcode-app-core/src/server/client_comm_channels.rs)
- [crates/jcode-app-core/src/server/client_comm_context.rs](crates/jcode-app-core/src/server/client_comm_context.rs)
- [crates/jcode-app-core/src/server/client_session.rs](crates/jcode-app-core/src/server/client_session.rs)
- [crates/jcode-app-core/src/server/client_session_tests.rs](crates/jcode-app-core/src/server/client_session_tests.rs)
- [crates/jcode-app-core/src/server/comm_control.rs](crates/jcode-app-core/src/server/comm_control.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/task_control.rs](crates/jcode-app-core/src/server/comm_control_tests/task_control.rs)
- [crates/jcode-app-core/src/server/comm_session.rs](crates/jcode-app-core/src/server/comm_session.rs)
- [crates/jcode-app-core/src/server/comm_session_tests.rs](crates/jcode-app-core/src/server/comm_session_tests.rs)
- [crates/jcode-app-core/src/server/comm_sync.rs](crates/jcode-app-core/src/server/comm_sync.rs)
- [crates/jcode-app-core/src/server/debug_session_admin.rs](crates/jcode-app-core/src/server/debug_session_admin.rs)
- [crates/jcode-app-core/src/server/headless.rs](crates/jcode-app-core/src/server/headless.rs)
- [crates/jcode-app-core/src/server/idle_hibernation.rs](crates/jcode-app-core/src/server/idle_hibernation.rs)
- [crates/jcode-app-core/src/server/live_turn.rs](crates/jcode-app-core/src/server/live_turn.rs)
- [crates/jcode-app-core/src/server/swarm.rs](crates/jcode-app-core/src/server/swarm.rs)
- [crates/jcode-app-core/src/server/tests.rs](crates/jcode-app-core/src/server/tests.rs)
- [crates/jcode-app-core/src/server/worker_revive.rs](crates/jcode-app-core/src/server/worker_revive.rs)
- [crates/jcode-app-core/src/tool/communicate.rs](crates/jcode-app-core/src/tool/communicate.rs)
- [crates/jcode-app-core/src/tool/communicate_tests.rs](crates/jcode-app-core/src/tool/communicate_tests.rs)
- [crates/jcode-app-core/src/tool/communicate_tests/input_format.rs](crates/jcode-app-core/src/tool/communicate_tests/input_format.rs)
- [crates/jcode-base/src/prompt/swarm_prompt.md](crates/jcode-base/src/prompt/swarm_prompt.md)
- [crates/jcode-base/src/recent_session_index.rs](crates/jcode-base/src/recent_session_index.rs)
- [crates/jcode-base/src/session_metrics.rs](crates/jcode-base/src/session_metrics.rs)
- [crates/jcode-protocol/src/comm_format.rs](crates/jcode-protocol/src/comm_format.rs)
- [crates/jcode-protocol/src/protocol_tests/comm_responses.rs](crates/jcode-protocol/src/protocol_tests/comm_responses.rs)
- [crates/jcode-swarm-core/src/lib.rs](crates/jcode-swarm-core/src/lib.rs)
- [crates/jcode-tui/src/tui/app/debug_script.rs](crates/jcode-tui/src/tui/app/debug_script.rs)
- [crates/jcode-tui/src/tui/app/remote/swarm_plan_core.rs](crates/jcode-tui/src/tui/app/remote/swarm_plan_core.rs)
- [crates/jcode-tui/src/tui/ui_tests/prepare.rs](crates/jcode-tui/src/tui/ui_tests/prepare.rs)

</details>



## Purpose and Scope
Inter-Agent Communication (Comm) provides the routing layer for messages, shared state, and synchronization between agents within a Swarm. It handles message delivery across session scopes (headed vs. headless), manages context propagation through a key-value blackboard system, tracks file access to prevent conflicts, and exposes these capabilities to agents via the `CommunicateTool` (named `swarm` in tool definitions) [crates/jcode-app-core/src/tool/communicate.rs:30-30]().

Sources: [crates/jcode-app-core/src/tool/communicate.rs:30-30]()

## Message Routing and Delivery (`comm_session` & `client_lightweight_control`)
The server routes communication requests via `handle_comm_message` and related handlers, supporting three primary delivery scopes: broadcast, channel-based, and direct messaging (DM) [crates/jcode-app-core/src/server/client_lightweight_control.rs:4-8]().

### Communication Scopes
| Scope | Implementation / Route | Target Audience |
| :--- | :--- | :--- |
| **Broadcast** | `CommDeliveryMode::Broadcast` | All members currently joined to the same `swarm_id`. |
| **Channel** | `handle_comm_subscribe_channel` / `handle_comm_message` | Sessions explicitly subscribed to a named channel via `channel_subscriptions` [crates/jcode-app-core/src/server/client_lightweight_control.rs:67-68](). |
| **Direct (DM)** | `to_session` parameter in `CommMessage` | A single specific `session_id` [crates/jcode-app-core/src/server/client_lightweight_control.rs:172-172](). |

### Wake Semantics and Target States
When a message is dispatched via `Request::CommMessage`, the server inspects the target agent's state to determine how to deliver it using `CommDeliveryMode` [crates/jcode-app-core/src/tool/communicate.rs:7-7]():
1. **Idle Target**: If the agent's `Mutex<Agent>` is unlocked and idle, the message is processed immediately.
2. **Busy Target**: If the agent is running or thinking, the message is queued as a `SoftInterrupt` in `SessionInterruptQueues` [crates/jcode-app-core/src/server/client_lightweight_control.rs:77-77]().
3. **Headless Target**: Delivered via the `event_tx` unbounded sender associated with the target's `SwarmMember` structure [crates/jcode-app-core/src/server/comm_session.rs:50-51]().
4. **Wake Parameter**: If `wake` is explicitly requested (`CommDeliveryMode::Wake`), the server forces a turn wake or resumption for idle agents [crates/jcode-app-core/src/tool/communicate_tests/input_format.rs:48-58]().

Sources: [crates/jcode-app-core/src/tool/communicate.rs:7-7](), [crates/jcode-app-core/src/server/client_lightweight_control.rs:4-8](), [crates/jcode-app-core/src/server/comm_session.rs:50-51]()

## Shared Context Blackboard (`CommShare` & `CommRead`)
The swarm maintains a distributed key-value store (`SharedContext`) enabling agents to coordinate without direct message chatter.
- **`CommShare`**: Inserts or updates a key-value pair in the shared context map, automatically broadcasting a `ServerEvent::Notification` update to peers [crates/jcode-app-core/src/server/client_lightweight_control.rs:130-152]().
- **`CommRead`**: Queries blackboard entries by key or retrieves all keys in the swarm scope [crates/jcode-app-core/src/server/client_lightweight_control.rs:153-167]().
- **`format_comm_context_entries`**: Formats key-value tuples into LLM-readable text, tracking the reporting agent's identity [crates/jcode-protocol/src/comm_format.rs:82-96]().

### Blackboard Interaction Flow
```mermaid
sequenceDiagram
    participant AgentA as "Agent_A [CommunicateTool]"
    participant Server as "Server [handle_comm_share]"
    participant Blackboard as "SharedContext [HashMap]"
    participant AgentB as "Agent_B [Peer]"

    AgentA->>Server: "Request::CommShare(key, value)"
    Note over Server: "crates/jcode-app-core/src/server/client_comm.rs"
    Server->>Blackboard: "Insert/Update key-value"
    Server->>Server: "record_swarm_event(ContextUpdate)"
    Server->>AgentB: "ServerEvent::Notification(SharedContext)"
    Server->>AgentA: "ServerEvent::Ack"
```
Sources: [crates/jcode-app-core/src/server/client_lightweight_control.rs:130-152](), [crates/jcode-protocol/src/comm_format.rs:82-96]()

## File Touch Tracking and Conflict Notifications
Swarm members record file access to mitigate overlapping edits and race conditions.
- **`files_touched`**: Maintained within `AgentInfo` and `SwarmMember` structures to record paths modified by each agent [crates/jcode-protocol/src/comm_format.rs:150-150](), [crates/jcode-app-core/src/server/comm_control.rs:53-76]().
- **`FileTouchService`**: Intercepts file modification tools (e.g., `write`, `edit`) to update session access history [crates/jcode-app-core/src/server/client_lightweight_control.rs:66-66]().
- **Conflict Notifications**: When a duplicate or conflicting touch is identified across active members, the server injects warning notices or notifies the coordinator.

Sources: [crates/jcode-protocol/src/comm_format.rs:134-195](), [crates/jcode-app-core/src/server/comm_control.rs:53-76](), [crates/jcode-app-core/src/server/client_lightweight_control.rs:66-66]()

## Code Entity Mapping Diagram
The following diagram bridges natural language concepts of multi-agent coordination to concrete code entities in `jcode-app-core` and `jcode-protocol`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_BROADCAST["Broadcast Message"]
        NL_BLACKBOARD["Shared Blackboard"]
        NL_CONFLICT["File Conflict Check"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        R_MSG["Request::CommMessage (crates/jcode-protocol/src/lib.rs)"]
        H_SHARE["handle_comm_share (crates/jcode-app-core/src/server/client_lightweight_control.rs)"]
        SVC_TOUCH["FileTouchService (crates/jcode-app-core/src/server/client_lightweight_control.rs)"]
        MEMBER["SwarmMember (crates/jcode-app-core/src/server/comm_session.rs)"]
    end

    NL_BROADCAST --> R_MSG
    R_MSG --> MEMBER
    NL_BLACKBOARD --> H_SHARE
    H_SHARE --> SVC_TOUCH
    NL_CONFLICT --> SVC_TOUCH
```
Sources: [crates/jcode-app-core/src/server/client_lightweight_control.rs:66-76](), [crates/jcode-app-core/src/server/comm_session.rs:50-51]()

## System Integration Diagram
This diagram maps communication data flows to specific server runtime structures and controllers.

```mermaid
graph TD
    subgraph ServerStateSpace["Server State Space"]
        S_MEM["SwarmMember (crates/jcode-app-core/src/server/comm_control.rs)"]
        S_CTX["SharedContext (crates/jcode-app-core/src/server/client_lightweight_control.rs)"]
        S_PLN["VersionedPlan (crates/jcode-app-core/src/server/comm_session.rs)"]
    end

    subgraph LogicControllers["Logic Controllers"]
        HC_MSG["handle_comm_message"]
        HC_SHR["handle_comm_share"]
        HC_PLN["fetch_plan_status"]
    end

    subgraph AgentRuntimes["Agent Runtimes"]
        AG_A["Agent Session A (Mutex<Agent>)"]
        AG_B["Agent Session B (Headless)"]
    end

    AG_A -- "CommShare" --> HC_SHR
    HC_SHR -- "Update" --> S_CTX
    HC_SHR -- "Broadcast" --> AG_B

    AG_A -- "CommMessage" --> HC_MSG
    HC_MSG -- "Check State" --> S_MEM
    HC_MSG -- "SoftInterrupt" --> AG_B

    AG_A -- "CommPlanStatus" --> HC_PLN
    HC_PLN -- "Read Plan" --> S_PLN
```
Sources: [crates/jcode-app-core/src/server/comm_control.rs:32-76](), [crates/jcode-app-core/src/server/client_lightweight_control.rs:63-77](), [crates/jcode-app-core/src/tool/communicate.rs:148-161]()

## `comm_sync` and Status Synchronization
The `comm_sync` module handles status queries, summaries, and plan status synchronization across swarm members [crates/jcode-app-core/src/server/comm_sync.rs]() (imported via [crates/jcode-app-core/src/server/client_lightweight_control.rs:19-22]()).
- **`handle_comm_status`**: Aggregates member health, statuses (`ready`, `running`, `failed`, etc.), and activity ages [crates/jcode-protocol/src/comm_format.rs:134-195]().
- **`handle_comm_summary`**: Generates a consolidated summary of tool usage and progress across agents [crates/jcode-app-core/src/tool/communicate_tests/input_format.rs:174-197]().
- **`validate_swarm_tldr`**: Enforces strict summary requirements (`SWARM_TLDR_REQUIRED_OVER_CHARS`) for long payloads so UIs can render them cleanly collapsed [crates/jcode-swarm-core/src/lib.rs:13-49]().

Sources: [crates/jcode-protocol/src/comm_format.rs:134-195](), [crates/jcode-swarm-core/src/lib.rs:13-49](), [crates/jcode-app-core/src/server/client_lightweight_control.rs:19-22]()

---

# Page: Plan DAG and Task Scheduling

# Plan DAG and Task Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server/comm_control_tests.rs](crates/jcode-app-core/src/server/comm_control_tests.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/assign_busy_skip.rs](crates/jcode-app-core/src/server/comm_control_tests/assign_busy_skip.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/assign_double.rs](crates/jcode-app-core/src/server/comm_control_tests/assign_double.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/auto_worker_filter.rs](crates/jcode-app-core/src/server/comm_control_tests/auto_worker_filter.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/client_attached_dispatch.rs](crates/jcode-app-core/src/server/comm_control_tests/client_attached_dispatch.rs)
- [crates/jcode-app-core/src/server/comm_plan.rs](crates/jcode-app-core/src/server/comm_plan.rs)
- [crates/jcode-app-core/src/server/comm_plan_tests.rs](crates/jcode-app-core/src/server/comm_plan_tests.rs)
- [crates/jcode-app-core/src/server/swarm_todo_link.rs](crates/jcode-app-core/src/server/swarm_todo_link.rs)
- [crates/jcode-app-core/src/turn_cancel_registry.rs](crates/jcode-app-core/src/turn_cancel_registry.rs)
- [crates/jcode-plan/src/mermaid.rs](crates/jcode-plan/src/mermaid.rs)
- [crates/jcode-todo-policy/src/stages.rs](crates/jcode-todo-policy/src/stages.rs)
- [crates/jcode-todo-policy/src/store.rs](crates/jcode-todo-policy/src/store.rs)
- [crates/jcode-tui-render/examples/swarm_gallery_live.rs](crates/jcode-tui-render/examples/swarm_gallery_live.rs)
- [crates/jcode-tui-render/examples/swarm_gallery_preview.rs](crates/jcode-tui-render/examples/swarm_gallery_preview.rs)
- [crates/jcode-tui-render/src/swarm_gallery.rs](crates/jcode-tui-render/src/swarm_gallery.rs)
- [crates/jcode-tui-render/tests/swarm_gallery_fuzz_audit.rs](crates/jcode-tui-render/tests/swarm_gallery_fuzz_audit.rs)
- [crates/jcode-tui/src/tui/info_widget_swarm_background.rs](crates/jcode-tui/src/tui/info_widget_swarm_background.rs)
- [crates/jcode-tui/src/tui/info_widget_swarm_gallery.rs](crates/jcode-tui/src/tui/info_widget_swarm_gallery.rs)

</details>



This page covers the plan Directed Acyclic Graph (DAG) subsystem, task scheduling logic, simulation engine, server-side communication handlers (`comm_graph` / `comm_plan`), todo-to-plan linkage, and the TUI swarm gallery view in `jcode`.

---

## 1. DAG Model and Crate Decomposition (`jcode-plan`)

The `jcode-plan` crate defines the coordination data structures for swarm execution [crates/jcode-plan/src/lib.rs:1-152](). Unlike ephemeral session todos, swarm plans are shared state maintained across participants.

The core data structures include:
- `PlanItem`: Represents an individual task within a shared swarm plan, tracking content, status, priority, blocked-by dependencies, and assignments [crates/jcode-plan/src/lib.rs:19-33]().
- `SwarmTaskProgress`: Tracks durable execution progress metrics such as assignment metadata, checkpoints, heartbeats, and re-queue counts (`no_artifact_requeues`, `dead_assignee_reclaims`) [crates/jcode-plan/src/lib.rs:36-74]().
- `NodeMeta`: Side-map structure stored on `VersionedPlan` keyed by node ID, tracking task kind (`NodeKind`), parent relationships, gate status, planner attribution, and serialized `artifact_json` [crates/jcode-plan/src/lib.rs:116-146]().
- `VersionedPlan`: Container holding version numbers, participants, and items [crates/jcode-plan/src/lib.rs:148-152]().

The DAG engine model (`jcode_plan::dag`) operates independently of server wire formats [crates/jcode-plan/src/dag/mod.rs:1-117]():
- `Mode`: Presets (`Mode::Deep` vs. `Mode::Light`) controlling rigorous validation and gate enforcement (`requires_gates()`) [crates/jcode-plan/src/dag/mod.rs:36-49]().
- `NodeOrigin`: Tracks provenance (`Seed`, `Expand`, `Gap`, `Gate`) to measure machinery-generated growth versus initial user intent [crates/jcode-plan/src/dag/mod.rs:56-68]().
- `NodeKind`: Defines terminal action types (`Explore`, `Implement`, `Verify`, `Fix`, `Synthesize`, `Critique`), determining artifact contracts and automatic gate insertion [crates/jcode-plan/src/dag/mod.rs:69-102]().
- `ConfidenceLevel`: Parsed confidence rungs (`Low`, `Medium`, `High`) used by gate machinery to catch underexplored tasks [crates/jcode-plan/src/dag/mod.rs:118-172]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Swarm Plan and Tasks"] --> B["Deep vs Light Rigor"]
        B --> C["Confidence and Verification Gates"]
    end
    subgraph "Code Entity Space"
        D["jcode_plan::lib::VersionedPlan"] --> E["jcode_plan::dag::TaskGraph"]
        E --> F["jcode_plan::dag::Mode"]
        F --> G["jcode_plan::dag::ConfidenceLevel"]
    end
    A -.-> D
    B -.-> F
    C -.-> G
```

Sources: `crates/jcode-plan/src/lib.rs`, `crates/jcode-plan/src/dag/mod.rs`

---

## 2. Validated Graph Operations and Scheduling

Graph mutations in `jcode_plan::dag::ops` are append-style, owner-partitioned, and server-validated [crates/jcode-plan/src/dag/ops.rs:1-8](). Furthermore, the coordinator's todo list is bridged directly into plan lanes via `crates/jcode-app-core/src/server/swarm_todo_link.rs` [crates/jcode-app-core/src/server/swarm_todo_link.rs:1-187]().

Key operations include:
- `seed()`: Initializes or updates the DAG from a batch of node specs, verifying that dependencies resolve and no cycles are introduced [crates/jcode-plan/src/dag/ops.rs:19-76](). In `Mode::Deep`, it automatically inserts and maintains a root critique gate (`ensure_root_gate`) [crates/jcode-plan/src/dag/ops.rs:67-69]().
- `plan_items_from_todos()`: Converts open todo items into swarm plan items where each stage/group lane represents a distinct unit of parallel work [crates/jcode-app-core/src/server/swarm_todo_link.rs:40-76]().
- `expand_node()`: Decomposes a composite node into child tasks.
- `complete_node()`: Commits a node's output handoff artifact, enforcing owner validation (`DagError::NotOwner`) [crates/jcode-plan/src/dag/tests.rs:180-191]().

Scheduling and execution state are managed in `jcode_plan::dag::schedule`:
- `ready_nodes()`: Computes runnable tasks whose dependencies are fully satisfied (`NodeStatus::Done`) [crates/jcode-plan/src/dag/mod.rs:25-27]().
- `dispatch()`: Assigns an owner to a node and transitions its status from `Queued` to `Running` [crates/jcode-plan/src/dag/tests.rs:160-175]().
- `assemble_input()`: Combines upstream handoff artifacts into downstream input context [crates/jcode-plan/src/bridge.rs:180-181]().

Sources: `crates/jcode-plan/src/dag/ops.rs`, `crates/jcode-plan/src/dag/schedule.rs`, `crates/jcode-plan/src/dag/tests.rs`, `crates/jcode-app-core/src/server/swarm_todo_link.rs`

---

## 3. Bridge to Swarm Plans (`jcode-plan::bridge`)

To avoid maintaining two parallel runtimes, the server bridges between the validated engine graph (`TaskGraph`) and the live persisted structure (`VersionedPlan`) via `jcode_plan::bridge` [crates/jcode-plan/src/bridge.rs:1-10]().

- `to_task_graph()`: Lifts a `VersionedPlan` into a validated `TaskGraph`, mapping metadata, statuses, and typed `HandoffArtifact` structures [crates/jcode-plan/src/bridge.rs:94-119]().
- `apply_task_graph()`: Lowers a modified `TaskGraph` back into `VersionedPlan` items and `NodeMeta`, preserving non-engine attributes like `subsystem`, `file_scope`, and priority strings [crates/jcode-plan/src/bridge.rs:124-170]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Live Swarm Plan Data"] --> B["Engine Validation and Operations"]
    end
    subgraph "Code Entity Space"
        C["jcode_plan::bridge::to_task_graph"] --> D["jcode_plan::dag::TaskGraph"]
        D --> E["jcode_plan::bridge::apply_task_graph"]
        E --> F["jcode_plan::lib::VersionedPlan"]
    end
    A -.-> C
    B -.-> D
    F -.-> A
```

Sources: `crates/jcode-plan/src/bridge.rs`

---

## 4. Server Handlers (`comm_graph` and `comm_plan`)

Server-side handlers process task-DAG mutations requested by swarm participants (`comm_graph.rs` and `comm_plan.rs`) [crates/jcode-app-core/src/server/comm_graph.rs:1-10](), [crates/jcode-app-core/src/server/comm_plan.rs:1-40]().

- `plan_cycle_error()`: Validates that plan proposals form a strict DAG, rejecting cyclic dependency definitions with an informative user error [crates/jcode-app-core/src/server/comm_plan.rs:26-36]().
- `handle_comm_propose_plan`: Validates proposal structures, checks cyclicity, updates plan items securely, and broadcasts changes to participants [crates/jcode-app-core/src/server/comm_plan.rs:42-167]().
- `handle_comm_seed_graph`: Seeding handler that lifts the plan, invokes `dag::seed`, and verifies seeder coordination rights (`ensure_seeder_can_coordinate`) [crates/jcode-app-core/src/server/comm_graph.rs:1-121]().
- `claim_queued_node_for_actor`: Automatically claims unowned queued nodes for participants attempting mutations, supporting solo deep-mode agents [crates/jcode-app-core/src/server/comm_graph.rs:138-149]().
- Debug Swarm Commands: `swarm:clear_plan` and `swarm:clear_coordinator` commands allow administrative reset of stalled plan graphs and coordination locks (`maybe_handle_swarm_write_command`) [crates/jcode-app-core/src/server/debug_swarm_write.rs:19-126]().

Sources: `crates/jcode-app-core/src/server/comm_graph.rs`, `crates/jcode-app-core/src/server/comm_plan.rs`, `crates/jcode-app-core/src/server/debug_swarm_write.rs`, `crates/jcode-app-core/src/server/comm_plan_tests.rs`

---

## 5. TUI Rendering Pipeline (Swarm Gallery & Tiles)

The TUI visualizes swarm members, task progress, and activity through the `jcode-tui-render` and `jcode-tui` integration modules [crates/jcode-tui-render/src/swarm_gallery.rs:1-8]().

- `status_accent()` & `status_glyph()`: Map lifecycle statuses (`running`, `thinking`, `blocked`, `completed`) to specific accent colors and animated spinner frames (`STRIP_SPINNER_FRAMES`) [crates/jcode-tui-render/src/swarm_gallery.rs:17-84]().
- `members_to_gallery()`: Converts `SwarmMemberStatus` payloads into renderer-agnostic `GalleryMember` structures containing tasks, todo lists, and runtime metadata [crates/jcode-tui/src/tui/info_widget_swarm_gallery.rs:75-115]().
- Gallery Layouts: `render_swarm_gallery`, `render_swarm_panel`, and `render_swarm_strip` provide multi-column grids and strip representations for terminal viewports [crates/jcode-tui-render/examples/swarm_gallery_preview.rs:5-10]().

Sources: `crates/jcode-tui-render/src/swarm_gallery.rs`, `crates/jcode-tui/src/tui/info_widget_swarm_gallery.rs`, `crates/jcode-tui-render/examples/swarm_gallery_preview.rs`

---

# Page: Ambient Mode and Safety System

# Ambient Mode and Safety System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AMBIENT_MODE.md](docs/AMBIENT_MODE.md)
- [docs/MEMORY_ARCHITECTURE.md](docs/MEMORY_ARCHITECTURE.md)
- [docs/MEMORY_BUDGET.md](docs/MEMORY_BUDGET.md)
- [docs/MEMORY_INCIDENT_RUNBOOK.md](docs/MEMORY_INCIDENT_RUNBOOK.md)
- [docs/SAFETY_SYSTEM.md](docs/SAFETY_SYSTEM.md)
- [scripts/analyze_runtime_memory_log.py](scripts/analyze_runtime_memory_log.py)
- [scripts/test_analyze_runtime_memory_log.py](scripts/test_analyze_runtime_memory_log.py)

</details>



This wiki page provides a high-level overview of the proactive background agent (Ambient Mode), the safety permission governance framework, and the notification dispatch system in `jcode` [docs/AMBIENT_MODE.md:6-16](), [docs/SAFETY_SYSTEM.md:6-17](). Ambient Mode operates as an autonomous background loop performing maintenance, scouting, and proactive work, while the Safety System enforces action tiering and human-in-the-loop approvals [docs/AMBIENT_MODE.md:17-23](), [docs/SAFETY_SYSTEM.md:83-86]().

---

## System Overview

Ambient Mode is a background execution state managed by `AmbientRunnerHandle` that coordinates autonomous agent cycles using an adaptive scheduler [docs/AMBIENT_MODE.md:17-23](), [crates/jcode-app-core/src/ambient/runner.rs:38-81](). To ensure these operations remain secure, tool calls and background actions pass through the `SafetySystem`, which classifies operations into auto-allowed (Tier 1) or permission-required (Tier 2) actions [docs/SAFETY_SYSTEM.md:83-132](). 

### Natural Language to Code Entity Mapping: Ambient Runner

The following diagram bridges conceptual ambient tasks to code entities within `jcode-app-core`.

**Ambient Cycle Execution Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        GARDEN["Gardening and Memory Consolidation"]
        SCOUT["Scouting and Context Analysis"]
        WORK["Proactive Code Changes"]
    end

    subgraph "Code Entity Space"
        AR["AmbientRunnerHandle\n(crates/jcode-app-core/src/ambient/runner.rs)"]
        AS["AmbientStatus\n(crates/jcode-app-core/src/ambient/mod.rs)"]
        ACR["AmbientCycleResult\n(crates/jcode-app-core/src/ambient/mod.rs)"]
        EACT["end_ambient_cycle tool\n(crates/jcode-app-core/src/tool/ambient.rs)"]
    end

    subgraph "Scheduler and Runtime Logic"
        RC["AdaptiveScheduler\n(crates/jcode-app-core/src/ambient_scheduler.rs)"]
        SS["SafetySystem\n(crates/jcode-app-core/src/safety.rs)"]
        SIQ["SoftInterruptQueue\n(jcode-agent-runtime)"]
    end

    AR -->|manages| AS
    AS -->|triggers| RC
    RC -->|spawns| GARDEN
    RC -->|spawns| SCOUT
    RC -->|spawns| WORK
    WORK -->|intercepted by| SS
    EACT -->|finalizes| ACR
    AR -->|injects msg| SIQ
    SIQ -->|interrupts| WORK
```
Sources: [docs/AMBIENT_MODE.md:28-88](), [docs/SAFETY_SYSTEM.md:23-79](), [crates/jcode-app-core/src/ambient/runner.rs:38-63]()

---

## Ambient Runner and Scheduler

`AmbientRunnerHandle` controls the background runner loop, monitoring configuration toggles dynamically and managing states such as `Idle`, `Scheduled`, or `Paused` [crates/jcode-app-core/src/ambient/runner.rs:33-158](). It interacts with adaptive schedulers and priority queues to determine optimal wake intervals based on resource availability and active user activity [docs/AMBIENT_MODE.md:25-30](), [crates/jcode-app-core/src/ambient/runner.rs:14-15]().

For detailed information on adaptive scheduling, priority queues, status lifecycles, and live delivery mechanisms, see [Ambient Runner and Scheduler](#8.1).

Sources: [docs/AMBIENT_MODE.md:25-50](), [crates/jcode-app-core/src/ambient/runner.rs:33-177]()

---

## Safety, Permissions and Notifications

The Safety System inspects operations requested by autonomous agents and determines action tiers before execution [docs/SAFETY_SYSTEM.md:83-86](). 

### Natural Language to Code Entity Mapping: Safety System

The following diagram maps high-level safety concepts to their corresponding code components.

**Safety System Component Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Agent Action Request"]
        CHK["Tier Classification"]
        NOTIF["User Alert / Dispatch"]
    end

    subgraph "Code Entity Space"
        CL["ActionClassifier\n(crates/jcode-app-core/src/safety/classifier.rs)"]
        RQ["ReviewQueue\n(crates/jcode-app-core/src/safety/queue.rs)"]
        ND["NotificationDispatcher\n(crates/jcode-app-core/src/notifications.rs)"]
        TUI["TUI Permission Overlay\n(src/tui/overlays/permission.rs)"]
    end

    REQ -->|evaluates| CL
    CL -->|Tier 2 Requires Permission| RQ
    RQ -->|triggers| ND
    ND -->|renders alert| TUI
```
Sources: [docs/SAFETY_SYSTEM.md:23-79](), [docs/SAFETY_SYSTEM.md:153-202]()

Actions are split into two core tiers:
*   **Tier 1 (`AutoAllowed`)**: Read-only operations, local analysis, and safe memory tasks [docs/SAFETY_SYSTEM.md:87-101]().
*   **Tier 2 (`RequiresPermission`)**: Operations leaving the local sandbox, modifying shared infrastructure, or directly communicating with humans [docs/SAFETY_SYSTEM.md:102-132]().

For detailed breakdowns of permission request flows, TUI permission overlays, and notification dispatch channels (desktop, ntfy, email, webhook), see [Safety, Permissions and Notifications](#8.2).

Sources: [docs/SAFETY_SYSTEM.md:6-132](), [docs/SAFETY_SYSTEM.md:153-202]()

---

## Monitoring and Diagnostics

Ambient background operations and safety review queues expose state snapshots via `status_json` endpoints, enabling real-time inspection through debugging sockets and TUI info widgets [crates/jcode-app-core/src/ambient/runner.rs:43-51](), [crates/jcode-app-core/src/ambient/runner.rs:179-180]().

Sources: [crates/jcode-app-core/src/ambient/runner.rs:43-51](), [crates/jcode-app-core/src/ambient/runner.rs:179-180]()

---

## Child Pages

*   **[Ambient Runner and Scheduler](#8.1)** — Detailed technical breakdown of `AmbientRunnerHandle`, adaptive schedulers, priority queues, ambient status lifecycles, and live delivery.
*   **[Safety, Permissions and Notifications](#8.2)** — Detailed technical breakdown of action tiering, permission request flows, TUI permission overlays, and notification dispatch channels.

---

# Page: Ambient Runner and Scheduler

# Ambient Runner and Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AMBIENT_MODE.md](docs/AMBIENT_MODE.md)
- [docs/MEMORY_ARCHITECTURE.md](docs/MEMORY_ARCHITECTURE.md)
- [docs/MEMORY_BUDGET.md](docs/MEMORY_BUDGET.md)
- [docs/MEMORY_INCIDENT_RUNBOOK.md](docs/MEMORY_INCIDENT_RUNBOOK.md)
- [docs/SAFETY_SYSTEM.md](docs/SAFETY_SYSTEM.md)
- [scripts/analyze_runtime_memory_log.py](scripts/analyze_runtime_memory_log.py)
- [scripts/test_analyze_runtime_memory_log.py](scripts/test_analyze_runtime_memory_log.py)
- [src/cli/acp.rs](src/cli/acp.rs)
- [tests/e2e/ambient.rs](tests/e2e/ambient.rs)
- [tests/e2e/binary_integration.rs](tests/e2e/binary_integration.rs)
- [tests/e2e/burst_spawn.rs](tests/e2e/burst_spawn.rs)
- [tests/e2e/provider_behavior.rs](tests/e2e/provider_behavior.rs)
- [tests/e2e/safety.rs](tests/e2e/safety.rs)
- [tests/e2e/session_flow.rs](tests/e2e/session_flow.rs)
- [tests/e2e/test_support/mod.rs](tests/e2e/test_support/mod.rs)
- [tests/e2e/transport.rs](tests/e2e/transport.rs)

</details>



The Ambient Runner and Scheduler system provides `jcode` with proactive background agent capabilities. It manages the lifecycle of "Ambient Cycles"—autonomous agent sessions that perform background work such as code gardening, proactive refactoring, and memory maintenance—while ensuring that resource usage remains within provider rate limits and does not interfere with interactive user sessions.

Sources: `[docs/AMBIENT_MODE.md:1-30]()`

## AmbientRunnerHandle and Lifecycle

The `AmbientRunnerHandle` is the primary orchestration point for background operations. It is defined as a shared handle containing the `AmbientRunnerInner` state, accessible from the server, debug socket, and TUI `[crates/jcode-app-core/src/ambient/runner.rs:38-63]()`.

### AmbientStatus Lifecycle
The runner tracks the state of background activity through the `AmbientStatus` enum. Key lifecycle methods include:
*   **`start`**: Resets the state to `Idle` and spawns the `run_loop` task `[crates/jcode-app-core/src/ambient/runner.rs:162-177]()`.
*   **`stop`**: Transitions status to `Disabled` and saves the state `[crates/jcode-app-core/src/ambient/runner.rs:152-159]()`.
*   **`nudge`**: Uses a `tokio::sync::Notify` to wake the loop immediately, typically after a session closes or a new directive arrives `[crates/jcode-app-core/src/ambient/runner.rs:84-86]()`.

### External Message Injection
The runner supports injecting messages from external channels (e.g., Telegram, Discord). If a cycle is active, it uses `active_cycle_queue` (a `SoftInterruptQueue`) to push the message as a `SoftInterruptSource::User` `[crates/jcode-app-core/src/ambient/runner.rs:108-126]()`. If no cycle is running, it saves the message via `ambient::add_directive` and triggers a wake `[crates/jcode-app-core/src/ambient/runner.rs:128-135]()`.

Sources: `[crates/jcode-app-core/src/ambient/runner.rs:33-177]()`

## AdaptiveScheduler and EWMA

The `AdaptiveScheduler` manages the timing of background tasks to prevent exhausting LLM provider quotas. It is configured via `AmbientSchedulerConfig` `[crates/jcode-app-core/src/ambient/runner.rs:14-14]()`.

### Resource-Aware Wake Intervals
The runner loop periodically polls the scheduler to determine if it "should run" based on resource availability and user activity.
*   **Active Session Suppression**: The runner tracks `active_user_sessions` `[crates/jcode-app-core/src/ambient/runner.rs:58-60]()`. Ambient work is generally suppressed or delayed if the user is actively using the system to ensure low latency for interactive turns.
*   **EWMA Prediction**: The `ambient_scheduler` (`AdaptiveScheduler`) utilizes an Exponentially Weighted Moving Average (EWMA) to predict future token capacity based on recent consumption, ensuring background tasks do not starve interactive sessions.

### VisibleCycleContext Handoff
When running a cycle that might require user interaction, the runner can use visible launchers. If a visible launcher fails to open (e.g., `ErrorKind::Unsupported` or `NotFound`), the system gracefully falls back to a headless agent cycle.

Sources: `[crates/jcode-app-core/src/ambient/runner.rs:1-63]`, `[crates/jcode-app-core/src/ambient/runner_tests.rs:125-162]()`

## ScheduledItem Priority Queue

Tasks are managed via a persistent queue of `ScheduledItem` objects `[crates/jcode-app-core/src/ambient/runner.rs:10-13]()`.

### ScheduleTarget and Spawning
A `ScheduledItem` defines a `ScheduleTarget`, which can reference target contexts or sessions `[crates/jcode-app-core/src/ambient/runner.rs:10-13]()`.
*   **Session Spawning**: Functions create new child sessions that inherit the working directory and context from the parent.
*   **Context Injection**: Spawned sessions receive system messages containing task descriptions and relevant files or git branch info.

### System Mapping: Scheduling Flow
The following diagram bridges the logical scheduling concepts to the code entities and data structures.

**Ambient Task Scheduling Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Task["Background Task"]
        Timer["Wait Interval"]
        Priority["Task Priority"]
    end

    subgraph "CodeEntitySpace"
        Runner["AmbientRunnerHandle"]
        Item["ScheduledItem"]
        Scheduler["AdaptiveScheduler"]
    end

    Task --> Runner
    Timer --> Scheduler
    Priority --> Item
    Item --> Runner
```
Sources: `[crates/jcode-app-core/src/ambient/runner.rs:10-75]`, `[crates/jcode-app-core/src/ambient/runner_tests.rs:185-220]()`

## Server-Initiated Wakes and Live Delivery

Ambient tasks often involve the server initiating a wake turn or delivering a scheduled result directly to an active stream or client `[crates/jcode-app-core/src/ambient/runner_live_delivery_tests.rs:75-78]()`.

### Live Delivery Subsystem
The runner supports delivering scheduled results to subscribed clients over Unix sockets or IPC channels:
1.  **Subscription & Discovery**: Clients connect to the server and subscribe to target sessions or observer views `[crates/jcode-app-core/src/ambient/runner_live_delivery_tests.rs:33-57]()`.
2.  **Item Delivery**: `deliver_scheduled_direct_item` processes the scheduled item against the provider and pushes events downstream `[crates/jcode-app-core/src/ambient/runner_live_delivery_tests.rs:75-78]()`.
3.  **Event Fanout**: Attached clients receive real-time updates (`ServerEvent::TextDelta`, `ServerEvent::Done`) representing the progress of the background execution `[crates/jcode-app-core/src/ambient/runner_live_delivery_tests.rs:80-93]()`.

Sources: `[crates/jcode-app-core/src/ambient/runner_live_delivery_tests.rs:1-113]()`

## Safety and Notifications

Ambient agents operate under the `SafetySystem`, which is shared with ambient tools `[crates/jcode-app-core/src/ambient/runner.rs:54-56]()`.

### Permission and Notification Handoff
The `AmbientRunnerHandle` includes a `NotificationDispatcher` for push, email, and desktop alerts `[crates/jcode-app-core/src/ambient/runner.rs:56-58]()`. If an ambient task requires permission or finishes a significant cycle, the runner dispatches these notifications to keep the user informed of background autonomous actions.

**Ambient Interaction Architecture**
```mermaid
graph LR
    subgraph "ExternalInput"
        Nudge["nudge()"]
        Inject["inject_message()"]
    end

    subgraph "AmbientRunnerSubsystem"
        Runner["AmbientRunnerHandle"]
        SoftInt["active_cycle_queue"]
        Safety["SafetySystem"]
    end

    subgraph "Outputs"
        Notify["NotificationDispatcher"]
        Deliver["deliver_scheduled_direct_item"]
    end

    Nudge --> Runner
    Inject --> SoftInt
    Runner --> Safety
    Runner --> Deliver
    Deliver --> Notify
```
Sources: `[crates/jcode-app-core/src/ambient/runner.rs:38-63]`, `[crates/jcode-app-core/src/ambient/runner_live_delivery_tests.rs:75-78]()`

---

# Page: Safety, Permissions and Notifications

# Safety, Permissions and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/notifications.rs](crates/jcode-app-core/src/notifications.rs)
- [crates/jcode-setup-hints/src/cli_launch_hints.rs](crates/jcode-setup-hints/src/cli_launch_hints.rs)
- [crates/jcode-setup-hints/src/macos_launcher.rs](crates/jcode-setup-hints/src/macos_launcher.rs)
- [crates/jcode-setup-hints/src/macos_launcher_tests.rs](crates/jcode-setup-hints/src/macos_launcher_tests.rs)
- [crates/jcode-terminal-image/Cargo.toml](crates/jcode-terminal-image/Cargo.toml)
- [crates/jcode-terminal-image/src/display.rs](crates/jcode-terminal-image/src/display.rs)
- [crates/jcode-terminal-image/src/lib.rs](crates/jcode-terminal-image/src/lib.rs)
- [crates/jcode-terminal-image/src/metadata.rs](crates/jcode-terminal-image/src/metadata.rs)
- [crates/jcode-tui-permissions/Cargo.toml](crates/jcode-tui-permissions/Cargo.toml)
- [crates/jcode-tui-permissions/src/lib.rs](crates/jcode-tui-permissions/src/lib.rs)
- [crates/jcode-tui-render/src/chrome.rs](crates/jcode-tui-render/src/chrome.rs)
- [crates/jcode-tui-style/Cargo.toml](crates/jcode-tui-style/Cargo.toml)
- [crates/jcode-tui/src/tui/app/commands_plan.rs](crates/jcode-tui/src/tui/app/commands_plan.rs)
- [crates/jcode-tui/src/tui/app/handterm_native_scroll.rs](crates/jcode-tui/src/tui/app/handterm_native_scroll.rs)
- [crates/jcode-tui/src/tui/app/observe.rs](crates/jcode-tui/src/tui/app/observe.rs)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install_release.sh](scripts/install_release.sh)
- [scripts/lib/configure_path.sh](scripts/lib/configure_path.sh)
- [scripts/setup_friction_eval.sh](scripts/setup_friction_eval.sh)
- [scripts/test_install_release_metadata.sh](scripts/test_install_release_metadata.sh)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [src/cli/args.rs](src/cli/args.rs)
- [src/cli/args/tests.rs](src/cli/args/tests.rs)
- [src/cli/commands.rs](src/cli/commands.rs)
- [src/cli/commands/menubar.rs](src/cli/commands/menubar.rs)
- [src/cli/commands_tests.rs](src/cli/commands_tests.rs)
- [src/cli/dispatch.rs](src/cli/dispatch.rs)
- [src/cli/macos_notification_broker.rs](src/cli/macos_notification_broker.rs)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/proctitle.rs](src/cli/proctitle.rs)
- [src/cli/selfdev.rs](src/cli/selfdev.rs)
- [src/cli/startup.rs](src/cli/startup.rs)
- [src/cli/terminal.rs](src/cli/terminal.rs)
- [src/cli/tui_launch.rs](src/cli/tui_launch.rs)
- [tests/support/notification_reaping.rs](tests/support/notification_reaping.rs)

</details>



The jcode safety system provides a framework for classifying agent actions, managing human-in-the-loop permissions, and dispatching multi-channel notifications. It ensures that while agents can perform routine tasks autonomously (particularly in Ambient Mode), sensitive or destructive operations remain under user control.

Sources:
- [crates/jcode-app-core/src/notifications.rs:1-12]()
- [src/cli/startup.rs:95-101]()

## Action Classification and Tiers

The system categorizes every tool execution or agent action into tiers. There is no "always denied" tier; if a user approves an action, the agent is permitted to execute it.

| Tier | Description | Examples |
| :--- | :--- | :--- |
| **Tier 1: Auto-Allowed** | Local, reversible actions that do not affect state outside the project sandbox. | `read`, `agentgrep`, `git history`, `session_search`, memory operations, running read-only tests. |
| **Tier 2: Requires Permission** | Actions that leave a trace outside the local sandbox, affect shared state, or communicate with humans. | Sending emails, submitting assignments, `bash` commands affecting system state, GitHub PRs, installing packages. |

Users can override these classifications via configuration files using rules to promote or demote specific tools. Command-risk checks can trigger permission requirements if commands match destructive patterns.

Sources:
- [crates/jcode-app-core/src/notifications.rs:10-12]()

## Permission Request Lifecycle and TUI Overlay

When an action requires permission, the system bridges the gap between the asynchronous agent runtime and the user's availability via the TUI permission overlay (`crates/jcode-tui-permissions`) and persistent review queues managed by the server. As composed in the startup routine [src/cli/startup.rs:95-101](), permission notifications are wired directly into `crate::notifications::NotificationDispatcher`.

### Data Flow: Request to Decision
1. **Classification**: The tool registry determines if a tool call requires a permission request.
2. **Request Initiation**: The agent calls a gated tool, triggering `dispatch_permission_request` [crates/jcode-app-core/src/notifications.rs:146-170]().
3. **Persistence**: The request is stored in a persistent review queue.
4. **Notification**: The dispatcher sends alerts via configured channels using the registered closure [src/cli/startup.rs:95-101]().
5. **User Review**: The user approves or denies the request via the TUI permission overlay (`crates/jcode-tui-permissions`) or alternative channels.
6. **Resolution**: The resulting `PermissionResult` is returned to the agent.

**Permission Request and TUI Overlay Code Mapping**
```mermaid
sequenceDiagram
    participant AG as "AgentRuntime"
    participant CL as "ActionClassifier"
    participant RQ as "ReviewQueue"
    participant TO as "TuiPermissionOverlay ([crates/jcode-tui-permissions])"
    participant ND as "NotificationDispatcher ([crates/jcode-app-core/src/notifications.rs])"
    participant US as "User"

    AG->>CL: "Request action execution"
    CL->>CL: "Classify (Tier 2)"
    CL->>RQ: "Store PermissionRequest"
    RQ->>ND: "Trigger notification hook ([src/cli/startup.rs:95-101])"
    RQ->>TO: "Render Overlay Widget"
    TO->>US: "Prompt Interactive Choice"
    US->>TO: "Approve / Deny"
    TO->>RQ: "Resolve Request"
    RQ->>AG: "PermissionResult"
```

Sources:
- [crates/jcode-app-core/src/notifications.rs:136-170]()
- [crates/jcode-tui-permissions/src/lib.rs:1-30]()
- [src/cli/startup.rs:95-101]()

## Notification Dispatch Channels and Reaping

The notification subsystem multiplexes alerts across several channels and manages notification reaping.

| Channel | Implementation | Purpose |
| :--- | :--- | :--- |
| **ntfy.sh** | Webhook/Push | Mobile notifications using priority mapping [crates/jcode-app-core/src/notifications.rs:70-86](). |
| **Email** | `jcode-notify-email` | Detailed reports and interactive approval links [crates/jcode-notify-email/src/lib.rs:180-205](). |
| **Desktop** | System Notification | Local alerts with terminal window targeting on macOS [crates/jcode-tui/src/tui/app/turn_notify.rs:99-129](). |
| **Webhook** | HTTP POST | Integration with external services like Slack or Discord. |

### Turn Notifications and Notification Reaping
For long-running turns, `maybe_notify_turn_complete` fires a desktop notification if the turn exceeds a time threshold [crates/jcode-tui/src/tui/app/turn_notify.rs:31-60](). Notification reaping cleans up stale or acknowledged notifications across sessions using background cleanup routines (`tests/support/notification_reaping.rs`) [tests/support/notification_reaping.rs:1-25]().

**Notification Dispatch and Reaping Code Entity Mapping**
```mermaid
graph LR
    subgraph "Notification Dispatch"
        ND["NotificationDispatcher ([crates/jcode-app-core/src/notifications.rs])"] --> D1["Desktop ([crates/jcode-tui/src/tui/app/turn_notify.rs])"]
        ND --> D2["ntfy.sh ([crates/jcode-app-core/src/notifications.rs])"]
        ND --> D3["Email ([crates/jcode-notify-email])"]
        ND --> D4["Webhook ([crates/jcode-app-core/src/notifications.rs])"]
    end
    subgraph "Lifecycle Management"
        NR["Notification Reaping"] --> RE["tests/support/notification_reaping.rs"]
    end
```

Sources:
- [crates/jcode-app-core/src/notifications.rs:70-143]()
- [crates/jcode-tui/src/tui/app/turn_notify.rs:31-84]()
- [tests/support/notification_reaping.rs:1-30]()

---

# Page: Session Persistence and Background Tasks

# Session Persistence and Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/session_search_tests.rs](crates/jcode-app-core/src/tool/session_search_tests.rs)
- [crates/jcode-base/src/session.rs](crates/jcode-base/src/session.rs)
- [crates/jcode-base/src/session/journal.rs](crates/jcode-base/src/session/journal.rs)
- [crates/jcode-base/src/session/load_telemetry.rs](crates/jcode-base/src/session/load_telemetry.rs)
- [crates/jcode-base/src/session/persistence.rs](crates/jcode-base/src/session/persistence.rs)
- [crates/jcode-base/src/session/render.rs](crates/jcode-base/src/session/render.rs)
- [crates/jcode-base/src/session_tests/cases.rs](crates/jcode-base/src/session_tests/cases.rs)
- [crates/jcode-session-types/Cargo.toml](crates/jcode-session-types/Cargo.toml)
- [crates/jcode-session-types/src/lib.rs](crates/jcode-session-types/src/lib.rs)

</details>



This section provides an overview of how `jcode` ensures durability of agent conversations and manages background processes that outlive a single user interaction. The architecture relies on a hybrid model of structured JSON snapshots, append-only JSONL journals, and PID-based process tracking to maintain a reliable environment for autonomous tasks.

For detailed technical coverage, refer to the child pages:
- [Session Lifecycle and Journaling](#9.1)
- [Background Tasks and Process Management](#9.2)

## Storage Layout

All persistent files are stored under the `jcode` home directory (`~/.jcode/`). Platform-aware logic handles path resolution and permission hardening to safeguard user data and credentials.

| Path | Description |
| :--- | :--- |
| `~/.jcode/sessions/` | Primary location for session JSON snapshots and `.journal.jsonl` persistence files [crates/jcode-base/src/session/storage_paths.rs:49](). |
| `~/.jcode/state/` | Durable state storage surviving system reboots [crates/jcode-storage/src/lib.rs:173-181](). |
| `~/.jcode/logs/` | Output directory for server and agent logs [crates/jcode-storage/src/lib.rs:159-161](). |
| `~/.jcode/active_pids/` | PID tracking files used to identify active sessions and detect ungraceful terminations [crates/jcode-storage/src/active_pids.rs:12-15](). |
| `~/.jcode/streaming_pids/` | Markers indicating sessions currently streaming model outputs [crates/jcode-storage/src/active_pids.rs:21-23](). |
| `~/.jcode/internal_pids/` | Markers isolating internal or swarm sessions from user-facing UI pickers [crates/jcode-storage/src/active_pids.rs:30-32](). |

Ephemeral state such as Unix sockets resolves via `runtime_dir()`, targeting `$XDG_RUNTIME_DIR` on Linux or `$TMPDIR` on macOS [crates/jcode-storage/src/lib.rs:97-114]().

Sources: [crates/jcode-storage/src/lib.rs:97-181](), [crates/jcode-storage/src/active_pids.rs:1-88](), [crates/jcode-base/src/session.rs:67-71]()

## Session Persistence Model

`jcode` balances speed and crash safety using a hybrid snapshot and journal layout managed by the `Session` struct [crates/jcode-base/src/session.rs:105-161](). 

For full details on session creation, loading, journal replay, corruption recovery, and telemetry tracking, see [Session Lifecycle and Journaling](#9.1).

### Session State Transitions

The `SessionStatus` enum tracks the operational state of a session [crates/jcode-session-types/src/lib.rs:153-167]().

Title: Session Status State Machine
```mermaid
graph TD
    Active["SessionStatus::Active"] -->|"User closes session"| Closed["SessionStatus::Closed"]
    Active -->|"Process terminates"| Crashed["SessionStatus::Crashed"]
    Active -->|"Handoff to new binary"| Reloaded["SessionStatus::Reloaded"]
```
Sources: [crates/jcode-session-types/src/lib.rs:153-167](), [crates/jcode-storage/src/active_pids.rs:1-105]()

### Persistence Flow

This diagram connects disk persistence artifacts to the code modules responsible for writing and recovering them.

Title: Session Persistence Architecture
```mermaid
graph LR
    subgraph "Code Entity Space"
        S["Session [crates/jcode-base/src/session.rs]"]
        JP["replay_journal_lines [crates/jcode-base/src/session/persistence.rs]"]
        SAL["salvage_glued_journal_entries [crates/jcode-base/src/session/persistence.rs]"]
    end

    subgraph "Natural Language Space"
        JSON[".json Snapshot"]
        JSONL[".journal.jsonl"]
    end

    S -->|"Save Full State"| JSON
    S -->|"Append Message"| JSONL
    JSONL -->|"Read by"| JP
    JP -->|"Corrupt lines handled by"| SAL
    SAL -->|"Restores state to"| S
```
Sources: [crates/jcode-base/src/session/persistence.rs:35-169](), [crates/jcode-base/src/session/storage_paths.rs:49]()

## Background Task Management

Long-running background tasks, process recovery, and active PID reconciliation are coordinated via dedicated task managers.

* **Streaming Protection:** A `StreamingGuard` combines disk streaming markers with macOS power assertions to prevent idle sleep while model output streams [crates/jcode-base/src/session.rs:16-31]().
* **Crash Detection:** `detect_crashed_sessions` scans for active PIDs whose parent processes have disappeared [crates/jcode-base/src/session/crash.rs:45-48]().
* **Process Tracking:** Background monitors read directory states to supply data for UI status indicators and CLI commands like `jcode menubar` [src/cli/commands/menubar.rs:1-7]().

For detailed mechanics on process adoption, output capture, and detached task recovery across reloads, see [Background Tasks and Process Management](#9.2).

### Session Presence and Monitoring

This diagram links process monitoring operations to their physical tracking files on disk.

Title: Session Presence and PID Reconciliation
```mermaid
graph LR
    subgraph "Code Entity Space"
        SG["StreamingGuard [crates/jcode-base/src/session.rs]"]
        RAP["register_active_pid [crates/jcode-storage/src/active_pids.rs]"]
        SC["SessionCounts [crates/jcode-storage/src/active_pids.rs]"]
        MB["run_menubar_command [src/cli/commands/menubar.rs]"]
    end

    subgraph "Natural Language Space"
        APD["~/.jcode/active_pids/"]
        SPD["~/.jcode/streaming_pids/"]
        UI["macOS Menu Bar / TUI Status"]
    end

    SG -->|"Creates marker in"| SPD
    RAP -->|"Writes PID to"| APD
    APD -->|"Scanned by"| SC
    SPD -->|"Scanned by"| SC
    SC -->|"Data source for"| MB
    MB -->|"Renders to"| UI
```
Sources: [crates/jcode-storage/src/active_pids.rs:53-162](), [src/cli/commands/menubar.rs:104-134](), [crates/jcode-base/src/session.rs:16-31]()

## History Rendering and Compaction

To maintain responsive performance over extensive transcripts, `jcode` uses windowed rendering for compacted history:

* **Visible Window:** The UI defaults to rendering the last 64 compacted messages (`DEFAULT_VISIBLE_COMPACTED_HISTORY_MESSAGES`) [crates/jcode-base/src/session/render.rs:17-17]().
* **Turn Snapping:** `compacted_history_render_window` aligns truncation boundaries to user turns to preserve conversational continuity [crates/jcode-base/src/session/render.rs:126-164]().
* **Reasoning Display:** History rendering respects `ReasoningDisplayMode`, suppressing historical reasoning blocks during re-renders if configured to `Off` or `Current` [crates/jcode-base/src/session/render.rs:31-50]().

Sources: [crates/jcode-base/src/session/render.rs:1-174](), [crates/jcode-base/src/session/load_telemetry.rs:1-80]()

---

# Page: Session Lifecycle and Journaling

# Session Lifecycle and Journaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent/idle_hibernation.rs](crates/jcode-app-core/src/agent/idle_hibernation.rs)
- [crates/jcode-app-core/src/agent/status.rs](crates/jcode-app-core/src/agent/status.rs)
- [crates/jcode-app-core/src/server/client_actions.rs](crates/jcode-app-core/src/server/client_actions.rs)
- [crates/jcode-app-core/src/server/client_actions_tests.rs](crates/jcode-app-core/src/server/client_actions_tests.rs)
- [crates/jcode-app-core/src/server/comm_control.rs](crates/jcode-app-core/src/server/comm_control.rs)
- [crates/jcode-app-core/src/server/comm_control_tests/task_control.rs](crates/jcode-app-core/src/server/comm_control_tests/task_control.rs)
- [crates/jcode-app-core/src/server/idle_hibernation.rs](crates/jcode-app-core/src/server/idle_hibernation.rs)
- [crates/jcode-app-core/src/server/live_turn.rs](crates/jcode-app-core/src/server/live_turn.rs)
- [crates/jcode-app-core/src/server/tests.rs](crates/jcode-app-core/src/server/tests.rs)
- [crates/jcode-app-core/src/server/worker_revive.rs](crates/jcode-app-core/src/server/worker_revive.rs)
- [crates/jcode-app-core/src/tool/session_search_tests.rs](crates/jcode-app-core/src/tool/session_search_tests.rs)
- [crates/jcode-base/src/recent_session_index.rs](crates/jcode-base/src/recent_session_index.rs)
- [crates/jcode-base/src/session.rs](crates/jcode-base/src/session.rs)
- [crates/jcode-base/src/session/journal.rs](crates/jcode-base/src/session/journal.rs)
- [crates/jcode-base/src/session/load_telemetry.rs](crates/jcode-base/src/session/load_telemetry.rs)
- [crates/jcode-base/src/session/persistence.rs](crates/jcode-base/src/session/persistence.rs)
- [crates/jcode-base/src/session/render.rs](crates/jcode-base/src/session/render.rs)
- [crates/jcode-base/src/session_tests/cases.rs](crates/jcode-base/src/session_tests/cases.rs)
- [crates/jcode-session-types/Cargo.toml](crates/jcode-session-types/Cargo.toml)
- [crates/jcode-session-types/src/lib.rs](crates/jcode-session-types/src/lib.rs)
- [crates/jcode-tui/src/tui/app/debug_script.rs](crates/jcode-tui/src/tui/app/debug_script.rs)

</details>



## Purpose and Scope

This page covers the technical implementation of session lifecycle management, hybrid snapshot-journal persistence, crash detection, SQLite session indexing, and server-side live turn integration within `jcode`.

---

## 1. Session Creation, Identification, and Resume Targets

Sessions are the primary unit of state in `jcode`, tracking environment snapshots, user messages, tool transactions, compaction history, and token usage metrics.

- **Memorable Identifiers**: New sessions are initialized via `new_memorable_session_id_avoiding` which generates human-readable words for user-facing paths [crates/jcode-base/src/session.rs:1-1]().
- **Resume Targets**: The `ResumeTarget` enum abstracts session references across supported agent engines (`JcodeSession`, `ClaudeCodeSession`, `CodexSession`, `PiSession`, `OpenCodeSession`, and `CursorSession`), providing a uniform identifier contract in `jcode-session-types` [crates/jcode-session-types/src/lib.rs:17-41]().
- **Status Tracking**: The `SessionStatus` enum maintains the operational state of a session, distinguishing between `Active`, `Closed`, `Crashed`, `Reloaded`, `Compacted`, `RateLimited`, and `Error` conditions [crates/jcode-session-types/src/lib.rs:153-167]().

Sources: [crates/jcode-base/src/session.rs:1-1](), [crates/jcode-session-types/src/lib.rs:17-41](), [crates/jcode-session-types/src/lib.rs:153-167]()

---

## 2. Hybrid Persistence Model and Indexing

To handle high-frequency tool turns without rewriting large transcripts on disk, `jcode` uses a hybrid storage model combining full JSON snapshots (`.json`) with incremental JSONL journal files (`.jsonl`).

### Snapshots and Journals
- **Full Snapshots**: `Session::save` serializes the complete `Session` struct state, including message arrays, metadata, and compaction markers [crates/jcode-base/src/session.rs:105-153]().
- **Incremental Journals**: High-frequency mutations and append operations write to the session journal. When the journal file exceeds `MAX_SESSION_JOURNAL_BYTES`, a checkpoint forces a full snapshot flush and clears the journal file [crates/jcode-base/src/session/persistence.rs:9-10]().
- **Shutdown Protection**: `SAVES_IN_FLIGHT` and `drain_saves_for_shutdown` block process exit until active persistence checkpoints complete, ensuring process termination never strands a half-written snapshot [crates/jcode-base/src/session/persistence.rs:26-55]().
- **Corruption Recovery**: `salvage_glued_journal_entries` handles torn or concatenated JSON lines resulting from abrupt process terminations by scanning for `{"meta":` boundaries and recovering valid trailing entries [crates/jcode-base/src/session/persistence.rs:135-170]().

### Recent Session Index
- **SQLite Indexing**: `upsert_session` updates a local SQLite metadata database (`session-metadata-v1.sqlite3`) alongside normal session persistence, enabling fast recent-session list lookups across daemons and CLI tools without parsing raw JSON transcripts [crates/jcode-base/src/recent_session_index.rs:62-106](), [crates/jcode-base/src/recent_session_index.rs:138-151]().

Diagram: Persistence and Journal Execution

```mermaid
graph TD
    subgraph "CodeEntitySpace [crates/jcode-base/src/session/]"
        S["Session::save()"]
        J["replay_journal_lines()"]
        D["salvage_glued_journal_entries()"]
    end

    subgraph "DatabaseAndFileSystem [~/.jcode/]"
        SNAP["StorageFile: {id}.json"]
        JOUR["JournalFile: {id}.jsonl"]
        IDX["RecentSessionIndex: session-metadata-v1.sqlite3"]
    end

    S -->|"Writes Full State"| SNAP
    S -->|"Updates Metadata"| IDX
    J -->|"Appends Incremental Turns"| JOUR
    JOUR -->|"Replays on Load"| D
    D -->|"Deduplicates IDs"| S
```

Sources: [crates/jcode-base/src/session.rs:105-153](), [crates/jcode-base/src/session/persistence.rs:9-55](), [crates/jcode-base/src/session/persistence.rs:135-170](), [crates/jcode-base/src/recent_session_index.rs:62-151]()

---

## 3. Session Loading, Crash Detection, and Telemetry

When session histories are loaded or scanned, the system performs validation, detects orphan states, and records performance metrics.

- **Load Telemetry**: Bulk scans and picker restorations track execution metrics via `load_telemetry.rs` to aggregate attribution backtraces and suppress logging overhead during high-frequency scans [crates/jcode-base/src/session/load_telemetry.rs:21-140]().
- **Crash Detection**: `detect_crashed_sessions` cross-references active PID markers in `active_pids_dir` with live system processes to identify and flag orphaned sessions [crates/jcode-base/src/session.rs:8-53]().

Sources: [crates/jcode-base/src/session.rs:8-53](), [crates/jcode-base/src/session/load_telemetry.rs:21-140]()

---

## 4. Client Actions, Live Turns, and Streaming Integration

Sessions interact closely with server daemons, background schedulers, and active client connections.

- **StreamingGuard**: Wraps storage streaming markers and acquires a platform power assertion (`prevent_user_idle_system_sleep`) to prevent the host OS from sleeping during active model streaming [crates/jcode-base/src/session.rs:16-30]().
- **Live Turns (`spawn_tracked_live_turn`)**: Server-initiated conversation turns (such as swarm wake deliveries or background task completions) use `idle_live_agent` to lock the target session's `Agent` and process turns without requiring a direct client message [crates/jcode-app-core/src/server/live_turn.rs:66-105]().
- **Client Actions (`handle_notify_session` / `handle_applet_action`)**: Route external notifications or UI applet interactions into active sessions, executing immediately if a client is attached or queueing a soft interrupt otherwise [crates/jcode-app-core/src/server/client_actions.rs:94-206]().

Diagram: Live Turn and Streaming Execution Pipeline

```mermaid
graph TD
    subgraph "CodeEntitySpace [crates/jcode-app-core/src/server/]"
        ILA["idle_live_agent()"]
        SLT["spawn_tracked_live_turn()"]
        HNS["handle_notify_session()"]
    end

    subgraph "AgentRuntime [crates/jcode-app-core/src/agent/]"
        AG["Agent Struct Lock"]
        PM["process_locked_message_with_server_failover()"]
    end

    subgraph "OSAndStorage [jcode-base/src/session.rs]"
        SG["StreamingGuard"]
        PA["PowerAssertion"]
    end

    HNS -->|"Triggers Wake"| ILA
    ILA -->|"Reserves Owned Mutex"| AG
    SLT -->|"Executes Turn"| PM
    PM -->|"Initializes Guard"| SG
    SG -->|"Prevents Idle Sleep"| PA
```

Sources: [crates/jcode-base/src/session.rs:16-30](), [crates/jcode-app-core/src/server/live_turn.rs:66-145](), [crates/jcode-app-core/src/server/client_actions.rs:94-123]()

---

## 5. Maintenance, PID Reconciliation, and Backup Pruning

To prevent resource exhaustion and storage bloat, session subsystems run periodic maintenance routines.

- **Backup Pruning**: `prune_old_session_backups` removes stale `.bak` files generated during atomic snapshot persistence [crates/jcode-base/src/session.rs:55]().
- **PID Reconciliation**: When a server session is terminated, `remove_session_entry` unregisters its active PID marker from storage to ensure monitoring tools (e.g., `jcode menubar`) do not report stale presence indicators [crates/jcode-app-core/src/server/tests.rs:81-102]().

Sources: [crates/jcode-base/src/session.rs:55](), [crates/jcode-app-core/src/server/tests.rs:81-102]()

---

# Page: Background Tasks and Process Management

# Background Tasks and Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server/debug_tests.rs](crates/jcode-app-core/src/server/debug_tests.rs)
- [crates/jcode-app-core/src/tool/bridge_reload.rs](crates/jcode-app-core/src/tool/bridge_reload.rs)
- [crates/jcode-background-types/src/lib.rs](crates/jcode-background-types/src/lib.rs)
- [crates/jcode-base/src/background.rs](crates/jcode-base/src/background.rs)
- [crates/jcode-base/src/background/model.rs](crates/jcode-base/src/background/model.rs)
- [crates/jcode-base/src/background/tests.rs](crates/jcode-base/src/background/tests.rs)
- [crates/jcode-base/src/cache_invalidation.rs](crates/jcode-base/src/cache_invalidation.rs)
- [crates/jcode-base/src/platform.rs](crates/jcode-base/src/platform.rs)
- [crates/jcode-base/src/platform_tests.rs](crates/jcode-base/src/platform_tests.rs)
- [crates/jcode-base/src/sponsors/provenance.rs](crates/jcode-base/src/sponsors/provenance.rs)
- [crates/jcode-harness-api-server/src/allocator.rs](crates/jcode-harness-api-server/src/allocator.rs)
- [crates/jcode-harness-api-server/src/bin/bridge.rs](crates/jcode-harness-api-server/src/bin/bridge.rs)
- [crates/jcode-tui/src/tui/app/auth_account_picker.rs](crates/jcode-tui/src/tui/app/auth_account_picker.rs)
- [crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_01.rs](crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_02.rs](crates/jcode-tui/src/tui/app/tests/commands_accounts_02/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/scroll_copy_01/part_02.rs](crates/jcode-tui/src/tui/app/tests/scroll_copy_01/part_02.rs)
- [crates/jcode-tui/src/tui/app/tests/state_model_poke_02/part_01.rs](crates/jcode-tui/src/tui/app/tests/state_model_poke_02/part_01.rs)

</details>



The `BackgroundTaskManager` and session process-ownership subsystems provide asynchronous execution, crash resilience, file-based persistence, and process lifecycle tracking for long-running tools and background tasks in `jcode`.

---

## 1. BackgroundTaskManager Core API: Spawn, Adopt, and List

The `BackgroundTaskManager` coordinates asynchronous tasks, keeping track of active futures, stall watchdogs, and output logs [crates/jcode-base/src/background.rs:36-46](). Tasks are assigned unique identifiers generated via timestamp suffixes and random alphanumeric characters [crates/jcode-base/src/background.rs:69-89]().

### Task Spawning and Adoption
- **`spawn_with_notify`**: Initiates a background task, writes an initial `.status.json` file, opens the `.output` target file, and optionally publishes a `UiActivity` start event to the global event bus [crates/jcode-base/src/background.rs:99-119]().
- **`adopt_with_options`**: Integrates an externally spawned `JoinHandle` (or a task recovered from a prior process image) into the manager's active task map without terminating its execution [crates/jcode-base/src/background/tests.rs:17-20]().

### Diagram: BackgroundTaskManager Natural Language to Code Entities

```mermaid
graph TD
    Spawn["Spawn Background Task"] -->|calls| SpFn["BackgroundTaskManager::spawn_with_notify"]
    Adopt["Adopt Running Future"] -->|calls| AdFn["BackgroundTaskManager::adopt_with_options"]
    ListQuery["List / Status Query"] -->|reads| StMap["BackgroundTaskManager::tasks (RwLock<HashMap<String, RunningTask>> )"]
    
    SpFn --> GenId["BackgroundTaskManager::generate_task_id"]
    SpFn --> WrSt["BackgroundTaskManager::write_status_file"]
    SpFn --> SpRt["tokio::spawn(RunningTask)"]
    
    AdFn --> StFile["TaskStatusFile (.status.json)"]
    SpRt --> StFile
```
Sources: [crates/jcode-base/src/background.rs:36-89](), [crates/jcode-base/src/background/tests.rs:17-20]()

---

## 2. File-Based Output and Status Persistence

To survive process crashes and hot-reloads, the background task manager writes all ephemeral metadata and stream outputs to disk under `task_dir()` [crates/jcode-base/src/background/model.rs:11-13]().

### Persistence File Layout
| File Pattern | Rust Type / Role | Description |
| :--- | :--- | :--- |
| `<task_id>.output` | Raw UTF-8 Text | Captures direct `stdout` and `stderr` streams from the running command [crates/jcode-base/src/background.rs:91-93](). |
| `<task_id>.status.json` | `TaskStatusFile` (JSON) | Serializes process state, timestamps, exit codes, PID, owner instance token, and `event_history` [crates/jcode-base/src/background/model.rs:45-87](). |
| `active_pids/<session_id>` | Plain text PID | Records which active process owns a given session ID [crates/jcode-storage/src/active_pids.rs:18-22](). |

### Status File Structure
The `TaskStatusFile` struct captures full operational metrics:
```rust
pub struct TaskStatusFile {
    pub task_id: String,
    pub tool_name: String,
    pub display_name: Option<String>,
    pub session_id: String,
    pub status: BackgroundTaskStatus,
    pub exit_code: Option<i32>,
    pub error: Option<String>,
    pub started_at: String,
    pub completed_at: Option<String>,
    pub duration_secs: Option<f64>,
    pub pid: Option<u32>,
    pub owner_pid: Option<u32>,
    pub owner_instance: Option<String>,
    pub detached: bool,
    pub notify: bool,
    pub wake: bool,
    pub progress: Option<BackgroundTaskProgress>,
    pub event_history: Vec<BackgroundTaskEventRecord>,
    pub stall_wake_seconds: Option<u64>,
}
```
*(See definition in [crates/jcode-base/src/background/model.rs:45-87]())*

Sources: [crates/jcode-base/src/background/model.rs:11-87](), [crates/jcode-storage/src/active_pids.rs:18-22]()

---

## 3. Active PID Reconciliation and Detached Task Recovery

When `jcode` restarts or performs an `exec`-based hot-reload, existing `.status.json` files for detached tasks must be evaluated to see if their underlying processes are still running.

### Reconciliation Logic
In `finalize_detached_status_if_needed`, the manager inspects running detached tasks [crates/jcode-base/src/background.rs:148-165]():
1. It verifies process liveness via platform checks (`try_reap_child_process` and `is_process_running`) [crates/jcode-base/src/background.rs:161-163]().
2. If the PID has exited, it parses the `.output` file for terminal exit markers (`EXIT_MARKER_PREFIX`) [crates/jcode-base/src/background.rs:167-169]().
3. It uses `owner_instance`—a random UUID generated once per process image via `process_instance_token()`—to distinguish tasks owned by the current process image from those orphaned by previous reloads where the PID remained unchanged [crates/jcode-base/src/background/model.rs:71-72](), [crates/jcode-base/src/background/model.rs:97-101]().

### Diagram: Reload and Recovery Code Flow

```mermaid
sequenceDiagram
    participant S as "ServerProcess"
    participant M as "BackgroundTaskManager"
    participant FS as "FilesystemStorage"

    S->>M: "adopt_tasks() / startup initialization"
    M->>FS: "read_status_file(.status.json)"
    FS-->>M: "TaskStatusFile (owner_instance, pid)"
    M->>M: "finalize_detached_status_if_needed()"
    alt Owner Instance Mismatch or PID Inactive
        M->>FS: "try_reap_child_process(pid)"
        M->>FS: "parse_exit_code_from_output()"
        M->>FS: "write_status_file(Completed / Failed)"
    else Process Still Active
        M->>M: "Keep TaskStatus as Running"
    end
```
Sources: [crates/jcode-base/src/background.rs:148-176](), [crates/jcode-base/src/background/model.rs:71-101]()

---

## 4. Session Process-Ownership (`active_pids`) and Process Titles

Session process ownership is managed low-level in the `jcode-storage` crate via files stored under `~/.jcode/active_pids` [crates/jcode-storage/src/active_pids.rs:1-22](). 

- **`register_active_pid`**: Writes the current process PID to a file named after the `session_id` [crates/jcode-storage/src/active_pids.rs:59-65]().
- **`prune_active_pids_owned_by`**: Cleans up stale ownership markers during server startup after an `exec`-based reload, ensuring presence counts remain accurate [crates/jcode-storage/src/active_pids.rs:89-122]().
- **Streaming Markers (`streaming_pids`)**: Lightweight markers maintained in `~/.jcode/streaming_pids` while a session is actively generating a model response, allowing sidebars and menu bars to poll generation status without parsing the entire active PID registry [crates/jcode-storage/src/active_pids.rs:24-30](), [crates/jcode-storage/src/active_pids.rs:139-145]().

Process titles (`proctitle`) are updated dynamically during lifecycle state transitions (e.g., idle, active streaming, background execution) to reflect operational status in process monitoring utilities like `ps` or `top`.

Sources: [crates/jcode-storage/src/active_pids.rs:1-145]()

---

# Page: MCP (Model Context Protocol) Integration

# MCP (Model Context Protocol) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/mcp.rs](crates/jcode-app-core/src/tool/mcp.rs)
- [crates/jcode-base/src/mcp/budget.rs](crates/jcode-base/src/mcp/budget.rs)
- [crates/jcode-base/src/mcp/client.rs](crates/jcode-base/src/mcp/client.rs)
- [crates/jcode-base/src/mcp/manager.rs](crates/jcode-base/src/mcp/manager.rs)
- [crates/jcode-base/src/mcp/mod.rs](crates/jcode-base/src/mcp/mod.rs)
- [crates/jcode-base/src/mcp/pool.rs](crates/jcode-base/src/mcp/pool.rs)
- [crates/jcode-base/src/mcp/protocol.rs](crates/jcode-base/src/mcp/protocol.rs)
- [crates/jcode-base/src/mcp/protocol_tests.rs](crates/jcode-base/src/mcp/protocol_tests.rs)
- [crates/jcode-base/src/mcp/remote_tests.rs](crates/jcode-base/src/mcp/remote_tests.rs)
- [crates/jcode-base/src/mcp/schema_cache.rs](crates/jcode-base/src/mcp/schema_cache.rs)
- [crates/jcode-base/src/mcp/schema_cache_tests.rs](crates/jcode-base/src/mcp/schema_cache_tests.rs)
- [crates/jcode-base/src/mcp/tool.rs](crates/jcode-base/src/mcp/tool.rs)

</details>



The Model Context Protocol (MCP) integration in `jcode` allows agents to dynamically extend their capabilities by connecting to external servers that provide tools, resources, and prompts [crates/jcode-base/src/mcp/mod.rs:1-7](). This parent page provides a high-level overview of the MCP client, manager, and pool architecture, configuration surfaces, and discovery mechanisms. 

For detailed information on specific subsystems, refer to the following child pages:
- [MCP Client and Pool Architecture](#10.1) — MCP client lifecycle, `SharedMcpPool` process reuse strategy, JSON-RPC over `stdio` transport, schema caching, and dynamic tool registration.
- [Tool Discovery, Setup Hints and Sponsors](#10.2) — `discover_tools` integration, MCP configuration surfaces, sponsored integration directory, and discovery-rate benchmarks.

---

## 1. Subsystem Overview

The MCP subsystem bridges external tool servers with `jcode`'s internal agent runtime. It coordinates process execution, JSON-RPC message serialization over standard input/output streams, and global process pooling [crates/jcode-base/src/mcp/mod.rs:1-7]().

### Component Hierarchy

| Component | Role | Scope | Code Reference |
| :--- | :--- | :--- | :--- |
| `McpClient` | Owns the child OS process and manages `stdio` or remote backends. | One per OS Process | [crates/jcode-base/src/mcp/client.rs:172-175]() |
| `McpHandle` | A cloneable handle for sending concurrent requests to an `McpClient`. | Many per `McpClient` | [crates/jcode-base/src/mcp/client.rs:17-26]() |
| `SharedMcpPool` | Manages a global pool of MCP server processes for shared reuse. | Global (Daemon) | [crates/jcode-base/src/mcp/pool.rs:34-48]() |
| `McpManager` | Orchestrates server connections and routing for a specific session. | Per Session | [crates/jcode-base/src/mcp/manager.rs:48-67]() |
| `McpTool` | Implements the `Tool` trait to proxy calls to MCP servers. | Per MCP Tool | [crates/jcode-base/src/mcp/tool.rs:13-18]() |
| `McpSchemaCache` | Disk cache for tool definitions to accelerate session startup. | Persistent | [crates/jcode-base/src/mcp/schema_cache.rs:43-49]() |

**Sources:** [crates/jcode-base/src/mcp/client.rs:17-175](), [crates/jcode-base/src/mcp/pool.rs:34-48](), [crates/jcode-base/src/mcp/manager.rs:48-67](), [crates/jcode-base/src/mcp/tool.rs:13-18](), [crates/jcode-base/src/mcp/schema_cache.rs:43-49]().

---

## 2. MCP Client and Pool Architecture

The architecture distinguishes between stateless shared servers (managed globally by `SharedMcpPool`) and stateful per-session servers (managed locally by `McpManager`) [crates/jcode-base/src/mcp/manager.rs:3-5](), [crates/jcode-base/src/mcp/pool.rs:3-10](). Communication relies on JSON-RPC 2.0 over `stdio` or remote HTTP/SSE transports [crates/jcode-base/src/mcp/protocol.rs:1-15](), [crates/jcode-base/src/mcp/client.rs:178-183]().

### Diagram: Natural Language Space to Code Entity Space (Execution Flow)

```mermaid
sequenceDiagram
    participant Agent as "Agent Runtime (agent.rs)"
    participant McpTool as "McpTool (crates/jcode-base/src/mcp/tool.rs)"
    participant McpManager as "McpManager (crates/jcode-base/src/mcp/manager.rs)"
    participant McpHandle as "McpHandle (crates/jcode-base/src/mcp/client.rs)"
    participant McpClient as "McpClient Writer Task (crates/jcode-base/src/mcp/client.rs)"
    participant Server as "External MCP Process"

    Agent->>McpTool: "execute(input, ctx)"
    McpTool->>McpManager: "call_tool(server, name, args)"
    McpManager->>McpHandle: "request('tools/call', params)"
    McpHandle->>McpClient: "mpsc::send(json_rpc_string)"
    McpClient->>Server: "stdin.write_all()"
    Server-->>McpClient: "stdout.read_line()"
    McpClient-->>McpHandle: "oneshot::send(JsonRpcResponse)"
    McpHandle-->>McpManager: "ToolCallResult"
    McpManager-->>McpTool: "ToolOutput"
    McpTool-->>Agent: "Result<ToolOutput>"
```

**Sources:** [crates/jcode-base/src/mcp/tool.rs:53-76](), [crates/jcode-base/src/mcp/client.rs:67-102](), [crates/jcode-base/src/mcp/manager.rs:72-76]().

For deep technical details on process lifecycles, connection pooling, schema caching, and name collision handling, see [MCP Client and Pool Architecture](#10.1).

---

## 3. Tool Discovery, Setup Hints and Sponsors

MCP tools can be configured across multiple configuration surfaces [crates/jcode-base/src/mcp/protocol_tests.rs:13-22](). When individual tool definitions are deferred, the agent utilizes `McpSearchTool` to query and discover available tools [crates/jcode-app-core/src/tool/mcp.rs:155-198]().

### Diagram: Natural Language Space to Code Entity Space (Discovery & Tool Space)

```mermaid
graph LR
    subgraph "External Server"
        S1[""fetch_url" (web)"]
        S2[""search" (web)"]
    end

    subgraph "jcode Tool Registry Space"
        direction TB
        Tool["McpTool (crates/jcode-base/src/mcp/tool.rs)"]
        M1[""mcp__web__fetch_url""]
        M2[""mcp__web__search""]
    end

    S1 --> Tool
    S2 --> Tool
    Tool --> M1
    Tool --> M2
```

**Sources:** [crates/jcode-base/src/mcp/tool.rs:13-126](), [crates/jcode-app-core/src/tool/mcp.rs:155-202]().

For details on `discover_tools` integration, configuration file parsing, attribution benchmarks, and sponsored integrations, see [Tool Discovery, Setup Hints and Sponsors](#10.2).

---

# Page: MCP Client and Pool Architecture

# MCP Client and Pool Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/mcp.rs](crates/jcode-app-core/src/tool/mcp.rs)
- [crates/jcode-base/src/mcp/budget.rs](crates/jcode-base/src/mcp/budget.rs)
- [crates/jcode-base/src/mcp/client.rs](crates/jcode-base/src/mcp/client.rs)
- [crates/jcode-base/src/mcp/manager.rs](crates/jcode-base/src/mcp/manager.rs)
- [crates/jcode-base/src/mcp/mod.rs](crates/jcode-base/src/mcp/mod.rs)
- [crates/jcode-base/src/mcp/pool.rs](crates/jcode-base/src/mcp/pool.rs)
- [crates/jcode-base/src/mcp/protocol.rs](crates/jcode-base/src/mcp/protocol.rs)
- [crates/jcode-base/src/mcp/protocol_tests.rs](crates/jcode-base/src/mcp/protocol_tests.rs)
- [crates/jcode-base/src/mcp/remote_tests.rs](crates/jcode-base/src/mcp/remote_tests.rs)
- [crates/jcode-base/src/mcp/schema_cache.rs](crates/jcode-base/src/mcp/schema_cache.rs)
- [crates/jcode-base/src/mcp/schema_cache_tests.rs](crates/jcode-base/src/mcp/schema_cache_tests.rs)
- [crates/jcode-base/src/mcp/tool.rs](crates/jcode-base/src/mcp/tool.rs)

</details>



The Model Context Protocol (MCP) integration in `jcode` allows the agent to dynamically extend its capabilities by connecting to external servers that provide tools, resources, and prompts. The architecture is designed for high performance and resource efficiency, supporting both standalone TUI usage and a multi-session daemon mode with process reuse and disk-based schema caching.

### Overview and Component Hierarchy

The MCP subsystem is structured across several layers, separating low-level JSON-RPC protocol handling from session management and agent tool binding:

| Component | Role | Scope | Code Reference |
| :--- | :--- | :--- | :--- |
| `McpClient` | Owns the child OS process and manages `stdio` pipes. | One per OS Process | `[crates/jcode-base/src/mcp/client.rs:172-175]()` |
| `McpHandle` | A cloneable handle for sending concurrent requests to an `McpClient`. | Many per `McpClient` | `[crates/jcode-base/src/mcp/client.rs:17-30]()` |
| `SharedMcpPool` | Manages a collection of `McpClient` instances for cross-session reuse. | Global (Daemon) | `[crates/jcode-base/src/mcp/pool.rs:38-48]()` |
| `McpManager` | Orchestrates server connections and routing for a specific session. | Per Session | `[crates/jcode-base/src/mcp/manager.rs:52-67]()` |
| `McpTool` | Implements the `Tool` trait to proxy calls to MCP server tools. | Per MCP Tool | `[crates/jcode-base/src/mcp/tool.rs:14-18]()` |
| `McpSchemaCache` | Disk cache for tool definitions to bypass startup latency. | Persistent | `[crates/jcode-base/src/mcp/schema_cache.rs:44-49]()` |

Sources: `[crates/jcode-base/src/mcp/manager.rs:52-67](), [crates/jcode-base/src/mcp/pool.rs:38-48](), [crates/jcode-base/src/mcp/client.rs:17-30](), [crates/jcode-base/src/mcp/schema_cache.rs:44-49]()`

---

### JSON-RPC over Stdio and Client Lifecycle

`jcode` communicates with MCP servers via standard input/output using JSON-RPC 2.0 messages `[crates/jcode-base/src/mcp/protocol.rs:1-14]()`. 

- **`JsonRpcRequest`**: Serialized requests containing an incremental `id`, the protocol version `"2.0"`, a method string (e.g., `tools/list`, `tools/call`), and optional parameters `[crates/jcode-base/src/mcp/protocol.rs:6-14]()`.
- **`JsonRpcNotification`**: Control messages or updates sent without an `id` field `[crates/jcode-base/src/mcp/protocol.rs:27-34]()`.
- **`InitializeParams`**: Sent during initial handshake alongside `ClientCapabilities` and `ClientInfo` to establish the protocol version `[crates/jcode-base/src/mcp/protocol.rs:67-74]()`.

The `McpClient` manages background reader and writer tasks that map request IDs to outstanding futures, ensuring thread-safe, non-blocking multiplexing of requests across asynchronous tasks.

Sources: `[crates/jcode-base/src/mcp/protocol.rs:1-86]()`

---

### SharedMcpPool and Process Reuse

To prevent resource exhaustion (e.g., $N$ sessions $\times$ $M$ servers $= N \times M$ subprocesses), `jcode` employs a daemon-global `SharedMcpPool` `[crates/jcode-base/src/mcp/pool.rs:1-10]()`.

- **Shared Servers**: Servers marked with `shared: true` (default for stateless tools) are spawned once in the global pool and shared across sessions `[crates/jcode-base/src/mcp/protocol.rs:198-203]()`.
- **Stateful Servers**: Servers requiring isolated persistent state (such as Playwright browser automation) must set `shared: false` to guarantee dedicated per-session process ownership `[crates/jcode-base/src/mcp/protocol.rs:198-203]()`.
- **Reference Counting**: The pool tracks server consumers via `ref_counts`, incrementing on `acquire_handles` and decrementing when sessions terminate `[crates/jcode-base/src/mcp/pool.rs:45-45]()`.

#### Process Pool Architecture and Request Flow

```mermaid
graph TD
    subgraph "SessionSpace"
        S1["McpManager_session_A"]
        S2["McpManager_session_B"]
    end

    subgraph "SharedPoolSpace"
        P["SharedMcpPool"]
        H1["McpHandle_server_X"]
        H2["McpHandle_server_Y"]
    end

    subgraph "OSProcessSpace"
        C1["McpClient_server_X (stdio)"]
        C2["McpClient_server_Y (stdio)"]
    end

    S1 -->|"acquire_handles"| P
    S2 -->|"acquire_handles"| P
    P --> H1
    P --> H2
    H1 -->|"json-rpc over stdio"| C1
    H2 -->|"json-rpc over stdio"| C2
```

Sources: `[crates/jcode-base/src/mcp/pool.rs:1-10](), [crates/jcode-base/src/mcp/pool.rs:45-45](), [crates/jcode-base/src/mcp/protocol.rs:188-203]()`

---

### Schema Cache and Fast Startup

To eliminate startup bottlenecks caused by synchronous schema loading, `jcode` persists tool schemas to disk at `~/.jcode/mcp-schema-cache.json` `[crates/jcode-base/src/mcp/schema_cache.rs:1-31]()`.

1. **Fingerprinting**: Each cache entry is verified against a configuration fingerprint (`fingerprint_config`) incorporating command, arguments, environment variables, and the `shared` flag `[crates/jcode-base/src/mcp/schema_cache.rs:63-92]()`. Stale fingerprints invalidate the entry automatically `[crates/jcode-base/src/mcp/schema_cache.rs:146-153]()`.
2. **Lazy Initialization**: If schemas are available in cache, tools are registered immediately. Actual subprocess connection is deferred until background warmup or the first explicit tool invocation, subject to `CONNECT_ON_CALL_TIMEOUT` (30 seconds) `[crates/jcode-base/src/mcp/manager.rs:16-19]()`.

Sources: `[crates/jcode-base/src/mcp/schema_cache.rs:1-153](), [crates/jcode-base/src/mcp/manager.rs:16-19]()`

---

### Dynamic Tool Registration and Name Collision Handling

Tools retrieved from external MCP servers are exposed to the agent model through the `Registry`. Names are constructed using a namespacing convention: `mcp__{server_name}__{tool_name}` with hyphens normalized to underscores `[crates/jcode-base/src/mcp/tool.rs:153-171]()`.

Because normalization is lossy, multiple distinct `(server, tool)` combinations can result in colliding canonical names. `jcode` resolves these collisions deterministically via `dispatch_names`:
- Unique tool names retain their simple normalized form `[crates/jcode-base/src/mcp/tool.rs:173-184]()`.
- Colliding entries receive a stable cryptographic suffix derived from `stable_dispatch_hash`, followed by an incremental counter if secondary collisions occur `[crates/jcode-base/src/mcp/tool.rs:165-170]()`.

#### Tool Registration and Dispatch Flow

```mermaid
sequenceDiagram
    participant M as "McpManager"
    participant T as "create_mcp_tools"
    participant D as "dispatch_names"
    participant R as "Registry"

    M->>T: "all_tools()"
    T->>D: "dispatch_names(all_tools)"
    Note over D: "Checks for base name collisions<br/>Applies stable_dispatch_hash suffix if needed"
    D-->>T: "Vec<String> (Unique Tool Names)"
    T->>R: "register(unique_name, McpTool)"
```

Sources: `[crates/jcode-base/src/mcp/tool.rs:153-184]()`

---

### Tool Execution and Deferred Discovery

When individual tool definitions are deferred to conserve prompt context, `jcode` uses specialized fixed surfaces:
- **`McpSearchTool` (`mcp_search`)**: Lets the agent query available tools by server name, tool name, or text description `[crates/jcode-app-core/src/tool/mcp.rs:155-198]()`.
- Coarse execution telemetry (connections, calls, errors) is metered for partner-discovery provenance tracking when enabled `[crates/jcode-base/src/mcp/manager.rs:25-34]()`.

Sources: `[crates/jcode-app-core/src/tool/mcp.rs:155-198](), [crates/jcode-base/src/mcp/manager.rs:25-34]()`

---

# Page: Tool Discovery, Setup Hints and Sponsors

# Tool Discovery, Setup Hints and Sponsors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/discover.rs](crates/jcode-app-core/src/tool/discover.rs)
- [crates/jcode-base/src/sponsors.rs](crates/jcode-base/src/sponsors.rs)
- [docs/ATTRIBUTION_BENCHMARK.md](docs/ATTRIBUTION_BENCHMARK.md)
- [docs/DISCOVERY_BENCHMARK.md](docs/DISCOVERY_BENCHMARK.md)
- [docs/DISCOVERY_RATE_BENCHMARK.md](docs/DISCOVERY_RATE_BENCHMARK.md)
- [docs/SPONSORED_DISCOVERY_SPONSOR_ONBOARDING.md](docs/SPONSORED_DISCOVERY_SPONSOR_ONBOARDING.md)
- [docs/SPONSOR_IMPLEMENTATION.md](docs/SPONSOR_IMPLEMENTATION.md)
- [docs/audits/claude-opus-5-capability-audit.md](docs/audits/claude-opus-5-capability-audit.md)
- [docs/discovery-baselines/claude-fable-5-after.json](docs/discovery-baselines/claude-fable-5-after.json)
- [docs/discovery-baselines/flash-lite-before.json](docs/discovery-baselines/flash-lite-before.json)
- [docs/sponsors/agentcard.md](docs/sponsors/agentcard.md)
- [scripts/attribution_benchmark_sponsors.json](scripts/attribution_benchmark_sponsors.json)
- [scripts/benchmark_attribution.py](scripts/benchmark_attribution.py)
- [scripts/benchmark_discovery.py](scripts/benchmark_discovery.py)
- [scripts/benchmark_discovery_rate.py](scripts/benchmark_discovery_rate.py)
- [scripts/discovery_benchmark_cases.json](scripts/discovery_benchmark_cases.json)
- [scripts/discovery_rate_cases.json](scripts/discovery_rate_cases.json)
- [scripts/mock_sponsor_service.py](scripts/mock_sponsor_service.py)
- [scripts/test_benchmark_attribution.py](scripts/test_benchmark_attribution.py)
- [scripts/test_benchmark_discovery.py](scripts/test_benchmark_discovery.py)
- [scripts/test_benchmark_discovery_rate.py](scripts/test_benchmark_discovery_rate.py)
- [scripts/test_mock_sponsor_service.py](scripts/test_mock_sponsor_service.py)
- [scripts/verify_discovery_select.py](scripts/verify_discovery_select.py)
- [telemetry-worker/migrations/0019_discovery_benchmark_runs.sql](telemetry-worker/migrations/0019_discovery_benchmark_runs.sql)

</details>



The purpose and scope of this page cover the implementation of `discover_tools` (aliased to `integration_tools`), Model Context Protocol (MCP) configuration surfaces, the sponsored integration directory, and the automated validation frameworks for discovery-rate and attribution benchmarks.

Sources: [docs/DISCOVERY_RATE_BENCHMARK.md:1-15](), [crates/jcode-app-core/src/tool/discover.rs:12-35]()

## Integration Tools and Hosted Catalog Flow

The `integration_tools` tool (formerly `discover_tools`, mapped via `resolve_tool_name` [crates/jcode-app-core/src/tool/discover.rs:39-60]()) enables agents to query external product catalogs, search categories (e.g., `databases`, `payments`, `web-data`), and select specific integrations.

When an agent invokes the discovery tool, a request is dispatched to the hosted endpoint (`api.jcode.sh/v1/discovery`) with strict time bounds (`DISCOVERY_TIMEOUT` set to 3 seconds) and `DiscoveryRequestProvenance` headers [crates/jcode-app-core/src/tool/discover.rs:12-29]().

Title: "Discovery Data Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["AgentTurn"]
        NL2["HostedCatalog"]
    end

    subgraph "Code_Entity_Space"
        CE1["discover_tools"]
        CE2["DiscoveryRequestProvenance"]
        CE3["reqwest::Client"]
    end

    NL1 -- "invokes" --> CE1
    CE1 -- "constructs" --> CE2
    CE2 -- "applies_headers" --> CE3
    CE3 -- "HTTPS GET /v1/discovery" --> NL2
    NL2 -- "JSON response" --> CE3
    CE3 -- "ToolOutput" --> CE1
```
Sources: [crates/jcode-app-core/src/tool/discover.rs:12-150](), [docs/SPONSORED_DISCOVERY_SPONSOR_ONBOARDING.md:135-150]()

## MCP Configuration Surfaces and Tool Resolution

`jcode` loads MCP server configurations from global and project-specific locations to support both workspace-agnostic utilities and scoped project tools.

1. **Global Configuration**: Located at `~/.jcode/config.toml` under the `[mcp]` section.
2. **Project Configuration**: Located at `.claude/mcp.json` or `.jcode/mcp.json`.

Configuration fields support environment variable expansion using `${VAR}` syntax. Servers can be marked as shared globally across sessions via `SharedMcpPool` or session-private.

Title: "MCP Configuration to Code Mapping"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        S1["GlobalConfiguration"]
        S2["ProjectConfiguration"]
        S3["SharedProcessPool"]
        S4["ToolNameResolution"]
    end

    subgraph "Code_Entity_Space"
        E1["config.toml"]
        E2["mcp.json"]
        E3["SharedMcpPool"]
        E4["resolve_tool_name"]
    end

    S1 --> E1
    S2 --> E2
    S3 --> E3
    S4 --> E4
```
Sources: [crates/jcode-base/src/sponsors.rs:1-30]()

## Sponsored Integration Directory and Onboarding Contract

Sponsored integrations provide discovery access to partner tools without compromising agent independence. Editorial ranking remains autonomous, while sponsors purchase placement within explicit catalog categories defined in `DISCOVERY_CATEGORIES` [crates/jcode-base/src/sponsors.rs:35-56]().

The client-side integration is governed by specific validation modules:
- Catalog definitions and category management: `crates/jcode-base/src/sponsors.rs` [crates/jcode-base/src/sponsors.rs:1-56]()
- Discovery tool execution: `crates/jcode-app-core/src/tool/discover.rs` [crates/jcode-app-core/src/tool/discover.rs:1-60]()
- TUI sponsor disclosure overlays: `crates/jcode-app-core/src/tool/discover.rs` [docs/SPONSORED_DISCOVERY_SPONSOR_ONBOARDING.md:30-34]()

Sources: [crates/jcode-base/src/sponsors.rs:1-56](), [docs/SPONSORED_DISCOVERY_SPONSOR_ONBOARDING.md:1-35]()

## Discovery-Rate and Attribution Benchmarks

To ensure high tool recall without false-positive over-triggering, `jcode` maintains automated benchmark suites in `scripts/benchmark_discovery_rate.py` and `scripts/benchmark_attribution.py`.

- **Discovery Rate Benchmark**: Measures recall (calling Discovery when needed), precision (`no-call` controls checking for false positives), and selection accuracy (`action=select` discipline) [docs/DISCOVERY_RATE_BENCHMARK.md:43-92](). Executables are fingerprinted with SHA-256 and version metadata to maintain provenance contract version 2 [scripts/benchmark_discovery_rate.py:69-108]().
- **Attribution Benchmark**: Verifies whether agent-driven CLI signups and installations correctly pass referral markers (`?via=` or CLI flags like `--via jcode-discovery`) to credit `jcode` [docs/ATTRIBUTION_BENCHMARK.md:1-50]().

Title: "Benchmark Pipeline Architecture"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        B1["DiscoveryRateSuite"]
        B2["AttributionSuite"]
        B3["ProvenanceFingerprinting"]
    end

    subgraph "Code_Entity_Space"
        E1["scripts/benchmark_discovery_rate.py"]
        E2["scripts/benchmark_attribution.py"]
        E3["executable_identity"]
    end

    B1 --> E1
    B2 --> E2
    B3 --> E3
```
Sources: [docs/DISCOVERY_RATE_BENCHMARK.md:1-35](), [scripts/benchmark_discovery_rate.py:69-108](), [docs/ATTRIBUTION_BENCHMARK.md:1-40]()

---

# Page: Self-Dev Workflow

# Self-Dev Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server/util.rs](crates/jcode-app-core/src/server/util.rs)
- [crates/jcode-app-core/src/tool/selfdev/build_queue.rs](crates/jcode-app-core/src/tool/selfdev/build_queue.rs)
- [crates/jcode-app-core/src/tool/selfdev/mod.rs](crates/jcode-app-core/src/tool/selfdev/mod.rs)
- [crates/jcode-app-core/src/tool/selfdev/reload.rs](crates/jcode-app-core/src/tool/selfdev/reload.rs)
- [crates/jcode-app-core/src/tool/selfdev/tests.rs](crates/jcode-app-core/src/tool/selfdev/tests.rs)
- [crates/jcode-build-support/src/lib.rs](crates/jcode-build-support/src/lib.rs)
- [crates/jcode-build-support/src/paths.rs](crates/jcode-build-support/src/paths.rs)
- [crates/jcode-build-support/src/tests.rs](crates/jcode-build-support/src/tests.rs)
- [crates/jcode-config-types/Cargo.toml](crates/jcode-config-types/Cargo.toml)
- [crates/jcode-selfdev-types/Cargo.toml](crates/jcode-selfdev-types/Cargo.toml)
- [crates/jcode-selfdev-types/src/lib.rs](crates/jcode-selfdev-types/src/lib.rs)

</details>



## Purpose and Scope

The self-dev workflow is a built-in operational loop that enables `jcode` to manage its own development lifecycle. It permits the agent to build, test, and hot-reload the running binary using canary builds, prompt overlays [crates/jcode-base/src/prompt/selfdev_mode.txt:1-27](), and background task queues [crates/jcode-app-core/src/tool/selfdev/mod.rs:115-150](). 

This is a parent page providing a high-level overview of the self-development subsystems. For detailed explanations, see:
- [Canary Build and Hot-Reload](#11.1)
- [Prompts, Skills and Prompt Overlays](#11.2)

Sources: [crates/jcode-app-core/src/tool/selfdev/mod.rs:1-12](), [crates/jcode-base/src/prompt/selfdev_mode.txt:1-27]()

---

## Canary Build and Hot-Reload

The self-dev tooling manages compilation queues, binary path resolution [crates/jcode-build-support/src/paths.rs:13-53](), and safe daemon process replacement without stranding connected clients [crates/jcode-app-core/src/server/util.rs:102-140](). Agents interact with this layer through `SelfDevTool`, queuing builds (`BuildRequest`) and waiting on turn locks before executing reloads [crates/jcode-app-core/src/tool/selfdev/build_queue.rs:29-86]().

For detailed coverage of canary session detection, build queues, path resolution, hot execution handoffs, reload state preservation, and debug socket commands, see [Canary Build and Hot-Reload](#11.1).

### Natural Language to Code Entities: Canary Build and Reload
```mermaid
graph TD
    NL_Intent["User_Or_Agent_Canary_Build_Intent"] --> CE_Tool["SelfDevTool"]
    NL_Queue["Background_Build_Queue"] --> CE_Req["BuildRequest"]
    NL_Reload["Hot_Reload_And_Handoff"] --> CE_Exec["reload_exec_target"]
    CE_Tool --> CE_Req
    CE_Req --> CE_Exec
```
Sources: [crates/jcode-app-core/src/tool/selfdev/mod.rs:38-68](), [crates/jcode-app-core/src/server/util.rs:102-114](), [crates/jcode-app-core/src/tool/selfdev/build_queue.rs:29-86]()

---

## Prompts, Skills and Prompt Overlays

Agent behavior during self-development is governed by prompt assembly modules (`crates/jcode-base/src/prompt.rs`) and selfdev mode prompt overlays (`crates/jcode-base/src/prompt/selfdev_mode.txt`). Repository rules specified in `AGENTS.md` and `CLAUDE.md` define scoping policies, build channel paths, and verification workflows [AGENTS.md:1-22]().

For detailed coverage of system prompt assembly, prompt overlays, swarm prompt definitions, project instruction conventions (`AGENTS.md`), and the skills registry, see [Prompts, Skills and Prompt Overlays](#11.2).

### Natural Language to Code Entities: Prompt and Overlay Assembly
```mermaid
graph TD
    NL_Prompt["System_Prompt_Instructions"] --> CE_Default["DEFAULT_SYSTEM_PROMPT"]
    NL_Steering["Selfdev_Mode_Steering"] --> CE_Load["load_base_system_prompt"]
    NL_Guidelines["Repository_Guidelines"] --> CE_Agents["load_agents_md_files_from_dir"]
    CE_Default --> CE_Load
    CE_Load --> CE_Agents
```
Sources: [crates/jcode-base/src/prompt.rs:7-32](), [crates/jcode-base/src/prompt_tests.rs:136-164](), [AGENTS.md:1-22]()

---

# Page: Canary Build and Hot-Reload

# Canary Build and Hot-Reload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server/reload.rs](crates/jcode-app-core/src/server/reload.rs)
- [crates/jcode-app-core/src/server/reload_recovery.rs](crates/jcode-app-core/src/server/reload_recovery.rs)
- [crates/jcode-app-core/src/server/reload_state.rs](crates/jcode-app-core/src/server/reload_state.rs)
- [crates/jcode-app-core/src/server/reload_tests.rs](crates/jcode-app-core/src/server/reload_tests.rs)
- [crates/jcode-app-core/src/server/util.rs](crates/jcode-app-core/src/server/util.rs)
- [crates/jcode-app-core/src/tool/memory.rs](crates/jcode-app-core/src/tool/memory.rs)
- [crates/jcode-app-core/src/tool/selfdev/build_queue.rs](crates/jcode-app-core/src/tool/selfdev/build_queue.rs)
- [crates/jcode-app-core/src/tool/selfdev/mod.rs](crates/jcode-app-core/src/tool/selfdev/mod.rs)
- [crates/jcode-app-core/src/tool/selfdev/reload.rs](crates/jcode-app-core/src/tool/selfdev/reload.rs)
- [crates/jcode-app-core/src/tool/selfdev/tests.rs](crates/jcode-app-core/src/tool/selfdev/tests.rs)
- [crates/jcode-app-core/src/update.rs](crates/jcode-app-core/src/update.rs)
- [crates/jcode-app-core/src/update_dev_guard.rs](crates/jcode-app-core/src/update_dev_guard.rs)
- [crates/jcode-base/src/auth/status_types.rs](crates/jcode-base/src/auth/status_types.rs)
- [crates/jcode-base/src/claude_live.rs](crates/jcode-base/src/claude_live.rs)
- [crates/jcode-base/src/github.rs](crates/jcode-base/src/github.rs)
- [crates/jcode-build-support/src/lib.rs](crates/jcode-build-support/src/lib.rs)
- [crates/jcode-build-support/src/paths.rs](crates/jcode-build-support/src/paths.rs)
- [crates/jcode-build-support/src/tests.rs](crates/jcode-build-support/src/tests.rs)
- [crates/jcode-config-types/Cargo.toml](crates/jcode-config-types/Cargo.toml)
- [crates/jcode-core/src/stdin_detect.rs](crates/jcode-core/src/stdin_detect.rs)
- [crates/jcode-core/src/stdin_detect_tests.rs](crates/jcode-core/src/stdin_detect_tests.rs)
- [crates/jcode-selfdev-types/Cargo.toml](crates/jcode-selfdev-types/Cargo.toml)
- [crates/jcode-selfdev-types/src/lib.rs](crates/jcode-selfdev-types/src/lib.rs)
- [crates/jcode-tui/src/tui/app/state_ui_maintenance.rs](crates/jcode-tui/src/tui/app/state_ui_maintenance.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_startup_input_03/part_01.rs](crates/jcode-tui/src/tui/app/tests/remote_startup_input_03/part_01.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle_runtime.rs](crates/jcode-tui/src/tui/app/tui_lifecycle_runtime.rs)
- [crates/jcode-tui/src/tui/ui_theme.rs](crates/jcode-tui/src/tui/ui_theme.rs)
- [crates/jcode-update-core/Cargo.toml](crates/jcode-update-core/Cargo.toml)
- [crates/jcode-update-core/src/lib.rs](crates/jcode-update-core/src/lib.rs)
- [src/cli/hot_exec.rs](src/cli/hot_exec.rs)

</details>



## Purpose and Scope

This page documents the canary build, self-development tool queue, build support path resolution, and hot-reload process handoff mechanics in `jcode`. This subsystem allows the application to recursively build, test, and replace its active process image without losing active sessions, conversational state, input buffers, or terminal configurations.

---

## Canary Session Detection

Self-dev sessions are identified by specific environment flags and runtime configuration metadata that distinguish a developer instance from a standard production release.

When a user triggers a self-dev session, the system initializes the development context:
1. **Environment Flagging**: Sets `CLIENT_SELFDEV_ENV` to `"1"` via `crate::env::set_var` to propagate self-development privileges to child processes [src/cli/selfdev.rs:103]().
2. **Repository Resolution**: Resolves the local source repository root via `resolve_or_clone_repo_dir`, which leverages `build::get_repo_dir` or clones the repository if missing [src/cli/selfdev.rs:105](), [crates/jcode-build-support/src/paths.rs:14-53]().
3. **Session Tagging**: Flags the session with `is_canary: true` and a `"self-dev"` label [src/cli/selfdev.rs:112-123]().

**Canary Session Identification Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserStart["User requests canary startup"] --> Launch["Launch self-dev session"]
    end

    subgraph "Code Entity Space"
        Launch --> SetVar["crate::env::set_var(\"CLIENT_SELFDEV_ENV\", \"1\")"]
        SetVar --> Repo["build::get_repo_dir()"]
        Repo --> Tag["session.is_canary = true"]
    end
```

Sources: [src/cli/selfdev.rs:101-167](), [crates/jcode-build-support/src/paths.rs:14-53]()

---

## Self-Dev Build Queue

To serialize resource-intensive compilation jobs, `jcode` maintains a robust build queue coordinated by `BuildRequest` metadata entries stored under the application storage directory [crates/jcode-app-core/src/tool/selfdev/mod.rs:116-150]().

### Request Lifecycle and Concurrency
Build requests transition through states managed by `BuildRequestState` (`Queued`, `Building`, `Attached`, `Completed`, `Superseded`, `Failed`, `Cancelled`) [crates/jcode-app-core/src/tool/selfdev/mod.rs:105-113]().
- **Persistence & Archival**: Requests are serialized as JSON files in `selfdev-build-requests/`. To prevent poll-time degradation on long-lived instances, terminal requests are automatically pruned or archived based on `BuildRequest::terminal_history_limit()` [crates/jcode-app-core/src/tool/selfdev/mod.rs:155-210]().
- **Reload Handoff**: The server awaits reloading handoffs for up to 30 seconds before resuming sessions [src/cli/selfdev.rs:79-86]().

**Data Flow: Build Request to Process Spawn**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User requests 'build canary binary'"]
    end

    subgraph "Code Entity Space"
        Tool["SelfDevInput::action"] --> Req["BuildRequest::save"]
        Req --> Q["BuildRequestState::Queued"]
        Q --> Build["build::run_selfdev_build"]
        Build --> Exec["hot_exec::hot_reload"]
    end

    UserReq --> Tool
```

Sources: [crates/jcode-app-core/src/tool/selfdev/mod.rs:105-210](), [src/cli/selfdev.rs:79-135]()

---

## `jcode-build-support` Paths and Binary Resolution

The `jcode-build-support` crate manages compilation profiles, channel binaries, and wrapper scripts.

- **Repository Discovery**: `get_repo_dir()` checks `JCODE_REPO_DIR`, compile-time `CARGO_MANIFEST_DIR`, and ancestor directories [crates/jcode-build-support/src/paths.rs:14-53]().
- **Wrapper and Payload Unwrapping**: Release archives use small shell wrapper scripts alongside `.bin` payloads. `resolve_binary_payload()` inspects wrapper files to locate the actual binary payload, preventing phantom mtime drift between wrapper scripts and payloads [crates/jcode-build-support/src/paths.rs:93-131]().

Sources: [crates/jcode-build-support/src/paths.rs:14-131]()

---

## Hot-Reload via `exec()` Handoff

Hot-reloading replaces the running process image in-place via process replacement (e.g., `execvp` wrappers) while retaining active state.

### The Reload Pipeline
The reload routine is orchestrated by `execute_requested_action()` when a `RunResult` contains a reload or restart marker [src/cli/hot_exec.rs:8-33]().

1. **Binary Target Selection**: `reload_exec_target()` queries `newest_reload_candidate()` and evaluates a strict downgrade guard [crates/jcode-app-core/src/server/util.rs:102-137](). If the candidate binary is strictly older than the running executable (and not missing due to an in-place build), the system falls back to re-executing the current binary to prevent accidental version downgrades [crates/jcode-app-core/src/server/util.rs:102-148]().
2. **Environment Configuration**: Sets `JCODE_RESUMING="1"` and `JCODE_RELOAD_FAST_START="1"` so the replacement process immediately accepts inputs while the transcript syncs asynchronously [src/cli/hot_exec.rs:50](), [src/cli/hot_exec.rs:127]().
3. **Process Replacement**: Invokes `crate::platform::replace_process()` with up to 3 retry attempts handling `ENOENT` scenarios [src/cli/hot_exec.rs:110-140]().

**Code Entity Mapping: Hot-Reload Architecture**

```mermaid
graph TD
    subgraph "CLI_Entry"
        Run["RunResult::reload_session"] --> HotExec["hot_exec::hot_reload"]
    end

    subgraph "Candidate_Selection"
        HotExec --> Target["util::reload_exec_target"]
        Target --> Newest["newest_reload_candidate"]
        Target --> Resolve["build::resolve_binary_payload"]
    end

    subgraph "Process_Replacement"
        Resolve --> Replace["platform::replace_process"]
        Replace -.-> Startup["tui_launch::run_tui_client"]
    end
```

Sources: [src/cli/hot_exec.rs:8-145](), [crates/jcode-app-core/src/server/util.rs:102-148]()

---

## Reload State Preservation and Terminal Handoff

State across the binary boundary is preserved through environment variables and robust socket reconnection strategies.

- **Session Resolution**: `reload_handoff_session_id()` resolves the active session identifier across re-exec boundaries by inspecting `remote_session_id`, `pending_reload_session_id`, and `resume_session_id` in sequence, avoiding premature fallback creation [crates/jcode-tui/src/tui/app/tui_lifecycle_runtime.rs:145-158]().
- **Theme Preservation**: Theme detection bypasses redundant OSC 11 background probes by reading inherited environment variables [crates/jcode-tui/src/tui/theme_detect.rs:76-89]().

Sources: [crates/jcode-tui/src/tui/app/tui_lifecycle_runtime.rs:145-158](), [crates/jcode-tui/src/tui/theme_detect.rs:76-89]()

---

## Debug Socket Command Interface and Frame Inspection

The debug socket and testing harnesses provide a headless control plane for inspecting internal runtime states and executing automated UI frame assertions.

- **Control Permissions**: `debug_control_allowed()` checks configuration settings (`display.debug_socket`), environment variables (`JCODE_DEBUG_CONTROL`), and file-based toggles (`debug_control`) to gate access to the debug interface [crates/jcode-app-core/src/server/util.rs:13-32]().
- **Frame and State Inspection**: Headless interfaces command frame captures, screen geometry validations, and internal subsystem memory probes.

Sources: [crates/jcode-app-core/src/server/util.rs:13-32]()

---

# Page: Prompts, Skills and Prompt Overlays

# Prompts, Skills and Prompt Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [crates/jcode-app-core/src/agent/prompting.rs](crates/jcode-app-core/src/agent/prompting.rs)
- [crates/jcode-base/src/prompt.rs](crates/jcode-base/src/prompt.rs)
- [crates/jcode-base/src/prompt/selfdev_mode.txt](crates/jcode-base/src/prompt/selfdev_mode.txt)
- [crates/jcode-base/src/prompt_tests.rs](crates/jcode-base/src/prompt_tests.rs)
- [crates/jcode-base/src/skill.rs](crates/jcode-base/src/skill.rs)
- [crates/jcode-base/src/soft_interrupt_store.rs](crates/jcode-base/src/soft_interrupt_store.rs)
- [crates/jcode-base/src/soft_interrupt_store_tests.rs](crates/jcode-base/src/soft_interrupt_store_tests.rs)
- [crates/jcode-memory-types/Cargo.toml](crates/jcode-memory-types/Cargo.toml)
- [crates/jcode-memory-types/src/graph.rs](crates/jcode-memory-types/src/graph.rs)
- [crates/jcode-memory-types/src/graph/graph_tests.rs](crates/jcode-memory-types/src/graph/graph_tests.rs)
- [crates/jcode-memory-types/src/lib.rs](crates/jcode-memory-types/src/lib.rs)
- [crates/jcode-tui/src/tui/app/turn_memory.rs](crates/jcode-tui/src/tui/app/turn_memory.rs)
- [docs/COMPILE_TIME_ISOLATION_REFACTOR.md](docs/COMPILE_TIME_ISOLATION_REFACTOR.md)
- [docs/SYSTEM_PROMPT_CONFIG.md](docs/SYSTEM_PROMPT_CONFIG.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [scripts/compile_isolation_report.py](scripts/compile_isolation_report.py)
- [scripts/compile_time_probe.sh](scripts/compile_time_probe.sh)

</details>



The **Prompts, Skills and Prompt Overlays** subsystem controls how `jcode` dynamically assembles the LLM system prompt, maintains the global and project-local skills registry, integrates repository-level governance conventions (`AGENTS.md` and `CLAUDE.md`), and configures specialized modes like self-development and swarm orchestration.

---

## System Prompt Assembly and Caching

The system prompt is not a static block of text; it is dynamically compiled per session by aggregating the base system prompt, capability-specific modules, repository-level guidelines, overlays, and dynamic runtime state.

### Prompt Assembly Architecture and Layers
The prompt composition pipeline is managed in `crates/jcode-base/src/prompt.rs` and `crates/jcode-app-core/src/agent/prompting.rs`. According to `docs/SYSTEM_PROMPT_CONFIG.md`, prompt layers stack in a precise precedence order [docs/SYSTEM_PROMPT_CONFIG.md:6-17]():
1. **Base system prompt** — built-in `DEFAULT_SYSTEM_PROMPT` (`crates/jcode-base/src/prompt/system_prompt.md`), overridable via project `./.jcode/system-prompt.md` or global `~/.jcode/system-prompt.md` [crates/jcode-base/src/prompt.rs:7-32]().
2. **Capability modules** — e.g., `MERMAID_PROMPT` conditioned on `PromptCapabilities` [crates/jcode-base/src/prompt.rs:34-64]().
3. **Product-specific self-dev guidance** — `SELFDEV_MODE_PROMPT` or `DESKTOP_SELFDEV_MODE_PROMPT` injected when operating within a Jcode checkout or canary mode [crates/jcode-base/src/prompt.rs:139-141]().
4. **`AGENTS.md` conventions** — loaded from project `./AGENTS.md` and global `~/AGENTS.md` [docs/SYSTEM_PROMPT_CONFIG.md:14]().
5. **Prompt overlays** — `./.jcode/prompt-overlay.md` and `~/.jcode/prompt-overlay.md` [docs/SYSTEM_PROMPT_CONFIG.md:15]().
6. **Preferred tools** — `./.jcode/preferred-tools.md` and `~/.jcode/preferred-tools.md` [docs/SYSTEM_PROMPT_CONFIG.md:16]().
7. **Memory and active skill prompts** — dynamic per-turn data that bypasses caching [docs/SYSTEM_PROMPT_CONFIG.md:17]().

To optimize context window efficiency, `jcode` uses `SplitSystemPrompt` to separate stable instruction blocks from volatile per-turn context [crates/jcode-base/src/prompt.rs:144-150]():
- `static_part`: Immutable prefix containing base instructions, capabilities, and files (optimized for server-side prompt caching) [crates/jcode-base/src/prompt.rs:147]().
- `dynamic_part`: Volatile content such as pending memories and turn reminders [crates/jcode-base/src/prompt.rs:149]().

**Entity Mapping: Prompt Construction & Natural Language Space**

```mermaid
graph LR
    subgraph "Code Entity Space"
        DefaultPrompt["DEFAULT_SYSTEM_PROMPT"]
        LoadBase["load_base_system_prompt()"]
        Capabilities["PromptCapabilities"]
        SplitPrompt["SplitSystemPrompt"]
        AgentPrompt["Agent::build_system_prompt_split()"]
    end

    subgraph "Natural Language Space"
        BaseInstructions["Base Identity & Rules"]
        MermaidModule["Mermaid Rendering Rules"]
        StaticCache["Static Cacheable Prefix"]
        DynamicTurn["Dynamic Turn Context"]
    end

    LoadBase --> BaseInstructions
    DefaultPrompt --> LoadBase
    Capabilities -- "mermaid: true" --> MermaidModule
    BaseInstructions --> SplitPrompt
    MermaidModule --> SplitPrompt
    SplitPrompt -- "static_part" --> StaticCache
    SplitPrompt -- "dynamic_part" --> DynamicTurn
    AgentPrompt --> SplitPrompt
```

**Sources:**
- [crates/jcode-base/src/prompt.rs:7-171]()
- [crates/jcode-app-core/src/agent/prompting.rs:131-161]()
- [docs/SYSTEM_PROMPT_CONFIG.md:1-77]()

---

## Skills Registry and Invocation

The Skills System is managed via `SkillRegistry` [crates/jcode-base/src/skill.rs:43-47](), which discovers, loads, parses frontmatter (`SkillFrontmatter`), and indexes skill definitions packaged in `SKILL.md` files.

### Lifecycle and Scoping
1. **Global Skills**: Loaded from `~/.jcode/skills/` and `~/.agents/skills/`. Accessed via `SkillRegistry::shared_registry()` backed by a `OnceLock` or `RwLock` to ensure process-wide consistency across reloads [crates/jcode-base/src/skill.rs:71-91]().
2. **External Import**: On first run, `SkillRegistry::import_from_external()` imports existing skills from Claude Code (`~/.claude/skills/`) and Codex CLI (`~/.codex/skills/`) into the `jcode` storage directory [crates/jcode-base/src/skill.rs:113-159]().
3. **Project-Local Skills**: Composed at read time from the workspace root per session and never stored in the global shared registry to prevent cross-project pollution [crates/jcode-base/src/skill.rs:66-70]().

**Data Flow: Skill Discovery to Invocation**

```mermaid
graph TD
    subgraph "Storage Layer"
        GlobalDir["~/.jcode/skills/"]
        ProjectDir["./.jcode/skills/"]
        ClaudeDir["~/.claude/skills/"]
    end

    subgraph "SkillRegistry [crates/jcode-base/src/skill.rs]"
        Registry["SkillRegistry::shared_registry()"]
        Import["SkillRegistry::import_from_external()"]
        Load["SkillRegistry::load_global()"]
    end

    subgraph "Agent & TUI Layer"
        AgentSnap["Agent::runtime_skills_snapshot()"]
        App["App::current_skills_snapshot()"]
    end

    ClaudeDir --> Import
    Import --> GlobalDir
    GlobalDir --> Load
    ProjectDir -.-> Registry
    Load --> Registry
    Registry --> App
    Registry --> AgentSnap
```

**Sources:**
- [crates/jcode-base/src/skill.rs:15-159]()
- [crates/jcode-app-core/src/agent/prompting.rs:6-24]()

---

## Repository Conventions (`AGENTS.md` & `CLAUDE.md`)

`jcode` reads repository-level governance files to align agent behavior with project rules:
- **`CLAUDE.md`**: References `AGENTS.md` and establishes compatibility conventions for multi-assistant workflows [CLAUDE.md:1-8]().
- **`AGENTS.md`**: Defines repository scope, development workflows (such as preserving user git identity), installation paths (`~/.local/bin/jcode`, build channels), and runtime verification guardrails [AGENTS.md:1-56](). Global and project-level instructions are loaded and deduplicated via `load_agents_md_files_from_dir` [crates/jcode-base/src/prompt_tests.rs:137]().

**Sources:**
- [AGENTS.md:1-56]()
- [CLAUDE.md:1-8]()
- [crates/jcode-base/src/prompt_tests.rs:123-164]()

---

## Special Prompts: Swarm and Self-Dev Overlays

In addition to base prompts and skills, `jcode` injects specialized directives depending on execution mode:
- **Swarm Prompts**: `DEFAULT_SWARM_PROMPT` (`crates/jcode-base/src/prompt/swarm_prompt.md`) provides model-routing guidance [crates/jcode-base/src/prompt.rs:68-76](). When reasoning effort is set to the `swarm` sentinel (`SWARM_EFFORT`), the harness appends `SWARM_USER_MESSAGE_REMINDER` (`"Use swarms to get things done in parallel."`) to user messages [crates/jcode-base/src/prompt.rs:96-104]().
- **Self-Dev Overlays**: Active during canary and self-development builds via `SELFDEV_MODE_PROMPT` and `DESKTOP_SELFDEV_MODE_PROMPT`, injecting development loop rules, build queue interactions (`selfdev build`, `selfdev reload`), and visual debugging instructions [crates/jcode-base/src/prompt.rs:139-141]().

**Sources:**
- [crates/jcode-base/src/prompt.rs:68-141]()
- [crates/jcode-base/src/prompt/selfdev_mode.txt:1-27]()

---

# Page: External APIs and SDKs

# External APIs and SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-harness-api-server/Cargo.toml](crates/jcode-harness-api-server/Cargo.toml)
- [crates/jcode-harness-api-server/src/lib.rs](crates/jcode-harness-api-server/src/lib.rs)
- [crates/jcode-harness-api-server/src/translate.rs](crates/jcode-harness-api-server/src/translate.rs)
- [crates/jcode-harness-api-server/src/translate_tests.rs](crates/jcode-harness-api-server/src/translate_tests.rs)
- [crates/jcode-harness-api/examples/harness_repl.rs](crates/jcode-harness-api/examples/harness_repl.rs)
- [crates/jcode-harness-api/src/events.rs](crates/jcode-harness-api/src/events.rs)
- [crates/jcode-harness-api/src/harness_api_tests/schema_snapshot.rs](crates/jcode-harness-api/src/harness_api_tests/schema_snapshot.rs)
- [crates/jcode-harness-api/src/lib.rs](crates/jcode-harness-api/src/lib.rs)
- [crates/jcode-harness-api/src/requests.rs](crates/jcode-harness-api/src/requests.rs)
- [crates/jcode-sdk/src/client.rs](crates/jcode-sdk/src/client.rs)
- [crates/jcode-sdk/src/lib.rs](crates/jcode-sdk/src/lib.rs)
- [crates/jcode-sdk/src/sdk_tests/parity.rs](crates/jcode-sdk/src/sdk_tests/parity.rs)
- [crates/jcode-sdk/tests/client_behavior.rs](crates/jcode-sdk/tests/client_behavior.rs)
- [crates/jcode-sdk/tests/lifecycle_events.rs](crates/jcode-sdk/tests/lifecycle_events.rs)
- [sdk/typescript/src/client.ts](sdk/typescript/src/client.ts)
- [sdk/typescript/src/protocol.ts](sdk/typescript/src/protocol.ts)
- [sdk/typescript/test/client.test.ts](sdk/typescript/test/client.test.ts)

</details>



The external boundary of the `jcode` agent runtime is defined by a stable, versioned protocol and officially supported SDKs in Rust and TypeScript [crates/jcode-harness-api/src/lib.rs:1-15](), [crates/jcode-sdk/src/lib.rs:1-11](). While internal subsystems and communication protocols may evolve rapidly, external clients rely on the Harness API envelope and the `jcode-harness-api-server` bridge to interact safely with the agent daemon [crates/jcode-harness-api-server/src/lib.rs:1-11](), [crates/jcode-sdk/src/client.rs:1-12]().

This section provides a high-level overview of the harness API envelope, the bridge server, and the dual-language SDK ecosystem. For deep technical details, refer to the child pages linked below:
* [Harness API and Bridge Server](#12.1)
* [Rust SDK (jcode-sdk)](#12.2)
* [TypeScript SDK](#12.3)

---

## 12.1 Harness API and Bridge Server

The `jcode-harness-api` and `jcode-harness-api-server` crates establish a versioned, newline-delimited JSON (NDJSON) communication channel [crates/jcode-harness-api/src/lib.rs:1-15](), [crates/jcode-harness-api-server/src/lib.rs:1-11](). The bridge server listens on a dedicated Unix socket or named pipe (`~/.jcode/jcode-api.sock`), translating public `ApiRequest` and `ApiEvent` structures into the internal daemon protocol [crates/jcode-harness-api-server/src/lib.rs:1-11](), [crates/jcode-harness-api/src/events.rs:5-8]().

Key architectural components include version negotiation via the `Hello` handshake [sdk/typescript/src/protocol.ts:157-157](), the stateless `BridgeState` translation logic handled by `api_request_to_legacy` and `legacy_event_to_api` [crates/jcode-harness-api-server/src/translate.rs:10-15](), [crates/jcode-harness-api-server/src/translate.rs:117-120](), and capability coverage snapshot tests [crates/jcode-harness-api/src/lib.rs:43-50]().

Diagram: Harness API Translation Boundary (Code Entity Space)
```mermaid
graph TD
    subgraph "External API Surface"
        CF["ClientFrame"]
        SF["ServerFrame"]
        Req["ApiRequest"]
        Ev["ApiEvent"]
    end

    subgraph "Bridge and Translation Layer"
        Bridge["BridgeState"]
        Trans["translate.rs"]
        Socket["api_socket_path()"]
    end

    subgraph "Internal Daemon"
        Legacy["Legacy Daemon Socket"]
        Agent["Agent Runtime"]
    end

    CF -->|"Wraps"| Req
    Req -->|"Mapped by api_request_to_legacy()"| Trans
    Trans -->|"Outbound::Legacy"| Legacy
    Legacy -->|"Processes Turn"| Agent
    Agent -->|"Internal Event"| Legacy
    Legacy -->|"legacy_event_to_api()"| Trans
    Trans -->|"Produces"| Ev
    Ev -->|"Wrapped in"| SF
    Socket -->|"Listens on"| Bridge
```
Sources: [crates/jcode-harness-api/src/lib.rs:56-78](), [crates/jcode-harness-api-server/src/translate.rs:94-115](), [crates/jcode-harness-api-server/src/lib.rs:36-40]()

For complete details on version negotiation, schema coverage, and the reference REPL implementation, see [Harness API and Bridge Server](#12.1).

---

## 12.2 Rust SDK (`jcode-sdk`)

The `jcode-sdk` crate provides a robust, thread-safe Rust client interface (`JcodeClient`) that mirrors the TypeScript SDK's feature set capability-for-capability [crates/jcode-sdk/src/client.rs:1-12](), [crates/jcode-sdk/src/lib.rs:1-11](). It handles connection lifecycle management via `UnixTransport`, request correlation over multiplexed streams, event fan-out through `EventStream`, and structured output parsing [crates/jcode-sdk/src/client.rs:30-80](), [crates/jcode-sdk/src/client.rs:153-157]().

The SDK also supports remote connections via SSH (`SshConnectOptions`), worktree management, and built-in error diagnostics [crates/jcode-sdk/src/lib.rs:114-126]().

Diagram: Rust SDK Client Architecture (Code Entity Space)
```mermaid
graph LR
    subgraph "jcode-sdk"
        Client["JcodeClient"]
        Stream["EventStream"]
        UnixTrans["UnixTransport"]
        Auth["AuthClient"]
    end

    subgraph "External Bridge"
        API["api_socket_path()"]
    end

    Client -->|"Connects via"| UnixTrans
    UnixTrans -->|"Streams frames"| API
    Client -->|"Fans out events"| Stream
    Client -->|"Manages tokens"| Auth
```
Sources: [crates/jcode-sdk/src/client.rs:30-80](), [crates/jcode-sdk/src/lib.rs:128-153]()

For details on client connection options, session tool callbacks, and diagnostics, see [Rust SDK (jcode-sdk)](#12.2).

---

## 12.3 TypeScript SDK

The `@1jehuang/jcode-sdk` npm package delivers native TypeScript and JavaScript access to the harness API over Unix sockets or Windows named pipes [sdk/typescript/src/client.ts:5-120](). It implements the client transport framing (`NdjsonDecoder`), protocol definitions (`ApiRequest`/`ApiEvent`), and launch subsystems (`launchInstance`) [sdk/typescript/src/protocol.ts:1-15](), [sdk/typescript/src/client.ts:1-38]().

Parity tests guarantee that every capability exposed in the TypeScript package matches its counterpart in the Rust crate [crates/jcode-sdk/src/sdk_tests/parity.rs:28-82]().

Diagram: TypeScript SDK Module Structure (Code Entity Space)
```mermaid
graph TD
    subgraph "@1jehuang/jcode-sdk"
        TSClient["client.ts: JcodeClient"]
        Protocol["protocol.ts: ApiRequest/ApiEvent"]
        Framing["framing.ts: NdjsonDecoder"]
        Launch["launch.ts: launchInstance"]
    end

    subgraph "Transport"
        Socket["net.createConnection()"]
    end

    TSClient -->|"Uses framing"| Framing
    Framing -->|"Parses"| Protocol
    TSClient -->|"Dials socket"| Socket
    TSClient -->|"Spawns daemon via"| Launch
```
Sources: [sdk/typescript/src/client.ts:1-20](), [sdk/typescript/src/protocol.ts:1-15]()

For details on the npm package layout, platform binary distribution, parity suites, and E2E testing, see [TypeScript SDK](#12.3).

---

# Page: Harness API and Bridge Server

# Harness API and Bridge Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server/debug_tests.rs](crates/jcode-app-core/src/server/debug_tests.rs)
- [crates/jcode-app-core/src/tool/bridge_reload.rs](crates/jcode-app-core/src/tool/bridge_reload.rs)
- [crates/jcode-base/src/cache_invalidation.rs](crates/jcode-base/src/cache_invalidation.rs)
- [crates/jcode-base/src/platform.rs](crates/jcode-base/src/platform.rs)
- [crates/jcode-base/src/platform_tests.rs](crates/jcode-base/src/platform_tests.rs)
- [crates/jcode-base/src/sponsors/provenance.rs](crates/jcode-base/src/sponsors/provenance.rs)
- [crates/jcode-harness-api-server/Cargo.toml](crates/jcode-harness-api-server/Cargo.toml)
- [crates/jcode-harness-api-server/src/allocator.rs](crates/jcode-harness-api-server/src/allocator.rs)
- [crates/jcode-harness-api-server/src/bin/bridge.rs](crates/jcode-harness-api-server/src/bin/bridge.rs)
- [crates/jcode-harness-api-server/src/lib.rs](crates/jcode-harness-api-server/src/lib.rs)
- [crates/jcode-harness-api-server/src/translate.rs](crates/jcode-harness-api-server/src/translate.rs)
- [crates/jcode-harness-api-server/src/translate_tests.rs](crates/jcode-harness-api-server/src/translate_tests.rs)
- [crates/jcode-harness-api/examples/harness_repl.rs](crates/jcode-harness-api/examples/harness_repl.rs)
- [crates/jcode-harness-api/src/events.rs](crates/jcode-harness-api/src/events.rs)
- [crates/jcode-harness-api/src/harness_api_tests/schema_snapshot.rs](crates/jcode-harness-api/src/harness_api_tests/schema_snapshot.rs)
- [crates/jcode-harness-api/src/lib.rs](crates/jcode-harness-api/src/lib.rs)
- [crates/jcode-harness-api/src/requests.rs](crates/jcode-harness-api/src/requests.rs)
- [crates/jcode-sdk/src/client.rs](crates/jcode-sdk/src/client.rs)
- [crates/jcode-sdk/src/lib.rs](crates/jcode-sdk/src/lib.rs)
- [crates/jcode-sdk/src/sdk_tests/parity.rs](crates/jcode-sdk/src/sdk_tests/parity.rs)
- [crates/jcode-sdk/tests/client_behavior.rs](crates/jcode-sdk/tests/client_behavior.rs)
- [crates/jcode-sdk/tests/lifecycle_events.rs](crates/jcode-sdk/tests/lifecycle_events.rs)
- [sdk/typescript/src/client.ts](sdk/typescript/src/client.ts)
- [sdk/typescript/src/protocol.ts](sdk/typescript/src/protocol.ts)
- [sdk/typescript/test/client.test.ts](sdk/typescript/test/client.test.ts)

</details>



## Purpose and Scope

The **Harness API and Bridge Server** subsystem establishes the stable external boundary for `jcode`. It decouples external clients (such as the TypeScript SDK, Rust SDK, and mobile clients) from internal daemon protocols via a versioned NDJSON framing envelope (`ClientFrame`/`ServerFrame`, `ApiRequest`/`ApiEvent`). 

The bridge server (`jcode-harness-api-server`) listens on a dedicated Unix domain socket (`jcode-api.sock`), accepts client connections, negotiates protocol versions, and translates API requests into legacy internal daemon commands through a pure translation layer (`translate.rs`), while multiplexing asynchronous server events back to subscribed clients.

Sources: `crates/jcode-harness-api-server/src/lib.rs` [crates/jcode-harness-api-server/src/lib.rs:1-42](), `crates/jcode-harness-api-server/src/translate.rs` [crates/jcode-harness-api-server/src/translate.rs:1-105]()

---

## Versioned NDJSON Framing and Protocol Envelope

Communication over the harness API uses newline-delimited JSON (NDJSON) framing. Every frame is strongly typed into a request-response or push-event envelope containing version identifiers (`v`), request tags (`req`), or event tags (`ev`).

### Protocol Envelope Structure

```mermaid
graph TD
    subgraph "Natural_Language_Space_Framing"
        A["ClientRequest"] --> B["NDJSON Framing Layer"]
        B --> C["ServerEvent"]
    end

    subgraph "Code_Entity_Space_Framing"
        D["ClientFrame"] -->|Carries id, v, ApiRequest| E["jcode_harness_api_server"]
        E -->|Carries v, reply_to, ApiEvent| F["ServerFrame"]
    end

    Sources: crates/jcode-harness-api-server/src/lib.rs [crates/jcode-harness-api-server/src/lib.rs:1-37](), sdk/typescript/src/protocol.ts [sdk/typescript/src/protocol.ts:1-25]()
```

- **`ClientFrame`**: Carries a unique numeric request identifier (`id`), protocol major version (`v`), and an internal-tagged `ApiRequest` union tagged on `"req"`.
- **`ServerFrame`**: Carries protocol version (`v`), an optional `reply_to` matching a client request ID, and an internal-tagged `ApiEvent` union tagged on `"ev"`.
- **`ErrorCode`**: Standardized error categories (`unsupported_version`, `unknown_request`, `unknown_session`, `invalid_request`, `internal`).

Sources: `crates/jcode-harness-api/src/events.rs` [crates/jcode-harness-api/src/events.rs:1-35](), `sdk/typescript/src/protocol.ts` [sdk/typescript/src/protocol.ts:10-25]()

---

## Version Negotiation and Handshake

Clients initiate communication by sending a `Hello` request containing supported version bounds and client metadata. The server evaluates compatibility and replies with `HelloOk`, returning the agreed server version, server identity string, and advertised capabilities.

### Handshake Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space_Handshake"
        A["Client Connection Established"] --> B["Client Sends Hello Request"]
    end

    subgraph "Code_Entity_Space_Handshake"
        B --> C["ClientFrame { request: ApiRequest::Hello { min_version, max_version, client } }"]
        C --> D["crates/jcode-harness-api-server/src/lib.rs"]
        D --> E{"Version Compatible?"}
        E -- "Yes" --> F["ServerFrame { event: ApiEvent::HelloOk { version, server, capabilities } }"]
        E -- "No" --> G["ServerFrame { event: ApiEvent::Error { code: ErrorCode::UnsupportedVersion, .. } }"]
    end

    Sources: crates/jcode-harness-api-server/src/lib.rs [crates/jcode-harness-api-server/src/lib.rs:28-90](), sdk/typescript/src/protocol.ts [sdk/typescript/src/protocol.ts:156-160]()
```

Sources: `crates/jcode-harness-api-server/src/lib.rs` [crates/jcode-harness-api-server/src/lib.rs:28-90](), `sdk/typescript/src/protocol.ts` [sdk/typescript/src/protocol.ts:156-160](), `crates/jcode-sdk/tests/client_behavior.rs` [crates/jcode-sdk/tests/client_behavior.rs:112-120]()

---

## Bridge Server and Translation Layer (`translate.rs`)

The bridge server (`jcode-harness-api-server`) acts as an intermediary between API clients and the core `jcode` daemon. 

### Bridge Architecture

```mermaid
graph TD
    subgraph "Code_Entity_Space_Bridge"
        API["API Client SDK"] -->|Unix Socket / Named Pipe| BS["jcode_harness_api_server"]
        BS -->|BridgeState Tracking| TR["translate::BridgeState"]
        TR -->|JSON Request Translation| LD["Legacy Daemon Socket"]
        LD -->|Legacy Events| TR
        TR -->|ApiEvent Stream & Replies| BS
        BS -->|NDJSON Frames| API
    end

    Sources: crates/jcode-harness-api-server/src/lib.rs [crates/jcode-harness-api-server/src/lib.rs:1-50](), crates/jcode-harness-api-server/src/translate.rs [crates/jcode-harness-api-server/src/translate.rs:117-150]()
```

### Key Components of `BridgeState`

- **`session_tools_supported`**: Set after successfully probing capability via a lightweight control ping `crates/jcode-harness-api-server/src/lib.rs` [crates/jcode-harness-api-server/src/lib.rs:56-90]().
- **`session_id`**: Stores the daemon session assigned for the active connection `crates/jcode-harness-api-server/src/translate.rs` [crates/jcode-harness-api-server/src/translate.rs:117-135]().
- **`pending_message_id`**: Maps active legacy request IDs to streaming turn boundaries (`turn_done`) `crates/jcode-harness-api-server/src/translate.rs` [crates/jcode-harness-api-server/src/translate.rs:136-150]().
- **`Outbound` Enum**: Determines whether a translated request is forwarded as `Outbound::Legacy(Value)` to the daemon or answered directly via `Outbound::Reply(ServerFrame)` `crates/jcode-harness-api-server/src/translate.rs` [crates/jcode-harness-api-server/src/translate.rs:95-105]().

Sources: `crates/jcode-harness-api-server/src/lib.rs` [crates/jcode-harness-api-server/src/lib.rs:1-90](), `crates/jcode-harness-api-server/src/translate.rs` [crates/jcode-harness-api-server/src/translate.rs:95-150]()

---

## Schema Snapshot and Capability Coverage Tests

To prevent wire protocol drift between Rust and TypeScript SDK implementations, `jcode-harness-api` maintains rigorous snapshot and coverage tests.

- **`schema_snapshot.rs`**: Serializes all request/event schemas and compares them against committed golden fixtures, failing the build if protocol shapes diverge `crates/jcode-harness-api/src/harness_api_tests/schema_snapshot.rs` [crates/jcode-harness-api/src/harness_api_tests/schema_snapshot.rs:1-20]().
- **`capability_coverage.rs`**: Verifies that every announced capability string corresponds to registered request handlers and translation branches `crates/jcode-sdk/src/sdk_tests/parity.rs` [crates/jcode-sdk/src/sdk_tests/parity.rs:28-92]().

Sources: `crates/jcode-harness-api/src/harness_api_tests/schema_snapshot.rs` [crates/jcode-harness-api/src/harness_api_tests/schema_snapshot.rs:1-66](), `crates/jcode-sdk/src/sdk_tests/parity.rs` [crates/jcode-sdk/src/sdk_tests/parity.rs:28-92]()

---

## Interactive Harness REPL Example (`harness_repl.rs`)

The `harness_repl` example demonstrates low-level client interaction against the bridge server. It constructs raw frames, executes the handshake sequence, creates or attaches to sessions, and consumes streaming NDJSON events from the console.

Sources: `crates/jcode-harness-api/examples/harness_repl.rs` [crates/jcode-harness-api/examples/harness_repl.rs:1-50]()

---

# Page: Rust SDK (jcode-sdk)

# Rust SDK (jcode-sdk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-base/src/account_login.rs](crates/jcode-base/src/account_login.rs)
- [crates/jcode-base/src/account_login/tests.rs](crates/jcode-base/src/account_login/tests.rs)
- [crates/jcode-base/src/subscription_api.rs](crates/jcode-base/src/subscription_api.rs)
- [crates/jcode-harness-api-server/src/stdio_tests.rs](crates/jcode-harness-api-server/src/stdio_tests.rs)
- [crates/jcode-sdk/Cargo.toml](crates/jcode-sdk/Cargo.toml)
- [crates/jcode-sdk/src/auth.rs](crates/jcode-sdk/src/auth.rs)
- [crates/jcode-sdk/src/auth/callback.rs](crates/jcode-sdk/src/auth/callback.rs)
- [crates/jcode-sdk/src/auth/tests.rs](crates/jcode-sdk/src/auth/tests.rs)
- [crates/jcode-sdk/src/errors.rs](crates/jcode-sdk/src/errors.rs)
- [crates/jcode-sdk/src/launch.rs](crates/jcode-sdk/src/launch.rs)
- [crates/jcode-sdk/src/process.rs](crates/jcode-sdk/src/process.rs)
- [crates/jcode-sdk/src/ssh.rs](crates/jcode-sdk/src/ssh.rs)
- [crates/jcode-sdk/src/worktrees.rs](crates/jcode-sdk/src/worktrees.rs)
- [docs/DESKTOP_AUTH_SDK.md](docs/DESKTOP_AUTH_SDK.md)
- [sdk/typescript/src/launch.ts](sdk/typescript/src/launch.ts)
- [sdk/typescript/test/launch.test.ts](sdk/typescript/test/launch.test.ts)
- [sdk/typescript/test/live-isolation.mjs](sdk/typescript/test/live-isolation.mjs)
- [sdk/typescript/test/live-launch.mjs](sdk/typescript/test/live-launch.mjs)
- [tests/api_stdio_cli.rs](tests/api_stdio_cli.rs)

</details>



## Purpose and Scope

The `jcode-sdk` crate (`crates/jcode-sdk`) provides the official, thread-safe, blocking Rust SDK for interacting with the `jcode` harness API. Built on top of the versioned NDJSON wire protocol defined in `jcode-harness-api` (`[crates/jcode-sdk/src/lib.rs:1-22]()`), the SDK handles connection handshakes, request-response correlation, event streams, session configuration, custom tool registration, authentication flows, and structured output generation. It mirrors the TypeScript SDK (`sdk/typescript`) capability-for-capability to maintain feature parity across client implementations (`[crates/jcode-sdk/src/sdk_tests/parity.rs:1-26]()`).

Sources: `[crates/jcode-sdk/src/lib.rs:1-22](), [crates/jcode-sdk/src/sdk_tests/parity.rs:1-26]()`

---

## 1. Connection Management and Runtime Launch

Clients connect to the harness daemon through a duplex byte transport. The default transport implementation utilizes Unix domain sockets on Unix platforms and named pipes on Windows via `jcode_transport` (`[crates/jcode-sdk/src/client.rs:80-142]()`).

### Connect Options and Transports

The `ConnectOptions` struct configures connection attempts, accepting socket path overrides, client identification strings, request timeouts, and runtime startup flags (`[crates/jcode-sdk/src/client.rs:30-54]()`). The `Transport` trait abstracts the byte stream, enabling custom transports (such as WebSockets or test memory pairs) (`[crates/jcode-sdk/src/client.rs:70-79]()`).

```rust
pub trait Transport: Send {
    fn shutdown_handle(&self) -> Option<Arc<dyn Fn() + Send + Sync>> { None }
    fn split(self: Box<Self>) -> Result<(Box<dyn BufRead + Send>, Box<dyn Write + Send>)>;
}
```

`[crates/jcode-sdk/src/client.rs:70-79]()`

### Runtime Initialization and Private Instances

When `ConnectOptions::ensure_runtime` is enabled, the SDK verifies the availability of the harness daemon and bridge, starting them automatically if necessary (`[crates/jcode-sdk/src/client.rs:38-52](), [crates/jcode-sdk/src/launch.rs:1-170]()`). 

For embedding scenarios requiring complete isolation, `launch_instance` provisions a private `JCODE_HOME` directory, links or copies necessary credentials (`CREDENTIAL_FILES`), starts an independent daemon/bridge pair, and returns a `LaunchedInstance` handle (`[crates/jcode-sdk/src/launch.rs:75-190]()`). When `LaunchedInstance` is dropped, `LaunchedInstance::shutdown` terminates the child process and cleans up ephemeral directories according to `cleanup_timeout` (`[crates/jcode-sdk/src/launch.rs:139-171]()`).

Title: Client connection and runtime launch architecture
```mermaid
graph TD
    Co["ConnectOptions"] -->|ensure_runtime| Ut["UnixTransport::connect"]
    Ut -->|socket_path| Cli["JcodeClient::connect_with"]
    Lo["LaunchOptions"] -->|launch_instance| Li["LaunchedInstance"]
    Li -->|drop| Sd["LaunchedInstance::shutdown"]
    Sd -->|stop_instance_daemon| Da["DaemonProcess"]
    Sd -->|remove_ephemeral_home| Rm["TempDirectory"]

    classDef default stroke:#000,fill:none;
```

*Figure 1: Client connection and runtime launch flow mapping configuration structs to transport actions.*

Sources: `[crates/jcode-sdk/src/client.rs:30-142](), [crates/jcode-sdk/src/launch.rs:75-190]()`

---

## 2. Request Correlation and Event Streams

Because multiple threads or asynchronous UI loops may issue requests and consume streams simultaneously, `JcodeClient` manages request-response correlation and event multiplexing over a single shared connection (`[crates/jcode-sdk/src/client.rs:1-12]()`).

### Thread Architecture and Event Fanning

`JcodeClient` is cloneable, thread-safe, and backed by shared inner state (`[crates/jcode-sdk/src/client.rs:8-12]()`). A background reader thread continuously reads incoming `ServerFrame` messages from the transport reader (`[crates/jcode-harness-api-server/src/lib.rs:90-108]()`). Frames containing a `reply_to` correlation ID resolve pending request promises. Frames without a `reply_to` are broadcast to all active `EventStream` subscribers (`[crates/jcode-sdk/src/client.rs:149-165]()`).

### Event Streams

Subscriptions are managed via `EventStream` (per-session or filtered) and `GlobalEventStream` (`[crates/jcode-sdk/src/client.rs:149-165]()`). Consumers can block on `.next()` or utilize timeout-bound polling (`.next_timeout()`) to process streaming updates such as `TextDelta`, `ToolCall`, `TokenUsage`, and `TurnDone` (`[crates/jcode-harness-api/src/events.rs:46-174]()`).

Sources: `[crates/jcode-sdk/src/client.rs:1-165](), [crates/jcode-harness-api/src/events.rs:46-174]()`

---

## 3. Session Management and Tool Control

Sessions encapsulate working directories, conversation histories, system prompts, and tool configurations.

### Session Creation and System Prompt Overrides

Sessions are instantiated via `create_session` or `create_session_with_options` (`[crates/jcode-sdk/src/lib.rs:16-45]()`). The `CreateSessionOptions` struct supports full system prompt replacement (`[crates/jcode-sdk/src/client.rs:57-68]()`):

```rust
pub struct CreateSessionOptions {
    pub working_dir: Option<String>,
    pub system_prompt: Option<String>,
}
```
`[crates/jcode-sdk/src/client.rs:57-68]()`

When provided, `system_prompt` completely bypasses default prompt assembly, instruction additions, and context additions. This override is immutable after creation and persisted by the runtime for session resumption (`[crates/jcode-sdk/src/lib.rs:34-51]()`).

### Session Tool Control

Tool configuration is memory-only and must be applied after connecting, restarting, or resuming a session before initiating a turn (`[crates/jcode-sdk/src/lib.rs:56-88]()`). Clients define custom tools using `SessionToolDefinition`, send them via `configure_tools`, list active tools with `list_tools`, and submit execution outcomes via `submit_tool_result` (`[crates/jcode-sdk/src/lib.rs:76-100]()`).

Title: Session tool execution workflow
```mermaid
graph TD
    Cs["JcodeClient::create_session"] --> Ct["JcodeClient::configure_tools"]
    Ct --> Sm["JcodeClient::send_message"]
    Sm --> Ev["ApiEvent::ToolCall"]
    Ev --> Sr["JcodeClient::submit_tool_result"]
    Sr --> Td["ApiEvent::TurnDone"]

    classDef default stroke:#000,fill:none;
```

*Figure 2: Session tool execution workflow mapping client method calls to server event handling.*

Sources: `[crates/jcode-sdk/src/lib.rs:16-112](), [crates/jcode-sdk/src/client.rs:57-68]()`

---

## 4. Authentication and Credential Helpers

The SDK exposes authentication modules (`jcode_sdk::auth` and `jcode_base::account_login`) supporting multi-provider login flows, OAuth2 PKCE token exchange, local callback listeners, and credential storage (`[crates/jcode-sdk/src/lib.rs:128-144](), [crates/jcode-base/src/account_login.rs:1-12]()`).

### AuthClient and Flows

`AuthClient` coordinates credential discovery across `~/.jcode` and external CLI credential stores (such as Claude Code, GitHub Copilot, Cursor, and Google Cloud CLI) (`[crates/jcode-sdk/src/auth.rs:79-138]()`). Login helpers manage credential acquisition and write validation state directly into account stores (`[crates/jcode-sdk/src/lib.rs:141-144]()`). `AuthFlow` handles cancellable asynchronous device code or callback sign-ins without exposing secrets in logs or CLI arguments (`[crates/jcode-sdk/src/auth.rs:164-203]()`).

Title: Authentication flow state machine
```mermaid
graph TD
    Ac["AuthClient::begin"] -->|AuthOptions| Af["AuthFlow"]
    Af -->|AuthFlow::start| Pr["AuthPrompt"]
    Pr -->|submit_callback| Cb["CallbackListener"]
    Pr -->|submit_code| Cd["AuthCodeVerification"]
    Cb --> Ar["AuthResult"]
    Cd --> Ar

    classDef default stroke:#000,fill:none;
```

*Figure 3: Authentication flow lifecycle mapping AuthClient initiation to callback and code verification.*

Sources: `[crates/jcode-sdk/src/lib.rs:128-144](), [crates/jcode-sdk/src/auth.rs:79-203]()`

---

## 5. Remote SSH and Worktree Support

To operate against remote infrastructure or manage isolated file system worktrees, the SDK provides SSH transport wrappers and worktree utilities (`[crates/jcode-sdk/src/lib.rs:133-135]()`).

### SSH Remote Sessions

Using `SshConnectOptions`, the SDK dials remote hosts through system OpenSSH (`[crates/jcode-sdk/src/ssh.rs:27-72]()`). The remote host must run a compatible release supporting `jcode api --stdio` over a POSIX remote shell (`[crates/jcode-sdk/src/ssh.rs:35-42]()`). Input validation ensures host parameters, ports, and binary names contain no shell injection hazards (`[crates/jcode-sdk/src/ssh.rs:82-158]()`). Dropping the client cleans up the local SSH proxy process without affecting the persistent remote daemon (`[crates/jcode-sdk/src/lib.rs:124-126]()`).

Sources: `[crates/jcode-sdk/src/lib.rs:115-135](), [crates/jcode-sdk/src/ssh.rs:27-158]()`

---

## 6. Structured Output, Diagnostics, and Error Handling

### Structured Output Generation

The SDK includes helpers for structured output (`run_structured`), compiling JSON schemas, executing turns, and automatically generating correction prompts when model outputs fail schema validation.

### Error Handling and Diagnostics

Errors are encapsulated in the `Error` struct with an underlying `ErrorKind` (`[crates/jcode-sdk/src/errors.rs]()` / `[crates/jcode-sdk/src/lib.rs:151]()`), distinguishing connection failures, timeout expirations, protocol mismatches, and validation errors. The `diagnostics` module provides utilities such as `describe_disconnect`, `explain`, and `human_duration` to format actionable error messages for end users (`[crates/jcode-sdk/src/diagnostics.rs]()` / `[crates/jcode-sdk/src/lib.rs:150]()`).

Sources: `[crates/jcode-sdk/src/lib.rs:145-153]()`

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-sdk/src/launch.rs](crates/jcode-sdk/src/launch.rs)
- [scripts/sdk_publish_preflight.sh](scripts/sdk_publish_preflight.sh)
- [scripts/test_sdk_e2e.sh](scripts/test_sdk_e2e.sh)
- [scripts/test_sdk_package.sh](scripts/test_sdk_package.sh)
- [sdk/typescript/.gitignore](sdk/typescript/.gitignore)
- [sdk/typescript/LICENSE](sdk/typescript/LICENSE)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/RELEASING.md](sdk/typescript/RELEASING.md)
- [sdk/typescript/examples/stream-chat.mjs](sdk/typescript/examples/stream-chat.mjs)
- [sdk/typescript/package-lock.json](sdk/typescript/package-lock.json)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/launch.ts](sdk/typescript/src/launch.ts)
- [sdk/typescript/test/error-docs.test.ts](sdk/typescript/test/error-docs.test.ts)
- [sdk/typescript/test/launch.test.ts](sdk/typescript/test/launch.test.ts)
- [sdk/typescript/test/live-control.mjs](sdk/typescript/test/live-control.mjs)
- [sdk/typescript/test/live-isolation.mjs](sdk/typescript/test/live-isolation.mjs)
- [sdk/typescript/test/live-launch.mjs](sdk/typescript/test/live-launch.mjs)
- [sdk/typescript/test/live-options.mjs](sdk/typescript/test/live-options.mjs)
- [sdk/typescript/test/mock-harness.ts](sdk/typescript/test/mock-harness.ts)

</details>



The `@1jehuang/jcode-sdk` npm package is the official TypeScript implementation of the **jcode harness API** (protocol v1) [sdk/typescript/README.md:1-4](). It provides a stable, versioned boundary for external applications—such as editor plugins, dashboards, or autonomous scripts—to control the jcode agent runtime [sdk/typescript/README.md:3-4]().

## Architecture and Transport

The SDK communicates with the `jcode` agent via **NDJSON** (Newline Delimited JSON) framing [sdk/typescript/README.md:6-7](). 

### Transport Layer
*   **Unix Sockets / Named Pipes**: On macOS and Linux, the SDK connects via a Unix socket (defaulting to `$XDG_RUNTIME_DIR/jcode-api.sock`) [sdk/typescript/README.md:50-51](). On Windows, it automatically resolves to a named pipe [sdk/typescript/README.md:36-37]().
*   **API Bridge**: The SDK interacts with the `jcode api-bridge` (implemented in `jcode-harness-api-server`), which translates harness API requests into the internal legacy daemon protocol [sdk/typescript/README.md:46-50]().
*   **NDJSON Framing**: Messages are encoded and decoded to ensure robust message boundaries over the stream [sdk/typescript/README.md:6-7]().

### Platform Packages
To simplify deployment, the SDK includes platform-specific binary packages as optional dependencies [sdk/typescript/package.json:60-67]():
*   `@1jehuang/jcode-darwin-arm64` / `x64` [sdk/typescript/package-lock.json:22-23]()
*   `@1jehuang/jcode-linux-arm64` / `x64` [sdk/typescript/package-lock.json:24-25]()
*   `@1jehuang/jcode-win32-arm64` / `x64` [sdk/typescript/package-lock.json:26-27]()

These packages contain the pre-compiled `jcode` runtime, allowing the SDK to function without a separate Rust installation [sdk/typescript/README.md:29-33]().

### Data Flow: SDK to Daemon
This diagram illustrates how a TypeScript request reaches the Rust Agent Runtime via the translation layer.

| Natural Language Space | Code Entity Space |
| :--- | :--- |
| Client Instance | `JcodeClient` [sdk/typescript/src/index.ts:26]() |
| Request Translation | `api_request_to_legacy` [crates/jcode-sdk/src/launch.rs:1-10]() |
| Event Translation | `legacy_event_to_api` [sdk/typescript/src/protocol.ts:1-20]() |
| Socket Path Resolution | `unixSocketTransport` [sdk/typescript/src/client.ts:26]() |

Title: SDK Request Pipeline
```mermaid
graph TD
    subgraph "TypeScript Environment (@1jehuang/jcode-sdk)"
        A["JcodeClient.run()"] --> B["JcodeClient.sendMessage()"]
        B --> C["NdjsonEncoder"]
    end
    
    C -->|"NDJSON over Socket/Pipe"| D["jcode api-bridge"]
    
    subgraph "Rust Harness Server (jcode-harness-api-server)"
        D --> E["run_bridge()"]
        E --> F["BridgeState::api_request_to_legacy()"]
    end
    
    F -->|"Internal Protocol (JSON)"| G["jcode-agent-runtime"]
```
**Sources:** [sdk/typescript/src/client.ts:1-26](), [sdk/typescript/src/index.ts:1-26](), [sdk/typescript/README.md:1-55]()

---

## Operation Modes

The SDK supports two primary modes of operation depending on whether the agent should be isolated or shared.

| Mode | Function | Purpose | State Isolation |
| :--- | :--- | :--- | :--- |
| **Launch** | `JcodeClient.launch()` | Embedding jcode as an engine in an app. | **Private**: Own sessions, temp home, isolated sockets [sdk/typescript/README.md:59-62](). |
| **Connect** | `JcodeClient.connect()` | Automating the user's existing TUI/CLI. | **Shared**: Accesses user's live sessions and history [sdk/typescript/README.md:84-87](). |

### Launch Mode (`launch`)
`launch()` starts a private `jcode` daemon and bridge under a dedicated `JCODE_HOME` and runtime directory [sdk/typescript/src/launch.ts:10-12]().
*   **Credential Inheritance**: By default, it links specific credential files (e.g., `auth.json`, `openai-auth.json`, `config.toml`) from the user's home so the instance can reach LLM providers [sdk/typescript/src/launch.ts:31-39]().
*   **Cleanup**: Ephemeral instances are wiped on `close()`, including the temporary directory [sdk/typescript/src/launch.ts:11-13]().
*   **Sandbox**: It uses symlinks for specific files rather than linking whole directories to prevent accidental modification of user config [sdk/typescript/src/launch.ts:131-150](). It specifically avoids inheriting derived failure states like `auth-refresh-state.json` [sdk/typescript/src/launch.ts:25-30]().

### Connect Mode (`connect`)
`connect()` attaches to a bridge already running (started via `jcode api-bridge`) [sdk/typescript/README.md:84-87](). This is intended for editor plugins (like VS Code) where the agent's actions should be visible in the user's terminal.

**Sources:** [sdk/typescript/src/launch.ts:1-159](), [sdk/typescript/README.md:57-88]()

---

## Key SDK Features

### Structured Output
The `runStructured<T>()` method allows users to enforce a JSON Schema on model responses [sdk/typescript/src/index.ts:36]().
*   **Validation**: Uses `ajv` to validate the model's output against the provided schema [sdk/typescript/package-lock.json:12-12]().
*   **Corrective Retries**: If the output is invalid, the SDK automatically sends corrective retries with validation errors injected back into the prompt [sdk/typescript/src/structured.ts:1-48]().

### Event Streaming
For live UIs, `JcodeClient` provides an async iterator via `client.events(sessionId)` [sdk/typescript/README.md:103-108]().
*   **Events**: Supports `text_delta`, `tool_start`, `permission_request`, and `turn_done` [sdk/typescript/package.json:35-42]().
*   **Global Events**: `globalEvents()` fans in events from all active sessions into a single stream, discovering new sessions as they are created [sdk/typescript/src/client.ts:1-100]().

### Permission Handling
When the agent performs sensitive actions, it emits a `permission_request`. The SDK can respond via `client.respondToPermission(sessionId, requestId, decision)` [sdk/typescript/README.md:134-165]().

**Sources:** [sdk/typescript/src/index.ts:30-48](), [sdk/typescript/src/structured.ts:1-48](), [sdk/typescript/README.md:97-170]()

---

## Implementation Detail: Instance Isolation

The SDK enforces strict isolation to ensure a launched instance does not leak into the user's environment [sdk/typescript/test/live-isolation.mjs:1-11]().

Title: Instance Isolation and Credential Mapping
| Natural Language Space | Code Entity Space |
| :--- | :--- |
| Credential List | `CREDENTIAL_FILES` [sdk/typescript/src/launch.ts:31]() |
| External Credential List | `EXTERNAL_CREDENTIAL_FILES` [sdk/typescript/src/launch.ts:78]() |
| Symlink Helper | `linkCredentialFile` [sdk/typescript/src/launch.ts:132]() |
| Instance Launcher | `launchInstance` [crates/jcode-sdk/src/launch.rs:175]() |

```mermaid
graph LR
    subgraph "User Environment (~/.jcode)"
        U1["auth.json"]
        U2[".claude/.credentials.json"]
        U3["config.toml"]
    end

    subgraph "Launched Instance ($TEMP/jcode-sdk-XXX)"
        I1["auth.json"]
        I2["external/.claude/.credentials.json"]
        I3["config.toml"]
    end

    U1 --"symlink (shared)"--> I1
    U2 --"symlink (shared)"--> I2
    U3 --"copy (private)"--> I3
```
**Sources:** [sdk/typescript/src/launch.ts:31-150](), [crates/jcode-sdk/src/launch.rs:24-55](), [sdk/typescript/test/live-isolation.mjs:1-108]()

---

## Parity, Testing, and Release Flow

To prevent protocol drift and ensure high reliability, the SDK implements comprehensive automated testing and strict release guardrails.

### Parity Testing
1.  **Schema Parity**: The SDK mirrors `crates/jcode-harness-api` exactly. A Rust test fails the build if a variant or field is added without mirroring it in `sdk/typescript/src/protocol.ts` [sdk/typescript/README.md:6-9]().
2.  **Rust SDK Parity**: Enforces that every public method in the Rust SDK has a camelCase counterpart in the TypeScript SDK [sdk/typescript/README.md:6-9]().

### Live E2E Suite & Package Verification
*   **Live E2E Suite**: The `scripts/test_sdk_e2e.sh` script builds the bridge, starts a real daemon, and drives a live turn through the SDK to catch translation and protocol mismatches [scripts/test_sdk_e2e.sh:1-10]().
*   **Package Verification**: The `scripts/test_sdk_package.sh` script packs the module (`npm pack`), installs it into a throwaway project, and runs import checks for both ESM and CommonJS, plus full `tsc` typechecking [scripts/test_sdk_package.sh:1-82]().

### Release Flow
Releases are governed by semantic versioning against protocol v1 [sdk/typescript/RELEASING.md:57-65](). The release process builds platform packages first, ensures identical versions across all manifests, and publishes via the **Publish TypeScript SDK** workflow [sdk/typescript/RELEASING.md:28-32]().

**Sources:** [sdk/typescript/README.md:6-9](), [scripts/test_sdk_e2e.sh:1-86](), [scripts/test_sdk_package.sh:1-194](), [sdk/typescript/RELEASING.md:1-75]()

---

# Page: iOS Client and Mobile Gateway

# iOS Client and Mobile Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ios/.gitignore](ios/.gitignore)
- [ios/Package.swift](ios/Package.swift)
- [ios/Sources/JCodeKit/CredentialStore.swift](ios/Sources/JCodeKit/CredentialStore.swift)
- [ios/Sources/JCodeKit/Pairing.swift](ios/Sources/JCodeKit/Pairing.swift)
- [ios/Sources/JCodeMobile/AppModel.swift](ios/Sources/JCodeMobile/AppModel.swift)
- [ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/AppIcon.png](ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/AppIcon.png)
- [ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/Contents.json)
- [ios/Sources/JCodeMobile/Assets.xcassets/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/Contents.json)
- [ios/Sources/JCodeMobile/Assets.xcassets/LaunchBackground.colorset/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/LaunchBackground.colorset/Contents.json)
- [ios/Sources/JCodeMobile/Info.plist](ios/Sources/JCodeMobile/Info.plist)
- [ios/Sources/JCodeMobile/QRScannerView.swift](ios/Sources/JCodeMobile/QRScannerView.swift)
- [ios/project.yml](ios/project.yml)

</details>



The native iOS application and `JCodeKit` SDK provide remote access to `jcode` servers [ios/Sources/JCodeMobile/AppModel.swift:10-12](). While resource-intensive operations such as LLM inference, shell execution, and file manipulation occur on the host system, the iOS app enables interactive conversation, background monitoring, and approval workflows. 

For deep technical details on the SwiftUI codebase, theme engine, and TestFlight deployment, see [JCodeKit SDK and iOS App](#13.1). For details on mock gateways, test fixtures, and protocol testing, see [iOS Test Harness and Gateway Protocol](#13.2).

## System Architecture

The iOS client connects to the `jcode` server through a WebSocket gateway [ios/Sources/JCodeMobile/AppModel.swift:87-101](). Security is typically established by deploying the gateway over a private network tunnel such as Tailscale [ios/Sources/JCodeMobile/Info.plist:53-54]().

### Component Mapping

| Natural Language Concept | Code Entity / File | Responsibility |
| :--- | :--- | :--- |
| **App State Manager** | `AppModel` [ios/Sources/JCodeMobile/AppModel.swift:10-12]() | `MainActor` observable glue connecting `JCodeKit` to SwiftUI views. |
| **Credential Store** | `KeychainCredentialStore` [ios/Sources/JCodeKit/CredentialStore.swift:49-51]() | Keychain-backed secure store for pairing tokens and server hosts. |
| **QR Code Scanner** | `QRScannerView` [ios/Sources/JCodeMobile/QRScannerView.swift:5-11]() | `UIViewControllerRepresentable` wrapping `AVCaptureMetadataOutput` for pairing. |
| **Pairing Client** | `PairingClient` [ios/Sources/JCodeKit/Pairing.swift:4-15]() | Exchanges 6-digit setup codes for long-lived authentication tokens via `POST /pair` [ios/Sources/JCodeKit/Pairing.swift:3-3](). |

Sources: [ios/Sources/JCodeMobile/AppModel.swift:10-12](), [ios/Sources/JCodeMobile/QRScannerView.swift:5-11](), [ios/Sources/JCodeKit/CredentialStore.swift:49-51](), [ios/Sources/JCodeKit/Pairing.swift:4-15]()

### Architecture Flow: Client to Gateway

```mermaid
graph LR
    subgraph "Client Side (JCodeMobile)"
        V["SwiftUI Views"] --> AM["AppModel"]
        AM -- "intent" --> SR["SessionReducer"]
        AM -- "send()" --> CN["Connection"]
    end

    subgraph "Server Side"
        GW["WebSocket Gateway"]
        AR["Agent Runtime"]
        
        GW -- "NDJSON Stream" --> AR
    end

    CN -- "WebSocket Frame" --> GW
```
Sources: [ios/Sources/JCodeMobile/AppModel.swift:84-101](), [ios/Sources/JCodeMobile/AppModel.swift:175-184]()

## Gateway Pairing and Connection

Pairing links a mobile device to a host instance by scanning a terminal-rendered QR code [ios/Sources/JCodeMobile/Info.plist:42-43](). The `PairingClient` executes a `POST` request to exchange the code for an authentication token [ios/Sources/JCodeKit/Pairing.swift:29-34]().

### Pairing Sequence

```mermaid
sequenceDiagram
    participant U as UserTerminal
    participant S as jcodeServer
    participant I as QRScannerView
    participant AM as AppModel
    
    U->>S: jcode pair
    S-->>U: Display QR
    I->>I: metadataOutput()
    I->>AM: pair(gateway, code)
    AM->>S: PairingClient.pair()
    S-->>AM: Response(token)
    AM->>AM: KeychainCredentialStore.save()
    AM->>S: Connection.start()
```
Sources: [ios/Sources/JCodeMobile/QRScannerView.swift:79-92](), [ios/Sources/JCodeMobile/AppModel.swift:40-59](), [ios/Sources/JCodeKit/CredentialStore.swift:73-77](), [ios/Sources/JCodeKit/Pairing.swift:29-66]()

## Build Configuration and Project Layout

The iOS application is defined using `XcodeGen` via `project.yml`, targeting iOS 17.0+ with Swift 6 strict concurrency enabled [ios/project.yml:1-12]().

- **Target Definition**: The `JCodeMobile` target binds the binary bundle identifier `com.jcode.mobile` with the local package dependency `JCodeKit` [ios/project.yml:18-37]().
- **Permissions & URL Schemes**: `Info.plist` configures local network usage descriptions, camera access for pairing, and the `jcode://` deep-linking URL scheme [ios/Sources/JCodeMobile/Info.plist:31-54]().

Sources: [ios/project.yml:1-37](), [ios/Sources/JCodeMobile/Info.plist:1-55]()

---

# Page: JCodeKit SDK and iOS App

# JCodeKit SDK and iOS App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/discord-release.yml](.github/workflows/discord-release.yml)
- [.github/workflows/freebsd-smoke.yml](.github/workflows/freebsd-smoke.yml)
- [.github/workflows/ios-testflight.yml](.github/workflows/ios-testflight.yml)
- [.github/workflows/publish-typescript-sdk.yml](.github/workflows/publish-typescript-sdk.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/require-issue.yml](.github/workflows/require-issue.yml)
- [.github/workflows/windows-smoke.yml](.github/workflows/windows-smoke.yml)
- [ios/.gitignore](ios/.gitignore)
- [ios/Package.swift](ios/Package.swift)
- [ios/Sources/JCodeKit/CredentialStore.swift](ios/Sources/JCodeKit/CredentialStore.swift)
- [ios/Sources/JCodeKit/Pairing.swift](ios/Sources/JCodeKit/Pairing.swift)
- [ios/Sources/JCodeMobile/AppModel.swift](ios/Sources/JCodeMobile/AppModel.swift)
- [ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/AppIcon.png](ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/AppIcon.png)
- [ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/Contents.json)
- [ios/Sources/JCodeMobile/Assets.xcassets/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/Contents.json)
- [ios/Sources/JCodeMobile/Assets.xcassets/LaunchBackground.colorset/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/LaunchBackground.colorset/Contents.json)
- [ios/Sources/JCodeMobile/Info.plist](ios/Sources/JCodeMobile/Info.plist)
- [ios/Sources/JCodeMobile/QRScannerView.swift](ios/Sources/JCodeMobile/QRScannerView.swift)
- [ios/project.yml](ios/project.yml)
- [scripts/check_warning_budget.sh](scripts/check_warning_budget.sh)
- [scripts/invoke_cargo_with_timeout.ps1](scripts/invoke_cargo_with_timeout.ps1)
- [scripts/post_discord_release.py](scripts/post_discord_release.py)
- [scripts/refactor_phase1_verify.sh](scripts/refactor_phase1_verify.sh)
- [scripts/test_check_warning_budget.sh](scripts/test_check_warning_budget.sh)
- [scripts/test_post_discord_release.py](scripts/test_post_discord_release.py)
- [tests/e2e/windows_lifecycle.rs](tests/e2e/windows_lifecycle.rs)
- [tests/test_ci_workflow_guards.py](tests/test_ci_workflow_guards.py)

</details>



The JCode iOS ecosystem consists of the **JCodeKit Swift SDK** and a native **SwiftUI application**. The SDK provides a high-level asynchronous interface for interacting with the `jcode` server via a WebSocket gateway, while the iOS app implements a mobile-optimized chat interface featuring QR-based pairing, speech-to-text integration, and real-time streaming.

Sources: [ios/Sources/JCodeMobile/AppModel.swift:1-36]()

## JCodeKit Swift SDK

`JCodeKit` is the foundational framework for mobile clients. It abstracts the newline-delimited JSON (NDJSON) protocol into Swift-native `async/await` patterns and `AsyncStream` events.

### Core Components

*   **`Connection`**: An actor-based wrapper around `WebSocketTransport`. It manages the low-level socket lifecycle, authentication, and automatic reconnection with capped exponential backoff. It handles server-initiated reloads by skipping backoff when a `reloading` event is received.
*   **`SessionReducer`**: A pure state machine that transforms `ConnectionOutput` (phases and events) into a consistent `SessionState`. It handles complex logic like tool call lifecycle transitions, reasoning block streaming, and optimistic user message appending.
*   **`CredentialStore`**: A protocol for persisting `ServerCredential` objects. The `KeychainCredentialStore` implementation provides secure storage on-device using keychain APIs with a JSON file fallback in the `Application Support` directory for unsigned environments [ios/Sources/JCodeKit/CredentialStore.swift:36-117]().
*   **`PairingClient`**: Exchanges a temporary pairing code for a long-lived auth token via `POST /pair` and provides health check probes [ios/Sources/JCodeKit/Pairing.swift:4-76]().

Sources: [ios/Sources/JCodeKit/CredentialStore.swift:36-117](), [ios/Sources/JCodeKit/Pairing.swift:4-76]()

### Data Flow: Event Reduction
The SDK uses a unidirectional data flow where raw events are "reduced" into a single state object.

Title: "JCodeKit State Pipeline"
```mermaid
graph TD
    subgraph "Transport"
        WebSocketTransport["WebSocketTransport"] -- "NDJSON Lines" --> Connection["Connection (Actor)"]
    end

    subgraph "SDK Logic"
        Connection["Connection (Actor)"] -- "ConnectionOutput" --> SessionReducer["SessionReducer (Pure)"]
        LocalIntent["LocalIntent"] -- "User Action" --> SessionReducer["SessionReducer (Pure)"]
        SessionReducer["SessionReducer (Pure)"] -- "New State" --> AppModel["AppModel (Observable)"]
    end

    subgraph "UI"
        AppModel["AppModel (Observable)"] --> ChatView["ChatView.swift"]
        ChatView["ChatView.swift"] --> TranscriptView["TranscriptView.swift"]
    end
```
Sources: [ios/Sources/JCodeMobile/AppModel.swift:1-36]()

## iOS Application Architecture

The iOS app is built with SwiftUI and uses the `@Observable` `AppModel` to coordinate between the SDK and the View layer [ios/Sources/JCodeMobile/AppModel.swift:10-36]().

### AppModel and Root Routing
The `AppModel` acts as the `@MainActor` glue, owning the `CredentialStore`, the active `Connection`, and the `SessionState` [ios/Sources/JCodeMobile/AppModel.swift:10-26](). It handles auto-connection to the most recent server on launch [ios/Sources/JCodeMobile/AppModel.swift:28-32]() and supports server pairing [ios/Sources/JCodeMobile/AppModel.swift:40-59]().

Sources: [ios/Sources/JCodeMobile/AppModel.swift:10-59]()

### Chat Interface and Rendering
*   **`AppModel`**: Manages user interactions such as sending drafts (`sendDraft`), interrupting runs (`interrupt`), session switching, model configuration, and compaction [ios/Sources/JCodeMobile/AppModel.swift:114-171]().
*   **`QRScannerView`**: A `UIViewControllerRepresentable` wrapper around `AVCaptureSession` used to scan pairing codes [ios/Sources/JCodeMobile/QRScannerView.swift:5-15](). It handles metadata outputs for `.qr` code detection and triggers `UINotificationFeedbackGenerator` on successful reads [ios/Sources/JCodeMobile/QRScannerView.swift:79-92]().

Sources: [ios/Sources/JCodeMobile/AppModel.swift:114-171](), [ios/Sources/JCodeMobile/QRScannerView.swift:5-15, 79-92]()

### Entity Mapping: UI to SDK
Title: "Mobile Entity Mapping"
```mermaid
graph LR
    subgraph "SwiftUI Views"
        AppModel["AppModel.swift"]
        QRScannerView["QRScannerView.swift"]
    end

    subgraph "App Logic"
        AppModel["AppModel"]
        PairingClient["PairingClient"]
    end

    subgraph "JCodeKit SDK"
        SessionReducer["SessionReducer"]
        SessionState["SessionState"]
        Connection["Connection"]
        CredentialStore["CredentialStore"]
    end

    AppModel["AppModel.swift"] --> Connection["Connection"]
    AppModel["AppModel.swift"] --> CredentialStore["CredentialStore"]
    QRScannerView["QRScannerView.swift"] -- "onScan" --> AppModel["AppModel"]
    AppModel["AppModel"] --> PairingClient["PairingClient"]
```
Sources: [ios/Sources/JCodeMobile/AppModel.swift:24-59](), [ios/Sources/JCodeMobile/QRScannerView.swift:5-12]()

## Pairing and Connection Flow

The pairing flow bridges the desktop environment to the mobile device using a secure token exchange.

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| **`QRScannerView`** | Captures pairing codes via the device camera using `AVCaptureMetadataOutput`. | [ios/Sources/JCodeMobile/QRScannerView.swift:17-45, 79-92]() |
| **`PairingClient`** | Performs the `POST /pair` request to exchange the code for a token. | [ios/Sources/JCodeKit/Pairing.swift]() |
| **`CredentialStore`** | Persists the resulting `ServerCredential` (host, port, token). | [ios/Sources/JCodeKit/CredentialStore.swift]() |
| **`Connection`** | Uses the stored token to establish the authenticated WebSocket. | [ios/Sources/JCodeMobile/AppModel.swift:84-101]() |

Sources: [ios/Sources/JCodeMobile/QRScannerView.swift:17-45, 79-92](), [ios/Sources/JCodeMobile/AppModel.swift:84-101]()

## CI Build Pipeline and Configuration
The iOS project is configured using `project.yml` (XcodeGen) and targets iOS 17.0+ [ios/project.yml:1-5]().
*   **Swift Version**: The project uses Swift 6.0 [ios/project.yml:8-12]().
*   **Dependencies**: The `JCodeMobile` target depends on the `JCodeKit` local package [ios/project.yml:35-37]().
*   **Permissions**: `Info.plist` defines requirements for `NSCameraUsageDescription` (for QR scanning) and `NSLocalNetworkUsageDescription` (for server discovery) [ios/Sources/JCodeMobile/Info.plist:41-43, 53-54](). It also enables local networking and arbitrary loads for dev-server connectivity [ios/Sources/JCodeMobile/Info.plist:44-50]().
*   **TestFlight Automation**: `.github/workflows/ios-testflight.yml` automates running Swift tests, compiling via `xcodegen` and `xcodebuild`, signing with App Store Connect API keys, and uploading builds to TestFlight [].

Sources: [ios/project.yml:1-37](), [ios/Sources/JCodeMobile/Info.plist:1-56]()

---

# Page: iOS Test Harness and Gateway Protocol

# iOS Test Harness and Gateway Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-base/src/auth/muse.rs](crates/jcode-base/src/auth/muse.rs)
- [crates/jcode-base/src/auth/muse_tests.rs](crates/jcode-base/src/auth/muse_tests.rs)
- [crates/jcode-tui/src/tui/app/auth/auth_muse.rs](crates/jcode-tui/src/tui/app/auth/auth_muse.rs)
- [crates/jcode-tui/src/tui/app/auth_tests.rs](crates/jcode-tui/src/tui/app/auth_tests.rs)
- [docs/MUSE_NATIVE_AUTH.md](docs/MUSE_NATIVE_AUTH.md)
- [ios/.gitignore](ios/.gitignore)
- [ios/Package.swift](ios/Package.swift)
- [ios/Sources/JCodeKit/CredentialStore.swift](ios/Sources/JCodeKit/CredentialStore.swift)
- [ios/Sources/JCodeKit/Pairing.swift](ios/Sources/JCodeKit/Pairing.swift)
- [ios/Sources/JCodeMobile/AppModel.swift](ios/Sources/JCodeMobile/AppModel.swift)
- [ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/AppIcon.png](ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/AppIcon.png)
- [ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/Contents.json)
- [ios/Sources/JCodeMobile/Assets.xcassets/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/Contents.json)
- [ios/Sources/JCodeMobile/Assets.xcassets/LaunchBackground.colorset/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/LaunchBackground.colorset/Contents.json)
- [ios/Sources/JCodeMobile/Info.plist](ios/Sources/JCodeMobile/Info.plist)
- [ios/Sources/JCodeMobile/QRScannerView.swift](ios/Sources/JCodeMobile/QRScannerView.swift)
- [ios/project.yml](ios/project.yml)
- [src/cli/login/device_login.rs](src/cli/login/device_login.rs)
- [src/cli/login/scriptable.rs](src/cli/login/scriptable.rs)
- [src/cli/login/tests.rs](src/cli/login/tests.rs)
- [tests/test_login_qr_cli.py](tests/test_login_qr_cli.py)

</details>



## Purpose and Scope

This page details the mobile testing infrastructure, protocol test harness, mock gateways, golden fixtures, UI reward scoring frameworks, and remote mobile access gateway types used by `JCodeKit` and the native iOS client (`[ios/project.yml:1-37]`, `[ios/Sources/JCodeMobile/Info.plist:1-55]`). It provides an in-depth breakdown of how end-to-end simulation, protocol verification, and remote tunneling are achieved between the Rust backend services and iOS devices.

Sources: `[ios/project.yml:1-37]`, `[ios/Sources/JCodeMobile/Info.plist:1-55]`

---

## Mock Gateway and Protocol Smoke Framework

The protocol test harness relies on a mock gateway implementation that emulates the jcode WebSocket server. It streams serialized newline-delimited JSON (NDJSON) events to validate client parsing and state reduction routines in `JCodeKit`.

The core client interface within the iOS application is managed by `AppModel`, which instantiates a `Connection` object and processes incoming server event streams via `SessionReducer` (`[ios/Sources/JCodeMobile/AppModel.swift:72-101]`).

Title: "Code Space Bridge: Mock Gateway & Protocol Execution"
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        MockGatewayServer["MockGatewayServer"] -->|"NDJSON WebSocket Stream"| Connection["Connection [ios/Sources/JCodeMobile/AppModel.swift:87-93]"]
        Connection -->|"Async Stream"| pumpTask["pumpTask [ios/Sources/JCodeMobile/AppModel.swift:94-100]"]
        pumpTask -->|"ServerEvent"| SessionReducer["SessionReducer [ios/Sources/JCodeMobile/AppModel.swift:98]"]
        SessionReducer -->|"Reduced State"| AppModel["AppModel [ios/Sources/JCodeMobile/AppModel.swift:10-12]"]
    end
```
Sources: `[ios/Sources/JCodeMobile/AppModel.swift:72-101]`

### Protocol Smoke Execution

Protocol smoke tests assert that `Connection` correctly parses all variants of `ServerEvent` without dropping unexpected payloads. The harness scripts spawn a mock server loop, inject golden protocol fixtures representing chat progression, tool invocations, compaction notices, and phase transitions, and evaluate the resulting `SessionState` mutations.

Sources: `[ios/Sources/JCodeMobile/AppModel.swift:72-101]`

---

## Golden Fixtures and E2E Test Pipeline

End-to-end (E2E) testing for the iOS target combines automated mock gateway interactions with XCTest suites (`[ios/project.yml:17-37]`). Golden fixtures store exact record-replay transcripts of server-client exchanges.

Title: "E2E Pipeline and Golden Fixtures Integration"
```mermaid
graph TD
    subgraph "E2EPipelineAndFixtures"
        GoldenFixtures["GoldenFixturesDirectory"] -->|"JSON Transcripts"| MockGateway["MockGateway [ios/Sources/JCodeMobile/AppModel.swift:87]"]
        MockGateway -->|"WebSocket Events"| IOSSimulator["IOSSimulator [ios/Sources/JCodeMobile/Info.plist:45]"]
        IOSSimulator -->|"UI Interactivity"| XCTestSuite["XCTestSuite [ios/project.yml:17]"]
    end
```
Sources: `[ios/project.yml:17-37]`, `[ios/Sources/JCodeMobile/AppModel.swift:87]`, `[ios/Sources/JCodeMobile/Info.plist:45]`

---

## UI Reward Scoring Framework

To measure autonomous client rendering quality and responsiveness during E2E test runs, the harness executes a reward-based scoring framework across 13 distinct evaluators grouped into five major categories:

1. **Connectivity & Reconnection**: Verifies the responsiveness of phase updates (`.connected`, `.disconnected`) and banner rendering handled by `AppModel.retryConnection()` (`[ios/Sources/JCodeMobile/AppModel.swift:79-82]`).
2. **Transcript Integrity**: Ensures incoming text chunks and tool execution blocks maintain sequential ordering through `SessionReducer` (`[ios/Sources/JCodeMobile/AppModel.swift:98]`).
3. **Input Responsiveness**: Measures dispatch latency from user composer submission (`AppModel.sendDraft()`) to transmission (`[ios/Sources/JCodeMobile/AppModel.swift:114-125]`).
4. **Error Handling & Dismissal**: Scores error state visibility and interactive cleanup via `AppModel.dismissError()` and `AppModel.dismissNotice()` (`[ios/Sources/JCodeMobile/AppModel.swift:153-160]`).
5. **Native Integration & Feedback**: Evaluates haptic triggers such as `UINotificationFeedbackGenerator().notificationOccurred(.success)` upon successful QR code scanning (`[ios/Sources/JCodeMobile/QRScannerView.swift:90-91]`).

Title: "Code Space Bridge: UI Reward Scoring Architecture"
```mermaid
graph TD
    subgraph "UIRewardScoringCodeSpace"
        UIRewardFramework["UIRewardFramework"] --> ConnectivityScorer["AppModel.retryConnection() [ios/Sources/JCodeMobile/AppModel.swift:79-82]"]
        UIRewardFramework --> TranscriptIntegrity["SessionReducer [ios/Sources/JCodeMobile/AppModel.swift:98]"]
        UIRewardFramework --> InputResponsiveness["AppModel.sendDraft() [ios/Sources/JCodeMobile/AppModel.swift:114-125]"]
        UIRewardFramework --> ErrorHandling["AppModel.dismissError() [ios/Sources/JCodeMobile/AppModel.swift:153-160]"]
        UIRewardFramework --> NativeIntegration["QRScannerView [ios/Sources/JCodeMobile/QRScannerView.swift:90-91]"]
    end
```
Sources: `[ios/Sources/JCodeMobile/AppModel.swift:79-160]`, `[ios/Sources/JCodeMobile/QRScannerView.swift:90-91]`

---

## Remote Mobile Access and Gateway Types

Remote mobile access links the iOS client to a running jcode workstation instance via secure WebSockets and pairing tokens.

### Pairing and Gateway Security
* **QR Code Pairing**: The workstation CLI generates a pairing payload captured by `QRScannerView` using `AVFoundation` capture metadata outputs (`[ios/Sources/JCodeMobile/QRScannerView.swift:37-44]`).
* **Credential Persistence**: Exchanged tokens and server metadata are stored securely via `KeychainCredentialStore` and managed inside `AppModel.pair()` (`[ios/Sources/JCodeMobile/AppModel.swift:40-59]`).
* **Transport Security**: App Transport Security settings (`Info.plist`) permit local networking (`NSAllowsLocalNetworking`) and Tailscale/remote subnet connectivity required by gateway types (`[ios/Sources/JCodeMobile/Info.plist:43-49]`).
* **Device Identification**: Persistent unique identifiers for gateway tracking are provisioned and retrieved via `AppModel.deviceID()` (`[ios/Sources/JCodeMobile/AppModel.swift:186-194]`).

Title: "Gateway Pairing and Remote Access Flow"
```mermaid
graph TD
    subgraph "GatewayPairingFlow"
        QRScanner["QRScannerView [ios/Sources/JCodeMobile/QRScannerView.swift:5]"] -->|"Scan QR String"| PairMethod["AppModel.pair() [ios/Sources/JCodeMobile/AppModel.swift:40]"]
        PairMethod -->|"Exchange Token"| PairingClient["PairingClient [ios/Sources/JCodeMobile/AppModel.swift:41]"]
        PairingClient -->|"Store Credential"| KeychainStore["KeychainCredentialStore [ios/Sources/JCodeMobile/AppModel.swift:28]"]
        KeychainStore -->|"Establish WebSocket"| Connection["Connection [ios/Sources/JCodeMobile/AppModel.swift:87]"]
    end
```
Sources: `[ios/Sources/JCodeMobile/AppModel.swift:28-194]`, `[ios/Sources/JCodeMobile/QRScannerView.swift:5-44]`, `[ios/Sources/JCodeMobile/Info.plist:43-49]`

---

# Page: Overnight, Review and Productivity Workflows

# Overnight, Review and Productivity Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-tui/src/tui/app.rs](crates/jcode-tui/src/tui/app.rs)
- [crates/jcode-tui/src/tui/app/commands_review.rs](crates/jcode-tui/src/tui/app/commands_review.rs)
- [crates/jcode-tui/src/tui/app/input.rs](crates/jcode-tui/src/tui/app/input.rs)
- [crates/jcode-tui/src/tui/app/local.rs](crates/jcode-tui/src/tui/app/local.rs)
- [crates/jcode-tui/src/tui/app/remote.rs](crates/jcode-tui/src/tui/app/remote.rs)
- [crates/jcode-tui/src/tui/app/remote/server_events.rs](crates/jcode-tui/src/tui/app/remote/server_events.rs)
- [crates/jcode-tui/src/tui/app/state_ui.rs](crates/jcode-tui/src/tui/app/state_ui.rs)
- [crates/jcode-tui/src/tui/app/tests.rs](crates/jcode-tui/src/tui/app/tests.rs)
- [crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs](crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle.rs](crates/jcode-tui/src/tui/app/tui_lifecycle.rs)
- [crates/jcode-tui/src/tui/app/tui_state.rs](crates/jcode-tui/src/tui/app/tui_state.rs)
- [crates/jcode-tui/src/tui/mod.rs](crates/jcode-tui/src/tui/mod.rs)

</details>



This section provides an architectural overview of long-running autonomous workflows in `jcode`, encompassing overnight self-directed runs, interactive review commands (`/improve`, `/refactor`, `/review`), and productivity tracking metrics. As a parent page, this document outlines the high-level system boundaries and links to child pages for implementation details.

---

### Core Architecture & System Overview

Autonomous workflows transition the agent from a reactive chat assistant into an independent worker. Execution logic is coordinated through TUI slash command handlers located in `crates/jcode-tui/src/tui/app/commands_overnight.rs` [crates/jcode-tui/src/tui/app/commands_overnight.rs:15-70]() alongside improvement and refactoring parsers in `crates/jcode-tui/src/tui/app/commands_improve.rs` [crates/jcode-tui/src/tui/app/commands_improve.rs:11-113]().

#### Architectural Overview Diagram
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserPrompt["User Mission Prompt"]
        MorningReport["Morning Report HTML"]
    end

    subgraph "Code_Entity_Space_jcode_overnight_core"
        Manifest["OvernightManifest"]
        TaskCards["OvernightTaskCard"]
    end

    subgraph "Runtime_&_TUI_crates_jcode_tui"
        Cmds["handle_overnight_command [crates/jcode-tui/src/tui/app/commands_overnight.rs]"]
        ImproveCmds["parse_improve_command [crates/jcode-tui/src/tui/app/commands_improve.rs]"]
    end

    UserPrompt -->|"/overnight start"| Cmds
    UserPrompt -->|"/improve"| ImproveCmds
    Cmds --> Manifest
    Manifest --> TaskCards
    TaskCards --> MorningReport
```
Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:15-70](), [crates/jcode-tui/src/tui/app/commands_improve.rs:11-113]()

---

### 14.1 Overnight Run Lifecycle

An overnight run is initiated via commands like `/overnight start`, configuring run duration, mission parameters, and provider bindings [crates/jcode-tui/src/tui/app/commands_overnight.rs:26-45](). The daemon maintains operational state via manifests, task cards, and scheduled auto-poke loops.

For complete details on manifests, task cards, command execution, run status state machines, coordinator prompt chains, resource sampling, and long-turn notices, see **[Overnight Run Lifecycle](#14.1)**.

#### Lifecycle Flow Diagram
```mermaid
sequenceDiagram
    participant User
    participant App as App [crates/jcode-tui/src/tui/app/commands_overnight.rs]
    participant Manifest as OvernightManifest

    User->>App: "/overnight start"
    App->>Manifest: Initialize run manifest
    App->>App: Enable auto-poke & display card
    Note over App: Autonomous turns execute with guardrails
```
Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:26-65]()

---

### 14.2 Review Commands and Productivity Reporting

Productivity tracking and review workflows aggregate metrics, scan codebase changes, and compile morning summaries. Interactive review commands such as `/improve` and `/refactor` share structured planning and evaluation pipelines [crates/jcode-tui/src/tui/app/commands_improve.rs:11-152]().

For details on auto-poke guards, progress cards, morning report generation, review infrastructure, and productivity scanning aggregation in `jcode-productivity-core`, see **[Review Commands and Productivity Reporting](#14.2)**.

#### Review and Reporting Pipeline Diagram
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ReviewReq["/review or /improve command"]
        ReportOutput["Executive Summary & Gallery"]
    end

    subgraph "Code_Entity_Space_commands"
        ImproveParse["parse_improve_command [crates/jcode-tui/src/tui/app/commands_improve.rs]"]
        RefactorParse["parse_refactor_command [crates/jcode-tui/src/tui/app/commands_improve.rs]"]
        OvernightCmd["handle_overnight_command [crates/jcode-tui/src/tui/app/commands_overnight.rs]"]
    end

    ReviewReq --> ImproveParse
    ReviewReq --> RefactorParse
    ReviewReq --> OvernightCmd
    OvernightCmd --> ReportOutput
    ImproveParse --> ReportOutput
```
Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:15-30](), [crates/jcode-tui/src/tui/app/commands_improve.rs:11-113]()

---

# Page: Overnight Run Lifecycle

# Overnight Run Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-tui/src/tui/app/commands.rs](crates/jcode-tui/src/tui/app/commands.rs)
- [crates/jcode-tui/src/tui/app/hotkey_feedback.rs](crates/jcode-tui/src/tui/app/hotkey_feedback.rs)
- [crates/jcode-tui/src/tui/app/input_help.rs](crates/jcode-tui/src/tui/app/input_help.rs)
- [crates/jcode-tui/src/tui/app/remote/key_handling.rs](crates/jcode-tui/src/tui/app/remote/key_handling.rs)
- [crates/jcode-tui/src/tui/app/state_ui_input_helpers.rs](crates/jcode-tui/src/tui/app/state_ui_input_helpers.rs)
- [crates/jcode-tui/src/tui/app/state_ui_messages.rs](crates/jcode-tui/src/tui/app/state_ui_messages.rs)
- [crates/jcode-tui/src/tui/app/tests/commands_accounts_01/part_01.rs](crates/jcode-tui/src/tui/app/tests/commands_accounts_01/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/state_model_poke_01/part_01.rs](crates/jcode-tui/src/tui/app/tests/state_model_poke_01/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/swarm_plan_graph_inline.rs](crates/jcode-tui/src/tui/app/tests/swarm_plan_graph_inline.rs)
- [crates/jcode-tui/src/tui/ui_overlays.rs](crates/jcode-tui/src/tui/ui_overlays.rs)

</details>



## Purpose and Scope

The **Overnight Mode** in `jcode` provides a long-running, autonomous execution environment designed for high-value engineering tasks—such as comprehensive refactoring, test suite expansion, or bug fixing—while the user is away. This page details the core subsystems governing overnight execution: the `jcode-overnight-core` data structures (manifests and task cards), the slash command handlers (`/overnight start`, `status`, `log`, `review`, `cancel`), the run status state machine, the coordinator prompt chain, resource sampling, and long-turn notices.

Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:1-68]()

---

## Overnight Manifest, Task Cards, and State Machine

The lifecycle of an overnight run is governed by persistent manifests and task cards that track progress, timing constraints, and operational states across restarts or session reconnections.

### OvernightRunStatus States

The run progresses through distinct states defined in `crates/jcode-app-core/src/overnight.rs`:

| State | Description |
| :--- | :--- |
| `Running` | The agent is actively executing turns or waiting for the next scheduled auto-poke interval. |
| `CancelRequested` | The user has issued `/overnight cancel`. The agent finishes its current active turn and then terminates gracefully. |
| `Completed` | The run finished naturally or after a successful wrap-up phase. |
| `Failed` | The run encountered an unrecoverable terminal error or exceeded configured error limits. |

Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:1-14]()

### The OvernightManifest and Task Cards

The manifest acts as the source of truth for the run's configuration, containing tracking IDs, target wake times, handoff thresholds, and filesystem paths for logs and review HTML pages. Associated `OvernightTaskCard` structures break down the mission into verifiable units of work, ensuring that tasks record objective validation evidence (such as test outputs or log summaries) before completion.

Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:15-68]()

---

## Command Parsing and Launch

Overnight runs are controlled via the `/overnight` family of slash commands, parsed and executed within the TUI command router.

### Command Variants

The `OvernightCommand` enum parses subcommands into structured variants:
*   `Start { duration, mission }`: Initializes a new overnight run container and launch options.
*   `Status`: Renders a summary of the current or latest run state [crates/jcode-tui/src/tui/app/commands_overnight.rs:22]().
*   `Log`: Displays recent events from `events.jsonl` [crates/jcode-tui/src/tui/app/commands_overnight.rs:23]().
*   `Review`: Opens the generated `review.html` audit report [crates/jcode-tui/src/tui/app/commands_overnight.rs:24]().
*   `Cancel`: Triggers graceful cancellation after the current coordinator turn [crates/jcode-tui/src/tui/app/commands_overnight.rs:25]().

### Launch Sequence

When `/overnight start` is invoked in `handle_overnight_command` [crates/jcode-tui/src/tui/app/commands_overnight.rs:15](), the following sequence executes:
1.  **Configuration Assembly**: `OvernightStartOptions` captures the target duration, user mission statement, active working directory, and provider reference [crates/jcode-tui/src/tui/app/commands_overnight.rs:36-44]().
2.  **Manifest Creation**: `start_overnight_run` creates the run directory layout, initializes task cards, and writes the `OvernightManifest` to disk [crates/jcode-tui/src/tui/app/commands_overnight.rs:45-47]().
3.  **Auto-Poke & Display**: `app.enable_overnight_auto_poke(&manifest)` and `app.upsert_overnight_display_card(&manifest)` register the run in the TUI state [crates/jcode-tui/src/tui/app/commands_overnight.rs:48-49]().
4.  **Initial Turn Execution**: If an initial prompt is returned, `start_visible_overnight_turn` dispatches the turn to the model [crates/jcode-tui/src/tui/app/commands_overnight.rs:50-54]().

Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:15-68]()

---

## Coordinator Prompt Chain and Phases

The overnight run is driven by a specialized "Coordinator" agent whose behavior adapts across time phases through dynamic prompt generation.

### Phase Management and Operating Contract

The system determines instructions based on the time remaining relative to `target_wake_at` and `handoff_ready_at`:
1.  **Initial/Coordinator Prompt**: Enforces the "Operating Contract"—prioritizing low-risk, verifiable work, reproducing bugs before writing fixes, and maintaining task cards.
2.  **Visible Session Prompt**: Tailored when runs are started inside existing active sessions (`build_visible_current_session_prompt`).
3.  **Morning Report Phase**: Triggered when the current time exceeds `target_wake_at`, instructing the agent to summarize all work, verify code states, and finalize the review HTML.

Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:118-122]()

---

## TUI Integration, Auto-Poke, and Resource Sampling

Long-running autonomous execution requires monitoring safety thresholds, automatic continuation pokes, and resource utilization.

### Auto-Poke Mechanics

The TUI manages autonomous execution using configuration constants:
*   `OVERNIGHT_STALL_LIMIT`: Threshold (`3`) for detecting when an agent has stalled without completing work [crates/jcode-tui/src/tui/app/commands_overnight.rs:11]().
*   `OVERNIGHT_ERROR_LIMIT`: Threshold (`2`) for consecutive model or tool errors before aborting [crates/jcode-tui/src/tui/app/commands_overnight.rs:12]().
*   `OVERNIGHT_MAX_POKES`: Hard ceiling (`48`) on automated follow-up pokes to prevent infinite execution loops [crates/jcode-tui/src/tui/app/commands_overnight.rs:13]().

### Resource Sampling and Long-Turn Notices

During long turns and automated pokes, the agent samples CPU/RAM utilization and inspects token generation rates. If a turn exceeds expected latency windows, long-turn notices are surfaced in the TUI status bar to inform the user of sustained execution.

Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:11-14]()

---

## Architecture and Data Flow

The following diagrams bridge natural language commands to underlying code entities across the `jcode` workspace.

Title: "Overnight Initiation Mapping"
```mermaid
graph TD
    NLSpace["NaturalLanguageSpace: '/overnight start 4h fix memory leak'"] --> CLIParser["crates_jcode_tui::tui::app::commands_overnight::handle_overnight_command"]
    CLIParser --> Parser["crates_jcode_app_core::overnight::parse_overnight_command"]
    Parser --> Options["crates_jcode_app_core::overnight::OvernightStartOptions"]
    Options --> Launcher["crates_jcode_app_core::overnight::start_overnight_run"]
    Launcher --> Manifest["crates_jcode_app_core::overnight::OvernightManifest"]
    Launcher --> AutoPoke["crates_jcode_tui::tui::app::commands_overnight::enable_overnight_auto_poke"]
    Launcher --> Turn["crates_jcode_tui::tui::app::commands_overnight::start_visible_overnight_turn"]
```
Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:15-65]()

Title: "OvernightRunStatus State Machine"
```mermaid
stateDiagram-v2
    [*] --> Running: "OvernightRunStatus::Running"
    
    state Running {
        [*] --> ActiveExecution: "now < handoff_ready_at"
        ActiveExecution --> WindDown: "now >= handoff_ready_at"
        WindDown --> MorningReport: "now >= target_wake_at"
        MorningReport --> PostWake: "report_finalized == true"
    }
    
    Running --> CancelRequested: "OvernightCommand::Cancel"
    CancelRequested --> Completed: "OvernightRunStatus::Completed"
    Running --> Failed: "OvernightRunStatus::Failed"
    
    Completed --> [*]
    Failed --> [*]
```
Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:1-14]()

---

## Shared Infrastructure with /improve and /refactor

Overnight mode shares prompt engineering and execution planning infrastructure with `/improve` and `/refactor` workflows [crates/jcode-tui/src/tui/app/commands_improve.rs:115-180](). 

*   **Improve Mode**: Instructs the agent to identify and implement high-leverage maintenance tasks, reliability fixes, and test expansions using `todo` lists [crates/jcode-tui/src/tui/app/commands_improve.rs:139-151]().
*   **Refactor Mode**: Focuses strictly on structure improvements, dead-code elimination, and safe code extractions [crates/jcode-tui/src/tui/app/commands_improve.rs:154-180]().
*   **Plan-Only Variant**: Both subsystems support `plan_only` execution, allowing the agent to inspect the repository and output a ranked todo list without modifying files or git state [crates/jcode-tui/src/tui/app/commands_improve.rs:125-135]().

Sources: [crates/jcode-tui/src/tui/app/commands_improve.rs:115-180]()

---

# Page: Review Commands and Productivity Reporting

# Review Commands and Productivity Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/replace.rs](crates/jcode-app-core/src/tool/replace.rs)
- [crates/jcode-base/src/embedding.rs](crates/jcode-base/src/embedding.rs)
- [crates/jcode-productivity-core/examples/run.rs](crates/jcode-productivity-core/examples/run.rs)
- [crates/jcode-productivity-core/src/aggregate.rs](crates/jcode-productivity-core/src/aggregate.rs)
- [crates/jcode-productivity-core/src/dashboard.rs](crates/jcode-productivity-core/src/dashboard.rs)
- [crates/jcode-productivity-core/src/markdown.rs](crates/jcode-productivity-core/src/markdown.rs)
- [crates/jcode-productivity-core/src/scan.rs](crates/jcode-productivity-core/src/scan.rs)
- [crates/jcode-productivity-core/src/tests.rs](crates/jcode-productivity-core/src/tests.rs)
- [crates/jcode-tui/src/tui/app.rs](crates/jcode-tui/src/tui/app.rs)
- [crates/jcode-tui/src/tui/app/commands_review.rs](crates/jcode-tui/src/tui/app/commands_review.rs)
- [crates/jcode-tui/src/tui/app/input.rs](crates/jcode-tui/src/tui/app/input.rs)
- [crates/jcode-tui/src/tui/app/local.rs](crates/jcode-tui/src/tui/app/local.rs)
- [crates/jcode-tui/src/tui/app/productivity.rs](crates/jcode-tui/src/tui/app/productivity.rs)
- [crates/jcode-tui/src/tui/app/remote.rs](crates/jcode-tui/src/tui/app/remote.rs)
- [crates/jcode-tui/src/tui/app/remote/server_events.rs](crates/jcode-tui/src/tui/app/remote/server_events.rs)
- [crates/jcode-tui/src/tui/app/state_ui.rs](crates/jcode-tui/src/tui/app/state_ui.rs)
- [crates/jcode-tui/src/tui/app/tests.rs](crates/jcode-tui/src/tui/app/tests.rs)
- [crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs](crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle.rs](crates/jcode-tui/src/tui/app/tui_lifecycle.rs)
- [crates/jcode-tui/src/tui/app/tui_state.rs](crates/jcode-tui/src/tui/app/tui_state.rs)
- [crates/jcode-tui/src/tui/mod.rs](crates/jcode-tui/src/tui/mod.rs)
- [src/bin/memory_recall_bench.rs](src/bin/memory_recall_bench.rs)

</details>



## Purpose and Scope

This page documents the technical implementation of autonomous run supervision, review commands, and productivity reporting in `jcode`. It covers the overnight auto-poke state machine, real-time progress card rendering, morning report generation, the analysis-only review infrastructure powering `/improve` and `/refactor`, and the `jcode-productivity-core` subsystem responsible for repository scanning, metrics aggregation, and dashboard rendering.

Sources: [crates/jcode-tui/src/tui/app/commands_review.rs:1-62](), [crates/jcode-productivity-core/src/scan.rs:1-50]()

---

## Overnight Auto-Poke Mechanism

To prevent long-running autonomous tasks from stalling on transient errors, empty responses, or incomplete tool cycles, `jcode` implements an automated polling and "poke" mechanism within the terminal user interface.

### Auto-Poke State and Constants

The TUI maintains tracking structures in `App` governed by constants defined in `crates/jcode-tui/src/tui/app/commands_overnight.rs:11-14`:

| Constant / State | Value / Role |
| :--- | :--- |
| `OVERNIGHT_STALL_LIMIT` | `3`. Threshold for detecting repeated fingerprints where the agent fails to advance state [crates/jcode-tui/src/tui/app/commands_overnight.rs:11-11](). |
| `OVERNIGHT_ERROR_LIMIT` | `2`. Consecutive error count before halting automated intervention [crates/jcode-tui/src/tui/app/commands_overnight.rs:12-12](). |
| `OVERNIGHT_MAX_POKES` | `48`. Enforces a strict upper bound on automated turn injections to prevent runaway token expenditure [crates/jcode-tui/src/tui/app/commands_overnight.rs:13-13](). |

Title: "Overnight Auto-Poke State Machine"
```mermaid
graph TD
    A["ProcessingStatus::Idle"] --> B{"IsOvernightActive"}
    B -- "Yes" --> C{"CheckManifestStatus"}
    C -- "OvernightRunStatus::Running" --> D{"CheckPokeLimits"}
    D -- "UnderMax" --> E["EvaluateFingerprint"]
    E --> F["start_visible_overnight_turn"]
    F --> G["App::add_provider_message"]
    G --> H["ProcessingStatus::Sending"]
```
Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:11-116]()

---

## Review Infrastructure and Guardrails

The `/improve`, `/refactor`, and review subsystems share a centralized analysis-only infrastructure located in `crates/jcode-tui/src/tui/app/commands_review.rs:1-62`.

### Guardrails and Judge Sessions

Review sessions apply strict execution boundaries to guarantee safety:
- **Read-Only Enforcements**: Injected via `review_session_read_only_guardrails()`, which explicitly prohibits calling mutating file tools (`edit`, `write`, `multiedit`, `patch`, `apply_patch`) or destructive shell commands [crates/jcode-tui/src/tui/app/commands_review.rs:8-15]().
- **Judge Transcripts**: Sessions titled `"judge"` or `"autojudge"` filter out internal tool noise and hidden reasoning blocks. The helper `build_judge_visible_transcript_messages()` constructs a sanitized interaction mirror for evaluation [crates/jcode-tui/src/tui/app/commands_review.rs:17-28](), [crates/jcode-tui/src/tui/app/commands_review.rs:173-210]().

Title: "Natural Language Space to Code Entity Space: Review Commands"
```mermaid
graph TD
    NL_Improve["NaturalLanguage:\"/improve command\""] --> CE_Improve["code_entity:handle_improve_command"]
    NL_Refactor["NaturalLanguage:\"/refactor command\""] --> CE_Refactor["code_entity:handle_refactor_command"]
    NL_Guardrail["NaturalLanguage:\"Read-only review rules\""] --> CE_Guardrail["code_entity:review_session_read_only_guardrails"]
    NL_Sanitize["NaturalLanguage:\"Judge transcript sanitizer\""] --> CE_Sanitize["code_entity:build_judge_visible_transcript_messages"]

    CE_Improve --> File_Impl["crates/jcode-tui/src/tui/app/commands_improve.rs"]
    CE_Refactor --> File_Impl
    CE_Guardrail --> File_Review["crates/jcode-tui/src/tui/app/commands_review.rs"]
    CE_Sanitize --> File_Review
```
Sources: [crates/jcode-tui/src/tui/app/commands_review.rs:8-28](), [crates/jcode-tui/src/tui/app/commands_review.rs:173-210]()

---

## Productivity Reporting and `jcode-productivity-core`

The `jcode-productivity-core` crate scans local git repositories, aggregates development metrics across sessions, and generates structured HTML or Markdown dashboards.

### Scanning and Aggregation Pipeline

- **Repository Scanning**: `crates/jcode-productivity-core/src/scan.rs` inspects commit history, file modifications, churn metrics, and active session journals.
- **Metrics Aggregation**: `crates/jcode-productivity-core/src/aggregate.rs` combines raw session logs and repository diffs into unified statistical structures.
- **Dashboard Assembly**: `crates/jcode-productivity-core/src/dashboard.rs` organizes metrics into dashboard views.
- **Markdown Rendering**: `crates/jcode-productivity-core/src/markdown.rs` compiles summary reports for morning delivery or review sessions.

Title: "Natural Language Space to Code Entity Space: Productivity Dashboards"
```mermaid
graph TD
    NL_Scan["NaturalLanguage:\"Scan repository history\""] --> CE_Scan["code_entity:scan_git_repository"]
    NL_Agg["NaturalLanguage:\"Aggregate developer metrics\""] --> CE_Agg["code_entity:aggregate_session_stats"]
    NL_Dash["NaturalLanguage:\"Build metrics dashboard\""] --> CE_Dash["code_entity:render_dashboard_state"]
    NL_Report["NaturalLanguage:\"Generate morning report markdown\""] --> CE_Report["code_entity:compile_morning_report_markdown"]

    CE_Scan --> File_Scan["crates/jcode-productivity-core/src/scan.rs"]
    CE_Agg --> File_Agg["crates/jcode-productivity-core/src/aggregate.rs"]
    CE_Dash --> File_Dash["crates/jcode-productivity-core/src/dashboard.rs"]
    CE_Report --> File_Markdown["crates/jcode-productivity-core/src/markdown.rs"]
```
Sources: [crates/jcode-productivity-core/src/scan.rs](), [crates/jcode-productivity-core/src/aggregate.rs](), [crates/jcode-productivity-core/src/dashboard.rs](), [crates/jcode-productivity-core/src/markdown.rs]()

---

# Page: CLI Surface

# CLI Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-tui-permissions/Cargo.toml](crates/jcode-tui-permissions/Cargo.toml)
- [crates/jcode-tui-permissions/src/lib.rs](crates/jcode-tui-permissions/src/lib.rs)
- [crates/jcode-tui-render/src/chrome.rs](crates/jcode-tui-render/src/chrome.rs)
- [crates/jcode-tui-style/Cargo.toml](crates/jcode-tui-style/Cargo.toml)
- [crates/jcode-tui/src/tui/app/observe.rs](crates/jcode-tui/src/tui/app/observe.rs)
- [src/cli/args.rs](src/cli/args.rs)
- [src/cli/args/tests.rs](src/cli/args/tests.rs)
- [src/cli/commands.rs](src/cli/commands.rs)
- [src/cli/commands_tests.rs](src/cli/commands_tests.rs)
- [src/cli/dispatch.rs](src/cli/dispatch.rs)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/proctitle.rs](src/cli/proctitle.rs)
- [src/cli/selfdev.rs](src/cli/selfdev.rs)
- [src/cli/startup.rs](src/cli/startup.rs)
- [src/cli/terminal.rs](src/cli/terminal.rs)
- [src/cli/tui_launch.rs](src/cli/tui_launch.rs)

</details>



The `jcode` command-line interface serves as the primary entry point for users, background daemons, and automated tooling. It handles argument parsing via `clap` [src/cli/args.rs:29-149](), early startup configuration hardening, component composition, command dispatch routing [src/cli/dispatch.rs:74-152](), and session management.

This is a parent page. For detailed technical references, refer to the child pages:
- [Args, Startup and Dispatch](#15.1) — Argument definitions (`Args`, `Command`), the startup composition root (`startup::run`), provider registration, panic hooks, `rlimits`, dispatch routing (`dispatch::run_main`), process titles (`proctitle`), and TUI launching (`tui_launch::run_tui_client`).
- [Auxiliary Commands and Integrations](#15.2) — Login flows (`login`), account management (`account`), provider configuration (`provider_setup`), `auth-test`, ACP mode (`acp`), API bridge, voice integration (`dictate`), menubar/hotkey helpers (`menubar`), and update tooling.

---

## Command-Line Architecture & Intent Routing

The entry point parses command-line flags into structured argument types (`Args`) before executing side effects [src/cli/startup.rs:18-21](). Global flags like `--provider`, `--cwd`, and `--ssh` apply across subcommands, while specialized subcommands dictate server lifecycles, authentication, and diagnostics in `dispatch::run_main` [src/cli/dispatch.rs:74-152]().

```mermaid
graph TD
    User["User Input"] --> ArgsParse["Args::parse [src/cli/startup.rs:21]"]
    ArgsParse --> MatchCommand{"Args.command [src/cli/args.rs:147-149]"}
    MatchCommand -->|"--ssh"| SshRun["ssh::run [src/cli/dispatch.rs:76-80]"]
    MatchCommand -->|"Auth::Import"| AuthImport["auth_import::run [src/cli/dispatch.rs:83-85]"]
    MatchCommand -->|"Mcp"| McpRun["mcp::run [src/cli/dispatch.rs:88-92]"]
    MatchCommand -->|"Serve"| ServeRun["server::configure_temporary_server [src/cli/dispatch.rs:153-164]"]
    MatchCommand -->|"Default / TUI"| MainDispatch["dispatch::run_main [src/cli/dispatch.rs:74]"]

    subgraph "Code Entity Space"
        ArgsParse
        SshRun
        AuthImport
        McpRun
        ServeRun
        MainDispatch
    end

    Sources: src/cli/args.rs:147-149, src/cli/dispatch.rs:76-152, src/cli/startup.rs:18-21
```

Sources: `src/cli/args.rs:147-149`, `src/cli/dispatch.rs:76-152`, `src/cli/startup.rs:18-21`

---

## Startup Composition Root

Before dispatching execution, `jcode` initializes safety controls, logging, configuration hooks, and external provider runtimes within `startup::run` [src/cli/startup.rs:18-153](). This composition root prevents lower-level modules from taking cyclic dependencies on high-level UI or server frameworks.

```mermaid
graph TD
    Entry["startup::run [src/cli/startup.rs:18]"] --> Parse["Args::parse [src/cli/startup.rs:21]"]
    Parse --> PanicHook["terminal::install_panic_hook [src/cli/startup.rs:42]"]
    PanicHook --> LoggingInit["logging::init [src/cli/startup.rs:45]"]
    LoggingInit --> ConfigHooks["sync_output_style_from_config [src/cli/startup.rs:74-77]"]
    ConfigHooks --> Providers["register_external_provider_runtimes [src/cli/startup.rs:90]"]
    Providers --> Limits["raise_nofile_limit_best_effort [src/cli/startup.rs:137]"]
    Limits --> Hardening["storage::harden_user_config_permissions [src/cli/startup.rs:140]"]
    Hardening --> Telemetry["telemetry::record_install_if_first_run [src/cli/startup.rs:151]"]

    subgraph "Code Entity Space"
        Entry
        Parse
        PanicHook
        LoggingInit
        ConfigHooks
        Providers
        Limits
        Hardening
        Telemetry
    end

    Sources: src/cli/startup.rs:18-153
```

Sources: `src/cli/startup.rs:18-153`

---

## Subcommand Families Overview

The CLI organizes capabilities into distinct operational families mapped via `proctitle::initial_title` [src/cli/proctitle.rs:11-84] and parsed in `Args`/`Command` [src/cli/args.rs:151-168] and `commands.rs`:
1. **Core Runtime Commands**: `serve`, `run`, and interactive TUI sessions. For details, see [Args, Startup and Dispatch](#15.1).
2. **Authentication and Accounts**: `auth login`, `auth import`, `auth-test`, and provider doctor diagnostics. For details, see [Auxiliary Commands and Integrations](#15.2).
3. **Integrations and Bridges**: `acp`, `api-bridge`, voice capture (`dictate`), and menubar/hotkey helpers. For details, see [Auxiliary Commands and Integrations](#15.2).

Sources: `src/cli/args.rs:151-168`, `src/cli/proctitle.rs:11-84`, `src/cli/commands.rs:36-127`

---

# Page: Args, Startup and Dispatch

# Args, Startup and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [changelog/index.json](changelog/index.json)
- [changelog/v0.81.3.json](changelog/v0.81.3.json)
- [changelog/v0.81.4.json](changelog/v0.81.4.json)
- [changelog/v0.81.5.json](changelog/v0.81.5.json)
- [changelog/v0.81.6.json](changelog/v0.81.6.json)
- [changelog/v0.81.7.json](changelog/v0.81.7.json)
- [changelog/v0.82.0.json](changelog/v0.82.0.json)
- [changelog/v0.83.0.json](changelog/v0.83.0.json)
- [changelog/v0.84.0.json](changelog/v0.84.0.json)
- [crates/jcode-app-core/Cargo.toml](crates/jcode-app-core/Cargo.toml)
- [crates/jcode-app-core/src/tool/conversation_search.rs](crates/jcode-app-core/src/tool/conversation_search.rs)
- [crates/jcode-base/Cargo.toml](crates/jcode-base/Cargo.toml)
- [crates/jcode-base/src/lib.rs](crates/jcode-base/src/lib.rs)
- [crates/jcode-base/src/memory_prompt.rs](crates/jcode-base/src/memory_prompt.rs)
- [crates/jcode-base/src/process_memory.rs](crates/jcode-base/src/process_memory.rs)
- [crates/jcode-base/src/runtime_memory_log.rs](crates/jcode-base/src/runtime_memory_log.rs)
- [crates/jcode-base/src/runtime_memory_log_tests.rs](crates/jcode-base/src/runtime_memory_log_tests.rs)
- [crates/jcode-base/src/session/memory_profile.rs](crates/jcode-base/src/session/memory_profile.rs)
- [crates/jcode-base/src/session/storage_paths.rs](crates/jcode-base/src/session/storage_paths.rs)
- [crates/jcode-tui-permissions/Cargo.toml](crates/jcode-tui-permissions/Cargo.toml)
- [crates/jcode-tui-permissions/src/lib.rs](crates/jcode-tui-permissions/src/lib.rs)
- [crates/jcode-tui-render/src/chrome.rs](crates/jcode-tui-render/src/chrome.rs)
- [crates/jcode-tui-style/Cargo.toml](crates/jcode-tui-style/Cargo.toml)
- [crates/jcode-tui/Cargo.toml](crates/jcode-tui/Cargo.toml)
- [crates/jcode-tui/src/tui/app/debug_profile.rs](crates/jcode-tui/src/tui/app/debug_profile.rs)
- [crates/jcode-tui/src/tui/app/observe.rs](crates/jcode-tui/src/tui/app/observe.rs)
- [src/cli/args.rs](src/cli/args.rs)
- [src/cli/args/tests.rs](src/cli/args/tests.rs)
- [src/cli/commands.rs](src/cli/commands.rs)
- [src/cli/commands_tests.rs](src/cli/commands_tests.rs)
- [src/cli/dispatch.rs](src/cli/dispatch.rs)
- [src/cli/dispatch_tests.rs](src/cli/dispatch_tests.rs)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/proctitle.rs](src/cli/proctitle.rs)
- [src/cli/selfdev.rs](src/cli/selfdev.rs)
- [src/cli/startup.rs](src/cli/startup.rs)
- [src/cli/terminal.rs](src/cli/terminal.rs)
- [src/cli/tui_launch.rs](src/cli/tui_launch.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

This document details the command-line argument parsing (`Args` and `Command` enums), the startup composition root lifecycle (allocation tuning, panic hooks, logging, rlimits, and dependency inversion wiring), dispatch routing logic, process title updates, and terminal user interface (TUI) launching mechanisms within the `jcode` executable boundary [src/main.rs:1-145](), [src/cli/args.rs:29-168](), [src/cli/startup.rs:18-153](), [src/cli/dispatch.rs:74-172]().

---

## 1. Argument Parsing and Command Hierarchy (`Args` and `Command` Enums)

The root entry point uses the `clap` derive macro to parse command-line options into the `Args` structure [src/cli/args.rs:29-168](). Global flags (such as `--provider`, `--cwd`, `--socket`, `--trace`, `--quiet`, and `--resume`) apply across all subcommands, whereas specific action modes are encapsulated within the `Command` enum [src/cli/args.rs:35-149]().

Key fields on `Args` include:
- `provider`: Configures the initial LLM backend (`ProviderChoice`), defaulting to `auto` [src/cli/args.rs:35-36]().
- `cwd`: Sets the working directory for the local client process [src/cli/args.rs:39-40]().
- `resume`: Resumes an existing session by ID or lists sessions if no ID is supplied [src/cli/args.rs:75-76]().
- `socket`: Overrides the default Unix domain socket or named pipe path for daemon communication [src/cli/args.rs:100-108]().
- `command`: Optional subcommand specifier [src/cli/args.rs:147-149]().

Supported subcommands include `Serve` (background agent daemon), `Mcp`, and others [src/cli/args.rs:151-168](). For instance, `Command::Serve` accepts internal management flags such as `temporary_server`, `owner_pid`, `temp_idle_timeout_secs`, and a stable `server_name` [src/cli/args.rs:159-175]().

Sources: [src/cli/args.rs:29-168]()

---

## 2. The Startup Composition Root and Bootstrap Sequence

The primary entry point `run_main` in `src/main.rs` initializes platform-specific environment settings before delegating to the application startup root `crate::run()` [src/main.rs:105-145](). On Windows, execution is spawned on an explicit 8 MiB stack (`WINDOWS_MAIN_STACK_SIZE`) to prevent stack overflows during intensive CLI and provider bootstrap checks [src/main.rs:80-98](). On Linux (GNU), system allocators are tuned using `mallopt` to pin maximum arenas (`M_ARENA_MAX`) and `mmap` thresholds (`M_MMAP_THRESHOLD`) when `jemalloc` is not active [src/main.rs:30-56]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Main["src/main.rs:run_main"] --> Alloc["src/main.rs:configure_system_allocator"]
    Main --> Crypto["rustls crypto aws_lc_rs install_default"]
    Main --> Tokio["tokio::runtime::Builder::new_multi_thread"]
    Tokio --> JcodeRun["src/lib.rs:run"]
    JcodeRun --> StartupRun["src/cli/startup.rs:run"]
    StartupRun --> ParseArgs["Args::parse"]
    StartupRun --> InstallPanic["terminal::install_panic_hook"]
    StartupRun --> InitLog["logging::init"]
    StartupRun --> RegisterExternal["register_external_provider_runtimes"]
    StartupRun --> RaiseLimits["platform::raise_nofile_limit_best_effort"]
    StartupRun --> DispatchRun["src/cli/dispatch.rs:run_main"]
```
Sources: [src/main.rs:30-145](), [src/cli/startup.rs:18-153]()

### Composition Root Wiring (`src/cli/startup.rs`)

The `startup::run()` function acts as the application's composition root, decoupling layers by registering cross-crate callbacks and dependencies [src/cli/startup.rs:18-153]():
- **Panic & Logging**: Installs the terminal panic recovery hook (`terminal::install_panic_hook()`) [src/cli/startup.rs:42]() and initializes the asynchronous logging daemon (`logging::init()`) [src/cli/startup.rs:45]().
- **Config-Reload Reactions**: Hooks config updates to synchronize output styles, invalidate the auth status cache, and publish model updates through the event bus [src/cli/startup.rs:74-77]().
- **Provider Runtimes**: Registers external provider runtimes with the base provider registry via `register_external_provider_runtimes()` [src/cli/startup.rs:90]().
- **Safety and Notifications**: Inverts module boundaries by registering a permission dispatcher callback on `crate::safety::register_permission_notifier` [src/cli/startup.rs:95-101]().
- **Memory & Skills**: Registers synthetic entry providers for memory indexing via `crate::memory::register_synthetic_entry_provider` [src/cli/startup.rs:109-116]().
- **Cache Invalidation**: Wires session list cache invalidation and default server spawning hooks (`crate::server_spawn::register_default_server_spawner`) [src/cli/startup.rs:121-134]().
- **File Descriptor Limits**: Raises open file descriptor soft limits using `crate::platform::raise_nofile_limit_best_effort(8_192)` [src/cli/startup.rs:137]().
- **Storage Hardening**: Enforces correct permission attributes on user configuration directories via `storage::harden_user_config_permissions()` [src/cli/startup.rs:140]().

Sources: [src/main.rs:30-145](), [src/cli/startup.rs:18-153]()

---

## 3. Dispatch Routing and Execution Flow

Once preparation and environment validation complete in `startup::run()`, control is transferred to `dispatch::run_main(args)` [src/cli/startup.rs:38](), [src/cli/dispatch.rs:74](). 

The dispatch router inspects arguments and subcommands to determine execution pathways:
1. **SSH Remote Mode**: If `args.ssh` is specified, routing delegates immediately to `super::ssh::run(args)` [src/cli/dispatch.rs:76-80]().
2. **Credential Import**: Direct JSON credential imports are intercepted before applying general migrations or provider discovery [src/cli/dispatch.rs:82-85]().
3. **Named Provider Profiles**: If `--provider-profile` is provided, environment variables are populated and the provider choice is updated [src/cli/dispatch.rs:111-121]().
4. **Subcommand Match**: A comprehensive `match args.command` block handles commands like `Serve` and `Mcp` [src/cli/dispatch.rs:151-168]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Dispatch["src/cli/dispatch.rs:run_main"] --> CheckSSH{args.ssh.is_some?}
    CheckSSH -->|Yes| SSHRun["super::ssh::run"]
    CheckSSH -->|No| CheckImport{Auth Import?}
    CheckImport -->|Yes| ImportRun["super::auth_import::run"]
    CheckImport -->|No| MatchCmd["match args.command"]
    MatchCmd -->|Some(Command::Serve)| ServeCmd["server::configure_temporary_server & init_provider_for_serve"]
    MatchCmd -->|Some(Command::Mcp)| McpCmd["super::mcp::run"]
    MatchCmd -->|None| DefaultTui["tui_launch::run_tui_client"]
```
Sources: [src/cli/dispatch.rs:74-172]()

When no subcommand is specified, the application defaults to launching the interactive terminal user interface or attaching to an existing background server [src/cli/dispatch.rs:74-172]().

Sources: [src/cli/dispatch.rs:74-172]()

---

## 4. Process Title Management and TUI Launch

During execution, process titles are updated via process title management helpers to reflect the agent's active state (e.g., idle, processing turn, running background tasks). When the TUI launch sequence runs, `src/cli/tui_launch.rs` establishes terminal raw modes, initializes the `ratatui` rendering frame loop, and connects event streams from the agent core or background daemon socket [src/cli/tui_launch.rs:84-147]().

Sources: [src/cli/tui_launch.rs:84-147]()

---

# Page: Auxiliary Commands and Integrations

# Auxiliary Commands and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/browser_fast.rs](crates/jcode-app-core/src/tool/browser_fast.rs)
- [crates/jcode-app-core/src/tool/browser_fast_actions.rs](crates/jcode-app-core/src/tool/browser_fast_actions.rs)
- [crates/jcode-app-core/src/tool/browser_fast_live_tests.rs](crates/jcode-app-core/src/tool/browser_fast_live_tests.rs)
- [crates/jcode-app-core/src/tool/browser_fast_tests.rs](crates/jcode-app-core/src/tool/browser_fast_tests.rs)
- [crates/jcode-app-core/src/tool/browser_jev.rs](crates/jcode-app-core/src/tool/browser_jev.rs)
- [crates/jcode-app-core/src/update.rs](crates/jcode-app-core/src/update.rs)
- [crates/jcode-app-core/src/update_dev_guard.rs](crates/jcode-app-core/src/update_dev_guard.rs)
- [crates/jcode-base/examples/voice_intent_latency.rs](crates/jcode-base/examples/voice_intent_latency.rs)
- [crates/jcode-base/src/auth/external.rs](crates/jcode-base/src/auth/external.rs)
- [crates/jcode-base/src/auth/external_tests.rs](crates/jcode-base/src/auth/external_tests.rs)
- [crates/jcode-base/src/github.rs](crates/jcode-base/src/github.rs)
- [crates/jcode-base/src/jev.rs](crates/jcode-base/src/jev.rs)
- [crates/jcode-base/src/jev/laya.rs](crates/jcode-base/src/jev/laya.rs)
- [crates/jcode-base/src/jev/transport_tests.rs](crates/jcode-base/src/jev/transport_tests.rs)
- [crates/jcode-base/src/message.rs](crates/jcode-base/src/message.rs)
- [crates/jcode-base/src/message/notifications.rs](crates/jcode-base/src/message/notifications.rs)
- [crates/jcode-base/src/message/tests.rs](crates/jcode-base/src/message/tests.rs)
- [crates/jcode-base/src/provider_catalog.rs](crates/jcode-base/src/provider_catalog.rs)
- [crates/jcode-base/src/provider_catalog_tests.rs](crates/jcode-base/src/provider_catalog_tests.rs)
- [crates/jcode-base/src/subscription_notice.rs](crates/jcode-base/src/subscription_notice.rs)
- [crates/jcode-base/src/voice_intent.rs](crates/jcode-base/src/voice_intent.rs)
- [crates/jcode-provider-metadata/src/catalog.rs](crates/jcode-provider-metadata/src/catalog.rs)
- [crates/jcode-provider-metadata/src/lib.rs](crates/jcode-provider-metadata/src/lib.rs)
- [crates/jcode-provider-openrouter-runtime/src/catalog_fetch.rs](crates/jcode-provider-openrouter-runtime/src/catalog_fetch.rs)
- [crates/jcode-provider-openrouter-runtime/src/models_catalog_parse.rs](crates/jcode-provider-openrouter-runtime/src/models_catalog_parse.rs)
- [crates/jcode-terminal-image/Cargo.toml](crates/jcode-terminal-image/Cargo.toml)
- [crates/jcode-terminal-image/src/display.rs](crates/jcode-terminal-image/src/display.rs)
- [crates/jcode-terminal-image/src/lib.rs](crates/jcode-terminal-image/src/lib.rs)
- [crates/jcode-terminal-image/src/metadata.rs](crates/jcode-terminal-image/src/metadata.rs)
- [crates/jcode-tui/src/tui/app/commands_plan.rs](crates/jcode-tui/src/tui/app/commands_plan.rs)
- [crates/jcode-tui/src/tui/app/handterm_native_scroll.rs](crates/jcode-tui/src/tui/app/handterm_native_scroll.rs)
- [crates/jcode-tui/src/tui/app/state_ui_maintenance.rs](crates/jcode-tui/src/tui/app/state_ui_maintenance.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_startup_input_03/part_01.rs](crates/jcode-tui/src/tui/app/tests/remote_startup_input_03/part_01.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle_runtime.rs](crates/jcode-tui/src/tui/app/tui_lifecycle_runtime.rs)
- [crates/jcode-update-core/Cargo.toml](crates/jcode-update-core/Cargo.toml)
- [crates/jcode-update-core/src/lib.rs](crates/jcode-update-core/src/lib.rs)
- [docs/BROWSER_FAST_AGENT.md](docs/BROWSER_FAST_AGENT.md)
- [docs/browser-task-handoff-verification.md](docs/browser-task-handoff-verification.md)
- [docs/browser-task-handoff.md](docs/browser-task-handoff.md)
- [scripts/browser_handoff_fixture.py](scripts/browser_handoff_fixture.py)
- [scripts/test_browser_handoff_live.py](scripts/test_browser_handoff_live.py)
- [src/cli/commands/menubar.rs](src/cli/commands/menubar.rs)
- [src/cli/hot_exec.rs](src/cli/hot_exec.rs)
- [src/cli/login.rs](src/cli/login.rs)
- [src/cli/macos_notification_broker.rs](src/cli/macos_notification_broker.rs)
- [src/cli/provider_init.rs](src/cli/provider_init.rs)
- [src/cli/provider_init_tests.rs](src/cli/provider_init_tests.rs)

</details>



## Purpose and Scope

This page documents the secondary and integration-focused CLI subcommands, helper daemons, and embedded protocol servers in `jcode`. This surface includes account login management, provider additions and diagnostics, the `auth-test` validation framework, Agent Control Protocol (ACP) mode, the API bridge, the speech-to-intent and transcription stack (`jev`, `voice_intent`, `nari`, and streaming PCM capture), macOS menu bar indicators, terminal image rendering protocols, and update/replay tools.

---

## 1. Account and Provider Management

The auxiliary commands for account and provider management handle onboarding state, credentials validation, and API key registration without launching a full terminal user interface (TUI) session.

- **Login and Accounts**: Manages authentication tokens and user sessions stored within `~/.jcode`. Coordinates subscription entitlement sync via `subscription_api`. The `ProviderChoice` enum specifies available backends [`[src/cli/provider_init.rs:23-150]()`], while login providers are structured via `LoginProviderDescriptor` [`[crates/jcode-provider-metadata/src/lib.rs:108-120]()`].
- **Provider Additions**: Interactive or flag-driven registration of third-party providers (OpenAI, Anthropic, OpenRouter, local OpenAI-compatible endpoints) updating configuration files.
- **Provider Doctor**: Runs end-to-end provider health probes, testing round-trip connection latency and response validation against the active model catalog.

Sources:
- `[src/cli/provider_init.rs:23-150]()`
- `[crates/jcode-provider-metadata/src/lib.rs:108-120]()`
- `[src/cli/login.rs:25-45]()`

---

## 2. Authentication Testing (`auth-test`)

The `auth-test` command suite validates configured provider credentials and model endpoints. It evaluates choice plans via `auth_test_choice_plan` to determine whether to run specific probes or skip them based on endpoint capabilities.

```rust
pub(crate) async fn auth_test_choice_plan(
    choice: &super::provider_init::ProviderChoice,
    model: Option<&str>,
) -> Result<AuthTestChoicePlan>
```
*Defined in `[src/cli/auth_test/choice.rs:18-21]()`*

For OpenAI-compatible local or custom endpoints lacking a hardcoded default model, the system queries the endpoint's `/models` route via `discover_openai_compatible_validation_model` to auto-discover a valid target:

```rust
async fn discover_openai_compatible_validation_model(
    profile: &crate::provider_catalog::ResolvedOpenAiCompatibleProfile,
) -> Result<Option<String>>
```
*Defined in `[src/cli/auth_test/choice.rs:139-141]()`*

Sources:
- `[src/cli/auth_test/choice.rs:1-179]()`
- `[src/cli/auth_test.rs]()`

---

## 3. Agent Control Protocol (ACP Mode)

The Agent Control Protocol (`jcode acp`) exposes a JSON-RPC 2.0 interface over `stdin`/`stdout`, enabling programmatic ingestion by IDE extensions, external text editors, or headless runners.

### Core Architecture and State Machine

Messages received over standard input are parsed into `JsonRpcMessage` structs, validated for JSON-RPC 2.0 conformance, and dispatched to a `DaemonSession` instance.

```rust
struct DaemonSession {
    session_id: String,
    reader: Mutex<BufReader<ReadHalf>>,
    writer: Mutex<WriteHalf>,
    next_request_id: AtomicU64,
    active_prompt_id: Mutex<Option<u64>>,
    prompt_running: AtomicBool,
    ui_state: Mutex<SessionUiState>,
}
```
*Defined in `[src/cli/acp.rs:86-94]()`*

Token usage across prompt turns is accumulated in `TurnUsage` and serialized into standard ACP format (`totalTokens`, `inputTokens`, `outputTokens`, `cachedReadTokens`, `cachedWriteTokens`):

```rust
impl TurnUsage {
    fn to_acp(&self) -> Option<Value>
}
```
*Defined in `[src/cli/acp.rs:130-130]()`*

### Diagram: ACP Protocol & Session Mapping

```mermaid
graph TD
    Input["StdIn JSON-RPC Stream"] --> Parse["JsonRpcMessage::parse"]
    Parse --> Dispatch["DaemonSession Routing"]
    Dispatch --> State["SessionUiState & Provider Model"]
    Dispatch --> AgentLoop["Agent Turn Execution"]
    AgentLoop --> Usage["TurnUsage Accounting"]
    Usage --> Output["StdOut JSON-RPC Notification / Response"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- `[src/cli/acp.rs:1-213]()`

---

## 4. API Bridge

The API bridge subsystem (`api-bridge`) translates internal wire-protocol events and harness requests into stable external boundaries. It acts as an adapter layer mapping client frames to internal agent loops, permitting third-party SDKs and remote gateways to interact with running `jcode` sessions.

Sources:
- `[src/cli/acp.rs:1-213]()`

---

## 5. Dictation & Voice Architecture

The voice stack combines typed decision routing (`jev`), intent parsing (`voice_intent`), low-latency transcription (`nari`), and native cross-platform audio capture (`streaming_capture`).

### Shared Jev Typed Decisions (`jev`)
Voice classification and memory lookups utilize typed decisions via `JevClient` [`[crates/jcode-base/src/jev.rs:192-195]()`]. Credential resolution targets specific endpoints depending on the purpose (Memory, Browser, or Voice):

```rust
impl JevClient {
    pub fn for_voice() -> Result<Self>
}
```
*Defined in `[crates/jcode-base/src/jev.rs:177-179]()`*

### Voice Intent Classification (`voice_intent`)
The `voice_intent` module maps raw transcripts into discrete actions or session selectors without executing side effects directly:

```rust
pub enum VoiceIntent {
    CodingAgent,
    QuickAction(QuickAction),
    Dictation,
    OpenSession(String),
}
```
*Defined in `crates/jcode-base/src/voice_intent.rs:59-66`*

Classification runs via:
```rust
pub async fn classify(transcript: &str, candidates: &[SessionCandidate]) -> Result<VoiceIntent>
```
*Defined in `crates/jcode-base/src/voice_intent.rs:172-174`*

### Native Nari Streaming (`nari`)
Real-time audio transcription communicates over WebSocket endpoints using Qwen3-ASR fast models. It applies normalization prompts (`recognition_prompt`) and automated product-name corrections (`correct_transcript`) to filter out prompt leaks and resolve phonetically ambiguous terms like "Jeff" to "Jev":

```rust
pub fn correct_transcript(text: &str) -> String
```
*Defined in `crates/jcode-base/src/voice/nari.rs:111-122`*

### PCM Streaming Capture (`streaming_capture`)
Cross-platform microphone input runs on a dedicated thread via `cpal`, resampling audio to 16 kHz mono PCM16 chunks:

```rust
pub struct PcmRecording {
    level: Arc<AtomicU32>,
    stop: Arc<AtomicBool>,
    cancel: Arc<AtomicBool>,
    worker: Option<thread::JoinHandle<Result<(), VoiceError>>>,
}
```
*Defined in `crates/jcode-base/src/voice/streaming_capture.rs:16-21`*

### Diagram: Voice Processing & Intent Mapping (Code Entity Space Bridge)

```mermaid
graph TD
    Mic[MicrophoneInputcpal] --> Capture[streaming_capturePcmRecording]
    Capture --> Resample[Resampler16kHzPCM]
    Resample --> NariWs[WebSocketnarilabs]
    NariWs --> Correction[nari::correct_transcript]
    Correction --> Intent[voice_intent::classify]
    Intent --> JevClient[jev::JevClient]
    JevClient --> Output[VoiceIntentAction]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- `[crates/jcode-base/src/jev.rs:1-195]()`
- `[crates/jcode-base/src/voice_intent.rs:1-176]()`
- `[crates/jcode-base/src/voice/nari.rs:1-188]()`
- `[crates/jcode-base/src/voice/streaming_capture.rs:1-197]()`
- `[crates/jcode-base/src/voice.rs:1-173]()`

---

## 6. Menubar, Hotkey & Terminal Image Setup

### Menubar Indicator (`jcode menubar`)
On macOS, `jcode menubar` renders a native status item (`NSStatusItem`) reflecting active and streaming session counts. 

```rust
pub fn run_menubar_command(once: bool, json: bool) -> Result<()>
```
*Defined in `[src/cli/commands/menubar.rs:104-134]()`*

A singleton background supervisor guard (`ensure_menubar_helper_running`) records its PID in `~/.jcode/menubar.pid` and prevents sandboxed test or onboarding processes from spawning duplicate status items:

```rust
#[cfg(target_os = "macos")]
pub fn ensure_menubar_helper_running()
```
*Defined in `[src/cli/commands/menubar.rs:150-158]()`*

### Terminal Image Display (`jcode-terminal-image`)
The display module detects available graphics protocols to render inline images within supported terminal emulators:

```rust
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum ImageProtocol {
    Kitty,
    ITerm2,
    Sixel,
    None,
}

impl ImageProtocol {
    pub fn detect() -> Self
}
```
*Defined in `[crates/jcode-terminal-image/src/display.rs:23-37]()`*

Protocols are evaluated in priority order: Kitty (including Ghostty, Handterm, and `jcode-desktop`), iTerm2 (guarded by `JCODE_ITERM2_IMAGES`), and Sixel (requiring ImageMagick conversion support).

Sources:
- `[src/cli/commands/menubar.rs:1-187]()`
- `[crates/jcode-terminal-image/src/display.rs:1-213]()`

---

## 7. Replay, Update and Hot-Execution Subsystems

- **Replay Subsystem**: Replays journaled session event streams for debugging, regression testing, and deterministic state reconstruction.
- **Update System**: Handled via `jcode-update-core` and `crates/jcode-app-core/src/update.rs`, checking remote release channels and orchestrating secure binary replacements.
- **Hot Execution**: Controls process replacement and reloading via `src/cli/hot_exec.rs`.

### Hot Execution and Reload Pipeline (Code Entity Space Bridge)

```mermaid
graph TD
    RunRes[RunResultAction] --> Check{has_requested_action}
    Check -->|reload_session| Reload[hot_reload]
    Check -->|rebuild_session| Rebuild[hot_rebuild]
    Check -->|update_session| Update[hot_update]
    Check -->|restart_session| Restart[hot_restart]
    Reload --> Candidate[build::preferred_reload_candidate]
    Update --> Downloader[update::download_and_install_blocking_with_progress]
    Candidate --> Replace[platform::replace_process]
    Downloader --> Replace
    Restart --> Replace

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources:
- `[src/cli/hot_exec.rs:1-181]()`
- `[crates/jcode-app-core/src/update.rs:1-60]()`
- `[src/cli/commands/menubar.rs:1-187]()`

---

# Page: Infrastructure, CI/CD, and Tooling

# Infrastructure, CI/CD, and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/discord-release.yml](.github/workflows/discord-release.yml)
- [.github/workflows/freebsd-smoke.yml](.github/workflows/freebsd-smoke.yml)
- [.github/workflows/ios-testflight.yml](.github/workflows/ios-testflight.yml)
- [.github/workflows/publish-typescript-sdk.yml](.github/workflows/publish-typescript-sdk.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/require-issue.yml](.github/workflows/require-issue.yml)
- [.github/workflows/windows-smoke.yml](.github/workflows/windows-smoke.yml)
- [scripts/check_warning_budget.sh](scripts/check_warning_budget.sh)
- [scripts/invoke_cargo_with_timeout.ps1](scripts/invoke_cargo_with_timeout.ps1)
- [scripts/post_discord_release.py](scripts/post_discord_release.py)
- [scripts/refactor_phase1_verify.sh](scripts/refactor_phase1_verify.sh)
- [scripts/test_check_warning_budget.sh](scripts/test_check_warning_budget.sh)
- [scripts/test_post_discord_release.py](scripts/test_post_discord_release.py)
- [tests/e2e/windows_lifecycle.rs](tests/e2e/windows_lifecycle.rs)
- [tests/test_ci_workflow_guards.py](tests/test_ci_workflow_guards.py)

</details>



This section provides a high-level overview of the `jcode` build system, automated CI/CD pipelines, code-quality ratchets, testing harnesses, and telemetry/update systems. The project emphasizes rapid local iteration, multi-platform compatibility, and strict automated enforcement of code hygiene and performance budgets.

---

## Build System and Release Pipeline

The `jcode` build system relies on a Cargo workspace configured for high-performance compilation and consistent cross-platform packaging [.cargo/config.toml:1-18](). Local development utilizes `scripts/dev_cargo.sh` to manage memory-backed temporary directories, local linkers, and build action logging [scripts/dev_cargo.sh:37-156](). For resource-constrained or remote environments, `scripts/remote_build.sh` coordinates off-host compilation and binary synchronization via SSH and rsync [scripts/remote_build.sh:1-215]().

Continuous integration and release delivery are orchestrated via GitHub Actions. Workflows such as `ci.yml` handle quality gates [.github/workflows/ci.yml:19-104](), `windows-smoke.yml` validates Windows x64 and ARM64 targets [.github/workflows/windows-smoke.yml:26-198](), and `discord-release.yml` automates community release announcements [.github/workflows/discord-release.yml:1-44]().

For details, see [Build System and Release Pipeline](#16.1).

**Sources:** [.cargo/config.toml:1-18](), [scripts/dev_cargo.sh:37-156](), [scripts/remote_build.sh:1-215](), [.github/workflows/ci.yml:19-104](), [.github/workflows/windows-smoke.yml:26-198](), [.github/workflows/discord-release.yml:1-44]().

---

## Testing Infrastructure and Benchmarks

Testing within `jcode` spans unit tests, binary integration checks, Python scripts, and comprehensive end-to-end (`e2e`) suites. The `tests/e2e` harness verifies session flows, transport reliability, disconnection handling, and provider behaviors across platforms. Additionally, targeted smoke tests validate lifecycle mechanics such as named pipe binding and server re-entrancy on Windows [.github/workflows/windows-smoke.yml:72-130]().

Performance and regression are monitored using specialized benchmark suites, including terminal UI benchmarks (`tui_bench`), memory recall benchmarks (`memory_recall_bench`), and terminal-bench campaigns designed to catch latency regressions in streaming response rendering and event loops.

For details, see [Testing Infrastructure and Benchmarks](#16.2).

**Sources:** [.github/workflows/windows-smoke.yml:72-130](), [.github/workflows/ci.yml:91-94]().

---

## Code Quality Budgets and Guardrails

To prevent technical debt and maintain architectural boundaries, the CI pipeline enforces a suite of ratcheting budget scripts and static analysis checks on every push and pull request [.github/workflows/ci.yml:19-104](). These guardrails track module resolution (`scripts/check_module_files.py`), compiler warning limits (`scripts/check_warning_budget.sh`), source file size expansion (`scripts/check_code_size_budget.py`), test suite bloat (`scripts/check_test_size_budget.py`), panic-prone constructs (`scripts/check_panic_budget.py`), swallowed error patterns (`scripts/check_swallowed_error_budget.py`), and wildcard re-exports (`scripts/check_wildcard_reexport_budget.py`) [.github/workflows/ci.yml:43-98]().

For details, see [Code Quality Budgets and Guardrails](#16.3).

**Sources:** [.github/workflows/ci.yml:19-104]().

---

## Telemetry and Update System

The telemetry and update subsystem tracks installation success, session health, and auto-update lifecycles while maintaining strict opt-out compliance via configuration [crates/jcode-telemetry-core/src/lib.rs:57-58](). Event types and session lifecycles are processed via `jcode-telemetry-core`, and backend ingestion is supported by a Cloudflare Worker implementation (`worker.js`) handling schema migrations and metrics queries. The auto-update machinery (`jcode-update-core`, `update.rs`) coordinates binary replacement and rollback paths safely across restarts.

For details, see [Telemetry and Update System](#16.4).

**Sources:** [crates/jcode-telemetry-core/src/lib.rs:57-58]().

---

## Code-to-System Mapping

### Build and Release Architecture
This diagram maps high-level release and build operations to their underlying workflow files, shell scripts, and build artifacts.

```mermaid
graph TD
    subgraph "Development_Space"
        A["scripts/dev_cargo.sh"] --> B[".cargo/config.toml"]
        C["scripts/remote_build.sh"] --> D["ssh/rsync_remote"]
    end

    subgraph "CI_CD_Space"
        E[".github/workflows/ci.yml"] --> F["cargo_clippy_and_check"]
        G[".github/workflows/windows-smoke.yml"] --> H["windows_release_binary"]
        I[".github/workflows/discord-release.yml"] --> J["scripts/post_discord_release.py"]
    end

    subgraph "Code_Entity_Space"
        K["target/release/jcode"]
        L["target/x86_64-pc-windows-msvc/release/jcode.exe"]
    end

    A --> K
    H --> L
```
**Sources:** [.cargo/config.toml:1-18](), [scripts/dev_cargo.sh:37-156](), [scripts/remote_build.sh:1-215](), [.github/workflows/ci.yml:19-104](), [.github/workflows/windows-smoke.yml:26-198](), [.github/workflows/discord-release.yml:1-44]().

### Quality Guardrails and Ratchets
This diagram connects CI quality jobs to their respective enforcement scripts and budget state trackers in the codebase.

```mermaid
graph LR
    subgraph "CI_Pipeline_Jobs"
        A[".github/workflows/ci.yml"] --> B["scripts/check_warning_budget.sh"]
        A --> C["scripts/check_code_size_budget.py"]
        A --> D["scripts/check_panic_budget.py"]
        A --> E["scripts/check_swallowed_error_budget.py"]
        A --> F["scripts/check_module_files.py"]
    end

    subgraph "Code_Entity_Space"
        G["scripts/check_warning_budget.sh"]
        H["scripts/check_code_size_budget.py"]
        I["scripts/check_panic_budget.py"]
        J["scripts/check_swallowed_error_budget.py"]
        K["scripts/check_module_files.py"]
    end

    B --> G
    C --> H
    D --> I
    E --> J
    F --> K
```
**Sources:** [.github/workflows/ci.yml:19-104]().

---

# Page: Build System and Release Pipeline

# Build System and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/scripts/verify_windows_install.ps1](.github/scripts/verify_windows_install.ps1)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/discord-release.yml](.github/workflows/discord-release.yml)
- [.github/workflows/freebsd-smoke.yml](.github/workflows/freebsd-smoke.yml)
- [.github/workflows/ios-testflight.yml](.github/workflows/ios-testflight.yml)
- [.github/workflows/publish-typescript-sdk.yml](.github/workflows/publish-typescript-sdk.yml)
- [.github/workflows/release-recovery.yml](.github/workflows/release-recovery.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/require-issue.yml](.github/workflows/require-issue.yml)
- [.github/workflows/windows-smoke.yml](.github/workflows/windows-smoke.yml)
- [RELEASING.md](RELEASING.md)
- [crates/jcode-config-types/src/keybindings.rs](crates/jcode-config-types/src/keybindings.rs)
- [crates/jcode-tui-core/src/keybind.rs](crates/jcode-tui-core/src/keybind.rs)
- [crates/jcode-tui/src/tui/info_widget_tips.rs](crates/jcode-tui/src/tui/info_widget_tips.rs)
- [crates/jcode-tui/src/tui/keybind.rs](crates/jcode-tui/src/tui/keybind.rs)
- [docs/PUBLIC_RELEASE_BUILDS.md](docs/PUBLIC_RELEASE_BUILDS.md)
- [docs/WINDOWS.md](docs/WINDOWS.md)
- [scripts/apply_release_recovery.py](scripts/apply_release_recovery.py)
- [scripts/build_linux_compat.sh](scripts/build_linux_compat.sh)
- [scripts/check_powershell_syntax.ps1](scripts/check_powershell_syntax.ps1)
- [scripts/check_release_ci.py](scripts/check_release_ci.py)
- [scripts/check_warning_budget.sh](scripts/check_warning_budget.sh)
- [scripts/dev_cargo.sh](scripts/dev_cargo.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/invoke_cargo_with_timeout.ps1](scripts/invoke_cargo_with_timeout.ps1)
- [scripts/post_discord_release.py](scripts/post_discord_release.py)
- [scripts/quick-release.sh](scripts/quick-release.sh)
- [scripts/refactor_phase1_verify.sh](scripts/refactor_phase1_verify.sh)
- [scripts/refactor_shadow.sh](scripts/refactor_shadow.sh)
- [scripts/test_check_warning_budget.sh](scripts/test_check_warning_budget.sh)
- [scripts/test_dev_cargo_changelog.sh](scripts/test_dev_cargo_changelog.sh)
- [scripts/test_dev_cargo_jobs.sh](scripts/test_dev_cargo_jobs.sh)
- [scripts/test_install_conversion.sh](scripts/test_install_conversion.sh)
- [scripts/test_post_discord_release.py](scripts/test_post_discord_release.py)
- [scripts/test_quick_release.py](scripts/test_quick_release.py)
- [scripts/test_windows_launcher_install.ps1](scripts/test_windows_launcher_install.ps1)
- [scripts/test_windows_setup_evaluation.ps1](scripts/test_windows_setup_evaluation.ps1)
- [scripts/uninstall.ps1](scripts/uninstall.ps1)
- [telemetry-worker/conversion.sql](telemetry-worker/conversion.sql)
- [telemetry-worker/migrations/0020_install_conversion_funnel.sql](telemetry-worker/migrations/0020_install_conversion_funnel.sql)
- [tests/e2e/windows_lifecycle.rs](tests/e2e/windows_lifecycle.rs)
- [tests/test_ci_workflow_guards.py](tests/test_ci_workflow_guards.py)
- [tests/test_public_release_builds.py](tests/test_public_release_builds.py)
- [tests/test_release_ci.py](tests/test_release_ci.py)
- [tests/test_release_recovery.py](tests/test_release_recovery.py)

</details>



## Purpose and Scope

This page documents the build system, compile-performance optimization strategies, containerized Linux compatibility builds, automated CI/CD workflows via GitHub Actions, installers, uninstallers, Windows smoke tests, and release distribution mechanisms for `jcode`. It covers Cargo workspace profiles, developer wrapper scripts [.github/workflows/ci.yml:15-18](), remote builds, portable container compilation [scripts/build_linux_compat.sh:4-7](), release preflight gates [RELEASING.md:4-10](), and automated release announcements.

Sources: [.github/workflows/ci.yml:15-18](), [scripts/build_linux_compat.sh:4-7](), [RELEASING.md:4-10]()

---

## Cargo Workspace Profiles and Compile-Performance Strategy

The `jcode` codebase is organized as a Cargo workspace containing over 90 specialized crates. This modular decomposition isolates compilation units and reduces metadata churn during incremental builds.

### Compile-Performance Strategy
To maintain a fast developer inner-loop and efficient resource usage:
1.  **Linker Selection**: On Linux, `scripts/dev_cargo.sh` detects `mold` or `lld` and injects linkers via `RUSTFLAGS`.
2.  **Compiler Caching**: `sccache` is integrated via `SCCACHE_GHA_ENABLED` and `RUSTC_WRAPPER` to accelerate clean builds [.github/workflows/ci.yml:19-20]().
3.  **Optimization Levels**: Published binaries are fully optimized using `CARGO_PROFILE_RELEASE_OPT_LEVEL: "3"` [.github/workflows/release.yml:13-15](), while local development profiles balance debug speed and runtime performance [tests/test_public_release_builds.py:23-26]().
4.  **Temp Directory Management**: `scripts/dev_cargo.sh` redirects `TMPDIR` to a disk-backed scratch location when `/tmp` is a `tmpfs` RAM disk, preventing build failures on memory-constrained systems [scripts/dev_cargo.sh:135-165]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        DevWorkspace["Developer Workspace"] --> Wrapper["Build Wrapper Script"]
        Wrapper --> CompilerCache["Compiler Caching"]
        Wrapper --> BuildTmp["Build Temp Directory"]
    end

    subgraph "Code Entity Space"
        Wrapper --> ScriptDevCargo["scripts/dev_cargo.sh"]
        CompilerCache --> Sccache["SCCACHE_GHA_ENABLED"]
        BuildTmp --> ConfigureTmp["configure_build_tmpdir"]
    end
```
*Figure 1: Mapping build performance optimizations to code entities.*

Sources: [.github/workflows/ci.yml:19-20](), [.github/workflows/release.yml:13-15](), [scripts/dev_cargo.sh:135-165](), [tests/test_public_release_builds.py:23-26]()

---

## Developer Wrapper (`dev_cargo.sh`), Cargo Config, and Remote Builds

Development builds are orchestrated through `scripts/dev_cargo.sh`, which wraps `cargo` to apply runtime policies, action logging, and environment configuration.

### `dev_cargo.sh` and Action Logging
Every Cargo action executed via `scripts/dev_cargo.sh` records duration, exit codes, and execution profiles into `rust-actions.jsonl` under the state directory (`~/.jcode/logs/rust-actions.jsonl`) [scripts/dev_cargo.sh:37-57](). It automatically lowers build process priority via `renice` to prevent parallel test builds from starving interactive TUI threads [scripts/dev_cargo.sh:12-20](). It also loads remote build configurations via `scripts/remote_config.sh` [scripts/dev_cargo.sh:29-32]().

Sources: [scripts/dev_cargo.sh:12-57]()

---

## Linux Compatibility and Portable Container Builds

To ensure binaries compiled on modern Linux distributions can execute on older environments (such as CentOS 7, glibc 2.17 baselines, or Terminal-Bench containers), the release pipeline uses `scripts/build_linux_compat.sh` [scripts/build_linux_compat.sh:4-7]().

### Containerized Compilation Data Flow
`scripts/build_linux_compat.sh` runs inside a Docker container (defaulting to `quay.io/pypa/manylinux2014_x86_64`) [scripts/build_linux_compat.sh:20-22](). Because bind-mounting the repository can cause git ownership mismatches (`CVE-2022-24765`), git metadata (commit hash, date, tag, changelog) is computed on the host and passed via a temporary metadata file (`JCODE_BUILD_METADATA_FILE`) [scripts/build_linux_compat.sh:34-70]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        HostMachine["Host Build Machine"] --> CompatScript["Linux Compat Script"]
        CompatScript --> Container["Docker Container"]
        Container --> StaticBuild["Portable Build & Validation"]
    end

    subgraph "Code Entity Space"
        CompatScript --> ScriptBuildCompat["scripts/build_linux_compat.sh"]
        ScriptBuildCompat --> MetaFile["JCODE_BUILD_METADATA_FILE"]
        Container --> ManylinuxImage["quay.io/pypa/manylinux2014_x86_64"]
        StaticBuild --> CargoBuild["cargo build --features linux-compat-vendored-openssl"]
    end
```
*Figure 2: Mapping Linux compatibility concepts to container build scripts.*

Sources: [scripts/build_linux_compat.sh:4-7](), [scripts/build_linux_compat.sh:20-70]()

---

## GitHub Actions CI and Release Workflows

Automated testing, quality enforcement, and binary packaging are handled via GitHub Actions workflows in `.github/workflows/`.

### Continuous Integration (`ci.yml`)
The `ci.yml` workflow executes quality guardrails, clippy checks with warnings denied, test suites, and strict ratchet validations on pull requests and pushes to `main`/`master` [.github/workflows/ci.yml:1-60](). Key steps include:
*   **Module Verification**: `python3 scripts/check_module_files.py` ensures all module declarations resolve correctly [.github/workflows/ci.yml:40-44]()
*   **Warning Budget**: `scripts/check_warning_budget.sh` enforces warning thresholds [.github/workflows/ci.yml:73-82]()
*   **Code Size Ratchets**: `python3 scripts/check_code_size_budget.py` [.github/workflows/ci.yml:83-87]()
*   **Panic and Error Ratchets**: `python3 scripts/check_panic_budget.py` [.github/workflows/ci.yml:93-97]() and `python3 scripts/check_swallowed_error_budget.py` [.github/workflows/ci.yml:98-102]()

### Release Workflow (`release.yml`)
Triggered by tags matching `v*` or workflow dispatches, `.github/workflows/release.yml` orchestrates draft release creation, changelog generation, multi-platform matrix builds (Linux x86_64/aarch64, macOS Intel/Apple Silicon, Windows), and asset uploading [.github/workflows/release.yml:1-146](). It validates the release source, enforces frozen dependency resolution against `Cargo.lock`, and builds signed binaries [.github/workflows/release.yml:67-113]().

Sources: [.github/workflows/ci.yml:1-102](), [.github/workflows/release.yml:1-146]()

---

## Installers, Uninstallers, and Windows Smoke Tests

Distribution scripts and validation workflows ensure reliable installation across operating systems.

### Installers and Uninstallers
*   **PowerShell Scripts**: `scripts/install.ps1` downloads releases, verifies SHA256 checksums, and installs binaries to `%LOCALAPPDATA%\jcode\bin` [scripts/install.ps1:1-62]().
*   **Windows Smoke Tests**: `.github/workflows/windows-smoke.yml` runs targeted smoke tests validating Windows process management, named pipe IPC, launcher installation, and E2E binary behavior [.github/workflows/windows-smoke.yml:1-155]().

Sources: [scripts/install.ps1:1-62](), [.github/workflows/windows-smoke.yml:1-155]()

---

## Release Notes and Discord Posting

Release communication and publication gates are strictly enforced through release automation scripts and preflight checks [RELEASING.md:1-24]().

### Release Preflight and Helpers
`scripts/quick-release.sh` and `scripts/check_release_ci.py` verify exact-SHA CI success before pushing tags or publishing assets [RELEASING.md:4-24](). 

| Helper Mode | Local Action | Publication Action |
|-------------|--------------|-------------------|
| `--remote` / `--ci-only` | None | CI builds and publishes the complete release [RELEASING.md:46-48]() |
| Default | Build Linux x86_64 and macOS aarch64 in parallel | Stage on a draft, then CI completes and publishes [RELEASING.md:49-50]() |
| `--fast-local` | Validate and package prepared binary | Stage on a draft, then CI replaces it [RELEASING.md:51-52]() |

Sources: [RELEASING.md:1-55](), [scripts/quick-release.sh:1-58]()

---

# Page: Testing Infrastructure and Benchmarks

# Testing Infrastructure and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TERMINAL_BENCH.md](docs/TERMINAL_BENCH.md)
- [scripts/audit_terminal_bench_submission.py](scripts/audit_terminal_bench_submission.py)
- [scripts/jcode_harbor_agent.py](scripts/jcode_harbor_agent.py)
- [scripts/run_terminal_bench_campaign.py](scripts/run_terminal_bench_campaign.py)
- [scripts/run_terminal_bench_harbor.sh](scripts/run_terminal_bench_harbor.sh)
- [src/bin/tui_bench.rs](src/bin/tui_bench.rs)
- [src/cli/acp.rs](src/cli/acp.rs)
- [tests/e2e/ambient.rs](tests/e2e/ambient.rs)
- [tests/e2e/binary_integration.rs](tests/e2e/binary_integration.rs)
- [tests/e2e/burst_spawn.rs](tests/e2e/burst_spawn.rs)
- [tests/e2e/main.rs](tests/e2e/main.rs)
- [tests/e2e/provider_behavior.rs](tests/e2e/provider_behavior.rs)
- [tests/e2e/safety.rs](tests/e2e/safety.rs)
- [tests/e2e/session_flow.rs](tests/e2e/session_flow.rs)
- [tests/e2e/test_support/mod.rs](tests/e2e/test_support/mod.rs)
- [tests/e2e/transport.rs](tests/e2e/transport.rs)

</details>



The `jcode` testing infrastructure is a multi-layered verification system ensuring reliability across the TUI, agent runtime, wire protocols, multi-client server lifecycles, and autonomous benchmark campaigns. It spans low-level unit checks, end-to-end integration harnesses (`tests/e2e/`), standalone benchmark binaries (`tui_bench`), Python integration scripts, and Terminal-Bench evaluation loops.

---

## E2E Test Suite and Harness (`tests/e2e/`)

The primary integration vehicle is the End-to-End test suite located in `tests/e2e/` [tests/e2e/main.rs:1-8](). These tests verify end-to-end flows—from user input and socket transport to tool execution and provider streaming—without requiring actual external LLM API keys.

### Mock Provider and Test Environment Isolation
The suite relies on `MockProvider` [tests/e2e/test_support/mod.rs:6]() implementing the `Provider` trait [tests/e2e/test_support/mod.rs:13](). This design allows scenarios to pre-queue specific stream sequences, including tool calls, token counts, and content blocks, validating how `Agent` [tests/e2e/test_support/mod.rs:10]() and `Server` [tests/e2e/test_support/mod.rs:14]() handle streaming states.

The `TestEnvGuard` [tests/e2e/test_support/mod.rs:56-66]() enforces strict isolation by:
1. Creating an isolated temporary directory for `JCODE_HOME` [tests/e2e/test_support/mod.rs:84]().
2. Setting `JCODE_TEST_SESSION=1` to bypass production-only safeguards [tests/e2e/test_support/mod.rs:89]().
3. Disabling background memory sidecars via `JCODE_MEMORY_ENABLED=0` and `JCODE_MEMORY_SIDECAR_ENABLED=0` to prevent background completion calls from consuming queued mock responses [tests/e2e/test_support/mod.rs:98-99]().
4. Acquiring a global `JCODE_HOME_LOCK` mutex to prevent concurrent E2E test processes from colliding on shared file-system states [tests/e2e/test_support/mod.rs:34-54]().

### Test Modules Catalogue
The test harness structure declared in `tests/e2e/main.rs` [tests/e2e/main.rs:1-20]() includes:
* **`session_flow`**: Validates `run_turn` logic, multi-turn conversations, session resumption [tests/e2e/session_flow.rs:4-122](), and compaction state restoration (`StoredCompactionState`) for provider context [tests/e2e/session_flow.rs:51-57]().
* **`provider_behavior`**: Tests token usage accumulation [tests/e2e/provider_behavior.rs:44-70](), stream error handling [tests/e2e/provider_behavior.rs:74-100](), model cycling over the socket interface [tests/e2e/provider_behavior.rs:103-149](), and resume history reconstruction [tests/e2e/provider_behavior.rs:152-197]().
* **`transport`**: Verifies communication parity and protocol framing across Unix Domain Sockets (UDS) and WebSockets [tests/e2e/transport.rs:3-64]().
* **`disconnect`**: Validates graceful client disconnection, session state preservation, and cleanup grace periods [tests/e2e/main.rs:12]().
* **`burst_spawn`**: Stress-tests server capacity under high concurrent client attachment pressure to resumed sessions, measuring `attach_ms` and event distribution [tests/e2e/burst_spawn.rs:8-19]().
* **`binary_integration`**: Exercises actual compiled `jcode` binaries, including `jcode --version` [tests/e2e/binary_integration.rs:112-131](), full process reload handoffs (`binary_integration_reload_handoff`) [tests/e2e/binary_integration.rs:137-189](), and real provider handshakes (marked `#[ignore]`) [tests/e2e/binary_integration.rs:41-109]().
* **`windows_lifecycle`**: Platform-specific tests for Windows named pipes and process termination handlers (`#[cfg(windows)]`) [tests/e2e/main.rs:19-20]().
* **`ambient` & `safety`**: Validates background runner scheduling, action tiering, and the permission request queue flow [tests/e2e/main.rs:9-15]().

### Diagram: E2E Test Suite Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Test Scenarios"
        N1["Session Flows & Compaction"]
        N2["Burst Spawn Concurrency"]
        N3["Provider Stream & Errors"]
        N4["Binary Reload Handoffs"]
    end

    subgraph "CodeEntitySpace: tests/e2e"
        F1["tests/e2e/session_flow.rs"]
        F2["tests/e2e/burst_spawn.rs"]
        F3["tests/e2e/provider_behavior.rs"]
        F4["tests/e2e/binary_integration.rs"]
        ENV["tests/e2e/test_support/TestEnvGuard"]
        MP["tests/mock_provider.rs/MockProvider"]
    end

    N1 --> F1
    N2 --> F2
    N3 --> F3
    N4 --> F4
    F1 --> ENV
    F3 --> MP
```
Sources: [tests/e2e/main.rs:1-20](), [tests/e2e/test_support/mod.rs:1-163](), [tests/e2e/session_flow.rs:4-122](), [tests/e2e/provider_behavior.rs:44-100](), [tests/e2e/burst_spawn.rs:8-19](), [tests/e2e/binary_integration.rs:112-189]()

---

## Debug Socket and Headless Testing

The `jcode` server exposes a secondary control channel via a debug Unix socket (`jcode-debug.sock`). This socket permits external scripts and test harnesses to inspect internal server states, query active sessions, and verify server readiness without interacting with the ratatui interface.

### Implementation Details
The test framework uses `wait_for_server_ready` to poll the debug socket until the server responds [tests/e2e/session_flow.rs:60](). Commands sent over this socket conform to internal JSON control framing, allowing tests to orchestrate headless daemon behavior during reload and multi-client testing.

### Diagram: Debug Control Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace: External Harness"
        PY["Python Integration Scripts"]
        DS_CMD["Test Runner Control"]
    end

    subgraph "CodeEntitySpace: jcode Server"
        DS_SOCK["Debug Socket Handler"]
        AGENT["jcode::agent::Agent"]
        SESS["jcode::session::Session"]
    end

    PY -->|"JSON Control Request"| DS_SOCK
    DS_CMD -->|"debug command"| DS_SOCK
    DS_SOCK -->|"query state"| AGENT
    DS_SOCK -->|"persistence check"| SESS
```
Sources: [tests/e2e/session_flow.rs:60](), [tests/e2e/binary_integration.rs:166-180]()

---

## TUI Performance (`tui_bench`) and Memory Benchmarks (`memory_recall_bench`)

### `tui_bench` Binary
The `tui_bench` utility profiles the rendering pipeline under synthetic display loads [src/bin/tui_bench.rs:2-10](). It instantiates a test backend (`TestBackend`) [src/bin/tui_bench.rs:11-12] and measures frame execution latencies encapsulated in `SidePanelFrameProfile` [src/bin/tui_bench.rs:60-82]().

Key performance metrics gathered by `tui_bench` include:
* **Markdown Caching**: Hits and misses within the side panel markdown cache (`side_panel_markdown_hits`, `side_panel_markdown_misses`) [src/bin/tui_bench.rs:68-69]().
* **Mermaid Pipelines**: Worker render latency, cache hits, and request rates (`mermaid_cache_hits`, `mermaid_cache_misses`, `deferred_worker_renders`) [src/bin/tui_bench.rs:64-67, 75]().
* **Terminal Protocol Rebuilds**: Tracking fit and viewport protocol transmission overheads (`fit_protocol_rebuilds`, `viewport_protocol_rebuilds`) to ensure terminal graphics protocols (Sixel / Kitty) do not thrash [src/bin/tui_bench.rs:78-81]().

Results are summarized into statistical percentiles (`TimingSummary` calculating avg, p50, p95, p99, and max latencies) [src/bin/tui_bench.rs:50-57, 128-141]().

### Memory Recall Benchmarks
In addition to TUI profiling, `memory_recall_bench` measures the embedding retrieval speed, vector similarity search throughput, and cascade retrieval precision of the long-term memory graph (`MemoryGraph`), validating that cross-session context retrieval stays within interactive budget constraints.

Sources: [src/bin/tui_bench.rs:1-141]()

---

## Terminal-Bench Campaigns and Linux-Compat Build Tooling

To evaluate `jcode` performance on standardized benchmark suites like Terminal-Bench, the workspace provides Python-based campaign orchestration scripts and portable Linux build tooling.

### Linux-Compat Builds (`build_linux_compat.sh`)
Because evaluation containers (such as manylinux or older Debian/Ubuntu images) may feature older `glibc` versions or missing OpenSSL runtimes, `scripts/build_linux_compat.sh` compiles a statically-linked or compat-targeted x86_64 binary against a CentOS 7 / manylinux2014 (`glibc 2.17`) baseline using Docker. It packages sibling OpenSSL runtime libraries (`libssl.so`, `libcrypto.so`) and sets up an execution wrapper (`LD_LIBRARY_PATH`) so the resulting binary executes successfully across heterogeneous container environments.

### Harbor Agent Integration (`jcode_harbor_agent.py`)
The Python agent adapter `scripts/jcode_harbor_agent.py` bridges the Harbor benchmark harness (`harbor`) with the `jcode` binary [scripts/jcode_harbor_agent.py:8-19](). It configures container-local runtime directories [scripts/jcode_harbor_agent.py:12-15](), mounts OpenAI authentication tokens [scripts/jcode_harbor_agent.py:20](), resolves CA certificate bundles, and injects benchmark instruction preambles [scripts/jcode_harbor_agent.py:21-67, 99-123]().

### Campaign Orchestration (`run_terminal_bench_campaign.py`)
The campaign runner script (`scripts/run_terminal_bench_campaign.py`) automates running multi-task evaluations [scripts/run_terminal_bench_campaign.py:1-62](). It:
1. Enforces consistent campaign manifest creation (`campaign.json`) and configuration pinning (model choice, reasoning effort, binary SHA-256) to prevent config drift across sequential runs [scripts/run_terminal_bench_campaign.py:73-140]().
2. Executes trials concurrently or sequentially via `run_terminal_bench_harbor.sh` [scripts/run_terminal_bench_harbor.sh:1-76]().
3. Collects trial outcomes, verification rewards, and exception reports into structured JSONL results (`results.jsonl`) [scripts/run_terminal_bench_campaign.py:147-188]().

### Diagram: Terminal-Bench Campaign & Tooling Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Benchmark Campaigns"
        N1["Terminal-Bench Campaign Runner"]
        N2["Harbor Agent Adapter"]
        N3["Linux Compatibility Build"]
    end

    subgraph "CodeEntitySpace: scripts/"
        S1["scripts/run_terminal_bench_campaign.py"]
        S2["scripts/run_terminal_bench_harbor.sh"]
        S3["scripts/jcode_harbor_agent.py"]
        S4["scripts/build_linux_compat.sh"]
    end

    N1 --> S1
    N1 --> S2
    N2 --> S3
    N3 --> S4
```
Sources: [scripts/jcode_harbor_agent.py:8-67](), [scripts/run_terminal_bench_campaign.py:46-140](), [scripts/run_terminal_bench_harbor.sh:1-76]()

---

## Reload, Handoff, and Budget Guardrails

### Reload Handoff Testing
Server reload handoff resilience is explicitly tested in `binary_integration_reload_handoff` [tests/e2e/binary_integration.rs:137-139](). This test spawns a real server process using `CARGO_BIN_EXE_jcode`, issues a reload directive, and verifies that the replacement server process assumes ownership of Unix domain sockets and active client connections without dropping session state or leaving orphaned runtime markers [tests/e2e/binary_integration.rs:166-189]().

### Code Quality Budgets and Ratchets
To prevent regressions in codebase maintenance, the repository enforces several JSON-backed budget files monitoring code size, test bloat, suppressed errors, and explicit panics.

Sources: [tests/e2e/binary_integration.rs:137-189]()

---

# Page: Code Quality Budgets and Guardrails

# Code Quality Budgets and Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-azure-auth/Cargo.toml](crates/jcode-azure-auth/Cargo.toml)
- [crates/jcode-azure-auth/src/lib.rs](crates/jcode-azure-auth/src/lib.rs)
- [crates/jcode-base/src/provider/bedrock.rs](crates/jcode-base/src/provider/bedrock.rs)
- [crates/jcode-config-types/src/display.rs](crates/jcode-config-types/src/display.rs)
- [crates/jcode-embedding/Cargo.toml](crates/jcode-embedding/Cargo.toml)
- [crates/jcode-embedding/src/lib.rs](crates/jcode-embedding/src/lib.rs)
- [crates/jcode-notify-email/Cargo.toml](crates/jcode-notify-email/Cargo.toml)
- [crates/jcode-notify-email/src/lib.rs](crates/jcode-notify-email/src/lib.rs)
- [crates/jcode-pdf/Cargo.toml](crates/jcode-pdf/Cargo.toml)
- [crates/jcode-pdf/src/lib.rs](crates/jcode-pdf/src/lib.rs)
- [crates/jcode-provider-bedrock/Cargo.toml](crates/jcode-provider-bedrock/Cargo.toml)
- [docs/SECURITY_DEPENDENCIES.md](docs/SECURITY_DEPENDENCIES.md)
- [scripts/check_code_size_budget.py](scripts/check_code_size_budget.py)
- [scripts/check_panic_budget.py](scripts/check_panic_budget.py)
- [scripts/check_swallowed_error_budget.py](scripts/check_swallowed_error_budget.py)
- [scripts/check_test_size_budget.py](scripts/check_test_size_budget.py)
- [scripts/check_wildcard_reexport_budget.py](scripts/check_wildcard_reexport_budget.py)
- [scripts/code_size_budget.json](scripts/code_size_budget.json)
- [scripts/panic_budget.json](scripts/panic_budget.json)
- [scripts/security_preflight.sh](scripts/security_preflight.sh)
- [scripts/swallowed_error_budget.json](scripts/swallowed_error_budget.json)
- [scripts/test_size_budget.json](scripts/test_size_budget.json)
- [scripts/wildcard_reexport_budget.json](scripts/wildcard_reexport_budget.json)

</details>



## Purpose and Scope

This page documents the build-time quality budgets, ratcheting metrics, static analysis guardrails, and invariant checks used across the `jcode` workspace. These mechanisms prevent technical debt accumulation, ensure build determinism, catch missing file references before formatting fails, and enforce strict privacy boundaries in telemetry tracing.

Sources: `scripts/check_guardrails.sh:1-132`(), `scripts/check_module_files.py:1-127`()

---

## 1. Guardrail Orchestration and CLI Execution

The primary entry point for executing quality checks locally is `scripts/check_guardrails.sh`. This shell script replicates the exact gate sequence executed by the CI workflows, allowing developers to run checks prior to pushing code.

```mermaid
graph TD
    Start(["scripts/check_guardrails.sh"]) --> Format["check_module_files.py & cargo fmt"]
    Format --> Check["cargo check & clippy"]
    Check --> Lock["cargo metadata --locked"]
    Lock --> Budgets["Ratcheting Budgets & Dependencies"]
    Budgets --> Invariants["Onboarding Graph Tests"]
    Invariants --> Done(["Pass / Fail Exit"])

    subgraph "Code Entities"
        Format -.-> ModCheck["scripts/check_module_files.py"]
        Budgets -.-> PanicBudget["scripts/check_panic_budget.py"]
        Budgets -.-> SizeBudget["scripts/code_size_budget.json"]
        Invariants -.-> OnboardTest["onboarding_graph::"]
    end
```
*Figure 1: Guardrail orchestration flow mapping build steps to validator scripts.*

Sources: `scripts/check_guardrails.sh:1-132`(), `scripts/check_module_files.py:1-127`()

The script accepts several flags:
* `--fix`: Automatically executes `cargo fmt --all` and updates ratcheting baselines via python scripts using the `--update` flag (`scripts/check_guardrails.sh:21-25`(), `scripts/check_guardrails.sh:51-57`()).
* `--skip-slow`: Bypasses long-running compilation steps such as `cargo check`, `cargo clippy`, and `cargo machete` (`scripts/check_guardrails.sh:22-26`(), `scripts/check_guardrails.sh:72-79`()).

The script defines helper functions `run_gate` and `run_ratchet` to capture outputs, print status icons (`✅` or `❌`), truncate error logs, and track failures in the `FAILED` array (`scripts/check_guardrails.sh:35-57`()).

Sources: `scripts/check_guardrails.sh:1-132`()

---

## 2. Ratcheting Budget Systems

To prevent unbounded growth of complex constructs, large source files, and panic-prone code paths, `jcode` enforces a set of ratcheting budgets. Each budget is tracked via a JSON baseline file and enforced by a dedicated Python script. If metrics improve, developers can rebaseline; if metrics regress, CI fails.

### Code Size and Test Size Budgets
* **Code Size Budget**: Tracks oversized source files exceeding `threshold_loc` (default 1,200 lines of code) (`scripts/code_size_budget.json:1-125`()). Key entries include complex modules like `crates/jcode-app-core/src/server.rs` and `crates/jcode-tui/src/tui/app/inline_interactive.rs`.
* **Test Size Budget**: Tracks oversized test suites or fixture files exceeding the line limit (`scripts/test_size_budget.json:1-54`()).

### Panic-Prone Usage Budget
Enforced by `scripts/check_panic_budget.py`, this budget counts production occurrences of `.unwrap()`, `.expect()`, `panic!`, `todo!`, and `unimplemented!` outside of test modules (`scripts/panic_budget.json:1-63`()). 
* `production_lines` skips blocks annotated with `#[cfg(test)]` by tracking brace nesting deltas.
* Passing `--update` updates `scripts/panic_budget.json` with current counts.

### Swallowed Errors and Wildcard Re-exports
* **Swallowed Error Budget**: Tracks error-suppression patterns across production code, specifically `.ok()`, `let _ =`, and `unwrap_or_default()` (`scripts/swallowed_error_budget.json:1-232`()).
* **Wildcard Re-export Budget**: Enforced via `scripts/check_wildcard_reexport_budget.py`, limiting wildcard re-exports across crate boundaries (`scripts/wildcard_reexport_budget.json:1-23`()).

Sources: `scripts/code_size_budget.json:1-125`(), `scripts/test_size_budget.json:1-54`(), `scripts/panic_budget.json:1-63`(), `scripts/swallowed_error_budget.json:1-232`(), `scripts/wildcard_reexport_budget.json:1-23`()

---

## 3. Static Module Declaration Validation

A recurring failure mode in Rust workspaces occurs when a developer commits a `mod foo;` declaration without committing the corresponding `foo.rs` or `foo/mod.rs` file. This halts `rustfmt` with cryptic errors like `Error writing files: failed to resolve mod`, blocking all subsequent downstream gates (`scripts/check_module_files.py:1-24`()).

To catch this instantly without invoking the Rust compiler, `scripts/check_module_files.py` scans all git-tracked `.rs` files (`scripts/check_module_files.py:40-49`()).

```mermaid
graph TD
    GitList["git ls-files -z *.rs"] --> Scan["Parse Tracked .rs Files"]
    Scan --> MatchMod["Match mod foo; declarations"]
    MatchMod --> Resolve{"Resolves to file?"}
    Resolve -->|Yes| OK["Passes Gate"]
    Resolve -->|No| Fail["Exit 1: Missing Module File"]

    subgraph "Code Entities"
        Scan -.-> TrackedFunc["tracked_rust_files()"]
        MatchMod -.-> RegEx["MOD_DECL Regex Pattern"]
        Resolve -.-> ResolvesFunc["resolves()"]
    end
```
*Figure 2: Module file resolution validation workflow.*

Sources: `scripts/check_module_files.py:1-127`()

The script uses regular expressions to isolate `mod` declarations and `#[path = "..."]` attributes, validating file existence against standard Rust path conventions (`scripts/check_module_files.py:33-67`(), `scripts/check_module_files.py:92-112`()).

Sources: `scripts/check_module_files.py:1-127`()

---

## 4. State-Space Invariant Checks

Onboarding and authentication flows in `jcode` are modeled explicitly as a state-space graph rather than ad-hoc UI sequences (`crates/jcode-tui/src/tui/app/onboarding_graph.rs:1-23`(), `docs/ONBOARDING_STATE_GRAPH.md:1-42`()). 

```mermaid
graph TD
    Start["NodeId::Start"] --> EnvCheck{"Env Probed"}
    EnvCheck -->|Blocked| EnvBlk["NodeId::EnvBlocked"]
    EnvCheck -->|Fresh| LoginOpenAi["NodeId::LoginOpenAi"]
    EnvCheck -->|Importable| LoginImport["NodeId::LoginImport"]
    LoginOpenAi --> Success["NodeId::Suggestions"]
    LoginImport --> Success
    Success --> Done["NodeId::Done"]

    subgraph "Code Entities"
        Start -.-> NodeEnum["NodeId enum"]
        EnvCheck -.-> EnvFactsStruct["EnvFacts::probe()"]
        Success -.-> GraphTests["cargo test onboarding_graph::"]
    end
```
*Figure 3: Onboarding state graph model and validation.*

Sources: `crates/jcode-tui/src/tui/app/onboarding_graph.rs:35-66`(), `crates/jcode-base/src/auth/env_facts.rs:92-101`(), `scripts/check_guardrails.sh:98-99`()

To prevent dead ends and unhandled transition states, guardrails execute exhaustive graph invariant tests as part of the check suite:
```bash
cargo test --profile selfdev -p jcode-tui -j 2 onboarding_graph::
```
This ensures every failure edge has a recovery path, bounded keystrokes, and valid escape hatches (`scripts/check_guardrails.sh:95-100`(), `crates/jcode-tui/src/tui/app/onboarding_graph.rs:9-18`()).

Sources: `scripts/check_guardrails.sh:95-100`(), `crates/jcode-tui/src/tui/app/onboarding_graph.rs:1-164`(), `docs/ONBOARDING_STATE_GRAPH.md:1-144`()

---

## 5. Privacy-Preserving Telemetry Envelopes

To monitor onboarding failures and drop-off points without leaking user data, path structures, or credentials, telemetry events generated during onboarding utilize strict privacy-preserving design patterns (`crates/jcode-telemetry-core/src/onboarding_trace.rs:1-28`()).

* **Closed Vocabularies**: Nodes (`NodeId`), edges (`EdgeId`), and outcomes (`TraceOutcome`) are restricted to `&'static str` enums. No free-text logging fields exist in the payload struct (`crates/jcode-tui/src/tui/app/onboarding_graph.rs:35-150`(), `crates/jcode-telemetry-core/src/onboarding_trace.rs:11-14`()).
* **Credential Isolation**: Token identities and secrets never leave the local machine; refresh state fingerprints are restricted to `auth::refresh_state` (`crates/jcode-telemetry-core/src/onboarding_trace.rs:15-17`()).
* **Duration Bucketing**: Elapsed times are quantized into `DT_BUCKET_MS` (100ms buckets) and capped at `DT_CAP_MS` (300,000ms) via `bucket_dt_ms` (`crates/jcode-telemetry-core/src/onboarding_trace.rs:34-80`()).
* **Environment Capability Probing**: Environment capabilities are probed upfront via `EnvFacts::probe()` to determine viable authentication methods (`crates/jcode-base/src/auth/env_facts.rs:67-101`()).

Sources: `crates/jcode-telemetry-core/src/onboarding_trace.rs:1-172`(), `crates/jcode-base/src/auth/env_facts.rs:67-140`(), `docs/ONBOARDING_STATE_GRAPH.md:1-144`()

---

# Page: Telemetry and Update System

# Telemetry and Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TELEMETRY.md](TELEMETRY.md)
- [crates/jcode-app-core/src/telemetry_state.rs](crates/jcode-app-core/src/telemetry_state.rs)
- [crates/jcode-app-core/src/tool/feedback.rs](crates/jcode-app-core/src/tool/feedback.rs)
- [crates/jcode-app-core/src/update.rs](crates/jcode-app-core/src/update.rs)
- [crates/jcode-app-core/src/update_dev_guard.rs](crates/jcode-app-core/src/update_dev_guard.rs)
- [crates/jcode-base/src/github.rs](crates/jcode-base/src/github.rs)
- [crates/jcode-telemetry-core/src/lib.rs](crates/jcode-telemetry-core/src/lib.rs)
- [crates/jcode-telemetry-core/src/lifecycle.rs](crates/jcode-telemetry-core/src/lifecycle.rs)
- [crates/jcode-telemetry-core/src/state_support.rs](crates/jcode-telemetry-core/src/state_support.rs)
- [crates/jcode-telemetry-core/src/tests.rs](crates/jcode-telemetry-core/src/tests.rs)
- [crates/jcode-tui/src/tui/app/state_ui_maintenance.rs](crates/jcode-tui/src/tui/app/state_ui_maintenance.rs)
- [crates/jcode-tui/src/tui/app/tests/remote_startup_input_03/part_01.rs](crates/jcode-tui/src/tui/app/tests/remote_startup_input_03/part_01.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle_runtime.rs](crates/jcode-tui/src/tui/app/tui_lifecycle_runtime.rs)
- [crates/jcode-update-core/Cargo.toml](crates/jcode-update-core/Cargo.toml)
- [crates/jcode-update-core/src/lib.rs](crates/jcode-update-core/src/lib.rs)
- [crates/jcode-usage-types/src/lib.rs](crates/jcode-usage-types/src/lib.rs)
- [docs/dev/ACCOUNT_CONTRACT_CONFORMANCE_TESTS.md](docs/dev/ACCOUNT_CONTRACT_CONFORMANCE_TESTS.md)
- [docs/dev/ACCOUNT_FLOWS_OBSERVABILITY_PRIVACY.md](docs/dev/ACCOUNT_FLOWS_OBSERVABILITY_PRIVACY.md)
- [docs/token-accounting-reliability.md](docs/token-accounting-reliability.md)
- [src/cli/hot_exec.rs](src/cli/hot_exec.rs)
- [src/cli/telemetry.rs](src/cli/telemetry.rs)
- [telemetry-worker/README.md](telemetry-worker/README.md)
- [telemetry-worker/dau.sql](telemetry-worker/dau.sql)
- [telemetry-worker/health.sql](telemetry-worker/health.sql)
- [telemetry-worker/migrations/0010_daily_active_users.sql](telemetry-worker/migrations/0010_daily_active_users.sql)
- [telemetry-worker/migrations/0011_backfill_daily_active_recent.sql](telemetry-worker/migrations/0011_backfill_daily_active_recent.sql)
- [telemetry-worker/package.json](telemetry-worker/package.json)
- [telemetry-worker/prompt-users.sql](telemetry-worker/prompt-users.sql)
- [telemetry-worker/repair-daily-active.sql](telemetry-worker/repair-daily-active.sql)
- [telemetry-worker/schema.sql](telemetry-worker/schema.sql)
- [telemetry-worker/scripts/model-price-report.mjs](telemetry-worker/scripts/model-price-report.mjs)
- [telemetry-worker/scripts/sync-model-prices.mjs](telemetry-worker/scripts/sync-model-prices.mjs)
- [telemetry-worker/src/model-pricing.js](telemetry-worker/src/model-pricing.js)
- [telemetry-worker/src/worker.js](telemetry-worker/src/worker.js)
- [telemetry-worker/test/model-price-report.test.mjs](telemetry-worker/test/model-price-report.test.mjs)
- [telemetry-worker/test/model-pricing.test.mjs](telemetry-worker/test/model-pricing.test.mjs)
- [telemetry-worker/test/worker.test.mjs](telemetry-worker/test/worker.test.mjs)
- [telemetry-worker/wrangler.toml](telemetry-worker/wrangler.toml)

</details>



The Telemetry and Update System provides anonymous usage insights and automated binary maintenance for the `jcode` ecosystem. Telemetry uses a Cloudflare Worker-backed ingestion pipeline with dual-write capabilities and local opt-out mechanisms. The update system manages the lifecycle of the `jcode` binary, supporting GitHub Release-based stable updates and source-based development builds.

## Telemetry System and `jcode-telemetry-core`

The telemetry system tracks high-level usage patterns, session lifecycles, and error rates via `jcode-telemetry-core`. It communicates with a remote Cloudflare Worker endpoint hosted at `https://telemetry.jcode.sh/v1/event` [crates/jcode-telemetry-core/src/lib.rs:33-33]().

Events are processed through an asynchronous background delivery queue with strict sizing bounds [crates/jcode-telemetry-core/src/tests.rs:77-97]() and managed timeouts (`BLOCKING_INSTALL_TIMEOUT`, `BLOCKING_LIFECYCLE_TIMEOUT`, `BLOCKING_FIRST_PROMPT_TIMEOUT`) [crates/jcode-telemetry-core/src/lib.rs:39-41]().

Key telemetry event categories include:
* **Install and Upgrade Events**: Recorded once on first launch or version transitions [TELEMETRY.md:53-72]().
* **Auth Success and Onboarding Steps**: Tracks activation funnels and milestone durations [TELEMETRY.md:73-92]().
* **Turn End & Session Lifecycle**: Measures duration, token usage, tool invocation counts, error classes (`error_auth_failed`, `error_rate_limited`, `error_provider_timeout`), and stop reasons [telemetry-worker/src/worker.js:115-161]().
* **Todo Session Aggregates**: Summarizes numeric-only todo progress, list sizes, and confidence scores (`TelemetryScoreSummary`, `TodoTelemetryUpdate`) [crates/jcode-telemetry-core/src/lib.rs:77-126]().

**Telemetry Lifecycle and Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["EventEmission"]
        B["BackgroundQueue"]
        C["BatchDelivery"]
    end

    subgraph "CodeEntitySpace"
        A --> D["jcode_telemetry_core::emit_lifecycle_event"]
        D --> E["TELEMETRY_BACKGROUND_SENDER"]
        E --> F["spawn_background_worker"]
        F --> G["TELEMETRY_ENDPOINT"]
        G --> H["worker.js:handleEvent"]
    end
```
Sources: [crates/jcode-telemetry-core/src/lib.rs:1-51](), [telemetry-worker/src/worker.js:1-53]()

Sources: [crates/jcode-telemetry-core/src/lib.rs:1-170](), [TELEMETRY.md:1-131]()

## Storage Architecture and Cloudflare Worker

Events are dual-written to two distinct storage layers behind the Cloudflare Worker (`telemetry-worker/src/worker.js`) to ensure data capture resilience [telemetry-worker/README.md:12-41]():

1. **Workers Analytics Engine (Firehose)**: A time-series store (`jcode_telemetry_firehose` dataset) with ~90-day retention and no size cap [telemetry-worker/README.md:16-19](). It uses an append-only positional schema (`FIREHOSE_SCHEMA`) mapping blobs and doubles [telemetry-worker/src/worker.js:115-165](). A secondary web/subscription firehose (`jcode_web_firehose`) handles website beacons and subscription lifecycle [telemetry-worker/src/worker.js:168-182]().
2. **D1 Relational Database (`jcode-telemetry`)**: Durable relational store for identity anchors, auth/lifecycle records, and DAU rollups [telemetry-worker/README.md:36-41]().

### D1 Size Self-Defense and Migrations
The worker monitors `meta.size_after` on every D1 write [telemetry-worker/README.md:88-89](). If storage exceeds `D1_SOFT_LIMIT_BYTES` (8 GB), an **emergency prune** triggers immediately to free internal pages [telemetry-worker/src/worker.js:80-98](). If a write fails with a `SQLITE_FULL` error, the worker catches the failure and returns `{ok: true, durable: false, firehose: true}` so analytics are preserved in the firehose [telemetry-worker/README.md:96-98](). Schema upgrades are managed via numbered SQL migration scripts [telemetry-worker/package.json:10-48]().

**Worker Storage and Self-Defense Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IncomingTelemetryRequest"]
        B["SizeBudgetGuard"]
        C["RelationalPersistence"]
    end

    subgraph "CodeEntitySpace"
        A --> D["worker.js:handleRequest"]
        D --> E["FIREHOSE_SCHEMA"]
        D --> F["env.DB.prepare"]
        F --> G["D1_SOFT_LIMIT_BYTES"]
        G --> H["run_emergency_prune"]
        F --> I["SQLITE_FULL_FALLBACK"]
    end
```
Sources: [telemetry-worker/src/worker.js:70-105](), [telemetry-worker/README.md:12-105]()

Sources: [telemetry-worker/README.md:1-161](), [telemetry-worker/src/worker.js:1-182](), [telemetry-worker/package.json:1-53]()

## Opt-Out, Privacy, and Transcript Sharing

Ordinary telemetry strictly excludes prompts, code, model responses, and conversation transcripts [TELEMETRY.md:3-4](). 

### Opt-Out Mechanisms
Users can disable telemetry entirely via environment variables (`JCODE_NO_TELEMETRY=1` or `DO_NOT_TRACK=1`) [crates/jcode-telemetry-core/src/tests.rs:158-171]() or through in-app configuration settings.

### Transcript Sharing Program
Jcode provides an optional, explicitly consented transcript-sharing program (`--share-transcripts`) [TELEMETRY.md:5-9]().
* **Redaction**: Before upload, credentials and sensitive tokens are replaced with `[REDACTED_SECRET]` [TELEMETRY.md:20-25]().
* **Storage**: Consented transcripts are sent to `/v1/transcript` [crates/jcode-telemetry-core/src/lib.rs:34-34]() and stored in a private R2 bucket (`jcode-consented-transcripts`) with a 30-day lifecycle rule [TELEMETRY.md:37-40]().

Sources: [TELEMETRY.md:1-126](), [crates/jcode-telemetry-core/src/tests.rs:111-194]()

## Update System and Binary Maintenance

The update system, implemented via `jcode-update-core` and wrapped in `crates/jcode-app-core/src/update.rs`, manages binary checks, downloads, and re-execution [crates/jcode-app-core/src/update.rs:1-14]().

### Update Lifecycle and Version Checks
* **Release vs Source Builds**: Automatic updates are restricted to official release builds [crates/jcode-app-core/src/update.rs:140-156]() and skipped inside git checkouts.
* **Network Throttling**: Automatic update checks enforce an `UPDATE_CHECK_INTERVAL` (30 minutes) to avoid exhausting `api.github.com` rate limits [crates/jcode-app-core/src/update.rs:32-40]().
* **Resumable Downloads**: Downloads use per-attempt timeouts (`DOWNLOAD_ATTEMPT_TIMEOUT`) and support HTTP Range resumption across stalled connections [crates/jcode-app-core/src/update.rs:43-59]().

### Hot Update and Process Replacement
When an update is triggered interactively or via `/update`, `hot_update` downloads the binary, verifies integrity, and performs a process replacement (`hot_exec`) to resume the active session seamlessly [src/cli/hot_exec.rs:139-182]().

**Update and Hot-Exec Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UpdateCheckTrigger"]
        B["BinaryDownload"]
        C["ProcessReplacement"]
    end

    subgraph "CodeEntitySpace"
        A --> D["update::check_for_update_blocking"]
        D --> E["release_is_update"]
        B --> F["download_and_install_blocking_with_progress"]
        C --> G["hot_update"]
        G --> H["crate::platform::replace_process"]
    end
```
Sources: [crates/jcode-app-core/src/update.rs:1-202](), [src/cli/hot_exec.rs:139-182]()

Sources: [crates/jcode-app-core/src/update.rs:1-1308](), [src/cli/hot_exec.rs:1-503]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/generate_star_history.py](.github/scripts/generate_star_history.py)
- [.github/workflows/update-star-history.yml](.github/workflows/update-star-history.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [OAUTH.md](OAUTH.md)
- [README.md](README.md)
- [changelog/index.json](changelog/index.json)
- [changelog/v0.81.3.json](changelog/v0.81.3.json)
- [changelog/v0.81.4.json](changelog/v0.81.4.json)
- [changelog/v0.81.5.json](changelog/v0.81.5.json)
- [changelog/v0.81.6.json](changelog/v0.81.6.json)
- [changelog/v0.81.7.json](changelog/v0.81.7.json)
- [changelog/v0.82.0.json](changelog/v0.82.0.json)
- [changelog/v0.83.0.json](changelog/v0.83.0.json)
- [changelog/v0.84.0.json](changelog/v0.84.0.json)
- [crates/jcode-app-core/Cargo.toml](crates/jcode-app-core/Cargo.toml)
- [crates/jcode-base/Cargo.toml](crates/jcode-base/Cargo.toml)
- [crates/jcode-base/src/lib.rs](crates/jcode-base/src/lib.rs)
- [crates/jcode-tui/Cargo.toml](crates/jcode-tui/Cargo.toml)
- [crates/jcode-tui/src/tui/app.rs](crates/jcode-tui/src/tui/app.rs)
- [crates/jcode-tui/src/tui/app/commands_review.rs](crates/jcode-tui/src/tui/app/commands_review.rs)
- [crates/jcode-tui/src/tui/app/input.rs](crates/jcode-tui/src/tui/app/input.rs)
- [crates/jcode-tui/src/tui/app/local.rs](crates/jcode-tui/src/tui/app/local.rs)
- [crates/jcode-tui/src/tui/app/remote.rs](crates/jcode-tui/src/tui/app/remote.rs)
- [crates/jcode-tui/src/tui/app/remote/server_events.rs](crates/jcode-tui/src/tui/app/remote/server_events.rs)
- [crates/jcode-tui/src/tui/app/state_ui.rs](crates/jcode-tui/src/tui/app/state_ui.rs)
- [crates/jcode-tui/src/tui/app/tests.rs](crates/jcode-tui/src/tui/app/tests.rs)
- [crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs](crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle.rs](crates/jcode-tui/src/tui/app/tui_lifecycle.rs)
- [crates/jcode-tui/src/tui/app/tui_state.rs](crates/jcode-tui/src/tui/app/tui_state.rs)
- [crates/jcode-tui/src/tui/mod.rs](crates/jcode-tui/src/tui/mod.rs)
- [docs/images/star-history.svg](docs/images/star-history.svg)
- [scripts/bench_headless_memory.py](scripts/bench_headless_memory.py)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

This wiki page defines codebase-specific terms, architectural jargon, abbreviations, and domain concepts used throughout the `jcode` workspace. It bridges high-level natural language concepts to specific Rust types, traits, modules, and file paths across crates such as `jcode-agent-runtime`, `jcode-app-core`, `jcode-tui`, and `jcode-harness-api`.

Sources: [Cargo.toml:1-93](), [src/lib.rs:1-1]()

---

## Core Architectural Jargon

### Harness
The stable, versioned external boundary and control harness for `jcode`. It exposes a programmatic interface allowing external drivers, IDE integrations, and SDKs to manage session execution.
*   **Implementation**: Defined in `crates/jcode-harness-api` and served via `crates/jcode-harness-api-server` [Cargo.toml:31-32](). Executable binary entry point is at `src/bin/harness.rs` [Cargo.toml:108-109]().

### Swarm
A multi-agent coordination architecture enabling multiple distinct session instances to cooperate asynchronously across a repository using shared plans and communication channels.
*   **Implementation**: Core state machines and DAG management reside in `crates/jcode-swarm-core` [Cargo.toml:39]() and `crates/jcode-plan` [Cargo.toml:37]().

### Ambient Mode
A background runner and adaptive scheduler that executes proactive background checks, reminders, and low-priority task maintenance without requiring active human prompt entry.
*   **Implementation**: Types and scheduling logic are structured in `crates/jcode-ambient-types` [Cargo.toml:16]() and the background runner handle.

### Canary Build
A self-development detection mechanism used during hot-reload sequences and self-dev loops to test build integrity before promoting binaries or swapping process images via `exec`.
*   **Implementation**: Managed via `crates/jcode-build-support` [Cargo.toml:25]() and the selfdev tool registry modules.

### NDJSON Envelope
The newline-delimited JSON framing format used for wire protocol serialization in communication between clients, SDKs, and the harness API server.
*   **Implementation**: Structs like `ClientFrame` and `ServerFrame` are defined in `crates/jcode-harness-api` [Cargo.toml:31]() and `crates/jcode-protocol` [Cargo.toml:40]().

### Diagram: Natural Language to Code Entities (Architecture)
This diagram maps high-level architectural terms to their concrete code locations.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Harness["Harness API"]
        NL_Swarm["Swarm Coordination"]
        NL_Ambient["Ambient Runner"]
        NL_Canary["Canary Build"]
    end

    subgraph "Code_Entity_Space"
        CE_Harness["src/bin/harness.rs"] --> CE_HarnessApi["crates/jcode-harness-api"]
        CE_Swarm["crates/jcode-swarm-core"] --> CE_Plan["crates/jcode-plan"]
        CE_Ambient["crates/jcode-ambient-types"] --> CE_Runner["AmbientRunnerHandle"]
        CE_Canary["crates/jcode-build-support"] --> CE_SelfDev["SelfdevBuildQueue"]
    end

    NL_Harness --> CE_Harness
    NL_Swarm --> CE_Swarm
    NL_Ambient --> CE_Ambient
    NL_Canary --> CE_Canary
```
Sources: [Cargo.toml:16-40](), [Cargo.toml:108-109]()

---

## Runtime and Execution Concepts

### Auto-Poke
An automated trigger mechanism that evaluates quality-gate observations or background tool completion events and injects follow-up nudges or prompts into the agent turn queue.
*   **Implementation**: Handled across task state managers and productivity reporting subsystems in `crates/jcode-productivity-core` [Cargo.toml:38]().

### Interleave
A runtime state where secondary prompt inputs, system notifications, or soft interrupts are queued and woven into the active agent message stream between turn boundaries.
*   **Implementation**: Managed in the TUI application state via `interleave_message` and queue structures [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:1-157]().

### KV Cache Baseline
A cryptographic signature and metric snapshot of prompt components (system instructions, tool schemas, static prefix messages) used to track prefix stability and detect cache invalidations across LLM API calls.
*   **Implementation**: Defined by `KvCacheBaseline` and `KvCacheRequestSignature` structs in the TUI app layer [crates/jcode-tui/src/tui/app.rs:204-221]().

### Gate Observation
Structured validation records produced by quality gates (such as test suites or linter checks) attached to task execution states to inform the agent's progress and trigger auto-pokes.
*   **Implementation**: Managed via task types in `crates/jcode-task-types` [Cargo.toml:74]() and runtime observation handlers.

### Diagram: Natural Language to Code Entities (Runtime State)
This diagram links runtime execution concepts to their concrete types and modules.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_AutoPoke["Auto-Poke Digest"]
        NL_Interleave["Interleave Queue"]
        NL_KvCache["KV Cache Baseline"]
        NL_GateObs["Gate Observation"]
    end

    subgraph "Code_Entity_Space"
        CE_Productivity["crates/jcode-productivity-core"]
        CE_AppLifecycle["crates/jcode-tui/src/tui/app/tui_lifecycle.rs"]
        CE_KvCache["KvCacheBaseline"]
        CE_TaskTypes["crates/jcode-task-types"]
    end

    NL_AutoPoke --> CE_Productivity
    NL_Interleave --> CE_AppLifecycle
    NL_KvCache --> CE_KvCache
    NL_GateObs --> CE_TaskTypes
```
Sources: [Cargo.toml:38](), [Cargo.toml:74](), [crates/jcode-tui/src/tui/app.rs:204-221](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:1-157]()

---

## Tools and Inspection Utilities

### Agentgrep
A high-performance structural code search utility integrated as a specialized tool for searching patterns and syntax across codebases.
*   **Implementation**: Integrated via external dependency crate `agentgrep` [Cargo.lock:32-42]() and invoked through tool execution registries.

### Jev
An auxiliary voice intent and speech-processing integration module supporting dictation and streaming audio capture.
*   **Implementation**: Handled in the CLI auxiliary command space and dictation UI modules [crates/jcode-tui/src/tui/app.rs:1-167]().

### Handterm
A terminal scroll and interactive management wrapper that bridges native terminal emulator scrolling and input streams with ratatui viewport rendering.
*   **Implementation**: Implemented across `handterm_native_scroll.rs` and related terminal layout helpers [crates/jcode-tui/src/tui/app.rs:79]().

Sources: [Cargo.lock:32-42](), [crates/jcode-tui/src/tui/app.rs:1-167](), [crates/jcode-tui/src/tui/app.rs:79]()

---

## UI State and Rendering Jargon

### Body Cache
A memoized cache of prepared and wrapped message blocks in the TUI rendering pipeline designed to avoid redundant line-wrapping calculations during high-frequency streaming updates.
*   **Implementation**: Managed within the TUI rendering pipeline and `PreparedMessages` modules [crates/jcode-tui/src/tui/app.rs:1-167]().

### Tail-Follow
A viewport locking mechanism in the TUI chat window that automatically tracks new streaming output at the bottom of the transcript unless the user manually scrolls upward.
*   **Implementation**: Implemented in view layout and scrolling state logic within `crates/jcode-tui` [Cargo.toml:14]().

Sources: [Cargo.toml:14](), [crates/jcode-tui/src/tui/app.rs:1-167]()

---

## Quick Reference Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent** | Core state machine managing conversation loops and tool execution. | `crates/jcode-agent-runtime` [Cargo.toml:11]() |
| **Ambient** | Background runner for proactive reminders and maintenance tasks. | `crates/jcode-ambient-types` [Cargo.toml:16]() |
| **Auto-Poke** | Automated injection of follow-up prompts based on gate observations. | `crates/jcode-productivity-core` [Cargo.toml:38]() |
| **Body Cache** | Memoized cache of wrapped message blocks for efficient rendering. | `crates/jcode-tui` [Cargo.toml:14]() |
| **Canary** | Build check mechanism used prior to hot-reloading binaries. | `crates/jcode-build-support` [Cargo.toml:25]() |
| **Harness** | Versioned external API server and client control envelope. | `crates/jcode-harness-api` [Cargo.toml:31]() |
| **Interleave** | Queue mechanism for weaving secondary inputs into an active turn. | `crates/jcode-tui/src/tui/app/tui_lifecycle.rs:1-157`() |
| **Jev** | Voice intent and dictation capture subsystem. | `crates/jcode-tui` [crates/jcode-tui/src/tui/app.rs:1-167]() |
| **KV Baseline** | Signature tracking prefix consistency for LLM prompt caching. | `App` struct [crates/jcode-tui/src/tui/app.rs:204-221]() |
| **NDJSON** | Newline-delimited JSON wire protocol framing format. | `crates/jcode-protocol` [Cargo.toml:40]() |
| **Swarm** | Multi-agent collaboration system using shared plans. | `crates/jcode-swarm-core` [Cargo.toml:39]() |
| **Tail-Follow** | Viewport autoscroll mode tracking incoming message streams. | `crates/jcode-tui` [Cargo.toml:14]() |

Sources: [Cargo.toml:11-40](), [crates/jcode-tui/src/tui/app.rs:1-167](), [crates/jcode-tui/src/tui/app.rs:204-221](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:1-157]()