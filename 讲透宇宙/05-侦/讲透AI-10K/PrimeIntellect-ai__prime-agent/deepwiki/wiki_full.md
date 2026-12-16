# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/windows-runtime-triage.yml](.github/workflows/windows-runtime-triage.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/pa-cli/tests/installer_platform_map.rs](crates/pa-cli/tests/installer_platform_map.rs)
- [crates/pa-cli/tests/release_workflow.rs](crates/pa-cli/tests/release_workflow.rs)
- [crates/pa-core/Cargo.toml](crates/pa-core/Cargo.toml)
- [crates/pa-daemon/Cargo.toml](crates/pa-daemon/Cargo.toml)
- [crates/pa-tui/Cargo.toml](crates/pa-tui/Cargo.toml)
- [install.ps1](install.ps1)
- [scripts/release/fold_changelog.py](scripts/release/fold_changelog.py)
- [scripts/release/test_windows_channel_fallback.ps1](scripts/release/test_windows_channel_fallback.ps1)
- [scripts/release/test_windows_install.ps1](scripts/release/test_windows_install.ps1)

</details>



Prime Agent is an open-source coding and research agent designed for general-purpose, long-running, and complex tasks [README.md:36-40](). It operates as a self-improving system that combines a persistent Python control environment with durable state management, allowing it to handle workloads that span multiple turns or terminal sessions [README.md:59-68]().

## Purpose and Scope

This parent wiki page provides a high-level introduction to Prime Agent, outlining its core architectural abstractions, the Rust workspace layout (`pa-cli`, `pa-core`, `pa-daemon`, `pa-tui`, `pa-ai`, `pa-agent`, `pa-types`, `pa-models`, `pa-telemetry`), the Python `prime-agent-runtime`, and built-in skills [README.md:36-68](), [Cargo.toml:1-14](). 

For detailed guides and deep dives, refer to the child pages:
- **[Getting Started](#1.1)** — Installation via `install.sh`/`install-rust.sh` and `install.ps1`, Homebrew packaging, first run, CLI usage modes (interactive, print, RPC, ACP), onboarding and login [README.md:43-115](), [install.ps1:1-45]().
- **[Workspace and Crate Structure](#1.2)** — The Cargo workspace: role and dependencies of each crate, shared `pa-types` protocol definitions, vendored `crossterm`, build conventions from `AGENTS.md` [AGENTS.md:29-58](), [Cargo.toml:1-40]().
- **[Contributing and Development Workflow](#1.3)** — `CONTRIBUTING.md`, vouch/trust gating, `.changes` changelog fragments, `Makefile` targets, local dev commands and code style rules [AGENTS.md:1-116]().

Sources: [README.md:36-115](), [Cargo.toml:1-14](), [AGENTS.md:1-58](), [install.ps1:1-45]()

---

## Core Abstractions

Prime Agent is built around two primary conceptual pillars:

### Recursive Language Model (RLM)
The **RLM** model treats the Large Language Model (LLM) context as a variable space ("prompt-as-a-variable") and recursive subagents as programmatic function calls [README.md:38](). 
*   **Subagents:** Agents can spawn child agents using `rlm.spawn(...)` for parallel or background work [README.md:62]().
*   **Persistent REPL:** The agent operates within a persistent Python REPL where file operations, shell commands, and tool use are handled through code [README.md:61]().

### Continual Harness
The **Continual Harness** serves as a durable storage layer for supplemental prompts, memories, skill descriptions, and reusable subagent specifications [README.md:39]().
*   **Refinement:** The `/refine` command allows the agent to review its trajectory and apply evidence-backed updates to its harness state without modifying the immutable base system prompt [README.md:63]().
*   **Persistence:** Harness state outlives individual chat windows, allowing reusable operating patterns to be maintained across sessions [README.md:59]().

Sources: [README.md:38-63]()

---

## Code Entity Mapping

The following diagrams bridge the gap between high-level concepts and the actual code entities within the repository.

### System Topology: Natural Language to Code Entities
This diagram maps the logical layers of the agent to the specific crates and modules that implement them.

```mermaid
graph TD
    subgraph "UserInterfaceSpace"
        UI["TerminalUI/CLI"]:::UserInterface --- pa_tui["pa-tui crate"]:::CodeEntity
        UI --- pa_cli["pa-cli crate"]:::CodeEntity
    end

    subgraph "OrchestrationSpace"
        AgentSession["AgentSession"]:::Concept --- pa_core["pa-core crate"]:::CodeEntity
        Daemon["BackgroundService"]:::Concept --- pa_daemon["pa-daemon crate"]:::CodeEntity
    end

    subgraph "ExecutionSpace"
        RLM_Subagent["RLMSubagent"]:::Concept --- prime_agent_runtime["prime-agent-runtime"]:::CodeEntity
        LLM_Provider["LLMProvider"]:::Concept --- pa_ai["pa-ai crate"]:::CodeEntity
    end

    pa_cli --> pa_daemon
    pa_tui --> pa_daemon
    pa_daemon --> pa_core
    pa_core --> prime_agent_runtime
    pa_core --> pa_ai

    classDef Concept stroke-dasharray: 5 5;
    classDef CodeEntity font-family:monospace;
```
Sources: [README.md:36-40](), [Cargo.toml:1-14]()

### Rust Workspace Crate Relationships
This diagram illustrates the internal dependency structure of the Rust workspace crates and the Python runtime components.

```mermaid
graph LR
    subgraph "RustWorkspace"
        pa_cli["pa-cli"]:::CodeEntity
        pa_tui["pa-tui"]:::CodeEntity
        pa_daemon["pa-daemon"]:::CodeEntity
        pa_core["pa-core"]:::CodeEntity
        pa_ai["pa-ai"]:::CodeEntity
        pa_agent["pa-agent"]:::CodeEntity
        pa_types["pa-types"]:::CodeEntity
        pa_models["pa-models"]:::CodeEntity
        pa_telemetry["pa-telemetry"]:::CodeEntity
    end

    subgraph "ExternalRuntime"
        prime_agent_runtime["prime-agent-runtime"]:::CodeEntity
    end

    pa_cli --> pa_daemon
    pa_cli --> pa_types
    pa_tui --> pa_daemon
    pa_tui --> pa_types
    pa_daemon --> pa_core
    pa_daemon --> pa_types
    pa_core --> pa_ai
    pa_core --> pa_agent
    pa_core --> pa_types
    pa_core --> pa_models
    pa_core --> pa_telemetry
    pa_ai --> pa_types
    pa_ai --> pa_models
    pa_agent --> pa_types
    pa_models --> pa_types
    pa_telemetry --> pa_types

    pa_core -.-> prime_agent_runtime

    classDef CodeEntity font-family:monospace;
```
Sources: [AGENTS.md:28-31](), [Cargo.toml:1-14]()

---

## Rust Workspace and Crate Structure

The Prime Agent codebase is organized as a Rust workspace with crates prefixed by `pa-` [AGENTS.md:28](), plus the Python `prime-agent-runtime` package and built-in skills library [README.md:61-64]().

| Crate / Module | Role |
| :--- | :--- |
| `pa-cli` | Command-line interface handling argument parsing, client-daemon connection, and execution modes (interactive, print, RPC, ACP) [Cargo.toml:12](). |
| `pa-core` | Core session engine logic: system prompt assembly, model resolution, prompt execution, and RLM recursion host seam [crates/pa-core/Cargo.toml:1-7](). |
| `pa-daemon` | Supervisor daemon process managing worker processes, session lifecycles, routing, registries, and leases [crates/pa-daemon/Cargo.toml:1-7](). |
| `pa-tui` | Terminal user interface crate for interactive sessions, agents dashboard, markdown geometry, and input handling [Cargo.toml:11](). |
| `pa-ai` | Unified LLM abstraction layer supporting SSE streaming, provider retries, and usage/cost accounting [Cargo.toml:6](). |
| `pa-agent` | Agent-specific logic and shared behavioral definitions [Cargo.toml:8](). |
| `pa-types` | Shared data structures, protocol definitions, and common types across the workspace [Cargo.toml:5](). |
| `pa-models` | Bundled model catalog (`models_generated.rs`), model resolution, and context window scoping [Cargo.toml:7](). |
| `pa-telemetry` | Background telemetry collection, agent trace upload, and daily statistics reporting [Cargo.toml:4](). |
| `prime-agent-runtime` | Python control environment package installed into the IPython kernel providing the `rlm` and `agent_message` modules. |
| `skills/` | Directory of executable Python packages and skill descriptions used by the Continual Harness [README.md:39-64](). |

For details on each crate's dependencies, architectural non-goals, and build conventions, see [Workspace and Crate Structure](#1.2) and [Contributing and Development Workflow](#1.3).

Sources: [AGENTS.md:28-58](), [Cargo.toml:1-40](), [crates/pa-core/Cargo.toml:1-7](), [crates/pa-daemon/Cargo.toml:1-7]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/windows-runtime-triage.yml](.github/workflows/windows-runtime-triage.yml)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [crates/pa-cli/tests/clipboard_auth_commands_e2e.rs](crates/pa-cli/tests/clipboard_auth_commands_e2e.rs)
- [crates/pa-cli/tests/installer_platform_map.rs](crates/pa-cli/tests/installer_platform_map.rs)
- [crates/pa-cli/tests/release_workflow.rs](crates/pa-cli/tests/release_workflow.rs)
- [crates/pa-tui/src/auth_panel.rs](crates/pa-tui/src/auth_panel.rs)
- [crates/pa-tui/src/auth_panel/render.rs](crates/pa-tui/src/auth_panel/render.rs)
- [crates/pa-tui/src/auth_panel/tests.rs](crates/pa-tui/src/auth_panel/tests.rs)
- [crates/pa-tui/src/clipboard.rs](crates/pa-tui/src/clipboard.rs)
- [crates/pa-tui/src/onboarding.rs](crates/pa-tui/src/onboarding.rs)
- [crates/pa-tui/src/osc52.rs](crates/pa-tui/src/osc52.rs)
- [crates/pa-tui/src/session_ui/share.rs](crates/pa-tui/src/session_ui/share.rs)
- [install-rust.sh](install-rust.sh)
- [install.ps1](install.ps1)
- [scripts/release/fold_changelog.py](scripts/release/fold_changelog.py)
- [scripts/release/npm_bridge_assets/cli.cjs](scripts/release/npm_bridge_assets/cli.cjs)
- [scripts/release/test_npm_bridge.py](scripts/release/test_npm_bridge.py)
- [scripts/release/test_windows_channel_fallback.ps1](scripts/release/test_windows_channel_fallback.ps1)
- [scripts/release/test_windows_install.ps1](scripts/release/test_windows_install.ps1)

</details>



Prime Agent is a programmatic, RLM-native coding and research harness designed for long-running work. It leverages a persistent Python kernel as its primary control environment, allowing for complex file operations, shell execution, and recursive subagent orchestration [README.md:36-40](). This section details the complete technical onboarding workflow, including installation via shell and PowerShell scripts, Homebrew package manager integration, CLI usage mode routing, first-run UI onboarding, and secure authentication mechanics.

## Installation via Script and Platform Provisioning

The primary installation method for macOS and Linux is driven by `install-rust.sh` (served publicly as `install.sh`) [install-rust.sh:1-14](). On Windows, `install.ps1` provides the PowerShell-native execution path [install.ps1:1-16](). Both scripts coordinate version resolution through channel pointers (`stable`, `beta`) and channel manifests (`latest.json`, `beta.json`), platform detection, SHA256 checksum verification, binary download, and environment provisioning [install-rust.sh:16-19](), [install.ps1:19-20]().

### Quick Install Execution
To install the latest stable build on macOS/Linux:
```bash
curl -fsSL https://app.primeintellect.ai/prime-agent/install.sh | sh
```
On Windows, install directly from PowerShell:
```powershell
irm https://app.primeintellect.ai/prime-agent/install.ps1 | iex
```
*Sources: [README.md:41-55](), [install-rust.sh:1-14](), [install.ps1:1-16]*

### Post-Installation and TypeScript Takeover
The installer executes four sequential lifecycle steps:
1. **Version Resolution & Verification**: Queries channel pointers (`stable` / `beta`) to retrieve version identifiers and corresponding binary records from manifests, verifying SHA256 checksums prior to writing to disk [install-rust.sh:16-19](), [install.ps1:19-20]().
2. **Payload Deployment**: Installs the binary payload to `$PREFIX/share/prime-agent/` and establishes public launcher symlinks in `$PREFIX/bin/` [install-rust.sh:5-6](), [install.ps1:14-15]().
3. **TypeScript Keyword Takeover**: On Unix systems, the installer gracefully stops legacy TypeScript daemons via their socket interfaces, uninstalls the legacy `prime-agent` npm package, and relocates the legacy managed root to `$PREFIX/share/prime-agent-legacy` to retain rollback paths while reclaiming the `prime-agent` executable keyword [install-rust.sh:23-105]().
4. **Kernel Runtime Pre-warming**: Bootstraps the Python virtual environment and `uv` package manager so that a fresh installation's first session initializes immediately without blocking on external network dependencies [install-rust.sh:104-105](), [install.ps1:44-45]().

*Sources: [install-rust.sh:23-105](), [install.ps1:44-45]*

### Homebrew Packaging Constraints
When Prime Agent is managed via Homebrew, the internal update mechanism (`prime-agent update`) detects the packaging environment and refuses to self-update, instead directing the user to use Homebrew's native upgrade workflow (`brew upgrade prime-agent`) to maintain package manager state consistency [crates/pa-cli/src/installer_update.rs:88-91](). This enforcement action is recorded via telemetry [crates/pa-cli/src/installer_update.rs:114-118]().

*Sources: [crates/pa-cli/src/installer_update.rs:88-129]()*

## Prime-Agent CLI Usage Modes

Prime Agent supports multiple distinct execution modes resolved from command-line arguments and terminal TTY status checks. Command routing and argument parsing are managed centrally by public command handlers and runtime selection logic [crates/pa-cli/src/public_command.rs:101]().

| Mode | Trigger Condition | Description |
| :--- | :--- | :--- |
| **Interactive** | Default (active TTY) | Full terminal UI (TUI) experience featuring interactive message history, markdown rendering, and prompt editing. |
| **Print** | `--print` / `-p` | Single-shot headless execution. Evaluates the prompt, streams or prints the response to stdout, and exits. |
| **JSON** | `--json` | Structured event stream output designed for automated pipeline integration. |
| **RPC** | `--mode rpc` | Bidirectional JSONL-framed communication channel. |
| **ACP** | `--mode acp` | Agent Client Protocol transport implementation. |
| **Daemon** | `prime-agent daemon` | Background supervisor daemon managing resident worker sessions. |

### Startup Data Flow and Mode Routing

The diagram below bridges natural language usage modes to the concrete code entities within `pa-cli`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Interactive["Interactive Terminal Session"]
        NL_Headless["Headless Print / RPC / ACP"]
        NL_Daemon["Background Supervisor Service"]
    end

    subgraph "CodeEntitySpace (crates/pa-cli)"
        CLI_Entry["pa_cli::run"] --> PublicCmd["public_command::handle_public_command"];
        PublicCmd --> Registry["command_registry::CommandSpec"];
        
        Registry -->|"agents / status / doctor"| DaemonClient["pa_daemon::DaemonClient"];
        Registry -->|"prompt / factory"| HeadlessEngine["pa_core::HeadlessExecutionEngine"];
        
        PublicCmd --> TTYCheck{"is_tty()?"};
        TTYCheck -->|"Yes"| InteractiveMode["pa_tui::InteractiveMode"];
        TTYCheck -->|"No"| NonInteractive["Headless Mode Routing"];
    end

    NL_Interactive --> InteractiveMode;
    NL_Headless --> NonInteractive;
    NL_Daemon --> DaemonClient;

    InteractiveMode --> DaemonClient;
    NonInteractive --> DaemonClient;
```
*Sources: [crates/pa-cli/src/public_command.rs:101-178](), [crates/pa-cli/src/command_registry.rs:48-194]()*

## Onboarding and Login Mechanics

When launched in an environment lacking existing user credentials, Prime Agent invokes an interactive first-run onboarding routine inside the terminal UI (`pa-tui`) [crates/pa-tui/src/onboarding.rs:1-146]().

1. **Splash & Trace Consent**: Renders the ASCII brand mark and prompts the user for trace-sharing consent via `OnboardingScreen` [crates/pa-tui/src/onboarding.rs:14-38, 73-81]().
2. **Authentication Flow**: Users trigger `/login` to select an authentication provider or supply an API key through `AuthPanel` [crates/pa-tui/src/auth_panel/render.rs:1-75]().
3. **Credential Storage**: Persistent authentication tokens and subscription metadata are securely stored in `~/.prime/agent/auth.json` [README.md:81]().
4. **Kernel Initialization**: Validates and finalizes the `uv` and Python virtual environment setup for code execution [install.ps1:44-45]().

### Onboarding and Authentication Data Flow

The diagram below associates onboarding concepts with their corresponding code entities across the TUI and authentication crates.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Onboard["First-Run Onboarding Flow"]
        NL_Auth["API Key or OAuth Login"]
        NL_Init["Python Runtime Bootstrap"]
    end

    subgraph "CodeEntitySpace (crates/pa-tui)"
        OnboardingScreen["OnboardingScreen::new()"] --> TracePrompt["onboarding::trace_question_options()"];
        TracePrompt --> ChoiceDecision{"User Consent Choice"};
        ChoiceDecision --> WelcomeAction["OnboardingScreen::welcome()"];
        
        WelcomeAction --> AuthPanel["AuthPanel::new()"];
        AuthPanel --> AuthMethod{"Auth Method?"};
        
        AuthMethod -->|"API Key"| PasteHandler["AuthPanel::handle_paste()"];
        AuthMethod -->|"OAuth"| OAuthHandler["AuthPanel::show_auth_url()"];
        
        PasteHandler --> AuthStorage["AuthStorage persistence (~/.prime/agent/auth.json)"];
        OAuthHandler --> AuthStorage;
    end

    subgraph "Execution Bootstrap"
        AuthStorage --> VenvBootstrap["uv & Python Virtual Environment Bootstrap"];
        VenvBootstrap --> AgentReady["Persistent Agent Session Ready"];
    end

    NL_Onboard --> OnboardingScreen;
    NL_Auth --> AuthPanel;
    NL_Init --> VenvBootstrap;
```
*Sources: [README.md:81](), [crates/pa-tui/src/onboarding.rs:1-146](), [crates/pa-tui/src/auth_panel/render.rs:1-75](), [install.ps1:44-45]*

---

# Page: Workspace and Crate Structure

# Workspace and Crate Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/pa-core/Cargo.toml](crates/pa-core/Cargo.toml)
- [crates/pa-core/src/session/window.rs](crates/pa-core/src/session/window.rs)
- [crates/pa-core/src/session/window_cache.rs](crates/pa-core/src/session/window_cache.rs)
- [crates/pa-daemon/Cargo.toml](crates/pa-daemon/Cargo.toml)
- [crates/pa-daemon/src/protocol.rs](crates/pa-daemon/src/protocol.rs)
- [crates/pa-daemon/src/worker/tests/windowed_attach_tests.rs](crates/pa-daemon/src/worker/tests/windowed_attach_tests.rs)
- [crates/pa-daemon/tests/command_breadth.rs](crates/pa-daemon/tests/command_breadth.rs)
- [crates/pa-tui/Cargo.toml](crates/pa-tui/Cargo.toml)
- [crates/pa-tui/src/autocomplete.rs](crates/pa-tui/src/autocomplete.rs)
- [crates/pa-tui/src/autocomplete/file_index.rs](crates/pa-tui/src/autocomplete/file_index.rs)
- [crates/pa-tui/src/autocomplete/fuzzy_file_search.rs](crates/pa-tui/src/autocomplete/fuzzy_file_search.rs)
- [crates/pa-tui/src/autocomplete/tests.rs](crates/pa-tui/src/autocomplete/tests.rs)
- [crates/pa-tui/src/input.rs](crates/pa-tui/src/input.rs)
- [crates/pa-types/src/daemon/command.rs](crates/pa-types/src/daemon/command.rs)
- [crates/pa-types/src/daemon/plane.rs](crates/pa-types/src/daemon/plane.rs)
- [vendor/crossterm/PRIME_AGENT_PATCH.md](vendor/crossterm/PRIME_AGENT_PATCH.md)
- [vendor/crossterm/src/event/source/unix/mio.rs](vendor/crossterm/src/event/source/unix/mio.rs)
- [vendor/crossterm/src/event/source/windows.rs](vendor/crossterm/src/event/source/windows.rs)
- [vendor/crossterm/src/event/sys/windows/parse.rs](vendor/crossterm/src/event/sys/windows/parse.rs)

</details>



This page details the structure of the Prime Agent Rust workspace, outlining the role and dependencies of each crate, shared protocol definitions in `pa-types`, vendored dependencies, and workspace-wide build conventions.

## Cargo Workspace Overview

The Prime Agent codebase is organized as a Rust Cargo workspace defined in the root `Cargo.toml` [Cargo.toml:1-14](). It contains ten primary crates that share dependency versions and lints.

### Workspace Members

| Crate Name | Path | Description |
| :--- | :--- | :--- |
| `pa-telemetry` | `crates/pa-telemetry` | Handles telemetry data collection and reporting. |
| `pa-types` | `crates/pa-types` | Defines shared data structures and protocol definitions used across the workspace. |
| `pa-ai` | `crates/pa-ai` | Provides a unified abstraction layer for various Large Language Model (LLM) providers. |
| `pa-models` | `crates/pa-models` | Manages the catalog of available LLM models and their metadata. |
| `pa-agent` | `crates/pa-agent` | Contains core agent logic and abstractions. |
| `pa-core` | `crates/pa-core` | The session engine, managing tools, skills, prompts, kernel, subagents, and settings. |
| `pa-daemon` | `crates/pa-daemon` | Implements the supervisor daemon responsible for session management and worker orchestration. |
| `pa-tui` | `crates/pa-tui` | Provides Terminal User Interface components and rendering logic. |
| `pa-cli` | `crates/pa-cli` | The command-line interface for interacting with the Prime Agent. |
| `pa-perf` | `crates/pa-perf` | Performance tooling, deterministic corpus generator, and headful/headless PTY bench harness. |

Sources: [Cargo.toml:3-14]()

### Dependency Graph

**Crate Dependency Hierarchy**
```mermaid
graph TD
    subgraph "Applications"
        pa_cli["pa-cli"]
        pa_daemon["pa-daemon"]
        pa_tui["pa-tui"]
        pa_perf["pa-perf"]
    end

    subgraph "Core Logic"
        pa_core["pa-core"]
        pa_agent["pa-agent"]
    end

    subgraph "Shared Components"
        pa_ai["pa-ai"]
        pa_models["pa-models"]
        pa_types["pa-types"]
        pa_telemetry["pa-telemetry"]
    end

    pa_cli --> pa_core
    pa_cli --> pa_daemon
    pa_cli --> pa_types
    pa_cli --> pa_telemetry
    pa_cli --> pa_models

    pa_daemon --> pa_core
    pa_daemon --> pa_types
    pa_daemon --> pa_telemetry
    pa_daemon --> pa_agent

    pa_tui --> pa_core
    pa_tui --> pa_types
    pa_tui --> pa_telemetry

    pa_core --> pa_ai
    pa_core --> pa_models
    pa_core --> pa_types
    pa_core --> pa_agent
    pa_core --> pa_telemetry

    pa_ai --> pa_types
    pa_ai --> pa_models
    pa_ai --> pa_telemetry

    pa_agent --> pa_types

    pa_models --> pa_types

    pa_perf --> pa_core
    pa_perf --> pa_daemon
```
Sources: [Cargo.toml:3-14](), [Cargo.toml:38-41](), [crates/pa-daemon/Cargo.toml:8-13](), [crates/pa-core/Cargo.toml:8-20]()

---

## Crate Roles and Implementation Details

### `pa-types`
Defines core data structures, wire formats, and daemon communication protocols shared across client, daemon, and worker boundaries [crates/pa-types/src/daemon/command.rs:1-66]().

### `pa-core`
The central session engine containing subsystems for prompt assembly, tool executions, model resolution, and RLM session management [crates/pa-core/Cargo.toml:6]().

### `pa-daemon`
Implements the supervisor process, socket ownership, accept loops, worker lifecycle management, session persistence stores, and routing protocols [crates/pa-daemon/Cargo.toml:6]().

### `pa-cli`, `pa-tui`, `pa-ai`, `pa-models`, `pa-agent`, `pa-telemetry`, `pa-perf`
- `pa-cli`: Command registry, argument parser, and headless execution modes.
- `pa-tui`: Terminal UI event loop, view model tree, markdown renderer, and prompt history navigation [crates/pa-tui/Cargo.toml:6]().
- `pa-ai`: Unified LLM abstraction, stream parsing, and error recovery.
- `pa-models`: Bundled model catalogs and metadata registries.
- `pa-agent`: Low-level agent abstractions.
- `pa-telemetry`: Event emission, anonymized metrics, and tracing storage.
- `pa-perf`: Generates deterministic agent state corpora and executes performance benchmarks against real release binaries.

Sources: [Cargo.toml:3-14](), [crates/pa-core/Cargo.toml:6](), [crates/pa-daemon/Cargo.toml:6](), [crates/pa-tui/Cargo.toml:6]()

---

## Shared Dependencies and Conventions

### `serde` and `serde_json`
`serde_json` is configured globally with the `preserve_order` feature [Cargo.toml:29-34](). This ensures that JSON maps retain insertion order (via `IndexMap`), preventing key re-sorting from breaking protocol compatibility or mutating durable JSONL session files.

### Vendored `crossterm`
The workspace vendors a patched version of `crossterm` under `vendor/crossterm` [Cargo.toml:19-20]() to cap the kitty keyboard protocol query poll at 250ms [vendor/crossterm/PRIME_AGENT_PATCH.md:1-5](), preventing blocking stalls on unresponsive terminals.

### Build Conventions and Linting
- **Unsafe Code Policy**: Workspace-wide lints enforce `unsafe_code = "forbid"` [Cargo.toml:49-50](). However, `pa-core` overrides this to permit low-level OS, process, and lock-directory platform bindings [crates/pa-core/Cargo.toml:52-55]().
- **Clippy Pedantic Lints**: Extensive pedantic lints are treated as warnings locally and enforced as hard errors in CI [Cargo.toml:58-119]().

### Release Profile
Release builds use thin LTO, 4 code generation units, and line-table-only debugging information to balance execution speed, binary size, and crash backtrace debuggability [Cargo.toml:139-142]().

Sources: [Cargo.toml:16-34](), [Cargo.toml:48-142](), [crates/pa-core/Cargo.toml:52-55](), [vendor/crossterm/PRIME_AGENT_PATCH.md:1-5]()

---

## Code Entity Mapping

These diagrams bridge conceptual architecture terms to their concrete Rust code representations.

**Conceptual to Code Entity Mapping (Core & Prompts)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[("System Prompt Assembly")]
        B[("Model Resolution")]
        C[("Session Engine")]
    end

    subgraph "Code Entity Space"
        pa_core_prompts["pa-core::prompts::system_prompt::build_system_prompt"]
        pa_core_resolver["pa-core::models::resolver::find_preferred_default_model"]
        pa_core_session["pa-core::session_engine::*"]
    end

    A --> pa_core_prompts
    B --> pa_core_resolver
    C --> pa_core_session
```
Sources: [crates/pa-core/src/prompts/system_prompt.rs:1-12](), [crates/pa-core/src/models/resolver.rs:1-190](), [crates/pa-core/Cargo.toml:6]()

**Conceptual to Code Entity Mapping (Performance & Benchmarking)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        D[("Deterministic Corpus Generator")]
        E[("PTY Bench Harness")]
        F[("Autocomplete Index")]
    end

    subgraph "Code Entity Space"
        pa_perf_corpus["pa-perf::corpus::generate"]
        pa_perf_run["pa-perf::bench::run"]
        pa_tui_index["pa-tui::autocomplete::file_index::FileIndex"]
    end

    D --> pa_perf_corpus
    E --> pa_perf_run
    F --> pa_tui_index
```
Sources: [Cargo.toml:3-14](), [crates/pa-tui/src/autocomplete/file_index.rs:1-40]()

---

# Page: Contributing and Development Workflow

# Contributing and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/README.md](.changes/README.md)
- [.cursor/BUGBOT.md](.cursor/BUGBOT.md)
- [.github/VOUCHED.td](.github/VOUCHED.td)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/changelog-fragment.yml](.github/workflows/changelog-fragment.yml)
- [.github/workflows/codebase-health.yml](.github/workflows/codebase-health.yml)
- [.github/workflows/contribution-gate.yml](.github/workflows/contribution-gate.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [crates/pa-core/tests/release_channel_manifest.rs](crates/pa-core/tests/release_channel_manifest.rs)
- [scripts/release/README.md](scripts/release/README.md)
- [scripts/release/test_release_publication.py](scripts/release/test_release_publication.py)

</details>



This page documents the contributing guidelines and the development workflow for the Prime Agent codebase. It consolidates information about contribution gating, trust models, `.changes` changelog fragment enforcement, Makefile targets, local development commands, and code style/review rules. It is intended to help contributors efficiently and safely propose and validate code changes in `prime-agent`.

---

## 1. Contribution Guidelines and the Trust Gating Model

### 1.1 Starting Contributions via GitHub Discussions

- Prime Agent is developed in public, but **all public contributions must start as GitHub Discussions** rather than issues or direct pull requests [`CONTRIBUTING.md:1-4`]().
- The Discussions repository is categorized for general questions (`general`), bug reports (`bug-reports`), or feature requests (`feature-requests`) [`CONTRIBUTING.md:11-13`]().
- Search prior discussions to avoid duplicates and ensure clear problem descriptions [`CONTRIBUTING.md:15`]().
- Private reporting is reserved for security vulnerabilities [`CONTRIBUTING.md:17`]().

Sources: `CONTRIBUTING.md:1-44`

### 1.2 Issues, Pull Requests, and Trusted Contributors

- Issues are created by maintainers to track work accepted for investigation or implementation [`CONTRIBUTING.md:19-21`]().
- Contributors cannot create usable issues directly; unapproved contributors' issues are closed and redirected to Discussions [`CONTRIBUTING.md:21-23`]().
- Pull requests (PRs) are strictly **limited to maintainers and trusted contributors** who have been explicitly vouched for [`CONTRIBUTING.md:25-27`]().
- Vouching is based on demonstrated understanding and collaboration within Discussions, issue investigation, testing, or documentation [`CONTRIBUTING.md:27-28`]().
- Pull requests from unvouched contributors are automatically closed by the contribution gate [`CONTRIBUTING.md:29`](), [.github/workflows/contribution-gate.yml:27-40]().

Sources: `CONTRIBUTING.md:1-44`, [.github/workflows/contribution-gate.yml:1-40]()

### 1.3 Vouching and Trust Gate Enforcement

- The list of trusted external contributors is maintained in `.github/VOUCHED.td`, where each line contains a GitHub username without `@` [`.github/VOUCHED.td:1-6`]().
- Maintainers, bots, and collaborators with write access are allowed automatically [`.github/VOUCHED.td:2`]().
- This trust gate is enforced in CI workflows (such as `.github/workflows/contribution-gate.yml` and `.github/workflows/codebase-health.yml`) to ensure unvouched PR authors do not bill runner resources or bypass review gates [payload verification in .github/workflows/codebase-health.yml:8-19]().

Sources: [.github/VOUCHED.td:1-6](), [.github/workflows/contribution-gate.yml:1-40](), [.github/workflows/codebase-health.yml:1-114]()

---

## 2. Change Hygiene and Changelog Conventions

To maintain high quality and reviewability, contributions must adhere to rigorous change hygiene practices outlined in `.cursor/BUGBOT.md` and `.github/pull_request_template.md`:

- **One logical change per PR**: Avoid bundling unrelated fixes or lint updates [`CONTRIBUTING.md:35-39`](), [.cursor/BUGBOT.md:37-40]().
- **No legacy or migration scaffolding**: Remove temporary type aliases, deprecated re-exports, or migration vocabulary once a refactor completes [.cursor/BUGBOT.md:6-12]().
- **Changelog Fragments**: A PR that changes what the release ships must include a changelog fragment in `.changes/<branch-slug>.md` or carry the `no-changelog` label [.changes/README.md:1-9](), [.github/workflows/changelog-fragment.yml:22-26]().

### 2.1 Managing .changes Changelog Fragments

- The workflow defined in [.github/workflows/changelog-fragment.yml:1-70]() inspects changed files matching shipped paths (`crates/`, `vendor/`, `install-rust.sh`, `prime-agent-runtime/`, `skills/`) excluding tests [.github/workflows/changelog-fragment.yml:38-42]().
- If shipped paths are modified, the PR must add or update a non-empty file in `.changes/` [.changes/README.md:6-9](), [.github/workflows/changelog-fragment.yml:46-64]().
- Release preparation scripts (`scripts/release/fold_changelog.py`) fold these fragments into `CHANGELOG.md` and prune them [.changes/README.md:8-9]().

Sources: [.cursor/BUGBOT.md:1-67](), [.changes/README.md:1-9](), [.github/workflows/changelog-fragment.yml:1-70](), [.github/pull_request_template.md:1-31]()

---

## 3. Makefile Targets and Local Development Commands

Development tasks, verification gates, and release packaging are consolidated in the repository's `Makefile`.

### 3.1 Important Makefile Targets

| Target | Purpose / Command |
| :--- | :--- |
| `make check` | Runs `cargo fmt --all --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`, and `cargo build --release --workspace` [Makefile:2-7]() |
| `make deny` | Runs supply-chain security and license scanning via `cargo deny --all-features --workspace check advisories licenses` [Makefile:13-16]() |
| `make windows-cross` | Cross-compiles and checks crates for `x86_64-pc-windows-gnu` target with clippy at `-D warnings` [Makefile:21-25]() |
| `make windows-msvc-cross` | Type-checks release target `x86_64-pc-windows-msvc` using `cargo-xwin` [Makefile:34-38]() |
| `make catalog-assets` | Generates live catalog asset snapshot via `scripts/release/bundle_catalog.py generate --network` [Makefile:109-110]() |
| `make catalog-assets-fixture` | Generates synthetic fixture catalog snapshot for offline packaging via `bundle_catalog.py generate --fixture` [Makefile:113-114]() |
| `make release-dry-run` | Executes release build, split-debug, glibc-gate, catalog generation, artifact assembly, and verification [Makefile:116-127]() |

Sources: `Makefile:1-128`

---

## 4. Code Style and Review Standards

Review standards enforced via `.cursor/BUGBOT.md` and automated lints include:

- **Zero-Warning Posture**: The merge gates run Clippy with `-D warnings`; any new warning or suppression requires explicit justification [.cursor/BUGBOT.md:58-63]().
- **Module Organization**: One concern per module, named for what it owns. Avoid sprawling `utils.rs` or `common.rs` grab-bag modules [.cursor/BUGBOT.md:18-24]().
- **File Size Advisory**: Rust files growing past 2,000 lines trigger non-blocking advisory warnings via `.github/workflows/codebase-health.yml` [.cursor/BUGBOT.md:25-28](), [.github/workflows/codebase-health.yml:38-93]().
- **Dependency Direction**: Workspace dependencies flow strictly one way, from the composition root (`pa-cli`) toward lower crates. `pa-types` is the only shared vocabulary crate [.cursor/BUGBOT.md:30-36]().

Sources: [.cursor/BUGBOT.md:1-67](), [.github/workflows/codebase-health.yml:1-114]()

---

## 5. Mapping System Concepts to Code Entities

### 5.1 Trust Gating and Contribution Workflow

The diagram below connects natural language contribution policies to the exact workflow actions and validation checks in the codebase.

Diagram: "Trust Gating and Contribution Flow"
```mermaid
graph TD
  "GitHub Discussions"["GitHub Discussions"] -->|"Problem Clarity"| "Maintainer Review"["Maintainer Review"]
  "Maintainer Review" -->|"Vouched Status"| "Vouched List"["Vouched List: .github/VOUCHED.td"]
  "Vouched List" -->|"Author Authorized"| "Pull Request"["Pull Request: .github/pull_request_template.md"]
  "Pull Request" --> "Contribution Gate"["Contribution Gate: .github/workflows/contribution-gate.yml"]
  "Contribution Gate" -->|"Vouch Verified"| "CI Pipeline"["CI Pipeline: ci.yml"]
  "CI Pipeline" -->|"cargo clippy & test"| "Codebase Health"["Codebase Health: .github/workflows/codebase-health.yml"]
```

Sources: `CONTRIBUTING.md:1-44`, [.github/VOUCHED.td:1-6](), [.github/workflows/contribution-gate.yml:1-40](), [.github/workflows/codebase-health.yml:1-114]()

---

### 5.2 Development Automation and Changelog Validation

The diagram below illustrates how development automation maps local tasks to release and changelog verification scripts.

Diagram: "Development Automation and Changelog Mapping"
```mermaid
graph TB
  "Developer Command"["Developer Command: make check"] --> "Makefile Rule"["Makefile Target: check"]
  "Makefile Rule" --> "Cargo Format"["cargo fmt --all --check"]
  "Makefile Rule" --> "Cargo Clippy"["cargo clippy --workspace --all-targets -- -D warnings"]
  "Makefile Rule" --> "Cargo Test"["cargo test --workspace"]
  
  "PR Submission"["PR Submission"] --> "Changelog Check"["Workflow: .github/workflows/changelog-fragment.yml"]
  "Changelog Check" -->|"Shipped Paths Modified"| "Fragment File"["Changelog Fragment: .changes/<branch-slug>.md"]
  "Fragment File" -->|"Fold Operation"| "Release Fold Script"["Fold Script: scripts/release/fold_changelog.py"]
```

Sources: `Makefile:1-128`, [.github/workflows/changelog-fragment.yml:1-70](), [.changes/README.md:1-9]()

---

# References

- `CONTRIBUTING.md:1-44`
- [.github/VOUCHED.td:1-6]()
- [.github/workflows/contribution-gate.yml:1-40]()
- [.github/workflows/codebase-health.yml:1-114]()
- [.github/workflows/changelog-fragment.yml:1-70]()
- [.changes/README.md:1-9]()
- [.cursor/BUGBOT.md:1-67]()
- [.github/pull_request_template.md:1-31]()
- `Makefile:1-128`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/src/print_boundary/tests.rs](crates/pa-cli/src/print_boundary/tests.rs)
- [crates/pa-cli/src/print_goal.rs](crates/pa-cli/src/print_goal.rs)
- [crates/pa-cli/src/print_runtime.rs](crates/pa-cli/src/print_runtime.rs)
- [crates/pa-cli/src/print_runtime/faux.rs](crates/pa-cli/src/print_runtime/faux.rs)
- [crates/pa-cli/src/print_session_command.rs](crates/pa-cli/src/print_session_command.rs)
- [crates/pa-core/src/session_engine/engine.rs](crates/pa-core/src/session_engine/engine.rs)
- [crates/pa-core/src/session_engine/engine/tests.rs](crates/pa-core/src/session_engine/engine/tests.rs)
- [crates/pa-core/tests/abort_kernel_cell.rs](crates/pa-core/tests/abort_kernel_cell.rs)
- [crates/pa-core/tests/turn_boundary_kernel.rs](crates/pa-core/tests/turn_boundary_kernel.rs)
- [crates/pa-daemon/src/agent_engine.rs](crates/pa-daemon/src/agent_engine.rs)
- [crates/pa-daemon/src/agent_engine/lifecycle.rs](crates/pa-daemon/src/agent_engine/lifecycle.rs)
- [crates/pa-daemon/src/registry.rs](crates/pa-daemon/src/registry.rs)
- [crates/pa-daemon/src/supervisor.rs](crates/pa-daemon/src/supervisor.rs)
- [crates/pa-daemon/src/supervisor/adoption.rs](crates/pa-daemon/src/supervisor/adoption.rs)
- [crates/pa-daemon/src/supervisor/routing.rs](crates/pa-daemon/src/supervisor/routing.rs)
- [crates/pa-daemon/src/supervisor/spawn_record_tests.rs](crates/pa-daemon/src/supervisor/spawn_record_tests.rs)
- [crates/pa-daemon/src/supervisor/supervision.rs](crates/pa-daemon/src/supervisor/supervision.rs)
- [crates/pa-daemon/src/supervisor/tests.rs](crates/pa-daemon/src/supervisor/tests.rs)
- [crates/pa-daemon/src/supervisor/update_restart.rs](crates/pa-daemon/src/supervisor/update_restart.rs)
- [crates/pa-daemon/src/supervisor/worker_lifecycle.rs](crates/pa-daemon/src/supervisor/worker_lifecycle.rs)
- [crates/pa-daemon/src/update_prepare.rs](crates/pa-daemon/src/update_prepare.rs)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of Prime Agent, covering its multi-process topology (`CLI client` → `Supervisor daemon` → `Worker` → `Python kernel`), prompt execution lifecycle, and the interaction between major subsystems.

For deep dives into individual layers, refer to the child pages:
- [Supervisor Daemon](#2.1) — pa-daemon supervisor: socket ownership, accept loop, worker lifecycle, adoption of persisted workers, routing, registry, leases, journals, backpressure, update restarts.
- [Worker Process and Command Dispatch](#2.2) — The per-session worker: serve/connection handshake, EventPump broadcast, command dispatch table, session create/attach/detach/kill, passivation and recovery.
- [Session Engine (pa-core)](#2.3) — SessionEngine trait and AgentSessionEngine: system prompt assembly, message construction, runtime wiring, model resolution, retries and error classification, telemetry hooks.
- [IPython Kernel and Python Runtime](#2.4) — Kernel manager (spawn, events, execution, teardown), provisioner, venv bootstrap, orphan journal, snapshot/resume, and the prime-agent-runtime rlm.repl/bash protocol.
- [RLM: Recursive Language Model Subagents](#2.5) — RLM programming model: rlm.spawn/collect, subagent registry and factory, harness module, machine library, child session hosting in the daemon, ledger, usage attribution, agent messaging and observation, depth limits and quiescence.

Sources: [crates/pa-daemon/src/supervisor.rs:1-4](), [crates/pa-cli/src/print_runtime.rs:21-78]()

---

## System Topology

Prime Agent is designed as a multi-process, daemon-backed system that maintains persistent state across distinct process boundaries to support background execution, recursive subagents, and session reattachment.

### High-Level Execution Flow
1.  **Client Layer**: The user interacts via the CLI interface (`pa-cli`), which dispatches commands to the daemon or runs in print/ACP/RPC modes [crates/pa-cli/src/print_runtime.rs:21-78]().
2.  **Supervisor Layer**: A background daemon (`Supervisor`) manages worker lifecycles, session registries, and command routing over JSONL Unix sockets [crates/pa-daemon/src/supervisor.rs:1-5](), [crates/pa-daemon/src/supervisor/routing.rs:62-84]().
3.  **Worker Layer**: Each session runs in an isolated worker process represented by a `ResidentWorker`, hosting the `AgentSessionEngine` [crates/pa-daemon/src/registry.rs:94-112](), [crates/pa-daemon/src/agent_engine/lifecycle.rs:32-40]().
4.  **Kernel Layer**: The session engine coordinates an IPython kernel and the `prime-agent-runtime` environment to execute code and maintain state [crates/pa-core/src/session_engine/engine.rs:114-125]().

### Process Topology Diagram
This diagram bridges Natural Language Space to Code Entity Space, illustrating the process boundaries and primary control components.

```mermaid
graph TD
  subgraph "ClientProcess"
    CLI["pa-cli::PrintRuntime"]
  end

  subgraph "DaemonProcess"
    CLI -- "JSONL Unix Socket" --> Supervisor["pa-daemon::Supervisor"]
    Supervisor -- "Spawns and Supervises" --> ResidentWorker["pa-daemon::ResidentWorker"]
  end

  subgraph "WorkerProcess"
    ResidentWorker --> AgentSessionEngine["pa-core::AgentSessionEngine"]
    AgentSessionEngine -- "Manages" --> IPythonKernel["IPythonKernel"]
  end

  subgraph "PythonRuntime"
    IPythonKernel -- "Executes Protocol" --> PythonRuntime["prime-agent-runtime"]
  end

  style IPythonKernel stroke-dasharray: 5 5
```
Sources: [crates/pa-daemon/src/supervisor.rs:1-5](), [crates/pa-daemon/src/registry.rs:94-112](), [crates/pa-core/src/session_engine/engine.rs:114-125](), [crates/pa-cli/src/print_runtime.rs:21-78]()

---

## Architectural Layers

### 1. Supervisor Daemon
The `pa-daemon` crate implements the supervisor process (`Supervisor`). It is responsible for socket ownership, managing an accept loop for incoming client connections, and overseeing the lifecycle of worker processes. This includes launching workers (`Supervisor::launch_worker`), connecting, watching, and restarting workers, as well as adopting persisted workers (`Supervisor::adopt_persisted_workers`) after a daemon restart [crates/pa-daemon/src/supervisor.rs:1-5](), [crates/pa-daemon/src/supervisor/worker_lifecycle.rs:106-111](), [crates/pa-daemon/src/supervisor/adoption.rs:105-110](). It also handles routing client commands (`Supervisor::route_command`) to the correct worker, maintaining a session registry (`SessionRegistry`), and managing backpressure [crates/pa-daemon/src/ supervisor/routing.rs:62-70]().
- For details, see [Supervisor Daemon](#2.1).

Sources: [crates/pa-daemon/src/supervisor.rs:1-5](), [crates/pa-daemon/src/supervisor/worker_lifecycle.rs:106-111](), [crates/pa-daemon/src/supervisor/adoption.rs:105-110](), [crates/pa-daemon/src/supervisor/routing.rs:62-70]()

### 2. Worker Process and Command Dispatch
Each active session is managed by a dedicated worker process wrapping `ResidentWorker` and driven by the command dispatch table [crates/pa-daemon/src/registry.rs:94-112](). The worker handles the connection handshake with the supervisor, broadcasts events via an event pump, and dispatches incoming commands. It handles session creation, attachment, detachment, termination, passivation, and recovery [crates/pa-daemon/src/supervisor/worker_lifecycle.rs:32-103]().
- For details, see [Worker Process and Command Dispatch](#2.2).

Sources: [crates/pa-daemon/src/registry.rs:94-112](), [crates/pa-daemon/src/supervisor/worker_lifecycle.rs:32-103]()

### 3. Session Engine (pa-core)
The `pa-core::SessionEngine` configuration and `AgentSessionEngine` define the core logic for an agent session [crates/pa-core/src/session_engine/engine.rs:25-114](). This includes assembling layered system prompts, constructing messages, wiring the runtime, resolving models through `EngineModelSelection`, handling retries and error classification, and integrating telemetry hooks [crates/pa-daemon/src/agent_engine/lifecycle.rs:32-50]().
- For details, see [Session Engine (pa-core)](#2.3).

Sources: [crates/pa-core/src/session_engine/engine.rs:25-114](), [crates/pa-daemon/src/agent_engine/lifecycle.rs:32-50]()

### 4. IPython Kernel and Python Runtime
This layer is responsible for managing the IPython kernel lifecycle, including spawning, event handling, execution, and teardown [crates/pa-core/src/session_engine/engine.rs:85-95](). It handles virtual environment bootstrapping, orphan process reaped journals (`reap_worker_orphan_processes`), and the `prime-agent-runtime` communication protocol [crates/pa-daemon/src/supervisor/supervision.rs:34-45]().
- For details, see [IPython Kernel and Python Runtime](#2.4).

Sources: [crates/pa-core/src/session_engine/engine.rs:85-95](), [crates/pa-daemon/src/supervisor/supervision.rs:34-45]()

### 5. RLM: Recursive Language Model Subagents
The RLM programming model allows for the creation and management of subagents using `rlm.spawn` and `rlm.collect` operations, subagent registries, and execution harnesses [crates/pa-core/src/session_engine/engine.rs:48-60](). The daemon hosts child sessions, tracks usage attribution via `RlmChildUsageStore`, handles agent messaging and observation, and enforces recursion depth limits [crates/pa-core/src/session_engine/engine.rs:48-60]().
- For details, see [RLM: Recursive Language Model Subagents](#2.5).

Sources: [crates/pa-core/src/session_engine/engine.rs:48-60]()

---

## Prompt Execution Flow

When a prompt is submitted through the client interface, it flows through the supervisor routing layer into the worker engine, where tool calls are dispatched to the IPython kernel and subsequent turns are automatically scheduled.

### Code Entity Interaction Diagram
```mermaid
sequenceDiagram
    participant CLI as "pa-cli::PrintRuntime"
    participant Supervisor as "pa-daemon::Supervisor"
    participant Worker as "pa-daemon::ResidentWorker"
    participant Engine as "pa-core::AgentSessionEngine"
    participant Kernel as "IPythonKernel"
    participant Runtime as "prime-agent-runtime"

    CLI->>Supervisor: "DaemonCommand::Create"
    Supervisor->>Worker: "route_command()"
    Worker->>Engine: "handle_prompt()"
    Engine->>Engine: "build_system_prompt()"
    Engine->>Engine: "agent.call_provider()"
    Engine->>Kernel: "execute_request()"
    Kernel->>Runtime: "execute_code()"
    Runtime-->>Kernel: "execution_result"
    Kernel-->>Engine: "tool_output"
    Engine-->>Worker: "PromptOutcome"
    Worker-->>Supervisor: "WorkerReply"
    Supervisor-->>CLI: "DaemonResponse"
```
Sources: [crates/pa-daemon/src/supervisor/routing.rs:62-70](), [crates/pa-daemon/src/registry.rs:94-112](), [crates/pa-core/src/session_engine/engine.rs:114-125]()

---

# Page: Supervisor Daemon

# Supervisor Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/tests/continue_guard_e2e.rs](crates/pa-cli/tests/continue_guard_e2e.rs)
- [crates/pa-core/src/kernel/orphan_journal.rs](crates/pa-core/src/kernel/orphan_journal.rs)
- [crates/pa-daemon/src/descriptor.rs](crates/pa-daemon/src/descriptor.rs)
- [crates/pa-daemon/src/journal.rs](crates/pa-daemon/src/journal.rs)
- [crates/pa-daemon/src/lease.rs](crates/pa-daemon/src/lease.rs)
- [crates/pa-daemon/src/registry.rs](crates/pa-daemon/src/registry.rs)
- [crates/pa-daemon/src/socket.rs](crates/pa-daemon/src/socket.rs)
- [crates/pa-daemon/src/supervisor.rs](crates/pa-daemon/src/supervisor.rs)
- [crates/pa-daemon/src/supervisor/accept_loop.rs](crates/pa-daemon/src/supervisor/accept_loop.rs)
- [crates/pa-daemon/src/supervisor/adoption.rs](crates/pa-daemon/src/supervisor/adoption.rs)
- [crates/pa-daemon/src/supervisor/clients.rs](crates/pa-daemon/src/supervisor/clients.rs)
- [crates/pa-daemon/src/supervisor/handshake_tests.rs](crates/pa-daemon/src/supervisor/handshake_tests.rs)
- [crates/pa-daemon/src/supervisor/routing.rs](crates/pa-daemon/src/supervisor/routing.rs)
- [crates/pa-daemon/src/supervisor/spawn_record_tests.rs](crates/pa-daemon/src/supervisor/spawn_record_tests.rs)
- [crates/pa-daemon/src/supervisor/supervision.rs](crates/pa-daemon/src/supervisor/supervision.rs)
- [crates/pa-daemon/src/supervisor/tests.rs](crates/pa-daemon/src/supervisor/tests.rs)
- [crates/pa-daemon/src/supervisor/update_restart.rs](crates/pa-daemon/src/supervisor/update_restart.rs)
- [crates/pa-daemon/src/supervisor/worker_lifecycle.rs](crates/pa-daemon/src/supervisor/worker_lifecycle.rs)
- [crates/pa-daemon/src/supervisor_lost.rs](crates/pa-daemon/src/supervisor_lost.rs)
- [crates/pa-daemon/src/update_prepare.rs](crates/pa-daemon/src/update_prepare.rs)
- [crates/pa-daemon/src/worker/tests/queue_tests.rs](crates/pa-daemon/src/worker/tests/queue_tests.rs)
- [crates/pa-daemon/src/worker/tests/sidecar_exit_tests.rs](crates/pa-daemon/src/worker/tests/sidecar_exit_tests.rs)
- [crates/pa-daemon/src/worker/update_snapshot_tests.rs](crates/pa-daemon/src/worker/update_snapshot_tests.rs)
- [crates/pa-daemon/tests/protocol_breadth_b6_b9.rs](crates/pa-daemon/tests/protocol_breadth_b6_b9.rs)
- [crates/pa-daemon/tests/rlm_children_parent_death_e2e.rs](crates/pa-daemon/tests/rlm_children_parent_death_e2e.rs)
- [crates/pa-daemon/tests/rlm_children_replacement_e2e.rs](crates/pa-daemon/tests/rlm_children_replacement_e2e.rs)
- [crates/pa-daemon/tests/stale_lease_release_e2e.rs](crates/pa-daemon/tests/stale_lease_release_e2e.rs)
- [crates/pa-daemon/tests/supervisor_restart_e2e/main.rs](crates/pa-daemon/tests/supervisor_restart_e2e/main.rs)
- [crates/pa-daemon/tests/worker_orphan_exit_e2e.rs](crates/pa-daemon/tests/worker_orphan_exit_e2e.rs)
- [crates/pa-types/src/platform/process.rs](crates/pa-types/src/platform/process.rs)

</details>



The `pa-daemon` supervisor is the central orchestrator for Prime Agent's multi-process architecture. It manages the lifecycle of worker processes, handles client connections, routes commands, and ensures session persistence and resilience. This page details its core responsibilities and implementation.

## Supervisor-Worker Architecture

The daemon operates as a two-tier system to isolate the management of the socket protocol from the heavy lifting of agent execution and kernel management.

*   **`Supervisor` (`Supervisor`):** Acts as the primary entry point and socket server [crates/pa-daemon/src/supervisor.rs:113-149](). It manages the lifecycle of worker processes via `SessionRegistry` [crates/pa-daemon/src/registry.rs:94-97](), routes client commands using `route_command` [crates/pa-daemon/src/supervisor/routing.rs:62-84](), and maintains session residency and socket path leases.
*   **`ResidentWorker` (`ResidentWorker`):** A spawned subprocess that hosts active runtime sessions. Workers communicate with the `Supervisor` via a private framed protocol over Unix sockets [crates/pa-daemon/src/registry.rs:18-30]().

Diagram: Process Topology and Code Entities
```mermaid
graph TD
    subgraph "Client Space"
        TUI["pa-tui / InteractiveMode"]
        CLI["pa-cli / daemon-command"]
    end

    subgraph "Daemon Infrastructure"
        Supervisor["Supervisor (crates/pa-daemon/src/supervisor.rs)"]
        Registry["SessionRegistry (crates/pa-daemon/src/registry.rs)"]
        Supervisor --> Registry

        subgraph "Worker Processes"
            Worker1["ResidentWorker (Session A)"]
            Worker2["ResidentWorker (Session B)"]
        end
    end

    TUI -->|"JSONL over Unix Socket"| Supervisor
    CLI -->|"DaemonClient"| Supervisor
    Supervisor -->|"route_command()"| Worker1
    Supervisor -->|"route_command()"| Worker2
```
Sources: [crates/pa-daemon/src/supervisor.rs:113-149](), [crates/pa-daemon/src/registry.rs:18-30](), [crates/pa-daemon/src/registry.rs:94-97](), [crates/pa-daemon/src/supervisor/routing.rs:62-84]()

## Socket Ownership and Accept Loop

The `Supervisor` binds to a Unix socket located in the agent's runtime directory [crates/pa-daemon/src/supervisor.rs:114](). This socket serves as the primary communication channel for all clients. The supervisor maintains `bound_socket_identity` to ensure that only the exact socket file it created is unlinked upon shutdown, avoiding the removal of a successor's replacement socket [crates/pa-daemon/src/supervisor.rs:120-127]().

The accept loop continuously listens for incoming client connections on this transport stream [crates/pa-daemon/src/supervisor/accept_loop.rs](). Each new connection is spawned asynchronously, allowing concurrent handling of multiple client sessions.

Sources: [crates/pa-daemon/src/supervisor.rs:114](), [crates/pa-daemon/src/supervisor.rs:120-127](), [crates/pa-daemon/src/supervisor/accept_loop.rs]()

## Worker Lifecycle

The supervisor is responsible for the complete lifecycle of `ResidentWorker` processes, including launching via `launch_worker` [crates/pa-daemon/src/supervisor/worker_lifecycle.rs:106-126](), filtering environment variables with `apply_worker_env` [crates/pa-daemon/src/supervisor/supervision.rs:62-72](), connecting, monitoring via `watch_worker` [crates/pa-daemon/src/supervisor/supervision.rs:156-171](), and calculating failure boundaries through `next_failure_count` [crates/pa-daemon/src/supervisor/supervision.rs:129-138]().

Diagram: Worker Supervision and Lifecycle Loop
```mermaid
graph TD
    subgraph "Supervisor Watch Loop"
        Watch["Supervisor::watch_worker"] --> Exits{Child Process Exited?}
        Exits -- Yes --> Count["Supervisor::next_failure_count"]
        Count --> Stable{Lived > STABLE_LIFETIME_MS?}
        Stable -- Yes --> Reset[Reset Failure Count to 1]
        Stable -- No --> Accumulate[Increment consecutive_failures]
        Reset --> GiveUpCheck{failures > MAX_CONSECUTIVE_FAILURES?}
        Accumulate --> GiveUpCheck
        GiveUpCheck -- Yes --> Fail[Mark Worker Failed & Remove]
        GiveUpCheck -- No --> Relaunch[Relaunch SpawnedWorker]
        Relaunch --> Watch
    end
```
Sources: [crates/pa-daemon/src/supervisor/worker_lifecycle.rs:106-126](), [crates/pa-daemon/src/supervisor/supervision.rs:62-72](), [crates/pa-daemon/src/supervisor/supervision.rs:129-171]()

## Adoption of Persisted Workers

Upon startup, the supervisor invokes `adopt_persisted_workers` to read persisted worker descriptors using `load_descriptors` [crates/pa-daemon/src/supervisor/adoption.rs:108-110](). Depending on the `AdoptionBoot` variant (`PlainStartup` or `UpdateRoster`), it reconciles existing worker states [crates/pa-daemon/src/supervisor/adoption.rs:50-59](). Descriptors with live processes are reconnected, while interrupted busy sessions are revived according to `AdoptionOutcome` rules [crates/pa-daemon/src/supervisor/adoption.rs:63-77]().

Sources: [crates/pa-daemon/src/supervisor/adoption.rs:50-110](), [crates/pa-daemon/src/supervisor/adoption.rs:126-141]()

## Routing

Commands are dispatched from clients to workers via `Supervisor::route_command` and `Supervisor::route_command_on` [crates/pa-daemon/src/supervisor/routing.rs:62-95](). Timeouts are determined dynamically by `client_route_timeout` depending on whether the command is a long-running prompt or a short control operation [crates/pa-daemon/src/supervisor/routing.rs:44-60](). Unsent requests are safely failed with `WORKER_NOT_CONNECTED` without risking duplication [crates/pa-daemon/src/supervisor/routing.rs:27-38]().

Sources: [crates/pa-daemon/src/supervisor/routing.rs:19-95]()

## Registry

The `SessionRegistry` maintains the active collection of `ResidentWorker` instances indexed by `worker_id` [crates/pa-daemon/src/registry.rs:94-97](). Each `ResidentWorker` bundles its descriptor, command transmission channel (`cmd_tx`), an `inflight` semaphore [crates/pa-daemon/src/registry.rs:106](), a `pending` reply map [crates/pa-daemon/src/registry.rs:107](), and atomic state trackers like `intentional_stop` and `consecutive_failures` [crates/pa-daemon/src/registry.rs:108-112]().

Sources: [crates/pa-daemon/src/registry.rs:94-112]()

## Leases

Session files are protected by file system locks located at `<agent-dir>/session-leases/<sha256(path)>.lock/owner.json` to prevent concurrent daemon conflicts [crates/pa-daemon/src/lease.rs:1-5](). The supervisor checks process liveness via `is_process_alive` and `get_process_start_id` to safely reclaim stale leases or raise a `SessionAlreadyActiveError` [crates/pa-daemon/src/lease.rs:33-70](), [crates/pa-daemon/src/lease.rs:98-148]().

Sources: [crates/pa-daemon/src/lease.rs:1-70](), [crates/pa-daemon/src/lease.rs:98-108](), [crates/pa-daemon/src/lease.rs:133-148]()

## Journals

Workers and supervisors maintain append-only recovery journals (`.recovery.jsonl`) via functions like `append_record`, `append_records`, and `rewrite_records` [crates/pa-daemon/src/journal.rs:1-95]() to ensure state can be restored after a crash. Exclusive access is guarded by `journal_write_owner` [crates/pa-daemon/src/journal.rs:139-152](), while torn tails are detected via `tail_is_torn` [crates/pa-daemon/src/journal.rs:154-176](). Orphan process trees are tracked via dedicated orphan journals [crates/pa-daemon/src/journal.rs:14-22]().

Sources: [crates/pa-daemon/src/journal.rs:1-95](), [crates/pa-daemon/src/journal.rs:139-176]()

## Backpressure

To prevent overload, each `ResidentWorker` enforces concurrency limits using an `inflight` semaphore (`tokio::sync::Semaphore`) [crates/pa-daemon/src/registry.rs:106](). When client requests arrive, the supervisor tries to acquire an immediate permit; if saturated, it immediately rejects the client with an overloaded response [crates/pa-daemon/src/supervisor/routing.rs:101-112](). Internal system routes wait asynchronously for an available permit within budget [crates/pa-daemon/src/supervisor/routing.rs:113-121]().

Sources: [crates/pa-daemon/src/registry.rs:106](), [crates/pa-daemon/src/supervisor/routing.rs:101-121]()

## Update Restarts

Update restarts coordinate clean handovers between supervisor versions. The supervisor enters a prepare phase via `PrepareCoordinator` [crates/pa-daemon/src/update_prepare.rs:101-105](), builds an update roster manifest [crates/pa-daemon/src/update_roster.rs](), stops workers gracefully [crates/pa-daemon/src/update_stop.rs:10-12](), and spawns a successor instance which adopts the persistent worker descriptors using `AdoptionBoot::UpdateRoster` [crates/pa-daemon/src/supervisor/adoption.rs:50-59]().

Sources: [crates/pa-daemon/src/update_prepare.rs:101-105](), [crates/pa-daemon/src/update_roster.rs](), [crates/pa-daemon/src/update_stop.rs:10-12](), [crates/pa-daemon/src/supervisor/adoption.rs:50-59]()

---

# Page: Worker Process and Command Dispatch

# Worker Process and Command Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/incremental-utf8-pipe-decode.md](.changes/incremental-utf8-pipe-decode.md)
- [crates/pa-core/src/autonomous/gates.rs](crates/pa-core/src/autonomous/gates.rs)
- [crates/pa-daemon/src/branch_navigation.rs](crates/pa-daemon/src/branch_navigation.rs)
- [crates/pa-daemon/src/compaction.rs](crates/pa-daemon/src/compaction.rs)
- [crates/pa-daemon/src/engine/wire.rs](crates/pa-daemon/src/engine/wire.rs)
- [crates/pa-daemon/src/lib.rs](crates/pa-daemon/src/lib.rs)
- [crates/pa-daemon/src/session_input_pause.rs](crates/pa-daemon/src/session_input_pause.rs)
- [crates/pa-daemon/src/session_navigation.rs](crates/pa-daemon/src/session_navigation.rs)
- [crates/pa-daemon/src/streaming_utf8.rs](crates/pa-daemon/src/streaming_utf8.rs)
- [crates/pa-daemon/src/user_bash.rs](crates/pa-daemon/src/user_bash.rs)
- [crates/pa-daemon/src/worker.rs](crates/pa-daemon/src/worker.rs)
- [crates/pa-daemon/src/worker/commands.rs](crates/pa-daemon/src/worker/commands.rs)
- [crates/pa-daemon/src/worker/connection.rs](crates/pa-daemon/src/worker/connection.rs)
- [crates/pa-daemon/src/worker/create.rs](crates/pa-daemon/src/worker/create.rs)
- [crates/pa-daemon/src/worker/lifecycle.rs](crates/pa-daemon/src/worker/lifecycle.rs)
- [crates/pa-daemon/src/worker/summary.rs](crates/pa-daemon/src/worker/summary.rs)
- [crates/pa-daemon/src/worker/tests.rs](crates/pa-daemon/src/worker/tests.rs)
- [crates/pa-daemon/src/worker/tests/navigation_pause_tests.rs](crates/pa-daemon/src/worker/tests/navigation_pause_tests.rs)
- [crates/pa-daemon/src/worker/turn_stream_tests/feed.rs](crates/pa-daemon/src/worker/turn_stream_tests/feed.rs)
- [crates/pa-daemon/src/worker/turn_stream_tests/interleave.rs](crates/pa-daemon/src/worker/turn_stream_tests/interleave.rs)
- [crates/pa-daemon/src/worker/turn_stream_tests/park.rs](crates/pa-daemon/src/worker/turn_stream_tests/park.rs)
- [crates/pa-tui/tests/queued_compaction_dup_headless.rs](crates/pa-tui/tests/queued_compaction_dup_headless.rs)

</details>



This page provides a high-level overview of the worker process in Prime Agent (`pa-daemon`), focusing on its role in serving individual sessions, handling client connections via `EventPump` and `ConnectionSink`, dispatching commands through `Worker::dispatch`, and managing session lifecycle events like creation, attachment, detachment, passivation, and recovery. 

For detailed explanations of turn execution, prompt admission, and input queues, see [Turn Execution and Input Queues](#2.2.1).

## Worker Process Overview

Each active Prime Agent session runs in a dedicated worker process. The worker owns the append-only session store, queue lanes, event sequencing, and turn execution. The `Worker` struct encapsulates this state along with its configuration (`WorkerConfig`), core session state (`SessionCore`), and an instance of `SessionEngine`.

```mermaid
%% Title: Worker Process and Supervisor Architecture
graph TD
    subgraph "pa-daemon Supervisor"
        Supervisor["Supervisor"]
    end
    subgraph "pa-daemon Worker Process"
        Worker["Worker"] --> Core["SessionCore"]
        Worker --> Engine["dyn SessionEngine"]
        Worker --> Pump["EventPump"]
        Worker --> Disp["dispatch"]
    end
    Supervisor --> Worker
```
Sources:
- [crates/pa-daemon/src/worker.rs:100-147]()
- [crates/pa-daemon/src/lib.rs:1-125]()

## Connection Handshake and EventPump

Clients connect to the worker process via transport streams routed by the supervisor daemon. Upon successful authentication, the worker establishes an `EventPump` to broadcast session events to all attached clients. Every broadcast frame is stamped with a monotonic sequence number so that connection sinks (`ConnectionSink`) can ensure correct ordering before writing responses.

```mermaid
%% Title: Event Broadcast and Connection Plumbing
graph TD
    Worker["Worker"] --> Pump["EventPump"]
    Pump -->|broadcast| Sink["ConnectionSink"]
    Sink -->|write_frame| Client["ClientConnection"]
```
Sources:
- [crates/pa-daemon/src/worker/connection.rs:19-24]()
- [crates/pa-daemon/src/worker/connection.rs:70-101]()
- [crates/pa-daemon/src/worker/connection.rs:106-165]()

## Command Dispatch Table

The worker receives commands from connected clients and routes them via the `dispatch` method. Before executing historical or tree-navigation queries, the worker ensures the underlying session store is fully hydrated if a windowed file is active.

Key command groups handled by `Worker::dispatch` include:
- **`create`**: Initializes or rebinds session resources and model configurations [crates/pa-daemon/src/worker/create.rs:16-35]().
- **`attach` / `detach`**: Manages client session attachments and release guards [crates/pa-daemon/src/worker/commands.rs:39-40]().
- **`prompt` / `steer` / `follow_up`**: Queues prompts into appropriate execution lanes. For details, see [Turn Execution and Input Queues](#2.2.1).
- **`abort` / `abort_and_send_queued`**: Cancels in-flight work or manages queue actions [crates/pa-daemon/src/worker/commands.rs:45-46]().
- **`shutdown` / `kill`**: Triggers graceful or forced termination [crates/pa-daemon/src/worker/lifecycle.rs:64-121]().

Sources:
- [crates/pa-daemon/src/worker/commands.rs:14-123]()
- [crates/pa-daemon/src/worker/connection.rs:174-186]()
- [crates/pa-daemon/src/worker/lifecycle.rs:64-121]()

## Session Lifecycle: Create, Attach, Detach, and Kill

The `Worker` orchestrates the entire session lifecycle from creation to teardown. 

Session creation is guarded by a concurrency lock (`create_gate`), ensuring that idempotent re-creations (such as those following a supervisor restart) properly rebind event reporters and restore session resources [crates/pa-daemon/src/worker/create.rs:16-35](). 

Client connections use `SessionAttachGuard` to automatically release session attachments upon disconnection [crates/pa-daemon/src/worker/connection.rs:174-186](). Graceful shutdowns (`handle_shutdown`) serialize state, abort side questions and user bash processes, settle pending work, dispose of runtime kernels, and release session leases [crates/pa-daemon/src/worker/lifecycle.rs:64-121]().

Sources:
- [crates/pa-daemon/src/worker/create.rs:16-35]()
- [crates/pa-daemon/src/worker/connection.rs:174-186]()
- [crates/pa-daemon/src/worker/lifecycle.rs:64-121]()

## Passivation and Recovery

Passivation allows idle worker processes (such as RLM child sessions) to gracefully stop while preserving their state for later reactivation. 

The worker captures a read-only snapshot via `handle_update_snapshot`, recording session metadata, working directories, RLM parameters, and active queue states to a recovery journal [crates/pa-daemon/src/worker/lifecycle.rs:13-49](). When a passivated session is later requested, the supervisor spawns a fresh worker that reads the persisted files and restores execution.

Sources:
- [crates/pa-daemon/src/worker/lifecycle.rs:13-49]()

## Turn Execution and Input Queues

Turn execution governs how incoming prompts are scheduled, admitted, and processed by the `SessionEngine`. 

For complete details on turn streaming, prompt admission, steering versus follow-up lanes, abort boundaries, and park behavior, see [Turn Execution and Input Queues](#2.2.1).

Sources:
- [crates/pa-daemon/src/worker/commands.rs:41-44]()
- [crates/pa-daemon/src/worker.rs:37-47]()

---

# Page: Turn Execution and Input Queues

# Turn Execution and Input Queues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-daemon/src/agent_engine/session_engine_impl.rs](crates/pa-daemon/src/agent_engine/session_engine_impl.rs)
- [crates/pa-daemon/src/agent_engine/tests/abort.rs](crates/pa-daemon/src/agent_engine/tests/abort.rs)
- [crates/pa-daemon/src/engine.rs](crates/pa-daemon/src/engine.rs)
- [crates/pa-daemon/src/prompt_admission.rs](crates/pa-daemon/src/prompt_admission.rs)
- [crates/pa-daemon/src/queue_commands.rs](crates/pa-daemon/src/queue_commands.rs)
- [crates/pa-daemon/src/worker/agent_message_tests.rs](crates/pa-daemon/src/worker/agent_message_tests.rs)
- [crates/pa-daemon/src/worker/queue.rs](crates/pa-daemon/src/worker/queue.rs)
- [crates/pa-daemon/src/worker/recovery_verdict_tests.rs](crates/pa-daemon/src/worker/recovery_verdict_tests.rs)
- [crates/pa-daemon/src/worker/session_core.rs](crates/pa-daemon/src/worker/session_core.rs)
- [crates/pa-daemon/src/worker/tests/goal_tests.rs](crates/pa-daemon/src/worker/tests/goal_tests.rs)
- [crates/pa-daemon/src/worker/turn.rs](crates/pa-daemon/src/worker/turn.rs)
- [crates/pa-daemon/src/worker/turn_stream_tests.rs](crates/pa-daemon/src/worker/turn_stream_tests.rs)
- [crates/pa-daemon/src/worker/turn_stream_tests/queue.rs](crates/pa-daemon/src/worker/turn_stream_tests/queue.rs)
- [crates/pa-daemon/tests/abort_kernel_e2e.rs](crates/pa-daemon/tests/abort_kernel_e2e.rs)
- [crates/pa-daemon/tests/fd_lifecycle_e2e.rs](crates/pa-daemon/tests/fd_lifecycle_e2e.rs)
- [crates/pa-daemon/tests/steer_boundary_batch_e2e.rs](crates/pa-daemon/tests/steer_boundary_batch_e2e.rs)
- [crates/pa-daemon/tests/supervisor_e2e/read_goldens.rs](crates/pa-daemon/tests/supervisor_e2e/read_goldens.rs)

</details>



This page provides a detailed technical overview of turn execution and input queue management within the Prime Agent worker process (`pa-daemon`). It explicates how queued inputs (prompts) are admitted and dispatched, the distinction between steering and follow-up lanes, abort boundaries, interleaving of concurrent inputs, and the idle parking behavior tied to worker passivation.

---

## Purpose and Scope

The worker process manages sessions where user inputs and system directives are enqueued for sequential turn execution. This process ensures that prompt deliveries are managed distinctly based on priority and streaming behavior, that concurrent or aborted turns are handled robustly, and that idle sessions are passivated gracefully without losing state.

This page examines:
- The `TurnRunner` struct as the core driver for running turns [crates/pa-daemon/src/worker/turn.rs:14-34]().
- Input prompt admission and queueing logic distinguishing steering vs. follow-up lanes [crates/pa-daemon/src/worker/queue.rs:10-22]().
- Abort boundaries and concurrency gates during turn execution [crates/pa-daemon/src/worker/turn.rs:69-70]().
- Behavior when no work is queued: idle parking, kernel release, and passivation [crates/pa-daemon/src/worker/turn.rs:114-138]().
- Interleaving and awaiting behavior for races and shutdown events.
- The prompt admission registry for managing prompt lifecycles (`WorkerAdmissions`) [crates/pa-daemon/src/prompt_admission.rs:41-44]().
- Key integration points with the session engine trait (`SessionEngine`) [crates/pa-daemon/src/engine.rs:31-31]().

Sources:
- `crates/pa-daemon/src/worker/turn.rs:14-34`
- `crates/pa-daemon/src/worker/queue.rs:10-22`
- `crates/pa-daemon/src/prompt_admission.rs:41-44`
- `crates/pa-daemon/src/engine.rs:31-31`

---

## 1. Core Turn Runner: Controlling Turn Execution

At the heart of turn execution is the `TurnRunner` struct [crates/pa-daemon/src/worker/turn.rs:14-34](), which owns state references and synchronization primitives to coordinate turn streaming, input admission, and session passivation.

```rust
pub(super) struct TurnRunner {
    pub(crate) core: Arc<Mutex<SessionCore>>,
    pub(super) input_pauses: crate::session_input_pause::InputPauseTable,
    pub(super) prompt_admissions: crate::prompt_admission::WorkerAdmissions,
    pub(super) work_notify: Arc<Notify>,
    pub(super) idle_notify: Arc<Notify>,
    pub(crate) events: Arc<EventPump>,
    pub(super) engine: std::sync::Arc<dyn SessionEngine>,
    pub(super) recovery: Arc<Mutex<Option<WorkerRecoveryJournal>>>,
    pub(super) active_session_id: String,
    pub(super) roster_pushes: crate::roster_activity::RosterPushQueue,
    pub(super) user_bash: std::sync::Arc<crate::user_bash::UserBash>,
    pub(super) passivation: PassivationContext,
    pub(super) herdr: std::sync::Arc<std::sync::Mutex<crate::herdr::HerdrReporter>>,
}
```

- `core`: Session state with guarded fields (`SessionCore`) controlling input queues and lifecycle flags [crates/pa-daemon/src/worker/session_core.rs:13-102]().
- `input_pauses`: Tracks input pause states preventing prompt admission [crates/pa-daemon/src/worker/turn.rs:16]().
- `prompt_admissions`: Registry for prompt lifecycle admission and cancellation [crates/pa-daemon/src/worker/turn.rs:19]().
- `work_notify` and `idle_notify`: Async notifiers signaling new work or idle state [crates/pa-daemon/src/worker/turn.rs:20-21]().
- `events`: Session event broadcast channel (`EventPump`) [crates/pa-daemon/src/worker/turn.rs:22]().
- `engine`: The dynamic session engine trait object running prompt turns (`SessionEngine`) [crates/pa-daemon/src/worker/turn.rs:23]().
- `recovery`: Worker recovery state (`WorkerRecoveryJournal`) for durability [crates/pa-daemon/src/worker/turn.rs:24]().
- `user_bash`: Integration with user-interactive bash runtime control [crates/pa-daemon/src/worker/turn.rs:28]().
- `roster_pushes`: Queue for roster activity flushes to the supervisor [crates/pa-daemon/src/worker/turn.rs:26]().
- `herdr`: Shared reporter state related to pane rendering [crates/pa-daemon/src/worker/turn.rs:33]().
- `passivation`: Context to coordinate idle passivation with the supervisor [crates/pa-daemon/src/worker/turn.rs:29-42]().

### Main Execution Loop

The pivotal execution method is `run` [crates/pa-daemon/src/worker/turn.rs:45](), an async loop repeatedly checking for queued inputs to admit and run:

- Turn execution prefers the **steering lane** (`Lane::Steering`) if non-empty; otherwise it checks the **follow-up lane** (`Lane::FollowUp`) [crates/pa-daemon/src/worker/turn.rs:62-83]().
- Queues may be suspended during compacting or manual input pauses (`core.queued_input_suspended || core.compacting`) [crates/pa-daemon/src/worker/turn.rs:59]().
- After collecting a delivery batch for a lane via `gather_delivery_batch`, the runner marks the session busy, clears abort flags (`abort_requested = false`, `retry_abort_requested = false`), and dispatches the turn asynchronously [crates/pa-daemon/src/worker/turn.rs:63-83]().
- If no work is pending, the runner notifies idle listeners via `idle_notify.notify_waiters()`, updates activity timestamps, attempts kernel release via `maybe_release_settled_child_kernel()`, and establishes idle passivation timers [crates/pa-daemon/src/worker/turn.rs:114-138]().

Sources:
- `crates/pa-daemon/src/worker/turn.rs:14-139`
- `crates/pa-daemon/src/worker/session_core.rs:13-102`

---

## 2. Prompt Admission and Input Handling

Prompt inputs arrive via the worker's input handlers and flow through admission control:
- Validates session state and ensures the prompt is non-empty.
- Parses streaming behavior, admission IDs (`admissionId`), and custom messages [crates/pa-daemon/src/prompt_admission.rs:171-184]().
- Resumes queued input if input was suspended and streaming behavior dictates [crates/pa-daemon/src/queue_commands.rs:124]().
- Selects which lane the prompt is admitted to based on session busy state (`Lane::Steering` vs. `Lane::FollowUp`) [crates/pa-daemon/src/worker/turn.rs:62-83]().
- Enqueues the prompt respecting priority (`QueuePriority::Human`, `QueuePriority::Pinned`, `QueuePriority::Background`) via `enqueue_priority` [crates/pa-daemon/src/worker/queue.rs:105-132]().
- Registers the prompt admission ID in `PromptAdmissionTable` to track its lifecycle [crates/pa-daemon/src/prompt_admission.rs:41-93]().
- Emits roster deltas and signals `work_notify` to awaken the runner loop [crates/pa-daemon/src/queue_commands.rs:146]().

Sources:
- `crates/pa-daemon/src/prompt_admission.rs:41-184`
- `crates/pa-daemon/src/worker/queue.rs:105-132`
- `crates/pa-daemon/src/queue_commands.rs:124-146`

---

## 3. Abort Boundaries and Retry Policies

Before every turn execution, the runner clears `abort_requested` and `retry_abort_requested` flags [crates/pa-daemon/src/worker/turn.rs:69-70](). These flags control whether the current in-flight turn should be aborted prematurely as demanded by user cancellation or system retry logic.

Abort logic is embedded in the turn runner and `SessionEngine` so that:
- If an abort is requested mid-turn via `abort_in_flight_turn()`, the engine's fetches are cancelled immediately without waiting for the next streamed event [crates/pa-daemon/src/engine.rs:114](), [crates/pa-daemon/src/agent_engine/tests/abort.rs:98]().
- Completed or aborted turns settle cleanly with structural outcomes like `DoneAborted` or `TurnSettle` variants [crates/pa-daemon/src/worker/queue.rs:79-90](), [crates/pa-daemon/src/agent_engine/tests/abort.rs:146]().
- Retry aborts handle backoff state correctly [crates/pa-daemon/src/worker/turn.rs:70]().

Sources:
- `crates/pa-daemon/src/worker/turn.rs:69-82`
- `crates/pa-daemon/src/engine.rs:114`
- `crates/pa-daemon/src/worker/queue.rs:79-90`
- `crates/pa-daemon/src/agent_engine/tests/abort.rs:87-157`

---

## 4. Interleaving, Lanes, and Concurrency

The worker's queuing model handles concurrent prompt inputs by:
- Using distinct `Lane` enums (`Lane::Steering` and `Lane::FollowUp`) to separate immediate user steering commands from bulk queued prompts or agent messages [crates/pa-daemon/src/worker/queue.rs:10-22]().
- Delivering grouped batches through `gather_delivery_batch` according to `steering_mode` ("all" vs. "one-at-a-time") [crates/pa-daemon/src/worker/turn.rs:62-83](), [crates/pa-daemon/src/worker/session_core.rs:75-79]().
- Preventing admission of new items when `queued_input_suspended` or `compacting` is active [crates/pa-daemon/src/worker/turn.rs:59]().
- Managing queue mutations (`mutate_queued_message`) which validate expectations, update queues, and automatically resume worker input processing [crates/pa-daemon/src/queue_commands.rs:25-149]().

Sources:
- `crates/pa-daemon/src/worker/turn.rs:45-88`
- `crates/pa-daemon/src/worker/queue.rs:10-22`
- `crates/pa-daemon/src/queue_commands.rs:25-149`

---

## 5. Idle Park Behavior and Passivation

When the runner finds no queued work, it enters a parking state [crates/pa-daemon/src/worker/turn.rs:114-138]() where:
- The session is marked idle (`core.busy = false`) and `idle_notify.notify_waiters()` wakes any waiting tasks [crates/pa-daemon/src/worker/turn.rs:60, 114]().
- The last activity timestamp (`last_activity_ms`) is updated to current time [crates/pa-daemon/src/worker/turn.rs:119]().
- If the session is a parent-owned child, the worker releases its kernel to free resources via `maybe_release_settled_child_kernel()` [crates/pa-daemon/src/worker/turn.rs:123]().
- The worker evaluates whole-worker idle passivation gates via `can_passivate_worker()` and `idle_passivation_window()` before requesting a graceful worker stop [crates/pa-daemon/src/worker/turn.rs:130-137](), [crates/pa-daemon/src/agent_engine/session_engine_impl.rs:30-42]().

Sources:
- `crates/pa-daemon/src/worker/turn.rs:114-139`
- `crates/pa-daemon/src/agent_engine/session_engine_impl.rs:30-62`

---

## 6. Data Flow Summary Diagram

Title: "Turn Execution Data Flow"
```mermaid
flowchart TD
    PromptInput["PromptInput"]
    WorkerInputHandler["Worker::handle_prompt"]
    PromptAdmissionRegistry["PromptAdmissionTable"]
    SessionCore["SessionCore"]
    TurnRunner["TurnRunner::run"]
    SteeringQueue["steering VecDeque"]
    FollowupQueue["follow_up VecDeque"]
    SessionEngine["AgentSessionEngine"]
    EventPump["EventPump"]
    IdlePassivation["PassivationContext"]
    KernelRelease["release_settled_child_kernel"]
    SupervisorDaemon["SupervisorLink"]
    
    PromptInput --> WorkerInputHandler
    WorkerInputHandler -->|register admission| PromptAdmissionRegistry
    WorkerInputHandler -->|lock and enqueue| SessionCore
    SessionCore --> SteeringQueue
    SessionCore --> FollowupQueue
    SessionCore --> TurnRunner
    TurnRunner -->|batch dequeue| SteeringQueue
    TurnRunner -->|batch dequeue| FollowupQueue
    TurnRunner --> SessionEngine
    SessionEngine --> EventPump
    TurnRunner --> EventPump
    TurnRunner --> KernelRelease
    TurnRunner --> IdlePassivation
    IdlePassivation --> SupervisorDaemon
    KernelRelease --> SupervisorDaemon
```

Sources:
- `crates/pa-daemon/src/worker/turn.rs:14-139`
- `crates/pa-daemon/src/prompt_admission.rs:41-93`

---

## 7. Code Entities and Natural Language Mapping

Title: "Code Entity to Natural Language Mapping for Turn Execution"
```mermaid
graph LR
    NL_PromptAdmission["Prompt Admission (register/clear)"]
    NL_TurnExecution["Turn Execution (run / cancel / settle)"]
    NL_LaneQueues["Input Queues (steering vs follow-up)"]
    NL_AbortBoundary["Abort Boundaries (cancellation flags)"]
    NL_IdlePark["Idle Park / Passivation"]

    CE_TurnRunner["TurnRunner (crates/pa-daemon/src/worker/turn.rs)"]
    CE_SessionCore["SessionCore (crates/pa-daemon/src/worker/session_core.rs)"]
    CE_SessionEngine["AgentSessionEngine (crates/pa-daemon/src/agent_engine/session_engine_impl.rs)"]
    CE_PromptAdmissions["PromptAdmissionTable (crates/pa-daemon/src/prompt_admission.rs)"]
    CE_EventPump["EventPump (crates/pa-daemon/src/worker/turn.rs)"]

    NL_PromptAdmission --> CE_PromptAdmissions
    NL_TurnExecution --> CE_TurnRunner
    NL_TurnExecution --> CE_SessionEngine
    NL_LaneQueues --> CE_SessionCore
    NL_AbortBoundary --> CE_TurnRunner
    NL_IdlePark --> CE_TurnRunner

    CE_TurnRunner --> CE_SessionCore
    CE_TurnRunner --> CE_EventPump
    CE_SessionEngine --> CE_EventPump
```

Sources:
- `crates/pa-daemon/src/worker/turn.rs:14-34`
- `crates/pa-daemon/src/worker/session_core.rs:13-102`
- `crates/pa-daemon/src/agent_engine/session_engine_impl.rs:13-62`
- `crates/pa-daemon/src/prompt_admission.rs:41-93`

---

## 8. Summary of Key Functions and Traits

| Code Entity | Role | Relevant Functions |
|-------------|------|--------------------|
| `TurnRunner` [`crates/pa-daemon/src/worker/turn.rs:14-34`]() | Main loop that admits and runs queued prompts per turn, managing concurrency and passivation. | `run()`, `run_turn()`, `maybe_release_settled_child_kernel()` |
| `PromptAdmissionTable` [`crates/pa-daemon/src/prompt_admission.rs:41-44`]() | Registry for tracking and canceling prompt admissions keyed by session and admission ID. | `register()`, `rekey()`, `cancel_all_waiting()` |
| `SessionCore` [`crates/pa-daemon/src/worker/session_core.rs:13-102`]() | Protected session state containing queue lanes (`steering`, `follow_up`), lifecycle flags, and admit counters. | `has_ongoing_work()`, queue insert/dequeue |
| `SessionEngine` trait [`crates/pa-daemon/src/engine.rs:31-31`]() | Defines interface for running prompt turns, side questions, compactions, and releasing kernels. | `run_prompt()`, `release_settled_child_kernel()`, `can_passivate_worker()` |
| `EventPump` [`crates/pa-daemon/src/worker/turn.rs:22`]() | Broadcasts session events downstream after each turn or lifecycle event. | `subscribe()`, broadcast methods |

Sources:
- `crates/pa-daemon/src/worker/turn.rs:14-34`
- `crates/pa-daemon/src/prompt_admission.rs:41-93`
- `crates/pa-daemon/src/worker/session_core.rs:13-102`
- `crates/pa-daemon/src/engine.rs:31-31`

---

# Page: Session Engine (pa-core)

# Session Engine (pa-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-agent/src/agent.rs](crates/pa-agent/src/agent.rs)
- [crates/pa-agent/src/agent_loop/mod.rs](crates/pa-agent/src/agent_loop/mod.rs)
- [crates/pa-agent/src/agent_loop/response.rs](crates/pa-agent/src/agent_loop/response.rs)
- [crates/pa-agent/src/agent_loop/tool_call.rs](crates/pa-agent/src/agent_loop/tool_call.rs)
- [crates/pa-agent/src/agent_loop/tools.rs](crates/pa-agent/src/agent_loop/tools.rs)
- [crates/pa-agent/src/stream.rs](crates/pa-agent/src/stream.rs)
- [crates/pa-agent/src/types.rs](crates/pa-agent/src/types.rs)
- [crates/pa-agent/tests/agent_loop_scripted.rs](crates/pa-agent/tests/agent_loop_scripted.rs)
- [crates/pa-ai/src/providers/openai_codex_responses/mod.rs](crates/pa-ai/src/providers/openai_codex_responses/mod.rs)
- [crates/pa-ai/src/providers/openai_codex_responses/websocket.rs](crates/pa-ai/src/providers/openai_codex_responses/websocket.rs)
- [crates/pa-ai/src/providers/openai_completions/stream_drop.rs](crates/pa-ai/src/providers/openai_completions/stream_drop.rs)
- [crates/pa-ai/src/utils_inner/stream_failure.rs](crates/pa-ai/src/utils_inner/stream_failure.rs)
- [crates/pa-ai/src/utils_inner/stream_failure/tests.rs](crates/pa-ai/src/utils_inner/stream_failure/tests.rs)
- [crates/pa-cli/src/print_boundary/tests.rs](crates/pa-cli/src/print_boundary/tests.rs)
- [crates/pa-cli/src/print_goal.rs](crates/pa-cli/src/print_goal.rs)
- [crates/pa-cli/src/print_runtime.rs](crates/pa-cli/src/print_runtime.rs)
- [crates/pa-cli/src/print_runtime/faux.rs](crates/pa-cli/src/print_runtime/faux.rs)
- [crates/pa-cli/src/print_session_command.rs](crates/pa-cli/src/print_session_command.rs)
- [crates/pa-cli/tests/print_runtime_e2e.rs](crates/pa-cli/tests/print_runtime_e2e.rs)
- [crates/pa-core/src/session/manager/append.rs](crates/pa-core/src/session/manager/append.rs)
- [crates/pa-core/src/session/manager_ext.rs](crates/pa-core/src/session/manager_ext.rs)
- [crates/pa-core/src/session/mod.rs](crates/pa-core/src/session/mod.rs)
- [crates/pa-core/src/session_engine/auto_retry.rs](crates/pa-core/src/session_engine/auto_retry.rs)
- [crates/pa-core/src/session_engine/auto_retry/tests.rs](crates/pa-core/src/session_engine/auto_retry/tests.rs)
- [crates/pa-core/src/session_engine/engine.rs](crates/pa-core/src/session_engine/engine.rs)
- [crates/pa-core/src/session_engine/engine/tests.rs](crates/pa-core/src/session_engine/engine/tests.rs)
- [crates/pa-core/src/session_engine/ipython_state.rs](crates/pa-core/src/session_engine/ipython_state.rs)
- [crates/pa-core/src/session_engine/mod.rs](crates/pa-core/src/session_engine/mod.rs)
- [crates/pa-core/src/session_engine/provider_adapter.rs](crates/pa-core/src/session_engine/provider_adapter.rs)
- [crates/pa-core/src/session_engine/provider_retry.rs](crates/pa-core/src/session_engine/provider_retry.rs)
- [crates/pa-core/src/session_engine/session_events.rs](crates/pa-core/src/session_engine/session_events.rs)
- [crates/pa-core/src/session_engine/side_question.rs](crates/pa-core/src/session_engine/side_question.rs)
- [crates/pa-core/src/session_engine/telemetry.rs](crates/pa-core/src/session_engine/telemetry.rs)
- [crates/pa-core/src/session_engine/tests.rs](crates/pa-core/src/session_engine/tests.rs)
- [crates/pa-core/tests/abort_kernel_cell.rs](crates/pa-core/tests/abort_kernel_cell.rs)
- [crates/pa-core/tests/turn_boundary_kernel.rs](crates/pa-core/tests/turn_boundary_kernel.rs)
- [crates/pa-daemon/src/agent_engine.rs](crates/pa-daemon/src/agent_engine.rs)
- [crates/pa-daemon/src/agent_engine/lifecycle.rs](crates/pa-daemon/src/agent_engine/lifecycle.rs)
- [crates/pa-tui/src/tree_display.rs](crates/pa-tui/src/tree_display.rs)

</details>





The `SessionEngine` (defined by the `SessionEngine` trait) and its core abstractions, such as `AgentSession` (`[crates/pa-core/src/session_engine/mod.rs:122-125]()`) and `SessionEngineConfig` (`[crates/pa-core/src/session_engine/engine.rs:25-112]()`), manage the lifecycle, system prompt assembly, message construction, runtime wiring, model resolution, error handling, and telemetry integration for prime-agent sessions. It acts as the central logic coordinator between the agent loop (`pa-agent`) and persistence (`SessionManager`).

This is a parent page providing a high-level overview. For deep technical specifics, refer to the child pages:
- [Prompts and the Continual Harness](#2.3.1)
- [Compaction and Context Management](#2.3.2)

## System Prompt Assembly

The session engine constructs the system prompt dynamically by layering static instructions (like core guidelines) with session-specific context, tool availability, and user-defined configurations (`[crates/pa-core/src/session_engine/engine.rs:147-153]()`). 

Prompt construction divides content into cache-stable static prefixes and session-dependent dynamic tails. This optimization maximizes provider-side prompt caching across turns and sessions.

For detailed information on prompt layering, prompt guards, and refinement loops, see [Prompts and the Continual Harness](#2.3.1).

Sources:
- `[crates/pa-core/src/session_engine/engine.rs:147-153]()`

## Message Construction and Turn Execution

The engine oversees turn admission, managing whether incoming user prompts, images, or custom messages are processed immediately or routed into steering and follow-up queues (`[crates/pa-core/src/session_engine/mod.rs:67-95]()`). It controls message normalization and history integration before dispatching to the underlying `Agent` loop (`[crates/pa-agent/src/agent.rs:1-4]()`).

### Turn Execution Flow

```mermaid
graph TD
    subgraph "Session Engine Space"
        A["Prompt Request"] --> B{"Is Session Busy?"}
        B -- "Yes" --> C["Queue Prompt (Steering/FollowUp Lane)"]
        B -- "No" --> D["Process & Normalize Prompt"]
        D --> E["Construct LLM Messages"]
    end
    subgraph "Agent Loop Space"
        E --> F["Call LLM Provider"]
        F --> G["Stream Response"]
        G --> H{"Tool Calls?"}
        H -- "Yes" --> I["Execute Tools (e.g. python_repl, bash)"]
        I --> F
        H -- "No" --> J["Update Agent State"]
    end
    J --> K["Emit Session & Telemetry Events"]
    C --> K
```
Sources:
- `[crates/pa-core/src/session_engine/mod.rs:67-95]()`
- `[crates/pa-agent/src/agent.rs:1-4]()`

## Runtime Wiring and Model Resolution

Configuring a session requires assembling tools, models, thinking levels, execution modes, and telemetry hooks through `SessionEngineConfig` (`[crates/pa-core/src/session_engine/engine.rs:25-112]()`). The engine resolves models against available providers, sets up image-model routers, and configures compaction parameters.

Dynamic model switching and fallback logic ensure that sessions gracefully handle unavailable models or transition securely when handling multimodal inputs (e.g., routing image-heavy turns to dedicated vision models).

Sources:
- `[crates/pa-core/src/session_engine/engine.rs:25-112]()`

## Retries, Error Classification, and Goal Management

To maintain robustness during long-running agent flows, the session engine incorporates automated error classification, provider retry adapters, and goal boundary management. When transient errors or stalled outputs occur, the engine cleans up corrupt trailing states (such as dropping failed assistant messages or handling goal continuation caps) to keep the turn history clean (`[crates/pa-cli/tests/print_runtime_e2e.rs:159-184]()`).

Sources:
- `[crates/pa-cli/tests/print_runtime_e2e.rs:159-184]()`

## Telemetry Hooks

The session engine integrates optional telemetry layers (`[crates/pa-core/src/session_engine/engine.rs:69-71]()`) to track execution metrics, latency profiles, and skill utilization (`[crates/pa-core/src/session_engine/mod.rs:153-158]()`). Telemetry wiring is instantiated at the root session level to report usage stats safely without leaking into subagent execution trees.

Sources:
- `[crates/pa-core/src/session_engine/engine.rs:69-71]()`
- `[crates/pa-core/src/session_engine/mod.rs:153-158]()`

## Compaction and Context Management

As sessions grow, the session engine monitors context window usage against threshold limits, triggering automatic or overflow compactions. Summarization arms condense historical transcripts while preserving critical instructions, semantic edges, and window caches.

For comprehensive details on compaction algorithms, branch summarization, and side questions, see [Compaction and Context Management](#2.3.2).

Sources:
- `[crates/pa-core/src/session_engine/engine.rs:25-112]()`

---

# Page: Prompts and the Continual Harness

# Prompts and the Continual Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/side-call-errors.md](.changes/side-call-errors.md)
- [crates/pa-cli/Cargo.toml](crates/pa-cli/Cargo.toml)
- [crates/pa-core/src/models/resolver.rs](crates/pa-core/src/models/resolver.rs)
- [crates/pa-core/src/packages/manager.rs](crates/pa-core/src/packages/manager.rs)
- [crates/pa-core/src/packages/resolve/auto.rs](crates/pa-core/src/packages/resolve/auto.rs)
- [crates/pa-core/src/packages/resolve/tests.rs](crates/pa-core/src/packages/resolve/tests.rs)
- [crates/pa-core/src/prompts/layers.rs](crates/pa-core/src/prompts/layers.rs)
- [crates/pa-core/src/prompts/layers/bash-over-subprocess.md](crates/pa-core/src/prompts/layers/bash-over-subprocess.md)
- [crates/pa-core/src/prompts/layers/core.md](crates/pa-core/src/prompts/layers/core.md)
- [crates/pa-core/src/prompts/layers/model_prompts.toml](crates/pa-core/src/prompts/layers/model_prompts.toml)
- [crates/pa-core/src/prompts/mod.rs](crates/pa-core/src/prompts/mod.rs)
- [crates/pa-core/src/prompts/model_prompts.rs](crates/pa-core/src/prompts/model_prompts.rs)
- [crates/pa-core/src/refinement/executor.rs](crates/pa-core/src/refinement/executor.rs)
- [crates/pa-core/src/refinement/mod.rs](crates/pa-core/src/refinement/mod.rs)
- [crates/pa-core/src/refinement/planner.rs](crates/pa-core/src/refinement/planner.rs)
- [crates/pa-core/src/refinement/ranking.rs](crates/pa-core/src/refinement/ranking.rs)
- [crates/pa-core/src/session_engine/goal_boundary.rs](crates/pa-core/src/session_engine/goal_boundary.rs)
- [crates/pa-core/src/session_engine/goal_driver.rs](crates/pa-core/src/session_engine/goal_driver.rs)
- [crates/pa-core/src/session_engine/goal_driver/progress.rs](crates/pa-core/src/session_engine/goal_driver/progress.rs)
- [crates/pa-core/src/session_engine/goal_driver/tests.rs](crates/pa-core/src/session_engine/goal_driver/tests.rs)
- [crates/pa-core/src/session_engine/wiring.rs](crates/pa-core/src/session_engine/wiring.rs)
- [crates/pa-daemon/src/worker/tests/abort_boundary_tests.rs](crates/pa-daemon/src/worker/tests/abort_boundary_tests.rs)
- [crates/pa-daemon/tests/registration_refusal_heal_e2e.rs](crates/pa-daemon/tests/registration_refusal_heal_e2e.rs)
- [crates/pa-tui/src/custom_message/injected_prompt.rs](crates/pa-tui/src/custom_message/injected_prompt.rs)
- [scripts/check_refine_errors.py](scripts/check_refine_errors.py)
- [scripts/ci_test_shard.py](scripts/ci_test_shard.py)
- [scripts/ci_test_shard_summary.py](scripts/ci_test_shard_summary.py)
- [scripts/test_ci_test_shard.py](scripts/test_ci_test_shard.py)

</details>



This page details how Prime Agent constructs and manages prompts, focusing on the layering of prompt instructions, the "Continual Harness" for persistent knowledge, and the mechanisms for autonomous operation and refinement. It covers the various components involved in prompt generation, the role of prompt guards, the `/refine` refinement system, and the goal-driven autonomous mode.

## Prompt Layering

Prime Agent employs a layered approach to prompt construction, ensuring that agents receive a comprehensive set of instructions, context, and tools. This layering allows for a flexible and extensible system where core rules, usage guidelines, and model-specific instructions are combined.

The primary prompt layers are:

1. **Core Instructions (`core.md`)**: These provide fundamental rules and tool definitions that apply to all agents. They define the basic capabilities of the `ipython` REPL, including `bash()`, `edit.run()`, `attach_image()`, and subagent management tools like `rlm.spawn()`, `rlm.list_subagents()`, and `agent_message.send()` [crates/pa-core/src/prompts/layers/core.md:1-73]().
2. **Usage Guidelines (`usage.md`)**: This layer contains mandatory rules and best practices for agent behavior, such as memory management, goal completion, shell command execution, file editing, and multi-agent coordination.
3. **Model-Specific Prompts (`model_prompts.toml`)**: This layer allows for tailoring prompts to specific LLM models via TOML rule maps matching model selectors against markdown files [crates/pa-core/src/prompts/model_prompts.rs:1-50](). For example, rules map `glm-5.3*` selectors to `bash-over-subprocess.md` [crates/pa-core/src/prompts/layers/model_prompts.toml:1-9]().

### Prompt Guards

Prompt guards enforce boundaries and validate inputs or features across the prompt and runtime layers. For instance, the factory feature is protected by an explicit opt-in gate implemented via `factory_enabled()` [crates/pa-core/src/refinement/mod.rs:155-167](), which inspects `settings.json` [crates/pa-core/src/refinement/mod.rs:136-140]() and raises a strict refusal message [crates/pa-core/src/refinement/mod.rs:146]() if the factory is disabled.

Sources:
- [crates/pa-core/src/prompts/layers/core.md:1-73]()
- [crates/pa-core/src/prompts/model_prompts.rs:1-50]()
- [crates/pa-core/src/prompts/layers/model_prompts.toml:1-9]()
- [crates/pa-core/src/refinement/mod.rs:136-167]()

## The Continual Harness

The "Continual Harness" refers to the persistent state and knowledge base that Prime Agent maintains across turns and sessions. This includes memories, skills, prompt notes, subagent specs, and factory workflows that can be refined and updated over time.

The harness state is structured around `HarnessEntry` items and `HarnessRefinementEvent` audit logs [crates/pa-core/src/refinement/mod.rs:49-82](). Entries are categorized by `RefinementKind` (Prompt, Memory, Skill, Subagent, Factory) [crates/pa-core/src/refinement/mod.rs:21-30]() and scoped as either local or global [crates/pa-core/src/refinement/mod.rs:41-44]().

### Diagram: Continual Harness State Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentSession["AgentSession"] --> LoadHarness["Load Harness State"]
        LoadHarness --> LocalDir["Local Harness State Dir"]
        LoadHarness --> GlobalDir["Global Harness State Dir"]
        LocalDir --> LocalState["HarnessState (Local)"]
        GlobalDir --> GlobalState["HarnessState (Global)"]
        LocalState --> Merge["Merge Harness States"]
        GlobalState --> Merge
        Merge --> Combined["Combined HarnessState"]
        Combined --> PromptBuilder["Prompt Builder"]
        PromptBuilder --> LLM["System Prompt to LLM"]
    end

    subgraph "Code Entity Space"
        LoadHarness --> load_harness_state["pa_core::refinement::load_harness_state()"]
        LocalDir --> get_local_harness_state_dir["pa_core::refinement::get_local_harness_state_dir()"]
        GlobalDir --> get_global_harness_state_dir["pa_core::refinement::get_global_harness_state_dir()"]
        Merge --> merge_harness_states["pa_core::refinement::merge_harness_states()"]
        PromptBuilder --> AgentSessionPrompt["pa_core::session_engine::AgentSession"]
    end
```
Title: Continual Harness State Flow

Sources:
- [crates/pa-core/src/refinement/mod.rs:1-189]()

## `/refine` Refinement System

The `/refine` system enables agents and users to introspect session transcripts and update the continual harness. It provides robust error classification — distinguishing output token limit exhaustion from provider errors or malformed JSON payloads [scripts/check_refine_errors.py:39-62]().

**Refinement Execution Steps:**
1. **Trigger**: Activated via user command `/refine`, programmatic agent tool calls (`refine.run()`), or automatic review triggers.
2. **Planning**: The refinement planner queries the refiner model using session context and existing harness entries to formulate a `RefinementProposal` [crates/pa-core/src/refinement/executor.rs:24-29]().
3. **Execution**: Edits are applied to the `HarnessState`.
4. **Ranking & Persistence**: Changes are ranked, persisted to disk, and outcome/notice messages are dispatched.

### Diagram: Refinement System Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User /refine or Agent refine.run()"] --> TriggerCheck["Refinement Triggered"]
        TriggerCheck --> CollectContext["Collect Session Context & HarnessState"]
        CollectContext --> Planner["Refinement Planner (LLM)"]
        Planner --> Executor["Refinement Executor"]
        Executor --> UpdateState["Update HarnessState"]
        UpdateState --> Persist["Persist to JSONL/JSON"]
        Persist --> OutcomeMsg["Create Refinement Outcome Message"]
        OutcomeMsg --> NoticeMsg["Send Refinement Notice to Agent"]
    end

    subgraph "Code Entity Space"
        TriggerCheck --> refine_mod["pa_core::session_engine::refine"]
        Planner --> plan_refinement["pa_core::refinement::executor::plan_refinement()"]
        Executor --> apply_refinement_plan["pa_core::refinement::executor::apply_refinement_plan()"]
        UpdateState --> try_update_harness_state["pa_core::refinement::try_update_harness_state()"]
        OutcomeMsg --> create_refinement_outcome_message["pa_core::session_engine::refine::create_refinement_outcome_message()"]
        NoticeMsg --> create_refinement_notice_message["pa_core::session_engine::refine::create_refinement_notice_message()"]
    end
```
Title: Refinement System Data Flow

Sources:
- [crates/pa-core/src/refinement/executor.rs:24-29]()
- [scripts/check_refine_errors.py:39-62]()

## Goal Driver and Boundaries

The `GoalDriver` manages objectives and tracks progress across assistant turns. 

* **Seeding**: Depth-0 callers can initialize an objective via `seed_initial_goal()`, queueing continuation context [crates/pa-core/src/session_engine/goal_boundary.rs:33-51]().
* **Usage Accounting**: Token usage is recorded via `record_goal_usage()`. If budget limits are crossed, status updates to `BudgetLimited` [crates/pa-core/src/session_engine/goal_boundary.rs:55-69]().
* **Budget Steering**: When limited, `goal_budget_limit_steer()` injects wrap-up instructions to guide the agent [crates/pa-core/src/session_engine/goal_boundary.rs:73-84]().
* **Continuations & Errors**: `mint_goal_continuation()` generates sequential progress prompts, while terminal errors invoke `fail_goal_for_terminal_error()` [crates/pa-core/src/session_engine/goal_boundary.rs:122-167]().

Sources:
- [crates/pa-core/src/session_engine/goal_boundary.rs:33-167]()

## Autonomous Mode

Prime Agent supports headless autonomous execution via the print runtime and goal drivers (`pa-cli`), allowing agents to execute multi-turn tasks without interactive TUI prompts.

* **Headless Execution**: The print runtime processes goals, streams standard events in JSON mode, and enforces turn constraints [crates/pa-cli/tests/print_runtime_e2e.rs:56-90]().
* **Goal Caps**: When consecutive turns make no progress or exhaust token limits, the goal runtime reports the reason and exits cleanly while preserving session state on disk for later resumption [crates/pa-cli/tests/print_runtime_e2e.rs:159-184]().

Sources:
- [crates/pa-cli/tests/print_runtime_e2e.rs:56-184]()

---

# Page: Compaction and Context Management

# Compaction and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-core/src/session/manager/queries.rs](crates/pa-core/src/session/manager/queries.rs)
- [crates/pa-core/src/session_engine/branch_summarization.rs](crates/pa-core/src/session_engine/branch_summarization.rs)
- [crates/pa-core/src/session_engine/compact_session.rs](crates/pa-core/src/session_engine/compact_session.rs)
- [crates/pa-core/src/session_engine/compact_session/tests.rs](crates/pa-core/src/session_engine/compact_session/tests.rs)
- [crates/pa-core/src/session_engine/compact_session/tests/execute_compaction.rs](crates/pa-core/src/session_engine/compact_session/tests/execute_compaction.rs)
- [crates/pa-core/src/session_engine/compaction.rs](crates/pa-core/src/session_engine/compaction.rs)
- [crates/pa-core/src/session_engine/compaction_arms.rs](crates/pa-core/src/session_engine/compaction_arms.rs)
- [crates/pa-core/src/session_engine/compaction_exec.rs](crates/pa-core/src/session_engine/compaction_exec.rs)
- [crates/pa-core/src/session_engine/compaction_outcome_tests.rs](crates/pa-core/src/session_engine/compaction_outcome_tests.rs)
- [crates/pa-core/src/session_engine/compaction_threshold_tests.rs](crates/pa-core/src/session_engine/compaction_threshold_tests.rs)
- [crates/pa-core/src/session_engine/compaction_unblocked_tests.rs](crates/pa-core/src/session_engine/compaction_unblocked_tests.rs)
- [crates/pa-core/src/session_engine/messages.rs](crates/pa-core/src/session_engine/messages.rs)
- [crates/pa-core/src/session_engine/refine.rs](crates/pa-core/src/session_engine/refine.rs)
- [crates/pa-core/src/session_engine/semantic_edges.rs](crates/pa-core/src/session_engine/semantic_edges.rs)
- [crates/pa-core/src/session_engine/semantic_edges/tests.rs](crates/pa-core/src/session_engine/semantic_edges/tests.rs)
- [crates/pa-core/tests/compaction_transport.rs](crates/pa-core/tests/compaction_transport.rs)
- [crates/pa-daemon/src/agent_engine/tests/goal.rs](crates/pa-daemon/src/agent_engine/tests/goal.rs)
- [crates/pa-daemon/src/overflow_compaction.rs](crates/pa-daemon/src/overflow_compaction.rs)
- [crates/pa-daemon/tests/compaction_outcome_e2e.rs](crates/pa-daemon/tests/compaction_outcome_e2e.rs)
- [crates/pa-daemon/tests/rlm_children_delete_e2e.rs](crates/pa-daemon/tests/rlm_children_delete_e2e.rs)
- [crates/pa-types/src/ai/mod.rs](crates/pa-types/src/ai/mod.rs)
- [crates/pa-types/src/ai/thinking_levels.rs](crates/pa-types/src/ai/thinking_levels.rs)
- [scripts/check_refine_request_headers.py](scripts/check_refine_request_headers.py)

</details>



This leaf page details the context management system in Prime Agent, which handles long-running sessions exceeding Large Language Model (LLM) context windows. It covers auto-compaction trigger logic, the cut-point and split-turn algorithms, manual `/compact` execution, branch summarization, the `CompactionEntry` data structure, harness digests, semantic edges, and side questions (`/btw`).

## Overview and Scope

Prime Agent uses multiple complementary mechanisms to manage context windows, preserve vital state across summarization boundaries, and enable rapid tree navigation and temporary side threads.

| Mechanism | Trigger / Entry Point | Purpose |
|:---|:---|:---|
| **Auto-Compaction** | Context exceeds `contextWindow - reserveTokens` threshold during `agentLoop`. | Summarizes older conversation history into a compact narrative while keeping recent turns intact. |
| **Manual Compaction** | User command `/compact [instructions]`. | Forcibly triggers history summarization, accepting custom prompt instructions to focus preservation. |
| **Branch Summarization** | Tree navigation via `/tree` or branching APIs. | Summarizes abandoned branch history when switching session paths, ensuring context isn't lost. |
| **Side Questions (`/btw`)** | User invocation of `/btw` in the TUI (`startSideQuestion`). | Clones current conversation state into a transient thread to answer questions without mutating main session history. |

Sources: [crates/pa-core/src/session_engine/mod.rs:10-11](), [crates/pa-core/src/session_engine/branch_summarization.rs:1-1](), [crates/pa-core/src/session_engine/side_question.rs:1-1]()

---

## Auto-Compaction Threshold Logic and Cut-Point Algorithm

Auto-compaction evaluates context size at turn boundaries via `AgentSession::auto_compaction_due` [crates/pa-core/src/session_engine/compaction_arms.rs:26-47](). When the active token count breaches the calculated threshold using `compaction::compaction_threshold` [crates/pa-core/src/session_engine/compaction.rs:160-170](), the session invokes the compaction pipeline.

### Threshold Evaluation and Cut-Point Selection
- **Trigger Check**: `AgentSession::auto_compaction_due` converts session messages and evaluates `compaction::threshold_compaction_due` against the model's `contextWindow` and `request_output_budget` [crates/pa-core/src/session_engine/compaction_arms.rs:26-47]().
- **Cut Point Resolution**: `prepare_attempt` acquires session locks, inspecting retained entries via `SessionManager::retained_entries` to locate the message boundary (`first_kept_entry`) separating historical messages from active messages [crates/pa-core/src/session_engine/compact_session.rs:149-157]().
- **Safety Filtration**: `message_from_entry` filters out `ToolResult` blocks and raw harness state elements from summarizer input [crates/pa-core/src/session_engine/compact_session.rs:65-97]().

Title: "Bridge: Natural Language Space to Code Entity Space - Auto-Compaction Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space: Session Turn Boundary"
        NL1["Turn ends or token limit approached"] --> NL2["Check if session context is overweight"]
    end

    subgraph "Code Entity Space: pa-core/src/session_engine"
        NL2 --> ACD["AgentSession::auto_compaction_due()"]
        ACD --> TCD["compaction::threshold_compaction_due()"]
        TCD --> CT["compaction::compaction_threshold()"]
        CT --> PA["compact_session::prepare_attempt()"]
        PA --> FCP["compaction::find_cut_point()"]
    end

    Sources: [crates/pa-core/src/session_engine/compaction_arms.rs:26-47](), [crates/pa-core/src/session_engine/compaction.rs:160-170](), [crates/pa-core/src/session_engine/compact_session.rs:65-157]()
```

Sources: [crates/pa-core/src/session_engine/compaction_arms.rs:26-47](), [crates/pa-core/src/session_engine/compaction.rs:160-170](), [crates/pa-core/src/session_engine/compact_session.rs:65-157]()

---

## Summarization Execution and File Tracking

The compaction execution layer (`compaction_exec.rs`) compiles conversation slices and invokes model completions via `pa-ai`.

### Summarizer Request Assembly and Delivery
- **Prompt Construction**: `build_summarization_request` combines conversation chunks, previous summaries, recent state anchors, and custom instructions into a structured prompt [crates/pa-core/src/session_engine/compaction_exec.rs:44-79]().
- **Model Call Execution**: `complete_summary_call` dispatches requests through `pa_ai::complete_simple`, returning a `SummarySlice` containing usage stats, summary text, and truncation flags [crates/pa-core/src/session_engine/compaction_exec.rs:143-161]().
- **Outcome Persistence**: The run produces a `CompactRun` struct containing the result, duration, and optional kernel state updates (`ipython_state`) [crates/pa-core/src/session_engine/compact_session.rs:108-118]().

Title: "Bridge: Natural Language Space to Code Entity Space - Summarization & LLM Facade"
```mermaid
graph TD
    subgraph "Natural Language Space: Summarizing History"
        NLS1["Format historical blocks into prompt"] --> NLS2["Stream deltas or request complete summary"]
    end

    subgraph "Code Entity Space: pa-core/src/session_engine"
        NLS2 --> BSR["compaction_exec::build_summarization_request()"]
        BSR --> CSC["compaction_exec::complete_summary_call()"]
        CSC --> SS["compaction_exec::SummarySlice"]
        SS --> CR["compact_session::CompactRun"]
    end

    subgraph "Code Entity Space: pa-ai"
        CSC --> AI["pa_ai::complete_simple()"]
    end

    Sources: [crates/pa-core/src/session_engine/compaction_exec.rs:44-79](), [crates/pa-core/src/session_engine/compaction_exec.rs:143-161](), [crates/pa-core/src/session_engine/compact_session.rs:108-118]()
```

Sources: [crates/pa-core/src/session_engine/compaction_exec.rs:44-79](), [crates/pa-core/src/session_engine/compaction_exec.rs:143-161](), [crates/pa-core/src/session_engine/compact_session.rs:108-118]()

---

## CompactionEntry Format and Outcomes

Compaction entries and auxiliary failure notices are persisted directly in the JSONL session stream via `SessionManager` [crates/pa-core/src/session/manager/mod.rs:1-1]().

### Unsuccessful Compactions and Disclosure Rows
When a compaction run fails or is skipped, `create_compaction_outcome_message` generates a durable user-facing disclosure row (`compaction_outcome`) with reason tags (e.g. `threshold`, `overflow`, `requested`) and outcome states (`skipped`, `cancelled`, `failed`) [crates/pa-core/src/session_engine/messages.rs:54-96](), [crates/pa-core/src/session_engine/messages.rs:152-162](). `convert_to_llm` explicitly drops these records so they never bloat or contaminate the model's context window [crates/pa-core/src/session_engine/messages.rs:149-152]().

Sources: [crates/pa-core/src/session_engine/messages.rs:54-96](), [crates/pa-core/src/session_engine/messages.rs:149-162]()

---

## Branch Summarization

When navigating away from an active branch (e.g., via `/tree`), branch summarization preserves the abandoned path's context [crates/pa-core/src/session_engine/branch_summarization.rs:1-12]().

### Implementation Mechanics
- **Path Collection**: `collect_entries_for_branch_summary` traverses entry trees to find the common ancestor between the old leaf and the target branch point [crates/pa-core/src/session_engine/branch_summarization.rs:66-102]().
- **Entry Preparation**: `prepare_branch_entries` aggregates cumulative file operations (`FileOperations`) and structures messages under a token budget [crates/pa-core/src/session_engine/branch_summarization.rs:152-178]().

Title: "Branch Summarization Pipeline"
```mermaid
graph TD
    subgraph "crates/pa-core/src/session_engine/branch_summarization"
        CEF["collect_entries_for_branch_summary()"] --> PBE["prepare_branch_entries()"]
        PBE --> GME["get_message_from_entry()"]
        GME --> SER["serialize_conversation()"]
        SER --> CMP["complete_summary_call()"]
    end

    Sources: [crates/pa-core/src/session_engine/branch_summarization.rs:66-178]()
```

Sources: [crates/pa-core/src/session_engine/branch_summarization.rs:1-178]()

---

## Semantic Edges

Semantic edges provide a durable, append-only log of model-request events for each session, threading them onto the wire and through child spawns [crates/pa-core/src/session_engine/semantic_edges.rs:1-19]().

### Ledger Structure and Events
The `SemanticEdgeLedgerEvent` enum defines structured telemetry events including `SessionRegistered`, `RequestStarted`, `RequestFinished`, `RequestFailed`, `CompactionBegun`, `CompactionFinished`, `ChildReturned`, and `ChildCancelled` [crates/pa-core/src/session_engine/semantic_edges.rs:78-131](). 
- **Ledger Path Resolution**: `semantic_edge_ledger_path` determines the storage location inside the RLM or session artifact directories for `semantic-edges.jsonl` [crates/pa-core/src/session_engine/semantic_edges.rs:139-146]().
- **Wire Headers**: `model_request_headers` injects `X-ACP-Model-Request-ID` and `Idempotency-Key` headers into outgoing requests [crates/pa-core/src/session_engine/semantic_edges.rs:167-175]().

Title: "Semantic Edge Ledger Flow"
```mermaid
graph TD
    subgraph "crates/pa-core/src/session_engine/semantic_edges"
        SER["SemanticEdgeRecorder::open()"] --> SEPA["semantic_edge_ledger_path()"]
        SEPA --> RE["ledger::read_events()"]
        RE --> LGR["SemanticEdgeLedgerEvent"]
        LGR --> MRH["model_request_headers()"]
    end

    Sources: [crates/pa-core/src/session_engine/semantic_edges.rs:78-175]()
```

Sources: [crates/pa-core/src/session_engine/semantic_edges.rs:1-175]()

---

## Session Window Caching

The session window cache provides disposable, generation-certified snapshots of session windows to optimize performance and reduce redundant file reads [crates/pa-core/src/session/window_cache.rs:1-1]().

### Cache Structure and Operations
- **Snapshot Representation**: The `Snapshot` struct preserves metadata (`version`, `generation`, `header`, `start`, `leaf`, `thinking`, `model`) [crates/pa-core/src/session/window_cache.rs:65-96]().
- **Generation Tracking**: The `Generation` struct validates file metadata freshness (length, device, inode, modification times) [crates/pa-core/src/session/window_cache.rs:11-19]().
- **Atomic Persistence**: The `save` function writes snapshots to temporary files before atomically renaming them to `.window-cache.json` sidecar paths [crates/pa-core/src/session/window_cache.rs:139-156]().

Title: "Session Window Cache Flow"
```mermaid
graph TD
    subgraph "crates/pa-core/src/session/window_cache"
        LS["load()"] --> LM["live_snapshots() (in-memory)"]
        LM -- "Cache Hit" --> V["Validate Snapshot generation"]
        LM -- "Cache Miss" --> RFS["Read from .window-cache.json"]
        RFS --> V
        V -- "Valid" --> RT["Return Snapshot"]
        V -- "Invalid" --> RN["Remove from cache, return None"]

        SV["save()"] --> TW["Write to .window-cache-{uuid}.tmp"]
        TW --> FL["Flush file"]
        FL --> RNM["Rename to .window-cache.json"]
    end

    Sources: [crates/pa-core/src/session/window_cache.rs:11-156]()
```

Sources: [crates/pa-core/src/session/window_cache.rs:1-181]()

---

# Page: IPython Kernel and Python Runtime

# IPython Kernel and Python Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/bash-yield-1s.md](.changes/bash-yield-1s.md)
- [crates/pa-core/examples/kernel_bench.rs](crates/pa-core/examples/kernel_bench.rs)
- [crates/pa-core/src/kernel/bootstrap/dir_lock.rs](crates/pa-core/src/kernel/bootstrap/dir_lock.rs)
- [crates/pa-core/src/kernel/bootstrap/mod.rs](crates/pa-core/src/kernel/bootstrap/mod.rs)
- [crates/pa-core/src/kernel/bootstrap/runtime_code.rs](crates/pa-core/src/kernel/bootstrap/runtime_code.rs)
- [crates/pa-core/src/kernel/bootstrap/venv.rs](crates/pa-core/src/kernel/bootstrap/venv.rs)
- [crates/pa-core/src/kernel/bootstrap/venv/probe.rs](crates/pa-core/src/kernel/bootstrap/venv/probe.rs)
- [crates/pa-core/src/kernel/bootstrap/venv/runtime_source.rs](crates/pa-core/src/kernel/bootstrap/venv/runtime_source.rs)
- [crates/pa-core/src/kernel/bootstrap/venv/tests.rs](crates/pa-core/src/kernel/bootstrap/venv/tests.rs)
- [crates/pa-core/src/kernel/manager/events.rs](crates/pa-core/src/kernel/manager/events.rs)
- [crates/pa-core/src/kernel/manager/execution.rs](crates/pa-core/src/kernel/manager/execution.rs)
- [crates/pa-core/src/kernel/manager/mod.rs](crates/pa-core/src/kernel/manager/mod.rs)
- [crates/pa-core/src/kernel/manager/requests.rs](crates/pa-core/src/kernel/manager/requests.rs)
- [crates/pa-core/src/kernel/manager/teardown.rs](crates/pa-core/src/kernel/manager/teardown.rs)
- [crates/pa-core/src/kernel/provisioner.rs](crates/pa-core/src/kernel/provisioner.rs)
- [crates/pa-core/src/kernel/shared.rs](crates/pa-core/src/kernel/shared.rs)
- [crates/pa-core/src/prompts/layers/usage.md](crates/pa-core/src/prompts/layers/usage.md)
- [crates/pa-core/src/prompts/system_prompt.rs](crates/pa-core/src/prompts/system_prompt.rs)
- [crates/pa-core/src/session_engine/runtime_wiring.rs](crates/pa-core/src/session_engine/runtime_wiring.rs)
- [crates/pa-core/src/settings/load.rs](crates/pa-core/src/settings/load.rs)
- [crates/pa-core/src/settings/manager.rs](crates/pa-core/src/settings/manager.rs)
- [crates/pa-core/src/settings/types.rs](crates/pa-core/src/settings/types.rs)
- [crates/pa-core/tests/kernel_capture_freshness.rs](crates/pa-core/tests/kernel_capture_freshness.rs)
- [crates/pa-core/tests/kernel_cell_watchdog.rs](crates/pa-core/tests/kernel_cell_watchdog.rs)
- [crates/pa-core/tests/kernel_startup_join.rs](crates/pa-core/tests/kernel_startup_join.rs)
- [crates/pa-core/tests/kernel_startup_memo.rs](crates/pa-core/tests/kernel_startup_memo.rs)
- [crates/pa-core/tests/kernel_stop_revive.rs](crates/pa-core/tests/kernel_stop_revive.rs)
- [crates/pa-core/tests/prompt_guards.rs](crates/pa-core/tests/prompt_guards.rs)
- [crates/pa-daemon/tests/autobg_headless_e2e.rs](crates/pa-daemon/tests/autobg_headless_e2e.rs)
- [prime-agent-runtime/src/rlm/bash.py](prime-agent-runtime/src/rlm/bash.py)
- [prime-agent-runtime/src/rlm/repl.md](prime-agent-runtime/src/rlm/repl.md)
- [prime-agent-runtime/src/rlm/repl.py](prime-agent-runtime/src/rlm/repl.py)
- [prime-agent-runtime/test/test_bash.py](prime-agent-runtime/test/test_bash.py)
- [prime-agent-runtime/test/test_repl.py](prime-agent-runtime/test/test_repl.py)

</details>



## Purpose and Scope
The Prime Agent execution environment centers around a persistent **IPython kernel** running `python -m rlm.repl`, which acts as the long-lived runtime for agent reasoning, tool orchestration, and state management [crates/pa-core/src/kernel/manager/mod.rs:1-4](). Unlike stateless execution models, Prime Agent maintains a persistent Python process that survives conversation turns and context compaction events. This page details the kernel manager, provisioner, virtual environment bootstrap, process execution lifecycle, orphan journaling, state snapshot/resume, and the `prime-agent-runtime` `rlm.repl` and `bash` communication protocol.

---

## Kernel Manager and Execution Lifecycle

The `ReplKernelManager` in `pa-core` manages the IPython kernel process lifecycle, protocol communication, and process health [crates/pa-core/src/kernel/manager/mod.rs:1-4](). It handles spawning, input/output event loops, cell execution, timeouts, and graceful or forced teardown.

### Communication Flow and Protocol V3
The host communicates with the kernel using a newline-delimited JSON protocol (`PROTOCOL_VERSION = 3`) over standard I/O streams [prime-agent-runtime/src/rlm/repl.py:1-38]():
*   **Requests**: Sent to the kernel via `stdin` using `write_line` [crates/pa-core/src/kernel/manager/execution.rs:15-32]().
*   **Events**: Received from the kernel via `stdout` [prime-agent-runtime/src/rlm/repl.md:12-14]().
*   **Streams**: Python-level `stdout`/`stderr` writes are captured, chunked, and emitted as events. Raw file descriptor writes (e.g., C extensions or subprocesses) are intercepted and shipped as events with a `null` ID [prime-agent-runtime/src/rlm/repl.md:15-20]().
*   **Host Requests**: The kernel invokes host capabilities asynchronously using `host_request` frames [prime-agent-runtime/src/rlm/repl.md:68-72]().

### Interrupt and Busy Handling
When a cell needs to be aborted or interrupted, `ReplKernelManager` or its inner loop sends an `interrupt` request [crates/pa-core/src/kernel/manager/execution.rs:34-40](). If the kernel remains busy after an interrupt, the manager waits within a bounded window (`KERNEL_BUSY_REUSE_WAIT_MS`) before issuing a force-abort (`force_abort`) or raising a busy error [crates/pa-core/src/kernel/manager/execution.rs:56-107]().

```mermaid
graph TD
    ReplKernelManager["ReplKernelManager"] -->|"spawn()"| PythonProcess["python -m rlm.repl"]
    PythonProcess -->|"stdin requests"| CellExecution["_CellExecution"]
    CellExecution -->|"stdout events"| ExecBuffers["ExecBuffers"]
    ExecBuffers -->|"settled"| InternalExecuteResult["InternalExecuteResult"]
```
Sources: [crates/pa-core/src/kernel/manager/mod.rs:1-4](), [prime-agent-runtime/src/rlm/repl.py:1-38](), [crates/pa-core/src/kernel/manager/execution.rs:15-107]()

---

## Provisioner and Virtual Environment Bootstrap

The `IpythonKernelProvisioner` coordinates virtual environment setup, bootstrap code generation, namespace revival, and process recycling [crates/pa-core/src/kernel/provisioner.rs:1-4]().

### Virtual Environment Bootstrap (`ensure_kernel_python`)
The kernel provisioner resolves or constructs the isolated Python virtual environment required by the kernel [crates/pa-core/src/kernel/bootstrap/mod.rs:1-4](). It checks for user overrides via environment variables or automatically provisions a venv via `uv`, pre-installing mandatory packages and `prime-agent-runtime` [crates/pa-core/src/kernel/bootstrap/mod.rs:41-55](). Concurrent boots are bounded by an asynchronous semaphore via `with_kernel_boot_permit` to prevent file system thrashing [crates/pa-core/src/kernel/provisioner.rs:28-70]().

### Provisioner Lifecycle Flow
```mermaid
graph TD
    Ensure["IpythonKernelProvisioner::ensure()"] --> Permit["with_kernel_boot_permit()"]
    Permit --> Python["ensure_kernel_python()"]
    Python --> Start["ReplKernelManager::start()"]
    Start --> Restore["Restore Namespace Snapshot"]
    Restore --> Bootstrap["Execute RLM Bootstrap Code"]
    Bootstrap --> Ready["Kernel Ready"]
```
Sources: [crates/pa-core/src/kernel/provisioner.rs:1-70](), [crates/pa-core/src/kernel/bootstrap/mod.rs:1-55]()

---

## Host-Kernel Bridge and `prime-agent-runtime` Protocol

The bidirectional bridge connects Python execution inside the REPL with host-side handlers in Rust via `host_request` and `host_reply` message pairs [prime-agent-runtime/src/rlm/repl.py:92-95](). The kernel-side `bash()` function spawns asynchronous background shell processes returning a live handle [prime-agent-runtime/src/rlm/bash.py:1-4](). Awaits on bash commands are bounded by `_YIELD_AFTER_SECONDS` (1.0s), after which long-running commands yield a snapshot handle while a background notification (`bash.completed`) handles completion [prime-agent-runtime/src/rlm/bash.py:61-130]().

### Code Entity to System Bridge

| Natural Language Concept | Python Code Entity | Rust Code Entity | Purpose |
| :--- | :--- | :--- | :--- |
| Kernel Entry Point | `python -m rlm.repl` [prime-agent-runtime/src/rlm/repl.py:3]() | `ReplKernelManager` [crates/pa-core/src/kernel/manager/mod.rs:1]() | Spawns and manages the REPL subprocess lifecycle. |
| Shell Execution | `rlm.bash` [prime-agent-runtime/src/rlm/bash.py:1]() | `KernelBashCommands` [crates/pa-core/src/kernel/shared.rs:25]() | Asynchronous shell process management and output streaming. |
| Host Bridge | `host_request()` [prime-agent-runtime/src/rlm/repl.py:92]() | `HostRequestHandlers` [crates/pa-core/src/kernel/shared.rs:114]() | Dispatches tool calls and queries (MCP, models, subagents) to the host daemon. |
| Environment Setup | `ensure_kernel_python()` [crates/pa-core/src/kernel/bootstrap/mod.rs:136]() | `IpythonKernelProvisioner` [crates/pa-core/src/kernel/provisioner.rs:1]() | Resolves and bootstraps the virtual environment. |

Sources: [prime-agent-runtime/src/rlm/repl.py:3](), [crates/pa-core/src/kernel/manager/mod.rs:1](), [prime-agent-runtime/src/rlm/bash.py:1](), [crates/pa-core/src/kernel/shared.rs:25](), [crates/pa-core/src/kernel/bootstrap/mod.rs:136](), [crates/pa-core/src/kernel/provisioner.rs:1]()

---

## State Snapshotting, Resume, and Orphan Journal

To survive restarts and context compactions, session states are periodically snapshotted to disk.

### Snapshot and Restore Mechanism
*   **Snapshot Magic Header**: Snapshots are serialized using `dill`/`pickle` prefixed with the magic string `_SNAPSHOT_MAGIC = b"PRIME-AGENT-KERNEL-SNAPSHOT-V2\n"` [prime-agent-runtime/src/rlm/repl.py:43-45]().
*   **Variable Caps**: Variables exceeding `DEFAULT_SNAPSHOT_MAX_VARIABLE_BYTES` (16 MiB) are omitted from the snapshot to prevent memory exhaustion [prime-agent-runtime/src/rlm/repl.py:40-42]().
*   **Namespace Exclusions**: Bootstrap fixtures and transient IPython artifacts (`_ALWAYS_SKIP`, `_RESTORE_SKIP`) are excluded from persistence to maintain clean state recovery [prime-agent-runtime/src/rlm/repl.py:58-61]().
*   **Orphan Journal**: The `orphan_journal` module records background subprocesses or bash handles left dangling by unexpectedly terminated kernels, allowing external supervisors or cleanup routines to reap orphaned PIDs [crates/pa-core/src/kernel/orphan_journal.rs:1-4]().

Sources: [prime-agent-runtime/src/rlm/repl.py:40-61](), [crates/pa-core/src/kernel/orphan_journal.rs:1-4]()

---

# Page: RLM: Recursive Language Model Subagents

# RLM: Recursive Language Model Subagents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/python-nodes.md](.changes/python-nodes.md)
- [crates/pa-cli/src/print_rlm.rs](crates/pa-cli/src/print_rlm.rs)
- [crates/pa-cli/tests/subagent_panel_nested_count_e2e.rs](crates/pa-cli/tests/subagent_panel_nested_count_e2e.rs)
- [crates/pa-core/src/models/mod.rs](crates/pa-core/src/models/mod.rs)
- [crates/pa-core/src/models/prime_inference_catalog.rs](crates/pa-core/src/models/prime_inference_catalog.rs)
- [crates/pa-core/src/models/private_auth.rs](crates/pa-core/src/models/private_auth.rs)
- [crates/pa-core/src/models/registry.rs](crates/pa-core/src/models/registry.rs)
- [crates/pa-core/src/models/registry/tests.rs](crates/pa-core/src/models/registry/tests.rs)
- [crates/pa-core/src/models/session_restore.rs](crates/pa-core/src/models/session_restore.rs)
- [crates/pa-core/src/session_engine/agent_messaging.rs](crates/pa-core/src/session_engine/agent_messaging.rs)
- [crates/pa-core/src/session_engine/agent_messaging/observe.rs](crates/pa-core/src/session_engine/agent_messaging/observe.rs)
- [crates/pa-core/src/session_engine/agent_messaging/tests.rs](crates/pa-core/src/session_engine/agent_messaging/tests.rs)
- [crates/pa-core/src/session_engine/rlm_host.rs](crates/pa-core/src/session_engine/rlm_host.rs)
- [crates/pa-core/src/session_engine/rlm_usage.rs](crates/pa-core/src/session_engine/rlm_usage.rs)
- [crates/pa-daemon/src/agent_engine/config.rs](crates/pa-daemon/src/agent_engine/config.rs)
- [crates/pa-daemon/src/agent_engine/turn/boundary.rs](crates/pa-daemon/src/agent_engine/turn/boundary.rs)
- [crates/pa-daemon/src/agent_messaging.rs](crates/pa-daemon/src/agent_messaging.rs)
- [crates/pa-daemon/src/agent_messaging/controller_tests.rs](crates/pa-daemon/src/agent_messaging/controller_tests.rs)
- [crates/pa-daemon/src/agent_messaging/message.rs](crates/pa-daemon/src/agent_messaging/message.rs)
- [crates/pa-daemon/src/agent_messaging/observe.rs](crates/pa-daemon/src/agent_messaging/observe.rs)
- [crates/pa-daemon/src/messaging.rs](crates/pa-daemon/src/messaging.rs)
- [crates/pa-daemon/src/model_catalog.rs](crates/pa-daemon/src/model_catalog.rs)
- [crates/pa-daemon/src/peer_client.rs](crates/pa-daemon/src/peer_client.rs)
- [crates/pa-daemon/src/rlm_child_model.rs](crates/pa-daemon/src/rlm_child_model.rs)
- [crates/pa-daemon/src/rlm_child_usage.rs](crates/pa-daemon/src/rlm_child_usage.rs)
- [crates/pa-daemon/src/rlm_children.rs](crates/pa-daemon/src/rlm_children.rs)
- [crates/pa-daemon/src/rlm_children/host.rs](crates/pa-daemon/src/rlm_children/host.rs)
- [crates/pa-daemon/src/rlm_children/lifecycle.rs](crates/pa-daemon/src/rlm_children/lifecycle.rs)
- [crates/pa-daemon/src/rlm_children/registry.rs](crates/pa-daemon/src/rlm_children/registry.rs)
- [crates/pa-daemon/src/rlm_children/spawn_name_reservation_tests.rs](crates/pa-daemon/src/rlm_children/spawn_name_reservation_tests.rs)
- [crates/pa-daemon/src/rlm_children/usage_emit_tests.rs](crates/pa-daemon/src/rlm_children/usage_emit_tests.rs)
- [crates/pa-daemon/src/rlm_children/watch_tests.rs](crates/pa-daemon/src/rlm_children/watch_tests.rs)
- [crates/pa-daemon/src/rlm_ledger.rs](crates/pa-daemon/src/rlm_ledger.rs)
- [crates/pa-daemon/src/rlm_ledger/replay.rs](crates/pa-daemon/src/rlm_ledger/replay.rs)
- [crates/pa-daemon/src/rlm_ledger/tests.rs](crates/pa-daemon/src/rlm_ledger/tests.rs)
- [crates/pa-daemon/src/stop_cleanup.rs](crates/pa-daemon/src/stop_cleanup.rs)
- [crates/pa-daemon/src/supervisor_roster.rs](crates/pa-daemon/src/supervisor_roster.rs)
- [crates/pa-daemon/src/supervisor_roster_seed.rs](crates/pa-daemon/src/supervisor_roster_seed.rs)
- [crates/pa-daemon/tests/agent_family_e2e.rs](crates/pa-daemon/tests/agent_family_e2e.rs)
- [crates/pa-daemon/tests/agents_view_roster_e2e.rs](crates/pa-daemon/tests/agents_view_roster_e2e.rs)
- [crates/pa-daemon/tests/idle_passivation_e2e.rs](crates/pa-daemon/tests/idle_passivation_e2e.rs)
- [crates/pa-daemon/tests/rlm_children_e2e.rs](crates/pa-daemon/tests/rlm_children_e2e.rs)
- [crates/pa-daemon/tests/rlm_roster_walk_e2e.rs](crates/pa-daemon/tests/rlm_roster_walk_e2e.rs)
- [crates/pa-daemon/tests/rlm_spawn_replacement_e2e.rs](crates/pa-daemon/tests/rlm_spawn_replacement_e2e.rs)
- [crates/pa-tui/src/factory_view.rs](crates/pa-tui/src/factory_view.rs)
- [crates/pa-tui/src/factory_view/diagram.rs](crates/pa-tui/src/factory_view/diagram.rs)
- [crates/pa-tui/src/factory_view/tests.rs](crates/pa-tui/src/factory_view/tests.rs)
- [prime-agent-runtime/src/rlm/__init__.py](prime-agent-runtime/src/rlm/__init__.py)
- [prime-agent-runtime/src/rlm/factory.py](prime-agent-runtime/src/rlm/factory.py)
- [prime-agent-runtime/src/rlm/harness.py](prime-agent-runtime/src/rlm/harness.py)
- [prime-agent-runtime/src/rlm/machines/pr-manager/MACHINE.md](prime-agent-runtime/src/rlm/machines/pr-manager/MACHINE.md)
- [prime-agent-runtime/test/test_factory.py](prime-agent-runtime/test/test_factory.py)
- [prime-agent-runtime/test/test_harness.py](prime-agent-runtime/test/test_harness.py)
- [prime-agent-runtime/test/test_subagent_registry.py](prime-agent-runtime/test/test_subagent_registry.py)
- [skills/agent-observe/SKILL.md](skills/agent-observe/SKILL.md)
- [skills/agent-observe/src/agent_observe/__init__.py](skills/agent-observe/src/agent_observe/__init__.py)

</details>



## Purpose and Scope

This page documents the Recursive Language Model (RLM) programming model within Prime Agent. RLM enables hierarchical delegation where a parent agent spawns recursive subagents to execute subtasks asynchronously, allowing complex workflows with managed state, usage accounting, and strict resource controls. The RLM design integrates closely with the daemon's multi-process supervisor (`pa-daemon`), enabling each subagent to run in its own isolated worker process backed by a persistent session file and tracked in a centralized subagent registry.

The model treats recursive context as local variables and tool calls as subagent invocations inside a persistent IPython REPL environment (`prime-agent-runtime/src/rlm/`), leveraging the daemon-hosted ledger (`pa-daemon/src/rlm_ledger.rs`) and messaging systems to coordinate multi-turn nested goals.

Sources:  
[prime-agent-runtime/src/rlm/__init__.py:1-201](),  
[crates/pa-daemon/src/rlm_children.rs:1-166](),  
[crates/pa-daemon/src/rlm_children/host.rs:1-149](),  
[crates/pa-daemon/src/rlm_children/lifecycle.rs:1-168]()

---

## Programming Model: `rlm.spawn` and `rlm.collect`

The primary RLM programming interface is exposed by the Python `rlm` module injected into the kernel (`prime-agent-runtime/src/rlm/__init__.py`). This module exposes `spawn` for launching new recursive subagent tasks and `collect` for gathering results:

- **`rlm.spawn(prompt: str, *, name: str, model: Optional[str], thinking: Optional[str]) -> RLMSpawnHandle`**  
  Spawns a child recursive subagent asynchronously.  
  - **`prompt`**: The natural language or task description the subagent should execute.  
  - **`name`**: A globally unique identifier among siblings.  
  - **`model`**: Optional exact `provider/model` specification for the child.  
  - **`thinking`**: Optional reasoning level (e.g., 'off', 'low', 'medium', 'high').  
  Returns immediately an `RLMSpawnHandle` containing the child's unique ID, name, session directory, and model metadata `[prime-agent-runtime/src/rlm/__init__.py:28-34]()`.

- **`rlm.collect()`**  
  Aggregates and returns terminal or in-progress states of all direct child subagents, enabling polling for completion or status updates.

The spawn contract supports non-blocking asynchronous dispatch where the `spawn` call admits the task, owns the child session and its lifecycle, while `collect` queries the daemon-side subagent registry for state and results.

### Key Data Classes in Python Kernel

| Class | Description | Code Reference |
| :---- | :---------- | :------------- |
| `RLMSpawnHandle` | Metadata for an admitted child subagent (child ID, name, session directory, model) | `[prime-agent-runtime/src/rlm/__init__.py:28-34]()` |
| `RLMCreateSessionHandle` | Handle returned for created daemon sessions (active and persisted IDs, path) | `[prime-agent-runtime/src/rlm/__init__.py:36-43]()` |
| `RLMSubagentActivity` | Tracks current tool use or busy status of a subagent | `[prime-agent-runtime/src/rlm/__init__.py:53-58]()` |
| `RLMSubagent` | Runtime representation of a child subagent with status: running, completed, error, etc. | `[prime-agent-runtime/src/rlm/__init__.py:59-76]()` |
| `RLMChildResult` | Result or state snapshot of a child session returned by `collect()` | `[prime-agent-runtime/src/rlm/__init__.py:84-97]()` |

Sources:  
[prime-agent-runtime/src/rlm/__init__.py:28-194]()

---

## Subagent Registry and Factory (`SupervisorChildSessions`)

The daemon's Rust crate `pa-daemon` implements the subagent registry as `SupervisorChildSessions` (`crates/pa-daemon/src/rlm_children.rs`), responsible for:

- Tracking all child sessions spawned below a parent agent session.  
- Providing a `RlmSubagentHost` trait implementation with methods like `spawn()`, `create_session()`, `list_subagents()`, `delete_subagent()`, and `collect()` `[crates/pa-daemon/src/rlm_children/host.rs:80-149]()`.  
- Managing unique name reservations for subagents to prevent name collisions on spawn `[crates/pa-daemon/src/rlm_children/host.rs:98-110]()`.  
- Resolving and validating child models against an allowlist `[crates/pa-daemon/src/rlm_children/host.rs:18-52]()`.  
- Lifecycle operations including creation (`create_child`), launch (`launch_child`), prompt admission, and kill requests for child sessions `[crates/pa-daemon/src/rlm_children/lifecycle.rs:55-160]()`.  
- Tracking terminal states, error conditions, prompt admission flags, and delivery acknowledgments in a `ChildRecord` struct that synchronizes live mutable state visible to the host and kernel `[crates/pa-daemon/src/rlm_children.rs:151-174]()`.  

### Name Reservation and Spawn Flow

- If the spawn request specifies a name, the registry locks this name atomically to prevent concurrent spawns of children with the same name under the same parent `[crates/pa-daemon/src/rlm_children/host.rs:98-110]()`.  
- The child's model is resolved with the allowlist enforced asynchronously before admission `[crates/pa-daemon/src/rlm_children/host.rs:18-52]()`.  
- The child session is created via `DaemonCommand::Create` with configuration for depth, model, cwd, thinking level, and parent metadata `[crates/pa-daemon/src/rlm_children/lifecycle.rs:85-148]()`.  
- The new child's record is appended to the in-memory `children` vector and the admission is returned as an `RlmSpawnHandle` to the host/kernels `[crates/pa-daemon/src/rlm_children/host.rs:80-149]()`.

Sources:  
[crates/pa-daemon/src/rlm_children.rs:1-174](),  
[crates/pa-daemon/src/rlm_children/host.rs:1-149](),  
[crates/pa-daemon/src/rlm_children/lifecycle.rs:55-160]()

---

## The Harness Module and Machine Library

The Python module `rlm.harness` provides persistent storage and state management for RLM subagent metadata, refinement events, skills, memories, and factory definitions (`prime-agent-runtime/src/rlm/harness.py`):

- Implements a state model that persists prompt notes, memory entries, skill definitions, subagent specs, and refinement workflows in JSON files on disk.  
- Allows scoped state access: local to the current session, or global cross-session state.  
- Coordinates subagent factories (`prime-agent-runtime/src/rlm/factory.py`) via declarative specifications (`MACHINE.md` files or JSON state machines), supporting validation, DAG-to-machine compilation, guarded transitions, budgets, and rate-limit backoff `[prime-agent-runtime/src/rlm/factory.py:1-40](), [prime-agent-runtime/test/test_factory.py:1-47]()`.

Sources:  
[prime-agent-runtime/src/rlm/harness.py:1-179](),  
[prime-agent-runtime/src/rlm/factory.py:1-40](),  
[prime-agent-runtime/test/test_factory.py:1-47]()

---

## Child Session Hosting in the Daemon

Each RLM child agent runs as a fully featured supervised worker process under the daemon (`pa-daemon`). Key aspects include:

- Each child session runs isolated in its own worker process with dedicated IPC and session file storage (`crates/pa-daemon/src/rlm_children.rs`).  
- The daemon maintains a registry of all children per parent session, enabling lifecycle control and usage accounting.  
- Child sessions have attributes such as `rlm_child_id`, `active_session_id`, `session_file`, and `session_dir` recorded in the registry (`crates/pa-daemon/src/rlm_children/lifecycle.rs`).  
- Lifecycle operations like prompt admission, kill, and termination are routed via `DaemonCommand` variants (`Create`, `Kill`, `Abort`, `Prompt`) to the proper child worker `[crates/pa-daemon/src/rlm_children/lifecycle.rs:133-148](), [crates/pa-daemon/src/rlm_children/registry.rs:82-90]()`.

### Child Close Reasons and Timeouts

- Defined close reasons (`ChildCloseReason::Killed`, `ChildCloseReason::Shutdown`, `ChildCloseReason::Replaced`) guide orchestration of session termination and resource cleanup `[crates/pa-daemon/src/rlm_children.rs:43-60]()`.  
- Timeouts govern prompt admission, state reads, kills, rename operations (`RENAME_TIMEOUT_MS`, `KILL_TIMEOUT_MS`, `CREATE_TIMEOUT_MS`), and watcher loops to enforce timeliness and prevent orphaned or zombie workers `[crates/pa-daemon/src/rlm_children.rs:66-84]()`.

Sources:  
[crates/pa-daemon/src/rlm_children.rs:43-84](),  
[crates/pa-daemon/src/rlm_children/lifecycle.rs:1-168](),  
[crates/pa-daemon/src/rlm_children/registry.rs:51-152]()

---

## RLM Ledger and Usage Attribution

The RLM ledger (`crates/pa-daemon/src/rlm_ledger.rs`) manages durable, append-only logs of parent-child edges, usage cost attribution, and session lifecycle events:

- Requests like `spawn`, `rename`, and `delete` record JSONL rows (`LedgerRecord::Spawn`, `LedgerRecord::Rename`, `LedgerRecord::Delete`) describing child session creation, renames, and deletions with reasons and timestamps `[crates/pa-daemon/src/rlm_ledger/replay.rs:14-33]()`.  
- Ledger entries enable passive hydration of the parent registry and accurate usage billing aggregated from child session tokens and tool usage via `RlmSpawnLedger` (`[crates/pa-daemon/src/rlm_ledger.rs:114-121]()`).  
- Usage emission (`crates/pa-daemon/src/rlm_child_usage.rs`) emits incremental cost and token counts from child session logs, tracked through cursors to prevent double attribution (`[crates/pa-daemon/src/rlm_ledger/usage_emit_tests.rs:116-142]()`).

The ledger supports reconstruction of parent-child relationships across daemon restarts and recoveries through these durable rows.

Sources:  
[crates/pa-daemon/src/rlm_ledger.rs:1-121](),  
[crates/pa-daemon/src/rlm_ledger/replay.rs:1-33](),  
[crates/pa-daemon/src/rlm_ledger/usage_emit_tests.rs:116-142]()

---

## Inter-Agent Messaging and Observation

Communication among agents is strictly limited to the nuclear family:

- An agent may send or observe messages only to/from its **parent**, **siblings**, or **direct children** (`crates/pa-daemon/src/agent_messaging/observe.rs`) `[crates/pa-daemon/src/rlm_children.rs:1-5]()`.  
- The `agent_message` and `agent_observe` skills are Python interfaces for sending messages and fetching message summaries within these family scopes.  
- Inter-agent messages arriving at passivated or idle children cause implicit wake-ups, ensuring ordered turn delivery and liveness.  

This model prevents unauthorized or out-of-scope cross-observations, and ensures hierarchical message flow.

Sources:  
[crates/pa-daemon/src/rlm_children.rs:1-5](),  
[prime-agent-runtime/src/rlm/__init__.py:1-201]()

---

## Depth Limits and Quiescence

- Each child is assigned an integer recursion depth `rlmDepth` incremented with each spawn and constrained by `rlmMaxDepth` (default `DEFAULT_RLM_MAX_DEPTH`) to prevent runaway recursion `[crates/pa-daemon/src/rlm_children/host.rs:84-90]()`.  
- Exceeding max depth causes spawn rejection with explanatory errors (`rlm_depth_limit_error`).  
- The daemon includes settle watchers (`watch_tests.rs`) that observe child idleness (`wait_for_idle`) and terminal notices, controlling quiescence for orderly completion detection `[crates/pa-daemon/src/rlm_children.rs:66-84]()`.  
- Quiescence barriers coordinate synchronously waiting for all children to be idle or settled before continuing parent processing.  

Sources:  
[crates/pa-daemon/src/rlm_children.rs:66-84](),  
[crates/pa-daemon/src/rlm_children/host.rs:84-90](),  
[crates/pa-daemon/src/rlm_children/watch_tests.rs:1-52]()

---

## Diagrams

### Diagram: Natural Language Space to Code Entity Space (Programming Model)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLS_spawn["Spawn Subagent Task"]
        NLS_collect["Collect Child Results"]
        NLS_factory["Factory Workflow Execution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CES_spawn["rlm.spawn() in prime-agent-runtime/src/rlm/__init__.py"]
        CES_host["SupervisorChildSessions::spawn() in crates/pa-daemon/src/rlm_children/host.rs"]
        CES_collect["rlm.collect() in prime-agent-runtime/src/rlm/__init__.py"]
        CES_factory["FactoryExecutor in prime-agent-runtime/src/rlm/factory.py"]
        CES_ledger["RlmSpawnLedger in crates/pa-daemon/src/rlm_ledger.rs"]
    end

    NLS_spawn --> CES_spawn
    CES_spawn --> CES_host
    CES_host --> CES_ledger
    NLS_collect --> CES_collect
    NLS_factory --> CES_factory
```

Sources:  
[prime-agent-runtime/src/rlm/__init__.py:179-199](),  
[crates/pa-daemon/src/rlm_children/host.rs:80-149](),  
[prime-agent-runtime/src/rlm/factory.py:1-40](),  
[crates/pa-daemon/src/rlm_ledger.rs:114-121]()

---

### Diagram: Child Session Lifecycle & Supervisor Integration

```mermaid
sequenceDiagram
    participant Kernel as "rlm.spawn() (__init__.py)"
    participant Host as "SupervisorChildSessions (host.rs)"
    participant Daemon as "Supervisor Daemon (pa-daemon)"
    participant Ledger as "RlmSpawnLedger (rlm_ledger.rs)"

    Kernel->>Host: spawn(RlmSpawnRequest)
    Host->>Host: reserve_spawn_name() & resolve_child_model_allowlisted()
    Host->>Daemon: DaemonCommand::Create (Resident lifecycle)
    Daemon->>Ledger: append_spawn(RlmSpawnInput)
    Daemon-->>Host: CreatedChild summary
    Host-->>Kernel: RLMSpawnHandle
```

Sources:  
[prime-agent-runtime/src/rlm/__init__.py:179-199](),  
[crates/pa-daemon/src/rlm_children/host.rs:80-154](),  
[crates/pa-daemon/src/rlm_children/lifecycle.rs:55-155](),  
[crates/pa-daemon/src/rlm_ledger.rs:103-111]()

---

# References

- Python RLM runtime and user-facing API: `prime-agent-runtime/src/rlm/__init__.py`  
- Daemon child session lifecycle and registry: `crates/pa-daemon/src/rlm_children/host.rs`, `lifecycle.rs`, `registry.rs`  
- Ledger implementation and replay: `crates/pa-daemon/src/rlm_ledger.rs`, `crates/pa-daemon/src/rlm_ledger/replay.rs`  
- Harness state management and factory execution: `prime-agent-runtime/src/rlm/harness.py`, `prime-agent-runtime/src/rlm/factory.py`  
- Tests for harness and subagent registry: `prime-agent-runtime/test/test_factory.py`, `crates/pa-daemon/src/rlm_children/watch_tests.rs`

---

# Page: AI Provider Layer (pa-ai)

# AI Provider Layer (pa-ai)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-ai/src/providers/google.rs](crates/pa-ai/src/providers/google.rs)
- [crates/pa-ai/src/providers/google_shared.rs](crates/pa-ai/src/providers/google_shared.rs)
- [crates/pa-ai/src/providers/google_vertex.rs](crates/pa-ai/src/providers/google_vertex.rs)
- [crates/pa-ai/src/providers/mod.rs](crates/pa-ai/src/providers/mod.rs)
- [crates/pa-ai/src/providers/openai_completions/params.rs](crates/pa-ai/src/providers/openai_completions/params.rs)
- [crates/pa-ai/src/providers/openai_responses.rs](crates/pa-ai/src/providers/openai_responses.rs)
- [crates/pa-ai/src/providers/opencode_headers.rs](crates/pa-ai/src/providers/opencode_headers.rs)
- [crates/pa-ai/tests/opencode_session.rs](crates/pa-ai/tests/opencode_session.rs)
- [crates/pa-core/src/session_engine/compact_session/tests/split_turn.rs](crates/pa-core/src/session_engine/compact_session/tests/split_turn.rs)

</details>



The `pa-ai` crate serves as the unified LLM abstraction layer for Prime Agent [crates/pa-ai/src/lib.rs](). It provides a standardized interface for interacting with various AI providers, handling the complexities of varying API protocols, message formats, and streaming implementations. By translating provider-specific responses into a consistent internal protocol, it allows the higher-level agentic layers to remain model-agnostic.

Sources: [crates/pa-ai/src/lib.rs]()

## Core Responsibilities

The layer is designed to bridge the gap between "Natural Language Space" (the model's raw output) and "Code Entity Space" (structured Rust types and tool execution).

### Unified Interface
The primary entry points for the package are `stream` and `complete`. These functions resolve a model's registered API and delegate to the appropriate provider implementation. The `pa-ai` crate focuses on the core streaming logic and provider-specific implementations, while `pa-agent` provides the higher-level streaming and completion abstractions [crates/pa-agent/src/stream.rs]().

- **`stream`**: Provides a unified streaming interface for LLM completions [crates/pa-ai/src/lib.rs]().
- **`complete`**: Provides a unified non-streaming interface for LLM completions [crates/pa-ai/src/lib.rs]().

### Model Registry and Discovery
The package maintains an extensive registry of models, largely auto-generated from upstream sources like OpenRouter, Prime Inference, and provider-specific ETL pipelines.

- **`MODELS`**: A generated constant containing metadata for hundreds of models, including context windows, costs, and capability flags [crates/pa-ai/src/models_generated.rs]().
- **`get_model`**: The primary function to retrieve a typed `Model` object by provider and ID [crates/pa-ai/src/models.rs]().
- **`calculate_cost`**: Standardized token cost calculation based on model metadata [crates/pa-ai/src/models.rs]().

Sources: [crates/pa-ai/src/lib.rs](), [crates/pa-ai/src/models_generated.rs](), [crates/pa-ai/src/models.rs](), [crates/pa-agent/src/stream.rs]()

## Architecture Overview

The following diagrams illustrate how `pa-ai` maps high-level requests to specific code entities within the provider implementations and handles message transformation.

### Diagram: Request to Implementation Mapping
```mermaid
graph TD
    UserRequest["UserRequest(pa-agent)"] -- "calls stream()" --> PaAiStream["pa_ai::stream()"]
    PaAiStream -- "looks up" --> ModelRegistry["pa_ai::models::get_model()"]
    ModelRegistry -- "identifies" --> ModelEntity["pa_ai::types::Model"]
    
    subgraph "Provider Implementation Space (pa-ai)"
        ModelEntity -- "api: openai-completions" --> OpenAIComp["stream_openai_completions()"]
        ModelEntity -- "api: anthropic-messages" --> Anthropic["stream_anthropic()"]
        ModelEntity -- "api: bedrock-converse" --> Bedrock["stream_bedrock_converse()"]
        ModelEntity -- "api: google-generative-ai" --> Google["stream_google()"]
        ModelEntity -- "api: openai-responses" --> OpenAIResp["stream_openai_responses()"]
    end

    OpenAIComp -- "uses" --> EventStream["AssistantMessageEventStream"]
    Anthropic -- "uses" --> EventStream
    Bedrock -- "uses" --> EventStream
    Google -- "uses" --> EventStream
    OpenAIResp -- "uses" --> EventStream
```
Sources: [crates/pa-ai/src/lib.rs](), [crates/pa-ai/src/models.rs](), [crates/pa-ai/src/providers/openai_completions/params.rs](), [crates/pa-ai/src/providers/openai_responses.rs](), [crates/pa-ai/src/providers/google.rs](), [crates/pa-ai/src/providers/google_vertex.rs]()

### Diagram: Message Transformation Data Flow
This diagram shows how the system bridges the gap between raw provider payloads in Natural Language Space and the internal `AssistantMessage` structure in Code Entity Space.

```mermaid
graph LR
    subgraph "Natural Language Space"
        RawChunk["Provider SSE/JSON Chunk"]
    end

    subgraph "Code Entity Space"
        SseDecoder["SseDecoder(utils_inner::sse)"]
        StreamingState["StreamingState(provider::stream)"]
        JsonAccumulator["StreamingJsonAccumulator(utils_inner::json_parse)"]
        EventWriter["AssistantMessageEventWriter(event_stream)"]
    end

    RawChunk -- "decodes" --> SseDecoder
    SseDecoder -- "processes" --> StreamingState
    StreamingState -- "accumulates JSON" --> JsonAccumulator
    StreamingState -- "writes events" --> EventWriter
    EventWriter -- "emits" --> AssistantMessage["AssistantMessage(pa_agent::types)"]
```
Sources: [crates/pa-ai/src/providers/google.rs](), [crates/pa-ai/src/providers/google_vertex.rs](), [crates/pa-ai/src/providers/openai_responses.rs]()

## Sub-Subsystems

The `pa-ai` crate is divided into several specialized areas covered in detail by child pages:

- **[Streaming Protocol and Providers](#3.1)** — Covers SSE/stream handling for OpenAI completions, Anthropic, Bedrock; HTTP utilities, stream failure handling, provider retry and auto-retry, usage/cost accounting.
- **[Model Registry and Resolution](#3.2)** — pa-models bundled catalog, models_generated.rs, model resolver and scoped models, context windows, startup catalog refresh.
- **[Authentication and Login Flows](#3.3)** — Subscription and API-key login, Anthropic/Codex OAuth, auth storage and token refresh, MCP OAuth login, provider auth UI.

Sources: [crates/pa-ai/src/types.rs]()

## Streaming Protocol and Providers

The `pa-ai` crate handles the intricate details of streaming responses from various LLM providers, including Server-Sent Events (SSE) decoding, managing partial message states, and robust error handling. For details, see [Streaming Protocol and Providers](#3.1).

Sources: [crates/pa-ai/src/providers/google.rs](), [crates/pa-ai/src/providers/openai_responses.rs]()

## Model Registry and Resolution

The `pa-ai` crate includes a comprehensive model catalog, primarily defined in `models_generated.rs` [crates/pa-ai/src/models_generated.rs](). This module provides detailed metadata for a wide range of LLMs, including their IDs, names, API types, providers, cost structures, context windows, and maximum token limits. For details, see [Model Registry and Resolution](#3.2).

Sources: [crates/pa-ai/src/models_generated.rs](), [crates/pa-ai/src/models.rs]()

## Authentication and Login Flows

The `pa-ai` crate interacts with authentication mechanisms to secure access to AI providers. It relies on environment configuration utilities and credential storage helpers to retrieve API keys and manage OAuth tokens. For details, see [Authentication and Login Flows](#3.3).

Sources: [crates/pa-ai/src/providers/google_vertex.rs]()

---
**Sources:**
- [crates/pa-ai/src/lib.rs]()
- [crates/pa-ai/src/models.rs]()
- [crates/pa-ai/src/models_generated.rs]()
- [crates/pa-ai/src/providers/google.rs]()
- [crates/pa-ai/src/providers/google_vertex.rs]()
- [crates/pa-ai/src/providers/openai_completions/params.rs]()
- [crates/pa-ai/src/providers/openai_responses.rs]()
- [crates/pa-ai/src/types.rs]()
- [crates/pa-agent/src/stream.rs]()

---

# Page: Streaming Protocol and Providers

# Streaming Protocol and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-ai/src/providers/anthropic/convert.rs](crates/pa-ai/src/providers/anthropic/convert.rs)
- [crates/pa-ai/src/providers/anthropic/mod.rs](crates/pa-ai/src/providers/anthropic/mod.rs)
- [crates/pa-ai/src/providers/anthropic/params.rs](crates/pa-ai/src/providers/anthropic/params.rs)
- [crates/pa-ai/src/providers/anthropic/stream_tests.rs](crates/pa-ai/src/providers/anthropic/stream_tests.rs)
- [crates/pa-ai/src/providers/bedrock/auth.rs](crates/pa-ai/src/providers/bedrock/auth.rs)
- [crates/pa-ai/src/providers/bedrock/convert.rs](crates/pa-ai/src/providers/bedrock/convert.rs)
- [crates/pa-ai/src/providers/bedrock/credential_process.rs](crates/pa-ai/src/providers/bedrock/credential_process.rs)
- [crates/pa-ai/src/providers/bedrock/events.rs](crates/pa-ai/src/providers/bedrock/events.rs)
- [crates/pa-ai/src/providers/bedrock/mod.rs](crates/pa-ai/src/providers/bedrock/mod.rs)
- [crates/pa-ai/src/providers/google.rs](crates/pa-ai/src/providers/google.rs)
- [crates/pa-ai/src/providers/google_shared.rs](crates/pa-ai/src/providers/google_shared.rs)
- [crates/pa-ai/src/providers/google_vertex.rs](crates/pa-ai/src/providers/google_vertex.rs)
- [crates/pa-ai/src/providers/mistral/mod.rs](crates/pa-ai/src/providers/mistral/mod.rs)
- [crates/pa-ai/src/providers/mistral/stream.rs](crates/pa-ai/src/providers/mistral/stream.rs)
- [crates/pa-ai/src/providers/mistral/wire_tests.rs](crates/pa-ai/src/providers/mistral/wire_tests.rs)
- [crates/pa-ai/src/providers/mod.rs](crates/pa-ai/src/providers/mod.rs)
- [crates/pa-ai/src/providers/openai_completions/params.rs](crates/pa-ai/src/providers/openai_completions/params.rs)
- [crates/pa-ai/src/providers/openai_completions/stream.rs](crates/pa-ai/src/providers/openai_completions/stream.rs)
- [crates/pa-ai/src/providers/openai_completions/stream/tests/stream_tool_call_name.rs](crates/pa-ai/src/providers/openai_completions/stream/tests/stream_tool_call_name.rs)
- [crates/pa-ai/src/providers/openai_completions/stream/tests/stream_wire.rs](crates/pa-ai/src/providers/openai_completions/stream/tests/stream_wire.rs)
- [crates/pa-ai/src/providers/openai_responses.rs](crates/pa-ai/src/providers/openai_responses.rs)
- [crates/pa-ai/src/providers/opencode_headers.rs](crates/pa-ai/src/providers/opencode_headers.rs)
- [crates/pa-ai/src/providers/transform_messages.rs](crates/pa-ai/src/providers/transform_messages.rs)
- [crates/pa-ai/src/utils_inner/http.rs](crates/pa-ai/src/utils_inner/http.rs)
- [crates/pa-ai/tests/opencode_session.rs](crates/pa-ai/tests/opencode_session.rs)
- [crates/pa-core/src/session_engine/compact_session/tests/split_turn.rs](crates/pa-core/src/session_engine/compact_session/tests/split_turn.rs)
- [crates/pa-models/src/compat.rs](crates/pa-models/src/compat.rs)
- [crates/pa-types/src/ai/compat.rs](crates/pa-types/src/ai/compat.rs)

</details>



## Purpose and Scope

This page documents the streaming protocol implementation and provider integration layer within the `pa-ai` crate and related modules of Prime Agent. It covers Server-Sent Events (SSE) stream handling for OpenAI completions (`[crates/pa-ai/src/providers/openai_completions/stream.rs:1-175]()`), Anthropic (`[crates/pa-ai/src/providers/anthropic/mod.rs:1-207]()`), Google Gemini (`[crates/pa-ai/src/providers/google.rs:1-188]()`), Mistral (`[crates/pa-ai/src/providers/mistral/mod.rs:1-198]()`), Bedrock (`[crates/pa-ai/src/providers/bedrock/mod.rs:1-174]()`), and Google Vertex AI (`[crates/pa-ai/src/providers/google_vertex.rs:1-186]()`); asynchronous HTTP client plumbing (`[crates/pa-ai/src/utils_inner/http.rs:1-165]()`); stream failure and error classification; provider retry and auto-retry mechanics; and usage/cost accounting.

Sources: `[crates/pa-ai/src/providers/openai_completions/stream.rs:1-175]`, `[crates/pa-ai/src/providers/anthropic/mod.rs:1-207]`, `[crates/pa-ai/src/providers/google.rs:1-188]`, `[crates/pa-ai/src/providers/mistral/mod.rs:1-198]`, `[crates/pa-ai/src/providers/bedrock/mod.rs:1-174]`, `[crates/pa-ai/src/utils_inner/http.rs:1-165]`, `[crates/pa-ai/src/providers/google_vertex.rs:1-186]`

---

## 1. Streaming Protocol Overview

The streaming protocol handles incremental LLM responses delivered over HTTP Server-Sent Events (SSE) or binary event streams. Chunks encode partial text fragments, reasoning/thinking blocks, tool call definitions, and usage metadata.

### Core Protocol Structures

- **`StreamingState`**: Encapsulates the mutable state of an ongoing stream, holding the target `AssistantMessage`, tracking active content block indices (`text_block`, `thinking_block`, tool call maps by index and ID), partial JSON string accumulators (`StreamingJsonAccumulator`), reasoning details, and terminal markers (`saw_finish_reason`, `saw_done_marker`) (`[crates/pa-ai/src/providers/openai_completions/stream.rs:37-70]()`).
- **Block Initialization Helpers**: Methods like `ensure_text_block`, `ensure_thinking_block`, and `ensure_tool_call_block` lazily instantiate content entries in the message and emit corresponding start events (`[crates/pa-ai/src/providers/openai_completions/stream.rs:72-160]()`).
- **Terminal Markers**: Streams terminate upon encountering an explicit `finish_reason` in chunk choices or the standard SSE terminal marker `data: [DONE]`. If a server keeps a persistent connection open past the `data: [DONE]` marker without a content length or chunked terminator, the stream terminates immediately at the marker rather than hanging indefinitely.

Diagram Title: "Streaming Protocol Data Flow"
```mermaid
flowchart TD
    SSEStream["SSE_Stream_Bytes"] --> SseDecoder["SseDecoder"]
    SseDecoder --> ChunkParser["Parse_JSON_Chunks"]
    ChunkParser --> StreamingState["StreamingState_Update_Blocks"]
    StreamingState --> EventWriter["AssistantMessageEventWriter"]
    EventWriter --> Consumer["Stream_Consumer"]
```
Sources: `[crates/pa-ai/src/providers/openai_completions/stream.rs:37-160]`

---

## 2. Provider-Specific Stream Implementations

### OpenAI Completions (`stream_openai_completions`)
- Decodes standard OpenAI-style chat completion chunks (`choices[0].delta`), mapping fields like `content`, `reasoning_content`, and `tool_calls` into structured `AssistantContent` variants (`[crates/pa-ai/src/providers/openai_completions/stream.rs:1-175]()`).
- Manages request parameter assembly via `build_params` supporting service tiers, prompt caching, reasoning effort levels, and tool definitions (`[crates/pa-ai/src/providers/openai_completions/params.rs:17-162]()`).

### Anthropic Messages (`stream_anthropic`)
- Processes structured SSE message frames (`message_start`, `content_block_start`, `content_block_delta`, `message_delta`, `message_stop`) (`[crates/pa-ai/src/providers/anthropic/mod.rs:1-207]()`).
- Assembles thinking blocks with signatures, adaptive effort tiers (`AnthropicEffort`), and tool use payloads with incremental JSON input accumulation.

### Google Generative AI and Vertex AI (`stream_google`, `stream_google_vertex`)
- Implements REST `streamGenerateContent` SSE streaming via the shared Google stream processor (`[crates/pa-ai/src/providers/google.rs:1-88]`, `[crates/pa-ai/src/providers/google_vertex.rs:1-145]()`).
- Configures thinking levels for Gemini models, system instructions, tool configurations, and Application Default Credentials (ADC) or API key resolution (`[crates/pa-ai/src/providers/google_vertex.rs:57-119]()`).

### Mistral Conversations (`stream_mistral`)
- Handles `chat/completions` SSE streaming with `snake_case` wire keys, thinking text-block accumulation, tool-call argument streaming, and the `x-affinity` KV-cache header (`[crates/pa-ai/src/providers/mistral/mod.rs:1-133]`, `[crates/pa-ai/src/providers/mistral/stream.rs:40-100]()`).

### Amazon Bedrock Converse Stream (`stream_bedrock`)
- Executes SigV4-signed or bearer-token authenticated `POST /model/{modelId}/converse-stream` requests over HTTP/2 with TLS ALPN or HTTP/1.1 (`[crates/pa-ai/src/providers/bedrock/mod.rs:1-89]()`).
- Decodes binary eventstream frames and handles AWS SDK exception serialization (`[crates/pa-ai/src/providers/bedrock/mod.rs:94-174]()`).

Diagram Title: "Natural Language to Code Entity Space - Provider Routing"
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        NL1["User_Submits_Prompt"]
        NL2["Model_Streams_Tokens_And_Tool_Calls"]
    end

    subgraph CodeEntitySpace
        CE1["stream_openai_completions()"]
        CE2["stream_anthropic()"]
        CE3["stream_google()"]
        CE4["stream_mistral()"]
        CE5["stream_bedrock()"]
        CE6["StreamingState"]
        CE7["AssistantMessageEventStream"]
    end

    NL1 --> CE1
    NL1 --> CE2
    NL1 --> CE3
    NL1 --> CE4
    NL1 --> CE5
    NL2 --> CE6
    CE6 --> CE7
```
Sources: `[crates/pa-ai/src/providers/openai_completions/stream.rs:1-175]`, `[crates/pa-ai/src/providers/anthropic/mod.rs:1-207]`, `[crates/pa-ai/src/providers/google.rs:1-88]`, `[crates/pa-ai/src/providers/mistral/mod.rs:1-133]`, `[crates/pa-ai/src/providers/bedrock/mod.rs:1-89]`, `[crates/pa-ai/src/providers/google_vertex.rs:1-145]`

---

## 3. HTTP Utilities and Stream Failure Handling

### HTTP Client Plumbing
- **`client()`**: The shared HTTP/1.1 client pinned with `.http1_only()` to prevent unintended protocol shifts across providers (`[crates/pa-ai/src/utils_inner/http.rs:15-28]()`).
- **`h2_alpn_client()`**: The HTTP/2 preferred client configured via TLS ALPN for AWS Bedrock HTTPS endpoints (`[crates/pa-ai/src/utils_inner/http.rs:32-39]()`).
- **`HttpResponse`**: Manages response status, headers, cancellation via `CancellationToken`, and asynchronous body chunk iteration (`[crates/pa-ai/src/utils_inner/http.rs:51-149]()`).
- **UTF-8 Handling**: Body reads via `next_text()` buffer trailing bytes of incomplete UTF-8 sequences across chunk boundaries to prevent replacement characters (`\u{FFFD}`) when split bytes land mid-character (`[crates/pa-ai/src/utils_inner/http.rs:67-122]()`).

### Stream Failure Classification
- **Stream Drops**: If a response body terminates mid-block without a `finish_reason` or `[DONE]` marker, it classifies as a retryable `stream_drop` failure rather than completing as an empty turn.
- **Provider Errors**: HTTP status failures, connection drops, and protocol-level errors are wrapped into `ProviderError` variants (`[crates/pa-ai/src/utils_inner/http.rs:154-165]()`).

Diagram Title: "Natural Language to Code Entity Space - HTTP and Failure Handling"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_Err["Provider_Drops_Stream_Mid_Sentence"]
        NL_Handle["System_Detects_Failure_And_Retries"]
    end

    subgraph CodeEntitySpace
        CE_Http["HttpResponse::next_text()"]
        CE_Drop["stream_openai_completions()"]
        CE_Fail["record_stream_failure()"]
        CE_Retry["run_turn_with_auto_retry()"]
    end

    NL_Err --> CE_Http
    CE_Http --> CE_Drop
    CE_Drop --> CE_Fail
    CE_Fail --> CE_Retry
    CE_Retry --> NL_Handle
```
Sources: `[crates/pa-ai/src/utils_inner/http.rs:1-165]`

---

## 4. Provider Retry and Auto-Retry Logic

- **Auto-Retry Loop**: Managed by `run_turn_with_auto_retry`, executing provider turns within a retry budget.
- **Backoff & Jitter**: Transient errors (rate limits, overloaded states, stream drops) trigger exponential backoff delays with randomized jitter.
- **Park Seam**: Excessive retry-after constraints can park the session until external quotas reset.

Diagram Title: "Provider Auto-Retry Sequence"
```mermaid
sequenceDiagram
    participant Caller
    participant AutoRetry["run_turn_with_auto_retry()"]
    participant Provider["stream_openai_completions()"]

    Caller->>AutoRetry: Execute turn request
    AutoRetry->>Provider: Invoke provider stream
    alt Success
        Provider-->>AutoRetry: Completed message
        AutoRetry-->>Caller: Return message
    else Retryable Error / Stream Drop
        Provider-->>AutoRetry: ProviderError / StreamDrop
        AutoRetry->>AutoRetry: Apply backoff & jitter delay
        AutoRetry->>Provider: Re-issue request
    else Terminal Error
        Provider-->>AutoRetry: Non-retryable error
        AutoRetry-->>Caller: Return error result
    end
```
Sources: `[crates/pa-ai/src/providers/openai_completions/stream.rs:1-175]`, `[crates/pa-ai/src/utils_inner/http.rs:1-165]`

---

## 5. Usage and Cost Accounting

- **Token Accumulation**: Usage records track `input`, `output`, `cache_read`, and `cache_write` tokens incrementally during streaming.
- **Cost Sidecars**: Computed costs utilize model catalog pricing rates.
- **Persistence Encoding**: Usage blocks are serialized using explicit float bit-casts (`to_bits()`) to guarantee deterministic round-trips across session stores and avoid floating-point drift in fold summaries.

Sources: `[crates/pa-ai/src/providers/openai_completions/stream.rs:1-175]`

---

# Page: Model Registry and Resolution

# Model Registry and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/prime-inference-specs.yml](.github/workflows/prime-inference-specs.yml)
- [crates/pa-ai/src/utils_inner/tls.rs](crates/pa-ai/src/utils_inner/tls.rs)
- [crates/pa-cli/src/client_update.rs](crates/pa-cli/src/client_update.rs)
- [crates/pa-cli/src/config.rs](crates/pa-cli/src/config.rs)
- [crates/pa-core/src/mcp/oauth_http.rs](crates/pa-core/src/mcp/oauth_http.rs)
- [crates/pa-core/src/packages/mod.rs](crates/pa-core/src/packages/mod.rs)
- [crates/pa-core/src/packages/tests.rs](crates/pa-core/src/packages/tests.rs)
- [crates/pa-core/src/update/homebrew.rs](crates/pa-core/src/update/homebrew.rs)
- [crates/pa-core/src/update/mod.rs](crates/pa-core/src/update/mod.rs)
- [crates/pa-daemon/src/agent_engine/model.rs](crates/pa-daemon/src/agent_engine/model.rs)
- [crates/pa-daemon/src/agent_engine/reload.rs](crates/pa-daemon/src/agent_engine/reload.rs)
- [crates/pa-daemon/src/agent_engine/tests/reload.rs](crates/pa-daemon/src/agent_engine/tests/reload.rs)
- [crates/pa-daemon/src/image_route.rs](crates/pa-daemon/src/image_route.rs)
- [crates/pa-models/src/bundled.rs](crates/pa-models/src/bundled.rs)
- [crates/pa-models/src/fetch.rs](crates/pa-models/src/fetch.rs)
- [crates/pa-models/src/prime_inference.rs](crates/pa-models/src/prime_inference.rs)
- [crates/pa-models/tests/common/mod.rs](crates/pa-models/tests/common/mod.rs)
- [crates/pa-models/tests/custom_ca_native_once.rs](crates/pa-models/tests/custom_ca_native_once.rs)
- [scripts/prime_inference_specs.py](scripts/prime_inference_specs.py)

</details>



The model subsystem provides a unified abstraction layer for Large Language Models (LLMs) within Prime Agent. It manages a bundled catalog of models, handles custom model overrides via `models.json`, manages authenticated private catalogs (such as Prime Inference private models), and supplies robust model resolution, alias matching, and background catalog refreshes.

## pa-models Bundled Catalog and Prime Inference Integration

The core of the model catalog is statically bundled via `crates/pa-models/src/bundled.rs` and exposed through `pa-ai` and `pa-core`. The `ModelRegistry` struct in `crates/pa-core/src/models/registry.rs` [crates/pa-core/src/models/registry.rs:85-99]() composes built-in models, custom definitions (`models.json`), and dynamic entitlements from Prime Inference.

The unauthenticated and credentialed catalog fetches are handled by `CatalogFetcher` in `crates/pa-models/src/fetch.rs` [crates/pa-models/src/fetch.rs:56-61](), which enforces strict timeout (`FETCH_TIMEOUT`) [crates/pa-models/src/fetch.rs:16-16]() and response size bounds (`MAX_RESPONSE_BYTES`) [crates/pa-models/src/fetch.rs:18-18]().

Prime Inference integration is defined in `crates/pa-models/src/prime_inference.rs`. It provides live entry structures (`PrimeInferenceEntry`) [crates/pa-models/src/prime_inference.rs:31-51](), derived reasoning request controls (`prime_inference_reasoning_controls`) [crates/pa-models/src/prime_inference.rs:80-141](), and an HMAC-SHA256 scope key generator (`scope_key`) [crates/pa-models/src/prime_inference.rs:165-171]() to maintain cache stability for authorized private models without leaking API keys.

| Component | File Path & Symbol | Role / Description |
|---|---|---|
| `CatalogFetcher` | `crates/pa-models/src/fetch.rs:56-61]()` | Shared HTTP client for fetching remote catalogs with ETag and strict limits. |
| `ModelRegistry` | `crates/pa-core/src/models/registry.rs:85-99]()` | Main composition struct managing auth, custom models, and availability. |
| `PrimeInferenceEntry` | `crates/pa-models/src/prime_inference.rs:31-51]()` | Schema representation of entries returned by `PRIME_INFERENCE_BASE_URL` [crates/pa-models/src/prime_inference.rs:22-22](). |
| `scope_key` | `crates/pa-models/src/prime_inference.rs:165-171]()` | Computes a secure fingerprint for credential and team ID pairings. |

Sources:
- [crates/pa-models/src/bundled.rs:1-1]()
- [crates/pa-core/src/models/registry.rs:85-99]()
- [crates/pa-models/src/fetch.rs:16-61]()
- [crates/pa-models/src/prime_inference.rs:22-171]()

---

## Model Resolution, Scoped Models, and Image Routing

Model resolution maps user-facing model strings (e.g., `anthropic/claude-3-5-sonnet:high` or short-form aliases) to strongly typed `Model` entities and associated `ThinkingLevel` parameters. 

Session creation and startup model resolution are orchestrated via `startup_chain_model` in `crates/pa-daemon/src/agent_engine/model.rs` [crates/pa-daemon/src/agent_engine/model.rs:14-46](), which evaluates CLI scopes, default providers, and available models using `find_initial_model` [crates/pa-core/src/models/resolver.rs:44-49](). Furthermore, image model routing (`resolve_image_turn_route`) [crates/pa-daemon/src/image_route.rs:33-85]() handles dynamic model switching when a session batch carries image inputs (`carries_images: bool`).

Title: Model Resolution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputModel["User String: \"anthropic/claude-3-5-sonnet:high\""]
    end

    subgraph "Code Entity Space"
        Resolver["pa_core::models::resolver::resolve_cli_model()"]
        StartupChain["pa_daemon::agent_engine::model::AgentSessionEngine::startup_chain_model()"]
        InitialModelFinder["pa_core::models::find_initial_model()"]
        ImageRouter["crates/pa-daemon/src/image_route.rs::resolve_image_turn_route()"]
    end

    subgraph "Registry Storage"
        Registry["pa_core::models::ModelRegistry"]
    end

    InputModel --> Resolver
    Resolver --> StartupChain
    StartupChain --> InitialModelFinder
    Registry -- "Available Models" --> InitialModelFinder
    StartupChain --> ImageRouter
```

Sources:
- [crates/pa-core/src/models/resolver.rs:44-49]()
- [crates/pa-daemon/src/agent_engine/model.rs:14-46]()
- [crates/pa-daemon/src/image_route.rs:33-85]()

---

## Context Windows and Startup Catalog Refresh

Each `Model` entry in the registry contains a `context_window` parameter indicating token limits. The session engine uses context window boundaries to manage prompt composition and determine compaction triggers. Custom model overrides loaded via `models.json` can adjust context windows, while built-in catalog constraints remain enforced.

The daemon exposes catalog retrieval through `handle_get_model_catalog` [crates/pa-daemon/src/model_catalog.rs:25-55](). To prevent blocking the request-response path, the daemon serves the current validated disk snapshot instantly and triggers an asynchronous background refresh guarded by a coalescing concurrency gate (`RefreshGate`) [crates/pa-daemon/src/model_catalog.rs:14-20]().

Title: Startup Catalog Refresh Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        PickerOpen["User Opens Model Picker UI"]
    end

    subgraph "Code Entity Space"
        Handler["pa_daemon::worker::handle_get_model_catalog()"]
        Gate["pa_daemon::model_catalog::RefreshGate"]
        Refresher["ModelRegistry::refresh_available_models_with_trigger()"]
        Broadcaster["OutboundFrame::model_catalog_changed()"]
    end

    PickerOpen --> Handler
    Handler -- "Serve Instant Snapshot" --> Response["JSON Catalog Response"]
    Handler --> Gate
    Gate -- "Coalesce In-Flight" --> Refresher
    Refresher -- "Changes Detected" --> Broadcaster
```

1. **Instant Snapshot Serving**: `handle_get_model_catalog` loads the cached `models.json` and private authorization cache without performing synchronous network operations [crates/pa-daemon/src/model_catalog.rs:30-43]().
2. **Refresh Gate Coalescing**: A concurrency gate (`RefreshGate`) ensures that multiple simultaneous picker opens trigger at most one active network refresh with a single queued trailing re-arm [crates/pa-daemon/src/model_catalog.rs:14-20]().
3. **Event Notification**: If the newly fetched catalog differs from the baseline snapshot, an `OutboundFrame::model_catalog_changed()` event is broadcast to connected clients [crates/pa-daemon/src/model_catalog.rs:81-83]().

Sources:
- [crates/pa-core/src/models/registry/tests.rs:45-53]()
- [crates/pa-ai/src/models.rs:1-16]()
- [crates/pa-daemon/src/model_catalog.rs:14-99]()

---

# Page: Authentication and Login Flows

# Authentication and Login Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/fix-auth-refresh-flight-commit.md](.changes/fix-auth-refresh-flight-commit.md)
- [crates/pa-ai/src/oauth/anthropic.rs](crates/pa-ai/src/oauth/anthropic.rs)
- [crates/pa-ai/src/oauth/anthropic_callback.rs](crates/pa-ai/src/oauth/anthropic_callback.rs)
- [crates/pa-cli/src/codex_subscription_login.rs](crates/pa-cli/src/codex_subscription_login.rs)
- [crates/pa-cli/src/mcp_login.rs](crates/pa-cli/src/mcp_login.rs)
- [crates/pa-cli/src/prompt_command.rs](crates/pa-cli/src/prompt_command.rs)
- [crates/pa-cli/src/provider_login/tests.rs](crates/pa-cli/src/provider_login/tests.rs)
- [crates/pa-cli/src/subscription_login.rs](crates/pa-cli/src/subscription_login.rs)
- [crates/pa-cli/tests/clipboard_auth_commands_e2e.rs](crates/pa-cli/tests/clipboard_auth_commands_e2e.rs)
- [crates/pa-core/src/auth/manager.rs](crates/pa-core/src/auth/manager.rs)
- [crates/pa-core/src/auth/manager/lookup.rs](crates/pa-core/src/auth/manager/lookup.rs)
- [crates/pa-core/src/auth/manager/tests.rs](crates/pa-core/src/auth/manager/tests.rs)
- [crates/pa-core/src/auth/provider_oauth.rs](crates/pa-core/src/auth/provider_oauth.rs)
- [crates/pa-core/src/auth/types.rs](crates/pa-core/src/auth/types.rs)
- [crates/pa-core/tests/fixtures/mcp/global-services.json](crates/pa-core/tests/fixtures/mcp/global-services.json)
- [crates/pa-core/tests/fixtures/mcp/global-settings.json](crates/pa-core/tests/fixtures/mcp/global-settings.json)
- [crates/pa-core/tests/fixtures/mcp/project-services.json](crates/pa-core/tests/fixtures/mcp/project-services.json)
- [crates/pa-core/tests/fixtures/mcp/project-settings.json](crates/pa-core/tests/fixtures/mcp/project-settings.json)
- [crates/pa-daemon/src/agent_engine/tests.rs](crates/pa-daemon/src/agent_engine/tests.rs)
- [crates/pa-daemon/src/agent_engine/turn/model.rs](crates/pa-daemon/src/agent_engine/turn/model.rs)
- [crates/pa-daemon/src/agent_engine/turn/run_once.rs](crates/pa-daemon/src/agent_engine/turn/run_once.rs)
- [crates/pa-daemon/tests/provider_failover_e2e.rs](crates/pa-daemon/tests/provider_failover_e2e.rs)
- [crates/pa-tui/src/auth_panel.rs](crates/pa-tui/src/auth_panel.rs)
- [crates/pa-tui/src/auth_panel/render.rs](crates/pa-tui/src/auth_panel/render.rs)
- [crates/pa-tui/src/auth_panel/tests.rs](crates/pa-tui/src/auth_panel/tests.rs)
- [crates/pa-tui/src/clipboard.rs](crates/pa-tui/src/clipboard.rs)
- [crates/pa-tui/src/onboarding.rs](crates/pa-tui/src/onboarding.rs)
- [crates/pa-tui/src/osc52.rs](crates/pa-tui/src/osc52.rs)
- [crates/pa-tui/src/session_ui/share.rs](crates/pa-tui/src/session_ui/share.rs)

</details>



This page details the authentication and login mechanisms within Prime Agent, covering subscription and API-key based logins, OAuth flows for providers like Anthropic and Codex, authentication storage, token refresh, and the Multi-Cloud Platform (MCP) OAuth login. It also describes the user interface for these authentication processes.

## Subscription and API-key Login

Prime Agent supports both API-key and OAuth-based subscription logins for various AI providers. The `pa-cli` crate orchestrates these flows, often leveraging the `pa-tui::auth_panel` for user interaction.

### Provider Authentication UI (`PanelSubscriptionLoginUi`)

The `PanelSubscriptionLoginUi` struct in `pa-cli` acts as the concrete implementation of the `OAuthLoginUi` trait for subscription logins, integrating with the TUI's authentication panel. It handles displaying authentication URLs, instructions, progress messages, and capturing user input for manual code pasting [crates/pa-cli/src/subscription_login.rs:29-105]().

- `on_auth(url, instructions)`: Opens the provided URL in the user's browser and displays instructions in the auth panel [crates/pa-cli/src/subscription_login.rs:44-52](). For GitHub Copilot, it also shows a "Waiting for browser authentication..." message [crates/pa-cli/src/subscription_login.rs:53-55]().
- `on_prompt(prompt)`: Displays a prompt message to the user, optionally with a placeholder, and awaits text input from the panel [crates/pa-cli/src/subscription_login.rs:57-78]().
- `on_progress(message)`: Shows a progress message in the auth panel [crates/pa-cli/src/subscription_login.rs:81-85]().
- `on_manual_code_input()`: Provides a prompt for the user to manually paste a redirect URL or authorization code, racing against the browser callback [crates/pa-cli/src/subscription_login.rs:87-100]().
- `is_cancelled()`: Checks if the authentication panel has been cancelled by the user [crates/pa-cli/src/subscription_login.rs:102-104]().

### Anthropic Login Flow

The `run_anthropic_login` function initiates the Anthropic OAuth flow. It calls `pa_ai::oauth::login_anthropic` to handle the core OAuth logic, which involves generating a PKCE challenge, starting a local callback server, opening the authorization URL in the browser, and exchanging the authorization code for tokens [crates/pa-cli/src/subscription_login.rs:114-115]().

Upon successful token acquisition, `store_anthropic_login` saves the `AnthropicCredentials` as an `AuthCredential::Oauth` type in the `AuthStorage` [crates/pa-cli/src/subscription_login.rs:140-156](). The credential includes the access token, refresh token, and expiry time.

### GitHub Copilot and xAI Login Flows

Similar to Anthropic, `run_github_copilot_login` orchestrates the GitHub Copilot OAuth flow using `pa_ai::oauth::login_github_copilot` [crates/pa-cli/src/subscription_login.rs:173-174](). The resulting credentials are stored as `AuthCredential::Oauth`, with the GitHub token serving as the refresh token and the enterprise domain riding the credential [crates/pa-cli/src/subscription_login.rs:187-203](). Similarly, `run_xai_login` handles the xAI OAuth flow [crates/pa-cli/src/subscription_login.rs:233-234]().

#### Diagram: Subscription Login Code Entity Flow
```mermaid
sequenceDiagram
    participant User as "User / Terminal"
    participant TUI as "PanelSubscriptionLoginUi"
    participant CLI as "run_anthropic_login"
    participant AI as "pa_ai::oauth::login_anthropic"
    participant Store as "AuthStorage::create"

    User->>TUI: "Select Anthropic Provider"
    TUI->>CLI: "Call run_anthropic_login()"
    CLI->>AI: "login_anthropic(http, ui)"
    AI->>TUI: "ui.on_auth(url, instructions)"
    TUI->>User: "Open browser & show instructions"
    User->>AI: "Grant OAuth access via callback"
    AI-->>CLI: "Returns AnthropicCredentials"
    CLI->>Store: "store_anthropic_login(agent_dir, name, creds)"
    Store-->>CLI: "AuthCredential::Oauth persisted to auth.json"
    CLI-->>TUI: "ProviderAuthOutcome::Status"
```
Sources: [crates/pa-cli/src/subscription_login.rs:29-163](), [crates/pa-ai/src/oauth/anthropic.rs:1-81]()

---

## Codex OAuth Login

The Codex subscription login follows a similar OAuth flow, managed by `pa-cli::codex_subscription_login`.

### Codex Authentication UI (`PanelCodexLoginUi`)

The `PanelCodexLoginUi` struct implements the `CodexLoginUi` trait, providing the interactive elements for the Codex OAuth flow through the TUI's auth panel [crates/pa-cli/src/codex_subscription_login.rs:18-25]().

- `on_auth(url, instructions)`: Opens the authorization URL in the browser and displays instructions [crates/pa-cli/src/codex_subscription_login.rs:29-32]().
- `on_manual_code_input()`: Prompts for manual input of the redirect URL, racing against the callback server [crates/pa-cli/src/codex_subscription_login.rs:34-45]().
- `on_prompt(message)`: Displays a general prompt message and awaits user input [crates/pa-cli/src/codex_subscription_login.rs:47-54]().
- `is_cancelled()`: Checks for user cancellation from the panel [crates/pa-cli/src/codex_subscription_login.rs:57-59]().

### Codex Login Flow

The `run_codex_subscription_login` function initiates the Codex OAuth process by calling `login_openai_codex` [crates/pa-cli/src/codex_subscription_login.rs:70-71](). Upon success, the `AuthCredential::Oauth` containing the access token, refresh token, expiry, and `account_id` is stored in `AuthStorage` under `OPENAI_CODEX_PROVIDER_ID` [crates/pa-cli/src/codex_subscription_login.rs:85-100]().

Sources: [crates/pa-cli/src/codex_subscription_login.rs:18-111]()

---

## Auth Storage and Token Refresh

Authentication credentials are managed by `AuthStorage`. This component persists credentials to disk, resolves them based on priority, and handles OAuth token refreshes.

### `AuthStorage` Structure and Persistence

`AuthStorage` stores credentials in a JSON file (`auth.json`) within the agent directory [crates/pa-core/src/auth/types.rs:128-131](). It uses `serde_json::Map<String, serde_json::Value>` to store `AuthCredential` objects [crates/pa-core/src/auth/types.rs:131-132]().

The `AuthCredential` enum defines credential types:
- `ApiKey`: For API key-based authentication, optionally including team credentials [crates/pa-core/src/auth/types.rs:53-57]().
- `McpStaticToken`: For static tokens used by MCP services bound to an endpoint [crates/pa-core/src/auth/types.rs:60-64]().
- `Oauth`: For OAuth 2.0 credentials including `access`, `refresh`, `expires`, `account_id`, `enterprise_url`, `endpoint`, `token_endpoint`, `client_id`, `resource`, `issuer`, and `audience_mode` [crates/pa-core/src/auth/types.rs:67-114]().

### OAuth Token Refresh Architecture

`AuthStorage` integrates with `ProviderOAuth` for built-in subscription providers (`pa_ai::oauth`) [crates/pa-core/src/auth/provider_oauth.rs:25-28]() and `McpOAuth` for MCP endpoints (`pa_core::mcp::oauth::mcp_refresh_token`) [crates/pa-core/src/mcp/login.rs:154-186](). Refresh operations run on short-lived threads with dedicated runtimes to preserve synchronous contracts [crates/pa-core/src/auth/provider_oauth.rs:81-87](), [crates/pa-core/src/mcp/login.rs:172-180]().

#### Diagram: Credential Resolution and Refresh Flow
```mermaid
graph TD
    Req["AuthStorage::get(provider_id)"] --> Override{"Runtime Override?"}
    Override -- Yes --> RetOverride["Return Override Credential"]
    Override -- No --> Stored{"Stored in auth.json?"}
    Stored -- Yes --> CheckExpiry{"Credential Expired?"}
    CheckExpiry -- Yes --> Refresh["ProviderOAuth / McpOAuth Refresh"]
    Refresh -- Success --> RetRefreshed["Return Refreshed Credential"]
    Refresh -- Failure --> FallbackStored["Return Stale Credential"]
    CheckExpiry -- No --> RetStored["Return Stored Credential"]
    Stored -- No --> Env{"Environment Variable?"}
    Env -- Yes --> RetEnv["Return Env Credential"]
    Env -- No --> None["Return None"]
```
Sources: [crates/pa-core/src/auth/types.rs:49-114](), [crates/pa-core/src/auth/provider_oauth.rs:61-164](), [crates/pa-core/src/mcp/login.rs:146-191]()

---

## MCP OAuth Login

Multi-Cloud Platform (MCP) integration allows Prime Agent to connect to external services via MCP servers. MCP OAuth logins are handled by `pa-cli::mcp_login` and `pa_core::mcp::login`.

### MCP Manager and Login Context

The `McpManager::login_context` method provides an `McpLoginContext` containing the resolved `McpOAuthConfig` and a handle to `AuthStorage` [crates/pa-core/src/mcp/login.rs:71-94](). The `McpLoginContext::run` method executes the flow and persists credentials under `mcp:<server>` [crates/pa-core/src/mcp/login.rs:31-43]().

The `cli_mcp_manager` function in `pa-cli` creates an `McpManager` instance for the CLI, configuring it with `AuthStorage` and resolvers for `mcpServers` and `mcpCatalogSources` from global settings [crates/pa-cli/src/mcp_login.rs:28-68](). The `TerminalMcpAuth` struct wraps this manager for TUI interactions [crates/pa-cli/src/mcp_login.rs:72-89]().

The `login_with` method of `TerminalMcpAuth` runs the OAuth login for a given MCP server, using a `PanelMcpLoginUi` for TUI interaction and `ReqwestOAuthHttp` for HTTP requests [crates/pa-cli/src/mcp_login.rs:94-115]().

For API-key based MCP services, `paste_inner` and `api_key_inner` methods handle prompting the user for the credential via the `AuthPanelHandle` and installing it as a static token or `AuthCredential::ApiKey` respectively [crates/pa-cli/src/mcp_login.rs:118-170]().

### MCP OAuth Flow Implementation

The `mcp_login` function performs the OAuth 2.0 flow [crates/pa-core/src/mcp/oauth.rs:134-138]():
1. **Discovery**: Discovers OAuth metadata (RFC 9728 protected-resource metadata and RFC 8414/OIDC metadata) [crates/pa-core/src/mcp/oauth_discovery.rs:1-164]().
2. **Client Registration**: Registers an OAuth client via dynamic client registration if needed [crates/pa-core/src/mcp/oauth_discovery.rs:161-179]().
3. **PKCE Flow**: Generates PKCE challenges and CSRF states [crates/pa-core/src/mcp/oauth.rs:181-182]().
4. **Authorization & Callback**: Opens the authorization URL in the browser and starts a local `CallbackServer` listening on candidate ports while racing against manual paste inputs [crates/pa-core/src/mcp/oauth_callback.rs:86-178]().
5. **Token Exchange**: Exchanges authorization codes for access and refresh tokens [crates/pa-core/src/mcp/oauth.rs:77-105]().

Daemon workers also support headless MCP login via `WorkerMcpLoginUi`, recording authorization URLs into `PA_MCP_LOGIN_URL_FILE` when set [crates/pa-daemon/src/mcp_login.rs:16-59]().

Sources: [crates/pa-core/src/mcp/login.rs:1-131](), [crates/pa-core/src/mcp/oauth.rs:1-1864](), [crates/pa-core/src/mcp/oauth_callback.rs:1-178](), [crates/pa-daemon/src/mcp_login.rs:1-87](), [crates/pa-cli/src/mcp_login.rs:28-170]()

---

## Provider Auth UI

The `pa-tui::auth_panel` crate provides user interface components for authentication flows within the terminal [crates/pa-tui/src/auth_panel.rs]().

### `AuthPanelHandle`

`AuthPanelHandle` provides an asynchronous bridge to control the TUI authentication panel:
- `auth_url(url, instructions)`: Displays an authentication URL with optional instructions and wraps links in OSC 8 escape sequences when supported [crates/pa-tui/src/auth_panel/render.rs:94-116]().
- `waiting(message)`: Shows waiting prompts during device flows [crates/pa-cli/src/subscription_login.rs:50-52]().
- `paste_prompt(message, tone, style)`: Prompts the user for text input (e.g. API keys or redirect URLs) with masking support [crates/pa-tui/src/auth_panel/tests.rs:57-61]().

The `AuthPanel` itself handles rendering the various UI elements, including progress lines, the URL block, paste fields, and team pickers [crates/pa-tui/src/auth_panel/render.rs:17-75](). It also manages input handling for these elements, such as typing into paste fields or selecting options in a team picker [crates/pa-tui/src/auth_panel/tests.rs:133-169]().

Clipboard integration is handled through `pa_tui::clipboard` and OSC 52 fallbacks [crates/pa-tui/src/clipboard.rs](), [crates/pa-tui/src/osc52.rs]().

Sources: [crates/pa-tui/src/auth_panel.rs](), [crates/pa-tui/src/auth_panel/render.rs](), [crates/pa-tui/src/auth_panel/tests.rs]()

---

# Page: Terminal UI (pa-tui)

# Terminal UI (pa-tui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-tui/README.md](crates/pa-tui/README.md)
- [crates/pa-tui/src/agents_view/heartbeats.rs](crates/pa-tui/src/agents_view/heartbeats.rs)
- [crates/pa-tui/src/agents_view/tests/heartbeat_badge.rs](crates/pa-tui/src/agents_view/tests/heartbeat_badge.rs)
- [crates/pa-tui/src/heartbeats_picker/data.rs](crates/pa-tui/src/heartbeats_picker/data.rs)
- [crates/pa-tui/src/prompt_stash.rs](crates/pa-tui/src/prompt_stash.rs)
- [crates/pa-tui/src/view.rs](crates/pa-tui/src/view.rs)
- [crates/pa-tui/src/view/tests.rs](crates/pa-tui/src/view/tests.rs)
- [crates/pa-tui/tests/agents_view_heartbeat_badge_headless.rs](crates/pa-tui/tests/agents_view_heartbeat_badge_headless.rs)

</details>



The purpose of the **Terminal UI (`pa-tui`)** crate is to provide the terminal-based user interface layer for Prime Agent [crates/pa-tui/README.md:1-5](). It is responsible for rendering interactive views, managing a rich view model, handling user input, and presenting dashboards such as the agents view.

This page offers a high-level overview of the `pa-tui` crate, outlining its major sub-systems and UI areas. Detailed technical aspects are delegated to child pages focusing on rendering, input, interactive session UI, and agents view.

---

## Overview of pa-tui Architecture

The `pa-tui` crate encapsulates several complementary UI facets:

- **Rendering and View Model**: The core rendering engine constructs a virtual view tree representing the UI state, which it diffs and efficiently updates on the terminal [crates/pa-tui/src/view.rs:1-4](). It handles multiline chat transcripts, markdown formatting, hyperlinks, and rich inline content. The `AgentView` struct holds the state for the fullscreen chat frame, including the transcript, editor, and various overlay panels [crates/pa-tui/src/view.rs:53-110]().
- **Interactive Session UI**: The main user session interface supports interactive input, prompts, command submission, and real-time streaming of agent responses. It manages session lifecycle operations like attach, fork, and resumption.
- **Agents Dashboard and Pickers**: A dedicated agents view displays live and saved sessions in a forest structure with lineage, heartbeat badges, and search [crates/pa-tui/src/heartbeats_picker/data.rs:9-28](). Supplementary UI components implement configuration selectors, model and effort pickers, authentication panels, and theming.
- **Input Handling and Editor**: A sophisticated input layer processes enhanced keyboard sequences, supports multiline editing, prompt history navigation, and custom keybindings tailored to interactive agent workflows. The `PromptStashStore` manages per-session editor drafts, allowing them to be saved and restored across session switches [crates/pa-tui/src/prompt_stash.rs:88-96]().

```mermaid
graph TD
  PA_TUI["pa-tui Crate"]

  subgraph "Rendering Engine and View Model"
    RENDER["View Tree, Snapshot Rendering, Markdown, Hyperlinks"]
    AGENT_VIEW_STRUCT["AgentView (crates/pa-tui/src/view.rs)"]
  end

  subgraph "Interactive Session UI"
    SESSION["Interactive Loop, Session Commands, Lifecycle, Streaming"]
  end

  subgraph "Agents Dashboard and Pickers"
    AGENTS["Agents Forest, Lineage, Heartbeats, Search, Rename"]
    PICKERS["Config, Model/Effort Pickers, Auth Panel, Themes"]
    HEARTBEAT_JOB_STRUCT["HeartbeatJob (crates/pa-tui/src/heartbeats_picker/data.rs)"]
  end

  subgraph "Input Handling"
    INPUT["Keyboard Parsing, Input Component, Keybindings, Editor"]
    PROMPT_STASH_STORE["PromptStashStore (crates/pa-tui/src/prompt_stash.rs)"]
  end

  PA_TUI --> RENDER
  PA_TUI --> SESSION
  PA_TUI --> AGENTS
  PA_TUI --> PICKERS
  PA_TUI --> INPUT
  AGENTS --> PICKERS
  SESSION --> INPUT
  SESSION --> RENDER
  RENDER --> AGENT_VIEW_STRUCT
  AGENTS --> HEARTBEAT_JOB_STRUCT
  INPUT --> PROMPT_STASH_STORE
```
*Figure 4.1: High-level architectural layout of the `pa-tui` crate subsystems.*

Sources:
- `crates/pa-tui/src/view.rs:1-4`
- `crates/pa-tui/src/view.rs:53-110`
- `crates/pa-tui/src/heartbeats_picker/data.rs:9-28`
- `crates/pa-tui/src/prompt_stash.rs:88-96`
- `crates/pa-tui/README.md:1-5`

---

## Rendering Engine and Markdown

At the core of `pa-tui` is a rendering engine that maintains a virtual view tree representing the current UI layout and content state [crates/pa-tui/src/view.rs:1-4](). The `AgentView` struct [crates/pa-tui/src/view.rs:53-110]() is central to this, holding the state for the fullscreen chat frame, including the scrollable transcript, the editor, and various overlay panels like `model_picker`, `settings_menu`, and `factory_view`. This engine supports efficient incremental frame diffing, interactive element handling (such as clickable text and section expansion), markdown formatting with inline code blocks, hyperlinks, and snapshot rendering for session attach/replay. For example, markdown link targets are resolved relative to the owning view's current working directory [crates/pa-tui/src/view/tests.rs:16-49]().

For implementation details, see the child page: [Rendering Engine and Markdown](#4.1).

Sources: `crates/pa-tui/src/view.rs:1-4`, `crates/pa-tui/src/view.rs:53-110`, `crates/pa-tui/src/view/tests.rs:16-49`

---

## Interactive Session UI

The interactive session UI manages the user-facing terminal experience for working with live agent sessions. It handles the main event loop, processes user commands, and renders streamed agent outputs. The `AgentView` struct [crates/pa-tui/src/view.rs:53-110]() also contains fields like `queued` for input parked behind a running turn and `working` for the current working state, which are crucial for the interactive session. The `detail` field [crates/pa-tui/src/view.rs:68]() controls the level of detail shown in the chat, starting at `Detail::Overview` [crates/pa-tui/src/view/tests.rs:120-130]().

For full details, see the child page: [Interactive Session UI](#4.3).

Sources: `crates/pa-tui/src/view.rs:53-110`, `crates/pa-tui/src/view.rs:68`, `crates/pa-tui/src/view/tests.rs:120-130`

---

## Agents View and Pickers

The **Agents View** is a dashboard for browsing and managing all agent sessions, displaying live and saved sessions organized as a forest with parent-child lineage, status badges, heartbeat activity catalogues [crates/pa-tui/src/heartbeats_picker/data.rs:9-28](), and cost summaries. The `HeartbeatJob` struct [crates/pa-tui/src/heartbeats_picker/data.rs:9-28]() defines the structure of a cron job as needed by the view, parsed from the daemon's `heartbeats_list` wire shape. The `scope_heartbeats` function filters heartbeats relevant to the current session or its RLM children [crates/pa-tui/src/heartbeats_picker/data.rs:128-144](). The agents view also includes auxiliary pickers for models, effort levels, and authentication, which can take input and suppress the editor behind them [crates/pa-tui/src/view/tests.rs:81-96]().

For complete technical coverage, see the child page: [Agents View and Pickers](#4.4).

Sources: `crates/pa-tui/src/heartbeats_picker/data.rs:9-28`, `crates/pa-tui/src/heartbeats_picker/data.rs:128-144`, `crates/pa-tui/src/view/tests.rs:81-96`

---

## Input Handling and Editor

User input handling in `pa-tui` is designed for rich interactive terminal control. It implements enhanced keyboard parsing, multi-line editing, prompt history navigation, and context-sensitive keybindings in session UIs, editors, and pickers. The `PromptStashStore` [crates/pa-tui/src/prompt_stash.rs:88-96]() manages per-session editor drafts, allowing them to be saved and restored across session switches. This ensures that a draft left on a session switch belongs to the session it was typed in [crates/pa-tui/src/prompt_stash.rs:1-5](). Overlays like pickers and menus can consume paste events, preventing them from reaching the underlying editor [crates/pa-tui/src/view/tests.rs:78-113](). The editor also handles special prompts like `!echo` which render in place of the typed prefix [crates/pa-tui/src/view/tests.rs:132-164]().

For concrete implementation, see the child page: [Input, Keys, and Editor](#4.2).

Sources: `crates/pa-tui/src/prompt_stash.rs:88-96`, `crates/pa-tui/src/prompt_stash.rs:1-5`, `crates/pa-tui/src/view/tests.rs:78-113`, `crates/pa-tui/src/view/tests.rs:132-164`

---

## Connecting Concepts: Natural Language to Code Entities

The following diagrams bridge conceptual TUI terms with their corresponding code files and modules within the `pa-tui` crate.

```mermaid
graph TD
  UI["Terminal UI Layer"]
  RENDER["Rendering Engine"]
  SESSION_UI["Interactive Session UI"]
  AGENTS_VIEW["Agents View Dashboard"]
  INPUT_HANDLING["Input Handling & Editor"]

  UI --> RENDER
  UI --> SESSION_UI
  UI --> AGENTS_VIEW
  UI --> INPUT_HANDLING

  RENDER --> ViewModule["view.rs::AgentView"]
  RENDER --> ViewTests["view/tests.rs"]
  SESSION_UI --> ViewModule
  AGENTS_VIEW --> HeartbeatsData["heartbeats_picker/data.rs::HeartbeatJob"]
  AGENTS_VIEW --> AgentsViewHeartbeats["agents_view/heartbeats.rs::spawn_heartbeat_catalog_fetch"]
  AGENTS_VIEW --> AgentsViewHeartbeatBadgeTests["agents_view/tests/heartbeat_badge.rs"]
  INPUT_HANDLING --> PromptStashModule["prompt_stash.rs::PromptStashStore"]
  INPUT_HANDLING --> ViewTests

  subgraph "Code Entity Space"
    ViewModule
    ViewTests
    HeartbeatsData
    AgentsViewHeartbeats
    AgentsViewHeartbeatBadgeTests
    PromptStashModule
  end

  UI -. "Operates via" .-> SESSION_UI
  UI -. "Processes input in" .-> INPUT_HANDLING
```
*Figure 4.2: Mapping conceptual TUI subsystems to code entities in `pa-tui`.*

Sources:
- `crates/pa-tui/src/view.rs:53-110`
- `crates/pa-tui/src/view/tests.rs:16-49`
- `crates/pa-tui/src/heartbeats_picker/data.rs:9-28`
- `crates/pa-tui/src/agents_view/heartbeats.rs:9-28`
- `crates/pa-tui/src/agents_view/tests/heartbeat_badge.rs:33-43`
- `crates/pa-tui/src/prompt_stash.rs:88-96`

---

## Summary and Child Pages

The `pa-tui` crate forms the user interface layer of Prime Agent, uniting a rendering engine, an interactive session frontend, an agents management dashboard, and advanced input processing into a terminal experience.

For detailed technical information and developer guidance, consult the following linked child pages:

- [Rendering Engine and Markdown](#4.1) — Deep dive into the view tree structure, markdown inline rendering, hyperlinks, snapshots, and terminal-level features like exit restore and clipboard.
- [Input, Keys, and Editor](#4.2) — Explore the enhanced terminal keyboard parsing, input components, session keybindings, prompt stash, and history navigation.
- [Interactive Session UI](#4.3) — Covers the session interactive loop, command lifecycle, custom messages, daemon communication, and streaming updates.
- [Agents View and Pickers](#4.4) — Delve into the live session dashboard with forest view, heartbeat badges, search/rename, config/model pickers, auth panels, and theme controls.

---

**Related Pages**
- [Rendering Engine and Markdown](#4.1)
- [Input, Keys, and Editor](#4.2)
- [Interactive Session UI](#4.3)
- [Agents View and Pickers](#4.4)

---

Sources:
- `crates/pa-tui/src/view.rs:1-4`
- `crates/pa-tui/src/view.rs:53-110`
- `crates/pa-tui/src/view/tests.rs:16-49`
- `crates/pa-tui/src/view/tests.rs:78-113`
- `crates/pa-tui/src/view/tests.rs:120-130`
- `crates/pa-tui/src/view/tests.rs:132-164`
- `crates/pa-tui/src/heartbeats_picker/data.rs:9-28`
- `crates/pa-tui/src/heartbeats_picker/data.rs:128-144`
- `crates/pa-tui/src/agents_view/heartbeats.rs:9-28`
- `crates/pa-tui/src/agents_view/tests/heartbeat_badge.rs:33-43`
- `crates/pa-tui/src/prompt_stash.rs:1-5`
- `crates/pa-tui/src/prompt_stash.rs:88-96`
- `crates/pa-tui/README.md:1-5`

---

# Page: Rendering Engine and Markdown

# Rendering Engine and Markdown

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/fix-ipython-render-test-args.md](.changes/fix-ipython-render-test-args.md)
- [crates/pa-tui/src/agents_view/persistent_shells.rs](crates/pa-tui/src/agents_view/persistent_shells.rs)
- [crates/pa-tui/src/bash_view.rs](crates/pa-tui/src/bash_view.rs)
- [crates/pa-tui/src/bash_view/tests.rs](crates/pa-tui/src/bash_view/tests.rs)
- [crates/pa-tui/src/chat.rs](crates/pa-tui/src/chat.rs)
- [crates/pa-tui/src/chat/tests.rs](crates/pa-tui/src/chat/tests.rs)
- [crates/pa-tui/src/hyperlinks.rs](crates/pa-tui/src/hyperlinks.rs)
- [crates/pa-tui/src/markdown.rs](crates/pa-tui/src/markdown.rs)
- [crates/pa-tui/src/markdown/geometry.rs](crates/pa-tui/src/markdown/geometry.rs)
- [crates/pa-tui/src/markdown/inline.rs](crates/pa-tui/src/markdown/inline.rs)
- [crates/pa-tui/src/markdown/tests.rs](crates/pa-tui/src/markdown/tests.rs)
- [crates/pa-tui/src/markdown_table.rs](crates/pa-tui/src/markdown_table.rs)
- [crates/pa-tui/src/snapshot/tests.rs](crates/pa-tui/src/snapshot/tests.rs)
- [crates/pa-tui/src/tool_card/ipython.rs](crates/pa-tui/src/tool_card/ipython.rs)
- [crates/pa-tui/src/tool_card/ipython/tests.rs](crates/pa-tui/src/tool_card/ipython/tests.rs)
- [crates/pa-tui/src/tool_card/mod.rs](crates/pa-tui/src/tool_card/mod.rs)
- [crates/pa-tui/src/view.rs](crates/pa-tui/src/view.rs)
- [crates/pa-tui/src/view/click.rs](crates/pa-tui/src/view/click.rs)
- [crates/pa-tui/src/view/expansion.rs](crates/pa-tui/src/view/expansion.rs)
- [crates/pa-tui/src/view/geometry.rs](crates/pa-tui/src/view/geometry.rs)
- [crates/pa-tui/src/view/handoff.rs](crates/pa-tui/src/view/handoff.rs)
- [crates/pa-tui/src/view/handoff_tests.rs](crates/pa-tui/src/view/handoff_tests.rs)
- [crates/pa-tui/src/view/layout.rs](crates/pa-tui/src/view/layout.rs)
- [crates/pa-tui/src/view/panels.rs](crates/pa-tui/src/view/panels.rs)
- [crates/pa-tui/src/view/rows.rs](crates/pa-tui/src/view/rows.rs)
- [crates/pa-tui/src/view/tests.rs](crates/pa-tui/src/view/tests.rs)
- [crates/pa-tui/tests/replay_tables.rs](crates/pa-tui/tests/replay_tables.rs)
- [crates/pa-tui/tests/touch_click_headless.rs](crates/pa-tui/tests/touch_click_headless.rs)

</details>



## Purpose and scope

This page describes the `pa-tui` rendering path: the `AgentView` state model, transcript layout and detail levels, Markdown rendering and row geometry, inline links and OSC 8 metadata, and tool-card rendering. The available source excerpts do not show the implementation of terminal exit restoration or OSC 52 clipboard handling, so those areas are not described here. [crates/pa-tui/src/view.rs:1-4]()

Sources: [crates/pa-tui/src/view.rs:1-4]()

## View Tree and Click/Expansion Handling

`AgentView` owns the interactive chat view’s state. Its documented frame consists of a pinned top bar, a scrollable transcript window, and an input dock; this module owns row geometry and scrolling, while the session loop folds events into the view. [crates/pa-tui/src/view.rs:1-4]() The struct holds, among other state, the chat entries, editor, detail level, theme, working and retry state, scroll positions, and rendered-entry layout caches. [crates/pa-tui/src/view.rs:53-80]() [crates/pa-tui/src/view.rs:119-152]()

### View state and layout responsibilities

| Concern | `AgentView` state or module | Rendering significance |
|---|---|---|
| Transcript | `chat: Vec<ChatEntry>` | Holds the entries that make up the conversation. [crates/pa-tui/src/view.rs:63-64]() |
| Per-entry layout | `entry_layout`, `entry_heights` | Store rendered entry layouts and heights for each of three detail modes. [crates/pa-tui/src/view.rs:139-144]() |
| Scroll window | `scroll_top`, `window_rows`, `last_max_scroll` | Track transcript position and the tail offset used for scroll deltas. [crates/pa-tui/src/view.rs:121-130]() |
| Scroll-follow state | `following`, `window_shows_tail` | Track whether the view follows the transcript and whether the current window reaches its tail. [crates/pa-tui/src/view.rs:121-133]() |
| In-flight content | `working`, `compaction`, `retry`, `pending_bash` | Hold transient states that can contribute to the visible frame. [crates/pa-tui/src/view.rs:65-80]() |
| Overlay and picker state | Fields such as `model_picker`, `choice_picker`, and `settings_menu` | Represent alternate panels or controls within the view. [crates/pa-tui/src/view.rs:81-109]() |

The view exposes submodules for click handling, editor-surface handling, and lazy rendering, alongside internal modules for expansion, layout, geometry, and rows. [crates/pa-tui/src/view.rs:13-25]() The provided excerpt identifies these module boundaries but does not include the click hit-testing or dispatch implementation; the behavior of individual click actions therefore cannot be established from the shown code. [crates/pa-tui/src/view.rs:13-25]()

Sources: [crates/pa-tui/src/view.rs:1-4]() [crates/pa-tui/src/view.rs:13-25]() [crates/pa-tui/src/view.rs:53-80]() [crates/pa-tui/src/view.rs:119-152]()

### Detail levels and card expansion

The conversation detail level is stored on `AgentView`. [crates/pa-tui/src/view.rs:65-69]() Tests establish the three-level cycle as `Overview` → `Details` → `All` → `Overview`. [crates/pa-tui/src/chat/tests.rs:83-102]() At `Overview`, thinking, tool output, and edit diffs are collapsed; `Details` shows thinking and edit diffs but not tool output; `All` expands all three categories. [crates/pa-tui/src/chat/tests.rs:83-102]()

Tool cards also receive a per-card `detail` argument, separate from the conversation `level`. The tool-card renderer documents that distinction: the card’s own level can be toggled, while some content—such as Python-card agent-message bodies—follows the conversation level. [crates/pa-tui/src/tool_card/mod.rs:115-128]() For Python cards, the fixed summary row remains present in either mode; expanded tool output adds code and output rows. [crates/pa-tui/src/tool_card/ipython.rs:109-121]() [crates/pa-tui/src/tool_card/ipython.rs:180-205]()

**Diagram: View state and tool-card rendering**

```mermaid
flowchart TD
    View["AgentView"] --> Chat["chat: Vec<ChatEntry>"]
    View --> Detail["detail: Detail"]
    View --> Layout["entry_layout and entry_heights"]
    Chat --> Entry["ChatEntry"]
    Entry --> Card["ToolCallCard"]
    Card --> Dispatch["render_tool_card"]
    Detail --> Level["Conversation level"]
    Card --> CardDetail["Card detail"]
    Dispatch --> Python["ipython::render"]
    Dispatch --> Bash["bash::render"]
    Dispatch --> Generic["generic::render"]
    CardDetail --> Python
    Level --> Python
```

Sources: [crates/pa-tui/src/view.rs:53-80]() [crates/pa-tui/src/view.rs:139-144]() [crates/pa-tui/src/chat/tests.rs:83-102]() [crates/pa-tui/src/tool_card/mod.rs:115-135]() [crates/pa-tui/src/tool_card/ipython.rs:109-121]() [crates/pa-tui/src/tool_card/ipython.rs:180-205]()

## Markdown Geometry and Inline Rendering

The Markdown module ports the block and inline subset used in agent sessions and produces styled `Line`s for `ratatui`. [crates/pa-tui/src/markdown.rs:1-4]() Its `MarkdownStyle` contains styles for body text, headings, links, inline and fenced code, quotes, rules, and list bullets, as well as emphasis modifiers and fenced-code indentation. [crates/pa-tui/src/markdown.rs:19-44]() `MarkdownStyle::from_theme` maps these fields to theme colors and sets bold, italic, and strikethrough modifiers. [crates/pa-tui/src/markdown.rs:55-83]()

### Block rendering and cache

`render_markdown` is the simple entry point: it delegates to `render_markdown_tagged` with an empty style tag and a new `MarkdownBlockCache`. [crates/pa-tui/src/markdown.rs:86-90]() The tagged renderer clamps the content width to at least one column, returns no rows for whitespace-only input, replaces tabs with three spaces, parses the normalized text into blocks, and renders those blocks in order. [crates/pa-tui/src/markdown.rs:94-115]()

For each block, `render_markdown_tagged` builds a cache key using the style tag, parsed blocks, width, and link base URL. A cache hit replays that block’s rendered rows; a miss calls `render_block` and stores the result when the block is eligible for caching. [crates/pa-tui/src/markdown.rs:116-139]() The cache is per message and is designed to reuse settled blocks while leaving the final block uncached, because a streamed append may reinterpret it. [crates/pa-tui/src/markdown.rs:142-151]()

| Entity | Role |
|---|---|
| `MarkdownStyle` | Holds theme-derived styles, emphasis modifiers, code-block indentation, optional syntax palette, and optional link base URL. [crates/pa-tui/src/markdown.rs:19-44]() |
| `render_markdown_tagged` | Normalizes input, parses blocks, and uses the block cache while assembling rendered rows. [crates/pa-tui/src/markdown.rs:94-139]() |
| `MarkdownBlockCache` | Stores rendered rows by `BlockKey`. [crates/pa-tui/src/markdown.rs:142-151]() |
| `BlockKey` | Includes the link base URL, style tag, width, block kind and lines, and trailing-blank behavior. [crates/pa-tui/src/markdown.rs:153-167]() |
| `markdown_row_count_tagged` | Counts rows using the same block-specific geometry rules and can reuse cached painted rows. [crates/pa-tui/src/markdown/geometry.rs:69-81]() |

**Diagram: Markdown render and cache path**

```mermaid
flowchart TD
    Text["Raw Markdown text"] --> Render["render_markdown"]
    Render --> Tagged["render_markdown_tagged"]
    Tagged --> Normalize["Normalize tabs and width"]
    Normalize --> Parse["parse_blocks"]
    Parse --> Key["block_cache_key"]
    Key --> Hit{"Cached BlockKey?"}
    Hit -->|"Yes"| Replay["Replay cached Vec<Line>"]
    Hit -->|"No"| Block["render_block"]
    Block --> Store["Store eligible block rows"]
    Store --> Rows["Rendered Vec<Line>"]
    Replay --> Rows
```

Sources: [crates/pa-tui/src/markdown.rs:86-115]() [crates/pa-tui/src/markdown.rs:116-151]() [crates/pa-tui/src/markdown.rs:153-167]()

### Geometry and wrapping

`markdown_row_count_tagged` counts rows without collecting painted rows. It parses the same normalized Markdown, considers the effective width, and adds each block’s row count and applicable blank rows. [crates/pa-tui/src/markdown/geometry.rs:69-91]() For headings, code, paragraphs, lists, quotes, and tables, it uses block-specific counting logic; a non-empty cache can provide the already-painted rows for a matching block key. [crates/pa-tui/src/markdown/geometry.rs:92-149]()

`WrapOutput` supports both rendering and count-only operation. In render mode it collects styled spans into rows; in count mode it tracks row count without collecting output spans. [crates/pa-tui/src/markdown/geometry.rs:9-40]() `finish_row` optionally trims trailing whitespace spans when painting, then advances the row count. [crates/pa-tui/src/markdown/geometry.rs:42-57]()

The geometry module states that it uses the same wrapping traversal as painted Markdown rows. [crates/pa-tui/src/markdown/geometry.rs:1-5]() This lets layout code count rows without requiring a separate approximation of painted wrapping. [crates/pa-tui/src/markdown/geometry.rs:69-74]()

Sources: [crates/pa-tui/src/markdown/geometry.rs:1-5]() [crates/pa-tui/src/markdown/geometry.rs:9-57]() [crates/pa-tui/src/markdown/geometry.rs:69-149]()

### Inline rendering

`render_inline` returns a styled `Line` and delegates to `render_inline_tracked`. [crates/pa-tui/src/markdown/inline.rs:1-8]() The tracked renderer additionally records which output spans represent link URL brackets and inline code, so later style adjustments can preserve token origins rather than guessing based on style equality. [crates/pa-tui/src/markdown/inline.rs:10-20]()

The inline parser handles escaped ASCII punctuation and inline code before processing links and emphasis. [crates/pa-tui/src/markdown/inline.rs:72-97]() For a parsed link, it resolves the destination against the optional base URL, recursively renders the label, adds an OSC 8 region to the label spans, and underlines the label. [crates/pa-tui/src/markdown/inline.rs:129-156]() The parser also distinguishes image syntax from ordinary links; the implementation comment describes the image rendering behavior as showing the alt text without a link affordance. [crates/pa-tui/src/markdown/inline.rs:97-127]()

Tests cover escaped emphasis and strikethrough delimiters, nested emphasis cases, and link destination parsing. [crates/pa-tui/src/markdown/tests.rs:4-39]() [crates/pa-tui/src/markdown/tests.rs:84-130]() Link tests also check that visible link text excludes OSC 8 metadata and that the URL fallback depends on hyperlink capability. [crates/pa-tui/src/markdown/tests.rs:41-81]()

Sources: [crates/pa-tui/src/markdown/inline.rs:1-20]() [crates/pa-tui/src/markdown/inline.rs:72-97]() [crates/pa-tui/src/markdown/inline.rs:97-156]() [crates/pa-tui/src/markdown/tests.rs:4-39]() [crates/pa-tui/src/markdown/tests.rs:41-81]() [crates/pa-tui/src/markdown/tests.rs:84-130]()

## Hyperlinks

The hyperlink module embeds OSC 8 open and close sequences in span content. Its documentation explains that these sequences are zero-width for layout, are stripped from the `ratatui` paint line, and are re-emitted around link cells by `HyperlinkWriter`. [crates/pa-tui/src/hyperlinks.rs:1-9]() `osc8_open` constructs the opening sequence for a URL, and `OSC8_CLOSE` ends the active link region. [crates/pa-tui/src/hyperlinks.rs:26-34]()

`resolve_link_href_with_base` rewrites drive paths, preserves fragment targets, parses absolute URLs, and otherwise tries to join the target against the supplied base URL. [crates/pa-tui/src/hyperlinks.rs:50-69]() The Markdown inline renderer supplies `MarkdownStyle::link_base_url` when resolving a link destination. [crates/pa-tui/src/markdown/inline.rs:129-136]()

`hyperlinks_enabled` detects known terminal capabilities and disables OSC 8 in tmux or screen environments. [crates/pa-tui/src/hyperlinks.rs:97-132]() When Markdown renders a link for a terminal without OSC 8 support, it appends the URL as visible fallback text; the link metadata remains available for hit testing. [crates/pa-tui/src/markdown/inline.rs:157-162]() [crates/pa-tui/src/hyperlinks.rs:1-4]()

`frame_link_ranges` scans composed rows for embedded OSC 8 sequences and produces row and column ranges with their URLs. [crates/pa-tui/src/hyperlinks.rs:144-179]() The scanner accounts for a hyperlink spanning a row boundary by carrying the active URL into the next row. [crates/pa-tui/src/hyperlinks.rs:153-179]()

A view’s Markdown link base is derived from its own current working directory: the view tests render the same relative link in two views with different `chrome.cwd` values and assert that each resolves to its own target. [crates/pa-tui/src/view/tests.rs:16-49]()

**Diagram: Markdown link destination to terminal hit range**

```mermaid
flowchart LR
    Source["Markdown [label](target)"] --> Inline["render_inline_ctx"]
    Inline --> Resolve["resolve_link_href_with_base"]
    Resolve --> Open["osc8_open"]
    Open --> Span["Styled label spans"]
    Span --> Frame["Composed frame"]
    Frame --> Scan["frame_link_ranges"]
    Scan --> Range["LinkRange row, columns, URL"]
    Inline --> Fallback{"OSC 8 enabled?"}
    Fallback -->|"No"| UrlText["Visible URL fallback"]
    Fallback -->|"Yes"| Span
```

Sources: [crates/pa-tui/src/markdown/inline.rs:97-109]() [crates/pa-tui/src/markdown/inline.rs:129-162]() [crates/pa-tui/src/hyperlinks.rs:26-34]() [crates/pa-tui/src/hyperlinks.rs:50-69]() [crates/pa-tui/src/hyperlinks.rs:97-132]() [crates/pa-tui/src/hyperlinks.rs:144-179]()

## Chat Transcript

`AgentView` stores the transcript as `chat: Vec<ChatEntry>`. [crates/pa-tui/src/view.rs:63-64]() The view also stores per-entry layouts and heights for three detail modes, allowing layout state to be organized by entry and detail level. [crates/pa-tui/src/view.rs:139-144]()

### Transcript input and streamed tool cards

The snapshot tests demonstrate conversion of serialized message values into chat entries. For example, an image-only user message becomes a user entry with the text `[image]`, while an empty user message produces no entry. [crates/pa-tui/src/snapshot/tests.rs:47-62]() [crates/pa-tui/src/snapshot/tests.rs:100-105]() The same tests exercise streamed tool-card updates: an unnamed call does not render a card until a tool name arrives, after which its arguments are retained for rendering. [crates/pa-tui/src/snapshot/tests.rs:107-135]()

A `ToolCallCard` stores its ID, name, arguments, execution state, result, and whether the result is partial or aborted. [crates/pa-tui/src/tool_card/mod.rs:20-48]() `render_tool_card` dispatches Python tool names to `ipython::render`, `bash` to `bash::render`, and other names to `generic::render`. [crates/pa-tui/src/tool_card/mod.rs:115-135]()

### Tool-card rows and detail

The Python card renderer uses a fixed collapsed summary line and, when its card detail allows it, adds code, agent-message receipts, output, and image rows. [crates/pa-tui/src/tool_card/ipython.rs:109-121]() [crates/pa-tui/src/tool_card/ipython.rs:180-205]() Its tests verify the distinction between a collapsed summary and expanded code/output rows, including error tracebacks. [crates/pa-tui/src/tool_card/ipython/tests.rs:34-53]() [crates/pa-tui/src/tool_card/ipython/tests.rs:72-120]()

The Python card can render agent-message receipt rows even when the cell is collapsed; the message body follows the conversation-level detail setting rather than the card’s expansion state. [crates/pa-tui/src/tool_card/ipython.rs:191-201]() The tests verify the collapsed receipt summary and the expanded message body. [crates/pa-tui/src/tool_card/ipython/tests.rs:122-171]()

Sources: [crates/pa-tui/src/view.rs:63-64]() [crates/pa-tui/src/view.rs:139-144]() [crates/pa-tui/src/snapshot/tests.rs:47-62]() [crates/pa-tui/src/snapshot/tests.rs:100-135]() [crates/pa-tui/src/tool_card/mod.rs:20-48]() [crates/pa-tui/src/tool_card/mod.rs:115-135]() [crates/pa-tui/src/tool_card/ipython.rs:109-121]() [crates/pa-tui/src/tool_card/ipython.rs:180-205]() [crates/pa-tui/src/tool_card/ipython/tests.rs:34-53]() [crates/pa-tui/src/tool_card/ipython/tests.rs:72-120]() [crates/pa-tui/src/tool_card/ipython/tests.rs:122-171]()

## Exit Restore and OSC52 Clipboard

The provided source excerpts do not include terminal teardown or OSC 52 clipboard implementation code. This page therefore does not specify the exit-restoration sequence, clipboard encoding or limits, or their call sites. Sources for those details are needed to document them accurately.

---

# Page: Input, Keys, and Editor

# Input, Keys, and Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/tests/chat_open_first_frame_pty_e2e.rs](crates/pa-cli/tests/chat_open_first_frame_pty_e2e.rs)
- [crates/pa-cli/tests/cursor_visibility_e2e.rs](crates/pa-cli/tests/cursor_visibility_e2e.rs)
- [crates/pa-cli/tests/exit_backfill_pty_e2e.rs](crates/pa-cli/tests/exit_backfill_pty_e2e.rs)
- [crates/pa-cli/tests/kitty_exit_routes_e2e/main.rs](crates/pa-cli/tests/kitty_exit_routes_e2e/main.rs)
- [crates/pa-cli/tests/transcript_window_e2e.rs](crates/pa-cli/tests/transcript_window_e2e.rs)
- [crates/pa-tui/src/app.rs](crates/pa-tui/src/app.rs)
- [crates/pa-tui/src/autocomplete.rs](crates/pa-tui/src/autocomplete.rs)
- [crates/pa-tui/src/autocomplete/file_index.rs](crates/pa-tui/src/autocomplete/file_index.rs)
- [crates/pa-tui/src/autocomplete/fuzzy_file_search.rs](crates/pa-tui/src/autocomplete/fuzzy_file_search.rs)
- [crates/pa-tui/src/autocomplete/tests.rs](crates/pa-tui/src/autocomplete/tests.rs)
- [crates/pa-tui/src/editor/autocomplete.rs](crates/pa-tui/src/editor/autocomplete.rs)
- [crates/pa-tui/src/editor/input.rs](crates/pa-tui/src/editor/input.rs)
- [crates/pa-tui/src/editor/mod.rs](crates/pa-tui/src/editor/mod.rs)
- [crates/pa-tui/src/enhanced_keys.rs](crates/pa-tui/src/enhanced_keys.rs)
- [crates/pa-tui/src/exit_restore.rs](crates/pa-tui/src/exit_restore.rs)
- [crates/pa-tui/src/input.rs](crates/pa-tui/src/input.rs)
- [crates/pa-tui/src/osc133.rs](crates/pa-tui/src/osc133.rs)
- [crates/pa-tui/src/sequence_guard.rs](crates/pa-tui/src/sequence_guard.rs)
- [crates/pa-tui/src/sequence_guard/tests.rs](crates/pa-tui/src/sequence_guard/tests.rs)
- [crates/pa-tui/src/session_ui/keys.rs](crates/pa-tui/src/session_ui/keys.rs)
- [crates/pa-tui/src/session_ui/window.rs](crates/pa-tui/src/session_ui/window.rs)
- [crates/pa-tui/src/snapshot.rs](crates/pa-tui/src/snapshot.rs)
- [crates/pa-tui/src/view/lazy.rs](crates/pa-tui/src/view/lazy.rs)
- [crates/pa-tui/tests/transcript_window_headless.rs](crates/pa-tui/tests/transcript_window_headless.rs)
- [vendor/crossterm/PRIME_AGENT_PATCH.md](vendor/crossterm/PRIME_AGENT_PATCH.md)
- [vendor/crossterm/src/event/source/unix/mio.rs](vendor/crossterm/src/event/source/unix/mio.rs)
- [vendor/crossterm/src/event/source/windows.rs](vendor/crossterm/src/event/source/windows.rs)
- [vendor/crossterm/src/event/sys/unix/parse.rs](vendor/crossterm/src/event/sys/unix/parse.rs)
- [vendor/crossterm/src/event/sys/windows/parse.rs](vendor/crossterm/src/event/sys/windows/parse.rs)

</details>



This page provides a detailed technical exploration of the enhanced input handling, key parsing, autocomplete, and editor components integral to the Prime Agent TUI (`pa-tui` crate). It covers advanced keyboard protocols, sequence guarding for escape codes, the paste-aware input component, session UI key bindings, autocomplete (`AutocompleteProvider`, `@` fuzzy file search, and slash commands), prompt stashing, history navigation, and vendored patches to crossterm terminal handling.

---

## Purpose and Scope

This section focuses on the low-level and mid-level mechanisms managing terminal keyboard, mouse input, and textual editing in `pa-tui`, specifically:
- Enhanced key input modes (`crates/pa-tui/src/enhanced_keys.rs`), including the kitty keyboard protocol, `modifyOtherKeys` fallback, and bracketed paste.
- The `SequenceGuard` (`crates/pa-tui/src/sequence_guard.rs`) which buffers one-byte escapes to fix crossterm’s trailing `ESC` sequence defect.
- The `input` module (`crates/pa-tui/src/input.rs`) responsible for the global terminal reader thread and `ReaderInput` classification.
- The `Editor` component (`crates/pa-tui/src/editor/mod.rs` and `crates/pa-tui/src/editor/input.rs`) handling multi-line editing, key bindings, undo/redo, and selection.
- The autocomplete subsystem (`crates/pa-tui/src/autocomplete.rs` and `crates/pa-tui/src/autocomplete/fuzzy_file_search.rs`), supplying synchronous slash commands and background `@` file walks.
- Vendored crossterm modifications (`vendor/crossterm/PRIME_AGENT_PATCH.md`) for robust UNIX key and CSI parsing, and Windows console input handling.

---

## Enhanced Keyboard Protocol Parsing and Terminal States

The `pa-tui::enhanced_keys` module implements advanced terminal input modes beyond default crossterm behavior, porting the TypeScript terminal stack’s (`TS`) approach:
- Bracketed paste mode (`ESC[?2004h`) so multi-line pastes arrive as a single chunk (`ReaderInput::BurstPaste`) instead of triggering premature line submissions [crates/pa-tui/src/enhanced_keys.rs:81-82]().
- The Kitty keyboard protocol (`ESC[>7u`), enabling escape code disambiguation, event type reporting, and alternate key reporting [crates/pa-tui/src/enhanced_keys.rs:84]().
- An xterm `modifyOtherKeys` mode 2 fallback (`ESC[>4;2m`) for non-kitty terminals [crates/pa-tui/src/enhanced_keys.rs:114]().

### Timed Query and Terminal Detection
A probe thread queries terminal capabilities at startup:
- It waits up to 250ms for a terminal reply. Replies within 150ms enable kitty mode [crates/pa-tui/src/enhanced_keys.rs:118-119]().
- The probe uses a patched crossterm poll loop waking every `POLL_TIMEOUT_MS` (10ms) to share process-global locks without starving early typed input [vendor/crossterm/PRIME_AGENT_PATCH.md:5]().

```mermaid
graph TD
  TS_ProbeThread["pa-tui::enhanced_keys (probe thread)"]
  CrosstermPoll["crossterm::event::poll_opt"]
  KittyReply["Kitty Flags Reply"]
  FallbackTimer["150ms Fallback Timer"]
  ModifyOtherKeys["ModifyOtherKeys Mode 2"]

  TS_ProbeThread --> CrosstermPoll
  CrosstermPoll --> KittyReply
  KittyReply --> TS_ProbeThread
  FallbackTimer --on timeout--> ModifyOtherKeys
```

Sources: [`crates/pa-tui/src/enhanced_keys.rs:1-120`](), [`vendor/crossterm/PRIME_AGENT_PATCH.md:1-64`]()

---

## Sequence Guard: Escape Sequence Buffering and Repair

The `SequenceGuard` module addresses a defect in crossterm where read boundaries ending exactly on a single `ESC` byte commit it prematurely as a standalone Escape event.

- **PendingEscape Buffer:** Holds pending `ESC` keys for up to 10ms (`HOLD`) awaiting continuation bytes [crates/pa-tui/src/sequence_guard.rs:10-11]().
- **`feed()` and `flush_expired()`:** Ingest incoming terminal events and decide whether to buffer or emit [crates/pa-tui/src/sequence_guard.rs:100-101]().
- **Sequence Classification:** Identifies complete CSI/SGR escape sequences, mouse reports, and drops malformed prefixes [crates/pa-tui/src/sequence_guard.rs:100-101]().

```mermaid
graph LR
  RawEvents["Raw Terminal Events"]
  SequenceGuard["SequenceGuard"]
  PendingEscape["PendingEscape Buffer"]
  Timeout["10ms Deadline Timer"]
  IsCompleteSeq["is_complete_sequence?"]
  OutputEvents["Emitted Events / Mouse Reports"]

  RawEvents --> SequenceGuard
  SequenceGuard --> PendingEscape
  PendingEscape --> IsCompleteSeq
  IsCompleteSeq -->|Yes| OutputEvents
  IsCompleteSeq -->|No| PendingEscape
  Timeout --> SequenceGuard
```

Sources: [`crates/pa-tui/src/sequence_guard.rs:1-80`]()

---

## Input Component and Paste-Aware Reader

The `input` module manages the process-global terminal input reader thread. Surfaces hand off the terminal by joining the previous reader before starting a new one [crates/pa-tui/src/input.rs:1-4]().

- **`spawn_paste_aware_reader`:** Launches a background thread running `spawn_reader` [crates/pa-tui/src/input.rs:89-94]().
- **`ReaderInput` Enum:** Represents parsed terminal data:
  ```rust
  pub(crate) enum ReaderInput {
      Event(Event),
      Mouse(crate::mouse::MouseEvent),
      BurstPaste(String),
      ChunkEnd,
  }
  ```
  [crates/pa-tui/src/input.rs:75-83]()
- **Stop and Wake Protocol:** Uses an `AtomicBool` stop flag and crossterm `Waker` to break parked polls immediately on teardown or handoff via `request_reader_stop()` [crates/pa-tui/src/input.rs:59-71]().

```mermaid
graph LR
  Terminal["Terminal Device / TTY"]
  CrosstermRead["crossterm::event::read"]
  SequenceGuard["SequenceGuard"]
  ReaderInputEnum["ReaderInput: Event | Mouse | BurstPaste | ChunkEnd"]
  SessionReader["spawn_paste_aware_reader"]
  SessionUi["SessionUi / App Event Loop"]

  Terminal --> CrosstermRead --> SequenceGuard --> ReaderInputEnum --> SessionReader --> SessionUi
```

Sources: [`crates/pa-tui/src/input.rs:1-151`]()

---

## Editor, Key Bindings, and Command Dispatch

The `Editor` component (`crates/pa-tui/src/editor/mod.rs`) manages multi-line text buffers, cursor positioning, history navigation, selection, undo/redo stacks, and kill-ring integration.

- **Key Dispatch (`crates/pa-tui/src/editor/input.rs`)**: Maps key inputs against the loaded `KeybindingsManager` rules (`TUI_KEYBINDINGS`) [crates/pa-tui/src/editor/input.rs:1-100]().
- **Undo / Redo / KillRing**: Maintains snapshots of editor state for rollback and edit memory [crates/pa-tui/src/editor/mod.rs:100-101]().
- **Selection**: Supports shift-motion anchors for text cutting, copying, and clipboard dispatch (`EditorEvent::ClipboardWrite`) [crates/pa-tui/src/editor/mod.rs:102-103]().

Sources: [`crates/pa-tui/src/editor/mod.rs:1-120`](), [`crates/pa-tui/src/editor/input.rs:1-100`](), [`crates/pa-tui/src/app.rs:130-181`]()

---

## Autocomplete System and Fuzzy File Search

The autocomplete subsystem (`crates/pa-tui/src/autocomplete.rs`) defines the `AutocompleteProvider` trait and powers interactive slash-command completion and file paths.

- **`AutocompleteProvider` Trait:** Synchronous contract implemented by `CombinedAutocompleteProvider` to supply `Suggestions` and apply completions [crates/pa-tui/src/autocomplete.rs:58-91]().
- **Slash Commands (`get_slash_command_context`)**: Identifies whether the cursor sits in a command name (`/name`) or argument position (`/command args`). Filters commands fuzzily using `SlashCommandRegistry` [crates/pa-tui/src/autocomplete.rs:116-170]().
- **`@` Fuzzy File Search (`crates/pa-tui/src/autocomplete/fuzzy_file_search.rs`)**: Executes an asynchronous walk using the `ignore` crate (respecting `.git` pruning and gitignore rules) on a background thread. Results are streamed back through an `mpsc` receiver managed by `FileSearch` [crates/pa-tui/src/autocomplete/fuzzy_file_search.rs:1-68]().

```mermaid
graph TD
  EditorInput["Editor Input / Edit Event"]
  GetSlashContext["get_slash_command_context"]
  CombinedProvider["CombinedAutocompleteProvider"]
  SlashRegistry["SlashCommandRegistry"]
  FileSearchWalk["FileSearch (Background ignore walk)"]
  AutocompleteState["AutocompleteState (Suggestions Overlay)"]

  EditorInput --> GetSlashContext
  GetSlashContext --> CombinedProvider
  CombinedProvider -->|Slash Command| SlashRegistry
  CombinedProvider -->|Symbol / File| FileSearchWalk
  SlashRegistry --> AutocompleteState
  FileSearchWalk --> AutocompleteState
```

Sources: [`crates/pa-tui/src/autocomplete.rs:1-91`](), [`crates/pa-tui/src/autocomplete/fuzzy_file_search.rs:1-57`](), [`crates/pa-tui/src/editor/autocomplete.rs:1-168`]()

---

## Prompt Stash and History Navigation

Command history and prompt stashing are integrated directly into the editor and session UI keymaps:
- Navigates previous command buffers using history indices (`history`, `history_index`) [crates/pa-tui/src/editor/mod.rs:104-105]().
- Integrates with prompt stash modules to temporarily store drafting state during deep refactoring or navigation.

Sources: [`crates/pa-tui/src/editor/mod.rs:29-128`]()

---

## Vendored Crossterm Patches

The `vendor/crossterm/PRIME_AGENT_PATCH.md` details several modifications made to the vendored `crossterm` crate to enhance input handling and terminal compatibility:

- **Keyboard-probe timeout patch:** Reduces the kitty/DA1 support query's answer window to 250ms (from 2000ms) and uses 10ms poll slices to prevent starvation of app key reads [vendor/crossterm/PRIME_AGENT_PATCH.md:1-5]().
- **Additive exports for edge-driven app reader:** Exposes `event::poll_opt`, `event::waker`, and `Waker` type for the app's single input-reader thread to enable edge-driven parking [vendor/crossterm/PRIME_AGENT_PATCH.md:7-35]().
- **Verdict time per terminal class:** Characterizes probe conclusion times for kitty, DA1-answering non-kitty, and silent PTY terminals, justifying the 250ms deadline for remote SSH scenarios [vendor/crossterm/PRIME_AGENT_PATCH.md:37-63]().
- **Every readiness token of a poll is handled:** Fixes `src/event/source/unix/mio.rs` to process all events from a single poll, preventing loss of events like resize or keystrokes [vendor/crossterm/PRIME_AGENT_PATCH.md:65-74]().
- **Zero-timeout poll serves every queued console record on Windows:** Modifies `src/event/source/windows.rs` to drain all console input records during a `poll(Duration::ZERO)`, preventing split pastes on Windows [vendor/crossterm/PRIME_AGENT_PATCH.md:76-84]().
- **Alt+numpad characters are presses on Windows:** Ensures `src/event/sys/windows/parse.rs` reports Alt+numpad characters as key presses, not releases, to preserve them for consumers [vendor/crossterm/PRIME_AGENT_PATCH.md:86-90]().

Sources: [`vendor/crossterm/PRIME_AGENT_PATCH.md:1-90`](), [`vendor/crossterm/src/event/sys/windows/parse.rs`](), [`vendor/crossterm/src/event/source/windows.rs`](), [`vendor/crossterm/src/event/source/unix/mio.rs`]()

---

## Summary Table: Key Classes and Entities

| Entity | Location | Role |
|---|---|---|
| `EnhancedKeys` | `crates/pa-tui/src/enhanced_keys.rs` | Kitty keyboard protocol probing and bracketed paste |
| `SequenceGuard` | `crates/pa-tui/src/sequence_guard.rs` | Escape sequence buffering and leak repair |
| `spawn_paste_aware_reader` | `crates/pa-tui/src/input.rs` | Terminal reader managing buffered events and thread coordination |
| `Editor` | `crates/pa-tui/src/editor/mod.rs` | Multi-line text editor state, selection, undo/redo |
| `AutocompleteProvider` | `crates/pa-tui/src/autocomplete.rs` | Suggestion provider contract for slash commands and paths |
| `FileSearch` | `crates/pa-tui/src/autocomplete/fuzzy_file_search.rs` | Background `@` fuzzy file search thread and walk builder |
| Vendored Crossterm Patches | `vendor/crossterm/PRIME_AGENT_PATCH.md` | Low-level terminal byte event parsing and input handling fixes |

---

# Diagrams Bridging Natural Language and Code Entities

### 1. Terminal Input Flow to Editor and Autocomplete

```mermaid
graph LR
  Terminal["Terminal Input Stream"]
  InputModule["pa-tui::input::spawn_paste_aware_reader"]
  SequenceGuard["pa-tui::sequence_guard::SequenceGuard"]
  AppRun["pa-tui::app::run_app"]
  EditorComp["pa-tui::editor::Editor"]
  AutocompleteProvider["pa-tui::autocomplete::CombinedAutocompleteProvider"]

  Terminal --> InputModule
  InputModule --> SequenceGuard
  SequenceGuard --> AppRun
  AppRun --> EditorComp
  EditorComp --> AutocompleteProvider
```
Sources: [`crates/pa-tui/src/input.rs:75-151`](), [`crates/pa-tui/src/app.rs:130-145`](), [`crates/pa-tui/src/editor/mod.rs:118-128`](), [`crates/pa-tui/src/autocomplete.rs:58-91`]()

### 2. Autocomplete and Fuzzy Search Dispatch

```mermaid
graph TD
  EditorInput["Editor::handle_input"]
  EditorAutocomplete["pa-tui::editor::autocomplete::request_autocomplete"]
  FileSearchSpawn["pa-tui::autocomplete::fuzzy_file_search::spawn"]
  IgnoreWalk["ignore::WalkBuilder (fd-like walk)"]
  SuggestionsOverlay["pa-tui::autocomplete::Suggestions"]

  EditorInput --> EditorAutocomplete
  EditorAutocomplete --> FileSearchSpawn
  FileSearchSpawn --> IgnoreWalk
  IgnoreWalk --> SuggestionsOverlay
```
Sources: [`crates/pa-tui/src/editor/autocomplete.rs:138-168`](), [`crates/pa-tui/src/autocomplete/fuzzy_file_search.rs:48-57`](), [`crates/pa-tui/src/autocomplete.rs:35-39`]()

---

# Page: Interactive Session UI

# Interactive Session UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/src/client_settings.rs](crates/pa-cli/src/client_settings.rs)
- [crates/pa-cli/src/interactive_mode/telemetry.rs](crates/pa-cli/src/interactive_mode/telemetry.rs)
- [crates/pa-cli/tests/interactive_daemon_e2e.rs](crates/pa-cli/tests/interactive_daemon_e2e.rs)
- [crates/pa-core/src/session/manager/lifecycle.rs](crates/pa-core/src/session/manager/lifecycle.rs)
- [crates/pa-core/src/session_engine/state_restore_notice.rs](crates/pa-core/src/session_engine/state_restore_notice.rs)
- [crates/pa-core/tests/kernel_snapshot_resume.rs](crates/pa-core/tests/kernel_snapshot_resume.rs)
- [crates/pa-daemon/tests/supervisor_e2e/tool_results.rs](crates/pa-daemon/tests/supervisor_e2e/tool_results.rs)
- [crates/pa-telemetry/src/catalog.rs](crates/pa-telemetry/src/catalog.rs)
- [crates/pa-telemetry/src/events.rs](crates/pa-telemetry/src/events.rs)
- [crates/pa-telemetry/src/lib.rs](crates/pa-telemetry/src/lib.rs)
- [crates/pa-tui/src/client_settings.rs](crates/pa-tui/src/client_settings.rs)
- [crates/pa-tui/src/daemon_client.rs](crates/pa-tui/src/daemon_client.rs)
- [crates/pa-tui/src/daemon_client/tests.rs](crates/pa-tui/src/daemon_client/tests.rs)
- [crates/pa-tui/src/direct_transport.rs](crates/pa-tui/src/direct_transport.rs)
- [crates/pa-tui/src/interactive.rs](crates/pa-tui/src/interactive.rs)
- [crates/pa-tui/src/interactive/headless.rs](crates/pa-tui/src/interactive/headless.rs)
- [crates/pa-tui/src/interactive/onboarding.rs](crates/pa-tui/src/interactive/onboarding.rs)
- [crates/pa-tui/src/interactive/render.rs](crates/pa-tui/src/interactive/render.rs)
- [crates/pa-tui/src/interactive/run.rs](crates/pa-tui/src/interactive/run.rs)
- [crates/pa-tui/src/session_ui.rs](crates/pa-tui/src/session_ui.rs)
- [crates/pa-tui/src/session_ui/apply.rs](crates/pa-tui/src/session_ui/apply.rs)
- [crates/pa-tui/src/session_ui/commands.rs](crates/pa-tui/src/session_ui/commands.rs)
- [crates/pa-tui/src/session_ui/factory.rs](crates/pa-tui/src/session_ui/factory.rs)
- [crates/pa-tui/src/session_ui/lifecycle.rs](crates/pa-tui/src/session_ui/lifecycle.rs)
- [crates/pa-tui/src/session_ui/prompt.rs](crates/pa-tui/src/session_ui/prompt.rs)
- [crates/pa-tui/src/snapshot/tool_fold.rs](crates/pa-tui/src/snapshot/tool_fold.rs)
- [crates/pa-tui/src/tool_card/bash.rs](crates/pa-tui/src/tool_card/bash.rs)
- [crates/pa-tui/src/tool_card/generic.rs](crates/pa-tui/src/tool_card/generic.rs)
- [crates/pa-tui/tests/anthropic_warning_lifecycle_headless.rs](crates/pa-tui/tests/anthropic_warning_lifecycle_headless.rs)
- [crates/pa-tui/tests/chat_detail_persist_headless.rs](crates/pa-tui/tests/chat_detail_persist_headless.rs)
- [crates/pa-tui/tests/daemon_rejection_headless.rs](crates/pa-tui/tests/daemon_rejection_headless.rs)
- [crates/pa-tui/tests/dock_arrows_headless.rs](crates/pa-tui/tests/dock_arrows_headless.rs)
- [crates/pa-tui/tests/dock_panel_exit_focus_headless.rs](crates/pa-tui/tests/dock_panel_exit_focus_headless.rs)
- [crates/pa-tui/tests/esc_repeat_ladder_headless.rs](crates/pa-tui/tests/esc_repeat_ladder_headless.rs)
- [crates/pa-tui/tests/factory_command_headless.rs](crates/pa-tui/tests/factory_command_headless.rs)
- [crates/pa-tui/tests/nightly_command_headless.rs](crates/pa-tui/tests/nightly_command_headless.rs)
- [crates/pa-tui/tests/prompt_history_nav_headless.rs](crates/pa-tui/tests/prompt_history_nav_headless.rs)
- [crates/pa-tui/tests/settings_menu_headless.rs](crates/pa-tui/tests/settings_menu_headless.rs)
- [crates/pa-tui/tests/skills_menu_headless.rs](crates/pa-tui/tests/skills_menu_headless.rs)
- [crates/pa-tui/tests/tray_prompt_down_headless.rs](crates/pa-tui/tests/tray_prompt_down_headless.rs)

</details>



## Purpose and Scope

This page documents the interactive TUI surface in `pa-tui`: how an interactive run is opened, how `SessionUi` represents a session attached through `DaemonClient`, and how the UI handles commands, streamed-event support, terminal chrome, transport, and timing. The interactive module supports both a crossterm terminal and a headless plan through the same session loop. [crates/pa-tui/src/interactive.rs:1-5]()

Sources: [crates/pa-tui/src/interactive.rs:1-5]()

## 1. Interactive Run Loop

The public entry points `run_interactive`, `run_interactive_agents_view_open`, and `run_interactive_origin_open` select a `SessionOpenRoute` and delegate to `run_interactive_route`. The route distinguishes a one-attempt CLI open from agents-view and origin opens, which are designed to wait through a daemon update restart and retry. [crates/pa-tui/src/interactive/run.rs:54-105]()

`run_interactive_route` tracks whether the run owns a terminal and whether its surface mounted. If the surface returns an error, it restores the terminal only when the run is in terminal mode and the surface mounted or an alternate screen is active. Headless runs therefore do not invoke terminal restoration on this error path. [crates/pa-tui/src/interactive/run.rs:108-132]()

`MIN_RENDER_INTERVAL`, `SPINNER_INTERVAL_MS`, and `QUIET_TICK_INTERVAL` set separate timing concerns: a minimum render interval, an 80 ms spinner cadence, and the input-idle interval used by the quiet tick. `next_spinner_deadline` computes the next spinner boundary from the elapsed time modulo the spinner interval. `HEADLESS_SETTLE_TIMEOUT_MS` bounds the headless exit gate after `UiInput::HeadlessDone`. [crates/pa-tui/src/interactive/run.rs:15-38]()

### Interactive Run: Names and Code Entities

```mermaid
flowchart TD
    CLI["run_interactive"] --> ROUTE["run_interactive_route"]
    AGENTS["run_interactive_agents_view_open"] --> ROUTE
    ORIGIN["run_interactive_origin_open"] --> ROUTE
    ROUTE --> OPEN["SessionOpenRoute"]
    OPEN --> SURFACE["run_interactive_surface"]
    SURFACE --> UI["SessionUi"]
    SURFACE --> RENDER["Renderer"]
    SURFACE --> INPUT["UiInput"]
    ROUTE --> GUARD["surface_mounted and owns_terminal"]
    GUARD --> RESTORE["exit_restore::restore_terminal"]
```

Sources: [crates/pa-tui/src/interactive/run.rs:54-76](), [crates/pa-tui/src/interactive/run.rs:79-105](), [crates/pa-tui/src/interactive/run.rs:108-132](), [crates/pa-tui/src/interactive/render.rs:82-102](), [crates/pa-tui/src/interactive.rs:63-79]()

### Timing Constants

| Symbol | Role |
|---|---|
| `HEADLESS_SETTLE_TIMEOUT_MS` | Bounds the headless exit gate after `UiInput::HeadlessDone`. [crates/pa-tui/src/interactive/run.rs:15-17]() |
| `MIN_RENDER_INTERVAL` | Minimum render interval. [crates/pa-tui/src/interactive/run.rs:19-19]() |
| `SPINNER_INTERVAL_MS` | Spinner wall-clock cadence. [crates/pa-tui/src/interactive/run.rs:20-21]() |
| `QUIET_TICK_INTERVAL` | Idle window before the quiet tick materializes parked work. [crates/pa-tui/src/interactive/run.rs:22-23]() |

Sources: [crates/pa-tui/src/interactive/run.rs:15-23]()

## 2. `SessionUi`: Apply, Commands, and Lifecycle

`SessionUi` is the per-session UI state and daemon-client side of an attached session. Its module is divided into focused concerns, including `apply`, `commands`, `lifecycle`, `prompt`, `sessions_fork`, and `stream`; rendering itself belongs to view modules. [crates/pa-tui/src/session_ui.rs:1-23]()

The state includes the `DaemonClient`, active and persisted session identifiers, attach event generation and sequence values, and session/UI state such as turn activity, streaming index, pending tools, and the most recent assistant text. [crates/pa-tui/src/session_ui.rs:149-163]() [crates/pa-tui/src/session_ui/lifecycle.rs:56-123]()

### 2.1. Event Application (`apply.rs`)

The `apply` module is described as the streamed-event pump for client events, turn updates, assistant/tool rows, compaction aborts, and telemetry. [crates/pa-tui/src/session_ui/apply.rs:1-7]()

For turn aborts, `SessionUi::abort_turn` runs the request in a spawned task rather than waiting on the UI loop. It prefers `DaemonCommand::AbortAndSendQueued` when the client advertises `abort_and_send_queued`, falls back to `Abort` if the daemon rejects that capability-specific command, and sends a note if the abort request fails. [crates/pa-tui/src/session_ui/apply.rs:19-59]()

`SessionUi::abort_compaction` also runs outside the UI loop. It deliberately uses `request_ok_via_supervisor` even when a direct link serves the session, because the direct link may be the wedged worker. Failed requests are returned through a `CompactionAbortNote`; `apply_compaction_abort_outcome` ignores notes for another session or a stale compaction generation, and records an error note and clears the matching compaction loader on failure. [crates/pa-tui/src/session_ui/apply.rs:61-103]()

The module’s scroll, selection-copy, and click tracking methods emit only the first corresponding interaction per run, using spawned telemetry tasks so those interactions do not wait for a telemetry flush. [crates/pa-tui/src/session_ui/apply.rs:109-148]()

Sources: [crates/pa-tui/src/session_ui/apply.rs:1-7](), [crates/pa-tui/src/session_ui/apply.rs:19-59](), [crates/pa-tui/src/session_ui/apply.rs:61-103](), [crates/pa-tui/src/session_ui/apply.rs:109-148]()

### 2.2. Command Handling (`commands.rs`)

`SessionUi::handle_slash` parses a slash command with `parse_slash_command` and consults the built-in `SlashCommandRegistry`. It handles `/help`, `/list`, `/switch`, and `/exit` locally. Session-execution commands are sent as prompts; client-execution commands are delegated to `dispatch_client_command`. The selected `SubmitBehavior` is passed through, preserving the prompt’s submission lane. [crates/pa-tui/src/session_ui/commands.rs:10-19]() [crates/pa-tui/src/session_ui/commands.rs:20-63]() [crates/pa-tui/src/session_ui/commands.rs:85-97]()

A bare `/skill:<name>` is not submitted: the handler restores the draft with a trailing space and shows guidance to add a request. Unknown commands either receive a suggestion error or pass through as prompts; names longer than 64 characters also pass through as prompts. [crates/pa-tui/src/session_ui/commands.rs:24-35]() [crates/pa-tui/src/session_ui/commands.rs:65-82]()

`start_new_session` creates a session, attaches it with `DockFold::Fresh`, rebuilds the view, clears editor history and text, and adds a status note. [crates/pa-tui/src/session_ui/commands.rs:100-115]()

Sources: [crates/pa-tui/src/session_ui/commands.rs:10-19](), [crates/pa-tui/src/session_ui/commands.rs:20-63](), [crates/pa-tui/src/session_ui/commands.rs:65-97](), [crates/pa-tui/src/session_ui/commands.rs:100-115]()

### 2.3. Lifecycle Management (`lifecycle.rs`)

`SessionUi::open` chooses a session identifier based on `SessionSelection`: it creates a new session for `New`, creates one for `NewChild`, uses the supplied active ID for `Attach`, and creates from the selected saved session for `Resume`. For `NewChild`, scoped-agent creation telemetry is spawned without delaying the open. [crates/pa-tui/src/interactive.rs:63-79]() [crates/pa-tui/src/session_ui/lifecycle.rs:14-51]()

Opening also creates an unbounded `PromptOrder` channel and spawns `prompt_submit_worker`. The new `SessionUi` is initialized with the client, session identifiers, attach cursor state, model and settings selections, update channels, activity state, and turn/stream state. [crates/pa-tui/src/session_ui/lifecycle.rs:52-76]() [crates/pa-tui/src/session_ui/lifecycle.rs:105-143]()

The session-selection data model also supports attaching to a live session by active session ID and resuming from a saved file path. `SessionSelection::open_summary` prefers `activeSessionId`, falling back to `sessionFile`, and returns `None` if neither is available. [crates/pa-tui/src/interactive.rs:63-95]()

Sources: [crates/pa-tui/src/interactive.rs:63-95](), [crates/pa-tui/src/session_ui/lifecycle.rs:14-51](), [crates/pa-tui/src/session_ui/lifecycle.rs:52-76](), [crates/pa-tui/src/session_ui/lifecycle.rs:105-143]()

### 2.4. Session Forking and Tree Navigation (`sessions_fork.rs`)

`session_ui.rs` declares `sessions_fork` as one of the `SessionUi` submodules and imports its `create_session` and `terminal_columns` helpers. [crates/pa-tui/src/session_ui.rs:17-20]() [crates/pa-tui/src/session_ui.rs:45-45]()

The available source excerpts do not show the implementations of the tree selector, navigation, or fork operations. Those behaviors are therefore not detailed here.

Sources: [crates/pa-tui/src/session_ui.rs:17-20](), [crates/pa-tui/src/session_ui.rs:45-45]()

### Session Lifecycle: Names and Code Entities

```mermaid
flowchart LR
    SELECT["SessionSelection"] --> OPEN["SessionUi::open"]
    OPEN --> NEW["create_session"]
    OPEN --> ATTACH["SessionSelection::Attach"]
    OPEN --> RESUME["SessionSelection::Resume"]
    OPEN --> ORDERS["PromptOrder channel"]
    ORDERS --> WORKER["prompt_submit_worker"]
    OPEN --> STATE["SessionUi"]
    STATE --> CLIENT["DaemonClient"]
    STATE --> VIEW["AgentView"]
```

Sources: [crates/pa-tui/src/interactive.rs:63-95](), [crates/pa-tui/src/session_ui/lifecycle.rs:14-55](), [crates/pa-tui/src/session_ui/lifecycle.rs:56-76]()

## 3. Custom Messages and UI Chrome

### 3.1. Custom Messages

`SessionUi::apply_background_note` forwards background text to `self.note`. The compaction-abort outcome path uses the same note mechanism to surface a failure in the view. [crates/pa-tui/src/session_ui/apply.rs:87-107]()

The command handler also uses `self.note` for local feedback, including help text, invalid command usage, and session-creation status. [crates/pa-tui/src/session_ui/commands.rs:37-63]() [crates/pa-tui/src/session_ui/commands.rs:100-115]()

Sources: [crates/pa-tui/src/session_ui/apply.rs:87-107](), [crates/pa-tui/src/session_ui/commands.rs:37-63](), [crates/pa-tui/src/session_ui/commands.rs:100-115]()

### 3.2. UI Chrome

`apply_startup_chrome` seeds an `AgentView` with the version and working directory, derives the displayed chat name from the working directory, sets the session-management hint from `no_session`, copies the session RLM depth into the tray, and mounts a default activity dock. [crates/pa-tui/src/interactive/render.rs:30-39]()

The `Renderer` separates terminal rendering from headless rendering. Terminal mode holds the terminal, mouse setting, input sender, and exit guard; headless mode holds frame dimensions, captured frames, and a render count. [crates/pa-tui/src/interactive/render.rs:82-102]()

`TerminalHandoff` connects the suspend interface to the renderer: `stop` calls `Renderer::suspend`, and `resume` calls `Renderer::resume`. [crates/pa-tui/src/interactive/render.rs:104-119]()

Sources: [crates/pa-tui/src/interactive/render.rs:30-39](), [crates/pa-tui/src/interactive/render.rs:82-119]()

### Chrome and Render Entities

```mermaid
flowchart TD
    OPTIONS["InteractiveOptions"] --> STARTUP["apply_startup_chrome"]
    STARTUP --> VIEW["AgentView"]
    STARTUP --> VERSION["view.chrome.version"]
    STARTUP --> CWD["view.chrome.cwd"]
    STARTUP --> NAME["view.chrome.chat_name"]
    STARTUP --> MANAGE["view.chrome.show_manage"]
    STARTUP --> DOCK["view.chrome.activity"]
    VIEW --> RENDERER["Renderer"]
    RENDERER --> TERMINAL["Renderer::Terminal"]
    RENDERER --> HEADLESS["Renderer::Headless"]
    HANDOFF["TerminalHandoff"] --> SUSPEND["Renderer::suspend"]
    HANDOFF --> RESUME["Renderer::resume"]
```

Sources: [crates/pa-tui/src/interactive/render.rs:30-39](), [crates/pa-tui/src/interactive/render.rs:82-119]()

## 4. `DaemonClient` and Direct Transport

The interactive session module imports `DaemonClient` and `DaemonClientEvent`, while `SessionUi` stores a `DaemonClient` as session state. The available excerpts establish the client’s role in the UI-to-daemon path, but do not include the `daemon_client.rs` implementation details for its JSONL reader, response matching, or event routing. [crates/pa-tui/src/interactive.rs:13-22]() [crates/pa-tui/src/session_ui.rs:149-152]()

### 4.1. Direct Transport

`direct_transport.rs` describes a logical daemon connection split across two sockets: session-plane commands and events use the session worker socket, while other traffic continues to the supervisor. Its stated design is to preserve an attached client’s session stream through supervisor death; failures to establish the direct link degrade to supervisor routing. [crates/pa-tui/src/direct_transport.rs:1-6]()

The direct path is capability-gated by `direct_peer_transport`. A `DirectLink` records its active session ID, worker socket path, private owner identity, writer, and liveness state. `DirectState` retains the event sender and optional live link, can install or drop a link, and exposes the session ID only for a live link. [crates/pa-tui/src/direct_transport.rs:32-47]() [crates/pa-tui/src/direct_transport.rs:65-119]() [crates/pa-tui/src/direct_transport.rs:164-174]()

Before connecting, `read_session_transport_ticket` deserializes and validates the ticket’s purpose, required fields, target session, expiry, and socket identity. `connect_direct` connects to the worker socket, performs the hello and `peer_auth` handshake, and starts reader and writer pumps. [crates/pa-tui/src/direct_transport.rs:130-162]() [crates/pa-tui/src/direct_transport.rs:176-183]()

The UI’s compaction-abort request intentionally bypasses that direct path and goes through the supervisor with `request_ok_via_supervisor`. [crates/pa-tui/src/session_ui/apply.rs:61-76]()

### Transport Routing: Names and Code Entities

```mermaid
flowchart LR
    UI["SessionUi"] --> CLIENT["DaemonClient"]
    CLIENT --> SUPERVISOR["supervisor socket"]
    SUPERVISOR --> CAPABILITY["direct_peer_transport"]
    CAPABILITY --> TICKET["DaemonPeerTransportTicket"]
    TICKET --> VALIDATE["read_session_transport_ticket"]
    VALIDATE --> CONNECT["connect_direct"]
    CONNECT --> LINK["DirectLink"]
    LINK --> WORKER["session worker socket"]
    LINK --> EVENTS["DaemonClientEvent"]
    CLIENT --> FALLBACK["supervisor routing on direct-link failure"]
    UI --> ABORT["AbortCompaction"]
    ABORT --> VIA["request_ok_via_supervisor"]
    VIA --> SUPERVISOR
```

Sources: [crates/pa-tui/src/session_ui.rs:149-152](), [crates/pa-tui/src/direct_transport.rs:1-6](), [crates/pa-tui/src/direct_transport.rs:32-47](), [crates/pa-tui/src/direct_transport.rs:130-183](), [crates/pa-tui/src/session_ui/apply.rs:61-76]()

## 5. Streaming Tick Behavior

The run-loop timing constants distinguish rendering cadence from spinner cadence and quiet-tick timing. `MIN_RENDER_INTERVAL` is 16 ms; the spinner uses an 80 ms wall-clock cadence; and `QUIET_TICK_INTERVAL` is 50 ms. [crates/pa-tui/src/interactive/run.rs:19-23]()

`next_spinner_deadline` uses the time elapsed since the spinner started, reduced modulo `SPINNER_INTERVAL_MS`, to calculate the next phase boundary. Its remainder-based arithmetic keeps the phase calculation bounded. [crates/pa-tui/src/interactive/run.rs:25-38]()

The run-loop source describes the quiet tick as the input-idle window before parked work is materialized, and the spinner deadline as a wake needed while a quiet turn waits out its stream. The available excerpt does not include the loop’s select branches or the complete event/tick scheduling logic, so it does not support a more detailed account of streaming fairness or starvation handling. [crates/pa-tui/src/interactive/run.rs:22-29]()

Sources: [crates/pa-tui/src/interactive/run.rs:19-38]()

---

# Page: Agents View and Pickers

# Agents View and Pickers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-tui/README.md](crates/pa-tui/README.md)
- [crates/pa-tui/src/agents_view.rs](crates/pa-tui/src/agents_view.rs)
- [crates/pa-tui/src/agents_view/data_input.rs](crates/pa-tui/src/agents_view/data_input.rs)
- [crates/pa-tui/src/agents_view/heartbeats.rs](crates/pa-tui/src/agents_view/heartbeats.rs)
- [crates/pa-tui/src/agents_view/render.rs](crates/pa-tui/src/agents_view/render.rs)
- [crates/pa-tui/src/agents_view/session_activity.rs](crates/pa-tui/src/agents_view/session_activity.rs)
- [crates/pa-tui/src/agents_view/tests.rs](crates/pa-tui/src/agents_view/tests.rs)
- [crates/pa-tui/src/agents_view/tests/activity_lines.rs](crates/pa-tui/src/agents_view/tests/activity_lines.rs)
- [crates/pa-tui/src/agents_view/tests/delete_stop.rs](crates/pa-tui/src/agents_view/tests/delete_stop.rs)
- [crates/pa-tui/src/agents_view/tests/empty_sessions.rs](crates/pa-tui/src/agents_view/tests/empty_sessions.rs)
- [crates/pa-tui/src/agents_view/tests/entry_anchor.rs](crates/pa-tui/src/agents_view/tests/entry_anchor.rs)
- [crates/pa-tui/src/agents_view/tests/heartbeat_badge.rs](crates/pa-tui/src/agents_view/tests/heartbeat_badge.rs)
- [crates/pa-tui/src/agents_view/tests/running_lines.rs](crates/pa-tui/src/agents_view/tests/running_lines.rs)
- [crates/pa-tui/src/agents_view/tests/saved_pages.rs](crates/pa-tui/src/agents_view/tests/saved_pages.rs)
- [crates/pa-tui/src/agents_view/tests/search_selection.rs](crates/pa-tui/src/agents_view/tests/search_selection.rs)
- [crates/pa-tui/src/agents_view_forest.rs](crates/pa-tui/src/agents_view_forest.rs)
- [crates/pa-tui/src/agents_view_forest/lineage.rs](crates/pa-tui/src/agents_view_forest/lineage.rs)
- [crates/pa-tui/src/agents_view_forest/rows.rs](crates/pa-tui/src/agents_view_forest/rows.rs)
- [crates/pa-tui/src/agents_view_forest/tests.rs](crates/pa-tui/src/agents_view_forest/tests.rs)
- [crates/pa-tui/src/agents_view_state.rs](crates/pa-tui/src/agents_view_state.rs)
- [crates/pa-tui/src/chrome.rs](crates/pa-tui/src/chrome.rs)
- [crates/pa-tui/src/chrome/tests.rs](crates/pa-tui/src/chrome/tests.rs)
- [crates/pa-tui/src/config_selector.rs](crates/pa-tui/src/config_selector.rs)
- [crates/pa-tui/src/effort_picker.rs](crates/pa-tui/src/effort_picker.rs)
- [crates/pa-tui/src/heartbeats_picker/data.rs](crates/pa-tui/src/heartbeats_picker/data.rs)
- [crates/pa-tui/src/menu_panel.rs](crates/pa-tui/src/menu_panel.rs)
- [crates/pa-tui/src/prompt_stash.rs](crates/pa-tui/src/prompt_stash.rs)
- [crates/pa-tui/src/provider_auth.rs](crates/pa-tui/src/provider_auth.rs)
- [crates/pa-tui/src/search_input.rs](crates/pa-tui/src/search_input.rs)
- [crates/pa-tui/src/session_ui/panels.rs](crates/pa-tui/src/session_ui/panels.rs)
- [crates/pa-tui/src/settings_menu/menu_tests.rs](crates/pa-tui/src/settings_menu/menu_tests.rs)
- [crates/pa-tui/src/settings_menu/mod.rs](crates/pa-tui/src/settings_menu/mod.rs)
- [crates/pa-tui/src/subagents.rs](crates/pa-tui/src/subagents.rs)
- [crates/pa-tui/src/tree_list.rs](crates/pa-tui/src/tree_list.rs)
- [crates/pa-tui/tests/agents_view_catalog_settle_carry.rs](crates/pa-tui/tests/agents_view_catalog_settle_carry.rs)
- [crates/pa-tui/tests/agents_view_click_headless.rs](crates/pa-tui/tests/agents_view_click_headless.rs)
- [crates/pa-tui/tests/agents_view_heartbeat_badge_headless.rs](crates/pa-tui/tests/agents_view_heartbeat_badge_headless.rs)
- [crates/pa-tui/tests/agents_view_hover_headless.rs](crates/pa-tui/tests/agents_view_hover_headless.rs)
- [crates/pa-tui/tests/agents_view_incident_notice_e2e.rs](crates/pa-tui/tests/agents_view_incident_notice_e2e.rs)
- [crates/pa-tui/tests/agents_view_saved_catalog_failure.rs](crates/pa-tui/tests/agents_view_saved_catalog_failure.rs)
- [crates/pa-tui/tests/agents_view_wait_render_barrier.rs](crates/pa-tui/tests/agents_view_wait_render_barrier.rs)
- [crates/pa-tui/tests/bash_bang_headless.rs](crates/pa-tui/tests/bash_bang_headless.rs)
- [crates/pa-tui/tests/chat_open_first_frame_headless.rs](crates/pa-tui/tests/chat_open_first_frame_headless.rs)
- [crates/pa-tui/tests/daemon_shutdown_reconnect_headless.rs](crates/pa-tui/tests/daemon_shutdown_reconnect_headless.rs)

</details>



## Purpose and scope

Section 4.4 documents the `pa-tui` Agents View: how live daemon-roster summaries and saved sessions become a searchable, sectioned forest; how lineage, rollups, activity rows, and selection are maintained; and how the view renders and hands off an opened session. The supplied code also identifies related UI modules for configuration selection, settings, model and effort selection, heartbeat selection, authentication, and themes. Their internal behavior is not detailed here because their implementations were not included in the supplied file contents. [crates/pa-tui/src/agents_view.rs:1-4]() [crates/pa-tui/src/config_selector.rs:1-1]() [crates/pa-tui/src/settings_menu/mod.rs:1-1]() [crates/pa-tui/src/effort_picker.rs:1-1]() [crates/pa-tui/src/provider_auth.rs:1-1]()

Sources: [crates/pa-tui/src/agents_view.rs:1-4](), [crates/pa-tui/src/config_selector.rs:1-1](), [crates/pa-tui/src/settings_menu/mod.rs:1-1](), [crates/pa-tui/src/effort_picker.rs:1-1](), [crates/pa-tui/src/provider_auth.rs:1-1]()

---

## Architecture and data flow

`AgentsViewMode` owns the dashboard’s interactive state and coordinates its data, input, and rendering modules. `records()` reconciles its live roster and saved catalog into `UnifiedRecord`s; `rebuild_rows()` applies scope and search, computes rollups, builds forest rows, and resolves selection; `render_frame()` composes the visible screen. The view’s options carry the launch directory, theme name, scope, query, selection state, keybindings, and session-creation configuration. [crates/pa-tui/src/agents_view.rs:66-98]() [crates/pa-tui/src/agents_view/data_input.rs:12-20]() [crates/pa-tui/src/agents_view/data_input.rs:22-78]() [crates/pa-tui/src/agents_view/render.rs:10-16]()

**Diagram: Dashboard concepts mapped to implementation entities**

```mermaid
graph TD
  subgraph "Natural Language Space"
    User["User views agents"]
    Search["User searches sessions"]
    Open["User opens a selected row"]
  end

  subgraph "Code Entity Space"
    Mode["AgentsViewMode"]
    Records["records"]
    Reconcile["reconcile_unified_sessions"]
    Rebuild["rebuild_rows"]
    Rows["build_rows"]
    Render["render_frame"]
    Outcome["OpenedRow"]
  end

  User --> Mode
  Mode --> Records
  Records --> Reconcile
  Mode --> Rebuild
  Rebuild --> Rows
  Rows --> Render
  Search --> Rebuild
  Open --> Outcome
```

Sources: [crates/pa-tui/src/agents_view.rs:100-119](), [crates/pa-tui/src/agents_view/data_input.rs:12-24](), [crates/pa-tui/src/agents_view/data_input.rs:68-78](), [crates/pa-tui/src/agents_view/render.rs:10-16]()

---

## Roster reconciliation and forest hierarchy

### Unified live and saved records

`UnifiedRecord` can contain a daemon summary, a saved catalog row, or both. Its `identity` is the stable UI key, while `aliases` provide alternate keys for resolving a record after its representation changes. The state layer defines the three display sections—`Running`, `Idle`, and `Inactive`—and maps roster status into those sections. [crates/pa-tui/src/agents_view_state.rs:14-45]() [crates/pa-tui/src/agents_view_state.rs:47-64]()

The state layer constructs file identities with a `file:` prefix. On Windows, `normalize_session_file_path` removes verbatim path prefixes and lowercases the path; this lets live and saved records join when their path strings differ in those ways. Daemon aliases can include `agent:`, `file:`, `session:`, and `active:` keys; saved aliases include file and session keys. [crates/pa-tui/src/agents_view_state.rs:73-101]() [crates/pa-tui/src/agents_view_state.rs:103-135]()

### Parent linkage and displayed rows

`build_rows` classifies records as `Agent` or `Subagent`, resolves parent references against summary identity keys, and emits `AgentsViewRow`s. A parent’s subagents are represented by one `SubagentSummary` row; expanding it reveals child rows. `RowKind` also describes read-only code rows and activity rows for shells, factory runs, and persistent shells. [crates/pa-tui/src/agents_view_forest/rows.rs:38-49]() [crates/pa-tui/src/agents_view_forest/rows.rs:71-83]() [crates/pa-tui/src/agents_view_forest.rs:31-75]()

Parent and child linkage uses `active:`, `session:`, and `file:` keys. The shared `subagents` data layer extracts those keys from a session’s identity and a summary’s parent fields. It also distinguishes subagent summaries from sessions whose parent binding is depth-consistent. [crates/pa-tui/src/subagents.rs:10-47]() [crates/pa-tui/src/subagents.rs:70-99]() [crates/pa-tui/src/subagents.rs:101-157]()

**Diagram: Natural-language forest behavior mapped to code entities**

```mermaid
graph TD
  subgraph "Natural Language Space"
    Roster["Live roster and saved sessions"]
    Parent["Parent session"]
    Children["Nested child sessions"]
    Scope["Drill into a session subtree"]
  end

  subgraph "Code Entity Space"
    Records["UnifiedRecord"]
    Aliases["daemon_aliases and saved_aliases"]
    Keys["summary_identity_keys and summary_parent_keys"]
    Builder["build_rows"]
    RowKinds["RowKind::Agent and RowKind::Subagent"]
    Summary["RowKind::SubagentSummary"]
    ScopeFn["scope_to_subtree"]
  end

  Roster --> Records
  Records --> Aliases
  Aliases --> Keys
  Parent --> Builder
  Children --> Builder
  Keys --> Builder
  Builder --> RowKinds
  Builder --> Summary
  Scope --> ScopeFn
  ScopeFn --> Builder
```

Sources: [crates/pa-tui/src/agents_view_state.rs:47-64](), [crates/pa-tui/src/agents_view_state.rs:103-135](), [crates/pa-tui/src/agents_view_forest/rows.rs:38-49](), [crates/pa-tui/src/agents_view_forest/rows.rs:145-170](), [crates/pa-tui/src/agents_view_forest.rs:57-83](), [crates/pa-tui/src/subagents.rs:70-99]()

### Rollups and scoped views

The view computes rollups over the full reconciled record set before applying the filtered rows. This keeps descendant counts and costs stable while a search narrows the visible list. `AgentsViewScope` identifies a session by durable or active session ID and carries a display name; `scope_to_subtree` supplies the scoped records, and the root’s own row is excluded while direct children are lifted to top-level rows. [crates/pa-tui/src/agents_view/data_input.rs:22-50]() [crates/pa-tui/src/agents_view/data_input.rs:61-78]() [crates/pa-tui/src/agents_view_forest.rs:22-29]() [crates/pa-tui/src/agents_view_forest/rows.rs:51-69]()

If the scope root disappears, `rebuild_rows()` marks the scope dropped and sets a status message before falling back to the global records. A childless scope remains a valid empty view; tests cover its empty state and return-to-root behavior. [crates/pa-tui/src/agents_view/data_input.rs:27-49]() [crates/pa-tui/src/agents_view/tests/running_lines.rs:26-75]()

Sources: [crates/pa-tui/src/agents_view/data_input.rs:22-78](), [crates/pa-tui/src/agents_view_forest.rs:22-29](), [crates/pa-tui/src/agents_view_forest/rows.rs:51-69](), [crates/pa-tui/src/agents_view/tests/running_lines.rs:26-75]()

---

## Search, selection, rename, and drill-down

### Search and row rebuilding

The prompt is rendered as a search composer when the view is in search mode. `rebuild_rows()` parses a nonempty query with `parse_search_query` and applies `filter_unified_sessions`; the data-layer comments specify that matching ancestors are retained so a result remains connected to its parent. Empty-session filtering separately preserves the entry anchor and scope root. [crates/pa-tui/src/agents_view/render.rs:140-153]() [crates/pa-tui/src/agents_view/data_input.rs:50-67]()

Search targets the displayed session name, session ID, and working directory. The name target is the session title truncated to the width used by the SESSION column; for each field, daemon data takes precedence and saved data fills gaps. [crates/pa-tui/src/agents_view_state.rs:138-179]()

### Selection stability

A row’s identity can change when a session persists or reattaches, so `SelectionKey` retains the durable and active session IDs. After rebuilding, `resolve_selection` receives the previous index, carried row identity, and selection key to restore the selection where possible. The view also carries expanded ancestors across runs so a previously selected nested row can be revealed again. [crates/pa-tui/src/agents_view_forest.rs:117-123]() [crates/pa-tui/src/agents_view/data_input.rs:142-149]() [crates/pa-tui/src/agents_view.rs:73-81]()

### Rename and open handoff

The main module declares a rename submodule and imports `spawn_rename_dispatch` and `Rename`; the supplied excerpt does not show that dispatcher’s implementation or its request flow. [crates/pa-tui/src/agents_view.rs:54-55]()

An opened row is represented by `OpenedRow`. Along with the session selection, it carries expanded ancestors, row identity and selection key, RLM depth, child presence, status, session working directory, and an optional panel. This metadata allows the surrounding view/session flow to preserve navigation context during handoff. [crates/pa-tui/src/agents_view.rs:100-119]()

Sources: [crates/pa-tui/src/agents_view/render.rs:140-153](), [crates/pa-tui/src/agents_view_state.rs:138-179](), [crates/pa-tui/src/agents_view/data_input.rs:50-67](), [crates/pa-tui/src/agents_view/data_input.rs:142-149](), [crates/pa-tui/src/agents_view.rs:54-55](), [crates/pa-tui/src/agents_view.rs:100-119]()

---

## Activity rows and heartbeat badges

`AgentsViewRow` carries row kind, section, identity, parent identity, summary, title, model, cost, age, depth, descendant counts, and expansion state. `ActivityCounts` separates activity keyed by active session ID from persistent-shell counts keyed by session ID. `build_rows` uses these inputs to populate per-session shell and factory-run activity. [crates/pa-tui/src/agents_view_forest.rs:31-55]() [crates/pa-tui/src/agents_view_forest.rs:125-139]() [crates/pa-tui/src/agents_view_forest/rows.rs:102-121]()

The session activity dock also tracks subagent counts and heartbeat catalog information. `update_subagent_summary()` derives family counts from the roster and updates the dock; `activity_dock_state()` supplies heartbeat totals, active heartbeat items, and paused-heartbeat counts. The supplied code does not include the heartbeat picker implementation itself. [crates/pa-tui/src/session_ui/panels.rs:84-109]() [crates/pa-tui/src/session_ui/panels.rs:111-146]()

Sources: [crates/pa-tui/src/agents_view_forest.rs:31-55](), [crates/pa-tui/src/agents_view_forest.rs:125-139](), [crates/pa-tui/src/agents_view_forest/rows.rs:102-121](), [crates/pa-tui/src/session_ui/panels.rs:84-109](), [crates/pa-tui/src/session_ui/panels.rs:111-146]()

---

## Rendering and headless interaction

`render_frame()` renders the splash, incident notice, optional scope label, search or rename prompt, list, notices, and hints. It counts only `RowKind::Agent` rows in the section totals, so nested rows do not inflate the dashboard’s agent counts. The list builder also reserves space for a notice panel and an indicator when saved sessions remain unloaded. [crates/pa-tui/src/agents_view/render.rs:10-46]() [crates/pa-tui/src/agents_view/render.rs:55-80]() [crates/pa-tui/src/agents_view/render.rs:87-137]()

The view supports a headless plan with typed input, keys, settle and render waits, clicks, mouse reports, and notifications. These steps provide a test-facing interaction surface, while the normal UI mode uses the terminal. [crates/pa-tui/src/agents_view.rs:121-152]()

Sources: [crates/pa-tui/src/agents_view/render.rs:10-46](), [crates/pa-tui/src/agents_view/render.rs:55-80](), [crates/pa-tui/src/agents_view/render.rs:87-137](), [crates/pa-tui/src/agents_view.rs:121-152]()

---

## Pickers, config selector, settings menu, and themes

The supplied file list identifies `config_selector.rs`, `settings_menu/mod.rs`, `effort_picker.rs`, `search_input.rs`, `heartbeats_picker/data.rs`, and `provider_auth.rs` as related UI modules. It also identifies `theme.rs` as the dashboard’s theme interface: `AgentsViewOptions` carries a theme name, while rendering uses `Theme` and `ThemeColor`. The supplied contents do not include the picker or menu implementations, so their selection rules, actions, and persistence behavior cannot be described from this source set. [crates/pa-tui/src/agents_view.rs:32-33]() [crates/pa-tui/src/agents_view.rs:66-71]() [crates/pa-tui/src/agents_view.rs:121-123]() [crates/pa-tui/src/agents_view/render.rs:4-8]()

**Diagram: User-facing picker names mapped to available code entities**

```mermaid
graph LR
  subgraph "Natural Language Space"
    Config["Configuration selection"]
    Settings["Settings menu"]
    Effort["Model effort selection"]
    Heartbeats["Heartbeat selection"]
    Auth["Provider authentication"]
    Theme["Theme selection"]
  end

  subgraph "Code Entity Space"
    ConfigFile["config_selector.rs"]
    SettingsFile["settings_menu/mod.rs"]
    EffortFile["effort_picker.rs"]
    HeartbeatFile["heartbeats_picker/data.rs"]
    AuthFile["provider_auth.rs"]
    ThemeType["Theme and ThemeColor"]
  end

  Config --> ConfigFile
  Settings --> SettingsFile
  Effort --> EffortFile
  Heartbeats --> HeartbeatFile
  Auth --> AuthFile
  Theme --> ThemeType
```

Sources: [crates/pa-tui/src/agents_view.rs:32-33](), [crates/pa-tui/src/agents_view.rs:66-71](), [crates/pa-tui/src/agents_view/render.rs:4-8](), [crates/pa-tui/src/config_selector.rs:1-1](), [crates/pa-tui/src/settings_menu/mod.rs:1-1](), [crates/pa-tui/src/effort_picker.rs:1-1](), [crates/pa-tui/src/heartbeats_picker/data.rs:1-1](), [crates/pa-tui/src/provider_auth.rs:1-1]()

---

## Key types and data flow

| Type or function | Role |
|---|---|
| `AgentsViewOptions` | Carries view launch state, including scope, query, selection, keybindings, cursor setting, incident-notice state, and create configuration. [crates/pa-tui/src/agents_view.rs:66-98]() |
| `UnifiedRecord` | Holds optional daemon and saved data, status, stable identity and aliases, section, and optional search score. [crates/pa-tui/src/agents_view_state.rs:47-64]() |
| `AgentsViewRow` | Represents a rendered session, summary, or activity row with hierarchy, display, and expansion metadata. [crates/pa-tui/src/agents_view_forest.rs:31-55]() |
| `SelectionKey` | Preserves session and active-session IDs when row identity changes. [crates/pa-tui/src/agents_view_forest.rs:117-123]() |
| `records()` | Reconciles the current roster and saved rows, passing the scope session ID to `reconcile_unified_sessions`. [crates/pa-tui/src/agents_view/data_input.rs:12-20]() |
| `rebuild_rows()` | Applies scope and filters, computes full-record rollups, builds visible rows, and resolves selection. [crates/pa-tui/src/agents_view/data_input.rs:22-78]() [crates/pa-tui/src/agents_view/data_input.rs:142-149]() |
| `build_rows()` | Converts unified records into forest rows and attaches parent/child relationships. [crates/pa-tui/src/agents_view_forest/rows.rs:38-49]() [crates/pa-tui/src/agents_view_forest/rows.rs:145-170]() |
| `render_frame()` | Composes the dashboard frame and cursor position. [crates/pa-tui/src/agents_view/render.rs:10-16]() |

Sources: [crates/pa-tui/src/agents_view.rs:66-98](), [crates/pa-tui/src/agents_view_state.rs:47-64](), [crates/pa-tui/src/agents_view_forest.rs:31-55](), [crates/pa-tui/src/agents_view_forest.rs:117-123](), [crates/pa-tui/src/agents_view/data_input.rs:12-20](), [crates/pa-tui/src/agents_view/data_input.rs:22-78](), [crates/pa-tui/src/agents_view/data_input.rs:142-149](), [crates/pa-tui/src/agents_view_forest/rows.rs:38-49](), [crates/pa-tui/src/agents_view_forest/rows.rs:145-170](), [crates/pa-tui/src/agents_view/render.rs:10-16]()

---

## Summary

The Agents View reconciles live and saved session data, builds a lineage-aware forest, applies search and scope, preserves selection across row rebuilds, and renders session and activity information. `AgentsViewMode`, `reconcile_unified_sessions`, `build_rows`, and `render_frame` define the main dashboard path. Related picker and settings modules are identified in the codebase, but their implementations were not included in the supplied contents. [crates/pa-tui/src/agents_view.rs:1-4]() [crates/pa-tui/src/agents_view/data_input.rs:12-20]() [crates/pa-tui/src/agents_view/data_input.rs:22-78]() [crates/pa-tui/src/agents_view_forest/rows.rs:38-49]() [crates/pa-tui/src/agents_view/render.rs:10-16]() [crates/pa-tui/src/config_selector.rs:1-1]() [crates/pa-tui/src/settings_menu/mod.rs:1-1]()

Sources: [crates/pa-tui/src/agents_view.rs:1-4](), [crates/pa-tui/src/agents_view/data_input.rs:12-20](), [crates/pa-tui/src/agents_view/data_input.rs:22-78](), [crates/pa-tui/src/agents_view_forest/rows.rs:38-49](), [crates/pa-tui/src/agents_view/render.rs:10-16](), [crates/pa-tui/src/config_selector.rs:1-1](), [crates/pa-tui/src/settings_menu/mod.rs:1-1]()

---

# Page: CLI and Non-Interactive Modes

# CLI and Non-Interactive Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [crates/pa-cli/src/command_registry.rs](crates/pa-cli/src/command_registry.rs)
- [crates/pa-cli/src/installer_update.rs](crates/pa-cli/src/installer_update.rs)
- [crates/pa-cli/src/interactive_mode.rs](crates/pa-cli/src/interactive_mode.rs)
- [crates/pa-cli/src/interactive_mode/onboarding.rs](crates/pa-cli/src/interactive_mode/onboarding.rs)
- [crates/pa-cli/src/interactive_mode/tests.rs](crates/pa-cli/src/interactive_mode/tests.rs)
- [crates/pa-cli/src/public_command.rs](crates/pa-cli/src/public_command.rs)
- [crates/pa-cli/tests/installer_update_e2e.rs](crates/pa-cli/tests/installer_update_e2e.rs)
- [crates/pa-core/src/platform/shell.rs](crates/pa-core/src/platform/shell.rs)
- [crates/pa-core/src/update/installer.rs](crates/pa-core/src/update/installer.rs)
- [crates/pa-daemon/tests/startup_no_auto_resume_e2e.rs](crates/pa-daemon/tests/startup_no_auto_resume_e2e.rs)
- [crates/pa-daemon/tests/supervisor_e2e/create.rs](crates/pa-daemon/tests/supervisor_e2e/create.rs)
- [crates/pa-daemon/tests/supervisor_e2e/main.rs](crates/pa-daemon/tests/supervisor_e2e/main.rs)
- [crates/pa-tui/src/agents_view/delete.rs](crates/pa-tui/src/agents_view/delete.rs)
- [crates/pa-tui/src/agents_view/open_incident.rs](crates/pa-tui/src/agents_view/open_incident.rs)

</details>



This section provides a high-level overview of the `pa-cli` crate's handling of the command-line interface, argument parsing, command registry, client-daemon connection, and multiple headless or non-interactive runtime modes. These capabilities enable users to control Prime Agent via the terminal, automate tasks in scripts or pipelines, and integrate with external tools through standard protocols.

The material is scoped as a PARENT page; detailed technical information is elaborated in dedicated child pages:
- For the full command registry and daemon client connection: see [Command Registry and Daemon Client](#5.1)
- For print mode and the goal-driven runtime: see [Print Mode and Goal Runtime](#5.2)
- For ACP and RPC protocol modes with JSON-RPC transport: see [ACP and RPC Modes](#5.3)

---

## Command Registry and Argument Parsing

Prime Agent's CLI commands are systematically defined and managed via a centralized command registry in `pa-cli`. Commands are represented by `CommandSpec` structures [crates/pa-cli/src/command_registry.rs:6-44](), which include metadata such as the command path, usage strings, summaries, options, examples, and detailed descriptions. The `COMMAND_SPECS` constant [crates/pa-cli/src/command_registry.rs:48]() lists all public commands. Argument parsing is implemented in `crates/pa-cli/src/args.rs` via `Args` [crates/pa-cli/src/args.rs:133-183](), supporting custom flag combinations and diagnostics.

Global flags are recognized both before and after subcommands through rotation utilities like `rotate_global_flags_before_command` [crates/pa-cli/src/global_flags.rs:140-176]() to maintain consistent semantics. The parser handles value flags, prompt flags, and boolean switches globally across all invocations.

For details, see the complete command registry and public command routing in [Command Registry and Daemon Client](#5.1).

Sources:
- [crates/pa-cli/src/args.rs:133-183]()
- [crates/pa-cli/src/command_registry.rs:6-44]()
- [crates/pa-cli/src/command_registry.rs:48]()
- [crates/pa-cli/src/global_flags.rs:140-176]()

---

## Client-Daemon Connection

Under the hood, many CLI commands communicate with the background supervisor daemon for status queries, session management, scheduling jobs, and issuing commands like attach or shutdown. The daemon discovery system locates the running daemon's IPC socket, and clients connect to issue requests or attach interactive sessions. The `ensure_daemon_running` function [crates/pa-cli/src/interactive_mode.rs:23, 100]() is responsible for ensuring the daemon is active and accessible.

This client-daemon architecture supports asynchronous and concurrent control of agent instances, fostering responsive CLI commands that can coordinate long-running sessions without blocking UI interactions.

Sources:
- [crates/pa-cli/src/interactive_mode.rs:23, 100]()

---

## Non-Interactive and Headless Runtime Modes

`pa-cli` supports several execution modes represented by the `AppMode` enum (`Interactive`, `Print`, `Json`, `Rpc`, `Acp`, `Daemon`) [crates/pa-cli/src/mode.rs:8-16](). Runtime options are captured in `RuntimeConfig` and `RunOptions` [crates/pa-cli/src/mode.rs:69-129]().

Execution dispatch is abstracted behind the `Runtime` trait [crates/pa-cli/src/mode.rs:169-176](), allowing fallback implementations like `UnavailableRuntime` [crates/pa-cli/src/mode.rs:180-191]() or fully wired execution engines to process requests.

Sources:
- [crates/pa-cli/src/mode.rs:8-191]()

---

## Component Interaction Flow

The diagram below maps key CLI components into the flow from user input through command routing and onto runtime execution or daemon communication:

```mermaid
graph TD
    User["User CLI Input"]
    ArgParser["Args struct (args.rs:133-183)"]
    GlobalFlags["Global Flag Rotation (global_flags.rs:140-176)"]
    PublicCommandRouter["handle_public_command (public_command.rs:101)"]
    AppModeResolution["AppMode Resolution (mode.rs:22-36)"]
    RuntimeExecution["Runtime Trait (mode.rs:169-176)"]

    User --> ArgParser
    ArgParser --> GlobalFlags
    GlobalFlags --> PublicCommandRouter
    PublicCommandRouter --> AppModeResolution
    AppModeResolution --> RuntimeExecution
```

Sources:
- [crates/pa-cli/src/args.rs:133-183]()
- [crates/pa-cli/src/global_flags.rs:140-176]()
- [crates/pa-cli/src/mode.rs:22-176]()
- [crates/pa-cli/src/public_command.rs:101]()

---

## Bridging Natural Language Commands to Code Entities

The following diagram associates CLI execution modes and runtime configurations with code entities in `pa-cli`:

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLInteractive["Interactive Mode"]
        NLPrint["Print Mode"]
        NLJson["JSON Mode"]
        NLRpc["RPC Mode"]
        NLAcp["ACP Mode"]
        NLDaemon["Daemon Mode"]
    end

    subgraph "Code Entity Space"
        AppInteractive["AppMode::Interactive (mode.rs:9)"]
        AppPrint["AppMode::Print (mode.rs:10)"]
        AppJson["AppMode::Json (mode.rs:11)"]
        AppRpc["AppMode::Rpc (mode.rs:12)"]
        AppAcp["AppMode::Acp (mode.rs:13)"]
        AppDaemon["AppMode::Daemon (mode.rs:14)"]
    end

    NLInteractive --> AppInteractive
    NLPrint --> AppPrint
    NLJson --> AppJson
    NLRpc --> AppRpc
    NLAcp --> AppAcp
    NLDaemon --> AppDaemon
```

Sources:
- [crates/pa-cli/src/mode.rs:9-14]()

---

## See Also (Child Pages)

- **5.1 Command Registry and Daemon Client** — In-depth exploration of `CommandSpec`s, help generation, command routing logic, daemon discovery, and daemon commands such as `status`, `doctor`, `shutdown`, `attach`, and `schedule`.
- **5.2 Print Mode and Goal Runtime** — Details of the non-interactive print runtime, including print session commands, the print goal loop with goal driver progress tracking, and boundary handling for exits.
- **5.3 ACP and RPC Modes** — Coverage of the daemon-attached ACP JSON-RPC transport, session management, prompt/cancel/config commands, wire event producers, and the daemon RPC session interface.

---

**Sources:**

- [crates/pa-cli/src/interactive_mode.rs:1-152]()
- [crates/pa-cli/src/mode.rs:8-191]()
- [crates/pa-cli/src/args.rs:133-183]()
- [crates/pa-cli/src/global_flags.rs:140-176]()
- [crates/pa-cli/src/command_registry.rs:6-44]()
- [crates/pa-cli/src/command_registry.rs:48]()
- [crates/pa-cli/src/public_command.rs:101]()

---

# Page: Command Registry and Daemon Client

# Command Registry and Daemon Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/send-delivery-mode.md](.changes/send-delivery-mode.md)
- [crates/pa-cli/src/command_registry.rs](crates/pa-cli/src/command_registry.rs)
- [crates/pa-cli/src/daemon_command.rs](crates/pa-cli/src/daemon_command.rs)
- [crates/pa-cli/src/daemon_discovery/kill.rs](crates/pa-cli/src/daemon_discovery/kill.rs)
- [crates/pa-cli/src/daemon_discovery/mod.rs](crates/pa-cli/src/daemon_discovery/mod.rs)
- [crates/pa-cli/src/daemon_discovery/stop.rs](crates/pa-cli/src/daemon_discovery/stop.rs)
- [crates/pa-cli/src/installer_update.rs](crates/pa-cli/src/installer_update.rs)
- [crates/pa-cli/src/interactive_mode/daemon.rs](crates/pa-cli/src/interactive_mode/daemon.rs)
- [crates/pa-cli/src/lib.rs](crates/pa-cli/src/lib.rs)
- [crates/pa-cli/src/main.rs](crates/pa-cli/src/main.rs)
- [crates/pa-cli/src/public_command.rs](crates/pa-cli/src/public_command.rs)
- [crates/pa-cli/src/update_flow/successor.rs](crates/pa-cli/src/update_flow/successor.rs)
- [crates/pa-cli/src/update_flow/update_command.rs](crates/pa-cli/src/update_flow/update_command.rs)
- [crates/pa-cli/tests/daemon_commands_e2e.rs](crates/pa-cli/tests/daemon_commands_e2e.rs)
- [crates/pa-cli/tests/daemon_discovery_e2e.rs](crates/pa-cli/tests/daemon_discovery_e2e.rs)
- [crates/pa-cli/tests/installer_update_e2e.rs](crates/pa-cli/tests/installer_update_e2e.rs)
- [crates/pa-core/src/platform/shell.rs](crates/pa-core/src/platform/shell.rs)
- [crates/pa-core/src/update/installer.rs](crates/pa-core/src/update/installer.rs)
- [crates/pa-daemon/src/supervisor/launch_budget.rs](crates/pa-daemon/src/supervisor/launch_budget.rs)
- [crates/pa-daemon/src/worker/env.rs](crates/pa-daemon/src/worker/env.rs)
- [scripts/check_link_frames.py](scripts/check_link_frames.py)
- [scripts/lifecycle_lib.py](scripts/lifecycle_lib.py)
- [scripts/test_check_link_frames.py](scripts/test_check_link_frames.py)

</details>



This page provides an in-depth technical explanation of how Prime Agent implements its command registry, help generation, public command routing, global CLI flags, daemon discovery and client connection, and key daemon commands (`status`, `doctor`, `shutdown`, `attach`, `schedule`). It covers the data flow, core structures, and critical functions involved in these subsystems. This is a leaf page focused on the CLI command layer and how it interacts with the background daemon processes.

---

## 1. Command Specification Registry

The CLI commands exposed by Prime Agent are declared in a centralized, static registry of `CommandSpec` values. These provide metadata about each command, including their:

- **Path**: Hierarchical command tokens (e.g. `["schedule", "list"]`) [crates/pa-cli/src/command_registry.rs:7]()
- **Usage**: A one-line usage synopsis [crates/pa-cli/src/command_registry.rs:8]()
- **Summary**: Short description [crates/pa-cli/src/command_registry.rs:9]()
- **Description**: Optional detailed description [crates/pa-cli/src/command_registry.rs:10]()
- **Options**: Optional array of option descriptions [crates/pa-cli/src/command_registry.rs:11]()
- **Examples**: Optional usage examples [crates/pa-cli/src/command_registry.rs:12]()

### Key type: `CommandSpec`

Declared in `crates/pa-cli/src/command_registry.rs` [crates/pa-cli/src/command_registry.rs:5-45](), `CommandSpec` is a `struct` with const constructors enabling static declaration of commands at compile time.

```rust
pub struct CommandSpec {
    pub path: &'static [&'static str],
    pub usage: &'static str,
    pub summary: &'static str,
    pub description: Option<&'static str>,
    pub options: &'static [&'static str],
    pub examples: &'static [&'static str],
}
```

### Static Registry `COMMAND_SPECS`

This array enumerates all public command specs, registered in order [crates/pa-cli/src/command_registry.rs:47-48](). For example, commands include `help`, `list`, `sessions`, `attach`, `stop`, `rename`, `send`, `schedule`, `status`, `doctor`, `incident`, `shutdown`, `mcp`, and `package`.

Each command entry optionally adds usage options and detailed descriptions. Some commands have multi-level paths like `schedule add`.

**Example snippet from the registry:**

```rust
CommandSpec::new(&["schedule", "add"], "schedule add <agent> <schedule> -- <message>", "Schedule a prompt")
    .description("The schedule may be a cron expression or a supported one-time schedule.")
    .examples(&["schedule add worker \"0 9 * * 1-5\" -- \"Check open work\""]),
```

Sources: `crates/pa-cli/src/command_registry.rs` [crates/pa-cli/src/command_registry.rs:5-194]()

---

## 2. Public Command Routing and Help Generation

Public command routing is responsible for:

- Parsing CLI arguments [crates/pa-cli/src/public_command.rs:101-104]()
- Recognizing global flags and rearranging them before the command token [crates/pa-cli/src/public_command.rs:104]()
- Handling built-in help requests including suggestions for mistyped commands [crates/pa-cli/src/public_command.rs:106-113]()
- Routing recognized commands to handlers or returning `handled` signals [crates/pa-cli/src/public_command.rs:146-184]()

### Core Routing Function: `handle_public_command`

Defined in `crates/pa-cli/src/public_command.rs` [crates/pa-cli/src/public_command.rs:101-184](), this function accepts the raw `args` array and returns a `PublicCommandResult` indicating whether the command was handled internally, the argument list, explicit agents view flags, attach agent requests, and exit codes.

The function uses sets of public and removed command names (derived from the static registry) to decide if it should handle the command locally, reject removed/deprecated commands, or pass unrecognized commands to lower layers. It also intercepts help flags (`--help`, `-h`) appearing anywhere on the command line [crates/pa-cli/src/public_command.rs:135-143]().

### Public Command Result Structure

```rust
pub struct PublicCommandResult {
    pub handled: bool,
    pub args: Vec<String>,
    pub explicit_agents_view: bool,
    pub attach_agent: Option<String>,
    pub exit_code: Option<i32>,
}
```

Sources: `crates/pa-cli/src/public_command.rs` [crates/pa-cli/src/public_command.rs:25-52]()

---

## 3. Global Flags and Command Pre-Processing

Global flags (e.g., `--help`, `--json`, `--offline`) can appear anywhere on the CLI line; the routing layer normalizes their position before the command token via `rotate_global_flags_before_command` to simplify command-specific handling [crates/pa-cli/src/public_command.rs:104](). Removed commands are rejected early with a friendly error message and suggestion [crates/pa-cli/src/public_command.rs:120-122](). Help flags trigger printing of help info independent of command execution [crates/pa-cli/src/public_command.rs:135-143]().

Sources: `crates/pa-cli/src/public_command.rs` [crates/pa-cli/src/public_command.rs:100-144]()

---

## 4. Daemon Discovery and Client Connection

Many CLI commands must communicate with a running Prime Agent **daemon supervisor** process. The daemon provides background agent management via a Unix domain socket or named pipe (default socket path set by `pa_daemon::socket::default_daemon_socket_path()`) [crates/pa-cli/src/interactive_mode/daemon.rs:58]().

### Daemon Socket Discovery and Connection

The CLI ensures a current daemon is running before sending requests through `ensure_daemon_running` [crates/pa-cli/src/interactive_mode/daemon.rs:58-66]() and `probe_daemon` [crates/pa-cli/src/interactive_mode/daemon.rs:31-48](). The protocol stages are:
- **Probe**: Connect to the socket and read the initial hello JSON message [crates/pa-cli/src/interactive_mode/daemon.rs:31-35]().
- **Classify**:
  - `DaemonProbe::Current`: Matches required protocol version and schema ID [crates/pa-cli/src/interactive_mode/daemon.rs:24,36-44]().
  - `DaemonProbe::Stale`: Incompatible protocol/schema version [crates/pa-cli/src/interactive_mode/daemon.rs:27,45-47]().
  - `DaemonProbe::Absent`: No daemon found or socket does not bind [crates/pa-cli/src/interactive_mode/daemon.rs:23,32-35]().

If the daemon is stale and idle, the CLI shuts it down gracefully and spawns a fresh daemon process [crates/pa-cli/src/interactive_mode/daemon.rs:59-66]().

### Daemon Startup and Shutdown

The CLI launches the daemon as a detached process (`--mode daemon`) via `spawn_supervisor_detached` [crates/pa-cli/src/interactive_mode/daemon.rs:88]().
- The CLI polls the socket with tight intervals (`DAEMON_PROBE_INTERVAL_MS = 1`) to detect readiness [crates/pa-cli/src/interactive_mode/daemon.rs:20,90-107]().
- If a stale daemon is busy (has active sessions), shutdown requests fail and the user must run `shutdown --force` [crates/pa-cli/src/interactive_mode/daemon.rs:135-140]().
- A 30s timeout (`DAEMON_STARTUP_TIMEOUT_MS`) bounds daemon startup [crates/pa-cli/src/interactive_mode/daemon.rs:8,100-105]().

### Key Functions

- `ensure_daemon_running(socket_path, spawn_cwd) -> Result<()>` [crates/pa-cli/src/interactive_mode/daemon.rs:58]()
- `probe_daemon(socket_path) -> DaemonProbe` [crates/pa-cli/src/interactive_mode/daemon.rs:31]()
- `shutdown_stale_daemon(client, socket_path) -> Result<()>` [crates/pa-cli/src/interactive_mode/daemon.rs:112]()
- `spawn_supervisor_detached(socket_path, spawn_cwd, exe)` [crates/pa-cli/src/interactive_mode/daemon.rs:169]()

Sources: `crates/pa-cli/src/interactive_mode/daemon.rs` [crates/pa-cli/src/interactive_mode/daemon.rs:1-169]()

---

## 5. Daemon Client Commands

Prime Agent exposes several commands that operate directly on or via the daemon:
- `status`: Retrieves and displays background service and session status info [crates/pa-cli/src/command_registry.rs:114-117]().
- `doctor`: Diagnoses the daemon and optionally cleans stale sockets or idle orphan daemons via `--fix` [crates/pa-cli/src/command_registry.rs:128-134]().
- `shutdown`: Stops all agents and background services; supports `--force` to kill unresponsive workers [crates/pa-cli/src/command_registry.rs:154-163]().
- `attach`: Attaches the interactive UI to a given agent session [crates/pa-cli/src/command_registry.rs:70-73]().
- `schedule`: Manages scheduled prompt jobs (`list`, `add`, `cancel`) [crates/pa-cli/src/command_registry.rs:92-112]().

These commands utilize `pa_tui::daemon_client::DaemonClient` to transmit JSON requests over the socket and receive responses [crates/pa-cli/src/interactive_mode/daemon.rs:32,116](). The `run_daemon_command` function in `crates/pa-cli/src/daemon_command.rs` acts as the central dispatcher for these internal daemon commands, parsing arguments and shaping requests to the daemon [crates/pa-cli/src/daemon_command.rs:30-45]().

Sources: `crates/pa-cli/src/command_registry.rs` [crates/pa-cli/src/command_registry.rs:48-194](), `crates/pa-cli/src/interactive_mode/daemon.rs` [crates/pa-cli/src/interactive_mode/daemon.rs:112-153](), `crates/pa-cli/src/daemon_command.rs` [crates/pa-cli/src/daemon_command.rs:30-45]()

---

## 6. Data Flow Overview: Command Line to Daemon and Back

```mermaid
flowchart LR
    subgraph CLI
        A["User types 'prime-agent status'"]
        B["parse_args & public_command::handle_public_command"]
        C["Find CommandSpec: 'status'"]
        D["ensure_daemon_running()"]
        E["probe_daemon()"]
        F["Send DaemonCommand::Status JSON"]
        G["Receive JSON response"]
        H["Format output (text or JSON)"]
        I["Display output and exit"]
    end

    subgraph Daemon
        J["Daemon socket listener"]
        K["Interpret DaemonCommand"]
        L["Query session and service state"]
        M["Respond with serialized JSON"]
    end

    A --> B --> C --> D --> E --> F --> J
    J --> K --> L --> M --> G --> H --> I
```

Sources: `crates/pa-cli/src/public_command.rs` [crates/pa-cli/src/public_command.rs:101-184](), `crates/pa-cli/src/interactive_mode/daemon.rs` [crates/pa-cli/src/interactive_mode/daemon.rs:31-125]()

---

## 7. Natural Language to Code Entity Mapping Diagrams

### Diagram 1: Command Registry Mapping

```mermaid
flowchart TD
    NL["NaturalLanguageCommand"] --> CS["CommandSpec"]
    CS --> Reg["COMMAND_SPECS"]

    subgraph "Code Entity Space"
        CS["CommandSpec (crates/pa-cli/src/command_registry.rs)"]
        Reg["COMMAND_SPECS (crates/pa-cli/src/command_registry.rs)"]
    end
```

- Each natural language command maps to a `CommandSpec` struct instance defined in `crates/pa-cli/src/command_registry.rs` [crates/pa-cli/src/command_registry.rs:5-13]().
- All specifications are aggregated into the static array `COMMAND_SPECS` [crates/pa-cli/src/command_registry.rs:48]().

Sources: `crates/pa-cli/src/command_registry.rs` [crates/pa-cli/src/command_registry.rs:5-48]()

### Diagram 2: Daemon Startup and Command Flow

```mermaid
flowchart TD
    Start["CLI Entry Point (crates/pa-cli/src/main.rs)"] --> Ensure["ensure_daemon_running() (crates/pa-cli/src/interactive_mode/daemon.rs)"]
    Ensure --> Probe["probe_daemon() (crates/pa-cli/src/interactive_mode/daemon.rs)"]
    Probe -->|Absent/Stale| Spawn["spawn_supervisor_detached() (crates/pa-cli/src/interactive_mode/daemon.rs)"]
    Spawn --> Wait["Loop probe_daemon()"]
    Probe -->|Current| Connect["DaemonClient::connect() (pa_tui::daemon_client)"]
    Connect --> Send["DaemonClient::request_ok() (pa_tui::daemon_client)"]
    Send --> DaemonListen["pa_daemon socket listener"]

    subgraph "Code Entity Space"
        Ensure
        Probe
        Spawn
        Wait
        Connect
        Send
        DaemonListen
    end
```

- Associates user-invoked lifecycle actions with exact functions such as `ensure_daemon_running`, `probe_daemon`, `spawn_supervisor_detached`, and `DaemonClient::connect` across `crates/pa-cli/src/interactive_mode/daemon.rs` and `crates/pa-tui/src/daemon_client.rs`.

Sources: `crates/pa-cli/src/interactive_mode/daemon.rs` [crates/pa-cli/src/interactive_mode/daemon.rs:31-169]()

---

## 8. Summary

This page detailed Prime Agent's CLI command registry and execution layer, covering command metadata definitions via `CommandSpec`, public command routing and global flag normalization, daemon discovery, probing, stale daemon shutdown, and client communication for management commands.

---

## Appendix: Key Files and Line Ranges

| Concept | Source File | Lines |
|---|---|---|
| CommandSpec & Registry | `crates/pa-cli/src/command_registry.rs` | 5-194 |
| Public command routing | `crates/pa-cli/src/public_command.rs` | 1-184 |
| Daemon discovery & spawn | `crates/pa-cli/src/interactive_mode/daemon.rs` | 1-169 |
| Daemon command dispatcher | `crates/pa-cli/src/daemon_command.rs` | 30-45 |

---

# Page: Print Mode and Goal Runtime

# Print Mode and Goal Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/Cargo.toml](crates/pa-cli/Cargo.toml)
- [crates/pa-cli/src/print_boundary/tests.rs](crates/pa-cli/src/print_boundary/tests.rs)
- [crates/pa-cli/src/print_goal.rs](crates/pa-cli/src/print_goal.rs)
- [crates/pa-cli/src/print_rlm.rs](crates/pa-cli/src/print_rlm.rs)
- [crates/pa-cli/src/print_runtime.rs](crates/pa-cli/src/print_runtime.rs)
- [crates/pa-cli/src/print_runtime/faux.rs](crates/pa-cli/src/print_runtime/faux.rs)
- [crates/pa-cli/src/print_session_command.rs](crates/pa-cli/src/print_session_command.rs)
- [crates/pa-core/src/session_engine/engine.rs](crates/pa-core/src/session_engine/engine.rs)
- [crates/pa-core/src/session_engine/engine/tests.rs](crates/pa-core/src/session_engine/engine/tests.rs)
- [crates/pa-core/src/session_engine/goal_boundary.rs](crates/pa-core/src/session_engine/goal_boundary.rs)
- [crates/pa-core/src/session_engine/goal_driver.rs](crates/pa-core/src/session_engine/goal_driver.rs)
- [crates/pa-core/src/session_engine/goal_driver/progress.rs](crates/pa-core/src/session_engine/goal_driver/progress.rs)
- [crates/pa-core/src/session_engine/goal_driver/tests.rs](crates/pa-core/src/session_engine/goal_driver/tests.rs)
- [crates/pa-core/tests/abort_kernel_cell.rs](crates/pa-core/tests/abort_kernel_cell.rs)
- [crates/pa-core/tests/turn_boundary_kernel.rs](crates/pa-core/tests/turn_boundary_kernel.rs)
- [crates/pa-daemon/src/agent_engine.rs](crates/pa-daemon/src/agent_engine.rs)
- [crates/pa-daemon/src/agent_engine/lifecycle.rs](crates/pa-daemon/src/agent_engine/lifecycle.rs)
- [scripts/ci_test_shard.py](scripts/ci_test_shard.py)
- [scripts/ci_test_shard_summary.py](scripts/ci_test_shard_summary.py)
- [scripts/test_ci_test_shard.py](scripts/test_ci_test_shard.py)

</details>



## Purpose and Scope

This page documents the non-interactive print runtime, its session-command path, goal-progress reporting, and the boundaries that coordinate goal continuations. `PrintRuntime` routes print and JSON modes into `run_print_mode`; print sessions are assembled through the `pa-core` session engine, while `PrintGoalSurface` provides the print-facing goal event and queue state. [crates/pa-cli/src/print_runtime.rs:21-43]()[crates/pa-cli/src/print_goal.rs:93-124]()[crates/pa-core/src/session_engine/engine.rs:25-65]()

Sources: `crates/pa-cli/src/print_runtime.rs:21-43`, `crates/pa-cli/src/print_goal.rs:93-124`, `crates/pa-core/src/session_engine/engine.rs:25-65`

---

## 1. Print Mode Runtime: Non-Interactive Execution

### Runtime dispatch

`PrintRuntime` implements the CLI `Runtime` trait. Its `run` method first handles model listing, then dispatches by `AppMode`. `AppMode::Print` and `AppMode::Json` share `run_print_mode`; errors from that path are printed to stderr with an `Error:` prefix and converted to exit code `1`. Interactive, daemon, ACP, and RPC modes are routed elsewhere by the same dispatcher. [crates/pa-cli/src/print_runtime.rs:21-77]()

The file describes the print runtime as a headless, single-shot prompt-to-answer path using the `pa-core` session engine and a real `pa-ai` provider. The dispatcher itself does not expose the internal stages of `run_print_mode`; those details are implemented later in the same file. [crates/pa-cli/src/print_runtime.rs:1-3]()

| Concern | Code entity | Documented role |
|---|---|---|
| CLI runtime entry | `PrintRuntime::run` | Selects the runtime path from `RunOptions` and `AppMode`. [crates/pa-cli/src/print_runtime.rs:21-43]() |
| Print and JSON dispatch | `run_print_mode` | Shared path for `AppMode::Print` and `AppMode::Json`. [crates/pa-cli/src/print_runtime.rs:34-43]() |
| Unwired subsystem reporting | `MissingSubsystem` | The `Runtime` result type distinguishes missing wiring from runtime errors handled by the dispatcher. [crates/pa-cli/src/print_runtime.rs:23-24]()` |
| Session assembly | `SessionEngineConfig` | Carries the working directory, agent directory, model/provider stream, session manager, and runtime wiring into session creation. [crates/pa-core/src/session_engine/engine.rs:25-50]() |

Sources: `crates/pa-cli/src/print_runtime.rs:1-77`, `crates/pa-core/src/session_engine/engine.rs:25-50`

### Print session embedding

`SessionEngineConfig` includes an explicit `daemonless` flag. Its documentation states that a daemonless session has no external scheduler or bash-completion wake to start a turn; print sessions are daemonless whether or not they have an inline-subagent host. The same configuration surface exposes optional goal-context purge and queued-steering probes, plus an embedding-owned `should_stop_after_turn` boundary. These are seams for a headless embedding to coordinate turn continuation and stopping without the daemon worker lane. [crates/pa-core/src/session_engine/engine.rs:57-80]()

`SessionEngine` exposes the `goal_driver` instance used by both `/goal` and kernel `goal.complete()` handlers, so those interfaces observe the same goal state machine. [crates/pa-core/src/session_engine/engine.rs:114-127]()

Sources: `crates/pa-core/src/session_engine/engine.rs:57-80`, `crates/pa-core/src/session_engine/engine.rs:114-127`

### Natural-language invocation to code entities

**Diagram 1: Print invocation and runtime dispatch**

```mermaid
flowchart LR
  A["Non-interactive print invocation"] --> B["RunOptions"]
  B --> C["PrintRuntime::run"]
  C --> D["AppMode::Print"]
  C --> E["AppMode::Json"]
  D --> F["run_print_mode"]
  E --> F
  F --> G["pa-core SessionEngine"]
  G --> H["pa-ai provider stream"]
  C --> I["stderr Error and exit code 1"]
```

`PrintRuntime::run` routes both print modes to `run_print_mode`, and routes failures from that path to stderr and exit code `1`. The runtime module describes the headless execution as using the core session engine and a real provider. [crates/pa-cli/src/print_runtime.rs:1-3]()[crates/pa-cli/src/print_runtime.rs:21-43]()

Sources: `crates/pa-cli/src/print_runtime.rs:1-3`, `crates/pa-cli/src/print_runtime.rs:21-43`

---

## 2. Print Session Commands

Print mode’s session-command adapter handles `/compact`, `/refine`, `/goal`, and `/autonomous` through the `pa-core` `execute_session_command` executor. The adapter emits print-facing event shapes around command execution; its module documentation states that a failed command rejects the prompt wait, reports on stderr, exits non-zero, and does not proceed to later prompts. [crates/pa-cli/src/print_session_command.rs:1-5]()

`execute_prompt_session_command` emits `preparing` and `running` command-phase frames, then emits the durable command echo row before executing the command. For `/compact`, it emits `compaction_start` before invoking the executor. It records the pre-execution entry count so the `/refine` path can later retrieve newly appended refinement rows. [crates/pa-cli/src/print_session_command.rs:79-118]()

| Command | Print-mode behavior shown in the adapter |
|---|---|
| `/compact` | Parses non-empty command arguments as custom summary-focus instructions; emits `compaction_start`; after execution, emits the compaction state row when present and a `compaction_end` result or warning/error event. [crates/pa-cli/src/print_session_command.rs:20-24]()[crates/pa-cli/src/print_session_command.rs:97-145]() |
| `/refine` | Reads refinement rows added since the pre-execution entry count, emits them as message pairs, then emits `refine_complete` or `refine_failed`. [crates/pa-cli/src/print_session_command.rs:106-108]()[crates/pa-cli/src/print_session_command.rs:146-161]() |
| `/goal` | Forces a goal-state update after the command changes goal state. [crates/pa-cli/src/print_session_command.rs:163-167]() |
| `/autonomous` | Is among the supported print session commands and is executed via `execute_session_command`; the visible adapter constructs `SessionCommandParams` with mutable autonomous runtime state. [crates/pa-cli/src/print_session_command.rs:1-5]()[crates/pa-cli/src/print_session_command.rs:109-118]() |

For `/compact`, the successful `compaction_end` event includes the summary, first kept entry ID, tokens before compaction, and details; optional custom instructions are included when supplied. An unsuccessful result distinguishes a skipped compaction (warning severity) from a failure (error severity). [crates/pa-cli/src/print_session_command.rs:26-55]()[crates/pa-cli/src/print_session_command.rs:58-76]()[crates/pa-cli/src/print_session_command.rs:119-145]()

For `/goal`, the adapter publishes the changed goal state before emitting any queue-hold frame associated with a returned continuation message. This ordering lets consumers observe the new goal state before the queued continuation’s preview. [crates/pa-cli/src/print_session_command.rs:163-171]()

Sources: `crates/pa-cli/src/print_session_command.rs:1-5`, `crates/pa-cli/src/print_session_command.rs:20-24`, `crates/pa-cli/src/print_session_command.rs:26-76`, `crates/pa-cli/src/print_session_command.rs:79-171`

---

## 3. Print Goal Loop and Goal Driver Progress

### `PrintGoalSurface`

`PrintGoalSurface` is the print-facing goal surface. It stores whether JSON output is enabled, an event sink, whether the latest settled turn crossed the goal budget, a queued goal turn, the active action label, action-frame state, and the last published goal state. Its default sink prints JSON values to stdout, but `emit` invokes the sink only in JSON mode. [crates/pa-cli/src/print_goal.rs:18-20]()[crates/pa-cli/src/print_goal.rs:93-124]()[crates/pa-cli/src/print_goal.rs:142-146]()

The goal publication path seeds a deduplication baseline from `engine.goal_state()`. Later, `publish_goal_update` compares the prior and current states using `goal_update_dedupe_projection`; it emits a `goal_update` only when that projection changes. The projection is explicitly age-invariant, so wall-clock age changes alone do not trigger a duplicate event. [crates/pa-cli/src/print_goal.rs:148-170]()

| State or method | Role |
|---|---|
| `budget_crossed` | Atomic flag recording whether the latest settled turn’s usage crossed the goal budget for the driver to consume. [crates/pa-cli/src/print_goal.rs:93-101]() |
| `queued` | Mutex-protected pending goal turn, including its message and queue lane. [crates/pa-cli/src/print_goal.rs:36-42]()[crates/pa-cli/src/print_goal.rs:65-69]()[crates/pa-cli/src/print_goal.rs:100-101]() |
| `active_label` | Label of the action currently being admitted, or `None` when none is active. [crates/pa-cli/src/print_goal.rs:102-103]() |
| `seed_publish_baseline` | Captures the current engine goal state so attaching does not announce the existing state as a new update. [crates/pa-cli/src/print_goal.rs:148-151]() |
| `publish_goal_update` | Emits a changed goal state after deduplication. [crates/pa-cli/src/print_goal.rs:153-170]() |
| `EventSink` | Abstracts where boundary JSON events go; production uses stdout, while tests can supply a captured sink. [crates/pa-cli/src/print_goal.rs:18-20]()[crates/pa-cli/src/print_goal.rs:127-140]() |

Sources: `crates/pa-cli/src/print_goal.rs:18-20`, `crates/pa-cli/src/print_goal.rs:36-69`, `crates/pa-cli/src/print_goal.rs:93-170`

### Goal continuation and queue lanes

The goal surface distinguishes `Steering` from `FollowUp` queue lanes. `NaturalContinuation` describes the outcomes the composed natural-turn-end hook can return: queued input owns the boundary, a requested compaction consumes the stop, threshold compaction defers the continuation, unsettled inline RLM work holds the mint, a goal row is minted, or the hook falls through to the autonomous arm. [crates/pa-cli/src/print_goal.rs:36-63]()

The print goal module documents its scope as usage-accounting publication, an armed budget steer, a threshold-held continuation, and queue-phase frames. It also identifies `UsageOutcome` from `pa_core::session_engine::goal_driver` as part of the goal runtime contract. The detailed driver rules are in the core goal-driver modules, which are not included in the supplied source excerpts; this page therefore describes only the visible print-side interface and boundary outcomes. [crates/pa-cli/src/print_goal.rs:1-4]()[crates/pa-cli/src/print_goal.rs:8-15]()[crates/pa-cli/src/print_goal.rs:44-63]()[crates/pa-cli/src/print_goal.rs:93-111]()

### Natural-language progress to code entities

**Diagram 2: Goal progress, queue ownership, and event publication**

```mermaid
flowchart TD
  A["Settled goal turn"] --> B["PrintGoalSurface::budget_crossed"]
  B --> C["NaturalContinuation"]
  C -->| "QueuedInput" | D["Queue owns boundary"]
  C -->| "RequestedCompaction" | E["Compaction consumes stop"]
  C -->| "ThresholdDue" | F["Threshold compaction holds mint"]
  C -->| "HeldForRlmWork" | G["Inline RLM quiescence holds mint"]
  C -->| "GoalRow" | H["QueuedGoalTurn"]
  C -->| "FallThrough" | I["Autonomous arm may consult"]
  H --> J["QueueLane::Steering"]
  H --> K["QueueLane::FollowUp"]
  L["SessionEngine::goal_state"] --> M["PrintGoalSurface::publish_goal_update"]
  M --> N["goal_update dedupe projection"]
  N --> O["EventSink"]
```

The diagram maps print-side queue and publication types to their documented roles. In particular, the queue lane is carried by `QueuedGoalTurn`, and goal publication reads state from `SessionEngine` before applying its deduplication projection and event sink. [crates/pa-cli/src/print_goal.rs:36-63]()[crates/pa-cli/src/print_goal.rs:65-69]()[crates/pa-cli/src/print_goal.rs:142-170]()

Sources: `crates/pa-cli/src/print_goal.rs:36-69`, `crates/pa-cli/src/print_goal.rs:142-170`

---

## 4. Boundary Handling and Session State

### Turn and goal boundaries

Print-mode goal continuation is coordinated at natural turn boundaries. The `NaturalContinuation` outcomes identify cases where the run must not mint a new row or must defer it: queued input takes ownership of the boundary; requested compaction consumes the stop; threshold compaction holds an owed mint; and unsettled inline RLM work defers delivery until descendants settle. [crates/pa-cli/src/print_goal.rs:44-63]()

The core `SessionEngineConfig` exposes embedding-level boundary seams: `queued_goal_context_purge` is invoked at goal pause/clear/start sites and after kernel `goal.complete`; `queued_steering_probe` reports whether steering work is queued or mid-selection; and `should_stop_after_turn` lets the embedding yield a run and own any continuation. [crates/pa-core/src/session_engine/engine.rs:72-80]()

The print session-command adapter also provides command-specific boundary output. It emits command phase frames around execution, publishes goal changes after `/goal`, and emits compaction and refinement events in the command’s output stream. [crates/pa-cli/src/print_session_command.rs:79-105]()[crates/pa-cli/src/print_session_command.rs:119-171]()

Sources: `crates/pa-cli/src/print_goal.rs:44-63`, `crates/pa-core/src/session_engine/engine.rs:72-80`, `crates/pa-cli/src/print_session_command.rs:79-171`

### Session assembly and daemonless operation

The engine configuration distinguishes print’s daemonless lifecycle from daemon-worker operation. It also accepts optional RLM host and usage-store integrations, model and provider stream configuration, a session manager, and other runtime wiring. Print sessions can therefore use the shared session engine while explicitly selecting an embedding-specific set of services. [crates/pa-core/src/session_engine/engine.rs:25-50]()[crates/pa-core/src/session_engine/engine.rs:57-71]()

The visible configuration comments specifically state that a daemonless session has no external scheduler or bash-completion wake starting turns, and that print sessions use this mode with or without an inline-subagent host. [crates/pa-core/src/session_engine/engine.rs:57-65]()

Sources: `crates/pa-core/src/session_engine/engine.rs:25-50`, `crates/pa-core/src/session_engine/engine.rs:57-71`

### Inline RLM quiescence

Print mode has an inline RLM subagent runtime implemented in `print_rlm.rs`. Its module-level contract describes an in-process child-session host, agent-messaging controller, quiescence drive, and exit disposal. It explicitly says the print run waits for RLM quiescence rather than merely waiting for headless idle. [crates/pa-cli/src/print_rlm.rs:1-7]()

`InlineSessionNode` is the shared ownership node for the host, messaging controller, and quiescence drive. It tracks child sessions, pending message receipts, activity notifications, recursion depth, disposal, and a weak reference to the session engine. `InlineChild` represents a spawned child with its node, engine, driver task, and live state. [crates/pa-cli/src/print_rlm.rs:48-84]()[crates/pa-cli/src/print_rlm.rs:144-154]()

**Diagram 3: Print session, inline RLM children, and quiescence**

```mermaid
flowchart TD
  A["Print run"] --> B["InlineSessionNode"]
  B --> C["SessionEngine"]
  B --> D["RlmSubagentHost"]
  D --> E["InlineChild"]
  E --> F["Child InlineSessionNode"]
  E --> G["Child SessionEngine"]
  B --> H["AgentMessageController"]
  F --> H
  B --> I["activity Notify"]
  E --> J["pending_receipts"]
  I --> K["Quiescence drive"]
  J --> K
  K --> L["Print run remains open until descendants settle"]
  B --> M["disposed"]
  M --> K
```

`InlineSessionNode` is documented as the shared ownership graph behind hosting, messaging, and quiescence. Its activity notification fires for events the quiescence drive waits on, including delivered messages, child settlement, reruns, and disposal. [crates/pa-cli/src/print_rlm.rs:48-84]()

Sources: `crates/pa-cli/src/print_rlm.rs:1-7`, `crates/pa-cli/src/print_rlm.rs:48-84`, `crates/pa-cli/src/print_rlm.rs:144-154`

---

## 5. Key Code Entities

| Entity | Responsibility |
|---|---|
| `PrintRuntime` | Implements `Runtime`; dispatches print and JSON modes to `run_print_mode` and turns runtime errors into stderr output and exit code `1`. [crates/pa-cli/src/print_runtime.rs:21-43]() |
| `run_print_mode` | Entry selected by the print/JSON dispatcher for headless execution. [crates/pa-cli/src/print_runtime.rs:34-43]() |
| `SessionEngineConfig` | Session assembly configuration, including `daemonless`, goal-boundary callbacks, and optional RLM integrations. [crates/pa-core/src/session_engine/engine.rs:25-80]() |
| `SessionEngine::goal_driver` | Shared goal-driver instance observed by `/goal` and kernel `goal.complete()`. [crates/pa-core/src/session_engine/engine.rs:114-127]() |
| `execute_prompt_session_command` | Executes a print session command through `execute_session_command` and emits command-specific output. [crates/pa-cli/src/print_session_command.rs:79-118]() |
| `PrintGoalSurface` | Holds print-side goal budget/queue state and publishes deduplicated goal updates. [crates/pa-cli/src/print_goal.rs:93-170]() |
| `NaturalContinuation` | Represents the goal/autonomous continuation decisions at the natural turn-end boundary. [crates/pa-cli/src/print_goal.rs:44-63]() |
| `InlineSessionNode` | Owns the print RLM session tree state used by hosting, messaging, and quiescence. [crates/pa-cli/src/print_rlm.rs:48-84]() |

Sources: `crates/pa-cli/src/print_runtime.rs:21-43`, `crates/pa-core/src/session_engine/engine.rs:25-80`, `crates/pa-core/src/session_engine/engine.rs:114-127`, `crates/pa-cli/src/print_session_command.rs:79-118`, `crates/pa-cli/src/print_goal.rs:44-63`, `crates/pa-cli/src/print_goal.rs:93-170`, `crates/pa-cli/src/print_rlm.rs:48-84`

---

## Conclusion

Print mode dispatches non-interactive print and JSON invocations through `run_print_mode`; session commands use the shared core executor and add print-specific event framing. Goal progress is represented at the print boundary by `PrintGoalSurface`, which tracks queued work and emits deduplicated goal updates. Boundary outcomes account for queued input, compaction, inline RLM work, and fall-through to autonomous handling. The session engine’s explicit daemonless and callback seams let the print embedding own its turn lifecycle without relying on a daemon worker. [crates/pa-cli/src/print_runtime.rs:21-43]()[crates/pa-cli/src/print_session_command.rs:79-171]()[crates/pa-cli/src/print_goal.rs:44-63]()[crates/pa-core/src/session_engine/engine.rs:57-80]()

Sources: `crates/pa-cli/src/print_runtime.rs:21-43`, `crates/pa-cli/src/print_session_command.rs:79-171`, `crates/pa-cli/src/print_goal.rs:44-63`, `crates/pa-core/src/session_engine/engine.rs:57-80`

---

# Page: ACP and RPC Modes

# ACP and RPC Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/tests/acp_mode_e2e.rs](crates/pa-cli/tests/acp_mode_e2e.rs)
- [crates/pa-core/src/session/window.rs](crates/pa-core/src/session/window.rs)
- [crates/pa-core/src/session/window_cache.rs](crates/pa-core/src/session/window_cache.rs)
- [crates/pa-core/src/session_engine/error_classify.rs](crates/pa-core/src/session_engine/error_classify.rs)
- [crates/pa-daemon/src/acp/daemon.rs](crates/pa-daemon/src/acp/daemon.rs)
- [crates/pa-daemon/src/acp/meta.rs](crates/pa-daemon/src/acp/meta.rs)
- [crates/pa-daemon/src/acp/mod.rs](crates/pa-daemon/src/acp/mod.rs)
- [crates/pa-daemon/src/acp/producer.rs](crates/pa-daemon/src/acp/producer.rs)
- [crates/pa-daemon/src/acp/wire_config.rs](crates/pa-daemon/src/acp/wire_config.rs)
- [crates/pa-daemon/src/acp/wire_events.rs](crates/pa-daemon/src/acp/wire_events.rs)
- [crates/pa-daemon/src/protocol.rs](crates/pa-daemon/src/protocol.rs)
- [crates/pa-daemon/src/rpc/session.rs](crates/pa-daemon/src/rpc/session.rs)
- [crates/pa-daemon/src/ts_era.rs](crates/pa-daemon/src/ts_era.rs)
- [crates/pa-daemon/src/update_restore.rs](crates/pa-daemon/src/update_restore.rs)
- [crates/pa-daemon/src/worker/config.rs](crates/pa-daemon/src/worker/config.rs)
- [crates/pa-daemon/src/worker/input.rs](crates/pa-daemon/src/worker/input.rs)
- [crates/pa-daemon/src/worker/prompt_image_tests.rs](crates/pa-daemon/src/worker/prompt_image_tests.rs)
- [crates/pa-daemon/src/worker/tests/connection_state_tests.rs](crates/pa-daemon/src/worker/tests/connection_state_tests.rs)
- [crates/pa-daemon/src/worker/tests/windowed_attach_tests.rs](crates/pa-daemon/src/worker/tests/windowed_attach_tests.rs)
- [crates/pa-daemon/tests/command_breadth.rs](crates/pa-daemon/tests/command_breadth.rs)
- [crates/pa-types/src/daemon/command.rs](crates/pa-types/src/daemon/command.rs)
- [crates/pa-types/src/daemon/plane.rs](crates/pa-types/src/daemon/plane.rs)

</details>



## Purpose and Scope

This page describes the daemon-attached ACP JSON-RPC transport and the daemon command protocol it uses to operate a session. ACP accepts requests over stdio, maps them to daemon session commands, and publishes session events as ACP updates. The page also distinguishes that transport from the daemon’s broader RPC session surface. [crates/pa-daemon/src/acp/daemon.rs:1-21]()

Sources: `crates/pa-daemon/src/acp/daemon.rs:1-21`

---

## 1. Daemon-Attached ACP Transport

ACP runs as a JSON-RPC interface attached to a daemon session. Startup creates and attaches the session selected by the CLI session flags. `session/new` binds the ACP session to it; MCP server admission is sent through `replace_acp_mcp_servers`. Prompts run through `prompt_and_wait`, while streamed session events are translated into ACP updates. [crates/pa-daemon/src/acp/daemon.rs:1-12]()

The transport is implemented in `crates/pa-daemon/src/acp/daemon.rs`. `DaemonLink` connects to the supervisor socket, writes JSONL command frames, and classifies incoming daemon frames. Its connection setup has a three-second socket-connect timeout; the reader recognizes `daemon_hello`, `response`, `session_event`, and `heartbeats_changed` frames. [crates/pa-daemon/src/acp/daemon.rs:56-80]()[crates/pa-daemon/src/acp/daemon.rs:87-153]()

The ACP handler also uses daemon worker commands for model and thinking-level configuration: it reads live state with `get_connection_state`, discovers models with `get_available_models`, and applies selections using `set_model` or `set_thinking_level`. [crates/pa-daemon/src/acp/daemon.rs:18-21]()

Sources: `crates/pa-daemon/src/acp/daemon.rs:1-21`; `crates/pa-daemon/src/acp/daemon.rs:56-80`; `crates/pa-daemon/src/acp/daemon.rs:87-153`

### Transport and request flow

The JSON-RPC stdio endpoint and the daemon socket are separate legs: ACP frames arrive from the client, while `DaemonLink` exchanges daemon protocol frames with the supervisor. The ACP end-to-end test describes the real binary serving JSON-RPC over stdio on the daemon-attached transport. [crates/pa-cli/tests/acp_mode_e2e.rs:13-17]()

**Diagram: ACP stdio requests through `DaemonLink`**

```mermaid
flowchart LR
    Client["ACP client"]
    Stdio["stdio JSON-RPC"]
    ACP["crates/pa-daemon/src/acp/daemon.rs"]
    Link["DaemonLink"]
    Socket["supervisor socket"]
    Supervisor["supervisor daemon"]
    Worker["worker session"]

    Client --> Stdio
    Stdio --> ACP
    ACP --> Link
    Link -->|"JSONL daemon commands"| Socket
    Socket --> Supervisor
    Supervisor --> Worker
    Worker -->|"session events"| Supervisor
    Supervisor -->|"session_event frames"| Link
    Link --> ACP
    ACP -->|"session/update notifications"| Stdio
```

Sources: `crates/pa-cli/tests/acp_mode_e2e.rs:13-17`; `crates/pa-daemon/src/acp/daemon.rs:1-21`; `crates/pa-daemon/src/acp/daemon.rs:56-80`; `crates/pa-daemon/src/acp/daemon.rs:87-140`

---

## 2. ACP Session Operations

### `session/new`, prompt, and cancellation

The ACP implementation creates and attaches the daemon session during startup. The `session/new` operation binds that session for ACP, admits MCP servers through `replace_acp_mcp_servers`, and uses an update producer to coordinate session notifications with the response. [crates/pa-daemon/src/acp/daemon.rs:5-8]()

Each prompt is run with `prompt_and_wait`. The session’s streamed events are mapped to ACP updates, and turn settlement includes a response boundary, a completion envelope, a terminal frame after the RLM family settles, and a stop reason. The stop sequence cancels outstanding children. [crates/pa-daemon/src/acp/daemon.rs:7-12]()

At the worker command layer, `Worker::handle_prompt` checks that the session has been created, reads the message and images, and rejects a prompt that contains neither text nor images. It accepts an optional `streamingBehavior`; when a session is busy, the worker queues the prompt, using the steering or follow-up lane as appropriate. [crates/pa-daemon/src/worker/input.rs:14-31]()[crates/pa-daemon/src/worker/input.rs:95-139]()

The provided implementation overview states that the ACP stop sequence cancels outstanding children; it does not expose the detailed ACP `cancel` handler implementation in the supplied excerpts. [crates/pa-daemon/src/acp/daemon.rs:9-12]()

Sources: `crates/pa-daemon/src/acp/daemon.rs:5-12`; `crates/pa-daemon/src/worker/input.rs:14-31`; `crates/pa-daemon/src/worker/input.rs:95-139`

### Turn correlation and update ordering

`UpdateProducer` is the per-session producer for ACP `session/update` notifications. It maintains an event sequence and prompt-turn identifiers, and assigns phases and optional outcomes to published updates. [crates/pa-daemon/src/acp/producer.rs:1-5]()[crates/pa-daemon/src/acp/producer.rs:24-51]()

`begin_prompt` allocates the causal prompt-turn identifier; `finish_prompt` clears the active identifier when the matching turn ends. The producer holds updates while the `session/new` response has not yet been queued, then flushes them when `commit_session_new_response` opens admission. `close` fences the producer and discards held updates. [crates/pa-daemon/src/acp/producer.rs:62-107]()

When publishing, the producer increments `event_sequence`, stamps the update’s ACP metadata with the prompt-turn identifier, sequence, phase, and outcome, and emits a `session/update` notification. Correlation and publication occur while holding the producer-state lock, preserving sequence order in delivery. [crates/pa-daemon/src/acp/producer.rs:109-178]()

Sources: `crates/pa-daemon/src/acp/producer.rs:1-5`; `crates/pa-daemon/src/acp/producer.rs:24-51`; `crates/pa-daemon/src/acp/producer.rs:62-107`; `crates/pa-daemon/src/acp/producer.rs:109-178`

**Diagram: prompt admission and `UpdateProducer` publication**

```mermaid
sequenceDiagram
    participant Host as "ACP host"
    participant Daemon as "daemon.rs"
    participant Producer as "UpdateProducer"
    participant Supervisor as "supervisor"
    participant Worker as "worker session"

    Host->>Daemon: "session/new"
    Daemon->>Supervisor: "create and attach daemon session"
    Daemon->>Supervisor: "replace_acp_mcp_servers"
    Daemon->>Producer: "create producer in Buffering mode"
    Daemon-->>Host: "session/new response"
    Daemon->>Producer: "commit_session_new_response"
    Producer-->>Host: "flush held session/update frames"

    Host->>Daemon: "prompt"
    Daemon->>Producer: "begin_prompt"
    Daemon->>Supervisor: "prompt_and_wait"
    Supervisor->>Worker: "deliver prompt"
    Worker-->>Supervisor: "session events"
    Supervisor-->>Daemon: "session_event frames"
    Daemon->>Producer: "publish mapped ACP updates"
    Producer-->>Host: "session/update notifications"
    Daemon->>Producer: "finish_prompt"
    Daemon-->>Host: "prompt response"
```

Sources: `crates/pa-daemon/src/acp/daemon.rs:5-12`; `crates/pa-daemon/src/acp/producer.rs:62-99`; `crates/pa-daemon/src/acp/producer.rs:109-178`

---

## 3. Wire Events and ACP Metadata

Daemon session events are classified by `DaemonLink` as `session_event` frames and forwarded for ACP processing. The ACP daemon module includes `wire_events` and uses `WireMappingState` to translate those worker events into ACP session updates. [crates/pa-daemon/src/acp/daemon.rs:35-43]()[crates/pa-daemon/src/acp/daemon.rs:131-133]()

The implementation overview specifically notes that worker `goal_update` session events surface through the `wire_events.rs` mapping. The exact event-to-update mapping details are not present in the supplied excerpt, so this page does not enumerate individual mapped event types. [crates/pa-daemon/src/acp/daemon.rs:13-16]()

`UpdateProducer::correlate` merges correlation data into the update’s `_meta` namespace rather than dropping existing namespace data. It then constructs the `session/update` JSON-RPC notification with the ACP session ID and update payload. [crates/pa-daemon/src/acp/producer.rs:137-178]()

Sources: `crates/pa-daemon/src/acp/daemon.rs:35-43`; `crates/pa-daemon/src/acp/daemon.rs:131-133`; `crates/pa-daemon/src/acp/daemon.rs:13-16`; `crates/pa-daemon/src/acp/producer.rs:137-178`

---

## 4. Config Options and Model Selection

The ACP picker state is represented by `HostedConfig`, which contains a mutex for serializing configuration operations, the currently published options, and the discovered model list. [crates/pa-daemon/src/acp/wire_config.rs:21-27]()

`handle_set_config_option` parses the request, resolves its ACP session ID to the active daemon session, and rejects an unknown ACP session. It serializes configuration work through `HostedConfig.queue` and checks that the session has not closed before applying the change. [crates/pa-daemon/src/acp/wire_config.rs:29-73]()

For a model selection, `apply_wire_config` reads the live connection state. If the selected model is already current, it avoids rediscovery. Otherwise, it fetches available models, validates the requested value against that list, and applies the selection through a daemon `SetModel` command. [crates/pa-daemon/src/acp/wire_config.rs:141-185]()

After applying a configuration change, the handler refreshes the wire configuration and returns the updated options. A refresh failure is returned as an error rather than acknowledging stale options. The daemon ACP overview identifies `set_thinking_level` as the corresponding worker command for changing thinking level. [crates/pa-daemon/src/acp/wire_config.rs:89-104]()[crates/pa-daemon/src/acp/daemon.rs:18-21]()

Sources: `crates/pa-daemon/src/acp/wire_config.rs:21-27`; `crates/pa-daemon/src/acp/wire_config.rs:29-73`; `crates/pa-daemon/src/acp/wire_config.rs:89-104`; `crates/pa-daemon/src/acp/wire_config.rs:141-185`; `crates/pa-daemon/src/acp/daemon.rs:18-21`

**Diagram: ACP picker selection through worker commands**

```mermaid
flowchart LR
    Host["ACP host"]
    Handler["handle_set_config_option"]
    Config["HostedConfig"]
    State["get_connection_state"]
    Discovery["get_available_models"]
    Apply["set_model or set_thinking_level"]
    Refresh["refresh_wire_config"]
    Producer["UpdateProducer"]
    Reply["refreshed config options"]

    Host --> Handler
    Handler --> Config
    Handler --> State
    State --> Handler
    Handler --> Discovery
    Discovery --> Handler
    Handler --> Apply
    Apply --> Refresh
    Refresh --> Producer
    Refresh --> Reply
    Reply --> Host
```

Sources: `crates/pa-daemon/src/acp/wire_config.rs:21-27`; `crates/pa-daemon/src/acp/wire_config.rs:29-104`; `crates/pa-daemon/src/acp/wire_config.rs:141-185`

---

## 5. Daemon RPC Session Surface

The daemon protocol is shared through `pa_types::daemon` and re-exported by `crates/pa-daemon/src/protocol.rs`. Its `DaemonCommand` union represents client commands; the envelope carries a command ID, protocol information, optional client ID, and command body. [crates/pa-types/src/daemon/command.rs:41-65]()[crates/pa-types/src/daemon/command.rs:115-123]()[crates/pa-daemon/src/protocol.rs:1-15]()

The command surface includes session operations such as `create`, `attach`, `detach`, `kill`, `prompt`, `prompt_and_wait`, `abort`, `wait_for_idle`, `wait_for_headless_completion`, `get_connection_state`, `get_available_models`, `set_model`, and `set_thinking_level`. The daemon’s `KNOWN_COMMAND_TYPES` list documents the accepted command names. [crates/pa-daemon/src/protocol.rs:47-99]()[crates/pa-daemon/src/protocol.rs:117-155]()

`PromptInput` defines a shared daemon prompt payload shape with optional content, images, streaming behavior, queue policy, custom message, and admission ID fields. At the worker boundary, `handle_prompt` validates the text/image input and assigns it to the appropriate input lane. [crates/pa-types/src/daemon/command.rs:82-113]()[crates/pa-daemon/src/worker/input.rs:14-31]()[crates/pa-daemon/src/worker/input.rs:95-139]()

The ACP transport uses this daemon command surface rather than directly invoking the worker. For example, ACP prompt execution is described as `prompt_and_wait`, and ACP model/effort selection is described as using worker wire commands. [crates/pa-daemon/src/acp/daemon.rs:5-12]()[crates/pa-daemon/src/acp/daemon.rs:18-21]()

Sources: `crates/pa-types/src/daemon/command.rs:41-65`; `crates/pa-types/src/daemon/command.rs:82-113`; `crates/pa-types/src/daemon/command.rs:115-123`; `crates/pa-daemon/src/protocol.rs:1-15`; `crates/pa-daemon/src/protocol.rs:47-99`; `crates/pa-daemon/src/protocol.rs:117-155`; `crates/pa-daemon/src/worker/input.rs:14-31`; `crates/pa-daemon/src/worker/input.rs:95-139`

### Protocol entities at a glance

| System role | Code entity | Responsibility |
|---|---|---|
| ACP daemon transport | `DaemonLink` | Connects to the supervisor socket and classifies daemon frames. [crates/pa-daemon/src/acp/daemon.rs:56-80]()[crates/pa-daemon/src/acp/daemon.rs:87-140]() |
| ACP update publication | `UpdateProducer` | Sequences, correlates, buffers, and sends session updates. [crates/pa-daemon/src/acp/producer.rs:24-51]()[crates/pa-daemon/src/acp/producer.rs:109-178]() |
| ACP configuration handling | `handle_set_config_option` | Validates the ACP session, serializes config changes, and returns refreshed options. [crates/pa-daemon/src/acp/wire_config.rs:29-104]() |
| Daemon protocol contract | `DaemonCommandEnvelope` and `DaemonCommand` | Defines the command envelope and typed daemon command union. [crates/pa-types/src/daemon/command.rs:41-65]()[crates/pa-types/src/daemon/command.rs:115-123]() |
| Worker prompt admission | `Worker::handle_prompt` | Validates and queues worker prompt input. [crates/pa-daemon/src/worker/input.rs:14-31]()[crates/pa-daemon/src/worker/input.rs:95-139]() |

Sources: `crates/pa-daemon/src/acp/daemon.rs:56-80`; `crates/pa-daemon/src/acp/daemon.rs:87-140`; `crates/pa-daemon/src/acp/producer.rs:24-51`; `crates/pa-daemon/src/acp/producer.rs:109-178`; `crates/pa-daemon/src/acp/wire_config.rs:29-104`; `crates/pa-types/src/daemon/command.rs:41-65`; `crates/pa-types/src/daemon/command.rs:115-123`; `crates/pa-daemon/src/worker/input.rs:14-31`; `crates/pa-daemon/src/worker/input.rs:95-139`

---

## 6. Natural Language and Code Entity Maps

### ACP request and event path

**Diagram: ACP system names mapped to implementation entities**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural language space"]
        Host["ACP host"]
        Session["hosted session"]
        Events["session events"]
        Pickers["model and thinking pickers"]
    end

    subgraph CodeEntities["Code entity space"]
        Stdio["acp_mode_e2e.rs"]
        Daemon["acp/daemon.rs"]
        Link["DaemonLink"]
        WorkerCommand["prompt_and_wait"]
        EventsModule["acp/wire_events.rs"]
        Producer["UpdateProducer"]
        Config["handle_set_config_option"]
        ConfigCommands["get_connection_state and get_available_models"]
    end

    Host --> Stdio
    Stdio --> Daemon
    Daemon --> Link
    Link --> WorkerCommand
    WorkerCommand --> Session
    Session --> Events
    Events --> EventsModule
    EventsModule --> Producer
    Producer --> Host
    Pickers --> Config
    Config --> ConfigCommands
    ConfigCommands --> Session
```

Sources: `crates/pa-cli/tests/acp_mode_e2e.rs:13-17`; `crates/pa-daemon/src/acp/daemon.rs:5-21`; `crates/pa-daemon/src/acp/daemon.rs:35-43`; `crates/pa-daemon/src/acp/producer.rs:24-51`; `crates/pa-daemon/src/acp/wire_config.rs:29-73`

### Daemon command surface

**Diagram: daemon session actions mapped to protocol and worker entities**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural language space"]
        Client["daemon client"]
        SessionActions["session commands"]
        PromptAction["prompt and wait"]
        ConfigAction["model and thinking selection"]
    end

    subgraph CodeEntities["Code entity space"]
        Envelope["DaemonCommandEnvelope"]
        Union["DaemonCommand"]
        KnownTypes["KNOWN_COMMAND_TYPES"]
        PromptInput["PromptInput"]
        HandlePrompt["Worker::handle_prompt"]
        ACP["acp/daemon.rs"]
        ConfigHandler["handle_set_config_option"]
    end

    Client --> Envelope
    Envelope --> Union
    Union --> KnownTypes
    SessionActions --> Union
    PromptAction --> PromptInput
    PromptInput --> HandlePrompt
    ACP -->|"prompt_and_wait"| Union
    ConfigAction --> ConfigHandler
    ConfigHandler -->|"SetModel and set_thinking_level"| Union
```

Sources: `crates/pa-types/src/daemon/command.rs:41-65`; `crates/pa-types/src/daemon/command.rs:82-123`; `crates/pa-daemon/src/protocol.rs:47-99`; `crates/pa-daemon/src/protocol.rs:117-155`; `crates/pa-daemon/src/worker/input.rs:14-31`; `crates/pa-daemon/src/acp/daemon.rs:5-21`; `crates/pa-daemon/src/acp/wire_config.rs:141-185`

---

## 7. Error Boundaries

ACP prompt failures are converted into JSON-RPC internal errors with structured error data. `turn_failure_error` classifies failures, distinguishes context overflow from model transport failures, and sets `retryable` only for the `model_transport` kind. [crates/pa-daemon/src/acp/mod.rs:26-64]()

The error path uses `classify_error_message` and the provider overflow detector. The accompanying contract states that a host retry is a fresh prompt rather than an idempotent replay, so non-transport failures are not marked retryable by this boundary. [crates/pa-daemon/src/acp/mod.rs:26-37]()[crates/pa-daemon/src/acp/mod.rs:38-63]()

Sources: `crates/pa-daemon/src/acp/mod.rs:26-64`

---

## Summary

ACP is a daemon-attached JSON-RPC transport: it binds an ACP session to a daemon session, routes prompt and configuration operations through daemon commands, and publishes translated session events as sequenced `session/update` notifications. The broader daemon RPC surface is defined by `DaemonCommand` and includes session lifecycle, prompt, state, and configuration commands. [crates/pa-daemon/src/acp/daemon.rs:1-21]()[crates/pa-daemon/src/acp/producer.rs:109-178]()[crates/pa-types/src/daemon/command.rs:115-123]()[crates/pa-daemon/src/protocol.rs:47-99]()

Sources: `crates/pa-daemon/src/acp/daemon.rs:1-21`; `crates/pa-daemon/src/acp/producer.rs:109-178`; `crates/pa-types/src/daemon/command.rs:115-123`; `crates/pa-daemon/src/protocol.rs:47-99`

---

# Page: Session Persistence and Scheduling

# Session Persistence and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-daemon/src/session_store.rs](crates/pa-daemon/src/session_store.rs)
- [crates/pa-daemon/src/session_store/index.rs](crates/pa-daemon/src/session_store/index.rs)
- [crates/pa-daemon/src/session_store/page_walk_tests.rs](crates/pa-daemon/src/session_store/page_walk_tests.rs)
- [crates/pa-daemon/src/session_store/read.rs](crates/pa-daemon/src/session_store/read.rs)
- [crates/pa-daemon/src/session_store/view.rs](crates/pa-daemon/src/session_store/view.rs)
- [crates/pa-daemon/src/session_store/write.rs](crates/pa-daemon/src/session_store/write.rs)
- [crates/pa-daemon/src/session_store_window_tests.rs](crates/pa-daemon/src/session_store_window_tests.rs)
- [crates/pa-daemon/src/session_tree.rs](crates/pa-daemon/src/session_tree.rs)
- [crates/pa-daemon/src/worker_resume_settings_tests.rs](crates/pa-daemon/src/worker_resume_settings_tests.rs)

</details>



This section introduces how Prime Agent persists and navigates sessions, and points to the child page covering rosters, usage, and scheduled jobs. It stays at the subsystem level; see the linked pages for implementation details.

Sources: [crates/pa-daemon/src/session_store.rs:1-5]()

---

## 6.1 Session Store and Tree Navigation

Sessions are stored as JSONL files under `<agent-dir>/sessions/<uuid>.jsonl`. A file begins with a `session` header, followed by entries whose parent IDs form a tree [crates/pa-daemon/src/session_store.rs:1-5](). The `SessionFile` interface exposes session entries and the active leaf; its view walks parent links from that leaf to obtain the active branch [crates/pa-daemon/src/session_store.rs:91-104]()[crates/pa-daemon/src/session_store/view.rs:76-113]().

The store’s read, write, and view responsibilities are split into modules beneath `session_store`; `read.rs` parses session headers and opens files, while `write.rs` provides append and rewrite operations [crates/pa-daemon/src/session_store.rs:40-59]()[crates/pa-daemon/src/session_store/read.rs:122-175]()[crates/pa-daemon/src/session_store/write.rs:28-71](). For details on file layout, tree navigation, forking, discovery, and related persistence behavior, see [Session Store and Tree Navigation](#6.1).

Sources: [crates/pa-daemon/src/session_store.rs:1-5]()[crates/pa-daemon/src/session_store.rs:40-59]()[crates/pa-daemon/src/session_store.rs:91-104]()[crates/pa-daemon/src/session_store/read.rs:122-175]()[crates/pa-daemon/src/session_store/view.rs:76-113]()[crates/pa-daemon/src/session_store/write.rs:28-71]()

### Session Persistence: Concepts and Code Entities

This diagram connects the user-facing idea of a session history to the store and module names used in the codebase.

```mermaid
flowchart LR
    User["Conversation history"] -->|"append_message"| SessionFile["SessionFile"]
    SessionFile -->|"open"| Read["session_store/read.rs"]
    SessionFile -->|"append and rewrite"| Write["session_store/write.rs"]
    SessionFile -->|"active branch view"| View["session_store/view.rs"]
```

Sources: [crates/pa-daemon/src/session_store.rs:40-59]()[crates/pa-daemon/src/session_store/read.rs:122-175]()[crates/pa-daemon/src/session_store/view.rs:76-113]()[crates/pa-daemon/src/session_store/write.rs:28-71]()

### Active Branch and Session Entries

Entries carry IDs and optional parent IDs. `SessionFile::branch` walks from the active leaf toward the root, providing the store’s active path through the session tree [crates/pa-daemon/src/session_store.rs:91-104]()[crates/pa-daemon/src/session_store/view.rs:86-113](). This diagram maps that navigation concept to the entry and view entities.

```mermaid
flowchart TD
    Leaf["Active leaf: leaf_id"] -->|"parent_id links"| Entry["SessionEntry"]
    Entry -->|"parent_id links"| Ancestor["Ancestor SessionEntry"]
    Entry -->|"indexed by id"| ById["SessionFile entry lookup"]
    Leaf -->|"branch walk"| Branch["SessionFile::branch"]
```

Sources: [crates/pa-daemon/src/session_store.rs:91-104]()[crates/pa-daemon/src/session_store/view.rs:76-113]()

---

## 6.2 Rosters, Usage, and Scheduled Jobs

This child page covers the roster, usage, and scheduling topics associated with session lifecycle management. For details on agent and supervisor roster updates, passivation, state getters, usage and cost sidecars, cron storage, heartbeats, and the scheduling catalog, see [Rosters, Usage, and Scheduled Jobs](#6.2).

Sources: [crates/pa-daemon/src/session_store.rs:1-5]()

### Session Lifecycle Topics and Child Page

The following diagram is a navigation map: it links the roster and scheduling topics in natural-language terms to the child page that documents them. It does not specify implementation paths or runtime flows.

```mermaid
flowchart LR
    Lifecycle["Agent and supervisor rosters"] --> Child["Rosters, Usage, and Scheduled Jobs"]
    Usage["Session usage and cost"] --> Child
    Scheduling["Cron and heartbeat scheduling"] --> Child
```

Sources: [crates/pa-daemon/src/session_store.rs:1-5]()

---

## Summary

Session persistence is centered on JSONL files and a `SessionFile` view of entries and the active branch [crates/pa-daemon/src/session_store.rs:1-5]()[crates/pa-daemon/src/session_store/view.rs:76-113](). The child pages provide the deeper coverage: [Session Store and Tree Navigation](#6.1) for persistence and navigation, and [Rosters, Usage, and Scheduled Jobs](#6.2) for roster, usage, and scheduling topics.

Sources: [crates/pa-daemon/src/session_store.rs:1-5]()[crates/pa-daemon/src/session_store/view.rs:76-113]()

---

# Page: Session Store and Tree Navigation

# Session Store and Tree Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-core/src/goals.rs](crates/pa-core/src/goals.rs)
- [crates/pa-core/src/session/manager.rs](crates/pa-core/src/session/manager.rs)
- [crates/pa-core/src/session/manager/repair.rs](crates/pa-core/src/session/manager/repair.rs)
- [crates/pa-core/src/session_engine/admission.rs](crates/pa-core/src/session_engine/admission.rs)
- [crates/pa-core/src/session_engine/session_commands.rs](crates/pa-core/src/session_engine/session_commands.rs)
- [crates/pa-daemon/README.md](crates/pa-daemon/README.md)
- [crates/pa-daemon/src/ownership.rs](crates/pa-daemon/src/ownership.rs)
- [crates/pa-daemon/src/scheduling_catalog.rs](crates/pa-daemon/src/scheduling_catalog.rs)
- [crates/pa-daemon/src/session_scan.rs](crates/pa-daemon/src/session_scan.rs)
- [crates/pa-daemon/src/session_store.rs](crates/pa-daemon/src/session_store.rs)
- [crates/pa-daemon/src/session_store/index.rs](crates/pa-daemon/src/session_store/index.rs)
- [crates/pa-daemon/src/session_store/info.rs](crates/pa-daemon/src/session_store/info.rs)
- [crates/pa-daemon/src/session_store/info_sidecar.rs](crates/pa-daemon/src/session_store/info_sidecar.rs)
- [crates/pa-daemon/src/session_store/page_walk_tests.rs](crates/pa-daemon/src/session_store/page_walk_tests.rs)
- [crates/pa-daemon/src/session_store/read.rs](crates/pa-daemon/src/session_store/read.rs)
- [crates/pa-daemon/src/session_store/tests.rs](crates/pa-daemon/src/session_store/tests.rs)
- [crates/pa-daemon/src/session_store/view.rs](crates/pa-daemon/src/session_store/view.rs)
- [crates/pa-daemon/src/session_store/write.rs](crates/pa-daemon/src/session_store/write.rs)
- [crates/pa-daemon/src/session_store_info_tests.rs](crates/pa-daemon/src/session_store_info_tests.rs)
- [crates/pa-daemon/src/session_store_window_tests.rs](crates/pa-daemon/src/session_store_window_tests.rs)
- [crates/pa-daemon/src/session_tree.rs](crates/pa-daemon/src/session_tree.rs)
- [crates/pa-daemon/src/supervisor/sessions.rs](crates/pa-daemon/src/supervisor/sessions.rs)
- [crates/pa-daemon/src/worker/replacement_gate_tests.rs](crates/pa-daemon/src/worker/replacement_gate_tests.rs)
- [crates/pa-daemon/src/worker_resume_settings_tests.rs](crates/pa-daemon/src/worker_resume_settings_tests.rs)
- [crates/pa-daemon/tests/launch_env_e2e.rs](crates/pa-daemon/tests/launch_env_e2e.rs)
- [crates/pa-daemon/tests/saved_catalog_stream_e2e.rs](crates/pa-daemon/tests/saved_catalog_stream_e2e.rs)
- [crates/pa-tui/src/session_ui/sessions_fork.rs](crates/pa-tui/src/session_ui/sessions_fork.rs)
- [crates/pa-types/src/daemon/launch_env.rs](crates/pa-types/src/daemon/launch_env.rs)
- [crates/pa-types/src/daemon/mod.rs](crates/pa-types/src/daemon/mod.rs)
- [crates/pa-types/src/daemon/outbound.rs](crates/pa-types/src/daemon/outbound.rs)

</details>



## Purpose and scope

This page covers the daemon’s JSONL session store, its read/write and transcript-view surfaces, session-tree navigation from the TUI, and saved-session metadata scanning. The supplied source excerpts do not include the implementations of manager repair, git-context capture, workspace snapshots, or all fork and replacement paths; those topics are identified below without inferring their internal behavior.

Sources: `crates/pa-daemon/src/session_store.rs` [1-5](), `crates/pa-daemon/src/session_store/read.rs` [122-175](), `crates/pa-tui/src/session_ui/sessions_fork.rs` [14-53]()

---

## JSONL Session Files and Session Store Overview

A session is stored as an append-only JSONL file under `<agent-dir>/sessions/`, named `<uuid>.jsonl`. Its first line is a `session` header; subsequent entries carry IDs and optional `parent_id` values, which encode the session tree. The on-disk layout is explicitly described as compatibility-sensitive for TUI reattach, checkpoint/resume, and external tooling. [crates/pa-daemon/src/session_store.rs:1-5]()

`SessionEntry` models the common entry envelope: `type_` is serialized as `type`, `id` identifies the row, `parent_id` links to its parent, `timestamp` records its time, and flattened `fields` preserve type-specific JSON data. [crates/pa-daemon/src/session_store.rs:91-104]()

| Store concept | Implementation surface |
|---|---|
| Session header | `SessionHeader`, re-exported by the store facade. [crates/pa-daemon/src/session_store.rs:86-86]() |
| Entry envelope | `SessionEntry`. [crates/pa-daemon/src/session_store.rs:91-104]() |
| Active branch | `SessionFile::branch()` walks from the branch leaf through parent links and returns the path root-first. [crates/pa-daemon/src/session_store/view.rs:105-114]() |
| Transcript page | `TranscriptPageRows` carries messages, first/last entry IDs, and a `more` flag. [crates/pa-daemon/src/session_store.rs:106-115]() |
| Message slice | `SessionMessages` carries indexed rows and the active-branch total. [crates/pa-daemon/src/session_store.rs:117-124]() |

The store facade divides implementation into read, write, view, index, per-file info, and info-sidecar modules, while re-exporting selected APIs to keep caller paths stable. [crates/pa-daemon/src/session_store.rs:30-80]()

Sources: `crates/pa-daemon/src/session_store.rs` [1-5](), [30-80](), [86-124](), `crates/pa-daemon/src/session_store/view.rs` [105-114]()

---

## Session File Reading, Writing, and Viewing

### Reading and resumable scans

`session_file_name` formats a session ID as `<id>.jsonl`. `parse_session_entries` parses non-empty lines as JSON values and ignores lines that do not parse. [crates/pa-daemon/src/session_store/read.rs:16-33]()

Header-only validation uses a bounded first-line read. The default bound is 512 bytes; the reader refuses to judge a line that exceeds the bound rather than parsing truncated bytes. `parse_session_header_line` requires a JSON object tagged `session` and then deserializes it as `SessionHeader`. `is_valid_session_file` uses this bounded check. [crates/pa-daemon/src/session_store/read.rs:35-47](), [crates/pa-daemon/src/session_store/read.rs:49-104](), [crates/pa-daemon/src/session_store/read.rs:115-120]()

`SessionFile::open` streams the file line by line. It skips blank lines, requires a valid first non-empty session header, and then parses later rows as `SessionEntry`; malformed entry lines are skipped, with the store retaining a count of skipped lines. [crates/pa-daemon/src/session_store/read.rs:122-164](), [crates/pa-daemon/src/session_store/read.rs:165-175]()

Per-file catalog information is represented by `SessionInfo`, including session ID, cwd, name, state, model, parent-session path, RLM depth, creation and modification timestamps, message count, first message, and usage summaries. [crates/pa-daemon/src/session_store/info.rs:11-36]() The scan cache is LRU-bounded, with limits on both cached states and retained usage entries. [crates/pa-daemon/src/session_store/info.rs:82-101](), [crates/pa-daemon/src/session_store/info.rs:144-162]()

The `.info-cache.json` sidecar stores resumable scan state. Its version gate causes an incompatible or unreadable sidecar to be treated as a cache miss; writes use a temporary file followed by rename so a torn write does not replace a complete sidecar. [crates/pa-daemon/src/session_store/info_sidecar.rs:1-10](), [crates/pa-daemon/src/session_store/info_sidecar.rs:19-49](), [crates/pa-daemon/src/session_store/info_sidecar.rs:51-94]()

### Writing and persistence

`SessionEntry::new` assigns an ID, parent ID, timestamp, and fields. `append_entry` uses the current `leaf_id` as the new entry’s parent, indexes the entry, and returns its ID. Convenience methods such as `append_message`, `append_session_state`, `append_session_info`, `append_model_change`, and `append_thinking_level_change` build typed rows through that append path. [crates/pa-daemon/src/session_store/write.rs:10-26](), [crates/pa-daemon/src/session_store/write.rs:53-96]()

`persist_entry` is the durable entry-writing API. `rewrite` writes the header and all entries to a temporary file, flushes and syncs it, and renames it into place. A rewrite is rejected if the store only holds a window or if child-usage recovery is unresolved. [crates/pa-daemon/src/session_store/write.rs:99-145]()

For creation records appended to a resumed file, `persist_appended` serializes only entries after the supplied starting index and writes them through the lease when present; otherwise it uses the window append path with unleased ownership. [crates/pa-daemon/src/session_store/write.rs:28-50]()

### Viewing and branch walks

`SessionFile::branch()` returns the active branch root-first. Internally, `branch_leaf()` resolves the active leaf ID through the entry index, while `walk_back()` follows parent links toward the branch start. A windowed store stops traversal at entries excluded from its retained window. [crates/pa-daemon/src/session_store/view.rs:105-145]()

`SessionMessagesQuery::new` compiles role filters as glob patterns. Its `read` method requests a slice from an in-memory `SessionFile`; `read_file` opens a file in windowed mode and reads the requested slice, with a fallback when the slice reaches the unloaded prefix. [crates/pa-daemon/src/session_store.rs:145-183](), [crates/pa-daemon/src/session_store.rs:185-197]()

The message reply conversion elides snapshot image payloads and returns `{messages, total}`. Each message row includes its index and entry ID. [crates/pa-daemon/src/session_store.rs:126-142]()

Sources: `crates/pa-daemon/src/session_store/read.rs` [16-33](), [35-47](), [49-104](), [115-175](), `crates/pa-daemon/src/session_store/write.rs` [10-26](), [28-50](), [53-96](), [99-145](), `crates/pa-daemon/src/session_store/view.rs` [105-145](), `crates/pa-daemon/src/session_store.rs` [126-197](), `crates/pa-daemon/src/session_store/info.rs` [11-36](), [82-101](), [144-162](), `crates/pa-daemon/src/session_store/info_sidecar.rs` [1-10](), [19-49](), [51-94]()

---

## Session Replacement and Navigation

### Replacement lifecycle

The supplied excerpts expose the supervisor’s saved-session binding and rebind seam, but not the complete session-replacement implementation. The binding table associates selectors with active session IDs and session-file paths. When a binding is superseded, `record_session_binding` publishes a `session_binding` event to clients subscribed to the previous active ID. [crates/pa-daemon/src/supervisor/sessions.rs:30-58]()

`binding_target` resolves a stale selector only when the binding has a durable session ID and file, the registry finds a resident for that file, the resident’s root session ID matches the binding, the command channel is connected, and the session is ready. These checks prevent rebinding a stale selector to a different session that happens to reuse the same file path, or to a resident still completing replacement replay. [crates/pa-daemon/src/supervisor/sessions.rs:97-126]()

`rebind_connection` retargets the connection to the current resident while preserving its attached state. If the client was attached, the supervisor publishes a `session_binding` event containing the previous and current active IDs and the resident’s session ID and file. [crates/pa-daemon/src/supervisor/sessions.rs:60-95]()

Sources: `crates/pa-daemon/src/supervisor/sessions.rs` [30-58](), [60-95](), [97-126]()

---

## Tree Navigation and Branch Management

### Tree navigation APIs

The TUI opens `/tree` by issuing `DaemonCommand::GetSessionTree` for the current active session. If the response has no `flatNodes`, it reports an empty session; otherwise it constructs a `TreeSelector` and applies any requested initial selection. [crates/pa-tui/src/session_ui/sessions_fork.rs:14-53]()

When the user selects a navigation target, the TUI sends `DaemonCommand::NavigateTree` with the selected entry ID and optional branch-summary settings. If summarization is aborted, the selector is reopened with the target still selected; if navigation is cancelled, the UI reports cancellation. On success, the transcript is rebuilt, and returned `editorText` is restored only when the editor is empty. [crates/pa-tui/src/session_ui/sessions_fork.rs:96-115](), [crates/pa-tui/src/session_ui/sessions_fork.rs:120-168]()

A selection of the current leaf is treated as a no-op. The store’s branch walk provides the active path, while the full daemon-side `GetSessionTree` and `NavigateTree` implementations are in `session_tree.rs`, which is listed in the supplied file cluster but not shown in full here. [crates/pa-tui/src/session_ui/sessions_fork.rs:96-115](), [crates/pa-daemon/src/session_store/view.rs:105-114]()

### Forking and branch navigation

The TUI’s fork selector requests `DaemonCommand::GetUserMessagesForForking`; the supplied excerpt establishes this request surface but does not include the complete fork execution path. [crates/pa-tui/src/session_ui/sessions_fork.rs:170-177]()

The persisted tree structure uses each entry’s optional `parent_id`; navigation through the active branch follows those parent links from the active leaf. [crates/pa-daemon/src/session_store.rs:91-104](), [crates/pa-daemon/src/session_store/view.rs:105-145]()

Sources: `crates/pa-tui/src/session_ui/sessions_fork.rs` [14-53](), [96-168](), [170-177](), `crates/pa-daemon/src/session_store.rs` [91-104](), `crates/pa-daemon/src/session_store/view.rs` [105-145]()

---

## Manager Repair, Discovery, Git Context, and Workspace Snapshots

The supplied excerpts do not show the implementations for manager repair, session discovery beyond the listed-session scan surfaces, git-context capture, or workspace snapshots. The store facade exposes `list_sessions`, `read_session_info`, and `find_most_recent_session_for_cwd` as session-listing and lookup APIs. [crates/pa-daemon/src/session_store.rs:66-89]()

`SessionInfo` includes the session’s cwd and parent-session path, while the session header is read from the file’s first line. The excerpts do not establish how git state or workspace snapshots are recorded or restored. [crates/pa-daemon/src/session_store/info.rs:11-36](), [crates/pa-daemon/src/session_store/read.rs:96-113]()

Sources: `crates/pa-daemon/src/session_store.rs` [66-89](), `crates/pa-daemon/src/session_store/info.rs` [11-36](), `crates/pa-daemon/src/session_store/read.rs` [96-113]()

---

## Natural Language Space to Code Entity Mappings

**Diagram: Session persistence from a user-facing session to JSONL store entities**

```mermaid
graph TD
    UserSession["User session and conversation"] --> SessionFile["SessionFile"]
    SessionFile --> SessionEntry["SessionEntry"]
    SessionEntry --> ParentId["parent_id and id"]
    SessionFile --> SessionHeader["SessionHeader"]
    SessionHeader --> SessionFileName["session_file_name"]
    SessionFileName --> JSONLPath["sessions/<uuid>.jsonl"]
    SessionFile --> AppendEntry["append_entry"]
    AppendEntry --> PersistEntry["persist_entry"]
    PersistEntry --> JSONLPath
```

Sources: `crates/pa-daemon/src/session_store.rs` [1-5](), [86-104](), `crates/pa-daemon/src/session_store/read.rs` [16-19](), `crates/pa-daemon/src/session_store/write.rs` [53-67](), [156-158]()

**Diagram: User tree selection mapped to TUI commands and store branch traversal**

```mermaid
graph TD
    UserTreeSelection["User selects a point in /tree"] --> OpenTreeSelector["SessionUi::open_tree_selector"]
    OpenTreeSelector --> GetSessionTree["DaemonCommand::GetSessionTree"]
    UserNavigation["User chooses a target entry"] --> NavigateTree["SessionUi::navigate_tree"]
    NavigateTree --> NavigateTreeCommand["DaemonCommand::NavigateTree"]
    NavigateTreeCommand --> SessionTree["session_tree.rs"]
    SessionTree --> ActiveBranch["SessionFile::branch"]
    ActiveBranch --> BranchWalk["walk_back and branch_parent"]
    BranchWalk --> EntryParentId["SessionEntry.parent_id"]
```

Sources: `crates/pa-tui/src/session_ui/sessions_fork.rs` [14-53](), [96-168](), `crates/pa-daemon/src/session_store/view.rs` [105-145](), `crates/pa-daemon/src/session_store.rs` [91-104]()

---

## Tree Branching and Navigation Architecture

**Diagram: Navigation request and active-branch view**

```mermaid
graph TD
    SessionUi["SessionUi"] --> GetSessionTree["GetSessionTree"]
    GetSessionTree --> TreeSelector["TreeSelector"]
    TreeSelector --> NavigateTree["NavigateTree"]
    NavigateTree --> SessionTree["session_tree.rs"]
    SessionTree --> SessionFileBranch["SessionFile::branch"]
    SessionFileBranch --> BranchLeaf["branch_leaf"]
    BranchLeaf --> WalkBack["walk_back"]
    WalkBack --> ParentLink["SessionEntry.parent_id"]
    NavigateTree --> RebuildTranscript["SessionUi::rebuild_transcript"]
```

Sources: `crates/pa-tui/src/session_ui/sessions_fork.rs` [14-53](), [96-168](), `crates/pa-daemon/src/session_store/view.rs` [105-145](), `crates/pa-daemon/src/session_store.rs` [91-104]()

---

# Page: Rosters, Usage, and Scheduled Jobs

# Rosters, Usage, and Scheduled Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/costs.md](.changes/costs.md)
- [crates/pa-cli/tests/agents_view_flash_e2e.rs](crates/pa-cli/tests/agents_view_flash_e2e.rs)
- [crates/pa-cli/tests/dock_scope_exit_focus_e2e.rs](crates/pa-cli/tests/dock_scope_exit_focus_e2e.rs)
- [crates/pa-cli/tests/subagent_panel_nav_e2e.rs](crates/pa-cli/tests/subagent_panel_nav_e2e.rs)
- [crates/pa-core/src/auth/storage.rs](crates/pa-core/src/auth/storage.rs)
- [crates/pa-core/src/cron/scheduler.rs](crates/pa-core/src/cron/scheduler.rs)
- [crates/pa-core/src/cron/store/heartbeat.rs](crates/pa-core/src/cron/store/heartbeat.rs)
- [crates/pa-core/src/cron/store/jobs.rs](crates/pa-core/src/cron/store/jobs.rs)
- [crates/pa-core/src/cron/store/rlm_heartbeat.rs](crates/pa-core/src/cron/store/rlm_heartbeat.rs)
- [crates/pa-core/src/cron/store/session_artifacts.rs](crates/pa-core/src/cron/store/session_artifacts.rs)
- [crates/pa-core/src/cron/store/state.rs](crates/pa-core/src/cron/store/state.rs)
- [crates/pa-core/src/mcp/connection_store.rs](crates/pa-core/src/mcp/connection_store.rs)
- [crates/pa-core/src/platform/fs.rs](crates/pa-core/src/platform/fs.rs)
- [crates/pa-core/src/settings/storage.rs](crates/pa-core/src/settings/storage.rs)
- [crates/pa-core/src/update/download.rs](crates/pa-core/src/update/download.rs)
- [crates/pa-daemon/src/agent_roster.rs](crates/pa-daemon/src/agent_roster.rs)
- [crates/pa-daemon/src/context_tree_cache.rs](crates/pa-daemon/src/context_tree_cache.rs)
- [crates/pa-daemon/src/context_tree_children.rs](crates/pa-daemon/src/context_tree_children.rs)
- [crates/pa-daemon/src/roster_activity.rs](crates/pa-daemon/src/roster_activity.rs)
- [crates/pa-daemon/src/saved_session_commands.rs](crates/pa-daemon/src/saved_session_commands.rs)
- [crates/pa-daemon/src/scheduled_jobs/arms.rs](crates/pa-daemon/src/scheduled_jobs/arms.rs)
- [crates/pa-daemon/src/session_usage.rs](crates/pa-daemon/src/session_usage.rs)
- [crates/pa-daemon/src/state_getters.rs](crates/pa-daemon/src/state_getters.rs)
- [crates/pa-daemon/src/state_getters/state_getters_tests.rs](crates/pa-daemon/src/state_getters/state_getters_tests.rs)
- [crates/pa-daemon/src/state_getters/usage.rs](crates/pa-daemon/src/state_getters/usage.rs)
- [crates/pa-daemon/src/supervisor_roster/delta_push.rs](crates/pa-daemon/src/supervisor_roster/delta_push.rs)
- [crates/pa-daemon/src/supervisor_roster/passivation.rs](crates/pa-daemon/src/supervisor_roster/passivation.rs)
- [crates/pa-daemon/src/types.rs](crates/pa-daemon/src/types.rs)
- [crates/pa-daemon/src/worker/tests/summary_tests.rs](crates/pa-daemon/src/worker/tests/summary_tests.rs)

</details>



This page covers supervisor and worker roster data, read-only worker state getters, session usage and cost accounting, and the scheduled-job and heartbeat store. The roster and usage paths are described from their implementation details; the scheduled-job files are identified as part of the subsystem, but their detailed behavior is not specified in the provided code excerpts.

Sources: `crates/pa-daemon/src/agent_roster.rs:1-157()`, `crates/pa-daemon/src/state_getters.rs:1-157()`, `crates/pa-daemon/src/session_usage.rs:1-198()`, `crates/pa-core/src/cron/store/jobs.rs:1-1()`, `crates/pa-core/src/cron/store/heartbeat.rs:1-1()`

---

## 1. Agent and Supervisor Rosters: Delta Push and Passivation

The supervisor’s `AgentRoster` stores entries keyed by roster agent ID and maintains indexes by active session ID and canonical session-file path. It also tracks deleted-descendant usage and per-worker delta watermarks. The shared classification logic is in `pa_types::daemon::agent_roster`.[crates/pa-daemon/src/agent_roster.rs:1-20]()

### `AgentRoster` and delta sequencing

`AgentRoster` keeps a single `DeltaWatermark` per worker ID, containing the worker process `instance` and the newest applied sequence for that generation. This bounds the sequencing state to the current worker generation rather than accumulating retired-generation slots.[crates/pa-daemon/src/agent_roster.rs:21-58]()

`accept_delta_sequence` applies a nonzero sequence only when it is newer than the slot watermark and the slot names the same worker instance. A sequence of zero is treated as unsequenced: it can apply only when there is no conflicting generation in the slot. A generation mismatch or a sequence at or below the watermark is rejected.[crates/pa-daemon/src/agent_roster.rs:73-111]()

`accept_roster_pull` gates authoritative pulls, such as registration, adoption, create, or refresh. An unstamped pull is accepted. A stamped pull is rejected if its generation is stale or its counter is below the applied watermark; equal counters are accepted. The caller is expected to run the gate, summary write, and watermark update together under one roster-lock critical section.[crates/pa-daemon/src/agent_roster.rs:113-152]()

`note_worker_generation` records the current process generation so that delayed frames from a predecessor can be rejected after replacement.[crates/pa-daemon/src/agent_roster.rs:154-157]()

### Worker delta push and supervisor roster update

A worker’s `worker_roster_delta` carries a summary, removed entries, a sequence, and an optional worker instance ID. The supervisor authenticates the worker token before applying the delta; the test fixture demonstrates that the registered resident worker descriptor carries the token used for this authentication.[crates/pa-daemon/src/supervisor_roster/delta_push.rs:6-54]()

The stale-sequence test exercises the ordering race between a pushed delta and an authoritative roster pull: a delayed older snapshot must not overwrite a newer one. It also shows a stamped-zero pull initializing a fresh worker’s slot.[crates/pa-daemon/src/supervisor_roster/delta_push.rs:87-185]()

Worker summaries provide roster-facing activity and lifecycle information. Tests verify that a busy session is reported as working, that running subagents can keep an otherwise idle parent classified as working, and that the parent’s own-work flag remains distinct from subagent activity.[crates/pa-daemon/src/worker/tests/summary_tests.rs:73-156]()

### Passivation

The passivation implementation is in `crates/pa-daemon/src/supervisor_roster/passivation.rs`. Its detailed behavior is not present in the supplied excerpts, so this page does not infer which fields it preserves or clears.[crates/pa-daemon/src/supervisor_roster/passivation.rs:1-160]()

### Diagram: worker delta to supervisor roster

```mermaid
flowchart LR
    Worker["Worker worker_roster_delta"] --> Handler["Supervisor handle_worker_roster_delta"]
    Handler --> Gate["AgentRoster accept_delta_sequence"]
    Gate -->|"accepted"| Write["AgentRoster summary write"]
    Write --> Push["Supervisor roster_update push"]
    Push --> Subscribers["Roster subscribers"]
    Gate -->|"stale or wrong generation"| Drop["Do not overwrite roster"]
```

Sources: `crates/pa-daemon/src/agent_roster.rs:73-111()`, `crates/pa-daemon/src/supervisor_roster/delta_push.rs:87-185()`

---

## 2. State Getters for Roster, Session, and Usage

Worker state getters answer daemon `get_*` commands using data from the worker’s persisted session store, engine seams, and model registry.[crates/pa-daemon/src/state_getters.rs:1-11]()

### `handle_get_connection_state`

`handle_get_connection_state` first requires the session to be created. It builds connection-state inputs, computes the state, serializes it, and adds a `heartbeat` field with a null value before returning the successful response.[crates/pa-daemon/src/state_getters.rs:13-26]() Tests verify that the response includes the expected connection fields and that an uncreated session returns an initialization refusal.[crates/pa-daemon/src/state_getters/state_getters_tests.rs:64-120]()

### `handle_get_rlm_children`

`handle_get_rlm_children` captures the session’s `last_event_sequence` before walking the engine’s RLM child snapshots. If the current session itself has an RLM child ID, the handler overlays that value as each child’s `parentId`. The response returns both `children` and the captured `eventSequence`, providing a freshness marker for the roster snapshot.[crates/pa-daemon/src/state_getters.rs:28-55]() Tests confirm that repeated reads retain the same sequence until an event changes it.[crates/pa-daemon/src/state_getters/state_getters_tests.rs:123-145]()

### `handle_get_context_tree`

`handle_get_context_tree` builds a root node from the current in-memory session store. It computes context usage, branch usage totals, and optional per-model own-usage data; retrieves model metadata; and asks the engine for live RLM child snapshots.[crates/pa-daemon/src/state_getters.rs:57-113]()

Child bodies are served through `context_tree.serve_children`, using the session ID and current snapshots. The handler then calls `poke_context_tree_refresh` to arm a background refresh. The implementation comments describe the intended split: cached disk-walk data is returned without blocking the request, while live child identity and status are overlaid from current snapshots.[crates/pa-daemon/src/state_getters.rs:113-157]()

### Diagram: state getter data flow

```mermaid
flowchart TD
    Request["Daemon get_context_tree request"] --> Handler["Worker handle_get_context_tree"]
    Handler --> Store["Session store and branch_bridged"]
    Store --> Usage["compute_own_and_total_usage"]
    Handler --> Engine["Engine rlm_child_snapshots"]
    Engine --> Cache["context_tree serve_children"]
    Handler --> Refresh["poke_context_tree_refresh"]
    Usage --> Response["Context tree response"]
    Cache --> Response
```

Sources: `crates/pa-daemon/src/state_getters.rs:57-157()`, `crates/pa-daemon/src/state_getters/usage.rs:99-137()`

---

## 3. Session Usage and Cost Sidecars

`session_usage` defines the session-level token and cost summary types. `SessionUsageSummary` exposes `input_tokens`, `output_tokens`, and `cost`; its input total folds cache reads and writes into input tokens. `ModelUsageSummary` retains per-model input, output, cache-read, cache-write, and cost values.[crates/pa-daemon/src/session_usage.rs:15-43]()

`session_usage_summary_from` returns no summary when the usage has no billable tokens or cost. Otherwise it computes the folded input-token count and returns the output-token and provider-billed cost totals.[crates/pa-daemon/src/session_usage.rs:45-60]()

### Usage fold and attribution

The state-getter usage implementation folds assistant usage blocks into a total. `compute_own_and_total_usage` adds usage from assistant messages and from `compaction` or `branch_summary` entries on the persisted branch. It then subtracts child usage attributions whose `targetId` belongs to an assistant message on that branch. The result separates `own` usage from `total` usage, which retains attributed child spend.[crates/pa-daemon/src/state_getters/usage.rs:99-137]()

Attribution rows are deduplicated by entry ID; rows without an ID do not provide a deduplication key. Subtraction clamps token counts and costs at zero.[crates/pa-daemon/src/state_getters/usage.rs:60-97]()

The per-model breakdown is optional: `compute_own_usage_by_model` can return `None` when usage rows cannot be resolved or reconciled into complete model buckets.[crates/pa-daemon/src/state_getters/usage.rs:139-157]()

### Sidecar representation and durability

The usage module defines a persisted representation for usage blocks. Its comments specify that token counts remain integer values while cost floats are stored as `to_bits()` integers, avoiding floating-point drift when a persisted fold is resumed from JSON.[crates/pa-daemon/src/session_usage.rs:180-198]() The sidecar’s read/write and whole-file scan implementation is not included in the supplied excerpt, so its precise update and recovery flow is not detailed here.

For append-only row writes, `pa_core::platform::fs::sync_file` syncs an existing file, while `fsync` uses plain `fsync(2)` on Unix and `sync_data` on non-Unix platforms.[crates/pa-core/src/platform/fs.rs:1-14]()[crates/pa-core/src/platform/fs.rs:36-54]()

### Diagram: usage totals and child attribution

```mermaid
flowchart TD
    Branch["Persisted branch entries"] --> Assistant["Assistant message usage"]
    Branch --> Summaries["compaction and branch_summary usage"]
    Assistant --> Total["total usage fold"]
    Summaries --> Total
    Attributions["child_usage_attributed rows"] --> Own["Subtract matching child usage"]
    Total --> Own
    Total --> Tree["totalUsage"]
    Own --> TreeOwn["ownUsage"]
```

Sources: `crates/pa-daemon/src/state_getters/usage.rs:99-137()`, `crates/pa-daemon/src/session_usage.rs:15-60()`

---

## 4. Cron Store, Heartbeats, and Scheduled Job Catalog

The supplied file list identifies the cron store modules for jobs, state, session artifacts, RLM heartbeats, and heartbeat handling, as well as the core scheduler and daemon scheduled-job command arms.[crates/pa-core/src/cron/store/jobs.rs:1-1]()[crates/pa-core/src/cron/store/state.rs:1-1]()[crates/pa-core/src/cron/store/session_artifacts.rs:1-1]()[crates/pa-core/src/cron/store/rlm_heartbeat.rs:1-1]()[crates/pa-core/src/cron/store/heartbeat.rs:1-1]()[crates/pa-core/src/cron/scheduler.rs:1-1]()[crates/pa-daemon/src/scheduled_jobs/arms.rs:1-1]()

The available excerpts do not show the job schema, scheduler behavior, heartbeat state transitions, or catalog refresh implementation. Those details cannot be specified reliably from the provided source material. One visible integration point is that saved-session deletion removes the corresponding session-artifact directory after the session file is removed; the helper derives the artifact path through `scheduled_jobs::session_artifact_dir`.[crates/pa-daemon/src/saved_session_commands.rs:104-151]()

### Diagram: scheduling code areas

```mermaid
flowchart LR
    Arms["pa-daemon scheduled_jobs arms"] --> Store["pa-core cron store"]
    Store --> Jobs["store jobs"]
    Store --> State["store state"]
    Store --> Artifacts["store session_artifacts"]
    Store --> Heartbeat["store heartbeat"]
    Store --> RlmHeartbeat["store rlm_heartbeat"]
    Scheduler["pa-core cron scheduler"] --> Store
```

Sources: `crates/pa-daemon/src/scheduled_jobs/arms.rs:1-1()`, `crates/pa-core/src/cron/store/jobs.rs:1-1()`, `crates/pa-core/src/cron/store/state.rs:1-1()`, `crates/pa-core/src/cron/store/session_artifacts.rs:1-1()`, `crates/pa-core/src/cron/store/heartbeat.rs:1-1()`, `crates/pa-core/src/cron/store/rlm_heartbeat.rs:1-1()`, `crates/pa-core/src/cron/scheduler.rs:1-1()`

---

## 5. Subsystem Reference

| Subsystem | Key code | Responsibility |
|---|---|---|
| Agent roster | `crates/pa-daemon/src/agent_roster.rs` | Supervisor-owned roster entries, indexes, and delta/pull sequence gates.[crates/pa-daemon/src/agent_roster.rs:1-20]() |
| Worker state getters | `crates/pa-daemon/src/state_getters.rs` | Read-only connection-state, RLM-child, and context-tree responses.[crates/pa-daemon/src/state_getters.rs:13-157]() |
| Usage math | `crates/pa-daemon/src/state_getters/usage.rs` | Empty usage shape, add/subtract folds, child attribution, and per-model usage.[crates/pa-daemon/src/state_getters/usage.rs:15-157]() |
| Usage summaries | `crates/pa-daemon/src/session_usage.rs` | Session and per-model usage summary types and persisted usage representation.[crates/pa-daemon/src/session_usage.rs:15-43]()[crates/pa-daemon/src/session_usage.rs:180-198]() |
| Scheduled jobs | `crates/pa-daemon/src/scheduled_jobs/arms.rs`; `crates/pa-core/src/cron/` | Scheduled-job command arms, cron store modules, and scheduler; detailed behavior is not shown in the supplied excerpts.[crates/pa-daemon/src/scheduled_jobs/arms.rs:1-1]()[crates/pa-core/src/cron/scheduler.rs:1-1]() |

Sources: `crates/pa-daemon/src/agent_roster.rs:1-20()`, `crates/pa-daemon/src/state_getters.rs:13-157()`, `crates/pa-daemon/src/state_getters/usage.rs:15-157()`, `crates/pa-daemon/src/session_usage.rs:15-43()`, `crates/pa-daemon/src/scheduled_jobs/arms.rs:1-1()`, `crates/pa-core/src/cron/scheduler.rs:1-1()`

---

# Page: Skills, Tools, and MCP

# Skills, Tools, and MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-agent/Cargo.toml](crates/pa-agent/Cargo.toml)
- [crates/pa-agent/README.md](crates/pa-agent/README.md)
- [crates/pa-agent/src/lib.rs](crates/pa-agent/src/lib.rs)
- [crates/pa-core/README.md](crates/pa-core/README.md)
- [crates/pa-core/src/mcp/catalog_plugin_views.rs](crates/pa-core/src/mcp/catalog_plugin_views.rs)
- [crates/pa-core/src/mcp/catalog_schema.rs](crates/pa-core/src/mcp/catalog_schema.rs)
- [crates/pa-core/src/mcp/login.rs](crates/pa-core/src/mcp/login.rs)
- [crates/pa-core/src/mcp/manager_catalog.rs](crates/pa-core/src/mcp/manager_catalog.rs)
- [crates/pa-core/src/mcp/manager_catalog/tests.rs](crates/pa-core/src/mcp/manager_catalog/tests.rs)
- [crates/pa-core/src/mcp/mod.rs](crates/pa-core/src/mcp/mod.rs)
- [crates/pa-core/src/mcp/oauth.rs](crates/pa-core/src/mcp/oauth.rs)
- [crates/pa-core/src/mcp/oauth_callback.rs](crates/pa-core/src/mcp/oauth_callback.rs)
- [crates/pa-core/src/mcp/oauth_discovery.rs](crates/pa-core/src/mcp/oauth_discovery.rs)
- [crates/pa-core/src/tools/golden_replay.rs](crates/pa-core/src/tools/golden_replay.rs)
- [crates/pa-core/src/tools/mod.rs](crates/pa-core/src/tools/mod.rs)
- [crates/pa-daemon/src/mcp_connections.rs](crates/pa-daemon/src/mcp_connections.rs)
- [crates/pa-daemon/src/mcp_login.rs](crates/pa-daemon/src/mcp_login.rs)
- [crates/pa-daemon/tests/mcp_catalog_e2e.rs](crates/pa-daemon/tests/mcp_catalog_e2e.rs)

</details>



## Purpose and scope

This page outlines Prime Agent’s extensibility surface: reusable skills, model-facing built-in tools, and connections to MCP servers. These parts meet at the session engine and Python kernel, while host-side MCP code handles configuration, authentication, and requests from the kernel. This is a parent page; implementation details are covered in the child pages. [crates/pa-core/README.md:5-18]()

Sources: `crates/pa-core/README.md`

---

## Overview of extensibility

Skills package reusable workflows and runtime resources. Built-in tools provide core model-facing capabilities, including `python_repl`; the tools subsystem also includes the IPython implementation, tool definitions, and a golden replay test harness. The session engine loads skills and assembles prompts, while the kernel provides the Python-side runtime. [crates/pa-core/README.md:18-28]()[crates/pa-core/src/tools/mod.rs:1-9]()

MCP adds external services to this runtime. The protocol client runs in Python; the Rust host provides integration configuration, authentication gating, catalog and connection surfaces, and `mcp.*` host-request handlers. The host does not spawn MCP servers. [crates/pa-core/README.md:6-18]()[crates/pa-core/src/mcp/mod.rs:1-19]()

For details, see [Built-in Tools](#7.1), [Skills Library](#7.2), and [MCP Integration](#7.3).

Sources: `crates/pa-core/README.md`, `crates/pa-core/src/tools/mod.rs`, `crates/pa-core/src/mcp/mod.rs`

---

## Natural-language requests and code entities: skills and tools

This map connects common user intents to identifiable runtime entities. The skills and machine-library references reflect the session engine’s documented resource loading and resolution responsibilities; consult the child pages for the specific skill implementations. [crates/pa-core/README.md:18-28]()

**Diagram 7.1: From user intent to runtime entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Use a reusable skill"]
        N2["Run Python code"]
        N3["Run a shell command"]
    end
    subgraph "Code Entity Space"
        C1["skills/ resources"]
        C2["python_repl"]
        C3["prime-agent-runtime Python runtime"]
        C4["bash execution"]
        C5["crates/pa-core/src/tools/ipython"]
    end
    N1 --> C1
    N2 --> C2
    N2 --> C3
    N2 --> C5
    N3 --> C4
    N3 --> C3
```

Sources: `crates/pa-core/README.md`, `crates/pa-core/src/tools/mod.rs`

---

## Built-in Tools

The model-facing tool surface includes `python_repl`, backed by the IPython kernel integration. The tools module also defines tool schemas and includes a golden replay harness that compares Rust tool output against a recorded corpus. Bash and edit tooling are part of the broader extensibility surface; their implementation details belong on the child page. [crates/pa-core/README.md:18-28]()[crates/pa-core/src/tools/mod.rs:1-9]()[crates/pa-core/src/tools/golden_replay.rs:1-19]()

For details, see [Built-in Tools](#7.1).

Sources: `crates/pa-core/README.md`, `crates/pa-core/src/tools/mod.rs`, `crates/pa-core/src/tools/golden_replay.rs`

---

## Skills Library

The session engine loads skills and resolves session resources across configured packages, settings, automatic discovery, and bundled skills. This page treats the skills library as the reusable workflow layer; the child page covers `SKILL.md` discovery, built-in skill packages, and the runtime machine library. [crates/pa-core/README.md:18-28]()

For details, see [Skills Library](#7.2).

Sources: `crates/pa-core/README.md`

---

## MCP Integration

The MCP host subsystem exposes server configuration and catalog surfaces, including the built-in catalog and user-declared `mcpServers` configuration. Built-in catalog entries include Linear and Notion; user-defined servers can use HTTP or stdio configurations. [crates/pa-core/src/mcp/mod.rs:46-60]()[crates/pa-core/src/mcp/mod.rs:74-167]()

For OAuth-enabled integrations, the host can run login and persist credentials under an `mcp:<server>` provider key. The Python-side protocol client reaches host handlers such as `mcp.config`, `mcp.refresh`, and optional `mcp.begin_login`; OAuth discovery and login are implemented in the host-side MCP modules. [crates/pa-core/README.md:6-18]()[crates/pa-core/src/mcp/login.rs:16-43]()

For details, see [MCP Integration](#7.3).

Sources: `crates/pa-core/src/mcp/mod.rs`, `crates/pa-core/src/mcp/login.rs`, `crates/pa-core/README.md`

---

## Natural-language requests and MCP code entities

This map links an intent to the catalog, configuration, and host-login entities that implement the MCP integration surface. The MCP protocol itself runs kernel-side rather than being spawned by the Rust host. [crates/pa-core/src/mcp/mod.rs:1-19]()[crates/pa-core/src/mcp/mod.rs:46-60]()[crates/pa-core/src/mcp/mod.rs:74-167]()

**Diagram 7.2: From external-service intent to MCP entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Connect to a built-in MCP service"]
        N2["Configure a user MCP server"]
        N3["Log in to an OAuth MCP service"]
        N4["Call an MCP tool from the runtime"]
    end
    subgraph "Code Entity Space"
        C1["BUILTIN_MCP_CATALOG"]
        C2["get_catalog_entry"]
        C3["McpServerConfig::Http"]
        C4["McpServerConfig::Stdio"]
        C5["McpManager::login_context"]
        C6["McpLoginContext::run"]
        C7["mcp.begin_login"]
        C8["kernel-side Python MCP client"]
    end
    N1 --> C1
    N1 --> C2
    N2 --> C3
    N2 --> C4
    N3 --> C5
    N3 --> C6
    N3 --> C7
    N4 --> C8
```

Sources: `crates/pa-core/src/mcp/mod.rs`, `crates/pa-core/src/mcp/login.rs`, `crates/pa-core/README.md`

---

## How the extensibility surfaces fit together

The session engine loads skills and supplies built-in tools to the runtime. For MCP, the kernel-side client uses host requests, while the host-side manager and authentication flow provide configuration and credentials. This separation lets skills and tools form the agent’s local capability layer while MCP connects that runtime to external services. [crates/pa-core/README.md:6-28]()[crates/pa-core/src/mcp/mod.rs:1-19]()

**Diagram 7.3: Runtime and host responsibilities**

```mermaid
graph TD
    U["User request"]
    S["Session engine"]
    SK["Skills and resolved resources"]
    T["python_repl and built-in tools"]
    K["Python kernel"]
    P["Python-side MCP protocol client"]
    H["mcp.* host-request handlers"]
    M["MCP host integration and configuration"]
    A["AuthStorage and OAuth login"]
    E["External MCP server"]

    U --> S
    S --> SK
    S --> T
    T --> K
    K --> P
    P --> H
    H --> M
    M --> A
    P --> E
```

Sources: `crates/pa-core/README.md`, `crates/pa-core/src/mcp/mod.rs`

---

## Child pages

| Section | Page | Scope |
|---|---|---|
| 7.1 | [Built-in Tools](#7.1) | IPython, bash, edit tooling, golden replay, tool definitions, and export. |
| 7.2 | [Skills Library](#7.2) | `skills/`, `SKILL.md`, discovery, built-in skills, and the runtime machine library. |
| 7.3 | [MCP Integration](#7.3) | MCP manager and catalog, plugin views, connection store, OAuth, Python client, and ACP admission. |

Sources: `crates/pa-core/README.md`, `crates/pa-core/src/tools/mod.rs`, `crates/pa-core/src/mcp/mod.rs`

---

# Page: Built-in Tools

# Built-in Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/fix-ipython-render-test-args.md](.changes/fix-ipython-render-test-args.md)
- [.changes/incremental-utf8-pipe-decode.md](.changes/incremental-utf8-pipe-decode.md)
- [crates/pa-agent/Cargo.toml](crates/pa-agent/Cargo.toml)
- [crates/pa-agent/README.md](crates/pa-agent/README.md)
- [crates/pa-agent/src/lib.rs](crates/pa-agent/src/lib.rs)
- [crates/pa-core/src/autonomous/gates.rs](crates/pa-core/src/autonomous/gates.rs)
- [crates/pa-core/src/tools/golden_replay.rs](crates/pa-core/src/tools/golden_replay.rs)
- [crates/pa-core/src/tools/mod.rs](crates/pa-core/src/tools/mod.rs)
- [crates/pa-daemon/src/lib.rs](crates/pa-daemon/src/lib.rs)
- [crates/pa-daemon/src/streaming_utf8.rs](crates/pa-daemon/src/streaming_utf8.rs)
- [crates/pa-daemon/src/user_bash.rs](crates/pa-daemon/src/user_bash.rs)
- [crates/pa-daemon/src/worker/turn_stream_tests/interleave.rs](crates/pa-daemon/src/worker/turn_stream_tests/interleave.rs)
- [crates/pa-daemon/src/worker/turn_stream_tests/park.rs](crates/pa-daemon/src/worker/turn_stream_tests/park.rs)
- [crates/pa-tui/src/snapshot/tests.rs](crates/pa-tui/src/snapshot/tests.rs)
- [crates/pa-tui/src/tool_card/ipython.rs](crates/pa-tui/src/tool_card/ipython.rs)
- [crates/pa-tui/src/tool_card/ipython/tests.rs](crates/pa-tui/src/tool_card/ipython/tests.rs)
- [crates/pa-tui/src/tool_card/mod.rs](crates/pa-tui/src/tool_card/mod.rs)
- [crates/pa-tui/src/view/geometry.rs](crates/pa-tui/src/view/geometry.rs)
- [crates/pa-tui/src/view/rows.rs](crates/pa-tui/src/view/rows.rs)
- [crates/pa-tui/tests/touch_click_headless.rs](crates/pa-tui/tests/touch_click_headless.rs)

</details>



## Purpose and Scope

This page describes the built-in tool surfaces that can be substantiated from the available code: the model-facing Python tool’s result and rendering path, the daemon’s user-bash coordination, and the golden replay harness for Python tool output. The supplied excerpts do not include the Python tool implementation, tool registration/export code, or edit-tool implementation, so those details are not inferred here. [crates/pa-core/src/tools/golden_replay.rs:12-19](), [crates/pa-daemon/src/user_bash.rs:1-4](), [crates/pa-tui/src/tool_card/mod.rs:115-135]()

Sources: [crates/pa-core/src/tools/golden_replay.rs:12-19](), [crates/pa-daemon/src/user_bash.rs:1-4](), [crates/pa-tui/src/tool_card/mod.rs:115-135]()

## Tool Surface and System Boundaries

The TUI dispatches tool-call cards by name: names accepted by `pa_types::ai::is_python_tool_name` use the Python-specific renderer, `"bash"` uses the bash renderer, and all other names use the generic renderer. This establishes a rendering boundary, not the tool execution registry or model-facing export mechanism. [crates/pa-tui/src/tool_card/mod.rs:115-135]()

### Natural-Language Requests to Code Entities

The diagram maps user/model-facing concepts to the code entities shown in the supplied files. It distinguishes the Python tool’s card-rendering path from daemon user-bash activity; the excerpts do not show a common dispatcher connecting those paths. [crates/pa-tui/src/tool_card/mod.rs:115-135](), [crates/pa-daemon/src/user_bash.rs:128-162]()

**Diagram: Tool Names and Their Visible Code Paths**

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    Request["Model tool call"]
    ShellRequest["User bash request"]
  end

  subgraph "Code Entity Space"
    NameCheck["pa_types::ai::is_python_tool_name"]
    CardDispatch["render_tool_card"]
    PythonRenderer["ipython::render"]
    BashRenderer["bash::render"]
    GenericRenderer["generic::render"]
    UserBash["UserBash"]
    KernelActivity["Worker::handle_kernel_bash_activity"]
  end

  Request --> NameCheck
  NameCheck --> CardDispatch
  CardDispatch --> PythonRenderer
  CardDispatch --> BashRenderer
  CardDispatch --> GenericRenderer
  ShellRequest --> UserBash
  ShellRequest --> KernelActivity
```

Sources: [crates/pa-tui/src/tool_card/mod.rs:115-135](), [crates/pa-daemon/src/user_bash.rs:34-46](), [crates/pa-daemon/src/user_bash.rs:128-162]()

### From Python Execution Results to Transcript Cards

A `ToolCallCard` stores the tool name, arguments, execution-start state, optional partial or final result, and abort state. `render_tool_card` selects the Python renderer for recognized Python tool names; `ipython::render` reads the cell’s `code` argument and parses result details for display. [crates/pa-tui/src/tool_card/mod.rs:20-48](), [crates/pa-tui/src/tool_card/mod.rs:115-135](), [crates/pa-tui/src/tool_card/ipython.rs:102-107](), [crates/pa-tui/src/tool_card/ipython.rs:109-134]()

**Diagram: Python Tool Result to Rendered Card**

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    PythonCall["Python tool call"]
    CellResult["Execution result"]
  end

  subgraph "Code Entity Space"
    Card["ToolCallCard"]
    ResultView["ToolResultView"]
    Dispatch["render_tool_card"]
    NamePredicate["pa_types::ai::is_python_tool_name"]
    Render["ipython::render"]
    Layout["layout"]
    Output["render_output"]
  end

  PythonCall --> Card
  CellResult --> ResultView
  ResultView --> Card
  Card --> Dispatch
  Dispatch --> NamePredicate
  NamePredicate --> Render
  Render --> Layout
  Layout --> Output
```

Sources: [crates/pa-tui/src/tool_card/mod.rs:20-48](), [crates/pa-tui/src/tool_card/mod.rs:115-135](), [crates/pa-tui/src/tool_card/ipython.rs:102-107](), [crates/pa-tui/src/tool_card/ipython.rs:109-134](), [crates/pa-tui/src/tool_card/ipython.rs:170-205]()

Sources: [crates/pa-tui/src/tool_card/mod.rs:20-48](), [crates/pa-tui/src/tool_card/mod.rs:115-135](), [crates/pa-tui/src/tool_card/ipython.rs:102-107](), [crates/pa-tui/src/tool_card/ipython.rs:109-134](), [crates/pa-tui/src/tool_card/ipython.rs:170-205]()

## IPython Tool Card and Result Rendering

### Card State and Status

`ToolCallCard` represents a tool invocation independently of renderer caches. Its fields include `id`, `name`, JSON `args`, `started`, optional timestamps, an optional `ToolResultView`, a `result_partial` flag, and an `aborted` flag. `ToolResultView` carries content blocks, structured details, and an error flag. [crates/pa-tui/src/tool_card/mod.rs:20-48]()

The Python-specific `CardStatus::of` gives abort state precedence. For a settled result it also checks for a background-shell detail before deciding between done, error, and running. Otherwise it considers the structured status, result error flag, available result fields, and whether execution started or remains partial to classify the card as queued, running, done, error, or aborted. [crates/pa-tui/src/tool_card/ipython.rs:31-86]()

### Collapsed and Expanded Views

`ipython::render` invokes `layout`, which parses result details, retrieves the cell source from `args["code"]`, and writes the collapsed summary line. When the card’s detail is not expanded, it still renders sent-agent-message receipts according to the conversation-level detail. In expanded mode it renders code, receipts, output, and—when enabled—image rows. [crates/pa-tui/src/tool_card/ipython.rs:109-134](), [crates/pa-tui/src/tool_card/ipython.rs:159-205]()

The summary is designed as a fixed top line. Tests verify the overview form for successful and error cells, and that expanded output includes cell code and stdout or traceback. [crates/pa-tui/src/tool_card/ipython.rs:1-4](), [crates/pa-tui/src/tool_card/ipython/tests.rs:34-70](), [crates/pa-tui/src/tool_card/ipython/tests.rs:72-120]()

### Result Text and Images

`ToolResultView::text_output` joins text blocks after normalizing error details and removing carriage returns. If images are hidden, it appends a fallback representation for image blocks; the fallback uses the MIME type and does not decode the image payload. [crates/pa-tui/src/tool_card/mod.rs:50-83]()

Sources: [crates/pa-tui/src/tool_card/mod.rs:20-48](), [crates/pa-tui/src/tool_card/mod.rs:50-83](), [crates/pa-tui/src/tool_card/ipython.rs:31-86](), [crates/pa-tui/src/tool_card/ipython.rs:109-134](), [crates/pa-tui/src/tool_card/ipython.rs:159-205](), [crates/pa-tui/src/tool_card/ipython/tests.rs:34-120]()

## Bash Execution and User Bash Surface

The daemon’s `UserBash` type coordinates user-bash runs. Its state tracks whether the single-slot user-bash command is running, the number of awaited runs, weak references to per-invocation cancellation tokens, and a notification used to signal settlement. `claim` synchronously claims the slot and registers a token; `begin_awaited` registers an awaited run and returns an `AwaitedRun` guard. `is_running` includes either a claimed user-bash slot or any awaited run. [crates/pa-daemon/src/user_bash.rs:34-46](), [crates/pa-daemon/src/user_bash.rs:48-92]()

`abort` cancels each live invocation token. `abort_and_settle` calls `abort` and waits, with a bounded timeout, until no run is reported as active. The file documents a five-second close-settle timeout. [crates/pa-daemon/src/user_bash.rs:22-24](), [crates/pa-daemon/src/user_bash.rs:94-125]()

### Output Retention and Kernel Bash Activity

The user-bash implementation documents a 50 KiB streaming window, a larger in-memory streaming retention cap, a 2,000-line tail budget, and the `pa-bash` spill-file prefix. These constants describe output-retention policy; the supplied excerpt does not show the complete process-spawn and output-piping implementation. [crates/pa-daemon/src/user_bash.rs:25-32]()

Separately, `Worker::handle_kernel_bash_activity` handles `list_kernel_bash`, `tail_kernel_bash`, and `kill_kernel_bash`. It requires a created worker and an available agent engine, validates `activityId` for tail and kill, and accepts a tail line count from 1 through 200, defaulting to 50. The implementation’s comment specifies that these commands inspect the Python handle registry rather than a client-supplied PID. [crates/pa-daemon/src/user_bash.rs:128-162]()

**Diagram: User Bash Coordination and Kernel Activity Commands**

```mermaid
flowchart TD
  Request["Bash activity request"]
  UserSlot["UserBash"]
  Claim["UserBash::claim"]
  Awaited["UserBash::begin_awaited"]
  Token["CancellationToken"]
  Abort["UserBash::abort"]
  Settle["UserBash::abort_and_settle"]
  WorkerHandler["Worker::handle_kernel_bash_activity"]
  Actions["list_kernel_bash / tail_kernel_bash / kill_kernel_bash"]

  Request --> UserSlot
  UserSlot --> Claim
  UserSlot --> Awaited
  Claim --> Token
  Awaited --> Token
  Abort --> Token
  Settle --> Abort
  Request --> WorkerHandler
  WorkerHandler --> Actions
```

Sources: [crates/pa-daemon/src/user_bash.rs:34-46](), [crates/pa-daemon/src/user_bash.rs:48-125](), [crates/pa-daemon/src/user_bash.rs:128-162]()

Sources: [crates/pa-daemon/src/user_bash.rs:34-46](), [crates/pa-daemon/src/user_bash.rs:48-125](), [crates/pa-daemon/src/user_bash.rs:128-162]()

## Tool Definitions and Export

The supplied golden replay module imports `ToolDefinition`, and the TUI uses `pa_types::ai::is_python_tool_name` to identify Python tool names for rendering. The provided excerpts do not show the tool-definition schema, central registration, or model-facing export path, so this page does not specify their fields or claim how tools are exported. [crates/pa-core/src/tools/golden_replay.rs:12-18](), [crates/pa-tui/src/tool_card/mod.rs:129-135]()

Sources: [crates/pa-core/src/tools/golden_replay.rs:12-18](), [crates/pa-tui/src/tool_card/mod.rs:129-135]()

## Edit Tool

The supplied excerpts do not include the edit-tool implementation. They are therefore insufficient to document its arguments, file-mutation behavior, diff format, or registration and export path.

Sources: [crates/pa-core/src/tools/golden_replay.rs:12-19]()

## Golden Replay Harness

`golden_replay.rs` defines test-only differential replay for recorded TypeScript tool cases. Its module documentation identifies IPython result composition and exact tool schema as corpus coverage. `CORPUS_DIR` points to `tests/golden/corpus` under the crate manifest directory, and `corpus` loads a named JSON file from that directory. `assert_json_eq` compares JSON values and reports expected and actual values on mismatch. [crates/pa-core/src/tools/golden_replay.rs:1-29]()

The harness uses a `MockKernel` implementing `KernelExecutor` and a `MockProvisioner` implementing `IpythonKernelProvisioner`. The mock kernel selects scripted outcomes by call index and repeats the final outcome once the list is exhausted. The provisioner returns an executor backed by that mock and counts ensure/kill calls. A test UI implementation can select the busy-kernel kill choice. [crates/pa-core/src/tools/golden_replay.rs:33-43](), [crates/pa-core/src/tools/golden_replay.rs:48-119](), [crates/pa-core/src/tools/golden_replay.rs:121-138]()

`mock_execution` converts corpus JSON into `ExecuteResult` values, including status, stdout, stderr, result text, duration, background output, optional structured errors, and parsed sent-agent-message records. The visible test entry point `golden_ipython_group_matches_ts` loads the `ipython` corpus and iterates over its cases. [crates/pa-core/src/tools/golden_replay.rs:140-188](), [crates/pa-core/src/tools/golden_replay.rs:191-196]()

### Replay Data Flow

**Diagram: Golden Corpus to Mocked IPython Tool**

```mermaid
flowchart LR
  Corpus["tests/golden/corpus/ipython.json"]
  Load["corpus"]
  Convert["mock_execution"]
  MockKernel["MockKernel"]
  Executor["KernelExecutor"]
  Provisioner["MockProvisioner"]
  Tool["ipython"]
  Compare["assert_json_eq"]
  Test["golden_ipython_group_matches_ts"]

  Corpus --> Load
  Load --> Test
  Test --> Convert
  Convert --> MockKernel
  MockKernel --> Executor
  Provisioner --> Executor
  Executor --> Tool
  Tool --> Compare
```

Sources: [crates/pa-core/src/tools/golden_replay.rs:19-29](), [crates/pa-core/src/tools/golden_replay.rs:33-119](), [crates/pa-core/src/tools/golden_replay.rs:140-196]()

Sources: [crates/pa-core/src/tools/golden_replay.rs:19-29](), [crates/pa-core/src/tools/golden_replay.rs:33-119](), [crates/pa-core/src/tools/golden_replay.rs:140-196]()

## Key Code Entities

| Role | Code entity | What the supplied code shows |
|---|---|---|
| Tool-call state | `ToolCallCard` | Stores invocation identity, arguments, start/result state, and abort state. [crates/pa-tui/src/tool_card/mod.rs:20-40]() |
| Result view | `ToolResultView` | Holds content blocks, details, and error state; provides `text_output`. [crates/pa-tui/src/tool_card/mod.rs:42-71]() |
| Tool renderer dispatch | `render_tool_card` | Selects `ipython::render`, `bash::render`, or `generic::render`. [crates/pa-tui/src/tool_card/mod.rs:115-135]() |
| Python tool card renderer | `ipython::render`, `layout` | Produces the Python card’s summary and detail rows. [crates/pa-tui/src/tool_card/ipython.rs:109-205]() |
| User-bash coordinator | `UserBash` | Tracks slot and awaited runs, cancellation tokens, and settlement notification. [crates/pa-daemon/src/user_bash.rs:34-46]() |
| Kernel bash command handler | `Worker::handle_kernel_bash_activity` | Validates and routes list, tail, and kill activity requests. [crates/pa-daemon/src/user_bash.rs:128-162]() |
| Replay harness | `corpus`, `mock_execution`, `golden_ipython_group_matches_ts` | Loads corpus JSON, constructs mock outcomes, and iterates Python cases. [crates/pa-core/src/tools/golden_replay.rs:19-29](), [crates/pa-core/src/tools/golden_replay.rs:140-196]() |

Sources: [crates/pa-tui/src/tool_card/mod.rs:20-48](), [crates/pa-tui/src/tool_card/mod.rs:115-135](), [crates/pa-tui/src/tool_card/ipython.rs:109-205](), [crates/pa-daemon/src/user_bash.rs:34-46](), [crates/pa-daemon/src/user_bash.rs:128-162](), [crates/pa-core/src/tools/golden_replay.rs:19-29](), [crates/pa-core/src/tools/golden_replay.rs:140-196]()

---

# Page: Skills Library

# Skills Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/python-nodes.md](.changes/python-nodes.md)
- [crates/pa-core/src/packages/manager.rs](crates/pa-core/src/packages/manager.rs)
- [crates/pa-core/src/packages/resolve/auto.rs](crates/pa-core/src/packages/resolve/auto.rs)
- [crates/pa-core/src/packages/resolve/tests.rs](crates/pa-core/src/packages/resolve/tests.rs)
- [crates/pa-core/src/prompts/layers/core.md](crates/pa-core/src/prompts/layers/core.md)
- [crates/pa-core/src/session_engine/agent_messaging.rs](crates/pa-core/src/session_engine/agent_messaging.rs)
- [crates/pa-core/src/session_engine/agent_messaging/observe.rs](crates/pa-core/src/session_engine/agent_messaging/observe.rs)
- [crates/pa-core/src/session_engine/agent_messaging/tests.rs](crates/pa-core/src/session_engine/agent_messaging/tests.rs)
- [crates/pa-daemon/src/agent_messaging.rs](crates/pa-daemon/src/agent_messaging.rs)
- [crates/pa-daemon/src/agent_messaging/controller_tests.rs](crates/pa-daemon/src/agent_messaging/controller_tests.rs)
- [crates/pa-daemon/src/agent_messaging/message.rs](crates/pa-daemon/src/agent_messaging/message.rs)
- [crates/pa-daemon/src/agent_messaging/observe.rs](crates/pa-daemon/src/agent_messaging/observe.rs)
- [crates/pa-daemon/src/peer_client.rs](crates/pa-daemon/src/peer_client.rs)
- [crates/pa-daemon/src/rlm_child_usage.rs](crates/pa-daemon/src/rlm_child_usage.rs)
- [crates/pa-tui/src/factory_view.rs](crates/pa-tui/src/factory_view.rs)
- [crates/pa-tui/src/factory_view/diagram.rs](crates/pa-tui/src/factory_view/diagram.rs)
- [crates/pa-tui/src/factory_view/tests.rs](crates/pa-tui/src/factory_view/tests.rs)
- [prime-agent-runtime/src/rlm/__init__.py](prime-agent-runtime/src/rlm/__init__.py)
- [prime-agent-runtime/src/rlm/factory.py](prime-agent-runtime/src/rlm/factory.py)
- [prime-agent-runtime/src/rlm/harness.py](prime-agent-runtime/src/rlm/harness.py)
- [prime-agent-runtime/src/rlm/machines/pr-manager/MACHINE.md](prime-agent-runtime/src/rlm/machines/pr-manager/MACHINE.md)
- [prime-agent-runtime/test/test_factory.py](prime-agent-runtime/test/test_factory.py)
- [prime-agent-runtime/test/test_harness.py](prime-agent-runtime/test/test_harness.py)
- [prime-agent-runtime/test/test_subagent_registry.py](prime-agent-runtime/test/test_subagent_registry.py)
- [skills/agent-observe/SKILL.md](skills/agent-observe/SKILL.md)
- [skills/agent-observe/src/agent_observe/__init__.py](skills/agent-observe/src/agent_observe/__init__.py)

</details>



## Purpose and Scope

The Skills Library page covers the `skills/` collection, the `SKILL.md` package format and discovery behavior, built-in skills, and the machine library in `prime-agent-runtime`. The provided source excerpts document the Python runtime bridge, persistent harness state, factory-machine validation and execution model, and the agent-messaging observation path. They do not include the skill loader or the individual skill files needed to verify detailed `SKILL.md` parsing and discovery rules.

Sources: `crates/pa-core/src/prompts/layers/core.md:1-3()`, `prime-agent-runtime/src/rlm/__init__.py:144-169()`, `prime-agent-runtime/src/rlm/factory.py:1-39()`

---

## Skill Package Structure and Discovery

### `SKILL.md` File Format

The available excerpts do not define the `SKILL.md` frontmatter schema, parsing rules, or validation behavior. They do show that the core prompt describes Python-backed capabilities as programmatic tools available through the persistent `python_repl`, and identifies several callable interfaces, including `edit.run(...)` and `attach_image(...)`. These prompt-level references establish the agent-facing usage contract, not how skill files are parsed or loaded. [crates/pa-core/src/prompts/layers/core.md:1-3,7-25]()

The runtime package exposes a generic host bridge: `host_request(request_type, payload)` validates its arguments, calls `repl.host_request`, and parses the host reply, raising `RuntimeError` for error or unexpected replies. Python-side skill execution can therefore reach host functionality through a typed request interface, but the supplied excerpt does not show which `SKILL.md` entries use it. [prime-agent-runtime/src/rlm/__init__.py:144-169]()

Sources: `crates/pa-core/src/prompts/layers/core.md:1-3,7-25()`, `prime-agent-runtime/src/rlm/__init__.py:144-169()`

### Discovery and Precedence Rules

The supplied files do not include the skill-discovery implementation, so this page cannot verify directory precedence, recursive scanning, explicit skill paths, or whether standalone Markdown files are accepted. The prompt-layer source establishes the persistent REPL and named programmatic interfaces, but does not specify how skills are discovered or added to the prompt. [crates/pa-core/src/prompts/layers/core.md:1-3,7-25]()

Sources: `crates/pa-core/src/prompts/layers/core.md:1-3,7-25()`

---

## Built-In Skills

The core harness prompt names the user-facing interfaces `edit.run`, `attach_image`, `agent_message.send`, and `agent_observe.*`; it also documents `refine.run()` as a refinement trigger. The runtime package exports the `rlm.factory` namespace and factory operations. [crates/pa-core/src/prompts/layers/core.md:7-25,66-89](), [prime-agent-runtime/src/rlm/__init__.py:11-21]()

The requested built-in skill catalog is listed below. The excerpts provided here substantiate only the specific interfaces called out in the “Evidence in the supplied sources” column; they do not include the individual `SKILL.md` files or implementations needed to describe all listed skills’ behavior.

| Skill | Evidence in the supplied sources |
|---|---|
| `agent-message` | The prompt documents `agent_message.send(...)` for family communication. [crates/pa-core/src/prompts/layers/core.md:66-71]() |
| `agent-observe` | The prompt documents `agent_observe.list_agents`, `get_agent`, and `recent_messages`. [crates/pa-core/src/prompts/layers/core.md:66-71]() |
| `attach-image` | The prompt documents `attach_image(*paths)` and says it requires a vision-capable model. [crates/pa-core/src/prompts/layers/core.md:24-25]() |
| `compact` | The supplied excerpts do not show this skill’s definition or implementation. |
| `edit` | The prompt documents `edit.run(path, old_str, new_str)` as the file-editing interface. [crates/pa-core/src/prompts/layers/core.md:24]() |
| `factory` | The runtime exports factory functions; `factory.py` describes validation, compilation, and execution of factory specifications. [prime-agent-runtime/src/rlm/__init__.py:12-20](), [prime-agent-runtime/src/rlm/factory.py:15-39]() |
| `goal` | The supplied excerpts do not show this skill’s definition or implementation. |
| `refine` | The prompt identifies `refine.run()` and `/refine` as refinement triggers; harness state records refinement events. [crates/pa-core/src/prompts/layers/core.md:73-89](), [prime-agent-runtime/src/rlm/harness.py:1-7]() |
| `rlm-heartbeat` | The supplied excerpts do not show this skill’s definition or implementation. |
| `skill-creator` | The supplied excerpts do not show this skill’s definition or implementation. |
| `websearch` | The supplied excerpts do not show this skill’s definition or implementation. |
| `prime-intellect` | The supplied excerpts do not show this skill’s definition or implementation. |

### Agent Messaging and Observation Interfaces

The prompt describes `agent_message.send(...)` as the family messaging interface and lists `agent_observe` methods for family listing, individual status, and recent-message previews. [crates/pa-core/src/prompts/layers/core.md:66-71]()

On the daemon side, `LinkAgentObserveController` derives the caller’s nuclear-family view from a roster read and the caller’s family identity. It also joins resident-child identities from the child registry before building family summaries. Reads of another agent’s messages resolve through `family_target(...)`, which uses those family summaries and rejects unreachable targets. [crates/pa-daemon/src/agent_messaging/observe.rs:11-23,41-93]()

The observation controller requests the session roster from the supervisor with `list` and `all: true`. For transcript reads, it sends a `GetSessionMessages` daemon command through `SupervisorLink`. [crates/pa-daemon/src/agent_messaging/observe.rs:41-65,96-120]()

Sources: `crates/pa-core/src/prompts/layers/core.md:66-71()`, `crates/pa-daemon/src/agent_messaging/observe.rs:11-23,41-93,96-120()`

---

## Machine Library in `prime-agent-runtime`

`prime-agent-runtime/src/rlm/machines/` is the runtime’s machine-library location referenced by the factory tests. The supplied excerpt includes one machine path, `prime-agent-runtime/src/rlm/machines/pr-manager/MACHINE.md`, but not its contents; machine-specific fields and examples from that file therefore cannot be verified here. [prime-agent-runtime/test/test_factory.py:66-104]()

The factory module describes factory specifications in two forms: a state-machine form and a DAG form. `validate_factory_spec` is the unified validation entry point; DAG specifications are compiled into canonical machine form. A machine describes entry states, guarded transitions, bounded re-entry, and optional inputs/outputs. The module also defines `FactoryExecutor` and the `rlm.factory` namespace operations `run`, `status`, `stop`, and `resume`. [prime-agent-runtime/src/rlm/factory.py:1-30]()

Factory execution uses the existing RLM supervisor: the executor admits children through `rlm.spawn`, settles them through `rlm.collect`, and cancels them through `rlm.delete_subagent`. The module distinguishes executor-owned in-memory run state from supervisor-owned child processes; its documentation notes that runs do not survive a kernel restart, while supervisor-owned children may continue. [prime-agent-runtime/src/rlm/factory.py:15-26]()

The factory namespace is opt-in. The module documents `factory.enabled` as disabled by default and states that, while disabled, calls other than `help()` and factory-harness writes refuse with a clean error. [prime-agent-runtime/src/rlm/factory.py:35-39]()

### Factory Specification Validation and Execution

The factory module defines permitted failure policies, port types, lifecycle values, transition kinds, and guard operators. It also defines limits and defaults for machine size, retries, parallelism, and child counts. [prime-agent-runtime/src/rlm/factory.py:57-83]()

The tests provide representative machine and DAG specifications. Their examples show states with identifiers, subagent definitions, inputs and outputs, entry flags, retry and re-entry limits, and transitions with output-based guards. These are test fixtures, not a complete user-facing specification. [prime-agent-runtime/test/test_factory.py:120-159,168-178]()

The factory tests also describe key execution constraints: fan-in dependencies compile as one join transition, run budgets are checked before admissions, and child instances are collected before a run completes in relevant failure and resident-entry cases. [prime-agent-runtime/test/test_factory.py:1-46]()

The runtime’s `rlm` package exports the factory operations and help text from `rlm.factory`, making them available through the package namespace. [prime-agent-runtime/src/rlm/__init__.py:11-21]()

Sources: `prime-agent-runtime/src/rlm/factory.py:1-39,57-83()`, `prime-agent-runtime/test/test_factory.py:1-46,66-104,120-159,168-178()`, `prime-agent-runtime/src/rlm/__init__.py:11-21()`

### Harness State and Persistence

`rlm.harness` defines `HarnessState` and records prompt notes, memories, skills, subagent specifications, and refinement events. Its module documentation says state is session-local by default, with a global store available through `global_=True`; execution remains with the host and the `rlm.spawn` bridge. [prime-agent-runtime/src/rlm/harness.py:1-7]()

The harness module declares the supported entry kinds (`prompt`, `memory`, `skill`, `subagent`, and `factory`) and scopes (`local` and `global`). It resolves the agent directory from `PRIME_AGENT_CODING_AGENT_DIR`, `PI_CODING_AGENT_DIR`, or the default `~/.prime/agent` path. [prime-agent-runtime/src/rlm/harness.py:31-44,127-157]()

The tests exercise CRUD operations for each entry kind and verify that updates increment the entry version and that entries can be deleted. These tests demonstrate the persistence API’s covered behavior, rather than the full storage implementation. [prime-agent-runtime/test/test_harness.py:72-145]()

Sources: `prime-agent-runtime/src/rlm/harness.py:1-7,31-44,127-157()`, `prime-agent-runtime/test/test_harness.py:72-145()`

---

## Data Flow and Component Interaction

### Diagram: Prompt-Level Skill Interfaces and Runtime Bridge

This diagram connects the natural-language harness contract to the code entities shown in the supplied files. It distinguishes prompt documentation from runtime implementation: the prompt names callable interfaces, while the runtime bridge and factory module expose Python-side mechanisms. [crates/pa-core/src/prompts/layers/core.md:1-3,7-25,66-89](), [prime-agent-runtime/src/rlm/__init__.py:144-169](), [prime-agent-runtime/src/rlm/factory.py:15-26]()

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    "User task" --> "Agent prompt"
    "Agent prompt" --> "Programmatic tool calling"
  end

  subgraph "Code Entity Space"
    "core.md" --> "python_repl"
    "python_repl" --> "edit.run"
    "python_repl" --> "attach_image"
    "python_repl" --> "host_request"
    "host_request" --> "repl.host_request"
    "rlm.factory" --> "FactoryExecutor"
    "FactoryExecutor" --> "rlm.spawn"
    "FactoryExecutor" --> "rlm.collect"
    "FactoryExecutor" --> "rlm.delete_subagent"
  end

  "Programmatic tool calling" --> "python_repl"
```

Sources: `crates/pa-core/src/prompts/layers/core.md:1-3,7-25,66-89()`, `prime-agent-runtime/src/rlm/__init__.py:144-169()`, `prime-agent-runtime/src/rlm/factory.py:15-26()`

### Diagram: Agent Observation from Prompt Interface to Daemon Controller

This diagram maps the prompt-level `agent_observe` calls to the daemon-side controller operations that build family summaries and retrieve messages. [crates/pa-core/src/prompts/layers/core.md:66-71](), [crates/pa-daemon/src/agent_messaging/observe.rs:11-23,41-93,96-120]()

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    "Agent requests family status" --> "agent_observe.list_agents"
    "Agent requests a transcript preview" --> "agent_observe.recent_messages"
  end

  subgraph "Code Entity Space"
    "agent_observe.list_agents" --> "LinkAgentObserveController"
    "agent_observe.recent_messages" --> "family_target"
    "LinkAgentObserveController" --> "roster_and_identity"
    "roster_and_identity" --> "SupervisorLink.request_success list all true"
    "family_summaries" --> "registry_child_active_ids"
    "family_target" --> "request_session_messages"
    "request_session_messages" --> "DaemonCommand.GetSessionMessages"
    "DaemonCommand.GetSessionMessages" --> "SupervisorLink.request_success"
  end
```

Sources: `crates/pa-core/src/prompts/layers/core.md:66-71()`, `crates/pa-daemon/src/agent_messaging/observe.rs:11-23,41-93,96-120()`

### Diagram: Factory Machine Execution

`FactoryExecutor` runs canonicalized factory machines using the RLM child-management interface. The diagram summarizes the sequence documented by the factory module; it does not imply that a specific machine-library file is loaded by any particular resolver. [prime-agent-runtime/src/rlm/factory.py:15-26,35-39]()

```mermaid
flowchart TD
  "factory specification" --> "validate_factory_spec"
  "DAG specification" --> "compile_factory_dag"
  "compile_factory_dag" --> "canonical machine"
  "canonical machine" --> "FactoryExecutor"
  "FactoryExecutor" --> "rlm.spawn"
  "FactoryExecutor" --> "rlm.collect"
  "FactoryExecutor" --> "rlm.delete_subagent"
  "FactoryExecutor" --> "run state in kernel memory"
  "RLM supervisor" --> "child lifecycle"
```

Sources: `prime-agent-runtime/src/rlm/factory.py:15-26,35-39()`

---

## Summary

- The prompt layer documents a persistent `python_repl` and programmatic interfaces including `edit.run`, `attach_image`, `agent_message.send`, `agent_observe.*`, and `refine.run()`. [crates/pa-core/src/prompts/layers/core.md:1-3,7-25,66-89]()
- The runtime’s `host_request` function validates typed requests and forwards them to `repl.host_request`. [prime-agent-runtime/src/rlm/__init__.py:144-169]()
- The supplied sources do not include the skill loader, individual skill package files, or enough evidence to describe `SKILL.md` discovery precedence and schema.
- Factory specifications are validated and canonicalized, then executed through `FactoryExecutor` using the RLM child-management operations. [prime-agent-runtime/src/rlm/factory.py:15-26]()
- `rlm.harness` supports persistent prompt, memory, skill, subagent, and factory entries, with local and global scopes. [prime-agent-runtime/src/rlm/harness.py:1-7,31-39]()

Sources: `crates/pa-core/src/prompts/layers/core.md:1-3,7-25,66-89()`, `prime-agent-runtime/src/rlm/__init__.py:144-169()`, `prime-agent-runtime/src/rlm/factory.py:15-39()`, `prime-agent-runtime/src/rlm/harness.py:1-7,31-39()`

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/src/mcp_command.rs](crates/pa-cli/src/mcp_command.rs)
- [crates/pa-cli/src/mcp_login.rs](crates/pa-cli/src/mcp_login.rs)
- [crates/pa-cli/src/prompt_command.rs](crates/pa-cli/src/prompt_command.rs)
- [crates/pa-cli/tests/settings_mcp_save.rs](crates/pa-cli/tests/settings_mcp_save.rs)
- [crates/pa-core/README.md](crates/pa-core/README.md)
- [crates/pa-core/src/mcp/catalog_plugin_views.rs](crates/pa-core/src/mcp/catalog_plugin_views.rs)
- [crates/pa-core/src/mcp/catalog_schema.rs](crates/pa-core/src/mcp/catalog_schema.rs)
- [crates/pa-core/src/mcp/login.rs](crates/pa-core/src/mcp/login.rs)
- [crates/pa-core/src/mcp/manager_catalog.rs](crates/pa-core/src/mcp/manager_catalog.rs)
- [crates/pa-core/src/mcp/manager_catalog/tests.rs](crates/pa-core/src/mcp/manager_catalog/tests.rs)
- [crates/pa-core/src/mcp/mod.rs](crates/pa-core/src/mcp/mod.rs)
- [crates/pa-core/src/mcp/oauth.rs](crates/pa-core/src/mcp/oauth.rs)
- [crates/pa-core/src/mcp/oauth_callback.rs](crates/pa-core/src/mcp/oauth_callback.rs)
- [crates/pa-core/src/mcp/oauth_discovery.rs](crates/pa-core/src/mcp/oauth_discovery.rs)
- [crates/pa-core/src/settings/interactive_settings.rs](crates/pa-core/src/settings/interactive_settings.rs)
- [crates/pa-core/src/settings/mod.rs](crates/pa-core/src/settings/mod.rs)
- [crates/pa-core/src/settings/persistence_tests.rs](crates/pa-core/src/settings/persistence_tests.rs)
- [crates/pa-core/tests/fixtures/mcp/global-services.json](crates/pa-core/tests/fixtures/mcp/global-services.json)
- [crates/pa-core/tests/fixtures/mcp/global-settings.json](crates/pa-core/tests/fixtures/mcp/global-settings.json)
- [crates/pa-core/tests/fixtures/mcp/project-services.json](crates/pa-core/tests/fixtures/mcp/project-services.json)
- [crates/pa-core/tests/fixtures/mcp/project-settings.json](crates/pa-core/tests/fixtures/mcp/project-settings.json)
- [crates/pa-daemon/src/agent_engine/tests.rs](crates/pa-daemon/src/agent_engine/tests.rs)
- [crates/pa-daemon/src/agent_engine/turn/model.rs](crates/pa-daemon/src/agent_engine/turn/model.rs)
- [crates/pa-daemon/src/agent_engine/turn/run_once.rs](crates/pa-daemon/src/agent_engine/turn/run_once.rs)
- [crates/pa-daemon/src/mcp_connections.rs](crates/pa-daemon/src/mcp_connections.rs)
- [crates/pa-daemon/src/mcp_login.rs](crates/pa-daemon/src/mcp_login.rs)
- [crates/pa-daemon/tests/mcp_catalog_e2e.rs](crates/pa-daemon/tests/mcp_catalog_e2e.rs)
- [crates/pa-daemon/tests/provider_failover_e2e.rs](crates/pa-daemon/tests/provider_failover_e2e.rs)

</details>



## Purpose and Scope

MCP integration connects Prime Agent sessions to external MCP services. The protocol client runs in the Python kernel; the Rust host provides integration configuration, authentication gating, catalog and connection-management seams, and `mcp.*` host-request handlers. This page covers those host-side seams, OAuth login, the runtime boundary, and the available ACP configuration type. [crates/pa-core/README.md:6-18]()

Sources: `[crates/pa-core/README.md:6-18]()`

---

## 1. MCP Manager, Catalog, and Configuration

The MCP module is the host-side integration boundary. Its submodules divide catalog resolution and views, connection storage, login and OAuth, probing, and source fetching. The module publicly re-exports the login, OAuth, manager/catalog, credential-view, and plugin-refresh APIs. [crates/pa-core/src/mcp/mod.rs:1-34]()

The built-in catalog currently defines `linear` and `notion`. `get_catalog_entry(server)` searches `BUILTIN_MCP_CATALOG` by server name and returns an `McpCatalogEntry` containing its server identifier, display label, and URL. User-declared servers instead use the `mcpServers` settings seam. [crates/pa-core/src/mcp/mod.rs:46-72]()

`McpServerConfig` is a tagged configuration enum with `Http` and `Stdio` variants. HTTP settings include a URL, optional headers, an optional environment-variable name for a static bearer token, an OAuth flag, enabled state, tool allow/deny lists, startup and call timeouts, and OAuth client/callback settings. Stdio settings include a command, optional arguments and working directory, environment references, enabled state, tool allow/deny lists, and timeouts. Both variants are enabled unless explicitly set to `false`; `server_type()` returns `"http"` or `"stdio"`. [crates/pa-core/src/mcp/mod.rs:74-185]()

`EnvRef` represents a stdio environment reference. `AcpMcpServerConfig` is a separate session-scoped configuration type for servers supplied by the active ACP client; its documented contract distinguishes literal environment values and headers from settings-only fields. [crates/pa-core/src/mcp/mod.rs:187-198]()

### Configuration-to-entity map

This diagram maps settings and built-in names to the Rust entities that represent them. The supplied source excerpt defines the configuration and catalog types; manager resolution is described separately in the `pa-core` README. [crates/pa-core/src/mcp/mod.rs:46-185]()

```mermaid
flowchart LR
    Settings["mcpServers"] --> McpServerConfig["McpServerConfig"]
    McpServerConfig --> Http["Http"]
    McpServerConfig --> Stdio["Stdio"]
    Builtins["BUILTIN_MCP_CATALOG"] --> CatalogEntry["McpCatalogEntry"]
    ServerName["server name"] --> GetCatalogEntry["get_catalog_entry"]
    GetCatalogEntry --> CatalogEntry
    Http --> McpManager["McpManager"]
    Stdio --> McpManager
    CatalogEntry --> McpManager
```

Sources: `[crates/pa-core/src/mcp/mod.rs:46-185]()`

### Manager inputs and catalog resolution

The CLI composition root constructs a live `McpManager` using the shared `AuthStorage`, global `mcpServers` settings, and global `mcpCatalogSources`. The settings are re-read through closures when the manager resolves them; malformed server configurations are filtered out during deserialization. The CLI manager leaves `begin_login`, `remote_source`, and `probe_override` unset in this constructor. [crates/pa-cli/src/mcp_login.rs:25-68]()

The manager’s catalog includes bundled, local, and remote sources. Unit tests document the per-ID precedence as built-ins first, then local, then remote. Those tests also assert that a remote catalog entry cannot replace the built-in `linear` endpoint and that a local entry cannot shadow a bundled ID. [crates/pa-core/src/mcp/manager_catalog/tests.rs:85-157](), [crates/pa-core/src/mcp/manager_catalog/tests.rs:159-161]()

### Manager and catalog data flow

This diagram connects the user-facing settings and catalog concepts to the identifiers used by the implementation. The ordering shown is the order asserted by the manager catalog tests. [crates/pa-cli/src/mcp_login.rs:25-68](), [crates/pa-core/src/mcp/manager_catalog/tests.rs:85-157]()

```mermaid
flowchart LR
    GlobalSettings["SettingsManager.global_settings"] --> McpServers["mcp_servers"]
    GlobalSettings --> CatalogSources["mcp_catalog_sources"]
    McpServers --> CliManager["cli_mcp_manager"]
    CatalogSources --> CliManager
    CliManager --> McpManager["McpManager"]
    Builtin["BUILTIN_MCP_CATALOG"] --> Resolution["service_descriptors"]
    Local["mcp-services.json"] --> Resolution
    Remote["remote_source"] --> Resolution
    Resolution --> Order["builtins > local > remote"]
    Order --> Descriptors["service_descriptors"]
    Auth["AuthStorage"] --> McpManager
```

Sources: `[crates/pa-cli/src/mcp_login.rs:25-68]()`, `[crates/pa-core/src/mcp/manager_catalog/tests.rs:85-157]()`

---

## 2. Plugin Views and Connection Store

The MCP module separates plugin views and connection storage into `catalog_plugin_views` and `connection_store`. The top-level module publicly exports `McpCredentialView` and `API_KEY_CREDENTIALS` from the plugin-view module, along with credential-paste helpers from `catalog_views`. [crates/pa-core/src/mcp/mod.rs:5-10](), [crates/pa-core/src/mcp/mod.rs:23-26]()

The provided source excerpt does not include the definitions of `McpPluginView`, the connection-record schema, or the view-building functions. Accordingly, the implementation details of view fields, status derivation, and persistence behavior are not specified here. The module layout establishes the separate view and connection-store seams, but not their internal contracts. [crates/pa-core/src/mcp/mod.rs:5-10]()

### View and connection-store module map

This diagram maps the available module names to the corresponding integration responsibilities; it does not imply details beyond the module boundaries shown in the source. [crates/pa-core/src/mcp/mod.rs:5-10](), [crates/pa-core/src/mcp/mod.rs:23-26]()

```mermaid
flowchart LR
    CatalogPluginViews["catalog_plugin_views"] --> CredentialView["McpCredentialView"]
    CatalogPluginViews --> ApiKeyCredentials["API_KEY_CREDENTIALS"]
    CatalogViews["catalog_views"] --> PasteHelper["mcp_paste_credential"]
    ConnectionStore["connection_store"] --> ConnectionRecords["Mcp connection records"]
    CatalogPluginViews --> PluginPresentation["plugin views"]
    ConnectionStore --> PluginPresentation
```

Sources: `[crates/pa-core/src/mcp/mod.rs:5-10]()`, `[crates/pa-core/src/mcp/mod.rs:23-26]()`

---

## 3. MCP OAuth Login Flows and Discovery

The OAuth flow reduces a built-in or user-declared OAuth server to an `McpOAuthConfig`, runs interactive login, and returns an endpoint-bound credential for storage under `mcp:<server>`. `McpLoginContext` holds the server name, resolved OAuth config, and a shared auth-store handle. Its `run` method performs `mcp_login`, checks for auth-store load errors, writes the credential, and reports persistence errors. [crates/pa-core/src/mcp/login.rs:16-44]()

`McpManager::oauth_config(server)` resolves an integration, rejects integrations that do not use OAuth, and requires an HTTP configuration. It builds the OAuth config from the resolved server and endpoint. For the Slack endpoint, default client and callback settings are supplied unless explicit user settings override them. `login_context(server)` packages this resolved config and the manager’s auth-storage handle; unknown or non-OAuth integrations return an error. [crates/pa-core/src/mcp/login.rs:46-94]()

`wire_begin_login` installs a login callback on the manager. The callback upgrades a weak manager reference, resolves a login context, and runs it with the configured UI and HTTP transport. Using a weak reference means the callback does not keep a dropped manager alive. [crates/pa-core/src/mcp/login.rs:96-131]()

The OAuth discovery layer validates HTTPS URLs, derives a canonical resource identifier, and discovers authorization-server metadata. Its documented flow covers RFC 9728 protected-resource metadata, RFC 8414/OIDC metadata, dynamic client registration, PKCE, and token exchange. [crates/pa-core/src/mcp/oauth_discovery.rs:1-44](), [crates/pa-core/src/mcp/oauth_discovery.rs:46-77]()

`mcp_login` validates the callback-port configuration, discovers metadata, determines scopes from configured or advertised protected-resource scopes, and either uses a configured client ID or performs dynamic registration when the server advertises a registration endpoint. The login flow uses `McpLoginUi` for progress, authorization instructions, and prompt/manual-input surfaces. [crates/pa-core/src/mcp/oauth.rs:42-58](), [crates/pa-core/src/mcp/oauth.rs:128-181]()

`CallbackServer` binds either the exact configured callback port or one of the candidate ports `53700`–`53709`. It exposes the redirect URI and can wait for a browser callback or race callback completion against manual input. [crates/pa-core/src/mcp/oauth_callback.rs:18-42](), [crates/pa-core/src/mcp/oauth_callback.rs:84-98](), [crates/pa-core/src/mcp/oauth_callback.rs:154-176]()

### OAuth login sequence

The sequence below follows the manager login context, OAuth entry point, callback server, and credential persistence path. [crates/pa-core/src/mcp/login.rs:24-44](), [crates/pa-core/src/mcp/login.rs:46-94](), [crates/pa-core/src/mcp/oauth.rs:128-181](), [crates/pa-core/src/mcp/oauth_callback.rs:84-98]()

```mermaid
sequenceDiagram
    participant CLI as "TerminalMcpAuth"
    participant Manager as "McpManager"
    participant Context as "McpLoginContext"
    participant OAuth as "mcp_login"
    participant Callback as "CallbackServer"
    participant Auth as "AuthStorage"

    CLI->>Manager: "login_context(server)"
    Manager-->>CLI: "McpLoginContext"
    CLI->>Context: "run(ui, http)"
    Context->>OAuth: "mcp_login(http, config, ui)"
    OAuth->>OAuth: "discover and register client"
    OAuth->>Callback: "start(label, callback_port)"
    OAuth-->>CLI: "authorization URL and input flow"
    Callback-->>OAuth: "callback code and state"
    OAuth-->>Context: "AuthCredential"
    Context->>Auth: "set(mcp:<server>, credential)"
    Auth-->>Context: "persisted credential"
```

Sources: `[crates/pa-core/src/mcp/login.rs:24-44]()`, `[crates/pa-core/src/mcp/login.rs:46-94]()`, `[crates/pa-core/src/mcp/oauth.rs:128-181]()`, `[crates/pa-core/src/mcp/oauth_callback.rs:84-98]()`

### CLI login and credential entry points

`cli_mcp_manager` creates `AuthStorage` with an `McpOAuth` refresh integration. `TerminalMcpAuth::login_with` resolves the server’s login context and runs the flow; after success it reports that the integration’s skill activates in new sessions. [crates/pa-cli/src/mcp_login.rs:25-68](), [crates/pa-cli/src/mcp_login.rs:91-107]()

The CLI also has a paste-token path. It resolves a service descriptor, checks whether the service supports a single pasteable credential, prompts through a masked TUI field, obtains install inputs, and calls `install_static_token`. An unverified result is reported as saved with verification pending rather than as a verified connection. [crates/pa-cli/src/mcp_login.rs:118-159]()

### OAuth and credential persistence map

This diagram associates the user-visible login action with its implementation entities and the shared auth-store key. [crates/pa-cli/src/mcp_login.rs:91-107](), [crates/pa-core/src/mcp/login.rs:24-44](), [crates/pa-core/src/mcp/oauth.rs:24-40]()

```mermaid
flowchart LR
    LoginCommand["/mcp login <name>"] --> TerminalAuth["TerminalMcpAuth.login_with"]
    TerminalAuth --> LoginContext["McpManager.login_context"]
    LoginContext --> OAuthConfig["McpOAuthConfig"]
    OAuthConfig --> LoginFlow["mcp_login"]
    LoginFlow --> Credential["AuthCredential::Oauth"]
    Credential --> ProviderId["mcp:<server>"]
    ProviderId --> AuthStorage["AuthStorage.set"]
    ManagerWire["wire_begin_login"] --> HostRequest["mcp.begin_login"]
    HostRequest --> LoginContext
```

Sources: `[crates/pa-cli/src/mcp_login.rs:91-107]()`, `[crates/pa-core/src/mcp/login.rs:24-44]()`, `[crates/pa-core/src/mcp/login.rs:96-131]()`, `[crates/pa-core/src/mcp/oauth.rs:24-40]()`

---

## 4. Python `rlm.mcp` Client

The MCP protocol client runs in the Python kernel, not in the Rust session engine. The `pa-core` README describes the kernel-side client as handling Python stdio/HTTP, while the Rust host supplies the `mcp.*` request handlers reached by that client. The engine does not spawn MCP servers. [crates/pa-core/README.md:6-18]()

The provided file contents do not include `prime-agent-runtime/src/rlm/mcp.py`. Therefore, details about Python client functions, subprocess lifecycle, JSON-RPC dispatch, diagnostics, and tool discovery are not established by the available source excerpt and are intentionally not asserted here. [crates/pa-core/README.md:6-18]()

### Host-to-kernel boundary

This diagram shows the boundary documented by `pa-core`: the protocol client is kernel-side, while the host serves `mcp.*` requests. [crates/pa-core/README.md:6-18]()

```mermaid
flowchart LR
    PythonKernel["Python kernel"] --> RlmMcp["rlm.mcp client"]
    RlmMcp --> McpProtocol["MCP stdio / HTTP protocol"]
    RlmMcp --> HostRequests["mcp.* host requests"]
    HostRequests --> McpHost["pa-core/src/mcp"]
    McpHost --> ConfigRequest["mcp.config"]
    McpHost --> RefreshRequest["mcp.refresh"]
    McpHost --> LoginRequest["mcp.begin_login"]
```

Sources: `[crates/pa-core/README.md:6-18]()`

---

## 5. ACP MCP Server Admission

`AcpMcpServerConfig` represents a session-scoped MCP server supplied by the active ACP client. Its documented distinction from settings configuration is that it carries literal environment values and headers and omits settings-only fields. The available excerpt shows the enum declaration beginning at line 198 but does not include its fields or the daemon admission path. [crates/pa-core/src/mcp/mod.rs:194-198]()

The supplied file contents do not include the ACP daemon implementation or wire/configuration handlers. Consequently, admission method names, connection replacement behavior, event conversion, and validation rules cannot be specified from the available source lines. [crates/pa-core/src/mcp/mod.rs:194-198]()

### ACP configuration boundary

This diagram maps the documented ACP configuration role to the code entity shown in the available excerpt; it does not assert behavior in the unavailable daemon path. [crates/pa-core/src/mcp/mod.rs:194-198]()

```mermaid
flowchart LR
    ActiveAcpClient["active ACP client"] --> AcpConfig["AcpMcpServerConfig"]
    AcpConfig --> SessionScope["session-scoped server config"]
    SessionScope --> LiteralValues["literal environment values and headers"]
    SessionScope --> Excludes["settings-only fields"]
```

Sources: `[crates/pa-core/src/mcp/mod.rs:194-198]()`

---

## Summary Table of Components

| Component | Role | Source |
|---|---|---|
| `McpServerConfig` | Represents user-declared HTTP or stdio server configuration. [crates/pa-core/src/mcp/mod.rs:74-185]() | `crates/pa-core/src/mcp/mod.rs` |
| `McpCatalogEntry` / `BUILTIN_MCP_CATALOG` | Represents bundled server metadata; the catalog contains Linear and Notion. [crates/pa-core/src/mcp/mod.rs:46-60]() | `crates/pa-core/src/mcp/mod.rs` |
| `McpManager` | Resolves integrations and provides login/catalog seams; the CLI composition root supplies settings and auth storage. [crates/pa-cli/src/mcp_login.rs:25-68]() | `crates/pa-core/src/mcp/`, `crates/pa-cli/src/mcp_login.rs` |
| Catalog resolution | Applies built-in, local, then remote precedence per ID in the tested behavior. [crates/pa-core/src/mcp/manager_catalog/tests.rs:85-157]() | `crates/pa-core/src/mcp/manager_catalog/tests.rs` |
| OAuth login | Discovers OAuth configuration, runs login, and stores credentials under `mcp:<server>`. [crates/pa-core/src/mcp/login.rs:24-44]() | `crates/pa-core/src/mcp/login.rs`, `oauth.rs`, `oauth_discovery.rs` |
| Callback server | Captures a browser callback on a configured or candidate local port and supports waiting/racing input. [crates/pa-core/src/mcp/oauth_callback.rs:84-98](), [crates/pa-core/src/mcp/oauth_callback.rs:154-176]() | `crates/pa-core/src/mcp/oauth_callback.rs` |
| Python MCP client boundary | The MCP protocol runs Python-side; the Rust host serves `mcp.*` requests. [crates/pa-core/README.md:6-18]() | `crates/pa-core/README.md` |
| ACP configuration | `AcpMcpServerConfig` is documented as session-scoped and supplied by the active ACP client. [crates/pa-core/src/mcp/mod.rs:194-198]() | `crates/pa-core/src/mcp/mod.rs` |

Sources: `[crates/pa-core/src/mcp/mod.rs:46-60]()`, `[crates/pa-core/src/mcp/mod.rs:74-198]()`, `[crates/pa-core/src/mcp/login.rs:24-44]()`, `[crates/pa-core/src/mcp/oauth_callback.rs:84-98]()`, `[crates/pa-core/README.md:6-18]()`, `[crates/pa-core/src/mcp/manager_catalog/tests.rs:85-157]()`

---

# End of 7.3 MCP Integration

---

# Page: Configuration, Updates, and Platform

# Configuration, Updates, and Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/src/command_registry.rs](crates/pa-cli/src/command_registry.rs)
- [crates/pa-cli/src/installer_update.rs](crates/pa-cli/src/installer_update.rs)
- [crates/pa-cli/src/mcp_command.rs](crates/pa-cli/src/mcp_command.rs)
- [crates/pa-cli/src/public_command.rs](crates/pa-cli/src/public_command.rs)
- [crates/pa-cli/tests/installer_update_e2e.rs](crates/pa-cli/tests/installer_update_e2e.rs)
- [crates/pa-cli/tests/settings_mcp_save.rs](crates/pa-cli/tests/settings_mcp_save.rs)
- [crates/pa-core/src/platform/shell.rs](crates/pa-core/src/platform/shell.rs)
- [crates/pa-core/src/settings/interactive_settings.rs](crates/pa-core/src/settings/interactive_settings.rs)
- [crates/pa-core/src/settings/mod.rs](crates/pa-core/src/settings/mod.rs)
- [crates/pa-core/src/settings/persistence_tests.rs](crates/pa-core/src/settings/persistence_tests.rs)
- [crates/pa-core/src/update/installer.rs](crates/pa-core/src/update/installer.rs)

</details>



## Purpose and scope

This page connects three cross-cutting concerns: settings and paths, the update funnel, and platform-specific behavior and telemetry. It is an overview; implementation details are covered in the child pages linked below. [crates/pa-core/src/settings/mod.rs:1-21]() [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-core/src/platform/shell.rs:1-4]()

Sources: [crates/pa-core/src/settings/mod.rs:1-21]() [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-core/src/platform/shell.rs:1-4]()

---

## Configuration: Settings and Paths

`pa-core` exposes typed settings, storage abstractions, and `SettingsManager`. Settings include user-facing preferences such as the update channel, transport, compaction, and thinking level. Interactive settings accessors read effective settings and persist individual preferences to global scope. [crates/pa-core/src/settings/mod.rs:14-21]() [crates/pa-core/src/settings/interactive_settings.rs:1-4]()

The CLI’s MCP management also reads and modifies the global `settings.json` document, using the settings storage lock for coordinated updates. These settings and path concerns establish the persistent configuration context used by other subsystems. [crates/pa-cli/src/mcp_command.rs:77-125]()

For details on settings types and storage, configuration paths, lock directories, filesystem helpers, and auth locations, see [Settings and Paths](#8.1).

Sources: [crates/pa-core/src/settings/mod.rs:14-21]() [crates/pa-core/src/settings/interactive_settings.rs:1-4]() [crates/pa-cli/src/mcp_command.rs:77-125]()

---

## Update Funnel: Installer, Channels, and Migration

`prime-agent update` and the TUI’s `/update` use an installer-takeover funnel: the CLI fetches and runs the installer for the resolved channel, while the installer script owns the installation transition. The documented contract preserves `~/.prime/agent`, including shared sessions and configuration. [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-cli/src/installer_update.rs:1-10]()

The update command resolves stable or nightly channel selection from command options, saved settings, install metadata, or the running version. A regular update checks for Homebrew-managed installs and directs those users to the package manager; `--check` remains available. [crates/pa-cli/src/installer_update.rs:31-66]() [crates/pa-cli/src/installer_update.rs:84-100]()

For update checks, downloads, rollback, supervisor restart coordination, and legacy migration details, see [Update and Migration Flow](#8.2).

Sources: [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-cli/src/installer_update.rs:1-10]() [crates/pa-cli/src/installer_update.rs:31-66]() [crates/pa-cli/src/installer_update.rs:84-100]()

---

## Platform Abstractions and Telemetry

Platform-specific behavior is encapsulated in platform modules. For example, `pa-core::platform::shell` resolves shell programs differently on Unix and Windows, while allowing a configured custom shell path. [crates/pa-core/src/platform/shell.rs:1-4]() [crates/pa-core/src/platform/shell.rs:15-36]() [crates/pa-core/src/platform/shell.rs:39-109]()

Telemetry is exposed as a CLI command, and the update flow consults the telemetry setting before recording a Homebrew update refusal. The command’s help text describes pseudonymous usage and performance metrics and states that prompts, responses, tool content, file paths, and repository data are not sent. For the broader platform and telemetry architecture, see [Platform Abstractions and Telemetry](#8.3). [crates/pa-cli/src/command_registry.rs:119-125]() [crates/pa-cli/src/installer_update.rs:98-129]()

Sources: [crates/pa-core/src/platform/shell.rs:1-4]() [crates/pa-core/src/platform/shell.rs:15-36]() [crates/pa-core/src/platform/shell.rs:39-109]() [crates/pa-cli/src/command_registry.rs:119-125]() [crates/pa-cli/src/installer_update.rs:98-129]()

---

## Relationship Between Configuration, Updates, and Platform

Settings can influence update channel selection and telemetry behavior. The update runner consults `SettingsManager` for the saved update channel and telemetry preference; the installer module resolves its URL and install prefix using installer-specific environment variables and defaults. [crates/pa-cli/src/installer_update.rs:31-40]() [crates/pa-cli/src/installer_update.rs:51-75]() [crates/pa-cli/src/installer_update.rs:98-114]() [crates/pa-core/src/update/installer.rs:66-112]()

The diagrams map these user-facing concepts to code entities and show the visible connections between settings, update routing, and platform-specific shell resolution. [crates/pa-core/src/settings/mod.rs:14-21]() [crates/pa-cli/src/installer_update.rs:84-153]() [crates/pa-core/src/update/installer.rs:66-112]() [crates/pa-core/src/platform/shell.rs:39-109]()

Sources: [crates/pa-core/src/settings/mod.rs:14-21]() [crates/pa-cli/src/installer_update.rs:84-153]() [crates/pa-core/src/update/installer.rs:66-112]() [crates/pa-core/src/platform/shell.rs:39-109]()

### Settings and update concepts mapped to code entities

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserPrefs["User preferences"]
        UpdateChoice["Update channel choice"]
        UpdateAction["Run update"]
        PlatformShell["Platform-specific shell selection"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SettingsTypes["pa_core::settings::Settings"]
        SettingsManager["pa_core::settings::SettingsManager"]
        UpdateOptions["pa_cli::installer_update::UpdateOptions"]
        UpdateChannel["pa_core::settings::UpdateChannel"]
        RunUpdate["pa_cli::installer_update::run()"]
        Installer["pa_core::update::installer::run_installer()"]
        ShellConfig["pa_core::platform::shell::get_shell_config()"]
    end

    UserPrefs --> SettingsTypes
    UserPrefs --> SettingsManager
    UpdateChoice --> UpdateOptions
    UpdateChoice --> UpdateChannel
    UpdateAction --> RunUpdate
    RunUpdate --> Installer
    PlatformShell --> ShellConfig
```

Sources: [crates/pa-core/src/settings/mod.rs:14-21]() [crates/pa-cli/src/installer_update.rs:21-29]() [crates/pa-cli/src/installer_update.rs:84-153]() [crates/pa-core/src/update/installer.rs:66-85]() [crates/pa-core/src/platform/shell.rs:39-46]() [crates/pa-core/src/platform/shell.rs:75-84]()

### Code entities and their cross-cutting connections

```mermaid
flowchart TD
    SettingsManager["SettingsManager"]
    SavedChannel["saved_channel()"]
    UpdateChannel["update_channel()"]
    Run["run()"]
    InstallerUrl["installer_script_url()"]
    InstallPrefix["install_prefix()"]
    ShellResolver["get_shell_config()"]
    TelemetrySetting["telemetry_disabled()"]
    TelemetryEvent["pa_telemetry::UpdateHomebrewRefusal"]

    SettingsManager --> SavedChannel
    SavedChannel --> UpdateChannel
    UpdateChannel --> Run
    Run --> InstallerUrl
    Run --> InstallPrefix
    Run --> TelemetrySetting
    TelemetrySetting --> TelemetryEvent
    ShellResolver --> PlatformShell["Platform shell selection"]
```

Sources: [crates/pa-cli/src/installer_update.rs:31-75]() [crates/pa-cli/src/installer_update.rs:84-129]() [crates/pa-core/src/update/installer.rs:66-112]() [crates/pa-core/src/platform/shell.rs:39-109]()

---

## Child Pages

- **[Settings and Paths](#8.1)** — Settings manager, storage and types; client settings; config paths and lock directories; atomic filesystem helpers; auth storage locations. [crates/pa-core/src/settings/mod.rs:1-21]()
- **[Update and Migration Flow](#8.2)** — Installer-takeover updates, channels, checking and rollback, Homebrew refusal, supervisor restart coordination, and legacy migration. [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-cli/src/installer_update.rs:84-100]()
- **[Platform Abstractions and Telemetry](#8.3)** — Platform modules, process handling, Windows named pipes, file limits, trace upload, telemetry events and installation IDs, and daily stats. [crates/pa-core/src/platform/shell.rs:1-4]() [crates/pa-cli/src/command_registry.rs:119-125]()

Sources: [crates/pa-core/src/settings/mod.rs:1-21]() [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-cli/src/installer_update.rs:84-100]() [crates/pa-core/src/platform/shell.rs:1-4]() [crates/pa-cli/src/command_registry.rs:119-125]()

---

# Page: Settings and Paths

# Settings and Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/src/mcp_command.rs](crates/pa-cli/src/mcp_command.rs)
- [crates/pa-cli/tests/settings_mcp_save.rs](crates/pa-cli/tests/settings_mcp_save.rs)
- [crates/pa-core/src/auth/storage.rs](crates/pa-core/src/auth/storage.rs)
- [crates/pa-core/src/cron/scheduler.rs](crates/pa-core/src/cron/scheduler.rs)
- [crates/pa-core/src/cron/store/heartbeat.rs](crates/pa-core/src/cron/store/heartbeat.rs)
- [crates/pa-core/src/cron/store/jobs.rs](crates/pa-core/src/cron/store/jobs.rs)
- [crates/pa-core/src/cron/store/rlm_heartbeat.rs](crates/pa-core/src/cron/store/rlm_heartbeat.rs)
- [crates/pa-core/src/cron/store/session_artifacts.rs](crates/pa-core/src/cron/store/session_artifacts.rs)
- [crates/pa-core/src/cron/store/state.rs](crates/pa-core/src/cron/store/state.rs)
- [crates/pa-core/src/kernel/manager/events.rs](crates/pa-core/src/kernel/manager/events.rs)
- [crates/pa-core/src/kernel/manager/execution.rs](crates/pa-core/src/kernel/manager/execution.rs)
- [crates/pa-core/src/kernel/manager/mod.rs](crates/pa-core/src/kernel/manager/mod.rs)
- [crates/pa-core/src/kernel/manager/requests.rs](crates/pa-core/src/kernel/manager/requests.rs)
- [crates/pa-core/src/kernel/provisioner.rs](crates/pa-core/src/kernel/provisioner.rs)
- [crates/pa-core/src/kernel/shared.rs](crates/pa-core/src/kernel/shared.rs)
- [crates/pa-core/src/mcp/connection_store.rs](crates/pa-core/src/mcp/connection_store.rs)
- [crates/pa-core/src/platform/fs.rs](crates/pa-core/src/platform/fs.rs)
- [crates/pa-core/src/session_engine/runtime_wiring.rs](crates/pa-core/src/session_engine/runtime_wiring.rs)
- [crates/pa-core/src/settings/interactive_settings.rs](crates/pa-core/src/settings/interactive_settings.rs)
- [crates/pa-core/src/settings/load.rs](crates/pa-core/src/settings/load.rs)
- [crates/pa-core/src/settings/manager.rs](crates/pa-core/src/settings/manager.rs)
- [crates/pa-core/src/settings/mod.rs](crates/pa-core/src/settings/mod.rs)
- [crates/pa-core/src/settings/persistence_tests.rs](crates/pa-core/src/settings/persistence_tests.rs)
- [crates/pa-core/src/settings/storage.rs](crates/pa-core/src/settings/storage.rs)
- [crates/pa-core/src/settings/types.rs](crates/pa-core/src/settings/types.rs)
- [crates/pa-core/src/update/download.rs](crates/pa-core/src/update/download.rs)
- [crates/pa-core/tests/kernel_cell_watchdog.rs](crates/pa-core/tests/kernel_cell_watchdog.rs)
- [crates/pa-daemon/src/platform/paths.rs](crates/pa-daemon/src/platform/paths.rs)
- [crates/pa-types/src/platform/transport.rs](crates/pa-types/src/platform/transport.rs)

</details>



## Purpose and Scope

This page describes the settings manager and typed settings visible in the provided code, the MCP CLI’s settings and credential updates, and the filesystem synchronization helpers. The settings manager loads global and project scopes, merges them, and tracks runtime overrides; the supplied excerpts do not show the implementations of `FileSettingsStorage`, lock-directory handling, or the broader auth storage backend, so their precise path and locking behavior is not detailed here. [crates/pa-core/src/settings/manager.rs:25-40](), [crates/pa-core/src/settings/manager.rs:42-83](), [crates/pa-core/src/platform/fs.rs:1-54]()

Sources: [crates/pa-core/src/settings/manager.rs:25-83](), [crates/pa-core/src/platform/fs.rs:1-54]()

---

## 1. Settings Manager, Storage, and Types

### Settings lifecycle

`SettingsManager` holds global and project `Settings`, a merged view, runtime overrides, load errors, and the raw global JSON document. `from_storage` loads both scopes, merges them with `deep_merge`, and initializes runtime overrides as empty. `create(cwd, agent_dir)` constructs `FileSettingsStorage` from those inputs and delegates to `from_storage`; `in_memory(initial)` creates an in-memory backend and seeds its global scope from serialized settings. [crates/pa-core/src/settings/manager.rs:25-61](), [crates/pa-core/src/settings/manager.rs:64-98]()

Use `settings()` for the merged settings, `global_settings()` and `project_settings()` for their individual typed scopes, and `global_raw()` for the raw global document when available. Load errors can be inspected with `errors()` or taken and cleared using `drain_errors()`. [crates/pa-core/src/settings/manager.rs:100-131]()

`reload()` reads both scopes again, clears pending global fields, refreshes raw global data and load-error state, and recomputes the global/project merge. It does not return load failures as an error: those are recorded on the manager. [crates/pa-core/src/settings/manager.rs:133-151]()

`apply_overrides()` deep-merges overrides over the current merged settings and accumulates them separately in `runtime_overrides`; the method’s documentation identifies these as runtime-only rather than persisted. `reopen()` constructs a fresh manager over the same storage and reapplies the accumulated runtime overrides. [crates/pa-core/src/settings/manager.rs:75-83](), [crates/pa-core/src/settings/manager.rs:154-158]()

Sources: [crates/pa-core/src/settings/manager.rs:25-61](), [crates/pa-core/src/settings/manager.rs:64-158]()

### Settings storage and load behavior

The settings module exposes `SettingsStorage`, `FileSettingsStorage`, `InMemorySettingsStorage`, and `SettingsScope`, alongside `SettingsManager` and selected settings types. The concrete storage implementation is not included in the supplied file contents, so filesystem paths, lock-directory semantics, and the exact persistence protocol cannot be established from this excerpt. [crates/pa-core/src/settings/mod.rs:1-21]()

The manager retains `global_raw` separately from the typed `Settings` value. Its comments explain that this lets an allowlist distinguish an absent `allowedModels` key from a present-but-malformed one, even though typed settings may represent both as `None`. It also tracks scope load errors and documents that a scope whose file failed to parse is not written back. [crates/pa-core/src/settings/manager.rs:33-40]()

Sources: [crates/pa-core/src/settings/mod.rs:1-21](), [crates/pa-core/src/settings/manager.rs:33-40]()

### Typed settings

The types module defines kebab-case serialized enums for `MermaidRenderingMode`, `UpdateChannel`, `ThinkingLevelSetting`, `QueueModeSetting`, and `TransportSetting`. `ThinkingLevelSetting` converts to and from the shared `pa_types::ai::ModelThinkingLevel` vocabulary. `QueueModeSetting::OneAtATime` accepts the legacy alias `oneAtATime`; `TransportSetting::WebSocketCached` serializes as `websocket-cached`. [crates/pa-core/src/settings/types.rs:6-82]()

Nested settings structures shown in the excerpt include compaction, branch summaries, auto-refinement, provider waiting, provider retries, failover, retry, and terminal settings. Their fields are optional, and the module-level documentation states that wrong-typed JSON values load as `None` rather than causing a load error. Compaction threshold deserialization filters values through `pa_types::compaction::is_valid_threshold_percent`; autonomous limits use an untagged number-or-string representation. [crates/pa-core/src/settings/types.rs:1-2](), [crates/pa-core/src/settings/types.rs:84-111](), [crates/pa-core/src/settings/types.rs:113-185]()

Sources: [crates/pa-core/src/settings/types.rs:1-185]()

### Configuration loading and merge flow

```mermaid
flowchart TD
    A["SettingsManager::create(cwd, agent_dir)"] --> B["FileSettingsStorage::new(cwd, agent_dir)"]
    B --> C["SettingsManager::from_storage(storage)"]
    C --> D["load_scope(Global)"]
    C --> E["load_scope(Project)"]
    D --> F["global: Settings + global_raw + load error"]
    E --> G["project: Settings + load error"]
    F --> H["deep_merge(global, project)"]
    G --> H
    H --> I["merged: Settings"]
    I --> J["apply_overrides(overrides)"]
    J --> K["runtime merged view"]
```

Sources: [crates/pa-core/src/settings/manager.rs:42-73](), [crates/pa-core/src/settings/manager.rs:154-158]()

---

## 2. Interactive Settings and Client Interface

`SettingsManager` provides persisted setters for global settings; the excerpt shows `set_default_provider` and `set_default_model` updating the in-memory global value and saving the corresponding named field. The full setter implementation and the interactive settings module are not included in the supplied contents, so additional menu accessors and validation rules are not specified here. [crates/pa-core/src/settings/manager.rs:172-187]()

The CLI MCP command defines `McpServerConfig` as a tagged configuration enum with `http` and `stdio` variants. HTTP entries include a URL, optional bearer-token environment variable, and OAuth flag; stdio entries include a command and optional arguments, working directory, and environment references. [crates/pa-cli/src/mcp_command.rs:38-61]()

The MCP CLI’s global settings path is computed as `get_agent_dir().join("settings.json")`. `read_settings()` reads and parses that file, falling back to an empty JSON object if reading or parsing fails. `get_global_mcp_servers()` extracts and deserializes the `mcpServers` value, defaulting to an empty map when it is absent or invalid. [crates/pa-cli/src/mcp_command.rs:77-86](), [crates/pa-cli/src/mcp_command.rs:127-133]()

`mutate_global_settings()` creates `FileSettingsStorage` using the current directory and agent directory, then performs a locked global-scope read/modify/write through `with_lock`. It parses the current document, invokes the mutator, and serializes only when the mutator reports a change; parse or mutation errors leave the document unchanged and are returned to the caller. [crates/pa-cli/src/mcp_command.rs:88-125]()

Sources: [crates/pa-core/src/settings/manager.rs:172-187](), [crates/pa-cli/src/mcp_command.rs:38-61](), [crates/pa-cli/src/mcp_command.rs:77-133]()

### MCP settings mutation flow

```mermaid
flowchart TD
    A["set_global_mcp_server(name, config)"] --> B["serde_json::to_value(config)"]
    B --> C["mutate_global_settings(mutate)"]
    C --> D["FileSettingsStorage::new(current_dir, get_agent_dir())"]
    D --> E["with_lock(SettingsScope::Global, mutator)"]
    E --> F["parse current settings JSON"]
    F --> G["update mcpServers"]
    G --> H["serialize if changed"]
    H --> I["locked settings write"]
```

Sources: [crates/pa-cli/src/mcp_command.rs:88-125](), [crates/pa-cli/src/mcp_command.rs:135-156]()

---

## 3. Configuration Paths, Lock Directories, and Atomic Filesystem Helpers

### Paths and locks

The visible MCP CLI path helper resolves the global settings document to `get_agent_dir().join("settings.json")`. Its locked mutation path separately constructs `FileSettingsStorage` with the current directory and agent directory, then calls `with_lock` for `SettingsScope::Global`. The storage implementation is not included in the supplied contents, so this page cannot state the exact global/project filenames used by that backend, lock-directory layout, stale-lock policy, or atomic replacement procedure. [crates/pa-cli/src/mcp_command.rs:77-79](), [crates/pa-cli/src/mcp_command.rs:93-103]()

Sources: [crates/pa-cli/src/mcp_command.rs:77-103]()

### Filesystem synchronization helpers

`crates/pa-core/src/platform/fs.rs` provides three synchronization helpers. `sync_file(path)` opens an existing file and calls `sync_all()`; on Windows it opens the file for writing as well as reading. On Unix, `sync_directory(path)` opens and synchronizes the directory, while non-Unix builds use a no-op implementation. [crates/pa-core/src/platform/fs.rs:7-34]()

On Unix, `fsync(file)` calls `nix::unistd::fsync` on the file descriptor. On non-Unix platforms it calls `sync_data()`. The module describes these helpers as plain-fsync durability support for append-only row writes; it does not establish that settings-file writes use these functions. [crates/pa-core/src/platform/fs.rs:1-1](), [crates/pa-core/src/platform/fs.rs:36-54]()

Sources: [crates/pa-core/src/platform/fs.rs:1-54]()

---

## 4. Authentication Storage Locations

The MCP CLI removes non-built-in server credentials from `auth.json` under the auth storage lock. It constructs `FileAuthStorageBackend` with `get_agent_dir().join("auth.json")`, parses the current document while holding `with_lock`, and removes the key `mcp:<name>` when present. Built-in MCP catalog names are skipped by this credential-removal helper. [crates/pa-cli/src/mcp_command.rs:14-15](), [crates/pa-cli/src/mcp_command.rs:173-192]()

This excerpt shows the MCP credential cleanup path, not the complete auth schema or all provider credential locations. The implementation of `FileAuthStorageBackend` is not included in the supplied contents, so its lock mechanics and write durability are not described here. [crates/pa-cli/src/mcp_command.rs:173-192]()

Sources: [crates/pa-cli/src/mcp_command.rs:14-15](), [crates/pa-cli/src/mcp_command.rs:173-192]()

---

## 5. Bridging Natural Language Space to Code Entities

### Settings concepts mapped to code entities

```mermaid
flowchart LR
    subgraph N["Natural language space"]
        N1["Global and project settings"]
        N2["Typed configuration values"]
        N3["Temporary command-line overrides"]
        N4["MCP server configuration"]
    end
    subgraph C["Code entity space"]
        C1["SettingsManager::from_storage"]
        C2["SettingsScope::Global and SettingsScope::Project"]
        C3["deep_merge"]
        C4["SettingsManager::apply_overrides"]
        C5["McpServerConfig"]
        C6["mutate_global_settings"]
    end
    N1 --> C1
    N1 --> C2
    N1 --> C3
    N2 --> C5
    N3 --> C4
    N4 --> C5
    N4 --> C6
```

Sources: [crates/pa-core/src/settings/manager.rs:42-61](), [crates/pa-core/src/settings/manager.rs:154-158](), [crates/pa-cli/src/mcp_command.rs:38-61](), [crates/pa-cli/src/mcp_command.rs:88-125]()

### Files and durability mapped to code entities

```mermaid
flowchart LR
    subgraph N["Natural language space"]
        N1["Global settings document"]
        N2["MCP server entries"]
        N3["MCP credential removal"]
        N4["File and directory synchronization"]
    end
    subgraph C["Code entity space"]
        C1["settings_path()"]
        C2["get_global_mcp_servers()"]
        C3["set_global_mcp_server()"]
        C4["drop_server_credentials()"]
        C5["FileAuthStorageBackend::new"]
        C6["sync_file()"]
        C7["sync_directory()"]
        C8["fsync()"]
    end
    N1 --> C1
    N2 --> C2
    N2 --> C3
    N3 --> C4
    C4 --> C5
    N4 --> C6
    N4 --> C7
    N4 --> C8
```

Sources: [crates/pa-cli/src/mcp_command.rs:77-79](), [crates/pa-cli/src/mcp_command.rs:127-156](), [crates/pa-cli/src/mcp_command.rs:173-192](), [crates/pa-core/src/platform/fs.rs:7-54]()

---

# Page: Update and Migration Flow

# Update and Migration Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/src/client_update.rs](crates/pa-cli/src/client_update.rs)
- [crates/pa-cli/src/command_registry.rs](crates/pa-cli/src/command_registry.rs)
- [crates/pa-cli/src/config.rs](crates/pa-cli/src/config.rs)
- [crates/pa-cli/src/daemon_discovery/kill.rs](crates/pa-cli/src/daemon_discovery/kill.rs)
- [crates/pa-cli/src/daemon_discovery/mod.rs](crates/pa-cli/src/daemon_discovery/mod.rs)
- [crates/pa-cli/src/daemon_discovery/stop.rs](crates/pa-cli/src/daemon_discovery/stop.rs)
- [crates/pa-cli/src/installer_update.rs](crates/pa-cli/src/installer_update.rs)
- [crates/pa-cli/src/interactive_mode/daemon.rs](crates/pa-cli/src/interactive_mode/daemon.rs)
- [crates/pa-cli/src/lib.rs](crates/pa-cli/src/lib.rs)
- [crates/pa-cli/src/main.rs](crates/pa-cli/src/main.rs)
- [crates/pa-cli/src/public_command.rs](crates/pa-cli/src/public_command.rs)
- [crates/pa-cli/src/update_flow/successor.rs](crates/pa-cli/src/update_flow/successor.rs)
- [crates/pa-cli/src/update_flow/update_command.rs](crates/pa-cli/src/update_flow/update_command.rs)
- [crates/pa-cli/tests/daemon_discovery_e2e.rs](crates/pa-cli/tests/daemon_discovery_e2e.rs)
- [crates/pa-cli/tests/installer_update_e2e.rs](crates/pa-cli/tests/installer_update_e2e.rs)
- [crates/pa-core/src/packages/mod.rs](crates/pa-core/src/packages/mod.rs)
- [crates/pa-core/src/packages/tests.rs](crates/pa-core/src/packages/tests.rs)
- [crates/pa-core/src/platform/shell.rs](crates/pa-core/src/platform/shell.rs)
- [crates/pa-core/src/update/homebrew.rs](crates/pa-core/src/update/homebrew.rs)
- [crates/pa-core/src/update/installer.rs](crates/pa-core/src/update/installer.rs)
- [crates/pa-core/src/update/mod.rs](crates/pa-core/src/update/mod.rs)
- [crates/pa-daemon/src/rpc/session.rs](crates/pa-daemon/src/rpc/session.rs)
- [crates/pa-daemon/src/supervisor/launch_budget.rs](crates/pa-daemon/src/supervisor/launch_budget.rs)
- [crates/pa-daemon/src/ts_era.rs](crates/pa-daemon/src/ts_era.rs)
- [crates/pa-daemon/src/update_restore.rs](crates/pa-daemon/src/update_restore.rs)
- [crates/pa-daemon/src/worker/config.rs](crates/pa-daemon/src/worker/config.rs)
- [crates/pa-daemon/src/worker/env.rs](crates/pa-daemon/src/worker/env.rs)
- [crates/pa-models/src/bundled.rs](crates/pa-models/src/bundled.rs)

</details>



## Purpose and Scope

This page describes the update paths evidenced in the supplied code: the installer-takeover funnel used by `prime-agent update` and TUI `/update`, channel selection, the separate staged-update coordinator, Homebrew refusal, and update-related daemon startup behavior. The supplied excerpts identify legacy TypeScript-to-Rust migration as part of the installer contract, but do not include the legacy migration implementation or evidence document contents; those details are therefore not inferred here. [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-cli/src/installer_update.rs:1-10]() [crates/pa-cli/src/update_flow/update_command.rs:1-4]()

Sources: `crates/pa-core/src/update/installer.rs`, `crates/pa-cli/src/installer_update.rs`, `crates/pa-cli/src/update_flow/update_command.rs`

---

## 1. Installer-Takeover Update Funnel

The installer-takeover path delegates installation decisions to the installer script. The CLI and TUI fetch and execute that script; the script owns resolving and downloading the latest build, removing the TypeScript version, publishing the payload, and preserving `~/.prime/agent`. The module comment describes this as a shared contract so the CLI and TUI surfaces do not implement separate install or uninstall logic. [crates/pa-core/src/update/installer.rs:1-12]()

The CLI entry point is `installer_update::run`. It resolves the requested installer channel, prints the URL that the funnel will actually use, then calls `installer::run_installer` with inherited output. On success it reports the installed version when available and asks the user to restart `prime-agent` to run the new build. An explicitly supplied channel is saved after successful installation. [crates/pa-cli/src/installer_update.rs:84]() [crates/pa-cli/src/installer_update.rs:141-169]()

The TUI implementation is `ClientUpdate::run_update`. It first applies the Homebrew check described below. For installer-managed installations it starts a child `prime-agent update` process with `PRIME_AGENT_INTERACTIVE_SELF_UPDATE=1` and captures output so installer progress does not write into the active TUI frame. Otherwise it invokes the shared installer funnel with captured output. [crates/pa-cli/src/client_update.rs:11-16]() [crates/pa-cli/src/client_update.rs:41-79]()

### Installer sources and environment

`installer_script_url` chooses the official stable installer endpoint or the beta installer under the configured download base. `PRIME_AGENT_RUST_INSTALLER_URL` overrides either URL, including for tests and pinned installs. The download base can be overridden with `PRIME_AGENT_DOWNLOAD_BASE_URL`; otherwise it uses the default bucket URL. [crates/pa-core/src/update/installer.rs:22-44]() [crates/pa-core/src/update/installer.rs:66-95]()

| Setting | Role |
|---|---|
| `PRIME_AGENT_RUST_PREFIX` | Installer prefix used by `install_prefix`; if unset, the function checks the running installer prefix and then defaults to `~/.local`. [crates/pa-core/src/update/installer.rs:22-24]() [crates/pa-core/src/update/installer.rs:97-112]() |
| `PRIME_AGENT_RUST_INSTALLER_URL` | Installer-script URL override. [crates/pa-core/src/update/installer.rs:25-27]() [crates/pa-core/src/update/installer.rs:66-85]() |
| `PRIME_AGENT_RELEASE_CHANNEL` | Installer release-channel knob, documented as `stable` or `beta`. [crates/pa-core/src/update/installer.rs:28-30]() |
| `PRIME_AGENT_DOWNLOAD_BASE_URL` | Download-base override for channel manifests and release archives. [crates/pa-core/src/update/installer.rs:31-36]() [crates/pa-core/src/update/installer.rs:87-95]() |

**Diagram: Installer funnel — user-facing update commands mapped to code entities**

```mermaid
flowchart LR
  User["prime-agent update or TUI /update"] --> CLI["installer_update::run"]
  User --> TUI["ClientUpdate::run_update"]
  CLI --> Channel["requested_installer_channel"]
  TUI --> Channel
  Channel --> URL["installer::installer_script_url"]
  URL --> Installer["installer::run_installer"]
  Installer --> Script["official install.sh or install-beta.sh"]
  Script --> Payload["Rust build installed"]
  Script --> SharedData["~/.prime/agent preserved"]
```

Sources: `crates/pa-cli/src/installer_update.rs`, `crates/pa-cli/src/client_update.rs`, `crates/pa-core/src/update/installer.rs`

### Installer-takeover verification

The Unix end-to-end test runs the real `prime-agent` binary with a sandboxed home and install prefix. It serves a mock installer through the URL override, checks that the success output names the installed build and requests a restart, and verifies that a session file under the sandbox’s `.prime/agent` remains byte-identical. The test also defines a failing installer fixture, but the supplied excerpt does not show the associated assertions. [crates/pa-cli/tests/installer_update_e2e.rs:12-16]() [crates/pa-cli/tests/installer_update_e2e.rs:27-39]() [crates/pa-cli/tests/installer_update_e2e.rs:87-128]() [crates/pa-cli/tests/installer_update_e2e.rs:159-176]()

**Diagram: Update contract and its end-to-end preservation check**

```mermaid
sequenceDiagram
  participant Test as "installer_update_e2e"
  participant CLI as "prime-agent update"
  participant Fetch as "PRIME_AGENT_RUST_INSTALLER_URL"
  participant Script as "mock installer"
  participant Data as "sandbox .prime/agent session"

  Test->>CLI: "Run with sandbox HOME and prefix"
  CLI->>Fetch: "Fetch installer script"
  Fetch-->>CLI: "Return mock installer"
  CLI->>Script: "Execute installer"
  Script-->>CLI: "Install stamped launcher"
  CLI-->>Test: "Report installed version and restart"
  Test->>Data: "Compare session bytes"
```

Sources: `crates/pa-cli/tests/installer_update_e2e.rs`, `crates/pa-cli/src/installer_update.rs`

---

## 2. Update Channels: Stable vs Nightly

The CLI represents channels with `UpdateChannel`. `resolve_channel` selects the explicit flag first, then the saved `updateChannel` setting, then the installed channel marker, and finally the running version’s inferred channel. The installer-facing name maps `Stable` to `stable` and `Nightly` to `beta`. [crates/pa-cli/src/installer_update.rs:12-16]() [crates/pa-cli/src/installer_update.rs:31-66]()

`update_channel` supplies the saved setting, installed marker, and current version to that resolution function. `requested_installer_channel` exposes the resulting installer name to the TUI caller as well as the CLI. [crates/pa-cli/src/installer_update.rs:68-82]() [crates/pa-cli/src/client_update.rs:69-72]()

| Precedence | Input | Resolution behavior |
|---|---|---|
| 1 | Explicit channel flag | Used when present. [crates/pa-cli/src/installer_update.rs:54-66]() |
| 2 | Saved setting | Read through `SettingsManager::get_update_channel`. [crates/pa-cli/src/installer_update.rs:31-41]() |
| 3 | Installed marker | `stable` maps to Stable; other marker values map to Nightly. [crates/pa-cli/src/installer_update.rs:51-66]() |
| 4 | Running version | Passed to `resolve_update_channel` as the fallback. [crates/pa-cli/src/installer_update.rs:51-66]() |

**Diagram: Channel precedence and code mapping**

```mermaid
flowchart TD
  Start["update_channel(flag)"] --> Flag["resolve_channel"]
  Flag --> Explicit["Explicit UpdateChannel flag"]
  Flag --> Saved["saved_channel via SettingsManager"]
  Flag --> Marker["installer::installed_channel"]
  Flag --> Version["crate::config::version"]
  Explicit --> Resolve["resolve_channel(flag, saved, marker, running)"]
  Saved --> Resolve
  Marker --> Resolve
  Version --> Resolve
  Resolve --> Stable["UpdateChannel::Stable maps to stable"]
  Resolve --> Nightly["UpdateChannel::Nightly maps to beta"]
  Stable --> URL["installer_script_url"]
  Nightly --> URL
```

Sources: `crates/pa-cli/src/installer_update.rs`, `crates/pa-core/src/update/installer.rs`

---

## 3. Check, Download, Staging, and Rollback Paths

There are two update mechanisms in the supplied code and they should not be conflated:

- The installer-takeover funnel fetches and runs the channel installer. Its stated contract is to let that script own the full installation move. [crates/pa-core/src/update/installer.rs:1-12]()
- The staged update coordinator in `update_flow::run_update_command` plans an update, downloads and verifies an archive, stages and probes a candidate, then hands control to a coordinator. Its options include `--check`-adjacent channel selection, rollback, force, and direct archive installation, but the supplied excerpt does not show the CLI command wiring for those options. [crates/pa-cli/src/update_flow/update_command.rs:25-44]()

For a planned release, the staged flow writes `Planning`, obtains a plan, writes `Downloading`, and downloads the archive with a SHA-256 value and a timeout/attempt budget. A failed download is reported with context stating that the installed version was kept. It then writes `Staged`, stages the archive, removes the temporary archive, and validates the candidate by probing its `prime-agent` binary and expected version. [crates/pa-cli/src/update_flow/update_command.rs:70-88]() [crates/pa-cli/src/update_flow/update_command.rs:89-127]()

Direct installs stage a local archive or payload directory and validate the candidate. Rollback is represented as a plan whose coordinator executable is the already-present previous release; the code marks it staged without downloading or staging a new archive. [crates/pa-cli/src/update_flow/update_command.rs:25-36]() [crates/pa-cli/src/update_flow/update_command.rs:129-149]()

The supplied excerpt establishes that the installer-takeover command has a `--check` mode and that it is read-only, but does not include the implementation of `run_check`; no specific manifest comparison or output format is asserted here. [crates/pa-cli/src/installer_update.rs:21-28]() [crates/pa-cli/src/installer_update.rs:84-95]() [crates/pa-cli/src/installer_update.rs:131-139]()

**Diagram: Staged update state progression**

```mermaid
flowchart LR
  Acquire["acquire update intent"] --> Planning["UpdateState::Planning"]
  Planning --> Plan["plan or plan_direct"]
  Plan --> Downloading["UpdateState::Downloading"]
  Downloading --> Archive["download_archive with digest and budget"]
  Archive --> Staged["UpdateState::Staged"]
  Staged --> Extract["stage_archive"]
  Extract --> Validate["validate_candidate"]
  Plan --> Direct["UpdatePlan::Direct"]
  Direct --> DirectStaged["UpdateState::Staged"]
  Plan --> Rollback["UpdatePlan::Rollback"]
  Rollback --> RollbackStaged["Previous release already on disk"]
```

Sources: `crates/pa-cli/src/update_flow/update_command.rs`

---

## 4. Homebrew Refusal

The CLI checks whether the running executable is Homebrew-managed before entering the installer funnel, except in `--check` mode. When a managed installation is detected, it prints the package-manager upgrade instruction and returns exit code `75`, indicating that self-update was not attempted. The refusal path can record `UpdateHomebrewRefusal` telemetry when telemetry is enabled; telemetry setup or shutdown does not change the refusal instruction or exit code. [crates/pa-cli/src/installer_update.rs:18-19]() [crates/pa-cli/src/installer_update.rs:84-130]()

The TUI update path performs the same `homebrew::managed_kind` check. If managed, it returns the upgrade instruction instead of starting an update. When telemetry is enabled it tracks the refusal and drains the client asynchronously. [crates/pa-cli/src/client_update.rs:14-40]()

**Diagram: Homebrew refusal at the CLI and TUI update boundaries**

```mermaid
flowchart TD
  CLI["installer_update::run"] --> CheckFlag{"options.check"}
  CheckFlag -->|"yes"| ReadOnly["Run read-only check"]
  CheckFlag -->|"no"| DetectCLI["homebrew::managed_kind"]
  DetectCLI -->|"managed"| Instruction["Print upgrade_instruction"]
  Instruction --> TelemetryCLI["Optionally track UpdateHomebrewRefusal"]
  TelemetryCLI --> Exit75["Return exit code 75"]
  DetectCLI -->|"not managed"| Funnel["installer::run_installer"]
  TUI["ClientUpdate::run_update"] --> DetectTUI["homebrew::managed_kind"]
  DetectTUI -->|"managed"| TUIInstruction["Return upgrade_instruction"]
  DetectTUI -->|"not managed"| TUIUpdate["Run child update or installer funnel"]
```

Sources: `crates/pa-cli/src/installer_update.rs`, `crates/pa-cli/src/client_update.rs`

---

## 5. Supervisor Restart and Daemon Compatibility

The supplied update-flow excerpts show the CLI launching a detached coordinator and tailing a status file, but do not include the coordinator hand-off, daemon `PrepareUpdateRestart` handler, or supervisor update-restart implementation. Consequently, this section limits itself to the supervisor lifecycle behavior visible in the provided code.

When an interactive client ensures a daemon is running, it connects and checks the daemon hello’s protocol version and schema ID. A compatible daemon is reused. An incompatible daemon is queried for sessions; if the query fails or any session is active, replacement is refused. Otherwise the client requests shutdown, waits for the socket to stop accepting connections, and proceeds to spawn a supervisor. The startup path polls for a compatible daemon until its 30-second budget expires. [crates/pa-cli/src/interactive_mode/daemon.rs:22-48]() [crates/pa-cli/src/interactive_mode/daemon.rs:50-108]() [crates/pa-cli/src/interactive_mode/daemon.rs:110-165]()

The update successor helper provides a separate visible seam for spawning a successor supervisor. It starts the selected executable in daemon mode on the existing socket, optionally passes a roster path through `UPDATE_ROSTER_ENV`, and waits for a `daemon_hello` to obtain process identity fields. The helper can also wait for the predecessor process to exit, using process liveness and start identity checks. [crates/pa-cli/src/update_flow/successor.rs:1-10]() [crates/pa-cli/src/update_flow/successor.rs:16-38]() [crates/pa-cli/src/update_flow/successor.rs:40-92]() [crates/pa-cli/src/update_flow/successor.rs:94-124]()

**Diagram: Successor process mapped to code entities**

```mermaid
sequenceDiagram
  participant Driver as "update_flow coordinator"
  participant Spawn as "successor::spawn_supervisor"
  participant New as "successor daemon process"
  participant Client as "DaemonClient::connect"
  participant Hello as "daemon_hello"

  Driver->>Spawn: "Pass exe, socket_path, roster_path, cwd"
  Spawn->>New: "Start --mode daemon --daemon-socket"
  opt "roster_path is Some"
    Spawn->>New: "Set UPDATE_ROSTER_ENV"
  end
  Driver->>Client: "successor::wait_for_hello"
  Client->>Hello: "Connect and read hello"
  Hello-->>Driver: "identity_from_hello"
```

Sources: `crates/pa-cli/src/update_flow/successor.rs`

### Daemon compatibility during ordinary startup

`ensure_daemon_running` is a compatibility gate used by interactive startup, rather than the update coordinator itself. It compares both `DAEMON_PROTOCOL_VERSION` and `DAEMON_SCHEMA_ID`; a stale daemon that cannot be safely replaced because it appears busy produces an error directing the user to `prime-agent shutdown --force`. [crates/pa-cli/src/interactive_mode/daemon.rs:30-48]() [crates/pa-cli/src/interactive_mode/daemon.rs:110-139]()

Sources: `crates/pa-cli/src/interactive_mode/daemon.rs`

---

## 6. Legacy TypeScript-Era Migration and Evidence

The installer-takeover module documents the migration contract: the installer script uninstalls the TypeScript version, installs the Rust build, and does not modify `~/.prime/agent`, where sessions and configuration are shared. The CLI module describes the same TypeScript-to-Rust migration path and keeps install/uninstall decisions in the installer script. [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-cli/src/installer_update.rs:1-10]()

The supplied end-to-end test provides executable evidence for the data-preservation portion of this contract. It creates a sandbox session file, runs the real binary with a mock installer, checks the reported version and restart message, and asserts that the session bytes are unchanged. [crates/pa-cli/tests/installer_update_e2e.rs:12-16]() [crates/pa-cli/tests/installer_update_e2e.rs:87-128]() [crates/pa-cli/tests/installer_update_e2e.rs:159-176]()

The requested `legacy-upgrade-evidence` documentation and the legacy restart implementation were not included in the supplied file contents. Their specific migration steps, evidence cases, and line-level references cannot be established from the available excerpts.

**Diagram: Migration contract and the evidence available in the supplied test**

```mermaid
flowchart LR
  Legacy["TypeScript-era installation"] --> Installer["installer script owns migration"]
  Installer --> Rust["Rust build installed"]
  Installer --> Preserve["~/.prime/agent left untouched"]
  Test["installer_update_e2e sandbox"] --> Mock["Mock installer via URL override"]
  Mock --> Version["Stamped launcher version reported"]
  Mock --> Session["Session file checked byte-identical"]
```

Sources: `crates/pa-core/src/update/installer.rs`, `crates/pa-cli/src/installer_update.rs`, `crates/pa-cli/tests/installer_update_e2e.rs`

---

## 7. Code Map

| Concern | Primary code entity | Responsibility |
|---|---|---|
| CLI installer update | `installer_update::run` | Homebrew refusal, read-only check routing, installer invocation, success reporting, and channel persistence. [crates/pa-cli/src/installer_update.rs:84-170]() |
| TUI update command | `ClientUpdate::run_update` | Runs the update without writing installer progress into the live TUI frame; shares Homebrew detection and channel selection. [crates/pa-cli/src/client_update.rs:1-10]() [crates/pa-cli/src/client_update.rs:14-79]() |
| Installer URL and prefix | `installer_script_url`, `download_base_url`, `install_prefix` | Resolves installer source, download base, and installation prefix. [crates/pa-core/src/update/installer.rs:66-112]() |
| Channel selection | `resolve_channel`, `update_channel` | Applies flag, saved setting, installed marker, and running-version precedence. [crates/pa-cli/src/installer_update.rs:31-82]() |
| Staged update driver | `run_update_command` | Acquires update intent, plans and stages a candidate or rollback, and advances status. [crates/pa-cli/src/update_flow/update_command.rs:38-44]() [crates/pa-cli/src/update_flow/update_command.rs:55-149]() |
| Successor supervisor | `spawn_supervisor`, `wait_for_hello` | Starts the successor daemon and observes its hello identity. [crates/pa-cli/src/update_flow/successor.rs:40-92]() |
| Installer preservation test | `update_runs_the_downloaded_installer_and_preserves_the_session_store` | Tests the installer URL override, reported version, and session preservation. [crates/pa-cli/tests/installer_update_e2e.rs:159-176]() |

Sources: `crates/pa-cli/src/installer_update.rs`, `crates/pa-cli/src/client_update.rs`, `crates/pa-core/src/update/installer.rs`, `crates/pa-cli/src/update_flow/update_command.rs`, `crates/pa-cli/src/update_flow/successor.rs`, `crates/pa-cli/tests/installer_update_e2e.rs`

---

# Page: Platform Abstractions and Telemetry

# Platform Abstractions and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/daily-stats.yml](.github/workflows/daily-stats.yml)
- [crates/pa-cli/src/interactive_mode/telemetry.rs](crates/pa-cli/src/interactive_mode/telemetry.rs)
- [crates/pa-core/src/agent_traces.rs](crates/pa-core/src/agent_traces.rs)
- [crates/pa-core/src/agent_traces/continuous.rs](crates/pa-core/src/agent_traces/continuous.rs)
- [crates/pa-core/src/agent_traces/continuous/tests.rs](crates/pa-core/src/agent_traces/continuous/tests.rs)
- [crates/pa-core/src/agent_traces/tests.rs](crates/pa-core/src/agent_traces/tests.rs)
- [crates/pa-core/src/agent_traces/upload.rs](crates/pa-core/src/agent_traces/upload.rs)
- [crates/pa-core/src/kernel/manager/startup.rs](crates/pa-core/src/kernel/manager/startup.rs)
- [crates/pa-core/src/platform/lock_dir.rs](crates/pa-core/src/platform/lock_dir.rs)
- [crates/pa-core/src/platform/mod.rs](crates/pa-core/src/platform/mod.rs)
- [crates/pa-core/src/platform/process.rs](crates/pa-core/src/platform/process.rs)
- [crates/pa-core/tests/fixtures/protocol_caps_kernel.py](crates/pa-core/tests/fixtures/protocol_caps_kernel.py)
- [crates/pa-core/tests/kernel_protocol_frame_caps.rs](crates/pa-core/tests/kernel_protocol_frame_caps.rs)
- [crates/pa-daemon/src/boot_reap.rs](crates/pa-daemon/src/boot_reap.rs)
- [crates/pa-daemon/src/compaction_supervision.rs](crates/pa-daemon/src/compaction_supervision.rs)
- [crates/pa-telemetry/src/catalog.rs](crates/pa-telemetry/src/catalog.rs)
- [crates/pa-telemetry/src/events.rs](crates/pa-telemetry/src/events.rs)
- [crates/pa-telemetry/src/lib.rs](crates/pa-telemetry/src/lib.rs)
- [crates/pa-tui/src/session_ui/apply.rs](crates/pa-tui/src/session_ui/apply.rs)
- [crates/pa-tui/src/snapshot/tool_fold.rs](crates/pa-tui/src/snapshot/tool_fold.rs)
- [crates/pa-tui/src/tool_card/bash.rs](crates/pa-tui/src/tool_card/bash.rs)
- [crates/pa-tui/src/tool_card/generic.rs](crates/pa-tui/src/tool_card/generic.rs)
- [docs/daily-stats.md](docs/daily-stats.md)
- [scripts/daily_stats.py](scripts/daily_stats.py)
- [scripts/test_daily_stats.py](scripts/test_daily_stats.py)

</details>



## Purpose and scope

This page describes cross-platform process and transport boundaries, file-limit handling, agent trace uploads, product telemetry, installation identity, and daily aggregate reporting. The platform layer keeps OS-specific behavior behind shared interfaces; the telemetry layer constrains event properties and supports both runtime events and a scheduled reporting workflow. [crates/pa-core/src/platform/mod.rs:1-24]() [crates/pa-telemetry/src/catalog.rs:1-18]() [scripts/daily_stats.py:1-16]()

Sources: `crates/pa-core/src/platform/mod.rs`, `crates/pa-telemetry/src/catalog.rs`, `scripts/daily_stats.py`

---

## 1. Platform Abstractions: Process Handling, Named Pipes, and File Limits

### 1.1 Process Identification and Control

The `pa-core::platform` module is the platform boundary for process, filesystem, permissions, shell, and lock-directory behavior. Its module documentation states that OS-specific behavior is isolated behind cfg-gated modules so session-engine call sites do not need their own `cfg` branches. [crates/pa-core/src/platform/mod.rs:1-24]()

`crates/pa-core/src/platform/process.rs` provides process-control functions and reports some outcomes conservatively: operations that cannot prove success return false. [crates/pa-core/src/platform/process.rs:1-4]()

| Concern | Entity | Behavior |
|---|---|---|
| User identity | `current_user_id()` | On Unix, returns the real user ID through `nix::unistd::Uid::current()`. [crates/pa-core/src/platform/process.rs:8-13]() |
| Child process grouping | `set_new_process_group()` | On Unix, starts the child in a new process group. On Windows, sets new-process-group, detached-process, and no-window creation flags. The fallback for other platforms does nothing. [crates/pa-core/src/platform/process.rs:24-30]() [crates/pa-core/src/platform/process.rs:51-71]() |
| Terminal isolation | `set_new_session()` | On Unix, installs a pre-exec hook that calls `setsid`, so the child has no controlling terminal. [crates/pa-core/src/platform/process.rs:32-49]() |
| Windows console suppression | `set_no_window()` | Applies `CREATE_NO_WINDOW` on Windows; the non-Windows implementation is a no-op. The code warns that `set_new_process_group` and `set_no_window` must not both be applied because their creation flags replace one another. [crates/pa-core/src/platform/process.rs:73-87]() |
| Open-file limit | `raise_open_file_limit()` | On Unix, reads `RLIMIT_NOFILE` and raises the soft limit to the hard limit where possible. On macOS, caps the target at `kern.maxfilesperproc`. Non-Unix platforms return `Ok(None)`. [crates/pa-core/src/platform/process.rs:89-143]() |
| Single-process signalling | `kill_pid()` | On Unix, rejects non-positive PIDs and returns true only when the requested signal is delivered. `Signal` supports `Term` and `Kill`. [crates/pa-core/src/platform/process.rs:15-22]() [crates/pa-core/src/platform/process.rs:145-158]() |
| Process-group probing | `process_group_exists()` | On Unix, probes group existence without signalling it; invalid small group IDs return false, and an `ESRCH` result means the group does not exist. Non-Unix platforms return false. [crates/pa-core/src/platform/process.rs:160-188]() |

The platform module re-exports process helpers, filesystem and lock operations, permissions, shell configuration, and `pa_telemetry::rename_onto`. [crates/pa-core/src/platform/mod.rs:5-24]()

Sources: `crates/pa-core/src/platform/mod.rs`, `crates/pa-core/src/platform/process.rs`

### 1.2 Windows Named Pipes and Transport Abstractions

The transport and named-pipe details in this subsection are represented by the `pa-types` transport interfaces and daemon endpoint paths. The supplied code excerpts do not include those implementations, so this section records the code entities and behavior described by their existing interface and endpoint references.

- `TransportStream` is the stream abstraction; `TransportListener` is the listener abstraction. The existing transport references identify Unix listener/stream implementations and Windows named-pipe transport. [crates/pa-types/src/platform/transport.rs:16-54]()
- Windows daemon and worker endpoints use names in the `\\.\pipe\` namespace; the daemon path and worker-pipe naming logic are in `crates/pa-daemon/src/platform/paths.rs`. [crates/pa-daemon/src/platform/paths.rs:50-76]()
- The existing transport references describe handling long Unix socket paths through `UnixSocketAddress`, including Linux directory-descriptor anchoring. [crates/pa-types/src/platform/transport.rs:109-140]()

These interfaces provide a platform-specific transport surface for daemon and client communication while keeping callers directed at the shared transport types. [crates/pa-types/src/platform/transport.rs:16-54]()

Sources: `crates/pa-types/src/platform/transport.rs`, `crates/pa-daemon/src/platform/paths.rs`

### 1.3 Cross-Process Directory Locking (`pa-core::platform::lock_dir`)

`pa-core::platform` exposes `lock_exclusive`, `try_lock_exclusive`, `unlock_file`, and `LockDir` from `lock_dir`. [crates/pa-core/src/platform/mod.rs:12-14]() The lock implementation is in `crates/pa-core/src/platform/lock_dir.rs`; its detailed internals are not included in the supplied file contents.

Sources: `crates/pa-core/src/platform/mod.rs`, `crates/pa-core/src/platform/lock_dir.rs`

---

## 2. Agent Trace Upload and Continuous Telemetry (`pa-core::agent_traces`)

The `pa-core::agent_traces` implementation is organized across `agent_traces.rs`, `agent_traces/continuous.rs`, and `agent_traces/upload.rs`. Those files are identified as part of this code cluster, but their contents were not included in the supplied excerpts; implementation details such as buffering, retry policy, persistence, and upload endpoints cannot be established from the available material.

Sources: `crates/pa-core/src/agent_traces.rs`, `crates/pa-core/src/agent_traces/continuous.rs`, `crates/pa-core/src/agent_traces/upload.rs`

---

## 3. Telemetry Catalog, Events, and Installation ID (`pa-telemetry`)

### 3.1 Telemetry Event Catalog (`crates/pa-telemetry/src/catalog.rs`)

The catalog declares schema version `2` and describes event names and property rules. Its privacy boundary is explicit: properties are normalized before a batch reaches a sink, unknown keys are dropped, values are bounded or normalized according to their rules, and event properties are restricted to primitive values (with a documented `phase_timings` primitive-map exception). The catalog documentation also states that prompts, tool text, and provider text must not be carried as properties. [crates/pa-telemetry/src/catalog.rs:1-26]()

`PropKind` defines the supported property categories: enums, numbers, costs, booleans, UUIDs, version strings, bounded strings, and primitive maps. [crates/pa-telemetry/src/catalog.rs:31-59]() `PropertyRule` pairs a kind with a `required` flag, while `EventRule` names an event and records its property rules and schema introduction version. [crates/pa-telemetry/src/catalog.rs:150-169]()

`PropKind::normalize` validates and transforms values: enum values outside their vocabulary fall back to the declared fallback; numeric and cost values are checked and capped; bounded strings are truncated to their configured limits; UUIDs are shape-checked; and primitive maps must contain primitive values. [crates/pa-telemetry/src/catalog.rs:61-147]()

| Catalog entity | Role |
|---|---|
| `SCHEMA_VERSION` | Version stamped on events; the catalog notes that additive property changes do not bump it. [crates/pa-telemetry/src/catalog.rs:24-27]() |
| `PropKind` | Describes an allowed property value shape and its constraints. [crates/pa-telemetry/src/catalog.rs:31-59]() |
| `PropertyRule` | Associates a `PropKind` with whether the property is required. [crates/pa-telemetry/src/catalog.rs:150-158]() |
| `EventRule` | Stores an event’s stable name, property rules, and schema-entry version. [crates/pa-telemetry/src/catalog.rs:160-169]() |
| `sanitize` | Catalog normalization boundary described in the module documentation. [crates/pa-telemetry/src/catalog.rs:12-18]() |

Sources: `crates/pa-telemetry/src/catalog.rs`

### 3.2 Typed Events and Builders (`crates/pa-telemetry/src/events.rs`)

The typed event builders are in `crates/pa-telemetry/src/events.rs`. The file is identified in the supplied file list, but its contents were not included, so specific builder types and methods cannot be verified here. The catalog itself provides the event and property validation model that instrumentation must follow. [crates/pa-telemetry/src/catalog.rs:1-18]()

Sources: `crates/pa-telemetry/src/events.rs`, `crates/pa-telemetry/src/catalog.rs`

### 3.3 Installation Identity (`pa-telemetry::install_id`)

The installation-ID implementation is identified as `crates/pa-telemetry/src/install_id.rs`, but its contents were not included in the supplied excerpts. The supplied daily-stats documentation does establish that its active-user metric counts anonymous installations that emitted `agent run completed`, rather than verified people. [docs/daily-stats.md:18-22]()

Sources: `crates/pa-telemetry/src/install_id.rs`, `docs/daily-stats.md`

### 3.4 Telemetry Client and Sink

The interactive CLI telemetry adapter uses `pa_telemetry::TelemetryClient`. `CliInteractionTelemetry::client()` creates settings, checks whether telemetry is disabled, and builds a client through `pa_core::session_engine::telemetry::build_client`; it returns no client when telemetry is opted out. [crates/pa-cli/src/interactive_mode/telemetry.rs:41-55]()

The adapter accumulates interaction counters only while telemetry is enabled, so activity during opt-out is not sent later if telemetry is re-enabled. [crates/pa-cli/src/interactive_mode/telemetry.rs:57-74]() Its implementation of `pa_tui::interactive::InteractionTelemetry` maps selected interactions to counter keys such as `tui_bash_shortcut_count`, `tui_scroll_count`, and `tui_selection_count`. [crates/pa-cli/src/interactive_mode/telemetry.rs:76-109]() [crates/pa-cli/src/interactive_mode/telemetry.rs:112-119]() [crates/pa-cli/src/interactive_mode/telemetry.rs:180-192]()

The `ipython_bash_rendered` callback is a standalone event path: when a client is available, it builds base properties for the `interactive` surface, adds line and count properties, tracks `tui ipython bash rendered`, and shuts down the one-shot client. [crates/pa-cli/src/interactive_mode/telemetry.rs:156-173]()

The TUI event pump reports first-use adoption events asynchronously. For example, `track_scroll`, `track_selection`, and `track_click` emit at most once per run and spawn telemetry work without blocking the interaction path. [crates/pa-tui/src/session_ui/apply.rs:109-148]()

Sources: `crates/pa-cli/src/interactive_mode/telemetry.rs`, `crates/pa-tui/src/session_ui/apply.rs`

---

## 4. Daily Statistics Reporting and Workflow

The daily reporting workflow runs on a schedule at 09:00 in `America/Los_Angeles`, and can also be started manually. It selects a completed UTC reporting day, defaulting to yesterday; the script rejects dates that are not completed days or fall outside the most recent 60 days. [`.github/workflows/daily-stats.yml:1-15`]() [scripts/daily_stats.py:23-28]()

The query in `build_query(day)` requests six series for `agent run completed`: DAU, WAU, MAU, token usage, completed runs, and successful runs. It sums `total_tokens` for token usage and filters the success series to `outcome=success`; it also filters test accounts and excludes version `0.0.0-benchmark`. [scripts/daily_stats.py:14-16]() [scripts/daily_stats.py:31-49]()

`parse_results(response, day)` validates the response shape, query completion, series identity and aggregation, required comparison dates, and non-negative finite values. It also checks that successful runs do not exceed completed runs. [scripts/daily_stats.py:52-105]() `change` handles missing values, zero baselines, percentage changes, and percentage-point changes. [scripts/daily_stats.py:108-119]() `render_report` formats DAU, WAU, MAU, token usage, completed runs, and success-rate reporting. [scripts/daily_stats.py:122-146]()

The workflow tests run before the reporting job. Scheduled delivery is gated on `PRIME_AGENT_STATS_ENABLED`; publishing also requires the main branch and the configured publish conditions. Before sending to Slack, the workflow checks for an existing artifact named for the report date and records an attempt artifact to prevent duplicate delivery. [`.github/workflows/daily-stats.yml:26-50`]() [`.github/workflows/daily-stats.yml:62-103`]() The report payload is removed at the end of the workflow. [`.github/workflows/daily-stats.yml:104-110`]()

The tests use synthetic fixtures and are documented as never contacting PostHog or Slack. The workflow executes them with Python’s unittest runner. [scripts/test_daily_stats.py:1-16]() [`.github/workflows/daily-stats.yml:26-34`]() The tests cover reporting-date validation, order-independent metric parsing, malformed responses, change formatting, and report rendering. [scripts/test_daily_stats.py:84-141]()

Sources: `scripts/daily_stats.py`, `scripts/test_daily_stats.py`, `.github/workflows/daily-stats.yml`, `docs/daily-stats.md`

---

## 5. Data Flow and Component Interactions

### Diagram: Platform responsibilities mapped to code entities

```mermaid
flowchart LR
    SessionEngine["session-engine call sites"] --> PlatformMod["crates/pa-core/src/platform/mod.rs"]
    PlatformMod --> Process["platform::process"]
    PlatformMod --> Locks["platform::lock_dir"]
    PlatformMod --> Permissions["platform::perms"]
    PlatformMod --> Transport["pa-types::platform::transport"]
    Process --> ProcessGroup["set_new_process_group"]
    Process --> ProcessLimit["raise_open_file_limit"]
    Process --> ProcessSignal["kill_pid"]
    Transport --> UnixEndpoint["UnixListener / UnixStream"]
    Transport --> WindowsEndpoint["Windows named pipes"]
```

Sources: `crates/pa-core/src/platform/mod.rs`, `crates/pa-core/src/platform/process.rs`, `crates/pa-types/src/platform/transport.rs`, `crates/pa-daemon/src/platform/paths.rs`

### Diagram: Telemetry interactions mapped to code entities

```mermaid
flowchart LR
    TuiEvents["pa-tui::SessionUi track_scroll / track_selection / track_click"] --> InteractionTrait["pa_tui::interactive::InteractionTelemetry"]
    InteractionTrait --> CliAdapter["CliInteractionTelemetry"]
    CliAdapter --> OptOut["telemetry_disabled"]
    OptOut -->|enabled| BuildClient["build_client"]
    BuildClient --> Client["pa_telemetry::TelemetryClient"]
    CliAdapter -->|one-shot event| BashEvent["tui ipython bash rendered"]
    Catalog["pa-telemetry catalog.rs PropKind / EventRule"] --> Normalize["sanitize"]
    Client --> Sink["telemetry sink"]
    DailyWorkflow["daily-stats.yml"] --> DailyScript["scripts/daily_stats.py"]
    DailyScript --> PostHog["PostHog query"]
    DailyScript --> Slack["Slack webhook"]
```

Sources: `crates/pa-tui/src/session_ui/apply.rs`, `crates/pa-cli/src/interactive_mode/telemetry.rs`, `crates/pa-telemetry/src/catalog.rs`, `.github/workflows/daily-stats.yml`, `scripts/daily_stats.py`

The platform diagram connects the shared platform module to concrete process helpers and transport types. The telemetry diagram distinguishes client-side interaction telemetry and catalog validation from the separate scheduled aggregation and delivery workflow. [crates/pa-core/src/platform/mod.rs:1-24]() [crates/pa-cli/src/interactive_mode/telemetry.rs:41-55]() [crates/pa-telemetry/src/catalog.rs:12-18]() [`.github/workflows/daily-stats.yml:55-110`]()

Sources: `crates/pa-core/src/platform/mod.rs`, `crates/pa-cli/src/interactive_mode/telemetry.rs`, `crates/pa-telemetry/src/catalog.rs`, `.github/workflows/daily-stats.yml`

---

## 6. Key Functions and Classes

| Module or file | Entity | Role |
|---|---|---|
| `crates/pa-core/src/platform/mod.rs` | `platform` module | Re-exports platform operations, including process, lock, permission, filesystem, and shell helpers. [crates/pa-core/src/platform/mod.rs:5-24]() |
| `crates/pa-core/src/platform/process.rs` | `set_new_process_group` | Configures detached process-group behavior on Unix and Windows. [crates/pa-core/src/platform/process.rs:24-71]() |
| `crates/pa-core/src/platform/process.rs` | `set_new_session` | Creates a new Unix session before executing the child. [crates/pa-core/src/platform/process.rs:32-49]() |
| `crates/pa-core/src/platform/process.rs` | `raise_open_file_limit` | Raises the Unix soft open-file limit where permitted. [crates/pa-core/src/platform/process.rs:89-143]() |
| `crates/pa-core/src/platform/process.rs` | `kill_pid` | Sends a Unix signal to one PID and reports whether delivery succeeded. [crates/pa-core/src/platform/process.rs:145-158]() |
| `crates/pa-telemetry/src/catalog.rs` | `PropKind`, `PropertyRule`, `EventRule` | Defines allowed event-property shapes and catalog metadata. [crates/pa-telemetry/src/catalog.rs:31-59]() [crates/pa-telemetry/src/catalog.rs:150-169]() |
| `crates/pa-cli/src/interactive_mode/telemetry.rs` | `CliInteractionTelemetry` | Checks opt-out, builds telemetry clients, and collects interaction counters. [crates/pa-cli/src/interactive_mode/telemetry.rs:14-22]() [crates/pa-cli/src/interactive_mode/telemetry.rs:41-74]() |
| `crates/pa-tui/src/session_ui/apply.rs` | `track_scroll`, `track_selection`, `track_click` | Emits first-use interaction telemetry asynchronously. [crates/pa-tui/src/session_ui/apply.rs:109-148]() |
| `scripts/daily_stats.py` | `report_day`, `build_query`, `parse_results`, `render_report` | Selects the report day, prepares and validates aggregate metrics, and formats the report. [scripts/daily_stats.py:23-49]() [scripts/daily_stats.py:52-105]() [scripts/daily_stats.py:122-146]() |

Sources: `crates/pa-core/src/platform/mod.rs`, `crates/pa-core/src/platform/process.rs`, `crates/pa-telemetry/src/catalog.rs`, `crates/pa-cli/src/interactive_mode/telemetry.rs`, `crates/pa-tui/src/session_ui/apply.rs`, `scripts/daily_stats.py`

---

## 7. Platform Abstractions Code Entity Mapping

### Diagram: OS operations and platform entry points

```mermaid
classDiagram
    class PlatformMod["crates/pa-core/src/platform/mod.rs"] {
        +process
        +lock_dir
        +perms
        +fs
        +shell
    }
    class Process["crates/pa-core/src/platform/process.rs"] {
        +current_user_id()
        +set_new_process_group(command)
        +set_new_session(command)
        +set_no_window(command)
        +raise_open_file_limit()
        +kill_pid(pid, signal)
        +process_group_exists(pgid)
    }
    class Transport["crates/pa-types/src/platform/transport.rs"] {
        +TransportStream
        +TransportListener
    }
    PlatformMod --> Process : "re-exports process helpers"
    PlatformMod --> Transport : "platform boundary context"
```

The diagram maps the `pa-core` platform module to its process implementation and identifies the transport abstractions by their code names. The `pa-core` module explicitly re-exports process helpers; the transport types are defined in the separate `pa-types` platform module. [crates/pa-core/src/platform/mod.rs:12-24]() [crates/pa-core/src/platform/process.rs:8-158]() [crates/pa-types/src/platform/transport.rs:16-54]()

Sources: `crates/pa-core/src/platform/mod.rs`, `crates/pa-core/src/platform/process.rs`, `crates/pa-types/src/platform/transport.rs`

---

## 8. Telemetry and Analytics Code Entity Mapping

### Diagram: Event instrumentation and scheduled reporting

```mermaid
flowchart TD
    TuiInteraction["pa_tui::interactive::InteractionTelemetry"] --> CliTelemetry["CliInteractionTelemetry"]
    CliTelemetry --> TelemetryClient["pa_telemetry::TelemetryClient"]
    CatalogRules["catalog.rs: EventRule / PropertyRule / PropKind"] --> Sanitize["sanitize"]
    TelemetryClient --> CatalogRules
    DailyStatsTests["scripts/test_daily_stats.py"] --> DailyStats["scripts/daily_stats.py"]
    DailyWorkflow[".github/workflows/daily-stats.yml"] --> DailyStats
    DailyStats --> PostHogQuery["build_query / parse_results"]
    PostHogQuery --> Render["render_report"]
    Render --> SlackSend["daily_stats.py send"]
```

The client telemetry path connects TUI interaction callbacks to the CLI adapter and `TelemetryClient`; the catalog documents the normalization boundary. The scheduled reporting path is separate: the GitHub Actions workflow invokes the script, which queries and validates aggregate data before formatting and, when publishing is enabled, sending the report. [crates/pa-cli/src/interactive_mode/telemetry.rs:76-86]() [crates/pa-telemetry/src/catalog.rs:12-18]() [`.github/workflows/daily-stats.yml:76-110`]() [scripts/daily_stats.py:31-49]() [scripts/daily_stats.py:52-105]()

Sources: `crates/pa-cli/src/interactive_mode/telemetry.rs`, `crates/pa-telemetry/src/catalog.rs`, `.github/workflows/daily-stats.yml`, `scripts/daily_stats.py`, `scripts/test_daily_stats.py`

---

## Summary

The platform boundary centralizes OS-dependent operations and exposes shared helpers for process handling, file limits, locks, permissions, and transport integration. [crates/pa-core/src/platform/mod.rs:1-24]() [crates/pa-core/src/platform/process.rs:24-49]() [crates/pa-core/src/platform/process.rs:89-143]()

Telemetry uses a versioned catalog with typed property rules and a normalization boundary intended to prevent unbounded or non-primitive event data from reaching sinks. [crates/pa-telemetry/src/catalog.rs:1-18]() [crates/pa-telemetry/src/catalog.rs:24-27]() Interactive telemetry checks opt-out and records selected TUI interactions through the CLI adapter. [crates/pa-cli/src/interactive_mode/telemetry.rs:41-74]() [crates/pa-tui/src/session_ui/apply.rs:109-148]()

Daily reporting is an independent GitHub Actions workflow that queries aggregate metrics, validates them, and gates Slack delivery with workflow configuration and a date-specific delivery marker. [`.github/workflows/daily-stats.yml:35-50`]() [`.github/workflows/daily-stats.yml:62-110`]() [scripts/daily_stats.py:31-49]() [scripts/daily_stats.py:52-105]()

Sources: `crates/pa-core/src/platform/mod.rs`, `crates/pa-core/src/platform/process.rs`, `crates/pa-telemetry/src/catalog.rs`, `crates/pa-cli/src/interactive_mode/telemetry.rs`, `crates/pa-tui/src/session_ui/apply.rs`, `.github/workflows/daily-stats.yml`, `scripts/daily_stats.py`

---

# Page: Infrastructure, CI, and Testing

# Infrastructure, CI, and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/dependency-audit/action.yml](.github/actions/dependency-audit/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/continuous.yml](.github/workflows/continuous.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [crates/pa-models/tests/parity.rs](crates/pa-models/tests/parity.rs)
- [scripts/package_release.py](scripts/package_release.py)
- [scripts/release/assemble_artifacts.py](scripts/release/assemble_artifacts.py)
- [scripts/release/assemble_source.py](scripts/release/assemble_source.py)
- [scripts/release/bundle_catalog.py](scripts/release/bundle_catalog.py)
- [scripts/release/test_catalog_assets.py](scripts/release/test_catalog_assets.py)

</details>



## Purpose and scope

This page gives a high-level map of Prime Agent’s CI gates, continuous builds, release packaging, and testing approach. It connects the human-facing concepts to the workflow files and scripts that implement them; detailed workflow behavior, packaging procedures, and test categories are covered in the child pages. [`.github/workflows/ci.yml:1-15`]() [`.github/workflows/release.yml:1-21`]()

- For details on CI gates, test sharding, cross-target checks, and related workflows, see [CI Workflows](#9.1).
- For details on tag validation, artifact assembly, and release packaging, see [Release and Packaging](#9.2).
- For details on unit, integration, and other test suites, see [Testing Strategy](#9.3).

Sources: `.github/workflows/ci.yml:1-15`; `.github/workflows/release.yml:1-21`

## Continuous Integration Workflows

The main CI workflow runs on pushes to `main`, pull requests targeting `main`, and merge-queue candidates. It gates formatting, workspace compilation and linting, and tests; the test phase is distributed across shards. Pull requests can use a touched-crate selection, while pushes and merge-queue runs provide full-workspace test coverage. [`.github/workflows/ci.yml:6-15`]() [`.github/workflows/ci.yml:22-60`]() [`.github/workflows/ci.yml:93-112`]()

The continuous build workflow is separate from the test gate: it builds downloadable artifacts for `main` without creating tags or releases. It includes a dependency-audit gate and a staleness check so superseded pushes can skip expensive builds. The local `Makefile` exposes corresponding development gates, including `check`, `deny`, and Windows cross-check targets. For workflow-by-workflow detail, see [CI Workflows](#9.1). [`.github/workflows/continuous.yml:1-8`]() [`.github/workflows/continuous.yml:27-40`]() [`.github/workflows/continuous.yml:91-113`]() [`Makefile:1-37`]()

Sources: `.github/workflows/ci.yml:6-15,22-60,93-112`; `.github/workflows/continuous.yml:1-8,27-40,91-113`; `Makefile:1-37`

## Release and Packaging Automation

Release automation starts with a version-checked tag. Stable tags build release artifacts; beta tags reuse artifacts from the continuous build where available, while the Windows target is built on both routes. The workflow resolves one bundled catalog revision for the run, and the artifact assembly script stages the executable alongside the runtime, skills, documentation, and validated catalog assets. [`.github/workflows/release.yml:1-21`]() [`.github/workflows/release.yml:28-35`]() [`.github/workflows/release.yml:53-80`]() [`.github/workflows/release.yml:83-105`]() [`scripts/release/assemble_artifacts.py:2-23`]() [`scripts/release/assemble_artifacts.py:67-84`]()

The `Makefile` provides a local `release-dry-run` that builds, assembles, and verifies a host-target artifact. For the detailed release routes, platform packaging, and release verification, see [Release and Packaging](#9.2). [`Makefile:69-77`]() [`Makefile:116-126`]()

Sources: `.github/workflows/release.yml:1-21,28-35,53-80,83-105`; `scripts/release/assemble_artifacts.py:2-23,67-84`; `Makefile:69-77,116-126`

## Testing Strategy Overview

The CI test phase aims to preserve the coverage of a serial workspace test run while splitting test binaries into stable shards. Its summary audit checks that the shard assignments are disjoint and complete. The workflow also accounts for integration targets and compile-only targets in the shard run. [`.github/workflows/ci.yml:45-60`]()

Tests also validate specific data and packaging boundaries. For example, `crates/pa-models/tests/parity.rs` checks parsing and transport pinning against a catalog fixture, while `scripts/release/test_catalog_assets.py` describes offline, network-stub, and packaging checks for bundled catalog assets. See [Testing Strategy](#9.3) for the broader test landscape. [`crates/pa-models/tests/parity.rs:1-18`]() [`crates/pa-models/tests/parity.rs:29-75`]() [`scripts/release/test_catalog_assets.py:1-11`]() [`scripts/release/test_catalog_assets.py:63-107`]()

Sources: `.github/workflows/ci.yml:45-60`; `crates/pa-models/tests/parity.rs:1-18,29-75`; `scripts/release/test_catalog_assets.py:1-11,63-107`

## Infrastructure Development Mapping Diagrams

These diagrams link the concepts discussed on this page to workflow and script names that can be searched directly in the repository.

### CI concepts and workflow entities

```mermaid
graph TD
    subgraph "Natural language space"
        CI["CI gates"]
        FullTests["Workspace test coverage"]
        BranchBuild["Continuous branch artifacts"]
        Audit["Dependency audit"]
    end

    subgraph "Code entity space"
        ci[".github/workflows/ci.yml"]
        shard["SHARD_COUNT"]
        continuous[".github/workflows/continuous.yml"]
        deny["deny job"]
        action[".github/actions/dependency-audit/action.yml"]
        make["Makefile"]
    end

    CI --> ci
    FullTests --> ci
    FullTests --> shard
    BranchBuild --> continuous
    Audit --> deny
    deny --> action
    CI --> make
```

Sources: `.github/workflows/ci.yml:6-15,45-60,93-112`; `.github/workflows/continuous.yml:91-113`; `.github/actions/dependency-audit/action.yml:1-24`; `Makefile:1-37`

### Release concepts and packaging entities

```mermaid
graph TD
    subgraph "Natural language space"
        Tag["Versioned release tag"]
        Stable["Stable release build"]
        Beta["Beta artifact reuse"]
        Catalog["Bundled catalog assets"]
        Package["Release package"]
        Local["Local dry run"]
    end

    subgraph "Code entity space"
        release[".github/workflows/release.yml"]
        tagcheck["tag-check"]
        reuse["reuse-continuous"]
        bundle["scripts/release/bundle_catalog.py"]
        assembler["scripts/release/assemble_artifacts.py"]
        verify["scripts/release/verify_release.py"]
        make["Makefile release-dry-run"]
    end

    Tag --> release
    release --> tagcheck
    Stable --> release
    Beta --> reuse
    Catalog --> bundle
    Package --> assembler
    Local --> make
    make --> assembler
    make --> verify
```

Sources: `.github/workflows/release.yml:1-21,28-35,53-80,83-105`; `scripts/release/bundle_catalog.py:1-37`; `scripts/release/assemble_artifacts.py:2-23`; `Makefile:116-126`

## Summary

The infrastructure separates three related responsibilities: `ci.yml` checks code and tests, `continuous.yml` produces branch-build artifacts, and `release.yml` packages and promotes tagged releases. The `Makefile` provides local counterparts for core checks and release dry-runs, while tests cover workspace behavior and selected data and packaging contracts. For details, follow the child pages: [CI Workflows](#9.1), [Release and Packaging](#9.2), and [Testing Strategy](#9.3). [`.github/workflows/ci.yml:6-15`]() [`.github/workflows/continuous.yml:1-8`]() [`.github/workflows/release.yml:1-21`]() [`Makefile:1-6`]() [`Makefile:116-126`]()

Sources: `.github/workflows/ci.yml:6-15`; `.github/workflows/continuous.yml:1-8`; `.github/workflows/release.yml:1-21`; `Makefile:1-6,116-126`

---

# Page: CI Workflows

# CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/README.md](.changes/README.md)
- [.github/VOUCHED.td](.github/VOUCHED.td)
- [.github/actions/dependency-audit/action.yml](.github/actions/dependency-audit/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/discussion-notifier/notify.py](.github/scripts/discussion-notifier/notify.py)
- [.github/scripts/discussion-notifier/test_notify.py](.github/scripts/discussion-notifier/test_notify.py)
- [.github/workflows/changelog-fragment.yml](.github/workflows/changelog-fragment.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codebase-health.yml](.github/workflows/codebase-health.yml)
- [.github/workflows/continuous.yml](.github/workflows/continuous.yml)
- [.github/workflows/contribution-gate.yml](.github/workflows/contribution-gate.yml)
- [.github/workflows/discussion-slack.yml](.github/workflows/discussion-slack.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [crates/pa-cli/Cargo.toml](crates/pa-cli/Cargo.toml)
- [crates/pa-core/src/session_engine/goal_boundary.rs](crates/pa-core/src/session_engine/goal_boundary.rs)
- [crates/pa-core/src/session_engine/goal_driver.rs](crates/pa-core/src/session_engine/goal_driver.rs)
- [crates/pa-core/src/session_engine/goal_driver/progress.rs](crates/pa-core/src/session_engine/goal_driver/progress.rs)
- [crates/pa-core/src/session_engine/goal_driver/tests.rs](crates/pa-core/src/session_engine/goal_driver/tests.rs)
- [crates/pa-core/tests/release_channel_manifest.rs](crates/pa-core/tests/release_channel_manifest.rs)
- [crates/pa-models/tests/parity.rs](crates/pa-models/tests/parity.rs)
- [scripts/ci_test_shard.py](scripts/ci_test_shard.py)
- [scripts/ci_test_shard_summary.py](scripts/ci_test_shard_summary.py)
- [scripts/package_release.py](scripts/package_release.py)
- [scripts/release/README.md](scripts/release/README.md)
- [scripts/release/assemble_artifacts.py](scripts/release/assemble_artifacts.py)
- [scripts/release/assemble_source.py](scripts/release/assemble_source.py)
- [scripts/release/bundle_catalog.py](scripts/release/bundle_catalog.py)
- [scripts/release/test_catalog_assets.py](scripts/release/test_catalog_assets.py)
- [scripts/release/test_release_publication.py](scripts/release/test_release_publication.py)
- [scripts/test_ci_test_shard.py](scripts/test_ci_test_shard.py)

</details>



## Purpose and Scope

This page describes the CI and contribution workflows visible in the supplied repository excerpts: the `ci.yml` gate model and test-sharding design, the continuous build and nightly beta flows, local check targets, Windows cross-check commands, and the discussion notifier. It also identifies the named codebase-health, contribution-gate, and Windows runtime triage workflows; their implementations are not included in the supplied excerpts, so this page does not infer their behavior. [.github/workflows/ci.yml:1-70](), [Makefile:1-45](), [.github/workflows/continuous.yml:1-35](), [.github/workflows/nightly.yml:1-19](), [.github/workflows/discussion-slack.yml:1-75]()

Sources: [.github/workflows/ci.yml:1-70](), [Makefile:1-45](), [.github/workflows/continuous.yml:1-35](), [.github/workflows/nightly.yml:1-19](), [.github/workflows/discussion-slack.yml:1-75]()

---

## 1. Core CI Gates (`ci.yml`) and Sharded Test Suite

The `ci` workflow is intended to provide the tip-compiles-tests gate on pushes to `main`, pull requests against `main`, and merge-queue candidates. Its comments describe `fmt`, Clippy, workspace checks, and tests as the core gate set; the supplied workflow excerpt also specifies a contributor-trust prerequisite and a touched-crate selection model for pull-request tests. [.github/workflows/ci.yml:1-43](), [.github/workflows/ci.yml:62-70](), [.github/workflows/ci.yml:72-91]()

The workflow declares read-only repository contents permission and disables persisted checkout credentials. Its `trust` job precedes the other jobs: pushes are allowed, while pull-request authors must meet one of the listed trust conditions. The workflow comments identify `contribution-gate.yml` as the location of automatic pull-request closure enforcement. [.github/workflows/ci.yml:62-70](), [.github/workflows/ci.yml:83-91]()

### Gate model and test selection

| Gate or mechanism | Role described by the workflow |
|---|---|
| Formatting and Clippy | Full-scope checks are retained for pull requests; the comments name `cargo fmt --all --check` and `cargo clippy --workspace --all-targets -- -D warnings` as part of the gate set. [.github/workflows/ci.yml:7-9](), [.github/workflows/ci.yml:35-40]() |
| Workspace compilation | `cargo check --workspace --all-targets` checks tip targets, including test, benchmark, and example targets, according to the workflow comments. [.github/workflows/ci.yml:11-20]() |
| Sharded tests | The workflow describes a parallel test phase whose unit assignment is stable across runs and whose summary audits coverage and failures. [.github/workflows/ci.yml:45-60]() |
| Pull-request selection | A `changes` job maps changed paths to crates and reverse dependents. Paths outside `crates/<pkg>/**` fail safe to full selection; push and merge-queue runs use full selection. [.github/workflows/ci.yml:29-43](), [.github/workflows/ci.yml:114-127]() |
| Dependency audit | The workflow comments describe a `deny` job as part of the CI gates; the local `make deny` target checks advisories and licenses. [.github/workflows/ci.yml:3-5](), [Makefile:9-15]() |
| Windows cross-check | The workflow identifies `windows-cross` as a gate in this workflow; the local Makefile documents the Windows GNU check and Clippy equivalent. [.github/workflows/ci.yml:3-5](), [Makefile:17-24]() |

The workflow sets `SHARD_COUNT` to `8`. Its comments state that the count and the matrix leg list must be updated together; the summary re-derives the partition and detects missing assignments. They also prescribe increasing shard counts by powers of two to preserve the parent relationship between old and new CRC32 shard assignments. [.github/workflows/ci.yml:93-112]()

### CI event-to-code map

**Diagram: CI events, selection, and test-shard entities**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        PR["Pull request"]
        PUSH["Push to main"]
        QUEUE["Merge queue candidate"]
    end

    subgraph "Code Entity Space"
        CI[".github/workflows/ci.yml"]
        TRUST["trust job"]
        CHANGES["changes job"]
        SHARD["scripts/ci_test_shard.py"]
        SUMMARY["scripts/ci_test_shard_summary.py"]
    end

    PR --> CI
    PUSH --> CI
    QUEUE --> CI
    CI --> TRUST
    TRUST --> CHANGES
    CHANGES --> SHARD
    SHARD --> SUMMARY
```

Sources: [.github/workflows/ci.yml:1-5](), [.github/workflows/ci.yml:22-43](), [.github/workflows/ci.yml:45-70](), [.github/workflows/ci.yml:72-91]()

### Shard assignment and coverage contract

The workflow describes `scripts/ci_test_shard.py` as enumerating workspace test binaries using `cargo metadata --no-deps`, then assigning each binary using a stable CRC32 shard rule. It says the union of shards covers the serial test suite’s unit and integration tests, plus example and benchmark compile targets and workspace binaries needed by end-to-end tests. The summary job audits the shard manifests for consistent enumeration, disjoint assignment, and execution of assigned units, and combines failures into a table. [.github/workflows/ci.yml:45-60]()

The selection scope is intentionally separate from shard assignment: pull requests can narrow which crates are tested, but the stable shard mapping remains unchanged. The workflow comments say the manifests record selection scope and that the summary audits the union against it, preventing a narrowed test run from being reported as full-workspace coverage. [.github/workflows/ci.yml:29-43]()

**Diagram: test selection and shard coverage**

```mermaid
flowchart TD
    CHANGE["Changed files"]
    SELECT["changes job selects crates"]
    FULL["Full selection"]
    UNITS["Test units"]
    HASH["Stable CRC32 assignment"]
    LEGS["SHARD_COUNT shard jobs"]
    AUDIT["Summary manifest audit"]
    RESULT["Combined test result"]

    CHANGE --> SELECT
    SELECT -->|"PR paths confined to crates"| UNITS
    SELECT -->|"push, queue, or non-crate path"| FULL
    FULL --> UNITS
    UNITS --> HASH
    HASH --> LEGS
    LEGS --> AUDIT
    AUDIT --> RESULT
```

Sources: [.github/workflows/ci.yml:29-60](), [.github/workflows/ci.yml:93-112]()

---

## 2. Continuous Builds and Cross-Compilation (`continuous.yml`)

The `continuous` workflow runs on pushes to `main` and builds release artifacts for the branch channel. Its comments distinguish this from publishing a release: it uploads workflow artifacts and does not create tags or releases. [.github/workflows/continuous.yml:1-17]()

### Workflow stages

1. **Dependency audit (`deny`)** — Runs the repository’s dependency-audit composite action. The workflow describes this as the advisories and licenses gate for trees that produce downloadable branch-channel binaries. [.github/workflows/continuous.yml:91-108]()
2. **Superseded-push check (`staleness`)** — Compares the workflow commit with the live branch tip. If the commit has been superseded, the build jobs skip; if the lookup fails or returns no tip, the workflow fails open and builds. The check runs after `deny` to reduce the check-to-build race window. [.github/workflows/continuous.yml:28-66]()
3. **Catalog resolution (`catalog-ref`)** — Resolves the bundled catalog revision once per run so build targets use the same catalog commit. [.github/workflows/continuous.yml:67-90]()
4. **Build jobs** — The supplied excerpt shows `build-gnu` depending on `deny`, `staleness`, and `catalog-ref`, with GNU Linux targets for x86_64 and aarch64. The job uses an Ubuntu 22.04 container to pin the stated GLIBC 2.35 baseline. [.github/workflows/continuous.yml:109-142]()

The workflow uses a non-cancelling `continuous-main` concurrency group. Instead of cancelling an in-flight run, the staleness gate lets superseded runs skip expensive builds while preserving the newest push’s opportunity to produce artifacts. [.github/workflows/continuous.yml:19-21](), [.github/workflows/continuous.yml:28-35]()

**Diagram: continuous build dependencies**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        PUSH["Push to main"]
        ARTIFACTS["Continuous build artifacts"]
    end

    subgraph "Code Entity Space"
        CONT[".github/workflows/continuous.yml"]
        DENY["deny job"]
        STALE["staleness job"]
        CATALOG["catalog-ref job"]
        GNU["build-gnu job"]
    end

    PUSH --> CONT
    CONT --> DENY
    CONT --> STALE
    CONT --> CATALOG
    DENY --> GNU
    STALE --> GNU
    CATALOG --> GNU
    GNU --> ARTIFACTS
```

Sources: [.github/workflows/continuous.yml:1-35](), [.github/workflows/continuous.yml:67-90](), [.github/workflows/continuous.yml:91-142]()

---

## 3. Local Development Gates and Windows Checks

The Makefile provides local mirrors of key CI checks. `make check` runs formatting, workspace Clippy with warnings denied, workspace tests, and a release workspace build. The contributor guide directs invited contributors to the development rules in `AGENTS.md` and names `make check`, `make deny`, and `make windows-cross` as gate targets. [Makefile:1-7](), [CONTRIBUTING.md:31-43]()

| Make target | Checks performed |
|---|---|
| `check` | `cargo fmt --all --check`, workspace Clippy with `-D warnings`, `cargo test --workspace`, and `cargo build --release --workspace`. [Makefile:1-7]() |
| `deny` | Requires `cargo-deny` to be installed, then checks workspace advisories and licenses with all features. [Makefile:9-15]() |
| `windows-cross` | Requires the `x86_64-pc-windows-gnu` Rust target, then runs workspace `cargo check` and Clippy across all targets. [Makefile:17-24]() |
| `windows-msvc-cross` | Requires the MSVC Rust target and `cargo-xwin`, then checks the workspace for `x86_64-pc-windows-msvc`. [Makefile:26-37]() |
| `actionlint` | Requires `actionlint` and lints the explicitly listed workflow files. [Makefile:39-45]() |

### Windows validation and runtime triage

The local Makefile distinguishes GNU cfg-hygiene validation from an MSVC cross-check. It describes the GNU target as the cheaper Windows cfg check and the MSVC target as a cross-host type check; it also notes that the authoritative MSVC release build runs on a Windows runner. [Makefile:17-37]()

The repository’s workflow inventory includes `windows-runtime-triage.yml`, but its contents were not included in the supplied excerpts. Therefore, this page cannot document its triggers, diagnostics, or remediation flow. The Makefile does show that `actionlint` includes this workflow in its lint target. [Makefile:39-45]()

Sources: [Makefile:1-45](), [CONTRIBUTING.md:31-43]()

---

## 4. Contribution Trust and Workflow Inventory

The contribution guide says public contributions begin in GitHub Discussions, and that pull requests are limited to maintainers and trusted contributors who have been explicitly vouched for. It describes automatic closure of pull requests from unvouched contributors and asks invited contributors to follow project conventions, add or update behavioral tests, and run relevant checks locally. [CONTRIBUTING.md:3-5](), [CONTRIBUTING.md:25-43]()

The `ci.yml` comments describe a `trust` job that allows pushes and checks pull-request authors against bot, collaborator-with-write, or vouched-contributor conditions before downstream jobs run. The workflow points to `contribution-gate.yml` for auto-close enforcement. The supplied `.github/VOUCHED.td` excerpt describes its entries as trusted external contributors, one username per line. [.github/workflows/ci.yml:62-70](), [.github/VOUCHED.td:1-6]()

The repository’s named workflow set also includes `codebase-health.yml` and `contribution-gate.yml`. Their file contents were not included, so their exact checks, conditions, and outputs cannot be described here. `actionlint` is configured to lint both files. [Makefile:39-45]()

Sources: [CONTRIBUTING.md:3-5](), [CONTRIBUTING.md:25-43](), [.github/workflows/ci.yml:62-70](), [.github/VOUCHED.td:1-6](), [Makefile:39-45]()

---

## 5. Nightly Beta Release Flow (`nightly.yml`)

The `nightly` workflow creates rolling beta tags from pushes to `main` and supports manual dispatch. Its comments describe a tag-only commit: the beta version changes in `Cargo.toml` and workspace member rows in `Cargo.lock`, but the `main` branch is not changed. [.github/workflows/nightly.yml:1-6](), [.github/workflows/nightly.yml:63-75]()

The stated flow waits for the pushed commit’s `continuous` run to conclude green before tagging. A concurrency group cancels an in-flight wait when a newer push arrives, and the release-side publish logic is described as refusing to move channel pointers when a newer commit exists on `main`. [.github/workflows/nightly.yml:8-19](), [.github/workflows/nightly.yml:78-84]()

The workflow comments describe resolving a parent commit and version inputs, calculating a `vNEXT-beta.N` version, creating a tag-only commit through the Git data API, and creating the tag reference using a release-bot GitHub App. They state that creating the ref triggers `release.yml`; the supplied excerpt shows the App-token setup and the beginning of input resolution. [.github/workflows/nightly.yml:21-50](), [.github/workflows/nightly.yml:92-131]()

**Diagram: nightly beta tag flow**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        MAIN["Push to main"]
        GREEN["Green continuous run"]
        BETA["Rolling beta tag"]
    end

    subgraph "Code Entity Space"
        NIGHTLY[".github/workflows/nightly.yml"]
        WAIT["cut job resolves CI evidence"]
        APP["release-bot GitHub App token"]
        TAG["Git data API tag-only commit and ref"]
        RELEASE[".github/workflows/release.yml"]
    end

    MAIN --> NIGHTLY
    NIGHTLY --> WAIT
    WAIT --> GREEN
    GREEN --> APP
    APP --> TAG
    TAG --> BETA
    TAG --> RELEASE
```

Sources: [.github/workflows/nightly.yml:8-19](), [.github/workflows/nightly.yml:21-50](), [.github/workflows/nightly.yml:63-131]()

---

## 6. Discussion Notifier and Slack Integration

The `discussion-slack.yml` workflow has three trigger paths: a scheduled run, manual dispatch with a `dry_run` input, and pull requests that change the notifier workflow or its script directory. The pull-request path runs Python unit tests; the scheduled/manual notification job is restricted to the canonical repository, `main`, and the relevant event types. [.github/workflows/discussion-slack.yml:1-37]()

The notification job grants read access to contents, Discussions, and Actions. It serializes notification runs with a non-cancelling concurrency group, sets `GH_TOKEN`, `DRY_RUN`, `STATE_DIR`, and `PRIME_SLACK_USER_ID`, then runs `notify.py probe` and `notify.py plan`. For non-dry runs it uploads `state.json` as the `prime-discussion-state` artifact before running `notify.py send`. [.github/workflows/discussion-slack.yml:37-75]()

### Notifier implementation

`notify.py` defines the source repository and state artifact identifiers, plus limits for notifications per run, day, author, pending queue, and report length. Its `gh` helper invokes the GitHub CLI and raises when requests fail; `fetch_page` queries the Discussions GraphQL API and rejects response errors or missing repository data. [.github/scripts/discussion-notifier/notify.py:13-23](), [.github/scripts/discussion-notifier/notify.py:25-80]()

State restoration lists all artifacts matching the state-artifact name, filters them to runs on `main`, and selects the newest artifact whose workflow run matches the expected event, workflow path, branch, and repository. It downloads and validates the stored `state.json`; expired or unrecognized state is rejected rather than silently replayed. [.github/scripts/discussion-notifier/notify.py:83-153]()

The test file exercises workflow presence and notifier behavior, including preview-only test delivery, production-send behavior, dry-run rejection, missing discussions, first-run non-backfill, and separation of selected discussion bodies from persisted state. [.github/scripts/discussion-notifier/test_notify.py:53-85](), [.github/scripts/discussion-notifier/test_notify.py:87-134](), [.github/scripts/discussion-notifier/test_notify.py:136-177]()

**Diagram: discussion notification data flow**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        DISCUSSIONS["GitHub Discussions"]
        SLACK["Slack notification"]
    end

    subgraph "Code Entity Space"
        WORKFLOW[".github/workflows/discussion-slack.yml"]
        PROBE["notify.py probe"]
        PLAN["notify.py plan"]
        STATE["prime-discussion-state artifact"]
        SEND["notify.py send"]
        TESTS["test_notify.py"]
    end

    WORKFLOW --> PROBE
    PROBE --> DISCUSSIONS
    PROBE --> PLAN
    PLAN --> DISCUSSIONS
    PLAN --> STATE
    STATE --> SEND
    SEND --> SLACK
    WORKFLOW --> TESTS
```

Sources: [.github/workflows/discussion-slack.yml:19-75](), [.github/scripts/discussion-notifier/notify.py:13-16](), [.github/scripts/discussion-notifier/notify.py:41-80](), [.github/scripts/discussion-notifier/notify.py:83-153](), [.github/scripts/discussion-notifier/test_notify.py:53-60]()

---

## 7. CI Workflow Map and Source Boundaries

The provided excerpts establish the event and gate model for `ci.yml`, selected dependency and staleness behavior for `continuous.yml`, the beginning of nightly tag creation, and the discussion-notifier workflow. They also identify `codebase-health.yml`, `contribution-gate.yml`, and `windows-runtime-triage.yml` by name through the Makefile lint list, but do not include their workflow bodies. Their internal steps are therefore outside the documented scope of this page. [Makefile:39-45](), [.github/workflows/ci.yml:1-70](), [.github/workflows/continuous.yml:28-142](), [.github/workflows/nightly.yml:1-131](), [.github/workflows/discussion-slack.yml:1-75]()

Sources: [Makefile:39-45](), [.github/workflows/ci.yml:1-70](), [.github/workflows/continuous.yml:28-142](), [.github/workflows/nightly.yml:1-131](), [.github/workflows/discussion-slack.yml:1-75]()

---

# Page: Release and Packaging

# Release and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/dependency-audit/action.yml](.github/actions/dependency-audit/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/continuous.yml](.github/workflows/continuous.yml)
- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-runtime-triage.yml](.github/workflows/windows-runtime-triage.yml)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [crates/pa-cli/tests/installer_platform_map.rs](crates/pa-cli/tests/installer_platform_map.rs)
- [crates/pa-cli/tests/release_workflow.rs](crates/pa-cli/tests/release_workflow.rs)
- [crates/pa-models/tests/parity.rs](crates/pa-models/tests/parity.rs)
- [install-rust.sh](install-rust.sh)
- [install.ps1](install.ps1)
- [scripts/ci_pr_crates.py](scripts/ci_pr_crates.py)
- [scripts/package_release.py](scripts/package_release.py)
- [scripts/release/assemble_artifacts.py](scripts/release/assemble_artifacts.py)
- [scripts/release/assemble_source.py](scripts/release/assemble_source.py)
- [scripts/release/bundle_catalog.py](scripts/release/bundle_catalog.py)
- [scripts/release/fold_changelog.py](scripts/release/fold_changelog.py)
- [scripts/release/npm_bridge_assets/cli.cjs](scripts/release/npm_bridge_assets/cli.cjs)
- [scripts/release/restamp_continuous.py](scripts/release/restamp_continuous.py)
- [scripts/release/test_catalog_assets.py](scripts/release/test_catalog_assets.py)
- [scripts/release/test_npm_bridge.py](scripts/release/test_npm_bridge.py)
- [scripts/release/test_restamp.py](scripts/release/test_restamp.py)
- [scripts/release/test_windows_channel_fallback.ps1](scripts/release/test_windows_channel_fallback.ps1)
- [scripts/release/test_windows_install.ps1](scripts/release/test_windows_install.ps1)
- [scripts/release/verify_release.py](scripts/release/verify_release.py)
- [scripts/test_ci_pr_crates.py](scripts/test_ci_pr_crates.py)

</details>



## Purpose and Scope

This page describes the release workflow and release-preparation workflow, the stable and beta build routes, artifact and installer boundaries, the historical npm bridge test surface, and the verification gates visible in the supplied repository files. The continuous workflow builds branch artifacts; tag-driven release runs validate and publish release channels. [`.github/workflows/continuous.yml:1-8`]() [`.github/workflows/release.yml:1-24`]() [`.github/workflows/release-prepare.yml:1-25`]()

Sources: `.github/workflows/continuous.yml`, `.github/workflows/release.yml`, `.github/workflows/release-prepare.yml`

---

## 1. Release Workflow and Pipelines (`release.yml` and `nightly.yml`)

`.github/workflows/release.yml` runs for version tags matching `vX.Y.Z` or `vX.Y.Z-beta*`. A plain version tag publishes the stable channel; a `-beta*` tag publishes the nightly channel. The workflow validates that the tag version matches the workspace version in `Cargo.toml`, and rejects prerelease tags that are not beta tags. [`.github/workflows/release.yml:26-35`()]() [`.github/workflows/release.yml:66-81`]()

The release workflow has two primary build routes:

| Tag kind | Build route | Artifact treatment |
|---|---|---|
| Stable (`vX.Y.Z`) | Builds the release target matrix directly. | Produces release artifacts from the tag’s source. |
| Beta (`vX.Y.Z-beta*`) | Reuses artifacts from the continuous build for the tag’s parent commit, then restamps them to the beta version. | Packages the existing build bytes; Windows is built separately on this route because continuous does not build a Windows target. |

[`.github/workflows/release.yml:3-24`]()

The stable Linux build uses a digest-pinned Ubuntu 22.04 container as the GLIBC baseline. The visible matrix includes `x86_64-unknown-linux-gnu` and `aarch64-unknown-linux-gnu`; the workflow comments identify separate Darwin and Windows build jobs as part of the full release matrix. [`.github/workflows/release.yml:107-147`]() [`.github/workflows/release.yml:139-143`]()

The workflow resolves one `prime-agent-catalog` commit per run so target builds bundle the same catalog revision. The resolver step calls `scripts/release/bundle_catalog.py resolve-ref`; the resolved SHA is exposed as a job output. [`.github/workflows/release.yml:83-105`]()

Continuous builds run on pushes to `main`, build four target artifacts, and upload them as workflow artifacts. They do not create tags or releases. A staleness check skips an expensive build when a newer `main` commit supersedes the workflow commit; release tag runs are independent of this branch-push gate. [`.github/workflows/continuous.yml:1-8`]() [`.github/workflows/continuous.yml:28-35`]()

The release-prepare workflow separates reviewed version preparation from tag-triggered publishing. A `workflow_dispatch` prepare run validates a plain `x.y.z` version, checks release lineage, updates workspace version rows, and folds changelog fragments into a release PR. After that PR merges, the workflow creates an annotated version tag at the merge commit through the GitHub API; the resulting tag event starts `release.yml`. The workflow uses a release-bot GitHub App installation token rather than a user PAT. [`.github/workflows/release-prepare.yml:5-25`()]() [`.github/workflows/release-prepare.yml:28-40`]() [`.github/workflows/release-prepare.yml:64-125`]()

**Diagram: Tag, prepare, and build routes mapped to workflow entities**

```mermaid
flowchart TD
    MainPush["Push to main"] --> Continuous["continuous.yml"]
    Continuous --> WorkflowArtifacts["Continuous workflow artifacts"]
    Dispatch["workflow_dispatch version"] --> Prepare["release-prepare.yml prepare job"]
    Prepare --> ReleasePR["release/vX.Y.Z release PR"]
    ReleasePR --> Merge["Merged release PR"]
    Merge --> TagAct["release-prepare.yml tag act"]
    TagAct --> VersionTag["vX.Y.Z tag"]
    VersionTag --> TagCheck["release.yml tag-check"]
    TagCheck --> StableBuild["release.yml build-gnu and other stable build jobs"]
    BetaTag["vX.Y.Z-beta tag"] --> TagCheck
    WorkflowArtifacts --> Reuse["release.yml reuse-continuous"]
    Reuse --> BetaPackage["Beta packaging route"]
    StableBuild --> Promote["release.yml promote"]
    BetaPackage --> Promote
    WindowsBuild["release.yml build-windows"] --> Promote
```

Sources: `.github/workflows/continuous.yml:1-8`, `.github/workflows/release.yml:1-24`, `.github/workflows/release.yml:26-35`, `.github/workflows/release.yml:83-147`, `.github/workflows/release-prepare.yml:5-25`, `.github/workflows/release-prepare.yml:64-125`

---

## 2. Artifact Assembly, Changelog Folding, and Release Verification

### Release preparation and changelog folding

The `release-prepare` workflow updates the root `Cargo.toml` version and refreshes workspace-member version rows in `Cargo.lock`. Its documented preparation flow calls `scripts/release/fold_changelog.py` to fold `.changes/` fragments into the root `CHANGELOG.md`, then commits the result on a `release/vX.Y.Z` branch and opens a release PR. The PR is the review surface for the release changelog; merging it is the point after which the workflow creates the tag. [`.github/workflows/release-prepare.yml:5-25`()]() [`.github/workflows/release-prepare.yml:126-145`]()

The prepare job checks out `main` with full history. Its comment explains that the changelog fold uses fragment add-commit dates for ordering, which is why the workflow requests full history. [`.github/workflows/release-prepare.yml:94-101`]()

### Artifact assembly and deterministic test coverage

The `Makefile`’s `release-dry-run` target is the local packaging path: it builds the workspace in release mode with the lockfile, splits Linux debug information where applicable, applies the GLIBC gate, generates catalog assets, assembles the artifact with `scripts/release/assemble_artifacts.py`, verifies decoder files where applicable, and runs `scripts/release/verify_release.py`. Catalog generation defaults to an offline fixture; `CATALOG_ASSETS_MODE=network` selects the live catalog path. [`Makefile:69-87`()]() [`Makefile:89-126`]()

The release workflow integration test, `crates/pa-cli/tests/release_workflow.rs`, reads the committed `release.yml`, locates steps in its `promote` job, and runs workflow step scripts against simulated download layouts. Its test documentation calls out a layout hazard: `actions/download-artifact` can place a single artifact’s files directly in the destination, while multiple artifacts are nested by artifact name. The test covers one-target and five-target cases so promotion checks do not silently validate zero archives when the matrix has only one artifact. [`crates/pa-cli/tests/release_workflow.rs:13-34`()]() [`crates/pa-cli/tests/release_workflow.rs:47-60`]() [`crates/pa-cli/tests/release_workflow.rs:115-134`]()

The test names the five release target triples and their platform aliases. Windows uses `prime-agent.exe`; the other target payload binaries use `prime-agent`. These mappings are test fixtures that mirror the release assembler’s target aliases and binary naming contract. [`crates/pa-cli/tests/release_workflow.rs:50-81`]()

**Diagram: Packaging inputs and release verification code entities**

```mermaid
flowchart LR
    Workspace["Cargo workspace"] --> Build["Makefile release-dry-run"]
    CatalogRef["bundle_catalog.py resolve-ref"] --> CatalogAssets["catalog assets"]
    Build --> Assemble["scripts/release/assemble_artifacts.py"]
    CatalogAssets --> Assemble
    Assemble --> Archives["Release target archives"]
    Archives --> Verify["scripts/release/verify_release.py"]
    Archives --> Promote["release.yml promote"]
    ReleaseYaml["release.yml promote steps"] --> WorkflowTest["crates/pa-cli/tests/release_workflow.rs"]
    WorkflowTest --> LayoutCases["Single-artifact and multi-artifact layout cases"]
```

Sources: `Makefile:69-87`, `Makefile:89-126`, `.github/workflows/release.yml:83-105`, `crates/pa-cli/tests/release_workflow.rs:13-34`, `crates/pa-cli/tests/release_workflow.rs:50-81`, `crates/pa-cli/tests/release_workflow.rs:115-134`

---

## 3. Platform Installers and Channel Fallbacks (`install-rust.sh` & `install.ps1`)

The release workflow publishes platform installer entrypoints from the repository’s installer sources. `install-rust.sh` documents that it is uploaded as `install.sh` and `install-beta.sh`; `install.ps1` documents stable and beta rendered PowerShell installers. Both installers use channel manifests and versioned release artifacts, and the PowerShell installer verifies the artifact checksum before publishing the installation. [`install-rust.sh:16-21`()]() [`install.ps1:7-23`]()

### POSIX takeover and daemon lifecycle (`install-rust.sh`)

The POSIX installer is the Rust product’s keyword takeover path. Its comments describe the intended ordering: publish the new payload and launcher before retiring legacy installations, stop identified daemons through their sockets, and leave the shared `~/.prime/agent/` store untouched. The installer pins the Rust daemon to a separate default socket from the TypeScript daemon, avoiding default socket collisions. [`install-rust.sh:23-29`()]() [`install-rust.sh:55-71`]() [`install-rust.sh:91-112`]()

### Windows PowerShell installer (`install.ps1`)

The Windows installer is the PowerShell-native route. It enables TLS 1.2, provides a streaming `Save-Release` download function, and documents checksum verification before installation. Its channel-selection contract is explicit: the production installer uses stable, and a missing platform artifact is treated as a release error rather than a reason to switch channels. Beta remains available through explicit channel selection. [`install.ps1:17-27`()]() [`install.ps1:46-55`]() [`install.ps1:82-87`]() [`install.ps1:110-138`]()

The Windows fallback and installation scripts are part of the supplied release test cluster (`scripts/release/test_windows_channel_fallback.ps1` and `scripts/release/test_windows_install.ps1`). The visible installer contract supports documenting the expected behavior—no silent stable-to-beta fallback—but the supplied excerpts do not include those test files’ contents, so their internal test cases are not described here. [`install.ps1:17-27`()]()

**Diagram: Installer channel selection mapped to source files**

```mermaid
flowchart TD
    StableInstall["Production stable installer"] --> InstallerSource["install-rust.sh or install.ps1"]
    ExplicitBeta["Explicit beta selection"] --> InstallerSource
    InstallerSource --> ChannelPointer["stable or beta channel pointer"]
    ChannelPointer --> Manifest["latest.json or beta.json"]
    Manifest --> PlatformRow["Platform artifact row"]
    PlatformRow --> Checksum["SHA256SUMS verification"]
    Checksum --> Publish["Publish installed payload"]
    MissingArtifact["Missing platform artifact"] --> StableError["Release error; no implicit channel switch"]
    FallbackTest["test_windows_channel_fallback.ps1"] -. "tests channel fallback contract" .-> StableError
```

Sources: `install-rust.sh:16-21`, `install.ps1:17-27`, `install.ps1:110-138`

---

## 4. NPM Bridge and Historical Compatibility (`cli.cjs`)

The npm bridge preserves the historical npm entrypoint while allowing migration to the native Rust installation. The supplied bridge test imports `assemble` from `npm_bridge`, creates a packed bridge artifact, installs it into an isolated npm prefix, and invokes its `dist/bundle/cli.js` entrypoint. The suite is conditional on running on Linux or macOS with both Node and npm available. [`scripts/release/test_npm_bridge.py:21-27`()]() [`scripts/release/test_npm_bridge.py:106-120`]()

The test fixtures exercise several compatibility behaviors:

- **Native handoff and argument preservation:** the test invokes the bridge with arguments containing spaces, a newline, and a `--` boundary, and checks that the native fixture receives the same arguments and exit status. [`scripts/release/test_npm_bridge.py:81-87`]() [`scripts/release/test_npm_bridge.py:122-129`]()
- **Installer contract:** the fixture installer checks release version, stable channel, bridge-preservation and daemon-stop environment settings, then stages a native executable. [`scripts/release/test_npm_bridge.py:89-104`]()
- **Historical fallback fixture:** the synthetic TypeScript package exposes a fallback CLI entrypoint and test commands for version, descriptor, IPC, and update behavior. The fixture asserts that an internal update-delegation flag does not leak into the TypeScript updater. [`scripts/release/test_npm_bridge.py:34-63`]()
- **Offline fixture integrity:** the test pins the synthetic fallback tarball’s SHA-256 in the test process. The file comments distinguish this test-only fixture pin from release behavior. [`scripts/release/test_npm_bridge.py:65-75`]()

The supplied material identifies `scripts/release/npm_bridge_assets/cli.cjs` as a bridge asset, but does not include its implementation. Consequently, this section describes the tested bridge contract and fixture behavior rather than unshown bridge internals. [`scripts/release/test_npm_bridge.py:1-6`()]()

**Diagram: npm bridge fixture and native installer interaction**

```mermaid
flowchart LR
    NpmPackage["Assembled npm package"] --> Entry["dist/bundle/cli.js"]
    Entry --> NativeLaunch["Native launcher fixture"]
    Entry --> InstallerFixture["install-rust.sh fixture"]
    InstallerFixture --> NativePayload["prime-agent native payload"]
    Entry --> LegacyFixture["Historical TypeScript fallback fixture"]
    TestSuite["scripts/release/test_npm_bridge.py"] --> Assemble["npm_bridge.assemble"]
    Assemble --> NpmPackage
    TestSuite --> Entry
```

Sources: `scripts/release/test_npm_bridge.py:21-27`, `scripts/release/test_npm_bridge.py:34-75`, `scripts/release/test_npm_bridge.py:81-120`

---

## 5. Windows Packaging, Cross-Compilation, and Verification Gates (`Makefile`, `windows-runtime-triage.yml`)

The Windows release target is `x86_64-pc-windows-msvc`. The release-workflow test maps that target to `win32-x64` and expects its staged binary to be `prime-agent.exe`. The `Makefile` provides a Linux-hosted MSVC cross-check using `cargo xwin`; the workflow comments distinguish this check from the authoritative native release build on a Windows runner. [`crates/pa-cli/tests/release_workflow.rs:50-81`()]() [`Makefile:26-37`]()

### Key Makefile release targets

| Target | Role |
|---|---|
| `check` | Runs formatting, workspace clippy with warnings denied, workspace tests, and a release workspace build. |
| `deny` | Runs `cargo-deny` advisory and license checks. |
| `windows-msvc-cross` | Checks the MSVC target from a Linux host using `cargo xwin`. |
| `glibc-gate` | Rejects GNU/Linux binaries that require GLIBC symbols newer than `GLIBC_2.35`. |
| `release-dry-run` | Builds, assembles, and verifies a local release artifact for the host target. |

[`Makefile:1-15`()]() [`Makefile:26-37`]() [`Makefile:47-67`]() [`Makefile:69-126`]()

The `windows-runtime-triage` workflow runs a Windows TUI battery on `windows-2022`, building the `prime-agent` binary and exercising the `windows_runtime_triage_e2e` integration test. It uploads captured pane dumps as artifacts for inspection. This is Windows runtime and installer-adjacent validation, not a substitute for the release workflow’s artifact-promotion checks. [`.github/workflows/windows-runtime-triage.yml:79-96`()]() [`.github/workflows/windows-runtime-triage.yml:109-136`]()

### Homebrew packaging boundary

The available excerpts do not show Homebrew cask or formula definitions or their release automation. The release workflow and installer excerpts provided here therefore do not establish the cask/formula names, tap, version-update mechanism, or checksum flow. Those details should be documented from the corresponding Homebrew packaging files rather than inferred from the installer channel behavior.

Sources: `Makefile:1-15`, `Makefile:26-37`, `Makefile:47-67`, `Makefile:69-126`, `crates/pa-cli/tests/release_workflow.rs:50-81`, `.github/workflows/windows-runtime-triage.yml:79-96`, `.github/workflows/windows-runtime-triage.yml:109-136`

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/tests/subagent_panel_nested_count_e2e.rs](crates/pa-cli/tests/subagent_panel_nested_count_e2e.rs)
- [crates/pa-core/src/session_engine/rlm_host.rs](crates/pa-core/src/session_engine/rlm_host.rs)
- [crates/pa-core/tests/kernel_startup_join.rs](crates/pa-core/tests/kernel_startup_join.rs)
- [crates/pa-core/tests/kernel_startup_memo.rs](crates/pa-core/tests/kernel_startup_memo.rs)
- [crates/pa-core/tests/kernel_stop_revive.rs](crates/pa-core/tests/kernel_stop_revive.rs)
- [crates/pa-daemon/src/journal.rs](crates/pa-daemon/src/journal.rs)
- [crates/pa-daemon/src/rlm_children/spawn_name_reservation_tests.rs](crates/pa-daemon/src/rlm_children/spawn_name_reservation_tests.rs)
- [crates/pa-daemon/src/worker/tests/queue_tests.rs](crates/pa-daemon/src/worker/tests/queue_tests.rs)
- [crates/pa-daemon/src/worker/update_snapshot_tests.rs](crates/pa-daemon/src/worker/update_snapshot_tests.rs)
- [crates/pa-daemon/tests/agent_family_e2e.rs](crates/pa-daemon/tests/agent_family_e2e.rs)
- [crates/pa-daemon/tests/agents_view_roster_e2e.rs](crates/pa-daemon/tests/agents_view_roster_e2e.rs)
- [crates/pa-daemon/tests/idle_passivation_e2e.rs](crates/pa-daemon/tests/idle_passivation_e2e.rs)
- [crates/pa-daemon/tests/rlm_children_e2e.rs](crates/pa-daemon/tests/rlm_children_e2e.rs)
- [crates/pa-daemon/tests/rlm_children_parent_death_e2e.rs](crates/pa-daemon/tests/rlm_children_parent_death_e2e.rs)
- [crates/pa-daemon/tests/rlm_children_replacement_e2e.rs](crates/pa-daemon/tests/rlm_children_replacement_e2e.rs)
- [crates/pa-daemon/tests/rlm_spawn_replacement_e2e.rs](crates/pa-daemon/tests/rlm_spawn_replacement_e2e.rs)
- [crates/pa-daemon/tests/stale_lease_release_e2e.rs](crates/pa-daemon/tests/stale_lease_release_e2e.rs)
- [crates/pa-daemon/tests/supervisor_restart_e2e/main.rs](crates/pa-daemon/tests/supervisor_restart_e2e/main.rs)
- [crates/pa-perf/Cargo.toml](crates/pa-perf/Cargo.toml)
- [crates/pa-perf/README.md](crates/pa-perf/README.md)
- [crates/pa-perf/src/bench/mod.rs](crates/pa-perf/src/bench/mod.rs)
- [crates/pa-perf/src/bench/pty.rs](crates/pa-perf/src/bench/pty.rs)
- [crates/pa-perf/src/bench/runner.rs](crates/pa-perf/src/bench/runner.rs)
- [crates/pa-perf/src/corpus/artifacts.rs](crates/pa-perf/src/corpus/artifacts.rs)
- [crates/pa-perf/src/corpus/mod.rs](crates/pa-perf/src/corpus/mod.rs)
- [crates/pa-perf/src/corpus/rows.rs](crates/pa-perf/src/corpus/rows.rs)
- [crates/pa-perf/src/report.rs](crates/pa-perf/src/report.rs)
- [crates/pa-perf/tests/corpus_verification.rs](crates/pa-perf/tests/corpus_verification.rs)
- [crates/pa-perf/tests/report_regression.rs](crates/pa-perf/tests/report_regression.rs)
- [crates/pa-tui/tests/agents_view_catalog_settle_carry.rs](crates/pa-tui/tests/agents_view_catalog_settle_carry.rs)
- [crates/pa-tui/tests/agents_view_click_headless.rs](crates/pa-tui/tests/agents_view_click_headless.rs)
- [crates/pa-tui/tests/agents_view_hover_headless.rs](crates/pa-tui/tests/agents_view_hover_headless.rs)
- [crates/pa-tui/tests/agents_view_incident_notice_e2e.rs](crates/pa-tui/tests/agents_view_incident_notice_e2e.rs)
- [crates/pa-tui/tests/agents_view_saved_catalog_failure.rs](crates/pa-tui/tests/agents_view_saved_catalog_failure.rs)
- [crates/pa-tui/tests/agents_view_wait_render_barrier.rs](crates/pa-tui/tests/agents_view_wait_render_barrier.rs)
- [crates/pa-tui/tests/bash_bang_headless.rs](crates/pa-tui/tests/bash_bang_headless.rs)
- [crates/pa-tui/tests/chat_open_first_frame_headless.rs](crates/pa-tui/tests/chat_open_first_frame_headless.rs)
- [crates/pa-tui/tests/daemon_shutdown_reconnect_headless.rs](crates/pa-tui/tests/daemon_shutdown_reconnect_headless.rs)

</details>



## Purpose and Scope

Testing spans isolated kernel lifecycle checks, real-daemon integration tests, and an offline performance harness that drives the release CLI through a pseudo-terminal. The supplied test examples cover daemon protocol traffic over Unix sockets, RLM child sessions and messaging, worker passivation and wake-up, kernel stop-and-revive behavior, and TUI performance scenarios. [crates/pa-daemon/tests/agent_family_e2e.rs:1-4]() [crates/pa-daemon/tests/rlm_children_e2e.rs:1-4]() [crates/pa-daemon/tests/idle_passivation_e2e.rs:1-12]() [crates/pa-core/tests/kernel_stop_revive.rs:15-17]() [crates/pa-perf/README.md:3-17]()

This page describes the test mechanisms visible in the supplied files. It does not infer details of test suites whose implementations were not provided. Sources: [crates/pa-daemon/tests/agent_family_e2e.rs:1-4]() [crates/pa-daemon/tests/rlm_children_e2e.rs:1-4]() [crates/pa-daemon/tests/idle_passivation_e2e.rs:1-12]() [crates/pa-core/tests/kernel_stop_revive.rs:15-17]() [crates/pa-perf/README.md:3-17]()

---

## Unit and Component-Level Tests

The available examples include tests focused on kernel provisioner behavior. `stop_kernel_flushes_the_snapshot_and_the_next_ensure_revives_it` checks that `stop_kernel` releases the manager, writes `kernel-state.dill`, and that a subsequent `ensure` restores a variable into the revived kernel. [crates/pa-core/tests/kernel_stop_revive.rs:55-103]()

The same test file covers an idle stop, where `stop_kernel` is called before a kernel exists and a later `ensure` can still execute code. It also sets up a held `rlm.find_models` host request to test that revival waits for an in-flight stop rather than booting while the prior kernel is draining host work. [crates/pa-core/tests/kernel_stop_revive.rs:105-180]()

These tests are Unix-only because the target uses `/bin/sh` interpreter wrappers and Unix file permissions. They use `PA_CORE_KERNEL_PYTHON` when configured, otherwise look for the default kernel virtual-environment interpreter; if neither is available, the live test returns after printing a skip note. [crates/pa-core/tests/kernel_stop_revive.rs:10-13]() [crates/pa-core/tests/kernel_stop_revive.rs:29-52]()

Sources: [crates/pa-core/tests/kernel_stop_revive.rs:10-13]() [crates/pa-core/tests/kernel_stop_revive.rs:29-52]() [crates/pa-core/tests/kernel_stop_revive.rs:55-180]()

---

## Headless TUI and PTY Performance Tests

`pa-perf` is a development and CI crate for generating realistic agent-directory state and measuring interactive surfaces through the real release binary, `target/release/prime-agent`. It is not a shipped product dependency, and the harness explicitly avoids benchmarking provider or LLM paths. [crates/pa-perf/README.md:3-17]()

The PTY harness creates a pseudo-terminal, starts the product child in a new session without a controlling terminal, and connects the PTY slave to the child’s standard input, output, and error. It collects output from the master and parses it with a `vt100` screen model. Literal output needles are suitable for paints that appear in the byte stream; screen-model checks support rendered content that may only be visible as changed terminal cells. [crates/pa-perf/src/bench/pty.rs:1-4]() [crates/pa-perf/src/bench/pty.rs:30-49]() [crates/pa-perf/src/bench/pty.rs:51-100]()

`PtyChild::wait_from` waits for a needle after a stream mark and reports the PTY tail on timeout or premature child exit. The pump uses `poll(2)` and answers the terminal capability probe once, making that probe deterministic across runs. [crates/pa-perf/src/bench/pty.rs:15-19]() [crates/pa-perf/src/bench/pty.rs:122-178]()

The scenario set includes cold and warm startup/readiness, agents-view population, session open and switch, `@` completion, transcript paging and top-of-transcript fetch, and idle resource cost. The runner restores the manifest baseline before each launch, runs one discarded warm-up before sampling, and writes scenario results as JSON. [crates/pa-perf/src/bench/mod.rs:9-46]() [crates/pa-perf/src/bench/mod.rs:48-83]() [crates/pa-perf/src/bench/runner.rs:132-182]()

### Diagram: Performance Scenario From User Action to Measured Result

```mermaid
flowchart LR
    action["Scenario trigger"]
    runner["runner::launch"]
    pty["PtyChild::spawn"]
    pump["PtyChild::pump"]
    observable["Byte needle or vt100 screen predicate"]
    measured["Measured mark and timing series"]
    output["BenchResult JSON"]

    action --> runner
    runner --> pty
    pty --> pump
    pump --> observable
    observable --> measured
    measured --> output
```

Sources: [crates/pa-perf/src/bench/mod.rs:9-11]() [crates/pa-perf/src/bench/runner.rs:132-182]() [crates/pa-perf/src/bench/runner.rs:185-191]() [crates/pa-perf/src/bench/pty.rs:30-49]() [crates/pa-perf/src/bench/pty.rs:122-178]()

The benchmark environment is deliberately constrained: `child_env` sets `PRIME_AGENT_CODING_AGENT_DIR`, disables tracking, configures terminal identity, and carries selected ambient variables such as `PATH`, `HOME`, `TMPDIR`, and `PI_PACKAGE_DIR`. The runner resolves the binary and corpus paths before launching from the generated project directory. [crates/pa-perf/src/bench/runner.rs:84-107]() [crates/pa-perf/src/bench/runner.rs:110-129]()

Sources: [crates/pa-perf/src/bench/runner.rs:84-107]() [crates/pa-perf/src/bench/runner.rs:110-129]()

---

## Supervisor Lifecycle, Passivation, and Recovery E2E

The daemon integration examples spawn the actual `pa-daemon supervisor` binary with a test socket and isolated agent directory. The tests wait for the Unix socket, connect a JSONL client, and send commands using an envelope whose protocol name is `prime-agent.daemon` and version is `7`. [crates/pa-daemon/tests/agent_family_e2e.rs:81-117]() [crates/pa-daemon/tests/agent_family_e2e.rs:120-148]() [crates/pa-daemon/tests/rlm_children_e2e.rs:54-83]() [crates/pa-daemon/tests/rlm_children_e2e.rs:85-123]()

The tests own spawned supervisor processes through small RAII wrappers. Their `Drop` implementations kill and wait for the child process; the test launchers also set a shortened supervisor-lost exit interval so worker processes do not linger after supervisor teardown. [crates/pa-daemon/tests/agent_family_e2e.rs:43-54]() [crates/pa-daemon/tests/agent_family_e2e.rs:81-107]() [crates/pa-daemon/tests/rlm_children_e2e.rs:39-50]() [crates/pa-daemon/tests/rlm_children_e2e.rs:54-83]()

The passivation e2e drives the supervisor’s passivation request directly using the child worker’s persisted token. Its file documents the boundary between this gate-fast direct flow, unit coverage for worker-side idle-window and park-arm logic, and a timed VM census for the real settings-driven threshold. It also skips the live path when no suitable kernel Python is found. [crates/pa-daemon/tests/idle_passivation_e2e.rs:1-12]() [crates/pa-daemon/tests/idle_passivation_e2e.rs:127-151]()

Sources: [crates/pa-daemon/tests/agent_family_e2e.rs:43-54]() [crates/pa-daemon/tests/agent_family_e2e.rs:81-148]() [crates/pa-daemon/tests/rlm_children_e2e.rs:39-50]() [crates/pa-daemon/tests/rlm_children_e2e.rs:54-123]() [crates/pa-daemon/tests/idle_passivation_e2e.rs:1-12]() [crates/pa-daemon/tests/idle_passivation_e2e.rs:127-151]()

---

## Protocol Breadth and RLM Child Suites

The daemon e2e clients exercise the supervisor wire protocol using JSONL: each command is serialized as one line, written to the Unix socket, and responses are read and matched by request ID. The RLM child suite describes coverage of child spawn, roster listing, collection, deletion, and session creation against the real supervisor and worker processes. [crates/pa-daemon/tests/rlm_children_e2e.rs:1-4]() [crates/pa-daemon/tests/rlm_children_e2e.rs:85-123]() [crates/pa-daemon/tests/rlm_children_e2e.rs:125-177]()

The agent-family e2e exercises parent-to-child delivery using name, RLM child ID, and persisted session ID forms, then checks the child-to-parent reply path. Its client sends protocol-version-7 command envelopes and reads responses by ID, while the test obtains the parent worker’s authentication token from its persisted descriptor. [crates/pa-daemon/tests/agent_family_e2e.rs:1-4]() [crates/pa-daemon/tests/agent_family_e2e.rs:58-79]() [crates/pa-daemon/tests/agent_family_e2e.rs:120-181]()

At the host boundary, `RlmSpawnRequest` is the validated request handed to the child-session host; the module documents the `rlm.*` bridge and distinguishes locally validated request shapes from host-owned operations such as spawn, roster, and collection. [crates/pa-core/src/session_engine/rlm_host.rs:1-11]() [crates/pa-core/src/session_engine/rlm_host.rs:134-152]()

### Diagram: RLM E2E Natural-Language Checks and Code Entities

```mermaid
flowchart LR
    parentSend["Parent sends agent message"]
    familyTest["agent_family_e2e.rs"]
    hostBridge["register_agent_message_host_handlers"]
    childReply["Child replies to parent"]

    spawnCheck["Spawn and collect child session"]
    childrenTest["rlm_children_e2e.rs"]
    request["RlmSpawnRequest"]
    host["RlmSubagentHost"]

    parentSend --> familyTest
    familyTest --> hostBridge
    hostBridge --> childReply

    spawnCheck --> childrenTest
    childrenTest --> request
    request --> host
```

Sources: [crates/pa-daemon/tests/agent_family_e2e.rs:1-4]() [crates/pa-daemon/tests/agent_family_e2e.rs:32-40]() [crates/pa-daemon/tests/rlm_children_e2e.rs:1-4]() [crates/pa-daemon/tests/rlm_children_e2e.rs:32-36]() [crates/pa-core/src/session_engine/rlm_host.rs:1-11]() [crates/pa-core/src/session_engine/rlm_host.rs:134-152]()

Sources: [crates/pa-daemon/tests/agent_family_e2e.rs:1-4]() [crates/pa-daemon/tests/rlm_children_e2e.rs:1-4]() [crates/pa-core/src/session_engine/rlm_host.rs:1-11]()

---

## Kernel Lifecycle and Snapshot Tests

`kernel_stop_revive.rs` tests the `IpythonKernelProvisioner` lifecycle using the real kernel Python interpreter when available. In the snapshot-and-revive case, the test executes `marker = 2483`, requests a snapshotting `stop_kernel`, checks that the manager has been released and `kernel-state.dill` exists, then calls `ensure` and verifies that evaluating `marker` returns `2483`. [crates/pa-core/tests/kernel_stop_revive.rs:55-103]()

A separate test registers an `rlm.find_models` host handler that blocks on a watch channel. The test uses this held request as an ordering barrier to verify revival waits for the in-flight stop to finish draining host work. [crates/pa-core/tests/kernel_stop_revive.rs:138-180]()

### Diagram: Kernel Stop and Revival Test Mapping

```mermaid
flowchart LR
    preserve["Preserve namespace across kernel stop"]
    test["stop_kernel_flushes_the_snapshot_and_the_next_ensure_revives_it"]
    provisioner["IpythonKernelProvisioner"]
    stop["stop_kernel"]
    ensure["ensure"]
    snapshot["kernel-state.dill"]
    restored["marker evaluates to 2483"]

    preserve --> test
    test --> provisioner
    provisioner --> stop
    stop --> snapshot
    snapshot --> ensure
    ensure --> restored
```

Sources: [crates/pa-core/tests/kernel_stop_revive.rs:55-103]()

Sources: [crates/pa-core/tests/kernel_stop_revive.rs:55-103]()

---

## Golden Replay, Perf Corpus, and Testdata Fixtures

The supplied files do not show the implementation of a golden replay test suite, so this page does not specify its cases or replay contract. The visible fixture mechanism is the `pa-perf` corpus generator: it writes realistic product-layout state under an isolated output directory, including sessions, archived sessions, a project tree, an RLM ledger, and optional session artifacts. [crates/pa-perf/README.md:20-50]()

The generator uses product types and serializers for session entries rather than hand-copied JSON. `rows.rs` builds session records from `SessionEntry`, `session_header_line`, and `pa-types` message and session types. [crates/pa-perf/README.md:46-50]() [crates/pa-perf/src/corpus/rows.rs:1-19]()

`CorpusOptions` exposes profile and size controls for sessions, rows, child sessions, tree depth and fanout, archive entries, project files, artifacts, cache mode, and seed. The manifest records paths, counts, generated files, and marker strings used by benchmark scenarios. [crates/pa-perf/src/corpus/mod.rs:21-59]() [crates/pa-perf/src/corpus/mod.rs:62-102]() [crates/pa-perf/src/corpus/mod.rs:135-194]()

`sample_runs` restores the corpus manifest baseline before each run, including the discarded warm-up. This prevents writes from an earlier product launch from contaminating subsequent samples. [crates/pa-perf/src/bench/runner.rs:156-182]()

### Diagram: Corpus Fixture Generation and Benchmark Consumption

```mermaid
flowchart LR
    options["CorpusOptions"]
    generate["corpus generate pass"]
    rows["rows.rs product serializers"]
    artifacts["artifacts and subagent layout"]
    manifest["corpus.json Manifest"]
    restore["runner::restore baseline"]
    scenario["runner scenario launch"]
    result["BenchResult"]

    options --> generate
    generate --> rows
    generate --> artifacts
    rows --> manifest
    artifacts --> manifest
    manifest --> restore
    restore --> scenario
    scenario --> result
```

Sources: [crates/pa-perf/src/corpus/mod.rs:1-19]() [crates/pa-perf/src/corpus/mod.rs:71-102]() [crates/pa-perf/src/corpus/mod.rs:135-148]() [crates/pa-perf/src/corpus/rows.rs:1-19]() [crates/pa-perf/src/bench/runner.rs:156-182]() [crates/pa-perf/src/bench/mod.rs:85-109]()

Sources: [crates/pa-perf/README.md:20-50]() [crates/pa-perf/src/corpus/mod.rs:135-194]() [crates/pa-perf/src/corpus/rows.rs:1-19]()

---

## Recovery Journals and Durable Test State

The daemon journal module provides append-only record helpers for recovery state. `append_record` and `append_records` serialize JSONL records and call `pa_core::platform::fsync`; `rewrite_records` writes a temporary journal and renames it into place. `decode_journal_lines` treats incomplete trailing data differently from invalid complete records, allowing a truncated final fragment to be skipped during recovery. [crates/pa-daemon/src/journal.rs:24-64]() [crates/pa-daemon/src/journal.rs:77-116]()

Journal ownership is guarded by a stable `.writer-lock` sidecar. `journal_write_owner` acquires an exclusive file lock, and `JournalWriteOwner::drop` attempts to unlock it. These mechanisms provide durable state and single-writer coordination for recovery-related code; the provided excerpt does not identify a particular test suite that exercises them. [crates/pa-daemon/src/journal.rs:119-151]()

Sources: [crates/pa-daemon/src/journal.rs:24-64]() [crates/pa-daemon/src/journal.rs:77-116]() [crates/pa-daemon/src/journal.rs:119-151]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/windows-runtime-triage.yml](.github/workflows/windows-runtime-triage.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/pa-cli/tests/installer_platform_map.rs](crates/pa-cli/tests/installer_platform_map.rs)
- [crates/pa-cli/tests/release_workflow.rs](crates/pa-cli/tests/release_workflow.rs)
- [crates/pa-core/Cargo.toml](crates/pa-core/Cargo.toml)
- [crates/pa-daemon/Cargo.toml](crates/pa-daemon/Cargo.toml)
- [crates/pa-daemon/src/rlm_children.rs](crates/pa-daemon/src/rlm_children.rs)
- [crates/pa-daemon/src/rlm_children/host.rs](crates/pa-daemon/src/rlm_children/host.rs)
- [crates/pa-daemon/src/rlm_children/lifecycle.rs](crates/pa-daemon/src/rlm_children/lifecycle.rs)
- [crates/pa-daemon/src/rlm_children/registry.rs](crates/pa-daemon/src/rlm_children/registry.rs)
- [crates/pa-daemon/src/rlm_children/usage_emit_tests.rs](crates/pa-daemon/src/rlm_children/usage_emit_tests.rs)
- [crates/pa-daemon/src/rlm_children/watch_tests.rs](crates/pa-daemon/src/rlm_children/watch_tests.rs)
- [crates/pa-tui/Cargo.toml](crates/pa-tui/Cargo.toml)
- [install.ps1](install.ps1)
- [scripts/release/fold_changelog.py](scripts/release/fold_changelog.py)
- [scripts/release/test_windows_channel_fallback.ps1](scripts/release/test_windows_channel_fallback.ps1)
- [scripts/release/test_windows_install.ps1](scripts/release/test_windows_install.ps1)

</details>



## Purpose and Scope

This page defines Prime Agent terms and maps them to code entities where the supplied source excerpts provide a verifiable pointer. It focuses on the daemon-backed worker model, RLM child sessions, durable harness state, and related session concepts. The available excerpts do not include definitions for every subsystem named in the glossary, so some entries identify the term’s role without asserting implementation details that cannot be verified here. [README.md:36-68]()

Sources: [README.md:36-68]()

---

## Daemon Topology and Worker Lifecycle

These terms describe the background execution model and RLM child-session lifecycle. Prime Agent documents daemon-backed sessions as continuing after terminal disconnection and being available for later reattachment. [README.md:59-67]()

### Supervisor

The **supervisor** is the daemon-side coordination surface used to create and address sessions. In the RLM child-session implementation, `SupervisorChildSessions` implements `RlmSubagentHost`; its host operations use a `SupervisorLink` and daemon commands to create and manage child sessions. [crates/pa-daemon/src/rlm_children.rs:1-5]()

### Worker

A **worker** is the process that runs a session. RLM child sessions run in separate supervised worker processes in the Rust implementation, rather than in-process inside the parent worker. Child creation sends a `DaemonCommand::Create` with resident lifecycle metadata through the supervisor. [crates/pa-daemon/src/rlm_children.rs:1-5]()[crates/pa-daemon/src/rlm_children/lifecycle.rs:57-86]()

### Resident worker

A **resident worker** is a worker associated with a resident session lifecycle. RLM child creation sets `lifecycle: Some(DaemonSessionLifecycle::Resident)` when issuing the create command. The available excerpts do not define the full worker registry or residency state machine. [crates/pa-daemon/src/rlm_children/lifecycle.rs:135-149]()

### Passivation

**Passivation** is the transition that releases a worker while retaining a durable way to address its session. The RLM child code explicitly distinguishes a spawn-time live session ID, which stops resolving after worker passivation, from a durable selector based on the persisted session ID or RLM child ID. The supplied excerpts do not show the passivation implementation itself. [crates/pa-daemon/src/rlm_children.rs:125-131]()

### Adoption

**Adoption** refers to a supervisor recovering or taking responsibility for existing worker/session state. The supplied source excerpts do not include the adoption implementation, so they do not establish its exact startup procedure or recovery rules.

### Lease

A **lease** is a coordination term for time-bounded ownership or liveness. The supplied source excerpts do not include a lease type or implementation, so no code-level behavior is asserted here.

### Descriptor

A **descriptor** is a term for a persisted record describing a worker or session. The supplied excerpts do not include a descriptor definition or persistence path, so this page does not specify its fields or lifecycle.

### Code entity map: daemon child-session creation

This diagram connects the RLM child-session flow described in the implementation to its code entities. [crates/pa-daemon/src/rlm_children.rs:1-5]()[crates/pa-daemon/src/rlm_children/host.rs:80-153]()[crates/pa-daemon/src/rlm_children/lifecycle.rs:57-157]()

```mermaid
flowchart LR
    "rlm.spawn" --> "RlmSubagentHost"
    "RlmSubagentHost" --> "SupervisorChildSessions::spawn"
    "SupervisorChildSessions::spawn" --> "create_child"
    "create_child" --> "DaemonCommand::Create"
    "DaemonCommand::Create" --> "DaemonSessionLifecycle::Resident"
    "DaemonCommand::Create" --> "supervised child worker"
```

Sources: [crates/pa-daemon/src/rlm_children.rs:1-5](), [crates/pa-daemon/src/rlm_children/host.rs:80-153](), [crates/pa-daemon/src/rlm_children/lifecycle.rs:57-157]()

---

## Turn Execution and Context Management

These terms concern how an agent receives work, manages context, and carries progress across turns. Prime Agent describes automatic compaction and persistent goals as mechanisms for long-running work, but the supplied excerpts do not include the turn queue or compaction implementation. [README.md:59-68]()

### Steering vs. follow-up

**Steering** and **follow-up** are distinct input lanes: steering redirects or interrupts active work, while follow-up input is deferred for later execution. The supplied excerpts do not show the queue types or admission rules, so this glossary does not specify their ordering or turn-boundary behavior.

### Compaction

**Compaction** is context management that summarizes or reduces conversation history to help work continue within model context limits. Prime Agent identifies automatic compaction as a long-running-work capability. The supplied excerpts do not show compaction functions, cut points, or session-window behavior. [README.md:65-68]()

### Semantic edges

**Semantic edges** are recorded relationships between meaningful session events or entities. The RLM child implementation imports `SemanticEdgeIdentity`, `SemanticEdgeLedgerEvent`, and `SemanticEdgeRecorder` in its watcher tests, and uses `ChildCancelledReason` in child lifecycle and registry code. The supplied excerpts establish those code-level names, but not the complete edge schema or recording rules. [crates/pa-daemon/src/rlm_children/watch_tests.rs:1-5]()[crates/pa-daemon/src/rlm_children/lifecycle.rs:1-5]()[crates/pa-daemon/src/rlm_children/registry.rs:12-13]()

### Refine (`/refine`)

**Refine** is the harness-improvement workflow that reviews a trajectory and may apply small, evidence-backed updates to supplemental harness state. It does not rewrite the immutable base system prompt, and recorded snapshots support rollback. [README.md:61-64]()

Sources: [README.md:61-68](), [crates/pa-daemon/src/rlm_children/watch_tests.rs:1-5](), [crates/pa-daemon/src/rlm_children/lifecycle.rs:1-5](), [crates/pa-daemon/src/rlm_children/registry.rs:12-13]()

---

## Subagents and Protocols (RLM & Harness)

This group covers recursive subagents, durable harness state, and adjacent protocol and session vocabulary.

### RLM (Recursive Language Model)

A **Recursive Language Model (RLM)** treats context as a variable and invokes tools such as subagents programmatically from a persistent REPL. In Prime Agent, `rlm.spawn(...)` creates child agents whose results can be collected programmatically. [README.md:36-39]()[README.md:59-63]()

On the Rust daemon side, `RlmSubagentHost` is the host seam for operations including `spawn`, `create_session`, `list_subagents`, `delete_subagent`, `collect`, and `rename`. `SupervisorChildSessions` implements that trait. [crates/pa-daemon/src/rlm_children.rs:1-5]()[crates/pa-daemon/src/rlm_children/host.rs:1-4]()[crates/pa-daemon/src/rlm_children/host.rs:80-83]()

### Continual Harness

The **Continual Harness** is durable supplemental state: prompts, memories, skill descriptions, and reusable subagent specifications that can be refined through small, evidence-backed updates. That state is local to the session by default. [README.md:36-40]()

### Ledger

In the RLM child-session implementation, a **ledger** records semantic events associated with child activity; the child host comments that its spawn record reads a run tag from runtime metadata. The available excerpts do not show the ledger’s complete event schema or persistence behavior. [crates/pa-daemon/src/rlm_children/host.rs:125-135]()

### Quiescence barrier

A **quiescence barrier** is a coordination condition used to avoid treating child work as fully settled while terminal notices or other owed work remain. `ChildRecord` documents that its `settled` flag is set only after terminal-notice delivery, and that the quiescence predicate waits out that notice window. The supplied excerpt does not include the full predicate. [crates/pa-daemon/src/rlm_children.rs:150-166]()

### ACP

**ACP** is listed in the broader project vocabulary as an agent-client protocol. The supplied source excerpts do not include ACP transport code or wire definitions, so this page does not describe its message flow or implementation.

### MCP

**MCP** is listed in the broader project vocabulary as the Model Context Protocol for external tool and plugin integration. The supplied excerpts do not include MCP manager or transport code, so this page does not assert its implementation details.

### Scoped models

A **scoped model** is a model selection constrained to a particular execution context or policy. For RLM child creation, the host resolves the child model while enforcing the daemon’s `allowedModels` allowlist; a refused model can also be recorded through refusal telemetry. [crates/pa-daemon/src/rlm_children/host.rs:16-52]()

### Heartbeat

A **heartbeat** is a periodic wake-up mechanism associated with background or scheduled work. Prime Agent identifies heartbeats and schedules as capabilities for keeping long-running work moving. The supplied excerpts do not show the heartbeat scheduler implementation. [README.md:65-68]()

### Roster

A **roster** is the view of tracked child agents and their activity. The child-session code maintains `ChildRecord` entries, uses roster-oriented status, and documents roster rows as carrying a compact answer preview. The supplied excerpts do not show the complete roster protocol or all roster consumers. [crates/pa-daemon/src/rlm_children.rs:150-172]()[crates/pa-daemon/src/rlm_children/registry.rs:25-46]()

### Session tree

A **session tree** is the lineage of sessions and branches, including parent-child relationships. For RLM child creation, the child’s runtime metadata can include `parentSessionId` and `parentSessionFile`; its configuration can include `parentSessionPath`. The supplied excerpts do not define general session-tree navigation. [crates/pa-daemon/src/rlm_children/lifecycle.rs:87-123]()

### Code entity map: RLM child admission, tracking, and results

The diagram maps user-facing RLM concepts to the concrete host and child-record entities shown in the supplied excerpts. [README.md:36-39]()[crates/pa-daemon/src/rlm_children.rs:13-22]()[crates/pa-daemon/src/rlm_children/host.rs:80-153]()[crates/pa-daemon/src/rlm_children/lifecycle.rs:57-157]()

```mermaid
flowchart TD
    "prompt-as-a-variable" --> "persistent Python REPL"
    "rlm.spawn" --> "RlmSpawnRequest"
    "RlmSpawnRequest" --> "SupervisorChildSessions::spawn"
    "SupervisorChildSessions::spawn" --> "resolve_child_model_allowlisted"
    "SupervisorChildSessions::spawn" --> "create_child"
    "create_child" --> "DaemonCommand::Create"
    "create_child" --> "runtime_metadata"
    "DaemonCommand::Create" --> "CreatedChild"
    "CreatedChild" --> "ChildRecord"
    "ChildRecord" --> "collect result and roster status"
```

Sources: [README.md:36-39](), [crates/pa-daemon/src/rlm_children.rs:13-22](), [crates/pa-daemon/src/rlm_children/host.rs:80-153](), [crates/pa-daemon/src/rlm_children/lifecycle.rs:17-45](), [crates/pa-daemon/src/rlm_children/lifecycle.rs:57-157]()

Sources: [README.md:36-68](), [crates/pa-daemon/src/rlm_children.rs:1-22](), [crates/pa-daemon/src/rlm_children.rs:115-172](), [crates/pa-daemon/src/rlm_children/host.rs:16-52](), [crates/pa-daemon/src/rlm_children/host.rs:80-153](), [crates/pa-daemon/src/rlm_children/lifecycle.rs:57-157](), [crates/pa-daemon/src/rlm_children/registry.rs:25-46](), [crates/pa-daemon/src/rlm_children/watch_tests.rs:1-5]()