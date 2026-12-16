# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.es-419.md](README.es-419.md)
- [README.id.md](README.id.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.ru.md](README.ru.md)
- [README.uk.md](README.uk.md)
- [README.vi.md](README.vi.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/agent/Cargo.toml](crates/agent/Cargo.toml)
- [crates/app-server/Cargo.toml](crates/app-server/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/config/Cargo.toml](crates/config/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/execpolicy/Cargo.toml](crates/execpolicy/Cargo.toml)
- [crates/hooks/Cargo.toml](crates/hooks/Cargo.toml)
- [crates/tools/Cargo.toml](crates/tools/Cargo.toml)
- [crates/tui/Cargo.toml](crates/tui/Cargo.toml)
- [crates/tui/src/lib.rs](crates/tui/src/lib.rs)
- [crates/tui/src/receipts.rs](crates/tui/src/receipts.rs)
- [crates/tui/src/receipts/tests.rs](crates/tui/src/receipts/tests.rs)
- [crates/tui/src/tools/review.rs](crates/tui/src/tools/review.rs)
- [crates/tui/src/tools/review_hunks.rs](crates/tui/src/tools/review_hunks.rs)
- [crates/tui/src/tools/review_pr.rs](crates/tui/src/tools/review_pr.rs)
- [crates/tui/src/tools/shell.rs](crates/tui/src/tools/shell.rs)
- [crates/tui/src/tools/shell/tests.rs](crates/tui/src/tools/shell/tests.rs)
- [crates/tui/src/tools/tasks.rs](crates/tui/src/tools/tasks.rs)
- [docs/RECEIPTS.md](docs/RECEIPTS.md)
- [npm/deepseek-tui/package.json](npm/deepseek-tui/package.json)

</details>



Codewhale is an open-source terminal coding agent designed to automate development tasks. It interacts with your repository, edits files, runs commands, and integrates with various LLM providers and local models. The agent operates within your terminal, providing an interactive Text User Interface (TUI) for managing tasks and reviewing its actions.

This page provides a high-level overview of Codewhale's architecture, repository layout, and core concepts. For detailed information on specific topics, refer to the linked child pages.

Sources:
- [README.md:8-14]()

## High-Level Architecture

Codewhale's architecture follows a layered approach, starting from the command-line interface (CLI) and progressing through the TUI to the core agent engine, which interacts with various providers and tools.

### Architecture Diagram

```mermaid
graph TD
    User["User (Natural Language)"] --> CLI["codewhale CLI (crates/cli)"]
    CLI --> TUI["Terminal UI (crates/tui)"]
    TUI --> Engine["Agent Engine (crates/tui/src/core)"]
    Engine --> Providers["LLM Providers (e.g., OpenAI, DeepSeek)"]
    Engine --> Tools["Tools (e.g., shell, file, git, web_search)"]
    Tools --> Workspace["Workspace (Files, Git)"]
    Providers --> LLM_Models["LLM Models"]

    subgraph "Codewhale System"
        CLI
        TUI
        Engine
        Providers
        Tools
    end

    subgraph "External Systems"
        Workspace
        LLM_Models
    end

    style CLI fill:#ace,stroke:#333,stroke-width:2px
    style TUI fill:#ace,stroke:#333,stroke-width:2px
    style Engine fill:#ace,stroke:#333,stroke-width:2px
    style Providers fill:#ace,stroke:#333,stroke-width:2px
    style Tools fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Codewhale High-Level Architecture**

Sources:
- [crates/cli/src/main.rs]()
- [crates/tui/src/lib.rs]()
- [crates/tui/src/core.rs]()
- [crates/tui/src/tools/shell.rs]()
- [crates/tui/src/llm_client.rs]()

### Component Breakdown

*   **CLI (`crates/cli`)**: The entry point for Codewhale. It handles command-line arguments, dispatches commands, and can run tasks non-interactively using `codewhale exec`.
    *   For details, see [CLI and Entrypoints](#2).
*   **Terminal UI (`crates/tui`)**: Provides an interactive full-screen terminal interface. It manages application state, renders views, handles user input, and displays agent activity.
    *   For details, see [Terminal UI (crates/tui/src/tui)](#3).
*   **Agent Engine (`crates/tui/src/core`)**: The core intelligence of Codewhale. It orchestrates the agent's turn loop, manages context, handles approvals, delegates to subagents, and utilizes various tools.
    *   For details, see [Agent Engine](#4).
*   **Providers**: Integrates with various Large Language Model (LLM) providers (e.g., Anthropic, OpenAI, DeepSeek) and local models (e.g., Ollama). It handles model selection, API key management, and communication with LLMs.
    *   For details, see [Providers, Models and Configuration](#7).
*   **Tools**: A collection of capabilities the agent can use to interact with the environment. This includes file system operations, shell command execution, Git operations, web search, and more.
    *   For details, see [Tools and Extensibility](#5).

## Repository Layout

The Codewhale repository is organized into several top-level directories, primarily `crates/`, `web/`, `pet/`, and `docs/`.

```mermaid
graph TD
    Repo["Codewhale Repository"]
    Repo --> Crates["crates/"]
    Repo --> Web["web/"]
    Repo --> Pet["pet/"]
    Repo --> Docs["docs/"]
    Repo --> OtherFiles["(README.md, Cargo.toml, etc.)"]

    subgraph "crates/"
        Cli["cli/"]
        Tui["tui/"]
        Agent["agent/"]
        Models["models/"]
        ToolsCrate["tools/"]
        Config["config/"]
        Runtime["runtime/"]
        AppServer["app-server/"]
        Workflow["workflow/"]
        Localization["localization/"]
        // ... many other crates
    end

    Crates --> Cli
    Crates --> Tui
    Crates --> Agent
    Crates --> Models
    Crates --> ToolsCrate
    Crates --> Config
    Crates --> Runtime
    Crates --> AppServer
    Crates --> Workflow
    Crates --> Localization
```
**Diagram: Codewhale Repository Structure**

Sources:
- [Cargo.toml:2-34]()

### Directory Breakdown

*   **`crates/`**: This directory contains the core Rust crates that make up the Codewhale application. Each subdirectory within `crates/` is a separate Rust package.
    *   **`crates/cli`**: The command-line interface executable. [crates/cli/Cargo.toml:1-9]()
    *   **`crates/tui`**: The main Text User Interface application and the agent engine. [crates/tui/Cargo.toml:1-8]()
    *   **`crates/agent`**: Core agent logic and abstractions.
    *   **`crates/models`**: Data structures for LLM requests, responses, and internal models.
    *   **`crates/tools`**: Definitions and implementations of the tools the agent uses.
    *   **`crates/config`**: Configuration management and parsing.
    *   **`crates/runtime`**: Shared runtime utilities and components.
    *   **`crates/app-server`**: The HTTP API server for integrations. [crates/app-server/Cargo.toml:1-8]()
    *   **`crates/workflow`**: Logic for defining and executing workflows.
    *   **`crates/localization`**: Internationalization resources.
    *   For a detailed map of all crates, see [Workspace and Crate Map](#1.2).
*   **`web/`**: Contains the source code for the Codewhale marketing website and documentation portal, built with Next.js.
    *   For details, see [Website, Docs and Localization](#10).
*   **`pet/`**: Houses the cross-platform companion application, which includes the animated whale pet mode.
    *   For details, see [Website, Docs and Localization](#10).
*   **`docs/`**: Contains documentation files, including installation guides, conceptual explanations, and feature descriptions.
    *   For details, see [Website, Docs and Localization](#10).
*   **Other top-level files**: Include `README.md`, `Cargo.toml` (workspace root), `LICENSE`, `CHANGELOG.md`, and `CONTRIBUTING.md`.

## Getting Started and Installation

Codewhale can be installed via various methods, including a shell script for macOS/Linux, `winget` for Windows, `npm`, and `cargo`. The installation process typically places the `codewhale` binary in your system's PATH. Upon first run, users are guided through setting up LLM providers and API keys.

For detailed installation instructions and first-run setup, see [Getting Started and Installation](#1.1).

Sources:
- [README.md:32-62]()

## Modes, Permissions, and Core Concepts

Codewhale operates with distinct modes and permission levels to control its behavior and access to your system.

*   **Modes**:
    *   **Plan**: Reads and searches the repository without making changes.
    *   **Work**: Edits files and runs commands.
    *   **Operate**: Treats your request as a goal and continues until verified or input is needed.
*   **Permissions**:
    *   **Ask**: Applies file edits without asking but prompts before non-read-only shell commands.
    *   **Auto-Review**: Uses rules and a reviewer model to approve routine actions and refuse high-risk ones.
    *   **Full Access**: Never asks for approval and disables Codewhale's sandbox.

Other core concepts include goals, receipts (audit trails of agent actions), and trust mechanisms.

For a comprehensive explanation of modes, permissions, and other core concepts, see [Modes, Permissions and Core Concepts](#1.3).

Sources:
- [README.md:96-104]()

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AUTHOR_MAP](.github/AUTHOR_MAP)
- [crates/cli/src/update.rs](crates/cli/src/update.rs)
- [crates/release/Cargo.toml](crates/release/Cargo.toml)
- [crates/release/src/install.rs](crates/release/src/install.rs)
- [crates/release/src/launch.rs](crates/release/src/launch.rs)
- [crates/release/src/lib.rs](crates/release/src/lib.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/tests/parity_tools.rs](crates/tools/tests/parity_tools.rs)
- [crates/tui/src/commands/groups/utility/update.rs](crates/tui/src/commands/groups/utility/update.rs)
- [crates/tui/src/tui/setup/mod.rs](crates/tui/src/tui/setup/mod.rs)
- [docs/CONTRIBUTORS.md](docs/CONTRIBUTORS.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/assets/contributors.png](docs/assets/contributors.png)
- [docs/contributors.json](docs/contributors.json)
- [docs/zh_hans/INSTALL.md](docs/zh_hans/INSTALL.md)
- [npm/codewhale/README.md](npm/codewhale/README.md)
- [npm/codewhale/scripts/artifacts.js](npm/codewhale/scripts/artifacts.js)
- [npm/codewhale/scripts/verify-release-assets.js](npm/codewhale/scripts/verify-release-assets.js)
- [npm/codewhale/test/artifacts.test.js](npm/codewhale/test/artifacts.test.js)
- [npm/codewhale/test/release-assets.test.js](npm/codewhale/test/release-assets.test.js)
- [scripts/contributor-wall.py](scripts/contributor-wall.py)
- [scripts/release/generate-release-body.sh](scripts/release/generate-release-body.sh)
- [scripts/release/generate-release-body.test.sh](scripts/release/generate-release-body.test.sh)
- [scripts/release/prepare-local-release-assets.js](scripts/release/prepare-local-release-assets.js)
- [scripts/release/verify-release-assets.sh](scripts/release/verify-release-assets.sh)
- [web/lib/release-credits.ts](web/lib/release-credits.ts)

</details>



This page details the various methods for installing Codewhale, performing a first run, and configuring API keys and providers. It covers installation via `npm`, direct downloads, and building from source, along with initial setup flows within the Terminal User Interface (TUI).

## Installation Paths

Codewhale offers several installation methods to suit different user preferences and environments. The recommended method for most users is the official installer, which provides checksum-verified binaries and supports self-updates [docs/INSTALL.md:129-131]().

### Recommended Installer (Linux or macOS)

For Linux and macOS, the quickest way to install Codewhale is using the `curl | sh` installer. This script downloads two checksum-verified binaries into `~/.local/bin` without requiring `sudo` privileges [docs/INSTALL.md:63-64]().

```bash
# 1. Install. Downloads two checksum-verified binaries into ~/.local/bin (no sudo).
curl -fsSL https://codewhale.net/install.sh | sh

# 2. Make sure ~/.local/bin is on your PATH, now and in future terminals.
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc    # zsh: use ~/.zshrc
export PATH="$HOME/.local/bin:$PATH"
codewhale --version          # -> codewhale 0.10.0 (1be1a703b975)
```
Sources: [docs/INSTALL.md:63-69]()

### npm

Codewhale can be installed as an `npm` package. This method downloads the native Codewhale binaries matching your platform, verifies them against the release SHA-256 manifest, and installs `codewhale` and `codew` commands [npm/codewhale/README.md:11-14]().

```bash
npm install -g codewhale
# or
pnpm add -g codewhale
```
Sources: [npm/codewhale/README.md:24-28]()

The `postinstall` script attempts to download platform binaries into `bin/downloads/` [npm/codewhale/README.md:43-44](). On Linux x64, it concurrently probes GitHub Releases and the CNB mirror for checksum manifests, locking to the first valid source [npm/codewhale/README.md:44-48]().

#### Supported Platforms for npm

Prebuilt binaries are automatically downloaded for:
*   Linux x64 and arm64
*   macOS x64 and arm64
*   Windows x64 and arm64
*   Android arm64 / Termux (preview) [npm/codewhale/README.md:73-80]()

The `npm/codewhale/scripts/artifacts.js` module determines the correct binary names based on the operating system and architecture [npm/codewhale/scripts/artifacts.js:70-97](). For example, `openharmony` is aliased to `linux` [npm/codewhale/scripts/artifacts.js:64-67](), and `android` `arm64` resolves to `codewhale-android-arm64` [npm/codewhale/test/artifacts.test.js:42-47]().

#### Wrapper Configuration

The `npm` wrapper can be configured using environment variables or `package.json` settings to control download behavior, release sources, and other options [npm/codewhale/README.md:97-112]().

| Setting | Description |
|---|---|
| `codewhaleBinaryVersion` (in `package.json`) | Default native binary version. |
| `CODEWHALE_RELEASE_BASE_URL` | Canonical override for release asset directory. Must contain `codewhale-artifacts-sha256.txt` and platform binaries. Legacy aliases `DEEPSEEK_TUI_RELEASE_BASE_URL` and `DEEPSEEK_RELEASE_BASE_URL` are also supported. |
| `CODEWHALE_USE_CNB_MIRROR=1` | Forces the CNB mirror on Linux x64 and OpenHarmony x64. |
| `CODEWHALE_VERSION` | Overrides the release version to download. |
| `CODEWHALE_GITHUB_REPO` | Overrides the source repository (defaults to `codewhale-hq/CodeWhale`). |
| `CODEWHALE_FORCE_DOWNLOAD=1` | Forces download even if a cached binary exists. |
| `CODEWHALE_DISABLE_INSTALL=1` | Skips install-time download. |
| `CODEWHALE_OPTIONAL_INSTALL=1` | Makes install-time download failures warn instead of failing `npm install`. |
| `CODEWHALE_QUIET_INSTALL=1` | Suppresses installer progress messages. |
| `CODEWHALE_DOWNLOAD_TIMEOUT_MS` | Overrides the total download budget. |
| `CODEWHALE_DOWNLOAD_STALL_MS` | Overrides the no-progress stall budget. |
| `CODEWHALE_SKIP_GLIBC_CHECK=1` | Bypasses the Linux glibc preflight check. |

Sources: [npm/codewhale/README.md:97-112]()

### Manual Download from GitHub Releases

For air-gapped or security-reviewed machines, binaries can be downloaded directly from GitHub Releases [docs/INSTALL.md:132-133](). Each release includes platform-specific archives and an installer for Windows.

The `scripts/release/generate-release-body.sh` script generates the GitHub Release body, including installation instructions for various platforms and archive types [scripts/release/generate-release-body.sh:49-116]().

#### Archive Contents

Each archive contains the `codewhale` and `codew` commands, along with an install script.

| Platform | Archive | Install Script |
|---|---|---|
| Linux x64 | `codewhale-linux-x64.tar.gz` | `install.sh` |
| Linux ARM64 | `codewhale-linux-arm64.tar.gz` | `install.sh` |
| Android ARM64 (Termux) | `codewhale-android-arm64.tar.gz` | `install.sh` |
| macOS x64 | `codewhale-macos-x64.tar.gz` | `install.sh` |
| macOS ARM | `codewhale-macos-arm64.tar.gz` | `install.sh` |
| Windows x64 (installer) | `CodeWhaleSetup.exe` | NSIS setup |
| Windows x64 | `codewhale-windows-x64.zip` | `install.bat` |
| Windows x64 (portable) | `codewhale-windows-x64-portable.zip` | — |
| Windows ARM64 | `codewhale-windows-arm64.zip` | `install.bat` |
| Windows ARM64 (portable) | `codewhale-windows-arm64-portable.zip` | — |

Sources: [scripts/release/generate-release-body.sh:104-116]()

#### Verification

After manual download, it is recommended to verify the integrity of the downloaded files using the provided SHA-256 checksum manifests (`codewhale-artifacts-sha256.txt` and `codewhale-bundles-sha256.txt`) [scripts/release/generate-release-body.sh:147-160]().

```bash
# Linux — archive bundles
sha256sum -c codewhale-bundles-sha256.txt --ignore-missing

# Linux — individual binaries
sha256sum -c codewhale-artifacts-sha256.txt --ignore-missing

# macOS
shasum -a 256 -c codewhale-bundles-sha256.txt --ignore-missing
shasum -a 256 -c codewhale-artifacts-sha256.txt --ignore-missing
```
Sources: [scripts/release/generate-release-body.sh:151-160]()

### Cargo / Build from Source

For users who prefer to build from source or whose platform lacks prebuilt binaries, Codewhale can be installed using Cargo. This requires Rust 1.89+ [npm/codewhale/scripts/artifacts.js:105]().

```bash
git clone --branch main https://github.com/codewhale-hq/CodeWhale.git
cd CodeWhale
cargo build --release --locked -p codewhale-cli
target/release/codewhale --version
```
Sources: [docs/INSTALL.md:44-47]()

The `cargo install codewhale-cli --locked` command installs the `codewhale` binary [scripts/release/generate-release-body.sh:90-91](). Cargo does not create a `codew` alias, which can be added manually via a symlink [scripts/release/generate-release-body.sh:91-95]().

### Updating and Rolling Back

The `codewhale update` command fetches the latest release from GitHub, downloads the platform-correct binary, verifies its SHA256 checksum, and atomically replaces the currently running binary [crates/cli/src/update.rs:1-6]().

```bash
codewhale update
```

The update process checks for the latest stable or beta release based on the `--beta` flag [crates/cli/src/update.rs:62-63](). It compares the current version (`env!("CARGO_PKG_VERSION")`) with the latest available tag [crates/cli/src/update.rs:63-64](). If an update is available and the install method supports self-update, it prompts the user to install [crates/cli/src/update.rs:97-101]().

#### Update Process Flow
```mermaid
graph TD
    A[Start Update] --> B{Detect Executable Identity};
    B --> C{Detect Install Method};
    C --> D{Check for Protected Location};
    D --> E{Determine Release Channel (Stable/Beta)};
    E --> F{Fetch Latest Release Metadata};
    F --> G{Compare Current vs. Latest Version};
    G{Update Needed?} -- Yes --> H{Validate Update Target};
    H --> I{Resolve Download Plan (GitHub/Mirror)};
    I --> J{Download and Verify Assets};
    J --> K{Atomically Replace Binary};
    K --> L[Update Complete];
    G{Update Needed?} -- No --> M[Already Up to Date];
    D -- Protected Location --> N[Self-update Disabled];
    C -- Managed Install --> O[Managed Install Warning];
```
Sources: [crates/cli/src/update.rs:53-164](), [crates/release/src/lib.rs:104-125]()

## First Run and API Key Setup

After installation, Codewhale requires an API key from a model provider to function. DeepSeek is the default provider [docs/INSTALL.md:10]().

### Initial Setup Steps

1.  **Install Codewhale** (as described above).
2.  **Configure API Key**: Use `codewhale auth set --provider <provider_name>` to set your API key. For example, for DeepSeek:
    ```bash
    codewhale auth set --provider deepseek    # prompts for the key; nothing is echoed
    codewhale auth status --provider deepseek # "active source: secret store"
    ```
    Sources: [docs/INSTALL.md:72-73]()
    This command prompts for the key, which is stored securely.
3.  **Run your first task**: Navigate to a Git repository and launch Codewhale:
    ```bash
    cd ~/your-project
    codewhale
    ```
    Sources: [docs/INSTALL.md:75-76]()

### TUI Onboarding and Setup Flows

The Terminal User Interface (TUI) includes a progressive setup and repair guide, accessible via `/setup` [crates/tui/src/tui/setup/mod.rs:1-3](). This guide helps users configure essential settings, including language, provider/model, sandbox trust, and the agent's constitution.

The `SetupWizardView` struct manages the state of this setup process, tracking selected steps, locale, and configuration facts [crates/tui/src/tui/setup/mod.rs:160-197]().

#### Setup Steps

The setup wizard guides users through a series of steps, some of which are required for basic functionality.

| ID | Title | Why | Required |
|---|---|---|---|
| `SetupStep::Language` | Language | Set the display language. | Yes |
| `SetupStep::ProviderModel` | Provider and Model | Configure the LLM provider and model. | Yes |
| `SetupStep::TrustSandbox` | Trust and Sandbox | Define workspace trust and sandbox settings. | Yes |
| `SetupStep::Constitution` | Constitution | Set the agent's guiding principles. | Yes |
| `SetupStep::OperateFleet` | Operate Fleet | Configure fleet operation (optional). | No |
| `SetupStep::Hotbar` | Hotbar | Customize hotbar shortcuts (optional). | No |
| `SetupStep::ToolsMcp` | Tools and MCP | Configure tools and MCP integration (optional). | No |
| `SetupStep::RemoteRuntime` | Remote Runtime | Set up remote runtime (optional). | No |
| `SetupStep::Persistence` | Persistence | Configure session persistence (optional). | No |
| `SetupStep::Verification` | Verification | Verify setup (optional). | No |

Sources: [crates/tui/src/tui/setup/mod.rs:96-156]()

#### API Key Configuration in TUI

If no API key is configured, the TUI will prompt the user. Pressing `F3` reveals the provider settings, where a missing key for DeepSeek will be indicated. Users can then enter their key and select a model [docs/INSTALL.md:91-95](). The `has_api_key` function in `crates/tui/src/config.rs` checks for the presence of an API key [crates/tui/src/tui/setup/mod.rs:22]().

#### Onboarding Flow
```mermaid
graph TD
    A[Launch Codewhale] --> B{API Key Configured?};
    B -- No --> C[TUI Setup Wizard: Provider/Model Step];
    C --> D[Enter API Key];
    D --> E[Select Model];
    E --> F[Save Configuration];
    B -- Yes --> G[TUI Main Interface];
    F --> G;
    G --> H[User Enters Task];
    H --> I{Agent Proposes Actions};
    I --> J[User Approves/Rejects];
    J -- Approve --> K[Agent Executes];
    J -- Reject --> H;
    K --> L[Agent Reports Output];
    L --> H;
```
Sources: [docs/INSTALL.md:91-95](), [crates/tui/src/tui/setup/mod.rs:1-197]()

## Contributors

Codewhale is an open-source project with a growing community of contributors [docs/CONTRIBUTORS.md:3](). The `docs/CONTRIBUTORS.md` file maintains a full per-PR contributor record [docs/CONTRIBUTORS.md:4-6](). The `web/lib/release-credits.ts` file provides a snapshot of contributors for the website, synchronized during the release process [web/lib/release-credits.ts:1-9](). The `.github/AUTHOR_MAP` file maps various aliases to GitHub user identities for accurate credit attribution [.github/AUTHOR_MAP:1-11]().

Sources: [docs/CONTRIBUTORS.md:1-20](), [web/lib/release-credits.ts:1-49](), [.github/AUTHOR_MAP:1-105]()

---

# Page: Workspace and Crate Map

# Workspace and Crate Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/agent/Cargo.toml](crates/agent/Cargo.toml)
- [crates/app-server/Cargo.toml](crates/app-server/Cargo.toml)
- [crates/app-server/src/lib.rs](crates/app-server/src/lib.rs)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/config/Cargo.toml](crates/config/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/execpolicy/Cargo.toml](crates/execpolicy/Cargo.toml)
- [crates/hooks/Cargo.toml](crates/hooks/Cargo.toml)
- [crates/hooks/src/lib.rs](crates/hooks/src/lib.rs)
- [crates/hooks/src/lifecycle_outbox.rs](crates/hooks/src/lifecycle_outbox.rs)
- [crates/protocol/src/lib.rs](crates/protocol/src/lib.rs)
- [crates/protocol/tests/parity_protocol.rs](crates/protocol/tests/parity_protocol.rs)
- [crates/state/src/lib.rs](crates/state/src/lib.rs)
- [crates/state/tests/parity_state.rs](crates/state/tests/parity_state.rs)
- [crates/tools/Cargo.toml](crates/tools/Cargo.toml)
- [crates/tui/Cargo.toml](crates/tui/Cargo.toml)
- [crates/tui/src/tools/goal.rs](crates/tui/src/tools/goal.rs)
- [crates/tui/src/utils.rs](crates/tui/src/utils.rs)
- [crates/tui/tests/integration/lifecycle_outbox_exec.rs](crates/tui/tests/integration/lifecycle_outbox_exec.rs)
- [npm/deepseek-tui/package.json](npm/deepseek-tui/package.json)
- [pet/scripts/check-shared.py](pet/scripts/check-shared.py)

</details>



This page details the Cargo workspace layout of the Codewhale project, outlining the purpose of each crate within the `crates/` directory and their interdependencies. Understanding this structure is crucial for navigating the codebase and comprehending how different components interact.

## Workspace Overview

The Codewhale project is organized as a Cargo workspace, defined in `Cargo.toml` [Cargo.toml:1-34](). This allows for shared dependencies, consistent versioning, and simplified build processes across multiple related crates. The workspace includes various application components, libraries, and test utilities.

The `Cargo.toml` [Cargo.toml:2-34]() file lists all member crates, which are primarily located under the `crates/` directory. It also defines workspace-wide settings such as package version, Rust edition, minimum Rust version, license, and repository URL [Cargo.toml:39-48]().

## Crate Map

The following diagram illustrates the high-level dependencies between the main application crates.

```mermaid
graph TD
    cli["crates/cli"] --> tui["crates/tui"]
    cli --> app_server["crates/app-server"]
    cli --> config["crates/config"]
    cli --> lane["crates/lane"]
    cli --> workflow["crates/workflow"]
    cli --> execpolicy["crates/execpolicy"]
    cli --> paths["crates/paths"]
    cli --> release["crates/release"]
    cli --> secrets["crates/secrets"]
    cli --> state["crates/state"]
    cli --> telemetry["crates/telemetry"]
    cli --> build_support["crates/build-support"]

    tui --> agent["crates/agent"]
    tui --> app_server
    tui --> config
    tui --> cloud_facts["crates/cloud-facts"]
    tui --> command_contract["crates/command-contract"]
    tui --> commands["crates/commands"]
    tui --> core["crates/core"]
    tui --> execpolicy
    tui --> hooks["crates/hooks"]
    tui --> lane
    tui --> mcp["crates/mcp"]
    tui --> memory["crates/memory"]
    tui --> models["crates/models"]
    tui --> palette["crates/palette"]
    tui --> paths
    tui --> protocol["crates/protocol"]
    tui --> release
    tui --> runtime["crates/runtime"]
    tui --> secrets
    tui --> sanitize["crates/sanitize"]
    tui --> telemetry
    tui --> tools["crates/tools"]
    tui --> workflow
    tui --> workflow_js["crates/workflow-js"]
    tui --> ratatui_vendor["vendor/codewhale-ratatui"]

    app_server --> agent
    app_server --> config
    app_server --> core
    app_server --> hooks
    app_server --> paths
    app_server --> protocol
    app_server --> release
    app_server --> state

    agent --> config
    agent --> core
    agent --> execpolicy
    agent --> hooks
    agent --> models
    agent --> protocol
    agent --> runtime
    agent --> tools

    core --> config
    core --> hooks
    core --> protocol
    core --> state

    config --> protocol
    config --> execpolicy
    config --> paths
    config --> secrets

    hooks --> paths
    hooks --> protocol
    hooks --> release

    execpolicy --> protocol

    workflow --> protocol
    workflow --> workflow_js

    workflow_js --> protocol

    tools --> protocol
    tools --> config
    tools --> execpolicy
    tools --> models
    tools --> paths
    tools --> runtime

    runtime --> protocol
    runtime --> config
    runtime --> core
    runtime --> hooks
    runtime --> models
    runtime --> state
    runtime --> tools

    memory --> protocol

    mcp --> protocol

    commands --> protocol
    commands --> config
    commands --> core
    commands --> execpolicy
    commands --> hooks
    commands --> models
    commands --> paths
    commands --> runtime
    commands --> secrets
    commands --> state
    commands --> tools
    commands --> workflow

    command_contract --> protocol

    cloud_facts --> protocol

    palette --> protocol

    sanitize --> protocol

    state --> protocol

    telemetry --> protocol

    lane --> protocol

    release --> protocol

    localization["crates/localization"]
    portable_session["tests/portable-session"]
    portable_config["tests/portable-config"]
```
Sources:
- `Cargo.toml` [Cargo.toml:1-34]()
- `crates/cli/Cargo.toml` [crates/cli/Cargo.toml:26-40]()
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:87-113]()
- `crates/app-server/Cargo.toml` [crates/app-server/Cargo.toml:19-26]()
- `crates/agent/Cargo.toml`
- `crates/core/Cargo.toml` [crates/core/Cargo.toml:16-19]()
- `crates/config/Cargo.toml` [crates/config/Cargo.toml:14-23]()
- `crates/hooks/Cargo.toml` [crates/hooks/Cargo.toml:14-19]()
- `crates/execpolicy/Cargo.toml` [crates/execpolicy/Cargo.toml:15-16]()
- `crates/workflow/Cargo.toml`
- `crates/workflow-js/Cargo.toml`
- `crates/tools/Cargo.toml`
- `crates/runtime/Cargo.toml`
- `crates/memory/Cargo.toml`
- `crates/mcp/Cargo.toml`
- `crates/commands/Cargo.toml`
- `crates/command-contract/Cargo.toml`
- `crates/cloud-facts/Cargo.toml`
- `crates/palette/Cargo.toml`
- `crates/sanitize/Cargo.toml`
- `crates/state/Cargo.toml`
- `crates/telemetry/Cargo.toml`
- `crates/lane/Cargo.toml`
- `crates/release/Cargo.toml`

## Crate Details

This section provides a detailed description of each crate in the `crates/` directory.

### `crates/agent`
This crate contains the core agent logic, including the `ModelRegistry` [crates/app-server/src/lib.rs:17]() and the main agent execution loop. It defines how the agent interacts with models, tools, and the runtime environment.
Sources:
- `crates/agent/Cargo.toml`
- `crates/app-server/src/lib.rs` [crates/app-server/src/lib.rs:17]()

### `crates/app-server`
Provides the HTTP application server for Codewhale runtime integrations. It exposes a REST API for controlling the agent, managing threads, and interacting with the runtime. This crate defines the `AppServerOptions` [crates/app-server/src/lib.rs:78-84]() and handles request dispatching.
Sources:
- `crates/app-server/Cargo.toml` [crates/app-server/Cargo.toml:8]()
- `crates/app-server/src/lib.rs` [crates/app-server/src/lib.rs:78-84]()

### `crates/build-support`
Contains utilities and helpers used during the build process, primarily for the `codewhale-cli` binary.
Sources:
- `crates/cli/Cargo.toml` [crates/cli/Cargo.toml:60]()

### `crates/cli`
The command-line interface (CLI) for Codewhale. This is the main executable that users interact with. It dispatches commands to the TUI, app server, or other components. It also handles global allocator selection (e.g., `mimalloc-allocator` or `rusty-alloc`) [crates/cli/Cargo.toml:14-20]().
Sources:
- `crates/cli/Cargo.toml` [crates/cli/Cargo.toml:8]()

### `crates/cloud-facts`
Responsible for gathering and providing facts about the cloud environment, which can be used by the agent for context or decision-making.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:95]()

### `crates/command-contract`
Defines the contract and capabilities for slash commands within Codewhale, ensuring a consistent interface for command registration and execution.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:96]()

### `crates/commands`
Implements the various slash commands available in Codewhale, adhering to the `command-contract`.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:97]()

### `crates/config`
Manages the configuration schema, loading, precedence, and persistence for Codewhale. It handles `config.toml` and `permissions.toml` files and provides the `ConfigStore` [crates/app-server/src/lib.rs:18]() for accessing configuration values.
Sources:
- `crates/config/Cargo.toml` [crates/config/Cargo.toml:8]()
- `crates/app-server/src/lib.rs` [crates/app-server/src/lib.rs:18]()

### `crates/core`
Contains core runtime boundaries and fundamental types used across the Codewhale application. This crate defines the `Runtime` [crates/app-server/src/lib.rs:19]() trait and other essential interfaces.
Sources:
- `crates/core/Cargo.toml` [crates/core/Cargo.toml:8]()
- `crates/app-server/src/lib.rs` [crates/app-server/src/lib.rs:19]()

### `crates/execpolicy`
Defines the execution policy and approval model for Codewhale, governing what actions the agent can take and under what conditions.
Sources:
- `crates/execpolicy/Cargo.toml` [crates/execpolicy/Cargo.toml:8]()

### `crates/hooks`
Provides support for hook dispatch and notifications within Codewhale, allowing for custom actions to be triggered at various points in the agent's lifecycle. It includes `HookDispatcher` and various `HookSink` implementations [crates/app-server/src/lib.rs:20-20]().
Sources:
- `crates/hooks/Cargo.toml` [crates/hooks/Cargo.toml:8]()
- `crates/app-server/src/lib.rs` [crates/app-server/src/lib.rs:20-20]()

### `crates/lane`
Manages different execution lanes or contexts for agent operations.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:101]()

### `crates/localization`
Handles localization and internationalization resources, including locale JSONs.
Sources:
- `Cargo.toml` [Cargo.toml:15]()

### `crates/mcp`
Implements the Multi-Agent Communication Protocol (MCP) client and server components.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:102]()

### `crates/memory`
Manages memory-related aspects, potentially including context management and compaction strategies.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:89]()

### `crates/models`
Defines the data models used throughout Codewhale, such as `ContentBlock` and `Message` [crates/tui/src/utils.rs:11](), for LLM interactions and internal data structures.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:103]()
- `crates/tui/src/utils.rs` [crates/tui/src/utils.rs:11]()

### `crates/palette`
Manages color palettes and styling for the terminal UI.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:104]()

### `crates/paths`
Provides utilities for managing file paths and directory structures used by Codewhale.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:105]()

### `crates/protocol`
Defines the communication protocols and data structures used between different Codewhale components, such as `AppRequest`, `AppResponse`, `EventFrame`, `PromptRequest`, `PromptResponse`, and `ResponseChannel` [crates/app-server/src/lib.rs:21-24]().
Sources:
- `crates/protocol/Cargo.toml`
- `crates/app-server/src/lib.rs` [crates/app-server/src/lib.rs:21-24]()

### `crates/release`
Contains information and utilities related to Codewhale releases, such as versioning.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:107]()

### `crates/runtime`
Provides the core runtime environment and execution context for the agent.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:108]()

### `crates/secrets`
Handles the secure storage and retrieval of secrets, such as API keys.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:109]()

### `crates/sanitize`
Provides utilities for sanitizing input and output, ensuring safety and consistency.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:88]()

### `crates/state`
Manages the persistent state of the Codewhale application, including session data and user preferences. It provides the `StateStore` [crates/app-server/src/lib.rs:25]() for state management.
Sources:
- `crates/state/Cargo.toml`
- `crates/app-server/src/lib.rs` [crates/app-server/src/lib.rs:25]()

### `crates/telemetry`
Handles telemetry data collection and reporting for Codewhale.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:110]()

### `crates/tools`
Defines and implements the various tools that the agent can use to interact with the environment (e.g., file system, shell, web).
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:111]()

### `crates/tui`
The Terminal User Interface (TUI) for Codewhale. This crate is responsible for rendering the interactive terminal experience. It depends on a vendored `codewhale-ratatui` [crates/tui/Cargo.toml:87]() for its UI components.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:8]()

### `crates/workflow`
Manages workflows and automation within Codewhale.
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:112]()

### `crates/workflow-js`
Provides JavaScript runtime capabilities for executing workflows, often integrating with `rquickjs` [crates/tui/Cargo.toml:136]().
Sources:
- `crates/tui/Cargo.toml` [crates/tui/Cargo.toml:113]()

### `tests/portable-session`
A test utility crate for creating and managing portable session data for testing purposes.
Sources:
- `Cargo.toml` [Cargo.toml:32]()

### `tests/portable-config`
A test utility crate for creating and managing portable configuration data for testing purposes.
Sources:
- `Cargo.toml` [Cargo.toml:33]()

## External Dependencies

The `Cargo.lock` file [Cargo.lock:1-7599]() lists all direct and transitive dependencies with their exact versions and checksums, ensuring reproducible builds. The workspace also includes patches for certain crates like `unicode-width` and `crossterm` to address specific rendering and input issues [Cargo.toml:136-144]().

Sources:
- `Cargo.lock` [Cargo.lock:1-7599]()
- `Cargo.toml` [Cargo.toml:136-144]()

---

# Page: Modes, Permissions and Core Concepts

# Modes, Permissions and Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.es-419.md](README.es-419.md)
- [README.id.md](README.id.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.ru.md](README.ru.md)
- [README.uk.md](README.uk.md)
- [README.vi.md](README.vi.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/tui/src/fleet/exact.rs](crates/tui/src/fleet/exact.rs)
- [crates/tui/src/lib.rs](crates/tui/src/lib.rs)
- [crates/tui/src/receipts.rs](crates/tui/src/receipts.rs)
- [crates/tui/src/receipts/tests.rs](crates/tui/src/receipts/tests.rs)
- [crates/tui/src/tools/review.rs](crates/tui/src/tools/review.rs)
- [crates/tui/src/tools/review_hunks.rs](crates/tui/src/tools/review_hunks.rs)
- [crates/tui/src/tools/review_pr.rs](crates/tui/src/tools/review_pr.rs)
- [crates/tui/src/tools/shell.rs](crates/tui/src/tools/shell.rs)
- [crates/tui/src/tools/shell/tests.rs](crates/tui/src/tools/shell/tests.rs)
- [crates/tui/src/tools/subagent/tests/route_replacement.rs](crates/tui/src/tools/subagent/tests/route_replacement.rs)
- [crates/tui/src/tools/tasks.rs](crates/tui/src/tools/tasks.rs)
- [crates/tui/src/tools/workflow/journal.rs](crates/tui/src/tools/workflow/journal.rs)
- [crates/tui/src/tools/workflow/mod.rs](crates/tui/src/tools/workflow/mod.rs)
- [crates/tui/src/tools/workflow/report.rs](crates/tui/src/tools/workflow/report.rs)
- [crates/tui/src/tools/workflow/view.rs](crates/tui/src/tools/workflow/view.rs)
- [crates/tui/src/tools/workflow_plan_approval.rs](crates/tui/src/tools/workflow_plan_approval.rs)
- [crates/workflow-js/src/driver.rs](crates/workflow-js/src/driver.rs)
- [crates/workflow-js/src/error.rs](crates/workflow-js/src/error.rs)
- [crates/workflow-js/src/lib.rs](crates/workflow-js/src/lib.rs)
- [crates/workflow-js/src/testing.rs](crates/workflow-js/src/testing.rs)
- [crates/workflow-js/src/vm.rs](crates/workflow-js/src/vm.rs)
- [crates/workflow-js/tests/vm_tests.rs](crates/workflow-js/tests/vm_tests.rs)
- [docs/AUTOMATIC_WORKFLOWS.md](docs/AUTOMATIC_WORKFLOWS.md)
- [docs/FLEET.md](docs/FLEET.md)
- [docs/FLEET_WORKFLOW_TUTORIAL.md](docs/FLEET_WORKFLOW_TUTORIAL.md)
- [docs/GUIDE.md](docs/GUIDE.md)
- [docs/MODES.md](docs/MODES.md)
- [docs/RECEIPTS.md](docs/RECEIPTS.md)
- [docs/WORKFLOW_AUTHORING.md](docs/WORKFLOW_AUTHORING.md)
- [docs/zh_hans/GUIDE.md](docs/zh_hans/GUIDE.md)
- [docs/zh_hans/MODES.md](docs/zh_hans/MODES.md)

</details>



This page details the core operational concepts within Codewhale, specifically focusing on the different interaction modes (Plan, Work, Operate), the permission postures (Ask, Auto-Review, Full Access), and fundamental concepts like goals, receipts, and trust. Understanding these concepts is crucial for effectively using and extending Codewhale.

## TUI Modes

Codewhale operates in three distinct TUI modes: Plan, Work, and Operate. These modes dictate the agent's behavior and the types of actions it can perform. Users can switch between these modes using the `Tab` key when the composer is empty, or via the `/mode` command [docs/MODES.md:27-35]().

### Plan Mode

**Plan** mode is designed for design-first prompting. In this mode, Codewhale can read and search the repository, perform read-only inspections, and conduct policy-allowed research, including deferred web searches. However, it explicitly refuses file mutations and shell executions [docs/MODES.md:37-38](). This mode is ideal for initial exploration and strategizing without the risk of unintended changes. If a Plan turn results in a non-empty response, the TUI will prompt the user on how to proceed: either switch to Work mode (with Ask or Auto-Review permissions) or continue planning [docs/MODES.md:38-39]().

### Work Mode

**Work** mode (internally referred to as `agent`) is the standard mode for multi-step execution. In this mode, Codewhale can edit files and run commands. The toolbox available in Work mode includes `read`, `write`, `edit`, `file_search`, `bash`, `agent`, `workflow`, `todo_write`, `load_skill`, `create_goal`, `get_goal`, `update_goal`, and `task_shell_wait` [docs/MODES.md:40-43](). All actions in Work mode are subject to approval, sandboxing, repository law, and managed policies [docs/MODES.md:43]().

### Operate Mode

**Operate** mode is an "ultra" mode that shares the same tools and authority as Work mode. The key difference lies in its approach to task execution. In Operate mode, each substantive request is treated as a goal (`create_goal`), the plan remains visible (`todo_write`), multi-part work is managed through `workflow` and parallel `agent` workers, and non-trivial changes undergo independent review before completion [docs/MODES.md:44-46](). Long-running commands continue in the background, and recurring tasks can be offered as `automation` after approval [docs/MODES.md:46-47](). Operate mode continues until the goal is verified, blocked by user input, or paused [docs/MODES.md:47]().

Operate mode primarily changes scheduling emphasis rather than authority. It does not introduce mode-specific tool denials or bypass existing approval, sandbox, shell, ask-rule, repository-law, or managed-policy boundaries [docs/MODES.md:56-58]().

### Tool Availability by Mode

The following table summarizes tool availability across different modes:

| Tool family | Plan | Work | Operate |
|:---|:---:|:---:|:---:|
| `read` and policy-allowed deferred research tools | yes | yes | yes |
| `write` and `edit` | visible names; execution denied | approval- and policy-gated | same as Work |
| `bash` | visible name; execution denied | approval- and policy-gated | same as Work; delegation is preferred when parallelism or isolation helps |
| `agent` | yes, subject to child-depth authority | yes, subject to child-depth authority | yes, subject to child-depth authority |
| Deferred native, MCP, and plugin tools | discoverable through `tool_search` when policy permits | same | same |
| Paid or external-service tools | follows permission posture | follows permission posture | follows permission posture |
| Access outside the workspace root | explicit trusted paths only | only through trusted paths or trust mode | same trusted-path/trust policy as Work; fleet profiles never widen it |

Sources: [docs/MODES.md:45-55]()

## Permission Postures

Permission postures define how aggressively Codewhale asks for user approval before executing tools. Users can cycle through these postures using `Shift+Tab` [docs/MODES.md:30](). Any change in effective permission is recorded in the transcript [docs/MODES.md:31-32]().

### Ask Permission

**Ask** is the default permission posture for a fresh installation [README.md:96](). In this mode, Codewhale applies file edits in the repository without asking but prompts the user before executing any shell commands that are not read-only [README.md:101]().

### Auto-Review Permission

**Auto-Review** allows rules and a reviewer model to approve routine calls automatically. High-risk calls are refused, and the user can switch to Ask mode to approve them manually [README.md:101-102](). This mode is useful for streamlining workflows where many actions are predictable and low-risk.

### Full Access Permission

**Full Access** is the most permissive posture. In this mode, Codewhale never asks for approval and disables its internal sandbox [README.md:102](). However, repository rules and managed policies still apply [README.md:102](). This mode is typically used for scripts and CI/CD environments where explicit `--auto` is passed [README.md:85-86](). Even in Full Access, `--sandbox workspace-write` can be used to maintain shell sandbox and file-tool workspace restrictions [README.md:88-89]().

## Core Concepts

### Goals

A **goal** represents a durable objective that Codewhale pursues across multiple turns. The `/goal` command allows users to set a session objective, optionally with a token budget [docs/MODES.md:104](). In Operate mode, each substantive request automatically becomes a goal (`create_goal`) [docs/MODES.md:44](). Goals can be managed and updated using `get_goal` and `update_goal` tools [docs/MODES.md:42]().

### Receipts

**Receipts** provide an audit trail of Codewhale's actions. The `/receipts` command (or `codewhale receipts --last` after exiting) lists modified files, executed commands, web and MCP calls, launched agents, approvals, approvers, and failures [README.md:135-136](). Receipts are crucial for understanding what Codewhale has done and for debugging issues.

The `crates/tui/src/receipts.rs` module is responsible for generating and managing these receipts. For example, review receipts have a schema version [crates/tui/src/tools/review.rs:29](), and workflow execution results are journaled in `.codewhale/workflow-runs.jsonl` [crates/tui/src/tools/workflow/mod.rs:66]().

### Trust

**Trust** in Codewhale refers to the level of access and permissions granted to the agent, particularly concerning actions outside the immediate workspace or sensitive operations. For instance, `/undo` in older versions required `/trust on` to revert file changes [README.md:78-79](). Similarly, `/restore` to roll back the entire workspace to an earlier snapshot requires `/trust on` or Full Access [README.md:137-138](). Trust is a critical security mechanism that prevents unintended modifications to the system or codebase.

### Workflow

A **workflow** defines named steps that coordinate sub-agents, including dependencies and results, and can be used in any TUI mode [docs/MODES.md:9-10](). Workflows add ordering, result handoffs, gates, and a progress view to multi-agent operations [docs/MODES.md:17-18](). The active mode and permission posture still govern what each step within a workflow can execute [docs/MODES.md:18-19](). The `crates/tui/src/tools/workflow/mod.rs` module provides the TUI driver for running workflows, turning `task(...)` calls into `SubAgentManager` spawns [crates/tui/src/tools/workflow/mod.rs:1-4]().

### Fleet

An **agent fleet** is a local-first roster and member-selection layer for durable multi-worker runs [docs/FLEET.md:5-6](). It does not execute or authorize work directly but resolves which members should participate. The delegated coordinator then launches a headless `codewhale exec` run, and the Runtime tracks it durably [docs/FLEET.md:7-8](). Fleet members have stable identities across retries, sleep/restart, remote execution, and audit trails [docs/FLEET.md:40-42](). The `crates/tui/src/fleet/exact.rs` module likely handles the exact resolution and management of fleet members.

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language concepts like "Modes" and "Permissions" map to specific code entities and commands within Codewhale.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Modes["Modes (Plan, Work, Operate)"]
        NL_Permissions["Permissions (Ask, Auto-Review, Full Access)"]
        NL_Goals["Goals"]
        NL_Receipts["Receipts"]
        NL_Trust["Trust"]
        NL_Workflow["Workflow"]
        NL_Fleet["Fleet"]
    end

    subgraph "Code Entity Space"
        CE_TUI_Modes["crates/tui/src/tui/app.rs::ScreenMode"]
        CE_RuntimeOptions["crates/tui/src/runtime_options.rs::RuntimeOptions"]
        CE_ShellPolicy["crates/tui/src/worker_profile.rs::ShellPolicy"]
        CE_ApprovalReq["crates/tui/src/tools/spec.rs::ApprovalRequirement"]
        CE_GoalLoop["codewhale_runtime::goal_loop"]
        CE_ReceiptsMod["crates/tui/src/receipts.rs"]
        CE_TrustConfig["crates/tui/src/workspace_trust.rs"]
        CE_WorkflowTool["crates/tui/src/tools/workflow/mod.rs::WorkflowTool"]
        CE_FleetManager["crates/tui/src/fleet/exact.rs"]
    end

    NL_Modes --> CE_TUI_Modes
    NL_Modes --> CE_RuntimeOptions
    NL_Permissions --> CE_RuntimeOptions
    NL_Permissions --> CE_ShellPolicy
    NL_Permissions --> CE_ApprovalReq
    NL_Goals --> CE_GoalLoop
    NL_Goals --> CE_WorkflowTool
    NL_Receipts --> CE_ReceiptsMod
    NL_Trust --> CE_TrustConfig
    NL_Workflow --> CE_WorkflowTool
    NL_Fleet --> CE_FleetManager

    style NL_Modes fill:#fff,stroke:#333,stroke-width:2px
    style NL_Permissions fill:#fff,stroke:#333,stroke-width:2px
    style NL_Goals fill:#fff,stroke:#333,stroke-width:2px
    style NL_Receipts fill:#fff,stroke:#333,stroke-width:2px
    style NL_Trust fill:#fff,stroke:#333,stroke-width:2px
    style NL_Workflow fill:#fff,stroke:#333,stroke-width:2px
    style NL_Fleet fill:#fff,stroke:#333,stroke-width:2px

    style CE_TUI_Modes fill:#f9f,stroke:#333,stroke-width:2px
    style CE_RuntimeOptions fill:#f9f,stroke:#333,stroke-width:2px
    style CE_ShellPolicy fill:#f9f,stroke:#333,stroke-width:2px
    style CE_ApprovalReq fill:#f9f,stroke:#333,stroke-width:2px
    style CE_GoalLoop fill:#f9f,stroke:#333,stroke-width:2px
    style CE_ReceiptsMod fill:#f9f,stroke:#333,stroke-width:2px
    style CE_TrustConfig fill:#f9f,stroke:#333,stroke-width:2px
    style CE_WorkflowTool fill:#f9f,stroke:#333,stroke-width:2px
    style CE_FleetManager fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Natural Language Concepts to Code Entities Mapping
Sources: [docs/MODES.md:27-35](), [docs/MODES.md:37-47](), [README.md:96](), [README.md:101-102](), [README.md:85-89](), [docs/MODES.md:104](), [docs/MODES.md:44](), [docs/MODES.md:42](), [README.md:135-136](), [crates/tui/src/tools/review.rs:29](), [crates/tui/src/tools/workflow/mod.rs:66](), [README.md:78-79](), [README.md:137-138](), [docs/MODES.md:9-10](), [docs/MODES.md:17-19](), [crates/tui/src/tools/workflow/mod.rs:1-4](), [docs/FLEET.md:5-8](), [docs/FLEET.md:40-42]()

### Operational Flow of Modes and Permissions

The following diagram illustrates the typical operational flow involving modes and permissions within Codewhale.

```mermaid
graph TD
    UserRequest[("User Input/Task")] --> ModeSelection{{"Mode Selection (Tab / /mode)"}}
    ModeSelection --> PlanMode[Plan Mode]
    ModeSelection --> WorkMode[Work Mode]
    ModeSelection --> OperateMode[Operate Mode]

    PlanMode --> ReadOnlyActions[Read-Only Actions (e.g., read, file_search)]
    PlanMode --> DeniedWriteActions[Denied: write, edit, bash]
    ReadOnlyActions --> UserReview[User Review/Feedback]
    DeniedWriteActions --> UserPromptForWork[Prompt: Switch to Work/Operate?]

    WorkMode --> PermissionSelection{{"Permission Selection (Shift+Tab)"}}
    OperateMode --> PermissionSelection

    PermissionSelection --> AskPermission[Ask Permission]
    PermissionSelection --> AutoReviewPermission[Auto-Review Permission]
    PermissionSelection --> FullAccessPermission[Full Access Permission]

    AskPermission --> ApprovalPrompt[Approval Prompt for non-read-only shell/file writes]
    ApprovalPrompt -- "y" --> ExecuteAction[Execute Action]
    ApprovalPrompt -- "a" --> AllowSimilarActions[Allow similar actions for session]
    ApprovalPrompt -- "n" --> RefuseAction[Refuse Action]

    AutoReviewPermission --> PolicyEngine[Policy Engine & Reviewer Model]
    PolicyEngine -- "Routine Calls" --> ExecuteAction
    PolicyEngine -- "High-Risk Calls" --> RefuseAction
    PolicyEngine -- "High-Risk Calls" --> UserPromptForAsk[Prompt: Switch to Ask to approve?]

    FullAccessPermission --> ExecuteAction
    FullAccessPermission --> SandboxDisabled[Codewhale Sandbox Disabled]
    FullAccessPermission --> RepoPolicyStillApplies[Repository Rules & Managed Policy Still Apply]

    ExecuteAction --> GenerateReceipts[Generate Receipts (crates/tui/src/receipts.rs)]
    ExecuteAction --> UpdateGoals[Update Goals (codewhale_runtime::goal_loop)]
    ExecuteAction --> WorkflowExecution[Workflow Execution (crates/tui/src/tools/workflow/mod.rs)]
    ExecuteAction --> FleetCoordination[Fleet Coordination (crates/tui/src/fleet/exact.rs)]

    GenerateReceipts --> AuditTrail[Audit Trail]
    UpdateGoals --> TaskProgress[Task Progress]
    WorkflowExecution --> SubAgentSpawns[Sub-Agent Spawns]
    FleetCoordination --> DurableRuns[Durable Multi-Worker Runs]

    style UserRequest fill:#fff,stroke:#333,stroke-width:2px
    style ModeSelection fill:#fff,stroke:#333,stroke-width:2px
    style PlanMode fill:#fff,stroke:#333,stroke-width:2px
    style WorkMode fill:#fff,stroke:#333,stroke-width:2px
    style OperateMode fill:#fff,stroke:#333,stroke-width:2px
    style ReadOnlyActions fill:#fff,stroke:#333,stroke-width:2px
    style DeniedWriteActions fill:#fff,stroke:#333,stroke-width:2px
    style UserReview fill:#fff,stroke:#333,stroke-width:2px
    style UserPromptForWork fill:#fff,stroke:#333,stroke-width:2px
    style PermissionSelection fill:#fff,stroke:#333,stroke-width:2px
    style AskPermission fill:#fff,stroke:#333,stroke-width:2px
    style AutoReviewPermission fill:#fff,stroke:#333,stroke-width:2px
    style FullAccessPermission fill:#fff,stroke:#333,stroke-width:2px
    style ApprovalPrompt fill:#fff,stroke:#333,stroke-width:2px
    style ExecuteAction fill:#fff,stroke:#333,stroke-width:2px
    style AllowSimilarActions fill:#fff,stroke:#333,stroke-width:2px
    style RefuseAction fill:#fff,stroke:#333,stroke-width:2px
    style PolicyEngine fill:#fff,stroke:#333,stroke-width:2px
    style UserPromptForAsk fill:#fff,stroke:#333,stroke-width:2px
    style SandboxDisabled fill:#fff,stroke:#333,stroke-width:2px
    style RepoPolicyStillApplies fill:#fff,stroke:#333,stroke-width:2px
    style GenerateReceipts fill:#fff,stroke:#333,stroke-width:2px
    style UpdateGoals fill:#fff,stroke:#333,stroke-width:2px
    style WorkflowExecution fill:#fff,stroke:#333,stroke-width:2px
    style FleetCoordination fill:#fff,stroke:#333,stroke-width:2px
    style AuditTrail fill:#fff,stroke:#333,stroke-width:2px
    style TaskProgress fill:#fff,stroke:#333,stroke-width:2px
    style SubAgentSpawns fill:#fff,stroke:#333,stroke-width:2px
    style DurableRuns fill:#fff,stroke:#333,stroke-width:2px
```
Title: Operational Flow of Modes and Permissions
Sources: [docs/MODES.md:27-35](), [docs/MODES.md:37-39](), [docs/MODES.md:40-43](), [docs/MODES.md:44-47](), [docs/MODES.md:56-58](), [README.md:101](), [README.md:78-79](), [README.md:101-102](), [README.md:102](), [README.md:88-89](), [README.md:135-136](), [docs/MODES.md:104](), [docs/MODES.md:44](), [docs/MODES.md:42](), [docs/MODES.md:9-10](), [docs/MODES.md:17-19](), [docs/FLEET.md:5-8]()

---

# Page: CLI and Entrypoints

# CLI and Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/provider.rs](crates/config/src/provider.rs)
- [crates/config/src/provider_defaults.rs](crates/config/src/provider_defaults.rs)
- [crates/config/src/provider_kind.rs](crates/config/src/provider_kind.rs)
- [crates/config/src/tests.rs](crates/config/src/tests.rs)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/config/models.rs](crates/tui/src/config/models.rs)
- [crates/tui/src/config/tests.rs](crates/tui/src/config/tests.rs)
- [crates/tui/src/config_persistence.rs](crates/tui/src/config_persistence.rs)
- [crates/tui/src/lib.rs](crates/tui/src/lib.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/receipts.rs](crates/tui/src/receipts.rs)
- [crates/tui/src/receipts/tests.rs](crates/tui/src/receipts/tests.rs)
- [crates/tui/src/tools/review.rs](crates/tui/src/tools/review.rs)
- [crates/tui/src/tools/review_hunks.rs](crates/tui/src/tools/review_hunks.rs)
- [crates/tui/src/tools/review_pr.rs](crates/tui/src/tools/review_pr.rs)
- [crates/tui/src/tools/shell.rs](crates/tui/src/tools/shell.rs)
- [crates/tui/src/tools/shell/tests.rs](crates/tui/src/tools/shell/tests.rs)
- [crates/tui/src/tools/tasks.rs](crates/tui/src/tools/tasks.rs)
- [crates/tui/src/tui/model_picker.rs](crates/tui/src/tui/model_picker.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [docs/RECEIPTS.md](docs/RECEIPTS.md)

</details>



This page provides a high-level overview of the `codewhale` binary, its command-line interface (CLI), and various non-interactive entry points into the Codewhale system. It serves as a parent page, linking to child pages for detailed explanations of each topic.

## Codewhale Binary and Command Surface

The `codewhale` binary is the primary interface for interacting with Codewhale. It offers a rich set of subcommands for various operations, from interactive coding sessions to configuration management and headless execution. The CLI is built using `clap` [crates/cli/src/lib.rs:84-90]().

### CLI Structure

The main `Cli` struct [crates/cli/src/lib.rs:91-177]() defines the top-level options and subcommands. Global options like `--provider`, `--model`, `--api-key`, and `--base-url` allow for runtime overrides of configuration settings [crates/cli/src/lib.rs:98-139]().

The `codewhale` command can be invoked with a direct prompt for an interactive session, or with a subcommand to perform specific tasks.

```mermaid
graph TD
    A[codewhale] --> B{Global Options};
    A --> C{Prompt (Interactive)};
    A --> D{Subcommands};

    B --> B1[--provider];
    B --> B2[--model];
    B --> B3[--api-key];
    B --> B4[--base-url];
    B --> B5[--telemetry];
    B --> B6[--approval-policy];
    B --> B7[--sandbox-mode];
    B --> B8[--continue / --resume];
    B --> B9[--set KEY=VALUE];

    D --> D1[exec];
    D --> D2[doctor];
    D --> D3[review];
    D --> D4[sessions];
    D --> D5[auth];
    D --> D6[config];
    D --> D7[providers];
    D --> D8[skills];
    D --> D9[plugins];
    D --> D10[update];
    D --> D11[completions];
    D --> D12[web];
    D --> D13[eval];
    D --> D14[version];
```
**Diagram: Codewhale CLI Structure**

Sources:
- [crates/cli/src/lib.rs:84-177]()

For a detailed breakdown of each subcommand and its options, see [Command Surface and Dispatch](#2.1).

## Non-Interactive Entrypoints and Agent Protocols

Beyond the interactive terminal UI, Codewhale provides several non-interactive surfaces for automation, integration with other tools, and headless execution. These entry points are crucial for scenarios where a human operator is not directly interacting with the TUI.

### Headless Execution

The `codewhale exec` subcommand is designed for non-interactive runs, allowing Codewhale to execute tasks and return results without launching the full TUI [crates/cli/src/lib.rs:167](). This is particularly useful for scripting, CI/CD pipelines, or automated workflows.

### Agent Communication Protocols (ACP and MCP)

Codewhale utilizes specific protocols for agent communication, enabling integrations with external systems like IDEs.

*   **ACP (Agent Communication Protocol)**: This protocol facilitates communication between Codewhale and external clients, often over standard I/O. It allows for programmatic control and data exchange with a running Codewhale instance.
*   **MCP (Multi-Agent Communication Protocol)**: MCP enables more complex interactions, particularly for multi-agent orchestration and integration with external services or extension hosts. It supports server modes for persistent connections and richer data exchange.

These protocols are fundamental for building editor extensions (e.g., VS Code) and other automated tools that leverage Codewhale's capabilities.

For a detailed discussion on headless execution, ACP, MCP, and editor integrations, see [Headless Exec and Agent Protocols](#2.2).

Sources:
- [crates/cli/src/lib.rs:167]()
- [crates/tui/src/acp_server.rs]()
- [crates/tui/src/mcp.rs]()
- [crates/tui/src/mcp_server.rs]()

---

# Page: Command Surface and Dispatch

# Command Surface and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ohos.yml](.github/workflows/ohos.yml)
- [crates/cli/src/cloud.rs](crates/cli/src/cloud.rs)
- [crates/cli/src/cloud/tests.rs](crates/cli/src/cloud/tests.rs)
- [crates/cli/src/cloud/work.rs](crates/cli/src/cloud/work.rs)
- [crates/cli/src/dispatch.rs](crates/cli/src/dispatch.rs)
- [crates/cli/src/hashing.rs](crates/cli/src/hashing.rs)
- [crates/cli/src/update.rs](crates/cli/src/update.rs)
- [crates/release/Cargo.toml](crates/release/Cargo.toml)
- [crates/release/src/install.rs](crates/release/src/install.rs)
- [crates/release/src/launch.rs](crates/release/src/launch.rs)
- [crates/release/src/lib.rs](crates/release/src/lib.rs)
- [crates/secrets/src/account.rs](crates/secrets/src/account.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/tests/parity_tools.rs](crates/tools/tests/parity_tools.rs)
- [crates/tui/src/commands/groups/utility/update.rs](crates/tui/src/commands/groups/utility/update.rs)
- [crates/tui/src/lib.rs](crates/tui/src/lib.rs)
- [crates/tui/src/receipts.rs](crates/tui/src/receipts.rs)
- [crates/tui/src/receipts/tests.rs](crates/tui/src/receipts/tests.rs)
- [crates/tui/src/tools/review.rs](crates/tui/src/tools/review.rs)
- [crates/tui/src/tools/review_hunks.rs](crates/tui/src/tools/review_hunks.rs)
- [crates/tui/src/tools/review_pr.rs](crates/tui/src/tools/review_pr.rs)
- [crates/tui/src/tools/shell.rs](crates/tui/src/tools/shell.rs)
- [crates/tui/src/tools/shell/tests.rs](crates/tui/src/tools/shell/tests.rs)
- [crates/tui/src/tools/tasks.rs](crates/tui/src/tools/tasks.rs)
- [crates/workflow-js/Cargo.toml](crates/workflow-js/Cargo.toml)
- [docs/HarmonyOS.md](docs/HarmonyOS.md)
- [docs/RECEIPTS.md](docs/RECEIPTS.md)
- [scripts/ohos-env.ps1](scripts/ohos-env.ps1)
- [scripts/ohos-env.sh](scripts/ohos-env.sh)
- [scripts/ohos/ohos-clang.cmd](scripts/ohos/ohos-clang.cmd)
- [scripts/release/check-ohos-deps.sh](scripts/release/check-ohos-deps.sh)

</details>



## Purpose and scope

This page describes the command-line entry surface visible in the supplied source excerpts: the `Cli` parser in the TUI library, its flattened `RuntimeOptions`, and the self-update workflow. The excerpts do not include the implementation of `crates/cli/src/dispatch.rs` or the definitions and handlers for `exec`, `doctor`, `review`, `sessions`, `auth`, and `config`; this page therefore does not infer their internal dispatch behavior. [crates/tui/src/lib.rs:205-225]()

Sources: [crates/tui/src/lib.rs:205-225]()

## Command surface at a glance

The shown `Cli` type uses Clap’s derive-based parser. It declares an optional subcommand, flattens `RuntimeOptions` into the top-level argument surface, and defines prompt and session-selection flags. The parser is named `codewhale` and uses `CODEWHALE_BUILD_VERSION` for its version string. [crates/tui/src/lib.rs:210-225]()

| Surface element | Implementation visible in the excerpt | Effect |
|---|---|---|
| Binary/parser identity | `#[command(name = "codewhale", bin_name = "codewhale", version = ...)]` | Sets the CLI name and build version displayed by Clap. [crates/tui/src/lib.rs:210-212]() |
| Subcommand slot | `command: Option<Commands>` | The top-level command field may be absent; the excerpt does not show the `Commands` variants or their handlers. [crates/tui/src/lib.rs:212-215]() |
| Shared runtime arguments | `#[command(flatten)] options: RuntimeOptions` | Adds `RuntimeOptions` arguments to the same parser. Its fields are not shown here. [crates/tui/src/lib.rs:205-216]() |
| Initial prompt | `prompt: Vec<String>` with `-p` / `--prompt` | Accepts one or more values for the initial interactive-TUI prompt. [crates/tui/src/lib.rs:217-220]() |
| Session resume | `resume: Option<String>` with `-r` / `--resume` | Selects a previous session by ID or prefix; conflicts with `continue_session`. [crates/tui/src/lib.rs:221-223]() |
| Continue latest | `continue_session: bool` with `-c` / `--continue` | Requests the most recent session in the workspace; conflicts with `resume`. [crates/tui/src/lib.rs:223-225]() |

Sources: [crates/tui/src/lib.rs:205-225]()

## Parser and dispatch boundary

The code marks the TUI library’s `Cli` parser as a decoder for delegated Engine commands and command-specific interactive flags, while stating that the canonical executable owns process arguments. This establishes a boundary between the executable’s argument ownership and the parser shown in the TUI library; the excerpt does not show the executable’s dispatch call site or the parser’s downstream handler selection. [crates/tui/src/lib.rs:208-216]()

**Diagram: Argument ownership and visible parser boundary**

```mermaid
flowchart LR
    User["User command line"] --> Canonical["Canonical executable"]
    Canonical --> TuiParser["Cli parser in crates/tui/src/lib.rs"]
    TuiParser --> Subcommand["Option<Commands>"]
    TuiParser --> Runtime["RuntimeOptions"]
    TuiParser --> Prompt["prompt"]
    TuiParser --> Session["resume or continue_session"]
```

Sources: [crates/tui/src/lib.rs:208-225]()

`RuntimeOptions` is declared in the private `runtime_options` module and re-exported from the TUI library. The shown `Cli` embeds it using Clap’s `flatten` attribute. The excerpt does not show the options’ fields, defaults, parsing constraints, or how those options are consumed after parsing. [crates/tui/src/lib.rs:205-216]()

Sources: [crates/tui/src/lib.rs:205-216]()

## Command names and implementation coverage

The available source excerpts do not provide enough implementation detail to document the requested `exec`, `doctor`, `review`, `sessions`, `auth`, and `config` dispatch paths. In particular, they do not show the `Commands` enum definition, the `RuntimeOptions` structure, or the corresponding command-handler call sites. A command-by-command behavior description would therefore require evidence beyond the excerpts supplied. [crates/tui/src/lib.rs:208-216]()

The supplied cloud-command excerpt documents a distinct `account` command family, not the provider-facing `auth` surface. Its comments explicitly distinguish Codewhale account credentials from local runtime provider-facing `login` and `auth`; it defines account operations including login, status, logout, provider keys, computers, projects, GitHub, agents, API keys, and account inspection or settings transfer. [crates/cli/src/cloud.rs:1-6](), [crates/cli/src/cloud.rs:44-85]()

**Diagram: Natural-language command concepts mapped to visible code entities**

```mermaid
flowchart LR
    InteractivePrompt["Initial interactive prompt"] --> PromptField["Cli.prompt"]
    ResumeSession["Resume a prior session"] --> ResumeField["Cli.resume"]
    ContinueLatest["Continue latest workspace session"] --> ContinueField["Cli.continue_session"]
    SharedRuntimeFlags["Shared runtime arguments"] --> RuntimeOptions["RuntimeOptions"]
    NamedSubcommand["Named command"] --> Commands["Option<Commands>"]
    AccountManagement["Codewhale account operations"] --> CloudArgs["CloudArgs"]
    AccountManagement --> CloudCommand["CloudCommand"]
```

Sources: [crates/tui/src/lib.rs:205-225](), [crates/cli/src/cloud.rs:44-85]()

## Self-update flow

The update module describes `codewhale update` as a self-update workflow: it fetches the latest release, downloads the platform-appropriate binary, verifies its SHA-256 checksum, and atomically replaces the currently running binary. The visible `run_update` entry point accepts a beta-channel flag, a check-only flag, and an optional proxy argument. [crates/cli/src/update.rs:1-6](), [crates/cli/src/update.rs:50-54]()

At the start of `run_update`, the implementation obtains executable identity and path, detects the install method, checks whether the location is protected, identifies a legacy binary, verifies the release target, builds an update plan, derives the release channel from the beta flag, and validates/builds an optional proxy. [crates/cli/src/update.rs:53-67]()

| Update stage | Visible behavior |
|---|---|
| Establish local update context | Resolve the running executable, install method, protected-location and legacy-binary status, supported target, and update plan. [crates/cli/src/update.rs:53-63]() |
| Select channel and proxy | Convert the `beta` flag into a release channel and validate an optional proxy argument. [crates/cli/src/update.rs:61-67]() |
| Handle managed/protected installs | Print warnings for managed or protected locations; installation is refused when an actual update is requested in those cases. [crates/cli/src/update.rs:76-90]() |
| Check-only path | Fetch release metadata, report the latest tag, compare versions, and print update instructions or an up-to-date/newer-build result; then return without entering the download path. [crates/cli/src/update.rs:92-126]() |
| Install path metadata check | Fetch release metadata and return early if no update is needed; a newer local build is not downgraded. [crates/cli/src/update.rs:128-150]() |
| Target validation and download planning | Validate target paths before downloads, then resolve a download plan with the release, asset stem, proxy, and compiled-host requirement. [crates/cli/src/update.rs:152-164]() |

**Diagram: `run_update` control flow**

```mermaid
flowchart TD
    Start["run_update(beta, check_only, proxy_arg)"] --> Identity["update_executable_identity"]
    Identity --> Install["InstallMethod::detect"]
    Install --> Location["protected_update_path and legacy_binary"]
    Location --> Target["ensure_supported_release_target"]
    Target --> Plan["update_plan_for_exe"]
    Plan --> Channel["ReleaseChannel::from_beta_flag"]
    Channel --> Proxy["validate_and_build_proxy"]
    Proxy --> Guards["Managed-install and protected-location checks"]
    Guards --> CheckOnly{"check_only?"}
    CheckOnly -->|"yes"| FetchCheck["fetch_latest_release"]
    FetchCheck --> CompareCheck["update_is_needed and version reporting"]
    CompareCheck --> Done["return Ok"]
    CheckOnly -->|"no"| FetchInstall["fetch_latest_release"]
    FetchInstall --> Needed{"update_is_needed?"}
    Needed -->|"no"| Done
    Needed -->|"yes"| Validate["validate_update_target for each target"]
    Validate --> Download["resolve_download_plan"]
```

Sources: [crates/cli/src/update.rs:50-67](), [crates/cli/src/update.rs:76-126](), [crates/cli/src/update.rs:128-164]()

The release library supplies release-query primitives used by the updater. `ReleaseChannel` distinguishes stable and beta releases; `resolve_release_query` first checks for a configured release base URL and otherwise selects the GitHub latest-release endpoint for stable or release-list endpoint for beta. [crates/release/src/lib.rs:103-152]()

The updater defines bounded network operations: up to three HTTP attempts, a five-minute asset-download timeout, and a ten-second checksum-manifest probe timeout. The module documentation states that the checksum is verified before the running binary is atomically replaced; the supplied excerpt does not show the later implementation steps that perform those operations. [crates/cli/src/update.rs:37-46](), [crates/cli/src/update.rs:1-6]()

**Diagram: Release-query selection used by the update surface**

```mermaid
flowchart LR
    UpdateFlags["run_update beta flag"] --> Channel["ReleaseChannel::from_beta_flag"]
    Channel --> Resolve["resolve_release_query"]
    Environment["Release base URL or mirror environment"] --> Resolve
    Resolve --> Mirror["ReleaseQuery::Mirror"]
    Resolve --> Stable["ReleaseQuery::GitHubLatest"]
    Resolve --> Beta["ReleaseQuery::GitHubReleaseList"]
```

Sources: [crates/cli/src/update.rs:61-67](), [crates/release/src/lib.rs:103-152]()

## Implementation boundaries and related surfaces

The shown parser declares prompt and session-selection arguments as part of the top-level `Cli`, but the excerpts do not show how those values are passed to the TUI or how the optional `Commands` value is dispatched. Similarly, `RuntimeOptions` is visible only as a re-exported type and flattened parser field. [crates/tui/src/lib.rs:205-225]()

The update command is a separate implementation surface in `crates/cli/src/update.rs`; its documented responsibilities include release lookup, platform asset selection, checksum verification, and binary replacement. Release-channel resolution and release-source configuration are implemented in `crates/release/src/lib.rs`. [crates/cli/src/update.rs:1-6](), [crates/release/src/lib.rs:103-165]()

Sources: [crates/tui/src/lib.rs:205-225](), [crates/cli/src/update.rs:1-6](), [crates/release/src/lib.rs:103-165]()

---

# Page: Headless Exec and Agent Protocols

# Headless Exec and Agent Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/tests/mcp_server_proxy.rs](crates/cli/tests/mcp_server_proxy.rs)
- [crates/mcp/src/lib.rs](crates/mcp/src/lib.rs)
- [crates/tui/src/acp_server.rs](crates/tui/src/acp_server.rs)
- [crates/tui/src/exec_agent.rs](crates/tui/src/exec_agent.rs)
- [crates/tui/src/extension_host/native_mcp/tests.rs](crates/tui/src/extension_host/native_mcp/tests.rs)
- [crates/tui/src/mcp.rs](crates/tui/src/mcp.rs)
- [crates/tui/src/mcp/external_import.rs](crates/tui/src/mcp/external_import.rs)
- [crates/tui/src/mcp/http.rs](crates/tui/src/mcp/http.rs)
- [crates/tui/src/mcp/http_client.rs](crates/tui/src/mcp/http_client.rs)
- [crates/tui/src/mcp/oauth.rs](crates/tui/src/mcp/oauth.rs)
- [crates/tui/src/mcp/process_broker.rs](crates/tui/src/mcp/process_broker.rs)
- [crates/tui/src/mcp/sse.rs](crates/tui/src/mcp/sse.rs)
- [crates/tui/src/mcp/stdio.rs](crates/tui/src/mcp/stdio.rs)
- [crates/tui/src/mcp/streamable_http.rs](crates/tui/src/mcp/streamable_http.rs)
- [crates/tui/src/mcp/tests.rs](crates/tui/src/mcp/tests.rs)
- [crates/tui/src/mcp/wire.rs](crates/tui/src/mcp/wire.rs)
- [crates/tui/src/mcp_server.rs](crates/tui/src/mcp_server.rs)
- [crates/tui/src/tui/display_refresh.rs](crates/tui/src/tui/display_refresh.rs)
- [docs/MCP.md](docs/MCP.md)
- [docs/zh_hans/MCP.md](docs/zh_hans/MCP.md)

</details>



This page details the non-interactive execution capabilities of Codewhale, focusing on the `exec_agent` for headless runs, the Agent Control Protocol (ACP) server over standard I/O (stdio), the Model Context Protocol (MCP) server mode, and how these facilitate editor integrations like the VS Code extension. These protocols enable Codewhale to operate as a backend agent, processing requests and providing responses without a graphical user interface.

## Headless `exec_agent` Non-Interactive Runs

The `exec_agent` provides a non-interactive pipeline for executing Codewhale's agent engine. This is crucial for scenarios where Codewhale needs to run as a background process, such as in CI/CD pipelines, automated scripts, or editor integrations. The `run_exec_agent` pipeline handles resolving CLI routes, configuring the engine, spawning it, and streaming its output to completion [crates/tui/src/exec_agent.rs:1-4]().

A key aspect of headless execution is managing the agent's "turns" or steps. The `exec_max_steps` function resolves the maximum number of model steps for a headless `exec` run [crates/tui/src/exec_agent.rs:17-18](). For runs without specific `--max-turns` specified, a default of `ONE_SHOT_DEFAULT_MAX_STEPS` (currently 8) is used to prevent models from getting stuck in output-limit continuations [crates/tui/src/exec_agent.rs:21-26]().

Headless `exec` runs also have a default set of disallowed tools. Specifically, `request_user_input` is always disallowed because there's no interactive channel to respond to it, preventing the agent from stalling [crates/tui/src/exec_agent.rs:38-46](). This behavior can be overridden by the operator using the `--disallowed-tools` flag [crates/tui/src/exec_agent.rs:29-30]().

The `ExecAgentEvents` struct manages the event stream from the engine during a headless run [crates/tui/src/exec_agent.rs:58-65](). It monitors for completion, cancellation, and budget exhaustion, ensuring that the run terminates gracefully even if subagents are still settling [crates/tui/src/exec_agent.rs:130-144]().

### `ExecAgentEvents` State Machine

```mermaid
stateDiagram
    direction LR
    [*] --> Initialized: "ExecAgentEvents::new()"
    Initialized --> Running: "EngineHandle::try_send(Op::Start)"
    Running --> EventReceived: "handle.next_event().await"
    EventReceived --> Running: "Event is not TurnComplete"
    EventReceived --> Settling: "Event is TurnComplete"
    Settling --> Probing: "tokio::time::Instant::now() >= next_probe_at"
    Probing --> Settling: "Probe returns pending settlement"
    Probing --> Terminated: "Probe returns settled"
    Running --> Terminated: "handle.is_cancelled()"
    Running --> Terminated: "tokio::time::Instant::now() >= deadline"
    Settling --> Terminated: "handle.is_cancelled()"
    Settling --> Terminated: "tokio::time::Instant::now() >= deadline"
    Terminated --> [*]

    state Terminated {
        Terminated --> StoppedSettlement: "stop_settlement()"
        StoppedSettlement --> [*]
    }
```
Sources:
- [crates/tui/src/exec_agent.rs:1-4]()
- [crates/tui/src/exec_agent.rs:17-18]()
- [crates/tui/src/exec_agent.rs:21-26]()
- [crates/tui/src/exec_agent.rs:29-30]()
- [crates/tui/src/exec_agent.rs:38-46]()
- [crates/tui/src/exec_agent.rs:58-65]()
- [crates/tui/src/exec_agent.rs:130-144]()

## Agent Control Protocol (ACP) Server over Stdio

The Agent Control Protocol (ACP) provides a mechanism for external clients to interact with the Codewhale runtime. This is primarily implemented as an ACP server over stdio, allowing for simple integration with other processes. The `run_acp_server` function is the entry point for starting this server [crates/tui/src/acp_server.rs:31-47]().

The ACP server leverages the existing `RuntimeThreadManager` to manage agent threads and sessions [crates/tui/src/acp_server.rs:140-141](). It handles JSON-RPC messages over stdio, dispatching them to the appropriate runtime operations [crates/tui/src/acp_server.rs:192-206]().

The `AcpServer` struct encapsulates the server's state, including configuration, the model being used, the current working directory, and a map of active ACP sessions [crates/tui/src/acp_server.rs:136-147](). Each `AcpSession` tracks a specific agent thread and its cursor in the event stream [crates/tui/src/acp_server.rs:150-153]().

The protocol version for ACP is `1` [crates/tui/src/acp_server.rs:21](). The server also defines a maximum number of concurrent ACP sessions (`MAX_ACP_SESSIONS`) to prevent resource exhaustion [crates/tui/src/acp_server.rs:22]().

### ACP Server Message Flow

```mermaid
sequenceDiagram
    participant Client
    participant AcpServer
    participant RuntimeThreadManager
    participant Engine

    Client->>AcpServer: JSON-RPC Request (e.g., "initialize", "create_thread", "send_op")
    AcpServer->>AcpServer: Parse JSON-RPC message
    alt Invalid JSON
        AcpServer-->>Client: JSON-RPC Error (-32700)
    end
    AcpServer->>AcpServer: Dispatch to handler (e.g., "handle_initialize", "handle_create_thread")
    AcpServer->>RuntimeThreadManager: Call RuntimeThreadManager method (e.g., "create_thread", "update_thread")
    RuntimeThreadManager->>Engine: Interact with EngineHandle
    Engine-->>RuntimeThreadManager: Engine Events
    RuntimeThreadManager-->>AcpServer: Results/Events
    AcpServer->>Client: JSON-RPC Response / Event
```
Sources:
- [crates/tui/src/acp_server.rs:21]()
- [crates/tui/src/acp_server.rs:22]()
- [crates/tui/src/acp_server.rs:31-47]()
- [crates/tui/src/acp_server.rs:136-147]()
- [crates/tui/src/acp_server.rs:150-153]()
- [crates/tui/src/acp_server.rs:192-206]()

## Model Context Protocol (MCP) Server Mode

Codewhale can act as an MCP server itself, exposing its internal tools over stdio. This is enabled by running `codewhale serve --mcp` or `codewhale mcp-server` [docs/MCP.md:17-20](). This allows other MCP clients (including other Codewhale instances or external tools) to utilize Codewhale's capabilities.

The `run_mcp_server` function initializes and runs the MCP server [crates/tui/src/mcp_server.rs:71-88](). It loads `McpServerSettings` from a configuration file, which defines which tools to expose and whether approval is required for certain actions [crates/tui/src/mcp_server.rs:31-63](). By default, tools that write files or run commands (`apply_patch`, `exec_shell`) are withheld if `require_approval` is true, as the stdio server has no out-of-band approval prompt [crates/tui/src/mcp_server.rs:24-29]().

The `McpServer` struct manages the server's state, including the workspace, the `ToolRegistry`, exposed tools, and the approval requirement [crates/tui/src/mcp_server.rs:90-96](). It handles incoming JSON-RPC messages over stdio, dispatches them to the appropriate tool, and sends back responses [crates/tui/src/mcp_server.rs:136-188]().

MCP supports different transport mechanisms:
*   **StdioTransport**: For local processes communicating over standard input/output [crates/tui/src/mcp/stdio.rs:9-14](). This transport handles newline-framed messages and ensures bounded reads to prevent OOM errors [crates/tui/src/mcp/stdio.rs:52-69]().
*   **HttpTransport**: For remote servers communicating over HTTP [crates/tui/src/mcp/http.rs]().
*   **SseTransport**: For remote servers using Server-Sent Events (SSE) [crates/tui/src/mcp/sse.rs]().
*   **StreamableHttpTransport**: A more advanced HTTP transport that supports session IDs and protocol version negotiation [crates/tui/src/mcp/streamable_http.rs:14-29](). It handles both JSON and SSE formatted responses [crates/tui/src/mcp/streamable_http.rs:142-162]().

The MCP protocol defines specific versions, with `MCP_PROTOCOL_VERSION` being the newest supported by Codewhale [crates/tui/src/mcp.rs:56](). The protocol also includes mechanisms for sanitizing server instructions to prevent malicious or malformed guidance [crates/mcp/src/lib.rs:25-67]().

### MCP Server Architecture

```mermaid
graph TD
    A[External MCP Client] --> B{Stdio / HTTP / SSE}
    B --> C[McpServer]
    C --> D[ToolRegistry]
    D --> E[ToolContext]
    E --> F[File Tools]
    E --> G[Search Tools]
    E --> H[Patch Tools (if enabled)]
    E --> I[Shell Tools (if enabled)]

    subgraph McpServer
        C -- "handle_message()" --> C1[Initialize Handler]
        C -- "handle_message()" --> C2[Execute Tool Handler]
        C -- "handle_message()" --> C3[List Tools Handler]
    end

    C1 -- "Negotiate Protocol" --> C
    C2 -- "Call ToolRegistry::call_tool()" --> D
    C3 -- "Query ToolRegistry" --> D
```
Sources:
- [crates/tui/src/mcp_server.rs:24-29]()
- [crates/tui/src/mcp_server.rs:31-63]()
- [crates/tui/src/mcp_server.rs:71-88]()
- [crates/tui/src/mcp_server.rs:90-96]()
- [crates/tui/src/mcp_server.rs:136-188]()
- [crates/tui/src/mcp/stdio.rs:9-14]()
- [crates/tui/src/mcp/stdio.rs:52-69]()
- [crates/tui/src/mcp/http.rs]()
- [crates/tui/src/mcp/sse.rs]()
- [crates/tui/src/mcp/streamable_http.rs:14-29]()
- [crates/tui/src/mcp/streamable_http.rs:142-162]()
- [crates/tui/src/mcp.rs:56]()
- [crates/mcp/src/lib.rs:25-67]()
- [docs/MCP.md:17-20]()

## Editor Integrations (VS Code Extension)

Editor integrations, such as a VS Code extension, primarily leverage the headless `exec_agent` and the ACP/MCP protocols to communicate with the Codewhale backend.

For example, a VS Code extension could:
1.  **Launch Codewhale in headless mode**: The extension would execute `codewhale exec` with specific commands and arguments, capturing its stdout/stderr.
2.  **Communicate via ACP**: The extension could establish an ACP connection over stdio to send commands to the Codewhale runtime (e.g., creating new threads, sending operations) and receive events back. This allows for fine-grained control and real-time updates within the editor.
3.  **Utilize MCP servers**: If Codewhale is running as an MCP server, the extension could act as an MCP client to discover and invoke tools exposed by Codewhale. Conversely, Codewhale could connect to external MCP servers (e.g., for browser automation or specific language services) configured by the user or provided by plugins [docs/MCP.md:8-9]().

OAuth authentication is supported for remote MCP servers, allowing secure access to external services. The `oauth` module handles the complexities of OAuth flows, including token refresh and secure credential management [crates/tui/src/mcp/oauth.rs:1-28](). Sensitive information like bearer tokens and client secrets are masked in logs and error messages to prevent accidental leakage [crates/tui/src/mcp/oauth.rs:169-180]().

The `mcp.json` configuration file plays a crucial role in defining external MCP servers, including their transport (stdio, HTTP, Streamable HTTP), URLs, commands, and authentication details [docs/MCP.md:156-158](). Codewhale provides CLI commands like `codewhale mcp add`, `codewhale mcp login`, and `codewhale mcp validate` to manage these configurations [docs/MCP.md:93-104]().

### MCP Configuration and Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant EditorExtension
    participant CodewhaleCLI
    participant CodewhaleMCPClient
    participant CodewhaleMCPServer
    participant ExternalOAuthProvider

    User->>EditorExtension: "Configure MCP Server"
    EditorExtension->>CodewhaleCLI: "codewhale mcp add <name> --url <url> --bearer-token-env-var MCP_TOKEN"
    CodewhaleCLI->>CodewhaleCLI: Update mcp.json
    User->>EditorExtension: "Login to MCP Server"
    EditorExtension->>CodewhaleCLI: "codewhale mcp login <name>"
    CodewhaleCLI->>CodewhaleMCPClient: Initiate OAuth flow
    CodewhaleMCPClient->>ExternalOAuthProvider: Authorization Request
    ExternalOAuthProvider-->>CodewhaleMCPClient: Redirect with code
    CodewhaleMCPClient->>ExternalOAuthProvider: Token Request
    ExternalOAuthProvider-->>CodewhaleMCPClient: Access Token, Refresh Token
    CodewhaleMCPClient->>CodewhaleCLI: Store tokens securely
    CodewhaleCLI-->>EditorExtension: Login successful
    EditorExtension->>CodewhaleMCPClient: Send MCP Request
    CodewhaleMCPClient->>CodewhaleMCPServer: Authenticated Request (Bearer Token / OAuth)
    CodewhaleMCPServer-->>CodewhaleMCPClient: MCP Response
    CodewhaleMCPClient-->>EditorExtension: Processed Response
```
Sources:
- [crates/tui/src/mcp/oauth.rs:1-28]()
- [crates/tui/src/mcp/oauth.rs:169-180]()
- [docs/MCP.md:8-9]()
- [docs/MCP.md:93-104]()
- [docs/MCP.md:156-158]()

---

# Page: Terminal UI (crates/tui/src/tui)

# Terminal UI (crates/tui/src/tui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/tui/CHANGELOG.md](crates/tui/CHANGELOG.md)
- [crates/tui/src/tui/app.rs](crates/tui/src/tui/app.rs)
- [crates/tui/src/tui/app/init.rs](crates/tui/src/tui/app/init.rs)
- [crates/tui/src/tui/app/tests.rs](crates/tui/src/tui/app/tests.rs)
- [crates/tui/src/tui/app/types.rs](crates/tui/src/tui/app/types.rs)
- [crates/tui/src/tui/approval.rs](crates/tui/src/tui/approval.rs)
- [crates/tui/src/tui/mod.rs](crates/tui/src/tui/mod.rs)
- [crates/tui/src/tui/ui.rs](crates/tui/src/tui/ui.rs)
- [crates/tui/src/tui/ui/apply.rs](crates/tui/src/tui/ui/apply.rs)
- [crates/tui/src/tui/ui/event_loop.rs](crates/tui/src/tui/ui/event_loop.rs)
- [crates/tui/src/tui/ui/frame.rs](crates/tui/src/tui/ui/frame.rs)
- [crates/tui/src/tui/ui/tests.rs](crates/tui/src/tui/ui/tests.rs)
- [crates/tui/src/tui/underwater.rs](crates/tui/src/tui/underwater.rs)
- [crates/tui/src/tui/widgets/mod.rs](crates/tui/src/tui/widgets/mod.rs)

</details>



The `crates/tui` crate provides the interactive terminal user interface for Codewhale. It is responsible for managing the application state, handling user input, rendering the UI, and orchestrating interactions with the core agent engine and other services. This page offers a high-level overview of the TUI's architecture, with links to child pages for detailed explanations of each component.

The TUI is built using the `ratatui` library, providing a rich and responsive terminal experience. It features an event-driven architecture, where user input and internal events drive state changes and UI updates. Key aspects include managing the application's global state, rendering various views and modals, displaying conversation history, and providing interactive elements like the composer, sidebar, and work surface.

## TUI Architecture Overview

The TUI's architecture can be broadly categorized into several interconnected components:

```mermaid
graph TD
    A[User Input] --> B{Event Loop};
    B --> C[App State];
    C --> D[Views & Modals];
    C --> E[Transcript & History];
    C --> F[Sidebar & Work Surface];
    C --> G[Ambience & Notifications];
    C --> H[Keybindings];
    D --> I[Rendering];
    E --> I;
    F --> I;
    G --> I;
    H --> B;
    I --> J[Terminal Output];
    C -- "Dispatches Ops" --> K[Agent Engine];
    K -- "Emits Events" --> B;

    subgraph crates/tui/src/tui
        C; D; E; F; G; H; B; I;
    end
    subgraph crates/core/engine
        K;
    end
```
**Diagram 1: High-Level TUI Architecture**

Sources:
- [crates/tui/src/tui/ui.rs:1-44]()
- [crates/tui/src/tui/ui/event_loop.rs:1-5]()

## App State and Event Loop

The core of the TUI is the `App` struct, which holds the entire application state, including the conversation history, current view, user input, and various settings. The `App` struct is initialized with `TuiOptions` and `Config` [crates/tui/src/tui/app/init.rs:28-31](). The TUI operates on an event loop, continuously polling for user input (keyboard, mouse, paste) and events from the agent engine. These events trigger state updates within the `App` and subsequent UI re-renders. The event loop is responsible for dispatching actions based on user input and engine events, ensuring a responsive and interactive experience. It also manages the persistence actor for saving session data.

For details, see [App State and Event Loop](#3.1).

Sources:
- [crates/tui/src/tui/app.rs:1-84]()
- [crates/tui/src/tui/app/init.rs:28-31]()
- [crates/tui/src/tui/ui.rs:1-44]()
- [crates/tui/src/tui/ui/event_loop.rs:1-5]()

## Views, Modals and Settings

The TUI utilizes a `ViewStack` to manage different UI screens, including various `ModalKind`s and `ModalView`s [crates/tui/src/tui/app/types.rs:75-79](). This allows for a layered UI, where modals can overlay the main conversation view for specific interactions like picking models, providers, or sessions. The command palette provides quick access to commands, while settings persistence ensures user preferences are saved across sessions.

For details, see [Views, Modals and Settings](#3.2).

Sources:
- [crates/tui/src/tui/app/types.rs:75-79]()
- [crates/tui/src/tui/ui.rs:89-91]()
- [crates/tui/src/tui/views/mod.rs]()

## Transcript, History and Rendering

The conversation history is managed through `HistoryCell`s and a `TranscriptViewCache` [crates/tui/src/tui/history.rs](). The TUI renders the transcript, including markdown, diffs, and tool cards, using `ratatui` widgets. A pager allows users to navigate through long conversations, and activity details provide insights into ongoing agent operations. The phase strip and footer display contextual information and status updates.

For details, see [Transcript, History and Rendering](#3.3).

Sources:
- [crates/tui/src/tui/history.rs]()
- [crates/tui/src/tui/app.rs:39-41]()
- [crates/tui/src/tui/ui.rs:134-135]()
- [crates/tui/src/tui/widgets/mod.rs:86-116]()

## Sidebar, Work Surface and Mouse UI

The TUI features a sidebar for navigation and a work surface for displaying agent cards and workflow panels. The `WorkSurfacePlacement` enum [crates/tui/src/tui/work_surface.rs]() defines how the work surface is positioned. Mouse handling is integrated to provide a more intuitive interaction experience, allowing users to click on elements and scroll. Subagent routing is also managed within this area, showing the progress and status of delegated tasks.

For details, see [Sidebar, Work Surface and Mouse UI](#3.4).

Sources:
- [crates/tui/src/tui/ui.rs:121-126]()
- [crates/tui/src/tui/ui/apply.rs:146-148]()
- [crates/tui/src/tui/work_surface.rs]()

## Ambience: Pet Mode, Ocean and Notifications

The TUI includes ambient features like "Pet Mode" and "Ocean" animations, which provide visual feedback and enhance the user experience [CHANGELOG.md:12](). Notifications keep the user informed about important events, and custom glyphs are used for visual cues. These features often leverage vendored `ratatui` components for their rendering.

For details, see [Ambience: Pet Mode, Ocean and Notifications](#3.5).

Sources:
- [CHANGELOG.md:12]()
- [crates/tui/CHANGELOG.md:12]()
- [crates/tui/src/tui/widgets/mod.rs:63-76]()
- [crates/tui/src/tui/underwater.rs:29-37]()

## Keybindings and Accessibility

User interaction is heavily driven by keybindings, which are mapped to specific actions. The `HotbarActionCategory` and `HotbarDispatch` structs [crates/tui/src/tui/hotbar/actions.rs]() manage these actions. The TUI also considers accessibility concerns, including color compatibility and options for reduced motion, to ensure a usable experience for a wide range of users.

For details, see [Keybindings and Accessibility](#3.6).

Sources:
- [crates/tui/src/tui/hotbar/actions.rs]()
- [crates/tui/src/tui/app/tests.rs:78-98]()
- [crates/tui/src/tui/ui.rs:98-99]()
- [crates/tui/src/tui/color_compat.rs]()

---

# Page: App State and Event Loop

# App State and Event Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/core/src/context_reference.rs](crates/core/src/context_reference.rs)
- [crates/tui/CHANGELOG.md](crates/tui/CHANGELOG.md)
- [crates/tui/src/composer_history.rs](crates/tui/src/composer_history.rs)
- [crates/tui/src/tui/app.rs](crates/tui/src/tui/app.rs)
- [crates/tui/src/tui/app/composer.rs](crates/tui/src/tui/app/composer.rs)
- [crates/tui/src/tui/app/init.rs](crates/tui/src/tui/app/init.rs)
- [crates/tui/src/tui/app/tests.rs](crates/tui/src/tui/app/tests.rs)
- [crates/tui/src/tui/app/types.rs](crates/tui/src/tui/app/types.rs)
- [crates/tui/src/tui/approval.rs](crates/tui/src/tui/approval.rs)
- [crates/tui/src/tui/key_actions.rs](crates/tui/src/tui/key_actions.rs)
- [crates/tui/src/tui/paste.rs](crates/tui/src/tui/paste.rs)
- [crates/tui/src/tui/paste_burst.rs](crates/tui/src/tui/paste_burst.rs)
- [crates/tui/src/tui/persistence_actor.rs](crates/tui/src/tui/persistence_actor.rs)
- [crates/tui/src/tui/persistence_actor/tests.rs](crates/tui/src/tui/persistence_actor/tests.rs)
- [crates/tui/src/tui/ui.rs](crates/tui/src/tui/ui.rs)
- [crates/tui/src/tui/ui/apply.rs](crates/tui/src/tui/ui/apply.rs)
- [crates/tui/src/tui/ui/event_loop.rs](crates/tui/src/tui/ui/event_loop.rs)
- [crates/tui/src/tui/ui/frame.rs](crates/tui/src/tui/ui/frame.rs)
- [crates/tui/src/tui/ui/tests.rs](crates/tui/src/tui/ui/tests.rs)
- [crates/tui/src/tui/underwater.rs](crates/tui/src/tui/underwater.rs)
- [crates/tui/src/tui/widgets/mod.rs](crates/tui/src/tui/widgets/mod.rs)
- [scripts/check-lexicon.py](scripts/check-lexicon.py)
- [scripts/check-persistence-backlog-budget.py](scripts/check-persistence-backlog-budget.py)
- [scripts/check-runtime-contract-budget.py](scripts/check-runtime-contract-budget.py)
- [scripts/measure-persistence-backlog.py](scripts/measure-persistence-backlog.py)
- [scripts/persistence-backlog-baseline-receipt.json](scripts/persistence-backlog-baseline-receipt.json)
- [scripts/persistence-backlog-budget.json](scripts/persistence-backlog-budget.json)
- [scripts/preflight.sh](scripts/preflight.sh)
- [scripts/ratchet-gate.sh](scripts/ratchet-gate.sh)
- [scripts/test_check_persistence_backlog_budget.py](scripts/test_check_persistence_backlog_budget.py)
- [scripts/test_check_runtime_contract_budget.py](scripts/test_check_runtime_contract_budget.py)
- [scripts/test_measure_persistence_backlog.py](scripts/test_measure_persistence_backlog.py)

</details>



This page details the core architecture of the Codewhale Terminal User Interface (TUI), focusing on the `App` struct, its initialization, the event loop that drives the UI, frame rendering, event dispatch, and key interactions such as composer input and paste. It also covers the role of the persistence actor in maintaining session state.

## The `App` Struct: Central State Management

The `App` struct [crates/tui/src/tui/app.rs:1-7762]() serves as the central repository for all TUI application state. It holds data related to the current session, user configuration, UI elements, and ongoing operations.

Key fields within the `App` struct include:
*   `api_messages`: An `Arc` of a `Vec<Message>` representing the conversation history [crates/tui/src/tui/app.rs:51-52]().
*   `config`: The application's configuration [crates/tui/src/tui/app.rs:22-24]().
*   `settings`: User-specific settings [crates/tui/src/tui/app.rs:31-32]().
*   `workspace`: The current working directory [crates/tui/src/tui/app/init.rs:34]().
*   `current_session_id`: The ID of the active session [crates/tui/src/tui/ui/event_loop.rs:127]().
*   `onboarding`: Tracks the user's onboarding progress [crates/tui/src/tui/app.rs:171-173]().
*   `status_message`: A message displayed to the user, often for notifications or errors [crates/tui/src/tui/ui/event_loop.rs:164]().
*   `composer`: Manages user input in the message box [crates/tui/src/tui/app/composer.rs:1-1000]().
*   `history`: A `Vec<HistoryCell>` storing the rendered transcript [crates/tui/src/tui/app.rs:40-41]().
*   `view_stack`: Manages the active views and modals [crates/tui/src/tui/app.rs:50-50]().
*   `engine_handle`: A handle to the core agent engine [crates/tui/src/tui/ui.rs:64]().
*   `session_manager`: Manages session persistence and loading [crates/tui/src/tui/ui.rs:75-77]().
*   `persistence_actor_tx`: A channel sender for communicating with the persistence actor [crates/tui/src/tui/persistence_actor.rs:1-1000]().

### App Initialization

The `App` is initialized via `App::new_with_plugin_registry` [crates/tui/src/tui/app/init.rs:27-31](), which takes `TuiOptions`, `Config`, and a `PluginRegistry`. This function sets up various components, including:
*   Loading persisted user settings [crates/tui/src/tui/app/init.rs:61]().
*   Applying environment overrides to settings [crates/tui/src/tui/app/init.rs:122]().
*   Resolving the initial model and provider based on configuration and settings [crates/tui/src/tui/app/init.rs:125-156]().
*   Initializing the `SessionManager` and loading the last active session or creating a new one.
*   Setting up the `EngineHandle` for communication with the agent engine.
*   Spawning the `PersistenceActor` for background saving of session state.

```mermaid
graph TD
    A[TUI Entrypoint] --> B{App::new_with_plugin_registry};
    B --> C[Load Settings];
    B --> D[Apply Env Overrides];
    B --> E[Resolve Initial Model/Provider];
    B --> F[Initialize SessionManager];
    B --> G[Spawn EngineHandle];
    B --> H[Spawn PersistenceActor];
    H -- "PersistenceActorTx" --> I[App State];
    G -- "EngineHandle" --> I;
    F -- "Session Data" --> I;
    E -- "Model/Provider" --> I;
    D -- "Overrides" --> I;
    C -- "Settings" --> I;
```
Title: App Initialization Flow
Sources: [crates/tui/src/tui/app/init.rs:27-156]()

## UI Event Loop

The TUI operates on an event loop, managed by `run_event_loop` [crates/tui/src/tui/ui/event_loop.rs:1-8712](). This loop continuously polls for events from the terminal, the agent engine, and other background tasks, then dispatches them to update the `App` state and trigger UI re-renders.

The main responsibilities of the event loop are:
1.  **Terminal Event Polling**: Captures keyboard, mouse, and resize events using `crossterm` [crates/tui/src/tui/ui.rs:30-34]().
2.  **Engine Event Processing**: Receives and processes events from the `EngineHandle`, such as `TurnComplete`, `SessionUpdated`, `ToolCall`, etc. [crates/tui/src/tui/ui/event_loop.rs:48-68]().
3.  **Frame Rendering**: Triggers a UI redraw based on state changes.
4.  **Timer-based Updates**: Handles periodic tasks like refreshing the automation panel or checking for new skills [crates/tui/src/tui/ui/event_loop.rs:12-15]().

The `clamp_event_poll_timeout` function [crates/tui/src/tui/ui/event_loop.rs:7](), ensures that the event loop doesn't block indefinitely, allowing for timely UI updates and background task processing.

```mermaid
graph TD
    A[Start TUI] --> B{run_event_loop};
    B -- "Poll Events" --> C{crossterm::event::poll};
    C -- "Terminal Events" --> D[Dispatch Input Event];
    B -- "Poll Engine" --> E{EngineHandle::recv};
    E -- "Engine Events" --> F[Dispatch Engine Event];
    B -- "Periodic Tasks" --> G[Timer-based Updates];
    D --> H[Update App State];
    F --> H;
    G --> H;
    H --> I[Render Frame];
    I --> B;
```
Title: TUI Event Loop
Sources: [crates/tui/src/tui/ui.rs:30-34](), [crates/tui/src/tui/ui/event_loop.rs:1-8712]()

## Frame Rendering

UI rendering is performed by `ratatui` [crates/tui/src/tui/ui.rs:38-44](). The `App` struct holds the current state, and rendering functions translate this state into `ratatui` widgets. The `ChatWidget` [crates/tui/src/tui/widgets/mod.rs:52-80]() is a central component for displaying the conversation transcript and composer.

The rendering process involves:
1.  **Layout Calculation**: Determining the size and position of various UI components using `ratatui::layout::Layout` [crates/tui/src/tui/ui.rs:40]().
2.  **Widget Creation**: Instantiating `ratatui::widgets::Widget` implementations based on the `App` state.
3.  **Drawing to Buffer**: Widgets draw their content to a `ratatui::buffer::Buffer`, which is then flushed to the terminal.

The `ChatWidget::new` function [crates/tui/src/tui/widgets/mod.rs:166-170]() is responsible for creating a new chat widget instance, taking the `App` state and the allocated screen area. It also incorporates ambient animations and other visual elements.

```mermaid
graph TD
    A[App State] --> B{Layout Calculation};
    B --> C[Create Widgets];
    C --> D[Draw to Buffer];
    D --> E[Flush to Terminal];
```
Title: Frame Rendering Process
Sources: [crates/tui/src/tui/ui.rs:38-44](), [crates/tui/src/tui/widgets/mod.rs:52-80](), [crates/tui/src/tui/widgets/mod.rs:166-170]()

## Event Dispatch

Events, whether from the terminal or the engine, are dispatched to appropriate handlers within the `App` struct.
*   **Terminal Input**: Keyboard and mouse events are processed by functions like `dispatch_tab_key` [crates/tui/src/tui/ui/tests.rs:5]() and `handle_launch_key` [crates/tui/src/tui/underwater.rs:67-76](). These functions often trigger `AppAction`s [crates/tui/src/tui/app/types.rs:74]() which then modify the `App` state.
*   **Engine Events**: `EngineEvent`s are handled by `apply_engine_session_projection` [crates/tui/src/tui/ui/event_loop.rs:102-181]() and other `apply_*` functions [crates/tui/src/tui/ui/apply.rs:1-4759](). These updates can modify the conversation history, session metadata, or trigger UI notifications.

## Persistence Actor

The `PersistenceActor` [crates/tui/src/tui/persistence_actor.rs:1-1000]() is a dedicated background task responsible for saving the application's state to disk. This prevents the main event loop from blocking on potentially slow I/O operations.

Key aspects of the persistence actor:
*   **Asynchronous Saving**: It receives `PersistRequest` messages [crates/tui/src/tui/persistence_actor.rs:1-1000]() (e.g., `SaveCheckpoint`) and performs the actual file writes in a separate thread.
*   **Session Checkpoints**: The actor saves session checkpoints, ensuring that conversation history and other critical state are preserved even if the application crashes [crates/tui/src/tui/ui/event_loop.rs:161-163]().
*   **Budgeting**: The persistence actor has a budget to prevent excessive disk writes, as indicated by scripts like `scripts/persistence-backlog-budget.json` and `scripts/check-persistence-backlog-budget.py`.

```mermaid
graph TD
    A[App State] -- "PersistRequest" --> B[PersistenceActorTx];
    B --> C[PersistenceActor (Background Task)];
    C -- "Save Session Data" --> D[Disk Storage];
    C -- "Save Settings" --> D;
```
Title: Persistence Actor Interaction
Sources: [crates/tui/src/tui/persistence_actor.rs:1-1000](), [crates/tui/src/tui/ui/event_loop.rs:161-163](), `scripts/persistence-backlog-budget.json`, `scripts/check-persistence-backlog-budget.py`

## Composer Input and Paste

The composer is the primary interface for user input. It's managed by the `composer` module [crates/tui/src/tui/app/composer.rs:1-1000]() within the `App` struct.

*   **Input Handling**: The composer captures keyboard input, allowing users to type messages and commands. It supports features like history search [crates/tui/src/tui/app.rs:61]() and command parsing.
*   **Pasting**: The TUI supports bracketed paste [crates/tui/src/tui/ui.rs:30-34](), which allows large blocks of text to be pasted without being interpreted as individual key presses. The `PasteBurst` struct [crates/tui/src/tui/paste_burst.rs:1-569]() manages the incoming paste data.
    *   A notable fix related to pasting is documented in the changelog: "Pasting text that contains an escape sequence written out... keeps it as pasted. Before, part of it was removed from the message box as if it were a stray mouse report." [CHANGELOG.md:54-56](), [crates/tui/CHANGELOG.md:54-56]().
*   **Submission**: When the user submits input (e.g., by pressing Enter), the composer's content is processed, potentially triggering a new turn with the agent engine. `ComposerSubmitAction` [crates/tui/src/tui/app/types.rs:74]() and `ComposerSubmitChord` [crates/tui/src/tui/app/types.rs:74]() define how input is submitted.

Sources: [crates/tui/src/tui/ui.rs:30-34](), [crates/tui/src/tui/app.rs:61](), [crates/tui/src/tui/app/types.rs:74](), [crates/tui/src/tui/app/composer.rs:1-1000](), [crates/tui/src/tui/paste_burst.rs:1-569](), [CHANGELOG.md:54-56](), [crates/tui/CHANGELOG.md:54-56]()

---

# Page: Views, Modals and Settings

# Views, Modals and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/commands/config_group.rs](crates/tui/src/commands/config_group.rs)
- [crates/tui/src/commands/config_main_host.rs](crates/tui/src/commands/config_main_host.rs)
- [crates/tui/src/commands/groups/config/config.rs](crates/tui/src/commands/groups/config/config.rs)
- [crates/tui/src/commands/groups/config/mod.rs](crates/tui/src/commands/groups/config/mod.rs)
- [crates/tui/src/session_manager.rs](crates/tui/src/session_manager.rs)
- [crates/tui/src/settings.rs](crates/tui/src/settings.rs)
- [crates/tui/src/tools/file_search.rs](crates/tui/src/tools/file_search.rs)
- [crates/tui/src/tools/project.rs](crates/tui/src/tools/project.rs)
- [crates/tui/src/tools/search.rs](crates/tui/src/tools/search.rs)
- [crates/tui/src/tools/search/tests.rs](crates/tui/src/tools/search/tests.rs)
- [crates/tui/src/tui/command_palette.rs](crates/tui/src/tui/command_palette.rs)
- [crates/tui/src/tui/file_mention.rs](crates/tui/src/tui/file_mention.rs)
- [crates/tui/src/tui/file_picker.rs](crates/tui/src/tui/file_picker.rs)
- [crates/tui/src/tui/goldens/config_panel_120x32.txt](crates/tui/src/tui/goldens/config_panel_120x32.txt)
- [crates/tui/src/tui/goldens/config_panel_40x12.txt](crates/tui/src/tui/goldens/config_panel_40x12.txt)
- [crates/tui/src/tui/goldens/config_panel_80x24.txt](crates/tui/src/tui/goldens/config_panel_80x24.txt)
- [crates/tui/src/tui/goldens/edit_theme_120x32.txt](crates/tui/src/tui/goldens/edit_theme_120x32.txt)
- [crates/tui/src/tui/goldens/edit_theme_80x24.txt](crates/tui/src/tui/goldens/edit_theme_80x24.txt)
- [crates/tui/src/tui/goldens/theme_picker_120x32.txt](crates/tui/src/tui/goldens/theme_picker_120x32.txt)
- [crates/tui/src/tui/goldens/theme_picker_80x24.txt](crates/tui/src/tui/goldens/theme_picker_80x24.txt)
- [crates/tui/src/tui/hotbar/actions.rs](crates/tui/src/tui/hotbar/actions.rs)
- [crates/tui/src/tui/mention_completion.rs](crates/tui/src/tui/mention_completion.rs)
- [crates/tui/src/tui/session_picker.rs](crates/tui/src/tui/session_picker.rs)
- [crates/tui/src/tui/theme_picker.rs](crates/tui/src/tui/theme_picker.rs)
- [crates/tui/src/tui/views/help.rs](crates/tui/src/tui/views/help.rs)
- [crates/tui/src/tui/views/mod.rs](crates/tui/src/tui/views/mod.rs)
- [crates/tui/src/working_set.rs](crates/tui/src/working_set.rs)
- [tests/portable-config/src/lib.rs](tests/portable-config/src/lib.rs)

</details>



This page details the implementation of various interactive UI components within the Codewhale Terminal User Interface (TUI). It covers the core concepts of `ModalKind`, `ViewStack`, and `ModalView`, which are fundamental to managing the display of pop-up interfaces. We will explore specific picker modals for selecting models, providers, themes, and sessions, as well as the command palette and the system for persisting user settings.

## ModalKind, ViewStack, and ModalView

The Codewhale TUI uses a modal system to present temporary, interactive overlays to the user without navigating away from the main application view. This system is built around the `ModalKind` enum, the `ViewStack` concept, and the `ModalView` trait.

The `ModalKind` enum [crates/tui/src/tui/views/mod.rs:46-91]() defines the different types of modals that can be displayed. Each variant represents a distinct interactive overlay, such as `Approval`, `CommandPalette`, `SessionPicker`, `ModelPicker`, `ProviderPicker`, and `ThemePicker`.

```mermaid
enumDiagram
direction LR
ModalKind {
    PetHabitat
    Approval
    Elevation
    UserInput
    CommandPalette
    Help
    SubAgents
    Pager
    LiveTranscript
    SessionPicker
    Config
    ModelPicker
    ProviderPicker
    ModePicker
    FleetRoster
    FleetSetup
    FleetList
    FleetDetail
    HotbarSetup
    SetupWizard
    FilePicker
    StatusPicker
    FeedbackPicker
    ThemePicker
    ContextMenu
    ContextInspector
    SkillsManager
    Extensions
    WorktreeManager
    WorkflowsManager
    Automations
    LaunchResumeConfirm
    RouterSetup
}
```
**Diagram: `ModalKind` Enum Variants**

Sources:
- [crates/tui/src/tui/views/mod.rs:46-91]()

The `ModalView` trait [crates/tui/src/tui/views/mod.rs:12109]() (not fully shown in provided content) is implemented by each modal type, providing a standardized interface for rendering and handling events. This allows the TUI's main event loop to interact with different modals polymorphically.

The `ViewStack` (conceptually, not a distinct struct in the provided code) manages the order and visibility of these modals. When a modal is opened, it is pushed onto a conceptual stack, becoming the active view that receives user input and renders on top of the previous view. When a modal is closed, it is popped from the stack, revealing the underlying view.

The `render_modal_surface` function [crates/tui/src/tui/views/mod.rs:99-127]() is a utility for drawing the background and shadow of a modal, ensuring a consistent visual appearance across all modal types. Similarly, `render_underwater_surface` [crates/tui/src/tui/views/mod.rs:134-170]() is used for full-screen "underwater" instrument surfaces, often seen in secondary rooms or detailed views.

Sources:
- [crates/tui/src/tui/views/mod.rs:46-91]()
- [crates/tui/src/tui/views/mod.rs:99-127]()
- [crates/tui/src/tui/views/mod.rs:134-170]()

## Pickers

Codewhale utilizes several picker modals to allow users to select from a list of options. These include pickers for models, providers, themes, and sessions.

### Model Picker

The Model Picker (represented by `ModalKind::ModelPicker` [crates/tui/src/tui/views/mod.rs:59]()) allows users to select an LLM model. The available models are typically fetched from configured providers.

### Provider Picker

The Provider Picker (represented by `ModalKind::ProviderPicker` [crates/tui/src/tui/views/mod.rs:60]()) enables users to choose an LLM provider. This is crucial for routing requests to different AI services.

### Theme Picker

The Theme Picker (represented by `ModalKind::ThemePicker` [crates/tui/src/tui/views/mod.rs:71]()) allows users to customize the visual theme of the TUI. Theme settings are part of the overall settings persistence. The `DEFAULT_TUI_THEME` [crates/tui/src/settings.rs:23]() is used for fresh installs or explicit resets. The `/theme` command [crates/tui/src/commands/groups/config/mod.rs:101-106]() is used to interact with theme settings.

Sources:
- [crates/tui/src/tui/views/mod.rs:59]()
- [crates/tui/src/tui/views/mod.rs:60]()
- [crates/tui/src/tui/views/mod.rs:71]()
- [crates/tui/src/settings.rs:23]()
- [crates/tui/src/commands/groups/config/mod.rs:101-106]()

### Session Picker

The `SessionPickerView` [crates/tui/src/tui/session_picker.rs:119]() is a modal that allows users to browse, filter, and resume previous Codewhale sessions. It displays a list of `SessionMetadata` [crates/tui/src/session_manager.rs:20]() and provides a preview of the selected session's transcript.

Key components and their roles:
*   **`sessions`**: A `Vec<SessionMetadata>` [crates/tui/src/tui/session_picker.rs:121]() holding all loaded session metadata.
*   **`filtered`**: A subset of `sessions` based on the user's search query and filters [crates/tui/src/tui/session_picker.rs:123]().
*   **`search_input`**: Stores the user's current search query [crates/tui/src/tui/session_picker.rs:135]().
*   **`sort_mode`**: Determines how sessions are ordered (e.g., by creation date, last modified) [crates/tui/src/tui/session_picker.rs:137]().
*   **`preview_cache`**: A `PreviewCache` [crates/tui/src/tui/session_picker.rs:53-83]() (LRU cache) to store rendered session previews, preventing redundant disk reads [crates/tui/src/tui/session_picker.rs:138]().
*   **`pending_preview`**: Manages asynchronous loading of session previews to avoid blocking the UI [crates/tui/src/tui/session_picker.rs:94-98]().
*   **`workspace_scope`**: Filters sessions to those associated with the current workspace [crates/tui/src/tui/session_picker.rs:151-155]().
*   **`show_all_workspaces`**, **`show_archived`**, **`hide_empty_sessions`**: Boolean flags for filtering options [crates/tui/src/tui/session_picker.rs:156-163]().

The `SessionPickerView` handles keyboard and mouse events to navigate the list, filter entries, and trigger actions like resuming, deleting, or renaming sessions. The `render_underwater_surface` [crates/tui/src/tui/views/mod.rs:134-170]() function is used to draw the picker's background.

```mermaid
graph TD
    A[User Interaction] --> B{SessionPickerView};
    B -- "Filter/Sort" --> C[Filtered Sessions];
    C -- "Select Session" --> D{PreviewCache};
    D -- "Cache Hit" --> E[Display Cached Preview];
    D -- "Cache Miss" --> F[PendingPreview (Async Load)];
    F -- "Load Success" --> G[Rendered Transcript Lines];
    G --> E;
    B -- "Resume/Delete/Rename" --> H[SessionManager];

    subgraph SessionPickerView Components
        B_sessions[sessions: Vec<SessionMetadata>]
        B_filtered[filtered: Vec<SessionMetadata>]
        B_search_input[search_input: String]
        B_sort_mode[sort_mode: SessionSortMode]
        B_preview_cache[preview_cache: PreviewCache]
        B_pending_preview[pending_preview: Option<PendingPreview>]
        B_workspace_scope[workspace_scope: Option<PathBuf>]
    end

    B --> B_sessions;
    B --> B_filtered;
    B --> B_search_input;
    B --> B_sort_mode;
    B --> B_preview_cache;
    B --> B_pending_preview;
    B --> B_workspace_scope;
```
**Diagram: Session Picker Data Flow**

Sources:
- [crates/tui/src/tui/session_picker.rs:119]()
- [crates/tui/src/tui/session_picker.rs:121]()
- [crates/tui/src/tui/session_picker.rs:123]()
- [crates/tui/src/tui/session_picker.rs:135]()
- [crates/tui/src/tui/session_picker.rs:137]()
- [crates/tui/src/tui/session_picker.rs:53-83]()
- [crates/tui/src/tui/session_picker.rs:138]()
- [crates/tui/src/tui/session_picker.rs:94-98]()
- [crates/tui/src/tui/session_picker.rs:151-155]()
- [crates/tui/src/tui/session_picker.rs:156-163]()
- [crates/tui/src/session_manager.rs:20]()
- [crates/tui/src/tui/views/mod.rs:134-170]()

## Command Palette

The `CommandPaletteView` [crates/tui/src/tui/command_palette.rs:58]() provides a searchable interface for discovering and executing commands, skills, and tools. It is activated via `ModalKind::CommandPalette` [crates/tui/src/tui/views/mod.rs:52]().

The palette's entries are built by `build_entries_with_plugins` [crates/tui/src/tui/command_palette.rs:92-100](), which aggregates:
*   **Built-in commands**: From `commands::command_infos()` [crates/tui/src/tui/command_palette.rs:104]().
*   **User-defined commands**: From `commands::user_registry` [crates/tui/src/tui/command_palette.rs:102]().
*   **Skills**: Discovered using `skills::discover_for_workspace_and_dir_with_mode_and_plugins` [crates/tui/src/tui/command_palette.rs:169-174]().
*   **Tools**: From a `ToolRegistryBuilder` [crates/tui/src/tui/command_palette.rs:193-200]().

Each `CommandPaletteEntry` [crates/tui/src/tui/command_palette.rs:41]() contains a `label`, `description`, `command` string, and a `CommandPaletteAction` [crates/tui/src/tui/command_palette.rs:45]() which dictates whether the action is executed directly or inserted into the composer.

The palette supports live filtering based on the user's `query` [crates/tui/src/tui/command_palette.rs:61](), and navigation using keyboard events. The `render_modal_surface` [crates/tui/src/tui/views/mod.rs:99-127]() function is used for its rendering.

```mermaid
graph TD
    A[User Input (Query)] --> B{CommandPaletteView};
    B -- "Filters" --> C[Filtered Entries];
    C -- "Select Entry" --> D{CommandPaletteAction};
    D -- "ExecuteCommand" --> E[App Action Dispatch];
    D -- "InsertText" --> F[Composer Prefill];

    subgraph CommandPaletteView Components
        B_locale[locale: Locale]
        B_entries[entries: Vec<CommandPaletteEntry>]
        B_filtered[filtered: Vec<usize>]
        B_query[query: String]
        B_selected[selected: usize]
    end

    B --> B_locale;
    B --> B_entries;
    B --> B_filtered;
    B --> B_query;
    B --> B_selected;

    subgraph Entry Building
        G[commands::command_infos()] --> H[CommandPaletteEntry];
        I[commands::user_registry] --> H;
        J[skills::discover_for_workspace_and_dir_with_mode_and_plugins] --> H;
        K[ToolRegistryBuilder] --> H;
    end
    H --> B_entries;
```
**Diagram: Command Palette Architecture**

Sources:
- [crates/tui/src/tui/command_palette.rs:58]()
- [crates/tui/src/tui/views/mod.rs:52]()
- [crates/tui/src/tui/command_palette.rs:92-100]()
- [crates/tui/src/tui/command_palette.rs:104]()
- [crates/tui/src/tui/command_palette.rs:102]()
- [crates/tui/src/tui/command_palette.rs:169-174]()
- [crates/tui/src/tui/command_palette.rs:193-200]()
- [crates/tui/src/tui/command_palette.rs:41]()
- [crates/tui/src/tui/command_palette.rs:45]()
- [crates/tui/src/tui/command_palette.rs:61]()
- [crates/tui/src/tui/views/mod.rs:99-127]()

## Settings Persistence

Codewhale manages user preferences through a settings system that persists configuration to `~/.codewhale/settings.toml` [crates/tui/src/settings.rs:3](). This system handles loading, saving, and migrating settings.

The `Settings` struct (not fully shown in provided content) holds all user-configurable preferences. A key aspect of the settings system is the migration from a legacy `tui.toml` file into `settings.toml` [crates/tui/src/settings.rs:5-7](). The `TuiPrefsMigration` struct [crates/tui/src/settings.rs:81]() records the outcome of this migration, detailing which settings were adopted, kept, or quarantined.

The `InlineDiffMode` enum [crates/tui/src/settings.rs:36]() is an example of a setting that controls how file changes are displayed in the transcript.

Commands related to settings, such as `/settings` [crates/tui/src/commands/groups/config/mod.rs:71-76]() and `/theme` [crates/tui/src/commands/groups/config/mod.rs:101-106](), interact with this persistence layer. The `CONFIG_CAPS` [crates/tui/src/commands/groups/config/config.rs:24]() capability is required for commands that modify configuration.

```mermaid
graph TD
    A[User Modifies Setting (e.g., /theme)] --> B{Config Command Handler};
    B -- "Requires CONFIG_CAPS" --> C[Settings Module];
    C -- "Load/Save" --> D[~/.codewhale/settings.toml];
    C -- "Legacy Migration" --> E[~/.codewhale/tui.toml];
    E -- "Backup" --> F[tui.toml.migrated-<YYYYMMDD>];
    C -- "Migration Report" --> G[TuiPrefsMigration];
    G --> H[User Notification];

    subgraph Settings Module
        C_settings[Settings Struct]
        C_inline_diff_mode[InlineDiffMode Enum]
        C_tui_prefs_migration[TuiPrefsMigration Struct]
    end

    C --> C_settings;
    C --> C_inline_diff_mode;
    C --> C_tui_prefs_migration;
```
**Diagram: Settings Persistence Flow**

Sources:
- [crates/tui/src/settings.rs:3]()
- [crates/tui/src/settings.rs:5-7]()
- [crates/tui/src/settings.rs:81]()
- [crates/tui/src/settings.rs:36]()
- [crates/tui/src/commands/groups/config/mod.rs:71-76]()
- [crates/tui/src/commands/groups/config/mod.rs:101-106]()
- [crates/tui/src/commands/groups/config/config.rs:24]()

---

# Page: Transcript, History and Rendering

# Transcript, History and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/runtime_log.rs](crates/tui/src/runtime_log.rs)
- [crates/tui/src/tui/active_cell.rs](crates/tui/src/tui/active_cell.rs)
- [crates/tui/src/tui/color_compat.rs](crates/tui/src/tui/color_compat.rs)
- [crates/tui/src/tui/diff_render.rs](crates/tui/src/tui/diff_render.rs)
- [crates/tui/src/tui/footer_ui.rs](crates/tui/src/tui/footer_ui.rs)
- [crates/tui/src/tui/goldens/footer_100x30.txt](crates/tui/src/tui/goldens/footer_100x30.txt)
- [crates/tui/src/tui/goldens/footer_120x32.txt](crates/tui/src/tui/goldens/footer_120x32.txt)
- [crates/tui/src/tui/goldens/footer_160x40.txt](crates/tui/src/tui/goldens/footer_160x40.txt)
- [crates/tui/src/tui/goldens/footer_80x24.txt](crates/tui/src/tui/goldens/footer_80x24.txt)
- [crates/tui/src/tui/history.rs](crates/tui/src/tui/history.rs)
- [crates/tui/src/tui/history/checklist.rs](crates/tui/src/tui/history/checklist.rs)
- [crates/tui/src/tui/history/constants.rs](crates/tui/src/tui/history/constants.rs)
- [crates/tui/src/tui/history/tests.rs](crates/tui/src/tui/history/tests.rs)
- [crates/tui/src/tui/history/tool_output.rs](crates/tui/src/tui/history/tool_output.rs)
- [crates/tui/src/tui/infoline.rs](crates/tui/src/tui/infoline.rs)
- [crates/tui/src/tui/infoline/tests.rs](crates/tui/src/tui/infoline/tests.rs)
- [crates/tui/src/tui/live_transcript.rs](crates/tui/src/tui/live_transcript.rs)
- [crates/tui/src/tui/markdown_render.rs](crates/tui/src/tui/markdown_render.rs)
- [crates/tui/src/tui/osc8.rs](crates/tui/src/tui/osc8.rs)
- [crates/tui/src/tui/output_rows_cache.rs](crates/tui/src/tui/output_rows_cache.rs)
- [crates/tui/src/tui/pager.rs](crates/tui/src/tui/pager.rs)
- [crates/tui/src/tui/phase_strip.rs](crates/tui/src/tui/phase_strip.rs)
- [crates/tui/src/tui/phase_strip/tideline_tests.rs](crates/tui/src/tui/phase_strip/tideline_tests.rs)
- [crates/tui/src/tui/tool_routing.rs](crates/tui/src/tui/tool_routing.rs)
- [crates/tui/src/tui/transcript.rs](crates/tui/src/tui/transcript.rs)
- [crates/tui/src/tui/transcript/tests.rs](crates/tui/src/tui/transcript/tests.rs)
- [crates/tui/src/tui/transcript_cache.rs](crates/tui/src/tui/transcript_cache.rs)
- [crates/tui/src/tui/ui/activity_detail.rs](crates/tui/src/tui/ui/activity_detail.rs)
- [crates/tui/src/tui/ui/frame/one_owner_tests.rs](crates/tui/src/tui/ui/frame/one_owner_tests.rs)
- [crates/tui/src/tui/ui_text.rs](crates/tui/src/tui/ui_text.rs)

</details>



## Purpose and Scope
This page details the implementation of the terminal user interface (TUI) history model, transcript caching engine, markdown and diff layout pipelines, tool card rendering, full-screen pager, activity details, phase strip, and footer metrics within the Codewhale TUI subsystem. 

Sources: `[crates/tui/src/tui/history.rs:1-188]`, `[crates/tui/src/tui/transcript.rs:1-160]`, `[crates/tui/src/tui/markdown_render.rs:1-168]`

---

## 1. History Model and Cell Architecture

The core unit of conversation and execution history in the Codewhale TUI is the `HistoryCell` enum defined in `crates/tui/src/tui/history.rs`. Unlike flat string lists, history cells encapsulate structured semantic domains, including user prompts, assistant streaming outputs, engine diagnostics, tool executions, planning snapshots, and automation receipts.

```mermaid
graph TD
    User["HistoryCell::User"] --> RenderEngine["TranscriptCache"]
    Assistant["HistoryCell::Assistant"] --> RenderEngine
    Thinking["HistoryCell::Thinking"] --> RenderEngine
    Tool["HistoryCell::Tool"] --> RenderEngine
    System["HistoryCell::System"] --> RenderEngine
    Error["HistoryCell::Error"] --> RenderEngine
    Automation["HistoryCell::Automation"] --> RenderEngine
    Archived["HistoryCell::ArchivedContext"] --> RenderEngine
    RenderEngine --> RatatuiBuffer["ratatui::buffer::Buffer"]
```
Sources: `[crates/tui/src/tui/history.rs:137-188]`, `[crates/tui/src/tui/transcript.rs:32-144]`

### Cell Variants and Render Modes
- **`HistoryCell::User`**: Holds raw user input strings `[crates/tui/src/tui/history.rs:142-144]`.
- **`HistoryCell::Assistant`**: Stores assistant output content and a `streaming` boolean flag `[crates/tui/src/tui/history.rs:145-148]`.
- **`HistoryCell::System` / `Error`**: System messages and categorized engine errors governed by an `ErrorSeverity` level (Critical, Error, Warning, Info) that dictates label glyphs and styling colors `[crates/tui/src/tui/history.rs:149-158]`.
- **`HistoryCell::Thinking`**: Captures reasoning blocks with content, streaming status, and an optional `duration_secs` float `[crates/tui/src/tui/history.rs:159-163]`.
- **`HistoryCell::ArchivedContext`**: Represents seam blocks produced by the Flash seam manager, storing summary data, range, model, density, and timestamps `[crates/tui/src/tui/history.rs:164-182]`.
- **`HistoryCell::Tool` / `Automation`**: Specialized containers for tool executions and scheduled automations `[crates/tui/src/tui/history.rs:183-188]`.

Rendering behaviors are modified by `RenderMode`:
- `RenderMode::Live`: In-stream view where thinking blocks collapse into summaries, and tool outputs are truncated with view affordances.
- `RenderMode::Transcript`: Full transcript view emitting every line without caps, used for pagers, clipboards, and file exports `[crates/tui/src/tui/history.rs:81-92]`.

User fold choices are tracked via `TranscriptFold` (`Expanded` or `Collapsed`), overriding global preference defaults for individual virtual cell indices during a session `[crates/tui/src/tui/history.rs:114-122]`.

Sources: `[crates/tui/src/tui/history.rs:81-188]`, `[crates/tui/src/tui/history/tests.rs:133-179]`

---

## 2. Transcript Caching and Incremental Reflow

To prevent performance degradation during large conversation histories or high-frequency assistant streaming updates, `TranscriptViewCache` manages per-cell revision caching (`[crates/tui/src/tui/transcript.rs:32-160]`).

```mermaid
graph TD
    InputCell["HistoryCell Change"] --> RevisionCheck["Compare seen_revisions[i] vs Cell Revision"]
    RevisionCheck -- "Unchanged" --> ReuseCache["Reuse CachedCell Lines & Metadata"]
    RevisionCheck -- "Mutated/New" --> ReRender["Re-parse & Wrap Cell (CachedCell)"]
    ReuseCache --> Flatten["Assemble Flattened Viewport Lines"]
    ReRender --> Flatten
    Flatten --> Draw["Render Frame to Terminal"]
```
Sources: `[crates/tui/src/tui/transcript.rs:32-160]`

### Key Caching Structures
- **`CachedCell`**: Binds a cell's revision number to its rendered lines (`Arc<Vec<Line<'static>>>`), link metadata, copy separators (`CopyLineSeparator`), rail prefix widths, and markdown parse caches (`[crates/tui/src/tui/transcript.rs:32-59]`).
- **`seen_revisions`**: A contiguous vector of revision integers (`Vec<u64>`) allowing steady-state checks and index searches without inspecting inner render structures (`[crates/tui/src/tui/transcript.rs:142-143]`).
- **`streaming_source_receipt`**: Validates whether a live assistant source only gained appended bytes, enabling zero-parse incremental updates to the hot tail (`[crates/tui/src/tui/transcript.rs:64-70]`).

Sources: `[crates/tui/src/tui/transcript.rs:1-160]`, `[crates/tui/src/tui/transcript_cache.rs:1-50]`

---

## 3. Markdown, Diff and Tool Card Rendering

```mermaid
graph TD
    MarkdownText["Markdown Source Text"] --> Parser["markdown_render::parse"]
    Parser --> AST["ParsedMarkdown (Block AST)"]
    AST --> Renderer["markdown_render::render_parsed"]
    Renderer --> WrappedLines["RenderedMarkdownLine (With Links & Copy Widths)"]
    DiffInput["Raw Git Diff"] --> DiffBounded["diff_render::render_diff_bounded"]
    DiffBounded --> DiffLines["BoundedDiffRender (Lines + Omission Count)"]
```
Sources: `[crates/tui/src/tui/markdown_render.rs:70-125]`, `[crates/tui/src/tui/diff_render.rs:38-60]`

### Markdown Pipeline Separation (`markdown_render.rs`)
To avoid re-parsing markdown source trees on terminal resizes, `markdown_render.rs` decouples AST generation from line wrapping:
1. **`parse`**: Consumes markdown text into a width-independent `ParsedMarkdown` vector of `Block` elements (headings, lists, code blocks, tables, paragraphs) (`[crates/tui/src/tui/markdown_render.rs:71-108]`, `[crates/tui/src/tui/markdown_render.rs:156-163]`).
2. **`render_parsed`**: Applies terminal width constraints, base styles, and syntax highlighting via `syntect` to produce `RenderedMarkdownLine` elements (`[crates/tui/src/tui/markdown_render.rs:115-125]`).

### Bounded Diff Rendering (`diff_render.rs`)
`render_diff_bounded` processes patch files while bounding memory allocations to the active preview budget and immediate hunk runs (`[crates/tui/src/tui/diff_render.rs:50-70]`). Intraline similarity calculations (`INTRALINE_MIN_RATIO`, `INTRALINE_MAX_RUN`) highlight replaced word segments across deleted and added lines safely (`[crates/tui/src/tui/diff_render.rs:10-22]`).

Sources: `[crates/tui/src/tui/markdown_render.rs:1-168]`, `[crates/tui/src/tui/diff_render.rs:1-70]`, `[crates/tui/src/tui/tool_routing.rs:23-75]`

---

## 4. Full-Screen Pager and Activity Detail

Long tool outputs, raw diffs, and deep reasoning timelines open inside the full-screen modal pager managed by `crates/tui/src/tui/pager.rs` and `crates/tui/src/tui/ui/activity_detail.rs`.

```mermaid
graph TD
    KeyTrigger["User Presses Ctrl+O / 'v'"] --> ActionResolve["selected_transcript_cell_index"]
    ActionResolve --> TextAssembly["reasoning_detail_text / Tool Output"]
    TextAssembly --> PagerCreate["PagerPage::from_text / from_lines"]
    PagerCreate --> ViewStackPush["App::view_stack.push(PagerView)"]
    ViewStackPush --> PagerRender["PagerView Render & Event Loop (Vim Bindings)"]
```
Sources: `[crates/tui/src/tui/pager.rs:41-110]`, `[crates/tui/src/tui/ui/activity_detail.rs:40-56]`

### Pager Architecture
- **`PagerPage`**: Represents an independently copyable document with wrapping state (`PagerRows`), source text/lines, export markdown buffers, and copy payloads (`[crates/tui/src/tui/pager.rs:53-66]`).
- **`open_reasoning_detail_pager`**: Gathers recorded reasoning timelines for the selected thinking block or current turn, pushing a configured `PagerView` onto the view stack (`[crates/tui/src/tui/ui/activity_detail.rs:40-56]`).
- **Vim-style navigation**: Supports `j`/`k`, `g`/`G`, half-page (`Ctrl+D`/`Ctrl+U`), full-page scrolls, search (`/`, `n`, `N`), and clipboard exports (`c`, `y`, `a`, `e`) (`[crates/tui/src/tui/pager.rs:3-17]`).

Sources: `[crates/tui/src/tui/pager.rs:1-184]`, `[crates/tui/src/tui/ui/activity_detail.rs:1-98]`

---

## 5. Phase Strip, Route Identity and Footer

The status display below the composer consists of two fixed one-row bands: the **posture bar** (`crates/tui/src/tui/phase_strip.rs`) and the **metrics line** (`crates/tui/src/tui/infoline.rs`), which never displace the active work surface (`[crates/tui/src/tui/phase_strip.rs:1-19]`).

### Route Identity Shedding
To prevent model name truncation in narrow windows, `route_identity_fields` evaluates routing components against a column budget (`budget`), shedding qualifiers in strict priority order (provider first, then reasoning effort, falling back to just the model name) (`[crates/tui/src/tui/phase_strip.rs:48-95]`):

```rust
pub(crate) fn route_identity_fields(
    app: &App,
    tier: ShellTier,
    budget: usize,
) -> Option<Vec<RouteIdentityField>>
```
*(Reference: `[crates/tui/src/tui/phase_strip.rs:48-52]()`)*

### Footer Observability and Incidents
- **`provider_wait_idle_secs`**: Tracks elapsed seconds since the current turn or last stream activity (`[crates/tui/src/tui/footer_ui.rs:11-16]`).
- **`maybe_log_provider_wait_incident`**: Emits structured warning logs if a provider wait exceeds `PROVIDER_WAIT_INCIDENT_SECS` (120s) while a sub-agent fanout plan is active (`[crates/tui/src/tui/footer_ui.rs:24-54]`).
- **`active_goal_chip_state`**: Resolves objectives and paused states for the active goal chip displayed across classic footer bars and ocean topbars (`[crates/tui/src/tui/footer_ui.rs:135-156]`).

Sources: `[crates/tui/src/tui/phase_strip.rs:1-124]`, `[crates/tui/src/tui/footer_ui.rs:1-187]`

---

## Sources
- `[crates/tui/src/tui/history.rs:1-188]()`
- `[crates/tui/src/tui/history/tests.rs:1-179]()`
- `[crates/tui/src/tui/footer_ui.rs:1-187]()`
- `[crates/tui/src/tui/tool_routing.rs:1-2929]()`
- `[crates/tui/src/tui/markdown_render.rs:1-168]()`
- `[crates/tui/src/tui/phase_strip.rs:1-1201]()`
- `[crates/tui/src/tui/transcript.rs:1-160]()`
- `[crates/tui/src/tui/ui/activity_detail.rs:1-2274]()`
- `[crates/tui/src/tui/pager.rs:1-2261]()`
- `[crates/tui/src/tui/ui_text.rs:1-776]()`
- `[crates/tui/src/tui/diff_render.rs:1-1253]()`
- `[crates/tui/src/tui/color_compat.rs:1-1396]()`

---

# Page: Sidebar, Work Surface and Mouse UI

# Sidebar, Work Surface and Mouse UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/engine/turn_heartbeat.rs](crates/tui/src/core/engine/turn_heartbeat.rs)
- [crates/tui/src/lsp/client.rs](crates/tui/src/lsp/client.rs)
- [crates/tui/src/lsp/mod.rs](crates/tui/src/lsp/mod.rs)
- [crates/tui/src/lsp/registry.rs](crates/tui/src/lsp/registry.rs)
- [crates/tui/src/runtime_api/diagnostics.rs](crates/tui/src/runtime_api/diagnostics.rs)
- [crates/tui/src/runtime_api/lsp.rs](crates/tui/src/runtime_api/lsp.rs)
- [crates/tui/src/tools/lsp.rs](crates/tui/src/tools/lsp.rs)
- [crates/tui/src/tui/external_editor.rs](crates/tui/src/tui/external_editor.rs)
- [crates/tui/src/tui/mouse_ui.rs](crates/tui/src/tui/mouse_ui.rs)
- [crates/tui/src/tui/sidebar.rs](crates/tui/src/tui/sidebar.rs)
- [crates/tui/src/tui/subagent_routing.rs](crates/tui/src/tui/subagent_routing.rs)
- [crates/tui/src/tui/ui/approval_routing.rs](crates/tui/src/tui/ui/approval_routing.rs)
- [crates/tui/src/tui/ui/fatal_signal_guard.rs](crates/tui/src/tui/ui/fatal_signal_guard.rs)
- [crates/tui/src/tui/ui/handlers.rs](crates/tui/src/tui/ui/handlers.rs)
- [crates/tui/src/tui/ui/job_control_guard.rs](crates/tui/src/tui/ui/job_control_guard.rs)
- [crates/tui/src/tui/ui/provider_routes.rs](crates/tui/src/tui/ui/provider_routes.rs)
- [crates/tui/src/tui/ui/session_state.rs](crates/tui/src/tui/ui/session_state.rs)
- [crates/tui/src/tui/ui/terminal_input.rs](crates/tui/src/tui/ui/terminal_input.rs)
- [crates/tui/src/tui/widgets/agent_card.rs](crates/tui/src/tui/widgets/agent_card.rs)
- [crates/tui/src/tui/widgets/workflow_panel.rs](crates/tui/src/tui/widgets/workflow_panel.rs)
- [crates/tui/src/tui/work_surface/input.rs](crates/tui/src/tui/work_surface/input.rs)
- [crates/tui/src/tui/work_surface/interaction.rs](crates/tui/src/tui/work_surface/interaction.rs)
- [crates/tui/src/tui/work_surface/mod.rs](crates/tui/src/tui/work_surface/mod.rs)
- [crates/tui/src/tui/work_surface/model.rs](crates/tui/src/tui/work_surface/model.rs)
- [crates/tui/src/tui/work_surface/render/layout.rs](crates/tui/src/tui/work_surface/render/layout.rs)
- [crates/tui/src/tui/work_surface/render/mod.rs](crates/tui/src/tui/work_surface/render/mod.rs)
- [crates/tui/src/tui/work_surface/render/rows.rs](crates/tui/src/tui/work_surface/render/rows.rs)
- [docs/TUI_MODULARIZATION.md](docs/TUI_MODULARIZATION.md)

</details>



## Purpose and Scope
This page covers the technical architecture of Codewhale's interactive terminal UI surfaces: the retired sidebar projections now unified under the work surface row pipeline, the Ocean work surface model (`WorkSurfacePlacement` and `RailPanel`), mouse handling and gesture classification (`mouse_ui.rs`), transcript-bound agent cards (`DelegateCard`, `FanoutCard`), the workflow panel reducer (`WorkflowPanel`), and subagent routing and activity reconciliation.

---

## 1. Work Surface Model and Placement

The Ocean work surface (often called the workbar) manages non-chat contextual views (`RailPanel`) and screen placement (`WorkSurfacePlacement`). Fresh settings default to `Bottom`, with `Top`, `Left`, `Right`, and `Off` supported `[crates/tui/src/tui/work_surface/model.rs:29-40]`.

```mermaid
graph TD
    UserConfig["UserSettings"] -->|specifies| Placement["WorkSurfacePlacement::Bottom/Top/Left/Right/Off"]
    UserConfig -->|specifies| ActivePanel["RailPanel::Tasks/Agents/Background/Terminal/Files/Notepad/Context/Git/Price"]
    Placement -->|renders via| RenderEngine["crates/tui/src/tui/work_surface/render/mod.rs"]
    ActivePanel -->|projects rows via| RowPipeline["crates/tui/src/tui/work_surface/model.rs"]
```
Sources: `[crates/tui/src/tui/work_surface/model.rs:29-80]`, `[crates/tui/src/tui/work_surface/mod.rs:1-63]()`

The `RailPanel` enum defines the tab order and cycle loop for the work surface dock `[crates/tui/src/tui/work_surface/model.rs:82-94]`:
* `RailPanel::Tasks` (default checklist view)
* `RailPanel::Agents` (sub-agent roster)
* `RailPanel::Background` (background shells and tasks)
* `RailPanel::Terminal` (live workspace PTYs)
* `RailPanel::Files` (session file mutations and reads)
* `RailPanel::Notepad` (`.codewhale/notes.md`)
* `RailPanel::Context` (token budget and compaction threshold)
* `RailPanel::Git` (branch status and commit history)
* `RailPanel::Price` (session cost and rate breakdown)

Sources: `[crates/tui/src/tui/work_surface/model.rs:59-80]()`

---

## 2. Sidebar Agent Rows and Projections

While the classic multi-panel sidebar was retired in favor of the work surface row pipeline, sub-agent row projection is shared between the agent details view and the roster through `SidebarAgentRow` `[crates/tui/src/tui/sidebar.rs:1-27]`.

```mermaid
graph TD
    AppStore["App::subagent_cache & App::agent_progress"] -->|transforms via| SidebarRowFn["sidebar_agent_rows(app: &App)"]
    SidebarRowFn -->|sorts as tree| TreeSort["sort_sidebar_agent_rows_as_tree"]
    TreeSort -->|annotates progress| Annotate["annotate_child_progress"]
    Annotate -->|outputs| RowVector["Vec<SidebarAgentRow>"]
```
Sources: `[crates/tui/src/tui/sidebar.rs:13-130]()`

The `sidebar_agent_rows` function aggregates records from `app.subagent_cache` and `app.agent_progress`, normalizing names via `localized_whale_display_names` and evaluating parent-child settlement metrics via `annotate_child_progress` `[crates/tui/src/tui/sidebar.rs:29-153]`.

Sources: `[crates/tui/src/tui/sidebar.rs:29-153]()`

---

## 3. Mouse UI, Gestures, and Hit-Testing

Mouse input and motion filtering are handled in `mouse_ui.rs`. To prevent dropped divider drags during active LLM generation while optimizing frame redraws, `should_drop_loading_mouse_motion` inspects incoming `MouseEvent` variants `[crates/tui/src/tui/mouse_ui.rs:130-149]`.

```mermaid
graph TD
    RawMouseEvent["crossterm::event::MouseEvent"] -->|evaluated by| DropFilter["should_drop_loading_mouse_motion"]
    DropFilter -->|checks state| IsLoading["app.is_loading"]
    IsLoading -->|true/moved| AllowMove["Keep Hover Alive"]
    IsLoading -->|true/drag| AllowDrag["Keep Divider & Scrollbar Drag Live"]
    DropFilter -->|classifies gesture| ClickTrace["classify_composer_click"]
    ClickTrace -->|detects timing/slop| GestureOut["ComposerClickGesture::Caret/Word/Line"]
```
Sources: `[crates/tui/src/tui/mouse_ui.rs:8-60]`, `[crates/tui/src/tui/mouse_ui.rs:130-149]()`

Double and triple-click detection uses `ComposerClickTrace` combined with `DOUBLE_CLICK_MS` (400ms threshold) and cell slop checks to classify gestures into `Caret`, `Word`, or `Line` bounds `[crates/tui/src/tui/mouse_ui.rs:7-60]`.

Sources: `[crates/tui/src/tui/mouse_ui.rs:1-60]()`

---

## 4. Agent Cards and Workflow Panels

In-transcript cards provide real-time visualization of sub-agent activity and workflow executions `[crates/tui/src/tui/widgets/agent_card.rs:1-15]`, `[crates/tui/src/tui/widgets/workflow_panel.rs:1-13]`.

* **`DelegateCard`**: Manages a single `agent` invocation, keeping track of the last `DELEGATE_MAX_ACTIONS` (3) actions and publishing child `TodoListSnapshot` states `[crates/tui/src/tui/widgets/agent_card.rs:32-140]`.
* **`FanoutCard`**: Manages `rlm` multi-child fanout worker slots with a dot-grid projection (`●` filled, `○` pending) `[crates/tui/src/tui/widgets/agent_card.rs:8-10]`.
* **`WorkflowPanel`**: Reduces workflow execution streams into structured lifecycles (`WorkflowPanelLifecycle`) and row statuses (`WorkflowRowStatus`) `[crates/tui/src/tui/widgets/workflow_panel.rs:40-110]`.

Sources: `[crates/tui/src/tui/widgets/agent_card.rs:32-140]`, `[crates/tui/src/tui/widgets/workflow_panel.rs:40-110]()`

---

## 5. Subagent Routing and Activity Reconciliation

Subagent lifecycle transitions, mailbox messages, and background task routing are governed by `subagent_routing.rs` `[crates/tui/src/tui/subagent_routing.rs:1-20]`. 

```mermaid
graph TD
    SubAgentEvent["SubAgentResult / MailboxMessage"] -->|triggers| TerminalProj["apply_subagent_terminal_projection"]
    TerminalProj -->|updates metadata| AgentProgressMeta["App::agent_progress_meta"]
    TerminalProj -->|updates worker status| SubagentCache["App::subagent_cache"]
    SubagentCache -->|reconciles state via| Reconcile["reconcile_subagent_activity_state"]
```
Sources: `[crates/tui/src/tui/subagent_routing.rs:120-185]()`

When terminal events occur, `apply_subagent_terminal_projection` removes active agent progress entries, maps terminal states to `AgentWorkerStatus`, and updates `current_activity` buffers while respecting parked child constraints (`subagent_is_parked`) `[crates/tui/src/tui/subagent_routing.rs:103-185]`.

Sources: `[crates/tui/src/tui/subagent_routing.rs:103-185]()`

---

# Page: Ambience: Pet Mode, Ocean and Notifications

# Ambience: Pet Mode, Ocean and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/tui/ambient_life.rs](crates/tui/src/tui/ambient_life.rs)
- [crates/tui/src/tui/ambient_life/tests.rs](crates/tui/src/tui/ambient_life/tests.rs)
- [crates/tui/src/tui/notifications.rs](crates/tui/src/tui/notifications.rs)
- [crates/tui/src/tui/ocean.rs](crates/tui/src/tui/ocean.rs)
- [crates/tui/src/tui/ocean/tests.rs](crates/tui/src/tui/ocean/tests.rs)
- [crates/tui/src/tui/pet_watch/full.rs](crates/tui/src/tui/pet_watch/full.rs)
- [crates/tui/src/tui/pet_watch/habitat.rs](crates/tui/src/tui/pet_watch/habitat.rs)
- [crates/tui/src/tui/pet_watch/live.rs](crates/tui/src/tui/pet_watch/live.rs)
- [crates/tui/src/tui/pet_watch/mod.rs](crates/tui/src/tui/pet_watch/mod.rs)
- [crates/tui/src/tui/pet_watch/owner.rs](crates/tui/src/tui/pet_watch/owner.rs)
- [crates/tui/src/tui/pet_watch/runtime.rs](crates/tui/src/tui/pet_watch/runtime.rs)
- [docs/releases/v0.9.2-media-plan.md](docs/releases/v0.9.2-media-plan.md)
- [pet/SHARED.md](pet/SHARED.md)
- [vendor/codewhale-ratatui/src/avatar_sprite.rs](vendor/codewhale-ratatui/src/avatar_sprite.rs)
- [vendor/codewhale-ratatui/src/color.rs](vendor/codewhale-ratatui/src/color.rs)
- [vendor/codewhale-ratatui/src/components/dot_whale.rs](vendor/codewhale-ratatui/src/components/dot_whale.rs)
- [vendor/codewhale-ratatui/src/components/mod.rs](vendor/codewhale-ratatui/src/components/mod.rs)
- [vendor/codewhale-ratatui/src/components/pet_mode.rs](vendor/codewhale-ratatui/src/components/pet_mode.rs)
- [vendor/codewhale-ratatui/src/components/whale_pet.rs](vendor/codewhale-ratatui/src/components/whale_pet.rs)
- [vendor/codewhale-ratatui/src/whale.rs](vendor/codewhale-ratatui/src/whale.rs)
- [vendor/codewhale-ratatui/src/whale_motion/pixels.rs](vendor/codewhale-ratatui/src/whale_motion/pixels.rs)
- [web/components/session-media.tsx](web/components/session-media.tsx)
- [web/components/status-badge.tsx](web/components/status-badge.tsx)
- [web/lib/media-manifest.test.ts](web/lib/media-manifest.test.ts)
- [web/lib/media-manifest.ts](web/lib/media-manifest.ts)

</details>



## Purpose and Scope

This page covers the technical architecture of Codewhale's ambient rendering, pet companion mode, notification pipeline, and vendored UI components within the TUI crate. These systems provide the visual atmosphere (underwater theme, fish schools, jellyfish, bubbles, and whale cameos), durable local pet integration (`PetWatch` and companion protocols), multi-protocol desktop notifications, and layout components vendored from `codewhale-ratatui`.

Sources: `[crates/tui/src/tui/ocean.rs:1-28]`, `[crates/tui/src/tui/ambient_life.rs:1-44]`, `[crates/tui/src/tui/notifications.rs:1-23]`, `[crates/tui/src/tui/pet_watch/mod.rs:1-8]`, `[vendor/codewhale-ratatui/src/components/pet_mode.rs:1-4]`

---

## Ocean Ambient Life and Background Engine

The terminal-native underwater theme (`ThemeId::Underwater`) renders an ambient underwater column and active life forms (fish, jellyfish, bubbles, and whale cameos) directly into the Ratatui `Buffer`. 

### Ocean Column & Ramp Rendering

The background gradient is calculated via `OceanColumn` and `OceanRamp` inside `[crates/tui/src/tui/ocean.rs]`. Ordinary shell cells sample this absolute vertical column to prevent separate widgets from resetting the gradient.

- **`OceanRamp`**: Defines surface, middle, deep, ambient, attention, and failure colors.
- **`life_presence`**: Computes a float between `0.0` and `1.0` representing life presence as a pure function of monotonic clocks. It handles completion breaths, settle periods (`SETTLE_MS`), browsing history, and working phase ramps (`RAMP_MS`).

Sources: `[crates/tui/src/tui/ocean.rs:97-157]`

### Ambient Life Simulation

`[crates/tui/src/tui/ambient_life.rs]` manages creature placement, parallax depth layers (`Background`, `Midground`, `Foreground`), and density tiers (`LifeDensity`).

- **Collision Detection (`is_open_water`)**: Marks can only land in horizontal spans lacking text and satisfying vertical clearance (`TEXT_CLEARANCE_ROWS`). As a transcript fills the screen, water closes row by row.
- **Clocks**: Positions are driven by wall-clock deltas clamped to `App::AMBIENT_MAX_STEP_MS` to maintain consistent drift speeds across frame rates.
- **Activity Inks**: `ambient_inks_for_activity` maps reasoning, reading, tools, and subagents to specific dynamic color hues (e.g., subagent pods swim in seafoam).

Sources: `[crates/tui/src/tui/ambient_life.rs:1-62]`, `[crates/tui/src/tui/ocean.rs:34-62]`

### Diagram: Ocean and Ambient Life Architecture

```mermaid
graph TD
    App["AppState"] -->|Sample Clocks| AmbientLife["ambient_life::render_ambient_life"]
    App -->|Theme & Phase| OceanCol["ocean::OceanColumn"]
    
    subgraph "Code Entity Space"
        OceanCol -->|Interpolates| OceanRamp["OceanRamp"]
        AmbientLife -->|Filters Collision| OpenWater["is_open_water"]
        AmbientLife -->|Builds Marks| Marks["Vec<AmbientMark>"]
        Marks -->|Paints| Buffer["ratatui::buffer::Buffer"]
    end

    classDef default stroke:#000,fill:#fff;
```
Sources: `[crates/tui/src/tui/ambient_life.rs:58-62]`, `[crates/tui/src/tui/ocean.rs:138-157]`

---

## Pet Mode and Companion Architecture

Codewhale features a persistent local pet companion system integrated into the TUI via `PetWatch` and delegated workers.

### Core Structures & Workers

- **`PetWatch`**: Manages view state, worker handles, avatars, and rendering frames (`[crates/tui/src/tui/pet_watch/mod.rs]`).
- **`Worker`**: Spawns a background process or thread to communicate with the companion daemon over local loopback using JSON payloads.
- **`Scene` & `Presentation`**: Defined in `[crates/tui/src/tui/pet_watch/live.rs]`, these structures receive state vector projections from the engine owner without running prompt or tool loops in the companion view.
- **`PetModeState`**: Located in `[vendor/codewhale-ratatui/src/components/pet_mode.rs]`, this manages geometry, stage animations, subagent focus, and output scrolling for the full `/pet on` surface.

Sources: `[crates/tui/src/tui/pet_watch/mod.rs:55-92]`, `[crates/tui/src/tui/pet_watch/live.rs:34-125]`, `[vendor/codewhale-ratatui/src/components/pet_mode.rs:90-103]`

### Companion Owner & HTTP Control Plane

`[crates/tui/src/tui/pet_watch/owner.rs]` runs an Axum-based presentation-only HTTP daemon. It handles interactions, appearance mutations, and state producers limited by `MAX_REQUEST_BYTES` (`64 KiB`) and token authentication via `connection.json`.

Sources: `[crates/tui/src/tui/pet_watch/owner.rs:1-30]`

### Diagram: Pet Watch and Companion Flow

```mermaid
graph TD
    Engine["Engine Event Stream"] -->|observe()| PetWatch["PetWatch"]
    PetWatch -->|Command::Observe| Worker["live::Worker"]
    Worker -->|HTTP POST| OwnerDaemon["owner::Service (Axum)"]
    
    subgraph "Code Entity Space"
        OwnerDaemon -->|Updates Scene| Scene["live::Scene"]
        Scene -->|Renders Frame| Presentation["live::Presentation"]
        Presentation -->|Draws| PetWidget["pet_widget::PetWidget"]
    end

    classDef default stroke:#000,fill:#fff;
```
Sources: `[crates/tui/src/tui/pet_watch/mod.rs:179-200]`, `[crates/tui/src/tui/pet_watch/live.rs:34-66]`, `[crates/tui/src/tui/pet_watch/owner.rs:10-16]`

---

## Desktop Notifications

Turn completion and attention-seeking events are dispatched via `[crates/tui/src/tui/notifications.rs]`. 

### Delivery Mechanisms & Resolution

Supported delivery protocols:
1. **OSC 9**: Terminal escape sequence (`\x1b]9;…\x07`) for iTerm2, Ghostty, WezTerm, and tmux (with DCS passthrough).
2. **Kitty**: OSC 99 protocol with ST terminator.
3. **Ghostty**: OSC 777 notification protocol.
4. **BEL**: Explicit audio-only bell transport.
5. **macOS / Auto**: Platform-native helper or automatic resolver based on terminal capabilities.

Sources: `[crates/tui/src/tui/notifications.rs:1-12]`

### Gate and Redaction Policies

Delivery is controlled by an atomic `NotificationGate` (`NOTIFICATION_GATE`) packed into a single byte for atomic loads on the emission path.
- `[notifications].quiet` silences all alerts.
- Individual categories can be toggled via `[notifications.events]`.
- Payloads use typed, bounded, and redaction-aware structures (`NotificationPayload`) rather than raw strings.

Sources: `[crates/tui/src/tui/notifications.rs:15-22]`, `[crates/tui/src/tui/notifications.rs:83-131]`

---

## Vendored Ratatui Components

Layout geometry, styling, and widget traits for the pet and agent panels are housed under `[vendor/codewhale-ratatui/]`.

- **`PetModeAreas`**: Computes header, pet view, subagent roster sidebar (`agents`), transcript output box (`output`), and footer rectangles based on window dimensions (`[vendor/codewhale-ratatui/src/components/pet_mode.rs]`).
- **Caps & Palettes**: Color depth (`ColorDepth`), terminal appearance detection, and theme mapping ensure graceful degradation from truecolor graphic surfaces down to monochrome or ASCII terminals.

Sources: `[vendor/codewhale-ratatui/src/components/pet_mode.rs:23-86]`, `[vendor/codewhale-ratatui/src/color.rs:1-1]`

---

# Page: Keybindings and Accessibility

# Keybindings and Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cnb.yml](.cnb.yml)
- [.github/workflows/sync-cnb.yml](.github/workflows/sync-cnb.yml)
- [crates/tui/src/commands/groups/core/voice.rs](crates/tui/src/commands/groups/core/voice.rs)
- [crates/tui/src/llm_client/mod.rs](crates/tui/src/llm_client/mod.rs)
- [crates/tui/src/llm_client/tests.rs](crates/tui/src/llm_client/tests.rs)
- [crates/tui/src/tui/cursor_accent.rs](crates/tui/src/tui/cursor_accent.rs)
- [crates/tui/src/tui/glyphs.rs](crates/tui/src/tui/glyphs.rs)
- [crates/tui/src/tui/goldens/notifications_100x30.txt](crates/tui/src/tui/goldens/notifications_100x30.txt)
- [crates/tui/src/tui/goldens/notifications_120x32.txt](crates/tui/src/tui/goldens/notifications_120x32.txt)
- [crates/tui/src/tui/goldens/notifications_160x40.txt](crates/tui/src/tui/goldens/notifications_160x40.txt)
- [crates/tui/src/tui/goldens/notifications_80x24.txt](crates/tui/src/tui/goldens/notifications_80x24.txt)
- [crates/tui/src/tui/history/tool_run.rs](crates/tui/src/tui/history/tool_run.rs)
- [crates/tui/src/tui/notifications/tideline_tests.rs](crates/tui/src/tui/notifications/tideline_tests.rs)
- [crates/tui/src/tui/views/status_picker.rs](crates/tui/src/tui/views/status_picker.rs)
- [crates/tui/src/tui/widgets/tool_card.rs](crates/tui/src/tui/widgets/tool_card.rs)
- [crates/tui/src/voice.rs](crates/tui/src/voice.rs)
- [crates/tui/src/voice/tests/selected_asr.rs](crates/tui/src/voice/tests/selected_asr.rs)
- [docs/ACCESSIBILITY.md](docs/ACCESSIBILITY.md)
- [docs/CNB_MIRROR.md](docs/CNB_MIRROR.md)
- [docs/KEYBINDINGS.md](docs/KEYBINDINGS.md)
- [docs/PET_MODE.md](docs/PET_MODE.md)
- [docs/TERMUX.md](docs/TERMUX.md)
- [docs/features.toml](docs/features.toml)
- [docs/zh_hans/KEYBINDINGS.md](docs/zh_hans/KEYBINDINGS.md)
- [docs/zh_hans/PET_MODE.md](docs/zh_hans/PET_MODE.md)

</details>



## Purpose and Scope

This document specifies the technical architecture of keybinding dispatch, hotbar slot management, text composition shortcuts, and accessibility constraints within the Codewhale Terminal User Interface (TUI). It covers context-sensitive event loops, runtime accessibility configuration flags, and draw-time color contrast enforcement.

Sources: `docs/KEYBINDINGS.md:1-5]`, `[docs/ACCESSIBILITY.md:1-10]()`

---

## 1. Global Keybindings and Event Routing

Global keybindings operate across any focus context unless overridden by an active modal overlay. Shortcuts such as `Ctrl-C` cancel the current execution turn or dismiss modals, while `Alt-1` through `Alt-8` evaluate hotbar slots [docs/KEYBINDINGS.md:9-40]().

```mermaid
graph TD
    UserKey["User Keypress Input"] --> AppHandleKey["App::handle_key"]
    AppHandleKey --> ModalActive{"Modal Active?"}
    ModalActive -->|Yes| ModalRoute["ModalView::handle_key"]
    ModalActive -->|No| ContextCheck{"Focus Context"}
    ContextCheck -->|Global Chord| GlobalAction["Execute Global Action"]
    ContextCheck -->|Composer Focus| ComposerAction["Composer Input Processing"]
    GlobalAction --> AppActionEmit["Emit AppAction / ViewAction"]

    subgraph CodeEntitySpace
        AppHandleKey
        ModalRoute
        GlobalAction
        ComposerAction
        AppActionEmit
    end
    
    subgraph NaturalLanguageSpace
        UserKey
        ModalActive
        ContextCheck
    end
```
*Figure 1: Natural Language Space to Code Entity Space mapping for global key event routing.*

Sources: `[docs/KEYBINDINGS.md:9-40]`, `[crates/tui/src/tui/views/status_picker.rs:136-180]()`

---

## 2. Composer Shortcuts and Editing Chords

When the composer input box holds focus, specialized keyboard handling manages line edits, history traversal, and clipboard operations [docs/KEYBINDINGS.md:41-70](). 

| Chord | Action |
| --- | --- |
| `Enter` | Send message when idle; queue if busy [docs/KEYBINDINGS.md:47]() |
| `Ctrl-U` | Clear draft (recoverable via `Ctrl-Z`) [docs/KEYBINDINGS.md:50-51]() |
| `Ctrl-Z` | Restore cleared draft [docs/KEYBINDINGS.md:51]() |
| `Ctrl-P` / `Ctrl-N` | Navigate slash-command entries or open file picker [docs/KEYBINDINGS.md:70]() |

Sources: `[docs/KEYBINDINGS.md:41-70]()`

---

## 3. Hotbar Slot Mapping and Configuration

Hotbar slot actions are bound via `[[hotbar]]` structures in user configurations and interact with the `/hotbar` slash command [docs/KEYBINDINGS.md:7](). Activation is mapped natively to `Alt-1` through `Alt-8` when no modal or inline picker is open [docs/KEYBINDINGS.md:33]().

Sources: `[docs/KEYBINDINGS.md:7]`, `[docs/KEYBINDINGS.md:33]()`

---

## 4. Accessibility Architecture and Environment Toggles

The TUI provides environment variables and runtime settings to reduce visual motion, disable decorative animations, and adapt for screen readers [docs/ACCESSIBILITY.md:5-25]().

```mermaid
graph TD
    Startup["Startup Config Load"] --> EnvCheck{"NO_ANIMATIONS Set?"}
    EnvCheck -->|Yes| ForceLowMotion["Force low_motion = true & fancy_animations = false"]
    EnvCheck -->|No| ReadSettings["Read ~/.codewhale/settings.toml"]
    ReadSettings --> ApplyState["Configure TUI Render Flags"]
    ApplyState --> ASCIIState{"CODEWHALE_ASCII_SAFE=1?"}
    ASCIIState -->|Yes| RenderASCII["Strip Unicode Box-Drawing and Glyphs"]
    ASCIIState -->|No| RenderUnicode["Render Full Unicode UI"]

    subgraph CodeEntitySpace
        ForceLowMotion
        ReadSettings
        ApplyState
        RenderASCII
        RenderUnicode
    end

    subgraph NaturalLanguageSpace
        Startup
        EnvCheck
        ASCIIState
    end
```
*Figure 2: Natural Language Space to Code Entity Space mapping for startup accessibility and environment override handling.*

Sources: `[docs/ACCESSIBILITY.md:10-25]`, `[docs/ACCESSIBILITY.md:55-82]()`

---

## 5. Color Contrast Enforcement and WCAG Compliance

To guarantee readability across terminal emulators, the rendering engine enforces contrast limits during cell drawing and palette validation [docs/ACCESSIBILITY.md:26-54]().

- **Draw-Time Enforcement**: `enforce_cell_contrast` lifts text cells to achieve a minimum 4.5:1 contrast ratio against background surfaces [docs/ACCESSIBILITY.md:31-33](). Community presets (Catppuccin, Tokyo Night, Dracula, etc.) are exempt as pre-tuned themes [docs/ACCESSIBILITY.md:33-36]().
- **Theme Audits**: Routine checks via `theme_contrast_violations` validate body text at 4.5:1 and secondary status/warning roles at 3:1 [docs/ACCESSIBILITY.md:37-43]().
- **Terminal Exemption**: Transparent `Terminal` themes rely on host terminal color configurations and skip programmatic color measurement (`theme_uses_terminal_owned_surfaces`) [docs/ACCESSIBILITY.md:44-48]().

Sources: `[docs/ACCESSIBILITY.md:26-54]()`

---

# Page: Agent Engine

# Agent Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tests/test_cases_13.rs](crates/tui/src/core/engine/tests/test_cases_13.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/tool_catalog/tests.rs](crates/tui/src/core/engine/tool_catalog/tests.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/todo_snapshot.rs](crates/tui/src/todo_snapshot.rs)
- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)
- [docs/zh_hans/FLEET.md](docs/zh_hans/FLEET.md)
- [docs/zh_hans/SUBAGENTS.md](docs/zh_hans/SUBAGENTS.md)
- [docs/zh_hans/TOOL_LIFECYCLE.md](docs/zh_hans/TOOL_LIFECYCLE.md)

</details>



## Purpose and Scope

The Agent Engine is the core orchestration layer of Codewhale, running as a background task to process AI interactions, manage tool execution, enforce security policies, coordinate subagents, and maintain context boundaries without blocking the Terminal UI (`[crates/tui/src/core/engine.rs:1-9]`). 

As a parent page, this document provides a high-level conceptual overview of the engine subsystems. For granular technical details, implementation specifics, and control flows, refer to the child pages:
- [Turn Loop and Engine Operations](#4.1)
- [Prompts, Context and Compaction](#4.2)
- [Approvals, Policy and Sandboxing](#4.3)
- [Subagents and Delegation](#4.4)
- [Snapshots, Undo and Receipts](#4.5)

---

## High-Level Architecture

The engine bridges natural language user intent from the TUI or headless entrypoints with concrete code entity executions across the workspace.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent[""User Prompt / Intent""]
    end

    subgraph "Code Entity Space"
        EngineStruct[""Engine Struct crates/tui/src/core/engine.rs""]
        TurnLoop[""Turn Loop crates/tui/src/core/engine/turn_loop.rs""]
        SubAgentMgr[""SubAgentManager crates/tui/src/tools/subagent/mod.rs""]
        ExecPolicy[""Exec Policy codewhale_execpolicy""]
    end

    UserIntent --> EngineStruct
    EngineStruct --> TurnLoop
    TurnLoop --> SubAgentMgr
    TurnLoop --> ExecPolicy
```
*Sources: `[crates/tui/src/core/engine.rs:1-15]`, `[crates/tui/src/core/engine/turn_loop.rs:1-10]`, `[crates/tui/src/tools/subagent/mod.rs:1-12]`*

---

## Core Subsystems Overview

### 4.1. Turn Loop and Engine Operations
The engine operates via an asynchronous event loop that processes `Op` messages and emits `Event` objects through bounded channels (`ENGINE_OP_CHANNEL_CAPACITY`) (`[crates/tui/src/core/engine.rs:91]`). The core loop handles request construction, streaming events from language models, tool planning, capacity checkpoints, and loop termination (`[crates/tui/src/core/engine/turn_loop.rs:1-8]`).

For details, see [Turn Loop and Engine Operations](#4.1).

```mermaid
graph TD
    OpInput[""Op Channel""] --> TurnEngine[""Engine::run_turn""]
    TurnEngine --> StreamHandler[""StreamOutcome""]
    StreamHandler --> EventOutput[""Event Channel""]
```
*Sources: `[crates/tui/src/core/engine.rs:80-85]`, `[crates/tui/src/core/engine/turn_loop.rs:132-167]`*

---

### 4.2. Prompts, Context and Compaction
Context management monitors token utilization and context pressure thresholds (`[crates/tui/src/core/engine.rs:106-119]`). When token pressure reaches critical levels, the engine triggers auto-compaction and compaction steps to preserve the survival contract and maintain session viability (`[crates/tui/src/core/engine/turn_loop.rs:8]` ).

For details, see [Prompts, Context and Compaction](#4.2).

*Sources: `[crates/tui/src/core/engine.rs:106-119]`, `[crates/tui/src/core/engine/turn_loop.rs:8]`*

---

### 4.3. Approvals, Policy and Sandboxing
Execution safety relies on an execution policy engine (`codewhale_execpolicy`) and approval modes (`Ask`, `Auto-Review`, `Full Access`) (`[crates/tui/src/core/engine.rs:19]`, `[crates/codewhale_config/src/lib.rs]` ). Tool calls that require higher privileges or workspace mutations pass through sandboxing layers and approval queues.

For details, see [Approvals, Policy and Sandboxing](#4.3).

*Sources: `[crates/tui/src/core/engine.rs:18-20]`, `[crates/tui/src/core/engine.rs:66-67]`*

---

### 4.4. Subagents and Delegation
Delegation is managed by the `SubAgentManager` (`[crates/tui/src/tools/subagent/mod.rs]`), which spawns background workers with filtered toolsets and role-based permissions (`FleetRole`) (`[crates/tui/src/tools/subagent/mod.rs:54-59]`). Subagents inherit workspace context, communicate via mailboxes, and report completions back to the parent turn loop.

For details, see [Subagents and Delegation](#4.4).

```mermaid
graph TD
    ParentTurn[""Parent Turn Loop""] -->|""agent tool""| SubMgr[""SubAgentManager""]
    SubMgr -->|""Spawn Worker""| ChildHost[""Child Engine Host""]
    ChildHost -->|""Completion Inbox""| ParentTurn
```
*Sources: `[crates/tui/src/tools/subagent/mod.rs:54-60]`, `[docs/SUBAGENTS.md:20-30]`*

---

### 4.5. Snapshots, Undo and Receipts
To ensure auditability and recovery, the engine captures workspace snapshots before destructive turns (`WorkspaceSnapshotRef`) (`[crates/tui/src/core/engine.rs:42]`). Post-turn operations record state snapshots, generate execution receipts, and enable turn reversion or transaction undos (`[crates/tui/src/core/engine.rs:88]`).

For details, see [Snapshots, Undo and Receipts](#4.5).

*Sources: `[crates/tui/src/core/engine.rs:42]`, `[crates/tui/src/core/engine.rs:88]`*

---

# Page: Turn Loop and Engine Operations

# Turn Loop and Engine Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/authority/auto_review.rs](crates/tui/src/core/authority/auto_review.rs)
- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/context.rs](crates/tui/src/core/engine/context.rs)
- [crates/tui/src/core/engine/dispatch.rs](crates/tui/src/core/engine/dispatch.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tests/test_cases_13.rs](crates/tui/src/core/engine/tests/test_cases_13.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/tool_catalog/tests.rs](crates/tui/src/core/engine/tool_catalog/tests.rs)
- [crates/tui/src/core/engine/tool_preparation.rs](crates/tui/src/core/engine/tool_preparation.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/todo_snapshot.rs](crates/tui/src/todo_snapshot.rs)
- [crates/tui/src/tools/approval_cache.rs](crates/tui/src/tools/approval_cache.rs)
- [crates/tui/src/tools/approval_summary.rs](crates/tui/src/tools/approval_summary.rs)
- [crates/tui/src/tools/arg_repair.rs](crates/tui/src/tools/arg_repair.rs)
- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [crates/tui/src/tui/approval/policy.rs](crates/tui/src/tui/approval/policy.rs)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)
- [docs/zh_hans/FLEET.md](docs/zh_hans/FLEET.md)
- [docs/zh_hans/SUBAGENTS.md](docs/zh_hans/SUBAGENTS.md)
- [docs/zh_hans/TOOL_LIFECYCLE.md](docs/zh_hans/TOOL_LIFECYCLE.md)

</details>



## Purpose and Scope

This document details the core agent execution engine of Codewhale. The engine runs as an asynchronous background task, communicating with the CLI and Terminal UI (TUI) via bounded channels (`tokio::sync::mpsc`). This architecture ensures a non-blocking UI during LLM API streaming, enables real-time tool execution orchestration, and provides robust cancellation support and error recovery.

The scope encompasses the `Engine` struct coordination, the `Op`/`Event` message protocol, the streaming turn loop (`turn_loop.rs`), tool dispatch and deferred catalog management (`dispatch.rs`, `tool_catalog.rs`), context budgeting (`context.rs`), and runtime lifecycle controls (heartbeats, cancellation tokens, and supervision) [crates/tui/src/core/engine.rs:1-15]().

---

## Engine Architecture and Control Plane

The core engine coordinates model interactions, tool execution, subagent lifecycles, and policy checks away from the main UI thread. It operates using an asynchronous worker pattern spawned via supervisor helpers [crates/tui/src/core/engine.rs:3-8].

```mermaid
graph TD
    subgraph "UI/CLI Thread"
        A["AppState / CLI Command"] -->|Sends Op| B["mpsc::Sender<Op>"]
        E["mpsc::Receiver<Event>"] -->|Handles Event| F["TUI Frame / Render"]
    end

    subgraph "Background Engine Task [crates/tui/src/core/engine.rs]"
        B -->|Receives Op| C["Engine::run"]
        C -->|Executes Turn Loop| D["run_turn [crates/tui/src/core/engine/turn_loop.rs]"]
        D -->|Invokes Tool Dispatch| G["dispatch.rs / tool_catalog.rs"]
        D -->|Assembles Context| H["context.rs / Compaction"]
        C -->|Emits Event| E
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Engine Background Task and Control Plane Data Flow.*

### Engine Channel Bounds
Communication between the application shell and the engine uses bounded channels to prevent memory exhaustion under high-throughput LLM streaming or intensive subagent generation [crates/tui/src/core/engine.rs:91-102]:
- `ENGINE_OP_CHANNEL_CAPACITY`: `32` (Operation queue capacity).
- `SUBAGENT_COMPLETION_CHANNEL_CAPACITY`: `256` (Sub-agent completion inbox).
- `MCP_BOOT_CHANNEL_CAPACITY`: `64` (MCP session-boot progress channel).

Sources: `[crates/tui/src/core/engine.rs:1-105]()`

---

## Op and Event Protocol

The engine uses a command-response protocol defined by the `Op` (operations requested by the UI/CLI) and `Event` (notifications emitted by the engine) types [crates/tui/src/core/engine.rs:81-85].

| Protocol Type | Role | Key Variants / Data Carried |
|---|---|---|
| `Op` | Commands sent to the engine | `TurnSpec`, `SessionContextBudget`, `McpManagerUpdate`, `ProviderRuntimeStatus`, `SessionSnapshot` [crates/tui/src/core/engine.rs:82-85] |
| `Event` | Notifications emitted by the engine | `Event::AgentList`, streaming text deltas, tool execution updates, turn completion status, error envelopes [crates/tui/src/core/engine.rs:81] |

Sources: `[crates/tui/src/core/engine.rs:81-85]()`

---

## The Streaming Turn Loop

The main execution loop for a single LLM turn is housed in `crates/tui/src/core/engine/turn_loop.rs`. It manages request construction, streaming event consumption, tool invocation batching, capacity checkpoints, and loop termination [crates/tui/src/core/engine/turn_loop.rs:1-7].

```mermaid
graph TD
    Start["Engine::run_turn"] --> Prep["PreparePrimaryTurnRequest [codewhale_core]"]
    Prep --> Stream["Stream Chat Completion [ModelClient]"]
    Stream --> Parse["Parse Stream Events & Accumulate Deltas"]
    Parse --> CheckStop{"Stop Reason?"}
    
    CheckStop -->|Tool Calls Requested| Plan["Plan Tool Calls [plan_tool_calls]"]
    Plan --> Gate["Approval & Sandbox Policy Checks"]
    Gate --> Exec["Execute Tool Batch [ToolRegistry]"]
    Exec --> Feed["Feed Tool Results Back to Session"]
    Feed --> Stream
    
    CheckStop -->|Complete / Stop| End["Finalize Turn & Emit Event::TurnFinished"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Streaming Turn Loop Execution Flow.*

### TurnLoopProgress State Machine
The turn loop tracks execution state within the private `TurnLoopProgress` bookkeeping struct [crates/tui/src/core/engine/turn_loop.rs:35-56]:
- **Budgets & Retries**: Tracks `ToolCallBudget`, `stream_retry_budget`, and `empty_stop_retries` [crates/tui/src/core/engine/turn_loop.rs:47-53].
- **Fleet Denials**: Manages `fleet_denial_guard` to intercept repeated permission denial loops without progress [crates/tui/src/core/engine/turn_loop.rs:46].
- **Steers & Resumes**: Handles `pending_steers` injected mid-stream and typed `pending_resume` operations [crates/tui/src/core/engine/turn_loop.rs:74, 153].

Sources: `[crates/tui/src/core/engine/turn_loop.rs:1-167]()`

---

## Tool Dispatch, Deferred Catalogs, and Safety Gates

Tool execution is governed by catalog policies and permission checks implemented across `dispatch.rs` and `tool_catalog.rs` [crates/tui/src/core/engine/dispatch.rs:1-15, crates/tui/src/core/engine/tool_catalog.rs:1-7].

### Eager vs. Deferred Tool Surface
To optimize context consumption, turns initialize with a minimal set of default active native tools (`DEFAULT_ACTIVE_NATIVE_TOOLS`), while specialized or advanced capabilities are deferred and discoverable via `tool_search` [crates/tui/src/core/engine/tool_catalog.rs:52-64].

The default active tools include [docs/TOOL_SURFACE.md:22-38]:
1. `read`, `write`, `edit` [docs/TOOL_SURFACE.md:24-26]
2. `file_search`, `bash` [docs/TOOL_SURFACE.md:27-28]
3. `agent`, `workflow` [docs/TOOL_SURFACE.md:29-30]
4. `todo_write`, `create_goal`, `get_goal`, `update_goal` [docs/TOOL_SURFACE.md:31-34]
5. `task_shell_wait`, `load_skill`, `tool_search` [docs/TOOL_SURFACE.md:35-37]

### Fleet Denial Guard
When operating under a Fleet authority envelope, the `FleetDenialGuard` monitors permission rejections. After repeated denials without new evidence, it triggers a strategy switch notification or a final report-only response mode to prevent infinite rejection loops [crates/tui/src/core/engine/dispatch.rs:70-86].

Sources: `[crates/tui/src/core/engine/dispatch.rs:70-156]`, `[crates/tui/src/core/engine/tool_catalog.rs:52-156]`, `[docs/TOOL_SURFACE.md:20-64]()`

---

## Context Assembly and Budgeting

Context management is implemented in `crates/tui/src/core/engine/context.rs`. It provides context budgeting, pressure detection, and text summarization to keep token counts within route limits [crates/tui/src/core/engine/context.rs:1-6].

### Context Pressure Thresholds
The engine monitors context window consumption and issues escalating warnings when capacity approaches critical limits [crates/tui/src/core/engine.rs:106-119]:
- **Warning Threshold**: Triggers recommendations to compact context or narrow scope [crates/tui/src/core/engine.rs:111-115].
- **Critical Threshold**: Instructs the agent to immediately halt scope expansion and execute `/compact` [crates/tui/src/core/engine.rs:107-110].

### Tool Result Views and Recovery References
Large tool outputs are summarized for model context view (`ToolResultContextView`), while full outputs are stored in session artifacts referenced via `artifact_id` and spillover paths for later retrieval via `retrieve_tool_result` [crates/tui/src/core/engine/context.rs:24-75].

Sources: `[crates/tui/src/core/engine.rs:106-119]`, `[crates/tui/src/core/engine/context.rs:1-75]()`

---

## Heartbeat, Cancellation, and Error Taxonomies

The engine relies on Tokio primitives for asynchronous lifecycle control:
- **Cancellation**: Each engine run and background child task is bound to a `CancellationToken` [crates/tui/src/core/engine.rs:25], enabling immediate interruption of active LLM streams and tool execution batches.
- **Supervision**: Tasks are spawned via `spawn_supervised` to ensure panic isolation and structured teardown [crates/tui/src/core/engine.rs:63].
- **Error Taxonomy**: Stream failures are classified by severity (`ErrorSeverity`) and category (`ErrorCategory`), producing structured `ErrorEnvelope` objects that control retry behavior and UI error card presentation [crates/tui/src/core/engine.rs:32].

Sources: `[crates/tui/src/core/engine.rs:25-64]`

---

# Page: Prompts, Context and Compaction

# Prompts, Context and Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codewhale/constitution.json](.codewhale/constitution.json)
- [crates/core/src/fragments.rs](crates/core/src/fragments.rs)
- [crates/tui/src/commands/groups/core/anchor.rs](crates/tui/src/commands/groups/core/anchor.rs)
- [crates/tui/src/compaction.rs](crates/tui/src/compaction.rs)
- [crates/tui/src/compaction/SURVIVAL_CONTRACT.md](crates/tui/src/compaction/SURVIVAL_CONTRACT.md)
- [crates/tui/src/compaction/fixtures/matrix.json](crates/tui/src/compaction/fixtures/matrix.json)
- [crates/tui/src/compaction/last_round.rs](crates/tui/src/compaction/last_round.rs)
- [crates/tui/src/compaction/tests.rs](crates/tui/src/compaction/tests.rs)
- [crates/tui/src/compaction/validate_survival_contract.mjs](crates/tui/src/compaction/validate_survival_contract.mjs)
- [crates/tui/src/context_report.rs](crates/tui/src/context_report.rs)
- [crates/tui/src/fleet/files.rs](crates/tui/src/fleet/files.rs)
- [crates/tui/src/fs_confined.rs](crates/tui/src/fs_confined.rs)
- [crates/tui/src/project_context.rs](crates/tui/src/project_context.rs)
- [crates/tui/src/project_context/constitution.rs](crates/tui/src/project_context/constitution.rs)
- [crates/tui/src/project_context/types.rs](crates/tui/src/project_context/types.rs)
- [crates/tui/src/project_context_cache.rs](crates/tui/src/project_context_cache.rs)
- [crates/tui/src/prompts.rs](crates/tui/src/prompts.rs)
- [crates/tui/src/prompts/text.rs](crates/tui/src/prompts/text.rs)
- [crates/tui/src/repo_law.rs](crates/tui/src/repo_law.rs)
- [crates/tui/src/runtime_handoff.rs](crates/tui/src/runtime_handoff.rs)
- [crates/tui/src/session_peek.rs](crates/tui/src/session_peek.rs)
- [crates/tui/src/skills/mod.rs](crates/tui/src/skills/mod.rs)
- [crates/tui/src/skills/tests.rs](crates/tui/src/skills/tests.rs)
- [crates/tui/src/tools/schema_sanitize.rs](crates/tui/src/tools/schema_sanitize.rs)
- [crates/tui/src/tools/skill.rs](crates/tui/src/tools/skill.rs)
- [crates/tui/src/tools/todo.rs](crates/tui/src/tools/todo.rs)
- [crates/tui/src/tui/app/status.rs](crates/tui/src/tui/app/status.rs)
- [crates/tui/src/tui/ui/compaction_flow.rs](crates/tui/src/tui/ui/compaction_flow.rs)

</details>



## Purpose and Scope

This page details the implementation of Codewhale's system prompt composition engine, project-specific context and constitution loading, diagnostic context source mapping, token budgeting limits, and the conversation compaction engine with its survival contract. It bridges the natural language semantics of agent instructions with the core Rust types, modules, and functions that assemble and optimize the agent's context window.

---

## 1. System Prompt Composition and Layering

System prompts in Codewhale are assembled dynamically from composable layers loaded at compile time and configured per-session via [`PromptSessionContext`] [crates/tui/src/prompts.rs:22-64](). Keeping constitutional text in a single source module ([`crates/tui/src/prompts/text.rs`] [crates/tui/src/prompts/text.rs:1-12]()) ensures that prompt adjustments remain single-file operations while preserving byte-stable prefix hashes for KV-cache reuse.

The runtime prompt structure enforces a strict ordering where immutable foundation law precedes volatile session context:
1. **Constitution Core**: Task execution, tool use rules, output format, and sub-agent sentinel protocols (`BASE_PROMPT`) [crates/tui/src/prompts/text.rs:43-110]().
2. **Language Law**: Directives requiring user-facing prose and `reasoning_content` to mirror the latest user language (`LANGUAGE_PROMPT`) [crates/tui/src/prompts/text.rs:117-133]().
3. **Approval Policy Overlays**: Runtime metadata detailing permission boundaries.
4. **Project Context & Constitution**: Repository instructions and local rules.
5. **Ambient Skills Index**: Budget-capped routing metadata for local and plugin skills.
6. **Runtime Templates**: Compaction relay templates, memory blocks, and recovery hints (`recovery_hint`) [crates/tui/src/prompts.rs:48-53]().

### Title: System Prompt Assembly Architecture
```mermaid
graph TD
    A["PromptSessionContext"] -->|Passes metadata| B["system_prompt_for_mode_with_context_skills_and_session"]
    C["text::BASE_PROMPT"] -->|Constitutional Core| B
    D["text::LANGUAGE_PROMPT"] -->|Language Mirroring Law| B
    E["project_context::load_project_context_with_parents"] -->|Repo Instructions & Rules| B
    F["skills::render_skills_block"] -->|Ambient Skill Index| B
    B -->|Assembles SystemPrompt| G["CodewhaleClient / Model Request"]
```
Sources: [crates/tui/src/prompts.rs:1-83](), [crates/tui/src/prompts/text.rs:1-133]()

---

## 2. Project Context, Instructions and Constitution

Project-specific instructions are discovered and loaded through a prioritized hierarchy of documentation and constraint files. Codewhale separates foreign compatibility instruction sets from its native repository law.

The canonical cross-agent instruction files are evaluated in priority order via [`PROJECT_CONTEXT_FILES`] [crates/tui/src/project_context.rs:43-49]():
- `AGENTS.md` (Canonical, highest priority cross-agent instruction file)
- `.claude/instructions.md`
- `CLAUDE.md`
- `.codewhale/instructions.md`
- `.deepseek/instructions.md` (Legacy fallback)

Foreign agent formats (`ForeignInstructionFormat`) such as Cursor, Cline, Windsurf, Gemini, Copilot, and Muse are explicitly gated [crates/tui/src/project_context.rs:56-65](). They are only loaded when explicitly opted into via [`ForeignInstructionImports::from_config`] [crates/tui/src/project_context.rs:151-171]() to prevent injection vulnerabilities from foreign instruction files present in untrusted checkouts.

Sources: [crates/tui/src/project_context.rs:1-129]()

---

## 3. Context Reports, Sources and Budgeting

To prevent context window overflow and provide transparent diagnostics, Codewhale calculates estimated token usage across distinct prompt sources via [`PromptSourceMap`] [crates/tui/src/context_report.rs:34-51]() and [`PromptContext`] [crates/tui/src/context_report.rs:58-68](). 

### Token Budgeting Formulas

The ambient skill index budget scales dynamically with the route's context window through [`skills_prompt_budget_chars`] [crates/tui/src/skills/mod.rs:84-98]():
- **Context Share**: Defaulting to `SKILL_BUDGET_CONTEXT_PERCENT = 5` percent of the total window.
- **Token Density**: Assumes `SKILL_BUDGET_CHARS_PER_TOKEN = 4` characters per token.
- **Floors & Ceilings**: Bounded between `MIN_AVAILABLE_SKILLS_CHARS` (2,400 chars) and `MAX_AVAILABLE_SKILLS_CHARS_CEILING` (40,000 chars) to prevent small windows from starving work and large windows from wasting routing capacity.

```rust
pub const fn skills_prompt_budget_chars(window_tokens: Option<u32>) -> usize {
    let window = match window_tokens {
        Some(tokens) if tokens > 0 => tokens as u64,
        _ => SKILL_BUDGET_DEFAULT_WINDOW_TOKENS as u64,
    };
    let chars = window * SKILL_BUDGET_CHARS_PER_TOKEN * SKILL_BUDGET_CONTEXT_PERCENT / 100;
    let chars = chars as usize;
    if chars < MIN_AVAILABLE_SKILLS_CHARS {
        MIN_AVAILABLE_SKILLS_CHARS
    } else if chars > MAX_AVAILABLE_SKILLS_CHARS_CEILING {
        MAX_AVAILABLE_SKILLS_CHARS_CEILING
    } else {
        chars
    }
}
```
Sources: [crates/tui/src/skills/mod.rs:52-98](), [crates/tui/src/context_report.rs:34-77]()

---

## 4. Conversation Compaction and Survival Contract

When long conversations approach token thresholds, Codewhale triggers automatic or manual conversation compaction (`/compact`) managed by [`CompactionConfig`] [crates/tui/src/compaction.rs:37-67](). 

Compaction is driven purely by token thresholds rather than message counts, targeting the exact point where prefix-cache rewriting yields optimal efficiency [crates/tui/src/compaction.rs:28-35](). 

### Compaction Structures and Data Flow

- **[`CompactionConfig`]**: Holds parameters including `token_threshold`, `model`, `image_input`, `cache_summary`, `focus`, `workspace`, `summary_instructions`, and `retained_user_message_tokens` [crates/tui/src/compaction.rs:37-67]().
- **[`PreparedCompactionEnvelope`]**: Carries host-prepared configuration from compaction eligibility through replacement history commit, encapsulating `session_id`, `tools`, `reasoning_effort`, `image_cap`, and an optional [`CompactionNoticeSink`] [crates/tui/src/compaction.rs:95-126]().
- **Survival Contract**: Implemented in [`crates/tui/src/compaction/last_round.rs`] [crates/tui/src/compaction.rs:17-26](), this contract governs what must survive compaction. It preserves pinned anchors (`pinned_anchors_text`), recent user messages, and active blocker states so that a newly summarized session retains critical context.

### Title: Compaction and Survival Contract Pipeline
```mermaid
graph TD
    A["Engine Turn Loop / Token Threshold Exceeded"] -->|Configures| B["CompactionConfig"]
    B -->|PreparedCompactionEnvelope| C["last_round::inspect_compaction_keep"]
    C -->|Retains Pinned Anchors & Recent Turns| D["Summarizer Model Call"]
    D -->|Delivers Progress via CompactionNoticeSink| E["TUI Status / Notice Sink"]
    D -->|Writes Checkpoint Artifact| F[".codewhale/handoff.md"]
    D -->|Replaces History Block| G["Compressed Conversation History"]
```
Sources: [crates/tui/src/compaction.rs:28-152](), [crates/tui/src/compaction/last_root.rs:1-26]()

---

# Page: Approvals, Policy and Sandboxing

# Approvals, Policy and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/execpolicy/src/bash_arity.rs](crates/execpolicy/src/bash_arity.rs)
- [crates/execpolicy/src/command_safety.rs](crates/execpolicy/src/command_safety.rs)
- [crates/execpolicy/src/lib.rs](crates/execpolicy/src/lib.rs)
- [crates/execpolicy/src/matcher.rs](crates/execpolicy/src/matcher.rs)
- [crates/execpolicy/src/shell_expand.rs](crates/execpolicy/src/shell_expand.rs)
- [crates/execpolicy/src/toml_rules.rs](crates/execpolicy/src/toml_rules.rs)
- [crates/execpolicy/tests/redirection_policy.rs](crates/execpolicy/tests/redirection_policy.rs)
- [crates/execpolicy/tests/shell_parse_policy.rs](crates/execpolicy/tests/shell_parse_policy.rs)
- [crates/tui/src/core/engine/approval.rs](crates/tui/src/core/engine/approval.rs)
- [crates/tui/src/core/engine/tool_execution.rs](crates/tui/src/core/engine/tool_execution.rs)
- [crates/tui/src/core/engine/tool_setup.rs](crates/tui/src/core/engine/tool_setup.rs)
- [crates/tui/src/sandbox/mod.rs](crates/tui/src/sandbox/mod.rs)
- [crates/tui/src/sandbox/policy.rs](crates/tui/src/sandbox/policy.rs)
- [crates/tui/src/sandbox/process_hardening.rs](crates/tui/src/sandbox/process_hardening.rs)
- [crates/tui/src/sandbox/seccomp.rs](crates/tui/src/sandbox/seccomp.rs)
- [crates/tui/src/shell_dispatcher.rs](crates/tui/src/shell_dispatcher.rs)
- [crates/tui/src/tools/codemode.rs](crates/tui/src/tools/codemode.rs)
- [crates/tui/src/tools/diagnostics.rs](crates/tui/src/tools/diagnostics.rs)
- [crates/tui/src/tools/mod.rs](crates/tui/src/tools/mod.rs)
- [crates/tui/src/tools/registry.rs](crates/tui/src/tools/registry.rs)
- [crates/tui/src/tools/registry/tests.rs](crates/tui/src/tools/registry/tests.rs)
- [crates/tui/src/workspace_trust.rs](crates/tui/src/workspace_trust.rs)
- [docs/ENVIRONMENTS.md](docs/ENVIRONMENTS.md)
- [docs/LIVE_SMOKE.md](docs/LIVE_SMOKE.md)
- [docs/zh_hans/ENVIRONMENTS.md](docs/zh_hans/ENVIRONMENTS.md)

</details>



This section covers the security, validation, permission gating, and sandboxing infrastructure in Codewhale. It details how tool executions are intercepted, evaluated against granular rulesets (`execpolicy`), cached via approval receipts, reviewed automatically, and confined using operating-system-level sandboxes (`seatbelt`, `bubblewrap`, `seccomp`), workspace trust checks, and network policies.

---

## 1. Approval Handshake, Requests, and Caching

When a tool requires explicit validation before execution, the agent engine pauses its turn loop and enters an approval handshake. The mechanics are coordinated between `Engine` and `ToolRegistry`.

The engine invokes approval flows via `await_tool_approval` [crates/tui/src/core/engine/approval.rs:()], which produces an `ApprovalResult` (`Approved`, `Denied`, `TimedOut`, or `RetryWithPolicy`). Decisions are tracked using `ApprovalDecision` types which record the decider and any persistent grant references (`GrantRef`) [crates/tui/src/core/engine/approval.rs:41-66].

```mermaid
graph TD
    subcode["Code Entity Space"]
    TR["ToolRegistry::execute_full"] --> ET["enforce_tool_authority"]
    ET --> ENG["Engine::await_tool_approval"]
    ENG --> ADR["ApprovalDecision::Approved"]
    ENG --> DDC["ApprovalDecision::Denied"]
    ADR --> CAR["Engine::commit_approval_receipt"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
    class TR,ET,ENG,ADR,DDC,CAR default;
```
*Figure 1: Tool execution verification and approval lifecycle flow.*

Sources: `crates/tui/src/core/engine/approval.rs`, `crates/tui/src/tools/registry.rs`

Approved decisions generate `ApprovalReceipt` structures that are appended via `commit_approval_receipt` to durable log storage, securing an audit trail for the current session ID [crates/tui/src/core/engine/approval.rs:141-182].

Sources: `crates/tui/src/core/engine/approval.rs`, `crates/tui/src/tools/approval_cache.rs`

---

## 2. Execution Policy Engine and Arity-Aware Rules

The `execpolicy` crate provides pre-execution checks and rule matching for shell commands and tool arguments [crates/execpolicy/src/lib.rs:()].

Policies are structured via `Ruleset` layers (`RulesetLayer::BuiltinDefault`, `RulesetLayer::Agent`, `RulesetLayer::User`) [crates/execpolicy/src/lib.rs:21-41]. Each ruleset includes `trusted_prefixes`, `denied_prefixes`, and `ask_rules` (typed `ToolAskRule` entries) [crates/execpolicy/src/lib.rs:31-41]. 

To evaluate whether a shell command matches a prefix rule without breaking on flag variations (e.g., matching `git status` against `git status -s` or `git status --porcelain`), Codewhale uses an arity dictionary (`COMMAND_ARITY`) defined in `command_safety.rs` [crates/execpolicy/src/command_safety.rs:39-41]. 

```mermaid
graph TD
    subcode2["Code Entity Space"]
    CMD["CommandSpec::shell"] --> SE["shell_expand::expand"]
    SE --> CS["command_safety::classify_command"]
    CS --> MAT["matcher::evaluate_rules"]
    MAT --> ACT["PermissionAction::Allow / Ask / Deny"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
    class CMD,SE,CS,MAT,ACT default;
```
*Figure 2: Shell command expansion and policy matching pipeline.*

Sources: `crates/execpolicy/src/lib.rs`, `crates/execpolicy/src/command_safety.rs`, `crates/execpolicy/src/shell_expand.rs`

The shell expansion module (`shell_expand.rs`) tokenizes command lines using POSIX word-splitting conventions and unrolls nested command wrappers (`sudo`, `env`, `nice`, `timeout`) so deny rules cannot be bypassed by metacharacters or substitutions [crates/execpolicy/src/shell_expand.rs:1-174].

Sources: `crates/execpolicy/src/lib.rs`, `crates/execpolicy/src/shell_expand.rs`, `crates/execpolicy/src/command_safety.rs`

---

## 3. Auto-Review and Gated Evaluation

Codewhale supports automated review mechanisms to inspect diffs and proposed changes prior to final settlement. Auto-review hooks integrate into the turn loop and review tools (`ReviewOutput`) [crates/tui/src/tools/review.rs:()], enforcing code quality checks and identifying policy deviations.

When enabled, model-generated patches pass through verification steps managed by `ToolRegistry` and specific review rules, ensuring that changes conform to project guidelines before being committed to the working tree.

Sources: `crates/tui/src/tools/review.rs`, `crates/tui/src/tools/registry.rs`

---

## 4. OS Sandboxing: Seatbelt, Bubblewrap, and Seccomp

Command executions that require isolation are wrapped in OS-native sandboxes via `SandboxManager` and `CommandSpec` [crates/tui/src/sandbox/mod.rs:28-36]. 

The runtime selects backends based on the host operating system:
* **macOS**: Utilizes Seatbelt (`sandbox-exec`) when probes succeed [crates/tui/src/sandbox/mod.rs:11-12].
* **Linux**: Uses `bubblewrap` (`bwrap`) by default when installed and namespaces are available, with process hardening and optional seccomp filters [crates/tui/src/sandbox/mod.rs:13-17].
* **Windows**: Restricts execution via Job Objects for process-tree containment [crates/tui/src/sandbox/mod.rs:21-24].

Public sandbox backends are exposed via `PUBLIC_SANDBOX_BACKENDS` for documentation and web fact generation [crates/tui/src/sandbox/mod.rs:69-72].

Sources: `crates/tui/src/sandbox/mod.rs`, `crates/tui/src/sandbox/policy.rs`, `crates/tui/src/sandbox/bwrap.rs`, `crates/tui/src/sandbox/seatbelt.rs`

---

## 5. Workspace Trust and Network Policy

Workspace trust rules determine whether a repository is safe to interact with under full permissions or if restricted execution modes must be applied. Un-trusted workspaces force stricter prompt requirements or read-only operational boundaries.

Network access is regulated via `NetworkPolicyAmendment` definitions [crates/execpolicy/src/lib.rs:15], which allow fine-grained control over outbound requests made by web search, fetch tools, and extensions.

Sources: `crates/tui/src/workspace_trust.rs`, `crates/execpolicy/src/lib.rs`

---

# Page: Subagents and Delegation

# Subagents and Delegation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tests/test_cases_13.rs](crates/tui/src/core/engine/tests/test_cases_13.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/tool_catalog/tests.rs](crates/tui/src/core/engine/tool_catalog/tests.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/todo_snapshot.rs](crates/tui/src/todo_snapshot.rs)
- [crates/tui/src/tools/subagent/budget_handback.rs](crates/tui/src/tools/subagent/budget_handback.rs)
- [crates/tui/src/tools/subagent/budget_handback_tests.rs](crates/tui/src/tools/subagent/budget_handback_tests.rs)
- [crates/tui/src/tools/subagent/completion_usage_tests.rs](crates/tui/src/tools/subagent/completion_usage_tests.rs)
- [crates/tui/src/tools/subagent/coord.rs](crates/tui/src/tools/subagent/coord.rs)
- [crates/tui/src/tools/subagent/coord/ledger.rs](crates/tui/src/tools/subagent/coord/ledger.rs)
- [crates/tui/src/tools/subagent/lifecycle.rs](crates/tui/src/tools/subagent/lifecycle.rs)
- [crates/tui/src/tools/subagent/lifecycle_tests.rs](crates/tui/src/tools/subagent/lifecycle_tests.rs)
- [crates/tui/src/tools/subagent/limits_tests.rs](crates/tui/src/tools/subagent/limits_tests.rs)
- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)
- [docs/zh_hans/FLEET.md](docs/zh_hans/FLEET.md)
- [docs/zh_hans/SUBAGENTS.md](docs/zh_hans/SUBAGENTS.md)
- [docs/zh_hans/TOOL_LIFECYCLE.md](docs/zh_hans/TOOL_LIFECYCLE.md)

</details>



This section covers Codewhale's sub-agent and delegation architecture, detailing how the engine spawns, manages, and coordinates concurrent worker agents (`FleetRole`) via `SubAgentManager`, enforces depth constraints and resource budgets, manages handback semantics, maintains coordination ledgers, and routes inter-agent mail.

Sources: `docs/SUBAGENTS.md:1-51]`, `crates/tui/src/tools/subagent/mod.rs:1-14`

---

## 1. `SubAgentManager` and Architecture

The core orchestration container for all delegated tasks is `SubAgentManager`, which maintains active worker runtimes, resident file leases, completion channels, and worker records for a given session.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Parent Agent Decision"] -->|Spawns Worker| B["Delegated Fleet Task"]
    end

    subgraph "Code Entity Space"
        C["Engine::run_turn"] -->|Invokes Tool| D["agent tool_spec"]
        D -->|Calls| E["SubAgentManager"]
        E -->|Manages State & Leases| F["SharedSubAgentManager"]
        F -->|Spawns & Tracks| G["AgentWorkerRecord"]
        G -->|Executes via| H["Engine (Child Host)"]
    end

    A -.-> C
    B -.-> G
```
*Diagram 1: Delegation Bridge from Natural Language Decision to Code Entity Sub-agent Execution.*

`SubAgentManager` tracks workers through thread-safe locks (`SharedSubAgentManager` wrapping an async `RwLock`), coordinates session-scoped namespaces, and enforces global maximum limits on active child agents.

- **`SubAgentManager` struct**: Manages workspace paths, active records, and state persistence roots `[crates/tui/src/tools/subagent/mod.rs:54-59]()`.
- **Global Resident Leases**: `RESIDENT_LEASES` maintains a process-wide tracking map (`file path -> agent_id`) for cache-aware resident sub-agents holding leases on files `[crates/tui/src/tools/subagent/mod.rs:150-152]()`.

Sources: `crates/tui/src/tools/subagent/mod.rs:54-162]`, `crates/tui/src/core/engine.rs:54-59`

---

## 2. Worker Lifecycle and Spawning

Sub-agents are instantiated via the model-facing `agent` tool. Every child run is assigned a `FleetRole` establishing its behavior posture (e.g., `general`, `explore`, `planner`, `reviewer`, `implement`, `test`, `advisor`, `custom`) `[docs/SUBAGENTS.md:76-86]()`.

```mermaid
graph TD
    subgraph "Lifecycle State Space"
        S1["SpawnRequested"] --> S2["WorkspacePrepared"]
        S2 --> S3["WorkerRunning"]
        S3 -->|Step/Token Bound Reached| S4["HandbackTriggered"]
        S4 --> S5["TerminalResultDelivered"]
        S3 -->|Explicit Cancel| S6["Cancelled"]
    end

    subgraph "Code Implementation"
        I1["SubAgentAssignment::new"] --> I2["prepare_child_workspace"]
        I2 --> I3["spawn_supervised"]
        I3 --> I4["Engine::run_turn loop"]
        I4 --> I5["budget_handback::run_handback_turn"]
    end

    S1 -.-> I1
    S2 -.-> I2
    S3 -.-> I3
    S4 -.-> I5
    S5 -.-> I5
```
*Diagram 2: Lifecycle Transitions Mapped to Underlying Code Implementations.*

### Spawning Rules and Depth Enforcement
Spawning obeys an absolute depth ceiling. The root session is depth 0, its direct child is depth 1, and a child at `max_spawn_depth` cannot spawn further descendants `[docs/SUBAGENTS.md:37-40]()`.
- **Depth check function**: `would_exceed_depth()` checks whether the current spawn depth breaches the maximum inheritance limit `[crates/tui/src/tools/subagent/limits_tests.rs:21-28]()`.
- **Authority clamping**: `ChildGrant::clamp` in `crates/tui/src/fleet/exact.rs` intersects every permission field with the narrower side, ensuring a sub-agent never widens its parent's posture `[docs/SUBAGENTS.md:98-108]()`.

Sources: `docs/SUBAGENTS.md:37-111]`, `crates/tui/src/tools/subagent/limits_tests.rs:6-38]`

---

## 3. Budgets, Timeouts, and Handback

To prevent runaway delegation, sub-agents operate under tight runtime bounds (`WorkerRuntimeProfile`). These limits include model step ceilings, wall-clock limits, and reserved token handback triggers.

```rust
pub struct WorkerRuntimeProfile {
    pub max_steps: u32,
    pub wall_time_secs: Option<u64>,
    pub wall_deadline_ms: Option<u64>,
    pub max_spawn_depth: u32,
    pub spawn_depth: u32,
    // ...
}
```
*Definition of worker runtime profiles governing execution limits.*

### Handback Semantics
When a sub-agent approaches its step or wall-time deadline, the engine carves off a reserved reserve turn (the handback turn) to serialize its work-in-progress, summarize findings, and safely checkpoint its state before termination.
- **Budget enforcement**: `resolve_max_steps` and `derive_child` ensure operator and inherited budgets strictly narrow downward `[crates/tui/src/tools/subagent/limits_tests.rs:62-80]()`.
- **Budget context reports**: `child_runtime_budget_context` constructs the system prompt context injection detailing remaining wall-time, step allocations, and checkpointing constraints `[crates/tui/src/tools/subagent/limits_tests.rs:83-95]()`.

Sources: `crates/tui/src/worker_profile.rs:81-84]`, `crates/tui/src/tools/subagent/limits_tests.rs:62-132]`

---

## 4. Coordination Ledger and Agent Mail

Sub-agents and their parent share a synchronization and messaging layer consisting of a coordination ledger (`CoordinationLedger`) and a direct inter-agent mailbox system (`Mailbox`).

### Coordination Ledger
The coordination ledger tracks claim scopes, decision records, and write ownership across concurrent workers to prevent conflicting file modifications.
- **Ledger structures**: `CoordinationLedger`, `WriteScopeClaim`, and `ReconciliationReceipt` coordinate claim tracking `[crates/tui/src/tools/subagent/coord.rs:92-95]()`.
- **Narrow Coordination Tools**: Tools such as `agents/list`, `agents/message`, `agents/followup`, `agents/interrupt`, `agents/coordinate`, and `agents/wait` wrap the underlying manager and ledger without exposing raw execution theater to the model `[crates/tui/src/tools/subagent/mod.rs:8-13]()`.

### Agent Mailbox (`Mailbox`)
The `Mailbox` system allows asynchronous message exchange between parent sessions and child workers, handling queue delivery and inbox bounds (`SUBAGENT_COMPLETION_CHANNEL_CAPACITY`) `[crates/tui/src/core/engine.rs:97-97]()`.
- **Mailbox Envelopes**: `MailboxEnvelope` and `MailboxMessage` define message transit structs `[crates/tui/src/tools/subagent/mailbox.rs]()`.

Sources: `crates/tui/src/tools/subagent/mod.rs:8-13]`, `crates/tui/src/tools/subagent/coord.rs:92-95]`, `crates/tui/src/core/engine.rs:92-97]`

---

## 5. Child Host Integration

A sub-agent executes by leveraging the primary engine turn-loop (`Engine::run_turn`) configured with a narrowed tool surface and restricted `ChildGrant` authority.

```rust
// Sub-agents run through the same Engine turn execution flow with a narrowed context
pub struct SubAgentRuntime {
    pub agent_id: String,
    pub parent_run_id: Option<String>,
    pub spawn_depth: u32,
    pub worker_profile: WorkerRuntimeProfile,
    // ...
}
```
*Child runtime specification executing within the engine harness.*

- **Completion Handling**: Child completion events are pushed back to the parent through the engine event channel (`SUBAGENT_COMPLETION_CHANNEL_CAPACITY`), waking the parent session for ingestion `[crates/tui/src/core/engine.rs:92-97]()`.
- **Detached Execution**: `detached: true` permits a sub-agent subtree to opt out of parent-turn cancellation propagation while retaining strict adherence to child budgets and host deadlines `[docs/SUBAGENTS.md:49-50]()`.

Sources: `docs/SUBAGENTS.md:22-28, 46-51]`, `crates/tui/src/core/engine.rs:54-97]`

---

# Page: Snapshots, Undo and Receipts

# Snapshots, Undo and Receipts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/artifacts.rs](crates/tui/src/artifacts.rs)
- [crates/tui/src/core/turn.rs](crates/tui/src/core/turn.rs)
- [crates/tui/src/lib.rs](crates/tui/src/lib.rs)
- [crates/tui/src/receipts.rs](crates/tui/src/receipts.rs)
- [crates/tui/src/receipts/tests.rs](crates/tui/src/receipts/tests.rs)
- [crates/tui/src/skills/frontmatter.rs](crates/tui/src/skills/frontmatter.rs)
- [crates/tui/src/skills/install.rs](crates/tui/src/skills/install.rs)
- [crates/tui/src/skills/package_digest.rs](crates/tui/src/skills/package_digest.rs)
- [crates/tui/src/snapshot/mod.rs](crates/tui/src/snapshot/mod.rs)
- [crates/tui/src/snapshot/paths.rs](crates/tui/src/snapshot/paths.rs)
- [crates/tui/src/snapshot/prune.rs](crates/tui/src/snapshot/prune.rs)
- [crates/tui/src/snapshot/repo.rs](crates/tui/src/snapshot/repo.rs)
- [crates/tui/src/tool_output_receipts.rs](crates/tui/src/tool_output_receipts.rs)
- [crates/tui/src/tools/review.rs](crates/tui/src/tools/review.rs)
- [crates/tui/src/tools/review_hunks.rs](crates/tui/src/tools/review_hunks.rs)
- [crates/tui/src/tools/review_pr.rs](crates/tui/src/tools/review_pr.rs)
- [crates/tui/src/tools/shell.rs](crates/tui/src/tools/shell.rs)
- [crates/tui/src/tools/shell/tests.rs](crates/tui/src/tools/shell/tests.rs)
- [crates/tui/src/tools/tasks.rs](crates/tui/src/tools/tasks.rs)
- [crates/tui/src/tools/tool_result_retrieval.rs](crates/tui/src/tools/tool_result_retrieval.rs)
- [crates/tui/src/tools/truncate.rs](crates/tui/src/tools/truncate.rs)
- [docs/RECEIPTS.md](docs/RECEIPTS.md)
- [scripts/check-blocking-calls-budget.json](scripts/check-blocking-calls-budget.json)

</details>



## Purpose and Scope
This page details the implementation of workspace protection, turn-level undo mechanics, and auditing within Codewhale. The system ensures that all code modifications made during agent turns are tracked via isolated Git repositories, enabling precise rollbacks (undo/revert) and generating deterministic execution summaries (receipts) for compliance and user transparency.

---

## 1. Workspace Snapshots and Side-Git Architecture

Codewhale manages workspace history by utilizing an isolated "side-git" repository strategy. To avoid LGPL licensing constraints associated with native C-bindings like `git2`, `SnapshotRepo` shells out to the system `git` executable while strictly binding execution parameters [crates/tui/src/snapshot/repo.rs:1-8]().

### Isolation Mechanics
Every git command invoked by `SnapshotRepo` explicitly passes both `--git-dir` and `--work-tree` arguments [crates/tui/src/snapshot/repo.rs:9-14](). This prevents accidental mutations of the user's active `.git` directory or fallback to the parent directory.

- **Git Directory**: Stored at `<snapshot state dir>/<project_hash>/<worktree_hash>/.git` [crates/tui/src/snapshot/repo.rs:6]()
- **Work Tree**: Mapped directly to the user's active workspace [crates/tui/src/snapshot/repo.rs:7]()

### Snapshot Identifiers (`SnapshotId`)
To prevent injection attacks or invalid revision expressions, `SnapshotId` enforces strict validation, requiring full 40-character (SHA-1) or 64-character (SHA-256) hexadecimal object IDs [crates/tui/src/snapshot/repo.rs:33-53]().

```rust
pub struct SnapshotId(String);

impl SnapshotId {
    pub fn parse(id: &str) -> io::Result<Self> {
        if Self::is_well_formed(id) {
            Ok(Self(id.to_string()))
        } else {
            Err(io::Error::new(
                io::ErrorKind::InvalidInput,
                "snapshot id must be a full hexadecimal commit id",
            ))
        }
    }
}
```[crates/tui/src/snapshot/repo.rs:33-48]()

```mermaid
graph TD
    UserPrompt["User Input or Turn Event"] --> ParseId["SnapshotId::parse(id)"]
    ParseId --> CheckForm["SnapshotId::is_well_formed(id)"]
    CheckForm -->|Valid 40/64 hex| ValidCommit["SnapshotId(String)"]
    CheckForm -->|Malformed| ErrInput["io::Error (InvalidInput)"]
    ValidCommit --> GitCommand["Command: git --git-dir <git_dir> --work-tree <work_tree>"]
```
*Sources: [crates/tui/src/snapshot/repo.rs:1-64]()*

---

## 2. Turn Lifecycle Hooks and Revert/Undo Mechanics

Turns in the Codewhale agent engine are bookended by snapshot lifecycle hooks [crates/tui/src/core/turn.rs:6-15](). These hooks capture the workspace state before execution begins, after specific tool interactions, and upon turn completion.

### Hook Implementation
Functions such as `restore_point_snapshot` and `post_turn_snapshot` run asynchronously or synchronously depending on the execution mode, operating non-blockingly [crates/tui/src/core/turn.rs:8-15](). Any underlying filesystem or process errors are swallowed and logged at `WARN` severity to ensure a missing `git` binary or degraded filesystem never crashes the agent control loop [crates/tui/src/core/turn.rs:10-14]().

```mermaid
graph TD
    TurnStart["Engine Turn Start"] --> PreTurn["restore_point_snapshot (pre-turn)"]
    PreTurn --> ToolExec["Tool Execution / Model Loop"]
    ToolExec --> PostTool["restore_point_snapshot (post-tool)"]
    ToolExec --> TurnEnd["Turn Complete"]
    TurnEnd --> PostTurnSnap["post_turn_snapshot"]
    PostTurnSnap --> RevertCommand["User invokes /restore N or revert_turn"]
    RevertCommand --> GitCheckout["SnapshotRepo restores tree / file paths"]
```
*Sources: [crates/tui/src/core/turn.rs:6-15](), [crates/tui/src/snapshot/repo.rs:146-160]*

### Path-Scoped Restores
File-level restores operate through `SnapshotRepo::restore_paths`, returning detailed actions (`PathRestoreAction`) indicating whether a file was `Modified`, `Recreated`, or `Removed` relative to the working tree [crates/tui/src/snapshot/repo.rs:122-159]().

```rust
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PathRestoreAction {
    Modified,
    Recreated,
    Removed,
}
```[crates/tui/src/snapshot/repo.rs:122-133]()

*Sources: [crates/tui/src/core/turn.rs:1-16], [crates/tui/src/snapshot/repo.rs:122-160]*

---

## 3. Receipts Generation and Audit Trail

A receipt provides a comprehensive execution audit for a session or thread, detailing file modifications, executed commands, external calls, approvals, and error states [docs/RECEIPTS.md:3-8]().

### Data Sources for Receipts
Receipts are synthesized by reading multiple persistence layers depending on the execution surface [docs/RECEIPTS.md:34-67]().

| Surface | Record Source | Captured Content |
| :--- | :--- | :--- |
| **Terminal Session** | `sessions/<id>.json` | Tool calls, result texts, turn metadata, and `turn_outcomes` [docs/RECEIPTS.md:63]() |
| **Terminal Approvals** | `sessions/<id>/approval_receipts.jsonl` | Approval requests, timestamps, and decision authorities [docs/RECEIPTS.md:64]() |
| **Runtime Thread** | `tasks/runtime/turns`, `items` | Tool inputs, statuses, execution durations, and structured diffs [docs/RECEIPTS.md:65]() |
| **Runtime Events** | `tasks/runtime/events/<thread>.jsonl` | `approval.required` / `approval.decided` trace logs [docs/RECEIPTS.md:66]() |

### Approval Attribution (`decided_by`)
Every authorization decision is categorized to track security posture compliance:

- **`user`**: Decided by a person via the terminal card, app, or API client [docs/RECEIPTS.md:80]().
- **`session_rule`**: Automated approval via a remembered session rule (`grant_id`) [docs/RECEIPTS.md:81]().
- **`posture`**: Handled automatically by the active permission posture (e.g., Full Access) [docs/RECEIPTS.md:82]().
- **`host`**: Timed out or aborted because the turn ended before human response [docs/RECEIPTS.md:83-84]().

```mermaid
graph TD
    SessionLogs["sessions/<id>.json"] --> ReceiptBuilder["crates/tui/src/receipts.rs"]
    ApprovalLogs["approval_receipts.jsonl"] --> ReceiptBuilder
    RuntimeEvents["tasks/runtime/events/<thread>.jsonl"] --> ReceiptBuilder
    ReceiptBuilder --> CLIOutput["codewhale receipts [--format md|json]"]
    ReceiptBuilder --> TUIOutput["/receipts [json] [<turn>]"]
    ReceiptBuilder --> APIOutput["GET /v1/threads/{id}/receipt"]
```
*Sources: [docs/RECEIPTS.md:34-67](), [crates/tui/src/receipts.rs:1-20]*

*Sources: [docs/RECEIPTS.md:1-112]()*

---

# Page: Tools and Extensibility

# Tools and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/execpolicy/src/bash_arity.rs](crates/execpolicy/src/bash_arity.rs)
- [crates/execpolicy/src/command_safety.rs](crates/execpolicy/src/command_safety.rs)
- [crates/execpolicy/src/lib.rs](crates/execpolicy/src/lib.rs)
- [crates/execpolicy/src/matcher.rs](crates/execpolicy/src/matcher.rs)
- [crates/execpolicy/src/shell_expand.rs](crates/execpolicy/src/shell_expand.rs)
- [crates/execpolicy/src/toml_rules.rs](crates/execpolicy/src/toml_rules.rs)
- [crates/execpolicy/tests/redirection_policy.rs](crates/execpolicy/tests/redirection_policy.rs)
- [crates/execpolicy/tests/shell_parse_policy.rs](crates/execpolicy/tests/shell_parse_policy.rs)
- [crates/tui/src/core/engine/tool_setup.rs](crates/tui/src/core/engine/tool_setup.rs)
- [crates/tui/src/tools/mod.rs](crates/tui/src/tools/mod.rs)
- [crates/tui/src/tools/registry.rs](crates/tui/src/tools/registry.rs)
- [crates/tui/src/tools/registry/tests.rs](crates/tui/src/tools/registry/tests.rs)
- [crates/tui/src/tools/spec.rs](crates/tui/src/tools/spec.rs)

</details>



## Purpose and Scope
This page provides a high-level overview of the tool surface and extensibility mechanisms within Codewhale. The agent engine interacts with the environment, web, user systems, and external services through a strongly-typed tool dispatch architecture. Capabilities are dynamically registered via `ToolRegistry` [crates/tui/src/tools/registry.rs:31-39]() and configured per-turn by `Engine` [crates/tui/src/core/engine/tool_setup.rs:14-101](). 

For full details on specific extension vectors, consult the respective child pages linked below.

Sources: [crates/tui/src/tools/registry.rs:31-39](), [crates/tui/src/core/engine/tool_setup.rs:14-101]()

---

## 1. Built-in Tool Catalog
For details, see [Built-in Tool Catalog](#5.1).

The core tool catalog provides primitives for file manipulation, patch application, git operations, search, shell execution, testing, and language server protocol (LSP) queries. Tools implement the `ToolSpec` trait and register themselves into a `ToolRegistry` instance [`crates/tui/src/tools/registry.rs:31-39`](). During turn initialization, `Engine::build_turn_tool_registry_builder_for_route` selects which subset of tools is exposed based on the active `AppMode` and feature flags [`crates/tui/src/core/engine/tool_setup.rs:70-101`]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Prompt: 'Run tests and fix failures'"]
    end
    subgraph "Code Entity Space"
        NL1 --> A["Engine::build_turn_tool_registry_builder_for_route"]
        A --> B["ToolRegistry"]
        B --> C["BashTool / RunTestsTool"]
        C --> D["ToolSpec::execute_rich"]
    end
```
*Diagram 1: Natural Language routing to `ToolRegistry` execution.*

Sources: [crates/tui/src/tools/registry.rs:31-39](), [crates/tui/src/core/engine/tool_setup.rs:70-101]()

---

## 2. Web and Search Tools
For details, see [Web and Search Tools](#5.2).

Web capabilities include `web_search`, `fetch_url`, and content extraction backed by caching, citation tracking, and strict network policy enforcement. These tools provide models with external read access while adhering to sandboxing and safety policies.

Sources: [crates/tui/src/tools/mod.rs:90-93]()

---

## 3. MCP Integration
For details, see [MCP Integration](#5.3).

Model Context Protocol (MCP) integration allows Codewhale to act as both an MCP client (connecting via `stdio`, SSE, or streamable HTTP transports) and an MCP server. External tools and resources imported via MCP are normalized into standard tool specifications within the runtime.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL2["User query requiring external MCP resource"]
    end
    subgraph "Code Entity Space"
        NL2 --> E["ToolRegistry::register"]
        E --> F["mcp_registry"]
        F --> G["RuntimeToolServices"]
    end
```
*Diagram 2: MCP registry binding to runtime services.*

Sources: [crates/tui/src/tools/mod.rs:43](), [crates/tui/src/tools/spec.rs:99-126]()

---

## 4. Skills
For details, see [Skills](#5.4).

Skills package reusable instructions, scripts, and domain knowledge into directories containing a `SKILL.md` asset with YAML frontmatter. The skill subsystem handles skill discovery, installation, and invocation via specialized slash commands or agent triggers.

Sources: [crates/tui/src/tools/mod.rs:72]()

---

## 5. Plugins and Extension Host
For details, see [Plugins and Extension Host](#5.5).

The plugin architecture supports extension manifests, registry discovery, bundle formats, and Claude plugin imports. A dedicated TypeScript extension host supervisor executes extensions via a robust inter-process protocol, enabling advanced capabilities like computer-use plugins.

Sources: [crates/tui/src/tools/mod.rs:49]()

---

# Page: Built-in Tool Catalog

# Built-in Tool Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/execpolicy/src/bash_arity.rs](crates/execpolicy/src/bash_arity.rs)
- [crates/execpolicy/src/command_safety.rs](crates/execpolicy/src/command_safety.rs)
- [crates/execpolicy/src/lib.rs](crates/execpolicy/src/lib.rs)
- [crates/execpolicy/src/matcher.rs](crates/execpolicy/src/matcher.rs)
- [crates/execpolicy/src/shell_expand.rs](crates/execpolicy/src/shell_expand.rs)
- [crates/execpolicy/src/toml_rules.rs](crates/execpolicy/src/toml_rules.rs)
- [crates/execpolicy/tests/redirection_policy.rs](crates/execpolicy/tests/redirection_policy.rs)
- [crates/execpolicy/tests/shell_parse_policy.rs](crates/execpolicy/tests/shell_parse_policy.rs)
- [crates/tui/src/core/engine/tool_setup.rs](crates/tui/src/core/engine/tool_setup.rs)
- [crates/tui/src/dependencies.rs](crates/tui/src/dependencies.rs)
- [crates/tui/src/lib.rs](crates/tui/src/lib.rs)
- [crates/tui/src/process_tree.rs](crates/tui/src/process_tree.rs)
- [crates/tui/src/receipts.rs](crates/tui/src/receipts.rs)
- [crates/tui/src/receipts/tests.rs](crates/tui/src/receipts/tests.rs)
- [crates/tui/src/runtime_api/git.rs](crates/tui/src/runtime_api/git.rs)
- [crates/tui/src/runtime_api/jobs.rs](crates/tui/src/runtime_api/jobs.rs)
- [crates/tui/src/runtime_api/workspace.rs](crates/tui/src/runtime_api/workspace.rs)
- [crates/tui/src/tools/apply_patch.rs](crates/tui/src/tools/apply_patch.rs)
- [crates/tui/src/tools/canonical_action.rs](crates/tui/src/tools/canonical_action.rs)
- [crates/tui/src/tools/execution_envelope.rs](crates/tui/src/tools/execution_envelope.rs)
- [crates/tui/src/tools/file.rs](crates/tui/src/tools/file.rs)
- [crates/tui/src/tools/file/tests.rs](crates/tui/src/tools/file/tests.rs)
- [crates/tui/src/tools/file/tests/tools.rs](crates/tui/src/tools/file/tests/tools.rs)
- [crates/tui/src/tools/file_tool.rs](crates/tui/src/tools/file_tool.rs)
- [crates/tui/src/tools/fim.rs](crates/tui/src/tools/fim.rs)
- [crates/tui/src/tools/git.rs](crates/tui/src/tools/git.rs)
- [crates/tui/src/tools/git_history.rs](crates/tui/src/tools/git_history.rs)
- [crates/tui/src/tools/git_tool.rs](crates/tui/src/tools/git_tool.rs)
- [crates/tui/src/tools/js_execution.rs](crates/tui/src/tools/js_execution.rs)
- [crates/tui/src/tools/mod.rs](crates/tui/src/tools/mod.rs)
- [crates/tui/src/tools/registry.rs](crates/tui/src/tools/registry.rs)
- [crates/tui/src/tools/registry/tests.rs](crates/tui/src/tools/registry/tests.rs)
- [crates/tui/src/tools/review.rs](crates/tui/src/tools/review.rs)
- [crates/tui/src/tools/review_hunks.rs](crates/tui/src/tools/review_hunks.rs)
- [crates/tui/src/tools/review_pr.rs](crates/tui/src/tools/review_pr.rs)
- [crates/tui/src/tools/run_tool.rs](crates/tui/src/tools/run_tool.rs)
- [crates/tui/src/tools/shell.rs](crates/tui/src/tools/shell.rs)
- [crates/tui/src/tools/shell/output.rs](crates/tui/src/tools/shell/output.rs)
- [crates/tui/src/tools/shell/tests.rs](crates/tui/src/tools/shell/tests.rs)
- [crates/tui/src/tools/tasks.rs](crates/tui/src/tools/tasks.rs)
- [crates/tui/src/tools/terminal_session.rs](crates/tui/src/tools/terminal_session.rs)
- [crates/tui/src/tools/test_runner.rs](crates/tui/src/tools/test_runner.rs)
- [crates/tui/src/tools/validate_data.rs](crates/tui/src/tools/validate_data.rs)
- [crates/tui/src/tools/verifier.rs](crates/tui/src/tools/verifier.rs)
- [crates/tui/src/tools/verify.rs](crates/tui/src/tools/verify.rs)
- [crates/tui/src/tools/web_tool.rs](crates/tui/src/tools/web_tool.rs)
- [crates/tui/src/tui/clipboard.rs](crates/tui/src/tui/clipboard.rs)
- [crates/tui/src/tui/git_mention.rs](crates/tui/src/tui/git_mention.rs)
- [crates/tui/src/tui/work_surface/terminal.rs](crates/tui/src/tui/work_surface/terminal.rs)
- [crates/tui/tests/support/qa_harness/watchdog.rs](crates/tui/tests/support/qa_harness/watchdog.rs)
- [docs/RECEIPTS.md](docs/RECEIPTS.md)

</details>



## Purpose and Scope

The Built-in Tool Catalog defines the comprehensive registry of tools available to Codewhale agents. It bridges Natural Language Space (model-generated tool call intents and JSON payloads) to Code Entity Space (Rust implementations handling file systems, shell commands, git operations, testing, linting, and structural reviews). 

This page details the implementation of the `ToolRegistry`, file and patch engines, shell execution security, execution policies, and the broader catalog of operational tools.

Sources: [`crates/tui/src/tools/registry.rs:1-40](), [`crates/tui/src/core/engine/tool_setup.rs:1-35]()

---

## 1. Tool Registry and Specification Architecture

The core component governing tool lifecycle, dispatch, and schema caching is `ToolRegistry`. It maintains a dynamic mapping of tool names to thread-safe trait objects (`Arc<dyn ToolSpec>`) and serializes tool catalogs for model consumption.

### Key Types and Implementation

- **`ToolRegistry`**: Manages the tool collection, associated `ToolContext`, and a memoized API cache using `std::sync::OnceLock` to ensure byte-stable prefixes for prompt caching (e.g., DeepSeek KV cache) [crates/tui/src/tools/registry.rs:31-39]().
- **`ToolSpec`**: The trait defining tool behavior, including metadata exposure (`name`, `description`), input schemas, capability requirements, and execution hooks (`execute_rich`).
- **`ToolContext`**: Passes workspace roots, cancellation tokens, configuration parameters, and plugin registries down to tool execution handlers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ModelIntent["Model Tool Call JSON"]
    end

    subgraph "Code Entity Space - Registry & Dispatch"
        ToolRegistry["ToolRegistry\ncrates/tui/src/tools/registry.rs"] -->|Lookup by Name| ToolSpec["Arc<dyn ToolSpec>\ncrates/tui/src/tools/spec.rs"]
        ToolRegistry -->|Admit Child Call| ChildAdmission["admit_child_call()\ncrates/tui/src/tools/registry.rs"]
        ToolRegistry -->|Enforce Authority| Authority["enforce_tool_authority()\ncrates/tui/src/tools/registry.rs"]
    end

    subgraph "Execution Target"
        ToolSpec -->|Execute Rich| ToolImpl["Tool Implementation\n(e.g., BashTool, FileTool)"]
    end

    ModelIntent --> ToolRegistry
    ToolImpl -->|RichToolResult| EngineReceipts["Receipt Generation & Audit Trail"]
```
*Figure 1: Data flow from model tool call intent through the `ToolRegistry` dispatch pipeline.*

Sources: [`crates/tui/src/tools/registry.rs:31-136]()

---

## 2. File and Patch Management Tools

File operations are driven by lowercase primitives (`read`, `write`, `edit`) alongside deferred helpers like `list_dir`, backed by strict workspace confinement and content-hash integrity guards [crates/tui/src/tools/file.rs:1-8].

### Content-Hash Edit Guards

To prevent race conditions where a file changes between a model read and a model write, Codewhale implements content-hash verification (issue `#3979`) [crates/tui/src/tools/file.rs:28-41]:
- **`content_hash(bytes: &[u8])`**: Formats a raw-bytes SHA-256 hash as `sha256:<hex>` [crates/tui/src/tools/file.rs:39-41].
- **`verify_expected_hash()`**: Intercepts mutations (`write`, `edit`, `patch`), comparing the caller's `expected_hash` against the live disk state [crates/tui/src/tools/file.rs:89-108]. If mismatched, execution halts with a recovery prompt.

### Patch Application (`apply_patch`)

Complex multi-file modifications are handled by `ApplyPatchTool`, which parses unified diff structures, supports fuzzy matching up to a configurable fuzz threshold (`DEFAULT_FUZZ`), and reassembles files while preserving original line endings (CRLF vs LF) [crates/tui/src/tools/apply_patch.rs:1-62].

```mermaid
graph TD
    subgraph "File & Patch Subsystem"
        ModelPatch["apply_patch Input"] --> ParseDiff["PatchShape & Hunk Parser\ncrates/tui/src/tools/apply_patch.rs"]
        ParseDiff --> VerifyHash["verify_expected_hash()\ncrates/tui/src/tools/file.rs"]
        VerifyHash --> FuzzyMatch["Fuzzy Hunk Matching\n(Max Fuzz: 50 lines)"]
        FuzzyMatch --> Reassemble["reassemble_preserving_newlines()\ncrates/tui/src/tools/apply_patch.rs"]
        Reassemble --> DiskWrite["Atomic File Write & LSP Diagnostics"]
    end
```
*Figure 2: Pipeline for applying unified diff patches with content hash verification and newline preservation.*

Sources: [`crates/tui/src/tools/file.rs:1-108](), [`crates/tui/src/tools/apply_patch.rs:1-62]()

---

## 3. Advanced Shell Execution and Sandboxing

Shell command execution is managed via `crates/tui/src/tools/shell.rs`, supporting synchronous commands with timeouts, background process lifecycles, and OS-level sandboxing [crates/tui/src/tools/shell.rs:1-10].

### Execution Flow and Policies

- **`ShellResult`**: Encapsulates exit status, truncated stdout/stderr metrics, duration, and sandboxing indicators [crates/tui/src/tools/shell.rs:165-200].
- **Sandbox Integration**: Utilizes macOS `Seatbelt` profiles and Linux `bubblewrap` via `SandboxManager` to enforce file system and network isolation [crates/tui/src/tools/shell.rs:55-61].
- **Execution Policy Engine (`crates/execpolicy`)**: Evaluates command prefixes against layered rulesets (`Ruleset`, `ToolAskRule`, `PermissionAction`) before shell execution proceeds [crates/execpolicy/src/lib.rs:21-41].

Sources: [`crates/tui/src/tools/shell.rs:1-197](), [`crates/execpolicy/src/lib.rs:21-140]()

---

## 4. Git, Search, LSP, and Test Runner Tools

Tool registration for auxiliary engineering capabilities is dynamically assembled per turn based on session mode and feature flags (`crates/tui/src/core/engine/tool_setup.rs:70-125`).

### Catalog Summary

| Tool Module | Key Capabilities | Source Reference |
| :--- | :--- | :--- |
| **Git Tools** | Status, diff, commit, branch management, and git history inspection. | [`crates/tui/src/tools/git.rs](), [`crates/tui/src/tools/git_history.rs]() |
| **Search Tools** | Workspace-wide regex grep, file search, and symbol queries. | [`crates/tui/src/tools/search.rs](), [`crates/tui/src/tools/file_search.rs]() |
| **LSP Integration** | Diagnostics, definition lookup, references, and symbol hover info. | [`crates/tui/src/tools/lsp.rs]() |
| **Test Runner** | Executes cargo, pytest, or custom test suites with failure summary parsing. | [`crates/tui/src/tools/test_runner.rs](), [`crates/tui/src/tools/cargo_failure_summary.rs]() |

Sources: [`crates/tui/src/core/engine/tool_setup.rs:70-125](), [`crates/tui/src/tools/mod.rs:1-100]()

---

## 5. Code Review and Task Management Tools

### Code Review (`ReviewTool`)

The review subsystem (`crates/tui/src/tools/review.rs`) executes structured code inspections against files, diffs, or pull requests using a strict JSON output contract [crates/tui/src/tools/review.rs:1-125].
- **Reasoning Effort Bounds**: `bounded_review_reasoning_effort` scales model reasoning limits relative to visible-text generation reserves to prevent token exhaustion (`length` stop reasons) during large code reviews [crates/tui/src/tools/review.rs:78-91].
- **Severity Ranking**: Issues are categorized into `error`, `warning`, and `info` with strict evidential requirements [crates/tui/src/tools/review.rs:105-132].

### Task Management (`tasks`)

The task subsystem coordinates durable background task execution, scheduling, and task queues via `TaskManager` [crates/tui/src/tools/tasks.rs].

Sources: [`crates/tui/src/tools/review.rs:1-135](), [`crates/tui/src/tools/tasks.rs:1-30]()

---

# Page: Web and Search Tools

# Web and Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/command-contract/src/config.rs](crates/command-contract/src/config.rs)
- [crates/tui/src/commands/config_host.rs](crates/tui/src/commands/config_host.rs)
- [crates/tui/src/commands/config_main_import_host.rs](crates/tui/src/commands/config_main_import_host.rs)
- [crates/tui/src/config/search.rs](crates/tui/src/config/search.rs)
- [crates/tui/src/network_policy.rs](crates/tui/src/network_policy.rs)
- [crates/tui/src/tools/fetch_url.rs](crates/tui/src/tools/fetch_url.rs)
- [crates/tui/src/tools/github/host.rs](crates/tui/src/tools/github/host.rs)
- [crates/tui/src/tools/pdf.rs](crates/tui/src/tools/pdf.rs)
- [crates/tui/src/tools/web/backend.rs](crates/tui/src/tools/web/backend.rs)
- [crates/tui/src/tools/web/cache.rs](crates/tui/src/tools/web/cache.rs)
- [crates/tui/src/tools/web/citations.rs](crates/tui/src/tools/web/citations.rs)
- [crates/tui/src/tools/web/contract.rs](crates/tui/src/tools/web/contract.rs)
- [crates/tui/src/tools/web/extract.rs](crates/tui/src/tools/web/extract.rs)
- [crates/tui/src/tools/web/fetch.rs](crates/tui/src/tools/web/fetch.rs)
- [crates/tui/src/tools/web/mod.rs](crates/tui/src/tools/web/mod.rs)
- [crates/tui/src/tools/web/overflow.rs](crates/tui/src/tools/web/overflow.rs)
- [crates/tui/src/tools/web/scrape.rs](crates/tui/src/tools/web/scrape.rs)
- [crates/tui/src/tools/web_run.rs](crates/tui/src/tools/web_run.rs)
- [crates/tui/src/tools/web_search.rs](crates/tui/src/tools/web_search.rs)
- [scripts/prepare-linux-test-sandbox.sh](scripts/prepare-linux-test-sandbox.sh)

</details>



This page documents Codewhale's web and search subsystem, detailing the implementation of provider-native and configured web search (`web_search`), direct HTTP retrieval (`fetch_url`), multi-action web browsing (`web.run`), content extraction, caching, citation management, and enforcement of domain-level network policies.

---

## 1. Web Tool Catalog and Architecture

Codewhale exposes three model-visible tools for interacting with external web resources:
1. `web_search`: Executes bounded, provider-native or configured web searches with fallback chains and structured search receipts [crates/tui/src/tools/web_search.rs:1-12].
2. `fetch_url`: Direct HTTP/HTTPS GET retrieval for known URLs (e.g., raw files, markdown specs, public APIs) bypassing search [crates/tui/src/tools/fetch_url.rs:1-10].
3. `web.run`: A multi-command browser automation interface supporting search, page opening, interaction, and document extraction with session-scoped reference tracking [crates/tui/src/tools/web_run.rs:1-5].

These tools coordinate through shared modules in `crates/tui/src/tools/web/` to enforce uniform security guarantees, decoding rules, and rate limits.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ModelQuery["Model Search & Fetch Intent"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        WS["WebSearchTool (crates/tui/src/tools/web_search.rs)"]
        FU["FetchUrlTool (crates/tui/src/tools/fetch_url.rs)"]
        WR["WebRunTool (crates/tui/src/tools/web_run.rs)"]
        Chain["SearchBackendChain (crates/tui/src/tools/web/backend.rs)"]
        Fetch["fetch_readable (crates/tui/src/tools/web/fetch.rs)"]
    end

    ModelQuery -->|Executes tool call| WS
    ModelQuery -->|Executes tool call| FU
    ModelQuery -->|Executes tool call| WR
    WS -->|Delegates query| Chain
    FU -->|Invokes pipeline| Fetch
    WR -->|Manages session pages| Fetch

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [crates/tui/src/tools/web_search.rs:1-12](), [crates/tui/src/tools/fetch_url.rs:1-10](), [crates/tui/src/tools/web_run.rs:1-5](), [crates/tui/src/tools/web/backend.rs:115-174](), [crates/tui/src/tools/web/fetch.rs:1-25]()_

---

## 2. Search Providers, Adapters, and Backend Chains

The `SearchProvider` enum (`crates/tui/src/config/search.rs`) selects the primary search backend. Supported backends include keyless options (Firecrawl Cloud, Bing HTML scraping, DuckDuckGo HTML scraping) and API-keyed providers (Tavily, Bocha, Metaso, Baidu, Volcengine Ark, Sofya, Serply, DeepSeek) [crates/tui/src/config/search.rs:16-70].

### Search Fallback Chain

When a search query runs, `SearchBackendChain` constructs an ordered list of backends to query [crates/tui/src/tools/web/backend.rs:125-143]:
1. **Provider-Native Search**: Pre-pended if the active LLM route supports server-side web search and client metadata is present [crates/tui/src/tools/web/backend.rs:176-186].
2. **Configured Primary Provider**: The provider specified in `config.toml` under `[search] provider` [crates/tui/src/tools/web/backend.rs:128-135].
3. **DuckDuckGo Fallback**: Appended as a robust fallback if the primary provider is neither Bing nor DuckDuckGo [crates/tui/src/tools/web/backend.rs:136-141].

```rust
pub enum SearchProvider {
    Bing,
    DuckDuckGo,
    Firecrawl,
    Tavily,
    Bocha,
    Metaso,
    Searxng,
    Baidu,
    Volcengine,
    Sofya,
    Serply,
    DeepSeek,
}
```

Sources: [crates/tui/src/config/search.rs:14-70](), [crates/tui/src/tools/web/backend.rs:115-186]()

---

## 3. Content-Type Routing, Extraction, and PDF Processing

The extraction engine (`crates/tui/src/tools/web/extract.rs`) transforms raw fetched byte streams into normalized `ExtractedDocument` structures, supporting HTML, Markdown, raw text, PDF pages, and media files [crates/tui/src/tools/web/extract.rs:24-36].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        IncomingBytes["Raw Web Response Bytes"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Extract["extract_document (crates/tui/src/tools/web/extract.rs)"]
        PdfExt["extract_pdf (crates/tui/src/tools/web/extract.rs)"]
        HtmlExt["extract_html (crates/tui/src/tools/web/extract.rs)"]
        Sniff["sniff_media (crates/tui/src/tools/web/extract.rs)"]
    end

    IncomingBytes --> Extract
    Extract -->|Detects PDF signature| PdfExt
    Extract -->|Detects media headers| Sniff
    Extract -->|Detects HTML/Text/Markdown| HtmlExt

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [crates/tui/src/tools/web/extract.rs:24-180]()_

### Document Kinds and Conversion Rules
* **HTML**: Cleaned via readability heuristics to strip page chrome, sidebars, and consent banners while retaining clickable links (`cleaned_html`) and converting content to markdown (`markdown`) [crates/tui/src/tools/web/extract.rs:25-33].
* **PDF**: Validated against magic bytes (`%PDF-`) and processed page-by-page using system text tools or embedded extraction [crates/tui/src/tools/web/extract.rs:182-201].
* **Media**: Validates signatures for images, audio, and video, returning validated artifact extensions [crates/tui/src/tools/web/extract.rs:39-131].

Sources: [crates/tui/src/tools/web/extract.rs:1-201]()

---

## 4. Guarded Fetch Pipeline, Caching, and Network Policy

All outbound web requests traverse `fetch_readable` (`crates/tui/src/tools/web/fetch.rs`) which implements request guarded retries, redirection bounds, size limits, and SSRF prevention [crates/tui/src/tools/web/fetch.rs:1-192].

### Security Guards and Network Policy
* **SSRF & Host Validation**: `validate_fetch_target` and DNS pinning (`DnsPin`) prevent requests to loopback, link-local, and private IP ranges unless explicitly authorized via trusted proxies [crates/tui/src/tools/web/fetch.rs:15-17].
* **Network Policy Decider**: Outbound requests consult `NetworkPolicy` rules (`crates/tui/src/network_policy.rs`), enforcing strict deny-wins evaluation (`Allow | Deny | Prompt`) and appending audit records to `~/.codewhale/audit.log` [crates/tui/src/network_policy.rs:11-45].

| Decision | Behavior | Audit Status |
| :--- | :--- | :--- |
| `Allow` | Proceed without prompting | `Allow` |
| `Deny` | Block call and return `NetworkDenied` error | `Deny` |
| `Prompt` | Trigger interactive approval modal (or session cache) | `Prompt` / `Prompt-Approved` / `Prompt-Denied` |

Sources: [crates/tui/src/tools/web/fetch.rs:1-63](), [crates/tui/src/network_policy.rs:11-89]()

---

## 5. Citations, Overflow, and Receipts

Web tools generate receipts (`SearchReceipt`, `FetchReceipt`) that track execution history, cache hits, retries, and headers [crates/tui/src/tools/web/contract.rs:1-212], [crates/tui/src/tools/fetch_url.rs:73-81].

### Text Bounding and Citations
* **Overflow Handling**: Extracted text and search summaries are bounded using column and character budgets (`bound_web_text`) to prevent token budget exhaustion in LLM contexts [crates/tui/src/tools/web/overflow.rs:1-1].
* **Session References**: `fetch_url` and `web.run` issue session-scoped citation identifiers (`ref_id`) enabling models to attribute factual claims directly to retrieved sources [crates/tui/src/tools/fetch_url.rs:58-70], [crates/tui/src/tools/web/citations.rs:1-1].

Sources: [crates/tui/src/tools/web/contract.rs:1-212](), [crates/tui/src/tools/fetch_url.rs:56-81](), [crates/tui/src/tools/web/overflow.rs:1-1](), [crates/tui/src/tools/web/citations.rs:1-1]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/tests/mcp_server_proxy.rs](crates/cli/tests/mcp_server_proxy.rs)
- [crates/mcp/src/lib.rs](crates/mcp/src/lib.rs)
- [crates/tui/src/extension_host/native_mcp/tests.rs](crates/tui/src/extension_host/native_mcp/tests.rs)
- [crates/tui/src/mcp.rs](crates/tui/src/mcp.rs)
- [crates/tui/src/mcp/external_import.rs](crates/tui/src/mcp/external_import.rs)
- [crates/tui/src/mcp/http.rs](crates/tui/src/mcp/http.rs)
- [crates/tui/src/mcp/http_client.rs](crates/tui/src/mcp/http_client.rs)
- [crates/tui/src/mcp/oauth.rs](crates/tui/src/mcp/oauth.rs)
- [crates/tui/src/mcp/process_broker.rs](crates/tui/src/mcp/process_broker.rs)
- [crates/tui/src/mcp/sse.rs](crates/tui/src/mcp/sse.rs)
- [crates/tui/src/mcp/stdio.rs](crates/tui/src/mcp/stdio.rs)
- [crates/tui/src/mcp/streamable_http.rs](crates/tui/src/mcp/streamable_http.rs)
- [crates/tui/src/mcp/tests.rs](crates/tui/src/mcp/tests.rs)
- [crates/tui/src/mcp/wire.rs](crates/tui/src/mcp/wire.rs)
- [crates/tui/src/mcp_server.rs](crates/tui/src/mcp_server.rs)
- [crates/tui/src/tui/display_refresh.rs](crates/tui/src/tui/display_refresh.rs)
- [docs/MCP.md](docs/MCP.md)
- [docs/zh_hans/MCP.md](docs/zh_hans/MCP.md)

</details>



Codewhale implements full asynchronous support for the Model Context Protocol (MCP), enabling dynamic capability extension through local tool servers (stdio processes), remote servers speaking Streamable HTTP, and legacy Server-Sent Events (SSE) fallbacks. Additionally, Codewhale can run in **MCP Server mode** to expose its own internal tool catalog to external clients.

---

## 1. Client Transports: Stdio, Streamable HTTP, and SSE

Codewhale abstracts external communication behind the `McpTransport` trait, supporting three concrete implementations located in `crates/tui/src/mcp/`.

### Stdio Transport
The stdio transport spawns local background processes via a process broker and reads newline-delimited JSON-RPC frames. 
* `StdioTransport::spawn` creates a managed session via `BrokerSession` `[crates/tui/src/mcp/stdio.rs:17-30]()`.
* Incoming lines are bounded via `read_line_capped` to prevent out-of-memory errors from malformed, oversized responses `[crates/tui/src/mcp/stdio.rs:55-60]()`.

### Streamable HTTP Transport
For modern HTTP-based MCP servers, `StreamableHttpTransport` executes POST requests carrying per-spec headers `[crates/tui/src/mcp/streamable_http.rs:53-64]`:
* `Mcp-Session-Id`: Correlates messages across a persistent session lifecycle.
* `MCP-Protocol-Version`: Advertises the negotiated protocol version (e.g., `"2025-06-18"`).

### SSE Transport
`SseTransport` establishes an inbound `text/event-stream` connection, background-spawns an event loop, parses data payloads, and routes messages through an internal Tokio multi-producer single-consumer channel `[crates/tui/src/mcp/sse.rs:28-81]()`.

```mermaid
title "MCP Client Transport Routing Architecture"
graph TD
    Engine["EngineTurnLoop"] -->|DispatchesToolCall| Manager["McpClientManager"]
    Manager -->|SpawnsProcess| Stdio["StdioTransport"]
    Manager -->|PostsHttp| Http["StreamableHttpTransport"]
    Manager -->|ConnectsEventSource| Sse["SseTransport"]
    
    Stdio -->|BrokerSession| LocalProc["LocalProcessProcessBroker"]
    Http -->|McpHttpClient| RemoteHttp["RemoteEndpointEndpoint"]
    Sse -->|SseInboundLoop| RemoteSse["RemoteEndpointEventStream"]

    subgraph "Code Entity Space"
        Stdio
        Http
        Sse
        Manager
    end
```
**Sources:** `[crates/tui/src/mcp.rs:1-48]()`, `[crates/tui/src/mcp/stdio.rs:1-30]`, `[crates/tui/src/mcp/streamable_http.rs:14-64]()`, `[crates/tui/src/mcp/sse.rs:14-81]()`

---

## 2. Request-Time Authority and Security Policy

Remote MCP endpoint access is mediated by `McpHttpClient` (`[crates/tui/src/mcp/http_client.rs:128-146]()`). This struct enforces stringent network and security constraints before dispatching any network request:

* **DNS Pinning & Network Policy**: All HTTP/SSE requests validate DNS resolution against public IP ranges unless an explicit private network opt-in (`allow_private_network`) is declared in the server configuration.
* **Credential Stripping**: URLs containing embedded credentials (usernames or passwords) are rejected outright for runtime-added or plugin-contributed endpoints (`[crates/tui/src/mcp/http_client.rs:161-163]()`).
* **Proxy Integration**: Operator-configured proxies respect environment variables (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`), whereas model-added servers and reviewed plugin endpoints bypass ambient proxy configurations.

**Sources:** `[crates/tui/src/mcp/http_client.rs:1-165]()`

---

## 3. Authentication and OAuth Integration

Authentication for remote MCP servers is managed by `McpHttpAuth` (`[crates/tui/src/mcp/http_client.rs:24-46]()`) and `oauth.rs`. The resolution priority for authorization headers is strictly ordered:
1. Custom static headers (`headers` and `env_headers`) are applied first (`[crates/tui/src/mcp/http_client.rs:77-88]()`).
2. If no `Authorization` header is present and a `bearer_token_env_var` is configured, a `Bearer <token>` header is injected (`[crates/tui/src/mcp/http_client.rs:89-100]()`).
3. If neither is present, stored OAuth credentials managed by `oauth::McpOAuthRuntime` are consulted (`[crates/tui/src/mcp/http_client.rs:101-116]()`).

### Credential Masking and Diagnostics
When token refresh operations fail, `TokenEndpointReceipt` records HTTP status codes, content types, and sanitized body excerpts (`[crates/tui/src/mcp/oauth.rs:103-125]()`). Sensitive fields (such as `access_token`, `refresh_token`, and `client_secret`) are automatically scrubbed via `mask_oauth_secrets` before being surfaced in error logs or UI messages (`[crates/tui/src/mcp/oauth.rs:169-180]()`).

```mermaid
title "MCP OAuth and Authentication Resolution Pipeline"
graph TD
    Request["McpHttpClientRequest"] --> CheckHeaders["McpHttpAuth::resolved_headers"]
    CheckHeaders --> HasStatic["StaticHeadersPresent?"]
    HasStatic -- Yes --> InjectStatic["ApplyCustomHeaders"]
    HasStatic -- No --> CheckBearer["BearerTokenEnvVarPresent?"]
    
    CheckBearer -- Yes --> InjectBearer["InjectBearerToken"]
    CheckBearer -- No --> CheckOAuth["OAuthRuntimeConfigured?"]
    
    CheckOAuth -- Yes --> FetchToken["OAuthRuntime::authorization_header"]
    FetchToken --> MaskSecrets["oauth::mask_oauth_secrets"]
    
    subgraph "Code Entity Space"
        CheckHeaders
        InjectStatic
        InjectBearer
        FetchToken
        MaskSecrets
    end
```
**Sources:** `[crates/tui/src/mcp/http_client.rs:24-119]`, `[crates/tui/src/mcp/oauth.rs:103-180]()`

---

## 4. Native MCP Server Mode

Codewhale can act as an MCP server, exposing its internal tools over standard input/output using JSON-RPC. This mode is invoked via `codewhale serve --mcp` or `codewhale mcp-server`.

### Implementation & Data Flow
* **Settings Loading**: `McpServerSettings::load` reads configuration parameters, determining which tools to expose and whether approvals are strictly required (`[crates/tui/src/mcp_server.rs:38-63]()`).
* **Tool Registry Construction**: `McpServer::new` builds a `ToolRegistry` containing file, search, patch, or shell execution tools based on the configured allowlist (`[crates/tui/src/mcp_server.rs:106-134]()`).
* **I/O Loop**: `McpServer::run_io` processes incoming JSON-RPC lines sequentially from `stdin`, dispatches requests to the appropriate internal tool handlers, and writes responses back to `stdout` (`[crates/tui/src/mcp_server.rs:143-190]()`).

**Sources:** `[crates/tui/src/mcp_server.rs:1-193]()`

---

## 5. Configuration Management and External Import

MCP server configurations reside in `mcp.json` files located within global or workspace `.codewhale/` directories. 

### Environment Placeholder Expansion
To prevent secrets from being stored in cleartext on disk, configuration values support `${VAR_NAME}` placeholder expansion against the host environment or plugin-scoped execution contexts (`[crates/tui/src/mcp.rs:115-141]`, `[crates/tui/src/mcp.rs:151-165]()`).

### Management and In-TUI Control
The TUI provides a management surface accessible via `/mcp` or through CLI subcommands (`codewhale mcp add`, `codewhale mcp login`, `codewhale mcp validate`) (`[docs/MCP.md:81-137]()`). Users can inspect server health (`healthy`, `needs_config`, `off`), trigger hot-reloads (`/mcp reload`), or import external configuration profiles safely without exposing raw secrets.

**Sources:** `[crates/tui/src/mcp.rs:74-173]`, `[docs/MCP.md:81-137]()`

---

# Page: Skills

# Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/assets/skills-catalog-matrix.json](crates/tui/assets/skills-catalog-matrix.json)
- [crates/tui/assets/skills/contributor-onboarding/SKILL.md](crates/tui/assets/skills/contributor-onboarding/SKILL.md)
- [crates/tui/assets/skills/delegate/SKILL.md](crates/tui/assets/skills/delegate/SKILL.md)
- [crates/tui/assets/skills/documents/SKILL.md](crates/tui/assets/skills/documents/SKILL.md)
- [crates/tui/assets/skills/feishu/SKILL.md](crates/tui/assets/skills/feishu/SKILL.md)
- [crates/tui/assets/skills/handoff/SKILL.md](crates/tui/assets/skills/handoff/SKILL.md)
- [crates/tui/assets/skills/help/SKILL.generation-14.md](crates/tui/assets/skills/help/SKILL.generation-14.md)
- [crates/tui/assets/skills/help/SKILL.md](crates/tui/assets/skills/help/SKILL.md)
- [crates/tui/assets/skills/mcp-builder/SKILL.md](crates/tui/assets/skills/mcp-builder/SKILL.md)
- [crates/tui/assets/skills/pdf/SKILL.generation-14.md](crates/tui/assets/skills/pdf/SKILL.generation-14.md)
- [crates/tui/assets/skills/pdf/SKILL.md](crates/tui/assets/skills/pdf/SKILL.md)
- [crates/tui/assets/skills/plugin-creator/SKILL.md](crates/tui/assets/skills/plugin-creator/SKILL.md)
- [crates/tui/assets/skills/presentations/SKILL.md](crates/tui/assets/skills/presentations/SKILL.md)
- [crates/tui/assets/skills/skill-creator/SKILL.md](crates/tui/assets/skills/skill-creator/SKILL.md)
- [crates/tui/assets/skills/skill-installer/SKILL.md](crates/tui/assets/skills/skill-installer/SKILL.md)
- [crates/tui/assets/skills/spreadsheets/SKILL.md](crates/tui/assets/skills/spreadsheets/SKILL.md)
- [crates/tui/src/artifacts.rs](crates/tui/src/artifacts.rs)
- [crates/tui/src/commands/groups/core/acceptance.rs](crates/tui/src/commands/groups/core/acceptance.rs)
- [crates/tui/src/commands/groups/memory/memory.rs](crates/tui/src/commands/groups/memory/memory.rs)
- [crates/tui/src/commands/groups/memory/mod.rs](crates/tui/src/commands/groups/memory/mod.rs)
- [crates/tui/src/commands/groups/memory/note.rs](crates/tui/src/commands/groups/memory/note.rs)
- [crates/tui/src/commands/groups/mod.rs](crates/tui/src/commands/groups/mod.rs)
- [crates/tui/src/commands/groups/project/mod.rs](crates/tui/src/commands/groups/project/mod.rs)
- [crates/tui/src/commands/groups/skills/mod.rs](crates/tui/src/commands/groups/skills/mod.rs)
- [crates/tui/src/commands/groups/skills/restore.rs](crates/tui/src/commands/groups/skills/restore.rs)
- [crates/tui/src/commands/groups/skills/review.rs](crates/tui/src/commands/groups/skills/review.rs)
- [crates/tui/src/commands/groups/skills/skills.rs](crates/tui/src/commands/groups/skills/skills.rs)
- [crates/tui/src/commands/groups/utility/attachment.rs](crates/tui/src/commands/groups/utility/attachment.rs)
- [crates/tui/src/commands/groups/utility/automation.rs](crates/tui/src/commands/groups/utility/automation.rs)
- [crates/tui/src/commands/groups/utility/jobs.rs](crates/tui/src/commands/groups/utility/jobs.rs)
- [crates/tui/src/commands/groups/utility/mcp.rs](crates/tui/src/commands/groups/utility/mcp.rs)
- [crates/tui/src/commands/groups/utility/mod.rs](crates/tui/src/commands/groups/utility/mod.rs)
- [crates/tui/src/commands/groups/utility/network.rs](crates/tui/src/commands/groups/utility/network.rs)
- [crates/tui/src/commands/groups/utility/task.rs](crates/tui/src/commands/groups/utility/task.rs)
- [crates/tui/src/skills/catalog_matrix.rs](crates/tui/src/skills/catalog_matrix.rs)
- [crates/tui/src/skills/frontmatter.rs](crates/tui/src/skills/frontmatter.rs)
- [crates/tui/src/skills/install.rs](crates/tui/src/skills/install.rs)
- [crates/tui/src/skills/package_digest.rs](crates/tui/src/skills/package_digest.rs)
- [crates/tui/src/skills/system.rs](crates/tui/src/skills/system.rs)
- [crates/tui/src/skills/system/shipped_hashes.txt](crates/tui/src/skills/system/shipped_hashes.txt)
- [crates/tui/src/skills/system/tests.rs](crates/tui/src/skills/system/tests.rs)
- [crates/tui/src/tool_output_receipts.rs](crates/tui/src/tool_output_receipts.rs)
- [crates/tui/src/tools/image_ocr.rs](crates/tui/src/tools/image_ocr.rs)
- [crates/tui/src/tools/pandoc.rs](crates/tui/src/tools/pandoc.rs)
- [crates/tui/src/tools/syntax_check.rs](crates/tui/src/tools/syntax_check.rs)
- [crates/tui/src/tools/tool_result_retrieval.rs](crates/tui/src/tools/tool_result_retrieval.rs)
- [crates/tui/src/tools/truncate.rs](crates/tui/src/tools/truncate.rs)
- [crates/tui/tests/features/core_command_surfaces.feature](crates/tui/tests/features/core_command_surfaces.feature)

</details>



Codewhale extends agent capabilities through Markdown-based skill assets (`SKILL.md`), automated system skill provisioning, secure community skill installation, strict frontmatter parsing, and runtime skill activation via slash commands and model context injection.

---

## 1. Skill Asset Specification and Frontmatter (`SKILL.md`)

Codewhale skills are packaged as directories containing a `SKILL.md` markdown file. Each file starts with a YAML frontmatter block that defines metadata, followed by instructional prose consumed by the agentic turn loop.

Key structural properties parsed by frontmatter handlers include:
- **Name & Aliases**: Canonical identifier and optional alternate lookup tokens.
- **Tier**: Classification into operational groupings (`core` or `tools`) [crates/tui/assets/skills-catalog-matrix.json:10-17]().
- **Invocation Mode**: Specifies whether a skill is available for both ambient model and user invocation (`model+user`) or restricted to manual execution (`explicit-only`) [crates/tui/assets/skills-catalog-matrix.json:10-17]().

Sources: `[crates/tui/assets/skills-catalog-matrix.json:1-250]()`, `[crates/tui/src/skills/system.rs:1-45]()`

---

## 2. System Skills Catalog and Versioning

Bundled first-party skills are compiled directly into the binary via `include_str!` macros and automatically provisioned on launch [crates/tui/src/skills/system.rs:1-55]().

### Versioning and Upgrades
- The system skill bundle maintains a generation version string (`BUNDLED_SKILL_VERSION`) [crates/tui/src/skills/system.rs:44]().
- On startup, `install_system_skills` checks the `.system-installed-version` marker file against the binary version [crates/tui/src/skills/system.rs:1-6], [crates/tui/src/skills/system/tests.rs:12-34]().
- Previously shipped bodies are tracked by hash (`shipped_hashes.txt`), allowing safe upgrades of unmodified bundled skills while preserving local user edits [crates/tui/src/skills/system.rs:40-44]().

```mermaid
graph TD
    Start["Launch & Init"] --> CheckMarker["Read .system-installed-version"]
    CheckMarker --> Match{"Version Matches?"}
    Match -->|Yes| Skip["Preserve Installed Skills"]
    Match -->|No| CompareHash{"Hash matches known shipped version?"}
    CompareHash -->|Yes| Upgrade["Safely Upgrade SKILL.md"]
    CompareHash -->|No| Preserve["Keep User-Edited Skill"]
```
*Sources: `[crates/tui/src/skills/system.rs:1-108]()`, `[crates/tui/src/skills/system/tests.rs:1-130]()`*

---

## 3. Community Skill Discovery and Installation

The community installer handles remote packages securely without external daemon processes [crates/tui/src/skills/install.rs:1-39]().

### Install Sources (`InstallSource`)
Users can specify installation targets using three schemas parsed via `InstallSource::parse` [crates/tui/src/skills/install.rs:135-147]():
1. **GitHub Repositories**: `github:owner/repo` resolving to archive tarballs [crates/tui/src/skills/install.rs:138-142]().
2. **Direct URLs**: Direct `http(s)://` tarball addresses [crates/tui/src/skills/install.rs:143-145]().
3. **Registry Lookups**: Curated names looked up through `DEFAULT_REGISTRY_URL` [crates/tui/src/skills/install.rs:97-99, 146-148]().

### Safety Guards and Validation
- **Path Traversal Prevention**: Tarball extraction rejects `..` segments, absolute paths, and symlinks within the skill subtree [crates/tui/src/skills/install.rs:21-33]().
- **Size Bounds**: Enforces `DEFAULT_MAX_SIZE_BYTES` (5 MiB) to guard against gzip bombs [crates/tui/src/skills/install.rs:101-102]().
- **Network Policy Gating**: All remote requests evaluate against [`crate::network_policy::NetworkPolicy`] [crates/tui/src/skills/install.rs:5-7, 51]().
- **Metadata Separation**: Writes `.installed-from` and `.trusted` markers locally, rejecting any incoming root metadata from archives [crates/tui/src/skills/install.rs:108-129]().

```mermaid
graph TD
    UserCommand["User runs /skill install"] --> ParseSource["InstallSource::parse"]
    ParseSource --> NetworkCheck{"Network Policy Check"}
    NetworkCheck -->|Denied| Denied["Return NetworkDenied"]
    NetworkCheck -->|Approved| Download["Fetch Tarball via HTTP"]
    Download --> Validate["Validate Size & Path Traversal"]
    Validate -->|Fail| Abort["Reject Extraction (Atomic Cleanup)"]
    Validate -->|Pass| TempExtract["Extract to Temp Dir"]
    TempExtract --> AtomicRename["Atomic Rename to ~/.codewhale/skills/"]
    AtomicRename --> WriteMarker["Write .installed-from marker"]
```
*Sources: `[crates/tui/src/skills/install.rs:1-151]()`*

---

## 4. Skill Activation and Command Dispatch

Runtime invocation of skills is orchestrated via slash commands (`/skill` and `/skills`), mapping text commands to active agent instructions.

### Core Dispatch Functions
- `discover_visible_skills()`: Scans workspace and user directories, merging active plugins via `discover_for_workspace_and_dir_with_mode_and_plugins` [crates/tui/src/commands/groups/skills/skills.rs:31-38]().
- `run_skill_by_name()`: Looks up requested names (with friendly aliases like `new` mapping to `skill-creator`) [crates/tui/src/commands/groups/skills/skills.rs:45-57]().
- `activate_skill()`: Verifies user invocation privileges and plugin provenance before injecting the skill markdown body into `app.active_skill` [crates/tui/src/commands/groups/skills/skills.rs:77-111]().

```mermaid
graph TD
    UserSlash["User types /skill <name>"] --> Dispatcher["commands::groups::skills::skills.rs"]
    Dispatcher --> Discover["discover_visible_skills()"]
    Discover --> RegistryLookup["SkillRegistry::get(name)"]
    RegistryLookup --> CheckInvocable{"User Invocable?"}
    CheckInvocable -->|No| Err["Return CommandResult::error"]
    CheckInvocable -->|Yes| VerifyProvenance["provenance.verify_for()"]
    VerifyProvenance --> InjectContext["Inject Body into app.active_skill"]
    InjectContext --> LogSystem["Add HistoryCell::System (Activated)"]
```
*Sources: `[crates/tui/src/commands/groups/skills/skills.rs:1-133]()`*

---

## 5. System-to-Code Architecture Mapping

The following diagram bridges natural language skill concepts to underlying Rust code entities across the TUI and engine crates.

```mermaid
graph TD
    NL_Skill["Natural Language: /skill <name>"] --> Code_Cmd["commands::groups::skills::skills.rs::activate_skill()"]
    NL_Catalog["System Skills Catalog"] --> Code_Sys["skills::system::install_system_skills()"]
    NL_Install["Community Installer"] --> Code_Install["skills::install::InstallSource"]
    NL_Frontmatter["SKILL.md Frontmatter"] --> Code_Front["skills::frontmatter::parse_frontmatter()"]

    Code_Cmd --> AppState["tui::app::App.active_skill"]
    Code_Sys --> MarkerFile[".system-installed-version"]
    Code_Install --> NetPolicy["network_policy::NetworkPolicy"]
    Code_Front --> Reg["skills::SkillRegistry"]
```
*Sources: `[crates/tui/src/commands/groups/skills/skills.rs:1-133](), [crates/tui/src/skills/system.rs:1-55](), [crates/tui/src/skills/install.rs:1-147]()`*

---

# Page: Plugins and Extension Host

# Plugins and Extension Host

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [crates/cli/src/config_bundles.rs](crates/cli/src/config_bundles.rs)
- [crates/config/src/catalog/configured.rs](crates/config/src/catalog/configured.rs)
- [crates/config/src/persistence.rs](crates/config/src/persistence.rs)
- [crates/config/tests/fixtures/custom_models.toml](crates/config/tests/fixtures/custom_models.toml)
- [crates/tui/extension-host/build.mjs](crates/tui/extension-host/build.mjs)
- [crates/tui/extension-host/src/main.ts](crates/tui/extension-host/src/main.ts)
- [crates/tui/extension-host/test/harness.mjs](crates/tui/extension-host/test/harness.mjs)
- [crates/tui/extension-host/test/host.test.mjs](crates/tui/extension-host/test/host.test.mjs)
- [crates/tui/plugins/computer-use.upstream-sha](crates/tui/plugins/computer-use.upstream-sha)
- [crates/tui/plugins/computer-use/README.md](crates/tui/plugins/computer-use/README.md)
- [crates/tui/plugins/computer-use/mcp/server.mjs](crates/tui/plugins/computer-use/mcp/server.mjs)
- [crates/tui/plugins/computer-use/skills/computer-use/SKILL.md](crates/tui/plugins/computer-use/skills/computer-use/SKILL.md)
- [crates/tui/plugins/computer-use/src/backends/darwin-accessibility.m](crates/tui/plugins/computer-use/src/backends/darwin-accessibility.m)
- [crates/tui/plugins/computer-use/src/backends/darwin.mjs](crates/tui/plugins/computer-use/src/backends/darwin.mjs)
- [crates/tui/plugins/computer-use/src/tools.mjs](crates/tui/plugins/computer-use/src/tools.mjs)
- [crates/tui/plugins/computer-use/tests/darwin.test.mjs](crates/tui/plugins/computer-use/tests/darwin.test.mjs)
- [crates/tui/plugins/computer-use/tests/fixtures/fake-backend.mjs](crates/tui/plugins/computer-use/tests/fixtures/fake-backend.mjs)
- [crates/tui/plugins/computer-use/tests/grants.test.mjs](crates/tui/plugins/computer-use/tests/grants.test.mjs)
- [crates/tui/plugins/computer-use/tests/server-targets.test.mjs](crates/tui/plugins/computer-use/tests/server-targets.test.mjs)
- [crates/tui/plugins/computer-use/tests/wait-for.test.mjs](crates/tui/plugins/computer-use/tests/wait-for.test.mjs)
- [crates/tui/src/commands/groups/plugins/kimi_import.rs](crates/tui/src/commands/groups/plugins/kimi_import.rs)
- [crates/tui/src/commands/groups/plugins/legacy.rs](crates/tui/src/commands/groups/plugins/legacy.rs)
- [crates/tui/src/commands/groups/plugins/mod.rs](crates/tui/src/commands/groups/plugins/mod.rs)
- [crates/tui/src/commands/groups/plugins/render.rs](crates/tui/src/commands/groups/plugins/render.rs)
- [crates/tui/src/commands/groups/plugins/tests.rs](crates/tui/src/commands/groups/plugins/tests.rs)
- [crates/tui/src/core/engine/child_host.rs](crates/tui/src/core/engine/child_host.rs)
- [crates/tui/src/extension_host/core_call.rs](crates/tui/src/extension_host/core_call.rs)
- [crates/tui/src/extension_host/mod.rs](crates/tui/src/extension_host/mod.rs)
- [crates/tui/src/extension_host/protocol.rs](crates/tui/src/extension_host/protocol.rs)
- [crates/tui/src/extension_host/registry.rs](crates/tui/src/extension_host/registry.rs)
- [crates/tui/src/extension_host/supervisor.rs](crates/tui/src/extension_host/supervisor.rs)
- [crates/tui/src/extension_host/tests.rs](crates/tui/src/extension_host/tests.rs)
- [crates/tui/src/extension_host/tool.rs](crates/tui/src/extension_host/tool.rs)
- [crates/tui/src/plugins/builtin.rs](crates/tui/src/plugins/builtin.rs)
- [crates/tui/src/plugins/builtin_tests.rs](crates/tui/src/plugins/builtin_tests.rs)
- [crates/tui/src/plugins/context.rs](crates/tui/src/plugins/context.rs)
- [crates/tui/src/plugins/discovery.rs](crates/tui/src/plugins/discovery.rs)
- [crates/tui/src/plugins/install/dsh.rs](crates/tui/src/plugins/install/dsh.rs)
- [crates/tui/src/plugins/install/dsh_tests.rs](crates/tui/src/plugins/install/dsh_tests.rs)
- [crates/tui/src/plugins/manifest.rs](crates/tui/src/plugins/manifest.rs)
- [crates/tui/src/plugins/marketplace/mod.rs](crates/tui/src/plugins/marketplace/mod.rs)
- [crates/tui/src/plugins/matcher.rs](crates/tui/src/plugins/matcher.rs)
- [crates/tui/src/plugins/mod.rs](crates/tui/src/plugins/mod.rs)
- [crates/tui/src/plugins/recommend.rs](crates/tui/src/plugins/recommend.rs)
- [crates/tui/src/plugins/registry.rs](crates/tui/src/plugins/registry.rs)
- [crates/tui/src/plugins/tests.rs](crates/tui/src/plugins/tests.rs)
- [crates/tui/src/plugins/types.rs](crates/tui/src/plugins/types.rs)
- [crates/tui/src/session_secret_scrub.rs](crates/tui/src/session_secret_scrub.rs)
- [crates/tui/src/tools/request_plugin_install.rs](crates/tui/src/tools/request_plugin_install.rs)
- [crates/tui/src/tui/plugin_suggestions.rs](crates/tui/src/tui/plugin_suggestions.rs)
- [docs/EXTENSIONS.md](docs/EXTENSIONS.md)
- [docs/PLUGINS.md](docs/PLUGINS.md)
- [docs/PLUGIN_BUNDLES.md](docs/PLUGIN_BUNDLES.md)
- [docs/design/TS_EXTENSION_HOST.md](docs/design/TS_EXTENSION_HOST.md)
- [docs/zh_hans/EXTENSIONS.md](docs/zh_hans/EXTENSIONS.md)

</details>



## Purpose and Scope
This document specifies the technical architecture of Codewhale's extensibility subsystem. It covers the declarative plugin bundle format, discovery rules, manifest validation, the persistent trust and capability registry, the `/plugin` command interface, the TypeScript extension host supervisor and its IPC protocol, capability ticketing for nested core calls, and built-in plugins such as Computer Use.

---

## 1. Plugin Bundles, Discovery and Manifests

Codewhale relies on a sandboxed, declarative bundle format that separates extension metadata from execution logic. Discovery operates across two primary roots without executing or downloading arbitrary code during the scan phase:
* **User Root:** `~/.codewhale/plugins/<name>/` `[docs/PLUGIN_BUNDLES.md:28-28]()`
* **Workspace Root:** `<workspace>/.codewhale/plugins/<name>/` `[docs/PLUGIN_BUNDLES.md:29-29]()`

The bundle catalog respects an internal precedence order: built-in bundles take highest priority, followed by user-installed bundles, and lastly workspace-local bundles. The first valid manifest discovered for a given plugin name suppresses subsequent matches, preventing workspace repositories from shadowing user-installed extensions `[docs/PLUGIN_BUNDLES.md:34-37]`.

### Manifest Standards and Formats
Codewhale recognizes four manifest layouts, prioritizing standard Agent Plugins v1.0.0 structures while preserving backward compatibility:
1. `plugin.json` — Standard Agent Plugins v1.0.0 manifest `[docs/PLUGIN_BUNDLES.md:23-23]()`.
2. `kimi.plugin.json` — Compatible Kimi Skills/MCP subset `[docs/PLUGIN_BUNDLES.md:24-24]()`.
3. `plugin.toml` — Legacy Codewhale format (`schema_version = 1`) `[docs/PLUGIN_BUNDLES.md:25-25]`, `[docs/PLUGIN_BUNDLES.md:104-106]()`.
4. `.claude-plugin/plugin.json` — Compatible Claude extension subset `[docs/PLUGIN_BUNDLES.md:26-26]()`.

All variations parse into a unified internal representation (`PluginManifest`), ensuring consistent security validation and capability hashing `[docs/PLUGIN_BUNDLES.md:71-75]`, `[crates/tui/src/plugins/manifest.rs:33-61]()`. Component paths (skills, commands, agents, hooks, native extension host modules) are checked against path traversal, symbolic links, and Windows reparse points `[docs/PLUGIN_BUNDLES.md:38-39]`, `[docs/PLUGIN_BUNDLES.md:150-155]()`.

```mermaid
graph TD
    subgraph "Discovery Scope"
        A["User Root (~/.codewhale/plugins/)"] --> C["discovery::discover_with_config"]
        B["Workspace Root (.codewhale/plugins/)"] --> C
        D["Built-in Snapshots"] --> C
    end

    subgraph "Manifest Normalization"
        C --> E["manifest::PluginManifest"]
        E --> F["plugin.json (Agent Plugins v1.0.0)"]
        E --> G["kimi.plugin.json"]
        E --> H["plugin.toml (Legacy)"]
        E --> I[".claude-plugin/plugin.json"]
    end

    subgraph "Validation & Security"
        E --> J["Path Traversal & Symlink Check"]
        E --> K["Capability & Hash Generation"]
    end

    Sources: "docs/PLUGIN_BUNDLES.md:20-40, crates/tui/src/plugins/manifest.rs:33-61"
```

Sources: `docs/PLUGIN_BUNDLES.md:20-40`, `crates/tui/src/plugins/manifest.rs:33-61`

---

## 2. Plugin Registry and Trust Contract

The core plugin manager (`PluginRegistry`) tracks loaded extensions, their trust state, capability hashes, and active operational mode `[crates/tui/src/plugins/registry.rs:66-86]()`.

### Trust and State Persistence
State is persisted in a local JSON sidecar (`PluginStateFile`) containing schema version tracking, enablement flags, and cryptographic trust receipts (`TrustReceipt`) `[crates/tui/src/plugins/registry.rs:27-64]()`. Each receipt binds a specific bundle `content_hash` and `capability_hash` to a review timestamp `[crates/tui/src/plugins/registry.rs:57-64]`. 

Discovery never automatically grants trust. New user and workspace bundles are marked as untrusted and disabled by default `[docs/PLUGIN_BUNDLES.md:61-63]()`. Activation requires explicit validation against the `codewhale-plugin-capabilities-v3` activation policy `[docs/PLUGIN_BUNDLES.md:65-68]()`.

Sources: `crates/tui/src/plugins/registry.rs:1-86`, `crates/tui/src/plugins/manifest.rs:182-188`

---

## 3. Command Surface and Marketplace

User interaction with plugins is governed by the `/plugin` command group (`PluginsCommands` and `PluginsCmd`) implemented within the TUI command subsystem `[crates/tui/src/commands/groups/plugins/mod.rs:56-88]()`.

### Verb Dispatch and Facets
The portable command router consumes `CommandCapabilities::WORKSPACE`, `CommandCapabilities::PRESENTATION`, and `CommandCapabilities::PLUGIN` via `CommandContexts` `[crates/tui/src/commands/groups/plugins/mod.rs:80-102]()`. Supported subcommands include:
* `list`, `show <selector>` — Inventory inspection and bundle details `[crates/tui/src/commands/groups/plugins/mod.rs:152-169]()`.
* `install`, `update`, `uninstall`, `enable`, `disable`, `trust`, `revoke` — Lifecycle and trust management `[crates/tui/src/commands/groups/plugins/mod.rs:66-71]()`.
* `import kimi`, `import dsh` — External migration adapters for Kimi and OpenCode/DSH bundles `[crates/tui/src/commands/groups/plugins/mod.rs:160-163]()`.
* `marketplace` — Remote plugin discovery and suggestion handling `[crates/tui/src/commands/groups/plugins/mod.rs:159-159]()`.

Sources: `crates/tui/src/commands/groups/plugins/mod.rs:56-170`

---

## 4. TypeScript Extension Host Supervisor and Protocol

The TypeScript extension host (`crates/tui/extension-host`) runs as an isolated Bun or Node subprocess managed by the Rust core via `ExtensionHostManager` and `supervisor.rs` `[crates/tui/src/extension_host/supervisor.rs:1-25]`, `[crates/tui/src/extension_host/mod.rs:1-15]()`.

### Tiers and Sandboxing
The supervisor supports two isolation tiers (`HostTier`):
* **Plugin Tier:** Runs third-party reviewed extensions with restricted file and network access `[crates/tui/src/extension_host/supervisor.rs:20-25]()`.
* **Builtin Tier:** Reserved for core-provided extension modules `[crates/tui/src/extension_host/supervisor.rs:20-25]()`.

The host process is executed under an operating-system sandbox (`HostSandbox`):
* **macOS:** Enforced via Seatbelt (`sandbox-exec`) denying unauthorized filesystem and network access `[crates/tui/src/extension_host/supervisor.rs:37-38]()`.
* **Linux:** Enforced via bubblewrap (`bwrap`), masking sensitive credential stores and restricting system access while preserving access to project configuration and source files `[crates/tui/src/extension_host/supervisor.rs:39-48]()`.
* **Windows:** Enforced using an LPAC AppContainer with zero network capabilities, governed by job objects `[crates/tui/src/extension_host/supervisor.rs:49-54]()`.

### Memory Enforcement and IPC Protocol
Memory usage is capped at 1 GiB using platform-native controls: `RLIMIT_DATA` on Linux, Job Object limits on Windows, and jetsam limits / heartbeat surveillance on macOS `[crates/tui/src/extension_host/supervisor.rs:86-102]()`.

Communication between the Rust core and the extension host uses a length-prefixed binary framing protocol with the `CWX1` magic byte header (`protocol::encode_frame`), followed by JSON-encoded payload messages `[crates/tui/extension-host/src/protocol.generated.ts]`, `[crates/tui/src/extension_host/tests.rs:101-140]()`.

```mermaid
graph TD
    subgraph "Rust Core"
        A["ExtensionHostManager"] -->|Spawns Bounded Process| B["Host Process Supervisor"]
        B -->|Encodes Frame (CWX1 + JSON)| C["Tokio Async Writer"]
    end

    subgraph "OS Sandbox Boundary"
        C -->|Stdin / Stdout Pipe| D["Bubblewrap / Seatbelt / LPAC"]
        D --> E["Bun / Node Extension Host Runtime"]
    end

    subgraph "TypeScript Host"
        E --> F["extension-host/src/main.ts"]
        F --> G["Plugin Context & Tool Dispatch"]
    end

    Sources: "crates/tui/src/extension_host/supervisor.rs:1-114, crates/tui/src/extension_host/tests.rs:101-140"
```

Sources: `crates/tui/src/extension_host/supervisor.rs:1-114`, `crates/tui/src/extension_host/tests.rs:101-140`, `docs/design/TS_EXTENSION_HOST.md:1-90`

---

## 5. Host-Core Bridge: `core/call` and Capability Tickets

While the TypeScript extension host executes tools in a sandboxed runtime, extension tools may request core-level operations through a controlled bridge (`core/call`) `[docs/design/TS_EXTENSION_HOST.md:47-58]()`.

### Capability Tickets
To prevent privilege escalation, every nested core call requires an opaque cryptographic capability ticket (`Ticket` in `extension_host/ticket.rs`) minted by the Rust core `[docs/design/TS_EXTENSION_HOST.md:63-65]()`. 
* **Ticket Structure:** Consists of 244 random bits indexing validation metadata (`kind`, `tier`, `host_generation`, `owner`, `method`, `target`, `expires`, `uses_left`) `[docs/design/TS_EXTENSION_HOST.md:63-66]()`.
* **Redemption Rules:** `redeem` validates the invocation context under a strict mutex. Expired, replayed, mismatched, or unauthorized ticket presentations trigger an immediate protocol violation and terminate the host process `[docs/design/TS_EXTENSION_HOST.md:67-73]()`.

Sources: `docs/design/TS_EXTENSION_HOST.md:47-90`

---

## 6. Computer-Use Built-in Plugin

Codewhale includes a built-in Computer-Use plugin capable of executing UI automation workflows across Darwin and Linux windowing systems `[crates/tui/plugins/computer-use/README.md]`.

### Snapshot Materialization
The plugin's static assets and MCP server binaries are embedded at compile time and materialized under `$CODEWHALE_HOME/builtin-plugins/snapshots/computer-use-<bundle-digest>/computer-use` on startup `[docs/PLUGIN_BUNDLES.md:41-43]()`. Integrity is verified by comparing exact byte hashes against the pinned upstream reference (`crates/tui/plugins/computer-use.upstream-sha`) `[docs/PLUGIN_BUNDLES.md:44-48]`, `[crates/tui/plugins/computer-use.upstream-sha:1]()`.

Sources: `docs/PLUGIN_BUNDLES.md:41-48`, `crates/tui/plugins/computer-use.upstream-sha:1-2`

---

# Page: Slash Command System

# Slash Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/command-contract/src/facets.rs](crates/command-contract/src/facets.rs)
- [crates/command-contract/src/handler.rs](crates/command-contract/src/handler.rs)
- [crates/command-contract/src/lib.rs](crates/command-contract/src/lib.rs)
- [crates/command-contract/src/tests.rs](crates/command-contract/src/tests.rs)
- [crates/tui/src/commands/contract.rs](crates/tui/src/commands/contract.rs)
- [crates/tui/src/commands/groups/session/control_test_support.rs](crates/tui/src/commands/groups/session/control_test_support.rs)
- [crates/tui/src/commands/groups/session/mod.rs](crates/tui/src/commands/groups/session/mod.rs)
- [crates/tui/src/commands/groups/session/relay.rs](crates/tui/src/commands/groups/session/relay.rs)
- [crates/tui/src/commands/groups/session/remote_control.rs](crates/tui/src/commands/groups/session/remote_control.rs)
- [crates/tui/src/commands/groups/session/remote_env.rs](crates/tui/src/commands/groups/session/remote_env.rs)
- [crates/tui/src/commands/groups/session/rename.rs](crates/tui/src/commands/groups/session/rename.rs)
- [crates/tui/src/commands/groups/session/resume.rs](crates/tui/src/commands/groups/session/resume.rs)
- [crates/tui/src/commands/groups/session/session.rs](crates/tui/src/commands/groups/session/session.rs)
- [crates/tui/src/commands/groups/session/title.rs](crates/tui/src/commands/groups/session/title.rs)
- [crates/tui/src/commands/mod.rs](crates/tui/src/commands/mod.rs)
- [crates/tui/src/remote_control.rs](crates/tui/src/remote_control.rs)
- [crates/tui/src/tui/ui/dispatch.rs](crates/tui/src/tui/ui/dispatch.rs)

</details>



The Codewhale slash command system provides a modular, contract-based command framework inspired by Codex-rs [crates/tui/src/commands/mod.rs:1-7]. Commands are categorized into logical groups (`core`, `config`, `session`, `memory`, `skills`, `plugins`, `utility`), managed through a central registry [crates/tui/src/commands/mod.rs:116-128](), and decoupled from concrete TUI state via least-authority capability facets [crates/command-contract/src/handler.rs:18-22].

This page serves as a high-level parent overview of the slash command framework architecture. 

- For details on command contracts, registration macros, capability bitmasks, facets, host adapters, and the migration manifest, see [Command Contract and Facets](#6.1).
- For a comprehensive catalog of core, config, session, memory, skills, plugins, and utility command groups and their behavior, see [Command Groups Reference](#6.2).

---

## Architecture Overview

Commands enter the system through user input in the TUI composer or headless entrypoints, where they are parsed and dispatched against a global `CommandRegistry` [crates/tui/src/commands/mod.rs:116-128]. Rather than binding handlers directly to concrete terminal types like `App`, contextual handlers receive a restricted bundle of independent capability facets (`CommandContexts`) [crates/tui/src/commands/contract.rs:11-22].

```mermaid
graph TD
    User([UserSlashInput]) --> TUI[TUIComposerOrRunner]
    TUI --> Registry[CommandRegistry]
    Registry --> Dispatch{CommandDispatch}
    Dispatch -->|Pure| PureHandler[PureFunctionHandler]
    Dispatch -->|Contextual| Envelope[CommandContexts]
    Envelope --> Facets[CommandCapabilityFacets]
    Facets --> HostAdapter[TUIHostProxyAdapter]
    HostAdapter --> AppState[ConcreteAppOrHostState]

    sub5["Sources: crates/tui/src/commands/mod.rs, crates/tui/src/commands/contract.rs"]
    style User fill:none,stroke:#000
    style Registry fill:none,stroke:#000
    style Envelope fill:none,stroke:#000
    style AppState fill:none,stroke:#000
```

Sources: [crates/tui/src/commands/mod.rs:1-128](), [crates/tui/src/commands/contract.rs:11-22]()

---

## Capability-Based Least Authority

To enforce security and maintain clear boundaries during the ongoing migration from legacy concrete handlers to portable command contracts, handlers explicitly declare their resource requirements using a bitmask [crates/command-contract/src/handler.rs:18-25]. The dispatcher uses these declarations to populate only the requested facet slots [crates/command-contract/src/handler.rs:18-22].

```mermaid
graph LR
    Command[CommandRegistration] --> Mask[CommandCapabilitiesBitmask]
    Mask -->|BitwiseUnion| Dispatcher[CommandDispatcher]
    Dispatcher -->|Populates| Slots[CommandContextsSlots]
    Slots -->|Example| SessionCtrl[CommandSessionControlContext]
    Slots -->|Example| Workspace[CommandWorkspaceContext]

    sub5["Sources: crates/command-contract/src/handler.rs"]
    style Command fill:none,stroke:#000
    style Mask fill:none,stroke:#000
    style Dispatcher fill:none,stroke:#000
    style Slots fill:none,stroke:#000
```

Sources: [crates/command-contract/src/handler.rs:18-125]()

---

## Command Groups Overview

Commands are partitioned into distinct functional groups. Each group encapsulates a specific operational domain within the terminal agent:

| Command Group | Scope & Purpose | Child Reference |
| :--- | :--- | :--- |
| **Core** | Fundamental session startup, constitution management, fleet bindings, and core diagnostics [crates/tui/src/commands/mod.rs:68-88]. | [Command Groups Reference](#6.2) |
| **Config** | Configuration settings, permissions, status observations, profiles, and secrets storage [crates/command-contract/src/handler.rs:89-103]. | [Command Groups Reference](#6.2) |
| **Session** | Session lifecycle (`/new`, `/save`, `/load`, `/fork`), compaction, renaming (`/rename`), remote control (`/rc`), and relay (`/relay`) [crates/tui/src/commands/groups/session/mod.rs:80-111]. | [Command Groups Reference](#6.2) |
| **Memory** | Note discovery, memory search, retrieval, and indexing operations. | [Command Groups Reference](#6.2) |
| **Skills** | Skill discovery, frontmatter evaluation, activation, and skill cache management. | [Command Groups Reference](#6.2) |
| **Plugins** | Plugin manifests, marketplace inspection, MCP server bindings, and extension tool registration. | [Command Groups Reference](#6.2) |
| **Utility** | Miscellaneous helpers, formatters, and quick-access diagnostic commands. | [Command Groups Reference](#6.2) |

Sources: [crates/tui/src/commands/mod.rs:68-88](), [crates/command-contract/src/handler.rs:89-103](), [crates/tui/src/commands/groups/session/mod.rs:80-111]()

---

# Page: Command Contract and Facets

# Command Contract and Facets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/command-contract/src/facets.rs](crates/command-contract/src/facets.rs)
- [crates/command-contract/src/facets/debug_operations.rs](crates/command-contract/src/facets/debug_operations.rs)
- [crates/command-contract/src/handler.rs](crates/command-contract/src/handler.rs)
- [crates/command-contract/src/lib.rs](crates/command-contract/src/lib.rs)
- [crates/command-contract/src/outcome.rs](crates/command-contract/src/outcome.rs)
- [crates/command-contract/src/tests.rs](crates/command-contract/src/tests.rs)
- [crates/tui/src/commands/contract.rs](crates/tui/src/commands/contract.rs)
- [crates/tui/src/commands/contract/config_policy.rs](crates/tui/src/commands/contract/config_policy.rs)
- [crates/tui/src/commands/contract/debug_operations.rs](crates/tui/src/commands/contract/debug_operations.rs)
- [crates/tui/src/commands/debug_diagnostics_surface_tests.rs](crates/tui/src/commands/debug_diagnostics_surface_tests.rs)
- [crates/tui/src/commands/debug_group.rs](crates/tui/src/commands/debug_group.rs)
- [crates/tui/src/commands/debug_mutation_host_tests.rs](crates/tui/src/commands/debug_mutation_host_tests.rs)
- [crates/tui/src/commands/fixtures/structcopy_baseline.README.md](crates/tui/src/commands/fixtures/structcopy_baseline.README.md)
- [crates/tui/src/commands/fixtures/structcopy_baseline.json](crates/tui/src/commands/fixtures/structcopy_baseline.json)
- [crates/tui/src/commands/groups/session/control_test_support.rs](crates/tui/src/commands/groups/session/control_test_support.rs)
- [crates/tui/src/commands/groups/session/export.rs](crates/tui/src/commands/groups/session/export.rs)
- [crates/tui/src/commands/groups/session/mod.rs](crates/tui/src/commands/groups/session/mod.rs)
- [crates/tui/src/commands/groups/session/relay.rs](crates/tui/src/commands/groups/session/relay.rs)
- [crates/tui/src/commands/groups/session/remote_control.rs](crates/tui/src/commands/groups/session/remote_control.rs)
- [crates/tui/src/commands/groups/session/remote_env.rs](crates/tui/src/commands/groups/session/remote_env.rs)
- [crates/tui/src/commands/groups/session/rename.rs](crates/tui/src/commands/groups/session/rename.rs)
- [crates/tui/src/commands/groups/session/resume.rs](crates/tui/src/commands/groups/session/resume.rs)
- [crates/tui/src/commands/groups/session/session.rs](crates/tui/src/commands/groups/session/session.rs)
- [crates/tui/src/commands/groups/session/structcopy.rs](crates/tui/src/commands/groups/session/structcopy.rs)
- [crates/tui/src/commands/groups/session/title.rs](crates/tui/src/commands/groups/session/title.rs)
- [crates/tui/src/commands/mod.rs](crates/tui/src/commands/mod.rs)
- [crates/tui/src/commands/session_export_test_support.rs](crates/tui/src/commands/session_export_test_support.rs)
- [crates/tui/src/commands/session_structcopy_host.rs](crates/tui/src/commands/session_structcopy_host.rs)
- [crates/tui/src/commands/session_structcopy_host_tests.rs](crates/tui/src/commands/session_structcopy_host_tests.rs)
- [crates/tui/src/commands/session_structcopy_regression_tests.rs](crates/tui/src/commands/session_structcopy_regression_tests.rs)
- [crates/tui/src/commands/traits.rs](crates/tui/src/commands/traits.rs)
- [crates/tui/src/notify/sound_policy.rs](crates/tui/src/notify/sound_policy.rs)
- [crates/tui/src/remote_control.rs](crates/tui/src/remote_control.rs)
- [crates/tui/src/tui/history/latex_render.rs](crates/tui/src/tui/history/latex_render.rs)
- [crates/tui/src/tui/history/message.rs](crates/tui/src/tui/history/message.rs)
- [crates/tui/src/tui/ui/dispatch.rs](crates/tui/src/tui/ui/dispatch.rs)
- [scripts/check-command-migration-manifest.py](scripts/check-command-migration-manifest.py)
- [scripts/command-migration-topology.json](scripts/command-migration-topology.json)
- [scripts/test_check_command_migration_manifest.py](scripts/test_check_command_migration_manifest.py)

</details>



The slash command system in Codewhale provides a modular, contract-based command architecture inspired by Codex-rs. Its primary purpose is to decouple command parsing, metadata, and portable handlers from the concrete terminal UI state (`App`). This separation allows command groups to be migrated cleanly into independent crates while enforcing strict capability boundaries and least-authority access control.

Sources: `crates/tui/src/commands/mod.rs:1-8`, `crates/command-contract/src/facets.rs:1-7`

---

## Command Registry and Registration Protocol

Commands are organized into logical groups (such as core, config, session, memory, skills, plugins, and utility) and registered through a central strategy registry [crates/tui/src/commands/mod.rs:3-6] managed by `CommandRegistry` [crates/tui/src/commands/mod.rs:116-128]. 

The command registration contract is defined by the `RegisterCommand` trait, which exposes command metadata (`CommandInfo`) and dispatches execution via `CommandHandler` [crates/tui/src/commands/mod.rs:140-160]. Handlers fall into two distinct execution strategies:
* `CommandHandler::Pure`: Takes optional raw string arguments without host context.
* `CommandHandler::Contextual`: Declares explicit host requirements using a capability bitmask and accepts a zero-cost view of authorized host facets (`CommandContexts`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CmdUser["Slash Command Input (/help, /model, etc.)"]
        RegistryView["Command Palette & Completion"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Reg["CommandRegistry (crates/tui/src/commands/mod.rs)"]
        Builder["build_registry() (crates/tui/src/commands/mod.rs:118-128)"]
        Groups["groups::all_command_groups() (crates/tui/src/commands/groups)"]
        RegCmd["RegisterCommand Trait (crates/command-contract/src/metadata.rs)"]
        Handler["CommandHandler Enum (crates/command-contract/src/handler.rs:135-145)"]
    end

    CmdUser --> Reg
    RegistryView --> Reg
    Builder --> Reg
    Reg --> Groups
    Groups --> RegCmd
    RegCmd --> Handler

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class CmdUser,RegistryView,Reg,Builder,Groups,RegCmd,Handler default;
```
Sources: `crates/tui/src/commands/mod.rs:116-160`, `crates/command-contract/src/handler.rs:135-145`, `crates/tui/src/commands/traits.rs:11-18`

---

## Command Capabilities Bitmask

To enforce least-authority principles, each contextual command declares its precise host data requirements via a `CommandCapabilities` bitmask [crates/command-contract/src/handler.rs:18-24]. The command dispatcher reads this bitmask during invocation to populate only the requested facet slots inside `CommandContexts`, preventing handlers from accessing unauthorized host subsystems.

The bitmask spans multiple independent domains:
* Session and Model states (`SESSION`, `MODEL`, `COST`, `MODE_POLICY`) [crates/command-contract/src/handler.rs:28-31]
* Environment contexts (`SYSTEM_PROMPT`, `SKILLS`, `WORKSPACE`, `PRESENTATION`, `MEDIA`) [crates/command-contract/src/handler.rs:32-36]
* Feature-specific slices (`MEMORY`, `PROJECT`, `SKILL_GROUP`, `PLUGIN`) [crates/command-contract/src/handler.rs:37-44]
* Lifecycle and Debug sub-authorities (`SESSION_LIFECYCLE`, `SESSION_CONTROL`, `SESSION_EXPORT`, `DEBUG_DIAGNOSTICS`, `DEBUG_RECEIPTS`, etc.) [crates/command-contract/src/handler.rs:45-81]

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        LeastPrivilege["Least-Authority Command Execution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Caps["CommandCapabilities Struct (crates/command-contract/src/handler.rs:23-24)"]
        BitSession["CommandCapabilities::SESSION (crates/command-contract/src/handler.rs:28)"]
        BitModel["CommandCapabilities::MODEL (crates/command-contract/src/handler.rs:29)"]
        BitWorkspace["CommandCapabilities::WORKSPACE (crates/command-contract/src/handler.rs:34)"]
        BitDebug["CommandCapabilities::DEBUG_DIAGNOSTICS (crates/command-contract/src/handler.rs:70)"]
        Contexts["CommandContexts Struct (crates/command-contract/src/handler.rs)"]
    end

    LeastPrivilege --> Caps
    Caps --> BitSession
    Caps --> BitModel
    Caps --> BitWorkspace
    Caps --> BitDebug
    BitSession --> Contexts
    BitModel --> Contexts
    BitWorkspace --> Contexts
    BitDebug --> Contexts

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class LeastPrivilege,Caps,BitSession,BitModel,BitWorkspace,BitDebug,Contexts default;
```
Sources: `crates/command-contract/src/handler.rs:18-125`

---

## Capability Facets and Host Adapters

Command handlers never receive references to the concrete terminal `App` struct [crates/tui/src/commands/contract.rs:11-13]. Instead, they interact exclusively with object-safe trait objects known as facets (`CommandSessionContext`, `CommandModelContext`, `CommandWorkspaceContext`, etc.) [crates/command-contract/src/facets.rs:31-135].

The TUI maintains a synchronous host proxy (`CommandContexts` builder) that instantiates these adapters on-demand [crates/tui/src/commands/contract.rs:15-23]. Each trait method borrows the underlying `App` state only for the duration of that specific operation, ensuring thread safety and preventing direct state corruption by portable command logic.

Sources: `crates/command-contract/src/facets.rs:31-135`, `crates/tui/src/commands/contract.rs:11-23`

---

## Migration Manifest and Topology Gates

Codewhale manages the transition of legacy commands to the portable contract system using a versioned migration topology [scripts/check-command-migration-manifest.py:1-12] declared in `scripts/command-migration-topology.json` and monitored by strict CI gates. 

The `contract.rs` module maintains the `PENDING_GROUPS` frontier array, tracking command groups that still rely on legacy concrete-`App` handlers during incremental migration [crates/tui/src/commands/contract.rs:105-113]. The CI gate python script (`scripts/check-command-migration-manifest.py`) validates bidirectional source scans, ensuring that group extraction proceeds monotonically without unauthorized regressions or partial splits [scripts/test_check_command_migration_manifest.py:100-146].

Sources: `scripts/check-command-migration-manifest.py:1-12`, `crates/tui/src/commands/contract.rs:105-113`, `scripts/test_check_command_migration_manifest.py:100-146`

---

# Page: Command Groups Reference

# Command Groups Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/commands/config_group.rs](crates/tui/src/commands/config_group.rs)
- [crates/tui/src/commands/config_main_host.rs](crates/tui/src/commands/config_main_host.rs)
- [crates/tui/src/commands/groups/config/config.rs](crates/tui/src/commands/groups/config/config.rs)
- [crates/tui/src/commands/groups/config/mod.rs](crates/tui/src/commands/groups/config/mod.rs)
- [crates/tui/src/commands/groups/core/core.rs](crates/tui/src/commands/groups/core/core.rs)
- [crates/tui/src/commands/groups/memory/memory.rs](crates/tui/src/commands/groups/memory/memory.rs)
- [crates/tui/src/commands/groups/memory/mod.rs](crates/tui/src/commands/groups/memory/mod.rs)
- [crates/tui/src/commands/groups/memory/note.rs](crates/tui/src/commands/groups/memory/note.rs)
- [crates/tui/src/commands/groups/mod.rs](crates/tui/src/commands/groups/mod.rs)
- [crates/tui/src/commands/groups/project/mod.rs](crates/tui/src/commands/groups/project/mod.rs)
- [crates/tui/src/commands/groups/skills/mod.rs](crates/tui/src/commands/groups/skills/mod.rs)
- [crates/tui/src/commands/groups/skills/restore.rs](crates/tui/src/commands/groups/skills/restore.rs)
- [crates/tui/src/commands/groups/skills/review.rs](crates/tui/src/commands/groups/skills/review.rs)
- [crates/tui/src/commands/groups/skills/skills.rs](crates/tui/src/commands/groups/skills/skills.rs)
- [crates/tui/src/commands/groups/utility/attachment.rs](crates/tui/src/commands/groups/utility/attachment.rs)
- [crates/tui/src/commands/groups/utility/automation.rs](crates/tui/src/commands/groups/utility/automation.rs)
- [crates/tui/src/commands/groups/utility/jobs.rs](crates/tui/src/commands/groups/utility/jobs.rs)
- [crates/tui/src/commands/groups/utility/mcp.rs](crates/tui/src/commands/groups/utility/mcp.rs)
- [crates/tui/src/commands/groups/utility/mod.rs](crates/tui/src/commands/groups/utility/mod.rs)
- [crates/tui/src/commands/groups/utility/network.rs](crates/tui/src/commands/groups/utility/network.rs)
- [crates/tui/src/commands/groups/utility/task.rs](crates/tui/src/commands/groups/utility/task.rs)
- [crates/tui/src/settings.rs](crates/tui/src/settings.rs)
- [crates/tui/src/tui/views/mod.rs](crates/tui/src/tui/views/mod.rs)
- [tests/portable-config/src/lib.rs](tests/portable-config/src/lib.rs)

</details>



This page catalogs the core, config, session, memory, skills, plugins, and utility command groups within Codewhale. It details their behavior, implementation patterns, capability facets, and underlying handlers.

---

## 1. Core Command Group

The core command group provides fundamental terminal interactions, session resetting, exit routines, help screens, and model management (`help`, `clear`, `exit`, `model`). These commands coordinate directly with the `App` state struct and render modals or modify session execution.

*   **`help [topic]`**: Dispatched via `help` in `crates/tui/src/commands/groups/core/core.rs:20-79`. Renders either the `HelpView` modal or specific command usage/aliases, including support for discovered skills and user command metadata.
*   **`clear`**: Clears conversation history subject to background worker and session transition locks (`crates/tui/src/commands/groups/core/core.rs:151-183`). Minting a fresh session ID via `uuid::Uuid::new_v4()` prevents checkpoint fragmentation.
*   **`model`**: Inspects or modifies active provider models and routing parameters.

```mermaid
title "Core Command Dispatch Flow"
graph TD
    UserCmd[""User Input Space: /help /clear""] --> Dispatcher[""crates/tui/src/commands""]
    Dispatcher --> CoreGroup[""Core Commands crates/tui/src/commands/groups/core/core.rs""]
    CoreGroup -->|help| HelpFn[""help(app: &mut App, topic: Option<&str>)"""]
    CoreGroup -->|clear| ClearFn[""clear(app: &mut App)""]
    HelpFn --> ViewStack[""App::view_stack (ModalKind::Help)""]
    ClearFn --> SessionReset[""Session Transition & Offline Queue Reset""]
```

Sources: `crates/tui/src/commands/groups/core/core.rs:1-183`

---

## 2. Config Command Group

The config command group manages persistent user preferences, global settings, model parameters, theme definitions, network policies, and execution rules (`config`, `settings`, `theme`, `trust`, `mode`, `workbar`, `pet`, `login`, `logout`, `auth`).

As detailed in `crates/tui/src/commands/groups/config/mod.rs:138-193`, commands are organized into portable handlers (`portable_handlers()`) that consume specific capability bits such as `CommandCapabilities::CONFIG`, `CommandCapabilities::PRESENTATION`, `CommandCapabilities::TRUST`, and `CommandCapabilities::PET`.

*   **`/config [ask-rules|status|<key> [value]]`**: Inspects or mutates configuration documents via `codewhale_config` and `crates/tui/src/commands/config_main_host.rs`.
*   **`/settings [text]`**: Manages TUI preferences and unified settings persistence stored in `settings.toml` (`crates/tui/src/settings.rs:1-20`).
*   **`/theme [name|underwater|custom:<name>|schema|path]`**: Adjusts visual themes and surface styling.
*   **`/trust [on|off [--save]|add <path>|remove <path>|list]`**: Controls workspace trust boundaries and file validation (`crates/tui/src/commands/groups/config/config.rs:36`).
*   **`/workbar [bottom|top|left|right|off|tasks|agents|context|pinned] [--save]`**: Configures the terminal work surface and layout rails (`crates/tui/src/commands/groups/config/mod.rs:57-64`).

```mermaid
title "Configuration Mutation Data Flow"
ConfigInput[""Command: /config <key> <value>""] --> ConfigHandler[""portable_handlers() crates/tui/src/commands/groups/config/mod.rs""]
ConfigHandler --> HostFacade[""config_main_host.rs:set_config_value""]
HostFacade --> SettingsStore[""Settings::transact / Settings.toml""]
HostFacade --> LiveApp[""App State Mirroring""]
```

Sources: `crates/tui/src/settings.rs:1-172`, `crates/tui/src/commands/groups/config/mod.rs:1-193`, `crates/tui/src/commands/groups/config/config.rs:10-43`, `crates/tui/src/commands/config_main_host.rs:1-154`

---

## 3. Session Command Group

The session command group controls lifecycle states, checkpointing, branching, forking, and history export of working threads. 

*   **Session Management**: Interacts with `SessionManager` to persist, resume, or fork conversation threads (`crates/tui/src/views/mod.rs:57`).
*   **Session Transitions**: Enforces guards against active background tasks or subagent delegations before resetting or switching active session contexts.

Sources: `crates/tui/src/views/mod.rs:46-91`

---

## 4. Memory Command Group

The memory command group provides interfaces to Codewhale's native structured memory database and persistent workspace notes.

*   **`/memory [status|path|search <query>|get <numeric-id>|remember [global|workspace] <note>|import|export|reindex|clear <scope> --confirm|help]`**: Interacts with `CommandMemoryContext` (`crates/tui/src/commands/groups/memory/memory.rs:4-7`). It enforces that the authoritative structured SQLite database is never edited directly as raw text.
*   **`/note`**: Manages persistent markdown notes (`notes.md`) located in `.codewhale/` or legacy `.deepseek/` directories with strict workspace path jail enforcement (`crates/tui/src/commands/groups/memory/note.rs:12-47`).

```mermaid
title "Memory and Note Dispatch Architecture"
MemoryCmd[""Command: /memory or /note""] --> MemoryGroup[""crates/tui/src/commands/groups/memory/""]
MemoryGroup -->|/memory| MemoryFacet[""CommandMemoryContext (SQLite DB)""]
MemoryGroup -->|/note| NoteHandler[""notes_path() & workspace validation""]
NoteHandler --> WorkspaceNotes["".codewhale/notes.md""]
```

Sources: `crates/tui/src/commands/groups/memory/memory.rs:1-142`, `crates/tui/src/commands/groups/memory/note.rs:1-177`

---

## 5. Skills Command Group

The skills command group handles skill discovery, activation, installation, and inspection.

*   **`/skill <name> [task]`**: Discovers enabled skills via `discover_visible_skills()` (`crates/tui/src/commands/groups/skills/skills.rs:31-39`), verifies plugin provenance signatures, injects instruction blocks into the session context, and optionally dispatches an initial user message (`crates/tui/src/commands/groups/skills/skills.rs:62-74`).
*   **`/skills`**: Invokes management views and lists available native and plugin-backed skills, accompanied by validation warnings (`crates/tui/src/views/mod.rs:74`).

Sources: `crates/tui/src/commands/groups/skills/skills.rs:1-167`, `crates/tui/src/views/mod.rs:46-91`

---

## 6. Plugins and Extensions Command Group

The plugins and extensions command group provides unified inventory, hook management, and extension host supervision (`crates/tui/src/views/mod.rs:75-77`).

*   **Extensions Inventory Modal (`ModalKind::Extensions`)**: Read-only inventory displaying active hooks, plugins, skills, and MCP servers. Mutations delegate to underlying command controllers (`crates/tui/src/views/mod.rs:75-77`).
*   **Marketplace and Imports**: Manages external bundle formats and Claude plugin imports.

Sources: `crates/tui/src/views/mod.rs:46-91`

---

## 7. Utility Command Group

The utility command group manages background jobs, file attachments, Model Context Protocol (MCP) integrations, network permissions, task runners, and automatic software updates (`crates/tui/src/commands/groups/utility/mod.rs:1-11`).

*   **`/mcp`**: Manages Model Context Protocol servers (stdio and HTTP transports), initialization, recommendations, validation checks, and OAuth login flows (`crates/tui/src/commands/groups/utility/mcp.rs:17-21`).
*   **`/network`**: Configures the persistent network allow/deny lists and default policies (`prompt`, `allow`, `deny`) stored in `config.toml` (`crates/tui/src/commands/groups/utility/network.rs:14-18`).
*   **`/task`, `/automation`, `/jobs`, `/attach`, `/update`**: Handles background execution controls and file attachments (`crates/tui/src/commands/groups/utility/mod.rs:19-41`).

```mermaid
title "Utility Command Routing"
UtilityInput[""User Command: /mcp, /network, /task""] --> UtilityGroup[""crates/tui/src/commands/groups/utility/""]
UtilityGroup -->|/mcp| McpDispatcher[""McpCmd -> AppAction::Mcp""]
UtilityGroup -->|/network| NetworkDispatcher[""NetworkCmd -> config.toml mutation""]
UtilityGroup -->|/task| TaskDispatcher[""TaskCmd -> Background Task Manager""]
```

Sources: `crates/tui/src/commands/groups/utility/mod.rs:1-44`, `crates/tui/src/commands/groups/utility/mcp.rs:1-152`, `crates/tui/src/commands/groups/utility/network.rs:1-207`

---

# Page: Providers, Models and Configuration

# Providers, Models and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/provider.rs](crates/config/src/provider.rs)
- [crates/config/src/provider_defaults.rs](crates/config/src/provider_defaults.rs)
- [crates/config/src/provider_kind.rs](crates/config/src/provider_kind.rs)
- [crates/config/src/tests.rs](crates/config/src/tests.rs)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/config/models.rs](crates/tui/src/config/models.rs)
- [crates/tui/src/config/tests.rs](crates/tui/src/config/tests.rs)
- [crates/tui/src/config_persistence.rs](crates/tui/src/config_persistence.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/tui/model_picker.rs](crates/tui/src/tui/model_picker.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of configuration loading, provider management, model route resolution, LLM wire communication, and telemetry within Codewhale. Codewhale relies on an integrated subsystem to parse local `config.toml` profiles, manage credentials, resolve dynamic provider descriptors, and execute HTTP inference requests against OpenAI-compatible and native model endpoints (`[crates/tui/src/config.rs:1-48]()`, `[crates/config/src/lib.rs:1-58]()`).

For deeper technical implementation details, refer to the child pages linked throughout this document.

---

### Configuration System

Codewhale loads layered configuration from `config.toml`, `permissions.toml`, environment variables, and workspace-local `.env` files (`[docs/CONFIGURATION.md:1-16]()`). The configuration loading engine processes user-global settings, profiles, atomic mutations, and secure credential storage via system keyrings or environment fallbacks (`[crates/config/src/lib.rs:102-124]()`).

For details, see [Configuration System](#7.1).

Sources: `[docs/CONFIGURATION.md:1-48]`, `[crates/config/src/lib.rs:102-124]()`

---

### Provider Registry and Route Resolution

The provider registry catalogs available AI services via `ProviderKind` identifiers, static descriptor maps, and live `models.dev` bundles (`[docs/PROVIDERS.md:14-38]`, `[crates/tui/src/config.rs:71-143]()`). The route resolver evaluates capabilities, endpoint readiness, and model constraints to select the optimal execution path during interactive selections or headless runs (`[crates/tui/src/tui/provider_picker.rs:38-50]()`).

For details, see [Provider Registry and Route Resolution](#7.2).

Sources: `[docs/PROVIDERS.md:14-38]`, `[crates/tui/src/config.rs:71-143]`, `[crates/tui/src/tui/provider_picker.rs:38-50]()`

Title: Configuration and Provider Routing Pipeline
```mermaid
graph TD
    UserConfig["ConfigLoad"] -->|Reads| ConfigToml["ConfigToml"]
    ConfigToml -->|Resolves| ProviderIdentity["ProviderIdentity"]
    ProviderIdentity -->|Selects| ProviderKind["ProviderKind"]
    ProviderKind -->|Routes via| RouteResolver["RouteResolver"]
    RouteResolver -->|Dispatches| CodewhaleClient["CodewhaleClient"]
```
Sources: `[crates/tui/src/config.rs:71-143]`, `[crates/config/src/lib.rs:1-58]()`

---

### LLM Client and Wire Formats

Inference execution is handled by `CodewhaleClient`, which manages HTTP sessions, request formatting, streaming chunks, backpressure, and automatic retries (`[crates/tui/src/client.rs:1-41]()`). The client handles chat completions, native responses, and alternative wire protocols (such as Anthropic Messages or reasoning-specific payloads) (`[crates/tui/src/client/chat.rs:1-32]()`).

For details, see [LLM Client and Wire Formats](#7.3).

Sources: `[crates/tui/src/client.rs:1-41]`, `[crates/tui/src/client/chat.rs:1-32]()`

Title: Inference Dispatch and Wire Protocol Routing
```mermaid
graph TD
    ProviderPicker["provider_picker.rs"] -->|Configures| RouteRequest["RouteRequest"]
    RouteRequest -->|Invokes| CodewhaleClient["CodewhaleClient"]
    CodewhaleClient -->|Streams| ChatCompletions["crates/tui/src/client/chat.rs"]
    ChatCompletions -->|Parses SSE| StreamEventBox["StreamEventBox"]
```
Sources: `[crates/tui/src/client.rs:1-41]`, `[crates/tui/src/client/chat.rs:1-32]`, `[crates/tui/src/tui/provider_picker.rs:38-50]()`

---

### Pricing, Billing and Telemetry

Codewhale calculates route billing using internal pricing tables, provider coverage mappings, and scorecards (`[config.example.toml:1-97]()`). The telemetry subsystem (`codewhale_telemetry`) tracks aggregate usage, metrics, duration buckets, and structured exit classes for monitoring execution health (`[crates/cli/src/lib.rs:31-34]()`).

For details, see [Pricing, Billing and Telemetry](#7.4).

Sources: `[crates/cli/src/lib.rs:31-34]`, `[config.example.toml:1-97]()`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/provider.rs](crates/config/src/provider.rs)
- [crates/config/src/provider_defaults.rs](crates/config/src/provider_defaults.rs)
- [crates/config/src/provider_kind.rs](crates/config/src/provider_kind.rs)
- [crates/config/src/tests.rs](crates/config/src/tests.rs)
- [crates/secrets/Cargo.toml](crates/secrets/Cargo.toml)
- [crates/secrets/src/lib.rs](crates/secrets/src/lib.rs)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/commands/config_group.rs](crates/tui/src/commands/config_group.rs)
- [crates/tui/src/commands/config_main_host.rs](crates/tui/src/commands/config_main_host.rs)
- [crates/tui/src/commands/groups/config/config.rs](crates/tui/src/commands/groups/config/config.rs)
- [crates/tui/src/commands/groups/config/mod.rs](crates/tui/src/commands/groups/config/mod.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/config/models.rs](crates/tui/src/config/models.rs)
- [crates/tui/src/config/tests.rs](crates/tui/src/config/tests.rs)
- [crates/tui/src/config_persistence.rs](crates/tui/src/config_persistence.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/settings.rs](crates/tui/src/settings.rs)
- [crates/tui/src/tui/model_picker.rs](crates/tui/src/tui/model_picker.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [crates/tui/src/tui/views/mod.rs](crates/tui/src/tui/views/mod.rs)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [tests/portable-config/src/lib.rs](tests/portable-config/src/lib.rs)

</details>



## Purpose and Scope

The Configuration System manages runtime posture, model routing, provider credentials, and persistent user preferences across Codewhale. It bridges user intent—expressed via CLI flags, environment variables, `config.toml`, `permissions.toml`, and `settings.toml`—into strongly typed Rust configurations consumed by the TUI (`crates/tui/src/config.rs` [crates/tui/src/config.rs:1-169]()), the agent engine, and the runtime servers.

Sources: `crates/tui/src/config.rs` [crates/tui/src/config.rs:1-169](), `docs/CONFIGURATION.md` [docs/CONFIGURATION.md:1-50]()

---

## Configuration Files and Schema Architecture

Codewhale separates control-plane settings, project permissions, and user preferences across distinct persistent artifacts stored within `$CODEWHALE_HOME` (defaulting to `~/.codewhale/`):

- **`config.toml`**: The primary control-plane document. It defines active providers, model preferences, reasoning effort, tool timeouts, and custom provider endpoints (`CONFIG_FILE_NAME` in `crates/config/src/lib.rs` [crates/config/src/lib.rs:102-102]()).
- **`permissions.toml`**: Declares tool execution rules, allowed approval policies, and sandbox postures (`PERMISSIONS_FILE_NAME` in `crates/config/src/lib.rs` [crates/config/src/lib.rs:103-103]()).
- **`settings.toml`**: Stores persistent user interface preferences such as color themes, view states, and font choices, managed independently from project-level config (`SETTINGS_FILE_NAME` in `crates/tui/src/settings.rs` [crates/tui/src/settings.rs:20-20]()).
- **`.env`**: Workspace-local overrides for literal built-in-provider credentials, strictly bounded to 1 MiB and rejecting symbolic links or variable expansion for security.

```mermaid
graph TD
    subcode["Code Entity Space"]
    subgraph Storage["Storage Layer"]
        CT["ConfigToml (crates/config/src/lib.rs)"]
        ST["Settings (crates/tui/src/settings.rs)"]
        PT["ExecPolicyEngine (crates/execpolicy)"]
    end

    subgraph Files["Filesystem Files"]
        CFile["config.toml"]
        SFile["settings.tomls"]
        PFile["permissions.toml"]
    end

    CFile -->|Loaded by| CT
    SFile -->|Loaded by| ST
    PFile -->|Loaded by| PT
```
*Figure 1: Configuration file mappings to core Rust structs.*

Sources: `crates/config/src/lib.rs` [crates/config/src/lib.rs:102-103](), `crates/tui/src/settings.rs` [crates/tui/src/settings.rs:1-35]()

---

## Precedence and Layering

Configuration resolution follows a strict precedence ladder. When keys overlap, higher-precedence layers override lower layers.

1. **CLI Runtime Overrides**: Explicit command-line flags (`--provider`, `--model`, `--set KEY=VALUE`) and per-run arguments.
2. **Environment Variables**: Upstream provider keys (`DEEPSEEK_API_KEY`, `OPENAI_API_KEY`) and overrides (`CODEWHALE_TELEMETRY=0`).
3. **Active Profile**: Named profile blocks defined in `[profiles.<name>]` within `config.toml`.
4. **User-Global Files**: `config.toml`, `permissions.toml`, and `settings.toml` located in `$CODEWHALE_HOME`.
5. **Bundled Defaults**: Hardcoded fallback values defined in `config.example.toml` and Rust default implementations.

```mermaid
graph TD
    subcode["Code Entity Space"]
    CLI["CliRuntimeOverrides (crates/config)"] -->|Overrides| Resolver["RouteResolver (crates/config/src/route.rs)"]
    Env["Environment Variables"] -->|Fallback| Resolver
    Profile["Config Profiles ([profiles.<name>])"] -->|Fallback| Resolver
    Global["config.toml / settings.toml"] -->|Fallback| Resolver
    Defaults["Bundled Defaults"] -->|Floor| Resolver
```
*Figure 2: Configuration precedence resolution flow.*

Sources: `crates/cli/src/lib.rs` [crates/cli/src/lib.rs:180-185](), `crates/tui/src/config.rs` [crates/tui/src/config.rs:1-50]()

---

## Atomic Mutation and Document Management

Mutations to `config.toml` are performed atomically to prevent half-written states or race conditions between concurrent TUI actors or CLI commands. The `config_document` module provides locking and undo support via transaction primitives.

- **`with_config_write_lock`**: Secures an exclusive file lock on the target configuration path (`crates/config/src/config_document.rs` via `crates/config/src/lib.rs` [crates/config/src/lib.rs:37-37]()).
- **`mutate_config_document`**: Parses, modifies AST nodes comment-preservingly, and writes back transactionally (`crates/config/src/lib.rs` [crates/config/src/lib.rs:33-33]()).
- **`ConfigDocumentUndo`**: Captures differential state snapshots allowing configuration rollbacks via `codewhale config undo` (`crates/config/src/lib.rs` [crates/config/src/lib.rs:32-38]()).

Sources: `crates/config/src/lib.rs` [crates/config/src/lib.rs:32-38]()

---

## Secrets Storage and Credential Resolution

API keys and sensitive tokens are decoupled from plain-text configuration files. When an API key is stored via `codewhale auth set` or interactive prompts, Codewhale delegates to the OS native keyring or encrypted local fallback stores via the `Secrets` struct (`crates/secrets/src/lib.rs` [crates/secrets/src/lib.rs:89-89]()).

- **`API_KEYRING_SENTINEL`**: The string marker `__KEYRING__` written into `config.toml` under provider blocks to indicate that the actual secret is retrieved from the secure credential store rather than stored in plain text (`crates/config/src/lib.rs` [crates/config/src/lib.rs:107-107]()).
- **`classify_config_api_key_value`**: Categorizes API key entries into `Empty`, `SecretStoreSentinel`, or `Literal` values during parsing (`crates/config/src/lib.rs` [crates/config/src/lib.rs:110-124]()).

Sources: `crates/config/src/lib.rs` [crates/config/src/lib.rs:106-124](), `crates/secrets/src/lib.rs` [crates/secrets/src/lib.rs:88-90]()

---

## Export and Import Bundles

Codewhale supports bundling and migrating complete provider configurations and setup states for sharing across environments or backup purposes.

- **`ProvidersExport`**: Serializes active route definitions and non-secret catalog bindings into exportable bundles (`crates/cli/src/config_bundles.rs` via `crates/config/src/route.rs` [crates/config/src/route.rs:1-30]()).
- **Bundle Commands**: Managed via `codewhale config export` and `codewhale config import`, which sanitize secrets out of exported files and ensure secure re-attachment to target keyrings upon import.

Sources: `crates/cli/src/lib.rs` [crates/cli/src/lib.rs:4-4](), `crates/config/src/route.rs` [crates/config/src/route.rs:1-30]()

---

# Page: Provider Registry and Route Resolution

# Provider Registry and Route Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/assets/models_dev.bundled.json](crates/config/assets/models_dev.bundled.json)
- [crates/config/assets/provider_descriptors.json](crates/config/assets/provider_descriptors.json)
- [crates/config/src/catalog.rs](crates/config/src/catalog.rs)
- [crates/config/src/catalog/tests.rs](crates/config/src/catalog/tests.rs)
- [crates/config/src/descriptors.rs](crates/config/src/descriptors.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/models_dev.rs](crates/config/src/models_dev.rs)
- [crates/config/src/provider.rs](crates/config/src/provider.rs)
- [crates/config/src/provider_defaults.rs](crates/config/src/provider_defaults.rs)
- [crates/config/src/provider_kind.rs](crates/config/src/provider_kind.rs)
- [crates/config/src/route/candidate.rs](crates/config/src/route/candidate.rs)
- [crates/config/src/route/capabilities.rs](crates/config/src/route/capabilities.rs)
- [crates/config/src/route/conformance_tests.rs](crates/config/src/route/conformance_tests.rs)
- [crates/config/src/route/descriptor.rs](crates/config/src/route/descriptor.rs)
- [crates/config/src/route/errors.rs](crates/config/src/route/errors.rs)
- [crates/config/src/route/ids.rs](crates/config/src/route/ids.rs)
- [crates/config/src/route/mod.rs](crates/config/src/route/mod.rs)
- [crates/config/src/route/offering.rs](crates/config/src/route/offering.rs)
- [crates/config/src/route/providers-export.golden.json](crates/config/src/route/providers-export.golden.json)
- [crates/config/src/route/resolver.rs](crates/config/src/route/resolver.rs)
- [crates/config/src/route/tests.rs](crates/config/src/route/tests.rs)
- [crates/config/src/tests.rs](crates/config/src/tests.rs)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/client/provider_native_search.rs](crates/tui/src/client/provider_native_search.rs)
- [crates/tui/src/client/provider_native_search/kimi.rs](crates/tui/src/client/provider_native_search/kimi.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/config/models.rs](crates/tui/src/config/models.rs)
- [crates/tui/src/config/tests.rs](crates/tui/src/config/tests.rs)
- [crates/tui/src/config_persistence.rs](crates/tui/src/config_persistence.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/model_profile.rs](crates/tui/src/model_profile.rs)
- [crates/tui/src/models_dev_live.rs](crates/tui/src/models_dev_live.rs)
- [crates/tui/src/pricing/default_coverage_tests.rs](crates/tui/src/pricing/default_coverage_tests.rs)
- [crates/tui/src/pricing/default_coverage_unpriced.json](crates/tui/src/pricing/default_coverage_unpriced.json)
- [crates/tui/src/provider_lake.rs](crates/tui/src/provider_lake.rs)
- [crates/tui/src/tui/model_picker.rs](crates/tui/src/tui/model_picker.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [docs/zh_hans/CONFIGURATION.md](docs/zh_hans/CONFIGURATION.md)
- [docs/zh_hans/PROVIDERS.md](docs/zh_hans/PROVIDERS.md)
- [docs/zh_hans/RUNTIME_API.md](docs/zh_hans/RUNTIME_API.md)
- [web/data/agent-docs.generated.json](web/data/agent-docs.generated.json)

</details>



This page documents Codewhale's provider registry, catalog synchronization, `models.dev` integration, route resolution engine, capabilities matrix, and provider readiness diagnostics.

## 1. Provider Identity (`ProviderKind` and `ProviderIdentity`)

Codewhale manages provider identity through an intrinsic enumeration (`ProviderKind`) and an exact runtime structure (`ProviderIdentity`). 

`ProviderKind` is defined in `crates/config/src/provider_kind.rs` and re-exported by `crates/config/src/lib.rs` [crates/config/src/lib.rs:41]() and `crates/tui/src/config.rs` [crates/tui/src/config.rs:71](). It defines built-in LLM providers such as `Openrouter`, `Deepseek`, `Openai`, `Anthropic`, and `Custom`. Dual-wire dialect kinds (e.g., `DeepseekAnthropic`) allow alternative API wire representations without fracturing the core catalog identity.

To maintain session durability and distinct custom gateways (such as local vLLM, SGLang, or LM Studio instances), the TUI and configuration layer resolve identity into `ProviderIdentity`:

```rust
pub struct ProviderIdentity {
    pub(crate) provider: ProviderKind,
    pub(crate) key: ProviderId,
    pub(crate) exact_id: Option<ProviderId>,
    pub(crate) migrated_legacy_ollama_cloud_route: bool,
    pub(crate) legacy_root_custom_generation: Option<crate::route_receipt::CredentialGeneration>,
}
```
*Defined in `crates/tui/src/config.rs:81-96` [crates/tui/src/config.rs:81-96]().*

`ProviderIdentity` resolves the canonical config table key via `ProviderIdentity::config_table_key()` [crates/tui/src/config.rs:122-132]() and fetches intrinsic descriptor metadata using `ProviderIdentity::compatibility()` [crates/tui/src/config.rs:135-143]().

### Diagram: Provider Identity Resolution Pipeline

```mermaid
graph TD
    ConfigInput["ConfigTOML / CLI Flags"] --> ResolveId["ProviderIdentity::persisted_kind()"]
    ResolveId --> CheckKind{{"provider == Custom?"}}
    CheckKind -->|Yes| CustomTable["Return Custom key (e.g. lm-studio)"]
    CheckKind -->|No| BuiltinRoute["Match ProviderKind & ProviderId"]
    BuiltinRoute --> CompatLookup["compatibility_for_id(self.key.as_str())"]
    CompatLookup --> DescriptorRow["ProviderCompatibility row"]
```
*Sources: `crates/tui/src/config.rs:81-143` [crates/tui/src/config.rs:81-143](), `crates/config/src/provider_kind.rs:1-50` [crates/config/src/provider_kind.rs:1-50]()*

Sources: `crates/tui/src/config.rs:71-143` [crates/tui/src/config.rs:71-143](), `crates/config/src/lib.rs:41` [crates/config/src/lib.rs:41](), `crates/config/src/provider_kind.rs:1-100` [crates/config/src/provider_kind.rs:1-100]()

---

## 2. Provider Descriptors, Catalog, and `models.dev` Bundling

Static metadata about known-good hosts, auth environments, default base URLs, and wire formats is compiled into the binary from asset files:

- **`provider_descriptors.json`**: Located at `crates/config/assets/provider_descriptors.json` [docs/PROVIDERS.md:86-88](). Codewhale's build script (`crates/config/build.rs`) compiles this file into immutable typed views (`ProviderDescriptor`) accessed via `descriptors::provider_descriptor` [crates/tui/src/tui/provider_picker.rs:59-61]().
- **`models_dev.bundled.json`**: Located at `crates/config/assets/models_dev.bundled.json`, supplying seed model offerings from the `models.dev` upstream project.
- **`catalog_corrections.json`**: Supplies intrinsic corrections, scoped selector aliases, completion references, and pure transport metadata (`crates/config/assets/catalog_corrections.json`) [docs/PROVIDERS.md:94-96]().

Catalog offerings are managed through `crates/config/src/catalog.rs` and queried dynamically via provider lake routines in `crates/tui/src/provider_lake.rs` [docs/PROVIDERS.md:97-101](). Live endpoints are queried using `GET /v1/models` to populate or refresh active rosters [docs/PROVIDERS.md:30-31]().

Sources: `docs/PROVIDERS.md:33-89` [docs/PROVIDERS.md:33-89](), `crates/config/src/descriptors.rs:1-50` [crates/config/src/descriptors.rs:1-50](), `crates/config/src/models_dev.rs:1-50` [crates/config/src/models_dev.rs:1-50]()

---

## 3. Route Resolution and `RouteResolver`

When an agent turn or CLI invocation initializes, the configuration and route resolver determine the exact endpoint, protocol, model mapping, and limits. This is handled by `RouteResolver` and `RouteRequest` defined in `crates/config/src/route/resolver.rs` (re-exported via `crates/config/src/route/mod.rs`).

The resolver processes user configuration, environment variable overrides (`CODEWHALE_PROVIDER`, `CODEWHALE_BASE_URL`), and profile selections to yield a `ReadyRouteCandidate` [crates/tui/src/client.rs:29-31]().

### Diagram: Route Resolution Data Flow

```mermaid
graph TD
    Req["RouteRequest"] --> Resolver["RouteResolver::resolve()"]
    Resolver --> EnvCheck{"Environment Overrides?"}
    EnvCheck -->|Yes| ApplyEnv["Override BaseURL / API Key"]
    EnvCheck -->|No| ConfigTable["Read [providers.<name>]"]
    ApplyEnv --> ModelMap["wire_model_for_provider_route()"]
    ConfigTable --> ModelMap
    ModelMap --> Candidate["ReadyRouteCandidate"]
```
*Sources: `crates/config/src/route/resolver.rs:1-60` [crates/config/src/route/resolver.rs:1-60](), `crates/tui/src/client.rs:29-37` [crates/tui/src/client.rs:29-37]()*

Sources: `crates/config/src/route/resolver.rs:1-100` [crates/config/src/route/resolver.rs:1-100](), `crates/config/src/route/mod.rs:1-40` [crates/config/src/route/mod.rs:1-40](), `crates/tui/src/client.rs:29-37` [crates/tui/src/client.rs:29-37]()

---

## 4. Provider Capabilities and Readiness

Codewhale evaluates capabilities statically from release documentation and API guides rather than live runtime probes [crates/tui/src/config.rs:163-165](). `ProviderCapability` describes what a given provider and resolved model combination supports:

```rust
pub struct ProviderCapability {
    pub provider: ProviderKind,
    // capability flags: streaming, tool-calling, reasoning effort, etc.
}
```
*Defined in `crates/tui/src/config.rs:167-175* [crates/tui/src/config.rs:167-175]().

### Provider Readiness & Credential States

The TUI provider picker modal (`crates/tui/src/tui/provider_picker.rs`) [crates/tui/src/tui/provider_picker.rs:1-4] and readiness engine (`crates/tui/src/provider_readiness.rs`) evaluate credential status (`CredentialState`), route identity, and reachability:

- **List Stage**: Inspects whether an API key or secure keychain entry exists for each provider [crates/tui/src/tui/provider_picker.rs:7-11]().
- **Key Entry Stage**: Masks input, validates against the canonical environment variable hint, and performs live verification without persisting rejected secrets [crates/tui/src/tui/provider_picker.rs:12-16]().
- **Model Pick & Confirm Stages**: Prompts for default model selection and commits settings comment-preservingly [crates/tui/src/tui/provider_picker.rs:17-24]().

Sources: `crates/tui/src/config.rs:160-180` [crates/tui/src/config.rs:160-180](), `crates/tui/src/provider_readiness.rs:1-50` [crates/tui/src/provider_readiness.rs:1-50](), `crates/tui/src/tui/provider_picker.rs:1-50` [crates/tui/src/tui/provider_picker.rs:1-50]()

---

# Page: LLM Client and Wire Formats

# LLM Client and Wire Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app-server/src/chat_completions.rs](crates/app-server/src/chat_completions.rs)
- [crates/tui/src/client/anthropic.rs](crates/tui/src/client/anthropic.rs)
- [crates/tui/src/client/prepared.rs](crates/tui/src/client/prepared.rs)
- [crates/tui/src/client/responses.rs](crates/tui/src/client/responses.rs)
- [crates/tui/src/client/responses/tests.rs](crates/tui/src/client/responses/tests.rs)
- [crates/tui/src/client/role_placement.rs](crates/tui/src/client/role_placement.rs)
- [crates/tui/src/client/stream_entry.rs](crates/tui/src/client/stream_entry.rs)
- [crates/tui/src/client/system_one.rs](crates/tui/src/client/system_one.rs)
- [crates/tui/src/commands/groups/core/voice.rs](crates/tui/src/commands/groups/core/voice.rs)
- [crates/tui/src/llm_client/mod.rs](crates/tui/src/llm_client/mod.rs)
- [crates/tui/src/llm_client/tests.rs](crates/tui/src/llm_client/tests.rs)
- [crates/tui/src/model_inventory.rs](crates/tui/src/model_inventory.rs)
- [crates/tui/src/model_routing.rs](crates/tui/src/model_routing.rs)
- [crates/tui/src/provider_readiness.rs](crates/tui/src/provider_readiness.rs)
- [crates/tui/src/route_billing.rs](crates/tui/src/route_billing.rs)
- [crates/tui/src/route_runtime.rs](crates/tui/src/route_runtime.rs)
- [crates/tui/src/superfast.rs](crates/tui/src/superfast.rs)
- [crates/tui/src/tui/cursor_accent.rs](crates/tui/src/tui/cursor_accent.rs)
- [crates/tui/src/tui/glyphs.rs](crates/tui/src/tui/glyphs.rs)
- [crates/tui/src/tui/goldens/notifications_100x30.txt](crates/tui/src/tui/goldens/notifications_100x30.txt)
- [crates/tui/src/tui/goldens/notifications_120x32.txt](crates/tui/src/tui/goldens/notifications_120x32.txt)
- [crates/tui/src/tui/goldens/notifications_160x40.txt](crates/tui/src/tui/goldens/notifications_160x40.txt)
- [crates/tui/src/tui/goldens/notifications_80x24.txt](crates/tui/src/tui/goldens/notifications_80x24.txt)
- [crates/tui/src/tui/notifications/tideline_tests.rs](crates/tui/src/tui/notifications/tideline_tests.rs)
- [crates/tui/src/tui/views/status_picker.rs](crates/tui/src/tui/views/status_picker.rs)
- [crates/tui/src/voice.rs](crates/tui/src/voice.rs)
- [crates/tui/src/voice/tests/selected_asr.rs](crates/tui/src/voice/tests/selected_asr.rs)

</details>



## Purpose and Scope

This page documents the LLM client infrastructure, protocol wire adapters, streaming mechanisms, retry policies, model routing rules, and superfast pathways within the Codewhale codebase. It details how the internal message representation is translated into provider-specific wire protocols (`chat/completions`, `responses`, and native `messages`), how streams are supervised with robust timeout and fallback envelopes, and how models are dynamically selected via route resolvers and inventory managers.

Sources: `crates/tui/src/llm_client/mod.rs:1-134` [crates/tui/src/llm_client/mod.rs](), `crates/app-server/src/chat_completions.rs:1-60` [crates/app-server/src/chat_completions.rs]()

---

## 1. The `LlmClient` Trait and Core Abstractions

The foundation of Codewhale's LLM interaction layer is the `LlmClient` trait defined in `crates/tui/src/llm_client/mod.rs`. This trait decouples agent execution logic from concrete provider transport implementations (e.g., OpenAI, Anthropic, DeepSeek).

```rust
pub trait LlmClient: Send + Sync {
    fn provider_name(&self) -> &'static str;
    fn model(&self) -> &str;
    fn create_message(&self, request: MessageRequest) -> impl Future<Output = Result<MessageResponse>> + Send;
    fn create_message_stream(&self, request: MessageRequest) -> impl Future<Output = Result<StreamEventBox>> + Send;
    // ...
}
```

Key associated structures include:
- `StreamEventBox`: A pinned boxed asynchronous stream emitting `Result<StreamEvent>` items (`[crates/tui/src/llm_client/mod.rs:39-41]()`).
- `AuthenticationErrorContext`: Captures diagnostic data (key source, fingerprint, prefix classification) when authorization fails (`[crates/tui/src/llm_client/mod.rs:138-148]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    Engine["Engine / Agent Loop"] --> ClientTrait["LlmClient Trait"]
    ClientTrait --> WhaleClient["CodewhaleClient"]
    WhaleClient --> ChatAdapter["chat.rs"]
    WhaleClient --> RespAdapter["responses.rs"]
    WhaleClient --> AnthropicAdapter["anthropic.rs"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: `LlmClient` abstraction mapping natural agent execution requests to concrete wire protocol adapters.*

Sources: `crates/tui/src/llm_client/mod.rs:1-134` [crates/tui/src/llm_client/mod.rs]()

---

## 2. Wire Formats and Protocol Adapters

Codewhale maintains separate protocol translation modules to prevent protocol leakage across providers:

1. **OpenAI Responses API** (`crates/tui/src/client/responses.rs`): Maps internal messages and tool payloads to the OpenAI Codex / ChatGPT Responses wire shape (`build_responses_body_for_provider`). It handles tool namespaces, input structures, and reasoning summaries (`[crates/tui/src/client/responses.rs:46-156]()`).
2. **Native Anthropic Messages API** (`crates/tui/src/client/anthropic.rs`): Serializes requests into Anthropic's `messages` structure, incorporating adaptive thinking effort settings, cache control breakpoints, tool schema sanitization, and usage normalization (`[crates/tui/src/client/anthropic.rs:47-125]()`).
3. **Provider-Neutral Chat Completions** (`crates/app-server/src/chat_completions.rs`): Handles `/v1/chat/completions` pass-through requests inside the app-server, resolving endpoints and validating models against the configured provider authority (`[crates/app-server/src/chat_completions.rs:66-138]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    Req["MessageRequest"] --> Prep["CodewhaleClient::prepare_outbound_request"]
    Prep -->|"OpenAI Codex"| RespMod["client/responses.rs::build_responses_body"]
    Prep -->|"Anthropic"| AnthMod["client/anthropic.rs::build_anthropic_body"]
    Prep -->|"Standard/Custom"| ChatMod["client/chat.rs"]
    RespMod --> SSE["handle_responses_stream"]
    AnthMod --> SSE2["handle_anthropic_stream"]
    ChatMod --> SSE3["handle_chat_stream"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Outbound request preparation flow dispatching to isolated protocol modules.*

Sources: `crates/tui/src/client/responses.rs:34-156` [crates/tui/src/client/responses.rs](), `crates/tui/src/client/anthropic.rs:45-125` [crates/tui/src/client/anthropic.rs](), `crates/app-server/src/chat_completions.rs:66-138` [crates/app-server/src/chat_completions.rs]()

---

## 3. Streaming, Timeouts, and SSE Parsing

Streaming operations are governed by `crates/tui/src/client/stream_entry.rs`, which enforces bounded open timeouts, first-byte deadlines, and inter-chunk idle budgets.

| Constant / Function | Default Value | Role / Behavior |
| :--- | :--- | :--- |
| `DEFAULT_STREAM_OPEN_TIMEOUT` | `45s` | Upper bound for establishing connection and receiving upstream response headers (`[crates/tui/src/client/stream_entry.rs:22-22]()`). |
| `DEFAULT_STREAM_FIRST_BYTE_TIMEOUT` | `300s` | Bound for the first body byte after headers arrive before flagging a stall (`[crates/tui/src/client/stream_entry.rs:63-63]()`). |
| `StreamHttpPolicy` | `DualWithH1Fallback` | Configures HTTP/2 primary connection with fallback to HTTP/1.1 on stall or explicit pin (`[crates/tui/src/client/stream_entry.rs:145-151]()`). |

Sources: `crates/tui/src/client/stream_entry.rs:19-151` [crates/tui/src/client/stream_entry.rs]()

---

## 4. Retries, Backoff, and Fault Tolerance

Client requests integrate robust retry wrappers supporting exponential backoff, jitter, and status-code classification (e.g., handling rate limits `429` and transient server errors `503` / `499`).

- **Retry Configuration**: Configured via `RetryConfig`, respecting `Retry-After` headers when provided (`[crates/tui/src/client/responses/tests.rs:76-88]()`).
- **Idempotency & Caching**: The `create_message_uncached` method ensures that security-sensitive authorization checks or distinct turns bypass local response caches (`[crates/tui/src/llm_client/mod.rs:67-74]()`).

Sources: `crates/tui/src/client/responses/tests.rs:76-115` [crates/tui/src/client/responses/tests.rs](), `crates/tui/src/llm_client/mod.rs:67-74` [crates/tui/src/llm_client/mod.rs]()

---

## 5. Model Routing, Candidates, and Inventory

Model selection and routing logic reside across `crates/tui/src/model_routing.rs`, `crates/tui/src/model_inventory.rs`, and `crates/tui/src/route_runtime.rs`.

- **`RouterCandidates`**: Determines big versus cheap model pairs for auto-routing (`[crates/tui/src/model_routing.rs:32-36]()`). Provider-specific functions like `catalog_family_candidates` map model names to appropriate fallback tiers (`[crates/tui/src/model_routing.rs:51-127]()`).
- **`ModelInventory`**: Aggregates runtime capabilities, authentication sources (`ModelAuthSource`), token allowances, and provider readiness states into a unified inspectable structure (`[crates/tui/src/model_inventory.rs:110-146]()`).
- **Context Window Resolution**: `resolve_context_window` determines effective token limits by evaluating configuration overrides, catalog rules, and vendor-agnostic name suffix hints (`[crates/tui/src/route_runtime.rs:132-169]()`).

Sources: `crates/tui/src/model_routing.rs:32-127` [crates/tui/src/model_routing.rs](), `crates/tui/src/model_inventory.rs:110-146` [crates/tui/src/model_inventory.rs](), `crates/tui/src/route_runtime.rs:132-169` [crates/tui/src/route_runtime.rs]()

---

## 6. The Superfast Tier

The `superfast.rs` subsystem implements optimized low-latency execution paths for lightweight classification tasks, autocomplete helpers, and quick decision prompts, bypassing heavy turn loops when full agent deliberation is unnecessary.

Sources: `crates/tui/src/superfast.rs:1-1` [crates/tui/src/superfast.rs]()

---

# Page: Pricing, Billing and Telemetry

# Pricing, Billing and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/tests/telemetry_kill_switch_dispatch.rs](crates/cli/tests/telemetry_kill_switch_dispatch.rs)
- [crates/telemetry/src/actor.rs](crates/telemetry/src/actor.rs)
- [crates/telemetry/src/buffer.rs](crates/telemetry/src/buffer.rs)
- [crates/telemetry/src/client.rs](crates/telemetry/src/client.rs)
- [crates/telemetry/src/decision.rs](crates/telemetry/src/decision.rs)
- [crates/telemetry/src/envelope.rs](crates/telemetry/src/envelope.rs)
- [crates/telemetry/src/event.rs](crates/telemetry/src/event.rs)
- [crates/telemetry/src/lib.rs](crates/telemetry/src/lib.rs)
- [crates/telemetry/src/notice.rs](crates/telemetry/src/notice.rs)
- [crates/telemetry/src/tests.rs](crates/telemetry/src/tests.rs)
- [crates/tui/src/codex_model_cache.rs](crates/tui/src/codex_model_cache.rs)
- [crates/tui/src/pricing.rs](crates/tui/src/pricing.rs)
- [crates/tui/src/scorecard.rs](crates/tui/src/scorecard.rs)
- [crates/tui/src/telemetry_notice.rs](crates/tui/src/telemetry_notice.rs)
- [crates/tui/tests/integration/telemetry_contract.rs](crates/tui/tests/integration/telemetry_contract.rs)
- [docs/LOCALIZATION.md](docs/LOCALIZATION.md)
- [docs/TELEMETRY.md](docs/TELEMETRY.md)
- [scripts/check-tui-locale-parity.py](scripts/check-tui-locale-parity.py)

</details>



This wiki page covers the technical implementation of cost estimation, route billing audits, release-gate scorecards, and product telemetry within Codewhale. It details the data structures, valuation logic, buffer mechanisms, and privacy boundaries that govern how token usage is measured, priced, and reported.

---

## 1. Pricing Tables and Token Cost Estimation

Cost estimation for LLM API usage is implemented in `crates/tui/src/pricing.rs`. Pricing rates are maintained per million tokens across supported currencies (USD and CNY). 

The module defines `CostCurrency` to represent display currencies and `CostEstimate` to track multi-currency costs safely against floating-point underflows or overflows:

```rust
pub enum CostCurrency {
    Usd,
    Cny,
}

pub struct CostEstimate {
    pub usd: f64,
    pub cny: f64,
}
```

- `CostEstimate::saturating_add` [crates/tui/src/pricing.rs:89-100]() performs safe addition, clamping component sums to `f64::MAX` to protect long-running session accumulations.
- `CacheWritePolicy` [crates/tui/src/pricing.rs:186-196]() distinguishes between providers publishing distinct cache-creation rates versus those documenting cache creation as included in the standard input rate (`DocumentedAsInputRate`). This prevents the engine from silently fabricating missing pricing terms.
- Prepaid provider account balances are parsed via `BalanceResponse` and `BalanceInfo` [crates/tui/src/pricing.rs:114-131](), mapping structures like DeepSeek's `GET /user/balance` endpoints into localized ledger chips.

```mermaid
graph TD
    subcode["Cost Estimation Module"]
        A["TokenUsage"] -->|Input/Output/Cache| B["audit_turn_cost_for_route_at"]
        B --> C["CostEstimate"]
        C -->|CostCurrency::Usd| D["USD Total ($)"]
        C -->|CostCurrency::Cny| E["CNY Total (¥)"]
        F["BalanceResponse"] -->|Parse BalanceInfo| G["chip_label()"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Token cost computation flow from raw token usage to multi-currency cost estimates.*

**Sources:** `crates/tui/src/pricing.rs`

---

## 2. Route Billing and Cost Audit

Turn costs are audited per route using helper functions defined in `crates/tui/src/pricing.rs` and consumed by the scorecard layer. When a provider route handles a turn, the engine captures provenance data (`models_dev_bundled`, `provider_live`, `provider_docs`, `user_override`).

If an authoritative pricing row or provider provenance is missing, cost metrics are explicitly marked as unpriced (`cost_unpriced: true`) with an accompanying diagnostic reason (`cost_unpriced_reason`), ensuring that unmetered local runs or unknown billing schemes are never falsely presented as zero-dollar charges.

```mermaid
graph TD
    subcode["Route Billing & Audit"]
        T["TurnRecord"] -->|Extract Usage & Route| U["token_usage_for_pricing"]
        U --> V["audit_turn_cost_for_route_at"]
        V -->|Row Found| W["CostEstimate & Provenance"]
        V -->|Missing Row| X["cost_unpriced = true"]
        W --> Y["TurnScore"]
        X --> Y
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Route billing resolution and unpriced state handling.*

**Sources:** `crates/tui/src/pricing.rs`

---

## 3. Token and Cost Scorecard (`scorecard`)

The scorecard module (`crates/tui/src/scorecard.rs`) provides a release-gate view of an agent run's token economics, fulfilling tracking requirements for token, cache, and context discipline (#3388). It converts recorded per-turn usage (`Usage`) into a structured aggregate without modifying execution logic.

- `TurnScore` [crates/tui/src/scorecard.rs:27-94]() captures normalized economics for a single turn, including non-cached input tokens, output tokens, cache-read tokens, cache-write tokens, and reasoning tokens.
- `ScorecardMetrics` [crates/tui/src/scorecard.rs:97-140]() aggregates these metrics across an entire session, tracking denominator metrics like `money_metered_turns`, `unpriced_turns`, and completeness flags (`cost_complete`, `cny_cost_complete`).

**Sources:** `crates/tui/src/scorecard.rs`

---

## 4. Telemetry Crate Architecture & Ingest Service

Product usage counting is governed by the `codewhale-telemetry` crate (`crates/telemetry/src/lib.rs`). Telemetry is default-on and user-disableable, collecting aggregate platform classes, session durations, error/feature counters, and a rotating installation identifier—while strictly omitting conversation content, code, prompts, repository paths, and credentials.

- **Initialization & Arming**: `codewhale_telemetry::init` [crates/telemetry/src/lib.rs:88-126]() takes a `TelemetryConsent` value by boolean-free construction (`decide`). The global `ARMED` `OnceLock` [crates/telemetry/src/lib.rs:79]() ensures every write path is a safe no-op until resolution completes.
- **Background Writer Thread**: `crates/telemetry/src/actor.rs` implements a dedicated OS thread behind an unbounded `mpsc` channel. All writes and network flushes are wrapped in `catch_unwind` [crates/telemetry/src/actor.rs:133]() so telemetry failures never disrupt core engine operations.
- **Install Identity**: `crates/telemetry/src/envelope.rs` reads or creates an install identifier (`InstallId`) [crates/telemetry/src/envelope.rs:20-33]() that is stored as a random v4 UUID under `$CODEWHALE_HOME/telemetry/install_id.json`. To prevent longitudinal tracking, these IDs automatically rotate every 90 days (`ROTATION_DAYS`) [crates/telemetry/src/envelope.rs:17]().
- **Buffer & Sinks**: Pending events are written to `buffer.jsonl` under a sibling ordering lock (`buffer.jsonl.lock`). When `telemetry_endpoint` is set to an empty string, batches are redirected to `dryrun.jsonl` on disk without constructing an HTTP client.

```mermaid
graph TD
    subcode["Telemetry Ingest & Actor Loop"]
        E["Event"] -->|record()| A["Handle::tx (mpsc)"]
        A --> B["actor::run (Dedicated OS Thread)"]
        B -->|Catch Unwind| C{"Endpoint Configured?"}
        C -->|Yes| D["client::send (https://telemetry.codewhale.net)"]
        C -->|Empty / DryRun| E_Sink["Append to dryrun.jsonl"]
        B -->|Failure / Buffer| F["buffer::append (buffer.jsonl)"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Event recording pipeline and transport routing through the telemetry actor thread.*

**Sources:** `crates/telemetry/src/lib.rs`, `crates/telemetry/src/actor.rs`, `crates/telemetry/src/envelope.rs`

---

## 5. Privacy, Kill Switches and First-Run Notice

Privacy controls distinguish between permanent user opt-outs and run-scoped operational kill switches:

- **Config Opt-Out**: `telemetry = false` in `config.toml` acts as a durable opt-out. It deletes the install identifier, truncates buffered events, and writes a persistent tombstone file (`disabled`) [docs/TELEMETRY.md:53-75]().
- **Environment Kill Switches**: Environment variables such as `CODEWHALE_TELEMETRY=0` or `DEEPSEEK_TELEMETRY=0` [docs/TELEMETRY.md:60,84]() act as run-scoped kill switches that suppress collection without destroying local disk state or install IDs. Unparseable values safely default to off.
- **First-Run Disclosure**: `crates/tui/src/telemetry_notice.rs` evaluates whether an interactive launch owes the native disclosure notice (`TelemetryNoticePlan::Due`) [crates/tui/src/telemetry_notice.rs:24-28](). Drawing the notice never implicitly records acceptance or forces telemetry enablement.

**Sources:** `docs/TELEMETRY.md`, `crates/telemetry/src/tests.rs`, `crates/cli/tests/telemetry_kill_switch_dispatch.rs`, `crates/tui/src/telemetry_notice.rs`

---

# Page: Runtime API and Servers

# Runtime API and Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app-server/src/lib.rs](crates/app-server/src/lib.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/hooks/src/lib.rs](crates/hooks/src/lib.rs)
- [crates/hooks/src/lifecycle_outbox.rs](crates/hooks/src/lifecycle_outbox.rs)
- [crates/protocol/src/lib.rs](crates/protocol/src/lib.rs)
- [crates/protocol/src/runtime/mod.rs](crates/protocol/src/runtime/mod.rs)
- [crates/protocol/tests/parity_protocol.rs](crates/protocol/tests/parity_protocol.rs)
- [crates/state/src/lib.rs](crates/state/src/lib.rs)
- [crates/state/tests/parity_state.rs](crates/state/tests/parity_state.rs)
- [crates/tui/src/core/events.rs](crates/tui/src/core/events.rs)
- [crates/tui/src/runtime_api.rs](crates/tui/src/runtime_api.rs)
- [crates/tui/src/runtime_api/sessions.rs](crates/tui/src/runtime_api/sessions.rs)
- [crates/tui/src/runtime_api/tests.rs](crates/tui/src/runtime_api/tests.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/runtime_threads/tests.rs](crates/tui/src/runtime_threads/tests.rs)
- [crates/tui/src/tools/goal.rs](crates/tui/src/tools/goal.rs)
- [crates/tui/tests/integration/lifecycle_outbox_exec.rs](crates/tui/tests/integration/lifecycle_outbox_exec.rs)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)
- [pet/scripts/check-shared.py](pet/scripts/check-shared.py)

</details>



Codewhale exposes its core agent engine via a local control plane and app-server architecture [docs/RUNTIME_API.md:1-12](). This control plane enables local SDKs, remote/mobile control clients, and editor integrations to interact with the engine without screen-scraping terminal output [docs/RUNTIME_API.md:5-10](). The runtime runs entirely locally on loopback interfaces, ensuring zero provider-token custody leakage or hosted relays [docs/RUNTIME_API.md:41-43]().

For details on the child modules, see the respective child pages:
- [Threads, Turns and Events](#8.1)
- [HTTP Endpoint Reference](#8.2)
- [Local Web UI and SDK](#8.3)

```mermaid
graph TD
    subgraph "Clients"
        CLI["codewhale CLI"]
        Web["Web UI / Runtime SDK"]
        Editor["Editor / ACP / MCP"]
    end

    subgraph "Control Plane Transports"
        AppServer["crates/tui/src/runtime_api.rs:RuntimeApiState"]
        Stdio["JSON-RPC over Stdio"]
        Socket["Unix Domain Socket / Named Pipe"]
    end

    subgraph "Runtime Core"
        ThreadMgr["crates/tui/src/runtime_threads.rs:RuntimeThreadManager"]
        Engine["Engine Loop"]
        StateStore["crates/state/src/lib.rs:StateStore"]
    end

    CLI --> AppServer
    Web --> AppServer
    Editor --> Stdio
    Editor --> Socket
    AppServer --> ThreadMgr
    Stdio --> ThreadMgr
    Socket --> ThreadMgr
    ThreadMgr --> Engine
    ThreadMgr --> StateStore
```
**Sources:** [docs/RUNTIME_API.md:26-40](), [crates/tui/src/runtime_api.rs:183-186](), [crates/tui/src/runtime_threads.rs:1-110](), [crates/state/src/lib.rs:1-10]()

---

## 8.1 Threads, Turns and Events

The runtime thread management layer provides durable conversation state, turn lifecycles, and replayable SSE event streams [crates/tui/src/runtime_threads.rs:1-6](). Managed by `RuntimeThreadManager` [crates/tui/src/runtime_threads.rs:70-77](), state is persisted across core directories (`threads`, `turns`, `items`, `events`, `goals`, `agent-mail`, `turn-operations`) [crates/tui/src/runtime_threads.rs:98-110]() to support zero-loss recovery and session switching [crates/tui/src/runtime_threads.rs:98-101]().

Turns advance through execution blocks while broadcasting structured `EngineEvent` updates over broadcast channels (`EVENT_CHANNEL_CAPACITY`) [crates/tui/src/runtime_threads.rs:75-76](). Clients can replay missed events via tail buffers (`MAX_RUNTIME_EVENT_REPLAY_TAIL`) [crates/tui/src/runtime_threads.rs:77]() or recover complete conversation graphs through `LegacyThreadHistory` [crates/protocol/src/lib.rs:64-75]().

For deep technical details, event replay state machines, and durability models, see [Threads, Turns and Events](#8.1).

**Sources:** [crates/tui/src/runtime_threads.rs:1-110](), [crates/protocol/src/lib.rs:64-75]()

---

## 8.2 HTTP Endpoint Reference

The runtime server exposes a comprehensive RESTful and Server-Sent Events (SSE) API under `/v1/*` [docs/RUNTIME_API.md:8-9](). State is coordinated through `RuntimeApiState`, which encapsulates configuration locks, workspace paths, session managers, and thread managers [crates/tui/src/runtime_api.rs:183-186]().

Key endpoint domains include:
- **Threads & Turns**: Creation, streaming execution, interruption, steering, and history inspection [crates/tui/src/runtime_threads.rs:70-77]()
- **Sessions**: Session listing, summaries, patching, and saving [crates/tui/src/runtime_api/sessions.rs:24-126]()
- **Workspace Files**: Workspace file search (`GET /v1/workspace/files/search`), status checks, and read/write operations [docs/RUNTIME_API.md:90-95](), [crates/tui/src/runtime_api.rs:138-142]()
- **Approvals & Governance**: Managing external tool approvals and execution policies [crates/tui/src/runtime_threads.rs:73]()
- **Fleet & Tasks**: Multi-agent orchestration, task management, and automations [crates/tui/src/runtime_api.rs:52-88]()

```mermaid
graph LR
    subgraph "HTTP/SSE /v1/* API"
        Threads["/v1/threads/*"]
        Sessions["/v1/sessions/*"]
        Workspace["/v1/workspace/*"]
        Approvals["/v1/approvals/*"]
        Fleet["/v1/fleet/*"]
    end

    subgraph "Backend Coordinators"
        ApiState["crates/tui/src/runtime_api.rs:RuntimeApiState"]
        ThreadMgr["RuntimeThreadManager"]
        SessionMgr["SessionManager"]
        TaskManager["TaskManager"]
        FleetMgr["FleetManager"]
    end

    Threads --> ApiState
    Sessions --> ApiState
    Workspace --> ApiState
    Approvals --> ApiState
    Fleet --> ApiState

    ApiState --> ThreadMgr
    ApiState --> SessionMgr
    ApiState --> TaskManager
    ApiState --> FleetMgr
```
**Sources:** [docs/RUNTIME_API.md:8-9](), [crates/tui/src/runtime_api.rs:52-186](), [crates/tui/src/runtime_api/sessions.rs:24-126]()

For complete URL schemas, request/response payloads, error codes, and authentication requirements, see [HTTP Endpoint Reference](#8.2).

---

## 8.3 Local Web UI and SDK

To support browser-based user interfaces and programmatic integrations, Codewhale packages embedded web assets and client libraries [docs/RUNTIME_API.md:53-55]().

- **`codewhale web` / `runtime_web`**: Boots an embedded local HTTP/SSE server and opens the browser interface against loopback [docs/RUNTIME_API.md:53]()
- **`runtime-sdk`**: NPM package providing typed client bindings for TypeScript and JavaScript applications connecting to the runtime API control plane
- **Integration Bridges**: Vendored bridges located under `integrations/` for terminal multiplexers, IDE extensions, and desktop shells

For build scripts, asset deployment procedures, and SDK usage examples, see [Local Web UI and SDK](#8.3).

**Sources:** [docs/RUNTIME_API.md:51-60]()

---

# Page: Threads, Turns and Events

# Threads,entures and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/protocol/src/runtime/mod.rs](crates/protocol/src/runtime/mod.rs)
- [crates/tui/src/compaction.rs](crates/tui/src/compaction.rs)
- [crates/tui/src/compaction/SURVIVAL_CONTRACT.md](crates/tui/src/compaction/SURVIVAL_CONTRACT.md)
- [crates/tui/src/compaction/fixtures/matrix.json](crates/tui/src/compaction/fixtures/matrix.json)
- [crates/tui/src/compaction/last_round.rs](crates/tui/src/compaction/last_round.rs)
- [crates/tui/src/compaction/tests.rs](crates/tui/src/compaction/tests.rs)
- [crates/tui/src/compaction/validate_survival_contract.mjs](crates/tui/src/compaction/validate_survival_contract.mjs)
- [crates/tui/src/core/events.rs](crates/tui/src/core/events.rs)
- [crates/tui/src/runtime_api.rs](crates/tui/src/runtime_api.rs)
- [crates/tui/src/runtime_api/sessions.rs](crates/tui/src/runtime_api/sessions.rs)
- [crates/tui/src/runtime_api/tests.rs](crates/tui/src/runtime_api/tests.rs)
- [crates/tui/src/runtime_handoff.rs](crates/tui/src/runtime_handoff.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/runtime_threads/tests.rs](crates/tui/src/runtime_threads/tests.rs)
- [crates/tui/src/session_peek.rs](crates/tui/src/session_peek.rs)
- [crates/tui/src/tools/schema_sanitize.rs](crates/tui/src/tools/schema_sanitize.rs)
- [crates/tui/src/tui/app/status.rs](crates/tui/src/tui/app/status.rs)
- [crates/tui/src/tui/ui/compaction_flow.rs](crates/tui/src/tui/ui/compaction_flow.rs)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)

</details>



## Purpose and Scope

This page details the durability model, turn lifecycle, Server-Sent Events (SSE) replay stream, thread history management, and handoff protocols implemented in the Codewhale runtime API. The core components reside in `crates/tui/src/runtime_threads.rs`, `crates/protocol/src/runtime/mod.rs`, and `crates/tui/src/runtime_handoff.rs`, providing a Codex-like execution model with durable background persistence for local automation, editor integrations, and web surfaces.

Sources: `crates/tui/src/runtime_threads.rs:1-12`, `docs/RUNTIME_API.md:1-25`

---

## 1. RuntimeThreadManager Durability Model

The `RuntimeThreadManager` coordinates active agent engines and durable storage on disk [crates/tui/src/runtime_threads.rs:1-6]. Work is persisted across seven load-bearing subdirectories managed by `RuntimeThreadStore`:

| Work Directory | Purpose |
| -------------- | ------- |
| `threads` | Durable thread metadata records (`ThreadRecord`) |
| `turns` | Turn transcripts and execution outcomes |
| `items` | Individual tool calls, thoughts, and text segments |
| `events` | Append-only event stream transcripts (`RuntimeEventRecord`) |
| `goals` | Goal tracking states |
| `agent-mail` | Cross-task agent communication envelopes |
| `turn-operations` | Idempotency bindings for turn requests (`operation_key`) |

To prevent split-brain execution across multiple local processes, the store enforces exclusive access via an owner lock file (`RUNTIME_PROCESS_OWNER_LOCK_FILE`) [crates/tui/src/runtime_threads.rs:95-97]. If another runtime instance holds the lock, initialization fails with a strict conflict error.

Sources: `crates/tui/src/runtime_threads.rs:98-110`

---

## 2. Turn Lifecycle and Operations

A turn represents a single cycle of model interaction, tool invocation, and observation. Turns are initiated via `StartTurnRequest` payloads sent to the engine or via the runtime HTTP API (`POST /v1/threads/{id}/turns`) [crates/protocol/src/runtime/mod.rs:70-76].

```mermaid
graph TD
    Client["Client POST /v1/threads/{id}/turns"] -->|Submits TurnSpec| RTM[RuntimeThreadManager]
    RTM -->|Acquires Lock & Checks idempotency| Eng[EngineHandle]
    Eng -->|Dispatches Op::StartTurn| TurnLoop[Engine Turn Loop]
    TurnLoop -->|Emits RouteDispatched| Evt[Event Channel]
    TurnLoop -->|Executes Tools & Model Calls| TurnLoop
    TurnLoop -->|Emits TurnComplete| Evt
    Evt -->|Persists & Broadcasts| SSE[SSE Client Stream]

    subgraph "Code Entity Space"
    RTM
    Eng
    TurnLoop
    Evt
    end
```
*Diagram 1: Turn execution dispatch flow mapping HTTP requests to internal engine operations.*

Sources: `crates/tui/src/runtime_threads.rs:34-40`, `crates/tui/src/runtime_api.rs:70-78`

### Idempotency and Steering
- **Turn Operation Idempotency**: Each turn request can carry a durable `operation_key` (bounded by `MAX_RUNTIME_TURN_OPERATION_KEY_BYTES`) [crates/tui/src/runtime_threads.rs:78]. The runtime binds this key to prevent duplicate executions during network retries.
- **Steering (`steer_turn`)**: Clients can inject mid-flight messages into an active streaming turn using `SteerTurnRequest` [crates/runtime_threads.rs:84-88]. Steer operations are bounded by a settle wait window (`STEER_SETTLE_WAIT`) to ensure prompt delivery or an honest dropped receipt (`STEER_DROPPED_REASON`) if the engine advances past the commit window [crates/tui/src/runtime_threads.rs:84-91].

Sources: `crates/tui/src/runtime_threads.rs:78-91`, `crates/protocol/src/runtime/mod.rs:70-76`

---

## 3. Server-Sent Events (SSE) and Replay Protocol

Real-time updates are streamed to clients via Server-Sent Events wrapped in `RuntimeEventEnvelope` structures [crates/protocol/src/runtime/mod.rs:25-41]. Each event carries an incrementing sequence number (`seq`), timestamp, thread ID, and optional turn or item IDs.

```mermaid
sequenceDiagram
    participant Client
    participant RuntimeApi as "RuntimeApi State"
    participant ThreadManager as "RuntimeThreadManager"
    participant EventStore as "events directory"

    Client->>RuntimeApi: GET /v1/threads/{id}/events (Last-Event-ID: 10)
    RuntimeApi->>ThreadManager: replay_events_from(thread_id, 11)
    ThreadManager->>EventStore: Read batched records (RUNTIME_EVENT_REPLAY_BATCH_SIZE)
    EventStore-->>ThreadManager: Stream buffered events
    ThreadManager-->>RuntimeApi: Return historical envelope stream
    RuntimeApi-->>Client: SSE stream (id: 11, data: {...})
    Note over Client,RuntimeApi: Switch to live broadcast channel once caught up
```
*Diagram 2: SSE event replay mechanics using `Last-Event-ID` resumption headers.*

### Replay & Resumption Parameters
- **Batching & Tail**: Event replay utilizes `RUNTIME_EVENT_REPLAY_BATCH_SIZE` (256) and a max history tail buffer of `MAX_RUNTIME_EVENT_REPLAY_TAIL` (4096) [crates/tui/src/runtime_threads.rs:76-77].
- **Headers**: Setting the `Last-Event-ID` header allows an `EventSource` client to automatically resume transmission from the correct sequence number without encoding cursors into query strings [crates/protocol/src/runtime/mod.rs:155-160].

Sources: `crates/tui/src/runtime_threads.rs:75-77`, `crates/protocol/src/runtime/mod.rs:24-41`, `crates/protocol/src/runtime/mod.rs:155-160`

---

## 4. Thread History Operations and Handoff

Threads support dynamic history seeding, session checkpointing, and sub-agent handoffs [crates/tui/src/runtime_threads.rs:1-5].

### Session Checkpointing and Seeding
Threads can be seeded from raw message arrays via `seed_thread_from_messages` [crates/tui/src/runtime_threads.rs:70-85]. Full-fidelity session snapshots link durable tails back to saved sessions in `SessionManager`, ensuring exact historical state reconstruction across restarts or eviction [crates/tui/src/runtime_threads.rs:108-146].

### Runtime-Owned Handoffs (`runtime_handoff`)
When sub-agents execute tasks or background shells complete, the runtime injects structured control events into the conversation [crates/tui/src/runtime_handoff.rs:1-12]. Because chat templates require these messages to carry `role = "user"`, the system wraps them inside explicit XML sentinels (e.g., `<codewhale:runtime_event kind="subagent_completion">`) to distinguish them from user-authored text [crates/tui/src/runtime_handoff.rs:15-32].

A specialized **restore projection** inspects these boundaries upon session load, compressing historical waiting prompts or completed topological states into clean checkpoint envelopes while retaining internal audit trails [crates/tui/src/runtime_handoff.rs:1-12, 89-109].

Sources: `crates/tui/src/runtime_threads.rs:1-85`, `crates/tui/src/runtime_handoff.rs:1-112`

---

## 5. Architectural Entity Mapping

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        NL_Thread["User Thread"]
        NL_Turn["Model Turn"]
        NL_Event["Real-time Notification"]
        NL_Handoff["Subagent Handoff"]
    end

    subgraph "CodeEntitySpace"
        RuntimeThreadManager["RuntimeThreadManager"]
        EngineHandle["EngineHandle"]
        RuntimeEventEnvelope["RuntimeEventEnvelope"]
        RuntimeHandoff["runtime_handoff module"]
    end

    NL_Thread -->|Managed by| RuntimeThreadManager
    NL_Turn -->|Executed via| EngineHandle
    NL_Event -->|Emitted as| RuntimeEventEnvelope
    NL_Handoff -->|Projected by| RuntimeHandoff
```
*Diagram 3: Bridging high-level thread concepts to concrete Rust code structures.*

Sources: `crates/tui/src/runtime_threads.rs:1-40`, `crates/protocol/src/runtime/mod.rs:24-42`, `crates/tui/src/runtime_handoff.rs:1-15`

---

# Page: HTTP Endpoint Reference

# HTTP Endpoint Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/protocol/src/runtime/mod.rs](crates/protocol/src/runtime/mod.rs)
- [crates/tui/src/core/events.rs](crates/tui/src/core/events.rs)
- [crates/tui/src/dependencies.rs](crates/tui/src/dependencies.rs)
- [crates/tui/src/process_tree.rs](crates/tui/src/process_tree.rs)
- [crates/tui/src/runtime_api.rs](crates/tui/src/runtime_api.rs)
- [crates/tui/src/runtime_api/git.rs](crates/tui/src/runtime_api/git.rs)
- [crates/tui/src/runtime_api/jobs.rs](crates/tui/src/runtime_api/jobs.rs)
- [crates/tui/src/runtime_api/sessions.rs](crates/tui/src/runtime_api/sessions.rs)
- [crates/tui/src/runtime_api/tests.rs](crates/tui/src/runtime_api/tests.rs)
- [crates/tui/src/runtime_api/workspace.rs](crates/tui/src/runtime_api/workspace.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/runtime_threads/tests.rs](crates/tui/src/runtime_threads/tests.rs)
- [crates/tui/src/tools/git.rs](crates/tui/src/tools/git.rs)
- [crates/tui/src/tools/git_history.rs](crates/tui/src/tools/git_history.rs)
- [crates/tui/src/tools/js_execution.rs](crates/tui/src/tools/js_execution.rs)
- [crates/tui/src/tools/shell/output.rs](crates/tui/src/tools/shell/output.rs)
- [crates/tui/src/tools/terminal_session.rs](crates/tui/src/tools/terminal_session.rs)
- [crates/tui/src/tools/test_runner.rs](crates/tui/src/tools/test_runner.rs)
- [crates/tui/src/tools/validate_data.rs](crates/tui/src/tools/validate_data.rs)
- [crates/tui/src/tools/verifier.rs](crates/tui/src/tools/verifier.rs)
- [crates/tui/src/tools/verify.rs](crates/tui/src/tools/verify.rs)
- [crates/tui/src/tui/clipboard.rs](crates/tui/src/tui/clipboard.rs)
- [crates/tui/src/tui/git_mention.rs](crates/tui/src/tui/git_mention.rs)
- [crates/tui/src/tui/work_surface/terminal.rs](crates/tui/src/tui/work_surface/terminal.rs)
- [crates/tui/tests/support/qa_harness/watchdog.rs](crates/tui/tests/support/qa_harness/watchdog.rs)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)

</details>



## 1. Purpose and Scope

The Codewhale HTTP API exposes the local Codewhale Engine through a standard REST and Server-Sent Events (SSE) control plane [`docs/RUNTIME_API.md:1-12`](). Managed via `codewhale app-server --http` or `codewhale web`, the server binds exclusively to the loopback interface (`localhost`) by default, providing local IDEs, mobile web views, and custom supervisor harnesses with structured access to durable threads, turn execution, workspace files, session management, task scheduling, and multi-agent fleet operations without hosted relays or credential leakage [`docs/RUNTIME_API.md:1-43`]().

Sources: `[docs/RUNTIME_API.md:1-43]()`

---

## 2. Runtime API Routing & Architecture

The runtime API server is constructed using `axum` within `crates/tui/src/runtime_api.rs`, sharing state across handlers via the `RuntimeApiState` struct `[crates/tui/src/runtime_api.rs:183-186]()`. Authentication is enforced via middleware checking tokens against `--auth-token`, `CODEWHALE_RUNTIME_TOKEN`, or legacy environment variables [ `crates/tui/src/runtime_api.rs:125-152` ]().

```mermaid
graph TD
    Client["HTTP Client / SDK"] -->|"HTTP /v1/*"| Router["axum::Router"]
    Router --> Auth["auth::require_runtime_token"]
    Auth --> State["RuntimeApiState"]
    State --> Threads["RuntimeThreadManager"]
    State --> Sessions["SessionManager"]
    State --> Workspace["workspace handlers"]
    State --> Fleet["FleetManager"]

    subgraph "Code Entity Space"
        Router
        Auth
        State
        Threads
        Sessions
        Workspace
        Fleet
    end
```
*Diagram 1: HTTP API Request Lifecycle and State Routing.*

Sources: `[crates/tui/src/runtime_api.rs:1-186]()`, `[docs/RUNTIME_API.md:40-70]()`

---

## 3. Threads, Turns and Event Streams

The core conversation primitives are managed by `RuntimeThreadManager` (`crates/tui/src/runtime_threads.rs`) and exposed under `/v1/threads`.

- `POST /v1/threads`: Creates a durable thread record with configured model routing.
- `POST /v1/threads/{id}/turns`: Commits a new turn spec, accepting an optional thread-scoped `operation_key` for idempotency [ `crates/protocol/src/runtime/mod.rs:70-76` ]().
- `GET /v1/threads/{id}/events`: Establishes an SSE stream for real-time turn execution updates, supporting reconnection via the `Last-Event-ID` header and durable sequence numbers [ `crates/protocol/src/runtime/mod.rs:155-160` ]().

```mermaid
sequenceDiagram
    participant Client as "Client SDK"
    participant API as "RuntimeApiState"
    participant Manager as "RuntimeThreadManager"
    participant Engine as "EngineHandle"

    Client->>API: POST /v1/threads/{id}/turns
    API->>Manager: start_turn(thread_id, StartTurnRequest)
    Manager->>Engine: dispatch Op::Turn
    Engine-->>Manager: emit EngineEvent
    Manager-->>API: RuntimeEventEnvelope (seq, payload)
    API-->>Client: SSE stream data /v1/threads/{id}/events
```
*Diagram 2: Turn Execution and SSE Streaming Pipeline.*

Sources: `[crates/tui/src/runtime_threads.rs:1-75]()`, `[crates/protocol/src/runtime/mod.rs:70-160]()`, `[docs/RUNTIME_API.md:45-80]()`

---

## 4. Workspace Files and Trust Endpoints

Workspace interactions are restricted to the server's configured workspace path (`state.workspace`) [ `crates/tui/src/runtime_api/workspace.rs:29-33` ]().

- `GET /v1/workspace/files/search`: Performs fuzzy path discovery and ranking reusing composer ignore policies [ `crates/tui/src/runtime_api/workspace.rs:30-52` ]().
- `GET /v1/workspace/status`: Collects Git metadata, branch state, and dirty file counts [ `crates/tui/src/runtime_api/workspace.rs:116-124` ]().
- `POST /v1/workspace/trust`: Records or revokes project trust in user-global configuration via `crate::config::set_workspace_trust` [ `crates/tui/src/runtime_api/workspace.rs:159-173` ]().

Sources: `[crates/tui/src/runtime_api/workspace.rs:1-173]()`

---

## 5. Sessions, Automations, Tasks and Fleet Endpoints

Persistence and orchestration routes provide structured access to saved workflows:

- Sessions (`/v1/sessions`): Managed via `SessionManager`, supporting list summaries [ `crates/tui/src/runtime_api/sessions.rs:153-185` ](), resume operations [ `crates/tui/src/runtime_api/sessions.rs:55-66` ](), and patch metadata updates [ `crates/tui/src/runtime_api/sessions.rs:91-107` ]().
- Tasks and Automations: Managed via `TaskManager` and `AutomationManager`, providing scheduling and background job tracking [ `crates/tui/src/runtime_api.rs:52-55` ]().
- Fleet Endpoints: Expose worker runtime projections and run descriptors via `FleetManager` and `FleetExecutor` [ `crates/tui/src/runtime_api.rs:59-67` ]().

Sources: `[crates/tui/src/runtime_api.rs:52-95]()`, `[crates/tui/src/runtime_api/sessions.rs:1-185]()`

---

# Page: Local Web UI and SDK

# Local Web UI and SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app-server/src/lib.rs](crates/app-server/src/lib.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/hooks/src/lib.rs](crates/hooks/src/lib.rs)
- [crates/hooks/src/lifecycle_outbox.rs](crates/hooks/src/lifecycle_outbox.rs)
- [crates/protocol/src/lib.rs](crates/protocol/src/lib.rs)
- [crates/protocol/tests/parity_protocol.rs](crates/protocol/tests/parity_protocol.rs)
- [crates/state/src/lib.rs](crates/state/src/lib.rs)
- [crates/state/tests/parity_state.rs](crates/state/tests/parity_state.rs)
- [crates/tui/src/runtime_api/web.rs](crates/tui/src/runtime_api/web.rs)
- [crates/tui/src/runtime_web/app.mjs](crates/tui/src/runtime_web/app.mjs)
- [crates/tui/src/runtime_web/index.html](crates/tui/src/runtime_web/index.html)
- [crates/tui/src/runtime_web/styles.css](crates/tui/src/runtime_web/styles.css)
- [crates/tui/src/sandbox/read_guard.rs](crates/tui/src/sandbox/read_guard.rs)
- [crates/tui/src/sandbox/seatbelt.rs](crates/tui/src/sandbox/seatbelt.rs)
- [crates/tui/src/sandbox/seatbelt/tests.rs](crates/tui/src/sandbox/seatbelt/tests.rs)
- [crates/tui/src/tools/goal.rs](crates/tui/src/tools/goal.rs)
- [crates/tui/tests/integration/lifecycle_outbox_exec.rs](crates/tui/tests/integration/lifecycle_outbox_exec.rs)
- [crates/tui/tests/runtime_web_client.test.mjs](crates/tui/tests/runtime_web_client.test.mjs)
- [docs/WEB.md](docs/WEB.md)
- [docs/zh_hans/WEB.md](docs/zh_hans/WEB.md)
- [pet/scripts/check-shared.py](pet/scripts/check-shared.py)

</details>



This page details the implementation, architecture, and data flow of Codewhale's local web user interface (`runtime_web`), the `codewhale web` command integration surface, the client-side `npm runtime-sdk`, and the integration bridges located across the repository.

---

## 1. Runtime Web Assets and Dependency-Free Client Architecture

The local web UI is a lightweight, zero-dependency client embedded directly within the distribution and served by the app-server backend. Its source assets reside in `crates/tui/src/runtime_web/` and consist of:
- `index.html`: The markup shell containing the thread rail (`#thread-rail`), session view (`.session`), transcript log (`#transcript`), attention panel (`#attention`), and composer (`#composer`) [crates/tui/src/runtime_web/index.html:14-104]().
- `styles.css`: The "Ocean Blue Stage" dark semantic color system and layout definitions [crates/tui/src/runtime_web/styles.css:1-77]().
- `app.mjs`: The client state machine, event stream processor, snapshot reconciler, and DOM renderer [crates/tui/src/runtime_web/app.mjs:1-2436]().

The client operates entirely via native ES modules without build-step frameworks. State management functions like `createThreadState()`, `applySnapshot()`, and `applyRuntimeEvent()` maintain pure immutability boundaries when ingesting server events [crates/tui/src/runtime_web/app.mjs:40-185]().

### Diagram: Web Client Event Dispatch Pipeline

```mermaid
graph TD
    subgraph "Natural Language: Wire Event Stream"
      SSE["Server-Sent Events / SSE Stream"]
    end

    subgraph "Code Entity Space: app.mjs"
      StreamConnector["createStreamConnector()"] --> ApplyEvent["applyRuntimeEvent(state, envelope)"]
      Snapshot["applySnapshot(state, detail, expectedThreadId)"] --> StateMap["state.turns & state.items Maps"]
      ApplyEvent --> CheckContur["runtimeEventContinuity(state, envelope)"]
      CheckContur --> UpdateSeq["state.latestSeq = sequence"]
      UpdateSeq --> SwitchEvent{EventType}
      SwitchEvent -->|"turn.started / completed"| UpsertTurn["upsertTurn(state, payload.turn)"]
      SwitchEvent -->|"item.delta"| AppendDelta["appendItemDelta(state, envelope.item_id, payload)"]
      SwitchEvent -->|"approval.required"| AddApproval["state.approvals.set(approvalId, payload)"]
    end

    SSE --> StreamConnector
    Snapshot --> StateMap
```
**Sources:** `[crates/tui/src/runtime_web/app.mjs:1-185]`, `[crates/tui/tests/runtime_web_client.test.mjs:1-39]`

---

## 2. The `codewhale web` Command and App-Server Integration

The web UI is served locally by the application server crate (`crates/app-server`), which manages the HTTP endpoints, Server-Sent Events (SSE) streaming, and CORS boundaries.

The server options are configured via `AppServerOptions` and bounded input structures like `RuntimeListenerSelection` [crates/app-server/src/lib.rs:77-127]().

### App-Server Configuration and Bounds

| Struct / Field | Type | Description |
| :--- | :--- | :--- |
| `AppServerOptions` | Struct | Holds `listen` (`SocketAddr`), `auth_token`, `insecure_no_auth`, and `cors_origins` [crates/app-server/src/lib.rs:77-84]() |
| `RuntimeListenerSelection` | Struct | Validated input containing workers, workspace path, host, port, and security scopes [crates/app-server/src/lib.rs:112-127]() |
| `DEFAULT_CORS_ORIGINS` | Array | Allowed local origins including `http://localhost:3000`, `http://localhost:5173`, and `tauri://localhost` [crates/app-server/src/lib.rs:67-75]() |

Validation bounds protect against excessive input sizes (e.g., workspace paths capped at `32768` bytes and auth tokens at `8192` bytes) [crates/app-server/src/lib.rs:143-164]().

### Diagram: Codewhale Web Listener Startup and Dispatch

```mermaid
graph TD
    subgraph "Natural Language: CLI Web Command"
      CLICommand["codewhale web command invocation"]
    end

    subgraph "Code Entity Space: crates/app-server"
      CLICommand --> ParseOpts["RuntimeListenerSelection::validate_bounds()"]
      ParseOpts --> CheckAuth["AppServerOptions { auth_token, insecure_no_auth }"]
      CheckAuth --> CorsSetup["CorsLayer::new() with DEFAULT_CORS_ORIGINS"]
      CorsSetup --> BindSocket["Axum Router & Listener Binding on SocketAddr"]
      BindSocket --> ServeAssets["Static File Route handler for runtime_web/"]
    end
```
**Sources:** `[crates/app-server/src/lib.rs:77-164]`

---

## 3. NPM Runtime SDK and Event Stream Protocol

The `npm runtime-sdk` provides programmatic bindings for external TypeScript/JavaScript clients to interact with Codewhale's runtime servers. It mirrors the protocol-level event stream defined in `STREAM_EVENT_NAMES` [crates/tui/src/runtime_web/app.mjs:1-38]().

### Stream Event Categories

The SDK handles event envelopes adhering to the following schema categories:
- **Thread Lifecycles**: `thread.started`, `thread.updated`, `thread.forked`, `thread.permissions_changed` [crates/tui/src/runtime_web/app.mjs:2-5]()
- **Turn Lifecycles**: `turn.started`, `turn.lifecycle`, `turn.usage`, `turn.steered`, `turn.completed` [crates/tui/src/runtime_web/app.mjs:6-14]()
- **Item Streams**: `item.started`, `item.delta`, `item.completed`, `item.failed` [crates/tui/src/runtime_web/app.mjs:15-20]()
- **Approvals & Inputs**: `approval.required`, `approval.decided`, `user_input.required`, `user_input.answered` [crates/tui/src/runtime_web/app.mjs:21-28]()

---

## 4. Integration Bridges (`integrations/`)

External ecosystem integrations interface with Codewhale via the managed HTTP and SSE endpoints provided by `crates/app-server`. 

- **State Management Interop**: Legacy SQLite state stores and archives (`LegacyThreadArchive`, `ThreadMetadata`) ensure external clients can recover historical conversations without breaking read-only invariants [crates/state/src/lib.rs:104-118]().
- **Hook Dispatcher Sinks**: Real-time telemetry and event hooks can be fanned out using `StdoutHookSink` or `JsonlHookSink`, allowing external tools to tail active agent runs [crates/hooks/src/lib.rs:101-152]().

---

## Summary of Key Symbols

| Symbol / File | Role |
| :--- | :--- |
| `crates/app-server/src/lib.rs` | HTTP server configuration, options, and CORS layers [crates/app-server/src/lib.rs:67-127]() |
| `crates/tui/src/runtime_web/app.mjs` | Frontend state machine, event processor, and snapshot handler [crates/tui/src/runtime_web/app.mjs:40-185]() |
| `crates/tui/src/runtime_web/index.html` | Markup structure for the local web UI shell [crates/tui/src/runtime_web/index.html:14-104]() |
| `crates/tui/src/runtime_web/styles.css` | Ocean Blue Stage theme definitions and responsive layout rules [crates/tui/src/runtime_web/styles.css:1-120]() |

Sources: `[crates/app-server/src/lib.rs:1-191]`, `[crates/tui/src/runtime_web/app.mjs:1-2437]`, `[crates/tui/src/runtime_web/index.html:1-156]`, `[crates/tui/src/runtime_web/styles.css:1-1411]`, `[crates/tui/tests/runtime_web_client.test.mjs:1-1249]`

---

# Page: Sessions, Tasks and Automation

# Sessions, Tasks and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/automation_manager.rs](crates/tui/src/automation_manager.rs)
- [crates/tui/src/commands/groups/core/workflow.rs](crates/tui/src/commands/groups/core/workflow.rs)
- [crates/tui/src/operate.rs](crates/tui/src/operate.rs)
- [crates/tui/src/session_manager.rs](crates/tui/src/session_manager.rs)
- [crates/tui/src/task_manager.rs](crates/tui/src/task_manager.rs)
- [crates/tui/src/tools/automation.rs](crates/tui/src/tools/automation.rs)
- [crates/tui/src/tools/file_search.rs](crates/tui/src/tools/file_search.rs)
- [crates/tui/src/tools/project.rs](crates/tui/src/tools/project.rs)
- [crates/tui/src/tools/search.rs](crates/tui/src/tools/search.rs)
- [crates/tui/src/tools/search/tests.rs](crates/tui/src/tools/search/tests.rs)
- [crates/tui/src/tools/send_later.rs](crates/tui/src/tools/send_later.rs)
- [crates/tui/src/tui/automation_panel.rs](crates/tui/src/tui/automation_panel.rs)
- [crates/tui/src/tui/automation_routing.rs](crates/tui/src/tui/automation_routing.rs)
- [crates/tui/src/tui/command_palette.rs](crates/tui/src/tui/command_palette.rs)
- [crates/tui/src/tui/file_mention.rs](crates/tui/src/tui/file_mention.rs)
- [crates/tui/src/tui/file_picker.rs](crates/tui/src/tui/file_picker.rs)
- [crates/tui/src/tui/hotbar/actions.rs](crates/tui/src/tui/hotbar/actions.rs)
- [crates/tui/src/tui/mention_completion.rs](crates/tui/src/tui/mention_completion.rs)
- [crates/tui/src/tui/session_picker.rs](crates/tui/src/tui/session_picker.rs)
- [crates/tui/src/tui/views/automations.rs](crates/tui/src/tui/views/automations.rs)
- [crates/tui/src/tui/views/automations/editor.rs](crates/tui/src/tui/views/automations/editor.rs)
- [crates/tui/src/tui/views/help.rs](crates/tui/src/tui/views/help.rs)
- [crates/tui/src/tui/views/workflows_manager.rs](crates/tui/src/tui/views/workflows_manager.rs)
- [crates/tui/src/working_set.rs](crates/tui/src/working_set.rs)

</details>



This page provides a high-level overview of work persistence, background processing, recurring automation, multi-agent orchestration, and workflow execution within Codewhale. Codewhale guarantees that user transcripts, asynchronous tasks, and scheduled jobs survive restarts and interact cleanly with interactive sessions and headless exec modes.

For detailed technical specifications, implementation internals, and operational guides, see the child pages:
- [Session Management](#9.1)
- [Tasks and Automations](#9.2)
- [Fleet: Multi-Agent Orchestration](#9.3)
- [Workflows and RLM](#9.4)

---

## Persistence Subsystem Architecture

The following diagram bridges natural language descriptions of persistence concepts to their concrete code entities in the `crates/tui` codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction BT
        NLSession[""Interactive Conversation Session""]
        NLTask[""Durable Background Task""]
        NLAuto[""Recurring Scheduled Automation""]
        NLFleet[""Multi-Agent Worker Fleet""]
    end

    subgraph "CodeEntitySpace"
        direction BT
        SessionMgr[""SessionManager (`crates/tui/src/session_manager.rs`)""]
        TaskMgr[""TaskManager (`crates/tui/src/task_manager.rs`)""]
        AutoMgr[""AutomationManager (`crates/tui/src/automation_manager.rs`)""]
        RuntimeThread[""RuntimeThreadManager (`crates/tui/src/runtime_threads.rs`)""]
    end

    NLSession --> SessionMgr
    NLTask --> TaskMgr
    NLAuto --> AutoMgr
    NLFleet --> RuntimeThread
```
*Figure 1: Mapping persistence domains to their underlying Rust manager structures.*

Sources: `crates/tui/src/session_manager.rs:1-40`, `crates/tui/src/task_manager.rs:1-35`, `crates/tui/src/automation_manager.rs:1-35`

---

## 9.1 Session Management

Codewhale transcripts and conversation states are managed by `SessionManager`, persisting structured message histories, artifacts, and approval logs. Transcripts are bounded by `MAX_SESSIONS` and empty stubs are pruned to prevent accumulation of junk files [crates/tui/src/session_manager.rs:33-43].

Interactive sessions support resumption, forking, and workspace-scoped filtering via `SessionPickerView`. Sessions also maintain local working sets and perform secret scrubbing before hitting disk or LLM endpoints.

For details, see [Session Management](#9.1).

Sources: `crates/tui/src/session_manager.rs:1-50`, `crates/tui/src/tui/session_picker.rs:1-50`

---

## 9.2 Tasks and Automations

Background processing is split between one-shot durable tasks handled by `TaskManager` and recurring cron/rrule jobs managed by `AutomationManager`. Tasks execute within a bounded worker pool (`DEFAULT_WORKERS` to `MAX_WORKERS`) and link directly to runtime threads and turn histories for unified timelines [crates/tui/src/task_manager.rs:1-50].

Automations support delivery modes such as standard background tasks or condition-checking watchers using sentinel values like `AUTOMATION_WATCHER_NO_REPORT_SENTINEL` [crates/tui/src/automation_manager.rs:30-55].

```mermaid
graph TD
    subgraph "AutomationLifecycle"
        Create[""CreateAutomationRequest (`automation_manager.rs`)""] --> Active[""AutomationStatus::Active""]
        Active --> Due[""Scheduler Collects Due Runs""]
        Due --> Enqueue[""NewTaskRequest (`task_manager.rs`)""]
        Enqueue --> Run[""TaskManager Execution Pool""]
        Run --> Terminal[""TaskStatus::Completed / Failed / Canceled""]
    end
```
*Figure 2: Execution flow from scheduled automation to durable task termination.*

Sources: `crates/tui/src/task_manager.rs:80-117`, `crates/tui/src/automation_manager.rs:135-165`

For details, see [Tasks and Automations](#9.2).

Sources: `crates/tui/src/task_manager.rs:1-183`, `crates/tui/src/automation_manager.rs:1-173`

---

## 9.3 Fleet: Multi-Agent Orchestration

Multi-agent workloads scale horizontally across worker runtimes managed by the Fleet subsystem. Workers execute under shared scheduling ledgers, synchronizing state and routing subagent messages through coordinated channels. 

TUI views provide real-time visibility into worker health, resource consumption, and lane assignments.

For details, see [Fleet: Multi-Agent Orchestration](#9.3).

Sources: `crates/tui/src/task_manager.rs:1-50`, `crates/tui/src/automation_manager.rs:1-40`

---

## 9.4 Workflows and RLM

Workflows provide structured multi-step execution graphs authored in JavaScript inside an `rquickjs` virtual machine environment. They support security gates, user elevation prompts, plan approvals, and integration with the Reasoning Language Model (RLM) turn bridge and REPL.

For details, see [Workflows and RLM](#9.4).

Sources: `crates/tui/src/task_manager.rs:1-30`, `crates/tui/src/automation_manager.rs:1-30`

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/command-contract/src/facets/debug_operations.rs](crates/command-contract/src/facets/debug_operations.rs)
- [crates/command-contract/src/outcome.rs](crates/command-contract/src/outcome.rs)
- [crates/tui/src/commands/contract/config_policy.rs](crates/tui/src/commands/contract/config_policy.rs)
- [crates/tui/src/commands/contract/debug_operations.rs](crates/tui/src/commands/contract/debug_operations.rs)
- [crates/tui/src/commands/debug_diagnostics_surface_tests.rs](crates/tui/src/commands/debug_diagnostics_surface_tests.rs)
- [crates/tui/src/commands/debug_group.rs](crates/tui/src/commands/debug_group.rs)
- [crates/tui/src/commands/debug_mutation_host_tests.rs](crates/tui/src/commands/debug_mutation_host_tests.rs)
- [crates/tui/src/commands/fixtures/structcopy_baseline.README.md](crates/tui/src/commands/fixtures/structcopy_baseline.README.md)
- [crates/tui/src/commands/fixtures/structcopy_baseline.json](crates/tui/src/commands/fixtures/structcopy_baseline.json)
- [crates/tui/src/commands/groups/session/export.rs](crates/tui/src/commands/groups/session/export.rs)
- [crates/tui/src/commands/groups/session/structcopy.rs](crates/tui/src/commands/groups/session/structcopy.rs)
- [crates/tui/src/commands/session_export_test_support.rs](crates/tui/src/commands/session_export_test_support.rs)
- [crates/tui/src/commands/session_structcopy_host.rs](crates/tui/src/commands/session_structcopy_host.rs)
- [crates/tui/src/commands/session_structcopy_host_tests.rs](crates/tui/src/commands/session_structcopy_host_tests.rs)
- [crates/tui/src/commands/session_structcopy_regression_tests.rs](crates/tui/src/commands/session_structcopy_regression_tests.rs)
- [crates/tui/src/commands/traits.rs](crates/tui/src/commands/traits.rs)
- [crates/tui/src/notify/sound_policy.rs](crates/tui/src/notify/sound_policy.rs)
- [crates/tui/src/session_manager.rs](crates/tui/src/session_manager.rs)
- [crates/tui/src/tools/file_search.rs](crates/tui/src/tools/file_search.rs)
- [crates/tui/src/tools/project.rs](crates/tui/src/tools/project.rs)
- [crates/tui/src/tools/search.rs](crates/tui/src/tools/search.rs)
- [crates/tui/src/tools/search/tests.rs](crates/tui/src/tools/search/tests.rs)
- [crates/tui/src/tui/command_palette.rs](crates/tui/src/tui/command_palette.rs)
- [crates/tui/src/tui/file_mention.rs](crates/tui/src/tui/file_mention.rs)
- [crates/tui/src/tui/file_picker.rs](crates/tui/src/tui/file_picker.rs)
- [crates/tui/src/tui/history/latex_render.rs](crates/tui/src/tui/history/latex_render.rs)
- [crates/tui/src/tui/history/message.rs](crates/tui/src/tui/history/message.rs)
- [crates/tui/src/tui/hotbar/actions.rs](crates/tui/src/tui/hotbar/actions.rs)
- [crates/tui/src/tui/mention_completion.rs](crates/tui/src/tui/mention_completion.rs)
- [crates/tui/src/tui/session_picker.rs](crates/tui/src/tui/session_picker.rs)
- [crates/tui/src/tui/views/help.rs](crates/tui/src/tui/views/help.rs)
- [crates/tui/src/working_set.rs](crates/tui/src/working_set.rs)
- [scripts/check-command-migration-manifest.py](scripts/check-command-migration-manifest.py)
- [scripts/command-migration-topology.json](scripts/command-migration-topology.json)
- [scripts/test_check_command_migration_manifest.py](scripts/test_check_command_migration_manifest.py)

</details>



## Purpose and Scope

This page covers the technical implementation of Codewhale's session management subsystem. It details persistent storage models, advisory locking, journal archiving, session resumption and forking semantics, the `SessionPickerView` TUI interface, export workflows, secret scrubbing, and working set path tracking.

---

## 1. Storage Architecture and SessionManager

The session persistence layer manages conversation history, metadata, and sidecar logs. Sessions are bounded by global retention limits: active transcripts are capped at `MAX_SESSIONS` (`50`), and empty auto-created stubs are capped at `MAX_EMPTY_SESSION_STUBS` (`10`) to prevent junk entries from consuming slots (`crates/tui/src/session_manager.rs:38-43`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    SM["SessionManager"]
    LK["open_private_lock_file()"]
    JA["JOURNAL_ARCHIVE_DIR"]
    
    subnl["Natural Language Space"]
    NL1["User Conversation State"] --> SM
    SM --> LK
    LK --> JA
```
*Figure 1: Session persistence pipeline mapping storage operations to underlying code entities.*

### Key Storage Components
- **Schema Versioning:** Documents enforce `CURRENT_SESSION_SCHEMA_VERSION` (`1`) and `CURRENT_LATE_USAGE_SCHEMA_VERSION` (`1`) (`crates/tui/src/session_manager.rs:62,65`).
- **Journal Archiving:** Sidecar JSONL files (`JOURNAL_ARCHIVE_DIR`, `.journal-archive/<id>.jsonl`) offload old journal entries when `JOURNAL_PRUNE_DEAD_THRESHOLD` (`4,096`) entries are exceeded, retaining `JOURNAL_RETAINED_DEAD_ENTRIES` (`1,024`) inline for fast tree queries (`crates/tui/src/session_manager.rs:48-57`).
- **Advisory Locking:** `open_private_lock_file` creates owner-only (`0600`) advisory lock sidecars to ensure atomic modifications without symlink traversal risks (`crates/tui/src/session_manager.rs:178-180`).

Sources: `crates/tui/src/session_manager.rs:33-180`

---

## 2. Resume, Fork, and Branching

Sessions can be resumed by unique identifiers or file paths, restoring the exact message history, configuration profile, and tool execution receipts.

- **Branching Semantics:** Off-branch journal entries are tracked via `SessionJournal` and `SessionEntry` structures (`crates/tui/src/session_manager.rs:14`). When a user forks a conversation, a new session node inherits the parent transcript up to the fork point, writing a distinct journal branch.
- **Goal and Plan Snapshots:** Resuming a session loads associated goal snapshots (`GoalSnapshot`), execution plans (`PlanSnapshot`), and todo lists (`TodoListSnapshot`) from session-specific storage directories like `.goals` (`crates/tui/src/session_manager.rs:15-18,58`).

Sources: `crates/tui/src/session_manager.rs:9-20`, `crates/tui/src/session_tree.rs`

---

## 3. Session Picker UI (`SessionPickerView`)

The session picker modal (`SessionPickerView`) allows users to search, filter, preview, rename, and delete past sessions (`crates/tui/src/tui/session_picker.rs:119`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    SPV["SessionPickerView"]
    PSL["PendingSessionList"]
    PC["PreviewCache"]
    
    subnl["Natural Language Space"]
    NL1["Browse & Filter Sessions"] --> SPV
    SPV --> PSL
    PSL --> PC
    PC --> SPV
```
*Figure 2: Session picker component architecture connecting user navigation to caching layers.*

### Performance and Caching Mechanics
- **Asynchronous Listings:** `PendingSessionList` performs metadata scans off the main event loop, preventing UI freezes as the session store grows (`crates/tui/src/tui/session_picker.rs:103-110`).
- **Bounded Preview Cache:** `PreviewCache` implements a least-recently-used (LRU) cache with `PREVIEW_CACHE_CAPACITY` (`16`) entries, storing rendered transcripts so scrolling through long lists avoids expensive disk reads (`crates/tui/src/tui/session_picker.rs:48-57`).
- **Workspace Scoping:** Sessions can be filtered by canonical workspace paths (`workspace_scope`), archived status (`show_archived`), and empty session stubs (`hide_empty_sessions`) (`crates/tui/src/tui/session_picker.rs:148-164`).

Sources: `crates/tui/src/tui/session_picker.rs:48-173`

---

## 4. Export and Secret Scrubbing

Session export operations bundle transcripts, artifacts, and approval receipts into portable formats.

- **Export Bundles:** Handled via dedicated export command groups (`crates/tui/src/commands/groups/session/export.rs`), session data is serialized while stripping machine-local absolute paths where requested.
- **Secret Scrubbing:** Before exporting or persisting telemetry/late usage records (`LateUsageRecord`), sensitive payloads, authorization headers, and API keys are sanitized using route envelope scrubbing (`crate::cost_status::EffectiveRouteEnvelope`) and redaction filters (`crates/tui/src/session_manager.rs:82-116`).

Sources: `crates/tui/src/session_manager.rs:82-116`, `crates/tui/src/commands/groups/session/export.rs`

---

## 5. Working Set and Workspace Context (`working_set.rs`)

The `Workspace` struct tracks repository-aware active paths to prioritize context for the assistant (`crates/tui/src/working_set.rs:30`).

```rust
pub struct Workspace {
    pub root: PathBuf,
    cwd: Option<PathBuf>,
    completion_walk_depth: Option<usize>,
    follow_links: bool,
}
```
*(Reference: `crates/tui/src/working_set.rs:30-40`)*

- **Two-Pass Path Resolution:** `Workspace::resolve_exact` searches the workspace root first, falling back to the process current working directory (`cwd`) without engaging in expensive fuzzy tree traversal on the critical path (`crates/tui/src/working_set.rs:134-155`).
- **Mention Integration:** `@`-mentions parsed by `file_mention.rs` query the workspace index to inline file contents or directory listings up to size limits (`MAX_MENTION_FILE_BYTES`, `128 * 1024`) (`crates/tui/src/tui/file_mention.rs:41`).

Sources: `crates/tui/src/working_set.rs:30-155`, `crates/tui/src/tui/file_mention.rs:24-45`

---

# Page: Tasks and Automations

# Tasks and Automations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/automation_manager.rs](crates/tui/src/automation_manager.rs)
- [crates/tui/src/commands/groups/core/workflow.rs](crates/tui/src/commands/groups/core/workflow.rs)
- [crates/tui/src/operate.rs](crates/tui/src/operate.rs)
- [crates/tui/src/task_manager.rs](crates/tui/src/task_manager.rs)
- [crates/tui/src/tools/automation.rs](crates/tui/src/tools/automation.rs)
- [crates/tui/src/tools/send_later.rs](crates/tui/src/tools/send_later.rs)
- [crates/tui/src/tui/automation_panel.rs](crates/tui/src/tui/automation_panel.rs)
- [crates/tui/src/tui/automation_routing.rs](crates/tui/src/tui/automation_routing.rs)
- [crates/tui/src/tui/views/automations.rs](crates/tui/src/tui/views/automations.rs)
- [crates/tui/src/tui/views/automations/editor.rs](crates/tui/src/tui/views/automations/editor.rs)
- [crates/tui/src/tui/views/workflows_manager.rs](crates/tui/src/tui/views/workflows_manager.rs)

</details>



This page covers the core subsystems responsible for persistent background execution, durable scheduling, recurring automations, delayed continuations (`send_later`), always-on operations (`operate`), and their corresponding TUI views and model-visible tool contracts. 

Codewhale manages asynchronous work through a unified architecture that persists state under `~/.codewhale/` [crates/tui/src/automation_manager.rs:4-5] and integrates background tasks directly into runtime thread and turn records [crates/tui/src/task_manager.rs:4-5].

---

## 1. Durable Task Management (`TaskManager`)

The background task execution engine is implemented in `crates/tui/src/task_manager.rs` and provides persistent, bounded worker execution across process restarts [crates/tui/src/task_manager.rs:1-5].

### Core Architecture and Lifecycle
Tasks are modeled via `TaskStatus` [crates/tui/src/task_manager.rs:84-92] and `TaskTerminalReason` [crates/tui/src/task_manager.rs:123-131]. Execution is bound to a trusted runtime scope [crates/tui/src/task_manager.rs:42-44] using a bounded worker pool defaulting to 2 workers (bounded between `DEFAULT_WORKERS` and `MAX_WORKERS`) [crates/tui/src/task_manager.rs:33-34].

```mermaid
graph TD
    subgraph "Task Lifecycle"
    A["TaskStatus::Queued"] -->|"worker claims"| B["TaskStatus::Running"]
    B -->|"finishes successfully"| C["TaskStatus::Completed"]
    B -->|"encounters error"| D["TaskStatus::Failed"]
    B -->|"explicit stop / timeout"| E["TaskStatus::Canceled"]
    end
```
*Sources: [crates/tui/src/task_manager.rs:84-92]*, [crates/tui/src/task_manager.rs:123-131]

Every task links its execution timeline to `RuntimeThreadManager` and `RuntimeTurnRecord` entities [crates/tui/src/task_manager.rs:26-30], unifying background execution timelines with interactive sessions. 

Sources: [crates/tui/src/task_manager.rs:1-32]

---

## 2. Automation Manager & Durable Scheduling

Automations are local-first recurring or conditional jobs that enqueue standard background tasks [crates/tui/src/automation_manager.rs:1-5]. They are stored under `~/.codewhale/automations/` [crates/tui/src/automation_manager.rs:4-5].

### Records and Delivery Modes
An `AutomationRecord` defines the automation name, prompt, schedule (`rrule`), working directories (`cwds`), model routing choices, and an `AutomationDeliveryMode` [crates/tui/src/automation_manager.rs:157-164]:
*   `AutomationDeliveryMode::Task`: Standard scheduled job running an agent task.
*   `AutomationDeliveryMode::Watcher`: Condition-check mode where the agent output must evaluate to `AUTOMATION_WATCHER_NO_REPORT_SENTINEL` (`"NOTHING_TO_REPORT"`) if no state changes occurred [crates/tui/src/automation_manager.rs:49-50, 157-161].

### Delayed Triggers
One-shot delayed continuations are managed via `DelayedTriggerRecord` and `CreateDelayedTriggerRequest` stored under `~/.codewhale/automations/triggers/` [crates/tui/src/automation_manager.rs:84-134]. 

```mermaid
graph TD
    subgraph "Automation & Trigger Execution Space"
    AM["AutomationManager"] -->|"collect_due_runs"| AR["AutomationRecord"]
    AR -->|"enqueues"| TM["SharedTaskManager"]
    DT["DelayedTriggerRecord"] -->|"fires at fire_at"| TM
    TM -->|"spawns worker"| RT["RuntimeThreadManager"]
    end
```
*Sources: [crates/tui/src/automation_manager.rs:30]*, [crates/tui/src/automation_manager.rs:84-118]

Sources: [crates/tui/src/automation_manager.rs:1-135]

---

## 3. Send Later and Delayed Continuations

The `send_later` tool exposes one-shot delayed continuations to the model [crates/tui/src/tools/send_later.rs:1-5]. It supports actions `schedule`, `list`, `read`, and `cancel` [crates/tui/src/tools/send_later.rs:9-14].

### Tool Contract and Actions
The model invokes `send_later` with mutually exclusive `delay_minutes` or absolute `fire_at` (ISO 8601 UTC strings) parameters alongside a `message` and optional `workspace` [crates/tui/src/tools/send_later.rs:101-150].

```mermaid
graph TD
    subgraph "SendLaterTool Action Dispatch"
    ST["SendToolSpec::execute"] -->|"action = schedule"| SCH["CreateDelayedTriggerRequest"]
    ST -->|"action = cancel"| CAN["Cancel DelayedTriggerRecord"]
    SCH --> AM["SharedAutomationManager"]
    CAN --> AM
    end
```
*Sources: [crates/tui/src/tools/send_later.rs:22-24, 93-191]*

Sources: [crates/tui/src/tools/send_later.rs:1-191]

---

## 4. Operate Loop and Always-On Operations

Always-on fleet operations (`Operation`) match the landed CWC `OperateRecord` specification (`Hmbown/cwc` PR #284) [crates/tui/src/operate.rs:1-8].

### Structure and Pacing
An `Operation` tracks direction, burn rates (`OperateBurnRate`), lead operators (`OperateRosterMember`), lead plans (`OperateLeadPlan`), and dynamic pacing controls (`OperatePace`: `Unbounded`, `Hold`, `Throttle`, `Widen`) [crates/tui/src/operate.rs:40-130].

```mermaid
graph TD
    subgraph "Operate Control Loop"
    OP["Operation::new"] --> PL["Operation::plan_from_direction"]
    PL --> PR["Operation::project"]
    PR --> ST["OperateStatus::Planning / Running / IdleBlocked"]
    end
```
*Sources: [crates/tui/src/operate.rs:49-55, 144-184]*

Sources: [crates/tui/src/operate.rs:1-195]

---

## 5. Automation Tools and UI Panels

Model visibility and user interfaces bridge background infrastructure with interactive TUI panes and model tools.

### Model-Visible Automation Tools
The model interacts with automations via the unified `AutomationTool` specification (`crates/tui/src/tools/automation.rs`), routing actions such as `create`, `list`, `read`, `update`, `pause`, `resume`, `delete`, and `run` [crates/tui/src/tools/automation.rs:1-52]. 
*   `require_dispatch_owner()` checks whether the execution host has an attached persistent execution owner before allowing active schedules [crates/tui/src/tools/automation.rs:36-46].

### TUI Rooms and Panels
*   **Automations Room (`AutomationsView`)**: Managed under `crates/tui/src/tui/views/automations.rs`, providing list/detail navigation, single-key control bindings (pause, resume, run now, delete), and draft editing [crates/tui/src/tui/views/automations.rs:1-120].
*   **Activity Band Projection (`AutomationPanelState`)**: Implemented in `crates/tui/src/tui/automation_panel.rs`, folding scans of active automations and live/failed runs to display unacknowledged failure counts and settled run receipts [crates/tui/src/tui/automation_panel.rs:1-115].
*   **Workflow Run Dashboard (`WorkflowsManagerView`)**: Implemented in `crates/tui/src/tui/views/workflows_manager.rs`, listing active/retained runs and host actions [crates/tui/src/tui/views/workflows_manager.rs:1-110].

```mermaid
graph TD
    subgraph "UI and Routing Entity Space"
    AV["AutomationsView"] -->|"modifies"| SAM["SharedAutomationManager"]
    AP["AutomationPanelState"] -->|"folds scan"| AS["AutomationScan"]
    WMV["WorkflowsManagerView"] -->|"reads journal"| HWD["host_workflow_run_details"]
    AR["crate::tui::automation_routing::handle_action"] -->|"produces"| HC["HistoryCell::Automation"]
    end
```
*Sources: [crates/tui/src/tui/automation_routing.rs:17-84]*, [crates/tui/src/tui/automation_panel.rs:39-44]*, [crates/tui/src/tui/views/automations.rs:74-129]*, [crates/tui/src/tui/views/workflows_manager.rs:92-128]*

Sources: [crates/tui/src/tools/automation.rs:1-160], [crates/tui/src/tui/automation_routing.rs:1-107], [crates/tui/src/tui/automation_panel.rs:1-120], [crates/tui/src/tui/views/automations.rs:1-130], [crates/tui/src/tui/views/workflows_manager.rs:1-130]

---

# Page: Fleet: Multi-Agent Orchestration

# Fleet: Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/protocol/src/fleet.rs](crates/protocol/src/fleet.rs)
- [crates/tui/src/commands/groups/core/fleet.rs](crates/tui/src/commands/groups/core/fleet.rs)
- [crates/tui/src/fleet/alerts.rs](crates/tui/src/fleet/alerts.rs)
- [crates/tui/src/fleet/control.rs](crates/tui/src/fleet/control.rs)
- [crates/tui/src/fleet/executor.rs](crates/tui/src/fleet/executor.rs)
- [crates/tui/src/fleet/host.rs](crates/tui/src/fleet/host.rs)
- [crates/tui/src/fleet/identity.rs](crates/tui/src/fleet/identity.rs)
- [crates/tui/src/fleet/ledger.rs](crates/tui/src/fleet/ledger.rs)
- [crates/tui/src/fleet/manager.rs](crates/tui/src/fleet/manager.rs)
- [crates/tui/src/fleet/mod.rs](crates/tui/src/fleet/mod.rs)
- [crates/tui/src/fleet/profile.rs](crates/tui/src/fleet/profile.rs)
- [crates/tui/src/fleet/roster.rs](crates/tui/src/fleet/roster.rs)
- [crates/tui/src/fleet/scheduler.rs](crates/tui/src/fleet/scheduler.rs)
- [crates/tui/src/fleet/scout.rs](crates/tui/src/fleet/scout.rs)
- [crates/tui/src/fleet/store.rs](crates/tui/src/fleet/store.rs)
- [crates/tui/src/fleet/task_spec.rs](crates/tui/src/fleet/task_spec.rs)
- [crates/tui/src/fleet/worker_runtime.rs](crates/tui/src/fleet/worker_runtime.rs)
- [crates/tui/src/lib/terminal_mode_test_cases_03.rs](crates/tui/src/lib/terminal_mode_test_cases_03.rs)
- [crates/tui/src/runtime_api/constitution.rs](crates/tui/src/runtime_api/constitution.rs)
- [crates/tui/src/tools/subagent/tests/roster_routes.rs](crates/tui/src/tools/subagent/tests/roster_routes.rs)
- [crates/tui/src/tools/tui_help.rs](crates/tui/src/tools/tui_help.rs)
- [crates/tui/src/tui/views/fleet_detail.rs](crates/tui/src/tui/views/fleet_detail.rs)
- [crates/tui/src/tui/views/fleet_list.rs](crates/tui/src/tui/views/fleet_list.rs)
- [crates/tui/src/tui/views/fleet_roster.rs](crates/tui/src/tui/views/fleet_roster.rs)
- [crates/tui/src/tui/views/fleet_roster/tests.rs](crates/tui/src/tui/views/fleet_roster/tests.rs)
- [crates/tui/src/tui/views/fleet_setup.rs](crates/tui/src/tui/views/fleet_setup.rs)
- [crates/tui/src/worker_profile.rs](crates/tui/src/worker_profile.rs)
- [docs/design/DECONSTRUCTION_ROADMAP.md](docs/design/DECONSTRUCTION_ROADMAP.md)
- [docs/design/TUI_DECONSTRUCTION.md](docs/design/TUI_DECONSTRUCTION.md)
- [scripts/runtime-boundary-baseline.json](scripts/runtime-boundary-baseline.json)

</details>



### Purpose and Scope

The Fleet subsystem (`crates/tui/src/fleet/` and `crates/protocol/src/fleet.rs`) provides multi-agent orchestration for Codewhale. It allows complex software engineering workflows to be decomposed into bounded tasks, dispatched across named agent roles (the roster), executed via headless subprocesses (`codewhale exec`), and audited through an append-only JSONL ledger. This page details the Fleet manager loop, durable ledger records, roster resolution, worker runtimes, host adapters, and TUI control views.

---

## 1. Fleet Architecture and Control Plane Protocol

The Fleet control plane coordinates state transitions between queued tasks, leased worker slots, and terminal outputs. The central orchestrator is [`FleetManager`]([crates/tui/src/fleet/manager.rs:39-61]()), which manages the workspace path, append-only `FleetLedger`, execution config, and sub-agent bindings.

Run descriptions and telemetry contract types are defined in [`crates/protocol/src/fleet.rs`]([crates/protocol/src/fleet.rs:1-179]()), representing runs via [`FleetRun`]([crates/protocol/src/fleet.rs:39-90]()), tasks via [`FleetTaskSpec`]([crates/protocol/src/fleet.rs:1-1863]()), and workers via [`FleetWorkerSpec`]([crates/protocol/src/fleet.rs:1-1863]()).

```mermaid
graph TD
    "FleetManager"[ "FleetManager struct" ] -->|"drives"| "FleetLedger"[ "FleetLedger (append-only jsonl)" ]
    "FleetManager" -->|"schedules via"| "FleetScheduler"[ "FleetScheduler policy" ]
    "FleetManager" -->|"launches via"| "FleetExecutor"[ "FleetExecutor subprocess bridge" ]
    "FleetExecutor" -->|"uses host adapter"| "LocalProcessFleetHostAdapter"[ "LocalProcessFleetHostAdapter" ]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [crates/tui/src/fleet/manager.rs:39-61](), [crates/protocol/src/fleet.rs:39-90](), [crates/tui/src/fleet/executor.rs:1-20](), [crates/tui/src/fleet/host.rs:173-176]()*

Before any task document is admitted into a run, `validate_run_document_with` ensures that roster members exist and model routes resolve successfully [crates/tui/src/fleet/manager.rs:111-148]().

Sources: [crates/tui/src/fleet/manager.rs:39-148](), [crates/protocol/src/fleet.rs:39-90]()

---

## 2. Durable Ledger and Event Stream

Fleet durability relies on an append-only JSONL log stored at `.codewhale/fleet.jsonl` [crates/tui/src/fleet/ledger.rs:26-33](). The ledger records state transitions without embedding large file contents directly.

The ledger exposes variants via [`FleetLedgerRecord`]([crates/tui/src/fleet/ledger.rs:105-181]()), including:
* [`FleetLedgerRecord::RunCreated`]([crates/tui/src/fleet/ledger.rs:115-119]())
* [`FleetLedgerRecord::TaskEnqueued`]([crates/tui/src/fleet/ledger.rs:125-127]())
* [`FleetLedgerRecord::TaskLeased`]([crates/tui/src/fleet/ledger.rs:128-134]())
* [`FleetLedgerRecord::TaskAttemptFinalized`]([crates/tui/src/fleet/ledger.rs:154-160]())
* [`FleetLedgerRecord::Heartbeat`]([crates/tui/src/fleet/ledger.rs:172-179]())

```mermaid
graph TD
    "FleetLedgerRecord"[ "FleetLedgerRecord enum" ] -->|"persists"| "RunCreated"[ "RunCreated payload" ]
    "FleetLedgerRecord" -->|"persists"| "TaskEnqueued"[ "TaskEnqueued entry" ]
    "FleetLedgerRecord" -->|"persists"| "TaskLeased"[ "TaskLeased worker mapping" ]
    "FleetLedgerRecord" -->|"persists"| "TaskAttemptFinalized"[ "TaskAttemptFinalized event + receipt" ]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [crates/tui/src/fleet/ledger.rs:105-181]()*

Process-wide wake notifications are managed via `subscribe_fleet_ledger_appends`, ensuring asynchronous consumers receive updates when new ledger lines are flushed [crates/tui/src/fleet/ledger.rs:64-74]().

Sources: [crates/tui/src/fleet/ledger.rs:26-85](), [crates/tui/src/fleet/ledger.rs:105-181]()

---

## 3. Worker Roster, Profiles and Identity

The Fleet roster (`crates/tui/src/fleet/roster.rs` and `crates/tui/src/fleet/store.rs`) merges multiple configuration layers into a single named party of agent roles [crates/tui/src/fleet/roster.rs:1-19]().

### Merge Precedence
1. **Workspace**: `.codewhale/agents/*.toml` (project-scoped, subject to project trust)
2. **Personal**: `$CODEWHALE_HOME/agents/*.toml`
3. **Config**: `[fleet.profiles]` entries from `config.toml`
4. **Plugin**: Provided by loaded extension plugins
5. **BuiltIn**: Default built-in roles (`worker`, `scout`, `planner`, `reviewer`, `builder`, `verifier`, `consultant`)
6. **Claude Code**: Discovered `.claude/agents/*.md` files (lowest precedence)

```mermaid
graph TD
    "WorkspaceLayer"[ "Workspace .codewhale/agents" ] -->|"overrides by id"| "FleetRoster"[ "FleetRoster merged members" ]
    "PersonalLayer"[ "Personal ~/.codewhale/agents" -->|"overrides by id"| "FleetRoster"
    "ConfigLayer"[ "Config.toml [fleet.profiles]" ] -->|"overrides by id"| "FleetRoster"
    "BuiltInLayer"[ "Built-in Party Defaults" ] -->|"overrides by id"| "FleetRoster"
    
    classDef default stroke:#000,fill:none;
```
*Sources: [crates/tui/src/fleet/roster.rs:1-46]()*

Worker capabilities are governed by `PermissionSet`, `ShellPolicy`, and `ToolScope` defined in [`crates/tui/src/worker_profile.rs`]([crates/tui/src/worker_profile.rs:1-120]()). Child profiles are always derived from their parent and intersect capabilities to enforce non-escalation [crates/tui/src/worker_profile.rs:6-72]().

When launching a task, selected members are frozen into durable metadata via `FrozenFleetMember` to prevent runtime drift if profile files change during a run [crates/tui/src/fleet/worker_runtime.rs:37-63]().

Sources: [crates/tui/src/fleet/roster.rs:1-46](), [crates/tui/src/fleet/store.rs:1-25](), [crates/tui/src/worker_profile.rs:6-72](), [crates/tui/src/fleet/worker_runtime.rs:37-121]()

---

## 4. Executor and Host Adapters

Fleet workers execute as headless `codewhale exec` subprocesses rather than separate simulation loops [crates/tui/src/fleet/executor.rs:1-20](). 

### Key Functions
* `build_worker_exec_command`: Generates the `--output-format stream-json` CLI argument vector for a task [crates/tui/src/fleet/executor.rs:81-103]()
* `build_worker_exec_command_with_profiles`: Resolves exact task profiles and model routes [crates/tui/src/fleet/executor.rs:115-142]()
* `build_worker_exec_command_with_launch_spec`: Attaches machine-readable outer authority envelopes [crates/tui/src/fleet/executor.rs:148-160]()

Process isolation is delegated to host adapters implementing [`FleetHostAdapter`]([crates/tui/src/fleet/host.rs:159-170]()). [`LocalProcessFleetHostAdapter`]([crates/tui/src/fleet/host.rs:173-176]()) spawns local subprocesses, monitors memory usage, and handles process termination and cleanup.

```mermaid
graph TD
    "FleetManager"[ "FleetManager" ] -->|"requests start"| "FleetHostAdapter"[ "FleetHostAdapter trait" ]
    "FleetHostAdapter" -->|"implemented by"| "LocalProcessFleetHostAdapter"[ "LocalProcessFleetHostAdapter" ]
    "LocalProcessFleetHostAdapter" -->|"spawns"| "ChildProcess"[ "codewhale exec subprocess" ]
    "ChildProcess" -->|"streams NDJSON"| "FleetExecutor"[ "FleetExecutor mapping" ]
    "FleetExecutor" -->|"appends to"| "FleetLedger"[ "FleetLedger" ]

    classDef default stroke:#000,fill:none;
```
*Sources: [crates/tui/src/fleet/executor.rs:1-20](), [crates/tui/src/fleet/host.rs:159-176]()*

Sources: [crates/tui/src/fleet/executor.rs:1-160](), [crates/tui/src/fleet/host.rs:1-176](), [crates/tui/src/fleet/worker_runtime.rs:1-13]बाड़ी

---

## 5. Fleet TUI Surface and Views

The Fleet terminal UI provides operator control panels, roster inspection, and setup wizards.

### Core Views
* **Roster View (`FleetRosterView`)**: Displays the active session operator and the merged agent party. Row 0 represents the session operator (the leader model), followed by roster members [crates/tui/src/tui/views/fleet_roster.rs:1-168]().
* **Setup View (`fleet_setup.rs`)**: Provides a progressive setup flow for agent teams. Resolves via `resolve_fleet_setup_edit_target` to either edit legacy profiles or modify a named v2 Fleet configuration [crates/tui/src/tui/views/fleet_setup.rs:1-91]().

```mermaid
graph TD
    "App"[ "App state" ] -->|"renders"| "FleetRosterView"[ "FleetRosterView (barracks)" ]
    "FleetRosterView" -->|"inspects"| "FleetRoster"[ "FleetRoster merged profiles" ]
    "App" -->|"invokes /fleet setup"| "FleetSetupEditTarget" [ "FleetSetupEditTarget resolver" ]
    "FleetSetupEditTarget" -->|"routes to"| "SelectedFleet"[ "Named v2 Fleet Detail Editor" ]
    "FleetSetupEditTarget" -->|"routes to"| "LegacyProfiles"[ "Legacy Profile Wizard" ]

    classDef default stroke:#000,fill:none;
```
*Sources: [crates/tui/src/tui/views/fleet_roster.rs:1-168](), [crates/tui/src/tui/views/fleet_setup.rs:61-91]()*

Sources: [crates/tui/src/tui/views/fleet_roster.rs:1-168](), [crates/tui/src/tui/views/fleet_setup.rs:1-91]()

---

# Page: Workflows and RLM

# Workflows and RLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/fleet/exact.rs](crates/tui/src/fleet/exact.rs)
- [crates/tui/src/repl/mod.rs](crates/tui/src/repl/mod.rs)
- [crates/tui/src/repl/runtime.rs](crates/tui/src/repl/runtime.rs)
- [crates/tui/src/repl/sandbox.rs](crates/tui/src/repl/sandbox.rs)
- [crates/tui/src/rlm/bridge.rs](crates/tui/src/rlm/bridge.rs)
- [crates/tui/src/rlm/mod.rs](crates/tui/src/rlm/mod.rs)
- [crates/tui/src/rlm/prompt.rs](crates/tui/src/rlm/prompt.rs)
- [crates/tui/src/rlm/turn.rs](crates/tui/src/rlm/turn.rs)
- [crates/tui/src/tools/subagent/tests/route_replacement.rs](crates/tui/src/tools/subagent/tests/route_replacement.rs)
- [crates/tui/src/tools/workflow/journal.rs](crates/tui/src/tools/workflow/journal.rs)
- [crates/tui/src/tools/workflow/mod.rs](crates/tui/src/tools/workflow/mod.rs)
- [crates/tui/src/tools/workflow/plan_schema.rs](crates/tui/src/tools/workflow/plan_schema.rs)
- [crates/tui/src/tools/workflow/report.rs](crates/tui/src/tools/workflow/report.rs)
- [crates/tui/src/tools/workflow/view.rs](crates/tui/src/tools/workflow/view.rs)
- [crates/tui/src/tools/workflow_plan_approval.rs](crates/tui/src/tools/workflow_plan_approval.rs)
- [crates/workflow-js/src/driver.rs](crates/workflow-js/src/driver.rs)
- [crates/workflow-js/src/error.rs](crates/workflow-js/src/error.rs)
- [crates/workflow-js/src/lib.rs](crates/workflow-js/src/lib.rs)
- [crates/workflow-js/src/testing.rs](crates/workflow-js/src/testing.rs)
- [crates/workflow-js/src/vm.rs](crates/workflow-js/src/vm.rs)
- [crates/workflow-js/tests/vm_tests.rs](crates/workflow-js/tests/vm_tests.rs)
- [crates/workflow/Cargo.toml](crates/workflow/Cargo.toml)
- [crates/workflow/src/elevation.rs](crates/workflow/src/elevation.rs)
- [crates/workflow/src/fleet_composition.rs](crates/workflow/src/fleet_composition.rs)
- [crates/workflow/src/fleet_snapshot.rs](crates/workflow/src/fleet_snapshot.rs)
- [crates/workflow/src/gates.rs](crates/workflow/src/gates.rs)
- [crates/workflow/src/js_authoring.rs](crates/workflow/src/js_authoring.rs)
- [crates/workflow/src/lib.rs](crates/workflow/src/lib.rs)
- [crates/workflow/src/named_fleet.rs](crates/workflow/src/named_fleet.rs)
- [crates/workflow/src/reasoning_router.rs](crates/workflow/src/reasoning_router.rs)
- [docs/AUTOMATIC_WORKFLOWS.md](docs/AUTOMATIC_WORKFLOWS.md)
- [docs/FLEET.md](docs/FLEET.md)
- [docs/FLEET_WORKFLOW_TUTORIAL.md](docs/FLEET_WORKFLOW_TUTORIAL.md)
- [docs/GUIDE.md](docs/GUIDE.md)
- [docs/MODES.md](docs/MODES.md)
- [docs/WORKFLOW_AUTHORING.md](docs/WORKFLOW_AUTHORING.md)
- [docs/design/WORKFLOWS_GOAL_PARITY.md](docs/design/WORKFLOWS_GOAL_PARITY.md)
- [docs/zh_hans/GUIDE.md](docs/zh_hans/GUIDE.md)
- [docs/zh_hans/MODES.md](docs/zh_hans/MODES.md)
- [workflows/stopship.workflow.js](workflows/stopship.workflow.js)

</details>



## Purpose and Scope
This page documents the technical implementation of Codewhale workflows, JavaScript-based workflow authoring over a sandboxed `rquickjs` VM, workflow gates, plan approval, elevation analysis, and the Recursive Language Model (RLM) turn bridge and persistent Python Read-Eval-Print Loop (REPL). It covers the Rust intermediate representation (IR), VM sandboxing rules, tool drivers, and inter-process control communication.

Sources: `docs/MODES.md`, `crates/workflow/src/lib.rs`, `crates/workflow-js/src/vm.rs`, `crates/tui/src/tools/workflow/mod.rs`, `crates/tui/src/rlm/turn.rs`, `crates/tui/src/repl/runtime.rs`

---

## 1. Workflow Architecture and Intermediate Representation
Workflows coordinate multi-step tasks across sub-agents with dependencies, conditional branches, reductions, and explicit gates. The core compiler and intermediate representation (IR) reside in `crates/workflow`, stopping at the Rust-owned `WorkflowSpec` IR before runtime binding [crates/workflow/src/lib.rs:1-6].

```rust
pub struct WorkflowSpec {
    pub id: Option<String>,
    pub goal: String,
    pub description: Option<String>,
    pub budget: BudgetSpec,
    pub permissions: PermissionSpec,
    pub model_policy: ModelPolicy,
    pub promotion_policy: PromotionPolicy,
    pub gates: Vec<GateSpec>,
    pub nodes: Vec<WorkflowNode>,
}
```
* `WorkflowNode` defines execution branches via `BranchSet`, `Leaf`, `Sequence`, `Reduce`, and `TeacherReview` variants [crates/workflow/src/lib.rs:167-172].
* Fleet integration validates total node counts and depth limits using `WorkflowFleetLimits` [crates/workflow/src/lib.rs:138-163].

```mermaid
graph TD
  UserWorkflow["UserWorkflowScript"] --> Compiler["compile_javascript_workflow"]
  Compiler --> Extract["extract_workflow_object"]
  Extract --> Serde["serde_json::from_str<JsWorkflowSpec>"]
  Serde --> IR["WorkflowSpec IR"]
  IR --> Validate["validate_workflow_nodes"]
  Validate --> Ready["Executable WorkflowPlan"]

  sub-agent-routing["resolve_workflow_agent"] --> FleetMap["FleetRoleMap"]
  IR -.-> FleetMap
```
*Figure 1: Workflow Compilation and IR Pipeline bridging authoring input to verified structural representations.*

Sources: `crates/workflow/src/lib.rs:1-172`, `crates/workflow/src/js_authoring.rs:26-59`

---

## 2. JavaScript Authoring and the `rquickjs` VM
Workflows can be authored in JavaScript using workflow DSL constructs. The compilation layer (`compile_javascript_workflow`) parses the object literal passed to `workflow({...})` while stripping and rejecting unsafe asynchronous constructs (`async`, `await`, `import`, `fetch`, `eval`, `process`, `child_process`) [crates/workflow/src/js_authoring.rs:26-128].

Execution runs inside an isolated QuickJS instance managed by `WorkflowVm` [crates/workflow-js/src/vm.rs:1-137].

```rust
pub struct WorkflowVm {
    limits: VmLimits,
}

#[derive(Debug, Clone, Copy)]
pub struct VmLimits {
    pub memory_limit_bytes: usize,
    pub max_stack_bytes: usize,
}
```
* **Threading Model**: `rquickjs` contexts and `'js` values are `!Send`. Each run spawns on a dedicated OS thread with its own current-thread Tokio runtime [crates/workflow-js/src/vm.rs:1-8].
* **Resource Limits**: Configurable via `CODEWHALE_WORKFLOW_JS_MEMORY_LIMIT_MB` (default 32 MiB) and `CODEWHALE_WORKFLOW_JS_STACK_KB` (default 1 MiB) [crates/workflow-js/src/vm.rs:41-94].

Sources: `crates/workflow/src/js_authoring.rs:26-191`, `crates/workflow-js/src/vm.rs:1-179`

---

## 3. Workflow Driver and TUI Execution
The TUI workflow tool driver (`WorkflowTool`) converts abstract `task(...)` definitions emitted by the JS VM into live `SubAgentManager` spawns and manages execution records [crates/tui/src/tools/workflow/mod.rs:1-124].

```rust
pub struct WorkflowTool {
    manager: SharedSubAgentManager,
    runtime: SubAgentRuntime,
    approval_decision: &'static str,
}
```
* Bounded history is retained in memory, while full event traces persist in `.codewhale/workflow-runs.jsonl` [crates/tui/src/tools/workflow/mod.rs:65-89].
* Workflows can register themselves with the work-graph runtime via `WorkflowWorkLifecycle` to coordinate progress and To-do state [crates/tui/src/tools/workflow/mod.rs:130-154].

Sources: `crates/tui/src/tools/workflow/mod.rs:1-154`

---

## 4. Gates, Plan Approval, and Elevation
Workflow gate evaluations, role handoffs, and safety checks are coordinated by `crates/workflow/src/gates.rs` and `crates/workflow/src/elevation.rs`.

* **Gates**: Define checkpoints (e.g. `role_complete`, `approve`, `verify`) that control whether execution can advance between roles [crates/workflow/src/gates.rs:1-63].
* **Plan Elevation**: Evaluates whether a plan exceeds safety ceilings, utilizing `assess_workflow_elevation` and checking for high-risk operations via `is_shell_tool` and `is_write_tool` [crates/workflow/src/lib.rs:33-36].
* **Approval Analysis**: `analyze_workflow_plan_approval_with_config` determines whether user authorization or automated review is required before execution [crates/tui/src/tools/workflow_plan_approval.rs:49-52].

Sources: `crates/workflow/src/lib.rs:33-63`, `crates/tui/src/tools/workflow_plan_approval.rs:49-52`

---

## 5. RLM Turn Bridge and Python REPL
Recursive Language Model (RLM) turns run persistent Python subprocesses to inspect large contexts, chunk text, and perform recursive sub-queries [crates/tui/src/repl/runtime.rs:1-19].

```rust
pub struct PythonRuntime {
    child: Child,
    stdin: ChildStdin,
    stdout: BufReader<ChildStdout>,
    session_id: String,
    context_path: Option<PathBuf>,
    stdout_limit: usize,
    round_count: u64,
    started: Instant,
    round_timeout: Option<Duration>,
}
```

```mermaid
graph TD
  ModelAgent["LLM Agent"] --> RlmTurn["RlmTurnRunner"]
  RlmTurn --> PythonSubprocess["PythonRuntime Subprocess"]
  PythonSubprocess -->|Stdout RPC Req| StdinBridge["RpcRequest Matcher"]
  StdinBridge --> Dispatcher["RpcDispatcher"]
  Dispatcher -->|Sub-LLM Query| ChildLLM["SubAgent / LlmClient"]
  ChildLLM -->|RpcResponse| PythonSubprocess
  PythonSubprocess -->|Final Value| ResultCapture["RlmTurnResult"]
```
*Figure 2: RLM Turn and Python REPL IPC bridge mapping Python REPL control flows to sub-LLM execution.*

* **IPC Protocol**: Code blocks execute across standard input/output framed by `__RLM_RUN__` and `__RLM_END__` sentinels. Sub-queries use UUID-tagged JSON requests (`__RLM_REQ_<sid>__`) [crates/tui/src/repl/runtime.rs:9-18].
* **Termination & Tracing**: Turns terminate via explicit `FINAL(value)` calls, iteration exhaustion (`MAX_RLM_ITERATIONS = 25`), or unhandled exception limits (`MAX_CONSECUTIVE_NO_CODE = 3`), outputting structured trace logs via `RlmTurnResult` [crates/tui/src/rlm/turn.rs:6-62].

Sources: `crates/tui/src/rlm/turn.rs:1-92`, `crates/tui/src/repl/runtime.rs:1-138`

---

# Page: Website, Docs and Localization

# Website, Docs and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/tests/telemetry_kill_switch_dispatch.rs](crates/cli/tests/telemetry_kill_switch_dispatch.rs)
- [crates/telemetry/src/actor.rs](crates/telemetry/src/actor.rs)
- [crates/telemetry/src/buffer.rs](crates/telemetry/src/buffer.rs)
- [crates/telemetry/src/client.rs](crates/telemetry/src/client.rs)
- [crates/telemetry/src/decision.rs](crates/telemetry/src/decision.rs)
- [crates/telemetry/src/envelope.rs](crates/telemetry/src/envelope.rs)
- [crates/telemetry/src/event.rs](crates/telemetry/src/event.rs)
- [crates/telemetry/src/lib.rs](crates/telemetry/src/lib.rs)
- [crates/telemetry/src/notice.rs](crates/telemetry/src/notice.rs)
- [crates/telemetry/src/tests.rs](crates/telemetry/src/tests.rs)
- [crates/tui/src/codex_model_cache.rs](crates/tui/src/codex_model_cache.rs)
- [crates/tui/src/telemetry_notice.rs](crates/tui/src/telemetry_notice.rs)
- [crates/tui/tests/integration/telemetry_contract.rs](crates/tui/tests/integration/telemetry_contract.rs)
- [docs/LOCALIZATION.md](docs/LOCALIZATION.md)
- [docs/TELEMETRY.md](docs/TELEMETRY.md)
- [scripts/check-tui-locale-parity.py](scripts/check-tui-locale-parity.py)
- [web/app/[locale]/community/page.tsx](web/app/[locale]/community/page.tsx)
- [web/app/[locale]/contribute/page.tsx](web/app/[locale]/contribute/page.tsx)
- [web/app/[locale]/docs/layout.tsx](web/app/[locale]/docs/layout.tsx)
- [web/app/[locale]/feed/page.tsx](web/app/[locale]/feed/page.tsx)
- [web/app/[locale]/install/page.tsx](web/app/[locale]/install/page.tsx)
- [web/app/[locale]/layout.tsx](web/app/[locale]/layout.tsx)
- [web/app/[locale]/models/page.tsx](web/app/[locale]/models/page.tsx)
- [web/app/[locale]/page.tsx](web/app/[locale]/page.tsx)
- [web/app/[locale]/runtime/page.tsx](web/app/[locale]/runtime/page.tsx)
- [web/app/globals.css](web/app/globals.css)
- [web/app/not-found.tsx](web/app/not-found.tsx)
- [web/components/footer.tsx](web/components/footer.tsx)
- [web/components/nav.tsx](web/components/nav.tsx)
- [web/lib/locale-layout.test.ts](web/lib/locale-layout.test.ts)
- [web/lib/public-copy.test.ts](web/lib/public-copy.test.ts)
- [web/tailwind.config.ts](web/tailwind.config.ts)

</details>



## Purpose and Scope
This page serves as a high-level overview of Codewhale's external-facing surfaces, including the Next.js marketing and documentation site (`web/`), localization infrastructure spanning TUI locale packs and web dictionaries (`crates/localization/`, `web/lib/i18n/`), content contracts and drift checks, and the cross-platform pet companion app (`pet/`). 

As a parent wiki page, this document summarizes architectural concepts and routes to dedicated child pages for deep technical details.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Website User Request"] --> NL2["Localized Dictionaries"]
        NL3["Terminal TUI Text"] --> NL4["Locale JSON Packs"]
    end
    subgraph "Code Entity Space"
        NL2 --> CE1["web/app/[locale]/layout.tsx"]
        CE1 --> CE2["web/app/[locale]/page.tsx"]
        NL4 --> CE3["crates/localization/locales/en.json"]
        CE3 --> CE4["scripts/check-tui-locale-parity.py"]
    end
```
Sources: `web/app/[locale]/layout.tsx:1-130`, `web/app/[locale]/page.tsx:1-50`, `docs/LOCALIZATION.md:39-65`

---

## 10.1. Web App (`web/`)
The Next.js marketing and documentation site is located in `web/`. It uses App Router architecture with dynamic locale routing (`web/app/[locale]/`), custom variable fonts (`sansLatin` and `sansExt` defined in `web/app/[locale]/layout.tsx:22-54`), and a role-based CSS token system (`web/app/globals.css:1-31`, `web/tailwind.config.ts:1-90`). The app manages static edge caching, server-side data revalidation against runtime facts, and localized layouts for navigation, footers, and interactive terminal captures.

For details, see [Web App (web/)](#10.1).

Sources: `web/app/[locale]/layout.tsx:1-130`, `web/app/globals.css:1-31`, `web/tailwind.config.ts:1-90`

---

## 10.2. Public Surface Facts and Content Contracts
Codewhale maintains strict data and content contracts between core build artifacts and public web surfaces. Machine-readable facts (`facts.generated.ts`, `public-surface-facts.json`) feed schema definitions and release badges. Automated test suites (`web/lib/public-copy.test.ts:1-50`) verify public copy invariants, preventing unreleased managed-product terms from leaking into public marketing and enforcing documentation map parity.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PS1["Release Documentation & Facts"] --> PS2["Public Copy Verification"]
    end
    subgraph "Code Entity Space"
        PS2 --> CE5["web/lib/public-copy.test.ts"]
        CE5 --> CE6["web/app/[locale]/install/page.tsx"]
        CE5 --> CE7["web/components/footer.tsx"]
    end
```
Sources: `web/lib/public-copy.test.ts:1-50`, `web/app/[locale]/install/page.tsx:1-30`, `web/components/footer.tsx:1-80`

For details, see [Public Surface Facts and Content Contracts](#10.2).

Sources: `web/lib/public-copy.test.ts:1-50`, `web/app/[locale]/install/page.tsx:1-30`

---

## 10.3. Localization and Translations
Localization is partitioned across three primary surfaces: TUI locale JSON packs (`crates/localization/locales/`), web i18n dictionaries (`web/lib/i18n/dictionaries/`), and translated documentation (`docs/zh_hans/`). CI pipelines and parity scripts (`scripts/check-tui-locale-parity.py`) enforce exact raw key parity against English reference packs, while fallback mechanisms handle partial website localization states.

For details, see [Localization and Translations](#10.3).

Sources: `docs/LOCALIZATION.md:1-114`, `crates/tui/src/codex_model_cache.rs:1-45`

---

## 10.4. Pet Companion App (`pet/`)
The `pet/` directory houses the cross-platform companion application. It features a TypeScript core shared with the TUI's pet mode, native shell integrations for Android, iOS, and macOS, and structured recording tapes that mirror core agent activities.

For details, see [Pet Companion App](#10.4).

Sources: `web/app/[locale]/page.tsx:97-100`, `web/components/footer.tsx:34-38`

---

# Page: Web App (web/)

# Web App (web/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/web.yml](.github/workflows/web.yml)
- [extensions/vscode/package-lock.json](extensions/vscode/package-lock.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [telemetry-ingest/package-lock.json](telemetry-ingest/package-lock.json)
- [telemetry-ingest/package.json](telemetry-ingest/package.json)
- [web/.gitignore](web/.gitignore)
- [web/README.md](web/README.md)
- [web/app/[locale]/community/page.tsx](web/app/[locale]/community/page.tsx)
- [web/app/[locale]/contribute/page.tsx](web/app/[locale]/contribute/page.tsx)
- [web/app/[locale]/docs/layout.tsx](web/app/[locale]/docs/layout.tsx)
- [web/app/[locale]/feed/page.tsx](web/app/[locale]/feed/page.tsx)
- [web/app/[locale]/install/page.tsx](web/app/[locale]/install/page.tsx)
- [web/app/[locale]/layout.tsx](web/app/[locale]/layout.tsx)
- [web/app/[locale]/models/page.tsx](web/app/[locale]/models/page.tsx)
- [web/app/[locale]/page.tsx](web/app/[locale]/page.tsx)
- [web/app/[locale]/runtime/page.tsx](web/app/[locale]/runtime/page.tsx)
- [web/app/globals.css](web/app/globals.css)
- [web/app/not-found.tsx](web/app/not-found.tsx)
- [web/cloudflare.config.ts](web/cloudflare.config.ts)
- [web/components/footer.tsx](web/components/footer.tsx)
- [web/components/nav.tsx](web/components/nav.tsx)
- [web/eslint.config.mjs](web/eslint.config.mjs)
- [web/lib/deploy-preflight.test.ts](web/lib/deploy-preflight.test.ts)
- [web/lib/locale-layout.test.ts](web/lib/locale-layout.test.ts)
- [web/lib/public-copy.test.ts](web/lib/public-copy.test.ts)
- [web/next.config.ts](web/next.config.ts)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/scripts/check-cloudflare-deploy-env.mjs](web/scripts/check-cloudflare-deploy-env.mjs)
- [web/scripts/check-kv-id.mjs](web/scripts/check-kv-id.mjs)
- [web/scripts/opennext-config.mjs](web/scripts/opennext-config.mjs)
- [web/tailwind.config.ts](web/tailwind.config.ts)

</details>



This page documents the technical implementation, routing architecture, global styling, build scripts, and Cloudflare deployment pipeline for the Codewhale web application (`web/`), which powers the public community site and documentation portal (`codewhale.net`).

---

## 1. App Architecture and Routing

The web application is built using Next.js App Router (`next`), utilizing dynamic locale routing under `web/app/[locale]/` to serve multi-lingual documentation, community pages, and product landing pages.

Root layout initialization occurs in `web/app/[locale]/layout.tsx`, which validates locale parameters against supported application locales, configures variable fonts (`sansLatin` and `sansExt`), injects site-wide JSON-LD schema metadata, applies initial theme preference scripts, and wraps page children with the global navigation and footer components [web/app/[locale]/layout.tsx:75-129]().

```mermaid
graph TD
  Title["Route and Layout Architecture"]
  RootLayout["LocaleLayout (web/app/[locale]/layout.tsx)"] --> NavComp["Nav (web/components/nav.tsx)"]
  RootLayout --> MainContent["main#main-content"]
  RootLayout --> FooterComp["Footer (web/components/footer.tsx)"]
  MainContent --> HomeRoute["HomePage (web/app/[locale]/page.tsx)"]
  MainContent --> InstallRoute["InstallPage (web/app/[locale]/install/page.tsx)"]
  HomeRoute --> HeroInst["HeroInstall (web/components/hero-install.tsx)"]
  InstallRoute --> InstallBlock["InstallCodeBlock (web/components/install-code-block.tsx)"]
```
*Sources: `web/app/[locale]/layout.tsx`, `web/app/[locale]/page.tsx`, `web/app/[locale]/install/page.tsx`, `web/components/nav.tsx`, `web/components/footer.tsx`*

The home page (`HomePage`) handles Server-Side Revalidation (`revalidate = 300`) to fetch source runtime facts using `getFacts()`, integrating structured software application schema data and rendering dynamic release state indicators [web/app/[locale]/page.tsx:27-58](). Installation flows are handled by `InstallPage`, which resolves verified checked-in installation guides via `INSTALL_GUIDES` [web/app/[locale]/install/page.tsx:26-30]().

*Sources: `web/app/[locale]/page.tsx`, `web/app/[locale]/install/page.tsx`*

---

## 2. Components and Global Styles

Global styles are centralized in `web/app/globals.css`, which imports design tokens and per-surface partial stylesheets in a strict cascade order [web/app/globals.css:1-30](). The load-bearing CSS cascade prioritizes roles, base typography, component primitives, shell layout, and page-specific rules [web/app/globals.css:4-16]().

Key layout components include:
- `Nav`: Masthead component providing primary navigation links, theme toggling, locale switching, and mobile menu toggles [web/components/nav.tsx:18-68]().
- `Footer`: Site footer rendering product/project links, repository references, security/contact metadata, and copyright notices [web/components/footer.tsx:22-80]().

*Sources: `web/app/globals.css`, `web/components/nav.tsx`, `web/components/footer.tsx`*

---

## 3. Build and Deployment Pipeline

The project uses OpenNext (`@opennextjs/cloudflare`) along with Wrangler (`wrangler`) to bundle and deploy Next.js server-side renderings and static assets to Cloudflare Workers [web/package.json:18-34]().

```mermaid
graph TD
  Title["Cloudflare Deployment Pipeline"]
  GHAction["GitHub Actions Workflow (.github/workflows/web.yml)"] --> LintJob["lint & check (web/package.json)"]
  LintJob --> OpenNextBuild["build:opennext (web/package.json)"]
  OpenNextBuild --> CloudflareBuild["build:cloudflare (web/package.json)"]
  CloudflareBuild --> Deploy["deploy (web/package.json)"]
  Deploy --> CFWorkers["Cloudflare Workers Edge"]
```
*Sources: `web/package.json`, `.github/workflows/web.yml`*

Cloudflare deployment is restricted to manual dispatches (`workflow_dispatch`) on the `main` branch through `.github/workflows/web.yml` [._github/workflows/web.yml:112-128](). Before reaching production, code passes through the `lint` job which runs dependency security checks, Vitest unit tests, fact synchronization checks, and production TypeScript compilation (`npm run check`) [web/package.json:12-14](), [._github/workflows/web.yml:61-91]().

*Sources: `web/package.json`, `.github/workflows/web.yml`*

---

## 4. Package Scripts and Testing Infrastructure

Development and build scripts defined in `web/package.json` manage local preview environments, fact derivation, doc validation, and deployment preflights:

| Script Name | Command / Action | Purpose |
| :--- | :--- | :--- |
| `dev` | `node scripts/opennext-config.mjs && ... && next dev` [web/package.json:8]() | Initializes OpenNext config, derives facts/changelogs/installs, and starts Next.js dev server. |
| `build` | `next build` [web/package.json:10]() | Compiles the Next.js production build. |
| `check` | `npm run check:facts && ... && npm run build` [web/package.json:13]() | Comprehensive validation suite covering facts, latest releases, docs, design tokens, linting, and production build. |
| `test` | `node --test scripts/dependency-security.test.mjs && vitest run` [web/package.json:12]() | Executes security script assertions and Vitest test suites. |
| `build:cloudflare` | `npm run build:opennext && node .../cf-wrangler.js build` [web/package.json:26]() | Compiles OpenNext assets and builds the Cloudflare worker bundle. |
| `deploy` | `npm run build:cloudflare && ... && cf deploy --prebuilt` [web/package.json:29]() | Populates remote cache and deploys the prebuilt bundle to Cloudflare. |

*Sources: `web/package.json`*

Testing is enforced via Vitest test suites such as `web/lib/public-copy.test.ts`, which asserts public website copy contracts, documentation portal structure, and data source isolation between source candidates and published releases [web/lib/public-copy.test.ts:11-28]().

*Sources: `web/lib/public-copy.test.ts`*

---

# Page: Public Surface Facts and Content Contracts

# Public Surface Facts and Content Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cloud-facts/stable.json](docs/cloud-facts/stable.json)
- [docs/public-surface-facts.json](docs/public-surface-facts.json)
- [web/app/[locale]/constitution/page.tsx](web/app/[locale]/constitution/page.tsx)
- [web/app/[locale]/docs/constitution/page.tsx](web/app/[locale]/docs/constitution/page.tsx)
- [web/app/[locale]/docs/modes/page.tsx](web/app/[locale]/docs/modes/page.tsx)
- [web/app/[locale]/docs/page.tsx](web/app/[locale]/docs/page.tsx)
- [web/app/[locale]/docs/tools/page.tsx](web/app/[locale]/docs/tools/page.tsx)
- [web/app/[locale]/faq/page.tsx](web/app/[locale]/faq/page.tsx)
- [web/app/[locale]/roadmap/page.tsx](web/app/[locale]/roadmap/page.tsx)
- [web/app/api/facts/route.ts](web/app/api/facts/route.ts)
- [web/components/install-code-block.tsx](web/components/install-code-block.tsx)
- [web/data/latest-published-release.json](web/data/latest-published-release.json)
- [web/lib/check-facts.test.ts](web/lib/check-facts.test.ts)
- [web/lib/content/getting-started.ts](web/lib/content/getting-started.ts)
- [web/lib/content/vocabulary.test.ts](web/lib/content/vocabulary.test.ts)
- [web/lib/content/vocabulary.ts](web/lib/content/vocabulary.ts)
- [web/lib/docs-map.ts](web/lib/docs-map.ts)
- [web/lib/facts-drift.test.ts](web/lib/facts-drift.test.ts)
- [web/lib/facts-drift.ts](web/lib/facts-drift.ts)
- [web/lib/facts.generated.ts](web/lib/facts.generated.ts)
- [web/lib/facts.test.ts](web/lib/facts.test.ts)
- [web/lib/facts.ts](web/lib/facts.ts)
- [web/lib/fleet-public-surface.test.ts](web/lib/fleet-public-surface.test.ts)
- [web/lib/github.test.ts](web/lib/github.test.ts)
- [web/lib/github.ts](web/lib/github.ts)
- [web/lib/public-surface-contract.test.ts](web/lib/public-surface-contract.test.ts)
- [web/scripts/check-facts.mjs](web/scripts/check-facts.mjs)
- [web/scripts/derive-facts.mjs](web/scripts/derive-facts.mjs)
- [web/scripts/facts-lib.d.mts](web/scripts/facts-lib.d.mts)
- [web/scripts/facts-lib.mjs](web/scripts/facts-lib.mjs)

</details>



## Purpose and Scope

This page documents the public surface facts, auto-generated fact registries, content contracts, drift checks, documentation maps, and vocabulary validation systems for Codewhale. The mechanisms described here ensure that the marketing site, documentation hub, API references, and public contracts remain strictly synchronized with the underlying Rust codebase without manual drift.

---

## 1. Fact Derivation and Generation Pipeline

Codewhale maintains a single source of truth for repository facts (such as version strings, workspace crates, sandbox backends, provider catalogs, tool counts, and model metadata). Rather than hardcoding these statistics across web assets, a build-time script (`web/scripts/derive-facts.mjs`) reads the canonical source files and produces `web/lib/facts.generated.ts` [web/lib/facts.generated.ts:1-38] and `docs/public-surface-facts.json` [docs/public-surface-facts.json:1-35].

The shared derivation library (`web/scripts/facts-lib.mjs`) implements functions that inspect repository internals:
- `deriveVersion()` extracts the workspace version from `Cargo.toml`.
- `deriveCrates()` parses workspace crate directories from `Cargo.toml` [web/scripts/facts-lib.mjs:33-46].
- `deriveSandboxBackends()` extracts enforced sandbox constants from `crates/tui/src/sandbox/mod.rs` [web/scripts/facts-lib.mjs:48-59].
- `deriveProviders()` reads descriptors from `crates/config/assets/provider_descriptors.json` [web/scripts/facts-lib.mjs:62-66].
- `deriveToolCount()` counts `impl ToolSpec for` declarations across tool source files in `crates/tui/src/tools/` [web/scripts/facts-lib.mjs:90-100].

```mermaid
graph TD
    subgraph "Natural Language & Config Space"
    A["Cargo.toml Version"]
    B["Provider Descriptors JSON"]
    C["Sandbox Mod Source"]
    D["Tool Spec Implementations"]
    end

    subgraph "Code Entity Space"
    E["deriveVersion() web/scripts/facts-lib.mjs:33-38"]
    F["deriveProviders() web/scripts/facts-lib.mjs:63-66"]
    G["deriveSandboxBackends() web/scripts/facts-lib.mjs:48-59"]
    H["deriveToolCount() web/scripts/facts-lib.mjs:90-100"]
    I["FACTS web/lib/facts.generated.ts:40-38"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    E --> I
    F --> I
    G --> I
    H --> I
```

Sources: `web/lib/facts.generated.ts:1-38`, `web/scripts/facts-lib.mjs:27-111`, `docs/public-surface-facts.json:1-35`.

---

## 2. Public Surface Contracts and Drift Checks

To guarantee that published website claims never contradict source reality, the repository enforces rigorous contract testing (`web/lib/public-surface-contract.test.ts`) and runtime drift monitoring (`web/lib/facts-drift.ts`).

The contract test suite verifies:
- That `matrix.sourceCandidate.version` matches `FACTS.version` [web/lib/public-surface-contract.test.ts:140-142].
- That provider counts and sandbox backends align exactly between generated assets and the active codebase [web/lib/public-surface-contract.test.ts:143-145].
- That published release version numbers do not exceed the source candidate version [web/lib/public-surface-contract.test.ts:157-159].

Additionally, `web/lib/facts-drift.ts` provides a runtime synchronization agent that polls GitHub commits on a schedule, re-derives `RepoFacts` from raw source revisions, and updates KV snapshots if mechanical drift occurs [web/lib/facts-drift.ts:1-14].

```mermaid
graph TD
    subgraph "Verification Pipeline"
    J["deriveFactsFromRemote() web/lib/facts-drift.ts:182-190"]
    K["fetchSourceMarker() web/lib/facts-drift.ts:57-88"]
    L["public-surface-contract.test.ts web/lib/public-surface-contract.test.ts:139-176"]
    M["CURATED_KV facts:current web/lib/facts-drift.ts:27-32"]
    end

    K --> J
    J --> M
    L -->|Validates Schema & Counts| M
```

Sources: `web/lib/public-surface-contract.test.ts:1-101`, `web/lib/facts-drift.ts:1-33`.

---

## 3. Documentation Map and Terminology Contracts

The documentation registry (`web/lib/docs-map.ts`) defines the canonical mapping between user-facing documentation topics, repository markdown sources, and website routes. Every documentation topic specifies an immutable `id`, a URL `slug`, localized labels (`en`, `zh`), and its corresponding `repoSource` file [web/lib/docs-map.ts:14-31].

Topics are categorized into five core areas managed by the docs hub sidebar and breadcrumb navigation:
- `getting-started`: Installation, initial setup, auth, and model selection [web/lib/docs-map.ts:34-40].
- `core-concepts`: Modes, reviews, tracking, pet mode, subagents, and fleet workflows [web/lib/docs-map.ts:41-177].
- `extending`: MCP integration, skills, and plugins.
- `reference`: Tool surface, authorization, and configuration.
- `operations`: Troubleshooting and support.

Controlled vocabulary and terminology constraints are enforced across all documentation and UI copy to maintain consistent platform nomenclature (e.g., distinguishing between a *Fleet*, a *Workflow*, a *Lane*, and a *Runtime*).

```mermaid
graph TD
    subgraph "Documentation Registry"
    N["DOC_TOPICS web/lib/docs-map.ts:42-191"]
    O["DOC_CATEGORY_LABELS web/lib/docs-map.ts:34-40"]
    P["DocTopic struct web/lib/docs-map.ts:14-31"]
    end

    subgraph "Consumer Surfaces"
    Q["Docs Hub Sidebar web/app/[locale]/docs/page.tsx:16-26"]
    R["FAQ & Guides web/app/[locale]/faq/page.tsx:1-43"]
    end

    P --> N
    O --> Q
    N --> Q
    N --> R
```

Sources: `web/lib/docs-map.ts:1-41`, `web/app/[locale]/docs/page.tsx:1-26`.

---

# Page: Localization and Translations

# Localization and Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ar.md](README.ar.md)
- [README.ca.md](README.ca.md)
- [README.de.md](README.de.md)
- [README.fr.md](README.fr.md)
- [README.hi.md](README.hi.md)
- [README.it.md](README.it.md)
- [README.pl.md](README.pl.md)
- [crates/localization/locales/ca.json](crates/localization/locales/ca.json)
- [crates/localization/locales/de.json](crates/localization/locales/de.json)
- [crates/localization/locales/es-419.json](crates/localization/locales/es-419.json)
- [crates/localization/locales/fr.json](crates/localization/locales/fr.json)
- [crates/localization/locales/hi.json](crates/localization/locales/hi.json)
- [crates/localization/locales/id.json](crates/localization/locales/id.json)
- [crates/localization/locales/ja.json](crates/localization/locales/ja.json)
- [crates/localization/locales/ko.json](crates/localization/locales/ko.json)
- [crates/localization/locales/pt-BR.json](crates/localization/locales/pt-BR.json)
- [crates/localization/locales/ru.json](crates/localization/locales/ru.json)
- [crates/localization/locales/uk.json](crates/localization/locales/uk.json)
- [crates/localization/locales/vi.json](crates/localization/locales/vi.json)
- [crates/localization/locales/zh-Hans.json](crates/localization/locales/zh-Hans.json)
- [crates/localization/locales/zh-Hant.json](crates/localization/locales/zh-Hant.json)
- [crates/localization/src/lib.rs](crates/localization/src/lib.rs)
- [web/app/sitemap.ts](web/app/sitemap.ts)
- [web/components/mobile-menu.tsx](web/components/mobile-menu.tsx)
- [web/components/nav-links.tsx](web/components/nav-links.tsx)
- [web/components/thinking-trace.tsx](web/components/thinking-trace.tsx)
- [web/gt-catalog/en.json](web/gt-catalog/en.json)
- [web/gt-catalog/zh.json](web/gt-catalog/zh.json)
- [web/lib/docs-ia.test.ts](web/lib/docs-ia.test.ts)
- [web/lib/i18n/dictionaries.test.ts](web/lib/i18n/dictionaries.test.ts)
- [web/lib/i18n/dictionaries/en/docs-mcp.ts](web/lib/i18n/dictionaries/en/docs-mcp.ts)
- [web/lib/i18n/dictionaries/en/docs-subagents.ts](web/lib/i18n/dictionaries/en/docs-subagents.ts)
- [web/lib/i18n/dictionaries/en/docs-trust.ts](web/lib/i18n/dictionaries/en/docs-trust.ts)
- [web/lib/i18n/dictionaries/index.ts](web/lib/i18n/dictionaries/index.ts)
- [web/lib/i18n/dictionaries/types.ts](web/lib/i18n/dictionaries/types.ts)
- [web/lib/i18n/dictionaries/zh/docs-mcp.ts](web/lib/i18n/dictionaries/zh/docs-mcp.ts)
- [web/lib/i18n/dictionaries/zh/docs-subagents.ts](web/lib/i18n/dictionaries/zh/docs-subagents.ts)
- [web/lib/i18n/dictionaries/zh/docs-trust.ts](web/lib/i18n/dictionaries/zh/docs-trust.ts)
- [web/lib/i18n/iszh-ceiling.test.ts](web/lib/i18n/iszh-ceiling.test.ts)
- [web/lib/i18n/links.ts](web/lib/i18n/links.ts)
- [web/scripts/check-locales.mjs](web/scripts/check-locales.mjs)

</details>



## Purpose and Scope
This page details the localization (l10n) and internationalization (i18n) architecture across the Codewhale codebase. It covers the Rust localization crate (`crates/localization`), locale JSON dictionaries supporting multiple languages (such as `zh-Hans`, `es-419`, `de`, `fr`, `ja`), TUI locale parity validations, the Next.js web application i18n dictionary system (`web/lib/i18n/`), and translated documentation assets including regional README variants and Chinese Simplified (`zh_hans`) guides.

---

## 1. Rust Localization Architecture (`crates/localization`)

The `crates/localization` crate provides string resolution and localized text management for the terminal user interface (`crates/tui`) and CLI components (`crates/cli`). It reads static JSON locale dictionaries from the `locales/` directory and exposes helper functions to retrieve localized template strings or fallback values.

The core loading and lookup logic resides in `crates/localization/src/lib.rs`, which parses localization dictionaries at compile-time or runtime depending on feature flags, mapping keys like `"ShellWaitNoActive"` [crates/localization/locales/es-419.json:2]() or `"PetHabitatTitle"` [crates/localization/locales/zh-Hans.json:34]() to localized format strings containing interpolation tokens (e.g., `{jobs}`, `{new}`, `{limit}`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Locale Preference (e.g., zh-Hans, de, es-419)"]
        B["Localized UI Strings (TerminalDockStarting, PetModeOn)"]
    end

    subgraph "Code Entity Space"
        C["crates/localization/src/lib.rs"]
        D["crates/localization/locales/zh-Hans.json"]
        E["crates/localization/locales/de.json"]
        F["crates/localization/locales/es-419.json"]
    end

    A --> C
    C --> D
    C --> E
    C --> F
    D --> B
    E --> B
    F --> B

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging locale preferences to Rust localization data structures.*

Sources: `crates/localization/src/lib.rs:1-50` (), `crates/localization/locales/zh-Hans.json:1-40` ()

---

## 2. Locale JSON Dictionaries and Parity Checks

Codewhale maintains broad international support via standardized JSON dictionaries in `crates/localization/locales/`. The supported locales include:
- `zh-Hans` (Chinese Simplified) [crates/localization/locales/zh-Hans.json:1-10]()
- `es-419` (Latin American Spanish) [crates/localization/locales/es-419.json:1-10]()
- `pt-BR` (Brazilian Portuguese) [crates/localization/locales/pt-BR.json:1-10]()
- `de` (German) [crates/localization/locales/de.json:1-10]()
- `fr` (French) [crates/localization/locales/fr.json:1-10]()
- `ja` (Japanese) [crates/localization/locales/ja.json:1-10]()
- `ru` (Russian) [crates/localization/locales/ru.json:1-10]()
- `id` (Indonesian) [crates/localization/locales/id.json:1-10]()
- `hi` (Hindi) [crates/localization/locales/hi.json:1-10]()
- `uk` (Ukrainian) [crates/localization/locales/uk.json:1-10]()
- `vi` (Vietnamese) [crates/localization/locales/vi.json:1-10]()
- `ca` (Catalan) [crates/localization/locales/ca.json:1-10]()

Each dictionary implements parity against the canonical schema keys. For example, shell wait states, terminal controls, composer limits (`ComposerOversizedSubmitHeld`), and pet mode habitat hints (`PetHabitatHints`) must be defined across all locale files to prevent missing translation panics at runtime. Parity validation scripts (such as `web/scripts/check-locales.mjs` and dictionary test suites) verify key completeness across all targets.

```mermaid
graph TD
    subgraph "Natural Language Space"
        G["Missing Translation Report"]
        H["Locale Parity Validation"]
    end

    subgraph "Code Entity Space"
        I["web/scripts/check-locales.mjs"]
        J["web/lib/i18n/dictionaries.test.ts"]
        K["crates/localization/locales/"]
    end

    H --> I
    H --> J
    I --> K
    J --> K
    K --> G

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Locale validation pipeline matching translation dictionaries against test suites.*

Sources: `web/scripts/check-locales.mjs:1-50` (), `web/lib/i18n/dictionaries.test.ts:1-50` (), `crates/localization/locales/zh-Hans.json:1-150` ()

---

## 3. Web Internationalization (i18n) and Dictionaries

The Next.js web frontend (`web/`) implements its own i18n system for marketing pages, documentation, and web app components. 
- **Dictionary Types & Structure**: Defined in `web/lib/i18n/dictionaries/types.ts` and organized under `web/lib/i18n/dictionaries/`.
- **Domain-Specific Dictionaries**: Separate dictionary modules exist for features like MCP (`web/lib/i18n/dictionaries/en/docs-mcp.ts`, `web/lib/i18n/dictionaries/zh/docs-mcp.ts`), trust policies (`web/lib/i18n/dictionaries/en/docs-trust.ts`, `web/lib/i18n/dictionaries/zh/docs-trust.ts`), and subagents (`web/lib/i18n/dictionaries/en/docs-subagents.ts`, `web/lib/i18n/dictionaries/zh/docs-subagents.ts`).
- **Catalogs**: Translation catalogs are maintained under `web/gt-catalog/en.json` and `web/gt-catalog/zh.json`.
- **Validation**: Dictionary integrity and IA (Information Architecture) links are tested via unit tests such as `web/lib/i18n/dictionaries.test.ts` and `web/lib/docs-ia.test.ts`. Ceiling tests like `web/lib/i18n/iszh-ceiling.test.ts` govern translation boundary conditions.

Sources: `web/lib/i18n/dictionaries/types.ts:1-50` (), `web/lib/i18n/dictionaries.test.ts:1-40` (), `web/lib/docs-ia.test.ts:1-30` (), `web/gt-catalog/en.json:1-20` ()

---

## 4. Documentation Translations and Translated READMEs

Codewhale maintains localized documentation trees and multi-language README variants at the repository root to support global contributors and users.
- **Root README Variants**: Includes `README.de.md`, `README.hi.md`, `README.fr.md`, `README.ca.md`, `README.ar.md`, `README.it.md`, and `README.pl.md`.
- **Simplified Chinese Documentation**: Comprehensive `zh_hans` documentation files mirror the English documentation tree (e.g., under `web/lib/i18n/dictionaries/zh/`).
- **Sitemaps and Links**: Localization routing and sitemap generation are managed in `web/app/sitemap.ts` and `web/lib/i18n/links.ts`, ensuring locale-prefixed URLs (`/zh/...`, `/de/...`) map correctly to underlying component trees and navigation components (`web/components/nav-links.tsx`, `web/components/mobile-menu.tsx`).

Sources: `web/app/sitemap.ts:1-40` (), `web/lib/i18n/links.ts:1-30` (), `web/components/nav-links.tsx:1-25` ()

---

# Page: Pet Companion App

# Pet Companion App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/tui/ambient_life.rs](crates/tui/src/tui/ambient_life.rs)
- [crates/tui/src/tui/ambient_life/tests.rs](crates/tui/src/tui/ambient_life/tests.rs)
- [crates/tui/src/tui/ocean.rs](crates/tui/src/tui/ocean.rs)
- [crates/tui/src/tui/ocean/tests.rs](crates/tui/src/tui/ocean/tests.rs)
- [crates/tui/src/tui/pet_watch/full.rs](crates/tui/src/tui/pet_watch/full.rs)
- [crates/tui/src/tui/pet_watch/habitat.rs](crates/tui/src/tui/pet_watch/habitat.rs)
- [crates/tui/src/tui/pet_watch/live.rs](crates/tui/src/tui/pet_watch/live.rs)
- [crates/tui/src/tui/pet_watch/mod.rs](crates/tui/src/tui/pet_watch/mod.rs)
- [crates/tui/src/tui/pet_watch/owner.rs](crates/tui/src/tui/pet_watch/owner.rs)
- [crates/tui/src/tui/pet_watch/runtime.rs](crates/tui/src/tui/pet_watch/runtime.rs)
- [docs/releases/v0.9.2-media-plan.md](docs/releases/v0.9.2-media-plan.md)
- [pet/SHARED.md](pet/SHARED.md)
- [vendor/codewhale-ratatui/src/avatar_sprite.rs](vendor/codewhale-ratatui/src/avatar_sprite.rs)
- [vendor/codewhale-ratatui/src/color.rs](vendor/codewhale-ratatui/src/color.rs)
- [vendor/codewhale-ratatui/src/components/dot_whale.rs](vendor/codewhale-ratatui/src/components/dot_whale.rs)
- [vendor/codewhale-ratatui/src/components/mod.rs](vendor/codewhale-ratatui/src/components/mod.rs)
- [vendor/codewhale-ratatui/src/components/pet_mode.rs](vendor/codewhale-ratatui/src/components/pet_mode.rs)
- [vendor/codewhale-ratatui/src/components/whale_pet.rs](vendor/codewhale-ratatui/src/components/whale_pet.rs)
- [vendor/codewhale-ratatui/src/whale.rs](vendor/codewhale-ratatui/src/whale.rs)
- [vendor/codewhale-ratatui/src/whale_motion/pixels.rs](vendor/codewhale-ratatui/src/whale_motion/pixels.rs)
- [web/components/session-media.tsx](web/components/session-media.tsx)
- [web/components/status-badge.tsx](web/components/status-badge.tsx)
- [web/lib/media-manifest.test.ts](web/lib/media-manifest.test.ts)
- [web/lib/media-manifest.ts](web/lib/media-manifest.ts)

</details>



The Pet Companion App (`pet/`) provides a cross-platform whale companion and visual presence system for Codewhale. It bridges a TypeScript core with native UI shells (Android, iOS, macOS) while sharing the exact layout, motion schemas, and rendering tapes with the TUI pet mode (`crates/tui/src/tui/pet_watch/` and `vendor/codewhale-ratatui/src/components/pet_mode.rs`).

Sources: `crates/tui/src/tui/pet_watch/mod.rs`, `vendor/codewhale-ratatui/src/components/pet_mode.rs`

## 1. Architecture and Component Topology

The companion ecosystem is divided between the terminal TUI companion integration (`PetWatch`) and cross-platform companion runtime shells. The shared schema coordinates motion math, animation ticks, and protocol buffers between the agent engine and rendering views.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      A["User Command /pet on"] --> B["PetWatch Shell Host"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      B --> C["crates/tui/src/tui/pet_watch/mod.rs:PetWatch"]
      C --> D["crates/tui/src/tui/pet_watch/full.rs:render_main"]
      C --> E["crates/tui/src/tui/pet_watch/owner.rs:Service"]
      D --> F["vendor/codewhale-ratatui/src/components/pet_mode.rs:PetModeState"]
      E --> G["crates/tui/src/tui/pet_watch/live.rs:Scene"]
    end

    style NaturalLanguageSpace fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: `crates/tui/src/tui/pet_watch/mod.rs`, `vendor/codewhale-ratatui/src/components/pet_mode.rs`, `crates/tui/src/tui/pet_watch/owner.rs`

## 2. Companion Protocol and State Synchronization

The companion runs as a separate presentation-only daemon or worker thread governed by `crates/tui/src/tui/pet_watch/owner.rs`. It maintains a local store (`Store`) and an Axum HTTP control plane that communicates via connection files (`connection.json`) specifying port tokens and identity parameters [crates/tui/src/tui/pet_watch/owner.rs:34-67].

```mermaid
sequenceDiagram
    participant TUI as "PetWatch"
    participant Worker as "Worker (live.rs)"
    participant Owner as "Owner Service (owner.rs)"

    TUI->>Worker: "Command::Observe(text)"
    Worker->>Owner: "POST /v1/producer (Batch events)"
    Owner--opt Lease Check->>Owner: "Validate Bearer Token & Origin"
    Owner-->>Worker: "Receipt / Scene State"
    Worker-->>TUI: "Presentation (Raster / Cells)"
```
Sources: `crates/tui/src/tui/pet_watch/mod.rs`, `crates/tui/src/tui/pet_watch/live.rs`, `crates/tui/src/tui/pet_watch/owner.rs`

## 3. Rendering Layers and Theme Integration

When `/pet on` is enabled within the TUI, `PetModeState` coordinates the layout divisions (header, agent roster, output sub-view, and whale view area) using `PetModeAreas` [vendor/codewhale-ratatui/src/components/pet_mode.rs:23-30]. Ambient life and underwater themes coordinate via `crates/tui/src/tui/ocean.rs` and `crates/tui/src/tui/ambient_life.rs`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      H["Underwater Ambient Render"] --> I["Ocean Column & Life Presence"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      I --> J["crates/tui/src/tui/ocean.rs:OceanColumn"]
      I --> K["crates/tui/src/tui/ambient_life.rs:render_ambient_life"]
      J --> L["crates/tui/src/tui/ocean.rs:life_presence"]
      K --> M["crates/tui/src/tui/ambient_life/pet_widget.rs:PetWidget"]
    end

    style NaturalLanguageSpace fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: `crates/tui/src/tui/ocean.rs`, `crates/tui/src/tui/ambient_life.rs`, `crates/tui/src/tui/ambient_life/pet_widget.rs`

## 4. Key Functions and Structs

- `PetWatch`: Main struct in `crates/tui/src/tui/pet_watch/mod.rs` managing avatar choices, socket worker lifecycle, and background session observation [crates/tui/src/tui/pet_watch/mod.rs:56-92].
- `PetModeState`: Located in `vendor/codewhale-ratatui/src/components/pet_mode.rs`, handles stage cadence, subagent view states, input transitions, and layout areas [vendor/codewhale-ratatui/src/components/pet_mode.rs:90-103].
- `Service`: Axum server instance defined in `crates/tui/src/tui/pet_watch/owner.rs` that accepts actions, producer batches, and audio lease management without executing core engine logic [crates/tui/src/tui/pet_watch/owner.rs:156-160].
- `Sprite`: Bounded RGBA avatar tile painter in `vendor/codewhale-ratatui/src/avatar_sprite.rs` converting pixel data into terminal half-block characters [vendor/codewhale-ratatui/src/avatar_sprite.rs:18-24].

Sources: `crates/tui/src/tui/pet_watch/mod.rs`, `vendor/codewhale-ratatui/src/components/pet_mode.rs`, `crates/tui/src/tui/pet_watch/owner.rs`, `vendor/codewhale-ratatui/src/avatar_sprite.rs`

---

# Page: Development, CI and Release

# Development, CI and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.github/scripts/release-workflows.test.js](.github/scripts/release-workflows.test.js)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release-artifacts.yml](.github/workflows/release-artifacts.yml)
- [.github/workflows/release-candidate.yml](.github/workflows/release-candidate.yml)
- [.github/workflows/release-parity.yml](.github/workflows/release-parity.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [crates/tui/AGENTS.md](crates/tui/AGENTS.md)
- [scripts/dev-cargo.sh](scripts/dev-cargo.sh)
- [scripts/dev-test.sh](scripts/dev-test.sh)
- [scripts/release/crates.sh](scripts/release/crates.sh)
- [scripts/release/windows-terminal-clipboard.mjs](scripts/release/windows-terminal-clipboard.mjs)
- [scripts/release/windows-terminal-clipboard.ps1](scripts/release/windows-terminal-clipboard.ps1)
- [scripts/test-tui-hermetic.sh](scripts/test-tui-hermetic.sh)
- [scripts/test_ci_migration_wiring.py](scripts/test_ci_migration_wiring.py)
- [scripts/with-hermetic-test-home.sh](scripts/with-hermetic-test-home.sh)
- [scripts/with-hermetic-test-home.test.sh](scripts/with-hermetic-test-home.test.sh)
- [web/AGENTS.md](web/AGENTS.md)

</details>



This parent page provides a high-level overview of the development workflow, testing infrastructure, continuous integration (CI) gates, and release engineering practices for Codewhale. Codewhale is maintained with strict code-first rules, comprehensive testing tiers, automated quality gates, and a deterministic release pipeline.

For detailed breakdowns of specific sub-topics, consult the child pages linked throughout this document.

---

## 11.1. Contributing and Repo Conventions

Contributor workflows are governed by canonical guidance files (`AGENTS.md` and `CLAUDE.md`) which define behavior, coding standards, and decision hierarchies such as the "ponytail method" (favoring the minimal code that works and reusing existing code) [AGENTS.md:7-23] [CLAUDE.md:1-12]. Maintainers follow direct-main permissions where verified slices land directly on `main` via focused gates, while external contributions go through standard review loops [AGENTS.md:66-70]. Development helper scripts handle environment set up, Hermes test isolation, and test execution [crates/tui/AGENTS.md:45-50].

For details, see [Contributing and Repo Conventions](#11.1).

Sources: `AGENTS.md:1-123` [], `CLAUDE.md:1-12` [], `crates/tui/AGENTS.md:1-58` []

---

## 11.2. Testing Infrastructure

Codewhale utilizes `cargo-nextest` configured via [.config/nextest.toml]() to execute test suites in isolated processes with strict timeout boundaries and test-group serialization [.|.config/nextest.toml:1-53]. Testing harnesses include cucumber PTY integration tests, golden snapshots, and portable session test crates that validate behavior across multiple platforms without leaking process-global state [.|.config/nextest.toml:4-8].

For details, see [Testing Infrastructure](#11.2).

Sources: [.config/nextest.toml:1-121] []

---

## 11.3. CI Pipelines and Budget Gates

Continuous integration is managed via GitHub Actions workflows [.[github/workflows/ci.yml:1-47]()]. Change-detection classifiers optimize build jobs by running heavy test paths selectively based on modified file paths [.[github/workflows/ci.yml:48-159]()]. CI gates enforce ratchet budgets, checking dead code counts, blocking calls, and runtime contracts using automated test scripts like `scripts/release-workflows.test.js` [.[github/scripts/release-workflows.test.js:1-72]()].

For details, see [CI Pipelines and Budget Gates](#11.3).

Sources: [.github/workflows/ci.yml:1-159] [], [.github/scripts/release-workflows.test.js:1-146] []

---

## 11.4. Release and Packaging

Releasing a new version of Codewhale requires traversing validation, parity checks, artifact building, and publishing pipelines [.[github/workflows/release.yml:1-149]()]. Version consistency is programmatically checked across workspace `Cargo.toml` files, `npm` packages, and extension descriptors [.[github/workflows/release.yml:84-111]()]. Crates are published in strict dependency order defined by `scripts/release/crates.sh` [scripts/release/crates.sh:1-44], followed by the generation of precompiled binaries, container images, and packaging manifests.

For details, see [Release and Packaging](#11.4).

Sources: [.github/workflows/release.yml:1-181] [], [.github/workflows/release-artifacts.yml:1-167] [], [.github/workflows/release-candidate.yml:1-140] [], `scripts/release/crates.sh:1-44` []

---

## Developer and CI Workflow Architecture

The following diagram bridges natural language specifications to the underlying code entities, scripts, and configuration files that execute local development and CI validation gates.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Developer Contribution"] --> B["Repo Guidance"]
        B --> C["Local Test Run"]
        C --> D["CI Push / PR"]
    end

    subgraph "CodeEntitySpace"
        B --> E["AGENTS.md"]
        B --> F["CLAUDE.md"]
        C --> G["scripts/dev-test.sh"]
        C --> H[".config/nextest.toml"]
        D --> I[".github/workflows/ci.yml"]
        I --> J["scripts/release-workflows.test.js"]
    end
```
Sources: `AGENTS.md:1-123` [], `CLAUDE.md:1-12` [], `[scripts/dev-test.sh]()` [], `[.config/nextest.toml:1-120]()` [], `[.github/workflows/ci.yml:1-47]()` [], `[.github/scripts/release-workflows.test.js:1-72]()` []

---

## Release Engineering Pipeline

The release pipeline coordinates candidate validation, parity testing, and sequential crate publishing.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Release Tag Push"] --> B["Candidate Validation"]
        B --> C["Workspace Parity Check"]
        C --> D["Artifact Compilation"]
        D --> E["Crate Publish Order"]
    end

    subgraph "CodeEntitySpace"
        A --> F[".github/workflows/release.yml"]
        B --> G[".github/workflows/release-candidate.yml"]
        C --> H[".github/workflows/release-parity.yml"]
        D --> I[".github/workflows/release-artifacts.yml"]
        E --> J["scripts/release/crates.sh"]
    end
```
Sources: `[.github/workflows/release.yml:1-181]()` [], `[.github/workflows/release-candidate.yml:1-139]()` [], `[.github/workflows/release-parity.yml:1-30]()` [], `[.github/workflows/release-artifacts.yml:1-50]()` [], `scripts/release/crates.sh:1-44` []

---

# Page: Contributing and Repo Conventions

# Contributing and Repo Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/AUTHOR_MAP](.github/AUTHOR_MAP)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/agent-task-labels.yml](.github/workflows/agent-task-labels.yml)
- [.github/workflows/approve-contributor.yml](.github/workflows/approve-contributor.yml)
- [.github/workflows/auto-close-harvested.yml](.github/workflows/auto-close-harvested.yml)
- [.github/workflows/auto-tag.yml](.github/workflows/auto-tag.yml)
- [.github/workflows/cargo-deny.yml](.github/workflows/cargo-deny.yml)
- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/issue-gate.yml](.github/workflows/issue-gate.yml)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/pr-issue-link.yml](.github/workflows/pr-issue-link.yml)
- [.github/workflows/spam-lockdown.yml](.github/workflows/spam-lockdown.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [crates/tui/AGENTS.md](crates/tui/AGENTS.md)
- [docs/BUILD_PERFORMANCE.md](docs/BUILD_PERFORMANCE.md)
- [docs/CONTRIBUTORS.md](docs/CONTRIBUTORS.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/ISSUE_TRIAGE.md](docs/ISSUE_TRIAGE.md)
- [docs/README.md](docs/README.md)
- [docs/assets/contributors.png](docs/assets/contributors.png)
- [docs/contributors.json](docs/contributors.json)
- [docs/releases/v0.10.2-readiness-checkpoint.md](docs/releases/v0.10.2-readiness-checkpoint.md)
- [docs/zh_hans/README.md](docs/zh_hans/README.md)
- [docs/zh_hans/WINDOWS_BEGINNER.md](docs/zh_hans/WINDOWS_BEGINNER.md)
- [scripts/build-lock.py](scripts/build-lock.py)
- [scripts/catalog/models_dev_seed.lock.json](scripts/catalog/models_dev_seed.lock.json)
- [scripts/catalog/models_dev_seed.toml](scripts/catalog/models_dev_seed.toml)
- [scripts/catalog_models_dev.py](scripts/catalog_models_dev.py)
- [scripts/catalog_models_dev_test.py](scripts/catalog_models_dev_test.py)
- [scripts/contributor-wall.py](scripts/contributor-wall.py)
- [scripts/dev-cache.sh](scripts/dev-cache.sh)
- [scripts/dev-cache.test.sh](scripts/dev-cache.test.sh)
- [scripts/dev-cargo.sh](scripts/dev-cargo.sh)
- [scripts/dev-test.sh](scripts/dev-test.sh)
- [scripts/release/crates.sh](scripts/release/crates.sh)
- [scripts/test-tui-hermetic.sh](scripts/test-tui-hermetic.sh)
- [scripts/with-hermetic-test-home.sh](scripts/with-hermetic-test-home.sh)
- [scripts/with-hermetic-test-home.test.sh](scripts/with-hermetic-test-home.test.sh)
- [web/AGENTS.md](web/AGENTS.md)
- [web/lib/release-credits.ts](web/lib/release-credits.ts)

</details>



## Purpose and Scope

This page documents the engineering workflows, repository rules, build configurations, hermetic test environments, and contribution credit systems established in the Codewhale repository. It codifies the behavioral guardrails defined in `AGENTS.md` and `CLAUDE.md`, details the developer scripts and build isolation parameters, and outlines the contributor wall and credit pipeline.

Sources: [`AGENTS.md:1-6`](), [`CLAUDE.md:1-8`]()

---

## Agent Guidance and Core Repo Rules

Codewhale development is governed by strict structural rules and architectural philosophies. The primary directive is the **Ponytail Method**, adapted from `dietrichgebert/ponytail`, which defines a strict decision ladder that must be executed prior to writing any new code:

1. **Does this need to exist?** -> Skip it.
2. **Already in this codebase?** -> Reuse it.
3. **Stdlib does it?** -> Use it.
4. **Native platform feature?** -> Use it.
5. **Installed dependency?** -> Use it.
6. **One line?** -> One line.
7. **Only then:** the minimum that works.

```mermaid
graph TD
    A["ProblemStatement"] --> B{"1. Does it need to exist?"}
    B -- Yes --> C{"2. Already in codebase?"}
    C -- Yes --> D["ReuseExistingSymbol"]
    C -- No --> E{"3. Stdlib does it?"}
    E -- Yes --> F["UseStdlib"]
    E -- No --> G{"4-6. Native/Dep/OneLine?"}
    G -- Yes --> H["MinimalImplementation"]
    G -- No --> I["FullImplementation"]
    B -- No --> J["SkipImplementation"]

    style A fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: The Ponytail Method decision ladder mapped to code reuse structures.*

Sources: [`AGENTS.md:7-27`]()

### Codebase Integrity Guardrails

Beyond architectural minimalism, maintainers and automated agents must adhere to the following working rules:
* **Grep Before Adding Abstractions**: Before adding modules named `model_*`, `*_config`, or `provider_*`, developers must grep for existing modules and extend them [AGENTS.md:44-51]().
* **Direct-Main Workflow for Maintainers**: To minimize redundant CI overhead, maintainers do not open PR branches; verified feature slices land directly on `main` via local rebase and push [AGENTS.md:66-70]().
* **Model-Visible Logging**: Any data reaching an LLM request must be reconstructable from session logs via explicit session events [AGENTS.md:81-84]().
* **Fail Loud Configuration**: Misconfigurations must fail loudly at load time rather than silently skipping missing references [AGENTS.md:85-87]().
* **Registry Co-location**: Any new user feature, command, or feature-flag must add or update its corresponding row in `docs/features.toml` within the same change, validated by `cargo test -p codewhale-tui --test feature_registry` [AGENTS.md:100-103]().

Sources: [`AGENTS.md:44-106`]()

---

## Development Scripts and Workspace Isolation

To prevent cargo lock contention and target directory bloat across multiple worktrees, Codewhale provides specialized development scripts (`scripts/dev-cargo.sh` and `scripts/dev-test.sh`). These scripts compute a workspace path hash and isolate Cargo's target build directory under `${CODEWHALE_CACHE_ROOT:-${XDG_CACHE_HOME:-$HOME/.cache}/codewhale}`.

```mermaid
graph TD
    A["UserInvokesDevScript"] --> B["scripts/dev-cargo.sh"]
    B --> C["ComputeWorkspaceHash"]
    C --> D["ResolveCacheRoot"]
    D --> E["AssignCustomCargoTargetDir"]
    E --> F["InvokeCargoWithLockProtection"]

    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Build script isolation pipeline for managing parallel worktrees via hash directories.*

Sources: [`CONTRIBUTING.md:110-164`]()

The fast local loop prioritizes type-checking and granular test execution over full workspace compilation:
* **Type-Check**: `scripts/dev-cargo.sh check -p codewhale-tui` [CONTRIBUTING.md:118-119]()
* **Targeted Test**: `scripts/dev-test.sh tui fleet_setup` [CONTRIBUTING.md:120-122]()
* **Nextest Execution**: `scripts/dev-test.sh tui` or `cargo nextest run --workspace --all-features --locked` [CONTRIBUTING.md:125-131]()

Sources: [`CONTRIBUTING.md:110-164`](), [`crates/tui/AGENTS.md:28-58`]()

---

## Hermetic Testing Infrastructure

Integration and PTY-dependent suites execute within controlled environments using hermetic initialization helpers. The test harnesses leverage scripts like `scripts/with-hermetic-test-home.sh` and `scripts/test-tui-hermetic.sh` to override home directory pointers, configuration paths, and secret stores, ensuring test isolation from user-level configs.

Sources: [`scripts/with-hermetic-test-home.sh`]() (see file reference), [`scripts/test-tui-hermetic.sh`]() (see file reference)

---

## Build Performance and Compiler Optimization

`crates/tui` constitutes the critical path of the workspace build, comprising ~746k lines of Rust (609k non-test code, 137k inline tests across 488 `#[cfg(test)]` modules) [docs/BUILD_PERFORMANCE.md:30-36](). 

### Build Optimizations and Allocators
* **Debug Profile**: `[profile.dev] debug = "line-tables-only"` is enforced to accelerate linking speeds [docs/BUILD_PERFORMANCE.md:52-53]().
* **Global Allocator**: `mimalloc` is the default global allocator. The off-by-default `rusty-alloc` cargo feature swaps it for the pure-Rust `rusty_alloc` implementation to remove C build toolchain dependencies [docs/BUILD_PERFORMANCE.md:38-51]().
* **Nextest Serialization**: PTY test suites and binary integration tests are serialized via `.config/nextest.toml` to prevent race conditions during full workspace execution [CONTRIBUTING.md:136-140]().

Sources: [`docs/BUILD_PERFORMANCE.md:1-56`]()

---

## Contributor Wall, Credit Mapping and Triage Workflows

Codewhale maintains a rigorous contributor credit system. The canonical contributor record resides in `docs/CONTRIBUTORS.md`, backed by `.github/AUTHOR_MAP`, which links commit author aliases and raw emails to numeric GitHub noreply identifiers [docs/CONTRIBUTORS.md:1-20](), [`.github/AUTHOR_MAP:1-12`]()].

```mermaid
graph TD
    A[".github/AUTHOR_MAP"] -->|MapsAliases| B["docs/CONTRIBUTORS.md"]
    B -->|SynchronizesWith| C["web/lib/release-credits.ts"]
    C --> D["RELEASE_CONTRIBUTORS"]
    C --> E["UNRELEASED_CONTRIBUTORS"]
    C --> F["RELEASE_HELPERS"]
    G[".github/APPROVED_CONTRIBUTORS"] -->|ControlsFrontDoor| H["AutomatedContributionGate"]

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Diagram 3: Contributor credit synchronization pipeline and automated gate allowlists.*

### Credit Data Structures and Automation
* **Website Snapshot**: `web/lib/release-credits.ts` maintains exported arrays (`RELEASE_CONTRIBUTORS`, `UNRELEASED_CONTRIBUTORS`, `RELEASE_HELPERS`) that mirror release milestones and are kept in synchronization during release cuts [web/lib/release-credits.ts:1-49]().
* **Contribution Gate Allowlists**: `.github/APPROVED_CONTRIBUTORS` specifies external contributors permitted through automated contribution validation gates [`.github/APPROVED_CONTRIBUTORS:1-10`]()].

Sources: [`docs/CONTRIBUTORS.md:1-20`](), [`web/lib/release-credits.ts:1-50`](), [`.github/AUTHOR_MAP:1-12`](), [`.github/APPROVED_CONTRIBUTORS:1-15`]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/runtime/src/session_tree.rs](crates/runtime/src/session_tree.rs)
- [crates/tui/src/commands/extension_host_tests.rs](crates/tui/src/commands/extension_host_tests.rs)
- [crates/tui/src/config/home.rs](crates/tui/src/config/home.rs)
- [crates/tui/src/config/paths.rs](crates/tui/src/config/paths.rs)
- [crates/tui/src/core/engine/tests/extension_prompts.rs](crates/tui/src/core/engine/tests/extension_prompts.rs)
- [crates/tui/src/extension_host/command.rs](crates/tui/src/extension_host/command.rs)
- [crates/tui/src/extension_host/core_call_tests.rs](crates/tui/src/extension_host/core_call_tests.rs)
- [crates/tui/src/local_ollama.rs](crates/tui/src/local_ollama.rs)
- [crates/tui/src/runtime_api/thread_history.rs](crates/tui/src/runtime_api/thread_history.rs)
- [crates/tui/src/session_export.rs](crates/tui/src/session_export.rs)
- [crates/tui/src/test_support.rs](crates/tui/src/test_support.rs)
- [crates/tui/src/tools/revert_turn.rs](crates/tui/src/tools/revert_turn.rs)
- [crates/tui/src/tui/spinner.rs](crates/tui/src/tui/spinner.rs)
- [crates/tui/src/tui/ui/terminal.rs](crates/tui/src/tui/ui/terminal.rs)
- [crates/tui/src/tui/widgets/workbar.rs](crates/tui/src/tui/widgets/workbar.rs)
- [crates/tui/tests/cucumber/active_composer_pointer_pty.rs](crates/tui/tests/cucumber/active_composer_pointer_pty.rs)
- [crates/tui/tests/cucumber/launch_card_pty.rs](crates/tui/tests/cucumber/launch_card_pty.rs)
- [crates/tui/tests/cucumber/main.rs](crates/tui/tests/cucumber/main.rs)
- [crates/tui/tests/cucumber/plugin_e2e_acceptance.rs](crates/tui/tests/cucumber/plugin_e2e_acceptance.rs)
- [crates/tui/tests/cucumber/screen_mode_inline_pty.rs](crates/tui/tests/cucumber/screen_mode_inline_pty.rs)
- [crates/tui/tests/support/qa_harness/README.md](crates/tui/tests/support/qa_harness/README.md)
- [crates/tui/tests/support/qa_harness/frame.rs](crates/tui/tests/support/qa_harness/frame.rs)
- [crates/tui/tests/support/qa_harness/harness.rs](crates/tui/tests/support/qa_harness/harness.rs)
- [crates/tui/tests/support/qa_harness/keys.rs](crates/tui/tests/support/qa_harness/keys.rs)
- [crates/tui/tests/support/qa_harness/mod.rs](crates/tui/tests/support/qa_harness/mod.rs)
- [crates/tui/tests/support/qa_harness/pty.rs](crates/tui/tests/support/qa_harness/pty.rs)
- [vendor/codewhale-ratatui/src/components/native_chrome.rs](vendor/codewhale-ratatui/src/components/native_chrome.rs)

</details>



## Purpose and Scope

Codewhale features a multi-tiered testing architecture designed to guarantee correctness across non-interactive CLI operations, complex stateful terminal UIs (TUI), sandboxed sub-processes, and LLM communication layers. This page documents the core test runner configurations, the Pseudo-Terminal (PTY) Quality Assurance harness, Cucumber behavioral acceptance suites, golden frame snapshots, and hermetic state isolation crates.

Sources: `crates/tui/tests/support/qa_harness/harness.rs:1-7`, `crates/tui/src/test_support.rs:1-11`

---

## 1. Test Runner Configuration and Isolation

Codewhale uses `cargo-nextest` as its primary test runner for parallelized execution across the workspace crates. Because many tests manipulate global environment variables (`HOME`, `PATH`, API keys) and physical filesystem paths, the testing infrastructure implements strict process-level locks and environment guards.

The test support infrastructure provides environment sealing through `SealedHome`, which pins environment variables such as `HOME`, `USERPROFILE`, `CODEWHALE_HOME`, and blocks ambient overrides unless explicitly requested (`crates/tui/src/test_support.rs:95-138`). Path resolvers verify that unsealed tests remain strictly inside isolated temporary roots (`crates/tui/src/test_support.rs:144-167`).

```mermaid
graph TD
    A["Test Runner (nextest)"] --> B["Test Binary Execution"]
    B --> C["SealedHome Guard"]
    C --> D["Process Environment Lock"]
    D --> E["Isolated Test State Root"]
    E --> F["Path Resolver Fences"]

    subgraph "Code Entity Space"
    C -->|implemented by| G["SealedHome @ crates/tui/src/test_support.rs"]
    D -->|enforced by| H["lock_test_env @ crates/tui/src/test_support.rs"]
    E -->|resolved by| I["unsealed_test_state_root @ crates/tui/src/test_support.rs"]
    end
```

Sources: `crates/tui/src/test_support.rs:83-167`, `crates/tui/src/config/paths.rs:25-60`

---

## 2. QA Harness and PTY Session Management

End-to-end testing of the TUI binary relies on a custom QA harness built on top of `portable-pty` and `rio-vt`. This infrastructure spawns the actual compiled Codewhale binary inside a real Pseudo-Terminal, pumps its output on a dedicated background thread, and parses incoming bytes into a structured virtual terminal frame matrix.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Test Scenario Driver"] --> NL2["PTY Session Manager"]
        NL2 --> NL3["Virtual Terminal Frame Buffer"]
    end

    subgraph "Code Entity Space"
        CE1["Harness @ crates/tui/tests/support/qa_harness/harness.rs"] --> CE2["PtySession @ crates/tui/tests/support/qa_harness/pty.rs"]
        CE2 --> CE3["Frame @ crates/tui/tests/support/qa_harness/frame.rs"]
        CE3 --> CE4["Crosswords @ rio-vt"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
```

### Key Components

* **`Harness`**: Manages the lifecycle of a test execution, providing builder options (`HarnessBuilder`), input injection (`Harness::send`, `Harness::paste`), resizing, and condition-waiting (`Harness::wait_for`) (`crates/tui/tests/support/qa_harness/harness.rs:34-111`).
* **`PtySession`**: Wraps `portable-pty` to spawn child processes, handle non-blocking streams, and maintain an audit trail of raw escape sequences via a background reader thread (`crates/tui/tests/support/qa_harness/pty.rs:19-36`, `crates/tui/tests/support/qa_harness/pty.rs:137-156`).
* **`Frame`**: Embeds `rio-vt`'s `Crosswords` grid engine to render the terminal state in-memory, permitting exact string assertions, row inspections, text coordinate lookups (`Frame::find_text`), and cell color extractions (`Frame::colors_at`) (`crates/tui/tests/support/qa_harness/frame.rs:27-55`, `crates/tui/tests/support/qa_harness/frame.rs:101-168`).

Sources: `crates/tui/tests/support/qa_harness/harness.rs:34-183`, `crates/tui/tests/support/qa_harness/pty.rs:19-168`, `crates/tui/tests/support/qa_harness/frame.rs:27-194`

---

## 3. Cucumber Integration and Acceptance Tests

Behavior-driven development (BDD) specs are implemented using the `cucumber` crate, combining Gherkin feature files with real-binary acceptance scenarios.

```mermaid
graph TD
    A[".feature Gherkin Specifications"] --> B["Cucumber World Setup"]
    B --> C["Step Definitions (Given / When / Then)"]
    C --> D["Binary Execution / PTY Harness"]
    D --> E["Assertion & Verification"]

    subgraph "Code Entity Space"
    B -->|defined in| F["PluginE2EWorld @ crates/tui/tests/cucumber/plugin_e2e_acceptance.rs"]
    C -->|implemented in| G["plugin_e2e_acceptance.rs & launch_card_pty.rs"]
    D -->|invokes| H["HarnessBuilder @ crates/tui/tests/support/qa_harness/harness.rs"]
    end
```

### Major Acceptance Suites

* **Plugin Acceptance (`plugin_e2e_acceptance.rs`)**: Verifies plugin frontmatter scanning, permission levels (`suggest` vs `required`), handling of hidden files, and bundle compatibility boundaries (`crates/tui/tests/cucumber/plugin_e2e_acceptance.rs:1-136`).
* **Active Composer & Pointer Interaction (`active_composer_pointer_pty.rs`)**: Tests SGR mouse down/up sequences against painted interactive elements like the submit button `[↵]` across various terminal dimensions (`crates/tui/tests/support/qa_harness/harness.rs:1-12`, `crates/tui/tests/cucumber/active_composer_pointer_pty.rs:48-160`).
* **Screen Mode Inlining (`screen_mode_inline_pty.rs`)**: Validates terminal control sequences for alternate screen mode transitions (`/fullscreen` vs `/inline`) by inspecting terminal control streams directly (`crates/tui/tests/cucumber/screen_mode_inline_pty.rs:1-12`, `crates/tui/tests/cucumber/screen_mode_inline_pty.rs:113-157`).

Sources: `crates/tui/tests/cucumber/plugin_e2e_acceptance.rs:1-150`, `crates/tui/tests/cucumber/active_composer_pointer_pty.rs:48-160`, `crates/tui/tests/cucumber/screen_mode_inline_pty.rs:113-157`

---

## 4. Golden Snapshots and Visual Regression Testing

To prevent visual regressions without relying on brittle pixel-based image comparisons, Codewhale uses structured cell-level grid captures.

```mermaid
graph TD
    A["TUI Render Pass"] --> B["rio-vt Crosswords Engine"]
    B --> C["Frame Cell Serialization"]
    C --> D["JSON / Text Golden Snapshot Comparison"]
```

The `Frame::capture_cells()` method serializes terminal coordinates, character contents, wide character tags, SGR foreground/background colors, and attribute flags into a structured JSON representation (`crates/tui/tests/support/qa_harness/frame.rs:188-194`). This allows test suites to assert precise layout structures, truncation boundaries, and theme inheritance across resizing events.

Sources: `crates/tui/tests/support/qa_harness/frame.rs:160-194`, `crates/tui/tests/cucumber/launch_card_pty.rs:21-101`

---

## 5. Portable Config, Home Sealing, and State Isolation

Because Codewhale tests run concurrently and often execute sandboxed container runtimes (such as Bubblewrap `bwrap` on Linux), filesystem isolation is critical to avoid permission denied errors and cross-test contamination.

* **Sandbox-Visible Fixtures (`sandbox_visible_tempdir`)**: When running Linux container sandbox tests, `/tmp` is frequently shadowed by a fresh tmpfs mount. The test infrastructure creates fixture workspaces inside Cargo's own `OUT_DIR` target hierarchy to ensure path visibility inside sandboxed processes (`crates/tui/src/test_support.rs:12-64`).
* **Config Path Resolution**: Configuration and session managers implement test-specific overrides that isolate state paths unless a guarded environment flag is explicitly unlocked (`crates/tui/src/config/paths.rs:21-60`, `crates/tui/src/config/paths.rs:73-86`).

Sources: `crates/tui/src/test_support.rs:12-81`, `crates/tui/src/config/paths.rs:21-86`

---

# Page: CI Pipelines and Budget Gates

# CI Pipelines and Budget Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.github/scripts/release-workflows.test.js](.github/scripts/release-workflows.test.js)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codewhale-review.yml](.github/workflows/codewhale-review.yml)
- [.github/workflows/marketplace-sync.yml](.github/workflows/marketplace-sync.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/pet.yml](.github/workflows/pet.yml)
- [.github/workflows/release-artifacts.yml](.github/workflows/release-artifacts.yml)
- [.github/workflows/release-candidate.yml](.github/workflows/release-candidate.yml)
- [.github/workflows/release-parity.yml](.github/workflows/release-parity.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security-audit.yml](.github/workflows/security-audit.yml)
- [.github/workflows/telemetry-ingest.yml](.github/workflows/telemetry-ingest.yml)
- [action.yml](action.yml)
- [crates/tui/src/commands/groups/core/hooks.rs](crates/tui/src/commands/groups/core/hooks.rs)
- [crates/tui/src/hooks.rs](crates/tui/src/hooks.rs)
- [crates/tui/src/hooks/config.rs](crates/tui/src/hooks/config.rs)
- [crates/tui/src/hooks/executor.rs](crates/tui/src/hooks/executor.rs)
- [docs/GITHUB_ACTION.md](docs/GITHUB_ACTION.md)
- [docs/GITHUB_APP.md](docs/GITHUB_APP.md)
- [docs/HOOKS.md](docs/HOOKS.md)
- [docs/SKILLS.md](docs/SKILLS.md)
- [docs/zh_hans/HOOKS.md](docs/zh_hans/HOOKS.md)
- [docs/zh_hans/SKILLS.md](docs/zh_hans/SKILLS.md)
- [scripts/dead-code-budget.json](scripts/dead-code-budget.json)
- [scripts/github-action/review.mjs](scripts/github-action/review.mjs)
- [scripts/github-action/review.test.mjs](scripts/github-action/review.test.mjs)
- [scripts/release/windows-terminal-clipboard.mjs](scripts/release/windows-terminal-clipboard.mjs)
- [scripts/release/windows-terminal-clipboard.ps1](scripts/release/windows-terminal-clipboard.ps1)
- [scripts/runtime-contract-budget.json](scripts/runtime-contract-budget.json)
- [scripts/test_ci_migration_wiring.py](scripts/test_ci_migration_wiring.py)

</details>



## Purpose and Scope
This page details the Continuous Integration (CI) pipelines, GitHub Actions workflows, review actions, and ratchet budget gates implemented in the Codewhale repository. These systems enforce strict quality, concurrency, performance limits, and artifact integrity across Rust crates, Node wrappers, and UI surfaces.

---

## 1. GitHub Actions Workflows and CI Architecture

The primary CI pipeline is defined in `.github/workflows/ci.yml`, orchestrating change detection, concurrency rules, test execution, and packaging smoke tests [.github/workflows/ci.yml:1-47](). 

### Concurrency and Event Trust
To prevent test bankruptcy and ensure commit status finalization, the concurrency group distinguishes between pull requests and direct pushes to `main` or `master`. Pull requests share a single group (`ci-pr-<number>`) allowing new pushes to cancel superseded heads, whereas pushes and dispatches are keyed by exact commit SHA (`ci-<workflow>-<sha>`) with `cancel-in-progress: false` [.github/workflows/ci.yml:27-36]().

The `changes` job evaluates event trust to guard self-hosted macOS runners. Fork pull requests are classified as `trusted=false`, restricting execution to hosted GitHub runners [.github/workflows/ci.yml:59-76]().

### Test Infrastructure and Stack Size
Test threads share a process and async frames run deep; the default 2 MiB stack can overflow under load in runtime API tests. Codewhale sets `RUST_MIN_STACK: 8388608` (8 MiB) as a measured safe floor for lib suites [.github/workflows/ci.yml:37-46](). 

Local and CI test runs utilize `cargo-nextest` via `.config/nextest.toml` [.config/nextest.toml:1-14](). Nextest runs each test in its own process, requiring bounded thread pools for integration tests that contend for mock-server ports or file locks:
- `spawns-binaries`: bounded to `max-threads = 3` [.config/nextest.toml:26-30]()
- `telemetry-contract`: bounded to `max-threads = 1` [.config/nextest.toml:31-34]()
- `exec-persistent-service`: bounded to `max-threads = 1` [.config/nextest.toml:35-38]()
- `fleet-manager-lifecycle`: bounded to `max-threads = 1` [.config/nextest.toml:39-46]()
- `extension-host`: bounded to `max-threads = 1` [.config/nextest.toml:47-52]()

```mermaid
graph TD
    A["GitHubEvent [push/PR/schedule]"] --> B["changes Job [.github/workflows/ci.yml]"]
    B --> C{Event Trust & Diff}
    C -->|Trusted / Heavy| D["Ubuntu Nextest Lane [.config/nextest.toml]"]
    C -->|Manual / Release| E["Multi-Platform Artifacts [.github/workflows/release-artifacts.yml]"]
    D --> F["Nextest Profile [profile.ci]"]
    F --> G["Test Groups [spawns-binaries, telemetry-contract]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
Sources: `.github/workflows/ci.yml:1-76`, `.config/nextest.toml:1-53`

---

## 2. Review Action and Advisory Checks

Codewhale PR reviews are automated via `.github/workflows/codewhale-review.yml` [.github/workflows/codewhale-review.yml:1-20](). This action runs account-backed, advisory checks on pull request events (`opened`, `synchronize`, `reopened`, `ready_for_review`) and manual dispatches [.github/workflows/codewhale-review.yml:5-15]().

### Implementation Mechanics
1. **Token Minting**: If `CODEWHALE_APP_PRIVATE_KEY` is present and the event originates from a trusted repository member, an ephemeral GitHub App token is minted via `actions/create-github-app-token` [.github/workflows/codewhale-review.yml:28-48]().
2. **Review Execution**: The composite action is executed using the designated `codewhale` provider model, passing parameters for max characters (`CODEWHALE_REVIEW_MAX_CHARS`), passes, and output tokens [.github/workflows/codewhale-review.yml:49-61]().
3. **Artifact Retention**: Review receipts are uploaded as workflow artifacts with a retention period of 14 days (`codewhale-review-${{ github.run_id }}-${{ github.run_attempt }}`) [.github/workflows/codewhale-review.yml:63-70]().

Sources: `.github/workflows/codewhale-review.yml:1-71`

---

## 3. Ratchet Budgets and Quality Gates

Codewhale enforces strict quality ceilings through ratchet budgets. These budgets are checked automatically during CI and fail builds if thresholds are exceeded without explicit updates.

### Dead-Code Budget
Dead code suppressions across `crates/` are governed by `scripts/dead-code-budget.json`, which tracks both `#[allow(dead_code)]` and `#[expect(dead_code)]` attributes [scripts/dead-code-budget.json:1-8](). 
- The `total` ceiling represents the sum of all suppressions across crates like `cli`, `core`, `localization`, `models`, `palette`, `runtime`, `tools`, and `tui` [scripts/dead-code-budget.json:5-41]().
- The ceiling can decrease freely, but raising it requires manual justification in pull request reviews [scripts/dead-code-budget.json:1-2]().

### Runtime Contract Budget
Tool schema sizes, prompts, and active/full Plan/Act/Operate surfaces are bounded by `scripts/runtime-contract-budget.json` [scripts/runtime-contract-budget.json:1-8]().
- Tracks precise byte and estimated token ceilings for tool catalogues across operating modes [scripts/runtime-contract-budget.json:2-8]().
- Ensures modifications to tool descriptions or additions of native tools (such as `task_shell_wait`) do not silently bloat model context windows [scripts/runtime-contract-budget.json:7-8]().

```mermaid
graph TD
    A["Pull Request / Push"] --> B["CI Pipeline Gate"]
    B --> C["Dead Code Check [scripts/dead-code-budget.json]"]
    B --> D["Runtime Contract Check [scripts/runtime-contract-budget.json]"]
    C -->|Exceeds total| E["Fail CI Gate"]
    D -->|Exceeds byte/token ceiling| E
    C -->|Within ceiling| F["Pass Gate"]
    D -->|Within ceiling| F

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
Sources: `scripts/dead-code-budget.json:1-42`, `scripts/runtime-contract-budget.json:1-8`

---

# Page: Release and Packaging

# Release and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cnb.yml](.cnb.yml)
- [.github/workflows/sync-cnb.yml](.github/workflows/sync-cnb.yml)
- [.gitignore](.gitignore)
- [crates/config/src/route/export.rs](crates/config/src/route/export.rs)
- [crates/tui/src/commands/contract/config_policy_baseline.rs](crates/tui/src/commands/contract/config_policy_baseline.rs)
- [crates/tui/src/commands/contract/fixtures/config_policy/permissions.json](crates/tui/src/commands/contract/fixtures/config_policy/permissions.json)
- [crates/tui/src/commands/contract/fixtures/config_policy/status.json](crates/tui/src/commands/contract/fixtures/config_policy/status.json)
- [docs/ACCESSIBILITY.md](docs/ACCESSIBILITY.md)
- [docs/CNB_MIRROR.md](docs/CNB_MIRROR.md)
- [docs/REBRAND.md](docs/REBRAND.md)
- [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md)
- [docs/RELEASE_RUNBOOK.md](docs/RELEASE_RUNBOOK.md)
- [docs/TERMUX.md](docs/TERMUX.md)
- [docs/zh_hans/INSTALL.md](docs/zh_hans/INSTALL.md)
- [npm/codewhale/README.md](npm/codewhale/README.md)
- [npm/codewhale/scripts/artifacts.js](npm/codewhale/scripts/artifacts.js)
- [npm/codewhale/scripts/verify-release-assets.js](npm/codewhale/scripts/verify-release-assets.js)
- [npm/codewhale/test/artifacts.test.js](npm/codewhale/test/artifacts.test.js)
- [npm/codewhale/test/release-assets.test.js](npm/codewhale/test/release-assets.test.js)
- [pet/tui/Cargo.lock](pet/tui/Cargo.lock)
- [pet/tui/Cargo.toml](pet/tui/Cargo.toml)
- [scripts/release/check-crate-sizes.py](scripts/release/check-crate-sizes.py)
- [scripts/release/check-published.sh](scripts/release/check-published.sh)
- [scripts/release/check-versions.sh](scripts/release/check-versions.sh)
- [scripts/release/generate-release-body.sh](scripts/release/generate-release-body.sh)
- [scripts/release/generate-release-body.test.sh](scripts/release/generate-release-body.test.sh)
- [scripts/release/prepare-local-release-assets.js](scripts/release/prepare-local-release-assets.js)
- [scripts/release/prepare-release.sh](scripts/release/prepare-release.sh)
- [scripts/release/prepare-release.test.sh](scripts/release/prepare-release.test.sh)
- [scripts/release/publish-crates.sh](scripts/release/publish-crates.sh)
- [scripts/release/publish-crates.test.py](scripts/release/publish-crates.test.py)
- [scripts/release/validate-crate-publish-order.py](scripts/release/validate-crate-publish-order.py)
- [scripts/release/validate-crate-publish-order.test.sh](scripts/release/validate-crate-publish-order.test.sh)
- [scripts/release/verify-release-assets.sh](scripts/release/verify-release-assets.sh)
- [vendor/codewhale-ratatui/CHANGELOG.md](vendor/codewhale-ratatui/CHANGELOG.md)
- [vendor/codewhale-ratatui/Cargo.lock](vendor/codewhale-ratatui/Cargo.lock)

</details>



## Purpose and Scope
This page details the release engineering pipeline, publishing protocols, package wrappers, mirror synchronization mechanics, and dependency packaging for Codewhale. It serves as the definitive technical reference for executing releases, validating version parity, publishing Rust crates to crates.io, building and distributing the npm wrapper, mirroring assets to the CNB infrastructure, and handling vendored components.

Sources: [`docs/RELEASE_RUNBOOK.md:1-29](), [`docs/RELEASE_CHECKLIST.md:1-16]()

---

## 1. Release Runbook, Checklist and Source Freezing
Releasing Codewhale requires an exact sequence of checks, version synchronizations, and candidate freezing. Agent-owned work and release preparations occur directly on the canonical `main` checkout without separate release branches or nested clones [docs/RELEASE_RUNBOOK.md:10-12](). 

The release sequence is governed by [`docs/RELEASE_CHECKLIST.md`]() and operationalized via [`docs/RELEASE_RUNBOOK.md`](). Before creating an immutable `vX.Y.Z` tag, maintainers execute validation scripts to ensure zero drift across crate metadata, manifests, locks, and generated web facts [scripts/release/check-versions.sh:1-30]().

The automated preparation script [`scripts/release/prepare-release.sh`]() handles cross-file version bumps:
1. Updates the workspace version in `Cargo.toml` [scripts/release/prepare-release.sh:141-141]().
2. Propagates internal `codewhale-*` dependency pins across all per-crate manifests (`crates/*/Cargo.toml`) [scripts/release/prepare-release.sh:143-157]().
3. Synchronizes the npm wrapper (`npm/codewhale/package.json`), runtime SDK, and VS Code extension manifests [scripts/release/prepare-release.sh:159-179]().
4. Updates install tags in localized README files [scripts/release/prepare-release.sh:181-190]().

```mermaid
graph TD
  RC["RELEASE_CHECKLIST.md"] --> PR["prepare-release.sh"]
  PR --> CV["check-versions.sh"]
  CV --> PC["publish-crates.sh"]
  PC --> VC["check-crate-sizes.py"]

  style RC fill:none
  style PR fill:none
  style CV fill:none
  style PC fill:none
  style VC fill:none
```

Sources: [`docs/RELEASE_RUNBOOK.md:30-61](), [`docs/RELEASE_CHECKLIST.md:66-89](), [`scripts/release/prepare-release.sh:1-96]()

---

## 2. Crate Publish Order and Cargo Validation
Publishing the workspace crates (`codewhale-tui`, `codewhale-cli`, and supporting libraries) requires Cargo 1.90 or newer to support multi-package verification [docs/RELEASE_RUNBOOK.md:115-117]().

The publication pipeline is executed via [`scripts/release/publish-crates.sh`](), which coordinates with [`scripts/release/validate-crate-publish-order.py`]() to respect inter-crate dependency edges [scripts/release/publish-crates.sh:32-34](). 

### Key Publishing Protections
- **Cache Isolation:** Cargo treats crates served from temporary local registries during dry-runs as immutable. [`scripts/release/publish-crates.sh`]() inspects `$CARGO_HOME` and target compilation directories, refusing to run if stale cached build artifacts from prior package attempts are detected, forcing a clean root [scripts/release/publish-crates.sh:57-100]().
- **Tarball Size Capping:** crates.io rejects compressed uploads exceeding 10 MiB with HTTP 413 [scripts/release/publish-crates.sh:121-122](). The script uses [`scripts/check-crate-sizes.py`]() to verify real archive sizes against this limit prior to any upload [scripts/release/publish-crates.sh:127-128]().

```mermaid
graph TD
  S1["publish-crates.sh"] --> S2["validate-crate-publish-order.py"]
  S2 --> S3["cargo publish --dry-run"]
  S3 --> S4["check-crate-sizes.py"]
  S4 --> S5{"Size < 10 MiB?"}
  S5 -- Yes --> S6["cargo publish --registry crates-io"]
  S5 -- No --> S7["Abort Release"]

  style S1 fill:none
  style S2 fill:none
  style S3 fill:none
  style S4 fill:none
  style S5 fill:none
  style S6 fill:none
  style S7 fill:none
```

Sources: [`docs/RELEASE_RUNBOOK.md:115-138](), [`scripts/release/publish-crates.sh:1-128]()

---

## 3. npm Wrapper and Runtime Distribution
The `codewhale` npm package acts as a thin platform-specific launcher. It downloads precompiled native binaries, validates them against the release SHA-256 manifest (`codewhale-artifacts-sha256.txt`), and installs `codewhale` alongside the `codew` convenience link [npm/codewhale/README.md:11-15]().

### Binary Resolution Logic
Managed by [`npm/codewhale/scripts/artifacts.js`](), the wrapper detects the host platform and architecture using `os.platform()` and `os.arch()` [npm/codewhale/scripts/artifacts.js:70-74](). 

```mermaid
sequenceDiagram
  participant Npm as "codewhale npm wrapper"
  participant Art as "artifacts.js"
  participant Res as "releaseBaseUrl()"
  participant Gh as "GitHub Releases"
  participant Cnb as "CNB Mirror"

  Npm->>Art: detectBinaryNames()
  Art->>Res: releaseBaseUrl(version)
  alt CODEWHALE_USE_CNB_MIRROR == 1
    Res->>Cnb: cnbReleaseBaseUrl(version)
  else CODEWHALE_RELEASE_BASE_URL set
    Res->>Res: explicitReleaseBase()
  else Default
    Res->>Gh: githubReleaseBaseUrl(version)
  end
```

### Environment Overrides and Proxies
The wrapper respects several control variables defined in [`npm/codewhale/README.md`]():
- `codewhaleBinaryVersion`: Pins the downloaded binary version independently of the npm package version [npm/codewhale/README.md:101-101]().
- `CODEWHALE_RELEASE_BASE_URL`: Overrides the asset base URL for internal or air-gapped mirrors [npm/codewhale/README.md:102-102]().
- `CODEWHALE_USE_CNB_MIRROR`: Forces the China-friendly Tencent CNB mirror for Linux x64 targets [npm/codewhale/README.md:103-103]().
- Proxy support: Fully honors `HTTPS_PROXY`, `HTTP_PROXY`, and `NO_PROXY` environment variables for corporate firewall traversal [npm/codewhale/README.md:117-120]().

Sources: [`npm/codewhale/README.md:11-123](), [`npm/codewhale/scripts/artifacts.js:1-208]()

---

## 4. Platform Packaging and CNB Cool Mirroring
To support users behind network restrictions in mainland China, Codewhale maintains a one-way mirror at `cnb.cool/codewhale.net/codewhale` [.cnb.yml:1-3](), [`docs/CNB_MIRROR.md:5-9]()].

### Mirror Synchronization Architecture
The synchronization is managed by [`.github/workflows/sync-cnb.yml`]():
- **Triggers:** Pushes to `main`, release work branches (`work/v*`), fix/rebrand branches, and workflow dispatches [.github/workflows/sync-cnb.yml:26-35]().
- **Authentication:** Uses HTTPS basic auth with the `cnb` username and the `CNB_GIT_TOKEN` repository secret [.github/workflows/sync-cnb.yml:74-95]().
- **Concurrency Control:** Serializes runs per ref using key `cnb-sync-${{ github.ref }}` to prevent race conditions during parallel tag and branch pushes [.github/workflows/sync-cnb.yml:56-59]().

### Container and Native Packaging
- **Docker:** Official container images are built and published to GitHub Packages at `ghcr.io/codewhale-hq/codewhale` [docs/REBRAND.md:83-83]().
- **Winget & AUR:** Windows installer (`CodeWhaleSetup.exe`) metadata and Arch Linux AUR packaging scripts are maintained under the repository root [packaging/winget/]() [.gitignore:69-69]().

Sources: [`.cnb.yml:1-50](), [`.github/workflows/sync-cnb.yml:1-116](), [`docs/CNB_MIRROR.md:1-88]()

---

## 5. Vendored Crates and Dependency Patching
Certain specialized dependencies are vendored directly within the workspace to guarantee build reproducibility and platform compatibility.

- **Vendored Ratatui:** Codewhale vendors a modified fork of `ratatui` located at `vendor/codewhale-ratatui` [scripts/release/check-versions.sh:135-135](). Workspace crates bind to this local path with explicit version pins.
- **OpenHarmony Compatibility Constraints:** Release scripts run [`scripts/release/check-ohos-deps.sh`]() to verify that OpenHarmony (HarmonyPC) compilation targets retain necessary sysroot flags and do not accidentally pull unsupported dependencies such as `nix` (versions 0.28/0.29), `portable-pty`, or `keyring` [docs/RELEASE_CHECKLIST.md:84-88]().

Sources: [`scripts/release/check-versions.sh:133-138](), [`docs/RELEASE_CHECKLIST.md:84-89]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.es-419.md](README.es-419.md)
- [README.id.md](README.id.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.ru.md](README.ru.md)
- [README.uk.md](README.uk.md)
- [README.vi.md](README.vi.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/command-contract/src/facets.rs](crates/command-contract/src/facets.rs)
- [crates/command-contract/src/handler.rs](crates/command-contract/src/handler.rs)
- [crates/command-contract/src/lib.rs](crates/command-contract/src/lib.rs)
- [crates/command-contract/src/tests.rs](crates/command-contract/src/tests.rs)
- [crates/protocol/src/runtime/mod.rs](crates/protocol/src/runtime/mod.rs)
- [crates/tui/src/commands/contract.rs](crates/tui/src/commands/contract.rs)
- [crates/tui/src/commands/groups/session/control_test_support.rs](crates/tui/src/commands/groups/session/control_test_support.rs)
- [crates/tui/src/commands/groups/session/mod.rs](crates/tui/src/commands/groups/session/mod.rs)
- [crates/tui/src/commands/groups/session/relay.rs](crates/tui/src/commands/groups/session/relay.rs)
- [crates/tui/src/commands/groups/session/remote_control.rs](crates/tui/src/commands/groups/session/remote_control.rs)
- [crates/tui/src/commands/groups/session/remote_env.rs](crates/tui/src/commands/groups/session/remote_env.rs)
- [crates/tui/src/commands/groups/session/rename.rs](crates/tui/src/commands/groups/session/rename.rs)
- [crates/tui/src/commands/groups/session/resume.rs](crates/tui/src/commands/groups/session/resume.rs)
- [crates/tui/src/commands/groups/session/session.rs](crates/tui/src/commands/groups/session/session.rs)
- [crates/tui/src/commands/groups/session/title.rs](crates/tui/src/commands/groups/session/title.rs)
- [crates/tui/src/commands/mod.rs](crates/tui/src/commands/mod.rs)
- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tests/test_cases_13.rs](crates/tui/src/core/engine/tests/test_cases_13.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/tool_catalog/tests.rs](crates/tui/src/core/engine/tool_catalog/tests.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/events.rs](crates/tui/src/core/events.rs)
- [crates/tui/src/remote_control.rs](crates/tui/src/remote_control.rs)
- [crates/tui/src/runtime_api.rs](crates/tui/src/runtime_api.rs)
- [crates/tui/src/runtime_api/sessions.rs](crates/tui/src/runtime_api/sessions.rs)
- [crates/tui/src/runtime_api/tests.rs](crates/tui/src/runtime_api/tests.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/runtime_threads/tests.rs](crates/tui/src/runtime_threads/tests.rs)
- [crates/tui/src/todo_snapshot.rs](crates/tui/src/todo_snapshot.rs)
- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [crates/tui/src/tui/ui/dispatch.rs](crates/tui/src/tui/ui/dispatch.rs)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)
- [docs/zh_hans/FLEET.md](docs/zh_hans/FLEET.md)
- [docs/zh_hans/SUBAGENTS.md](docs/zh_hans/SUBAGENTS.md)
- [docs/zh_hans/TOOL_LIFECYCLE.md](docs/zh_hans/TOOL_LIFECYCLE.md)

</details>



## Purpose and Scope

This page defines Codewhale-specific technical terms, architecture primitives, protocol abstractions, and domain concepts used across the workspace crates (`crates/cli`, `crates/tui`, `crates/runtime-threads`, `crates/command-contract`, `crates/models`, etc.). Each entry provides precise architectural descriptions, data flows, and code entity pointers to facilitate navigation of the codebase.

Sources: [README.md:1-134](), [docs/RUNTIME_API.md:1-40]()

---

## Core Architecture and Execution Terms

### Turn
A single conversational or execution iteration consisting of prompt construction, model streaming, tool planning, approval evaluation, and tool execution. Managed by the streaming turn loop.
- **Code Pointers**: `codewhale_core::request::PrimaryTurnRequest` [crates/tui/src/core/engine/turn_loop.rs:27](), `TurnSpec`, `TurnContext` [crates/tui/src/core/engine.rs:88](), `turn_loop` module [crates/tui/src/core/engine/turn_loop.rs:1-172]().

### Thread
A durable, replayable container for a sequence of turns, items, and events supporting persistence and crash recovery.
- **Code Pointers**: `RuntimeThreadManager`, `ThreadRecord`, `ThreadDetail` [crates/tui/src/runtime_threads.rs:1-77]().

### Receipt
An immutable audit trail recording file edits, command execution, web calls, and MCP operations performed during turns or sessions.
- **Code Pointers**: `ApprovalReceiptStore` [crates/tui/src/core/engine.rs:27](), `ReconciliationReceipt` [crates/tui/src/tools/subagent/mod.rs:94]().

### Facet
A modular capability or context injection slice (such as workspace paths, mode policies, or cost tracking) passed into command handlers without coupling them directly to the concrete TUI `App` state.
- **Code Pointers**: `CommandContexts`, `ContextParts` [crates/command-contract/src/handler.rs](), `facets.rs` [crates/command-contract/src/facets.rs]().

### Route
The resolved binding of an LLM provider and model identity, including capabilities, pricing quotes, and active context limits.
- **Code Pointers**: `ResolvedRuntimeRoute`, `ValidatedRuntimeRoute`, `resolve_runtime_route` [crates/tui/src/core/engine.rs:38-41]().

### Wire Format
The serialized communication schema and payload translation layer between Codewhale internal types and external LLM provider APIs (Anthropic, OpenAI, custom OpenAI-compatible).
- **Code Pointers**: `CodewhaleClient` [crates/tui/src/client.rs](), `codewhale_models` [crates/tui/src/core/engine.rs:70-74]().

Sources: [crates/tui/src/core/engine/turn_loop.rs:1-172](), [crates/tui/src/runtime_threads.rs:1-77](), [crates/command-contract/src/handler.rs](), [crates/tui/src/core/engine.rs:27-74]()

---

## Multi-Agent, Tooling, and Runtime Terms

### Fleet
The multi-agent orchestration subsystem that manages worker subprocesses, job rosters, and coordination ledgers.
- **Code Pointers**: `FleetManager`, `FleetExecutor`, `FleetLedgerState` [crates/tui/src/runtime_api.rs:59-67]().

### Lane
An isolated execution stream or profile context assigned to sub-agents or worker tasks running under specific sandboxing and resource limits.
- **Code Pointers**: `WorkerRuntimeProfile` [crates/tui/src/worker_profile.rs](), `SubAgentExecutionLimits` [crates/tui/src/tools/subagent/mod.rs:56]().

### Skill
A discoverable package of custom instructions and asset files (`SKILL.md`) that extends the agent's capabilities when loaded into the session.
- **Code Pointers**: `SkillStateStore` [crates/tui/src/runtime_api.rs:85]().

### MCP (Model Context Protocol)
An open protocol enabling agents to connect to external tool servers and resources via stdio, SSE, or streamable HTTP transports.
- **Code Pointers**: `McpPool`, `McpConfig` [crates/tui/src/core/engine.rs:34](), `McpSupervisorUpdate` [crates/tui/src/core/engine.rs:34]().

### ACP (Agent Client Protocol)
A standardized control and editing protocol spoken over stdio to integrate Codewhale directly into text editors like Zed.
- **Code Pointers**: `codewhale serve --acp` [docs/RUNTIME_API.md:11]().

### RLM (Recursive Language Model)
A runtime VM hosting system using `rquickjs` to execute JavaScript-based automation workflows and recursive prompt evaluations.
- **Code Pointers**: `rlm_host.rs` [crates/tui/src/core/engine/tests/rlm_host.rs:82]().

Sources: [crates/tui/src/runtime_api.rs:59-85](), [crates/tui/src/core/engine.rs:34](), [docs/RUNTIME_API.md:1-20](), [crates/tui/src/core/engine/tests/rlm_host.rs:82]()

---

## UI, Navigation, and Ambient Terms

### Hotbar
A quick-access interface bar located in the TUI displaying contextual key actions, mode toggles, and shortcut prompts.
- **Code Pointers**: TUI keybinding and action mapping modules (`crates/tui/src/tui/`).

### Work Surface
The primary layout panel in the TUI that renders active terminal outputs, background shell runners, agent cards, and workspace file viewers.
- **Code Pointers**: Work surface model and renderer implementations (`crates/tui/src/tui/`).

### Compaction
The automated context compression and survival contract mechanism that summarizes historical turns to respect token window ceilings.
- **Code Pointers**: `CompactionConfig`, `PreparedCompactionEnvelope`, `compact_messages_safe` [crates/tui/src/core/engine.rs:29]().

### Elevation
The process of transitioning a session or workflow through permission gates or trust boundaries into higher privilege levels.
- **Code Pointers**: Workflow gates and policy escalation handlers (`crates/tui/src/commands/groups/core/`).

### Pet Mode
An ambient visualizer mode that renders an animated ASCII/particle whale indicating agent progress and current activity states directly in the terminal.
- **Code Pointers**: TUI pet watch and shared animation schema modules (`crates/tui/src/tui/`).

### Constitution
The governance layer and project rule definition document injected into system prompts to guide agent behavioral guardrails.
- **Code Pointers**: `open_constitution_manager` [crates/tui/src/commands/mod.rs:68](), profile constitution tests [crates/tui/src/core/engine/tests/profile_constitution.rs]().

### Gate
An admission, approval, or execution boundary policy check that intercepts risky tool calls, shell commands, or workflow step transitions.
- **Code Pointers**: `admission_gates` [crates/tui/src/core/engine/tests/admission_gates.rs](), `FleetDenialGuard` [crates/tui/src/core/engine/turn_loop.rs:46]().

Sources: [crates/tui/src/core/engine.rs:29](), [crates/tui/src/commands/mod.rs:68](), [crates/tui/src/core/engine/turn_loop.rs:46]()

---

## Architectural Mapping Diagrams

The following diagrams bridge natural language system concepts to underlying Rust code entities and modules.

### Diagram 1: Core Execution & Data Flow
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        T["Turn"]
        Th["Thread"]
        R["Route"]
        WF["Wire Format"]
    end

    subgraph CodeSpace["Code Entity Space"]
        PT["codewhale_core::request::PrimaryTurnRequest"]
        RTM["runtime_threads::RuntimeThreadManager"]
        RR["route_runtime::ResolvedRuntimeRoute"]
        CC["client::CodewhaleClient"]
    end

    T --> PT
    Th --> RTM
    R --> RR
    WF --> CC
```
Sources: [crates/tui/src/core/engine/turn_loop.rs:27](), [crates/tui/src/runtime_threads.rs:1-77](), [crates/tui/src/core/engine.rs:38-41](), [crates/tui/src/client.rs]()

### Diagram 2: Orchestration, Protocols & Governance
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        F["Fleet"]
        Mcp["MCP"]
        Rlm["RLM"]
        Const["Constitution"]
        Gate["Gate"]
    end

    subgraph CodeSpace["Code Entity Space"]
        FM["fleet::manager::FleetManager"]
        MP["mcp::McpPool"]
        RH["core::engine::tests::rlm_host"]
        OCM["commands::groups::core::open_constitution_manager"]
        FDG["core::engine::turn_loop::FleetDenialGuard"]
    end

    F --> FM
    Mcp --> MP
    Rlm --> RH
    Const --> OCM
    Gate --> FDG
```
Sources: [crates/tui/src/runtime_api.rs:59-67](), [crates/tui/src/core/engine.rs:34](), [crates/tui/src/core/engine/tests/rlm_host.rs:82](), [crates/tui/src/commands/mod.rs:68](), [crates/tui/src/core/engine/turn_loop.rs:46]()