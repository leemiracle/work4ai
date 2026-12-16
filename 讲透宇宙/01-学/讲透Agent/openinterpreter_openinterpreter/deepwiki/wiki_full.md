# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [codex-rs/BUILD.bazel](codex-rs/BUILD.bazel)
- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)
- [codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__mixed_url_markdown_wraps_prose_without_splitting_words_snapshot.snap](codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__mixed_url_markdown_wraps_prose_without_splitting_words_snapshot.snap)
- [docs.json](docs.json)
- [docs/authentication.md](docs/authentication.md)
- [docs/cli-reference.md](docs/cli-reference.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/deepseek.md](docs/deepseek.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/harness.md](docs/harness.md)
- [docs/install.md](docs/install.md)
- [docs/kimi-k3.md](docs/kimi-k3.md)
- [docs/license.md](docs/license.md)
- [docs/models.md](docs/models.md)
- [docs/open-source-fund.md](docs/open-source-fund.md)
- [docs/providers.md](docs/providers.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/sandbox.md](docs/sandbox.md)
- [docs/windows.md](docs/windows.md)
- [docs/zai-glm.md](docs/zai-glm.md)
- [justfile](justfile)
- [tools/argument-comment-lint/README.md](tools/argument-comment-lint/README.md)
- [tools/argument-comment-lint/lint_aspect.bzl](tools/argument-comment-lint/lint_aspect.bzl)
- [tools/argument-comment-lint/run-prebuilt-linter.py](tools/argument-comment-lint/run-prebuilt-linter.py)
- [tools/argument-comment-lint/run.py](tools/argument-comment-lint/run.py)
- [tools/argument-comment-lint/src/bin/argument-comment-lint.rs](tools/argument-comment-lint/src/bin/argument-comment-lint.rs)
- [tools/argument-comment-lint/test_wrapper_common.py](tools/argument-comment-lint/test_wrapper_common.py)
- [tools/argument-comment-lint/wrapper_common.py](tools/argument-comment-lint/wrapper_common.py)

</details>



Open Interpreter is a high-level coding agent designed to run complex technical tasks by executing code locally on your machine. Originally a fork of **OpenAI Codex**, this implementation focuses on emulating advanced agent harnesses to achieve high performance even with low-cost models. It provides a robust, local-first environment for AI-driven automation, software engineering, and system administration.

## System Architecture

Open Interpreter is built primarily in **Rust** for performance, safety, and cross-platform sandboxing capabilities. The architecture is split between a powerful core library and multiple user-facing interfaces.

### From Natural Language to Code Execution
The following diagram illustrates how a user's natural language request flows through the system's major code entities to result in a tool execution (like a shell command).

```mermaid
graph TD
    User["User Input"] --> CLI["MultitoolCli (cli/src/main.rs)"]
    CLI --> TUI["TuiCli (tui/src/lib.rs)"]
    TUI --> TM["ThreadManager (core/src/lib.rs)"]
    TM --> CT["CodexThread (core/src/lib.rs)"]
    CT --> MC["ModelClient (core/src/lib.rs)"]
    MC --> LLM["LLM Provider (OpenAI/Anthropic/etc.)"]
    LLM --> TR["ToolRegistry (core/src/lib.rs)"]
    TR --> SE["Shell Tool (core/src/lib.rs)"]
    SE --> Sandbox["Sandboxing (core/src/lib.rs)"]
```
Sources: [codex-rs/cli/src/main.rs:109-124](), [codex-rs/core/src/lib.rs:123-125](), [codex-rs/core/src/lib.rs:28-30](), [codex-rs/core/src/lib.rs:190-191](), [codex-rs/core/src/lib.rs:154-154](), [codex-rs/core/src/lib.rs:146-146](), [codex-rs/core/src/lib.rs:93-93]()

### Major Subsystems
The system is composed of several interlocking layers:

| Layer | Component | Description |
| :--- | :--- | :--- |
| **Interface** | `MultitoolCli` | The primary entry point supporting interactive TUI, `exec`, `mcp`, and `acp` modes. [codex-rs/cli/src/main.rs:109-124]() |
| **Orchestration** | `ThreadManager` | Manages the lifecycle of conversation threads, including persistence and forking. [codex-rs/core/src/lib.rs:123-125]() |
| **Agent Logic** | `CodexThread` | Handles the loop of sending prompts, receiving tool calls, and managing context. [codex-rs/core/src/lib.rs:28-30]() |
| **Execution** | `ToolRegistry` | Dispatches actions to built-in tools (Shell, MCP, Skills). [codex-rs/core/src/lib.rs:154-154]() |
| **Security** | `Sandboxing` | Enforces permissions and restricts code execution via OS-native features. [codex-rs/core/src/lib.rs:93-93]() |

Sources: [codex-rs/cli/src/main.rs:127-217](), [codex-rs/core/src/lib.rs:123-125](), [codex-rs/core/src/lib.rs:28-30](), [codex-rs/core/src/lib.rs:93-93]()

## Monorepo Layout

The project is organized as a monorepo containing the Rust core, multiple SDKs, and various utility packages.

- **`codex-rs/`**: The primary Rust workspace defined in the root `Cargo.toml`. [codex-rs/Cargo.toml:1-132]()
  - **`core/`**: Business logic, thread management, and LLM client. [codex-rs/core/Cargo.toml:4-4]()
  - **`cli/`**: The `codex` / `interpreter` multitool binary. [codex-rs/cli/Cargo.toml:2-2]()
  - **`tui/`**: The terminal user interface built with `ratatui`. [codex-rs/tui/Cargo.toml:2-2]()
  - **`exec/`**: Headless execution logic for automation. [codex-rs/Cargo.toml:48-48]()
  - **`app-server/`**: A JSON-RPC daemon that allows external apps to control the agent. [codex-rs/Cargo.toml:12-12]()
- **`sdk/`**: Contains the official TypeScript and Python SDKs for building applications on top of Open Interpreter.

For a deep dive into the build systems (Cargo, Bazel, pnpm) and Nix integration, see **[Repository Layout and Build System](#1.2)**.

## Core Concepts

### Harness Emulation
Open Interpreter uses different "harnesses" to adapt its behavior to specific models (e.g., `native`, `claude-code`, `kimi-code`). These harnesses define the system prompts and interaction patterns that best leverage a model's capabilities. [README.md:45-66]()

### Local-First State
All session data, logs, and configuration are stored locally under `~/.openinterpreter`. The system uses a SQLite backend via `codex-state` for persistence and rollout files for session resumes. [README.md:93-93](), [codex-rs/cli/src/main.rs:31-32]()

### Security & Sandboxing
Code execution is governed by an execution policy and enforced through platform-specific sandboxes, such as `Bubblewrap` and `Landlock` on Linux, or `Seatbelt` on macOS. [README.md:88-88](), [codex-rs/core/src/lib.rs:58-59]()

### Entity Mapping: Interface to Core
This diagram maps the high-level CLI commands to the internal Rust modules that handle them.

```mermaid
graph LR
    subgraph "CLI Entry (cli/src/main.rs)"
        Exec["Subcommand::Exec"]
        Mcp["Subcommand::Mcp"]
        AppSrv["Subcommand::AppServer"]
        Tui["Default Interactive"]
    end

    subgraph "Core Logic (codex-rs/)"
        Exec --> EX["codex-exec"]
        Mcp --> MCP["codex-mcp"]
        AppSrv --> AS["codex-app-server"]
        Tui --> TUI["codex-tui"]
    end
```
Sources: [codex-rs/cli/src/main.rs:127-217](), [codex-rs/Cargo.toml:1-132]()

## Child Pages

- **[Getting Started](#1.1)**: Installation via shell scripts, choosing providers, and your first interactive session.
- **[Repository Layout and Build System](#1.2)**: Detailed explanation of the monorepo structure, Bazel/Cargo workspaces, and Nix flakes.

Sources: [README.md:29-43](), [codex-rs/Cargo.toml:1-132](), [justfile:1-198]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/repo-checks.yml](.github/workflows/repo-checks.yml)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [codex-rs/BUILD.bazel](codex-rs/BUILD.bazel)
- [codex-rs/product-info/BUILD.bazel](codex-rs/product-info/BUILD.bazel)
- [codex-rs/product-info/Cargo.toml](codex-rs/product-info/Cargo.toml)
- [codex-rs/product-info/src/lib.rs](codex-rs/product-info/src/lib.rs)
- [codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__mixed_url_markdown_wraps_prose_without_splitting_words_snapshot.snap](codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__mixed_url_markdown_wraps_prose_without_splitting_words_snapshot.snap)
- [codex-rs/utils/home-dir/Cargo.toml](codex-rs/utils/home-dir/Cargo.toml)
- [codex-rs/utils/home-dir/src/lib.rs](codex-rs/utils/home-dir/src/lib.rs)
- [codex-rs/windows-sandbox-rs/src/helper_materialization.rs](codex-rs/windows-sandbox-rs/src/helper_materialization.rs)
- [docs.json](docs.json)
- [docs/authentication.md](docs/authentication.md)
- [docs/cli-reference.md](docs/cli-reference.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/deepseek.md](docs/deepseek.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/harness.md](docs/harness.md)
- [docs/install.md](docs/install.md)
- [docs/kimi-k3.md](docs/kimi-k3.md)
- [docs/license.md](docs/license.md)
- [docs/models.md](docs/models.md)
- [docs/open-source-fund.md](docs/open-source-fund.md)
- [docs/providers.md](docs/providers.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/sandbox.md](docs/sandbox.md)
- [docs/windows.md](docs/windows.md)
- [docs/zai-glm.md](docs/zai-glm.md)
- [justfile](justfile)
- [scripts/install/install-open-interpreter.ps1](scripts/install/install-open-interpreter.ps1)
- [scripts/install/install-open-interpreter.sh](scripts/install/install-open-interpreter.sh)
- [scripts/install/install.ps1](scripts/install/install.ps1)
- [scripts/install/install.sh](scripts/install/install.sh)
- [scripts/install/test_install_sh.py](scripts/install/test_install_sh.py)
- [tools/argument-comment-lint/README.md](tools/argument-comment-lint/README.md)
- [tools/argument-comment-lint/lint_aspect.bzl](tools/argument-comment-lint/lint_aspect.bzl)
- [tools/argument-comment-lint/run-prebuilt-linter.py](tools/argument-comment-lint/run-prebuilt-linter.py)
- [tools/argument-comment-lint/run.py](tools/argument-comment-lint/run.py)
- [tools/argument-comment-lint/src/bin/argument-comment-lint.rs](tools/argument-comment-lint/src/bin/argument-comment-lint.rs)
- [tools/argument-comment-lint/test_wrapper_common.py](tools/argument-comment-lint/test_wrapper_common.py)
- [tools/argument-comment-lint/wrapper_common.py](tools/argument-comment-lint/wrapper_common.py)

</details>



Open Interpreter is a coding agent optimized for low-cost models, implemented as a high-performance Rust core (`codex-rs`) with a focus on emulating agent harnesses for maximum performance [README.md:1-48]().

## Installation

Open Interpreter provides automated installation scripts for major platforms and supports manual source builds.

### 1. Shell Scripts (macOS, Linux, Windows)
The primary installation method uses hosted scripts that automate the download of pre-compiled binaries and manage a standalone package layout [docs/install.md:6-20]().

*   **macOS and Linux**: Uses a POSIX-compliant shell script to detect architecture and fetch the release asset [scripts/install/install.sh:1-35]().
*   **Windows**: Uses a PowerShell script to manage installation paths and environment variables [scripts/install/install.ps1:1-9]().

The installation process performs the following steps:
1.  **Version Resolution**: Resolves "latest" or a specific version tag via the GitHub API [scripts/install/install.sh:193-205]().
2.  **Architecture Detection**: Identifies the host OS (Darwin, Linux) and CPU architecture (x86_64, aarch64) to select the correct release asset [scripts/install/test_install_sh.py:21-29]().
3.  **Integrity Check**: Verifies the downloaded archive against SHA-256 digests provided in the release metadata [scripts/install/install.sh:207-260]().
4.  **Local Setup**: Installs the binary to a managed standalone layout under `~/.openinterpreter/packages/standalone` and creates symlinks in `~/.local/bin/interpreter` (on Unix) [scripts/install/install.sh:14-20]().

### 2. Build From Source
For development, the repository provides a script to build the release bundle, which includes the entrypoint and platform-specific helpers [docs/install.md:139-152]().
```bash
./scripts/build-interpreter-release.sh
```
Local development is managed via `just` commands in the `codex-rs` directory [justfile:1-21]().

### Installation Data Flow
The following diagram illustrates the flow from the installation command to a functional binary.

**Installation Process Flow**
```mermaid
graph TD
    User["User Command"] -->|curl/irm| Script["Install Script (install.sh / install.ps1)"]
    Script -->|GET /releases/latest| GitHubAPI["api.github.com"]
    GitHubAPI -->|JSON Metadata| Script
    Script -->|Verify SHA256| DigestCheck{"Checksum Match?"}
    DigestCheck -->|Yes| Extract["Extract to STANDALONE_ROOT"]
    DigestCheck -->|No| Fail["Abort Installation"]
    Extract -->|Symlink| BinPath["$HOME/.local/bin/interpreter"]
    BinPath -->|Run| CodexBinary["codex-rs binary"]
```
Sources: [scripts/install/install.sh:5-21](), [scripts/install/install.sh:193-205](), [scripts/install/install.sh:241-260]()

## First Run and the `interpreter` Command

Once installed, the agent is accessible via the `i` or `interpreter` commands [README.md:43](). The binary identifies its branding (Open Interpreter vs. upstream Codex) via environment variables or the executable name [codex-rs/product-info/src/lib.rs:58-81]().

### Execution Modes
Open Interpreter supports several entry points:
1.  **Interactive TUI**: Started by running `interpreter`. This launches the interactive terminal interface [README.md:43]().
2.  **Non-Interactive Exec**: Triggered via `interpreter exec "prompt"`. This processes a single prompt and returns output [justfile:24-25]().
3.  **ACP Mode**: Run `interpreter acp` to act as an Agent Client Protocol agent for compatible editors [README.md:68-70]().

### Model and Provider Selection
Open Interpreter is designed to switch between different model providers and agent harnesses:
*   **Harness Emulation**: Use `/harness` in the TUI to switch between native, `claude-code`, `kimi-code`, `swe-agent`, and others [README.md:45-64]().
*   **Model Selection**: Use `/model` to switch providers (OpenAI, Bedrock, Ollama, etc.) [README.md:89]().

## System Components Association

The following diagram bridges user-facing commands to the internal Rust entities.

**Command to Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Cmd_I["'interpreter' / 'i'"]
        Cmd_Harness["'/harness'"]
        Cmd_Model["'/model'"]
    end

    subgraph "Code Entity Space"
        Prod_Info["Product::current() (codex-rs/product-info/src/lib.rs)"]
        Helper_Mat["HelperExecutable (codex-rs/windows-sandbox-rs/src/helper_materialization.rs)"]
        Bin_Codex["codex (justfile:20-21)"]
    end

    Cmd_I --> Prod_Info
    Prod_Info --> Bin_Codex
    Cmd_Harness --> Helper_Mat
    Cmd_Model --> Bin_Codex
```
Sources: [codex-rs/product-info/src/lib.rs:47-81](), [codex-rs/windows-sandbox-rs/src/helper_materialization.rs:22-39](), [justfile:20-21]()

## Common First Commands

| Command | Action |
| :--- | :--- |
| `interpreter` | Start an interactive chat session [README.md:43](). |
| `interpreter exec "prompt"` | Run a one-off command without the full TUI [justfile:24-25](). |
| `/harness` | Switch the active agent harness (e.g., `native`, `kimi-code`) [README.md:49-64](). |
| `/model` | Change the active provider or model [README.md:89](). |
| `interpreter update` | Check for and install the latest release [docs/install.md:43](). |
| `interpreter --version` | Verify the installed version [docs/install.md:25](). |

## Maintenance and Updates

Open Interpreter includes self-update logic that checks for new releases on startup [docs/install.md:39-47]().
*   **Update Command**: Running `interpreter update` triggers the standalone update process [docs/install.md:43]().
*   **Logs**: Interactive session logs are stored locally under `~/.openinterpreter/log/` [docs/install.md:155-160]().
*   **Configuration**: User data, including `config.toml`, is kept in `~/.openinterpreter` [README.md:93]().

Sources: [docs/install.md:39-47](), [docs/install.md:155-160](), [README.md:93]()

---

# Page: Repository Layout and Build System

# Repository Layout and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [BUILD.bazel](BUILD.bazel)
- [CHANGELOG.md](CHANGELOG.md)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [SECURITY.md](SECURITY.md)
- [codex-cli/package.json](codex-cli/package.json)
- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server/BUILD.bazel](codex-rs/app-server/BUILD.bazel)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/core/BUILD.bazel](codex-rs/core/BUILD.bazel)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/default.nix](codex-rs/default.nix)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/responses-api-proxy/npm/package.json](codex-rs/responses-api-proxy/npm/package.json)
- [codex-rs/tui/BUILD.bazel](codex-rs/tui/BUILD.bazel)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)
- [codex-rs/utils/cargo-bin/BUILD.bazel](codex-rs/utils/cargo-bin/BUILD.bazel)
- [defs.bzl](defs.bzl)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [package.json](package.json)
- [patches/BUILD.bazel](patches/BUILD.bazel)
- [patches/llvm_windows_arm64_powl.patch](patches/llvm_windows_arm64_powl.patch)
- [patches/llvm_windows_mingw_compat.patch](patches/llvm_windows_mingw_compat.patch)
- [patches/v8_bazel_rules.patch](patches/v8_bazel_rules.patch)
- [patches/v8_module_deps.patch](patches/v8_module_deps.patch)
- [patches/v8_source_portability.patch](patches/v8_source_portability.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [sdk/typescript/jest.config.cjs](sdk/typescript/jest.config.cjs)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [sdk/typescript/tsconfig.json](sdk/typescript/tsconfig.json)
- [third_party/v8/BUILD.bazel](third_party/v8/BUILD.bazel)
- [third_party/v8/README.md](third_party/v8/README.md)
- [workspace_root_test_launcher.bat.tpl](workspace_root_test_launcher.bat.tpl)
- [workspace_root_test_launcher.sh.tpl](workspace_root_test_launcher.sh.tpl)

</details>



Open Interpreter (Codex) uses a polyglot monorepo structure to manage its Rust core, TypeScript SDKs, and various utility tools. The build system is primarily driven by **Cargo** for local Rust development and **Bazel** for hermetic, cross-platform CI and releases.

## Repository Structure

The repository is organized into several high-level directories, with the primary logic residing in `codex-rs/`.

### codex-rs/ (Rust Workspace)
This directory contains the Rust monorepo, managed as a Cargo workspace. It includes over 100 crates ranging from low-level utilities to the primary CLI and TUI. The `Cargo.toml` file lists all member crates [codex-rs/Cargo.toml:1-132]().

*   **`core/`**: The central library containing agent logic, thread management, and model clients [codex-rs/core/src/lib.rs:1-130]().
*   **`cli/`**: The entry point for the `codex` / `interpreter` command [codex-rs/cli/src/main.rs:86-101]().
*   **`tui/`**: The interactive terminal user interface [codex-rs/tui/src/lib.rs:1-18]().
*   **`app-server/`**: The JSON-RPC 2.0 daemon for remote and SDK-based interactions [codex-rs/app-server/Cargo.toml:1-5]().
*   **`utils/`**: A collection of shared logic for absolute paths, PTY handling, and sandbox summaries [codex-rs/Cargo.toml:96-118]().

### Other Directories
*   **`sdk/typescript/`**: Contains the TypeScript SDK for integrating Open Interpreter into Node.js/Web applications [sdk/typescript/package.json:1-22]().
*   **`tools/`**: Internal development tools, such as the `argument-comment-lint` used during CI.

**Sources:** [codex-rs/Cargo.toml:1-132](), [codex-rs/cli/src/main.rs:86-101](), [codex-rs/tui/src/lib.rs:1-18](), [codex-rs/app-server/Cargo.toml:1-5](), [sdk/typescript/package.json:1-22]()

---

## Build Systems

Open Interpreter supports multiple build workflows depending on the environment and target.

### Cargo (Local Development)
For most contributors, Cargo is the primary interface. The workspace uses **Resolver version 2** and targets the **Rust 2024 edition** [codex-rs/Cargo.toml:133-141]().
A `justfile` is provided in the root to wrap common Cargo commands:
*   `just codex`: Runs the CLI.
*   `just test`: Runs tests using `cargo-nextest`.
*   `just write-config-schema`: Generates the JSON schema for `config.toml`.

### Bazel (Hermetic & CI)
Bazel is used for high-fidelity, reproducible builds across Linux, macOS, and Windows. It handles hermetic toolchains for LLVM and Rust [MODULE.bazel:5-26]().

*   **`MODULE.bazel`**: Defines external dependencies, including specific versions of LLVM, `rules_rust`, and `rules_cc` [MODULE.bazel:1-81](). It also pins the `Cargo.lock` file for reproducible dependency resolution [MODULE.bazel:165-185]().
*   **`defs.bzl`**: Contains repository-wide macro definitions for Bazel rules.
*   **Toolchains**: It registers a nightly Rust toolchain (e.g., `nightly/2025-09-18`) to support cutting-edge features while maintaining stability via lockfiles [MODULE.bazel:120-124]().

### Bazel Configuration Flow
The following diagram illustrates how Bazel orchestrates the build process from the workspace definition to the final binary.

**Diagram: Bazel Build Pipeline**
```mermaid
graph TD
    subgraph "Workspace Definition"
        M["MODULE.bazel"] -->|Defines external repos| RR["rules_rust"]
        M -->|Defines external repos| LLVM["LLVM Toolchain"]
        M -->|Pins dependency versions| CL["Cargo.lock"]
    end

    subgraph "Crate Mapping"
        RR -->|rust_binary, rust_library rules in BUILD.bazel| CG["Cargo.toml"]
        CG -->|Generates build targets for each crate| B["BUILD.bazel targets"]
    end

    subgraph "Execution"
        B -- "Compiles codex-rs/core" --> CORE["codex-rs/core"]
        CORE -- "Links with codex-rs/cli" --> CLI["codex-rs/cli"]
        CLI -- "Produces executable" --> BIN["codex binary"]
    end

    subgraph "Linting"
        B -- "Applies rust_clippy_aspect" --> CLIPPY["rust_clippy_aspect"]
    end
```
**Sources:** [MODULE.bazel:1-81](), [MODULE.bazel:120-124](), [MODULE.bazel:165-185](), [codex-rs/core/BUILD.bazel](), [codex-rs/cli/BUILD.bazel]()

---

## Dependency Management

The project distinguishes between Rust dependencies and TypeScript/NPM dependencies.

### Rust Dependencies
Managed via `codex-rs/Cargo.toml`. The workspace uses **dependency inheritance** to ensure version consistency across all crates.
*   **Internal Dependencies**: Crates within the workspace are referenced using relative paths (e.g., `codex-core = { path = "core" }`) [codex-rs/Cargo.toml:146]().
*   **External Dependencies**: Standard crates like `tokio`, `serde`, and `clap` are defined in the workspace root and inherited by member crates [codex-rs/Cargo.toml:215-250](). The `Cargo.lock` file [codex-rs/Cargo.lock:1-448235]() precisely records the versions of all direct and transitive dependencies.

### TypeScript Workspace
TypeScript packages are managed via a `pnpm` workspace. This setup allows the SDK and various CLI wrappers to share local packages without publishing to NPM during development. The `pnpm-workspace.yaml` file defines the workspace roots [pnpm-workspace.yaml:1-5](), and `pnpm-lock.yaml` tracks exact dependency versions [pnpm-lock.yaml:1-100000]().

**Sources:** [codex-rs/Cargo.toml:146](), [codex-rs/Cargo.toml:215-250](), [codex-rs/Cargo.lock:1-448235](), [pnpm-workspace.yaml:1-5](), [pnpm-lock.yaml:1-100000]()

---

## Reproducible Builds & Sandboxing

The repository includes configurations for reproducible environments and security-hardened execution.

### Nix Flake
A `flake.nix` provides a reproducible development shell containing the exact versions of Rust, Bazel, and system libraries (like `openssl` or `zstd`) required for the project [flake.nix:1-100](). The `flake.lock` file ensures that the exact versions of all Nix dependencies are pinned [flake.lock:1-10000]().

### Sandbox Build Integration
The build system must account for platform-specific sandboxing helpers:
*   **Linux**: Uses `bubblewrap` and `landlock`. The `codex-linux-sandbox` crate is a key dependency for `codex-core` [codex-rs/core/Cargo.toml:69]().
*   **Windows**: Integrates with a specialized `codex-windows-sandbox` crate located in `codex-rs/windows-sandbox-rs` [codex-rs/core/Cargo.toml:81]().

**Diagram: System Space to Code Entity Mapping**
This diagram bridges the conceptual "Build System" to the specific code entities that implement it.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        REPRO["Reproducible Build Environment"]
        LINT["Code Quality Enforcement"]
        CROSS["Cross-Platform Binary Targeting"]
        SANDBOX["Platform-Specific Sandboxing"]
    end

    subgraph "Code Entity Space"
        REPRO ---|Defined by| FLAKE_NIX["flake.nix"]
        REPRO ---|Pinned by| FLAKE_LOCK["flake.lock"]
        REPRO ---|Bazel dependency lock| BAZEL_LCK["MODULE.bazel.lock"]
        
        LINT ---|Bazel aspect rule| BAZEL_CLI_ASPECT["rust_clippy_aspect (BUILD.bazel)"]
        LINT ---|Cargo lint config| CARGO_LINT["[lints] workspace = true (Cargo.toml)"]

        CROSS ---|Bazel platform triples| M_BAZEL_PLATFORMS["platform_triples (MODULE.bazel)"]
        CROSS ---|Bazel toolchain definition| LLVM_T["@llvm//toolchain (MODULE.bazel)"]
        CROSS ---|Cargo target dependencies| CARGO_TARGET_DEPS["[target.'cfg(unix)'.dependencies] (Cargo.toml)"]

        SANDBOX ---|Linux sandbox crate| LINUX_SANDBOX_CRATE["codex-linux-sandbox (codex-rs/core/Cargo.toml)"]
        SANDBOX ---|Windows sandbox crate| WINDOWS_SANDBOX_CRATE["codex-windows-sandbox (codex-rs/core/Cargo.toml)"]
    end
```
**Sources:** [flake.nix:1-100](), [flake.lock:1-10000](), [MODULE.bazel.lock:1-1456300](), [codex-rs/core/BUILD.bazel](), [codex-rs/Cargo.toml:15-16](), [MODULE.bazel:169-183](), [MODULE.bazel:120-124](), [codex-rs/core/Cargo.toml:135-137](), [codex-rs/core/Cargo.toml:69](), [codex-rs/core/Cargo.toml:81]()

---

## Key Build Commands

| Goal | Command | Description |
| :--- | :--- | :--- |
| **Standard Run** | `just codex` | Compiles and runs the CLI via Cargo. |
| **Hermetic Run** | `just bazel-codex` | Runs the CLI using the Bazel hermetic toolchain. |
| **Testing** | `just test` | Runs all workspace tests using `nextest`. |
| **Linting** | `just bazel-clippy` | Runs Clippy across the entire workspace via Bazel aspects. |
| **Schema Gen** | `just write-config-schema` | Updates `config.schema.json` from Rust types. |

**Sources:** [codex-rs/cli/src/main.rs:93-108]() (for `MultitoolCli` definition, implying `codex` command), [codex-rs/core/src/bin/config_schema.rs:1-10]() (for schema generation binary)

---

# Page: CLI and User Interfaces

# CLI and User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [codex-cli/scripts/init_firewall.sh](codex-cli/scripts/init_firewall.sh)
- [codex-cli/scripts/run_in_container.sh](codex-cli/scripts/run_in_container.sh)
- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/cli/tests/features.rs](codex-rs/cli/tests/features.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/cli.rs](codex-rs/exec/src/cli.rs)
- [codex-rs/exec/src/cli_tests.rs](codex-rs/exec/src/cli_tests.rs)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/lib.rs](codex-rs/exec/src/lib.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/exec/tests/suite/auth_env.rs](codex-rs/exec/tests/suite/auth_env.rs)
- [codex-rs/exec/tests/suite/resume.rs](codex-rs/exec/tests/suite/resume.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/cli.rs](codex-rs/tui/src/cli.rs)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)
- [codex-rs/utils/cargo-bin/Cargo.toml](codex-rs/utils/cargo-bin/Cargo.toml)
- [codex-rs/utils/cargo-bin/src/lib.rs](codex-rs/utils/cargo-bin/src/lib.rs)

</details>





This page provides an overview of the user-facing entry points for Open Interpreter. The codebase provides three primary modes of interaction: a comprehensive **Multitool CLI**, an interactive **Terminal User Interface (TUI)**, and a non-interactive **Exec Mode** for automation and structured output.

## Interface Architecture Overview

The user interfaces are built on top of the `codex-core` library and communicate with the agent logic either via direct in-process calls or through the `app-server` protocol.

The following diagram maps the relationship between user-facing commands and the internal code entities that handle them:

**Interface Entry Point Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Create a react app'"]
    end

    subgraph "CLI Entry Point (codex-rs/cli)"
        CLI["MultitoolCli (main.rs)"]
        Sub["Subcommand Enum"]
    end

    subgraph "User Interface Space"
        TUI["Interactive TUI (codex-tui)"]
        Exec["Exec Mode (codex-exec)"]
    end

    subgraph "Core Entity Space"
        TM["ThreadManager (codex-core)"]
        AS["AppServerClient (app-server-client)"]
    end

    UserPrompt --> CLI
    CLI --> Sub
    Sub -- "None / Default" --> TUI
    Sub -- "exec / review" --> Exec
    
    TUI --> AS
    Exec --> AS
    AS --> TM
```
Sources: [codex-rs/cli/src/main.rs:74-101](), [codex-rs/core/src/lib.rs:129-130](), [codex-rs/exec/src/lib.rs:19-21]()

---

## Multitool CLI (`codex` / `interpreter`) {#2.1}

The `MultitoolCli` is the primary binary entry point defined in [codex-rs/cli/src/main.rs](). It uses `clap` for argument parsing and dispatches to various specialized subcommands or defaults to the interactive TUI.

*   **Subcommand Dispatch**: The `Subcommand` enum handles routing to specialized modules like `McpCli`, `PluginCli`, and `ExecCli` [codex-rs/cli/src/main.rs:126-218]().
*   **Configuration Overrides**: Global flags like `--model` or `--dangerously-bypass-approvals-and-sandbox` are captured via `CliConfigOverrides` and injected into the core configuration [codex-rs/cli/src/main.rs:111]().
*   **Feature Management**: The `Features` subcommand allows users to inspect and toggle experimental flags defined in the `codex-features` crate [codex-rs/cli/src/main.rs:216]().

For details, see [Multitool CLI (`codex` / `interpreter`)](#2.1).

Sources: [codex-rs/cli/src/main.rs:74-218](), [codex-rs/cli/Cargo.toml:19-51]()

---

## Interactive TUI {#2.2}

The TUI provides a rich, conversational environment for human-AI collaboration. It is implemented in the `codex-tui` crate and utilizes `ratatui` for terminal rendering.

*   **Conversation Surface**: Manages the rendering of `HistoryCell` items, markdown streaming, and syntax highlighting [codex-rs/tui/src/lib.rs:127]().
*   **Input Management**: The `ChatComposer` and `TextArea` handle multi-line user input, slash commands, and file mentions. These are part of the `bottom_pane` and `chatwidget` modules [codex-rs/tui/src/lib.rs:98](), [codex-rs/tui/src/lib.rs:100]().
*   **State Management**: The TUI can run an embedded `app-server` in-process or connect to a remote daemon to manage agent state [codex-rs/tui/src/lib.rs:25-31]().

For details, see [Interactive TUI](#2.2).

Sources: [codex-rs/tui/src/lib.rs:1-18](), [codex-rs/tui/Cargo.toml:1-172](), [codex-rs/tui/src/lib.rs:98](), [codex-rs/tui/src/lib.rs:100]()

---

## Non-Interactive Exec Mode {#2.3}

Exec mode (`interpreter exec`) is designed for non-interactive use-cases, such as CI/CD pipelines, scripts, or one-off tasks where a terminal UI is not required.

*   **Event Processing**: Unlike the TUI, `codex-exec` uses `EventProcessor` implementations to handle agent output. This includes `EventProcessorWithHumanOutput` for readable terminal logs and `EventProcessorWithJsonOutput` for structured JSONL streams [codex-rs/exec/src/lib.rs:107-110]().
*   **Structured Output**: Supports the `--output-schema` flag to enforce specific JSON response formats from the model [codex-rs/exec/src/cli.rs:52-54]().
*   **Session Resumption**: Allows continuing previous conversations non-interactively via the `resume` subcommand [codex-rs/exec/src/cli.rs:167-169]().

**Exec Mode Data Flow**
```mermaid
graph LR
    subgraph "CLI Layer"
        CLI_Exec["ExecCli (cli.rs)"]
    end

    subgraph "Orchestration"
        Main["run_main (lib.rs)"]
    end

    subgraph "Output Handlers"
        Human["EventProcessorWithHumanOutput"]
        JSONL["EventProcessorWithJsonOutput"]
    end

    CLI_Exec --> Main
    Main --> Human
    Main --> JSONL
    JSONL --> STDOUT[("STDOUT (JSONL)")]
    Human --> STDERR[("STDERR (Logs)")]
```
Sources: [codex-rs/exec/src/lib.rs:107-110](), [codex-rs/exec/src/cli.rs:14-105]()

For details, see [Non-Interactive Exec Mode](#2.3).

Sources: [codex-rs/exec/src/lib.rs:1-162](), [codex-rs/exec/src/cli.rs:9-105]()

---

# Page: Multitool CLI (`codex` / `interpreter`)

# Multitool CLI (`codex` / `interpreter`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [codex-cli/scripts/init_firewall.sh](codex-cli/scripts/init_firewall.sh)
- [codex-cli/scripts/run_in_container.sh](codex-cli/scripts/run_in_container.sh)
- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/cli/src/marketplace_cmd.rs](codex-rs/cli/src/marketplace_cmd.rs)
- [codex-rs/cli/src/mcp_cmd.rs](codex-rs/cli/src/mcp_cmd.rs)
- [codex-rs/cli/src/plugin_cmd.rs](codex-rs/cli/src/plugin_cmd.rs)
- [codex-rs/cli/tests/features.rs](codex-rs/cli/tests/features.rs)
- [codex-rs/cli/tests/marketplace_add.rs](codex-rs/cli/tests/marketplace_add.rs)
- [codex-rs/cli/tests/marketplace_remove.rs](codex-rs/cli/tests/marketplace_remove.rs)
- [codex-rs/cli/tests/marketplace_upgrade.rs](codex-rs/cli/tests/marketplace_upgrade.rs)
- [codex-rs/cli/tests/mcp_add_remove.rs](codex-rs/cli/tests/mcp_add_remove.rs)
- [codex-rs/cli/tests/mcp_list.rs](codex-rs/cli/tests/mcp_list.rs)
- [codex-rs/cli/tests/plugin_cli.rs](codex-rs/cli/tests/plugin_cli.rs)
- [codex-rs/cli/tests/update.rs](codex-rs/cli/tests/update.rs)
- [codex-rs/cloud-tasks-client/BUILD.bazel](codex-rs/cloud-tasks-client/BUILD.bazel)
- [codex-rs/cloud-tasks-client/Cargo.toml](codex-rs/cloud-tasks-client/Cargo.toml)
- [codex-rs/cloud-tasks-client/src/api.rs](codex-rs/cloud-tasks-client/src/api.rs)
- [codex-rs/cloud-tasks-client/src/http.rs](codex-rs/cloud-tasks-client/src/http.rs)
- [codex-rs/cloud-tasks-client/src/lib.rs](codex-rs/cloud-tasks-client/src/lib.rs)
- [codex-rs/cloud-tasks-mock-client/BUILD.bazel](codex-rs/cloud-tasks-mock-client/BUILD.bazel)
- [codex-rs/cloud-tasks-mock-client/Cargo.toml](codex-rs/cloud-tasks-mock-client/Cargo.toml)
- [codex-rs/cloud-tasks-mock-client/src/lib.rs](codex-rs/cloud-tasks-mock-client/src/lib.rs)
- [codex-rs/cloud-tasks-mock-client/src/mock.rs](codex-rs/cloud-tasks-mock-client/src/mock.rs)
- [codex-rs/cloud-tasks/Cargo.toml](codex-rs/cloud-tasks/Cargo.toml)
- [codex-rs/cloud-tasks/src/app.rs](codex-rs/cloud-tasks/src/app.rs)
- [codex-rs/cloud-tasks/src/cli.rs](codex-rs/cloud-tasks/src/cli.rs)
- [codex-rs/cloud-tasks/src/lib.rs](codex-rs/cloud-tasks/src/lib.rs)
- [codex-rs/cloud-tasks/src/ui.rs](codex-rs/cloud-tasks/src/ui.rs)
- [codex-rs/cloud-tasks/src/util.rs](codex-rs/cloud-tasks/src/util.rs)
- [codex-rs/cloud-tasks/tests/env_filter.rs](codex-rs/cloud-tasks/tests/env_filter.rs)
- [codex-rs/config/src/marketplace_edit.rs](codex-rs/config/src/marketplace_edit.rs)
- [codex-rs/core-plugins/src/installed_marketplaces.rs](codex-rs/core-plugins/src/installed_marketplaces.rs)
- [codex-rs/core-plugins/src/loader_tests.rs](codex-rs/core-plugins/src/loader_tests.rs)
- [codex-rs/core-plugins/src/marketplace_policy.rs](codex-rs/core-plugins/src/marketplace_policy.rs)
- [codex-rs/core-plugins/src/marketplace_policy_tests.rs](codex-rs/core-plugins/src/marketplace_policy_tests.rs)
- [codex-rs/core-plugins/src/marketplace_upgrade_tests.rs](codex-rs/core-plugins/src/marketplace_upgrade_tests.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/cli.rs](codex-rs/exec/src/cli.rs)
- [codex-rs/exec/src/cli_tests.rs](codex-rs/exec/src/cli_tests.rs)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/lib.rs](codex-rs/exec/src/lib.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/exec/tests/suite/auth_env.rs](codex-rs/exec/tests/suite/auth_env.rs)
- [codex-rs/exec/tests/suite/resume.rs](codex-rs/exec/tests/suite/resume.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/rmcp-client/Cargo.toml](codex-rs/rmcp-client/Cargo.toml)
- [codex-rs/rmcp-client/src/auth_status.rs](codex-rs/rmcp-client/src/auth_status.rs)
- [codex-rs/rmcp-client/src/bin/rmcp_test_server.rs](codex-rs/rmcp-client/src/bin/rmcp_test_server.rs)
- [codex-rs/rmcp-client/src/bin/test_stdio_server.rs](codex-rs/rmcp-client/src/bin/test_stdio_server.rs)
- [codex-rs/rmcp-client/src/bin/test_streamable_http_server.rs](codex-rs/rmcp-client/src/bin/test_streamable_http_server.rs)
- [codex-rs/rmcp-client/src/lib.rs](codex-rs/rmcp-client/src/lib.rs)
- [codex-rs/rmcp-client/src/logging_client_handler.rs](codex-rs/rmcp-client/src/logging_client_handler.rs)
- [codex-rs/rmcp-client/src/oauth.rs](codex-rs/rmcp-client/src/oauth.rs)
- [codex-rs/rmcp-client/src/oauth/store_lock.rs](codex-rs/rmcp-client/src/oauth/store_lock.rs)
- [codex-rs/rmcp-client/src/oauth/test_support.rs](codex-rs/rmcp-client/src/oauth/test_support.rs)
- [codex-rs/rmcp-client/src/oauth/tests/store_lock_tests.rs](codex-rs/rmcp-client/src/oauth/tests/store_lock_tests.rs)
- [codex-rs/rmcp-client/src/perform_oauth_login.rs](codex-rs/rmcp-client/src/perform_oauth_login.rs)
- [codex-rs/rmcp-client/src/program_resolver.rs](codex-rs/rmcp-client/src/program_resolver.rs)
- [codex-rs/rmcp-client/src/rmcp_client.rs](codex-rs/rmcp-client/src/rmcp_client.rs)
- [codex-rs/rmcp-client/src/stdio_server_launcher.rs](codex-rs/rmcp-client/src/stdio_server_launcher.rs)
- [codex-rs/rmcp-client/tests/process_group_cleanup.rs](codex-rs/rmcp-client/tests/process_group_cleanup.rs)
- [codex-rs/rmcp-client/tests/resources.rs](codex-rs/rmcp-client/tests/resources.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__exploring_step1_start_ls.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__exploring_step1_start_ls.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__exploring_step3_start_cat_foo.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__exploring_step3_start_cat_foo.snap)
- [codex-rs/tui/src/cli.rs](codex-rs/tui/src/cli.rs)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)
- [codex-rs/utils/cargo-bin/Cargo.toml](codex-rs/utils/cargo-bin/Cargo.toml)
- [codex-rs/utils/cargo-bin/src/lib.rs](codex-rs/utils/cargo-bin/src/lib.rs)

</details>



The Multitool CLI serves as the primary entry point for the Open Interpreter ecosystem. Implemented in Rust, it provides a unified interface for interactive chat (TUI), non-interactive task execution (`exec`), session management, and system administration. The CLI is designed to handle complex argument parsing, environment validation, and dispatching to various specialized subsystems.

## CLI Structure and Dispatch

The CLI is built using the `clap` library, defining a `MultitoolCli` struct that manages global configuration overrides, feature toggles, and subcommands [codex-rs/cli/src/main.rs:109-124](). It supports two primary binary names: `codex` and `interpreter`. The `product_command_name()` function determines the appropriate name for help output based on the executable name [codex-rs/cli/src/main.rs:104]().

### Argument Parsing and `Arg0` Dispatch
The system utilizes `codex-arg0` to provide context-aware dispatching based on the executable name used to invoke the tool [codex-rs/cli/src/main.rs:11-12](). This allows a single binary to behave differently depending on whether it is called as `interpreter` or a specific internal helper.

### Main Subcommands

| Subcommand | Purpose | Implementation Entry |
| :--- | :--- | :--- |
| `exec` | Non-interactive agent execution | `ExecCli` [codex-rs/cli/src/main.rs:130]() |
| `review` | Runs a code review non-interactively. | `ReviewCommand` [codex-rs/cli/src/main.rs:133]() |
| `login` | Manages login. | `LoginCommand` [codex-rs/cli/src/main.rs:136]() |
| `logout` | Removes stored authentication credentials. | `LogoutCommand` [codex-rs/cli/src/main.rs:139]() |
| `mcp` | Manages external MCP servers for Codex. | `McpCli` [codex-rs/cli/src/main.rs:142]() |
| `plugin` | Manages Codex plugins. | `PluginCli` [codex-rs/cli/src/main.rs:145]() |
| `mcp-server` | Starts Codex as an MCP server (stdio). | `McpServerCommand` [codex-rs/cli/src/main.rs:148]() |
| `acp` | [experimental] Runs as an Agent Client Protocol (ACP) agent over stdio. | `Acp` [codex-rs/cli/src/main.rs:151]() |
| `app-server` | [experimental] Runs the app server or related tooling. | `AppServerCommand` [codex-rs/cli/src/main.rs:154]() |
| `remote-control` | [experimental] Manages the app-server daemon with remote control enabled. | `RemoteControlCommand` [codex-rs/cli/src/main.rs:157]() |
| `app` | Launches the Codex desktop app (macOS/Windows only). | `app_cmd::AppCommand` [codex-rs/cli/src/main.rs:161]() |
| `completion` | Generates shell completion scripts. | `CompletionCommand` [codex-rs/cli/src/main.rs:164]() |
| `update` | Updates Codex to the latest version. | `Update` [codex-rs/cli/src/main.rs:167]() |
| `doctor` | Diagnoses local Codex installation, config, auth, and runtime health. | `DoctorCommand` [codex-rs/cli/src/main.rs:170]() |
| `sandbox` | Runs commands within a Codex-provided sandbox. | `HostSandboxArgs` [codex-rs/cli/src/main.rs:173]() |
| `debug` | Provides debugging tools. | `DebugCommand` [codex-rs/cli/src/main.rs:176]() |
| `execpolicy` | Execpolicy tooling (hidden). | `ExecpolicyCommand` [codex-rs/cli/src/main.rs:179]() |
| `apply` | Applies the latest diff produced by Codex agent. | `ApplyCommand` [codex-rs/cli/src/main.rs:183]() |
| `resume` | Resumes a previous interactive session. | `ResumeCommand` [codex-rs/cli/src/main.rs:187]() |
| `archive` | Archives a saved session. | `SessionArchiveCommand` [codex-rs/cli/src/main.rs:190]() |
| `delete` | Permanently deletes a saved session. | `DeleteCommand` [codex-rs/cli/src/main.rs:193]() |
| `unarchive` | Unarchives a saved session. | `SessionArchiveCommand` [codex-rs/cli/src/main.rs:196]() |
| `fork` | Forks a previous interactive session. | `ForkCommand` [codex-rs/cli/src/main.rs:199]() |
| `cloud` | [EXPERIMENTAL] Browses tasks from Codex Cloud. | `CloudTasksCli` [codex-rs/cli/src/main.rs:203]() |
| `responses-api-proxy` | Internal: runs the responses API proxy (hidden). | `ResponsesApiProxyArgs` [codex-rs/cli/src/main.rs:206]() |
| `stdio-to-uds` | Internal: relays stdio to a Unix domain socket (hidden). | `StdioToUdsCommand` [codex-rs/cli/src/main.rs:210]() |
| `exec-server` | [EXPERIMENTAL] Runs the standalone exec-server service. | `ExecServerCommand` [codex-rs/cli/src/main.rs:213]() |
| `features` | Inspects feature flags. | `FeaturesCli` [codex-rs/cli/src/main.rs:216]() |

**Sources:** [codex-rs/cli/src/main.rs:103-217](), [codex-rs/exec/src/cli.rs:9-14]()

## Data Flow: From Command Line to Execution

The following diagram illustrates how a user command flows through the `MultitoolCli` and is dispatched to either the interactive TUI or the non-interactive `exec` engine.

### CLI Dispatch Flow
```mermaid
graph TD
    User["User Command (codex/interpreter)"] --> Parser["clap::Parser (MultitoolCli)"]
    Parser --> Overrides["CliConfigOverrides & FeatureToggles"]
    
    Parser --> SubCheck{Subcommand?}
    
    SubCheck -- "None (default interactive)" --> TUI["codex_tui::run_tui()"]
    SubCheck -- "Exec(ExecCli)" --> Exec["codex_exec::run_main()"]
    SubCheck -- "Mcp(McpCli)" --> McpHandler["mcp_cmd::run()"]
    SubCheck -- "Plugin(PluginCli)" --> PluginHandler["plugin_cmd::run()"]
    SubCheck -- "AppServer(AppServerCommand)" --> AppServerHandler["app_server_daemon::run()"]
    SubCheck -- "Login(LoginCommand)" --> LoginHandler["cli::run_login_...()"]
    SubCheck -- "Logout(LogoutCommand)" --> LogoutHandler["cli::run_logout()"]
    SubCheck -- "Resume(ResumeCommand)" --> TUIResume["codex_tui::run_tui() (resume mode)"]
    SubCheck -- "Fork(ForkCommand)" --> TUIFork["codex_tui::run_tui() (fork mode)"]
    SubCheck -- "Features(FeaturesCli)" --> FeaturesHandler["features::run_features_cli()"]
    
    Overrides --> ConfigBuilder["codex_core::config::ConfigBuilder"]
    ConfigBuilder --> Config["codex_core::config::Config"]
    Config --> TUI
    Config --> Exec
    Config --> McpHandler
    Config --> PluginHandler
    Config --> AppServerHandler
    Config --> LoginHandler
    Config --> LogoutHandler
    Config --> TUIResume
    Config --> TUIFork
    Config --> FeaturesHandler
```
**Sources:** [codex-rs/cli/src/main.rs:86-101](), [codex-rs/cli/src/main.rs:103-217](), [codex-rs/cli/src/main.rs:220-223](), [codex-rs/cli/src/main.rs:225-228](), [codex-rs/cli/src/main.rs:230-233]()

## Execution Engine (`exec`)

The `exec` subcommand is handled by the `codex-exec` crate. Unlike the TUI, which focuses on a persistent loop, `exec` is designed for single-turn or multi-turn task completion with structured output options.

### Key Components
- **`Cli`**: The main entry point for the `exec` subcommand, defining its arguments and subcommands like `resume` and `review` [codex-rs/exec/src/cli.rs:9-14]().
- **`EventProcessor`**: A trait that defines how to handle `ServerNotification` events from the app server [codex-rs/exec/src/event_processor.rs:13-29]().
- **`EventProcessorWithHumanOutput`**: Renders agent progress (thoughts, tool calls) to the terminal using `owo-colors` [codex-rs/exec/src/lib.rs:107]().
- **`EventProcessorWithJsonOutput`**: Streams events as JSONL to `stdout`, suitable for machine consumption [codex-rs/exec/src/lib.rs:110]().
- **`InProcessAppServerClient`**: Used to communicate with the app server, either in-process or remotely [codex-rs/exec/src/lib.rs:18-20]().

### Exec Logic Flow
```mermaid
graph TD
    CLI["codex exec <PROMPT>"] --> ExecCli["codex_exec::Cli::parse()"]
    ExecCli --> RunMain["codex_exec::run_main()"]
    
    subgraph "Initialization"
        RunMain --> ConfigLoad["Load Config (codex_core::config)"]
        ConfigLoad --> AppServerClientInit["Initialize InProcessAppServerClient"]
        AppServerClientInit --> EventProcessorSelect["Select EventProcessor (Human/JSONL)"]
    end
    
    subgraph "Session Management"
        EventProcessorSelect --> StartThread["app_server_client::start_thread()"]
        StartThread --> Subscribe["app_server_client::subscribe_to_thread()"]
        Subscribe --> TurnStart["app_server_client::turn_start()"]
    end
    
    subgraph "Event Processing Loop"
        TurnStart --> EventStream["Stream ServerNotifications"]
        EventStream --> ProcessEvent["EventProcessor::process_server_notification()"]
        ProcessEvent --> Output["Stdout/Stderr (Human/JSONL)"]
        ProcessEvent --> HandleUserInput["Handle UserInput (e.g., approval)"]
        HandleUserInput --> TurnSteer["app_server_client::turn_steer()"]
        TurnSteer --> EventStream
    end
    
    Output --> User["User/Machine Output"]
```
**Sources:** [codex-rs/exec/src/cli.rs:9-14](), [codex-rs/exec/src/lib.rs:15-22](), [codex-rs/exec/src/event_processor.rs:13-29](), [codex-rs/exec/src/main.rs:16-17]()

## Configuration and Feature Management

The CLI acts as the primary layer for the `ConfigOverrides` system. It allows users to bypass the `config.toml` using flags like `--model`, `--dangerously-bypass-approvals-and-sandbox`, or `--api-key` [codex-rs/cli/src/main.rs:111](). The `CliConfigOverrides` struct captures these command-line arguments [codex-rs/cli/src/main.rs:111]().

### Feature Toggles
The `FeaturesCli` subcommand allows inspecting the state of experimental features defined in the `codex-features` crate [codex-rs/cli/src/main.rs:216](). It can list available flags and their current stages (e.g., Alpha, Beta, Stable) [codex-rs/cli/src/main.rs:79-81]().

## Administrative Subcommands

### MCP and Plugins
The `mcp` subcommand (via `McpCli`) manages external Model Context Protocol servers, allowing the agent to extend its toolset dynamically [codex-rs/cli/src/main.rs:142](). It supports listing, getting, adding, removing, logging in, and logging out of MCP servers [codex-rs/cli/src/mcp_cmd.rs:54-61](). The `plugin` subcommand manages the local plugin ecosystem and marketplace integrations [codex-rs/cli/src/main.rs:145](). This includes installing, uninstalling, listing, and showing details about plugins [codex-rs/cli/src/plugin_cmd.rs:30-35]().

### Authentication
Authentication is managed via `codex_login::AuthManager`. The CLI supports several flows:
- **`login`**: Supports API Key, ChatGPT (web), and Device Code flows [codex-rs/cli/src/main.rs:16-20]().
- **`logout`**: Clears stored credentials from the OS keyring or local store [codex-rs/cli/src/main.rs:21-22]().

### Sandboxing and Security
The `sandbox` subcommand allows users to run commands directly within the interpreter's sandbox environment (e.g., Bubblewrap on Linux or Seatbelt on macOS) to verify policy configurations [codex-rs/cli/src/main.rs:173](). The `execpolicy` subcommand provides tools to check and validate `.rules` files [codex-rs/cli/src/main.rs:179]() and is typically hidden from general users.

**Sources:** [codex-rs/cli/src/main.rs:136-145](), [codex-rs/cli/src/main.rs:173-179](), [codex-rs/cli/src/mcp_cmd.rs:54-61](), [codex-rs/cli/src/plugin_cmd.rs:30-35]()

---

# Page: Interactive TUI

# Interactive TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/exec/src/event_processor_with_human_output.rs](codex-rs/exec/src/event_processor_with_human_output.rs)
- [codex-rs/mcp-server/src/codex_tool_runner.rs](codex-rs/mcp-server/src/codex_tool_runner.rs)
- [codex-rs/models-manager/models.json](codex-rs/models-manager/models.json)
- [codex-rs/protocol/src/protocol.rs](codex-rs/protocol/src/protocol.rs)
- [codex-rs/tui/src/app.rs](codex-rs/tui/src/app.rs)
- [codex-rs/tui/src/app/background_requests.rs](codex-rs/tui/src/app/background_requests.rs)
- [codex-rs/tui/src/app/config_persistence.rs](codex-rs/tui/src/app/config_persistence.rs)
- [codex-rs/tui/src/app/event_dispatch.rs](codex-rs/tui/src/app/event_dispatch.rs)
- [codex-rs/tui/src/app/tests.rs](codex-rs/tui/src/app/tests.rs)
- [codex-rs/tui/src/app/thread_events.rs](codex-rs/tui/src/app/thread_events.rs)
- [codex-rs/tui/src/app/thread_routing.rs](codex-rs/tui/src/app/thread_routing.rs)
- [codex-rs/tui/src/app/thread_session_state.rs](codex-rs/tui/src/app/thread_session_state.rs)
- [codex-rs/tui/src/app_event.rs](codex-rs/tui/src/app_event.rs)
- [codex-rs/tui/src/app_server_session.rs](codex-rs/tui/src/app_server_session.rs)
- [codex-rs/tui/src/bottom_pane/chat_composer.rs](codex-rs/tui/src/bottom_pane/chat_composer.rs)
- [codex-rs/tui/src/bottom_pane/mod.rs](codex-rs/tui/src/bottom_pane/mod.rs)
- [codex-rs/tui/src/bottom_pane/textarea.rs](codex-rs/tui/src/bottom_pane/textarea.rs)
- [codex-rs/tui/src/chatwidget.rs](codex-rs/tui/src/chatwidget.rs)
- [codex-rs/tui/src/chatwidget/model_popups.rs](codex-rs/tui/src/chatwidget/model_popups.rs)
- [codex-rs/tui/src/chatwidget/permission_popups.rs](codex-rs/tui/src/chatwidget/permission_popups.rs)
- [codex-rs/tui/src/chatwidget/reasoning_shortcuts.rs](codex-rs/tui/src/chatwidget/reasoning_shortcuts.rs)
- [codex-rs/tui/src/chatwidget/settings.rs](codex-rs/tui/src/chatwidget/settings.rs)
- [codex-rs/tui/src/chatwidget/slash_dispatch.rs](codex-rs/tui/src/chatwidget/slash_dispatch.rs)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__full_access_confirmation_popup.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__full_access_confirmation_popup.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_reasoning_selection_popup.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_reasoning_selection_popup.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__ultra_reasoning_selection_high_multi_agent_concurrency_warning.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__ultra_reasoning_selection_high_multi_agent_concurrency_warning.snap)
- [codex-rs/tui/src/chatwidget/tests.rs](codex-rs/tui/src/chatwidget/tests.rs)
- [codex-rs/tui/src/chatwidget/tests/composer_submission.rs](codex-rs/tui/src/chatwidget/tests/composer_submission.rs)
- [codex-rs/tui/src/chatwidget/tests/exec_flow.rs](codex-rs/tui/src/chatwidget/tests/exec_flow.rs)
- [codex-rs/tui/src/chatwidget/tests/helpers.rs](codex-rs/tui/src/chatwidget/tests/helpers.rs)
- [codex-rs/tui/src/chatwidget/tests/history_replay.rs](codex-rs/tui/src/chatwidget/tests/history_replay.rs)
- [codex-rs/tui/src/chatwidget/tests/permissions.rs](codex-rs/tui/src/chatwidget/tests/permissions.rs)
- [codex-rs/tui/src/chatwidget/tests/plan_mode.rs](codex-rs/tui/src/chatwidget/tests/plan_mode.rs)
- [codex-rs/tui/src/chatwidget/tests/popups_and_settings.rs](codex-rs/tui/src/chatwidget/tests/popups_and_settings.rs)
- [codex-rs/tui/src/chatwidget/tests/review_mode.rs](codex-rs/tui/src/chatwidget/tests/review_mode.rs)
- [codex-rs/tui/src/chatwidget/tests/slash_commands.rs](codex-rs/tui/src/chatwidget/tests/slash_commands.rs)
- [codex-rs/tui/src/chatwidget/tests/status_and_layout.rs](codex-rs/tui/src/chatwidget/tests/status_and_layout.rs)
- [codex-rs/tui/src/chatwidget/tests/status_command_tests.rs](codex-rs/tui/src/chatwidget/tests/status_command_tests.rs)
- [codex-rs/tui/src/chatwidget/windows_sandbox_prompts.rs](codex-rs/tui/src/chatwidget/windows_sandbox_prompts.rs)
- [codex-rs/tui/src/slash_command.rs](codex-rs/tui/src/slash_command.rs)
- [codex-rs/tui/src/status_indicator_widget.rs](codex-rs/tui/src/status_indicator_widget.rs)

</details>



The Interactive Terminal User Interface (TUI) is the primary user-facing surface of Open Interpreter. It is built using `ratatui` and provides a high-fidelity, event-driven conversation experience with support for streaming markdown, interactive code execution, and complex overlay management.

## System Architecture

The TUI is orchestrated by the `App` struct, which manages the top-level run loop and coordinates between the conversation surface (`ChatWidget`) and the input area (`BottomPane`).

### App Run Loop
The `App` run loop serves as the central nervous system of the TUI. It processes three main types of inputs:
1.  **Terminal Events**: Keyboard and mouse input captured via `crossterm` [codex-rs/tui/src/tui.rs:79]().
2.  **App Events**: Internal messages (e.g., `NewSession`, `OpenResumePicker`) sent via an `AppEventSender` [codex-rs/tui/src/app_event.rs:158]().
3.  **Server Notifications**: Asynchronous updates from the `app-server` (e.g., `ItemStarted`, `TurnCompleted`) [codex-rs/tui/src/app_server_session.rs:18]().

### Component Hierarchy

The following diagram maps the high-level TUI components to their respective code entities:

```mermaid
graph TD
    subgraph "App Layer [app.rs]"
        App["App"]
    end

    subgraph "Conversation Surface [chatwidget.rs]"
        CW["ChatWidget"]
        HC["HistoryCell (Trait)"]
        ActiveCell["active_cell: HistoryCell"]
    end

    subgraph "Input Layer [bottom_pane/mod.rs]"
        BP["BottomPane"]
        CC["ChatComposer"]
        TA["TextArea"]
        Popups["BottomPaneView (Trait)"]
    end

    App --> CW
    App --> BP
    CW --> HC
    CW --> ActiveCell
    BP --> CC
    BP --> Popups
    CC --> TA
```
**Sources:** [codex-rs/tui/src/app.rs:1-32](), [codex-rs/tui/src/chatwidget.rs:1-10](), [codex-rs/tui/src/bottom_pane/mod.rs:1-15](), [codex-rs/tui/src/bottom_pane/chat_composer.rs:1-10]()

---

## ChatWidget: The Conversation Surface

The `ChatWidget` consumes protocol events to build and update a list of `HistoryCell` objects [codex-rs/tui/src/chatwidget.rs:3-10](). It maintains a distinction between committed transcript cells and an "active" in-flight cell that mutates in place during streaming (e.g., while a tool is running or an agent is thinking) [codex-rs/tui/src/chatwidget.rs:6-10]().

### HistoryCell Rendering
A `HistoryCell` is the unit of display in the transcript. It produces logical `ratatui::text::Line` objects for rendering [codex-rs/tui/src/app.rs:43]().
*   **Transcript Overlay**: Triggered by `Ctrl+T`, this view uses a cached live tail derived from the active cell to ensure in-flight output is visible immediately [codex-rs/tui/src/chatwidget.rs:8-10]().
*   **Active Cell Management**: The UI has both committed transcript cells and an in-flight active cell (`ChatWidget.active_cell`) that represents coalesced exec/tool groups [codex-rs/tui/src/chatwidget.rs:6-10]().

For details on the rendering pipeline, see [TUI Rendering and Theming](#2.2.1).

---

## BottomPane: Input and Interactivity

The `BottomPane` manages the interactive footer, including the `ChatComposer` and a stack of transient `BottomPaneView` modals [codex-rs/tui/src/bottom_pane/mod.rs:1-5]().

### ChatComposer and TextArea
The `ChatComposer` is a state machine responsible for text input and key routing [codex-rs/tui/src/bottom_pane/chat_composer.rs:1-10]().
*   **TextArea**: The underlying editing buffer for raw text [codex-rs/tui/src/bottom_pane/textarea.rs:1]().
*   **Paste Burst Detection**: To handle terminals that don't support bracketed paste (notably on Windows), the composer buffers rapid sequences of characters to prevent them from being interpreted as individual keystrokes [codex-rs/tui/src/bottom_pane/chat_composer.rs:107-115]().
*   **Mentions**: Users can mention files, skills, or apps using `@` or `$` prefixes, which triggers specialized popups [codex-rs/tui/src/bottom_pane/chat_composer.rs:105]().

### Slash Commands
Slash commands (e.g., `/model`, `/review`, `/settings`) provide a command-line interface within the TUI.
*   **Dispatch**: Commands are parsed in the composer but accepted and recorded by the `ChatWidget` [codex-rs/tui/src/chatwidget.rs:30-32]().
*   **Presentation**: Commands are listed in a popup defined by the `SlashCommand` enum, with frequently used items appearing first [codex-rs/slash_command.rs:12-14]().

---

## Overlays and Popups

The TUI uses a layered system for transient interactions via the `BottomPaneView` trait [codex-rs/tui/src/bottom_pane/mod.rs:35]().

| Overlay Type | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Approval** | `ApprovalOverlay` | Requests permission for file changes or network access [codex-rs/tui/src/bottom_pane/mod.rs:72](). |
| **List Selection** | `ListSelectionView` | Used for model selection, thread resuming, and plugin browsing [codex-rs/tui/src/bottom_pane/mod.rs:115](). |
| **Status** | `StatusIndicatorWidget` | Displays turn-in-progress, rate limits, and task-running states [codex-rs/tui/src/status_indicator_widget.rs:1](). |
| **Input Request** | `RequestUserInputOverlay` | Blocks the UI to ask the user for specific parameters or confirmation [codex-rs/tui/src/bottom_pane/mod.rs:77](). |

For details on these components, see [TUI Popups, Status, and Approval Overlays](#2.2.2).

---

## Data Flow: Input to Execution

This diagram illustrates how a user's natural language input travels from the TUI to the core execution logic:

```mermaid
sequenceDiagram
    participant U as User
    participant TA as TextArea [textarea.rs]
    participant CC as ChatComposer [chat_composer.rs]
    participant AE as AppEventSender [app_event_sender.rs]
    participant Core as CodexThread [core/lib.rs]

    U->>TA: Type "run ls"
    U->>CC: Press Enter
    CC->>CC: prepare_submission()
    CC->>AE: send(AppEvent::SubmitThreadOp)
    AE->>Core: submit(Submission)
```
**Sources:** [codex-rs/tui/src/bottom_pane/chat_composer.rs:54-66](), [codex-rs/tui/src/app_event.rs:171-174](), [codex-rs/protocol/src/protocol.rs:170-180]()

---

## Sub-Topics

### [TUI Rendering and Theming](#2.2.1)
Covers the `ratatui`-based rendering pipeline, including syntax highlighting for code blocks, markdown streaming, and the terminal color palette management.

### [TUI Popups, Status, and Approval Overlays](#2.2.2)
Detailed documentation on the `BottomPaneView` trait, the `Guardian` approval workflow for security, and the status indicator system that tracks token usage and rate limits.

### [Onboarding, Auth Flow, and Model Selection](#2.2.3)
Explains the initial setup experience, including the `Welcome` screen, the `TrustDirectory` flow, and how the TUI handles authentication for various providers (e.g., OpenAI, Anthropic, or local models).

---

# Page: TUI Rendering and Theming

# TUI Rendering and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/tui/src/app_backtrack.rs](codex-rs/tui/src/app_backtrack.rs)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__binary_size_ideal_response.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__binary_size_ideal_response.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__unified_exec_unknown_end_with_active_exploring_cell.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__unified_exec_unknown_end_with_active_exploring_cell.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__user_shell_ls_output.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__user_shell_ls_output.snap)
- [codex-rs/tui/src/custom_terminal.rs](codex-rs/tui/src/custom_terminal.rs)
- [codex-rs/tui/src/diff_render.rs](codex-rs/tui/src/diff_render.rs)
- [codex-rs/tui/src/exec_cell/model.rs](codex-rs/tui/src/exec_cell/model.rs)
- [codex-rs/tui/src/exec_cell/render.rs](codex-rs/tui/src/exec_cell/render.rs)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__raw_mode_toggle_transcript.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__raw_mode_toggle_transcript.snap)
- [codex-rs/tui/src/insert_history.rs](codex-rs/tui/src/insert_history.rs)
- [codex-rs/tui/src/markdown.rs](codex-rs/tui/src/markdown.rs)
- [codex-rs/tui/src/markdown_render.rs](codex-rs/tui/src/markdown_render.rs)
- [codex-rs/tui/src/markdown_render_tests.rs](codex-rs/tui/src/markdown_render_tests.rs)
- [codex-rs/tui/src/markdown_stream.rs](codex-rs/tui/src/markdown_stream.rs)
- [codex-rs/tui/src/pager_overlay.rs](codex-rs/tui/src/pager_overlay.rs)
- [codex-rs/tui/src/render/highlight.rs](codex-rs/tui/src/render/highlight.rs)
- [codex-rs/tui/src/render/snapshots/codex_tui__render__highlight__tests__ansi_family_foreground_palette.snap](codex-rs/tui/src/render/snapshots/codex_tui__render__highlight__tests__ansi_family_foreground_palette.snap)
- [codex-rs/tui/src/shimmer.rs](codex-rs/tui/src/shimmer.rs)
- [codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__add_details.snap](codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__add_details.snap)
- [codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__blank_context_line.snap](codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__blank_context_line.snap)
- [codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__cpp_module_extension_highlighting.snap](codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__cpp_module_extension_highlighting.snap)
- [codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__single_line_replacement_counts.snap](codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__single_line_replacement_counts.snap)
- [codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__theme_scope_background_resolution.snap](codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__theme_scope_background_resolution.snap)
- [codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__update_details_with_rename.snap](codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__update_details_with_rename.snap)
- [codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__vertical_ellipsis_between_hunks.snap](codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__vertical_ellipsis_between_hunks.snap)
- [codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__wrap_behavior_insert.snap](codex-rs/tui/src/snapshots/codex_tui__diff_render__tests__wrap_behavior_insert.snap)
- [codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__markdown_render_complex_snapshot.snap](codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__markdown_render_complex_snapshot.snap)
- [codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__markdown_render_file_link_snapshot.snap](codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__markdown_render_file_link_snapshot.snap)
- [codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__table_wraps_file_paths_before_collapsing_narrative_columns_snapshot.snap](codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__table_wraps_file_paths_before_collapsing_narrative_columns_snapshot.snap)
- [codex-rs/tui/src/snapshots/codex_tui__pager_overlay__tests__static_overlay_snapshot_basic.snap](codex-rs/tui/src/snapshots/codex_tui__pager_overlay__tests__static_overlay_snapshot_basic.snap)
- [codex-rs/tui/src/snapshots/codex_tui__pager_overlay__tests__transcript_overlay_snapshot_basic.snap](codex-rs/tui/src/snapshots/codex_tui__pager_overlay__tests__transcript_overlay_snapshot_basic.snap)
- [codex-rs/tui/src/streaming/controller.rs](codex-rs/tui/src/streaming/controller.rs)
- [codex-rs/tui/src/streaming/mod.rs](codex-rs/tui/src/streaming/mod.rs)
- [codex-rs/tui/src/style.rs](codex-rs/tui/src/style.rs)
- [codex-rs/tui/src/terminal_palette.rs](codex-rs/tui/src/terminal_palette.rs)
- [codex-rs/tui/src/terminal_probe.rs](codex-rs/tui/src/terminal_probe.rs)
- [codex-rs/tui/src/theme_picker.rs](codex-rs/tui/src/theme_picker.rs)
- [codex-rs/tui/src/tui.rs](codex-rs/tui/src/tui.rs)
- [codex-rs/tui/src/tui/event_stream.rs](codex-rs/tui/src/tui/event_stream.rs)
- [codex-rs/tui/src/tui/job_control.rs](codex-rs/tui/src/tui/job_control.rs)
- [codex-rs/tui/src/tui/terminal_stderr.rs](codex-rs/tui/src/tui/terminal_stderr.rs)

</details>



This page documents the terminal user interface (TUI) rendering architecture of Open Interpreter. The system leverages `ratatui` for immediate-mode rendering, integrated with a custom frame-rate management system and a sophisticated theming engine that adapts to terminal capabilities and background colors.

## Rendering Pipeline

The rendering pipeline is centered around the `Tui` struct, which wraps a `ratatui::Terminal` with a `CrosstermBackend` [codex-rs/tui/src/tui.rs:70-70](). It manages terminal lifecycle events, including entering the alternate screen, enabling raw mode, and handling keyboard enhancement protocols [codex-rs/tui/src/tui.rs:175-191]().

### Frame Rate Management
To ensure smooth animations (such as shimmers and spinners) while minimizing CPU usage, the TUI employs a frame rate limiter and a request-based redraw system.
*   **Target Interval**: The system targets a minimum frame interval of approximately 16ms (60 FPS) [codex-rs/tui/src/tui.rs:67-67]().
*   **FrameRequester**: Components request redraws via a `FrameRequester` [codex-rs/tui/src/tui/frame_requester.rs](). This prevents the app loop from spinning at 100% CPU by only rendering when state changes or an animation tick occurs.
*   **FrameRateLimiter**: Coalesces multiple redraw requests into a single render pass to maintain the target FPS [codex-rs/tui/src/tui/frame_rate_limiter.rs]().

### Adaptive Wrapping
Standard word-wrapping often breaks URLs, making them unclickable. Open Interpreter uses an adaptive wrapping strategy in `codex-rs/tui/src/wrapping.rs`.
*   **URL Detection**: Heuristically identifies tokens that look like URLs [codex-rs/tui/src/wrapping.rs:17-18]().
*   **Split Prevention**: When a URL is detected, the `adaptive_wrap_line` function switches to a mode that refuses to split the URL token, ensuring it remains intact across line boundaries [codex-rs/tui/src/insert_history.rs:121-127]().

### TUI Rendering Logic Flow
The following diagram illustrates the flow from a core event to a rendered frame.

"TUI Render Loop Logic"
```mermaid
graph TD
    subgraph "Core Event Space"
        A["ResponseEvent"] --> B["App::handle_event"]
    end

    subgraph "State Update"
        B --> C["ChatWidget::update_state"]
        C --> D["HistoryCell mutation"]
    end

    subgraph "Rendering Pipeline"
        D --> E["FrameRequester::request_redraw"]
        E --> F["FrameRateLimiter (Wait for Tick)"]
        F --> G["Tui::draw"]
        G --> H["ChatWidget::render"]
        H --> I["HistoryCell::display_lines"]
        I --> J["Ratatui Buffer"]
    end

    J --> K["CrosstermBackend::flush"]
```
Sources: [codex-rs/tui/src/tui.rs:67-67](), [codex-rs/tui/src/tui/frame_requester.rs](), [codex-rs/tui/src/chatwidget/mod.rs](), [codex-rs/tui/src/history_cell/mod.rs]()

## Markdown Streaming and Animation

The TUI provides a "live" feel by streaming Markdown content from the LLM. This is managed by the `StreamController` and `MarkdownStreamCollector`.

*   **Newline Gating**: The `MarkdownStreamCollector` buffers incoming token deltas and exposes a commit boundary at each newline [codex-rs/tui/src/markdown_stream.rs:3-6](). This prevents "jumping" text where Markdown syntax (like bolding or links) is partially rendered.
*   **Table Holdback**: Table rendering is non-incremental because new rows change column widths. The `TableHoldbackScanner` detects pipe-table patterns and keeps table content in the mutable tail until the stream finalizes [codex-rs/tui/src/streaming/controller.rs:12-20]().
*   **Shimmer Effects**: While the LLM is "thinking" or a tool is running, the TUI renders "shimmer" animations. This is implemented in `codex-rs/tui/src/shimmer.rs` and used by `activity_indicator` to show progress [codex-rs/tui/src/exec_cell/render.rs:186-193]().

Sources: [codex-rs/tui/src/markdown_stream.rs:87-96](), [codex-rs/tui/src/streaming/controller.rs:90-92](), [codex-rs/tui/src/shimmer.rs]()

## Diff Rendering

Open Interpreter includes a specialized unified diff renderer for file changes, supporting syntax highlighting and theme-aware backgrounds.

*   **DiffTheme**: The renderer probes the terminal's background color. Dark terminals get muted tints (e.g., `#213A2B` for additions), while light terminals get GitHub-style pastels [codex-rs/tui/src/diff_render.rs:60-67]().
*   **Color Level Promotion**: The renderer detects terminal capabilities (`TrueColor`, `Ansi256`, `Ansi16`). It "promotes" certain terminals (like Windows Terminal) that advertise only ANSI-16 support but actually handle TrueColor [codex-rs/tui/src/diff_render.rs:132-139]().
*   **Syntax Preservation**: For `Update` diffs, the renderer highlights each hunk as a single concatenated block. This ensures that syntect's parser state is preserved across consecutive lines [codex-rs/tui/src/diff_render.rs:23-28]().

"Diff Rendering Component Map"
```mermaid
graph LR
    subgraph "Data Entities"
        FC["FileChange (Protocol)"]
        HUNK["diffy::Hunk"]
    end

    subgraph "Rendering Logic"
        DR["diff_render::render_change"]
        DT["DiffTheme (Dark/Light)"]
        DCL["DiffColorLevel"]
    end

    subgraph "Styling"
        HS["highlight_code_to_styled_spans"]
        TP["terminal_palette::best_color"]
    end

    FC --> DR
    DR --> HUNK
    DR --> DT
    DR --> DCL
    DR --> HS
    HS --> TP
```
Sources: [codex-rs/tui/src/diff_render.rs:121-124](), [codex-rs/tui/src/diff_render.rs:135-139](), [codex-rs/tui/src/render/highlight.rs]()

## Theming and Palette

The TUI's appearance is governed by a dynamic theming system that queries the terminal environment.

### Terminal Palette Detection
The `terminal_palette.rs` module handles querying the terminal for its current foreground and background colors using OSC 10/11 escape sequences [codex-rs/tui/src/terminal_palette.rs:199-201]().
*   **StdoutColorLevel**: Categorizes the terminal into `TrueColor`, `Ansi256`, `Ansi16`, or `Unknown` [codex-rs/tui/src/terminal_palette.rs:7-12]().
*   **Best Color Matching**: The `best_color` function calculates the perceptual distance between a target RGB color and the available terminal palette (Xterm-256) to find the closest match [codex-rs/tui/src/terminal_palette.rs:72-84]().

### Theme Picker
The `ThemePicker` component allows users to switch between built-in syntax themes (e.g., Monokai, Solarized). It manages the `syntect` theme set and updates the global `Style` configurations used for Markdown and code rendering [codex-rs/tui/src/theme_picker.rs]().

Sources: [codex-rs/tui/src/terminal_palette.rs:14-21](), [codex-rs/tui/src/terminal_palette.rs:34-36](), [codex-rs/tui/src/theme_picker.rs]()

## Transcript Overlay (Pager)

The Transcript Overlay (`Ctrl+T`) provides a full-screen, scrollable view of the conversation history, separate from the main chat viewport [codex-rs/tui/src/pager_overlay.rs:3-5]().

*   **PagerView**: A generic widget that handles scrolling, title rendering, and key hints [codex-rs/tui/src/pager_overlay.rs:120-129]().
*   **Live Tail Caching**: Re-wrapping the entire history on every frame is expensive. The transcript overlay caches the "live tail" (active streaming cell) and recomputes only when terminal width, animation tick, or cell content changes [codex-rs/tui/src/pager_overlay.rs:6-11]().
*   **Backtrack Mode**: The overlay mediates "backtrack mode" (Esc/Enter navigation), allowing users to rewind to an earlier user message. It stages a rollback request to core and trims the local transcript upon confirmation [codex-rs/tui/src/app_backtrack.rs:6-9]().

Sources: [codex-rs/tui/src/pager_overlay.rs:131-147](), [codex-rs/tui/src/pager_overlay.rs:21-25](), [codex-rs/tui/src/app_backtrack.rs:55-74]()

---

# Page: TUI Popups, Status, and Approval Overlays

# TUI Popups, Status, and Approval Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-protocol/schema/json/CommandExecutionRequestApprovalParams.json](codex-rs/app-server-protocol/schema/json/CommandExecutionRequestApprovalParams.json)
- [codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalParams.json](codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalParams.json)
- [codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalResponse.json](codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalResponse.json)
- [codex-rs/app-server-protocol/schema/json/ServerRequest.json](codex-rs/app-server-protocol/schema/json/ServerRequest.json)
- [codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewCompletedNotification.json](codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewCompletedNotification.json)
- [codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewStartedNotification.json](codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewStartedNotification.json)
- [codex-rs/app-server-protocol/src/protocol/v2/permissions.rs](codex-rs/app-server-protocol/src/protocol/v2/permissions.rs)
- [codex-rs/tui/src/bottom_pane/approval_overlay.rs](codex-rs/tui/src/bottom_pane/approval_overlay.rs)
- [codex-rs/tui/src/bottom_pane/bottom_pane_view.rs](codex-rs/tui/src/bottom_pane/bottom_pane_view.rs)
- [codex-rs/tui/src/bottom_pane/chat_composer/footer_state.rs](codex-rs/tui/src/bottom_pane/chat_composer/footer_state.rs)
- [codex-rs/tui/src/bottom_pane/chat_composer/history_search.rs](codex-rs/tui/src/bottom_pane/chat_composer/history_search.rs)
- [codex-rs/tui/src/bottom_pane/command_popup.rs](codex-rs/tui/src/bottom_pane/command_popup.rs)
- [codex-rs/tui/src/bottom_pane/file_search_popup.rs](codex-rs/tui/src/bottom_pane/file_search_popup.rs)
- [codex-rs/tui/src/bottom_pane/footer.rs](codex-rs/tui/src/bottom_pane/footer.rs)
- [codex-rs/tui/src/bottom_pane/list_selection_view.rs](codex-rs/tui/src/bottom_pane/list_selection_view.rs)
- [codex-rs/tui/src/bottom_pane/request_user_input/layout.rs](codex-rs/tui/src/bottom_pane/request_user_input/layout.rs)
- [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs](codex-rs/tui/src/bottom_pane/request_user_input/mod.rs)
- [codex-rs/tui/src/bottom_pane/request_user_input/render.rs](codex-rs/tui/src/bottom_pane/request_user_input/render.rs)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_footer_wrap.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_footer_wrap.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_freeform.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_freeform.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_multi_question_first.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_multi_question_first.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_multi_question_last.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_multi_question_last.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_options.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_options.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_options_notes_visible.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_options_notes_visible.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_scrolling_options.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_scrolling_options.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_tight_height.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_tight_height.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_wrapped_options.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_wrapped_options.snap)
- [codex-rs/tui/src/bottom_pane/selection_popup_common.rs](codex-rs/tui/src/bottom_pane/selection_popup_common.rs)
- [codex-rs/tui/src/bottom_pane/skill_popup.rs](codex-rs/tui/src/bottom_pane/skill_popup.rs)
- [codex-rs/tui/src/bottom_pane/skills_toggle_view.rs](codex-rs/tui/src/bottom_pane/skills_toggle_view.rs)
- [codex-rs/tui/src/bottom_pane/slash_commands.rs](codex-rs/tui/src/bottom_pane/slash_commands.rs)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__footer_mode_shortcut_overlay.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__footer_mode_shortcut_overlay.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__footer_mode_shortcut_overlay_queue_submissions.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__footer_mode_shortcut_overlay_queue_submissions.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__mention_popup_type_prefixes.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__mention_popup_type_prefixes.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__plugin_mention_popup.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__plugin_mention_popup.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__slash_popup_res.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__slash_popup_res.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_ctrl_c_quit_idle.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_ctrl_c_quit_idle.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_ctrl_c_quit_running.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_ctrl_c_quit_running.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_collaboration_modes_enabled.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_collaboration_modes_enabled.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_default.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_default.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_running.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_running.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_shift_and_esc.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_shift_and_esc.snap)
- [codex-rs/tui/src/chatwidget/skills.rs](codex-rs/tui/src/chatwidget/skills.rs)
- [codex-rs/tui/src/resume_picker.rs](codex-rs/tui/src/resume_picker.rs)
- [codex-rs/tui/src/skills_helpers.rs](codex-rs/tui/src/skills_helpers.rs)
- [codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_screen.snap](codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_screen.snap)
- [codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_table.snap](codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_table.snap)
- [codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_thread_names.snap](codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_thread_names.snap)
- [codex-rs/tui/src/status/card.rs](codex-rs/tui/src/status/card.rs)
- [codex-rs/tui/src/status/rate_limits.rs](codex-rs/tui/src/status/rate_limits.rs)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_cached_limits_hide_credits_without_flag.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_cached_limits_hide_credits_without_flag.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_credits_and_limits.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_credits_and_limits.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_forked_from.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_forked_from.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_monthly_limit.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_monthly_limit.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_reasoning_details.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_reasoning_details.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_active_user_defined_profile.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_active_user_defined_profile.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_auto_review_permissions.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_auto_review_permissions.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_missing_limits_message.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_missing_limits_message.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_refreshing_limits_notice.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_refreshing_limits_notice.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_stale_limits_message.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_stale_limits_message.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_unavailable_limits_message.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_unavailable_limits_message.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_treats_refreshing_empty_limits_as_unavailable.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_treats_refreshing_empty_limits_as_unavailable.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_truncates_in_narrow_terminal.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_truncates_in_narrow_terminal.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_uses_default_reasoning_when_config_empty.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_uses_default_reasoning_when_config_empty.snap)
- [codex-rs/tui/src/status/tests.rs](codex-rs/tui/src/status/tests.rs)

</details>



This page documents the interactive terminal overlays, status tracking widgets, and modal approval interfaces within the Open Interpreter TUI. These components manage the transition between autonomous agent execution and human-in-the-loop intervention, providing real-time feedback on resource usage, permissions, and task progress.

## Status Indicator Widget

The `StatusIndicatorWidget` is a live task status row rendered above the composer while the agent is busy [codex-rs/tui/src/status_indicator_widget.rs:1-5](). It provides a non-intrusive way to track elapsed time and current sub-tasks without vertical layout churn.

### Key Components
*   **Header**: Animated text (defaulting to "Interpreting") indicating active processing [codex-rs/tui/src/status_indicator_widget.rs:43-44]().
*   **Timer**: Tracks active execution time, supporting pause and resume functionality during user interruptions [codex-rs/tui/src/status_indicator_widget.rs:156-179]().
*   **Inline Message**: A suffix for short context, such as background process summaries from the `unified-exec` system [codex-rs/tui/src/status_indicator_widget.rs:131-135]().
*   **Wrapped Details**: Multi-line text shown below the header for more verbose status updates [codex-rs/tui/src/status_indicator_widget.rs:108-124]().

### Data Flow: Status Updates
The widget receives updates via the `AppEventSender` and triggers redraws through the `FrameRequester` [codex-rs/tui/src/status_indicator_widget.rs:92-94]().

| Function | Purpose |
| :--- | :--- |
| `update_header` | Changes the primary label (e.g., "Searching", "Coding") [codex-rs/tui/src/status_indicator_widget.rs:103-105](). |
| `update_details` | Updates the multi-line description below the header [codex-rs/tui/src/status_indicator_widget.rs:108-113](). |
| `pause_timer` | Halts the elapsed time counter when the agent is waiting [codex-rs/tui/src/status_indicator_widget.rs:156-158](). |

Sources: [codex-rs/tui/src/status_indicator_widget.rs:1-196]()

## Approval Overlay

The `ApprovalOverlay` is a modal interface that intercepts sensitive agent actions (shell execution, file patches, permission changes) and requires explicit user consent [codex-rs/tui/src/bottom_pane/approval_overlay.rs:139-148]().

### Approval Request Types
The system handles several distinct categories of approval requests defined in the `ApprovalRequest` enum [codex-rs/tui/src/bottom_pane/approval_overlay.rs:54-87]():

*   **Exec**: Shell command execution, including command content and reasoning [codex-rs/tui/src/bottom_pane/approval_overlay.rs:55-64]().
*   **Permissions**: Requests for additional sandbox capabilities (e.g., network access) [codex-rs/tui/src/bottom_pane/approval_overlay.rs:65-71]().
*   **ApplyPatch**: Proposed file system modifications [codex-rs/tui/src/bottom_pane/approval_overlay.rs:72-79]().
*   **McpElicitation**: Requests from Model Context Protocol (MCP) servers for additional info [codex-rs/tui/src/bottom_pane/approval_overlay.rs:80-86]().

### Natural Language to Code Entity Mapping: Approvals
The following diagram illustrates how an agent's request for action in "Natural Language Space" maps to specific code structures and TUI components.

Title: Approval Request Lifecycle
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I need to run: rm -rf /'"] -- "Agent Logic" --> B["Proposed Action"]
    end

    subgraph "Code Entity Space"
        B -- "Constructs" --> C["ApprovalRequest::Exec"]
        C -- "Contains" --> D["ReviewDecision"]
        C -- "Pushed to" --> E["ApprovalOverlay::queue"]
        E -- "Rendered by" --> F["ListSelectionView"]
        F -- "User selects" --> G["AppEvent::SubmitResolvedRequest"]
    end
```
Sources: [codex-rs/tui/src/bottom_pane/approval_overlay.rs:54-168]()

## Status Card and Rate Limits

The `/status` command generates a `StatusHistoryCell`, which renders a comprehensive overview of the current session's health, including token usage and rate limits [codex-rs/tui/src/status/card.rs:96-110]().

### Rate Limit Tracking
Rate limits are tracked via `StatusRateLimitData`, which categorizes snapshots as `Available`, `Stale`, `Unavailable`, or `Missing` [codex-rs/tui/src/status/rate_limits.rs:48-57](). A snapshot is considered stale if it is older than 15 minutes [codex-rs/tui/src/status/rate_limits.rs:59-60]().

### Data Representation
*   **Token Usage**: Displays total, input, and output tokens, along with context window saturation [codex-rs/tui/src/status/card.rs:56-61]().
*   **Visual Bars**: Rate limits are rendered using character-based progress bars (e.g., `█` and `░`) [codex-rs/tui/src/status/rate_limits.rs:20-22]().
*   **Permissions Summary**: A human-readable summary of the current sandbox policy (e.g., "read-only", "workspace-write") [codex-rs/tui/src/status/card.rs:100-101]().

Sources: [codex-rs/tui/src/status/card.rs:48-110](), [codex-rs/tui/src/status/rate_limits.rs:48-60]()

## Resume Picker

The `run_resume_picker_with_app_server` function launches an interactive table for selecting previous sessions [codex-rs/tui/src/resume_picker.rs:148-154]().

### Features
*   **Pagination**: Uses cursor-based pagination (default `PAGE_SIZE = 25`) to handle large numbers of threads [codex-rs/tui/src/resume_picker.rs:66]().
*   **Filtering**: Supports filtering by Current Working Directory (CWD) and Model Provider [codex-rs/tui/src/resume_picker.rs:163-165]().
*   **Actions**: Users can choose to `Resume` (continue thread) or `Fork` (clone thread state) [codex-rs/tui/src/resume_picker.rs:106-107]().

Title: Resume Picker Data Flow
```mermaid
graph LR
    subgraph "App Server"
        AS["thread/list API"]
    end

    subgraph "Resume Picker UI"
        LP["PageLoader"] -- "JSON-RPC" --> AS
        AS -- "ThreadList" --> PE["BackgroundEvent::PageLoaded"]
        PE -- "Update" --> PS["PickerState"]
        PS -- "Render" --> T["Ratatui Table"]
    end
```
Sources: [codex-rs/tui/src/resume_picker.rs:66](), [codex-rs/tui/src/resume_picker.rs:106-107](), [codex-rs/tui/src/resume_picker.rs:148-165]()

## Footer and Keyboard Shortcuts

The footer area provides transient hints and context indicators [codex-rs/tui/src/bottom_pane/footer.rs:1-5]().

### Footer Modes
The `FooterMode` enum determines which content is displayed [codex-rs/tui/src/bottom_pane/footer.rs:144-160]():
*   **ShortcutOverlay**: Multi-line help menu shown when the user presses `?` [codex-rs/tui/src/bottom_pane/footer.rs:149-150]().
*   **QuitShortcutReminder**: "Press again to quit" hint shown during `Ctrl+C` sequences [codex-rs/tui/src/bottom_pane/footer.rs:147-148]().
*   **HistorySearch**: UI for incremental history search (`Ctrl+R`) [codex-rs/tui/src/bottom_pane/footer.rs:145-146]().

### Collaboration Indicators
When collaboration modes are enabled, the footer displays the active mode (e.g., "Plan mode", "Execute mode") and a hint to cycle modes using `Shift+Tab` [codex-rs/tui/src/bottom_pane/footer.rs:113-127]().

Sources: [codex-rs/tui/src/bottom_pane/footer.rs:1-160]()

## Request-User-Input View

This specialized overlay handles complex multi-question elicitations from the agent [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:1-8]().

### Implementation Details
*   **State Management**: Each question has an `AnswerState` containing its own `ComposerDraft` and scroll position for options [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:122-131]().
*   **Focus Logic**: The view toggles between `Focus::Options` (selecting predefined answers) and `Focus::Notes` (freeform text input) [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:70-73]().
*   **Composer Reuse**: It embeds a `ChatComposer` configured for plain text to ensure input consistency [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:171-174]().

Sources: [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:1-176]()

---

# Page: Onboarding, Auth Flow, and Model Selection

# Onboarding, Auth Flow, and Model Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-protocol/schema/json/v2/ModelListResponse.json](codex-rs/app-server-protocol/schema/json/v2/ModelListResponse.json)
- [codex-rs/app-server-protocol/schema/typescript/v2/Model.ts](codex-rs/app-server-protocol/schema/typescript/v2/Model.ts)
- [codex-rs/app-server/src/models.rs](codex-rs/app-server/src/models.rs)
- [codex-rs/app-server/tests/suite/v2/model_list.rs](codex-rs/app-server/tests/suite/v2/model_list.rs)
- [codex-rs/cli/src/login.rs](codex-rs/cli/src/login.rs)
- [codex-rs/login/BUILD.bazel](codex-rs/login/BUILD.bazel)
- [codex-rs/login/Cargo.toml](codex-rs/login/Cargo.toml)
- [codex-rs/login/src/assets/error.html](codex-rs/login/src/assets/error.html)
- [codex-rs/login/src/auth/auth_tests.rs](codex-rs/login/src/auth/auth_tests.rs)
- [codex-rs/login/src/auth/external_bearer.rs](codex-rs/login/src/auth/external_bearer.rs)
- [codex-rs/login/src/auth/manager.rs](codex-rs/login/src/auth/manager.rs)
- [codex-rs/login/src/auth/mod.rs](codex-rs/login/src/auth/mod.rs)
- [codex-rs/login/src/auth/revoke.rs](codex-rs/login/src/auth/revoke.rs)
- [codex-rs/login/src/device_code_auth.rs](codex-rs/login/src/device_code_auth.rs)
- [codex-rs/login/src/device_code_auth_tests.rs](codex-rs/login/src/device_code_auth_tests.rs)
- [codex-rs/login/src/lib.rs](codex-rs/login/src/lib.rs)
- [codex-rs/login/src/server.rs](codex-rs/login/src/server.rs)
- [codex-rs/login/tests/suite/auth_refresh.rs](codex-rs/login/tests/suite/auth_refresh.rs)
- [codex-rs/login/tests/suite/device_code_login.rs](codex-rs/login/tests/suite/device_code_login.rs)
- [codex-rs/login/tests/suite/login_server_e2e.rs](codex-rs/login/tests/suite/login_server_e2e.rs)
- [codex-rs/login/tests/suite/logout.rs](codex-rs/login/tests/suite/logout.rs)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_selection_popup.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_selection_popup.snap)
- [codex-rs/tui/src/config_update.rs](codex-rs/tui/src/config_update.rs)
- [codex-rs/tui/src/onboarding/auth.rs](codex-rs/tui/src/onboarding/auth.rs)
- [codex-rs/tui/src/onboarding/auth/headless_chatgpt_login.rs](codex-rs/tui/src/onboarding/auth/headless_chatgpt_login.rs)
- [codex-rs/tui/src/onboarding/mod.rs](codex-rs/tui/src/onboarding/mod.rs)
- [codex-rs/tui/src/onboarding/onboarding_screen.rs](codex-rs/tui/src/onboarding/onboarding_screen.rs)
- [codex-rs/tui/src/onboarding/trust_directory.rs](codex-rs/tui/src/onboarding/trust_directory.rs)
- [codex-rs/tui/src/onboarding/welcome.rs](codex-rs/tui/src/onboarding/welcome.rs)
- [codex-rs/tui/src/oss_selection.rs](codex-rs/tui/src/oss_selection.rs)

</details>



The onboarding and authentication subsystem manages the initial user experience when launching the Open Interpreter TUI. It handles directory trust verification, multi-modal authentication (OAuth, API keys, and device codes), and the selection of model providers and specific LLM harnesses.

## Onboarding Orchestration

The onboarding flow is managed by the `OnboardingScreen` struct, which coordinates a sequence of steps defined in the `Step` enum [codex-rs/tui/src/onboarding/onboarding_screen.rs:54-58]().

### Workflow Steps
1.  **Welcome**: Displays branding and initial greeting using `WelcomeWidget` [codex-rs/tui/src/onboarding/welcome.rs:22-30]().
2.  **Trust Directory**: Prompts the user to trust the current working directory or Git root to allow execution of local hooks and policies [codex-rs/tui/src/onboarding/trust_directory.rs:26-35]().
3.  **Auth/Provider Selection**: Handles the complex logic of signing into services or selecting local/remote model providers [codex-rs/tui/src/onboarding/auth.rs:81-91]().

### Code Entity Mapping: Onboarding Sequence

| Logical Step | Code Entity (Struct/Enum) | File Path |
| :--- | :--- | :--- |
| **Orchestrator** | `OnboardingScreen` | [codex-rs/tui/src/onboarding/onboarding_screen.rs:76-81]() |
| **Welcome View** | `WelcomeWidget` | [codex-rs/tui/src/onboarding/welcome.rs:22-30]() |
| **Trust Check** | `TrustDirectoryWidget` | [codex-rs/tui/src/onboarding/trust_directory.rs:26-35]() |
| **Auth View** | `AuthModeWidget` | [codex-rs/tui/src/onboarding/auth.rs:204-222]() |

Sources: [codex-rs/tui/src/onboarding/onboarding_screen.rs:54-81](), [codex-rs/tui/src/onboarding/trust_directory.rs:26-35](), [codex-rs/tui/src/onboarding/auth.rs:81-91](), [codex-rs/tui/src/onboarding/welcome.rs:22-30]()

## Authentication Flows

Open Interpreter supports multiple `AuthMode` types, primarily managed by the `AuthManager` in the `codex-login` crate [codex-rs/login/src/auth/manager.rs:50-55]().

### 1. Browser-based OAuth (ChatGPT)
The TUI initiates a local callback server via `run_login_server` [codex-rs/login/src/server.rs:150-161]().
-   **Local Server**: A `tiny_http` server binds to port 1455 (default) to catch the OAuth redirect [codex-rs/login/src/server.rs:55-152]().
-   **PKCE**: Proof Key for Code Exchange is used to secure the flow [codex-rs/login/src/server.rs:152-154]().
-   **Token Persistence**: Successfully acquired tokens are stored in `auth.json` via `AuthStorageBackend` [codex-rs/login/src/auth/manager.rs:50-55]().

### 2. API Key Login
Users can provide keys (e.g., `OPENAI_API_KEY`) which are validated and persisted. The `login_with_api_key` function handles writing these to the local config while clearing any existing session tokens [codex-rs/login/src/auth/auth_tests.rs:86-99]().

### 3. Device Code Flow
For headless environments, `run_device_code_login` generates a user code and polls the authorization endpoint until the user approves the request in a browser on another device [codex-rs/login/src/lib.rs:17](). The `request_device_code` function initiates this process, and `complete_device_code_login` handles the polling and token exchange [codex-rs/login/src/device_code_auth.rs:164-177]().

### Auth Entity Relationship Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLogin["User Login Intent"]
        Provider["Model Provider (OpenAI, etc)"]
    end

    subgraph "Code Entity Space"
        AuthManager["AuthManager (codex-rs/login/src/auth/manager.rs)"]
        CodexAuth["enum CodexAuth (codex-rs/login/src/auth/manager.rs)"]
        LoginServer["LoginServer (codex-rs/login/src/server.rs)"]
        AuthDotJson["AuthDotJson (codex-rs/login/src/auth/storage.rs)"]
        DeviceCodeAuth["DeviceCodeAuth (codex-rs/login/src/device_code_auth.rs)"]
        
        UserLogin --> AuthManager
        AuthManager --> LoginServer
        LoginServer -->|Callback| AuthDotJson
        AuthManager --> CodexAuth
        CodexAuth -->|Variant| ApiKeyAuth["ApiKeyAuth (codex-rs/login/src/auth/manager.rs)"]
        CodexAuth -->|Variant| ChatgptAuth["ChatgptAuth (codex-rs/login/src/auth/manager.rs)"]
        AuthManager --> DeviceCodeAuth
    end
```

Sources: [codex-rs/login/src/auth/manager.rs:50-75](), [codex-rs/login/src/server.rs:150-161](), [codex-rs/login/src/auth/auth_tests.rs:86-99](), [codex-rs/login/src/lib.rs:17](), [codex-rs/login/src/device_code_auth.rs:164-177]()

## Model and Provider Selection

Once authenticated, the TUI presents a provider selection interface. This logic is encapsulated in `SignInState` [codex-rs/tui/src/onboarding/auth.rs:81-91]().

### Provider Picker
The `AuthModeWidget` manages the `SignInState`, which includes `PickMode` for selecting a provider [codex-rs/tui/src/onboarding/auth.rs:83](). The UI uses `ModelProviderInfo` to display status and required credentials. The available providers are listed in the `codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_selection_popup.snap` snapshot, showing options like OpenAI, Anthropic, OpenRouter, Groq, GitHub Models, OpenCode Zen, OpenCode Go, and GitHub Copilot [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_selection_popup.snap:9-17]().

### Model Resolution
The TUI communicates with the `app-server` using the `ModelList` JSON-RPC method to retrieve available models for a selected provider [codex-rs/app-server/tests/suite/v2/model_list.rs:109-115]().

-   **Harness Selection**: Certain providers support different "harnesses" (e.g., `claude-code`, `kimi-cli`) which dictate how the agent interacts with the model. This is reflected in the `Model` struct's `supported_reasoning_efforts` and `service_tiers` fields [codex-rs/app-server/tests/suite/v2/model_list.rs:49-74]().
-   **Manual Entry**: If a model is not in the cached list, the `ApiKeyEntry` state allows users to type a custom model string [codex-rs/tui/src/onboarding/auth.rs:90]().

### Selection Data Flow

```mermaid
graph LR
    subgraph "TUI Components"
        AMW["AuthModeWidget (codex-rs/tui/src/onboarding/auth.rs)"]
        SignInState["SignInState (codex-rs/tui/src/onboarding/auth.rs)"]
    end

    subgraph "App Server (codex-rs/app-server)"
        ModelsManager["ModelsManager (codex-rs/app-server/src/models.rs)"]
        ModelPreset["ModelPreset (codex-rs/app-server/tests/suite/v2/model_list.rs)"]
    end

    AMW -->|Manages| SignInState
    SignInState -->|Request ModelList (JSON-RPC)| ModelsManager
    ModelsManager -->|Filter by Auth & Provider| ModelPreset
    ModelPreset -->|Return Model[]| SignInState
    SignInState -->|Update Config| Config["config.toml"]
```

Sources: [codex-rs/tui/src/onboarding/auth.rs:81-91](), [codex-rs/app-server/tests/suite/v2/model_list.rs:49-74](), [codex-rs/app-server/tests/suite/v2/model_list.rs:109-115](), [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_selection_popup.snap:9-17]()

## Directory Trust Mechanism

The `TrustDirectoryWidget` implements a security gate to prevent accidental execution of malicious local code.
-   **Target Resolution**: It uses `resolve_root_git_project_for_trust` to find the highest level directory relevant to the current session [codex-rs/tui/src/onboarding/onboarding_screen.rs:149-152]().
-   **Persistence**: Trust levels are saved using `write_trusted_project`, which modifies the global configuration to whitelist specific paths [codex-rs/tui/src/config_update.rs:10-11]().

Sources: [codex-rs/tui/src/onboarding/trust_directory.rs:26-41](), [codex-rs/tui/src/onboarding/onboarding_screen.rs:149-152](), [codex-rs/tui/src/config_update.rs:10-11]()

---

# Page: Non-Interactive Exec Mode

# Non-Interactive Exec Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [codex-cli/scripts/init_firewall.sh](codex-cli/scripts/init_firewall.sh)
- [codex-cli/scripts/run_in_container.sh](codex-cli/scripts/run_in_container.sh)
- [codex-rs/cli/tests/features.rs](codex-rs/cli/tests/features.rs)
- [codex-rs/exec/src/cli.rs](codex-rs/exec/src/cli.rs)
- [codex-rs/exec/src/cli_tests.rs](codex-rs/exec/src/cli_tests.rs)
- [codex-rs/exec/src/event_processor_with_human_output_tests.rs](codex-rs/exec/src/event_processor_with_human_output_tests.rs)
- [codex-rs/exec/src/event_processor_with_jsonl_output.rs](codex-rs/exec/src/event_processor_with_jsonl_output.rs)
- [codex-rs/exec/src/event_processor_with_jsonl_output_tests.rs](codex-rs/exec/src/event_processor_with_jsonl_output_tests.rs)
- [codex-rs/exec/src/exec_events.rs](codex-rs/exec/src/exec_events.rs)
- [codex-rs/exec/src/lib.rs](codex-rs/exec/src/lib.rs)
- [codex-rs/exec/tests/event_processor_with_json_output.rs](codex-rs/exec/tests/event_processor_with_json_output.rs)
- [codex-rs/exec/tests/suite/add_dir.rs](codex-rs/exec/tests/suite/add_dir.rs)
- [codex-rs/exec/tests/suite/agents_md.rs](codex-rs/exec/tests/suite/agents_md.rs)
- [codex-rs/exec/tests/suite/auth_env.rs](codex-rs/exec/tests/suite/auth_env.rs)
- [codex-rs/exec/tests/suite/resume.rs](codex-rs/exec/tests/suite/resume.rs)
- [codex-rs/tui/src/cli.rs](codex-rs/tui/src/cli.rs)
- [codex-rs/utils/cargo-bin/Cargo.toml](codex-rs/utils/cargo-bin/Cargo.toml)
- [codex-rs/utils/cargo-bin/src/lib.rs](codex-rs/utils/cargo-bin/src/lib.rs)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/eslint.config.js](sdk/typescript/eslint.config.js)
- [sdk/typescript/samples/basic_streaming.ts](sdk/typescript/samples/basic_streaming.ts)
- [sdk/typescript/src/codex.ts](sdk/typescript/src/codex.ts)
- [sdk/typescript/src/codexOptions.ts](sdk/typescript/src/codexOptions.ts)
- [sdk/typescript/src/events.ts](sdk/typescript/src/events.ts)
- [sdk/typescript/src/exec.ts](sdk/typescript/src/exec.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/items.ts](sdk/typescript/src/items.ts)
- [sdk/typescript/src/thread.ts](sdk/typescript/src/thread.ts)
- [sdk/typescript/src/threadOptions.ts](sdk/typescript/src/threadOptions.ts)
- [sdk/typescript/src/turnOptions.ts](sdk/typescript/src/turnOptions.ts)
- [sdk/typescript/tests/abort.test.ts](sdk/typescript/tests/abort.test.ts)
- [sdk/typescript/tests/codexExecSpy.ts](sdk/typescript/tests/codexExecSpy.ts)
- [sdk/typescript/tests/exec.test.ts](sdk/typescript/tests/exec.test.ts)
- [sdk/typescript/tests/responsesProxy.ts](sdk/typescript/tests/responsesProxy.ts)
- [sdk/typescript/tests/run.test.ts](sdk/typescript/tests/run.test.ts)
- [sdk/typescript/tests/runStreamed.test.ts](sdk/typescript/tests/runStreamed.test.ts)

</details>



Non-interactive execution mode allows Open Interpreter to run as a headless agent, processing single prompts or resuming existing sessions without a terminal user interface. It is primarily used for automation, scripting, and as the underlying engine for the TypeScript and Python SDKs.

## Orchestration and Entry Point

The `codex exec` (or `interpreter exec`) command is managed by the `codex-exec` crate. The core logic resides in `run_main`, which orchestrates the transition from CLI arguments to a running agent turn.

### The `run_main` Loop
1.  **Environment Setup**: Initializes logging, telemetry, and the `arg0` dispatch system to handle helper binaries like the sandbox [codex-rs/exec/src/lib.rs:59-158]().
2.  **Configuration**: Loads configuration by merging `config.toml`, environment variables, and CLI overrides [codex-rs/exec/src/lib.rs:62-70]().
3.  **App Server Target**: Decides whether to start an in-process `AppServer` or connect to a remote one via WebSocket [codex-rs/exec/src/lib.rs:17-21]().
4.  **Event Processing**: Selects an `EventProcessor` based on the `--json` flag to handle streaming output [codex-rs/exec/src/lib.rs:163-165]().
5.  **Turn Execution**: Sends the `TurnStart` request and processes the resulting stream of `ServerNotification` events until completion [codex-rs/exec/src/lib.rs:170-180]().

### Data Flow: CLI to Agent Control
The following diagram illustrates how a user prompt moves from the CLI into the core agent logic.

**Natural Language to Code Entity Space: Execution Flow**
```mermaid
graph TD
    User["User Prompt / Stdin"] -- "CLI Args" --> Cli["Cli Struct (codex-rs/exec/src/cli.rs)"]
    Cli -- "Dispatch" --> run_main["run_main (codex-rs/exec/src/lib.rs)"]
    run_main -- "Config" --> AppServerClient["InProcessAppServerClient (codex-app-server-client)"]
    AppServerClient -- "JSON-RPC" --> AppServer["AppServer (codex-app-server)"]
    AppServer -- "TurnStart" --> Session["Session (codex-rs/core/src/lib.rs)"]
    Session -- "Prompt" --> ModelClient["ModelClient (codex-rs/core/src/model_client.rs)"]
    
    subgraph "Event Loop"
        AppServer -- "ServerNotification" --> Processor["EventProcessor (codex-rs/exec/src/event_processor.rs)"]
        Processor -- "Stdout/Stderr" --> User
    end
```
Sources: [codex-rs/exec/src/lib.rs:17-165](), [codex-rs/exec/src/cli.rs:9-86](), [codex-rs/exec/src/event_processor.rs:1-29]()

---

## Event Processors

The `EventProcessor` trait defines how the CLI handles notifications from the agent. There are two primary implementations:

### 1. Human Output Mode (Default)
This mode is optimized for terminal readability. It writes natural language responses to `stdout` and redirects all auxiliary information (tool logs, status updates) to `stderr` [codex-rs/exec/src/lib.rs:1-5]().
*   **Final Message**: Only the final response from the agent is printed to `stdout`.
*   **Last Message File**: If `--output-last-message` is provided, the final text is written to the specified path [codex-rs/exec/src/cli.rs:73-79]().

### 2. JSONL Output Mode (`--json`)
Used by SDKs and automated pipelines, this mode outputs structured JSON objects, one per line, to `stdout`.
*   **Implementation**: `EventProcessorWithJsonOutput` maps internal `ServerNotification` types to stable `ThreadEvent` schemas [codex-rs/exec/src/event_processor_with_jsonl_output.rs:58-67]().
*   **Event Types**: Includes `thread.started`, `turn.started`, `item.started`, `item.updated`, and `turn.completed` [codex-rs/exec/src/exec_events.rs:9-37]().

**Event Mapping Table**
| App Server Notification | JSONL ThreadEvent | Description |
| :--- | :--- | :--- |
| `SessionConfigured` | `thread.started` | Emitted when session is ready [codex-rs/exec/tests/event_processor_with_json_output.rs:108-138]() |
| `TurnStarted` | `turn.started` | Marks the beginning of model processing [codex-rs/exec/tests/event_processor_with_json_output.rs:141-166]() |
| `ItemStarted` | `item.started` | A tool call, reasoning block, or message began [codex-rs/exec/src/exec_events.rs:73-75]() |
| `ItemCompleted` | `item.completed` | A tool finished execution or message ended [codex-rs/exec/src/exec_events.rs:78-80]() |

Sources: [codex-rs/exec/src/exec_events.rs:9-37](), [codex-rs/exec/src/event_processor_with_jsonl_output.rs:141-186](), [codex-rs/exec/tests/event_processor_with_json_output.rs:79-166]()

---

## Session Resume and Persistence

Exec mode supports resuming previous conversations using the `resume` subcommand.

*   **Subcommand**: `codex exec resume [SESSION_ID]` [codex-rs/exec/src/cli.rs:166-168]().
*   **Resume Last**: The `--last` flag automatically identifies the most recent session file in the `~/.codex/sessions` directory [codex-rs/exec/src/cli.rs:183-185]().
*   **Rollout Reconstruction**: When resuming, the system reads the `.jsonl` rollout file to reconstruct conversation history [codex-rs/exec/tests/suite/resume.rs:131-181]().
*   **Ephemeral Mode**: Using `--ephemeral` prevents the session from being saved to disk [codex-rs/exec/src/cli.rs:30-32]().

Sources: [codex-rs/exec/src/cli.rs:166-204](), [codex-rs/exec/tests/suite/resume.rs:131-181]()

---

## Structured Output

Exec mode can enforce a specific schema for the agent's final response using the `--output-schema` flag.

*   **Mechanism**: The CLI reads a JSON Schema file and passes it to the agent [codex-rs/exec/src/cli.rs:52-54]().
*   **Validation**: The agent is instructed to format its final `AgentMessage` as a JSON string matching the provided schema.
*   **SDK Integration**: The TypeScript SDK utilizes this to provide type-safe outputs to developers by creating temporary schema files [sdk/typescript/src/thread.ts:74-87]().

Sources: [codex-rs/exec/src/cli.rs:52-54](), [sdk/typescript/src/thread.ts:66-112]()

---

## SDK Integration (TypeScript)

The TypeScript SDK acts as a wrapper around `interpreter exec --json`. It spawns the Rust binary as a child process and parses the JSONL stream.

**Code Entity Space: SDK to CLI Bridge**
```mermaid
graph LR
    subgraph "TypeScript Space"
        Codex["Codex Class (sdk/typescript/src/codex.ts)"]
        Thread["Thread.run() (sdk/typescript/src/thread.ts)"]
        ExecBridge["CodexExec.run() (sdk/typescript/src/exec.ts)"]
    end

    subgraph "System Process"
        Binary["codex exec binary"]
    end

    Codex --> Thread
    Thread -- "CodexExecArgs" --> ExecBridge
    ExecBridge -- "spawn()" --> Binary
    Binary -- "stdout (JSONL)" --> ExecBridge
    ExecBridge -- "AsyncGenerator<string>" --> Thread
```
Sources: [sdk/typescript/src/exec.ts:63-184](), [sdk/typescript/src/thread.ts:41-139](), [sdk/typescript/tests/run.test.ts:19-50]()

### Execution Logic in SDK
1.  **Binary Discovery**: The SDK locates the `codex` binary based on the platform [sdk/typescript/src/exec.ts:47-54]().
2.  **Stdio Handling**: The user prompt is piped into the child process's `stdin`. The `stdout` is processed line-by-line using `readline` [sdk/typescript/src/exec.ts:189-219]().
3.  **Signal Forwarding**: `AbortSignal` is supported to allow the parent Node.js process to kill the agent execution [sdk/typescript/src/exec.ts:32]().

Sources: [sdk/typescript/src/exec.ts:63-245](), [sdk/typescript/src/thread.ts:70-112]()

---

# Page: Core Agent Architecture

# Core Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/agent/control.rs](codex-rs/core/src/agent/control.rs)
- [codex-rs/core/src/agent/control_tests.rs](codex-rs/core/src/agent/control_tests.rs)
- [codex-rs/core/src/codex_delegate.rs](codex-rs/core/src/codex_delegate.rs)
- [codex-rs/core/src/codex_thread.rs](codex-rs/core/src/codex_thread.rs)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/session/handlers.rs](codex-rs/core/src/session/handlers.rs)
- [codex-rs/core/src/session/mod.rs](codex-rs/core/src/session/mod.rs)
- [codex-rs/core/src/session/review.rs](codex-rs/core/src/session/review.rs)
- [codex-rs/core/src/session/session.rs](codex-rs/core/src/session/session.rs)
- [codex-rs/core/src/session/tests.rs](codex-rs/core/src/session/tests.rs)
- [codex-rs/core/src/session/tests/guardian_tests.rs](codex-rs/core/src/session/tests/guardian_tests.rs)
- [codex-rs/core/src/session/turn_context.rs](codex-rs/core/src/session/turn_context.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/core/src/thread_manager.rs](codex-rs/core/src/thread_manager.rs)
- [codex-rs/core/src/thread_manager_tests.rs](codex-rs/core/src/thread_manager_tests.rs)
- [codex-rs/core/src/thread_rollout_truncation.rs](codex-rs/core/src/thread_rollout_truncation.rs)
- [codex-rs/core/src/thread_rollout_truncation_tests.rs](codex-rs/core/src/thread_rollout_truncation_tests.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/tools/src/tool_config.rs](codex-rs/tools/src/tool_config.rs)
- [codex-rs/tools/src/tool_config_tests.rs](codex-rs/tools/src/tool_config_tests.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)

</details>



The core of Open Interpreter (the `codex-rs/core` library) is designed around a multi-layered orchestration system that manages the lifecycle of conversational AI agents. It bridges high-level natural language interactions with low-level system execution, providing robust state management, history persistence, and multi-agent coordination.

## Core Components

The architecture is built upon four primary entities that manage the flow of data and control:

| Component | Responsibility |
| :--- | :--- |
| `ThreadManager` | The top-level entry point for managing all threads. It handles starting, resuming, and forking conversations. |
| `CodexThread` | A handle to a specific conversation. It provides the interface for submitting operations (`Op`) and receiving events. |
| `Session` | The internal engine of a thread. It maintains the event loop, manages tool execution, and coordinates between the model and the system. |
| `AgentControl` | The control plane for multi-agent operations, allowing sessions to spawn sub-agents and manage inter-agent communication. |

### System Logic to Code Entity Mapping

The following diagram illustrates how the conceptual "Natural Language Space" (where the user and model interact) is translated into the "Code Entity Space" within the Rust core.

**Diagram: Architectural Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        Model["LLM Response"]
        Goal["User Goal"]
    end

    subgraph "Code Entity Space (codex-rs/core)"
        TM["ThreadManager [codex-rs/core/src/thread_manager.rs]"]
        CT["CodexThread [codex-rs/core/src/codex_thread.rs]"]
        S["Session [codex-rs/core/src/session/mod.rs]"]
        AC["AgentControl [codex-rs/core/src/agent/control.rs]"]
        ST["SessionState [codex-rs/core/src/session/mod.rs]"]
    end

    User -->|submit| CT
    CT -->|Op| S
    S -->|run_turn| ST
    Model -->|ResponseItem| S
    S -->|spawn_agent| AC
    AC -->|new_thread| TM
    Goal -->|GoalRuntimeEvent| CT
```
Sources: [codex-rs/core/src/thread_manager.rs:123-126](), [codex-rs/core/src/codex_thread.rs:28-32](), [codex-rs/core/src/agent/control.rs:95-109](), [codex-rs/core/src/session/mod.rs:34-49]()

---

## Thread and Session Lifecycle
The `ThreadManager` is responsible for the global state of all active and archived threads [codex-rs/core/src/thread_manager.rs:181-182](). It utilizes a `ThreadStore` to persist rollouts and metadata [codex-rs/core/src/thread_manager.rs:73-74](). A `Session` represents the active execution of a thread [codex-rs/core/src/session/session.rs:29-32](), holding `SessionServices` (tools, auth, models) and `SessionState` (history, rate limits) [codex-rs/core/src/session/session.rs:34-47]().

Turns are executed as `SessionTask` implementations, such as `RegularTask` for standard chat or `ReviewTask` for internal self-correction [codex-rs/core/src/tasks.rs:186-209]().

For details, see [Thread and Session Lifecycle](#3.1).

Sources: [codex-rs/core/src/thread_manager.rs:181-182](), [codex-rs/core/src/session/session.rs:29-47](), [codex-rs/core/src/tasks.rs:186-209]()

---

## Context Management and Compaction
Context is managed by the `ContextManager`, which maintains a history of `ResponseItem` entities [codex-rs/core/src/context_manager.rs:21-23](). To stay within model token limits, the system employs an automated compaction strategy. When the token limit is reached, a `CompactTask` is triggered to summarize or truncate history while preserving essential information like the system prompt and recent turns [codex-rs/core/src/compact_token_budget.rs:1-5]().

For details, see [Context Management and Compaction](#3.2).

Sources: [codex-rs/core/src/context_manager.rs:21-23](), [codex-rs/core/src/compact_token_budget.rs:1-5]()

---

## Model Client and API Communication
The `ModelClient` handles the abstraction over various LLM providers (OpenAI, Anthropic, Bedrock, etc.) [codex-rs/core/src/client.rs:1-3](). It transforms the internal `ContextManager` history into the provider-specific prompt format. Communication is typically handled via Server-Sent Events (SSE) or WebSockets, streaming `ResponseEvent` messages back to the `Session` loop for processing [codex-rs/core/src/client_common.rs:19-22]().

For details, see [Model Client and API Communication](#3.3).

Sources: [codex-rs/core/src/client.rs:1-3](), [codex-rs/core/src/client_common.rs:19-22]()

---

## Multi-Agent System
Open Interpreter supports a sophisticated multi-agent hierarchy managed by `AgentControl` [codex-rs/core/src/agent/control.rs:95-109](). Agents can spawn sub-agents to delegate complex tasks (e.g., an "Explorer" agent searching the web for a "Worker" agent) [codex-rs/core/src/agent/control.rs:59-65](). This system uses `InterAgentCommunication` envelopes to pass messages and control between threads [codex-rs/core/src/agent/control.rs:180-181]().

**Diagram: Multi-Agent Spawn Flow**
```mermaid
sequenceDiagram
    participant P as "Parent Session"
    participant AC as "AgentControl [codex-rs/core/src/agent/control.rs]"
    participant TM as "ThreadManager [codex-rs/core/src/thread_manager.rs]"
    participant C as "Child Session"

    P->>AC: spawn_agent(config, initial_op)
    AC->>TM: start_thread(config)
    TM-->>AC: NewThread (ThreadId)
    AC->>C: Initialize Session
    C-->>P: SubAgentSource Event
```
Sources: [codex-rs/core/src/agent/control.rs:169-183](), [codex-rs/core/src/codex_delegate.rs:65-74](), [codex-rs/core/src/thread_manager.rs:123-126]()

For details, see [Multi-Agent System](#3.4).

---

## Memories Subsystem
The memory system allows the agent to persist knowledge across different threads. It operates in a two-phase pipeline:
1.  **Extraction**: During or after a turn, a background task extracts key facts from the rollout [codex-rs/memories/write/src/lib.rs:1-5]().
2.  **Consolidation**: Facts are periodically merged into a global `MEMORY.md` file or a specialized vector store [codex-rs/memories/write/src/lib.rs:10-15]().

Relevant memories are then injected back into the system prompt of future turns to provide long-term continuity [codex-rs/memories/read/src/lib.rs:1-5]().

For details, see [Memories Subsystem](#3.5).

Sources: [codex-rs/memories/write/src/lib.rs:1-5](), [codex-rs/memories/write/src/lib.rs:10-15](), [codex-rs/memories/read/src/lib.rs:1-5]()

---

# Page: Thread and Session Lifecycle

# Thread and Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/core/src/agent/control.rs](codex-rs/core/src/agent/control.rs)
- [codex-rs/core/src/agent/control_tests.rs](codex-rs/core/src/agent/control_tests.rs)
- [codex-rs/core/src/codex_delegate.rs](codex-rs/core/src/codex_delegate.rs)
- [codex-rs/core/src/codex_thread.rs](codex-rs/core/src/codex_thread.rs)
- [codex-rs/core/src/session/handlers.rs](codex-rs/core/src/session/handlers.rs)
- [codex-rs/core/src/session/mod.rs](codex-rs/core/src/session/mod.rs)
- [codex-rs/core/src/session/review.rs](codex-rs/core/src/session/review.rs)
- [codex-rs/core/src/session/session.rs](codex-rs/core/src/session/session.rs)
- [codex-rs/core/src/session/tests.rs](codex-rs/core/src/session/tests.rs)
- [codex-rs/core/src/session/tests/guardian_tests.rs](codex-rs/core/src/session/tests/guardian_tests.rs)
- [codex-rs/core/src/session/turn_context.rs](codex-rs/core/src/session/turn_context.rs)
- [codex-rs/core/src/session/turn_tests.rs](codex-rs/core/src/session/turn_tests.rs)
- [codex-rs/core/src/state/session.rs](codex-rs/core/src/state/session.rs)
- [codex-rs/core/src/stream_events_utils.rs](codex-rs/core/src/stream_events_utils.rs)
- [codex-rs/core/src/stream_events_utils_tests.rs](codex-rs/core/src/stream_events_utils_tests.rs)
- [codex-rs/core/src/thread_manager.rs](codex-rs/core/src/thread_manager.rs)
- [codex-rs/core/src/thread_manager_tests.rs](codex-rs/core/src/thread_manager_tests.rs)
- [codex-rs/core/src/thread_rollout_truncation.rs](codex-rs/core/src/thread_rollout_truncation.rs)
- [codex-rs/core/src/thread_rollout_truncation_tests.rs](codex-rs/core/src/thread_rollout_truncation_tests.rs)
- [codex-rs/core/tests/suite/items.rs](codex-rs/core/tests/suite/items.rs)
- [codex-rs/core/tests/suite/resume.rs](codex-rs/core/tests/suite/resume.rs)
- [codex-rs/tools/src/tool_config.rs](codex-rs/tools/src/tool_config.rs)
- [codex-rs/tools/src/tool_config_tests.rs](codex-rs/tools/src/tool_config_tests.rs)

</details>



The thread and session lifecycle management in Open Interpreter is orchestrated by the `ThreadManager` and `CodexThread` entities. These components handle the creation, persistence, and state transitions of conversational agents, supporting complex operations like forking, multi-agent spawning, and session resumption from historical rollouts.

## Thread Management Architecture

The `ThreadManager` serves as the central registry and factory for all active and historical threads. It manages the lifecycle of `CodexThread` instances and coordinates with the `ThreadStore` for persistence.

### Key Lifecycle Operations

*   **Start (`start_thread`)**: Initializes a new `Codex` session, configures its environment, and returns a `NewThread` handle containing the `CodexThread` and its initial configuration event [codex-rs/core/src/thread_manager.rs:122-126]().
*   **Resume (`resume_thread`)**: Reconstructs a session from a persisted rollout. It loads historical `RolloutItem` entries to rebuild the `ContextManager` state before allowing new turns [codex-rs/core/src/thread_manager.rs:253-260]().
*   **Fork (`fork_thread`)**: Creates a new thread from a snapshot of an existing one. It supports different `ForkSnapshot` modes, such as truncating before the $N$-th user message or simulating an interruption at the current point [codex-rs/core/src/thread_manager.rs:138-157]().
*   **Remove (`remove_thread`)**: Terminates an active session and cleans up associated resources [codex-rs/core/src/thread_manager.rs:564-566]().

### Thread and Session Entities
The following diagram illustrates the relationship between the management layer and the active session entities.

**Thread Management Entity Relationship**
```mermaid
graph TD
    subgraph "ThreadManager Space"
        TM["ThreadManager"] -- "manages" --> CT["CodexThread"]
        TM -- "uses" --> TS["ThreadStore"]
    end

    subgraph "Session Space"
        CT -- "wraps" --> C["Codex"]
        C -- "owns" --> S["Session"]
        S -- "holds" --> SS["SessionState"]
        S -- "uses" --> SV["SessionServices"]
    end

    subgraph "Persistence"
        TS -- "accesses" --> LTS["LocalThreadStore"]
        TS -- "accesses" --> RTS["RemoteThreadStore"]
    end
```
Sources: [codex-rs/core/src/thread_manager.rs:3-16](), [codex-rs/core/src/codex_thread.rs:162-167](), [codex-rs/core/src/session/mod.rs:164-168]()

## Session Tasks and Workflows

Turns within a session are driven by `SessionTask` implementations. Each task encapsulates a specific Codex workflow, executing on a background Tokio task [codex-rs/core/src/tasks/mod.rs:186-202]().

| Task Type | Class | Purpose |
| :--- | :--- | :--- |
| **Regular** | `RegularTask` | Standard chat turn involving model inference and tool execution [codex-rs/core/src/tasks/mod.rs:58-58](). |
| **Compact** | `CompactTask` | Summarizes history to fit within token limits when context window pressure is high [codex-rs/core/src/tasks/mod.rs:56-56](). |
| **Review** | `ReviewTask` | Spawns a sub-agent to review a proposed action (e.g., a "Guardian" review) [codex-rs/core/src/tasks/mod.rs:59-59](). |
| **Undo** | `UndoTask` | Rolls back the session to a previous state [codex-rs/core/src/tasks/mod.rs:60-60](). |
| **User Shell** | `UserShellCommandTask` | Executes direct shell commands outside the model's primary turn loop [codex-rs/core/src/tasks/mod.rs:62-62](). |

Sources: [codex-rs/core/src/tasks/mod.rs:56-63](), [codex-rs/core/src/tasks/mod.rs:186-202]()

## Multi-Agent Spawning and Control

`AgentControl` provides the control plane for multi-agent operations, allowing a parent session to spawn sub-agents and facilitate inter-agent communication [codex-rs/core/src/agent/control.rs:95-109]().

*   **`spawn_agent`**: Creates a new thread with a detached or shared registry, allowing for hierarchical agent structures [codex-rs/core/src/agent/control.rs:209-211]().
*   **Inter-Agent Communication**: Sub-agents communicate via `InterAgentCommunication` messages, which are routed through the parent session's `forward_events` loop [codex-rs/core/src/codex_delegate.rs:156-160]().
*   **Agent Roles**: Supports specific roles (e.g., explorer, worker) configured via `AgentRoleConfig` [codex-rs/core/src/agent/control_tests.rs:8-8]().

The following diagram illustrates the flow of spawning a sub-agent and the communication channels involved.

**Multi-Agent Spawning and Communication**
```mermaid
sequenceDiagram
    participant ParentAgent as "Parent Agent (CodexThread)"
    participant AC as "AgentControl"
    participant TM as "ThreadManager"
    participant SubAgent as "Sub-Agent (CodexThread)"
    participant EventBus as "Event Bus (async_channel)"

    ParentAgent->>AC: spawn_agent(options)
    AC->>TM: start_thread(config_for_subagent)
    TM-->>AC: NewThread { thread_id, thread: SubAgent }
    AC->>SubAgent: register_subagent(thread_id)
    AC-->>ParentAgent: SubAgentId
    ParentAgent->>SubAgent: send_input(UserInput)
    SubAgent->>EventBus: emit(EventMsg::InterAgentCommunication)
    EventBus-->>ParentAgent: InterAgentCommunication
    ParentAgent->>AC: send_inter_agent_communication(SubAgentId, communication)
    AC->>SubAgent: receive_inter_agent_communication(communication)
```
Sources: [codex-rs/core/src/agent/control.rs:95-109](), [codex-rs/core/src/agent/control.rs:209-211](), [codex-rs/core/src/codex_delegate.rs:156-160](), [codex-rs/core/src/agent/control_tests.rs:8-8]()

## State Management

Session state is split between persistent configuration, conversation history, and ephemeral turn-based state.

### SessionState
`SessionState` holds session-scoped data that persists across multiple turns within the same active session [codex-rs/core/src/session/mod.rs:29-49]():
*   `history`: A `ContextManager` instance managing the rollout of `ResponseItem`s [codex-rs/core/src/state/session.rs:28-28]().
*   `latest_rate_limits`: Cached snapshots of provider rate limits [codex-rs/core/src/state/session.rs:29-29]().
*   `granted_permissions_by_environment_id`: Dynamic permissions accumulated during the session, mapped by environment ID [codex-rs/core/src/state/session.rs:41-41]().

### TurnState
`ActiveTurn` (often managed via `TurnContext`) tracks the state of a single execution of a `SessionTask` [codex-rs/core/src/session/mod.rs:44-44](). It includes:
*   `sub_id`: Unique identifier for the current turn [codex-rs/core/src/session/turn_context.rs:104-104]().
*   `trace_id`: W3C Trace Context for distributed tracing [codex-rs/core/src/session/turn_context.rs:105-105]().
*   `cancellation_token`: Used to gracefully interrupt a running task [codex-rs/core/src/session/mod.rs:162-163]().
*   `environments`: Snapshot of the selected environments for the turn [codex-rs/core/src/session/turn_context.rs:118-118]().

**State Transition and Data Flow**
```mermaid
sequenceDiagram
    participant TM as "ThreadManager"
    participant CT as "CodexThread"
    participant S as "Session"
    participant SS as "SessionState"
    participant TC as "TurnContext"
    participant MC as "ModelClient"
    participant DB as "StateDbHandle"

    TM->>CT: resume_thread(thread_id)
    CT->>S: initialize_from_history(history)
    S->>SS: restore_history(items)
    TM->>CT: submit(Op::Steer)
    CT->>S: start_turn(Op::Steer)
    S->>TC: create_turn_context(sub_id)
    TC->>MC: request_inference(prompt, model_info)
    MC-->>TC: stream ResponseItems
    TC->>S: record_completed_response_item(item)
    S->>SS: record_items(item)
    S->>DB: record_stage1_output_usage(memory_citation)
    S-->>CT: TurnCompleteEvent
```
Sources: [codex-rs/core/src/thread_manager.rs:253-260](), [codex-rs/core/src/session/mod.rs:44-44](), [codex-rs/core/src/state/session.rs:28-41](), [codex-rs/core/src/session/turn_context.rs:104-118](), [codex-rs/core/src/stream_events_utils.rs:107-119]()

## Interruptions and Cleanup

When a turn is interrupted (either by user request or system constraint), the system uses a `CancellationToken` to stop the `SessionTask` [codex-rs/core/src/session/mod.rs:162-163]().

An `InterruptedTurnHistoryMarker` is injected into the rollout to signal to the model in subsequent turns that the previous thought process was cut short [codex-rs/core/src/tasks/mod.rs:68-72](). Depending on configuration, this marker can be rendered as a "contextual user" fragment or a "developer" role message [codex-rs/core/src/tasks/mod.rs:89-112]().

Sources: [codex-rs/core/src/session/mod.rs:162-163](), [codex-rs/core/src/tasks/mod.rs:68-72](), [codex-rs/core/src/tasks/mod.rs:89-112]()

---

# Page: Context Management and Compaction

# Context Management and Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/tests/suite/v2/review.rs](codex-rs/app-server/tests/suite/v2/review.rs)
- [codex-rs/core/src/compact.rs](codex-rs/core/src/compact.rs)
- [codex-rs/core/src/compact_remote.rs](codex-rs/core/src/compact_remote.rs)
- [codex-rs/core/src/compact_remote_v2.rs](codex-rs/core/src/compact_remote_v2.rs)
- [codex-rs/core/src/context/contextual_user_message.rs](codex-rs/core/src/context/contextual_user_message.rs)
- [codex-rs/core/src/context/kimi_cron_fire.rs](codex-rs/core/src/context/kimi_cron_fire.rs)
- [codex-rs/core/src/context/mod.rs](codex-rs/core/src/context/mod.rs)
- [codex-rs/core/src/context/token_budget_context.rs](codex-rs/core/src/context/token_budget_context.rs)
- [codex-rs/core/src/context_manager/history.rs](codex-rs/core/src/context_manager/history.rs)
- [codex-rs/core/src/context_manager/history_tests.rs](codex-rs/core/src/context_manager/history_tests.rs)
- [codex-rs/core/src/context_manager/mod.rs](codex-rs/core/src/context_manager/mod.rs)
- [codex-rs/core/src/context_manager/normalize.rs](codex-rs/core/src/context_manager/normalize.rs)
- [codex-rs/core/src/event_mapping.rs](codex-rs/core/src/event_mapping.rs)
- [codex-rs/core/src/event_mapping_tests.rs](codex-rs/core/src/event_mapping_tests.rs)
- [codex-rs/core/src/kimi_cron.rs](codex-rs/core/src/kimi_cron.rs)
- [codex-rs/core/src/kimi_cron_expression.rs](codex-rs/core/src/kimi_cron_expression.rs)
- [codex-rs/core/src/kimi_cron_expression_tests.rs](codex-rs/core/src/kimi_cron_expression_tests.rs)
- [codex-rs/core/src/kimi_cron_storage.rs](codex-rs/core/src/kimi_cron_storage.rs)
- [codex-rs/core/src/kimi_cron_tests.rs](codex-rs/core/src/kimi_cron_tests.rs)
- [codex-rs/core/src/session/rollout_reconstruction_tests.rs](codex-rs/core/src/session/rollout_reconstruction_tests.rs)
- [codex-rs/core/src/session/turn.rs](codex-rs/core/src/session/turn.rs)
- [codex-rs/core/src/state/auto_compact_window.rs](codex-rs/core/src/state/auto_compact_window.rs)
- [codex-rs/core/src/state/mod.rs](codex-rs/core/src/state/mod.rs)
- [codex-rs/core/src/state/turn.rs](codex-rs/core/src/state/turn.rs)
- [codex-rs/core/src/tasks/compact.rs](codex-rs/core/src/tasks/compact.rs)
- [codex-rs/core/src/tasks/mod.rs](codex-rs/core/src/tasks/mod.rs)
- [codex-rs/core/src/tasks/regular.rs](codex-rs/core/src/tasks/regular.rs)
- [codex-rs/core/src/tasks/review.rs](codex-rs/core/src/tasks/review.rs)
- [codex-rs/core/tests/suite/compact.rs](codex-rs/core/tests/suite/compact.rs)
- [codex-rs/core/tests/suite/compact_remote.rs](codex-rs/core/tests/suite/compact_remote.rs)
- [codex-rs/core/tests/suite/compact_resume_fork.rs](codex-rs/core/tests/suite/compact_resume_fork.rs)
- [codex-rs/core/tests/suite/resume_warning.rs](codex-rs/core/tests/suite/resume_warning.rs)
- [codex-rs/core/tests/suite/review.rs](codex-rs/core/tests/suite/review.rs)
- [codex-rs/core/tests/suite/snapshots/all__suite__token_budget__token_budget_new_context_window_tool_full_context.snap](codex-rs/core/tests/suite/snapshots/all__suite__token_budget__token_budget_new_context_window_tool_full_context.snap)
- [codex-rs/core/tests/suite/sqlite_state.rs](codex-rs/core/tests/suite/sqlite_state.rs)
- [codex-rs/core/tests/suite/token_budget.rs](codex-rs/core/tests/suite/token_budget.rs)
- [codex-rs/rollout/Cargo.toml](codex-rs/rollout/Cargo.toml)
- [codex-rs/rollout/src/compression.rs](codex-rs/rollout/src/compression.rs)
- [codex-rs/rollout/src/compression_tests.rs](codex-rs/rollout/src/compression_tests.rs)
- [codex-rs/rollout/src/lib.rs](codex-rs/rollout/src/lib.rs)
- [codex-rs/rollout/src/metadata_tests.rs](codex-rs/rollout/src/metadata_tests.rs)
- [codex-rs/rollout/src/recorder.rs](codex-rs/rollout/src/recorder.rs)
- [codex-rs/rollout/src/recorder_tests.rs](codex-rs/rollout/src/recorder_tests.rs)
- [codex-rs/rollout/src/search.rs](codex-rs/rollout/src/search.rs)
- [codex-rs/rollout/src/session_index.rs](codex-rs/rollout/src/session_index.rs)
- [codex-rs/rollout/src/session_index_tests.rs](codex-rs/rollout/src/session_index_tests.rs)
- [codex-rs/rollout/src/state_db_tests.rs](codex-rs/rollout/src/state_db_tests.rs)
- [codex-rs/rollout/src/tests.rs](codex-rs/rollout/src/tests.rs)
- [codex-rs/state/src/extract.rs](codex-rs/state/src/extract.rs)
- [codex-rs/state/src/runtime/threads.rs](codex-rs/state/src/runtime/threads.rs)
- [codex-rs/thread-store/src/local/search_threads.rs](codex-rs/thread-store/src/local/search_threads.rs)
- [codex-rs/tools/src/deepseek_tui_tool.rs](codex-rs/tools/src/deepseek_tui_tool.rs)

</details>



Open Interpreter manages conversational context through a sophisticated pipeline designed to maintain agent performance over long-running threads. As conversation history grows, it consumes more of the model's token window, leading to increased latency and potential loss of instruction adherence. To mitigate this, the system employs **Context Compaction**—a process of summarizing or pruning history to reclaim token space while preserving essential state.

## The ContextManager History Buffer

The `ContextManager` is the central authority for managing the `ResponseItem` history of a `CodexThread`. It maintains an ordered vector of items and tracks the "history version," which increments whenever the history is rewritten (e.g., during compaction or rollback).

### Key Responsibilities
- **Item Normalization**: Before sending history to a model via `for_prompt`, the manager applies normalization to ensure call/output pairs are intact and strips unsuited items like `GhostSnapshot` [codex-rs/core/src/context_manager/history.rs:141-144]().
- **Token Estimation**: It provides coarse token count estimates using byte-based heuristics to determine when compaction is necessary [codex-rs/core/src/context_manager/history.rs:162-169]().
- **Reference Baselines**: It stores a `reference_context_item` (a `TurnContextItem`). If this baseline exists, the system emits diffs for settings updates; if `None`, a full reinjection of context state is triggered [codex-rs/core/src/context_manager/history.rs:44-54]().
- **World State Integration**: It manages the `world_state_baseline`, allowing it to render diffs of environmental state (like CWD or environment variables) into the conversation as `ContextualUserFragment` items [codex-rs/core/src/context_manager/history.rs:88-105]().

### History Data Flow
The following diagram illustrates how items move from the raw history buffer into a model-ready prompt.

**Diagram: ContextManager Normalization and Prompt Preparation**
```mermaid
graph TD
    subgraph "ContextManager_Space" ["ContextManager Space"]
        CM_ITEMS["items: Vec<ResponseItem>"]
        REF_CTX["reference_context_item"]
        WS_BASE["world_state_baseline"]
    end

    subgraph "Code_Entities" ["Code Entities"]
        NORM["normalize_history()"]
        PROMPT_FN["for_prompt(input_modalities)"]
        REC_ITEMS["record_items(items, policy)"]
        UPD_WS["update_world_state(world_state)"]
    end

    REC_ITEMS --> CM_ITEMS
    UPD_WS -->|Generates Fragments| CM_ITEMS
    CM_ITEMS --> PROMPT_FN
    PROMPT_FN --> NORM
    NORM -->|Strips Internal Metadata| FINAL_VEC["Vec<ResponseItem>"]
    FINAL_VEC -->|Injected into| PROMPT_STRUCT["Prompt (codex-rs/core/src/client_common.rs)"]
```
Sources: [codex-rs/core/src/context_manager/history.rs:38-57](), [codex-rs/core/src/context_manager/history.rs:88-105](), [codex-rs/core/src/context_manager/history.rs:141-144]()

---

## Compaction Mechanisms

Compaction can be triggered automatically when token limits are approached or manually via the `/compact` slash command.

### 1. Auto-Compaction (Token-Limit Triggered)
When a turn starts in `run_turn`, the system evaluates the current token usage. If the threshold is exceeded, an "inline" compaction task is run before the primary model request.

- **Trigger Logic**: Triggered by a `CompactionReason::TokenLimit` when the estimated count exceeds the configured `AutoCompactTokenLimitScope` [codex-rs/core/src/session/turn.rs:154-160]().
- **Implementation**: `run_inline_auto_compact_task` handles the orchestration, synthesizing a `SUMMARIZATION_PROMPT` to ask the model to condense the history [codex-rs/core/src/compact.rs:99-129]().
- **Mid-turn Injection**: Mid-turn compaction uses `InitialContextInjection::BeforeLastUserMessage` to ensure the model sees the summary in the correct relative position to the pending user request [codex-rs/core/src/compact.rs:69-72]().

### 2. Manual Compaction
Users can force compaction using the `/compact` command. This initiates a `CompactTask` which dispatches to either local or remote compaction based on the provider's capabilities [codex-rs/core/src/tasks/compact.rs:22-44]().

### 3. Remote Compaction (API-Driven)
If the provider supports it (`supports_remote_compaction`), the system utilizes `run_remote_compact_task`. This delegates the summarization to the Responses API, which can handle large contexts more efficiently than a standard model turn [codex-rs/core/src/compact_remote.rs:73-104]().

- **Remote V2**: A newer implementation (`run_inline_remote_auto_compact_task_v2`) supports streaming compaction results and better error recovery [codex-rs/core/src/compact_remote_v2.rs:58-82]().

**Diagram: Compaction Task Dispatch**
```mermaid
graph TD
    subgraph "Natural_Language_Space" ["Natural Language Space"]
        USER_CMD["User types /compact"]
        AUTO_TRIG["Token limit reached in run_turn"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space"]
        CT["CompactTask (codex-rs/core/src/tasks/compact.rs)"]
        RUN_COMP["run_compact_task()"]
        RUN_REMOTE["run_remote_compact_task()"]
        RUN_REMOTE_V2["run_inline_remote_auto_compact_task_v2()"]
    end

    USER_CMD --> CT
    AUTO_TRIG -->|Auto Trigger| RUN_COMP
    CT -->|Check provider| RUN_COMP
    CT -->|Check provider| RUN_REMOTE
    RUN_REMOTE -->|V2 Feature Flag| RUN_REMOTE_V2
```
Sources: [codex-rs/core/src/tasks/compact.rs:30-44](), [codex-rs/core/src/compact_remote.rs:73-104](), [codex-rs/core/src/compact_remote_v2.rs:58-82]()

---

## Rollback and History Management

The system supports state restoration and history modification through several mechanisms:
- **Rollback**: When a turn is undone, the `ContextManager` uses its `history_version` to ensure consistency. Rollback may clear the `reference_context_item` to force a full state resync [codex-rs/core/src/context_manager/history.rs:50-53]().
- **Truncation**: If history exceeds even the limits allowed for a compaction prompt, the system applies `TruncationPolicy` to prune the oldest messages or tool outputs [codex-rs/core/src/context_manager/history.rs:121-135]().
- **Ghost Snapshots**: During compaction, the system records `ContextCompactionItem` into the rollout, which stores the pre-compaction state for potential debugging or reconstruction [codex-rs/core/src/compact_remote.rs:193-195]().

---

## ReviewTask Sub-Agent Workflow

The `ReviewTask` is a specialized form of context management where a "sub-agent" is spawned to analyze the current session's findings without polluting the main thread's history until the review is complete.

### Execution Flow
1. **Spawn**: `ReviewTask::run` calls `start_review_conversation`, which creates a one-shot `CodexThread` [codex-rs/core/src/tasks/review.rs:74-84]().
2. **Constraint**: The sub-agent is initialized with a restricted config (WebSearch, Collab, and SpawnCsv are disabled) and uses the `REVIEW_PROMPT` as its base instructions [codex-rs/core/src/tasks/review.rs:103-117]().
3. **Event Processing**: The parent thread listens for events from the sub-agent. It suppresses standard `AgentMessage` events in favor of structured `ReviewOutputEvent` data [codex-rs/core/src/tasks/review.rs:142-186]().
4. **Structured Output**: The reviewer model returns a text blob that is parsed into a `ReviewOutputEvent` containing `findings`, `overall_correctness`, and `overall_explanation` [codex-rs/core/src/tasks/review.rs:196-200]().
5. **Exit**: Upon completion, `exit_review_mode` renders the findings into a formatted block and appends an `ExitedReviewModeItem` to the main history [codex-rs/core/src/tasks/review.rs:85-87]().

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `ReviewTask` | Orchestrates the review sub-session | [codex-rs/core/src/tasks/review.rs:35]() |
| `start_review_conversation` | Spawns the one-shot sub-agent with restricted config | [codex-rs/core/src/tasks/review.rs:96]() |
| `parse_review_output_event` | Deserializes model text into structured findings | [codex-rs/core/src/tasks/review.rs:196]() |
| `REVIEW_PROMPT` | System instructions for the reviewer agent | [codex-rs/core/src/tasks/review.rs:117]() |

Sources: [codex-rs/core/src/tasks/review.rs:52-94](), [codex-rs/core/src/tasks/review.rs:96-140](), [codex-rs/core/src/tasks/review.rs:196-200]()

---

# Page: Model Client and API Communication

# Model Client and API Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/tests/suite/v2/web_search.rs](codex-rs/app-server/tests/suite/v2/web_search.rs)
- [codex-rs/codex-api/src/api_bridge.rs](codex-rs/codex-api/src/api_bridge.rs)
- [codex-rs/codex-api/src/api_bridge_tests.rs](codex-rs/codex-api/src/api_bridge_tests.rs)
- [codex-rs/codex-api/src/auth.rs](codex-rs/codex-api/src/auth.rs)
- [codex-rs/codex-api/src/common.rs](codex-rs/codex-api/src/common.rs)
- [codex-rs/codex-api/src/endpoint/compact.rs](codex-rs/codex-api/src/endpoint/compact.rs)
- [codex-rs/codex-api/src/endpoint/images.rs](codex-rs/codex-api/src/endpoint/images.rs)
- [codex-rs/codex-api/src/endpoint/mod.rs](codex-rs/codex-api/src/endpoint/mod.rs)
- [codex-rs/codex-api/src/endpoint/models.rs](codex-rs/codex-api/src/endpoint/models.rs)
- [codex-rs/codex-api/src/endpoint/responses.rs](codex-rs/codex-api/src/endpoint/responses.rs)
- [codex-rs/codex-api/src/endpoint/responses_websocket.rs](codex-rs/codex-api/src/endpoint/responses_websocket.rs)
- [codex-rs/codex-api/src/endpoint/search.rs](codex-rs/codex-api/src/endpoint/search.rs)
- [codex-rs/codex-api/src/endpoint/session.rs](codex-rs/codex-api/src/endpoint/session.rs)
- [codex-rs/codex-api/src/images.rs](codex-rs/codex-api/src/images.rs)
- [codex-rs/codex-api/src/lib.rs](codex-rs/codex-api/src/lib.rs)
- [codex-rs/codex-api/src/provider.rs](codex-rs/codex-api/src/provider.rs)
- [codex-rs/codex-api/src/requests/headers.rs](codex-rs/codex-api/src/requests/headers.rs)
- [codex-rs/codex-api/src/requests/responses.rs](codex-rs/codex-api/src/requests/responses.rs)
- [codex-rs/codex-api/src/safety_buffering.rs](codex-rs/codex-api/src/safety_buffering.rs)
- [codex-rs/codex-api/src/search.rs](codex-rs/codex-api/src/search.rs)
- [codex-rs/codex-api/src/sse/responses.rs](codex-rs/codex-api/src/sse/responses.rs)
- [codex-rs/codex-api/tests/clients.rs](codex-rs/codex-api/tests/clients.rs)
- [codex-rs/codex-api/tests/sse_end_to_end.rs](codex-rs/codex-api/tests/sse_end_to_end.rs)
- [codex-rs/codex-client/Cargo.toml](codex-rs/codex-client/Cargo.toml)
- [codex-rs/codex-client/src/lib.rs](codex-rs/codex-client/src/lib.rs)
- [codex-rs/core/src/client.rs](codex-rs/core/src/client.rs)
- [codex-rs/core/src/client_common.rs](codex-rs/core/src/client_common.rs)
- [codex-rs/core/src/client_tests.rs](codex-rs/core/src/client_tests.rs)
- [codex-rs/core/src/tools/handlers/extension_tools.rs](codex-rs/core/src/tools/handlers/extension_tools.rs)
- [codex-rs/core/tests/common/responses.rs](codex-rs/core/tests/common/responses.rs)
- [codex-rs/core/tests/responses_headers.rs](codex-rs/core/tests/responses_headers.rs)
- [codex-rs/core/tests/suite/client.rs](codex-rs/core/tests/suite/client.rs)
- [codex-rs/core/tests/suite/client_websockets.rs](codex-rs/core/tests/suite/client_websockets.rs)
- [codex-rs/core/tests/suite/collaboration_instructions.rs](codex-rs/core/tests/suite/collaboration_instructions.rs)
- [codex-rs/core/tests/suite/override_updates.rs](codex-rs/core/tests/suite/override_updates.rs)
- [codex-rs/core/tests/suite/prompt_caching.rs](codex-rs/core/tests/suite/prompt_caching.rs)
- [codex-rs/core/tests/suite/safety_buffering.rs](codex-rs/core/tests/suite/safety_buffering.rs)
- [codex-rs/ext/memories/src/tests.rs](codex-rs/ext/memories/src/tests.rs)
- [codex-rs/ext/web-search/Cargo.toml](codex-rs/ext/web-search/Cargo.toml)
- [codex-rs/ext/web-search/src/extension.rs](codex-rs/ext/web-search/src/extension.rs)
- [codex-rs/ext/web-search/src/output.rs](codex-rs/ext/web-search/src/output.rs)
- [codex-rs/ext/web-search/src/tool.rs](codex-rs/ext/web-search/src/tool.rs)
- [codex-rs/memories/write/src/runtime.rs](codex-rs/memories/write/src/runtime.rs)
- [codex-rs/model-provider/src/amazon_bedrock/error.rs](codex-rs/model-provider/src/amazon_bedrock/error.rs)
- [codex-rs/model-provider/src/amazon_bedrock/error_tests.rs](codex-rs/model-provider/src/amazon_bedrock/error_tests.rs)
- [codex-rs/protocol/src/error.rs](codex-rs/protocol/src/error.rs)
- [codex-rs/protocol/src/error_tests.rs](codex-rs/protocol/src/error_tests.rs)
- [codex-rs/tools/src/tool_call.rs](codex-rs/tools/src/tool_call.rs)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_auto_resolution_countdown.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_auto_resolution_countdown.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__error_event_bedrock_expired_signature_snapshot.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__error_event_bedrock_expired_signature_snapshot.snap)

</details>



The Model Client layer in Open Interpreter provides a detailed abstraction for communication with various AI model provider APIs such as OpenAI, Anthropic, Ollama, and others. This layer is responsible for managing network connection lifecycles, transforming internal request representations (`ResponseItem`s) into provider-specific formats, and handling streaming response protocols like Server-Sent Events (SSE) and WebSockets.

This page presents a full technical overview of the `ModelClient` and `ModelClientSession` classes, the transport mechanisms, the connection prewarming strategy, prompt construction techniques, streaming of `ResponseEvent`s, handling of turn metadata, and the use of sandbox tags.

---

## ModelClient and ModelClientSession

### Architecture Separation

The codebase distinguishes between long-lived session-level state and per-turn state by using two related but distinct types:

```mermaid
flowchart TD
    A["ModelClient\n(lives for whole Codex session)"] -- "creates" --> B["ModelClientSession\n(one per turn)"]
```

- **ModelClient** maintains stable configuration such as:
  - Auth managers and provider selections.
  - Session-related identifiers like `ThreadId`.
  - Transport fallback states and installation IDs for managing retries or connection strategies.

- **ModelClientSession** corresponds to a single turn during a conversation and manages turn-scoped state. It lazily opens and caches a WebSocket connection and stores transient routing tokens such as `x-codex-turn-state` for sticky routing.

This design allows the client to ensure session continuity while isolating each turn's distinct network interactions.

#### Class Origins
- `ModelClient`: defined and implemented in `codex-rs/core/src/client.rs` [lines 3-105]()
- `ModelClientSession`: created by `ModelClient` per turn [lines 11-20]()


### Connection Prewarming

When using WebSocket transport (v2 Responses API), connection prewarming is performed to minimize latency before the first streaming request:

- Prewarm sends a `response.create` request with `generate=false`.
- This ensures the connection is established, and provider-side sticky routing information (like previous response IDs) is obtained.
- Prewarm is a best-effort attempt done before the turn's first streamed request.
- If prewarm fails, fallback retry strategies are employed seamlessly.

This improves downstream request latencies, especially on the first call or when connection reuse is desired [codex-rs/core/src/client.rs:15-19]().

---

## Prompt Construction and Transformation

The agent's prompt (the conversational input) must be transformed and adapted before transmitting to the provider API, based on the specific model harness used and underlying protocol.

### `Prompt` Struct Overview

The `Prompt` struct (defined in `codex-rs/core/src/client_common.rs`) encapsulates the full payload sent to the API for a single model turn:

```rust
pub struct Prompt {
    pub input: Vec<ResponseItem>,
    pub(crate) tools: Vec<ToolSpec>,
    pub(crate) parallel_tool_calls: bool,
    pub(crate) cwd: Option<PathBuf>,
    pub base_instructions: BaseInstructions,
    pub output_schema: Option<Value>,
    pub output_schema_strict: bool,
}
```

- `input`: conversation context plus user inputs as response items.
- `tools`: available tools and extensions exposed to the model.
- `parallel_tool_calls`: whether parallel tool execution is allowed.
- `cwd`: current working directory injected for environment context.
- `base_instructions`: system instructions controlling the model behavior.
- `output_schema`: optional JSON schema defining expected output.
- `output_schema_strict`: if true, enforces strict validation.

#### Dataflow from Conversation to API

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CodexThread / ContextManager"] -- "Generates" --> B["Prompt (internal ResponseItem vector)"]
    end

    subgraph "Code Entity Space"
        B -- "Shell Outputs Re-serialization\n`reserialize_shell_outputs()`" --> C["Formatted Prompt"]
        C -- "`ModelClientSession::stream()` dispatches" --> D["Model Harness Request Builder"]
        D -- "build minimal / claude_code / swe_agent request" --> E["API Payload"]
    end

    subgraph "Transport Layer"
        E -- "sent via `ReqwestTransport` / SSE or WebSocket" --> F["Model Provider API"]
    end
```

### Key Prompt Processing Details

- **Shell Output Re-serialization**: If the `apply_patch` tool is available, shell outputs are converted from existing JSON patch outputs into structured text for better model reasoning.
- **Environment Context Injection**: `<environment_context>...</environment_context>` XML-style blocks are inserted containing:
  - Current working directory (`cwd`)
  - Active shell name
  - Current date and timezone
- **Harness-Specific Wrappers**: The prompt is shaped or restructured depending on the configured model harness like ClaudeCode or SweAgent. This applies special instructions or metadata headers to emulate particular provider APIs or features.

Prompt and request transformation code is orchestrated mainly in `ModelClientSession::stream()` and related request builders [codex-rs/core/src/client_common.rs:19-69](), [codex-rs/core/src/client.rs:117-147]().

---

## Transports and Streaming

Two primary transport modes support streaming responses from models:

### 1. Server-Sent Events (SSE)

SSE is the fallback for streaming over HTTP, using an HTTP client (`ReqwestTransport`). Events are parsed and delivered as `ResponseEvent`s via a channel-backed `ResponseStream`.

- `ResponseEvent` types include creation, text deltas, completions, rate limits, and model metadata.
- SSE streams parse lines conforming to the SSE spec and convert them into strongly-typed events.
- Used when the provider or configuration does not support WebSockets.

Implementation details in:
- `codex-rs/codex-api/src/sse/responses.rs` [lines 1-100]()
- `codex-rs/core/src/client_common.rs` [lines 112-130]()

### 2. WebSockets (Responses API v2)

For improved efficiency and multiplexing, WebSocket transport is used where providers support it.

#### WebSocket Connection Management

The WebSocket connection is encapsulated by the `ResponsesWebsocketConnection`:

- Internally manages a `WsStream` with inbound and outbound message channels.
- A dedicated pump Tokio task runs asynchronously to:
  - Receive messages, auto-respond to pings with pongs.
  - Queue inbound messages for consumption.
  - Serialize outbound commands through a command channel to avoid contention.
- Supports keepalive, error propagation, and idle timeouts.

```mermaid
sequenceDiagram
    participant Client
    participant WsStreamTask
    participant WebSocketServer
    
    Client->>WsStreamTask: Send WsCommand::Send(message)
    WsStreamTask->>WebSocketServer: Send(message)
    WebSocketServer->>WsStreamTask: Send(Message::Pong / Text / Close)
    WsStreamTask->>Client: Receive messages via mpsc channel
```

Key structures:

- `WsStream`: manages the actual WebSocket connection pump task [codex-rs/codex-api/src/endpoint/responses_websocket.rs:48-152]()
- `ResponsesWebsocketConnection`: wraps the stream, idle timeout, telemetry, and protocol details [codex-rs/codex-api/src/endpoint/responses_websocket.rs:160-285]()

---

## ResponseEvent Streaming

The stream interface yields `ResponseEvent`s, which represent various stages and elements of the model output.

Common `ResponseEvent` variants include:

| Event Type                 | Description                                       |
|----------------------------|-------------------------------------------------|
| `Created`                  | Server acknowledged the start of a response.    |
| `OutputItemAdded`          | New item added (e.g., a message chunk).          |
| `OutputTextDelta`          | Incremental text output chunk.                     |
| `ToolCallInputDelta`       | Partial tool call input sent.                      |
| `Completed`                | Final event signaling end of generation.          |
| `ModelVerifications`       | Security or verification metadata from server.   |
| `SafetyBuffering`          | Safety buffering metadata (recommendation to retry with faster model). |
| `ServerModel`              | Server Model info header event.                    |
| `RateLimits`               | Rate limit snapshot metadata.                      |

Events are parsed from SSE or WebSocket messages and emitted onto the consumer stream [codex-rs/codex-api/src/sse/responses.rs](), [codex-rs/core/src/client_common.rs:74-121]().

---

## Turn Metadata and Sandbox Tags

### Turn Metadata Headers

The client injects a rich set of headers to facilitate observability, routing, and security enforcement:

| Header                    | Purpose                                                  |
|---------------------------|----------------------------------------------------------|
| `x-openai-subagent`       | Identifies subagent requests like `review`.              |
| `x-codex-window-id`       | Unique identifier per user interface window/context.     |
| `x-client-request-id`     | Tracing request id set to the `ThreadId`.                |
| `x-codex-turn-metadata`   | JSON metadata for turn-scoped identity and session info. |
| `x-codex-sandbox`         | Sandbox tags indicating environment restrictions.        |

These headers are assembled and injected by the `ModelClient` before sending requests to the provider. Tests confirm presence and correctness in various scenarios [codex-rs/core/tests/responses_headers.rs](), [codex-rs/core/tests/suite/client_websockets.rs](), [codex-rs/core/src/client.rs:170-200]().

### Sandbox Tags

Sandbox tags are string identifiers indicating the allowed permissions for the running environment, such as `read-only`, `danger-full-access`, or `none`. They are used internally and passed to the provider in headers to inform or restrict model tool execution capabilities and external interaction scope.

This is part of security hardening and policy enforcement integrated with the broader sandboxing system in Open Interpreter [codex-rs/app-server/tests/suite/v2/realtime_conversation.rs:160-172]().

---

## Realtime Communication Integration

Open Interpreter includes a `RealtimeConversationManager` that manages voice and low-latency interactions using WebSocket or WebRTC transport layers.

```mermaid
graph LR
    subgraph "Core Agent"
        A["RealtimeConversationManager"] -- manages --> B["ConversationState"]
    end

    subgraph "Transport Layer"
        B -- spawns --> C["RealtimeInputTask"]
        C -- uses --> D["RealtimeWebsocketWriter"]
        C -- listens --> E["RealtimeWebsocketEvents"]
    end

    subgraph "Wire Protocol"
        D -- JSON-RPC / Binary --> F["OpenAI Realtime API"]
    end
```

- Supports legacy V1 and advanced V2 protocol versions that integrate background agents.
- Audio buffering uses bounded `mpsc` channels to prevent UI thread blocking.
- When the realtime model requires complex capabilities, it "hands off" to a background agent responsible for processing and streams back progress updates.

This integration enables responsive voice interactions and advanced multimodal sessions [codex-rs/core/src/realtime_conversation.rs:89-105](), [codex-rs/core/src/realtime_conversation.rs:187-197](), [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:66-70]().

---

# Summary Diagram: Model Client Lifecycle

```mermaid
graph LR
    subgraph "CLI / TUI / Exec Layer"
        UserInput["User Input"]
    end

    subgraph "Core Agent"
        MC[ModelClient]
        MCS[ModelClientSession]
        PromptBuilder[Prompt Construction]
        StreamHandler[ResponseEvent Stream Handler]
    end

    subgraph "Transport"
        SSE["SSE Transport (Reqwest)"]
        WS["WebSocket Transport (Responses API v2)"]
    end

    subgraph "Provider API"
        Provider["Model Provider API"]
    end

    UserInput --> PromptBuilder
    PromptBuilder --> MC
    MC -- "creates" --> MCS
    MCS --> StreamHandler
    StreamHandler -->|SSE| SSE
    StreamHandler -->|WebSocket| WS
    SSE --> Provider
    WS --> Provider
```

---

# Sources

- `codex-rs/core/src/client.rs:1-105`  
- `codex-rs/core/src/client_common.rs:19-85`  
- `codex-rs/codex-api/src/endpoint/responses_websocket.rs:41-152`  
- `codex-rs/codex-api/src/sse/responses.rs:1-100`  
- `codex-rs/core/tests/suite/client_websockets.rs`  
- `codex-rs/core/tests/responses_headers.rs`  
- `codex-rs/app-server/tests/suite/v2/realtime_conversation.rs:160-172`  
- `codex-rs/core/src/realtime_conversation.rs:89-105, 187-197`  
- `codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:66-70`

---

# Page: Multi-Agent System

# Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/core/src/agent/builtins/explorer.toml](codex-rs/core/src/agent/builtins/explorer.toml)
- [codex-rs/core/src/agent/registry.rs](codex-rs/core/src/agent/registry.rs)
- [codex-rs/core/src/agent/registry_tests.rs](codex-rs/core/src/agent/registry_tests.rs)
- [codex-rs/core/src/agent/role.rs](codex-rs/core/src/agent/role.rs)
- [codex-rs/core/src/agent/role_tests.rs](codex-rs/core/src/agent/role_tests.rs)
- [codex-rs/core/src/apps/render.rs](codex-rs/core/src/apps/render.rs)
- [codex-rs/core/src/context/apps_instructions.rs](codex-rs/core/src/context/apps_instructions.rs)
- [codex-rs/core/src/context/world_state/apps_instructions.rs](codex-rs/core/src/context/world_state/apps_instructions.rs)
- [codex-rs/core/src/context/world_state/apps_instructions_tests.rs](codex-rs/core/src/context/world_state/apps_instructions_tests.rs)
- [codex-rs/core/src/tools/handlers/multi_agents.rs](codex-rs/core/src/tools/handlers/multi_agents.rs)
- [codex-rs/core/src/tools/handlers/multi_agents/close_agent.rs](codex-rs/core/src/tools/handlers/multi_agents/close_agent.rs)
- [codex-rs/core/src/tools/handlers/multi_agents/resume_agent.rs](codex-rs/core/src/tools/handlers/multi_agents/resume_agent.rs)
- [codex-rs/core/src/tools/handlers/multi_agents/send_input.rs](codex-rs/core/src/tools/handlers/multi_agents/send_input.rs)
- [codex-rs/core/src/tools/handlers/multi_agents/spawn.rs](codex-rs/core/src/tools/handlers/multi_agents/spawn.rs)
- [codex-rs/core/src/tools/handlers/multi_agents/wait.rs](codex-rs/core/src/tools/handlers/multi_agents/wait.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_common.rs](codex-rs/core/src/tools/handlers/multi_agents_common.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_spec.rs](codex-rs/core/src/tools/handlers/multi_agents_spec.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_spec_tests.rs](codex-rs/core/src/tools/handlers/multi_agents_spec_tests.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_tests.rs](codex-rs/core/src/tools/handlers/multi_agents_tests.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_v2.rs](codex-rs/core/src/tools/handlers/multi_agents_v2.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_v2/followup_task.rs](codex-rs/core/src/tools/handlers/multi_agents_v2/followup_task.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_v2/list_agents.rs](codex-rs/core/src/tools/handlers/multi_agents_v2/list_agents.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_v2/message_tool.rs](codex-rs/core/src/tools/handlers/multi_agents_v2/message_tool.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_v2/send_message.rs](codex-rs/core/src/tools/handlers/multi_agents_v2/send_message.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs](codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs)
- [codex-rs/core/src/tools/handlers/multi_agents_v2/wait.rs](codex-rs/core/src/tools/handlers/multi_agents_v2/wait.rs)
- [codex-rs/core/templates/search_tool/tool_description.md](codex-rs/core/templates/search_tool/tool_description.md)
- [codex-rs/core/tests/suite/mcp_tool_exposure.rs](codex-rs/core/tests/suite/mcp_tool_exposure.rs)
- [codex-rs/core/tests/suite/plugins.rs](codex-rs/core/tests/suite/plugins.rs)
- [codex-rs/core/tests/suite/search_tool.rs](codex-rs/core/tests/suite/search_tool.rs)
- [codex-rs/core/tests/suite/spawn_agent_description.rs](codex-rs/core/tests/suite/spawn_agent_description.rs)
- [codex-rs/core/tests/suite/subagent_notifications.rs](codex-rs/core/tests/suite/subagent_notifications.rs)

</details>



The Multi-Agent System (MAS) in Open Interpreter allows a root agent to delegate tasks to sub-agents, enabling parallel execution and specialized role-based processing. This system is managed via `AgentControl` and exposed to models through a set of collaboration tools.

## Agent Roles and Configuration

Agents are instantiated with specific roles that define their system instructions, model selection, and tool access. Roles are implemented as configuration layers applied on top of a session's base configuration [codex-rs/core/src/agent/role.rs:1-7]().

### Built-in Roles
*   **Default**: The standard agent role used when no specific `agent_type` is provided [codex-rs/core/src/agent/role.rs:29-29]().
*   **Explorer**: A specialized role designed for codebase exploration and research [codex-rs/core/src/agent/builtins/explorer.toml]().
*   **Worker**: Optimized for heads-down execution of specific sub-tasks defined by the orchestrator.

### Role Application Logic
When a sub-agent is spawned, the system resolves the role configuration from `config.toml` or built-in defaults [codex-rs/core/src/agent/role.rs:40-48](). The `apply_role_to_config` function ensures that the parent's runtime choices (like the specific model provider) are preserved unless the role explicitly overrides them [codex-rs/core/src/agent/role.rs:32-39]().

Sources: [codex-rs/core/src/agent/role.rs:1-85](), [codex-rs/core/src/agent/builtins/explorer.toml]().

## AgentControl and Lifecycle

`AgentControl` is the central service responsible for spawning, tracking, and communicating with agents across different threads.

### Key Operations
| Operation | Description | Code Entity |
| :--- | :--- | :--- |
| **Spawn** | Creates a new `CodexThread` with a unique `ThreadId` and metadata. | `spawn_agent_with_communication` [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:117-128]() |
| **Close** | Terminates an agent thread and cleans up associated resources. | `close_agent` [codex-rs/core/src/tools/handlers/multi_agents/close_agent.rs:20-20]() |
| **Interrupt** | Stops the current turn of an agent to inject high-priority input. | `send_inter_agent_communication` with `trigger_turn: true` [codex-rs/core/src/tools/handlers/multi_agents_v2/message_tool.rs:113-114]() |
| **Wait** | Blocks the caller until the target agent completes its current task. | `wait_for_agent` [codex-rs/core/src/tools/handlers/multi_agents_v2/wait.rs:39-39]() |

### Spawn Depth Protection
To prevent infinite recursion or resource exhaustion, the system tracks `next_thread_spawn_depth` [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:61-61](). If the depth exceeds `agent_max_depth`, the spawn request is rejected with an error [codex-rs/core/src/tools/handlers/multi_agents/spawn.rs:66-71]().

Sources: [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:1-136](), [codex-rs/core/src/tools/handlers/multi_agents/spawn.rs:66-71](), [codex-rs/core/src/tools/handlers/multi_agents_v2/wait.rs:39-39](), [codex-rs/core/src/tools/handlers/multi_agents/close_agent.rs:20-20](), [codex-rs/core/src/tools/handlers/multi_agents_v2/message_tool.rs:113-114]().

## Inter-Agent Communication

Communication between agents is handled through `InterAgentCommunication` payloads. This allows agents to pass messages, tool outputs, and context without direct user intervention.

### Communication Flow (Natural Language to Code)
The following diagram bridges the model's intent to use tools with the underlying Rust implementation.

**Diagram: Multi-Agent Tool Dispatch**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model: 'Spawn a worker to fix the bug'"]
        B["Model: 'Wait for task_1 to finish'"]
        C["Model: 'Send message to task_1'"]
        D["Model: 'Interrupt task_1 with new instructions'"]
    end

    subgraph "Code Entity Space (codex-rs/core)"
        A -->|Tool Call: spawn_agent| H["multi_agents_v2::spawn::Handler"]
        B -->|Tool Call: wait_agent| I["multi_agents_v2::wait::Handler"]
        C -->|Tool Call: send_message| J["multi_agents_v2::send_message::Handler"]
        D -->|Tool Call: followup_task| K["multi_agents_v2::followup_task::Handler"]
        
        H -->|Calls| L["AgentControl::spawn_agent_with_communication"]
        I -->|Calls| M["AgentControl::wait_for_agent"]
        J -->|Calls| N["AgentControl::send_inter_agent_communication (QueueOnly)"]
        K -->|Calls| O["AgentControl::send_inter_agent_communication (TriggerTurn)"]
        
        L -->|Creates| P["CodexThread (Sub-agent)"]
        M -->|Polls| Q["AgentStatus"]
        N -->|Queues message| P
        O -->|Triggers turn| P
    end
    
    subgraph "Events (codex-protocol)"
        L -.-> R["CollabAgentSpawnBeginEvent"]
        P -.-> S["CollabAgentInteractionBeginEvent"]
        N -.-> T["InterAgentCommunication (queued)"]
        O -.-> U["InterAgentCommunication (triggered)"]
    end
```
Sources: [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:26-35](), [codex-rs/core/src/tools/handlers/multi_agents.rs:1-34](), [codex-rs/core/src/tools/handlers/multi_agents_v2/wait.rs:26-35](), [codex-rs/core/src/tools/handlers/multi_agents_v2/send_message.rs:26-35](), [codex-rs/core/src/tools/handlers/multi_agents_v2/followup_task.rs:26-35](), [codex-rs/core/src/tools/handlers/multi_agents_v2/message_tool.rs:109-114]().

## Multi-Agent Handlers (v1 vs v2)

Open Interpreter supports two versions of multi-agent toolsets, configured via `multi_agent_v2` flags in `ToolsConfig`. The version used is determined by the `multi_agent_version_from_features` method on the `Config` object [codex-rs/core/src/tools/handlers/multi_agents_tests.rs:144-144]().

### Tool Comparison
| Feature | v1 (Legacy) | v2 (Current) |
| :--- | :--- | :--- |
| **Namespace** | `multi_agent_v1` [codex-rs/core/src/tools/handlers/multi_agents_spec.rs:11-11]() | No explicit namespace (function tools) |
| **Spawn Tool** | `multi_agent_v1.spawn_agent` [codex-rs/core/src/tools/handlers/multi_agents_spec.rs:62-75]() | `spawn_agent` [codex-rs/core/src/tools/handlers/multi_agents_spec.rs:95-109]() |
| **Identification** | Uses raw `ThreadId` (UUID) | Uses human-readable `task_name` [codex-rs/core/src/tools/handlers/multi_agents_spec.rs:87-93]() |
| **Messaging** | `multi_agent_v1.send_input` [codex-rs/core/src/tools/handlers/multi_agents_spec.rs:142-149]() | `send_message` [codex-rs/core/src/tools/handlers/multi_agents_spec.rs:171-178]() / `followup_task` [codex-rs/core/src/tools/handlers/multi_agents_spec.rs:200-207]() |
| **Context Forking** | `fork_context` (boolean) [codex-rs/core/src/tools/handlers/multi_agents/spawn.rs:133-134]() | `fork_turns` (string, e.g., "all", "none", "5") [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:187-188]() |
| **Output** | Returns ID and Nickname | Returns Task Name and Nickname [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:161-168]() |
| **Interrupt** | `send_input` with `interrupt=true` [codex-rs/core/src/tools/handlers/multi_agents_spec.rs:130-134]() | `followup_task` [codex-rs/core/src/tools/handlers/multi_agents_spec.rs:200-207]() |
| **List Agents** | Not directly available as a tool | `list_agents` [codex-rs/core/src/tools/handlers/multi_agents_v2/list_agents.rs:26-35]() |
| **Interrupt Agent** | Not directly available as a tool | `interrupt_agent` [codex-rs/core/src/tools/handlers/multi_agents_v2/interrupt_agent.rs:26-35]() |

### V2 Handler Implementation
The v2 handlers are located in `codex-rs/core/src/tools/handlers/multi_agents_v2/`.
*   **Spawn**: `Handler` in `spawn.rs` parses `SpawnAgentArgs`, applies roles, and initiates the thread via `AgentControl::spawn_agent_with_communication` [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:13-26]().
*   **Wait**: `Handler` in `wait.rs` implements timeout logic with `DEFAULT_WAIT_TIMEOUT_MS` (30s) and `MAX_WAIT_TIMEOUT_MS` (1h) [codex-rs/core/src/tools/handlers/multi_agents_common.rs:4-6]().
*   **Send Message**: `Handler` in `send_message.rs` uses `handle_message_string_tool` with `MessageDeliveryMode::QueueOnly` [codex-rs/core/src/tools/handlers/multi_agents_v2/send_message.rs:37-40]().
*   **Followup Task**: `Handler` in `followup_task.rs` uses `handle_message_string_tool` with `MessageDeliveryMode::TriggerTurn` [codex-rs/core/src/tools/handlers/multi_agents_v2/followup_task.rs:37-40]().
*   **List Agents**: `Handler` in `list_agents.rs` retrieves agent information from `AgentControl` [codex-rs/core/src/tools/handlers/multi_agents_v2/list_agents.rs:37-40]().
*   **Interrupt Agent**: `Handler` in `interrupt_agent.rs` calls `AgentControl::interrupt_agent` [codex-rs/core/src/tools/handlers/multi_agents_v2/interrupt_agent.rs:37-40]().

Sources: [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:1-100](), [codex-rs/core/src/tools/handlers/multi_agents_v2/wait.rs:1-40](), [codex-rs/core/src/tools/handlers/multi_agents_v2/send_message.rs:1-40](), [codex-rs/core/src/tools/handlers/multi_agents_v2/followup_task.rs:1-40](), [codex-rs/core/src/tools/handlers/multi_agents_v2/list_agents.rs:1-40](), [codex-rs/core/src/tools/handlers/multi_agents_v2/interrupt_agent.rs:1-40](), [codex-rs/core/src/tools/handlers/multi_agents_common.rs:1-10](), [codex-rs/core/src/tools/handlers/multi_agents_spec.rs:1-207](), [codex-rs/core/src/tools/handlers/multi_agents/spawn.rs:133-134](), [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:187-188](), [codex-rs/core/src/tools/handlers/multi_agents_tests.rs:144-144]().

## Orchestrator Template

The `orchestrator.md` template defines the high-level behavioral logic for the root agent when managing sub-agents.

**Key Guidelines:**
*   **Parallelism**: Prefer multiple sub-agents to parallelize work and save time [codex-rs/core/templates/agents/orchestrator.md:38-38]().
*   **Coordination**: When sub-agents are active, the orchestrator's primary role is coordination, not direct execution [codex-rs/core/templates/agents/orchestrator.md:41-41]().
*   **Blocking**: The orchestrator should wait for sub-agents before yielding to the user, unless the user asks a direct question [codex-rs/core/templates/agents/orchestrator.md:39-40]().

**Diagram: Orchestration Workflow**
```mermaid
sequenceDiagram
    participant O as Orchestrator (Root Agent)
    participant AC as AgentControl
    participant W as Worker Agent
    participant E as Explorer Agent
    
    O->>AC: spawn_agent(task="refactor", role="worker")
    AC->>W: Start Thread (Worker)
    O->>AC: spawn_agent(task="research", role="explorer")
    AC->>E: Start Thread (Explorer)
    
    O->>W: assign_task("Refactor main.rs")
    O->>E: assign_task("Research best practices")
    
    Note over W: Processing Refactor...
    Note over E: Processing Research...
    
    O->>AC: wait_agent(target="refactor")
    W-->>AC: Task Complete
    AC-->>O: Result: Success (Refactor)
    
    O->>AC: wait_agent(target="research")
    E-->>AC: Task Complete
    AC-->>O: Result: Success (Research)
    
    O->>O: Synthesize Results & Summarize to User
```
Sources: [codex-rs/core/templates/agents/orchestrator.md:30-43](), [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:117-128](), [codex-rs/core/src/tools/handlers/multi_agents_v2/wait.rs:39-39](), [codex-rs/core/src/tools/handlers/multi_agents_v2/followup_task.rs:37-40]().

---

# Page: Memories Subsystem

# Memories Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/codex-api/src/common.rs](codex-rs/codex-api/src/common.rs)
- [codex-rs/codex-api/src/endpoint/responses_websocket.rs](codex-rs/codex-api/src/endpoint/responses_websocket.rs)
- [codex-rs/codex-api/src/safety_buffering.rs](codex-rs/codex-api/src/safety_buffering.rs)
- [codex-rs/codex-api/src/sse/responses.rs](codex-rs/codex-api/src/sse/responses.rs)
- [codex-rs/core/src/client.rs](codex-rs/core/src/client.rs)
- [codex-rs/core/src/client_common.rs](codex-rs/core/src/client_common.rs)
- [codex-rs/core/src/client_tests.rs](codex-rs/core/src/client_tests.rs)
- [codex-rs/core/src/context/contextual_user_message_tests.rs](codex-rs/core/src/context/contextual_user_message_tests.rs)
- [codex-rs/core/tests/common/responses.rs](codex-rs/core/tests/common/responses.rs)
- [codex-rs/core/tests/responses_headers.rs](codex-rs/core/tests/responses_headers.rs)
- [codex-rs/core/tests/suite/client.rs](codex-rs/core/tests/suite/client.rs)
- [codex-rs/core/tests/suite/client_websockets.rs](codex-rs/core/tests/suite/client_websockets.rs)
- [codex-rs/core/tests/suite/collaboration_instructions.rs](codex-rs/core/tests/suite/collaboration_instructions.rs)
- [codex-rs/core/tests/suite/override_updates.rs](codex-rs/core/tests/suite/override_updates.rs)
- [codex-rs/core/tests/suite/prompt_caching.rs](codex-rs/core/tests/suite/prompt_caching.rs)
- [codex-rs/core/tests/suite/safety_buffering.rs](codex-rs/core/tests/suite/safety_buffering.rs)
- [codex-rs/ext/goal/BUILD.bazel](codex-rs/ext/goal/BUILD.bazel)
- [codex-rs/ext/goal/Cargo.toml](codex-rs/ext/goal/Cargo.toml)
- [codex-rs/ext/goal/src/accounting.rs](codex-rs/ext/goal/src/accounting.rs)
- [codex-rs/ext/goal/src/api.rs](codex-rs/ext/goal/src/api.rs)
- [codex-rs/ext/goal/src/events.rs](codex-rs/ext/goal/src/events.rs)
- [codex-rs/ext/goal/src/extension.rs](codex-rs/ext/goal/src/extension.rs)
- [codex-rs/ext/goal/src/lib.rs](codex-rs/ext/goal/src/lib.rs)
- [codex-rs/ext/goal/src/runtime.rs](codex-rs/ext/goal/src/runtime.rs)
- [codex-rs/ext/goal/src/spec.rs](codex-rs/ext/goal/src/spec.rs)
- [codex-rs/ext/goal/src/steering.rs](codex-rs/ext/goal/src/steering.rs)
- [codex-rs/ext/goal/src/tool.rs](codex-rs/ext/goal/src/tool.rs)
- [codex-rs/ext/goal/templates/goals/budget_limit.md](codex-rs/ext/goal/templates/goals/budget_limit.md)
- [codex-rs/ext/goal/templates/goals/continuation.md](codex-rs/ext/goal/templates/goals/continuation.md)
- [codex-rs/ext/goal/templates/goals/objective_updated.md](codex-rs/ext/goal/templates/goals/objective_updated.md)
- [codex-rs/ext/goal/tests/goal_extension_backend.rs](codex-rs/ext/goal/tests/goal_extension_backend.rs)
- [codex-rs/memories/write/src/runtime.rs](codex-rs/memories/write/src/runtime.rs)

</details>



The Memories Subsystem implements a structured two-phase pipeline for extracting, maintaining, and consolidating long-term memories from conversation sessions. It transforms raw conversational rollouts into structured markdown summaries and a unified global handbook, `MEMORY.md`, which serves as persistent agent context guiding subsequent interactions. This subsystem forms an autonomous background pipeline relying on SQLite for job scheduling and intermediate storage, integrating with the broader session and thread management infrastructure.

---

## Architecture Overview

The pipeline operates in two distinct phases working collaboratively to keep the agent's memory both fresh and consolidated across thread lifecycles:

- **Phase 1: Parallel Extraction** — Extracts raw memories concurrently from individual conversation rollouts.
- **Phase 2: Global Consolidation** — Combines all individual memories into a single coherent global handbook.

These phases correspond to Rust data entities and persistent storage structures coordinated primarily within the `memories` modules and the state runtime.

### Memory Pipeline Entity Map

This diagram illustrates the bridge between the informal "memory" concepts and their concrete code and storage representations, demonstrating the data flow from conversation history to the consolidated handbook.

```mermaid
graph TD
  %% Natural Language Entities
  NL[/"Natural Language Space"/]
  A["Conversation History"]
  B["Raw Memory (Markdown)"]
  C["Consolidated Handbook (`MEMORY.md`)"]

  %% Code Entity and Storage
  CE[/"Code Entity Space (codex-rs)"/]
  E["RolloutItem (Conversation event)"]
  F["Stage1Output JSON (Phase 1 result)"]
  G["Global Manual Handbook file"]

  subgraph Persistence
    H["stage1_outputs SQLite table"]
    I["jobs SQLite table tracking memory jobs"]
  end

  %% Relationship flows
  NL --> |"Phase 1 Extraction"| E
  E --> |"Model output"| F
  F --> |"SQLite insert"| H
  H --> |"Phase 2 Consolidation"| G

  I --> |"Job kind filter"| J["memory_stage1 (phase 1 jobs)"]
  I --> |"Job kind filter"| K["memory_consolidate_global (phase 2 job)"]
```

Sources: [codex-rs/core/src/memories/mod.rs:1-16](), [codex-rs/state/src/runtime/memories.rs:22-24](), [codex-rs/state/src/model/memories.rs:1-20]()

---

## Phase 1: Parallel Extraction of Memories

Phase 1 concentrates on identifying stale conversation threads which have had new activity since their last memory extraction job. It runs multiple extraction jobs in parallel, each focusing on a specific thread's rollout history.

### Key Steps

1. **Job Claiming and Scheduling**  
   The subsystem queries the `threads` table for active threads whose `updated_at_ms` timestamp indicates new activity beyond the last successful memory extraction watermark. These threads are claimed via job records in the SQLite `jobs` table with kind `"memory_stage1"`. This claim process ensures idempotency and parallel safety [codex-rs/state/src/runtime/memories.rs:111-203]().

2. **Data Retrieval and Input Construction**  
   For each claimed thread, the system assembles relevant `RolloutItem`s representing that thread's execution history. This is wrapped into a memory extraction prompt targeting the agent model (typically the lightweight `gpt-5.4-mini` profile by default).

3. **Extraction Invocation**  
   The model client streams the prompt and collects the extracted memory as JSON, encapsulated in a `StageOneOutput` structure. This capture includes detailed raw markdown text representing the thread's memory, plus a rolled-up textual summary for indexing [codex-rs/core/src/memories/phase1.rs:70-80](), [codex-rs/core/src/memories/mod.rs:38-42]().

4. **Persisting Results**  
   The JSON output (`StageOneOutput`) is upserted into the `stage1_outputs` table within the state SQLite database for later consolidation.

### Operation Diagram

```mermaid
sequenceDiagram
    participant Starter as StateRuntime
    participant DB as SQLite jobs & outputs
    participant LLM as ModelClient (Phase1 agent)

    Starter->>DB: claim_stage1_jobs_for_startup()
    DB-->>Starter: staged job claims (threads requiring extraction)
    loop Parallel Extraction (max 8 concurrency)
        Starter->>LLM: submit rollout history prompt
        LLM-->>Starter: StageOneOutput JSON (raw_memory, rollout_summary)
        Starter->>DB: upsert_stage1_output(job, output)
    end
```

Sources: [codex-rs/core/src/memories/phase1.rs:87-124](), [codex-rs/core/src/memories/mod.rs:44-45]()

---

## Phase 2: Global Consolidation Agent

Phase 2 runs as a singleton, responsible for gathering all extracted raw memories and merging them into a coherent and unified global memory handbook.

### Important Characteristics

- **Global Locking**  
  To prevent concurrent file corruption or conflicting consolidation workflows, Phase 2 enforces a global singleton pattern guarded by locking the memory job [codex-rs/state/src/runtime/memories.rs:23-24]().

- **Materialization to Filesystem**  
  The subsystem materializes individual `Stage1Output` JSON results from the database into markdown files under a `rollout_summaries/` directory within the memory root (`~/.codex/memories`). Each file is named with a slug derived from the thread ID and timestamp, facilitating manual inspection or external tools usage [codex-rs/core/src/memories/storage.rs:23-39]().

- **Launch Consolidation Agent**  
  A dedicated Phase 2 consolidation agent is launched as a subagent, typically using a higher capacity model (`gpt-5.4` or similar). This agent reads the `raw_memories.md` file (which aggregates all individual markdowns), processes the global context, and then produces an updated `MEMORY.md` handbook [codex-rs/core/src/memories/phase2.rs:142-154]().

- **Global Handbook Files**  
  The global `MEMORY.md` file is the primary consolidated memory artifact that injects persistent knowledge into future prompt context.

### File Structure under memory_root (~/.codex/memories)

| File/Directory         | Purpose                                       |
|-----------------------|-----------------------------------------------|
| `MEMORY.md`           | Consolidated handbook output                    |
| `raw_memories.md`     | Aggregated Phase 1 raw memory markdown          |
| `rollout_summaries/`  | Individual memory markdown files per thread    |
| `memories_extensions/`| Optional external memory source extensions     |

Sources: [codex-rs/core/src/memories/mod.rs:27-31](), [codex-rs/core/src/memories/storage.rs:1-20]()

---

## Memory Extensions

The Memories Subsystem supports external `memories_extensions` which can provide domain-specific contextual hinting or supplemental memory content. 

- **Location**  
  Extension resources are managed under `memories_extensions/<extension_name>/` subdirectories inside the memory root on disk [codex-rs/core/src/memories/prompts.rs:59-71]().

- **Instructions File**  
  If an extension directory contains an `instructions.md` file, the Phase 2 consolidation agent will read it to tailor how that memory source is interpreted and integrated [codex-rs/core/src/memories/prompts.rs:67-70]().

- **Retention / Cleanup**  
  Old extension resources exceeding the configured retention period (default ~30 days) are automatically pruned by the system to avoid stale or large data accumulation [codex-rs/core/src/memories/extensions.rs:1-20](), [codex-rs/core/src/memories/phase2.rs:121-125]().

Sources: [codex-rs/core/src/memories/prompts.rs:86-132](), [codex-rs/core/src/memories/mod.rs:113-115]()

---

## Read-Path Injection into Agent Prompts

The Memories Subsystem integrates with the prompt construction process to inject context from consolidated memories, strengthening the agent's knowledge base during turn generation:

| Component          | Behavior                                                              | Source                              |
|--------------------|-----------------------------------------------------------------------|-----------------------------------|
| **Global Context**  | Injects the entire `MEMORY.md` content if it exists at initialization. | [codex-rs/core/src/memories/prompts.rs:125-131]() |
| **Token Limits**    | Memory content is truncated to 5,000 tokens to preserve prompt slot.  | [codex-rs/core/src/memories/mod.rs:50-50]() |
| **Usage Tracking**  | Calls to `record_stage1_output_usage` log citations in SQLite for analytics. | [codex-rs/state/src/runtime/memories.rs:64-95]() |

This injection occurs during the agent's session startup to ensure persistent long-term knowledge is referenced in the system prompt.

---

## Persistence and Logs

### SQLite State Management

- The subsystem uses two key SQLite databases within the `StateRuntime`:
  - **State DB:** Stores jobs related to memory extraction and consolidation as well as cached Stage 1 outputs [codex-rs/state/src/runtime.rs:87-93]().
  - **Logs DB:** Responsible for telemetry logs, capped to prevent excessive growth, and partitioned by thread or process identifiers for efficient management [codex-rs/state/src/runtime/logs.rs:17-66]().

### Log Partitioning and Size Limits

- Logs are restricted to 10 MiB or 1,000 rows per partition.
- Partitioning keys include `thread_id` or `process_uuid`.
- Cleaning of old logs happens automatically on batch inserts via pruning mechanisms.

| Column Name       | Type  | Description                            |
|-------------------|-------|------------------------------------|
| `ts`              | i64   | Unix timestamp in seconds            |
| `feedback_log_body`| TEXT  | Rendered log content for UI / API    |
| `estimated_bytes`  | i64   | Used to enforce partition size caps  |

Sources: [codex-rs/state/src/runtime/logs.rs:17-43](), [codex-rs/state/src/log_db.rs:47-50]()

---

# Summary Mermaid Diagram: Natural Language Pipeline to Code Entities

This diagram aligns key memory subsystem components with their concrete Rust types and storage locations.

```mermaid
graph LR
  NL[/"Natural Language Space"/]
  NL["Conversation History"] -->|Parallel Extraction| RolloutItem["codex_protocol::protocol::RolloutItem"]

  RolloutItem -->|Extraction Output| Stage1Output["StageOneOutput (struct)"]

  subgraph DB ["Persisent Storage (SQLite)"]
    Stage1Output --> stage1_outputs_table["stage1_outputs (table)"]
    jobs_table["jobs (table)"] -.-> job_kind_memory_stage1["Job kinds: memory_stage1"]
    jobs_table -.-> job_kind_memory_consolidate["Job kinds: memory_consolidate_global"]
  end

  stage1_outputs_table --> materialized_markdown["Materialized rollouts summaries files"]
  materialized_markdown --> global_handbook["MEMORY.md (handbook)"]

  global_handbook -.-> prompt_injection["Injected into developer instructions during prompt construction"]
```

---

# Additional Notes

- The memories subsystem is automatically triggered during session startup, ensuring that the agent's long-term knowledge state remains fresh and relevant.
- The use of dedicated agent models (`gpt-5.4-mini` for Phase 1 and higher capacity models for Phase 2) balances efficiency and quality.
- Memory extensions allow for flexible augmentation of knowledge sources.

---

# References

- See `codex-rs/core/src/memories/mod.rs` and related phase1/phase2 modules for core pipeline logic.
- State runtime memory job management: `codex-rs/state/src/runtime/memories.rs`
- Memory storage and file system materialization: `codex-rs/core/src/memories/storage.rs`
- Memory extensions and prompts: `codex-rs/core/src/memories/prompts.rs`, `codex-rs/core/src/memories/extensions.rs`

---

Sources:  
[codex-rs/core/src/memories/mod.rs:1-50]()  
[codex-rs/core/src/memories/phase1.rs:70-124]()  
[codex-rs/core/src/memories/phase2.rs:49-160]()  
[codex-rs/core/src/memories/storage.rs:1-96]()  
[codex-rs/core/src/memories/prompts.rs:33-132]()  
[codex-rs/core/src/memories/extensions.rs:1-20]()  
[codex-rs/state/src/runtime/memories.rs:22-203]()  
[codex-rs/state/src/runtime/logs.rs:17-66]()  
[codex-rs/state/src/log_db.rs:47-50]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/core/src/tools/code_mode/execute_handler.rs](codex-rs/core/src/tools/code_mode/execute_handler.rs)
- [codex-rs/core/src/tools/code_mode/mod.rs](codex-rs/core/src/tools/code_mode/mod.rs)
- [codex-rs/core/src/tools/code_mode/wait_handler.rs](codex-rs/core/src/tools/code_mode/wait_handler.rs)
- [codex-rs/core/src/tools/context.rs](codex-rs/core/src/tools/context.rs)
- [codex-rs/core/src/tools/context_tests.rs](codex-rs/core/src/tools/context_tests.rs)
- [codex-rs/core/src/tools/events.rs](codex-rs/core/src/tools/events.rs)
- [codex-rs/core/src/tools/handlers/apply_patch.rs](codex-rs/core/src/tools/handlers/apply_patch.rs)
- [codex-rs/core/src/tools/handlers/dynamic.rs](codex-rs/core/src/tools/handlers/dynamic.rs)
- [codex-rs/core/src/tools/handlers/mcp.rs](codex-rs/core/src/tools/handlers/mcp.rs)
- [codex-rs/core/src/tools/handlers/mod.rs](codex-rs/core/src/tools/handlers/mod.rs)
- [codex-rs/core/src/tools/handlers/shell.rs](codex-rs/core/src/tools/handlers/shell.rs)
- [codex-rs/core/src/tools/handlers/shell/shell_command.rs](codex-rs/core/src/tools/handlers/shell/shell_command.rs)
- [codex-rs/core/src/tools/handlers/unified_exec.rs](codex-rs/core/src/tools/handlers/unified_exec.rs)
- [codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs](codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs)
- [codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs](codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs)
- [codex-rs/core/src/tools/handlers/unified_exec_tests.rs](codex-rs/core/src/tools/handlers/unified_exec_tests.rs)
- [codex-rs/core/src/tools/parallel.rs](codex-rs/core/src/tools/parallel.rs)
- [codex-rs/core/src/tools/registry.rs](codex-rs/core/src/tools/registry.rs)
- [codex-rs/core/src/tools/registry_tests.rs](codex-rs/core/src/tools/registry_tests.rs)
- [codex-rs/core/src/tools/router.rs](codex-rs/core/src/tools/router.rs)
- [codex-rs/core/src/tools/router_tests.rs](codex-rs/core/src/tools/router_tests.rs)
- [codex-rs/core/src/tools/spec_plan.rs](codex-rs/core/src/tools/spec_plan.rs)
- [codex-rs/core/src/tools/spec_plan_tests.rs](codex-rs/core/src/tools/spec_plan_tests.rs)
- [codex-rs/core/src/unified_exec/mod.rs](codex-rs/core/src/unified_exec/mod.rs)
- [codex-rs/core/src/unified_exec/mod_tests.rs](codex-rs/core/src/unified_exec/mod_tests.rs)
- [codex-rs/core/src/unified_exec/process_manager.rs](codex-rs/core/src/unified_exec/process_manager.rs)
- [codex-rs/core/src/unified_exec/process_manager_tests.rs](codex-rs/core/src/unified_exec/process_manager_tests.rs)
- [codex-rs/core/tests/suite/code_mode.rs](codex-rs/core/tests/suite/code_mode.rs)
- [codex-rs/core/tests/suite/unified_exec.rs](codex-rs/core/tests/suite/unified_exec.rs)

</details>



The Open Interpreter tool system is a highly modular framework for defining, discovering, and executing capabilities that the AI agent can use to interact with the local or remote environment. It bridges the gap between the LLM's natural language tool calls and actual code execution, handling permissions, sandboxing, and parallel execution.

## Overview

The system is centered around the `ToolRegistry`, which aggregates tools from multiple sources: built-in Rust handlers, Model Context Protocol (MCP) servers, and dynamic skills. When an agent generates a tool call, the `ToolRouter` dispatches the request to the appropriate `ToolHandler`.

### Tool Execution Flow

The following diagram illustrates the lifecycle of a tool call from the LLM's response to the final output returned to the conversation history.

**LLM Tool Call to Execution Pipeline**
```mermaid
graph TD
    LLM["LLM Natural Language Space"] -- "JSON Tool Call" --> Router["ToolRouter"]
    Router -- "Dispatch" --> Registry["ToolRegistry"]
    
    subgraph "Code Entity Space (codex-rs/core)"
        Registry -- "Lookup" --> Handler["ToolHandler Trait"]
        Handler -- "Pre-use Hook" --> Hooks["Hooks Engine"]
        Handler -- "Execute" --> Runtime["Tool Runtime (Shell/MCP/Exec)"]
        Runtime -- "Approval Check" --> Guardian["Guardian / ExecPolicy"]
        Guardian -- "Allowed" --> OS["System/Process Execution"]
    end
    
    OS -- "Result" --> Handler
    Handler -- "Post-use Hook" --> Hooks
    Handler -- "Format" --> LLM
```
Sources: [codex-rs/core/src/tools/router.rs:1-20](), [codex-rs/core/src/tools/registry.rs:1-50]()

## Tool Registry and Dispatch

The `ToolRegistry` is the central authority for all tools available to a session. It is built using the `ToolRegistryBuilder` and configured via `ToolsConfig`. The `ToolRouter` is responsible for receiving tool calls from the model and dispatching them to the correct `CoreToolRuntime` implementation [codex-rs/core/src/tools/router.rs:165-168]().

*   **ToolRegistryBuilder**: Orchestrates the assembly of tool specifications and handlers [codex-rs/core/src/tools/spec_plan.rs:108-112]().
*   **CoreToolRuntime Trait**: Defines the interface for locally executed tools, including `matches_kind`, `waits_for_runtime_cancellation`, `telemetry_tags`, and hook payload generation [codex-rs/core/src/tools/registry.rs:48-145]().
*   **Parallel Execution**: The system supports `parallel tool calls`, allowing the agent to execute multiple independent tools (e.g., reading three files at once) simultaneously [codex-rs/core/src/tools/router.rs:100-104]().

For details, see [Tool Registry and Dispatch](#4.1).

## Shell, Exec, and Apply-Patch Tools

The core of Open Interpreter's power lies in its ability to execute code. This is handled by a suite of specialized execution tools:

*   **UnifiedExec**: Manages interactive processes through the `UnifiedExecProcessManager`. It supports TTY allocation, persistent sessions, and real-time output streaming [codex-rs/core/src/unified_exec/mod.rs:136-145](). The `ExecCommandHandler` handles the `tools.exec_command` tool call, orchestrating the execution via `UnifiedExecProcessManager` [codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs:1-20]().
*   **Shell Tool**: Provides traditional command execution using the user's default shell (Zsh, Bash, PowerShell, etc.) via the `ShellCommandHandler` [codex-rs/core/src/tools/handlers/shell/shell_command.rs:1-20](). The `shell_command_backend_for_features` function determines the appropriate shell backend based on enabled features [codex-rs/core/src/tools/spec_plan.rs:94]().
*   **Apply-Patch**: A high-performance tool for editing files using unified diffs, reducing the need to rewrite entire files. The `ApplyPatchHandler` processes `apply_patch` tool calls, optionally intercepting them from shell commands [codex-rs/core/src/tools/handlers/apply_patch.rs:61-69]().

**Execution System Mapping**
```mermaid
graph LR
    subgraph "Natural Language Tools"
        T1["'shell'"]
        T2["'exec_command'"]
        T3["'apply_patch'"]
        T4["'write_stdin'"]
    end

    subgraph "Rust Code Entities"
        H1["ShellCommandHandler"]
        H2["ExecCommandHandler"]
        H3["ApplyPatchHandler"]
        H4["WriteStdinHandler"]
    end

    subgraph "Runtime Layers"
        R1["ShellRuntimeBackend"]
        R2["UnifiedExecProcessManager"]
        R3["codex_apply_patch::StreamingPatchParser"]
        R4["UnifiedExecProcessManager"]
    end

    T1 --> H1 --> R1
    T2 --> H2 --> R2
    T3 --> H3 --> R3
    T4 --> H4 --> R4
```
Sources: [codex-rs/core/src/tools/handlers/shell.rs:34-35](), [codex-rs/core/src/tools/handlers/unified_exec.rs:23-25](), [codex-rs/core/src/tools/handlers/apply_patch.rs:61-69](), [codex-rs/core/src/unified_exec/mod.rs:136-145]()

For details, see [Shell, Exec, and Apply-Patch Tools](#4.2).

## MCP Tool Integration

Open Interpreter acts as an **MCP Client**, allowing it to connect to any server implementing the Model Context Protocol.

*   **Discovery**: MCP tools are discovered and converted into standard tool specifications using `mcp_tool_to_responses_api_tool` [codex-rs/core/src/tools/handlers/mcp.rs:1-20]().
*   **Namespacing**: To avoid collisions, MCP tools are typically namespaced (e.g., `mcp__server_name__tool_name`) [codex-rs/core/src/tools/spec_plan.rs:152-154]().
*   **Resources**: In addition to tools, the system supports MCP Resources for reading structured data from external servers, handled by `ListMcpResourceTemplatesHandler`, `ListMcpResourcesHandler`, and `ReadMcpResourceHandler` [codex-rs/core/src/tools/handlers/mcp_resource.rs:1-20]().

For details, see [MCP Tool Integration](#4.3).

## Skills, Plugins, and Hooks

The system is extensible beyond hard-coded Rust handlers:

*   **Skills**: Reusable snippets of logic (often Python or Shell) discovered in the `SKILL.md` or dedicated directories.
*   **Plugin Manager**: Allows users to install third-party toolsets from a marketplace, managing trust and permissions.
*   **Hooks Engine**: Provides `PreToolUse` and `PostToolUse` events, enabling features like automatic logging, syntax checking, or implicit skill invocation. The `CoreToolRuntime` trait defines methods for generating `PreToolUsePayload` and `PostToolUsePayload` [codex-rs/core/src/tools/registry.rs:103-139]().

For details, see [Skills, Plugins, and Hooks](#4.4).

## Summary Table of Tool Handlers

| Handler Name | Purpose | File Pointer |
| :--- | :--- | :--- |
| `ExecCommandHandler` | Interactive PTY processes | [codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs:1-20]() |
| `ShellCommandHandler` | Standard shell execution | [codex-rs/core/src/tools/handlers/shell/shell_command.rs:1-20]() |
| `ApplyPatchHandler` | Efficient file editing | [codex-rs/core/src/tools/handlers/apply_patch.rs:61-69]() |
| `McpHandler` | External MCP server tools | [codex-rs/core/src/tools/handlers/mcp.rs:1-20]() |
| `SpawnAgentHandler` | Multi-agent orchestration (V1) | [codex-rs/core/src/tools/handlers/multi_agents/spawn.rs:1-20]() |
| `SpawnAgentHandlerV2` | Multi-agent orchestration (V2) | [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:1-20]() |
| `WriteStdinHandler` | Write input to a running process | [codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs:1-20]()
| `DynamicToolHandler` | Handles dynamically registered tools | [codex-rs/core/src/tools/handlers/dynamic.rs:1-20]()

Sources: [codex-rs/core/src/tools/spec_plan.rs:8-56]()

---

# Page: Tool Registry and Dispatch

# Tool Registry and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/core/src/context/recommended_plugins_instructions.rs](codex-rs/core/src/context/recommended_plugins_instructions.rs)
- [codex-rs/core/src/tools/code_mode/execute_handler.rs](codex-rs/core/src/tools/code_mode/execute_handler.rs)
- [codex-rs/core/src/tools/code_mode/mod.rs](codex-rs/core/src/tools/code_mode/mod.rs)
- [codex-rs/core/src/tools/code_mode/wait_handler.rs](codex-rs/core/src/tools/code_mode/wait_handler.rs)
- [codex-rs/core/src/tools/handlers/dynamic.rs](codex-rs/core/src/tools/handlers/dynamic.rs)
- [codex-rs/core/src/tools/handlers/mcp.rs](codex-rs/core/src/tools/handlers/mcp.rs)
- [codex-rs/core/src/tools/handlers/mod.rs](codex-rs/core/src/tools/handlers/mod.rs)
- [codex-rs/core/src/tools/handlers/request_plugin_install.rs](codex-rs/core/src/tools/handlers/request_plugin_install.rs)
- [codex-rs/core/src/tools/handlers/request_plugin_install_spec.rs](codex-rs/core/src/tools/handlers/request_plugin_install_spec.rs)
- [codex-rs/core/src/tools/handlers/request_plugin_install_tests.rs](codex-rs/core/src/tools/handlers/request_plugin_install_tests.rs)
- [codex-rs/core/src/tools/handlers/tool_search.rs](codex-rs/core/src/tools/handlers/tool_search.rs)
- [codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs](codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs)
- [codex-rs/core/src/tools/parallel.rs](codex-rs/core/src/tools/parallel.rs)
- [codex-rs/core/src/tools/registry.rs](codex-rs/core/src/tools/registry.rs)
- [codex-rs/core/src/tools/registry_tests.rs](codex-rs/core/src/tools/registry_tests.rs)
- [codex-rs/core/src/tools/router.rs](codex-rs/core/src/tools/router.rs)
- [codex-rs/core/src/tools/router_tests.rs](codex-rs/core/src/tools/router_tests.rs)
- [codex-rs/core/src/tools/spec_plan.rs](codex-rs/core/src/tools/spec_plan.rs)
- [codex-rs/core/src/tools/spec_plan_tests.rs](codex-rs/core/src/tools/spec_plan_tests.rs)
- [codex-rs/core/tests/common/test_codex.rs](codex-rs/core/tests/common/test_codex.rs)
- [codex-rs/core/tests/suite/agents_md.rs](codex-rs/core/tests/suite/agents_md.rs)
- [codex-rs/core/tests/suite/apply_patch_cli.rs](codex-rs/core/tests/suite/apply_patch_cli.rs)
- [codex-rs/core/tests/suite/code_mode.rs](codex-rs/core/tests/suite/code_mode.rs)
- [codex-rs/core/tests/suite/mod.rs](codex-rs/core/tests/suite/mod.rs)
- [codex-rs/core/tests/suite/remote_env.rs](codex-rs/core/tests/suite/remote_env.rs)
- [codex-rs/core/tests/suite/request_plugin_install.rs](codex-rs/core/tests/suite/request_plugin_install.rs)
- [codex-rs/core/tests/suite/shell_serialization.rs](codex-rs/core/tests/suite/shell_serialization.rs)
- [codex-rs/core/tests/suite/skills.rs](codex-rs/core/tests/suite/skills.rs)
- [codex-rs/core/tests/suite/tool_harness.rs](codex-rs/core/tests/suite/tool_harness.rs)
- [codex-rs/core/tests/suite/tools.rs](codex-rs/core/tests/suite/tools.rs)
- [codex-rs/tools/Cargo.toml](codex-rs/tools/Cargo.toml)
- [codex-rs/tools/README.md](codex-rs/tools/README.md)
- [codex-rs/tools/src/lib.rs](codex-rs/tools/src/lib.rs)
- [codex-rs/tools/src/request_plugin_install.rs](codex-rs/tools/src/request_plugin_install.rs)
- [codex-rs/tools/src/request_plugin_install_tests.rs](codex-rs/tools/src/request_plugin_install_tests.rs)
- [codex-rs/tools/src/tool_discovery.rs](codex-rs/tools/src/tool_discovery.rs)
- [codex-rs/tools/src/tool_discovery_tests.rs](codex-rs/tools/src/tool_discovery_tests.rs)

</details>



The Tool Registry and Dispatch system is responsible for discovering, configuring, and executing the various capabilities available to an agent. It bridges the gap between high-level model requests and low-level system execution by managing tool specifications, routing calls to the appropriate handlers, and managing the lifecycle of tool execution within a conversation turn.

## Tool Configuration and Discovery

The toolset available to an agent is dynamically determined based on the current `ModelInfo`, enabled `Features`, and the `ToolsConfig`.

### ToolRegistryBuilder and ToolsConfig
The `ToolRegistryBuilder` is the primary entry point for assembling the toolset. It consumes a `ToolsConfig` struct, which defines the operational constraints such as the current working directory, sandbox policies, and web search modes [codex-rs/core/src/tools/spec_plan.rs:166-168]().

Key components in the configuration phase:
- **`ToolsConfig`**: Holds parameters like `shell_type`, `sandbox_policy`, and `available_models` [codex-tools/src/tool_config.rs:27-40]().
- **`build_tool_router`**: The central function that instantiates handlers for built-in tools (e.g., `ApplyPatchHandler`, `McpHandler`, `ExecCommandHandler`) and integrates dynamic tools from external sources [codex-rs/core/src/tools/spec_plan.rs:164-168](). This function returns a `ToolRouter` instance.

### Discoverable and MCP Tools
Open Interpreter supports the Model Context Protocol (MCP) and dynamic tool discovery.
- **MCP Tools**: Tools provided by external MCP servers are mapped into the registry using `McpHandler` [codex-rs/core/src/tools/spec_plan.rs:23]().
- **Dynamic Tools**: Tools defined dynamically via `DynamicToolSpec` are handled by `DynamicToolHandler` [codex-rs/core/src/tools/spec_plan.rs:12]().
- **Deferred Loading**: To optimize prompt size, some tools can be marked with `defer_loading`, meaning their full schema is only provided when specifically requested or needed [codex-rs/core/tests/suite/tool_harness.rs:100-102]().

**Sources:** [codex-rs/core/src/tools/spec_plan.rs:164-168](), [codex-tools/src/tool_config.rs:27-40](), [codex-rs/core/src/tools/spec_plan.rs:23](), [codex-rs/core/src/tools/spec_plan.rs:12](), [codex-rs/core/tests/suite/tool_harness.rs:100-102]()

---

## Tool Execution Framework

The execution of a tool is abstracted through the `CoreToolRuntime` trait and managed by the `ToolRouter`.

### The CoreToolRuntime Trait
Every tool implementation must implement the `CoreToolRuntime` trait [codex-rs/core/src/tools/registry.rs:48-145](). This trait extends `ToolExecutor` and defines how a tool matches a payload, whether it requires user approval (is mutating), and how it produces output. It also provides hooks for pre/post-processing and telemetry.

```rust
pub(crate) trait CoreToolRuntime: ToolExecutor<ToolInvocation> {
    fn matches_kind(&self, payload: &ToolPayload) -> bool;
    fn waits_for_runtime_cancellation(&self) -> bool;
    fn telemetry_tags<'a>(&'a self, _invocation: &'a ToolInvocation) -> BoxFuture<'a, ToolTelemetryTags>;
    fn post_tool_use_payload(&self, invocation: &ToolInvocation, result: &dyn ToolOutput) -> Option<PostToolUsePayload>;
    fn pre_tool_use_payload(&self, invocation: &ToolInvocation) -> Option<PreToolUsePayload>;
    fn with_updated_hook_input(
        &self,
        invocation: ToolInvocation,
        updated_input: Value,
    ) -> Result<ToolInvocation, FunctionCallError>;
    fn create_diff_consumer(&self) -> Option<Box<dyn ToolArgumentDiffConsumer>>;
}
```
[codex-rs/core/src/tools/registry.rs:48-145]()

### ToolRouter and Dispatch
The `ToolRouter` receives tool calls from the `ModelClient` and dispatches them to the registered handlers [codex-rs/core/src/tools/router.rs:113-160](). It handles:
1. **Parallel Tool Calls**: If the model issues multiple tool calls in a single turn, the router can execute them concurrently using `ParallelToolCallManager` [codex-rs/core/src/tools/parallel.rs:10-25](). The `tool_supports_parallel` method checks if a tool can be run in parallel [codex-rs/core/src/tools/router.rs:100-104]().
2. **Context Management**: It provides a `ToolInvocation` object to handlers, containing the `Session`, `TurnContext`, and `ToolPayload` [codex-rs/core/src/tools/context.rs:18-30]().

### Natural Language to Code Entity Mapping (Dispatch Flow)
This diagram illustrates how a model's natural language intent (e.g., "run ls") is transformed into a specific code execution via the Registry and Router.

**Tool Dispatch Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Output: 'call shell_command(command=\"ls\")'"]
    end

    subgraph "Registry Space (codex-rs/core/src/tools/spec_plan.rs)"
        B["ToolRegistryBuilder"]
        C["ToolsConfig"]
        D["build_tool_router()"]
    end

    subgraph "Code Entity Space (codex-rs/core/src/tools/router.rs)"
        E["ToolRouter::dispatch_tool_call_with_terminal_outcome()"]
        F["ToolInvocation"]
        G["ShellCommandHandler"]
        H["ExecCommandHandler"]
    end

    A --> E
    C -->|configures| B
    B -->|builds| D
    D -->|returns| E
    E -->|creates| F
    F -->|dispatches to| G
    F -->|dispatches to| H
```
**Sources:** [codex-rs/core/src/tools/spec_plan.rs:164-168](), [codex-rs/core/src/tools/router.rs:113-160](), [codex-rs/core/src/tools/context.rs:18-30](), [codex-rs/core/src/tools/parallel.rs:10-25](), [codex-rs/core/src/tools/router.rs:100-104]()

---

## Unified Execution (UnifiedExec)

The `ExecCommandHandler` (part of `unified_exec`) is a specialized handler for interactive process execution. Unlike standard shell tools, it manages persistent PTY sessions and allows for interactive `stdin` writes.

### Process Management
- **`UnifiedExecProcessManager`**: Manages the lifecycle of interactive processes, including allocation of process IDs and output buffering [codex-rs/core/src/tools/handlers/unified_exec/mod.rs:101-110]().
- **`UnifiedExecProcess`**: Wraps the underlying PTY/process, handling streaming output and exit codes [codex-rs/core/src/tools/handlers/unified_exec/mod.rs:89-104]().

### Execution Flow (UnifiedExec)
The flow bridges the model's request to the system's process management.

**UnifiedExec Logic Flow**
```mermaid
graph LR
    subgraph "Code Entity Space (codex-rs/core/src/tools/handlers/unified_exec.rs)"
        A["ExecCommandHandler::handle()"]
        B["ExecCommandOptions"]
    end

    subgraph "Runtime Space (codex-rs/core/src/tools/handlers/unified_exec/mod.rs)"
        C["UnifiedExecProcessManager::allocate_process_id()"]
        D["ExecCommandRequest"]
        E["UnifiedExecProcess::spawn()"]
    end

    subgraph "System Space"
        F["OS PTY / Shell"]
    end

    A -->|parses| B
    A -->|calls| C
    B -->|mapped to| D
    C -->|generates| D
    D -->|triggers| E
    E -->|executes| F
```
**Sources:** [codex-rs/core/src/tools/handlers/unified_exec/mod.rs:101-110](), [codex-rs/core/src/tools/handlers/unified_exec/mod.rs:89-104]()

---

## Tool Context and Events System

Execution is monitored and reported through an event-driven system.

### ToolArgumentDiffConsumer and Events
The `ToolArgumentDiffConsumer` trait allows for consuming streamed argument diffs for a tool call and emitting protocol events derived from partial tool input [codex-rs/core/src/tools/registry.rs:147-157](). This is particularly useful for tools like `apply_patch` where a large patch might be streamed, allowing the UI to show partial progress before the tool call is finalized.

- **`consume_diff`**: Consumes the next argument diff and optionally returns an `EventMsg` [codex-rs/core/src/tools/registry.rs:150-152]().
- **`finish`**: Called when argument diffs are complete, allowing for final event emission [codex-rs/core/src/tools/registry.rs:154-156]().

### Tool Dispatch Trace
The `ToolDispatchTrace` struct captures information about a tool dispatch, including the `tool_name`, `call_id`, and `payload` [codex-rs/core/src/tools/registry.rs:25](). This trace is used for logging and debugging the tool execution flow.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `ToolRouter` | Orchestrates tool selection and execution | [codex-rs/core/src/tools/router.rs:35]() |
| `build_tool_router` | Assembles the toolset from config | [codex-rs/core/src/tools/spec_plan.rs:164]() |
| `ExecCommandHandler` | Handles interactive shell/PTY commands | [codex-rs/core/src/tools/handlers/unified_exec/mod.rs:95]() |
| `ToolInvocation` | Encapsulates a single tool call request | [codex-rs/core/src/tools/context.rs:18]() |
| `CoreToolRuntime` | Trait for locally executed tools | [codex-rs/core/src/tools/registry.rs:48]() |
| `ToolArgumentDiffConsumer` | Consumes streamed argument diffs | [codex-rs/core/src/tools/registry.rs:147]() |
| `ToolDispatchTrace` | Captures tool dispatch information | [codex-rs/core/src/tools/registry.rs:25]() |

**Sources:** [codex-rs/core/src/tools/registry.rs:147-157](), [codex-rs/core/src/tools/registry.rs:150-152](), [codex-rs/core/src/tools/registry.rs:154-156](), [codex-rs/core/src/tools/registry.rs:25]()

---

# Page: Shell, Exec, and Apply-Patch Tools

# Shell, Exec, and Apply-Patch Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/apply-patch/src/invocation.rs](codex-rs/apply-patch/src/invocation.rs)
- [codex-rs/apply-patch/src/lib.rs](codex-rs/apply-patch/src/lib.rs)
- [codex-rs/apply-patch/src/parser.rs](codex-rs/apply-patch/src/parser.rs)
- [codex-rs/apply-patch/src/streaming_parser.rs](codex-rs/apply-patch/src/streaming_parser.rs)
- [codex-rs/apply-patch/tests/fixtures/scenarios/020_whitespace_padded_patch_marker_lines/expected/file.txt](codex-rs/apply-patch/tests/fixtures/scenarios/020_whitespace_padded_patch_marker_lines/expected/file.txt)
- [codex-rs/apply-patch/tests/fixtures/scenarios/020_whitespace_padded_patch_marker_lines/input/file.txt](codex-rs/apply-patch/tests/fixtures/scenarios/020_whitespace_padded_patch_marker_lines/input/file.txt)
- [codex-rs/apply-patch/tests/fixtures/scenarios/020_whitespace_padded_patch_marker_lines/patch.txt](codex-rs/apply-patch/tests/fixtures/scenarios/020_whitespace_padded_patch_marker_lines/patch.txt)
- [codex-rs/arg0/Cargo.toml](codex-rs/arg0/Cargo.toml)
- [codex-rs/arg0/src/lib.rs](codex-rs/arg0/src/lib.rs)
- [codex-rs/core/src/apply_patch.rs](codex-rs/core/src/apply_patch.rs)
- [codex-rs/core/src/exec.rs](codex-rs/core/src/exec.rs)
- [codex-rs/core/src/exec_env.rs](codex-rs/core/src/exec_env.rs)
- [codex-rs/core/src/exec_env_tests.rs](codex-rs/core/src/exec_env_tests.rs)
- [codex-rs/core/src/safety.rs](codex-rs/core/src/safety.rs)
- [codex-rs/core/src/sandboxing/mod.rs](codex-rs/core/src/sandboxing/mod.rs)
- [codex-rs/core/src/tasks/user_shell.rs](codex-rs/core/src/tasks/user_shell.rs)
- [codex-rs/core/src/tools/context.rs](codex-rs/core/src/tools/context.rs)
- [codex-rs/core/src/tools/context_tests.rs](codex-rs/core/src/tools/context_tests.rs)
- [codex-rs/core/src/tools/events.rs](codex-rs/core/src/tools/events.rs)
- [codex-rs/core/src/tools/handlers/apply_patch.rs](codex-rs/core/src/tools/handlers/apply_patch.rs)
- [codex-rs/core/src/tools/handlers/apply_patch_spec.rs](codex-rs/core/src/tools/handlers/apply_patch_spec.rs)
- [codex-rs/core/src/tools/handlers/apply_patch_spec_tests.rs](codex-rs/core/src/tools/handlers/apply_patch_spec_tests.rs)
- [codex-rs/core/src/tools/handlers/apply_patch_tests.rs](codex-rs/core/src/tools/handlers/apply_patch_tests.rs)
- [codex-rs/core/src/tools/handlers/shell.rs](codex-rs/core/src/tools/handlers/shell.rs)
- [codex-rs/core/src/tools/handlers/shell/shell_command.rs](codex-rs/core/src/tools/handlers/shell/shell_command.rs)
- [codex-rs/core/src/tools/handlers/shell_tests.rs](codex-rs/core/src/tools/handlers/shell_tests.rs)
- [codex-rs/core/src/tools/handlers/unified_exec.rs](codex-rs/core/src/tools/handlers/unified_exec.rs)
- [codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs](codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs)
- [codex-rs/core/src/tools/handlers/unified_exec_tests.rs](codex-rs/core/src/tools/handlers/unified_exec_tests.rs)
- [codex-rs/core/src/tools/orchestrator.rs](codex-rs/core/src/tools/orchestrator.rs)
- [codex-rs/core/src/tools/runtimes/apply_patch.rs](codex-rs/core/src/tools/runtimes/apply_patch.rs)
- [codex-rs/core/src/tools/runtimes/apply_patch_tests.rs](codex-rs/core/src/tools/runtimes/apply_patch_tests.rs)
- [codex-rs/core/src/tools/runtimes/mod.rs](codex-rs/core/src/tools/runtimes/mod.rs)
- [codex-rs/core/src/tools/runtimes/mod_tests.rs](codex-rs/core/src/tools/runtimes/mod_tests.rs)
- [codex-rs/core/src/tools/runtimes/shell.rs](codex-rs/core/src/tools/runtimes/shell.rs)
- [codex-rs/core/src/tools/runtimes/shell/unix_escalation.rs](codex-rs/core/src/tools/runtimes/shell/unix_escalation.rs)
- [codex-rs/core/src/tools/runtimes/shell/unix_escalation_tests.rs](codex-rs/core/src/tools/runtimes/shell/unix_escalation_tests.rs)
- [codex-rs/core/src/tools/runtimes/unified_exec.rs](codex-rs/core/src/tools/runtimes/unified_exec.rs)
- [codex-rs/core/src/tools/sandboxing.rs](codex-rs/core/src/tools/sandboxing.rs)
- [codex-rs/core/src/tools/sandboxing_tests.rs](codex-rs/core/src/tools/sandboxing_tests.rs)
- [codex-rs/core/src/unified_exec/mod.rs](codex-rs/core/src/unified_exec/mod.rs)
- [codex-rs/core/src/unified_exec/mod_tests.rs](codex-rs/core/src/unified_exec/mod_tests.rs)
- [codex-rs/core/src/unified_exec/process_manager.rs](codex-rs/core/src/unified_exec/process_manager.rs)
- [codex-rs/core/src/unified_exec/process_manager_tests.rs](codex-rs/core/src/unified_exec/process_manager_tests.rs)
- [codex-rs/core/tests/common/zsh_fork.rs](codex-rs/core/tests/common/zsh_fork.rs)
- [codex-rs/core/tests/suite/shell_command.rs](codex-rs/core/tests/suite/shell_command.rs)
- [codex-rs/core/tests/suite/skill_approval.rs](codex-rs/core/tests/suite/skill_approval.rs)
- [codex-rs/core/tests/suite/unified_exec.rs](codex-rs/core/tests/suite/unified_exec.rs)
- [codex-rs/exec-server-protocol/Cargo.toml](codex-rs/exec-server-protocol/Cargo.toml)
- [codex-rs/exec-server-protocol/src/rpc.rs](codex-rs/exec-server-protocol/src/rpc.rs)
- [codex-rs/exec-server/Cargo.toml](codex-rs/exec-server/Cargo.toml)
- [codex-rs/exec-server/README.md](codex-rs/exec-server/README.md)
- [codex-rs/exec-server/src/client.rs](codex-rs/exec-server/src/client.rs)
- [codex-rs/exec-server/src/client/rpc_http_client.rs](codex-rs/exec-server/src/client/rpc_http_client.rs)
- [codex-rs/exec-server/src/client_recovery.rs](codex-rs/exec-server/src/client_recovery.rs)
- [codex-rs/exec-server/src/client_recovery_tests.rs](codex-rs/exec-server/src/client_recovery_tests.rs)
- [codex-rs/exec-server/src/environment.rs](codex-rs/exec-server/src/environment.rs)
- [codex-rs/exec-server/src/fs_helper.rs](codex-rs/exec-server/src/fs_helper.rs)
- [codex-rs/exec-server/src/fs_sandbox.rs](codex-rs/exec-server/src/fs_sandbox.rs)
- [codex-rs/exec-server/src/lib.rs](codex-rs/exec-server/src/lib.rs)
- [codex-rs/exec-server/src/local_file_system.rs](codex-rs/exec-server/src/local_file_system.rs)
- [codex-rs/exec-server/src/local_process.rs](codex-rs/exec-server/src/local_process.rs)
- [codex-rs/exec-server/src/process.rs](codex-rs/exec-server/src/process.rs)
- [codex-rs/exec-server/src/process_sandbox.rs](codex-rs/exec-server/src/process_sandbox.rs)
- [codex-rs/exec-server/src/remote.rs](codex-rs/exec-server/src/remote.rs)
- [codex-rs/exec-server/src/remote_file_system.rs](codex-rs/exec-server/src/remote_file_system.rs)
- [codex-rs/exec-server/src/remote_process.rs](codex-rs/exec-server/src/remote_process.rs)
- [codex-rs/exec-server/src/resolved_capability.rs](codex-rs/exec-server/src/resolved_capability.rs)
- [codex-rs/exec-server/src/rpc.rs](codex-rs/exec-server/src/rpc.rs)
- [codex-rs/exec-server/src/sandboxed_file_system.rs](codex-rs/exec-server/src/sandboxed_file_system.rs)
- [codex-rs/exec-server/src/server/file_system_handler.rs](codex-rs/exec-server/src/server/file_system_handler.rs)
- [codex-rs/exec-server/src/server/handler.rs](codex-rs/exec-server/src/server/handler.rs)
- [codex-rs/exec-server/src/server/handler/tests.rs](codex-rs/exec-server/src/server/handler/tests.rs)
- [codex-rs/exec-server/src/server/process_handler.rs](codex-rs/exec-server/src/server/process_handler.rs)
- [codex-rs/exec-server/src/server/processor.rs](codex-rs/exec-server/src/server/processor.rs)
- [codex-rs/exec-server/src/server/registry.rs](codex-rs/exec-server/src/server/registry.rs)
- [codex-rs/exec-server/src/server/session_registry.rs](codex-rs/exec-server/src/server/session_registry.rs)
- [codex-rs/exec-server/tests/exec_process.rs](codex-rs/exec-server/tests/exec_process.rs)
- [codex-rs/exec-server/tests/file_system/shared.rs](codex-rs/exec-server/tests/file_system/shared.rs)
- [codex-rs/exec-server/tests/file_system_unix.rs](codex-rs/exec-server/tests/file_system_unix.rs)
- [codex-rs/exec-server/tests/process.rs](codex-rs/exec-server/tests/process.rs)
- [codex-rs/exec-server/tests/relay.rs](codex-rs/exec-server/tests/relay.rs)
- [codex-rs/file-system/src/lib.rs](codex-rs/file-system/src/lib.rs)

</details>



This page covers the core execution capabilities of Open Interpreter, including the interactive shell environment, the unified process manager for long-running tasks, and specialized tools for safe file modification via patching.

## Shell Tool Handlers

Open Interpreter provides several mechanisms for executing shell commands, ranging from simple "fire-and-forget" executions to complex, state-aware shell integrations.

### ShellHandler and ShellCommandHandler
The `ShellCommandHandler` [codex-rs/core/src/tools/handlers/shell.rs:34-34]() is the primary interface for standard shell tool calls. It transforms model arguments into `ExecParams` [codex-rs/core/src/exec.rs:92-105]() which include environment variables, working directory resolution, and sandbox permissions.

The `run_exec_like` function [codex-rs/core/src/tools/handlers/shell.rs:63-63]() orchestrates the execution flow:
1.  **Permission Resolution**: Applies granted turn permissions and validates additional requested permissions [codex-rs/core/src/tools/handlers/shell.rs:91-120]().
2.  **Patch Interception**: Checks if the command is actually a patch application before proceeding to full shell execution [codex-rs/core/src/tools/handlers/shell.rs:142-156]().
3.  **Approval Flow**: Creates an `ExecApprovalRequest` to verify the command against the current policy [codex-rs/core/src/tools/handlers/shell.rs:171-183]().

### Shell Abstraction
The `Shell` struct abstracts platform-specific shell behaviors (Zsh, Bash, PowerShell, Cmd). It handles the derivation of execution arguments, such as appending `-lc` for login shells or `/c` for Windows Cmd.

**Sources:** [codex-rs/core/src/tools/handlers/shell.rs](), [codex-rs/core/src/exec.rs](), [codex-rs/core/src/tasks/user_shell.rs]()

---

## UnifiedExec: Interactive Process Management

The `UnifiedExec` subsystem manages long-running, interactive processes that require streaming output and potential user input (STDIN).

### UnifiedExecProcessManager
The `UnifiedExecProcessManager` [codex-rs/core/src/unified_exec/mod.rs:136-139]() orchestrates the lifecycle of interactive processes. It maintains a `ProcessStore` [codex-rs/core/src/unified_exec/mod.rs:124-127]() of active sessions, allowing the model to interact with a terminal over multiple turns.

Key features include:
*   **Output Buffering**: Uses a `HeadTailBuffer` [codex-rs/core/src/unified_exec/process_manager.rs:54-54]() to retain the beginning and end of massive outputs while preventing OOM.
*   **Yielding**: Processes can "yield" after a specified timeout, returning current output to the model while remaining alive in the background. Yield times are clamped between 250ms and 30s [codex-rs/core/src/unified_exec/mod.rs:170-177]().
*   **Interactive Input**: Supports `WriteStdinRequest` [codex-rs/core/src/unified_exec/mod.rs:115-121]() to send characters to a running process via the `WriteStdinHandler` [codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs]().

### UnifiedExec Data Flow
The following diagram illustrates how a natural language request for a terminal command becomes a managed `UnifiedExecProcess`.

**NL to Code Entity Space: UnifiedExec Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Run a dev server and wait for logs'"]
    end

    subgraph "Core Agent Space"
        Handler["ExecCommandHandler"]
        Manager["UnifiedExecProcessManager"]
        Store["ProcessStore"]
        Runtime["UnifiedExecRuntime"]
    end

    subgraph "Process Space"
        PTY["UnifiedExecProcess (PTY)"]
        Buffer["OutputBuffer (HeadTailBuffer)"]
    end

    User -->|Tool Call| Handler
    Handler -->|UnifiedExecRequest| Runtime
    Runtime -->|spawn| Manager
    Manager -->|register| Store
    Manager -->|spawn_child_async| PTY
    PTY -->|stream| Buffer
    Handler -->|poll output| Manager
    Manager -->|read| Buffer
```
**Sources:** [codex-rs/core/src/unified_exec/mod.rs](), [codex-rs/core/src/unified_exec/process_manager.rs](), [codex-rs/core/src/tools/handlers/unified_exec.rs](), [codex-rs/core/src/tools/runtimes/unified_exec.rs]()

---

## Apply-Patch Tool and Parser

The `apply_patch` tool is a specialized high-reliability tool for modifying files. Instead of rewriting entire files, the agent generates "hunks" that are parsed and applied to the local or remote filesystem.

### Implementation Details
*   **Streaming Parser**: The `StreamingPatchParser` [codex-rs/core/src/tools/handlers/apply_patch.rs:73-73]() processes incoming diffs.
*   **Interception**: The `intercept_apply_patch` function [codex-rs/core/src/tools/handlers/apply_patch.rs:142-156]() detects if a shell command is attempting to use a patch tool and redirects it to the internal patch engine.
*   **Event Emission**: If `ApplyPatchStreamingEvents` is enabled [codex-rs/core/src/tools/handlers/apply_patch.rs:88-89](), it emits `PatchApplyUpdated` events to provide real-time feedback in the UI [codex-rs/core/src/tools/handlers/apply_patch.rs:94-94]().

**Sources:** [codex-rs/core/src/tools/handlers/apply_patch.rs](), [codex-rs/core/src/apply_patch.rs]()

---

## Shell Escalation (unix_escalation)

On Unix-like systems, Open Interpreter supports "Zsh Fork" escalation to provide a more seamless terminal experience.

### Escalation Mechanism
When the `ShellZshFork` feature is enabled [codex-rs/core/src/tools/runtimes/shell/unix_escalation.rs:116-117](), the system can use `codex_shell_escalation::EscalateServer`. This allows for:
1.  **Environment Snapshotting**: Restoring shell state in sub-processes [codex-rs/core/src/tools/runtimes/shell/unix_escalation.rs:81-82]().
2.  **Permission Escalation**: Handling policy decisions via `EscalationPolicy` [codex-rs/core/src/tools/runtimes/shell/unix_escalation.rs:58-58]().

The `try_run_zsh_fork` function [codex-rs/core/src/tools/runtimes/shell/unix_escalation.rs:106-106]() orchestrates the transformation of a `ShellRequest` into a `PreparedUnifiedExecZshFork`.

**Sources:** [codex-rs/core/src/tools/runtimes/shell/unix_escalation.rs]()

---

## Exec-Server for Remote Execution

The `exec-server` crate provides a standalone RPC-based server for executing commands, typically used when Open Interpreter is running in a split architecture.

### Architecture
The server implements a JSON-RPC 2.0 protocol to manage:
*   **Process Creation**: Via `ExecParams` [codex-rs/exec-server/src/lib.rs:102-102]().
*   **Filesystem Operations**: `ExecutorFileSystem` trait provides an abstraction for `read_file`, `write_file`, and `remove` [codex-rs/exec-server/src/lib.rs:49-49]().
*   **Session Persistence**: Supports resuming sessions via `resume_session_id` [codex-rs/exec-server/src/client.rs:122-122]().

**NL to Code Entity Space: Exec-Server Remote Flow**
```mermaid
graph LR
    subgraph "Local Core"
        Client["ExecServerClient"]
        Session["exec_server::client::Session"]
    end

    subgraph "Remote exec-server"
        Processor["server::Processor"]
        Handler["server::Handler"]
        LocalProc["LocalProcess"]
    end

    Client -->|JSON-RPC| Processor
    Processor -->|Dispatch| Handler
    Handler -->|EXEC_METHOD| LocalProc
    LocalProc -->|ExecExitedNotification| Handler
    Handler -->|Response| Processor
    Processor -->|JSON-RPC| Client
```

### Key Components
| Component | Responsibility |
| :--- | :--- |
| `ExecServerClient` | Main client entry point for communicating with a remote server [codex-rs/exec-server/src/client.rs:186-186](). |
| `LocalProcess` | Wraps `tokio::process::Child` with async I/O handling [codex-rs/exec-server/src/local_process.rs](). |
| `OrderedSessionEvents` | Ensures process output and exit events are delivered to the client in the correct order [codex-rs/exec-server/src/client.rs:168-177](). |

**Sources:** [codex-rs/exec-server/src/lib.rs](), [codex-rs/exec-server/src/client.rs](), [codex-rs/exec-server/src/local_process.rs]()

---

# Page: MCP Tool Integration

# MCP Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/cli/src/mcp_cmd.rs](codex-rs/cli/src/mcp_cmd.rs)
- [codex-rs/cli/tests/mcp_add_remove.rs](codex-rs/cli/tests/mcp_add_remove.rs)
- [codex-rs/cli/tests/mcp_list.rs](codex-rs/cli/tests/mcp_list.rs)
- [codex-rs/codex-mcp/src/codex_apps.rs](codex-rs/codex-mcp/src/codex_apps.rs)
- [codex-rs/codex-mcp/src/connection_manager.rs](codex-rs/codex-mcp/src/connection_manager.rs)
- [codex-rs/codex-mcp/src/connection_manager_tests.rs](codex-rs/codex-mcp/src/connection_manager_tests.rs)
- [codex-rs/codex-mcp/src/lib.rs](codex-rs/codex-mcp/src/lib.rs)
- [codex-rs/codex-mcp/src/mcp/mod.rs](codex-rs/codex-mcp/src/mcp/mod.rs)
- [codex-rs/codex-mcp/src/mcp/mod_tests.rs](codex-rs/codex-mcp/src/mcp/mod_tests.rs)
- [codex-rs/codex-mcp/src/rmcp_client.rs](codex-rs/codex-mcp/src/rmcp_client.rs)
- [codex-rs/codex-mcp/src/tools.rs](codex-rs/codex-mcp/src/tools.rs)
- [codex-rs/core/src/connectors.rs](codex-rs/core/src/connectors.rs)
- [codex-rs/core/src/connectors_tests.rs](codex-rs/core/src/connectors_tests.rs)
- [codex-rs/core/src/mcp_tool_call.rs](codex-rs/core/src/mcp_tool_call.rs)
- [codex-rs/core/src/mcp_tool_call_tests.rs](codex-rs/core/src/mcp_tool_call_tests.rs)
- [codex-rs/core/src/mcp_tool_exposure.rs](codex-rs/core/src/mcp_tool_exposure.rs)
- [codex-rs/core/src/mcp_tool_exposure_test.rs](codex-rs/core/src/mcp_tool_exposure_test.rs)
- [codex-rs/core/src/plugins/discoverable.rs](codex-rs/core/src/plugins/discoverable.rs)
- [codex-rs/core/src/plugins/discoverable_tests.rs](codex-rs/core/src/plugins/discoverable_tests.rs)
- [codex-rs/core/src/session/mcp.rs](codex-rs/core/src/session/mcp.rs)
- [codex-rs/mcp-server/src/codex_tool_config.rs](codex-rs/mcp-server/src/codex_tool_config.rs)
- [codex-rs/mcp-server/src/lib.rs](codex-rs/mcp-server/src/lib.rs)
- [codex-rs/mcp-server/src/message_processor.rs](codex-rs/mcp-server/src/message_processor.rs)
- [codex-rs/mcp-server/src/outgoing_message.rs](codex-rs/mcp-server/src/outgoing_message.rs)
- [codex-rs/mcp-server/tests/common/mcp_process.rs](codex-rs/mcp-server/tests/common/mcp_process.rs)
- [codex-rs/mcp-server/tests/suite/mod.rs](codex-rs/mcp-server/tests/suite/mod.rs)
- [codex-rs/rmcp-client/Cargo.toml](codex-rs/rmcp-client/Cargo.toml)
- [codex-rs/rmcp-client/src/auth_status.rs](codex-rs/rmcp-client/src/auth_status.rs)
- [codex-rs/rmcp-client/src/bin/rmcp_test_server.rs](codex-rs/rmcp-client/src/bin/rmcp_test_server.rs)
- [codex-rs/rmcp-client/src/bin/test_stdio_server.rs](codex-rs/rmcp-client/src/bin/test_stdio_server.rs)
- [codex-rs/rmcp-client/src/bin/test_streamable_http_server.rs](codex-rs/rmcp-client/src/bin/test_streamable_http_server.rs)
- [codex-rs/rmcp-client/src/lib.rs](codex-rs/rmcp-client/src/lib.rs)
- [codex-rs/rmcp-client/src/logging_client_handler.rs](codex-rs/rmcp-client/src/logging_client_handler.rs)
- [codex-rs/rmcp-client/src/oauth.rs](codex-rs/rmcp-client/src/oauth.rs)
- [codex-rs/rmcp-client/src/oauth/store_lock.rs](codex-rs/rmcp-client/src/oauth/store_lock.rs)
- [codex-rs/rmcp-client/src/oauth/test_support.rs](codex-rs/rmcp-client/src/oauth/test_support.rs)
- [codex-rs/rmcp-client/src/oauth/tests/store_lock_tests.rs](codex-rs/rmcp-client/src/oauth/tests/store_lock_tests.rs)
- [codex-rs/rmcp-client/src/perform_oauth_login.rs](codex-rs/rmcp-client/src/perform_oauth_login.rs)
- [codex-rs/rmcp-client/src/program_resolver.rs](codex-rs/rmcp-client/src/program_resolver.rs)
- [codex-rs/rmcp-client/src/rmcp_client.rs](codex-rs/rmcp-client/src/rmcp_client.rs)
- [codex-rs/rmcp-client/src/stdio_server_launcher.rs](codex-rs/rmcp-client/src/stdio_server_launcher.rs)
- [codex-rs/rmcp-client/tests/process_group_cleanup.rs](codex-rs/rmcp-client/tests/process_group_cleanup.rs)
- [codex-rs/rmcp-client/tests/resources.rs](codex-rs/rmcp-client/tests/resources.rs)

</details>



Open Interpreter integrates with the **Model Context Protocol (MCP)** to extend the agent's capabilities with external tools, resources, and prompts. This integration allows the agent to interact with both local MCP servers (via stdio) and remote MCP servers (via streamable HTTP).

## Architecture Overview

The MCP subsystem is built on a multi-layered architecture that handles process management, protocol serialization, and security approvals.

*   **`codex-mcp`**: High-level manager that orchestrates multiple MCP server connections and aggregates tools into a unified registry.
*   **`codex-rmcp-client`**: A robust MCP client implementation (Resource-based MCP) that handles the underlying JSON-RPC 2.0 transport over stdio or HTTP.
*   **`codex-mcp-server`**: A specialized server implementation that allows Open Interpreter itself to act as an MCP server for other clients.

### Data Flow: Tool Call Execution

The following diagram illustrates the flow from a model's tool call request to the final execution on an MCP server, bridging Natural Language Space (tool calls) to Code Entity Space (Rust handlers).

**MCP Tool Dispatch Pipeline**

```mermaid
sequenceDiagram
    participant AC as [AgentControl]
    participant TR as [ToolRegistry]
    participant MTC as [mcp_tool_call.rs]
    participant MCM as [McpConnectionManager]
    participant RC as [RmcpClient]
    participant MS as MCP Server (External)

    AC->>TR: Dispatch tool call
    TR->>MTC: handle_mcp_tool_call()
    MTC->>MTC: lookup_mcp_tool_metadata()
    Note over MTC: Check config.toml [mcp_servers] policy
    MTC->>MCM: call_tool(server, tool, args)
    MCM->>RC: call_tool()
    RC->>MS: JSON-RPC "tools/call"
    MS-->>RC: CallToolResult
    RC-->>MCM: Result
    MCM-->>MTC: HandledMcpToolCall
    MTC-->>AC: Tool output
```

Sources: `[codex-rs/core/src/mcp_tool_call.rs:114-155]()`, `[codex-rs/codex-mcp/src/connection_manager.rs:3-7]()`, `[codex-rs/rmcp-client/src/rmcp_client.rs:101-110]()`

---

## MCP Client and Connection Management

The `McpConnectionManager` is the central authority for active MCP sessions. It maintains a mapping of server names to `AsyncManagedClient` instances, which wrap the underlying `RmcpClient`.

### Key Components

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **Connection Manager** | `McpConnectionManager` | Manages lifecycle of multiple MCP server connections. |
| **Client** | `RmcpClient` | Handles low-level transport (Stdio/HTTP) and JSON-RPC message ID tracking. |
| **Managed Client** | `ManagedClient` | Holds server info, tools, and `ToolFilter` for a specific connection. |
| **Tool Metadata** | `ToolInfo` | Stores aggregated tool definitions, including server provenance and namespace. |
| **Launcher** | `StdioServerLauncher` | Interface for spawning local MCP server processes (local or inside a sandbox). |

### Stdio and HTTP Transports
MCP servers are configured in `config.toml` under `[mcp_servers]`.
*   **Stdio**: Launched via `command` and `args`. Uses `StdioServerLauncher` to manage the process handle.
*   **Streamable HTTP**: Connected via `url`. Supports bearer tokens and OAuth.

Sources: `[codex-rs/codex-mcp/src/connection_manager.rs:115-123]()`, `[codex-rs/rmcp-client/src/rmcp_client.rs:85-99]()`, `[codex-rs/codex-mcp/src/connection_manager.rs:151-160]()`

---

## Tool Call Handling and Approvals

MCP tool calls undergo a strict approval process governed by the `Config` and the `Guardian` subsystem.

### Approval Modes
The `approval_mode` is determined by the server-level or tool-level configuration:
1.  **`Approve`**: Automatically approved without user intervention.
2.  **`Prompt`**: Requests user approval via the TUI/CLI overlay.
3.  **`Deny`**: Blocks the tool call immediately.

### Implementation Detail: `handle_mcp_tool_call`
The core logic resides in `handle_mcp_tool_call` within `codex-rs/core/src/mcp_tool_call.rs`.

1.  **Argument Parsing**: Validates the JSON payload from the model `[codex-rs/core/src/mcp_tool_call.rs:127-140]()`.
2.  **Policy Evaluation**: Uses `AppToolPolicyEvaluator` to check against configured permissions `[codex-rs/core/src/mcp_tool_call.rs:163-171]()`.
3.  **Guardian Review**: If approval is required, it triggers `review_approval_request`, which routes to the `GuardianApprovalRequest` `[codex-rs/core/src/mcp_tool_call.rs:252-258]()`.
4.  **Execution**: Calls `McpConnectionManager::call_tool` upon successful review `[codex-rs/core/src/mcp_tool_call.rs:275-281]()`.

Sources: `[codex-rs/core/src/mcp_tool_call.rs:114-281]()`, `[codex-rs/codex-mcp/src/mcp/mod.rs:79-88]()`

---

## OAuth Login for Remote MCP Servers

For remote MCP servers requiring user authentication, the `codex mcp` CLI provides a dedicated flow.

### OAuth Flow
The `McpCli` (accessible via `interpreter mcp`) handles the `login` subcommand:
1.  **Discovery**: Queries the MCP server for supported OAuth scopes using `discover_supported_scopes` `[codex-rs/cli/src/mcp_cmd.rs:27-29]()`.
2.  **Authentication**: Launches a local callback server and opens the provider's login page via `perform_oauth_login` `[codex-rs/cli/src/mcp_cmd.rs:33-33]()`.
3.  **Persistence**: Stores the resulting tokens securely using `OAuthPersistor` for future sessions.

```mermaid
graph LR
    subgraph "CLI Entity (mcp_cmd.rs)"
        CLI["McpCli::run"]
    end
    subgraph "Auth Logic (codex-rmcp-client)"
        OAUTH["perform_oauth_login"]
        STORE["OAuthPersistor"]
    end
    subgraph "External Provider"
        SRV["Remote MCP Server"]
    end

    CLI -->|run_login| OAUTH
    OAUTH -->|Authorize| SRV
    SRV -->|Token| OAUTH
    OAUTH -->|Persist| STORE
```

Sources: `[codex-rs/cli/src/mcp_cmd.rs:197-199]()`, `[codex-rs/cli/src/mcp_cmd.rs:213-225]()`, `[codex-rs/rmcp-client/src/rmcp_client.rs:95-98]()`

---

## MCP Server Mode

Open Interpreter can act as an MCP server, exposing its own internal agent capabilities to other MCP-compatible clients.

### `codex-mcp-server`
This crate implements the MCP server protocol.
*   **`MessageProcessor`**: The main loop that handles incoming JSON-RPC requests from a client `[codex-rs/mcp-server/src/message_processor.rs:41-47]()`.
*   **`CodexToolCallParam`**: Defines the schema for the `codex` tool, allowing external clients to start an Open Interpreter session with specific prompts and models `[codex-rs/mcp-server/src/codex_tool_config.rs:25-63]()`.
*   **Elicitation**: The server can send `CreateElicitationRequestParams` messages back to the client to request permissions or user input `[codex-rs/rmcp-client/src/rmcp_client.rs:26-27]()`.

Sources: `[codex-rs/mcp-server/src/message_processor.rs:98-135]()`, `[codex-rs/mcp-server/src/codex_tool_config.rs:106-124]()`

---

## Tool Filtering and Sandboxing

The system implements safety boundaries for MCP tools:
*   **`tool_is_model_visible`**: Filters tools based on `visibility` metadata. Tools are hidden from the model unless explicitly marked as `model` visible `[codex-rs/codex-mcp/src/connection_manager.rs:96-112]()`.
*   **`SandboxState`**: A meta-capability that allows MCP servers to receive information about the agent's current sandbox state (e.g., `permission_profile`) within the `_meta` field of a tool call `[codex-rs/core/src/mcp_tool_call.rs:41-41]()`.
*   **OpenAI File Rewriting**: `rewrite_mcp_tool_arguments_for_openai_files` handles mapping local file paths to OpenAI-compatible file IDs when the model interacts with tools that support file inputs `[codex-rs/core/src/mcp_tool_call.rs:17-17]()`.

Sources: `[codex-rs/codex-mcp/src/connection_manager.rs:86-112]()`, `[codex-rs/core/src/mcp_tool_call.rs:182-195]()`

---

# Page: Skills, Plugins, and Hooks

# Skills, Plugins, and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-msvc-env/action.yml](.github/actions/setup-msvc-env/action.yml)
- [.github/actions/setup-msvc-env/setup-msvc-env.ps1](.github/actions/setup-msvc-env/setup-msvc-env.ps1)
- [.github/workflows/README.md](.github/workflows/README.md)
- [codex-rs/.config/nextest.toml](codex-rs/.config/nextest.toml)
- [codex-rs/app-server-protocol/schema/json/v2/PluginListResponse.json](codex-rs/app-server-protocol/schema/json/v2/PluginListResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/PluginReadResponse.json](codex-rs/app-server-protocol/schema/json/v2/PluginReadResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/PluginShareListResponse.json](codex-rs/app-server-protocol/schema/json/v2/PluginShareListResponse.json)
- [codex-rs/app-server-protocol/schema/typescript/v2/PluginSummary.ts](codex-rs/app-server-protocol/schema/typescript/v2/PluginSummary.ts)
- [codex-rs/app-server-protocol/src/protocol/v2/plugin.rs](codex-rs/app-server-protocol/src/protocol/v2/plugin.rs)
- [codex-rs/app-server/src/extensions.rs](codex-rs/app-server/src/extensions.rs)
- [codex-rs/app-server/src/mcp_refresh.rs](codex-rs/app-server/src/mcp_refresh.rs)
- [codex-rs/app-server/src/request_processors/account_processor.rs](codex-rs/app-server/src/request_processors/account_processor.rs)
- [codex-rs/app-server/src/request_processors/plugins.rs](codex-rs/app-server/src/request_processors/plugins.rs)
- [codex-rs/app-server/src/skills_watcher.rs](codex-rs/app-server/src/skills_watcher.rs)
- [codex-rs/app-server/tests/suite/v2/mcp_resource.rs](codex-rs/app-server/tests/suite/v2/mcp_resource.rs)
- [codex-rs/app-server/tests/suite/v2/plugin_install.rs](codex-rs/app-server/tests/suite/v2/plugin_install.rs)
- [codex-rs/app-server/tests/suite/v2/plugin_list.rs](codex-rs/app-server/tests/suite/v2/plugin_list.rs)
- [codex-rs/app-server/tests/suite/v2/plugin_read.rs](codex-rs/app-server/tests/suite/v2/plugin_read.rs)
- [codex-rs/app-server/tests/suite/v2/plugin_share.rs](codex-rs/app-server/tests/suite/v2/plugin_share.rs)
- [codex-rs/codex-api/Cargo.toml](codex-rs/codex-api/Cargo.toml)
- [codex-rs/codex-api/src/files.rs](codex-rs/codex-api/src/files.rs)
- [codex-rs/core-plugins/Cargo.toml](codex-rs/core-plugins/Cargo.toml)
- [codex-rs/core-plugins/src/lib.rs](codex-rs/core-plugins/src/lib.rs)
- [codex-rs/core-plugins/src/loader.rs](codex-rs/core-plugins/src/loader.rs)
- [codex-rs/core-plugins/src/manager.rs](codex-rs/core-plugins/src/manager.rs)
- [codex-rs/core-plugins/src/manager_tests.rs](codex-rs/core-plugins/src/manager_tests.rs)
- [codex-rs/core-plugins/src/marketplace.rs](codex-rs/core-plugins/src/marketplace.rs)
- [codex-rs/core-plugins/src/marketplace_tests.rs](codex-rs/core-plugins/src/marketplace_tests.rs)
- [codex-rs/core-plugins/src/remote.rs](codex-rs/core-plugins/src/remote.rs)
- [codex-rs/core-plugins/src/remote/share/tests.rs](codex-rs/core-plugins/src/remote/share/tests.rs)
- [codex-rs/core-plugins/src/remote_bundle.rs](codex-rs/core-plugins/src/remote_bundle.rs)
- [codex-rs/core-plugins/src/startup_sync.rs](codex-rs/core-plugins/src/startup_sync.rs)
- [codex-rs/core-plugins/src/startup_sync_tests.rs](codex-rs/core-plugins/src/startup_sync_tests.rs)
- [codex-rs/core-plugins/src/store.rs](codex-rs/core-plugins/src/store.rs)
- [codex-rs/core-plugins/src/store_tests.rs](codex-rs/core-plugins/src/store_tests.rs)
- [codex-rs/core-skills/src/lib.rs](codex-rs/core-skills/src/lib.rs)
- [codex-rs/core-skills/src/loader.rs](codex-rs/core-skills/src/loader.rs)
- [codex-rs/core-skills/src/loader/environment.rs](codex-rs/core-skills/src/loader/environment.rs)
- [codex-rs/core-skills/src/loader/namespace.rs](codex-rs/core-skills/src/loader/namespace.rs)
- [codex-rs/core-skills/src/loader_tests.rs](codex-rs/core-skills/src/loader_tests.rs)
- [codex-rs/core-skills/src/render.rs](codex-rs/core-skills/src/render.rs)
- [codex-rs/core-skills/src/service.rs](codex-rs/core-skills/src/service.rs)
- [codex-rs/core-skills/tests/environment_loader.rs](codex-rs/core-skills/tests/environment_loader.rs)
- [codex-rs/core/src/mcp_openai_file.rs](codex-rs/core/src/mcp_openai_file.rs)
- [codex-rs/core/src/tools/network_approval.rs](codex-rs/core/src/tools/network_approval.rs)
- [codex-rs/core/src/tools/network_approval_tests.rs](codex-rs/core/src/tools/network_approval_tests.rs)
- [codex-rs/core/tests/common/apps_test_server.rs](codex-rs/core/tests/common/apps_test_server.rs)
- [codex-rs/core/tests/suite/hooks.rs](codex-rs/core/tests/suite/hooks.rs)
- [codex-rs/core/tests/suite/network_approval.rs](codex-rs/core/tests/suite/network_approval.rs)
- [codex-rs/core/tests/suite/openai_file_mcp.rs](codex-rs/core/tests/suite/openai_file_mcp.rs)
- [codex-rs/core/tests/suite/unified_exec_process_events.rs](codex-rs/core/tests/suite/unified_exec_process_events.rs)
- [codex-rs/ext/skills/Cargo.toml](codex-rs/ext/skills/Cargo.toml)
- [codex-rs/ext/skills/src/catalog.rs](codex-rs/ext/skills/src/catalog.rs)
- [codex-rs/ext/skills/src/config.rs](codex-rs/ext/skills/src/config.rs)
- [codex-rs/ext/skills/src/extension.rs](codex-rs/ext/skills/src/extension.rs)
- [codex-rs/ext/skills/src/lib.rs](codex-rs/ext/skills/src/lib.rs)
- [codex-rs/ext/skills/src/provider.rs](codex-rs/ext/skills/src/provider.rs)
- [codex-rs/ext/skills/src/provider/executor.rs](codex-rs/ext/skills/src/provider/executor.rs)
- [codex-rs/ext/skills/src/render.rs](codex-rs/ext/skills/src/render.rs)
- [codex-rs/ext/skills/src/selection.rs](codex-rs/ext/skills/src/selection.rs)
- [codex-rs/ext/skills/src/sources.rs](codex-rs/ext/skills/src/sources.rs)
- [codex-rs/ext/skills/src/state.rs](codex-rs/ext/skills/src/state.rs)
- [codex-rs/ext/skills/src/tools/mod.rs](codex-rs/ext/skills/src/tools/mod.rs)
- [codex-rs/ext/skills/src/tools/read.rs](codex-rs/ext/skills/src/tools/read.rs)
- [codex-rs/ext/skills/tests/executor_file_system_authority.rs](codex-rs/ext/skills/tests/executor_file_system_authority.rs)
- [codex-rs/ext/skills/tests/skills_extension.rs](codex-rs/ext/skills/tests/skills_extension.rs)
- [codex-rs/plugin/src/load_outcome.rs](codex-rs/plugin/src/load_outcome.rs)
- [codex-rs/utils/plugins/src/lib.rs](codex-rs/utils/plugins/src/lib.rs)
- [codex-rs/utils/plugins/src/plugin_namespace.rs](codex-rs/utils/plugins/src/plugin_namespace.rs)

</details>



Open Interpreter (Codex) utilizes a multi-tiered extensibility architecture that separates high-level agent behaviors (Skills) from packaged capabilities (Plugins) and event-driven automation (Hooks). This system allows the agent to discover new tools dynamically, integrate with third-party services via the Model Context Protocol (MCP), and trigger workflows based on conversation lifecycle events.

## 1. The Skills System

Skills are the primary mechanism for extending the agent's natural language capabilities. A skill is defined by a `SKILL.md` file which contains a markdown description of the skill's purpose and usage instructions [codex-rs/core-skills/src/loader/environment.rs:204-206]().

### Skill Discovery and Metadata
Skills are discovered by scanning the filesystem (or execution environment) for `SKILL.md` files within plugin directories or configured skill roots [codex-rs/core-skills/src/loader/environment.rs:149-153]().
- **`SkillMetadata`**: Contains the name, description, and file path of a discovered skill [codex-rs/core-plugins/src/manager.rs:440-443]().
- **`EnvironmentSkillMetadata`**: URI-native metadata for skills owned by an execution environment, including dependency and policy information [codex-rs/core-skills/src/loader/environment.rs:61-69]().
- **Injection**: Skills are injected into the agent's system prompt to inform it of available behaviors. The `SkillMetadata` includes a `short_description` and `interface` for prompt optimization [codex-rs/app-server/src/request_processors/plugins.rs:45-62]().

Sources: [codex-rs/core-skills/src/loader/environment.rs:61-69](), [codex-rs/core-skills/src/loader/environment.rs:204-206](), [codex-rs/core-plugins/src/manager.rs:440-443](), [codex-rs/app-server/src/request_processors/plugins.rs:45-62]().

## 2. The Plugin Manager

The `PluginsManager` is the central orchestrator for discovering, installing, and loading plugins. A plugin is a bundle that can contain Skills, MCP servers, and App Connectors [codex-rs/core-plugins/src/manager.rs:222-225]().

### Data Flow: Plugin Loading
The loading process resolves plugins from multiple sources:
1.  **Bundled Plugins**: Hardcoded plugins included with the distribution (e.g., `openai-bundled`) [codex-rs/core-plugins/src/lib.rs:27-27]().
2.  **Curated Marketplaces**: Local and remote plugins from trusted OpenAI repositories [codex-rs/core-plugins/src/lib.rs:25-26]().
3.  **Remote Marketplaces**: Plugins managed via the ChatGPT backend-api, including "Created by me" and "Workspace Directory" [codex-rs/core-plugins/src/remote.rs:67-74]().

#### Plugin Resolution and Loading
Title: Plugin Resolution and Loading
```mermaid
graph TD
    PM["PluginsManager::plugins_for_config"] --> CS["ConfigLayerStack"]
    CS --> LP["loader::load_plugins_from_layer_stack"]
    LP --> MD["Marketplace Discovery"]
    MD --> LC[".agents/plugins/marketplace.json"]
    MD --> RM["RemotePluginService (backend-api)"]
    LP --> PV["Plugin Validation"]
    PV --> LM["manifest::load_plugin_manifest"]
    LM --> LE["LoadedPlugin Entity"]
    LE --> SK["loader::load_plugin_skills"]
    LE --> MC["loader::load_plugin_mcp_servers"]
    LE --> AC["loader::load_plugin_apps"]
```
Sources: [codex-rs/core-plugins/src/manager.rs:107-112](), [codex-rs/core-plugins/src/loader.rs:114-121](), [codex-rs/core-plugins/src/remote.rs:67-74](), [codex-rs/core-plugins/src/manifest.rs:23-23]().

### Plugin Installation and Trust
Plugins must be installed and trusted before their tools are active.
- **`PluginInstallRequest`**: Specifies the plugin name and the source marketplace (local path or remote name) [codex-rs/core-plugins/src/manager.rs:524-528]().
- **Trust Levels**: The system tracks `TrustLevel` to manage execution permissions [codex-rs/app-server/tests/suite/v2/plugin_list.rs:27-27]().
- **Marketplace Interface**: Defines how plugins are listed and fetched, supporting both local filesystem and remote HTTP sources [codex-rs/core-plugins/src/marketplace.rs:31-33]().

Sources: [codex-rs/core-plugins/src/manager.rs:524-528](), [codex-rs/app-server/tests/suite/v2/plugin_list.rs:27-27](), [codex-rs/core-plugins/src/marketplace.rs:31-33]().

## 3. The Hooks Engine

Hooks provide an event-driven system to intercept and augment the agent's lifecycle. They allow external processes or internal logic to react to events like user prompts or session termination.

### Event Dispatching
The engine manages the execution of hooks based on registered `HookEventName` values [codex-rs/core-plugins/src/manager.rs:81-81]().
- **`PluginHookSource`**: Represents a registered hook from a plugin, identifying the event it listens for and the command to execute [codex-rs/core-plugins/src/loader.rs:68-71]().
- **Execution**: Hooks can be implemented as shell commands or scripts (e.g., Python) that receive event payloads via `stdin` and return JSON decisions [codex-rs/core/tests/suite/hooks.rs:130-150]().

### Core Events
| Event Type | Description |
| :--- | :--- |
| `user-prompt-submit` | Triggered when a user sends a message. Can be used to pre-process input. |
| `Stop` | Triggered when the agent is interrupted or finishes a turn. Used for safety checks or state cleanup [codex-rs/core/tests/suite/hooks.rs:156-156](). |
| `PermissionRequest` | Triggered when a tool requires explicit user approval [codex-rs/core/tests/suite/hooks.rs:59-59](). |

Sources: [codex-rs/core-plugins/src/loader.rs:68-71](), [codex-rs/core/tests/suite/hooks.rs:130-150](), [codex-rs/core/tests/suite/hooks.rs:156-156]().

## 4. Tool Discovery and Suggestion

Open Interpreter uses specialized metadata to bridge the gap between the agent's natural language "Space" and the underlying "Code Entity Space".

### Tool Suggestion and Discovery
- **`ToolSuggestDiscoverablePlugin`**: Metadata for plugins that are not yet installed but can be suggested to the user [codex-rs/core-plugins/src/discoverable.rs:21-26]().
- **`ToolSuggestMetadataCache`**: Caches metadata to speed up tool discovery during agent turns [codex-rs/core-plugins/src/manager.rs:58-58]().

Title: Tool Discovery Bridge
```mermaid
graph LR
    subgraph "Natural Language Space"
        UP["'I need to edit a spreadsheet'"]
        AD["Agent identifies missing capability"]
    end

    subgraph "Code Entity Space"
        TS["ToolSuggestDiscoverablePlugin"]
        PM["PluginsManager::plugins_for_config"]
        RM["RemotePluginCatalog (catalog_cache.rs)"]
        MS["MarketplacePluginSource (marketplace.rs)"]
    end

    UP --> AD
    AD --> TS
    TS --> PM
    PM --> RM
    RM --> MS
    MS -- "Installable Metadata" --> AD
```
Sources: [codex-rs/core-plugins/src/discoverable.rs:21-26](), [codex-rs/core-plugins/src/manager.rs:131-137](), [codex-rs/core-plugins/src/marketplace.rs:31-33]().

### Discoverable Entities
The system distinguishes between different types of discoverable tools:
- **`ToolSuggestDiscoverableType`**: Categorizes tools into `Plugin` or `Mcp` for appropriate handling [codex-rs/core-plugins/src/manager.rs:65-65]().
- **Capability Summary**: Plugins provide a `PluginCapabilitySummary` which includes a prompt-safe description for the LLM [codex-rs/core-plugins/src/manager.rs:74-74]().

Sources: [codex-rs/core-plugins/src/manager.rs:65-79]().

## 5. App Connectors and Directory
Connectors are integrations that often require OAuth or remote service authentication.
- **`AppDeclaration`**: Defines how an app connector is configured within a plugin manifest [codex-rs/core-plugins/src/loader.rs:36-36]().
- **`AppInfo`**: The data structure representing an app's metadata, branding, and accessibility status [codex-rs/app-server-protocol/src/protocol/v2/plugin.rs:303-315]().
- **`PluginAuthPolicy`**: Determines when authentication is required (e.g., `ON_USE`) [codex-rs/app-server-protocol/src/protocol/v2/plugin.rs:114-117]().

Sources: [codex-rs/core-plugins/src/loader.rs:36-36](), [codex-rs/app-server-protocol/src/protocol/v2/plugin.rs:114-117](), [codex-rs/app-server-protocol/src/protocol/v2/plugin.rs:303-315]().

---

# Page: App Server and Protocol

# App Server and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server-client/Cargo.toml](codex-rs/app-server-client/Cargo.toml)
- [codex-rs/app-server-client/src/lib.rs](codex-rs/app-server-client/src/lib.rs)
- [codex-rs/app-server-client/src/remote.rs](codex-rs/app-server-client/src/remote.rs)
- [codex-rs/app-server-protocol/schema/json/ClientRequest.json](codex-rs/app-server-protocol/schema/json/ClientRequest.json)
- [codex-rs/app-server-protocol/schema/json/ServerNotification.json](codex-rs/app-server-protocol/schema/json/ServerNotification.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json)
- [codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts](codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/index.ts](codex-rs/app-server-protocol/schema/typescript/v2/index.ts)
- [codex-rs/app-server-protocol/src/protocol/common.rs](codex-rs/app-server-protocol/src/protocol/common.rs)
- [codex-rs/app-server-protocol/src/protocol/v2/tests.rs](codex-rs/app-server-protocol/src/protocol/v2/tests.rs)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/README.md](codex-rs/app-server/README.md)
- [codex-rs/app-server/src/bespoke_event_handling.rs](codex-rs/app-server/src/bespoke_event_handling.rs)
- [codex-rs/app-server/src/in_process.rs](codex-rs/app-server/src/in_process.rs)
- [codex-rs/app-server/src/lib.rs](codex-rs/app-server/src/lib.rs)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/message_processor.rs](codex-rs/app-server/src/message_processor.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/app-server/tests/suite/v2/mod.rs](codex-rs/app-server/tests/suite/v2/mod.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)

</details>



The **App Server** is a long-running daemon architecture that provides a stable, cross-platform interface for Open Interpreter. It serves as the primary bridge between rich client interfaces (such as the VS Code extension or external SDKs) and the core Rust execution engine [codex-rs/app-server/README.md:3-3](). By abstracting thread management, tool execution, and sandboxing into a standardized protocol, it allows diverse clients to drive complex agentic workflows.

## System Architecture

The server is built around a central `MessageProcessor` which orchestrates multiple specialized APIs [codex-rs/app-server/src/message_processor.rs:102-128](). It manages the lifecycle of connections, dispatches JSON-RPC requests to the appropriate handlers, and routes asynchronous notifications back to clients.

### High-Level Component Relationship
The following diagram illustrates how the `MessageProcessor` connects the transport layer to the core logic.

"App Server Logic Flow"
```mermaid
graph TD
    subgraph "Transport Layer"
        STDIO["stdio_connection"]
        WS["websocket_acceptor"]
        UNIX["control_socket"]
    end

    subgraph "Message Processing Space"
        MP["MessageProcessor"]
        OUT["OutgoingMessageSender"]
        CS["ConnectionSessionState"]
    end

    subgraph "Request Processors"
        TRP["ThreadRequestProcessor"]
        TNP["TurnRequestProcessor"]
        ARP["AccountRequestProcessor"]
    end

    subgraph "Core Logic Space"
        TM["ThreadManager"]
        CM["ConfigManager"]
        AM["AuthManager"]
    end

    STDIO & WS & UNIX -->|"JSON-RPC Request"| MP
    MP --> CS
    MP --> TRP & TNP & ARP
    TRP --> TM
    ARP --> AM
    TM & AM --> OUT
    OUT -->|"ServerNotification"| STDIO & WS & UNIX
```
Sources: [codex-rs/app-server/src/message_processor.rs:102-144](), [codex-rs/app-server/src/message_processor.rs:131-144](), [codex-rs/app-server/src/transport.rs:1-20]()

## JSON-RPC 2.0 Protocol

The system communicates using a bidirectional JSON-RPC 2.0 protocol (with the `"jsonrpc":"2.0"` header often omitted on the wire) [codex-rs/app-server/README.md:20-22](). The protocol is strictly typed and versioned, supporting a robust handshake and complex streaming events.

*   **Initialize Handshake**: Clients must send an `initialize` request immediately upon connecting. The server returns metadata including `platformOs`, `codexHome`, and `userAgent` [codex-rs/app-server/README.md:83-85]().
*   **Request/Response**: Standard methods for thread lifecycle (`thread/start`, `thread/resume`, `thread/fork`) and turn management (`turn/start`, `turn/interrupt`) [codex-rs/app-server/README.md:76-81]().
*   **Notifications**: Asynchronous events such as `item/delta` for streaming text or `item/started` for tool execution progress [codex-rs/app-server/src/bespoke_event_handling.rs:34-81]().

For a full specification of methods and types, see **[App Server Protocol (v2 API)](#5.1)**.

## Transport and Message Processing

The server supports multiple transport layers to accommodate different deployment scenarios:
1.  **STDIO**: Default for local CLI-spawned processes via `--stdio` [codex-rs/app-server/README.md:26-26]().
2.  **Unix Domain Sockets**: Used for local control-plane communication via `unix://` [codex-rs/app-server/README.md:28-28]().
3.  **WebSockets**: Enables remote or browser-based client connections via `ws://` [codex-rs/app-server/README.md:27-27]().

"Natural Language to Code: Transport and Dispatch"
```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["'Start a conversation'"]
        B["'Watch the output'"]
    end

    subgraph "Code Entity Space"
        A -->|"Method: thread/start"| CR["ClientRequest::ThreadStart"]
        B -->|"Notification: item/delta"| SN["ServerNotification::ItemAgentMessageDelta"]
        
        CR --> TRP_H["ThreadRequestProcessor::handle_thread_start"]
        TRP_H --> TM_S["ThreadManager::start_thread"]
    end
```
Sources: [codex-rs/app-server-protocol/src/protocol/common.rs:194-200](), [codex-rs/app-server/src/message_processor.rs:124-125](), [codex-rs/core/src/lib.rs:121-122]()

For details on how messages are framed and dispatched, see **[App Server Transport and Message Processing](#5.2)**.

## Daemon Lifecycle and Security

The app-server is designed to run as a persistent daemon. It manages its own lifecycle through health checks (`/readyz`, `/healthz`) and a graceful shutdown mechanism [codex-rs/app-server/README.md:31-35]().

Security is enforced through:
*   **Auth Refresh**: Handling ChatGPT OAuth tokens and refreshes via `chatgpt/auth/tokens/refresh` [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json:105-124]().
*   **Approval Workflow**: Complex approval requests for tool calls, file changes, and permissions [codex-rs/app-server/src/bespoke_event_handling.rs:18-48]().
*   **Sandboxing**: Integration with the core execution policies to restrict file system and network access per turn [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json:257-268]().

For more information on running the daemon and remote connectivity, see **[Daemon Lifecycle and Remote Mode](#5.3)**.

## Core Primitives

The protocol organizes interaction into three primary entities [codex-rs/app-server/README.md:64-71]():

| Primitive | Description | Code Entity |
| :--- | :--- | :--- |
| **Thread** | A conversation between a user and the agent. | `CodexThread` [codex-rs/core/src/lib.rs:28-28]() |
| **Turn** | One exchange, typically User input -> Agent output. | `Turn` [codex-rs/app-server/src/bespoke_event_handling.rs:72-72]() |
| **Item** | Individual units of output (text, tool calls, reasoning). | `ThreadItem` [codex-rs/app-server/src/bespoke_event_handling.rs:54-54]() |

Sources: [codex-rs/app-server/README.md:64-71](), [codex-rs/app-server/src/bespoke_event_handling.rs:54-82]()

---

# Page: App Server Protocol (v2 API)

# App Server Protocol (v2 API)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-client/Cargo.toml](codex-rs/app-server-client/Cargo.toml)
- [codex-rs/app-server-client/src/lib.rs](codex-rs/app-server-client/src/lib.rs)
- [codex-rs/app-server-client/src/remote.rs](codex-rs/app-server-client/src/remote.rs)
- [codex-rs/app-server-protocol/schema/json/ClientRequest.json](codex-rs/app-server-protocol/schema/json/ClientRequest.json)
- [codex-rs/app-server-protocol/schema/json/ServerNotification.json](codex-rs/app-server-protocol/schema/json/ServerNotification.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json)
- [codex-rs/app-server-protocol/schema/json/v2/RawResponseItemCompletedNotification.json](codex-rs/app-server-protocol/schema/json/v2/RawResponseItemCompletedNotification.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadForkParams.json](codex-rs/app-server-protocol/schema/json/v2/ThreadForkParams.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadForkResponse.json](codex-rs/app-server-protocol/schema/json/v2/ThreadForkResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadListResponse.json](codex-rs/app-server-protocol/schema/json/v2/ThreadListResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadReadResponse.json](codex-rs/app-server-protocol/schema/json/v2/ThreadReadResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadResumeParams.json](codex-rs/app-server-protocol/schema/json/v2/ThreadResumeParams.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadResumeResponse.json](codex-rs/app-server-protocol/schema/json/v2/ThreadResumeResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadRollbackResponse.json](codex-rs/app-server-protocol/schema/json/v2/ThreadRollbackResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadStartParams.json](codex-rs/app-server-protocol/schema/json/v2/ThreadStartParams.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadStartResponse.json](codex-rs/app-server-protocol/schema/json/v2/ThreadStartResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadStartedNotification.json](codex-rs/app-server-protocol/schema/json/v2/ThreadStartedNotification.json)
- [codex-rs/app-server-protocol/schema/json/v2/ThreadUnarchiveResponse.json](codex-rs/app-server-protocol/schema/json/v2/ThreadUnarchiveResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/TurnStartParams.json](codex-rs/app-server-protocol/schema/json/v2/TurnStartParams.json)
- [codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts](codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts)
- [codex-rs/app-server-protocol/schema/typescript/ResponseItem.ts](codex-rs/app-server-protocol/schema/typescript/ResponseItem.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/ThreadForkParams.ts](codex-rs/app-server-protocol/schema/typescript/v2/ThreadForkParams.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/ThreadResumeParams.ts](codex-rs/app-server-protocol/schema/typescript/v2/ThreadResumeParams.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/ThreadStartParams.ts](codex-rs/app-server-protocol/schema/typescript/v2/ThreadStartParams.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/index.ts](codex-rs/app-server-protocol/schema/typescript/v2/index.ts)
- [codex-rs/app-server-protocol/src/protocol/common.rs](codex-rs/app-server-protocol/src/protocol/common.rs)
- [codex-rs/app-server-protocol/src/protocol/item_builders.rs](codex-rs/app-server-protocol/src/protocol/item_builders.rs)
- [codex-rs/app-server-protocol/src/protocol/thread_history.rs](codex-rs/app-server-protocol/src/protocol/thread_history.rs)
- [codex-rs/app-server-protocol/src/protocol/v2/item.rs](codex-rs/app-server-protocol/src/protocol/v2/item.rs)
- [codex-rs/app-server-protocol/src/protocol/v2/tests.rs](codex-rs/app-server-protocol/src/protocol/v2/tests.rs)
- [codex-rs/app-server-protocol/src/protocol/v2/thread.rs](codex-rs/app-server-protocol/src/protocol/v2/thread.rs)
- [codex-rs/app-server/README.md](codex-rs/app-server/README.md)
- [codex-rs/app-server/src/bespoke_event_handling.rs](codex-rs/app-server/src/bespoke_event_handling.rs)
- [codex-rs/app-server/src/in_process.rs](codex-rs/app-server/src/in_process.rs)
- [codex-rs/app-server/src/lib.rs](codex-rs/app-server/src/lib.rs)
- [codex-rs/app-server/src/message_processor.rs](codex-rs/app-server/src/message_processor.rs)
- [codex-rs/app-server/src/request_processors.rs](codex-rs/app-server/src/request_processors.rs)
- [codex-rs/app-server/src/request_processors/thread_processor.rs](codex-rs/app-server/src/request_processors/thread_processor.rs)
- [codex-rs/app-server/src/request_processors/thread_processor_tests.rs](codex-rs/app-server/src/request_processors/thread_processor_tests.rs)
- [codex-rs/app-server/tests/suite/v2/mod.rs](codex-rs/app-server/tests/suite/v2/mod.rs)
- [codex-rs/app-server/tests/suite/v2/thread_fork.rs](codex-rs/app-server/tests/suite/v2/thread_fork.rs)
- [codex-rs/app-server/tests/suite/v2/thread_resume.rs](codex-rs/app-server/tests/suite/v2/thread_resume.rs)
- [codex-rs/app-server/tests/suite/v2/thread_start.rs](codex-rs/app-server/tests/suite/v2/thread_start.rs)
- [codex-rs/app-server/tests/suite/v2/turn_start.rs](codex-rs/app-server/tests/suite/v2/turn_start.rs)
- [codex-rs/protocol/src/items.rs](codex-rs/protocol/src/items.rs)
- [codex-rs/protocol/src/legacy_events.rs](codex-rs/protocol/src/legacy_events.rs)
- [codex-rs/protocol/src/lib.rs](codex-rs/protocol/src/lib.rs)
- [codex-rs/protocol/src/models.rs](codex-rs/protocol/src/models.rs)
- [codex-rs/rollout/src/persistence_metrics.rs](codex-rs/rollout/src/persistence_metrics.rs)

</details>



The App Server Protocol (v2 API) defines the bidirectional communication layer between Open Interpreter's local daemon (`codex app-server`) and its clients (e.g., VS Code extension, CLI, or custom SDK integrations) [codex-rs/app-server/README.md:1-4](). It utilizes a JSON-RPC 2.0 compliant messaging system to manage the lifecycle of conversational threads, model interactions, and tool executions [codex-rs/app-server/README.md:20-23]().

## Message Types and Protocol Structure

The protocol is structured around three primary message types defined in the `codex-app-server-protocol` crate:

1.  **`ClientRequest`**: Requests initiated by the client (e.g., `initialize`, `thread/start`) [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json:202-205]().
2.  **`ClientResponse`**: Typed responses from the server back to the client, correlated by a `RequestId` [codex-rs/app-server-protocol/src/protocol/common.rs:131-141]().
3.  **`ServerNotification`**: Asynchronous events pushed by the server to provide streaming updates (e.g., `item/agentMessage/delta`, `turn/completed`) [codex-rs/app-server/src/message_processor.rs:51-60]().

### Transport Layers
The protocol supports multiple transport mechanisms:
*   **stdio**: Newline-delimited JSON (JSONL) via `--stdio` [codex-rs/app-server/README.md:26]().
*   **Unix Socket**: WebSocket frames over a local domain socket at `$CODEX_HOME/app-server-control/app-server-control.sock` [codex-rs/app-server/README.md:28]().
*   **WebSocket**: Standard WS/WSS connections via `--listen ws://` (currently experimental) [codex-rs/app-server/README.md:27]().

### Protocol Flow: Initialization Handshake
Before any other operations, a client must perform an initialization handshake. Any request sent before this handshake is rejected by the server [codex-rs/app-server/README.md:76-77]().

| Step | Message | Description |
| :--- | :--- | :--- |
| 1 | `initialize` (Request) | Client sends `ClientInfo` (name, version) and `capabilities` [codex-rs/app-server/README.md:105-110](). |
| 2 | `initialize` (Response) | Server returns environment details like `codexHome`, `platformOs`, and `userAgent` [codex-rs/app-server/README.md:85-86](). |
| 3 | `initialized` (Notification) | Client acknowledges the server's response to complete the handshake [codex-rs/app-server/README.md:85-86](). |

**Sources:** [codex-rs/app-server/README.md:20-55](), [codex-rs/app-server-protocol/src/protocol/common.rs:92-161](), [codex-rs/app-server/src/message_processor.rs:131-144]().

---

## Thread Lifecycle Management

Threads represent a single conversation session. The protocol provides methods to manage their persistence and branching [codex-rs/app-server/README.md:68]().

### Core Methods
*   **`thread/start`**: Creates a fresh conversation. Can be marked as `ephemeral: true` for in-memory only sessions [codex-rs/app-server/README.md:77-78]().
*   **`thread/resume`**: Re-activates an existing thread from the `StateRuntime` using its `threadId` [codex-rs/app-server/README.md:77]().
*   **`thread/fork`**: Branches an existing thread into a new one, copying history up to a specific point [codex-rs/app-server/README.md:77]().
*   **`thread/list`**: Retrieves a list of available conversation summaries [codex-rs/app-server/src/message_processor.rs:124]().

### Thread Data Flow Diagram
This diagram shows how protocol requests map to the `ThreadManager` and `CodexThread` entities in the Rust core.

Title: Thread Lifecycle Mapping
```mermaid
graph TD
    subgraph "Client (Natural Language Space)"
        User["User Interaction"]
    end

    subgraph "App Server (Protocol Space)"
        TS_REQ["thread/start Request"]
        TR_REQ["thread/resume Request"]
        TF_REQ["thread/fork Request"]
    end

    subgraph "Core Agent (Code Entity Space)"
        TM["ThreadManager (codex_core::ThreadManager)"]
        CT["CodexThread (codex_core::CodexThread)"]
        SR["StateRuntime (SQLite)"]
    end

    User --> TS_REQ
    User --> TR_REQ
    
    TS_REQ -->|dispatched by| TPR["ThreadRequestProcessor"]
    TPR -->|calls| TM_START["TM.start_thread()"]
    TR_REQ -->|calls| TM_RESUME["TM.resume_thread()"]
    TF_REQ -->|calls| TM_FORK["TM.fork_thread()"]

    TM_START --> TM
    TM_RESUME --> TM
    TM_FORK --> TM

    TM -->|instantiates| CT
    CT -->|persists to| SR
```
**Sources:** [codex-rs/app-server/README.md:77-78](), [codex-rs/app-server/src/message_processor.rs:124](), [codex-rs/app-server/src/request_processors/thread_processor.rs:1-50](), [codex-rs/app-server/src/bespoke_event_handling.rs:87-89]().

---

## Turn Management and Streaming

A "Turn" is a single exchange within a thread, typically initiated by user input and resulting in one or more agent outputs (reasoning, tool calls, or messages) [codex-rs/app-server/README.md:69]().

### Turn Execution Flow
1.  **`turn/start`**: Client sends `UserInput`. The server creates a `Turn` object and begins execution [codex-rs/app-server/README.md:79-80]().
2.  **`turn/started`**: Notification sent when the agent begins processing the turn [codex-rs/app-server/README.md:79]().
3.  **`item/started` & `item/delta`**: As the model generates output, the server streams increments (e.g., `AgentMessageDeltaNotification`) [codex-rs/app-server/README.md:80-81]().
4.  **`turn/completed`**: Final notification containing total token usage and final state [codex-rs/app-server/README.md:81]().

### Control Methods
*   **`turn/steer`**: Injects new instructions or feedback into an active turn [codex-rs/app-server/tests/suite/v2/turn_start.rs:61]().
*   **`turn/interrupt`**: Stops the current model generation or tool execution immediately [codex-rs/app-server/README.md:81]().

### Turn and Item Event Mapping
This diagram bridges the protocol notifications to the internal item types handled by the `bespoke_event_handling` module.

Title: Protocol Event to Code Entity Mapping
```mermaid
graph LR
    subgraph "Protocol Notifications"
        T_START["turn/started"]
        I_START["item/started"]
        I_DELTA["item/agentMessage/delta"]
        I_COMP["item/completed"]
    end

    subgraph "Bespoke Event Handling (codex_app_server)"
        BEH["bespoke_event_handling.rs"]
        MP["MessageProcessor"]
    end

    subgraph "Core Items (codex_protocol)"
        TI["TurnItem (codex_protocol::items::TurnItem)"]
        AMC["AgentMessageContent"]
        PCS["CommandAction (codex_app_server_protocol)"]
    end

    T_START --> BEH
    I_START --> BEH
    I_DELTA --> BEH
    I_COMP --> BEH

    BEH -->|transforms| TI
    BEH -->|updates| AMC
    BEH -->|executes| PCS
    
    MP -->|dispatches via| TPR["TurnRequestProcessor"]
    TPR --> BEH
```
**Sources:** [codex-rs/app-server/src/bespoke_event_handling.rs:34-81](), [codex-rs/app-server/src/message_processor.rs:102-128](), [codex-rs/app-server/README.md:79-82]().

---

## Schema Artifacts

The protocol is strongly typed. Schema definitions are maintained in Rust and exported as JSON Schema and TypeScript types to ensure client-server synchronization [codex-rs/app-server/README.md:55-57]().

### Generation Commands
The server can dump its own protocol definitions:
*   **TypeScript**: `codex app-server generate-ts --out DIR` [codex-rs/app-server/README.md:60]().
*   **JSON Schema**: `codex app-server generate-json-schema --out DIR` [codex-rs/app-server/README.md:61]().

### Key Schema Files
*   **`codex_app_server_protocol.schemas.json`**: The bundled JSON Schema used for validation [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json:1-100]().
*   **`ClientRequest.json`**: Definition for all client-to-server requests [codex-rs/app-server-protocol/schema/json/ClientRequest.json:1-50]().
*   **`v2/index.ts`**: The TypeScript entry point for SDKs [codex-rs/app-server-protocol/schema/typescript/v2/index.ts:1-50]().

**Sources:** [codex-rs/app-server/README.md:55-62](), [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json:202-230](), [codex-rs/app-server-protocol/schema/typescript/v2/index.ts:1-105]().

---

# Page: App Server Transport and Message Processing

# App Server Transport and Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-client/Cargo.toml](codex-rs/app-server-client/Cargo.toml)
- [codex-rs/app-server-client/src/lib.rs](codex-rs/app-server-client/src/lib.rs)
- [codex-rs/app-server-client/src/remote.rs](codex-rs/app-server-client/src/remote.rs)
- [codex-rs/app-server-protocol/Cargo.toml](codex-rs/app-server-protocol/Cargo.toml)
- [codex-rs/app-server-protocol/schema/json/ClientRequest.json](codex-rs/app-server-protocol/schema/json/ClientRequest.json)
- [codex-rs/app-server-protocol/schema/json/ServerNotification.json](codex-rs/app-server-protocol/schema/json/ServerNotification.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json)
- [codex-rs/app-server-protocol/schema/json/v2/CommandExecParams.json](codex-rs/app-server-protocol/schema/json/v2/CommandExecParams.json)
- [codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts](codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/CommandExecParams.ts](codex-rs/app-server-protocol/schema/typescript/v2/CommandExecParams.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/index.ts](codex-rs/app-server-protocol/schema/typescript/v2/index.ts)
- [codex-rs/app-server-protocol/src/lib.rs](codex-rs/app-server-protocol/src/lib.rs)
- [codex-rs/app-server-protocol/src/protocol/common.rs](codex-rs/app-server-protocol/src/protocol/common.rs)
- [codex-rs/app-server-protocol/src/protocol/mappers.rs](codex-rs/app-server-protocol/src/protocol/mappers.rs)
- [codex-rs/app-server-protocol/src/protocol/mod.rs](codex-rs/app-server-protocol/src/protocol/mod.rs)
- [codex-rs/app-server-protocol/src/protocol/v1.rs](codex-rs/app-server-protocol/src/protocol/v1.rs)
- [codex-rs/app-server-protocol/src/protocol/v2/remote_control.rs](codex-rs/app-server-protocol/src/protocol/v2/remote_control.rs)
- [codex-rs/app-server-protocol/src/protocol/v2/tests.rs](codex-rs/app-server-protocol/src/protocol/v2/tests.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/enroll.rs](codex-rs/app-server-transport/src/transport/remote_control/enroll.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/mod.rs](codex-rs/app-server-transport/src/transport/remote_control/mod.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/protocol.rs](codex-rs/app-server-transport/src/transport/remote_control/protocol.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/tests.rs](codex-rs/app-server-transport/src/transport/remote_control/tests.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/tests/pairing_tests.rs](codex-rs/app-server-transport/src/transport/remote_control/tests/pairing_tests.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/websocket.rs](codex-rs/app-server-transport/src/transport/remote_control/websocket.rs)
- [codex-rs/app-server/README.md](codex-rs/app-server/README.md)
- [codex-rs/app-server/src/bespoke_event_handling.rs](codex-rs/app-server/src/bespoke_event_handling.rs)
- [codex-rs/app-server/src/bin/exec_server.rs](codex-rs/app-server/src/bin/exec_server.rs)
- [codex-rs/app-server/src/in_process.rs](codex-rs/app-server/src/in_process.rs)
- [codex-rs/app-server/src/lib.rs](codex-rs/app-server/src/lib.rs)
- [codex-rs/app-server/src/message_processor.rs](codex-rs/app-server/src/message_processor.rs)
- [codex-rs/app-server/src/request_processors/initialize_processor.rs](codex-rs/app-server/src/request_processors/initialize_processor.rs)
- [codex-rs/app-server/src/request_processors/remote_control_processor.rs](codex-rs/app-server/src/request_processors/remote_control_processor.rs)
- [codex-rs/app-server/src/request_processors/remote_control_processor/remote_control_processor_tests.rs](codex-rs/app-server/src/request_processors/remote_control_processor/remote_control_processor_tests.rs)
- [codex-rs/app-server/tests/common/Cargo.toml](codex-rs/app-server/tests/common/Cargo.toml)
- [codex-rs/app-server/tests/common/lib.rs](codex-rs/app-server/tests/common/lib.rs)
- [codex-rs/app-server/tests/common/local_websocket_exec_server.rs](codex-rs/app-server/tests/common/local_websocket_exec_server.rs)
- [codex-rs/app-server/tests/common/rpc_delay.rs](codex-rs/app-server/tests/common/rpc_delay.rs)
- [codex-rs/app-server/tests/common/rpc_delay_tests.rs](codex-rs/app-server/tests/common/rpc_delay_tests.rs)
- [codex-rs/app-server/tests/common/test_app_server.rs](codex-rs/app-server/tests/common/test_app_server.rs)
- [codex-rs/app-server/tests/suite/v2/auto_env.rs](codex-rs/app-server/tests/suite/v2/auto_env.rs)
- [codex-rs/app-server/tests/suite/v2/command_exec.rs](codex-rs/app-server/tests/suite/v2/command_exec.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket_unix.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket_unix.rs)
- [codex-rs/app-server/tests/suite/v2/initialize.rs](codex-rs/app-server/tests/suite/v2/initialize.rs)
- [codex-rs/app-server/tests/suite/v2/mod.rs](codex-rs/app-server/tests/suite/v2/mod.rs)
- [codex-rs/app-server/tests/suite/v2/remote_control.rs](codex-rs/app-server/tests/suite/v2/remote_control.rs)
- [codex-rs/app-server/tests/suite/v2/thread_name_websocket.rs](codex-rs/app-server/tests/suite/v2/thread_name_websocket.rs)
- [codex-rs/cli/src/doctor/thread_inventory.rs](codex-rs/cli/src/doctor/thread_inventory.rs)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__esc_interrupt_goal_paused_footer@windows.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__esc_interrupt_goal_paused_footer@windows.snap)
- [codex-rs/utils/pty/Cargo.toml](codex-rs/utils/pty/Cargo.toml)
- [codex-rs/utils/pty/src/win/conpty.rs](codex-rs/utils/pty/src/win/conpty.rs)
- [codex-rs/utils/pty/src/win/mod.rs](codex-rs/utils/pty/src/win/mod.rs)
- [codex-rs/utils/pty/src/win/procthreadattr.rs](codex-rs/utils/pty/src/win/procthreadattr.rs)
- [codex-rs/utils/pty/src/win/psuedocon.rs](codex-rs/utils/pty/src/win/psuedocon.rs)
- [codex-rs/utils/pty/src/windows_input.rs](codex-rs/utils/pty/src/windows_input.rs)
- [codex-rs/utils/pty/src/windows_input_tests.rs](codex-rs/utils/pty/src/windows_input_tests.rs)
- [third_party/wezterm/LICENSE](third_party/wezterm/LICENSE)

</details>



The Open Interpreter App Server provides a multi-transport JSON-RPC 2.0 interface for interacting with the core agent logic. It supports stdio, WebSockets, Unix domain sockets, and an in-process embedding mode, allowing various clients (CLI, TUI, and external IDEs) to manage threads, stream turns, and handle tool execution approvals.

## Message Processing Architecture

The `MessageProcessor` is the central dispatch hub of the app-server. It receives `JSONRPCRequest` messages from the transport layer, validates them, and routes them to specific API handlers.

### Key Components

- **`MessageProcessor`**: Coordinates the lifecycle of requests, managing authentication state and dispatching to specialized sub-processors like `ThreadRequestProcessor` and `TurnRequestProcessor` [codex-rs/app-server/src/message_processor.rs:102-128]().
- **`ConnectionSessionState`**: Tracks per-connection state, including whether the session has been initialized, experimental API enablement, and notification opt-outs [codex-rs/app-server/src/message_processor.rs:131-144]().
- **`OutgoingMessageSender`**: Manages the routing of responses and notifications back to the correct client connections. It ensures that messages are queued for the correct `ConnectionId` [codex-rs/app-server/src/message_processor.rs:103-103]().
- **`RequestContext`**: Encapsulates the tracing span and `ConnectionRequestId` for an active request to ensure logs and telemetry are correlated [codex-rs/app-server/src/outgoing_message.rs:20-21]().

### Request Dispatch Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant T as Transport (WS/Stdio/UDS)
    participant MP as MessageProcessor
    participant TRP as ThreadRequestProcessor
    participant TM as ThreadManager

    C->>T: JSON-RPC Request (e.g., thread/start)
    T->>MP: TransportEvent::IncomingMessage
    MP->>MP: deserialize_client_request()
    MP->>MP: Check initialized()
    MP->>TRP: handle_thread_start()
    TRP->>TM: start_thread()
    TM-->>TRP: Thread Object
    TRP-->>MP: Result<ThreadStartResponse>
    MP->>T: JSONRPCResponse
    T-->>C: JSON-RPC Response
```
Sources: [codex-rs/app-server/src/message_processor.rs:91-100](), [codex-rs/app-server/src/message_processor.rs:160-168](), [codex-rs/app-server/src/message_processor.rs:102-128]()

## Transport Layer

The server supports multiple transport implementations managed by the `AppServerTransport` logic.

| Transport | Implementation | Use Case |
| :--- | :--- | :--- |
| **Stdio** | `start_stdio_connection` | Default for `codex-rs` spawned as a subprocess; uses newline-delimited JSON [codex-rs/app-server/README.md:26-26](). |
| **WebSocket** | `start_websocket_acceptor` | Remote connections; serves health probes at `/readyz` and `/healthz` [codex-rs/app-server/README.md:27-35](). |
| **Unix Socket** | `start_control_socket_acceptor` | Local daemon control-plane communication via `$CODEX_HOME/app-server-control/app-server-control.sock` [codex-rs/app-server/README.md:28-28](). |
| **In-Process** | `in_process::start` | Direct embedding in Rust TUIs to avoid IPC overhead [codex-rs/app-server/src/lib.rs:104-104](). |

### Connection Management
Each connection is assigned a unique `ConnectionId`. The server maintains a `ConnectionSessionState` for every active link, tracking `experimental_api_enabled` and `opted_out_notification_methods` [codex-rs/app-server/src/message_processor.rs:131-144](). When request ingress is saturated, the server rejects new requests with JSON-RPC error code `-32001` [codex-rs/app-server/README.md:51-53]().

Sources: [codex-rs/app-server/README.md:20-54](), [codex-rs/app-server/src/message_processor.rs:131-158]()

## In-Process Embedding

The `in_process` module allows the app-server to run within the same process as the caller, replacing network sockets with bounded memory channels (`mpsc`). This is primarily used by the TUI and `exec` mode.

### Implementation Details
- **Handshake**: The `start` function automatically performs the `initialize` handshake internally before returning a handle to the caller [codex-rs/app-server/src/in_process.rs:11-12]().
- **Backpressure**: Channels use `CHANNEL_CAPACITY` (default 128). If the client lags, the server emits `InProcessServerEvent::Lagged` [codex-rs/app-server/src/lib.rs:34-34]().

### Code-to-Entity Mapping (In-Process)

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserRequest["User starts a thread"]
    end

    subgraph "Code Entity Space"
        ClientHandle["InProcessClientHandle (in_process.rs)"]
        MsgProc["MessageProcessor (message_processor.rs)"]
        TRP["ThreadRequestProcessor (request_processors/thread_processor.rs)"]
        
        ClientHandle -- "request(ClientRequest::ThreadStart)" --> MsgProc
        MsgProc -- "dispatch to" --> TRP
        TRP -- "Result<ThreadStartResponse>" --> MsgProc
        MsgProc -- "mpsc::Sender<OutgoingEnvelope>" --> ClientHandle
    end
```
Sources: [codex-rs/app-server/src/in_process.rs:11-12](), [codex-rs/app-server/src/message_processor.rs:124-124]()

## Message Protocol (v2)

The server uses JSON-RPC 2.0. The protocol is strictly typed and can be exported as TypeScript or JSON Schema.

- **`ClientRequest`**: Messages from client to server (e.g., `initialize`, `thread/start`, `turn/start`) [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json:202-205]().
- **`ServerNotification`**: Messages from server to client (e.g., `item/started`, `turn/completed`, `agent/message/delta`) [codex-rs/app-server/README.md:79-81]().
- **`ServerRequest`**: Server-initiated requests that require client responses, such as `CommandExecutionRequestApproval` [codex-rs/app-server/src/bespoke_event_handling.rs:19-20]().

### System Entity Map

```mermaid
graph TD
    subgraph "App Server Core"
        MP["MessageProcessor"]
        OS["OutgoingMessageSender"]
        BEH["BespokeEventHandling"]
    end

    subgraph "Transport Implementations"
        WS["start_websocket_acceptor"]
        STD["start_stdio_connection"]
        UDS["start_control_socket_acceptor"]
        IP["in_process::start"]
    end

    subgraph "Protocol Objects"
        CR["ClientRequest (common.rs)"]
        SN["ServerNotification (common.rs)"]
        SR["ServerRequestPayload (bespoke_event_handling.rs)"]
    end

    WS & STD & UDS & IP -- "JSONRPCRequest" --> MP
    MP -- "Process" --> BEH
    BEH -- "Notify/Request" --> OS
    OS -- "JSONRPCNotification/Request" --> WS & STD & UDS & IP
```
Sources: [codex-rs/app-server/src/lib.rs:44-48](), [codex-rs/app-server/src/message_processor.rs:102-128](), [codex-rs/app-server-protocol/src/protocol/common.rs:194-200]()

## Tracing and Correlation

The app-server implementation allows for tracing propagation across the JSON-RPC boundary.

- **`W3cTraceContext`**: Captured from incoming messages to link client-side spans with server-side processing [codex-rs/app-server/src/message_processor.rs:75-75]().
- **Correlation**: Server-initiated requests (like `CommandExecutionRequestApprovalParams`) use `callId` to correlate events across the stream [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json:34-40]().

Sources: [codex-rs/app-server/src/message_processor.rs:75-75](), [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json:34-40]()

---

# Page: Daemon Lifecycle and Remote Mode

# Daemon Lifecycle and Remote Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server-protocol/src/protocol/v2/remote_control.rs](codex-rs/app-server-protocol/src/protocol/v2/remote_control.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/enroll.rs](codex-rs/app-server-transport/src/transport/remote_control/enroll.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/mod.rs](codex-rs/app-server-transport/src/transport/remote_control/mod.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/protocol.rs](codex-rs/app-server-transport/src/transport/remote_control/protocol.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/tests.rs](codex-rs/app-server-transport/src/transport/remote_control/tests.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/tests/pairing_tests.rs](codex-rs/app-server-transport/src/transport/remote_control/tests/pairing_tests.rs)
- [codex-rs/app-server-transport/src/transport/remote_control/websocket.rs](codex-rs/app-server-transport/src/transport/remote_control/websocket.rs)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/request_processors/remote_control_processor.rs](codex-rs/app-server/src/request_processors/remote_control_processor.rs)
- [codex-rs/app-server/src/request_processors/remote_control_processor/remote_control_processor_tests.rs](codex-rs/app-server/src/request_processors/remote_control_processor/remote_control_processor_tests.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/app-server/tests/suite/v2/remote_control.rs](codex-rs/app-server/tests/suite/v2/remote_control.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)

</details>



The Open Interpreter `app-server` functions as a long-lived daemon (background process) that manages the execution environment, state persistence, and model communication for various frontends (CLI, VS Code extension, etc.). It supports local operation via Unix sockets/stdio and remote operation via WebSockets.

## Daemon Lifecycle

The `app-server` daemon is managed through the `interpreter` (or `codex`) CLI. It utilizes a lockfile mechanism to ensure only one instance manages the `$CODEX_HOME` directory at a time.

### Startup: Cold vs Warm
The daemon can be started in two primary modes:
1.  **Cold Start**: Triggered when no daemon is running. The process initializes the `ThreadManager`, loads the `Config`, and binds to the specified transport.
2.  **Warm Start (Reconnect)**: If a daemon is already running, subsequent CLI commands (like `interpreter chat`) attempt to connect to the existing daemon's control socket rather than spawning a new process.

### Lockfile and Health Probing
The daemon manages its lifecycle using a control directory.
*   **Unix Socket**: The primary local control plane is typically a Unix Domain Socket (UDS) managed by the `uds` crate [codex-rs/Cargo.toml:128-128]().
*   **Health Checks**: The server supports health probing to ensure liveness and readiness.
*   **Termination**: The `interpreter kill` command (implemented via the CLI) sends a termination signal to the process identified in the lockfile or closes the active socket. The `LifecycleCommand` enum in the daemon crate handles these operations [codex-rs/cli/src/main.rs:9-9]().

### Connection Handshake
Every new connection to the daemon must follow a strict initialization sequence defined in the `app-server-protocol`:
1.  **`initialize` Request**: Client sends metadata (name, version, capabilities) [codex-rs/app-server-protocol/src/protocol/v2/remote_control.rs:1-10]().
2.  **`initialized` Notification**: Client acknowledges the server's initialization response.
3.  **Validation**: Any request sent before this handshake is rejected with a JSON-RPC error.

**Sources:** [codex-rs/cli/src/main.rs:8-10](), [codex-rs/app-server-protocol/src/protocol/v2/remote_control.rs:1-20]()

## Remote Mode and WebSocket Transport

The `app-server` can be exposed over the network using the `--listen` flag. This allows remote clients to drive the interpreter over a persistent WebSocket connection.

### Security and Authentication
Because remote access provides shell execution capabilities, the server implements several authentication layers:
*   **Capability Tokens**: A static high-entropy token verified via SHA-256 hash or file.
*   **Remote Control Mode**: The daemon supports a specific `RemoteControlMode` for managing these connections [codex-rs/cli/src/main.rs:10-10]().
*   **Enrollment**: The `enroll.rs` module handles the process of pairing a new remote controller with the daemon [codex-rs/app-server-transport/src/transport/remote_control/enroll.rs:1-10]().

### Transport Architecture
The `app-server` supports multiple concurrent transports, managed by the `app-server-transport` crate [codex-rs/Cargo.toml:13-13]().

| Transport | URI Scheme | Usage |
| :--- | :--- | :--- |
| **Stdio** | `stdio://` | Default CLI usage [codex-rs/cli/src/main.rs:209-210]() |
| **Unix Socket** | `unix://` | Local control plane via UDS [codex-rs/Cargo.toml:128-128]() |
| **WebSocket** | `ws://` | Remote/Networked mode via `tokio-tungstenite` [codex-rs/core/Cargo.toml:118-118]() |

**Sources:** [codex-rs/cli/src/main.rs:10-10](), [codex-rs/app-server-transport/src/transport/remote_control/mod.rs:1-15](), [codex-rs/Cargo.toml:13-16]()

## Data Flow: Client to Daemon

The following diagram illustrates the interaction between a client and the `app-server` daemon, mapping protocol concepts to core logic.

**Daemon Communication Flow**
```mermaid
sequenceDiagram
    participant Client as "Remote Client / CLI"
    participant Transport as "WebSocket / Stdio"
    participant Processor as "CodexMessageProcessor"
    participant TM as "ThreadManager"

    Client->>Transport: Connect
    Client->>Processor: method: "initialize" (InitializeParams)
    Processor-->>Client: result: { capabilities, platformOs }
    
    Note over Client, TM: Handshake Complete
    
    Client->>Processor: method: "thread/start"
    Processor->>TM: NewThread [codex-rs/core/src/lib.rs:121-121]
    TM-->>Processor: CodexThread Instance [codex-rs/core/src/lib.rs:28-28]
    Processor-->>Client: result: { threadId: "..." }
    
    Client->>Processor: method: "turn/start"
    Processor->>TM: start_turn()
    loop Streaming
        TM-->>Processor: ResponseEvent [codex-rs/core/src/lib.rs:195-195]
        Processor-->>Client: notification: "item/delta"
    end
```
**Sources:** [codex-rs/core/src/lib.rs:28-124](), [codex-rs/app-server-protocol/src/protocol/v2/remote_control.rs:1-20]()

## Responses API Proxy

The `responses-api-proxy` is a specialized component that sits between the `app-server` and upstream Model Providers. It handles wire protocol translation and authentication.

### Key Functions
*   **Header Injection**: Injects API keys and organization headers into outgoing requests [codex-rs/core/src/lib.rs:192-193]().
*   **Protocol Translation**: Maps internal `ResponseEvent` types to provider-specific formats.
*   **Internal Routing**: The CLI includes a hidden subcommand `ResponsesApiProxy` to run this service [codex-rs/cli/src/main.rs:205-207]().

**Sources:** [codex-rs/cli/src/main.rs:205-207](), [codex-rs/core/src/lib.rs:190-196]()

## Implementation Detail: Message Processing

The `app-server` utilizes a central processing logic to route incoming JSON-RPC requests.

**Entity Mapping: Protocol to Code**
```mermaid
classDiagram
    class BootstrapOptions {
        +SocketAddr listen_addr
        +RemoteControlMode mode
    }
    class ThreadManager {
        +start_thread(StartThreadOptions)
        +resume_thread(ThreadId)
    }
    class CodexThread {
        +try_start_turn_if_idle()
        +stop_turn()
    }
    class RemoteControlCommand {
        +Enroll(EnrollArgs)
        +List()
    }

    BootstrapOptions --> ThreadManager : "Initializes"
    ThreadManager --> CodexThread : "Manages"
    RemoteControlCommand --> "enroll.rs" : "Dispatches"
```
**Sources:** [codex-rs/cli/src/main.rs:8-10](), [codex-rs/core/src/lib.rs:28-124](), [codex-rs/app-server-transport/src/transport/remote_control/enroll.rs:1-5]()

### Request Handling Logic
When a request is received:
1.  **Validation**: The transport layer validates the JSON-RPC structure using `app-server-protocol`.
2.  **Session Management**: The `ThreadManager` resolves the `ThreadId` to a `CodexThread` instance [codex-rs/core/src/lib.rs:117-124]().
3.  **Execution**: The thread processes the turn, interacting with the `ModelClient` to stream responses [codex-rs/core/src/lib.rs:190-191]().

**Sources:** [codex-rs/core/src/lib.rs:117-124](), [codex-rs/core/src/lib.rs:190-196]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mintignore](.mintignore)
- [codex-rs/config/src/config_toml.rs](codex-rs/config/src/config_toml.rs)
- [codex-rs/config/src/profile_toml.rs](codex-rs/config/src/profile_toml.rs)
- [codex-rs/config/src/schema.rs](codex-rs/config/src/schema.rs)
- [codex-rs/core-api/src/lib.rs](codex-rs/core-api/src/lib.rs)
- [codex-rs/core/config.schema.json](codex-rs/core/config.schema.json)
- [codex-rs/core/src/config/config_tests.rs](codex-rs/core/src/config/config_tests.rs)
- [codex-rs/core/src/config/mod.rs](codex-rs/core/src/config/mod.rs)
- [codex-rs/core/src/session/config_lock.rs](codex-rs/core/src/session/config_lock.rs)
- [codex-rs/features/src/feature_configs.rs](codex-rs/features/src/feature_configs.rs)
- [codex-rs/features/src/lib.rs](codex-rs/features/src/lib.rs)
- [codex-rs/features/src/tests.rs](codex-rs/features/src/tests.rs)
- [codex-rs/thread-manager-sample/src/main.rs](codex-rs/thread-manager-sample/src/main.rs)
- [docs-site/assets/open-interpreter-terminal-hero.png](docs-site/assets/open-interpreter-terminal-hero.png)
- [docs-site/terminal-index.mdx](docs-site/terminal-index.mdx)
- [docs/acp.md](docs/acp.md)
- [docs/app-server.md](docs/app-server.md)
- [docs/auto-review.md](docs/auto-review.md)
- [docs/config.md](docs/config.md)
- [docs/example-config.md](docs/example-config.md)
- [docs/github-action.md](docs/github-action.md)
- [docs/sdk.md](docs/sdk.md)
- [scripts/test-codex-sdk-compat.sh](scripts/test-codex-sdk-compat.sh)

</details>



The Open Interpreter configuration system is a multi-layered, hierarchical engine designed to resolve settings from a variety of sources ranging from hardcoded defaults to runtime CLI overrides. It manages everything from model selection and provider credentials to security sandboxing policies and experimental feature toggles.

## Layered Configuration Precedence

The effective configuration is resolved by merging layers in a specific order of precedence. Higher-precedence values override lower ones.

| Precedence | Source | Location / Method |
| :--- | :--- | :--- |
| 1 (Lowest) | Built-in Defaults | Hardcoded in the Rust core |
| 2 | System/Managed | Administrative or environment-specific defaults |
| 3 | User Config | `~/.openinterpreter/config.toml` [docs/config.md:6-11]() |
| 4 | Project Config | `.openinterpreter/config.toml` (if directory is trusted) [docs/config.md:13-17]() |
| 5 | Profile | Selected via `--profile <name>` [docs/config.md:60-73]() |
| 6 (Highest) | CLI Overrides | `-c key=value`, `--enable`, or dedicated flags [docs/config.md:19-30]() |

The system uses `ConfigLayerStack` to manage these levels and ensures that sensitive settings (like project-level overrides) are only applied if the directory is trusted [codex-rs/core/src/config/mod.rs:10-12]().

Sources: [docs/config.md:21-33](), [codex-rs/core/src/config/mod.rs:10-12]()

## Core Components

The configuration system is partitioned into three primary areas:

### 1. Config Struct and Schema
The `Config` struct in the core library is the central source of truth for a running session [codex-rs/core/src/config/mod.rs:176-200](). It is mirrored by `ConfigToml`, which defines the persistent disk format [codex-rs/config/src/config_toml.rs:152-160](). The system also maintains a formal JSON schema for validation and editor support.
*   **Key Fields:** `model`, `model_provider`, `sandbox_mode`, `approval_policy`, and `mcp_servers` [codex-rs/core/config.schema.json:155-185]().
*   **Validation:** The `ConfigToml` struct uses `schemars` to generate `config.schema.json` [codex-rs/config/src/config_toml.rs:54-57]().

For details, see [Config Struct and ConfigBuilder](#6.1).

### 2. Config Loader and Profiles
The `config_loader` handles the IO-heavy task of finding files on disk, resolving relative paths, and applying profiles.
*   **Profiles:** Named groups of settings defined in `[profiles.<name>]` sections of the TOML [docs/config.md:60-73]().
*   **Feature Flags:** Managed via the `Features` struct and `[features]` table, allowing granular control over subsystems like `memories`, `hooks`, or `unified_exec` [codex-rs/features/src/lib.rs:82-180]().

For details, see [Config Loader, Profiles, and Feature Flags](#6.2).

### 3. Model Providers and Harnesses
This subsystem maps abstract model names to specific API implementations.
*   **Providers:** Built-in support for OpenAI, Bedrock, Ollama, and LM Studio, with support for custom OpenAI-compatible endpoints [codex-rs/config/src/config_toml.rs:31-37]().
*   **Harnesses:** Compatibility modes (e.g., `claude-code`, `kimi-cli`) that reshape the agent's prompt and tool surface to match other AI interfaces [docs/config.md:133-148]().

For details, see [Model Providers and Harness Modes](#6.3).

## Data Flow: From File to Runtime

The following diagram illustrates how the `ConfigLoader` transforms static TOML files and CLI arguments into the active `Config` struct used by the `ThreadManager`.

### Configuration Resolution Flow
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        USER_TOML["~/.openinterpreter/config.toml"]
        PROJ_TOML[".openinterpreter/config.toml"]
        CLI_ARGS["--profile fast -c model=gpt-4"]
    end

    subgraph "Code Entity Space (Rust)"
        CL["codex_config::loader::load_config_layers_state"]
        CT["codex_config::config_toml::ConfigToml"]
        CP["codex_config::profile_toml::ConfigProfile"]
        CB["codex_core::config::ConfigBuilder"]
        CONF["codex_core::config::Config"]
        TM["codex_core::ThreadManager"]
    end

    USER_TOML --> CL
    PROJ_TOML --> CL
    CLI_ARGS --> CL
    
    CL --> CT
    CT -- "extract profile" --> CP
    CP --> CB
    CT --> CB
    CB -- "build()" --> CONF
    CONF --> TM
```
Sources: [codex-rs/core/src/config/mod.rs:10-33](), [codex-rs/config/src/config_toml.rs:152-160](), [codex-rs/thread-manager-sample/src/main.rs:133-153]()

## Feature Flag Architecture

Features are defined in the `codex-features` crate. Each feature has a `Stage` (UnderDevelopment, Experimental, Stable, Deprecated, or Removed) which dictates its visibility in the TUI `/experimental` menu and its default state [codex-rs/features/src/lib.rs:36-51]().

### Feature Lifecycle Mapping
```mermaid
graph LR
    subgraph "Feature Definitions (codex_features::Feature)"
        F_SHELL["Feature::ShellTool"]
        F_MEM["Feature::MemoryTool"]
        F_CODE["Feature::CodeMode"]
        F_UA["Feature::RuntimeMetrics"]
    end

    subgraph "Stages (codex_features::Stage)"
        STABLE["Stage::Stable"]
        EXP["Stage::Experimental"]
        DEV["Stage::UnderDevelopment"]
    end

    F_SHELL --> STABLE
    F_UA --> EXP
    F_MEM --> EXP
    F_CODE --> EXP
```
Sources: [codex-rs/features/src/lib.rs:36-51](), [codex-rs/features/src/lib.rs:83-140]()

## Security and Sandboxing Config

The configuration system enforces security through `sandbox_mode` and `approval_policy`. These settings determine whether the agent can write to the workspace, access the network, or execute commands without user confirmation [docs/config.md:47-52]().

*   **Managed Permissions:** Users can define named profiles in a `[permissions]` table to whitelist specific filesystem paths or network domains [codex-rs/config/src/config_toml.rs:8-9]().
*   **Enforcement:** The `Permissions` struct in the core library materializes these TOML settings into actionable policies for the execution environment [codex-rs/thread-manager-sample/src/main.rs:189-192]().

Sources: [codex-rs/core/src/config/mod.rs:104-113](), [codex-rs/config/src/config_toml.rs:180-185](), [docs/config.md:47-52]()

---

# Page: Config Struct and ConfigBuilder

# Config Struct and ConfigBuilder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-protocol/schema/json/v2/ConfigReadResponse.json](codex-rs/app-server-protocol/schema/json/v2/ConfigReadResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/ConfigRequirementsReadResponse.json](codex-rs/app-server-protocol/schema/json/v2/ConfigRequirementsReadResponse.json)
- [codex-rs/app-server-protocol/schema/typescript/v2/AppsDefaultConfig.ts](codex-rs/app-server-protocol/schema/typescript/v2/AppsDefaultConfig.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/Config.ts](codex-rs/app-server-protocol/schema/typescript/v2/Config.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/ConfigRequirements.ts](codex-rs/app-server-protocol/schema/typescript/v2/ConfigRequirements.ts)
- [codex-rs/app-server-protocol/src/protocol/v2/config.rs](codex-rs/app-server-protocol/src/protocol/v2/config.rs)
- [codex-rs/app-server/src/config_manager.rs](codex-rs/app-server/src/config_manager.rs)
- [codex-rs/app-server/src/config_manager_service.rs](codex-rs/app-server/src/config_manager_service.rs)
- [codex-rs/app-server/src/config_manager_service_tests.rs](codex-rs/app-server/src/config_manager_service_tests.rs)
- [codex-rs/app-server/src/request_processors/config_processor.rs](codex-rs/app-server/src/request_processors/config_processor.rs)
- [codex-rs/app-server/tests/suite/v2/config_rpc.rs](codex-rs/app-server/tests/suite/v2/config_rpc.rs)
- [codex-rs/config/Cargo.toml](codex-rs/config/Cargo.toml)
- [codex-rs/config/src/config_requirements.rs](codex-rs/config/src/config_requirements.rs)
- [codex-rs/config/src/config_toml.rs](codex-rs/config/src/config_toml.rs)
- [codex-rs/config/src/lib.rs](codex-rs/config/src/lib.rs)
- [codex-rs/config/src/loader/mod.rs](codex-rs/config/src/loader/mod.rs)
- [codex-rs/config/src/loader/tests.rs](codex-rs/config/src/loader/tests.rs)
- [codex-rs/config/src/profile_toml.rs](codex-rs/config/src/profile_toml.rs)
- [codex-rs/config/src/schema.rs](codex-rs/config/src/schema.rs)
- [codex-rs/config/src/state.rs](codex-rs/config/src/state.rs)
- [codex-rs/config/src/types.rs](codex-rs/config/src/types.rs)
- [codex-rs/config/src/types_tests.rs](codex-rs/config/src/types_tests.rs)
- [codex-rs/core-api/src/lib.rs](codex-rs/core-api/src/lib.rs)
- [codex-rs/core/config.schema.json](codex-rs/core/config.schema.json)
- [codex-rs/core/src/config/config_loader_tests.rs](codex-rs/core/src/config/config_loader_tests.rs)
- [codex-rs/core/src/config/config_tests.rs](codex-rs/core/src/config/config_tests.rs)
- [codex-rs/core/src/config/mod.rs](codex-rs/core/src/config/mod.rs)
- [codex-rs/core/src/session/config_lock.rs](codex-rs/core/src/session/config_lock.rs)
- [codex-rs/core/tests/suite/mcp_turn_metadata.rs](codex-rs/core/tests/suite/mcp_turn_metadata.rs)
- [codex-rs/features/src/feature_configs.rs](codex-rs/features/src/feature_configs.rs)
- [codex-rs/features/src/lib.rs](codex-rs/features/src/lib.rs)
- [codex-rs/features/src/tests.rs](codex-rs/features/src/tests.rs)
- [codex-rs/thread-manager-sample/src/main.rs](codex-rs/thread-manager-sample/src/main.rs)
- [codex-rs/tui/src/debug_config.rs](codex-rs/tui/src/debug_config.rs)

</details>



The configuration system in Open Interpreter is responsible for managing the diverse settings that govern agent behavior, model communication, security sandboxing, and user interface preferences. It utilizes a layered approach where settings from a global `config.toml` can be overridden by project-specific configurations, environment variables, and CLI arguments.

## The Config Struct

The `Config` struct is the primary runtime representation of the system's state. It is a consolidated object that merges various configuration sources into a single, validated entity used by the `Session` and `AgentControl` components.

### Key Fields and Sub-structures

The `Config` struct contains several critical sub-sections:

| Field | Type | Description |
| :--- | :--- | :--- |
| `model` | `Option<String>` | The identifier for the primary LLM (e.g., `gpt-4o`). [codex-rs/core/src/config/mod.rs:181-181]() |
| `cwd` | `AbsolutePathBuf` | The validated absolute path for the current working directory. [codex-rs/core/src/config/mod.rs:182-182]() |
| `sandbox_mode` | `SandboxMode` | Defines the isolation level (e.g., `None`, `WorkspaceWrite`, `Full`). [codex-protocol/src/config_types.rs:117-117]() |
| `mcp_servers` | `BTreeMap<String, McpServerConfig>` | Configured Model Context Protocol servers for external tools. [codex-config/src/config_toml.rs:179-182]() |
| `features` | `Features` | Resolved feature flags (e.g., `UnifiedExec`, `GhostCommit`). [codex-features/src/lib.rs:71-183]() |
| `permissions` | `Permissions` | The compiled security policy for filesystem and network access. [codex-rs/core/src/config/mod.rs:189-189]() |
| `tui` | `Tui` | Settings for the Terminal User Interface. [codex-config/src/types.rs:300-300]() |
| `agent` | `AgentConfig` | Configuration for agent behavior, including multi-agent settings. [codex-rs/core/src/config/mod.rs:191-191]() |
| `memories` | `MemoriesConfig` | Settings for the memory subsystem. [codex-config/src/types.rs:200-200]() |
| `otel` | `OtelConfig` | OpenTelemetry configuration for observability. [codex-config/src/types.rs:250-250]()

### Config Mapping: Natural Language to Code Entities

This diagram illustrates how configuration concepts expressed in the TOML schema map to the internal Rust entities.

**Configuration Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (TOML)"
        A["model"]
        B["mcp_servers"]
        C["features"]
        D["permissions"]
        E["tui"]
        F["agent"]
        G["memories"]
        H["otel"]
    end

    subgraph "Code Entity Space (Rust)"
        A1["ConfigToml::model"]
        B1["McpServerConfig"]
        C1["Features struct"]
        D1["Permissions struct"]
        E1["Tui struct"]
        F1["AgentConfig struct"]
        G1["MemoriesConfig struct"]
        H1["OtelConfig struct"]
        I1["Config struct"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    G --> G1
    H --> H1

    A1 --> I1
    B1 --> I1
    C1 --> I1
    D1 --> I1
    E1 --> I1
    F1 --> I1
    G1 --> I1
    H1 --> I1
```
Sources: [codex-config/src/config_toml.rs:154-300](), [codex-rs/core/src/config/mod.rs:176-250](), [codex-config/src/types.rs:300-300](), [codex-config/src/types.rs:200-200](), [codex-config/src/types.rs:250-250]()

## ConfigBuilder and Fluent API

The `ConfigBuilder` (often utilized via `Config::load_from_base_config_with_overrides`) provides a mechanism to programmatically construct a `Config` object while ensuring all paths are normalized and dependencies are resolved. The `ConfigBuilder` itself is not a distinct struct but rather a conceptual fluent API achieved through various functions and methods that progressively build up the `Config` object. The `ThreadConfigLoader` is a key component in this process. [codex-config/src/loader/mod.rs:100-100]()

### Initialization Flow
The system resolves the final configuration through a `ConfigLayerStack`, which orders sources by priority (e.g., CLI overrides > Project TOML > Global TOML).

1.  **Load Layers**: The `config_loader` reads `config.toml` from the user's home directory and the current project directory. [codex-config/src/loader/mod.rs:100-100]()
2.  **Apply Overrides**: `ConfigOverrides` are applied to the loaded TOML data. These typically come from CLI flags like `--model` or `--sandbox`. [codex-rs/core/src/config/mod.rs:137-145]()
3.  **Normalize Paths**: Relative paths for `cwd` and `model_instructions_file` are converted to `AbsolutePathBuf`. [codex-rs/core/src/config/mod.rs:182-182]()
4.  **Resolve Features**: Feature flags are normalized based on their dependencies (e.g., `CodeModeOnly` automatically enables `CodeMode`). [codex-features/src/tests.rs:117-122]()

**Config Construction Pipeline**
```mermaid
graph LR
    subgraph "Input Sources"
        Global["Global config.toml"]
        Project["Project config.toml"]
        CLI["ConfigOverrides (CLI)"]
        Env["Environment Variables"]
        Cloud["Cloud Config Bundle"]
    end

    subgraph "Processing"
        LayerStack["ConfigLayerStack"]
        Requirements["ConfigRequirements"]
        Overrides["ConfigOverrides"]
        Normalization["Path Normalization"]
        FeatureResolution["Feature Resolution"]
        Validation["Config Validation"]
    end

    subgraph "Output"
        FinalConfig["Config Struct"]
    end

    Global --> LayerStack
    Project --> LayerStack
    CLI --> Overrides
    Env --> LayerStack
    Cloud --> LayerStack

    LayerStack -- "Merged TOML" --> Requirements
    Requirements -- "Constraints" --> Validation
    Overrides -- "CLI/Programmatic" --> LayerStack
    LayerStack -- "Raw ConfigToml" --> Normalization
    Normalization -- "Normalized Paths" --> FeatureResolution
    FeatureResolution -- "Resolved Features" --> Validation
    Validation -- "Validated Config" --> FinalConfig
```
Sources: [codex-rs/core/src/config/mod.rs:1-100](), [codex-config/src/loader/mod.rs:100-100](), [codex-rs/core/src/config/config_tests.rs:134-149](), [codex-features/src/tests.rs:117-122]()

## ConfigToml Schema

The `ConfigToml` struct defines the serialization format for the configuration files. It uses `schemars` to generate a JSON schema, ensuring that the `config.toml` file remains valid and documented. The schema is defined in `codex-rs/core/config.schema.json`.

### Notable Sections
*   **`model`**: Controls the LLM selection and context window limits. [codex-config/src/config_toml.rs:155-178]()
*   **`permissions`**: Defines named profiles like `Managed`, `Disabled`, or custom profiles with specific filesystem and network rules. [codex-config/src/permissions_toml.rs:1-1]()
*   **`tui`**: Configures the terminal interface, including themes, status line items, and alternate screen behavior. [codex-config/src/types.rs:300-300]()
*   **`mcp_servers`**: Maps server names to their transport configurations (Stdio or HTTP). [codex-config/src/config_toml.rs:179-182]()
*   **`agents`**: Configuration for multi-agent systems, including `max_depth` and `max_threads`. [codex-config/src/config_toml.rs:200-200]()
*   **`memories`**: Settings for the memory subsystem, including `max_rollouts_per_startup` and `max_rollout_age_days`. [codex-config/src/types.rs:200-200]()
*   **`otel`**: OpenTelemetry configuration for metrics and traces. [codex-config/src/types.rs:250-250]()

### Feature Flags
Features are managed in a dedicated `codex-features` crate. They are categorized by `Stage`: `UnderDevelopment`, `Experimental`, `Stable`, `Deprecated`, or `Removed`. [codex-features/src/lib.rs:35-51]()

| Feature | Default | Stage | Description |
| :--- | :--- | :--- | :--- |
| `ShellTool` | `true` | `Stable` | Enable the default shell tool. [codex-features/src/lib.rs:85-86]() |
| `CodeMode` | `false` | `Experimental` | Enable JavaScript code mode backed by the in-process V8 runtime. [codex-features/src/lib.rs:93-94]() |
| `UnifiedExec` | `false` | `Experimental` | Use the single unified PTY-backed exec tool. [codex-features/src/lib.rs:99-100]() |
| `MemoryTool` | `false` | `Experimental` | Enable startup memory extraction and file-backed memory consolidation. [codex-features/src/lib.rs:136-137]() |
| `NetworkProxy` | `false` | `Experimental` | Start the managed network proxy for sandboxed sessions. [codex-features/src/lib.rs:144-145]()
| `MultiAgentV2` | `false` | `Experimental` | Enable task-path-based multi-agent routing. [codex-features/src/lib.rs:150-151]()
| `ToolSuggest` | `true` | `Stable` | Enable discoverable tool suggestions for apps. [codex-features/src/lib.rs:167-168]()
| `Plugins` | `false` | `Experimental` | Enable plugins. [codex-features/src/lib.rs:170-171]()

Sources: [codex-config/src/config_toml.rs:154-300](), [codex-features/src/lib.rs:35-171](), [codex-rs/core/config.schema.json:1-100](), [codex-config/src/types.rs:200-200](), [codex-config/src/types.rs:250-250]()

## Config Edits and Persistence

The `ConfigEdit` enum represents discrete mutations that can be persisted back to the `config.toml` file. This is used by the TUI to save user preferences (like theme selection) without overwriting comments or unrelated fields in the TOML file.

### Key Edit Operations
*   **`SetModel`**: Updates the active model. [codex-rs/core/src/config/edit.rs:28-31]()
*   **`SetPath`**: A generic operation to set a value at a dotted path (e.g., `tui.theme`). [codex-rs/core/src/config/edit.rs:68-71]()
*   **`ReplaceMcpServers`**: Overwrites the MCP server configuration table. [codex-rs/core/src/config/edit.rs:58-59]()

The `apply_blocking` function handles the atomic writing of these edits to the filesystem, ensuring configuration integrity. [codex-rs/core/src/config/edit.rs:83-101]()

Sources: [codex-rs/core/src/config/edit.rs:26-74](), [codex-rs/core/src/config/edit.rs:83-101]()

---

# Page: Config Loader, Profiles, and Feature Flags

# Config Loader, Profiles, and Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mintignore](.mintignore)
- [codex-rs/app-server-protocol/schema/json/v2/ConfigReadResponse.json](codex-rs/app-server-protocol/schema/json/v2/ConfigReadResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/ConfigRequirementsReadResponse.json](codex-rs/app-server-protocol/schema/json/v2/ConfigRequirementsReadResponse.json)
- [codex-rs/app-server-protocol/schema/typescript/v2/AppsDefaultConfig.ts](codex-rs/app-server-protocol/schema/typescript/v2/AppsDefaultConfig.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/Config.ts](codex-rs/app-server-protocol/schema/typescript/v2/Config.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/ConfigRequirements.ts](codex-rs/app-server-protocol/schema/typescript/v2/ConfigRequirements.ts)
- [codex-rs/app-server-protocol/src/protocol/v2/config.rs](codex-rs/app-server-protocol/src/protocol/v2/config.rs)
- [codex-rs/app-server/src/config_manager.rs](codex-rs/app-server/src/config_manager.rs)
- [codex-rs/app-server/src/config_manager_service.rs](codex-rs/app-server/src/config_manager_service.rs)
- [codex-rs/app-server/src/config_manager_service_tests.rs](codex-rs/app-server/src/config_manager_service_tests.rs)
- [codex-rs/app-server/src/request_processors/config_processor.rs](codex-rs/app-server/src/request_processors/config_processor.rs)
- [codex-rs/app-server/tests/suite/v2/config_rpc.rs](codex-rs/app-server/tests/suite/v2/config_rpc.rs)
- [codex-rs/config/Cargo.toml](codex-rs/config/Cargo.toml)
- [codex-rs/config/src/config_requirements.rs](codex-rs/config/src/config_requirements.rs)
- [codex-rs/config/src/config_toml.rs](codex-rs/config/src/config_toml.rs)
- [codex-rs/config/src/lib.rs](codex-rs/config/src/lib.rs)
- [codex-rs/config/src/loader/mod.rs](codex-rs/config/src/loader/mod.rs)
- [codex-rs/config/src/loader/tests.rs](codex-rs/config/src/loader/tests.rs)
- [codex-rs/config/src/profile_toml.rs](codex-rs/config/src/profile_toml.rs)
- [codex-rs/config/src/schema.rs](codex-rs/config/src/schema.rs)
- [codex-rs/config/src/state.rs](codex-rs/config/src/state.rs)
- [codex-rs/config/src/types.rs](codex-rs/config/src/types.rs)
- [codex-rs/config/src/types_tests.rs](codex-rs/config/src/types_tests.rs)
- [codex-rs/core-api/src/lib.rs](codex-rs/core-api/src/lib.rs)
- [codex-rs/core/config.schema.json](codex-rs/core/config.schema.json)
- [codex-rs/core/src/config/config_loader_tests.rs](codex-rs/core/src/config/config_loader_tests.rs)
- [codex-rs/core/src/config/config_tests.rs](codex-rs/core/src/config/config_tests.rs)
- [codex-rs/core/src/config/mod.rs](codex-rs/core/src/config/mod.rs)
- [codex-rs/core/src/session/config_lock.rs](codex-rs/core/src/session/config_lock.rs)
- [codex-rs/core/tests/suite/mcp_turn_metadata.rs](codex-rs/core/tests/suite/mcp_turn_metadata.rs)
- [codex-rs/features/src/feature_configs.rs](codex-rs/features/src/feature_configs.rs)
- [codex-rs/features/src/lib.rs](codex-rs/features/src/lib.rs)
- [codex-rs/features/src/tests.rs](codex-rs/features/src/tests.rs)
- [codex-rs/thread-manager-sample/src/main.rs](codex-rs/thread-manager-sample/src/main.rs)
- [codex-rs/tui/src/debug_config.rs](codex-rs/tui/src/debug_config.rs)
- [docs-site/assets/open-interpreter-terminal-hero.png](docs-site/assets/open-interpreter-terminal-hero.png)
- [docs-site/terminal-index.mdx](docs-site/terminal-index.mdx)
- [docs/acp.md](docs/acp.md)
- [docs/app-server.md](docs/app-server.md)
- [docs/auto-review.md](docs/auto-review.md)
- [docs/config.md](docs/config.md)
- [docs/example-config.md](docs/example-config.md)
- [docs/github-action.md](docs/github-action.md)
- [docs/sdk.md](docs/sdk.md)
- [scripts/test-codex-sdk-compat.sh](scripts/test-codex-sdk-compat.sh)

</details>



Open Interpreter utilizes a layered configuration system that merges global requirements, system-wide defaults, user preferences, and project-specific settings. This system is governed by a strict precedence hierarchy and includes a robust feature-flagging mechanism to gate experimental or restricted functionality.

## Layered Config Loading

The configuration system orchestrates the construction of the final `Config` object by merging multiple "layers" of configuration. This process is handled primarily by the `codex_config` crate and integrated into the core via the `Config` struct [codex-rs/core/src/config/mod.rs:154-154]().

### Precedence Hierarchy
Higher-precedence values override lower-precedence values. The effective configuration is derived from the following stack (lowest to highest precedence):

1.  **Built-in Defaults**: Hardcoded values within the codebase [docs/config.md:25-25]().
2.  **System/Managed Configuration**: System-level `config.toml` or admin-enforced policies [docs/config.md:26-26]().
3.  **User Config**: Located at `~/.openinterpreter/config.toml` [docs/config.md:6-10]().
4.  **Project Config**: Trusted project-specific settings in `.openinterpreter/config.toml` [docs/config.md:13-17]().
5.  **Selected Profile**: Named groups of settings activated via `--profile` [docs/config.md:60-79]().
6.  **CLI Overrides**: Runtime flags such as `-c`, `--enable`, or `--disable` [docs/config.md:81-93]().

### Cloud Requirements and Managed Policies
The `ConfigRequirements` struct defines mandatory constraints that override user preferences [codex-rs/config/src/config_requirements.rs:147-170](). These include `allowed_sandbox_modes`, `allowed_approval_policies`, and `network` constraints [codex-rs/config/src/config_requirements.rs:148-165](). Requirements are often loaded from a `requirements.toml` file or delivered via enterprise management systems [codex-rs/config/src/config_requirements.rs:29-53]().

### Thread Config Loader
The `ThreadConfigLoader` trait allows for dynamic configuration loading specific to a conversation thread [codex-rs/core/src/config/mod.rs:23-23](). This ensures that as threads are resumed or forked, they maintain or resolve the correct configuration context, including project trust keys [codex-rs/core/src/config/mod.rs:33-33]().

### Configuration Data Flow
The following diagram illustrates how raw TOML and remote data are transformed into the runtime `Config` struct.

**Data Flow: From Source to Config Entity**
```mermaid
graph TD
    subgraph Sources ["Natural Language / External Space"]
        TOML["config.toml (Filesystem)"]
        ENV["Environment Variables"]
        REQ["requirements.toml (Managed)"]
        CLI["CLI Arguments (-c key=val)"]
    end

    subgraph Entities ["Code Entity Space"]
        Loader["ConfigLayerStack (codex_config)"]
        TomlStruct["ConfigToml (config_toml.rs)"]
        Requirements["ConfigRequirements (config_requirements.rs)"]
        FinalConfig["Config (core/src/config/mod.rs)"]
    end

    TOML -->|Layered Loading| Loader
    REQ -->|Admin Constraints| Requirements
    CLI -->|Runtime Overrides| Loader
    
    Loader -->|Deserialize| TomlStruct
    TomlStruct -->|Validate & Merge| FinalConfig
    Requirements -->|Enforce Constraints| FinalConfig
```
Sources: [codex-rs/core/src/config/mod.rs:154-200](), [codex-rs/config/src/config_toml.rs:154-210](), [codex-rs/config/src/config_requirements.rs:147-170]()

---

## Profiles and Project Selection

Profiles allow users to switch between different execution environments quickly.

### Profile Definition
Profiles are defined under the `[profiles]` table in the configuration file [docs/config.md:60-73](). Each profile can override core settings like the model, reasoning effort, or sandbox mode.
```toml
[profiles.review]
model = "gpt-5.1-codex"
model_reasoning_effort = "high"
sandbox_mode = "read-only"
```
Sources: [docs/config.md:69-73](), [codex-rs/config/src/profile_toml.rs:9-9]()

### Project Trust
Open Interpreter implements a trust model for project-level configurations. Settings from a local `.openinterpreter/config.toml` are only loaded if the project is marked as trusted [docs/config.md:13-17](). The `project_trust_key` is used to identify and verify these directories [codex-rs/core/src/config/mod.rs:33-33]().

---

## Feature Flags and Resolution

Feature flags are managed in the `codex_features` crate, providing a centralized way to toggle functionality.

### The Features Struct
The `Features` struct tracks the state of all available flags [codex-rs/features/src/lib.rs:67-67](). It resolves flags based on:
1.  **Defaults**: Defined in the feature registry [codex-rs/features/src/tests.rs:18-28]().
2.  **Config**: The `[features]` table in `config.toml` [docs/config.md:99-110]().
3.  **Requirements**: Managed requirements can force features on or off [codex-rs/config/src/config_requirements.rs:157-157]().

### Feature Stages
Features are categorized into lifecycle stages [codex-rs/features/src/lib.rs:36-51]():
*   `UnderDevelopment`: Hidden and disabled by default.
*   `Experimental`: Visible in the TUI `/experimental` menu for user testing.
*   `Stable`: Fully supported and often enabled by default.
*   `Removed`: Kept as no-ops for backward compatibility [codex-rs/features/src/tests.rs:51-60]().

### Feature Dependency Resolution
The `normalize_dependencies()` function ensures logical consistency (e.g., `CodeModeOnly` automatically enables `CodeMode`) [codex-rs/features/src/tests.rs:117-124]().

**Feature Resolution Logic**
```mermaid
graph LR
    subgraph Registry ["codex_features/lib.rs"]
        F_Enum["Feature Enum (e.g. UnifiedExec)"]
        F_Stage["Stage (Stable/Experimental)"]
    end

    subgraph Resolution ["Features Struct"]
        Defaults["with_defaults()"]
        ApplyToml["FeaturesToml (Deserialized)"]
        Normalize["normalize_dependencies()"]
    end

    F_Enum --> Defaults
    F_Stage --> Defaults
    ApplyToml --> Normalize
    Defaults --> ApplyToml
    Normalize -->|"enabled(Feature::UnifiedExec)"| Runtime["Tool/Shell Logic"]
```
Sources: [codex-rs/features/src/lib.rs:83-180](), [codex-rs/features/src/tests.rs:117-124]()

---

## Debugging Configuration

The TUI provides a `/debug-config` view to inspect the effective configuration and its sources.

### Debug View Implementation
The `new_debug_config_output` function in `codex-rs/tui/src/debug_config.rs` generates a detailed view of the configuration state [codex-rs/tui/src/debug_config.rs:25-55]().

*   **Config Layer Stack**: Displays every loaded configuration source in precedence order [codex-rs/tui/src/debug_config.rs:83-114]().
*   **Requirements Resolution**: Shows which requirements are active and their origin (e.g., System vs MDM) [codex-rs/tui/src/debug_config.rs:120-175]().
*   **Runtime Proxy Status**: If a network proxy is active for the session, its HTTP and SOCKS addresses are displayed [codex-rs/tui/src/debug_config.rs:33-52]().

| Debug Component | Code Entity | Source File |
| :--- | :--- | :--- |
| Layer Rendering | `render_debug_config_lines` | [codex-rs/tui/src/debug_config.rs:83-86]() |
| Requirement Formatting | `requirement_line` | [codex-rs/tui/src/debug_config.rs:242-242]() |
| Sandbox Validation | `sandbox_mode_is_allowed_by_permissions` | [codex-rs/tui/src/debug_config.rs:57-73]() |

Sources: [codex-rs/tui/src/debug_config.rs:25-114](), [codex-rs/tui/src/debug_config.rs:120-200]()

---

# Page: Model Providers and Harness Modes

# Model Providers and Harness Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/tests/common/models_cache.rs](codex-rs/app-server/tests/common/models_cache.rs)
- [codex-rs/app-server/tests/suite/v2/account.rs](codex-rs/app-server/tests/suite/v2/account.rs)
- [codex-rs/aws-auth/BUILD.bazel](codex-rs/aws-auth/BUILD.bazel)
- [codex-rs/aws-auth/Cargo.toml](codex-rs/aws-auth/Cargo.toml)
- [codex-rs/aws-auth/src/config.rs](codex-rs/aws-auth/src/config.rs)
- [codex-rs/aws-auth/src/lib.rs](codex-rs/aws-auth/src/lib.rs)
- [codex-rs/aws-auth/src/signing.rs](codex-rs/aws-auth/src/signing.rs)
- [codex-rs/chat-wire-compat/src/client.rs](codex-rs/chat-wire-compat/src/client.rs)
- [codex-rs/codex-api/src/sse/anthropic.rs](codex-rs/codex-api/src/sse/anthropic.rs)
- [codex-rs/codex-api/tests/models_integration.rs](codex-rs/codex-api/tests/models_integration.rs)
- [codex-rs/core/src/compact_tests.rs](codex-rs/core/src/compact_tests.rs)
- [codex-rs/core/src/context_manager/updates.rs](codex-rs/core/src/context_manager/updates.rs)
- [codex-rs/core/src/harness/claude_code.rs](codex-rs/core/src/harness/claude_code.rs)
- [codex-rs/core/src/harness/deepseek_tui.rs](codex-rs/core/src/harness/deepseek_tui.rs)
- [codex-rs/core/src/harness/kimi_cli.rs](codex-rs/core/src/harness/kimi_cli.rs)
- [codex-rs/core/src/harness/kimi_code.rs](codex-rs/core/src/harness/kimi_code.rs)
- [codex-rs/core/src/harness/mini_swe_agent.rs](codex-rs/core/src/harness/mini_swe_agent.rs)
- [codex-rs/core/src/harness/minimal.rs](codex-rs/core/src/harness/minimal.rs)
- [codex-rs/core/src/harness/opencode.rs](codex-rs/core/src/harness/opencode.rs)
- [codex-rs/core/src/harness/pi.rs](codex-rs/core/src/harness/pi.rs)
- [codex-rs/core/src/harness/swe_agent.rs](codex-rs/core/src/harness/swe_agent.rs)
- [codex-rs/core/src/harness/terminus_2.rs](codex-rs/core/src/harness/terminus_2.rs)
- [codex-rs/core/src/harness/zcode.rs](codex-rs/core/src/harness/zcode.rs)
- [codex-rs/core/src/tools/handlers/harness_aliases.rs](codex-rs/core/src/tools/handlers/harness_aliases.rs)
- [codex-rs/core/src/tools/handlers/kimi_code_extra.rs](codex-rs/core/src/tools/handlers/kimi_code_extra.rs)
- [codex-rs/core/src/tools/handlers/view_image.rs](codex-rs/core/src/tools/handlers/view_image.rs)
- [codex-rs/core/tests/suite/model_switching.rs](codex-rs/core/tests/suite/model_switching.rs)
- [codex-rs/core/tests/suite/models_cache_ttl.rs](codex-rs/core/tests/suite/models_cache_ttl.rs)
- [codex-rs/core/tests/suite/permissions_messages.rs](codex-rs/core/tests/suite/permissions_messages.rs)
- [codex-rs/core/tests/suite/personality.rs](codex-rs/core/tests/suite/personality.rs)
- [codex-rs/core/tests/suite/remote_models.rs](codex-rs/core/tests/suite/remote_models.rs)
- [codex-rs/core/tests/suite/rmcp_client.rs](codex-rs/core/tests/suite/rmcp_client.rs)
- [codex-rs/core/tests/suite/truncation.rs](codex-rs/core/tests/suite/truncation.rs)
- [codex-rs/core/tests/suite/user_shell_cmd.rs](codex-rs/core/tests/suite/user_shell_cmd.rs)
- [codex-rs/core/tests/suite/view_image.rs](codex-rs/core/tests/suite/view_image.rs)
- [codex-rs/model-provider-info/src/lib.rs](codex-rs/model-provider-info/src/lib.rs)
- [codex-rs/model-provider-info/src/model_provider_info_tests.rs](codex-rs/model-provider-info/src/model_provider_info_tests.rs)
- [codex-rs/model-provider/Cargo.toml](codex-rs/model-provider/Cargo.toml)
- [codex-rs/model-provider/src/amazon_bedrock/auth.rs](codex-rs/model-provider/src/amazon_bedrock/auth.rs)
- [codex-rs/model-provider/src/amazon_bedrock/catalog.rs](codex-rs/model-provider/src/amazon_bedrock/catalog.rs)
- [codex-rs/model-provider/src/amazon_bedrock/mantle.rs](codex-rs/model-provider/src/amazon_bedrock/mantle.rs)
- [codex-rs/model-provider/src/amazon_bedrock/mod.rs](codex-rs/model-provider/src/amazon_bedrock/mod.rs)
- [codex-rs/model-provider/src/provider.rs](codex-rs/model-provider/src/provider.rs)
- [codex-rs/models-manager/src/config.rs](codex-rs/models-manager/src/config.rs)
- [codex-rs/models-manager/src/manager.rs](codex-rs/models-manager/src/manager.rs)
- [codex-rs/models-manager/src/manager_tests.rs](codex-rs/models-manager/src/manager_tests.rs)
- [codex-rs/models-manager/src/model_info.rs](codex-rs/models-manager/src/model_info.rs)
- [codex-rs/models-manager/src/model_info_tests.rs](codex-rs/models-manager/src/model_info_tests.rs)
- [codex-rs/protocol/src/openai_models.rs](codex-rs/protocol/src/openai_models.rs)

</details>



Open Interpreter supports a diverse ecosystem of AI models through a modular provider system and a specialized "harness" layer. This architecture allows the core agent to maintain a consistent internal logic while adapting its communication style, tool surface, and wire protocol to match specific model requirements or third-party compatibility modes.

## Model Providers

Model providers are the integration points between Open Interpreter's `ModelClient` and external LLM APIs. The `ModelProvider` trait [codex-rs/model-provider/src/provider.rs:102-102]() defines the interface for mapping API errors, resolving authentication, and providing model-specific metadata.

### Built-in Providers
Open Interpreter includes native support for several major providers via the `ModelProviderInfo` struct [codex-rs/model-provider-info/src/lib.rs:1-10]():
*   **OpenAI**: The default provider, supporting the standard Chat Completions and Assistants APIs.
*   **Bedrock**: AWS Bedrock integration implemented via `AmazonBedrockModelProvider` [codex-rs/model-provider/src/provider.rs:21-21](). It handles AWS-specific signature version 4 signing and specialized message formatting.
*   **Ollama**: Local model execution via the Ollama API, typically configured with a local `base_url`.
*   **LM Studio**: Local inference compatible with OpenAI-style endpoints.

### Provider Capabilities and Preferences
Each provider defines its own upper bounds for features and preferred models for internal sub-tasks [codex-rs/model-provider/src/provider.rs:34-49]():

| Preference / Capability | Description | Default / Example |
| :--- | :--- | :--- |
| `approval_review_preferred_model` | Model used for automatic safety reviews | `codex-auto-review` [codex-rs/model-provider/src/provider.rs:87-87]() |
| `memory_extraction_preferred_model` | Model used for Phase 1 memory extraction | `gpt-5.4-mini` [codex-rs/model-provider/src/provider.rs:91-91]() |
| `memory_consolidation_preferred_model`| Model used for Phase 2 memory consolidation | `gpt-5.4` [codex-rs/model-provider/src/provider.rs:95-95]() |
| `image_generation` | Whether the provider supports generating images | `true` [codex-rs/model-provider/src/provider.rs:37-37]() |

**Sources:** [codex-rs/model-provider/src/provider.rs:34-150](), [codex-rs/model-provider-info/src/lib.rs:1-20]()

## Wire APIs and Protocols

The `wire_api` setting determines how the `ModelClient` serializes requests and parses incoming streams. The system uses `ModelInfo` and `ModelPreset` structs to negotiate capabilities like image support (`input_modalities`), reasoning effort, and token limits [codex-rs/protocol/src/openai_models.rs:149-189]().

### Data Flow: From Request to Provider
The request pipeline bridges the high-level `CodexThread` logic to provider-specific network calls.

Title: Model Client Request Pipeline
```mermaid
graph TD
    subgraph "Core Agent Space [codex-rs/core]"
        A["CodexThread"] -- "submit_turn()" --> B["ModelClientSession"]
        B -- "construct_request()" --> C["ContextManager"]
    end

    subgraph "Provider Layer [codex-rs/model-provider]"
        C -- "ModelInfo + wire_api" --> D{"ModelProvider Dispatcher"}
        D -- "OpenAI-compatible" --> E["OpenAiModelsEndpoint"]
        D -- "AWS Bedrock" --> F["AmazonBedrockModelProvider"]
    end

    subgraph "External API"
        E -- "HTTPS SSE" --> G["API Endpoint"]
        F -- "Mantle / SigV4" --> G
    end
```
**Sources:** [codex-rs/model-provider/src/provider.rs:97-172](), [codex-rs/protocol/src/openai_models.rs:1-50](), [codex-rs/core/tests/suite/remote_models.rs:55-114]()

## Harness Modes

Harnesses are compatibility layers that "shape" the agent's surface. While the underlying engine remains Open Interpreter, a harness modifies the system prompt, tool definitions (via `HarnessAliasHandler`), and output formatting to emulate other coding assistants.

### Supported Harness IDs
*   **`native`**: The standard Open Interpreter experience.
*   **`claude-code`**: Emulates Anthropic's Claude Code, using specialized task states like `ClaudeTaskState` [codex-rs/core/src/tools/handlers/harness_aliases.rs:89-96]().
*   **`kimi-cli` / `kimi-code`**: Compatibility for Moonshot AI's Kimi interface, utilizing `KIMI_CLI_SYSTEM_PROMPT_TEMPLATE` [codex-rs/core/src/harness/kimi_cli.rs:30-30]().
*   **`qwen-code`**: Optimized for Alibaba's Qwen models.
*   **`swe-agent`**: Software engineering-focused harness using specialized toolsets [codex-rs/core/src/harness/swe_agent.rs:1-10]().
*   **`minimal`**: A stripped-back interface for low-latency environments [codex-rs/core/src/harness/minimal.rs:1-10]().

### Harness Tool Aliases
The `HarnessAliasHandler` enum maps high-level tool names to internal implementations, allowing different harnesses to use varied naming conventions for the same underlying capabilities (e.g., `Bash` vs `exec_shell`) [codex-rs/core/src/tools/handlers/harness_aliases.rs:99-142]().

**Sources:** [codex-rs/core/src/tools/handlers/harness_aliases.rs:1-187](), [codex-rs/core/src/harness/kimi_cli.rs:29-89]()

## Model Catalog and Metadata

The system maintains a catalog of known models through `ModelInfo` objects. This metadata controls UI behavior and agent logic.

### Key Metadata Fields
*   **`context_window`**: The default token limit (e.g., `272,000` for GPT-5.4 test models) [codex-rs/core/tests/suite/model_switching.rs:112-112]().
*   **`max_context_window`**: The absolute upper bound used to clamp user overrides [codex-rs/core/tests/suite/remote_models.rs:136-136]().
*   **`input_modalities`**: Defines support for `Text` or `Image` [codex-rs/protocol/src/openai_models.rs:182-203]().
*   **`reasoning_control`**: Specifies the UI control type: `Effort` (OpenAI-style), `ThinkingToggle`, or `ThinkingBudget` [codex-rs/protocol/src/openai_models.rs:167-179]().

### Metadata Association Map
The following diagram illustrates how model slugs in natural language map to code entities and capabilities.

Title: Model Metadata to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        M1["'gpt-5.3-codex'"]
        M2["'kimi-latest'"]
    end

    subgraph "Code Entity Space [codex-rs/protocol]"
        M1 --> P1["ModelInfo (slug: 'gpt-5.3-codex')"]
        M2 --> P2["ModelInfo (slug: 'kimi-latest')"]
        
        P1 --> C1["ConfigShellToolType::ShellCommand"]
        P2 --> C2["ReasoningControl::ThinkingToggle"]
        
        P1 --> R1["ReasoningEffort::Medium"]
        P2 --> R2["InputModality::Image"]
    end
```
**Sources:** [codex-rs/protocol/src/openai_models.rs:38-179](), [codex-rs/core/tests/suite/remote_models.rs:68-83](), [codex-rs/core/src/harness/kimi_cli.rs:70-87]()

## Truncation and Context Management

To prevent context overflow, Open Interpreter implements truncation and clamping policies.

*   **Tool Output Truncation**: Large tool outputs are truncated based on the `TruncationPolicyConfig` [codex-rs/protocol/src/openai_models.rs:109-109]().
*   **Context Clamping**: If a user configures a context window higher than the model's `max_context_window`, the runtime `TurnStarted` event reflects the clamped value [codex-rs/core/tests/suite/remote_models.rs:173-185]().
*   **Image Resizing**: The `ViewImageHandler` handles image inputs, ensuring they match model requirements (e.g., `high` vs `original` detail) before being sent to the provider [codex-rs/core/src/tools/handlers/view_image.rs:179-186]().

**Sources:** [codex-rs/core/tests/suite/remote_models.rs:127-185](), [codex-rs/core/src/tools/handlers/view_image.rs:1-203](), [codex-rs/protocol/src/openai_models.rs:109-115]()

---

# Page: Security: Sandboxing and Permissions

# Security: Sandboxing and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/config/src/permissions_toml.rs](codex-rs/config/src/permissions_toml.rs)
- [codex-rs/core/README.md](codex-rs/core/README.md)
- [codex-rs/core/src/config/permissions.rs](codex-rs/core/src/config/permissions.rs)
- [codex-rs/core/src/config/permissions_tests.rs](codex-rs/core/src/config/permissions_tests.rs)
- [codex-rs/core/src/exec_policy.rs](codex-rs/core/src/exec_policy.rs)
- [codex-rs/core/src/exec_policy_tests.rs](codex-rs/core/src/exec_policy_tests.rs)
- [codex-rs/core/src/landlock.rs](codex-rs/core/src/landlock.rs)
- [codex-rs/core/src/network_proxy_loader.rs](codex-rs/core/src/network_proxy_loader.rs)
- [codex-rs/core/src/network_proxy_loader_tests.rs](codex-rs/core/src/network_proxy_loader_tests.rs)
- [codex-rs/core/tests/suite/approvals.rs](codex-rs/core/tests/suite/approvals.rs)
- [codex-rs/core/tests/suite/exec.rs](codex-rs/core/tests/suite/exec.rs)
- [codex-rs/core/tests/suite/exec_policy.rs](codex-rs/core/tests/suite/exec_policy.rs)
- [codex-rs/linux-sandbox/Cargo.toml](codex-rs/linux-sandbox/Cargo.toml)
- [codex-rs/linux-sandbox/README.md](codex-rs/linux-sandbox/README.md)
- [codex-rs/linux-sandbox/src/bwrap.rs](codex-rs/linux-sandbox/src/bwrap.rs)
- [codex-rs/linux-sandbox/src/landlock.rs](codex-rs/linux-sandbox/src/landlock.rs)
- [codex-rs/linux-sandbox/src/launcher.rs](codex-rs/linux-sandbox/src/launcher.rs)
- [codex-rs/linux-sandbox/src/lib.rs](codex-rs/linux-sandbox/src/lib.rs)
- [codex-rs/linux-sandbox/src/linux_run_main.rs](codex-rs/linux-sandbox/src/linux_run_main.rs)
- [codex-rs/linux-sandbox/src/linux_run_main_tests.rs](codex-rs/linux-sandbox/src/linux_run_main_tests.rs)
- [codex-rs/linux-sandbox/tests/suite/landlock.rs](codex-rs/linux-sandbox/tests/suite/landlock.rs)
- [codex-rs/linux-sandbox/tests/suite/managed_proxy.rs](codex-rs/linux-sandbox/tests/suite/managed_proxy.rs)
- [codex-rs/protocol/src/permissions.rs](codex-rs/protocol/src/permissions.rs)
- [codex-rs/shell-command/src/bash.rs](codex-rs/shell-command/src/bash.rs)
- [codex-rs/shell-command/src/command_safety/is_dangerous_command.rs](codex-rs/shell-command/src/command_safety/is_dangerous_command.rs)
- [codex-rs/shell-command/src/command_safety/is_safe_command.rs](codex-rs/shell-command/src/command_safety/is_safe_command.rs)
- [codex-rs/shell-command/src/command_safety/mod.rs](codex-rs/shell-command/src/command_safety/mod.rs)
- [codex-rs/shell-command/src/command_safety/powershell_parser.ps1](codex-rs/shell-command/src/command_safety/powershell_parser.ps1)
- [codex-rs/shell-command/src/command_safety/powershell_parser.rs](codex-rs/shell-command/src/command_safety/powershell_parser.rs)
- [codex-rs/shell-command/src/command_safety/windows_dangerous_commands.rs](codex-rs/shell-command/src/command_safety/windows_dangerous_commands.rs)
- [codex-rs/shell-command/src/command_safety/windows_safe_commands.rs](codex-rs/shell-command/src/command_safety/windows_safe_commands.rs)
- [codex-rs/shell-command/src/parse_command.rs](codex-rs/shell-command/src/parse_command.rs)
- [codex-rs/shell-command/src/powershell.rs](codex-rs/shell-command/src/powershell.rs)

</details>



Open Interpreter (Codex) employs a multi-layered security model designed to safely execute arbitrary code generated by AI models. This model integrates filesystem isolation, network proxying, and a granular approval workflow that bridges natural language intent with low-level system enforcement.

## Security Architecture Overview

The security system is composed of three primary pillars: **Sandboxing** (OS-level isolation), **Exec Policy** (rule-based command filtering), and **Guardian** (human-in-the-loop approval).

### The Natural Language to Code Security Bridge

The following diagram illustrates how a user's natural language request is transformed into a secure, sandboxed execution entity within the Rust core.

**Diagram: Request to Sandboxed Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Request"] --> turn["TurnState"]
    end

    subgraph "DecisionEngine"
        turn --> EP["ExecPolicyManager"]
        EP -->|Decision| Guardian["Guardian/Approval Workflow"]
    end

    subgraph "CodeEntitySpace(codex-rs/core)"
        Guardian -->|Approved| EP_Params["ExecParams"]
        EP_Params --> PETC["process_exec_tool_call"]
        PETC --> CLS["codex-linux-sandbox"]
        PETC -->|Spawns| Child["OS Process (Child)"]
    end

    style EP fill:none,stroke-width:2px
    style PETC fill:none,stroke-width:2px
```
Sources: [codex-rs/core/src/exec_policy.rs:199-211](), [codex-rs/linux-sandbox/tests/suite/landlock.rs:171-197](), [codex-rs/core/tests/suite/approvals.rs:154-176]()

## Sandbox Modes and Enforcement

Open Interpreter supports multiple sandboxing backends depending on the host Operating System and the requested `PermissionProfile`.

*   **Linux**: Utilizes `Bubblewrap` (`bwrap`) for filesystem namespace isolation and `Landlock` for granular LSM-based path restrictions. The `codex-linux-sandbox` helper orchestrates these layers [codex-rs/linux-sandbox/src/linux_run_main.rs:147-158]().
*   **macOS**: Generates dynamic `Seatbelt` profiles (via `sandbox-exec`) to restrict file and network access [codex-rs/core/README.md:27-33]().
*   **Windows**: Leverages the `windows-sandbox-rs` crate to provide restricted-token or elevated isolation levels, supporting platform defaults like `C:\Windows` read access [codex-rs/core/README.md:72-80]().

The execution logic selects the appropriate backend based on the `FileSystemSandboxPolicy` and `NetworkSandboxPolicy` embedded within the `PermissionProfile` [codex-rs/protocol/src/permissions.rs:218-225]().

| Policy Kind | Description | Code Entity |
| :--- | :--- | :--- |
| **Restricted** | Default mode; isolated filesystem and network. | `FileSystemSandboxKind::Restricted` |
| **Unrestricted** | Full disk access within the current user context. | `FileSystemSandboxKind::Unrestricted` |
| **External** | Handled by an external sandbox provider. | `FileSystemSandboxKind::ExternalSandbox` |

For details, see [Linux Sandboxing (Bubblewrap and Landlock)](#7.2) and [macOS Seatbelt and Windows Sandbox](#7.3).

Sources: [codex-rs/protocol/src/permissions.rs:206-215](), [codex-rs/linux-sandbox/src/bwrap.rs:1-11](), [codex-rs/core/src/config/permissions.rs:70-97]()

## Exec Policy Engine

The `ExecPolicyManager` acts as a programmable gatekeeper. It evaluates commands against a set of `.rules` files before they are sent to the sandbox or the user for approval.

*   **Rule Matching**: Supports glob matching and prefix-based rules (e.g., `safe`, `unsafe`, `forbid`) parsed from `default.rules` [codex-rs/core/src/exec_policy.rs:12-19](), [codex-rs/core/src/exec_policy.rs:52-52]().
*   **Decision Logic**: If a command matches a `safe` rule, it may bypass manual approval. If it matches `forbid`, execution is blocked entirely.
*   **Dangerous Heuristics**: Includes `dangerous_command_match` checks for common shell escape sequences and destructive commands like `rm -rf` [codex-rs/core/src/exec_policy.rs:27-28](), [codex-rs/core/tests/suite/exec_policy.rs:98-118]().

For details, see [Exec Policy Engine](#7.1).

Sources: [codex-rs/core/src/exec_policy.rs:199-211](), [codex-rs/core/src/exec_policy.rs:53-100]()

## Guardian and Approval Workflow

The `Guardian` is the subsystem responsible for "Human-in-the-loop" security. When a tool (like `shell_command` or `apply_patch`) requires elevated permissions or violates a policy, the system generates an `ExecApprovalRequestEvent`.

**Diagram: Approval Entity Relationship**
```mermaid
classDiagram
    class ExecApprovalRequestEvent {
        +String call_id
        +String command
        +SandboxPermissions sandbox_permissions
        +Option~ExecPolicyAmendment~ amendment
    }
    class UnmatchedCommandContext {
        +AskForApproval approval_policy
        +PermissionProfile permission_profile
        +SandboxPermissions sandbox_permissions
    }
    class ReviewDecision {
        +Approved
        +Rejected
        +Escalated
    }
    UnmatchedCommandContext --> ExecApprovalRequestEvent : "Triggers"
    ExecApprovalRequestEvent --> ReviewDecision : "Produces"
```
Sources: [codex-rs/core/src/exec_policy.rs:122-129](), [codex-rs/core/tests/suite/approvals.rs:23-27]()

*   **Permission Profiles**: Built-in profiles include `:read-only`, `:workspace`, and `:danger-full-access` [codex-rs/core/src/config/permissions.rs:43-46]().
*   **Justification**: Models can provide a `justification` string for why they need to bypass the sandbox or access sensitive paths [codex-rs/core/tests/suite/approvals.rs:134-135]().
*   **TUI Overlay**: In interactive mode, these requests are rendered as blocking overlays requiring user confirmation via `AskForApproval` [codex-rs/core/src/exec_policy.rs:175-197]().

For details, see [Guardian and Approval Workflow](#7.4).

Sources: [codex-rs/core/src/config/permissions.rs:70-97](), [codex-rs/core/tests/suite/approvals.rs:20-29]()

---

# Page: Exec Policy Engine

# Exec Policy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/core/src/exec_policy.rs](codex-rs/core/src/exec_policy.rs)
- [codex-rs/core/src/exec_policy_tests.rs](codex-rs/core/src/exec_policy_tests.rs)
- [codex-rs/core/tests/suite/approvals.rs](codex-rs/core/tests/suite/approvals.rs)
- [codex-rs/core/tests/suite/exec_policy.rs](codex-rs/core/tests/suite/exec_policy.rs)
- [codex-rs/shell-command/src/bash.rs](codex-rs/shell-command/src/bash.rs)
- [codex-rs/shell-command/src/command_safety/is_dangerous_command.rs](codex-rs/shell-command/src/command_safety/is_dangerous_command.rs)
- [codex-rs/shell-command/src/command_safety/is_safe_command.rs](codex-rs/shell-command/src/command_safety/is_safe_command.rs)
- [codex-rs/shell-command/src/command_safety/mod.rs](codex-rs/shell-command/src/command_safety/mod.rs)
- [codex-rs/shell-command/src/command_safety/powershell_parser.ps1](codex-rs/shell-command/src/command_safety/powershell_parser.ps1)
- [codex-rs/shell-command/src/command_safety/powershell_parser.rs](codex-rs/shell-command/src/command_safety/powershell_parser.rs)
- [codex-rs/shell-command/src/command_safety/windows_dangerous_commands.rs](codex-rs/shell-command/src/command_safety/windows_dangerous_commands.rs)
- [codex-rs/shell-command/src/command_safety/windows_safe_commands.rs](codex-rs/shell-command/src/command_safety/windows_safe_commands.rs)
- [codex-rs/shell-command/src/parse_command.rs](codex-rs/shell-command/src/parse_command.rs)
- [codex-rs/shell-command/src/powershell.rs](codex-rs/shell-command/src/powershell.rs)

</details>



The **Exec Policy Engine** is a security subsystem responsible for evaluating shell commands and network requests against a set of predefined rules. It determines whether an action is `Safe` (auto-approved), `Unsafe` (requires user confirmation), or `Forbidden` (blocked entirely). This engine provides the logical decision-making layer that governs when sandboxes are invoked or when a user must be interrupted for permission.

## Overview and Implementation

The engine is primarily implemented across two crates: `codex-execpolicy` (core logic and rule parsing) and `codex-core` (the manager that integrates policies into the agent's turn lifecycle).

### Key Entities

| Entity | Role | Location |
| :--- | :--- | :--- |
| `Policy` | A collection of rules (Prefix, Network, Heuristics) used for evaluation. | [codex-rs/core/src/exec_policy.rs:17-17]() |
| `ExecPolicyManager` | Manages the active `Policy` in-memory using `ArcSwap` for thread-safe hot-reloading. | [codex-rs/core/src/exec_policy.rs:200-200]() |
| `Decision` | The result of a rule match: `Safe`, `Unsafe`, or `Forbidden`. | [codex-rs/core/src/exec_policy.rs:12-12]() |
| `RuleMatch` | Metadata about why a specific decision was reached (e.g., which prefix matched). | [codex-rs/core/src/exec_policy.rs:19-19]() |
| `ExecPolicyCommandOrigin` | Distinguishes between generic shell commands and PowerShell-specific lowering. | [codex-rs/core/src/exec_policy.rs:110-120]() |

### Data Flow: Command Evaluation

The engine analyzes commands by first tokenizing them and then checking for dangerous patterns or safe-listed prefixes.

**Command Evaluation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Show me the files in this dir'"]
    end

    subgraph "Code Entity Space"
        UserPrompt --> Agent["Agent / ToolHandler"]
        Agent -->|evaluate| EPM["ExecPolicyManager"]
        EPM -->|get_policy| P["Policy"]
        
        P -->|match| PR["Prefix Rules"]
        P -->|match| NR["Network Rules"]
        P -->|check| H["Heuristics"]
        
        H --> DC["dangerous_command_match"]
        H --> ISC["is_known_safe_command"]
        
        PR --> Eval["Evaluation"]
        NR --> Eval
        DC --> Eval
        ISC --> Eval
        
        Eval -->|Decision| Result["Safe | Unsafe | Forbidden"]
    end
```
Sources: [codex-rs/core/src/exec_policy.rs:199-212](), [codex-rs/shell-command/src/command_safety/is_dangerous_command.rs:19-21](), [codex-rs/shell-command/src/command_safety/is_safe_command.rs:12-12]()

## Policy Rules and Matching

Policies are defined using a custom DSL (stored in `.rules` files) and hardcoded heuristics.

### 1. Prefix Rules
Matches the start of a command string. This is the primary way to allow specific binaries (e.g., `ls`, `git status`) to run without prompts.
- **Safe**: Command executes immediately.
- **Unsafe**: User is prompted via the `Guardian` or TUI overlay.
- **Forbidden**: Command is blocked.

### 2. Network Rules
Governs outbound connections based on protocol and host.
- **Protocol**: `Tcp`, `Udp`. Defined in `NetworkRuleProtocol`. [codex-rs/core/src/exec_policy.rs:16-16]()
- **Match**: Supports glob matching for hostnames.

### 3. Heuristics (Dangerous vs. Safe)
The engine uses sophisticated parsing to detect intent:
- **Dangerous Commands**: `dangerous_command_match` identifies patterns like `rm -rf` (ForcedRm) even when hidden in subshells or `sudo`/`env` wrappers. [codex-rs/shell-command/src/command_safety/is_dangerous_command.rs:173-194]()
- **Safe Commands**: `is_known_safe_command` allow-lists read-only utilities like `cat`, `grep`, `pwd`, and `whoami`. [codex-rs/shell-command/src/command_safety/is_safe_command.rs:76-102]()
- **Git Safety**: Specific subcommands like `git status`, `log`, and `diff` are safe, while mutations are not. [codex-rs/shell-command/src/command_safety/is_safe_command.rs:175-185]()

Sources: [codex-rs/core/src/exec_policy.rs:52-99](), [codex-rs/shell-command/src/command_safety/is_dangerous_command.rs:9-14]()

## Windows and PowerShell Handling

Windows requires specialized handling due to the complexity of PowerShell ASTs. The engine uses a long-lived PowerShell process to parse scripts into an `argv`-like format for evaluation. [codex-rs/shell-command/src/command_safety/powershell_parser.rs:27-35]()

- **Safe PowerShell**: The engine allow-lists read-only cmdlets like `Get-ChildItem` and `Get-Content` but rejects commands containing side-effect cmdlets like `Set-Content` or `Remove-Item`. [codex-rs/shell-command/src/command_safety/windows_safe_commands.rs:157-173]()
- **AST Lowering**: The `powershell_parser.ps1` script flattens complex PowerShell ASTs into simple word sequences so the Rust engine can apply standard prefix rules. [codex-rs/shell-command/src/command_safety/powershell_parser.ps1:73-79]()

Sources: [codex-rs/shell-command/src/command_safety/windows_safe_commands.rs:8-17](), [codex-rs/shell-command/src/powershell.rs:78-83]()

## Policy Amendments

When a user approves an "Unsafe" command in the TUI, they can choose to "Always allow" that specific command prefix, creating a persistent **Amendment**.

1. **User Action**: User selects "Always allow" for a blocked/unsafe command.
2. **Persistence**: `ExecPolicyManager` uses `blocking_append_allow_prefix_rule` to write the new rule to the `default.rules` file. [codex-rs/core/src/exec_policy.rs:20-21]()
3. **Hot Reload**: The `ArcSwap<Policy>` is updated, making the rule effective immediately for the current session.

**Policy Amendment Workflow**
```mermaid
sequenceDiagram
    participant T as TUI / Guardian
    participant EPM as ExecPolicyManager
    participant P as Policy (In-Memory)
    participant FS as FileSystem (.rules)

    T->>EPM: User approved "Always allow git log"
    EPM->>FS: blocking_append_allow_prefix_rule("git log")
    FS-->>EPM: Success
    EPM->>P: Update ArcSwap<Policy>
    Note over P: Decision updated for future calls
```
Sources: [codex-rs/core/src/exec_policy.rs:20-22](), [codex-rs/core/src/exec_policy.rs:200-220]()

## Configuration and Hierarchy

The engine respects a layered configuration stack (User, Project, Session).

- **Rules Directory**: Rules are typically loaded from a `rules` directory, with `default.rules` being the primary entry point. [codex-rs/core/src/exec_policy.rs:50-52]()
- **Banned Prefixes**: A static list of `BANNED_PREFIX_SUGGESTIONS` (e.g., `sudo`, `python -c`, `bash -lc`) is used to suggest rules for commands that should generally be restricted. [codex-rs/core/src/exec_policy.rs:53-100]()
- **Inheritance**: `child_uses_parent_exec_policy` determines if a sub-agent or worker thread can reuse the parent's policy based on whether their config layers and "ignore rules" flags match. [codex-rs/core/src/exec_policy.rs:138-160]()

### Approval Rejection Reasons
If a policy requires approval but the configuration forbids it, the engine returns specific reasons:
- `PROMPT_CONFLICT_REASON`: Policy requires approval, but `AskForApproval` is set to `Never`. [codex-rs/core/src/exec_policy.rs:44-45]()
- `REJECT_RULES_APPROVAL_REASON`: Policy rule match requires approval, but granular rules approval is disabled. [codex-rs/core/src/exec_policy.rs:48-49]()

Sources: [codex-rs/core/src/exec_policy.rs:175-197](), [codex-rs/core/src/exec_policy.rs:138-160]()

---

# Page: Linux Sandboxing (Bubblewrap and Landlock)

# Linux Sandboxing (Bubblewrap and Landlock)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/command_exec.rs](codex-rs/app-server/src/command_exec.rs)
- [codex-rs/config/src/permissions_toml.rs](codex-rs/config/src/permissions_toml.rs)
- [codex-rs/core/README.md](codex-rs/core/README.md)
- [codex-rs/core/src/config/permissions.rs](codex-rs/core/src/config/permissions.rs)
- [codex-rs/core/src/config/permissions_tests.rs](codex-rs/core/src/config/permissions_tests.rs)
- [codex-rs/core/src/exec_tests.rs](codex-rs/core/src/exec_tests.rs)
- [codex-rs/core/src/landlock.rs](codex-rs/core/src/landlock.rs)
- [codex-rs/core/src/network_proxy_loader.rs](codex-rs/core/src/network_proxy_loader.rs)
- [codex-rs/core/src/network_proxy_loader_tests.rs](codex-rs/core/src/network_proxy_loader_tests.rs)
- [codex-rs/core/src/safety_tests.rs](codex-rs/core/src/safety_tests.rs)
- [codex-rs/core/tests/suite/exec.rs](codex-rs/core/tests/suite/exec.rs)
- [codex-rs/exec/tests/suite/sandbox.rs](codex-rs/exec/tests/suite/sandbox.rs)
- [codex-rs/linux-sandbox/Cargo.toml](codex-rs/linux-sandbox/Cargo.toml)
- [codex-rs/linux-sandbox/README.md](codex-rs/linux-sandbox/README.md)
- [codex-rs/linux-sandbox/src/bwrap.rs](codex-rs/linux-sandbox/src/bwrap.rs)
- [codex-rs/linux-sandbox/src/landlock.rs](codex-rs/linux-sandbox/src/landlock.rs)
- [codex-rs/linux-sandbox/src/launcher.rs](codex-rs/linux-sandbox/src/launcher.rs)
- [codex-rs/linux-sandbox/src/lib.rs](codex-rs/linux-sandbox/src/lib.rs)
- [codex-rs/linux-sandbox/src/linux_run_main.rs](codex-rs/linux-sandbox/src/linux_run_main.rs)
- [codex-rs/linux-sandbox/src/linux_run_main_tests.rs](codex-rs/linux-sandbox/src/linux_run_main_tests.rs)
- [codex-rs/linux-sandbox/tests/suite/landlock.rs](codex-rs/linux-sandbox/tests/suite/landlock.rs)
- [codex-rs/linux-sandbox/tests/suite/managed_proxy.rs](codex-rs/linux-sandbox/tests/suite/managed_proxy.rs)
- [codex-rs/protocol/src/permissions.rs](codex-rs/protocol/src/permissions.rs)
- [codex-rs/sandboxing/BUILD.bazel](codex-rs/sandboxing/BUILD.bazel)
- [codex-rs/sandboxing/Cargo.toml](codex-rs/sandboxing/Cargo.toml)
- [codex-rs/sandboxing/src/bwrap.rs](codex-rs/sandboxing/src/bwrap.rs)
- [codex-rs/sandboxing/src/bwrap_tests.rs](codex-rs/sandboxing/src/bwrap_tests.rs)
- [codex-rs/sandboxing/src/lib.rs](codex-rs/sandboxing/src/lib.rs)
- [codex-rs/sandboxing/src/manager.rs](codex-rs/sandboxing/src/manager.rs)
- [codex-rs/sandboxing/src/manager_tests.rs](codex-rs/sandboxing/src/manager_tests.rs)
- [codex-rs/sandboxing/src/seatbelt.rs](codex-rs/sandboxing/src/seatbelt.rs)
- [codex-rs/sandboxing/src/seatbelt_base_policy.sbpl](codex-rs/sandboxing/src/seatbelt_base_policy.sbpl)
- [codex-rs/sandboxing/src/seatbelt_network_policy.sbpl](codex-rs/sandboxing/src/seatbelt_network_policy.sbpl)
- [codex-rs/sandboxing/src/seatbelt_tests.rs](codex-rs/sandboxing/src/seatbelt_tests.rs)

</details>



Open Interpreter's Linux sandboxing architecture provides filesystem isolation and network restriction for code execution. It primarily utilizes `bubblewrap` (bwrap) for filesystem namespacing and `seccomp` for system call filtering, with a legacy fallback to the `Landlock` Linux Security Module (LSM).

## Overview of `codex-linux-sandbox`

The `codex-linux-sandbox` is a specialized helper executable (and library) responsible for orchestrating the sandbox environment on Linux systems [codex-rs/linux-sandbox/README.md:1-9](). It is invoked by the core agent when a tool call requires a sandboxed environment [codex-rs/core/src/landlock.rs:25-35]().

### Execution Stages
The sandbox setup occurs in two distinct stages to ensure that high-privilege operations (like mounting filesystems) are completed before tightening security via `seccomp` [codex-rs/linux-sandbox/src/linux_run_main.rs:142-146]().

1.  **Outer Stage (Bubblewrap):** The helper constructs the filesystem view using `bwrap`. It creates new user, PID, and (optionally) network namespaces [codex-rs/linux-sandbox/src/bwrap.rs:227-235]().
2.  **Inner Stage (Seccomp/Privileges):** The process re-executes itself inside the new namespace using the `--apply-seccomp-then-exec` flag [codex-rs/linux-sandbox/src/linux_run_main.rs:109-115](). It applies `PR_SET_NO_NEW_PRIVS` to prevent further privilege escalation and installs `seccomp` filters to restrict network access and sensitive syscalls [codex-rs/linux-sandbox/src/landlock.rs:42-68]().

### Natural Language to Code Entity Space: Execution Flow
The following diagram illustrates how a natural language request to run code translates into the Linux sandbox implementation.

| Natural Language Concept | Code Entity |
| :--- | :--- |
| "Run this code safely" | `process_exec_tool_call` [codex-rs/linux-sandbox/tests/suite/landlock.rs:187-197]() |
| "Sandbox Helper" | `codex-linux-sandbox` (Binary) [codex-rs/linux-sandbox/Cargo.toml:7-9]() |
| "Filesystem Rules" | `FileSystemSandboxPolicy` [codex-rs/protocol/src/permissions.rs:218-225]() |
| "Network Rules" | `NetworkSandboxPolicy` [codex-rs/protocol/src/permissions.rs:84-88]() |
| "Sandbox Logic" | `run_main()` [codex-rs/linux-sandbox/src/linux_run_main.rs:147-147]() |

```mermaid
graph TD
    User["User Command"] --> Core["codex-rs/core"]
    Core --> Exec["process_exec_tool_call()"]
    Exec --> Spawn["spawn_command_under_linux_sandbox()"]
    Spawn --> Helper["codex-linux-sandbox (binary)"]
    
    subgraph "codex-linux-sandbox"
        Helper --> Main["run_main()"]
        Main --> Bwrap["create_bwrap_command_args()"]
        Bwrap --> Stage1["Stage 1: bwrap (Namespaces/FS)"]
        Stage1 --> Stage2["Stage 2: apply_seccomp_then_exec()"]
        Stage2 --> Final["Final User Process"]
    end
```
Sources: [codex-rs/core/src/landlock.rs:22-35](), [codex-rs/linux-sandbox/src/linux_run_main.rs:147-158](), [codex-rs/linux-sandbox/src/bwrap.rs:227-235]()

---

## Filesystem Isolation with Bubblewrap

Bubblewrap is the default filesystem sandbox on Linux. It builds a private mount namespace for the sandboxed process [codex-rs/linux-sandbox/README.md:26-26]().

### Key Mechanisms
*   **Default Read-Only:** The entire filesystem is mounted as read-only by default using `--ro-bind / /` [codex-rs/linux-sandbox/README.md:51-51]().
*   **Writable Roots:** Specific directories granted `Write` access in the `FileSystemSandboxPolicy` are layered on top using `--bind` [codex-rs/linux-sandbox/src/bwrap.rs:5-6]().
*   **Sensitive Path Protection:** Subpaths like `.git`, `.agents`, and `.codex` are re-applied as read-only even if they reside within a writable root [codex-rs/linux-sandbox/src/bwrap.rs:6-7]().
*   **Path Specificity:** Overlapping entries are applied in order of specificity. For example, if `/repo` is writable but `/repo/a` is `Deny`, the denial wins [codex-rs/linux-sandbox/README.md:56-61]().

### Unreadable Globs
The sandbox supports "none" (denied) access via glob patterns. Before launching the sandbox, the helper expands these globs (preferring `ripgrep` if available) and masks matching files in bubblewrap [codex-rs/linux-sandbox/README.md:62-69](). Users can control the scan depth via `glob_scan_max_depth` [codex-rs/linux-sandbox/README.md:71-75]().

Sources: [codex-rs/linux-sandbox/src/bwrap.rs:1-11](), [codex-rs/linux-sandbox/README.md:51-61](), [codex-rs/protocol/src/permissions.rs:218-225]()

---

## Network Sandboxing and Seccomp

Network access is controlled by `NetworkSandboxPolicy` [codex-rs/protocol/src/permissions.rs:84-88]().

### Network Isolation Modes
1.  **Isolated:** Uses `--unshare-net` in bubblewrap to completely remove the host network namespace [codex-rs/linux-sandbox/src/bwrap.rs:91-92]().
2.  **Proxy-Only:** In managed mode, the helper unshares the network namespace but establishes a TCP->UDS->TCP routing bridge to allow traffic only to authorized endpoints [codex-rs/linux-sandbox/README.md:88-90]().
3.  **Full Access:** Retains the host network namespace [codex-rs/linux-sandbox/src/bwrap.rs:88-90]().

### Seccomp Filters
The function `install_network_seccomp_filter_on_current_thread` applies a BPF program that blocks socket-related syscalls (e.g., `connect`, `bind`, `accept`) when the policy is `Restricted` [codex-rs/linux-sandbox/src/landlock.rs:186-193](). It also blocks sensitive calls like `ptrace`, `process_vm_readv`, and `io_uring` to harden the sandbox [codex-rs/linux-sandbox/src/landlock.rs:179-184]().

Sources: [codex-rs/linux-sandbox/src/landlock.rs:165-193](), [codex-rs/linux-sandbox/src/bwrap.rs:87-98]()

---

## Landlock Integration (Legacy Fallback)

While bubblewrap is the primary driver, Landlock LSM support is maintained as a fallback [codex-rs/linux-sandbox/README.md:40-41]().

The `install_filesystem_landlock_rules_on_current_thread` function creates a Landlock ruleset that allows full read access but restricts write access to a list of `writable_roots` and `/dev/null` [codex-rs/linux-sandbox/src/landlock.rs:137-163](). 

**Limitation:** The legacy Landlock backend does not support restricted read-only access; it requires full-disk read access to function [codex-rs/linux-sandbox/src/landlock.rs:72-77]().

Sources: [codex-rs/linux-sandbox/src/landlock.rs:137-163](), [codex-rs/linux-sandbox/README.md:40-43]()

---

## Policies and Configuration

Sandboxing behavior is driven by policy structures defined in `codex-protocol`.

### `FileSystemSandboxPolicy`
Defines the `FileSystemSandboxKind` (Restricted, Unrestricted, or External) and a list of `FileSystemSandboxEntry` items [codex-rs/protocol/src/permissions.rs:218-225]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `kind` | `FileSystemSandboxKind` | Overall mode (e.g., Restricted) [codex-rs/protocol/src/permissions.rs:210-215]() |
| `entries` | `Vec<FileSystemSandboxEntry>` | List of path-to-access mappings [codex-rs/protocol/src/permissions.rs:224-224]() |

### `FileSystemAccessMode`
Determines the capability for a specific path [codex-rs/protocol/src/permissions.rs:118-124]():
*   `Read`: Read-only access.
*   `Write`: Read and write access.
*   `Deny`: No access (masked in the sandbox).

### Data Flow: Policy to Enforcement
```mermaid
classDiagram
    class PermissionProfile {
        +workspace_write()
        +read_only()
    }
    class FileSystemSandboxPolicy {
        +kind: FileSystemSandboxKind
        +entries: Vec<FileSystemSandboxEntry>
    }
    class BwrapArgs {
        +args: Vec<String>
        +preserved_files: Vec<File>
    }

    PermissionProfile ..> FileSystemSandboxPolicy : "to_runtime_permissions()"
    FileSystemSandboxPolicy --> BwrapArgs : "create_bwrap_command_args()"
    BwrapArgs --> LinuxSandboxHelper : "exec_bwrap()"
```
Sources: [codex-rs/protocol/src/permissions.rs:218-225](), [codex-rs/linux-sandbox/src/bwrap.rs:107-112](), [codex-rs/linux-sandbox/src/linux_run_main.rs:21-24]()

---

## Vendored Bubblewrap Fallback

To ensure portability, the `codex-linux-sandbox` helper includes logic to locate or provide `bwrap` [codex-rs/linux-sandbox/README.md:10-16]():

1.  **System Bwrap:** It first searches for `bwrap` on the system `PATH` (outside the CWD) [codex-rs/linux-sandbox/README.md:10-11]().
2.  **Compatibility Path:** If the system `bwrap` is too old to support the `--argv0` flag, the helper switches to a no-`--argv0` compatibility path [codex-rs/linux-sandbox/README.md:12-14]().
3.  **Vendored Fallback:** If no system `bwrap` is found, it falls back to the bundled `codex-resources/bwrap` binary [codex-rs/linux-sandbox/README.md:14-16](). A startup warning is issued in this case [codex-rs/linux-sandbox/README.md:17-18]().

Sources: [codex-rs/linux-sandbox/README.md:10-23](), [codex-rs/linux-sandbox/src/launcher.rs:25-26]()

---

# Page: macOS Seatbelt and Windows Sandbox

# macOS Seatbelt and Windows Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/command_exec.rs](codex-rs/app-server/src/command_exec.rs)
- [codex-rs/core/src/exec_tests.rs](codex-rs/core/src/exec_tests.rs)
- [codex-rs/core/src/safety_tests.rs](codex-rs/core/src/safety_tests.rs)
- [codex-rs/core/src/windows_sandbox.rs](codex-rs/core/src/windows_sandbox.rs)
- [codex-rs/core/tests/suite/windows_sandbox.rs](codex-rs/core/tests/suite/windows_sandbox.rs)
- [codex-rs/exec/tests/suite/sandbox.rs](codex-rs/exec/tests/suite/sandbox.rs)
- [codex-rs/sandboxing/BUILD.bazel](codex-rs/sandboxing/BUILD.bazel)
- [codex-rs/sandboxing/Cargo.toml](codex-rs/sandboxing/Cargo.toml)
- [codex-rs/sandboxing/src/bwrap.rs](codex-rs/sandboxing/src/bwrap.rs)
- [codex-rs/sandboxing/src/bwrap_tests.rs](codex-rs/sandboxing/src/bwrap_tests.rs)
- [codex-rs/sandboxing/src/lib.rs](codex-rs/sandboxing/src/lib.rs)
- [codex-rs/sandboxing/src/manager.rs](codex-rs/sandboxing/src/manager.rs)
- [codex-rs/sandboxing/src/manager_tests.rs](codex-rs/sandboxing/src/manager_tests.rs)
- [codex-rs/sandboxing/src/seatbelt.rs](codex-rs/sandboxing/src/seatbelt.rs)
- [codex-rs/sandboxing/src/seatbelt_base_policy.sbpl](codex-rs/sandboxing/src/seatbelt_base_policy.sbpl)
- [codex-rs/sandboxing/src/seatbelt_network_policy.sbpl](codex-rs/sandboxing/src/seatbelt_network_policy.sbpl)
- [codex-rs/sandboxing/src/seatbelt_tests.rs](codex-rs/sandboxing/src/seatbelt_tests.rs)
- [codex-rs/windows-sandbox-rs/BUILD.bazel](codex-rs/windows-sandbox-rs/BUILD.bazel)
- [codex-rs/windows-sandbox-rs/Cargo.toml](codex-rs/windows-sandbox-rs/Cargo.toml)
- [codex-rs/windows-sandbox-rs/build.rs](codex-rs/windows-sandbox-rs/build.rs)
- [codex-rs/windows-sandbox-rs/codex-windows-sandbox-setup.manifest](codex-rs/windows-sandbox-rs/codex-windows-sandbox-setup.manifest)
- [codex-rs/windows-sandbox-rs/src/acl.rs](codex-rs/windows-sandbox-rs/src/acl.rs)
- [codex-rs/windows-sandbox-rs/src/allow.rs](codex-rs/windows-sandbox-rs/src/allow.rs)
- [codex-rs/windows-sandbox-rs/src/audit.rs](codex-rs/windows-sandbox-rs/src/audit.rs)
- [codex-rs/windows-sandbox-rs/src/bin/command_runner/win.rs](codex-rs/windows-sandbox-rs/src/bin/command_runner/win.rs)
- [codex-rs/windows-sandbox-rs/src/bin/setup_main/win.rs](codex-rs/windows-sandbox-rs/src/bin/setup_main/win.rs)
- [codex-rs/windows-sandbox-rs/src/cap.rs](codex-rs/windows-sandbox-rs/src/cap.rs)
- [codex-rs/windows-sandbox-rs/src/conpty/mod.rs](codex-rs/windows-sandbox-rs/src/conpty/mod.rs)
- [codex-rs/windows-sandbox-rs/src/elevated/ipc_framed.rs](codex-rs/windows-sandbox-rs/src/elevated/ipc_framed.rs)
- [codex-rs/windows-sandbox-rs/src/elevated/runner_client.rs](codex-rs/windows-sandbox-rs/src/elevated/runner_client.rs)
- [codex-rs/windows-sandbox-rs/src/elevated/runner_pipe.rs](codex-rs/windows-sandbox-rs/src/elevated/runner_pipe.rs)
- [codex-rs/windows-sandbox-rs/src/elevated_impl.rs](codex-rs/windows-sandbox-rs/src/elevated_impl.rs)
- [codex-rs/windows-sandbox-rs/src/env.rs](codex-rs/windows-sandbox-rs/src/env.rs)
- [codex-rs/windows-sandbox-rs/src/identity.rs](codex-rs/windows-sandbox-rs/src/identity.rs)
- [codex-rs/windows-sandbox-rs/src/lib.rs](codex-rs/windows-sandbox-rs/src/lib.rs)
- [codex-rs/windows-sandbox-rs/src/logging.rs](codex-rs/windows-sandbox-rs/src/logging.rs)
- [codex-rs/windows-sandbox-rs/src/path_normalization.rs](codex-rs/windows-sandbox-rs/src/path_normalization.rs)
- [codex-rs/windows-sandbox-rs/src/process.rs](codex-rs/windows-sandbox-rs/src/process.rs)
- [codex-rs/windows-sandbox-rs/src/resolved_permissions.rs](codex-rs/windows-sandbox-rs/src/resolved_permissions.rs)
- [codex-rs/windows-sandbox-rs/src/setup.rs](codex-rs/windows-sandbox-rs/src/setup.rs)
- [codex-rs/windows-sandbox-rs/src/setup_error.rs](codex-rs/windows-sandbox-rs/src/setup_error.rs)
- [codex-rs/windows-sandbox-rs/src/spawn_prep.rs](codex-rs/windows-sandbox-rs/src/spawn_prep.rs)
- [codex-rs/windows-sandbox-rs/src/token.rs](codex-rs/windows-sandbox-rs/src/token.rs)
- [codex-rs/windows-sandbox-rs/src/unified_exec/backends/elevated.rs](codex-rs/windows-sandbox-rs/src/unified_exec/backends/elevated.rs)
- [codex-rs/windows-sandbox-rs/src/unified_exec/backends/elevated_tests.rs](codex-rs/windows-sandbox-rs/src/unified_exec/backends/elevated_tests.rs)
- [codex-rs/windows-sandbox-rs/src/unified_exec/backends/legacy.rs](codex-rs/windows-sandbox-rs/src/unified_exec/backends/legacy.rs)
- [codex-rs/windows-sandbox-rs/src/unified_exec/backends/windows_common.rs](codex-rs/windows-sandbox-rs/src/unified_exec/backends/windows_common.rs)
- [codex-rs/windows-sandbox-rs/src/unified_exec/mod.rs](codex-rs/windows-sandbox-rs/src/unified_exec/mod.rs)
- [codex-rs/windows-sandbox-rs/src/winutil.rs](codex-rs/windows-sandbox-rs/src/winutil.rs)
- [codex-rs/windows-sandbox-rs/src/workspace_acl.rs](codex-rs/windows-sandbox-rs/src/workspace_acl.rs)
- [codex-rs/windows-sandbox-rs/src/wrapper.rs](codex-rs/windows-sandbox-rs/src/wrapper.rs)
- [codex-rs/windows-sandbox-rs/src/wrapper_tests.rs](codex-rs/windows-sandbox-rs/src/wrapper_tests.rs)

</details>



This page covers the platform-specific sandboxing implementations for macOS and Windows. These systems provide deep OS-level isolation for agent-executed code, complementing the cross-platform [Exec Policy Engine](7.1).

## macOS Seatbelt

The macOS sandbox implementation utilizes the **Seatbelt** (or `sandbox-exec`) framework. It works by generating a Scheme-like profile (`.sbpl`) that describes allowed and denied operations for a process.

### Profile Generation
Open Interpreter generates dynamic Seatbelt profiles based on the `SandboxPolicy` and the current working directory.

*   **Base Policy**: Every profile starts with `MACOS_SEATBELT_BASE_POLICY`, which includes essential system calls for language runtimes (e.g., CPU brand lookups for Node.js, POSIX shared memory for certain libraries) [codex-rs/sandboxing/src/seatbelt_tests.rs:3, 101-110]().
*   **Filesystem Rules**: The generator translates `FileSystemSandboxPolicy` entries into `(allow file-read*)` and `(allow file-write*)` rules. It specifically handles "unreadable roots" by using `(require-not (regex ...))` to carve out forbidden areas from broad allow rules [codex-rs/sandboxing/src/seatbelt_tests.rs:6-12, 188-210]().
*   **Network Rules**: If a proxy is enforced, the policy restricts outbound traffic to specific local ports (e.g., `localhost:43128`) while blocking blanket outbound access [codex-rs/sandboxing/src/seatbelt_tests.rs:126-162]().

### Execution Flow
1.  **Arguments Construction**: `create_seatbelt_command_args` builds the command line for `sandbox-exec -p <profile_text> <command>` [codex-rs/sandboxing/src/seatbelt_tests.rs:7, 55-62]().
2.  **Path Normalization**: Paths are normalized via `normalize_path_for_sandbox` to ensure they match the OS's expectation within the profile [codex-rs/sandboxing/src/seatbelt_tests.rs:10]().

**Sources:** [codex-rs/sandboxing/src/seatbelt_tests.rs:1-215](), [codex-rs/sandboxing/src/manager.rs:35-51]()

---

## Windows Sandbox (`windows-sandbox-rs`)

The Windows sandboxing system involves specialized user accounts, restricted tokens, and Windows Filtering Platform (WFP) management. It is orchestrated by the `codex-windows-sandbox` crate.

### Architecture: Setup and Execution
The system distinguishes between **Setup** (elevated/admin) and **Capture** (running the command).

| Component | Role | File |
| :--- | :--- | :--- |
| `run_elevated_setup` | Coordinates user creation, ACLs, and firewall rules via elevation. | [codex-rs/core/src/windows_sandbox.rs:148-170]() |
| `run_windows_sandbox_capture` | Handles launching commands under the sandbox user. | [codex-rs/windows-sandbox-rs/src/elevated_impl.rs:99-151]() |
| `ResolvedWindowsSandboxPermissions` | Resolves abstract permission profiles into Windows-specific paths. | [codex-rs/windows-sandbox-rs/src/resolved_permissions.rs:1-50]() |
| `Acl` | Modifies Discretionary Access Control Lists (DACLs). | [codex-rs/windows-sandbox-rs/src/acl.rs:134-151]() |

### Sandbox Users and Provisioning
Open Interpreter creates local system users for isolation:
*   `CodexSandboxOffline`: Used for restricted network environments [codex-rs/windows-sandbox-rs/src/setup.rs:44]().
*   `CodexSandboxOnline`: Used when broader network access is permitted [codex-rs/windows-sandbox-rs/src/setup.rs:45]().

The `run_elevated_provisioning_setup` function ensures these accounts exist and are hidden from the Windows login screen [codex-rs/core/src/windows_sandbox.rs:172-175](), [codex-rs/windows-sandbox-rs/src/lib.rs:188-190]().

### Windows Security Enforcement
The implementation uses several Windows-specific security primitives:
1.  **Restricted Tokens**: Commands are launched with a token that has limited SIDs and privileges, often including capability SIDs for specific workspace roots [codex-rs/windows-sandbox-rs/src/spawn_prep.rs:154-174]().
2.  **Capability SIDs**: Filesystem access is granted via Capability SIDs (`load_or_create_cap_sids`), allowing fine-grained access to specific directories [codex-rs/windows-sandbox-rs/src/cap.rs:1-30](), [codex-rs/windows-sandbox-rs/src/elevated_impl.rs:155-177]().
3.  **Firewall Isolation**: Outbound traffic is controlled by reconciling proxy firewall settings or preserving existing ones during launch [codex-rs/windows-sandbox-rs/src/lib.rs:38-45]().
4.  **Private Desktops**: To prevent the agent from interacting with the user's active UI, it can spawn processes on a separate, hidden desktop [codex-rs/windows-sandbox-rs/src/lib.rs:174-175](), [codex-rs/windows-sandbox-rs/src/elevated_impl.rs:16]().

### Windows Sandbox Data Flow
Title: Windows Sandbox Setup and Execution
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Run this code safely'"]
    end

    subgraph "Code Entity Space"
        AC[/"AgentControl"/]
        RS["run_elevated_setup"]
        EI["run_windows_sandbox_capture_for_permission_profile"]
        ACLS["apply_deny_read_acls"]
        PU["run_elevated_provisioning_setup"]
        CP["spawn_conpty_process_as_user"]

        AC --> RS
        RS --> PU
        RS --> ACLS
        AC --> EI
        EI --> CP
    end

    User -.-> AC
    PU -- "Create" --> SUser["Windows User: CodexSandboxOffline"]
    ACLS -- "Restrict Paths" --> DACL["NTFS DACL Update"]
    CP -- "Launch" --> WProc["Sandboxed ConPTY Process"]
```
**Sources:** [codex-rs/windows-sandbox-rs/src/elevated_impl.rs:99-151](), [codex-rs/windows-sandbox-rs/src/spawn_prep.rs:147-182](), [codex-rs/core/src/windows_sandbox.rs:148-175](), [codex-rs/windows-sandbox-rs/src/lib.rs:163-165]()

---

## Shell Escalation Protocol

The shell escalation protocol (often referred to as `unix_escalation`) provides a mechanism to intercept command execution within a shell and route it through the sandbox manager.

### Implementation Details
*   **Escalation Logic**: Before spawning a shell command, the system prepares a `SpawnContext` which includes resolved permissions and log directories [codex-rs/windows-sandbox-rs/src/spawn_prep.rs:44-56, 83-121]().
*   **IPC Framed Messages**: Communication between the host and the sandboxed runner uses a versioned framed protocol [codex-rs/windows-sandbox-rs/src/lib.rs:196-216]().
*   **Runner Transport**: The `spawn_runner_transport` orchestrates the connection to a `codex-command-runner` binary executing inside the sandbox [codex-rs/windows-sandbox-rs/src/unified_exec/backends/elevated.rs:46-63, 94-108]().

### Protocol Flow
Title: Windows Elevated Runner Protocol
```mermaid
sequenceDiagram
    participant Host as "App Server (Host)"
    participant Runner as "codex-command-runner (Sandbox)"
    participant OS as "Windows Kernel"

    Host->>Runner: FramedMessage::SpawnRequest
    Runner->>OS: CreateProcessAsUserW
    OS-->>Runner: Process Handle
    Runner-->>Host: FramedMessage::SpawnReady
    loop Output
        Runner->>Host: FramedMessage::OutputPayload
    end
    Runner->>Host: FramedMessage::ExitPayload
```
**Sources:** [codex-rs/windows-sandbox-rs/src/elevated_impl.rs:67-95](), [codex-rs/windows-sandbox-rs/src/unified_exec/backends/elevated.rs:158-187](), [codex-rs/windows-sandbox-rs/src/lib.rs:202-216]()

---

## Safety Audits (Windows)

Before running in a restricted environment on Windows, the system performs a "preflight" audit to find world-writable directories that might allow sandbox escape.

*   **`audit_everyone_writable`**: Scans the CWD, `TEMP`, `PATH`, and `USERPROFILE` for directories where the `Everyone` SID has write access [codex-rs/windows-sandbox-rs/src/audit.rs:95-118]().
*   **Scan Limits**: To avoid performance issues, it limits the scan to 50,000 items or 2 seconds [codex-rs/windows-sandbox-rs/src/audit.rs:28-30]().
*   **Deny ACEs**: If world-writable paths are found, the system applies "Deny Write" Access Control Entries (ACEs) via `add_deny_write_ace` to mitigate the risk [codex-rs/windows-sandbox-rs/src/audit.rs:1-5](), [codex-rs/windows-sandbox-rs/src/lib.rs:136-137]().

**Sources:** [codex-rs/windows-sandbox-rs/src/audit.rs:27-196](), [codex-rs/windows-sandbox-rs/src/setup.rs:203-206]()

---

# Page: Guardian and Approval Workflow

# Guardian and Approval Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-protocol/schema/json/CommandExecutionRequestApprovalParams.json](codex-rs/app-server-protocol/schema/json/CommandExecutionRequestApprovalParams.json)
- [codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalParams.json](codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalParams.json)
- [codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalResponse.json](codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalResponse.json)
- [codex-rs/app-server-protocol/schema/json/ServerRequest.json](codex-rs/app-server-protocol/schema/json/ServerRequest.json)
- [codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewCompletedNotification.json](codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewCompletedNotification.json)
- [codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewStartedNotification.json](codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewStartedNotification.json)
- [codex-rs/app-server-protocol/src/protocol/v2/permissions.rs](codex-rs/app-server-protocol/src/protocol/v2/permissions.rs)
- [codex-rs/core/src/config/network_proxy_spec.rs](codex-rs/core/src/config/network_proxy_spec.rs)
- [codex-rs/core/src/config/network_proxy_spec_tests.rs](codex-rs/core/src/config/network_proxy_spec_tests.rs)
- [codex-rs/core/src/guardian/mod.rs](codex-rs/core/src/guardian/mod.rs)
- [codex-rs/core/src/guardian/policy_template.md](codex-rs/core/src/guardian/policy_template.md)
- [codex-rs/core/src/guardian/prompt.rs](codex-rs/core/src/guardian/prompt.rs)
- [codex-rs/core/src/guardian/review.rs](codex-rs/core/src/guardian/review.rs)
- [codex-rs/core/src/guardian/review_session.rs](codex-rs/core/src/guardian/review_session.rs)
- [codex-rs/core/src/guardian/snapshots/codex_core__guardian__tests__guardian_followup_review_request_layout.snap](codex-rs/core/src/guardian/snapshots/codex_core__guardian__tests__guardian_followup_review_request_layout.snap)
- [codex-rs/core/src/guardian/snapshots/codex_core__guardian__tests__guardian_review_request_layout.snap](codex-rs/core/src/guardian/snapshots/codex_core__guardian__tests__guardian_review_request_layout.snap)
- [codex-rs/core/src/guardian/tests.rs](codex-rs/core/src/guardian/tests.rs)
- [codex-rs/core/src/tools/mod.rs](codex-rs/core/src/tools/mod.rs)
- [codex-rs/core/tests/suite/guardian_review.rs](codex-rs/core/tests/suite/guardian_review.rs)
- [codex-rs/network-proxy/Cargo.toml](codex-rs/network-proxy/Cargo.toml)
- [codex-rs/network-proxy/README.md](codex-rs/network-proxy/README.md)
- [codex-rs/network-proxy/src/certs.rs](codex-rs/network-proxy/src/certs.rs)
- [codex-rs/network-proxy/src/config.rs](codex-rs/network-proxy/src/config.rs)
- [codex-rs/network-proxy/src/http_proxy.rs](codex-rs/network-proxy/src/http_proxy.rs)
- [codex-rs/network-proxy/src/lib.rs](codex-rs/network-proxy/src/lib.rs)
- [codex-rs/network-proxy/src/mitm.rs](codex-rs/network-proxy/src/mitm.rs)
- [codex-rs/network-proxy/src/mitm_tests.rs](codex-rs/network-proxy/src/mitm_tests.rs)
- [codex-rs/network-proxy/src/native_certs.rs](codex-rs/network-proxy/src/native_certs.rs)
- [codex-rs/network-proxy/src/network_policy.rs](codex-rs/network-proxy/src/network_policy.rs)
- [codex-rs/network-proxy/src/proxy.rs](codex-rs/network-proxy/src/proxy.rs)
- [codex-rs/network-proxy/src/reasons.rs](codex-rs/network-proxy/src/reasons.rs)
- [codex-rs/network-proxy/src/responses.rs](codex-rs/network-proxy/src/responses.rs)
- [codex-rs/network-proxy/src/runtime.rs](codex-rs/network-proxy/src/runtime.rs)
- [codex-rs/network-proxy/src/socks5.rs](codex-rs/network-proxy/src/socks5.rs)
- [codex-rs/network-proxy/src/state.rs](codex-rs/network-proxy/src/state.rs)
- [codex-rs/network-proxy/src/upstream.rs](codex-rs/network-proxy/src/upstream.rs)
- [codex-rs/network-proxy/src/upstream_tests.rs](codex-rs/network-proxy/src/upstream_tests.rs)
- [codex-rs/tui/src/bottom_pane/approval_overlay.rs](codex-rs/tui/src/bottom_pane/approval_overlay.rs)

</details>



The Guardian and Approval Workflow is a multi-layered security subsystem designed to validate agent actions before execution. It bridges the gap between high-level agent intentions and low-level system permissions by either requesting explicit user consent via the TUI or utilizing a secondary LLM "Guardian" to automatically assess risks based on a compact history of the conversation.

## Overview of Approval Flow

When an agent attempts to use a tool (e.g., `shell`, `apply_patch`, or an MCP tool), the `ToolOrchestrator` determines if the action requires approval based on the current `AskForApproval` policy [codex-rs/core/src/tools/orchestrator.rs:122-127](). If approval is required, the system either routes the request to the **Guardian** (an automated reviewer) or triggers a **User Approval** request via the App Server protocol.

### Logic Flow: Orchestrator to Approval
The `ToolOrchestrator` is the central dispatcher for this logic.

```mermaid
graph TD
    A["ToolOrchestrator::run"] --> B{"Approval Required?"}
    B -- "No (Skip)" --> C["Execute Tool"]
    B -- "Yes" --> D{"routes_approval_to_guardian?"}
    
    D -- "True (AutoReview)" --> E["guardian::review_approval_request"]
    D -- "False (Manual)" --> F["ToolOrchestrator::request_approval"]
    
    E --> G{"Guardian Decision"}
    G -- "Allow" --> C
    G -- "Deny" --> H["Reject Tool Call"]
    
    F --> I["Send ServerRequest to UI"]
    I --> J{"User Decision"}
    J -- "Approve" --> C
    J -- "Deny" --> H
```
Sources: [codex-rs/core/src/tools/orchestrator.rs:105-181](), [codex-rs/core/src/guardian/review.rs:168-181]()

---

## The Guardian Review Session

The Guardian is a specialized sub-agent (using the `codex-auto-review` model) that performs automated safety audits [codex-rs/core/src/guardian/mod.rs:43-45](). It operates in a separate `Codex` session to ensure isolation from the main agent's state [codex-rs/core/src/guardian/review_session.rs:107-113]().

### Guardian Assessment Structure
The Guardian must return a structured JSON object defined by the `GuardianAssessment` struct:
- `risk_level`: Low, Medium, High, or Critical [codex-rs/core/src/guardian/mod.rs:65]().
- `user_authorization`: Level of user awareness required [codex-rs/core/src/guardian/mod.rs:66]().
- `outcome`: `allow` or `deny` [codex-rs/core/src/guardian/mod.rs:67]().
- `rationale`: A string explaining the security decision [codex-rs/core/src/guardian/mod.rs:68]().

### Prompt Construction and Truncation
To avoid context window overflow while providing sufficient evidence, the `GuardianPromptItems` are built using a "compact transcript" [codex-rs/core/src/guardian/prompt.rs:108-120]().
- **Full Mode**: Sends the entire filtered history [codex-rs/core/src/guardian/prompt.rs:138-151]().
- **Delta Mode**: Sends only the history added since the last review, using a `GuardianTranscriptCursor` to track state [codex-rs/core/src/guardian/prompt.rs:152-171]().
- **Limits**: Transcript entries are capped (e.g., 2,000 tokens for messages, 1,000 for tool results) to prevent the Guardian from being overwhelmed [codex-rs/core/src/guardian/mod.rs:54-59]().

### Rejection Circuit Breaker
To prevent "infinite loops" where an agent repeatedly tries the same failing action, the `GuardianRejectionCircuitBreaker` tracks denials per turn.
- It interrupts the turn after **3 consecutive denials** or **10 total denials** [codex-rs/core/src/guardian/mod.rs:49-51]().
- If triggered, it returns `GuardianRejectionCircuitBreakerAction::InterruptTurn` [codex-rs/core/src/guardian/mod.rs:90-96]().

Sources: [codex-rs/core/src/guardian/mod.rs:1-134](), [codex-rs/core/src/guardian/prompt.rs:1-180](), [codex-rs/core/src/guardian/review_session.rs:64-113]()

---

## Network Approval Workflow

Network access is managed via a deferred approval mechanism. Unlike shell commands, network requests often happen *during* tool execution (e.g., a python script fetching a URL).

### Network Proxy Enforcement
The `codex-network-proxy` acts as the enforcement point, intercepting HTTP and SOCKS5 traffic [codex-rs/network-proxy/README.md:3-9](). It uses a `NetworkPolicyDecider` to evaluate requests against allowlists or to trigger user approval [codex-rs/network-proxy/src/proxy.rs:147-151]().

### Sequence: Deferred Network Approval
```mermaid
sequenceDiagram
    participant T as "ToolRuntime"
    participant O as "ToolOrchestrator"
    participant N as "NetworkApprovalService"
    participant P as "codex-network-proxy"

    O->>N: "begin_network_approval()"
    N-->>O: "registration_id"
    O->>T: "run(tool)"
    T->>P: "HTTP CONNECT google.com"
    P->>N: "evaluate_host_policy(google.com)"
    N->>N: "Create PendingHostApproval"
    N-->>UI: "Send NetworkApprovalRequest"
    UI-->>N: "User selects Allow"
    N->>P: "NetworkDecision::Allow"
    P-->>T: "TCP Stream Established"
```
Sources: [codex-rs/network-proxy/src/http_proxy.rs:137-168](), [codex-rs/network-proxy/src/runtime.rs:86-90](), [codex-rs/core/src/tools/orchestrator.rs:65-102]()

---

## TUI Approval Overlay

In the interactive TUI, approvals are rendered as modal overlays using the `ApprovalOverlay` widget [codex-rs/tui/src/bottom_pane/approval_overlay.rs:159-170]().

### Approval Request Types
The TUI handles several specialized request variants via `ApprovalRequest`:
- `Exec`: Shell commands with associated `NetworkApprovalContext` [codex-rs/tui/src/bottom_pane/approval_overlay.rs:73-83]().
- `Permissions`: Requests for additional filesystem or network scopes [codex-rs/tui/src/bottom_pane/approval_overlay.rs:84-91]().
- `ApplyPatch`: Visual diffs for file changes [codex-rs/tui/src/bottom_pane/approval_overlay.rs:92-99]().
- `McpElicitation`: Requests for missing information required by an MCP server [codex-rs/tui/src/bottom_pane/approval_overlay.rs:100-107]().

### Permission Profiles
The workflow supports granular permission elevation. When an agent requests more access, it provides a `RequestPermissionProfile` which the user can grant for a specific `PermissionGrantScope` (e.g., `Once` or `Session`) [codex-rs/tui/src/bottom_pane/approval_overlay.rs:55-56]().

### Data Flow: Protocol to UI
1. **Core** sends a `ServerRequest` (e.g., `CommandExecutionRequestApproval`) over the JSON-RPC transport.
2. **TUI App** notes the request in `PendingAppServerRequests`.
3. **ApprovalOverlay** renders the request and captures user input [codex-rs/tui/src/bottom_pane/approval_overlay.rs:180-195]().
4. **TUI App** resolves the request by sending a `CommandExecutionApprovalDecision` back to Core [codex-rs/tui/src/bottom_pane/approval_overlay.rs:42]().

Sources: [codex-rs/tui/src/bottom_pane/approval_overlay.rs:1-195](), [codex-rs/network-proxy/src/state.rs:27-39]()

---

# Page: State Persistence and Rollout

# State Persistence and Rollout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/request_processors/thread_goal_processor.rs](codex-rs/app-server/src/request_processors/thread_goal_processor.rs)
- [codex-rs/core/src/context_manager/history.rs](codex-rs/core/src/context_manager/history.rs)
- [codex-rs/core/src/context_manager/history_tests.rs](codex-rs/core/src/context_manager/history_tests.rs)
- [codex-rs/core/src/context_manager/mod.rs](codex-rs/core/src/context_manager/mod.rs)
- [codex-rs/core/src/context_manager/normalize.rs](codex-rs/core/src/context_manager/normalize.rs)
- [codex-rs/core/src/session/rollout_reconstruction_tests.rs](codex-rs/core/src/session/rollout_reconstruction_tests.rs)
- [codex-rs/core/tests/suite/resume_warning.rs](codex-rs/core/tests/suite/resume_warning.rs)
- [codex-rs/core/tests/suite/sqlite_state.rs](codex-rs/core/tests/suite/sqlite_state.rs)
- [codex-rs/rollout/Cargo.toml](codex-rs/rollout/Cargo.toml)
- [codex-rs/rollout/src/compression.rs](codex-rs/rollout/src/compression.rs)
- [codex-rs/rollout/src/compression_tests.rs](codex-rs/rollout/src/compression_tests.rs)
- [codex-rs/rollout/src/lib.rs](codex-rs/rollout/src/lib.rs)
- [codex-rs/rollout/src/metadata_tests.rs](codex-rs/rollout/src/metadata_tests.rs)
- [codex-rs/rollout/src/recorder.rs](codex-rs/rollout/src/recorder.rs)
- [codex-rs/rollout/src/recorder_tests.rs](codex-rs/rollout/src/recorder_tests.rs)
- [codex-rs/rollout/src/search.rs](codex-rs/rollout/src/search.rs)
- [codex-rs/rollout/src/session_index.rs](codex-rs/rollout/src/session_index.rs)
- [codex-rs/rollout/src/session_index_tests.rs](codex-rs/rollout/src/session_index_tests.rs)
- [codex-rs/rollout/src/state_db_tests.rs](codex-rs/rollout/src/state_db_tests.rs)
- [codex-rs/rollout/src/tests.rs](codex-rs/rollout/src/tests.rs)
- [codex-rs/state/Cargo.toml](codex-rs/state/Cargo.toml)
- [codex-rs/state/migrations/0002_logs.sql](codex-rs/state/migrations/0002_logs.sql)
- [codex-rs/state/migrations/0010_logs_process_id.sql](codex-rs/state/migrations/0010_logs_process_id.sql)
- [codex-rs/state/migrations/0023_drop_logs.sql](codex-rs/state/migrations/0023_drop_logs.sql)
- [codex-rs/state/src/bin/logs_client.rs](codex-rs/state/src/bin/logs_client.rs)
- [codex-rs/state/src/extract.rs](codex-rs/state/src/extract.rs)
- [codex-rs/state/src/lib.rs](codex-rs/state/src/lib.rs)
- [codex-rs/state/src/log_db.rs](codex-rs/state/src/log_db.rs)
- [codex-rs/state/src/log_db_filter_tests.rs](codex-rs/state/src/log_db_filter_tests.rs)
- [codex-rs/state/src/model/log.rs](codex-rs/state/src/model/log.rs)
- [codex-rs/state/src/model/memories.rs](codex-rs/state/src/model/memories.rs)
- [codex-rs/state/src/model/mod.rs](codex-rs/state/src/model/mod.rs)
- [codex-rs/state/src/model/thread_metadata.rs](codex-rs/state/src/model/thread_metadata.rs)
- [codex-rs/state/src/runtime.rs](codex-rs/state/src/runtime.rs)
- [codex-rs/state/src/runtime/agent_jobs.rs](codex-rs/state/src/runtime/agent_jobs.rs)
- [codex-rs/state/src/runtime/backfill.rs](codex-rs/state/src/runtime/backfill.rs)
- [codex-rs/state/src/runtime/goals.rs](codex-rs/state/src/runtime/goals.rs)
- [codex-rs/state/src/runtime/logs.rs](codex-rs/state/src/runtime/logs.rs)
- [codex-rs/state/src/runtime/memories.rs](codex-rs/state/src/runtime/memories.rs)
- [codex-rs/state/src/runtime/test_support.rs](codex-rs/state/src/runtime/test_support.rs)
- [codex-rs/state/src/runtime/threads.rs](codex-rs/state/src/runtime/threads.rs)
- [codex-rs/thread-store/src/local/search_threads.rs](codex-rs/thread-store/src/local/search_threads.rs)

</details>



State persistence in Open Interpreter is divided into two primary mechanisms: the **Rollout Store**, which provides a durable, append-only transaction log of every conversation event, and the **SQLite State Runtime**, which maintains a searchable index of thread metadata, system logs, memories, and goals.

## High-Level Architecture

The system ensures that even if the SQLite index is deleted, the full conversation state can be reconstructed from the raw rollout files. The `StateRuntime` coordinates the extraction of metadata from these rollouts into relational tables.

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level persistence concepts map to the underlying Rust implementation.

**Persistence Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Conversation History"]
        B["System Logs"]
        C["Agent Goals"]
        D["Long-term Memories"]
    end

    subgraph "Code Entity Space"
        A --> E["RolloutItem (.jsonl)"]
        B --> F["LogDbLayer (SQLite)"]
        C --> G["GoalStore (SQLite)"]
        D --> H["MemoryStore (SQLite)"]
        
        E --> I["codex_rollout::recorder::RolloutRecorder"]
        F --> J["codex_state::log_db::LogDbLayer"]
        G --> K["codex_state::runtime::goals::GoalStore"]
        H --> L["codex_state::runtime::memories::MemoryStore"]
    end
    
    I -- "reconstructs" --> M["CodexThread"]
    J -- "manages" --> N["StateRuntime"]
    K -- "manages" --> N
    L -- "manages" --> N
```
**Sources:** [codex-rs/state/src/lib.rs:1-6](), [codex-rs/state/src/runtime.rs:156-165](), [codex-rs/rollout/src/recorder.rs:77-82]()

---

## SQLite State Runtime
The `StateRuntime` is the central coordinator for persistent metadata. It manages four distinct SQLite database files located in the `codex_home` directory:
1.  **`state_5.sqlite`**: Contains `threads` metadata and `thread_spawn_edges` [codex-rs/state/src/runtime.rs:115-121]().
2.  **`logs_2.sqlite`**: A high-volume database dedicated to system tracing to prevent lock contention with the main state [codex-rs/state/src/runtime.rs:123-129]().
3.  **`goals_1.sqlite`**: Stores agent objectives and goal accounting [codex-rs/state/src/runtime.rs:131-137]().
4.  **`memories_1.sqlite`**: Stores `stage1_outputs` and memory pipeline jobs [codex-rs/state/src/runtime.rs:139-145]().

### Core Responsibilities
*   **Migrations**: Automatically handles schema updates via specific migrators for each DB kind (e.g., `runtime_state_migrator`) [codex-rs/state/src/runtime.rs:197-200]().
*   **Thread Indexing**: Extracts summaries from rollouts using `apply_rollout_item` to populate the `threads` table for fast listing and filtering [codex-rs/state/src/extract.rs:15-33]().
*   **Log Ingestion**: Uses `LogDbLayer` to capture `tracing` events and batch-insert them into the logs database [codex-rs/state/src/log_db.rs:104-107]().
*   **Memory Management**: Orchestrates `memory_stage1` and `memory_consolidate_global` jobs to build a searchable knowledge base from conversation history [codex-rs/state/src/runtime/memories.rs:18-20]().

For details, see [SQLite State Runtime](#8.1).

**Sources:** [codex-rs/state/src/runtime.rs:147-165](), [codex-rs/state/src/lib.rs:97-100](), [codex-rs/state/src/log_db.rs:122-138]()

---

## Rollout Recording and Session Resume
Every thread is backed by a `.jsonl` rollout file. This file is the "source of truth" for the conversation.

### The Rollout Pipeline
When a session runs, the `RolloutRecorder` appends `RolloutItem` entries to the file [codex-rs/rollout/src/recorder.rs:77-82](). These items include:
*   **`EventMsg`**: UI events, user messages, and assistant responses [codex-rs/state/src/extract.rs:99-100]().
*   **`TurnContext`**: Snapshots of the environment, including `cwd`, `model`, and `sandbox_policy` [codex-rs/state/src/extract.rs:88-97]().
*   **`SessionMeta`**: Static metadata like the `agent_nickname` and `cli_version` [codex-rs/state/src/extract.rs:59-86]().

### Resume and Fork
*   **Resume**: Re-reads the `.jsonl` file to reconstruct the `CodexThread` state. It warns the user if the current configuration (e.g., the model) differs from the context stored in the rollout [codex-rs/core/tests/suite/resume_warning.rs:87-130]().
*   **Fork**: Creates a new rollout file by copying the history of an existing thread up to a specific point, allowing for branching conversations. The `RolloutRecorderParams` handle both `Create` and `Resume` scenarios [codex-rs/rollout/src/recorder.rs:85-104]().

For details, see [Rollout Recording and Session Resume](#8.2).

**Sources:** [codex-rs/state/src/extract.rs:15-29](), [codex-rs/rollout/src/recorder.rs:1-15](), [codex-rs/core/tests/suite/resume_warning.rs:55-84]()

---

## Persistence Workflow Diagram

This diagram shows the flow of data from a running `CodexThread` into both the append-only rollout and the indexed SQLite state.

**Data Flow Architecture**
```mermaid
sequenceDiagram
    participant T as CodexThread
    participant R as RolloutRecorder
    participant S as StateRuntime (SQLite)
    participant L as LogDbLayer

    T->>R: Emit RolloutItem
    R->>R: Append to .jsonl
    R->>S: apply_rollout_item()
    S->>S: Update "threads" table
    
    Note over T,L: Background Logging
    T->>L: tracing::event!()
    L->>L: Batch LogEntry (LOG_BATCH_SIZE=128)
    L->>S: Insert into "logs_2.sqlite"
```
**Sources:** [codex-rs/state/src/extract.rs:15-33](), [codex-rs/state/src/log_db.rs:49-51](), [codex-rs/state/src/log_db.rs:122-138]()

## Summary of State Tables

| Table | Database File | Purpose |
| :--- | :--- | :--- |
| `threads` | `state_5.sqlite` | Searchable metadata (title, model, tokens, dates) [codex-rs/state/src/runtime/threads.rs:9-40](). |
| `thread_spawn_edges` | `state_5.sqlite` | Parent-child relationships for multi-agent threads [codex-rs/state/src/runtime/threads.rs:81-105](). |
| `jobs` | `memories_1.sqlite` | Background task queue for memory extraction stages [codex-rs/state/src/runtime/memories.rs:111-128](). |
| `stage1_outputs` | `memories_1.sqlite` | Processed memories extracted from rollouts [codex-rs/state/src/runtime/memories.rs:68-81](). |
| `logs` | `logs_2.sqlite` | System-wide trace events and debug logs [codex-rs/state/src/log_db.rs:1-7](). |

**Sources:** [codex-rs/state/src/runtime.rs:115-145](), [codex-rs/state/src/runtime/memories.rs:18-20](), [codex-rs/state/src/runtime/threads.rs:81-86]()

---

# Page: SQLite State Runtime

# SQLite State Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/request_processors/thread_goal_processor.rs](codex-rs/app-server/src/request_processors/thread_goal_processor.rs)
- [codex-rs/state/Cargo.toml](codex-rs/state/Cargo.toml)
- [codex-rs/state/migrations/0002_logs.sql](codex-rs/state/migrations/0002_logs.sql)
- [codex-rs/state/migrations/0010_logs_process_id.sql](codex-rs/state/migrations/0010_logs_process_id.sql)
- [codex-rs/state/migrations/0023_drop_logs.sql](codex-rs/state/migrations/0023_drop_logs.sql)
- [codex-rs/state/src/bin/logs_client.rs](codex-rs/state/src/bin/logs_client.rs)
- [codex-rs/state/src/lib.rs](codex-rs/state/src/lib.rs)
- [codex-rs/state/src/log_db.rs](codex-rs/state/src/log_db.rs)
- [codex-rs/state/src/log_db_filter_tests.rs](codex-rs/state/src/log_db_filter_tests.rs)
- [codex-rs/state/src/model/log.rs](codex-rs/state/src/model/log.rs)
- [codex-rs/state/src/model/memories.rs](codex-rs/state/src/model/memories.rs)
- [codex-rs/state/src/model/mod.rs](codex-rs/state/src/model/mod.rs)
- [codex-rs/state/src/model/thread_metadata.rs](codex-rs/state/src/model/thread_metadata.rs)
- [codex-rs/state/src/runtime.rs](codex-rs/state/src/runtime.rs)
- [codex-rs/state/src/runtime/agent_jobs.rs](codex-rs/state/src/runtime/agent_jobs.rs)
- [codex-rs/state/src/runtime/backfill.rs](codex-rs/state/src/runtime/backfill.rs)
- [codex-rs/state/src/runtime/goals.rs](codex-rs/state/src/runtime/goals.rs)
- [codex-rs/state/src/runtime/logs.rs](codex-rs/state/src/runtime/logs.rs)
- [codex-rs/state/src/runtime/memories.rs](codex-rs/state/src/runtime/memories.rs)
- [codex-rs/state/src/runtime/test_support.rs](codex-rs/state/src/runtime/test_support.rs)

</details>



The `codex-state` crate provides a SQLite-backed persistence layer for conversation metadata, background job orchestration, and high-volume telemetry logging. It extracts rollout metadata from JSONL rollouts and mirrors it into a local SQLite database, enabling features like session resume, memory management, and log tailing [codex-rs/state/src/lib.rs:1-5]().

## Overview

The runtime manages four distinct SQLite database files located in the `codex_home` directory:
1.  **State Database (`state_5.sqlite`)**: Contains thread metadata, agent job queues, and backfill state [codex-rs/state/src/lib.rs:100]().
2.  **Logs Database (`logs_2.sqlite`)**: Dedicated to high-volume `tracing` events to minimize lock contention with the primary state store [codex-rs/state/src/lib.rs:97]().
3.  **Goals Database (`goals_1.sqlite`)**: Stores thread-specific objectives, token budgets, and status [codex-rs/state/src/lib.rs:98]().
4.  **Memories Database (`memories_1.sqlite`)**: Manages Stage 1 memory extraction outputs and consolidation job state [codex-rs/state/src/lib.rs:99]().

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how high-level concepts map to the underlying Rust entities and database tables managed by `StateRuntime`.

**State Persistence Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Thread["Conversation Thread"]
        NL_Memory["Long-term Memory"]
        NL_Goal["Agent Goal/Objective"]
        NL_Log["System Logs"]
    end

    subgraph "Code Entity Space (codex-state)"
        direction TB
        ThreadMetadata["ThreadMetadata (struct)"]
        Stage1Output["Stage1Output (struct)"]
        ThreadGoal["ThreadGoal (struct)"]
        LogEntry["LogEntry (struct)"]
        
        StateRuntime["StateRuntime (struct)"]
        LogDbLayer["LogDbLayer (tracing::Layer)"]
        GoalStore["GoalStore (struct)"]
        MemoryStore["MemoryStore (struct)"]
    end

    subgraph "Database Space (SQLite)"
        T_Threads["threads (state_5.sqlite)"]
        T_Memories["stage1_outputs (memories_1.sqlite)"]
        T_Goals["thread_goals (goals_1.sqlite)"]
        T_Logs["logs (logs_2.sqlite)"]
    end

    NL_Thread --> ThreadMetadata
    NL_Memory --> Stage1Output
    NL_Goal --> ThreadGoal
    NL_Log --> LogEntry

    ThreadMetadata --> T_Threads
    Stage1Output --> T_Memories
    ThreadGoal --> T_Goals
    LogEntry --> T_Logs

    StateRuntime -- "manages" --> GoalStore
    StateRuntime -- "manages" --> MemoryStore
    LogDbLayer -- "Batch Insert" --> T_Logs
```
Sources: [codex-rs/state/src/runtime.rs:156-165](), [codex-rs/state/src/model/mod.rs:9-37](), [codex-rs/state/src/log_db.rs:104-107]()

---

## Initialization and Migrations

The `StateRuntime` is initialized via `StateRuntime::init`, which orchestrates the following:
1.  **Path Resolution**: Identifies paths for `STATE_DB`, `LOGS_DB`, `GOALS_DB`, and `MEMORIES_DB` within the `codex_home` directory [codex-rs/state/src/runtime.rs:115-147]().
2.  **Migration Execution**: Runs specific migrators for each database: `runtime_state_migrator`, `runtime_logs_migrator`, `runtime_goals_migrator`, and `runtime_memories_migrator` [codex-rs/state/src/runtime.rs:197-200]().
3.  **Connection Pooling**: Initializes `SqlitePool` instances. The primary `pool` handles state, while a dedicated `logs_pool` handles telemetry to reduce contention [codex-rs/state/src/runtime.rs:159-160]().
4.  **Component Setup**: Instantiates `GoalStore` and `MemoryStore` using the initialized pools [codex-rs/state/src/runtime.rs:244-245]().

Sources: [codex-rs/state/src/runtime.rs:173-255](), [codex-rs/state/src/lib.rs:97-100]()

---

## Log Ingestion (LogDbLayer)

Telemetry is ingested via the `LogDbLayer`, a `tracing_subscriber::Layer` that captures system events and persists them to the dedicated logs database.

### Log Pipeline Architecture
```mermaid
graph LR
    subgraph "Tracing System"
        Event["tracing::Event"]
    end

    subgraph "LogDbLayer"
        Visitor["MessageVisitor"]
        Queue["mpsc::channel (512)"]
    end

    subgraph "Background Task"
        Inserter["run_inserter"]
        Batch["Batch (128 rows)"]
        Prune["prune_logs_after_insert"]
    end

    Event --> Visitor
    Visitor -- "LogEntry" --> Queue
    Queue -- "LogDbCommand" --> Inserter
    Inserter --> Batch
    Batch -- "SQL INSERT" --> LogsDB[(logs_2.sqlite)]
    LogsDB --> Prune
```
Sources: [codex-rs/state/src/log_db.rs:49-51](), [codex-rs/state/src/log_db.rs:123-150](), [codex-rs/state/src/runtime/logs.rs:11-45]()

### Implementation Details
*   **Batching**: Logs are buffered and inserted in batches of 128 or every 2 seconds to minimize SQLite transaction overhead [codex-rs/state/src/log_db.rs:50-51]().
*   **Partitioned Retention**: The system enforces a **10 MiB per-partition** limit and a **1,000 row limit**. Partitions are keyed by `thread_id` or `process_uuid` [codex-rs/state/src/runtime.rs:97-98](), [codex-rs/state/src/runtime/logs.rs:52-58]().
*   **Pruning**: `prune_logs_after_insert` uses window functions (`SUM() OVER (PARTITION BY ... ORDER BY ts DESC)`) to delete rows exceeding the budget immediately after insertion [codex-rs/state/src/runtime/logs.rs:62-142]().

---

## Memory Stage Management

The `MemoryStore` manages a two-phase memory pipeline [codex-rs/state/src/runtime/memories.rs:18-20]():
1.  **Stage 1 (Extraction)**: Parallel extraction of key info from individual thread rollouts.
2.  **Phase 2 (Consolidation)**: Global consolidation of Stage 1 outputs into a unified memory state.

### Key Operations
*   **Job Claiming**: `claim_stage1_jobs_for_startup` selects stale threads (updated since last extraction) and claims them using a lease mechanism [codex-rs/state/src/runtime/memories.rs:149-153]().
*   **Usage Tracking**: `record_stage1_output_usage` increments `usage_count` and updates `last_usage` timestamps when the agent cites specific memories [codex-rs/state/src/runtime/memories.rs:55-58]().
*   **Maintenance**: `clear_memory_data` provides a mechanism to purge all memory outputs and job history [codex-rs/state/src/runtime/memories.rs:47-49]().

Sources: [codex-rs/state/src/runtime/memories.rs:27-153](), [codex-rs/state/src/model/memories.rs:8-69]()

---

## Thread Goal CRUD

Thread goals represent specific objectives assigned to an agent. The `GoalStore` manages these via the `thread_goals` table.

| Function | Purpose |
| :--- | :--- |
| `insert_thread_goal` | Creates a new goal or updates an existing 'complete' goal [codex-rs/state/src/runtime/goals.rs:125-131](). |
| `update_thread_goal` | Updates objective, status, or token budget with budget-limit validation [codex-rs/state/src/runtime/goals.rs:183-187](). |
| `get_thread_goal` | Retrieves the current goal for a specific `ThreadId` [codex-rs/state/src/runtime/goals.rs:41-44](). |
| `replace_thread_goal` | Forcibly replaces the current goal regardless of existing status [codex-rs/state/src/runtime/goals.rs:68-74](). |

Sources: [codex-rs/state/src/runtime/goals.rs:40-187](), [codex-rs/state/src/model/thread_goal.rs:1-41]()

---

## The `logs_client` Binary

The `logs_client` is a CLI utility for tailing and filtering logs directly from the SQLite database.

### Features
*   **Backfill & Tail**: Displays historical logs (default 200) before entering a polling loop for new entries [codex-rs/state/src/bin/logs_client.rs:58-64](), [codex-rs/state/src/bin/logs_client.rs:123-130]().
*   **Advanced Filtering**: Supports filtering by `level`, `from`/`to` timestamps, `module`, `file`, and `thread-id` [codex-rs/state/src/bin/logs_client.rs:26-49]().
*   **Search**: Performs substring matches against the rendered log body [codex-rs/state/src/bin/logs_client.rs:51-52]().

Sources: [codex-rs/state/src/bin/logs_client.rs:14-69](), [codex-rs/state/src/model/log.rs:33-46]()

---

# Page: Rollout Recording and Session Resume

# Rollout Recording and Session Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/core/src/context_manager/history.rs](codex-rs/core/src/context_manager/history.rs)
- [codex-rs/core/src/context_manager/history_tests.rs](codex-rs/core/src/context_manager/history_tests.rs)
- [codex-rs/core/src/context_manager/mod.rs](codex-rs/core/src/context_manager/mod.rs)
- [codex-rs/core/src/context_manager/normalize.rs](codex-rs/core/src/context_manager/normalize.rs)
- [codex-rs/core/src/session/rollout_reconstruction.rs](codex-rs/core/src/session/rollout_reconstruction.rs)
- [codex-rs/core/src/session/rollout_reconstruction_tests.rs](codex-rs/core/src/session/rollout_reconstruction_tests.rs)
- [codex-rs/core/tests/suite/resume_warning.rs](codex-rs/core/tests/suite/resume_warning.rs)
- [codex-rs/core/tests/suite/sqlite_state.rs](codex-rs/core/tests/suite/sqlite_state.rs)
- [codex-rs/rollout/Cargo.toml](codex-rs/rollout/Cargo.toml)
- [codex-rs/rollout/src/compression.rs](codex-rs/rollout/src/compression.rs)
- [codex-rs/rollout/src/compression_tests.rs](codex-rs/rollout/src/compression_tests.rs)
- [codex-rs/rollout/src/lib.rs](codex-rs/rollout/src/lib.rs)
- [codex-rs/rollout/src/list.rs](codex-rs/rollout/src/list.rs)
- [codex-rs/rollout/src/metadata.rs](codex-rs/rollout/src/metadata.rs)
- [codex-rs/rollout/src/metadata_tests.rs](codex-rs/rollout/src/metadata_tests.rs)
- [codex-rs/rollout/src/recorder.rs](codex-rs/rollout/src/recorder.rs)
- [codex-rs/rollout/src/recorder_tests.rs](codex-rs/rollout/src/recorder_tests.rs)
- [codex-rs/rollout/src/search.rs](codex-rs/rollout/src/search.rs)
- [codex-rs/rollout/src/session_index.rs](codex-rs/rollout/src/session_index.rs)
- [codex-rs/rollout/src/session_index_tests.rs](codex-rs/rollout/src/session_index_tests.rs)
- [codex-rs/rollout/src/state_db.rs](codex-rs/rollout/src/state_db.rs)
- [codex-rs/rollout/src/state_db_tests.rs](codex-rs/rollout/src/state_db_tests.rs)
- [codex-rs/rollout/src/tests.rs](codex-rs/rollout/src/tests.rs)
- [codex-rs/state/src/extract.rs](codex-rs/state/src/extract.rs)
- [codex-rs/state/src/runtime/threads.rs](codex-rs/state/src/runtime/threads.rs)
- [codex-rs/thread-store/Cargo.toml](codex-rs/thread-store/Cargo.toml)
- [codex-rs/thread-store/src/in_memory.rs](codex-rs/thread-store/src/in_memory.rs)
- [codex-rs/thread-store/src/lib.rs](codex-rs/thread-store/src/lib.rs)
- [codex-rs/thread-store/src/live_thread.rs](codex-rs/thread-store/src/live_thread.rs)
- [codex-rs/thread-store/src/local/archive_thread.rs](codex-rs/thread-store/src/local/archive_thread.rs)
- [codex-rs/thread-store/src/local/create_thread.rs](codex-rs/thread-store/src/local/create_thread.rs)
- [codex-rs/thread-store/src/local/delete_thread.rs](codex-rs/thread-store/src/local/delete_thread.rs)
- [codex-rs/thread-store/src/local/helpers.rs](codex-rs/thread-store/src/local/helpers.rs)
- [codex-rs/thread-store/src/local/list_threads.rs](codex-rs/thread-store/src/local/list_threads.rs)
- [codex-rs/thread-store/src/local/live_writer.rs](codex-rs/thread-store/src/local/live_writer.rs)
- [codex-rs/thread-store/src/local/mod.rs](codex-rs/thread-store/src/local/mod.rs)
- [codex-rs/thread-store/src/local/read_thread.rs](codex-rs/thread-store/src/local/read_thread.rs)
- [codex-rs/thread-store/src/local/search_threads.rs](codex-rs/thread-store/src/local/search_threads.rs)
- [codex-rs/thread-store/src/local/test_support.rs](codex-rs/thread-store/src/local/test_support.rs)
- [codex-rs/thread-store/src/local/unarchive_thread.rs](codex-rs/thread-store/src/local/unarchive_thread.rs)
- [codex-rs/thread-store/src/local/update_thread_metadata.rs](codex-rs/thread-store/src/local/update_thread_metadata.rs)
- [codex-rs/thread-store/src/store.rs](codex-rs/thread-store/src/store.rs)
- [codex-rs/thread-store/src/thread_metadata_sync.rs](codex-rs/thread-store/src/thread_metadata_sync.rs)
- [codex-rs/thread-store/src/types.rs](codex-rs/thread-store/src/types.rs)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__slash_popup_res.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__slash_popup_res.snap)
- [codex-rs/tui/src/resume_picker.rs](codex-rs/tui/src/resume_picker.rs)
- [codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_screen.snap](codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_screen.snap)
- [codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_table.snap](codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_table.snap)
- [codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_thread_names.snap](codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_thread_names.snap)

</details>



Open Interpreter maintains conversation state through a persistent, append-only log format called **Rollouts**. These `.jsonl` files serve as the ground truth for conversation history, enabling features like session resumption, forking, and multi-agent state synchronization.

## Rollout Recording Architecture

The rollout system records every event in a session, including user messages, model outputs, tool calls, and environment metadata. Rollouts are typically materialized in the `sessions/` directory within the user's home folder [codex-rs/rollout/src/recorder.rs:33-34]().

### Data Flow: Recording
When a `Session` processes a turn, it emits `EventMsg` and `ResponseItem` objects. These are intercepted by the recording layer to be persisted.

1.  **Event Generation**: During a turn, the `Session` generates events such as `TurnStarted`, `UserMessage`, and `ResponseItem` (model outputs) [codex-rs/core/tests/suite/resume_warning.rs:58-81]().
2.  **Persistence**: The `RolloutRecorder` handles the background writing of these items to disk. It uses a `RolloutCmd::AddItems` message sent via an `mpsc` channel to a dedicated writer task to ensure non-blocking I/O [codex-rs/rollout/src/recorder.rs:78-80](), [codex-rs/rollout/src/recorder.rs:106-118]().
3.  **Materialization**: A thread's rollout file is "materialized" after the first user message is received. Before this, the thread exists only in memory [codex-rs/core/tests/suite/sqlite_state.rs:78-81]().

### Rollout Structure
Rollouts consist of `RolloutLine` entries, which wrap `RolloutItem` types in a timestamped envelope [codex-rs/rollout/src/recorder.rs:58-62]().

| Item Type | Description |
| :--- | :--- |
| `SessionMeta` | Contains Thread ID, CWD, model provider, and git metadata [codex-rs/state/src/extract.rs:59-86](). |
| `TurnContext` | Captures environment state: CWD, model used, and sandbox policies [codex-rs/state/src/extract.rs:88-97](). |
| `EventMsg` | Protocol-level events (e.g., `UserMessage`, `TokenCount`, `ThreadGoalUpdated`) [codex-rs/state/src/extract.rs:99-132](). |
| `ResponseItem` | Individual fragments of model output (text, tool calls) or state snapshots [codex-rs/state/src/extract.rs:24-25](). |

**Sources:** [codex-rs/rollout/src/recorder.rs:58-65](), [codex-rs/state/src/extract.rs:15-33](), [codex-rs/core/tests/suite/sqlite_state.rs:157-172]()

## Session Resume and Reconstruction

Resuming a session involves reading the `.jsonl` rollout and reconstructing the `CodexThread` state.

### Reconstruction Logic
The `thread-store` and `core` crates collaborate to rebuild the conversation history:
1.  **File Loading**: The `RolloutRecorder::load_rollout_items` function reads the JSONL file and returns a vector of `RolloutItem` [codex-rs/rollout/src/recorder_tests.rs:214-215]().
2.  **State Application**: Each `RolloutItem` is applied to a `ThreadMetadata` object via `apply_rollout_item` to restore metadata like the current model and provider [codex-rs/state/src/extract.rs:15-20]().
3.  **Model Mismatch Detection**: During resume, the system compares the model used in the previous turn (stored in `TurnContextItem`) with the currently configured model. If they differ, a `WarningEvent` is emitted [codex-rs/core/tests/suite/resume_warning.rs:123-130]().

### Forking
Forking a session creates a new thread ID and a new rollout file. The `CreateThreadParams` struct captures the `forked_from_id` [codex-rs/thread-store/src/types.rs:76-77](). The `LocalThreadStore` ensures the new rollout begins with a `SessionMeta` line referencing the source session while maintaining its own independent history [codex-rs/thread-store/src/local/mod.rs:47-52]().

### Reconstruction Diagram
This diagram shows how the `StateRuntime` and `LocalThreadStore` entities reconstruct history from the `RolloutLine` data.

Title: Rollout Reconstruction Data Flow
```mermaid
graph TD
    subgraph "File System"
        JSONL[".jsonl Rollout File"]
    end

    subgraph "Code Entity Space"
        LTS["LocalThreadStore"]
        SR["StateRuntime"]
        RR["RolloutRecorder"]
        TM["ThreadMetadata"]
    end

    JSONL -->|load_rollout_items| RR
    RR -->|returns| RI["Vec<RolloutItem>"]
    
    RI -->|apply_rollout_item| TM
    LTS -->|read_thread_by_rollout_path| RI
    
    TM -->|persist| SQLite[("SQLite State DB")]
    RI -->|InitialHistory::Resumed| CT["CodexThread"]
```
**Sources:** [codex-rs/state/src/extract.rs:15-33](), [codex-rs/thread-store/src/local/mod.rs:119-132](), [codex-rs/core/tests/suite/resume_warning.rs:55-83]()

## SQLite State Runtime

The `StateRuntime` (backed by SQLite) provides a queryable index of all threads, allowing for fast listing and searching without parsing every JSONL file on every request.

### Metadata Extraction
The `extract.rs` module contains logic to scan rollouts and populate the `threads` table in SQLite [codex-rs/state/src/extract.rs:36-57]().
- **Title Generation**: The `apply_user_message` function strips internal prefixes to generate a thread title from the first user message [codex-rs/state/src/extract.rs:136-148]().
- **Token Tracking**: `EventMsg::TokenCount` events update the `tokens_used` column in the database [codex-rs/state/src/extract.rs:101-105]().
- **Backfilling**: On startup, `state_db::init` can backfill the database by scanning the sessions directory [codex-rs/rollout/src/recorder_tests.rs:137-139]().

### Database Schema (Threads)
The `StateRuntime` interacts with the `threads` table via `sqlx` queries in `threads.rs` [codex-rs/state/src/runtime/threads.rs:9-44]().

| Column | Code Mapping |
| :--- | :--- |
| `id` | `ThreadId` |
| `rollout_path` | `PathBuf` |
| `model` | `turn_ctx.model` |
| `cwd` | `threads.cwd` |
| `tokens_used` | `metadata.tokens_used` |

**Sources:** [codex-rs/state/src/extract.rs:88-105](), [codex-rs/state/src/runtime/threads.rs:7-47](), [codex-rs/rollout/src/recorder_tests.rs:141-149]()

## Resume Picker UI

The TUI provides a `resume_picker.rs` module for interactive session selection, utilizing the `thread-store` for data retrieval.

### Implementation Details
- **Pagination**: The picker uses `PAGE_SIZE = 25` for cursor-based navigation [codex-rs/tui/src/resume_picker.rs:66]().
- **Filtering**: Supports `SessionFilterMode`, allowing users to toggle between showing only threads from the current working directory (`Cwd`) or all threads (`All`) [codex-rs/tui/src/resume_picker.rs:163-184]().
- **Density**: Users can toggle between `Comfortable` and `Dense` list views [codex-rs/tui/src/resume_picker.rs:209-221]().

### UI Component Diagram
This diagram associates the TUI symbols with the underlying session logic and storage.

Title: Resume Picker UI to Logic Mapping
```mermaid
graph LR
    subgraph "Natural Language Space (UI)"
        List["Session List View"]
        Filter["CWD Filter Toggle"]
        Density["View Density Toggle"]
    end

    subgraph "Code Entity Space"
        RP["resume_picker.rs"]
        LTS["LocalThreadStore"]
        TLP["ThreadListParams"]
        SFM["SessionFilterMode"]
    end

    List -->|renders| RP
    Filter -->|updates| SFM
    SFM -->|configures| TLP
    Density -->|SessionListDensity| RP
    RP -->|list_threads| LTS
    LTS -->|queries| SR["StateRuntime"]
```
**Sources:** [codex-rs/tui/src/resume_picker.rs:163-184](), [codex-rs/tui/src/resume_picker.rs:209-239](), [codex-rs/thread-store/src/local/list_threads.rs:1-10]()

---

# Page: SDKs and External Integrations

# SDKs and External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-runtime-build.yml](.github/workflows/python-runtime-build.yml)
- [.github/workflows/python-runtime-release.yml](.github/workflows/python-runtime-release.yml)
- [.github/workflows/python-sdk-release.yml](.github/workflows/python-sdk-release.yml)
- [codex-rs/exec/src/event_processor_with_human_output_tests.rs](codex-rs/exec/src/event_processor_with_human_output_tests.rs)
- [codex-rs/exec/src/event_processor_with_jsonl_output.rs](codex-rs/exec/src/event_processor_with_jsonl_output.rs)
- [codex-rs/exec/src/event_processor_with_jsonl_output_tests.rs](codex-rs/exec/src/event_processor_with_jsonl_output_tests.rs)
- [codex-rs/exec/src/exec_events.rs](codex-rs/exec/src/exec_events.rs)
- [codex-rs/exec/tests/event_processor_with_json_output.rs](codex-rs/exec/tests/event_processor_with_json_output.rs)
- [codex-rs/exec/tests/suite/add_dir.rs](codex-rs/exec/tests/suite/add_dir.rs)
- [codex-rs/exec/tests/suite/agents_md.rs](codex-rs/exec/tests/suite/agents_md.rs)
- [scripts/format.py](scripts/format.py)
- [sdk/python-runtime/README.md](sdk/python-runtime/README.md)
- [sdk/python/README.md](sdk/python/README.md)
- [sdk/python/_runtime_setup.py](sdk/python/_runtime_setup.py)
- [sdk/python/docs/api-reference.md](sdk/python/docs/api-reference.md)
- [sdk/python/docs/faq.md](sdk/python/docs/faq.md)
- [sdk/python/docs/getting-started.md](sdk/python/docs/getting-started.md)
- [sdk/python/examples/README.md](sdk/python/examples/README.md)
- [sdk/python/notebooks/sdk_walkthrough.ipynb](sdk/python/notebooks/sdk_walkthrough.ipynb)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/scripts/update_sdk_artifacts.py](sdk/python/scripts/update_sdk_artifacts.py)
- [sdk/python/src/openai_codex/__init__.py](sdk/python/src/openai_codex/__init__.py)
- [sdk/python/src/openai_codex/api.py](sdk/python/src/openai_codex/api.py)
- [sdk/python/src/openai_codex/generated/notification_registry.py](sdk/python/src/openai_codex/generated/notification_registry.py)
- [sdk/python/src/openai_codex/generated/v2_all.py](sdk/python/src/openai_codex/generated/v2_all.py)
- [sdk/python/src/openai_codex/types.py](sdk/python/src/openai_codex/types.py)
- [sdk/python/tests/test_artifact_workflow_and_binaries.py](sdk/python/tests/test_artifact_workflow_and_binaries.py)
- [sdk/python/tests/test_async_client_behavior.py](sdk/python/tests/test_async_client_behavior.py)
- [sdk/python/tests/test_client_rpc_methods.py](sdk/python/tests/test_client_rpc_methods.py)
- [sdk/python/tests/test_contract_generation.py](sdk/python/tests/test_contract_generation.py)
- [sdk/python/tests/test_public_api_runtime_behavior.py](sdk/python/tests/test_public_api_runtime_behavior.py)
- [sdk/python/tests/test_public_api_signatures.py](sdk/python/tests/test_public_api_signatures.py)
- [sdk/python/tests/test_real_app_server_integration.py](sdk/python/tests/test_real_app_server_integration.py)
- [sdk/python/uv.lock](sdk/python/uv.lock)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/eslint.config.js](sdk/typescript/eslint.config.js)
- [sdk/typescript/samples/basic_streaming.ts](sdk/typescript/samples/basic_streaming.ts)
- [sdk/typescript/src/codex.ts](sdk/typescript/src/codex.ts)
- [sdk/typescript/src/codexOptions.ts](sdk/typescript/src/codexOptions.ts)
- [sdk/typescript/src/events.ts](sdk/typescript/src/events.ts)
- [sdk/typescript/src/exec.ts](sdk/typescript/src/exec.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/items.ts](sdk/typescript/src/items.ts)
- [sdk/typescript/src/thread.ts](sdk/typescript/src/thread.ts)
- [sdk/typescript/src/threadOptions.ts](sdk/typescript/src/threadOptions.ts)
- [sdk/typescript/src/turnOptions.ts](sdk/typescript/src/turnOptions.ts)
- [sdk/typescript/tests/abort.test.ts](sdk/typescript/tests/abort.test.ts)
- [sdk/typescript/tests/codexExecSpy.ts](sdk/typescript/tests/codexExecSpy.ts)
- [sdk/typescript/tests/exec.test.ts](sdk/typescript/tests/exec.test.ts)
- [sdk/typescript/tests/responsesProxy.ts](sdk/typescript/tests/responsesProxy.ts)
- [sdk/typescript/tests/run.test.ts](sdk/typescript/tests/run.test.ts)
- [sdk/typescript/tests/runStreamed.test.ts](sdk/typescript/tests/runStreamed.test.ts)

</details>



Open Interpreter (Codex) is designed to be consumed not just as a standalone CLI or TUI, but as an embedded agent within larger systems. Integration is achieved through high-level SDKs (TypeScript and Python), standardized protocols for editor support, and a dedicated network security layer.

## TypeScript SDK

The `@openai/codex-sdk` package is the primary vehicle for integrating Open Interpreter into Node.js applications, such as Electron-based IDEs or automated backend workflows [sdk/typescript/README.md:1-13](). 

The SDK operates by wrapping the `codex` Rust binary and communicating via a JSONL event bridge over stdin/stdout [sdk/typescript/README.md:5-6](). This ensures that the agent's logic remains consistent between the CLI and external integrations.

### Key Components
*   **`Codex` Class**: The main entry point for configuring the environment, including API keys, base URLs, and global configuration overrides [sdk/typescript/src/codex.ts:15-30]().
*   **`Thread` Class**: Manages a conversation session. It provides the `run()` method for simple request-response cycles and `runStreamed()` for real-time event processing [sdk/typescript/src/thread.ts:41-139]().
*   **`CodexExec`**: An internal utility that handles the `spawn` of the Rust process and the parsing of the JSONL stream into TypeScript objects [sdk/typescript/src/exec.ts:63-227]().

For implementation details, see [TypeScript SDK](#9.1).

## Python SDK

The `openai-codex` Python package allows for deep integration into Python-based data science workflows, automation scripts, and backend services [sdk/python/README.md:1-12]().

### Key Components
*   **`Codex` Client**: Manages authentication (ChatGPT, Device Code, or API Key) and lifecycle [sdk/python/README.md:31-60]().
*   **`Thread` Management**: Allows starting new threads or resuming existing ones from the local state database [sdk/python/README.md:19-29]().
*   **App Server Integration**: Unlike the TypeScript SDK which wraps the CLI, the Python SDK can also communicate with the `app-server` daemon via JSON-RPC 2.0 [sdk/python/tests/test_client_rpc_methods.py:1-50]().

For implementation details, see [Python SDK](#9.2).

## ACP and Editor Integration

Open Interpreter supports the **Agent Client Protocol (ACP)**, allowing it to function as a drop-in replacement for OpenAI Codex in supported editors like Zed.

*   **ACP Server**: The `acp-server` crate implements the protocol, enabling editors to treat Open Interpreter as a local agent that can read files, run commands, and provide code suggestions [codex-rs/exec/tests/event_processor_with_json_output.rs:1-30]().
*   **Event Mapping**: The system uses `EventProcessorWithJsonOutput` to translate internal Rust events into the standardized JSON formats required by external clients [codex-rs/exec/src/event_processor_with_jsonl_output.rs:58-140]().

For details on protocol specs and editor setup, see [ACP and Editor Integration](#9.3).

## Network Proxy

Security is a core pillar of external integration. The `network-proxy` crate provides a local network policy enforcement layer that intercepts agent traffic to ensure compliance with security boundaries.

### Capabilities
*   **Protocol Support**: Provides both an HTTP proxy and a SOCKS5 proxy to intercept outgoing tool-generated traffic.
*   **Policy Enforcement**: Implements an allow/deny system for domains and Unix sockets, preventing unauthorized data exfiltration during tool use.
*   **Integration with Sandbox**: The proxy integrates with the platform-specific sandboxes (Bubblewrap, Seatbelt) to ensure the agent's only path to the internet is through the controlled proxy.

For configuration details and security architecture, see [Network Proxy](#9.4).

## Architecture: SDK to Core Bridge

The following diagrams illustrate how the SDKs bridge the "Natural Language Space" of the user to the "Code Entity Space" of the Rust core.

### SDK Execution Flow (TypeScript)
```mermaid
graph TD
    subgraph "TypeScript (Natural Language Space)"
        User["User Input"] --> Thread["Thread.run() [sdk/typescript/src/thread.ts]"]
        Thread --> CodexExec["CodexExec.run() [sdk/typescript/src/exec.ts]"]
    end

    subgraph "Rust Core (Code Entity Space)"
        CodexExec -- "spawn('codex exec --experimental-json')" --> Main["run_main [codex-rs/exec/src/main.rs]"]
        Main --> Proc["EventProcessorWithJsonOutput [codex-rs/exec/src/event_processor_with_jsonl_output.rs]"]
        Proc --> JSONL["Stdout (JSONL Events)"]
    end

    JSONL -- "readline" --> CodexExec
    CodexExec --> Thread
```
**Sources:** [sdk/typescript/src/thread.ts:70-112](), [sdk/typescript/src/exec.ts:86-184](), [codex-rs/exec/src/event_processor_with_jsonl_output.rs:81-115]()

### Protocol Translation (Rust)
```mermaid
graph LR
    subgraph "Internal Events"
        SN["ServerNotification [codex-app-server-protocol]"]
    end

    subgraph "Translation Layer [codex-rs/exec/src/event_processor_with_jsonl_output.rs]"
        SN --> Map["map_item_with_id"]
        Map --> TE["ThreadEvent [codex-rs/exec/src/exec_events.rs]"]
    end

    subgraph "External Output"
        TE -- "serde_json::to_string" --> Stdout["JSONL Line"]
    end
```
**Sources:** [codex-rs/exec/src/event_processor_with_jsonl_output.rs:141-180](), [codex-rs/exec/src/exec_events.rs:9-37]()

## Integration Summary Table

| Integration Type | Primary Interface | Data Format | Use Case |
| :--- | :--- | :--- | :--- |
| **TypeScript SDK** | `npm @openai/codex-sdk` | JSONL over Stdio | Custom JS/TS Apps, Electron |
| **Python SDK** | `pip openai-codex` | JSON-RPC 2.0 / Stdio | Data Science, Python Automation |
| **ACP Server** | `codex --acp` | JSON-RPC 2.0 | Zed, VS Code, JetBrains |
| **Network Proxy** | `HTTP_PROXY` / `ALL_PROXY` | HTTP/SOCKS5 | Security Sandboxing, Air-gapping |

**Sources:** [sdk/typescript/README.md:1-6](), [sdk/python/README.md:1-12](), [codex-rs/exec/src/exec_events.rs:9-37]()

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dotslash-config.json](.github/dotslash-config.json)
- [codex-cli/.gitignore](codex-cli/.gitignore)
- [codex-cli/bin/codex.js](codex-cli/bin/codex.js)
- [codex-cli/scripts/README.md](codex-cli/scripts/README.md)
- [codex-cli/scripts/build_npm_package.py](codex-cli/scripts/build_npm_package.py)
- [codex-rs/exec/src/event_processor_with_human_output_tests.rs](codex-rs/exec/src/event_processor_with_human_output_tests.rs)
- [codex-rs/exec/src/event_processor_with_jsonl_output.rs](codex-rs/exec/src/event_processor_with_jsonl_output.rs)
- [codex-rs/exec/src/event_processor_with_jsonl_output_tests.rs](codex-rs/exec/src/event_processor_with_jsonl_output_tests.rs)
- [codex-rs/exec/src/exec_events.rs](codex-rs/exec/src/exec_events.rs)
- [codex-rs/exec/tests/event_processor_with_json_output.rs](codex-rs/exec/tests/event_processor_with_json_output.rs)
- [codex-rs/exec/tests/suite/add_dir.rs](codex-rs/exec/tests/suite/add_dir.rs)
- [codex-rs/exec/tests/suite/agents_md.rs](codex-rs/exec/tests/suite/agents_md.rs)
- [scripts/stage_npm_packages.py](scripts/stage_npm_packages.py)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/eslint.config.js](sdk/typescript/eslint.config.js)
- [sdk/typescript/samples/basic_streaming.ts](sdk/typescript/samples/basic_streaming.ts)
- [sdk/typescript/src/codex.ts](sdk/typescript/src/codex.ts)
- [sdk/typescript/src/codexOptions.ts](sdk/typescript/src/codexOptions.ts)
- [sdk/typescript/src/events.ts](sdk/typescript/src/events.ts)
- [sdk/typescript/src/exec.ts](sdk/typescript/src/exec.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/items.ts](sdk/typescript/src/items.ts)
- [sdk/typescript/src/thread.ts](sdk/typescript/src/thread.ts)
- [sdk/typescript/src/threadOptions.ts](sdk/typescript/src/threadOptions.ts)
- [sdk/typescript/src/turnOptions.ts](sdk/typescript/src/turnOptions.ts)
- [sdk/typescript/tests/abort.test.ts](sdk/typescript/tests/abort.test.ts)
- [sdk/typescript/tests/codexExecSpy.ts](sdk/typescript/tests/codexExecSpy.ts)
- [sdk/typescript/tests/exec.test.ts](sdk/typescript/tests/exec.test.ts)
- [sdk/typescript/tests/responsesProxy.ts](sdk/typescript/tests/responsesProxy.ts)
- [sdk/typescript/tests/run.test.ts](sdk/typescript/tests/run.test.ts)
- [sdk/typescript/tests/runStreamed.test.ts](sdk/typescript/tests/runStreamed.test.ts)

</details>



The `@openai/codex-sdk` package provides a high-level TypeScript interface for embedding Open Interpreter into external applications. It functions as a wrapper around the `codex` CLI, orchestrating the underlying Rust core via a JSONL event bridge over standard input and output [[sdk/typescript/README.md:1-6]]().

## Core Architecture

The SDK is built on a layered architecture that bridges the TypeScript environment with the high-performance Rust execution engine.

### Data Flow Overview
1.  **TypeScript Entry Point**: The user interacts with the `Codex` and `Thread` classes [[sdk/typescript/src/index.ts:26-29]]().
2.  **Process Spawning**: The `CodexExec` class spawns the `codex` binary with the `exec` subcommand and the `--experimental-json` flag [[sdk/typescript/src/exec.ts:86-87]]().
3.  **JSONL Bridge**: The Rust core's `EventProcessorWithJsonOutput` emits structured `ThreadEvent` objects as JSONL strings to `stdout` [[codex-rs/exec/src/event_processor_with_jsonl_output.rs:104-115]]().
4.  **Event Processing**: The SDK parses these strings using `JSON.parse` and yields them via an `AsyncGenerator` [[sdk/typescript/src/thread.ts:97-108]]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language requests from the SDK are translated into specific code entities and process executions.

**SDK Execution Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (TS SDK)"
        A["Thread.run(input)"] --> B["normalizeInput(input)"]
        B --> C["CodexExec.run(args)"]
    end

    subgraph "Code Entity Space (Rust Core)"
        C -- "spawn('codex exec')" --> D["run_main()"]
        D --> E["EventProcessorWithJsonOutput"]
        E -- "JSONL Stream" --> F["ThreadEvent"]
    end

    subgraph "Thread Entities"
        F --> G["AgentMessageItem"]
        F --> H["CommandExecutionItem"]
        F --> I["FileChangeItem"]
        F --> J["McpToolCallItem"]
    end
```
Sources: [[sdk/typescript/src/thread.ts:141-155]](), [[sdk/typescript/src/exec.ts:86-184]](), [[codex-rs/exec/src/event_processor_with_jsonl_output.rs:141-210]](), [[codex-rs/exec/src/exec_events.rs:102-130]]()

---

## Key Classes and Interfaces

### `Codex` Class
The primary entry point for the SDK. It manages global configuration such as `baseUrl`, `apiKey`, and environment variables [[sdk/typescript/src/codex.ts:5-13]]().

*   `startThread(options?)`: Initializes a new `Thread` instance with optional configuration for the model, sandbox, and working directory [[sdk/typescript/src/codex.ts:21-26]]().
*   `resumeThread(id)`: Reconstructs a `Thread` object from a persisted session ID, allowing continuation of previous conversations [[sdk/typescript/src/codex.ts:28-31]]().

### `Thread` Class
Manages the state and lifecycle of a specific conversation thread [[sdk/typescript/src/thread.ts:41-50]]().

*   `run(input, options)`: A convenience method that buffers the stream and returns a completed `Turn` object containing the final response, items, and usage statistics [[sdk/typescript/src/thread.ts:115-138]]().
*   `runStreamed(input, options)`: Returns an `AsyncGenerator<ThreadEvent>` for real-time updates of agent actions [[sdk/typescript/src/thread.ts:66-68]]().

### `CodexExec` Class
The low-level process manager that handles `node:child_process.spawn`. It resolves the path to the native `codex` binary based on the platform and architecture [[sdk/typescript/src/exec.ts:47-81]](). It translates SDK options into CLI flags.

**Command Flag Mapping**
| SDK Option | CLI Flag / Config | Source |
| :--- | :--- | :--- |
| `sandboxMode` | `--sandbox` | [[sdk/typescript/src/exec.ts:106-108]]() |
| `workingDirectory` | `--cd` | [[sdk/typescript/src/exec.ts:110-112]]() |
| `outputSchemaFile` | `--output-schema` | [[sdk/typescript/src/exec.ts:124-126]]() |
| `threadId` | `resume <id>` | [[sdk/typescript/src/exec.ts:151-153]]() |
| `networkAccessEnabled`| `sandbox_workspace_write.network_access` | [[sdk/typescript/src/exec.ts:132-137]]() |

---

## Event System

The SDK consumes a stream of `ThreadEvent` objects emitted by the Rust `EventProcessorWithJsonOutput` [[codex-rs/exec/src/event_processor_with_jsonl_output.rs:81-93]]().

### Thread Events
The following events define the turn lifecycle:
*   `thread.started`: Contains the `thread_id` generated by the core [[codex-rs/exec/src/exec_events.rs:39-43]]().
*   `turn.started` / `turn.completed`: Marks the boundaries of a single model interaction [[codex-rs/exec/src/exec_events.rs:45-52]]().
*   `item.started` / `item.updated` / `item.completed`: Reports on specific granular actions like tool calls or message generation [[codex-rs/exec/src/exec_events.rs:72-85]]().

### Item Types
The `ThreadItem` encompasses various agent activities:
*   `AgentMessage`: Natural language or structured JSON output [[codex-rs/exec/src/exec_events.rs:132-137]]().
*   `CommandExecution`: Shell command details, aggregated output, and exit codes [[codex-rs/exec/src/exec_events.rs:157-163]]().
*   `FileChange`: Paths and types of modifications (Add/Delete/Update) [[codex-rs/exec/src/exec_events.rs:182-186]]().
*   `McpToolCall`: Invocations of Model Context Protocol tools [[codex-rs/exec/src/exec_events.rs:118-118]]().

**Event Lifecycle Flow**
```mermaid
sequenceDiagram
    participant U as User (TS)
    participant T as Thread Class
    participant E as CodexExec (CLI Wrapper)
    participant R as Rust Core (codex exec)

    U->>T: runStreamed("ls")
    T->>E: run({ input: "ls", ... })
    E->>R: spawn("codex", ["exec", "--experimental-json"])
    E->>R: stdin.write("ls")
    R->>E: stdout JSONL "thread.started"
    E->>T: yield ThreadEvent
    T->>T: update this._id
    R->>E: stdout JSONL "item.started" (CommandExecution)
    R->>E: stdout JSONL "item.completed" (CommandExecution)
    R->>E: stdout JSONL "turn.completed"
    T->>U: Stream closes
```
Sources: [[sdk/typescript/src/thread.ts:70-112]](), [[sdk/typescript/src/exec.ts:181-224]](), [[codex-rs/exec/src/event_processor_with_jsonl_output.rs:104-115]](), [[codex-rs/exec/src/exec_events.rs:9-37]]()

---

## Structured Output

The SDK supports forcing the agent to respond in a specific JSON format by providing a JSON Schema [[sdk/typescript/README.md:53-56]]().

1.  **Schema Preparation**: The SDK writes the provided schema to a temporary file using `createOutputSchemaFile` [[sdk/typescript/src/thread.ts:74-74]]().
2.  **CLI Invocation**: The path to this file is passed via the `--output-schema` flag in `CodexExec` [[sdk/typescript/src/exec.ts:124-126]]() [[sdk/typescript/src/thread.ts:87-87]]().
3.  **Agent Enforcement**: The Rust core uses this schema to constrain the model's output [[codex-rs/exec/src/event_processor_with_jsonl_output.rs:146-149]]().
4.  **Result**: The resulting `AgentMessageItem` contains the valid JSON string [[codex-rs/exec/src/exec_events.rs:135-137]]().

---

## Responses API Proxy

The `codex-responses-api-proxy` is a utility used to secure and proxy OpenAI-compatible API requests. In the context of the SDK, it is primarily used in the test suite to mock LLM responses [[sdk/typescript/tests/run.test.ts:21-25]]().

### Integration and Staging
The proxy is packaged as a standalone binary and can be staged for release via the monorepo's build scripts [[codex-cli/scripts/build_npm_package.py:80-80]](). It is included in the `.github/dotslash-config.json` for platform-specific distribution [[.github/dotslash-config.json:59-86]]().

### Purpose in SDK
*   **Testing**: The `startResponsesTestProxy` function allows the TypeScript test suite to simulate SSE (Server-Sent Events) from an LLM [[sdk/typescript/tests/run.test.ts:14-16]]().
*   **Decoupling**: It allows the SDK to be tested without making real network calls to OpenAI, while still exercising the full `CodexExec` and JSONL parsing logic [[sdk/typescript/tests/run.test.ts:21-50]]().

Sources: [[codex-cli/scripts/build_npm_package.py:80-80]](), [[.github/dotslash-config.json:59-86]](), [[sdk/typescript/tests/run.test.ts:21-50]]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-runtime-build.yml](.github/workflows/python-runtime-build.yml)
- [.github/workflows/python-runtime-release.yml](.github/workflows/python-runtime-release.yml)
- [.github/workflows/python-sdk-release.yml](.github/workflows/python-sdk-release.yml)
- [scripts/format.py](scripts/format.py)
- [sdk/python-runtime/README.md](sdk/python-runtime/README.md)
- [sdk/python/README.md](sdk/python/README.md)
- [sdk/python/_runtime_setup.py](sdk/python/_runtime_setup.py)
- [sdk/python/docs/api-reference.md](sdk/python/docs/api-reference.md)
- [sdk/python/docs/faq.md](sdk/python/docs/faq.md)
- [sdk/python/docs/getting-started.md](sdk/python/docs/getting-started.md)
- [sdk/python/examples/README.md](sdk/python/examples/README.md)
- [sdk/python/notebooks/sdk_walkthrough.ipynb](sdk/python/notebooks/sdk_walkthrough.ipynb)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/scripts/update_sdk_artifacts.py](sdk/python/scripts/update_sdk_artifacts.py)
- [sdk/python/src/openai_codex/__init__.py](sdk/python/src/openai_codex/__init__.py)
- [sdk/python/src/openai_codex/api.py](sdk/python/src/openai_codex/api.py)
- [sdk/python/src/openai_codex/generated/notification_registry.py](sdk/python/src/openai_codex/generated/notification_registry.py)
- [sdk/python/src/openai_codex/generated/v2_all.py](sdk/python/src/openai_codex/generated/v2_all.py)
- [sdk/python/src/openai_codex/types.py](sdk/python/src/openai_codex/types.py)
- [sdk/python/tests/test_artifact_workflow_and_binaries.py](sdk/python/tests/test_artifact_workflow_and_binaries.py)
- [sdk/python/tests/test_async_client_behavior.py](sdk/python/tests/test_async_client_behavior.py)
- [sdk/python/tests/test_client_rpc_methods.py](sdk/python/tests/test_client_rpc_methods.py)
- [sdk/python/tests/test_contract_generation.py](sdk/python/tests/test_contract_generation.py)
- [sdk/python/tests/test_public_api_runtime_behavior.py](sdk/python/tests/test_public_api_runtime_behavior.py)
- [sdk/python/tests/test_public_api_signatures.py](sdk/python/tests/test_public_api_signatures.py)
- [sdk/python/tests/test_real_app_server_integration.py](sdk/python/tests/test_real_app_server_integration.py)
- [sdk/python/uv.lock](sdk/python/uv.lock)

</details>



This page documents the `openai-codex` Python package, which provides a Python SDK for interacting with the Open Interpreter app server. It covers the core `Codex` class, thread management functions like `thread_start()` and `run()`, the `TurnResult` object, streaming capabilities, various authentication flows (ChatGPT, device code, API key), and its integration with the app server via JSON-RPC.

## Installation and Quickstart

The `openai-codex` Python SDK can be installed using `pip` [sdk/python/README.md:10-10]():
```bash
pip install openai-codex
```
It requires Python `>=3.10` [sdk/python/docs/getting-started.md:16-16](). The SDK automatically installs its compatible `openai-codex-cli-bin` runtime dependency [sdk/python/docs/getting-started.md:19-20]().

A quickstart example demonstrates how to initiate a `Codex` instance, start a thread, and run a turn [sdk/python/README.md:19-26]():
```python
from openai_codex import Codex

with Codex() as codex:
    thread = codex.thread_start()
    result = thread.run("Explain this repository in three bullets.")
    print(result.final_response)
```
The `thread.run(...)` method returns a `TurnResult` object containing the final response, collected items, and token usage [sdk/python/README.md:28-29]().

Sources:
- [sdk/python/README.md:10-29]()
- [sdk/python/docs/getting-started.md:16-20]()

## The `Codex` Class

The `Codex` class is the primary entry point for interacting with the Open Interpreter app server in a synchronous manner [sdk/python/docs/api-reference.md:53-53](). An asynchronous counterpart, `AsyncCodex`, is also available for async applications [sdk/python/docs/api-reference.md:86-86]().

The `Codex` class can be instantiated with an optional `CodexConfig` object [sdk/python/docs/api-reference.md:56-56](). It is designed to be used as a context manager to ensure proper resource cleanup [sdk/python/docs/api-reference.md:77-81]():
```python
with Codex() as codex:
    # ... interact with codex
```
The `Codex` constructor is "eager," meaning it starts the transport and calls `initialize` during `__init__` [sdk/python/docs/faq.md:95-95]().

Key properties and methods of the `Codex` class include:
- `metadata`: Returns `InitializeResponse` containing server information [sdk/python/docs/api-reference.md:61-61]().
- `close()`: Closes the client connection [sdk/python/docs/api-reference.md:62-62]().
- `login_api_key(api_key: str)`: Authenticates with an API key [sdk/python/docs/api-reference.md:63-63]().
- `login_chatgpt()`: Initiates ChatGPT browser login [sdk/python/docs/api-reference.md:64-64]().
- `login_chatgpt_device_code()`: Initiates device-code login [sdk/python/docs/api-reference.md:65-65]().
- `account(*, refresh_token: bool = False)`: Retrieves account information [sdk/python/docs/api-reference.md:66-66]().
- `logout()`: Clears current authentication [sdk/python/docs/api-reference.md:67-67]().
- `thread_start(...)`: Starts a new conversation thread [sdk/python/docs/api-reference.md:68-68]().
- `thread_list(...)`: Lists existing threads [sdk/python/docs/api-reference.md:69-69]().
- `thread_resume(thread_id: str, ...)`: Resumes an existing thread [sdk/python/docs/api-reference.md:70-70]().
- `thread_fork(thread_id: str, ...)`: Forks an existing thread [sdk/python/docs/api-reference.md:71-71]().
- `thread_archive(thread_id: str)`: Archives a thread [sdk/python/docs/api-reference.md:72-72]().
- `thread_unarchive(thread_id: str)`: Unarchives a thread [sdk/python/docs/api-reference.md:73-73]().
- `models(*, include_hidden: bool = False)`: Lists available models [sdk/python/docs/api-reference.md:74-74]().

Sources:
- [sdk/python/docs/api-reference.md:53-74]()
- [sdk/python/docs/faq.md:95-95]()

## Thread Management

The SDK provides methods for managing conversation threads, including starting new ones, resuming existing ones, and forking them.

### `thread_start()`

The `codex.thread_start()` method creates a new conversation thread [sdk/python/docs/api-reference.md:68-68](). It accepts various parameters to configure the new thread, such as `approval_mode`, `base_instructions`, `cwd`, `developer_instructions`, `ephemeral`, `model`, `model_provider`, `personality`, and `sandbox` [sdk/python/docs/api-reference.md:68-68]().

Example:
```python
from openai_codex import Codex, Sandbox

with Codex() as codex:
    thread = codex.thread_start(sandbox=Sandbox.workspace_write)
    # ...
```
The `sandbox` parameter controls the agent's access to the filesystem [sdk/python/docs/getting-started.md:76-76](). Available presets are `Sandbox.read_only`, `Sandbox.workspace_write`, and `Sandbox.full_access` [sdk/python/docs/getting-started.md:89-94]().

### `thread_resume()`

To continue an existing thread, use `codex.thread_resume(thread_id)` [sdk/python/docs/api-reference.md:70-70](). This method takes the `thread_id` as an argument and returns a `Thread` object [sdk/python/docs/getting-started.md:114-114]().

Example:
```python
with Codex() as codex:
    thread = codex.thread_resume("thr_123")
    print(thread.run("Continue where we left off.").final_response)
```

### `Thread.run()` and `TurnResult`

The `Thread.run()` method starts a turn, waits for its completion, and returns a `TurnResult` object [sdk/python/docs/getting-started.md:69-70](). It accepts either a plain string for text input or a structured `Input` object for multimodal or complex inputs [sdk/python/docs/api-reference.md:167-168]().

The `TurnResult` object encapsulates the outcome of a turn and has the following fields [sdk/python/docs/api-reference.md:171-179]():
- `id: str`: The ID of the turn.
- `status: TurnStatus`: The status of the turn (e.g., `completed`, `failed`).
- `error: TurnError | None`: Error details if the turn failed.
- `started_at: int | None`: Timestamp when the turn started.
- `completed_at: int | None`: Timestamp when the turn completed.
- `duration_ms: int | None`: Duration of the turn in milliseconds.
- `final_response: str | None`: The final text response from the agent.
- `items: list[ThreadItem]`: A list of items produced during the turn.
- `usage: ThreadTokenUsage | None`: Token usage statistics.

`final_response` is `None` if the turn finishes without a final answer or a phase-less assistant message [sdk/python/docs/api-reference.md:181-182]().

Sources:
- [sdk/python/docs/api-reference.md:68-70]()
- [sdk/python/docs/api-reference.md:167-182]()
- [sdk/python/docs/getting-started.md:69-70]()
- [sdk/python/docs/getting-started.md:76-76]()
- [sdk/python/docs/getting-started.md:89-94]()
- [sdk/python/docs/getting-started.md:114-114]()

## Streaming with `TurnHandle`

For scenarios requiring real-time updates, progress UIs, or custom event handling, the SDK provides streaming capabilities through `TurnHandle` and `AsyncTurnHandle` [sdk/python/docs/faq.md:25-25]().

Instead of `Thread.run()`, you can use `Thread.turn()` to get a `TurnHandle` [sdk/python/docs/getting-started.md:73-73]():
```python
from openai_codex import Codex

with Codex() as codex:
    thread = codex.thread_start()
    handle = thread.turn("Perform a task.")
    # Now you can stream events from the handle
```

The `TurnHandle` object has a `stream()` method that yields raw `Notification` objects, allowing you to react event-by-event [sdk/python/docs/faq.md:25-25]().

```python
from openai_codex import Codex

with Codex() as codex:
    thread = codex.thread_start()
    handle = thread.turn("Perform a task.")
    for notification in handle.stream():
        # Process each notification as it arrives
        print(notification)
```
The `TurnHandle.run()` method is also available to consume events for an existing turn handle and return a `TurnResult` [sdk/python/docs/faq.md:24-24]().

Sources:
- [sdk/python/docs/faq.md:24-25]()
- [sdk/python/docs/getting-started.md:73-73]()

## Authentication Flows

The SDK supports several authentication methods, reusing existing Codex authentication automatically if available [sdk/python/README.md:33-33]().

### ChatGPT Browser Login

To explicitly initiate ChatGPT browser login, use `codex.login_chatgpt()` [sdk/python/README.md:35-35](). This returns a `ChatgptLoginHandle` object [sdk/python/docs/api-reference.md:64-64]():
```python
from openai_codex import Codex

with Codex() as codex:
    login = codex.login_chatgpt()
    print(login.auth_url)
    print(login.wait().success)
```
The `ChatgptLoginHandle` provides `auth_url` for the user to open in a browser and a `wait()` method to block until login completion [sdk/python/docs/api-reference.md:127-129](). It also has a `cancel()` method [sdk/python/docs/api-reference.md:130-130]().

### Device Code Login

For device-code login, use `codex.login_chatgpt_device_code()` [sdk/python/README.md:46-46](). This returns a `DeviceCodeLoginHandle` [sdk/python/docs/api-reference.md:65-65]():
```python
with Codex() as codex:
    login = codex.login_chatgpt_device_code()
    print(login.verification_url, login.user_code)
    login.wait()
```
The `DeviceCodeLoginHandle` provides `verification_url` and `user_code` for the user to enter, and a `wait()` method to await completion [sdk/python/docs/api-reference.md:136-138](). It also has a `cancel()` method [sdk/python/docs/api-reference.md:139-139]().

### API Key Login

To authenticate with an API key, use `codex.login_api_key("sk-...")` [sdk/python/README.md:56-56]():
```python
with Codex() as codex:
    codex.login_api_key("sk-...")
```
API key login completes synchronously and does not return a handle [sdk/python/docs/api-reference.md:144-144]().

Sources:
- [sdk/python/README.md:33-59]()
- [sdk/python/docs/api-reference.md:64-65]()
- [sdk/python/docs/api-reference.md:127-144]()

## Integration with App Server via JSON-RPC

The Python SDK communicates with the Open Interpreter app server using JSON-RPC 2.0. The SDK handles the underlying protocol details, exposing a Pythonic API to developers.

The SDK's public API keyword arguments are in `snake_case` (e.g., `approval_mode`, `base_instructions`), which are then mapped to the wire `camelCase` expected by the app server (e.g., `approvalPolicy`, `baseInstructions`) [sdk/python/docs/faq.md:50-63]().

For example, when `Codex.thread_start()` is called with `sandbox=Sandbox.workspace_write`, the SDK translates this into the appropriate JSON-RPC parameters for the app server. The `Sandbox` enum values map to specific sandbox policies and modes on the wire [sdk/python/tests/test_public_api_runtime_behavior.py:164-187]().

### App Server Protocol Interaction

The SDK internally uses a client to send JSON-RPC requests and receive responses and notifications from the app server. This interaction is abstracted away from the user.

**Diagram: Python SDK to App Server Interaction**
```mermaid
graph TD
    A[Python SDK] -->|Calls methods like thread_start(), run()| B(Codex Class)
    B --> C{Internal Client}
    C -->|JSON-RPC Request| D[App Server]
    D -->|JSON-RPC Response/Notification| C
    C --> B
    B --> A
```
Sources:
- [sdk/python/docs/faq.md:50-63]()
- [sdk/python/tests/test_public_api_runtime_behavior.py:164-187]()

## Error Handling and Retries

The SDK provides specific error types for common issues and a utility for retrying transient failures.

- `CodexError`: Base class for SDK-specific errors [sdk/python/tests/test_public_api_signatures.py:52-52]().
- `TransportClosedError`: Indicates the communication transport is closed [sdk/python/tests/test_public_api_signatures.py:53-53]().
- `JsonRpcError`: Base for JSON-RPC specific errors [sdk/python/tests/test_public_api_signatures.py:54-54]().
- `CodexRpcError`: Specific RPC errors from Codex [sdk/python/tests/test_public_api_signatures.py:55-55]().
- `ParseError`, `InvalidRequestError`, `MethodNotFoundError`, `InvalidParamsError`, `InternalRpcError`: Standard JSON-RPC errors [sdk/python/tests/test_public_api_signatures.py:56-60]().
- `ServerBusyError`: Indicates the server is overloaded [sdk/python/tests/test_public_api_signatures.py:61-61]().
- `RetryLimitExceededError`: Raised when retries are exhausted [sdk/python/tests/test_public_api_signatures.py:62-62]().

The `retry_on_overload()` utility function is provided for safely retrying operations that encounter `ServerBusyError` [sdk/python/tests/test_public_api_signatures.py:51-51](). It's important not to blindly retry all errors; for instance, `InvalidParamsError` or `MethodNotFoundError` usually indicate a problem with the input or an incompatible runtime [sdk/python/docs/faq.md:113-115]().

Sources:
- [sdk/python/docs/faq.md:113-115]()
- [sdk/python/tests/test_public_api_signatures.py:51-62]()

## Asynchronous Client (`AsyncCodex`)

The SDK offers an asynchronous client, `AsyncCodex`, which mirrors the API shape of the synchronous `Codex` class but uses `async`/`await` for non-blocking operations [sdk/python/docs/faq.md:30-31]().

```python
import asyncio

from openai_codex import AsyncCodex, Sandbox


async def main() -> None:
    async with AsyncCodex() as codex:
        thread = await codex.thread_start(sandbox=Sandbox.workspace_write)
        result = await thread.run("Continue where we left off.")
        print(result.final_response)


asyncio.run(main())
```
`AsyncCodex` initializes lazily and is best used with `async with` for explicit startup and shutdown [sdk/python/docs/api-reference.md:96-97]().

**Diagram: Async Python SDK to App Server Interaction**
```mermaid
graph TD
    A[Async Python SDK] -->|Awaits methods like thread_start(), run()| B(AsyncCodex Class)
    B --> C{Internal Async Client}
    C -->|JSON-RPC Request (non-blocking)| D[App Server]
    D -->|JSON-RPC Response/Notification (non-blocking)| C
    C --> B
    B --> A
```
Sources:
- [sdk/python/docs/api-reference.md:96-97]()
- [sdk/python/docs/getting-started.md:121-134]()
- [sdk/python/docs/faq.md:30-31]()

## `pyproject.toml` and Dependencies

The `openai-codex` Python SDK defines its project metadata, dependencies, and build system in `sdk/python/pyproject.toml` [sdk/python/pyproject.toml:1-75]().

Key sections include:
- `[project]`: Defines the package name (`openai-codex`), version (`0.0.0-dev`), description, and Python requirements (`>=3.10`) [sdk/python/pyproject.toml:6-10]().
- `dependencies`: Lists runtime dependencies, notably `openai-codex-cli-bin` with a pinned version (e.g., `==0.137.0a4`) [sdk/python/pyproject.toml:19-19](). This ensures compatibility between the SDK and the underlying CLI binary [sdk/python/docs/faq.md:12-13]().
- `[dependency-groups]`: Specifies development dependencies for formatting (`format`), testing (`test`), and general development (`dev`) [sdk/python/pyproject.toml:27-37]().

The `update_sdk_artifacts.py` script is responsible for managing and updating SDK artifacts, including ensuring the pinned runtime version is correctly reflected and used for schema generation [sdk/python/scripts/update_sdk_artifacts.py:32-39]().

Sources:
- [sdk/python/pyproject.toml:1-75]()
- [sdk/python/docs/faq.md:12-13]()
- [sdk/python/scripts/update_sdk_artifacts.py:32-39]()

---

# Page: ACP and Editor Integration

# ACP and Editor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-bazel-ci/action.yml](.github/actions/setup-bazel-ci/action.yml)
- [.github/actions/setup-ci/action.yml](.github/actions/setup-ci/action.yml)
- [.github/scripts/setup-dev-drive.ps1](.github/scripts/setup-dev-drive.ps1)
- [.github/scripts/test_v8_canary_changes.py](.github/scripts/test_v8_canary_changes.py)
- [.github/scripts/v8_canary_changes.py](.github/scripts/v8_canary_changes.py)
- [.github/workflows/rust-ci-full-nextest-platform.yml](.github/workflows/rust-ci-full-nextest-platform.yml)
- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/acp-server/src/lib.rs](codex-rs/acp-server/src/lib.rs)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/src/interpreter_catalog.rs](codex-rs/app-server/src/interpreter_catalog.rs)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/cli/tests/product_identity.rs](codex-rs/cli/tests/product_identity.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)
- [codex-rs/utils/pty/src/windows_tests.rs](codex-rs/utils/pty/src/windows_tests.rs)
- [codex-rs/windows-sandbox-rs/src/unified_exec/tests.rs](codex-rs/windows-sandbox-rs/src/unified_exec/tests.rs)

</details>



Open Interpreter provides a robust integration layer for IDEs and external editors through the **Agent Client Protocol (ACP)**. By implementing a JSON-RPC 2.0 based server mode, Open Interpreter acts as a drop-in replacement for OpenAI Codex in SDK-driven environments, allowing editors like Zed to leverage local execution, sandboxing, and multi-agent orchestration.

## Agent Client Protocol (ACP) Overview

The Agent Client Protocol is the primary mechanism for bidirectional communication between the Open Interpreter `app-server` and external clients [codex-rs/README.md:3-4](). It utilizes JSON-RPC 2.0 messages over several transport layers, including `stdio`, `unix sockets`, and experimental `websockets` [codex-rs/app-server/Cargo.toml:30-35]().

### Data Flow and Lifecycle
The integration follows a strict handshake and session lifecycle to ensure state consistency between the editor and the agent.

1.  **Initialization**: Clients must send an `initialize` request containing `ClientInfo` (name, version) [codex-rs/app-server-protocol/src/protocol/v2.rs:208-210](). The server responds with environment metadata like `codexHome` and `platformOs` [codex-rs/app-server/src/interpreter_catalog.rs:1-100]() (Implicitly, the app server provides this information).
2.  **Thread Management**: Conversations are encapsulated in `Threads`. Editors can `thread/start` a new session or `thread/resume` a previous one using a unique `ThreadId` [codex-rs/app-server-protocol/src/protocol/v2.rs:219-226]().
3.  **Turn Execution**: User inputs are sent via `turn/start`. This triggers the agent's reasoning and tool-calling loop [codex-rs/core/src/session.rs:1-20]() (The `Session` struct manages the turn lifecycle).
4.  **Event Streaming**: Progress is streamed back as `ServerNotification` objects, such as `item/agentMessage/delta` for text or `item/started` for tool execution [codex-rs/app-server/src/transport.rs:1-20]() (The transport layer handles streaming notifications).

### ACP Interaction Diagram
The following diagram illustrates the relationship between the editor client and the core `app-server` components.

**Editor to App-Server Logic Flow**
```mermaid
graph TD
    subgraph "Editor Space (e.g. Zed)"
        A[("Client (SDK)")] -- "JSON-RPC Request" --> B[("Transport (stdio/unix)")]
    end

    subgraph "App Server Space (codex-rs/app-server)"
        B -- "Raw Bytes" --> C["MessageProcessor"]
        C -- "Dispatch" --> D["CodexMessageProcessor"]
        D -- "Execute" --> E["ThreadManager"]
        E -- "Manage" --> F["CodexThread"]
    end

    subgraph "Execution Space"
        F -- "Tool Call" --> G["UnifiedExecProcessManager"]
        G -- "Spawn" --> H["Sandbox (e.g., bwrap, Seatbelt)"]
    end

    F -- "Streaming Delta" --> I["OutgoingMessageSender"]
    I -- "Notification" --> B
```
Sources: [codex-rs/app-server/src/codex_message_processor.rs:1-20](), [codex-rs/app-server/src/transport.rs:1-20](), [codex-rs/core/src/thread_manager.rs:1-20](), [codex-rs/core/src/codex_thread.rs:1-20](), [codex-rs/core/src/state/service.rs:59]()

## Editor Integration and SDKs

Open Interpreter acts as a drop-in backend for SDKs originally designed for OpenAI Codex. This is achieved by mirroring the Codex API surface while extending it with local-first features like filesystem and network permissions [codex-rs/app-server-protocol/src/protocol/v2.rs:41-46]().

### Key Integration Points
| Feature | Implementation Detail |
| :--- | :--- |
| **Tool Dispatch** | Editors receive `item/started` notifications for shell commands, allowing them to render terminal outputs inline [codex-rs/app-server/src/bespoke_event_handling.rs:53-54](). |
| **Approvals** | The `AskForApproval` mechanism allows the editor to prompt the user before the agent performs sensitive actions (e.g., `fs/write` or `network/access`) [codex-rs/app-server-protocol/src/protocol/v2.rs:62-63](). |
| **File Search** | Integrated `fuzzy_file_search` allows the agent to locate files within the editor's open workspace [codex-rs/app-server/src/codex_message_processor.rs:10-12](). |
| **Permissions** | Clients can pass a `PermissionProfile` during initialization to restrict the agent to specific directories or network rules [codex-rs/app-server-protocol/src/protocol/v2.rs:46-47](). |

### Drop-in Replacement Logic
The `acp-server` crate (and the associated `codex-app-server` binary) handles the translation of high-level editor requests into the internal `CodexThread` state [codex-rs/app-server/src/bespoke_event_handling.rs:117-122](). This allows existing integrations to switch from a cloud-hosted model to a local Open Interpreter instance by simply changing the connection string to a local socket or pipe.

The `codex-cli` binary includes an `Acp` subcommand [codex-rs/cli/src/main.rs:151-152]() which launches the `acp-server` in a mode suitable for editor integration. This mode allows Open Interpreter to act as an ACP agent over standard I/O, enabling seamless communication with external clients.

## Technical Implementation: `CodexMessageProcessor`

The `CodexMessageProcessor` is the central dispatcher for all ACP requests. It maps JSON-RPC methods to internal Rust functions.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "ACP Protocol (codex-rs/app-server-protocol)"
        PR["ClientRequest"] -- "thread/start" --> TS["ThreadStartParams"]
        PR -- "turn/start" --> TUS["TurnStartParams"]
        PR -- "command/exec" --> CE["CommandExecParams"]
    end

    subgraph "Core Implementation (codex-rs/app-server)"
        CMP["CodexMessageProcessor"]
        TS --> CMP
        TUS --> CMP
        CE --> CMP

        CMP -- "calls" --> TM["ThreadManager::start"]
        CMP -- "calls" --> AC["AgentControl::steer"]
        CMP -- "calls" --> UEM["UnifiedExecProcessManager::spawn_command"]
    end

    subgraph "State (codex-rs/core)"
        TM --> CT["CodexThread"]
        AC --> CT
    end
```
Sources: [codex-rs/app-server/src/codex_message_processor.rs:1-50](), [codex-rs/app-server-protocol/src/protocol/v2.rs:213-235](), [codex-rs/core/src/state/service.rs:59]()

### Bespoke Event Handling
Standard JSON-RPC is often insufficient for streaming complex agent behaviors. The `bespoke_event_handling.rs` module manages specialized notifications:
*   **`AgentMessageDeltaNotification`**: Streams incremental text tokens to the editor [codex-rs/app-server/src/bespoke_event_handling.rs:18]().
*   **`CommandExecutionRequestApprovalParams`**: Intercepts tool calls that require user confirmation [codex-rs/app-server/src/bespoke_event_handling.rs:28]().
*   **`McpServerStatusUpdatedNotification`**: Notifies the editor when Model Context Protocol (MCP) servers are connected or disconnected [codex-rs/app-server/src/bespoke_event_handling.rs:59]().

Sources: [codex-rs/app-server/src/bespoke_event_handling.rs:1-110]()

---

# Page: Network Proxy

# Network Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/core/src/config/network_proxy_spec.rs](codex-rs/core/src/config/network_proxy_spec.rs)
- [codex-rs/core/src/config/network_proxy_spec_tests.rs](codex-rs/core/src/config/network_proxy_spec_tests.rs)
- [codex-rs/network-proxy/Cargo.toml](codex-rs/network-proxy/Cargo.toml)
- [codex-rs/network-proxy/README.md](codex-rs/network-proxy/README.md)
- [codex-rs/network-proxy/src/certs.rs](codex-rs/network-proxy/src/certs.rs)
- [codex-rs/network-proxy/src/config.rs](codex-rs/network-proxy/src/config.rs)
- [codex-rs/network-proxy/src/http_proxy.rs](codex-rs/network-proxy/src/http_proxy.rs)
- [codex-rs/network-proxy/src/lib.rs](codex-rs/network-proxy/src/lib.rs)
- [codex-rs/network-proxy/src/mitm.rs](codex-rs/network-proxy/src/mitm.rs)
- [codex-rs/network-proxy/src/mitm_tests.rs](codex-rs/network-proxy/src/mitm_tests.rs)
- [codex-rs/network-proxy/src/native_certs.rs](codex-rs/network-proxy/src/native_certs.rs)
- [codex-rs/network-proxy/src/network_policy.rs](codex-rs/network-proxy/src/network_policy.rs)
- [codex-rs/network-proxy/src/proxy.rs](codex-rs/network-proxy/src/proxy.rs)
- [codex-rs/network-proxy/src/reasons.rs](codex-rs/network-proxy/src/reasons.rs)
- [codex-rs/network-proxy/src/responses.rs](codex-rs/network-proxy/src/responses.rs)
- [codex-rs/network-proxy/src/runtime.rs](codex-rs/network-proxy/src/runtime.rs)
- [codex-rs/network-proxy/src/socks5.rs](codex-rs/network-proxy/src/socks5.rs)
- [codex-rs/network-proxy/src/state.rs](codex-rs/network-proxy/src/state.rs)
- [codex-rs/network-proxy/src/upstream.rs](codex-rs/network-proxy/src/upstream.rs)
- [codex-rs/network-proxy/src/upstream_tests.rs](codex-rs/network-proxy/src/upstream_tests.rs)

</details>



The `codex-network-proxy` crate is Open Interpreter's local network policy enforcement engine. It provides a security layer that sits between the agent's execution environment and the external internet, ensuring that all network requests (HTTP, HTTPS, and SOCKS5) comply with defined allowlists, blocklists, and mode-based restrictions [codex-rs/network-proxy/README.md:1-9]().

## Architecture Overview

The proxy is built on the **Rama** networking framework and provides two primary listeners:
1.  **HTTP Proxy**: Handles standard HTTP and HTTPS (via `CONNECT` tunneling) traffic [codex-rs/network-proxy/src/http_proxy.rs:90-108]().
2.  **SOCKS5 Proxy**: Handles TCP and UDP traffic for applications that do not support HTTP proxies natively [codex-rs/network-proxy/src/socks5.rs:63-86]().

### Code Entity Map: Proxy Orchestration

The following diagram illustrates how the core proxy entities interact to manage the lifecycle and state of the network listeners.

```mermaid
graph TD
    subgraph "Proxy Management"
        NPB["NetworkProxyBuilder"] -- "build()" --> NP["NetworkProxy"]
        NP -- "run()" --> NPH["NetworkProxyHandle"]
        NP -- "spawn" --> HTTP["run_http_proxy"]
        NP -- "spawn" --> SOCKS["run_socks5"]
    end

    subgraph "State & Configuration"
        NPS["NetworkProxyState"] -- "holds" --> CS["ConfigState"]
        CS -- "contains" --> NPC["NetworkProxyConfig"]
        CS -- "contains" --> AS["allow_set (GlobSet)"]
        CS -- "contains" --> DS["deny_set (GlobSet)"]
    end

    NP --> NPS
    HTTP --> NPS
    SOCKS --> NPS
```
**Sources:** [codex-rs/network-proxy/src/proxy.rs:104-181](), [codex-rs/network-proxy/src/state.rs:66-99](), [codex-rs/network-proxy/src/http_proxy.rs:90-95](), [codex-rs/network-proxy/src/socks5.rs:63-69]()

## Network Policy Enforcement

The proxy operates under an **allowlist-first** policy. If the configuration contains no `allow` entries for domains, the proxy blocks requests until an allowlist is configured [codex-rs/network-proxy/README.md:50-53]().

### Policy Decider and Hooks
The `NetworkPolicyDecider` trait allows external components (like the Core Agent) to inject custom logic into the decision-making process [codex-rs/network-proxy/src/network_policy.rs:44](). This is used to implement the **Approval Workflow**, where a user can grant one-time or session-based access to a specific host via the TUI. The decider can return `NetworkDecision::Ask`, which triggers the approval flow [codex-rs/core/src/config/network_proxy_spec.rs:135-138]().

### Network Modes
The proxy supports different operational modes [codex-rs/network-proxy/src/config.rs:29]():
*   **Full**: Default mode allowing all permitted protocols (HTTP, HTTPS, SOCKS5) [codex-rs/network-proxy/src/config.rs:143]().
*   **Limited**: Intended for read-only access. In this mode, only `GET`, `HEAD`, and `OPTIONS` methods are allowed. SOCKS5 UDP and non-HTTPS SOCKS5 TCP are blocked in Limited mode [codex-rs/network-proxy/README.md:110-112](), [codex-rs/network-proxy/src/socks5.rs:121-125]().

### Data Flow: Request Evaluation

This diagram shows the sequence of checks performed when a request arrives at the proxy.

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "http_proxy / socks5"
    participant State as "NetworkProxyState"
    participant Decider as "NetworkPolicyDecider"
    participant Audit as "OTEL Audit"

    Client->>Proxy: Request (Host, Port, Method)
    Proxy->>State: evaluate_host_policy(host)
    
    Note over State: 1. Check Denylist (GlobSet)
    Note over State: 2. Check Allowlist (GlobSet)
    
    alt is_denied
        State-->>Proxy: Blocked(Denied)
    else is_allowed
        State-->>Proxy: Allowed
    else not_in_allowlist
        Proxy->>Decider: decide(NetworkPolicyRequest)
        Decider-->>Proxy: NetworkDecision (Allow/Deny/Ask)
    end

    Proxy->>Audit: emit_policy_audit_event()
    
    alt Decision == Allow
        Proxy->>Client: Forward Traffic
    else Decision == Deny/Ask
        Proxy->>Client: 403 Forbidden + x-proxy-error
    end
```
**Sources:** [codex-rs/network-proxy/src/http_proxy.rs:171-210](), [codex-rs/network-proxy/src/network_policy.rs:128-135](), [codex-rs/network-proxy/src/runtime.rs:448-470](), [codex-rs/network-proxy/src/socks5.rs:181-220]()

## Configuration and Constraints

The proxy configuration is layered, allowing system-level constraints to override user-defined settings.

| Configuration Field | Description | Source |
| :--- | :--- | :--- |
| `enabled` | Global toggle for the proxy listeners. | [codex-rs/network-proxy/src/config.rs:130]() |
| `mode` | "full" or "limited" enforcement. | [codex-rs/network-proxy/src/config.rs:143]() |
| `domains` | BTreeMap of glob patterns to `allow` or `deny`. | [codex-rs/network-proxy/src/config.rs:145]() |
| `mitm` | Enables HTTPS termination to inspect methods in limited mode. | [codex-rs/network-proxy/src/config.rs:150]() |
| `unix_sockets` | Allowlist for `x-unix-socket` proxying (macOS only). | [codex-rs/network-proxy/src/config.rs:147]() |

### Constraint Enforcement
The `NetworkProxyConstraints` struct is used to enforce "hard" limits that cannot be bypassed by the agent's local `config.toml` [codex-rs/network-proxy/src/state.rs:27-39](). For example, if `constraints.enabled` is `false`, any attempt to set `network.enabled = true` in the local config will fail validation [codex-rs/network-proxy/src/state.rs:135-146]().

**Sources:** [codex-rs/network-proxy/src/config.rs:128-157](), [codex-rs/network-proxy/src/state.rs:102-130](), [codex-rs/core/src/config/network_proxy_spec.rs:88-106]()

## Integration with Sandbox

The network proxy is the primary mechanism for enforcing network isolation within the sandbox.

1.  **Environment Variables**: When the sandbox starts, it injects `HTTP_PROXY`, `HTTPS_PROXY`, and `ALL_PROXY` pointing to the local proxy listeners into the agent's environment [codex-rs/network-proxy/README.md:85-98]().
2.  **Loopback Clamping**: By default, the proxy listeners are clamped to `127.0.0.1` to prevent external entities from using the agent's proxy to reach internal resources [codex-rs/network-proxy/src/proxy.rs:223-228]().
3.  **Audit Logging**: Every policy decision (Allow/Deny) is logged as an OpenTelemetry event under the target `codex_otel.network_proxy`, including metadata like `conversation.id` and the originating `command` [codex-rs/network-proxy/src/network_policy.rs:12-15](), [codex-rs/network-proxy/src/network_policy.rs:237-250]().
4.  **MITM and Credential Broker**: If `credential_broker` is enabled, `mitm` is automatically enabled [codex-rs/network-proxy/src/config.rs:27-28](). This allows the proxy to inject credentials into HTTPS requests after terminating the TLS tunnel [codex-rs/network-proxy/src/mitm.rs:152-159]().

**Sources:** [codex-rs/network-proxy/src/proxy.rs:186-212](), [codex-rs/core/src/config/network_proxy_spec.rs:122-151](), [codex-rs/network-proxy/src/runtime.rs:48-50]()

---

# Page: Observability and CI/CD

# Observability and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/actions/linux-code-sign/action.yml](.github/actions/linux-code-sign/action.yml)
- [.github/actions/windows-code-sign/action.yml](.github/actions/windows-code-sign/action.yml)
- [.github/scripts/run-bazel-ci.sh](.github/scripts/run-bazel-ci.sh)
- [.github/scripts/run-bazel-query-ci.sh](.github/scripts/run-bazel-query-ci.sh)
- [.github/scripts/run_bazel_with_buildbuddy.py](.github/scripts/run_bazel_with_buildbuddy.py)
- [.github/scripts/rusty_v8_bazel.py](.github/scripts/rusty_v8_bazel.py)
- [.github/scripts/test_run_bazel_with_buildbuddy.py](.github/scripts/test_run_bazel_with_buildbuddy.py)
- [.github/scripts/test_rusty_v8_bazel.py](.github/scripts/test_rusty_v8_bazel.py)
- [.github/workflows/bazel.yml](.github/workflows/bazel.yml)
- [.github/workflows/blob-size-policy.yml](.github/workflows/blob-size-policy.yml)
- [.github/workflows/cargo-deny.yml](.github/workflows/cargo-deny.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/rust-ci-full.yml](.github/workflows/rust-ci-full.yml)
- [.github/workflows/rust-ci.yml](.github/workflows/rust-ci.yml)
- [.github/workflows/rust-release.yml](.github/workflows/rust-release.yml)
- [.github/workflows/rusty-v8-release.yml](.github/workflows/rusty-v8-release.yml)
- [.github/workflows/sdk.yml](.github/workflows/sdk.yml)
- [.github/workflows/v8-canary.yml](.github/workflows/v8-canary.yml)
- [codex-rs/core/src/turn_timing.rs](codex-rs/core/src/turn_timing.rs)
- [codex-rs/core/src/util.rs](codex-rs/core/src/util.rs)
- [codex-rs/core/src/util_tests.rs](codex-rs/core/src/util_tests.rs)
- [codex-rs/core/tests/suite/codex_delegate.rs](codex-rs/core/tests/suite/codex_delegate.rs)
- [codex-rs/core/tests/suite/otel.rs](codex-rs/core/tests/suite/otel.rs)
- [codex-rs/docs/bazel.md](codex-rs/docs/bazel.md)
- [codex-rs/otel/src/events/session_telemetry.rs](codex-rs/otel/src/events/session_telemetry.rs)
- [codex-rs/otel/src/metrics/names.rs](codex-rs/otel/src/metrics/names.rs)
- [codex-rs/otel/src/metrics/runtime_metrics.rs](codex-rs/otel/src/metrics/runtime_metrics.rs)
- [codex-rs/otel/tests/suite/otel_export_routing_policy.rs](codex-rs/otel/tests/suite/otel_export_routing_policy.rs)
- [codex-rs/otel/tests/suite/runtime_summary.rs](codex-rs/otel/tests/suite/runtime_summary.rs)
- [scripts/list-bazel-clippy-targets.sh](scripts/list-bazel-clippy-targets.sh)

</details>



This section provides a high-level overview of how Open Interpreter monitors its internal state and ensures software quality through automated pipelines. The system balances detailed telemetry for debugging and analytics with a robust CI/CD infrastructure that handles multi-platform builds and complex dependency management (including V8 and sandboxing tools).

## 10.1 OpenTelemetry and Analytics

The observability stack is centered around the `codex-otel` crate, which provides a unified interface for metrics, traces, and logs using the OpenTelemetry (OTEL) standard. This subsystem allows the agent to export session-level telemetry, performance benchmarks, and runtime health data to various backends.

Key components include:
*   **SessionTelemetry**: The primary interface for recording events, metrics, and spans within a conversation session [codex-rs/otel/src/events/session_telemetry.rs:106-110](). It carries metadata such as `ThreadId`, `model`, and `auth_mode` [codex-rs/otel/src/events/session_telemetry.rs:87-103]().
*   **Metrics & Timers**: The system tracks a wide array of performance indicators, including `TOOL_CALL_DURATION_METRIC`, `TURN_TTFT_DURATION_METRIC` (Time to First Token), and `API_CALL_COUNT_METRIC` [codex-rs/otel/src/metrics/names.rs:1-30]().
*   **Analytics Client**: Integrates with the core session lifecycle to track goal progression (`GOAL_CREATED_METRIC`, `GOAL_COMPLETED_METRIC`) and token usage [codex-rs/otel/src/metrics/names.rs:35-42]().
*   **Exporters**: Supports OTLP export for traces and metrics, enabling integration with observability platforms like Honeycomb or Jaeger [codex-rs/otel/src/events/session_telemetry.rs:49-51]().

For detailed implementation details on telemetry events and OTLP export, see **[OpenTelemetry and Analytics](#10.1)**.

### Telemetry Initialization Flow

The following diagram illustrates how the core engine initializes the observability layer using the system configuration and records session-specific data.

**Telemetry Setup Architecture**
```mermaid
graph TD
    subgraph "Core Space"
        CONFIG["Config (codex-rs/core)"]
        SESSION["Session (codex-rs/core)"]
    end

    subgraph "OTEL Space (codex-otel)"
        ST["SessionTelemetry (session_telemetry.rs)"]
        METRICS["Metrics Names (metrics/names.rs)"]
        TIMER["Timer (metrics/timer.rs)"]
    end

    CONFIG -->|Provides Metadata| ST
    SESSION -->|Starts| TIMER
    TIMER -->|Records to| ST
    ST -->|Uses Keys from| METRICS
    
    ST -.->|"OTLP Export"| Remote["OTEL Collector"]
```
**Sources:** [codex-rs/otel/src/events/session_telemetry.rs:87-110](), [codex-rs/otel/src/metrics/names.rs:1-60](), [codex-rs/core/tests/suite/otel.rs:115-180]()

---

## 10.2 CI/CD Workflows and Release Pipeline

Open Interpreter employs a sophisticated GitHub Actions architecture to manage its monorepo, covering Rust core logic, TypeScript SDKs, and platform-specific sandboxing utilities.

The pipeline is split into several functional areas:
*   **Pull Request Checks (`rust-ci.yml`)**: A "fast-signal" workflow that uses a `changed` job to detect modifications in `codex-rs/` or `.github/` and runs only relevant jobs like `cargo fmt`, `cargo shear`, and lints [.github/workflows/rust-ci.yml:12-53]().
*   **Bazel CI (`bazel.yml`)**: Uses Bazel for reproducible builds and tests across a matrix of OS targets (macOS, Linux GNU/musl, Windows). It leverages BuildBuddy for remote execution and caching [.github/workflows/bazel.yml:22-44](), [.bazelrc:54-62]().
*   **Release Pipeline (`rust-release.yml`)**: Orchestrates multi-platform binary builds for targets like `aarch64-apple-darwin` and `x86_64-unknown-linux-musl` [.github/workflows/rust-release.yml:93-100](). It handles version validation against `codex-rs/Cargo.toml` [.github/workflows/rust-release.yml:65-80]().
*   **SDK & Integration (`sdk.yml`)**: Validates the Python SDK using `uv` and the TypeScript SDK via `pnpm`, running integration tests against a Bazel-built `codex` binary [.github/workflows/sdk.yml:18-39](), [.github/workflows/sdk.yml:84-101]().
*   **V8 Canary (`v8-canary.yml`)**: A specialized workflow that monitors for changes requiring a V8 rebuild, ensuring compatibility across different pointer compression and sandbox variants [.github/workflows/v8-canary.yml:85-114]().

For details on build targets, code signing, and the Bazel-based CI wrappers, see **[CI/CD Workflows and Release Pipeline](#10.2)**.

### Build and Release Dispatch

This diagram bridges the high-level workflow triggers to the specific build entities and scripts used to manage the pipeline.

**CI/CD Entity Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions Triggers"
        TAG["rust-v* Tag"]
        PR["Pull Request"]
        DISPATCH["workflow_dispatch"]
    end

    subgraph "Workflow Scripts"
        RB_CI["run-bazel-ci.sh"]
        RB_BB["run_bazel_with_buildbuddy.py"]
        LINT["argument-comment-lint"]
    end

    subgraph "Build Artifacts"
        BIN_CORE["codex binary (//codex-rs/cli:codex)"]
        SDK_TS["@openai/codex-sdk (sdk/typescript)"]
        SDK_PY["openai-codex (sdk/python)"]
    end

    TAG --> RELEASE["rust-release.yml"]
    PR --> CI_FAST["rust-ci.yml"]
    DISPATCH --> BAZEL_CI["bazel.yml"]
    
    BAZEL_CI --> RB_CI
    RB_CI --> RB_BB
    RB_BB --> BIN_CORE
    RELEASE --> BIN_CORE
    CI_FAST --> LINT
    BAZEL_CI --> SDK_TS
```
**Sources:** [.github/workflows/rust-release.yml:18-21](), [.github/workflows/bazel.yml:77-107](), [.github/scripts/run-bazel-ci.sh:54-61](), [.github/workflows/sdk.yml:94-101]()

### Pipeline Summary Table

| Workflow | File | Responsibility |
| :--- | :--- | :--- |
| **Rust CI** | `rust-ci.yml` | Fast PR signal: format, benchmarks, and path-aware lints [.github/workflows/rust-ci.yml:65-115](). |
| **Bazel** | `bazel.yml` | Comprehensive testing matrix with remote execution (RBE) [.github/workflows/bazel.yml:15-44](). |
| **Release** | `rust-release.yml` | Production binary compilation for 6+ platform targets [.github/workflows/rust-release.yml:93-100](). |
| **SDK** | `sdk.yml` | Validates TypeScript and Python SDKs against core binary [.github/workflows/sdk.yml:1-12](). |
| **V8 Canary** | `v8-canary.yml` | Specialized V8 variant testing (ptrcomp, sandbox) [.github/workflows/v8-canary.yml:85-142](). |
| **Blob Policy** | `blob-size-policy.yml` | Enforces git repository size constraints [.github/workflows/blob-size-policy.yml:1-10](). |

**Sources:** [.github/workflows/rust-ci.yml:1-52](), [.github/workflows/bazel.yml:1-12](), [.github/workflows/rust-release.yml:1-15](), [.github/workflows/sdk.yml:1-5]()

---

# Page: OpenTelemetry and Analytics

# OpenTelemetry and Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/analytics/src/analytics_client_tests.rs](codex-rs/analytics/src/analytics_client_tests.rs)
- [codex-rs/analytics/src/client.rs](codex-rs/analytics/src/client.rs)
- [codex-rs/analytics/src/client_tests.rs](codex-rs/analytics/src/client_tests.rs)
- [codex-rs/analytics/src/events.rs](codex-rs/analytics/src/events.rs)
- [codex-rs/analytics/src/facts.rs](codex-rs/analytics/src/facts.rs)
- [codex-rs/analytics/src/lib.rs](codex-rs/analytics/src/lib.rs)
- [codex-rs/analytics/src/reducer.rs](codex-rs/analytics/src/reducer.rs)
- [codex-rs/app-server/src/outgoing_message.rs](codex-rs/app-server/src/outgoing_message.rs)
- [codex-rs/core/src/otel_init.rs](codex-rs/core/src/otel_init.rs)
- [codex-rs/core/src/turn_timing.rs](codex-rs/core/src/turn_timing.rs)
- [codex-rs/core/src/util.rs](codex-rs/core/src/util.rs)
- [codex-rs/core/src/util_tests.rs](codex-rs/core/src/util_tests.rs)
- [codex-rs/core/tests/suite/codex_delegate.rs](codex-rs/core/tests/suite/codex_delegate.rs)
- [codex-rs/core/tests/suite/otel.rs](codex-rs/core/tests/suite/otel.rs)
- [codex-rs/otel/Cargo.toml](codex-rs/otel/Cargo.toml)
- [codex-rs/otel/README.md](codex-rs/otel/README.md)
- [codex-rs/otel/src/config.rs](codex-rs/otel/src/config.rs)
- [codex-rs/otel/src/events/session_telemetry.rs](codex-rs/otel/src/events/session_telemetry.rs)
- [codex-rs/otel/src/lib.rs](codex-rs/otel/src/lib.rs)
- [codex-rs/otel/src/metrics/client.rs](codex-rs/otel/src/metrics/client.rs)
- [codex-rs/otel/src/metrics/mod.rs](codex-rs/otel/src/metrics/mod.rs)
- [codex-rs/otel/src/metrics/names.rs](codex-rs/otel/src/metrics/names.rs)
- [codex-rs/otel/src/metrics/runtime_metrics.rs](codex-rs/otel/src/metrics/runtime_metrics.rs)
- [codex-rs/otel/src/metrics/tags.rs](codex-rs/otel/src/metrics/tags.rs)
- [codex-rs/otel/src/provider.rs](codex-rs/otel/src/provider.rs)
- [codex-rs/otel/src/trace_context.rs](codex-rs/otel/src/trace_context.rs)
- [codex-rs/otel/tests/suite/manager_metrics.rs](codex-rs/otel/tests/suite/manager_metrics.rs)
- [codex-rs/otel/tests/suite/otel_export_routing_policy.rs](codex-rs/otel/tests/suite/otel_export_routing_policy.rs)
- [codex-rs/otel/tests/suite/otlp_http_loopback.rs](codex-rs/otel/tests/suite/otlp_http_loopback.rs)
- [codex-rs/otel/tests/suite/runtime_summary.rs](codex-rs/otel/tests/suite/runtime_summary.rs)
- [codex-rs/otel/tests/suite/send.rs](codex-rs/otel/tests/suite/send.rs)
- [codex-rs/otel/tests/suite/snapshot.rs](codex-rs/otel/tests/suite/snapshot.rs)
- [codex-rs/otel/tests/suite/timing.rs](codex-rs/otel/tests/suite/timing.rs)
- [codex-rs/windows-sandbox-rs/src/wfp.rs](codex-rs/windows-sandbox-rs/src/wfp.rs)
- [codex-rs/windows-sandbox-rs/src/wfp_setup.rs](codex-rs/windows-sandbox-rs/src/wfp_setup.rs)

</details>



Open Interpreter provides a comprehensive observability stack composed of two primary subsystems: the `codex-otel` crate for standard OpenTelemetry (OTEL) signals (metrics, traces, and logs) and the `codex-analytics` crate for domain-specific event tracking. These systems integrate with the core session lifecycle to provide insights into model performance, tool usage, and system health.

## OpenTelemetry Subsystem (`codex-otel`)

The `codex-otel` crate provides the infrastructure for exporting telemetry data via OTLP (OpenTelemetry Protocol). It supports both gRPC and HTTP (JSON/Binary) exports and includes specialized handling for session-level telemetry.

### Configuration and Initialization
The OTEL subsystem is configured via the `OtelSettings` struct [codex-rs/otel/src/lib.rs:17-17](), which is typically populated from the application's global `Config`.

*   **Exporters**: Supports `OtlpHttp`, `OtlpGrpc`, and `None` [codex-rs/otel/src/config.rs:15-15]().
*   **Protocols**: HTTP exports can use `Json` or `Binary` (Protobuf) protocols [codex-rs/otel/src/config.rs:16-16]().
*   **TLS**: Optional TLS configuration for secure OTLP endpoints [codex-rs/otel/src/config.rs:18-18]().

### Metrics and Tracing
The system tracks a wide variety of metrics related to the agent's lifecycle. Key metric names are defined as constants to ensure consistency across the codebase [codex-rs/otel/src/metrics/names.rs:1-61]().

| Metric Name | Description |
| :--- | :--- |
| `codex.tool.call` | Count of tool invocations [codex-rs/otel/src/metrics/names.rs:1-1](). |
| `codex.api_request.duration_ms` | Latency of outgoing API calls [codex-rs/otel/src/metrics/names.rs:6-6](). |
| `codex.turn.e2e_duration_ms` | End-to-end duration of a conversation turn [codex-rs/otel/src/metrics/names.rs:24-24](). |
| `codex.turn.ttft.duration_ms` | Time To First Token for LLM responses [codex-rs/otel/src/metrics/names.rs:25-25](). |
| `codex.turn.token_usage` | Total tokens consumed per turn [codex-rs/otel/src/metrics/names.rs:30-30](). |

Traces are managed using the standard `tracing` crate, with `codex-otel` providing utilities for W3C trace context propagation [codex-rs/otel/src/trace_context.rs:1-40](). This allows spans to be parented correctly across process boundaries, such as between the CLI and the `app-server` [codex-rs/app-server/src/outgoing_message.rs:17-17]().

### Session Telemetry
The `SessionTelemetry` struct serves as a high-level manager for recording events within a specific conversation session [codex-rs/otel/src/events/session_telemetry.rs:106-110](). It aggregates metrics and provides structured logging for session-specific events like tool results and API attempts [codex-rs/core/tests/suite/otel.rs:113-180]().

**Sources:** [codex-rs/otel/src/lib.rs:1-82](), [codex-rs/otel/src/metrics/names.rs:1-61](), [codex-rs/otel/src/events/session_telemetry.rs:1-110](), [codex-rs/core/tests/suite/otel.rs:1-180]().

---

## Analytics Client (`codex-analytics`)

The `codex-analytics` crate handles domain-specific "Facts" that are reduced into events and transmitted to a central analytics endpoint. This system is distinct from OTEL and is used for product-level insights.

### Data Flow and Architecture
Analytics follows a Redux-like pattern:
1.  **Facts**: Raw inputs representing system events (e.g., `SkillInvokedInput`, `AppUsedInput`, `TurnProfileFact`) [codex-rs/analytics/src/facts.rs:69-122]().
2.  **Reducer**: The `AnalyticsReducer` ingests facts and produces structured `TrackEventRequest` objects [codex-rs/analytics/src/reducer.rs:149-156]().
3.  **Client**: The `AnalyticsEventsClient` manages an internal queue and dispatches events to the `INTERPRETER_ANALYTICS_URL` [codex-rs/analytics/src/client.rs:59-72]().

### Natural Language to Code Entity Space: Analytics Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User runs a skill"]
        AgentAction["Agent starts a turn"]
    end

    subgraph "Code Entity Space (codex-analytics)"
        Fact["AnalyticsFact (enum)"]
        Reducer["AnalyticsReducer::ingest()"]
        Queue["AnalyticsEventsQueue"]
        Client["AnalyticsEventsClient"]
        Endpoint["INTERPRETER_ANALYTICS_URL"]
    end

    UserAction -->|creates| Fact
    AgentAction -->|creates| Fact
    Fact --> Reducer
    Reducer -->|produces| TrackEventRequest["TrackEventRequest (enum)"]
    TrackEventRequest --> Queue
    Queue --> Client
    Client -->|POST JSON| Endpoint
```
**Sources:** [codex-rs/analytics/src/client.rs:52-144](), [codex-rs/analytics/src/facts.rs:1-140](), [codex-rs/analytics/src/events.rs:62-92](), [codex-rs/analytics/src/reducer.rs:149-160]().

---

## Integration with Session Lifecycle

Telemetry and analytics are deeply integrated into the core `Session` and `CodexThread` lifecycle.

### Feedback Tags
The `feedback_tags!` macro allows developers to attach arbitrary metadata to tracing spans. These fields are captured and later attached as tags when feedback is uploaded [codex-rs/core/src/util.rs:27-34]().

### Runtime Metrics Summary
At the end of a turn or session, the system can generate a `RuntimeMetricsSummary` [codex-rs/otel/src/lib.rs:25-25](). This summary provides a snapshot of performance metrics for that specific interaction [codex-rs/otel/src/events/session_telemetry.rs:31-31]().

### Entity Association: Lifecycle Monitoring

```mermaid
graph LR
    subgraph "Session Lifecycle"
        Start["ThreadInitialized"]
        Turn["CodexTurnEvent"]
        Tool["SkillInvocation"]
    end

    subgraph "Observability Hooks"
        OtelInit["OtelProvider::new()"]
        Timer["otel::start_global_timer()"]
        RecordFact["AnalyticsEventsClient::track_skill_invocations()"]
    end

    Start --> OtelInit
    Turn --> Timer
    Tool --> RecordFact
    
    OtelInit -.->|configures| OtelProvider["OtelProvider"]
    Timer -.->|emits| Metrics["codex.turn.e2e_duration_ms"]
    RecordFact -.->|queues| Fact["AnalyticsFact::SkillInvocation"]
```

### Key Functions
*   `start_global_timer`: Starts a latency timer using the globally registered metrics client [codex-rs/otel/src/lib.rs:70-75]().
*   `track_skill_invocations`: Records when the agent uses a specific skill for analytics purposes [codex-rs/analytics/src/client.rs:303-317]().
*   `emit_feedback_auth_recovery_tags`: Attaches specialized metadata to help debug authentication failures during telemetry export [codex-rs/core/src/util.rs:59-83]().
*   `track_notification`: Captures outgoing server notifications for the analytics stream [codex-rs/app-server/src/outgoing_message.rs:160-170]().

**Sources:** [codex-rs/core/src/util.rs:27-83](), [codex-rs/otel/src/lib.rs:70-75](), [codex-rs/analytics/src/client.rs:303-317](), [codex-rs/app-server/src/outgoing_message.rs:146-170]().

---

# Page: CI/CD Workflows and Release Pipeline

# CI/CD Workflows and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/actions/linux-code-sign/action.yml](.github/actions/linux-code-sign/action.yml)
- [.github/actions/setup-bazel-ci/action.yml](.github/actions/setup-bazel-ci/action.yml)
- [.github/actions/setup-ci/action.yml](.github/actions/setup-ci/action.yml)
- [.github/actions/windows-code-sign/action.yml](.github/actions/windows-code-sign/action.yml)
- [.github/blob-size-allowlist.txt](.github/blob-size-allowlist.txt)
- [.github/scripts/build-codex-package-archive.sh](.github/scripts/build-codex-package-archive.sh)
- [.github/scripts/run-bazel-ci.sh](.github/scripts/run-bazel-ci.sh)
- [.github/scripts/run-bazel-query-ci.sh](.github/scripts/run-bazel-query-ci.sh)
- [.github/scripts/run_bazel_with_buildbuddy.py](.github/scripts/run_bazel_with_buildbuddy.py)
- [.github/scripts/rusty_v8_bazel.py](.github/scripts/rusty_v8_bazel.py)
- [.github/scripts/setup-dev-drive.ps1](.github/scripts/setup-dev-drive.ps1)
- [.github/scripts/test_run_bazel_with_buildbuddy.py](.github/scripts/test_run_bazel_with_buildbuddy.py)
- [.github/scripts/test_rusty_v8_bazel.py](.github/scripts/test_rusty_v8_bazel.py)
- [.github/scripts/test_v8_canary_changes.py](.github/scripts/test_v8_canary_changes.py)
- [.github/scripts/v8_canary_changes.py](.github/scripts/v8_canary_changes.py)
- [.github/workflows/bazel.yml](.github/workflows/bazel.yml)
- [.github/workflows/blob-size-policy.yml](.github/workflows/blob-size-policy.yml)
- [.github/workflows/cargo-deny.yml](.github/workflows/cargo-deny.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/rust-ci-full-nextest-platform.yml](.github/workflows/rust-ci-full-nextest-platform.yml)
- [.github/workflows/rust-ci-full.yml](.github/workflows/rust-ci-full.yml)
- [.github/workflows/rust-ci.yml](.github/workflows/rust-ci.yml)
- [.github/workflows/rust-release.yml](.github/workflows/rust-release.yml)
- [.github/workflows/rusty-v8-release.yml](.github/workflows/rusty-v8-release.yml)
- [.github/workflows/sdk.yml](.github/workflows/sdk.yml)
- [.github/workflows/v8-canary.yml](.github/workflows/v8-canary.yml)
- [codex-rs/acp-server/src/lib.rs](codex-rs/acp-server/src/lib.rs)
- [codex-rs/app-server/src/interpreter_catalog.rs](codex-rs/app-server/src/interpreter_catalog.rs)
- [codex-rs/cli/tests/product_identity.rs](codex-rs/cli/tests/product_identity.rs)
- [codex-rs/docs/bazel.md](codex-rs/docs/bazel.md)
- [codex-rs/utils/pty/src/windows_tests.rs](codex-rs/utils/pty/src/windows_tests.rs)
- [codex-rs/windows-sandbox-rs/src/unified_exec/tests.rs](codex-rs/windows-sandbox-rs/src/unified_exec/tests.rs)
- [scripts/check_blob_size.py](scripts/check_blob_size.py)
- [scripts/codex_package/README.md](scripts/codex_package/README.md)
- [scripts/codex_package/archive.py](scripts/codex_package/archive.py)
- [scripts/codex_package/cargo.py](scripts/codex_package/cargo.py)
- [scripts/codex_package/cli.py](scripts/codex_package/cli.py)
- [scripts/codex_package/dotslash.py](scripts/codex_package/dotslash.py)
- [scripts/codex_package/layout.py](scripts/codex_package/layout.py)
- [scripts/codex_package/rg](scripts/codex_package/rg)
- [scripts/codex_package/ripgrep.py](scripts/codex_package/ripgrep.py)
- [scripts/codex_package/targets.py](scripts/codex_package/targets.py)
- [scripts/codex_package/test_archive.py](scripts/codex_package/test_archive.py)
- [scripts/codex_package/test_cargo.py](scripts/codex_package/test_cargo.py)
- [scripts/codex_package/test_layout.py](scripts/codex_package/test_layout.py)
- [scripts/codex_package/v8.py](scripts/codex_package/v8.py)
- [scripts/list-bazel-clippy-targets.sh](scripts/list-bazel-clippy-targets.sh)

</details>



Open Interpreter utilizes a sophisticated CI/CD infrastructure based on GitHub Actions and Bazel to manage its multi-platform Rust core and TypeScript SDKs. The pipeline ensures code quality through tiered testing, automated linting, and a robust release process that produces signed binaries for macOS, Windows, and Linux.

## CI Workflow Architecture

The CI system is divided into "Fast PR" checks and "Full Matrix" validation. This separation optimizes developer feedback loops while maintaining cross-platform reliability.

### 1. Rust CI (Fast PR)
The `rust-ci` workflow is triggered on pull requests. It uses a change detection job to skip unnecessary steps, focusing only on modified components.
- **Change Detection**: The `changed` job uses `git diff` to identify if `codex-rs/`, `tools/argument-comment-lint/`, `justfile`, `defs.bzl`, `workspace_root_test_launcher.sh.tpl`, `workspace_root_test_launcher.bat.tpl`, or `.github/` files were modified [`.github/workflows/rust-ci.yml`:10-58](). The output of this step determines which subsequent jobs run [`.github/workflows/rust-ci.yml`:69, 95, 120, 166]().
- **Linting**: Runs `cargo fmt` with `imports_granularity=Item` and `cargo shear` to find unused dependencies [`.github/workflows/rust-ci.yml`:82-83, 108-109]().
- **Argument Comment Lint**: A custom linter built with `dylint` that enforces documentation standards for function arguments. This job tests the `argument-comment-lint` package itself [`.github/workflows/rust-ci.yml`:116-162]().

### 2. Full Matrix CI
The `rust-ci-full` workflow performs comprehensive validation across all supported target triples. It can be triggered manually with a `scope` input to run `all` jobs or only `windows` specific jobs [`.github/workflows/rust-ci-full.yml`:4-13]().
- **Targets**: Covers `x86_64` and `aarch64` for Linux (GNU and MUSL), macOS, and Windows. The `lint_build` job matrix includes various runners and targets, and can optionally build in `release` profile [`.github/workflows/rust-ci-full.yml`:167-183]().
- **Caching**: Utilizes `sccache` for Rust object caching and a 10GB cache size to speed up repeated builds [`.github/workflows/rust-ci-full.yml`:176-178](). The `rust-ci-full-nextest-platform` workflow, called by `rust-ci-full`, also uses `sccache` and GitHub Actions cache for `cargo home` and `sccache` itself [`.github/workflows/rust-ci-full-nextest-platform.yml`:120-175]().
- **Argument Comment Lint (Prebuilt)**: This job runs the `argument-comment-lint` on the `codex-rs` codebase using Bazel, across Linux, macOS, and Windows runners [`.github/workflows/rust-ci-full.yml`:105-165]().

### 3. Bazel CI
Open Interpreter maintains a Bazel build system alongside Cargo for hermetic builds and remote execution. The `Bazel` workflow runs tests across various OS and target combinations [`.github/workflows/bazel.yml`:1-43]().
- **Toolchains**: Uses `llvm-mingw` for hermetic Windows builds and a custom macOS SDK pkg. The `.bazelrc` file defines common configurations, including `host_platform` settings for Linux, macOS, and Windows [`.bazelrc`:18-20]().
- **Remote Execution**: Integrates with BuildBuddy for remote caching and execution. The `.bazelrc` defines `buildbuddy-generic` and `buildbuddy-openai` configurations for cache, BES, and remote execution [`.bazelrc`:50-73](). The `run_bazel_with_buildbuddy.py` script is used to invoke Bazel with BuildBuddy integration [`.github/scripts/run-bazel-with-buildbuddy.py`]()
- **Clippy**: Runs Clippy as a Bazel aspect, ensuring lint parity with Cargo via `build:clippy` flags in `.bazelrc` [`.bazelrc`:115-140]().
- **Windows Sharding**: Windows Bazel tests are sharded across multiple runners to reduce execution time. These jobs run on self-hosted Windows runners [`.github/workflows/bazel.yml`:131-147]().
- **V8 Canary**: The `v8-canary` workflow builds and tests different V8 variants (release, ptrcomp-sandbox) across various platforms to detect regressions [`.github/workflows/v8-canary.yml`:1-170](). It uses `rusty_v8_bazel.py` to resolve the exact V8 crate version [`.github/scripts/rusty_v8_bazel.py`]() and `v8_canary_changes.py` to detect relevant changes [`.github/scripts/v8_canary_changes.py`]()

### CI Data Flow Diagram

Title: CI Workflow Dispatch and Execution Flow
```mermaid
graph TD
    A[GitHub Push/PR] --> B{Changed Files Detected?};
    B -- "codex-rs/*" --> C[rust-ci: general (fmt, bench-smoke)];
    B -- "codex-rs/*" --> D[rust-ci: cargo_shear];
    B -- "tools/argument-comment-lint/*" --> E[rust-ci: argument_comment_lint_package];
    B -- ".github/*" --> F[rust-ci: workflows];
    F --> G[Bazel: test //...];
    G --> H[Bazel: test-windows-shard];

    subgraph "rust-ci-full (Manual Trigger)"
        I[rust-ci-full: general (fmt, bench-smoke)]
        J[rust-ci-full: cargo_shear]
        K[rust-ci-full: argument_comment_lint_package]
        L[rust-ci-full: argument_comment_lint_prebuilt]
        M[rust-ci-full: lint_build (matrix)]
    end

    A -- "Manual Trigger" --> I;
    A -- "Manual Trigger" --> J;
    A -- "Manual Trigger" --> K;
    A -- "Manual Trigger" --> L;
    A -- "Manual Trigger" --> M;

    subgraph "v8-canary (Manual Trigger/Postmerge)"
        N[v8-canary: metadata]
        O[v8-canary: build (matrix)]
    end
    A -- "Manual Trigger/Postmerge" --> N;
    N --> O;

    C --> P[Check Clean Worktree];
    D --> P;
    E --> P;
    G --> P;
    H --> P;
    I --> P;
    J --> P;
    K --> P;
    L --> P;
    M --> P;
    O --> P;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#9cf,stroke:#333,stroke-width:2px
    style H fill:#9cf,stroke:#333,stroke-width:2px
    style I fill:#9cf,stroke:#333,stroke-width:2px
    style J fill:#9cf,stroke:#333,stroke-width:2px
    style K fill:#9cf,stroke:#333,stroke-width:2px
    style L fill:#9cf,stroke:#333,stroke-width:2px
    style M fill:#9cf,stroke:#333,stroke-width:2px
    style N fill:#9cf,stroke:#333,stroke-width:2px
    style O fill:#9cf,stroke:#333,stroke-width:2px
    style P fill:#afa,stroke:#333,stroke-width:2px
```
Sources: [`.github/workflows/rust-ci.yml`:1-170](), [`.github/workflows/rust-ci-full.yml`:1-183](), [`.github/workflows/bazel.yml`:1-130](), [`.github/workflows/v8-canary.yml`:1-170]()

## Release Pipeline

The `rust-release` workflow is the production pipeline for generating user-facing binaries. It is triggered by version tags (e.g., `rust-v0.0.17`) or manual dispatch [`.github/workflows/rust-release.yml`:18-37]().

### Multi-Platform Matrix
The pipeline builds for six primary targets, defined in the `prepare` job's Ruby script [`.github/workflows/rust-release.yml`:93-99]():
| OS | Architecture | Target Triple | Runner |
| :--- | :--- | :--- | :--- |
| macOS | ARM64 | `aarch64-apple-darwin` | `macos-15-xlarge` |
| macOS | Intel | `x86_64-apple-darwin` | `macos-15-xlarge` |
| Linux | ARM64 | `aarch64-unknown-linux-musl` | `ubuntu-24.04-arm` |
| Linux | Intel | `x86_64-unknown-linux-musl` | `ubuntu-24.04` |
| Windows | ARM64 | `aarch64-pc-windows-msvc` | `windows-11-arm` |
| Windows | Intel | `x86_64-pc-windows-msvc` | `windows-2025` |
Sources: [`.github/workflows/rust-release.yml`:49-117]()

### Build Process and Hardening
- **MUSL Support**: For static Linux binaries, the pipeline installs `musl` build tools using a script [`.github/workflows/rust-release.yml`:181-186]().
- **Compiler Cache**: `sccache` is used for Linux builds to speed up compilation [`.github/workflows/rust-release.yml`:128-139]().
- **Zstd**: `zstd` is installed on Windows runners for archive compression [`.github/workflows/rust-release.yml`:165-179]().
- **Code Signing**:
    - **macOS**: Uses `.github/actions/macos-code-sign` to sign and notarize the binary using `notarytool`. It applies specific entitlements defined in `codex.entitlements.plist` [`.github/actions/macos-code-sign/action.yml`]().
    - **Windows**: Uses `.github/actions/windows-code-sign` for Authenticode signing [`.github/actions/windows-code-sign/action.yml`]().
    - **Linux**: Uses `.github/actions/linux-code-sign` for GPG signing [`.github/actions/linux-code-sign/action.yml`]().
- **Package Creation**: The `build-codex-package-archive.sh` script is responsible for creating the `open-interpreter-package-<target>.tar.gz` archives and `codex-package_SHA256SUMS` [`.github/scripts/build-codex-package-archive.sh`](). This script uses Python helpers in `scripts/codex_package/` to manage the package layout, cargo, and V8 components [scripts/codex_package/layout.py](), [scripts/codex_package/cargo.py](), [scripts/codex_package/v8.py]().

### Release Flow Diagram

Title: Release Pipeline and Binary Distribution
```mermaid
graph TD
    A[GitHub Tag Push: rust-vX.Y.Z] --> B{prepare job: Resolve Version & Targets};
    B -- "Matrix of targets" --> C[build job: Build for Target];

    subgraph "Build & Sign for each Target"
        C --> D{Install Toolchain & Dependencies};
        D --> E[Build codex-rs/cli:codex];
        E -- "macOS" --> F[macos-code-sign: Sign & Notarize];
        E -- "Windows" --> G[windows-code-sign: Authenticode Sign];
        E -- "Linux" --> H[linux-code-sign: GPG Sign];
        F --> I[build-codex-package-archive.sh: Create .tar.zst];
        G --> I;
        H --> I;
    end

    I --> J[Upload Artifact: open-interpreter-package-<target>.tar.gz];
    J --> K{publish job: Create GitHub Release};
    K --> L[Upload Release Assets to GitHub Release];
    L --> M[S3/CDN for Install Scripts];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#9cf,stroke:#333,stroke-width:2px
    style E fill:#9cf,stroke:#333,stroke-width:2px
    style F fill:#9cf,stroke:#333,stroke-width:2px
    style G fill:#9cf,stroke:#333,stroke-width:2px
    style H fill:#9cf,stroke:#333,stroke-width:2px
    style I fill:#9cf,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
    style K fill:#afa,stroke:#333,stroke-width:2px
    style L fill:#afa,stroke:#333,stroke-width:2px
    style M fill:#afa,stroke:#333,stroke-width:2px
```
Sources: [`.github/workflows/rust-release.yml`:1-300](), [`.github/actions/macos-code-sign/action.yml`](), [`.github/actions/windows-code-sign/action.yml`](), [`.github/actions/linux-code-sign/action.yml`](), [`.github/scripts/build-codex-package-archive.sh`]()

## SDK and Specialized Workflows

### Python SDK Workflow
The `sdk` workflow includes a `python-sdk` job that tests the Python SDK.
1. **Environment**: It runs inside a `python:3.12-slim` Docker container to ensure dependency resolution matches the `manylinux` runtime wheel [`.github/workflows/sdk.yml`:25-26]().
2. **Dependency Management**: Uses `uv` to manage Python dependencies and ensure a frozen environment [`.github/workflows/sdk.yml`:33-34]().
3. **Testing**: Runs `ruff check`, `ruff format`, and `pytest` to validate the Python SDK [`.github/workflows/sdk.yml`:35-37]().

### TypeScript SDK Workflow
The `sdk` workflow also validates the `@openai/codex-sdk` package.
1. **Binary Preparation**: It builds the Rust `codex` binary using Bazel with the `--remote-download-toplevel` flag to ensure the binary is available locally [`.github/workflows/sdk.yml`:95](). The `run-bazel-ci.sh` script is used for this [`.github/scripts/run-bazel-ci.sh`]()
2. **Path Injection**: The built binary path is resolved using `bazel cquery` and then staged into a temporary directory. The path to this staged binary is injected into the environment as `CODEX_EXEC_PATH` [`.github/workflows/sdk.yml`:103-137]().
3. **Integration Tests**: After installing `pnpm` dependencies and building the SDK packages, `pnpm test` is run within the `sdk/typescript` directory. These tests spawn the pre-built Rust binary to verify the JSON-RPC bridge [`.github/workflows/sdk.yml`:145-155]().

### Blob Size Policy
The `blob-size-policy` workflow enforces limits on the size of binary files committed to the repository to prevent git bloat [`.github/workflows/blob-size-policy.yml`:1-10](). It uses the `check_blob_size.py` script to compare blob sizes against an allowlist [`.github/scripts/check_blob_size.py`](), [`.github/blob-size-allowlist.txt`]().

### Bazel Module Management
- **Lockfile Validation**: The `Bazel` workflow includes a step to ensure that `MODULE.bazel.lock` is synchronized with `MODULE.bazel` using the `check-module-bazel-lock.sh` script [`.github/workflows/bazel.yml`:73-76]().
- **V8 Checksums**: A specialized script `rusty_v8_bazel.py` is used in the `Bazel` workflow to check the `MODULE.bazel` checksums for `rusty_v8` [`.github/workflows/bazel.yml`:65-70]().

### Product Identity Tests
The `codex-rs/cli/tests/product_identity.rs` file contains tests that ensure the correct branding and home directory resolution for `codex` and its `i` alias. This prevents issues where the `i` alias might incorrectly use `CODEX_HOME` instead of `INTERPRETER_HOME` [codex-rs/cli/tests/product_identity.rs:1-193]().

## Key Build Entities

| Entity | Role | Source |
| :--- | :--- | :--- |
| `codex_rust_crate` | Bazel macro for defining Rust targets with Cargo parity | [`defs.bzl`:125-146]() |
| `multiplatform_binaries` | Generates a filegroup of binaries for all target platforms | [`defs.bzl`:46-59]() |
| `run-bazel-ci.sh` | Wrapper for Bazel commands in CI to handle credentials and logging | [`.github/scripts/run-bazel-ci.sh`]() |
| `argument-comment-lint` | Custom `dylint` tool for argument documentation | [`tools/argument-comment-lint/Cargo.toml`]() |
| `rusty_v8_bazel.py` | Python script for managing V8 crate versions and Bazel integration | [`.github/scripts/rusty_v8_bazel.py`]()
| `v8_canary_changes.py` | Python script to detect changes relevant to the V8 canary workflow | [`.github/scripts/v8_canary_changes.py`]()
| `run_bazel_with_buildbuddy.py` | Python script to execute Bazel commands with BuildBuddy integration | [`.github/scripts/run_bazel_with_buildbuddy.py`]()
| `build-codex-package-archive.sh` | Shell script to create the final release archives | [`.github/scripts/build-codex-package-archive.sh`]()
| `check_blob_size.py` | Python script to enforce the blob size policy | [`.github/scripts/check_blob_size.py`]()

Sources: [`defs.bzl:125-146`](), [`defs.bzl:46-59`](), [`.github/scripts/run-bazel-ci.sh`](), [`tools/argument-comment-lint/Cargo.toml`](), [`.github/scripts/rusty_v8_bazel.py`](), [`.github/scripts/v8_canary_changes.py`](), [`.github/scripts/run_bazel_with_buildbuddy.py`](), [`.github/scripts/build-codex-package-archive.sh`](), [`.github/scripts/check_blob_size.py`]()

---

# Page: Realtime Conversation

# Realtime Conversation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs](codex-rs/app-server-protocol/src/protocol/v2/realtime.rs)
- [codex-rs/app-server/src/request_processors/turn_processor.rs](codex-rs/app-server/src/request_processors/turn_processor.rs)
- [codex-rs/app-server/tests/suite/v2/experimental_api.rs](codex-rs/app-server/tests/suite/v2/experimental_api.rs)
- [codex-rs/app-server/tests/suite/v2/realtime_conversation.rs](codex-rs/app-server/tests/suite/v2/realtime_conversation.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_common.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_common.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v1.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v1.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs)
- [codex-rs/codex-api/tests/realtime_websocket_e2e.rs](codex-rs/codex-api/tests/realtime_websocket_e2e.rs)
- [codex-rs/core/src/realtime_conversation.rs](codex-rs/core/src/realtime_conversation.rs)
- [codex-rs/core/tests/suite/realtime_conversation.rs](codex-rs/core/tests/suite/realtime_conversation.rs)

</details>



The Realtime Conversation subsystem provides an experimental, low-latency interface for multimodal interaction. It supports streaming audio (input/output) and text, integrating directly with the TUI for voice-driven experiences. The architecture facilitates a "sideband" connection to model providers (like OpenAI's Realtime API) while maintaining synchronization with the core agent's conversation state.

For detailed information on the transport mechanisms and API protocols, see [Realtime Transport and Protocol](#11.1). For specifics on how the TUI integrates these features, refer to [Realtime TUI Integration](#11.2).

## System Architecture

The realtime feature is orchestrated by the `RealtimeConversationManager`, which manages the lifecycle of low-latency sessions. It bridges the local hardware (audio devices) and the TUI with remote WebSocket or WebRTC transports.

### Implementation Overview
- **`RealtimeConversationManager`**: The primary coordinator within the core library that handles session state and task fanout [codex-rs/core/src/realtime_conversation.rs:99-101]().
- **Protocol Versions**: Supports both `V1` and `V2` protocols. `V2` introduces advanced features like "Handoff" to background agents [codex-rs/core/src/realtime_conversation.rs:103-107]().
- **Transports**: Implements WebSocket-based communication via `RealtimeWebsocketClient` [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:15-21]().

### Realtime Component Interaction
The following diagram illustrates how the `RealtimeConversationManager` coordinates between the UI, the hardware, and the remote API.

**Diagram: Realtime Data Flow**
```mermaid
graph TD
    subgraph "TUI Space"
        "ChatWidget" -- "start_realtime" --> "RealtimeConversationUiState"
        "VoiceCapture" -- "PCM Audio" --> "AppEventSender"
    end

    subgraph "Core Space"
        "RealtimeConversationManager" -- "Spawn" --> "RealtimeInputTask"
        "RealtimeInputTask" -- "JSON/Binary" --> "RealtimeWebsocketWriter"
        "RealtimeWebsocketEvents" -- "RealtimeEvent" --> "RealtimeInputTask"
    end

    subgraph "External API"
        "RealtimeWebsocketWriter" -- "WS Send" --> "ModelProvider"
        "ModelProvider" -- "WS Recv" --> "RealtimeWebsocketEvents"
    end

    "AppEventSender" -- "RealtimeAudioFrame" --> "RealtimeInputTask"
    "RealtimeInputTask" -- "UI Events" --> "ChatWidget"
```
Sources: [codex-rs/core/src/realtime_conversation.rs:187-197](), [codex-rs/app-server/tests/suite/v2/realtime_conversation.rs:25-29](), [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:15-21]()

---

## Realtime Context Management

To provide the model with immediate awareness of the user's environment without full history re-injection, the system generates a specialized "Startup Context."

### Startup Context Composition
The context is built using a token-budgeted approach (default ~5,300 tokens) [codex-rs/core/src/realtime_conversation.rs:73-73](). It includes:
1.  **Current Thread**: Recent turns from the active session [codex-rs/core/src/realtime_context.rs:65-65]().
2.  **Recent Work**: A summary of threads across different workspaces, grouped by Git project [codex-rs/core/src/realtime_context.rs:67-67]().
3.  **Workspace Map**: A bounded scan of the current directory and machine layout [codex-rs/core/src/realtime_context.rs:68-68]().

### Context Injection Flow
**Diagram: Context Assembly Logic**
```mermaid
graph LR
    subgraph "Context Sources"
        "History"["Session History"]
        "ThreadStore"["SQLite ThreadStore"]
        "FS"["Local FileSystem"]
    end

    "History" --> "build_current_thread_section"
    "ThreadStore" --> "load_recent_threads"
    "FS" --> "build_workspace_section_with_user_root"

    "build_current_thread_section" --> "build_realtime_startup_context"
    "load_recent_threads" --> "build_realtime_startup_context"
    "build_workspace_section_with_user_root" --> "build_realtime_startup_context"

    "build_realtime_startup_context" --> "format_startup_context_blob"
    "format_startup_context_blob" -- "<startup_context> tag" --> "RealtimeSessionConfig"
```
Sources: [codex-rs/core/src/realtime_context.rs:58-125](), [codex-rs/core/src/realtime_context.rs:29-31]()

---

## Audio Integration and TUI Voice UI

The TUI provides a visual and auditory interface for realtime sessions, utilizing `cpal` for hardware access.

### Voice Capture and Playback
- **`VoiceCapture`**: Manages the `cpal::Stream` for recording. It handles sample format conversion (F32/U16 to I16) and resampling to 24kHz (required by most realtime models) [codex-rs/tui/src/voice.rs:19-23](), [codex-rs/tui/src/voice.rs:146-187]().
- **Metering**: The `RecordingMeterState` calculates peak levels and provides Braille-based level symbols (`⠤`, `⠶`, `⣿`) for the TUI status bar [codex-rs/tui/src/voice.rs:69-125]().
- **`RealtimeAudioPlayer`**: (Target-specific) handles the playback of `RealtimeAudioFrame` events received from the model [codex-rs/tui/src/chatwidget/realtime.rs:44-44]().

### TUI State Transitions
The UI tracks the session through `RealtimeConversationPhase`: `Inactive`, `Starting`, `Active`, and `Stopping` [codex-rs/tui/src/chatwidget/realtime.rs:23-29]().

For more details on the TUI integration, see [Realtime TUI Integration](#11.2).

Sources: [codex-rs/tui/src/voice.rs:26-51](), [codex-rs/tui/src/chatwidget/realtime.rs:32-45]()

---

## Realtime API Protocol (V2)

The `V2` protocol introduces structured "Handoffs," allowing the realtime model to delegate complex tasks to a background "Agent."

### Key Protocol Components
- **`background_agent` Tool**: A virtual tool the realtime model calls to trigger a standard Open Interpreter background task [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:18-18]().
- **`remain_silent` Tool**: Used by the model to acknowledge system messages without generating audio output [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:19-19]().
- **Handoff Logic**: When `HandoffRequested` is received, the `RealtimeInputTask` manages the transition between the voice session and the background agent [codex-rs/core/src/realtime_conversation.rs:109-119]().

### Event Handling Table
| Event Type | Logic Site | Description |
| :--- | :--- | :--- |
| `response.output_audio.delta` | `parse_output_audio_delta_event` | Raw PCM data streamed to the player [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:29-31]() |
| `input_audio_buffer.speech_started` | `RealtimeInputAudioSpeechStarted` | Triggers UI interruption logic [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:49-56]() |
| `conversation.item.done` | `parse_handoff_requested_event` | Detects tool calls like `background_agent` [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:142-166]() |

For a comprehensive overview of the realtime API protocol, see [Realtime Transport and Protocol](#11.1).

Sources: [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:24-79](), [codex-rs/core/src/realtime_conversation.rs:187-197]()

---

## WebSocket Transport Implementation

The WebSocket transport layer uses `tokio-tungstenite` and implements a command-based pump to handle concurrent sending and receiving.

### `WsStream` and `WsCommand`
The `WsStream` struct encapsulates the WebSocket connection and uses a `pump_task` to process outbound `WsCommand` messages and inbound frames [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:50-53]().

**Inbound Frame Processing:**
1.  **Text Frames**: Parsed using the `RealtimeEventParser` (V1 or V2) [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:118-121]().
2.  **Binary Frames**: Logged as errors (the protocol typically uses Base64 in text frames for audio) [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:125-130]().
3.  **Ping/Pong**: Handled automatically to keep the connection alive [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:109-116]().

For more details on the WebSocket and WebRTC transports, see [Realtime Transport and Protocol](#11.1).

Sources: [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:66-103](), [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs:221-229]()

---

# Page: Realtime Transport and Protocol

# Realtime Transport and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs](codex-rs/app-server-protocol/src/protocol/v2/realtime.rs)
- [codex-rs/app-server/src/request_processors/turn_processor.rs](codex-rs/app-server/src/request_processors/turn_processor.rs)
- [codex-rs/app-server/tests/suite/v2/experimental_api.rs](codex-rs/app-server/tests/suite/v2/experimental_api.rs)
- [codex-rs/app-server/tests/suite/v2/realtime_conversation.rs](codex-rs/app-server/tests/suite/v2/realtime_conversation.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_common.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_common.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v1.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v1.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs)
- [codex-rs/codex-api/tests/realtime_websocket_e2e.rs](codex-rs/codex-api/tests/realtime_websocket_e2e.rs)
- [codex-rs/core/src/realtime_conversation.rs](codex-rs/core/src/realtime_conversation.rs)
- [codex-rs/core/tests/suite/realtime_conversation.rs](codex-rs/core/tests/suite/realtime_conversation.rs)

</details>



The Realtime subsystem provides low-latency, streaming conversation capabilities using WebSocket and WebRTC transports. It supports two distinct protocol versions (V1 and V2) to interface with various model providers and manages the complex lifecycle of audio-visual-textual bidirectional streams.

## Realtime Architecture and Lifecycle

The `RealtimeConversationManager` in `codex-rs/core/src/realtime_conversation.rs` is the primary orchestrator for realtime sessions [codex-rs/core/src/realtime_conversation.rs:99-101](). It manages the `ConversationState` and handles the transition between the background agent (standard text-based LLM) and the realtime voice model.

### Connection Lifecycle
The connection process involves a handshake and session configuration phase:
1.  **Transport Initiation**: A client requests a realtime session via `thread/realtime/start` [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:67-114]().
2.  **Websocket/WebRTC Setup**: The system establishes a connection using `RealtimeWebsocketClient` [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:67-158]().
3.  **Session Configuration**: Once connected, the client sends a `session.update` message containing instructions, voice selection, and output modalities [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs:47-51]().
4.  **Audio Streaming**: PCM audio data is streamed in chunks via `input_audio_buffer.append` [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs:38-39]().

### Data Flow: Natural Language to Code Entities

The following diagram maps the logical concepts of a realtime conversation to the specific code entities that implement them.

**Realtime Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserVoice["User Voice (Audio)"]
        ModelVoice["Model Voice (Audio)"]
        Transcript["Conversation Transcript"]
    end

    subgraph "Code Entity Space"
        AudioChunk["ThreadRealtimeAudioChunk"]
        WsWriter["RealtimeWebsocketWriter"]
        EvtParser["RealtimeEventParser"]
        ConvMgr["RealtimeConversationManager"]
        ProtocolV2["parse_realtime_event_v2"]
    end

    UserVoice -->|Encoded as Base64| AudioChunk
    AudioChunk -->|Sent via| WsWriter
    WsWriter -->|WebSocket Frame| ConvMgr
    ConvMgr -->|Parses Wire Data| EvtParser
    EvtParser -->|Dispatch| ProtocolV2
    ProtocolV2 -->|Generates| Transcript
    ProtocolV2 -->|Streams back| ModelVoice
```
Sources: [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:17-23](), [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs:13-16](), [codex-rs/core/src/realtime_conversation.rs:99-101](), [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:24-79]()

## Transport Implementations

Open Interpreter supports two primary transport layers for realtime interaction.

### WebSocket Transport
The WebSocket implementation uses `tokio-tungstenite` to manage a persistent bidirectional stream. The `WsStream` struct wraps the raw `WebSocketStream` and provides a command-based interface for sending and receiving messages [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:51-64]().

- **Sampling Rate**: Default audio sample rate is 24,000 Hz (24kHz) [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_common.rs:21]().
- **Format**: Audio is transmitted as raw PCM in Base64 strings [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs:38-39]().

### WebRTC Transport (Experimental)
WebRTC is used for peer-to-peer audio streaming, reducing latency by bypassing some server-side buffering. It uses an SDP (Session Description Protocol) handshake initiated via the `ThreadRealtimeStartTransport::Webrtc` variant [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:120-127]().

## Protocol Versions

The system supports two protocol versions to handle evolving API standards (primarily following OpenAI's Realtime API iterations).

| Feature | Realtime V1 | Realtime V2 |
| :--- | :--- | :--- |
| **Parser** | `parse_realtime_event_v1` | `parse_realtime_event_v2` |
| **Tooling** | Standard function calls | Specialized `background_agent` and `remain_silent` tools |
| **Session Mode** | Conversational only | Conversational or Transcription |
| **Handoffs** | Manual `conversation.handoff.append` | Automatic `background_agent` delegation |

Sources: [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs:13-16](), [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs:33-36](), [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_common.rs:24-32]()

### V2 Background Agent Delegation
In V2, the realtime model uses a specific tool called `background_agent` to delegate complex tasks (like code execution) to the standard Open Interpreter core [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs:33-34](). When this tool is called, the `RealtimeConversationManager` intercepts the `HandoffRequested` event [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:160-166]().

**V2 Handoff Data Flow**
```mermaid
sequenceDiagram
    participant User
    participant RT_Client as RealtimeWebsocketClient
    participant Core as RealtimeConversationManager
    participant Agent as BackgroundAgent (Core)

    User->>RT_Client: Voice Input
    RT_Client->>Core: input_audio_buffer.append
    Core->>RT_Client: response.done (Tool Call: background_agent)
    Core->>Agent: Start Turn (Text Context)
    Agent-->>Core: Tool Result / Final Message
    Core->>RT_Client: conversation.item.create (Role: Assistant)
    RT_Client->>User: Audio/Text Output
```
Sources: [codex-rs/core/src/realtime_conversation.rs:122-129](), [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:142-166](), [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs:39-60]()

## Audio Management

Audio is processed in frames defined by `RealtimeAudioFrame` [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs:4-8]().

### Inbound Audio
Audio chunks from the client are queued using `AUDIO_IN_QUEUE_CAPACITY` (256 frames) [codex-rs/core/src/realtime_conversation.rs:69](). This provides a buffer to handle network jitter before the data is sent to the model provider.

### Outbound Audio
When the model responds with audio, the `response.output_audio.delta` event is parsed into a `RealtimeEvent::AudioOut` variant [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:29-31](). This contains the raw data, sample rate, and channel count [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:112-124]().

## App Server Integration

The `app-server` exposes realtime functionality through experimental JSON-RPC methods.

- **`thread/realtime/start`**: Initiates the session and transport [codex-rs/app-server/tests/suite/v2/realtime_conversation.rs:30-33]().
- **`thread/realtime/stop`**: Gracefully closes the connection [codex-rs/app-server/tests/suite/v2/realtime_conversation.rs:34-35]().
- **`thread/realtime/appendAudio`**: Pushes raw audio data into an active session [codex-rs/app-server/tests/suite/v2/realtime_conversation.rs:16-17]().

Access to these methods requires the `experimental_api` capability to be enabled during the `initialize` handshake [codex-rs/app-server/tests/suite/v2/experimental_api.rs:67-115]().

Sources: [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:63-114](), [codex-rs/app-server/src/request_processors/turn_processor.rs:156-174](), [codex-rs/app-server/tests/suite/v2/experimental_api.rs:42-47]()

---

# Page: Realtime TUI Integration

# Realtime TUI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs](codex-rs/app-server-protocol/src/protocol/v2/realtime.rs)
- [codex-rs/app-server/src/request_processors/turn_processor.rs](codex-rs/app-server/src/request_processors/turn_processor.rs)
- [codex-rs/app-server/tests/suite/v2/app_list.rs](codex-rs/app-server/tests/suite/v2/app_list.rs)
- [codex-rs/app-server/tests/suite/v2/experimental_api.rs](codex-rs/app-server/tests/suite/v2/experimental_api.rs)
- [codex-rs/app-server/tests/suite/v2/experimental_feature_list.rs](codex-rs/app-server/tests/suite/v2/experimental_feature_list.rs)
- [codex-rs/app-server/tests/suite/v2/realtime_conversation.rs](codex-rs/app-server/tests/suite/v2/realtime_conversation.rs)
- [codex-rs/chatgpt/Cargo.toml](codex-rs/chatgpt/Cargo.toml)
- [codex-rs/chatgpt/src/connectors.rs](codex-rs/chatgpt/src/connectors.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_common.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_common.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v1.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v1.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs)
- [codex-rs/codex-api/tests/realtime_websocket_e2e.rs](codex-rs/codex-api/tests/realtime_websocket_e2e.rs)
- [codex-rs/core/src/realtime_conversation.rs](codex-rs/core/src/realtime_conversation.rs)
- [codex-rs/core/tests/suite/realtime_conversation.rs](codex-rs/core/tests/suite/realtime_conversation.rs)

</details>



This page details the integration of the experimental realtime conversation feature within the Terminal User Interface (TUI). It covers the TUI components responsible for voice interaction, the `TurnRequestProcessor`'s role in handling realtime events, the requirement for an experimental API flag, and the extensions to the App Server Protocol (v2 API) that enable realtime threads.

## Realtime Conversation in the TUI

The TUI provides a user interface for interacting with the realtime conversation feature, primarily through voice. This involves displaying transcription, indicating when the agent is speaking, and managing the overall state of the realtime session.

### Voice UI Components

While specific TUI rendering components for voice are not explicitly detailed in the provided code, the integration relies on the underlying `app-server` to manage the audio input/output and transcription. The TUI would consume notifications from the `app-server` to update its display. For instance, `ThreadRealtimeTranscriptDeltaNotification` [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:100-104]() and `ThreadRealtimeOutputAudioDeltaNotification` [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:94-98]() are key notifications that the TUI would process to show transcribed text and indicate audio output.

### Turn Processor for Realtime Events

The `TurnRequestProcessor` [codex-rs/app-server/src/request_processors/turn_processor.rs:69-82]() in the `app-server` is responsible for handling various requests related to conversation turns, including those originating from realtime sessions. When a realtime conversation is active, the `TurnRequestProcessor` orchestrates the flow of information between the client (TUI) and the core agent.

The `TurnRequestProcessor`'s `turn_start` method [codex-rs/app-server/src/request_processors/turn_processor.rs:156-174]() is the entry point for initiating a conversation turn. For realtime interactions, this involves setting up the session with appropriate parameters, such as `RealtimeOutputModality` (e.g., `Audio` or `Text`) [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:16-17]().

The `RealtimeConversationManager` [codex-rs/core/src/realtime_conversation.rs:99-101]() within the core handles the state and logic for realtime conversations. It manages inbound audio and text, outbound handoffs, and output events.

```mermaid
graph TD
    subgraph TUI
        A[User Input (Voice/Text)] --> B{TUI Realtime Handler};
        B --> C[Display Transcription/Agent Output];
    end

    subgraph App Server
        C -- JSON-RPC Request --> D[TurnRequestProcessor];
        D -- Orchestrates --> E[RealtimeConversationManager];
        E -- Sends Events --> F[RealtimeWebsocketClient];
    end

    subgraph Realtime Backend (e.g., OpenAI)
        F -- WebSocket --> G[Realtime API];
        G -- Processes Audio/Text --> H[LLM/TTS];
        H -- Streams Output --> G;
        G -- WebSocket --> F;
    end

    F -- Receives Events --> E;
    E -- Generates Notifications --> D;
    D -- JSON-RPC Notification --> C;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#afa,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
```
**Diagram: Realtime Conversation Data Flow**

Sources:
- [codex-rs/app-server/src/request_processors/turn_processor.rs:69-82]()
- [codex-rs/app-server/src/request_processors/turn_processor.rs:156-174]()
- [codex-rs/core/src/realtime_conversation.rs:99-101]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:100-104]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:94-98]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:16-17]()

## Experimental API Flag

The realtime conversation features are considered experimental and require explicit enablement. This is enforced at the `app-server` level. Any client attempting to use realtime methods without declaring support for the experimental API will receive an error.

The `InitializeCapabilities` struct [codex-rs/app-server-protocol/src/protocol/v2/initialize.rs:10-16]() includes an `experimental_api` flag. Clients, such as the TUI, must set this flag to `true` during the initialization handshake with the `app-server` to access experimental features like realtime conversation.

For example, tests demonstrate that methods like `thread/realtime/start` [codex-rs/app-server/tests/suite/v2/experimental_api.rs:91-106]() and `thread/realtime/webrtc/start` [codex-rs/app-server/tests/suite/v2/experimental_api.rs:196-211]() will fail if the `experimental_api` capability is not enabled.

```mermaid
graph TD
    A[TUI Client] --> B{App Server Initialize Request};
    B -- `experimental_api: true` --> C[App Server];
    C -- Grants Access --> D[Realtime API Methods];
    B -- `experimental_api: false` --> E[App Server];
    E -- Denies Access (Error) --> F[Realtime API Methods];
```
**Diagram: Experimental API Flag Enforcement**

Sources:
- [codex-rs/app-server-protocol/src/protocol/v2/initialize.rs:10-16]()
- [codex-rs/app-server/tests/suite/v2/experimental_api.rs:91-106]()
- [codex-rs/app-server/tests/suite/v2/experimental_api.rs:196-211]()

## App Server Protocol Extensions for Realtime Threads

The App Server Protocol (v2 API) has been extended to support realtime conversation threads. These extensions define the messages and notifications exchanged between the client (TUI) and the `app-server` for managing realtime sessions.

Key protocol methods and notifications include:

*   **`thread/realtime/start`**: Initiates a new realtime conversation session. Parameters include `thread_id`, `output_modality` (e.g., `Audio`), `prompt`, and `transport` (e.g., `WebSocket` or `WebRTC`) [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:20-31]().
*   **`thread/realtime/stop`**: Terminates an active realtime conversation session [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:33-36]().
*   **`thread/realtime/appendAudio`**: Sends audio chunks from the client to the `app-server` for transcription and processing [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:38-41]().
*   **`thread/realtime/appendSpeech`**: Sends speech text from the client to the `app-server` [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:43-46]().
*   **`thread/realtime/listVoices`**: Retrieves a list of available voices for text-to-speech [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:48-51]().

Notifications from the `app-server` to the client include:

*   **`thread/realtime/started`**: Indicates that a realtime session has successfully started [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:88-92]().
*   **`thread/realtime/transcriptDelta`**: Provides incremental updates to the transcribed text from the user [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:100-104]().
*   **`thread/realtime/outputAudioDelta`**: Delivers audio chunks generated by the agent for playback [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:94-98]().
*   **`thread/realtime/itemAdded`**: Notifies the client when a new item (e.g., a message or tool call) is added to the conversation history [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:82-86]().
*   **`thread/realtime/closed`**: Signals that the realtime session has ended [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:72-76]().
*   **`thread/realtime/error`**: Reports an error during the realtime session [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:78-80]().

The `RealtimeWebsocketClient` [codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs:100-102]() and `RealtimeWebsocketWriter` [codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs:103-105]() are responsible for handling the WebSocket communication for these realtime events. The `RealtimeEventParser` [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs:13-16]() distinguishes between different versions of the realtime protocol (V1 and RealtimeV2).

```mermaid
sequenceDiagram
    participant T as TUI Client
    participant AS as App Server
    participant RCM as RealtimeConversationManager
    participant RWC as RealtimeWebsocketClient
    participant RB as Realtime Backend

    T->>AS: thread/realtime/start (with experimental_api: true)
    AS->>RCM: Initialize Realtime Session
    RCM->>RWC: Establish WebSocket Connection
    RWC->>RB: WebSocket Handshake
    RB-->>RWC: WebSocket Connected
    RWC-->>RCM: RealtimeConversationStartedEvent
    RCM->>AS: thread/realtime/started Notification
    AS->>T: thread/realtime/started Notification

    loop User speaks
        T->>AS: thread/realtime/appendAudio (audio chunk)
        AS->>RCM: Process Audio
        RCM->>RWC: Send Audio to Backend
        RWC->>RB: WebSocket Message (audio)
        RB-->>RWC: WebSocket Message (transcript delta)
        RWC-->>RCM: RealtimeTranscriptDeltaEvent
        RCM->>AS: thread/realtime/transcriptDelta Notification
        AS->>T: thread/realtime/transcriptDelta Notification
    end

    RB-->>RWC: WebSocket Message (audio output delta)
    RWC-->>RCM: RealtimeOutputAudioDeltaEvent
    RCM->>AS: thread/realtime/outputAudioDelta Notification
    AS->>T: thread/realtime/outputAudioDelta Notification

    T->>AS: thread/realtime/stop
    AS->>RCM: Stop Realtime Session
    RCM->>RWC: Close WebSocket
    RWC->>RB: WebSocket Close Frame
    RB-->>RWC: WebSocket Close Frame
    RWC-->>RCM: RealtimeConversationClosedEvent
    RCM->>AS: thread/realtime/closed Notification
    AS->>T: thread/realtime/closed Notification
```
**Diagram: Realtime Thread Protocol Flow**

Sources:
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:20-31]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:33-36]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:38-41]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:43-46]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:48-51]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:88-92]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:100-104]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:94-98]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:82-86]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:72-76]()
- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs:78-80]()
- [codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs:100-102]()
- [codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs:103-105]()
- [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs:13-16]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server-client/Cargo.toml](codex-rs/app-server-client/Cargo.toml)
- [codex-rs/app-server-client/src/lib.rs](codex-rs/app-server-client/src/lib.rs)
- [codex-rs/app-server-client/src/remote.rs](codex-rs/app-server-client/src/remote.rs)
- [codex-rs/app-server-protocol/schema/json/ClientRequest.json](codex-rs/app-server-protocol/schema/json/ClientRequest.json)
- [codex-rs/app-server-protocol/schema/json/ServerNotification.json](codex-rs/app-server-protocol/schema/json/ServerNotification.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json)
- [codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts](codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/index.ts](codex-rs/app-server-protocol/schema/typescript/v2/index.ts)
- [codex-rs/app-server-protocol/src/protocol/common.rs](codex-rs/app-server-protocol/src/protocol/common.rs)
- [codex-rs/app-server-protocol/src/protocol/v2/tests.rs](codex-rs/app-server-protocol/src/protocol/v2/tests.rs)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/README.md](codex-rs/app-server/README.md)
- [codex-rs/app-server/src/bespoke_event_handling.rs](codex-rs/app-server/src/bespoke_event_handling.rs)
- [codex-rs/app-server/src/in_process.rs](codex-rs/app-server/src/in_process.rs)
- [codex-rs/app-server/src/lib.rs](codex-rs/app-server/src/lib.rs)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/message_processor.rs](codex-rs/app-server/src/message_processor.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/app-server/tests/suite/v2/mod.rs](codex-rs/app-server/tests/suite/v2/mod.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/config/src/config_toml.rs](codex-rs/config/src/config_toml.rs)
- [codex-rs/config/src/profile_toml.rs](codex-rs/config/src/profile_toml.rs)
- [codex-rs/config/src/schema.rs](codex-rs/config/src/schema.rs)
- [codex-rs/core-api/src/lib.rs](codex-rs/core-api/src/lib.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/config.schema.json](codex-rs/core/config.schema.json)
- [codex-rs/core/src/agent/control.rs](codex-rs/core/src/agent/control.rs)
- [codex-rs/core/src/agent/control_tests.rs](codex-rs/core/src/agent/control_tests.rs)
- [codex-rs/core/src/codex_delegate.rs](codex-rs/core/src/codex_delegate.rs)
- [codex-rs/core/src/codex_thread.rs](codex-rs/core/src/codex_thread.rs)
- [codex-rs/core/src/config/config_tests.rs](codex-rs/core/src/config/config_tests.rs)
- [codex-rs/core/src/config/mod.rs](codex-rs/core/src/config/mod.rs)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/session/config_lock.rs](codex-rs/core/src/session/config_lock.rs)
- [codex-rs/core/src/session/handlers.rs](codex-rs/core/src/session/handlers.rs)
- [codex-rs/core/src/session/mod.rs](codex-rs/core/src/session/mod.rs)
- [codex-rs/core/src/session/review.rs](codex-rs/core/src/session/review.rs)
- [codex-rs/core/src/session/session.rs](codex-rs/core/src/session/session.rs)
- [codex-rs/core/src/session/tests.rs](codex-rs/core/src/session/tests.rs)
- [codex-rs/core/src/session/tests/guardian_tests.rs](codex-rs/core/src/session/tests/guardian_tests.rs)
- [codex-rs/core/src/session/turn_context.rs](codex-rs/core/src/session/turn_context.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/core/src/thread_manager.rs](codex-rs/core/src/thread_manager.rs)
- [codex-rs/core/src/thread_manager_tests.rs](codex-rs/core/src/thread_manager_tests.rs)
- [codex-rs/core/src/thread_rollout_truncation.rs](codex-rs/core/src/thread_rollout_truncation.rs)
- [codex-rs/core/src/thread_rollout_truncation_tests.rs](codex-rs/core/src/thread_rollout_truncation_tests.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/event_processor_with_human_output.rs](codex-rs/exec/src/event_processor_with_human_output.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/features/src/feature_configs.rs](codex-rs/features/src/feature_configs.rs)
- [codex-rs/features/src/lib.rs](codex-rs/features/src/lib.rs)
- [codex-rs/features/src/tests.rs](codex-rs/features/src/tests.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/codex_tool_runner.rs](codex-rs/mcp-server/src/codex_tool_runner.rs)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/protocol/src/protocol.rs](codex-rs/protocol/src/protocol.rs)
- [codex-rs/thread-manager-sample/src/main.rs](codex-rs/thread-manager-sample/src/main.rs)
- [codex-rs/tools/src/tool_config.rs](codex-rs/tools/src/tool_config.rs)
- [codex-rs/tools/src/tool_config_tests.rs](codex-rs/tools/src/tool_config_tests.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/app.rs](codex-rs/tui/src/app.rs)
- [codex-rs/tui/src/app_event.rs](codex-rs/tui/src/app_event.rs)
- [codex-rs/tui/src/bottom_pane/chat_composer.rs](codex-rs/tui/src/bottom_pane/chat_composer.rs)
- [codex-rs/tui/src/bottom_pane/mod.rs](codex-rs/tui/src/bottom_pane/mod.rs)
- [codex-rs/tui/src/bottom_pane/textarea.rs](codex-rs/tui/src/bottom_pane/textarea.rs)
- [codex-rs/tui/src/chatwidget.rs](codex-rs/tui/src/chatwidget.rs)
- [codex-rs/tui/src/chatwidget/tests.rs](codex-rs/tui/src/chatwidget/tests.rs)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)
- [codex-rs/tui/src/slash_command.rs](codex-rs/tui/src/slash_command.rs)
- [codex-rs/tui/src/status_indicator_widget.rs](codex-rs/tui/src/status_indicator_widget.rs)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Open Interpreter (Codex) repository. It serves as a technical reference for onboarding engineers to understand the internal language and architectural components of the system.

## Core Concepts

### Thread & Session
A **Thread** represents a persistent conversation history identified by a `ThreadId`. A **Session** is the active runtime instance associated with a thread.
*   **ThreadManager**: The central coordinator for starting, resuming, and forking threads [codex-rs/core/src/thread_manager.rs:1-20]().
*   **CodexThread**: The core entity representing the state and history of a conversation [codex-rs/core/src/codex_thread.rs:1-10]().

Sources: [codex-rs/core/src/thread_manager.rs](), [codex-rs/core/src/codex_thread.rs]()

### Turn
A single exchange in the conversation. A turn starts when a user provides input and ends when the agent finishes its response (including all intermediate tool calls).
*   **TurnStatus**: An enum tracking the progress of a turn (e.g., `Idle`, `Running`, `Completed`, `Error`) [codex-rs/app-server-protocol/src/protocol/common.rs:115-120]().
*   **Steer**: The act of providing additional input or instructions to an active, running turn [codex-rs/app-server/src/message_processor.rs:100-100]().

Sources: [codex-rs/app-server-protocol/src/protocol/common.rs](), [codex-rs/app-server/src/message_processor.rs]()

### Rollout
A serialized log of a session's events, typically stored as a `.jsonl` file. It allows for perfect reconstruction of a session state for resuming or forking.
*   **RolloutItem**: A single entry in the rollout log [codex-rs/protocol/src/protocol.rs:170-170]().
*   **thread-store**: The crate responsible for persisting and loading rollout data [codex-rs/Cargo.toml:127-127]().

Sources: [codex-rs/protocol/src/protocol.rs](), [codex-rs/Cargo.toml]()

## UI & TUI Terms

### HistoryCell
The fundamental unit of rendering in the TUI. Each message, tool call, or system notification is wrapped in a `HistoryCell`.
*   **Implementation**: Defined as a trait `HistoryCell` which provides `display_lines` for the main viewport and `transcript_lines` for the overlay [codex-rs/tui/src/history_cell.rs:116-142]().
*   **Active Cell**: A transient cell that mutates in-place during streaming (e.g., as text is being typed by the LLM) [codex-rs/tui/src/chatwidget.rs:7-10]().

Sources: [codex-rs/tui/src/history_cell.rs](), [codex-rs/tui/src/chatwidget.rs]()

### ChatComposer
The state machine managing the bottom-pane input area in the TUI.
*   **TextArea**: The underlying widget for text entry [codex-rs/tui/src/bottom_pane/chat_composer.rs:5-5]().
*   **PasteBurst**: A mechanism to handle rapid sequences of character events from terminals that don't support bracketed paste, common on Windows [codex-rs/tui/src/bottom_pane/chat_composer.rs:81-90]().

Sources: [codex-rs/tui/src/bottom_pane/chat_composer.rs](), [codex-rs/tui/src/bottom_pane/textarea.rs]()

### Transcript Overlay
A full-screen view (triggered by `Ctrl+T`) that shows the "raw" history of the conversation, including hidden tool outputs and system logs.
*   **Logic**: Managed via `App::overlay_forward_event` [codex-rs/tui/src/chatwidget.rs:12-13]().

Sources: [codex-rs/tui/src/chatwidget.rs]()

## Tooling & Execution

### MCP (Model Context Protocol)
An open standard that enables AI models to interact with external tools and data sources.
*   **codex-mcp**: The crate implementing the MCP client and server logic [codex-rs/Cargo.toml:214-214]().
*   **McpServerElicitationRequest**: A request from the app server to the TUI to elicit information for an MCP server [codex-rs/app-server-protocol/src/protocol/common.rs:100-100]().

Sources: [codex-rs/Cargo.toml](), [codex-rs/app-server-protocol/src/protocol/common.rs]()

### Tool Registry
The system that maps LLM function calls to internal Rust code execution.
*   **ToolRegistryBuilder**: Used to register and configure available tools based on the model's capabilities [codex-rs/core/src/agent/control.rs:100-100]().
*   **DiscoverableTool**: Tools that the agent can "find" in its environment without being explicitly pre-configured [codex-rs/core/src/agent/control.rs:100-100]().

Sources: [codex-rs/core/src/agent/control.rs]()

### Exec Policy
A security layer that governs what shell commands or file operations the agent is allowed to perform.
*   **ExecPolicyManager**: Evaluates commands against a set of rules (safe, unsafe, forbid) [codex-rs/execpolicy/src/lib.rs:1-10]().

Sources: [codex-rs/execpolicy/src/lib.rs]()

## Architectural Diagrams

### Natural Language to Code Entity Mapping (Turn Lifecycle)
The following diagram illustrates how a user's natural language request traverses the system to trigger specific code entities.

**Turn Execution Flow**
```mermaid
graph TD
    User["User (Natural Language)"] -- "Enters Text" --> Composer["ChatComposer (codex-rs/tui/src/bottom_pane/chat_composer.rs)"]
    Composer -- "AppEvent::Submit (codex-rs/tui/src/app_event.rs)" --> App["App Loop (codex-rs/tui/src/app.rs)"]
    App -- "ClientRequest::TurnStart (codex-rs/app-server-protocol/schema/json/ClientRequest.json)" --> MsgProc["CodexMessageProcessor (codex-rs/app-server/src/message_processor.rs)"]
    MsgProc -- "Session::start_turn (codex-rs/core/src/session/session.rs)" --> CoreSession["Session (codex-rs/core/src/session/mod.rs)"]
    CoreSession -- "AgentControl::spawn (codex-rs/core/src/agent/control.rs)" --> Agent["Agent (codex-rs/core/src/agent/control.rs)"]
    Agent -- "LLM Tool Call" --> ToolRouter["ToolRouter (codex-rs/core/src/agent/control.rs)"]
    ToolRouter -- "Dispatch" --> ToolHandler["ToolHandler (e.g., ShellHandler)"]
    ToolHandler -- "Execute" --> Exec["ExecManager (codex-rs/exec/src/lib.rs)"]
```
Sources: [codex-rs/tui/src/app.rs:1-20](), [codex-rs/app-server/src/message_processor.rs:1-10](), [codex-rs/core/src/session/session.rs:1-10](), [codex-rs/core/src/agent/control.rs:1-10](), [codex-rs/exec/src/lib.rs:1-10]()

### TUI Component Architecture
Mapping the visual TUI elements to their respective Rust structs and traits.

**TUI Visual to Code Mapping**
```mermaid
graph LR
    subgraph "Visual Terminal"
        MainView["Main Chat Area"]
        InputArea["Bottom Input Bar"]
        StatusLine["Status/Spinner Bar"]
    end

    subgraph "Code Entities"
        MainView --- ChatWidget["ChatWidget (codex-rs/tui/src/chatwidget.rs)"]
        ChatWidget --- HistoryCell["HistoryCell Trait (codex-rs/tui/src/history_cell.rs)"]
        InputArea --- ChatComposer["ChatComposer (codex-rs/tui/src/bottom_pane/chat_composer.rs)"]
        StatusLine --- StatusIndicatorWidget["StatusIndicatorWidget (codex-rs/tui/src/status_indicator_widget.rs)"]
    end

    HistoryCell --> UserHistoryCell["UserHistoryCell (codex-rs/tui/src/history_cell.rs)"]
    HistoryCell --> AssistantHistoryCell["AssistantHistoryCell (codex-rs/tui/src/history_cell.rs)"]
    HistoryCell --> ExecCell["ExecCell (codex-rs/tui/src/exec_cell.rs)"]
```
Sources: [codex-rs/tui/src/chatwidget.rs:1-10](), [codex-rs/tui/src/history_cell.rs:1-10](), [codex-rs/tui/src/bottom_pane/chat_composer.rs:1-10](), [codex-rs/tui/src/status_indicator_widget.rs:1-10]()

## Domain Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Compaction** | The process of summarizing old conversation history to stay within LLM token limits. | [codex-rs/core/src/session/turn_context.rs:1-10]() |
| **Harness** | A specific prompt template or behavioral wrapper for a model (e.g., `claude-code`, `swe-agent`). | [codex-rs/core/src/config/mod.rs:87-87]() |
| **Guardian** | A specialized sub-agent that reviews proposed actions for security or policy violations. | [codex-rs/protocol/src/protocol.rs:75-75]() |
| **Skill** | A high-level abstraction for a set of tools or capabilities, often defined in `SKILL.md`. | [codex-rs/core-skills/src/lib.rs:1-10]() |
| **App Server** | The background daemon that manages sessions and provides a JSON-RPC API for clients. | [codex-rs/app-server/README.md:1-10]() |
| **Backtrack** | The logic used to "undo" parts of a conversation or return to a previous state. | [codex-rs/tui/src/app_backtrack.rs:1-10]() |
| **Feature Flag** | A mechanism to enable or disable specific functionalities, often controlled via configuration. | [codex-rs/features/src/lib.rs:1-10]() |
| **StateRuntime** | The component responsible for managing the SQLite database for persistent session data. | [codex-rs/state/src/lib.rs:1-10]() |
| **MultitoolCli** | The main entry point for the command-line interface, dispatching to various subcommands. | [codex-rs/cli/src/main.rs:109-124]() |

Sources: [codex-rs/core/src/session/turn_context.rs](), [codex-rs/core/src/config/mod.rs](), [codex-rs/protocol/src/protocol.rs](), [codex-rs/core-skills/src/lib.rs](), [codex-rs/app-server/README.md](), [codex-rs/tui/src/app_backtrack.rs](), [codex-rs/features/src/lib.rs](), [codex-rs/state/src/lib.rs](), [codex-rs/cli/src/main.rs]()