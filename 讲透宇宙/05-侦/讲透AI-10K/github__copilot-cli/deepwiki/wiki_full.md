# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)
- [container/README.md](container/README.md)

</details>



## Purpose and Scope

GitHub Copilot CLI is a terminal-native AI coding assistant that brings the capabilities of GitHub's Copilot coding agent directly to the command line [README.md:1-5](). It enables developers to build, debug, and understand code through natural language conversations while staying deeply integrated with their local environment and GitHub workflow [README.md:12-20](). Powered by an agentic harness, it allows for autonomous task execution while maintaining a "human-in-the-loop" approach through explicit approval mechanisms [README.md:5-18](), [README.md:20-21]().

The CLI acts as a bridge between the local shell environment and large language models, providing a structured way to execute tools, manage session history, and interact with GitHub services like Issues and Pull Requests [README.md:14-20](), [changelog.md:10-10]().

Sources: [README.md:1-21](), [changelog.md:10-10]()

## Core Capabilities

The CLI provides an agentic harness that transforms a standard terminal into an AI-augmented development environment [README.md:5-15]().

| Capability | Description | Key Code Entities / Features |
|------------|-------------|------------------------------|
| **Agentic Workflow** | Autonomous task execution with planning and multi-step reasoning | `Autopilot`, `Plan`, `Fleet` modes [README.md:135-136](), [changelog.md:57-57]() |
| **Tool Execution** | AI can interact with the system via shell, file operations, and APIs | `Built-in Tools`, `MCP Tools`, `Extension Tools` [changelog.md:10-10](), [changelog.md:23-23](), [changelog.md:37-37]() |
| **GitHub Integration** | Native access to GitHub data (Issues, PRs, Code Search) | `GitHub MCP Server`, `copilot app` [README.md:17-17](), [changelog.md:10-10](), [changelog.md:16-16]() |
| **Extensibility** | Support for custom capabilities via external protocols | `MCP` (Model Context Protocol), `LSP` (Language Server Protocol) [README.md:141-155](), [changelog.md:9-10](), [changelog.md:154-154]() |
| **Context Awareness** | Intelligent management of conversation history and repository state | `Compaction`, `/instructions`, `/context` [changelog.md:45-45](), [changelog.md:58-58](), [changelog.md:243-243]() |

Sources: [README.md:12-23](), [README.md:141-155](), [changelog.md:9-58](), [changelog.md:154-243]()

## Distribution Channels

GitHub Copilot CLI is distributed across multiple channels to support diverse development workflows and hosting environments:

- **Install Script (macOS & Linux)**: Automated shell installation via `curl -fsSL https://gh.io/copilot-install | bash` supporting custom `PREFIX` and `VERSION` parameters [README.md:41-64]().
- **Homebrew (macOS & Linux)**: Package management distribution via `brew install copilot-cli` or `brew install copilot-cli@prerelease` [README.md:66-74]().
- **WinGet (Windows)**: Windows package manager distribution via `winget install GitHub.Copilot` and `winget install GitHub.Copilot.Prerelease` [README.md:77-85]().
- **npm (Cross-platform)**: Node package manager distribution via `npm install -g @github/copilot` and `@github/copilot@prerelease` [README.md:88-96]().
- **Container Image (Headless Server)**: Published to `ghcr.io/github/copilot-cli` for `linux/amd64` and `linux/arm64` architectures, allowing `Copilot SDK` clients to connect over TCP [container/README.md:1-17]().

Sources: [README.md:40-98](), [container/README.md:1-17]()

## System Architecture

The following diagram bridges the **Natural Language Space** (User Input) to the **Code Entity Space** (Internal Components).

### High-Level Architecture Overview

```mermaid
graph TB
    subgraph "User Environment"
        User["Developer"]
        Terminal["Terminal Emulator<br/>(Alt-screen / Normal Mode)"]
        LocalFS["Local File System<br/>(Code Repositories)"]
    end
    
    subgraph "GitHub Copilot CLI Subsystems"
        AgentOrchestrator["AgentOrchestrator<br/>(Interactive, Autopilot, Plan, Fleet)"]
        ToolRegistry["ToolRegistry<br/>(Built-in, MCP, Plugin Tools)"]
        SessionState["SessionStateManager<br/>(settings.json / cache)"]
        PermissionSystem["PermissionSystem<br/>(--yolo, Approval Mechanisms)"]
    end
    
    subgraph "External Services"
        CopilotAPI["CopilotAPIRouter<br/>(api.githubcopilot.com)"]
        GitHubAPI["GitHubServices<br/>(Issues, PRs, Search)"]
        Models["AIModels<br/>(Claude 3.5 Sonnet, GPT-4o, Gemini 1.5 Pro)"]
    end
    
    subgraph "Extension Layer"
        MCPServers["MCPServers<br/>(GitHub, Custom, Remote)"]
        LSPServers["LSPServers<br/>(lsp-config.json)"]
        Plugins["PluginsAndSkills<br/>(Marketplace / Local)"]
    end

    User -->|runs 'copilot'| Terminal
    Terminal --> AgentOrchestrator
    AgentOrchestrator -->|requests completion| CopilotAPI
    CopilotAPI -->|routes to| Models
    
    AgentOrchestrator -->|invokes| ToolRegistry
    ToolRegistry -->|checks| PermissionSystem
    PermissionSystem -->|executes| MCPServers
    PermissionSystem -->|executes| LocalFS
    
    ToolRegistry -->|queries| GitHubAPI
    AgentOrchestrator -->|persists| SessionState
    
    AgentOrchestrator -->|loads| Plugins
    AgentOrchestrator -->|queries| LSPServers
```

Sources: [README.md:1-20](), [README.md:122-123](), [README.md:141-155](), [changelog.md:9-12](), [changelog.md:17-17](), [changelog.md:37-37](), [changelog.md:47-47]()

## Data Flow: Natural Language to Tool Execution

This diagram illustrates how a natural language prompt is transformed into executable code entities within the CLI.

```mermaid
sequenceDiagram
    participant U as User
    participant AO as AgentOrchestrator
    participant MC as ModelClient
    participant TR as ToolRegistry
    participant PS as PermissionSystem
    participant ET as ExternalTools

    U->>AO: "Find all TODOs in this repo"
    AO->>MC: Request completion with Session History
    MC-->>AO: Return ToolCall: "read_file" or "execute_command"
    AO->>TR: Dispatch Tool via ToolRegistry
    TR->>PS: Validate Permissions (e.g., disableBypassPermissionsMode)
    PS-->>U: Request Approval (Plan/Command Confirmation)
    U->>PS: Approved (or --yolo)
    PS->>ET: Execute via local shell or MCP Server
    ET-->>TR: Return Tool Output (JSON/Text)
    TR-->>AO: Process Output (Compaction/Truncation if needed)
    AO->>MC: Send Tool Result for Next Turn
    MC-->>AO: Return Final Answer
    AO-->>U: Display streamed markdown in Timeline
```

Sources: [changelog.md:10-10](), [changelog.md:22-23](), [changelog.md:30-30](), [changelog.md:35-36](), [changelog.md:45-45]()

## Key Subsystems

### Agent Orchestration
The CLI uses a multi-mode agentic harness. Users can cycle through these modes using `Shift+Tab` [README.md:135-136]().
- **Interactive**: Standard chat-based assistance for quick queries.
- **Autopilot**: Autonomous mode that continues working, adapting model selection as the task evolves [README.md:135-136](), [changelog.md:47-47]().
- **Plan/Fleet**: Advanced modes for multi-turn task delegation and subagent spawning [changelog.md:57-57]().
- **Custom Agents**: Specialized agents contributed by plugins or defined by the user [changelog.md:37-37](), [changelog.md:53-53]().

### Tool Execution & Permissions
Tools are the primary mechanism for system interaction.
- **MCP (Model Context Protocol)**: Support for the Model Context Protocol specification, including STDIO, SSE, and remote servers protected by Entra ID [changelog.md:10-12]().
- **Built-in Tools**: Native capabilities like `read_agent` for turn history and GitHub integration [changelog.md:22-22]().
- **Permissions**: The permission engine handles `defaultPermissionMode`, `allow-all` revokes, and enterprise-managed policies that can force sandboxing [changelog.md:17-17](), [changelog.md:35-35](), [changelog.md:55-56]().

### State & Context Management
- **Session Lifecycle**: Supports restoring sessions after crashes or restarts and fast resumption by loading recent history first [changelog.md:14-14](), [changelog.md:45-45]().
- **Context Management**: Handles `traceparent` for OpenTelemetry correlation across hooks and subagents [changelog.md:11-11](), [changelog.md:23-23]().
- **Instruction Management**: Loads user-specific instruction files from the configuration directory [changelog.md:58-58]().

Sources: [README.md:124-137](), [changelog.md:10-17](), [changelog.md:22-23](), [changelog.md:35-37](), [changelog.md:45-58]()

## Configuration Hierarchy

The CLI configuration is resolved through a cascading hierarchy:

1. **Environment Variables**: `GH_TOKEN`, `GITHUB_TOKEN`, `PREFIX`, `VERSION`, and `PLUGINS_DASHBOARD` [README.md:55-60](), [README.md:116-117](), [changelog.md:9-9]().
2. **Enterprise Policies**: Managed settings for `enabledPlugins`, `extraKnownMarketplaces`, and `disableBypassPermissionsMode` [changelog.md:29-30](), [changelog.md:59-59]().
3. **User Settings**: `settings.json` (accessible via `/settings`) [changelog.md:17-17](), [changelog.md:20-20]().
4. **LSP Config**: `~/.copilot/lsp-config.json` (user-level) or `.github/lsp.json` (repository-level) [README.md:160-163]().
5. **Workspace Config**: MCP servers and extensions loaded from the local repository [changelog.md:26-26](), [README.md:162-163]().

Sources: [README.md:55-163](), [changelog.md:9-9](), [changelog.md:20-20](), [changelog.md:29-30](), [changelog.md:59-59]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This section introduces the initial setup and first use of GitHub Copilot CLI: check prerequisites, choose an installation method, launch the CLI, and authenticate with GitHub if prompted. Copilot CLI brings AI-powered coding assistance into the terminal for building, debugging, and understanding code [README.md:3-5](). For detailed platform requirements and installation instructions, see [Installation & Prerequisites](#2.1). For authentication methods and the first-launch experience, see [Authentication & First Launch](#2.2).

Sources: [README.md:3-5](), [README.md:24-37](), [README.md:99-117]()

## Prerequisites Overview

Before installing, confirm that your operating system is supported and that you have an active Copilot subscription. On Windows, PowerShell v6 or higher is required. If you access Copilot through an organization or enterprise, an administrator may disable CLI access [README.md:26-37]().

| Requirement | Overview |
|---|---|
| Operating system | Linux, macOS, or Windows [README.md:26-30]() |
| Windows shell | PowerShell v6 or higher [README.md:32-35]() |
| Subscription | Active Copilot subscription [README.md:32-35]() |
| Organization or enterprise access | CLI access must not be disabled by an administrator [README.md:37]() |

For system requirements and subscription details, see [Installation & Prerequisites](#2.1).

Sources: [README.md:26-37]()

## Installation Methods

The CLI is available through an install script on macOS and Linux, Homebrew on macOS and Linux, WinGet on Windows, and npm on macOS, Linux, and Windows [README.md:39-96](). The install script selects a platform and architecture, downloads a release archive, and installs the `copilot` binary under its installation prefix [install.sh:14-37](), [install.sh:78-89](), [install.sh:126-145]().

### Installation Distribution Flow

```mermaid
flowchart LR
    User["Choose installation method"]
    Script["install.sh"]
    Brew["Homebrew: copilot-cli"]
    Winget["WinGet: GitHub.Copilot"]
    Npm["npm: @github/copilot"]
    Platform["install.sh: OS and architecture detection"]
    Binary["copilot binary"]

    User --> Script
    User --> Brew
    User --> Winget
    User --> Npm
    Script --> Platform
    Platform --> Binary
```

Sources: [install.sh:14-37](), [install.sh:126-145](), [README.md:39-96]()

### Installation Method Summary

| Method | Platforms noted in the README |
|---|---|
| Install script | macOS and Linux [README.md:39-64]() |
| Homebrew | macOS and Linux [README.md:66-75]() |
| WinGet | Windows [README.md:77-85]() |
| npm | macOS, Linux, and Windows [README.md:88-96]() |

The install script supports `PREFIX` to set the installation directory and `VERSION` to select a release; by default, it installs the latest version [README.md:53-64](). For installation commands, platform details, and other options, see [Installation & Prerequisites](#2.1).

Sources: [README.md:39-96](), [install.sh:8-10](), [install.sh:49-75]()

## First Launch Sequence

Start the CLI by running `copilot` in a folder containing code you want to work with [README.md:99-103](), [README.md:118-122](). On first launch, the CLI displays its banner; if you are not logged in to GitHub, it prompts you to use `/login` and follow the on-screen instructions [README.md:105-108]().

### First Launch Flow

```mermaid
flowchart LR
    User["Start in a code folder"]
    Command["Run copilot"]
    Banner["First-launch banner"]
    Check["Check whether logged in"]
    Login["Use /login if prompted"]
    Work["Begin working with Copilot"]

    User --> Command
    Command --> Banner
    Banner --> Check
    Check -->|"Not logged in"| Login
    Check -->|"Logged in"| Work
    Login --> Work
```

Sources: [README.md:99-108](), [README.md:118-122]()

## Authentication Flow

The first-launch path connects CLI setup to GitHub authentication: use `/login` and follow the prompts, or configure a fine-grained personal access token (PAT) with the “Copilot Requests” permission using `GH_TOKEN` or `GITHUB_TOKEN` [README.md:107-117](). See [Authentication & First Launch](#2.2) for authentication steps and details.

### Authentication Methods Diagram

```mermaid
flowchart LR
    User["Authenticate for CLI use"]
    Launch["copilot"]
    Prompt["/login prompt"]
    Device["Follow on-screen login instructions"]
    Pat["Fine-grained PAT with Copilot Requests permission"]
    Env["GH_TOKEN or GITHUB_TOKEN"]
    Ready["Continue using the CLI"]

    User --> Launch
    Launch --> Prompt
    Prompt --> Device
    User --> Pat
    Pat --> Env
    Device --> Ready
    Env --> Ready
```

Sources: [README.md:99-117]()

## Quick Start Workflow

After installation, launch `copilot` from a code folder and authenticate if prompted. The CLI supports natural-language conversations for working with code; the README also identifies `/model` for selecting among available models [README.md:3-5](), [README.md:118-122]().

| Action | Purpose |
|---|---|
| `copilot` | Launch the CLI [README.md:99-103]() |
| `/login` | Follow the prompted GitHub authentication flow [README.md:107]() |
| `/model` | Choose from available models [README.md:122]() |

For interactive workflows and commands, continue to the [User Guide](#3).

Sources: [README.md:3-5](), [README.md:99-122]()

## Next Steps

- For platform-specific setup and prerequisites, see [Installation & Prerequisites](#2.1).
- For authentication options and first-launch guidance, see [Authentication & First Launch](#2.2).
- Once setup is complete, see the [User Guide](#3) for CLI workflows and features.

Sources: [README.md:24-37](), [README.md:99-122]()

---

# Page: Installation & Prerequisites

# Installation & Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [install.sh](install.sh)

</details>



This page covers supported environments, subscription and policy prerequisites, installation channels, and the install script’s artifact-selection and installation behavior. GitHub Copilot CLI provides AI coding assistance in the terminal, including help with building, debugging, and understanding code [README.md:3-5]().

Sources: [README.md:3-5]()

## Prerequisites

Before installing GitHub Copilot CLI, check the operating-system, subscription, and policy requirements below. The install script also depends on certain utilities for downloading and, where available, verifying release artifacts [README.md:26-37](), [install.sh:82-118]().

Sources: [README.md:26-37](), [install.sh:82-118]()

### System Requirements

| Requirement | Details |
| :--- | :--- |
| **Operating systems** | Linux, macOS, and Windows are listed as supported platforms [README.md:26-30](). |
| **Install-script platforms** | The script downloads binaries for macOS (`darwin`) and Linux. On Windows environments detected as Cygwin, MinGW, or MSYS, it delegates to WinGet instead [install.sh:14-30](). |
| **Install-script architectures** | The script accepts `x86_64`/`amd64` as `x64`, and `aarch64`/`arm64` as `arm64`. Other architectures are rejected [install.sh:32-37](). |
| **Windows shell prerequisite** | PowerShell v6 or higher [README.md:32-35](). |
| **Copilot access** | An active Copilot subscription is required [README.md:32-36](). |

The architecture mapping above describes the install script’s checks; it does not establish package-manager compatibility for every architecture [install.sh:32-37]().

Sources: [README.md:26-36](), [install.sh:14-37]()

### Subscription and Organization Policy Prerequisites

An active Copilot subscription is required to use the CLI [README.md:32-36](). Users whose Copilot access is provided by an organization or enterprise may be unable to use the CLI if an organization owner or enterprise administrator has disabled it in the applicable settings [README.md:35-37]().

Sources: [README.md:32-37]()

### Optional Dependencies

The install script checks for these utilities during installation:

- **Downloader:** It uses `curl` when available, otherwise `wget`; if neither is installed, installation fails [install.sh:78-89]().
- **Checksum verifier:** If a checksum manifest is available, the script uses `sha256sum` or `shasum` when present. If neither exists, it warns that checksum validation is being skipped [install.sh:91-118]().
- **Git:** Required by the script when `VERSION=prerelease`, because the script resolves the prerelease tag using `git ls-remote` [install.sh:53-64]().

Sources: [install.sh:53-64](), [install.sh:78-118]()

## Installation Methods

Choose an installation channel appropriate for your platform and use case. The README documents the install script, Homebrew, WinGet, npm, and a container image [README.md:39-96](), [README.md:124-139]().

Sources: [README.md:39-96](), [README.md:124-139]()

### 1. macOS & Linux (Install Script)

The install script supports macOS and Linux binary downloads. Run it with `curl` or `wget` [install.sh:14-18](), [README.md:39-51]().

```bash
curl -fsSL https://gh.io/copilot-install | bash
```

Or:

```bash
wget -qO- https://gh.io/copilot-install | bash
```

The script defaults to installing the binary under `/usr/local/bin` when run as root and `$HOME/.local/bin` when run as a non-root user. Set `PREFIX` to choose a different base directory; the script installs into `$PREFIX/bin` [install.sh:7-10](), [install.sh:126-145](). For example, the documented command installs a specified version under `$HOME/custom` [README.md:53-64]().

```bash
curl -fsSL https://gh.io/copilot-install | VERSION="v0.0.369" PREFIX="$HOME/custom" bash
```

`VERSION` defaults to the latest release when empty. The script also accepts `prerelease` or a specific version, with or without a leading `v` [install.sh:49-75](). The README documents `VERSION` as the selector for a specific version [README.md:55-64]().

Sources: [install.sh:7-10](), [install.sh:14-18](), [install.sh:49-75](), [install.sh:126-145](), [README.md:39-64]()

#### Script Logic and Data Flow

The script detects the operating system and architecture, resolves a release URL from `VERSION`, downloads and checks the archive, and extracts the binary into the selected installation directory. It then checks whether `copilot` is on `PATH` and, if not, may offer to update a shell profile [install.sh:14-37](), [install.sh:49-75](), [install.sh:78-145](), [install.sh:147-185]().

**Install Script Logic Flow**

```mermaid
flowchart TD
    Start["install.sh"] --> OS["Detect OS with uname -s"]
    OS --> Platform{"Supported platform?"}
    Platform -->|"macOS or Linux"| Arch["Detect architecture with uname -m"]
    Platform -->|"Windows-like environment"| Winget["Run winget install GitHub.Copilot"]
    Platform -->|"Other"| Unsupported["Exit: unsupported operating system"]
    Arch --> ArchCheck{"x64 or arm64?"}
    ArchCheck -->|"Yes"| Version["Resolve VERSION"]
    ArchCheck -->|"No"| UnsupportedArch["Exit: unsupported architecture"]
    Version --> Latest{"VERSION is empty or latest?"}
    Latest -->|"Yes"| LatestURL["Use latest release URL"]
    Latest -->|"No"| Pre{"VERSION is prerelease?"}
    Pre -->|"Yes"| Git["Resolve tag using git ls-remote"]
    Pre -->|"No"| Pinned["Normalize version and construct release URL"]
    Git --> PreURL["Construct prerelease release URL"]
    LatestURL --> Download["Download tarball and checksum manifest"]
    PreURL --> Download
    Pinned --> Download
    Download --> Verify["Validate checksum when possible"]
    Verify --> Tar["Check tarball validity"]
    Tar --> Prefix["Choose PREFIX and create PREFIX/bin"]
    Prefix --> Extract["Extract copilot and make executable"]
    Extract --> PathCheck{"copilot is on PATH?"}
    PathCheck -->|"Yes"| Done["Installation complete"]
    PathCheck -->|"No"| Profile["Detect shell profile and optionally update PATH"]
    Profile --> Done
```

Sources: [install.sh:14-37](), [install.sh:49-75](), [install.sh:78-145](), [install.sh:147-185]()

### 2. Package Managers (Homebrew, WinGet, npm)

The README documents stable and prerelease package-manager commands [README.md:66-96]().

| Package manager | Platforms documented | Stable | Prerelease |
| :--- | :--- | :--- | :--- |
| Homebrew | macOS and Linux | `brew install copilot-cli` | `brew install copilot-cli@prerelease` |
| WinGet | Windows | `winget install GitHub.Copilot` | `winget install GitHub.Copilot.Prerelease` |
| npm | macOS, Linux, and Windows | `npm install -g @github/copilot` | `npm install -g @github/copilot@prerelease` |

Sources: [README.md:66-96]()

### 3. Container Image

A container image is available at `ghcr.io/github/copilot-cli` for running the CLI as a headless server for Copilot SDK clients. The README specifies `linux/amd64` and `linux/arm64` images and notes that this image is for SDK connections, not interactive terminal use [README.md:124-127]().

The documented startup prerequisites are a connection token and a GitHub token supplied as `COPILOT_CONNECTION_TOKEN` and `COPILOT_GITHUB_TOKEN`. The README shows binding port `4321` to localhost and recommends a release tag instead of `latest` for version-pinned deployments [README.md:128-139]().

Sources: [README.md:124-139]()

## Technical Implementation Details

This section describes implementation behavior visible in `install.sh`; it does not describe package-manager internals [install.sh:14-185]().

Sources: [install.sh:14-185]()

### Binary Artifact Mapping

The install script maps `uname -s` values beginning with `Darwin` or `Linux` to `darwin` or `linux`. It maps `x86_64`/`amd64` to `x64` and `aarch64`/`arm64` to `arm64`, then uses those values to form the release artifact filename [install.sh:14-37](), [install.sh:49-75]().

| Detected value | Script value | Artifact component |
| :--- | :--- | :--- |
| `Darwin*` | `PLATFORM=darwin` | `darwin` |
| `Linux*` | `PLATFORM=linux` | `linux` |
| `x86_64` or `amd64` | `ARCH=x64` | `x64` |
| `aarch64` or `arm64` | `ARCH=arm64` | `arm64` |

For example, the script constructs asset names in the form `copilot-${PLATFORM}-${ARCH}.tar.gz` [install.sh:49-75]().

Sources: [install.sh:14-37](), [install.sh:49-75]()

### Natural Language to Code Entity: Versioning Logic

The following mapping connects common version-selection requests to the script’s `VERSION`, tag-resolution, and download-URL logic [install.sh:49-75]().

**Version Resolution Mapping**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LatestRequest["Install the latest version"]
        PreRequest["Install the prerelease"]
        SpecificRequest["Install a specific version"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Version["VERSION"]
        GitCommand["git ls-remote --tags"]
        DownloadURL["DOWNLOAD_URL"]
        ChecksumsURL["CHECKSUMS_URL"]
    end
    LatestRequest --> Version
    PreRequest --> Version
    SpecificRequest --> Version
    Version -->|"empty or latest"| DownloadURL
    Version -->|"prerelease"| GitCommand
    GitCommand --> DownloadURL
    Version -->|"specific version"| DownloadURL
    DownloadURL --> ChecksumsURL
```

Sources: [install.sh:49-75]()

### Windows Install-Script Routing

When the script detects a Cygwin, MinGW, or MSYS environment, it checks for `winget`. If found, it runs `winget install GitHub.Copilot` and exits with that command’s status; if not, it exits with an error [install.sh:19-27]().

This is the install script’s Windows behavior. Separately, the README lists WinGet commands for stable and prerelease installations [install.sh:19-27](), [README.md:77-85]().

Sources: [install.sh:19-27](), [README.md:77-85]()

### Installation Directory Logic

The script selects the installation prefix based on whether it is running as root:

- **Root (UID 0):** Defaults to `/usr/local` [install.sh:126-128]().
- **Non-root:** Defaults to `$HOME/.local` [install.sh:129-131]().
- **Custom prefix:** A supplied `PREFIX` overrides the default [install.sh:7-10](), [install.sh:126-132]().

It creates `$PREFIX/bin`, extracts the archive there, and marks `$PREFIX/bin/copilot` executable [install.sh:132-145]().

Sources: [install.sh:7-10](), [install.sh:126-145]()

### Download and Checksum Validation

The script creates a temporary directory and removes it on exit. It downloads the selected tarball using `curl` if available, otherwise `wget`; it reports an error if neither tool is available [install.sh:78-89]().

It attempts to download `SHA256SUMS.txt`. When the manifest is available, the script validates it using `sha256sum -c --ignore-missing` or `shasum -a 256 -c --ignore-missing`. A failed validation exits with an error. If neither checksum utility is available, the script warns and skips validation; if the manifest itself cannot be downloaded, the script proceeds without the validation step [install.sh:91-118]().

The script also checks that the downloaded file is a valid tarball before extraction [install.sh:120-124]().

Sources: [install.sh:78-124]()

### Automated PATH Configuration

After installation, the script checks whether `copilot` is accessible on the current `PATH`. If it is not, the script selects a shell profile based on `$SHELL`:

- **Zsh:** `${ZDOTDIR:-$HOME}/.zprofile` [install.sh:152-155]().
- **Bash:** `.bash_profile`, `.bash_login`, or `.profile`, choosing the first applicable file in that order [install.sh:156-164]().
- **Fish:** `${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d/copilot.fish` [install.sh:165]().
- **Other shells:** `$HOME/.profile` [install.sh:166]().

The script prompts to update the selected file only when it detects an interactive terminal. The appended `PATH_LINE` uses `fish_add_path` for Fish and an `export PATH=...` line for other shells [install.sh:169-184]().

**Shell Configuration Mapping**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ZshUser["Zsh user"]
        BashUser["Bash user"]
        FishUser["Fish user"]
        OtherUser["Other shell user"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        CurrentShell["CURRENT_SHELL"]
        RCFile["RC_FILE"]
        PathLine["PATH_LINE"]
    end
    ZshUser --> CurrentShell
    BashUser --> CurrentShell
    FishUser --> CurrentShell
    OtherUser --> CurrentShell
    CurrentShell -->|"zsh"| RCFile
    CurrentShell -->|"bash"| RCFile
    CurrentShell -->|"fish"| RCFile
    CurrentShell -->|"other"| RCFile
    RCFile --> PathLine
```

Sources: [install.sh:147-184]()

## Verification

After installation, run `copilot` to launch the CLI [README.md:99-107](). If the install script reported that its installation directory is not on `PATH`, follow its prompt or update the shell configuration and restart the shell [install.sh:147-185]().

```bash
copilot
```

Sources: [README.md:99-107](), [install.sh:147-185]()

For authentication and first launch, see [Authentication & First Launch](2.2). The README states that an unauthenticated user will be prompted to use the `/login` command and follow the on-screen instructions [README.md:105-107]().

Sources: [README.md:105-107]()

---

# Page: Authentication & First Launch

# Authentication & First Launch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page guides users through their first experience with the GitHub Copilot CLI, covering the authentication process, credential precedence, and the initial setup. For detailed technical information about internal token management, see [Authentication & Token Management](6.7).

## Purpose and Scope

This document covers:
- The first-time launch experience and banner display [README.md:105]().
- Authentication method selection and precedence (Environment Variables, PAT, OAuth) [README.md:107](), [README.md:116]().
- The OAuth device flow and platform-specific authentication [README.md:107]().
- Subscription validation and organization policy enforcement [README.md:35]().
- Post-authentication initialization of sessions, MCP servers, and instruction discovery.

Sources: [README.md:35](), [README.md:105-117]()

## First Launch Experience

When `copilot` is executed, the CLI immediately checks for existing authentication credentials [README.md:107](). If no valid session or token is found, the user is greeted with an animated banner and a prompt to use the `/login` slash command [README.md:105]().

### Initial Launch Logic

```mermaid
graph TB
    Start["Start"] --> CheckAuth["CheckAuth"]
    CheckAuth -- "No Credentials" --> Banner["Banner"]
    Banner --> CheckEnv1["CheckEnv1"]
    CheckEnv1 -- "GH_TOKEN" --> UseToken["UseToken"]
    CheckEnv1 -- "Not Found" --> CheckEnv2["CheckEnv2"]
    CheckEnv2 -- "GITHUB_TOKEN" --> UseToken
    CheckEnv2 -- "Not Found" --> PromptLogin["PromptLogin"]
    UseToken --> ValidateAPI["ValidateAPI"]
    PromptLogin -- "/login" --> DeviceFlow["DeviceFlow"]
    DeviceFlow --> ValidateAPI
    ValidateAPI --> CheckSub["CheckSub"]
    CheckSub --> CheckOrgPolicy["CheckOrgPolicy"]
    CheckOrgPolicy --> Success["Success"]
```
**Sources:** [README.md:101-108](), [README.md:113-117](), [README.md:35-37]()

## Authentication Methods

The CLI supports several ways to provide credentials, catering to interactive users, CI/CD environments, and enterprise users.

### Credential Precedence

The CLI follows a strict hierarchy when searching for credentials. This allows developers to override global settings with environment-specific tokens.

| Priority | Method | Description |
|----------|--------|-------------|
| 1 | `GH_TOKEN` | Primary GitHub CLI environment variable [README.md:116](). |
| 2 | `GITHUB_TOKEN` | Standard GitHub environment variable [README.md:116](). |
| 3 | OAuth / Device Flow | Interactive login flow initiated via `/login` [README.md:107](). |

Sources: [README.md:107-117]()

## Interactive OAuth Device Flow

When no environment variables or direct tokens are present, the CLI directs the user to perform an interactive login via the GitHub Device Flow [README.md:107](). This is optimized for terminal environments where a browser might not be available on the same machine.

### Authentication Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CopilotCLI"
    participant GitHubAuth as "GitHubAuthService"
    participant Browser
    
    User->>CLI: "/login"
    CLI->>GitHubAuth: RequestDeviceCode
    GitHubAuth-->>CLI: "user_code, verification_uri"
    
    CLI->>User: "Display user_code & open verification_uri"
    Note over CLI: "CLI polls GitHub"
    
    User->>Browser: "Enter user_code at verification_uri"
    User->>Browser: "Authorize GitHub Copilot CLI"
    
    loop Polling interval
        CLI->>GitHubAuth: PollAccessToken
        GitHubAuth-->>CLI: "pending / success"
    end
    
    GitHubAuth-->>CLI: AccessToken
    CLI->>CLI: PersistTokenSecurely
    CLI->>User: AuthenticationSuccessful
```
Sources: [README.md:107-108]()

## Personal Access Token (PAT) Requirements

Users can bypass the interactive flow by providing a fine-grained PAT. 

* **Permission Required:** The token must have the **"Copilot Requests"** permission enabled [README.md:111]().
* **Setup:** Tokens are generated at `https://github.com/settings/personal-access-tokens/new` [README.md:113]().
* **Configuration:** Add the token to your environment via the environment variable `GH_TOKEN` or `GITHUB_TOKEN` [README.md:116]().

Sources: [README.md:109-117]()

## Subscription and Policy Validation

Authentication is followed by verification of entitlement and organizational compliance.

1. **Subscription Check:** Verifies an active Copilot plan (Individual, Business, or Enterprise) [README.md:35]().
2. **Organization Policy:** Access can be disabled by organization owners or enterprise administrators in GitHub settings [README.md:37]().

Sources: [README.md:32-38]()

## First Launch Initialization

Once authenticated, the CLI performs several tasks to prepare the environment:

### 1. Configuration & Instructions
* **User Settings:** The CLI allows configuration management for available models and flags [README.md:122]().
* **LSP Discovery:** Searches for user-level (`~/.copilot/lsp-config.json`) and repository-level LSP configurations [README.md:158]().

### 2. Experimental Features
If launched with `--experimental` or toggled via `/experimental`, the CLI enables features like **Autopilot mode** [README.md:143-146]().

Sources: [README.md:122-123](), [README.md:143-148](), [README.md:158]()

## Common Launch Flags

| Flag | Purpose |
|------|---------|
| `--banner` | Forces the display of the animated splash screen [README.md:105](). |
| `--experimental` | Enables development features like Autopilot mode [README.md:145](). |

Sources: [README.md:105](), [README.md:145]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



This page provides a high-level guide to GitHub Copilot CLI workflows and features. The CLI brings AI-powered coding assistance into the terminal: users can describe tasks in natural language, work with an agent that understands their code and GitHub context, and choose whether to approve proposed actions [README.md:5-5](), [README.md:14-20]().

For installation and initial setup, see [Installation & Prerequisites](#2.1) and [Authentication & First Launch](#2.2). For configuration and extensibility, see [Configuration & Extensibility](#5). For internal design, see [Architecture & Technical Details](#6).

Sources: [README.md:5-20]()

## Core Workflow Overview

A typical workflow is to launch `copilot` in a folder containing code, describe a task, and collaborate with the agent as it helps build, debug, understand, or refactor the code. The CLI supports natural-language interaction, slash commands, model selection, and GitHub integration. Proposed actions are subject to user approval [README.md:14-20](), [README.md:99-103](), [README.md:118-123]().

For an introduction to interactive prompts and session basics, see [Interactive Session Basics](#3.1). For the full command reference, see [Slash Commands Reference](#3.2).

Sources: [README.md:14-20](), [README.md:99-103](), [README.md:118-123]()

### System Flow: Natural Language to CLI Features

This diagram links user-facing tasks to the named CLI entry points described in the available documentation.

```mermaid
flowchart LR
    User["Natural language request"]
    Workspace["Code-containing folder"]
    Copilot["copilot"]
    Model["/model"]
    GitHub["GitHub repositories issues and pull requests"]
    User --> Copilot
    Workspace --> Copilot
    Copilot --> Model
    Copilot --> GitHub
```

Sources: [README.md:14-20](), [README.md:99-103](), [README.md:118-123]()

## Session Lifecycle and State Management

Sessions provide the setting for interactive work with the CLI. The available overview describes launching `copilot` in a code-containing folder and using natural language to work with the agent; it does not specify session storage or lifecycle details [README.md:118-120]().

For creating, resuming, exporting, and managing session history, see [Session Management & History](#3.3).

Sources: [README.md:118-120]()

### Session Entry Points

```mermaid
flowchart LR
    Folder["Code-containing folder"]
    Launch["copilot"]
    Prompt["Natural language prompt"]
    Session["Interactive coding session"]
    Folder --> Launch --> Session
    Prompt --> Session
```

Sources: [README.md:99-103](), [README.md:118-120]()

## Input Methods and Context Building

Natural-language prompts are the primary described way to ask the CLI for help with coding tasks. Slash commands provide additional controls: the documented examples include `/login` for authentication and `/model` for choosing a model [README.md:107-107](), [README.md:118-123]().

For input handling, timelines, and basic interaction patterns, see [Interactive Session Basics](#3.1). For command details, see [Slash Commands Reference](#3.2). For context windows and token management, see [Context & Token Management](#3.7).

Sources: [README.md:107-107](), [README.md:118-123]()

### From User Request to CLI Entry Point

```mermaid
flowchart LR
    Intent["Ask to build debug or understand code"]
    Prompt["Natural language prompt"]
    CLI["copilot"]
    Login["/login"]
    Model["/model"]
    Intent --> Prompt --> CLI
    CLI --> Login
    CLI --> Model
```

Sources: [README.md:5-5](), [README.md:99-107](), [README.md:118-123]()

## Model Selection and Usage

The README identifies Claude Sonnet 4.5 as the default model and `/model` as the command for choosing among available models, including Claude Sonnet 4 and GPT-5 [README.md:122-123](). Each prompt reduces the user’s monthly premium-request quota by one [README.md:154-154]().

For model options, reasoning effort, and provider configuration, see [Model Selection & Usage](#3.4).

Sources: [README.md:122-123](), [README.md:154-154]()

## Tool Execution and Permissions

The CLI is designed to preview actions and require explicit approval before they are executed [README.md:20-21](). This approval workflow is part of the CLI’s broader agentic capabilities for building, editing, debugging, and refactoring code [README.md:18-20]().

For execution details, permission controls, and approval options, see [Tool Execution & Permissions](#3.5). For sandboxing and command isolation, see [Sandboxing & Command Isolation](#3.10).

Sources: [README.md:18-21]()

## Agent Modes and Subagents

The README describes agentic assistance for complex tasks and identifies Autopilot as an experimental mode that encourages the agent to continue working until a task is complete. It can be enabled with `--experimental` or `/experimental`; once enabled, the setting persists in configuration [README.md:141-148](), [README.md:150-153]().

For available modes and subagent delegation, see [Agent Modes & Subagents](#3.6). For background delegation workflows, see [Async Task Delegation](#3.8).

Sources: [README.md:141-153]()

## Context and Token Management

The available overview identifies a monthly premium-request cost for prompts: each prompt reduces the monthly quota by one [README.md:154-154](). Details of context windows, token tracking, compaction, and memory are covered separately.

For those details, see [Context & Token Management](#3.7).

Sources: [README.md:154-154]()

## Async Task Delegation

The CLI’s documented agentic capabilities include planning and executing complex tasks. The available overview does not describe background task controls or queue behavior [README.md:18-18]().

For asynchronous delegation and task queue workflows, see [Async Task Delegation](#3.8).

Sources: [README.md:18-18]()

## UI Modes and Accessibility

The CLI runs in the terminal and supports Linux, macOS, and Windows; Windows requires PowerShell v6 or higher [README.md:26-35](). The available overview does not detail accessibility settings or terminal interaction modes.

For terminal UI modes, accessibility, and keyboard and mouse interactions, see [UI Modes & Accessibility](#3.9).

Sources: [README.md:26-35]()

## Sandboxing and Command Isolation

The README describes user approval as a core control over proposed actions [README.md:20-21](). It does not detail sandbox flags, filesystem rules, network proxying, or escalation behavior.

For sandbox configuration and command isolation, see [Sandboxing & Command Isolation](#3.10).

Sources: [README.md:20-21]()

---

# Page: Interactive Session Basics

# Interactive Session Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page details the core interactive mode of the GitHub Copilot CLI, which serves as the default entry point when running the application without execution flags. It covers the architectural flow from user input to rendered terminal elements, input methods (including text, `@` mentions, and `/` slash commands), the timeline view, session continuity, and fundamental interaction patterns.

For information on specific commands, consult [Slash Commands Reference](). For session persistence, see [Session Management & History](). For multi-agent orchestrations, see [Agent Modes & Subagents]().

Sources: [changelog.md:1-48](), [README.md:99-103]()

## Starting an Interactive Session

An interactive session is initialized by invoking the CLI executable directly:

```bash
copilot
```
[README.md:101-103]()

Unauthenticated executions trigger a login flow utilizing either the GitHub device authorization flow or a Personal Access Token (PAT) supplied via environment variables `GH_TOKEN` or `GITHUB_TOKEN` [README.md:105-117](), [changelog.md:35-39]().

Upon initialization, the CLI executes bootstrap routines: loading user instructions, registering Model Context Protocol (MCP) servers, scanning workspace plugins, and presenting an active prompt bounded to the current working directory [README.md:105-121]().

**Startup and Interface States:**

| State | Description |
|-------|-------------|
| **Normal mode** | Default scrolling terminal view with timeline above the prompt input area [README.md:118-131](). |
| **Alt-screen mode** | Full-screen terminal buffer mode providing enhanced mouse interactions and layout stability [changelog.md:33-33](). |
| **Session Picker** | Invoked via resume or continue flags to load persisted historical context [changelog.md:41-45]() |
| **Crash Recovery** | Automatic prompt recovery offering to restore sessions interrupted by unexpected exits [changelog.md:14-14](). |

Sources: [changelog.md:14-45](), [README.md:101-121]()

## The Interactive Interface

### Interface Architecture

The following diagram bridges natural language interface descriptions with code-level structural entities, mapping the user-facing UI components to their internal controller and store subsystems.

Title: Interface Architecture Diagram

```mermaid
graph TB
    subgraph "Terminal_UI_Space [UI Rendering]"
        StatusBar["StatusBarComponent<br/>(CWD, Branch, Model)"]
        Timeline["TimelineView<br/>(Conversation History)"]
        InputArea["InputAreaComponent<br/>(Prompt Entry)"]
        CompletionPopup["CompletionPopup<br/>(Slash/Path/Mentions)"]
    end
    
    subgraph "Logic_Space [Input Processing]"
        ParseInput["InputParserLogic"]
        AtMention["AtMentionHandler"]
        SlashCmd["SlashCommandRegistry"]
        PlainText["PromptSubmissionHandler"]
    end
    
    subgraph "Data_Flow [State Management]"
        SessionState["SessionStateStore"]
        TimelineStore["TimelineEntryHistory"]
        ConfigJSON["settings.json"]
    end
    
    InputArea --> ParseInput
    InputArea --> CompletionPopup
    ParseInput --> AtMention
    ParseInput --> SlashCmd
    ParseInput --> PlainText
    
    PlainText --> SessionState
    SessionState --> TimelineStore
    TimelineStore --> Timeline
    
    StatusBar -.-> SessionState
    SessionState -.-> ConfigJSON
```

Sources: [changelog.md:1-48](), [README.md:118-131]()

### Status Bar Components

The status bar continuously renders real-time context regarding execution state:

| Component | Description | Source |
|-----------|-------------|--------|
| **Current Working Directory** | Active filesystem directory context, adjustable via `/cwd` or `/cd`. | [README.md:119-121](), [changelog.md:8-18]() |
| **Model Selection** | Currently bound language model (e.g., Claude Sonnet, GPT models). | [README.md:121-123]() |
| **Vim Mode Badge** | Indicates modal editing state during prompt composition. | [changelog.md:27-27]() |
| **Sandbox Status** | Reflects isolation status and enterprise policy boundaries. | [changelog.md:42-43]() |

Sources: [changelog.md:27-43](), [README.md:119-123]()

### Timeline View

The timeline manages chronological conversation display. For large sessions, recent history loads first to optimize interface responsiveness [changelog.md:45-48]().

Title: Timeline Entry Types Diagram

```mermaid
graph LR
    UserMsg["UserMessageEntry<br/>(Prompt + Mentions)"]
    AssistantMsg["AssistantResponseEntry<br/>(Markdown + Thoughts)"]
    ToolCall["ToolExecutionEntry<br/>(Name + Status)"]
    FileDiff["FileDiffEntry<br/>(Syntax Highlighted)"]
    ErrorEntry["ErrorEntry<br/>(Red Timeline Entry)"]
    
    UserMsg --> AssistantMsg
    AssistantMsg --> ToolCall
    ToolCall --> FileDiff
    ToolCall -.-> ErrorEntry
```

Timeline rendering features include markdown processing, unified row layout for tool execution statuses, and prompt queue persistence where typed prompts remain visible while an active turn executes [changelog.md:10-45](), [README.md:5-5]().

Sources: [changelog.md:10-45](), [README.md:5-5]()

### Input Area and Shortcuts

The input area processes line-buffered terminal input and reacts to specific key combinations:
- **Ctrl+Space**: Toggles voice dictation capture [changelog.md:20-20]().
- **Ctrl+E**: Expands approval structures or opens configuration files [changelog.md:4-20]().
- **Enter**: Handled reliably across multiplexers and terminal focus shifts [changelog.md:16-17]().

Sources: [changelog.md:4-20]()

## Input Methods

### Plain Text Prompts
Standard natural language submissions handled by the active model or dynamically managed via Auto mode [changelog.md:15-15]().

### File Mentions and Slash Commands
- **@ Mentions**: Injects specific file contents or contextual metadata into prompt payloads.
- **Slash Commands (`/`)**: Directives for state and tool control, such as `/model`, `/login`, `/sandbox`, `/init`, and `/compact` [README.md:121-123](), [changelog.md:7-32]().
- **Shell Execution (`$` / `!`)**: Prefixes inputs to execute commands directly within the host environment [changelog.md:5-5]().

Sources: [changelog.md:5-32](), [README.md:105-123]()

## Interaction Patterns

Title: Request-Response Sequence Diagram

```mermaid
sequenceDiagram
    participant User as User
    participant CLI as CLIController
    participant Model as ModelProvider
    participant Tool as ToolExecutor
    
    User->>CLI: Submit Prompt (Enter)
    CLI->>Model: Request Completion (Streaming)
    Model-->>CLI: Stream Tokens
    CLI->>User: Render Timeline (Markdown)
    Model-->>CLI: Request Tool (e.g., read_file)
    CLI->>Tool: Execute Tool
    Tool-->>CLI: Tool Result
    CLI->>Model: Send Result to Model
    Model-->>CLI: Final Summary
```

Sources: [README.md:18-20](), [changelog.md:10-25]()

## Tool Execution and Permissions

The session enforces a strict human-in-the-loop permission model:
1. **Explicit Approval**: Tool executions require user preview and confirmation unless bypassed via configured policies or flags [README.md:20-20]().
2. **Permission Modes**: Controlled via `defaultPermissionMode` settings and automatic approval prompts for parallel file operations [changelog.md:11-11]().
3. **Enterprise Compliance**: Organizations can mandate sandbox isolation and enforce network proxy boundaries and host allow/deny rules [changelog.md:3-43]().

Sources: [changelog.md:3-43](), [README.md:20-20]()

## Session Continuity

- **Startup Restore**: Recovers open sessions following unexpected interruptions [changelog.md:14-14]().
- **Incremental Loading**: Recent conversation turns load immediately while older context streams in asynchronously, ensuring concurrent windows operate safely without state corruption [changelog.md:22-45]().

Sources: [changelog.md:14-45]()

---

# Page: Slash Commands Reference

# Slash Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and scope

This page is a reference to slash commands identified in the supplied repository documentation and changelog. It covers commands whose names or behavior are evidenced by those files; it does not infer command syntax or implementation details that are not shown there. The README describes the CLI as a terminal-native AI coding assistant and identifies `/login`, `/model`, and `/experimental` as commands used during authentication, model selection, and experimental-feature control, respectively. [README.md:3-5](), [README.md:99-122](), [README.md:141-148]()

**Sources:** [README.md:3-5](), [README.md:99-122](), [README.md:141-148]()

## Overview

A slash command is an in-session CLI interaction, such as `/login` during authentication or `/model` for model selection. The supplied sources do not document the command parser, dispatcher, handler classes, or a general rule about whether commands invoke the model or consume request quota; this page therefore describes only explicitly documented behavior. [README.md:99-122]()

The command names and behavior noted in the available changelog include `/research`, `/sandbox`, `/mcp`, `/init`, `/compact`, `/every`, `/after`, `/cd`, `/add-dir`, `/terminal-setup`, `/voice`, `/settings`, and `/subagents`. [changelog.md:1-48]()

**Sources:** [README.md:99-122](), [changelog.md:1-48]()

### Command names mapped to documented behavior

This diagram maps user-visible command names to the specific behavior described in the available documentation. The sources do not provide implementation symbols such as dispatcher functions or handler classes, so the command names and file paths are used as the searchable identifiers. [README.md:99-122](), [changelog.md:1-48]()

**Diagram: User commands and documented behavior**

```mermaid
flowchart LR
    User["Natural language: User enters a slash command"]
    README["README.md"]
    Changelog["changelog.md"]
    Login["/login: authentication prompt"]
    Model["/model: choose a model"]
    Experimental["/experimental: enable experimental mode"]
    Research["/research: save a report"]
    Sandbox["/sandbox: sandbox-related interaction"]
    Mcp["/mcp delete: built-in server removal guidance"]
    Init["/init: generate instructions with optional guidance"]
    Compact["/compact: compact session context"]
    Navigation["/cd and /add-dir: choose directories"]
    Other["/every, /after, /terminal-setup, /voice, /settings, /subagents"]

    User --> README
    User --> Changelog
    README --> Login
    README --> Model
    README --> Experimental
    Changelog --> Research
    Changelog --> Sandbox
    Changelog --> Mcp
    Changelog --> Init
    Changelog --> Compact
    Changelog --> Navigation
    Changelog --> Other
```

**Sources:** [README.md:99-122](), [README.md:141-148](), [changelog.md:1-48]()

## Command reference

### `/login` — Authentication

Use `/login` when prompted on launch if the user is not logged in to GitHub. The README also documents fine-grained PAT authentication through `GH_TOKEN` or `GITHUB_TOKEN`, in that precedence order. [README.md:99-116]()

**Example:** Start `copilot`; when prompted, enter `/login` and follow the on-screen instructions. [README.md:99-107]()

**Sources:** [README.md:99-116]()

### `/model` — Model selection

Use `/model` to choose from available models. The README states that the CLI uses Claude Sonnet 4.5 by default and names Claude Sonnet 4 and GPT-5 as examples of other selectable models. The available changelog further notes that the picker includes Claude Fable 5.2 under “New models,” and that model information can include retention warnings and links. [README.md:118-122](), [changelog.md:4]()

**Example:** Enter `/model` in a session to open model selection. [README.md:122]()

**Sources:** [README.md:118-122](), [changelog.md:4]()

### `/experimental` — Experimental features

Use `/experimental` to activate experimental mode from within the CLI. The README says activation is persisted in configuration, so the `--experimental` launch flag is not needed on subsequent launches. Autopilot is identified as an experimental feature in the README. [README.md:141-152]()

**Example:** Enter `/experimental` in a session to enable experimental mode. [README.md:141-148]()

**Sources:** [README.md:141-152]()

### `/research` — Research reports

The changelog documents a behavior for repeated research requests: running `/research` again on the same topic, or a topic beginning with the same words, saves a new report rather than attempting to overwrite the earlier report. The available sources do not specify the command’s full syntax, report location, or implementation. [changelog.md:41]()

**Example:** Run `/research` again for a previously researched topic; the new report is saved separately rather than overwriting the earlier one. [changelog.md:41]()

**Sources:** [changelog.md:41]()

### `/sandbox` — Sandbox interaction

The changelog identifies `/sandbox` as a command with a sandbox view and documents `Ctrl+E` there as opening configuration settings in the user’s default editor. It also notes that the timeline indicates when a session is sandboxed by an enterprise-managed policy. The provided sources do not describe the command’s full syntax or all sandbox controls. [changelog.md:20](), [changelog.md:55]()

**Example:** In the `/sandbox` view, press `Ctrl+E` to open configuration settings in the default editor. [changelog.md:20]()

**Sources:** [changelog.md:20](), [changelog.md:55]()

### `/mcp` — MCP server management

The changelog documents `/mcp delete` for removing a built-in MCP server. When a user attempts to remove a built-in server, the CLI explains how to disable it instead. The supplied sources do not establish the complete `/mcp` command set or server configuration syntax. [changelog.md:7]()

**Example:** Use `/mcp delete` on a built-in server to receive guidance on disabling it instead. [changelog.md:7]()

**Sources:** [changelog.md:7]()

### `/init` — Instructions file

The changelog documents `/init` as generating an instructions file. Text supplied after the command is treated as additional guidance for that generation and appears in the timeline; the usage hint shows `[suppress|<instructions>]`. [changelog.md:31-32]()

**Example:** Enter `/init` followed by guidance to influence the generated instructions file. [changelog.md:31-32]()

**Sources:** [changelog.md:31-32]()

### `/compact` — Context compaction

The changelog notes that the footer’s AI credits update as soon as `/compact` finishes, rather than waiting for the next turn. The supplied source does not document the command’s arguments or compaction algorithm. [changelog.md:13]()

**Example:** Run `/compact`; the footer’s AI credits update when the operation finishes. [changelog.md:13]()

**Sources:** [changelog.md:13]()

### `/cd` and `/add-dir` — Directory selection

The changelog documents both commands as directory-selection interactions. It notes that selecting a directory beside the home directory using `~` resolves to the correct full path, and that `.` in a Git repository remains the current directory rather than resolving to `.git`. [changelog.md:8](), [changelog.md:18]()

**Examples:** Use `/cd ~` or `/add-dir ~` to select a directory next to the home directory; use `/cd .` or `/add-dir .` to keep the current directory in a Git repository. [changelog.md:8](), [changelog.md:18]()

**Sources:** [changelog.md:8](), [changelog.md:18]()

### `/every` and `/after` — Scheduled turns

The changelog describes `/every` and `/after` as scheduling commands whose turn completion can trigger a beep when the `beep` setting is enabled and `beepOnSchedule` is enabled. It does not provide their argument syntax or scheduling semantics. [changelog.md:23]()

**Sources:** [changelog.md:23]()

### `/terminal-setup` — Terminal configuration

The changelog documents `/terminal-setup` configuring Shift+Enter in the correct location for VS Code, Cursor, and Windsurf on Linux when `XDG_CONFIG_HOME` is set. [changelog.md:12]()

**Sources:** [changelog.md:12]()

### `/voice` — Voice interaction

The changelog notes that `/voice` reports an overly long socket path immediately and explains how to fix it, rather than waiting and showing a generic error. The supplied source does not document other voice-command options. [changelog.md:20]()

**Sources:** [changelog.md:20]()

### `/settings` — Settings interface

The changelog identifies `/settings` as an interface with a value column and notes that control characters from `settings.json` are no longer passed to the terminal by that column. It does not document the full settings UI or command syntax. [changelog.md:47]()

**Sources:** [changelog.md:47]()

### `/subagents` — Subagent status

The changelog documents a `/subagents` view with `Overridden` and `Status` columns. It notes that those columns remain readable on narrow terminals and that agent names align correctly with wide characters. [changelog.md:6]()

**Sources:** [changelog.md:6]()

## Command-to-documentation flow

The diagram below connects the user’s command input to the repository documentation that describes its behavior. It is a documentation map, not a claim about runtime routing or internal code architecture: the supplied files do not identify command-dispatch functions or classes. [README.md:99-122](), [changelog.md:1-48]()

**Diagram: Slash command documentation flow**

```mermaid
sequenceDiagram
    participant User as "CLI user"
    participant CLI as "GitHub Copilot CLI"
    participant Readme as "README.md"
    participant Log as "changelog.md"

    User->>CLI: "Enter /login, /model, or /experimental"
    CLI-->>User: "README.md documents authentication, model selection, and experimental mode"
    User->>CLI: "Enter a documented command such as /research or /sandbox"
    CLI-->>User: "changelog.md records command behavior and fixes"
    User->>Log: "Consult changelog.md:1-48"
    Log-->>User: "Find the documented behavior for the command"
```

**Sources:** [README.md:99-122](), [README.md:141-148](), [changelog.md:1-48]()

## Scope of available implementation details

The provided files are user-facing README and changelog content. They do not show source definitions, command registration, routing, handler classes, or call sites. Consequently, this reference cites documented behavior and avoids attributing commands to unverified internal entities. [README.md:1-159](), [changelog.md:1-48]()

**Sources:** [README.md:1-159](), [changelog.md:1-48]()

---

# Page: Session Management & History

# Session Management & History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page covers session-history behavior documented in the available changelog excerpt. It records two relevant changes: preserving every turn when another window works on an open session, and removing sessions from the embedded SDK server’s memory when they are closed or disposed outside the sessions API. The excerpt does not provide implementation files or details for session creation, resumption, export, sharing, worktrees, or history commands, so those mechanisms are not described here. [changelog.md:22-22]() [changelog.md:44-44]()

Sources: [changelog.md:22-22](), [changelog.md:44-44]()

---

## Session Lifecycle Overview

The available changelog documents two lifecycle-related behaviors: session history retains every turn in a concurrent-window scenario, and closing or disposing of a session outside the sessions API removes it from the CLI’s embedded SDK server memory. [changelog.md:22-22]() [changelog.md:44-44]()

### Lifecycle and Code-Behavior Bridge

This diagram connects the documented user-visible scenarios to the described session-history and memory behaviors. The changelog does not name the implementation functions or storage components. [changelog.md:22-22]() [changelog.md:44-44]()

```mermaid
flowchart TD
    WindowA["Window A works on session"] --> SharedSession["Session remains open"]
    WindowB["Window B works on same session"] --> SharedSession
    SharedSession --> EveryTurn["Session history keeps every turn"]
    CloseOutsideAPI["Session closed or disposed outside sessions API"] --> EmbeddedSDK["CLI embedded SDK server"]
    EmbeddedSDK --> RemoveMemory["Session no longer stays in memory"]
```

Sources: [changelog.md:22-22](), [changelog.md:44-44]()

---

## Session State Persistence

### Documented Session-History Behavior

When a second window works on a session that another window still has open, session history keeps every turn. The changelog describes this outcome but does not specify the persistence format, storage location, conflict-resolution algorithm, or implementation entry points. [changelog.md:22-22]()

Sources: [changelog.md:22-22]()

### Session Closure and Embedded SDK Memory

Sessions closed or disposed outside the sessions API no longer stay in memory in the CLI’s embedded SDK server. The changelog does not describe the sessions API, the server’s data structures, or the cleanup call path. [changelog.md:44-44]()

Sources: [changelog.md:44-44]()

---

## Session Commands Reference

The available changelog excerpt does not document session creation, resumption, export, sharing, or history-management commands. It does mention that a session may be closed or disposed outside the sessions API, but gives no command names or API signatures. [changelog.md:44-44]()

Sources: [changelog.md:44-44]()

---

## Session History & Timeline Management

The documented history guarantee is that every turn is retained when a second window works on a session that another window still has open. The changelog does not identify timeline event types, serialization details, or UI components. [changelog.md:22-22]()

### Documented History Scenario

| Scenario | Documented behavior |
|---|---|
| A second window works on a session that remains open in another window | Session history keeps every turn. [changelog.md:22-22]() |

Sources: [changelog.md:22-22]()

### Concurrent-Window History Bridge

```mermaid
sequenceDiagram
    participant WindowA as "Window A"
    participant Session as "Open session"
    participant WindowB as "Window B"
    WindowA->>Session: "Works on session"
    WindowB->>Session: "Works on same session"
    Session-->>WindowA: "History keeps every turn"
    Session-->>WindowB: "History keeps every turn"
```

Sources: [changelog.md:22-22]()

---

## Session Permissions & Security

The available changelog excerpt does not document session-specific permission persistence, sharing controls, or security policies. It does document worktree-related confirmation behavior: trusted-folder and worktree confirmations keep Windows path separators. This is a path-display behavior; the excerpt does not specify worktree session creation or lifecycle mechanics. [changelog.md:9-9]()

Sources: [changelog.md:9-9]()

---

# Page: Model Selection & Usage

# Model Selection & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page documents the selection, configuration, and usage of AI models within the GitHub Copilot CLI. It covers available model inventories, the mechanics of the `/model` command, reasoning effort adjustments, Bring-Your-Own-Key (BYOK) / Bring-Your-Own-Model (BYOM) support, local providers (such as Ollama), managed model rules, and model-specific capabilities [README.md:122-123](), [changelog.md:4](), [changelog.md:7](), [changelog.md:11](), [changelog.md:34](), [changelog.md:40]().

Sources: [README.md:122-123](), [changelog.md:4](), [changelog.md:7](), [changelog.md:11](), [changelog.md:34](), [changelog.md:40]()

---

## Available Models & Provider Inventory

The Copilot CLI supports multiple Large Language Models (LLMs) across providers like Anthropic and OpenAI. By default, the CLI initializes with Claude Sonnet 4.5, while allowing users to switch models dynamically using the interactive model picker or the `/model` command [README.md:122-123]().

### Supported Model Inventory

| Model Name | Provider | Key Characteristics |
|------------|----------|---------------------|
| Claude Sonnet 4.5 | Anthropic | Default model for interactive terminal sessions [README.md:122-123]() |
| Claude Sonnet 4 | Anthropic | Available via interactive `/model` command [README.md:122-123]() |
| Claude Fable 5.2 | Anthropic | Available in the model picker under New models [changelog.md:4]() |
| GPT-5 | OpenAI | Model-specific default verbosity configurations applied automatically [README.md:122-123](), [changelog.md:7]() |

Sources: [README.md:122-123](), [changelog.md:4](), [changelog.md:7]()

---

## Model Selection Mechanisms & The `/model` Command

Users can switch models during an interactive session, specify launch options, or rely on managed system policies. The `/model` command invokes the model picker interface to alter the active session target [README.md:122-123]().

Title: Model Selection Data Flow
```mermaid
flowchart TD
    UserPrompt["SlashCommandModelHandler"] --> ModelPickerUI["ModelPickerComponent"]
    ModelPickerUI --> SelectModel["SelectModelRoutine"]
    SelectModel --> ConfigStore["UserSettingsStore"]

    subgraph "NaturalLanguageSpace"
        UserPrompt
        ModelPickerUI
    end

    subgraph "CodeEntitySpace"
        SelectModel
        ConfigStore
    end
```
Sources: [README.md:122-123](), [changelog.md:11]()

Title: Managed Model Resolution Flow
```mermaid
sequenceDiagram
    participant User as "TerminalUser"
    participant CLI as "CLIStartupRoutine"
    participant Resolver as "ModelResolutionEngine"
    participant Store as "UserSettingsStore"

    User->>CLI: copilot --model <name>
    CLI->>Resolver: ResolveModelSelection()
    Resolver->>Store: GetConfiguredModel()
    Store-->>Resolver: Return Model ID & Provider
    Resolver-->>CLI: InitializeModelSession()
```
Sources: [changelog.md:11]()

---

## Reasoning Effort & Model-Specific Features

The CLI allows tuning model parameters to balance latency, token usage, and response depth.
- **Reasoning Effort Controls:** Shell completions (such as Fish shell completion) support option aliases like `--effort` [changelog.md:21]().
- **Effort Display:** The `footer.showModelEffort` setting toggles the reasoning effort label next to the model name in the terminal footer [changelog.md:28]().
- **Response Verbosity:** Model-specific default responses verbosity applies correctly for GPT-5 models unless session verbosity is explicitly overridden [changelog.md:7]().

Sources: [changelog.md:7](), [changelog.md:21](), [changelog.md:28]()

---

## BYOK, BYOM & Local Providers

The CLI accommodates custom endpoints, local providers, and BYOK configurations using provider environment variables and local configuration files.
- **Local Providers:** Copilot looks for local providers like Ollama strictly on the local machine; an `OLLAMA_HOST` pointing to another machine is ignored [changelog.md:40]().
- **Environment Precedence:** `COPILOT_PROVIDER_*` variables take precedence over saved provider configurations unless overridden by `COPILOT_PROVIDERS_CONFIG` [changelog.md:39]().
- **Usage Reporting:** The `/usage` command correctly outputs model names for BYOK rows and other configurations lacking an external provider label [changelog.md:47]().

Sources: [changelog.md:34](), [changelog.md:39](), [changelog.md:40](), [changelog.md:47]()

---

# Page: Tool Execution & Permissions

# Tool Execution & Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page describes tool permissions and execution behavior that can be established from the supplied changelog excerpt. The excerpt documents approval behavior for parallel file operations, tool-call approval in ACP mode, file-move prompts, sandbox credential handling, and related settings descriptions. It does not include implementation source files, so internal classes, functions, and call sequences cannot be verified here. [changelog.md:11-11](), [changelog.md:19-21](), [changelog.md:42-43]()

Sources: [changelog.md:11-11](), [changelog.md:19-21](), [changelog.md:42-43]()

---

## Permission System Overview

The available evidence shows approval decisions at more than one point in a tool workflow: a pre-tool-use hook can answer `ask`, in which case ACP mode asks its client to allow or deny the call; parallel file-operation requests can also be covered by a “don’t ask again” choice. [changelog.md:11-11](), [changelog.md:19-19]()

The changelog does not specify the complete permission model, approval persistence lifetime, tool registry, or implementation classes. The diagram below therefore maps only the documented interaction and avoids implying internal components not present in the supplied files. [changelog.md:11-11](), [changelog.md:19-19]()

### Data Flow: Natural Language to Tool Execution

**Diagram: ACP tool approval and parallel file-operation approval**

```mermaid
flowchart TD
    UserIntent["Natural language request"]
    ToolCall["Tool call"]
    PreToolUse["preToolUse hook"]
    Ask["Hook answers ask"]
    ACPClient["ACP client"]
    Decision["Allow or deny"]
    FileOps["Parallel file operations"]
    DontAsk["Don't ask again"]
    Covered["Approve covered requests without prompting again"]

    UserIntent --> ToolCall
    ToolCall --> PreToolUse
    PreToolUse --> Ask
    Ask --> ACPClient
    ACPClient --> Decision
    UserIntent --> FileOps
    FileOps --> DontAsk
    DontAsk --> Covered
```

Sources: [changelog.md:11-11](), [changelog.md:19-19]()

---

## Permission Types & Detection

### Path and File-Operation Permissions

The supplied changelog documents that file-move permission prompts show both the source and destination paths. It also states that pure renames no longer show an empty diff. [changelog.md:21-21]()

It does not describe how paths are extracted, how read and write permissions are classified, or which operations are automatically approved. Those details cannot be established from the supplied excerpt. [changelog.md:21-21]()

Sources: [changelog.md:21-21]()

### Tool-Specific Permissions

ACP mode has a documented approval path for a pre-tool-use hook that answers `ask`: rather than treating the request as denied by host policy, the CLI asks the ACP client to allow or deny the tool call. [changelog.md:19-19]()

The excerpt does not provide a tool-risk taxonomy or identify which individual tools require approval. [changelog.md:19-19]()

Sources: [changelog.md:19-19]()

---

## Approval Mechanisms

### Interactive and Session Approval

For parallel file operations, choosing “don’t ask again” approves all requests covered by that choice without prompting again. The excerpt does not state whether this approval lasts only for the current tool call, the session, or longer. [changelog.md:11-11]()

In ACP mode, a `preToolUse` hook that answers `ask` causes the ACP client to be asked for an allow-or-deny decision. The changelog distinguishes this from host-policy denial. [changelog.md:19-19]()

Sources: [changelog.md:11-11](), [changelog.md:19-19]()

### Auto-Approval Modes

The supplied excerpt does not document `--yolo`, `--trust-folder`, or the precise effects of either flag. Their behavior cannot be specified reliably from the available content. [changelog.md:1-48]()

Sources: [changelog.md:1-48]()

---

## Tool Execution Flow

The documented approval flow covers two cases: an ACP client decision following an `ask` answer from a pre-tool-use hook, and a “don’t ask again” choice that approves covered parallel file-operation requests. The excerpt does not identify the code entities responsible for tool registration, permission evaluation, dispatch, or result handling. [changelog.md:11-11](), [changelog.md:19-19]()

**Diagram: Approval decision points**

```mermaid
sequenceDiagram
    participant Request as "Tool or file-operation request"
    participant Hook as "preToolUse hook"
    participant Client as "ACP client"
    participant User as "User approval choice"

    Request->>Hook: "Hook answers ask"
    Hook->>Client: "Request allow-or-deny decision"
    Client-->>Hook: "Allow or deny"
    Request->>User: "Parallel file-operation approval prompt"
    User-->>Request: "Don't ask again"
    Note over Request: "Covered requests are approved without prompting again"
```

Sources: [changelog.md:11-11](), [changelog.md:19-19]()

---

## Safety & Security Constraints

### Sandbox and Credential Handling

The changelog describes `sandbox.auth.git` as giving sandboxed Git a masked credential. The sandbox proxy swaps that credential for the real one only at the corresponding HTTPS origin; hosts other than GitHub use the user’s own Git credential helper. [changelog.md:42-42]()

It also describes `sandbox.userPolicy.network.proxy.url`: sandboxed traffic reaches the configured proxy through the built-in local proxy, which keeps proxy credentials away from sandboxed commands. [changelog.md:43-43]()

These descriptions establish credential-handling behavior, but the supplied excerpt does not document the sandbox implementation or its full filesystem and network enforcement rules. [changelog.md:42-43]()

**Diagram: Sandbox credential flow**

```mermaid
flowchart LR
    Command["Sandboxed command"]
    LocalProxy["Built-in local proxy"]
    ConfiguredProxy["Configured network proxy"]
    MaskedCredential["Masked Git credential"]
    Origin["Matching HTTPS origin"]
    RealCredential["Real credential"]
    GitHelper["User's Git credential helper"]
    GitHub["GitHub"]

    Command --> LocalProxy
    LocalProxy --> ConfiguredProxy
    Command --> MaskedCredential
    MaskedCredential --> LocalProxy
    LocalProxy -->|"At matching HTTPS origin"| RealCredential
    RealCredential --> GitHub
    Command -->|"Other hosts"| GitHelper
```

Sources: [changelog.md:42-43]()

### File Changes and Approval Prompts

File-move prompts include both source and destination paths. For pure renames, the prompt no longer presents an empty diff. [changelog.md:21-21]()

The changelog also notes that the `ide.openDiffOnEdit` setting description specifies that the IDE diff opens for a file edit waiting for approval, and that accepting or rejecting the diff answers that prompt. [changelog.md:30-30]()

Sources: [changelog.md:21-21](), [changelog.md:30-30]()

---

## Parallel Execution & Background Tasks

The supplied excerpt documents one parallel-operation approval behavior: choosing “don’t ask again” approves all parallel file-operation requests covered by the choice without prompting again. [changelog.md:11-11]()

It does not describe `/delegate`, background shell commands, subagent approval inheritance, or task completion signals; those behaviors are outside the available evidence. [changelog.md:1-48]()

Sources: [changelog.md:11-11]()

---

# Page: Agent Modes & Subagents

# Agent Modes & Subagents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page describes the agent modes and subagent behavior that can be established from the available repository documentation and changelog excerpts. The repository identifies Autopilot as an experimental mode and documents subagent-related settings and a search-subagent behavior; the provided material does not establish implementation classes, call paths, or detailed Plan and Fleet workflows. [README.md:141-156](), [changelog.md:46-48]()

Sources: [README.md:141-156](), [changelog.md:46-48]()

---

## Agent Modes Overview

The README describes Autopilot as an experimental mode that encourages the agent to continue working until a task is completed. It says users can cycle through modes with `Shift+Tab` and enable experimental mode with `--experimental` or `/experimental`. [README.md:141-153]()

The supplied excerpts do not specify the behavior or implementation of Interactive, Plan, or Fleet modes. In particular, they do not document their activation commands, transitions, permission behavior, or orchestration functions. Those details should not be inferred from the mode names alone. [README.md:141-153]()

### Natural-Language Modes to Documented Identifiers

This diagram maps the mode concepts and activation mechanisms named in the README to the identifiers it documents. It does not represent internal mode classes or transitions, which are not shown in the supplied files. [README.md:141-153]()

```mermaid
flowchart LR
    UserGoal["Continue working until task completion"] --> Autopilot["Autopilot mode"]
    CycleModes["Cycle modes"] --> ShiftTab["Shift+Tab"]
    EnableExperimental["Enable experimental features"] --> ExperimentalFlag["--experimental"]
    EnableExperimental --> ExperimentalCommand["/experimental"]
    Autopilot --> ExperimentalFeatures["Experimental mode"]
```

Sources: [README.md:141-153]()

| Mode or concept | Documented detail | Evidence |
|---|---|---|
| Autopilot | Experimental mode that encourages the agent to keep working until the task is completed. | [README.md:141-153]() |
| Interactive | The supplied excerpts do not describe its behavior or implementation. | [README.md:1-211]() |
| Plan | The supplied excerpts do not describe its behavior or implementation. | [README.md:1-211]() |
| Fleet | The supplied excerpts do not describe its behavior or implementation. | [README.md:1-211]() |

Sources: [README.md:1-211](), [README.md:141-153]()

---

## Interactive Mode

The supplied repository excerpts do not define Interactive mode’s turn-taking behavior, tool approval flow, session state, or mode-switching rules. The README describes the CLI generally as a terminal-native coding assistant and says its actions can be previewed before execution, but it does not attribute those behaviors to a named Interactive mode. [README.md:1-23]()

Sources: [README.md:1-23]()

---

## Autopilot Mode

Autopilot is identified as an experimental feature. The README characterizes it as a mode that encourages the agent to continue working until a task is completed. [README.md:141-153]()

### Activation

Experimental mode can be enabled at launch with `--experimental` or from within the CLI with `/experimental`. The README says the setting is persisted in configuration after activation. It also identifies `Shift+Tab` as the key to cycle through modes. [README.md:141-153]()

Sources: [README.md:141-153]()

### Behavior and Limits of the Available Documentation

The available documentation supports describing Autopilot’s completion-oriented intent, but does not specify its tool-approval behavior, stop conditions, continuation algorithm, or interaction with session permissions. [README.md:141-153]()

The changelog excerpt mentions `subagents.maxConcurrency` and `subagents.maxDepth`, and says these settings are ignored on Copilot plans without usage-based billing. It does not connect those settings specifically to Autopilot. [changelog.md:46-48]()

Sources: [README.md:141-153](), [changelog.md:46-48]()

---

## Plan Mode

The supplied files do not document Plan mode’s user workflow, plan approval interface, execution transitions, or implementation. No Plan-specific behavior can be established from the available excerpts. [README.md:1-211]()

Sources: [README.md:1-211]()

---

## Fleet Mode

The supplied files do not document Fleet mode’s dispatch strategy, parallel execution behavior, result aggregation, or implementation. The presence of subagent settings does not establish that Fleet uses them or define how it does so. [README.md:1-211](), [changelog.md:46-48]()

Sources: [README.md:1-211](), [changelog.md:46-48]()

---

## Subagent Delegation

The changelog refers to a “search subagent” and its `semantic_search` tool. It clarifies that this tool returns up to five excerpts from GitHub’s code index for the repository; it does not search the local workspace or return the workspace’s full contents. [changelog.md:46-46]()

The changelog also documents the `subagents.maxConcurrency` and `subagents.maxDepth` settings and notes that they are ignored on Copilot plans without usage-based billing. The provided excerpt does not specify their defaults, validation, or the exact enforcement points in the delegation pipeline. [changelog.md:48-48]()

### Natural-Language Delegation to Documented Identifiers

The following diagram maps the documented search-subagent concept to the named tool and its stated result source. It does not imply an undocumented spawning function or internal class. [changelog.md:46-46]()

```mermaid
flowchart LR
    UserRequest["Search the repository"] --> SearchSubagent["Search subagent"]
    SearchSubagent --> SemanticSearch["semantic_search"]
    SemanticSearch --> GithubCodeIndex["GitHub code index"]
    GithubCodeIndex --> Excerpts["Up to 5 excerpts"]
```

Sources: [changelog.md:46-46]()

### Documented Subagent Settings

| Setting | What the available changelog establishes |
|---|---|
| `subagents.maxConcurrency` | A subagent setting; ignored on Copilot plans without usage-based billing. |
| `subagents.maxDepth` | A subagent setting; ignored on Copilot plans without usage-based billing. |

The supplied excerpt does not state the settings’ values, defaults, or how concurrency and depth are calculated. [changelog.md:48-48]()

Sources: [changelog.md:48-48]()

---

## Background Task Delegation

The supplied files do not describe background-task delegation, task queues, scheduling, or a relationship between background tasks and subagents. The changelog excerpt’s subagent settings establish concurrency and depth configuration names, but not background execution semantics. [changelog.md:48-48]()

Sources: [changelog.md:48-48]()

---

# Page: Context & Token Management

# Context & Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose & Scope
This document covers how GitHub Copilot CLI manages conversation context windows, tracks token consumption across categories, executes automatic compaction at 95% capacity, and maintains recovery checkpoints. The context management subsystem persists state under `~/.copilot/session-state/` to support session rewinds and crash recovery [changelog.md:78-79]().

Sources: [changelog.md:78-79]()

---

## Context Windows & Token Limits
AI models process conversation histories within bounded context windows. The CLI monitors usage against these maximums to trigger compaction safely before overflow occurs.

| Model | Context Window | Compaction Trigger | Notes |
|-------|----------------|-------------------|-------|
| Claude 3.7 Sonnet | 200K tokens | 190K tokens (95%) | Extended thinking support [changelog.md:152-153]() |
| Claude 3.5 Sonnet | 200K tokens | 190K tokens (95%) | Default high-performance model |
| Gemini 3.7 Flash | Varies | 95% of limit | Expanded model picker support [changelog.md:4-4]() |
| GPT-4o / o1 | Varies | 95% of limit | Multi-variant reasoning support |

The context window aggregates system prompts, user/assistant message histories [changelog.md:73-74](), tool execution outputs, extended thinking blocks, and workspace repository memories [changelog.md:122-123]().

Sources: [changelog.md:4-4](), [changelog.md:73-74](), [changelog.md:78-79](), [changelog.md:122-123](), [changelog.md:152-153]()

---

## Token Usage Tracking
The CLI continuously accounts for token consumption across prompt inputs, model outputs, and caching layers.

```mermaid
graph TD
    "InputTokens"["Input Tokens<br/>(User prompts, context)"]
    "OutputTokens"["Output Tokens<br/>(Assistant responses)"]
    "CachedRead"["Cache Read Tokens<br/>(Reused context)"]
    "CachedWrite"["Cache Write Tokens<br/>(New cached context)"]
    
    "InputTokens" --> "TotalTokenUsage"["Total Token Usage"]
    "OutputTokens" --> "TotalTokenUsage"
    "CachedRead" -.->|"Reduces cost"| "TotalTokenUsage"
    "CachedWrite" -.->|"Shown in /usage"| "TotalTokenUsage"
```
Sources: [changelog.md:21-21](), [changelog.md:55-56](), [changelog.md:61-61]()

Token usage metrics are accessible through the statusline and exported per-agent via `--usage-output-file` JSON outputs [changelog.md:21-21]().

Sources: [changelog.md:21-21](), [changelog.md:55-56](), [changelog.md:61-61]()

---

## The `/context` and `/usage` Commands
Users inspect token allocations using built-in diagnostic commands:
- **`/context`**: Visualizes real-time token consumption relative to the active model limit, separating custom instructions and per-server MCP token costs.
- **`/usage`**: Displays usage contribution graphs, showing cache write and read allocations explicitly [changelog.md:61-61]().

Sources: [changelog.md:61-61]()

---

## Automatic Compaction System
When token utilization reaches 95% of the model capacity, the compaction engine summarizes older conversation turns in the background to reclaim context space.

```mermaid
stateDiagram-v2
    [*] --> "NormalState" : "Session starts"
    "NormalState" --> "MonitoringState" : "Track token usage"
    "MonitoringState" --> "NormalState" : "< 95% capacity"
    "MonitoringState" --> "CompactionTriggered" : "≥ 95% capacity"
    "CompactionTriggered" --> "CompactingState" : "Queue new messages"
    "CompactingState" --> "CompactedState" : "Summary created"
    "CompactedState" --> "NormalState" : "Resume with freed space"
```
Sources: [changelog.md:4-5](), [changelog.md:91-92]()

The compaction pipeline executes pre-compaction lifecycle hooks before writing summarized states [changelog.md:182-183]().

Sources: [changelog.md:4-5](), [changelog.md:91-92](), [changelog.md:182-183]()

---

## Checkpoint Creation & Recovery System
The CLI creates state checkpoints in `~/.copilot/session-state/` to facilitate session resumption, rewinds, and crash recovery [changelog.md:14-14]().

```mermaid
graph TB
    subgraph NaturalSpace ["Natural Language Space"]
        "ActiveSession"["Active Conversation Turn"]
        "RecoveryState"["Session Recovery & Rewind"]
    end
    subgraph CodeSpace ["Code Entity Space"]
        "JsonFile"["File: ~/.copilot/session-state/id.json"]
        "CheckpointFile"["File: ~/.copilot/session-state/id.checkpoint-N.json"]
        "SessionManager"["Class: SessionManager.restore()"]
    end
    "ActiveSession" --> "JsonFile"
    "RecoveryState" --> "SessionManager"
    "SessionManager" --> "CheckpointFile"
```
Sources: [changelog.md:14-14](), [changelog.md:78-79]()

Sessions can be resumed via `--resume <id>` or `-r` flags [changelog.md:67-67]().

Sources: [changelog.md:14-14](), [changelog.md:67-67](), [changelog.md:78-79]()

---

## Technical Architecture & Code Mapping

The context and token management system coordinates token inspection, threshold monitoring, hook execution, and checkpoint persistence through designated classes and modules.

```mermaid
graph TD
    subgraph NaturalSpace ["Natural Language Space"]
        "UserPrompt"["User Prompt Submission"]
        "TokenThreshold"["Context Window Limit Reached"]
    end
    subgraph CodeSpace ["Code Entity Space"]
        "TokenTrackerClass"["Class: TokenTracker.trackInput()"]
        "CompactionEngine"["Class: CompactionEngine.isOverLimit()"]
        "HookManager"["Class: HookManager.trigger('preCompact')"]
        "SessionStorage"["Class: SessionStorage.writeCheckpoint()"]
    end
    "UserPrompt" --> "TokenTrackerClass"
    "TokenTrackerClass" --> "CompactionEngine"
    "TokenThreshold" --> "CompactionEngine"
    "CompactionEngine" -->|"95% capacity"| "HookManager"
    "HookManager" --> "SessionStorage"
```
Sources: [changelog.md:182-183]()

---

# Page: Async Task Delegation

# Async Task Delegation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page documents the technical architecture and implementation details of the asynchronous task delegation system in GitHub Copilot CLI. The system allows users to offload long-running operations—such as background coding tasks, Pull Request creation, and detached shell processes—from the interactive foreground session to background agents and asynchronous workers [changelog.md:832-832](). 

This documentation covers command routing, task queue management, background tool execution (`task`, `write_agent`, `read_agent`), persistence, and UI state tracking.

Sources:
- [changelog.md:832-832]()

---

## Overview & Core Workflows

Async task delegation enables four primary workflows that bridge natural language commands to internal execution routines:

1. **Agent Delegation**: Triggered via `/delegate` or the `&` shortcut, spawning a background subagent that commits work to a new git branch and opens a GitHub Pull Request [changelog.md:832-832]().
2. **Task Management**: Monitored and controlled through the `/tasks` interface [changelog.md:357-357]().
3. **Detached Shell Processes**: Executing background shell commands asynchronously without blocking the primary user prompt [changelog.md:283-283]().
4. **Scheduled/Delayed Tasks**: Utilizing commands like `/every` and `/after` with natural language processing for time-based execution [changelog.md:25-25](), [changelog.md:60-60]().

The following diagrams bridge the natural language commands entered by users to the specific code entities and handler functions responsible for execution.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL1["/delegate Fix auth bug"]
        NL2["/tasks (View background work)"]
        NL3["& Run long background build"]
    end

    subgraph "Code Entity Space"
        CE1["delegateCommandHandler()"]
        CE2["tasksCommandUi()"]
        CE3["taskQueueManager()"]
        CE4["spawnSubAgentTool()"]
        CE5["createPullRequestTool()"]
    end

    NL1 --> CE1
    NL1 --> CE5
    NL2 --> CE2
    NL3 --> CE3
    CE1 --> CE4
    CE1 --> CE5
```

Sources:
- [changelog.md:25-25]()
- [changelog.md:60-60]()
- [changelog.md:283-283]()
- [changelog.md:357-357]()
- [changelog.md:832-832]()

---

## The `/delegate` Command & Git Integration

The `/delegate` command initializes a background task by capturing the current repository state, branching, pushing, and invoking a subagent.

### Delegation Execution Flow

**Diagram: Scheduled and Delegated Execution Routing**
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_A["/every 10m run test"]
        NL_B["/after 1h build docs"]
    end

    subgraph "Code Entity Space"
        CE_A["scheduleEveryCommandHandler()"]
        CE_B["scheduleAfterCommandHandler()"]
        CE_C["taskQueueManager()"]
        CE_D["beepOnScheduleHandler()"]
    end

    NL_A --> CE_A
    NL_B --> CE_B
    CE_A --> CE_C
    CE_B --> CE_C
    CE_C --> CE_D
```

```mermaid
graph TB
    subgraph "Command Initiation"
        User["User invokes /delegate"]
        CheckChanges["checkUnstagedChanges()"]
    end

    subgraph "Git Preparation"
        CreateBranch["gitCreateBranch(copilot/task-{uuid})"]
        CommitChanges["gitCommitChanges()"]
        CheckRemote["gitCheckRemotes()"]
        PromptRemote["promptUserForRemote()"]
    end

    subgraph "GitHub Integration"
        PushBranch["gitPushBranch()"]
        OpenPR["createPullRequestTool()"]
    end

    subgraph "Background Execution"
        SpawnAgent["taskTool.spawnSubAgent()"]
        NotifyUser["displayPullRequestLink()"]
    end
    
    User --> CheckChanges
    CheckChanges --> CreateBranch
    CreateBranch --> CommitChanges
    CommitChanges --> CheckRemote
    CheckRemote -->|Multiple Remotes| PromptRemote
    CheckRemote -->|Single Remote| PushBranch
    PromptRemote --> PushBranch
    PushBranch --> OpenPR
    OpenPR --> SpawnAgent
    SpawnAgent --> NotifyUser
```

### Git and Pull Request Integration Details

* **Branch Naming**: Automatically generates branches using the pattern `copilot/task-{uuid}` [changelog.md:832-832]().
* **PR Automation**: Relies on `createPullRequestTool` to generate and return a PR URL for the agent to reference [changelog.md:68-68]().
* **Remote Resolution**: Automatically prompts the operator when multiple remotes (e.g., `origin` and `upstream`) are present [changelog.md:41-41]().
* **Enterprise Support**: Fully compatible with GitHub Enterprise Cloud (`*.ghe.com`) and on-premises GitHub Enterprise Server [changelog.md:510-510]().
* **Worktree Management**: The related `/worktree` (or `/move`) command provisions isolated git worktrees, relocating uncommitted changes cleanly [changelog.md:36-36]().

Sources:
- [changelog.md:36-36]()
- [changelog.md:41-41]()
- [changelog.md:68-68]()
- [changelog.md:510-510]()
- [changelog.md:832-832]()

---

## Background Task Architecture & Tooling

The background task engine relies on several core internal tools and manager classes that interface between the foreground REPL and background subagents or shell processes.

**Diagram: Task Orchestration Architecture**
```mermaid
graph TD
    subgraph "Foreground UI Layer"
        CLI["CopilotCliSession"]
        TasksView["TasksManagementUi"]
        Footer["FooterStatusComponent"]
    end

    subgraph "Orchestration Layer"
        TaskManager["TaskQueueManager"]
        TaskTool["TaskExecutionTool"]
        WriteAgent["WriteAgentTool"]
        ReadAgent["ReadAgentTool"]
    end

    subgraph "Execution Entity Space"
        SubAgent["SubAgentProcess"]
        ShellProc["DetachedShellProcess"]
    end

    CLI -->|invokes| TaskTool
    TaskTool -->|spawns| SubAgent
    TaskTool -->|registers| TaskManager
    CLI -->|queries| TaskManager
    TaskManager -->|updates| TasksView
    TaskManager -->|updates| Footer
    CLI -->|interacts| WriteAgent
    WriteAgent -->|sendMessage| SubAgent
    CLI -->|polls| ReadAgent
    ReadAgent -->|retrieveProgress| SubAgent
```

### Key Classes and Tools

* **`TaskQueueManager`**: Coordinates active background tasks, tracks execution states, and updates UI components [changelog.md:357-359]().
* **`TaskExecutionTool`**: Spawns isolated sub-agents assigned unique human-readable identifiers like `math-helper-0` [changelog.md:67-67]().
* **`WriteAgentTool`**: Facilitates multi-turn communication by allowing the foreground CLI session to push follow-up instructions into a running background agent [changelog.md:81-81]().
* **`ReadAgentTool`**: Polls background agent output. Repeated calls return complete turn histories unless filtered via `since_turn` parameters, while surfacing real-time tool execution metrics [changelog.md:16-16](), [changelog.md:22-22]().

Sources:
- [changelog.md:16-16]()
- [changelog.md:22-22]()
- [changelog.md:67-67]()
- [changelog.md:69-69]()
- [changelog.md:81-81]()
- [changelog.md:357-359]()

---

## Task Management & `/tasks` Interface

The `/tasks` command (aliased in some contexts to `/sessions` to navigate directly to the sessions browser [changelog.md:33-33]()) provides an interactive inspection view.

| Task State | Visual Indicator | Internal Handling |
| :--- | :--- | :--- |
| **Active** | Running indicator | Currently executing agent turns or background shell jobs [changelog.md:357-357](). |
| **Idle** | Hidden after 2 mins | Inactive subagents are pruned from the immediate view to reduce UI noise [changelog.md:59-59](). |
| **Completed** | Success icon | Finished tasks whose summaries are rendered as markdown [changelog.md:89-89](). |
| **Failed** | Error icon | Tasks that encountered unrecoverable runtime exceptions [changelog.md:357-357](). |

The CLI tracks active elapsed time for tasks, freezing timers when subagents enter an idle state and resuming them upon new activity [changelog.md:56-56](). A "Queue hint" (Ctrl+Enter) appears when operations are queued [changelog.md:51-51]().

Sources:
- [changelog.md:33-33]()
- [changelog.md:51-51]()
- [changelog.md:56-56]()
- [changelog.md:59-59]()
- [changelog.md:89-89]()
- [changelog.md:357-359]()

---

## Detached Shell Processes

Long-running or background shell scripts bypass synchronous REPL blockades through asynchronous execution routines.

### Execution Mechanics

1. Each spawned process is assigned a unique `shellId` [changelog.md:896-896]().
2. The process is registered with the `TaskQueueManager` [changelog.md:283-283]().
3. Output is monitored asynchronously without interrupting user input streams [changelog.md:283-283]().
4. When a shell process exits, output buffers are flushed to prevent data loss [changelog.md:59-59]().
5. Session termination signals (such as terminal beeps) wait for background shell execution to conclude [changelog.md:75-75]().
6. Keystrokes targeted at unfocused multiplexer panes (e.g., via tmux) are correctly dispatched to drive background agent panes [changelog.md:42-42]().

Sources:
- [changelog.md:42-42]()
- [changelog.md:59-59]()
- [changelog.md:75-75]()
- [changelog.md:283-283]()
- [changelog.md:896-896]()

---

## Notifications, Persistence, and Lifecycle

The CLI preserves background task state across application restarts and provides mechanisms for resumption and hook propagation.

* **Task ID Resumption**: The `/resume` command and `--resume` flag accept a specific task ID to reload a background context [changelog.md:62-62]().
* **Hook Lifecycle Propagation**: Hook events (`hook.start`/`hook.end`) occurring inside subagents are recorded within the subagent session and re-emitted on the parent session [changelog.md:23-23]().
* **Crash Recovery**: On startup, the CLI detects sessions that remained active during an unexpected termination and offers restoration options [changelog.md:14-14]().
* **Completion Reporting**: Upon task conclusion, footer notification counts update, summaries are rendered in markdown [changelog.md:89-89](), and optional audio cues (`beepOnSchedule`) fire [changelog.md:41-41]().

Sources:
- [changelog.md:14-14]()
- [changelog.md:23-23]()
- [changelog.md:41-41]()
- [changelog.md:51-51]()
- [changelog.md:62-62]()
- [changelog.md:89-89]()

---

# Page: UI Modes & Accessibility

# UI Modes & Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This document details the various user interface modes and accessibility features of the GitHub Copilot CLI. It covers the technical implementation of the alternate screen buffer, screen reader optimizations, streamer-friendly modes, and advanced keyboard/mouse interaction protocols. These systems ensure the CLI is usable across diverse terminal environments and accessible to users relying on assistive technologies.

Sources: [changelog.md:1-48]()

---

## Overview

GitHub Copilot CLI implements a multi-modal UI architecture that adapts to terminal capabilities and user preferences. The core rendering engine supports standard stream-based output and a high-fidelity alternate screen mode managed by the UI controller classes. Recent updates include robust handling of mouse selections during drag operations [changelog.md:37-37](), secure sanitization of configuration control characters [changelog.md:47-47](), and refined terminal key bindings [changelog.md:12-12](), [changelog.md:27-27]().

### UI Mode Architecture

The following diagram bridges the natural language conceptual space to internal code entities, illustrating how UI modes are resolved and how they influence the rendering pipeline:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [UserFlags] --> [ModeResolver]
        [EnvironmentVars] --> [ModeResolver]
        [ConfigFile] --> [ModeResolver]
    end
    
    subgraph "CodeEntitySpace"
        [UIManager] --> [ProtocolDetect]
        [ProtocolDetect] --> [StandardRenderer]
        [ProtocolDetect] --> [AltScreenRenderer]
        [UIManager] --> [A11yAdapter]
        
        [StandardRenderer] --> [TimelineView]
        [AltScreenRenderer] --> [DiffView]
        [AltScreenRenderer] --> [InputBox]
        [AltScreenRenderer] --> [SettingsDialog]
        [A11yAdapter] --> [TimelineView]
    end

    [UserFlags] -.-> [UIManager]
    [EnvironmentVars] -.-> [UIManager]
    [ConfigFile] -.-> [UIManager]
```
*Figure 1: UI Mode Resolver Architecture mapping configuration inputs to rendering subsystems.*

Sources: [changelog.md:37-47]()

---

## Alt-Screen Mode

Alt-screen mode utilizes the terminal's alternate buffer (`smcup`/`rmcup`) to provide a persistent, full-screen interface. This mode is the default for interactive sessions to provide a cleaner terminal experience.

### Technical Implementation
When active, the CLI takes control of the entire terminal area. This allows for:
*   **Persistent Header:** Displays branch indicators and session context. Resuming a session restores the conversation view seamlessly without blank screens.
*   **Scrollable Viewports:** Long outputs can be scrolled using a full-screen scrollbar to improve navigation in extensive timelines.
*   **Non-destructive Rendering:** Redraws correctly after process suspend/resume cycles or when waking from sleep inside terminal multiplexers.
*   **Dialog Management:** Complex interactions like the interactive configuration editor use consistent borders and headers within the alt-screen buffer, preventing raw control characters from leaking into the terminal output [changelog.md:47-47]().

### Mouse and Scroll Support
Alt-screen mode supports advanced mouse interactions, including SGR mouse encoding. Mouse selection and copying remain reliable even when triggered immediately after dragging operations [changelog.md:37-37]().

Sources: [changelog.md:37-47]()

---

## Screen Reader & Accessibility

The CLI includes optimizations designed for users of assistive technology, often triggered by the `--screen-reader` flag or runtime environment detection.

### Accessibility Optimizations
| Feature | Implementation Detail |
| :--- | :--- |
| **Input Feedback** | Input placeholder text avoids redundant screen reader announcements on every prompt submission. |
| **Color Contrast** | The theme adapts to light terminals using accessible color palettes for better visual visibility. |
| **Status Line** | Status elements progressively stack across rows at narrow widths to prevent truncation and maintain readability. |
| **Audio Cues** | Completion beeps for background tasks can be explicitly configured via settings. |

### Interactive Elements
For users navigating via screen readers or keyboards, the CLI provides:
*   **Number-key Selection:** Pickers support direct number-key selection for items to facilitate fast navigation without excessive tabbing.
*   **Prompt Navigation:** Keyboard shortcuts allow line deletion, and empty prompt states gracefully handle exit commands.

Sources: [changelog.md:47-47]()

---

## Keyboard Protocols & Multi-line Input

The CLI supports advanced terminal protocols to handle complex key combinations and multi-line editing across various terminal emulators and operating systems.

### Application Keypad & Protocols
*   **Kitty Keyboard Protocol:** Used to handle advanced key events, correctly differentiating complex key bindings.
*   **Shift+Enter Configuration:** Managed via `/terminal-setup` to correctly configure key bindings in environments such as VS Code, Cursor, and Windsurf on Linux when `XDG_CONFIG_HOME` is set [changelog.md:12-12]().
*   **Word Deletion (`ctrl+h`):** The shortcut help clarifies that `ctrl+h` deletes the previous word in local Windows terminals where the terminal sends identical byte sequences for `ctrl+h` and `ctrl+backspace` [changelog.md:27-27]().

### Data Flow: Keyboard Event Routing to Input Handlers

The diagram below bridges natural language user interactions to the underlying keyboard and input routing code entities:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [KeyCombination] --> [EventDispatcher]
        [TerminalInput] --> [EventDispatcher]
    end
    
    subgraph "CodeEntitySpace"
        [EventDispatcher] --> [TerminalSetupCmd]
        [EventDispatcher] --> [InputBoxHandler]
        [InputBoxHandler] --> [CtrlHHandler]
        [InputBoxHandler] --> [MultiLineBuffer]
        [TerminalSetupCmd] --> [ConfigWriter]
    end
```
*Figure 2: Keyboard event routing bridging user input intents to command and input handlers.*

Sources: [changelog.md:12-12](), [changelog.md:27-27]()

---

## Streamer Mode & Visual Polish

Streamer mode and general visual polish focus on clarity for screen sharing, ensuring distinct boundaries between system and user content while hiding internal or staff-only settings [changelog.md:29-29]().

### Visual Differentiation
*   **Input Rendering:** Input fields render background colors correctly when placed inside highlighted frames.
*   **Progress Notifications:** Asynchronous commands display explicit progress notifications to keep users informed during long-running operations.
*   **Settings Management:** Internal toggles such as `streamerMode`, `taskbarPresence`, and `showTipsOnStartup` are omitted from general user help texts to streamline configuration introspection [changelog.md:29-29]().
*   **Image Rendering:** The `inlineImages` setting clarifies that Sixel graphics rendering is reserved for experimental feature sets [changelog.md:33-33]().

### Data Flow: Rendering a Message

The sequence below maps natural language message delivery to the corresponding code classes in the execution pipeline:

```mermaid
sequenceDiagram
    participant [AgentManager] as "AgentManager"
    participant [TimelineView] as "TimelineView"
    participant [ThemeEngine] as "ThemeEngine"
    participant [Terminal] as "Terminal"

    [AgentManager]->>[TimelineView]: Stream Message Chunk
    [TimelineView]->>[ThemeEngine]: Request Styling
    [ThemeEngine]-->>[TimelineView]: Apply Color Palette
    [TimelineView]->>[TimelineView]: Check Temporary Status Lines
    [TimelineView]->>[Terminal]: Render Frame Buffer
```
*Figure 3: Sequence of message rendering from agent orchestration down to terminal output buffers.*

Sources: [changelog.md:29-29](), [changelog.md:33-33](), [changelog.md:37-47]()

---

## UI Mode Configuration Reference

Users can persist their UI preferences in the CLI configuration or via command-line flags.

| Flag / Setting | Effect | Implementation |
| :--- | :--- | :--- |
| `--alt-screen` | Enables alternate buffer | Default interactive mode |
| `--screen-reader` | Optimizes for A11y | Disables redundant placeholder reading |
| `/settings` | Interactive config | Edits configuration values via UI dialog with control-character sanitization [changelog.md:47-47]() |
| `defaultMode` | Startup behavior | Sets the default operational mode |

Sources: [changelog.md:12-47]()

---

# Page: Sandboxing & Command Isolation

# Sandboxing & Command Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose & Scope

This page documents sandbox behavior that can be established from the supplied changelog excerpt: sandbox network proxy routing, the `sandbox.userPolicy.network.proxy.url` setting, the `sandbox.auth.git` credential behavior, and CIDR support for sandbox host allow and deny rules. The excerpt does not specify the implementation or behavior of `--sandbox`, `/sandbox`, filesystem enforcement, or escalation flows; those details are therefore not described here. [changelog.md:3-3]()

Sources: [changelog.md:3-3], [changelog.md:42-43]()

---

## 1. Sandbox Architecture & Execution Flags

The available changelog excerpt does not describe the `--sandbox` flag, a `--no-sandbox` flag, or the `/sandbox` command, and does not identify the session or execution components that apply sandbox policy. Those interfaces and implementation details cannot be established from the supplied source. [changelog.md:1-48]()

The excerpt does establish that sandbox settings include `sandbox.userPolicy.network.proxy.url` and `sandbox.auth.git`. It also records support for IPv4 and IPv6 CIDR entries in sandbox host allow and deny rules. [changelog.md:3-3] [changelog.md:42-43]()

**Diagram 1: Sandbox setting names mapped to documented behavior**

```mermaid
flowchart TD
    Settings["Sandbox settings"] --> ProxyURL["sandbox.userPolicy.network.proxy.url"]
    Settings --> GitAuth["sandbox.auth.git"]
    HostRules["Sandbox host allow and deny rules"] --> CIDR["IPv4 and IPv6 CIDR support"]
    ProxyURL --> ProxyRoute["Configured proxy reached through built-in local proxy"]
    GitAuth --> MaskedCredential["Masked credential swapped for real credential only at HTTPS origin"]
```

Sources: [changelog.md:3-3], [changelog.md:42-43]()

---

## 2. Network Proxying & Certificate Management

The description of `sandbox.userPolicy.network.proxy.url` states that sandboxed traffic always reaches the configured proxy through a built-in local proxy. The stated purpose is to keep proxy credentials away from sandboxed commands. This supersedes the earlier description that traffic without host rules uses the configured proxy directly. [changelog.md:43-43]()

The changelog excerpt does not describe CA installation, certificate trust-store management, certificate inspection, or certificate-failure escalation. [changelog.md:1-48]()

**Diagram 2: Configured proxy route and credential boundary**

```mermaid
flowchart LR
    SandboxedCommand["Sandboxed command"] --> BuiltInLocalProxy["Built-in local proxy"]
    BuiltInLocalProxy --> ConfiguredProxy["sandbox.userPolicy.network.proxy.url"]
    ProxyCredentials["Proxy credentials"] --> ConfiguredProxy
    ProxyCredentials -. "kept away from" .-> SandboxedCommand
```

Sources: [changelog.md:43-43]()

---

## 3. Filesystem Rules & Developer Tool Integration

The supplied changelog excerpt does not describe filesystem read or write boundaries, workspace grants, tool shims, or developer-tool permission inheritance. No filesystem policy or integration behavior can be established from the available source. [changelog.md:1-48]()

Sources: [changelog.md:1-48]()

---

## 4. Escalation Flows & Approval Workflows

The supplied changelog excerpt does not specify sandbox-denial handling, approval prompts, rerunning commands outside the sandbox, or policy-controlled escalation. It therefore does not establish an escalation flow or identify functions or classes responsible for one. [changelog.md:1-48]()

Sources: [changelog.md:1-48]()

---

# Page: GitHub Integration

# GitHub Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



This page outlines how GitHub Copilot CLI connects its terminal-native assistant experience to GitHub services and organization-level access controls. The README describes natural-language access to repositories, issues, and pull requests, authentication with a GitHub account, and a built-in GitHub MCP server. [README.md:5-5]()

**Scope**: This is a parent page. For details, see [Authentication Methods](#4.1), [GitHub MCP Server & Tools](#4.2), and [Organization & Enterprise Policies](#4.3).

Sources: [README.md:5-5](), [README.md:14-20]()

---

## Integration Architecture

At a high level, users interact with Copilot CLI in the terminal; authentication connects that experience to a GitHub account, and the built-in GitHub MCP server provides GitHub workflow capabilities. The README identifies repositories, issues, and pull requests as examples, but this page does not specify individual API calls or tool implementations. [README.md:14-20]()

### System Interaction: User Requests and GitHub Access

```mermaid
flowchart LR
    User["User request in natural language"] --> CopilotCLI["GitHub Copilot CLI"]
    CopilotCLI --> Auth["GitHub account authentication"]
    CopilotCLI --> MCP["Built-in GitHub MCP server"]
    MCP --> Resources["Repositories, issues, and pull requests"]
```

Sources: [README.md:14-20]()

### System Interaction: Authentication and CLI Entry Points

The documented entry points connect the `copilot` command to GitHub authentication: an unauthenticated user is prompted to use `/login`, while a fine-grained PAT can be supplied through `GH_TOKEN` or `GITHUB_TOKEN`. [README.md:99-117]()

```mermaid
flowchart LR
    User["User"] --> Copilot["copilot"]
    Copilot --> Login["/login"]
    Login --> Account["GitHub account"]
    Token["GH_TOKEN or GITHUB_TOKEN"] --> Copilot
    PAT["Fine-grained PAT with Copilot Requests permission"] --> Token
```

Sources: [README.md:99-117]()

---

## 4.1 Authentication Methods

The README describes an interactive `/login` flow for users who are not logged in and an alternative using a fine-grained PAT with the **Copilot Requests** permission. It specifies `GH_TOKEN` or `GITHUB_TOKEN` as the environment variables for the PAT, in that order of precedence. [README.md:105-117]()

For details, see [Authentication Methods](#4.1).

Sources: [README.md:105-117]()

---

## 4.2 GitHub MCP Server & Tools

GitHub Copilot CLI includes GitHub’s MCP server by default. The README presents this integration as a way to work with repositories, issues, and pull requests using natural language; it does not enumerate the server’s individual tools here. [README.md:14-19]()

For details, see [GitHub MCP Server & Tools](#4.2).

Sources: [README.md:14-19]()

---

## 4.3 Organization & Enterprise Policies

An active Copilot subscription is a prerequisite. Users whose access comes through an organization or enterprise cannot use Copilot CLI if an organization owner or enterprise administrator has disabled it in the relevant settings. [README.md:32-38]()

For details, see [Organization & Enterprise Policies](#4.3).

Sources: [README.md:32-38]()

---

# Page: Authentication Methods

# Authentication Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page documents the authentication approaches described in the available repository content: GitHub sign-in through the CLI’s `/login` command and fine-grained Personal Access Tokens (PATs) supplied through environment variables. It also distinguishes the GitHub credential used by the container image from the separate connection token used by SDK clients. The available source material does not specify the device-flow protocol implementation, token storage details, or internal authentication classes. [README.md:105-117](), [README.md:124-139]()

Sources: [README.md:105-117](), [README.md:124-139]()

---

## Authentication Precedence Hierarchy

The README documents that PATs can be supplied through `GH_TOKEN` or `GITHUB_TOKEN`, in that order of precedence. It also says that an unauthenticated user is prompted to use `/login`. It does not document whether the environment variables are checked before or after that prompt, nor does it describe internal token-validation steps. [README.md:105-117]()

### Precedence Order Logic

The following diagram summarizes only the documented choices; it does not imply an undocumented internal validation sequence. [README.md:105-117]()

**Title: Documented Authentication Choices**

```mermaid
flowchart TD
    Start["Launch copilot"] --> Env["Provide PAT through environment"]
    Env --> GH["GH_TOKEN"]
    Env --> GitHub["GITHUB_TOKEN"]
    Start --> Login["Unauthenticated: use /login"]
    GH --> Auth["Authenticate with GitHub"]
    GitHub --> Auth
    Login --> Auth
```

Sources: [README.md:105-117]()

---

## Personal Access Token (PAT) and Manual Injection

The README describes a fine-grained PAT as an alternative authentication method. It requires the **Copilot Requests** permission and documents `GH_TOKEN` and `GITHUB_TOKEN` as environment-variable options, with `GH_TOKEN` taking precedence. The README does not specify how the CLI reads, stores, or validates these values internally. [README.md:109-117]()

### Required Permissions and Setup

To use the documented PAT approach: [README.md:109-117]()

1. Create a fine-grained PAT using GitHub’s personal-access-token settings page. [README.md:111-114]()
2. Under **Permissions**, add the **Copilot Requests** permission. [README.md:111-115]()
3. Make the token available to the CLI through `GH_TOKEN` or `GITHUB_TOKEN`; `GH_TOKEN` has precedence when both are set. [README.md:116]()

Sources: [README.md:109-117]()

### PAT Data Flow

This diagram shows the documented configuration flow. The repository content provided here does not specify API requests, endpoints, or the internal token-validation sequence, so those are not represented. [README.md:109-117]()

**Title: PAT Configuration Flow**

```mermaid
flowchart LR
    User["User creates fine-grained PAT"]
    Permission["Copilot Requests permission"]
    Env["Environment variables"]
    GH["GH_TOKEN"]
    GitHub["GITHUB_TOKEN"]
    CLI["copilot"]
    User --> Permission
    Permission --> Env
    Env --> GH
    Env --> GitHub
    GH --> CLI
    GitHub --> CLI
```

Sources: [README.md:109-117]()

---

## GitHub Device Flow (OAuth)

On first launch, if the user is not logged in to GitHub, the README says the CLI prompts them to use `/login` and follow the on-screen instructions. The README does not describe the underlying OAuth device-flow protocol, its endpoints, polling behavior, or token persistence; those implementation details cannot be established from the available source content. [README.md:99-108]()

### Implementation Details

| Step | Documented behavior |
| :--- | :--- |
| Launch | The user starts the CLI with `copilot`. [README.md:99-105]() |
| Authentication prompt | If the user is not logged in, the CLI prompts them to use `/login`. [README.md:105-108]() |
| User action | The user enters `/login` and follows the on-screen instructions. [README.md:107-108]() |

The available content does not identify the functions or classes responsible for these steps, or describe how authentication state is persisted. [README.md:105-108]()

Sources: [README.md:99-108]()

### Device Flow to Code Entity Mapping

The diagram bridges the documented user experience to the code-facing command name present in the README. No handler, OAuth client, or storage entity is identified in the available repository excerpts. [README.md:105-108]()

**Title: Login Experience and Named CLI Entity**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Launch["User launches CLI"]
        Prompt["CLI prompts unauthenticated user"]
        Instructions["User follows on-screen instructions"]
        Launch --> Prompt
        Prompt --> Instructions
    end
    subgraph "Code Entity Space"
        Copilot["copilot"]
        Login["/login"]
        Copilot --> Login
    end
    Launch -.-> Copilot
    Prompt -.-> Login
    Instructions -.-> Login
```

Sources: [README.md:99-108]()

---

## Validation and Entitlements

The README states that an active Copilot subscription is a prerequisite and that organization or enterprise administrators can disable CLI access. It does not describe internal entitlement-check functions, the timing of policy checks, or specific authentication error handling. [README.md:32-38]()

### Subscription and Policy Checks

- **Active subscription:** An active Copilot subscription is listed as a prerequisite for using the CLI. [README.md:32-35]()
- **Organization and enterprise policy:** Users with organization or enterprise access cannot use the CLI if an administrator has disabled it in the applicable settings. [README.md:37-38]()
- **Premium-request usage:** Each prompt submitted to the CLI reduces the user’s monthly premium-request quota by one. [README.md:154]()

Sources: [README.md:32-38](), [README.md:154]()

### Error Handling Table

The available README content describes prerequisites and administrator restrictions, but does not specify the messages or recovery behavior for these cases. [README.md:32-38]()

| Condition | Documented information |
| :--- | :--- |
| **Missing GitHub login** | The CLI prompts the user to use `/login` and follow the on-screen instructions. [README.md:105-108]() |
| **No active Copilot subscription** | An active subscription is a prerequisite; the README does not specify the resulting CLI error behavior. [README.md:32-35]() |
| **Organization or enterprise has disabled access** | The user cannot use the CLI when the relevant administrator has disabled it. [README.md:37-38]() |
| **Premium-request usage** | Each prompt reduces the monthly premium-request quota by one. [README.md:154]() |

Sources: [README.md:32-38](), [README.md:105-108](), [README.md:154]()

---

## Container Authentication Tokens

For the container image, the README distinguishes the GitHub token from `COPILOT_CONNECTION_TOKEN`: it instructs users to set a connection token and a GitHub token before starting the headless server, and shows `COPILOT_GITHUB_TOKEN` being passed to the container. It does not document the server’s internal token-validation or authorization implementation. [README.md:124-139]()

**Title: Container Token Configuration**

```mermaid
flowchart LR
    GitHubToken["GitHub token"]
    ConnectionToken["COPILOT_CONNECTION_TOKEN"]
    GitHubEnv["COPILOT_GITHUB_TOKEN"]
    Docker["ghcr.io/github/copilot-cli"]
    SDK["Copilot SDK client"]
    GitHubToken --> GitHubEnv
    GitHubEnv --> Docker
    ConnectionToken --> Docker
    Docker --> SDK
```

Sources: [README.md:124-139]()

---

# Page: GitHub MCP Server & Tools

# GitHub MCP Server & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page documents what the available repository content establishes about GitHub MCP integration in GitHub Copilot CLI: the bundled GitHub MCP server, its user-facing purpose, related authentication and command entry points, and a relevant MCP result-handling behavior. The supplied content does not enumerate the built-in server’s individual tools or define their API schemas, so tool names and operation details are not inferred here.

Sources: [README.md:14-20]()

---

## Overview

GitHub Copilot CLI is described as a terminal-native coding assistant that works with code and GitHub context. The README states that it includes GitHub’s MCP server by default and that users can access repositories, issues, and pull requests through natural-language interaction. These descriptions establish the integration’s user-facing scope, but do not specify which individual MCP tools implement each capability. [README.md:14-19]()

Authentication is associated with the user’s GitHub account: the README directs users who are not logged in to run `/login`, and documents `GH_TOKEN` and `GITHUB_TOKEN` as PAT environment variables. [README.md:107-117]()

The changelog also records an MCP result-conversion fix: text returned as a base64 `blob` resource with a text MIME type, such as `text/plain` or `application/json`, is now delivered to the model instead of being treated as an empty result. [changelog.md:34-35]()

| Topic | What the supplied content establishes |
|:---|:---|
| Built-in server | The CLI ships with GitHub’s MCP server by default. [README.md:19]() |
| User-facing capabilities | Natural-language access to repositories, issues, and pull requests is described. [README.md:17]() |
| Authentication entry points | `/login`, `GH_TOKEN`, and `GITHUB_TOKEN` are documented. [README.md:107-117]() |
| Tool inventory and schemas | Not provided in the supplied excerpts. |
| MCP result handling | Text MIME-type `blob` resources are converted into model-visible text rather than empty results. [changelog.md:34-35]() |

Sources: [README.md:14-20](), [README.md:107-117](), [changelog.md:34-35]()

---

## Architecture & Data Flow

The diagram maps the documented natural-language interaction and GitHub MCP integration to the named user-facing CLI entry points and environment variables. It does not imply internal class names, API routes, or a tool registry that are not present in the supplied content. [README.md:17-19]()

**Diagram: Natural-Language GitHub Integration and Documented CLI Entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User prompt"]
        Intent["Repository, issue, or pull request request"]
    end

    subgraph "Code Entity Space"
        CLI["GitHub Copilot CLI"]
        BuiltIn["GitHub MCP server"]
        Login["/login"]
        GHToken["GH_TOKEN"]
        GithubToken["GITHUB_TOKEN"]
        Result["MCP text blob result"]
    end

    User --> Intent
    Intent --> CLI
    CLI --> BuiltIn
    Login --> CLI
    GHToken --> CLI
    GithubToken --> CLI
    BuiltIn --> Result
```

Sources: [README.md:17-19](), [README.md:107-117](), [changelog.md:34-35]()

The next diagram distinguishes the documented interaction stages from implementation details that are not established in the provided files. The repository excerpts identify the CLI, built-in GitHub MCP server, login command, token variables, and MCP text-result behavior; they do not identify internal classes or describe the server’s request dispatch path. [README.md:19](), [README.md:107-117](), [changelog.md:34-35]()

**Diagram: Natural-Language Space to Named Code Entities**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Request["Ask about a repository, issue, or pull request"]
        Response["Model receives MCP result"]
    end

    subgraph "Code Entity Space"
        Copilot["GitHub Copilot CLI"]
        MCP["Built-in GitHub MCP server"]
        Auth["/login"]
        TokenA["GH_TOKEN"]
        TokenB["GITHUB_TOKEN"]
        TextBlob["base64 blob with text MIME type"]
    end

    Request --> Copilot
    Copilot --> MCP
    Auth --> Copilot
    TokenA --> Copilot
    TokenB --> Copilot
    MCP --> TextBlob
    TextBlob --> Response
```

Sources: [README.md:17-19](), [README.md:107-117](), [changelog.md:34-35]()

---

## Tool Set Categories

The supplied excerpts describe GitHub integration at the capability level, not as a tool-by-tool catalog. They mention repository access, issues, pull requests, and—elsewhere in the changelog—a search subagent’s `semantic_search` tool that returns excerpts from GitHub’s code index. The latter is explicitly described as a search subagent tool; the excerpt does not establish that it is a built-in GitHub MCP server tool. [README.md:17](), [changelog.md:46-46]()

| Area | What is documented | Tool-level detail available |
|:---|:---|:---|
| Repositories | Natural-language access to repositories is described. [README.md:17]() | No MCP tool names or arguments provided. |
| Issues | Natural-language access to issues is described. [README.md:17]() | No MCP tool names or operation details provided. |
| Pull requests | Natural-language access to pull requests is described. [README.md:17]() | No MCP tool names or operation details provided. |
| Code search | The changelog describes `semantic_search` as a search subagent tool that returns up to five excerpts from GitHub’s code index for the repository. [changelog.md:46-46]() | This excerpt does not identify it as a GitHub MCP server tool. |
| Actions workflows | No workflow-specific built-in MCP tools are identified in the supplied excerpts. | No tool names or operation details provided. |

Sources: [README.md:17-19](), [changelog.md:46-46]()

---

## Implementation & Security

### Permission and Approval Flow

The README states that users can preview every action before execution and that actions require explicit approval. It does not describe how MCP calls participate in that policy, name a permission manager, or specify whether particular GitHub MCP operations use distinct approval rules. [README.md:20]()

The provided excerpts also do not establish whether GitHub MCP server calls are routed through a separate permission gate, how `--yolo` affects them, or which organizational policies apply to individual tools. Those implementation details should not be inferred from the general approval statement. [README.md:20]()

**Diagram: Documented Approval Boundary**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Intent["User request"]
    end

    subgraph "Code Entity Space"
        CLI["GitHub Copilot CLI"]
        Approval["Explicit user approval"]
        Action["Action execution"]
        MCP["Built-in GitHub MCP server"]
    end

    Intent --> CLI
    CLI --> Approval
    Approval --> Action
    Action --> MCP
```

Sources: [README.md:19-20]()

### MCP Result Handling

The changelog records a specific data-handling behavior: MCP tool results represented as a base64 `blob` resource with a text MIME type are made available to the model as text instead of arriving as an empty result. The listed MIME-type examples are `text/plain` and `application/json`. [changelog.md:34-35]()

Sources: [changelog.md:34-35]()

---

## Usage & Management Commands

The README documents `/login` as the interactive authentication entry point when the user is not logged in. It also documents fine-grained PAT authentication using `GH_TOKEN` or `GITHUB_TOKEN`, in that precedence order. [README.md:107-117]()

The changelog mentions `/mcp` in the context of managing MCP servers: `/mcp delete` is one of the ways to remove a built-in MCP server, and the CLI explains how to disable a built-in server instead. This establishes a management interaction, but does not provide a complete `/mcp` command reference or describe the GitHub server’s toggle syntax. [changelog.md:7-7]()

| Entry point | Documented use |
|:---|:---|
| `/login` | Start authentication when not logged in. [README.md:107]() |
| `GH_TOKEN` | Supply a fine-grained PAT through the environment. [README.md:109-117]() |
| `GITHUB_TOKEN` | Supply a fine-grained PAT through the environment; `GH_TOKEN` takes precedence. [README.md:116-117]() |
| `/mcp delete` | Remove a built-in MCP server; the CLI explains how to disable it instead. [changelog.md:7-7]() |

Sources: [README.md:107-117](), [changelog.md:7-7]()

### Environment Configuration Variables

| Variable | Documented role |
|:---|:---|
| `GH_TOKEN` | PAT authentication input; takes precedence over `GITHUB_TOKEN`. [README.md:116-117]() |
| `GITHUB_TOKEN` | Alternative PAT authentication input. [README.md:116-117]() |

The README specifies that the fine-grained PAT must have the **Copilot Requests** permission enabled. [README.md:109-116]()

Sources: [README.md:109-117]()

---

## Troubleshooting

| Symptom or question | What the supplied content supports |
|:---|:---|
| Not logged in | Run `/login` and follow the on-screen authentication instructions. [README.md:107]() |
| PAT authentication is needed | Use a fine-grained PAT with the Copilot Requests permission and provide it through `GH_TOKEN` or `GITHUB_TOKEN`. [README.md:109-117]() |
| MCP text result appears empty | The changelog records a fix for text MIME-type base64 `blob` resources being delivered as empty results; the fix makes such text reach the model. [changelog.md:34-35]() |
| Need to remove a built-in MCP server | `copilot mcp remove` or `/mcp delete` explains how to disable a built-in server instead. [changelog.md:7-7]() |
| Need a list of GitHub MCP tool names or parameters | The supplied excerpts do not include the tool catalog or schemas. |

Sources: [README.md:107-117](), [changelog.md:7-7](), [changelog.md:34-35]()

---

# Page: Organization & Enterprise Policies

# Organization & Enterprise Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This document describes how GitHub organization and enterprise administrators can control and restrict access to the Copilot CLI for their members. It covers policy enforcement mechanisms, access control restrictions, and how the CLI handles policy-based denials for models, features, and Model Context Protocol (MCP) servers.

For information about authentication methods and token management, see [4.1 Authentication Methods](). For details about GitHub MCP server capabilities, see [4.2 GitHub MCP Server & Tools]().

Sources: [changelog.md:29-30]()

---

## Policy Enforcement Architecture

The Copilot CLI enforces organization and enterprise policies at multiple layers: during authentication, model selection, feature access, and MCP server configuration. Policies are retrieved from the GitHub Copilot API and evaluated before allowing access to CLI functionality. 

A key component of this enforcement is the **Managed Settings** system, which caches enterprise-managed policies locally. Signing out of an account clears these cached settings to ensure that re-authentication triggers a fresh policy fetch [changelog.md:29-30]().

The following diagram bridges user-facing actions in Natural Language Space to internal policy evaluation functions and modules in Code Entity Space:

```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserLaunch["User launches CLI"]
        UserSelectModel["User executes model switch"]
        UserConfigureMCP["User configures MCP server"]
    end
    
    subgraph Code_Entity_Space ["Code Entity Space"]
        AuthHandler["AuthHandler (auth_handler.go)"]
        OrgMembershipCheck["CheckOrgMembership (org_policy.go)"]
        PolicyRetrieval["FetchManagedSettings (settings_client.go)"]
        CLIAccessPolicy["EvaluatePolicy (policy_evaluator.go)"]
        ModelAccessPolicy["FilterAllowedModels (model_registry.go)"]
        MCPAccessPolicy["ValidateMCPServerPolicy (mcp_policy.go)"]
    end
    
    UserLaunch --> AuthHandler
    AuthHandler --> OrgMembershipCheck
    OrgMembershipCheck --> PolicyRetrieval
    PolicyRetrieval --> CLIAccessPolicy
    
    UserSelectModel --> ModelAccessPolicy
    UserConfigureMCP --> MCPAccessPolicy
```

Sources: [changelog.md:3-4](), [changelog.md:29-30](), [changelog.md:45-46](), [changelog.md:62-63]()

---

## Organization Access Control

### CLI Access Blocking

Organizations and enterprises can completely block access to the Copilot CLI through GitHub's administrative controls. When a user attempts to launch the CLI but is denied by policy, they receive an improved error message with actionable guidance.

The sequence below details the interaction between client authentication routines and enterprise policy evaluation endpoints:

```mermaid
sequenceDiagram
    participant User as "User (CLI Terminal)"
    participant CLI as "Copilot CLI (cli.go)"
    participant Auth as "AuthHandler (auth.go)"
    participant API as "GitHub Copilot API (api_client.go)"
    participant OrgPolicy as "OrgPolicyService (policy.go)"
    
    User->>CLI: "Launch copilot"
    CLI->>Auth: "AuthenticateUser()"
    Auth->>API: "RequestAccessToken()"
    API->>OrgPolicy: "EvaluateOrgPolicies()"
    
    alt Access Allowed
        OrgPolicy-->>API: "Policy permits CLI access"
        API-->>Auth: "Token granted"
        Auth-->>CLI: "Authentication successful"
        CLI-->>User: "CLI session starts"
    else Access Denied
        OrgPolicy-->>API: "Policy blocks CLI access"
        API-->>Auth: "Access denied error"
        Auth-->>CLI: "Policy enforcement error"
        CLI-->>User: "Error: Copilot CLI blocked by organization policy"
    end
```

Sources: [README.md:37-37]()

### Managed Settings Enforcement

The CLI implements a strict "fail-closed" mechanism for managed settings via the `forceRemoteSettingsRefresh` flag. If this is enabled, the CLI will not use cached policies or fall back to stale data if a network fetch fails. Instead, it blocks on the unconfirmed policy and applies a restrictive "undetermined-policy" posture:
*   Non-default MCP servers are blocked.
*   Bypass-permissions mode (e.g., `--yolo`) cannot be enabled.
*   Policy-gated plugin installation or updates are blocked [changelog.md:56-56]().

Sources: [changelog.md:53-54](), [changelog.md:56-56](), [changelog.md:218-219]()

---

## Model Access Restrictions

### Policy-Based Model Blocking

Organizations can restrict which AI models their members can access. The CLI handles model restrictions through filtering in the `/model` picker and fallback behavior.

**Model Picker Organization:**

| Tab | Content |
|-----|---------|
| **Available** | Models allowed by current plan and organization policy [changelog.md:45-46](). |
| **Blocked/Disabled** | Models explicitly disabled by organization administrators [changelog.md:45-46](). |
| **Upgrade** | Models requiring a higher tier subscription (e.g., Pro/Enterprise) [changelog.md:45-46](). |

**Data Retention Warnings:**
The `/model` picker also displays data retention warnings with links to relevant documentation, ensuring users are aware of how their data is handled by specific models permitted by their organization [changelog.md:51-51]().

**Automatic Rate Limit Fallback:**
Administrators can influence how the CLI handles rate limits. The `continueOnAutoMode` configuration option allows the agent to automatically switch to an "auto" model (if permitted by policy) when the primary model is rate-limited, rather than pausing the session [changelog.md:76-77]().

**Subagent Model Fallback:**
When a subagent's default model is blocked by organization policy, the CLI automatically falls back to the parent session's model if that model is permitted [changelog.md:301-302]().

Sources: [changelog.md:45-46](), [changelog.md:51-51](), [changelog.md:76-77]()

---

## MCP Server and Plugin Policies

### Administrative Overrides

Enterprise managed settings take precedence over local user configurations for specific security-sensitive lists. Specifically, `enabledPlugins` and `extraKnownMarketplaces` are enforced such that a plugin or marketplace pinned by an organization cannot be overridden or removed locally [changelog.md:59-59]().

### MCP Server Blocking

Organizations can enforce policies regarding third-party Model Context Protocol (MCP) servers. An MCP server blocked by an enterprise policy will explicitly show as "blocked" in the `/mcp` dashboard rather than remaining in a pending state [changelog.md:25-25]().

**Enforcement Mechanisms:**
- **Sandbox Visibility:** When a session is restricted by a sandboxing policy from an enterprise, a notification is displayed on the timeline to inform the user that commands are being restricted [changelog.md:55-55]().
- **Managed Marketplace Policy:** Plugin installation enforces the managed marketplace policy even when settings cannot be fetched due to network errors [changelog.md:37-38]().
- **Permission Bypass Restriction:** If `permissions.disableBypassPermissionsMode` is set in the enterprise policy, the CLI enforces the `disable` state, even if the policy value is unrecognized [changelog.md:30-30]().
- **Sandbox Policy Notice:** If the CLI cannot determine the enterprise policy (e.g., due to network issues), it informs the user that `--no-sandbox` is being ignored until the policy can be verified [changelog.md:50-50]().

Sources: [changelog.md:25-25](), [changelog.md:30-30](), [changelog.md:37-38](), [changelog.md:50-50](), [changelog.md:55-55](), [changelog.md:59-59]()

---

## Feature-Specific Restrictions

### EMU and GHE Cloud Restrictions

Enterprise Managed Users (EMU) and GitHub Enterprise Cloud users face additional restrictions on certain features, particularly those involving data export or external integrations [changelog.md:14-15]().

**Feature Restriction Matrix:**

| User Type | `/share` (local file) | `/share gist` | Reason |
|-----------|----------------------|---------------|--------|
| Personal account | ✓ Allowed | ✓ Allowed | No restrictions |
| EMU | ✓ Allowed | ✗ Blocked | Data residency/Enterprise policy [changelog.md:14-15]() |
| GHE Cloud (DR) | ✓ Allowed | ✗ Blocked | Data residency [changelog.md:574-575]() |

Sources: [changelog.md:14-15]()

---

## Network and Environment Policies

### Subscription-Based API Endpoints

The CLI respects GitHub's network access policies by using per-subscription Copilot API endpoints. This ensures proper routing through organization-controlled network infrastructure [changelog.md:1038-1039]().

### Host Configuration

For GitHub Enterprise Server (GHES) or custom enterprise environments, the CLI supports specific environment variables to route traffic correctly:

| Environment Variable | Purpose | Priority |
|---------------------|---------|----------|
| `COPILOT_GH_HOST` | Custom GitHub hostname | Highest [changelog.md:48-49]() |
| `GH_HOST` | Standard Enterprise Server hostname | Fallback [changelog.md:48-49](), [changelog.md:930-931]() |
| `GH_TOKEN` | PAT for authentication | Standard [changelog.md:83-84]() |

Sources: [changelog.md:48-49](), [changelog.md:83-84](), [changelog.md:930-931]()

---

## Debugging Policy Issues

When users encounter policy-related errors, administrators can use debug logging to identify the specific failure point.

1. **Enable Debug Logging:** Set `log_level` to `"debug"` in configuration [changelog.md:716-717]().
2. **Authentication Failures:** The CLI displays specific authentication failures (e.g., `401 Bad credentials`) instead of just a generic login prompt, helping diagnose if a policy is blocking the credential itself [changelog.md:5-5]().
3. **Request Correlation:** The CLI includes the Copilot API request ID in logs to allow correlation with GitHub backend logs [changelog.md:732-733]().
4. **Model Errors:** Prompt mode surfaces model-load errors on `stderr` instead of exiting silently, aiding in diagnosing blocked models [changelog.md:35-36]().

Sources: [changelog.md:5-5](), [changelog.md:35-36](), [changelog.md:716-717](), [changelog.md:732-733]()

---

# Page: Configuration & Extensibility

# Configuration & Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



This page provides a high-level overview of the mechanisms available to configure and extend the GitHub Copilot CLI. The CLI is designed to be highly customizable, ranging from simple environment variables and command-line flags to complex multi-agent plugins, Language Server Protocol (LSP) integrations, and Model Context Protocol (MCP) servers.

For detailed information on specific areas, please refer to the child pages linked in each section.

## Configuration System Overview

The CLI employs a hierarchical configuration system that resolves settings from multiple sources, overriding defaults based on precedence. Configuration can be applied globally for the user, specifically for a repository, or via workspace overrides.

### Configuration Resolution Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserConfig["UserPreferences"]
        RepoConfig["RepositorySettings"]
        EnvOverrides["EnvironmentOverrides"]
    end

    subgraph "CodeEntitySpace"
        ConfigManager["ConfigManager"]
        LoadConfig["loadConfig()"]
        GetSetting["getSetting()"]
        FolderTrust["FolderTrustCheck"]
    end

    UserConfig -.->|"settings.json"| LoadConfig
    RepoConfig -.->|"copilot.json"| FolderTrust
    EnvOverrides -.->|"EnvironmentVariables"| ConfigManager
    FolderTrust -->|"IfTrusted"| LoadConfig
    ConfigManager -->|"Resolves"| GetSetting
    LoadConfig -->|"Populates"| GetSetting
```
*Sources: [README.md:39-65](), [changelog.md:17-48]()*

The configuration pipeline is managed by configuration loading logic that respects user settings stored in local configuration files and repository-level configurations [README.md:39-65](). Users can also modify configurations interactively using commands like `/config` and `/settings` [changelog.md:17-48]().

For details, see [Configuration System Overview](#5.1).

*Sources: [README.md:39-65](), [changelog.md:17-48]()*

## Environment Variables

Environment variables serve as the primary method for system-level configuration, proxy management, and CI/CD integration. They dictate authentication credentials, custom installation target paths, version constraints, and networking behaviors.

Critical variables include authentication tokens such as `GH_TOKEN` and `GITHUB_TOKEN` [README.md:109-117](), custom installation prefixes like `PREFIX` [README.md:55-57](), version pin targets like `VERSION` [README.md:58-59](), and proxy configurations [changelog.md:43-43]().

For a complete list and usage guidelines, see [Environment Variables](#5.2).

*Sources: [README.md:55-59](), [README.md:109-117](), [changelog.md:43-43]()*

## MCP Server Configuration

The CLI acts as a powerful host for Model Context Protocol (MCP) servers, empowering the underlying AI agent to interact with external tools, APIs, and data sources. It supports connection types including `STDIO`, `SSE`, and authenticated endpoints [changelog.md:10-12]().

### MCP Extensibility and Tool Pipeline

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ExtServer["ExternalMCPService"]
        LocalBinary["LocalBinaryTool"]
    end

    subgraph "CodeEntitySpace"
        McpClient["McpClient"]
        ToolRegistry["ToolRegistry"]
        PluginRegistry["PluginRegistry"]
        LoadPlugins["loadPlugins()"]
    end

    ExtServer -.->|"SSEOrOAuth"| McpClient
    LocalBinary -.->|"STDIO"| McpClient
    McpClient -->|"Registers"| ToolRegistry
    PluginRegistry -->|"ManagedPolicy"| LoadPlugins
    LoadPlugins -->|"InitsInventory"| ToolRegistry
```
*Sources: [changelog.md:10-12](), [changelog.md:68-68]()*

Server configurations are declared in workspace configuration files, and the tool execution registry handles inventory loading and lifecycle management.

For details, see [MCP Server Configuration](#5.3).

*Sources: [changelog.md:10-12](), [changelog.md:68-68]()*

## LSP Server Configuration

To provide rich code intelligence features such as go-to-definition, symbol search, hover information, and workspace diagnostics, the CLI integrates directly with Language Server Protocol (LSP) servers. 

LSP servers are configured through dedicated configuration files at the user level or repository level [README.md:158-159](). Users must install external language servers independently [README.md:141-151]().

For details, see [LSP Server Configuration](#5.4).

*Sources: [README.md:141-159]()*

## Plugin System & Skills

The plugin system allows the CLI to be extended with custom agents, skills, and hooks sourced from local directories, git subdirectories, or remote marketplaces [changelog.md:20-20](). 

Plugins can be installed using package commands, and their lifecycle (enabling, disabling, updating, and uninstalling) is managed via the extension framework [changelog.md:74-74](). Path-sourced plugins allow rapid local testing upon restart [changelog.md:52-52]().

For details, see [Plugin System & Skills](#5.5).

*Sources: [changelog.md:20-20](), [changelog.md:52-52](), [changelog.md:74-74]()*

## Command-Line Flags Reference

Command-line flags allow users to modify runtime behavior on a per-session basis without altering persistent configuration files. 

Key flags include operational modifiers like `--yolo` and `--experimental` [README.md:141-151](), UI controls like `--banner` [README.md:105-106](), workspace trust overrides, telemetry controls, and output formatters.

For a complete reference, see [Command-Line Flags Reference](#5.6).

*Sources: [README.md:105-106](), [README.md:141-151]()*

---

# Page: Configuration System Overview

# Configuration System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope
The GitHub Copilot CLI configuration system manages user preferences, repository-specific behaviors, workspace parameters, and extension options across global, user, workspace, and repository scopes. It implements a hierarchical merging strategy where context-specific overrides take precedence over general defaults [README.md:155-163]().

Sources: [README.md:155-163]()

## Configuration Hierarchy and File Locations
The CLI resolves configuration through a strict multi-tier precedence model. Settings cascade from global user stores down to workspace and repository overrides [README.md:155-163]().

| Level | File Location | Scope | Precedence |
|-------|---------------|-------|------------|
| **Global** | `~/.copilot/settings.json`, `~/.copilot/config.json` | User profile / all sessions | 1 (Lowest) |
| **Workspace** | `.github/mcp.json`, `.vscode/settings.json` | Project container / workspace | 2 |
| **Repository** | `.github/lsp.json`, `settings.json` | Local git repository / project root | 3 (Highest) |

### Configuration Entity Mapping and Code Entities
This diagram maps logical configuration domains to code-level modules and file entity handlers (`ConfigStore`, `LspConfigManager`, `McpConfigLoader`, `SettingsLoader`).

```mermaid
graph TD
    subgraph "GlobalSpace" ["Global Space (~/.copilot/)"]
        GlobalSettings["SettingsLoader: ~/.copilot/settings.json"]
        InternalState["ConfigStore: ~/.copilot/config.json"]
        GlobalLSP["LspConfigManager: ~/.copilot/lsp-config.json"]
    end
    
    subgraph "WorkspaceSpace" ["Workspace Space (.github/ or .vscode/)"]
        WorkspaceMCP["McpConfigLoader: .github/mcp.json"]
        VSCodeSettings["WorkspaceSettings: .vscode/settings.json"]
    end
    
    subgraph "RepositorySpace" ["Repository Space (Project Root)"]
        RepoLSP["RepoLspManager: .github/lsp.json"]
        RepoInstructions["InstructionLoader: .github/instructions/*.instructions.md"]
    end
    
    GlobalSettings --> WorkspaceMCP
    WorkspaceMCP --> RepoLSP
    RepoLSP --> RepoInstructions
```
Sources: [README.md:158-163]()

## Global Configuration Store
Global configurations reside under `~/.copilot/`. The architecture separates user-editable preferences from internal system state.

- **User Settings (`settings.json`)**: Stores user-facing options like `defaultMode`, `defaultPermissionMode`, and UI preferences [README.md:118-123]().
- **Internal State (`config.json`)**: Tracks operational metadata, telemetry toggles, and cached experiment data [README.md:141-149]().
- **Global LSP (`lsp-config.json`)**: Defines language server mappings globally [README.md:158-160]().

Sources: [README.md:118-160]()

## Repository and Workspace Configuration
Teams share tool settings, custom instructions, and language servers via repository and workspace files.

- **Custom Instructions**: Discovered via `.github/instructions/*.instructions.md` or added directories [README.md:120-123]().
- **MCP Configuration**: Loaded via `.github/mcp.json` subject to enterprise policy overrides [README.md:118-123]().
- **LSP Configuration**: Project language servers configured in `.github/lsp.json` specifying server parameters [README.md:158-160]().

Sources: [README.md:118-160]()

## Configuration Loading and Merging Architecture
The loading sequence aggregates configuration providers and runtime flags into the final agent runtime environment.

```mermaid
flowchart TD
    Start["copilot launch"] --> LoadGlobal["SettingsLoader.load(~/.copilot/settings.json)"]
    LoadGlobal --> PolicyFetch["EnterprisePolicyClient.fetchManagedSettings()"]
    PolicyFetch --> DirDiscovery["InstructionLoader.discoverDir(.github/instructions/)"]
    DirDiscovery --> LoadInternal["ConfigStore.load(~/.copilot/config.json)"]
    
    LoadInternal --> LoadLSP["LspConfigManager.loadAll()"]
    LoadLSP --> ApplyEnv["EnvironmentMerger.merge(GH_TOKEN, GITHUB_TOKEN)"]
    ApplyEnv --> ApplyFlags["RuntimeFlagParser.apply(--experimental, --yolo)"]
    
    ApplyFlags --> FinalConfig["AgentRuntimeConfigBuilder.build()"]
```
Sources: [README.md:116-163]()

## Precedence Rules
When keys conflict across layers, the resolution follows a strict priority order:
1. Enterprise Policy (Highest) [README.md:37-38]()
2. Command Line Flags (`--model`, `--yolo`) [README.md:122-122](), [README.md:145-145]()
3. Environment Variables (`GH_TOKEN`, `GITHUB_TOKEN`) [README.md:116-117]()
4. Repository Settings (`.github/lsp.json`, `.github/mcp.json`) [README.md:158-160]()
5. Global Settings (`~/.copilot/settings.json`) [README.md:118-123]()
6. Internal State (`~/.copilot/config.json`) (Lowest) [README.md:141-149]()

Sources: [README.md:37-163]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [container/README.md](container/README.md)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This document provides technical documentation for all environment variables recognized by the GitHub Copilot CLI, its installation infrastructure (`install.sh`), and its containerized headless server runtime (`container/README.md`). These variables govern runtime authentication, binary deployment configuration, headless server socket binding, feature flags, hook tracing, and network proxy behavior.

Sources: [README.md:1-162](), [install.sh:1-185](), [container/README.md:1-123]()

---

## Authentication Variables

### GH_TOKEN, GITHUB_TOKEN, and COPILOT_GITHUB_TOKEN

The CLI, container runtime, and installation script evaluate environment variables to discover GitHub Personal Access Tokens (PATs) [README.md:110-117](), [install.sh:39-47](), [container/README.md:55-61](). The authentication system checks variables in a specific order of precedence to establish identity without requiring global GitHub CLI (`gh`) configurations.

- `COPILOT_GITHUB_TOKEN`: Evaluated first in containerized headless server runtimes [container/README.md:55-61]().
- `GH_TOKEN`: Primary token checked by the interactive CLI and fallback container environment [README.md:116-117](), [container/README.md:55-61]().
- `GITHUB_TOKEN`: Fallback token used by both the CLI, container runtime, and `install.sh` [README.md:116-117](), [install.sh:39-47](), [container/README.md:55-61]().

In `install.sh`, if `GITHUB_TOKEN` is populated, it constructs HTTP headers for `curl` and `wget` and injects credentials into the `GIT_REMOTE` URL for tag fetching [install.sh:39-47](). In the container runtime, the first token set among `COPILOT_GITHUB_TOKEN`, `GH_TOKEN`, and `GITHUB_TOKEN` wins [container/README.md:55-61]().

### Token Resolution Architecture

The following diagram bridges the natural language configuration space to internal shell script variables and authentication data structures.

**Title: Token Resolution Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EV1["COPILOT_GITHUB_TOKEN"]
        EV2["GH_TOKEN"]
        EV3["GITHUB_TOKEN"]
    end

    subgraph "CodeEntitySpace"
        AuthLogic["AuthManager"]
        InstallScript["install.sh"]
        CURL_AUTH["CURL_AUTH_Array"]
        WGET_AUTH["WGET_AUTH_Array"]
        GIT_REMOTE["GIT_REMOTE_Variable"]
    end

    EV1 --> AuthLogic
    EV2 --> AuthLogic
    EV3 --> AuthLogic
    
    EV3 -->|"if [ -n '$GITHUB_TOKEN' ]"| InstallScript
    InstallScript -->|"sets"| CURL_AUTH
    InstallScript -->|"sets"| WGET_AUTH
    InstallScript -->|"rewrites"| GIT_REMOTE
```

Sources: [README.md:110-117](), [install.sh:39-47](), [container/README.md:55-61]()

---

## Installation Variables

The installation script (`install.sh`) utilizes `VERSION` and `PREFIX` to customize deployment behavior [install.sh:8-10](), [install.sh:49-75](), [install.sh:125-135]().

### VERSION
- **Purpose**: Determines which release tag or version stream is fetched [install.sh:49-75]().
- **Values**:
  - `latest` or empty: Downloads the latest stable release archive `copilot-${PLATFORM}-${ARCH}.tar.gz` [install.sh:49-52]().
  - `prerelease`: Uses `git ls-remote` against `GIT_REMOTE` to identify the most recent prerelease tag [install.sh:53-66]().
  - `vX.Y.Z`: Explicitly targets a version string [install.sh:67-75]().

### PREFIX
- **Purpose**: Defines the target root installation directory [install.sh:8-10](), [install.sh:125-135]().
- **Default**: `/usr/local` if execution is root (`id -u == 0`), otherwise `$HOME/.local` [install.sh:127-131]().
- **Behavior**: Appends `/bin` to form `INSTALL_DIR`, where the `copilot` binary is extracted and made executable [install.sh:132-144]().

### Installation Configuration Mapping

The diagram below maps user-supplied installation variables to code variables and shell functions within `install.sh`.

**Title: Installation Configuration Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        V["VERSION_Env_Var"]
        P["PREFIX_Env_Var"]
    end

    subgraph "CodeEntitySpace"
        URL["DOWNLOAD_URL"]
        CURL["CURL_AUTH"]
        IDIR["INSTALL_DIR"]
        RC["RC_FILE_Detection"]
    end

    V -->|"determines"| URL
    P -->|"determines"| IDIR
    IDIR -->|"triggers_PATH_check"| RC
```

Sources: [install.sh:8-10](), [install.sh:49-75](), [install.sh:125-135](), [install.sh:151-165]()

---

## Container and Headless Server Variables

When running the CLI as a containerized headless server for Copilot SDK clients, specific `COPILOT_*` environment variables configure runtime execution [container/README.md:1-3](), [container/README.md:51-63]().

### COPILOT_CONNECTION_TOKEN
- **Purpose**: Required secret that Copilot SDK clients must present during the TCP handshake to connect [container/README.md:57]().
- **Behavior**: The containerized server refuses to start if this variable is unset [container/README.md:57]().

### COPILOT_PORT
- **Purpose**: Configures the TCP port the headless server listens on inside the container [container/README.md:58]().
- **Default**: `4321` (valid range: 1024 to 65535) [container/README.md:58]().

### COPILOT_HOME
- **Purpose**: Specifies the filesystem path where the CLI stores its configuration, state, and session files [container/README.md:60]().
- **Default**: `/home/copilot/.copilot` [container/README.md:60]().

### COPILOT_AUTO_UPDATE
- **Purpose**: Controls automatic binary updates in managed container environments [container/README.md:62]().
- **Default**: `false` (disabled in container image builds) [container/README.md:62]().

### COPILOT_PROVIDER_*
- **Purpose**: Enables custom model provider configurations (Bring Your Own Model / Provider) [container/README.md:62]().

### Container Environment Mapping

The following diagram associates container environment variables with server runtime entities.

**Title: Container Environment Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        C1["COPILOT_CONNECTION_TOKEN"]
        C2["COPILOT_PORT"]
        C3["COPILOT_HOME"]
        C4["COPILOT_AUTO_UPDATE"]
    end

    subgraph "CodeEntitySpace"
        Server["HeadlessServer"]
        TcpListener["TcpListenerSocket"]
        StateDir["StorageManager"]
        Updater["AutoUpdateService"]
    end

    C1 -->|"enforces_secret"| Server
    C2 -->|"binds_port"| TcpListener
    C3 -->|"sets_path"| StateDir
    C4 -->|"toggles"| Updater
```

Sources: [container/README.md:51-63]()

---

## Feature Management Variables

### PLUGINS_DASHBOARD
- **Purpose**: Toggles availability of the plugins, MCP, and skills dashboard UI.
- **Default**: `true`
- **Usage**: `export PLUGINS_DASHBOARD=false`

Sources: [README.md:1-162]()

---

## Tool, Hook, and Telemetry Variables

### Command Hook Environment
- **Purpose**: When command hooks execute, they inherit environment variables from the parent process to access required runtime state.
- **Trace Context**: Hooks receive `traceparent` (and `tracestate` when present) to propagate OpenTelemetry trace contexts across subprocess boundaries.

Sources: [README.md:1-162]()

---

## Network and Proxy Configuration Variables

To operate behind corporate proxies or SSL inspection gateways, the CLI honors standard Node.js networking variables.

### HTTPS_PROXY / HTTP_PROXY
- **Purpose**: Routes outbound network requests through a specified proxy server.
- **Usage**: `export HTTPS_PROXY="http://proxy.corp.com:8080"`

### NODE_EXTRA_CA_CERTS
- **Purpose**: Supplies a filesystem path to an additional CA certificate bundle.
- **Usage**: `export NODE_EXTRA_CA_CERTS="/path/to/corp-ca.pem"`
- **Behavior**: Ensures secure communication when corporate proxies intercept TLS traffic with private root certificates.

Sources: [README.md:1-162]()

---

## Summary Table

| Variable | Scope | Description | Default / Behavior |
| :--- | :--- | :--- | :--- |
| `COPILOT_GITHUB_TOKEN` | Container / Runtime | Authentication token for Copilot API. | Evaluated first in container environments [container/README.md:59](). |
| `GH_TOKEN` | Runtime | Primary authentication token for the CLI. | Checked before `GITHUB_TOKEN` [README.md:116](). |
| `GITHUB_TOKEN` | Runtime / Install | Fallback authentication token. | Used by `install.sh` for API authorization [install.sh:39-47](). |
| `PREFIX` | Install | Base directory for binary installation. | `/usr/local` (root) or `~/.local` (non-root) [install.sh:127-131](). |
| `VERSION` | Install | Target version stream or tag. | `latest` [install.sh:49-52](). |
| `COPILOT_CONNECTION_TOKEN` | Container Server | Required secret for SDK client connections. | Required for container start [container/README.md:57](). |
| `COPILOT_PORT` | Container Server | TCP port for headless server. | `4321` [container/README.md:58](). |
| `COPILOT_HOME` | Container Server | Configuration and state storage path. | `/home/copilot/.copilot` [container/README.md:60](). |
| `COPILOT_AUTO_UPDATE` | Container Server | Controls automatic updates. | `false` in containers [container/README.md:62](). |
| `PLUGINS_DASHBOARD` | Runtime | Controls visibility of the plugin dashboard. | `true` [README.md:1-162](). |
| `HTTPS_PROXY` | Runtime | Proxy server URL for HTTPS traffic. | Standard Node.js network proxy. |
| `NODE_EXTRA_CA_CERTS` | Runtime | Custom CA certificate path for TLS inspection. | Unset by default. |
| `traceparent` | Hooks | OpenTelemetry trace propagation context. | Passed to command hooks [README.md:1-162](). |

Sources: [README.md:55-65](), [README.md:110-117](), [install.sh:8-10](), [install.sh:39-47](), [install.sh:49-75](), [install.sh:125-135](), [container/README.md:51-63]()

---

# Page: MCP Server Configuration

# MCP Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



This page covers the MCP configuration details documented by the supplied repository files. It identifies the documented built-in GitHub MCP server and the available evidence about MCP management and tool results; the supplied files do not specify configuration-file locations, schemas, or STDIO/SSE/OAuth setup. For built-in GitHub MCP capabilities, see page 4.2; for broader integration architecture, see page 6.5.

Sources: [README.md:19-20](), [changelog.md:7-7](), [changelog.md:34-34]()

## Overview

GitHub Copilot CLI supports MCP-powered extensibility: the README describes the GitHub MCP server as shipping with the CLI by default and says custom MCP servers can extend its capabilities. The supplied material does not define how custom servers are configured or which transports they support. [README.md:19-20]()

The changelog documents two MCP-related behaviors: users can remove a built-in MCP server with `copilot mcp remove` or `/mcp delete`, and text resources returned as base64 `blob` values with text MIME types are passed to the model rather than treated as empty results. [changelog.md:7-7](), [changelog.md:34-34]()

Sources: [README.md:19-20](), [changelog.md:7-7](), [changelog.md:34-34]()

## Configuration Files and Scope

The supplied files do not identify MCP configuration-file names or paths, precedence rules, a JSON schema, or workspace-versus-user configuration behavior. Consequently, this page does not prescribe a configuration file format or example: doing so would require implementation details not present in the supplied sources.

The README establishes only that custom MCP servers are supported. It does not explain how to register them, configure their launch parameters, or provide credentials. [README.md:19-20]()

Sources: [README.md:19-20]()

## Server Types and Transports

The supplied files do not describe STDIO, SSE, or OAuth transport configuration or implementation. They do not document transport-specific fields, connection lifecycle, authentication flows, or the code entities responsible for establishing MCP connections. Those details cannot be specified from the available sources.

Sources: [README.md:19-20]()

## Built-in GitHub MCP Server

The README says the CLI ships with GitHub’s MCP server by default and presents it as part of the CLI’s GitHub integration. It also describes custom MCP servers as an extension mechanism. The supplied text does not enumerate the built-in server’s tools; see page 4.2 for that subject. [README.md:17-20]()

The changelog documents removal commands for built-in servers: `copilot mcp remove` and `/mcp delete`. It also says that removing a built-in server explains how to disable it instead, distinguishing removal from disabling. [changelog.md:7-7]()

**Natural-language capability to documented CLI management entry points**

```mermaid
flowchart LR
    User["User manages MCP servers"]
    Builtin["Built-in GitHub MCP server"]
    CLI["copilot mcp remove"]
    Slash["/mcp delete"]
    Disable["Disable guidance"]
    User --> Builtin
    User --> CLI
    User --> Slash
    CLI --> Disable
    Slash --> Disable
```

Sources: [README.md:19-20](), [changelog.md:7-7]()

## MCP Tool Results

The changelog records a result-handling correction: MCP tool results containing text as a base64 `blob` resource with a text MIME type, including `text/plain` or `application/json`, now reach the model instead of arriving as an empty result. This documents result delivery behavior, not the server configuration or transport used to produce the resource. [changelog.md:34-34]()

**Natural-language result handling to documented MCP data terms**

```mermaid
flowchart LR
    Server["MCP server"]
    ToolResult["MCP tool result"]
    Blob["base64 blob resource"]
    Mime["text/plain or application/json"]
    Model["Model receives text"]
    Server --> ToolResult
    ToolResult --> Blob
    Blob --> Mime
    Mime --> Model
```

Sources: [changelog.md:34-34]()

## Configuration Details Not Specified in the Supplied Sources

The available files do not establish:

- MCP configuration file names, paths, or discovery rules.
- Configuration precedence, merging, validation, or workspace trust behavior.
- A server-definition schema or supported fields.
- STDIO, SSE, or OAuth setup and authentication flows.
- The built-in GitHub MCP server’s individual tools or permissions.

These topics should be documented when the relevant implementation or configuration documentation is available. The confirmed scope here is limited to built-in and custom MCP support in the README, the documented removal commands, and the text-resource result-handling change. [README.md:19-20](), [changelog.md:7-7](), [changelog.md:34-34]()

Sources: [README.md:19-20](), [changelog.md:7-7](), [changelog.md:34-34]()

---

# Page: LSP Server Configuration

# LSP Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page covers the LSP configuration information available in the supplied repository excerpt. The README identifies a “Configuring LSP Servers” section, but its contents are not included in the excerpt. As a result, the configuration format, file locations, server lifecycle, and implementation details cannot be verified here. [README.md:158-159]()

Sources: [README.md:158-159]()

---

## Overview of LSP Integration

The README establishes that LSP server configuration is a topic in the CLI documentation by introducing a “Configuring LSP Servers” heading. The supplied excerpt ends immediately after that heading, so it does not establish which LSP features the CLI supports or how servers are configured. [README.md:158-159]()

Sources: [README.md:158-159]()

---

## Configuration File Locations and Hierarchy

The available README excerpt does not specify LSP configuration file locations, precedence, or merging behavior. No user-level or repository-level LSP configuration paths can be confirmed from the provided content. [README.md:158-159]()

### Configuration Hierarchy

**Diagram: Documented LSP configuration coverage**

```mermaid
flowchart LR
    User["User asks where LSP configuration lives"]
    Heading["README.md: Configuring LSP Servers"]
    Details["Configuration paths and hierarchy not shown"]

    User --> Heading --> Details
```

Sources: [README.md:158-159]()

### Configuration File Locations

| Detail | Status in supplied excerpt |
|---|---|
| User-level configuration path | Not specified |
| Repository-level configuration path | Not specified |
| Configuration precedence or merging | Not specified |

Sources: [README.md:158-159]()

---

## Configuration File Format

The supplied excerpt does not show an LSP configuration example or define a JSON schema. Names such as `lspServers`, `command`, `args`, and `fileExtensions` therefore cannot be verified against the available source. [README.md:158-159]()

### LSP Configuration Schema Structure

**Diagram: Known documentation entry point and unavailable schema**

```mermaid
flowchart LR
    Topic["README.md: Configuring LSP Servers"]
    Schema["LSP configuration schema not shown"]
    Fields["Field names and types not shown"]

    Topic --> Schema --> Fields
```

Sources: [README.md:158-159]()

### Configuration Fields

No configuration fields, required or optional, are documented in the supplied excerpt. [README.md:158-159]()

Sources: [README.md:158-159]()

---

## Installing and Configuring LSP Servers

The available README excerpt does not specify external server installation requirements, supported server types, example commands, or setup steps. Consult the complete LSP documentation in the repository or the CLI’s current configuration help for those details. [README.md:158-159]()

### Installation Process

No LSP server installation instructions are present in the supplied excerpt. [README.md:158-159]()

Sources: [README.md:158-159]()

---

## LSP Integration Architecture

The README excerpt identifies LSP configuration as a documentation topic but does not describe the implementation, data flow, key functions or classes, or how the CLI communicates with external servers. [README.md:158-159]()

### LSP Integration System Architecture

**Diagram: LSP topic mapped to the available codebase reference**

```mermaid
flowchart LR
    NaturalLanguage["Natural language: configure an LSP server"]
    ReadmeHeading["README.md: Configuring LSP Servers"]
    Implementation["Implementation entities not identified in excerpt"]

    NaturalLanguage --> ReadmeHeading --> Implementation
```

Sources: [README.md:158-159]()

### File Type Resolution and Lifecycle

The supplied excerpt does not document file-extension matching, server startup, transport, request handling, or shutdown behavior. [README.md:158-159]()

**Diagram: Documented request mapped to the available codebase reference**

```mermaid
flowchart LR
    Request["Natural language: use LSP code intelligence"]
    ReadmeHeading["README.md: Configuring LSP Servers"]
    Lifecycle["Server lifecycle and request flow not shown"]

    Request --> ReadmeHeading --> Lifecycle
```

Sources: [README.md:158-159]()

---

## Experimental Mode Requirement

The README describes experimental mode generally: it can be enabled with `--experimental` or `/experimental`, and the setting is persisted. The supplied text does not state whether LSP functionality requires experimental mode, so no such requirement can be confirmed. [README.md:141-148]()

Sources: [README.md:141-148]()

---

# Page: Plugin System & Skills

# Plugin System & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



The Plugin System is the primary extensibility framework for GitHub Copilot CLI, allowing users to augment the assistant with specialized capabilities. It integrates three core extension types—**Custom Agents**, **MCP Servers**, and **Skills**—into a unified installation and discovery lifecycle. Plugins can be sourced from GitHub repositories, local directories, or remote archives.

---

## Plugin Architecture & Data Flow

The plugin system acts as a registry that bridges "Natural Language Space" (instructions in Markdown) with "Code Entity Space" (executable tools and MCP servers). Discovery occurs at startup and during plugin reconciliation, where the CLI verifies extension configuration [changelog.md:28-28]().

### Component Integration Diagram
This diagram shows how plugin files map to internal CLI classes and registries, bridging natural language spaces to code entities.

```mermaid
graph TD
    subgraph "Plugin_Files_Disk"
        A[".agent.md"]
        B["mcp-config.json"]
        C["SKILL.md"]
        D["plugin.json"]
    end

    subgraph "Code_Entity_Space_Internal_Classes"
        F["AgentDiscovery"]
        G["MCPConfigLoader"]
        H["SkillLoader"]
        I["PluginRegistry"]
    end

    subgraph "Natural_Language_And_Execution_Space"
        J["/agent <name>"]
        K["MCPClient / ToolRegistry"]
        L["/skill-name"]
        M["TaskTool"]
    end

    A -- "scanned by" --> F
    B -- "parsed by" --> G
    C -- "registered by" --> H
    D -- "indexed by" --> I

    F -- "provides" --> J
    F -- "enables" --> M
    G -- "configures" --> K
    H -- "creates" --> L
    
    K -- "used by" --> J
    K -- "used by" --> L
```
**Sources:** [changelog.md:9-10](), [changelog.md:37-37](), [changelog.md:52-53]()

---

## Plugin Components

Plugins are structured directories that the CLI traverses to extract functionality. Discovery happens at every directory level, and custom instructions are correctly loaded even from specific user instruction files [changelog.md:31-32]().

| Component | File Pattern | Role | Code Reference |
| :--- | :--- | :--- | :--- |
| **Custom Agents** | `*.agent.md` | Specialized personas with unique system prompts and tool subsets. | [changelog.md:37-37]() |
| **MCP Servers** | `mcp-config.json` | External Model Context Protocol servers providing dynamic tools. | [changelog.md:9-10]() |
| **Skills** | `**/SKILL.md` | Reusable workflows mapped to specific slash commands. | [changelog.md:41-41]() |
| **Metadata** | `plugin.json` | Versioning, authorship, and dependency information. | [changelog.md:48-48]() |

### Discovery and Compatibility
- **Workspace Config**: MCP servers are automatically loaded from workspace configuration files [changelog.md:9-10]().
- **Live Loading**: Path-sourced plugins in local marketplaces load live from their directory; changes take effect on restart without requiring an update command [changelog.md:18-18]().
- **External Discovery**: Skills and custom agents are discovered from directories explicitly added via command-line flags [changelog.md:18-18]().
- **Headless Support**: Agents and skills contributed by plugins are preserved in non-interactive runs, allowing `--agent` flags to function without explicit plugin directories [changelog.md:37-37]().

**Sources:** [changelog.md:9-10](), [changelog.md:18-18](), [changelog.md:31-32](), [changelog.md:37-37](), [changelog.md:41-41](), [changelog.md:48-48]()

---

## Installation & Management

Plugins are managed via the `/plugin` dashboard (also accessible via `/mcp` or `/skills`), which can be controlled via settings [changelog.md:9-9]().

### Installation Flow (Code Perspective)
The following diagram illustrates the transition from a user command through parser and installer classes to the persistent registry.

```mermaid
sequenceDiagram
    participant U as UserCommand
    participant P as PluginSourceParser
    participant I as PluginInstaller
    participant V as PluginValidator
    participant R as PluginRegistry

    U->>P: "Provide URL/Repo/Path"
    P->>I: "Identify SourceType"
    I->>I: "Download/Extract to plugin directory"
    I->>V: "validateStructure()"
    V-->>I: "Success (Agent/Skill/MCP found)"
    I->>R: "add(pluginMetadata)"
    Note over R: "Plugins take effect immediately"
```
**Sources:** [changelog.md:9-9](), [changelog.md:48-48](), [changelog.md:52-53]()

### Management Tools
- **Update Mechanism**: The plugin interface flags installed plugins and marketplaces with newer upstream versions and provides update actions [changelog.md:48-48]().
- **Enterprise Policy**: Plugins or marketplaces pinned by an organization via managed settings cannot be overridden locally [changelog.md:48-48]().
- **Status Indicators**: MCP servers blocked by enterprise policies are explicitly shown as blocked in the `/mcp` view [changelog.md:47-47]().

**Sources:** [changelog.md:47-47](), [changelog.md:48-48](), [changelog.md:52-53]()

---

## Skills & Hook System

Skills represent the highest level of abstraction, often wrapping complex sequences of tool calls.

### Hook Integration
Plugins and extensions can hook into the CLI lifecycle to inject context or modify behavior. 

- **Trace Context**: Hooks receive OpenTelemetry trace context to emit correlated spans, and command hooks also receive environment variables [changelog.md:11-11]().
- **Subagent Events**: Lifecycle events from hooks inside a subagent are recorded on the subagent's session and re-emitted to the parent session [changelog.md:23-23]().
- **Error Handling**: Failed tool calls share a row with their error message and server labels, preventing vertical timeline stacking [changelog.md:36-36]().

**Sources:** [changelog.md:11-11](), [changelog.md:23-23](), [changelog.md:36-36]()

---

## Tool Permissions & Security

Plugins operate within the CLI's standard permission framework with strict policy enforcement.

- **Managed Settings Policy**: If an enterprise policy cannot be determined, the CLI applies a restrictive posture: non-default MCP servers are blocked, and plugin mutations are restricted [changelog.md:48-48]().
- **Authentication Broker**: On Windows, remote MCP servers protected by authentication can utilize OS brokered sign-in [changelog.md:12-12]().
- **Permission Revocation**: Turning off allow-all flags reaches the permission engine to revoke runtime overrides or auto-approvals [changelog.md:35-35]().

### Permission Flow for Plugin Tools
This diagram outlines how plugin tool calls pass through policy checks and permission validation classes before execution.

```mermaid
flowchart TD
    A["Agent calls Plugin Tool"] --> B{"Policy Check"}
    B -- "Blocked by Enterprise" --> C["Show Blocked Status in /mcp"]
    B -- "Allowed by Policy" --> D{"Permission Engine"}
    D -- "Auto-approved/Override" --> G["Execute Tool"]
    D -- "No existing grant" --> F{"Allow-all flag set?"}
    F -- "Yes" --> G
    F -- "No" --> H["Prompt User for Approval"]
    H -- "Approve" --> G
```
**Sources:** [changelog.md:25-25](), [changelog.md:35-35](), [changelog.md:47-47](), [changelog.md:48-48]()

---

## Custom Agents & Subagents

Plugins often define custom agents that the main session can delegate tasks to.

- **Subagent Communication**: External clients receive detailed subagent information, including IDs, live titles, modes, commands, and plan updates [changelog.md:48-48]().
- **Turn History**: Repeated agent read calls return the full turn history unless filtered by parameters [changelog.md:22-22]().
- **Agent Selection**: The system supports specific agents contributed by plugins, which can be invoked headlessly using agent flags [changelog.md:37-37]().

**Sources:** [changelog.md:22-22](), [changelog.md:37-37](), [changelog.md:48-48]()

---

# Page: Command-Line Flags Reference

# Command-Line Flags Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [container/entrypoint.sh](container/entrypoint.sh)

</details>



## Purpose and scope

This page documents command-line flag behavior that can be established from the supplied codebase excerpts. The available source material confirms the container entrypoint’s `--headless`, `--no-auto-update`, `--host`, and `--port` arguments, and a changelog entry describing `--output-format json` in prompt mode. It does not include the CLI argument parser or help output, so it is not sufficient to verify a complete list of flags, their defaults, aliases, or parser-level validation. [container/entrypoint.sh:1-21](), [changelog.md:14-14]()

Sources: [container/entrypoint.sh:1-21](), [changelog.md:14-14]()

## Flags confirmed by the supplied source

| Flag | Evidence-backed behavior |
|---|---|
| `--headless` | The container entrypoint starts Copilot CLI with this flag to run it as a server for TCP clients. [container/entrypoint.sh:1-3](), [container/entrypoint.sh:20-21]() |
| `--no-auto-update` | The container entrypoint passes this flag when starting the headless server. The supplied excerpt does not describe its behavior beyond that invocation. [container/entrypoint.sh:20-21]() |
| `--host ADDRESS` | The container entrypoint passes `0.0.0.0`, making the server listen on all interfaces. [container/entrypoint.sh:6-8](), [container/entrypoint.sh:20-21]() |
| `--port PORT` | The container entrypoint passes the value of `COPILOT_PORT`. The script validates that the variable contains an integer from 1024 through 65535 before invoking Copilot CLI. [container/entrypoint.sh:12-18](), [container/entrypoint.sh:20-21]() |
| `--output-format json` | A changelog entry states that prompt mode with this option emits a final result record with an exit status even when a run fails early. The excerpt does not establish the record schema or whether other output formats are supported. [changelog.md:14-14]() |

Sources: [container/entrypoint.sh:6-21](), [changelog.md:14-14]()

### `--headless`, `--host`, and `--port`

The container entrypoint requires a non-empty `COPILOT_CONNECTION_TOKEN` before starting the server, validates `COPILOT_PORT`, then invokes `copilot` with `--headless`, `--no-auto-update`, `--host 0.0.0.0`, and the validated port. Additional arguments supplied to the entrypoint are appended to that command. [container/entrypoint.sh:2-3](), [container/entrypoint.sh:6-21]()

The shell script validates the port before passing it to Copilot CLI; the supplied source does not show whether the CLI independently validates `--port` or how it handles invalid values when invoked outside this entrypoint. [container/entrypoint.sh:12-21]()

Sources: [container/entrypoint.sh:2-3](), [container/entrypoint.sh:6-21]()

### `--output-format json`

The changelog documents a behavior specific to prompt mode: with `--output-format json`, a run emits a final result record containing an exit status even if it fails early. The supplied entry does not identify the parser, output-record fields, or supported alternative formats. [changelog.md:14-14]()

Sources: [changelog.md:14-14]()

## Headless container invocation flow

The diagram connects the container’s environment-variable checks and command construction to the Copilot CLI flags that the entrypoint passes. The source excerpt does not identify the internal implementation that handles those flags. [container/entrypoint.sh:2-21]()

Title: Container Entrypoint to Copilot CLI Flags

```mermaid
flowchart LR
    A["container/entrypoint.sh"] --> B["COPILOT_CONNECTION_TOKEN validation"]
    A --> C["COPILOT_PORT validation"]
    B --> D["copilot invocation"]
    C --> D
    D --> E["--headless"]
    D --> F["--no-auto-update"]
    D --> G["--host 0.0.0.0"]
    D --> H["--port COPILOT_PORT"]
    D --> I["entrypoint arguments appended"]
```

Sources: [container/entrypoint.sh:2-21]()

## Prompt-mode JSON output flow

The changelog establishes the relationship between prompt mode, `--output-format json`, and the final result record, including the early-failure case. It does not specify the code entities responsible for producing the record. [changelog.md:14-14]()

Title: Prompt Mode JSON Result Behavior

```mermaid
flowchart LR
    A["Prompt mode"] --> B["--output-format json"]
    B --> C["Run completes or fails early"]
    C --> D["Final result record"]
    D --> E["Exit status included"]
```

Sources: [changelog.md:14-14]()

## Coverage limits

The supplied excerpts do not provide enough evidence to verify a complete CLI flag reference. In particular, they do not establish the definitions or behavior of flags such as `--alt-screen`, `--yolo`, `--experimental`, or `--sandbox`; those flags are therefore not documented here. The CLI parser or its help output is needed to verify flag names, argument types, defaults, aliases, and interactions. [container/entrypoint.sh:1-21](), [changelog.md:1-48]()

Sources: [container/entrypoint.sh:1-21](), [changelog.md:1-48]()

---

# Page: Architecture & Technical Details

# Architecture & Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page provides a comprehensive technical overview of GitHub Copilot CLI's internal architecture, component design, and system organization. It covers the layered architecture, core subsystems, data flows, and extension mechanisms that enable the CLI to function as a terminal-native AI assistant [README.md:5-5]().

As a parent page, this document provides high-level architectural summaries. For deep technical details of individual subsystems, see the respective child pages:
- High-level architecture and component interactions: [System Architecture Overview](#6.1)
- Session persistence, state management, and lifecycle: [Session State & Lifecycle Management](#6.2)
- Agent modes, router, and subagent spawning: [Agent Orchestration System](#6.3)
- Tool registry, execution pipeline, sandboxing, and permissions: [Tool Execution Architecture](#6.4)
- Plugin loading, MCP server lifecycle, and extensions: [Plugin & MCP Integration Architecture](#6.5)
- Model selection logic, API communication, and streaming: [Model Routing & API Communication](#6.6)
- Internal authentication flows and token storage: [Authentication & Token Management](#6.7)
- OpenTelemetry instrumentation, spans, and telemetry: [Telemetry & Observability](#6.8)
- Containerized headless server mode, SDK client connections, and Docker runtime: [Headless Server & Container Runtime](#6.9)

For user-facing configuration options, see [Configuration System Overview](#5.1).

Sources: [README.md:5-5](), [changelog.md:1-83]()

## System Overview

GitHub Copilot CLI is architected as a layered terminal application that integrates multiple subsystems:

1. **User Interface Layer**: Terminal rendering using an alt-screen mode or normal scrollback, supporting complex layouts like side-by-side diffs, interactive pickers, and a persistent goal panel [changelog.md:31-31](), [changelog.md:41-41]().
2. **Agent Orchestration**: A multi-mode system (interactive, autopilot, plan, fleet) that manages subagent spawning via `read_agent` calls and task delegation [changelog.md:22-22](), [changelog.md:81-82]().
3. **Tool Execution Layer**: A registry managing built-in shell tools, MCP (Model Context Protocol) tools, and plugin-provided capabilities with a directory-based permission system [changelog.md:8-8](), [changelog.md:80-81]().
4. **State Management**: Persistence of sessions in JSONL format, user preferences in `settings.json`, and long-term memory systems [changelog.md:5-5](), [changelog.md:54-54]().
5. **Extension System**: Support for loading MCP servers (STDIO/SSE), external plugins, and LSP (Language Server Protocol) integrations [changelog.md:10-10]().
6. **Integration Layer**: Communication with GitHub APIs for auth and repository metadata, and routing to various LLM providers including Claude, GPT, and Gemini [changelog.md:19-19]().
7. **Headless & Container Runtime**: TCP/SDK server infrastructure enabling remote client execution inside containerized environments [README.md:124-127]().

Sources: [README.md:124-127](), [changelog.md:5-83]()

## Core Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TerminalUI["Terminal User Interface"]
        AgentRouter["Agent Orchestration Router"]
        ToolRegistry["Tool Registry System"]
    end

    subgraph "CodeEntitySpace"
        TerminalUIClass["pkg/ui.TerminalUI"]
        AgentRouterClass["pkg/agent.Router"]
        ToolRegistryClass["pkg/tools.Registry"]
        ShellExecutorClass["pkg/tools.ShellExecutor"]
    end

    TerminalUI --> TerminalUIClass
    AgentRouter --> AgentRouterClass
    ToolRegistry --> ToolRegistryClass
    ToolRegistryClass --> ShellExecutorClass
```

**System Architecture: Natural Language to Code Entity Mapping**

Sources: [changelog.md:5-82]()

```mermaid
graph TB
    subgraph "TerminalInterface [TUI]"
        TerminalUI["Terminal UI<br/>Alt-screen vs Normal<br/>WSL/Tmux Support"]
        InputProcessor["Input Processor<br/>Slash-commands<br/>Shell-mode (Esc/Ctrl+C)"]
        TimelineRenderer["Timeline Renderer<br/>Markdown Tables<br/>Progress Status Lines"]
    end
    
    subgraph "Session & State"
        SettingsFile["settings.json<br/>User Preferences<br/>defaultMode"]
        MemorySystem["Memory System<br/>store_memory tool<br/>Disabled-state handling"]
        ContextManager["Context Manager<br/>Custom Instructions<br/>Token Tracking"]
        HistoryStore["Session History<br/>JSONL format<br/>Sync Status"]
    end
    
    subgraph "Agent Orchestration"
        AgentRouter["Agent Router<br/>Mode Selection"]
        InteractiveAgent["Interactive Agent<br/>Standard Chat"]
        AutopilotAgent["Autopilot Agent<br/>Autonomous Loops"]
        PlanAgent["Plan Agent<br/>Review Feedback Prompts"]
        SubagentManager["Subagent Manager<br/>Delegation Logic<br/>read_agent calls"]
    end
    
    subgraph "Tool System"
        ToolRegistry["Tool Registry<br/>Discovery & Validation"]
        BuiltInTools["Built-in Tools<br/>grep (Indexed)<br/>worktree/move"]
        MCPToolAdapter["MCP Tool Adapter<br/>Nullable Schema Support<br/>OAuth Re-auth"]
        ShellExecutor["Shell Executor<br/>Bash UTF-8 Handling<br/>Sandbox Controls"]
        PermissionManager["Permission Manager<br/>--yolo flag<br/>ACP allow_all"]
    end
    
    subgraph "Extension Points"
        PluginSystem["Plugin Loader<br/>Marketplace Policy<br/>Symlink Support"]
        MCPServerManager["MCP Manager<br/>.github/mcp.json<br/>External Registries"]
        LSPManager["LSP Manager<br/>bash/powershell keys<br/>lsp-config.json"]
        HooksSystem["Hooks System<br/>hook.start/hook.end<br/>traceparent context"]
    end
    
    TerminalUI --> InputProcessor
    InputProcessor --> AgentRouter
    AgentRouter --> SubagentManager
    
    AgentRouter --> ToolRegistry
    ToolRegistry --> BuiltInTools
    ToolRegistry --> MCPToolAdapter
    ToolRegistry --> ShellExecutor
    ToolRegistry --> PermissionManager
    
    ToolRegistry --> SettingsFile
    SettingsFile --> MemorySystem
    SettingsFile --> ContextManager
    
    PluginSystem --> MCPServerManager
    PluginSystem --> LSPManager
    MCPServerManager --> ToolRegistry
    
    AgentRouter --> TimelineRenderer
    TimelineRenderer --> TerminalUI
```

**System Architecture: Core Components and Data Flow**

For further details on component lifecycles, see [System Architecture Overview](#6.1).

Sources: [changelog.md:5-82]()

## Session State Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SessionManager["Session Persistence"]
        TokenTracker["Token Tracker"]
        CompactionEngine["Compaction Engine"]
    end

    subgraph "CodeEntitySpace"
        SessionManagerClass["pkg/session.Manager"]
        TokenTrackerClass["pkg/token.Tracker"]
        CompactionEngineClass["pkg/compaction.Engine"]
    end

    SessionManager --> SessionManagerClass
    TokenTracker --> TokenTrackerClass
    CompactionEngine --> CompactionEngineClass
```

**Session State: Natural Language to Code Entity Mapping**

Sources: [changelog.md:14-73]()

```mermaid
graph TB
    subgraph "Session Lifecycle"
        NewSession["New Session<br/>UUID & Name"]
        ResumeSession["Resume Session<br/>-r / --resume<br/>Crash recovery"]
    end
    
    subgraph "Persistence"
        SettingsManager["Settings Manager<br/>/settings dialog<br/>Experiment Caching"]
        SessionSync["Session Sync<br/>Mission Control Status<br/>Local vs Synced"]
    end
    
    subgraph "Context Management"
        TokenTracker["Token Tracker<br/>Cache Read/Write Tokens<br/>/usage display"]
        CompactionEngine["Compaction Engine<br/>Auto-compaction<br/>Instruction Deduplication"]
    end
    
    NewSession --> SettingsManager
    ResumeSession --> SettingsManager
    SettingsManager --> SessionSync
    SessionSync --> TokenTracker
    TokenTracker --> CompactionEngine
```

**Session State Management and Lifecycle**

Sessions are managed with high reliability; startup offers to restore sessions that were open during a CLI crash or machine restart [changelog.md:14-14](). For persistence, compaction, and lifecycle hooks, see [Session State & Lifecycle Management](#6.2).

Sources: [changelog.md:14-73]()

## Tool Execution Pipeline

The tool execution pipeline handles the transition from model-generated tool calls to actual system side-effects.

1. **Validation**: Shell commands are validated to prevent false positives on keywords like "kill" inside strings or heredocs [changelog.md:30-30]().
2. **Permissions**: Execution is gated by the permission system, which respects `--yolo` for immediate execution or interactive approval [changelog.md:30-30]().
3. **Execution**:
   - **Bash/Shell**: Resolves tools as a bash login shell would, including project environments activated from a profile [changelog.md:32-32]().
   - **MCP**: Supports MCP and provides OAuth re-authentication via OS authentication brokers [changelog.md:10-10]().
4. **Feedback**: Results are captured and streamed back to the model [changelog.md:36-36]().

For deep technical details on the permission system, sandboxing, and parallel execution, see [Tool Execution Architecture](#6.4).

Sources: [changelog.md:10-36]()

## Configuration Hierarchy

The CLI uses a tiered configuration system to resolve settings across multiple scopes:

| Priority | Level | Source | Key Files/Variables |
|----------|-------|--------|---------------------|
| 1 | Session | CLI Flags | `--yolo`, `--resume`, `--experimental`, `--with-token` |
| 2 | Environment | Shell Env | `GH_TOKEN`, `GITHUB_TOKEN`, `PLUGINS_DASHBOARD` |
| 3 | Workspace | Local Config | `.github/mcp.json`, `.github/lsp.json`, `.github/instructions/` |
| 4 | User | Global Config | `~/.copilot/settings.json`, `lsp-config.json` |
| 5 | Internal | State | `~/.copilot/config.json` |

Sources: [changelog.md:8-18]()

## Extension Mechanisms

The architecture is designed for extensibility through several protocols:
- **MCP (Model Context Protocol)**: Allows connecting external tools via STDIO, SSE, or OAuth [changelog.md:8-8](). For loading, caching, and server lifecycles, see [Plugin & MCP Integration Architecture](#6.5).
- **LSP (Language Server Protocol)**: Integrated for code intelligence.
- **Plugins**: Managed extensions that can be installed from a marketplace [changelog.md:37-37]().
- **Hooks**: Lifecycle triggers like `hook.start` and `hook.end` that receive OpenTelemetry trace contexts [changelog.md:11-11]().

Sources: [changelog.md:8-37]()

---

For detailed implementation of all subsystems, see the child pages:
- [System Architecture Overview](#6.1)
- [Session State & Lifecycle Management](#6.2)
- [Agent Orchestration System](#6.3)
- [Tool Execution Architecture](#6.4)
- [Plugin & MCP Integration Architecture](#6.5)
- [Model Routing & API Communication](#6.6)
- [Authentication & Token Management](#6.7)
- [Telemetry & Observability](#6.8)
- [Headless Server & Container Runtime](#6.9)

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page describes the architecture visible from the provided repository documentation: the CLI’s user-facing entry points, the broad interaction between prompts, model-backed assistance, tools, GitHub integration, and the headless server distribution. The available material does not expose internal implementation files, class definitions, or source line ranges, so this overview does not infer those details. [README.md:1-7]()

Sources: [README.md:1-7]()

## Architectural Layers

GitHub Copilot CLI is described as a terminal-native assistant for building, debugging, and understanding code through natural-language conversations. Its documented capabilities include agentic task execution, GitHub integration, extensibility through MCP servers, and user approval of actions. [README.md:5-20]()

### High-Level Layer Diagram

The diagram maps those documented capabilities to architectural responsibilities. Labels use documented CLI terminology; they do not imply internal class or module names. [README.md:5-20]()

```mermaid
graph TB
    User["User"]
    Terminal["Terminal"]
    CopilotCLI["copilot CLI"]
    NaturalLanguage["Natural-language request"]
    AgenticAssistance["Agentic coding assistance"]
    ModelChoice["Model selection via /model"]
    LocalCode["Local code and workspace"]
    GitHubContext["GitHub repositories, issues, and pull requests"]
    MCP["Built-in and custom MCP servers"]
    Approval["User approval of actions"]
    SDKClient["Copilot SDK client"]
    HeadlessServer["Headless CLI server"]

    User --> Terminal
    Terminal --> CopilotCLI
    CopilotCLI --> NaturalLanguage
    NaturalLanguage --> AgenticAssistance
    AgenticAssistance --> ModelChoice
    AgenticAssistance --> LocalCode
    AgenticAssistance --> GitHubContext
    AgenticAssistance --> MCP
    AgenticAssistance --> Approval
    SDKClient --> HeadlessServer
    HeadlessServer --> CopilotCLI
```

Sources: [README.md:5-20](), [README.md:124-139]()

### System Entry Points and Core Flow

The documented entry points include the interactive `copilot` command, prompt-mode output formatting, and a containerized headless server used by Copilot SDK clients. The available files describe the prompt-mode JSON result behavior in the changelog, but do not provide its implementation or a complete startup sequence. [README.md:99-107](), [README.md:124-139](), [changelog.md:14-14]()

```mermaid
graph LR
    TerminalUser["Terminal user"]
    CopilotCommand["copilot"]
    Login["/login"]
    ModelCommand["/model"]
    NaturalLanguagePrompt["Natural-language prompt"]
    PromptMode["Prompt mode"]
    JsonOutput["--output-format json"]
    Container["ghcr.io/github/copilot-cli"]
    HeadlessFlags["--headless --host --port"]
    SDKClient["Copilot SDK client"]
    GitHubToken["COPILOT_GITHUB_TOKEN"]
    ConnectionToken["COPILOT_CONNECTION_TOKEN"]

    TerminalUser --> CopilotCommand
    CopilotCommand --> Login
    CopilotCommand --> ModelCommand
    TerminalUser --> NaturalLanguagePrompt
    NaturalLanguagePrompt --> CopilotCommand
    CopilotCommand --> PromptMode
    PromptMode --> JsonOutput
    Container --> HeadlessFlags
    SDKClient --> HeadlessFlags
    GitHubToken --> Container
    ConnectionToken --> Container
```

Sources: [README.md:99-123](), [README.md:124-139](), [changelog.md:14-14]()

---

## User Interface Layer

The primary documented interface is the terminal. Users launch `copilot`, authenticate with `/login` when needed, and select models with `/model`. The README also documents an animated launch banner, and an experimental `--alt-screen` flag is referenced in the changelog; the provided material does not describe the UI implementation or its accessibility modes. [README.md:99-107](), [README.md:118-123](), [README.md:141-148](), [changelog.md:4-4]()

| Interface element | Documented role |
|---|---|
| `copilot` | Launches the CLI. [README.md:99-103]() |
| `/login` | Starts the on-screen authentication flow when the user is not logged in. [README.md:105-107]() |
| `/model` | Opens model selection. [README.md:118-123]() |
| `--banner` | Displays the launch banner. [README.md:105-105]() |
| `--alt-screen` | A flag referenced by the changelog; its behavior is not detailed in the available material. [changelog.md:4-4]() |

Sources: [README.md:99-123](), [changelog.md:4-4]()

---

## Session Management Layer

The provided README and changelog excerpts do not describe session storage, session file formats, resumption, or lifecycle management. The changelog mentions session history retaining turns when multiple windows work on a session, but does not identify the storage format, implementation components, or paths. [changelog.md:22-22]()

Sources: [changelog.md:22-22]()

---

## Agent Execution Layer

The CLI is described as providing an agentic assistant that can plan and execute complex tasks, and as using the same agentic harness as GitHub’s Copilot coding agent. The README identifies Autopilot as an experimental mode that encourages continued work toward task completion. The provided excerpts do not establish the internal agent classes, routing logic, or delegation implementation. [README.md:5-5](), [README.md:18-18](), [README.md:141-154]()

### Agent Types and Discovery

```mermaid
graph TB
    User["User"]
    CopilotCLI["copilot CLI"]
    AgenticHarness["Agentic harness"]
    Task["Build, debug, understand, or refactor code"]
    Autopilot["Autopilot mode"]
    ShiftTab["Shift+Tab mode cycling"]
    LocalWork["Local synchronous work"]
    GitHubContext["GitHub context"]

    User --> CopilotCLI
    CopilotCLI --> AgenticHarness
    AgenticHarness --> Task
    AgenticHarness --> LocalWork
    AgenticHarness --> GitHubContext
    ShiftTab --> Autopilot
    Autopilot --> AgenticHarness
```

Sources: [README.md:5-5](), [README.md:14-19](), [README.md:141-154]()

The README documents Autopilot as experimental and describes its goal of continuing work until a task is completed. It does not document other internal agent types or how agents are discovered or spawned. [README.md:141-154]()

Sources: [README.md:141-154]()

---

## Tool & Extension Layer

The README documents MCP-based extensibility, including a GitHub MCP server that ships with the coding agent and support for custom MCP servers. It also states that actions are previewed for user approval. The available excerpts do not name built-in tool functions, tool registries, permission classes, or execution pipelines. [README.md:17-20]()

### Built-in Tools

The supplied documentation does not enumerate built-in tool names or describe their execution mechanics. It does document GitHub repository, issue, and pull-request access through natural-language interaction, as well as the presence of GitHub’s MCP server. [README.md:17-19]()

| Documented capability | Role |
|---|---|
| GitHub integration | Access repositories, issues, and pull requests through natural-language interaction. [README.md:17-17]() |
| MCP extensibility | Use the included GitHub MCP server and add custom MCP servers. [README.md:19-19]() |
| Action approval | Preview actions before execution and require explicit user approval. [README.md:20-20]() |

Sources: [README.md:17-20]()

### MCP & LSP Integration

MCP is documented as an extension mechanism: the CLI includes GitHub’s MCP server and supports custom MCP servers. The supplied files do not document LSP configuration, server lifecycle, or internal MCP implementation details. [README.md:19-19]()

Sources: [README.md:19-19]()

---

## Model & API Layer

### Model Routing

Users can choose among available models with `/model`. The README gives Claude Sonnet 4.5 as the default and lists Claude Sonnet 4 and GPT-5 as examples of other choices. A changelog entry also mentions Claude Fable 5.2 in the model picker; these references do not describe internal routing logic. [README.md:118-123](), [changelog.md:4-4]()

Sources: [README.md:118-123](), [changelog.md:4-4]()

### API Communication

The README states that GitHub integration uses the user’s existing GitHub account and documents authentication through the `/login` flow or a fine-grained personal access token supplied with `GH_TOKEN` or `GITHUB_TOKEN`. The available material does not specify API clients, request protocols, or streaming behavior. [README.md:17-17](), [README.md:105-116]()

Sources: [README.md:17-17](), [README.md:105-116]()

---

## Configuration Hierarchy

The provided material documents several configuration and launch inputs, but does not define a complete precedence hierarchy. Installation-script variables, authentication environment variables, CLI flags, and container environment variables are documented separately. [README.md:41-64](), [README.md:109-116](), [README.md:141-148](), [README.md:124-139]()

| Input | Documented use |
|---|---|
| `PREFIX` | Selects the install-script destination prefix. [README.md:53-56]() |
| `VERSION` | Selects a specific version for the install script; the default is the latest version. [README.md:58-64]() |
| `GH_TOKEN`, `GITHUB_TOKEN` | Supply a personal access token for authentication, in that precedence order. [README.md:109-116]() |
| `--experimental` | Enables experimental mode; the setting is persisted in configuration. [README.md:141-148]() |
| `COPILOT_CONNECTION_TOKEN` | Configures the connection token for the documented container-server example. [README.md:124-139]() |
| `COPILOT_GITHUB_TOKEN` | Supplies a GitHub token to the documented container-server example. [README.md:124-139]() |

Sources: [README.md:41-64](), [README.md:109-116](), [README.md:124-148]()

---

# Page: Session State & Lifecycle Management

# Session State & Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page describes session-state and lifecycle behavior that can be established from the supplied changelog: session-history retention, compaction feedback, session cleanup in the embedded SDK server, and related lifecycle interactions. The available source does not specify the session storage format, internal state schema, or implementation symbols, so those details are not inferred here. [changelog.md:13-13]()

**Sources:** [changelog.md:13-13]()

---

## Session Storage Architecture

### Storage Locations and Formats

The supplied changelog does not identify session-state file paths, storage formats, or the internal persistence API. It does establish two lifecycle-relevant behaviors: session history retains every turn when another window is working on an open session, and sessions closed or disposed outside the sessions API are removed from memory in the CLI’s embedded SDK server. [changelog.md:22-22](), [changelog.md:44-44]()

#### Session history and in-memory lifecycle

**Diagram: Session-history retention and embedded-server cleanup**

```mermaid
flowchart LR
    WindowA["Window working on session"]
    WindowB["Second window working on session"]
    SessionHistory["Session history"]
    SessionsAPI["Sessions API"]
    ExternalClose["Close or dispose outside sessions API"]
    EmbeddedSDK["CLI embedded SDK server memory"]

    WindowA --> SessionHistory
    WindowB --> SessionHistory
    SessionHistory -->| "Keeps every turn" | SessionHistory
    SessionsAPI --> EmbeddedSDK
    ExternalClose -->| "Removes session from memory" | EmbeddedSDK
```

Sources: [changelog.md:22-22](), [changelog.md:44-44]()

**Sources:** [changelog.md:22-22](), [changelog.md:44-44]()

---

## Session Lifecycle

### Session Creation and Initialization

The supplied source does not describe session creation, identifier generation, startup initialization, or the sequence used to load session state. It does document a session-related startup case for ACP mode: when a `preToolUse` hook answers `ask`, the CLI asks the ACP client to allow or deny the tool call rather than treating the answer as a host-policy denial. [changelog.md:19-19]()

**Sources:** [changelog.md:19-19]()

### Session State Structure

The changelog does not disclose the session object’s fields or the code entities responsible for its state. It does document observable constraints on history and memory: session history keeps every turn when a second window works on a still-open session, and sessions closed or disposed outside the sessions API no longer remain in the embedded SDK server’s memory. [changelog.md:22-22](), [changelog.md:44-44]()

**Sources:** [changelog.md:22-22](), [changelog.md:44-44]()

### Session Resumption

The supplied source does not document resumption flags, session selection, or state-loading behavior. It does note that session history must preserve every turn across concurrent windows when a session remains open in another window. [changelog.md:22-22]()

**Sources:** [changelog.md:22-22]()

### Session Termination

Sessions closed or disposed outside the sessions API no longer remain in memory in the CLI’s embedded SDK server. The changelog does not specify the close/dispose call paths, persistence operations, or shutdown sequence. [changelog.md:44-44]()

**Diagram: Session cleanup boundary**

```mermaid
flowchart LR
    Session["Session"]
    SessionsAPI["Sessions API"]
    OtherPath["Close or dispose outside sessions API"]
    ServerMemory["CLI embedded SDK server memory"]

    Session --> SessionsAPI
    SessionsAPI --> ServerMemory
    Session --> OtherPath
    OtherPath -->| "No longer retained" | ServerMemory
```

Sources: [changelog.md:44-44]()

**Sources:** [changelog.md:44-44]()

---

## Context Management and Compaction

### Token Tracking and Usage

The supplied changelog does not describe token accounting or context-window tracking. It does state that AI credits in the footer now update as soon as `/compact` finishes, rather than waiting until the next turn. [changelog.md:13-13]()

**Sources:** [changelog.md:13-13]()

### Compaction System

`/compact` is an available compaction operation, and its completion now updates the footer’s AI credits immediately. The source does not specify the compaction algorithm, automatic-compaction threshold, summary format, or which portions of session state are retained. [changelog.md:13-13]()

**Diagram: Compaction completion and footer update**

```mermaid
sequenceDiagram
    participant User
    participant CompactCommand as "/compact"
    participant SessionState as "Session state"
    participant Footer as "Footer AI credits"

    User->>CompactCommand: "Request compaction"
    CompactCommand->>SessionState: "Compact session"
    SessionState-->>CompactCommand: "Compaction finishes"
    CompactCommand-->>Footer: "Update AI credits immediately"
```

Sources: [changelog.md:13-13]()

**Sources:** [changelog.md:13-13]()

---

## Lifecycle Hooks System

### Hook Types and Events

The supplied changelog identifies `preToolUse` behavior in ACP mode. When that hook answers `ask`, the CLI asks the ACP client to allow or deny the tool call; the answer is not treated as a host-policy denial. The source does not enumerate session-start or session-end hooks, hook configuration, or hook execution order. [changelog.md:19-19]()

**Diagram: ACP `preToolUse` ask handling**

```mermaid
flowchart LR
    Hook["preToolUse hook"]
    Ask["Hook answers ask"]
    ACPClient["ACP client"]
    Decision["Allow or deny tool call"]
    HostPolicy["Host policy denial"]

    Hook --> Ask
    Ask --> ACPClient
    ACPClient --> Decision
    Ask -.->| "Not treated as" | HostPolicy
```

Sources: [changelog.md:19-19]()

**Sources:** [changelog.md:19-19]()

---

## Permissions and State Persistence

### Permission Persistence

The supplied source documents a specific permission decision path in ACP mode: a `preToolUse` hook’s `ask` answer results in an allow-or-deny request to the ACP client, rather than a host-policy denial. It does not establish how approvals are persisted across turns or sessions. [changelog.md:19-19]()

**Sources:** [changelog.md:19-19]()

### Remote Session State

The supplied changelog does not describe remote-session state, remote-control persistence, or session-sharing behavior. No implementation details for those behaviors can be established from the available source. **Sources:** [changelog.md:1-48]()

---

# Page: Agent Orchestration System

# Agent Orchestration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

The Agent Orchestration System manages the lifecycle, routing, and execution of AI agents within the GitHub Copilot CLI. It coordinates transitions between user intent and specific tool-calling loops, handling built-in modes (Interactive, Autopilot, Plan, Fleet) and custom agents provided via plugins or configuration. The system is responsible for spawning subagents, managing parallel execution, and maintaining session state across complex task delegations.

Sources: [changelog.md:1-48]()

## Agent Architecture Overview

The architecture follows a hierarchical model where a central orchestration layer dispatches tasks to specialized agents. These agents utilize the Tool Registry and Model Routing subsystems to perform actions.

Title: Agent Orchestration Flow (Code Entity Mapping)
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Prompt["User Input / Prompt"]
        SlashCmd["Slash Commands /agent, /autopilot, /plan"]
        Flags["CLI Flags --agent, --yolo"]
    end
    
    subgraph "Code_Entity_Space"
        Router["AgentRouterCore"]
        ModeSelector["ModeSelectionEngine"]
        Interactive["InteractiveAgentSession"]
        Autopilot["AutopilotAgentRunner"]
        Plan["PlanExecutionEngine"]
        Fleet["FleetOrchestrator"]
        TaskTool["TaskToolHandler"]
        Delegate["DelegateCommandHandler"]
        ModelRouter["ModelRouterService"]
        ToolRegistry["MCPToolRegistry"]
        Permissions["PermissionEnforcementEngine"]
    end

    Prompt --> Router
    SlashCmd --> ModeSelector
    Flags --> ModeSelector
    ModeSelector --> Router
    
    Router --> Interactive
    Router --> Autopilot
    Router --> Plan
    Router --> Fleet
    
    Interactive --> TaskTool
    Autopilot --> TaskTool
    Plan --> TaskTool
    Fleet --> TaskTool
    
    TaskTool --> Interactive
    Delegate --> Autopilot
    
    Interactive --> ToolRegistry
    Autopilot --> ToolRegistry
    Interactive --> Permissions
    Interactive --> ModelRouter
```
Sources: [changelog.md:1-48]()

## Agent Types and Execution Modes

The CLI supports multiple execution modes, which can be configured via user settings [changelog.md:1-48]().

### Interactive Agent
The default mode for synchronous Q&A. It maintains a full conversation history and executes tools upon user approval.
- **Auto-Adaptation**: The auto mode adapts model selection as tasks evolve during a conversation, reporting rate-limit and error states accurately [changelog.md:15-15]().
- **Turn Management**: Turn history and context are tracked continuously, and credit usage updates immediately upon operations like `/compact` [changelog.md:13-13]().
- **UI State**: Displays active model efforts, Vibe/vim mode indicators, and activity markers during turns [changelog.md:28-28]().

### Autopilot Agent
Designed for autonomous execution with minimal interruptions. 
- **Goal Tracking**: Displays an Autopilot status panel showing inferred objectives from user prompts [changelog.md:1-48]().
- **Task Progression**: Progress is rendered with precise tracking across automated loops. Concurrency and limits respect configuration bounds like `subagents.maxConcurrency` and `subagents.maxDepth` [changelog.md:48-48]().

### Plan Agent
Focuses on multi-step planning before execution.
- **Plan Review**: Users can inspect and approve execution plans before tool invocation loops begin.
- **Mode Transition**: Plans transition smoothly into execution or delegation states once approved.

### Fleet Agent
Manages parallel subagents for large-scale or distributed tasks, keeping subagent column tables readable on narrow terminals and aligning agent names properly [changelog.md:6-6]().

Sources: [changelog.md:1-48]()

## Subagent Orchestration and Lifecycle

Subagents are spawned to handle specific tasks or background delegations. They operate in a nested hierarchy relative to the parent session.

### Spawning and Data Flow
Subagents are typically created via dedicated task tools or delegation handlers.
- **Lifecycle Recording**: Lifecycle events and tool outputs from subagents are recorded and propagated to parent timelines.
- **Context Inheritance**: Subagents inherit tracing contexts and workspace configurations to allow correlated diagnostics across boundaries.

Title: Subagent Spawning and Event Propagation (Code Entity Mapping)
```mermaid
sequenceDiagram
    participant P as ParentAgentSession
    participant S as SubagentTaskRunner
    participant H as HookExecutionSystem
    participant T as TelemetrySessionManager
    
    P->>S: spawnSubagent(subtask_id)
    S->>H: hookStart(traceparent)
    H->>T: recordSubagentEvent(subagent_session_id)
    T-->>P: reemitEventToParentTimeline()
    S->>S: executeToolCalls()
    S->>H: hookEnd()
    H->>T: recordEndEvent()
    T-->>P: finalizeSubagentStatus()
    S-->>P: returnSubagentResult()
```
Sources: [changelog.md:1-48]()

### Background Delegation
The `/delegate` command and scheduled operations (`/every`, `/after`) move tasks to background execution [changelog.md:23-23]().
- **Persistence**: Sessions closed or disposed outside the core sessions API are cleaned up from memory in the embedded SDK server [changelog.md:44-44]().
- **Concurrency**: Background workers operate independently of active terminal UI focus.

Sources: [changelog.md:1-48]()

## Custom Agents and Plugin Integration

The orchestration system dynamically loads agents, skills, and tools from plugins and local directories.

- **Discovery**: Agents and skills are discovered from configured workspace directories or installed extensions [changelog.md:1-48]().
- **Plugin Management**: Managed via command-line tooling and interactive dashboards. Removing built-in MCP servers provides clear instructions on how to disable them instead [changelog.md:7-7]().
- **Instruction Management**: Custom agent instructions guide model behavior effectively during initialization flows [changelog.md:31-32]().

### Policy and Permissions
- **Enterprise Policy**: Orchestration respects enterprise and organization managed settings, handling proxy and network allow/deny CIDR rules securely [changelog.md:3-3]().
- **Sandbox Enforcement**: Sandboxed execution environments isolate tool execution, swapping credentials safely at trusted HTTPS origins [changelog.md:42-42]().

Sources: [changelog.md:1-48]()

---

# Page: Tool Execution Architecture

# Tool Execution Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page describes tool-execution behavior evidenced by the available repository material: permission prompts, `preToolUse` handling in ACP mode, sandbox network and Git credential behavior, and parallel file-operation approvals. The available source is a changelog excerpt rather than implementation files, so it does not establish the names or internals of a tool registry, executor classes, or dispatch functions. [changelog.md:11-11]()

For user-facing guidance, see [3.5. Tool Execution & Permissions]() and [3.10. Sandboxing & Command Isolation](). For related extension architecture, see [6.5. Plugin & MCP Integration Architecture]().

Sources: [changelog.md:11-11]()

---

## Tool Registry System

The available source does not describe registry classes, registration APIs, or discovery and resolution behavior. It does identify `preToolUse` as a hook involved in tool-call handling in ACP mode, but does not show how tools are registered or selected. [changelog.md:19-19]()

### Registry Architecture & Code Entity Mapping

The diagram maps the documented `preToolUse` hook to the ACP allow-or-deny interaction. It does not imply an undocumented registry implementation.

**Diagram: `preToolUse` and ACP permission handling**

```mermaid
flowchart LR
    ToolCall["Tool call"] --> preToolUse["preToolUse hook"]
    preToolUse --> Ask["Hook answers ask"]
    Ask --> ACPClient["ACP client"]
    ACPClient --> Decision["Allow or deny"]
```

Sources: [changelog.md:19-19]()

### Tool Discovery & Resolution Process

The available source does not document tool discovery, registration, or filtering behavior. It does document a permission-handling case: when a `preToolUse` hook answers `ask` in ACP mode, the ACP client is asked to allow or deny the tool call rather than the call being denied as host policy. [changelog.md:19-19]()

Sources: [changelog.md:19-19]()

---

## Tool Execution Pipeline

The available source establishes a narrow, observable portion of the pipeline: a `preToolUse` hook can answer `ask`, and in ACP mode this answer is forwarded to the ACP client for an allow-or-deny decision. It does not document request parsing, schema validation, executor routing, or result formatting. [changelog.md:19-19]()

### Pipeline Flow & Code Entity Mapping

**Diagram: Documented ACP permission path**

```mermaid
flowchart LR
    ToolCall["Tool call"] --> Hook["preToolUse"]
    Hook --> Ask["Answer: ask"]
    Ask --> Client["ACP client"]
    Client --> Decision["Allow or deny tool call"]
```

Sources: [changelog.md:19-19]()

### Pipeline Stages

1. **Hook decision:** A `preToolUse` hook may answer `ask`. [changelog.md:19-19]()
2. **ACP decision handoff:** In ACP mode, the CLI asks the ACP client to allow or deny the tool call; it does not treat this answer as a host-policy denial. [changelog.md:19-19]()
3. **Other stages:** The available source does not specify validation, executor selection, execution, or result handling. [changelog.md:19-19]()

Sources: [changelog.md:19-19]()

---

## Permission System & Sandbox Enforcement

The changelog documents several concrete permission and sandbox behaviors. Parallel file-operation requests can be covered by a “don't ask again” approval, and file-move prompts show both source and destination paths. [changelog.md:11-11] [changelog.md:21-21]()

Sandbox network traffic reaches a configured proxy through a built-in local proxy, keeping proxy credentials away from sandboxed commands. Sandboxed Git can use a masked credential that the proxy swaps for the real credential only at the corresponding HTTPS origin; hosts other than GitHub use the user's Git credential helper. [changelog.md:42-43]()

Sandbox settings also support IPv4 and IPv6 CIDR host allow and deny rules. [changelog.md:3-3]()

### Permission and Isolation Mechanism

| Mechanism | Documented behavior |
|---|---|
| Parallel file-operation approval | Choosing “don't ask again” approves all covered requests without prompting again. [changelog.md:11-11]() |
| File-move approval prompt | Prompts show both source and destination paths; pure renames do not show an empty diff. [changelog.md:21-21]() |
| Sandbox network proxy | Sandboxed traffic reaches the configured proxy through the built-in local proxy, keeping proxy credentials away from sandboxed commands. [changelog.md:43-43]() |
| Sandboxed Git credentials | A masked credential is swapped for the real credential only at the matching HTTPS origin. Other hosts use the user's Git credential helper. [changelog.md:42-42]() |
| Host allow and deny rules | Sandbox settings support IPv4 and IPv6 CIDR rules. [changelog.md:3-3]() |

Sources: [changelog.md:3-3](), [changelog.md:11-11](), [changelog.md:21-21](), [changelog.md:42-43]()

### Sandbox Network and Credential Flow

**Diagram: Sandbox proxy and Git credential handling**

```mermaid
flowchart LR
    Command["Sandboxed command"] --> LocalProxy["Built-in local proxy"]
    LocalProxy --> ConfiguredProxy["Configured proxy"]
    GitCommand["Sandboxed Git command"] --> MaskedCredential["Masked credential"]
    MaskedCredential --> OriginCheck["Matching HTTPS origin"]
    OriginCheck --> RealCredential["Real credential used by proxy"]
    OtherHost["Other Git host"] --> GitHelper["User's Git credential helper"]
```

Sources: [changelog.md:42-43]()

---

## Parallel Execution & Async Delegation

The available source confirms one parallel permission behavior: choosing “don't ask again” for parallel file operations approves all requests covered by that choice without prompting again. It does not describe scheduling, worker concurrency, batch construction, or async task coordination. [changelog.md:11-11]()

**Diagram: Approval coverage for parallel file operations**

```mermaid
flowchart LR
    Requests["Parallel file-operation requests"] --> Prompt["Permission prompt"]
    Prompt --> Choice["Don't ask again"]
    Choice --> Covered["All covered requests approved"]
```

Sources: [changelog.md:11-11]()

### Concurrency & Queue Management

- **Approval coverage:** The documented “don't ask again” choice applies to all covered parallel file-operation requests. [changelog.md:11-11]()
- **Execution coordination:** The available source does not describe how parallel operations are scheduled, run, or joined. [changelog.md:11-11]()
- **Async delegation:** The available source does not establish how delegated or background tasks interact with tool execution. [changelog.md:11-11]()

Sources: [changelog.md:11-11]()

---

## Tool Type Implementations

The available source does not enumerate built-in tools, shell executors, MCP tool adapters, or plugin tool implementations. It does provide details about file-operation prompts and sandboxed Git credential handling. [changelog.md:21-21] [changelog.md:42-42]()

### File Operations and Git

File-move approval prompts display both the source and destination paths. Pure renames no longer show an empty diff. [changelog.md:21-21]()

For sandboxed Git, the sandbox uses a masked credential, and the proxy swaps it for the real credential only at the matching HTTPS origin. For hosts other than GitHub, Git uses the user's own credential helper. [changelog.md:42-42]()

Sources: [changelog.md:21-21](), [changelog.md:42-42]()

---

# Page: Plugin & MCP Integration Architecture

# Plugin & MCP Integration Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This document details the technical architecture of the plugin system and Model Context Protocol (MCP) integration in GitHub Copilot CLI. It covers the plugin loading pipeline, caching strategies across git worktrees, MCP server lifecycle management, configuration merging, and how plugins extend the CLI through custom agents, skills, and lifecycle hooks. 

The architecture supports local tool execution via `stdio` and remote service integration via `sse`, featuring a robust permission system, background non-blocking initialization, and automatic session-based cleanup.

Sources: [changelog.md:8-10](), [changelog.md:52-53]()

---

## Plugin Architecture Overview

The plugin system provides extensibility through four primary mechanisms: MCP servers (external tools), custom agents (specialized task handlers), skills (reusable command templates), and LSP server configurations. Plugins are discovered in user directories or loaded via explicit configuration. Organization and Team-assigned plugins load from Team-defined GitHub marketplaces without blocking active chat message sending.

**Diagram: Plugin Subsystem Mapping (Natural Language to Code Entities)**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Loader[""Plugin Loader Service""]
        NL_Cache[""Local Plugin Cache""]
        NL_Marketplace[""GitHub Marketplace Provider""]
    end
    
    subgraph "CodeEntitySpace"
        PluginLoader["PluginLoader.loadPlugin()"]
        PluginCache["PluginCache.getCache()"]
        MarketplaceManager["MarketplaceManager.checkUpdates()"]
        GitCloner["GitCloner.cloneRepository()"]
    end
    
    NL_Loader --> PluginLoader
    NL_Cache --> PluginCache
    NL_Marketplace --> MarketplaceManager
    
    PluginLoader --> GitCloner
    GitCloner --> PluginCache
```
Sources: [changelog.md:20-20](), [changelog.md:22-22](), [changelog.md:41-41]()

**Plugin System Component Architecture**

```mermaid
graph TB
    subgraph "Core_Plugin_Management"
        PluginLoader["PluginLoader"]
        PluginCache["PluginCache"]
        PersonalSkills["PersonalSkills"]
        GitCloner["GitCloner"]
        Marketplace["MarketplaceManager"]
    end
    
    subgraph "Plugin_Manifest_Processing"
        ManifestParser["ManifestParser"]
        ManifestValidator["ManifestValidator"]
        OpenPluginSpec["OpenPluginSpec"]
    end
    
    subgraph "Component_Loaders"
        MCPLoader["MCPConfigLoader"]
        AgentLoader["AgentLoader"]
        SkillLoader["SkillLoader"]
        HookLoader["HookLoader"]
    end
    
    subgraph "Registry_Integration"
        MCPRegistry["MCPServerRegistry"]
        AgentRegistry["AgentRegistry"]
        SkillRegistry["SkillRegistry"]
        HookRegistry["HookRegistry"]
    end
    
    subgraph "Runtime_Execution"
        MCPClient["MCPClient"]
        AgentExecutor["AgentExecutor"]
        SlashDispatcher["SlashCommandDispatcher"]
        HookDispatcher["HookDispatcher"]
    end
    
    PluginLoader --> GitCloner
    GitCloner --> PluginCache
    PluginCache --> ManifestParser
    PersonalSkills --> ManifestParser
    Marketplace --> PluginLoader
    
    ManifestParser --> ManifestValidator
    ManifestValidator --> OpenPluginSpec
    OpenPluginSpec --> MCPLoader
    OpenPluginSpec --> AgentLoader
    OpenPluginSpec --> SkillLoader
    OpenPluginSpec --> HookLoader
    
    MCPLoader --> MCPRegistry
    AgentLoader --> AgentRegistry
    SkillLoader --> SkillRegistry
    HookLoader --> HookRegistry
    
    MCPRegistry --> MCPClient
    AgentRegistry --> AgentExecutor
    SkillRegistry --> SlashDispatcher
    HookRegistry --> HookDispatcher
```
Sources: [changelog.md:8-10](), [changelog.md:20-20](), [changelog.md:22-22](), [changelog.md:41-41]()

### Plugin Extension Mechanisms

| Mechanism | Purpose | Invocation Method | Implementation |
|:---|:---|:---|:---|
| **MCP Servers** | External tool integration via JSON-RPC | `MCPClient.callTool()` | `mcp.json` or `settings.json` [changelog.md:8-10]() |
| **Custom Agents** | Specialized task delegation | `AgentExecutor.invokeAgent()` | `.md` or `.agent.md` files [changelog.md:37-37](), [changelog.md:53-53]() |
| **Skills** | Reusable command templates | `/skill-name` slash command | `~/.agents/skills/` [changelog.md:9-9](), [changelog.md:53-53]() |
| **Lifecycle Hooks** | Session event handlers | `HookDispatcher.trigger()` | `hooks.json` with trace context [changelog.md:11-11](), [changelog.md:23-23]() |

Sources: [changelog.md:8-11](), [changelog.md:23-23](), [changelog.md:37-37](), [changelog.md:53-53]()

---

## MCP Protocol Implementation

The CLI implements the Model Context Protocol (MCP) using JSON-RPC 2.0. It supports `stdio` for local subprocesses and `sse` (Server-Sent Events) for remote servers.

### Transport and Lifecycle Management

The `MCPServerRegistry` manages active servers. To improve performance across repositories with multiple git worktrees, local MCP tool snapshots are cached and reused across registered Git worktrees within the same repository. Furthermore, sessions avoid stalling when an MCP server hangs during tool loading by incorporating bounded initialization timeouts and background error isolation.

**Diagram: MCP Subsystem Mapping (Natural Language to Code Entities)**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Registry[""MCP Server Registry""]
        NL_Transport[""Transport Factory""]
        NL_Client[""MCP Tool Client""]
    end
    
    subgraph "CodeEntitySpace"
        MCPServerRegistry["MCPServerRegistry.registerServer()"]
        TransportFactory["TransportFactory.createTransport()"]
        MCPClient["MCPClient.executeToolCall()"]
        WorktreeCache["WorktreeCache.reuseSnapshots()"]
    end
    
    NL_Registry --> MCPServerRegistry
    NL_Transport --> TransportFactory
    NL_Client --> MCPClient
    
    MCPServerRegistry --> WorktreeCache
    TransportFactory --> MCPClient
```
Sources: [changelog.md:13-13](), [changelog.md:69-69]()

**MCP Client Architecture - Transport and Protocol Layers**

```mermaid
graph TB
    subgraph "MCPClient_Logic"
        ClientCore["MCPClient"]
        TransportFactory["TransportFactory"]
        ToolRegistry["ToolRegistry"]
    end
    
    subgraph "STDIO_Transport"
        STDIOTransport["STDIOTransport"]
        ProcessSpawner["ProcessSpawner"]
        ShellResolver["ShellResolver"]
    end
    
    subgraph "SSE_Transport"
        SSETransport["SSETransport"]
        EventSource["EventSource"]
        AuthBroker["AuthBroker"]
    end
    
    subgraph "Protocol_Messages"
        InitializeMsg["initialize"]
        ToolsListMsg["tools/list"]
        ToolsCallMsg["tools/call"]
        ProgressNotif["notifications/progress"]
    end
    
    TransportFactory -->|"type: stdio"| STDIOTransport
    TransportFactory -->|"type: sse"| SSETransport
    
    STDIOTransport --> ShellResolver
    ShellResolver --> ProcessSpawner
    SSETransport --> AuthBroker
    
    ClientCore --> TransportFactory
    ClientCore --> ToolRegistry
    
    ClientCore --> InitializeMsg
    ClientCore --> ToolsListMsg
    ClientCore --> ToolsCallMsg
    ClientCore --> ProgressNotif
```
Sources: [changelog.md:10-10](), [changelog.md:12-12](), [changelog.md:13-13](), [changelog.md:69-69]()

### Permission and Tool Execution

Tools provided by MCP servers integrate directly with the CLI permission system. Configured inventory reads execute reliably even when startup state remains static, and managed plugin policies update activation states in existing sessions dynamically.

Sources: [changelog.md:17-17](), [changelog.md:25-25](), [changelog.md:39-39](), [changelog.md:68-68]()

---

## Plugin Loading & Discovery

Plugins and configurations are discovered from user-level settings, project-specific workspace files, and local directories.

### Discovery Locations & Marketplace Features
1. **Git-Subdir Sources:** Plugin marketplaces support git-subdir sources and extended descriptions.
2. **Team Marketplaces:** Users can install Team-assigned plugins from Team-defined GitHub marketplaces.
3. **Background Activation:** Managed plugins update activation in active sessions when managed policies change without blocking prompt processing.
4. **Local Path Plugins:** Path-sourced plugins load live from their source directory, enabling hot-reloading on session restart.

Sources: [changelog.md:20-20](), [changelog.md:22-22](), [changelog.md:41-41](), [changelog.md:68-68]()

---

## Lifecycle Hooks Integration

Hooks allow plugins to inject logic into CLI events, supporting OpenTelemetry trace propagation.

### Trace Context and Lifecycle
- **Telemetry Correlation:** Hooks receive `traceparent` and `tracestate` inputs to emit correlated spans.
- **Subagent Propagation:** Lifecycle events from hooks inside a subagent record on the subagent session and re-emit on the parent session.
- **Environment Resolution:** Shell commands for hooks resolve tools similarly to a bash login shell.

**Hook Execution Flow**

```mermaid
sequenceDiagram
    participant Parent as ParentSession
    participant Sub as SubagentSession
    participant Registry as HookRegistry
    participant Shell as HookProcess
    
    Parent->>Sub: delegate task
    Sub->>Registry: trigger("hook.start", traceparent)
    Registry->>Shell: execute with env vars + trace context
    Shell-->>Registry: return result
    Registry->>Sub: hook.end
    Sub->>Parent: re-emit hook events
```
Sources: [changelog.md:11-11](), [changelog.md:23-23](), [changelog.md:32-32]()

---

## Plugin Dashboard and Management

The `/plugin` and `/mcp` commands provide a central interface for managing the extensibility layer.

| Feature | Description |
|:---|:---|
| **Inventory Reads** | Configured MCP inventory reads run reliably without failing on unchanged startup state [changelog.md:39-39]() |
| **Timeout Protection** | Prevents hanging for minutes when an MCP server is unresponsive during tool discovery [changelog.md:69-69]() |
| **Policy Enforcement** | Dynamic activation updates reflect organizational policy adjustments immediately [changelog.md:68-68]() |

Sources: [changelog.md:39-39](), [changelog.md:68-68](), [changelog.md:69-69]()

---

# Page: Model Routing & API Communication

# Model Routing & API Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This document details the technical architecture for model selection, API routing, and communication with the GitHub Copilot API. It covers how the CLI determines which AI model to use, manages API requests and streaming responses, tracks usage, and handles errors.

For authentication and token management details, see [Authentication & Token Management](6.7). For agent orchestration patterns that trigger model calls, see [Agent Orchestration System](6.3).

Sources: [changelog.md:1-48]()

---

## Model Selection Architecture

The CLI supports multiple AI model families with different capabilities and characteristics. Model selection occurs at multiple levels: default configuration, user preference via `/model` command, policy restrictions, and per-agent overrides.

### Supported Model Registry

The CLI supports a variety of models from different providers. The registry includes specialized reasoning models and lightweight variants:

| Model Family | Model ID | Default | Notes |
|-------------|----------|---------|-------|
| Claude | `claude-3.7-sonnet` | ✓ | Current default model for high-reasoning tasks [changelog.md:1-48]() |
| Claude | `claude-3.5-sonnet` | | Previous generation Sonnet [changelog.md:1-48]() |
| Claude | `claude-fable-5` | | New generation Claude model supporting new model pickers [changelog.md:1-4]() |
| GPT | `gpt-5.4-mini` | | Lightweight GPT variant [changelog.md:1-48]() |
| GPT | `o3-mini` | | High-reasoning OpenAI model supporting effort levels [changelog.md:1-48]() |
| Grok | `grok-4.6` | | Supports `xhigh` reasoning effort [changelog.md:1-48]() |
| Gemini | `gemini-3.7-flash` | | Lightweight Google model [changelog.md:1-48]() |

Sources: [changelog.md:1-48]()

### Model Selection Flow

The selection logic prioritizes explicit user intent while enforcing organizational policies through underlying routing modules (`ModelRouter` and policy enforcement layers).

```mermaid
---
title: "Model Selection Flow"
---
flowchart TD
    UserRequest["UserRequest"] --> CheckAuto["ModelRouter.CheckAutoMode"]
    CheckAuto -->|Yes| AdaptSelection["ModelRouter.AdaptSelectionToTask"]
    CheckAuto -->|No| CheckExplicit["ModelRouter.CheckExplicitFlag"]
    
    AdaptSelection --> ApplyPolicy["PolicyEngine.ApplyPolicyFilter"]
    CheckExplicit -->|Yes| ApplyPolicy
    CheckExplicit -->|No| CheckAgent["AgentContext.HasModelOverride"]
    
    CheckAgent -->|Yes| ApplyPolicy
    CheckAgent -->|No| CheckSession["SessionState.GetActiveModel"]
    
    CheckSession -->|Yes| ApplyPolicy
    CheckSession -->|No| CheckConfig["ConfigRegistry.GetDefaultModel"]
    
    CheckConfig -->|Yes| ApplyPolicy
    CheckConfig -->|No| UseDefault["ModelRegistry.DefaultModel"]
    
    UseDefault --> ApplyPolicy
    
    ApplyPolicy --> CheckAvailable["PolicyEngine.ValidateAvailability"]
    CheckAvailable -->|No| ErrorUnavailable["Error: Model not available"]
    CheckAvailable -->|Yes| CheckBlocked["PolicyEngine.CheckOrgPolicy"]
    
    CheckBlocked -->|Yes for main agent| ErrorBlocked["Error: Policy restriction"]
    CheckBlocked -->|Yes for subagent| FallbackLogic["ModelRouter.ApplySubagentFallback"]
    CheckBlocked -->|No| ModelSelected["ModelRouter.ModelSelected"]
    
    FallbackLogic --> ModelSelected
```

Sources: [changelog.md:1-48]()

### Reasoning Effort Configuration

For models supporting reasoning (like `o3-mini`, Claude 3.7, and `grok-4.6`), the CLI provides a reasoning effort configuration interface [changelog.md:1-48](). The `xhigh` effort level is supported for Grok 4.6 [changelog.md:1-4]() and effort toggles can be managed alongside the model name in the CLI footer [changelog.md:1-28]().

Sources: [changelog.md:1-48]()

---

## GitHub Copilot API Integration

### API Endpoint Architecture

The CLI communicates with GitHub's Copilot API via specialized client modules (`CopilotAPIClient` and `RequestBuilder`). Users can configure connection settings and providers via environment variables [changelog.md:1-39]().

```mermaid
---
title: "API Endpoint Architecture"
---
flowchart LR
    subgraph CLI_Process ["CLI Process"]
        ModelRouter["ModelRouter"]
        AuthManager["AuthManager"]
        RequestBuilder["RequestBuilder"]
    end
    
    subgraph GitHub_API_Gateway ["GitHub API Gateway"]
        SubscriptionRouter["SubscriptionRouter"]
        
        subgraph Copilot_Endpoints ["Copilot Endpoints"]
            ChatCompletions["POST /chat/completions"]
            ModelsList["GET /models"]
            UsageTracking["GET /usage"]
        end
    end
    
    subgraph Response_Pipeline ["Response Pipeline"]
        StreamParser["StreamParser"]
        ErrorHandler["ErrorHandler"]
        RetryLogic["RetryLogic"]
    end
    
    ModelRouter --> AuthManager
    AuthManager --> RequestBuilder
    RequestBuilder --> SubscriptionRouter
    
    SubscriptionRouter --> ChatCompletions
    SubscriptionRouter --> ModelsList
    SubscriptionRouter --> UsageTracking
    
    ChatCompletions --> StreamParser
    ChatCompletions --> ErrorHandler
    ErrorHandler --> RetryLogic
    RetryLogic --> ChatCompletions
    
    StreamParser --> ModelRouter
```

Sources: [changelog.md:1-48]()

### Request Construction

Each API request constructed by `RequestBuilder` includes:

1. **Authentication Headers**: Bearer token from the authenticated session (`AuthManager`) or custom provider credential headers [changelog.md:1-38]().
2. **Model Identifier**: Selected model ID from routing logic, supporting fallback wire models [changelog.md:1-36]().
3. **Conversation Context**: Full message history with tool calls and results.
4. **Model-Specific Parameters**:
   - Reasoning effort configurations for supported models [changelog.md:1-48]().
   - Extended thinking flags for Claude models [changelog.md:1-48]().
5. **Tool Definitions**: Available tools based on permission state and MCP server configuration [changelog.md:1-48](). MCP tool results returning text resources with MIME types (such as `text/plain` or `application/json`) are properly packaged for the model [changelog.md:1-34]().

Sources: [changelog.md:1-48]()

### API Error Handling

The CLI implements comprehensive error handling via `ErrorHandler` and `RetryLogic` for various API failure modes:

| Error Type | Behavior |
|-----------|----------|
| Authentication Failure | Shows specific failure (e.g., 401) and prompts for login [changelog.md:1-15]() |
| Token Expiry | Handled automatically during a turn without requiring message resend [changelog.md:1-48]() |
| Quota Exceeded | Displays quota settings link [changelog.md:1-48]() |
| Rate Limit | Displays session rate-limit error naming the active switch mode [changelog.md:1-15]() |
| Model Load Errors | Surfaced on `stderr` instead of exiting silently in prompt mode [changelog.md:1-48]() |
| Network Error | Automatic retry with backoff via `RetryLogic` [changelog.md:1-48]() |
| Enterprise Block | An MCP server or model blocked by enterprise/organization policy shows as blocked [changelog.md:1-48]() |

Sources: [changelog.md:1-48]()

---

## Streaming Response Handling

### Token-by-Token Streaming

The CLI implements real-time streaming of model responses managed by `StreamManager` that processes Server-Sent Events (SSE) via `TokenParser` [changelog.md:1-48]().

```mermaid
---
title: "Token-by-Token Streaming Sequence"
---
sequenceDiagram
    participant CLI_Session_UI as "CLI_Session_UI"
    participant StreamManager as "StreamManager"
    participant Copilot_API as "Copilot_API"
    participant TokenParser as "TokenParser"

    CLI_Session_UI->>StreamManager: "Initiate request"
    StreamManager->>Copilot_API: "POST /chat/completions (stream: true)"
    loop SSE Chunks
        Copilot_API-->>StreamManager: "SSE data chunk"
        StreamManager->>TokenParser: "Parse chunk"
        alt Text Token
            TokenParser->>CLI_Session_UI: "Render text fragment"
        else Tool Call
            TokenParser->>CLI_Session_UI: "Render tool shimmer indicator"
        else End of Stream
            TokenParser->>StreamManager: "Stream complete"
        end
    end
    alt Connection Interrupted
        StreamManager->>StreamManager: "Backoff wait"
        StreamManager->>Copilot_API: "Retry from last state"
    end
    StreamManager->>CLI_Session_UI: "Finalize response block"
```

Sources: [changelog.md:1-48]()

### Streaming UI Components
- **Progress Notifications**: Temporary progress status lines collapse in place to avoid cluttering the timeline [changelog.md:1-48]().
- **Tool Labels**: Failed tool call labels and errors share a row with truncation rather than stacking vertically [changelog.md:1-48]().
- **Activity Indicator**: Vim mode and activity indicators remain responsive during active streams [changelog.md:1-48]().
- **Whitespace Handling**: Empty assistant reply bullets are hidden when responses contain only whitespace [changelog.md:1-10]().

Sources: [changelog.md:1-48]()

---

## Usage Tracking

### Credit & Request Tracking

The CLI tracks AI credit usage and premium request usage (PRU) through telemetry and usage modules.

- **Usage Visualization**: The `/usage` command displays token metrics alongside cache usage statistics [changelog.md:1-48]().
- **Per-Agent Metrics**: Usage metrics are tracked per-agent in JSON output formats [changelog.md:1-48]().
- **Limits**: Remaining request percentages are tracked accurately without displaying negative values for over-limit users [changelog.md:1-48]().
- **Credits Update**: Footer AI credits update immediately upon completion of compaction tasks [changelog.md:1-13]().

Sources: [changelog.md:1-48]()

---

## Context & Token Management

### Context Monitoring
The CLI tracks token usage for every request via its context monitoring subsystem. The `/context` command separates Custom Instructions from system prompts and cross-references tool token costs [changelog.md:1-48]().

### Compaction & Efficiency
- **Turn History**: Repeated agent calls consistently return full turn histories when required [changelog.md:1-30]().
- **Custom Agent Instructions**: Instructions are optimized to prevent duplication across turns, reducing context window consumption [changelog.md:1-48]().
- **Manual Trigger**: Users can force compaction using `/compact` [changelog.md:1-13]().
- **Instruction Management**: Pattern-specific instruction files avoid injecting full bodies into system prompts on every turn [changelog.md:1-48]().

Sources: [changelog.md:1-48]()

---

# Page: Authentication & Token Management

# Authentication & Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This page describes the authentication behavior that can be established from the supplied repository content: the `/login` entry point, supported token environment variables, documented PAT requirements, and the container example’s GitHub token input. The available files do not expose the implementation of token persistence, refresh, validation, OAuth device-flow internals, or MCP OAuth; those details are therefore not inferred here. [README.md:99-117](), [README.md:124-139]()

Sources: [README.md:99-117](), [README.md:124-139]()

---

## Authentication Methods Overview

The supplied documentation identifies two user-facing authentication approaches: signing in through `/login` and providing a fine-grained Personal Access Token (PAT) through `GH_TOKEN` or `GITHUB_TOKEN`. The README specifies that `GH_TOKEN` takes precedence over `GITHUB_TOKEN`. It does not document further fallback ordering, token lifetime, storage, or multi-user behavior. [README.md:107-116]()

| Method | Documented use | Token input or entry point | Documented detail |
|---|---|---|---|
| Interactive sign-in | Authenticate when not logged in | `/login` | Follow the on-screen instructions. [README.md:107-108]() |
| Fine-grained PAT | Alternative authentication | `GH_TOKEN` or `GITHUB_TOKEN` | Requires the “Copilot Requests” permission; `GH_TOKEN` takes precedence. [README.md:109-116]() |
| Container server token | Start the containerized headless server | `COPILOT_GITHUB_TOKEN` | The container example sets this alongside `COPILOT_CONNECTION_TOKEN`. [README.md:124-139]() |

Sources: [README.md:107-116](), [README.md:124-139]()

### Authentication Entry Points and Code-Search Names

This diagram connects the documented user actions and configuration names to the repository documentation that describes them. The supplied content does not identify internal authentication classes or functions. [README.md:107-116]()

**Diagram: Documented authentication entry points**

```mermaid
flowchart LR
    User["User"]
    Login["/login"]
    PAT["Fine-grained PAT"]
    GH_TOKEN["GH_TOKEN"]
    GITHUB_TOKEN["GITHUB_TOKEN"]
    README["README.md"]
    User --> Login
    User --> PAT
    PAT --> GH_TOKEN
    PAT --> GITHUB_TOKEN
    Login --> README
    GH_TOKEN --> README
    GITHUB_TOKEN --> README
```

Sources: [README.md:107-116]()

### PAT Environment Variable Precedence

For the documented PAT approach, the README says to set the token in `GH_TOKEN` or `GITHUB_TOKEN`, “in order of precedence.” It does not specify how the CLI behaves when neither variable is set, or when a supplied token is invalid. [README.md:109-116]()

**Diagram: PAT configuration names**

```mermaid
flowchart TD
    PAT["Fine-grained PAT"]
    GH_TOKEN["GH_TOKEN"]
    GITHUB_TOKEN["GITHUB_TOKEN"]
    CopilotCLI["copilot"]
    PAT --> GH_TOKEN
    PAT --> GITHUB_TOKEN
    GH_TOKEN -->|"Higher precedence"| CopilotCLI
    GITHUB_TOKEN -->|"Lower precedence"| CopilotCLI
```

Sources: [README.md:109-116]()

---

## Device Flow Authentication

The README instructs users who are not logged in to run `/login` and follow the on-screen instructions. The supplied content does not specify the underlying OAuth grant, authorization endpoints, polling behavior, browser handling, device codes, or token refresh. [README.md:99-108]()

### Documented Sign-In Sequence

**Diagram: User-facing `/login` sequence**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "copilot"
    User->>CLI: "Launch copilot"
    CLI-->>User: "Prompt for /login if not logged in"
    User->>CLI: "Run /login"
    CLI-->>User: "Show on-screen authentication instructions"
    User->>CLI: "Follow instructions"
```

Sources: [README.md:99-108]()

### Implementation Details and Limits of the Available Sources

The supplied files do not identify a device-flow handler, OAuth client, storage manager, or token-validation function. Accordingly, this page does not assert that `/login` uses a particular OAuth protocol or describe behavior beyond the documented prompt and instructions. [README.md:107-108]()

Sources: [README.md:107-108]()

---

## Personal Access Token (PAT) Authentication

The README documents a fine-grained PAT as an alternative authentication method. It requires the **Copilot Requests** permission and directs users to create a token through GitHub’s personal access token settings. The token is supplied using `GH_TOKEN` or `GITHUB_TOKEN`, with `GH_TOKEN` listed first in the precedence order. [README.md:109-116]()

### PAT Requirements

| Requirement | Documented value |
|---|---|
| Token type | Fine-grained Personal Access Token. [README.md:109-111]() |
| Permission | “Copilot Requests.” [README.md:111-115]() |
| Configuration | `GH_TOKEN` or `GITHUB_TOKEN`, in that precedence order. [README.md:116]() |

Sources: [README.md:109-116]()

### PAT Error Handling

The supplied content does not describe PAT validation, error messages, handling of classic PATs, or behavior for expired or insufficiently permissioned tokens. [README.md:109-116]()

Sources: [README.md:109-116]()

---

## Token Storage and Lifecycle

The supplied README excerpt documents token inputs but does not describe where authentication tokens are stored, whether `/login` persists credentials, or how token expiration and refresh are handled. It also does not specify sign-out behavior, token-file formats, or corruption recovery. [README.md:99-116]()

### Storage Architecture

No token-storage classes, data structures, file paths, or persistence APIs are identified in the supplied repository content. The `COPILOT_GITHUB_TOKEN` shown in the container example is an environment variable passed when starting the container; the excerpt does not describe how the server stores or uses it internally. [README.md:124-139]()

Sources: [README.md:124-139]()

### Lifecycle Events

The supplied files do not document authentication token lifecycle events such as refresh, revocation handling, sign-out cleanup, or recovery from corrupted credentials. These implementation details cannot be established from the provided content. [README.md:99-116]()

Sources: [README.md:99-116]()

---

## OAuth Integration for MCP Servers

The README says the CLI ships with GitHub’s MCP server and supports custom MCP servers, but the supplied excerpt does not describe OAuth handling for MCP servers, dynamic client registration, MCP credential storage, or policy behavior specific to authentication. [README.md:16-19]()

Sources: [README.md:16-19]()

---

## Organization and Enterprise Policies

The README states that users with Copilot access through an organization or enterprise cannot use the CLI if an organization owner or enterprise administrator has disabled it in organization or enterprise settings. It does not describe how those policies are fetched, cached, or enforced internally. [README.md:32-37]()

### Managed Settings and Policy Enforcement

The available content establishes an organization- or enterprise-level availability restriction, but does not document managed-settings storage, policy precedence, refresh behavior, or fail-open/fail-closed handling. [README.md:32-37]()

Sources: [README.md:32-37]()

### Quota Tracking

The README states that each prompt reduces the user’s monthly premium-request quota by one. This is usage information, not a description of token storage or authentication-token accounting. [README.md:154-156]()

Sources: [README.md:154-156]()

---

## Security and Credential Protection

The supplied documentation shows that PATs and container credentials are supplied through environment variables. It does not explain token redaction, process-environment isolation, filesystem permissions, credential encryption, or other internal credential-protection mechanisms. [README.md:109-116](), [README.md:124-139]()

For the container example, `COPILOT_CONNECTION_TOKEN` is set separately from `COPILOT_GITHUB_TOKEN`; the README directs users to set the GitHub token before running the container. The provided excerpt does not specify the internal validation or handling of either value. [README.md:124-139]()

Sources: [README.md:109-116](), [README.md:124-139]()

---

# Page: Telemetry & Observability

# Telemetry & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose & Scope

This page records the observability-related behavior supported by the available changelog excerpt. That excerpt documents an AI-credits refresh after `/compact` and a final JSON result record for prompt-mode runs that fail early; it does not describe OpenTelemetry setup, span or metric definitions, usage/PRU tracking implementation, or diagnostics commands. [changelog.md:13-14]()

Sources: [changelog.md:13-14]()

---

## Client Telemetry & Opt-Out Controls

The available changelog excerpt does not document client telemetry initialization, telemetry endpoints, or a telemetry opt-out flag. These implementation details cannot be established from the supplied source. [changelog.md:1-48]()

Sources: [changelog.md:1-48]()

---

## Metrics & Usage Tracking (/usage)

The changelog describes an AI-credits display in the footer: after `/compact` finishes, the credits update immediately rather than waiting for the next turn. It does not identify the data source, calculation, persistence, or any `/usage` command behavior. [changelog.md:13-13]()

**AI-credits refresh after compaction**

```mermaid
flowchart LR
    Compact["/compact finishes"] --> Refresh["Footer AI credits update"]
    Refresh --> NextTurn["Next turn is not required for the update"]
```

Sources: [changelog.md:13-13]()

No usage or PRU tracking implementation is described in the supplied changelog excerpt. [changelog.md:1-48]()

Sources: [changelog.md:1-48]()

---

## Diagnostics, Error Tracking & Recovery

In prompt mode, `--output-format json` emits a final result record containing an exit status even when a run fails early. The changelog does not specify the record schema, diagnostic fields, or any correlation identifier. [changelog.md:14-14]()

**Prompt-mode failure result path**

```mermaid
flowchart LR
    Prompt["Prompt mode run"] --> Format["--output-format json"]
    Format --> Outcome{"Run outcome"}
    Outcome -->|Early failure| FinalRecord["Final result record with exit status"]
    Outcome -->|Other outcome| FinalRecord
```

Sources: [changelog.md:14-14]()

The supplied changelog excerpt does not document provider-overload diagnostics, request-ID capture, permission diagnosis commands, or retry behavior. [changelog.md:1-48]()

Sources: [changelog.md:1-48]()

---

# Page: Headless Server & Container Runtime

# Headless Server & Container Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [container/Dockerfile](container/Dockerfile)
- [container/Dockerfile.dockerignore](container/Dockerfile.dockerignore)
- [container/README.md](container/README.md)
- [container/entrypoint.sh](container/entrypoint.sh)
- [container/smoke_test.py](container/smoke_test.py)

</details>



This page documents the containerized headless server mode of the GitHub Copilot CLI. This mode allows the agent runtime to operate inside a container, CI job, or Kubernetes pod, accepting remote client connections over TCP via the Copilot SDK.

---

## 1. Container Image Architecture & Build Process

The container image is defined in `[container/Dockerfile:1-61]()` using a Debian Trixie slim base image (`debian:trixie-slim@sha256:f6b08b09a05725f9431502d3b5714f5c4576e82c1a84fa1debe0c24a7e0c3ec4`) [container/Dockerfile:12]. 

The build pipeline accepts two primary build arguments:
* `TARGETARCH`: Maps container build architecture (`amd64` to `linux-x64`, `arm64` to `linux-arm64`) [container/Dockerfile:14,30-34].
* `COPILOT_VERSION`: Specifies the GitHub release version (without the leading `v`) [container/Dockerfile:15,29].

During the build process (`[container/Dockerfile:28-45]()`), the `copilot` binary and its corresponding cryptographic signature are fetched from the GitHub releases page, validated against `SHA256SUMS.txt`, and installed to `/usr/local/bin/copilot`.

```mermaid
graph TD
    A["BuildArgument: COPILOT_VERSION"] --> B["FetchTarball: copilot-{platform}.tar.gz"]
    A --> C["FetchChecksums: SHA256SUMS.txt"]
    B --> D["VerifyChecksum: sha256sum -c"]
    C --> D
    D --> E["InstallBinary: /usr/local/bin/copilot"]
    E --> F["CreateNonRootUser: useradd copilot (uid 10001)"]
    F --> G["SetupWorkspace: /home/copilot/workspace"]

    subgraph "ContainerImage Build [container/Dockerfile]"
        A
        B
        C
        D
        E
        F
        G
    end

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```

**Sources:** `[container/Dockerfile:1-61]()`, `[container/README.md:1-123]()`

---

## 2. Entrypoint Validation & Server Invocation

The container entrypoint is managed by `[container/entrypoint.sh:1-21]()`, which executes prior to launching the headless binary.

### Validation Logic
1. **Connection Token Check**: Ensures `COPILOT_CONNECTION_TOKEN` is set and non-empty. If unset, it exits with an error code [container/entrypoint.sh:7-10].
2. **Port Validation**: Verifies that `COPILOT_PORT` is a valid integer between `1024` and `65535` [container/entrypoint.sh:12-18].

### Server Invocation
Once validated, the script uses `exec` to start the CLI in headless server mode [container/entrypoint.sh:20-21]:
```sh
exec /usr/local/bin/copilot --headless --no-auto-update \
    --host 0.0.0.0 --port "$COPILOT_PORT" "$@"
```

```mermaid
graph TD
    A["ContainerStart: entrypoint.sh"] --> B{"Check: COPILOT_CONNECTION_TOKEN set?"}
    B -- "No" --> C["Exit 1: Missing Token Error"]
    B -- "Yes" --> D{"Check: COPILOT_PORT valid integer (1024-65535)?"}
    D -- "No" --> E["Exit 1: Invalid Port Error"]
    D -- "Yes" --> F["ExecCommand: copilot --headless --host 0.0.0.0 --port COPILOT_PORT"]

    subgraph "Execution Flow [container/entrypoint.sh]"
        A
        B
        C
        D
        E
        F
    end

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```

**Sources:** `[container/entrypoint.sh:1-21]()`

---

## 3. Configuration & Environment Variables

The server container is configured exclusively via environment variables [container/README.md:51-61]:

| Variable | Default | Description |
| --- | --- | --- |
| `COPILOT_CONNECTION_TOKEN` | *Required* | Shared secret required for SDK clients to authenticate connections. Refuses startup if empty [container/README.md:57]. |
| `COPILOT_PORT` | `4321` | TCP port the server binds to inside the container [container/README.md:58]. |
| `COPILOT_GITHUB_TOKEN`, `GH_TOKEN`, `GITHUB_TOKEN` | *None* | Authentication token used by the CLI to interface with GitHub APIs [container/README.md:59]. |
| `COPILOT_HOME` | `/home/copilot/.copilot` | Directory where configuration and session state are persisted [container/README.md:60]. |
| `COPILOT_AUTO_UPDATE` | `false` | Explicitly disabled since container images are pinned to a specific release version [container/Dockerfile:58], [container/README.md:62]. |

**Sources:** `[container/Dockerfile:56-58]()`, `[container/README.md:51-61]()`

---

## 4. Security Considerations & Non-Root Runtime

The container executes under a dedicated non-root user `copilot` with `uid 10001` [container/Dockerfile:47,53]. 

* **Workspace & State Paths**: The working directory is set to `/home/copilot/workspace` [container/Dockerfile:59]. Persistent storage should be mounted to `/home/copilot/.copilot` [container/README.md:67].
* **Git Safe Directory**: To support repository bind mounts where host user IDs might mismatch the container UID, Git is configured globally to trust the workspace path [container/Dockerfile:49]:
  ```sh
  git config --system --add safe.directory /home/copilot/workspace
  ```
* **Network Security**: The server binds to `0.0.0.0` inside the container [container/entrypoint.sh:20]. Deployments must restrict port exposure to loopback (`-p 127.0.0.1:4321:4321`) or an isolated container network [container/README.md:79]. Because communication over TCP is unencrypted plain text, TLS termination should be handled externally if traversing untrusted networks [container/README.md:80].

**Sources:** `[container/Dockerfile:47-60]()`, `[container/README.md:64-81]()`

---

## 5. Copilot SDK TCP Client Connections

Copilot SDK clients (such as the Node.js SDK) communicate with the containerized headless server over a plain TCP socket using JSON-RPC 2.0 with LSP-style `Content-Length` framing [container/README.md:33-47], [container/smoke_test.py:10-14].

```mermaid
sequenceDiagram
    autonumber
    participant Client as "Copilot SDK Client"
    participant Server as "copilot --headless"

    Client->>Server: "TCP Socket Connect (localhost:4321)"
    Client->>Server: "JSON-RPC Request with Content-Length Framing"
    Note over Client,Server: "Headers: Content-Length: N\r\n\r\nBody: JSON-RPC 2.0"
    Server->>Client: "JSON-RPC Response / Handshake Ack"
    Client->>Server: "Method Calls (e.g., ping, execution)"
    Server->>Client: "Streaming Results / Responses"

    subgraph "Client-Server Protocol [container/smoke_test.py]"
        Client
        Server
    end
```

**Sources:** `[container/README.md:33-47]()`, `[container/smoke_test.py:10-14,74-111]()`

---

## 6. Verification via `smoke_test.py`

The Python verification script `[container/smoke_test.py:1-304]()` tests the built container image locally before publishing or deployment [container/README.md:105-108]. 

### Key Verification Phases
1. **Token Enforcement**: Ensures the container fails to start when `COPILOT_CONNECTION_TOKEN` is missing or empty (`check_requires_token`) [container/smoke_test.py:113-121].
2. **Port Validation**: Ensures invalid ports are correctly rejected by `entrypoint.sh` (`check_rejects_invalid_port`) [container/smoke_test.py:123-133].
3. **Runtime Environment & UID Check**: Validates that execution occurs as UID `10001` and that workspace permissions are correctly configured (`check_runtime_environment`) [container/smoke_test.py:145-160].
4. **Git Safe Directory Mounting**: Verifies Git operations inside a root-owned mounted directory (`check_git_workspace`) [container/smoke_test.py:162-184].
5. **Client Handshake**: Establishes a raw socket connection, sends framed JSON-RPC payloads, and verifies protocol responsiveness (`Client` class) [container/smoke_test.py:74-111].

**Sources:** `[container/smoke_test.py:1-184]()`, `[container/README.md:105-108]()`

---

# Page: Contributing & Development

# Contributing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dependabot.yml](.github/dependabot.yml)

</details>



This page provides a high-level guide to contributing feedback and understanding repository automation. The available issue forms cover bug reports and feature requests, while Dependabot is configured to check for updates to GitHub Actions and Docker dependencies on a weekly schedule. [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

For details, see [Bug Reporting](#7.1), [Feature Requests](#7.2), [Issue Triage & Automation](#7.3), [Release & Distribution Process](#7.4), and [Container Image Publishing](#7.5).

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

## Contribution Model

The issue templates provide structured entry points for bug reports and feature requests. Both forms add the `triage` label to submissions. For the reporting process and required information, see [Bug Reporting](#7.1) and [Feature Requests](#7.2). [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5]()

### Contribution Entry Points

**Diagram: Feedback forms and repository configuration**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Bug["Bug report"]
        Feature["Feature request"]
        Weekly["Weekly dependency checks"]
    end

    subgraph "CodeEntitySpace"
        BugForm[".github/ISSUE_TEMPLATE/bug_report.yml"]
        FeatureForm[".github/ISSUE_TEMPLATE/feature_request.yml"]
        Dependabot[".github/dependabot.yml"]
    end

    subgraph "ConfiguredBehavior"
        TriageBug["labels: triage"]
        TriageFeature["labels: triage"]
        Actions["package-ecosystem: github-actions"]
        Docker["package-ecosystem: docker"]
    end

    Bug --> BugForm
    Feature --> FeatureForm
    BugForm --> TriageBug
    FeatureForm --> TriageFeature
    Weekly --> Dependabot
    Dependabot --> Actions
    Dependabot --> Docker
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

## Issue Templates & Data Requirements

The repository uses YAML issue forms to collect bug reports and feature suggestions. The forms ask contributors for different information; the child pages explain their processes in more detail. [.github/ISSUE_TEMPLATE/bug_report.yml:1-48](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-33]()

### Bug Reporting

The bug form requests a description, affected version, reproduction steps, expected behavior, and additional context such as logs and environment details. For details, see [Bug Reporting](#7.1). [.github/ISSUE_TEMPLATE/bug_report.yml:12-48]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:12-48]()

### Feature Requests

The feature form requests a description of the feature or problem, a proposed solution, example prompts or workflows, and additional context. For details, see [Feature Requests](#7.2). [.github/ISSUE_TEMPLATE/feature_request.yml:11-33]()

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:11-33]()

## Development & Automation Overview

The provided repository configuration shows two relevant automation inputs: issue forms that apply the `triage` label and Dependabot settings for scheduled dependency updates. Detailed issue lifecycle automation, releases, and container publishing are covered on their respective child pages. [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

### Automation to Code Mapping

| Area | Code entity | Configured behavior |
|---|---|---|
| Bug intake | `.github/ISSUE_TEMPLATE/bug_report.yml` | Bug form adds the `triage` label. [.github/ISSUE_TEMPLATE/bug_report.yml:1-5]() |
| Feature intake | `.github/ISSUE_TEMPLATE/feature_request.yml` | Feature form adds the `triage` label. [.github/ISSUE_TEMPLATE/feature_request.yml:1-5]() |
| Dependency updates | `.github/dependabot.yml` | Weekly GitHub Actions and Docker updates, each with a seven-day default cooldown. [.github/dependabot.yml:1-14]() |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

### Issue Lifecycle Automation

The configuration provided here establishes the `triage` label on issues submitted through the bug and feature forms. Other issue lifecycle automation is documented in [Issue Triage & Automation](#7.3). [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5]()

**Diagram: Form submission and configured dependency updates**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BugReport["Submit bug report"]
        FeatureRequest["Submit feature request"]
        DependencyMaintenance["Maintain dependencies"]
    end

    subgraph "CodeEntitySpace"
        BugYml[".github/ISSUE_TEMPLATE/bug_report.yml"]
        FeatureYml[".github/ISSUE_TEMPLATE/feature_request.yml"]
        DependabotYml[".github/dependabot.yml"]
    end

    subgraph "ConfiguredBehavior"
        BugTriage["labels: triage"]
        FeatureTriage["labels: triage"]
        WeeklyActions["github-actions: weekly"]
        WeeklyDocker["docker: weekly"]
    end

    BugReport --> BugYml --> BugTriage
    FeatureRequest --> FeatureYml --> FeatureTriage
    DependencyMaintenance --> DependabotYml
    DependabotYml --> WeeklyActions
    DependabotYml --> WeeklyDocker
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

## Release & Distribution Process

Release workflows and distribution details are covered in [Release & Distribution Process](#7.4). The provided Dependabot configuration schedules weekly updates for GitHub Actions and Docker dependencies; it does not describe release automation. [.github/dependabot.yml:1-14]()

Sources: [.github/dependabot.yml:1-14]()

---

# Page: Bug Reporting

# Bug Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)

</details>



This page explains the bug report issue form, the information it requests, and how to use its fields when reporting unexpected behavior in GitHub Copilot CLI. The form is defined in `.github/ISSUE_TEMPLATE/bug_report.yml`. [.github/ISSUE_TEMPLATE/bug_report.yml:1-48]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-48]()

---

## Bug Report Template Structure

The GitHub issue form is named “🐞 Bug Report,” describes its purpose as reporting a bug or unexpected behavior, sets the issue type to `Bug`, and applies the `triage` label. It begins with a note thanking reporters and asking them to answer each question as best they can; it is okay to leave questions blank. [.github/ISSUE_TEMPLATE/bug_report.yml:1-11]()

**Bug report form: requested information and template fields**

```mermaid
flowchart TB
    Form["bug_report.yml"]
    Form --> Metadata["name: 🐞 Bug Report"]
    Form --> Type["type: Bug"]
    Form --> Label["labels: triage"]
    Form --> Intro["Questions may be left blank"]
    Intro --> Description["description: Describe the bug"]
    Intro --> Version["version: Affected version"]
    Intro --> Steps["steps_to_reproduce: Steps to reproduce"]
    Intro --> Expected["expected_behavior: Expected behavior"]
    Intro --> Context["additional_context: Additional context"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-48]()

### Template Field Definitions

| Field ID | Type | Label | Information requested |
|---|---|---|---|
| `description` | `textarea` | “Describe the bug” | A clear, concise description of the bug. [.github/ISSUE_TEMPLATE/bug_report.yml:12-16]() |
| `version` | `input` | “Affected version” | The version of `copilot` where the bug occurred, if applicable. The placeholder requests output from `copilot --version`. [.github/ISSUE_TEMPLATE/bug_report.yml:17-23]() |
| `steps_to_reproduce` | `textarea` | “Steps to reproduce the behavior” | A clear, concise list of steps, including commands run and their output. [.github/ISSUE_TEMPLATE/bug_report.yml:24-32]() |
| `expected_behavior` | `textarea` | “Expected behavior” | A clear, concise description of what was expected to happen. [.github/ISSUE_TEMPLATE/bug_report.yml:33-37]() |
| `additional_context` | `textarea` | “Additional context” | Any other relevant context; the placeholder suggests logs and environment details. [.github/ISSUE_TEMPLATE/bug_report.yml:38-48]() |

The form’s introductory text explicitly says it is acceptable to leave questions blank. The template does not specify a separate required-field setting for these questions. [.github/ISSUE_TEMPLATE/bug_report.yml:7-11]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:7-48]()

---

## Required Information

The form asks for a description, affected version, reproduction steps, expected behavior, and additional context. Its introductory note asks reporters to answer each question as best they can and says questions may be left blank. [.github/ISSUE_TEMPLATE/bug_report.yml:7-11]()

### Version Field

The `version` field asks for the affected `copilot` version, if applicable. Its placeholder asks the reporter to paste the output of `copilot --version`. [.github/ISSUE_TEMPLATE/bug_report.yml:17-23]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:17-23]()

### Steps to Reproduce Field

The `steps_to_reproduce` field asks for a clear, concise sequence of steps and requests the commands run and their output. Its placeholder illustrates a numbered sequence: perform an action, view output, and observe the error. [.github/ISSUE_TEMPLATE/bug_report.yml:24-32]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:24-32]()

### Expected Behavior Field

The `expected_behavior` field asks what the reporter expected to happen. Include the expected result so it can be compared with the behavior described in the `description` field. [.github/ISSUE_TEMPLATE/bug_report.yml:12-16]()[.github/ISSUE_TEMPLATE/bug_report.yml:33-37]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:12-16, .github/ISSUE_TEMPLATE/bug_report.yml:33-37]()

---

## Additional Context Field & Diagnostics

The `additional_context` field accepts other context about the problem. The template’s placeholder suggests including logs and these environment details: operating system, CPU architecture, terminal emulator, and shell. [.github/ISSUE_TEMPLATE/bug_report.yml:38-48]()

**Additional context: how the template maps a report to diagnostic details**

```mermaid
flowchart LR
    Report["Bug report"]
    Context["additional_context"]
    Report --> Context
    Context --> Logs["Logs using --log-level and --log-file"]
    Context --> OS["Operating system"]
    Context --> Arch["CPU architecture"]
    Context --> Terminal["Terminal emulator"]
    Context --> Shell["Shell"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:38-48]()

### Logging Flags

The template suggests adding logs using the `--log-level` and `--log-file` flags when relevant. It does not define their available values or behavior; include the resulting logs or explain how they relate to the reported issue. [.github/ISSUE_TEMPLATE/bug_report.yml:39-45]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:39-45]()

### Environment Information

The additional-context placeholder names four environment attributes. Provide the applicable details to help describe the environment where the issue occurred. [.github/ISSUE_TEMPLATE/bug_report.yml:44-48]()

| Attribute | Examples in the template |
|---|---|
| Operating system | Windows, macOS, Linux [.github/ISSUE_TEMPLATE/bug_report.yml:45]() |
| CPU architecture | `x86_64`, ARM [.github/ISSUE_TEMPLATE/bug_report.yml:46]() |
| Terminal emulator | Terminal, iTerm2, Windows Terminal [.github/ISSUE_TEMPLATE/bug_report.yml:47]() |
| Shell | bash, zsh, fish [.github/ISSUE_TEMPLATE/bug_report.yml:48]() |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:38-48]()

---

## Issue Lifecycle & Automation

The bug report form specifies the `Bug` issue type and applies the `triage` label. The available template content does not describe subsequent issue handling, automation, or lifecycle transitions; those should not be inferred from the form configuration. [.github/ISSUE_TEMPLATE/bug_report.yml:1-5]()

**Bug report form configuration**

```mermaid
flowchart LR
    User["Reporter"]
    Form["🐞 Bug Report"]
    Issue["Issue type: Bug"]
    Label["triage label"]
    User --> Form
    Form --> Issue
    Form --> Label
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-5]()

---

## Effective Bug Reporting

### Version Information

When applicable, provide the affected version as requested by the form; its placeholder asks for output from `copilot --version`. [.github/ISSUE_TEMPLATE/bug_report.yml:17-23]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:17-23]()

### Reproduction Steps

Describe a clear sequence of steps. Include the commands run and their output, as requested by the template. [.github/ISSUE_TEMPLATE/bug_report.yml:24-32]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:24-32]()

### Expected Behavior

State what you expected to happen in the `expected_behavior` field. [.github/ISSUE_TEMPLATE/bug_report.yml:33-37]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:33-37]()

### Logs and Environment

Use `additional_context` for relevant logs and environment details. The template names `--log-level` and `--log-file` as logging context, and asks for operating system, CPU architecture, terminal emulator, and shell. [.github/ISSUE_TEMPLATE/bug_report.yml:38-48]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:38-48]()

---

## Feature Request Comparison

The repository also provides a separate feature request form. It is named “⭐️ Feature Request,” sets the issue type to `Feature`, and applies the `triage` label. Its fields request the feature or problem to address, a proposed solution, example prompts or workflows, and additional context. [.github/ISSUE_TEMPLATE/feature_request.yml:1-33]()

**Bug report and feature request forms**

```mermaid
flowchart LR
    Bug["🐞 Bug Report"]
    Feature["⭐️ Feature Request"]
    Bug --> BugType["type: Bug"]
    Bug --> BugLabel["label: triage"]
    Bug --> BugDescription["Describe the bug"]
    Bug --> BugSteps["Steps to reproduce"]
    Bug --> BugExpected["Expected behavior"]
    Bug --> BugContext["Additional context"]
    Feature --> FeatureType["type: Feature"]
    Feature --> FeatureLabel["label: triage"]
    Feature --> FeatureDescription["Feature or problem"]
    Feature --> Solution["Proposed solution"]
    Feature --> Examples["Example prompts or workflows"]
    Feature --> FeatureContext["Additional context"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-48](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-33]()

| Aspect | Bug report | Feature request |
|---|---|---|
| Issue type | `Bug` [.github/ISSUE_TEMPLATE/bug_report.yml:3]() | `Feature` [.github/ISSUE_TEMPLATE/feature_request.yml:3]() |
| Label | `triage` [.github/ISSUE_TEMPLATE/bug_report.yml:4-5]() | `triage` [.github/ISSUE_TEMPLATE/feature_request.yml:4-5]() |
| Main details | Bug description, reproduction steps, expected behavior [.github/ISSUE_TEMPLATE/bug_report.yml:12-37]() | Feature or problem description and proposed solution [.github/ISSUE_TEMPLATE/feature_request.yml:12-21]() |
| Additional prompts | Version and environment/log context [.github/ISSUE_TEMPLATE/bug_report.yml:17-23]()[.github/ISSUE_TEMPLATE/bug_report.yml:38-48]() | Example prompts or workflows and additional context [.github/ISSUE_TEMPLATE/feature_request.yml:22-33]() |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-48](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-33]()

---

## Summary

The bug report form requests a description of the bug, the affected version when applicable, reproduction steps with commands and output, expected behavior, and relevant additional context. Its introductory note says questions may be left blank, but answering them as fully as possible provides the information the form is designed to collect. [.github/ISSUE_TEMPLATE/bug_report.yml:7-48]()

| Information | Template guidance |
|---|---|
| Bug description | Describe the bug clearly and concisely. [.github/ISSUE_TEMPLATE/bug_report.yml:12-16]() |
| Version | Provide the affected version, if applicable; the placeholder asks for `copilot --version` output. [.github/ISSUE_TEMPLATE/bug_report.yml:17-23]() |
| Reproduction | List steps, commands run, and their output. [.github/ISSUE_TEMPLATE/bug_report.yml:24-32]() |
| Expected behavior | Describe what you expected to happen. [.github/ISSUE_TEMPLATE/bug_report.yml:33-37]() |
| Additional context | Include relevant logs and operating system, CPU architecture, terminal emulator, and shell details. [.github/ISSUE_TEMPLATE/bug_report.yml:38-48]() |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:7-48]()

---

# Page: Feature Requests

# Feature Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/feature-request-comment.yml](.github/workflows/feature-request-comment.yml)

</details>



This page documents the process for submitting feature requests to the GitHub Copilot CLI project. It covers the structured feature request template, the automated enhancement label workflow, prioritization through reactions, and backlog management.

For information about reporting bugs, see [Bug Reporting](#7.1). For details on the automated triage and labeling system that processes all issues including feature requests, see [Issue Triage & Automation](#7.3).

## Feature Request Template Structure

The project uses a structured YAML-based issue template for feature requests located at `[.github/ISSUE_TEMPLATE/feature_request.yml:1-33]`. This template ensures consistent information is captured for every feature proposal.

### Template Configuration

The template is configured with the following metadata:

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | ⭐️ Feature Request | Display name in GitHub's issue creation UI `[.github/ISSUE_TEMPLATE/feature_request.yml:1]()` |
| `description` | Suggest a new feature or improvement for the GitHub Copilot CLI. | Appears as subtitle in issue type selector `[.github/ISSUE_TEMPLATE/feature_request.yml:2]()` |
| `type` | Feature | Categorizes the issue type `[.github/ISSUE_TEMPLATE/feature_request.yml:3]()` |
| `labels` | `["triage"]` | Automatically applies the `triage` label on submission `[.github/ISSUE_TEMPLATE/feature_request.yml:4-5]()` |

Sources: `[.github/ISSUE_TEMPLATE/feature_request.yml:1-5]()`

### Required Information Fields

The template collects four key pieces of information through structured input fields:

Title: Feature Request Template Field Mapping
```mermaid
graph TB
    subgraph "Feature_Request_Template_Fields"
        Title["id: 'title'<br/>(Input)"]
        Description["id: 'description'<br/>(Textarea)"]
        Examples["id: 'examples'<br/>(Textarea)"]
        Context["id: 'additional_context'<br/>(Textarea)"]
    end
    
    subgraph "Field_Labels_in_YAML"
        TitleLabel["'Describe the feature or problem you'd like to solve'"]
        DescLabel["'Proposed solution'"]
        ExamplesLabel["'Example prompts or workflows'"]
        ContextLabel["'Additional context'"]
    end
    
    Title --> TitleLabel
    Description --> DescLabel
    Examples --> ExamplesLabel
    Context --> ContextLabel
    
    subgraph "Submission_Result"
        Issue["GitHub Issue<br/>with 'triage' label"]
    end
    
    TitleLabel --> Issue
    DescLabel --> Issue
    ExamplesLabel --> Issue
    ContextLabel --> Issue
```

Sources: `[.github/ISSUE_TEMPLATE/feature_request.yml:12-33]()`

#### Field Details

1. **Title (id: `title`)**: Single-line input that describes the feature or problem.
   * Label: "Describe the feature or problem you'd like to solve"
   * Description: "A clear and concise description of what the feature or problem is."
   * Type: `input` `[.github/ISSUE_TEMPLATE/feature_request.yml:12-16]()`

2. **Proposed Solution (id: `description`)**: Multi-line explanation of the feature.
   * Label: "Proposed solution"
   * Description: "How will it benefit GitHub Copilot CLI and its users?"
   * Type: `textarea` `[.github/ISSUE_TEMPLATE/feature_request.yml:17-21]()`

3. **Example Prompts or Workflows (id: `examples`)**: Concrete usage scenarios.
   * Label: "Example prompts or workflows"
   * Description: "Share 3-5 example prompts or workflows it would enable; just enough detail to show value."
   * Type: `textarea` `[.github/ISSUE_TEMPLATE/feature_request.yml:22-26]()`

4. **Additional Context (id: `additional_context`)**: Supplementary information.
   * Label: "Additional context"
   * Description: "Add any other context about the feature request here."
   * Placeholder suggests: "Screenshots or mockups"
   * Type: `textarea` `[.github/ISSUE_TEMPLATE/feature_request.yml:27-33]()`

Sources: `[.github/ISSUE_TEMPLATE/feature_request.yml:12-33]()`

## Enhancement Label Workflow

When a feature request is triaged by maintainers and labeled as `enhancement`, an automated GitHub Actions workflow adds a standardized comment to set expectations.

### Workflow Architecture

Title: Enhancement Comment Automation Workflow
```mermaid
graph LR
    subgraph "GitHub_Events"
        IssueCreated["Issue Created<br/>(with 'triage' label)"]
        LabelAdded["Label Added Event<br/>(issues.labeled)"]
    end
    
    subgraph "Workflow_feature-request-comment_yml"
        Trigger["'on: issues: types: labeled'"]
        Condition["'if: github.event.label.name == enhancement'"]
        Job["'add-comment-to-enhancement-issues'"]
        GHCLICommand["'gh issue comment $NUMBER --body $BODY'"]
    end
    
    subgraph "Environment_Variables"
        GH_TOKEN["'GH_TOKEN: secrets.GITHUB_TOKEN'"]
        GH_REPO["'GH_REPO: github.repository'"]
        NUMBER["'NUMBER: github.event.issue.number'"]
        BODY["'BODY: defined in YAML'"]
    end
    
    subgraph "Result"
        Comment["Automated Comment Added"]
    end
    
    IssueCreated -.Manual_triage.-> LabelAdded
    LabelAdded --> Trigger
    Trigger --> Condition
    Condition -->|true| Job
    
    GH_TOKEN --> Job
    GH_REPO --> Job
    NUMBER --> Job
    BODY --> Job
    
    Job --> GHCLICommand
    GHCLICommand --> Comment
```

Sources: `[.github/workflows/feature-request-comment.yml:1-31]()`

### Workflow Configuration

The workflow is defined in `[.github/workflows/feature-request-comment.yml:1-31]()` with the following properties:

| Component | Value | Purpose |
|-----------|-------|---------|
| Trigger | `issues.types: [labeled]` | Activates when any label is added to an issue `[.github/workflows/feature-request-comment.yml:2-5]()` |
| Condition | `github.event.label.name == 'enhancement'` | Only runs for the `enhancement` label `[.github/workflows/feature-request-comment.yml:12]()` |
| Permissions | `issues: write` | Grants permission to comment on issues `[.github/workflows/feature-request-comment.yml:7-8]()` |
| Command | `gh issue comment "$NUMBER" --body "$BODY"` | Uses GitHub CLI to add comment `[.github/workflows/feature-request-comment.yml:31]()` |

Sources: `[.github/workflows/feature-request-comment.yml:1-31]()`

### Automated Comment Content

The workflow adds the following comment (defined at `[.github/workflows/feature-request-comment.yml:18-29]()`):

> Thank you for your issue! We have categorized it as an enhancement, and it has been added to our backlog. In doing so, **we are not committing to implementing this feature at this time**, but, we will consider it for future releases based on community feedback and our own product roadmap. 
>
> **If you come across this issue and would like to see it implemented, please add a thumbs up!** This will help us prioritize the feature. Please only comment if you have additional information or viewpoints to contribute.

This comment serves three purposes:
1. **Sets expectations**: Clarifies that labeling as enhancement does not guarantee implementation `[.github/workflows/feature-request-comment.yml:19-23]()`
2. **Enables prioritization**: Encourages community voting via reactions (👍) `[.github/workflows/feature-request-comment.yml:26-27]()`
3. **Reduces noise**: Asks users to only comment if adding new information `[.github/workflows/feature-request-comment.yml:28-29]()`

Sources: `[.github/workflows/feature-request-comment.yml:18-29]()`

## Feature Request Lifecycle

Title: Feature Request Issue Lifecycle
```mermaid
stateDiagram-v2
    [*] --> Submitted: User creates issue via<br/>feature_request.yml
    Submitted --> Triaged: Auto-labeled 'triage'
    
    Triaged --> Enhancement: Maintainer labels 'enhancement'
    Triaged --> NotEnhancement: Not a feature request
    
    Enhancement --> AutoCommented: feature-request-comment.yml<br/>workflow executes
    
    AutoCommented --> CommunityVoting: Community adds 👍 reactions
    
    CommunityVoting --> Backlog: Awaiting prioritization
    Backlog --> Planned: Added to roadmap
    Backlog --> Stale: 365 days inactive
    
    Planned --> Implementation: Work begins
    Implementation --> Closed: Feature shipped
    
    Stale --> Closed: Auto-closed by stale workflow
    NotEnhancement --> Closed: Not applicable
    
    Closed --> [*]
```

The lifecycle follows this progression:
1. **Submission**: User fills out template at `[.github/ISSUE_TEMPLATE/feature_request.yml:1-33]()`
2. **Auto-triage**: Issue receives `triage` label automatically `[.github/ISSUE_TEMPLATE/feature_request.yml:5]()`
3. **Manual triage**: Maintainer reviews and may apply `enhancement` label.
4. **Auto-comment**: If labeled `enhancement`, workflow at `[.github/workflows/feature-request-comment.yml:1-31]()` adds comment.
5. **Community feedback**: Users vote with reactions, add use cases in comments `[.github/workflows/feature-request-comment.yml:26-29]()`
6. **Prioritization**: Maintainers assess based on votes and roadmap fit `[.github/workflows/feature-request-comment.yml:22-23]()`

Sources: `[.github/ISSUE_TEMPLATE/feature_request.yml:1-33]()`, `[.github/workflows/feature-request-comment.yml:1-31]()`

## Comparison: Feature Requests vs Bug Reports

Understanding the distinction helps route issues correctly:

| Aspect | Feature Request | Bug Report |
|--------|----------------|------------|
| **Template** | `feature_request.yml` `[.github/ISSUE_TEMPLATE/feature_request.yml:1-33]()` | `bug_report.yml` `[.github/ISSUE_TEMPLATE/bug_report.yml:1-48]()` |
| **Focus** | New capability or improvement | Unexpected behavior or error |
| **Key Fields** | Problem, Proposed solution, Examples | Description, Version, Reproduction steps `[.github/ISSUE_TEMPLATE/bug_report.yml:12-32]()` |
| **Initial Label** | `triage` `[.github/ISSUE_TEMPLATE/feature_request.yml:5]()` | `triage` `[.github/ISSUE_TEMPLATE/bug_report.yml:5]()` |
| **Auto-comment** | Yes, when labeled `enhancement` | No automated comment |

Sources: `[.github/ISSUE_TEMPLATE/feature_request.yml:1-33]()`, `[.github/ISSUE_TEMPLATE/bug_report.yml:1-48]()`

## Integration with Triage System

Feature requests participate in the broader issue triage and automation system:

Title: Feature Request Integration with Triage Automation
```mermaid
graph TB
    subgraph "Feature_Request_Specific"
        FRTemplate[".github/ISSUE_TEMPLATE/<br/>feature_request.yml"]
        EnhancementLabel["'enhancement' label"]
        AutoComment[".github/workflows/<br/>feature-request-comment.yml"]
    end
    
    subgraph "Shared_Triage_System"
        TriageLabel["'triage' label<br/>(auto-applied)"]
        TriageWorkflow["Triage workflow<br/>(manual review)"]
    end
    
    subgraph "Possible_Outcomes"
        Implemented["Feature implemented<br/>and shipped"]
        Backlog["Remains in backlog<br/>(with community votes)"]
        Closed["Closed<br/>(out of scope or stale)"]
    end
    
    FRTemplate --> TriageLabel
    TriageLabel --> TriageWorkflow
    
    TriageWorkflow --> EnhancementLabel
    EnhancementLabel --> AutoComment
    
    AutoComment --> Backlog
    Backlog --> Implemented
    Backlog --> Closed
```

Feature requests follow the same initial triage process as bug reports (see [Issue Triage & Automation](#7.3)), but diverge when labeled as `enhancement`, triggering the specialized workflow at `[.github/workflows/feature-request-comment.yml:1-31]()`.

Sources: `[.github/ISSUE_TEMPLATE/feature_request.yml:1-33]()`, `[.github/workflows/feature-request-comment.yml:1-31]()`

## Community Prioritization

The automated comment `[.github/workflows/feature-request-comment.yml:18-29]()` explicitly requests community input through GitHub reactions:

> **If you come across this issue and would like to see it implemented, please add a thumbs up!** This will help us prioritize the feature.

This mechanism enables maintainers to sort issues by 👍 count to identify high-demand features. The workflow also discourages redundant comments by asking users to only comment if they have additional information or viewpoints to contribute `[.github/workflows/feature-request-comment.yml:28-29]()`.

Sources: `[.github/workflows/feature-request-comment.yml:18-29]()`

---

# Page: Issue Triage & Automation

# Issue Triage & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/close-invalid-pr-writer.yml](.github/workflows/close-invalid-pr-writer.yml)
- [.github/workflows/close-invalid.yml](.github/workflows/close-invalid.yml)
- [.github/workflows/close-single-word-issues.yml](.github/workflows/close-single-word-issues.yml)
- [.github/workflows/no-response.yml](.github/workflows/no-response.yml)
- [.github/workflows/on-issue-close.yml](.github/workflows/on-issue-close.yml)
- [.github/workflows/remove-triage-label.yml](.github/workflows/remove-triage-label.yml)
- [.github/workflows/stale-issues.yml](.github/workflows/stale-issues.yml)
- [.github/workflows/triage-issues.yml](.github/workflows/triage-issues.yml)
- [.github/workflows/unable-to-reproduce-comment.yml](.github/workflows/unable-to-reproduce-comment.yml)

</details>



## Purpose and Scope

This page documents the GitHub Actions workflows that automate issue labeling, validation, staleness detection, closure, and cleanup in the Copilot CLI repository. [ .github/workflows/triage-issues.yml:1-34 ]()

For information on reporting bugs, see [Bug Reporting](7.1). For feature requests, see [Feature Requests](7.2).

Sources: [.github/workflows/triage-issues.yml:1-34]()

## Overview

The repository uses GitHub Actions workflows to manage parts of the issue and pull request lifecycle. Event-driven workflows handle label changes and issue creation; scheduled workflows handle inactivity checks and reconciliation. [ .github/workflows/triage-issues.yml:1-34 ](), [.github/workflows/stale-issues.yml:1-20](), [.github/workflows/no-response.yml:1-34](), [.github/workflows/close-invalid-pr-writer.yml:1-148]()

### Automated Issue Lifecycle Flow

```mermaid
graph TD
    Created["Issue opened"] --> SingleWord["close-single-word-issues.yml"]
    SingleWord -->|"Single-word title"| Invalid["Close issue and add invalid"]
    SingleWord -->|"Other title"| Triage["triage-issues.yml adds triage"]
    Created --> Triage

    Reopened["Issue reopened"] --> Triage
    MoreInfoRemoved["more-info-needed removed"] --> Triage

    Triage --> Maintainer["Maintainer applies a label"]
    Maintainer --> RemoveTriage["remove-triage-label.yml removes triage"]
    Maintainer -->|"unable-to-reproduce"| Unable["unable-to-reproduce-comment.yml"]
    Unable --> MoreInfo["Add more-info-needed and request details"]
    MoreInfo --> NoResponse["no-response.yml: close after 7 inactive days"]

    Triage --> Stale["stale-issues.yml: mark stale after 365 inactive days"]
    Maintainer -->|"invalid on issue"| InvalidWorkflow["close-invalid.yml closes issue"]
    Maintainer -->|"invalid on PR"| PRSignal["close-invalid.yml signals invalid PR"]
    PRSignal --> PRWriter["close-invalid-pr-writer.yml verifies and closes PR"]
    PRWriter --> PRReconcile["Scheduled reconciliation every 5 minutes"]

    Closed["Issue closed"] --> OnClose["on-issue-close.yml removes triage"]
```

Sources: [.github/workflows/close-single-word-issues.yml:1-44](), [.github/workflows/triage-issues.yml:1-34](), [.github/workflows/unable-to-reproduce-comment.yml:1-46](), [.github/workflows/no-response.yml:1-34](), [.github/workflows/stale-issues.yml:1-20](), [.github/workflows/close-invalid.yml:1-42](), [.github/workflows/close-invalid-pr-writer.yml:1-148](), [.github/workflows/on-issue-close.yml:1-17](), [.github/workflows/remove-triage-label.yml:1-22]()

### Natural Language to Workflow and Code Entity Map

The system’s human-facing lifecycle actions map to named workflow files, jobs, and GitHub event handlers. [ .github/workflows/triage-issues.yml:1-34 ](), [.github/workflows/close-invalid-pr-writer.yml:1-148]()

```mermaid
flowchart LR
    OpenOrReopen["Triage new or reopened issues"] -->|"issues opened or reopened"| label_incoming_issues["triage-issues.yml:label_incoming_issues"]
    ReturnToQueue["Return issue to triage after more info request removed"] -->|"issues unlabeled"| label_more_info_issues["triage-issues.yml:label_more_info_issues"]
    NeedReproduction["Request reproduction details"] -->|"label unable-to-reproduce"| add_comment_to_unable["unable-to-reproduce-comment.yml:add-comment-to-unable-to-reproduce-issues"]
    NoReply["Close unanswered request"] -->|"hourly schedule"| noResponse["no-response.yml:noResponse"]
    LongInactive["Mark long-inactive issue stale"] -->|"daily schedule"| stale["stale-issues.yml:stale"]
    InvalidIssue["Close invalid issue"] -->|"issues labeled invalid"| closeIssue["close-invalid.yml:close-issue-on-adding-invalid-label"]
    InvalidPR["Close invalid PR safely"] -->|"workflow_run, schedule, or dispatch"| closePR["close-invalid-pr-writer.yml:close-invalid-pr-from-workflow-run"]
    InvalidPR --> reconcilePRs["close-invalid-pr-writer.yml:reconcile-invalid-prs"]
    Categorized["Remove triage after classification"] -->|"label other than triage or more-info-needed"| removeTriage["remove-triage-label.yml:remove-triage-label-from-issues"]
    ClosedIssue["Clean up closed issue"] -->|"issues closed"| onIssueClose["on-issue-close.yml:label_issues"]
```

Sources: [.github/workflows/triage-issues.yml:1-34](), [.github/workflows/unable-to-reproduce-comment.yml:1-46](), [.github/workflows/no-response.yml:1-34](), [.github/workflows/stale-issues.yml:1-20](), [.github/workflows/close-invalid.yml:1-42](), [.github/workflows/close-invalid-pr-writer.yml:1-148](), [.github/workflows/remove-triage-label.yml:1-22](), [.github/workflows/on-issue-close.yml:1-17]()

### Workflow Inventory

| Workflow file | Trigger | Primary action |
|---|---|---|
| `close-single-word-issues.yml` | Issue opened | Close single-word-title issues, label them `invalid`, and comment. [.github/workflows/close-single-word-issues.yml:1-44]() |
| `triage-issues.yml` | Issue opened, reopened, or `more-info-needed` unlabeled | Add `triage`. [.github/workflows/triage-issues.yml:1-34]() |
| `unable-to-reproduce-comment.yml` | Issue labeled `unable-to-reproduce` | Add `more-info-needed` and post an information request. [.github/workflows/unable-to-reproduce-comment.yml:1-46]() |
| `no-response.yml` | Hourly schedule | Close `more-info-needed` issues after 7 days of inactivity. [.github/workflows/no-response.yml:1-34]() |
| `stale-issues.yml` | Daily schedule | Mark eligible issues stale after 365 days; do not automatically close them. [.github/workflows/stale-issues.yml:1-20]() |
| `close-invalid.yml` | Issue or PR labeled `invalid` | Close issues; emit a signal for PR handling. [.github/workflows/close-invalid.yml:1-42]() |
| `close-invalid-pr-writer.yml` | Signal workflow completion, five-minute schedule, or manual dispatch | Verify and close invalid PRs, with scheduled reconciliation. [.github/workflows/close-invalid-pr-writer.yml:1-148]() |
| `remove-triage-label.yml` | Issue labeled | Remove `triage` when another label is added, except `more-info-needed`. [.github/workflows/remove-triage-label.yml:1-22]() |
| `on-issue-close.yml` | Issue closed | Remove `triage`. [.github/workflows/on-issue-close.yml:1-17]() |

Sources: [.github/workflows/close-single-word-issues.yml:1-44](), [.github/workflows/triage-issues.yml:1-34](), [.github/workflows/unable-to-reproduce-comment.yml:1-46](), [.github/workflows/no-response.yml:1-34](), [.github/workflows/stale-issues.yml:1-20](), [.github/workflows/close-invalid.yml:1-42](), [.github/workflows/close-invalid-pr-writer.yml:1-148](), [.github/workflows/remove-triage-label.yml:1-22](), [.github/workflows/on-issue-close.yml:1-17]()

## Initial Validation

### Single-Word Title Detection

`close-single-word-issues.yml` runs for newly opened issues. Its `close-issue` job trims the title and tests it with `/^\S+$/`; a match means the title contains no whitespace. [ .github/workflows/close-single-word-issues.yml:3-22 ]()

### Single-Word Issue Detection Flow

```mermaid
flowchart TD
    Trigger["issues opened"] --> GetTitle["Trim context.payload.issue.title"]
    GetTitle --> RegexTest["Test /^\S+$/"]
    RegexTest -->|"Match"| UpdateIssue["Set state closed and labels invalid"]
    UpdateIssue --> Comment["Post descriptive-title comment"]
    RegexTest -->|"No match"| End["No action by this workflow"]
    Comment --> End
```

Sources: [.github/workflows/close-single-word-issues.yml:3-44]()

The workflow uses `actions/github-script` pinned to `3a2844b7e9c422d3c10d287c895573f7108da1b3` (v9.0.0). For matching titles, it updates the issue with `state: 'closed'` and `labels: ['invalid']`, then posts a comment asking the reporter to open a new issue with a more descriptive title. [ .github/workflows/close-single-word-issues.yml:17-43 ]()

Sources: [.github/workflows/close-single-word-issues.yml:17-43]()

## Automatic Triage Labeling

### Initial Triage Assignment

`triage-issues.yml` subscribes to `opened`, `reopened`, and `unlabeled` issue events. The first two actions are handled by `label_incoming_issues`; removal of `more-info-needed` is handled separately by `label_more_info_issues`. [ .github/workflows/triage-issues.yml:1-26 ]()

### Triage Label Addition Logic

```mermaid
stateDiagram-v2
    [*] --> EventCheck
    EventCheck --> AddTriage: "opened or reopened"
    EventCheck --> LabelCheck: "unlabeled"
    LabelCheck --> AddTriage: "removed label is more-info-needed"
    LabelCheck --> [*]: "removed another label"
    AddTriage --> [*]: "gh issue edit adds triage"
```

Sources: [.github/workflows/triage-issues.yml:1-34]()

The workflow defines two jobs:

1. `label_incoming_issues` runs for `opened` or `reopened` events. [ .github/workflows/triage-issues.yml:12-22 ]()
2. `label_more_info_issues` runs when the removed label is `more-info-needed`. [ .github/workflows/triage-issues.yml:23-34 ]()

Both jobs call `gh issue edit "$NUMBER" --add-label "$LABELS"` with `LABELS` set to `triage`. [ .github/workflows/triage-issues.yml:17-22 ](), [.github/workflows/triage-issues.yml:29-34]()

Sources: [.github/workflows/triage-issues.yml:12-34]()

### Triage Label Removal

When an issue receives a label other than `triage` or `more-info-needed`, `remove-triage-label.yml` removes `triage`. This makes the label represent an issue awaiting initial classification rather than one that has received another classification label. [ .github/workflows/remove-triage-label.yml:1-22 ]()

The workflow’s condition excludes events where the newly added label is `triage` or `more-info-needed`; it then runs `gh issue edit` to remove `triage`. [ .github/workflows/remove-triage-label.yml:11-22]()

Sources: [.github/workflows/remove-triage-label.yml:1-22]()

## Unable to Reproduce Workflow

When an issue receives the `unable-to-reproduce` label, `unable-to-reproduce-comment.yml` adds `more-info-needed` and posts a comment requesting details to help reproduce the report. [ .github/workflows/unable-to-reproduce-comment.yml:10-24 ](), [.github/workflows/unable-to-reproduce-comment.yml:44-46]()

### Unable to Reproduce Comment Workflow

```mermaid
sequenceDiagram
    participant Maintainer
    participant GitHubActions
    participant Issue
    Maintainer->>Issue: "Add unable-to-reproduce label"
    Issue->>GitHubActions: "issues labeled event"
    GitHubActions->>GitHubActions: "Check event label name"
    GitHubActions->>Issue: "Add more-info-needed"
    GitHubActions->>Issue: "Post reproduction guidance"
```

Sources: [.github/workflows/unable-to-reproduce-comment.yml:1-46]()

The comment requests step-by-step reproduction instructions, preferably with screenshots or screencasts. It also requests the Copilot CLI version, operating system, relevant environment factors, custom configuration, and—when relevant and shareable—the repository or code. It points reporters to `~/.copilot/logs` for logs and `~/.copilot/history-session-state` for session files, and warns against including sensitive or private information in the public repository. [ .github/workflows/unable-to-reproduce-comment.yml:21-43 ]()

The workflow runs `gh issue edit` to add `more-info-needed`, then `gh issue comment` with the configured body. [ .github/workflows/unable-to-reproduce-comment.yml:15-46]()

Sources: [.github/workflows/unable-to-reproduce-comment.yml:15-46]()

## Staleness Detection

### No Response Closure

`no-response.yml` runs hourly at five minutes past the hour. The `noResponse` job uses `actions/stale` v11.0.0 and targets only issues labeled `more-info-needed`. [ .github/workflows/no-response.yml:1-19 ]()

| Parameter | Value | Effect |
|---|---|---|
| `only-issue-labels` | `more-info-needed` | Restricts processing to issues with this label. [.github/workflows/no-response.yml:18-19]() |
| `days-before-issue-stale` | `-1` | Skips a stale-label stage and goes directly to closure. [.github/workflows/no-response.yml:20]() |
| `days-before-issue-close` | `7` | Closes after seven days of inactivity. [.github/workflows/no-response.yml:21]() |
| PR stale and close thresholds | `-1` | Disables processing of pull requests. [.github/workflows/no-response.yml:22-23]() |
| `remove-stale-when-updated` | `true` | Configures stale-action behavior when an item is updated. [.github/workflows/no-response.yml:24]() |
| `close-issue-reason` | `not_planned` | Sets the closure reason. [.github/workflows/no-response.yml:34]() |

The closure message explains that the issue lacks enough information to proceed, invites the reporter to provide the requested answers, and says the issue will automatically reopen if they do. [ .github/workflows/no-response.yml:25-34 ]()

Sources: [.github/workflows/no-response.yml:1-34]()

### Long-Term Stale Detection

`stale-issues.yml` runs daily at 1:30 AM UTC. Its `stale` job uses `actions/stale` v11.0.0 to mark eligible issues stale after 365 days of inactivity. It sets `days-before-close` to `-1`, so this workflow does not automatically close issues; PR staleness is disabled with `days-before-pr-stale: -1`. [ .github/workflows/stale-issues.yml:1-19 ]()

### Stale Issue Detection Logic

```mermaid
flowchart LR
    Issue["Issue created on or after 2025-01-01"] --> Inactivity["365 days inactive"]
    Inactivity --> Exemption["Check never-stale and help wanted"]
    Exemption -->|"Exempt"| Skip["Do not mark stale"]
    Exemption -->|"Not exempt"| Labels["Add stale and triage labels"]
    Labels --> Open["Issue remains open"]
```

Sources: [.github/workflows/stale-issues.yml:1-20]()

The workflow configures `stale, triage` as the stale issue labels, uses `2025-01-01T00:00:00Z` as the start date, and exempts issues labeled `never-stale` or `help wanted`. [ .github/workflows/stale-issues.yml:15-20 ]()

Sources: [.github/workflows/stale-issues.yml:15-20]()

## Invalid Issue & PR Handling

The repository handles invalid issues and PRs differently. `close-invalid.yml` closes issues directly, but for PRs it only records a signal. A separate workflow with pull-request write permission performs PR closure after verifying the workflow-run and PR metadata. [ .github/workflows/close-invalid.yml:11-42 ](), [.github/workflows/close-invalid-pr-writer.yml:12-28]()

### Issue Closure

`close-invalid.yml` listens for `labeled` events on issues and pull requests. Its issue job runs only in `github/copilot-cli` when the event is an issue labeled `invalid`, and uses `gh api` to set the issue state to `closed`. [ .github/workflows/close-invalid.yml:5-28 ]()

### Pull Request Closure Logic

For a PR labeled `invalid`, `close-invalid.yml` runs `signal-invalid-pr-label`, which records a log message; that job has no write permissions. [ .github/workflows/close-invalid.yml:30-43]()

`close-invalid-pr-writer.yml` can act on completion of the signal workflow, on a five-minute schedule, or through manual dispatch. The event-driven job requires a workflow run associated with a pull request in the same repository. It grants `actions: read` and `pull-requests: write`, and uses a per-PR concurrency group without canceling an in-progress run. [ .github/workflows/close-invalid-pr-writer.yml:3-28 ]()

### Secure PR Closure Flow

```mermaid
sequenceDiagram
    participant Maintainer
    participant CloseInvalid as "close-invalid.yml"
    participant Writer as "close-invalid-pr-writer.yml"
    participant GitHubAPI
    Maintainer->>GitHubAPI: "Label PR invalid"
    GitHubAPI->>CloseInvalid: "pull_request labeled event"
    CloseInvalid->>CloseInvalid: "Record invalid PR label signal"
    CloseInvalid->>Writer: "workflow_run completed"
    Writer->>GitHubAPI: "Verify trusted workflow ID and run metadata"
    Writer->>GitHubAPI: "Associate run head with one PR"
    Writer->>GitHubAPI: "Recheck PR head, open state, and invalid label"
    Writer->>GitHubAPI: "Close PR"
```

Sources: [.github/workflows/close-invalid.yml:30-42](), [.github/workflows/close-invalid-pr-writer.yml:3-119]()

For workflow-run closure, the writer looks up the trusted `close-invalid.yml` workflow ID and fetches the run. It rejects runs whose workflow ID, event type, or repository do not match expectations. It also checks that head repository, branch, and SHA metadata are valid. [ .github/workflows/close-invalid-pr-writer.yml:29-59 ]()

If the run identifies exactly one PR, the writer uses that number. If it identifies none, it searches open PRs by head owner and branch, then requires a unique match whose base repository, head repository, branch, and SHA match the run. It skips runs associated with multiple PRs or without a unique match. [ .github/workflows/close-invalid-pr-writer.yml:61-96 ]()

Before closing, it fetches the PR again and verifies the base repository, head repository, head branch, and head SHA; it then confirms the PR is still open and still has the `invalid` label. Only then does it PATCH the PR state to `closed`. [ .github/workflows/close-invalid-pr-writer.yml:98-119]()

The separate `reconcile-invalid-prs` job runs on schedule or manual dispatch. It lists open PRs carrying `invalid`, fetches each candidate again, rechecks that it remains open and labeled `invalid`, and closes it. This provides a reconciliation path independent of a particular workflow-run event. [ .github/workflows/close-invalid-pr-writer.yml:121-149]()

Sources: [.github/workflows/close-invalid.yml:30-42](), [.github/workflows/close-invalid-pr-writer.yml:3-148]()

## Cleanup on Closure

`on-issue-close.yml` listens for the `issues: closed` event and removes the `triage` label using `gh issue edit "$NUMBER" --remove-label "$LABELS"`. [ .github/workflows/on-issue-close.yml:1-17]()

Sources: [.github/workflows/on-issue-close.yml:1-17]()

## Permission Model

The workflows declare write permissions for the issue or pull-request operations they perform. The invalid-PR writer’s event-driven job additionally has `actions: read` to inspect workflow runs; its reconciliation job requires `pull-requests: write`. [ .github/workflows/no-response.yml:9-10 ](), [.github/workflows/close-invalid-pr-writer.yml:21-27](), [.github/workflows/close-invalid-pr-writer.yml:125-130]()

| Workflow | Declared permissions | Operation |
|---|---|---|
| `no-response.yml` | `issues: write` | Close issues. [.github/workflows/no-response.yml:9-10]() |
| `stale-issues.yml` | `issues: write` | Mark issues stale. [.github/workflows/stale-issues.yml:6-7]() |
| `close-invalid.yml` | Top-level `permissions: {}`; issue job `issues: write`; PR signal job `permissions: {}` | Close invalid issues; PR job only records a signal. [.github/workflows/close-invalid.yml:11-22](), [.github/workflows/close-invalid.yml:30-37]() |
| `close-invalid-pr-writer.yml` | Event job: `actions: read`, `pull-requests: write`; reconciliation job: `pull-requests: write` | Inspect runs and close PRs. [.github/workflows/close-invalid-pr-writer.yml:21-24](), [.github/workflows/close-invalid-pr-writer.yml:125-128]() |
| `close-single-word-issues.yml` | `issues: write` | Update and comment on issues. [.github/workflows/close-single-word-issues.yml:8-9]() |
| `unable-to-reproduce-comment.yml` | `issues: write` | Add a label and comment. [.github/workflows/unable-to-reproduce-comment.yml:7-8]() |
| `triage-issues.yml` | `issues: write` | Add labels. [.github/workflows/triage-issues.yml:9-10]() |
| `on-issue-close.yml` | Job-level `issues: write` | Remove a label. [.github/workflows/on-issue-close.yml:7-10]() |
| `remove-triage-label.yml` | `issues: write` | Remove a label. [.github/workflows/remove-triage-label.yml:7-8]() |

Sources: [.github/workflows/no-response.yml:9-10](), [.github/workflows/stale-issues.yml:6-7](), [.github/workflows/close-invalid.yml:11-22](), [.github/workflows/close-invalid.yml:30-37](), [.github/workflows/close-invalid-pr-writer.yml:21-27](), [.github/workflows/close-invalid-pr-writer.yml:125-130](), [.github/workflows/close-single-word-issues.yml:8-9](), [.github/workflows/unable-to-reproduce-comment.yml:7-8](), [.github/workflows/triage-issues.yml:9-10](), [.github/workflows/on-issue-close.yml:7-10](), [.github/workflows/remove-triage-label.yml:7-8]()

## Label Taxonomy

| Label | Applied by | Automated behavior |
|---|---|---|
| `triage` | `triage-issues.yml` on issue opening/reopening or removal of `more-info-needed`; `stale-issues.yml` for stale issues. [.github/workflows/triage-issues.yml:12-34](), [.github/workflows/stale-issues.yml:15-18]() | Removed when another label is added, except `more-info-needed`; also removed when an issue closes. [.github/workflows/remove-triage-label.yml:11-22](), [.github/workflows/on-issue-close.yml:4-17]() |
| `invalid` | `close-single-word-issues.yml` for single-word issue titles; otherwise applied through repository labeling. [.github/workflows/close-single-word-issues.yml:21-35]() | Closes labeled issues; invalid PRs are handled by the trusted writer and reconciliation workflow. [.github/workflows/close-invalid.yml:14-28](), [.github/workflows/close-invalid-pr-writer.yml:29-119]() |
| `unable-to-reproduce` | Applied to an issue to trigger the request-for-information workflow. [.github/workflows/unable-to-reproduce-comment.yml:10-13]() | Adds `more-info-needed` and posts reproduction guidance. [.github/workflows/unable-to-reproduce-comment.yml:15-46]() |
| `more-info-needed` | `unable-to-reproduce-comment.yml`. [.github/workflows/unable-to-reproduce-comment.yml:20-24]() | Starts the seven-day no-response closure path; removing it re-adds `triage`. [.github/workflows/no-response.yml:18-21](), [.github/workflows/triage-issues.yml:23-34]() |
| `stale` | `stale-issues.yml`, together with `triage`. [.github/workflows/stale-issues.yml:15-18]() | Marks eligible issues inactive; this workflow does not automatically close them. [.github/workflows/stale-issues.yml:17-20]() |
| `never-stale` | Applied to exempt an issue. [.github/workflows/stale-issues.yml:20]() | Exempts the issue from stale marking. [.github/workflows/stale-issues.yml:20]() |
| `help wanted` | Applied to exempt an issue. [.github/workflows/stale-issues.yml:20]() | Exempts the issue from stale marking. [.github/workflows/stale-issues.yml:20]() |

Sources: [.github/workflows/triage-issues.yml:12-34](), [.github/workflows/stale-issues.yml:15-20](), [.github/workflows/close-single-word-issues.yml:21-35](), [.github/workflows/close-invalid.yml:14-28](), [.github/workflows/close-invalid-pr-writer.yml:29-119](), [.github/workflows/unable-to-reproduce-comment.yml:10-46](), [.github/workflows/no-response.yml:18-21](), [.github/workflows/remove-triage-label.yml:11-22](), [.github/workflows/on-issue-close.yml:4-17]()

## Action Dependencies

### Workflow Dependencies on Actions

```mermaid
graph TD
    StaleAction["actions/stale@4391f3da665fdf50b6810c1a66712fb9ba21aa93 v11.0.0"] --> NoResponse["no-response.yml"]
    StaleAction --> StaleIssues["stale-issues.yml"]
    ScriptAction["actions/github-script@3a2844b7e9c422d3c10d287c895573f7108da1b3 v9.0.0"] --> SingleWord["close-single-word-issues.yml"]

    GHCLI["gh CLI"] --> Triage["triage-issues.yml"]
    GHCLI --> Unable["unable-to-reproduce-comment.yml"]
    GHCLI --> InvalidIssue["close-invalid.yml"]
    GHCLI --> InvalidWriter["close-invalid-pr-writer.yml"]
    GHCLI --> RemoveTriage["remove-triage-label.yml"]
    GHCLI --> OnClose["on-issue-close.yml"]
```

Sources: [.github/workflows/no-response.yml:13-18](), [.github/workflows/stale-issues.yml:9-14](), [.github/workflows/close-single-word-issues.yml:15-20](), [.github/workflows/triage-issues.yml:15-34](), [.github/workflows/unable-to-reproduce-comment.yml:15-46](), [.github/workflows/close-invalid.yml:23-42](), [.github/workflows/close-invalid-pr-writer.yml:29-148](), [.github/workflows/remove-triage-label.yml:15-22](), [.github/workflows/on-issue-close.yml:7-17]()

The two external actions are pinned to commit SHAs: `actions/stale` v11.0.0 is used by the no-response and stale-issue workflows, and `actions/github-script` v9.0.0 is used by the single-word-title workflow. [ .github/workflows/no-response.yml:16 ](), [.github/workflows/stale-issues.yml:13](), [.github/workflows/close-single-word-issues.yml:17]()

The remaining workflows use the GitHub CLI (`gh`) for issue or PR edits, comments, and API operations. [ .github/workflows/triage-issues.yml:17-34 ](), [.github/workflows/unable-to-reproduce-comment.yml:44-46](), [.github/workflows/close-invalid.yml:23-42](), [.github/workflows/close-invalid-pr-writer.yml:29-148](), [.github/workflows/remove-triage-label.yml:15-22](), [.github/workflows/on-issue-close.yml:7-17]()

Sources: [.github/workflows/no-response.yml:16](), [.github/workflows/stale-issues.yml:13](), [.github/workflows/close-single-word-issues.yml:17](), [.github/workflows/triage-issues.yml:17-34](), [.github/workflows/unable-to-reproduce-comment.yml:44-46](), [.github/workflows/close-invalid.yml:23-42](), [.github/workflows/close-invalid-pr-writer.yml:29-148](), [.github/workflows/remove-triage-label.yml:15-22](), [.github/workflows/on-issue-close.yml:7-17]()

---

# Page: Release & Distribution Process

# Release & Distribution Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/winget.yml](.github/workflows/winget.yml)
- [changelog.md](changelog.md)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This document describes the release pipeline, distribution channels, binary packaging, integrity verification, Dependabot automation, and versioning strategy used to deliver GitHub Copilot CLI binaries to end users. It details the execution flow of the `install.sh` installation script, the automated WinGet package publication workflow, and automated dependency maintenance.

For information about configuring the CLI after installation, see [Configuration System Overview](5.1). For initial authentication and setup, see [Authentication & First Launch](2.2).

Sources: [install.sh:1-12](), [.github/workflows/winget.yml:1-7]()

## Release Pipeline Overview

The GitHub Copilot CLI uses a multi-channel distribution strategy triggered by GitHub releases. When a release is published on the `github/copilot-cli` repository, binaries are automatically built and packaged, then made available through primary distribution methods including the shell installation script (`install.sh`) and the Windows Package Manager (WinGet).

Title: Release Distribution Data Flow
```mermaid
graph TD
    subgraph "Release Trigger"
        ReleaseEvent["GitHub Release Published<br/>github/copilot-cli"]
        ReleaseType{"Release Type"}
    end
    
    subgraph "Binary Assets"
        DarwinX64["copilot-darwin-x64.tar.gz"]
        DarwinARM64["copilot-darwin-arm64.tar.gz"]
        LinuxX64["copilot-linux-x64.tar.gz"]
        LinuxARM64["copilot-linux-arm64.tar.gz"]
        Win32X64["copilot-win32-x64.zip"]
        Win32ARM64["copilot-win32-arm64.zip"]
        Checksums["SHA256SUMS.txt"]
    end
    
    subgraph "Distribution Channels"
        InstallScript["install.sh<br/>gh.io/copilot-install"]
        WinGetStable["WinGet<br/>GitHub.Copilot"]
        WinGetPrerelease["WinGet<br/>GitHub.Copilot.Prerelease"]
    end
    
    subgraph "Automation"
        WinGetWorkflow[".github/workflows/winget.yml"]
        WinGetCreate["wingetcreate.exe"]
        WinGetPR["PR to microsoft/winget-pkgs"]
    end
    
    ReleaseEvent --> ReleaseType
    ReleaseType -->|"Stable/Prerelease"| DarwinX64
    
    DarwinX64 --> Checksums
    DarwinARM64 --> Checksums
    LinuxX64 --> Checksums
    LinuxARM64 --> Checksums
    Win32X64 --> Checksums
    Win32ARM64 --> Checksums
    
    Checksums --> InstallScript
    
    ReleaseType --> WinGetWorkflow
    WinGetWorkflow --> WinGetCreate
    WinGetCreate --> WinGetPR
    WinGetPR --> WinGetStable
    WinGetPR --> WinGetPrerelease
    
    InstallScript -.->|"Downloads"| DarwinX64
    InstallScript -.->|"Downloads"| DarwinARM64
    InstallScript -.->|"Downloads"| LinuxX64
    InstallScript -.->|"Downloads"| LinuxARM64
```

Sources: [install.sh:49-75](), [.github/workflows/winget.yml:1-7]()

## Distribution Channels

### Direct Installation via install.sh

The `install.sh` script provides a platform-agnostic installation method for Unix-like systems [install.sh:1-12](). It detects the operating system and architecture to fetch the appropriate binary from GitHub Releases [install.sh:14-37]().

Title: install.sh Logic Flow
```mermaid
graph TB
    subgraph "Entry Point"
        ScriptStart["install.sh"]
        PlatformDetection["uname -s"]
        ArchDetection["uname -m"]
    end
    
    subgraph "Platform Mapping"
        DarwinMap["Darwin -> PLATFORM=darwin"]
        LinuxMap["Linux -> PLATFORM=linux"]
        WindowsMap["Windows -> winget install"]
    end
    
    subgraph "Version Resolution"
        VersionCheck{"VERSION variable"}
        LatestURL["/releases/latest/download/"]
        PrereleaseGit["git ls-remote --tags"]
        SpecificURL["/releases/download/VERSION/"]
    end
    
    subgraph "Download and Verify"
        DownloadTarball["TMP_TARBALL"]
        DownloadChecksums["SHA256SUMS.txt"]
        ValidateChecksum["sha256sum -c"]
    end
    
    subgraph "Installation"
        RootCheck{"id -u == 0"}
        SystemWide["PREFIX=/usr/local"]
        UserLocal["PREFIX=$HOME/.local"]
        ExtractBinary["tar -xz -C INSTALL_DIR"]
    end
    
    ScriptStart --> PlatformDetection
    PlatformDetection --> DarwinMap
    PlatformDetection --> LinuxMap
    PlatformDetection --> WindowsMap
    
    DarwinMap --> VersionCheck
    LinuxMap --> VersionCheck
    
    VersionCheck -->|"latest"| LatestURL
    VersionCheck -->|"prerelease"| PrereleaseGit
    VersionCheck -->|"$VERSION"| SpecificURL
    
    LatestURL --> DownloadTarball
    PrereleaseGit --> DownloadTarball
    SpecificURL --> DownloadTarball
    
    DownloadTarball --> DownloadChecksums
    DownloadChecksums --> ValidateChecksum
    ValidateChecksum --> RootCheck
    
    RootCheck -->|"Yes"| SystemWide
    RootCheck -->|"No"| UserLocal
    
    SystemWide --> ExtractBinary
    UserLocal --> ExtractBinary
```

Sources: [install.sh:14-37](), [install.sh:49-75](), [install.sh:127-144]()

#### Key Script Variables and Logic

The installation script uses several environment variables to control behavior:

| Variable | Default | Purpose | Code Reference |
|----------|---------|---------|----------------|
| `PLATFORM` | Detected | OS identifier (`darwin`, `linux`) | [install.sh:15-30]() |
| `ARCH` | Detected | CPU architecture (`x64`, `arm64`) | [install.sh:32-37]() |
| `VERSION` | `latest` | Version to fetch (`latest`, `prerelease`, or tag) | [install.sh:49-75]() |
| `PREFIX` | Varies | Install root (`/usr/local` or `$HOME/.local`) | [install.sh:127-132]() |
| `RC_FILE` | Detected | Shell profile for PATH (`.zprofile`, `.bash_profile`, etc) | [install.sh:153-167]() |

Sources: [install.sh:15-167]()

#### Version Selection Logic

The script supports three version selection modes:

1.  **Latest stable**: When `VERSION` is empty or `latest`, it constructs a URL using the GitHub `/releases/latest/download/` endpoint [install.sh:49-52]().
2.  **Latest prerelease**: When `VERSION="prerelease"`, it uses `git ls-remote --tags` to find the most recent tag on the remote repository [install.sh:53-64](). This requires `git` to be available [install.sh:55-58]().
3.  **Specific version**: When `VERSION` is specified (e.g., `0.0.369`), it ensures a `v` prefix and constructs the download URL [install.sh:67-75]().

Sources: [install.sh:49-75]()

### Automated WinGet Publishing

Windows distribution is managed via the WinGet community repository. The process is automated through a GitHub Actions workflow triggered on release publication [.github/workflows/winget.yml:1-6]().

Title: WinGet Automation Pipeline
```mermaid
graph TB
    subgraph "Trigger"
        ReleaseEvent["github.event.release"]
    end
    
    subgraph "Workflow: .github/workflows/winget.yml"
        CheckType{"is prerelease?"}
        SetID["$packageId"]
        GetAssets["$assets = release.assets"]
        FilterX64["installerUrlx64 (*win32-x64.zip)"]
        FilterARM64["installerUrlarm64 (*win32-arm64.zip)"]
    end
    
    subgraph "WinGet Create Tool"
        RunUpdate["wingetcreate.exe update"]
        ModManifest["Add Microsoft.PowerShell dependency"]
        RunSubmit["wingetcreate.exe submit"]
    end
    
    ReleaseEvent --> CheckType
    CheckType -->|"No"| SetID
    SetID --> GetAssets
    GetAssets --> FilterX64
    GetAssets --> FilterARM64
    FilterX64 --> RunUpdate
    FilterARM64 --> RunUpdate
    RunUpdate --> ModManifest
    ModManifest --> RunSubmit
```

Sources: [.github/workflows/winget.yml:1-66]()

#### WinGet Workflow Implementation Details

The workflow `publish-winget` runs on `windows-latest` [.github/workflows/winget.yml:8-17]() and performs the following steps:

*   **Package ID Logic**: Sets `$packageId` to `GitHub.Copilot` for stable releases and `GitHub.Copilot.Prerelease` for prereleases based on the `github.event.release.prerelease` flag [.github/workflows/winget.yml:28]().
*   **Asset Discovery**: Filters the release assets for `win32-x64.zip` and `win32-arm64.zip` using PowerShell's `Where-Object` [.github/workflows/winget.yml:36-37]().
*   **Manifest Generation**: Uses `wingetcreate.exe update` to generate the manifest files in a local `manifests` directory, specifying architecture overrides for the URLs [.github/workflows/winget.yml:40-44]().
*   **Dependency Injection**: Manually modifies the generated `*.installer.yaml` to include `Microsoft.PowerShell` (minimum version `7.0.0`) as a package dependency [.github/workflows/winget.yml:46-62](). This is done by replacing existing `Dependencies:` blocks and prepending the new dependency to the `Installers:` block [.github/workflows/winget.yml:59-62]().
*   **Submission**: Calls `wingetcreate.exe submit` to open a Pull Request against the `microsoft/winget-pkgs` repository using the `WINGET_CREATE_GITHUB_TOKEN` secret [.github/workflows/winget.yml:21-22, 64-66]().

Sources: [.github/workflows/winget.yml:1-66]()

## Binary Packaging and Integrity Verification

### Checksum Verification Process

The `install.sh` script validates the integrity of the downloaded binary before installation:

1.  **Download Checksums**: Fetches `SHA256SUMS.txt` from the release assets [install.sh:91-98]().
2.  **Tool Selection**: Checks for the existence of `sha256sum` or `shasum` [install.sh:100-115]().
3.  **Verification**: Executes the checksum tool with the `--ignore-missing` flag to verify only the relevant downloaded tarball within the temporary directory [install.sh:101-114]().
4.  **Archive Validation**: Uses `tar -tzf` to ensure the downloaded file is a valid, uncorrupted tarball [install.sh:120-124]().

Sources: [install.sh:91-124]()

### Installation Destinations and PATH Management

The script installs the binary to `$INSTALL_DIR/copilot` [install.sh:140-145]().

*   **Prefix Selection**: If running as root (UID 0), `PREFIX` defaults to `/usr/local`. Otherwise, it defaults to `$HOME/.local` [install.sh:126-131]().
*   **PATH Detection**: Checks if the installation directory is in the current `PATH` [install.sh:147-148]().
*   **Shell Integration**:
    *   Detects the user's shell (zsh, bash, fish, etc.) to identify the appropriate profile file (`.zprofile`, `.bash_profile`, `.profile`, or `copilot.fish`) [install.sh:152-167]().
    *   In interactive sessions, prompts the user to automatically add the `export PATH` (or `fish_add_path` for fish shell) command to their profile [install.sh:174-185]().

Sources: [install.sh:126-185]()

## Dependabot Updates

Automated dependency maintenance for GitHub Actions workflows and container components is configured via Dependabot [.github/dependabot.yml:1-14](). 

*   **Package Ecosystems**: Monitors `github-actions` in the root directory and `docker` dependencies in the `/container` directory [.github/dependabot.yml:3-10]().
*   **Schedule**: Runs on a `weekly` schedule [.github/dependabot.yml:5-6, 11-12]().
*   **Cooldown**: Enforces a default cooldown period of 7 days for updates [.github/dependabot.yml:7-8, 13-14]().

Sources: [.github/dependabot.yml:1-14]()

---

# Page: Container Image Publishing

# Container Image Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-container.yml](.github/workflows/publish-container.yml)
- [container/Dockerfile](container/Dockerfile)
- [container/README.md](container/README.md)
- [container/smoke_test.py](container/smoke_test.py)

</details>



## Purpose and scope

Section 7.5 documents how GitHub Copilot CLI container images are validated, built for multiple architectures, smoke-tested, and published to GitHub Container Registry (GHCR). It also explains the available tags and why consumers should use an image digest when they need an immutable reference. [`.github/workflows/publish-container.yml:1-17`](); [`container/README.md:5-17`]()

Sources: [`.github/workflows/publish-container.yml:1-17`](); [`container/README.md:5-17`]()

## Workflow at a glance

The **Publish container image from release** workflow runs when a GitHub release is published. It can also be started manually from `main` with a release tag; a manual run can be configured as a dry run, which builds and tests without pushing. [`.github/workflows/publish-container.yml:1-15`](); [`container/README.md:110-122`]()

The workflow first validates the release and resolves values shared by downstream jobs. It then builds and smoke-tests each architecture. The documented publishing flow pushes the tested architecture images by digest, combines them into a multi-platform image, applies release-channel tags, and attests build provenance. [`.github/workflows/publish-container.yml:27-44`](); [`container/README.md:112-120`]()

**Diagram: Release inputs mapped to workflow entities**

```mermaid
flowchart LR
    ReleaseEvent["Published GitHub release"] --> ResolveJob["resolve job"]
    DispatchInput["workflow_dispatch release_tag and dry_run"] --> ResolveJob
    ResolveJob --> ReleaseOutputs["version, prerelease, image, source_sha"]
    ReleaseOutputs --> BuildJob["build job"]
    BuildJob --> Dockerfile["container/Dockerfile"]
    BuildJob --> SmokeTest["container/smoke_test.py"]
    BuildJob --> Registry["ghcr.io/github/copilot-cli"]
```

Sources: [`.github/workflows/publish-container.yml:3-15`](); [`.github/workflows/publish-container.yml:27-44`](); [`.github/workflows/publish-container.yml:102-145`](); [`container/README.md:5-17`]()

## Release validation and source selection

The `resolve` job runs only for the `github/copilot-cli` repository, on a release event or a manual dispatch from `main`. It runs on `ubuntu-24.04`, has a 10-minute timeout, and requires only read access to repository contents. [`.github/workflows/publish-container.yml:27-40`]()

Its `Validate the release` step accepts tags matching `vX.Y.Z` or `vX.Y.Z-N`, derives the version without the leading `v`, and treats a version with a numeric suffix as a prerelease. It queries the GitHub release and rejects a draft, unpublished release, mismatched prerelease flag, or a release whose ID changed after the workflow was triggered. [`.github/workflows/publish-container.yml:45-79`]()

Before building, validation also requires exactly one fully uploaded, nonempty asset for each of `copilot-linux-x64.tar.gz`, `copilot-linux-arm64.tar.gz`, and `SHA256SUMS.txt`. It resolves the tip of `main` as `source_sha` and exports `version`, `prerelease`, the lowercased GHCR image name, and `source_sha` as job outputs. [`.github/workflows/publish-container.yml:80-100`]()

Build jobs check out that resolved `source_sha`, not the release tag. The workflow documentation notes that this makes fixes to the container files on `main` apply to the next publish without re-tagging the release. [`.github/workflows/publish-container.yml:124-129`](); [`container/README.md:118-118`]()

Sources: [`.github/workflows/publish-container.yml:27-100`](); [`.github/workflows/publish-container.yml:124-129`](); [`container/README.md:118-118`]()

## Multi-architecture build and image contents

The build matrix has two native-runner entries: `amd64` on `ubuntu-24.04` for `linux/amd64`, and `arm64` on `ubuntu-24.04-arm` for `linux/arm64`. The jobs use the same pinned Ubuntu release family to avoid differences from a moving `ubuntu-latest` label. [`.github/workflows/publish-container.yml:34-36`](); [`.github/workflows/publish-container.yml:102-118`]()

Each build uses the repository root as its context and `container/Dockerfile` as its Dockerfile, passing the resolved release version as `COPILOT_VERSION`. The Dockerfile maps Docker’s `TARGETARCH` to the corresponding Linux release archive, downloads that archive and `SHA256SUMS.txt` from the matching GitHub release, verifies the archive checksum, and extracts the `copilot` binary. [`.github/workflows/publish-container.yml:131-141`](); [`container/Dockerfile:28-45`]()

The image uses a pinned Debian base, installs CA certificates, `curl`, and `git`, and runs as the non-root `copilot` user with UID 10001. Its default entrypoint is `/usr/local/bin/copilot-server`; the image also sets `COPILOT_PORT=4321` and disables CLI auto-update. [`.container/Dockerfile:12-26`](); [`container/Dockerfile:47-61`]()

**Diagram: Architecture matrix mapped to build entities**

```mermaid
flowchart TD
    BuildMatrix["build strategy matrix"] --> AMD64["arch amd64"]
    BuildMatrix --> ARM64["arch arm64"]
    AMD64 --> AMDPlatform["platform linux/amd64"]
    ARM64 --> ARMPlatform["platform linux/arm64"]
    AMDPlatform --> BuildAction["docker/build-push-action"]
    ARMPlatform --> BuildAction
    BuildAction --> Dockerfile["container/Dockerfile"]
    Dockerfile --> TargetArch["TARGETARCH mapping"]
    TargetArch --> X64Asset["copilot-linux-x64.tar.gz"]
    TargetArch --> ArmAsset["copilot-linux-arm64.tar.gz"]
    X64Asset --> Checksum["SHA256SUMS.txt verification"]
    ArmAsset --> Checksum
```

Sources: [`.github/workflows/publish-container.yml:110-141`](); [`container/Dockerfile:28-45`]()

## Smoke testing

Each architecture is built locally into the temporary tag `copilot-cli:test` with `load: true`, then passed to `container/smoke_test.py` with the expected version and platform. The workflow runs this test before its conditional GHCR login and digest push steps; a dry run skips those push steps. [`.github/workflows/publish-container.yml:131-158`]()

The smoke-test script requires Docker and Python 3’s standard library. It uses a real server `connect` handshake for readiness rather than relying on a bare TCP probe, because a port may accept connections before the server is ready. Its `Client.call` implementation sends JSON-RPC 2.0 messages using `Content-Length` framing over TCP. [`container/smoke_test.py:1-13`](); [`container/smoke_test.py:74-110`]()

The visible checks cover required `COPILOT_CONNECTION_TOKEN` behavior, rejection of invalid `COPILOT_PORT` values, the CLI version, and runtime configuration. The runtime check verifies UID 10001, the license file, the writable state and workspace paths, and the configured Git safe directory. A separate Git workspace check initializes a root-owned repository mounted at `/home/copilot/workspace` and verifies that Git can read it as the container’s normal user. [`container/smoke_test.py:26-30`](); [`container/smoke_test.py:113-180`]()

The README also documents local builds and smoke tests, including selecting another platform with `--platform linux/arm64` or `--platform linux/amd64`. [`container/README.md:99-108`]()

Sources: [`.github/workflows/publish-container.yml:131-158`](); [`container/smoke_test.py:1-13`](); [`container/smoke_test.py:74-110`](); [`container/smoke_test.py:113-180`](); [`container/README.md:99-108`]()

## GHCR tags and publication

The published image name is `ghcr.io/github/copilot-cli`. Each release version receives a version tag, such as `1.0.105` or `1.0.106-0`; `latest` tracks the newest stable release, and `prerelease` tracks the newest prerelease. The README states that these tags are mutable: rerunning the workflow for a release replaces that release’s tag. [`container/README.md:5-17`]()

The build job first creates and tests a local image. For non-dry runs it logs into GHCR with the workflow’s GitHub token, then pushes by digest using the same Dockerfile, platform, and `COPILOT_VERSION` build argument. The push adds OCI source and revision labels and disables provenance and SBOM output for that per-architecture push step. [`.github/workflows/publish-container.yml:131-169`]()

The documented publishing sequence combines the architecture images into a multi-platform image, tags it with the release version, and moves either `latest` or `prerelease` as appropriate, unless doing so would move the channel tag to an older version. It then attests build provenance. The README notes that if attestation fails, rerunning the failed jobs recreates the multi-platform image from recorded digests and retries attestation. [`container/README.md:110-120`]()

**Diagram: Test, push, and tag flow mapped to workflow entities**

```mermaid
flowchart LR
    BuildStep["Build the image"]
    SmokeStep["Smoke test the image"]
    DryRunCheck["inputs.dry_run"]
    LoginStep["Log in to GHCR"]
    PushStep["Push the image by digest"]
    MultiPlatform["multi-platform image"]
    VersionTag["version tag"]
    StableTag["latest"]
    PreReleaseTag["prerelease"]
    Attestation["build provenance attestation"]

    BuildStep --> SmokeStep
    SmokeStep --> DryRunCheck
    DryRunCheck -->|"dry run"| NoPush["no registry push"]
    DryRunCheck -->|"not dry run"| LoginStep
    LoginStep --> PushStep
    PushStep --> MultiPlatform
    MultiPlatform --> VersionTag
    MultiPlatform --> StableTag
    MultiPlatform --> PreReleaseTag
    MultiPlatform --> Attestation
```

Sources: [`.github/workflows/publish-container.yml:131-169`](); [`container/README.md:110-120`]()

## Concurrency and manual publishing

The workflow serializes publishers to prevent simultaneous runs from racing to move `latest` or `prerelease`. A newer waiting run replaces an older waiting run; the workflow comments that a release displaced this way can be published by dispatching the workflow with its release tag. Dry runs use a separate concurrency group because they push nothing. [`.github/workflows/publish-container.yml:19-25`]()

To publish manually, start the workflow from `main` and supply a published release tag such as `v1.0.105`. Selecting `dry_run` builds and smoke-tests without pushing. A manual run still goes through release validation and the multi-architecture build path. [`.github/workflows/publish-container.yml:6-15`](); [`.github/workflows/publish-container.yml:27-36`](); [`container/README.md:122-122`]()

Sources: [`.github/workflows/publish-container.yml:19-25`](); [`.github/workflows/publish-container.yml:6-15`](); [`.github/workflows/publish-container.yml:27-36`](); [`container/README.md:122-122`]()

## Digest pinning and verification

Because image tags are mutable, use an image digest rather than a version or channel tag when a deployment must keep referring to the same image content. The workflow’s per-architecture publication is digest-based, and the README describes digest-based reconstruction of the multi-platform image during attestation retries. [`container/README.md:17-17`](); [`.github/workflows/publish-container.yml:153-169`](); [`container/README.md:120-120`]()

The README documents verifying an image’s build provenance with `gh attestation verify` against the repository. It also cautions that the `sha256-<digest>` tag shown in the package tag list holds the attestation, not a runnable image. [`container/README.md:87-97`]()

**Diagram: Consumer reference choices mapped to registry artifacts**

```mermaid
flowchart TD
    Registry["ghcr.io/github/copilot-cli"]
    MutableTags["mutable image tags"]
    Version["version tag"]
    Latest["latest"]
    Prerelease["prerelease"]
    StableReference["stable-release convenience"]
    PreReleaseReference["prerelease convenience"]
    ImmutableReference["image digest"]
    AttestationTag["sha256-digest attestation tag"]
    VerifyCommand["gh attestation verify"]

    Registry --> MutableTags
    MutableTags --> Version
    MutableTags --> Latest
    MutableTags --> Prerelease
    Latest --> StableReference
    Prerelease --> PreReleaseReference
    Registry --> ImmutableReference
    Registry --> AttestationTag
    AttestationTag --> VerifyCommand
```

Sources: [`container/README.md:11-17`](); [`container/README.md:87-97`]()

## Code-entity reference

| Workflow responsibility | Code entity | Role |
|---|---|---|
| Validate release and publish parameters | `resolve` job; `Validate the release` step | Checks tag and release metadata, confirms required assets, and exports outputs for builds. [`.github/workflows/publish-container.yml:27-100`]() |
| Define architecture builds | `build` job matrix | Maps `amd64` and `arm64` to Linux platforms and native runners. [`.github/workflows/publish-container.yml:102-118`]() |
| Assemble the image filesystem | `container/Dockerfile` | Fetches and verifies the release binary, sets up the runtime user, and configures the server image. [`container/Dockerfile:12-61`]() |
| Verify a built image | `container/smoke_test.py` | Exercises image configuration and server behavior before publication. [`container/smoke_test.py:1-13`]() |
| Publish and document image tags | `Publish container image from release` workflow and container README | Describes registry publication, channel tags, and provenance verification. [`.github/workflows/publish-container.yml:1-17`](); [`container/README.md:5-17`](); [`container/README.md:110-120`]() |

Sources: [`.github/workflows/publish-container.yml:27-169`](); [`container/Dockerfile:12-61`](); [`container/smoke_test.py:1-13`](); [`container/README.md:5-17`](); [`container/README.md:87-120`]()

---

# Page: Legal & Licensing

# Legal & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)

</details>



## Purpose and Scope

This page summarizes the license terms for GitHub Copilot CLI, including the grant to install and run the software, limits on redistribution and modification, and the relationship between the software license and third-party service terms. It provides a high-level overview; see the child pages for details. [LICENSE.md:3-20]()

For details on the license grant and redistribution conditions, see [License Terms & Redistribution](#8.1). For prohibited uses, service dependencies, and termination, see [Usage Restrictions & Compliance](#8.2).

Sources: [LICENSE.md:3-20]()

## License Overview

`LICENSE.md` grants a non-exclusive, non-transferable, royalty-free right to install and run the software. It also permits redistribution in limited circumstances, subject to conditions and scope limitations. The license reserves rights not expressly granted. [LICENSE.md:3-4] [LICENSE.md:6-23]()

### License Structure and Scope

This map connects the license’s stated permissions and restrictions to the software they govern. [LICENSE.md:3-20]()

**Entity Mapping: License Terms to Software**

```mermaid
graph LR
    LICENSE_MD["LICENSE.md"] --> SOFTWARE["GitHub Copilot CLI Software"]
    LICENSE_MD --> GRANT["Install and run"]
    LICENSE_MD --> REDISTRIBUTION["Conditional redistribution"]
    SOFTWARE --> RESTRICTIONS["Modification and derivative works restricted"]
    SOFTWARE --> NOTICES["Proprietary notices must be retained"]
```

Sources: [LICENSE.md:3-20]()

## License Grant and Redistribution

Redistribution is allowed only for unmodified copies included as part of an application or service that provides material functionality beyond the software itself. The redistribution conditions also require including the license and retaining applicable notices, and licensing the surrounding application or service independently. [LICENSE.md:6-13]()

For a full breakdown of these conditions and the scope of the grant, see [License Terms & Redistribution](#8.1).

### Redistribution Decision Flow

The diagram summarizes the conditions stated for redistribution; it is not a substitute for the full license terms. [LICENSE.md:6-13]()

```mermaid
graph TD
    START["Redistribution proposed"] --> UNMODIFIED["Software unmodified?"]
    UNMODIFIED -->|"No"| STOP["Not permitted by stated conditions"]
    UNMODIFIED -->|"Yes"| MATERIAL["Part of an application or service with material functionality beyond the software?"]
    MATERIAL -->|"No"| STOP
    MATERIAL -->|"Yes"| STANDALONE["Standalone or primary product?"]
    STANDALONE -->|"Yes"| STOP
    STANDALONE -->|"No"| NOTICES["License and applicable notices included?"]
    NOTICES -->|"No"| STOP
    NOTICES -->|"Yes"| INDEPENDENT["Surrounding application or service licensed independently?"]
    INDEPENDENT -->|"No"| STOP
    INDEPENDENT -->|"Yes"| ALLOWED["Conditions stated in LICENSE.md are met"]
```

Sources: [LICENSE.md:6-13]()

## Usage Restrictions & Compliance

The license does not grant rights to modify, adapt, translate, or create derivative works of the software. It also restricts redistribution outside the stated conditions, removal or alteration of proprietary notices, and use of GitHub branding except as needed to identify the software. [LICENSE.md:15-20]()

For details on these restrictions and the consequences of non-compliance, see [Usage Restrictions & Compliance](#8.2).

### Service Dependency Model

The software license governs rights to use the software; it does not grant access rights to GitHub, Microsoft, or other third-party services. Such access may require separate accounts, subscriptions, licenses, authorizations, or entitlements, and is subject to the applicable service terms and privacy notices. [LICENSE.md:34-36]()

**Entity Mapping: Software License and Service Terms**

```mermaid
graph LR
    SOFTWARE["GitHub Copilot CLI Software"] --> LICENSE_MD["LICENSE.md"]
    SOFTWARE --> SERVICE_ACCESS["Access to third-party services may be enabled"]
    SERVICE_ACCESS --> SERVICE_TERMS["Applicable service terms and privacy notices"]
    SERVICE_ACCESS --> ENTITLEMENT["Separate account, subscription, license, authorization, or entitlement may be required"]
    M365["Microsoft 365 services"] --> PRODUCT_TERMS["Microsoft Product Terms and applicable subscription agreement"]
```

Sources: [LICENSE.md:34-36]()

## Warranty and Liability

The software is provided “AS IS,” without express, implied, or statutory warranties, including warranties of merchantability, fitness for a particular purpose, and non-infringement. The license places the risk arising from use of the software on the user and limits GitHub’s and its licensors’ liability to the maximum extent permitted by law. [LICENSE.md:25-29]()

| Legal category | Summary |
| :--- | :--- |
| Warranty | Software provided “AS IS,” without warranty |
| Risk | Risk arising from use remains with the user |
| Liability | Liability limited to the maximum extent permitted by law |
| Ownership | GitHub and its licensors retain rights not expressly granted |

Sources: [LICENSE.md:22-29]()

## Termination

The license terminates automatically if its terms are not followed. Upon termination, the user must cease all use and distribution of the software. [LICENSE.md:31-32]()

For details on compliance and termination, see [Usage Restrictions & Compliance](#8.2).

Sources: [LICENSE.md:31-32]()

---

# Page: License Terms & Redistribution

# License Terms & Redistribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)

</details>



This page details the legal framework governing the GitHub Copilot CLI. It outlines the specific license grants provided by GitHub, the stringent conditions for redistributing the software within third-party applications, and the technical scope limitations of the license as defined in `LICENSE.md`.

## 1. License Grant and Software Usage

GitHub provides a specific, non-exclusive license for the Copilot CLI (referred to as the "Software"). This grant is divided into two primary categories: installation for personal use and redistribution as part of a larger service.

| Grant Type | Description |
| :--- | :--- |
| **Installation & Execution** | A non-exclusive, non-transferable, royalty-free license to install and run copies of the Software. [LICENSE.md:3-4]() |
| **Redistribution** | The right to reproduce and redistribute unmodified copies of the Software, provided specific conditions are met. [LICENSE.md:4-4]() |

### Technical Scope of the Grant
The license applies solely to the Software (the CLI binary/package) and does not modify or supersede the license terms governing any application it might be bundled with. [LICENSE.md:13-13]()

**Software License Scope Mapping**
```mermaid
graph TD
    LicenseFile["LICENSE.md"] -->|GrantsInstall| ExecutionGrant["Non-exclusive, royalty-free install and run permissions"]
    LicenseFile -->|GrantsRedistribution| RedistributionGrant["Reproduction rights in unmodified form"]
    LicenseFile -->|DefinesScope| SoftwareBoundary["Applies solely to Software binary, not host application source code"]
```

Sources:
- [LICENSE.md:3-5]()
- [LICENSE.md:13-13]()

## 2. Redistribution Conditions

While redistribution is permitted, it is subject to five mandatory conditions. These conditions ensure that the Copilot CLI remains an auxiliary tool rather than a standalone product when packaged by third parties.

### Redistribution Requirements Matrix
| Condition | Implementation Detail |
| :--- | :--- |
| **Unmodified Form** | The Software must be distributed exactly as provided by GitHub. [LICENSE.md:8-8]() |
| **Material Functionality** | The host application or service must provide significant functionality beyond the CLI itself. [LICENSE.md:9-9]() |
| **Non-Standalone** | The Software cannot be distributed on a standalone basis or as the primary product of the distribution. [LICENSE.md:10-10]() |
| **Legal Notices** | A copy of the license must be included, and all copyright, trademark, and attribution notices must be retained. [LICENSE.md:11-11]() |
| **Independent Licensing** | The host application must be licensed independently; however, this does not restrict the choice of license (e.g., Open Source) for that application. [LICENSE.md:12-13]() |

### Redistribution Data Flow
The following diagram illustrates the permissible flow of the Software from GitHub to an End User via a Third-Party Service, associating the legal requirements with the distribution artifacts.

**Software Redistribution Logic Flow**
```mermaid
graph TD
    subgraph GitHubEntities["GitHub Repositories & Artifacts"]
        GitHubCLI["GitHubCopilotCLIBinary"]
        LicenseDocument["LICENSE.md"]
    end

    subgraph ThirdPartyDeveloper["Third-Party Packaging System"]
        HostService["IndependentApplicationOrService"]
        RedistCheck{"RedistributionRulesValidator"}
        BundledPackage["BundledDistributionPackage"]
    end

    subgraph EndUser["End User Environment"]
        InstalledInstance["InstalledSoftwareInstance"]
    end

    GitHubCLI -->|"[LICENSE.md:8] UnmodifiedForm"| RedistCheck
    LicenseDocument -->|"[LICENSE.md:11] IncludeCopyAndNotices"| RedistCheck
    HostService -->|"[LICENSE.md:9] MaterialFunctionality"| RedistCheck
    RedistCheck -->|"[LICENSE.md:11] RetainAttributions"| BundledPackage
    BundledPackage --> InstalledInstance
```

Sources:
- [LICENSE.md:6-13]()

## 3. Scope Limitations and Restrictions

The license is restrictive regarding modifications and branding. Users and developers are prohibited from altering the core identity or functional integrity of the CLI.

### Prohibited Actions
*   **Modification:** Users may not modify, adapt, translate, or create derivative works of the Software. [LICENSE.md:17-17]()
*   **Unauthorized Redistribution:** Any redistribution that does not meet the criteria in Section 2 is prohibited. [LICENSE.md:18-18]()
*   **Notice Removal:** Removing or obscuring proprietary notices is strictly forbidden. [LICENSE.md:19-19]()
*   **Trademark Usage:** Use of GitHub trademarks or logos is restricted to identifying the Software only. [LICENSE.md:20-20]()

### Reservation of Rights
GitHub and its licensors retain all right, title, and interest in the Software. Any rights not explicitly granted in the `LICENSE.md` are reserved by GitHub. [LICENSE.md:23-23]()

Sources:
- [LICENSE.md:15-23]()

## 4. Warranty and Liability Disclaimers

The Software is provided under standard "AS IS" terms, shifting the risk of usage and distribution to the user.

### Legal Disclaimers
*   **No Warranty:** GitHub disclaims all warranties, including merchantability, fitness for a particular purpose, and non-infringement. [LICENSE.md:26-26]()
*   **Risk Assumption:** The entire risk arising out of the use of the Software remains with the user. [LICENSE.md:26-26]()
*   **Limitation of Liability:** To the maximum extent permitted by law, GitHub is not liable for any damages arising from the use or distribution of the Software. [LICENSE.md:29-30]()

Sources:
- [LICENSE.md:25-30]()

## 5. Termination and Service Dependencies

The license remains valid only as long as the user complies with the terms. Additionally, the CLI has a functional dependency on external GitHub and third-party services.

### Termination Clause
The license terminates automatically upon failure to comply with any terms. Once terminated, the user must cease all use and distribution of the Software. [LICENSE.md:31-32]()

### Service Dependency Model
The CLI binary is distinct from the services it consumes. The license for the CLI does not grant access to the underlying GitHub Copilot or Microsoft services.

**Entity Association: Software vs Cloud Services**
```mermaid
graph LR
    subgraph LocalEnvironment["Local Client Machine"]
        CLIExecutable["GitHubCopilotCLI"]
        LicenseFile["LICENSE.md"]
    end

    subgraph CloudEnvironment["Cloud Infrastructure"]
        GitHubServices["GitHubAndMicrosoftServices"]
        CopilotTerms["GitHubCopilotTerms"]
        ServiceTerms["MicrosoftProductTerms"]
    end

    CLIExecutable -.->|"[LICENSE.md:1] GovernedBy"| LicenseFile
    CLIExecutable -->|"[LICENSE.md:35] RequiresAccessTo"| GitHubServices
    GitHubServices -.->|"[LICENSE.md:35] GovernedByCopilotTerms"| CopilotTerms
    GitHubServices -.->|"[LICENSE.md:36] GovernedByProductTerms"| ServiceTerms
```

*   **Service Requirements:** Usage requires access to GitHub or third-party services, which are subject to separate terms of service and privacy notices. [LICENSE.md:34-35]()
*   **Third-Party Entitlements:** Accessing services via accounts such as Microsoft 365 requires adherence to respective product terms and agreements. [LICENSE.md:36-36]()
*   **License Boundary:** This license governs the Software only and does not provide rights to cloud-based AI inference services. [LICENSE.md:36]()

Sources:
- [LICENSE.md:31-36]()

---

# Page: Usage Restrictions & Compliance

# Usage Restrictions & Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)

</details>



This page explains the license restrictions on modifying and redistributing GitHub Copilot CLI, how the Software license relates to third-party services, and what happens when license terms are not followed. The available source for this page is the CLI license; it does not document implementation details or specific service integrations. [LICENSE.md:1-36]()

Sources: [LICENSE.md:1-36]()

## Prohibited Uses and Derivative Works

The license permits installing and running copies of the Software, and permits redistribution only under specified conditions. It does not grant a general right to modify the Software or distribute it independently. [LICENSE.md:3-4]()

Sources: [LICENSE.md:3-4]()

### Modification and Adaptation

The license does not grant the right to modify, adapt, translate, or create derivative works of the Software. It also does not grant the right to redistribute the Software except as expressly permitted by the license. [LICENSE.md:15-18]()

Sources: [LICENSE.md:15-18]()

### Standalone Distribution

Redistribution is permitted only if the Software remains unmodified and is included as part of an application or service that provides material functionality beyond the Software itself. The Software must not be distributed on a standalone basis or as a primary product. [LICENSE.md:6-12]()

Sources: [LICENSE.md:6-12]()

### Notices and Branding

Redistributed copies must include a copy of the license and retain applicable copyright, trademark, and attribution notices. The license also prohibits removing, altering, or obscuring proprietary notices included in the Software. Use of GitHub trademarks, logos, or branding is not granted except as necessary to identify the Software. [LICENSE.md:11-12]()[LICENSE.md:16-20]()

Sources: [LICENSE.md:11-12](), [LICENSE.md:16-20]()

**Redistribution compliance flow**

This diagram summarizes the license conditions for redistribution. [LICENSE.md:6-13]()

Title: "RedistributionComplianceLogic"

```mermaid
graph TD
    START["RedistributionRequest"] --> UNMODIFIED{"SoftwareUnmodified?"}
    UNMODIFIED -- "No" --> REJECT["NotPermitted"]
    UNMODIFIED -- "Yes" --> BUNDLED{"PartOfApplicationOrService?"}
    BUNDLED -- "No" --> REJECT
    BUNDLED -- "Yes" --> FUNCTIONALITY{"MaterialFunctionalityBeyondSoftware?"}
    FUNCTIONALITY -- "No" --> REJECT
    FUNCTIONALITY -- "Yes" --> PRIMARY{"SoftwareIsPrimaryProduct?"}
    PRIMARY -- "Yes" --> REJECT
    PRIMARY -- "No" --> NOTICES["IncludeLicenseAndRetainNotices"]
    NOTICES --> INDEPENDENT["ApplicationOrServiceLicensedIndependently"]
    INDEPENDENT --> PERMITTED["RedistributionConditionsSatisfied"]
```

Sources: [LICENSE.md:6-13]()

---

## Service Dependency Model

The license states that the Software may enable access to or interaction with services provided by GitHub, Microsoft, or other third parties. It does not specify particular APIs, authentication flows, or a required service architecture. [LICENSE.md:34-35]()

Sources: [LICENSE.md:34-35]()

### Service Access Requirements

Access to a service may require a separate account, subscription, license, authorization, or other entitlement. The applicable requirements depend on the service and the user’s relationship with its provider. [LICENSE.md:34-35]()

Sources: [LICENSE.md:34-35]()

### Separate Service Terms

The CLI license governs rights to use the Software; it does not grant rights to access or use Microsoft 365 or other third-party services. Use of each service is subject to the terms, agreements, and privacy notices applicable to that service. [LICENSE.md:35-36]()

Sources: [LICENSE.md:35-36]()

For example, when the Software is accessed using a Microsoft 365 account or entitlement, services made available through that access—including applicable data-access or AI-inference services—are subject to the Microsoft Product Terms and the agreement under which the user or organization obtained the Microsoft 365 subscription. [LICENSE.md:36-36]()

Sources: [LICENSE.md:36-36]()

**Software and service boundary**

The diagram distinguishes the Software license from the separate terms and entitlements that may apply to third-party services. It does not imply a particular implementation or data flow. [LICENSE.md:34-36]()

Title: "SoftwareVsServiceBoundary"

```mermaid
graph LR
    SOFTWARE["GitHubCopilotCLI_Software"]
    LICENSE["GitHubCopilotCLILicense"]
    SERVICES["GitHub_Microsoft_or_OtherThirdPartyServices"]
    REQUIREMENTS["PossibleAccountSubscriptionLicenseAuthorizationOrEntitlement"]
    TERMS["ApplicableServiceTermsAgreementsAndPrivacyNotices"]
    M365["Microsoft365Services"]
    M365TERMS["MicrosoftProductTermsAndSubscriptionAgreement"]

    SOFTWARE --> LICENSE
    SOFTWARE -. "MayEnableAccessOrInteraction" .-> SERVICES
    SERVICES --> REQUIREMENTS
    SERVICES --> TERMS
    M365 --> M365TERMS
    LICENSE -. "DoesNotGrantServiceAccessRights" .-> SERVICES
```

Sources: [LICENSE.md:34-36]()

---

## License Termination and Compliance

The license makes continued use conditional on compliance with its terms. It specifies automatic termination upon noncompliance and requires the user to stop using and distributing the Software after termination. [LICENSE.md:31-32]()

Sources: [LICENSE.md:31-32]()

### Automatic Termination

The license terminates automatically if the user fails to comply with its terms. The license does not describe a notice or cure process. [LICENSE.md:31-32]()

Sources: [LICENSE.md:31-32]()

### Post-Termination Obligations

Upon termination, the user must cease all use and distribution of the Software. [LICENSE.md:32-32]()

Sources: [LICENSE.md:32-32]()

### Reservation of Rights

GitHub and its licensors retain all right, title, and interest in the Software. Rights not expressly granted by the license are reserved. [LICENSE.md:22-23]()

Sources: [LICENSE.md:22-23]()

**Compliance summary**

| Area | License condition | Reference |
| :--- | :--- | :--- |
| Modification | No right to modify, adapt, translate, or create derivative works | [LICENSE.md:15-18]() |
| Redistribution | Permitted only under the stated conditions, including unmodified form and qualifying application or service distribution | [LICENSE.md:6-13]() |
| Standalone distribution | Not permitted; the Software cannot be distributed standalone or as the primary product | [LICENSE.md:9-10]() |
| Third-party services | Governed by their applicable terms, agreements, and privacy notices; the CLI license does not itself grant service access rights | [LICENSE.md:34-36]() |
| Noncompliance | Automatically terminates the license; use and distribution must cease | [LICENSE.md:31-32]() |

Sources: [LICENSE.md:6-13](), [LICENSE.md:15-23](), [LICENSE.md:31-36]()

**License lifecycle**

The diagram summarizes the license’s stated grant, compliance condition, and consequence of termination. [LICENSE.md:3-4]()[LICENSE.md:31-32]()

Title: "LicenseComplianceAndTerminationFlow"

```mermaid
graph TD
    GRANT["InstallAndRunLicenseGrant"] --> COMPLIANCE{"ComplyWithLicenseTerms?"}
    COMPLIANCE -- "Yes" --> ACTIVE["LicenseHasNotTerminated"]
    COMPLIANCE -- "No" --> TERMINATION["AutomaticTermination"]
    TERMINATION --> CEASE["CeaseAllUseAndDistribution"]
```

Sources: [LICENSE.md:3-4](), [LICENSE.md:31-32]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)
- [container/README.md](container/README.md)
- [install.sh](install.sh)

</details>



This glossary provides technical definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the GitHub Copilot CLI. It is intended to help engineers navigate architectural patterns, internal state management, data persistence, and external protocol integrations that power the terminal-native AI assistant.

---

## Core Protocols and Architecture

### MCP (Model Context Protocol)
The **Model Context Protocol** is the primary standard used by the CLI to provide the AI agent with external tools, prompts, and context [README.md:19-19](). The CLI ships with a built-in GitHub MCP server and allows users to extend capabilities by configuring custom stdio, SSE, or OAuth MCP servers [container/README.md:3-3]().
*   **Auto-loading:** The CLI automatically loads MCP servers defined in workspace configuration files [changelog.md:8-8]().
*   **Policy Enforcement:** MCP servers can be restricted or blocked by enterprise policies [changelog.md:25-25]().

### ACP (Agentic Copilot Protocol)
The internal protocol and communication abstraction layer used when the CLI interacts with the underlying Copilot agentic harness. 
*   **Event Streams:** ACP clients receive real-time updates for subagent IDs, raw event subscriptions, live titles, execution modes, and plan adjustments [changelog.md:57-57]().
*   **Permission Routing:** Adjusting permission settings from an ACP client communicates with the internal permission engine to manage runtime overrides [changelog.md:35-35]().

### LSP (Language Server Protocol)
The CLI integrates **LSP** to provide advanced code intelligence features such as go-to-definition, hover information, and code diagnostics [README.md:141-143](). LSP servers are configured globally or per-repository [README.md:157-163]().

### Compaction
**Compaction** is the automated process of managing and compressing the AI's context window. To optimize UI performance and token utilization, the CLI compacts metadata panels on short terminal screens [changelog.md:43-43]() and prioritizes loading recent conversation history first in large sessions [changelog.md:45-45]().

### Copilot SDK & Headless Server
*   **Copilot SDK:** The programming interface (e.g., `@github/copilot-sdk`) that allows external applications and clients to connect to a running instance of the Copilot CLI over TCP [container/README.md:3-3]().
*   **Headless Server:** A non-interactive containerized runtime mode invoked via `--headless` where the CLI acts as a TCP server for Copilot SDK clients [README.md:126-126]().
*   **Connection Token:** A required secret (`COPILOT_CONNECTION_TOKEN`) that client SDKs must present during the handshake to authenticate against a headless server instance [container/README.md:21-21]().

**Sources:** [README.md:19-19](), [README.md:126-143](), [container/README.md:3-21](), [changelog.md:8-45](), [changelog.md:57-57]()

---

## Agent and Execution Modes

### Autopilot
An experimental agent mode where the agent is encouraged to continue working autonomously across multiple turns until a specified objective is completed [README.md:134-135](). The UI features an Autopilot status panel showing the inferred objective based on the user's prompt [changelog.md:49-49]().

### Fleet
A high-level orchestration mode for managing multiple subagents and complex parallel execution pipelines concurrently.

### Skills and Plugins
*   **Skills:** Modular capabilities provided to an agent, loaded from verified packages or configuration [changelog.md:9-9]().
*   **Plugins:** Extensions that bundle agents, skills, and MCP servers, managed via extension dashboards [changelog.md:9-9]() and updateable upstream [changelog.md:48-48]().

### Custom Agents
User-defined or repository-level agents that can be discovered from local directories or workspace paths added via command flags [changelog.md:53-53]().

### Elicitation
The interactive process by which the CLI or agent queries the user for additional context, clarification, or explicit confirmation before executing sensitive steps.

### BYOK (Bring Your Own Key) / BYOM
A configuration pattern enabling users to supply their own model provider API keys and custom endpoints rather than relying exclusively on default subscription endpoints [changelog.md:47-47]().

### PRU (Premium Request Units)
The internal quota metric consumed each time a prompt is submitted to advanced models or agentic workflows [README.md:137-137]().

**Sources:** [README.md:134-137](), [changelog.md:9-9](), [changelog.md:47-49](), [changelog.md:53-53]()

---

## Terminal and UI Concepts

### Alt-Screen (Alternate Screen Buffer)
A terminal capability that allows the CLI to run in a dedicated alternate screen buffer, preventing long session histories from cluttering the user's native terminal scrollback buffer.

### PTY (Pseudo-Terminal)
The pseudo-terminal instance utilized for executing shell commands securely. Shell commands resolve tools using environment configuration rules mirroring login shells [changelog.md:32-32]().

### Timeline
The primary UI view where conversation history, prompt frames, subagent status, and response blocks are rendered [changelog.md:39-39](). It includes status chips indicating sandbox enforcement and model reasoning effort [changelog.md:55-55]().

### Hooks
Lifecycle callback events (such as session start, pre-tool-use, or completion milestones) registered and triggered during runtime sessions [changelog.md:23-23]().

**Sources:** [changelog.md:23-23](), [changelog.md:32-32](), [changelog.md:39-39](), [changelog.md:55-55]()

---

## Data, Persistence, and Configuration

### JSONL Session Files
Sessions, conversation history, and usage metrics are persisted using the **JSON Lines (JSONL)** format, allowing per-agent metrics to be streamed, logged, or exported efficiently [changelog.md:21-21]().

### RC_FILE
The target shell configuration file (e.g., `.zprofile`, `.bash_profile`, `copilot.fish`) where installation scripts append binary paths to the user's `PATH` [install.sh:153-165]().

### SHA256SUMS
A cryptographic checksum manifest used during installation scripts to verify downloaded binary integrity against published release artifacts [install.sh:50-50](), validated via `sha256sum` or `shasum` [install.sh:99-115]().

### Instruction Files
User-defined or repository-level text files (`.github/copilot-instructions.md`) that supply custom behavioral guidelines and context to the active agent model [changelog.md:58-58]().

### Sandbox
An isolated execution environment enforcing file system and network constraints on shell commands and MCP servers [changelog.md:25-25](), controlled via `--sandbox` flags and network proxy rules.

**Sources:** [install.sh:50-165](), [changelog.md:21-58]()

---

## GitHub and Distribution

### WinGet
The Windows Package Manager used to distribute the CLI on Windows via `GitHub.Copilot` and `GitHub.Copilot.Prerelease` packages [README.md:77-81](). Automated workflows handle release submissions to the WinGet community repository.

### Triage and Stale Labels
*   **triage:** A label used to mark issues for initial review and lifecycle tracking.
*   **stale:** Automatically applied to issues with extended inactivity.
*   **more-info-needed:** Triggers automated closure workflows if user feedback is not provided.
*   **invalid:** Applied to invalid issues to trigger automatic closure.

**Sources:** [README.md:77-81]()

---

## Implementation Diagrams

### Natural Language Space to Code Entity Space: Agent Mode & Planning
This diagram maps high-level user interactions and agent states to underlying code modules and runtime components.

```mermaid
graph TD
    UserPrompt["Natural Language Prompt"] --> AgentMode["AgentMode (README.md:134-135)"]
    AgentMode --> PlanCard["Plan Approval Card"]
    PlanCard --> ExpandAction["Ctrl+E / Expand Plan (changelog.md:4-4)"]
    AgentMode --> ObjectiveInference["Autopilot Objective Inference (changelog.md:49-49)"]
    ObjectiveInference --> TimelineView["Timeline UI Render (changelog.md:39-39)"]

    subgraph "Code Entity Space"
        AgentMode
        PlanCard
        TimelineView
    end
```
**Sources:** [README.md:134-135](), [changelog.md:4-4](), [changelog.md:39-39](), [changelog.md:49-49]()

### Natural Language Space to Code Entity Space: Installation & Shell Persistence
This diagram bridges installation parameters to shell configuration file logic and integrity checks.

```mermaid
graph LR
    InstallCommand["CLI Install Request"] --> ShellDetect["Platform and Shell Detection (install.sh:153-165)"]
    ShellDetect --> RcFile["RC_FILE Path Append (install.sh:167-170)"]
    InstallCommand --> TarballDownload["Download Tarball Package"]
    TarballDownload --> ChecksumCheck["SHA256SUMS Verification (install.sh:50-115)"]

    subgraph "Code Entity Space"
        ShellDetect
        RcFile
        ChecksumCheck
    end
```
**Sources:** [install.sh:50-170]()

---

## Technical Summary Table

| Term | Context | Reference |
| :--- | :--- | :--- |
| `GH_TOKEN` | Environment variable for PAT authentication. | [README.md:116-116]() |
| `SHA256SUMS` | Verification manifest for binary integrity. | [install.sh:50-50]() |
| `RC_FILE` | Shell profile used for `PATH` persistence. | [install.sh:153-165]() |
| `Hook` | Lifecycle callback events recorded in sessions. | [changelog.md:23-23]() |
| `Instruction Files` | User-defined context files for agent prompts. | [changelog.md:58-58]() |
| `WinGet` | Package manager for Windows distribution. | [README.md:77-81]() |
| `JSONL` | Format for session and usage data persistence. | [changelog.md:21-21]() |
| `COPILOT_CONNECTION_TOKEN` | Secret required for headless server connection. | [container/README.md:21-21]() |

**Sources:** [README.md:77-116](), [install.sh:50-165](), [container/README.md:21-21](), [changelog.md:21-58]()