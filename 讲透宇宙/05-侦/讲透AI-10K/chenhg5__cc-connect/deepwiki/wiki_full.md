# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)
- [npm/package.json](npm/package.json)

</details>



## Purpose and Scope

This document provides a high-level introduction to cc-connect, explaining its purpose, architecture, and key capabilities. It is intended for developers who need to understand how the system works before diving into specific subsystems.

For detailed configuration options, see [Configuration](#2). For platform-specific integration details, see [Platform Integrations](#4). For agent integration details, see [Agent Integrations](#5). For system architecture deep-dive, see [System Architecture](#1.1).

**Sources:** [README.md:1-50](), [README.zh-CN.md:1-50]()

## What is cc-connect

cc-connect is a bridge system that connects local AI coding agents (such as Claude Code, Cursor Agent, Gemini CLI, Codex, Qoder, OpenCode, and iFlow CLI) to messaging platforms (Feishu, DingTalk, Telegram, Slack, Discord, LINE, WeChat Work, QQ, QQ Bot, and personal WeChat). It enables users to interact with AI coding agents running on their development machine from any device with a chat application, allowing code review, research, automation, and data analysis to be performed remotely. [README.md:54-56](), [npm/package.json:2-16](), [INSTALL.md:5-9]()

The system acts as a bidirectional message router: incoming chat messages from platforms are transformed into agent prompts, and agent responses (including thinking steps, tool executions, and results) are formatted and sent back to the user through the messaging platform. [README.md:54-56](), [CHANGELOG.md:121-122]()

**Sources:** [README.md:12-14](), [INSTALL.md:5-9](), [npm/package.json:1-16]()

## System Components

cc-connect consists of three primary component categories:

| Component Type | Purpose |
|----------------|---------|
| **Platforms** | Messaging platform adapters (Feishu, DingTalk, Telegram, Slack, Discord, LINE, WeChat Work, QQ, QQ Bot, Weixin, Cloud Web, Weibo) |
| **Agents** | AI coding agent adapters (Claude Code, Codex, Cursor Agent, Gemini CLI, Qoder CLI, OpenCode, iFlow CLI, Pi, Devin, Antigravity, Reasonix, Copilot) |
| **Core System** | Central orchestration engine, session management, i18n, and cross-cutting subsystems |

Each component type is implemented through a plugin-style registry pattern, allowing new platforms and agents to be added without modifying the core system. Recent additions include the **Reasonix agent** [CHANGELOG.md:7](), **GitHub Copilot agent** [CHANGELOG.md:34](), and **Cloud Web platform** [CHANGELOG.md:8]().

**Sources:** [Makefile:36-40](), [CHANGELOG.md:1-40](), [CLAUDE.md:7-32]()

### Component Instantiation Flow

```mermaid
graph TB
    Main["cmd/cc-connect/main.go"]
    ConfigLoad["config.Load()"]
    ConfigFile["config.toml<br/>or ~/.cc-connect/config.toml"]
    
    CreateEngine["core.NewEngine()<br/>for each [[projects]]"]
    
    RegistryAgent["core.CreateAgent()<br/>agent factory"]
    RegistryPlatform["core.CreatePlatform()<br/>platform factory"]
    
    AgentInstance["Agent instance<br/>(claudecode, codex, devin, reasonix, etc)"]
    PlatformInstance["Platform instance(s)<br/>(feishu, telegram, cloud_web, etc)"]
    
    EngineInstance["Engine<br/>core.Engine struct"]
    
    Main --> ConfigLoad
    ConfigLoad --> ConfigFile
    ConfigFile --> CreateEngine
    
    CreateEngine --> RegistryAgent
    CreateEngine --> RegistryPlatform
    
    RegistryAgent --> AgentInstance
    RegistryPlatform --> PlatformInstance
    
    AgentInstance --> EngineInstance
    PlatformInstance --> EngineInstance
```

At startup, the binary loads the configuration file. For each project defined in the configuration, the system instantiates an `Engine` by calling factory functions `core.CreateAgent()` and `core.CreatePlatform()` which look up registered implementations in the `core` registry. [CLAUDE.md:38-39](), [INSTALL.md:142-168]()

**Sources:** [CLAUDE.md:7-39](), [AGENTS.md:7-39](), [INSTALL.md:132-170]()

## Core Architecture

### The Engine Hub Pattern

The system uses a hub-and-spoke architecture with `Engine` as the central orchestrator. Each project gets its own `Engine` instance that manages message routing, session lifecycle, and command dispatch. [CLAUDE.md:49-54]()

```mermaid
graph TB
    subgraph "External Layer"
        Feishu["feishu.Platform"]
        CloudWeb["cloud_web.Platform"]
        Telegram["telegram.Platform"]
    end
    
    subgraph "Core Engine"
        Engine["core.Engine struct"]
        HandleMessage["Engine.handleMessage()"]
        ProcessInteractive["Engine.processInteractiveMessage()"]
    end
    
    subgraph "Session Management"
        SessionManager["core.SessionManager"]
        AgentSession["core.AgentSession interface"]
    end
    
    subgraph "Agent Layer"
        ClaudeCode["claudecode.Agent"]
        Reasonix["reasonix.Agent"]
        DevinAgent["devin.Agent"]
    end
    
    Feishu --> HandleMessage
    CloudWeb --> HandleMessage
    Telegram --> HandleMessage
    
    HandleMessage --> ProcessInteractive
    ProcessInteractive --> SessionManager
    ProcessInteractive --> ClaudeCode
    ProcessInteractive --> Reasonix
    ProcessInteractive --> DevinAgent
    
    Engine --> AgentSession
```

The `Engine` handles filtering, rate limiting, and command resolution (such as `/new`, `/model`, or `/mode`) before dispatching to agent interactions. [CHANGELOG.md:38-41](), [docs/usage.md:32-51]()

**Sources:** [CLAUDE.md:49-54](), [AGENTS.md:49-54](), [docs/usage.md:30-51]()

### Multi-Project Isolation

A single cc-connect process can manage multiple projects simultaneously, each with its own isolated `Engine`, `Agent`, and platform connections. [INSTALL.md:142-144]()

```mermaid
graph TB
    MainProcess["cmd/cc-connect"]
    
    subgraph "Shared Resources"
        I18n["core.I18n"]
        Registry["core.Registry"]
    end
    
    subgraph "Project 1"
        E1["core.Engine"]
        A1["claudecode.Agent"]
        P1["feishu.Platform"]
    end
    
    subgraph "Project 2"
        E2["core.Engine"]
        A2["reasonix.Agent"]
        P2["telegram.Platform"]
    end
    
    MainProcess --> E1
    MainProcess --> E2
    E1 --> A1
    E2 --> A2
```

Each project's configuration is defined by a `[[projects]]` entry in `config.toml`, allowing different working directories and agent types per project. [INSTALL.md:142-150]()

**Sources:** [INSTALL.md:132-170](), [CLAUDE.md:7-32]()

## Key Capabilities

### Platform Flexibility
cc-connect supports over 15 platforms, including **Feishu**, **Telegram**, **Discord**, **DingTalk**, and **Cloud Web**. Most platforms support rich interactions like cards, inline keyboards, and file transfers. [CHANGELOG.md:19-25](), [INSTALL.md:7-9]()

### Advanced Features
- **Session Idle Timeout**: Automatically close idle agent processes after a configurable period (`agent_session_idle_timeout_mins`) while preserving conversation state. [CHANGELOG.md:6]()
- **Voice Processing**: Supports Speech-to-Text (STT) for incoming voice messages and Text-to-Speech (TTS) for agent replies. [docs/usage.md:16-17](), [CHANGELOG.md:14]()
- **Permission Control**: Granular permission modes (e.g., `yolo`, `plan`, `default`) switchable at runtime via `/mode`. [docs/usage.md:73-120]()
- **Cron Scheduler**: Schedule recurring tasks and automation directly through the agent. [docs/usage.md:19](), [CHANGELOG.md:17]()

### Management Interface
Beyond chat, cc-connect provides a **Web Admin Dashboard** for visual project management, session browsing, and direct chat via the **Bridge** interface. [docs/usage.md:24-25](), [INSTALL.md:108]()

For details on architecture, see [System Architecture](#1.1).
For installation steps, see [Installation and Setup](#1.2).

**Sources:** [CHANGELOG.md:1-40](), [docs/usage.md:1-27](), [INSTALL.md:106-116]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [core/engine.go](core/engine.go)
- [core/engine_test.go](core/engine_test.go)
- [core/i18n.go](core/i18n.go)
- [core/interfaces.go](core/interfaces.go)
- [npm/package.json](npm/package.json)

</details>



## Purpose and Scope

This document describes the overall system architecture of `cc-connect`, a bridge connecting AI agents to messaging platforms. It details the hub-and-spoke design pattern with the `Engine` as the central orchestrator, multi-project isolation, component lifecycle management, and the message routing pipeline.

For details about specific platform integrations, see **4. Platform Integrations**. For agent-specific implementation details, see **5. Agent Integrations**. For configuration file syntax and options, see **2.1. Configuration File Reference**.

## Architectural Overview

`cc-connect` uses a **hub-and-spoke architecture** where the `Engine` acts as a central message router connecting multiple messaging platforms to a single AI agent subprocess. The system supports running multiple isolated projects within a single process, each with its own `Engine`, agent, platforms, and conversation state.

The architecture prioritizes:
- **Separation of concerns**: Platforms and agents are abstracted behind common interfaces `Platform` and `Agent` [core/interfaces.go:10-16]().
- **Hot-reloadable configuration**: Runtime changes to providers, commands, and display settings are supported [config/config.go:81-137]().
- **Concurrent message handling**: Per-session locking prevents race conditions while allowing parallel sessions [core/engine.go:792-798]().
- **Persistent state**: Session history, cron jobs, and restart notifications survive process restarts [core/engine.go:109-134]().

**Sources:** [core/engine.go:149-219](), [core/interfaces.go:10-16](), [CLAUDE.md:34-54]()

## Hub-and-Spoke: The Engine

The `Engine` struct [core/engine.go:149-219]() orchestrates all message flow between platforms and agents for a single project.

### Core-to-Code Entity Mapping

| System Component | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Central Orchestrator** | `type Engine struct` | [core/engine.go:149-219]() |
| **Message Handler** | `func (e *Engine) handleMessage` | [core/engine.go:570-634]() |
| **Interactive State** | `type interactiveState struct` | [core/engine.go:174-183]() |
| **I18n Provider** | `type I18n struct` | [core/i18n.go:27-32]() |
| **Platform Interface** | `type Platform interface` | [core/interfaces.go:10-16]() |
| **Agent Interface** | `type Agent interface` | [core/interfaces.go:160-165]() |

### Architecture Diagram

```mermaid
graph TB
    subgraph "Platform_Layer_(Spokes)"
        Feishu["platform/feishu"]
        Telegram["platform/telegram"]
        DingTalk["platform/dingtalk"]
        WeCom["platform/wecom"]
    end
    
    subgraph "Core_Orchestration_(Hub)"
        Engine["Engine<br/>core/engine.go"]
        IS["interactiveStates<br/>(Active_Subprocesses)"]
        I18n["I18n<br/>core/i18n.go"]
    end
    
    subgraph "Agent_Layer_(Backend)"
        ClaudeCode["agent/claudecode"]
        Gemini["agent/gemini"]
        Codex["agent/codex"]
        Reasonix["agent/reasonix"]
    end
    
    Feishu -->|"handleMessage()"| Engine
    Telegram --> Engine
    
    Engine --> IS
    Engine --> I18n
    
    Engine -->|"agent.StartSession()"| ClaudeCode
    Engine --> Gemini
    Engine --> Reasonix
```

When a platform receives a message, it calls `engine.handleMessage(p Platform, msg *Message)` [core/engine.go:570-634](). The Engine:
1. **Filtering**: Applies message deduplication, banned words, and rate limiting [core/engine.go:594-607]().
2. **Command Dispatch**: Checks for slash commands (e.g., `/new`, `/mode`) and dispatches to the command system [core/engine.go:616-620]().
3. **Interactive Routing**: Routes regular messages to `processInteractiveMessage()` which manages the agent interaction [core/engine.go:781-853]().
4. **Concurrency Control**: Enforces per-session locks to prevent concurrent processing in the same conversation [core/engine.go:792-798]().

**Sources:** [core/engine.go:149-219](), [core/engine.go:570-634](), [core/engine.go:781-853](), [CLAUDE.md:48-54]()

## Multi-Project Architecture

`cc-connect` can manage multiple projects simultaneously within a single binary execution. Each project is defined in the `[[projects]]` section of `config.toml` [config/config.go:94]().

### Project Isolation Logic

```mermaid
graph TB
    subgraph "Global_Process_(cmd/cc-connect/main.go)"
        Main["main()"]
        Config["Config<br/>config/config.go"]
    end
    
    subgraph "Project_Backend"
        E1["Engine_('backend')"]
        A1["ClaudeCode<br/>agent/claudecode"]
        P1["Telegram_Bot_A"]
    end
    
    subgraph "Project_Frontend"
        E2["Engine_('frontend')"]
        A2["ClaudeCode<br/>agent/claudecode"]
        P2["Feishu_Bot_B"]
    end
    
    Main -->|"NewEngine()"| E1
    Main -->|"NewEngine()"| E2
    
    E1 --> A1
    E1 --> P1
    
    E2 --> A2
    E2 --> P2
```

1. **Isolated Workspaces**: Each project has its own workspace configuration and agent subprocess [config/config.go:114-121]().
2. **Dedicated Engines**: Each `[[projects]]` entry results in a separate `Engine` instance [cmd/cc-connect/main.go:19-21]().
3. **Platform Bindings**: Platforms are assigned to specific projects in the configuration [config/config.go:94]().
4. **Global Providers**: Providers (API keys) can be defined once globally and referenced by projects to avoid duplication [config.example.toml:65-70]().

**Sources:** [config/config.go:86-137](), [config.example.toml:11-14](), [CLAUDE.md:34-46]()

## Component Lifecycle

The system follows a strict lifecycle managed by `main.go` and the `Engine`.

### Startup Sequence
1. **Config Loading**: The TOML configuration is parsed into the `Config` struct [config/config.go:86-137]().
2. **Engine Initialization**: `Engine` instances are created for each project, wiring together the i18n and internal state [core/engine.go:219-257]().
3. **Platform Start**: `engine.Start()` is called, which invokes `platform.Start(handleMessage)` [core/engine.go:457-491]().
4. **Restart Notification**: `ConsumeRestartNotify()` reads any pending notification from disk to alert users of a successful restart [core/engine.go:120-134]().
5. **Platform Ready**: For async-recoverable platforms like Telegram, notifications are queued until the platform reaches a ready state [core/engine.go:136-144]().

### Shutdown Sequence
1. **Signal Handling**: `main.go` handles OS signals for graceful termination [cmd/cc-connect/main.go:11-16]().
2. **Graceful Stop**: `engine.Stop()` is invoked to tear down components [core/engine.go:493-527]().
3. **Platform Teardown**: Platforms are stopped first to cease incoming traffic [core/engine.go:504-508]().
4. **Agent Cleanup**: All active agent sessions are closed, terminating subprocesses [core/engine.go:511-524]().

**Sources:** [core/engine.go:83-144](), [core/engine.go:457-527](), [cmd/cc-connect/main.go:1-25]()

## Message Processing Pipeline

The pipeline transforms a raw platform event into an agent action and finally a user reply.

```mermaid
sequenceDiagram
    participant P as Platform (e.g. Feishu)
    participant E as Engine (core/engine.go)
    participant A as Agent (e.g. ClaudeCode)

    P->>E: handleMessage(platform, msg)
    Note over E: Rate Limit & Banned Words
    
    E->>E: processInteractiveMessage()
    E->>A: StartSession() / Send(prompt)
    
    loop Event Stream
        A->>E: Event (Text/Thinking/Tool)
        alt is Text
            E->>P: UpdateMessage (Stream Preview)
        else is Permission Request
            E->>P: Send Permission Card
            Note over E: Wait for User Action
        end
    end
    
    A->>E: EventResult (Done)
    E->>P: Send Final Response
```

### Key Logic Steps
- **Session Locking**: The `Engine` ensures that only one interactive turn is processed per session at a time [core/engine.go:792-805]().
- **Interactive State**: The `Engine` maintains an `interactiveState` for each active conversation [core/engine.go:174-183]().
- **Media Handling**: Agents can use `cc-connect send` to deliver images, files, or voice messages back to the platform [core/interfaces.go:90-112]().
- **Restart Recovery**: The engine can queue notifications to be sent once a platform connection is re-established after a crash or update [core/engine.go:136-144]().

**Sources:** [core/engine.go:570-634](), [core/engine.go:781-853](), [core/interfaces.go:84-112](), [CHANGELOG.md:22-23]()

## Language and I18n

The `I18n` system [core/i18n.go]() handles multi-language support.

- **Detection**: `DetectLanguage()` identifies the language (Chinese, Japanese, Spanish, English) from message content [core/i18n.go:44-59]().
- **Auto-Detection**: When `LangAuto` is configured, the system sets the session language based on the user's input [core/i18n.go:90-120]().
- **Thread Safety**: Access to language settings is protected by a `sync.RWMutex` to support concurrent message handling [core/i18n.go:27-32]().

**Sources:** [core/i18n.go:1-120]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)
- [npm/.gitignore](npm/.gitignore)
- [npm/README.md](npm/README.md)
- [npm/install.js](npm/install.js)
- [npm/run.js](npm/run.js)

</details>



This page covers all methods for installing the `cc-connect` binary on your system, the mechanics of the npm wrapper that manages the binary, and the initial configuration steps including the Web UI.

---

## Prerequisites

| Requirement | Purpose |
|---|---|
| Operating system | Linux (amd64/arm64), macOS (amd64/arm64), or Windows (amd64) |
| Node.js (npm method only) | Required to run `install.js` and `run.js` [npm/install.js:1-13]() |
| Go 1.22+ (source method only) | Required to compile with `make build` [INSTALL.md:61]() |
| An AI agent CLI | e.g. `claude`, `codex`, `gemini`, `qodercli`, `iflow`, `opencode` [INSTALL.md:72-104]() |

---

## Installation Methods

Three installation methods are available:

**Installation method flow:**

```mermaid
flowchart TD
    A["Choose installation method"]
    A --> B["npm install -g cc-connect"]
    A --> C["Download binary from GitHub Releases"]
    A --> D["Build from source (make build)"]
    B --> E["postinstall: node install.js"]
    E --> F["Downloads .tar.gz / .zip from GitHub or Gitee"]
    F --> G["Extracts to npm/bin/cc-connect"]
    G --> H["npm/run.js delegates to npm/bin/cc-connect"]
    C --> I["chmod +x && move to PATH"]
    D --> J["go build -> ./cc-connect"]
    H --> K["cc-connect is usable"]
    I --> K
    J --> K
```

Sources: [INSTALL.md:21-68](), [npm/install.js:154-209](), [npm/run.js:1-77]()

---

### Method A: npm (Recommended)

```bash
# Latest stable release
npm install -g cc-connect

# Beta release
npm install -g cc-connect@beta
```

When npm installs the package, the `install.js` script handles the platform-specific binary acquisition. After installation, the `cc-connect` entry point in `PATH` is [npm/run.js](), which checks whether the local binary is up to date before delegating execution [npm/run.js:46-58]().

---

### Method B: Pre-Built Binary

Download the appropriate binary from the [GitHub Releases](https://github.com/chenhg5/cc-connect/releases) page for your platform [INSTALL.md:36-45]().

| Platform | Binary name (example) |
|---|---|
| Linux x86_64 | `cc-connect-linux-amd64` |
| Linux arm64 | `cc-connect-linux-arm64` |
| macOS x86_64 | `cc-connect-darwin-amd64` |
| macOS arm64 | `cc-connect-darwin-arm64` |
| Windows x86_64 | `cc-connect-windows-amd64.exe` |

Example for Linux amd64:

```bash
curl -L -o cc-connect https://github.com/chenhg5/cc-connect/releases/latest/download/cc-connect-linux-amd64
chmod +x cc-connect
sudo mv cc-connect /usr/local/bin/
```

On macOS, the quarantine attribute may block execution. Remove it with:

```bash
xattr -d com.apple.quarantine cc-connect
```

Sources: [INSTALL.md:47-58](), [npm/install.js:199-206]()

---

### Method C: Build From Source

Requires Go 1.22+ and `git`.

```bash
git clone https://github.com/chenhg5/cc-connect.git
cd cc-connect
make build
# Binary emitted to ./cc-connect
```

The build process injects version metadata including the `version`, `commit`, and `buildTime` variables defined in the main package [cmd/cc-connect/main.go:27-31]().

Sources: [INSTALL.md:59-68](), [cmd/cc-connect/main.go:1-31]()

---

## npm Wrapper: How `run.js` and `install.js` Work

The npm package ships two primary JavaScript files: `run.js` and `install.js`. No Go binary is bundled in the npm package itself.

**npm wrapper internals:**

```mermaid
sequenceDiagram
    participant User
    participant "run.js" as run
    participant "install.js" as install
    participant "GitHub/Gitee Releases" as releases
    participant "npm/bin/cc-connect" as binary

    User->>run: "cc-connect <args>"
    run->>binary: "execFileSync --version"
    alt "binary missing or version mismatch"
        run->>install: "execSync node install.js"
        install->>install: "getPlatformInfo()"
        install->>releases: "fetch .tar.gz or .zip"
        releases-->>install: "archive bytes"
        install->>install: "extractTarGz / extractZip"
        install->>binary: "write to npm/bin/cc-connect"
    end
    run->>binary: "execFileSync <args> (stdio: inherit)"
    binary-->>User: "output"
```

Sources: [npm/run.js:1-77](), [npm/install.js:154-209]()

### `run.js`: Binary Version Check

`run.js` calls `needsReinstall()` [npm/run.js:46-58](), which:

1. Returns `true` if `npm/bin/cc-connect` does not exist.
2. Runs `cc-connect --version` and checks if the output contains `EXPECTED_VER`.
3. Uses `isNewerOrEqual()` [npm/run.js:27-44]() to compare versions, allowing newer local binaries to persist.

If `needsReinstall()` returns `true`, `run.js` synchronously invokes `install.js` before passing control to the binary [npm/run.js:60-71]().

### `install.js`: Binary Download Logic

`install.js` handles the mapping of the local environment to the appropriate remote asset.

| Function | Role |
|---|---|
| `getPlatformInfo()` | Maps `process.platform` and `process.arch` to release naming conventions [npm/install.js:30-42]() |
| `getDownloadURLs(filename)` | Returns GitHub and Gitee mirror URLs [npm/install.js:44-49]() |
| `download(urls)` | Iterates URLs, returns the first successful response buffer [npm/install.js:73-89]() |
| `extractTarGz(...)` | Writes temp file, runs `tar xzf`, renames extracted binary [npm/install.js:91-103]() |
| `extractZip(...)` | Writes temp file, runs `unzip` or PowerShell fallback [npm/install.js:105-123]() |

Platform/arch mappings [npm/install.js:19-28]():

| `process.platform` | GOOS | `process.arch` | GOARCH |
|---|---|---|---|
| `darwin` | `darwin` | `x64` | `amd64` |
| `linux` | `linux` | `arm64` | `arm64` |
| `win32` | `windows` | | |

If an existing binary is present, `install.js` runs `--version` and compares it. An outdated binary is deleted and replaced [npm/install.js:164-184]().

Sources: [npm/install.js:1-209](), [npm/run.js:1-77]()

---

## Initial Setup and Configuration

After installation, you must configure at least one AI Agent and one Messaging Platform.

### Step 1: Install an AI Agent
`cc-connect` acts as a bridge; it does not include the agents themselves. Install your preferred coding agent:
- **Claude Code**: `npm install -g @anthropic-ai/claude-code`
- **Codex**: `npm install -g @openai/codex`
- **Gemini CLI**: `npm install -g @google/gemini-cli`

Sources: [INSTALL.md:70-104]()

### Step 2: Use the Web UI (Recommended)
The easiest way to configure `cc-connect` is via the built-in management dashboard.

```bash
cc-connect web
```

This command configures the web admin and opens the dashboard in your browser. You can visually create projects, manage API providers, and monitor sessions [INSTALL.md:108]().

### Step 3: Manual Configuration
If you prefer manual setup, `cc-connect` looks for `config.toml` in:
1. `-config <path>` flag
2. `./config.toml`
3. `~/.cc-connect/config.toml` (Recommended)

Sources: [INSTALL.md:110-115]()

---

## Configuration Structure

The `Config` struct in `config/config.go` defines the global settings, including data directories and resource limits.

| Field | Description | Source |
|---|---|---|
| `DataDir` | Storage for session JSON files (default: `~/.cc-connect`) | [config/config.go:87]() |
| `MaxAttachmentSizeMB` | Per-file size limit for attachments (default: 50MiB) | [config/config.go:131-136]() |
| `Shell` | Overrides default shell (`sh` on Unix, `powershell.exe` on Windows) | [config/config.go:122-126]() |
| `IdleTimeoutMins` | Max minutes between agent events before session is stuck (default: 120) | [config/config.go:114]() |

The `cc-connect` binary resolves these settings at startup, with environment variables often taking precedence over file-based config [cmd/cc-connect/main.go:181-192]().

Sources: [config/config.go:86-137](), [cmd/cc-connect/main.go:173-192]()

---

## Troubleshooting

| Symptom | Resolution |
|---|---|
| macOS binary blocked | Run `xattr -d com.apple.quarantine cc-connect` [INSTALL.md:55-57]() |
| npm install fails to download | Manually download from GitHub Releases [npm/install.js:84-88]() |
| Version mismatch | Run `npm uninstall -g cc-connect && npm install -g cc-connect` [npm/run.js:68-69]() |
| Unsupported platform/arch | Pre-built binaries support linux/darwin/windows on x64/arm64 [npm/install.js:30-38]() |

Sources: [INSTALL.md:55-57](), [npm/install.js:30-88](), [npm/run.js:68-69]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)

</details>



This document describes cc-connect's configuration system, including the TOML file structure, runtime updates, and persistence mechanisms. Configuration defines projects, agents, platforms, and all system-wide settings.

For information about specific configuration sections:
- Agent provider configuration and switching: see [API Provider Management](#2.3)
- Hot-reload and runtime updates: see [Runtime Configuration Updates](#2.4)
- Complete TOML file reference: see [Configuration File Reference](#2.1)
- Project setup and multi-project architecture: see [Project Configuration](#2.2)

## Overview

The configuration system serves as the foundation for cc-connect's multi-project architecture. A single `config.toml` file defines:

- **Projects**: Each project binds one agent (with a working directory or base directory) to one or more messaging platforms. [config.example.toml:11-14]()
- **Global settings**: Language, data directory, rate limits, speech/TTS, logging, and display truncation. [config/config.go:85-119]()
- **Global Providers**: Define API keys once and reference them in multiple projects via `provider_refs`. [config.example.toml:65-70]()
- **Custom commands and aliases**: Reusable slash commands and natural language triggers defined globally. [config/config.go:94-95]()
- **Security and Resource Controls**: Banned words, per-session rate limiting, and outgoing message throttling. [config/config.go:96-104]()
- **Advanced Orchestration**: OS-level user isolation via `run_as_user` to sandbox agent execution. [config.example.toml:109-148]()

The configuration is loaded at startup in `main.go` using `config.Load(configPath)` [cmd/cc-connect/main.go:163-167](). It can be reloaded at runtime or persisted automatically when users make changes through chat commands.

**Sources**: [config.example.toml:1-177](), [config/config.go:85-119](), [cmd/cc-connect/main.go:163-177]()

## Configuration File Structure

### File Location and Path Resolution

The configuration file path is resolved in `main.go` via `resolveConfigPath` [cmd/cc-connect/main.go:135](). It typically looks for:

1. The path provided by the `--config` CLI flag. [cmd/cc-connect/main.go:117]()
2. `./config.toml` in the current working directory.
3. `~/.cc-connect/config.toml` in the user's home directory (recommended). [INSTALL.md:113]()

The resolved path is stored in `config.ConfigPath` to facilitate runtime saving [config/config.go:84]().

**Data directory** (session storage) defaults to `~/.cc-connect` but can be overridden via the `data_dir` field [config/config.go:87]().

**Sources**: [cmd/cc-connect/main.go:117-169](), [config/config.go:83-87](), [config.example.toml:37-40](), [INSTALL.md:110-115]()

### TOML Structure Overview

```toml
# Global settings
language = "en"
data_dir = "~/.cc-connect"
attachment_send = "on"

[log]
level = "info"

# Global Providers shared across projects
[[providers]]
name = "anthropic"
api_key = "${ANTHROPIC_API_KEY}"
agent_types = ["claudecode"]

[display]
thinking_max_len = 300
tool_max_len = 500

[stream_preview]
enabled = true
interval_ms = 1500

# Project definitions
[[projects]]
name = "backend-api"
run_as_user = "sandbox-user"

[projects.agent]
type = "claudecode"
[projects.agent.options]
work_dir = "/path/to/code"

[[projects.platforms]]
type = "feishu"
[projects.platforms.options]
app_id = "${FEISHU_APP_ID}"
```

**Sources**: [config.example.toml:1-177]()

## Configuration Data Model

### TOML to Go Struct Mapping

The following diagram maps the TOML structure to Go entities defined in `config/config.go`.

```mermaid
graph TB
    TOML["config.toml<br/>(TOML file)"]
    
    Config["Config struct<br/>(config/config.go:86-137)"]
    
    Projects["[]ProjectConfig<br/>(config/config.go:94)"]
    AgentCfg["AgentConfig<br/>(config/config.go:215-220)"]
    PlatformCfg["[]PlatformConfig<br/>(config/config.go:230-233)"]
    ProviderCfg["[]ProviderConfig<br/>(config/config.go:222-228)"]
    
    Commands["[]CommandConfig<br/>(config/config.go:95)"]
    RateLimit["RateLimitConfig<br/>(config/config.go:105)"]
    OutgoingLimit["OutgoingRateLimitConfig<br/>(config/config.go:106)"]
    
    TOML --> Config
    
    Config --> Projects
    Config --> Commands
    Config --> RateLimit
    Config --> OutgoingLimit
    
    Projects --> AgentCfg
    Projects --> PlatformCfg
    
    %% Global Providers
    Config --> GlobalProviders["[]ProviderConfig<br/>(config/config.go:92)"]
    
    AgentCfg --> ProviderCfg
    
    Config -.->|DataDir| DataDir["string"]
    Config -.->|Language| Language["string"]
    
    AgentCfg -.->|Type| AgentType["string"]
    AgentCfg -.->|Options| AgentOpts["map[string]any"]
    
    PlatformCfg -.->|Type| PlatType["string"]
    PlatformCfg -.->|Options| PlatOpts["map[string]any"]
```

**Sources**: [config/config.go:86-233]()

### Core Configuration Structs

| Struct | TOML Section | Purpose | Key Fields |
|--------|--------------|---------|------------|
| `Config` | (root) | Top-level configuration | `DataDir`, `Projects`, `Providers`, `Language`, `RateLimit` |
| `ProjectConfig` | `[[projects]]` | Project definition | `Name`, `Mode`, `Agent`, `Platforms`, `RunAsUser` |
| `AgentConfig` | `[projects.agent]` | Agent configuration | `Type`, `Options`, `Providers` |
| `PlatformConfig` | `[[projects.platforms]]` | Platform connection | `Type`, `Options` |
| `ProviderConfig` | `[[providers]]` | LLM provider credentials | `Name`, `APIKey`, `BaseURL`, `Model` |
| `OutgoingRateLimitConfig`| `[outgoing_rate_limit]` | Platform-side throttling | `MaxPerSecond`, `Burst`, `Platforms` (map) |
| `StreamPreviewConfig` | `[stream_preview]` | Real-time IM updates | `Enabled`, `IntervalMs`, `MinDeltaChars` |
| `DisplayConfig` | `[display]` | Content truncation | `ThinkingMaxLen`, `ToolMaxLen` |

**Sources**: [config/config.go:86-240]()

## Global Configuration Settings

### Language and Localization
- **Field**: `language` [config/config.go:99]()
- **Values**: "en", "zh", etc.
- **Behavior**: If empty, the system attempts auto-detect from user's first message [config.example.toml:23-24]().

### Rate Limiting
- **Inbound**: `[rate_limit]` controls how many messages a user can send per session window [config/config.go:105]().
- **Outbound**: `[outgoing_rate_limit]` prevents API bans on platforms by throttling outgoing messages [config/config.go:106]().

### Webhook and Management API
- **Webhook**: `[webhook]` exposes an HTTP endpoint for external triggers like Git hooks [config/config.go:151-156]().
- **Management**: `[management]` enables a REST API for the Web UI [config/config.go:177-183]().
- **Bridge**: `[bridge]` enables a WebSocket bridge for external platform adapters [config/config.go:159-165]().

**Sources**: [config.example.toml:159-177](), [config/config.go:86-183]()

## Configuration Lifecycle

### Load and Validation Flow

The system validates the configuration immediately after loading to ensure all required fields are present.

```mermaid
stateDiagram-v2
    [*] --> Load: config.Load(path)
    Load --> Validate: cfg.validate()
    
    state Validate {
        [*] --> ProjectsExist: At least one project?
        ProjectsExist --> ProjectNames: Each has Name?
        ProjectNames --> AgentTypes: Each has Agent.Type?
        AgentTypes --> PlatformCheck: Each has Platforms?
        PlatformCheck --> RunAsCheck: Valid run_as_user?
        RunAsCheck --> [*]
    }
    
    Validate --> EngineInit: Success
    Validate --> Exit: Failure (slog.Error)
    
    EngineInit --> [*]: Running
```

**Validation Rules**:
1. At least one `[[projects]]` entry is required [config/config_test.go:22]().
2. Every project must have a `name` [config/config_test.go:31]().
3. Every project must have an `agent.type` [config/config_test.go:45]().
4. `run_as_user` must not be root and must contain valid characters [config/config.go:71-75]().
5. Multi-workspace projects require a `base_dir` [config/config_test.go:83]().

**Sources**: [config/config.go:64-78](), [config/config_test.go:13-105](), [cmd/cc-connect/main.go:163-188]()

### Hot-Reload and Persistence

The `config` package provides several functions to modify the `config.toml` file at runtime. These functions use a global mutex `configMu` to ensure thread safety [config/config.go:81]().

| Function | Persistence Trigger | Code Reference |
|----------|---------------------|----------------|
| `SaveActiveProvider` | Switching active LLM provider | [config/config.go:323-347]() |
| `AddCommand` / `RemoveCommand` | Adding/Removing slash commands | [config/config.go:485-537]() |
| `SaveLanguage` | Changing bot language | [config/config.go:446-462]() |
| `AddProviderToConfig` | Adding a new API provider | [config/config.go:350-382]() |

Changes are saved using `saveConfig(cfg)`, which performs an atomic write by creating a temporary file and renaming it to `ConfigPath` [config/config.go:420-443]().

**Sources**: [config/config.go:80-537]()

## Summary

The configuration system is designed for high-density operation where a single `cc-connect` process manages multiple codebases and messaging platforms.

- **Isolation**: Each project in the config is instantiated as a separate `core.Engine` [cmd/cc-connect/main.go:193-255]().
- **Security**: Includes `run_as_user` for OS-level sandboxing of agents [config.example.toml:109-148]().
- **Persistence**: Runtime changes to providers, models, and commands are automatically flushed back to `config.toml` [config/config.go:420-443]().

For detailed reference, see:
- [Configuration File Reference](#2.1)
- [Project Configuration](#2.2)
- [API Provider Management](#2.3)
- [Runtime Configuration Updates](#2.4)

**Sources**: [cmd/cc-connect/main.go:193-255](), [config/config.go:86-137]()

---

# Page: Configuration File Reference

# Configuration File Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)

</details>



This page is a complete field-by-field reference for every setting in `config.toml`. It covers all global fields, every `[projects.agent.options]` key for each agent type, all `[[projects.agent.providers]]` fields, and all `[projects.platforms.options]` fields for each platform type.

For how the config file is located at startup and the broader project structure concept, see [Configuration](). For a deeper explanation of the provider system and runtime switching, see [2.3. API Provider Management]().

---

## Config File Structure

The file is parsed by `config.Load()` into the `Config` struct [config/config.go:85-119](). All platform and agent options are consumed as `map[string]any` by each adapter's `New()` constructor.

**Config struct hierarchy — TOML sections mapped to Go types**

```mermaid
graph TD
    configtoml["config.toml"]
    Config["Config (config/config.go)"]
    LogConfig["LogConfig ([log])"]
    DisplayConfig["DisplayConfig ([display])"]
    SpeechConfig["SpeechConfig ([speech])"]
    OpenAIBlock["SpeechConfig.OpenAI ([speech.openai])"]
    GroqBlock["SpeechConfig.Groq ([speech.groq])"]
    ProjectConfig["ProjectConfig ([[projects]] array)"]
    AgentConfig["AgentConfig ([projects.agent])"]
    AgentOptions["AgentConfig.Options ([projects.agent.options])"]
    ProviderConfig["ProviderConfig ([[projects.agent.providers]] array)"]
    PlatformConfig["PlatformConfig ([[projects.platforms]] array)"]
    PlatformOptions["PlatformConfig.Options ([projects.platforms.options])"]
    ManagementConfig["ManagementConfig ([management])"]

    configtoml --> Config
    Config --> LogConfig
    Config --> DisplayConfig
    Config --> SpeechConfig
    SpeechConfig --> OpenAIBlock
    SpeechConfig --> GroqBlock
    Config --> ProjectConfig
    Config --> ManagementConfig
    ProjectConfig --> AgentConfig
    AgentConfig --> AgentOptions
    AgentConfig --> ProviderConfig
    ProjectConfig --> PlatformConfig
    PlatformConfig --> PlatformOptions
```
Sources: [config/config.go:85-119](), [config/config.go:159-245]()

---

## Global Fields

These fields appear at the top level of `config.toml`, outside of any `[[projects]]` block.

| Field | Type | Default | Description |
|---|---|---|---|
| `language` | string | `""` (auto) | Bot message language. `"en"`, `"zh"`. Empty enables auto-detection [config/config.go:99](). |
| `data_dir` | string | `~/.cc-connect` | Directory for session history and state JSON files [config/config.go:87](). |
| `attachment_send` | string | `"on"` | Global switch for `cc-connect send --image/--file`. Set to `"off"` to block IM attachments [config/config.go:88](). |
| `max_attachment_size_mb` | int | `50` | Per-file size limit in MiB. Overridden by `CC_MAX_ATTACHMENT_SIZE_MB` [config/config.go:136](), [cmd/cc-connect/main.go:181-192](). |
| `shell` | string | OS Default | Shell for `/shell`, cron, and hooks. Defaults to `sh` (Unix) or `powershell.exe` (Windows) [config/config.go:122-126](). |
| `shell_profile` | string | `""` | Command prepended to every shell command (e.g., `source ~/.zshrc`) [config/config.go:130](). |
| `idle_timeout_mins` | int | `120` | Max minutes between agent events before session is considered stuck [config/config.go:114](). |
| `workspace_idle_timeout_mins`| int | `15` | Global timeout for reaping idle multi-workspace pools [config/config.go:121](). |

Sources: [config/config.go:85-137](), [config.example.toml:17-60](), [cmd/cc-connect/main.go:181-192]()

---

## `[log]`

| Field | Type | Default | Description |
|---|---|---|---|
| `level` | string | `"info"` | Log verbosity: `"debug"`, `"info"`, `"warn"`, `"error"` [config/config.go:98](). |

Sources: [config/config.go:247-249](), [config.example.toml:61-62]()

---

## `[display]`

Controls truncation and visibility of intermediate messages sent to chat.

| Field | Type | Default | Description |
|---|---|---|---|
| `mode` | string | `"full"` | Display mode: `"full"`, `"compact"`, or `"quiet"` [config.example.toml:111-118](). |
| `thinking_messages` | bool | `true` | Whether to show thinking process [config/config.go:167](). |
| `thinking_max_len` | int | `300` | Max characters for thinking messages [config/config.go:168](). |
| `tool_messages` | bool | `true` | Whether to show tool progress messages [config/config.go:169](). |
| `tool_max_len` | int | `500` | Max characters for tool-use messages [config/config.go:170](). |
| `show_context_indicator` | bool | `true` | Show `[ctx: ~N%]` suffix on replies [config.example.toml:124](). |
| `reply_footer` | bool | `true` | Show status line at bottom of replies [config.example.toml:126](). |

Sources: [config/config.go:166-171](), [config.example.toml:111-130]()

---

## `[stream_preview]`

Controls real-time message updates as the agent streams output.

| Field | Type | Default | Description |
|---|---|---|---|
| `enabled` | bool | `true` | Enable/disable streaming preview [config/config.go:175](). |
| `interval_ms` | int | `1500` | Min milliseconds between updates [config/config.go:177](). |
| `min_delta_chars` | int | `30` | Min new characters before sending an update [config/config.go:178](). |
| `disabled_platforms`| array | `[]` | List of platform types to disable preview for [config/config.go:176](). |

Sources: [config/config.go:174-180](), [config.example.toml:159-165]()

---

## `[[projects]]`

Each entry binds one agent to one or more platforms.

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Unique project identifier [config/config.go:252](). |
| `mode` | string | No | `"default"` or `"multi-workspace"` [config/config.go:254](). |
| `base_dir` | string | No | Required for `multi-workspace` mode [config/config.go:255](). |
| `run_as_user` | string | No | Unix user to run agent under [config/config.go:256](). |
| `reset_on_idle_mins` | int | No | Auto-rotate to fresh session after inactivity. Default `0` (disabled) [cmd/cc-connect/main.go:48, 54-59](). |
| `admin_from` | string | No | User ID authorized for privileged commands like `/dir` [docs/usage.md:284](). |

Sources: [config/config.go:251-270](), [cmd/cc-connect/main.go:48-59](), [docs/usage.md:280-285]()

---

## `[projects.agent.options]` — by Agent Type

**Agent options availability across adapters**

```mermaid
graph LR
    subgraph "claudecode (agent/claudecode)"
        cc_work_dir["work_dir"]
        cc_mode["mode"]
        cc_model["model"]
        cc_provider["provider"]
        cc_allowed_tools["allowed_tools"]
    end

    subgraph "codex (agent/codex)"
        cx_work_dir["work_dir"]
        cx_mode["mode"]
        cx_model["model"]
        cx_provider["provider"]
    end

    subgraph "cursor (agent/cursor)"
        cur_work_dir["work_dir"]
        cur_mode["mode"]
        cur_model["model"]
        cur_cmd["cmd"]
    end
```

### `claudecode`
- `work_dir`: Project directory.
- `mode`: Permission mode (`"default"`, `"acceptEdits"`, `"auto"`, `"plan"`, `"bypassPermissions"`) [docs/usage.md:77-85]().
- `allowed_tools`: List of tools to pre-approve [docs/usage.md:126]().

### `codex`
- `mode`: Permission mode (`"suggest"`, `"auto-edit"`, `"full-auto"`, `"yolo"`) [docs/usage.md:87-94]().

### `cursor` / `gemini`
- `cmd`: Binary name on `$PATH` (default `"agent"` for cursor, `"gemini"` for gemini) [docs/usage.md:97-113]().

Sources: [docs/usage.md:73-134](), [config.example.toml:148-167]()

---

## `[[projects.agent.providers]]`

Defines named API credentials. Switched via `/provider` command.

| Field | Type | Description |
|---|---|---|
| `name` | string | Unique provider name [config/config.go:296](). |
| `api_key` | string | API key [config/config.go:297](). |
| `base_url` | string | API endpoint [config/config.go:298](). |
| `model` | string | Model name [config/config.go:299](). |
| `env` | map | Env vars for subprocess [config/config.go:303](). |

Sources: [config/config.go:295-305](), [docs/usage.md:143-183]()

---

## `[projects.platforms.options]` — by Platform Type

**Platform options fields at a glance**

```mermaid
graph TD
    subgraph "feishu"
        f1["app_id"]
        f2["app_secret"]
        f3["allow_from"]
    end
    subgraph "dingtalk"
        d1["client_id"]
        d2["client_secret"]
    end
    subgraph "telegram"
        t1["token"]
    end
    subgraph "wecom"
        w1["corp_id"]
        w2["corp_secret"]
        w3["agent_id"]
    end
```

- **Feishu**: `app_id`, `app_secret` (WebSocket mode) [config.example.toml:218-219]().
- **Telegram**: `token` [INSTALL.md:255]().
- **DingTalk**: `client_id`, `client_secret` (Stream mode) [INSTALL.md:238-239]().
- **WeCom**: `corp_id`, `corp_secret`, `agent_id` [INSTALL.md:283-285]().

Sources: [config.example.toml:213-285](), [INSTALL.md:213-300]()

---

## Validation Rules

The `Config.validate()` method ensures structural integrity:
1. At least one `[[projects]]` entry is required [config/config_test.go:22]().
2. Every project must have a `name`, `agent.type`, and at least one platform [config/config_test.go:31, 45, 57]().
3. `run_as_user` is rejected on Windows and must not be `root` [config/config.go:68-71]().
4. Dangerous environment variables (like `PATH`, `LD_PRELOAD`) are rejected in `run_as_env` [config/config.go:56-58]().
5. Multi-workspace mode requires `base_dir` and conflicts with agent `work_dir` [config/config_test.go:83, 98]().

Sources: [config/config_test.go:13-105](), [config/config.go:22-78]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [core/cuj_test.go](core/cuj_test.go)
- [core/multi_workspace_test.go](core/multi_workspace_test.go)
- [core/workspace_binding.go](core/workspace_binding.go)
- [core/workspace_binding_test.go](core/workspace_binding_test.go)

</details>



This page explains how to configure projects in cc-connect, including how to bind agents to messaging platforms, set project-specific options, and manage multiple isolated projects within a single cc-connect process.

For a complete reference of all configuration options and global settings, see [Configuration File Reference](#2.1). For details on configuring and switching LLM providers, see [API Provider Management](#2.3). For information on hot-reloading and runtime configuration updates, see [Runtime Configuration Updates](#2.4).

## Overview

cc-connect uses a **project-based architecture** where each `[[projects]]` entry in `config.toml` represents an independent code workspace with its own:

- **Agent**: One AI coding assistant (Claude Code, Codex, Gemini CLI, etc.) [config/config.go:172]()
- **Platforms**: One or more messaging platforms (Feishu, Telegram, Discord, etc.) [config/config.go:190-192]()
- **Session Manager**: Isolated conversation history stored separately per project [config/config.go:87]()
- **Engine**: Dedicated message router and orchestrator that binds the agent and platforms together [cmd/cc-connect/main.go:247-251]()

A single cc-connect process can manage multiple projects simultaneously, enabling workflows like dedicating one bot to backend development (Claude Code + Feishu) and another to frontend (Codex + Telegram) [config.example.toml:11-14]().

Sources: [config.example.toml:11-14](), [cmd/cc-connect/main.go:190-251](), [config/config.go:85-119]()

## Project Structure in TOML

Each project is defined as a `[[projects]]` table in `config.toml`:

```toml
[[projects]]
name = "my-backend"
quiet = true
disabled_commands = ["restart", "upgrade"]

[projects.agent]
type = "claudecode"

[projects.agent.options]
work_dir = "/path/to/backend"
mode = "default"
model = "claude-3-7-sonnet-20250219"

[[projects.platforms]]
type = "feishu"

[projects.platforms.options]
app_id = "your-feishu-app-id"
app_secret = "your-feishu-app-secret"

[[projects.platforms]]
type = "telegram"

[projects.platforms.options]
token = "your-telegram-bot-token"
```

### Project Components Mapping

```mermaid
graph TB
    subgraph "config.toml Structure"
        Project["[[projects]]<br/>name = 'my-backend'"]
        
        Agent["[projects.agent]<br/>type = 'claudecode'"]
        AgentOpts["[projects.agent.options]<br/>work_dir, mode, model"]
        
        Platform1["[[projects.platforms]]<br/>type = 'feishu'"]
        Platform1Opts["[projects.platforms.options]<br/>app_id, app_secret"]
        
        Platform2["[[projects.platforms]]<br/>type = 'telegram'"]
        Platform2Opts["[projects.platforms.options]<br/>token, allow_from"]
    end
    
    Project --> Agent
    Agent --> AgentOpts
    Project --> Platform1
    Platform1 --> Platform1Opts
    Project --> Platform2
    Platform2 --> Platform2Opts
    
    subgraph "Code Entity Space (Runtime)"
        Engine["core.Engine"]
        AgentObj["core.Agent interface"]
        PlatformA["core.Platform interface"]
        PlatformB["core.Platform interface"]
        SessionMgr["core.SessionManager"]
    end
    
    Project -.initialized_by.-> Engine
    Agent -.instantiates.-> AgentObj
    Platform1 -.instantiates.-> PlatformA
    Platform2 -.instantiates.-> PlatformB
    Project -.defines_scope_for.-> SessionMgr
    
    Engine --> AgentObj
    Engine --> PlatformA
    Engine --> PlatformB
    Engine --> SessionMgr
```

**Diagram: Project Configuration to Runtime Mapping**

Sources: [config.example.toml:11-14](), [config/config.go:170-192](), [cmd/cc-connect/main.go:190-251]()

## Project-Level Settings

### Basic Configuration

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | **Required.** Project identifier, used for session storage and API references [config/config.go:171]() |
| `quiet` | boolean | Override global quiet mode; suppresses thinking/tool progress messages [config/config.go:91]() |
| `disabled_commands` | string[] | List of slash commands to disable for this project [config/config.go:175]() |
| `run_as_user` | string | Unix user to run the agent process as (Linux/macOS only) [config/config.go:183]() |
| `run_as_env` | string[] | Environment variables to forward across the sudo boundary [config/config.go:184]() |

### Agent and Platform Binding

The `[projects.agent]` section specifies which AI coding agent to use. The `type` must match a registered agent adapter [config/config.go:172](). Platform-specific options (like `allow_from` for access control) are passed via the `options` map [config/config.go:190-192]().

Sources: [config/config.go:170-192](), [config.example.toml:103-130]()

## Multi-Workspace Mode

A project can be configured in `multi-workspace` mode, where a single engine dynamically maps different IM channels to subdirectories within a `base_dir` [config/config.go:176-180]().

- **Convention Match**: If a channel name matches a directory name under `base_dir`, it is automatically bound [core/multi_workspace_test.go:68-72]().
- **Workspace Binding Manager**: Mappings are persisted in a `bindings.json` file [core/workspace_binding.go:51-53]().
- **Shared Bindings**: Bindings can be marked as `shared` to apply across multiple projects [core/workspace_binding.go:12]().

### Workspace Resolution Logic

```mermaid
graph TD
    Start["Receive Message from ChannelID"]
    CheckCache["core.WorkspaceBindingManager.LookupEffective()"]
    Found["Use Existing Binding"]
    NotFound["Try Convention Match (Directory Name == Channel Name)"]
    DirExists["Create & Persist New Binding"]
    NoDir["Ask User to Bind via /bind"]

    Start --> CheckCache
    CheckCache -- "Hit" --> Found
    CheckCache -- "Miss" --> NotFound
    NotFound -- "Match" --> DirExists
    NotFound -- "No Match" --> NoDir
```

**Diagram: Multi-Workspace Directory Resolution**

Sources: [core/workspace_binding.go:176-187](), [core/multi_workspace_test.go:68-102](), [config/config.go:176-180]()

## OS-Level Isolation (`run_as_user`)

For enhanced security, projects can be configured to run their agent processes under a different Unix user using `run_as_user`. This provides file-system isolation from the main `cc-connect` process [config/config.go:64-78]().

### Security Constraints
- **Forbidden Users**: `root` and UID `0` are strictly prohibited [config/config.go:71-73]().
- **Dangerous Env Vars**: Variables like `LD_PRELOAD`, `PATH`, and `HOME` cannot be passed in `run_as_env` to prevent privilege escalation [config/config.go:41-52]().
- **Platform Support**: Supported only on Linux and macOS; blocked on Windows [config/config.go:68-70]().

Sources: [config/config.go:23-78](), [config/config_test.go:192-208]()

## Multi-Project Initialization

A single `cc-connect` process manages multiple projects with strict isolation. Each project gets its own `core.Engine` instance [cmd/cc-connect/main.go:190-251]().

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as cmd/cc-connect/main.go
    participant Cfg as config/config.go
    participant Engine as core.Engine
    participant SM as core.SessionManager
    
    Main->>Cfg: Load and Validate config.toml
    loop For each ProjectConfig in cfg.Projects
        Main->>Main: Resolve data_dir and session paths
        Main->>SM: NewSessionManager(path)
        Main->>Engine: NewEngine(agent, platforms, sessionMgr)
        Main->>Engine: Start()
    end
```

**Diagram: Multi-Project Startup Sequence**

Sources: [cmd/cc-connect/main.go:190-251](), [config/config.go:85-137](), [config/config_test.go:13-58]()

### Session and State Isolation
- **Data Directory**: Defaults to `~/.cc-connect` but can be overridden globally via `data_dir` [config/config.go:87]().
- **Idle Reset**: Projects can configure `reset_on_idle_mins` to start fresh sessions after inactivity, preventing "context drift" from stale chat history [cmd/cc-connect/main.go:38-48]().

Sources: [config/config.go:87](), [cmd/cc-connect/main.go:38-59](), [config.example.toml:37-40]()

---

# Page: API Provider Management

# API Provider Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/claudecode/claude_usage.go](agent/claudecode/claude_usage.go)
- [agent/claudecode/claude_usage_test.go](agent/claudecode/claude_usage_test.go)
- [agent/claudecode/provider_env_test.go](agent/claudecode/provider_env_test.go)
- [agent/claudecode/provider_integration_test.go](agent/claudecode/provider_integration_test.go)
- [agent/codex/provider_switch_test.go](agent/codex/provider_switch_test.go)
- [assets/sponsors/apikeyfun.png](assets/sponsors/apikeyfun.png)
- [assets/sponsors/camel_logo.png](assets/sponsors/camel_logo.png)
- [assets/sponsors/dragoncode.png](assets/sponsors/dragoncode.png)
- [assets/sponsors/youyunzhisuan.png](assets/sponsors/youyunzhisuan.png)
- [core/dir_history.go](core/dir_history.go)
- [core/provider_presets.go](core/provider_presets.go)
- [core/redact.go](core/redact.go)
- [provider-presets.json](provider-presets.json)
- [web/src/api/providers.ts](web/src/api/providers.ts)
- [web/src/pages/Providers/ProviderList.tsx](web/src/pages/Providers/ProviderList.tsx)

</details>



This page documents the configuration and management of LLM API providers in `cc-connect`. Providers enable you to use different AI service backends (Anthropic, OpenAI, AWS Bedrock, custom proxies, etc.) with your agents, and switch between them at runtime without restarting the system.

For agent-specific configuration, see [Agent Integrations](#5). For configuration file structure, see [Configuration File Reference](#2.1). For runtime configuration updates, see [Runtime Configuration Updates](#2.4).

---

## Provider Configuration Structure

Providers can be defined **globally** (shared across projects) or **per-project**. Global providers are defined in the top-level `[[providers]]` array and referenced by name within projects using `provider_refs`.

### Global Provider Configuration

Defining providers globally avoids duplicating API keys across multiple projects.

```toml
# Global Settings
[[providers]]
name = "anthropic"
api_key = "${ANTHROPIC_API_KEY}"
agent_types = ["claudecode"]

[[providers]]
name = "minimax"
api_key = "${MINIMAX_API_KEY}"
base_url = "https://api.minimax.io/anthropic"
model = "MiniMax-M3"
agent_types = ["claudecode"]

[[projects]]
name = "project-alpha"
provider_refs = ["anthropic", "minimax"]
```

**Provider Configuration Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Unique identifier for this provider |
| `api_key` | string | Conditional | API key or token. Supports `${VAR}` substitution |
| `base_url` | string | No | Custom API endpoint URL |
| `model` | string | No | Override the agent's default model when this provider is active |
| `thinking` | string | No | Set to `"disabled"` to force removal of thinking parameters for proxy compatibility |
| `agent_types`| string[] | No | Restrict provider to specific agents (e.g., `["claudecode"]`) |
| `env` | map | No | Additional environment variables (for Bedrock, Vertex, etc.) |

Sources: [provider-presets.json:42-59](), [agent/claudecode/provider_env_test.go:11-20](), [web/src/api/providers.ts:20-33]()

---

## Provider Presets

`cc-connect` supports fetching recommended provider configurations from a remote JSON file. This allows users to quickly add optimized configurations for various LLM vendors like Kimi, MiniMax, and Zhipu GLM.

### Remote Presets Architecture

The system fetches presets from GitHub or Gitee and caches them locally for 6 hours.

```mermaid
graph TD
    Engine["core.Engine"]
    Cache["core.presetsCache"]
    Remote["GitHub/Gitee<br/>provider-presets.json"]
    UI["Web Management UI"]

    UI -->|"FetchProviderPresets()"| Cache
    Cache -->|"If expired/empty"| Remote
    Cache --o|"Return JSON"| UI
```

**Implementation Details:**
- **Default URL:** `https://raw.githubusercontent.com/chenhg5/cc-connect/main/provider-presets.json` [core/provider_presets.go:14-14]()
- **Fallback:** Automatically switches to Gitee if GitHub is unreachable [core/provider_presets.go:15-15]()
- **TTL:** Presets are cached for 6 hours (`presetsCacheTTL`) [core/provider_presets.go:16-16]()
- **Agent Mapping:** Presets contain specific blocks for `claudecode`, `codex`, `opencode`, etc., ensuring the correct `base_url` and `wire_api` are used [provider-presets.json:14-31]()

Sources: [core/provider_presets.go:13-34](), [core/provider_presets.go:96-133](), [provider-presets.json:1-32]()

---

## Runtime Provider Switching

Providers can be switched at runtime via the Web UI, chat slash commands, or the CLI.

### Provider Switching Flow

The `core.Engine` coordinates with the `Agent` (if it implements `ProviderSwitcher`) to apply new credentials. For agents like `claudecode`, this involves regenerating environment variables.

```mermaid
sequenceDiagram
    participant User as "User (Web/Chat)"
    participant Engine as "core.Engine"
    participant Agent as "claudecode.Agent"
    participant Store as "ProjectStateStore"
    
    User->>Engine: /provider switch minimax
    Engine->>Agent: SetActiveProvider("minimax")
    Agent->>Agent: Update activeIdx & activeProvider
    Engine->>Store: Save active provider name
    
    Note over Agent: Next session uses providerEnvLocked()
```

### Bridge to Code: Provider Management

| System Name | Code Entity | Role |
| :--- | :--- | :--- |
| **Active Provider** | `Agent.activeIdx` | The index of the currently selected provider in the agent's internal list [agent/claudecode/provider_env_test.go:19-19]() |
| **Env Generator** | `Agent.providerEnvLocked()` | Generates the environment variables (e.g. `ANTHROPIC_BASE_URL`) for the active provider [agent/claudecode/provider_env_test.go:127-143]() |
| **Managed Flag** | `CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST` | Injected env var to tell Claude Code that the host is managing the provider [agent/claudecode/provider_env_test.go:30-32]() |
| **Preset Fetcher** | `core.FetchProviderPresets` | Handles remote fetching and JSON unmarshaling [core/provider_presets.go:92-94]() |

Sources: [agent/claudecode/provider_env_test.go:10-20](), [agent/claudecode/provider_env_test.go:176-184](), [core/provider_presets.go:91-95]()

---

## Thinking Parameter Management

Some third-party providers (e.g., SiliconFlow, DeepSeek proxies) do not support the `thinking` parameter used by newer Claude models. This can cause API errors (HTTP 400).

### Thinking Parameter Resolution

For Bedrock and other providers, `cc-connect` may rewrite the `base_url` to a local proxy to strip or modify these parameters.

```mermaid
graph TD
    Agent["claudecode.Agent"]
    Config["core.ProviderConfig"]
    Proxy["Local Proxy (127.0.0.1)"]
    
    Agent -->|"Check Thinking Param"| Config
    Config -->|"If thinking='disabled'"| Proxy
    Proxy -->|"Strip thinking params"| RemoteAPI["Upstream LLM API"]
```

### Configuration
In `config.toml` or via the Web UI, set `thinking = "disabled"` for the specific provider:
```toml
[[providers]]
name = "bedrock"
thinking = "disabled"
env = { "CLAUDE_CODE_USE_BEDROCK" = "1" }
```
When `thinking` is disabled for a Bedrock provider, `ANTHROPIC_BEDROCK_BASE_URL` is automatically pointed to a local proxy [agent/claudecode/provider_env_test.go:245-252]().

Sources: [agent/claudecode/provider_env_test.go:228-252](), [web/src/api/providers.ts:25-25]()

---

## Agent-Specific Provider Logic

### Claude Code Usage Probe
To fetch usage statistics, the agent runs a "probe" process. This process must also be aware of the active provider to correctly report usage for that specific account.

- **Env Injection:** The probe uses `usageProbeEnv()` which merges the current provider's environment variables [agent/claudecode/claude_usage.go:82-85]().
- **Managed Flag:** It ensures `CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST=1` is set so the CLI doesn't try to use its internal configuration [agent/claudecode/provider_env_test.go:30-32]().

### Codex Configuration
For the `codex` agent, provider management involves writing a local `config.toml` and `auth.json` to the `.codex` home directory.
- **Config Generation:** `ensureCodexProviderConfig` writes the `base_url` and `wire_api` [agent/codex/provider_switch_test.go:223-239]().
- **Auth Management:** `ensureCodexAuth` writes the `OPENAI_API_KEY` to the local auth store [agent/codex/provider_switch_test.go:241-255]().

Sources: [agent/claudecode/claude_usage.go:79-85](), [agent/codex/provider_switch_test.go:207-255]()

---

## Web Management UI

The Management UI provides a graphical interface for managing global providers and importing settings from legacy tools like `cc-switch`.

### Key UI Features
- **Provider List:** View and edit all global providers [web/src/pages/Providers/ProviderList.tsx:139-147]().
- **Presets Grid:** Browse and add providers from the remote recommended list. It supports adding from preset and automatically mapping agent-specific endpoints [web/src/pages/Providers/ProviderList.tsx:61-96]().
- **CC-Switch Import:** Automatically import provider configurations from an existing `cc-switch` installation [web/src/pages/Providers/ProviderList.tsx:111-113]().

Sources: [web/src/pages/Providers/ProviderList.tsx:17-118](), [web/src/api/providers.ts:77-101]()

---

# Page: Runtime Configuration Updates

# Runtime Configuration Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [core/projectstate.go](core/projectstate.go)
- [core/projectstate_test.go](core/projectstate_test.go)

</details>



This page documents how `cc-connect` handles configuration changes at runtime, including hot-reload of configuration files, persistence of runtime changes back to `config.toml`, and the role of the Management API in orchestrating these updates.

## Overview

`cc-connect` supports bidirectional configuration updates to ensure the system remains flexible without requiring frequent restarts:

1.  **Runtime → Config File (Persistence)**: Changes made through platform slash commands (e.g., `/provider`, `/model`) or the Management UI are automatically saved to `config.toml`.
2.  **Config File → Runtime (Hot-Reload)**: Manual edits to the `config.toml` file can be applied to active engines using the `/reload` command or the Management API.

Sources: [cmd/cc-connect/main.go:722-802](), [config/config.go:80-84]()

## Configuration State Management

The system manages configuration through a combination of global state in the `config` package and project-specific state in the `core.Engine`.

### Data Flow and Code Entities

The following diagram bridges the natural language concepts of "Updating Settings" to the specific Go entities and functions that handle them.

**Diagram: Configuration Update Data Flow**
```mermaid
graph TD
    subgraph "User Interface Space"
        Slash["Slash Commands (/provider, /model)"]
        WebUI["Web Management Dashboard"]
    end

    subgraph "Code Entity Space"
        Engine["core.Engine"]
        Mgmt["core.ManagementServer"]
        ConfigPkg["config package"]
        ProjectState["core.ProjectStateStore"]
    end

    subgraph "Persistence Space"
        ConfigToml["config.toml (Global/Project Config)"]
        StateJson["project_state.json (Overrides)"]
    end

    Slash -->|"Triggers Callback"| Engine
    WebUI -->|"REST API Call"| Mgmt
    
    Engine -->|"Calls"| ConfigPkg
    Mgmt -->|"Calls"| ConfigPkg
    
    ConfigPkg -->|"Atomic Write"| ConfigToml
    Engine -->|"Persists Overrides"| ProjectState
    ProjectState -->|"Saves"| StateJson
```
Sources: [config/config.go:80-84](), [core/projectstate.go:17-22](), [core/projectstate.go:112-116]()

## Runtime-Updatable vs. Restart-Required Settings

While many settings can be updated live, some core infrastructure settings require a process restart to take effect.

| Setting Category | Runtime Updatable | Requires Restart | Implementation Detail |
| :--- | :---: | :---: | :--- |
| **Providers** | ✓ | | Managed via `core.ProviderSwitcher` interface [cmd/cc-connect/main.go:765-779]() |
| **Project Settings** | ✓ | | Language, Admin IDs, Disabled Commands |
| **Display Config** | ✓ | | Truncation lengths for thinking/tool messages [cmd/cc-connect/main.go:744-753]() |
| **Banned Words** | ✓ | | Global message filtering list [cmd/cc-connect/main.go:795]() |
| **Agent Type** | | ✓ | Binary selection (e.g., `claudecode` vs `cursor`) |
| **Platform Config** | | ✓ | Token/API Key changes for Feishu/Telegram |
| **Network Ports** | | ✓ | Management API or Bridge listener ports [config/config.go:151-165]() |
| **OS Isolation** | | ✓ | `run_as_user` settings [config/config.go:64-78]() |

Sources: [cmd/cc-connect/main.go:722-802](), [config/config.go:86-137]()

## Persistence Mechanism

When settings are changed at runtime, `cc-connect` uses a callback-based system to ensure the changes are written back to the configuration file.

### Persistence Callbacks

The `core.Engine` does not have direct access to the `config` package's write logic. Instead, `main.go` wires specific functions into the engine during initialization.

*   **Project Settings**: `SetSaveProjectSettings` allows the Management API to update fields like `Language` and `AdminFrom`.
*   **Global Providers**: `SetUpdateGlobalProvider` handles changes to shared API keys and models.
*   **Provider Refs**: `SetSaveProviderRefs` manages which global providers are linked to a specific project.

### Atomic Write Process

To prevent file corruption, the `config` package performs atomic writes using a temporary file.

1.  **Locking**: The process acquires `config.configMu` to prevent concurrent writes [config/config.go:80-81]().
2.  **Temp File**: A temporary file is created in the same directory as `config.toml`.
3.  **Encoding**: The `Config` struct is marshaled to TOML and written to the temp file.
4.  **Rename**: The temp file is renamed to `config.toml`, which is an atomic operation on most filesystems.

Sources: [config/config.go:80-84](), [core/projectstate.go:118-135]()

## Management API Integration

The `core.ManagementServer` provides a structured way to update configuration via HTTP. It uses the `ProjectSettingsUpdate` struct to encapsulate changes.

**Diagram: Management API Update Flow**
```mermaid
sequenceDiagram
    participant UI as "Management UI"
    participant API as "core.ManagementServer"
    participant Engine as "core.Engine"
    participant Config as "config.toml"

    UI->>API: PATCH /api/v1/projects/:name (ProjectSettingsUpdate)
    API->>API: Validate Token
    API->>Engine: Apply runtime changes (Language, etc.)
    API->>API: Invoke saveProjectSettings callback
    API->>Config: Update config.toml via atomic write
    API-->>UI: 200 OK (restart_required: bool)
```
Sources: [config/config.go:112-112](), [core/projectstate.go:112-116]()

## Project State Persistence

Beyond `config.toml`, some runtime overrides (like the active working directory or session-specific models) are stored in a project-specific state file (`project_state.json`). This avoids polluting the main configuration file with transient or session-specific data.

*   **Location**: Managed by `core.ProjectStateStore` [core/projectstate.go:18-22]().
*   **Overrides**: The store tracks `WorkDirOverride`, `WorkspaceDirOverrides`, and `WorkspaceModelOverrides` [core/projectstate.go:11-15]().
*   **Storage**: Data is stored as indented JSON for human readability [core/projectstate.go:123-127]().

Sources: [core/projectstate.go:11-22](), [core/projectstate.go:123-135](), [core/projectstate_test.go:8-27]()

## Hot Reload

The hot-reload mechanism allows a user to manually edit `config.toml` and then signal the bot to refresh its internal state.

1.  **Trigger**: User sends `/reload` or calls `POST /api/v1/reload`.
2.  **Reload Logic**:
    *   Re-reads the file from disk using `config.Load(ConfigPath)`.
    *   Updates project-level `DisplayConfig` (thinking/tool message limits) [cmd/cc-connect/main.go:744-753]().
    *   Refreshes the `ProviderSwitcher` if the agent supports it [cmd/cc-connect/main.go:765-779]().
    *   Reloads custom commands and banned words [cmd/cc-connect/main.go:782-795]().
    *   Re-applies global API settings like `MaxAttachmentSizeMB` [cmd/cc-connect/main.go:756-760]().

Sources: [cmd/cc-connect/main.go:722-802](), [config/config.go:83-84]()

---

# Page: Core System

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [core/engine.go](core/engine.go)
- [core/engine_test.go](core/engine_test.go)
- [core/i18n.go](core/i18n.go)
- [core/interfaces.go](core/interfaces.go)
- [npm/package.json](npm/package.json)

</details>



## Purpose and Scope

The Core System is the central orchestration layer of cc-connect, implemented primarily in the `core` package. It provides the **Engine**, which acts as a message router and state manager that bridges messaging platforms with AI agent backends. The Engine coordinates all message processing, session lifecycle management, command dispatch, and cross-cutting concerns like internationalization, voice processing, and scheduled tasks. [core/engine.go:141-217]()

This page covers the architecture and key components of the core system. For detailed information about specific subsystems, see:
- [Engine and Message Routing](#3.1) — Deep dive into the Engine's message processing pipeline, filtering, rate limiting, and command dispatch.
- [Session Management](#3.2) — Explain SessionManager, session lifecycle, persistence, and how conversation state is maintained.
- [Command System](#3.3) — Document built-in commands, custom commands, skills, aliases, and command resolution logic.
- [Permission and Tool Authorization](#3.4) — Explain permission modes, interactive tool approval, and the pendingPermission mechanism.
- [Cron Scheduler](#3.5) — Document scheduled task configuration, execution, and integration with agents.
- [Relay System](#3.6) — Explain bot-to-bot communication, bindings, and cross-project message forwarding.
- [Internationalization](#3.7) — Document language detection, message translation, and the I18n subsystem.

---

## Engine Architecture

The `Engine` struct is the central orchestrator that manages all interactions between platforms (messaging services) and agents (AI backends). Each project defined in the configuration file gets its own Engine instance, enabling multi-project isolation within a single process. [core/engine.go:141-150]()

### Engine Structure

```mermaid
graph TB
    subgraph "Engine Instance [core/engine.go:141-231]"
        Engine["Engine struct"]
        
        subgraph "Core Components"
            Agent["agent Agent [core/engine.go:151]"]
            Platforms["platforms []Platform [core/engine.go:152]"]
            Sessions["sessions *SessionManager [core/engine.go:153]"]
            I18n["i18n *I18n [core/engine.go:156]"]
        end
        
        subgraph "State Management"
            InteractiveStates["interactiveStates map[string]*interactiveState [core/engine.go:230]"]
            InteractiveMu["interactiveMu sync.Mutex [core/engine.go:231]"]
            ProjectState["projectState *ProjectStateStore [core/engine.go:209]"]
        end
        
        subgraph "Command & Feature Registry"
            Commands["commands *CommandRegistry [core/engine.go:184]"]
            Skills["skills *SkillRegistry [core/engine.go:185]"]
            Aliases["aliases map[string]string [core/engine.go:186]"]
            CronScheduler["cronScheduler *CronScheduler [core/engine.go:181]"]
            RelayManager["relayManager *RelayManager [core/engine.go:204]"]
        end
        
        subgraph "Configuration & Control"
            Display["display DisplayCfg [core/engine.go:159]"]
            RateLimiter["rateLimiter *RateLimiter [core/engine.go:200]"]
            StreamPreview["streamPreview StreamPreviewCfg [core/engine.go:202]"]
            RestartNotify["pendingRestartNotify *RestartRequest [core/engine.go:131]"]
        end
    end
    
    Engine --> Agent
    Engine --> Platforms
    Engine --> Sessions
    Engine --> I18n
    Engine --> InteractiveStates
    Engine --> Commands
    Engine --> Skills
    Engine --> CronScheduler
    Engine --> RelayManager
```

**Sources:** [core/engine.go:131-231]()

The Engine coordinates several subsystems:
- **Agent/Platform Abstraction**: Uses interfaces to decouple the core logic from specific implementations like Claude Code or Telegram. [core/engine.go:151-152](), [core/interfaces.go:10-16]()
- **Persistence Callbacks**: Uses function fields (e.g., `providerSaveFunc`, `commandSaveAddFunc`) to persist runtime changes (like switching models or adding commands) back to the configuration file. [core/engine.go:164-190]()
- **State Persistence**: The `ProjectStateStore` handles runtime state that must survive restarts, while `SessionManager` handles conversation history. [core/engine.go:209](), [core/session.go:208]()
- **Restart Management**: Handles post-restart notifications by queuing requests until platforms are ready. [core/engine.go:141-165]()

---

## Message Processing Pipeline

When a user sends a message, it is received by a platform adapter and passed to the Engine. The Engine then routes it through filters, command resolvers, and finally to the active agent session.

### Message Flow: Platform to Agent

```mermaid
sequenceDiagram
    participant User
    participant Platform["Platform Interface [core/interfaces.go:10]"]
    participant handleMessage["Engine.handleMessage() [core/engine.go:570]"]
    participant Filters["RateLimit/Banned/Alias"]
    participant handleCommand["Engine.handleCommand() [core/engine.go:781]"]
    participant processInteractive["Engine.processInteractiveMessage() [core/engine.go:951]"]
    participant Agent["Agent Session [core/interfaces.go:52]"]
    
    User->>Platform: Send message
    Platform->>handleMessage: handleMessage(p, msg)
    
    handleMessage->>Filters: resolveAlias() [core/engine.go:630]
    handleMessage->>Filters: rateLimiter.Allow() [core/engine.go:664]
    
    alt Is Slash Command
        handleMessage->>handleCommand: handleCommand()
        handleCommand-->>User: Execute built-in/custom cmd
    else Regular Message
        handleMessage->>processInteractive: processInteractiveMessage()
        processInteractive->>Agent: agentSession.Send() [core/engine.go:1087]
        
        loop Event Loop [core/engine.go:1218]
            Agent->>processInteractive: Event (Thinking/Text/Tool)
            processInteractive->>Platform: p.Send() / p.Reply()
        end
    end
```

**Sources:** [core/engine.go:570-664](), [core/engine.go:781-800](), [core/engine.go:951-1218](), [core/interfaces.go:10-16]()

---

## Session Management and Persistence

The Engine distinguishes between the long-term conversation record (`Session`) and the short-term runtime process (`interactiveState`).

- **Session**: Persisted in `sessions.json`. Tracks metadata like the `AgentSessionID`, custom names, and message history. [core/session.go:18-30]()
- **SessionManager**: Manages the mapping between platform users and their active/past sessions. It handles schema migrations and thread-safe persistence. [core/session.go:208-223]()
- **Interactive State**: Volatile in-memory state representing a live connection to an agent subprocess. It tracks things like pending tool permissions and whether the session is currently "busy". [core/engine.go:224-231]()

### Session Locking and Turn Hardening

To prevent race conditions where a user sends a second message while the agent is still processing the first, the Engine utilizes a `TryLock` mechanism. [core/session.go:32-40]()

New in v1.3.3 is the `max_turn_time_mins` cap, which prevents long-running bash or test commands from locking a session indefinitely by implementing a two-phase shutdown (soft-stop followed by force-kill). [CHANGELOG.md:40-42](), [changelogs/v1.3.3.md:26-28]()

```mermaid
graph LR
    subgraph "Session Lock [core/session.go:32]"
        TryLock["session.TryLock()"]
        Busy["busy = true"]
        Unlock["session.Unlock()"]
    end
    
    Msg["Incoming Message"] --> TryLock
    TryLock -->|Success| Process["Process Message"]
    TryLock -->|Fail| Reject["Reply: 'Previous message processing'"]
    Process --> Unlock
```

**Sources:** [core/session.go:32-57](), [core/engine.go:983-987](), [changelogs/v1.3.3.md:26-28]()

---

## Cross-Cutting Subsystems

The Core package provides several integrated services that the Engine uses to enhance agent capabilities:

| Subsystem | Responsibility | Key Entity |
| :--- | :--- | :--- |
| **I18n** | Detects user language and translates system prompts. | `core.I18n` [core/i18n.go:27]() |
| **Cron / Timer** | Executes scheduled tasks (recurring) or one-shot delayed tasks. | `core.CronScheduler` [core/engine.go:181]() |
| **Relay** | Allows projects to forward messages to each other or external bots. | `core.RelayManager` [core/engine.go:204]() |
| **Rate Limiter** | Prevents API abuse by limiting messages per user/session window. | `core.RateLimiter` [core/engine.go:200]() |
| **Command Registry** | Resolves slash commands to built-in Go functions or custom scripts. | `core.CommandRegistry` [core/engine.go:184]() |
| **Voice (STT/TTS)** | Handles audio/video native media and agent-driven TTS. | `core.Engine` [CHANGELOG.md:100-105]() |

---

## Summary of Core Entities

| Entity | Role | Source |
| :--- | :--- | :--- |
| `Engine` | Central project orchestrator. | [core/engine.go:149]() |
| `Platform` | Interface for messaging adapters (Feishu, Telegram). | [core/interfaces.go:10]() |
| `Agent` | Interface for AI backends (Claude Code, Pi). | [core/interfaces.go:51]() |
| `SessionManager` | Handles conversation history and multi-session logic. | [core/session.go:208]() |
| `interactiveState` | Tracks live agent subprocesses and pending permissions. | [core/engine.go:224]() |
| `RestartRequest` | Persistence struct for post-restart notifications. | [core/engine.go:99]() |

For implementation details on how messages are routed, proceed to **[Engine and Message Routing](#3.1)**.

---

# Page: Engine and Message Routing

# Engine and Message Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/engine.go](core/engine.go)
- [core/engine_test.go](core/engine_test.go)
- [core/i18n.go](core/i18n.go)
- [core/interfaces.go](core/interfaces.go)
- [core/markdown.go](core/markdown.go)
- [core/markdown_test.go](core/markdown_test.go)
- [core/ratelimit.go](core/ratelimit.go)
- [core/ratelimit_test.go](core/ratelimit_test.go)

</details>



This page covers the `Engine` struct in `core/engine.go`: its initialization, the message dispatch pipeline, the `interactiveState` lifecycle for tracking running agent sessions, message filtering (rate limiting, banned words), and the `Start`/`Stop` lifecycle.

---

## Overview

One `Engine` instance is created per project defined in the configuration. It serves as the central orchestrator, owning a single `Agent`, one or more `Platform` adapters, a `SessionManager`, an `I18n` instance, and optional schedulers. Its job is to:

1.  Accept `Message` events from every platform it manages.
2.  Filter messages via rate limiting and banned word checks.
3.  Route each message to either a slash command handler or the AI agent.
4.  Track live agent subprocess states per session key via `interactiveState`.
5.  Surface permission requests and relay responses back to the agent.
6.  Forward agent output back to the originating platform, handling splitting and throttling.

Sources: [core/engine.go:149-218](), [core/engine.go:240-275]()

---

## The `Engine` Struct

The `Engine` is the core entity that wires together the platform interfaces and agent logic.

```go
// core/engine.go
type Engine struct {
	name                  string
	agent                 Agent
	platforms             []Platform
	sessions              *SessionManager
	ctx                   context.Context
	cancel                context.CancelFunc
	i18n                  *I18n
	rateLimiter           *RateLimiter
	outgoingRL            *OutgoingRateLimiter
	bannedWords           []string
	interactiveStates     map[string]*interactiveState
	cronScheduler         *CronScheduler
    // ...
}
```
[core/engine.go:149-218]()

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `name` | `string` | Project name from config; used in logs and cron binding. |
| `agent` | `Agent` | The AI agent adapter (e.g., `claudecode`, `gemini`). |
| `platforms` | `[]Platform` | All chat platform adapters (e.g., `Telegram`, `Feishu`) for this project. |
| `rateLimiter` | `*RateLimiter` | Per-session inbound message rate limiting. |
| `outgoingRL` | `*OutgoingRateLimiter` | Per-platform token-bucket throttling for replies. |
| `bannedWords` | `[]string` | List of regex or strings to block in inbound messages. |
| `interactiveStates` | `map[string]*interactiveState` | Live agent subprocess state per session key. |

Sources: [core/engine.go:149-218]()

---

## Initialization: `NewEngine`

`NewEngine` constructs the engine with a cancellable context, wires a `SessionManager` and `I18n`, and sets default `DisplayCfg` values. It also initializes the inbound `RateLimiter` and the `OutgoingRateLimiter` for platform throttling.

**Title: Engine initialization and dependency wiring**

```mermaid
sequenceDiagram
    participant "main.go" as main
    participant "core.NewEngine" as NE
    participant "NewSessionManager" as NSM
    participant "NewRateLimiter" as RL
    participant "NewOutgoingRateLimiter" as ORL

    main->>NE: "NewEngine(name, agent, platforms, sessionFile, lang)"
    NE->>NSM: "NewSessionManager(sessionStorePath)"
    NE->>RL: "NewRateLimiter(max, window)"
    NE->>ORL: "NewOutgoingRateLimiter(defaults, overrides)"
    NE-->>main: "*Engine"
    main->>NE: "SetDisplayConfig(dcfg)"
    main->>NE: "SetBannedWords(words)"
```

Sources: [core/engine.go:149-186](), [core/ratelimit.go:26-37](), [core/engine.go:61-65]()

---

## Message Routing: `handleMessage`

`handleMessage` is the `MessageHandler` registered with every platform. It is the single entry point for all incoming messages.

**Title: handleMessage dispatch pipeline**

```mermaid
flowchart TD
    IN["Platform calls handleMessage(p, msg)"]
    BANNED{"Content contains\nbanned words?"}
    RL{"RateLimiter.Allow\n(sessionKey)?"}
    VOICE{"msg.Audio != nil?"}
    CMD{"content starts\nwith '/'?"}
    PERM{"handlePendingPermission\nreturns true?"}
    LOCK{"session.TryLock()\nsucceeds?"}
    BUSY["reply: MsgPreviousProcessing"]
    INTERACTIVE["go processInteractiveMessage(p, msg, session)"]

    IN --> BANNED
    BANNED -- "yes" --> DROP["return (silent drop)"]
    BANNED -- "no" --> RL
    RL -- "no" --> DROP
    RL -- "yes" --> VOICE
    VOICE -- "yes" --> VOICE_HANDLER["handleVoiceMessage(p, msg)"]
    VOICE -- "no" --> CMD
    CMD -- "yes (no images)" --> CMDFN["handleCommand(p, msg, content)"]
    CMD -- "no" --> PERM
    PERM -- "yes" --> DONE["return"]
    PERM -- "no" --> LOCK
    LOCK -- "no" --> BUSY
    LOCK -- "yes" --> INTERACTIVE
```

### Filtering and Rate Limiting
-   **Banned Words**: Messages containing strings or matching regex in `e.bannedWords` are silently dropped. [core/engine.go:440-465]()
-   **Inbound Rate Limiting**: The `RateLimiter` tracks message timestamps per session key using a sliding window. If the limit is exceeded, `Allow(key)` returns false and the message is dropped. [core/ratelimit.go:52-82](), [core/engine.go:470-475]()
-   **Outgoing Throttling**: Before sending any message to a platform, `waitOutgoing` is called, which ensures the engine respects platform-specific API limits via `OutgoingRateLimiter`. [core/engine.go:2050-2060]()

Sources: [core/engine.go:440-475](), [core/ratelimit.go:8-37]()

---

## Interactive State and Permission Handling

Each active agent session is tracked by an `interactiveState` stored in `interactiveStates`, keyed by `sessionKey`.

```go
type interactiveState struct {
	agentSession   AgentSession
	platform       Platform
	replyCtx       any
	mu             sync.Mutex
	pending        *pendingPermission
	approveAll     bool
	quiet          bool
    // ...
}
```
Sources: [core/engine.go:222-238]()

### Permission Flow
When an agent requests a sensitive tool (e.g., shell execution), the engine:
1.  Creates a `pendingPermission` object. [core/engine.go:550-565]()
2.  Sends a localized prompt (e.g., `MsgPermissionPrompt`) to the user. [core/engine.go:570-580]()
3.  Blocks the event loop on `pending.Resolved`. [core/engine.go:585-595]()
4.  The user's next message is intercepted by `handlePendingPermission`. If it contains an approval keyword (e.g., "yes", "ok"), the permission is granted. [core/engine.go:850-880]()

Sources: [core/engine.go:550-595](), [core/engine.go:850-880]()

---

## Event Processing Loop: `processInteractiveEvents`

Once a message is sent to the agent, the engine enters an event loop to handle the stream of responses from `AgentSession.Events()`.

**Title: Event handling and message splitting**

```mermaid
flowchart TD
    EV["AgentSession.Events()"]
    THINK["EventThinking → preview (truncated)"]
    TOOL["EventToolUse → progress (truncated)"]
    TEXT["EventText → buffer textParts"]
    RES["EventResult → final response"]
    
    EV --> THINK
    EV --> TOOL
    EV --> TEXT
    EV --> RES
    
    RES --> SPLIT["splitMessage (maxPlatformMessageLen)"]
    SPLIT --> WAIT["waitOutgoing (Throttling)"]
    WAIT --> SEND["Platform.Send / Platform.Reply"]
```

The `splitMessage` function ensures that long AI responses are broken into chunks ≤ `maxPlatformMessageLen` (4000 bytes) to comply with platform limits, preferring to split at newline characters.

Sources: [core/engine.go:30](), [core/engine.go:1200-1250]()

---

## Key Lifecycle Methods

### `Start()`
Initializes all platforms. For each platform, it registers the `handleMessage` callback and, if supported, registers slash commands with the platform's native menu (e.g., Telegram Bot Commands).
[core/engine.go:240-275]()

### `Stop()`
Performs a graceful shutdown:
1.  Cancels the engine context.
2.  Stops the `RateLimiter` cleanup loop. [core/ratelimit.go:41-48]()
3.  Closes all active `AgentSession` subprocesses.
4.  Calls `Stop()` on every platform.
[core/engine.go:277-310]()

---

## Internationalization (I18n)

The engine uses the `I18n` subsystem to handle multi-language support.

-   **Auto-detection**: If a project is set to `LangAuto`, the engine calls `DetectLanguage` on user messages, identifying scripts like Chinese, Japanese, or Spanish. [core/i18n.go:44-59](), [core/i18n.go:90-120]()
-   **Message Translation**: The `e.i18n.T(key)` method returns the localized string for a given `MsgKey` based on the detected or configured language. [core/i18n.go:230-260]()
-   **Markdown Stripping**: For platforms that do not support Markdown, `StripMarkdown` is used to clean the text, specifically preserving underscore-based identifiers (like `snake_case`) while removing asterisk-based formatting. [core/markdown.go:32-60]()

Sources: [core/i18n.go:1-133](), [core/markdown.go:1-60]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [core/atomicwrite.go](core/atomicwrite.go)
- [core/atomicwrite_test.go](core/atomicwrite_test.go)
- [core/command_test.go](core/command_test.go)
- [core/cuj_test.go](core/cuj_test.go)
- [core/dedup.go](core/dedup.go)
- [core/dedup_test.go](core/dedup_test.go)
- [core/multi_workspace_test.go](core/multi_workspace_test.go)
- [core/reference_render_test.go](core/reference_render_test.go)
- [core/session.go](core/session.go)
- [core/session_test.go](core/session_test.go)
- [core/skill.go](core/skill.go)
- [core/skill_test.go](core/skill_test.go)
- [core/workspace_binding.go](core/workspace_binding.go)
- [core/workspace_binding_test.go](core/workspace_binding_test.go)
- [core/workspace_state.go](core/workspace_state.go)
- [core/workspace_state_test.go](core/workspace_state_test.go)

</details>



This page documents the `SessionManager` and `Session` types defined in [core/session.go](), which provide per-user session tracking, concurrency safety, conversation history, and disk persistence for the cc-connect engine. For the Engine's overall message dispatch and how it calls into `SessionManager`, see **3.1 Engine and Message Routing**.

---

## Overview

Each connected user (identified by a **session key** derived from their platform and user identity) may have one or more named **sessions**. Each session tracks:

- A link to the underlying AI agent's conversation (`AgentSessionID`)
- A local message history log
- A busy/lock flag that prevents concurrent agent invocations
- The active provider used for the session turn

The `SessionManager` maintains all sessions and knows which session is **active** for each user key. It can persist and reload this state from a JSON file on disk.

---

## Core Data Structures

### Session

The `Session` struct [core/session.go:20-45]() represents one conversation between a user and the agent.

| Field | Type | Persisted | Description |
|---|---|---|---|
| `ID` | `string` | ✅ | Auto-generated monotonic ID (`s1`, `s2`, …) |
| `Name` | `string` | ✅ | Human-readable name, set via `/new` |
| `AgentSessionID` | `string` | ✅ | The agent backend's session ID (e.g. Claude's `--resume` ID) |
| `AgentType` | `string` | ✅ | Type of agent used (e.g., `claudecode`) |
| `ActiveProvider` | `string` | ✅ | The provider active during the last turn [core/session.go:32]() |
| `PastAgentSessionIDs`| `[]string` | ✅ | History of IDs used in this session to maintain ownership tracking |
| `History` | `[]HistoryEntry` | ✅ | Local copy of conversation turns |
| `CreatedAt` | `time.Time` | ✅ | Creation timestamp |
| `UpdatedAt` | `time.Time` | ✅ | Updated on `Unlock` [core/session.go:78]() |
| `LastUserActivity` | `time.Time` | ✅ | Recorded only on real incoming user messages [core/session.go:41]() |
| `mu` | `sync.Mutex` | ❌ | Guards `busy` and history mutations |
| `busy` | `bool` | ❌ | True while the agent is processing a turn |

### SessionManager

The `SessionManager` struct [core/session.go:332-348]() holds the complete session store for one project.

| Field | Type | Description |
|---|---|---|
| `sessions` | `map[string]*Session` | All sessions, keyed by session ID |
| `activeSession` | `map[string]string` | Maps user key → active session ID |
| `userSessions` | `map[string][]string` | Maps user key → ordered list of session IDs |
| `sessionNames` | `map[string]string` | Maps agent session ID → custom name |
| `userMeta` | `map[string]*UserMeta` | Maps sessionKey → display info (user/chat names) |
| `counter` | `int64` | Monotonic counter for generating session IDs |
| `storePath` | `string` | Path to JSON persistence file; empty disables persistence |

Sources: [core/session.go:20-45](), [core/session.go:332-348]()

---

## Session Key Format

The **user key** (also called `sessionKey`) is a string generated by each platform adapter. It encodes enough information to uniquely identify a user within a platform. The format is typically:

```
<platform_name>:<platform-specific-chat-id>:<platform-specific-user-id>
```

For example, a Feishu user might have a key like `feishu:oc_123:ou_456`. This key is what `SessionManager` uses as the `userKey` parameter throughout its API.

Sources: [core/session.go:367-368](), [core/session.go:383-384]()

---

## Session Lifecycle

The lifecycle is managed through the `SessionManager`, which ensures users always have an active context.

**Session lifecycle: creation, management, and cleanup**

```mermaid
stateDiagram-v2
    [*] --> "No Session"
    "No Session" --> "Session active (idle)": "GetOrCreateActive() [core/session.go:367]"
    "Session active (idle)" --> "Session locked (busy)": "TryLock() == true [core/session.go:47]"
    "Session locked (busy)" --> "Session active (idle)": "Unlock() [core/session.go:65]"
    "Session active (idle)" --> "New session": "NewSession() [core/session.go:383]"
    "Session active (idle)" --> "Side session": "NewSideSession() [core/session.go:400]"
    "Side session" --> "Session active (idle)": "Used for one-off runs (e.g. Cron)"
```

### Side Sessions
The `NewSideSession` method [core/session.go:400-415]() registers a new session without changing the user's current `activeSession`. This is used for isolated runs like cron jobs with `session_mode=new_per_run`, ensuring automated tasks don't disrupt the user's manual chat history.

Sources: [core/session.go:367-415]()

---

## Concurrency Model: TryLock / Unlock

The `Session` type enforces a **single-active-turn** invariant using a non-blocking lock.

**How TryLock/Unlock gates agent invocations**

```mermaid
sequenceDiagram
    participant "Platform" as "core.Platform"
    participant "Engine" as "core.Engine"
    participant "Session" as "core.Session"
    participant "Agent" as "core.Agent"

    "core.Platform"->>"core.Engine": "incoming message"
    "core.Engine"->>"core.Session": "GetOrCreateActive(userKey) [core/session.go:367]"
    "core.Engine"->>"core.Session": "TryLock() [core/session.go:47]"
    alt "busy == false"
        "core.Session"-->>"core.Engine": "true (lock acquired)"
        "core.Engine"->>"core.Agent": "StartSession() / Send()"
        Note over "core.Agent": "agent processes turn"
        "core.Agent"-->>"core.Engine": "EventResult received"
        "core.Engine"->>"core.Session": "Unlock() [core/session.go:65]"
    else "busy == true"
        "core.Session"-->>"core.Engine": "false"
        "core.Engine"->>"core.Platform": "Reply: already processing"
    end
```

- `TryLock()` [core/session.go:47-55]() atomically checks and sets `busy`. Returns `false` immediately if already locked.
- `Unlock()` [core/session.go:65-67]() clears `busy` and updates `UpdatedAt`.

Sources: [core/session.go:47-67]()

---

## Agent Session ID Continuity

The `AgentSessionID` field bridges the internal `Session` to the external Agent's process state (e.g., a Claude Code session).

### The Continue Sentinel
The constant `ContinueSession` (`__continue__`) [core/session.go:17]() is a sentinel value. When passed to an agent, it signals the agent to resume the most recent available session rather than a specific ID.

**Important Persistence Rule**: The `ContinueSession` sentinel is never persisted to disk. The `Session.SetAgentSessionID` [core/session.go:191-202]() and `CompareAndSetAgentSessionID` [core/session.go:207-219]() methods explicitly filter it out or replace it to prevent broken resume logic on restart.

### Past ID Tracking
When an `AgentSessionID` is replaced (e.g., via `/new`), the old ID is moved to `PastAgentSessionIDs` via `recordPastAgentSessionID()` [core/session.go:95-105](). This allows the system to maintain a record of all agent sessions associated with a single cc-connect session.

Sources: [core/session.go:17](), [core/session.go:95-105](), [core/session.go:191-219]()

---

## Persistence and Snapshots

The `SessionManager` periodically flushes state to a JSON file.

**Persistence Data Flow**

```mermaid
flowchart TD
    subgraph "In-Memory (core.SessionManager)"
        S["sessions map [core/session.go:333]"]
        A["activeSession map [core/session.go:334]"]
        U["userSessions map [core/session.go:335]"]
        C["counter int64 [core/session.go:339]"]
    end

    subgraph "Serialization (core.sessionSnapshot)"
        Snap["sessionSnapshot struct [core/session.go:317]"]
    end

    Disk[/"sessions.json [core/session.go:340]"/]

    S & A & U & C -->|Marshal| Snap
    Snap -->|AtomicWriteFile| Disk
    Disk -->|Unmarshal| Snap
    Snap -->|Load| S & A & U & C
```

- `saveLocked()` [core/session.go:509-523]() performs the disk write using `AtomicWriteFile` [core/atomicwrite.go:11]().
- `load()` [core/session.go:525-542]() reads the file on startup. It includes a `stripContinueSessionSentinel` pass [core/session.go:221-227]() to clean up any erroneously persisted sentinels.
- Schema versioning is tracked via `snapshotVersion = 1` [core/session.go:314]().

Sources: [core/session.go:221-227](), [core/session.go:314-340](), [core/session.go:509-542](), [core/atomicwrite.go:11]()

---

## Workspace Contexts

In multi-project setups, sessions are often scoped to specific workspaces. The `workspacePool` [core/workspace_state.go:78-82]() manages these states.

- **Normalization**: Paths are normalized via `normalizeWorkspacePath` [core/workspace_state.go:14-24]() to resolve symlinks and trailing slashes, ensuring that `SessionManager` instances are correctly mapped to unique physical directories.
- **Turn Management**: The `workspaceState` tracks `activeTurns` [core/workspace_state.go:33]() via `BeginTurn()` [core/workspace_state.go:49-54]() and `EndTurn()` [core/workspace_state.go:56-63]().
- **Idle Reaping**: The pool automatically reaps idle workspaces [core/workspace_state.go:140-158]() based on `lastActivity` timestamps, provided they have no `activeTurns`.

Sources: [core/workspace_state.go:14-24](), [core/workspace_state.go:33](), [core/workspace_state.go:49-63](), [core/workspace_state.go:78-82](), [core/workspace_state.go:140-158]()

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/atomicwrite.go](core/atomicwrite.go)
- [core/atomicwrite_test.go](core/atomicwrite_test.go)
- [core/command.go](core/command.go)
- [core/command_test.go](core/command_test.go)
- [core/dedup.go](core/dedup.go)
- [core/dedup_test.go](core/dedup_test.go)
- [core/reference_render_test.go](core/reference_render_test.go)
- [core/skill.go](core/skill.go)
- [core/skill_test.go](core/skill_test.go)
- [core/workspace_state.go](core/workspace_state.go)
- [core/workspace_state_test.go](core/workspace_state_test.go)

</details>



The command system provides three layers of extensibility on top of built-in commands: **custom commands** (user-defined prompt templates or shell scripts), **skills** (auto-discovered from agent directories), and **aliases** (natural language triggers). All commands are dispatched through `Engine.handleCommand` in [core/engine.go:1315-1404]().

**System Architecture:**

```mermaid
graph TB
    subgraph "Command Sources"
        BuiltIn["Built-in Commands<br/>(builtinCommands array)"]
        Custom["Custom Commands<br/>(CommandRegistry)"]
        Skills["Skills<br/>(SkillRegistry)"]
        Aliases["Aliases<br/>(map[string]string)"]
    end
    
    subgraph "Resolution Pipeline"
        Input["User Input: /cmd args"]
        AliasResolve["resolveAlias()<br/>Replace alias with command"]
        SlashCheck{"Starts with '/'?"}
        Parse["Parse command & args"]
        BuiltInMatch["matchPrefix()<br/>Match built-in"]
        CustomMatch["commands.Resolve()"]
        SkillMatch["skills.Resolve()"]
    end
    
    subgraph "Execution"
        BuiltInHandler["Execute built-in<br/>(switch/case)"]
        CustomPrompt["Expand prompt template<br/>→ send to agent"]
        CustomExec["Execute shell command<br/>→ reply with output"]
        SkillExec["Execute skill<br/>→ send to agent"]
    end
    
    Input --> AliasResolve
    Aliases --> AliasResolve
    AliasResolve --> SlashCheck
    SlashCheck -- "yes" --> Parse
    SlashCheck -- "no" --> AgentFlow["→ processInteractiveMessage"]
    Parse --> BuiltInMatch
    BuiltIn --> BuiltInMatch
    BuiltInMatch -- "matched" --> BuiltInHandler
    BuiltInMatch -- "not found" --> CustomMatch
    Custom --> CustomMatch
    CustomMatch -- "matched" --> CustomCheck{"Has exec?"}
    CustomCheck -- "yes" --> CustomExec
    CustomCheck -- "no" --> CustomPrompt
    CustomMatch -- "not found" --> SkillMatch
    Skills --> SkillMatch
    SkillMatch -- "matched" --> SkillExec
    SkillMatch -- "not found" --> Fallback["Send as normal message<br/>to agent"]
```

Sources: [core/engine.go:166-169](), [core/engine.go:1224-1261](), [core/engine.go:1315-1404]()

---

## Command Dispatch Flow

When a message starts with `/` and has no image attachments, the engine routes it to `handleCommand` at [core/engine.go:609-614]().

**Message Routing Logic:**

```mermaid
flowchart TD
    A["handleMessage(p, msg)"] --> B{"msg.Audio != nil?"}
    B -- "yes" --> C["handleVoiceMessage()"]
    B -- "no" --> D["content = resolveAlias(content)"]
    D --> E{"len(Images)==0 AND\nHasPrefix(content, '/')?"}
    E -- "yes" --> F["if handleCommand(p, msg, content):<br/>return true"]
    F -- "command recognized" --> G["return (handled)"]
    F -- "command not recognized" --> H["→ fall through to agent"]
    E -- "no" --> I{"handlePendingPermission?"}
    I -- "true" --> J["return (permission handled)"]
    I -- "false" --> K["session.TryLock()"]
    K -- "ok" --> L["go processInteractiveMessage()"]
    K -- "fail" --> M["reply: MsgPreviousProcessing"]
```

The alias resolution happens **before** slash command detection at [core/engine.go:590](), allowing natural language triggers like `帮助` to expand to `/help`.

Sources: [core/engine.go:570-634](), [core/engine.go:546-568]()

---

## Command Resolution Logic

Commands are resolved in priority order:

1. **Exact match on built-in command** via `matchPrefix` — [core/engine.go:1263-1313]()
2. **Prefix match on built-in command** (shortest unique prefix)
3. **Custom command lookup** via `CommandRegistry.Resolve` — [core/command.go:82-135]()
4. **Skill lookup** via `SkillRegistry.Resolve` — [core/skill.go:45-53]()
5. **Fall through to agent** as a normal message (with "unknown command" notification)

**Built-in Command Matching (`matchPrefix`):**

The `builtinCommands` array at [core/engine.go:1224-1261]() defines canonical command IDs and their aliases. `matchPrefix` performs:
- **Exact match first:** `/h` → checks if any alias exactly equals `"h"` → no match
- **Prefix match:** `/h` → finds `"help"` starts with `"h"` → returns `"help"` (unambiguous)
- **Ambiguity detection:** `/c` → matches both `"current"` and `"cron"` → returns `""` (no match)

Example: `/comp` matches `/compress` uniquely; `/com` is ambiguous (could be `/compress` or `/commands`).

Sources: [core/engine.go:1263-1313](), [core/engine.go:1224-1261]()

---

## Custom Commands

Custom commands are user-defined prompt templates or shell scripts registered in `config.toml` or at runtime via `/commands add`. They are stored in `CommandRegistry` at [core/command.go:24-34]().

### Prompt Commands

A **prompt command** expands a template and sends it to the agent as if the user typed it. Placeholders are substituted with command arguments via `ExpandPrompt` [core/command.go:200-244]():

| Placeholder | Description |
|-------------|-------------|
| `{{1}}`, `{{2}}`, ... | Positional argument (1-indexed) |
| `{{1:default}}` | Positional argument with default value |
| `{{2*}}` | Argument 2 and all following arguments |
| `{{2*:default}}` | Same, with default if none provided |
| `{{args}}` | All arguments joined by space |
| `{{args:default}}` | All arguments, or default if none |

**Example from config.toml:**

```toml
[[commands]]
name = "review"
description = "Code review with focus area"
prompt = "Please review {{1}} focusing on: {{2*:code quality and potential bugs}}"
```

Usage: `/review src/main.go security issues` expands to:
```
Please review src/main.go focusing on: security issues
```

**Execution:** `executeCustomCommand` calls `ExpandPrompt` (defined in [core/command.go:200]()), acquires a session lock, and invokes `processInteractiveMessage`.

Sources: [core/command.go:14-21](), [core/command.go:200-244]()

### Exec Commands

An **exec command** runs a shell script and replies with the output. The `exec` field defines the shell command; placeholders work identically to prompt commands.

**Example from config.toml:**

```toml
[[commands]]
name = "push"
description = "Push to remote"
exec = "git push"

[[commands]]
name = "branch"
description = "Create and checkout new branch"
exec = "git checkout -b {{1}}"
work_dir = "/path/to/project"  # optional working directory override
```

Usage: `/branch feature/new-ui` executes `git checkout -b feature/new-ui`.

**Execution:** The engine runs the command using `exec.CommandContext`, captures combined stdout/stderr, and truncates output to 4000 chars (standard platform limit).

Sources: [core/command.go:14-21](), [core/engine.go:26]()

### Runtime Management: `/commands`

Commands can be added/removed at runtime via the `/commands` command. Management functions are implemented in [core/command.go:37-71]().

| Syntax | Description |
|--------|-------------|
| `/commands` | List all custom commands |
| `/commands list` | Same as above |
| `/commands add <name> <prompt...>` | Add a prompt command |
| `/commands addexec <name> <exec...>` | Add an exec command |
| `/commands del <name>` | Delete a command |

Additions are persisted via `Engine.commandSaveAddFunc` callback at [core/engine.go:174]().

Sources: [core/command.go:37-48](), [core/engine.go:174-175]()

---

## Skills

**Skills** are agent instructions discovered from directory structures. The `SkillRegistry` handles discovery and caching [core/skill.go:23-28]().

### Discovery Convention
Following the Claude Code CLI convention, the system only registers depth-1 layouts:
- `<root>/<skill-name>/SKILL.md` — **Registered** as a skill.
- `<root>/<skill-name>/assets/SKILL.md` — **Ignored** (treated as asset).

This prevents phantom slash commands from leaking into platform menus [core/skill.go:88-135]().

### Skill Resolution
Skills are resolved by name. Hyphens and underscores are treated as equivalent (e.g., `calendar_scheduler` matches `calendar-scheduler`) to accommodate platform-specific sanitization like Telegram's [core/skill.go:45-58]().

### Parsing SKILL.md
Skills support YAML frontmatter for metadata [core/skill.go:165-220]():
```markdown
---
name: "Visual Designer"
description: "Generates UI layouts"
---
Instruction content here...
```

Sources: [core/skill.go:13-19](), [core/skill.go:45-53](), [core/skill.go:88-135]()

---

## Aliases

**Aliases** map natural language triggers to commands. When a message's first word matches an alias, it is replaced with the target command **before** slash command detection at [core/engine.go:546-568]().

**Configuration in config.toml:**

```toml
[[aliases]]
name = "帮助"
command = "/help"

[[aliases]]
name = "新建"
command = "/new"
```

**Behavior:**
- User sends: `帮助` → replaced with `/help`
- User sends: `新建 my project` → replaced with `/new my project`

**Runtime Management:** Use `/alias add <name> <command>` and `/alias del <name>` to manage aliases at runtime. Changes are persisted via `aliasSaveAddFunc` [core/engine.go:189]().

Sources: [core/engine.go:186-190](), [core/engine.go:546-568]()

---

## Built-in Commands Reference

All built-in commands are defined in the `builtinCommands` array at [core/engine.go:1224-1261]() and dispatched via `handleCommand` at [core/engine.go:1315-1404]().

### Optional Interface Dependencies

Several commands require the `Agent` to implement optional interfaces:

| Command | Required Interface | Methods |
|---------|-------------------|---------|
| `/model` | `ModelSwitcher` | `AvailableModels(ctx)`, `GetModel()`, `SetModel(model)` |
| `/mode` | `ModeSwitcher` | `GetMode()`, `SetMode(mode)`, `PermissionModes()` |
| `/provider` | `ProviderSwitcher` | `GetActiveProvider()`, `ListProviders()`, `SetActiveProvider(name)` |
| `/memory` | `MemoryFileProvider` | `ProjectMemoryFile()`, `GlobalMemoryFile()` |
| `/allow` | `ToolAuthorizer` | `AddAllowedTools(tools...)`, `GetAllowedTools()` |

Sources: [core/engine.go:1224-1261](), [core/engine.go:1315-1404]()

---

### Session Management

#### `/new [name]`
Creates a new local session and tears down any active agent subprocess for the current session key. [core/engine.go:687-695]()

#### `/list` (alias: `/sessions`)
Lists sessions from the agent's session store. Calls `agent.ListSessions(ctx)` and formats results. [core/engine.go:698-742]()

#### `/switch <session_id_or_name>`
Switches the current session to a previously existing agent session. Supports numeric index, ID prefix, or name match via `matchSession`. [core/engine.go:1494-1534]()

---

### Agent Control

#### `/stop`
Stops any running agent execution for the current session. Terminates the subprocess and unblocks pending permissions. [core/engine.go:1147-1170]()

#### `/quiet [global]`
Toggles the `quiet` flag to suppress thinking and tool progress messages. [core/engine.go:2236-2276]()

#### `/status`
Shows a system overview including project name, agent type, platform status, and session details. [core/engine.go:796-878]()

#### `/shell <command>`
Executes a shell command in the agent's working directory. [core/engine.go:1587-1637]()

---

### Internationalization

#### `/lang [language]`
Views or changes the language used for engine response messages. [core/engine.go:1957-2001]()

Supported codes: `en`, `zh`, `zh-tw`, `ja`, `es`, `auto`.

Sources: [core/i18n.go:8-15](), [core/engine.go:1957-2001]()

---

### Configuration and Debugging

#### `/config [reload]`
Displays configuration or hot-reloads `config.toml` from disk via `configReloadFunc`. [core/engine.go:3472-3524]()

#### `/restart`
Gracefully restarts the cc-connect process. Sends a `RestartRequest` to `RestartCh` [core/engine.go:131]().

---

## Command Registration for Platforms

Platforms supporting command menus (e.g., Telegram) receive the list of available commands during startup. The engine collects built-in, custom, and skill commands via `GetAllCommands` [core/engine.go:2024-2090]().

**Registration Flow:**

```mermaid
sequenceDiagram
    participant Main
    participant Engine
    participant Platform as Platform<br/>(CommandRegistrar)
    participant API as Platform API
    
    Main->>Engine: Start()
    Engine->>Platform: Start(handleMessage)
    Engine->>Engine: GetAllCommands()
    Note over Engine: Collect built-in,<br/>custom, skills
    Engine->>Platform: RegisterCommands(commands)
    Platform->>API: setMyCommands(telegram)
    API-->>Platform: OK
```

Sources: [core/engine.go:2024-2090](), [core/engine.go:468-475]()

---

# Page: Permission and Tool Authorization

# Permission and Tool Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/timer.go](cmd/cc-connect/timer.go)
- [core/engine.go](core/engine.go)
- [core/engine_test.go](core/engine_test.go)
- [core/hooks.go](core/hooks.go)
- [core/hooks_test.go](core/hooks_test.go)
- [core/i18n.go](core/i18n.go)
- [core/interfaces.go](core/interfaces.go)
- [core/runas.go](core/runas.go)
- [core/runas_check.go](core/runas_check.go)
- [core/runas_check_test.go](core/runas_check_test.go)
- [core/runas_test.go](core/runas_test.go)
- [core/runas_windows.go](core/runas_windows.go)
- [core/timer.go](core/timer.go)
- [core/timer_test.go](core/timer_test.go)
- [core/webhook.go](core/webhook.go)
- [core/webhook_test.go](core/webhook_test.go)

</details>



This page documents how `cc-connect` manages permission requests from AI agents when they attempt to use tools (e.g., file editing, command execution). It covers permission modes, the interactive approval flow, session-level auto-approval, and tool authorization configuration.

---

## Permission Modes

`cc-connect` supports multiple permission strategies that control when the agent must request user approval before executing tool calls. These modes are configured per-agent and apply to all sessions using that agent.

### Supported Permission Modes

The Claude Code agent implements permission modes that map directly to the `claude` CLI's `--permission-mode` flag. The `normalizePermissionMode` function handles mapping user-friendly aliases to canonical CLI values.

| Mode | Key | Behavior | Use Case |
|------|-----|----------|----------|
| **Default** | `default` | Ask permission for every tool call | Maximum control, review every action |
| **Accept Edits** | `acceptEdits` | Auto-approve file edit tools (`Edit`, `Write`, `NotebookEdit`, `MultiEdit`), ask for others | Trust file changes, review commands |
| **Plan Mode** | `plan` | Agent plans only, no execution until approved | Review execution plan before running |
| **Auto** | `auto` | Claude's automatic permission classifier | Intelligent filtering |
| **Bypass Permissions** | `bypassPermissions` | Auto-approve everything (alias: `yolo`) | Full automation, no interruptions |
| **Don't Ask** | `dontAsk` | Silent mode for non-interactive use | Automated workflows |

Sources: [agent/claudecode/claudecode.go:30-36](), [agent/claudecode/claudecode.go:125-126](), [agent/claudecode/claudecode_test.go:132-162]()

### Configuration and Runtime Changes

Permission modes are configured in `config.toml` under the agent's `mode` field. Users can change the mode at runtime using the `/mode` slash command.

**Natural Language to Code Entity Space: Mode Configuration**

```mermaid
graph LR
    subgraph "Natural Language / UI"
        SlashCmd["/mode command"]
        TOML["config.toml [agent.mode]"]
    end

    subgraph "Code Entity Space"
        EngineCmd["Engine.handleModeCommand()<br/>core/engine.go:2166-2207"]
        AgentNew["claudecode.New()<br/>agent/claudecode/claudecode.go:106-189"]
        Normalize["normalizePermissionMode()<br/>agent/claudecode/claudecode_test.go:132-162"]
        ModeSwitcher["ModeSwitcher.SetMode()<br/>agent/claudecode/claudecode.go:436-441"]
    end

    TOML --> AgentNew
    AgentNew --> Normalize
    SlashCmd --> EngineCmd
    EngineCmd --> ModeSwitcher
    ModeSwitcher --> Normalize
```

Sources: [agent/claudecode/claudecode.go:106-189](), [agent/claudecode/claudecode.go:436-441](), [agent/claudecode/claudecode_test.go:132-162]()

---

## Interactive Permission Approval Flow

When an agent requires permission to execute a tool, `cc-connect` pauses the agent's execution and prompts the user for approval. This flow is handled by the `pendingPermission` mechanism in the `Engine`.

### The interactiveState and pendingPermission

Each interactive session can have at most one pending permission request at a time, stored in the `interactiveState` within the `Engine`.

```go
type interactiveState struct {
	agentSession AgentSession
	platform     Platform
	replyCtx     any
	mu           sync.Mutex
	pending      *pendingPermission // current permission request awaiting response
	approveAll   bool               // when true, auto-approve all future requests
	quiet        bool
	fromVoice    bool
}

type pendingPermission struct {
	RequestID    string         // unique ID for this permission request
	ToolName     string         // e.g. "Bash", "Edit"
	ToolInput    map[string]any // raw tool input parameters
	InputPreview string         // formatted preview for user display
	Resolved     chan struct{}  // closed when user responds
	resolveOnce  sync.Once
}
```

Sources: [core/engine.go:173-193]()

### Permission Request Flow

When the agent subprocess emits an `EventPermissionRequest` via its stdout (captured in `readLoop`), the `Engine` processes it.

**Code Entity Space: Permission Event Pipeline**

```mermaid
sequenceDiagram
    participant CLI as "claude CLI (stdio)"
    participant Session as "claudeSession.readLoop()<br/>agent/claudecode/session.go:204"
    participant Engine as "Engine.processInteractiveEvents()<br/>core/engine.go:951-1218"
    participant State as "interactiveState<br/>core/engine.go:173"
    participant User as "Messaging Platform"

    CLI->>Session: JSON event {type: "control_request"}
    Session->>Engine: EventPermissionRequest
    
    Engine->>State: Check approveAll
    alt approveAll is false
        Engine->>State: Store pendingPermission
        Engine->>User: Send I18n(MsgPermissionPrompt)
        Engine->>Engine: Wait for <-pending.Resolved
    else approveAll is true
        Engine->>Session: RespondPermission(allow)
    end
```

Sources: [agent/claudecode/session.go:204](), [core/engine.go:1071-1125](), [core/engine.go:173-193]()

### Response Recognition

The `Engine` recognizes user responses through language-specific pattern matching in `core/engine.go`.

| Intent | Pattern Matching Logic |
|--------|------------------------|
| **Allow** | `isAllowResponse(content)`: "yes", "ok", "y", "允许", "可以", "好" |
| **Deny** | `isDenyResponse(content)`: "no", "n", "reject", "拒绝", "不行" |
| **Allow All** | `isApproveAllResponse(content)`: "allow all", "允许所有", "全部允许" |

Sources: [core/engine.go:747-775]()

---

## Session-Level Auto-Approval

Users can enable auto-approval for the current session by responding with "allow all". Once enabled, the `approveAll` flag in `interactiveState` prevents future prompts for the duration of that session.

### Relationship to Permission Modes

Session-level auto-approval (`approveAll`) is distinct from the agent's `mode`:

- **Permission Mode**: Configured at the agent level (e.g., `acceptEdits`). Determines if the agent *asks* for permission.
- **approveAll Flag**: Managed at the session level in the `Engine`. Determines if `cc-connect` *auto-responds* to those asks.

If the agent is in `bypassPermissions` mode, it never emits `EventPermissionRequest`, so the `approveAll` flag is never checked.

Sources: [core/engine.go:1072-1083](), [agent/claudecode/claudecode.go:30-36]()

---

## OS-Level Isolation (run_as_user)

For enhanced security during tool execution, `cc-connect` supports spawning agent processes as a different Unix user. This is configured via the `run_as_user` project setting.

### Safety Checks

Before spawning a process as another user, `cc-connect` performs preflight checks to ensure the supervisor can transition to the target user and that the target user cannot escalate back to root.

| Check | Function | Purpose |
|-------|----------|---------|
| **Cheap Preflight** | `VerifyRunAsUserCheap` | Runs before every spawn; checks passwordless sudo to target and verifies target cannot escalate. |
| **Full Preflight** | `PreflightRunAsUser` | Runs at startup; includes recursive filesystem permission audits on `work_dir`. |

**Natural Language to Code Entity Space: Run-As Mechanism**

```mermaid
graph TD
    subgraph "Unix Space"
        Sudo["sudo -n -iu target"]
        Filesystem["WorkDir Permissions"]
    end

    subgraph "Code Entity Space"
        Preflight["PreflightRunAsUser()<br/>core/runas_check.go:82-140"]
        VerifyCheap["VerifyRunAsUserCheap()<br/>core/runas.go:188-203"]
        BuildCmd["BuildSpawnCommand()<br/>core/runas.go:155-179"]
        Scan["scanDescendants()<br/>core/runas_check.go:146-185"]
    end

    Preflight --> Scan
    Scan --> Filesystem
    VerifyCheap --> Sudo
    BuildCmd --> Sudo
```

Sources: [core/runas.go:1-183](), [core/runas_check.go:82-140]()

---

## Implementation Details

### Idle Timeout Suppression
During a pending permission request, the `Engine` stops the `eventIdleTimeout` timer so the session doesn't expire while the user is reading the prompt.

```go
// core/engine.go:1114-1124
if idleTimer != nil {
    idleTimer.Stop()
}
<-pending.Resolved
if idleTimer != nil {
    idleTimer.Reset(e.eventIdleTimeout)
}
```

### Prompt Formatting
Permission prompts are formatted using `MsgPermissionPrompt` and include a truncated preview of the tool input. The truncation limit for permissions is roughly 1.6x the standard `display.tool_max_len`.

Sources: [core/engine.go:1093-1098](), [core/i18n.go:188]()

### Interactive Buttons
Platforms supporting `InlineButtonSender` (like Telegram) will receive the permission prompt with "Allow", "Deny", and "Allow All" buttons instead of just text.

Sources: [core/engine.go:2796-2830](), [core/interfaces.go:10-16]()

### Hook Integration
Permission requests trigger lifecycle hooks, allowing external monitoring or logging systems to track tool authorization requests.

| Hook Event | Payload Content |
|------------|-----------------|
| `permission.requested` | Contains the `ToolName` and `InputPreview` |

Sources: [core/hooks.go:26](), [core/hooks.go:63-74]()

---

# Page: Cron Scheduler

# Cron Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/cron.go](cmd/cc-connect/cron.go)
- [cmd/cc-connect/cron_add_test.go](cmd/cc-connect/cron_add_test.go)
- [cmd/cc-connect/cron_edit_test.go](cmd/cc-connect/cron_edit_test.go)
- [core/cron.go](core/cron.go)
- [core/cron_test.go](core/cron_test.go)
- [core/management_test.go](core/management_test.go)

</details>



The Cron Scheduler subsystem enables scheduled task execution by injecting synthetic messages or shell commands into agent sessions at specified times. When a cron job fires, cc-connect can either send a configured prompt to the AI agent in the user's chat session or execute a direct shell command, delivering results back through the messaging platform.

For information about slash commands available in chat, see [Chat Slash Commands](#7.2). For relay-based cross-project communication, see [Relay System](#3.6).

---

## Overview

The cron scheduler operates as a global singleton that manages scheduled tasks across all projects. Jobs are persisted to a JSON file and survive process restarts. Each job is bound to a specific project and session key (user + platform), allowing the scheduler to locate the appropriate engine to execute the job as if the user had sent a message manually.

**Key capabilities:**
- Standard cron expression syntax (`min hour day month weekday`) via `robfig/cron/v3`. [core/cron.go:19]()
- Support for both **Prompt jobs** (sent to AI agent) and **Shell jobs** (direct `exec`). [core/cron.go:28-29]()
- Per-job execution timeout and session mode (reuse active session or start fresh). [core/cron.go:35-37]()
- Mute/Silent modes to suppress start notifications or all output. [core/cron.go:33-34]()
- Natural language job creation via agents and CLI/API management. [cmd/cc-connect/cron.go:16-41]()

**Constraints:**
- Prompt jobs require platforms that implement `ReplyContextReconstructor` to proactively send messages. [core/engine.go:416-424]()
- Jobs execute sequentially within a session; concurrent execution is prevented via session locks. [core/engine.go:449-451]()

Sources: [core/cron.go:22-41](), [core/engine.go:398-455](), [cmd/cc-connect/cron.go:16-41]()

---

## System Architecture

The scheduler bridges the persistence layer (`CronStore`), the execution logic (`Engine`), and the management interfaces (CLI/API).

### Code Entity Relationship Diagram

```mermaid
graph TB
    subgraph "Storage & Management"
        CronJob["CronJob (struct)"]
        CronStore["CronStore (struct)"]
        CronScheduler["CronScheduler (struct)"]
        ManagementServer["ManagementServer (struct)"]
    end
    
    subgraph "Execution Core"
        Engine["Engine (struct)"]
        SessionState["interactiveState (struct)"]
    end

    CronStore -- "manages" --> CronJob
    CronScheduler -- "uses" --> CronStore
    ManagementServer -- "calls" --> CronScheduler
    
    CronScheduler -- "triggers" --> Engine
    Engine -- "locks" --> SessionState
    Engine -- "executes" --> CronJob
    
    subgraph "CLI Entrypoints"
        runCron["runCron()"]
        runCronAdd["runCronAdd()"]
    end
    
    runCronAdd -- "HTTP POST /api/v1/cron/add" --> ManagementServer
    runCron -- "dispatches" --> runCronAdd
```

**Component Responsibilities:**

| Component | File | Responsibility |
|-----------|------|----------------|
| `CronJob` | [core/cron.go:23-41]() | Data model for a task, including schedule, prompt/exec, and status. |
| `CronStore` | [core/cron.go:117-121]() | Thread-safe persistence to `jobs.json` using atomic writes. [core/cron.go:149]() |
| `CronScheduler` | [core/cron.go:321-325]() | Orchestrates the `cron.Cron` runner and dispatches jobs to Engines. |
| `ManagementServer` | [core/management.go:48-52]() | Handles `/api/v1/cron/*` endpoints for remote management. [core/management.go:61-62]() |
| `runCron` | [cmd/cc-connect/cron.go:16-42]() | CLI implementation for adding, listing, and deleting jobs. |

Sources: [core/cron.go:23-41](), [core/management.go:48-62](), [cmd/cc-connect/cron.go:16-42]()

---

## Data Model and Persistence

Jobs are stored in `<dataDir>/crons/jobs.json`. [core/cron.go:124-128]() The `CronStore` manages this file using `json.MarshalIndent` for human readability. [core/cron.go:144]()

### CronJob Fields

| Field | Type | Description |
|-------|------|-------------|
| `ID` | string | Unique hex-encoded identifier. [core/cron.go:24]() |
| `CronExpr` | string | Standard cron expression (e.g., `0 6 * * *`). [core/cron.go:27]() |
| `Prompt` | string | Text sent to the AI agent (Prompt Job). [core/cron.go:28]() |
| `Exec` | string | Shell command to run (Shell Job). [core/cron.go:29]() |
| `SessionMode` | string | `reuse` (default) or `new_per_run`. [core/cron.go:35]() |
| `TimeoutMins`| *int | Max duration for execution (default 30m). [core/cron.go:37]() |
| `Mute` | bool | If true, all output (start + result) is suppressed. [core/cron.go:34]() |
| `LastRun` | time.Time | Timestamp of the most recent execution. [core/cron.go:39]() |

Sources: [core/cron.go:23-41](), [core/cron.go:58-66]()

---

## Execution Flow

When a schedule is met, the `CronScheduler` identifies the target `Engine` and invokes `ExecuteCronJob`.

### Execution Sequence Diagram

```mermaid
sequenceDiagram
    participant S as CronScheduler
    participant E as Engine
    participant P as Platform
    participant A as Agent (Process)

    S->>S: robfig/cron Ticker fires
    S->>E: ExecuteCronJob(job)
    
    E->>P: ReconstructReplyCtx(sessionKey)
    
    alt is Shell Job
        E->>E: runShellJob(job)
        E->>P: Send(stdout/stderr)
    else is Prompt Job
        E->>E: session.TryLock()
        E->>A: processInteractiveMessage(job.Prompt)
        A-->>E: Stream Results
        E->>P: Forward to User
        E->>E: session.Unlock()
    end
    
    E-->>S: MarkRun(job.ID, error)
    S->>S: CronStore.save()
```

### Key Logic Steps:
1. **Platform Context**: For prompt jobs, the engine calls `platform.ReconstructReplyCtx` to enable proactive messaging without an incoming user event. [core/engine.go:416-424]()
2. **Session Management**: 
   - If `SessionMode` is `new_per_run`, a unique session ID is generated. [core/cron.go:70-72]()
   - Otherwise, it attempts to acquire a lock on the existing session via `interactiveMu`. [core/engine.go:449-451]()
3. **Execution Types**:
   - **Shell Jobs**: Executed via `runShellJob` (if `Exec` is non-empty). [core/cron.go:44-46]()
   - **Prompt Jobs**: Processed via `processInteractiveMessage`, injecting the prompt as a synthetic user message. [core/engine.go:439-453]()
4. **Timeouts**: The scheduler enforces a `time.Duration` limit based on `TimeoutMins`. [core/cron.go:58-66]()

Sources: [core/cron.go:44-72](), [core/engine.go:398-455]()

---

## Heartbeat Scheduler

The `HeartbeatScheduler` is a specialized scheduled task system designed for "keep-alive" or periodic status checks. [core/heartbeat.go:47-53]()

- **Configuration**: Managed via `HEARTBEAT.md` in the project directory or explicit prompts. [core/heartbeat.go:20](), [core/heartbeat_test.go:10-28]()
- **Idle Detection**: Can be configured to run `OnlyWhenIdle`, skipping execution if the agent is currently busy. [core/heartbeat.go:18]()
- **Persistence**: Runtime overrides (pausing, interval changes) are saved to `heartbeat_state.json`. [core/heartbeat.go:80]()
- **Execution**: If the agent is busy and `OnlyWhenIdle` is true, the run is skipped and recorded in `SkippedBusy`. [core/heartbeat.go:35]()

Sources: [core/heartbeat.go:15-38](), [core/heartbeat.go:47-53](), [core/heartbeat_test.go:158-222]()

---

## Management Interfaces

### CLI Commands
The `cc-connect cron` command interacts with the `ManagementServer` via the API. [cmd/cc-connect/cron.go:180-184]()

| Command | Usage |
|---------|-------|
| `add` | `cc-connect cron add --cron "0 6 * * *" --prompt "Daily summary"` [cmd/cc-connect/cron.go:59]() |
| `list` | `cc-connect cron list --project <name>` [cmd/cc-connect/cron.go:207]() |
| `del` | `cc-connect cron del <id>` [cmd/cc-connect/cron.go:33]() |
| `edit` | `cc-connect cron edit <id> --field <name> --value <val>` [cmd/cc-connect/cron.go:27]() |

### Management API
The REST API provides endpoints for external UIs:
- `POST /api/v1/cron/add`: Create a new job. [core/management.go:61]()
- `GET /api/v1/cron`: Retrieve jobs for a project. [core/management.go:61]()
- `PATCH /api/v1/cron/:id`: Modify existing job fields. [core/management.go:62]()
- `DELETE /api/v1/cron/:id`: Delete a job by ID. [core/management.go:62]()

Sources: [cmd/cc-connect/cron.go:59-207](), [core/management.go:61-62]()

---

## User Interface: Cron Cards

When listing jobs via chat commands (e.g., `/cron`), the engine renders an interactive card. [core/cron_test.go:185]()

- **Human-Readable Expressions**: Cron expressions are converted to natural language (e.g., `0 6 * * *` → `Daily at 06:00`). [core/cron_test.go:135-136]()
- **Interactive Buttons**: Cards include buttons to `Enable`, `Disable`, `Mute`, `Unmute`, or `Delete` jobs directly from the chat interface. [core/cron_test.go:203-209]()
- **Status Tags**: Muted jobs are visually tagged with `[mute]`. [core/cron_test.go:225-227]()

Sources: [core/cron_test.go:129-156](), [core/cron_test.go:185-228]()

---

# Page: Relay System

# Relay System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/relay.go](core/relay.go)
- [core/relay_test.go](core/relay_test.go)
- [platform/feishu/relay_group_visibility_test.go](platform/feishu/relay_group_visibility_test.go)

</details>



## Purpose and Scope

The Relay System enables bot-to-bot communication and cross-project message forwarding in `cc-connect`. It allows multiple AI agents (running as separate projects) to communicate with each other, either through group chat **bindings** where all bound bots receive messages in a shared chat, or through **direct relay** where one agent can programmatically send messages to another agent's session and wait for a response.

The system is designed to facilitate complex multi-agent workflows where one specialized agent (e.g., a "Coder") might need to consult another agent (e.g., a "Security Auditor") within the same conversation context.

## System Architecture

The Relay System is managed by the `RelayManager` [core/relay.go:31-38](), which coordinates communication across multiple `Engine` instances. Each `Engine` registers itself with the `RelayManager` upon startup via `RegisterEngine` [core/relay.go:54-58]().

**Diagram 1: Relay System Components**

```mermaid
graph TB
    subgraph "Single cc-connect Process"
        RM["RelayManager (core/relay.go)"]
        
        subgraph "Project_A [Engine]"
            E1["Engine_A (core/engine.go)"]
            A1["Agent_A"]
        end
        
        subgraph "Project_B [Engine]"
            E2["Engine_B (core/engine.go)"]
            A2["Agent_B"]
        end
    end
    
    RM -- "HandleRelay()" --> E1
    RM -- "HandleRelay()" --> E2
    
    E1 -- "RegisterEngine()" --> RM
    E2 -- "RegisterEngine()" --> RM
    
    E1 -- "Calls" --> A1
    E2 -- "Calls" --> A2
    
    User["User/Platform"] -- "Message" --> E1
    E1 -- "RelayManager.Send()" --> RM
    RM -- "Engine.HandleRelay()" --> E2
```
Sources: [core/relay.go:31-58](), [core/relay.go:205-245]()

The `RelayManager` maintains:
1.  **engines**: A runtime map of project names to `Engine` instances [core/relay.go:33]().
2.  **bindings**: A map of `chatID` to `RelayBinding` objects, defining associated bots in a group chat [core/relay.go:34]().
3.  **visibility**: A setting (`full`, `summary`, or `none`) that controls how relay activities are echoed in the source chat [core/relay.go:17-21](), [core/relay.go:37]().
4.  **persistence**: Optional storage of bindings in `relay_bindings.json` [core/relay.go:47-51]().

## Chat Bindings

`RelayBinding` represents a bot-to-bot relationship in a group chat [core/relay.go:24-28](). It maps a platform and chat ID to a set of participating projects and their display names.

**Diagram 2: RelayBinding Entity**

```mermaid
classDiagram
    class RelayBinding {
        +String Platform
        +String ChatID
        +Map Bots
    }
    note for RelayBinding "Bots: Map[ProjectName]DisplayName"
```
Sources: [core/relay.go:24-28]()

### Managing Bindings
Bindings are established and modified using the following methods:
*   `Bind(platform, chatID, bots)`: Creates or replaces a binding for a chat [core/relay.go:81-91]().
*   `AddToBind(platform, chatID, projectName)`: Adds a single project to an existing chat binding [core/relay.go:94-111]().
*   `RemoveFromBind(chatID, projectName)`: Removes a project from a binding; if no bots remain, the binding is deleted [core/relay.go:115-136]().
*   `Unbind(chatID)`: Deletes the entire binding for a chat [core/relay.go:146-152]().

## Message Forwarding

The system supports delivering messages from one bot to another via `RelayRequest` [core/relay.go:192-197]() and returning a `RelayResponse` [core/relay.go:200-202]().

### Direct Relay Flow
When `RelayManager.Send` is called, the following logic is executed:

1.  **Validation**: Validates the session key and ensures both source and target engines are registered and bound to the chat [core/relay.go:206-232]().
2.  **Visibility Handling**: 
    *   The system checks if the platform supports specific visibility keys via the `RelayGroupVisibilityTarget` interface [core/relay_test.go:135-140]().
    *   If supported (e.g., Feishu threads), it uses a platform-specific key; otherwise, it falls back to a default `relay` suffix [core/relay_test.go:198-208]().
    *   Depending on `SetVisibility` [core/relay.go:73-77](), it echoes the forwarded message to the group chat so users can track the inter-bot dialogue [core/relay.go:243-245]().
3.  **Execution**: Calls `targetEngine.HandleRelay` [core/relay.go:245]().
4.  **Timeout**: Enforces a configurable `timeout` (default 120s) [core/relay.go:15](), [core/relay.go:61-68]().

**Diagram 3: Direct Relay Message Flow**

```mermaid
sequenceDiagram
    participant S_E as "Source Engine (core/engine.go)"
    participant RM as "RelayManager (core/relay.go)"
    participant T_E as "Target Engine (core/engine.go)"
    
    S_E->>RM: Send(RelayRequest)
    Note over RM: Validate Binding & Engine
    RM->>T_E: HandleRelay(source, chatID, msg)
    Note over T_E: Target Engine processes via Agent
    T_E-->>RM: Return Response String
    RM-->>S_E: RelayResponse
```
Sources: [core/relay.go:205-245](), [core/relay_test.go:78-121]()

### Platform-Specific Visibility
Platforms like Feishu can implement `RelayGroupVisibilityKey` to ensure that relay echos appear within the correct message thread or topic [platform/feishu/relay_group_visibility_test.go:14-15](). If a platform returns `ok=true`, the system uses the provided key verbatim; otherwise, it defaults to a general group chat visibility [core/relay_test.go:142-146]().

## Handling Timeouts and Contexts
The `RelayManager` manages its own internal context for requests via `relayContext` [core/relay_test.go:22-27](). 
*   If a timeout is configured, the relay will be canceled if the target engine does not respond within the limit [core/relay_test.go:33-36]().
*   If `timeout` is set to `0`, the system disables the internal deadline and honors the parent context [core/relay_test.go:38-52]().

| Setting | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `timeout` | `time.Duration` | 120s | Max time to wait for a target bot response [core/relay.go:15](). |
| `visibility` | `string` | `full` | Controls echo level in source chat (`full`, `summary`, `none`) [core/relay.go:18-21](). |

Sources: [core/relay.go:15-21](), [core/relay.go:61-77](), [core/relay_test.go:22-52]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/engine.go](core/engine.go)
- [core/engine_test.go](core/engine_test.go)
- [core/i18n.go](core/i18n.go)
- [core/i18n_test.go](core/i18n_test.go)
- [core/interfaces.go](core/interfaces.go)
- [core/redact_test.go](core/redact_test.go)
- [core/registry_test.go](core/registry_test.go)
- [core/updater_test.go](core/updater_test.go)

</details>



## Purpose and Scope

The Internationalization (I18n) subsystem provides automatic language detection and message localization across `cc-connect`. It detects user language from message content and translates all system responses—including status messages, errors, and command help text—into the user's preferred language. This ensures a consistent experience for global users interacting with AI agents through various messaging platforms.

---

## Supported Languages

The system supports several primary languages with automatic detection capabilities:

| Language | Code | Detection Method |
|----------|------|------------------|
| English | `en` | Default fallback |
| Simplified Chinese | `zh` | CJK Unified Ideographs |
| Traditional Chinese | `zh-TW` | Explicit configuration only |
| Japanese | `ja` | Hiragana and Katakana scripts |
| Spanish | `es` | Spanish-specific characters (ñ, ¿, ¡, accented vowels) |
| Auto-detect | `auto` | Analyzes incoming message content |

**Sources:** [core/i18n.go:8-18]()

---

## I18n Architecture

The I18n subsystem is centered around the `I18n` struct, which manages the current language state and provides translation methods. It uses a `sync.RWMutex` to ensure thread safety during concurrent message processing.

### Core Data Space to Code Entity Space

This diagram illustrates how natural language concepts map to specific code entities within the `core` package.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserMsg["User Message Text"]
        LangPref["Language Preference"]
        TranslatedText["Localized Output"]
    end

    subgraph "Code Entity Space (package core)"
        Engine["Engine struct"]
        I18nObj["I18n struct"]
        DetectFunc["DetectLanguage()"]
        MsgMap["messages map"]
        TMethod["I18n.T()"]
    end

    UserMsg -->|input to| DetectFunc
    DetectFunc -->|returns Language| I18nObj
    LangPref -->|stored in i.lang / i.detected| I18nObj
    I18nObj -->|calls| TMethod
    TMethod -->|look up in| MsgMap
    MsgMap -->|produces| TranslatedText
    Engine -->|contains| I18nObj

    style Engine stroke-dasharray: 5 5
    style I18nObj stroke-width: 2px
```

**Sources:** [core/i18n.go:27-32](), [core/i18n.go:44-59](), [core/engine.go:1-28]()

---

## Language Detection Algorithm

The `DetectLanguage` function performs a priority-based scan of the input string to determine the most likely language.

```mermaid
graph TD
    node_start["DetectLanguage(text)"]
    node_ja_check{"isJapanese?"}
    node_zh_check{"isChinese?"}
    node_es_check{"isSpanishHint?"}
    
    node_ret_ja["return LangJapanese"]
    node_ret_zh["return LangChinese"]
    node_ret_es["return LangSpanish"]
    node_ret_en["return LangEnglish"]

    node_start --> node_ja_check
    node_ja_check -->|True| node_ret_ja
    node_ja_check -->|False| node_zh_check
    
    node_zh_check -->|True| node_ret_zh
    node_zh_check -->|False| node_es_check
    
    node_es_check -->|True| node_ret_es
    node_es_check -->|False| node_ret_en
```

### Detection Logic Details
*   **Japanese**: `isJapanese` checks for Hiragana (`0x3040-0x309F`), Katakana (`0x30A0-0x30FF`), Katakana Phonetic Extensions (`0x31F0-0x31FF`), and Half-width Katakana (`0xFF65-0xFF9F`). [core/i18n.go:72-77]()
*   **Chinese**: `isChinese` checks for CJK Unified Ideographs across multiple Unicode blocks including Extensions A-E and Compatibility Ideographs. [core/i18n.go:61-70]()
*   **Spanish**: `isSpanishHint` scans for unique characters like `ñ`, `Ñ`, `¿`, `¡`, or accented vowels (`á`, `é`, `í`, `ó`, `ú`, `ü`). [core/i18n.go:79-88]()
*   **English**: Serving as the fallback, it is returned if no other language markers are found. [core/i18n.go:58]()

**Sources:** [core/i18n.go:44-88]()

---

## I18n Lifecycle and Persistence

The `I18n` struct maintains the state of language detection and allows for persistence via a callback function.

### Implementation Details
*   **`DetectAndSet(text string)`**: Called when processing user input. If the base language is `LangAuto`, it updates the `detected` field. It uses a double-checked locking pattern with `sync.RWMutex` to prevent races during concurrent detection. [core/i18n.go:90-120]()
*   **`currentLang()`**: Resolves the final language. If the instance is configured with `LangAuto`, it returns the `detected` language (falling back to `LangEnglish` if none is detected). Otherwise, it returns the fixed `lang`. [core/i18n.go:122-133]()
*   **Persistence**: The `SetSaveFunc` method allows the `Engine` or session manager to provide a closure that persists the detected language to the configuration at runtime. [core/i18n.go:38-42]()

**Sources:** [core/i18n.go:27-42](), [core/i18n.go:90-140]()

---

## Message Translation System

The system uses a centralized `messages` map containing numerous `MsgKey` constants to store localized strings.

### Translation Logic Flow

```mermaid
graph LR
    subgraph "Translation Process"
        CallT["I18n.T(MsgKey)"]
        ResLang["Resolve currentLang()"]
        Lookup["Lookup messages[key][lang]"]
        FallbackZH["Fallback: zh-TW -> zh"]
        FallbackEN["Fallback: -> en"]
        Final["Return String"]
    end

    CallT --> ResLang
    ResLang --> Lookup
    Lookup -->|Not Found| FallbackZH
    FallbackZH -->|Not Found| FallbackEN
    FallbackEN -->|Not Found| Final
```

### Translation Methods
*   **`T(key MsgKey)`**: Returns the translated string for the resolved language. It implements a fallback chain: `Requested Lang` -> `Simplified Chinese (if zh-TW is missing)` -> `English` -> `[key_name]` (as a final placeholder). [core/i18n.go:2131-2148]()
*   **`Tf(key MsgKey, args ...interface{})`**: A wrapper around `T()` that uses `fmt.Sprintf` to inject dynamic values into the translated template. [core/i18n.go:2150-2153]()

### Notable Message Keys
The `MsgKey` type covers diverse system aspects:
*   **Agent Status**: `MsgStarting`, `MsgThinking`, `MsgTool`. [core/i18n.go:162-164]()
*   **Permissions**: `MsgPermissionPrompt`, `MsgPermissionAllowed`, `MsgPermissionDenied`. [core/i18n.go:188-191]()
*   **Commands**: `MsgHelp`, `MsgUnknownCommand`, `MsgLangChanged`. [core/i18n.go:203-208]()
*   **System Notifications**: `MsgRestartSuccess`, `MsgError`, `MsgExecutionStopped`. [core/i18n.go:171-183]()

**Sources:** [core/i18n.go:159-215](), [core/i18n.go:2131-2153]()

---

## Engine Integration

The `Engine` utilizes the `I18n` subsystem to ensure all user-facing interactions are localized.

### Usage in Notifications
The `Engine` uses the I18n instance to fetch localized strings for system events. For example, during a restart notification, it retrieves the success message:
```go
text := e.i18n.T(MsgRestartSuccess)
```
[core/engine.go:114]()

### Utility Helpers
The `I18n` struct provides helpers for conditional logic based on language:
*   **`IsZhLike()`**: Returns true if the current language is Simplified or Traditional Chinese, used for specific formatting requirements. [core/i18n.go:143-148]()
*   **`SetLang(lang Language)`**: Manually overrides the language and clears the `detected` state, effectively disabling auto-detection for that session. [core/i18n.go:151-156]()

**Sources:** [core/engine.go:114-114](), [core/i18n.go:143-156]()

---

# Page: Platform Integrations

# Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [core/engine.go](core/engine.go)
- [core/engine_test.go](core/engine_test.go)
- [core/i18n.go](core/i18n.go)
- [core/interfaces.go](core/interfaces.go)
- [npm/package.json](npm/package.json)

</details>



This page covers the platform integration architecture in `cc-connect`: the `core.Platform` interface contract, the self-registration pattern, connection methods, and shared implementation concepts. `cc-connect` supports a wide array of messaging platforms categorized by their connection requirements and authentication methods.

For platform-specific setup and implementation details, see the child pages:
- [Feishu (Lark)](#4.1) — WebSocket connection, message types, and interactive cards.
- [Telegram](#4.2) — Long polling, inline keyboards, and Markdown-to-HTML.
- [DingTalk](#4.3) — Stream SDK integration and markdown preprocessing.
- [QQ and QQ Bot](#4.4) — Official Bot API v2 and OneBot v11 (WebSocket).
- [Other Platforms](#4.5) — Slack, Discord, LINE, WeChat Work (WeCom), Matrix, and personal WeChat.

---

## The `core.Platform` Interface

Every platform adapter must satisfy the `Platform` interface. This unified interface allows the `core.Engine` to interact with diverse messaging services without platform-specific logic in the routing core.

| Method | Signature | Purpose |
|--------|-----------|---------|
| `Name` | `() string` | Returns the platform's registered name (e.g. `"slack"`, `"feishu"`) |
| `Start` | `(handler MessageHandler) error` | Opens the connection and begins receiving messages; calls `handler` for each event |
| `Reply` | `(ctx, replyCtx any, content string) error` | Responds in the same thread/conversation as the triggering message |
| `Send` | `(ctx, replyCtx any, content string) error` | Sends a new message; used for proactive delivery (e.g., cron/timer) |
| `Stop` | `() error` | Tears down the connection cleanly |

**Sources:** [core/interfaces.go:9-16](), [core/engine.go:141-150]()

---

## Registration Pattern

All platform adapters register themselves via an `init()` function using `core.RegisterPlatform`. The system uses a factory pattern to instantiate platforms based on the `config.toml` definitions.

**Registration and Initialization Flow**

```mermaid
sequenceDiagram
    participant "cmd/cc-connect" as Main_Binary
    participant "platform/feishu" as Feishu_Adapter
    participant "core/registry" as Registry_Entity
    participant "core/engine" as Engine_Entity

    Main_Binary->>"Feishu_Adapter": Blank import triggers init()
    "Feishu_Adapter"->>"core/registry": RegisterPlatform("feishu", New)
    "core/registry"->>"core/registry": platformFactories["feishu"] = New
    Main_Binary->>"core/engine": NewEngine(config)
    "core/engine"->>"core/registry": CreatePlatform("feishu", opts)
    "core/registry"->>"Feishu_Adapter": Calls New(opts)
    "Feishu_Adapter"->>"core/engine": Returns core.Platform
    "core/engine"->>"Feishu_Adapter": Start(messageHandler)
```

**Sources:** [CLAUDE.md:38-40](), [AGENTS.md:39-41]()

---

## Shared Implementation Concepts

### Optional Capability Interfaces
Platforms can opt-in to advanced features by implementing additional interfaces defined in `core/interfaces.go`:
- **`ReplyContextReconstructor`**: Recreates a `replyCtx` from a `sessionKey`, enabling cron jobs to send messages without an incoming trigger [core/interfaces.go:24-26]().
- **`MessageRecallDetector`**: Checks if the message targeted by a reply was deleted/recalled [core/interfaces.go:44-48]().
- **`FormattingInstructionProvider`**: Provides platform-specific formatting rules (e.g., Slack mrkdwn) to the agent's system prompt [core/interfaces.go:67-72]().
- **`CronReplyTargetResolver`**: Maps logical session keys to specific execution-time targets, such as a new thread [core/interfaces.go:50-59]().

### Restart Notifications
The `Engine` manages a `PendingRestartNotify` mechanism. If a platform is not ready immediately after a `/restart` command (common for async-recoverable platforms like Telegram or Discord), the engine queues the notification and dispatches it via `OnPlatformReady` [core/engine.go:136-165](), [CHANGELOG.md:22-22]().

### Language Detection
Platforms often trigger `I18n.DetectAndSet` upon receiving a message. This automatically switches the session language based on user input (Chinese, Japanese, Spanish, or English) [core/i18n.go:90-120]().

---

## Connection Methods

`cc-connect` categorizes platforms by how they receive events.

| Connection Type | Platforms | Implementation Detail |
|-----------------|-----------|------------------------|
| **WebSocket / Stream** | Slack (Socket Mode), DingTalk (Stream), Feishu, cloud_web | NAT-friendly; maintains a persistent connection [CHANGELOG.md:8-8](), [core/interfaces.go:102-105]() |
| **HTTP Webhook**| WeCom, LINE, MAX, Feishu (Optional) | Requires public IP/Domain; uses webhook delivery mode [changelogs/v1.3.3.md:107-108]() |
| **Long Polling**| Telegram | NAT-friendly; periodically polls the platform API for updates |

**Platform Architecture to Code Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["End User"]
        Group["Group Chat / Thread"]
        Files["Attachments (Images/Audio)"]
    end

    subgraph "Code Entity Space"
        PI["core.Platform (Interface)"]
        RC["ReplyContextReconstructor (Interface)"]
        MRD["MessageRecallDetector (Interface)"]
        I18N["core.I18n (Language Manager)"]
        
        FS["platform/feishu"]
        TG["platform/telegram"]
        DT["platform/dingtalk"]
    end

    User -- "Sends Message" --> I18N
    Group -- "Reconstructed by" --> RC
    Files -- "Detected by" --> MRD
    FS -- "Implements" --> PI
    TG -- "Implements" --> PI
    DT -- "Implements" --> PI
    PI -- "Triggers" --> I18N
```

**Sources:** [core/interfaces.go:9-59](), [core/i18n.go:27-32](), [core/engine.go:141-150]()

---

## Supported Platforms Overview

The following table lists major supported platforms and their capabilities.

| Platform | Key Features | Primary Auth |
|----------|--------------|--------------|
| **Feishu** | Native Audio/Video, Rich Cards, Mention Map [CHANGELOG.md:13-13]() | `app_id`, `app_secret` |
| **Telegram** | Long Polling, Markdown-to-HTML, Progress Style [changelogs/v1.3.3-beta.5.md:65-67]() | `bot_token` |
| **DingTalk** | Stream SDK, @mentions, Reaction Emoji [changelogs/v1.3.3-beta.5.md:24-25]() | `client_id`, `client_secret` |
| **QQ Bot** | Inline Keyboards, Official API v2 [changelogs/v1.3.3-beta.5.md:19-19]() | `bot_id`, `bot_token` |
| **cloud_web** | Self-hosted IM Gateway (v1 protocol) [CHANGELOG.md:8-8]() | `gateway_token` |

For details on each individual adapter's implementation, see the child pages: 
- [Feishu (Lark)](#4.1)
- [Telegram](#4.2)
- [DingTalk](#4.3)
- [QQ and QQ Bot](#4.4)
- [Other Platforms](#4.5) (Slack, Discord, LINE, WeCom, Matrix, cloud_web)

**Sources:** [Makefile:39-39](), [changelogs/v1.3.3.md:19-22](), [CHANGELOG.md:8-8]()

---

# Page: Feishu (Lark)

# Feishu (Lark)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/card.go](core/card.go)
- [docs/feishu.md](docs/feishu.md)
- [platform/feishu/card.go](platform/feishu/card.go)
- [platform/feishu/card_test.go](platform/feishu/card_test.go)
- [platform/feishu/feishu.go](platform/feishu/feishu.go)
- [platform/feishu/feishu_test.go](platform/feishu/feishu_test.go)
- [platform/feishu/platform_test.go](platform/feishu/platform_test.go)

</details>



This document describes the Feishu (Lark) platform integration, which enables `cc-connect` to communicate with users through Feishu's messaging platform. The integration supports both a persistent WebSocket connection (long connection mode) and a Webhook mode. It handles text, images, audio, and rich content formats including interactive cards and Post messages.

For setup instructions, see the [Feishu (Lark) Setup Guide](https://github.com/chenhg5/cc-connect/blob/main/docs/feishu.md).

## Connection Architecture

The Feishu integration primarily uses a persistent WebSocket connection that does not require a public IP address. It also supports a standard Webhook mode for the international Lark version.

### Long Connection (WebSocket) Flow

```mermaid
graph TB
    subgraph "Feishu Cloud"
        FeishuAPI["Feishu API Servers"]
        WebSocketGW["WebSocket Gateway"]
    end
    
    subgraph "cc-connect Process"
        Platform["Platform struct [platform/feishu/feishu.go]"]
        WSClient["larkws.Client [github.com/larksuite/oapi-sdk-go/v3/ws]"]
        APIClient["lark.Client [github.com/larksuite/oapi-sdk-go/v3]"]
        EventHandler["dispatcher.EventDispatcher [github.com/larksuite/oapi-sdk-go/v3/event/dispatcher]"]
        Handler["core.MessageHandler [core/platform.go]"]
    end
    
    WebSocketGW -->|"P2MessageReceiveV1 events"| WSClient
    WSClient -->|"Events"| EventHandler
    EventHandler -->|"onMessage()"| Platform
    Platform -->|"handleMessage()"| Handler
    
    Platform -->|"Reply/Send API calls"| APIClient
    APIClient -->|"HTTPS"| FeishuAPI
    FeishuAPI -->|"Message delivery"| WebSocketGW
```

**Sources:** [platform/feishu/feishu.go:136-139](), [platform/feishu/feishu.go:157-157](), [platform/feishu/feishu.go:765-794]()

## Authentication and Initialization

The `Platform` struct is created through factory functions registered with `core.RegisterPlatform`. It supports both `feishu` (China) and `lark` (International) base URLs.

```mermaid
sequenceDiagram
    participant Config as config.toml
    participant Core as core.CreatePlatform
    participant New as feishu.newPlatform()
    participant Platform as Platform struct
    participant SDK as lark.NewClient
    participant Start as Platform.Start()
    
    Config->>Core: platform config
    Core->>New: opts map[string]any
    New->>New: Extract app_id, app_secret, enable_feishu_card
    New->>SDK: Create API client
    Note right of New: If enable_feishu_card=true, wrap in interactivePlatform
    New-->>Core: Platform instance
    
    Core->>Start: handler core.MessageHandler
    Start->>Start: Create EventDispatcher
    alt WebSocket Mode
        Start->>Start: wsClient.Start(ctx)
    else Webhook Mode (port configured)
        Start->>Start: http.ListenAndServe(port)
    end
```

**Sources:** [platform/feishu/feishu.go:101-107](), [platform/feishu/feishu.go:174-230](), [platform/feishu/feishu.go:765-816]()

## Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `app_id` | string | *required* | Feishu App ID |
| `app_secret` | string | *required* | Feishu App Secret |
| `enable_feishu_card` | bool | `true` | Use interactive cards for replies. If `false`, falls back to plain text/Post. |
| `progress_style` | string | `"legacy"` | Style for tool execution updates: `legacy`, `compact`, or `card`. |
| `reaction_emoji` | string | `"OnIt"` | Emoji reaction to show during processing. |
| `allow_from` | string | `""` | Allowed user open_ids (comma-separated). |
| `group_reply_all` | bool | `false` | Respond to all group messages without @mention. |
| `thread_isolation` | bool | `false` | If `true`, each message thread in a group is a separate session. |
| `image_batch_window_ms` | int | `500` | Quiet period for coalescing multiple images from mobile clients. |
| `port` | string | `""` | Port for Webhook mode. |
| `callback_path` | string | `""` | Path for Webhook mode. |

**Sources:** [platform/feishu/feishu.go:174-223](), [platform/feishu/feishu.go:196-196]()

## Message Processing Pipeline

Incoming messages are parsed based on their type. Feishu-specific rich text (Post) and interactive card actions are handled specifically.

### Image Batching
To handle mobile clients sending multiple images in rapid succession (which creates separate events), `cc-connect` uses an `imageBatch` mechanism. It buffers images arriving within a quiet period (default 500ms) before flushing them as a single multi-image message to the agent.

**Sources:** [platform/feishu/feishu.go:178-187](), [platform/feishu/feishu.go:196-196]()

### Post Message Parsing
Post messages (rich text) are parsed by `parsePostContent` which handles both flat and language-keyed JSON structures. It extracts text from `text`, `a` (link), and `at` tags, and handles `image_key` from `img` tags.

**Sources:** [platform/feishu/feishu.go:1024-1071](), [platform/feishu/feishu.go:1073-1115]()

### Interactive Card Actions
When `enable_feishu_card` is true, the platform wraps itself in an `interactivePlatform`. This allows it to handle `CardActionTriggerEvent` from button clicks or dropdown selections. The platform tracks the `messageID` of card actions in `cardActionMsgIDs` to enable async refreshes via the Patch API.

```mermaid
graph LR
    Action["CardActionTriggerEvent [larksuite/oapi-sdk-go/v3/event/dispatcher/callback]"]
    OnAction["interactivePlatform.onCardAction()"]
    Extract["Extract 'action' value"]
    Handler["p.handler()"]
    
    Action --> OnAction
    OnAction --> Extract
    Extract -->|"cmd:/help"| Handler
```

**Sources:** [platform/feishu/feishu.go:160-163](), [platform/feishu/feishu.go:351-401]()

## Shared WebSocket Connections
When multiple projects use the same `app_id`, `cc-connect` optimizes resources by sharing a single WebSocket connection via `sharedWSGroup`. The group fans out incoming events to all registered platforms, allowing each project to apply its own filters (e.g., `allow_chat`).

**Sources:** [platform/feishu/ws_shared.go:8-16](), [platform/feishu/ws_shared.go:30-49]()

## Message Rendering Strategies

Feishu integration uses different message types depending on the content and configuration:

1.  **Plain Text**: Simple messages without markdown. [platform/feishu/feishu.go:481-485]()
2.  **Interactive Cards (Schema 2.0)**: Used for complex markdown (tables, code blocks) or when `enable_feishu_card` is true. [platform/feishu/feishu.go:490-492](), [platform/feishu/feishu.go:533-544]()
3.  **Post (Rich Text)**: Used for messages with multiple paragraphs if cards are disabled. [platform/feishu/feishu.go:493-495](), [platform/feishu/feishu.go:559-625]()
4.  **Markdown Tag**: Used for standard markdown to ensure better font sizing in chat. [platform/feishu/feishu.go:496](), [platform/feishu/feishu.go:516-528]()

### Card Rendering (Core Card to Feishu Card)
The `renderCardMap` function converts the internal `core.Card` structure into Feishu's interactive card JSON.

*   **Buttons**: Mapped to `button` elements. If `Layout` is `EqualColumns`, they are wrapped in a `column_set` with `bisect` or `weighted` widths. [platform/feishu/card.go:127-179]()
*   **Lists**: Mapped to `column_set` with description text and a button. [platform/feishu/card.go:180-222]()
*   **Selects**: Mapped to `select_static`. [platform/feishu/card.go:223-245]()
*   **Delete Mode**: A specialized `renderDeleteModeCheckerCard` renders a `form` with `checker` elements for multi-session deletion. [platform/feishu/card.go:111-113](), [platform/feishu/card.go:283-356]()

**Sources:** [platform/feishu/card.go:91-281]()

## Special Features

### Session Management & Thread Isolation
*   **Standard**: `feishu:chatID:userID` [platform/feishu/feishu.go:259-264]()
*   **Shared**: `feishu:chatID` (if `share_session_in_channel` is true) [platform/feishu/feishu.go:261]()
*   **Thread Isolation**: If `thread_isolation` is true, messages within a Feishu thread share a session based on the `root_id`. [platform/feishu/feishu.go:244-257]()

### Streaming Preview
The platform implements `SendPreviewStart` and `UpdateMessage`. It sends an initial card and then uses `Im.Message.Patch` to update the markdown content as the agent generates a response.

**Sources:** [platform/feishu/feishu.go:850-906](), [platform/feishu/feishu.go:910-934]()

### Audio (TTS/STT)
*   **Inbound**: Downloads audio using `downloadResource` and treats it as `audio/opus`. [platform/feishu/feishu.go:308-334]()
*   **Outbound**: `SendAudio` converts non-opus audio using `core.ConvertAudioToOpus` before uploading to Feishu via `Im.File.Create`. [platform/feishu/feishu.go:946-1007]()

### CLI Onboarding
The `cc-connect feishu setup` command provides a zero-config onboarding flow using a QR code. It initiates a registration flow with Feishu/Lark accounts, polls for user authorization, and automatically populates `config.toml` with the generated `app_id` and `app_secret`.

**Sources:** [cmd/cc-connect/feishu.go:93-98](), [cmd/cc-connect/feishu.go:163-184]()

---

# Page: Telegram

# Telegram

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/gemini/session_test.go](agent/gemini/session_test.go)
- [cmd/cc-connect/plugin_platform_weibo.go](cmd/cc-connect/plugin_platform_weibo.go)
- [core/markdown_html.go](core/markdown_html.go)
- [core/markdown_html_test.go](core/markdown_html_test.go)
- [docs/dingtalk.md](docs/dingtalk.md)
- [docs/discord.md](docs/discord.md)
- [docs/slack.md](docs/slack.md)
- [docs/telegram.md](docs/telegram.md)
- [platform/discord/discord.go](platform/discord/discord.go)
- [platform/discord/discord_test.go](platform/discord/discord_test.go)
- [platform/telegram/telegram.go](platform/telegram/telegram.go)
- [platform/telegram/telegram_test.go](platform/telegram/telegram_test.go)

</details>



This document describes the Telegram platform integration for cc-connect. It covers the connection architecture using long polling, message processing, group chat filtering, inline keyboard buttons, streaming preview updates, and Markdown-to-HTML conversion.

For information about other platform integrations, see [Platform Integrations](#4). For details on message routing and the Engine's role, see [Engine and Message Routing](#3.1).

## Purpose and Scope

The Telegram integration enables cc-connect to receive and send messages through the Telegram Bot API. Unlike webhook-based platforms (Feishu, DingTalk), Telegram uses **long polling** via the `GetUpdates` API, which requires no public IP address or TLS certificate. The integration is implemented in the `platform/telegram` package and registered as a `core.Platform` implementation.

**Sources:** [platform/telegram/telegram.go:1-29]()

## Connection Architecture

The Telegram platform connects to Telegram's Bot API using the **long polling** method, which repeatedly calls the `GetUpdates` endpoint. This approach works behind NAT/firewalls without requiring a public endpoint. The implementation uses a robust `connectLoop` with exponential backoff to handle network instability.

### Technical Entity Mapping
The following diagram maps high-level Telegram concepts to specific code entities within the `platform/telegram` package.

```mermaid
graph TB
    subgraph "Code Entity Space [platform/telegram/telegram.go]"
        Platform["Platform struct"]
        BotIntf["telegramBot interface"]
        DefaultBot["defaultNewBot()"]
        ConnectLoop["connectLoop()"]
        RunConn["runConnection()"]
        OnUpdate["onUpdate() callback"]
    end
    
    subgraph "Natural Language Space"
        LongPoll["Long Polling Strategy"]
        Auth["Bot Token Authentication"]
        Recovery["Automatic Reconnection"]
        Polling["Update Retrieval"]
    end
    
    LongPoll --- DefaultBot
    Auth --- Platform
    Recovery --- ConnectLoop
    Polling --- RunConn
    OnUpdate --- Polling
```
**Sources:** [platform/telegram/telegram.go:39-53](), [platform/telegram/telegram.go:107-128](), [platform/telegram/telegram.go:207-229]()

### Connection Lifecycle

```mermaid
graph TB
    subgraph "Telegram Platform [platform/telegram/telegram.go]"
        Platform["Platform struct"]
        Bot["telegramBot interface"]
        HTTPClient["httpClient<br/>(with optional proxy)"]
        Handler["handler: core.MessageHandler"]
    end
    
    subgraph "Connection Lifecycle"
        New["New(opts) factory"]
        Start["Start(handler) method"]
        ConnectLoop["connectLoop() goroutine"]
        RunConn["runConnection() method"]
        Stop["Stop() method"]
    end
    
    subgraph "Telegram API"
        GetUpdates["GetUpdates endpoint"]
        SendAPI["SendMessage / SendPhoto / SendVoice"]
        EditAPI["EditMessageText"]
        FileAPI["GetFile + FileDownloadLink"]
    end
    
    subgraph "Message Processing"
        Updates["onUpdate callback"]
        UpdateHandler["handleUpdate()"]
        CallbackHandler["handleCallbackQuery()"]
    end
    
    New --> Platform
    Platform --> Bot
    Platform --> HTTPClient
    Start --> ConnectLoop
    ConnectLoop --> RunConn
    RunConn --> GetUpdates
    Updates --> UpdateHandler
    UpdateHandler --> CallbackHandler
    UpdateHandler --> Handler
    Handler --> Engine["Engine.handleMessage()"]
    
    Platform --> SendAPI
    Platform --> EditAPI
    Platform --> FileAPI
    
    Stop --> ConnectLoop
```

**Initialization and Reconnection Logic:**

1.  **Factory:** `New(opts)` initializes the `Platform` struct and sets up an `http.Client` with a 90s timeout and optional proxy support [platform/telegram/telegram.go:137-161]().
2.  **Start:** `Start(handler)` triggers a `connectLoop` goroutine and initializes internal timers/tickers [platform/telegram/telegram.go:215-229]().
3.  **Resilience:** `connectLoop` maintains the connection, resetting backoff if the connection stays stable for more than 10 seconds (`stableConnectionWindow`) [platform/telegram/telegram.go:231-253]().
4.  **Polling:** `runConnection` uses the `go-telegram/bot` library to start polling for updates [platform/telegram/telegram.go:255-273]().

**Sources:** [platform/telegram/telegram.go:130-273]()

## Configuration Options

The Telegram platform is configured in `config.toml` under the project's `platforms` array.

| Option | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `type` | string | Yes | Must be `"telegram"` |
| `token` | string | Yes | Bot token from @BotFather |
| `allow_from` | string | No | Comma-separated user IDs or usernames allowed to interact |
| `proxy` | string | No | HTTP/SOCKS5 proxy URL |
| `proxy_username` | string | No | Proxy authentication username |
| `proxy_password` | string | No | Proxy authentication password |
| `group_reply_all` | bool | No | If `false`, only respond to mentions/replies in groups |
| `share_session_in_channel` | bool | No | If `true`, all users in a chat share the same session |
| `enable_reactions` | bool | No | Whether to allow the bot to set message reactions |
| `progress_style` | string | No | `"legacy"` or `"compact"` (default). `"card"` is mapped to `"compact"` [platform/telegram/telegram.go:171-183]() |

**Session Key Generation:**
The session key format depends on `share_session_in_channel`:
-   **Default (false):** `telegram:{chatID}:{userID}` [platform/telegram/telegram.go:1020-1022]()
-   **Shared (true):** `telegram:{chatID}` [platform/telegram/telegram.go:1018-1019]()

**Sources:** [platform/telegram/telegram.go:136-194](), [platform/telegram/telegram.go:1017-1023]()

## Message Processing Flow

The following sequence diagram shows how Telegram updates flow from the Bot API through the platform adapter to the Engine:

```mermaid
sequenceDiagram
    participant TG as "Telegram Bot API"
    participant Bot as "go-telegram/bot"
    participant Platform as "platform/telegram/Platform"
    participant Engine as "core.Engine"
    
    TG->>Bot: "Long Poll Update"
    Bot->>Platform: "onUpdate(ctx, update)"
    Platform->>Platform: "handleUpdate(ctx, update)"
    
    alt "Update.Message != nil"
        Platform->>Platform: "Check allow_from list"
        Platform->>Platform: "Check isDirectedAtBot() (if Group)"
        
        alt "Photo / Voice / Audio"
            Platform->>TG: "GetFile(fileID)"
            TG-->>Platform: "File URL"
            Platform->>Platform: "Download file data"
            Note over Platform: "Convert to core.Message attachments"
        end
        
        Platform->>Engine: "handler(platform, core.Message)"
    else "Update.CallbackQuery != nil"
        Platform->>Platform: "handleCallbackQuery(ctx, callback)"
        Platform->>TG: "AnswerCallbackQuery"
        Platform->>Engine: "handler(platform, core.Message)"
    end
```

**Key Processing Logic:**

1.  **Deduplication:** The platform utilizes `core.MessageDedup` (if configured) to prevent processing the same update twice [platform/telegram/telegram.go:275-278]().
2.  **Group Filtering:** In group chats, `isDirectedAtBot()` checks if the message is a command for this bot, mentions the bot, or is a reply to the bot [platform/telegram/telegram.go:303-311](), [platform/telegram/telegram.go:572-632]().
3.  **File Downloads:** Photos, voice messages, and audio files are retrieved using `GetFile` and downloaded via the bot's download link [platform/telegram/telegram.go:731-745]().

**Sources:** [platform/telegram/telegram.go:275-350](), [platform/telegram/telegram.go:572-632](), [platform/telegram/telegram.go:731-745]()

## Message Types and Attachments

The Telegram platform processes multiple message types and converts them to the unified `core.Message` format:

### Text Messages
Text messages are extracted from `msg.Text`. If the message is a command directed at this bot (e.g., `/help@my_bot`), the `@my_bot` suffix is stripped [platform/telegram/telegram.go:332-343]().

### Media Attachments
-   **Photos:** The platform selects the highest resolution photo from the `Photo` array [platform/telegram/telegram.go:424-445]().
-   **Voice:** Voice messages are treated as audio attachments with an `ogg` format hint. Audio is converted to Opus if `telegramConvertAudioToOpus` is enabled [platform/telegram/telegram.go:449-470]().
-   **Audio:** Standard audio files are processed, extracting the format from the MIME type [platform/telegram/telegram.go:473-501]().

**Sources:** [platform/telegram/telegram.go:424-501]()

## Interactive Features: Inline Keyboards

Telegram inline keyboards provide button-based interactions for commands and permission requests.

### Sending Inline Keyboards
The `SendWithButtons` method converts `core.ButtonOption` into `models.InlineKeyboardButton` rows. It handles the construction of the `models.InlineKeyboardMarkup` object [platform/telegram/telegram.go:887-907]().

### Handling Callback Queries
When a user clicks a button, a `CallbackQuery` is received. The platform:
1.  Answers the query via `AnswerCallbackQuery` to clear the loading state on the client [platform/telegram/telegram.go:511-513]().
2.  Edits the original message to remove the buttons and show the user's selection [platform/telegram/telegram.go:525-533]().
3.  Forwards the button's data (e.g., `cmd:/help` or `perm:allow`) to the Engine as a new message [platform/telegram/telegram.go:548-557]().

**Sources:** [platform/telegram/telegram.go:503-570](), [platform/telegram/telegram.go:887-907]()

## Markdown to HTML Conversion

Telegram's Bot API supports a specific subset of HTML for text formatting. cc-connect includes a specialized converter `core.MarkdownToSimpleHTML` to bridge the gap between AI-generated Markdown and Telegram.

### Conversion Logic
The converter handles the following Markdown elements:
-   **Bold/Italic:** `**text**` to `<b>text</b>`, `*text*` to `<i>text</i>` [core/markdown_html.go:9-21]().
-   **Code:** Inline backticks to `<code>` and triple-backtick blocks to `<pre><code>` [core/markdown_html.go:30-46](), [core/markdown_html.go:165-191]().
-   **Links:** `[text](url)` to `<a href="url">text</a>` [core/markdown_html.go:48-53]().
-   **Lists:** Converts bullet points and numbered lists into plain text with indentation [core/markdown_html.go:240-246]().
-   **Blockquotes:** Supports standard and Obsidian-style callouts using `<blockquote>` [core/markdown_html.go:28-59]().
-   **Tables:** Renders buffered table rows inside a `<pre>` block with aligned columns [core/markdown_html.go:69-160]().

### Platform Usage
The platform applies this conversion in `Send`, `Reply`, and `UpdateMessage` using `ParseModeHTML` [platform/telegram/telegram.go:838](), [platform/telegram/telegram.go:863](), [platform/telegram/telegram.go:967](). If Telegram rejects the HTML (e.g., due to nesting errors), the platform falls back to sending the raw Markdown as plain text [platform/telegram/telegram.go:844-850]().

**Sources:** [core/markdown_html.go:1-250](), [platform/telegram/telegram.go:838-850]()

## Streaming Preview Updates

The Telegram platform supports real-time message updates via the `MessageUpdater` and `PreviewStarter` interfaces.

### Data Flow: Streaming Updates
The following diagram tracks the flow of streaming content from the Engine to the Telegram API.

```mermaid
graph LR
    subgraph "Core Logic"
        Engine["core.Engine"]
        StreamPrev["core.streamPreview"]
    end
    
    subgraph "Platform Adapter"
        StartPrev["Platform.SendPreviewStart()"]
        UpdMsg["Platform.UpdateMessage()"]
    end
    
    subgraph "Telegram Cloud"
        API["Telegram Bot API"]
    end
    
    Engine -->|appendText| StreamPrev
    StreamPrev -->|calls| StartPrev
    StreamPrev -->|calls| UpdMsg
    StartPrev -->|SendMessage| API
    UpdMsg -->|EditMessageText| API
```

1.  **Start:** When streaming begins, `SendPreviewStart` is called, which sends an initial message and returns a `replyContext` containing the `messageID` [platform/telegram/telegram.go:945-958]().
2.  **Update:** As more text arrives, `UpdateMessage` is called to edit the existing message text [platform/telegram/telegram.go:961-998]().
3.  **Progress Style:** The platform defaults to `"compact"` to enable progressive edits. Setting `progress_style = "legacy"` disables this, causing the engine to send the entire reply in one final call [platform/telegram/telegram.go:198-213]().

**Sources:** [platform/telegram/telegram.go:198-213](), [platform/telegram/telegram.go:945-998]()

## Command Registration

The platform automatically registers the agent's slash commands with Telegram so they appear in the bot's command menu.

-   **Validation:** Commands must be 1-32 characters, lowercase alphanumeric, and start with a letter [platform/telegram/telegram.go:1082-1098]().
-   **Truncation:** Descriptions are truncated to 256 characters to comply with API limits [platform/telegram/telegram.go:1047-1050]().
-   **Limit:** A maximum of 100 commands can be registered [platform/telegram/telegram.go:1058-1060]().

**Sources:** [platform/telegram/telegram.go:1033-1098]()

---

# Page: DingTalk

# DingTalk

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/plugin_platform_weibo.go](cmd/cc-connect/plugin_platform_weibo.go)
- [docs/dingtalk.md](docs/dingtalk.md)
- [docs/discord.md](docs/discord.md)
- [docs/slack.md](docs/slack.md)
- [docs/telegram.md](docs/telegram.md)
- [platform/dingtalk/dingtalk.go](platform/dingtalk/dingtalk.go)
- [platform/dingtalk/dingtalk_test.go](platform/dingtalk/dingtalk_test.go)
- [platform/line/line.go](platform/line/line.go)
- [platform/slack/slack.go](platform/slack/slack.go)
- [platform/wecom/wecom.go](platform/wecom/wecom.go)

</details>



This page documents the DingTalk platform adapter (`platform/dingtalk`), covering its configuration fields, connection model, message handling (including audio), authorization, and reply mechanics. For a general overview of how platform adapters fit into the broader system, see [Platform Integrations]().

---

## Overview

The DingTalk adapter connects cc-connect to DingTalk's bot platform using the **Stream mode** connection model. Instead of requiring a publicly accessible HTTP webhook, the adapter opens a persistent outbound connection to DingTalk's streaming API, which pushes incoming messages to the process in real time. This allows the bot to operate behind NAT or firewalls without inbound port exposure.

The adapter is implemented in [platform/dingtalk/dingtalk.go]().

---

## Configuration

### DingTalk App Setup

Before configuring cc-connect, create a bot app on the DingTalk Open Platform:

1. Go to [https://open-dev.dingtalk.com](https://open-dev.dingtalk.com) and create a new application.
2. Under **App Features > Bot**, enable the bot and select **Stream mode**.
3. Note your **AppKey** (`client_id`) and **AppSecret** (`client_secret`).
4. To use Work Notifications, note the **AgentId** (`agent_id`).

### `config.toml` Fields

Place the DingTalk block inside a `[[projects.platforms]]` section:

```toml
[[projects.platforms]]
type = "dingtalk"

[projects.platforms.options]
client_id                = "your-dingtalk-client-id"
client_secret            = "your-dingtalk-client-secret"
robot_code               = "your-robot-code"
agent_id                 = 123456789
allow_from               = "*"
share_session_in_channel = false
reaction_emoji           = "🤔Thinking"
done_emoji               = "none"
card_throttle_ms         = 300
```

| Field | Required | Type | Description |
|---|---|---|---|
| `client_id` | Yes | string | DingTalk AppKey [platform/dingtalk/dingtalk.go:95](). |
| `client_secret` | Yes | string | DingTalk AppSecret [platform/dingtalk/dingtalk.go:96](). |
| `robot_code` | No | string | Bot code. Falls back to `client_id` if omitted [platform/dingtalk/dingtalk.go:104-106](). |
| `agent_id` | No | int64 | Numeric Agent ID required for work notifications [platform/dingtalk/dingtalk.go:128-135](). |
| `allow_from` | No | string | Comma-separated list of allowed staff IDs. `"*"` permits all [platform/dingtalk/dingtalk.go:98-99](). |
| `share_session_in_channel` | No | bool | If `true`, all users in a conversation share one session [platform/dingtalk/dingtalk.go:100](). |
| `reaction_emoji` | No | string | Emoji added when processing starts. Default: `🤔Thinking` [platform/dingtalk/dingtalk.go:112-119](). |
| `done_emoji` | No | string | Emoji added when processing ends. Default: `none` [platform/dingtalk/dingtalk.go:120-124](). |
| `card_throttle_ms` | No | int | Throttle for AI Card updates. Default: `300` [platform/dingtalk/dingtalk.go:144-151](). |

Sources: [platform/dingtalk/dingtalk.go:94-167]()

---

## Registration and Initialization

The adapter self-registers with the core engine via Go's `init()` mechanism [platform/dingtalk/dingtalk.go:26-28]().

**Registration and Code Entity Mapping:**

```mermaid
sequenceDiagram
    participant main as "main.go"
    participant init as "dingtalk.init()"
    participant reg as "core.RegisterPlatform"
    participant engine as "Engine"
    participant new as "dingtalk.New()"

    main->>init: "package import"
    init->>reg: "RegisterPlatform(\"dingtalk\", New)"
    Note over reg: "Factory stored in platformFactories"
    engine->>reg: "CreatePlatform(\"dingtalk\", opts)"
    reg->>new: "New(opts)"
    new->>new: "parse agent_id & emoji config"
    new-->>engine: "&Platform{...}"
```

Sources: [platform/dingtalk/dingtalk.go:26-28](), [platform/dingtalk/dingtalk.go:94-167]()

---

## Connection Model: Stream Mode

DingTalk's Stream mode uses the `dingtalk-stream-sdk-go` library to establish a WebSocket-based long connection. The adapter implements a raw frame handler to capture the full JSON payload, preventing the SDK from dropping fields like `repliedMsg` [platform/dingtalk/dingtalk.go:181-185]().

**Stream Lifecycle and SDK Interaction:**

```mermaid
sequenceDiagram
    participant E as "Engine"
    participant P as "Platform.Start"
    participant SC as "dingtalkClient.StreamClient"
    participant API as "DingTalk Stream API"
    participant ORM as "Platform.onRawMessage"

    E->>P: "Start(handler)"
    P->>SC: "NewStreamClient(WithAppCredential(...))"
    P->>SC: "RegisterRouter(SubscriptionTypeKCallback, ...)"
    Note over P,SC: "Raw router captures full JSON data"
    
    loop Reconnect Loop
        P->>SC: "Start(ctx)"
        SC->>API: "establish outbound WS"
        Note over SC,API: "SDK handles keepalive internally"
        API-->>SC: "connection closed/error"
        P->>P: "Wait 3s before retry"
    end
    
    loop Message Events
        API->>SC: "push DataFrame"
        SC->>ORM: "onRawMessage(df.Data)"
        ORM->>E: "handler(p, msg)"
    end
```

Sources: [platform/dingtalk/dingtalk.go:171-225]()

---

## Message Handling

### Incoming Message Pipeline

The `onRawMessage` method unmarshals the raw DingTalk payload into a local `chatbot.BotCallbackDataModel`. It handles message deduplication using `p.dedup.IsDuplicate` [platform/dingtalk/dingtalk.go:235-242]().

### Rich Text and Quoted Messages
Unlike standard SDK models, the adapter uses a custom `richTextContent` struct [platform/dingtalk/dingtalk.go:42-46]() to capture quoted messages (`repliedMsg`). If a user replies to a previous message, the adapter extracts the quoted text and prepends it to the current content, truncated to 4000 runes [platform/dingtalk/dingtalk.go:283-305]().

### Audio Processing
When an `audio` message is received:
1. The adapter extracts the `downloadCode` [platform/dingtalk/dingtalk.go:343]().
2. It calls `p.downloadAudio(downloadCode)` to fetch binary data via the DingTalk Media API [platform/dingtalk/dingtalk.go:352]().
3. If download fails, it falls back to DingTalk's built-in `recognition` text [platform/dingtalk/dingtalk.go:356-372]().
4. Successful downloads are wrapped in `core.AudioAttachment` [platform/dingtalk/dingtalk.go:377-381]().

Sources: [platform/dingtalk/dingtalk.go:30-57](), [platform/dingtalk/dingtalk.go:227-383]()

---

## Sending Replies

### Reply Context
The `replyContext` stores the state needed for response routing [platform/dingtalk/dingtalk.go:30-37]():
- `sessionWebhook`: The ephemeral callback URL provided by DingTalk.
- `messageID`: The ID of the user's message, used for status reactions.
- `isGroup`: Boolean flag for group vs. private chat routing.

### Markdown Preprocessing
DingTalk's markdown renderer has specific quirks regarding indentation and line breaks. The `preprocessDingTalkMarkdown` function [platform/dingtalk/dingtalk.go:446-480]() applies the following:
- **Indentation**: Replaces leading spaces with `\u00A0` (non-breaking spaces) outside of code blocks to prevent DingTalk from stripping them [platform/dingtalk/dingtalk.go:462-465]().
- **Line Breaks**: Appends double spaces (`  \n`) to force single newlines to render correctly [platform/dingtalk/dingtalk.go:468-478]().

**Reply Flow:**

```mermaid
flowchart LR
    E["Engine"] --> R["Platform.Reply"]
    R --> MD["preprocessDingTalkMarkdown"]
    MD --> WEB["POST to sessionWebhook"]
    WEB --> SUCCESS["200 OK"]
    WEB --> FAIL["Fallback: sendWorkNotification"]
```

Sources: [platform/dingtalk/dingtalk.go:399-444](), [platform/dingtalk/dingtalk.go:446-480]()

---

## API Token Management

The adapter maintains an internal `accessToken` for operations that cannot use the ephemeral webhook (e.g., proactive notifications or status reactions).
- **Thread Safety**: Access is protected by `p.tokenMu` [platform/dingtalk/dingtalk.go:509-524]().
- **Caching**: Tokens are cached until `tokenExpiry` [platform/dingtalk/dingtalk.go:514]().
- **Concurrent Access**: The implementation is verified to handle concurrent token requests safely [platform/dingtalk/dingtalk_test.go:23-62]().

Sources: [platform/dingtalk/dingtalk.go:509-555](), [platform/dingtalk/dingtalk_test.go:23-62]()

---

# Page: QQ and QQ Bot

# QQ and QQ Bot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platform/qq/qq.go](platform/qq/qq.go)
- [platform/qqbot/qqbot.go](platform/qqbot/qqbot.go)
- [platform/qqbot/qqbot_test.go](platform/qqbot/qqbot_test.go)

</details>



This document describes the two separate QQ platform integrations in cc-connect:
- **QQ Bot** (`qqbot`): Official QQ Bot API v2 implementation using the WebSocket gateway protocol.
- **QQ** (`qq`): Unofficial QQ integration via OneBot v11 protocol (for clients like NapCat, LLOneBot, Lagrange).

Both integrations connect to QQ's messaging platform but use different protocols and authentication mechanisms. The official QQ Bot API is recommended for production use, while the OneBot integration enables use of self-hosted QQ clients and support for features like voice messages.

---

## Architecture Overview

Both platforms implement the `core.Platform` interface but differ significantly in their connection methods and capabilities.

### Platform Comparison

| Feature | QQ Bot (Official) | QQ (OneBot v11) |
|---------|-------------------|-----------------|
| **Implementation File** | [platform/qqbot/qqbot.go:1-22]() | [platform/qq/qq.go:1-19]() |
| **Connection Type** | WebSocket Gateway (official) | Forward WebSocket (third-party) |
| **Authentication** | OAuth2 (`app_id` + `app_secret`) | Bearer token (optional) |
| **Gateway Protocol** | Opcode-based (Identify/Resume) | Event/API call pattern |
| **Message Types** | `GROUP_AT_MESSAGE_CREATE`, `C2C_MESSAGE_CREATE` | OneBot message events |
| **Image Support** | Via attachment download | Via URL download from segments |
| **Audio Support** | No | Yes (silk/amr/mp3) |
| **Markdown Support** | Yes (via `markdown_support` flag) | No |
| **Resume Session** | Yes (via `session_id` + `lastSeq`) | No |

**Sources:** [platform/qqbot/qqbot.go:64-101](), [platform/qq/qq.go:29-44]()

---

## QQ Bot Platform (Official API v2)

The `qqbot` platform implements the official QQ Bot API v2 using a WebSocket gateway protocol. It provides production-grade reliability with session resumption, automatic reconnection, and proper OAuth2 token management.

### Configuration

The `New` function in [platform/qqbot/qqbot.go:149-183]() initializes the platform with the following options:

- `app_id`: Application ID from QQ Bot developer portal.
- `app_secret`: Application secret for OAuth2 token generation.
- `sandbox`: Use sandbox API base URL if true.
- `intents`: Gateway intent flags (default is `GROUP_AT_MESSAGE_CREATE | INTERACTION_CREATE`).
- `markdown_support`: Enables `msg_type: 2` for sending markdown content.
- `allow_from`: Whitelist of authorized user OpenIDs.

**Sources:** [platform/qqbot/qqbot.go:28-49](), [platform/qqbot/qqbot.go:149-183]()

### WebSocket Gateway Protocol

The QQ Bot gateway uses an opcode-based protocol for connection management and event dispatch.

```mermaid
sequenceDiagram
    participant P as "platform/qqbot/Platform"
    participant API as "QQ Bot API"
    participant GW as "Gateway WebSocket"
    
    P->>API: "refreshToken() -> POST /app/getAppAccessToken"
    API-->>P: "access_token, expires_in"
    
    P->>API: "connectGateway() -> GET /gateway/bot"
    API-->>P: "gateway URL"
    
    P->>GW: "websocket.Dialer.Dial()"
    GW-->>P: "opHello (10) [heartbeat_ms]"
    
    P->>GW: "opIdentify (2) [token, intents]"
    GW-->>P: "opDispatch (0) [READY: sessionID]"
    
    loop "Heartbeat Loop"
        P->>GW: "opHeartbeat (1) [lastSeq]"
        GW-->>P: "opHeartbeatACK (11)"
    end
    
    GW-->>P: "opDispatch (0) [GROUP_AT_MESSAGE_CREATE]"
    P->>P: "handleGroupMessage()"
```

**Gateway Opcodes:**
- `opDispatch` (0): Event from server (e.g., `READY`, `RESUMED`, `GROUP_AT_MESSAGE_CREATE`).
- `opHeartbeat` (1): Client heartbeat.
- `opIdentify` (2): Initial authentication.
- `opResume` (6): Reconnect with `sessionID` to replay missed events.
- `opHello` (10): Server sends heartbeat interval on connect.

**Sources:** [platform/qqbot/qqbot.go:52-61](), [platform/qqbot/qqbot.go:188-210]()

### Message Sending and Passive Replies

When replying to an incoming message, the platform uses "passive reply" mode by including the original event's `msg_id`. Multiple replies to the same event require incrementing `msg_seq` counters.

```mermaid
graph TB
    subgraph "platform/qqbot/Platform.Send"
        Split["core.SplitMessageCodeFenceAware"]
        Loop["For each chunk"]
        SendMsg["sendMessage(rctx, chunk)"]
    end

    subgraph "sendMessage"
        CheckID{"rctx.eventMsgID != ''?"}
        NextSeq["nextMsgSeq(eventMsgID)"]
        BuildBody["Build JSON body with msg_id & msg_seq"]
        API["apiRequest('POST', url, body)"]
    end

    Split --> Loop
    Loop --> SendMsg
    SendMsg --> CheckID
    CheckID -- Yes --> NextSeq
    NextSeq --> BuildBody
    CheckID -- No --> BuildBody
    BuildBody --> API
```

**msg_seq Management:**
- Each `eventMsgID` has a separate counter starting at 1.
- `msgSeqMap` stores `msgSeqEntry` objects with a 5-minute TTL to prevent memory leaks.
- `nextMsgSeq` handles atomic increments and eviction of expired entries.

**Sources:** [platform/qqbot/qqbot.go:94-107](), [platform/qqbot/qqbot.go:218-231]()

---

## QQ Platform (OneBot v11)

The `qq` platform connects to OneBot v11-compatible implementations (NapCat, LLOneBot, Lagrange) via forward WebSocket.

### Configuration

The `New` function in [platform/qq/qq.go:46-67]() initializes the platform:

- `ws_url`: Forward WebSocket URL (default: `ws://127.0.0.1:3001`).
- `token`: Optional access token sent in the `Authorization` header.
- `allow_from`: Whitelist of authorized QQ numbers.
- `http_url`: Optional OneBot HTTP API URL for secondary operations.

**Sources:** [platform/qq/qq.go:46-67]()

### OneBot Protocol and API Calls

The OneBot v11 protocol uses a single WebSocket connection for both event reception and API calls. API responses are matched to requests using an `echo` field.

```mermaid
sequenceDiagram
    participant P as "platform/qq/Platform"
    participant OB as "OneBot WebSocket"
    
    P->>OB: "Dial wsURL"
    P->>OB: "callAPI('get_login_info') [echo: 1]"
    OB-->>P: "Response [echo: 1, user_id, nickname]"
    
    loop "readLoop()"
        OB-->>P: "Raw Event"
        P->>P: "json.Unmarshal(raw)"
        alt "Is API Response (has echo)"
            P->>P: "p.echoCh.LoadAndDelete(echo)"
            P->>P: "Send raw to waiting chan"
        else "Is Event (post_type: message)"
            P->>P: "handleMessage(payload)"
        end
    end
```

**API Call Implementation:**
- `callAPI` generates a unique `echo` ID using `echoSeq`.
- It creates a channel, stores it in `echoCh`, and waits for the response.
- The `readLoop` goroutine routes incoming messages based on the presence of the `echo` field.

**Sources:** [platform/qq/qq.go:110-149](), [platform/qq/qq.go:37-38]()

### Message Parsing and Audio Support

OneBot messages are parsed from segment arrays or raw strings. Supported segment types include `text`, `image`, and `record` (audio).

**Audio Processing:**
- `parseMessage` detects `record` segments.
- It extracts audio data from the provided `url` or `file`.
- The resulting `core.AudioAttachment` is passed to the core handler for STT processing.

**Sources:** [platform/qq/qq.go:258-261]()

---

## Session Management

Both platforms implement session key generation to route conversations to the correct agent context.

### Session Key Formats

| Platform | Type | Format |
|----------|------|--------|
| **qqbot** | Group (Shared) | `qqbot:g:{groupOpenID}` |
| **qqbot** | Group (Private) | `qqbot:{groupOpenID}:{userOpenID}` |
| **qqbot** | C2C | `qqbot:{userOpenID}` |
| **qq** | Group (Shared) | `qq:g:{groupID}` |
| **qq** | Group (Private) | `qq:{groupID}:{userID}` |
| **qq** | Private | `qq:{userID}` |

**Sources:** [platform/qqbot/qqbot.go:115-121](), [platform/qq/qq.go:217-226]()

### Deduplication and Old Message Filtering

Both platforms use `core.MessageDedup` and `core.IsOldMessage` to ensure stability:
- **Deduplication**: Prevents processing the same message twice during reconnection.
- **Old Message Filter**: Ignores messages sent while the bot was offline to prevent "reply storms" on startup.

**Sources:** [platform/qqbot/qqbot.go:91-92](), [platform/qq/qq.go:182-193]()

---

# Page: Other Platforms

# Other Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/claudecode/project_env_test.go](agent/claudecode/project_env_test.go)
- [cmd/cc-connect/plugin_platform_matrix.go](cmd/cc-connect/plugin_platform_matrix.go)
- [cmd/cc-connect/plugin_platform_max.go](cmd/cc-connect/plugin_platform_max.go)
- [cmd/cc-connect/plugin_platform_webex.go](cmd/cc-connect/plugin_platform_webex.go)
- [cmd/cc-connect/plugin_platform_wps_xiezuo.go](cmd/cc-connect/plugin_platform_wps_xiezuo.go)
- [cmd/cc-connect/plugin_platform_yuanbao.go](cmd/cc-connect/plugin_platform_yuanbao.go)
- [cmd/cc-connect/yuanbao.go](cmd/cc-connect/yuanbao.go)
- [docs/matrix.md](docs/matrix.md)
- [docs/matrix.zh-CN.md](docs/matrix.zh-CN.md)
- [docs/max-webhook.md](docs/max-webhook.md)
- [docs/wecom.md](docs/wecom.md)
- [docs/wps-xiezuo.md](docs/wps-xiezuo.md)
- [platform/dingtalk/dingtalk.go](platform/dingtalk/dingtalk.go)
- [platform/dingtalk/dingtalk_test.go](platform/dingtalk/dingtalk_test.go)
- [platform/discord/discord.go](platform/discord/discord.go)
- [platform/discord/discord_test.go](platform/discord/discord_test.go)
- [platform/line/line.go](platform/line/line.go)
- [platform/max/max.go](platform/max/max.go)
- [platform/max/max_test.go](platform/max/max_test.go)
- [platform/slack/slack.go](platform/slack/slack.go)
- [platform/telegram/telegram.go](platform/telegram/telegram.go)
- [platform/telegram/telegram_test.go](platform/telegram/telegram_test.go)
- [platform/webex/client.go](platform/webex/client.go)
- [platform/webex/client_test.go](platform/webex/client_test.go)
- [platform/webex/types.go](platform/webex/types.go)
- [platform/webex/webex.go](platform/webex/webex.go)
- [platform/webex/webex_reply.go](platform/webex/webex_reply.go)
- [platform/webex/webex_test.go](platform/webex/webex_test.go)
- [platform/wecom/message_split.go](platform/wecom/message_split.go)
- [platform/wecom/websocket.go](platform/wecom/websocket.go)
- [platform/wecom/websocket_outbound_media.go](platform/wecom/websocket_outbound_media.go)
- [platform/wecom/websocket_test.go](platform/wecom/websocket_test.go)
- [platform/wecom/wecom.go](platform/wecom/wecom.go)
- [platform/weibo/weibo.go](platform/weibo/weibo.go)
- [platform/weibo/weibo_test.go](platform/weibo/weibo_test.go)
- [platform/weixin/cdn.go](platform/weixin/cdn.go)
- [platform/weixin/client.go](platform/weixin/client.go)
- [platform/weixin/media_inbound.go](platform/weixin/media_inbound.go)
- [platform/weixin/media_outbound.go](platform/weixin/media_outbound.go)
- [platform/weixin/media_outbound_test.go](platform/weixin/media_outbound_test.go)
- [platform/weixin/types.go](platform/weixin/types.go)
- [platform/weixin/weixin.go](platform/weixin/weixin.go)
- [platform/weixin/weixin_test.go](platform/weixin/weixin_test.go)
- [platform/wps-xiezuo/wpsxiezuo.go](platform/wps-xiezuo/wpsxiezuo.go)
- [platform/wps-xiezuo/wpsxiezuo_test.go](platform/wps-xiezuo/wpsxiezuo_test.go)
- [platform/yuanbao/platform.go](platform/yuanbao/platform.go)
- [platform/yuanbao/proto.go](platform/yuanbao/proto.go)
- [platform/yuanbao/proto_test.go](platform/yuanbao/proto_test.go)
- [platform/yuanbao/sign.go](platform/yuanbao/sign.go)

</details>



This page documents the technical implementation and integration details for **Slack**, **Discord**, **Telegram**, **DingTalk**, **LINE**, **WeChat Work (WeCom)**, **personal WeChat (Weixin)**, **Matrix**, **WPS**, **Webex**, **Tuitui**, **Yuanbao**, and **Weibo**. These integrations allow AI agents to interact with users across a diverse set of messaging ecosystems using persistent WebSocket connections, long-polling, and HTTP webhooks.

## Platform Architecture Overview

The platforms covered here implement the `core.Platform` interface [core/interfaces.go:20-27](). They are registered in the global platform registry via `init()` functions [core/registry.go:12-14]().

### Connection Model Comparison

| Platform | Protocol | Implementation Strategy | File Path |
| :--- | :--- | :--- | :--- |
| **Slack** | WebSocket | Socket Mode (Events API) | [platform/slack/slack.go:135-158]() |
| **Discord** | WebSocket | Gateway Protocol | [platform/discord/discord.go:68-73]() |
| **Telegram** | HTTP | Long Polling with Backoff | [platform/telegram/telegram.go:231-280]() |
| **DingTalk** | WebSocket | DingTalk Stream SDK | [platform/dingtalk/dingtalk.go:171-222]() |
| **WeCom (WS)** | WebSocket | 智能机器人长连接 (Long Connection) | [platform/wecom/websocket.go:153-185]() |
| **WeCom (HTTP)** | HTTP | Encrypted Webhook Callback | [platform/wecom/wecom.go:215-234]() |
| **LINE** | HTTP | Webhook Callback | [platform/line/line.go:44-98]() |
| **Weixin** | HTTP | iLink Bot Long-Polling | [platform/weixin/weixin.go:49-90]() |
| **Matrix** | HTTP | CS API Sync | [platform/matrix/matrix.go:1-100]() |
| **Webex** | HTTP | Webhook Callback | [platform/webex/webex.go:1-50]() |

### System Entity Mapping
The following diagram bridges the high-level platform concepts to the specific Go structs and handlers used in the codebase.

Title: Platform to Code Entity Mapping
```mermaid
graph TD
    subgraph "Messaging Platforms"
        SlackAPI["Slack SocketMode"]
        DiscordAPI["Discord Gateway"]
        WeComAPI["WeCom Callback/WS"]
        WeixinAPI["iLink API"]
        DingTalkAPI["DingTalk Stream"]
    end

    subgraph "cc-connect Platform Entities"
        SlackP["slack.Platform struct"]
        DiscordP["discord.Platform struct"]
        WeComP["wecom.Platform / WSPlatform"]
        WeixinP["weixin.Platform struct"]
        DingP["dingtalk.Platform struct"]
    end

    subgraph "Core Processing"
        Handler["core.MessageHandler func"]
        Engine["core.Engine.handleMessage"]
    end

    SlackAPI -->|"socketmode.Event"| SlackP
    DiscordAPI -->|"discordgo.Session"| DiscordP
    WeComAPI -->|"xmlMessage / wsFrame"| WeComP
    WeixinAPI -->|"weixinMessage"| WeixinP
    DingTalkAPI -->|"payload.DataFrame"| DingP

    SlackP -->|"core.Message"| Handler
    DiscordP -->|"core.Message"| Handler
    WeComP -->|"core.Message"| Handler
    WeixinP -->|"core.Message"| Handler
    DingP -->|"core.Message"| Handler

    Handler --> Engine
```
**Sources:** [platform/slack/slack.go:32-44](), [platform/discord/discord.go:47-73](), [platform/wecom/wecom.go:68-85](), [platform/weixin/weixin.go:49-90](), [platform/dingtalk/dingtalk.go:69-92]()

---

## Discord Integration

The Discord platform uses the `discordgo` library to connect to the Discord Gateway via WebSocket [platform/discord/discord.go:68-73]().

### Thread Isolation and Session Management
Discord supports advanced session isolation using threads:
*   **Thread Isolation**: When `threadIsolation` is enabled, each thread is treated as a unique session [platform/discord/discord.go:217-219]().
*   **Reply Context**: The `replyContext` struct [platform/discord/discord.go:27-31]() tracks `channelID`, `messageID`, and `threadID` to ensure replies are routed correctly.
*   **Progress Styles**: Supports `legacy`, `compact`, and `card` styles for displaying agent progress [platform/discord/discord.go:104-116]().

### Interaction Handling
The platform handles both standard messages and **Application Commands**. For interactions, it uses `interactionReplyCtx` [platform/discord/discord.go:36-41]() to manage deferred responses.

**Sources:** [platform/discord/discord.go:1-150](), [platform/discord/discord_test.go:84-132]()

---

## Telegram Integration

Telegram uses a long-polling mechanism with a robust reconnection loop [platform/telegram/telegram.go:231-280]().

*   **Connection Resilience**: Implements `connectLoop` [platform/telegram/telegram.go:231-255]() with exponential backoff [platform/telegram/telegram.go:131-135]().
*   **Lifecycle Management**: Uses `PlatformLifecycleHandler` [platform/telegram/telegram.go:119-121]() to notify the core system of status changes.
*   **Progress Styles**: Supports `legacy` and `compact` (mapped from `card`) [platform/telegram/telegram.go:171-182]().

**Sources:** [platform/telegram/telegram.go:107-194](), [platform/telegram/telegram_test.go:233-274]()

---

## DingTalk Integration

DingTalk utilizes the `dingtalk-stream-sdk-go` for WebSocket-based communication, avoiding the need for public inbound ports [platform/dingtalk/dingtalk.go:174-176]().

*   **Raw Frame Handling**: Uses `RegisterRouter` for `payload.BotMessageCallbackTopic` to access original JSON, preserving fields like `isReplyMsg` [platform/dingtalk/dingtalk.go:181-185]().
*   **AI Cards**: Supports specialized card templates (`card_template_id`) with configurable throttling [platform/dingtalk/dingtalk.go:138-152]().
*   **Rich Text**: Parses `richTextContent` to handle quoted messages and replies [platform/dingtalk/dingtalk.go:39-46]().

**Sources:** [platform/dingtalk/dingtalk.go:1-185]()

---

## Slack Integration

The Slack platform uses **Socket Mode**, allowing the bot to receive events over a WebSocket connection [platform/slack/slack.go:135-158]().

### Session Scoping
Slack supports flexible session mapping via `session_scope` [platform/slack/slack.go:74-93]():
*   `user`: One session per (channel, user) [platform/slack/slack.go:99]().
*   `channel`: One session per channel [platform/slack/slack.go:97]().
*   `thread`: One session per thread root timestamp [platform/slack/slack.go:98]().

**Sources:** [platform/slack/slack.go:1-160]()

---

## WeChat Work (WeCom) Integration

cc-connect supports standard **HTTP Webhooks** and **WebSocket Long Connection**.

### WebSocket Mode
Implemented as `WSPlatform` [platform/wecom/websocket.go:27-40]().
*   **Protocol**: Uses `wsFrame` with `cmd`, `headers` (containing `req_id`), and `body` [platform/wecom/websocket.go:62-68]().
*   **Heartbeats**: Maintains connection via `wsPingInterval` (30s) and tracks `missedPong` counts [platform/wecom/websocket.go:18-23]().
*   **Message Splitting**: Large responses are split using `splitByBytes` to stay within platform limits [platform/wecom/websocket_test.go:25-50]().

### HTTP Webhook Mode
Handles encrypted XML payloads [platform/wecom/wecom.go:35-56]().
*   **Deduplication**: Uses `msgDedup` to ignore retries within a 60-second window [platform/wecom/wecom.go:90-116]().

**Sources:** [platform/wecom/wecom.go:1-199](), [platform/wecom/websocket.go:1-140]()

---

## Personal WeChat (Weixin) Integration

The `weixin` package uses the **iLink Bot HTTP API** [platform/weixin/weixin.go:49-90]().

*   **Persistence**: Saves the `get_updates` cursor to `get_updates.buf` [platform/weixin/weixin.go:227-235]() to prevent message loss.
*   **Media Handling**: Downloads inbound images/audio via `collectInboundMedia` [platform/weixin/weixin_test.go:79-122]().
*   **Typing Status**: Manages `typingTickets` to simulate active agent status [platform/weixin/weixin.go:88-95]().

**Sources:** [platform/weixin/weixin.go:1-198](), [platform/weixin/weixin_test.go:1-122]()

---

## Data Flow: Platform to Engine

Title: Message Normalization Data Flow
```mermaid
sequenceDiagram
    participant P as Platform Adapter
    participant M as core.Message
    participant H as core.MessageHandler
    participant E as core.Engine

    Note over P: Receive Raw Event (JSON/XML/WS)
    P->>P: Extract UserID, Content, MsgID
    P->>P: Download Media (if any)
    P->>M: New instance
    M->>M: Set SessionKey (e.g. "slack:C1:U1")
    M->>M: Populate Content, Images, Audio
    P->>H: Invoke handler(P, M)
    H->>E: handleMessage(P, M)
    E->>E: Route to Agent / Command
```

### Key Normalized Fields
*   **SessionKey**: Formatted as `platform:identifier` to isolate conversations [platform/slack/slack.go:103-115](), [platform/discord/discord.go:209-214]().
*   **ReplyCtx**: Stores platform-specific metadata like `thread_ts` (Slack) [platform/slack/slack.go:27-30]() or `sessionWebhook` (DingTalk) [platform/dingtalk/dingtalk.go:30-37]().

**Sources:** [platform/slack/slack.go:27-30](), [platform/discord/discord.go:194-214](), [platform/dingtalk/dingtalk.go:30-37]()

---

# Page: Agent Integrations

# Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [agent/cursor/cursor.go](agent/cursor/cursor.go)
- [agent/cursor/cursor_concurrent_test.go](agent/cursor/cursor_concurrent_test.go)
- [agent/gemini/gemini.go](agent/gemini/gemini.go)
- [agent/opencode/opencode.go](agent/opencode/opencode.go)
- [agent/opencode/opencode_model_test.go](agent/opencode/opencode_model_test.go)
- [agent/qoder/qoder.go](agent/qoder/qoder.go)
- [agent/qoder/qoder_test.go](agent/qoder/qoder_test.go)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [npm/package.json](npm/package.json)

</details>



This page provides a high-level overview of the agent adapter architecture in `cc-connect`. It describes the interface contracts that all agent adapters must satisfy, the self-registration pattern, and how adapters manage AI coding agent subprocesses.

For deep dives into specific agent implementations, see the child pages:
- [Claude Code Agent](#5.1) — Detailed integration for the `claude` CLI, including JSON streaming, permission handling, and provider management.
- [Other Agents](#5.2) — Documentation for Cursor (ACP), Gemini CLI, Codex, iFlow, Qoder, OpenCode, Reasonix, Devin, and Pi agent integrations.

---

## Overview

The `agent/` directory contains packages for each supported AI coding assistant. Each package is self-contained and registers itself with the core engine using `core.RegisterAgent` [core/registry.go:20-22](). The engine remains agnostic of concrete agent types, interacting only through the interfaces defined in `core/interfaces.go`.

| Package | Agent CLI | Registration Key | Source |
|---|---|---|---|
| `agent/claudecode/` | `claude` | `"claudecode"` | [agent/claudecode/claudecode.go:24]() |
| `agent/cursor/` | `agent` | `"cursor"` | [agent/cursor/cursor.go:23]() |
| `agent/gemini/` | `gemini` | `"gemini"` | [agent/gemini/gemini.go:22]() |
| `agent/opencode/` | `opencode` | `"opencode"` | [agent/opencode/opencode.go:23]() |
| `agent/qoder/` | `qodercli` | `"qoder"` | [agent/qoder/qoder.go:17]() |

Sources: [CLAUDE.md:18-28](), [AGENTS.md:18-29](), [Makefile:36-39]()

---

## Architecture and Interface Contracts

The integration bridges "Natural Language Space" (messages from platforms) to "Code Entity Space" (CLI tools and file systems) by wrapping CLI agents in a standard Go interface.

### Agent Interface Bridge

```mermaid
graph TD
    subgraph "Natural Language Space (Platforms)"
        User["User Message"]
    end

    subgraph "cc-connect Core"
        Engine["core.Engine"]
        Session["core.AgentSession"]
    end

    subgraph "Code Entity Space (CLI Agents)"
        CC["agent/claudecode/Agent"]
        Proc["exec.Cmd (Subprocess)"]
        WorkDir["workDir (File System)"]
    end

    User --> Engine
    Engine --> Session
    Session -- "StartSession()" --> CC
    CC -- "core.BuildSpawnCommand()" --> Proc
    Proc -- "Tool Use" --> WorkDir
```
Sources: [core/interfaces.go:75-110](), [agent/claudecode/claudecode.go:36-62](), [agent/claudecode/session.go:140-141]()

### Key Interfaces

- **`core.Agent`**: The top-level factory. It manages session creation via `StartSession` and lists existing sessions via `ListSessions` [core/interfaces.go:75-82]().
- **`core.AgentSession`**: Represents a single active subprocess. It handles `Send()` for prompts, `Events()` for streaming JSON output, and `RespondPermission()` for tool-use authorization [core/interfaces.go:84-98]().
- **`core.SessionEnvInjector`**: Allows agents to receive per-session environment variables like `CC_PROJECT` and `CC_SESSION_KEY` [core/interfaces.go:40-42]().
- **`core.PlatformPromptInjector`**: Allows agents to receive platform-specific formatting instructions (e.g., Slack's `mrkdwn`) before a session starts [core/interfaces.go:54-56]().

---

## Subprocess Management

Each agent adapter uses `os/exec` to drive a headless CLI. Communication typically happens over `stdin` and `stdout` using structured JSON (e.g., `--output-format stream-json`).

**Subprocess Interaction Model**

```mermaid
sequenceDiagram
    participant E as "core.Engine"
    participant A as "agent/claudecode/claudeSession"
    participant C as "CLI Subprocess (claude)"

    E->>A: StartSession(ctx, id)
    A->>C: exec.Command("claude", "--output-format", "stream-json", ...)
    Note over A,C: Pipes: Stdin (JSON), Stdout (JSON Stream)
    E->>A: Send("Refactor this function")
    A->>C: Write to Stdin: {"type": "prompt", "text": "..."}
    C-->>A: Read from Stdout: {"type": "text", "content": "..."}
    A-->>E: Emit core.Event
```
Sources: [agent/claudecode/session.go:54-100](), [agent/claudecode/session.go:170-188](), [agent/claudecode/session.go:204]()

---

## Optional Capability Interfaces

Adapters can implement optional interfaces to enable advanced features in the chat interface. The engine performs type assertions to check for these capabilities.

| Interface | Purpose | Related Slash Command |
|---|---|---|
| `ModelSwitcher` | Change LLM models at runtime | `/model` |
| `ModeSwitcher` | Toggle permission/safety modes | `/mode` |
| `ProviderSwitcher` | Switch between API providers (Anthropic, Bedrock, etc.) | `/provider` |
| `MemoryFileProvider` | Locate agent instruction files (e.g., `CLAUDE.md`, `AGENTS.md`) | `/memory` |
| `SkillProvider` | Locate agent skill/tool directories | `/skill` |
| `ContextCompressor` | Send commands to shrink context window | `/compact` |

Sources: [core/interfaces.go:128-175](), [agent/qoder/qoder.go:133-189](), [agent/cursor/cursor.go:237-247]()

---

## Permission Modes

Every adapter implements a mapping between `cc-connect` permission modes and CLI flags. 

| Mode | Behavior | Claude CLI Flag | Cursor/Qoder Alias |
|---|---|---|---|
| `default` | Every tool call requires user approval | (Default) | `default` |
| `acceptEdits` | Auto-approve file edits, ask for others | `--permission-mode acceptEdits` | `auto_edit` |
| `plan` | Plan only, no execution until approved | `--permission-mode plan` | `plan` |
| `auto` | Automatic permission classifier | `--permission-mode auto` | `auto` |
| `bypassPermissions` | Auto-approve everything | `--permission-mode bypassPermissions` | `yolo`, `force` |

Sources: [agent/claudecode/claudecode.go:30-35](), [agent/cursor/cursor.go:70-81](), [agent/qoder/qoder.go:56-63](), [agent/gemini/gemini.go:90-101]()

---

## System Prompt Injection

The `AgentSystemPrompt()` function [core/interfaces.go:61-125]() provides a standardized set of instructions to the agent. This informs the agent how to:
1. **Send files/images** back to the platform using `cc-connect send` [core/interfaces.go:67-76]().
2. **Schedule tasks** using `cc-connect cron add` [core/interfaces.go:77-97]().
3. **Relay messages** to other bots using `cc-connect relay send` [core/interfaces.go:98-110]().

Agents that implement `SystemPromptSupporter` natively inject these instructions (e.g., via `--append-system-prompt` in Claude) [core/interfaces.go:131-133]().

Sources: [core/interfaces.go:61-125](), [agent/claudecode/session.go:87-92](), [CHANGELOG.md:21-23]()

---

# Page: Claude Code Agent

# Claude Code Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/claudecode/claude_usage.go](agent/claudecode/claude_usage.go)
- [agent/claudecode/claude_usage_test.go](agent/claudecode/claude_usage_test.go)
- [agent/claudecode/claudecode.go](agent/claudecode/claudecode.go)
- [agent/claudecode/claudecode_test.go](agent/claudecode/claudecode_test.go)
- [agent/claudecode/proc_unix.go](agent/claudecode/proc_unix.go)
- [agent/claudecode/proc_unix_test.go](agent/claudecode/proc_unix_test.go)
- [agent/claudecode/proc_windows.go](agent/claudecode/proc_windows.go)
- [agent/claudecode/provider_env_test.go](agent/claudecode/provider_env_test.go)
- [agent/claudecode/provider_integration_test.go](agent/claudecode/provider_integration_test.go)
- [agent/claudecode/session.go](agent/claudecode/session.go)
- [agent/claudecode/session_test.go](agent/claudecode/session_test.go)
- [agent/codex/provider_switch_test.go](agent/codex/provider_switch_test.go)
- [core/dir_history.go](core/dir_history.go)
- [core/message.go](core/message.go)
- [core/message_test.go](core/message_test.go)
- [core/redact.go](core/redact.go)

</details>



The `claudecode` agent adapter wraps the `claude` CLI binary and manages bidirectional JSON communication over stdin/stdout. This page documents the `Agent` struct in [agent/claudecode/claudecode.go](), the `claudeSession` subprocess lifecycle in [agent/claudecode/session.go](), permission handling, provider switching, and session persistence in `~/.claude/projects/`.

---

## Agent Registration and Construction

The `claudecode` package registers itself via `init()` at [agent/claudecode/claudecode.go:23-25]():

```go
func init() {
	core.RegisterAgent("claudecode", New)
}
```

The `New` factory function constructs an `Agent` from options map and validates the working directory at [agent/claudecode/claudecode.go:127-134]().

The `Agent` struct at [agent/claudecode/claudecode.go:36-76]() holds:

| Field | Type | Purpose |
|---|---|---|
| `workDir` | string | Working directory for subprocess [agent/claudecode/claudecode.go:37]() |
| `cmd` | string | CLI binary name (default: "claude") [agent/claudecode/claudecode.go:38]() |
| `cliExtraArgs` | []string | Extra args parsed from cmd string [agent/claudecode/claudecode.go:39]() |
| `model` | string | Model identifier passed via `--model` [agent/claudecode/claudecode.go:42]() |
| `reasoningEffort` | string | Reasoning effort: `low`, `medium`, `high`, `max` [agent/claudecode/claudecode.go:43]() |
| `mode` | string | Permission mode: `default`, `acceptEdits`, `plan`, `auto`, `bypassPermissions`, or `dontAsk` [agent/claudecode/claudecode.go:44]() |
| `allowedTools` | []string | Tools passed via `--allowedTools` flag [agent/claudecode/claudecode.go:45]() |
| `disallowedTools` | []string | Tools passed via `--disallowedTools` flag [agent/claudecode/claudecode.go:46]() |
| `maxContextTokens` | int | Passed via `--max-context-tokens` if > 0 [agent/claudecode/claudecode.go:47]() |
| `providers` | []core.ProviderConfig | Provider configurations [agent/claudecode/claudecode.go:48]() |
| `activeIdx` | int | Index into `providers` (-1 = none) [agent/claudecode/claudecode.go:49]() |
| `routerURL` | string | Claude Code Router base URL [agent/claudecode/claudecode.go:51]() |
| `spawnOpts` | core.SpawnOptions | OS-user isolation via `run_as_user` [agent/claudecode/claudecode.go:73]() |
| `ccDataDir` | string | Directory for shared system prompt files [agent/claudecode/claudecode.go:69]() |

Sources: [agent/claudecode/claudecode.go:23-189]()

---

## Configuration Options

Configured in `[projects.agent.options]` section of `config.toml`:

| Field | Type | Default | Description |
|---|---|---|---|
| `work_dir` | string | `"."` | Working directory for `claude` subprocess. [agent/claudecode/claudecode.go:128-131]() |
| `cmd` | string | `"claude"` | Path to binary; supports extra args like `"claude code -t foo"`. [agent/claudecode/claudecode.go:135]() |
| `mode` | string | `"default"` | Permission mode. Normalized by `normalizePermissionMode()`. [agent/claudecode/claudecode.go:148-149]() |
| `model` | string | `""` | Model identifier. [agent/claudecode/claudecode.go:146]() |
| `reasoning_effort` | string | `""` | Sets `--effort` flag. [agent/claudecode/claudecode.go:147]() |
| `allowed_tools` | []string | `[]` | Pre-approved tools. [agent/claudecode/claudecode.go:165-172]() |
| `max_context_tokens`| int | `0` | Limits context window. [agent/claudecode/claudecode.go:183-197]() |
| `run_as_user` | string | `""` | OS user to run the CLI as. [agent/claudecode/claudecode.go:206]() |
| `plugin_dir` | string/[]string| `[]` | Plugin directories for Claude CLI. [agent/claudecode/claudecode.go:154-163]() |

Sources: [agent/claudecode/claudecode.go:127-224]()

---

## Permission Modes

The `mode` field maps to Claude CLI's `--permission-mode` flag. Several input aliases are accepted and normalized to canonical values by `normalizePermissionMode` at [agent/claudecode/claudecode.go:946-962]().

| Config value(s) | Canonical value | Behavior |
|---|---|---|
| `"default"` or unset | `"default"` | Every tool call requires user approval. |
| `"acceptEdits"`, `"edit"` | `"acceptEdits"` | File edit tools auto-approved; others prompt. |
| `"plan"` | `"plan"` | Claude plans only; no execution until approved. |
| `"auto"` | `"auto"` | Claude's automatic permission classifier. |
| `"bypassPermissions"`, `"yolo"` | `"bypassPermissions"` | All tool calls auto-approved. |
| `"dontAsk"` | `"dontAsk"` | Suppresses confirmation prompts entirely. |

Sources: [agent/claudecode/claudecode.go:946-962](), [agent/claudecode/session.go:472-481]()

---

## Subprocess Management: claudeSession Type

The `claudeSession` struct at [agent/claudecode/session.go:30-75]() manages a long-running Claude process using `--input-format stream-json`.

### CLI Argument Construction

`newClaudeSession` at [agent/claudecode/session.go:262-415]() builds the final command. It supports `cmdArgsFlag` (e.g., `-a`) to bundle Claude flags into a single string for wrapper scripts [agent/claudecode/session.go:339-342]().

**Fixed arguments at [agent/claudecode/session.go:268-272]():**
```go
innerArgs := []string{
    "--output-format", "stream-json",
    "--input-format", "stream-json",
    "--permission-prompt-tool", "stdio",
}
```

**System Prompt Injection:**
To bypass the Windows 8192-byte command-line limit, `cc-connect` writes a system prompt to a file and uses `--append-system-prompt-file` [agent/claudecode/session.go:295-300](). The shared file is located at `<ccDataDir>/agent-prompts/cc-connect-system.md` [agent/claudecode/session.go:85]().

**OS-User Isolation:**
If `run_as_user` is set, the session performs a preflight check via `core.VerifyRunAsUserCheap` at [agent/claudecode/session.go:321-329]() before spawning the process with `core.BuildSpawnCommand` [agent/claudecode/session.go:348]().

**Process lifecycle diagram:**

```mermaid
graph TB
    NewSession["Agent.StartSession(ctx, sessionID)"] --> NewClaudeSession["newClaudeSession()"]
    NewClaudeSession --> Preflight["core.VerifyRunAsUserCheap\n(if run_as_user set)"]
    Preflight --> BuildArgs["Build innerArgs\n(--permission-mode, --resume, etc)"]
    BuildArgs --> PromptFile["ensureSharedSystemPromptFile()\n(Workaround for CMD limits)"]
    PromptFile --> BuildCmd["core.BuildSpawnCommand\n(cmd, allArgs)"]
    BuildCmd --> SetupEnv["Filter Env\n(Strip CLAUDECODE, filter for Spawn)"]
    SetupEnv --> StartProcess["cmd.Start()"]
    StartProcess --> LaunchReadLoop["go readLoop(stdout, stderrBuf)"]
    LaunchReadLoop --> ReturnSession["Return *claudeSession"]
    
    LaunchReadLoop --> ReadLine["bufio.Scanner.Scan()"]
    ReadLine --> ParseJSON["json.Unmarshal(line, &raw)"]
    ParseJSON --> TypeSwitch["switch raw[type]"]
    TypeSwitch --> SendEvent["cs.events <- event"]
    SendEvent --> ReadLine
    
    StartProcess --> WaitGoroutine["go cs.cmd.Wait()"]
    WaitGoroutine --> AliveFalse["cs.alive.Store(false)"]
```

Sources: [agent/claudecode/session.go:262-415](), [agent/claudecode/session.go:417-439](), [agent/claudecode/session.go:103-121]()

---

## Usage Probing

The agent implements `core.UsageProvider` via `GetUsage()` at [agent/claudecode/claude_usage.go:49-59](). It uses a PTY-based probe to scrape the `/usage` command output from the CLI.

**Usage Probe Data Flow:**

```mermaid
sequenceDiagram
    participant A as Agent.GetUsage()
    participant P as runClaudeUsageProbe()
    participant C as claude CLI (PTY)
    
    A->>P: Start Probe
    P->>C: Spawn claude --tools "" --permission-mode plan
    P->>C: Write "\r" (Wake)
    P->>C: Write "/usage\r"
    C-->>P: Render usage table
    P->>P: normalizeClaudeUsageText()
    P->>A: Return Screen Text
    A->>A: parseClaudeUsageReport()
    A-->>User: UsageReport (Session % / Week %)
```

Sources: [agent/claudecode/claude_usage.go:49-199](), [agent/claudecode/claude_usage.go:202-249]()

---

## JSON Event Stream Parsing

`readLoop` at [agent/claudecode/session.go:417-439]() reads stdout line-by-line. The mapping from Claude's event types to `core.Event` types is:

| Claude `type` | Content path | `core.EventType` emitted | Notes |
|---|---|---|---|
| `system` | `session_id` | `EventText` | Extracts and stores `sessionID` [agent/claudecode/session.go:445-451]() |
| `assistant` → `tool_use` | `message.content[].name` | `EventToolUse` | `ToolInput` is summarized for the user [agent/claudecode/session.go:476-478]() |
| `assistant` → `thinking` | `message.content[].thinking` | `EventThinking` | Captures internal reasoning [agent/claudecode/session.go:483-491]() |
| `assistant` → `text` | `message.content[].text` | `EventText` | Streaming text content [agent/claudecode/session.go:492-499]() |
| `result` | `usage` | `EventResult` | Signals turn completion + token usage [agent/claudecode/session.go:516-535]() |
| `control_request` | `request_id` | `EventPermissionRequest` | Handled for interactive approval [agent/claudecode/session.go:541-583]() |

Sources: [agent/claudecode/session.go:441-583]()

---

## Provider Management

The `Agent` implements `core.ProviderSwitcher` at [agent/claudecode/claudecode.go:790-831]().

### Host-Managed Providers
When using custom providers (e.g., OpenAI via proxy, Bedrock), the agent sets `CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST=1` at [agent/claudecode/claudecode.go:861-863](). This informs the CLI that the host environment is handling auth and routing.

### ProviderProxy and Thinking
If a provider configuration includes `Thinking`, the agent spawns a local `core.ProviderProxy` at [agent/claudecode/claudecode.go:886-900]() to inject the `thinking` parameter into API requests, then points `ANTHROPIC_BASE_URL` to the local proxy [agent/claudecode/claudecode.go:881-883]().

**Provider Entity Association:**

```mermaid
graph LR
    subgraph "Code Entity Space"
        Agent["Agent struct"]
        Session["claudeSession struct"]
        Proxy["core.ProviderProxy"]
    end
    
    subgraph "Natural Language Space"
        Config["config.toml [[projects.agent.providers]]"]
        CLI["claude binary"]
        LLM["Anthropic/Bedrock/OpenAI"]
    end
    
    Config -->|Parsed into| Agent
    Agent -->|Spawns| Session
    Session -->|Executes| CLI
    Agent -->|Manages| Proxy
    Proxy -->|Proxies to| LLM
    CLI -->|Calls API via| Proxy
```

Sources: [agent/claudecode/claudecode.go:790-900](), [agent/claudecode/claudecode.go:48-59]()

---

## Session Persistence

### Storage Format
Claude Code stores session transcripts as `.jsonl` files in `~/.claude/projects/{projectKey}/{sessionID}.jsonl`.

### Project Discovery
`findProjectDir()` at [agent/claudecode/claudecode.go:975-1015]() locates the project directory by building candidate keys from the `workDir` absolute path. It replaces path separators with `-` and searches for matches in `~/.claude/projects/`.

### Skill Directories
`SkillDirs()` at [agent/claudecode/claudecode.go:1036-1073]() returns a list of directories where Claude looks for "skills" (custom tool implementations). This includes `.claude/skills` in the `workDir` and its parent directories (up to the git root), as well as the global `CLAUDE_CONFIG_DIR`.

Sources: [agent/claudecode/claudecode.go:975-1015](), [agent/claudecode/claudecode.go:1036-1073]()

---

# Page: Other Agents

# Other Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/acp/agent.go](agent/acp/agent.go)
- [agent/acp/agent_test.go](agent/acp/agent_test.go)
- [agent/acp/cursor_integration_test.go](agent/acp/cursor_integration_test.go)
- [agent/acp/list_sessions.go](agent/acp/list_sessions.go)
- [agent/acp/mapping.go](agent/acp/mapping.go)
- [agent/acp/mapping_test.go](agent/acp/mapping_test.go)
- [agent/acp/rpc.go](agent/acp/rpc.go)
- [agent/acp/rpc_test.go](agent/acp/rpc_test.go)
- [agent/acp/session.go](agent/acp/session.go)
- [agent/acp/session_mode_test.go](agent/acp/session_mode_test.go)
- [agent/antigravity/antigravity.go](agent/antigravity/antigravity.go)
- [agent/antigravity/antigravity_model_test.go](agent/antigravity/antigravity_model_test.go)
- [agent/antigravity/session.go](agent/antigravity/session.go)
- [agent/antigravity/session_test.go](agent/antigravity/session_test.go)
- [agent/codex/appserver_session.go](agent/codex/appserver_session.go)
- [agent/codex/appserver_session_test.go](agent/codex/appserver_session_test.go)
- [agent/codex/codex.go](agent/codex/codex.go)
- [agent/codex/codex_cache_test.go](agent/codex/codex_cache_test.go)
- [agent/codex/context_usage.go](agent/codex/context_usage.go)
- [agent/codex/project_env_test.go](agent/codex/project_env_test.go)
- [agent/codex/session.go](agent/codex/session.go)
- [agent/codex/session_test.go](agent/codex/session_test.go)
- [agent/copilot/integration_test.go](agent/copilot/integration_test.go)
- [agent/copilot/session.go](agent/copilot/session.go)
- [agent/copilot/session_test.go](agent/copilot/session_test.go)
- [agent/cursor/cursor.go](agent/cursor/cursor.go)
- [agent/cursor/cursor_concurrent_test.go](agent/cursor/cursor_concurrent_test.go)
- [agent/cursor/cursor_model_test.go](agent/cursor/cursor_model_test.go)
- [agent/cursor/session.go](agent/cursor/session.go)
- [agent/devin/devin.go](agent/devin/devin.go)
- [agent/devin/devin_test.go](agent/devin/devin_test.go)
- [agent/gemini/gemini.go](agent/gemini/gemini.go)
- [agent/gemini/session.go](agent/gemini/session.go)
- [agent/iflow/iflow.go](agent/iflow/iflow.go)
- [agent/iflow/iflow_integration_test.go](agent/iflow/iflow_integration_test.go)
- [agent/iflow/iflow_test.go](agent/iflow/iflow_test.go)
- [agent/iflow/session.go](agent/iflow/session.go)
- [agent/iflow/session_test.go](agent/iflow/session_test.go)
- [agent/kimi/kimi.go](agent/kimi/kimi.go)
- [agent/kimi/kimi_test.go](agent/kimi/kimi_test.go)
- [agent/kimi/probe.go](agent/kimi/probe.go)
- [agent/kimi/probe_test.go](agent/kimi/probe_test.go)
- [agent/kimi/session.go](agent/kimi/session.go)
- [agent/kimi/session_test.go](agent/kimi/session_test.go)
- [agent/opencode/opencode.go](agent/opencode/opencode.go)
- [agent/opencode/opencode_model_test.go](agent/opencode/opencode_model_test.go)
- [agent/opencode/session.go](agent/opencode/session.go)
- [agent/opencode/session_test.go](agent/opencode/session_test.go)
- [agent/pi/pi.go](agent/pi/pi.go)
- [agent/pi/pi_test.go](agent/pi/pi_test.go)
- [agent/pi/proc_unix.go](agent/pi/proc_unix.go)
- [agent/pi/proc_windows.go](agent/pi/proc_windows.go)
- [agent/pi/session.go](agent/pi/session.go)
- [agent/qoder/qoder.go](agent/qoder/qoder.go)
- [agent/qoder/qoder_test.go](agent/qoder/qoder_test.go)
- [agent/qoder/session.go](agent/qoder/session.go)
- [agent/reasonix/reasonix.go](agent/reasonix/reasonix.go)
- [agent/reasonix/session.go](agent/reasonix/session.go)
- [agent/reasonix/session_test.go](agent/reasonix/session_test.go)
- [agent/tmux/tmux.go](agent/tmux/tmux.go)
- [agent/tmux/tmux_test.go](agent/tmux/tmux_test.go)
- [agent/tmux/window_per_session_test.go](agent/tmux/window_per_session_test.go)
- [cmd/cc-connect/plugin_agent_antigravity.go](cmd/cc-connect/plugin_agent_antigravity.go)
- [cmd/cc-connect/plugin_agent_devin.go](cmd/cc-connect/plugin_agent_devin.go)
- [cmd/cc-connect/plugin_agent_kimi.go](cmd/cc-connect/plugin_agent_kimi.go)
- [cmd/cc-connect/plugin_agent_pi.go](cmd/cc-connect/plugin_agent_pi.go)
- [cmd/cc-connect/plugin_agent_reasonix.go](cmd/cc-connect/plugin_agent_reasonix.go)
- [cmd/cc-connect/plugin_agent_tmux.go](cmd/cc-connect/plugin_agent_tmux.go)
- [platform/slack/session_scope_test.go](platform/slack/session_scope_test.go)

</details>



This page documents the integration of AI coding agents other than Claude Code. `cc-connect` supports Cursor (ACP), Gemini CLI, Codex, iFlow, Qoder, OpenCode, Pi, Kimi, Antigravity, Reasonix, Copilot, Tmux, and Devin. Each agent implements the `core.Agent` interface and provides varying levels of capability, from basic command execution to full interactive sessions with permission management and provider switching.

For Claude Code integration details, see [Claude Code Agent](5.1).

---

## Architecture Overview

All agents in `cc-connect` implement a common interface defined in `core.Agent`, providing standardized methods for session management and event streaming. While Claude Code offers the most comprehensive feature set, other agents support varying subsets of optional capabilities.

### Core Agent Interface

```mermaid
graph TB
    subgraph "core.Agent Interface"
        Base["core.Agent"]
        StartSession["StartSession(ctx, sessionID string)<br/>→ (AgentSession, error)"]
        GetModel["GetModel() string"]
    end
    
    subgraph "Optional Interfaces"
        ProvSwitch["ProviderSwitcher<br/>SetProviders() / SetActiveProvider()"]
        MemFile["MemoryFileProvider<br/>ProjectMemoryFile() / GlobalMemoryFile()"]
        ModeSwitch["ModeSwitcher<br/>SetMode() / GetMode()"]
        ReasonSwitch["ReasoningEffortSwitcher<br/>SetReasoningEffort()"]
    end
    
    subgraph "Agent Implementations"
        Cursor["agent/cursor<br/>Agent"]
        Gemini["agent/gemini<br/>Agent"]
        Codex["agent/codex<br/>Agent"]
        OpenCode["agent/opencode<br/>Agent"]
        Pi["agent/pi<br/>Agent"]
        Kimi["agent/kimi<br/>Agent"]
    end
    
    Base --> StartSession
    Base --> GetModel
    
    Cursor -.implements.-> Base
    Gemini -.implements.-> Base
    Codex -.implements.-> Base
    OpenCode -.implements.-> Base
    Pi -.implements.-> Base
    
    Cursor -.implements.-> ModeSwitch
    OpenCode -.implements.-> ProvSwitch
    OpenCode -.implements.-> MemFile
    Codex -.implements.-> ModeSwitch
    Codex -.implements.-> ReasonSwitch
    Pi -.implements.-> ReasonSwitch
```

**Sources:** [agent/cursor/cursor.go:33-44](), [agent/gemini/gemini.go:33-44](), [agent/codex/codex.go:35-52](), [agent/opencode/opencode.go:31-47](), [agent/pi/pi.go:24-35]()

### Agent Feature Matrix

| Feature | Cursor | Gemini | Codex | OpenCode | Pi | Kimi |
|---------|--------|--------|-------|----------|----|------|
| **CLI Binary** | `agent` | `gemini` | `codex` | `opencode` | `pi` | `kimi` |
| **Event Format** | stream-json | stream-json | JSON lines | NDJSON | JSON/RPC | JSONL |
| **Interactive** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Modes** | 4 modes | 4 modes | 4 modes | 2 modes | 2 modes | 2 modes |
| **Provider Switch**| ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| **Model Select** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Memory Files** | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ |

---

## Cursor Agent (ACP)

The Cursor Agent integration drives the `agent` CLI (part of the Cursor IDE tools) using the `--print --output-format stream-json` flags.

### CLI Invocation and Modes
Cursor supports four primary modes mapped to CLI flags in `agent/cursor/cursor.go`:
- **Default**: Manual tool approval [agent/cursor/cursor.go:79-80]()
- **Force (YOLO)**: `--force` (Auto-approve tools) [agent/cursor/cursor.go:72-73]()
- **Plan**: `--mode plan` (Read-only analysis) [agent/cursor/cursor.go:74-75]()
- **Ask**: `--mode ask` (Q&A style) [agent/cursor/cursor.go:76-77]()

### Data Flow: Event Mapping
The `cursorSession` in `agent/cursor/session.go` handles various stream-json event types:
- `thinking`: Accumulates deltas in `thinkingBuf` and emits `EventThinking` [agent/cursor/session.go:257-268]().
- `assistant`: Parses assistant responses [agent/cursor/session.go:225-226]().
- `interaction_query`: Handles permission requests (e.g., `webFetchRequestQuery`, `shellRequestQuery`) by writing back to the process `stdin` [agent/cursor/session.go:231-232](), [agent/cursor/session.go:49-53]().

**Sources:** [agent/cursor/cursor.go:26-32](), [agent/cursor/session.go:24-47](), [agent/cursor/session.go:93-114]()

---

## Gemini CLI

Integrated via `agent/gemini`, this agent drives Google's `gemini` CLI in headless mode.

### Implementation Details
- **Session Continuity**: Uses `--resume <chatID>` to maintain conversation state [agent/gemini/session.go:130-132]().
- **Attachment Handling**: Saves images and files to `.cc-connect/attachments` in the workspace and injects absolute paths into the prompt [agent/gemini/session.go:75-112]().
- **Stdin Pipeline**: Passes prompts via `stdin` (using `-p -`) to preserve newlines that might be truncated by CLI flags [agent/gemini/session.go:152-154]().

### Permission Modes
- `yolo`: `-y` flag [agent/gemini/session.go:122-123]()
- `auto_edit`: `--approval-mode auto_edit` [agent/gemini/session.go:124-125]()
- `plan`: `--approval-mode plan` [agent/gemini/session.go:126-127]()

**Sources:** [agent/gemini/session.go:27-43](), [agent/gemini/session.go:117-155]()

---

## Codex

The `agent/codex` package drives the OpenAI Codex CLI using `codex exec`.

### Multi-turn Logic
- **Initial Turn**: `codex exec --json --cd <dir> -` [agent/codex/session.go:223]()
- **Subsequent Turns**: `codex exec resume <threadID> --json -` [agent/codex/session.go:218]()
- **Reasoning Effort**: Supports `o1`/`o3` models with `model_reasoning_effort` configurations (low, medium, high, xhigh) [agent/codex/codex.go:144-159]().

### Sandbox and Approvals
Codex modes map to specific sandbox tiers:
- `suggest`: `--sandbox read-only` [agent/codex/codex.go:31]()
- `auto-edit` / `full-auto`: `--sandbox workspace-write` [agent/codex/codex.go:32-33]()
- `yolo`: `--dangerously-bypass-approvals-and-sandbox` [agent/codex/codex.go:34]()

**Sources:** [agent/codex/session.go:26-58](), [agent/codex/session.go:206-240](), [agent/codex/codex.go:25-34]()

---

## Pi Agent

The Pi agent integration (`agent/pi`) supports both one-shot JSON mode and a persistent RPC mode.

### Persistent RPC Mode
When `rpc = true` is configured:
1. **Spawn**: Spawns `pi --mode rpc` [agent/pi/session.go:164]().
2. **Probe**: Immediately sends `{"type":"get_state"}` with a sentinel ID `cc-connect-state-probe` to learn the `session_id` [agent/pi/session.go:98](), [agent/pi/session.go:207-213]().
3. **Extension UI**: Supports `extension_ui_request` for interactive tool approvals (confirm, input, select) [agent/pi/session.go:86-90]().

### Reasoning Effort
Pi supports reasoning efforts via the `--thinking` flag (off, minimal, low, medium, high, xhigh) [agent/pi/pi.go:31]().

**Sources:** [agent/pi/pi.go:24-35](), [agent/pi/session.go:49-90](), [agent/pi/session.go:163-174]()

---

## OpenCode

OpenCode (`agent/opencode`) drives the `opencode` CLI in headless mode using `opencode run --format json`.

### Model Discovery and Caching
OpenCode implements a persistent model cache to avoid expensive CLI calls on every startup:
- **Cache Path**: Stored in `.cc-connect` data directory as `project-<hash>.opencode-models.json` [agent/opencode/opencode.go:100-111]().
- **Refresh**: Background discovery triggers if the cache is stale or the provider changes [agent/opencode/opencode.go:45]().

### Thinking Blocks
Explicitly enables thinking blocks via the `--thinking` flag in `buildRunArgs` [agent/opencode/session.go:175-176]().

**Sources:** [agent/opencode/opencode.go:31-47](), [agent/opencode/session.go:26-42](), [agent/opencode/session.go:159-192]()

---

## Qoder CLI

Driven via `agent/qoder`, this agent utilizes `qodercli` with `stream-json` output.

### Session Recovery
- **Resume**: Uses `-r <sessionID>` to continue conversations [agent/qoder/session.go:98-100]().
- **Root Protection**: Automatically warns and skips `--dangerously-skip-permissions` (YOLO) if running as root to prevent accidental system damage [agent/qoder/session.go:72-74](), [agent/qoder/session.go:103-108]().

**Sources:** [agent/qoder/session.go:25-43](), [agent/qoder/session.go:83-113]()

---

## Configuration Summary

All agents are configured within the `[[projects]]` block of `config.toml`.

```toml
[[projects]]
name = "my-project"

[projects.agent]
type = "cursor" # or gemini, codex, opencode, pi, kimi, etc.

[projects.agent.options]
work_dir = "/path/to/code"
mode = "yolo"
model = "claude-3-5-sonnet"
cmd = "agent" # custom CLI binary name
rpc = true    # (Pi specific) enable persistent process
thinking = "high" # (Codex/Pi specific) reasoning effort
```

**Sources:** [agent/cursor/cursor.go:46-68](), [agent/codex/codex.go:54-109](), [agent/pi/pi.go:37-71]()

---

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)
- [npm/package.json](npm/package.json)

</details>



This page provides an overview of cc-connect's advanced capabilities. It covers the system's support for voice processing, real-time streaming, and security controls designed for production-grade AI agent deployments.

For detailed information on specific features:
- Voice processing (STT/TTS): See [Voice Processing (STT/TTS)](#6.1)
- Real-time message streaming: See [Streaming Preview](#6.2)
- Rate limiting and security: See [Rate Limiting and Security](#6.3)

---

## Voice Processing (STT/TTS)

cc-connect supports bidirectional voice communication, enabling users to interact with coding agents via voice messages. The system handles the conversion between platform-specific audio formats and AI-compatible transcripts.

### Speech-to-Text (STT)
The system supports multiple STT providers through the `SpeechToText` interface.
- **OpenAI Whisper**: Standard integration for high-accuracy transcription.
- **Groq**: High-speed Whisper implementation for low-latency turns.
- **Qwen ASR**: Optimized for Chinese language processing.

### Text-to-Speech (TTS)
Agents can emit audio responses using the `TextToSpeech` interface. Recent updates also allow agents to explicitly trigger TTS output during a session [changelogs/v1.3.3-beta.5.md:14]().
- **OpenAI TTS**: High-fidelity voices (Alloy, Echo, etc.).
- **MiniMax TTS**: Low-latency streaming audio generation [changelogs/v1.3.3.md:5-6]().
- **Qwen TTS**: Native support for Alibaba's speech synthesis models.

### Native Media Support
Beyond transcription, platforms like Feishu now support native audio and video media attachments, allowing agents to process or send media files directly [changelogs/v1.3.3.md:103]().

**Voice and Media Pipeline:**

```mermaid
graph LR
    subgraph "Platform Layer"
        VoiceIn["Voice Message / Media"]
        AudioOut["Platform.SendAudio()"]
    end

    subgraph "Core Processing"
        FFmpeg["ffmpeg Conversion"]
        STT["core.SpeechToText"]
        TTS["core.TextToSpeech"]
    end

    subgraph "Agent Entity"
        Agent["core.AgentSession"]
    end

    VoiceIn --> FFmpeg
    FFmpeg --> STT
    STT --> Agent
    Agent --> TTS
    TTS --> FFmpeg
    FFmpeg --> AudioOut
```

Sources: [changelogs/v1.3.3.md:20-25](), [changelogs/v1.3.3-beta.5.md:14-33]()

---

## Streaming Preview

Streaming preview provides a real-time "typing" experience, updating the message in the IM client as the agent generates code or explanations. This is critical for long-running turns typical of coding agents.

### Behavior and Optimization
- **Throttling**: To avoid platform rate limits, updates are batched and throttled based on configurable intervals and character deltas.
- **Progress Styles**: Supports different visualization modes. Platforms like Telegram and Discord now default to a `compact` style for cleaner streaming [changelogs/v1.3.3.md:48-50]().
- **Graceful Degradation**: If a platform does not support message editing (e.g., some webhook-only platforms), the system falls back to a single final response.

### Turn Hardening
To prevent sessions from hanging during long operations (like running a large test suite), cc-connect implements `max_turn_time_mins`. This provides a wall-clock cap with a two-phase shutdown: a soft grace period followed by a force-kill and auto-resume on the next user message [changelogs/v1.3.3.md:123-124]().

For details, see [Streaming Preview](#6.2).

Sources: [changelogs/v1.3.3.md:26-28](), [changelogs/v1.3.3.md:48-50]()

---

## Rate Limiting and Security

cc-connect includes multi-layered security to protect the local environment and manage access to the AI agent.

### Access Control and Permissions
- **Allowlists**: Access is restricted via `allow_from` and `admin_from` settings in the configuration [docs/usage.md:100]().
- **Permission Modes**: Agents support runtime mode switching (e.g., `default`, `yolo`, `plan`) via the `/mode` command [docs/usage.md:73-120]().
- **@Mention Tolerance**: Security keywords and slash commands (like `/permit`) are now @mention-tolerant, ensuring they work even when the bot is tagged in a group chat [changelogs/v1.3.3.md:61-64]().

### Content Safety and Integrity
- **Banned Words**: The engine can filter outbound content based on forbidden patterns.
- **Deduplication**: A message cache prevents the engine from processing the same event multiple times due to platform retries.
- **Sanitization**: Outbound Markdown is sanitized and converted to platform-specific safe HTML to prevent rendering issues or injection [changelogs/v1.3.3-beta.5.md:66]().

**Inbound Request Security Bridge:**

```mermaid
graph TD
    subgraph "Inbound Security (core/engine.go)"
        Cache["messageCache (Deduplication)"]
        ACL["Access Control (allow_from)"]
        Mention["Mention Resolution"]
    end

    subgraph "Agent Processing"
        Perms["Permission Mode Check"]
        Agent["Agent Process (exec)"]
    end

    subgraph "Outbound Security"
        Sanitize["Markdown Sanitization"]
        Limit["Rate Limiting / Throttling"]
    end

    PlatformIn --> Cache
    Cache --> ACL
    ACL --> Mention
    Mention --> Perms
    Perms --> Agent
    Agent --> Sanitize
    Sanitize --> Limit
    Limit --> PlatformOut
```

For details, see [Rate Limiting and Security](#6.3).

Sources: [changelogs/v1.3.3.md:29-31](), [docs/usage.md:73-120](), [changelogs/v1.3.3-beta.5.md:38-41]()

---

# Page: Voice Processing (STT/TTS)

# Voice Processing (STT/TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/speech.go](core/speech.go)
- [core/speech_test.go](core/speech_test.go)
- [core/tts.go](core/tts.go)
- [core/tts_test.go](core/tts_test.go)

</details>



This page documents the voice processing subsystem in `cc-connect`, which provides bidirectional voice communication capabilities through Speech-to-Text (STT) and Text-to-Speech (TTS) integration. The STT feature transcribes user voice messages into text before forwarding to agents, while TTS synthesizes agent text responses into voice messages.

## System Architecture

Voice processing is implemented as a cross-cutting subsystem within the `core` package. Both STT and TTS rely on `ffmpeg` for audio format conversion, as different platforms use incompatible audio formats (like AMR or Silk) that require normalization before API consumption or platform delivery.

### Data Flow and Code Entity Mapping

The following diagram bridges the functional voice pipelines to the specific Go structs and functions that implement them.

Title: Voice Processing Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space (Voice Interaction)"
        UserVoice["User Voice Message"]
        AgentText["Agent Text Response"]
        VoiceReply["Voice Reply to User"]
    end

    subgraph "Code Entity Space (core package)"
        Engine["Engine (core/engine.go)"]
        
        subgraph "STT Subsystem"
            STT_I["SpeechToText Interface"]
            Whisper["OpenAIWhisper Struct"]
            QwenASR["QwenASR Struct"]
            GeminiSTT["GeminiSTT Struct"]
            ConvMP3["ConvertAudioToMP3()"]
        end

        subgraph "TTS Subsystem"
            TTS_I["TextToSpeech Interface"]
            OTTS["OpenAITTS Struct"]
            QTTS["QwenTTS Struct"]
            MTTS["MiniMaxTTS Struct"]
            ConvOpus["ConvertAudioToOpus()"]
        end
    end

    UserVoice --> Engine
    Engine --> ConvMP3
    ConvMP3 --> STT_I
    STT_I -.-> Whisper
    STT_I -.-> QwenASR
    STT_I -.-> GeminiSTT
    STT_I --> AgentText
    
    AgentText --> Engine
    Engine --> TTS_I
    TTS_I -.-> OTTS
    TTS_I -.-> QTTS
    TTS_I -.-> MTTS
    TTS_I --> ConvOpus
    ConvOpus --> VoiceReply
```

**Sources:** [core/speech.go:20-22](), [core/speech.go:34-39](), [core/speech.go:115-120](), [core/speech.go:206-212](), [core/tts.go:21-23](), [core/tts.go:91-96](), [core/tts.go:202-207](), [core/tts.go:288-293]()

## Speech-to-Text (STT)

The STT subsystem transcribes voice messages from users into text. It is defined by the `SpeechToText` interface [core/speech.go:20-22]().

### Supported Providers

| Provider | Implementation Class | API Style |
|----------|----------------------|-----------|
| **OpenAI / Groq** | `OpenAIWhisper` [core/speech.go:34-39]() | Multipart Form (File upload) |
| **Qwen (Alibaba)**| `QwenASR` [core/speech.go:115-120]() | JSON (Base64 Data URI) |
| **Google Gemini** | `GeminiSTT` [core/speech.go:206-212]() | JSON (Base64 inline_data) |

### Implementation Details

1.  **OpenAIWhisper**: Uses the `/audio/transcriptions` endpoint. It constructs a `multipart/form-data` request containing the audio file and model parameters [core/speech.go:56-83]().
2.  **QwenASR**: Uses the DashScope compatible `/chat/completions` endpoint. Audio is encoded as a base64 string within a data URI (e.g., `data:audio/mp3;base64,...`) and sent inside the `messages` array [core/speech.go:137-156]().
3.  **GeminiSTT**: Sends audio as `inline_data` in the `contents` array to the `generateContent` endpoint. It uses a specific prompt to ensure the model only outputs the transcription [core/speech.go:225-251]().
4.  **Format Normalization**: The `ConvertAudioToMP3` function uses `os/exec` to call `ffmpeg`. It specifically handles `amr` and `silk` formats by explicitly setting the input format flag `-f` [core/speech.go:312-345]().

**Sources:** [core/speech.go:56-110](), [core/speech.go:137-201](), [core/speech.go:225-273](), [core/speech.go:312-345]()

## Text-to-Speech (TTS)

The TTS subsystem synthesizes agent text into audio. It is defined by the `TextToSpeech` interface [core/tts.go:21-23]().

### Configuration and Modes

TTS behavior is managed by the `TTSCfg` struct, which includes thread-safe access to the operational mode [core/tts.go:33-44]().

*   **Modes**:
    *   `voice_only`: (Default) Only replies with voice if the user initiated with voice [core/tts.go:50-52]().
    *   `always`: Always generates a voice reply for every agent response.
*   **Safety**: `GetTTSMode` and `SetTTSMode` use a `sync.RWMutex` to ensure concurrency safety during runtime configuration updates [core/tts.go:42-61]().

### Supported Providers

| Provider | Implementation | Output Format |
|----------|----------------|---------------|
| **Qwen** | `QwenTTS` [core/tts.go:91-96]() | WAV (via temporary URL) |
| **OpenAI** | `OpenAITTS` [core/tts.go:202-207]() | MP3 (direct stream) |
| **MiniMax** | `MiniMaxTTS` [core/tts.go:288-293]() | MP3 (SSE hex chunks) |

### Implementation Details

*   **QwenTTS**: Calls the multimodal generation API. It returns a temporary URL which the client then downloads to retrieve the raw WAV bytes [core/tts.go:123-195]().
*   **MiniMaxTTS**: Uses a Server-Sent Events (SSE) stream. It parses `text/event-stream` data, extracts hex-encoded audio chunks from the `data.audio` field, and appends them to a buffer [core/tts.go:338-369]().
*   **Platform Integration**: Platforms that support voice replies must implement the `AudioSender` interface [core/tts.go:69-71]().

**Sources:** [core/tts.go:46-61](), [core/tts.go:123-195](), [core/tts.go:338-369]()

## ffmpeg Integration

The system relies on the external `ffmpeg` binary for all audio transcoding tasks.

### Transcoding Logic Flow

Title: Audio Transcoding Process
```mermaid
sequenceDiagram
    participant E as Engine
    participant S as speech.go
    participant F as ffmpeg (OS Process)

    Note over E,F: STT Flow (Normalization)
    E->>S: ConvertAudioToMP3(rawBytes, "amr")
    S->>F: exec.Command("ffmpeg", "-f", "amr", "-i", "pipe:0", ...)
    F-->>S: MP3 Bytes (pipe:1)
    S-->>E: Transcribeable Audio

    Note over E,F: TTS Flow (Platform Compatibility)
    E->>S: ConvertAudioToOpus(ctx, wavBytes, "wav")
    S->>F: exec.CommandContext(ctx, "ffmpeg", "-i", "pipe:0", "-c:a", "libopus", ...)
    F-->>S: Opus Bytes (pipe:1)
    S-->>E: Sendable Audio
```

The integration uses `pipe:0` for `stdin` and `pipe:1` for `stdout` to avoid writing temporary files to disk [core/speech.go:321-328](), [core/speech.go:359-364]().

**Sources:** [core/speech.go:312-315](), [core/speech.go:321-338](), [core/speech.go:359-364]()

## Configuration Reference

Voice settings are defined in the global configuration and mapped to `SpeechCfg` and `TTSCfg` objects during engine initialization.

| Setting | Type | Description |
|---------|------|-------------|
| `speech.enabled` | bool | Master switch for STT [core/speech.go:26]() |
| `speech.provider` | string | `openai`, `groq`, `qwen`, or `gemini` [core/speech.go:27]() |
| `tts.enabled` | bool | Master switch for TTS [core/tts.go:34]() |
| `tts.tts_mode` | string | `voice_only` or `always` [core/tts.go:43]() |
| `tts.max_text_len` | int | Threshold to skip TTS for long texts [core/tts.go:40]() |
| `tts.voice` | string | Default voice name (e.g., "Cherry", "Alloy") [core/tts.go:36]() |

**Sources:** [core/speech.go:25-30](), [core/tts.go:33-44]()

---

# Page: Streaming Preview

# Streaming Preview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/bridge.go](core/bridge.go)
- [core/bridge_test.go](core/bridge_test.go)
- [core/progress_compact.go](core/progress_compact.go)
- [core/progress_compact_test.go](core/progress_compact_test.go)
- [core/streaming.go](core/streaming.go)
- [core/streaming_test.go](core/streaming_test.go)
- [docs/bridge-protocol.md](docs/bridge-protocol.md)
- [docs/bridge-protocol.zh-CN.md](docs/bridge-protocol.zh-CN.md)
- [platform/slack/streaming.go](platform/slack/streaming.go)
- [platform/slack/streaming_card.go](platform/slack/streaming_card.go)
- [platform/slack/streaming_card_test.go](platform/slack/streaming_card_test.go)

</details>



This document describes the streaming preview feature, which displays agent output in real-time by updating messages in-place as content arrives from the agent subprocess. This creates a "live typing" effect, reducing perceived latency and providing immediate feedback during long-running operations.

## Overview

Streaming preview displays agent output incrementally as it is generated. A preview message is initiated immediately when text begins arriving from the agent, then updated periodically as more content accumulates. The system uses a throttling mechanism to balance responsiveness with platform API rate limits.

The feature is controlled by the `StreamPreviewCfg` struct and associated configuration options. When enabled, platforms that implement the `MessageUpdater` and `PreviewStarter` interfaces will show streaming updates.

**Sources:** [core/streaming.go:11-29](), [core/streaming.go:34-51]()

## Configuration

Streaming preview behavior is defined by the `StreamPreviewCfg` struct:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `Enabled` | boolean | `true` | Global toggle for the feature |
| `DisabledPlatforms` | []string | `nil` | List of platform names where preview is explicitly disabled |
| `IntervalMs` | int | `1500` | Minimum milliseconds between consecutive updates |
| `MinDeltaChars` | int | `30` | Minimum new characters accumulated before sending an update |
| `MaxChars` | int | `2000` | Maximum preview length (truncated with "…" if exceeded) |

**Sources:** [core/streaming.go:11-29]()

## Implementation Architecture

The streaming preview system bridges the "Natural Language Space" (agent output) to the "Code Entity Space" (platform APIs) using a stateful manager called `streamPreview`.

### Core Interfaces and Entities

The system relies on several interfaces defined in the `core` package to handle the message lifecycle:

- **`PreviewStarter`**: Initiates the first preview message via `SendPreviewStart` and returns a `previewHandle`. [core/streaming.go:126-133]()
- **`MessageUpdater`**: Edits an existing message using `UpdateMessage` and a handle. [core/streaming.go:174-176]()
- **`PreviewCleaner`**: Deletes the preview message using `DeletePreviewMessage` (used if the platform prefers a fresh final message). [core/streaming.go:135-140]()
- **`PreviewFinishPreference`**: Allows a platform to signal via `KeepPreviewOnFinish` that the preview should be kept as the final message. [core/streaming.go:142-146]()
- **`RichCardTextStreamer`**: Optional interface for platforms supporting per-element streaming text updates (e.g., Feishu CardKit) to achieve a native typewriter effect. [core/streaming.go:109-124]()

### Code Entity Mapping

The following diagram shows how the high-level streaming logic interacts with specific code entities:

```mermaid
classDiagram
    class "streamPreview [core/streaming.go]" as streamPreview {
        -fullText string
        -lastSentText string
        -previewMsgID any
        -degraded bool
        +appendText(text string)
        +finish(finalText string, statusFooter string) bool
        +freeze()
    }

    class "PreviewStarter [core/streaming.go]" as PreviewStarter {
        <<interface>>
        +SendPreviewStart(ctx, replyCtx, content) (any, error)
    }

    class "MessageUpdater [core/streaming.go]" as MessageUpdater {
        <<interface>>
        +UpdateMessage(ctx, handle, content) error
    }

    class "RichCardTextStreamer [core/streaming.go]" as RichCardTextStreamer {
        <<interface>>
        +StreamRichCardText(ctx, handle, fullText) error
    }

    streamPreview --> PreviewStarter : "Calls SendPreviewStart for first segment"
    streamPreview --> MessageUpdater : "Calls UpdateMessage for throttled deltas"
    streamPreview --> RichCardTextStreamer : "Routes EventText growth if supported"
```

**Sources:** [core/streaming.go:34-54](), [core/streaming.go:89-146](), [core/streaming.go:148-176]()

## Message Update Flow

The `streamPreview` struct manages a buffer and a timer to throttle updates. Updates are triggered by `appendText(text string)` but only flushed to the platform if throttling conditions are met.

### Throttling Logic

The system checks three conditions before calling `UpdateMessage`:
1. **Delta**: Has the text grown by at least `MinDeltaChars`? [core/streaming.go:26-27]()
2. **Interval**: Has at least `IntervalMs` passed since the last update? [core/streaming.go:25]()
3. **Timer**: If conditions aren't met, a background timer flushes the remaining text later to ensure responsiveness for final segments. [core/streaming.go:50-51]()

```mermaid
sequenceDiagram
    participant Agent as "Agent Session"
    participant SP as "streamPreview [core/streaming.go]"
    participant Platform as "Platform (MessageUpdater)"

    Agent->>SP: appendText("Hello")
    Note over SP: Delta < MinDeltaChars
    SP->>SP: schedules background timer
    
    Agent->>SP: appendText(" world, this is a long update...")
    Note over SP: Delta > MinDeltaChars AND Interval elapsed
    SP->>Platform: UpdateMessage(handle, "Hello world...")
    Note over SP: Update lastSentAt [core/streaming.go:45]
```

**Sources:** [core/streaming.go:11-54](), [core/streaming_test.go:70-98]()

## Platform Specifics: Slack & Bridge

### Slack Streaming
Slack implementation uses `slackStreamingCard` to aggregate turn steps.
- **Throttling**: Slack recommends updates at most once every 3 seconds to avoid rate limits (`cardUpdateMinInterval`). [platform/slack/streaming_card.go:18]()
- **Oversize Handling**: If content exceeds `slackUpdateMaxText` (3500 bytes), the system stops in-place edits to avoid `msg_too_long` errors and instead delivers the full reply as a fresh message during `Finalize`. [platform/slack/streaming_card.go:28](), [platform/slack/streaming_card.go:142-152]()

### Bridge Protocol
External adapters connect via WebSocket and receive streaming updates.
- **`reply_stream`**: Sent if the adapter declares the `preview` capability. It includes `delta`, `full_text`, and `preview_handle`. [docs/bridge-protocol.md:250-265]()
- **`preview_start`**: Engine requests the adapter to create the initial message. [docs/bridge-protocol.md:273-282]()
- **`preview_ack`**: Adapter returns a `preview_handle` for the engine to use in subsequent `update_message` calls. [docs/bridge-protocol.md:181-192]()

**Sources:** [platform/slack/streaming_card.go:15-28](), [platform/slack/streaming_card.go:142-152](), [docs/bridge-protocol.md:250-306]()

## Progress Visualization

For platforms supporting "card" or "compact" styles, progress updates (thinking, tool usage) are handled by the `compactProgressWriter`. [core/progress_compact.go:206]()

- **`ProgressCardPayload`**: A structured JSON payload prefixed with `__cc_connect_progress_card_v1__:`. [core/progress_compact.go:19](), [core/progress_compact.go:58-66]()
- **States**: Progress can be `running`, `completed`, or `failed`. [core/progress_compact.go:31-35]()
- **Entry Kinds**: Includes `thinking`, `tool_use`, `tool_result`, and `error`. [core/progress_compact.go:39-45]()
- **Throttling**: The `compactProgressWriter` also implements throttling to avoid rate limits (e.g., Discord's ~5 edits per 5 seconds). [core/progress_compact.go:231-234]()

**Sources:** [core/progress_compact.go:13-66](), [core/progress_compact.go:206-234]()

## Error Handling and Degradation

The system is designed to be resilient to platform limitations:
- **`degraded` state**: If a platform fails to update a message or returns a permanent error, the preview marks itself as `degraded` and stops further attempts. [core/streaming.go:48](), [core/streaming.go:160-176]()
- **`freeze()`**: Cancels pending timers and stops the preview permanently (e.g., during a permission prompt). [core/streaming.go:50-51]()
- **`discard()`**: Cleans up the preview message via `DeletePreviewMessage` if the interaction is cancelled. [core/streaming.go:135-140]()

**Sources:** [core/streaming.go:34-54](), [core/streaming.go:135-140](), [core/streaming_test.go:233-259]()

---

# Page: Rate Limiting and Security

# Rate Limiting and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/engine.go](core/engine.go)
- [core/engine_test.go](core/engine_test.go)
- [core/i18n.go](core/i18n.go)
- [core/interfaces.go](core/interfaces.go)
- [core/ratelimit.go](core/ratelimit.go)
- [core/ratelimit_test.go](core/ratelimit_test.go)
- [core/user_roles.go](core/user_roles.go)
- [core/user_roles_test.go](core/user_roles_test.go)

</details>



## Purpose and Scope

This page documents cc-connect's security mechanisms and rate limiting features that protect the system from abuse, prevent resource exhaustion, and ensure safe operation across multiple messaging platforms. It covers message-level security checks, per-session and per-role rate limiting, content filtering, message deduplication, and the `run_as_user` isolation system for Unix environments.

---

## Overview

cc-connect implements a **multi-layer security pipeline** that processes every incoming message through several validation and filtering stages before reaching the AI agent. This defense-in-depth approach prevents various attack vectors including flooding, content injection, and unauthorized access.

### Security Pipeline Architecture

```mermaid
graph TB
    UserMsg["User Message"]
    Platform["Platform Layer<br/>(Feishu/Telegram/etc)"]
    
    subgraph "Engine Message Handler"
        DedupCheck["0. Message Deduplication<br/>(IsDuplicate / IsOldMessage)"]
        AccessCheck["1. Access Control Check<br/>(allow_from validation)"]
        VoiceCheck["2. Voice Message Check<br/>(transcription if audio)"]
        AliasResolve["3. Alias Resolution<br/>(resolveAlias)"]
        RateLimit["4. Rate Limit Check<br/>(UserRoleManager.AllowRate)"]
        BannedWords["5. Banned Words Check<br/>(matchBannedWord)"]
        SessionLock["6. Session Lock<br/>(session.TryLock)"]
    end
    
    Agent["Agent Processing"]
    Blocked["❌ Message Blocked"]
    
    UserMsg --> Platform
    Platform --> DedupCheck
    
    DedupCheck -->|"duplicate/old"| Blocked
    DedupCheck -->|"new"| AccessCheck
    
    AccessCheck -->|"allow_from denied"| Blocked
    AccessCheck -->|"allowed"| VoiceCheck
    
    VoiceCheck --> AliasResolve
    AliasResolve --> RateLimit
    
    RateLimit -->|"rate limited"| Blocked
    RateLimit -->|"within limit"| BannedWords
    
    BannedWords -->|"banned word found"| Blocked
    BannedWords -->|"clean"| SessionLock
    
    SessionLock -->|"session busy"| Blocked
    SessionLock -->|"lock acquired"| Agent
```

**Sources:** [core/engine.go:570-634](), [core/dedup.go:24-51]()

---

## Rate Limiting

cc-connect supports two types of rate limiting: **Incoming** (per-user/role) and **Outgoing** (per-platform).

### Incoming Rate Limiting (User Roles)

Incoming rate limiting is managed by the `UserRoleManager` [core/user_roles.go:27-33](). It uses a **sliding-window** algorithm [core/ratelimit.go:11-17]() to track message timestamps per key.

#### Configuration and Roles

Roles allow for differentiated limits based on user identity. Resolution follows an order: `Explicit Match` -> `Default Role` -> `Wildcard (*)` [core/user_roles.go:98-132]().

| Field | Type | Description |
|-------|------|-------------|
| `max_messages` | int | Max messages allowed per window. |
| `window_secs` | int | Sliding window duration in seconds. |

**Sources:** [core/user_roles.go:11-24](), [core/ratelimit.go:26-37]()

#### Implementation: RateLimiter

The `RateLimiter` maintains a map of `rateBucket` structures containing message timestamps [core/ratelimit.go:19-22](). A background `cleanupLoop` runs every 5 minutes to remove stale buckets [core/ratelimit.go:84-103]().

```mermaid
classDiagram
    class UserRoleManager {
        -roles []roleEntry
        -roleMap map[string]*UserRole
        -limiters map[string]*RateLimiter
        +ResolveRole(userID) *UserRole
        +AllowRate(userID) (bool, bool)
    }
    class RateLimiter {
        -buckets map[string]*rateBucket
        -maxMessages int
        -windowMs int64
        +Allow(key) bool
    }
    class rateBucket {
        -timestamps []int64
        -lastAccess int64
    }
    UserRoleManager --> RateLimiter : manages
    RateLimiter --> rateBucket : contains
```

**Sources:** [core/user_roles.go:27-33](), [core/ratelimit.go:11-22]()

---

### Outgoing Rate Limiting (Platform Throttling)

To comply with platform API limits (e.g., Telegram's 30 msgs/sec), the `OutgoingRateLimiter` implements a **Token Bucket** algorithm [core/outgoing_ratelimit.go:30-35]().

#### Behavior
- **Non-dropping:** Unlike incoming limits, this blocks the caller until a token is available [core/outgoing_ratelimit.go:98-132]().
- **Per-Platform:** Each platform (Feishu, Telegram, etc.) has its own bucket [core/outgoing_ratelimit.go:68-82]().
- **Burst Support:** Allows a configured number of messages to be sent instantly before throttling kicks in [core/outgoing_ratelimit.go:20-25]().

**Sources:** [core/outgoing_ratelimit.go:11-42](), [core/outgoing_ratelimit.go:101-132]()

---

## Message Deduplication

cc-connect prevents processing the same message twice using `MessageDedup` [core/dedup.go:17-20]().

1. **ID Tracking:** Message IDs are stored in a map with a 60-second TTL (`dedupTTL`) [core/dedup.go:8-19]().
2. **Startup Grace Period:** The `IsOldMessage` function discards messages created before the process started (minus a 2-second grace period) to prevent re-processing unacknowledged messages after a restart [core/dedup.go:49-51]().

**Sources:** [core/dedup.go:8-14](), [core/dedup.go:24-44]()

---

## Banned Words Filtering

The Engine performs case-insensitive substring matching against a list of prohibited keywords [core/engine.go:529-543]().

### Enforcement Logic
- **Normalization:** All banned words are lowercased during initialization [core/engine.go:351-360]().
- **Exemption:** Slash commands (messages starting with `/`) are exempt from banned word checks to allow administrative operations [core/engine.go:600-607]().

**Sources:** [core/engine.go:351-360](), [core/engine.go:529-543](), [core/engine.go:600-607]()

---

## User Isolation (run_as_user)

On Unix-like systems, cc-connect can execute agents as specific local users to provide filesystem and environment isolation [core/runas.go:3-10]().

### Mechanism
The system wraps execution commands using `sudo -n -iu <user>` [core/runas.go:10]().
- **-n**: Non-interactive mode (fails if password is required) [core/runas.go:14-16]().
- **-i**: Simulates a login shell to load the target user's environment [core/runas.go:18-22]().
- **Environment Scrubbing**: Only a minimal allowlist (e.g., `LANG`, `TERM`) is preserved; `PATH` is rebuilt by `sudo` to prevent supervisor leakage [core/runas.go:79-89]().

### Security Checks
The system performs three levels of verification for isolated projects:

1.  **Preflight (Startup)**: Parallel checks ensure passwordless sudo is configured and the target user cannot escalate privileges [core/runas_check.go:73-82]().
2.  **Isolation Probe**: A script-based audit that verifies the target user cannot access the supervisor's home directory or other cross-user paths [core/runas_check.go:107-114]().
3.  **Cheap Verification (Per-Spawn)**: A fast re-check before every command execution to catch `sudoers` changes [core/runas.go:188-199]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Preflight["PreflightRunAsUser (core/runas_check.go)"]
        Probe["RunIsolationProbe (core/runas_check.go)"]
        Cheap["VerifyRunAsUserCheap (core/runas.go)"]
        BuildCmd["BuildSpawnCommand (core/runas.go)"]
    end

    subgraph "Execution Flow"
        Startup["Daemon Startup"]
        Spawn["Agent Process Spawn"]
    end

    Startup --> Preflight
    Preflight --> Probe
    Spawn --> Cheap
    Cheap -->|"OK"| BuildCmd
```

**Sources:** [core/runas.go:10-45](), [core/runas_check.go:82-117](), [cmd/cc-connect/runas_startup.go:18-29]()

---

## Session Locking

To maintain conversation integrity, the `Engine` uses `session.TryLock()` [core/engine.go:621-625]().

- **Acquisition:** Before processing a message, the Engine attempts to acquire a non-blocking lock on the session.
- **Rejection:** If the lock is held (e.g., the agent is still generating a response), the incoming message is rejected with a "previous message still processing" notification [core/engine.go:622-624]().
- **Release:** The lock is released via `defer session.Unlock()` once processing completes [core/engine.go:781-782]().

**Sources:** [core/engine.go:621-625](), [core/engine.go:781-782]()

---

## Internationalization (I18n)

The `I18n` subsystem ensures that security-related system messages (like rate limit warnings or permission prompts) are delivered in the user's preferred language [core/i18n.go:20-27]().

- **Detection**: The system can automatically detect language from user messages using script analysis (Chinese, Japanese, Spanish, English) [core/i18n.go:44-59]().
- **Thread Safety**: All methods are protected by a `sync.RWMutex` to handle concurrent message processing [core/i18n.go:28-32]().

**Sources:** [core/i18n.go:27-32](), [core/i18n.go:44-59](), [core/i18n.go:90-120]()

---

## Summary of Security Components

```mermaid
graph LR
    subgraph "Data Entities"
        Config["config.toml"]
        RoleMgr["UserRoleManager (core/user_roles.go)"]
        OutLimit["OutgoingRateLimiter (core/outgoing_ratelimit.go)"]
        Dedup["MessageDedup (core/dedup.go)"]
    end

    subgraph "Functions"
        HandleMsg["Engine.handleMessage (core/engine.go)"]
        AllowRate["UserRoleManager.AllowRate"]
        Wait["OutgoingRateLimiter.Wait"]
        IsDup["MessageDedup.IsDuplicate"]
    end

    Config --> RoleMgr
    Config --> OutLimit
    HandleMsg --> IsDup
    HandleMsg --> AllowRate
    HandleMsg --> Wait
```

**Sources:** [core/engine.go:570-634](), [core/user_roles.go:41-47](), [core/outgoing_ratelimit.go:47-56](), [core/dedup.go:17-20]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)

</details>



This page provides a complete reference for the `cc-connect` command-line interface and chat-based slash commands. It covers how the binary dispatches subcommands, the role of the npm wrapper, and high-level interaction between the CLI and the core engine.

## Entry Points

`cc-connect` is primarily distributed via npm, which wraps a native Go binary for cross-platform compatibility.

### Native Binary
The Go binary can be invoked directly. The entry point is `main.go`, which handles versioning, configuration loading, and subcommand routing [cmd/cc-connect/main.go:43-95](). It includes logic for resolving environment variables like `CC_LOG_MAX_SIZE` [cmd/cc-connect/main.go:87-94]() and `CC_MAX_ATTACHMENT_SIZE_MB` [cmd/cc-connect/main.go:182-187]() to override configuration file settings.

---

## Binary Subcommands

The `cc-connect` binary uses a routing switch in `main()` to dispatch to specific handlers based on the first argument.

### Command Dispatch Architecture
The following diagram illustrates how CLI invocations bridge from the terminal into the running "Code Entity Space" of the `cc-connect` daemon.

**CLI to Code Entity Mapping:**

```mermaid
flowchart TD
    subgraph "Natural Language Space (CLI)"
        CLI["cc-connect [subcommand]"]
    end

    subgraph "Code Entity Space (main.go)"
        CLI --> Dispatch{"switch os.Args[1]"}
        Dispatch --> [/"daemon"/] --> runDaemon["runDaemon()"]
        Dispatch --> [/"send"/] --> runSend["runSend()"]
        Dispatch --> [/"provider"/] --> runProvider["runProviderCommand()"]
        Dispatch --> [/"cron"/] --> runCron["runCron()"]
        Dispatch --> [/"sessions"/] --> runSessions["runSessions()"]
        Dispatch --> [/"feishu"/] --> runFeishu["runFeishu()"]
        Dispatch --> [/"web"/] --> runWeb["runWeb()"]
        Dispatch --> [/"doctor"/] --> runDoctor["runDoctor()"]
    end

    subgraph "Core Subsystems"
        runDaemon --> Engine["core.Engine"]
        runSend --> API["core.ManagementServer"]
        runCron --> Cron["core.CronScheduler"]
        runWeb --> WebUI["Management Web Dashboard"]
    end
```
Sources: [cmd/cc-connect/main.go:47-94](), [cmd/cc-connect/main.go:193-210]()

### Summary of Subcommands
For full syntax and flag details, see **[Binary Commands](#7.1)**.

| Command | Handler | Description |
|:---|:---|:---|
| `daemon` | `runDaemon()` | Manages system service installation (systemd/launchd) [cmd/cc-connect/main.go:79-81]() |
| `send` | `runSend()` | Sends manual messages/files to an active session via API [cmd/cc-connect/main.go:64-66]() |
| `provider` | `runProviderCommand()` | Manages LLM API providers (add, list, remove, switch) [cmd/cc-connect/main.go:61-63]() |
| `cron` | `runCron()` | Manages scheduled tasks and automated prompts [cmd/cc-connect/main.go:67-69]() |
| `sessions` | `runSessions()` | Launches a Terminal UI (TUI) to browse session history [cmd/cc-connect/main.go:73-75]() |
| `web` | `runWeb()` | Starts the management web dashboard and API server [cmd/cc-connect/main.go:91-93]() |
| `doctor` | `runDoctor()` | Audits system setup, including `run_as_user` isolation [cmd/cc-connect/main.go:88-90]() |
| `update` | `runUpdate()` | Checks for and installs binary updates [cmd/cc-connect/main.go:55-57]() |
| `feishu` | `runFeishu()` | Unified entry for Feishu bot setup and binding [INSTALL.md:185-191]() |

---

## Chat Slash Commands

When interacting with `cc-connect` through a messaging platform (e.g., Telegram, Feishu), users use slash commands to control the agent and session state. These are intercepted by the `core.Engine` before being passed to the underlying AI agent.

### Command Resolution Logic
The `core.Engine` maintains a registry of commands. When a message starts with `/`, the engine attempts to match it against built-in commands or global aliases [config/config.go:94-96]().

**Slash Command Flow:**

```mermaid
flowchart LR
    User["User in Chat"] -- "/model switch sonnet" --> Platform["core.Platform"]
    Platform --> Engine["core.Engine"]
    
    subgraph "Command Dispatch"
        Engine --> Registry{"Command Registry"}
        Registry -- "Match Found" --> CmdHandler["Command Handler"]
        Registry -- "No Match" --> Agent["core.Agent (Claude/Gemini)"]
    end

    CmdHandler -- "Update State" --> Session["core.Session"]
```
Sources: [cmd/cc-connect/main.go:193-206](), [docs/usage.md:32-51]()

### Essential Chat Commands
| Command | Purpose |
|:---|:---|
| `/new [name]` | Creates a fresh session to avoid context drift [docs/usage.md:36]() |
| `/model` | Lists available models or switches the active model by alias [docs/usage.md:43]() |
| `/mode` | Switches permission modes (e.g., `yolo`, `plan`, `default`) [docs/usage.md:75-85]() |
| `/dir` | Changes the agent's working directory at runtime (requires `admin_from`) [docs/usage.zh-CN.md:258-273]() |
| `/stop` | Terminates the current agent execution turn [docs/usage.md:48]() |

For a complete list of available chat commands, see **[Chat Slash Commands](#7.2)**.

---

## Daemon and Service Management

`cc-connect` can operate as a background service. It includes built-in logic for log rotation and service manager integration.

- **Service Installation**: The `daemon` subcommand handles generating and installing service files for `systemd` (Linux) or `launchd` (macOS) [cmd/cc-connect/main.go:79-81]().
- **Logging**: When running in daemon mode, logs are redirected to a rotating file. The maximum size is determined by `resolveLogMaxSize` which checks CLI flags, then `CC_LOG_MAX_SIZE`, then a default [cmd/cc-connect/main.go:78-96]().
- **Configuration Resolution**: The binary searches for `config.toml` via a `-config` flag or defaults to `./config.toml` or `~/.cc-connect/config.toml` [INSTALL.md:110-113]().
- **Instance Locking**: To prevent duplicate processes, `cc-connect` acquires an instance lock on the config file path [cmd/cc-connect/main.go:145-151]().

For detailed instructions on background operation and service logs, see **[Daemon Mode](#7.3)**.

Sources: [cmd/cc-connect/main.go:78-96](), [cmd/cc-connect/main.go:145-151](), [config/config.go:86-137](), [INSTALL.md:110-113]()

---

# Page: Binary Commands

# Binary Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [cmd/cc-connect/provider.go](cmd/cc-connect/provider.go)
- [cmd/cc-connect/send.go](cmd/cc-connect/send.go)
- [cmd/cc-connect/send_test.go](cmd/cc-connect/send_test.go)
- [cmd/cc-connect/sessions.go](cmd/cc-connect/sessions.go)
- [cmd/cc-connect/sessions_test.go](cmd/cc-connect/sessions_test.go)
- [cmd/cc-connect/sessions_tui.go](cmd/cc-connect/sessions_tui.go)
- [cmd/cc-connect/update.go](cmd/cc-connect/update.go)
- [cmd/cc-connect/update_test.go](cmd/cc-connect/update_test.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [core/api.go](core/api.go)
- [core/api_test.go](core/api_test.go)

</details>



This page documents every subcommand and flag accepted by the `cc-connect` binary. It covers the daemon start command, self-update commands, and the auxiliary CLI subcommands (`send`, `provider`, `cron`, `relay`) that communicate with a running daemon over a Unix socket.

For the corresponding in-chat `/slash` commands available inside messaging platforms, see [7.2](). For the overall CLI architecture and daemon operation, see [7.3]().

---

## Command Dispatch

Subcommand routing happens before standard flag parsing. When the binary starts, `main()` checks `os.Args[1]` and branches immediately into dedicated handler functions. Anything not matching a known subcommand falls through to normal flag parsing and starts the daemon.

**Top-level command dispatch**

```mermaid
graph TD
    A["main.main()"] --> B{"switch os.Args[1]"}
    B -->|"config-example"| C1["print ccconnect.ConfigExampleTOML"]
    B -->|"update"| C2["runUpdate()"]
    B -->|"check-update"| C3["checkUpdate()"]
    B -->|"provider"| C4["runProviderCommand()"]
    B -->|"send"| C5["runSend()"]
    B -->|"cron"| C6["runCron()"]
    B -->|"relay"| C7["runRelay()"]
    B -->|"daemon"| C8["runDaemon()"]
    B -->|"sessions"| C9["runSessions()"]
    B -->|"doctor"| C10["runDoctor()"]
    B -->|"(default)"| D["flag.Parse()"]
    D --> E["config.Load()"]
    E --> F["core.NewEngine()"]
    F --> G["engine.Start()"]
```
Sources: [cmd/cc-connect/main.go:1-116](), [cmd/cc-connect/main.go:117-170]()

---

## Daemon Start

Running `cc-connect` with no subcommand starts the daemon. This is the primary operating mode.

```bash
cc-connect [-config <path>] [--version] [--force] [--log-max-size <size>] [--log-max-backups <n>]
```

| Flag | Type | Default | Description |
|---|---|---|---|
| `-config` | string | `""` | Explicit path to `config.toml`. Falls back to `./config.toml`, then `~/.cc-connect/config.toml`. |
| `--version` | bool | `false` | Print version, commit hash, and build time, then exit. |
| `--force` | bool | `false` | Kill any existing instance with the same config before starting. |
| `--log-max-size` | string | `10MB` | Max log file size before rotation (e.g., "50MB"). |
| `--log-max-backups` | int | `5` | Number of old log files to retain. |

**Log Configuration Resolution**
The daemon resolves log settings with the following priority: explicit flag > environment variable (`CC_LOG_MAX_SIZE` / `CC_LOG_MAX_BACKUPS`) > built-in default [cmd/cc-connect/main.go:78-96](), [cmd/cc-connect/main.go:134-152]().

**Instance Locking**
The daemon uses `AcquireInstanceLock(configPath)` to prevent duplicate processes from running against the same configuration file.

Sources: [cmd/cc-connect/main.go:78-116](), [cmd/cc-connect/main.go:117-170]()

---

## `update`

```bash
cc-connect update [--pre] [--beta]
```

Fetches the latest release from GitHub or Gitee, downloads the appropriate binary, and replaces the running executable in-place [cmd/cc-connect/update.go:124-206]().

| Flag | Description |
|---|---|
| `--pre` or `--beta` | Include pre-release versions when searching for the newest release. |

**Behavior:**
1. Calls `fetchRelease(pre bool)` which queries the GitHub/Gitee Releases API [cmd/cc-connect/update.go:209-214]().
2. Compares versions using `isNewer()` [cmd/cc-connect/update_test.go:11-47]().
3. Downloads to a temp file and replaces the current executable via `replaceExecutable()` [cmd/cc-connect/update.go:163-197]().
4. Synchronizes the version in `package.json` if installed via npm [cmd/cc-connect/update.go:202]().

Sources: [cmd/cc-connect/update.go:124-206](), [cmd/cc-connect/update.go:209-214]()

---

## `send`

```bash
cc-connect send --message "<text>" [--project <name>] [--session <key>] [--image <path>] [--file <path>] [--audio <path>] [--video <path>]
```

Injects a message or attachment into an active agent session of a running daemon. Communicates via the Unix socket at `~/.cc-connect/run/api.sock`.

| Flag | Description |
|---|---|
| `--message`, `-m` | The message text to inject. |
| `--project`, `-p` | Target project name. Falls back to `CC_PROJECT` env var. |
| `--session`, `-s` | Target session key. Falls back to `CC_SESSION_KEY` env var. |
| `--image` | Path to an image (repeatable). |
| `--file` | Path to a generic file (repeatable). |
| `--audio` | Path to an audio clip (native bubble routing) [cmd/cc-connect/send.go:125-130](). |
| `--video` | Path to a video clip (native bubble routing) [cmd/cc-connect/send.go:132-136](). |
| `--stdin` | Read message from stdin. |

**Media Routing Logic:**
Audio and Video clips are kept in dedicated fields (`Audios`, `Videos`) in the `SendRequest` struct to ensure they are dispatched via `AudioSender` or `VideoSender` interfaces rather than generic `FileSender` [cmd/cc-connect/send.go:201-209](), [core/api.go:50-63]().

Sources: [cmd/cc-connect/send.go:21-67](), [cmd/cc-connect/send.go:71-216](), [core/api.go:50-63]()

---

## `provider`

Manages API provider entries in `config.toml` without requiring the daemon to be running.

```bash
cc-connect provider <add|list|remove|import|presets|global> [options]
```

### `provider add`
Adds a named provider to the configuration [cmd/cc-connect/provider.go:73-118]().
| Flag | Required | Description |
|---|---|---|
| `--project` | ✅ | Project name. |
| `--name` | ✅ | Unique provider name. |
| `--api-key` | | API key. |
| `--base-url` | | API base URL. |
| `--model` | | Model name override. |
| `--env` | | Extra env vars as KEY=VAL,KEY2=VAL2. |

### `provider import`
Imports providers from a `cc-switch` SQLite database. It auto-detects the database path if not provided [cmd/cc-connect/provider.go:207-249]().

Sources: [cmd/cc-connect/provider.go:18-44](), [cmd/cc-connect/provider.go:73-118](), [cmd/cc-connect/provider.go:207-249]()

---

## `sessions`

Manages and inspects conversation history stored in the `data_dir`.

```bash
cc-connect sessions <list|show|prune> [options]
```

### `sessions list`
Lists all sessions across all projects, sorted by last activity [cmd/cc-connect/sessions.go:239-251]().

### `sessions show`
Shows the history of a specific session.
```bash
cc-connect sessions show <session-id> [-n <limit>]
```

### `sessions prune`
Removes old or empty sessions.
| Flag | Description |
|---|---|
| `--empty` | Remove only sessions with no history (default). |
| `--merge` | Consolidate and remove history (destructive). |

Sources: [cmd/cc-connect/sessions.go:57-139](), [cmd/cc-connect/sessions.go:151-230]()

---

## Unix Socket API Transport

The auxiliary commands (`send`, `cron`, `relay`) use a Unix domain socket transport to interact with the daemon's `core.APIServer`.

```mermaid
graph LR
    subgraph "CLI Subcommands Space"
        S["cc-connect send"]
        C["cc-connect cron"]
        R["cc-connect relay"]
    end
    
    subgraph "Code Entity Space (Daemon)"
        API["core.APIServer (api.sock)"]
        ENG["core.Engine"]
        CS["core.CronScheduler"]
        RM["core.RelayManager"]
    end
    
    S -- "POST /send" --> API
    C -- "POST /cron/add" --> API
    R -- "POST /relay/send" --> API
    
    API -- "engine.SendToSessionWithAttachments" --> ENG
    API -- "cron.Add" --> CS
    API -- "relay.Send" --> RM
```

**Request Body Limits:**
The `APIServer` calculates a dynamic request body limit based on the configured `max_attachment_size_mb` to accommodate base64 expansion (~4/3) plus envelope slack [core/api.go:156-172]().

Sources: [core/api.go:25-39](), [core/api.go:65-110](), [core/api.go:156-172](), [cmd/cc-connect/send.go:45-53]()

---

# Page: Chat Slash Commands

# Chat Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [core/command.go](core/command.go)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)

</details>



This page documents every slash command available inside connected chat platforms (Feishu, Telegram, Slack, etc.) once `cc-connect` is running. Commands are typed directly into the chat and are intercepted by the engine before being forwarded to the AI agent.

For the CLI commands used outside of chat (e.g., `cc-connect cron add`), see [Binary Commands](7.1). For the underlying session model that slash commands operate on, see [Session Management](3.2). For cron scheduling internals, see [Cron Scheduler](3.5).

---

## How Commands Are Dispatched

Any chat message that begins with `/` (or the `!` shell shortcut) and carries no image attachments is routed through `handleCommand` rather than forwarded to the agent subprocess.

**Diagram: Message Routing to Command Handlers**

```mermaid
flowchart TD
    A["handleMessage(p, msg)"] --> B{"audio?"}
    B -->|"yes"| C["handleVoiceMessage"]
    B -->|"no"| D{"content starts with '/' or '!'?\nno images?"}
    D -->|"yes"| E["handleCommand(p, msg, content)"]
    D -->|"no"| F{"pending permission?"}
    F -->|"yes"| G["handlePendingPermission"]
    F -->|"no"| H["processInteractiveMessage\n→ agent"]
    E --> I["switch cmd"]
    I --> J["/new → cmdNew"]
    I --> K["/list /sessions → cmdList"]
    I --> L["/switch → cmdSwitch"]
    I --> M["/current → cmdCurrent"]
    I --> N["/status → cmdStatus"]
    I --> O["/history → cmdHistory"]
    I --> P["/allow → cmdAllow"]
    I --> Q["/model → cmdModel"]
    I --> R["/mode → cmdMode"]
    I --> S["/lang → cmdLang"]
    I --> T["/quiet → cmdQuiet"]
    I --> U["/provider → cmdProvider"]
    I --> V["/memory → cmdMemory"]
    I --> W["/cron → cmdCron"]
    I --> X["/stop → cmdStop"]
    I --> Y["/help → cmdHelp"]
    I --> Z["/version → VersionInfo"]
    I --> AA["/dir /cd → cmdDir"]
    I --> AB["/ps /btw → cmdPS"]
    I --> AC["! → cmdShell"]
    I --> AD["/show → cmdShow"]
```

**Sources:** [core/engine.go:222-257](), [core/engine.go:642-685]()

---

**Diagram: Agent Interface Requirements per Command**

Some commands require the agent to implement optional interfaces. Commands that do not list a required interface work with every agent.

```mermaid
classDiagram
    class cmdModel {
        "requires ModelSwitcher"
        +AvailableModels(ctx)
        +GetModel() string
        +SetModel(name)
    }
    class cmdMode {
        "requires ModeSwitcher"
        +PermissionModes() []PermissionModeInfo
        +GetMode() string
        +SetMode(name)
    }
    class cmdProvider {
        "requires ProviderSwitcher"
        +ListProviders() []ProviderConfig
        +GetActiveProvider() ProviderConfig
        +SetActiveProvider(name) bool
        +SetProviders([]ProviderConfig)
    }
    class cmdMemory {
        "requires MemoryFileProvider"
        +ProjectMemoryFile() string
        +GlobalMemoryFile() string
    }
    class cmdAllow {
        "requires ToolAuthorizer"
        +AddAllowedTools(tools) error
        +GetAllowedTools() []string
    }
    class cmdCron {
        "requires CronScheduler != nil"
        +AddJob(job) error
        +RemoveJob(id) bool
        +EnableJob(id) error
        +DisableJob(id) error
    }
    class NoRequirement {
        "cmdNew, cmdList, cmdSwitch"
        "cmdCurrent, cmdHistory"
        "cmdStatus, cmdQuiet"
        "cmdStop, cmdLang, cmdPS"
        "cmdHelp, /version, cmdDir"
        "cmdShow"
    }
```

**Sources:** [core/engine.go:998-1064](), [core/engine.go:1066-1118](), [core/engine.go:1199-1273](), [core/engine.go:1451-1500](), [core/engine.go:1172-1197](), [core/engine.go:1558-1583]()

---

## Session Management Commands

These commands manage which conversation context is active. Each user key (platform + user ID combination) can have multiple named sessions.

| Command | Syntax | Description |
|---|---|---|
| `/new` | `/new [name]` | Create a new session. Clears current interactive state. |
| `/list` | `/list` | List all agent sessions. Shows all by default. |
| `/switch` | `/switch <id_prefix>` | Switch to an existing session by ID prefix. |
| `/current` | `/current` | Show name, agent session ID, and local message count. |
| `/history` | `/history [n]` | Show the last `n` messages (default: 10). |
| `/ps` | `/ps <message>` | Send a message to a busy session mid-turn (replaces `/btw`). |

### `/new [name]`
[core/engine.go:687-696]()
- Calls `cleanupInteractiveState` to close any live agent subprocess for the current session key.
- Calls `sessions.NewSession(msg.SessionKey, name)` to create a fresh local session record.
- The default name is `"session"` if no argument is provided.

### `/list`
[core/engine.go:698-742]()
- Calls `agent.ListSessions(ctx)` to fetch all sessions from the agent backend.
- Marks the currently active agent session with `▶`.

### `/switch <id_prefix>`
[core/engine.go:744-783]()
- Matches the given prefix against the full list returned by `agent.ListSessions`.
- Closes the existing interactive state, then sets `session.AgentSessionID` and `session.Name` to the matched values.

---

## Agent Control Commands

### `/stop`
[core/engine.go:1147-1170]()
- If a pending permission request exists, it is cancelled.
- Calls `cleanupInteractiveState` to close the agent subprocess.

### `/quiet`
[core/engine.go:1120-1145]()
- Toggles the `quiet` flag on the `interactiveState` struct.
- When `quiet = true`, `EventThinking` and `EventToolUse` events are suppressed.

### `! <command>` (Shell Shortcut)
[docs/usage.md:87-94]()
- Shorthand for `/shell <command>`.
- Supports an optional `--timeout` parameter (e.g., `!ls -la --timeout 5s`).

---

## Model and Mode Commands

### `/model [name_or_alias]`
[core/engine.go:998-1064]()
Requires `ModelSwitcher`. Lists available models or switches by name/alias. Switching persists the choice to `config.toml`. [docs/usage.md:67-69]()

### `/mode [name]`
[core/engine.go:1066-1118]()
Requires `ModeSwitcher`. Common modes include `default`, `edit`, `plan`, and `yolo`. [docs/usage.md:73-85]()

---

## Directory Management

### `/dir` or `/cd`
[docs/usage.md:11-11]()
Allows switching the working directory for the agent.

| Form | Behavior |
|---|---|
| `/dir` | Show current work directory and history. |
| `/dir <path>` | Switch to specified path (relative or absolute). |
| `/dir <number>` | Switch to a directory from history by index. |
| `/dir -` | Switch to the previous directory. |

---

## Provider Management

### `/provider [subcommand]`
[core/engine.go:1199-1273]()
Requires `ProviderSwitcher`.

| Subcommand | Syntax | Behavior |
|---|---|---|
| `list` | `/provider list` | List all configured providers. |
| `add` | `/provider add <name> <key> [url] [model]` | Add a provider. |
| `switch` | `/provider switch <name>` | Switch active provider and restart agent. |

---

## Custom and Agent Commands

cc-connect supports custom commands defined in `config.toml` or as `.md` files in the agent's workspace.

### Command Resolution
[core/command.go:82-135]()
1. **Exact Match**: Checks `config.toml` defined commands.
2. **Normalized Match**: Matches by replacing hyphens with underscores (e.g., `my_cmd` matches `my-cmd`).
3. **Agent File Scan**: Scans `agentDirs` for `<command_name>.md`.

### Placeholder Expansion
[core/command.go:200-244]()
Custom commands support placeholders in the `Prompt` field:
- `{{1}}`, `{{2}}`: Positional arguments.
- `{{2*}}`: Argument 2 and everything after.
- `{{args}}`: All arguments joined by space.
- `{{1:default}}`: Positional with default value.

**Sources:** [core/command.go:13-21](), [core/command.go:200-244]()

---

## Quick Reference

| Command | Arguments | Agent Interface Required |
|---|---|---|
| `/new` | `[name]` | — |
| `/list` | — | — |
| `/switch` | `<id_prefix>` | — |
| `/ps` | `<message>` | — |
| `!` | `<shell_cmd>` | — |
| `/dir` | `[path\|index\|-]` | — |
| `/show` | `<reference>` | — |
| `/model` | `[name\|alias]` | `ModelSwitcher` |
| `/mode` | `[name]` | `ModeSwitcher` |
| `/provider`| `[subcommand]` | `ProviderSwitcher` |
| `/cron` | `[subcommand]` | `CronScheduler` |
| `/stop` | — | — |
| `/help` | — | — |

**Sources:** [core/engine.go:642-685](), [docs/usage.md:34-49]()

---

# Page: Daemon Mode

# Daemon Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/daemon.go](cmd/cc-connect/daemon.go)
- [cmd/cc-connect/daemon_test.go](cmd/cc-connect/daemon_test.go)
- [cmd/cc-connect/logbackups_test.go](cmd/cc-connect/logbackups_test.go)
- [cmd/cc-connect/logsize_test.go](cmd/cc-connect/logsize_test.go)
- [daemon/env_extension.go](daemon/env_extension.go)
- [daemon/launchd.go](daemon/launchd.go)
- [daemon/launchd_test.go](daemon/launchd_test.go)
- [daemon/logbackups.go](daemon/logbackups.go)
- [daemon/logbackups_test.go](daemon/logbackups_test.go)
- [daemon/logrotate.go](daemon/logrotate.go)
- [daemon/logrotate_test.go](daemon/logrotate_test.go)
- [daemon/logsize.go](daemon/logsize.go)
- [daemon/logsize_test.go](daemon/logsize_test.go)
- [daemon/manager.go](daemon/manager.go)
- [daemon/manager_test.go](daemon/manager_test.go)
- [daemon/systemd.go](daemon/systemd.go)
- [daemon/systemd_test.go](daemon/systemd_test.go)
- [daemon/unsupported.go](daemon/unsupported.go)
- [daemon/windows.go](daemon/windows.go)
- [daemon/windows_test.go](daemon/windows_test.go)

</details>



This page documents cc-connect's daemon mode, which allows running the application as a background system service. Daemon mode provides service installation, lifecycle management, log rotation, and automatic restart capabilities using `systemd` (Linux), `launchd` (macOS), or Windows Task Scheduler.

The daemon functionality is implemented in the `daemon` package and invoked through the `cc-connect daemon` subcommand.

---

## Overview

Daemon mode enables cc-connect to run as a persistent background service that:
- Starts automatically on system boot or user login.
- Runs independently of terminal sessions.
- Rotates logs automatically using `RotatingWriter` [daemon/logrotate.go:20-27]() to prevent disk exhaustion.
- Restarts on failure via native init system configurations (e.g., `Restart=on-failure` in systemd [daemon/systemd.go:183]() or `SuccessfulExit=false` in launchd [daemon/launchd.go:254-264]()).
- Provides centralized service management via `systemctl` (Linux), `launchctl` (macOS), or `powershell` (Windows).

**Sources:** [cmd/cc-connect/daemon.go:16-41](), [daemon/manager.go:47-55]()

---

## Service Management Commands

The `cc-connect daemon` subcommand provides a unified interface for service operations:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `install` | Install and start the service | `daemonInstall` [cmd/cc-connect/daemon.go:46-118]() |
| `uninstall` | Stop and remove the service | `daemonUninstall` [cmd/cc-connect/daemon.go:213-233]() |
| `start` | Start the service | `daemonStart` [cmd/cc-connect/daemon.go:237-245]() |
| `stop` | Stop the service | `daemonStop` [cmd/cc-connect/daemon.go:247-255]() |
| `restart` | Restart the service | `daemonRestart` [cmd/cc-connect/daemon.go:257-265]() |
| `status` | Show service status | `daemonStatus` [cmd/cc-connect/daemon.go:278-316]() |
| `logs` | View and follow service logs | `daemonLogs` [cmd/cc-connect/daemon.go:318-358]() |

### Installation Flags
When installing, the following flags can be used to customize the service:
- `--work-dir`: Directory containing `config.toml` [cmd/cc-connect/daemon.go:165-171]().
- `--config`: Point directly to a config file (sets `WorkDir` to file's directory) [cmd/cc-connect/daemon.go:174-184]().
- `--log-file`: Custom path for the rotating log [cmd/cc-connect/daemon.go:138-144]().
- `--log-max-size`: Max size in MB before rotation [cmd/cc-connect/daemon.go:147-164]().
- `--no-capture-secrets`: Opt-out of capturing environment secrets during install [cmd/cc-connect/daemon.go:136-137]().

**Sources:** [cmd/cc-connect/daemon.go:120-191]()

---

## Architecture and Code Entities

The daemon system bridges high-level CLI commands to platform-specific service managers.

### Entity Mapping

```mermaid
graph TD
    subgraph "CLI Layer (cmd/cc-connect/daemon.go)"
        CLI["runDaemon()"]
        Inst["daemonInstall()"]
        Stat["daemonStatus()"]
    end

    subgraph "Abstraction Layer (daemon/manager.go)"
        Mgr["Manager Interface"]
        NewMgr["NewManager()"]
        Meta["Meta struct"]
        Resolve["Resolve()"]
    end

    subgraph "Linux Implementation (daemon/systemd.go)"
        SysMgr["systemdManager"]
        SysCtl["runSystemctl()"]
    end

    subgraph "macOS Implementation (daemon/launchd.go)"
        LchMgr["launchdManager"]
        LchCtl["runLaunchctl()"]
    end

    subgraph "Windows Implementation (daemon/windows.go)"
        WinMgr["schtasksManager"]
        PS["runPowerShell()"]
    end

    CLI --> NewMgr
    NewMgr --> SysMgr
    NewMgr --> LchMgr
    NewMgr --> WinMgr
    Inst --> Resolve
    Inst --> Mgr
    Stat --> Mgr
    Mgr -.-> SysMgr
    Mgr -.-> LchMgr
    Mgr -.-> WinMgr
    SysMgr --> SysCtl
    LchMgr --> LchCtl
    WinMgr --> PS
```

**Sources:** [daemon/manager.go:47-60](), [daemon/systemd.go:20-42](), [daemon/launchd.go:28-38](), [daemon/windows.go:31-38]()

### Service Installation Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant C as cc-connect daemon install
    participant M as daemon.Manager
    participant P as Platform (systemd/launchd/schtasks)
    participant MT as daemon.json (Metadata)

    U->>C: --work-dir /app/data
    C->>M: Resolve(cfg)
    Note over M: Detects BinaryPath, WorkDir,<br/>LogFile, and PATH env
    C->>M: Install(cfg)
    M->>P: Write Service File (.service / .plist / .ps1)
    M->>P: Reload & Start Service
    C->>MT: SaveMeta(Meta)
    Note over MT: Persists LogFile path for<br/>'daemon logs' command
    C-->>U: Success Output
```

**Sources:** [cmd/cc-connect/daemon.go:46-118](), [daemon/manager.go:120-158](), [daemon/systemd.go:51-87](), [daemon/launchd.go:42-79](), [daemon/windows.go:42-85]()

---

## Platform Support

### systemd (Linux)
The `systemdManager` supports both system-level and user-level services [daemon/systemd.go:20-22]().
- **System-level**: Used when running as root (`UID 0`). Units are placed in `/etc/systemd/system` [daemon/systemd.go:165-167]().
- **User-level**: Used for non-root users. Units are placed in `~/.config/systemd/user` [daemon/systemd.go:168-170]().

The manager ensures `systemctl` is available before proceeding [daemon/systemd.go:25-27](). It supports "Linger" checks to warn users if the service will stop upon logout [cmd/cc-connect/daemon.go:108-117]().

**Sources:** [daemon/systemd.go:24-42](), [daemon/systemd.go:164-171]()

### launchd (macOS)
The `launchdManager` installs services as `LaunchAgents` in the user's home directory: `~/Library/LaunchAgents/com.cc-connect.service.plist` [daemon/launchd.go:193-196]().
- It captures the user's `PATH` to ensure AI agents (like `claude-code`) are accessible in the background environment [daemon/manager.go:148-150]().
- It uses a `KeepAlive` dictionary with `SuccessfulExit: false` to ensure the daemon restarts on crashes but remains stopped after a clean SIGTERM shutdown [daemon/launchd.go:254-264]().

**Sources:** [daemon/launchd.go:42-79](), [daemon/launchd_test.go:14-46]()

### Windows Task Scheduler
The `schtasksManager` implements daemon mode on Windows using PowerShell and the Task Scheduler [daemon/windows.go:31-38]().
- It creates a PowerShell wrapper script `cc-connect-daemon.ps1` in the data directory [daemon/windows.go:138-140]().
- The script includes a `while ($true)` loop to handle restarts [daemon/windows.go:208-213]().
- Tasks are registered with an `AtLogOn` trigger for the current user [daemon/windows.go:150-161]().

**Sources:** [daemon/windows.go:42-85](), [daemon/windows.go:179-215]()

---

## Log Rotation and Retention

The `RotatingWriter` provides thread-safe, size-based log rotation with configurable retention [daemon/logrotate.go:20-27]().

### Data Flow: Logging

```mermaid
graph LR
    subgraph "Application"
        App["cc-connect process"]
    end

    subgraph "daemon.RotatingWriter"
        Write["Write()"]
        Check{"Size > Max?"}
        Rotate["rotateLocked()"]
        File["OS File Handle"]
    end

    subgraph "Filesystem"
        Log["cc-connect.log"]
        B1["cc-connect.log.1"]
        BN["cc-connect.log.N"]
    end

    App --> Write
    Write --> Check
    Check -- No --> File
    Check -- Yes --> Rotate
    Rotate -->|Shift| BN
    Rotate -->|Rename| B1
    Rotate -->|Create| Log
    File --> Log
```

**Implementation Details:**
- **Concurrency**: Uses a `sync.Mutex` to ensure safe concurrent writes [daemon/logrotate.go:21]().
- **Retention**: Keeps a configurable number of backup files (default 3) [daemon/manager.go:19]().
- **Trigger**: Rotation is checked synchronously during the `Write` call [daemon/logrotate.go:77-79]().
- **Chain Rotation**: When rotating, it shifts existing backups (e.g., `.1` to `.2`) and renames the active log to `.1` [daemon/logrotate.go:111-151]().

**Sources:** [daemon/logrotate.go:66-81](), [daemon/logrotate.go:111-151](), [daemon/manager.go:18-21]()

---

## Secret Capture and Discovery

During installation, the daemon manager captures environment variables to ensure the background process has the same context as the installer.

- **Proxy Settings**: Always captures `http_proxy`, `https_proxy`, etc [daemon/manager.go:170-179]().
- **Config Placeholders**: Scans `config.toml` for `${VAR}` patterns and captures those variables from the current environment [daemon/manager.go:216-235]().
- **Env Extensions**: Invokes registered `EnvDiscoverer` functions to find platform-specific secrets (e.g., platform tokens) [daemon/manager.go:185-204]().
- **Opt-out**: Users can use `--no-capture-secrets` to skip placeholder and discoverer scanning [daemon/manager.go:181-183]().

**Sources:** [daemon/manager.go:168-204](), [daemon/manager.go:206-235]()

---

## Metadata Management

Because the binary path and log file location can vary based on installation flags, the daemon system persists these settings in a metadata file: `~/.cc-connect/daemon.json` [daemon/manager.go:85-87]().

The `Meta` struct stores:
- `log_file`: Path to the active log [daemon/manager.go:77]().
- `work_dir`: The directory containing the configuration [daemon/manager.go:80]().
- `binary_path`: Path to the executable [daemon/manager.go:81]().
- `installed_at`: ISO timestamp of installation [daemon/manager.go:82]().

This allows commands like `cc-connect daemon logs` to function correctly even if the user is in a different directory than when they ran `install` [cmd/cc-connect/daemon.go:319-325]().

**Sources:** [daemon/manager.go:76-83](), [daemon/manager.go:100-110]()

---

## Environment Variables

When running in daemon mode, the service manager sets specific environment variables that the application detects at startup:

| Variable | Description |
|----------|-------------|
| `CC_LOG_FILE` | Path where the application should write its logs. |
| `CC_LOG_MAX_SIZE` | Maximum size (in bytes) before the log is rotated. |
| `CC_LOG_MAX_BACKUPS` | Number of rotated log files to retain. |
| `PATH` | Captured from the user's environment during installation. |

**Sources:** [daemon/systemd.go:185-190](), [daemon/launchd.go:267-273](), [daemon/windows.go:182-187]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)
- [npm/package.json](npm/package.json)

</details>



This guide provides an overview of cc-connect's extension architecture and development workflows. It covers how the system's hub-and-spoke design enables adding new messaging platforms and AI agents through standardized interfaces.

For detailed step-by-step tutorials on implementing specific integrations, see [Adding a New Platform](#8.1) and [Adding a New Agent](#8.2). For information on build process and dependencies, see [Dependencies and Build](#8.3).

## Architecture for Extensibility

cc-connect uses a plugin-style architecture where platforms and agents register themselves at initialization time through factory functions. The `Engine` orchestrates all integrations through well-defined interface contracts, enabling new integrations without modifying core routing logic.

### Registration and Lifecycle Pattern

The registration system uses a global map of factory functions to instantiate components based on the configuration file.

```mermaid
sequenceDiagram
    participant Init as "Package init()"
    participant Registry as "core/registry.go"
    participant Main as "cmd/cc-connect/main.go"
    participant Engine as "core.Engine"
    participant Integration as "Platform/Agent Instance"
    
    Init->>Registry: "RegisterPlatform(name, factory)"
    Note over Registry: "core.platformFactories[name] = factory"
    
    Main->>Registry: "CreatePlatform(type, opts)"
    Registry->>Integration: "factory(opts)"
    Integration-->>Main: "Platform instance"
    
    Main->>Engine: "engine.AddPlatform(platform)"
    Main->>Integration: "platform.Start(handler)"
    Note over Integration: "Begin receiving messages"
    
    Integration->>Engine: "handler(platform, message)"
    Engine->>Integration: "platform.Reply(ctx, rctx, content)"
    
    Main->>Integration: "platform.Stop()"
    Note over Integration: "Cleanup resources"
```

**Sources:** [CLAUDE.md:38-39](), [AGENTS.md:38-39]()

### Interface Hierarchy

The codebase follows a "Core + Optional" interface pattern. While `core.Platform` and `core.Agent` are required, many advanced features are implemented via optional interfaces that the `Engine` detects via type assertions.

```mermaid
graph TB
    subgraph "Platform Interfaces [core/]"
        PlatformCore["core.Platform<br/>(required)"]
        
        CardSender["core.CardSender<br/>(optional)"]
        InlineButtonSender["core.InlineButtonSender<br/>(optional)"]
        AudioSender["core.AudioSender<br/>(optional)"]
        VideoSender["core.VideoSender<br/>(optional)"]
        
        PlatformCore -.->|implements| CardSender
        PlatformCore -.->|implements| InlineButtonSender
        PlatformCore -.->|implements| AudioSender
    end
    
    subgraph "Agent Interfaces [core/]"
        AgentCore["core.Agent<br/>(required)"]
        
        ProviderSwitcher["core.ProviderSwitcher<br/>(optional)"]
        DoctorChecker["core.DoctorChecker<br/>(optional)"]
        ContextUsageReporter["core.ContextUsageReporter<br/>(optional)"]
        CommandProvider["core.CommandProvider<br/>(optional)"]
        
        AgentCore -.->|implements| ProviderSwitcher
        AgentCore -.->|implements| DoctorChecker
        AgentCore -.->|implements| ContextUsageReporter
    end
    
    EngineCore["core.Engine"]
    
    EngineCore -->|uses| PlatformCore
    EngineCore -->|uses| AgentCore
    EngineCore -.->|type-asserts| CardSender
    EngineCore -.->|type-asserts| ProviderSwitcher
```

**Sources:** [CLAUDE.md:48-61](), [AGENTS.md:49-61](), [changelogs/v1.3.3-beta.5.md:32-33]()

## Core Platform Interface

Platforms must implement the `core.Platform` interface to receive messages and send replies. The Engine calls these methods during the message processing pipeline.

| Method | Purpose | Called When |
|--------|---------|-------------|
| `Name() string` | Return platform identifier | Engine logging, session keys |
| `Start(handler MessageHandler) error` | Initialize connection, register callbacks | Engine startup |
| `Reply(ctx, rctx, content) error` | Send reply to original message | Agent produces response |
| `Send(ctx, rctx, content) error` | Send new message to chat | Cron jobs, relay forwarding |
| `Stop() error` | Cleanup resources | Engine shutdown |

**Sources:** [CLAUDE.md:48-50](), [AGENTS.md:49-51]()

### Reply Context Pattern

The `replyCtx` (rctx) parameter is an opaque platform-specific type that carries routing information. Platforms define their own struct and use type assertions to recover it. For example, Feishu uses this to handle `open_id` and `message_id` for threading.

```mermaid
graph LR
    Message["User Message<br/>from Platform"] --> Handler["core.MessageHandler"]
    Handler --> ProcessingCtx["replyCtx (opaque type)"]
    ProcessingCtx --> Reply["Platform.Reply(ctx, rctx, content)"]
    Reply --> TypeAssert["rc := rctx.(PlatformSpecificCtx)"]
    TypeAssert --> SendAPI["Platform API Call"]
```

**Sources:** [CLAUDE.md:48-54](), [CHANGELOG.md:13-19]()

## Core Agent Interface

Agents must implement the `core.Agent` interface to manage sessions and process messages. The Engine calls these methods to orchestrate conversation state.

| Method | Purpose | Called When |
|--------|---------|-------------|
| `Name() string` | Return agent identifier | Engine logging |
| `StartSession(ctx, sessionID) (AgentSession, error)` | Create subprocess/connection | User sends first message in session |
| `Stop() error` | Cleanup resources | Engine shutdown |

**Sources:** [CLAUDE.md:51-52](), [AGENTS.md:52-53]()

### AgentSession Interface
The `AgentSession` represents a running bidirectional session.
| Method | Purpose |
|--------|---------|
| `Send(content) error` | Forward user text/files to the agent process |
| `RespondPermission(perm) error` | Send user approval/denial for a tool call |
| `Events() <-chan Event` | Stream of agent outputs (text, tool calls, status) |

**Sources:** [CLAUDE.md:53-53](), [AGENTS.md:53-53]()

## Development Workflow & Rules

### Core Design Principles
1. **No Hardcoding**: The `core/` package must remain agnostic of specific agents or platforms. Use interfaces and capability checks. [CLAUDE.md:64-74]()
2. **Registry Pattern**: Agents and platforms register in `init()` functions using `core.RegisterAgent()` and `core.RegisterPlatform()`. [CLAUDE.md:38-39]()
3. **i18n**: All user-facing strings must go through `core/i18n.go` using `e.i18n.T()`. [CLAUDE.md:131-136]()
4. **Structured Logging**: Use `slog` for all runtime logs; never use `fmt.Printf`. [CLAUDE.md:121-122]()

### Contribution Guidelines
- **Testing**: All new features must include unit tests. Bug fixes MUST include a regression test in the same PR. [AGENTS.md:149-157]()
- **Critical User Journeys (CUJ)**: Changes to `core/engine.go` or `core/session.go` should run `go test ./core/ -run TestCUJ`. [AGENTS.md:158-161]()
- **Build Tags**: Use build tags (e.g., `//go:build !no_feishu`) to allow selective compilation via the Makefile. [Makefile:24-34](), [CLAUDE.md:176-180]()

**Sources:** [CLAUDE.md:1-185](), [AGENTS.md:1-176](), [Makefile:23-68]()

---

# Page: Adding a New Platform

# Adding a New Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [core/card.go](core/card.go)
- [docs/feishu.md](docs/feishu.md)
- [npm/package.json](npm/package.json)
- [platform/discord/discord.go](platform/discord/discord.go)
- [platform/discord/discord_test.go](platform/discord/discord_test.go)
- [platform/feishu/card.go](platform/feishu/card.go)
- [platform/feishu/card_test.go](platform/feishu/card_test.go)
- [platform/feishu/feishu.go](platform/feishu/feishu.go)
- [platform/feishu/feishu_test.go](platform/feishu/feishu_test.go)
- [platform/feishu/platform_test.go](platform/feishu/platform_test.go)
- [platform/telegram/telegram.go](platform/telegram/telegram.go)
- [platform/telegram/telegram_test.go](platform/telegram/telegram_test.go)

</details>



This page is a step-by-step implementation guide for contributors who want to connect a new messaging service to cc-connect. It covers the `core.Platform` interface contract, the self-registration pattern, `core.Message` construction, session key formatting, and the optional interfaces that unlock full engine feature support.

---

## Overview

Each platform adapter is an independent Go package under `platform/`. It connects to a messaging service (via WebSocket, long polling, HTTP webhook, etc.), translates incoming events into `core.Message` values, and delivers outgoing responses through `Reply` and `Send`.

The engine never imports platform packages directly. Instead, each platform package registers itself using `core.RegisterPlatform` inside its `init()` function. The `main.go` binary then activates specific platforms through blank imports, which trigger those `init()` calls.

**Platform lifecycle flow:**

```mermaid
sequenceDiagram
    participant "main.go" as main
    participant "platform/yourplatform" as pkg
    participant "core.Registry" as reg
    participant "core.Engine" as eng
    participant "MessagingService" as svc

    main->>pkg: "blank import triggers init()"
    pkg->>reg: "core.RegisterPlatform(name, constructor)"
    main->>eng: "NewEngine(config)"
    eng->>reg: "lookup constructor by type string"
    reg-->>eng: "New(opts) Platform"
    eng->>pkg: "Platform.Start(MessageHandler)"
    pkg->>svc: "connect (WebSocket / HTTP / polling)"
    svc-->>pkg: "incoming message event"
    pkg->>eng: "handler(p, &core.Message{...})"
    eng-->>pkg: "Platform.Reply(ctx, replyCtx, content)"
    pkg->>svc: "send response"
```

Sources: [platform/feishu/feishu.go:100-107](), [platform/telegram/telegram.go:27-29](), [platform/discord/discord.go:21-23]()

---

## Step 1 — Create the Package

Create a directory under `platform/`:

```
platform/
  yourplatform/
    yourplatform.go
```

The package name must be unique. It should import `"github.com/chenhg5/cc-connect/core"`.

---

## Step 2 — Implement `core.Platform`

The `core.Platform` interface requires the following core capabilities:

| Method | Signature | Responsibility |
|--------|-----------|----------------|
| `Name` | `Name() string` | Return the platform type string (matches config `type` field) |
| `Start` | `Start(handler MessageHandler) error` | Connect to the service; deliver events by calling `handler` |
| `Reply` | `Reply(ctx context.Context, replyCtx any, content string) error` | Send a reply in-thread to the incoming message |
| `Send` | `Send(ctx context.Context, replyCtx any, content string) error` | Send a new standalone message to the same conversation |
| `Stop` | `Stop() error` | Gracefully disconnect and release resources |

**Struct layout pattern (from existing platforms):**

```mermaid
classDiagram
    class "core.Platform" {
        <<interface>>
        +Name() string
        +Start(MessageHandler) error
        +Reply(ctx, replyCtx, content) error
        +Send(ctx, replyCtx, content) error
        +Stop() error
    }
    class "yourplatform.Platform" {
        -credentials string
        -allowFrom string
        -handler core.MessageHandler
        -cancel context.CancelFunc
        +Name() string
        +Start(handler) error
        +Reply(ctx, rctx, content) error
        +Send(ctx, rctx, content) error
        +Stop() error
    }
    class "yourplatform.replyContext" {
        -conversationID string
        -messageID string
    }
    "core.Platform" <|.. "yourplatform.Platform"
    "yourplatform.Platform" --> "yourplatform.replyContext" : "stores in Message.ReplyCtx"
```

Sources: [platform/feishu/feishu.go:115-187](), [platform/telegram/telegram.go:107-129](), [platform/discord/discord.go:47-73]()

### `replyContext`

Define an unexported struct to carry whatever data is needed to address a reply back to the correct conversation. This is the value that flows through the engine as `core.Message.ReplyCtx` and comes back as the `replyCtx any` parameter in `Reply` and `Send`.

Feishu example — [platform/feishu/feishu.go:109-113]():
```go
type replyContext struct {
	messageID  string
	chatID     string
	sessionKey string
}
```

Telegram example — [platform/telegram/telegram.go:31-35]():
```go
type replyContext struct {
	chatID    int64
	threadID  int
	messageID int
}
```

---

## Step 3 — Register in `init()`

Place a call to `core.RegisterPlatform` inside `init()`:

```go
func init() {
	core.RegisterPlatform("yourplatform", New)
}
```

The first argument is the exact string used in `config.toml`. The second argument is a constructor with signature `func(opts map[string]any) (core.Platform, error)`.

Sources: [platform/feishu/feishu.go:100-107](), [platform/telegram/telegram.go:27-29](), [platform/discord/discord.go:21-23]()

---

## Step 4 — Construct `core.Message` Correctly

When your platform receives an event, build a `core.Message` and call the stored handler. The engine relies on a consistent `SessionKey` to route messages to the right session.

### `SessionKey` Format

The session key must be globally unique within a cc-connect process. The convention is:
`<platform-name>:<conversation-id>:<user-id>` (or just conversation-id if sharing sessions).

| Platform | Session key Logic | Code Reference |
|----------|-------------------|----------------|
| feishu | `feishu:chatID:userID` | [platform/feishu/feishu.go:194-196]() (implied) |
| telegram | `telegram:chatID:userID` | [platform/telegram/telegram.go:431-435]() |
| discord | `discord:channelID:userID` | [platform/discord/discord.go:209-214]() |

Sources: [platform/telegram/telegram.go:431-435](), [platform/discord/discord.go:209-214]()

### Authorization Check

Call `core.CheckAllowFrom` during initialization and verify users against `allowFrom` before dispatching.

```go
// During New()
core.CheckAllowFrom("yourplatform", allowFrom)
```

Sources: [platform/telegram/telegram.go:143-143](), [platform/discord/discord.go:86-86]()

---

## Step 5 — Optional Interfaces

Implementing these interfaces unlocks advanced engine features:

1.  **`core.ProgressStyleProvider`**: Allows the platform to report if it supports `legacy`, `compact`, or `card` streaming progress.
    *   Example (Telegram): [platform/telegram/telegram.go:208-213]()
    *   Example (Feishu): [platform/feishu/platform_test.go:63-75]()
2.  **`core.CardSender`**: For platforms supporting rich interactive cards (like Feishu).
    *   Example (Feishu): [platform/feishu/card.go:38-53]()
3.  **`core.ProgressCardPayloadSupport`**: Indicates if the platform can handle structured progress card data.
    *   Example (Discord): [platform/discord/discord.go:181-183]()
4.  **`core.PlatformLifecycleHandler`**: Allows the engine to notify the platform of lifecycle events or receive connectivity status updates.
    *   Example (Telegram): [platform/telegram/telegram.go:250-254]()

---

## Full Data Flow Diagram

This diagram maps the implementation to the code entities involved:

```mermaid
flowchart TD
    subgraph "platform/yourplatform/yourplatform.go"
        init["init()"]
        New["New(opts map[string]any)"]
        Start["Platform.Start(handler)"]
        onMsg["onMessage(rawEvent)"]
        buildMsg["&core.Message{SessionKey, Platform, UserID, Content, ReplyCtx}"]
        callHandler["handler(p, msg)"]
        Reply["Platform.Reply(ctx, rctx, content)"]
        Send["Platform.Send(ctx, rctx, content)"]
        Stop["Platform.Stop()"]
    end

    subgraph "core/"
        RegisterPlatform["core.RegisterPlatform(name, constructor)"]
        Engine["Engine.handleMessage(p, msg)"]
    end

    subgraph "MessagingService"
        Incoming["incoming event"]
        Outgoing["outgoing message"]
    end

    init --> RegisterPlatform
    New --> Start
    Start --> Incoming
    Incoming --> onMsg
    onMsg --> buildMsg
    buildMsg --> callHandler
    callHandler --> Engine
    Engine --> Reply
    Engine --> Send
    Reply --> Outgoing
    Send --> Outgoing
```

Sources: [platform/feishu/feishu.go:100-140](), [platform/telegram/telegram.go:137-213](), [platform/discord/discord.go:80-152]()

---

## Checklist

| Task | Details |
|------|---------|
| Create `platform/yourplatform/yourplatform.go` | Package under `platform/` |
| Implement `core.Platform` | `Name`, `Start`, `Reply`, `Send`, `Stop` |
| Call `core.RegisterPlatform` in `init()` | First arg matches config `type` string |
| Add blank import to `main.go` | Ensure the platform is compiled into the binary |
| Use `<platform>:<conv-id>:<user-id>` session key | Stable and unique per user/conversation |
| Support `progress_style` option | Default to `compact` if message editing is supported |
| Handle text formatting | Convert or pass through Markdown as needed |

Sources: [platform/feishu/feishu.go:100-107](), [platform/telegram/telegram.go:171-183](), [platform/discord/discord.go:104-116]()

---

# Page: Adding a New Agent

# Adding a New Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [agent/acp/agent.go](agent/acp/agent.go)
- [agent/acp/agent_test.go](agent/acp/agent_test.go)
- [agent/acp/cursor_integration_test.go](agent/acp/cursor_integration_test.go)
- [agent/acp/list_sessions.go](agent/acp/list_sessions.go)
- [agent/acp/rpc_test.go](agent/acp/rpc_test.go)
- [agent/acp/session_mode_test.go](agent/acp/session_mode_test.go)
- [agent/claudecode/claudecode.go](agent/claudecode/claudecode.go)
- [agent/claudecode/claudecode_test.go](agent/claudecode/claudecode_test.go)
- [agent/claudecode/session.go](agent/claudecode/session.go)
- [agent/claudecode/session_test.go](agent/claudecode/session_test.go)
- [agent/devin/devin.go](agent/devin/devin.go)
- [agent/devin/devin_test.go](agent/devin/devin_test.go)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [cmd/cc-connect/plugin_agent_devin.go](cmd/cc-connect/plugin_agent_devin.go)
- [core/message.go](core/message.go)
- [core/message_test.go](core/message_test.go)
- [npm/package.json](npm/package.json)

</details>



This page provides a comprehensive guide for implementing a new AI agent adapter in `cc-connect`. An agent in `cc-connect` is a wrapper around an external CLI tool (like Claude Code, Cursor, Gemini CLI, etc.) or a protocol implementation (like ACP) that translates `cc-connect's` internal messaging protocol into the agent's native format.

For information about the Claude Code agent specifically, see [Claude Code Agent](#5.1). For adding support for new messaging platforms instead, see [Adding a New Platform](#8.1).

## Agent Architecture Overview

Agents in `cc-connect` are typically subprocess-based integrations that communicate via stdio or JSON-RPC. The Engine creates agent sessions on-demand and routes user messages to them, receiving streaming events back through a channel-based interface.

### Code Entity Space to System Architecture

The following diagram maps internal code entities to the high-level system architecture:

```mermaid
graph TB
    subgraph "cc-connect Process"
        Engine["core.Engine<br/>(core/engine.go)"]
        Registry["core.RegisterAgent()<br/>(core/registry.go)"]
        SessionMgr["core.SessionManager<br/>(core/session.go)"]
    end
    
    subgraph "Agent Implementation Package"
        New["New() Factory<br/>(e.g. agent/claudecode/claudecode.go)"]
        AgentStruct["Agent struct<br/>implements core.Agent"]
        StartSession["StartSession()<br/>returns core.AgentSession"]
        SessionStruct["Session struct<br/>implements core.AgentSession"]
    end
    
    subgraph "External Execution"
        CLI["exec.Cmd<br/>(e.g. 'claude', 'gemini')"]
        ACPServer["ACP JSON-RPC Server<br/>(IDE-based agents)"]
    end
    
    Registry -->|"Stores"| New
    Engine -->|"Calls"| New
    New -->|"Returns"| AgentStruct
    AgentStruct -->|"Creates"| SessionStruct
    SessionStruct -->|"Spawns"| CLI
    SessionStruct -.->|"Connects to"| ACPServer
    SessionStruct -->|"Streams"| Engine
```

**Sources:** [agent/claudecode/claudecode.go:23-25](), [agent/claudecode/claudecode.go:36-76](), [agent/claudecode/claudecode.go:253-270](), [core/registry.go:8-23]()

## Core Agent Interface

Every agent must implement the `core.Agent` interface. This defines the minimal contract for agent lifecycle and session management.

### Required Methods

| Method | Purpose |
|--------|---------|
| `Name()` | Returns the agent's unique identifier (e.g., "claudecode", "acp"). [agent/acp/agent.go:178]() |
| `SetModel(string)` | Updates the active model for future sessions. [agent/claudecode/claudecode.go:502-506]() |
| `GetModel()` | Returns the currently configured model. [agent/claudecode/claudecode.go:508-512]() |
| `AvailableModels(ctx)` | Lists models the agent supports. [agent/claudecode/claudecode.go:514-540]() |
| `StartSession(ctx, id)` | Creates a new interactive session (e.g., `newClaudeSession`). [agent/claudecode/claudecode.go:253-270]() |
| `ListSessions(ctx)` | Lists existing sessions from disk or CLI history. [agent/claudecode/claudecode.go:272-308]() |
| `DeleteSession(ctx, id)`| Deletes a session and its associated data. [agent/claudecode/claudecode.go:310-342]() |
| `Stop()` | Cleanup when the agent is shutting down. [agent/claudecode/claudecode.go:344]() |

### Agent Initialization

Agents register themselves in an `init()` function using `core.RegisterAgent()`. This associates a type string with a factory function.

```go
func init() {
	core.RegisterAgent("claudecode", New)
}
```
**Sources:** [agent/claudecode/claudecode.go:23-25](), [agent/acp/agent.go:16-18]()

## AgentSession Interface

When `StartSession()` is called, the agent returns a `core.AgentSession`. This represents an active conversation.

### Key Responsibilities

1.  **`Send(prompt, images, files)`**: Sends user input to the agent. Subprocess-based agents write this to the `stdin` of the spawned CLI. [agent/claudecode/session.go:261-301]()
2.  **`Events()`**: Returns a channel of `core.Event`. The session's `readLoop` typically parses the CLI's output (often NDJSON) and pushes events to this channel. [agent/claudecode/session.go:204-207]()
3.  **`Close()`**: Gracefully terminates the subprocess, often by closing `stdin` and waiting for a timeout before killing the process. [agent/claudecode/session.go:413-460]()

### Event Data Flow

```mermaid
sequenceDiagram
    participant P as Platform (Feishu/TG)
    participant E as core.Engine
    participant S as core.AgentSession
    participant C as CLI Subprocess
    
    P->>E: User Message
    E->>S: Send(prompt)
    S->>C: Write to Stdin (JSON/Text)
    Note over C: Processing...
    C->>S: NDJSON Event (stdout)
    S->>S: readLoop() / mapEvent()
    S->>E: core.Event (Text/Thinking/Tool)
    E->>P: Reply to User
```

**Sources:** [agent/claudecode/session.go:204-207](), [agent/claudecode/session.go:261-301]()

## Optional Interfaces

Agents can implement optional interfaces to expose advanced features. The `core.Engine` uses type assertions to check for these.

### ProviderSwitcher
Allows runtime switching of LLM providers (Anthropic, OpenAI, Bedrock, etc.) and manages associated environment variables like `ANTHROPIC_BASE_URL`.
- `SetProviders([]core.ProviderConfig)`
- `SetActiveProvider(idx) bool`
- `GetActiveProvider() *core.ProviderConfig`
**Sources:** [agent/claudecode/claudecode.go:542-583](), [agent/claudecode/claudecode.go:78-121]()

### ModeSwitcher
Enables switching between permission modes (e.g., "yolo", "plan", "auto").
- `SetMode(string)`
- `GetMode() string`
- `PermissionModes() []core.PermissionModeInfo`
**Sources:** [agent/claudecode/claudecode.go:445-484](), [agent/claudecode/claudecode_test.go:204-227]()

### SessionEnvInjector
Injects project-specific environment variables into the agent's execution environment.
- `SetSessionEnv([]string)`
**Sources:** [agent/acp/agent.go:219-223]()

### PlatformPromptInjector
Allows the engine to inject platform-specific formatting instructions (e.g., Slack mrkdwn vs standard Markdown) into the agent's system prompt.
- `SetPlatformPrompt(string)`
**Sources:** [agent/claudecode/claudecode.go:605-609]()

## Implementing the ACP Protocol

For IDE-based agents (like Cursor or Copilot), `cc-connect` provides an `acp` (Agent Client Protocol) adapter that uses JSON-RPC 2.0 over stdio.

1.  **Transport**: The `Agent` struct manages the subprocess lifecycle and JSON-RPC communication. [agent/acp/agent.go:21-53]()
2.  **Mapping**: ACP session updates (like `agent_message_chunk` or `tool_call`) are mapped to `core.Event` types.
3.  **Capabilities**: The adapter handles capability advertisements like `session/list`. [agent/acp/agent.go:37-41]()

## Implementation Checklist

1.  **Factory**: Implement `New(opts map[string]any)` and check for CLI binary using `exec.LookPath`. [agent/claudecode/claudecode.go:127-180](), [agent/acp/agent.go:71-108]()
2.  **Spawn Isolation**: If `run_as_user` is configured, ensure the subprocess runs under the correct OS user. [agent/claudecode/claudecode.go:71-74](), [agent/claudecode/claudecode_test.go:14-34]()
3.  **System Prompt**: Inform the agent about `cc-connect` capabilities like cron scheduling and relaying. [agent/claudecode/claudecode.go:53-57](), [agent/claudecode/session.go:199-202]()
4.  **Output Handling**: Implement a robust `readLoop` that handles streaming output and maps CLI-specific tokens (like Claude's `stream-json`) to internal events. [agent/claudecode/session.go:560-630]()
5.  **Thread Safety**: Use `sync.RWMutex` to protect agent configuration that may be updated via slash commands (e.g., `/model`, `/mode`) while sessions are active. [agent/claudecode/claudecode.go:75](), [agent/acp/agent.go:52]()
6.  **Attachment Handling**: Use `core.SaveFilesToDisk` to handle incoming files, ensuring they are saved to the agent's workspace with proper sanitization to prevent path traversal. [core/message.go:134-210](), [core/message_test.go:59-109]()

**Sources:** [agent/claudecode/claudecode.go:1-190](), [agent/claudecode/session.go:1-207](), [agent/acp/agent.go:1-107](), [core/message.go:134-210]()

---

# Page: Dependencies and Build

# Dependencies and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/issue-reply.yml](.github/workflows/issue-reply.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.golangci.yml](.golangci.yml)
- [cmd/cc-connect/main_test.go](cmd/cc-connect/main_test.go)
- [cmd/cc-connect/plugin_platform_wps_agentspace.go](cmd/cc-connect/plugin_platform_wps_agentspace.go)
- [cmd/cc-connect/relay.go](cmd/cc-connect/relay.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [npm/.gitignore](npm/.gitignore)
- [npm/README.md](npm/README.md)
- [npm/install.js](npm/install.js)
- [npm/run.js](npm/run.js)
- [platform/wps-agentspace/wpsagentspace.go](platform/wps-agentspace/wpsagentspace.go)
- [platform/wps-agentspace/wpsagentspace_test.go](platform/wps-agentspace/wpsagentspace_test.go)
- [tests/blackbox/helper/agents.go](tests/blackbox/helper/agents.go)
- [tests/blackbox/helper/env.go](tests/blackbox/helper/env.go)
- [tests/blackbox/p0/basic_message_test.go](tests/blackbox/p0/basic_message_test.go)
- [tests/blackbox/p0/context_test.go](tests/blackbox/p0/context_test.go)
- [tests/blackbox/p2/config_switch_test.go](tests/blackbox/p2/config_switch_test.go)
- [tests/blackbox/platform/mock_platform.go](tests/blackbox/platform/mock_platform.go)
- [tests/e2e/regression_test.go](tests/e2e/regression_test.go)
- [tests/e2e/smoke_test.go](tests/e2e/smoke_test.go)
- [tests/integration/engine_platform_test.go](tests/integration/engine_platform_test.go)
- [tests/mocks/fake/message.go](tests/mocks/fake/message.go)
- [tests/mocks/fake/response.go](tests/mocks/fake/response.go)
- [tests/mocks/fake/session.go](tests/mocks/fake/session.go)
- [tests/mocks/mock_agent.go](tests/mocks/mock_agent.go)
- [tests/mocks/mock_platform.go](tests/mocks/mock_platform.go)
- [tests/performance/bench_test.go](tests/performance/bench_test.go)
- [tests/release_local/config_matrix/config_matrix_test.go](tests/release_local/config_matrix/config_matrix_test.go)
- [tests/release_local/engine_matrix/engine_matrix_test.go](tests/release_local/engine_matrix/engine_matrix_test.go)
- [tests/release_local/media_pipeline/media_pipeline_test.go](tests/release_local/media_pipeline/media_pipeline_test.go)
- [tests/release_local/turn_contract/turn_contract_test.go](tests/release_local/turn_contract/turn_contract_test.go)

</details>



This page documents `cc-connect`'s dependency tree, build requirements, CI/CD workflows, and testing infrastructure. It covers the Go modules powering platform integrations, the automated GitHub Actions pipelines, the multi-platform build process, and the NPM wrapper distribution.

---

## Go Module Dependencies

`cc-connect` uses Go modules for dependency management, requiring **Go 1.25.0** [go.mod:3](). The project relies on a variety of specialized SDKs for messaging platforms and terminal UI components.

### Direct Dependencies

| Module | Version | Purpose | Related Component |
|--------|---------|---------|-------------------|
| `github.com/BurntSushi/toml` | v1.6.0 | Configuration parsing | `config` package [go.mod:6]() |
| `github.com/larksuite/oapi-sdk-go/v3` | v3.5.3 | Feishu/Lark Open API | `platform/feishu` [go.mod:15]() |
| `github.com/go-telegram/bot` | v1.20.0 | Telegram Bot API | `platform/telegram` [go.mod:12]() |
| `github.com/open-dingtalk/dingtalk-stream-sdk-go` | v0.9.1 | DingTalk Stream Mode | `platform/dingtalk` [go.mod:18]() |
| `github.com/slack-go/slack` | v0.16.0 | Slack API & Socket Mode | `platform/slack` [go.mod:20]() |
| `github.com/bwmarrin/discordgo` | v0.29.0 | Discord API | `platform/discord` [go.mod:7]() |
| `github.com/line/line-bot-sdk-go/v8` | v8.19.0 | LINE Messaging API | `platform/line` [go.mod:16]() |
| `github.com/charmbracelet/bubbletea` | v1.3.10 | TUI Framework | CLI & Agent TUI [go.mod:9]() |
| `github.com/creack/pty` | v1.1.24 | PTY management | `agent` subprocesses [go.mod:11]() |
| `github.com/robfig/cron/v3` | v3.0.1 | Task scheduling | `core.CronScheduler` [go.mod:19]() |
| `modernc.org/sqlite` | v1.49.1 | CGO-free SQLite | Persistence [go.mod:24]() |

**Sources:** [go.mod:1-26](), [go.sum:1-83]()

### Dependency Architecture

The following diagram associates code entities with their underlying third-party libraries:

```mermaid
graph TB
    subgraph "Core_and_Config"
        Config["config.Config"] -- "uses" --> TOML["BurntSushi/toml"]
        Cron["core.CronJob"] -- "uses" --> CronLib["robfig/cron/v3"]
        Persistence["core.SessionManager"] -- "uses" --> SQLite["modernc.org/sqlite"]
    end
    
    subgraph "Platform_Adapters"
        TG["platform/telegram"] -- "uses" --> TGBot["go-telegram/bot"]
        FS["platform/feishu"] -- "uses" --> LarkSDK["larksuite/oapi-sdk-go"]
        DT["platform/dingtalk"] -- "uses" --> DTSDK["dingtalk-stream-sdk-go"]
        SL["platform/slack"] -- "uses" --> SlackSDK["slack-go/slack"]
    end
    
    subgraph "Agent_Subprocesses"
        AgentSess["core.AgentSession"] -- "manages" --> PTY["creack/pty"]
    end

    subgraph "Testing_Framework"
        Tests["tests/e2e"] -- "uses" --> Testify["stretchr/testify"]
    end
```

**Sources:** [go.mod:5-26](), [go.sum:1-158]()

---

## Build System

The build process is integrated into the CI pipeline, involving Node.js for web assets and Go for the main binary.

### Build Steps
1. **Web Asset Compilation**: The web dashboard is built using `pnpm` [ci.yml:34-35]().
2. **Go Binary Compilation**: The Go binary is compiled using `go build` [ci.yml:120]().

### Cross-Platform Packaging
The project is distributed as a multi-platform binary. Packaging logic for different OS/Arch combinations is handled during the release phase.
- **Darwin (macOS)**: Packaged as `.tar.gz` [npm/install.js:39](). Includes logic to remove the `com.apple.quarantine` attribute [npm/install.js:201]().
- **Linux**: Packaged as `.tar.gz` [npm/install.js:39]().
- **Windows**: Packaged as `.zip` [npm/install.js:39]().

**Sources:** [.github/workflows/ci.yml:31-41](), [npm/install.js:19-42]()

---

## CI/CD Workflows

Automated pipelines are defined in `.github/workflows/ci.yml` and execute on every push to `main`, pull request, or release [ci.yml:3-9]().

### Workflow Jobs
1. **Lint**: Sets up Node.js (v20) and pnpm (v10) to build web assets [ci.yml:19-35](), then uses `golangci-lint` for Go code [ci.yml:46-67]() and `actionlint` for workflow files [ci.yml:71-72]().
2. **Unit-test**: Runs the core test suite with `-race` detection [ci.yml:123]() and generates a `coverage.out` file [ci.yml:126]().
3. **Smoke-test**: Executes quick end-to-end sanity checks using `go test -tags=smoke,no_web ./tests/e2e/...` [ci.yml:149]().
4. **Regression-test**: Runs comprehensive functional tests using `go test -tags=regression,no_web ./tests/e2e/...` [ci.yml:165]().
5. **Performance-test**: Measures execution overhead and memory usage using `go test -bench=. -tags=performance,no_web ./tests/performance/...` [ci.yml:181]().

**Sources:** [.github/workflows/ci.yml:1-182]()

---

## Testing Infrastructure

The codebase employs a multi-tiered testing strategy, utilizing mocks and fakes to simulate complex agent and platform interactions.

### Mocking and Faking
- **`fake.FakeAgentSession`**: A simulated agent session that implements `core.AgentSession`. It manages a `promptQueue` [tests/mocks/fake/session.go:17](), simulates event streams via `Events()` [tests/mocks/fake/session.go:115](), and allows configurable response delays [tests/mocks/fake/session.go:36-39]().
- **`fake.FakeAgent`**: Implements `core.Agent` to return fake sessions or pre-configured session fixtures [tests/mocks/fake/session.go:161-213]().
- **`turn_contract.turnPlatform`**: A mock platform used in release tests to capture outbound messages and simulate inbound replies [tests/release_local/turn_contract/turn_contract_test.go:177-231]().

### Test Categories

| Tag | Purpose | Execution Command (Go) |
|-----|---------|-----------|
| `smoke` | Basic sanity check of config and component registration | `go test -tags=smoke ./tests/e2e/...` [ci.yml:149]() |
| `regression` | Validates full pipelines and concurrent agent handling | `go test -tags=regression ./tests/e2e/...` [ci.yml:165]() |
| `performance` | Benchmarks throughput and memory allocation | `go test -bench=. -tags=performance ./tests/performance/...` [ci.yml:181]() |

### Code Entity Association (Testing)

```mermaid
graph LR
    subgraph "Code_under_Test"
        Engine["core.Engine"]
        Handler["core.MessageHandler"]
    end
    
    subgraph "Test_Utilities"
        FakeAgent["fake.FakeAgent"]
        FakeSess["fake.FakeAgentSession"]
        MockPlat["mocks.MockPlatform"]
    end
    
    subgraph "Test_Scenarios"
        Pipeline["TestRegression_FullMessagePipeline"]
        Concurrent["TestRegression_ConcurrentAgents"]
    end

    Pipeline --> Engine
    Pipeline --> MockPlat
    Concurrent --> FakeAgent
    FakeAgent -- "creates" --> FakeSess
    MockPlat -- "triggers" --> Handler
```

**Sources:** [tests/e2e/regression_test.go:29-151](), [tests/mocks/fake/session.go:14-226](), [tests/release_local/turn_contract/turn_contract_test.go:249-259]()

---

## NPM Packaging

`cc-connect` is distributed via NPM as a wrapper that manages the lifecycle of the underlying Go binary.

- **`install.js`**: Detects the host platform/architecture [npm/install.js:30-42](), downloads the corresponding release from GitHub or Gitee [npm/install.js:44-49](), and extracts the binary to a local `bin/` directory [npm/install.js:158-194](). It includes logic to prevent downgrading if a newer version is already present [npm/install.js:172-177]().
- **`run.js`**: The entry point for the `cc-connect` command. It checks if the binary is missing or outdated [npm/run.js:46-58](), triggers a re-install if necessary [npm/run.js:60-71](), and finally executes the Go binary using `execFileSync` [npm/run.js:74]().

**Sources:** [npm/install.js:1-212](), [npm/run.js:1-78]()

---

# Page: Web Management UI

# Web Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/web.go](cmd/cc-connect/web.go)
- [core/management.go](core/management.go)
- [web/src/api/client.ts](web/src/api/client.ts)
- [web/src/i18n/locales/en.json](web/src/i18n/locales/en.json)
- [web/src/i18n/locales/es.json](web/src/i18n/locales/es.json)
- [web/src/i18n/locales/ja.json](web/src/i18n/locales/ja.json)
- [web/src/i18n/locales/ko.json](web/src/i18n/locales/ko.json)
- [web/src/i18n/locales/zh-TW.json](web/src/i18n/locales/zh-TW.json)
- [web/src/i18n/locales/zh.json](web/src/i18n/locales/zh.json)
- [web/src/lib/platformMeta.ts](web/src/lib/platformMeta.ts)
- [web/src/main.tsx](web/src/main.tsx)
- [web/src/pages/Projects/ProjectDetail.tsx](web/src/pages/Projects/ProjectDetail.tsx)
- [web/src/pages/Projects/ProjectList.tsx](web/src/pages/Projects/ProjectList.tsx)

</details>



The **Web Management UI** is a built-in dashboard and administrative interface for `cc-connect`. It provides a centralized location for monitoring system status, managing multi-project configurations, interacting with agents via a web-based chat (Bridge), and orchestrating scheduled tasks.

The system is composed of two primary layers:
1.  **Management API**: A Go-based REST server integrated into the core engine that handles logic and persistence [core/management.go:35-70]().
2.  **Web Dashboard**: A React-based Single Page Application (SPA) that provides the visual interface [web/src/pages/Projects/ProjectList.tsx]().

### System Overview Diagram

This diagram illustrates the relationship between the Management Server, the React frontend, and the core engine entities.

**Management Architecture Overview**
```mermaid
graph TD
    subgraph "Web Browser (React SPA)"
        UI["Dashboard UI"]
        BridgeUI["Bridge Chat Interface"]
    end

    subgraph "ManagementServer [core/management.go]"
        API["REST API (/api/v1)"]
        Auth["Token Auth Middleware"]
        Static["Static File Server (fs.FS)"]
    end

    subgraph "Core Engine Subsystems"
        Engines["engines map[string]*Engine"]
        Cron["CronScheduler"]
        BridgeSrv["BridgeServer"]
        Heartbeat["HeartbeatScheduler"]
    end

    UI -->|HTTP + Bearer Token| API
    BridgeUI -->|WebSocket| BridgeSrv
    API --> Engines
    API --> Cron
    API --> Heartbeat
    Static --> UI
```
**Sources:** [core/management.go:35-58](), [core/management.go:194-205](), [web/src/api/client.ts:21-25]()

---

## Management API

The `ManagementServer` acts as the administrative backbone of the system. It exposes endpoints for lifecycle management (restart/reload), project CRUD operations, and real-time monitoring.

### Key Responsibilities
*   **Authentication**: Validates requests using a secure token via `Authorization: Bearer <token>` [core/management.go:39](), [web/src/api/client.ts:23]().
*   **Project Management**: Allows adding, removing, and updating project settings like `Language`, `WorkDir`, and `DisabledCommands` via `ProjectSettingsUpdate` [core/management.go:18-31]().
*   **Provider Management**: Handles global LLM provider configuration and linking them to specific projects [core/management.go:135-152](), [web/src/pages/Projects/ProjectDetail.tsx:66-70]().
*   **Onboarding**: Facilitates complex setup flows, such as QR-code based authentication for Feishu and WeChat [core/management.go:52-53](), [web/src/pages/Projects/PlatformSetupQR.tsx]().

For detailed endpoint documentation and request/response schemas, see [Management API](#9.1).

**Sources:** [core/management.go:18-70](), [web/src/api/client.ts:1-25](), [web/src/pages/Projects/ProjectDetail.tsx:80-83]()

---

## Web Dashboard

The Web Dashboard is a modern React application. It can be launched via the CLI using `cc-connect web`, which automatically handles token-based login and browser redirection [cmd/cc-connect/web.go:15-79]().

### UI Modules
The dashboard is organized into several key functional areas:

| Module | Purpose | Key Code Entity |
| :--- | :--- | :--- |
| **Dashboard** | High-level overview of uptime, version, and active platforms [web/src/i18n/locales/en.json:13-22](). | `web/src/i18n/locales/en.json:13` |
| **Projects** | Multi-project management, provider linking, and heartbeat control [web/src/pages/Projects/ProjectDetail.tsx:36-60](). | `web/src/pages/Projects/ProjectList.tsx` |
| **Sessions** | Browser-based session management and history viewing [web/src/i18n/locales/en.json:62-86](). | `web/src/i18n/locales/en.json:62` |
| **Chat (Bridge)** | Direct real-time interaction with agents via WebSocket [web/src/i18n/locales/en.json:150-156](). | `web/src/i18n/locales/en.json:150` |
| **Cron** | Management of scheduled agent tasks and cron expressions [web/src/i18n/locales/en.json:106-131](). | `web/src/i18n/locales/en.json:106` |

### Internationalization (i18n)
The UI supports multiple languages including English (`en`), Chinese (`zh`/`zh-TW`), Japanese (`ja`), Korean (`ko`), and Spanish (`es`) [web/src/i18n/locales/en.json](), [web/src/i18n/locales/ja.json](), [web/src/i18n/locales/ko.json](), [web/src/i18n/locales/es.json]().

### Bridge Chat Interface
The "Bridge" feature allows users to chat with agents directly from the web browser, bypassing external messaging platforms. It utilizes the `BridgeServer` to route messages between the web UI and the underlying `Engine` [core/management.go:50](), [web/src/i18n/locales/en.json:85]().

For a deep dive into UI features and customization, see [Web Dashboard](#9.2).

**Sources:** [web/src/i18n/locales/en.json:2-11](), [web/src/pages/Projects/ProjectDetail.tsx:36-85](), [cmd/cc-connect/web.go:69-71]()

---

## Component Interaction Mapping

This diagram maps high-level UI actions to the internal Go functions and data structures they manipulate.

**UI-to-Code Functional Mapping**
```mermaid
sequenceDiagram
    participant U as Web User (React)
    participant M as ManagementServer (Go)
    participant E as Engine (Go)
    participant C as Config (Disk)

    U->>M: PATCH /api/v1/projects/:name
    Note over M: calls saveProjectSettings()
    M->>C: Persist ProjectSettingsUpdate
    C-->>M: Write Success
    M-->>U: 200 OK (ProjectDetail)

    U->>M: POST /api/v1/reload
    M->>E: Hot-reload via engines map
    E-->>M: Done
    M-->>U: 200 OK

    U->>M: GET /api/v1/cron
    M->>M: Access m.cronScheduler
    M-->>U: List of CronJobs
```
**Sources:** [core/management.go:18-31](), [core/management.go:45-50](), [web/src/pages/Projects/ProjectDetail.tsx:49-60](), [web/src/api/client.ts:52]()

---

# Page: Management API

# Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/cron.go](cmd/cc-connect/cron.go)
- [cmd/cc-connect/cron_add_test.go](cmd/cc-connect/cron_add_test.go)
- [cmd/cc-connect/cron_edit_test.go](cmd/cc-connect/cron_edit_test.go)
- [cmd/cc-connect/send.go](cmd/cc-connect/send.go)
- [cmd/cc-connect/send_test.go](cmd/cc-connect/send_test.go)
- [core/api.go](core/api.go)
- [core/api_test.go](core/api_test.go)
- [core/cron.go](core/cron.go)
- [core/cron_test.go](core/cron_test.go)
- [core/management.go](core/management.go)
- [core/management_test.go](core/management_test.go)
- [web/src/i18n/locales/en.json](web/src/i18n/locales/en.json)
- [web/src/i18n/locales/es.json](web/src/i18n/locales/es.json)
- [web/src/i18n/locales/ja.json](web/src/i18n/locales/ja.json)
- [web/src/i18n/locales/ko.json](web/src/i18n/locales/ko.json)
- [web/src/i18n/locales/zh-TW.json](web/src/i18n/locales/zh-TW.json)
- [web/src/i18n/locales/zh.json](web/src/i18n/locales/zh.json)
- [web/src/lib/platformMeta.ts](web/src/lib/platformMeta.ts)
- [web/src/pages/Projects/ProjectDetail.tsx](web/src/pages/Projects/ProjectDetail.tsx)
- [web/src/pages/Projects/ProjectList.tsx](web/src/pages/Projects/ProjectList.tsx)

</details>



The Management API is an HTTP-based REST interface exposed by the `ManagementServer` in `cc-connect`. It is designed to facilitate remote monitoring and control of the system by external clients such as the built-in React Web Dashboard, TUI clients, or mobile integrations. It complements the internal Unix socket `APIServer` by providing network-accessible, token-authenticated endpoints for project management, session observation, cron scheduling, and system operations.

### System Architecture

The `ManagementServer` acts as a bridge between the HTTP networking layer and the internal `Engine` instances. It maintains a registry of active engines and delegates project-specific operations to the appropriate orchestrator using callbacks provided during initialization.

#### Management Entity Mapping
The following diagram illustrates how the Management API components map to the underlying codebase entities.

**Management API to Code Entity Mapping**
```mermaid
graph TD
    subgraph "HTTP Layer"
        MS["ManagementServer (core/management.go)"]
        H_Status["handleStatus"]
        H_Projects["handleProjectRoutes"]
        H_Cron["handleCron"]
    end

    subgraph "Core Orchestration"
        ENG["Engine (core/engine.go)"]
        SM["SessionManager (core/session.go)"]
        CS["CronScheduler (core/cron.go)"]
        BS["BridgeServer (core/bridge.go)"]
    end

    subgraph "Persistence & Config"
        CStore["CronStore (core/cron.go)"]
        Cfg["config.toml"]
        PSU["ProjectSettingsUpdate (core/management.go)"]
    end

    MS -- "RegisterEngine()" --> ENG
    MS -- "SetCronScheduler()" --> CS
    MS -- "SetBridgeServer()" --> BS
    H_Status -- "Read State" --> ENG
    H_Projects -- "PATCH" --> PSU
    PSU -- "saveProjectSettings callback" --> Cfg
    H_Cron -- "List/Add/Del" --> CStore
    CS -- "Uses" --> CStore
```
Sources: [core/management.go:37-58](), [core/management.go:86-95](), [core/management.go:21-33](), [core/cron.go:117-121]()

---

### API Configuration and Security

The server is configured via the `[management]` block in `config.toml`. It supports CORS for web integration and requires token-based authentication for all non-OPTIONS requests.

| Setting | Type | Description |
| :--- | :--- | :--- |
| `port` | int | TCP port for the HTTP server (default: 9820) |
| `token` | string | Shared secret for Bearer/Query authentication |
| `cors_origins` | string[] | Allowed origins for browser-based clients |

#### Authentication Flow
Authentication is handled by the `authenticate` middleware [core/management.go:240-258](). It checks for a token in the `Authorization: Bearer <token>` header or the `token` query parameter [core/management.go:245-253]().

**Authentication and Request Flow**
```mermaid
sequenceDiagram
    participant Client
    participant MS as ManagementServer
    participant Mux as http.ServeMux

    Client->>MS: GET /api/v1/status?token=XYZ
    Note over MS: wrap() middleware
    MS->>MS: authenticate(r)
    alt Token Valid
        MS->>Mux: handleStatus(w, r)
        Mux-->>Client: 200 OK {"ok": true, "data": {...}}
    else Token Invalid
        MS-->>Client: 401 Unauthorized {"ok": false, "error": "..."}
    end
```
Sources: [core/management.go:217-230](), [core/management.go:240-258](), [core/management.go:260-277]()

---

### Core API Endpoints

The API is versioned under the `/api/v1` prefix.

#### 1. System Management
*   `GET /status`: Returns version, uptime, and counts of projects/platforms [core/management.go:285-322]().
*   `POST /restart`: Gracefully restarts the `cc-connect` process via callback [core/management.go:324-332]().
*   `POST /reload`: Reloads `config.toml` from disk and updates active engines [core/management.go:334-342]().
*   `GET /settings`: Retrieves global system settings [core/management.go:565-573]().
*   `PATCH /settings`: Updates global system settings via `saveGlobalSettings` callback [core/management.go:575-594]().

#### 2. Project & Session Control
The server manages projects through `handleProjectRoutes`, which routes requests based on the project name in the URL path [core/management.go:422-429]().

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/projects` | `GET` | Lists all registered projects and their basic metadata [core/management.go:348-383](). |
| `/projects/:name` | `GET` | Returns detailed configuration for a specific project [core/management.go:431-435](). |
| `/projects/:name` | `PATCH` | Updates project settings using `ProjectSettingsUpdate` [core/management.go:437-456](). |
| `/projects/:name` | `DELETE` | Removes the project from config and stops its engine [core/management.go:458-468](). |
| `/projects/:name/sessions` | `GET` | Lists all active and historical sessions for the project [core/management.go:478-510](). |

Sources: [core/management.go:21-33](), [core/management.go:422-476](), [core/management.go:478-510]()

---

### Cron and Scheduled Tasks

The Management API provides full CRUD operations for the `CronScheduler`. Jobs are persisted via `CronStore` in a JSON format [core/cron.go:144-150]().

#### Cron Job Structure
A `CronJob` represents a task that either sends a `Prompt` to an agent or executes a shell command (`Exec`) [core/cron.go:23-41]().

```go
type CronJob struct {
	ID          string    `json:"id"`
	Project     string    `json:"project"`
	SessionKey  string    `json:"session_key"`
	CronExpr    string    `json:"cron_expr"`
	Prompt      string    `json:"prompt"`
	Exec        string    `json:"exec,omitempty"`
	Enabled     bool      `json:"enabled"`
	Mute        bool      `json:"mute,omitempty"`
	SessionMode string    `json:"session_mode,omitempty"` // "reuse" or "new_per_run"
}
```
Sources: [core/cron.go:23-41](), [core/cron.go:70-72]()

#### Endpoints
*   `GET /cron`: Lists all global cron jobs [core/management.go:626-630]().
*   `POST /cron`: Creates a new scheduled task [core/management.go:632-658]().
*   `PATCH /cron/:id`: Updates job fields (e.g., toggling `Enabled` or `Mute`) [core/management.go:668-713]().
*   `DELETE /cron/:id`: Removes the job from the scheduler and disk [core/management.go:715-726]().

Sources: [core/management.go:626-726](), [core/cron.go:152-172]()

---

### Global Provider Management

The API allows managing AI providers that can be shared across multiple projects. It uses `GlobalProviderInfo` as the wire type [core/management.go:136-152]().

*   `GET /providers/global`: Lists all global providers [core/management.go:763-774]().
*   `POST /providers/global`: Adds a new global provider [core/management.go:776-794]().
*   `PATCH /providers/global/:name`: Updates an existing global provider [core/management.go:796-816]().
*   `DELETE /providers/global/:name`: Removes a global provider [core/management.go:818-831]().
*   `GET /providers/presets`: Fetches predefined provider templates [core/management.go:833-844]().

Sources: [core/management.go:136-152](), [core/management.go:763-844]()

---

### Unix Socket API (Internal)

In addition to the HTTP Management API, `cc-connect` runs a local Unix socket server (`APIServer`) at `data/run/api.sock` [core/api.go:67-71](). This is primarily used by the CLI (`cc-connect send`) for local inter-process communication [cmd/cc-connect/send.go:33-53]().

**API Server Comparison**
| Feature | Management API (HTTP) | API Server (Unix Socket) |
| :--- | :--- | :--- |
| **Transport** | TCP/HTTP | Unix Domain Socket |
| **Primary Client** | Web Dashboard / Remote Apps | CLI / Local Scripts |
| **Auth** | Token-based | Filesystem Permissions (0600) |
| **Key Function** | `ManagementServer.Start()` | `APIServer.Start()` |

**Internal Send Flow**
```mermaid
sequenceDiagram
    participant CLI as cc-connect send
    participant AS as APIServer (Unix Socket)
    participant ENG as Engine
    participant PLAT as Platform Adapter

    CLI->>AS: POST /send (JSON + Base64 Attachments)
    AS->>AS: handleSend()
    AS->>ENG: Dispatch Message
    ENG->>PLAT: Send to Messaging Platform
    PLAT-->>CLI: 200 OK
```
Sources: [core/api.go:25-39](), [core/api.go:67-84](), [core/api.go:203-248](), [cmd/cc-connect/send.go:45-53]()

---

# Page: Web Dashboard

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/plugin_web.go](cmd/cc-connect/plugin_web.go)
- [core/bridge.go](core/bridge.go)
- [core/bridge_test.go](core/bridge_test.go)
- [core/management.go](core/management.go)
- [core/progress_compact.go](core/progress_compact.go)
- [core/progress_compact_test.go](core/progress_compact_test.go)
- [core/provider_presets.go](core/provider_presets.go)
- [core/web_assets.go](core/web_assets.go)
- [docs/bridge-protocol.md](docs/bridge-protocol.md)
- [docs/bridge-protocol.zh-CN.md](docs/bridge-protocol.zh-CN.md)
- [web/embed.go](web/embed.go)
- [web/embed_stub.go](web/embed_stub.go)
- [web/src/App.tsx](web/src/App.tsx)
- [web/src/api/index.ts](web/src/api/index.ts)
- [web/src/api/providers.ts](web/src/api/providers.ts)
- [web/src/api/settings.ts](web/src/api/settings.ts)
- [web/src/components/Layout/Footer.tsx](web/src/components/Layout/Footer.tsx)
- [web/src/components/Layout/Header.tsx](web/src/components/Layout/Header.tsx)
- [web/src/components/Layout/Sidebar.tsx](web/src/components/Layout/Sidebar.tsx)
- [web/src/components/ui/Badge.tsx](web/src/components/ui/Badge.tsx)
- [web/src/hooks/useBridgeSocket.ts](web/src/hooks/useBridgeSocket.ts)
- [web/src/i18n/index.ts](web/src/i18n/index.ts)
- [web/src/i18n/locales/en.json](web/src/i18n/locales/en.json)
- [web/src/i18n/locales/es.json](web/src/i18n/locales/es.json)
- [web/src/i18n/locales/ja.json](web/src/i18n/locales/ja.json)
- [web/src/i18n/locales/ko.json](web/src/i18n/locales/ko.json)
- [web/src/i18n/locales/ru.json](web/src/i18n/locales/ru.json)
- [web/src/i18n/locales/zh-TW.json](web/src/i18n/locales/zh-TW.json)
- [web/src/i18n/locales/zh.json](web/src/i18n/locales/zh.json)
- [web/src/lib/platformMeta.ts](web/src/lib/platformMeta.ts)
- [web/src/pages/Chat/ChatList.tsx](web/src/pages/Chat/ChatList.tsx)
- [web/src/pages/Chat/ChatView.tsx](web/src/pages/Chat/ChatView.tsx)
- [web/src/pages/Dashboard.tsx](web/src/pages/Dashboard.tsx)
- [web/src/pages/Login.tsx](web/src/pages/Login.tsx)
- [web/src/pages/Projects/ProjectDetail.tsx](web/src/pages/Projects/ProjectDetail.tsx)
- [web/src/pages/Projects/ProjectList.tsx](web/src/pages/Projects/ProjectList.tsx)
- [web/src/pages/Providers/ProviderList.tsx](web/src/pages/Providers/ProviderList.tsx)
- [web/src/pages/Sessions/SessionChat.tsx](web/src/pages/Sessions/SessionChat.tsx)
- [web/src/pages/System/Config.tsx](web/src/pages/System/Config.tsx)
- [web/src/pages/System/GlobalSettings.tsx](web/src/pages/System/GlobalSettings.tsx)

</details>



The Web Dashboard is a React-based management interface for `cc-connect`. It provides a centralized UI for monitoring system status, managing multi-agent projects, interacting with agents via a web-based chat bridge, and configuring global system settings.

## System Overview and Data Flow

The dashboard interacts with the `ManagementServer` (defined in `core/management.go`) via a RESTful API and a WebSocket-based Bridge system. The frontend is built using React 19, Vite, and Tailwind CSS.

### Component Architecture

The dashboard is structured into several functional modules:
*   **Dashboard**: High-level system metrics such as project counts, uptime, and bridge status [web/src/pages/Dashboard.tsx:1-40]().
*   **Project Management**: CRUD operations for projects, platform binding, and agent-specific settings [web/src/pages/Projects/ProjectList.tsx:42-120]().
*   **Global Providers**: Management of LLM providers and model presets [web/src/pages/Providers/ProviderList.tsx:17-45]().
*   **Bridge Chat**: Real-time interaction with agents using the `Bridge` protocol [web/src/hooks/useBridgeSocket.ts:4-17]().
*   **Cron Management**: Scheduling and monitoring of automated tasks [web/src/api/cron.ts:1-10]().
*   **System Settings**: Configuration editing and service control [core/management.go:127-133]().

### Data Flow Diagram

The following diagram illustrates how the Web UI interacts with the Core Engine and external platforms.

**Web Dashboard Integration Flow**
```mermaid
graph TD
    subgraph "Browser (React UI)"
        UI["ProjectDetail.tsx"]
        Socket["useBridgeSocket.ts"]
        API["api/client.ts"]
    end

    subgraph "CC-Connect Core"
        MS["ManagementServer (core/management.go)"]
        BS["BridgeServer (core/bridge.go)"]
        Engine["Engine (core/engine.go)"]
        SM["SessionManager (core/session.go)"]
    end

    UI -- "REST API (HTTP)" --> MS
    Socket -- "WebSocket (Bridge Protocol)" --> BS
    MS -- "Register/Update" --> Engine
    BS -- "Route Messages" --> Engine
    Engine -- "State" --> SM
    Engine -- "Execute" --> Agent["AI Agent (Claude/Codex)"]
```
Sources: [core/management.go:37-73](), [core/bridge.go:26-39](), [web/src/hooks/useBridgeSocket.ts:1-14]().

---

## Global Provider Management

The Dashboard features a robust provider management system that allows users to configure LLM backends globally and reference them in specific projects.

### Provider Presets
The system can fetch recommended provider configurations from remote repositories.
*   **Remote Fetching**: The `ManagementServer` triggers fetching from GitHub or Gitee [core/provider_presets.go:13-16]().
*   **Preset Mapping**: Maps complex agent configurations (base URLs, model lists, and Codex-specific headers) into the local configuration [core/management.go:136-164]().

### Provider Entities
```mermaid
classDiagram
    class GlobalProviderInfo {
        +String Name
        +String APIKey
        +String BaseURL
        +String Model
        +String[] AgentTypes
        +Map AgentModels
        +GlobalCodexConfig Codex
    }
    class ProviderPresetsResponse {
        +ProviderPreset[] presets
    }
    class GlobalCodexConfig {
        +String WireAPI
        +Map HTTPHeaders
    }
    GlobalProviderInfo *-- GlobalCodexConfig
    ProviderPresetsResponse o-- GlobalProviderInfo : "Imported into"
```
Sources: [core/management.go:136-164](), [core/provider_presets.go:22-50]().

---

## Bridge Chat Interface

The "Bridge" is a specialized subsystem that allows the Web UI to act as a messaging platform. It uses a WebSocket connection to send and receive messages from the `cc-connect` engine.

### WebSocket Implementation
The `BridgeServer` handles the WebSocket lifecycle:
*   **Registration**: Upon connection, the client sends a `bridgeRegister` message with capabilities (text, images, audio) [core/bridge.go:100-106]().
*   **Message Handling**: It processes incoming `bridgeMessage` types and routes them to the correct project `Engine` [core/bridge.go:108-120]().
*   **Capabilities Snapshot**: When an adapter registers, the server sends a snapshot of available projects and commands [core/bridge_test.go:145-160]().

### Interactive Elements
The chat interface supports interactive components beyond simple text:
*   **Card Actions**: Structured UI interactions like button clicks [core/bridge.go:122-128]().
*   **Streaming**: Support for `reply_stream` to show real-time LLM output [web/src/pages/Chat/ChatView.tsx:96-108]().

Sources: [core/bridge.go:100-128](), [core/bridge_test.go:133-143](), [web/src/hooks/useBridgeSocket.ts:1-17]().

---

## Platform Setup (QR & Manual)

For platforms supporting interactive login (Feishu, WeChat), the dashboard provides a specialized setup flow via the `PlatformSetupQR` component.

### Platform Metadata
The dashboard uses a metadata system to define the required fields for each platform (Telegram, Discord, Slack, etc.) [web/src/lib/platformMeta.ts:18-130]().

### Setup Flow
1.  **Wizard**: Users select a platform and project name [web/src/pages/Projects/ProjectList.tsx:49-55]().
2.  **QR Mode**: For Feishu/WeChat, a QR code is generated for mobile scanning [web/src/pages/Projects/ProjectDetail.tsx:14-16]().
3.  **Manual Mode**: For other platforms, a dynamic form is generated based on `FieldDef` [web/src/lib/platformMeta.ts:1-11]().

Sources: [web/src/lib/platformMeta.ts:18-130](), [web/src/pages/Projects/ProjectList.tsx:84-93]().

---

## Session and Cron Management

### Session Browser
Users can browse active and archived sessions for any project.
*   **Project Filtering**: Sessions can be filtered by project name or platform [web/src/i18n/locales/en.json:79-81]().
*   **Bridge Status**: The UI indicates if the Bridge is connected, allowing live interaction [web/src/i18n/locales/en.json:82-85]().

### Cron Jobs
The Cron management page allows defining tasks using standard Cron expressions.
*   **Job Properties**: Includes cron expression, prompt, target project, and permission mode [web/src/i18n/locales/en.json:107-133]().
*   **Manual Trigger**: Users can "Run now" to test a scheduled task immediately [web/src/i18n/locales/en.json:117-118]().

Sources: [web/src/i18n/locales/en.json:62-86](), [web/src/i18n/locales/en.json:106-133]().

---

## System Settings and Configuration

The System page provides low-level control over the `cc-connect` instance.

### Configuration Management
*   **Global Settings**: Management of core system parameters via `getGlobalSettings` and `saveGlobalSettings` [core/management.go:60-61]().
*   **Service Control**: Provides UI for `restart` and `reload` of the daemon [web/src/i18n/locales/en.json:161-164]().
*   **Logs**: View real-time system logs with adjustable log levels [web/src/i18n/locales/en.json:160-166]().

### Internationalization (i18n)
The UI supports multiple languages including English, Chinese (Simplified/Traditional), Japanese, Korean, Spanish, and Russian [web/src/i18n/locales/en.json:1-11](), [web/src/i18n/locales/ja.json:1-11](), [web/src/i18n/locales/ko.json:1-11]().

Sources: [core/management.go:60-61](), [web/src/i18n/locales/en.json:157-168]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [agent/claudecode/claudecode.go](agent/claudecode/claudecode.go)
- [agent/claudecode/claudecode_test.go](agent/claudecode/claudecode_test.go)
- [agent/claudecode/session.go](agent/claudecode/session.go)
- [agent/claudecode/session_test.go](agent/claudecode/session_test.go)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [core/engine.go](core/engine.go)
- [core/engine_test.go](core/engine_test.go)
- [core/i18n.go](core/i18n.go)
- [core/interfaces.go](core/interfaces.go)
- [core/message.go](core/message.go)
- [core/message_test.go](core/message_test.go)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)
- [npm/package.json](npm/package.json)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within `cc-connect`. It serves as a technical reference for onboarding engineers to understand how high-level messaging concepts map to specific Go entities and implementation patterns.

## Core System Concepts

### Engine
The central orchestrator for a single project. It manages the lifecycle of message routing between one or more **Platforms** and a single **Agent**. It handles rate limiting, command registration, session persistence, and internationalization.
*   **Implementation**: Defined as `type Engine struct` in [core/engine.go:203-240]().
*   **Data Flow**: The Engine receives messages from platforms via a `MessageHandler` and routes them to the appropriate `AgentSession`.
*   **Lifecycle**: Initialized in `main.go` for each project defined in the configuration [cmd/cc-connect/main.go:193-233]().

### Project
A logical grouping that binds a specific code directory (work directory) to an agent configuration and a set of messaging platforms. A single `cc-connect` process can manage multiple projects simultaneously.
*   **Implementation**: Configured via `[[projects]]` in [config.example.toml:11-14]().
*   **Code Pointer**: Managed as a slice of engines in `main.go` [cmd/cc-connect/main.go:190-191]().

### Session (and SessionKey)
A conversation state between a user on a platform and an agent. 
*   **SessionKey**: A unique string identifying a conversation, typically formatted as `platform:user_id:chat_id` (e.g., `telegram:12345:67890`).
*   **SessionManager**: Manages the lifecycle and persistence of these sessions.
*   **Implementation**: Embedded within the Engine struct [core/engine.go:207]().

### Agent vs. AgentSession
*   **Agent**: A factory/provider for AI capabilities (e.g., Claude Code, Gemini). It defines how to start a new interactive process. [core/interfaces.go:103-111](). (Note: specific implementation like Claude Code in [agent/claudecode/claudecode.go:36-62]()).
*   **AgentSession**: An active, stateful connection to an underlying AI process (often a CLI tool like `claude`). It exposes an `Events()` channel to stream thinking, tool use, and text results. [core/interfaces.go:113-122]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ACP** | Agent Control Protocol. A protocol used for IDE-based agents like Cursor or Trae. | [npm/package.json:4-4]() |
| **Bridge** | The subsystem allowing external platform adapters to connect via WebSocket. | [config/config.go:158-165]() |
| **I18n** | Internationalization. The system for detecting user language and providing translated bot responses. | [core/i18n.go:27-32]() |
| **Relay** | Bot-to-bot communication where one agent sends a message to another project's agent. | [core/interfaces.go:40-42]() |
| **STT / TTS** | Speech-to-Text and Text-to-Speech. Systems for processing voice messages. | [config/config.go:100-101]() |
| **YOLO Mode** | A nickname for `bypassPermissions` mode where an agent executes all tools without user approval. | [agent/claudecode/claudecode.go:35-35]() |
| **NO_REPLY** | A special token that agents can return to silently skip platform delivery. | [core/interfaces.go:111-111]() |

---

## Message Processing & Events

The system uses an Event-driven architecture to handle the asynchronous nature of AI agents (which may take seconds or minutes to "think" or execute tools).

### Event Types
The `AgentSession` emits events over a channel:
1.  **EventThinking**: The agent is generating internal reasoning.
2.  **EventToolUse**: The agent is calling a local tool (e.g., `ls`, `grep`, `cat`).
3.  **EventText**: A partial or final text response.
4.  **EventResult**: The final completed response for a turn.

### Message Routing Flow
The following diagram illustrates how a natural language message from a user (Natural Language Space) is transformed into internal code entities (Code Entity Space).

**Diagram: Message Ingestion and Routing**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        UserMsg["'Check-the-logs'"]
    end

    subgraph "Code-Entity-Space"
        Platform["core.Platform"]
        Engine["core.Engine"]
        SessMgr["core.SessionManager"]
        AgentSess["core.AgentSession"]
        
        UserMsg -->|Receive| Platform
        Platform -->|MessageHandler| Engine
        Engine -->|GetSession| SessMgr
        SessMgr -->|Route| AgentSess
        AgentSess -->|exec.Command| ClaudeCLI["'claude--input-format-stream-json'"]
    end
```
Sources: [core/engine.go:203-240](), [core/interfaces.go:10-16](), [agent/claudecode/claudecode.go:27-35]()

---

## Domain Concepts

### Permission Modes
Specific to agents that can execute local commands (like Claude Code). These modes control the "human-in-the-loop" requirement.
*   **default**: Every tool call requires explicit approval via a platform button/reply.
*   **acceptEdits**: File modifications are auto-approved; shell commands are not.
*   **bypassPermissions**: Full autonomy (no approval required).
*   **Implementation**: [agent/claudecode/claudecode.go:30-35]().

### Stream Preview
A feature that provides real-time updates in the messaging app (Telegram/Feishu/Discord) by editing the message in-place as the agent "thinks" or "types".
*   **Implementation**: Controlled by `StreamPreviewConfig` in [config/config.go:103]().
*   **Logic**: Updates are throttled by `interval_ms` and `min_delta_chars` to avoid hitting platform API rate limits. [config/config.go:103]().

### ReplyContextReconstructor
An interface used by **Cron** and **Relay** systems. Since these tasks are triggered by the system (not a user message), the platform must "reconstruct" the metadata needed to send a message back to a specific channel/thread.
*   **Implementation**: [core/interfaces.go:24-26]().

### Run-As-User (Isolation)
A security feature on Linux/macOS that allows spawning an agent process under a different Unix user to provide filesystem isolation.
*   **Implementation**: Validated in [config/config.go:64-78]() and applied via `SpawnOptions` in [agent/claudecode/claudecode.go:73-73]().
*   **Logic**: Rejects `root` and validates portable-username character sets. [config/config.go:23-39]().

---

## System Components Association

This diagram maps system-level components described in documentation to the specific Go structs and files that implement them.

**Diagram: Component to Code Mapping**
```mermaid
graph LR
    subgraph "Management-&-UI"
        WebUI["Web-Dashboard"] <--> MgtServer["config.ManagementConfig"]
    end

    subgraph "Core-Orchestration"
        MgtServer --> Engine["core.Engine"]
        Engine --> Cron["core.CronScheduler"]
        Engine --> Relay["core.RelayManager"]
    end

    subgraph "Adapters"
        Engine --> AgentIF["core.Agent"]
        Engine --> PlatIF["core.Platform"]
        
        AgentIF --- Claude["claudecode.Agent"]
        PlatIF --- Feishu["feishu.Platform"]
    end
```
Sources: [config/config.go:112](), [core/engine.go:203-240](), [core/interfaces.go:10-16](), [agent/claudecode/claudecode.go:36-62]()

---

## Configuration Jargon

*   **Hot-Reload**: The ability of the engine to refresh its internal state (like switching models or providers) without a process restart. [core/engine.go:220]().
*   **SaveFuncs**: Callback functions (e.g., `saveFunc` in `I18n`) used by subsystems to persist runtime configuration changes back to the `config.toml` file. [core/i18n.go:31-32]().
*   **DataDir**: The base directory for all persistent state, including session history and workspace bindings. Defaults to `~/.cc-connect`. [config/config.go:87]().

**Sources**:
*   Engine definition and state: [core/engine.go:203-240]()
*   Internationalization: [core/i18n.go:1-120]()
*   Core Interfaces: [core/interfaces.go:1-165]()
*   Claude Code Implementation: [agent/claudecode/claudecode.go:1-195]()
*   Configuration Structure: [config/config.go:86-165]()
*   Main Entry Point: [cmd/cc-connect/main.go:43-233]()