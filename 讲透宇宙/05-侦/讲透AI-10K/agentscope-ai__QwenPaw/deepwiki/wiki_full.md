# Page: QwenPaw Overview

# QwenPaw Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ru.md](README_ru.md)
- [README_vi.md](README_vi.md)
- [README_zh.md](README_zh.md)
- [src/qwenpaw/__version__.py](src/qwenpaw/__version__.py)
- [src/qwenpaw/cli/skills_cmd.py](src/qwenpaw/cli/skills_cmd.py)
- [website/public/docs/cli.en.md](website/public/docs/cli.en.md)
- [website/public/docs/cli.zh.md](website/public/docs/cli.zh.md)
- [website/public/docs/comparison.en.md](website/public/docs/comparison.en.md)
- [website/public/docs/comparison.zh.md](website/public/docs/comparison.zh.md)
- [website/public/docs/console.en.md](website/public/docs/console.en.md)
- [website/public/docs/console.zh.md](website/public/docs/console.zh.md)
- [website/public/docs/faq.en.md](website/public/docs/faq.en.md)
- [website/public/docs/faq.zh.md](website/public/docs/faq.zh.md)
- [website/public/docs/quickstart.en.md](website/public/docs/quickstart.en.md)
- [website/public/docs/quickstart.zh.md](website/public/docs/quickstart.zh.md)
- [website/public/docs/roadmap.en.md](website/public/docs/roadmap.en.md)
- [website/public/docs/roadmap.zh.md](website/public/docs/roadmap.zh.md)
- [website/public/docs/skills.en.md](website/public/docs/skills.en.md)
- [website/public/docs/skills.zh.md](website/public/docs/skills.zh.md)
- [website/public/release-notes/v2.0.1.md](website/public/release-notes/v2.0.1.md)
- [website/public/release-notes/v2.0.1.zh.md](website/public/release-notes/v2.0.1.zh.md)
- [website/public/release-notes/v2.1.0.md](website/public/release-notes/v2.1.0.md)
- [website/public/release-notes/v2.1.0.zh.md](website/public/release-notes/v2.1.0.zh.md)
- [website/public/release-notes/v2.2.2.md](website/public/release-notes/v2.2.2.md)
- [website/public/release-notes/v2.2.2.zh.md](website/public/release-notes/v2.2.2.zh.md)
- [website/src/index.css](website/src/index.css)
- [website/src/pages/ReleaseNotes.tsx](website/src/pages/ReleaseNotes.tsx)
- [website/src/pages/releaseNotesData.ts](website/src/pages/releaseNotesData.ts)

</details>



## Purpose and Scope

QwenPaw is a personal AI assistant designed to run in a user-controlled environment. It connects to messaging channels and direct-access interfaces, and extends its capabilities through Skills and plugins. This page introduces its main architectural themes and links to child pages covering setup, desktop packaging, and release information. [README.md:31-43]()

Sources: [README.md:31-43]()

## Architecture Pillars

QwenPaw’s high-level design brings together agents, memory, extensibility, model choices, security, and multiple ways to access the assistant. The project describes multi-agent operation, layered memory, local or cloud model options, security features, file workspaces, Skills and plugins, and messaging-platform connections. [README.md:32-43]()

| Pillar | Role at a glance |
|---|---|
| Agents and collaboration | Supports independent agents with their own memory and Skills, runtime sub-agents, and ACP-based orchestration. [README.md:39-39]() |
| Memory | Combines working context, conversation history, and a ReMe-powered knowledge base that stores readable and searchable Markdown. [README.md:36-36]() |
| Extensibility | Uses Skills and plugins to extend capabilities, with MCP integration for external tools. [README.md:41-41]() |
| Access and deployment | Offers local or cloud deployment, messaging-channel connectivity, and direct access through the Console, TUI, and desktop app. [README.md:32-32](), [README.md:37-43]() |
| Security and ownership | Highlights sandboxing, Tool Guard, File Guard, and Skill Scanner, alongside a local deployment option intended to keep data on the user’s machine. [README.md:38-38](), [README.md:43-43]() |

Sources: [README.md:32-43]()

## Conceptual Mapping: From Natural Language to Code Entities

These diagrams connect user-facing concepts to names and configuration entities documented in the repository. They are orientation aids; the linked child pages cover their subjects in greater detail. [README.md:31-43]()

### System Mapping Overview

```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserIntent"["Ask for help"]
        "Message"["Send a message"]
        "Extend"["Add or configure capabilities"]
    end

    subgraph "Code Entity Space"
        "QwenPawCLI"["qwenpaw"]
        "GlobalConfig"["config.json"]
        "AgentConfig"["agent.json"]
        "WorkspaceSkills"["workspaces/{agent_id}/skills/"]
        "SkillPool"["skill_pool/"]
        "ProviderConfig"["providers.json"]
    end

    "UserIntent" --> "QwenPawCLI"
    "Message" --> "AgentConfig"
    "AgentConfig" --> "WorkspaceSkills"
    "Extend" --> "WorkspaceSkills"
    "Extend" --> "SkillPool"
    "GlobalConfig" --> "ProviderConfig"
```

The project publishes the `qwenpaw` command. Its configuration documentation distinguishes global `config.json` from per-agent `agent.json`; the documented workspace layout includes agent-local `skills/`, a shared `skill_pool/`, and a secret-directory `providers.json`. [README.md:31-43]()

Sources: [README.md:31-43]()

### User Access and Workspace Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Ask"["Ask a question"]
        "Reach"["Reach the assistant"]
        "Remember"["Keep or retrieve knowledge"]
    end

    subgraph "Code Entity Space"
        "DingTalk"["DingTalk"]
        "Feishu"["Feishu"]
        "QQ"["QQ"]
        "Discord"["Discord"]
        "Console"["Console"]
        "TUI"["TUI"]
        "DesktopApp"["Desktop app"]
        "MemoryFile"["MEMORY.md"]
        "DailyMemory"["memory/"]
        "AgentWorkspace"["workspaces/{agent_id}/"]
    end

    "Ask" --> "DingTalk"
    "Ask" --> "Feishu"
    "Ask" --> "QQ"
    "Ask" --> "Discord"
    "Ask" --> "Console"
    "Ask" --> "TUI"
    "Ask" --> "DesktopApp"
    "Reach" --> "DingTalk"
    "Reach" --> "Feishu"
    "Reach" --> "QQ"
    "Reach" --> "Discord"
    "Reach" --> "Console"
    "Reach" --> "TUI"
    "Reach" --> "DesktopApp"
    "Remember" --> "MemoryFile"
    "Remember" --> "DailyMemory"
    "MemoryFile" --> "AgentWorkspace"
    "DailyMemory" --> "AgentWorkspace"
```

The README lists messaging platforms and the Console, TUI, and desktop app as access paths. The workspace documentation identifies `MEMORY.md` and `memory/` as locations for agent memory. [README.md:36-36](), [README.md:42-42]()

Sources: [README.md:36-36](), [README.md:42-42]()

## Workspace and Data Persistence Mapping

QwenPaw documents a structured configuration layout: global configuration and individual agent configuration. Its working directory layout is organized under agent workspaces and skill pools. [README.md:31-43]()

| Path or file | High-level purpose |
|---|---|
| `config.json` | Global configuration, including provider configuration and the agent list. [README.md:31-43]() |
| `workspaces/{agent_id}/agent.json` | Agent-specific configuration. [README.md:31-43]() |
| `workspaces/{agent_id}/chats.json` | Conversation history. [README.md:31-43]() |
| `workspaces/{agent_id}/MEMORY.md` and `memory/` | Long-term and daily memory files. [README.md:36-36]() |
| `workspaces/{agent_id}/skills/` | Skills available in the agent workspace. [README.md:41-41]() |
| `skill_pool/` | Local shared Skills pool. [README.md:41-41]() |
| `providers.json` | Model provider configuration and API keys, stored under the secret directory. [README.md:37-43]() |

Sources: [README.md:31-43]()

## Key Capabilities

The project describes QwenPaw as a personal assistant with extensible Skills, local and cloud model options, and multiple access channels. The following summarizes its advertised capabilities; implementation details belong in the linked subsystem pages. [README.md:32-43]()

- **Skills and workflows:** Skills are the stated mechanism for extending what the assistant can do, and can be combined with plugins and scheduled tasks into workflows. [README.md:41-41](), [README.md:50-55]()
- **Memory:** The README describes layered memory, including working context, conversation history, and a ReMe-powered personal knowledge base. [README.md:36-36]()
- **Model options:** QwenPaw advertises local model use as well as support for Ollama, LM Studio, and cloud providers. [README.md:37-37]()
- **Security features:** The overview names Sandbox, Tool Guard, File Guard, and Skill Scanner among its built-in security features. [README.md:38-38]()
- **Multiple access paths:** Messaging channels are complemented by the Console, TUI, and desktop app. [README.md:42-42]()

Sources: [README.md:36-55]()

## Subsystem Navigation and Further Reading

This parent page provides orientation rather than implementation guidance. Follow the child pages for practical setup, desktop packaging, and project history. [README.md:31-43]()

- **Getting Started** — Installation options, first-run initialization with `qwenpaw init`, and a quick-start guide. For details, see [Getting Started](#1.1). [README.md:31-43]()
- **Desktop Application** — Desktop application build and distribution topics, including Tauri, PyInstaller, installer hooks, computer-use server, and CI release workflow. For details, see [Desktop Application](#1.2).
- **Release Notes & Roadmap** — Versioned release notes and roadmap/comparison documents. For details, see [Release Notes & Roadmap](#1.3). The version module currently identifies the package as `2.3.0b3`. [src/qwenpaw/__version__.py:1-3]()

Sources: [src/qwenpaw/__version__.py:1-3](), [README.md:31-43]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/install.bat](scripts/install.bat)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [src/qwenpaw/cli/skills_cmd.py](src/qwenpaw/cli/skills_cmd.py)
- [src/qwenpaw/cli/update_cmd.py](src/qwenpaw/cli/update_cmd.py)
- [tests/unit/cli/test_cli_update.py](tests/unit/cli/test_cli_update.py)
- [website/public/docs/cli.en.md](website/public/docs/cli.en.md)
- [website/public/docs/cli.zh.md](website/public/docs/cli.zh.md)
- [website/public/docs/console.en.md](website/public/docs/console.en.md)
- [website/public/docs/console.zh.md](website/public/docs/console.zh.md)
- [website/public/docs/faq.en.md](website/public/docs/faq.en.md)
- [website/public/docs/faq.zh.md](website/public/docs/faq.zh.md)
- [website/public/docs/quickstart.en.md](website/public/docs/quickstart.en.md)
- [website/public/docs/quickstart.zh.md](website/public/docs/quickstart.zh.md)
- [website/public/docs/skills.en.md](website/public/docs/skills.en.md)
- [website/public/docs/skills.zh.md](website/public/docs/skills.zh.md)
- [website/src/index.css](website/src/index.css)

</details>



## Purpose and Scope

This page covers installation options, first-run initialization with `qwenpaw init`, and the shortest path to a working QwenPaw Console. It focuses on the script installer, Docker, and the Desktop app, then explains how to initialize and launch the service [website/public/docs/quickstart.en.md:1-22]().

Sources: [website/public/docs/quickstart.en.md:1-22]()

---

## Installation Methods

Choose an installation method based on how much of the runtime environment you want to manage yourself. The quick-start guide lists script installation, Docker, and the Desktop app alongside other deployment options [website/public/docs/quickstart.en.md:3-13]().

| Method | Requirements and fit | What to know |
|---|---|---|
| Script installer | No preinstalled Python required; suitable when you want the installer to manage the environment. | The Unix installer uses `uv`, installs into `~/.qwenpaw` by default, and creates a Python 3.12 virtual environment [scripts/install.sh:6-7]() [scripts/install.sh:26-31](). |
| Docker | Requires Docker; suitable for containerized deployment. | Persistent volumes separate working data, secrets, and backups [website/public/docs/quickstart.en.md:172-187](). |
| Desktop app | Suitable for users who prefer a graphical interface and do not want to use the command line. | The quick-start guide describes it as a double-click graphical application; installation and build details are outside the supplied source excerpts [website/public/docs/quickstart.en.md:5-13](). |

Sources: [website/public/docs/quickstart.en.md:3-13](), [website/public/docs/quickstart.en.md:172-187](), [scripts/install.sh:6-7](), [scripts/install.sh:26-31]()

### Script Installation

The Unix installer supports macOS and Linux. It installs QwenPaw under `~/.qwenpaw` unless `QWENPAW_HOME` is set, and places the managed virtual environment at `$QWENPAW_HOME/venv` [scripts/install.sh:26-31](). It does not require a preinstalled Python runtime: the script ensures `uv` is available, then asks `uv` to create a Python 3.12 environment [scripts/install.sh:6-7]() [scripts/install.sh:108-138]() [scripts/install.sh:149-160]().

For macOS or Linux, run the installer command documented in the quick-start guide [website/public/docs/quickstart.en.md:71-83]().

The installer’s main stages are:

1. **Resolve `uv`.** `ensure_uv()` checks whether `uv` is on `PATH` or in common user locations, and otherwise runs the `uv` installer. The script then checks that the installed `uv` version meets its minimum version requirement [scripts/install.sh:108-147]().
2. **Prepare the Python environment.** The script creates or updates `$QWENPAW_HOME/venv` with Python 3.12 and verifies that the environment’s Python executable exists [scripts/install.sh:149-160]().
3. **Install QwenPaw.** The installer accepts options such as `--version`, `--from-source`, `--extras`, and `--prerelease`; these are parsed before installation proceeds [scripts/install.sh:58-97]().
4. **Prepare Console assets when installing from source.** `prepare_console()` checks for existing package assets, copies prebuilt `console/dist` assets when available, and can attempt to build them when the required project files are present [scripts/install.sh:169-195]().

For Windows, the quick-start guide documents PowerShell and CMD installer entry points [website/public/docs/quickstart.en.md:85-97](). The supplied PowerShell installer excerpt shows that it uses `~/.qwenpaw` by default, accepts an optional `QWENPAW_HOME`, and has an `Ensure-Uv` flow that checks a user-provided path, `PATH`, common locations, and download options [scripts/install.ps1:17-35]() [scripts/install.ps1:123-168]().

**Diagram: Installation entry points mapped to installer entities**

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    ScriptInstall["Script installation"]
    UnixInstall["macOS or Linux installer"]
    WindowsInstall["Windows PowerShell installer"]
    ManagedEnv["Managed Python environment"]
  end

  subgraph "Code_Entity_Space"
    InstallSh["scripts/install.sh"]
    InstallPs1["scripts/install.ps1"]
    EnsureUv["ensure_uv()"]
    EnsureUvWin["Ensure-Uv"]
    QwenpawHome["QWENPAW_HOME"]
    QwenpawVenv["QWENPAW_VENV"]
    Python312["PYTHON_VERSION"]
  end

  ScriptInstall --> UnixInstall
  ScriptInstall --> WindowsInstall
  UnixInstall --> InstallSh
  WindowsInstall --> InstallPs1
  InstallSh --> EnsureUv
  InstallPs1 --> EnsureUvWin
  EnsureUv --> QwenpawHome
  EnsureUvWin --> QwenpawHome
  QwenpawHome --> QwenpawVenv
  QwenpawVenv --> Python312
  ManagedEnv --> QwenpawVenv
```

Sources: [website/public/docs/quickstart.en.md:71-97](), [scripts/install.sh:26-31](), [scripts/install.sh:108-160](), [scripts/install.ps1:17-35](), [scripts/install.ps1:123-168]()

### Docker

Docker keeps the application in a container and persists its data using named volumes. The documented run command publishes the service on `127.0.0.1:8088` and mounts separate volumes for working data, secrets, and backups [website/public/docs/quickstart.en.md:172-187]().

The documented image is `agentscope/qwenpaw:latest`. Its volume mapping has these persistence roles [website/public/docs/quickstart.en.md:172-187]():

| Volume | Container path | Documented contents |
|---|---|---|
| `qwenpaw-data` | `/app/working` | Configuration, memory, and Skills |
| `qwenpaw-secrets` | `/app/working.secret` | Model configuration and API keys |
| `qwenpaw-backups` | `/app/working.backups` | Backup archives |

The quick-start guide also documents passing a provider key through an environment variable or an environment file [website/public/docs/quickstart.en.md:176-187]().

**Diagram: Docker runtime and persistent data paths**

```mermaid
flowchart LR
  Browser["Browser"]
  HostPort["127.0.0.1:8088"]
  ContainerPort["Container port 8088"]
  QwenPaw["agentscope/qwenpaw:latest"]
  Working["/app/working"]
  Secrets["/app/working.secret"]
  Backups["/app/working.backups"]
  DataVolume["qwenpaw-data"]
  SecretsVolume["qwenpaw-secrets"]
  BackupsVolume["qwenpaw-backups"]

  Browser --> HostPort
  HostPort --> ContainerPort
  ContainerPort --> QwenPaw
  QwenPaw --> Working
  QwenPaw --> Secrets
  QwenPaw --> Backups
  Working --> DataVolume
  Secrets --> SecretsVolume
  Backups --> BackupsVolume
```

Sources: [website/public/docs/quickstart.en.md:172-187]()

### Desktop App

The quick-start guide identifies the Desktop app as a graphical installation option for users who prefer not to use the command line. It lists no prerequisite for this option [website/public/docs/quickstart.en.md:5-13](). The supplied excerpts do not include Desktop app download, installation, or first-launch instructions, so use the project’s Desktop distribution guidance for those steps.

Sources: [website/public/docs/quickstart.en.md:5-13]()

---

## First-Run Initialization with `qwenpaw init`

Initialize QwenPaw before starting the service. The CLI documents an interactive setup, a non-interactive defaults mode, and a force option for overwriting existing configuration files [website/public/docs/cli.en.md:12-32]().

| Command | Use |
|---|---|
| `qwenpaw init` | Run the interactive first-time setup [website/public/docs/cli.en.md:16-24](). |
| `qwenpaw init --defaults` | Initialize non-interactively with defaults; suitable for scripts [website/public/docs/cli.en.md:16-24](). |
| `qwenpaw init --force` | Overwrite existing configuration files [website/public/docs/cli.en.md:16-24](). |

The documented interactive flow covers these areas, in order:

1. **Default workspace initialization** creates the default workspace and configuration files [website/public/docs/cli.en.md:26-32]().
2. **LLM provider configuration** requires selecting a provider, entering its API key, and choosing a model [website/public/docs/cli.en.md:26-32]().
3. **Environment variables** can be added for tools; this step is optional [website/public/docs/cli.en.md:26-32]().
4. **Heartbeat checklist** opens `HEARTBEAT.md` in the default editor for editing [website/public/docs/cli.en.md:26-32]().

The quick-start guide describes the working directory as `~/.qwenpaw` by default and says initialization generates `config.json` and `HEARTBEAT.md` there. It also notes that `qwenpaw init --force` prompts before overwriting existing configuration [website/public/docs/quickstart.en.md:40-57]().

**Diagram: Initialization steps mapped to documented entities**

```mermaid
flowchart LR
  subgraph "Natural_Language_Space"
    Init["First-run initialization"]
    WorkspaceSetup["Default workspace setup"]
    ModelSetup["Required model setup"]
    ToolEnv["Optional tool environment variables"]
    HeartbeatSetup["Heartbeat checklist setup"]
  end

  subgraph "Code_Entity_Space"
    InitCommand["qwenpaw init"]
    DefaultsOption["--defaults"]
    ForceOption["--force"]
    WorkingDir["~/.qwenpaw"]
    ConfigJson["config.json"]
    HeartbeatMd["HEARTBEAT.md"]
  end

  Init --> InitCommand
  InitCommand --> WorkspaceSetup
  InitCommand --> ModelSetup
  InitCommand --> ToolEnv
  InitCommand --> HeartbeatSetup
  InitCommand --> WorkingDir
  DefaultsOption --> InitCommand
  ForceOption --> InitCommand
  WorkspaceSetup --> ConfigJson
  HeartbeatSetup --> HeartbeatMd
```

Sources: [website/public/docs/cli.en.md:16-32](), [website/public/docs/quickstart.en.md:40-57]()

---

## Starting the QwenPaw Service

Start the service after initialization using the `qwenpaw app` command. The CLI documents it as the service entry point on `127.0.0.1:8088` by default. Channels, scheduled jobs, and the Console depend on this service [website/public/docs/cli.en.md:34-53](). Open `http://127.0.0.1:8088/` in a browser to access the Console [website/public/docs/cli.en.md:72-83]().

The CLI also documents options for changing the bind host or port, enabling development reload, and setting the log level. The `--workers` option is deprecated and ignored; QwenPaw runs with one worker [website/public/docs/cli.en.md:39-53]().

| Option | Default | Purpose |
|---|---|---|
| `--host` | `127.0.0.1` | Set the bind host [website/public/docs/cli.en.md:45-53](). |
| `--port` | `8088` | Set the bind port [website/public/docs/cli.en.md:45-53](). |
| `--reload` | Off | Automatically reload on file changes; intended for development [website/public/docs/cli.en.md:39-53](). |
| `--log-level` | `info` | Set the logging verbosity [website/public/docs/cli.en.md:39-50](). |
| `--workers` | — | Deprecated and ignored; the service uses one worker [website/public/docs/cli.en.md:45-53](). |

The supplied source excerpts document the CLI behavior and Console address, but do not include the implementation of the `app` command or the FastAPI bootstrap. This page therefore does not describe internal server-startup functions or router registration.

Sources: [website/public/docs/cli.en.md:34-53](), [website/public/docs/cli.en.md:72-83]()

---

## Quick-Start Guide and Diagnostics

A minimal local setup is:

1. **Install** using the script installer or Docker, or choose the Desktop app if you prefer a graphical interface [website/public/docs/quickstart.en.md:5-13]() [website/public/docs/quickstart.en.md:71-97]() [website/public/docs/quickstart.en.md:172-187]().
2. **Initialize** with `qwenpaw init --defaults` for a non-interactive setup, or `qwenpaw init` for the interactive flow [website/public/docs/cli.en.md:16-32]().
3. **Start** the service with `qwenpaw app` [website/public/docs/cli.en.md:34-43]().
4. **Open the Console** at `http://127.0.0.1:8088/` [website/public/docs/cli.en.md:72-83]().
5. **Configure a model** in the Console under **Settings → Models**; model configuration is required before testing a conversation [website/public/docs/quickstart.en.md:17-22]().

| Step | Command or action | Result |
|---|---|---|
| Install | Script, Docker, or Desktop app | QwenPaw is installed or made available in its chosen runtime [website/public/docs/quickstart.en.md:5-13](). |
| Initialize | `qwenpaw init --defaults` | Creates the initial configuration using defaults [website/public/docs/cli.en.md:16-32](). |
| Launch | `qwenpaw app` | Starts the service on `127.0.0.1:8088` by default [website/public/docs/cli.en.md:34-50](). |
| Configure model | Console → Settings → Models | Configures the required provider/model before chat testing [website/public/docs/quickstart.en.md:17-22](). |
| Test | Send a message in the Console | Confirms the basic chat path is usable [website/public/docs/quickstart.en.md:17-22](). |

For read-only installation diagnostics, use `qwenpaw doctor`. The CLI documentation says it checks items including configuration, workspaces, channels, MCP, Console static assets, API reachability, and model connectivity; it does not repair files [website/public/docs/cli.en.md:108-114](). If the service is not available on port `8088`, the quick-start FAQ documents using a different port with `qwenpaw app --port 8090` [website/public/docs/faq.en.md:134-176]().

**Diagram: Natural-language quick start mapped to CLI and Console entities**

```mermaid
flowchart TD
  subgraph "Natural_Language_Space"
    Install["Install QwenPaw"]
    Initialize["Initialize configuration"]
    Launch["Start the service"]
    OpenConsole["Open the Console"]
    ConfigureModel["Configure an LLM"]
    TestChat["Test a conversation"]
  end

  subgraph "Code_Entity_Space"
    Installer["scripts/install.sh"]
    InitCommand["qwenpaw init"]
    DefaultsFlag["--defaults"]
    AppCommand["qwenpaw app"]
    DefaultAddress["127.0.0.1:8088"]
    ConsoleURL["http://127.0.0.1:8088/"]
    DoctorCommand["qwenpaw doctor"]
  end

  Install --> Installer
  Initialize --> InitCommand
  InitCommand --> DefaultsFlag
  Launch --> AppCommand
  AppCommand --> DefaultAddress
  OpenConsole --> ConsoleURL
  DefaultAddress --> ConsoleURL
  ConfigureModel --> ConsoleURL
  TestChat --> ConsoleURL
  DoctorCommand -. "read-only diagnostics" .-> AppCommand
```

Sources: [scripts/install.sh:1-7](), [website/public/docs/cli.en.md:16-32](), [website/public/docs/cli.en.md:34-53](), [website/public/docs/cli.en.md:72-83](), [website/public/docs/cli.en.md:108-114](), [website/public/docs/quickstart.en.md:17-22](), [website/public/docs/faq.en.md:134-176]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/desktop-build.yml](.github/workflows/desktop-build.yml)
- [.github/workflows/desktop-promote.yml](.github/workflows/desktop-promote.yml)
- [.github/workflows/desktop-publish.yml](.github/workflows/desktop-publish.yml)
- [.github/workflows/desktop-release.yml](.github/workflows/desktop-release.yml)
- [.github/workflows/fork-verify-desktop.yml](.github/workflows/fork-verify-desktop.yml)
- [.nvmrc](.nvmrc)
- [RELEASING.md](RELEASING.md)
- [RELEASING_zh.md](RELEASING_zh.md)
- [console/src-tauri/Cargo.lock](console/src-tauri/Cargo.lock)
- [console/src-tauri/Cargo.toml](console/src-tauri/Cargo.toml)
- [console/src-tauri/capabilities/default.json](console/src-tauri/capabilities/default.json)
- [console/src-tauri/nsis-hooks.nsh](console/src-tauri/nsis-hooks.nsh)
- [console/src-tauri/nsis-languages/English.nsh](console/src-tauri/nsis-languages/English.nsh)
- [console/src-tauri/nsis-languages/Indonesian.nsh](console/src-tauri/nsis-languages/Indonesian.nsh)
- [console/src-tauri/nsis-languages/Japanese.nsh](console/src-tauri/nsis-languages/Japanese.nsh)
- [console/src-tauri/nsis-languages/PortugueseBR.nsh](console/src-tauri/nsis-languages/PortugueseBR.nsh)
- [console/src-tauri/nsis-languages/Russian.nsh](console/src-tauri/nsis-languages/Russian.nsh)
- [console/src-tauri/nsis-languages/SimpChinese.nsh](console/src-tauri/nsis-languages/SimpChinese.nsh)
- [console/src-tauri/nsis/manage-install-processes.ps1](console/src-tauri/nsis/manage-install-processes.ps1)
- [console/src-tauri/nsis/tauri-installer.nsi](console/src-tauri/nsis/tauri-installer.nsi)
- [console/src-tauri/src/backend.rs](console/src-tauri/src/backend.rs)
- [console/src-tauri/src/backend/command.rs](console/src-tauri/src/backend/command.rs)
- [console/src-tauri/src/backend/runtime.rs](console/src-tauri/src/backend/runtime.rs)
- [console/src-tauri/src/lib.rs](console/src-tauri/src/lib.rs)
- [console/src-tauri/src/tray.rs](console/src-tauri/src/tray.rs)
- [console/src-tauri/src/updates.rs](console/src-tauri/src/updates.rs)
- [console/src-tauri/src/updates/version.rs](console/src-tauri/src/updates/version.rs)
- [console/src-tauri/src/webview_recovery.rs](console/src-tauri/src/webview_recovery.rs)
- [console/src-tauri/tauri.conf.json](console/src-tauri/tauri.conf.json)
- [console/src/App.tsx](console/src/App.tsx)
- [console/src/tauri/CloseWindowPrompt.tsx](console/src/tauri/CloseWindowPrompt.tsx)
- [console/src/tauri/DesktopClient.tsx](console/src/tauri/DesktopClient.tsx)
- [console/src/tauri/bootstrap.tsx](console/src/tauri/bootstrap.tsx)
- [scripts/pack-tauri/build_macos_pyinstaller.sh](scripts/pack-tauri/build_macos_pyinstaller.sh)
- [scripts/pack-tauri/build_pyinstaller.ps1](scripts/pack-tauri/build_pyinstaller.ps1)
- [scripts/pack-tauri/build_pyinstaller.sh](scripts/pack-tauri/build_pyinstaller.sh)
- [scripts/pack-tauri/generate_update_manifest.py](scripts/pack-tauri/generate_update_manifest.py)
- [scripts/pack-tauri/qwenpaw.spec](scripts/pack-tauri/qwenpaw.spec)
- [scripts/pack-tauri/stage_python_runtime.py](scripts/pack-tauri/stage_python_runtime.py)
- [scripts/pack-tauri/sync_tauri_version.mjs](scripts/pack-tauri/sync_tauri_version.mjs)
- [scripts/pack-tauri/verify_model_catalog.py](scripts/pack-tauri/verify_model_catalog.py)
- [src/qwenpaw/app/mail/driver_config.py](src/qwenpaw/app/mail/driver_config.py)
- [src/qwenpaw/app/mail/monitor.py](src/qwenpaw/app/mail/monitor.py)
- [src/qwenpaw/tauri/backend_guard.py](src/qwenpaw/tauri/backend_guard.py)
- [src/qwenpaw/tauri/cli_entry.py](src/qwenpaw/tauri/cli_entry.py)
- [src/qwenpaw/tauri/entry.py](src/qwenpaw/tauri/entry.py)
- [src/qwenpaw/tauri/env.py](src/qwenpaw/tauri/env.py)
- [tests/unit/app/mail/test_driver_config.py](tests/unit/app/mail/test_driver_config.py)
- [tests/unit/app/mail/test_monitor.py](tests/unit/app/mail/test_monitor.py)
- [tests/unit/app/test_app_module_level_runtime_helpers.py](tests/unit/app/test_app_module_level_runtime_helpers.py)
- [tests/unit/routers/test_agents_mail_validation.py](tests/unit/routers/test_agents_mail_validation.py)
- [tests/unit/tauri/test_backend_guard.py](tests/unit/tauri/test_backend_guard.py)
- [tests/unit/tauri/test_cli_entry.py](tests/unit/tauri/test_cli_entry.py)
- [tests/unit/tauri/test_desktop_workflows.py](tests/unit/tauri/test_desktop_workflows.py)
- [tests/unit/tauri/test_entry.py](tests/unit/tauri/test_entry.py)
- [tests/unit/tauri/test_pyinstaller_spec.py](tests/unit/tauri/test_pyinstaller_spec.py)
- [website/README.md](website/README.md)

</details>



## Purpose and Scope

QwenPaw Desktop packages the console frontend in a Tauri application and runs the Python backend as a local sidecar. This page covers the Tauri shell, PyInstaller packaging, Windows NSIS hooks, the computer-use helper/runtime integration, and the desktop CI workflows visible in the supplied source excerpts. `[console/src-tauri/Cargo.toml:1-20]()`, `[console/src-tauri/tauri.conf.json:3-9]`, `[scripts/pack-tauri/qwenpaw.spec:3-8]()`

Sources: `[console/src-tauri/Cargo.toml:1-20]()`, `[console/src-tauri/tauri.conf.json:3-9]()`, `[scripts/pack-tauri/qwenpaw.spec:3-8]()`

---

## Packaging Architecture and Build Flavors

The codebase includes a legacy Conda-packaging route and a Tauri route that bundles a PyInstaller backend. The legacy Windows wrapper builds or selects a wheel, creates `qwenpaw-env.zip` through `build_common.py`, unpacks it under `dist/win-unpacked`, and locates its Python interpreter. The Tauri packaging scripts instead prepare a standalone Python runtime and build an onedir backend and CLI bundle using `qwenpaw.spec`. `[scripts/pack/build_win.ps1:1-12]()`, `[scripts/pack/build_win.ps1:26-70]()`, `[scripts/pack/build_common.py:4-7]()`, `[scripts/pack-tauri/build_pyinstaller.sh:57-73]`, `[scripts/pack-tauri/build_pyinstaller.sh:142-178]()`

| Flavor | Build path | Key outputs |
|---|---|---|
| Legacy Conda-packaged desktop | `build_win.ps1` invokes `build_common.py` to make a Conda-packed environment archive, then unpacks it. `[scripts/pack/build_win.ps1:59-70]()`, `[scripts/pack/build_common.py:4-7]()` | `dist/qwenpaw-env.zip` and `dist/win-unpacked`. `[scripts/pack/build_win.ps1:8-12]()` |
| Tauri desktop | The PyInstaller build scripts stage Python and invoke `qwenpaw.spec`, which defines backend and CLI entry scripts. `[scripts/pack-tauri/build_pyinstaller.sh:57-73]()`, `[scripts/pack-tauri/qwenpaw.spec:200-208]()` | An onedir `qwenpaw-backend` bundle containing backend and CLI executables. `[scripts/pack-tauri/build_pyinstaller.sh:161-178]()` |

### Build Pipeline Overview

The Tauri configuration identifies the console bootstrap distribution as `frontendDist`, runs the `build:tauri-bootstrap` command before packaging, and declares the backend and Python runtime among its bundled resources. The PyInstaller spec requires a previously built console distribution and collects it into the backend bundle. `[console/src-tauri/tauri.conf.json:5-9]`, `[console/src-tauri/tauri.conf.json:40-52]`, `[scripts/pack-tauri/qwenpaw.spec:63-71]`, `[scripts/pack-tauri/qwenpaw.spec:82-91]()`

**Diagram: Build concepts mapped to scripts and artifacts**

```mermaid
flowchart TD
    Source["QwenPaw source"]
    LegacyWin["scripts/pack/build_win.ps1"]
    Common["scripts/pack/build_common.py"]
    Wheel["dist/qwenpaw wheel"]
    Archive["dist/qwenpaw-env.zip"]
    Stage["scripts/pack-tauri/stage_python_runtime.py"]
    Build["scripts/pack-tauri/build_pyinstaller.sh"]
    Spec["scripts/pack-tauri/qwenpaw.spec"]
    Entries["src/qwenpaw/tauri/entry.py and cli_entry.py"]
    Backend["dist/pyinstaller/qwenpaw-backend"]
    Resources["tauri.conf.json bundle.resources"]
    Shell["console/src-tauri/src/lib.rs"]

    Source --> LegacyWin
    LegacyWin --> Wheel
    Wheel --> Common
    Common --> Archive
    Source --> Stage
    Stage --> Build
    Build --> Spec
    Spec --> Entries
    Spec --> Backend
    Backend --> Resources
    Resources --> Shell
```

Sources: `[scripts/pack/build_win.ps1:26-70]()`, `[scripts/pack/build_common.py:54-72]()`, `[scripts/pack/build_common.py:122-166]()`, `[scripts/pack-tauri/build_pyinstaller.sh:57-73]`, `[scripts/pack-tauri/build_pyinstaller.sh:142-178]()`, `[scripts/pack-tauri/qwenpaw.spec:200-208]()`, `[console/src-tauri/tauri.conf.json:40-52]()`, `[console/src-tauri/src/lib.rs:27-75]()`

---

## Portable Environment Creation and Packaging

### Conda-based Portable Environment

`build_common.py` selects a wheel through `--wheel` or picks the newest `dist/qwenpaw-*.whl`, creates a temporary Conda environment with the requested Python version, and installs `qwenpaw[full]` from that wheel. The helper can also cache wheels for packages affected by the Windows `conda-unpack` issue. `[scripts/pack/build_common.py:54-72]()`, `[scripts/pack/build_common.py:75-116]()`, `[scripts/pack/build_common.py:122-166]`, `[scripts/pack/build_common.py:167-189]()`

The Windows wrapper checks whether a wheel matching the current package version already exists; otherwise, it invokes the wheel build script. It then runs `build_common.py`, expands the archive into `dist/win-unpacked`, resolves the environment root, and runs `conda-unpack.exe` if available. `[scripts/pack/build_win.ps1:26-57]`, `[scripts/pack/build_win.ps1:59-95]()`

### Windows `conda-unpack` Workaround

The shared helper identifies `huggingface_hub` and `discord.py` as affected by the Windows path-rewriting issue and can download their wheels into `.cache/conda_unpack_wheels`. After unpacking, `build_win.ps1` attempts to reinstall those packages from the cache. Its embedded verification script checks imports and configures `certifi` certificate paths before import checks. `[scripts/pack/build_common.py:21-31]()`, `[scripts/pack/build_common.py:105-110]()`, `[scripts/pack/build_common.py:167-189]()`, `[scripts/pack/build_win.ps1:97-112]()`, `[scripts/pack/build_win.ps1:114-167]()`

Sources: `[scripts/pack/build_common.py:21-31]()`, `[scripts/pack/build_common.py:54-72]()`, `[scripts/pack/build_common.py:75-116]()`, `[scripts/pack/build_common.py:122-189]()`, `[scripts/pack/build_win.ps1:26-95]()`, `[scripts/pack/build_win.ps1:97-167]()`

---

## Modern Tauri Desktop with PyInstaller Backend

### Backend Python Packaging with PyInstaller

The shared PyInstaller spec defines `BACKEND_ENTRY` as `src/qwenpaw/tauri/entry.py` and `CLI_ENTRY` as `src/qwenpaw/tauri/cli_entry.py`. It passes both into one PyInstaller `Analysis` configuration and includes the repository source and mail MCP source in its module search paths. `[scripts/pack-tauri/qwenpaw.spec:200-208]()`

The spec requires `console/dist/index.html` before building, then collects that console distribution into `qwenpaw/console`. It also includes selected agent, tokenizer, security, and provider data; the bundled Hub plugin; the browser control-link engine; and package data and metadata for runtime dependencies. `[scripts/pack-tauri/qwenpaw.spec:63-91]()`, `[scripts/pack-tauri/qwenpaw.spec:94-110]()`, `[scripts/pack-tauri/qwenpaw.spec:156-198]()`

The spec separately packages platform-specific Qoder and Codex executables as binaries, checking that their expected files exist. It also includes the coding worker and collects channel-module names from the official channel catalog. `[scripts/pack-tauri/qwenpaw.spec:27-40]`, `[scripts/pack-tauri/qwenpaw.spec:112-151]()`, `[scripts/pack-tauri/qwenpaw.spec:153-154]()`

The Unix and Windows PyInstaller scripts stage Python, create a build environment from that runtime, prepare dependencies, and run PyInstaller. The Unix script checks for both the backend and CLI executables and validates the bundled provider model catalog. `[scripts/pack-tauri/build_pyinstaller.sh:17-23]()`, `[scripts/pack-tauri/build_pyinstaller.sh:57-73]`, `[scripts/pack-tauri/build_pyinstaller.sh:102-178]()`

### Staged Python Runtime

The build scripts use a staged standalone Python runtime as the source for the PyInstaller build environment. On Unix, the expected interpreter path is `console/src-tauri/binaries/python-runtime/python/bin/python3`; on Windows it is `console/src-tauri/binaries/python-runtime/python.exe`. The scripts fail if the staged interpreter is absent. `[scripts/pack-tauri/build_pyinstaller.sh:17-23]()`, `[scripts/pack-tauri/build_pyinstaller.sh:57-66]()`, `[scripts/pack-tauri/build_pyinstaller.ps1:17-27]()`, `[scripts/pack-tauri/build_pyinstaller.ps1:73-83]()`

### Tauri Rust Desktop Shell

The Rust crate defines the `qwenpaw-desktop` application binary and the `qwenpaw-computer-use-helper` binary. Its dependencies include Tauri 2, shell, dialog, and updater plugins, plus platform-specific libraries used by desktop functionality. `[console/src-tauri/Cargo.toml:1-23]`, `[console/src-tauri/Cargo.toml:28-49]()`, `[console/src-tauri/Cargo.toml:49-103]()`

The Tauri configuration sets the product name and identifier, declares a 1280 × 800 main window with minimum dimensions, and allows connections to loopback HTTP and WebSocket endpoints in its content security policy. It bundles the backend and runtime resources and configures the Windows NSIS installer template and hooks. `[console/src-tauri/tauri.conf.json:3-38]`, `[console/src-tauri/tauri.conf.json:40-82]()`

`run()` registers Tauri plugins and native commands, manages backend, computer-use, tray, and update-coordination state, and calls setup for update coordination, the backend, and tray. Window close requests are prevented and delegated to the tray close flow. `[console/src-tauri/src/lib.rs:27-75]`, `[console/src-tauri/src/lib.rs:85-91]()`

Sources: `[scripts/pack-tauri/qwenpaw.spec:27-40]()`, `[scripts/pack-tauri/qwenpaw.spec:63-110]()`, `[scripts/pack-tauri/qwenpaw.spec:112-154]()`, `[scripts/pack-tauri/qwenpaw.spec:156-208]()`, `[scripts/pack-tauri/build_pyinstaller.sh:17-23]()`, `[scripts/pack-tauri/build_pyinstaller.sh:57-73]()`, `[scripts/pack-tauri/build_pyinstaller.sh:102-178]()`, `[scripts/pack-tauri/build_pyinstaller.ps1:17-27]()`, `[scripts/pack-tauri/build_pyinstaller.ps1:73-83]()`, `[console/src-tauri/Cargo.toml:1-103]()`, `[console/src-tauri/tauri.conf.json:3-82]()`, `[console/src-tauri/src/lib.rs:27-91]()`

---

## Desktop Backend Lifecycle and Communication

The Tauri desktop client manages the lifecycle of a shared QwenPaw Agent Host. The `BackendState` struct holds the connection handle, runtime instance, generation counter, stopping flag, lifecycle mutex, and status. `[console/src-tauri/src/backend.rs:26-33]()`

The `restart_backend` command acquires a lifecycle lock and calls `attach` to connect to or launch the backend. `[console/src-tauri/src/backend.rs:60-64]()` The `setup` function initializes logging, prepares the computer-use runtime, and spawns an async task to call `restart_backend` on startup. `[console/src-tauri/src/backend.rs:67-90]()`

`detach` increments the generation, aborts any existing connection, and publishes a `Stopped` phase. `[console/src-tauri/src/backend.rs:92-99]()` `stop_and_wait` acquires the lifecycle lock, attempts to stop the runtime, and handles different outcomes like `OTHER_CLIENTS_ERROR` or general failures. `[console/src-tauri/src/backend.rs:123-154]()`

The `connect` function continuously attempts to connect to a runtime, handling `UPDATING` states by waiting. `[console/src-tauri/src/backend.rs:156-181]()` `attach` detaches any existing connection, publishes a `Starting` phase, and then attempts to `connect`. `[console/src-tauri/src/backend.rs:183-206]()`

### Runtime Discovery and Ownership

The `Runtime` struct in Rust holds metadata like protocol version, instance ID, control token, and port. `[console/src-tauri/src/backend/runtime.rs:13-24]()` It provides methods to query `other_clients` and to `stop` the backend. `[console/src-tauri/src/backend/runtime.rs:27-98]()`

The `directory` function determines the shared runtime directory, typically `~/.qwenpaw/runtime/shared`. `[console/src-tauri/src/backend/runtime.rs:109-146]()` The `connect` function acquires a `launch.lock` file to serialize discovery and startup across desktop processes. `[console/src-tauri/src/backend/runtime.rs:166-180]()` It then sends a payload to the backend to discover or launch it. `[console/src-tauri/src/backend/runtime.rs:185-190]()`

On the Python side, `BackendInstance` manages exclusive runtime ownership using a `runtime.lock` file within the working directory. `[src/qwenpaw/tauri/backend_guard.py:21-30]()`, `[src/qwenpaw/tauri/backend_guard.py:31-51]()` It publishes runtime metadata (version, instance, token, port, mode) to `runtime.json` while holding the lock. `[src/qwenpaw/tauri/backend_guard.py:53-85]()` The `request_stop` method creates a `stop-request` file to signal the native supervisor not to restart the instance. `[src/qwenpaw/tauri/backend_guard.py:87-92]()`

Tests confirm that `BackendInstance` rejects a second owner, releases the lock after process death, and uses separate discovery records for different modes (e.g., "shared" vs. "stdio"). `[tests/unit/tauri/test_backend_guard.py:40-66]()`, `[tests/unit/tauri/test_backend_guard.py:68-99]()`, `[tests/unit/tauri/test_backend_guard.py:101-105]()`

### Frontend Connection Status

The `DesktopClient` React component in the frontend manages the connection to the agent host. It uses `connectAgentHost` to subscribe to host state changes and updates its UI based on the `snapshot.phase`. `[console/src/tauri/DesktopClient.tsx:114-134]()` It displays loading animations, connection status, and error messages. `[console/src/tauri/DesktopClient.tsx:162-210]()` The `restart` function invokes `restartAgentHost` to re-establish the connection. `[console/src/tauri/DesktopClient.tsx:149-160]()`

**Diagram: Desktop Backend Communication Flow**

```mermaid
sequenceDiagram
    participant TauriApp as "Tauri Desktop App (Rust)"
    participant BackendState as "BackendState (Rust)"
    participant RuntimeModule as "runtime.rs (Rust)"
    participant BackendGuard as "backend_guard.py (Python)"
    participant QwenPawBackend as "QwenPaw Backend (Python)"

    TauriApp->>BackendState: restart_backend()
    BackendState->>BackendState: Acquire lifecycle lock
    BackendState->>RuntimeModule: connect()
    RuntimeModule->>RuntimeModule: Acquire "launch.lock"
    RuntimeModule->>QwenPawBackend: Discover/Launch (HTTP POST)
    QwenPawBackend->>BackendGuard: BackendInstance.__enter__()
    BackendGuard->>BackendGuard: Acquire "runtime.lock"
    BackendGuard->>QwenPawBackend: Publish runtime.json
    QwenPawBackend-->>RuntimeModule: Runtime details (port, token)
    RuntimeModule-->>BackendState: Runtime instance
    BackendState-->>TauriApp: Connection established
    TauriApp->>QwenPawBackend: Console requests (HTTP)

    alt Stop Backend
        TauriApp->>BackendState: stop_and_wait()
        BackendState->>BackendState: Acquire lifecycle lock
        BackendState->>RuntimeModule: stop()
        RuntimeModule->>RuntimeModule: Acquire "launch.lock"
        RuntimeModule->>QwenPawBackend: Shutdown request (HTTP POST)
        QwenPawBackend->>BackendGuard: BackendInstance.__exit__()
        BackendGuard->>BackendGuard: Release "runtime.lock", delete runtime.json
        QwenPawBackend-->>RuntimeModule: Shutdown complete
        RuntimeModule-->>BackendState: Stop successful
        BackendState-->>TauriApp: Backend stopped
    end
```

Sources: `[console/src-tauri/src/backend.rs:26-33]()`, `[console/src-tauri/src/backend.rs:60-64]()`, `[console/src-tauri/src/backend.rs:67-90]()`, `[console/src-tauri/src/backend.rs:92-99]()`, `[console/src-tauri/src/backend.rs:123-154]()`, `[console/src-tauri/src/backend.rs:156-181]()`, `[console/src-tauri/src/backend.rs:183-206]()`, `[console/src-tauri/src/backend/runtime.rs:13-24]()`, `[console/src-tauri/src/backend/runtime.rs:27-98]()`, `[console/src-tauri/src/backend/runtime.rs:109-146]()`, `[console/src-tauri/src/backend/runtime.rs:166-180]()`, `[console/src-tauri/src/backend/runtime.rs:185-190]()`, `[src/qwenpaw/tauri/backend_guard.py:21-30]()`, `[src/qwenpaw/tauri/backend_guard.py:31-51]()`, `[src/qwenpaw/tauri/backend_guard.py:53-85]()`, `[src/qwenpaw/tauri/backend_guard.py:87-92]()`, `[tests/unit/tauri/test_backend_guard.py:40-66]()`, `[tests/unit/tauri/test_backend_guard.py:68-99]()`, `[tests/unit/tauri/test_backend_guard.py:101-105]()`, `[console/src/tauri/DesktopClient.tsx:114-134]()`, `[console/src/tauri/DesktopClient.tsx:162-210]()`, `[console/src/tauri/DesktopClient.tsx:149-160]()`

---

## Computer-Use Server & Helper Subsystem

The Tauri crate declares a `qwenpaw-computer-use-helper` executable in addition to `qwenpaw-desktop`. The desktop application registers `ComputerUseRuntimeState` and includes `computer_use_runtime` and `computer_use_protocol` modules. The supplied `lib.rs` excerpt establishes that the runtime state is managed by the Tauri app; it does not expose the helper protocol or runtime implementation details. `[console/src-tauri/Cargo.toml:13-20]()`, `[console/src-tauri/src/lib.rs:3-15]`, `[console/src-tauri/src/lib.rs:68-72]()`

The manifest includes Windows graphics-capture, accessibility, and input-related API features, as well as macOS screen-capture, accessibility, and graphics dependencies. These declarations establish platform-specific native support, but the excerpts do not show the capture or input call flow. `[console/src-tauri/Cargo.toml:49-83]()`, `[console/src-tauri/Cargo.toml:88-103]()`

Sources: `[console/src-tauri/Cargo.toml:13-20]()`, `[console/src-tauri/Cargo.toml:49-83]()`, `[console/src-tauri/Cargo.toml:88-103]()`, `[console/src-tauri/src/lib.rs:3-15]`, `[console/src-tauri/src/lib.rs:68-72]()`

---

## NSIS Installer Hooks & Configuration

The Tauri bundle targets both `app` and `nsis`. Its Windows NSIS configuration names `nsis/tauri-installer.nsi` as the template and `nsis-hooks.nsh` as the installer hooks file. It also configures installer icons, languages, compression, and WebView installation mode. `[console/src-tauri/tauri.conf.json:40-82]()`

`QWENPAW_CLI_PATH_PAGE` adds an optional installer page for adding the bundled CLI to `PATH`. The page handles `/NO_QWENPAW_PATH`, `/P`, and silent-install modes; the install macro checks for `qwenpaw.exe` before invoking the path updater. The updater script is staged in the NSIS plugin directory and invoked through PowerShell. `[console/src-tauri/nsis-hooks.nsh:4-24]()`, `[console/src-tauri/nsis-hooks.nsh:26-43]()`, `[console/src-tauri/nsis-hooks.nsh:66-107]()`

The install and uninstall hooks call `QWENPAW_PREPARE_INSTALL` before the operation and restore install state afterward. The hooks also add or remove the CLI path entry and install or remove a debug launcher shortcut and its scripts. `[console/src-tauri/nsis-hooks.nsh:53-64]`, `[console/src-tauri/nsis-hooks.nsh:109-175]()`

Installer language strings for the CLI path page and installation preparation are defined in various NSIS language files, such as `Indonesian.nsh`, `Russian.nsh`, and `PortugueseBR.nsh`. These strings include titles, descriptions, checkbox labels, and messages for success or failure of PATH updates and installation preparation. `[console/src-tauri/nsis-languages/Indonesian.nsh:28-38]()`, `[console/src-tauri/nsis-languages/Russian.nsh:28-38]()`, `[console/src-tauri/nsis-languages/PortugueseBR.nsh:28-38]()`

**Diagram: NSIS lifecycle and installer integrations**

```mermaid
flowchart TD
    PreInstall["NSIS_HOOK_PREINSTALL"]
    Prepare["QWENPAW_PREPARE_INSTALL"]
    ProcessScript["manage-install-processes.ps1"]
    Install["NSIS install"]
    PostInstall["NSIS_HOOK_POSTINSTALL"]
    Restore["QWENPAW_RESTORE_INSTALL_STATE"]
    CliPage["QWENPAW_CLI_PATH_PAGE"]
    AddPath["QWENPAW_ADD_CLI_PATH_IF_SELECTED"]
    PathScript["update-qwenpaw-path.ps1"]
    Debug["QWENPAW_INSTALL_DEBUG_LAUNCHER"]
    PreUninstall["NSIS_HOOK_PREUNINSTALL"]
    Remove["QWENPAW_REMOVE_CLI_PATH"]
    PostUninstall["NSIS_HOOK_POSTUNINSTALL"]

    PreInstall --> Prepare
    Prepare --> ProcessScript
    Prepare --> Install
    Install --> PostInstall
    PostInstall --> Restore
    PostInstall --> CliPage
    CliPage --> AddPath
    AddPath --> PathScript
    PostInstall --> Debug
    PreUninstall --> Prepare
    PreUninstall --> Remove
    PostUninstall --> Restore
```

Sources: `[console/src-tauri/nsis-hooks.nsh:7-24]()`, `[console/src-tauri/nsis-hooks.nsh:26-64]()`, `[console/src-tauri/nsis-hooks.nsh:66-107]()`, `[console/src-tauri/nsis-hooks.nsh:109-175]()`, `[console/src-tauri/nsis-languages/Indonesian.nsh:28-38]()`, `[console/src-tauri/nsis-languages/Russian.nsh:28-38]()`, `[console/src-tauri/nsis-languages/PortugueseBR.nsh:28-38]()`

---

## Tauri Desktop Backend Entry Point

`src/qwenpaw/tauri/entry.py` contains the Python sidecar entry logic. `_is_frozen_desktop()` detects a frozen executable or the desktop environment marker. `_install_subprocess_guard()` is intended for frozen desktop execution; it wraps `subprocess.Popen` to redirect commands that would otherwise invoke the backend executable as though it were a Python interpreter. `[src/qwenpaw/tauri/entry.py:26-30]()`, `[src/qwenpaw/tauri/entry.py:95-118]()`, `[src/qwenpaw/tauri/entry.py:146-183]()`

`_bundled_python()` reads `QWENPAW_DESKTOP_PY_RUNTIME` and returns the configured interpreter only if it exists. When a Python-style child invocation is redirected, `_child_env_with_plugin_site()` prepends `QWENPAW_PLUGIN_SITE` to `PYTHONPATH`. `_reexec_as_bundled_python()` provides a direct `os.execv` fallback for misrouted interpreter invocations that reach the application entry point. `[src/qwenpaw/tauri/entry.py:72-93]()`, `[src/qwenpaw/tauri/entry.py:120-144]()`

`_abort_unhandled_multiprocessing_child()` exits a frozen process if PyInstaller’s `--multiprocessing-fork` flag reaches the application entry point, rather than allowing that child to continue through backend startup. `[src/qwenpaw/tauri/entry.py:50-70]()`

Sources: `[src/qwenpaw/tauri/entry.py:26-30]()`, `[src/qwenpaw/tauri/entry.py:50-93]()`, `[src/qwenpaw/tauri/entry.py:95-144]()`, `[src/qwenpaw/tauri/entry.py:146-183]()`

---

## Desktop Auto-Updates

The Tauri desktop application includes an auto-update mechanism managed by the `updates` module. `[console/src-tauri/src/updates.rs:1-12]()`

`check_desktop_update` checks for an installable update and returns `DesktopUpdate` metadata, including version, body, and whether later installation is supported. `[console/src-tauri/src/updates.rs:40-51]()`

`install_desktop_update` initiates the update process. It acquires an update guard and spawns an async task to `run_install`. `[console/src-tauri/src/updates.rs:53-61]()` `run_install` checks and downloads the update, then persists it if cached updates are supported. Finally, it calls `install_verified`. `[console/src-tauri/src/updates.rs:63-79]()`

`download_desktop_update` allows background downloading of updates, persisting them to a cache directory. `[console/src-tauri/src/updates.rs:81-113]()`

`install_downloaded_update` installs a previously downloaded update. It reads metadata from the cache, verifies the artifact's platform and signature, and then calls `install_verified`. `[console/src-tauri/src/updates.rs:115-200]()`

`install_verified` prepares the installation, coordinates with the backend to stop it if necessary, and then proceeds with the actual update installation using `tauri_plugin_updater`. `[console/src-tauri/src/updates.rs:202-215]()`

Sources: `[console/src-tauri/src/updates.rs:1-12]()`, `[console/src-tauri/src/updates.rs:40-51]()`, `[console/src-tauri/src/updates.rs:53-61]()`, `[console/src-tauri/src/updates.rs:63-79]()`, `[console/src-tauri/src/updates.rs:81-113]()`, `[console/src-tauri/src/updates.rs:115-200]()`, `[console/src-tauri/src/updates.rs:202-215]()`

---

## CI Release Workflow

The supplied `desktop-release.yml` identifies itself as a legacy fallback: its comments point to `release.yml`, `desktop-build.yml`, and `desktop-publish.yml` as the standard release path, and say that the legacy workflow is retained for emergency rollback. It triggers on published releases and manual dispatch. `[.github/workflows/desktop-release.yml:1-22]()`

The legacy workflow’s Windows and macOS packaging jobs are explicitly disabled with `if: ${{ false }}`. The shown workflow includes a Tauri Windows job path that checks out submodules, resolves a version, sets up Python, uv, Node, and Rust, then invokes the Tauri build script; the excerpt ends before the job’s complete steps are available. `[.github/workflows/desktop-release.yml:52-56]()`, `[.github/workflows/desktop-release.yml:115-119]()`, `[.github/workflows/desktop-release.yml:162-208]()`

`fork-verify-desktop.yml` is a manually dispatched verification workflow, not a release-upload workflow. It offers platform selections, builds Tauri packages on macOS and Windows, invokes platform verification actions, and stops the desktop and backend processes in cleanup steps. Its comments state that it does not upload artifacts to GitHub Releases or OSS. `[.github/workflows/fork-verify-desktop.yml:1-26]()`, `[.github/workflows/fork-verify-desktop.yml:35-42]()`, `[.github/workflows/fork-verify-desktop.yml:82-111]()`, `[.github/workflows/fork-verify-desktop.yml:113-119]()`, `[.github/workflows/fork-verify-desktop.yml:159-199]()`

The fork verification workflow passes the DashScope API key to the macOS and Windows verification actions, with `allow-flaky-llm` enabled. The legacy release workflow separately checks for `QWENPAW_DASHSCOPE_API_KEY` on release events before verification. `[.github/workflows/fork-verify-desktop.yml:97-102]()`, `[.github/workflows/fork-verify-desktop.yml:182-187]`, `[.github/workflows/desktop-release.yml:32-50]()`

Sources: `[.github/workflows/desktop-release.yml:1-22]()`, `[.github/workflows/desktop-release.yml:32-56]()`, `[.github/workflows/desktop-release.yml:115-119]()`, `[.github/workflows/desktop-release.yml:162-208]()`, `[.github/workflows/fork-verify-desktop.yml:1-26]()`, `[.github/workflows/fork-verify-desktop.yml:35-42]()`, `[.github/workflows/fork-verify-desktop.yml:82-111]()`, `[.github/workflows/fork-verify-desktop.yml:113-119]()`, `[.github/workflows/fork-verify-desktop.yml:159-199]()`

---

## Code Entity Diagrams Bridging Concepts

### Diagram 1: Desktop Startup and Native Runtime Wiring

This diagram maps the application startup concept to the `run()` function, registered commands, managed states, and setup calls visible in the Rust entry point. `run()` builds the Tauri application, registers the backend and computer-use state, and runs backend and tray setup. `[console/src-tauri/src/lib.rs:27-75]()`

```mermaid
flowchart TD
    Run["run()"]
    Builder["tauri::Builder::default()"]
    Handler["tauri::generate_handler!"]
    BackendState["backend::BackendState"]
    ComputerUseState["ComputerUseRuntimeState"]
    TrayState["tray::TrayState"]
    BackendSetup["backend::setup(app)"]
    TraySetup["tray::setup(app)"]
    ComputerUseModule["computer_use_runtime"]
    HelperBin["qwenpaw-computer-use-helper"]

    Run --> Builder
    Builder --> Handler
    Builder --> BackendState
    Builder --> ComputerUseState
    Builder --> TrayState
    Builder --> BackendSetup
    Builder --> TraySetup
    ComputerUseModule --> ComputerUseState
    HelperBin --> ComputerUseModule
```

Sources: `[console/src-tauri/src/lib.rs:3-15]()`, `[console/src-tauri/src/lib.rs:27-75]()`, `[console/src-tauri/Cargo.toml:13-20]()`

### Diagram 2: PyInstaller Backend and Tauri Resource Mapping

This diagram maps the packaging concepts to the script and file names used in the build. The PyInstaller spec names the Python backend and CLI entries, emits the backend bundle, and the Tauri configuration declares bundled resource paths. `[scripts/pack-tauri/qwenpaw.spec:200-208]()`, `[scripts/pack-tauri/build_pyinstaller.sh:142-178]()`, `[console/src-tauri/tauri.conf.json:40-52]()`

```mermaid
flowchart LR
    Stage["stage_python_runtime.py"]
    Runtime["python-runtime"]
    Build["build_pyinstaller.sh"]
    Spec["qwenpaw.spec"]
    Entry["tauri/entry.py"]
    CliEntry["tauri/cli_entry.py"]
    Bundle["dist/pyinstaller/qwenpaw-backend"]
    Resource["bundle.resources"]
    Main["qwenpaw-backend"]
    Cli["qwenpaw"]
    App["qwenpaw-desktop"]

    Stage --> Runtime
    Runtime --> Build
    Build --> Spec
    Spec --> Entry
    Spec --> CliEntry
    Spec --> Bundle
    Bundle --> Main
    Bundle --> Cli
    Main --> Resource
    Resource --> App
```

Sources: `[scripts/pack-tauri/build_pyinstaller.sh:17-23]()`, `[scripts/pack-tauri/build_pyinstaller.sh:57-73]()`, `[scripts/pack-tauri/build_pyinstaller.sh:142-178]()`, `[scripts/pack-tauri/qwenpaw.spec:200-208]()`, `[console/src-tauri/tauri.conf.json:40-52]()`, `[console/src-tauri/Cargo.toml:13-20]()`

---

# Page: Release Notes & Roadmap

# Release Notes & Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ru.md](README_ru.md)
- [README_vi.md](README_vi.md)
- [README_zh.md](README_zh.md)
- [src/qwenpaw/__version__.py](src/qwenpaw/__version__.py)
- [website/public/docs/comparison.en.md](website/public/docs/comparison.en.md)
- [website/public/docs/comparison.zh.md](website/public/docs/comparison.zh.md)
- [website/public/docs/roadmap.en.md](website/public/docs/roadmap.en.md)
- [website/public/docs/roadmap.zh.md](website/public/docs/roadmap.zh.md)
- [website/public/release-notes/v2.0.1.md](website/public/release-notes/v2.0.1.md)
- [website/public/release-notes/v2.0.1.zh.md](website/public/release-notes/v2.0.1.zh.md)
- [website/public/release-notes/v2.1.0.md](website/public/release-notes/v2.1.0.md)
- [website/public/release-notes/v2.1.0.zh.md](website/public/release-notes/v2.1.0.zh.md)
- [website/public/release-notes/v2.2.2.md](website/public/release-notes/v2.2.2.md)
- [website/public/release-notes/v2.2.2.zh.md](website/public/release-notes/v2.2.2.zh.md)
- [website/src/pages/ReleaseNotes.tsx](website/src/pages/ReleaseNotes.tsx)
- [website/src/pages/releaseNotesData.ts](website/src/pages/releaseNotesData.ts)

</details>



## Purpose and Scope

This page describes the package version, release summaries surfaced in the README, how the website release-notes page is documented to load versioned notes, the published roadmap, and the QwenPaw–OpenClaw comparison. The package version and the newest version highlighted in the README are separate values: the package declares `2.3.0b3`, while the README release highlights shown here begin with `v2.2.2`. [src/qwenpaw/__version__.py:1-3]() [README.md:61-66]()

Sources: [src/qwenpaw/__version__.py:1-3]() [README.md:61-66]()

---

## Release History

The package declares its current version as `2.3.0b3`. The README news section highlights `v2.2.2` and `v2.2.1`; the Chinese README also summarizes `v2.2.0`, `v2.1.0`, and `v2.0.1`. These summaries describe selected features and are not a complete changelog. [src/qwenpaw/__version__.py:1-3]() [README.md:61-66]() [README_zh.md:61-73]()

| Version | Published summary |
| --- | --- |
| `v2.2.2` | Console updates; QwenPaw-Flash model additions covering 9B, 27B, and 35B-A3B; PawPort for Codex/Qoder data import; Creator 2.0.1; Data 0.3.0. [README.md:61-64]() |
| `v2.2.1` | Creator 1.2 blueprint workbench, per-Agent model routing, and unified environment management. [README.md:65-66]() |
| `v2.2.0` | Self-hostable multi-user QwenPaw Hub, QwenPaw Mail, native QwenPaw Data, unified model routing, Creator 1.1, and improvements to the App Center, console, Skills, channels, and reliability. [README_zh.md:67-67]() |
| `v2.1.0` | QwenPaw OS Shell, unified Files workspace, QwenPaw Creator, Codex/Qoder agent integration, Browser-use, Computer-use, workspace checkpoints, and continuation of long-running tasks. [README_zh.md:69-69]() |
| `v2.0.1` | PawApp mini-app platform, user-editable Agent Mode, Oh-My-Paw plugins, ReMe memory enhancements, and desktop UX improvements. [README_zh.md:71-71]() |

The README links its highlighted versions to the release-notes site. For version-specific detail, use the corresponding release-note entry or the repository’s Releases page. [README.md:61-66]() [README_zh.md:63-73]() [website/public/docs/faq.en.md:76-110]() [website/public/docs/faq.zh.md:241-243]()

Sources: [src/qwenpaw/__version__.py:1-3]() [README.md:61-66]() [README_zh.md:61-73]() [website/public/docs/faq.en.md:76-110]() [website/public/docs/faq.zh.md:241-243]()

### Release Notes and Package Version Are Distinct

The package version is defined in `src/qwenpaw/__version__.py`. The README’s news list is a separate set of release summaries, so the package version should not be inferred from the newest version mentioned there. [src/qwenpaw/__version__.py:1-3]() [README.md:61-66]()

Sources: [src/qwenpaw/__version__.py:1-3]() [README.md:61-66]()

---

## Roadmap

The published English roadmap marks four work areas as **In Progress**: release evaluation rankings, lightweight codebase modularization, decision-model integration, and UI/UX optimization. [website/public/docs/roadmap.en.md:1-12]()

| Area | Roadmap item | Status |
| --- | --- | --- |
| **Release Evaluation Rankings** | Evaluate each release and update the public leaderboard. [website/public/docs/roadmap.en.md:5-8]() | In Progress [website/public/docs/roadmap.en.md:7-12]() |
| **Lightweight Codebase** | Split non-core components into plugins that can be installed and enabled on demand, reducing installation and runtime costs. [website/public/docs/roadmap.en.md:5-9]() | In Progress [website/public/docs/roadmap.en.md:8-12]() |
| **Decision Model Integration** | Integrate Jev and other decision models for collaborative decision-making. [website/public/docs/roadmap.en.md:5-10]() | In Progress [website/public/docs/roadmap.en.md:9-12]() |
| **Deep UI/UX Optimization** | Improve navigation, interactions, and visuals across screen sizes. [website/public/docs/roadmap.en.md:5-11]() | In Progress [website/public/docs/roadmap.en.md:10-12]() |

The roadmap invites contributions that expand support for channels, model providers, Skills, and MCPs, as well as refinements to existing features such as display and interaction, download hints, and Windows path compatibility. It points contributors to contribution guidance and the GitHub Open Tasks issue. [website/public/docs/roadmap.en.md:16-23]() [website/public/docs/roadmap.zh.md:16-23]()

Sources: [website/public/docs/roadmap.en.md:1-23]() [website/public/docs/roadmap.zh.md:1-23]()

---

## Implementation Architecture

### Release Workflow

QwenPaw releases four artifacts from a single version: the PyPI wheel, Docker image, desktop applications (Tauri for Windows and macOS), and the plugins bundle. These are published together by an orchestrated workflow (`.github/workflows/release.yml`) to ensure consistency; a failure in any artifact build blocks the entire release. [RELEASING.md:5-9]() [RELEASING_zh.md:5-9]()

The release process is managed by `release.yml` and operates in three phases:
1.  **Resolve**: Identifies the target draft release, resolves its `target_commitish` to a concrete SHA, and pins all downstream jobs to that SHA. It also performs a fast-fail if critical secrets (e.g., `QWENPAW_DASHSCOPE_API_KEY`) are missing for a real release. [RELEASING.md:30-32]() [RELEASING_zh.md:25-27]()
2.  **Prepare**: Builds and verifies all artifacts in parallel without publishing anything. This includes `build-wheel`, `verify-web`, `build-desktop`, and `build-plugins`. [RELEASING.md:33-38]() [RELEASING_zh.md:28-33]()
3.  **Gate + Publish**: This phase only runs if all "Prepare" jobs succeed. It publishes to PyPI, pushes the multi-architecture Docker image, attaches desktop installers to the GitHub release and uploads them to OSS, publishes plugins, and finally flips the draft release to "published". Post-publishing steps include promoting desktop `latest`/updater, deploying the website (for stable/post releases only), and opening a Release Duty verification issue. [RELEASING.md:39-46]() [RELEASING_zh.md:34-39]()

The desktop application builds are handled by specific GitHub Actions workflows. The legacy desktop build (`.github/workflows/desktop-release.yml`) is kept as a fallback but is no longer the primary release path. The current Tauri desktop builds for Windows and macOS are integrated into the unified release workflow. [RELEASING.md:11-13]() [RELEASING_zh.md:10-11]() [tests/unit/tauri/test_desktop_workflows.py:58-65]()

Title: Unified Release Workflow
```mermaid
graph TD
    A["CreateDraftGitHubRelease"] --> B{"RunReleaseWorkflow"}
    B --> C{"ResolvePhase"}
    C --> D1["BuildWheel"]
    C --> D2["VerifyWeb"]
    C --> D3["BuildDesktop"]
    C --> D4["BuildPlugins"]

    D1 --> E{"AllPrepareJobsPass"}
    D2 --> E
    D3 --> E
    D4 --> E

    E -- Yes --> F1["PublishToPyPI"]
    E -- Yes --> F2["PushDockerImage"]
    E -- Yes --> F3["UploadDesktopInstallers"]
    E -- Yes --> F4["PublishPlugins"]

    F1 --> G{"AllPublishJobsPass"}
    F2 --> G
    F3 --> G
    F4 --> G

    G -- Yes --> H["FlipDraftToPublished"]
    H --> I1["PromoteDesktopLatest"]
    H --> I2["DeployWebsite"]
    H --> I3["OpenReleaseDutyIssue"]
    E -- No --> J["ReleaseStaysDraft"]
    G -- No --> J
```
Sources: [RELEASING.md:1-47](), [RELEASING_zh.md:1-40](), [.github/workflows/desktop-release.yml:1-13](), [tests/unit/tauri/test_desktop_workflows.py:58-65]()

### Desktop Release Promotion

After a release is published, a separate "Desktop Promote" workflow (`.github/workflows/desktop-promote.yml`) runs. This workflow promotes the versioned OSS files to `latest`, generates and uploads the Tauri auto-update manifest (`qwenpaw-tauri-latest.json`), and refreshes the desktop and main index. This separation ensures that existing users' auto-updater never points to a version whose PyPI/Docker publish might still have failed. [RELEASING.md:44-45]() [.github/workflows/desktop-promote.yml:1-8]()

The promotion process involves:
1.  Checking out the release target and infrastructure. [tests/unit/tauri/test_desktop_workflows.py:71-89]() [.github/workflows/desktop-promote.yml:45-61]()
2.  Setting up Python and installing packaging dependencies. [.github/workflows/desktop-promote.yml:62-74]()
3.  Downloading and verifying desktop artifacts. [.github/workflows/desktop-promote.yml:80-86]()
4.  Installing and configuring `ossutil` for object storage operations. [.github/workflows/desktop-promote.yml:88-101]()
5.  Promoting versioned Windows and macOS Tauri installers to their `latest` counterparts in OSS. [.github/workflows/desktop-promote.yml:103-144]()
6.  Generating and uploading the Tauri updater manifest, but only for stable versions (pre-releases are skipped). This manifest points to the `latest` installers. [tests/unit/tauri/test_desktop_workflows.py:144-172]() [.github/workflows/desktop-promote.yml:146-173]()

Sources: [.github/workflows/desktop-promote.yml:1-173](), [RELEASING.md:44-45](), [tests/unit/tauri/test_desktop_workflows.py:71-172]()

### Release Notes Rendering Pipeline

The release-notes page is documented as using `RELEASE_NOTES_DATA` to enumerate release versions and loading a Markdown document for each entry. For Chinese, it tries the `.zh.md` file and falls back to `.md` when needed; other languages use `.md` directly. A successfully fetched document is represented as release content for display. [website/src/pages/releaseNotesData.ts:1-34]() [website/src/pages/ReleaseNotes.tsx:16-68]()

The page tracks loading, expanded releases, the active version, and sidebar visibility. It initializes with a release expanded, updates the active version during scrolling, and allows a reader to select a sidebar entry to navigate to its release content. [website/src/pages/ReleaseNotes.tsx:19-27]() [website/src/pages/ReleaseNotes.tsx:60-68]() [website/src/pages/ReleaseNotes.tsx:70-119]()

Title: Release Note Metadata to Rendering Flow
```mermaid
flowchart LR
  subgraph "NaturalLanguageSpace"
    ReleaseIndex["Versioned release notes"]
    LocalizedNotes["English or Chinese markdown"]
    ReaderView["Rendered release entries"]
  end

  subgraph "CodeEntitySpace"
    Metadata["RELEASE_NOTES_DATA"]
    Component["ReleaseNotes"]
    LocaleCheck["isZh"]
    Fetches["fetch release-note markdown"]
    State["releases and activeVersion"]
    Renderer["ReactMarkdown"]
  end

  ReleaseIndex -->|"versions and ordering"| Metadata
  Metadata -->|"mapped release entries"| Component
  Component -->|"checks resolved language"| LocaleCheck
  LocaleCheck -->|"selects .zh.md then fallback, or .md"| Fetches
  Fetches -->|"returns markdown text"| State
  State -->|"content rendered by"| Renderer
  Renderer -->|"release content shown as"| ReaderView
  LocalizedNotes -->|"stored as versioned markdown"| Fetches
```

Sources: [website/src/pages/releaseNotesData.ts:1-34]() [website/src/pages/ReleaseNotes.tsx:16-68]()

### Release-Note UI Behavior

Markdown rendering uses `ReactMarkdown` with GitHub-flavored Markdown, syntax highlighting, and raw-HTML handling plugins. The page renders a version navigation sidebar and release content area; scroll position updates the active version, while selecting a version navigates to its content and expands it if needed. [website/src/pages/ReleaseNotes.tsx:1-8]() [website/src/pages/ReleaseNotes.tsx:70-119]()

While release data is loading, the component returns a loading view. The sidebar supports a mobile toggle, and language changes close the sidebar and retrigger the release-fetch effect. [website/src/pages/ReleaseNotes.tsx:29-68]() [website/src/pages/ReleaseNotes.tsx:99-127]() [website/src/pages/ReleaseNotes.tsx:129-155]()

Sources: [website/src/pages/ReleaseNotes.tsx:1-8]() [website/src/pages/ReleaseNotes.tsx:29-68]() [website/src/pages/ReleaseNotes.tsx:70-127]() [website/src/pages/ReleaseNotes.tsx:129-185]()

### Roadmap and Release Metadata Bridge

The roadmap is published as English and Chinese Markdown documents. Release-version metadata is maintained separately from those roadmap documents; the roadmap presents planned work and status, while release metadata supplies version identifiers for the release-notes page. [website/public/docs/roadmap.en.md:1-23]() [website/public/docs/roadmap.zh.md:1-23]() [website/src/pages/releaseNotesData.ts:1-34]()

Title: Roadmap and Versioned Release Documentation Mapped to Repository Entities
```mermaid
flowchart LR
  subgraph "NaturalLanguageSpace"
    RoadmapItems["Roadmap areas and status"]
    VersionHistory["Versioned release history"]
    ReleaseReader["Release-note reader"]
  end

  subgraph "CodeEntitySpace"
    EnglishRoadmap["website/public/docs/roadmap.en.md"]
    ChineseRoadmap["website/public/docs/roadmap.zh.md"]
    ReleaseMetadata["website/src/pages/releaseNotesData.ts"]
    ReleasePage["website/src/pages/ReleaseNotes.tsx"]
    PackageVersion["src/qwenpaw/__version__.py"]
  end

  RoadmapItems -->|"published in English"| EnglishRoadmap
  RoadmapItems -->|"published in Chinese"| ChineseRoadmap
  VersionHistory -->|"ordered identifiers in"| ReleaseMetadata
  ReleaseMetadata -->|"supplies versions to"| ReleasePage
  ReleasePage -->|"loads markdown for"| ReleaseReader
  PackageVersion -->|"defines package version separately from"| ReleaseMetadata
```

Sources: [website/public/docs/roadmap.en.md:1-23]() [website/public/docs/roadmap.zh.md:1-23]() [website/src/pages/releaseNotesData.ts:1-34]() [website/src/pages/ReleaseNotes.tsx:16-68]() [src/qwenpaw/__version__.py:1-3]()

---

## Technical Comparison: QwenPaw vs OpenClaw

The comparison document describes QwenPaw as a Python project using AgentScope and AgentScope-Runtime. It contrasts memory models and installation methods; its QwenPaw memory summary mentions ReMe-backed workspace memory, layered context, dynamic compaction, retrieval, and per-role memory isolation. [website/public/docs/comparison.en.md:1-9]()

| Category | Dimension | QwenPaw |
| --- | --- | --- |
| **Tech stack** | Primary language | Python. [website/public/docs/comparison.en.md:3-5]() |
| **Tech stack** | Agent framework | AgentScope and AgentScope-Runtime. [website/public/docs/comparison.en.md:5-6]() |
| **Memory system** | Storage and retrieval | ReMe-powered long-term workspace memory; layered context and persisted history, rolling summaries, and tool outputs; dynamic compaction; hybrid vector and full-text retrieval; structured summaries and long-term memory files; per-role memory isolation in multi-agent setups. [website/public/docs/comparison.en.md:6-7]() |
| **User experience** | Installation | Zip or executable installers, one-line script installation, `pip install qwenpaw`, Docker, and one-click cloud deployment. [website/public/docs/comparison.en.md:7-8]() |
| **User experience** | Supported platforms | macOS, Linux, and Windows, including PowerShell/CMD. [website/public/docs/comparison.en.md:8-9]() |

The comparison page is a published feature comparison, not a runtime configuration source. Its claims summarize documented differences between QwenPaw and OpenClaw; implementation details for QwenPaw subsystems belong to their respective technical documentation. [website/public/docs/comparison.en.md:1-9]() [website/public/docs/comparison.zh.md:1-11]()

Sources: [website/public/docs/comparison.en.md:1-9]() [website/public/docs/comparison.zh.md:1-11]()

---

## References

| Subject | Source |
| --- | --- |
| Package version | [src/qwenpaw/__version__.py:1-3]() |
| README release summaries | [README.md:61-66]() [README_zh.md:63-73]() |
| Website release metadata and latest indexed version | [website/src/pages/releaseNotesData.ts:1-34]() |
| Release-note loading and UI behavior | [website/src/pages/ReleaseNotes.tsx:16-119]() |
| English and Chinese roadmap | [website/public/docs/roadmap.en.md:1-23]() [website/public/docs/roadmap.zh.md:1-23]() |
| QwenPaw–OpenClaw feature comparison | [website/public/docs/comparison.en.md:1-9]() [website/public/docs/comparison.zh.md:1-11]() |
| Unified Release Workflow | [RELEASING.md:1-47](), [RELEASING_zh.md:1-40](), [.github/workflows/desktop-release.yml:1-13](), [tests/unit/tauri/test_desktop_workflows.py:58-65]() |
| Desktop Release Promotion | [.github/workflows/desktop-promote.yml:1-173](), [RELEASING.md:44-45](), [tests/unit/tauri/test_desktop_workflows.py:71-172]() |

Sources: [src/qwenpaw/__version__.py:1-3]() [README.md:61-66]() [README_zh.md:63-73]() [website/src/pages/releaseNotesData.ts:1-34]() [website/src/pages/ReleaseNotes.tsx:16-119]() [website/public/docs/roadmap.en.md:1-23]() [website/public/docs/roadmap.zh.md:1-23]() [website/public/docs/comparison.en.md:1-9]() [website/public/docs/comparison.zh.md:1-11]() [RELEASING.md:1-47]() [RELEASING_zh.md:1-40]() [.github/workflows/desktop-release.yml:1-13]() [tests/unit/tauri/test_desktop_workflows.py:58-65]() [.github/workflows/desktop-promote.yml:1-173]() [RELEASING.md:44-45]() [tests/unit/tauri/test_desktop_workflows.py:71-172]()

---

# Page: Core Agent Architecture

# Core Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/agents/context/decision_compaction.py](src/qwenpaw/agents/context/decision_compaction.py)
- [src/qwenpaw/agents/context/overflow_recovery.py](src/qwenpaw/agents/context/overflow_recovery.py)
- [src/qwenpaw/agents/model_factory.py](src/qwenpaw/agents/model_factory.py)
- [src/qwenpaw/agents/react_agent.py](src/qwenpaw/agents/react_agent.py)
- [src/qwenpaw/agents/utils/message_request_normalizer.py](src/qwenpaw/agents/utils/message_request_normalizer.py)
- [src/qwenpaw/exceptions.py](src/qwenpaw/exceptions.py)
- [src/qwenpaw/providers/capping_formatter.py](src/qwenpaw/providers/capping_formatter.py)
- [src/qwenpaw/providers/error_utils.py](src/qwenpaw/providers/error_utils.py)
- [src/qwenpaw/providers/model_capability_cache.py](src/qwenpaw/providers/model_capability_cache.py)
- [src/qwenpaw/providers/model_error_policy.py](src/qwenpaw/providers/model_error_policy.py)
- [src/qwenpaw/providers/model_resolution.py](src/qwenpaw/providers/model_resolution.py)
- [src/qwenpaw/utils/image_resize.py](src/qwenpaw/utils/image_resize.py)
- [tests/unit/agents/context/test_decision_compaction.py](tests/unit/agents/context/test_decision_compaction.py)
- [tests/unit/agents/test_context_overflow_recovery.py](tests/unit/agents/test_context_overflow_recovery.py)
- [tests/unit/agents/test_create_model_and_formatter_override.py](tests/unit/agents/test_create_model_and_formatter_override.py)
- [tests/unit/agents/test_cross_provider_normalization.py](tests/unit/agents/test_cross_provider_normalization.py)
- [tests/unit/agents/test_message_request_normalizer.py](tests/unit/agents/test_message_request_normalizer.py)
- [tests/unit/agents/test_model_factory_message_normalization.py](tests/unit/agents/test_model_factory_message_normalization.py)
- [tests/unit/agents/test_model_factory_video_capping.py](tests/unit/agents/test_model_factory_video_capping.py)
- [tests/unit/agents/test_react_agent_audio_fallback.py](tests/unit/agents/test_react_agent_audio_fallback.py)
- [tests/unit/agents/test_react_agent_media_strip.py](tests/unit/agents/test_react_agent_media_strip.py)
- [tests/unit/providers/test_capping_formatter.py](tests/unit/providers/test_capping_formatter.py)
- [tests/unit/providers/test_model_error_policy.py](tests/unit/providers/test_model_error_policy.py)
- [tests/unit/providers/test_model_metadata.py](tests/unit/providers/test_model_metadata.py)

</details>



## Purpose and Scope

This page summarizes how QwenPaw assembles `QwenPawAgent`, separates agent construction from runtime execution, and connects configuration, prompts, tools, model requests, and context management [src/qwenpaw/agents/react_agent.py:2-9](). It serves as a high-level architectural overview; fine-grained implementation details are delegated to dedicated child pages [src/qwenpaw/agents/react_agent.py:2-9]().

Sources: [src/qwenpaw/agents/react_agent.py:2-9]()

---

## The QwenPawAgent Loop

`QwenPawAgent` is built on AgentScope’s ReAct pattern and receives its core dependencies—including models, prompts, toolkits, and middlewares—via constructor parameters rather than building them internally [src/qwenpaw/agents/react_agent.py:4-10](). Request execution brings together workspace-provided tools, runtime prompts, and model instances created through `model_factory.py` [src/qwenpaw/agents/model_factory.py:1-9](). Request-time message normalization prepares isolated copies for upstream providers without mutating stored conversation state [src/qwenpaw/agents/utils/message_request_normalizer.py:2-8]().

For details on the `reply()` loop, slash-command dispatch, and tool execution, see [ReAct Agent Loop & Command Handling](#2.2). For model creation and normalization semantics, see [Model Factory & Message Normalization](#4.3).

### Class Hierarchy Snapshot

`QwenPawAgent` inherits from AgentScope's agent infrastructure and incorporates toolkit and state management primitives [src/qwenpaw/agents/react_agent.py:22-32]().

**Diagram: Agent and dependency roles**

```mermaid
classDiagram
    class AgentScopeAgent["AgentScope Agent"]
    class QwenPawAgent["QwenPawAgent"]
    class AgentBuilder["AgentBuilder"]
    class Toolkit["Toolkit"]

    AgentScopeAgent <|-- QwenPawAgent
    AgentBuilder --> QwenPawAgent : "assembles dependencies"
    QwenPawAgent --> Toolkit : "receives toolkit"
```

Sources: [src/qwenpaw/agents/react_agent.py:2-9](), [src/qwenpaw/agents/react_agent.py:22-32]()

### Diagram: Natural Language Request to Runtime Code Entities

This diagram bridges natural language input to concrete Python code entities during agent request handling [src/qwenpaw/agents/model_factory.py:1-9](), [src/qwenpaw/agents/utils/message_request_normalizer.py:2-8]().

```mermaid
flowchart LR
    User["Natural-language request"]
    Builder["AgentBuilder"]
    Prompt["PromptManager"]
    Agent["QwenPawAgent"]
    Factory["create_model_and_formatter"]
    Normalize["normalize_messages_for_model_request"]
    Provider["ChatModelBase"]

    User --> Builder
    Builder --> Prompt
    Builder --> Agent
    Agent --> Factory
    Factory --> Normalize
    Normalize --> Provider
```

Sources: [src/qwenpaw/agents/model_factory.py:1-9](), [src/qwenpaw/agents/utils/message_request_normalizer.py:2-8]()

---

## Configuration Hierarchy

Agent configuration governs runtime assembly, prompt selection, and model assignments. The model factory instantiates chat and decision models based on active profile settings, while supporting runtime overrides [src/qwenpaw/agents/model_factory.py:1-10](). 

For full details on configuration models (`Config`, `AgentProfileConfig`), workspace directory layouts, migration flows, and hot-reload behavior via `AgentConfigWatcher`, see [Agent Configuration & Profiles](#2.1).

Sources: [src/qwenpaw/agents/model_factory.py:1-10]()

---

## Major Runtime Subsystems

### Agent Assembly and Request Lifecycle

Agent construction is handled externally, supplying tools from the per-workspace toolkit, system prompts via `PromptManager`, and models from the provider subsystem [src/qwenpaw/agents/react_agent.py:2-10](). Middleware and hook execution wrap the core reasoning steps. For comprehensive coverage of command handling, prompt construction, and tool-result pruning, see [ReAct Agent Loop & Command Handling](#2.2).

Sources: [src/qwenpaw/agents/react_agent.py:2-10]()

### Memory Management and Context

The agent interacts with history and context through a `ContextManager` abstraction [src/qwenpaw/agents/react_agent.py:34-36](). Implementations such as `ScrollContextManager` handle durable storage synchronization, eviction indexing, and sliding context compaction. 

For details on `MEMORY.md`, embedding integration, context compaction, and the proactive assistant pipeline, see [Memory Management](#2.3).

Sources: [src/qwenpaw/agents/react_agent.py:34-36]()

### Model Adaptation and Recovery

Model calls are wrapped with robust error-handling and recovery mechanisms [src/qwenpaw/agents/react_agent.py:35-36](). Functions like `call_with_overflow_recovery` intercept context length and request body size errors, triggering context compaction or media pruning before retrying model execution [src/qwenpaw/agents/react_agent.py:35-36](). Learned capabilities are tracked via `ModelCapabilityCache` to prevent repeated unsupported modality requests [src/qwenpaw/providers/model_capability_cache.py:42-60]().

Sources: [src/qwenpaw/agents/react_agent.py:35-36](), [src/qwenpaw/providers/model_capability_cache.py:42-60]()

### Diagram: Runtime Subsystems and Code Entities

This diagram links runtime subsystems to their respective code modules and classes.

```mermaid
flowchart LR
    Request["Natural-language request"]
    Agent["QwenPawAgent"]
    Context["ContextManager"]
    ModelFactory["create_model_and_formatter"]
    Normalizer["normalize_messages_for_model_request"]
    Overflow["call_with_overflow_recovery"]
    Cache["ModelCapabilityCache"]

    Request --> Agent
    Agent --> Context
    Agent --> ModelFactory
    ModelFactory --> Normalizer
    Agent --> Overflow
    Overflow --> Cache
```

Sources: [src/qwenpaw/agents/react_agent.py:34-36](), [src/qwenpaw/agents/model_factory.py:1-9](), [src/qwenpaw/providers/model_capability_cache.py:42-60]()

---

## Child Pages & Further Reading

- [Agent Configuration & Profiles](#2.1) — Config/AgentProfileConfig pydantic models, workspace directory layout, multi-agent migration, hot-reload via AgentConfigWatcher.
- [ReAct Agent Loop & Command Handling](#2.2) — reply() loop, slash-command dispatch, media fallback, tool registration, prompt construction, middlewares, tool-result pruning, hooks.
- [Memory Management](#2.3) — MEMORY.md, ReMeLightMemoryManager, context compaction, Dream pipeline, embedding models, Heartbeat.
- [Mission Mode & Loop Engineering](#2.4) — /mission two-phase PRD lifecycle, Worker/Verifier pipeline, gates, doom-loop detection, goal mode, custom loops.
- [Multi-Agent Collaboration & ACP](#2.5) — chat_with_agent/submit_to_agent, ACP delegation to external runners, ephemeral runtime providers, harnesses, TaskTracker.
- [Coding Mode & LSP Integration](#2.6) — Coding Mode mixin, LSP tool, AST search, git router, project TODO, Coding page UI, checkpoints system for conversation snapshots and restore.

Sources: [src/qwenpaw/agents/react_agent.py:2-36]()

---

# Page: Agent Configuration & Profiles

# Agent Configuration & Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/pages/Agent/Config/components/ReactAgentCard.tsx](console/src/pages/Agent/Config/components/ReactAgentCard.tsx)
- [console/src/pages/Agent/Config/components/index.ts](console/src/pages/Agent/Config/components/index.ts)
- [console/src/pages/Agent/Config/components/useEmbeddingVerification.test.tsx](console/src/pages/Agent/Config/components/useEmbeddingVerification.test.tsx)
- [console/src/pages/Agent/Config/components/useEmbeddingVerification.ts](console/src/pages/Agent/Config/components/useEmbeddingVerification.ts)
- [console/src/pages/Agent/Config/index.module.less](console/src/pages/Agent/Config/index.module.less)
- [console/src/pages/Agent/Config/index.tsx](console/src/pages/Agent/Config/index.tsx)
- [console/src/pages/Agent/Config/useAgentConfig.test.tsx](console/src/pages/Agent/Config/useAgentConfig.test.tsx)
- [console/src/pages/Agent/Config/useAgentConfig.tsx](console/src/pages/Agent/Config/useAgentConfig.tsx)
- [console/src/stores/embeddingVerificationStore.ts](console/src/stores/embeddingVerificationStore.ts)
- [src/qwenpaw/app/multi_agent_manager.py](src/qwenpaw/app/multi_agent_manager.py)
- [src/qwenpaw/app/workspace/service_factories.py](src/qwenpaw/app/workspace/service_factories.py)
- [src/qwenpaw/app/workspace/service_manager.py](src/qwenpaw/app/workspace/service_manager.py)
- [src/qwenpaw/app/workspace/workspace.py](src/qwenpaw/app/workspace/workspace.py)
- [src/qwenpaw/config/__init__.py](src/qwenpaw/config/__init__.py)
- [src/qwenpaw/config/utils.py](src/qwenpaw/config/utils.py)
- [tests/unit/app/test_cron_reload.py](tests/unit/app/test_cron_reload.py)
- [tests/unit/app/test_multi_agent_reload_guard.py](tests/unit/app/test_multi_agent_reload_guard.py)
- [tests/unit/app/workspace/test_service_manager.py](tests/unit/app/workspace/test_service_manager.py)
- [tests/unit/harnesses/test_workspace_routing.py](tests/unit/harnesses/test_workspace_routing.py)
- [website/public/docs/config.en.md](website/public/docs/config.en.md)
- [website/public/docs/config.zh.md](website/public/docs/config.zh.md)
- [website/public/docs/memory-evolving-and-proactive.en.md](website/public/docs/memory-evolving-and-proactive.en.md)
- [website/public/docs/memory-evolving-and-proactive.zh.md](website/public/docs/memory-evolving-and-proactive.zh.md)
- [website/public/docs/memory.en.md](website/public/docs/memory.en.md)
- [website/public/docs/memory.zh.md](website/public/docs/memory.zh.md)

</details>



## Purpose and Scope

This page details the configuration hierarchy, Pydantic configuration models (`AgentProfileConfig`, `AgentsRunningConfig`), workspace directory layout, environment variables, multi-agent management, and runtime hot-reload mechanisms implemented by `AgentConfigWatcher` and `MultiAgentManager`.

Sources: [src/qwenpaw/config/config.py:25-32](), [src/qwenpaw/app/workspace/workspace.py:155-177](), [src/qwenpaw/app/multi_agent_manager.py:43-95]()

---

## Configuration Hierarchy & Pydantic Models

QwenPaw implements a two-tier configuration model supporting multi-agent architectures:
1. **Global Configuration** (`config.json`): Managed at the root working directory (`$QWENPAW_WORKING_DIR`), storing model providers, global settings, and agent reference registries [website/public/docs/config.en.md:9-12]().
2. **Agent Configuration** (`agent.json`): Stored independently inside each agent's workspace directory (`workspaces/{agent_id}/agent.json`), governing channels, heartbeat schedules, tools, skills, and runtime parameters [website/public/docs/config.en.md:9-12]().

Key Pydantic models validate and structure these settings:
- `AgentProfileConfig`: Defines agent identity (`id`, `name`), display properties (`avatar`, `color`), workspace path, and nested slot definitions [src/qwenpaw/config/config.py:25-32]().
- `AgentsRunningConfig`: Captures detailed runtime parameters including iteration limits, shell execution timeouts, LLM retry policies, rate limiters, history lengths, context/memory backends, and tool execution approval levels [console/src/pages/Agent/Config/useAgentConfig.tsx:56-95]().
- `ModelSlotConfig` and `ActiveModelsInfo`: Govern LLM provider slot bindings and active routing [src/qwenpaw/config/config.py:205-218]().

### Diagram: Natural Language to Code Entities: Configuration & Profile Models

```mermaid
flowchart TD
    sub5["Global Config File"] --> configJson["config.json"]
    sub6["Agent Workspace Profile"] --> agentJson["agent.json"]
    configJson --> loadConfig["load_config() in src/qwenpaw/config/utils.py"]
    agentJson --> loadAgentConfig["load_agent_config() in src/qwenpaw/config/config.py"]
    loadAgentConfig --> agentProfileConfig["AgentProfileConfig Pydantic Model"]
    loadConfig --> agentsRunningConfig["AgentsRunningConfig Pydantic Model"]
    agentProfileConfig --> workspace["Workspace in src/qwenpaw/app/workspace/workspace.py"]
```

Sources: [src/qwenpaw/config/config.py:25-32](), [src/qwenpaw/config/utils.py:33-40](), [website/public/docs/config.en.md:9-12](), [src/qwenpaw/app/workspace/workspace.py:155-177]()

---

## Workspace Directory Layout & Environment Variables

The default working directory is `~/.qwenpaw`, configurable via environment variables [website/public/docs/config.en.md:18-22](). 

### Directory Structure Layout

```text
$QWENPAW_WORKING_DIR/                      # Default ~/.qwenpaw
├── config.json                          # Global configuration
├── workspaces/
│   ├── default/                         # Default agent workspace
│   │   ├── agent.json                   # Agent configuration
│   │   ├── chats.json                   # Conversation history store
│   │   ├── jobs.json                    # Cron jobs definition
│   │   ├── token_usage.json             # Token consumption metrics
│   │   ├── AGENTS.md, SOUL.md           # Persona and system prompt files
│   │   ├── MEMORY.md                    # Long-term core memory
│   │   ├── credentials.yaml             # Encrypted workspace credential store
│   │   ├── skills/                      # Workspace-local skill packages
│   │   └── memory/                      # Daily memory notes and markdown index
│   └── abc123/                          # Isolated secondary agent workspaces
└── skill_pool/                          # Shared global skill repository

$QWENPAW_SECRET_DIR/                       # Default ~/.qwenpaw.secret
├── providers.json                       # Model provider registry & API keys
└── envs.json                            # Encrypted runtime environment variables
```[website/public/docs/config.en.md:21-54]()

### Key Environment Variables

| Variable Name | Default Value | Description |
|---|---|---|
| `QWENPAW_WORKING_DIR` | `~/.qwenpaw` | Root path for workspaces and global configs [website/public/docs/config.en.md:68]() |
| `QWENPAW_SECRET_DIR` | `~/.qwenpaw.secret` | Sensitive data directory for `providers.json` and `envs.json` [website/public/docs/config.en.md:69]() |
| `QWENPAW_KEYRING_ACCOUNT` | `master_key` | Keyring master account identifier (auto-derived for development checkouts) [website/public/docs/config.en.md:70]() |
| `QWENPAW_LLM_STREAM_FIRST_CONTENT_TIMEOUT` | `30` | Max seconds establishing upstream stream connection and first content chunk [website/public/docs/config.en.md:97]() |

Sources: [website/public/docs/config.en.md:18-104]()

---

## Multi-Agent Management & Lifecycle

`MultiAgentManager` coordinates multiple `Workspace` instances, providing thread-safe lazy loading, parallel startup concurrency, and hot reloading [src/qwenpaw/app/multi_agent_manager.py:43-53]().

To prevent race conditions where a slow asynchronous reload overwrites a newer configuration write, `MultiAgentManager` uses a configuration generation counter via `note_agent_config_changed` [src/qwenpaw/app/multi_agent_manager.py:81-95](). When a workspace reload candidate finishes initialization, it checks whether the generation changed mid-build; if so, the candidate is discarded, preserving the latest configuration update [tests/unit/app/test_multi_agent_reload_guard.py:73-101]().

### Diagram: Multi-Agent Lifecycle & Reload Guard Flow

```mermaid
sequenceDiagram
    participant API as "API / Disk Writer"
    participant MAM as "MultiAgentManager"
    participant Candidate as "Workspace Candidate"
    participant Guard as "Config Generation Guard"

    API->>MAM: "note_agent_config_changed(agent_id)"
    MAM->>Candidate: "Start background workspace build"
    Note over Candidate: "Building services & plugins"
    API->>MAM: "New configuration mutation saved"
    MAM->>Guard: "Check config generation counter"
    Guard--5>MAM: "Generation mismatch detected"
    MAM->>Candidate: "Abort stale reload candidate & stop()"
```

Sources: [src/qwenpaw/app/multi_agent_manager.py:81-95](), [src/qwenpaw/app/multi_agent_manager.py:133-168](), [tests/unit/app/test_multi_agent_reload_guard.py:73-101]()

---

## Configuration Hot-Reload via `AgentConfigWatcher` & Service Reuse

When agent configuration files change on disk, `AgentConfigWatcher` detects modifications and triggers reload routines [src/qwenpaw/app/workspace/service_factories.py:41](). 

During workspace replacement, `_memory_manager_reuse_compatible` inspects whether cached runtime services (such as memory backends or history stores) can be safely preserved. It evaluates the `MemoryBackendContext` (comprising agent ID, working directory, backend configurations, language settings, and token estimation divisors) [src/qwenpaw/app/workspace/workspace.py:91-139](). If any parameter changes—such as a remote endpoint URL or security token—the old service client is torn down and a fresh instance is constructed without disrupting sibling agent workspaces [src/qwenpaw/app/workspace/workspace.py:121-139]().

### Diagram: Natural Language to Code Entities: Workspace Reload & Service Reuse

```mermaid
flowchart LR
    FileWatch["Agent Config File Change"] --> AgentConfigWatcher["AgentConfigWatcher"]
    AgentConfigWatcher --> noteConfigChanged["MultiAgentManager.note_agent_config_changed()"]
    noteConfigChanged --> prepareReload["MultiAgentManager._prepare_reload_candidate()"]
    prepareReload --> workspaceStart["Workspace.start()"]
    workspaceStart --> serviceManager["ServiceManager in src/qwenpaw/app/workspace/service_manager.py"]
    serviceManager --> reuseCheck["_memory_manager_reuse_compatible()"]
    reuseCheck --> backendContext["MemoryBackendContext"]
```

Sources: [src/qwenpaw/app/workspace/workspace.py:41](), [src/qwenpaw/app/workspace/workspace.py:91-139](), [src/qwenpaw/app/multi_agent_manager.py:81-95](), [src/qwenpaw/app/multi_agent_manager.py:133-168]()

---

## Sources

- Profile model definitions and configuration helpers: [src/qwenpaw/config/config.py:25-32]()
- Global and agent configuration structure: [website/public/docs/config.en.md:9-54]()
- Workspace initialization and paths: [src/qwenpaw/app/workspace/workspace.py:155-177]()
- Multi-agent manager lifecycle and generation guard: [src/qwenpaw/app/multi_agent_manager.py:43-95]()
- Service reuse compatibility and context checking: [src/qwenpaw/app/workspace/workspace.py:91-139]()
- Reload guard unit test verification: [tests/unit/app/test_multi_agent_reload_guard.py:73-101]()

---

# Page: ReAct Agent Loop & Command Handling

# ReAct Agent Loop & Command Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/_compat/message.py](src/qwenpaw/_compat/message.py)
- [src/qwenpaw/agents/command_handler.py](src/qwenpaw/agents/command_handler.py)
- [src/qwenpaw/agents/context/__init__.py](src/qwenpaw/agents/context/__init__.py)
- [src/qwenpaw/agents/context/decision_compaction.py](src/qwenpaw/agents/context/decision_compaction.py)
- [src/qwenpaw/agents/context/overflow_recovery.py](src/qwenpaw/agents/context/overflow_recovery.py)
- [src/qwenpaw/agents/context/scroll/history.py](src/qwenpaw/agents/context/scroll/history.py)
- [src/qwenpaw/agents/context/scroll/manager.py](src/qwenpaw/agents/context/scroll/manager.py)
- [src/qwenpaw/agents/context/scroll/recall_tool.py](src/qwenpaw/agents/context/scroll/recall_tool.py)
- [src/qwenpaw/agents/context/scroll/repl.py](src/qwenpaw/agents/context/scroll/repl.py)
- [src/qwenpaw/agents/context/scroll/sync.py](src/qwenpaw/agents/context/scroll/sync.py)
- [src/qwenpaw/agents/model_factory.py](src/qwenpaw/agents/model_factory.py)
- [src/qwenpaw/agents/react_agent.py](src/qwenpaw/agents/react_agent.py)
- [src/qwenpaw/agents/utils/message_processing.py](src/qwenpaw/agents/utils/message_processing.py)
- [src/qwenpaw/agents/utils/message_request_normalizer.py](src/qwenpaw/agents/utils/message_request_normalizer.py)
- [src/qwenpaw/agents/utils/tool_message_utils.py](src/qwenpaw/agents/utils/tool_message_utils.py)
- [src/qwenpaw/exceptions.py](src/qwenpaw/exceptions.py)
- [src/qwenpaw/providers/capping_formatter.py](src/qwenpaw/providers/capping_formatter.py)
- [src/qwenpaw/providers/error_utils.py](src/qwenpaw/providers/error_utils.py)
- [src/qwenpaw/providers/model_capability_cache.py](src/qwenpaw/providers/model_capability_cache.py)
- [src/qwenpaw/providers/model_error_policy.py](src/qwenpaw/providers/model_error_policy.py)
- [src/qwenpaw/providers/model_resolution.py](src/qwenpaw/providers/model_resolution.py)
- [src/qwenpaw/runtime/builder.py](src/qwenpaw/runtime/builder.py)
- [src/qwenpaw/runtime/message_convert.py](src/qwenpaw/runtime/message_convert.py)
- [src/qwenpaw/runtime/prompt_contributors.py](src/qwenpaw/runtime/prompt_contributors.py)
- [src/qwenpaw/sandbox/_cleanup_logging.py](src/qwenpaw/sandbox/_cleanup_logging.py)
- [src/qwenpaw/utils/image_resize.py](src/qwenpaw/utils/image_resize.py)
- [src/qwenpaw/utils/media_paths.py](src/qwenpaw/utils/media_paths.py)
- [tests/unit/_compat/test_message.py](tests/unit/_compat/test_message.py)
- [tests/unit/agents/context/test_decision_compaction.py](tests/unit/agents/context/test_decision_compaction.py)
- [tests/unit/agents/context/test_history_store.py](tests/unit/agents/context/test_history_store.py)
- [tests/unit/agents/context/test_scroll_first_run.py](tests/unit/agents/context/test_scroll_first_run.py)
- [tests/unit/agents/context/test_scroll_manager.py](tests/unit/agents/context/test_scroll_manager.py)
- [tests/unit/agents/test_command_handler.py](tests/unit/agents/test_command_handler.py)
- [tests/unit/agents/test_context_overflow_recovery.py](tests/unit/agents/test_context_overflow_recovery.py)
- [tests/unit/agents/test_create_model_and_formatter_override.py](tests/unit/agents/test_create_model_and_formatter_override.py)
- [tests/unit/agents/test_cross_provider_normalization.py](tests/unit/agents/test_cross_provider_normalization.py)
- [tests/unit/agents/test_message_request_normalizer.py](tests/unit/agents/test_message_request_normalizer.py)
- [tests/unit/agents/test_model_factory_message_normalization.py](tests/unit/agents/test_model_factory_message_normalization.py)
- [tests/unit/agents/test_model_factory_video_capping.py](tests/unit/agents/test_model_factory_video_capping.py)
- [tests/unit/agents/test_react_agent_audio_fallback.py](tests/unit/agents/test_react_agent_audio_fallback.py)
- [tests/unit/agents/test_react_agent_media_strip.py](tests/unit/agents/test_react_agent_media_strip.py)
- [tests/unit/agents/utils/test_message_processing.py](tests/unit/agents/utils/test_message_processing.py)
- [tests/unit/agents/utils/test_tool_message_utils.py](tests/unit/agents/utils/test_tool_message_utils.py)
- [tests/unit/providers/test_capping_formatter.py](tests/unit/providers/test_capping_formatter.py)
- [tests/unit/providers/test_model_error_policy.py](tests/unit/providers/test_model_error_policy.py)
- [tests/unit/providers/test_model_metadata.py](tests/unit/providers/test_model_metadata.py)
- [tests/unit/runtime/test_builder_scroll_migration.py](tests/unit/runtime/test_builder_scroll_migration.py)
- [tests/unit/runtime/test_message_convert.py](tests/unit/runtime/test_message_convert.py)
- [tests/unit/runtime/test_prompt_contributors.py](tests/unit/runtime/test_prompt_contributors.py)
- [website/public/docs/context.en.md](website/public/docs/context.en.md)
- [website/public/docs/context.zh.md](website/public/docs/context.zh.md)

</details>



## Purpose and Scope

This page traces the request path from runtime execution through slash-command dispatch, agent construction, the ReAct `reply()` loop, provider request normalization, media fallbacks, prompt construction, tool registration via `AgentBuilder`, and middleware/hook integration. 

Sources: [src/qwenpaw/agents/react_agent.py:2-9](), [src/qwenpaw/runtime/builder.py:102-138]()

## 1. Agent Architecture and Construction Boundary

The `QwenPawAgent` class is built upon AgentScope's `ReActAgent`, integrating tools, skills, and memory management [src/qwenpaw/agents/react_agent.py:2-9](). Agent construction is fully delegated to `AgentBuilder`, which accepts dependencies—such as models, prompts, toolkits, and middlewares—as constructor parameters rather than assembling them internally [src/qwenpaw/agents/react_agent.py:7-9](), [src/qwenpaw/runtime/builder.py:102-113]().

The agent constructor binds event handlers, message normalizers, and overflow recovery wrappers like `call_with_overflow_recovery()` [src/qwenpaw/agents/react_agent.py:34-36]().

### Diagram: Natural-Language Responsibilities Mapped to Code Entities (Agent Construction)

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    UserIntent["User Intent & Session State"]
    PersonaAndPrompt["Workspace Persona & Prompts"]
    AvailableTools["Workspace Skills & Tools"]
  end
  subgraph "Code Entity Space"
    AgentBuilder["AgentBuilder.build_toolkit"]
    QwenPawAgent["QwenPawAgent"]
    Toolkit["agentscope.tool.Toolkit"]
    ContextManager["ScrollContextManager"]
  end
  UserIntent --> QwenPawAgent
  PersonaAndPrompt --> AgentBuilder
  AvailableTools --> AgentBuilder
  AgentBuilder --> Toolkit
  Toolkit --> QwenPawAgent
  ContextManager --> QwenPawAgent
```

Sources: [src/qwenpaw/agents/react_agent.py:2-9](), [src/qwenpaw/runtime/builder.py:116-188]()

## 2. Request Lifecycle, Slash-Command Dispatch, and Hooks

The `Runtime` orchestrator manages per-workspace requests [src/qwenpaw/runtime/runtime.py:36-57](). Its `run()` method processes requests through defined hook phases, slash-command dispatch, agent building, and execution [src/qwenpaw/runtime/runtime.py:77-163]().

1. **`Phase.PRE_DISPATCH`**: Executes early hooks. A `SHORT_CIRCUIT` result converts to envelope events, while `SKIP_AGENT` flags the request to bypass agent execution [src/qwenpaw/runtime/runtime.py:77-85]().
2. **Slash Command Dispatch**: Inspects the last user text via `_get_last_user_text()` and dispatches through `workspace.plugins.slash_command_registry`. If a command returns a message, it is emitted via the envelope and agent execution is skipped [src/qwenpaw/runtime/runtime.py:87-95]().
3. **`Phase.POST_DISPATCH` & `Phase.PRE_AGENT_BUILD`**: Evaluates further lifecycle gates before creating an `AgentBuilder` instance to instantiate `ctx.agent` [src/qwenpaw/runtime/runtime.py:96-127]().
4. **Execution & Response**: Runs `Phase.PRE_EXECUTE`, streams events from `AgentExecutor.run()`, and finalizes with `Phase.POST_RESPONSE` [src/qwenpaw/runtime/runtime.py:128-178]().

### Diagram: Natural-Language Request Flow Mapped to Runtime Entities

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    UserQuery["User Input / Chat Query"]
    SlashCmd["Slash Command (/compact, /reme)"]
  end
  subgraph "Code Entity Space"
    RuntimeRun["Runtime.run"]
    Registry["slash_command_registry.dispatch"]
    AgentBuilder["AgentBuilder"]
    AgentExecutor["AgentExecutor.run"]
  end
  UserQuery --> RuntimeRun
  RuntimeRun --> Registry
  Registry -->| "Matches Command" | SlashCmd
  Registry -->| "No Match" | AgentBuilder
  AgentBuilder --> AgentExecutor
```

Sources: [src/qwenpaw/runtime/runtime.py:36-163]()

## 3. Conversation Command Recognition and Handling

`ConversationCommandHandlerMixin` and `CommandHandler` manage conversation system commands like `/compact`, `/new`, `/clear`, `/reme`, and others [src/qwenpaw/agents/command_handler.py:114-162]().

`is_conversation_command()` checks if a query starts with `/`, extracts the command name, and verifies it against `SYSTEM_COMMANDS` [src/qwenpaw/agents/command_handler.py:139-159](). Notably, `/plan <description>` with arguments bypasses command handling to activate planning mode, whereas bare `/plan` serves as a status command [src/qwenpaw/agents/command_handler.py:142-159]().

| Command | Behavior / Scope | Cited Source |
|---|---|---|
| `/clear` | Clears conversation context without writing history to long-term memory. | [src/qwenpaw/agents/command_handler.py:62-68]() |
| `/compact` | Compacts context manually, bypassing automatic trigger ratios. | [src/qwenpaw/agents/command_handler.py:69-72]() |
| `/reme` | Executes and inspects ReMe memory vault actions (`status`, `search`, etc.). | [src/qwenpaw/agents/command_handler.py:67-94]() |
| `/plan` | Status check when bare; activates plan mode when provided with arguments. | [src/qwenpaw/agents/command_handler.py:139-159]() |

Sources: [src/qwenpaw/agents/command_handler.py:62-159]()

## 4. `reply()` Loop and Available Runtime Components

The agent loop executes model reasoning and tool invocation cycles. Within `QwenPawAgent`, conversation state is managed via `ScrollContextManager`, which writes turns through to `history.db` and maintains an `EvictionIndex` [website/public/docs/context.en.md:5-19](). When token thresholds are exceeded, `ScrollContextManager.compress()` preserves the active turn and recent tail while evicting and summarizing older turns [website/public/docs/context.en.md:33-47]().

Overflow recovery wrappers (`call_with_overflow_recovery`) intercept token limit exceptions during model calls, marking historical media or executing fallback strategies to allow sessions to heal [src/qwenpaw/agents/react_agent.py:34-36](), [src/qwenpaw/agents/utils/message_request_normalizer.py:118-133]().

Sources: [src/qwenpaw/agents/react_agent.py:34-36](), [website/public/docs/context.en.md:5-47]()

## 5. Request Normalization and Media Fallback

To prevent mutation of durable stored history while adapting payloads for different model providers, QwenPaw uses `normalize_messages_for_model_request()` [src/qwenpaw/agents/utils/message_request_normalizer.py:1-8]().

- **Media Block Filtering**: Identifies media block types (`image`, `audio`, `video`, `file`) across top-level message content and nested structures like `tool_result.output` [src/qwenpaw/agents/utils/message_request_normalizer.py:26-80]().
- **Overflow Omission**: `mark_media_omitted_after_overflow()` flags historical media in metadata when request bodies exceed provider limits, allowing subsequent request copies to substitute placeholders (`_omit_rejected_media`) without altering `history.db` [src/qwenpaw/agents/utils/message_request_normalizer.py:118-168]().
- **Media Rejection Signals**: `QwenPawAgent` evaluates model error strings against classifiers like `_GLOBAL_MEDIA_CAPABILITY_PATTERNS`, `_EXPLICIT_UNSUPPORTED_MEDIA_PATTERNS`, and `_MEDIA_PAYLOAD_REJECTION_SIGNALS` to trigger appropriate retries or capability caching [src/qwenpaw/agents/react_agent.py:84-203]().

Sources: [src/qwenpaw/agents/react_agent.py:84-203](), [src/qwenpaw/agents/utils/message_request_normalizer.py:1-168]()

## 6. Model Factory and Provider Request Preparation

`model_factory.py` provides `create_model_and_formatter` to construct chat models, decision models, and formatters (e.g., `OpenAIChatFormatter`, `DashScopeChatFormatter`, `AnthropicChatFormatter`) [src/qwenpaw/agents/model_factory.py:1-43]().

The factory integrates `RetryChatModel`, rate-limiting configurations, and `TokenRecordingModelWrapper` [src/qwenpaw/agents/model_factory.py:70-75](). During request formatting, provider-specific fields (such as Gemini's `extra_content` or AgentScope's `raw_input`) are cleaned or preserved based on the target model family [src/qwenpaw/agents/utils/message_request_normalizer.py:171-190]().

Sources: [src/qwenpaw/agents/model_factory.py:1-75](), [src/qwenpaw/agents/utils/message_request_normalizer.py:171-190]()

## 7. Tool Registration, Prompt Construction, Middlewares, and Hooks

`AgentBuilder.build_toolkit()` composes the toolkit for each agent invocation by querying the per-workspace `QwenPawLocalWorkspace.list_tools()` and appending extra or memory tools [src/qwenpaw/runtime/builder.py:102-174]().

- **Tool-Result Pruning**: `ToolResultPruningMiddleware` truncates oversized tool outputs to conserve the context window [src/qwenpaw/agents/middlewares.py:13-40]().
- **Memory Middleware**: `MemoryMiddleware` injects memory guidance into system prompts (`on_system_prompt`) and executes auto-memory searches during model calls (`on_model_call`), injecting retrieval results as separate user turns [src/qwenpaw/agents/middlewares.py:114-194]().
- **Governance**: Policy-guarded tools wrap functions with resource governors and request context check gates [src/qwenpaw/runtime/builder.py:163-174]().

Sources: [src/qwenpaw/runtime/builder.py:102-188](), [src/qwenpaw/agents/middlewares.py:13-194]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/memory/adbpg/tests/test_manager.py](plugins/memory/adbpg/tests/test_manager.py)
- [plugins/memory/powercontext/backend/manager.py](plugins/memory/powercontext/backend/manager.py)
- [plugins/memory/powercontext/tests/test_manager.py](plugins/memory/powercontext/tests/test_manager.py)
- [src/qwenpaw/agents/memory/base_memory_manager.py](src/qwenpaw/agents/memory/base_memory_manager.py)
- [src/qwenpaw/agents/memory/reme_config.py](src/qwenpaw/agents/memory/reme_config.py)
- [src/qwenpaw/agents/memory/reme_light_memory_manager.py](src/qwenpaw/agents/memory/reme_light_memory_manager.py)
- [src/qwenpaw/agents/middlewares.py](src/qwenpaw/agents/middlewares.py)
- [src/qwenpaw/constant.py](src/qwenpaw/constant.py)
- [tests/unit/agents/memory/test_auto_memory_recall_payload.py](tests/unit/agents/memory/test_auto_memory_recall_payload.py)
- [tests/unit/agents/memory/test_base_memory_manager.py](tests/unit/agents/memory/test_base_memory_manager.py)
- [tests/unit/agents/test_memory_middleware.py](tests/unit/agents/test_memory_middleware.py)
- [tests/unit/agents/test_react_agent_compression.py](tests/unit/agents/test_react_agent_compression.py)
- [website/public/docs/config.en.md](website/public/docs/config.en.md)
- [website/public/docs/config.zh.md](website/public/docs/config.zh.md)
- [website/public/docs/memory-evolving-and-proactive.en.md](website/public/docs/memory-evolving-and-proactive.en.md)
- [website/public/docs/memory-evolving-and-proactive.zh.md](website/public/docs/memory-evolving-and-proactive.zh.md)
- [website/public/docs/memory.en.md](website/public/docs/memory.en.md)
- [website/public/docs/memory.zh.md](website/public/docs/memory.zh.md)

</details>



## Purpose and Scope

QwenPaw’s memory spans workspace files, a ReMe-backed personal knowledge base, and runtime mechanisms for recalling information and managing conversation context. This page summarizes how those parts fit together. For implementation details and deeper technical mechanics, see [Scroll Context & Recall](#2.3.1) and [Proactive Interaction](#2.3.2). [website/public/docs/memory.en.md:1-12]()

Sources: [website/public/docs/memory.en.md:1-12]()

---

## Architecture Overview

### Memory System Data Flow

`MEMORY.md` is a workspace file for stable core memory. The default `remelight` backend uses ReMe to organize memory as Markdown and retrieve relevant material. Auto-Dream consolidates daily memories into durable knowledge; `/proactive` is a separate path based on recent sessions and optional screen context. [website/public/docs/memory.en.md:1-12]()[website/public/docs/memory.en.md:118-126]()[website/public/docs/memory-evolving-and-proactive.en.md:5-16]()

**Diagram: Memory concepts mapped to implementation entities**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_LongTerm["Maintain durable memory"]
        NL_Recall["Recall for a user turn"]
        NL_Compact["Manage conversation context"]
        NL_Dream["Consolidate daily memory"]
        NL_Proactive["Proactive interaction"]
    end

    subgraph "Code_Entity_Space"
        MEMORY_MD["MEMORY.md"]
        Manager["ReMeLightMemoryManager"]
        Middleware["MemoryMiddleware"]
        CompactConfig["QWENPAW_MEMORY_COMPACT_THRESHOLD"]
        DreamAction["auto_dream"]
        ProactiveCommand["/proactive"]
    end

    subgraph "Workspace_Artifacts"
        Daily["memory/"]
        Digest["digest/"]
    end

    NL_LongTerm --> MEMORY_MD
    NL_LongTerm --> Manager
    NL_Recall --> Middleware
    Middleware --> Manager
    NL_Compact --> CompactConfig
    NL_Dream --> DreamAction
    DreamAction --> Daily
    DreamAction --> Digest
    NL_Proactive --> ProactiveCommand
```

Sources: [website/public/docs/memory.en.md:1-12]()[website/public/docs/memory.en.md:118-126]()[src/qwenpaw/agents/memory/reme_light_memory_manager.py:86-98]()[src/qwenpaw/agents/middlewares.py:95-105]()[website/public/docs/config.zh.md:77-89]()[website/public/docs/memory-evolving-and-proactive.en.md:5-16]()

---

## ReMeLightMemoryManager

`ReMeLightMemoryManager` is the ReMe-backed memory manager [src/qwenpaw/agents/memory/reme_light_memory_manager.py:1-7](). Its public name is retained for compatibility with existing agent configurations, while its implementation delegates to ReMe’s application/job framework [src/qwenpaw/agents/memory/reme_light_memory_manager.py:86-89](). The project pins `reme-ai` to version `0.4.2.0` [src/qwenpaw/agents/memory/reme_light_memory_manager.py:128]().

`BaseMemoryManager` defines the backend lifecycle and contributes a `MemoryMiddleware` [src/qwenpaw/agents/memory/base_memory_manager.py:63-76]()[src/qwenpaw/agents/memory/base_memory_manager.py:152-160](). That middleware adds memory guidance to the system prompt and can retrieve memory for model calls [src/qwenpaw/agents/middlewares.py:95-105]()[src/qwenpaw/agents/middlewares.py:110-123]()[src/qwenpaw/agents/middlewares.py:125-175](). For details on memory search, actions, and recall, see [Scroll Context & Recall](#2.3.1).

Sources: [src/qwenpaw/agents/memory/reme_light_memory_manager.py:1-7]()[src/qwenpaw/agents/memory/reme_light_memory_manager.py:86-89]()[src/qwenpaw/agents/memory/reme_light_memory_manager.py:128]()[src/qwenpaw/agents/memory/base_memory_manager.py:63-76]()[src/qwenpaw/agents/memory/base_memory_manager.py:152-160]()[src/qwenpaw/agents/middlewares.py:95-105]()[src/qwenpaw/agents/middlewares.py:110-123]()[src/qwenpaw/agents/middlewares.py:125-175]()

---

## Context Management: The Scroll Strategy

Conversation-context management and long-term memory address different needs: compaction manages conversation context, while memory search retrieves durable knowledge relevant to a user turn [website/public/docs/config.zh.md:77-89](). The configuration documentation lists environment variables for the automatic compaction character threshold, number of recent messages to keep, and trigger ratio [website/public/docs/config.zh.md:77-89]().

The history store, eviction index, memoryspace, recall tool, cross-turn synchronization, and visual compression pipeline are covered in detail in [Scroll Context & Recall](#2.3.1).

Sources: [website/public/docs/config.zh.md:77-89]()

---

## Embedding Models

Embedding configuration is part of the ReMe backend setup [src/qwenpaw/agents/memory/reme_config.py:24-37](). `build_reme_app_config` applies the configured embedding model, including whether embedding changes require a rebuild [src/qwenpaw/agents/memory/reme_config.py:24-37](). ReMe’s configured `search` job uses hybrid vector and BM25 search [src/qwenpaw/agents/memory/reme_config.py:132-170](). For configuration and retrieval details, see [Scroll Context & Recall](#2.3.1).

Sources: [src/qwenpaw/agents/memory/reme_config.py:24-37]()[src/qwenpaw/agents/memory/reme_config.py:132-170]()

---

## The Dream Optimization Pipeline

The memory manager identifies `auto_dream` as a ReMe LLM action [src/qwenpaw/agents/memory/reme_light_memory_manager.py:91-98](). The documented memory-evolution path uses daily memories as input and consolidates durable knowledge in `digest/` [website/public/docs/memory-evolving-and-proactive.en.md:5-16](). Auto-Dream is independent of `/proactive` [website/public/docs/memory-evolving-and-proactive.en.md:5-16]().

For the Dream workflow and its relationship to other memory operations, see [Scroll Context & Recall](#2.3.1). For the separate proactive subsystem, see [Proactive Interaction](#2.3.2) [website/public/docs/memory-evolving-and-proactive.en.md:1-16]().

Sources: [src/qwenpaw/agents/memory/reme_light_memory_manager.py:91-98]()[website/public/docs/memory-evolving-and-proactive.en.md:1-16]()

---

## Heartbeat & Proactive Interaction

### Heartbeat

`HEARTBEAT.md` is a workspace file, and `QWENPAW_HEARTBEAT_FILE` configures its name relative to the agent workspace [website/public/docs/config.en.md:20-35]()[website/public/docs/config.zh.md:72-75]().

Sources: [website/public/docs/config.en.md:20-35]()[website/public/docs/config.zh.md:72-75]()

### Proactive Interaction

`/proactive` is separate from memory evolution: it uses recent chat sessions and optional screen context, and produces a proactive message [website/public/docs/memory-evolving-and-proactive.en.md:5-16](). The documentation states that it does not read `digest/` or `interests.yaml` [website/public/docs/memory-evolving-and-proactive.en.md:5-16](). For trigger polling, candidate generation, `ProactiveAssistant`, and guardrails, see [Proactive Interaction](#2.3.2) [website/public/docs/memory-evolving-and-proactive.en.md:5-16]().

Sources: [website/public/docs/memory-evolving-and-proactive.en.md:5-16]()

---

## Memory System Code Association Diagram

**Diagram: Workspace memory, lifecycle hooks, and context settings**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Memory["Maintain durable knowledge"]
        NL_Recall["Recall relevant memory"]
        NL_Context["Configure context compaction"]
        NL_Dream["Consolidate daily memories"]
        NL_Heartbeat["Configure heartbeat file"]
        NL_Proactive["Enable proactive interaction"]
    end

    subgraph "Code_Entity_Space"
        Manager["ReMeLightMemoryManager"]
        Middleware["MemoryMiddleware"]
        BaseManager["BaseMemoryManager"]
        CompactThreshold["QWENPAW_MEMORY_COMPACT_THRESHOLD"]
        DreamAction["auto_dream"]
        ProactiveCommand["/proactive"]
        HeartbeatEnv["QWENPAW_HEARTBEAT_FILE"]
    end

    subgraph "Workspace_Files"
        MemoryFile["MEMORY.md"]
        DailyDir["memory/"]
        DigestDir["digest/"]
        HeartbeatFile["HEARTBEAT.md"]
    end

    NL_Memory --> MemoryFile
    NL_Memory --> Manager
    NL_Recall --> Middleware
    Middleware --> BaseManager
    BaseManager --> Manager
    NL_Context --> CompactThreshold
    NL_Dream --> DreamAction
    DreamAction --> DailyDir
    DreamAction --> DigestDir
    NL_Heartbeat --> HeartbeatEnv
    HeartbeatEnv --> HeartbeatFile
    NL_Proactive --> ProactiveCommand
```

Sources: [website/public/docs/memory.en.md:1-12]()[website/public/docs/memory.en.md:118-126]()[src/qwenpaw/agents/memory/base_memory_manager.py:63-76]()[src/qwenpaw/agents/memory/base_memory_manager.py:152-160]()[src/qwenpaw/agents/middlewares.py:95-105]()[src/qwenpaw/agents/memory/reme_light_memory_manager.py:91-98]()[website/public/docs/config.zh.md:72-89]()[website/public/docs/memory-evolving-and-proactive.en.md:5-16]()

---

## Related Child Pages

- **[Scroll Context & Recall](#2.3.1)** — History store, eviction index, memoryspace, recall tool, cross-turn synchronization, and visual compression pipeline.
- **[Proactive Interaction](#2.3.2)** — `/proactive` trigger polling, candidate generation, `ProactiveAssistant`, and guardrails [website/public/docs/memory-evolving-and-proactive.en.md:5-16]().

Sources: [website/public/docs/memory-evolving-and-proactive.en.md:5-16]()

---

# Page: Scroll Context & Recall

# Scroll Context & Recall

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/agents/command_handler.py](src/qwenpaw/agents/command_handler.py)
- [src/qwenpaw/agents/context/__init__.py](src/qwenpaw/agents/context/__init__.py)
- [src/qwenpaw/agents/context/scroll/history.py](src/qwenpaw/agents/context/scroll/history.py)
- [src/qwenpaw/agents/context/scroll/manager.py](src/qwenpaw/agents/context/scroll/manager.py)
- [src/qwenpaw/agents/context/scroll/recall_tool.py](src/qwenpaw/agents/context/scroll/recall_tool.py)
- [src/qwenpaw/agents/context/scroll/repl.py](src/qwenpaw/agents/context/scroll/repl.py)
- [src/qwenpaw/agents/context/scroll/sync.py](src/qwenpaw/agents/context/scroll/sync.py)
- [src/qwenpaw/runtime/builder.py](src/qwenpaw/runtime/builder.py)
- [src/qwenpaw/runtime/prompt_contributors.py](src/qwenpaw/runtime/prompt_contributors.py)
- [tests/unit/agents/context/test_history_store.py](tests/unit/agents/context/test_history_store.py)
- [tests/unit/agents/context/test_scroll_first_run.py](tests/unit/agents/context/test_scroll_first_run.py)
- [tests/unit/agents/context/test_scroll_manager.py](tests/unit/agents/context/test_scroll_manager.py)
- [tests/unit/agents/test_command_handler.py](tests/unit/agents/test_command_handler.py)
- [tests/unit/runtime/test_builder_scroll_migration.py](tests/unit/runtime/test_builder_scroll_migration.py)
- [tests/unit/runtime/test_prompt_contributors.py](tests/unit/runtime/test_prompt_contributors.py)
- [website/public/docs/context.en.md](website/public/docs/context.en.md)
- [website/public/docs/context.zh.md](website/public/docs/context.zh.md)

</details>



## Purpose & Scope

Scroll is an injectable context-management strategy that writes live turns to durable conversation history and maintains an eviction index in the active context window. It provides structured and Python-based recall paths into that history. This page covers strategy wiring, durable persistence, eviction bookkeeping, recall tools, cross-turn synchronization, and pressure-driven tool-result folding. `[src/qwenpaw/agents/context/__init__.py:1-11]`, `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`

Sources: `[src/qwenpaw/agents/context/__init__.py:1-11]`, `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`

---

## Natural Language to Code Entity Mapping

Scroll’s conceptual entities map directly to runtime classes and functions: `ScrollContextManager` coordinates durable writes and compression, `HistoryStore` manages the SQLite history store, `EvictionIndex` tracks evicted history ranges, and `recall_history` provides structured querying. `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:45-49]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:1-18]`

**Diagram: Scroll concepts mapped to implementation entities**
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        WorkingContext["Working context"]
        DurableHistory["Durable conversation history"]
        EvictedContext["Evicted context navigation"]
        OnDemandRecall["On-demand recall"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        ScrollContextManager["ScrollContextManager"]
        HistoryStore["HistoryStore"]
        EvictionIndex["EvictionIndex"]
        RecallHistory["recall_history"]
        MemorySpace["MemorySpace"]
    end
    WorkingContext --> ScrollContextManager
    ScrollContextManager --> HistoryStore
    DurableHistory --> HistoryStore
    EvictedContext --> EvictionIndex
    OnDemandRecall --> RecallHistory
    RecallHistory --> MemorySpace
    MemorySpace --> HistoryStore
```
Sources: `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:45-49]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:1-18]`

---

## Scroll Context Strategy Overview

Scroll is opt-in via `build_scroll_components`: it returns `None` when the strategy is not `"scroll"` or no workspace is available, falling back to native context management. When active, it wires a context manager, a Python recall tool (`recall_history_python`), and a structured recall tool (`recall_history`). `[src/qwenpaw/agents/context/__init__.py:1-11]`, `[src/qwenpaw/agents/context/__init__.py:69-77]`, `[src/qwenpaw/agents/context/__init__.py:138-167]`

The write-through strategy persists live turns to durable history immediately. Compression retains the active turn and recent tail, updates a continuation summary, and folds evicted middle turns into an `EvictionIndex`. `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`

**Diagram: Pressure handling and compression pipeline mapped to code entities**
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LiveTurn["Live turn enters context"]
        Persist["Persist turn durably"]
        Pressure["Context window pressure"]
        Compress["Keep recent tail and active turn"]
        IndexEvicted["Index evicted middle turns"]
        Preserve["Keep raw history as source"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        OnSave["ScrollContextManager.on_save"]
        HistoryStore["HistoryStore"]
        CompressMethod["ScrollContextManager.compress"]
        ContinuationSummary["ContinuationSummary"]
        EvictionIndex["EvictionIndex"]
        SeqProvenance["_seq_by_id and durable seq"]
    end
    LiveTurn --> OnSave --> HistoryStore --> Persist
    Pressure --> CompressMethod
    CompressMethod --> ContinuationSummary
    CompressMethod --> EvictionIndex
    CompressMethod --> SeqProvenance
    HistoryStore --> Preserve
    EvictionIndex --> IndexEvicted
```
Sources: `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:39-49]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/manager.py:140-159]`

---

## Strategy Wiring

`build_scroll_components`inspects `agent_config.running.light_context_config`. If configured for scroll, it opens or accepts an existing `HistoryStore`, instantiates `ScrollContextManager`, and binds recall components. `[src/qwenpaw/agents/context/__init__.py:69-77]`, `[src/qwenpaw/agents/context/__init__.py:138-167]`

The Python recall REPL executes model-authored code. Its unsandboxed execution mode is default-deny, requiring both the environment variable `QWENPAW_ALLOW_UNSANDBOXED_RECALL` and the agent configuration flag `allow_unsandboxed`. `[src/qwenpaw/agents/context/__init__.py:37-58]`, `[src/qwenpaw/agents/context/scroll/repl.py:100-115]`

**Diagram: Scroll component wiring and recall boundaries**
```mermaid
flowchart LR
    AgentConfig["agent_config.running.light_context_config"]
    Builder["build_scroll_components"]
    History["HistoryStore"]
    Manager["ScrollContextManager"]
    Structured["recall_history"]
    PythonTool["recall_history_python"]
    MemorySpace["MemorySpace"]
    Sandbox["PolicyGuardedTool sandbox"]
    EnvGate["QWENPAW_ALLOW_UNSANDBOXED_RECALL"]
    AgentConfig --> Builder
    Builder --> History
    Builder --> Manager
    Builder --> Structured
    Builder --> PythonTool
    Structured --> MemorySpace
    PythonTool --> Sandbox
    EnvGate --> PythonTool
```
Sources: `[src/qwenpaw/agents/context/__init__.py:37-58]`, `[src/qwenpaw/agents/context/__init__.py:69-77]`, `[src/qwenpaw/agents/context/__init__.py:138-167]`, `[src/qwenpaw/agents/context/scroll/repl.py:100-115]`

---

## Storage Layout & Durable History

`HistoryStore` provides file-backed storage in SQLite. The `conversation_history` schema mandates `seq`, `session_id`, and `kind`, alongside optional agent data, roles, tool parameters, serialized blocks, metadata, and deduplication keys. `[src/qwenpaw/agents/context/scroll/history.py:1-3]`, `[src/qwenpaw/agents/context/scroll/history.py:32-53]`

`seq` serves as an `INTEGER PRIMARY KEY` alias for `rowid`. Transactions use `BEGIN IMMEDIATE` with contention retry mechanisms (`_retry_contention`) to handle concurrent access across worker and gateway processes. `[src/qwenpaw/agents/context/scroll/history.py:110-152]`, `[src/qwenpaw/agents/context/scroll/history.py:156-177]`

| Element | Role |
|---|---|
| `conversation_history` | Durable table storing turns, messages, and tool outputs. `[src/qwenpaw/agents/context/scroll/history.py:32-53]` |
| `seq` | Autoincrement sequence primary key (`rowid` alias). `[src/qwenpaw/agents/context/scroll/history.py:156-177]` |
| `session_id`, `agent_id` | Partitioning identifiers for conversation lineage. `[src/qwenpaw/agents/context/scroll/history.py:40-52]` |
| `dedup_key` | Idempotency key preventing duplicate appends during migration or resume. `[src/qwenpaw/agents/context/scroll/history.py:40-53]`, `[tests/unit/agents/context/test_history_store.py:212-223]` |
| `created_at` | Timestamp column indexed by `ch_created_at` for time-bounded queries. `[src/qwenpaw/agents/context/scroll/history.py:40-53]`, `[tests/unit/agents/context/test_history_store.py:49-60]` |

Sources: `[src/qwenpaw/agents/context/scroll/history.py:1-3]`, `[src/qwenpaw/agents/context/scroll/history.py:32-53]`, `[src/qwenpaw/agents/context/scroll/history.py:110-177]`, `[tests/unit/agents/context/test_history_store.py:49-60]`, `[tests/unit/agents/context/test_history_store.py:212-223]`, `[src/qwenpaw/agents/context/scroll/manager.py:118-121]`

---

## `ScrollContextManager`

`ScrollContextManager` acts as the strategy implementation managing session bookkeeping, linking live message objects to durable sequence IDs and eviction indices. `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`

| Responsibility | Implementation detail |
|---|---|
| Write-through persistence | `on_save` persists each incoming turn to `HistoryStore`. `[src/qwenpaw/agents/context/scroll/manager.py:8-10]` |
| Compression | `compress` preserves the recent tail and active turn, updates the continuation summary, and indexes evicted middle turns. `[src/qwenpaw/agents/context/scroll/manager.py:10-14]` |
| State Mappings | `_seq_by_id`, `_seq_by_tcid`, `_model_turn_seq`, and `_leaf_by_id` maintain entity linkage. `[src/qwenpaw/agents/context/scroll/manager.py:140-159]` |
| Request Acknowledgements | `_seen_tool_result_ids`, `_seen_thinking_block_ids`, and `_folded_thinking_block_ids` track wire state stability. `[src/qwenpaw/agents/context/scroll/manager.py:128-139]` |

`_FOLD_MARK` and `_RECALL_FOLD_MARK` prevent redundant folding of tool results already transformed into stubs. `[src/qwenpaw/agents/context/scroll/manager.py:55-64]`

Sources: `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:55-64]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/manager.py:128-169]`

---

## `EvictionIndex` & Continuation Summary

`EvictionIndex` tracks evicted sequence ranges. It works alongside `ContinuationSummary`, which maintains an ongoing text summary of task state without substituting for exact raw history in `HistoryStore`. `[src/qwenpaw/agents/context/scroll/manager.py:45-49]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/manager.py:140-159]`

Sources: `[src/qwenpaw/agents/context/scroll/manager.py:8-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:45-49]`, `[src/qwenpaw/agents/context/scroll/manager.py:140-159]`

---

## `MemorySpace` & Recall Tools

`MemorySpace` provides programmatic queries over `HistoryStore`. It is exposed via two mechanisms:
1. **`recall_history`**: A structured, parameterized tool supporting operations such as `expand`, `search`, `recall_tool`, and `days_between`. `[src/qwenpaw/agents/context/scroll/recall_tool.py:1-18]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:44-45]`
2. **`recall_history_python`**: An interactive Python REPL binding `ms` (an instance of `MemorySpace`), enabling custom SQL queries and data inspection within a sandboxed environment. `[src/qwenpaw/agents/context/scroll/repl.py:35-74]`, `[src/qwenpaw/agents/context/scroll/repl.py:120-152]`

`RecallLoopGuard` prevents duplicate query repetitions within a single user turn. `[src/qwenpaw/agents/context/scroll/recall_tool.py:44-59]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:189-191]`

**Diagram: Structured recall pipeline**
```mermaid
flowchart LR
    Agent["Agent request"]
    RecallHistory["recall_history"]
    Operations["expand search recall_tool days_between"]
    Fingerprint["_request_fingerprint"]
    LoopGuard["RecallLoopGuard"]
    MemorySpace["MemorySpace"]
    HistoryStore["HistoryStore"]
    SeqRows["conversation_history seq rows"]
    Agent --> RecallHistory
    RecallHistory --> Operations
    Operations --> Fingerprint
    Operations --> LoopGuard
    Operations --> MemorySpace
    MemorySpace --> HistoryStore --> SeqRows
```
Sources: `[src/qwenpaw/agents/context/scroll/recall_tool.py:1-18]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:44-59]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:132-191]`, `[src/qwenpaw/agents/context/scroll/repl.py:1-13]`

---

## Cross-Turn Synchronization

Scroll maintains synchronization between active session objects and durable SQLite rows. Mappings like `_seq_by_id`, `_seq_by_tcid`, and `_model_turn_seq` ensure messages and tool outputs map back to correct sequence ranges. `[src/qwenpaw/agents/context/scroll/manager.py:140-159]`

**Diagram: Live-message identity and durable-sequence synchronization**
```mermaid
flowchart LR
    LiveMsg["Live Msg id"]
    PersistedIds["_persisted_ids"]
    SeqById["_seq_by_id"]
    HistoryStore["HistoryStore.append"]
    DurableSeq["conversation_history seq"]
    ToolCallId["tool_call_id"]
    PersistedTcids["_persisted_tcids"]
    SeqByTcid["_seq_by_tcid"]
    ModelTurn["_model_turn_seq and _model_turn_nblk"]
    LeafById["_leaf_by_id"]
    EvictionIndex["EvictionIndex"]
    LiveMsg --> PersistedIds
    LiveMsg --> HistoryStore
    HistoryStore --> DurableSeq
    DurableSeq --> SeqById
    ToolCallId --> PersistedTcids
    ToolCallId --> SeqByTcid
    DurableSeq --> ModelTurn
    LiveMsg --> LeafById --> EvictionIndex
```
Sources: `[src/qwenpaw/agents/context/scroll/manager.py:122-159]`, `[src/qwenpaw/agents/context/scroll/history.py:67-86]`, `[tests/unit/agents/context/test_history_store.py:212-223]`

---

## Tool-Result Folding & Pressure Pipeline

Under context window pressure, Scroll reclaims space by batch-folding completed tool results into lightweight recall stubs using markers like `_FOLD_MARK`. Active turns and recent tool outputs are protected from early pruning. `[src/qwenpaw/agents/context/scroll/manager.py:55-64]`, `[src/qwenpaw/agents/context/scroll/manager.py:128-143]`

Sources: `[src/qwenpaw/agents/context/scroll/manager.py:55-64]`, `[src/qwenpaw/agents/context/scroll/manager.py:90-101]`, `[src/qwenpaw/agents/context/scroll/manager.py:112-117]`, `[src/qwenpaw/agents/context/scroll/manager.py:128-143]`

---

## Key Functions and Classes

| Concept | Code Entity | Role |
|---|---|---|
| Strategy Wiring | `build_scroll_components` | Wires scroll components if selected. `[src/qwenpaw/agents/context/__init__.py:138-167]` |
| Context Manager | `ScrollContextManager` | Coordinates write-through persistence and compression. `[src/qwenpaw/agents/context/scroll/manager.py:81-88]` |
| Durable Store | `HistoryStore` | Manages SQLite conversation history. `[src/qwenpaw/agents/context/scroll/history.py:1-3]` |
| Eviction Index | `EvictionIndex` | Tracks evicted message leaves. `[src/qwenpaw/agents/context/scroll/manager.py:45-49]` |
| Structured Recall | `recall_history` | Parameterized tool for expanding and searching history. `[src/qwenpaw/agents/context/recall_tool.py:1-18]` |
| Python REPL Recall | `recall_history_python` | Sandboxed Python environment for custom recall logic via `MemorySpace`. `[src/qwenpaw/agents/context/repl.py:90-115]` |

Sources: `[src/qwenpaw/agents/context/__init__.py:138-167]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/history.py:1-3]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:1-18]`, `[src/qwenpaw/agents/context/scroll/repl.py:90-115]`

---

# Page: Proactive Interaction

# Proactive Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/constants/backendMappings.ts](console/src/constants/backendMappings.ts)
- [src/qwenpaw/agents/memory/__init__.py](src/qwenpaw/agents/memory/__init__.py)
- [src/qwenpaw/agents/memory/proactive/__init__.py](src/qwenpaw/agents/memory/proactive/__init__.py)
- [src/qwenpaw/agents/memory/proactive/proactive_prompts.py](src/qwenpaw/agents/memory/proactive/proactive_prompts.py)
- [src/qwenpaw/agents/memory/proactive/proactive_responder.py](src/qwenpaw/agents/memory/proactive/proactive_responder.py)
- [src/qwenpaw/agents/memory/proactive/proactive_trigger.py](src/qwenpaw/agents/memory/proactive/proactive_trigger.py)
- [src/qwenpaw/agents/memory/proactive/proactive_types.py](src/qwenpaw/agents/memory/proactive/proactive_types.py)
- [src/qwenpaw/agents/memory/proactive/proactive_utils.py](src/qwenpaw/agents/memory/proactive/proactive_utils.py)

</details>



## Purpose and Scope

The `/proactive` subsystem keeps proactive-mode state per session and provides a response-generation pipeline that builds context from session memory, extracts candidate tasks, and uses a dedicated `ProactiveAssistant` agent to investigate them [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-28]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-108](). This page describes the trigger setup and state, context assembly, candidate generation, assistant configuration, and guardrails visible in the codebase [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:31-66]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-82]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-174]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-66]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-82]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-174]()

## 1. Trigger Polling and Session State

### Overview

`proactive_trigger.py` holds process-local dictionaries for proactive configuration, background tasks, and workspace references. `proactive_configs` and `proactive_tasks` are keyed by session ID; `proactive_workspaces` retains the supplied workspace reference for reuse [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-28](). `ProactiveConfig` records whether the feature is enabled, its idle threshold, the last user interaction, an optional running task ID, and when the mode was enabled [src/qwenpaw/agents/memory/proactive/proactive_types.py:9-18]().

`enable_proactive_for_session()` requires a workspace and raises `ValueError` if none is provided. It stores the workspace, creates an enabled `ProactiveConfig` with the requested `idle_minutes` and UTC timestamps, and schedules `_run_trigger_loop()` as an `asyncio` task if no task exists for the session or the prior task has completed [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:31-66]().

`disable_proactive_for_session()` cancels and awaits a running task, removes the task and config entries, and removes the stored workspace reference [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:69-95](). `_run_trigger_loop()` delegates to `proactive_trigger_loop(session_id)` and logs an exception if that call fails [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:98-106]().

| State or operation | Implementation |
|---|---|
| Per-session configuration | `proactive_configs: Dict[str, ProactiveConfig]` [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-24]() |
| Background loop task | `proactive_tasks: Dict[str, asyncio.Task]` [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-24]() |
| Workspace reuse | `proactive_workspaces` stores the supplied workspace reference [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:27-28]() |
| Enable | `enable_proactive_for_session()` stores state and schedules `_run_trigger_loop()` [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:31-66]() |
| Disable | `disable_proactive_for_session()` cancels the task and removes the session’s task, config, and workspace entries [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:69-95]() |

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-106]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:9-18]()

### Visible Trigger Conditions and Session Checks

`_should_trigger_proactive()` compares elapsed time since the last interaction with `config.idle_minutes`. If that threshold has passed, it also checks that the enabled-mode duration has reached the same threshold when `mode_enabled_time` is set [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:172-193](). `ensure_tz_aware()` treats a naive datetime as UTC and otherwise preserves its timezone information [src/qwenpaw/agents/memory/proactive/proactive_utils.py:34-38]().

`is_agent_busy()` checks `workspace.task_tracker.has_active_tasks()` when a task tracker is present. It returns `False` when there is no tracker or if checking raises an exception; exceptions are logged [src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-32]().

`is_last_message_proactive()` reads chats from `workspace.chat_manager`, selects the most recently updated session, loads its state, and checks the serialized latest message for `[PROACTIVE]` [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:108-165](). It supports both an `AgentState` context and legacy memory state when extracting messages, and returns `False` if an exception occurs [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:108-169]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:108-193]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-38]()

### Trigger State and Code Flow

**Diagram: Session mode setup and teardown**

```mermaid
flowchart TD
    Enable["enable_proactive_for_session(session_id, idle_minutes, workspace)"] --> StoreWorkspace["proactive_workspaces[session_id]"]
    Enable --> StoreConfig["proactive_configs[session_id] = ProactiveConfig"]
    StoreConfig --> Schedule{"Task missing or done?"}
    Schedule -->|"Yes"| CreateTask["asyncio.create_task(_run_trigger_loop(session_id))"]
    CreateTask --> TriggerWrapper["_run_trigger_loop(session_id)"]
    TriggerWrapper --> Loop["proactive_trigger_loop(session_id)"]
    Loop -.->|"Implementation not shown in excerpt"| Poll["Trigger polling behavior"]
    Disable["disable_proactive_for_session(session_id)"] --> Cancel["Cancel and await task"]
    Cancel --> Cleanup["Remove proactive_tasks, proactive_configs, proactive_workspaces"]
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-106]()[src/qwenpaw/agents/memory/proactive/proactive_trigger.py:69-95]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:9-18]()

## 2. Candidate Task Generation

### 2.1 Memory Context Assembly

`build_proactive_memory_context()` produces a combined context string. If the active model supports multimodal input, it attempts screen analysis through `_analyze_screen_activity()` and adds a `[SCREEN CONTEXT]` section when analysis returns content [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-63]().

The function then adds `[SESSION CONTEXT]`, reads chat-session metadata, filters recent sessions, collects their messages, and formats them. The formatting call is bounded by defaults of 100 messages and 50,000 characters [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-82]().

`_process_session_memory()` obtains a session state dictionary and first attempts to parse `agent.state` as an `AgentState`; if that does not yield messages, it falls back to `agent.memory` and `parse_legacy_memory_state()` [src/qwenpaw/agents/memory/proactive/proactive_utils.py:119-155](). It cleans messages, assigns timestamps, and sorts the processed messages newest-first [src/qwenpaw/agents/memory/proactive/proactive_utils.py:157-185](). `_clean_message_content()` excludes system-role messages and retains only text blocks from list-valued content [src/qwenpaw/agents/memory/proactive/proactive_utils.py:85-116]().

| Context input or transformation | Behavior |
|---|---|
| Optional screen context | Attempts analysis when the active model supports multimodal input; failures are logged and do not prevent session-context assembly [src/qwenpaw/agents/memory/proactive/proactive_utils.py:49-63]() |
| Session context | Reads metadata, filters sessions, collects messages, then formats the result [src/qwenpaw/agents/memory/proactive/proactive_utils.py:63-82]() |
| Session-state parsing | Tries `AgentState` context first and legacy memory parsing as fallback [src/qwenpaw/agents/memory/proactive/proactive_utils.py:126-155]() |
| Message cleaning | Drops system messages and non-text content blocks [src/qwenpaw/agents/memory/proactive/proactive_utils.py:85-116]() |
| Context size defaults | 100 messages and 50,000 characters [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-46]() |

Sources: [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-82]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:85-116]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:119-185]()

### 2.2 Candidate Extraction and Representation

`_extract_tasks_from_memory()` appends the assembled context to `PROACTIVE_TASK_EXTRACTION_PROMPT`, submits it to `agent.reply()`, and parses the response with `load_json_safely()` [src/qwenpaw/agents/memory/proactive/proactive_responder.py:177-206](). If the full response is not directly parseable, it searches for a JSON object and attempts to parse that substring [src/qwenpaw/agents/memory/proactive/proactive_responder.py:191-206](). Parsed `tasks` data is passed to `_create_tasks_from_data()` [src/qwenpaw/agents/memory/proactive/proactive_responder.py:197-210]().

The extraction prompt asks for one to three prioritized goals with concrete queries and reasons, based on the provided context [src/qwenpaw/agents/memory/proactive/proactive_prompts.py:4-42](). The `ProactiveTask` dataclass has `task`, `query`, `priority`, and `reason` fields [src/qwenpaw/agents/memory/proactive/proactive_types.py:20-28]().

`load_json_safely()` accepts strings, strips surrounding Markdown code fences when present, tries JSON parsing, and then attempts to extract a JSON object from the input [src/qwenpaw/agents/memory/proactive/proactive_utils.py:197-224]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_responder.py:177-210]()[src/qwenpaw/agents/memory/proactive/proactive_prompts.py:4-42]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:20-28]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:197-224]()

### Context-to-Candidate Flow

**Diagram: Memory context and candidate extraction**

```mermaid
flowchart LR
    Workspace["Workspace"] --> BuildContext["build_proactive_memory_context"]
    BuildContext --> Screen["Optional _analyze_screen_activity"]
    BuildContext --> SessionMetadata["_read_chat_sessions_metadata"]
    SessionMetadata --> Filter["_filter_recent_sessions"]
    Filter --> Collect["_collect_messages"]
    Collect --> Clean["_clean_message_content"]
    Clean --> Format["_format_session_messages"]
    Screen --> Combined["combined_context"]
    Format --> Combined
    Combined --> Prompt["PROACTIVE_TASK_EXTRACTION_PROMPT"]
    Prompt --> Extract["_extract_tasks_from_memory"]
    Extract --> Parse["load_json_safely"]
    Parse --> Create["_create_tasks_from_data"]
    Create --> Tasks["ProactiveTask list"]
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-82]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:85-116]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:197-224]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:177-210]()[src/qwenpaw/agents/memory/proactive/proactive_prompts.py:4-42]()

## 3. ProactiveAssistant Tool-Augmented Exploration

### 3.1 Agent Initialization

`_initialize_single_proactive_agent()` loads the agent configuration, creates a model and formatter, and builds a `Toolkit` from `FunctionTool` wrappers [src/qwenpaw/agents/memory/proactive/proactive_responder.py:111-143](). The configured tools are `web_search`, `web_fetch`, `read_file`, `execute_shell_command`, and `browser`; `desktop_screenshot` is added when the active model supports multimodal input [src/qwenpaw/agents/memory/proactive/proactive_responder.py:130-143]().

If a formatter exists, the function traverses wrapped model objects to find an inner model with a `formatter` attribute and assigns it [src/qwenpaw/agents/memory/proactive/proactive_responder.py:145-152](). The agent is named `ProactiveAssistant`, uses a `PermissionContext` with `PermissionMode.BYPASS`, sets `ReActConfig(max_iters=50)`, and disables runtime-state injection [src/qwenpaw/agents/memory/proactive/proactive_responder.py:115-120]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:154-174](). Its system prompt prioritizes `web_search` and `web_fetch`, and restricts `browser` to interactive or JavaScript-heavy tasks [src/qwenpaw/agents/memory/proactive/proactive_responder.py:157-170]().

### 3.2 Query and Result Flow

`generate_proactive_response()` sets the current agent ID and workspace directory, records a UTC baseline timestamp, initializes the proactive agent, and builds memory context [src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-68](). It checks `_was_interrupted()` before extracting tasks, during task processing, and after task processing [src/qwenpaw/agents/memory/proactive/proactive_responder.py:69-97]().

The function processes at most the first three candidate tasks, passes each task’s `query` to `_execute_query()`, and stops early when a result is successful and has data [src/qwenpaw/agents/memory/proactive/proactive_responder.py:76-91](). If results exist, it passes the last result to `_generate_final_message()` and returns the message when one is produced [src/qwenpaw/agents/memory/proactive/proactive_responder.py:99-108]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-108]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:111-174]()

### ProactiveAssistant: Code Entities and Responsibilities

**Diagram: Agent construction and query responsibilities**

```mermaid
flowchart LR
    Init["_initialize_single_proactive_agent"] --> Config["load_agent_config"]
    Init --> Model["create_model_and_formatter_async"]
    Init --> Toolkit["Toolkit"]
    Toolkit --> Search["FunctionTool(web_search)"]
    Toolkit --> Fetch["FunctionTool(web_fetch)"]
    Toolkit --> Read["FunctionTool(read_file)"]
    Toolkit --> Shell["FunctionTool(execute_shell_command)"]
    Toolkit --> Browser["FunctionTool(browser)"]
    Toolkit --> Screenshot["Optional FunctionTool(desktop_screenshot)"]
    Init --> Assistant["Agent(name=ProactiveAssistant)"]
    Model --> Assistant
    Toolkit --> Assistant
    Assistant --> Reply["agent.reply"]
    Reply --> Extract["_extract_tasks_from_memory"]
    Extract --> Execute["_execute_query(task.query)"]
    Execute --> Result["ProactiveQueryResult"]
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_responder.py:111-174]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:177-206]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:30-37]()

## 4. Guardrails and Interruption Checks

The visible guardrails operate at several points:

- **Busy-state check:** `is_agent_busy()` consults `workspace.task_tracker.has_active_tasks()` when available and falls back to `False` if no tracker exists or an exception occurs [src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-32]().
- **Idle and enabled duration:** `_should_trigger_proactive()` requires the last-interaction idle threshold and, when set, the mode-enabled duration threshold [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:172-193]().
- **Prior proactive-message check:** `is_last_message_proactive()` detects the `[PROACTIVE]` marker in the latest message and handles both current and legacy session-state formats [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:108-169]().
- **Generation interruption checks:** `generate_proactive_response()` calls `_was_interrupted()` after context construction, within the candidate loop, and after processing candidates, returning `None` when interrupted [src/qwenpaw/agents/memory/proactive/proactive_responder.py:69-97]().
- **Candidate bounds:** The response generator considers at most three tasks and stops after a successful result with data [src/qwenpaw/agents/memory/proactive/proactive_responder.py:76-91]().
- **Structured extraction:** The task prompt requires JSON, and extraction returns an empty list when no valid task structure is parsed [src/qwenpaw/agents/memory/proactive/proactive_prompts.py:22-42]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:191-206]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_utils.py:20-38]()[src/qwenpaw/agents/memory/proactive/proactive_trigger.py:108-193]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:69-97]()[src/qwenpaw/agents/memory/proactive/proactive_prompts.py:22-42]()

## 5. User-Facing Message Contract

`PROACTIVE_USER_FACING_MESSAGE_PROMPT` asks for a helpful, concise, actionable message based on gathered information, directs the response to use the requested language, and requires the output to begin with `[PROACTIVE] ` [src/qwenpaw/agents/memory/proactive/proactive_prompts.py:45-73](). `generate_proactive_response()` calls `_generate_final_message()` with the last query result and active agent ID, then returns the resulting `Msg` when content is present [src/qwenpaw/agents/memory/proactive/proactive_responder.py:99-108]().

Sources: [src/qwenpaw/agents/memory/proactive/proactive_prompts.py:45-73]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:99-108]()

## 6. End-to-End Data Flow

**Diagram: Proactive lifecycle and response generation**

```mermaid
flowchart TD
    Enable["enable_proactive_for_session"] --> TriggerTask["_run_trigger_loop"]
    TriggerTask --> Loop["proactive_trigger_loop"]
    Loop -->|"Loop implementation not shown"| Trigger["Trigger attempt"]
    Trigger --> Generate["generate_proactive_response"]
    Generate --> Init["_initialize_single_proactive_agent"]
    Generate --> Context["build_proactive_memory_context"]
    Context --> Extract["_extract_tasks_from_memory"]
    Extract --> Tasks["ProactiveTask candidates"]
    Tasks --> Limit["Process up to 3 candidates"]
    Limit --> Query["_execute_query(task.query)"]
    Query --> Result["ProactiveQueryResult"]
    Result --> Final["_generate_final_message"]
    Final --> Return["Return Msg or None"]
    Generate --> Interrupt["_was_interrupted checks"]
    Interrupt -->|"Interrupted"| None["Return None"]
    Disable["disable_proactive_for_session"] --> Cleanup["Cancel task and remove session state"]
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:31-106]()[src/qwenpaw/agents/memory/proactive/proactive_trigger.py:69-95]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-108]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-82]()

## 7. Natural Language to Code Entity Mapping

### Part 1: Session-Level Proactive Mode and Trigger Conditions

**Diagram: Session request mapped to trigger code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserEnable["Enable proactive mode for a session"]
        IdlePolicy["Wait for configured idle and enabled-mode durations"]
        StopMode["Disable proactive mode and clean up"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        EnableFn["enable_proactive_for_session"]
        Config["ProactiveConfig"]
        LoopTask["_run_trigger_loop"]
        TriggerLoop["proactive_trigger_loop"]
        ConditionFn["_should_trigger_proactive"]
        DisableFn["disable_proactive_for_session"]
        State["proactive_configs / proactive_tasks / proactive_workspaces"]
    end
    UserEnable --> EnableFn
    EnableFn --> Config
    EnableFn --> LoopTask
    LoopTask --> TriggerLoop
    IdlePolicy --> ConditionFn
    ConditionFn --> Config
    EnableFn --> State
    StopMode --> DisableFn
    DisableFn --> State
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_trigger.py:22-106]()[src/qwenpaw/agents/memory/proactive/proactive_trigger.py:69-95]()[src/qwenpaw/agents/memory/proactive/proactive_trigger.py:172-193]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:9-18]()

### Part 2: Conversation Context to Proactive Response

**Diagram: User intent mapped to context, candidate, and response code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ContextMeaning["Use recent conversation and optional screen context"]
        CandidateMeaning["Infer prioritized, concrete next queries"]
        ResearchMeaning["Investigate candidate queries with configured tools"]
        MessageMeaning["Form a concise message marked as proactive"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        ContextFn["build_proactive_memory_context"]
        SessionFn["_process_session_memory"]
        ExtractFn["_extract_tasks_from_memory"]
        Prompt["PROACTIVE_TASK_EXTRACTION_PROMPT"]
        Assistant["Agent(name=ProactiveAssistant)"]
        QueryFn["_execute_query"]
        ResultType["ProactiveQueryResult"]
        MessagePrompt["PROACTIVE_USER_FACING_MESSAGE_PROMPT"]
        FinalFn["_generate_final_message"]
    end
    ContextMeaning --> ContextFn
    ContextFn --> SessionFn
    ContextFn --> ExtractFn
    CandidateMeaning --> ExtractFn
    Prompt --> ExtractFn
    ExtractFn --> Assistant
    ResearchMeaning --> QueryFn
    Assistant --> QueryFn
    QueryFn --> ResultType
    ResultType --> FinalFn
    MessageMeaning --> MessagePrompt
    MessagePrompt --> FinalFn
```

Sources: [src/qwenpaw/agents/memory/proactive/proactive_utils.py:41-82]()[src/qwenpaw/agents/memory/proactive/proactive_utils.py:119-185]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:177-206]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:111-174]()[src/qwenpaw/agents/memory/proactive/proactive_responder.py:48-108]()[src/qwenpaw/agents/memory/proactive/proactive_prompts.py:4-42]()[src/qwenpaw/agents/memory/proactive/proactive_prompts.py:45-73]()[src/qwenpaw/agents/memory/proactive/proactive_types.py:30-37]()

## 8. Related Magic Commands

While not directly part of the `/proactive` subsystem, several magic commands (`/compact`, `/new`, `/clear`) directly control conversation state and memory, which are crucial for the context that proactive interactions rely on.

- `/compact`: Manually triggers context compaction, archiving older turns and updating the continuation summary.
- `/new`: Clears the current conversation context and starts a fresh one, saving history to long-term memory.
- `/clear`: Immediately clears the current context without saving.

Sources: [website/public/docs/commands.en.md:19-84]()

## 9. References

The proactive package exports `ProactiveConfig`, `ProactiveTask`, `ProactiveQueryResult`, enable/disable functions, trigger state, `generate_proactive_response`, and `extract_content` through `proactive/__init__.py` [src/qwenpaw/agents/memory/proactive/__init__.py:4-30](). The parent memory package lazily re-exports proactive symbols through `__getattr__` to avoid circular imports [src/qwenpaw/agents/memory/__init__.py:19-34]()[src/qwenpaw/agents/memory/__init__.py:59-78]().

Sources: [src/qwenpaw/agents/memory/proactive/__init__.py:4-30]()[src/qwenpaw/agents/memory/__init__.py:19-34]()[src/qwenpaw/agents/memory/__init__.py:59-78]()

---

# Page: Mission Mode & Loop Engineering

# Mission Mode & Loop Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/pages/Agent/Config/components/AgentLoopCard.tsx](console/src/pages/Agent/Config/components/AgentLoopCard.tsx)
- [src/qwenpaw/loop/gates/base.py](src/qwenpaw/loop/gates/base.py)
- [src/qwenpaw/loop/gates/doom_loop.py](src/qwenpaw/loop/gates/doom_loop.py)
- [src/qwenpaw/loop/gates/handler.py](src/qwenpaw/loop/gates/handler.py)
- [src/qwenpaw/loop/gates/iteration.py](src/qwenpaw/loop/gates/iteration.py)
- [src/qwenpaw/loop/gates/limits.py](src/qwenpaw/loop/gates/limits.py)
- [src/qwenpaw/loop/gates/rubric.py](src/qwenpaw/loop/gates/rubric.py)
- [src/qwenpaw/loop/gates/runner.py](src/qwenpaw/loop/gates/runner.py)
- [src/qwenpaw/modes/base.py](src/qwenpaw/modes/base.py)
- [src/qwenpaw/modes/default/mode.py](src/qwenpaw/modes/default/mode.py)
- [src/qwenpaw/modes/goal/gates.py](src/qwenpaw/modes/goal/gates.py)
- [src/qwenpaw/modes/goal/goal_mode.py](src/qwenpaw/modes/goal/goal_mode.py)
- [src/qwenpaw/modes/goal/helpers.py](src/qwenpaw/modes/goal/helpers.py)
- [src/qwenpaw/modes/goal/prompts.py](src/qwenpaw/modes/goal/prompts.py)
- [src/qwenpaw/modes/goal/tools.py](src/qwenpaw/modes/goal/tools.py)
- [src/qwenpaw/modes/mission/__init__.py](src/qwenpaw/modes/mission/__init__.py)
- [tests/unit/loop/test_custom_loop_modes.py](tests/unit/loop/test_custom_loop_modes.py)
- [tests/unit/loop/test_default_mode.py](tests/unit/loop/test_default_mode.py)
- [tests/unit/loop/test_doom_loop_gate.py](tests/unit/loop/test_doom_loop_gate.py)
- [tests/unit/loop/test_mode_lifecycle.py](tests/unit/loop/test_mode_lifecycle.py)

</details>



Mission Mode and Loop Engineering provide persistent, multi-step execution patterns for QwenPaw agents. This page details the universal stop-handler and gate architecture, sliding-window repetition protection (`DoomLoopGate`), the documented Mission PRD lifecycle and Worker/Verifier pipeline, persistent `/goal` execution via `GoalMode` and its associated tools, declarative custom loop configuration using `GateCatalog`, and hot-loaded default loop policies.

Sources: [src/qwenpaw/modes/mission/__init__.py:28-145](), [src/qwenpaw/modes/goal/goal_mode.py:94-119](), [src/qwenpaw/loop/gates/runner.py:83-153]()

---

### 1. Architecture Overview & Loop Engineering Core

Loop control is organized around composable stop gates (`StopGate`) managed by a universal `StopHandler` [src/qwenpaw/loop/gates/handler.py:27-58](). Gates evaluate execution context and return a `StopHandlerResult` [src/qwenpaw/loop/gates/base.py:30-49]() indicating whether to `BYPASS`, `INTERRUPT_AND_CONTINUE`, or `TERMINATE` [src/qwenpaw/loop/gates/base.py:16-28](). 

The execution runner (`run_stop_handlers`) filters registrations by active scope, sorts remaining handlers by priority, and invokes them with a context dictionary containing the agent, final message, iteration count, and tool-call indicators [src/qwenpaw/loop/gates/runner.py:83-117](). An active, non-default scope takes precedence over default-scoped handlers, while unscoped handlers always execute [src/qwenpaw/loop/gates/runner.py:47-80]().

| Component | Role | Code Location |
|---|---|---|
| `StopGate` | Abstract base class defining `check()`, `build_continuation()`, and lifecycle reset hooks. | [src/qwenpaw/loop/gates/base.py:71-135]() |
| `StopHandler` | Composable container managing gate registration, prioritization, and fault-isolated resetting. | [src/qwenpaw/loop/gates/handler.py:27-58]() |
| `run_stop_handlers` | Applies scope filtering, priority sorting, and converts handler outputs into `StopHandlerResult`. | [src/qwenpaw/loop/gates/runner.py:83-153]() |
| `apply_stop_result` | Defers terminal stops or strategy warnings until tool results are processed on tool-call iterations. | [src/qwenpaw/loop/gates/runner.py:156-181]() |

**Diagram: Stop-Handler Execution Mapped to Code Entities**

```mermaid
flowchart TD
    NaturalLanguageSpace["Natural Language: agent reaches a loop boundary"] --> ScopeFilter["runner.py: _filter_by_scope"]
    ScopeFilter --> PrioritySort["runner.py: sorted by priority"]
    PrioritySort --> ContextBuild["runner.py: build ctx dict with agent, final_msg, iteration"]
    ContextBuild --> HandlerCall["StopHandler.__call__"]
    HandlerCall --> GateCheck["StopGate.check"]
    GateCheck --> ResultEval["StopHandlerResult"]
    ResultEval --> ApplyResult["runner.py: apply_stop_result"]
    ApplyResult --> PendingState["agent._gate_pending_stop or agent._gate_pending_continue"]
```

Sources: [src/qwenpaw/loop/gates/base.py:71-135](), [src/qwenpaw/loop/gates/handler.py:27-58](), [src/qwenpaw/loop/gates/runner.py:47-181]()

---

### 2. Doom-Loop Detection & Sliding-Window Gate (`DoomLoopGate`)

`DoomLoopGate` inherits from `LoopGate` and provides session-isolated sliding-window repetition detection [src/qwenpaw/loop/gates/doom_loop.py:45-54](). It records tool calls and argument hashes into a bounded `deque` (`_DoomState.history`) [src/qwenpaw/loop/gates/doom_loop.py:27-43](), automatically parsing `tool_call` and `tool_use` blocks from the agent context if not invoked explicitly [src/qwenpaw/loop/gates/doom_loop.py:183-228]().

When repetition surpasses configured thresholds (`DoomLoopStageConfig`), the gate escalates through stages [src/qwenpaw/loop/gates/doom_loop.py:146-174]()：
- `action="modify_prompt"`: Emits `StopAction.INTERRUPT_AND_CONTINUE` with `inject_on_tool_call=True` to inject a strategy warning [src/qwenpaw/loop/gates/doom_loop.py:51-52](), [src/qwenpaw/loop/gates/doom_loop.py:170-174]().
- `action="stop"`: Returns `StopAction.TERMINATE` immediately with the configured stage prompt [src/qwenpaw/loop/gates/doom_loop.py:53](), [src/qwenpaw/loop/gates/doom_loop.py:155-163]().

| Setting / State | Meaning |
|---|---|
| `window_size` | Sliding window range for action matching (clamped $\ge 2$) [src/qwenpaw/loop/gates/doom_loop.py:67](), [src/qwenpaw/loop/gates/doom_loop.py:72](). |
| `similarity_threshold` | Match sensitivity threshold for tool argument hashes [src/qwenpaw/loop/gates/doom_loop.py:68](). |
| `stages` | Sorted list of `DoomLoopStageConfig` escalation rules (`after`, `action`, `prompt`) [src/qwenpaw/loop/gates/doom_loop.py:74-77](). |
| `reset_turn()` | Clears history deque and hit counters for the current session without deactivating the gate [src/qwenpaw/loop/gates/doom_loop.py:106-115](). |

**Diagram: Repeated Tool Calls to Staged Intervention**

```mermaid
flowchart TD
    ActionSpace["Natural Language: agent repeats identical tool calls"] --> ContextExtraction["DoomLoopGate._auto_record_from_ctx"]
    ContextExtraction --> RecordCall["DoomLoopGate.record"]
    RecordCall --> StateHistory["_DoomState.history"]
    StateHistory --> GateCheck["DoomLoopGate.check"]
    GateCheck --> DetectRepetition["DoomLoopGate._detect_repetition"]
    DetectRepetition --> ThresholdMatch["DoomLoopStageConfig threshold"]
    ThresholdMatch --> ModifyPrompt["StopAction.INTERRUPT_AND_CONTINUE"]
    ThresholdMatch --> Terminate["StopAction.TERMINATE"]
    ModifyPrompt --> RunnerApply["runner.py: apply_stop_result"]
    Terminate --> RunnerApply
```

Sources: [src/qwenpaw/loop/gates/doom_loop.py:45-228](), [src/qwenpaw/loop/gates/runner.py:156-181]()

---

### 3. Mission Mode: Two-Phase PRD Lifecycle & Execution Pipeline

Mission Mode coordinates complex multi-step execution through a two-phase workflow:
1. **PRD Generation Phase:** Decomposes a user mission request into a structured Product Requirements Document [src/qwenpaw/modes/mission/__init__.py:70-79]().
2. **Worker/Verifier Pipeline:** Executes tasks via ephemeral workers while a verifier systematically checks results against the PRD criteria, governed by mission-scoped stop handlers [src/qwenpaw/modes/mission/__init__.py:101-125](), [src/qwenpaw/loop/gates/runner.py:47-80]().

**Diagram: Mission Lifecycle and Code Boundary**

```mermaid
flowchart TD
    MissionRequest["Natural Language: /mission objective specification"] --> MissionMode["MissionMode: src/qwenpaw/modes/mission/__init__.py"]
    MissionMode --> PhasePRD["Phase 1: PRD generation"]
    PhasePRD --> PhaseWorker["Phase 2: Worker execution pipeline"]
    PhaseWorker --> PhaseVerifier["Phase 2: Verifier evaluation"]
    PhaseVerifier --> ScopedHandlers["runner.py: scoped stop-handler evaluation"]
```

Sources: [src/qwenpaw/modes/mission/__init__.py:28-145](), [src/qwenpaw/loop/gates/runner.py:47-80]()

---

### 4. Goal Mode & Custom Loop Configuration via Gate Catalog (`GateCatalog`)

`GoalMode` provides persistent goal-oriented execution (`/goal`) [src/qwenpaw/modes/goal/goal_mode.py:94-106](). Sessions are maintained in `GoalSession` instances keyed by the current session ID [src/qwenpaw/modes/goal/goal_mode.py:60-92](), [src/qwenpaw/modes/goal/goal_mode.py:143-158](). Agents interact with goal state via built-in tools (`create_goal`, `get_goal`, `update_goal`) [src/qwenpaw/modes/goal/goal_mode.py:207-216](), where marking `status="complete"` via `update_goal` deactivates the session and satisfies the completion rubric [src/qwenpaw/modes/goal/tools.py:52-97]().

`GateCatalog` acts as an allowlist for custom loop mode construction, validating gate parameters against Pydantic models and building concrete `StopGate` instances [src/qwenpaw/loop/catalog.py:128-173](). `DefaultMode` similarly manages standard ReAct requests, dynamically rebuilding gate chains (`IterationGate`, `DoomLoopGate`, `QualitativeRubricGate`) upon detecting running configuration changes [src/qwenpaw/modes/default/mode.py:37-142]().

**Diagram: Natural-Language Goals and Custom Loop Configuration Mapped to Entities**

```mermaid
flowchart LR
    GoalRequest["Natural Language: set a persistent goal via /goal"] --> GoalModeCommand["GoalMode.commands: /goal"]
    GoalModeCommand --> SessionLookup["get_current_session_id"]
    SessionLookup --> ActiveSession["GoalMode._sessions: GoalSession"]
    ActiveSession --> GoalGates["GoalTurnGate, GoalBudgetGate, RubricGate"]
    CustomLoopConfig["Natural Language: configure custom gate pipeline in UI"] --> GateCatalogModule["GateCatalog"]
    GateCatalogModule --> ParamModel["_Params subclass validation"]
    ParamModel --> FactoryMethod["GateCatalogEntry.factory"]
    FactoryMethod --> StopGateInstance["StopGate instance"]
```

Sources: [src/qwenpaw/modes/goal/goal_mode.py:60-216](), [src/qwenpaw/modes/goal/tools.py:52-97](), [src/qwenpaw/loop/catalog.py:128-173](), [src/qwenpaw/modes/default/mode.py:37-142]()

---

### 5. Summary of Key Classes & Functions

| Name | Role | Code Location |
|---|---|---|
| `MissionMode` | Coordinates the `/mission` command and two-phase PRD/worker lifecycle. | [src/qwenpaw/modes/mission/__init__.py:28-145]() |
| `GoalMode` | Built-in mode managing persistent `/goal` sessions and associated tools. | [src/qwenpaw/modes/goal/goal_mode.py:94-158]() |
| `GoalSession` | Runtime state holder for active goals (turn/token budgets, verdicts). | [src/qwenpaw/modes/goal/goal_mode.py:60-92]() |
| `StopHandler` | Composable registry and executor for ordered `StopGate` instances. | [src/qwenpaw/loop/gates/handler.py:27-58]() |
| `run_stop_handlers` | Filters handlers by scope, sorts by priority, and evaluates stop conditions. | [src/qwenpaw/loop/gates/runner.py:83-153]() |
| `DoomLoopGate` | Sliding-window repetition gate implementing staged warnings and termination. | [src/qwenpaw/loop/gates/doom_loop.py:45-175]() |
| `GateCatalog` | Registry validating parameters and instantiating allowlisted built-in gates. | [src/qwenpaw/loop/catalog.py:128-173]() |
| `DefaultMode` | Manages the standard ReAct gate chain with support for hot-reloaded configs. | [src/qwenpaw/modes/default/mode.py:37-142]() |

Sources: [src/qwenpaw/modes/mission/__init__.py:28-145](), [src/qwenpaw/modes/goal/goal_mode.py:60-158](), [src/qwenpaw/loop/gates/handler.py:27-58](), [src/qwenpaw/loop/gates/runner.py:83-153](), [src/qwenpaw/loop/gates/doom_loop.py:45-175](), [src/qwenpaw/loop/catalog.py:128-173](), [src/qwenpaw/modes/default/mode.py:37-142]()

---

# Page: Multi-Agent Collaboration & ACP

# Multi-Agent Collaboration & ACP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/agents/acp/__init__.py](src/qwenpaw/agents/acp/__init__.py)
- [src/qwenpaw/agents/acp/client.py](src/qwenpaw/agents/acp/client.py)
- [src/qwenpaw/agents/acp/core.py](src/qwenpaw/agents/acp/core.py)
- [src/qwenpaw/agents/acp/meta.py](src/qwenpaw/agents/acp/meta.py)
- [src/qwenpaw/agents/acp/permissions.py](src/qwenpaw/agents/acp/permissions.py)
- [src/qwenpaw/agents/acp/runtime_provider.py](src/qwenpaw/agents/acp/runtime_provider.py)
- [src/qwenpaw/agents/acp/server.py](src/qwenpaw/agents/acp/server.py)
- [src/qwenpaw/agents/acp/service.py](src/qwenpaw/agents/acp/service.py)
- [src/qwenpaw/agents/acp/tool_adapter.py](src/qwenpaw/agents/acp/tool_adapter.py)
- [src/qwenpaw/agents/tools/_html_to_markdown.py](src/qwenpaw/agents/tools/_html_to_markdown.py)
- [src/qwenpaw/agents/tools/agent_management.py](src/qwenpaw/agents/tools/agent_management.py)
- [src/qwenpaw/agents/tools/delegate_external_agent.py](src/qwenpaw/agents/tools/delegate_external_agent.py)
- [src/qwenpaw/app/agent_context.py](src/qwenpaw/app/agent_context.py)
- [src/qwenpaw/app/routers/console.py](src/qwenpaw/app/routers/console.py)
- [src/qwenpaw/cli/acp_cmd.py](src/qwenpaw/cli/acp_cmd.py)
- [src/qwenpaw/cli/agents_cmd.py](src/qwenpaw/cli/agents_cmd.py)
- [src/qwenpaw/cli/main.py](src/qwenpaw/cli/main.py)
- [src/qwenpaw/cli/tui/events.py](src/qwenpaw/cli/tui/events.py)
- [src/qwenpaw/cli/tui/launch.py](src/qwenpaw/cli/tui/launch.py)
- [src/qwenpaw/cli/tui/transport/acp.py](src/qwenpaw/cli/tui/transport/acp.py)
- [src/qwenpaw/cli/tui/widgets/permission_overlay.py](src/qwenpaw/cli/tui/widgets/permission_overlay.py)
- [src/qwenpaw/hooks/error/error_hook.py](src/qwenpaw/hooks/error/error_hook.py)
- [src/qwenpaw/hooks/request_setup/contextvars_hook.py](src/qwenpaw/hooks/request_setup/contextvars_hook.py)
- [src/qwenpaw/hooks/session/session_hook.py](src/qwenpaw/hooks/session/session_hook.py)
- [src/qwenpaw/runtime/builtin_commands.py](src/qwenpaw/runtime/builtin_commands.py)
- [src/qwenpaw/runtime/envelope.py](src/qwenpaw/runtime/envelope.py)
- [src/qwenpaw/runtime/runtime.py](src/qwenpaw/runtime/runtime.py)
- [src/qwenpaw/runtime/slash_command_registry.py](src/qwenpaw/runtime/slash_command_registry.py)
- [src/qwenpaw/schemas.py](src/qwenpaw/schemas.py)
- [src/qwenpaw/security/tool_guard/safety_checks.py](src/qwenpaw/security/tool_guard/safety_checks.py)
- [src/qwenpaw/tool_calls/__init__.py](src/qwenpaw/tool_calls/__init__.py)
- [src/qwenpaw/tool_calls/_context.py](src/qwenpaw/tool_calls/_context.py)
- [src/qwenpaw/tool_calls/_coordinator.py](src/qwenpaw/tool_calls/_coordinator.py)
- [src/qwenpaw/tool_calls/_entry.py](src/qwenpaw/tool_calls/_entry.py)
- [src/qwenpaw/tool_calls/_hint.py](src/qwenpaw/tool_calls/_hint.py)
- [src/qwenpaw/tool_calls/_middleware.py](src/qwenpaw/tool_calls/_middleware.py)
- [tests/integration/_acp_fault_driver.py](tests/integration/_acp_fault_driver.py)
- [tests/integration/test_acp_fix_scope.py](tests/integration/test_acp_fix_scope.py)
- [tests/integration/test_acp_long_tool_liveness.py](tests/integration/test_acp_long_tool_liveness.py)
- [tests/unit/agents/acp/test_acp_exit_semantics.py](tests/unit/agents/acp/test_acp_exit_semantics.py)
- [tests/unit/agents/hooks/test_session_hook.py](tests/unit/agents/hooks/test_session_hook.py)
- [tests/unit/agents/test_acp_available_commands.py](tests/unit/agents/test_acp_available_commands.py)
- [tests/unit/agents/test_acp_client_trusted.py](tests/unit/agents/test_acp_client_trusted.py)
- [tests/unit/agents/test_acp_permissions_trusted.py](tests/unit/agents/test_acp_permissions_trusted.py)
- [tests/unit/agents/test_acp_runtime_provider.py](tests/unit/agents/test_acp_runtime_provider.py)
- [tests/unit/agents/test_tool_result_pruning_middleware.py](tests/unit/agents/test_tool_result_pruning_middleware.py)
- [tests/unit/agents/tools/test_agent_management.py](tests/unit/agents/tools/test_agent_management.py)
- [tests/unit/agents/tools/test_html_to_markdown.py](tests/unit/agents/tools/test_html_to_markdown.py)
- [tests/unit/app/approvals/test_service.py](tests/unit/app/approvals/test_service.py)
- [tests/unit/app/routers/test_console_chat_stop.py](tests/unit/app/routers/test_console_chat_stop.py)
- [tests/unit/cli/test_cli_agents.py](tests/unit/cli/test_cli_agents.py)
- [tests/unit/cli/test_cli_version.py](tests/unit/cli/test_cli_version.py)
- [tests/unit/cli/tui/_fake_acp_agent.py](tests/unit/cli/tui/_fake_acp_agent.py)
- [tests/unit/cli/tui/test_acp_transport.py](tests/unit/cli/tui/test_acp_transport.py)
- [tests/unit/cli/tui/test_app.py](tests/unit/cli/tui/test_app.py)
- [tests/unit/cli/tui/test_launch.py](tests/unit/cli/tui/test_launch.py)
- [tests/unit/hooks/test_error_hook_cancel_cleanup.py](tests/unit/hooks/test_error_hook_cancel_cleanup.py)
- [tests/unit/modes/test_advisor_middleware.py](tests/unit/modes/test_advisor_middleware.py)
- [tests/unit/runtime/test_envelope_heartbeat.py](tests/unit/runtime/test_envelope_heartbeat.py)
- [tests/unit/runtime/test_envelope_metadata.py](tests/unit/runtime/test_envelope_metadata.py)
- [tests/unit/security/tool_guard/test_safety_checks.py](tests/unit/security/tool_guard/test_safety_checks.py)
- [tests/unit/tool_calls/test_coordinator_completion.py](tests/unit/tool_calls/test_coordinator_completion.py)

</details>



## Purpose and scope

This page describes inter-agent messaging, delegation to external Agent Control Protocol (ACP) runners, QwenPaw’s ACP server and client adapters, runtime-provider selection, harnesses, and background-run tracking (`TaskTracker`). It covers the ACP CLI, server, external delegation tool, and workspace harness routing. [src/qwenpaw/agents/acp/server.py:1-10]() [src/qwenpaw/agents/tools/delegate_external_agent.py:1-5]() [src/qwenpaw/agents/tools/agent_management.py:1-12]() [src/qwenpaw/agents/tools/agent_management.py:131-174]()

Sources: [src/qwenpaw/agents/acp/server.py:1-10](), [src/qwenpaw/agents/tools/delegate_external_agent.py:1-5](), [src/qwenpaw/agents/tools/agent_management.py:1-12](), [src/qwenpaw/agents/tools/agent_management.py:131-174]()

---

## Multi-Agent Workspace & Inter-Agent Communication

### Overview

QwenPaw exposes inter-agent communication tools named `chat_with_agent` and `submit_to_agent` alongside client and CLI helpers for agent discovery and inter-agent chat (`src/qwenpaw/agents/tools/agent_management.py`) [src/qwenpaw/agents/tools/agent_management.py:1-12](). Agents resolve target APIs via `resolve_agent_api_base_url()`, manage conversation identities through `generate_unique_session_id()`, and enforce prompt identity prefixes via `ensure_agent_identity_prefix()` [src/qwenpaw/agents/tools/agent_management.py:42-60]() [src/qwenpaw/agents/tools/agent_management.py:143-191](). For external-runner delegation, the built-in ACP delegation tool (`delegate_external_agent.py`) handles per-agent, per-chat, and per-runner state [src/qwenpaw/agents/tools/delegate_external_agent.py:33-48]() [src/qwenpaw/agents/tools/delegate_external_agent.py:163-189]().

| Name | Role / Implementation Details |
|---|---|
| `chat_with_agent` | Inter-agent collaboration tool for synchronous or streamed peer consultation. |
| `submit_to_agent` | Inter-agent tool for submitting background asynchronous work items to peer agents. |
| `delegate_external_agent` | ACP-based external-runner tool supporting actions: `list`, `status`, `start`, `message`, `respond`, and `close`. [src/qwenpaw/agents/tools/delegate_external_agent.py:129-160]() |
| `agent_management` | Client utilities (`create_agent_api_client`, `build_agent_chat_request`, `collect_final_agent_chat_response`) powering CLI and inter-agent calls. [src/qwenpaw/agents/tools/agent_management.py:131-140]() [tests/unit/agents/tools/test_agent_management.py:82-99]() |

Sources: [src/qwenpaw/agents/tools/agent_management.py:1-60](), [src/qwenpaw/agents/tools/agent_management.py:131-191](), [src/qwenpaw/agents/tools/delegate_external_agent.py:33-48](), [src/qwenpaw/agents/tools/delegate_external_agent.py:129-189]()

### Natural-language collaboration mapped to code entities

This diagram maps collaboration concepts to concrete code identifiers across inter-agent tools, client modules, and the ACP delegation path.

**Diagram: "Collaboration concepts and implementation identifiers"**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Caller["Calling agent"]
        Peer["Another QwenPaw agent"]
        Runner["External ACP runner"]
        ChatMessage["Send a message"]
        AsyncSubmit["Submit delegated work"]
    end
    subgraph "Code Entity Space"
        ChatTool["chat_with_agent"]
        SubmitTool["submit_to_agent"]
        AgentMgmt["agent_management.py"]
        DelegateTool["delegate_external_agent.py"]
        ServiceLookup["_get_acp_service"]
        RunnerConfig["_get_available_acp_runners"]
        RunnerKey["_task_key"]
        RunnerState["_RunnerState"]
    end
    Caller --> ChatMessage --> ChatTool --> Peer
    Caller --> AsyncSubmit --> SubmitTool --> Peer
    Caller --> AgentMgmt
    Caller --> DelegateTool --> ServiceLookup
    DelegateTool --> RunnerConfig
    ServiceLookup --> Runner
    DelegateTool --> RunnerKey --> RunnerState
```

Sources: [src/qwenpaw/agents/tools/agent_management.py:1-12](), [src/qwenpaw/agents/tools/delegate_external_agent.py:33-48](), [src/qwenpaw/agents/tools/delegate_external_agent.py:71-107](), [src/qwenpaw/agents/tools/delegate_external_agent.py:117-189]()

---

## ACP Server Integration

### ACP server and CLI entry point

The ACP server module exposes QwenPaw as an ACP-compliant agent accessible to external clients over stdio JSON-RPC using the full `Workspace` lifecycle (MCP tools, memory, sub-agent delegation) [src/qwenpaw/agents/acp/server.py:1-10](). 

The `qwenpaw acp` command is a Click command configured in `src/qwenpaw/cli/acp_cmd.py` [src/qwenpaw/cli/acp_cmd.py:13-77](). It accepts agent overrides, logging options, runtime providers, agent modes, and goal token budgets, setting `QWENPAW_RUNTIME_MODE` to `stdio` and invoking `run_qwenpaw_agent` within `asyncio.run` [src/qwenpaw/cli/acp_cmd.py:81-131](). `QwenPawACPAgent` handles session creation, prompt execution, and dynamic advertisement of slash commands via `available_commands_update` notifications [tests/unit/agents/test_acp_available_commands.py:130-194]().

Sources: [src/qwenpaw/agents/acp/server.py:1-10](), [src/qwenpaw/cli/acp_cmd.py:13-131](), [tests/unit/agents/test_acp_available_commands.py:130-194]()

### ACP client adapter & stream translation

`ACPHostedClient` implements the client callback protocol when QwenPaw hosts a delegated ACP agent [src/qwenpaw/agents/acp/client.py:26-72](). It coordinates permission adapters, session accumulators, and prompt lifecycles. 

To translate `stream_query` envelopes into ACP updates, the server utilizes `_EnvelopeTracker` to track reasoning message IDs, streamed text message IDs, and active tool calls [src/qwenpaw/agents/acp/server.py:218-233](). Error policies classify provider content-safety failures as refusals and connection closures as end-of-turn conditions [src/qwenpaw/agents/acp/server.py:127-189]().

Sources: [src/qwenpaw/agents/acp/client.py:26-116](), [src/qwenpaw/agents/acp/server.py:127-233]()

### ACP natural-language flow mapped to code entities

This diagram maps external ACP client interactions to server orchestration and hosted client adapters.

**Diagram: "ACP concepts and implementation identifiers"**

```mermaid
sequenceDiagram
    participant External["External ACP client"]
    participant CLI["qwenpaw.cli.acp_cmd.acp_cmd"]
    participant Server["qwenpaw.agents.acp.server.run_qwenpaw_agent"]
    participant Workspace["Workspace lifecycle"]
    participant Hosted["qwenpaw.agents.acp.client.ACPHostedClient"]
    External->>CLI: "Launch ACP stdio process"
    CLI->>Server: "asyncio.run(run_qwenpaw_agent)"
    Server->>Workspace: "Initialize QwenPaw runtime"
    External->>Server: "ACP prompt and session traffic"
    Server-->>External: "ACP message and tool updates"
    Hosted->>External: "Delegated runner callbacks and permissions"
```

Sources: [src/qwenpaw/cli/acp_cmd.py:69-131](), [src/qwenpaw/agents/acp/server.py:1-10](), [src/qwenpaw/agents/acp/client.py:26-72]()

---

## ACP Delegation, Ephemeral Runtime Providers & Harnesses

### External runner delegation tool

`delegate_external_agent.py` provides the built-in tool for task delegation to external agent runners [src/qwenpaw/agents/tools/delegate_external_agent.py:1-5](). `_RunnerState` entries store agent state, chat ID, runner name, actions, status, timestamps, and pending permissions in `_runner_states`, isolated by `_task_key` [src/qwenpaw/agents/tools/delegate_external_agent.py:33-48]() [src/qwenpaw/agents/tools/delegate_external_agent.py:163-189]().

Sources: [src/qwenpaw/agents/tools/delegate_external_agent.py:1-48](), [src/qwenpaw/agents/tools/delegate_external_agent.py:163-189]()

### Ephemeral runtime provider & Harness routing

The ACP CLI supports the `openai-env` runtime provider via `OpenAIRuntimeProviderConfig.from_env()`, passing configuration to `run_qwenpaw_agent` [src/qwenpaw/cli/acp_cmd.py:40-47]() [src/qwenpaw/cli/acp_cmd.py:117-127](). Furthermore, the `Workspace` class can route requests directly to a `HarnessRuntime` if an agent specifies an external backend (e.g., Codex or Qoder), bypassing the standard QwenPaw agent loop while maintaining cron and session context [tests/unit/harnesses/test_workspace_routing.py:38-125]().

Sources: [src/qwenpaw/cli/acp_cmd.py:40-47](), [src/qwenpaw/cli/acp_cmd.py:117-127](), [tests/unit/harnesses/test_workspace_routing.py:38-125]()

### Delegation flow mapped to code entities

This diagram connects natural-language delegation to configuration, runtime, and harness components.

**Diagram: "External delegation concepts and implementation identifiers"**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Intent["Delegate work"]
        Choose["Choose configured runner"]
        Approval["Review or answer permission request"]
        Result["Read runner status and output"]
    end
    subgraph "Code Entity Space"
        Tool["delegate_external_agent"]
        Config["load_agent_config"]
        Available["_get_available_acp_runners"]
        Service["_get_acp_service"]
        State["_RunnerState"]
        Key["_task_key"]
        Client["ACPHostedClient"]
        Adapter["ACPPermissionAdapter"]
        HarnessRuntime["HarnessRuntime"]
        Workspace["Workspace.stream_query"]
    end
    Intent --> Tool
    Tool --> Config --> Available
    Tool --> Service
    Tool --> Key --> State
    Service --> Client
    Client --> Adapter
    Approval --> Tool
    State --> Result
    Workspace -- "backend config" --> HarnessRuntime
    HarnessRuntime -- "delegated request" --> Client
```

Sources: [src/qwenpaw/agents/tools/delegate_external_agent.py:71-189](), [src/qwenpaw/agents/acp/client.py:26-80]()

---

## Background Runs & `TaskTracker`

### Run state and lifecycle

`TaskTracker` manages per-agent run states (`_RunState`), mapping `run_key` to tasks, subscriber queues, buffered events, and timestamps under an `asyncio.Lock` [src/qwenpaw/app/task_tracker.py:1-6]() [src/qwenpaw/app/task_tracker.py:40-66](). It supports global status views, active key listing, and snapshot filtering [src/qwenpaw/app/task_tracker.py:68-152]().

Sources: [src/qwenpaw/app/task_tracker.py:1-66](), [src/qwenpaw/app/task_tracker.py:68-152]()

### Streaming, reconnect, and cancellation

`TaskTracker.attach` links a subscriber to an active run, prefilling its queue with buffered events followed by `REPLAY_END_SSE` to signal live streaming [src/qwenpaw/app/task_tracker.py:34-37]() [src/qwenpaw/app/task_tracker.py:195-206](). Waiting primitives like `wait_tasks_done` and `wait_all_done` monitor execution lifecycles [src/qwenpaw/app/task_tracker.py:139-193]().

Sources: [src/qwenpaw/app/task_tracker.py:34-37](), [src/qwenpaw/app/task_tracker.py:139-206]()

### Background-run flow mapped to code entities

This diagram maps run tracking concepts to `TaskTracker` entities.

**Diagram: "Run streaming and reconnect identifiers"**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Chat["Chat run"]
        Stream["Receive live events"]
        Reconnect["Reconnect to active run"]
        Status["Check running or idle"]
    end
    subgraph "Code Entity Space"
        Tracker["TaskTracker"]
        RunKey["run_key"]
        State["_RunState"]
        Buffer["buffer"]
        Queue["asyncio.Queue subscriber"]
        Attach["TaskTracker.attach"]
        StatusMethod["TaskTracker.get_status"]
        Replay["REPLAY_END_SSE"]
    end
    Chat --> Tracker
    Tracker --> RunKey --> State
    State --> Buffer
    State --> Queue --> Stream
    Reconnect --> Attach --> Buffer
    Attach --> Replay
    Status --> StatusMethod --> State
```

Sources: [src/qwenpaw/app/task_tracker.py:34-66](), [src/qwenpaw/app/task_tracker.py:68-78](), [src/qwenpaw/app/task_tracker.py:195-206]()

---

# Page: Coding Mode & LSP Integration

# Coding Mode & LSP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/git.ts](console/src/api/modules/git.ts)
- [console/src/components/ProjectSelectModal/index.module.less](console/src/components/ProjectSelectModal/index.module.less)
- [console/src/components/ProjectSelectModal/index.tsx](console/src/components/ProjectSelectModal/index.tsx)
- [console/src/features/files-workspace/FilesDrawer.test.tsx](console/src/features/files-workspace/FilesDrawer.test.tsx)
- [console/src/features/files-workspace/FilesDrawer.tsx](console/src/features/files-workspace/FilesDrawer.tsx)
- [console/src/features/files-workspace/FilesNavigator.interaction.test.tsx](console/src/features/files-workspace/FilesNavigator.interaction.test.tsx)
- [console/src/features/files-workspace/FilesNavigator.tsx](console/src/features/files-workspace/FilesNavigator.tsx)
- [console/src/features/files-workspace/FilesWorkspace.directory-confirmation.test.tsx](console/src/features/files-workspace/FilesWorkspace.directory-confirmation.test.tsx)
- [console/src/features/files-workspace/FilesWorkspace.module.less](console/src/features/files-workspace/FilesWorkspace.module.less)
- [console/src/features/files-workspace/FilesWorkspace.test.tsx](console/src/features/files-workspace/FilesWorkspace.test.tsx)
- [console/src/features/files-workspace/FilesWorkspace.tsx](console/src/features/files-workspace/FilesWorkspace.tsx)
- [console/src/features/files-workspace/useDirectoryListing.test.tsx](console/src/features/files-workspace/useDirectoryListing.test.tsx)
- [console/src/features/files-workspace/useDirectoryListing.ts](console/src/features/files-workspace/useDirectoryListing.ts)
- [console/src/features/project-directory/SessionProjectDirectory.test.tsx](console/src/features/project-directory/SessionProjectDirectory.test.tsx)
- [console/src/features/project-directory/SessionProjectDirectory.tsx](console/src/features/project-directory/SessionProjectDirectory.tsx)
- [console/src/features/project-directory/loadSessionProjectDirs.test.ts](console/src/features/project-directory/loadSessionProjectDirs.test.ts)
- [console/src/features/project-directory/loadSessionProjectDirs.ts](console/src/features/project-directory/loadSessionProjectDirs.ts)
- [console/src/features/project-directory/projectDirectoryChangeEvent.ts](console/src/features/project-directory/projectDirectoryChangeEvent.ts)
- [console/src/pages/Chat/chatRunLifecycle.test.ts](console/src/pages/Chat/chatRunLifecycle.test.ts)
- [console/src/pages/Coding/FilePreview.module.less](console/src/pages/Coding/FilePreview.module.less)
- [console/src/pages/Coding/FilePreview.test.tsx](console/src/pages/Coding/FilePreview.test.tsx)
- [console/src/pages/Coding/FilePreview.tsx](console/src/pages/Coding/FilePreview.tsx)
- [console/src/pages/Coding/GitPanel.module.less](console/src/pages/Coding/GitPanel.module.less)
- [console/src/pages/Coding/TabbedEditor.module.less](console/src/pages/Coding/TabbedEditor.module.less)
- [console/src/pages/Coding/TabbedEditor.test.tsx](console/src/pages/Coding/TabbedEditor.test.tsx)
- [console/src/pages/Coding/TabbedEditor.tsx](console/src/pages/Coding/TabbedEditor.tsx)
- [console/src/pages/Coding/markdownFileReferences.ts](console/src/pages/Coding/markdownFileReferences.ts)
- [console/src/styles/form-override.css](console/src/styles/form-override.css)

</details>



## Purpose and scope

This page covers the Coding Mode and coding-workspace areas represented in the codebase: multi-file editing via `TabbedEditor` [console/src/pages/Coding/TabbedEditor.tsx:1-12](), file navigation and tree management via `FilesNavigator` [console/src/features/files-workspace/FilesNavigator.tsx:1-50](), rich media previews via `FilePreview` [console/src/pages/Coding/FilePreview.tsx:1-12](), project directory binding via `SessionProjectDirectory` [console/src/features/project-directory/SessionProjectDirectory.tsx:85-119](), and persistence of editor tabs and pending diffs through `useCodingTabsStore`.

Sources: `console/src/pages/Coding/TabbedEditor.tsx`, `console/src/features/files-workspace/FilesNavigator.tsx`, `console/src/pages/Coding/FilePreview.tsx`, `console/src/features/project-directory/SessionProjectDirectory.tsx`

---

## Coding Mode and project context

The coding mode subsystem integrates project directories, session overrides (`projectDirOverride`), and chat contexts to scope file operations [console/src/pages/Coding/TabbedEditor.tsx:68-90](). The `SessionProjectDirectory` component manages binding single or multiple project directories (`ProjectDirEntry`) to agents or sessions, supporting browsing, creation, and recent project switching [console/src/features/project-directory/SessionProjectDirectory.tsx:85-119]().

### Natural-language requests mapped to coding UI entities

This diagram connects user-visible editing actions to the concrete UI entities and API modules visible in the codebase.

**Diagram: "IntentToEditorEntities"**

```mermaid
flowchart LR
    UserIntent["OpenOrEditAProjectFile"] --> FilesNavigator["FilesNavigator"]
    FilesNavigator --> FileTarget["FileTarget"]
    FileTarget --> FilesDrawer["FilesDrawer"]
    FilesDrawer --> WorkspaceApi["workspaceApi"]
    WorkspaceApi --> EditorTab["EditorTab"]
    EditorTab --> TabbedEditor["TabbedEditor"]
    TabbedEditor --> Monaco["MonacoEditorOrDiffEditor"]
    UserIntent2["InsertFileReferenceInChat"] --> InsertFileReference["insertFileReference"]
    InsertFileReference --> ChatTextarea["ChatComposerTextarea"]
```

Sources: `console/src/features/files-workspace/FilesNavigator.tsx`, `console/src/features/files-workspace/FilesDrawer.tsx`, `console/src/pages/Coding/TabbedEditor.tsx`

---

## LSP and AST search

Static analysis and parsing operate via Python's `ast` module within worker execution boundaries [src/qwenpaw/modes/coding/_worker.py:124-140](). The frontend code editor utilizes Monaco models per path to maintain undo history and cursor states across tab switches [console/src/pages/Coding/TabbedEditor.tsx:2-6](). Language server protocol (LSP) integrations provide code intelligence, completions, and diagnostics to the editor environment.

Sources: `src/qwenpaw/modes/coding/_worker.py`, `console/src/pages/Coding/TabbedEditor.tsx`

---

## Git router and repository management

Repository state, branch inspection, and version control operations are managed via the git API modules (`console/src/api/modules/git.ts`) and displayed through git panels (`GitPanel.module.less`), enabling staging changes, viewing commits, and handling git workflows.

Sources: `console/src/pages/Coding/GitPanel.module.less`, `console/src/api/modules/git.ts`

---

## Project TODO tracking

Project-level task tracking handles structured task lists across workspace directories, integrating with project files and workspace navigation.

Sources: `console/src/features/files-workspace/FilesNavigator.tsx`

---

## Coding page UI and file workspaces

`FilesWorkspace` coordinates active tabs, git panel activity, and directory listing revisions [console/src/features/files-workspace/FilesWorkspace.tsx:115-136](). `TabbedEditor` supports multi-file Monaco tabs with dirty state tracking, inline diff views with per-hunk Keep/Undo controls (`applyKeepHunk`, `applyUndoHunk`), and file preview modes [console/src/pages/Coding/TabbedEditor.tsx:1-12,112-179]().

### File preview behavior

`FilePreview` classifies image, PDF, Markdown, HTML, and CSV files by extension using `getPreviewType` and `isPreviewable` [console/src/pages/Coding/FilePreview.tsx:54-74](). For binary assets, `useAuthBlobUrl` fetches a download URL with authentication headers and manages object URL creation and cleanup via `URL.revokeObjectURL` [console/src/pages/Coding/FilePreview.tsx:113-174](). Markdown files support relative link resolution via `resolveMarkdownFilePath` [console/src/pages/Coding/markdownFileReferences.ts:2-27]().

**Diagram: "FileSelectionToEditorRendering"**

```mermaid
flowchart TD
    UserAction["SelectAFile"] --> FilesNavigator["FilesNavigator"]
    FilesNavigator --> FileTarget["FileTarget"]
    FileTarget --> FilesDrawer["FilesDrawer"]
    FilesDrawer --> WorkspaceApiMeta["workspaceApi.getFileMetadata"]
    WorkspaceApiMeta --> PreviewKind{"preview_kind"}
    PreviewKind -->|"text_or_csv"| LoadText["workspaceApi.loadFileText"]
    PreviewKind -->|"binary_or_media"| BinaryPreview["FilePreviewOrDownload"]
    LoadText --> TabbedEditor["TabbedEditor"]
    TabbedEditor --> Monaco["MonacoEditor"]
    TabbedEditor --> DiffEditor["DiffEditorForPendingChanges"]
    BinaryPreview --> ImagePreview["ImagePreview"]
    BinaryPreview --> PdfPreview["PdfPreview"]
    BinaryPreview --> MarkdownPreview["MarkdownPreview"]
    BinaryPreview --> HtmlPreview["HtmlPreview"]
    BinaryPreview --> CsvPreview["CsvPreview"]
```

Sources: `console/src/features/files-workspace/FilesNavigator.tsx`, `console/src/features/files-workspace/FilesDrawer.tsx`, `console/src/pages/Coding/TabbedEditor.tsx`, `console/src/pages/Coding/FilePreview.tsx`

### Review intent to editor state

```mermaid
flowchart LR
    ReviewIntent["ReviewAgentChanges"] --> PendingDiff["PendingDiff"]
    PendingDiff --> DiffsByAgent["diffsByAgent"]
    DiffsByAgent --> UseDiffsForScope["useDiffsForScope"]
    EditorTab["EditorTab"] --> TabsByAgent["tabsByAgent"]
    TabsByAgent --> TabbedEditor["TabbedEditor"]
    TabbedEditor --> DiffEditor["DiffEditor"]
    DiffEditor --> ApplyKeepHunk["applyKeepHunk"]
    DiffEditor --> ApplyUndoHunk["applyUndoHunk"]
    ApplyKeepHunk --> ResolveDiff["resolveDiff"]
    ApplyUndoHunk --> ResolveDiff
```

Sources: `console/src/pages/Coding/TabbedEditor.tsx`

---

## Coding tab state and persistence

`useCodingTabsStore` is a Zustand store that tracks tabs, active tabs, and diffs by scope. Its persistence layer splits storage between agent and session ownership, persisting path metadata and reloading content through workspace APIs upon hydration.

Sources: `console/src/stores/codingTabsStore.ts`

---

## Checkpoints and conversation restore

The checkpoints system captures conversation snapshots, file states, and execution context, allowing users to restore previous conversation branches and workspace modifications.

Sources: `console/src/stores/codingTabsStore.ts`

---

## Key code entities

| Code entity | Role visible in supplied excerpts | Source |
|---|---|---|
| `TabbedEditor` | Multi-file Monaco editor component with tab, save, preview, and pending-diff support. | [console/src/pages/Coding/TabbedEditor.tsx:1-12]() |
| `FilesNavigator` | Tree navigation component supporting drag-and-drop, directory entry selection, and workspace roots. | [console/src/features/files-workspace/FilesNavigator.tsx:1-60]() |
| `FilesDrawer` | Drawer container for file preview or workspace views with authenticated loading and cancellation. | [console/src/features/files-workspace/FilesDrawer.tsx:71-91]() |
| `FilePreview` | Component rendering non-code files (images, PDFs, markdown, HTML, CSV) with auth blob loading. | [console/src/pages/Coding/FilePreview.tsx:1-12]() |
| `SessionProjectDirectory` | Panel component for browsing, adding, and managing session/agent project directories. | [console/src/features/project-directory/SessionProjectDirectory.tsx:85-119]() |
| `applyKeepHunk` | Updates the pending-diff original baseline with a selected modified hunk. | [console/src/pages/Coding/TabbedEditor.tsx:112-157]() |
| `applyUndoHunk` | Replaces a selected modified hunk with its original content. | [console/src/pages/Coding/TabbedEditor.tsx:159-179]() |
| `useAuthBlobUrl` | Custom hook fetching authenticated binary content and managing object URL lifecycle. | [console/src/pages/Coding/FilePreview.tsx:113-174]() |

Sources: `console/src/pages/Coding/TabbedEditor.tsx`, `console/src/features/files-workspace/FilesNavigator.tsx`, `console/src/features/files-workspace/FilesDrawer.tsx`, `console/src/pages/Coding/FilePreview.tsx`, `console/src/features/project-directory/SessionProjectDirectory.tsx`

---

# Page: Skills & Tools

# Skills & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/skill.ts](console/src/api/modules/skill.ts)
- [console/src/api/types/skill.ts](console/src/api/types/skill.ts)
- [console/src/components/Chat/ToolCards/cards/GenericToolCard.tsx](console/src/components/Chat/ToolCards/cards/GenericToolCard.tsx)
- [console/src/components/Chat/ToolCards/cards/SetTimezoneCard.tsx](console/src/components/Chat/ToolCards/cards/SetTimezoneCard.tsx)
- [console/src/components/Chat/ToolCards/cards/index.ts](console/src/components/Chat/ToolCards/cards/index.ts)
- [console/src/pages/Agent/Skills/components/ImportHubModal.module.less](console/src/pages/Agent/Skills/components/ImportHubModal.module.less)
- [console/src/pages/Agent/Skills/components/ImportHubModal.tsx](console/src/pages/Agent/Skills/components/ImportHubModal.tsx)
- [console/src/pages/Agent/Skills/components/SkillCard.tsx](console/src/pages/Agent/Skills/components/SkillCard.tsx)
- [console/src/pages/Agent/Skills/components/index.ts](console/src/pages/Agent/Skills/components/index.ts)
- [console/src/pages/Agent/Skills/index.module.less](console/src/pages/Agent/Skills/index.module.less)
- [console/src/pages/Agent/Skills/index.tsx](console/src/pages/Agent/Skills/index.tsx)
- [console/src/pages/Agent/Skills/useSkills.ts](console/src/pages/Agent/Skills/useSkills.ts)
- [console/src/pages/Settings/SkillPool/index.tsx](console/src/pages/Settings/SkillPool/index.tsx)
- [console/src/pages/Settings/SkillPool/useSkillPool.tsx](console/src/pages/Settings/SkillPool/useSkillPool.tsx)
- [console/src/styles/layout.css](console/src/styles/layout.css)
- [src/qwenpaw/agents/skill_system/__init__.py](src/qwenpaw/agents/skill_system/__init__.py)
- [src/qwenpaw/agents/skill_system/hub.py](src/qwenpaw/agents/skill_system/hub.py)
- [src/qwenpaw/agents/skill_system/pool_service.py](src/qwenpaw/agents/skill_system/pool_service.py)
- [src/qwenpaw/agents/skill_system/registry.py](src/qwenpaw/agents/skill_system/registry.py)
- [src/qwenpaw/agents/skill_system/store.py](src/qwenpaw/agents/skill_system/store.py)
- [src/qwenpaw/agents/skill_system/workspace_service.py](src/qwenpaw/agents/skill_system/workspace_service.py)
- [src/qwenpaw/agents/tools/__init__.py](src/qwenpaw/agents/tools/__init__.py)
- [src/qwenpaw/agents/tools/desktop_screenshot.py](src/qwenpaw/agents/tools/desktop_screenshot.py)
- [src/qwenpaw/agents/tools/file_io.py](src/qwenpaw/agents/tools/file_io.py)
- [src/qwenpaw/agents/tools/run_tool_batch.py](src/qwenpaw/agents/tools/run_tool_batch.py)
- [src/qwenpaw/agents/tools/send_file.py](src/qwenpaw/agents/tools/send_file.py)
- [src/qwenpaw/agents/tools/utils.py](src/qwenpaw/agents/tools/utils.py)
- [src/qwenpaw/agents/tools/view_media.py](src/qwenpaw/agents/tools/view_media.py)
- [src/qwenpaw/agents/utils/image_freezing.py](src/qwenpaw/agents/utils/image_freezing.py)
- [src/qwenpaw/app/routers/skills.py](src/qwenpaw/app/routers/skills.py)
- [src/qwenpaw/browser/control_link/cdp_verbs.py](src/qwenpaw/browser/control_link/cdp_verbs.py)
- [src/qwenpaw/config/context.py](src/qwenpaw/config/context.py)
- [src/qwenpaw/market/providers/clawhub.py](src/qwenpaw/market/providers/clawhub.py)
- [tests/unit/agents/skill_system/test_hub.py](tests/unit/agents/skill_system/test_hub.py)
- [tests/unit/agents/skill_system/test_pool_skill_lifecycle.py](tests/unit/agents/skill_system/test_pool_skill_lifecycle.py)
- [tests/unit/agents/skill_system/test_store_gap_paths.py](tests/unit/agents/skill_system/test_store_gap_paths.py)
- [tests/unit/agents/tools/test_desktop_screenshot.py](tests/unit/agents/tools/test_desktop_screenshot.py)
- [tests/unit/agents/tools/test_file_io.py](tests/unit/agents/tools/test_file_io.py)
- [tests/unit/agents/tools/test_view_media.py](tests/unit/agents/tools/test_view_media.py)
- [tests/unit/app/routers/test_skills_router_mutations.py](tests/unit/app/routers/test_skills_router_mutations.py)
- [tests/unit/app/routers/test_skills_router_pool_ops.py](tests/unit/app/routers/test_skills_router_pool_ops.py)
- [tests/unit/channels/test_mattermost.py](tests/unit/channels/test_mattermost.py)
- [tests/unit/channels/test_wecom.py](tests/unit/channels/test_wecom.py)
- [tests/unit/providers/test_openai_tool_schema_compat.py](tests/unit/providers/test_openai_tool_schema_compat.py)

</details>



## Purpose and scope

This page maps QwenPaw’s skill-management layers and tool-facing Console features at a high level. Skills can come from packaged capabilities, the shared skill pool, imports, or user-created files; the Console also exposes controls for tools and MCP clients. Detailed lifecycle and implementation information is covered by the child pages below. [website/public/docs/skills.en.md:3-16](), [website/public/docs/console.en.md:6-24]()

Sources: [website/public/docs/skills.en.md:3-16](), [website/public/docs/console.en.md:6-24]()

---

## Overview

QwenPaw separates reusable skills from the copies used by individual workspaces. The shared pool is stored under `skill_pool/`; workspace skills are stored under each agent’s `workspaces/{agent_id}/skills/` directory via `get_workspace_skills_dir` [src/qwenpaw/agents/skill_system/store.py:97-108](). A skill directory contains `SKILL.md`; the storage layer also provides helpers for resolving pool and workspace skill paths [website/public/docs/skills.en.md:20-48](), [src/qwenpaw/agents/skill_system/store.py:90-113]().

The Console exposes these concepts through agent-scoped Skills (`SkillsPage`) and shared Skill Pool pages (`SkillPoolPage`) [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Settings/SkillPool/index.tsx:32-50](). The workspace page includes skill creation, editing, enable/disable, imports, and pool-transfer actions via `skillApi` [console/src/pages/Agent/Skills/index.tsx:172-209](), [console/src/api/modules/skill.ts:127-137](); the pool page provides pool browsing, built-in imports, and broadcasting. The backend’s `/skills` router (`router` in `src/qwenpaw/app/routers/skills.py`) groups workspace and pool APIs [src/qwenpaw/app/routers/skills.py:1-3](), [src/qwenpaw/app/routers/skills.py:76-76]().

Sources: [website/public/docs/skills.en.md:20-48](), [src/qwenpaw/agents/skill_system/store.py:90-113](), [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Agent/Skills/index.tsx:172-209](), [console/src/pages/Settings/SkillPool/index.tsx:32-50](), [src/qwenpaw/app/routers/skills.py:1-3](), [src/qwenpaw/app/routers/skills.py:76-76](), [console/src/api/modules/skill.ts:127-137]()

### Natural-language intent and skill storage

The diagram connects user-facing skill concepts to the storage and API entities named in the codebase, showing how `SkillsPage` interacts with `skillApi.listSkills` and the backend `router` (`/skills`).

**Diagram: Skill management concepts mapped to code entities**

```mermaid
graph TD
  Request["Natural-language request"]
  SkillConcept["Skill: SKILL.md"]
  SkillsPage["SkillsPage"]
  skillApi["skillApi.listSkills"]
  SkillsRouter["router prefix /skills"]
  SkillService["SkillService"]
  WorkspacePath["get_workspace_skills_dir"]
  PoolPath["get_skill_pool_dir"]
  PoolPage["SkillPoolPage"]

  Request --> SkillConcept
  SkillConcept --> SkillsPage
  SkillsPage --> skillApi
  skillApi --> SkillsRouter
  SkillsRouter --> SkillService
  SkillService --> WorkspacePath
  SkillService --> PoolPath
  PoolPage --> SkillsRouter
```

Sources: [website/public/docs/skills.en.md:20-28](), [console/src/pages/Agent/Skills/index.tsx:26-26](), [console/src/api/modules/skill.ts:127-137](), [src/qwenpaw/app/routers/skills.py:76-76](), [src/qwenpaw/agents/skill_system/store.py:90-113](), [console/src/pages/Settings/SkillPool/index.tsx:32-35]()

### Natural-language capabilities and Console tool controls

Skills and tools are distinct Console management concerns: the documentation lists skill enable/import operations, tool toggles (such as `read_file` in `src/qwenpaw/agents/tools/file_io.py`), and MCP-client management [website/public/docs/console.en.md:6-24](), [src/qwenpaw/agents/tools/file_io.py:128-132]().

**Diagram: Capability concepts mapped to documented Console entities**

```mermaid
graph LR
  Intent["Natural-language intent"]
  Skill["Skill"]
  Tool["read_file"]
  MCP["MCP client"]
  WorkspaceSkills["Workspace Skills page"]
  Console["Console"]
  SkillsPage["SkillsPage"]
  skillApi["skillApi"]
  SkillsRouter["router /skills"]

  Intent --> Skill
  Intent --> Tool
  Tool --> MCP
  Skill --> WorkspaceSkills
  WorkspaceSkills --> SkillsPage
  SkillsPage --> skillApi
  skillApi --> SkillsRouter
  Tool --> Console
  MCP --> Console
```

Sources: [website/public/docs/console.en.md:6-24](), [console/src/pages/Agent/Skills/index.tsx:26-26](), [console/src/api/modules/skill.ts:127-137](), [src/qwenpaw/app/routers/skills.py:76-76](), [src/qwenpaw/agents/tools/file_io.py:128-132]()

---

## 3.1 Skill Management (Agent Workspace)

Workspace skills are per-agent runtime copies. The Console’s `SkillsPage` uses `useSkillsPage` and exposes lifecycle actions such as create, edit, enable/disable, delete, upload, and Hub import [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Agent/Skills/index.tsx:172-209](). For details, see [Skill Management (Agent Workspace)](#3.1). [website/public/docs/skills.en.md:24-28]()

Sources: [website/public/docs/skills.en.md:24-28](), [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Agent/Skills/index.tsx:172-209]()

## 3.2 Skill Pool

The Skill Pool managed by `SkillPoolService` is the shared source for reusable skills [src/qwenpaw/agents/skill_system/pool_service.py:135-155](); a workspace uses a local copy rather than executing a pool entry directly. The pool UI (`SkillPoolPage`) and `/skills` backend support pool operations, including built-in imports and broadcasting [console/src/pages/Settings/SkillPool/index.tsx:32-50](), [src/qwenpaw/app/routers/skills.py:1-3](). For details, see [Skill Pool](#3.2). [website/public/docs/skills.en.md:20-28](), [website/public/docs/skills.en.md:52-63]()

Sources: [website/public/docs/skills.en.md:20-28](), [website/public/docs/skills.en.md:52-63](), [console/src/pages/Settings/SkillPool/index.tsx:32-50](), [src/qwenpaw/app/routers/skills.py:1-3](), [src/qwenpaw/agents/skill_system/pool_service.py:135-155]()

## 3.3 Built-in Tools & MCP Integration

The Console documentation identifies tool toggles and MCP-client management as supported features [website/public/docs/console.en.md:13-23](). Built-in tools like `read_file` utilize decorators such as `@tool_descriptor` [src/qwenpaw/agents/tools/file_io.py:114-132](). The initialization logic also supports environment configuration for tools [website/public/docs/cli.en.md:26-32](). For details, see [Built-in Tools & MCP Integration](#3.3). [website/public/docs/console.en.md:13-23](), [website/public/docs/cli.en.md:26-32](), [src/qwenpaw/agents/tools/file_io.py:114-132]()

Sources: [website/public/docs/console.en.md:13-23](), [website/public/docs/cli.en.md:26-32](), [src/qwenpaw/agents/tools/file_io.py:114-132]()

## 3.4 Tool Result Cards (Frontend)

Tool result cards are a separate frontend concern from skill storage and management. The Console chat and skill-management components render tool payloads, media previews, and adapter outputs [website/public/docs/console.en.md:26-28](). For details, see [Tool Result Cards (Frontend)](#3.4). [website/public/docs/console.en.md:26-28]()

Sources: [website/public/docs/console.en.md:26-28]()

## 3.5 Browser Automation Subsystem

The documented built-in `browser` skill uses the Unified Browser SDK (`browser_use`) and describes a perceive–act–verify workflow involving `control_link` CDP verbs and Playwright adapters [website/public/docs/skills.en.md:81-88](). For details, see [Browser Automation Subsystem](#3.5). [website/public/docs/skills.en.md:81-88]()

Sources: [website/public/docs/skills.en.md:81-88]()

---

For implementation and operational detail, see the child pages:

- [Skill Management (Agent Workspace)](#3.1) — Per-agent skill lifecycle, imports, conflict handling, security scanning, and `SkillsPage`.
- [Skill Pool](#3.2) — Shared skill repository, built-in imports, broadcasting, and pool management (`SkillPoolService`).
- [Built-in Tools & MCP Integration](#3.3) — Built-in tools (`read_file`), MCP configuration, Driver subsystem, and Tools settings.
- [Tool Result Cards (Frontend)](#3.4) — Tool-result card components and media previews.
- [Browser Automation Subsystem](#3.5) — `browser_use`, `control_link`, Playwright integration, and browser governance.

---

# Page: Skill Management (Agent Workspace)

# Skill Management (Agent Workspace)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/skill.ts](console/src/api/modules/skill.ts)
- [console/src/api/types/skill.ts](console/src/api/types/skill.ts)
- [console/src/pages/Agent/Skills/components/ImportHubModal.module.less](console/src/pages/Agent/Skills/components/ImportHubModal.module.less)
- [console/src/pages/Agent/Skills/components/ImportHubModal.tsx](console/src/pages/Agent/Skills/components/ImportHubModal.tsx)
- [console/src/pages/Agent/Skills/components/SkillCard.tsx](console/src/pages/Agent/Skills/components/SkillCard.tsx)
- [console/src/pages/Agent/Skills/components/index.ts](console/src/pages/Agent/Skills/components/index.ts)
- [console/src/pages/Agent/Skills/index.module.less](console/src/pages/Agent/Skills/index.module.less)
- [console/src/pages/Agent/Skills/index.tsx](console/src/pages/Agent/Skills/index.tsx)
- [console/src/pages/Agent/Skills/useSkills.ts](console/src/pages/Agent/Skills/useSkills.ts)
- [console/src/pages/Settings/SkillPool/index.tsx](console/src/pages/Settings/SkillPool/index.tsx)
- [console/src/pages/Settings/SkillPool/useSkillPool.tsx](console/src/pages/Settings/SkillPool/useSkillPool.tsx)
- [console/src/styles/layout.css](console/src/styles/layout.css)
- [src/qwenpaw/agents/skill_system/__init__.py](src/qwenpaw/agents/skill_system/__init__.py)
- [src/qwenpaw/agents/skill_system/hub.py](src/qwenpaw/agents/skill_system/hub.py)
- [src/qwenpaw/agents/skill_system/pool_service.py](src/qwenpaw/agents/skill_system/pool_service.py)
- [src/qwenpaw/agents/skill_system/registry.py](src/qwenpaw/agents/skill_system/registry.py)
- [src/qwenpaw/agents/skill_system/store.py](src/qwenpaw/agents/skill_system/store.py)
- [src/qwenpaw/agents/skill_system/workspace_service.py](src/qwenpaw/agents/skill_system/workspace_service.py)
- [src/qwenpaw/agents/skills/make-skill-en/SKILL.md](src/qwenpaw/agents/skills/make-skill-en/SKILL.md)
- [src/qwenpaw/agents/skills/make-skill-en/scripts/native_cli.py](src/qwenpaw/agents/skills/make-skill-en/scripts/native_cli.py)
- [src/qwenpaw/agents/skills/make-skill-en/scripts/publish_skill.py](src/qwenpaw/agents/skills/make-skill-en/scripts/publish_skill.py)
- [src/qwenpaw/agents/skills/make-skill-en/scripts/validate_skill.py](src/qwenpaw/agents/skills/make-skill-en/scripts/validate_skill.py)
- [src/qwenpaw/agents/skills/make-skill-zh/SKILL.md](src/qwenpaw/agents/skills/make-skill-zh/SKILL.md)
- [src/qwenpaw/agents/skills/make-skill-zh/scripts/native_cli.py](src/qwenpaw/agents/skills/make-skill-zh/scripts/native_cli.py)
- [src/qwenpaw/agents/skills/make-skill-zh/scripts/publish_skill.py](src/qwenpaw/agents/skills/make-skill-zh/scripts/publish_skill.py)
- [src/qwenpaw/agents/skills/make-skill-zh/scripts/validate_skill.py](src/qwenpaw/agents/skills/make-skill-zh/scripts/validate_skill.py)
- [src/qwenpaw/app/routers/skills.py](src/qwenpaw/app/routers/skills.py)
- [src/qwenpaw/market/providers/clawhub.py](src/qwenpaw/market/providers/clawhub.py)
- [tests/unit/agents/skill_system/test_hub.py](tests/unit/agents/skill_system/test_hub.py)
- [tests/unit/agents/skill_system/test_pool_skill_lifecycle.py](tests/unit/agents/skill_system/test_pool_skill_lifecycle.py)
- [tests/unit/agents/skill_system/test_store_gap_paths.py](tests/unit/agents/skill_system/test_store_gap_paths.py)
- [tests/unit/app/routers/test_skills_router_mutations.py](tests/unit/app/routers/test_skills_router_mutations.py)
- [tests/unit/app/routers/test_skills_router_pool_ops.py](tests/unit/app/routers/test_skills_router_pool_ops.py)
- [tests/unit/cli/test_skills_cmd.py](tests/unit/cli/test_skills_cmd.py)

</details>



## Purpose and scope

This page describes the per-agent skill workspace lifecycle: storage, create and upload entry points, enable/disable controls, Hub import, conflict handling, security scanning, and the `SkillsPage` UI. It distinguishes workspace skills from the shared skill pool, which is a separate subsystem. 

Sources: [src/qwenpaw/agents/skill_system/store.py:90-113](), [src/qwenpaw/agents/skill_system/pool_service.py:135-155](), [console/src/pages/Agent/Skills/index.tsx:26-89]()

---

## 1. Skill Lifecycle & Key Implementation Details

### 1.1 Skill Layers: Pool vs Workspace

QwenPaw has distinct storage locations for shared pool skills and workspace skills:

| Layer | Location and purpose |
|---|---|
| Shared skill pool | `get_skill_pool_dir()` returns `WORKING_DIR/skill_pool`; `get_pool_skill_manifest_path()` identifies its `skill.json` manifest. The pool is intended for reuse across workspaces. |
| Workspace skill source | `get_workspace_skills_dir(workspace_dir)` prefers `workspace_dir/skills`, and migrates the legacy `workspace_dir/skill` directory when possible. |
| Workspace manifest | `get_workspace_skill_manifest_path(workspace_dir)` returns `workspace_dir/skill.json`. |

`SkillPoolService` manages reusable pool skills, including creating pool-native skills, importing ZIPs, synchronizing packaged built-ins, and transferring skills between pool and workspaces. Workspace-local operations are represented in the backend API by the imported `SkillService`; the router imports it alongside `SkillPoolService`. 

Sources: [src/qwenpaw/agents/skill_system/store.py:90-114](), [src/qwenpaw/agents/skill_system/pool_service.py:135-155](), [src/qwenpaw/app/routers/skills.py:35-40]()

### 1.2 Backend Service Architecture

The `/skills` router is the API boundary for workspace and pool skill operations. It imports `SkillService`, `SkillPoolService`, Hub helpers, registry functions, and store helpers, and defines an `APIRouter` with the `/skills` prefix. 

| Backend entity | Role evidenced in the supplied implementation |
|---|---|
| `SkillService` | Workspace lifecycle service imported by the router and by the Hub module. |
| `SkillPoolService` | Shared pool lifecycle service. Its documented responsibilities include creating pool skills, ZIP imports, built-in synchronization, and workspace transfers. |
| `store.py` helpers | Resolve workspace and pool paths, read and write manifests, stage skill directories, validate content, detect conflicts, and invoke scanning. |
| Hub helpers | Search and install external skills. The router imports `search_hub_skills`, `import_pool_skill_from_hub`, and `install_skill_from_hub`. |

The router also imports `schedule_agent_reload`, indicating that agent reload scheduling is available to its skill operations.

Sources: [src/qwenpaw/app/routers/skills.py:29-76](), [src/qwenpaw/agents/skill_system/hub.py:34-44](), [src/qwenpaw/agents/skill_system/pool_service.py:25-59](), [src/qwenpaw/agents/skill_system/pool_service.py:135-155]()

### 1.3 Frontend Skill Management via `useSkills` Hook

`SkillsPage` obtains its state and action handlers from `useSkillsPage()`. The supplied `useSkills` hook implements agent-scoped loading and mutation ownership, and the page composes the UI around that state. 

- **Agent-scoped loading:** `loadSkillsForAgent` checks the requested agent against the current selection, increments a request generation, and discards stale results. It can either call `api.listSkills` or force a refresh through `api.refreshSkills`.
- **Provider skill discovery:** When a selected backend is not `qwenpaw` and supports provider skill discovery, the hook calls `harnessApi.listSkills`; discovery failures are handled separately from workspace skill loading.
- **Mutation ownership:** A mutation token records the agent ID and generation. Ownership checks prevent an operation started for one agent from being treated as current after selection or request state changes.
- **Security feedback:** `handleError` delegates scan failures to `handleScanError`; `checkScanWarnings` uses the shared warning helper and checks that the mutation still belongs to the active owner.
- **API cache:** `skillApi.listSkills` caches list responses for 30 seconds and can attach `X-Agent-Id`; `invalidateSkillCache` supports targeted invalidation by agent, workspace summary, or pool.

Sources: [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Agent/Skills/useSkills.ts:33-50](), [console/src/pages/Agent/Skills/useSkills.ts:78-115](), [console/src/pages/Agent/Skills/useSkills.ts:117-177](), [console/src/api/modules/skill.ts:20-73](), [console/src/api/modules/skill.ts:127-138]()

---

## 2. Storage Layout and Conflict Resolution Details

### 2.1 Directory Structure

The store helpers establish the workspace and pool paths. The workspace root itself is supplied to `get_workspace_skills_dir` and `get_workspace_skill_manifest_path`.

```text
WORKING_DIR/
  skill_pool/
    skill.json
    <skill_name>/
      SKILL.md

<workspace_dir>/
  skill.json
  skills/
    <skill_name>/
      SKILL.md
```

The pool path and manifest are resolved by `get_skill_pool_dir` and `get_pool_skill_manifest_path`; the workspace skills directory and manifest are resolved by `get_workspace_skills_dir` and `get_workspace_skill_manifest_path`. The `skills` directory is preferred; if only the legacy `skill` directory exists, the helper attempts to rename it and falls back to the legacy path if that rename fails.

`get_extra_skill_dirs()` loads configured `skill_paths`, excludes the primary pool, ignores invalid or nonexistent directories, and `get_skill_pool_dirs()` returns the primary pool followed by those extra roots.

Sources: [src/qwenpaw/agents/skill_system/store.py:90-114](), [src/qwenpaw/agents/skill_system/store.py:137-165]()

### 2.2 Conflict Resolution

Conflict handling is represented by shared store helpers and structured Hub responses:

1. The Hub helper `_build_hub_conflict(name)` creates a conflict object with `reason: "conflict"`, the existing skill name, and a suggested name from `suggest_conflict_name(name)`. It also includes a `conflicts` array and a human-readable message.
2. The Hub module imports `suggest_conflict_name` from the store module, so Hub installation uses the same name-suggestion helper as other skill operations.
3. On the frontend, `SkillActionResult` can represent a failed action with `suggested_name`, `skill_name`, or a list of conflicts.
4. `SkillsPage` obtains `conflictRenameModal` from its page hook and renders the skill-management UI around the corresponding action handlers.

Sources: [src/qwenpaw/agents/skill_system/hub.py:36-44](), [src/qwenpaw/agents/skill_system/hub.py:74-87](), [console/src/pages/Agent/Skills/useSkills.ts:22-31](), [console/src/pages/Agent/Skills/index.tsx:26-89]()

---

## 3. Security Scanning for Skills

The store imports `scan_skill_directory`, and `SkillPoolService` imports `scan_skill_dir_or_raise` as part of its skill lifecycle helpers. The pool service’s `create_skill` validates content, writes into a staged directory, scans the staged directory, and only then copies it to the target pool location.

The `/skills` router imports `SkillScanError` and defines `_scan_error_payload`, which produces a stable response structure containing `type`, `detail`, `skill_name`, `max_severity`, and `findings`.

On the frontend, `useSkills` routes errors through `handleScanError`; it also exposes a warning check that consults `api.getBlockedHistory` and `api.getSkillScanner`, guarded by mutation ownership.

Sources: [src/qwenpaw/agents/skill_system/store.py:24-33](), [src/qwenpaw/agents/skill_system/pool_service.py:25-59](), [src/qwenpaw/agents/skill_system/pool_service.py:176-205](), [src/qwenpaw/app/routers/skills.py:70-73](), [src/qwenpaw/app/routers/skills.py:209-224](), [console/src/pages/Agent/Skills/useSkills.ts:117-139]()

---

## 4. SkillsPage UI Components

`SkillsPage` is the agent workspace skills screen. It uses `useSkillsPage()` for skill state and actions, and derives enabled and disabled groups from `visibleSkills`.

### 4.1 Primary UI Components

| Component or area | Responsibility |
|---|---|
| `SkillsPage` | Composes the page header, action toolbar, Hub import modal, skills toolbar, and skill renderers. It presents loading and error states before the main page. |
| `HeaderActions` | Receives handlers for create, upload, Hub import, pool transfers, batch operations, refresh, and market navigation. |
| `ImportHubModal` | Receives open/importing state, cancel and confirm handlers, cancellation, and an external Hub hint. |
| `SkillListItem` | Receives each skill’s selection, edit, enable/disable, and delete callbacks from the shared list-item renderer. |
| `SkillCard` | Displays skill metadata and an enable switch; its switch and delete handlers stop event propagation, and the switch is disabled in batch mode. |
| `SkillDrawer` | Imported as a page component for drawer-based skill modifications. |

The page’s header opens the shared market with `target=workspace`, preserving the intended destination for workspace skill installs.

Sources: [console/src/pages/Agent/Skills/index.tsx:8-21](), [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Agent/Skills/index.tsx:91-107](), [console/src/pages/Agent/Skills/index.tsx:113-139](), [console/src/pages/Agent/Skills/index.tsx:141-209](), [console/src/pages/Agent/Skills/components/SkillCard.tsx:24-60](), [console/src/pages/Agent/Skills/components/SkillCard.tsx:147-175]()

### 4.2 UI Component Relationship Diagram

```mermaid
graph TD
  SkillsPage["SkillsPage:console/src/pages/Agent/Skills/index.tsx"] --> useSkillsPage["useSkillsPage"]
  SkillsPage --> PageHeader["PageHeader"]
  SkillsPage --> HeaderActions["HeaderActions"]
  SkillsPage --> ImportHubModal["ImportHubModal"]
  SkillsPage --> SkillsToolbar["SkillsToolbar"]
  SkillsPage --> SkillListItem["SkillListItem"]
  SkillsPage --> SkillDrawer["SkillDrawer"]
  SkillListItem --> SkillActions["handleEdit:toggleEnabled:handleDelete"]
  HeaderActions --> CreateUpload["handleCreate:handleUploadClick:handleFileChange"]
  HeaderActions --> HubImport["handleConfirmImport:cancelImport"]
  HeaderActions --> BatchActions["handleBatchEnable:handleBatchDisable:handleBatchDelete"]
  SkillCard["SkillCard"] --> EnableSwitch["onToggleEnabled"]
  SkillCard --> DeleteButton["onDelete"]
```

Sources: [console/src/pages/Agent/Skills/index.tsx:8-21](), [console/src/pages/Agent/Skills/index.tsx:65-89](), [console/src/pages/Agent/Skills/index.tsx:172-209](), [console/src/pages/Agent/Skills/components/SkillCard.tsx:39-60](), [console/src/pages/Agent/Skills/components/SkillCard.tsx:147-175]()

---

## 5. Bridging Natural Language Concepts to Code Entities

### 5.1 System Architecture Mapping

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    WorkspaceSkills["Per-agent workspace skills"]
    SharedPool["Reusable shared skill repository"]
    HubImport["External Hub search and installation"]
    SecurityReview["Skill security scan and findings"]
    SkillsScreen["Workspace skills management screen"]
  end

  subgraph "CodeEntitySpace"
    SkillsPage["SkillsPage:console/src/pages/Agent/Skills/index.tsx"]
    useSkills["useSkills:console/src/pages/Agent/Skills/useSkills.ts"]
    skillApi["skillApi:console/src/api/modules/skill.ts"]
    skillsRouter["router:src/qwenpaw/app/routers/skills.py"]
    SkillService["SkillService:src/qwenpaw/agents/skill_system/workspace_service.py"]
    SkillPoolService["SkillPoolService:src/qwenpaw/agents/skill_system/pool_service.py"]
    HubHelpers["search_hub_skills:src/qwenpaw/agents/skill_system/hub.py"]
    storeHelpers["get_workspace_skills_dir:src/qwenpaw/agents/skill_system/store.py"]
    scanner["scan_skill_directory:src/qwenpaw/security/skill_scanner.py"]
  end

  WorkspaceSkills --> SkillsPage
  SkillsScreen --> SkillsPage
  SkillsPage --> useSkills
  useSkills --> skillApi
  skillApi --> skillsRouter
  skillsRouter --> SkillService
  skillsRouter --> SkillPoolService
  skillsRouter --> HubHelpers
  SkillService --> storeHelpers
  SkillPoolService --> storeHelpers
  SecurityReview --> scanner
  skillsRouter --> scanner
  SharedPool --> SkillPoolService
  HubImport --> HubHelpers
```

Sources: [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Agent/Skills/useSkills.ts:141-184](), [console/src/api/modules/skill.ts:127-138](), [src/qwenpaw/app/routers/skills.py:29-76](), [src/qwenpaw/agents/skill_system/pool_service.py:135-155](), [src/qwenpaw/agents/skill_system/store.py:90-114](), [src/qwenpaw/agents/skill_system/store.py:24-33]()

### 5.2 Data Flow Diagram

```mermaid
sequenceDiagram
  participant Page as "SkillsPage"
  participant Hook as "useSkills"
  participant Api as "skillApi.listSkills"
  participant Request as "request"
  participant Router as "router:/skills"
  participant Service as "SkillService"
  participant Store as "workspace skill paths and manifest"

  Page->>Hook: "useSkillsPage state and handlers"
  Hook->>Api: "listSkills(agentId)"
  Api->>Request: "GET /skills with X-Agent-Id"
  Request->>Router: "workspace skill request"
  Router->>Service: "workspace lifecycle service"
  Service->>Store: "workspace skill storage"
  Store-->>Service: "skill data"
  Service-->>Router: "service result"
  Router-->>Request: "API response"
  Request-->>Api: "SkillSpec[]"
  Api-->>Hook: "agent-scoped list"
  Hook-->>Page: "skills and loading state"
```

Sources: [console/src/pages/Agent/Skills/index.tsx:26-89](), [console/src/pages/Agent/Skills/useSkills.ts:141-184](), [console/src/api/modules/skill.ts:127-138](), [src/qwenpaw/app/routers/skills.py:35-76](), [src/qwenpaw/agents/skill_system/store.py:97-114]()

---

# Page: Skill Pool

# Skill Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/skill.ts](console/src/api/modules/skill.ts)
- [console/src/api/types/skill.ts](console/src/api/types/skill.ts)
- [console/src/pages/Agent/Skills/components/ImportHubModal.module.less](console/src/pages/Agent/Skills/components/ImportHubModal.module.less)
- [console/src/pages/Agent/Skills/components/ImportHubModal.tsx](console/src/pages/Agent/Skills/components/ImportHubModal.tsx)
- [console/src/pages/Agent/Skills/components/SkillCard.tsx](console/src/pages/Agent/Skills/components/SkillCard.tsx)
- [console/src/pages/Agent/Skills/components/index.ts](console/src/pages/Agent/Skills/components/index.ts)
- [console/src/pages/Agent/Skills/index.module.less](console/src/pages/Agent/Skills/index.module.less)
- [console/src/pages/Agent/Skills/index.tsx](console/src/pages/Agent/Skills/index.tsx)
- [console/src/pages/Agent/Skills/useSkills.ts](console/src/pages/Agent/Skills/useSkills.ts)
- [console/src/pages/Settings/SkillPool/index.tsx](console/src/pages/Settings/SkillPool/index.tsx)
- [console/src/pages/Settings/SkillPool/useSkillPool.tsx](console/src/pages/Settings/SkillPool/useSkillPool.tsx)
- [console/src/styles/layout.css](console/src/styles/layout.css)
- [src/qwenpaw/agents/skill_system/__init__.py](src/qwenpaw/agents/skill_system/__init__.py)
- [src/qwenpaw/agents/skill_system/hub.py](src/qwenpaw/agents/skill_system/hub.py)
- [src/qwenpaw/agents/skill_system/pool_service.py](src/qwenpaw/agents/skill_system/pool_service.py)
- [src/qwenpaw/agents/skill_system/registry.py](src/qwenpaw/agents/skill_system/registry.py)
- [src/qwenpaw/agents/skill_system/store.py](src/qwenpaw/agents/skill_system/store.py)
- [src/qwenpaw/agents/skill_system/workspace_service.py](src/qwenpaw/agents/skill_system/workspace_service.py)
- [src/qwenpaw/app/routers/skills.py](src/qwenpaw/app/routers/skills.py)
- [src/qwenpaw/market/providers/clawhub.py](src/qwenpaw/market/providers/clawhub.py)
- [tests/unit/agents/skill_system/test_hub.py](tests/unit/agents/skill_system/test_hub.py)
- [tests/unit/agents/skill_system/test_pool_skill_lifecycle.py](tests/unit/agents/skill_system/test_pool_skill_lifecycle.py)
- [tests/unit/agents/skill_system/test_store_gap_paths.py](tests/unit/agents/skill_system/test_store_gap_paths.py)
- [tests/unit/app/routers/test_skills_router_mutations.py](tests/unit/app/routers/test_skills_router_mutations.py)
- [tests/unit/app/routers/test_skills_router_pool_ops.py](tests/unit/app/routers/test_skills_router_pool_ops.py)

</details>



## Purpose and Scope

The **Skill Pool** is QwenPaw’s local shared repository for reusable skills. It is distinct from agent workspace skills: pool skills are stored under the application’s working directory, while workspace skills have their own directory and manifest. This page covers the pool’s storage model, built-in imports, broadcasting, the Settings UI, and the backend service/API boundaries. [src/qwenpaw/agents/skill_system/store.py:90-113]()

Sources: `src/qwenpaw/agents/skill_system/store.py`

---

## Overview and Architecture

The pool spans a React page, an API client, a FastAPI router, and backend skill-system services. The Settings page delegates state and actions to `useSkillPool`; the API module exposes pool list and refresh operations; the router imports `SkillPoolService` and registry functions; and `SkillPoolService` uses store helpers to read and modify pool content and metadata. [console/src/pages/Settings/SkillPool/index.tsx:18-42]()[console/src/pages/Settings/SkillPool/useSkillPool.tsx:146-199]()[console/src/api/modules/skill.ts:127-170]()

| Layer | Main entities | Responsibility |
|---|---|---|
| UI | `SkillPoolPage`, `useSkillPool` | Render pool controls and hold pool-page state, including skill lists, workspaces, built-in notices, and download state. [console/src/pages/Settings/SkillPool/index.tsx:32-42]()[console/src/pages/Settings/SkillPool/useSkillPool.tsx:146-199]() |
| API client | `skillApi` | Make requests for `/skills/pool` and `/skills/pool/refresh`, with list caching and response-shape checks. [console/src/api/modules/skill.ts:127-170]()[console/src/api/modules/skill.ts:193-205]() |
| Router | `router` in `skills.py` | Compose skill-pool services, built-in registry functions, and store helpers into the `/skills` API module. |
| Pool service | `SkillPoolService` | Manage reusable pool skills and their lifecycle. |
| Store | `get_skill_pool_dir`, manifest and path helpers | Resolve pool and workspace storage locations and find skills across configured roots. [src/qwenpaw/agents/skill_system/store.py:90-185]() |

Sources: `console/src/pages/Settings/SkillPool/index.tsx`, `console/src/pages/Settings/SkillPool/useSkillPool.tsx`, `console/src/api/modules/skill.ts`, `src/qwenpaw/agents/skill_system/store.py`

### Directory Layout

The primary pool directory is `WORKING_DIR/skill_pool`. The pool manifest is `skill_pool/skill.json`; workspace skills are rooted at `<workspace_dir>/skills`, with the workspace manifest at `<workspace_dir>/skill.json`. [src/qwenpaw/agents/skill_system/store.py:90-113]()[src/qwenpaw/agents/skill_system/store.py:132-135]()

```text
WORKING_DIR/
└── skill_pool/
    ├── skill.json
    └── <skill_name>/
        └── SKILL.md

<workspace_dir>/
├── skill.json
└── skills/
    └── <skill_name>/
        └── SKILL.md
```

`get_workspace_skills_dir()` prefers `skills/`; if only the legacy `skill/` directory exists, it attempts to rename it to `skills/` and falls back to the legacy path if that rename fails. [src/qwenpaw/agents/skill_system/store.py:97-108]() The pool can also resolve skills from configured additional roots: `get_skill_pool_dirs()` returns the primary pool first, followed by existing extra roots, and `resolve_pool_skill_dir()` selects the first matching skill directory containing `SKILL.md`. [src/qwenpaw/agents/skill_system/store.py:137-185]()

Sources: `src/qwenpaw/agents/skill_system/store.py`

---

## Component Mapping: Natural Language to Code Entity Space

This diagram maps user-facing pool actions to the code entities shown in the supplied files. The API-to-router relationship is at the module boundary: the client requests pool endpoints, while `skills.py` defines the `/skills` router and imports the pool and registry dependencies. [console/src/pages/Settings/SkillPool/index.tsx:32-42]()[console/src/pages/Settings/SkillPool/index.tsx:64-97]()[console/src/pages/Settings/SkillPool/index.tsx:101-168]()[console/src/api/modules/skill.ts:153-170]()[console/src/api/modules/skill.ts:193-205]()

**Diagram: Skill Pool UI actions mapped to code entities**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Browse["Browse shared skills"]
        NL_Refresh["Refresh pool listing"]
        NL_Builtin["Import built-in skills"]
        NL_Broadcast["Broadcast selected skills"]
        NL_Create["Create or upload pool skill"]
    end

    subgraph "FrontendCodeEntities"
        Page["SkillPoolPage"]
        Hook["useSkillPool"]
        Progressive["useProgressiveRender"]
        ImportModal["ImportBuiltinModal"]
        BroadcastModal["BroadcastModal"]
        AddDropdown["AddSkillDropdown"]
    end

    subgraph "APIAndBackendCodeEntities"
        ApiList["skillApi.listSkillPoolSkills"]
        ApiRefresh["skillApi.refreshSkillPool"]
        Router["/skills router"]
        PoolService["SkillPoolService"]
        Registry["import_builtin_skills"]
        Store["get_skill_pool_dir"]
    end

    NL_Browse --> Page
    NL_Refresh --> Page
    NL_Builtin --> Page
    NL_Broadcast --> Page
    NL_Create --> Page
    Page --> Hook
    Page --> Progressive
    Page --> ImportModal
    Page --> BroadcastModal
    Page --> AddDropdown
    Hook --> ApiList
    Hook --> ApiRefresh
    ApiList --> Router
    ApiRefresh --> Router
    Router --> PoolService
    Router --> Registry
    PoolService --> Store
```

Sources: `console/src/pages/Settings/SkillPool/index.tsx`, `console/src/pages/Settings/SkillPool/useSkillPool.tsx`, `console/src/api/modules/skill.ts`, `src/qwenpaw/agents/skill_system/store.py`

---

## Backend: `SkillPoolService` and Skill Store

### `SkillPoolService`

`SkillPoolService` is the backend lifecycle service for the shared pool. Its class documentation describes support for creating pool-native skills, importing ZIPs, syncing packaged built-ins, uploading skills from a workspace into the pool, and downloading pool skills into one or more workspaces. [src/qwenpaw/agents/skill_system/pool_service.py:135-155]()

The constructor calls `ensure_skill_pool_initialized()`. `list_all_skills()` reads the pool manifest, resolves each skill directory, and constructs `SkillInfo` values for readable entries. `create_skill()` validates the skill content and normalized directory name, checks for an existing manifest entry or directory, stages the files, scans the staged skill, copies it into the pool, and updates the manifest through `_register_pool_skill_entry()`. [src/qwenpaw/agents/skill_system/pool_service.py:157-214]()

`_register_pool_skill_entry()` builds metadata and records whether the skill directory is external to the primary pool. It preserves selected existing values, including install origin, configuration, tags, built-in language/source name, and automation metadata. [src/qwenpaw/agents/skill_system/pool_service.py:73-133]()

Sources: `src/qwenpaw/agents/skill_system/pool_service.py`

### Store and manifest model

The store module provides pool and workspace path functions, manifest-path functions, configured extra roots, and safe pool-skill resolution. [src/qwenpaw/agents/skill_system/store.py:90-185]() It declares the pool manifest schema identifier as `skill-pool-manifest.v1`; the store module also imports file-locking support and defines helpers used for manifest and filesystem operations. [src/qwenpaw/agents/skill_system/store.py:36-70]()

Pool entries are assembled by `_register_pool_skill_entry()`, which calls `build_skill_metadata()` and writes the resulting entry under `payload["skills"][skill_name]`. Pool skills are represented in the frontend by `PoolSkillSpec`; its fields include source, external-path metadata, sync status, tags, timestamps, and automatic sync/update flags. [console/src/api/types/skill.ts:34-47]()

Sources: `src/qwenpaw/agents/skill_system/store.py`, `console/src/api/types/skill.ts`

---

## Frontend: SkillPool UI and Hook

`SkillPoolPage` obtains its page state and actions from `useSkillPool()`, derives the visible skill list using `useProgressiveRender(pool.sortedSkills)`, and routes the market action to `/market?tab=skills&target=pool`. [console/src/pages/Settings/SkillPool/index.tsx:32-48]()

The page’s header exposes refresh, broadcast, built-in import, batch-operation, and add-skill controls. In batch mode it offers selection controls, broadcasting, deletion, and an exit action. Outside batch mode it exposes refresh, broadcast, built-in import, and creation/upload actions. [console/src/pages/Settings/SkillPool/index.tsx:50-99]()[console/src/pages/Settings/SkillPool/index.tsx:101-168]() The page also renders `ImportBuiltinModal`, `BroadcastModal`, pool skill cards/list items, and a pool skill drawer through its imported components. [console/src/pages/Settings/SkillPool/index.tsx:15-24]()

`useSkillPool()` owns pool-page state such as `skills`, `workspaces`, `builtinNotice`, `downloadState`, selected pool skills, batch mode, built-in import state, and modal state. [console/src/pages/Settings/SkillPool/useSkillPool.tsx:146-199]() Its types distinguish broadcast, create, and edit modes; built-in import selections carry a skill name and a language (`en` or `zh`). [console/src/pages/Settings/SkillPool/useSkillPool.tsx:46-52]()

Sources: `console/src/pages/Settings/SkillPool/index.tsx`, `console/src/pages/Settings/SkillPool/useSkillPool.tsx`

---

## API and Data Flow

The `skillApi` client caches pool-list responses under `/skills/pool` for a 30-second TTL. `listSkillPoolSkills()` requests `/skills/pool`, checks that the response is an array, and caches it; `refreshSkillPool()` posts to `/skills/pool/refresh`, performs the same array check, and replaces the cached pool list. [console/src/api/modules/skill.ts:20-40]()[console/src/api/modules/skill.ts:153-170]()[console/src/api/modules/skill.ts:193-205]() `invalidateSkillCache({ pool: true })` removes cached pool list and detail entries whose keys match `/skills/pool` or its subpaths. [console/src/api/modules/skill.ts:43-73]()

On the backend, `skills.py` creates an `APIRouter` with prefix `/skills` and imports `SkillPoolService`, built-in registry operations, and pool-manifest/store helpers. The supplied router excerpt establishes these dependencies and the route prefix; it does not show the individual pool endpoint implementations. [src/qwenpaw/app/routers/skills.py:35-76]()

**Diagram: Pool listing and refresh across frontend and backend entities**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Page as "SkillPoolPage"
    participant Hook as "useSkillPool"
    participant Client as "skillApi"
    participant Route as "/skills router"
    participant Service as "SkillPoolService"
    participant Store as "read_skill_pool_manifest"

    User->>Page: "Open or refresh Skill Pool"
    Page->>Hook: "Read pool state or handleRefresh"
    Hook->>Client: "listSkillPoolSkills or refreshSkillPool"
    Client->>Route: "GET /skills/pool or POST /skills/pool/refresh"
    Route->>Service: "Pool operation"
    Service->>Store: "Read pool manifest and skill directories"
    Store-->>Service: "Pool entries and paths"
    Service-->>Route: "Pool result"
    Route-->>Client: "Pool response"
    Client-->>Hook: "Array-validated result"
    Hook-->>Page: "Updated pool state"
```

The UI and API-client symbols and the backend service/store symbols are present in the cited files; the sequence’s endpoint-to-handler steps express the request boundary and service responsibilities, not a claim about an unshown route-handler body. [console/src/pages/Settings/SkillPool/index.tsx:32-42]()[console/src/api/modules/skill.ts:153-170]()[console/src/api/modules/skill.ts:193-205]()

Sources: `console/src/pages/Settings/SkillPool/index.tsx`, `console/src/api/modules/skill.ts`, `src/qwenpaw/app/routers/skills.py`

---

## Built-in Imports and Broadcasting

### Built-in skill imports

The router module imports registry operations including `import_builtin_skills`, `list_builtin_import_candidates`, `get_pool_builtin_update_notice`, and `update_single_builtin`. [src/qwenpaw/app/routers/skills.py:42-51]() The Skill Pool page exposes an “Import built-in” action and displays an `ImportBuiltinModal`; it also uses built-in update-notice information to produce notice lines and indicate unseen notice state. [console/src/pages/Settings/SkillPool/index.tsx:25-38]()[console/src/pages/Settings/SkillPool/index.tsx:133-159]()

The frontend data model distinguishes built-in candidates and update notices. `BuiltinImportSpec` contains available languages and status information, while `BuiltinUpdateNotice` carries a fingerprint, change count, actionable skill names, and added, missing, updated, or removed entries. [console/src/api/types/skill.ts:59-100]()

Sources: `console/src/pages/Settings/SkillPool/index.tsx`, `console/src/api/types/skill.ts`, `src/qwenpaw/app/routers/skills.py`

### Broadcasting to workspaces

The Skill Pool UI supports broadcasting a single or selected set of pool skills. Its batch-mode header invokes `pool.openBatchBroadcast`, and its normal header invokes `pool.openBroadcast`; both paths are represented in the page through the broadcast controls and modal component. [console/src/pages/Settings/SkillPool/index.tsx:64-89]()[console/src/pages/Settings/SkillPool/index.tsx:117-131]()

The `SkillPoolService` class documentation describes downloading pool skills into one or more workspaces, and the frontend request model `SkillPoolDownloadRequest` represents a skill name, target workspace IDs, optional all-workspaces selection, overwrite behavior, and preview-only mode. [console/src/api/types/skill.ts:178-184]()[src/qwenpaw/agents/skill_system/pool_service.py:135-155]() The provided excerpts do not show the broadcast route implementation or the service method that performs each download, so those lower-level call details are not specified here.

**Diagram: Broadcasting intent mapped to UI and download-request entities**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Intent["Broadcast a pool skill to workspaces"]
        Select["Choose one or more pool skills"]
        Targets["Choose target workspaces"]
    end

    subgraph "FrontendCodeEntities"
        Page["SkillPoolPage"]
        Hook["useSkillPool"]
        Modal["BroadcastModal"]
        RequestType["SkillPoolDownloadRequest"]
    end

    subgraph "BackendCodeEntities"
        Router["/skills router"]
        Service["SkillPoolService"]
        WorkspacePath["get_workspace_skills_dir"]
        PoolPath["resolve_pool_skill_dir"]
    end

    Intent --> Page
    Select --> Page
    Targets --> Modal
    Page --> Hook
    Hook --> Modal
    Modal --> RequestType
    RequestType --> Router
    Router --> Service
    Service --> PoolPath
    Service --> WorkspacePath
```

The UI’s broadcast controls and modal, the download request type, the router’s service imports, the service’s documented workspace-download capability, and the path-resolution functions are visible in the cited sources. The diagram connects these named entities at the architectural level. [console/src/pages/Settings/SkillPool/index.tsx:18-24]()[console/src/pages/Settings/SkillPool/index.tsx:64-89]()[console/src/pages/Settings/SkillPool/index.tsx:117-131]()[console/src/api/types/skill.ts:178-184]()[src/qwenpaw/agents/skill_system/store.py:97-108]()[src/qwenpaw/agents/skill_system/store.py:168-185]()

Sources: `console/src/pages/Settings/SkillPool/index.tsx`, `console/src/api/types/skill.ts`, `src/qwenpaw/agents/skill_system/store.py`, `src/qwenpaw/agents/skill_system/pool_service.py`

---

## Key Classes and Symbols

| Symbol | Role |
|---|---|
| `SkillPoolPage` | Settings page component; obtains state from `useSkillPool`, renders pool controls, and opens the pool-targeted market page. [console/src/pages/Settings/SkillPool/index.tsx:32-48]() |
| `useSkillPool` | React hook for pool-page state and actions, including skills, workspaces, built-in notices, selection, and download state. [console/src/pages/Settings/SkillPool/useSkillPool.tsx:146-199]() |
| `skillApi.listSkillPoolSkills` | Lists `/skills/pool`, validates the array response, and caches it. [console/src/api/modules/skill.ts:153-170]() |
| `skillApi.refreshSkillPool` | Posts to `/skills/pool/refresh`, validates the array response, and updates the pool-list cache. [console/src/api/modules/skill.ts:193-205]() |
| `SkillPoolService` | Backend shared-pool lifecycle service; initializes and lists pool skills and supports pool creation and other documented lifecycle operations. [src/qwenpaw/agents/skill_system/pool_service.py:135-155]() |
| `_register_pool_skill_entry` | Builds and writes a pool manifest entry while retaining selected existing metadata. [src/qwenpaw/agents/skill_system/pool_service.py:73-85]() |
| `get_skill_pool_dir` | Resolves the primary shared pool directory under `WORKING_DIR/skill_pool`. [src/qwenpaw/agents/skill_system/store.py:90-95]() |
| `get_pool_skill_manifest_path` | Resolves the pool manifest to `skill_pool/skill.json`. [src/qwenpaw/agents/skill_system/store.py:132-135]() |
| `resolve_pool_skill_dir` | Searches ordered pool roots for a skill directory containing `SKILL.md`. [src/qwenpaw/agents/skill_system/store.py:168-185]() |
| `import_builtin_skills` | Registry operation imported by the skills router for built-in skill imports. [src/qwenpaw/app/routers/skills.py:46-46]() |
| `SkillPoolDownloadRequest` | Frontend request type for a named skill and target workspaces, with optional overwrite and preview flags. [console/src/api/types/skill.ts:178-184]() |

Sources: `console/src/pages/Settings/SkillPool/index.tsx`, `console/src/pages/Settings/SkillPool/useSkillPool.tsx`, `console/src/api/modules/skill.ts`, `console/src/api/types/skill.ts`, `src/qwenpaw/agents/skill_system/store.py`, `src/qwenpaw/agents/skill_system/pool_service.py`, `src/qwenpaw/app/routers/skills.py`

---

# Page: Built-in Tools & MCP Integration

# Built-in Tools & MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/mcp.ts](console/src/api/modules/mcp.ts)
- [console/src/api/modules/tools.ts](console/src/api/modules/tools.ts)
- [console/src/api/types/mcp.ts](console/src/api/types/mcp.ts)
- [console/src/components/Chat/ToolCards/cards/GenericToolCard.tsx](console/src/components/Chat/ToolCards/cards/GenericToolCard.tsx)
- [console/src/components/Chat/ToolCards/cards/SetTimezoneCard.tsx](console/src/components/Chat/ToolCards/cards/SetTimezoneCard.tsx)
- [console/src/components/Chat/ToolCards/cards/index.ts](console/src/components/Chat/ToolCards/cards/index.ts)
- [console/src/pages/Agent/MCP/components/MCPClientCard.tsx](console/src/pages/Agent/MCP/components/MCPClientCard.tsx)
- [console/src/pages/Agent/MCP/index.module.less](console/src/pages/Agent/MCP/index.module.less)
- [console/src/pages/Agent/MCP/index.tsx](console/src/pages/Agent/MCP/index.tsx)
- [console/src/pages/Agent/MCP/useMCP.ts](console/src/pages/Agent/MCP/useMCP.ts)
- [console/src/pages/Agent/Tools/WebSearchConfigModal.test.tsx](console/src/pages/Agent/Tools/WebSearchConfigModal.test.tsx)
- [console/src/pages/Agent/Tools/WebSearchConfigModal.tsx](console/src/pages/Agent/Tools/WebSearchConfigModal.tsx)
- [console/src/pages/Agent/Tools/index.module.less](console/src/pages/Agent/Tools/index.module.less)
- [console/src/pages/Agent/Tools/index.tsx](console/src/pages/Agent/Tools/index.tsx)
- [console/src/pages/Agent/Tools/useTools.ts](console/src/pages/Agent/Tools/useTools.ts)
- [console/src/pages/Control/Channels/index.module.less](console/src/pages/Control/Channels/index.module.less)
- [console/src/pages/Control/Channels/index.tsx](console/src/pages/Control/Channels/index.tsx)
- [console/src/pages/Settings/Security/components/ShellEvasionSection.tsx](console/src/pages/Settings/Security/components/ShellEvasionSection.tsx)
- [console/src/pages/Settings/TokenUsage/index.module.less](console/src/pages/Settings/TokenUsage/index.module.less)
- [src/qwenpaw/agents/acp/session_mcp.py](src/qwenpaw/agents/acp/session_mcp.py)
- [src/qwenpaw/agents/tools/__init__.py](src/qwenpaw/agents/tools/__init__.py)
- [src/qwenpaw/agents/tools/desktop_screenshot.py](src/qwenpaw/agents/tools/desktop_screenshot.py)
- [src/qwenpaw/agents/tools/file_io.py](src/qwenpaw/agents/tools/file_io.py)
- [src/qwenpaw/agents/tools/run_tool_batch.py](src/qwenpaw/agents/tools/run_tool_batch.py)
- [src/qwenpaw/agents/tools/send_file.py](src/qwenpaw/agents/tools/send_file.py)
- [src/qwenpaw/agents/tools/shell.py](src/qwenpaw/agents/tools/shell.py)
- [src/qwenpaw/agents/tools/utils.py](src/qwenpaw/agents/tools/utils.py)
- [src/qwenpaw/agents/tools/view_media.py](src/qwenpaw/agents/tools/view_media.py)
- [src/qwenpaw/agents/tools/web_search.py](src/qwenpaw/agents/tools/web_search.py)
- [src/qwenpaw/agents/tools/websearch/__init__.py](src/qwenpaw/agents/tools/websearch/__init__.py)
- [src/qwenpaw/agents/tools/websearch/factory.py](src/qwenpaw/agents/tools/websearch/factory.py)
- [src/qwenpaw/agents/tools/websearch/firecrawl.py](src/qwenpaw/agents/tools/websearch/firecrawl.py)
- [src/qwenpaw/agents/utils/image_freezing.py](src/qwenpaw/agents/utils/image_freezing.py)
- [src/qwenpaw/app/driver_config_service.py](src/qwenpaw/app/driver_config_service.py)
- [src/qwenpaw/app/driver_config_watcher.py](src/qwenpaw/app/driver_config_watcher.py)
- [src/qwenpaw/app/mcp/config_service.py](src/qwenpaw/app/mcp/config_service.py)
- [src/qwenpaw/app/mcp/schemas.py](src/qwenpaw/app/mcp/schemas.py)
- [src/qwenpaw/app/routers/mcp.py](src/qwenpaw/app/routers/mcp.py)
- [src/qwenpaw/app/routers/tools.py](src/qwenpaw/app/routers/tools.py)
- [src/qwenpaw/browser/control_link/cdp_verbs.py](src/qwenpaw/browser/control_link/cdp_verbs.py)
- [src/qwenpaw/config/context.py](src/qwenpaw/config/context.py)
- [src/qwenpaw/drivers/adapters/agentscope_tool.py](src/qwenpaw/drivers/adapters/agentscope_tool.py)
- [src/qwenpaw/drivers/adapters/mcp_card_builder.py](src/qwenpaw/drivers/adapters/mcp_card_builder.py)
- [src/qwenpaw/drivers/adapters/mcp_legacy_config.py](src/qwenpaw/drivers/adapters/mcp_legacy_config.py)
- [src/qwenpaw/drivers/capabilities.py](src/qwenpaw/drivers/capabilities.py)
- [src/qwenpaw/drivers/constants.py](src/qwenpaw/drivers/constants.py)
- [src/qwenpaw/drivers/handlers/mcp.py](src/qwenpaw/drivers/handlers/mcp.py)
- [src/qwenpaw/drivers/handlers/mcp_stateful_client.py](src/qwenpaw/drivers/handlers/mcp_stateful_client.py)
- [src/qwenpaw/drivers/handlers/mcp_streamable_http.py](src/qwenpaw/drivers/handlers/mcp_streamable_http.py)
- [src/qwenpaw/drivers/manager.py](src/qwenpaw/drivers/manager.py)
- [src/qwenpaw/governance/detectors.py](src/qwenpaw/governance/detectors.py)
- [src/qwenpaw/harnesses/capabilities/resolver.py](src/qwenpaw/harnesses/capabilities/resolver.py)
- [src/qwenpaw/security/tool_guard/engine.py](src/qwenpaw/security/tool_guard/engine.py)
- [src/qwenpaw/security/tool_guard/guardians/file_guardian.py](src/qwenpaw/security/tool_guard/guardians/file_guardian.py)
- [src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py](src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py)
- [src/qwenpaw/utils/shell_normalization.py](src/qwenpaw/utils/shell_normalization.py)
- [src/qwenpaw/utils/startup_display.py](src/qwenpaw/utils/startup_display.py)
- [tests/integration/driver_mcp_fakes.py](tests/integration/driver_mcp_fakes.py)
- [tests/unit/agents/tools/test_desktop_screenshot.py](tests/unit/agents/tools/test_desktop_screenshot.py)
- [tests/unit/agents/tools/test_file_io.py](tests/unit/agents/tools/test_file_io.py)
- [tests/unit/agents/tools/test_shell.py](tests/unit/agents/tools/test_shell.py)
- [tests/unit/agents/tools/test_view_media.py](tests/unit/agents/tools/test_view_media.py)
- [tests/unit/agents/tools/test_websearch_providers.py](tests/unit/agents/tools/test_websearch_providers.py)
- [tests/unit/app/routers/test_tools_router_web_search_config.py](tests/unit/app/routers/test_tools_router_web_search_config.py)
- [tests/unit/channels/test_mattermost.py](tests/unit/channels/test_mattermost.py)
- [tests/unit/channels/test_wecom.py](tests/unit/channels/test_wecom.py)
- [tests/unit/drivers/__init__.py](tests/unit/drivers/__init__.py)
- [tests/unit/drivers/adapters/test_mcp_http_timeout.py](tests/unit/drivers/adapters/test_mcp_http_timeout.py)
- [tests/unit/drivers/adapters/test_mcp_migration_version.py](tests/unit/drivers/adapters/test_mcp_migration_version.py)
- [tests/unit/drivers/handlers/__init__.py](tests/unit/drivers/handlers/__init__.py)
- [tests/unit/drivers/handlers/test_mcp_dual_protocol.py](tests/unit/drivers/handlers/test_mcp_dual_protocol.py)
- [tests/unit/drivers/handlers/test_mcp_stateful_client.py](tests/unit/drivers/handlers/test_mcp_stateful_client.py)
- [tests/unit/drivers/handlers/test_mcp_tool_name_sanitize.py](tests/unit/drivers/handlers/test_mcp_tool_name_sanitize.py)
- [tests/unit/drivers/handlers/test_mcp_tool_whitelist.py](tests/unit/drivers/handlers/test_mcp_tool_whitelist.py)
- [tests/unit/drivers/test_capabilities.py](tests/unit/drivers/test_capabilities.py)
- [tests/unit/drivers/test_contracts.py](tests/unit/drivers/test_contracts.py)
- [tests/unit/drivers/test_policy_types.py](tests/unit/drivers/test_policy_types.py)
- [tests/unit/drivers/test_transient_scopes.py](tests/unit/drivers/test_transient_scopes.py)
- [tests/unit/governance/test_detectors.py](tests/unit/governance/test_detectors.py)
- [tests/unit/providers/test_openai_tool_schema_compat.py](tests/unit/providers/test_openai_tool_schema_compat.py)
- [tests/unit/security/tool_guard/guardians/test_file_guardian.py](tests/unit/security/tool_guard/guardians/test_file_guardian.py)
- [tests/unit/security/tool_guard/guardians/test_rule_guardian.py](tests/unit/security/tool_guard/guardians/test_rule_guardian.py)
- [tests/unit/security/tool_guard/test_engine.py](tests/unit/security/tool_guard/test_engine.py)
- [tests/unit/security/tool_guard/test_utils.py](tests/unit/security/tool_guard/test_utils.py)

</details>



## Purpose and Scope

This page describes QwenPaw’s built-in tool library (including shell execution with resource guards, file I/O operations, media viewing, and memory search), web search providers, Model Context Protocol (MCP) server configuration, the Driver subsystem, and the Console settings pages for tools and MCP integration (`Agent → Tools` and `Agent → MCP`) [website/public/docs/mcp.en.md:7-20](). Built-in tools and MCP-provided tools are separate sources of agent capabilities.

Sources: [website/public/docs/mcp.en.md:7-20]()

---

## 1. Built-in Tool Library & Configuration

QwenPaw’s built-in tool package (`src/qwenpaw/agents/tools/__init__.py`) imports tool modules so their `@tool_descriptor` decorators can register functions [src/qwenpaw/agents/tools/__init__.py:3-20](). `discover_builtin_tool_funcs()` retrieves collected functions from the runtime tool registry, and `__all__` is generated dynamically from that registry [src/qwenpaw/agents/tools/__init__.py:37-68](), [src/qwenpaw/agents/tools/__init__.py:146-170]().

| Category | Code entities | Implementation notes |
|---|---|---|
| File I/O | `read_file`, `write_file`, `edit_file`, `append_file` | `read_file` resolves relative paths from the primary effective project root, supports line ranges, and handles encodings (such as UTF-8 with BOM preservation) [src/qwenpaw/agents/tools/file_io.py:56-112](), [src/qwenpaw/agents/tools/file_io.py:128-200]() |
| File search | `grep_search`, `glob_search` | Imported from `file_search` [src/qwenpaw/agents/tools/__init__.py:45]() |
| Shell execution | `execute_shell_command` | Implements resource protection via `_with_shell_guard`, Windows Job Objects (`_create_job_object_win32`), and POSIX/Windows subprocess isolation [src/qwenpaw/agents/tools/shell.py:61-102](), [src/qwenpaw/agents/tools/shell.py:110-201]() |
| Media viewing | `view_image`, `view_video`, `view_audio` | Validates remote image targets against SSRF/non-public address rules, stages media, and formats blocks for LLM context [src/qwenpaw/agents/tools/view_media.py:42-90](), [src/qwenpaw/agents/tools/view_media.py:163-220]() |
| Web access | `web_search`, `web_fetch` | Selects search providers (`anysearch`, `tavily`, `firecrawl`) dynamically via `get_search_provider()` [src/qwenpaw/agents/tools/web_search.py:137-189](), [src/qwenpaw/agents/tools/websearch/factory.py:16-47]() |

Sources: [src/qwenpaw/agents/tools/__init__.py:3-20](), [src/qwenpaw/agents/tools/__init__.py:37-68](), [src/qwenpaw/agents/tools/file_io.py:56-112](), [src/qwenpaw/agents/tools/shell.py:61-102](), [src/qwenpaw/agents/tools/view_media.py:42-90]()

### 1.1 File I/O & Shell Execution

File I/O operations rely on `_effective_project_roots()` to determine the granted project roots, falling back to `get_tool_base_dir()` if per-turn roots are unpopulated [src/qwenpaw/agents/tools/file_io.py:56-66](). `_resolve_file_path()` expands user paths (`~`) and maps relative paths to the primary project root [src/qwenpaw/agents/tools/file_io.py:68-90](). Encoding detection (`_get_encoding_for_file`) preserves BOMs for UTF-8 files or applies UTF-8 defaults [src/qwenpaw/agents/tools/file_io.py:93-105]().

The shell tool (`src/qwenpaw/agents/tools/shell.py`) includes `_with_shell_guard`, which applies opt-in resource protection via `ShellGuard` and monitors output disk usage (`_SHELL_MAX_DISK_BYTES`) to terminate runaway processes [src/qwenpaw/agents/tools/shell.py:56-101](). On Windows, `_create_job_object_win32()` creates a Windows Job Object with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` (0x2000) to ensure descendant processes are reliably cleaned up on timeout or cancellation [src/qwenpaw/agents/tools/shell.py:110-180]().

Sources: [src/qwenpaw/agents/tools/file_io.py:56-105](), [src/qwenpaw/agents/tools/shell.py:56-101](), [src/qwenpaw/agents/tools/shell.py:110-180]()

### 1.2 Media Viewing

The media viewing module (`src/qwenpaw/agents/tools/view_media.py`) validates remote image URLs via `_resolve_remote_image_target()`, checking schemes, rejecting embedded credentials and local/non-public IP addresses, and pinning requests to resolved IP addresses [src/qwenpaw/agents/tools/view_media.py:163-220](). It handles media data blocks using `_media_data_block()` which infers MIME types or defaults to wildcards [src/qwenpaw/agents/tools/view_media.py:79-90]().

Sources: [src/qwenpaw/agents/tools/view_media.py:79-90](), [src/qwenpaw/agents/tools/view_media.py:163-220]()

### 1.3 Tool Discovery and Configuration API

Built-in tools are registered at import time via `@tool_descriptor` [src/qwenpaw/agents/tools/__init__.py:3-14](). The FastAPI application exposes tool information and configuration endpoints under `/tools` (`src/qwenpaw/app/routers/tools.py`) [src/qwenpaw/app/routers/tools.py:26-99](). `ToolInfo` and `ToolConfigField` models support frontend dynamic configuration forms across categories such as text, password, number, boolean, select, and textarea [src/qwenpaw/app/routers/tools.py:29-62](), [src/qwenpaw/app/routers/tools.py:64-90]().

Sources: [src/qwenpaw/agents/tools/__init__.py:3-14](), [src/qwenpaw/app/routers/tools.py:26-90]()

### 1.4 Web Search Providers

`web_search()` obtains the active search provider via `get_search_provider()` [src/qwenpaw/agents/tools/websearch/factory.py:16-47](). Supported providers include `anysearch` (default, keyless or bearer token), `tavily`, and `firecrawl` [src/qwenpaw/app/routers/tools.py:101-116](), [src/qwenpaw/agents/tools/websearch/factory.py:38-43](). Credential references are managed under `tool/{tool_name}/{provider}` paths [src/qwenpaw/app/routers/tools.py:119-130]().

Sources: [src/qwenpaw/app/routers/tools.py:101-130](), [src/qwenpaw/agents/tools/websearch/factory.py:16-47]()

---

## 2. Model Context Protocol (MCP) Integration

MCP integration connects agents to external tools and data sources via stdio, streamable HTTP, or SSE transports [website/public/docs/mcp.en.md:183-208]().

### 2.1 Client Configuration and Transports

Client definitions specify properties such as `name`, `description`, `enabled`, `transport`, `url`, `headers`, `command`, `args`, `env`, and `cwd` [console/src/pages/Agent/MCP/components/MCPClientCard.tsx:15-27](), [website/public/docs/mcp.en.md:183-208](). The backend manages MCP connection states and dispatches requests through the driver manager (`src/qwenpaw/drivers/manager.py`) and protocol handlers (`src/qwenpaw/drivers/handlers/mcp.py`, `src/qwenpaw/drivers/handlers/mcp_streamable_http.py`) [src/qwenpaw/drivers/manager.py](), [src/qwenpaw/drivers/handlers/mcp.py](), [src/qwenpaw/drivers/handlers/mcp_streamable_http.py]().

Sources: [console/src/pages/Agent/MCP/components/MCPClientCard.tsx:15-27](), [src/qwenpaw/drivers/manager.py](), [src/qwenpaw/drivers/handlers/mcp.py](), [src/qwenpaw/drivers/handlers/mcp_streamable_http.py]()

### 2.2 MCP Client Card and Access Controls

`MCPClientCard` renders client status, remote/local badges, tool access configuration, and OAuth management actions [console/src/pages/Agent/MCP/components/MCPClientCard.tsx:38-145](). Configuration updates are validated via `readConnection` and `connectionError` helpers before persisting via `onUpdate` [console/src/pages/Agent/MCP/components/MCPClientCard.tsx:77-89]().

Sources: [console/src/pages/Agent/MCP/components/MCPClientCard.tsx:38-145]()

---

## 3. Driver Subsystem & Capability Layer

The Driver subsystem (`src/qwenpaw/drivers/`) abstracts external integrations and protocol adapters. Handlers implement stateful connection management for MCP servers, translating tool declarations from external runtimes into agent-compatible descriptors.

Sources: [src/qwenpaw/drivers/manager.py](), [src/qwenpaw/drivers/handlers/mcp_stateful_client.py]()

---

## 4. Tools & MCP Settings Pages (Console UI)

### 4.1 Agent → Tools (`Tools` Page)

The Agent Tools page (`console/src/pages/Agent/Tools/index.tsx`) renders available built-in tools grouped by category [console/src/pages/Agent/Tools/index.tsx:30-100](). `ToolConfigModal` handles dynamic form fields for configurable tools, while `WebSearchConfigModal` manages web search provider settings and API keys [console/src/pages/Agent/Tools/index.tsx:99-218](), [console/src/pages/Agent/Tools/WebSearchConfigModal.tsx:36-99]().

Sources: [console/src/pages/Agent/Tools/index.tsx:30-218](), [console/src/pages/Agent/Tools/WebSearchConfigModal.tsx:36-99]()

### 4.2 Agent → MCP (`MCP` Page)

The MCP settings page manages external MCP clients, allowing operators to toggle client states, inspect exposed tools, configure access policies (`MCPAccessModal`), and manage OAuth authorizations [console/src/pages/Agent/MCP/components/MCPClientCard.tsx:38-202]().

Sources: [console/src/pages/Agent/MCP/components/MCPClientCard.tsx:38-202]()

---

## 5. Architecture & Data Flow Diagrams

### Diagram 1: Built-in Tool Registration and Execution Flow

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    Agent["Agent invokes tool"]
    UserConfig["User configures tool in Agent Tools UI"]
  end

  subgraph "Code Entity Space"
    Init["qwenpaw/agents/tools/__init__.py"]
    Descriptor["@tool_descriptor"]
    Registry["discover_builtin_tool_funcs"]
    Shell["execute_shell_command"]
    FileIO["read_file"]
    Guard["_with_shell_guard"]
    ToolsAPI["app/routers/tools.py"]
  end

  Init -->|"imports module"| Descriptor
  Descriptor -->|"registers"| Registry
  Registry -->|"provides list to"| Agent
  Agent -->|"executes"| Shell
  Agent -->|"executes"| FileIO
  Shell -->|"applies protection"| Guard
  UserConfig -->|"updates config via"| ToolsAPI
```

Sources: [src/qwenpaw/agents/tools/__init__.py:3-14](), [src/qwenpaw/agents/tools/shell.py:61-101](), [src/qwenpaw/app/routers/tools.py:26-99]()

### Diagram 2: MCP Connection and Driver Routing Flow

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    Operator["Operator edits MCP Client configuration"]
    ClientCard["MCPClientCard"]
  end

  subgraph "Code Entity Space"
    Editor["MCPConnectionEditor"]
    Val["readConnection & connectionError"]
    Manager["drivers/manager.py"]
    Stdio["drivers/handlers/mcp.py"]
    Http["drivers/handlers/mcp_streamable_http.py"]
  end

  Operator -->|"interacts with"| ClientCard
  ClientCard -->|"updates via"| Editor
  Editor -->|"validates"| Val
  Val -->|"dispatches to"| Manager
  Manager -->|"stdio transport"| Stdio
  Manager -->|"HTTP transport"| Http
```

Sources: [console/src/pages/Agent/MCP/components/MCPClientCard.tsx:77-89](), [src/qwenpaw/drivers/manager.py](), [src/qwenpaw/drivers/handlers/mcp.py](), [src/qwenpaw/drivers/handlers/mcp_streamable_http.py]()

---

## Sources

- [src/qwenpaw/agents/tools/__init__.py:3-20]()
- [src/qwenpaw/agents/tools/__init__.py:37-68]()
- [src/qwenpaw/agents/tools/__init__.py:146-170]()
- [src/qwenpaw/agents/tools/file_io.py:56-112]()
- [src/qwenpaw/agents/tools/file_io.py:128-200]()
- [src/qwenpaw/agents/tools/shell.py:56-101]()
- [src/qwenpaw/agents/tools/shell.py:110-180]()
- [src/qwenpaw/agents/tools/view_media.py:42-90]()
- [src/qwenpaw/agents/tools/view_media.py:163-220]()
- [src/qwenpaw/agents/tools/websearch/factory.py:16-47]()
- [src/qwenpaw/app/routers/tools.py:26-130]()
- [src/qwenpaw/drivers/manager.py]()
- [src/qwenpaw/drivers/handlers/mcp.py]()
- [src/qwenpaw/drivers/handlers/mcp_streamable_http.py]()
- [console/src/pages/Agent/Tools/index.tsx:30-218]()
- [console/src/pages/Agent/Tools/WebSearchConfigModal.tsx:36-99]()
- [console/src/pages/Agent/MCP/components/MCPClientCard.tsx:15-145]()
- [website/public/docs/mcp.en.md:7-20]()
- [website/public/docs/mcp.en.md:183-208]()

---

# Page: Tool Result Cards (Frontend)

# Tool Result Cards (Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/components/Chat/ToolCards/adapters/v1Adapter.test.tsx](console/src/components/Chat/ToolCards/adapters/v1Adapter.test.tsx)
- [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx](console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx)
- [console/src/components/Chat/ToolCards/shared/MediaPreview.test.tsx](console/src/components/Chat/ToolCards/shared/MediaPreview.test.tsx)
- [console/src/components/Chat/ToolCards/shared/MediaPreview.tsx](console/src/components/Chat/ToolCards/shared/MediaPreview.tsx)
- [console/src/components/Chat/ToolCards/shared/ToolCardShell.test.tsx](console/src/components/Chat/ToolCards/shared/ToolCardShell.test.tsx)
- [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx](console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx)
- [console/src/components/Chat/ToolCards/shared/index.ts](console/src/components/Chat/ToolCards/shared/index.ts)
- [console/src/components/Chat/ToolCards/shared/toolCards.module.less](console/src/components/Chat/ToolCards/shared/toolCards.module.less)
- [console/src/components/Chat/ToolCards/shared/toolCards.module.test.ts](console/src/components/Chat/ToolCards/shared/toolCards.module.test.ts)
- [console/src/components/Chat/ToolCards/shared/types.ts](console/src/components/Chat/ToolCards/shared/types.ts)
- [console/src/components/Chat/ToolCards/shared/utils.test.ts](console/src/components/Chat/ToolCards/shared/utils.test.ts)
- [console/src/components/Chat/ToolCards/shared/utils.ts](console/src/components/Chat/ToolCards/shared/utils.ts)

</details>



## Purpose and Scope

Tool result cards normalize tool-call data into a compact, expandable chat UI. This page covers the shared `ToolCardShell`, built-in tool card components and the `BUILTIN_CARD_REGISTRY`, the `ToolCallContent` contract, media URL and result-block helpers, `MediaPreview`, and the ChatV1-to-ChatV2 adapter. 

Sources: [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:38-57](), [console/src/components/Chat/ToolCards/shared/types.ts:7-40](), [console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:1-23](), [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:1-14]()

## 1. `ToolCardShell`: The Universal Wrapper

`ToolCardShellProps` defines the shared component contract (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:38-57]()`). `content` contains the full tool-call model; `isStreaming` reflects parent-message streaming; `icon`, `title`, and optional `inlineResult`, `badges`, and `summaryAction` configure the summary; `children` supplies expandable content; and `defaultExpanded` requests an initially open card. 

The shell subscribes to the chat display preference with `useSyncExternalStore` (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:74-78]()`). In `raw-input-output` mode, it suppresses the initial expansion request; otherwise, it uses `defaultExpanded` (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:79-80]()`). Its `expanded` and `bodyMounted` state support deferred body rendering: the body is marked mounted when the details element opens, and remains available after first opening (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:81-90]()`).

Sources: [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:38-57](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:74-90](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:100-105]()

### Status, execution, and metadata

The shell treats a call as loading when `content.status === "calling"` and `isStreaming` is true; errors are identified by `content.status === "error"` (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:93-94]()`). It derives an error summary from `content.result` with `stringifyResult` (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:95]()`). An input-progress preview is assembled from `content.inputProgress`, with an ellipsis prefix when the input is truncated (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:96-99]()`).

Execution controls are gated separately from the visible calling status. `isExecuting` requires a calling status, no active `inputProgress`, and a truthy `executionStarted` (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:109-112]()`). The shell passes the session ID, tool-call ID, execution state, and tool name (or title fallback) to `useToolCallControl` (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:114-119]()`); it shows the gear control only when execution is active, there is a session ID, and the control reports the call as managed (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:121]()`).

Sources: [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:93-99](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:107-121]()

### Raw display and layout

Raw input and output are formatted only when the body has been mounted, the card is expanded, and raw display is enabled (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:155-170]()`). Input prefers `content.rawInput` and falls back to `content.params`; output is formatted only when a result exists (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:157-170]()`).

The presentation uses a native `<details>` element with an explicit `open` state and `onToggle` handler (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:174-180]()`). The styling supports compact cards that can shrink within a chat message, ellipsizes long titles, and distinguishes loading and error states (`[console/src/components/Chat/ToolCards/shared/toolCards.module.less:26-44](), [console/src/components/Chat/ToolCards/shared/toolCards.module.less:100-113]()`).

Sources: [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:128-154](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:155-180](), [console/src/components/Chat/ToolCards/shared/toolCards.module.less:25-67](), [console/src/components/Chat/ToolCards/shared/toolCards.module.less:100-113]()

| Shell concern | Implementation |
|---|---|
| Initial expansion | `defaultExpanded`, except raw mode forces the initial state closed. [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:74-85]() |
| Lazy body mount | `bodyMounted` becomes true on opening; raw values are not formatted until the body is mounted and visible. [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:81-90](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:155-170]() |
| Loading/error state | Loading requires calling status plus streaming; error derives from the tool result. [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:93-99]() |
| Execution control | Requires execution to have started and the call to be managed before the gear is shown. [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:107-121]() |
| Metadata | Static call parameters and dynamic countdowns are computed separately. [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:128-154]() |

Sources: [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:74-154]()

**Diagram: `ToolCardShell` state and rendering path**

```mermaid
flowchart TD
  Content["ToolCallContent"] --> Preference["getToolDisplayPreference"]
  Preference --> Initial["initiallyExpanded"]
  Initial --> State["expanded and bodyMounted"]
  State --> Details["details open and onToggle"]
  Details --> Summary["icon title badges and summary actions"]
  Details --> Mounted["bodyMounted after first open"]
  Mounted --> Children["children expandable result"]
  Mounted --> Raw["formatRawToolValue when raw mode is expanded"]
  Content --> Status["calling and isStreaming"]
  Status --> Loading["loading presentation"]
  Content --> Execution["executionStarted and inputProgress"]
  Execution --> Control["useToolCallControl"]
  Control --> Managed["managed call with sessionId"]
  Managed --> Gear["gear and OffloadBanner control"]
```

Sources: [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:61-90](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:93-121](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:155-180](), [console/src/components/Chat/ToolCards/shared/types.ts:14-29]()

## 2. Per-Tool Card Components & Registry

The frontend maintains a central registry (`BUILTIN_CARD_REGISTRY`) that maps individual tool names to specialized React components responsible for rendering tool parameters and structured results (`[console/src/components/Chat/ToolCards/cards/index.ts:1-134]()`). Each card receives `BuiltinCardProps` containing `content` (`ToolCallContent`) and an optional `isStreaming` flag.

Sources: [console/src/components/Chat/ToolCards/cards/index.ts:1-134]()

### Categorized Tool Card Modules
- **File I/O**: `ReadFileCard`, `WriteFileCard`, `EditFileCard`, `AppendFileCard`
- **Search**: `GrepSearchCard`, `GlobSearchCard`, `MemorySearchCard`
- **Media**: `ViewImageCard`, `ViewVideoCard`, `DesktopScreenshotCard`, `SendFileCard`
- **Browser & Web**: `BrowserCard`, `BrowserUseCard`
- **Time & Utilities**: `GetCurrentTimeCard`, `SetTimezoneCard`, `TokenUsageCard`
- **Agent Interop**: `ListAgentsCard`, `ChatWithAgentCard`, `SubmitToAgentCard`, `CheckAgentTaskCard`, `DelegateExternalAgentCard`
- **Shell & Execution**: `ShellCard`, `CodeModeCard`, `RunToolBatchCard`

Sources: [console/src/components/Chat/ToolCards/cards/index.ts:83-134]()

### Example: `CodeModeCard` Implementation
`CodeModeCard` parses tool execution results containing output blocks (text, data, image, audio, or video) and renders the Python script via `DefaultBlock` alongside specialized media previews or output text blocks.

Sources: [console/src/components/Chat/ToolCards/cards/index.ts:1-134]()

**Diagram: Natural Language Space to Code Entity Space (Tool Execution Mapping)**
```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    NL_Invoke["User requests code execution or file search"]
    NL_Result["Agent returns structured file/media output"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    Registry["BUILTIN_CARD_REGISTRY"]
    CardComp["CodeModeCard / ReadFileCard"]
    Shell["ToolCardShell"]
  end

  NL_Invoke --> Registry
  Registry --> CardComp
  CardComp --> Shell
  Shell --> NL_Result
```

Sources: [console/src/components/Chat/ToolCards/cards/index.ts:83-134]()

## 3. Shared Utilities, Types, and File Routing

### `ToolCallContent` contract

`ToolCallContent` is the normalized tool-call model used by the shell and adapter (`[console/src/components/Chat/ToolCards/shared/types.ts:14-29]()`). It includes an identifier and name, optional server label and raw input, parsed parameters, optional partial-input progress, optional `executionStarted`, an optional result, one of three statuses (`calling`, `done`, or `error`), and an optional interruption flag. 

`ToolCardProps`, `ToolCardComponent`, and `ToolCardRegistry` define a separate registry-facing shape: a card receives generic `data`, normalized `status`, and `toolName`, and a registry maps names to card components (`[console/src/components/Chat/ToolCards/shared/types.ts:31-40]()`).

Sources: [console/src/components/Chat/ToolCards/shared/types.ts:7-40]()

### URL, filename, and media helpers

`toDisplayUrl` preserves absolute HTTP(S) and data URLs, strips a `file://` prefix, and sends other paths through `chatApi.filePreviewUrl`, ensuring a leading slash (`[console/src/components/Chat/ToolCards/shared/utils.ts:16-22]()`). `shortFileName` uses `mediaFilenameFromUrl` to extract a display filename and returns an empty string for data and blob URLs when no filename is available (`[console/src/components/Chat/ToolCards/shared/utils.ts:29-35]()`).

`getFileLanguage` examines `file_path` or `path` in the tool parameters and maps known extensions to language identifiers (`[console/src/components/Chat/ToolCards/shared/utils.ts:44-99]`). `countLines` counts newline-separated lines (`[console/src/components/Chat/ToolCards/shared/utils.ts:38-41]()`).

`extractUrlFromResultBlocks` scans content blocks for a URL nested under `source.url`, or a flat `url` or `path`, and extracts a filename from `filename`, `file_name`, or `name` (`[console/src/components/Chat/ToolCards/shared/utils.ts:161-202]()`). `getFileOperationPath` checks parameter keys (`file_path`, `image_path`, `video_path`, `audio_path`, `path`) (`[console/src/components/Chat/ToolCards/shared/utils.ts:205-213]`).

Sources: [console/src/components/Chat/ToolCards/shared/utils.ts:15-41](), [console/src/components/Chat/ToolCards/shared/utils.ts:44-99](), [console/src/components/Chat/ToolCards/shared/utils.ts:161-213]()

## 4. Media Previews

`MediaPreview` accepts a `MediaInfo` value and an optional `onFileOpen` callback (`[console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:20-23]()`). It renders the appropriate viewer based on `media.type`: Ant Design `Image` for images, the design-library `Video` component for video, `Audio` wrapped in `AudioDownload` for audio, and `Attachments.FileCard` for files (`[console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:147-195]()`).

For file attachments, clicking the file preview prevents enclosing interaction handling (`[console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:176-179]()`). If `onFileOpen` is supplied, it receives the clicked element; otherwise, the component dispatches `qwenpaw:open-file-preview` with an attachment source, path, artifact URL, and trigger element (`[console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:180-194]()`).

Sources: [console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:20-23](), [console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:147-195]()

### Preview failure handling

`fetchPreviewError` fetches the media URL, returning status 200 on success or extracting error details (`[console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:26-37]()`). `resolveError` prefers a translated error key based on the returned code (`[console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:45-62]()`). When an error is present, the component displays a compact file-error card with a toggleable details region (`[console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:89-144]()`). An `useEffect` hook clears stale errors when media URLs update (`[console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:70-73]()`).

Sources: [console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:26-144]()

**Diagram: Media URL to preview or error card**

```mermaid
flowchart TD
  MediaInfo["MediaInfo url name type"] --> MediaType{"media.type"}
  MediaType -->|"image"| Image["antd Image"]
  MediaType -->|"video"| Video["design Video"]
  MediaType -->|"audio"| Audio["AudioDownload and Audio"]
  MediaType -->|"file"| File["Attachments.FileCard"]
  Image -->|"onError"| Fetch["fetchPreviewError"]
  Video -->|"onError"| Fetch
  File -->|"proactive URL check"| Fetch
  Fetch --> Resolve["resolveError"]
  Resolve --> ErrorCard["mediaErrorCard"]
  File -->|"onFileOpen callback"| Callback["onFileOpen trigger"]
  File -->|"otherwise"| Event["qwenpaw:open-file-preview"]
```

Sources: [console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:25-87](), [console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:89-195]()

## 5. V1 Adapter: Bridging ChatV2 Cards to ChatV1

The adapter bridges ChatV1 custom tool renderers (which receive data shaped around `data.content`) with ChatV2 cards (which expect normalized `ToolCallContent`) (`[console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:1-14]()`). `parseV1Props` reads the ChatV1 structure and returns that normalized pair (`[console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:97-179]()`).

Sources: [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:1-14](), [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:97-179]()

### Parsing and normalization

`parseV1Props` reads `content[0].data` as call info and `content[1].data` as result info (`[console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:111-116]()`). If marked as a delta with string arguments, it constructs `inputProgress` (`[console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:124-131]()`). Status derivation (`deriveToolStatus`) prioritizes execution-layer states (`error`, `interrupted`, `denied`) (`[console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:51-74]()`). Unfinished calls when `turnEnded` is true become interrupted errors (`[console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:56-58]()`).

Sources: [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:51-74](), [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:111-131]()

**Diagram: ChatV1 message normalization into ChatV2 card data**

```mermaid
flowchart TD
  V1["ChatV1 data.content"] --> CallItem["content[0].data"]
  V1 --> ResultItem["content[1].data"]
  CallItem --> Parse["parseV1Props"]
  ResultItem --> Parse
  Turn["useToolCallTurnEnded"] --> Status["deriveToolStatus"]
  ResultItem --> Status
  V1 --> Status
  Parse --> Content["ToolCallContent"]
  Status --> Content
  Content --> Card["BuiltinCardComponent"]
  Parse --> Streaming["isStreaming when status is calling"]
  Streaming --> Card
```

Sources: [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:21-74](), [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:97-179]()

## 6. Data Flow and Rendering Lifecycle

**Diagram: Natural Language Space to Code Entity Space (End-to-End Rendering Pipeline)**
```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    NL_Query["Agent emits tool call command & parameters"]
    NL_Preview["User inspects rendered images/files/diffs in chat"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    V1Adapter["parseV1Props() / v1Adapter"]
    Model["ToolCallContent"]
    Registry["BUILTIN_CARD_REGISTRY"]
    Shell["ToolCardShell"]
    Preview["MediaPreview"]
  end

  NL_Query --> V1Adapter
  V1Adapter --> Model
  Model --> Registry
  Registry --> Shell
  Shell --> Preview
  Preview --> NL_Preview
```

Sources: [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:97-179](), [console/src/components/Chat/ToolCards/cards/index.ts:83-134](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:38-57](), [console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:20-23]()

### Code entity relationships

`adaptCardForV1` wraps a ChatV2 `BuiltinCardComponent` for ChatV1's `customToolRenderConfig`. `parseV1Props` produces `ToolCallContent`, which `ToolCardShell` consumes, while `MediaPreview` renders associated `MediaInfo` items (`[console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:1-189](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:38-57]()`).

Sources: [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:1-189](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:38-57]()

**Diagram: Frontend card entities and their contracts**

```mermaid
classDiagram
  class ToolCallContent {
    type
    id
    name
    params
    inputProgress
    executionStarted
    result
    status
    interrupted
  }
  class ToolCardShell {
    content
    isStreaming
    icon
    title
    children
    defaultExpanded
  }
  class parseV1Props {
    v1Props
    turnEnded
    content
    isStreaming
  }
  class deriveToolStatus {
    resultItem
    data
    turnEnded
    status
    interrupted
  }
  class MediaInfo {
    url
    name
    type
    size
  }
  class MediaPreview {
    media
    onFileOpen
  }
  parseV1Props --> ToolCallContent
  deriveToolStatus --> parseV1Props
  ToolCardShell --> ToolCallContent
  MediaPreview --> MediaInfo
```

Sources: [console/src/components/Chat/ToolCards/shared/types.ts:14-29](), [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:38-57](), [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:51-74](), [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:97-179](), [console/src/components/Chat/ToolCards/shared/utils.ts:112-119](), [console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:20-23]()

## 7. Summary

`ToolCardShell` provides common collapsible UI containers and manages lazy body mounting (`[console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:74-121]()`). Specialized tool cards registered via `BUILTIN_CARD_REGISTRY` handle tool-specific parameters and results (`[console/src/components/Chat/ToolCards/cards/index.ts:83-134]()`). `MediaPreview` handles multimedia attachments with URL error recovery (`[console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:64-195]()`), and `v1Adapter` normalizes ChatV1 messages into the standard `ToolCallContent` format (`[console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:142-179]()`).

Sources: [console/src/components/Chat/ToolCards/shared/ToolCardShell.tsx:74-121](), [console/src/components/Chat/ToolCards/cards/index.ts:83-134](), [console/src/components/Chat/ToolCards/shared/MediaPreview.tsx:64-195](), [console/src/components/Chat/ToolCards/adapters/v1Adapter.tsx:142-179]()

---

# Page: Browser Automation Subsystem

# Browser Automation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/app/workspace/local_workspace.py](src/qwenpaw/app/workspace/local_workspace.py)
- [src/qwenpaw/browser/execution/subprocess_plane.py](src/qwenpaw/browser/execution/subprocess_plane.py)
- [src/qwenpaw/governance/__init__.py](src/qwenpaw/governance/__init__.py)
- [src/qwenpaw/governance/audit.py](src/qwenpaw/governance/audit.py)
- [src/qwenpaw/governance/policy.py](src/qwenpaw/governance/policy.py)
- [src/qwenpaw/governance/resource_governor.py](src/qwenpaw/governance/resource_governor.py)
- [src/qwenpaw/governance/tool_registry.py](src/qwenpaw/governance/tool_registry.py)
- [src/qwenpaw/providers/context_windows.py](src/qwenpaw/providers/context_windows.py)
- [src/qwenpaw/providers/data/model_capabilities.json](src/qwenpaw/providers/data/model_capabilities.json)
- [src/qwenpaw/providers/provider_catalog.py](src/qwenpaw/providers/provider_catalog.py)
- [src/qwenpaw/providers/provider_discovery_policy.py](src/qwenpaw/providers/provider_discovery_policy.py)
- [src/qwenpaw/providers/provider_manager_persistence.py](src/qwenpaw/providers/provider_manager_persistence.py)
- [src/qwenpaw/providers/typesafe_provider.py](src/qwenpaw/providers/typesafe_provider.py)
- [src/qwenpaw/runtime/tool_registry.py](src/qwenpaw/runtime/tool_registry.py)
- [src/qwenpaw/security/decision_model.py](src/qwenpaw/security/decision_model.py)
- [src/qwenpaw/security/tool_guard/utils.py](src/qwenpaw/security/tool_guard/utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/channels/test_xiaoyi.py](tests/unit/channels/test_xiaoyi.py)
- [tests/unit/governance/test_decision_model_tool_gate.py](tests/unit/governance/test_decision_model_tool_gate.py)
- [tests/unit/governance/test_policy.py](tests/unit/governance/test_policy.py)
- [tests/unit/governance/test_unified_tool_registration.py](tests/unit/governance/test_unified_tool_registration.py)
- [tests/unit/providers/test_context_windows.py](tests/unit/providers/test_context_windows.py)
- [tests/unit/providers/test_kimi_provider.py](tests/unit/providers/test_kimi_provider.py)
- [tests/unit/providers/test_model_catalog.py](tests/unit/providers/test_model_catalog.py)
- [tests/unit/providers/test_typesafe_evaluation.py](tests/unit/providers/test_typesafe_evaluation.py)
- [tests/unit/security/test_decision_model.py](tests/unit/security/test_decision_model.py)

</details>



## Purpose and Scope

The browser automation subsystem provides isolated, governed browser control and execution capabilities for agents through the `browser_use` tool entrypoint, the control-link/CDP and Playwright layers, a robust subprocess execution plane (`SubprocessPlane` and `KernelRuntime`), governance gating, and Chrome extension plugin integration [src/qwenpaw/agents/tools/__init__.py:88-102](), [src/qwenpaw/browser/execution/subprocess_plane.py:1-1](), [tests/integration/browser/test_execution_lifecycle_e2e.py:16-18]().

Sources: `src/qwenpaw/agents/tools/__init__.py:88-102`, `src/qwenpaw/browser/execution/subprocess_plane.py:1-1`, `tests/integration/browser/test_execution_lifecycle_e2e.py:16-18`

---

## 1. Architecture & Component Overview

The subsystem separates high-level agent browser goals from low-level subprocess execution kernels, managed Playwright runtimes, adapter layers, and CDP verbs.

**Diagram: Browser subsystem component map**

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentGoal["Agent browser goal"] -->|"tool invocation"| browser_use["browser_use"]
    end
    subgraph "Code Entity Space"
        browser_use -->|"execution handoff"| SubprocessExecutionPlane["SubprocessPlane"]
        SubprocessExecutionPlane -->|"manages workers"| KernelRuntime["KernelRuntime"]
        KernelRuntime -->|"submits ExecRequest"| ManagedPlaywrightRuntime["managed_playwright.py"]
        ManagedPlaywrightRuntime -->|"adapter"| PlaywrightAdapter["playwright/adapter.py"]
        PlaywrightAdapter -->|"browser commands"| CDPVerbs["cdp_verbs.py"]
    end
    CDPVerbs -->|"browser control"| Browser["Chrome or Chromium"]
    ChromeExtension["Chrome extension plugin"] -->|"browser integration"| Browser
```

Sources: `src/qwenpaw/agents/tools/__init__.py:88-102`, `src/qwenpaw/browser/execution/subprocess_plane.py:1-1`, `tests/integration/browser/test_execution_lifecycle_e2e.py:16-18`, `src/qwenpaw/browser/runtime/managed_playwright.py:1-1`, `src/qwenpaw/browser/control_link/playwright/adapter.py:1-1`, `src/qwenpaw/browser/control_link/cdp_verbs.py:1-1`

**Component responsibilities**

| Component | Role |
|---|---|
| `browser_use` | Agent-facing browser tool entrypoint [src/qwenpaw/agents/tools/__init__.py:88-102](). |
| `SubprocessPlane` | Subprocess pool manager handling worker process isolation, routing, reuse, and reclamation [tests/integration/browser/test_execution_lifecycle_e2e.py:36-48](). |
| `KernelRuntime` | Runtime wrapper executing `ExecRequest` objects across worker processes [tests/integration/browser/test_execution_lifecycle_e2e.py:72-136](). |
| `ManagedPlaywrightRuntime` | Runtime component identified by `src/qwenpaw/browser/runtime/managed_playwright.py` [src/qwenpaw/browser/runtime/managed_playwright.py:1-1](). |
| `PlaywrightAdapter` | Adapter component identified by `src/qwenpaw/browser/control_link/playwright/adapter.py` [src/qwenpaw/browser/control_link/playwright/adapter.py:1-1](). |
| `CDPVerbs` | CDP command component identified by `src/qwenpaw/browser/control_link/cdp_verbs.py` [src/qwenpaw/browser/control_link/cdp_verbs.py:1-1](). |
| Chrome extension plugin | Browser integration named in the subsystem scope. |

Sources: `src/qwenpaw/agents/tools/__init__.py:88-102`, `src/qwenpaw/browser/execution/subprocess_plane.py:1-1`, `tests/integration/browser/test_execution_lifecycle_e2e.py:16-18`, `src/qwenpaw/browser/runtime/managed_playwright.py:1-1`, `src/qwenpaw/browser/control_link/playwright/adapter.py:1-1`, `src/qwenpaw/browser/control_link/cdp_verbs.py:1-1`

---

## 2. Browser Tool Entrypoint & Subprocess Execution Plane

### Browser Tool Entrypoint (`browser_use`)

`browser_use` serves as the primary tool entrypoint referenced in tool registration (`src/qwenpaw/agents/tools/__init__.py`). It coordinates experimental switches (`_BROWSER_EXPERIMENTAL`), runtime teardowns (`shutdown_browser_runtime`), and workspace session bindings [src/qwenpaw/agents/tools/__init__.py:88-102](), [src/qwenpaw/agents/tools/__init__.py:114-139]().

Sources: `src/qwenpaw/agents/tools/__init__.py:88-102`, `src/qwenpaw/agents/tools/__init__.py:114-139`

### Subprocess Execution Plane & Kernel Runtime (`subprocess_plane.py` & `kernel.py`)

Execution isolation is managed via `SubprocessPlane` and `KernelRuntime` [tests/integration/browser/test_execution_lifecycle_e2e.py:36-72](). Requests are structured using `ExecRequest`, specifying request identifiers, execution code, owner workspace IDs, and owner session IDs [tests/integration/browser/test_execution_lifecycle_e2e.py:21-31]().

Key execution lifecycle guarantees verified by the test harness include:
- **Worker Process Reuse:** Workers are keyed by workspace/session paths (e.g., `workspace/session`) and reused across successive requests to minimize spawn overhead, before being reclaimed via `discard_idle_workers` or `discard_all_workers` [tests/integration/browser/test_execution_lifecycle_e2e.py:35-48]().
- **Sibling Session Concurrency:** Sibling sessions operate in parallel without serializing behind a global lock, ensuring independent execution speed [tests/integration/browser/test_execution_lifecycle_e2e.py:52-106]().
- **Targeted Timeouts:** Exceeding execution deadlines triggers a `TIMEOUT` error category and reclaims *only* the affected worker process without impacting sibling sessions [tests/integration/browser/test_execution_lifecycle_e2e.py:110-137]().
- **Graceful Shutdown:** Runtime teardown routines (`_start_browser_runtime` and `_stop_browser_runtime`) properly reclaim active worker processes and cancel watchdog tasks [tests/integration/browser/test_execution_lifecycle_e2e.py:141-156]().

**Diagram: Tool-to-runtime execution flow**

```mermaid
graph LR
    AgentWorker["Agent worker"] -->|"calls"| browser_use["browser_use"]
    browser_use -->|"ExecRequest"| KernelRuntime["KernelRuntime"]
    KernelRuntime -->|"dispatches"| SubprocessPlane["SubprocessPlane"]
    SubprocessPlane -->|"spawns/reuses worker"| WorkerProc["Worker Process"]
    WorkerProc -->|"controls"| Browser["Chrome or Chromium"]
```

Sources: `src/qwenpaw/agents/tools/__init__.py:88-102`, `src/qwenpaw/browser/execution/subprocess_plane.py:1-1`, `tests/integration/browser/test_execution_lifecycle_e2e.py:21-106`

---

## 3. Control Link & CDP Verbs

### CDP Verbs (`cdp_verbs.py`)

`src/qwenpaw/browser/control_link/cdp_verbs.py` defines direct Chrome DevTools Protocol verb mappings for low-level browser inspection, navigation, and input simulation [src/qwenpaw/browser/control_link/cdp_verbs.py:1-1]().

### Playwright Adapter (`playwright/adapter.py`)

`src/qwenpaw/browser/control_link/playwright/adapter.py` bridges high-level browser commands into CDP verb invocations and Playwright element handles [src/qwenpaw/browser/control_link/playwright/adapter.py:1-1]().

**Diagram: Control-link entities**

```mermaid
graph TD
    BrowserToolCall["browser_use tool call"] -->|"control-link path"| PlaywrightAdapter["playwright/adapter.py"]
    PlaywrightAdapter -->|"CDP operations"| CDPVerbs["cdp_verbs.py"]
    CDPVerbs -->|"controls"| CDPEndpoint["Browser CDP endpoint"]
```

Sources: `src/qwenpaw/agents/tools/__init__.py:88-102`, `src/qwenpaw/browser/control_link/playwright/adapter.py:1-1`, `src/qwenpaw/browser/control_link/cdp_verbs.py:1-1`

---

## 4. Playwright Managed Runtime

`src/qwenpaw/browser/runtime/managed_playwright.py` manages browser instance lifecycles, headless/headful configuration, port allocation, and browser process cleanup [src/qwenpaw/browser/runtime/managed_playwright.py:1-1]().

Sources: `src/qwenpaw/browser/runtime/managed_playwright.py:1-1`

---

## 5. Browser Governance Gating & Telemetry

Governance mechanisms such as `PolicyGuardedTool` wrap tool executions with permission checks and `ResourceGovernor` resource limits [src/qwenpaw/governance/tool_adapter.py:3-8](), [src/qwenpaw/governance/tool_adapter.py:108-171](). Approval level resolution checks session overrides before loading agent profiles [src/qwenpaw/governance/tool_adapter.py:62-100](). 

Furthermore, `QwenPawDriverApprovalGate.request_approval` bridges driver policy approvals into `ApprovalService`, managing pending approval states across sessions, users, and channels [src/qwenpaw/app/approvals/driver_gate.py:17-120](), [src/qwenpaw/app/approvals/service.py:3-126]().

**Diagram: Governance and approval entities**

```mermaid
graph TD
    ToolCall["Tool call"] -->|"policy wrapper"| PolicyGuardedTool["PolicyGuardedTool"]
    PolicyGuardedTool -->|"permission decision"| ResourceGovernor["ResourceGovernor"]
    PolicyGuardedTool -->|"approval flow when required"| ApprovalService["ApprovalService"]
    DriverPolicy["Driver policy request"] -->|"request_approval"| QwenPawDriverApprovalGate["QwenPawDriverApprovalGate"]
    QwenPawDriverApprovalGate -->|"create pending and await"| ApprovalService
    ApprovalService -->|"resolved decision"| DriverPolicy
```

Sources: `src/qwenpaw/governance/tool_adapter.py:3-8`, `src/qwenpaw/governance/tool_adapter.py:108-171`, `src/qwenpaw/app/approvals/driver_gate.py:17-120`, `src/qwenpaw/app/approvals/service.py:3-126`

---

## 6. Chrome Extension Plugin Integration

The Chrome extension plugin provides browser extension integration hooks, enabling direct event forwarding and DOM observation between external browser windows and the QwenPaw subsystem [src/qwenpaw/browser/:1-1]().

Sources: `src/qwenpaw/browser/:1-1`

---

## Summary

| Layer | Code entity | Responsibility documented here |
|---|---|---|
| Tool entrypoint | `browser_use` | Agent-facing browser tool entrypoint [src/qwenpaw/agents/tools/__init__.py:88-102](). |
| Subprocess plane | `SubprocessPlane` / `KernelRuntime` | Worker process pool management, execution routing, parallelism, and timeout reclaims [tests/integration/browser/test_execution_lifecycle_e2e.py:16-137](). |
| Managed runtime | `managed_playwright.py` | Playwright runtime component [src/qwenpaw/browser/runtime/managed_playwright.py:1-1](). |
| Playwright adapter | `playwright/adapter.py` | Control-link adapter component [src/qwenpaw/browser/control_link/playwright/adapter.py:1-1](). |
| CDP verbs | `cdp_verbs.py` | CDP command component [src/qwenpaw/browser/control_link/cdp_verbs.py:1-1](). |
| Governance wrapper | `PolicyGuardedTool` | Permission-checking tool wrapper with governance and execution hooks [src/qwenpaw/governance/tool_adapter.py:108-171](). |
| Approval service | `ApprovalService` | Central pending-approval store [src/qwenpaw/app/approvals/service.py:116-126](). |
| Extension integration | Chrome extension plugin | Browser extension integration boundary [src/qwenpaw/browser/:1-1](). |

Sources: `src/qwenpaw/agents/tools/__init__.py:88-102`, `src/qwenpaw/browser/execution/subprocess_plane.py:1-1`, `tests/integration/browser/test_execution_lifecycle_e2e.py:16-137`, `src/qwenpaw/browser/runtime/managed_playwright.py:1-1`, `src/qwenpaw/browser/control_link/playwright/adapter.py:1-1`, `src/qwenpaw/browser/control_link/cdp_verbs.py:1-1`, `src/qwenpaw/governance/tool_adapter.py:108-171`, `src/qwenpaw/app/approvals/service.py:116-126`, `src/qwenpaw/browser/:1-1`

**Diagram: Natural-language and code-entity map**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Goal["User asks agent to use a browser"]
    end
    subgraph "Code Entity Space"
        Tool["browser_use"]
        Plane["SubprocessPlane"]
        Runtime["KernelRuntime"]
        Playwright["managed_playwright.py"]
        Adapter["playwright/adapter.py"]
        Verbs["cdp_verbs.py"]
        Gate["PolicyGuardedTool"]
        Extension["Chrome extension plugin"]
    end
    Goal -->|"tool request"| Tool
    Tool -->|"execution path"| Plane
    Plane --> Runtime
    Runtime --> Playwright
    Playwright --> Adapter
    Adapter --> Verbs
    Tool -.->|"governance layer; browser binding"| Gate
    Extension -.->|"integration boundary"| Verbs
```

Sources: `src/qwenpaw/agents/tools/__init__.py:88-102`, `src/qwenpaw/browser/execution/subprocess_plane.py:1-1`, `tests/integration/browser/test_execution_lifecycle_e2e.py:16-137`, `src/qwenpaw/browser/runtime/managed_playwright.py:1-1`, `src/qwenpaw/browser/control_link/playwright/adapter.py:1-1`, `src/qwenpaw/browser/control_link/cdp_verbs.py:1-1`, `src/qwenpaw/governance/tool_adapter.py:108-171`, `src/qwenpaw/browser/:1-1`

---

# Page: LLM Providers & Model Management

# LLM Providers & Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/types/provider.ts](console/src/api/types/provider.ts)
- [console/src/pages/Settings/Models/components/modals/CustomProviderModal.test.tsx](console/src/pages/Settings/Models/components/modals/CustomProviderModal.test.tsx)
- [console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx](console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx)
- [console/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx](console/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx)
- [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx](console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx)
- [console/src/pages/Settings/Models/index.module.less](console/src/pages/Settings/Models/index.module.less)
- [src/qwenpaw/app/routers/providers.py](src/qwenpaw/app/routers/providers.py)
- [src/qwenpaw/providers/adapters/request_context.py](src/qwenpaw/providers/adapters/request_context.py)
- [src/qwenpaw/providers/anthropic_provider.py](src/qwenpaw/providers/anthropic_provider.py)
- [src/qwenpaw/providers/dashscope_provider.py](src/qwenpaw/providers/dashscope_provider.py)
- [src/qwenpaw/providers/gemini_provider.py](src/qwenpaw/providers/gemini_provider.py)
- [src/qwenpaw/providers/multimodal_prober.py](src/qwenpaw/providers/multimodal_prober.py)
- [src/qwenpaw/providers/ollama_provider.py](src/qwenpaw/providers/ollama_provider.py)
- [src/qwenpaw/providers/openai_chat_model_compat.py](src/qwenpaw/providers/openai_chat_model_compat.py)
- [src/qwenpaw/providers/openai_provider.py](src/qwenpaw/providers/openai_provider.py)
- [src/qwenpaw/providers/openrouter_provider.py](src/qwenpaw/providers/openrouter_provider.py)
- [src/qwenpaw/providers/provider.py](src/qwenpaw/providers/provider.py)
- [src/qwenpaw/providers/provider_manager.py](src/qwenpaw/providers/provider_manager.py)
- [src/qwenpaw/providers/provider_manager_discovery.py](src/qwenpaw/providers/provider_manager_discovery.py)
- [tests/unit/app/routers/test_provider_discovery.py](tests/unit/app/routers/test_provider_discovery.py)
- [tests/unit/local_models/test_llamacpp_backend.py](tests/unit/local_models/test_llamacpp_backend.py)
- [tests/unit/local_models/test_local_model_manager.py](tests/unit/local_models/test_local_model_manager.py)
- [tests/unit/providers/test_anthropic_provider.py](tests/unit/providers/test_anthropic_provider.py)
- [tests/unit/providers/test_dashscope_tool_schema_compat.py](tests/unit/providers/test_dashscope_tool_schema_compat.py)
- [tests/unit/providers/test_gemini_provider.py](tests/unit/providers/test_gemini_provider.py)
- [tests/unit/providers/test_openai_provider.py](tests/unit/providers/test_openai_provider.py)
- [tests/unit/providers/test_opencode_provider.py](tests/unit/providers/test_opencode_provider.py)
- [tests/unit/providers/test_provider_manager.py](tests/unit/providers/test_provider_manager.py)

</details>



## Purpose and Scope

QwenPaw’s model-management layer connects configured providers and model selections to the application’s model APIs and settings UI. It covers remote providers, local inference options, and the model instances used by the agent runtime. This page provides a high-level overview of the subsystem, with implementation details delegated to the respective child pages [src/qwenpaw/providers/provider_manager.py:90-131](), [src/qwenpaw/app/routers/providers.py:66-79](), [console/src/pages/Settings/Models/index.tsx:47-76]().

Sources: [src/qwenpaw/providers/provider_manager.py:90-131](), [src/qwenpaw/app/routers/providers.py:66-79](), [console/src/pages/Settings/Models/index.tsx:47-76]()

## Remote Provider Management

`ProviderManager` maintains separate collections for built-in, custom, and plugin providers, alongside default model slots. Its initialization prepares provider storage, initializes built-ins, loads stored configuration, and applies capability annotations [src/qwenpaw/providers/provider_manager.py:90-133](). The provider API exposes model routes under `/models`, including provider-manager access and model-slot request types [src/qwenpaw/app/routers/providers.py:66-79](), [src/qwenpaw/app/routers/providers.py:99-110](), [src/qwenpaw/app/routers/providers.py:187-198]().

The Models settings page presents provider configuration and model-management flows. `ProviderConfigModal` and `RemoteModelManageModal` support provider settings and model-pool operations through the frontend API [console/src/pages/Settings/Models/index.tsx:23-31](), [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx:43-49](), [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx:83-114](). For provider lifecycle, credentials, discovery, and probing details, see [Remote Provider Management](#4.1).

Sources: [src/qwenpaw/providers/provider_manager.py:90-133](), [src/qwenpaw/app/routers/providers.py:66-79](), [src/qwenpaw/app/routers/providers.py:99-110](), [src/qwenpaw/app/routers/providers.py:187-198](), [console/src/pages/Settings/Models/index.tsx:23-31](), [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx:43-49](), [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx:83-114]()

## Local Model Inference (llama.cpp)

The Models page separates local and cloud provider views, while the local-model management modal exposes local model, download, and server-status state [console/src/pages/Settings/Models/index.tsx:73-76](), [console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx:117-168](). QwenPaw’s model documentation describes QwenPaw Local as a llama.cpp-based option and identifies Ollama and LM Studio as other local providers [website/public/docs/models.en.md:7-19]().

For GGUF downloads, local server lifecycle, and the `LocalModelManageModal` interface, see [Local Model Inference (llama.cpp)](#4.2).

Sources: [console/src/pages/Settings/Models/index.tsx:73-76](), [console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx:117-168](), [website/public/docs/models.en.md:7-19]()

## Model Factory & Message Normalization

The provider and model APIs represent a selected model as a `ModelSlotConfig` containing `provider_id` and `model`. The backend’s `/models` routes distinguish global and agent-specific selections, while the frontend exposes the corresponding model-slot types [src/qwenpaw/app/routers/providers.py:76-79](), [src/qwenpaw/app/routers/providers.py:187-198](), [console/src/api/types/provider.ts:160-184](). The provider manager imports AgentScope’s `ChatModelBase`, establishing the model abstraction used in this subsystem [src/qwenpaw/providers/provider_manager.py:14-18]().

For AgentScope model construction, message normalization, retry and fallback behavior, and token usage, see [Model Factory & Message Normalization](#4.3).

Sources: [src/qwenpaw/app/routers/providers.py:76-79](), [src/qwenpaw/app/routers/providers.py:187-198](), [console/src/api/types/provider.ts:160-184](), [src/qwenpaw/providers/provider_manager.py:14-18]()

## Architectural Mapping

### Provider Management: Product Concepts to Code Entities

```mermaid
flowchart LR
    subgraph Natural_Language_Space
        ModelSettings["Models settings"]
        ProviderSetup["Configure a provider"]
        Catalog["Manage model catalog"]
    end

    subgraph Code_Entity_Space
        ModelsPage["ModelsPage"]
        ProviderConfigModal["ProviderConfigModal"]
        RemoteModelManageModal["RemoteModelManageModal"]
        ProviderManager["ProviderManager"]
        ModelsRouter["router /models"]
        ProviderInfo["ProviderInfo"]
    end

    ModelSettings --> ModelsPage
    ProviderSetup --> ProviderConfigModal
    Catalog --> RemoteModelManageModal
    ModelsPage --> ProviderConfigModal
    ModelsPage --> RemoteModelManageModal
    ProviderConfigModal --> ModelsRouter
    RemoteModelManageModal --> ModelsRouter
    ModelsRouter --> ProviderManager
    ProviderManager --> ProviderInfo
```

Sources: [console/src/pages/Settings/Models/index.tsx:47-76](), [console/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx:22-33](), [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx:19-49](), [src/qwenpaw/app/routers/providers.py:66-110](), [src/qwenpaw/providers/provider_manager.py:90-117](), [src/qwenpaw/providers/provider.py:131-158]()

### Model Selection: User Settings to Runtime-Facing Slot

```mermaid
flowchart LR
    subgraph Natural_Language_Space
        ChooseProvider["Choose local or cloud provider"]
        ChooseModel["Choose model"]
        SetDefault["Set global or agent model"]
    end

    subgraph Code_Entity_Space
        ModelsPage["ModelsPage"]
        ProviderInfo["ProviderInfo"]
        ModelInfo["ModelInfo"]
        ModelSlotRequest["ModelSlotRequest"]
        ModelSlotConfig["ModelSlotConfig"]
        ActiveModelsInfo["ActiveModelsInfo"]
        ProviderManager["ProviderManager"]
    end

    ChooseProvider --> ModelsPage
    ChooseModel --> ProviderInfo
    ProviderInfo --> ModelInfo
    SetDefault --> ModelSlotRequest
    ModelSlotRequest --> ModelSlotConfig
    ModelSlotConfig --> ActiveModelsInfo
    ProviderManager --> ActiveModelsInfo
```

Sources: [console/src/pages/Settings/Models/index.tsx:47-76](), [console/src/api/types/provider.ts:12-75](), [console/src/api/types/provider.ts:77-107](), [console/src/api/types/provider.ts:160-184](), [src/qwenpaw/app/routers/providers.py:187-198](), [src/qwenpaw/app/routers/providers.py:113-129](), [src/qwenpaw/providers/provider_manager.py:90-108]()

## Child Pages

- [Remote Provider Management](#4.1) — `ProviderManager` lifecycle, built-in/custom/plugin providers, API key encryption, model catalog and discovery, and multimodal probing.
- [Local Model Inference (llama.cpp)](#4.2) — Local inference, GGUF downloads from HuggingFace/ModelScope, server lifecycle, and `LocalModelManageModal`.
- [Model Factory & Message Normalization](#4.3) — AgentScope model creation, cross-provider normalization, media capping, retry/fallback/rate-limited chat models, and token usage.

Sources: [src/qwenpaw/providers/provider_manager.py:90-117](), [console/src/pages/Settings/Models/index.tsx:47-76](), [console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx:117-168](), [src/qwenpaw/app/routers/providers.py:66-79]()

---

# Page: Remote Provider Management

# Remote Provider Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/types/provider.ts](console/src/api/types/provider.ts)
- [console/src/pages/Settings/Models/components/cards/LocalProviderCard.tsx](console/src/pages/Settings/Models/components/cards/LocalProviderCard.tsx)
- [console/src/pages/Settings/Models/components/cards/ProviderCard.tsx](console/src/pages/Settings/Models/components/cards/ProviderCard.tsx)
- [console/src/pages/Settings/Models/components/cards/RemoteProviderCard.tsx](console/src/pages/Settings/Models/components/cards/RemoteProviderCard.tsx)
- [console/src/pages/Settings/Models/components/modals/CustomProviderModal.test.tsx](console/src/pages/Settings/Models/components/modals/CustomProviderModal.test.tsx)
- [console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx](console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx)
- [console/src/pages/Settings/Models/components/modals/ModelManageModal.tsx](console/src/pages/Settings/Models/components/modals/ModelManageModal.tsx)
- [console/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx](console/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx)
- [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx](console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx)
- [console/src/pages/Settings/Models/components/providerIcon.test.ts](console/src/pages/Settings/Models/components/providerIcon.test.ts)
- [console/src/pages/Settings/Models/components/providerIcon.ts](console/src/pages/Settings/Models/components/providerIcon.ts)
- [console/src/pages/Settings/Models/components/sections/ModelsSection.tsx](console/src/pages/Settings/Models/components/sections/ModelsSection.tsx)
- [console/src/pages/Settings/Models/index.module.less](console/src/pages/Settings/Models/index.module.less)
- [console/src/pages/Settings/Models/index.tsx](console/src/pages/Settings/Models/index.tsx)
- [console/src/pages/Settings/Models/utils.test.ts](console/src/pages/Settings/Models/utils.test.ts)
- [console/src/pages/Settings/Models/utils.ts](console/src/pages/Settings/Models/utils.ts)
- [src/qwenpaw/app/routers/providers.py](src/qwenpaw/app/routers/providers.py)
- [src/qwenpaw/providers/adapters/request_context.py](src/qwenpaw/providers/adapters/request_context.py)
- [src/qwenpaw/providers/adapters/usage.py](src/qwenpaw/providers/adapters/usage.py)
- [src/qwenpaw/providers/anthropic_provider.py](src/qwenpaw/providers/anthropic_provider.py)
- [src/qwenpaw/providers/dashscope_provider.py](src/qwenpaw/providers/dashscope_provider.py)
- [src/qwenpaw/providers/gemini_provider.py](src/qwenpaw/providers/gemini_provider.py)
- [src/qwenpaw/providers/mimo_provider.py](src/qwenpaw/providers/mimo_provider.py)
- [src/qwenpaw/providers/multimodal_prober.py](src/qwenpaw/providers/multimodal_prober.py)
- [src/qwenpaw/providers/ollama_provider.py](src/qwenpaw/providers/ollama_provider.py)
- [src/qwenpaw/providers/openai_chat_model_compat.py](src/qwenpaw/providers/openai_chat_model_compat.py)
- [src/qwenpaw/providers/openai_provider.py](src/qwenpaw/providers/openai_provider.py)
- [src/qwenpaw/providers/openai_response_provider.py](src/qwenpaw/providers/openai_response_provider.py)
- [src/qwenpaw/providers/openrouter_provider.py](src/qwenpaw/providers/openrouter_provider.py)
- [src/qwenpaw/providers/provider.py](src/qwenpaw/providers/provider.py)
- [src/qwenpaw/providers/provider_manager.py](src/qwenpaw/providers/provider_manager.py)
- [src/qwenpaw/providers/provider_manager_discovery.py](src/qwenpaw/providers/provider_manager_discovery.py)
- [tests/unit/app/routers/test_provider_discovery.py](tests/unit/app/routers/test_provider_discovery.py)
- [tests/unit/local_models/test_llamacpp_backend.py](tests/unit/local_models/test_llamacpp_backend.py)
- [tests/unit/local_models/test_local_model_manager.py](tests/unit/local_models/test_local_model_manager.py)
- [tests/unit/providers/test_anthropic_provider.py](tests/unit/providers/test_anthropic_provider.py)
- [tests/unit/providers/test_dashscope_tool_schema_compat.py](tests/unit/providers/test_dashscope_tool_schema_compat.py)
- [tests/unit/providers/test_gemini_provider.py](tests/unit/providers/test_gemini_provider.py)
- [tests/unit/providers/test_mimo_provider.py](tests/unit/providers/test_mimo_provider.py)
- [tests/unit/providers/test_openai_provider.py](tests/unit/providers/test_openai_provider.py)
- [tests/unit/providers/test_openai_response_provider.py](tests/unit/providers/test_openai_response_provider.py)
- [tests/unit/providers/test_opencode_provider.py](tests/unit/providers/test_opencode_provider.py)
- [tests/unit/providers/test_provider_manager.py](tests/unit/providers/test_provider_manager.py)
- [tests/unit/providers/test_volcengine_provider.py](tests/unit/providers/test_volcengine_provider.py)
- [website/public/docs/models.en.md](website/public/docs/models.en.md)
- [website/public/docs/models.zh.md](website/public/docs/models.zh.md)

</details>



## Purpose and Scope

This page details the implementation of LLM provider abstraction, lifecycle management, configuration validation, model discovery, thinking control mechanisms, and multimodal probing within QwenPaw. The central coordination entity is `ProviderManager` [src/qwenpaw/providers/provider_manager.py:90-133](), which manages built-in, custom, and plugin providers. HTTP endpoints and request validations are handled via the `/models` FastAPI router [src/qwenpaw/app/routers/providers.py:66-110](), while fine-grained configuration rules and model state definitions are managed through `ProviderInfo` and `ModelInfo` models [src/qwenpaw/providers/provider.py:131-203]().

Sources: [src/qwenpaw/providers/provider_manager.py:90-133](), [src/qwenpaw/app/routers/providers.py:66-110](), [src/qwenpaw/providers/provider.py:131-203]()

---

## ProviderManager Lifecycle & Storage

`ProviderManager` orchestrates the persistence, discovery, and capability tracking of all LLM providers. It integrates persistence and discovery mixins, maintaining isolated dictionaries for built-in, custom, and plugin providers.

### Initialization Sequence

During initialization, `ProviderManager` sets up disk storage under `SECRET_DIR / "providers"` with restricted filesystem permissions (`0700`), loads built-in providers, executes legacy migrations, and populates starter free models if no prior configuration exists [src/qwenpaw/providers/provider_manager.py:90-133]().

```mermaid
flowchart TD
    A["ProviderManager.__init__"] --> B["_prepare_disk_storage"]
    B --> C["_index_provider_storage_paths"]
    C --> D["_init_builtins"]
    D --> E["_migrate_legacy_providers"]
    E --> F["_init_from_storage"]
    F --> G{"first_run"}
    G -->| "yes" | H["_initialize_free_models"]
    G -->| "no" | I["Skip starter initialization"]
    H --> J["ExpectedCapabilityRegistry"]
    I --> J
    J --> K["_apply_default_annotations"]
```
Sources: [src/qwenpaw/providers/provider_manager.py:90-133]()

### Storage and Migration Helpers

| Component / Function | Role & Implementation Details |
|---|---|
| `ProviderManager` | Main coordinator class combining persistence and discovery mixins [src/qwenpaw/providers/provider_manager.py:90-117](). |
| `_prepare_disk_storage()` | Creates `builtin`, `custom`, and `plugin` subdirectories under the provider secret directory [src/qwenpaw/providers/provider_manager.py:165-177](). |
| `validate_custom_provider_id()` | Validates custom provider ID strings against naming patterns and reserved Windows device names [src/qwenpaw/providers/provider.py:77-93](). |

Sources: [src/qwenpaw/providers/provider_manager.py:90-177](), [src/qwenpaw/providers/provider.py:77-93]()

---

## Provider Types and Protocols

QwenPaw supports multiple provider protocols through specialized subclasses derived from the abstract base `Provider`.

### Concrete Provider Implementations

| Provider Class | Underlying SDK / Protocol | Key Responsibilities |
|---|---|---|
| `OpenAIProvider` | `AsyncOpenAI` / OpenAI-compatible REST API | Manages HTTP transport, custom headers, token limits, and media inlining caps [src/qwenpaw/providers/openai_provider.py:149-193](). |
| `OpenRouterProvider` | OpenRouter API wrapper | Extracts vendor/model hierarchy, normalizes pricing, and formats headers for multi-model routing [src/qwenpaw/providers/openrouter_provider.py:27-79](). |
| `GeminiProvider` | Google Gemini SDK | Handles native Gemini client initialization, multimodal probing, and thinking configuration resolution [src/qwenpaw/providers/gemini_provider.py:12-52](). |

### Natural Language to Code Entity Mapping: Protocol Selection

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1["OpenAI API or compatible endpoint"]
        N2["OpenRouter multi-model routing"]
        N3["Google Gemini native client"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        C1["OpenAIProvider"]
        C2["OpenRouterProvider"]
        C3["GeminiProvider"]
    end
    N1 --> C1
    N2 --> C2
    N3 --> C3
```
Sources: [src/qwenpaw/providers/openai_provider.py:149-193](), [src/qwenpaw/providers/openrouter_provider.py:27-79](), [src/qwenpaw/providers/gemini_provider.py:12-52]()

---

## API Key Encryption and Secure Handling

Provider secrets (such as API keys) are configured via `ProviderConfigRequest` and stored within the provider configuration structures [src/qwenpaw/app/routers/providers.py:132-167](). 

### Secret Management Boundaries

| Aspect | Implementation Guarantee |
|---|---|
| Storage Root | Provider credentials and states are serialized into `SECRET_DIR/providers` [src/qwenpaw/providers/provider_manager.py:113-117](). |
| File Permissions | `_prepare_disk_storage()` applies directory permission hardening (`0700`) where supported by the operating system [src/qwenpaw/providers/provider_manager.py:165-177](). |
| Logging Protection | Sensitive tokens and keys are scrubbed using logging sanitization helpers (`sanitize_log_value`) across provider handlers [src/qwenpaw/providers/provider_manager.py:19-22](), [src/qwenpaw/app/routers/providers.py:57-64](). |

Sources: [src/qwenpaw/providers/provider_manager.py:19-117](), [src/qwenpaw/providers/provider_manager.py:165-177](), [src/qwenpaw/app/routers/providers.py:57-67](), [src/qwenpaw/app/routers/providers.py:132-167]()

---

## Model Catalog & Discovery

Model discovery inspects provider endpoints to retrieve active capabilities, context window sizes, token limits, and pricing metadata.

### Discovery Flow & Validation

The discovery process is controlled by `_should_auto_discover()` in the `/models` API router [src/qwenpaw/app/routers/providers.py:169-184](). If enabled, model lists are fetched, normalized, and validated against Pydantic bounds before persistence.

```mermaid
sequenceDiagram
    participant CLI as "CLI / Console"
    participant Router as "providers.py (/models)"
    participant Manager as "ProviderManager"
    participant Prov as "Provider implementation"
    CLI->>Router: "POST /models/{id}/discover"
    Router->>Manager: "discover_models(provider_id)"
    Manager->>Prov: "Fetch remote models API"
    Prov-->>Manager: "Raw model payloads"
    Manager->>Manager: "_normalize_models_payload()"
    Manager->>Manager: "Apply persistence & validate ranges"
    Manager-->>Router: "Updated ModelInfo records"
    Router-->>CLI: "Discovery success & sync metadata"
```
Sources: [src/qwenpaw/app/routers/providers.py:169-184](), [src/qwenpaw/providers/provider_manager.py:90-133](), [src/qwenpaw/providers/openai_provider.py:195-203]()

---

## Thinking Controls & Parameter Validation

QwenPaw models support configurable reasoning/thinking budgets and parameter styles (`budget`, `effort`, or `off`). Rigorous validation on both request models and write paths prevents invalid model states from corrupting persistence storage.

### Validation Rules and Constraints

| Pydantic Model / Field | Validation Rule (`ge`, bounds) | Purpose |
|---|---|---|
| `ProviderConfigRequest` | Optional payload validation | Ensures request parameters submitted via API are well-formed [src/qwenpaw/app/routers/providers.py:132-167](). |
| `ModelInfo.max_input_length` | Minimum context sizing | Enforces context window sizes required for compaction [console/src/api/types/provider.ts:12-75](). |
| `ModelInfo` thinking configuration | Field constraints | Guarantees valid range bounds for thinking-enabled models [console/src/api/types/provider.ts:12-75](). |

Sources: [src/qwenpaw/app/routers/providers.py:132-167](), [console/src/api/types/provider.ts:12-75]()

---

## Multimodal Capability Probing

Multimodal capabilities (`supports_image`, `supports_video`, `supports_audio`) are evaluated using built-in probers and provider-specific evaluation functions.

### Natural Language to Code Entity Mapping: Discovery and Probing

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1["Dynamic model discovery"]
        N2["Multimodal image probe"]
        N3["Multimodal video probe"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        C1["ProviderManagerDiscoveryMixin"]
        C2["evaluate_image_probe_answer"]
        C3["evaluate_video_probe_answer"]
    end
    N1 --> C1
    N2 --> C2
    N3 --> C3
```
Sources: [src/qwenpaw/providers/provider_manager.py:49](), [src/qwenpaw/providers/gemini_provider.py:18-25](), [src/qwenpaw/providers/openai_provider.py:30-38]()

### Multimodal Probing Integration

| Probing Subsystem | Associated Functions / Modules |
|---|---|
| Video Probing | `evaluate_video_probe_answer` in `OpenAIProvider` [src/qwenpaw/providers/openai_provider.py:30-38]() |
| Image Probing | `evaluate_image_probe_answer` in `GeminiProvider` [src/qwenpaw/providers/gemini_provider.py:18-25]() |
| Capability Registry | `ExpectedCapabilityRegistry` reconciles probe evidence with model defaults [src/qwenpaw/providers/provider_manager.py:132-133]() |

Sources: [src/qwenpaw/providers/openai_provider.py:30-38](), [src/qwenpaw/providers/gemini_provider.py:18-25](), [src/qwenpaw/providers/provider_manager.py:132-133]()

---

# Page: Local Model Inference (llama.cpp)

# Local Model Inference (llama.cpp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/piccolo-runtime.yml](.github/workflows/piccolo-runtime.yml)
- [console/src/pages/Settings/Models/components/modals/LocalModelManageModal.test.tsx](console/src/pages/Settings/Models/components/modals/LocalModelManageModal.test.tsx)
- [console/src/pages/Settings/Models/components/modals/local-models/LocalModelRow.tsx](console/src/pages/Settings/Models/components/modals/local-models/LocalModelRow.tsx)
- [console/src/pages/Settings/Models/components/modals/local-models/LocalRuntimePanel.tsx](console/src/pages/Settings/Models/components/modals/local-models/LocalRuntimePanel.tsx)
- [console/src/pages/Settings/Models/components/modals/local-models/huggingface.svg](console/src/pages/Settings/Models/components/modals/local-models/huggingface.svg)
- [console/src/pages/Settings/Models/components/modals/local-models/modelscope.png](console/src/pages/Settings/Models/components/modals/local-models/modelscope.png)
- [docs/local-piccolo.md](docs/local-piccolo.md)
- [scripts/piccolo_runtime.py](scripts/piccolo_runtime.py)
- [src/qwenpaw/app/routers/local_models.py](src/qwenpaw/app/routers/local_models.py)
- [src/qwenpaw/cli/shutdown_cmd.py](src/qwenpaw/cli/shutdown_cmd.py)
- [src/qwenpaw/cli/windows_shutdown.py](src/qwenpaw/cli/windows_shutdown.py)
- [src/qwenpaw/local_models/llamacpp.py](src/qwenpaw/local_models/llamacpp.py)
- [src/qwenpaw/local_models/manager.py](src/qwenpaw/local_models/manager.py)
- [src/qwenpaw/local_models/model_manager.py](src/qwenpaw/local_models/model_manager.py)
- [tests/unit/app/test_shutdown_lifecycle.py](tests/unit/app/test_shutdown_lifecycle.py)
- [tests/unit/cli/test_app_cmd.py](tests/unit/cli/test_app_cmd.py)
- [tests/unit/cli/test_cli_shutdown.py](tests/unit/cli/test_cli_shutdown.py)
- [tests/unit/local_models/test_model_manager.py](tests/unit/local_models/test_model_manager.py)
- [tests/unit/local_models/test_model_manager_gap_paths.py](tests/unit/local_models/test_model_manager_gap_paths.py)

</details>



## Purpose and Scope

This page covers QwenPaw’s local model inference subsystem built around a managed `llama.cpp` runtime server (`LlamaCppBackend`), multi-source GGUF model downloading supporting Hugging Face and ModelScope (`ModelManager`), persistent local configurations (`LocalModelManager`), and the React-based management components (`LocalModelManageModal`, `LocalRuntimePanel`, `LocalModelRow`). It details process lifecycle management, environment installation checks, model recommendation logic based on system memory, FastAPI router endpoints, and integration with agent decision compaction and Piccolo models.

Sources: [src/qwenpaw/local_models/llamacpp.py:59-137](), [src/qwenpaw/local_models/model_manager.py:94-161](), [src/qwenpaw/local_models/manager.py:41-60](), [src/qwenpaw/app/routers/local_models.py:156-221]()

---

## Overview and Architecture

The local inference subsystem bridges high-level agent requirements (such as local chat generation or decision evaluation via Piccolo) with a locally hosted binary execution environment. The architecture is partitioned between the Python backend (`LocalModelManager`, `LlamaCppBackend`, `ModelManager`) and the React web console (`LocalModelManageModal`, `LocalRuntimePanel`, `LocalModelRow`).

### Core Components Matrix

| Subsystem / Concern | Code Entity | Role & Implementation Summary |
|---|---|---|
| Local Runtime Facade | `LocalModelManager` (`src/qwenpaw/local_models/manager.py`) | Single entry point coordinating `ModelManager` and `LlamaCppBackend`, managing persistent settings (`LocalModelConfig`). |
| Backend Model Manager | `ModelManager` (`src/qwenpaw/local_models/model_manager.py`) | Manages local GGUF model discovery, catalog recommendations based on host memory, and multi-source downloading (`DownloadSource`). |
| Llama.cpp Runtime Backend | `LlamaCppBackend` (`src/qwenpaw/local_models/llamacpp.py`) | Manages the `llama-server` binary lifecycle, platform compatibility checks, environment updates, process launching, and health monitoring. |
| FastAPI Router | `router` (`src/qwenpaw/app/routers/local_models.py`) | Exposes REST endpoints (`/local-models/...`) for server status, downloads, configuration persistence, and start/stop control. |
| Management UI Modal & Panel | `LocalModelManageModal`, `LocalRuntimePanel` (`console/src/pages/Settings/Models/components/modals/local-models/LocalRuntimePanel.tsx`) | React components providing tabs for catalog browsing, download progress tracking, and engine updates. |
| Model Row UI Element | `LocalModelRow` (`console/src/pages/Settings/Models/components/modals/local-models/LocalModelRow.tsx`) | Granular row item rendering download triggers, server start/stop buttons, and deletion actions per model entity. |

Sources: [src/qwenpaw/local_models/llamacpp.py:59-137](), [src/qwenpaw/local_models/model_manager.py:94-161](), [src/qwenpaw/local_models/manager.py:41-60](), [src/qwenpaw/app/routers/local_models.py:156-221](), [console/src/pages/Settings/Models/components/modals/local-models/LocalModelRow.tsx:28-118]()

### Natural Language to Code Entity Space

**Diagram: Local Inference Architecture Mapping**

```mermaid
flowchart LR
    User["User Model Management"] --> Modal["LocalModelManageModal"]
    Modal --> API["FastAPI router in src/qwenpaw/app/routers/local_models.py"]
    API --> Facade["LocalModelManager in src/qwenpaw/local_models/manager.py"]
    Facade --> Manager["ModelManager in src/qwenpaw/local_models/model_manager.py"]
    Facade --> Backend["LlamaCppBackend in src/qwenpaw/local_models/llamacpp.py"]
    Manager --> HF["HuggingFace / ModelScope API"]
    Backend --> Server["llama-server ManagedProcess"]
```

Sources: [src/qwenpaw/local_models/llamacpp.py:59-137](), [src/qwenpaw/local_models/model_manager.py:94-161](), [src/qwenpaw/local_models/manager.py:41-60](), [src/qwenpaw/app/routers/local_models.py:156-221]()

---

## Model Management & GGUF Downloads (`ModelManager`)

The `ModelManager` class (`[src/qwenpaw/local_models/model_manager.py:94-161]`) coordinates local storage under `DEFAULT_LOCAL_PROVIDER_DIR / "models"` and provides dynamic model recommendations based on host memory detection (`_detect_available_memory_gb()`).

### Download Sources & Resolution

Models can be fetched from multiple origins defined in the `DownloadSource` enum (`[src/qwenpaw/local_models/model_manager.py:52-57]()`):
- `HUGGINGFACE`: Downloads directly from Hugging Face Hub repositories.
- `MODELSCOPE`: Downloads from the ModelScope mirror.
- `AUTO`: Attempts Hugging Face first, falling back to ModelScope if unreachable.

The helper function `repository_for_source(repo_id: str, source: DownloadSource)` (`[src/qwenpaw/local_models/model_manager.py:59-74]()`) resolves official mirror namespaces (such as `agentscope-ai` vs `AgentScope`) depending on the active download source.

### Memory-Based Recommendations

`get_recommended_models()` inspects host RAM to suggest appropriate quantization tiers (`[src/qwenpaw/local_models/model_manager.py:109-197]()`):
- **< 4 GB RAM**: Returns no local recommendations.
- **4–8 GB RAM**: Recommends `QwenPaw-Flash-2B` (`Q4_K_M` or `Q8_0`).
- **9–16 GB RAM**: Recommends `QwenPaw-Flash-4B`.
- **17–24+ GB RAM**: Recommends `QwenPaw-Flash-9B`, scaling up to `27B` and `35B` variants for systems with 24GB to 48GB+ RAM.

**Diagram: Model Recommendation Code Data Flow**

```mermaid
flowchart TD
    Init["ModelManager.get_recommended_models"] --> CheckRAM["ModelManager._detect_available_memory_gb"]
    CheckRAM -->|"< 4GB"| Empty["Return []"]
    CheckRAM -->|"4-8GB"| Tier1["Recommend 2B LocalModelInfo"]
    CheckRAM -->|"9-16GB"| Tier2["Recommend 4B LocalModelInfo"]
    CheckRAM -->|">= 24GB"| Tier3["Recommend 9B / 27B / 35B LocalModelInfo"]
```

Sources: [src/qwenpaw/local_models/model_manager.py:109-197]()

---

## Inference Engine Lifecycle (`LlamaCppBackend`)

The `LlamaCppBackend` class (`[src/qwenpaw/local_models/llamacpp.py:59-137]`) manages the installation, binary verification, version checking, and process supervision of the `llama-server` executable.

### Installation and Version Checks

- `check_llamacpp_installation()` (`[src/qwenpaw/local_models/llamacpp.py:98-103]()`) verifies whether `llama-server` (or `llama-server.exe` on Windows) exists within `DEFAULT_LOCAL_PROVIDER_DIR / "bin"`.
- `check_llamacpp_installability()` (`[src/qwenpaw/local_models/llamacpp.py:105-117]()`) validates OS constraints (such as macOS version >= 13.3 requirements) and architecture specifications.
- `has_update(latest_version)` (`[src/qwenpaw/local_models/llamacpp.py:142-159]()`) compares local release metadata against the pinned runtime release definitions (`runtime_release.py`).

### Server Process Supervision

The backend tracks running server states via `get_server_status()` (`[src/qwenpaw/local_models/llamacpp.py:124-132]()`), returning running status flags, process PIDs, active ports, and model names. Atexit hooks (`_shutdown_server_at_exit`, `[src/qwenpaw/local_models/llamacpp.py:85-85]()`) ensure child subprocesses terminate cleanly when QwenPaw shuts down.

**Diagram: LlamaCppBackend Process Lifecycle**

```mermaid
flowchart TD
    Check["LlamaCppBackend.check_llamacpp_installation"] -->|Not Found| Download["LlamaCppBackend.start_download"]
    Check -->|Installed| Validate["LlamaCppBackend.check_llamacpp_installability"]
    Validate --> Start["LlamaCppBackend._create_server_process"]
    Start --> Monitor["ManagedProcess supervision"]
    Monitor --> Status["LlamaCppBackend.get_server_status"]
    Monitor --> Exit["LlamaCppBackend._shutdown_server_at_exit"]
```

Sources: [src/qwenpaw/local_models/llamacpp.py:85-132](), [src/qwenpaw/local_models/llamacpp.py:142-172]()

---

## UI Implementation & State (`LocalModelManageModal`)

The React component `LocalModelManageModal` along with `LocalRuntimePanel` (`[console/src/pages/Settings/Models/components/modals/local-models/LocalRuntimePanel.tsx:27-33]()`) and `LocalModelRow` (`[console/src/pages/Settings/Models/components/modals/local-models/LocalModelRow.tsx:28-118]()`) provide the user interface for monitoring and controlling local inference.

### State Management & Polling

The modal maintains component state for:
- Local model catalog lists (`local_models`)
- Download progress for both engine and model packages (`llamacppDownload`, `modelDownload`)
- Server operational metrics (`serverStatus`, `serverUpdateStatus`)
- Advanced configuration parameters (`maxContextLength`, `serverPort`, `generateKwargsText`)

It utilizes backend API endpoints defined in `src/qwenpaw/app/routers/local_models.py` (`[src/qwenpaw/app/routers/local_models.py:156-221]()`) to synchronize server health, installation state (`ServerStatus`), and download percentages.

### Configuration Validation

- **Context Length**: Enforces integer values $\ge 32,768$, defaulting to `65,536` via `LocalModelConfig` (`[src/qwenpaw/local_models/manager.py:23-38]()`).
- **Server Port**: Validated within port bounds `1` to `65,535` (`[src/qwenpaw/app/routers/local_models.py:136-141]()`).
- **Generation Parameters**: Parses and validates JSON inputs for `generate_kwargs`.

Sources: [src/qwenpaw/local_models/manager.py:23-38](), [src/qwenpaw/app/routers/local_models.py:136-221](), [console/src/pages/Settings/Models/components/modals/local-models/LocalModelRow.tsx:28-118](), [console/src/pages/Settings/Models/components/modals/local-models/LocalRuntimePanel.tsx:27-33]()

---

## Local Decision & Piccolo Support

Beyond standard chat inference, QwenPaw supports local decision models (such as the Piccolo model family) utilized for tool review and context compaction (`docs/local-piccolo.md`).

Local decision models evaluate binary classification and structured prompts through AgentScope's Jev classifier interface, interacting with the managed `llama.cpp` instance via specialized prompt boundaries and logits evaluation (`docs/local-piccolo.md`).

Sources: [docs/local-piccolo.md:1-45]()

---

# Page: Model Factory & Message Normalization

# Model Factory & Message Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/types/tokenUsage.ts](console/src/api/types/tokenUsage.ts)
- [console/src/pages/Settings/TokenUsage/components/DataTables.tsx](console/src/pages/Settings/TokenUsage/components/DataTables.tsx)
- [console/src/pages/Settings/TokenUsage/hooks/useDataAggregation.ts](console/src/pages/Settings/TokenUsage/hooks/useDataAggregation.ts)
- [src/qwenpaw/agents/context/base.py](src/qwenpaw/agents/context/base.py)
- [src/qwenpaw/agents/context/decision_compaction.py](src/qwenpaw/agents/context/decision_compaction.py)
- [src/qwenpaw/agents/context/overflow_recovery.py](src/qwenpaw/agents/context/overflow_recovery.py)
- [src/qwenpaw/agents/model_factory.py](src/qwenpaw/agents/model_factory.py)
- [src/qwenpaw/agents/react_agent.py](src/qwenpaw/agents/react_agent.py)
- [src/qwenpaw/agents/utils/message_request_normalizer.py](src/qwenpaw/agents/utils/message_request_normalizer.py)
- [src/qwenpaw/exceptions.py](src/qwenpaw/exceptions.py)
- [src/qwenpaw/providers/capping_formatter.py](src/qwenpaw/providers/capping_formatter.py)
- [src/qwenpaw/providers/error_utils.py](src/qwenpaw/providers/error_utils.py)
- [src/qwenpaw/providers/fallback_chat_model.py](src/qwenpaw/providers/fallback_chat_model.py)
- [src/qwenpaw/providers/model_capability_cache.py](src/qwenpaw/providers/model_capability_cache.py)
- [src/qwenpaw/providers/model_error_policy.py](src/qwenpaw/providers/model_error_policy.py)
- [src/qwenpaw/providers/model_resolution.py](src/qwenpaw/providers/model_resolution.py)
- [src/qwenpaw/providers/retry_chat_model.py](src/qwenpaw/providers/retry_chat_model.py)
- [src/qwenpaw/token_usage/buffer.py](src/qwenpaw/token_usage/buffer.py)
- [src/qwenpaw/token_usage/manager.py](src/qwenpaw/token_usage/manager.py)
- [src/qwenpaw/token_usage/model_wrapper.py](src/qwenpaw/token_usage/model_wrapper.py)
- [src/qwenpaw/token_usage/storage.py](src/qwenpaw/token_usage/storage.py)
- [src/qwenpaw/utils/image_resize.py](src/qwenpaw/utils/image_resize.py)
- [tests/unit/agents/context/test_decision_compaction.py](tests/unit/agents/context/test_decision_compaction.py)
- [tests/unit/agents/test_context_overflow_recovery.py](tests/unit/agents/test_context_overflow_recovery.py)
- [tests/unit/agents/test_create_model_and_formatter_override.py](tests/unit/agents/test_create_model_and_formatter_override.py)
- [tests/unit/agents/test_cross_provider_normalization.py](tests/unit/agents/test_cross_provider_normalization.py)
- [tests/unit/agents/test_message_request_normalizer.py](tests/unit/agents/test_message_request_normalizer.py)
- [tests/unit/agents/test_model_factory_message_normalization.py](tests/unit/agents/test_model_factory_message_normalization.py)
- [tests/unit/agents/test_model_factory_video_capping.py](tests/unit/agents/test_model_factory_video_capping.py)
- [tests/unit/agents/test_react_agent_audio_fallback.py](tests/unit/agents/test_react_agent_audio_fallback.py)
- [tests/unit/agents/test_react_agent_media_strip.py](tests/unit/agents/test_react_agent_media_strip.py)
- [tests/unit/agents/test_react_agent_scroll_seen.py](tests/unit/agents/test_react_agent_scroll_seen.py)
- [tests/unit/providers/test_capping_formatter.py](tests/unit/providers/test_capping_formatter.py)
- [tests/unit/providers/test_fallback_chat_model.py](tests/unit/providers/test_fallback_chat_model.py)
- [tests/unit/providers/test_model_error_policy.py](tests/unit/providers/test_model_error_policy.py)
- [tests/unit/providers/test_model_metadata.py](tests/unit/providers/test_model_metadata.py)
- [tests/unit/providers/test_retry_chat_model.py](tests/unit/providers/test_retry_chat_model.py)
- [tests/unit/token_usage/test_token_usage.py](tests/unit/token_usage/test_token_usage.py)

</details>



## Purpose & Scope

This page describes how QwenPaw creates provider-backed AgentScope chat models, adapts message history for provider requests, prepares media, recovers from selected request failures, applies retry and rate-limit controls, and records token usage. The persisted conversation uses AgentScope `Msg` objects; request-time normalization works on copies so repairs do not alter stored history. [src/qwenpaw/agents/model_factory.py:1-8](), [src/qwenpaw/agents/utils/message_request_normalizer.py:1-8]()

Sources: [src/qwenpaw/agents/model_factory.py:1-8](), [src/qwenpaw/agents/utils/message_request_normalizer.py:1-8]()

---

## Model Creation and Configuration

`src/qwenpaw/agents/model_factory.py` is the model-construction boundary. It imports AgentScope formatter and model types, `ProviderManager`, model-slot override resolution, retry and rate-limit configuration, capability helpers, and the token-recording wrapper. `_create_provider_model(provider, model_id)` calls `provider.get_chat_model_instance(model_id)`; when a model-creation observer is installed, it notifies the observer before creation and captures the resulting model afterward. [src/qwenpaw/agents/model_factory.py:23-73](), [src/qwenpaw/agents/model_factory.py:85-97]()

The factory also imports formatters for OpenAI chat, OpenAI responses, DashScope, and optional Anthropic and Gemini support. Its media preparation helpers include `_read_local_media`, which checks a local file’s size before reading and base64-encoding it, and `_MediaReference`, which identifies a mutable message-list slot holding URL-backed media. [src/qwenpaw/agents/model_factory.py:23-47](), [src/qwenpaw/agents/model_factory.py:148-198]()

### Construction responsibilities

| Concern | Code entity | Role |
|---|---|---|
| Provider model creation | `_create_provider_model` | Obtains a chat model instance from the selected provider; supports an optional creation observer. [src/qwenpaw/agents/model_factory.py:85-97]() |
| Provider and model selection | `ProviderManager`, `resolve_model_slot_override` | Factory dependencies for provider access and model-slot override resolution. [src/qwenpaw/agents/model_factory.py:49-57]() |
| Formatter families | `OpenAIChatFormatter`, `OpenAIResponseFormatter`, `DashScopeChatFormatter`, optional `AnthropicChatFormatter`, optional `GeminiChatFormatter` | AgentScope formatter types available to the factory. [src/qwenpaw/agents/model_factory.py:23-43]() |
| Media capping | `CappingFormatterMixin`, `MAX_INLINE_MEDIA_BYTES` | Formatter-side media handling dependencies. [src/qwenpaw/agents/model_factory.py:58-60]() |
| Retry and rate-limit policy | `RetryChatModel`, `RetryConfig`, `RateLimitConfig` | Model wrapper and configuration types imported by the factory. [src/qwenpaw/agents/model_factory.py:67-70]() |
| Usage recording | `TokenRecordingModelWrapper` | Wrapper imported by the factory for token usage accounting. [src/qwenpaw/agents/model_factory.py:72-73]() |

### Diagram: Model Selection and Construction — Natural Language Space to Code Entity Space

```mermaid
flowchart LR
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserIntent["Select provider and model"]
        Override["Optional model-slot override"]
        UserIntent --> Override
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        Resolve["resolve_model_slot_override"]
        Manager["ProviderManager"]
        Create["_create_provider_model"]
        Model["provider.get_chat_model_instance"]
        Formatters["OpenAIChatFormatter"]
        Retry["RetryChatModel"]
        Usage["TokenRecordingModelWrapper"]
        Override --> Resolve
        Resolve --> Manager
        Manager --> Create
        Create --> Model
        Model --> Formatters
        Model --> Retry
        Retry --> Usage
    end
```

Sources: [src/qwenpaw/agents/model_factory.py:23-73](), [src/qwenpaw/agents/model_factory.py:85-97]()

---

## Message Normalization

`message_request_normalizer.py` defines request-time normalization helpers. Its module contract is explicit: session history remains AgentScope `Msg` objects, and normalization creates a copy before request-specific repair or multimodal downgrade. The normalizer recognizes media block types `image`, `audio`, `video`, and `file`; it also distinguishes media MIME prefixes and PDF documents. [src/qwenpaw/agents/utils/message_request_normalizer.py:1-8](), [src/qwenpaw/agents/utils/message_request_normalizer.py:26-40]()

Provider-specific tool-use fields are handled according to the target family. `extra_content` is treated as Gemini-specific and retained only for Gemini; `raw_input`, an AgentScope stream-parsing artifact, is stripped. These edits are intended for already-cloned messages, not stored history. [src/qwenpaw/agents/utils/message_request_normalizer.py:37-43](), [src/qwenpaw/agents/utils/message_request_normalizer.py:171-190]()

The normalizer can also track historical media omitted after a request-body-size rejection. `mark_media_omitted_after_overflow` records eligible historical media block IDs in message metadata, while `_omit_rejected_media` replaces those blocks in request copies with explanatory text. The omission logic preserves original assets and the active turn; marking does not itself write to disk or update `history.db`. [src/qwenpaw/agents/utils/message_request_normalizer.py:82-133](), [src/qwenpaw/agents/utils/message_request_normalizer.py:136-168]()

### Normalization rules

| Rule | Behavior |
|---|---|
| Copy before repair | The module’s stated contract keeps persisted `Msg` history intact while producing a normalized request copy. [src/qwenpaw/agents/utils/message_request_normalizer.py:1-8]() |
| Media classification | Recognizes `image`, `audio`, `video`, and `file` block types, plus image/audio/video MIME prefixes and PDF documents. [src/qwenpaw/agents/utils/message_request_normalizer.py:26-35]() |
| Provider-only fields | Preserves Gemini `extra_content` only for the Gemini target family; strips `raw_input`. [src/qwenpaw/agents/utils/message_request_normalizer.py:37-43](), [src/qwenpaw/agents/utils/message_request_normalizer.py:171-190]() |
| Overflow omissions | Marks eligible historical media IDs after body-size rejection and substitutes request-copy placeholders for marked blocks. [src/qwenpaw/agents/utils/message_request_normalizer.py:82-133](), [src/qwenpaw/agents/utils/message_request_normalizer.py:136-168]() |
| Nested content | Scans top-level content and nested `tool_result.output` or `hint.hint` lists for media-bearing blocks. [src/qwenpaw/agents/utils/message_request_normalizer.py:68-80]() |

### Diagram: Persisted Conversation to Provider Request — Natural Language Space to Code Entity Space

```mermaid
flowchart LR
    subgraph Natural_Language_Space ["Natural Language Space"]
        History["Stored conversation history"]
        Request["Provider request payload"]
        History --> Request
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        Msgs["AgentScopeMsgObjects"]
        Clone["normalize_messages_for_model_request"]
        Fields["_clean_provider_specific_fields"]
        Overflow["mark_media_omitted_after_overflow"]
        Omit["_omit_rejected_media"]
        Format["FormatterBaseFormat"]
        Msgs --> Clone
        Clone --> Fields
        Overflow --> Omit
        Fields --> Omit
        Omit --> Format
    end
```

Sources: [src/qwenpaw/agents/model_factory.py:44-46](), [src/qwenpaw/agents/utils/message_request_normalizer.py:1-8](), [src/qwenpaw/agents/utils/message_request_normalizer.py:68-80](), [src/qwenpaw/agents/utils/message_request_normalizer.py:82-190]()

---

## Media Attachment Capping

The factory imports `CappingFormatterMixin` and `MAX_INLINE_MEDIA_BYTES` from `capping_formatter.py`. Its local-media helper `_read_local_media(path, max_bytes)` checks whether the path is a file, obtains its size, and avoids reading the file when it exceeds the configured byte limit. Otherwise, it reads the bytes and returns a base64-encoded representation in `_LocalMediaRead`. [src/qwenpaw/agents/model_factory.py:58-60](), [src/qwenpaw/agents/model_factory.py:148-186]()

`_MediaReference` represents a URL-backed media block by retaining the message list, block index, block, source, and media kind. The factory also imports image sizing and resizing helpers (`get_max_image_pixels`, `resize_base64_image`) and media-path helpers for local paths and file URLs. [src/qwenpaw/agents/model_factory.py:74-83](), [src/qwenpaw/agents/model_factory.py:189-198]()

When media is promoted from a tool result, `_stabilize_promoted_tool_result_media_identifiers` rewrites formatter-generated labels into deterministic `qwenpaw-media-…` identifiers. It derives the short digest from the item index, media type, and source value. The source comments identify this as a temporary compatibility workaround for AgentScope versions that emit random promoted-media identifiers. [src/qwenpaw/agents/model_factory.py:100-134]()

### Media preparation characteristics

| Concern | Implementation detail |
|---|---|
| Inline byte limit | `MAX_INLINE_MEDIA_BYTES` is passed as the default `max_bytes` for `_read_local_media`. [src/qwenpaw/agents/model_factory.py:58-60](), [src/qwenpaw/agents/model_factory.py:166-170]() |
| Oversize local files | `_read_local_media` returns a result with no encoded content when the file exceeds the positive byte limit. [src/qwenpaw/agents/model_factory.py:166-180]() |
| Local encoding | Files within the limit are read and base64-encoded. [src/qwenpaw/agents/model_factory.py:181-186]() |
| Image dimensions | Image pixel-limit and base64-resize helpers are imported for image processing. [src/qwenpaw/agents/model_factory.py:74-77]() |
| Stable promoted-media labels | `_stabilize_promoted_tool_result_media_identifiers` computes a SHA-256-derived identifier and rewrites matching labels. [src/qwenpaw/agents/model_factory.py:100-134]() |

Sources: [src/qwenpaw/agents/model_factory.py:58-60](), [src/qwenpaw/agents/model_factory.py:74-83](), [src/qwenpaw/agents/model_factory.py:100-134](), [src/qwenpaw/agents/model_factory.py:148-198]()

---

## Retry, Fallback, and Rate-Limited Chat Models

### `RetryChatModel`

`RetryChatModel` is documented as a wrapper for `ChatModelBase` that retries LLM API calls on transient errors such as rate limits, timeouts, and connection failures. `RetryConfig` supplies retry enablement, maximum retries, and exponential-backoff base and cap values. [src/qwenpaw/providers/retry_chat_model.py:1-5](), [src/qwenpaw/providers/retry_chat_model.py:145-153]()

The retry module imports `is_retryable_same_model` as the same-model retry policy. `_is_retryable` explicitly excludes `StreamCleanupPendingError` and deferred-cleanup `StreamIdleTimeoutError` cases before consulting that policy. HTTP 429 detection is separate and uses extracted status codes. [src/qwenpaw/providers/retry_chat_model.py:51-56](), [src/qwenpaw/providers/retry_chat_model.py:178-190]()

Streaming calls have additional lifecycle handling. The module documents semaphore ownership transfer from `__call__` to `_consume_stream_with_slot`, release after the first stream chunk, and cancellation-safe release tracking. It also defines stream idle and cleanup-pending errors. [src/qwenpaw/providers/retry_chat_model.py:14-23](), [src/qwenpaw/providers/retry_chat_model.py:111-143]()

### Rate limiting

`RateLimitConfig` defines maximum concurrency, maximum queries per minute, pause duration after a 429, jitter range, and slot-acquisition timeout. Its documentation states that a global `LLMRateLimiter` singleton is initialized on first call and shared by subsequent callers. [src/qwenpaw/providers/retry_chat_model.py:155-176]()

The retry module imports `LLMRateLimiter` and `get_rate_limiter`; its module documentation describes a global semaphore for concurrent calls and coordinated pauses after 429 responses to reduce simultaneous retries. [src/qwenpaw/providers/retry_chat_model.py:7-12](), [src/qwenpaw/providers/retry_chat_model.py:56-57]()

Sources: [src/qwenpaw/providers/retry_chat_model.py:1-23](), [src/qwenpaw/providers/retry_chat_model.py:51-57](), [src/qwenpaw/providers/retry_chat_model.py:111-190]()

---

## Token Usage Accounting Subsystem

`TokenRecordingModelWrapper` wraps an AgentScope `ChatModelBase`. It forwards the wrapped model’s credential, model, parameters, stream setting, and context size to the base class, and preserves the wrapped formatter because AgentScope may consult `agent.model.formatter` before model calls. [src/qwenpaw/token_usage/model_wrapper.py:63-96]()

When usage is present, `_record_usage` reads non-negative input and output token counts, cache-read and cache-write counts, and determines whether cache metrics are supported for the wrapped model. It creates a `_UsageEvent` containing provider ID, model name, date/time, cache fields, and the current usage agent ID, then enqueues the event through `get_token_usage_manager().enqueue(event)`. [src/qwenpaw/token_usage/model_wrapper.py:113-164]()

Cache metrics fail closed for unrecognized AgentScope adapter module paths. For Anthropic models, the eligible-input denominator includes prompt, cache-read, and cache-write tokens; for other recognized adapters, cache counts exceeding prompt tokens cause cache metrics to be treated as unobserved. [src/qwenpaw/token_usage/model_wrapper.py:16-29](), [src/qwenpaw/token_usage/model_wrapper.py:32-60]()

### Usage data flow

| Stage | Data or behavior |
|---|---|
| Model response | `ChatUsage` is read for input, output, cache-input, and cache-creation token counts. [src/qwenpaw/token_usage/model_wrapper.py:113-128]() |
| Cache interpretation | `_cache_usage_metrics` validates whether cache usage is observable and computes an eligible-input denominator. [src/qwenpaw/token_usage/model_wrapper.py:32-60]() |
| Event creation | `_UsageEvent` includes provider/model identity, token counts, timestamps, cache fields, and agent identity. [src/qwenpaw/token_usage/model_wrapper.py:148-162]() |
| Buffer handoff | The wrapper enqueues the event through `get_token_usage_manager().enqueue(event)` without awaiting. [src/qwenpaw/token_usage/model_wrapper.py:163-165]() |
| Session-facing data | The wrapper also assembles a usage dictionary with prompt, completion, total, and cache metrics. [src/qwenpaw/token_usage/model_wrapper.py:166-183]() |

Sources: [src/qwenpaw/token_usage/model_wrapper.py:16-60](), [src/qwenpaw/token_usage/model_wrapper.py:63-96](), [src/qwenpaw/token_usage/model_wrapper.py:113-183]()

---

## Appendix: Key Classes and Functions

| Name | File / lines | Description |
|---|---|---|
| `_create_provider_model` | `src/qwenpaw/agents/model_factory.py:85-97` | Creates a model through `provider.get_chat_model_instance` and optionally reports it to a model-creation observer. |
| `_stabilize_promoted_tool_result_media_identifiers` | `src/qwenpaw/agents/model_factory.py:100-134` | Rewrites promoted tool-result media labels to deterministic identifiers. |
| `_read_local_media` | `src/qwenpaw/agents/model_factory.py:166-186` | Checks and reads a local media file, encoding it when it fits the byte limit. |
| `_MediaReference` | `src/qwenpaw/agents/model_factory.py:189-198` | Describes a URL-backed media block’s list slot, source, and kind. |
| `normalize_messages_for_model_request` | `src/qwenpaw/agents/utils/message_request_normalizer.py:1-8` | Request-normalization entry point imported by the model factory; the module contract specifies copy-based request repair. |
| `mark_media_omitted_after_overflow` | `src/qwenpaw/agents/utils/message_request_normalizer.py:118-133` | Marks eligible historical media IDs after provider body-size rejection. |
| `_clean_provider_specific_fields` | `src/qwenpaw/agents/utils/message_request_normalizer.py:171-190` | Removes provider-only fields that should not cross provider families. |
| `RetryConfig` | `src/qwenpaw/providers/retry_chat_model.py:145-153` | Configures retry enablement, retry count, and backoff bounds. |
| `RateLimitConfig` | `src/qwenpaw/providers/retry_chat_model.py:155-176` | Configures concurrency, QPM, 429 pause/jitter, and acquisition timeout. |
| `TokenRecordingModelWrapper` | `src/qwenpaw/token_usage/model_wrapper.py:63-96` | Wraps a chat model and preserves its AgentScope-facing model attributes and formatter. |
| `_record_usage` | `src/qwenpaw/token_usage/model_wrapper.py:113-165` | Converts response usage into an event and enqueues it for accounting. |

Sources: [src/qwenpaw/agents/model_factory.py:85-198](), [src/qwenpaw/agents/utils/message_request_normalizer.py:1-8](), [src/qwenpaw/agents/utils/message_request_normalizer.py:118-190](), [src/qwenpaw/providers/retry_chat_model.py:145-190](), [src/qwenpaw/token_usage/model_wrapper.py:63-165]()

---

# Page: Channel Integrations

# Channel Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/app/channels/base.py](src/qwenpaw/app/channels/base.py)
- [src/qwenpaw/app/channels/console/channel.py](src/qwenpaw/app/channels/console/channel.py)
- [src/qwenpaw/app/channels/manager.py](src/qwenpaw/app/channels/manager.py)
- [src/qwenpaw/token_usage/__init__.py](src/qwenpaw/token_usage/__init__.py)
- [src/qwenpaw/token_usage/turn_usage.py](src/qwenpaw/token_usage/turn_usage.py)

</details>



QwenPaw provides a unified channel layer enabling messaging integrations to bridge platform-specific event inputs and outputs to agent processing workflows [src/qwenpaw/app/channels/base.py:69-88](). `BaseChannel` defines the common lifecycle and transport abstraction, while `ChannelManager` coordinates channel workers, registries, and the unified queue [src/qwenpaw/app/channels/manager.py:27-33](). 

For implementation and configuration details, see [Channel Architecture & Configuration](#5.1), [Supported Platforms](#5.2), and [QwenPaw Mail Subsystem](#5.3).

Sources: [src/qwenpaw/app/channels/base.py:69-88](), [src/qwenpaw/app/channels/manager.py:27-33]()

---

## BaseChannel Architecture Overview

`BaseChannel` binds an incoming event handler to a channel implementation, supplying shared facilities for message rendering, optional streaming, and debounce control [src/qwenpaw/app/channels/base.py:62-81](). `ChannelManager` serves as the framework owner, managing channel handles and routing payloads through `UnifiedQueueManager` [src/qwenpaw/app/channels/manager.py:49-78]().

The following diagram bridges natural language channel concepts to code entities like `BaseChannel` and `ChannelManager`:

```mermaid
graph LR
    User[""User Message Input""] --> Plat[""MatrixPlatform / ConsoleChannel""]
    Plat --> BC[""BaseChannel (src/qwenpaw/app/channels/base.py)""]
    BC --> PH[""ProcessHandler""]
    PH --> CM[""ChannelManager (src/qwenpaw/app/channels/manager.py)""]
```

Sources: [src/qwenpaw/app/channels/base.py:62-81](), [src/qwenpaw/app/channels/manager.py:49-78]()

---

## Channel Catalog and Official Execution

Channel plugins are discovered via catalog routines and instantiated through isolated proxies or official execution context projections [src/qwenpaw/plugins/official_execution_context.py:23-81](). The framework supports multiple official channel types—including DingTalk, Feishu, Matrix, and Telegram—validated against standardized channel contracts [tests/unit/channels/test_channel_host.py:71-115]().

The following diagram maps catalog configuration lookups to concrete execution proxies like `IsolatedChannelProxy`:

```mermaid
graph LR
    Catalog[""get_configurable_channel_catalog""] --> Desc[""describe_channel""]
    Desc --> Proj[""project_official_execution""]
    Proj --> Proxy[""IsolatedChannelProxy (src/qwenpaw/app/channels/isolated_proxy.py)""]
```

Sources: [src/qwenpaw/app/channels/catalog.py](), [src/qwenpaw/plugins/official_execution_context.py:23-81](), [tests/unit/channels/test_channel_host.py:71-115]()

---

## Supported Platforms Overview

QwenPaw integrates a wide array of enterprise and consumer messaging platforms. These include DingTalk, Feishu, WeCom, WeChat, QQ/OneBot, Discord, Telegram, Matrix, Mattermost, iMessage, MQTT, XiaoYi, Yuanbao, Azure Bot, Slack, SIP/VoIP, and Voice/Twilio [tests/unit/channels/test_channel_host.py:71-94](). 

For platform-specific credentials, transport modes (such as Feishu WebSocket or DingTalk Stream), and configuration fields, see [Supported Platforms](#5.2).

Sources: [tests/unit/channels/test_channel_host.py:71-94]()

---

## Child Pages

- **[Channel Architecture & Configuration](#5.1)** — Covers `BaseChannel` lifecycle, `AgentRequest`/`Response` flow, isolated proxies, message rendering, debounce, access control, QR-code authentication, and the `ChannelDrawer` UI.
- **[Supported Platforms](#5.2)** — Covers platform-specific implementations and configuration parameters for DingTalk, Feishu, Matrix, Telegram, and other messaging/voice channels.
- **[QwenPaw Mail Subsystem](#5.3)** — Covers the mailbox agent, `packages/qwenpawmail-mcp`, mail backend, triage rules, sender policy, and mail MCP driver launch.

Sources: [src/qwenpaw/app/channels/base.py:84-88](), [src/qwenpaw/app/channels/manager.py:27-33]()

---

# Page: Channel Architecture & Configuration

# Channel Architecture & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/channel.ts](console/src/api/modules/channel.ts)
- [console/src/api/types/agent.ts](console/src/api/types/agent.ts)
- [console/src/api/types/channel.ts](console/src/api/types/channel.ts)
- [console/src/locales/en.json](console/src/locales/en.json)
- [console/src/locales/id.json](console/src/locales/id.json)
- [console/src/locales/ja.json](console/src/locales/ja.json)
- [console/src/locales/pt-BR.json](console/src/locales/pt-BR.json)
- [console/src/locales/ru.json](console/src/locales/ru.json)
- [console/src/locales/vi.json](console/src/locales/vi.json)
- [console/src/locales/zh.json](console/src/locales/zh.json)
- [console/src/pages/Agent/Config/components/EmbeddingModelCard.tsx](console/src/pages/Agent/Config/components/EmbeddingModelCard.tsx)
- [console/src/pages/Agent/Config/components/ReMeLightMemoryCard.test.tsx](console/src/pages/Agent/Config/components/ReMeLightMemoryCard.test.tsx)
- [console/src/pages/Agent/Config/components/ReMeLightMemoryCard.tsx](console/src/pages/Agent/Config/components/ReMeLightMemoryCard.tsx)
- [console/src/pages/Chat/index.tsx](console/src/pages/Chat/index.tsx)
- [console/src/pages/Control/Channels/components/ChannelDrawer.tsx](console/src/pages/Control/Channels/components/ChannelDrawer.tsx)
- [console/src/pages/Control/Channels/components/QrcodeAuthBlock.tsx](console/src/pages/Control/Channels/components/QrcodeAuthBlock.tsx)
- [console/src/pages/Control/Channels/components/useChannelQrcode.ts](console/src/pages/Control/Channels/components/useChannelQrcode.ts)
- [src/qwenpaw/app/channels/base.py](src/qwenpaw/app/channels/base.py)
- [src/qwenpaw/app/channels/console/channel.py](src/qwenpaw/app/channels/console/channel.py)
- [src/qwenpaw/app/channels/manager.py](src/qwenpaw/app/channels/manager.py)
- [src/qwenpaw/app/channels/qrcode_auth_handler.py](src/qwenpaw/app/channels/qrcode_auth_handler.py)
- [src/qwenpaw/app/channels/renderer.py](src/qwenpaw/app/channels/renderer.py)
- [src/qwenpaw/cli/tui/app.py](src/qwenpaw/cli/tui/app.py)
- [src/qwenpaw/cli/tui/widgets/messages.py](src/qwenpaw/cli/tui/widgets/messages.py)
- [src/qwenpaw/config/config.py](src/qwenpaw/config/config.py)
- [src/qwenpaw/token_usage/__init__.py](src/qwenpaw/token_usage/__init__.py)
- [src/qwenpaw/token_usage/turn_usage.py](src/qwenpaw/token_usage/turn_usage.py)
- [src/qwenpaw/utils/markdown_cjk.py](src/qwenpaw/utils/markdown_cjk.py)
- [tests/unit/app/channels/__init__.py](tests/unit/app/channels/__init__.py)
- [tests/unit/app/channels/test_access_control.py](tests/unit/app/channels/test_access_control.py)
- [tests/unit/app/channels/test_command_registry.py](tests/unit/app/channels/test_command_registry.py)
- [tests/unit/app/channels/test_renderer.py](tests/unit/app/channels/test_renderer.py)
- [tests/unit/app/channels/test_schema.py](tests/unit/app/channels/test_schema.py)
- [tests/unit/app/channels/test_unified_queue_manager.py](tests/unit/app/channels/test_unified_queue_manager.py)
- [tests/unit/utils/test_markdown_cjk.py](tests/unit/utils/test_markdown_cjk.py)

</details>



## Purpose and Scope

This page describes the shared channel layer (`BaseChannel`), message flow across the channel-agent boundary, the `IsolatedChannelProxy` architecture for subprocess-isolated platform runtimes, message rendering, debounce logic, access control, QR-code authentication handlers, and the `ChannelDrawer` console UI. Platform-specific setup instructions belong in the platform documentation; this page focuses on the common architecture and configuration surface. `[src/qwenpaw/app/channels/base.py:60-208]()` `[src/qwenpaw/app/channels/isolated_proxy.py:1-174]()` `[console/src/pages/Control/Channels/components/ChannelDrawer.tsx:164-180]()`

Sources: `src/qwenpaw/app/channels/base.py`, `src/qwenpaw/app/channels/isolated_proxy.py`, `console/src/pages/Control/Channels/components/ChannelDrawer.tsx`

---

## 1. BaseChannel Lifecycle & Core Logic

`BaseChannel` is the shared abstraction for receiving messages from a platform, constructing agent requests, and rendering agent responses back to that platform. Platform integrations provide protocol-specific event handling and delivery; channel configuration supplies common behavior such as enablement, message presentation, and debouncing. `[src/qwenpaw/app/channels/base.py:60-208]()`

### Initialization and Core Properties

The base class initializes common channel behavior from its configuration. Relevant properties include `enabled`, `bot_prefix`, access-control settings, debounce behavior, and media directories. `[src/qwenpaw/app/channels/base.py:122-168]()`

| Concern | Configuration or implementation detail |
|---|---|
| Enablement | `enabled` determines whether the channel should be active. `[src/qwenpaw/app/channels/base.py:122-136]()` |
| Bot-directed messages | `bot_prefix` filters or detects direct bot addressing. `[src/qwenpaw/app/channels/base.py:122-136]()` |
| Access control | `dm_policy`, `group_policy`, `allow_from`, and `require_mention` govern message admission. `[src/qwenpaw/app/channels/base.py:122-150]()` |
| Event batching | `_debounce_seconds` and `no_text_debounce` manage message burst accumulation. `[src/qwenpaw/app/channels/base.py:140-208]()` |
| Media handling | `media_dir` manages inbound and outbound attachments. `[src/qwenpaw/app/channels/base.py:122-136]()` |
| Response presentation | Settings like `show_thinking`, `show_tool_calls`, and `show_tool_results` control output verbosity. `[src/qwenpaw/app/channels/renderer.py:47-110]()` |

Sources: `src/qwenpaw/app/channels/base.py`, `src/qwenpaw/app/channels/renderer.py`

### Isolated Channel Proxy (`IsolatedChannelProxy`)

For channel plugins running in separate subprocesses or sandboxed environments, `IsolatedChannelProxy` provides an SDK-free `BaseChannel` adapter that routes operations over JSON-RPC while maintaining queueing, policies, and agent execution in the parent process. `[src/qwenpaw/app/channels/isolated_proxy.py:1-174]()`

Sources: `src/qwenpaw/app/channels/isolated_proxy.py`

### Start and Stop Lifecycle

`start()` and `stop()` are the base lifecycle hooks for channel runtime activity. Channel implementations use these hooks to manage platform connection loops or listeners. `[src/qwenpaw/app/channels/base.py:100-115]()`

Sources: `src/qwenpaw/app/channels/base.py`

### Message Consumption and Session Resolution

`consume_one(raw_payload)` processes incoming platform events, normalizes payloads via `normalize_inbound_event()`, resolves conversation context through `resolve_session_id()`, and submits work to the agent loop. `[src/qwenpaw/app/channels/base.py:60-75]()` `[src/qwenpaw/app/channels/isolated_proxy.py:198-204]()`

Sources: `src/qwenpaw/app/channels/base.py`, `src/qwenpaw/app/channels/isolated_proxy.py`

### Diagram 1: Lifecycle and Message Intake Across Code Entities

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PlatformEvent["Platform event message"]
        SessionContext["Conversation session context"]
        AgentWork["Agent request execution"]
        PlatformReply["Platform native response"]
    end

    subgraph "Code_Entity_Space"
        ConsumeOne["BaseChannel.consume_one()"]
        ResolveSession["BaseChannel.resolve_session_id()"]
        Lifecycle["BaseChannel.start() and BaseChannel.stop()"]
        RenderMessage["BaseChannel.render_message()"]
        Proxy["IsolatedChannelProxy"]
    end

    PlatformEvent --> ConsumeOne
    ConsumeOne --> ResolveSession
    ResolveSession --> SessionContext
    SessionContext --> AgentWork
    AgentWork --> RenderMessage
    RenderMessage --> PlatformReply
    Proxy -.-> ConsumeOne
    Proxy -.-> Lifecycle
    ResolveSession -.-> SessionContext
```

Sources: `src/qwenpaw/app/channels/base.py:60-208`, `src/qwenpaw/app/channels/isolated_proxy.py:1-174`

---

## 2. AgentRequest / AgentResponse Flow

The interaction between external channels and the agent runtime is structured around `AgentRequest` and `AgentResponse` structures. The channel receives events, builds standard representations, and dispatches them into the agent session loop. `[console/src/api/types/agent.ts:1-7]()`

### Diagram 2: AgentRequest and AgentResponse Flow

```mermaid
sequenceDiagram
    participant Platform as "MessagingPlatform"
    participant Channel as "BaseChannel"
    participant Proxy as "IsolatedChannelProxy"
    participant Agent as "QwenPawAgent"

    Platform->>Channel: "Raw platform event"
    Channel->>Proxy: "Forward via JSON-RPC"
    Proxy->>Channel: "consume_one(raw_payload)"
    Channel->>Channel: "resolve_session_id()"
    Channel->>Agent: "Submit AgentRequest"
    Agent-->>Channel: "AgentResponse / Delta"
    Channel->>Channel: "render_message()"
    Channel->>Platform: "Deliver formatted reply"
```

Sources: `src/qwenpaw/app/channels/base.py:60-164`, `src/qwenpaw/app/channels/isolated_proxy.py:173-211`, `console/src/api/types/agent.ts:1-7`

---

## 3. Debounce and Processing Logic

Messaging platforms frequently fragment single user expressions into multiple rapid events. `BaseChannel` implements a debouncing mechanism to accumulate incoming parts per session before dispatching execution.

* `_pending_content_by_session`: Stores unacknowledged or accumulating chunks per session identifier. `[src/qwenpaw/app/channels/isolated_proxy.py:108-123]()`
* `_debounce_seconds`: Configurable window to batch incoming fragments. `[src/qwenpaw/app/channels/base.py:140-208]()`
* `no_text_debounce`: Optional override flag to bypass text buffering for interactive terminals or low-latency transports. `[src/qwenpaw/app/channels/base.py:194-208]()`

Sources: `src/qwenpaw/app/channels/base.py`, `src/qwenpaw/app/channels/isolated_proxy.py`

---

## 4. Access Control & Policies

Channel configurations define strict access policies to control unauthorized agent invocation.

| Parameter | Role |
|---|---|
| `dm_policy` | Direct message access policy (`open`, `whitelist`, `closed`). `[src/qwenpaw/app/channels/base.py:122-150]()` |
| `group_policy` | Group message access policy. `[src/qwenpaw/app/channels/base.py:122-150]()` |
| `allow_from` | Allowed sender identifier list. `[src/qwenpaw/app/channels/base.py:122-150]()` |
| `require_mention` | Enforces explicit bot mention (@bot) inside group chats. `[src/qwenpaw/app/channels/base.py:122-150]()` |

Sources: `src/qwenpaw/app/channels/base.py`

---

## 5. QR-Code Authentication Handler

For integrations requiring interactive authentication (such as web-based or protocol-bridged platforms), the backend `qrcode_auth_handler.py` module exposes authentication polling and payload delivery. In the web console, `ChannelDrawer` embeds `QrcodeAuthBlock` to render pairing QR-codes directly inside the configuration panel. `[src/qwenpaw/app/channels/qrcode_auth_handler.py]()` `[console/src/pages/Control/Channels/components/ChannelDrawer.tsx:24-26]()` `[console/src/pages/Control/Channels/components/QrcodeAuthBlock.tsx]()`

Sources: `src/qwenpaw/app/channels/qrcode_auth_handler.py`, `console/src/pages/Control/Channels/components/ChannelDrawer.tsx`, `console/src/pages/Control/Channels/components/QrcodeAuthBlock.tsx`

---

## 6. ChannelDrawer UI & Configuration Architecture

Operators manage channel configurations via the Web Console under **Control → Channels**, which interacts with the FastAPI backend through `channelApi`. `[console/src/pages/Control/Channels/components/ChannelDrawer.tsx:164-180]()`

### Diagram 3: Configuration UI and Runtime Code Entities

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Configure["Operator adjusts channel settings"]
        Persist["Save configuration to disk"]
        Runtime["Channel runtime activates"]
    end

    subgraph "Code_Entity_Space"
        Drawer["ChannelDrawer.tsx"]
        QRBlock["QrcodeAuthBlock.tsx"]
        ApiModule["channel.ts"]
        ConfigModel["config.py"]
        BaseChannel["BaseChannel"]
    end

    Configure --> Drawer
    Drawer --> QRBlock
    Drawer --> ApiModule
    ApiModule --> ConfigModel
    ConfigModel --> Persist
    Persist --> Runtime
    Runtime --> BaseChannel
```

Sources: `console/src/pages/Control/Channels/components/ChannelDrawer.tsx:164-180`, `src/qwenpaw/config/config.py:219-242`, `src/qwenpaw/app/channels/base.py:60-120`

---

# Page: Supported Platforms

# Supported Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/channel/matrix/README.md](plugins/channel/matrix/README.md)
- [plugins/channel/matrix/qwenpaw_channel_matrix/platform.py](plugins/channel/matrix/qwenpaw_channel_matrix/platform.py)
- [plugins/channel/matrix/qwenpaw_channel_matrix/state.py](plugins/channel/matrix/qwenpaw_channel_matrix/state.py)
- [pyproject.toml](pyproject.toml)
- [src/qwenpaw/plugins/official_execution_context.py](src/qwenpaw/plugins/official_execution_context.py)
- [tests/unit/channels/test_channel_host.py](tests/unit/channels/test_channel_host.py)
- [tests/unit/channels/test_matrix.py](tests/unit/channels/test_matrix.py)
- [tests/unit/channels/test_matrix_recovery.py](tests/unit/channels/test_matrix_recovery.py)
- [tests/unit/channels/test_matrix_state.py](tests/unit/channels/test_matrix_state.py)
- [website/public/docs/channels.en.md](website/public/docs/channels.en.md)
- [website/public/docs/channels.zh.md](website/public/docs/channels.zh.md)

</details>



## Purpose and Scope

This page describes the platform-specific implementations and runtime architectures for QwenPaw's channel ecosystem, covering all 18 supported messaging platforms: DingTalk, Feishu, WeCom, WeChat, QQ/OneBot, Discord, Telegram, Matrix, Mattermost, iMessage, MQTT, XiaoYi, Yuanbao, Azure Bot, Slack, SIP/VoIP, and Voice/Twilio. It details transport mechanisms, state management, encryption, and official execution path projections.

Sources: [tests/unit/channels/test_channel_host.py:65-94](), [src/qwenpaw/plugins/official_execution_context.py:23-81]()

---

## Platform Inventory and Code-Space Mapping

The QwenPaw channel catalog registers 18 official channels, mapping natural language platform identifiers to internal channel keys and plugin packages [tests/unit/channels/test_channel_host.py:65-94](). Optional channel dependencies are bundled via Python extras [pyproject.toml:161-203]().

### Natural Language Space to Code Entity Space: Channel Registrations

```mermaid
graph LR
  subgraph "Natural Language Space"
    NL_DingTalk["DingTalk"]
    NL_Feishu["Feishu / Lark"]
    NL_Matrix["Matrix"]
    NL_QQ["QQ / OneBot"]
    NL_WeChat["WeChat"]
    NL_Azure["Azure Bot"]
    NL_SIP["SIP / VoIP"]
  end

  subgraph "Code Entity Space"
    CE_DingTalk["dingtalk plugin / DingTalkTransport\nplugins/channel/dingtalk/"]
    CE_Feishu["feishu plugin\nplugins/channel/feishu/"]
    CE_Matrix["matrix plugin / MatrixStateStore\nplugins/channel/matrix/"]
    CE_QQ["qq / onebot plugins\nsrc/qwenpaw/plugins/official_execution_context.py"]
    CE_WeChat["wechat plugin\nsrc/qwenpaw/plugins/official_execution_context.py"]
    CE_Azure["azure_bot plugin\nsrc/qwenpaw/plugins/official_execution_context.py"]
    CE_SIP["sip channel key\nsrc/qwenpaw/plugins/official_execution_context.py"]
  end

  NL_DingTalk --> CE_DingTalk
  NL_Feishu --> CE_Feishu
  NL_Matrix --> CE_Matrix
  NL_QQ --> CE_QQ
  NL_WeChat --> CE_WeChat
  NL_Azure --> CE_Azure
  NL_SIP --> CE_SIP
```

Sources: [tests/unit/channels/test_channel_host.py:65-94](), [src/qwenpaw/plugins/official_execution_context.py:23-81]()

---

## Detailed Platform Implementations

### DingTalk
DingTalk utilizes Stream-mode reception via `dingtalk-stream` and Open API endpoints for outbound delivery. 
- **Message Chunking**: Oversized markdown replies are processed to ensure GFM tables remain renderable within DingTalk size constraints.
- **AI Cards**: Supported via `AICardPendingStore` managed in transport layers, tracking active interactive cards with processing and recovery templates.

Sources: [website/public/docs/channels.en.md:15-110]()

### Feishu (Lark)
Feishu communicates via **WebSocket long-connection** for event reception (no public IP required) and Open API for message delivery. It handles text, image, and file payloads, passing `chat_id` and `message_id` into message metadata for group context tracking.

Sources: [website/public/docs/channels.en.md:135-189]()

### Matrix
The Matrix channel plugin uses `matrix-nio` with E2EE (End-to-End Encryption) support and a workspace-isolated state storage architecture [plugins/channel/matrix/README.md:1-45]().
- **`MatrixStateStore`**: Manages account credentials, sync tokens, and encryption databases under `workspace_dir/channel_state/matrix/<sha256>/` [plugins/channel/matrix/qwenpaw_channel_matrix/state.py:56-74]().
- **Device Locking**: Employs file advisory locks via `plugin_install_lock` to ensure mutually exclusive runtime access per workspace and device identity [plugins/channel/matrix/qwenpaw_channel_matrix/state.py:78-88]().
- **HTML Rendering**: Markdown is converted to sanitized Matrix HTML using `markdown-it-py` and `linkify-it-py` [plugins/channel/matrix/qwenpaw_channel_matrix/platform.py:149-194]().

Sources: [plugins/channel/matrix/README.md:1-45](), [plugins/channel/matrix/qwenpaw_channel_matrix/state.py:56-88](), [plugins/channel/matrix/qwenpaw_channel_matrix/platform.py:149-194]()

### Other Platforms (WeCom, WeChat, QQ/OneBot, Discord, Telegram, Mattermost, iMessage, MQTT, XiaoYi, Yuanbao, Azure Bot, Slack, SIP/VoIP, Voice/Twilio)
Each supported platform implements the `BaseChannel` protocol or descriptor adapter, wrapping platform-specific SDKs (e.g., `discord-py`, `python-telegram-bot`, `slack-bolt`, `twilio`, `pyVoIP`, `paho-mqtt`, `lark-oapi`) to normalize incoming events into `AgentRequest` and outbound messages into `AgentResponse`.

Sources: [pyproject.toml:161-203](), [tests/unit/channels/test_channel_host.py:65-94]()

---

## Matrix State Management & Isolation

### Natural Language Space to Code Entity Space: Matrix State Flow

```mermaid
graph LR
  subgraph "Natural Language Space"
    NL_Workspace["Agent Workspace Session"]
    NL_Migration["Legacy State Migration"]
  end

  subgraph "Code Entity Space"
    CE_Store["MatrixStateStore\nplugins/channel/matrix/qwenpaw_channel_matrix/state.py"]
    CE_Lock["plugin_install_lock\nplugins/install_lock.py"]
    CE_Platform["MatrixPlatform\nplugins/channel/matrix/qwenpaw_channel_matrix/platform.py"]
  end

  NL_Workspace --> CE_Store
  CE_Store --> CE_Lock
  NL_Migration --> CE_Store
  CE_Store --> CE_Platform
```

Sources: [plugins/channel/matrix/qwenpaw_channel_matrix/state.py:56-88](), [plugins/channel/matrix/qwenpaw_channel_matrix/platform.py:236-237]()

---

## Official Execution Context and Path Projections

The host projects platform-specific environment variables and file paths via `project_official_execution()` without mutating saved configurations on disk [src/qwenpaw/plugins/official_execution_context.py:23-81]().

| Channel Key | Projected Paths / Environment Variables | Source Reference |
|---|---|---|
| `imessage` | `db_path` (defaults to `~/Library/Messages/chat.db`), `media_dir` | [src/qwenpaw/plugins/official_execution_context.py:16-19](), [47-52]() |
| `mqtt` | `tls_ca_certs`, `tls_certfile`, `tls_keyfile` | [src/qwenpaw/plugins/official_execution_context.py:17]() |
| `wechat` | `bot_token_file` | [src/qwenpaw/plugins/official_execution_context.py:18](), [53-57]() |
| `qq` | `QQ_API_BASE`, `QQ_TOKEN_URL`, `QQ_PORTAL_HOST` | [src/qwenpaw/plugins/official_execution_context.py:20](), [39-44]() |
| `sip` | `DASHSCOPE_API_KEY` injection | [src/qwenpaw/plugins/official_execution_context.py:45-46]() |
| `azure_bot` | `legacy_reference_owner` migration mapping | [src/qwenpaw/plugins/official_execution_context.py:61-75]() |

Sources: [src/qwenpaw/plugins/official_execution_context.py:23-81]()

---

# Page: QwenPaw Mail Subsystem

# QwenPaw Mail Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/pack-tauri/qwenpaw.spec](scripts/pack-tauri/qwenpaw.spec)
- [src/qwenpaw/app/mail/driver_config.py](src/qwenpaw/app/mail/driver_config.py)
- [src/qwenpaw/app/mail/monitor.py](src/qwenpaw/app/mail/monitor.py)
- [src/qwenpaw/tauri/cli_entry.py](src/qwenpaw/tauri/cli_entry.py)
- [src/qwenpaw/tauri/entry.py](src/qwenpaw/tauri/entry.py)
- [src/qwenpaw/tauri/env.py](src/qwenpaw/tauri/env.py)
- [tests/unit/app/mail/test_driver_config.py](tests/unit/app/mail/test_driver_config.py)
- [tests/unit/app/mail/test_monitor.py](tests/unit/app/mail/test_monitor.py)
- [tests/unit/routers/test_agents_mail_validation.py](tests/unit/routers/test_agents_mail_validation.py)
- [tests/unit/tauri/test_cli_entry.py](tests/unit/tauri/test_cli_entry.py)
- [tests/unit/tauri/test_entry.py](tests/unit/tauri/test_entry.py)
- [tests/unit/tauri/test_pyinstaller_spec.py](tests/unit/tauri/test_pyinstaller_spec.py)

</details>



## Purpose and Scope

The QwenPaw Mail Subsystem integrates external email mailboxes into agent workspaces. It bridges IMAP/SMTP mail servers with the agent runtime via the standalone `qwenpawmail-mcp` package [src/qwenpaw/app/mail/driver_config.py:14-16](), automated driver card generation [src/qwenpaw/app/mail/driver_config.py:146-195](), real-time push monitoring using IMAP IDLE [src/qwenpaw/app/mail/monitor.py:2-19](), and rule-based triage coupled with agent wake-up loops [src/qwenpaw/app/mail/monitor.py:10-18](). In frozen desktop builds, the subsystem delegates internal MCP execution through the bundled CLI entry point [src/qwenpaw/tauri/cli_entry.py:22-26]().

Sources: [src/qwenpaw/app/mail/driver_config.py:14-195](), [src/qwenpaw/app/mail/monitor.py:2-19](), [src/qwenpaw/tauri/cli_entry.py:22-26]()

---

## Mail MCP Driver Launch and Configuration (`driver_config.py`)

The mail subsystem manages MCP (Model Context Protocol) driver cards that allow agents to interact with mail servers securely without hardcoding plaintext credentials in configuration files [src/qwenpaw/app/mail/driver_config.py:2-3](). 

### Key Functions and Configuration Flow

- `resolve_qwenpawmail_endpoint()`: Resolves the command and arguments to launch the mail MCP server. It checks for the `QWENPAWMAIL_PYTHON` environment override, detects whether the backend is frozen (PyInstaller bundle) using `sys.frozen` to invoke the bundled CLI with `--internal-mail-mcp`, or falls back to the installed `qwenpawmail_mcp` Python module [src/qwenpaw/app/mail/driver_config.py:56-70](), [src/qwenpaw/tauri/cli_entry.py:22-26]().
- `build_qwenpawmail_env()`: Constructs environment variables for the MCP subprocess. It maps credential references (`auth_code`) to secret-free bindings and populates IMAP/SMTP host/port settings from enterprise mail provider profiles [src/qwenpaw/app/mail/driver_config.py:106-143]().
- `generate_qwenpawmail_driver_card()`: Persists mail credentials securely in `credentials.yaml` via `save_agent_mail_credentials()` and publishes a secret-free driver card at `drivers/mcp/qwenpawmail.yaml` [src/qwenpaw/app/mail/driver_config.py:146-195]().

Sources: [src/qwenpaw/app/mail/driver_config.py:56-195](), [src/qwenpaw/tauri/cli_entry.py:22-26]()

**Diagram: Mail Driver Card Generation & Endpoint Resolution**
```mermaid
sequenceDiagram
    participant API as "Agent Router / App"
    participant Generator as "generate_qwenpawmail_driver_card"
    participant Resolver as "resolve_qwenpawmail_endpoint"
    participant CredStore as "save_agent_mail_credentials"
    participant CardFile as "drivers/mcp/qwenpawmail.yaml"

    API->>Generator: "generate_qwenpawmail_driver_card(workspace_dir, mail)"
    Generator->>CredStore: "save_agent_mail_credentials(workspace_dir, mail)"
    Generator->>Resolver: "resolve_qwenpawmail_endpoint()"
    alt "Frozen PyInstaller Build"
        Resolver-->>Generator: "Executable CLI + --internal-mail-mcp"
    else "Standard Python Environment"
        Resolver-->>Generator: "python + -m qwenpawmail_mcp"
    end
    Generator->>Generator: "build_qwenpawmail_env(mail, workspace_dir)"
    Generator->>CardFile: "Dump secret-free DriverCard YAML"
```
Sources: [src/qwenpaw/app/mail/driver_config.py:56-195]()

---

## Real-Time Mail Push Monitoring & Triage (`monitor.py`)

The `MailMonitorService` maintains a long-lived IMAP connection to the agent mailbox within a dedicated background worker thread [src/qwenpaw/app/mail/monitor.py:2-5](). New messages are detected via IMAP IDLE (`RFC 2177`), degrading to `NOOP + UID SEARCH` polling on network or command failures [src/qwenpaw/app/mail/monitor.py:6-8]().

### Three-Step Message Processing Pipeline

When a new message arrives, it traverses an ordered processing pipeline [src/qwenpaw/app/mail/monitor.py:9-19]():
1. **Deterministic Rules Engine**: Evaluates case-insensitive substring match rules (`MAIL_TRIAGE.md`) executing `mark_read` or `move` actions on the IMAP connection and emitting notification events [src/qwenpaw/app/mail/monitor.py:10-14]().
2. **Agent Wake-Up Pipeline**: Depending on the configured mode (`rules_then_agent` or `agent_all`), the agent is awakened by constructing a query using `_WAKE_PROMPT_TEMPLATE` and streaming it via `workspace.stream_query(req)` [src/qwenpaw/app/mail/monitor.py:15-18]().
3. **Unconditional Event Recording**: Appends an unconditional `new_email` event to the inbox store for tracking and auditing [src/qwenpaw/app/mail/monitor.py:19]().

Sources: [src/qwenpaw/app/mail/monitor.py:2-19]()

**Diagram: Mail Monitoring & Triage Pipeline (`MailMonitorService`)**
```mermaid
flowchart TD
    Monitor["MailMonitorService"] --> IDLE["IMAP IDLE / Poll"]
    IDLE --> NewMsg["New Message Detected"]
    NewMsg --> Step1["1. Deterministic Rules (MAIL_TRIAGE.md)"]
    Step1 --> Action["Execute mark_read / move"]
    Action --> Step2{"2. Mode Check (rules_then_agent / agent_all)"}
    Step2 -- "Wake Agent" --> Wake["Stream Query via _WAKE_PROMPT_TEMPLATE"]
    Step2 -- "Rules Only" --> Step3
    Wake --> Step3["3. Unconditional new_email Inbox Event"]
```
Sources: [src/qwenpaw/app/mail/monitor.py:2-19]()

---

## Sender Policy & Mail Access Control

Mail security is governed by sender validation routines and access control stores (`mail_access_control.json`) [website/public/docs/config.en.md:67-84](). Mail configurations undergo strict validation in `_validate_mail_config` to ensure domain consistency between account names and credentials, reject unsupported or malformed domains, and enforce push-rule count limits [tests/unit/routers/test_agents_mail_validation.py:65-212](). Enterprise mail providers (such as `tencent_exmail` or `aliyun_qiye`) support custom corporate domains while maintaining strict validation constraints [tests/unit/routers/test_agents_mail_validation.py:170-192]().

Sources: [tests/unit/routers/test_agents_mail_validation.py:65-212](), [website/public/docs/config.en.md:67-84]()

---

# Page: Web Console (Frontend)

# Web Console (Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/package-lock.json](console/package-lock.json)
- [console/package.json](console/package.json)
- [console/src/api/config.ts](console/src/api/config.ts)
- [console/src/api/modules/harness.test.ts](console/src/api/modules/harness.test.ts)
- [console/src/components/AgentSelector/AgentSelector.test.tsx](console/src/components/AgentSelector/AgentSelector.test.tsx)
- [console/src/components/AgentSelector/index.module.less](console/src/components/AgentSelector/index.module.less)
- [console/src/components/AgentSelector/index.tsx](console/src/components/AgentSelector/index.tsx)
- [console/src/components/AgentSelector/useAgentLongPress.ts](console/src/components/AgentSelector/useAgentLongPress.ts)
- [console/src/components/AgentStatusIndicator/AgentStatusIndicator.test.tsx](console/src/components/AgentStatusIndicator/AgentStatusIndicator.test.tsx)
- [console/src/components/AgentStatusIndicator/index.tsx](console/src/components/AgentStatusIndicator/index.tsx)
- [console/src/layouts/Header.tsx](console/src/layouts/Header.tsx)
- [console/src/layouts/MainLayout/MainLayout.accessibility.test.tsx](console/src/layouts/MainLayout/MainLayout.accessibility.test.tsx)
- [console/src/layouts/MainLayout/MainLayout.settings.test.tsx](console/src/layouts/MainLayout/MainLayout.settings.test.tsx)
- [console/src/layouts/MainLayout/index.tsx](console/src/layouts/MainLayout/index.tsx)
- [console/src/layouts/Sidebar.tsx](console/src/layouts/Sidebar.tsx)
- [console/src/layouts/constants.ts](console/src/layouts/constants.ts)
- [console/src/layouts/index.module.less](console/src/layouts/index.module.less)
- [console/src/layouts/registry/capabilities.test.ts](console/src/layouts/registry/capabilities.test.ts)
- [console/src/layouts/registry/capabilities.ts](console/src/layouts/registry/capabilities.ts)
- [console/src/main.tsx](console/src/main.tsx)
- [console/src/pages/Chat/OptionsPanel/defaultConfig.ts](console/src/pages/Chat/OptionsPanel/defaultConfig.ts)
- [console/src/pages/Settings/Models/useProviders.ts](console/src/pages/Settings/Models/useProviders.ts)
- [console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx](console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx)
- [console/src/pages/SettingsCenter/index.module.less](console/src/pages/SettingsCenter/index.module.less)
- [console/src/pages/SettingsCenter/index.module.test.ts](console/src/pages/SettingsCenter/index.module.test.ts)
- [console/src/pages/SettingsCenter/index.test.tsx](console/src/pages/SettingsCenter/index.test.tsx)
- [console/src/pages/SettingsCenter/index.tsx](console/src/pages/SettingsCenter/index.tsx)
- [console/src/pages/SettingsCenter/usePluginSettingsNavigation.ts](console/src/pages/SettingsCenter/usePluginSettingsNavigation.ts)
- [console/src/pages/SettingsCenter/useSidebarEntryGroups.ts](console/src/pages/SettingsCenter/useSidebarEntryGroups.ts)
- [console/src/plugins/hostExternals.ts](console/src/plugins/hostExternals.ts)
- [console/vite.config.ts](console/vite.config.ts)
- [website/src/pages/Home/components/QuickStart.tsx](website/src/pages/Home/components/QuickStart.tsx)

</details>



## Purpose and Scope

The Web Console is QwenPaw’s React Single Page Application (SPA) serving as the operator dashboard and desktop control interface. This page provides a high-level overview of the console's application shell, routing and authentication boundaries, build setup, and major page areas. Detailed implementation specifics for individual subsystems are covered in the designated child pages. [console/package.json:25-76](), [console/src/ConsoleApp.tsx:1-13]()

Sources: `console/package.json:25-76`, `console/src/ConsoleApp.tsx:1-13`

---

## System Overview

The console is built with React and React Router, orchestrated via Vite. Its UI component architecture combines Ant Design primitives with custom layout controllers. Application-wide states—such as theme contexts, plugin registries, user permissions, and internationalization—are injected at the root shell level [console/src/ConsoleApp.tsx:1-13](), [console/src/layouts/MainLayout/index.tsx:32-173]().

The `MainLayout` component acts as the primary layout coordinator, assembling the collapsible navigation sidebar, top header, status pollers, and routed content regions [console/src/layouts/MainLayout/index.tsx:32-173](), [console/src/layouts/Sidebar.tsx:123-126]().

**Diagram: Application Shell to Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Console Application Shell"]
        B["Layout Coordinator"]
        C["Sidebar Navigation"]
    end
    subgraph "Code Entity Space"
        D["ConsoleApp.tsx:1-13"]
        E["MainLayout/index.tsx:32-173"]
        F["Sidebar.tsx:123-126"]
    end
    A --> D
    D --> E
    E --> F
```

Sources: `console/src/ConsoleApp.tsx:1-13`, `console/src/layouts/MainLayout/index.tsx:32-173`, `console/src/layouts/Sidebar.tsx:123-126`

---

## Core Layout & Routing

`MainLayout` renders the primary navigational framework, evaluating the active route against the registry using `useRoutes()` and `pickSelectedKey()` [console/src/layouts/MainLayout/index.tsx:47-84](). The sidebar navigation filters menu definitions using agent capabilities and extension hooks [console/src/layouts/Sidebar.tsx:64-75](), [console/src/layouts/registry/capabilities.ts:62-82]().

The settings center subsystem utilizes dedicated navigation handlers to maintain context across plugins and search targets [console/src/pages/SettingsCenter/index.tsx:1-85](), [console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx:8-25](). For deep architectural details on plugin route integration, refer to [Plugin System & App Center](#6.4).

**Diagram: Settings and Navigation Capabilities to Code Entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        G["Settings Center & Search"]
        H["Agent Capability Filtering"]
    end
    subgraph "Code Entity Space"
        I["SettingsCenter/index.tsx:1-115"]
        J["SettingsSearchNavigation.tsx:8-25"]
        K["layouts/registry/capabilities.ts:62-82"]
    end
    G --> I
    I --> J
    H --> K
```

Sources: `console/src/layouts/MainLayout/index.tsx:47-84`, `console/src/layouts/Sidebar.tsx:64-75`, `console/src/layouts/registry/capabilities.ts:62-82`, `console/src/pages/SettingsCenter/index.tsx:1-115`, `console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx:8-25`

---

## API & Authentication

The frontend communicates with the FastAPI backend through centralized request wrappers [console/src/pages/SettingsCenter/index.tsx:42-42]() and modular API bindings [console/src/layouts/Sidebar.tsx:44-45](). Session tokens and authentication states are managed via helper utilities (`getApiToken`, `clearAuthToken`) [console/src/layouts/Sidebar.tsx:43-43](). Additionally, background polling services run continuously within `MainLayout` to synchronize agent statuses and notifications [console/src/layouts/MainLayout/index.tsx:129-133]().

Sources: `console/src/pages/SettingsCenter/index.tsx:42-42`, `console/src/layouts/Sidebar.tsx:43-45`, `console/src/layouts/MainLayout/index.tsx:129-133`

---

## Major Page Areas

The console interface is partitioned into several distinct functional areas, accessible via the sidebar and dynamic route registries [console/src/layouts/Sidebar.tsx:64-72](), [console/src/layouts/MainLayout/index.tsx:148-172]():

| Page Area | Scope & Purpose | Details Link |
|---|---|---|
| **Chat Interface** | Real-time messaging, session management, and assistant interactions. | [Chat Interface](#6.1) |
| **Agent Pages** | Workspace configurations, skills management, tools, and checkpoints. | [Agent Pages (Workspace, Skills, Tools, Config)](#6.2) |
| **Settings & Control Pages** | Global configuration, security settings, cron jobs, and diagnostics. | [Settings & Control Pages](#6.3) |
| **Plugin System & App Center** | Extension management, marketplace, and the windowed Desktop OS shell. | [Plugin System & App Center](#6.4) |

Sources: `console/src/layouts/Sidebar.tsx:64-72`, `console/src/layouts/MainLayout/index.tsx:148-172`

---

## Build Tooling & Development

Build processes, linting, and development servers are managed through Vite and configured via `console/package.json` [console/package.json:6-23]() and `console/vite.config.ts`. The build pipeline supports standard web deployments as well as bundled Tauri desktop targets.

Sources: `console/package.json:6-23`, `console/vite.config.ts:1-95`

---

## Child Pages

- [Chat Interface](#6.1) — Chat page, session API, message lifecycle, multimodal handling, and slash commands.
- [Agent Pages (Workspace, Skills, Tools, Config)](#6.2) — Agent-scoped workspace and configuration experiences.
- [Settings & Control Pages](#6.3) — Global settings and operational control pages.
- [Plugin System & App Center](#6.4) — Plugin architecture, App Center, and Desktop OS shell.
- [Internationalization & Locales](#6.5) — Console localization catalogs and translation key conventions.

Sources: `console/src/layouts/MainLayout/index.tsx:43-50`, `console/src/ConsoleApp.tsx:1-13`

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/chat.test.ts](console/src/api/modules/chat.test.ts)
- [console/src/api/modules/chat.ts](console/src/api/modules/chat.ts)
- [console/src/api/types/chat.ts](console/src/api/types/chat.ts)
- [console/src/components/SessionItem/SessionItem.test.tsx](console/src/components/SessionItem/SessionItem.test.tsx)
- [console/src/components/SessionItem/index.tsx](console/src/components/SessionItem/index.tsx)
- [console/src/components/SessionItem/sessionItem.module.less](console/src/components/SessionItem/sessionItem.module.less)
- [console/src/components/interaction/SettingsDrawer.module.less](console/src/components/interaction/SettingsDrawer.module.less)
- [console/src/features/project-directory/SessionProjectDirectory.module.less](console/src/features/project-directory/SessionProjectDirectory.module.less)
- [console/src/features/thinking/SessionThinking.test.tsx](console/src/features/thinking/SessionThinking.test.tsx)
- [console/src/features/thinking/SessionThinking.tsx](console/src/features/thinking/SessionThinking.tsx)
- [console/src/layouts/SidebarSessionList.test.tsx](console/src/layouts/SidebarSessionList.test.tsx)
- [console/src/layouts/SidebarSessionList.tsx](console/src/layouts/SidebarSessionList.tsx)
- [console/src/layouts/SidebarSettingsPanel.test.tsx](console/src/layouts/SidebarSettingsPanel.test.tsx)
- [console/src/layouts/sidebarSessionList.module.less](console/src/layouts/sidebarSessionList.module.less)
- [console/src/pages/Chat/ChatPage.coverage.test.tsx](console/src/pages/Chat/ChatPage.coverage.test.tsx)
- [console/src/pages/Chat/ModelSelector/ModelSelector.test.tsx](console/src/pages/Chat/ModelSelector/ModelSelector.test.tsx)
- [console/src/pages/Chat/ModelSelector/index.module.less](console/src/pages/Chat/ModelSelector/index.module.less)
- [console/src/pages/Chat/ModelSelector/index.tsx](console/src/pages/Chat/ModelSelector/index.tsx)
- [console/src/pages/Chat/ModelSelector/modelSelectorModels.test.ts](console/src/pages/Chat/ModelSelector/modelSelectorModels.test.ts)
- [console/src/pages/Chat/ModelSelector/modelSelectorModels.ts](console/src/pages/Chat/ModelSelector/modelSelectorModels.ts)
- [console/src/pages/Chat/approvalScope.test.ts](console/src/pages/Chat/approvalScope.test.ts)
- [console/src/pages/Chat/approvalScope.ts](console/src/pages/Chat/approvalScope.ts)
- [console/src/pages/Chat/chatInputDraft.test.ts](console/src/pages/Chat/chatInputDraft.test.ts)
- [console/src/pages/Chat/chatInputDraft.ts](console/src/pages/Chat/chatInputDraft.ts)
- [console/src/pages/Chat/components/ApprovalLevelToggle.tsx](console/src/pages/Chat/components/ApprovalLevelToggle.tsx)
- [console/src/pages/Chat/components/ApprovalToggle.test.tsx](console/src/pages/Chat/components/ApprovalToggle.test.tsx)
- [console/src/pages/Chat/components/ChatActionGroup/index.tsx](console/src/pages/Chat/components/ChatActionGroup/index.tsx)
- [console/src/pages/Chat/components/ChatSessionInitializer/ChatSessionInitializer.test.tsx](console/src/pages/Chat/components/ChatSessionInitializer/ChatSessionInitializer.test.tsx)
- [console/src/pages/Chat/components/ChatSessionInitializer/index.tsx](console/src/pages/Chat/components/ChatSessionInitializer/index.tsx)
- [console/src/pages/Chat/hooks/useAdvisorDecisionAvailability.test.tsx](console/src/pages/Chat/hooks/useAdvisorDecisionAvailability.test.tsx)
- [console/src/pages/Chat/hooks/useAdvisorDecisionAvailability.ts](console/src/pages/Chat/hooks/useAdvisorDecisionAvailability.ts)
- [console/src/pages/Chat/hooks/useCreateNewSession.test.tsx](console/src/pages/Chat/hooks/useCreateNewSession.test.tsx)
- [console/src/pages/Chat/hooks/useCreateNewSession.ts](console/src/pages/Chat/hooks/useCreateNewSession.ts)
- [console/src/pages/Chat/index.module.less](console/src/pages/Chat/index.module.less)
- [console/src/pages/Chat/index.module.test.ts](console/src/pages/Chat/index.module.test.ts)
- [console/src/pages/Chat/longTextPaste.integration.test.tsx](console/src/pages/Chat/longTextPaste.integration.test.tsx)
- [console/src/pages/Chat/sdkHostIntegration.test.tsx](console/src/pages/Chat/sdkHostIntegration.test.tsx)
- [console/src/pages/Chat/sdkSessionLifecycle.integration.test.tsx](console/src/pages/Chat/sdkSessionLifecycle.integration.test.tsx)
- [console/src/pages/Chat/sessionApi/index.ts](console/src/pages/Chat/sessionApi/index.ts)
- [console/src/pages/Chat/submissionBizParams.test.ts](console/src/pages/Chat/submissionBizParams.test.ts)
- [console/src/pages/Chat/submissionBizParams.ts](console/src/pages/Chat/submissionBizParams.ts)
- [console/src/pages/Chat/tests/agentSessionOwnership.test.ts](console/src/pages/Chat/tests/agentSessionOwnership.test.ts)
- [console/src/pages/Chat/tests/pendingUserMessage.test.ts](console/src/pages/Chat/tests/pendingUserMessage.test.ts)
- [console/src/pages/Chat/useChatInputDraft.test.tsx](console/src/pages/Chat/useChatInputDraft.test.tsx)
- [console/src/pages/Chat/utils.test.ts](console/src/pages/Chat/utils.test.ts)
- [console/src/pages/Chat/utils.ts](console/src/pages/Chat/utils.ts)
- [console/src/stores/messageQueueStore.test.ts](console/src/stores/messageQueueStore.test.ts)
- [console/src/stores/messageQueueStore.ts](console/src/stores/messageQueueStore.ts)
- [console/src/stores/sessionListStore.ts](console/src/stores/sessionListStore.ts)
- [console/src/styles/layout.test.ts](console/src/styles/layout.test.ts)
- [console/src/styles/tokens.css](console/src/styles/tokens.css)
- [console/src/styles/uiFontSizeCoverage.test.ts](console/src/styles/uiFontSizeCoverage.test.ts)
- [console/src/utils/sessionGroupModePreference.test.ts](console/src/utils/sessionGroupModePreference.test.ts)
- [console/src/utils/sessionGroupModePreference.ts](console/src/utils/sessionGroupModePreference.ts)
- [website/public/docs/commands.en.md](website/public/docs/commands.en.md)
- [website/public/docs/commands.zh.md](website/public/docs/commands.zh.md)

</details>



## Purpose and scope

Section 6.1 describes the Web Console chat surface and its implementation architecture, covering the session API adapter (`sessionApi`), message card lifecycle, multimodal URL resolution, IME and chat input handling, pending-message patching, slash commands and loop mode integration, session drawer/sidebar navigation, thinking controls, and the `ModelSelector` component [console/src/pages/Chat/index.tsx:1-172](), [console/src/pages/Chat/sessionApi/index.ts:1-43]().

Sources: [console/src/pages/Chat/index.tsx:1-172](), [console/src/pages/Chat/sessionApi/index.ts:1-43]()

---

## Architecture and session management (`SessionApi`)

The chat session adapter bridges the backend chat API (`chatApi`) with AgentScope's runtime web UI session definitions (`IAgentScopeRuntimeWebUISession` and `IAgentScopeRuntimeWebUISessionAPI`) [console/src/pages/Chat/sessionApi/index.ts:1-12](). Its `ExtendedSession` interface extends standard session types with backend identifiers (`realId`), status, timestamps, generation state, pinning/archiving flags, and hierarchy metadata (`groupId`, `parentSessionId`, `rootSessionId`) [console/src/pages/Chat/sessionApi/index.ts:63-106](). `SessionIdentity` decouples the SDK session ID from the channel, user ID, and chat ID [console/src/pages/Chat/sessionApi/index.ts:100-106]().

The adapter links message conversion and turn-usage hydration to global stores. `hydrateTurnUsageFromMessages()` invalidates the current turn, extracts snapshots from output message cards, and pushes them to `useTurnUsageStore` [console/src/pages/Chat/sessionApi/index.ts:14-22](), [console/src/pages/Chat/sessionApi/index.ts:37-43]().

### Natural-language system to code-entity bridge: chat session flow

```mermaid
flowchart LR
  User[""User selects chat session""] --> Sidebar[""SidebarSessionList.tsx""]
  Sidebar --> Event[""qwenpaw:sidebar-select-session""]
  Event --> Initializer[""ChatSessionInitializer""]
  Initializer --> StartSwitch[""sessionApi.startNewSwitch()""]
  Initializer --> Preload[""sessionApi.preloadSession()""]
  Preload --> EffectiveId[""sessionApi.getEffectiveSessionId()""]
  EffectiveId --> Route[""buildChatPath()""]
  Route --> Navigate[""navigate()""]
  Initializer --> SessionStore[""useSessionListStore.syncFromLibrary()""]
  ChatApi[""chatApi""] --> Resolve[""resolveChat()""]
  ChatApi --> GetChat[""getChat()""]
  ChatApi --> Status[""getChatStatus()""]
```

The sidebar emits selection events caught by `ChatSessionInitializer`, which preloads the session, resolves the effective identifier, and updates the router path while synchronizing SDK sessions into `useSessionListStore` [console/src/layouts/SidebarSessionList.tsx:1-65](), [console/src/pages/Chat/components/ChatSessionInitializer/index.tsx:18-33](), [console/src/pages/Chat/components/ChatSessionInitializer/index.tsx:46-100](), [console/src/api/modules/chat.ts:28-39](), [console/src/api/modules/chat.ts:108-139]().

Sources: [console/src/layouts/SidebarSessionList.tsx:1-65](), [console/src/pages/Chat/components/ChatSessionInitializer/index.tsx:18-33](), [console/src/pages/Chat/components/ChatSessionInitializer/index.tsx:46-100](), [console/src/api/modules/chat.ts:28-39](), [console/src/api/modules/chat.ts:108-139](), [console/src/pages/Chat/sessionApi/index.ts:1-106]()

---

## Message conversion and card lifecycle

`sessionApi/index.ts` translates backend flat message structures into the card-oriented UI format (`IAgentScopeRuntimeWebUIMessage`) [console/src/pages/Chat/sessionApi/index.ts:24-35](). It distinguishes user, assistant, and tool roles, utilizing response card identifiers (`AgentScopeRuntimeResponseCard`) [console/src/pages/Chat/sessionApi/index.ts:31-35](), [console/src/pages/Chat/sessionApi/index.ts:49-61]().

Key message conversion helpers:
- `generateId()`: Combines `Date.now()` with a cryptographically secure random base36 suffix generated via `crypto.getRandomValues()` [console/src/pages/Chat/sessionApi/index.ts:112-127]().
- `extractTextFromContent()`: Extracts and joins text blocks from content items or plain strings [console/src/pages/Chat/sessionApi/index.ts:152-161]().
- `contentToRequestParts()`: Maps content items into request-card parts (`{ type: "text", text, status: "created" }`) [console/src/pages/Chat/sessionApi/index.ts:183-192]().
- Timestamp Parsers: `parseTimestamp()` and `parseFinishedAt()` convert ISO/string metadata timestamps (`timestamp` and `finished_at`) into Unix epoch seconds [console/src/pages/Chat/sessionApi/index.ts:129-150]().

### Natural-language system to code-entity bridge: message conversion pipeline

```mermaid
flowchart TD
  BackendMessage[""Backend Message (Message)""] --> TextExtract[""extractTextFromContent()""]
  BackendMessage --> Time[""parseTimestamp()""]
  BackendMessage --> Finished[""parseFinishedAt()""]
  BackendMessage --> Parts[""contentToRequestParts()""]
  Parts --> RequestPart[""Request-card content part""]
  BackendMessage --> Role[""ROLE_USER / ROLE_ASSISTANT / ROLE_TOOL""]
  Role --> CardTypes[""CARD_RESPONSE / card conversion""]
  CardTypes --> UIMessage[""IAgentScopeRuntimeWebUIMessage""]
  UIMessage --> Hydrate[""hydrateTurnUsageFromMessages()""]
  Hydrate --> UsageStore[""useTurnUsageStore""]
```

Sources: [console/src/pages/Chat/sessionApi/index.ts:1-6](), [console/src/pages/Chat/sessionApi/index.ts:24-43](), [console/src/pages/Chat/sessionApi/index.ts:31-35](), [console/src/pages/Chat/sessionApi/index.ts:112-127](), [console/src/pages/Chat/sessionApi/index.ts:129-161](), [console/src/pages/Chat/sessionApi/index.ts:183-192]()

---

## Multimodal content and URL normalization

`resolveContentItemUrl()` normalizes media references for image, audio, video, and file items into displayable URLs [console/src/pages/Chat/sessionApi/index.ts:163-181](). `chatApi.uploadFile()` handles multipart form uploads to `/console/upload`, while `chatApi.filePreviewUrl()` constructs secure preview endpoints appending API tokens when needed [console/src/api/modules/chat.ts:15-24](), [console/src/api/modules/chat.ts:41-75]().

| Concern | Code entity | Responsibility |
|---|---|---|
| Display media resolution | `resolveContentItemUrl()` | Maps image/audio/video/file URLs using `toDisplayUrl()`. [console/src/pages/Chat/sessionApi/index.ts:163-181]() |
| Storage normalization | `normalizeContentUrls()` | Converts local paths to stored form via `toStoredName()`. [console/src/pages/Chat/utils.ts:150-183]() |
| File attachment upload | `chatApi.uploadFile()` | Posts multipart form data to `/console/upload`. [console/src/api/modules/chat.ts:41-59]() |
| Preview URL generation | `chatApi.filePreviewUrl()` | Constructs preview links with attached auth headers. [console/src/api/modules/chat.ts:61-75]() |

Sources: [console/src/pages/Chat/sessionApi/index.ts:163-181](), [console/src/pages/Chat/utils.ts:150-192](), [console/src/api/modules/chat.ts:15-24](), [console/src/api/modules/chat.ts:41-75]()

---

## Input, IME, and pending-message patching

The chat input subsystem integrates `useChatInputDraft` for preserving unsent drafts per session [console/src/pages/Chat/chatInputDraft.ts:1-56]() and supports IME composition events without premature submission [console/src/pages/Chat/index.module.less:11-46](). 

To prevent user message loss during the generation-completed-but-memory-not-flushed window, `sessionApi` caches outbound user messages via `setLastUserMessage()` and injects them via `patchLastUserMessage()` when remounting or switching sessions before backend history persistence catches up [console/src/pages/Chat/tests/pendingUserMessage.test.ts:1-38]().

Sources: [console/src/pages/Chat/chatInputDraft.ts:1-56](), [console/src/pages/Chat/tests/pendingUserMessage.test.ts:1-38](), [console/src/pages/Chat/index.module.less:11-46]()

---

## Slash commands and loop mode integration

Slash commands such as `/compact`, `/new`, `/clear`, and `/checkpoint` allow direct manipulation of conversation context and checkpoints without relying solely on LLM intent interpretation [website/public/docs/commands.en.md:1-45](). Loop mode execution is governed by `useLoopStore`, enabling multi-turn autonomous loops via `beginLoopModeSubmission()` and auto-completion tracking [console/src/pages/Chat/ChatPage.coverage.test.tsx:38-60]().

Sources: [website/public/docs/commands.en.md:1-45](), [console/src/pages/Chat/ChatPage.coverage.test.tsx:38-60]()

---

## Session navigation and session drawer

`SidebarSessionList` renders virtualized session lists using `react-window` with dedicated row renderers for group headers, date separators, and individual sessions [console/src/layouts/SidebarSessionList.tsx:1-95](). `ChatSessionInitializer` listens to sidebar navigation events (`qwenpaw:sidebar-select-session`), preloads sessions through `sessionApi.preloadSession()`, and routes the view accordingly [console/src/pages/Chat/components/ChatSessionInitializer/index.tsx:18-100]().

Sources: [console/src/layouts/SidebarSessionList.tsx:1-95](), [console/src/pages/Chat/components/ChatSessionInitializer/index.tsx:18-100]()

---

## Thinking controls and ModelSelector

`ModelSelector` manages model discovery, category tabs, and recent selections (`qwenpaw_model_selector_recent`), publishing effective maximum input lengths to `useTurnUsageStore` via `publishActiveMaxInputLength()` [console/src/pages/Chat/ModelSelector/index.tsx:63-94](), [console/src/pages/Chat/ModelSelector/index.tsx:150-153](). Thinking preferences for reasoning models are controlled via `setPendingThinking` and rendered using `SessionThinking` [console/src/features/thinking/SessionThinking.tsx:1-15]().

Sources: [console/src/pages/Chat/ModelSelector/index.tsx:63-94](), [console/src/pages/Chat/ModelSelector/index.tsx:150-153](), [console/src/features/thinking/SessionThinking.tsx:1-15]()

---

# Page: Agent Pages (Workspace, Skills, Tools, Config)

# Agent Pages (Workspace, Skills, Tools, Config)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/authHeaders.ts](console/src/api/authHeaders.ts)
- [console/src/api/modules/tools.ts](console/src/api/modules/tools.ts)
- [console/src/api/modules/workspace.test.ts](console/src/api/modules/workspace.test.ts)
- [console/src/api/modules/workspace.ts](console/src/api/modules/workspace.ts)
- [console/src/pages/Agent/Config/components/ReactAgentCard.tsx](console/src/pages/Agent/Config/components/ReactAgentCard.tsx)
- [console/src/pages/Agent/Config/components/index.ts](console/src/pages/Agent/Config/components/index.ts)
- [console/src/pages/Agent/Config/components/useEmbeddingVerification.test.tsx](console/src/pages/Agent/Config/components/useEmbeddingVerification.test.tsx)
- [console/src/pages/Agent/Config/components/useEmbeddingVerification.ts](console/src/pages/Agent/Config/components/useEmbeddingVerification.ts)
- [console/src/pages/Agent/Config/index.module.less](console/src/pages/Agent/Config/index.module.less)
- [console/src/pages/Agent/Config/index.tsx](console/src/pages/Agent/Config/index.tsx)
- [console/src/pages/Agent/Config/useAgentConfig.test.tsx](console/src/pages/Agent/Config/useAgentConfig.test.tsx)
- [console/src/pages/Agent/Config/useAgentConfig.tsx](console/src/pages/Agent/Config/useAgentConfig.tsx)
- [console/src/pages/Agent/Tools/index.module.less](console/src/pages/Agent/Tools/index.module.less)
- [console/src/pages/Agent/Tools/index.tsx](console/src/pages/Agent/Tools/index.tsx)
- [console/src/pages/Agent/Tools/useTools.ts](console/src/pages/Agent/Tools/useTools.ts)
- [console/src/pages/Control/Channels/index.module.less](console/src/pages/Control/Channels/index.module.less)
- [console/src/pages/Control/Channels/index.tsx](console/src/pages/Control/Channels/index.tsx)
- [console/src/pages/Settings/TokenUsage/index.module.less](console/src/pages/Settings/TokenUsage/index.module.less)
- [console/src/stores/agentStore.ts](console/src/stores/agentStore.ts)
- [console/src/stores/embeddingVerificationStore.ts](console/src/stores/embeddingVerificationStore.ts)
- [src/qwenpaw/app/routers/workspace.py](src/qwenpaw/app/routers/workspace.py)
- [tests/integration/test_agent_scoped_misc.py](tests/integration/test_agent_scoped_misc.py)
- [tests/integration/test_agent_scoped_routing.py](tests/integration/test_agent_scoped_routing.py)
- [tests/integration/test_contract_batch_workspace.py](tests/integration/test_contract_batch_workspace.py)
- [tests/integration/test_multi_agent_lifecycle.py](tests/integration/test_multi_agent_lifecycle.py)
- [tests/integration/test_skills_agent_scoped.py](tests/integration/test_skills_agent_scoped.py)
- [tests/integration/test_skills_pool.py](tests/integration/test_skills_pool.py)
- [tests/integration/test_workspace_files.py](tests/integration/test_workspace_files.py)
- [tests/integration/test_workspace_router_files.py](tests/integration/test_workspace_router_files.py)
- [tests/unit/app/routers/test_tools_router.py](tests/unit/app/routers/test_tools_router.py)
- [tests/unit/app/routers/test_workspace_router.py](tests/unit/app/routers/test_workspace_router.py)
- [tests/unit/app/routers/test_workspace_router_agent_surface.py](tests/unit/app/routers/test_workspace_router_agent_surface.py)
- [tests/unit/app/routers/test_workspace_router_file_ops.py](tests/unit/app/routers/test_workspace_router_file_ops.py)
- [tests/unit/app/routers/test_workspace_router_fs_helpers.py](tests/unit/app/routers/test_workspace_router_fs_helpers.py)

</details>



## Purpose and scope

This page documents the agent-scoped console interfaces responsible for managing agent workspaces, executing tool configuration, adjusting agent runtime profiles, and inspecting persistent storage state. The active agent context is managed globally by `useAgentStore`, and downstream API requests inject agent identification headers via `buildAuthHeaders()`. 

Sources: [console/src/stores/agentStore.ts:24-38](), [console/src/api/authHeaders.ts:3-25]()

---

## Workspace File Editor

The agent workspace management layer splits file handling into two distinct subsystems: markdown-based working files managed by `AgentMdManager` on the backend, and project workspace file management exposed via `workspaceApi`. 

### Markdown Working-File Endpoints

The workspace router provides markdown endpoints that operate directly within the active agent's `workspace_dir`. 
- `list_working_files()` resolves the active agent using `get_agent_for_request(request)`, instantiates an `AgentMdManager`, and serializes working markdown summaries into `MdFileInfo` structures [src/qwenpaw/app/routers/workspace.py:137-159]().
- `read_working_file()` uses `AgentMdManager.read_working_md()` to fetch content, translating missing files into HTTP `404` exceptions [src/qwenpaw/app/routers/workspace.py:162-184]().
- `write_working_file()` updates or creates markdown contents through `AgentMdManager.write_working_md()` [src/qwenpaw/app/routers/workspace.py:187-209]().

| Operation | Route | Handler Implementation |
|---|---|---|
| List working markdown files | `GET /workspace/files` | `list_working_files` using `AgentMdManager.list_working_mds()` [src/qwenpaw/app/routers/workspace.py:137-159]() |
| Read working file | `GET /workspace/files/{md_name}` | `read_working_file` using `AgentMdManager.read_working_md()` [src/qwenpaw/app/routers/workspace.py:162-184]() |
| Write working file | `PUT /workspace/files/{md_name}` | `write_working_file` using `AgentMdManager.write_working_md()` [src/qwenpaw/app/routers/workspace.py:187-209]() |

Sources: [src/qwenpaw/app/routers/workspace.py:137-209]()

### Project Workspace API and File Consistency

The frontend `workspaceApi` module interacts with tree views, chunked text reading, file metadata, and batch uploads [console/src/api/modules/workspace.ts:67-235]().
- `loadFileText()` reads large workspace files across multiple 256 KiB chunks via `loadFileChunk()`, preserving file ETags to detect concurrent modifications and retrying when version mismatches occur [console/src/api/modules/workspace.ts:110-159]().
- `saveFileContent()` pushes updates to `/workspace/file-content` utilizing HTTP `If-Match` conditional headers [console/src/api/modules/workspace.ts:161-185]().
- `uploadFiles()` handles multi-file posting with collision detection policies (`overwrite`, `skip`, `rename`), throwing an `UploadConflictError` when HTTP `409` responses indicate naming collisions [console/src/api/modules/workspace.ts:193-235]().

Sources: [console/src/api/modules/workspace.ts:67-235]()

### Workspace Data Flow Architecture

Diagram: Workspace UI Operations to Backend Code Entities
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["User Interaction Space"]
        User["WorkspaceEditorView"]
        Action["Edit or Upload Files"]
    end

    subgraph CodeEntitySpace ["Code Entity Implementation Space"]
        API["workspaceApi module\nconsole/src/api/modules/workspace.ts"]
        Router["workspace.py router\nsrc/qwenpaw/app/routers/workspace.py"]
        Manager["AgentMdManager class\nsrc/qwenpaw/agents/memory/agent_md_manager.py"]
        FS["Agent Workspace Directory\nworkspace_dir"]
    end

    User --> Action
    Action --> API
    API -->|"HTTP GET/PUT /workspace/*"| Router
    Router -->|"Agent Context Resolution"| Manager
    Manager -->|"Disk IO Operations"| FS
```

Sources: [console/src/api/modules/workspace.ts:67-235](), [src/qwenpaw/app/routers/workspace.py:137-209]()

---

## Skills Management

Agent-scoped skills allow individual agents to inherit or register specialized procedural capabilities. Agent selection state is maintained centrally within `useAgentStore`, exposing helper functions like `setSelectedAgent()` to synchronize current agent scopes across component views [console/src/stores/agentStore.ts:24-38](). The backend exposes execution parameters and activation flags per skill via agent configuration profiles.

Sources: [console/src/stores/agentStore.ts:24-38]()

---

## Tools & MCP Configuration

### Tool Configuration Modal

The Tools management page utilizes `ToolConfigModal` to render dynamic form fields for tools requiring authentication keys or operational parameters [console/src/pages/Agent/Tools/index.tsx:100-110](). 
- Upon opening, the modal invokes `api.getToolConfig(tool.name)` inside an `useEffect` hook with stale-request cancellation guards [console/src/pages/Agent/Tools/index.tsx:117-136]().
- Field inputs are dynamically mapped based on `field.type` definitions (`password`, `number`, `boolean`, `select`, `textarea`, `text`) [console/src/pages/Agent/Tools/index.tsx:165-212]().
- Changes leverage `useAutoSave()` to automatically schedule asynchronous saves upon form value updates [console/src/pages/Agent/Tools/index.tsx:138-147]().
- Specialized toggles like `BrowserExperimentalToggle` manage experimental runtime states for underlying drivers [console/src/pages/Agent/Tools/index.tsx:66-97]().

Sources: [console/src/pages/Agent/Tools/index.tsx:32-212]()

### Tool Configuration Architecture

Diagram: Tool Configuration UI to Backend Entities
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["User Configuration Space"]
        UI["Tools Management Page\nconsole/src/pages/Agent/Tools/index.tsx"]
        Modal["ToolConfigModal Component"]
    end

    subgraph CodeEntitySpace ["Runtime & API Entities"]
        AutoSave["useAutoSave Hook"]
        ApiCall["api.getToolConfig(tool.name)\nconsole/src/api/modules/tools.ts"]
        Router["Tools Router Endpoint"]
    end

    UI --> Modal
    Modal -->|"Fetch Current Config"| ApiCall
    Modal -->|"Form Value Changes"| AutoSave
    AutoSave -->|"Save Payload"| ApiCall
    ApiCall --> Router
```

Sources: [console/src/pages/Agent/Tools/index.tsx:32-212]()

---

## Agent Config Cards

`AgentConfigPage` hosts settings cards including `ReactAgentCard`, `AgentLoopCard`, `LlmRetryCard`, and `LlmRateLimiterCard`, coordinating runtime parameters via the `useAgentConfig` custom hook [console/src/pages/Agent/Config/index.tsx:32-182](), [console/src/pages/Agent/Config/useAgentConfig.tsx:13-35]().

### Configuration Loading and Deep Merging

- `useAgentConfig()` coordinates concurrent API fetches for running configuration, language preferences, and user timezones via `api.getAgentRunningConfig()`, `api.getAgentLanguage()`, and `api.getUserTimezone()` [console/src/pages/Agent/Config/useAgentConfig.tsx:39-54]().
- Concurrency control is handled through monotonic request numbering (`latestConfigRequestRef`), discarding responses if active agent contexts shift mid-flight [console/src/pages/Agent/Config/useAgentConfig.tsx:39-44]().
- `handleSave()` executes a deep merge via `deepMergeConfig()` across form inputs and original state references, preventing collapsed UI accordion panels from dropping unrendered parameter fields during partial saves [console/src/pages/Agent/Config/useAgentConfig.tsx:120-161]().

Sources: [console/src/pages/Agent/Config/useAgentConfig.tsx:13-161]()

### Specialized Settings Components

- `ProjectDirectorySetting` (embedded inside `ReactAgentCard`) interfaces with `projectDirectoryApi.getDirs()` to inspect root boundaries and open `ProjectSelectModal` [console/src/pages/Agent/Config/components/ReactAgentCard.tsx:46-126]().
- `CodeModeSetting` queries and mutates coding mode states via `codingModeApi`, keeping local switches bound to `useCodingModeStore` [console/src/pages/Agent/Config/components/ReactAgentCard.tsx:141-196]().

Sources: [console/src/pages/Agent/Config/components/ReactAgentCard.tsx:46-196]()

---

## Surface Coverage Summary

| Surface Module | Key Implementation Classes & Hooks | Source Reference |
|---|---|---|
| Workspace Markdown Files | `AgentMdManager`, `list_working_files` | [src/qwenpaw/app/routers/workspace.py:137-209]() |
| Project Workspace API | `workspaceApi`, `loadFileText`, `uploadFiles` | [console/src/api/modules/workspace.ts:67-235]() |
| Agent State Store | `useAgentStore`, `setSelectedAgent` | [console/src/stores/agentStore.ts:24-38]() |
| Tool Management | `ToolConfigModal`, `BrowserExperimentalToggle` | [console/src/pages/Agent/Tools/index.tsx:32-212]() |
| Agent Config Hook | `useAgentConfig`, `deepMergeConfig`, `fetchConfig` | [console/src/pages/Agent/Config/useAgentConfig.tsx:13-161]() |
| React Agent Card Settings | `ProjectDirectorySetting`, `CodeModeSetting` | [console/src/pages/Agent/Config/components/ReactAgentCard.tsx:46-196]() |

Sources: [src/qwenpaw/app/routers/workspace.py:137-209](), [console/src/api/modules/workspace.ts:67-235](), [console/src/stores/agentStore.ts:24-38](), [console/src/pages/Agent/Tools/index.tsx:32-212](), [console/src/pages/Agent/Config/useAgentConfig.tsx:13-161](), [console/src/pages/Agent/Config/components/ReactAgentCard.tsx:46-196]()

---

# Page: Settings & Control Pages

# Settings & Control Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/scripts/verify-initial-bundle.mjs](console/scripts/verify-initial-bundle.mjs)
- [console/src/api/modules/agents.ts](console/src/api/modules/agents.ts)
- [console/src/api/modules/harness.test.ts](console/src/api/modules/harness.test.ts)
- [console/src/api/modules/tokenUsage.ts](console/src/api/modules/tokenUsage.ts)
- [console/src/api/types/agentStats.ts](console/src/api/types/agentStats.ts)
- [console/src/api/types/agents.ts](console/src/api/types/agents.ts)
- [console/src/components/LanguageSwitcher/index.module.less](console/src/components/LanguageSwitcher/index.module.less)
- [console/src/components/PageHeader/index.module.less](console/src/components/PageHeader/index.module.less)
- [console/src/components/ThemeToggleButton/ThemeToggleButton.test.tsx](console/src/components/ThemeToggleButton/ThemeToggleButton.test.tsx)
- [console/src/components/ThemeToggleButton/index.module.less](console/src/components/ThemeToggleButton/index.module.less)
- [console/src/components/ThemeToggleButton/index.tsx](console/src/components/ThemeToggleButton/index.tsx)
- [console/src/i18n.test.ts](console/src/i18n.test.ts)
- [console/src/layouts/MainLayout/MainLayout.accessibility.test.tsx](console/src/layouts/MainLayout/MainLayout.accessibility.test.tsx)
- [console/src/layouts/MainLayout/MainLayout.settings.test.tsx](console/src/layouts/MainLayout/MainLayout.settings.test.tsx)
- [console/src/layouts/MainLayout/index.tsx](console/src/layouts/MainLayout/index.tsx)
- [console/src/layouts/Sidebar.test.tsx](console/src/layouts/Sidebar.test.tsx)
- [console/src/layouts/registry/builtinMenu.ts](console/src/layouts/registry/builtinMenu.ts)
- [console/src/layouts/registry/capabilities.test.ts](console/src/layouts/registry/capabilities.test.ts)
- [console/src/layouts/registry/capabilities.ts](console/src/layouts/registry/capabilities.ts)
- [console/src/os/SettingsApp.tsx](console/src/os/SettingsApp.tsx)
- [console/src/os/osRouteMap.ts](console/src/os/osRouteMap.ts)
- [console/src/os/osRouteStore.test.ts](console/src/os/osRouteStore.test.ts)
- [console/src/pages/Control/CronJobs/components/JobDrawer.tsx](console/src/pages/Control/CronJobs/components/JobDrawer.tsx)
- [console/src/pages/Control/CronJobs/components/columns.tsx](console/src/pages/Control/CronJobs/components/columns.tsx)
- [console/src/pages/Control/CronJobs/components/constants.ts](console/src/pages/Control/CronJobs/components/constants.ts)
- [console/src/pages/Control/CronJobs/components/parseCron.ts](console/src/pages/Control/CronJobs/components/parseCron.ts)
- [console/src/pages/Control/CronJobs/components/templates.ts](console/src/pages/Control/CronJobs/components/templates.ts)
- [console/src/pages/Control/CronJobs/index.module.less](console/src/pages/Control/CronJobs/index.module.less)
- [console/src/pages/Control/CronJobs/index.tsx](console/src/pages/Control/CronJobs/index.tsx)
- [console/src/pages/Control/Heartbeat/index.module.less](console/src/pages/Control/Heartbeat/index.module.less)
- [console/src/pages/Control/Heartbeat/index.tsx](console/src/pages/Control/Heartbeat/index.tsx)
- [console/src/pages/Control/Sessions/components/FilterBar.tsx](console/src/pages/Control/Sessions/components/FilterBar.tsx)
- [console/src/pages/Control/Sessions/components/columns.tsx](console/src/pages/Control/Sessions/components/columns.tsx)
- [console/src/pages/Control/Sessions/components/constants.ts](console/src/pages/Control/Sessions/components/constants.ts)
- [console/src/pages/Control/Sessions/index.module.less](console/src/pages/Control/Sessions/index.module.less)
- [console/src/pages/Control/Sessions/index.tsx](console/src/pages/Control/Sessions/index.tsx)
- [console/src/pages/Inbox/hooks/useInboxData.test.ts](console/src/pages/Inbox/hooks/useInboxData.test.ts)
- [console/src/pages/Inbox/hooks/useInboxData.ts](console/src/pages/Inbox/hooks/useInboxData.ts)
- [console/src/pages/Inbox/index.test.tsx](console/src/pages/Inbox/index.test.tsx)
- [console/src/pages/Inbox/index.tsx](console/src/pages/Inbox/index.tsx)
- [console/src/pages/Settings/AgentStats/index.tsx](console/src/pages/Settings/AgentStats/index.tsx)
- [console/src/pages/Settings/Agents/components/AgentModal.tsx](console/src/pages/Settings/Agents/components/AgentModal.tsx)
- [console/src/pages/Settings/Agents/index.module.less](console/src/pages/Settings/Agents/index.module.less)
- [console/src/pages/Settings/Agents/index.tsx](console/src/pages/Settings/Agents/index.tsx)
- [console/src/pages/Settings/TokenUsage/components/ModelTrendChart.tsx](console/src/pages/Settings/TokenUsage/components/ModelTrendChart.tsx)
- [console/src/pages/Settings/TokenUsage/components/TokenTypeChart.tsx](console/src/pages/Settings/TokenUsage/components/TokenTypeChart.tsx)
- [console/src/pages/Settings/TokenUsage/components/index.ts](console/src/pages/Settings/TokenUsage/components/index.ts)
- [console/src/pages/Settings/TokenUsage/hooks/useModelTrendConfig.ts](console/src/pages/Settings/TokenUsage/hooks/useModelTrendConfig.ts)
- [console/src/pages/Settings/TokenUsage/hooks/useTokenTypeConfig.ts](console/src/pages/Settings/TokenUsage/hooks/useTokenTypeConfig.ts)
- [console/src/pages/Settings/TokenUsage/index.tsx](console/src/pages/Settings/TokenUsage/index.tsx)
- [console/src/pages/Settings/VoiceTranscription/index.module.less](console/src/pages/Settings/VoiceTranscription/index.module.less)
- [console/src/pages/Settings/VoiceTranscription/index.tsx](console/src/pages/Settings/VoiceTranscription/index.tsx)
- [console/src/pages/SettingsCenter/GeneralSettings.tsx](console/src/pages/SettingsCenter/GeneralSettings.tsx)
- [console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx](console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx)
- [console/src/pages/SettingsCenter/index.module.less](console/src/pages/SettingsCenter/index.module.less)
- [console/src/pages/SettingsCenter/index.module.test.ts](console/src/pages/SettingsCenter/index.module.test.ts)
- [console/src/pages/SettingsCenter/index.test.tsx](console/src/pages/SettingsCenter/index.test.tsx)
- [console/src/pages/SettingsCenter/index.tsx](console/src/pages/SettingsCenter/index.tsx)
- [console/src/pages/SettingsCenter/usePluginSettingsNavigation.ts](console/src/pages/SettingsCenter/usePluginSettingsNavigation.ts)
- [console/src/pages/SettingsCenter/useSidebarEntryGroups.ts](console/src/pages/SettingsCenter/useSidebarEntryGroups.ts)
- [console/src/test/icons-mock.ts](console/src/test/icons-mock.ts)
- [src/qwenpaw/agent_stats/models.py](src/qwenpaw/agent_stats/models.py)
- [src/qwenpaw/agent_stats/service.py](src/qwenpaw/agent_stats/service.py)
- [src/qwenpaw/agents/skills/cron-en/SKILL.md](src/qwenpaw/agents/skills/cron-en/SKILL.md)
- [src/qwenpaw/agents/skills/cron-zh/SKILL.md](src/qwenpaw/agents/skills/cron-zh/SKILL.md)
- [src/qwenpaw/app/crons/executor.py](src/qwenpaw/app/crons/executor.py)
- [src/qwenpaw/app/crons/models.py](src/qwenpaw/app/crons/models.py)
- [src/qwenpaw/app/crons/repo/json_repo.py](src/qwenpaw/app/crons/repo/json_repo.py)
- [src/qwenpaw/app/routers/agents.py](src/qwenpaw/app/routers/agents.py)
- [src/qwenpaw/cli/cron_cmd.py](src/qwenpaw/cli/cron_cmd.py)
- [tests/unit/app/crons/test_executor.py](tests/unit/app/crons/test_executor.py)
- [tests/unit/app/crons/test_json_repo.py](tests/unit/app/crons/test_json_repo.py)
- [tests/unit/app/routers/test_agents_router.py](tests/unit/app/routers/test_agents_router.py)

</details>



## Purpose and scope

Section 6.3 covers the Web Console’s global settings and operational control surfaces: Settings Center navigation and search, Sidebar, Agents, Models, Security, Sessions, Cron calendar, Heartbeat, Token Usage, Inbox, Environments, and Debug log. The implementation relies heavily on FastAPI backend routers (such as `src/qwenpaw/app/routers/agents.py` and `src/qwenpaw/app/crons/executor.py`) and React components under `console/src/pages/SettingsCenter/`, `console/src/pages/Settings/`, and `console/src/pages/Control/`.

Sources: [console/src/pages/SettingsCenter/index.tsx:1-232]() [console/src/layouts/MainLayout/index.tsx:1-173]() [src/qwenpaw/app/routers/agents.py:1-96]() [src/qwenpaw/app/crons/executor.py:102-177]()

## Page inventory and implementation evidence

| Surface | Evidence available here | Implementation details established by the excerpts |
|---|---|---|
| Settings Center | `console/src/pages/SettingsCenter/index.tsx`, `console/src/layouts/MainLayout/index.tsx` | The `SettingsCenter` component defines navigation groups ("Application", "Agent configuration", "Global settings"), search indices via `usePluginSettingsSearch()`, and lazy-loaded route components. [console/src/pages/SettingsCenter/index.tsx:109-232]() [console/src/layouts/MainLayout/index.tsx:26-92]() |
| Sidebar | `console/src/layouts/Sidebar.tsx` | Manages agent selection, session lists, capability filtering (`getAgentMenuCapabilities`), and collapse states. [console/src/layouts/Sidebar.tsx:1-182]() |
| Agents | `console/src/pages/Settings/Agents/index.tsx`, `AgentModal.tsx`, `src/qwenpaw/app/routers/agents.py` | Full CRUD operations for agent profiles, workspace initialization, model slot bindings, and mail domain configuration. [console/src/pages/Settings/Agents/index.tsx:17-152]() [console/src/pages/Settings/Agents/components/AgentModal.tsx:71-190]() [src/qwenpaw/app/routers/agents.py:74-232]() |
| Models & Token Usage | `console/src/pages/Settings/AgentStats/index.tsx` | Renders token consumption metrics (`AgentStatsSummary`), Ant Design plots (`Column`, `Pie`), and date-range filters. [console/src/pages/Settings/AgentStats/index.tsx:1-176]() |
| Security | `console/src/pages/Settings/Security/index.module.less` | Tab layout structures for Tool Guard, File Guard, and Skill Scanner settings. [console/src/pages/Settings/Security/index.module.less:1-53]() |
| Sessions | `console/src/pages/Control/Sessions/index.tsx` | Manages active and archived sessions, filtering by user ID/channel/title, and batch operations (delete, archive, unarchive). [console/src/pages/Control/Sessions/index.tsx:31-225]() |
| Cron calendar | `console/src/pages/Control/CronJobs/index.tsx`, `JobDrawer.tsx`, `src/qwenpaw/app/crons/executor.py` | Provides list and calendar views, timezone resolution (`api.getUserTimezone`), dispatch target loading, and execution dispatch via `CronExecutor`. [console/src/pages/Control/CronJobs/index.tsx:95-179]() [console/src/pages/Control/CronJobs/components/JobDrawer.tsx:57-124]() [src/qwenpaw/app/crons/executor.py:102-177]() |
| Heartbeat | Page stylesheet and route mapping | Configures agent availability and periodic wake-up intervals. [console/src/pages/SettingsCenter/index.tsx:158-165]() |
| Inbox | `console/src/pages/Inbox/index.tsx` | Combines global approval workflows and push notifications with mail metadata parsing (`getMailDetail`). [console/src/pages/Inbox/index.tsx:60-146]() [console/src/pages/Inbox/index.tsx:148-189]() |
| Environments | Page and stylesheet definitions | Manages environment variables and global execution context. [console/src/pages/SettingsCenter/index.tsx:223-232]() |
| Debug log | Route definitions | Surfaces system logs and backend process states. [console/src/pages/SettingsCenter/index.tsx:223-232]() |

Sources: [console/src/pages/SettingsCenter/index.tsx:109-232]() [console/src/layouts/MainLayout/index.tsx:26-92]() [console/src/layouts/Sidebar.tsx:1-182]() [console/src/pages/Settings/Agents/index.tsx:17-152]() [console/src/pages/Settings/Agents/components/AgentModal.tsx:71-190]() [src/qwenpaw/app/routers/agents.py:74-232]() [console/src/pages/Settings/AgentStats/index.tsx:1-176]() [console/src/pages/Settings/Security/index.module.less:1-53]() [console/src/pages/Control/Sessions/index.tsx:31-225]() [console/src/pages/Control/CronJobs/index.tsx:95-179]() [console/src/pages/Control/CronJobs/components/JobDrawer.tsx:57-124]() [src/qwenpaw/app/crons/executor.py:102-177]() [console/src/pages/Inbox/index.tsx:60-189]()

## Settings Center

The `SettingsCenter` component [console/src/pages/SettingsCenter/index.tsx:1-1012]() serves as the central hub for global configuration and administrative pages within the web console. It categorizes configuration modules into three primary `SettingsGroupDefinition` arrays: `application`, `agent-configuration`, and `global`.

Navigation and search are integrated into `MainLayout` [console/src/layouts/MainLayout/index.tsx:26-92](), which detects whether a settings route is active (`core.settings-center`) via `usePluginSettingsNavigation`. When active, it switches the header brand and hides the standard sidebar in favor of the Settings Center search navigation (`SettingsSearchNavigation`).

### Diagram: Settings Center Architecture (Code Space)

```mermaid
graph TD
    "MainLayout" -->|"uses route resolution"| "pickSelectedKey"
    "MainLayout" -->|"renders"| "SettingsSearchNavigation"
    "SettingsSearchNavigation" -->|"invokes"| "SettingsCenter"
    "SettingsCenter" -->|"iterates groups"| "SETTINGS_GROUPS"
    "SETTINGS_GROUPS" -->|"contains"| "SettingsGroupDefinition"
    "SettingsGroupDefinition" -->|"contains pages"| "SettingsPageDefinition"
    "SettingsPageDefinition" -->|"resolves via search"| "searchSettingsItems"
    "SettingsCenter" -->|"renders dynamically"| "ChunkRecoverySuspense"
    "ChunkRecoverySuspense" -->|"wraps"| "Component"
```

Sources: [console/src/pages/SettingsCenter/index.tsx:109-232]() [console/src/layouts/MainLayout/index.tsx:26-92]() [console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx]()

## Sidebar

The `Sidebar` component [console/src/layouts/Sidebar.tsx:1-182]() provides primary navigation, session management, and agent switching. It fetches menu entries via `useMenuItems("primary.agentScoped")` and `useMenuItems("primary.settings")` [console/src/layouts/MainLayout/index.tsx:48-49]. 

Menu items are filtered dynamically using `getAgentMenuCapabilities()` and agent-specific states from `useAgentStore()`. Collapsed states and tool display modes are persisted to local storage.

Sources: [console/src/layouts/Sidebar.tsx:1-182]() [console/src/layouts/MainLayout/index.tsx:48-49]() [console/src/layouts/registry/capabilities.ts:25-35]()

## Inbox and Approvals

`InboxPage` [console/src/pages/Inbox/index.tsx:148-189]() handles human-in-the-loop approvals and push notifications. Tab selection (`approvals` vs `messages`) is synced with `localStorage` under `qwenpaw.inbox.activeTab` [console/src/pages/Inbox/index.tsx:60-80].

Mail events are processed via `getMailDetail()` [console/src/pages/Inbox/index.tsx:126-146], extracting sender info (fallback from `sender` to `from`), subject, date, body previews, auto-handled status flags, and sanitized execution traces.

Sources: [console/src/pages/Inbox/index.tsx:60-189]()

## Sessions

`SessionsPage` [console/src/pages/Control/Sessions/index.tsx:31-51]() utilizes `useSessions()` to manage chat session records. It supports filtering by user ID, channel, and title (wrapped in `useDeferredValue`) [console/src/pages/Control/Sessions/index.tsx:79-120]. Batch actions include deletion, archiving, and unarchiving across selected row keys [console/src/pages/Control/Sessions/index.tsx:178-225].

Sources: [console/src/pages/Control/Sessions/index.tsx:31-225]()

## Cron Calendar and Jobs

`CronJobsPage` [console/src/pages/Control/CronJobs/index.tsx:95-160]() coordinates scheduled task execution. It fetches user timezones via `api.getUserTimezone()` and dispatch targets via `api.listCronDispatchTargets()`.

The execution backend is driven by `CronExecutor` in `src/qwenpaw/app/crons/executor.py`:

### Diagram: Cron Execution and Dispatch (Code Space)

```mermaid
graph TD
    "CronJobsPage" -->|"submits JobFormValues"| "JobDrawer"
    "JobDrawer" -->|"calls createJob/updateJob"| "useCronJobs"
    "useCronJobs" -->|"persists spec"| "CronJobSpec"
    "CronJobSpec" -->|"executed by"| "CronExecutor"
    "CronExecutor" -->|"evaluates task_type"| "Decision{agent or text}"
    "Decision{agent or text}" -->|"text task"| "_send_channel"
    "Decision{agent or text}" -->|"agent task"| "StreamQuery"
    "StreamQuery" -->|"records trace"| "append_trace_from_session_delta"
```

Sources: [console/src/pages/Control/CronJobs/index.tsx:95-179]() [console/src/pages/Control/CronJobs/components/JobDrawer.tsx:57-124]() [src/qwenpaw/app/crons/executor.py:102-177]()

## Agents Management

The Agents settings page [console/src/pages/Settings/Agents/index.tsx:17-38](), paired with `AgentModal` [console/src/pages/Settings/Agents/components/AgentModal.tsx:71-190](), manages agent profiles through the REST API defined in `src/qwenpaw/app/routers/agents.py`.

The backend provides endpoints such as `GET /agents` (`AgentSummary` list) [src/qwenpaw/app/routers/agents.py:82-105], agent copying (`CopyAgentRequest`) [src/qwenpaw/app/routers/agents.py:109-129], and model routing configuration (`AgentModelSettingsPatch`) [src/qwenpaw/app/routers/agents.py:187-211].

Sources: [console/src/pages/Settings/Agents/index.tsx:17-152]() [console/src/pages/Settings/Agents/components/AgentModal.tsx:71-190]() [src/qwenpaw/app/routers/agents.py:74-232]()

## Models & Token Usage

Token usage and operational metrics are visualized in `AgentStatsPage` [console/src/pages/Settings/AgentStats/index.tsx:107-148](). It queries `api.getAgentStats()` [console/src/pages/Settings/AgentStats/index.tsx:128-131](), processing daily metrics (`AgentStatsSummary`) into Ant Design `@ant-design/plots` chart configurations for token consumption, tool calls, and session counts.

Sources: [console/src/pages/Settings/AgentStats/index.tsx:1-176]()

## Security, Heartbeat, Environments, and Debug Log

*   **Security**: Styled around Tool Guard, File Guard, and Skill Scanner modules [console/src/pages/Settings/Security/index.module.less:1-53]().
*   **Heartbeat**: Configures background polling and periodic agent wake-up intervals [console/src/pages/SettingsCenter/index.tsx:158-165]().
*   **Environments & Debug log**: Surface global environment bindings, secrets, and system execution logs [console/src/pages/SettingsCenter/index.tsx:223-232]().

Sources: [console/src/pages/Settings/Security/index.module.less:1-53]() [console/src/pages/SettingsCenter/index.tsx:158-232]()

---

# Page: Plugin System & App Center

# Plugin System & App Center

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/ConsoleApp.tsx](console/src/ConsoleApp.tsx)
- [console/src/api/modules/plugin.ts](console/src/api/modules/plugin.ts)
- [console/src/api/modules/pluginMarket.ts](console/src/api/modules/pluginMarket.ts)
- [console/src/pages/AppCenter/AppCard.test.tsx](console/src/pages/AppCenter/AppCard.test.tsx)
- [console/src/pages/AppCenter/AppCard.tsx](console/src/pages/AppCenter/AppCard.tsx)
- [console/src/pages/AppCenter/AppMarket.test.tsx](console/src/pages/AppCenter/AppMarket.test.tsx)
- [console/src/pages/AppCenter/AppMarket.tsx](console/src/pages/AppCenter/AppMarket.tsx)
- [console/src/pages/AppCenter/index.module.less](console/src/pages/AppCenter/index.module.less)
- [console/src/pages/AppCenter/index.test.tsx](console/src/pages/AppCenter/index.test.tsx)
- [console/src/pages/AppCenter/index.tsx](console/src/pages/AppCenter/index.tsx)
- [console/src/pages/Settings/PluginManager/components/MarketPluginList.test.tsx](console/src/pages/Settings/PluginManager/components/MarketPluginList.test.tsx)
- [console/src/pages/Settings/PluginManager/components/MarketPluginList.tsx](console/src/pages/Settings/PluginManager/components/MarketPluginList.tsx)
- [console/src/pages/Settings/PluginManager/hooks/useMarketPlugins.ts](console/src/pages/Settings/PluginManager/hooks/useMarketPlugins.ts)
- [console/src/pages/Settings/PluginManager/hooks/usePluginManager.test.ts](console/src/pages/Settings/PluginManager/hooks/usePluginManager.test.ts)
- [console/src/plugins/PluginContext.tsx](console/src/plugins/PluginContext.tsx)
- [console/src/plugins/hostSdk/install.test.ts](console/src/plugins/hostSdk/install.test.ts)
- [console/src/plugins/hostSdk/install.ts](console/src/plugins/hostSdk/install.ts)
- [console/src/plugins/registry/chatExtensions.test.ts](console/src/plugins/registry/chatExtensions.test.ts)
- [console/src/plugins/registry/chatExtensions.ts](console/src/plugins/registry/chatExtensions.ts)
- [console/src/plugins/registry/slotKeys.ts](console/src/plugins/registry/slotKeys.ts)
- [console/src/plugins/registry/types.ts](console/src/plugins/registry/types.ts)
- [console/src/plugins/themeTokens.integration.test.ts](console/src/plugins/themeTokens.integration.test.ts)
- [console/src/plugins/themeTokens.test.ts](console/src/plugins/themeTokens.test.ts)
- [console/src/plugins/themeTokens.ts](console/src/plugins/themeTokens.ts)
- [console/src/utils/marketAppState.test.ts](console/src/utils/marketAppState.test.ts)
- [console/src/utils/marketAppState.ts](console/src/utils/marketAppState.ts)
- [console/src/utils/marketPluginIdentity.test.ts](console/src/utils/marketPluginIdentity.test.ts)
- [console/src/utils/marketPluginIdentity.ts](console/src/utils/marketPluginIdentity.ts)
- [src/qwenpaw/app/routers/plugins.py](src/qwenpaw/app/routers/plugins.py)
- [src/qwenpaw/plugins/api.py](src/qwenpaw/plugins/api.py)
- [src/qwenpaw/plugins/architecture.py](src/qwenpaw/plugins/architecture.py)
- [src/qwenpaw/plugins/frontend/host.d.ts](src/qwenpaw/plugins/frontend/host.d.ts)
- [src/qwenpaw/plugins/registry.py](src/qwenpaw/plugins/registry.py)
- [tests/unit/app/routers/test_plugins_router_helpers.py](tests/unit/app/routers/test_plugins_router_helpers.py)
- [tests/unit/app/routers/test_plugins_router_lifecycle.py](tests/unit/app/routers/test_plugins_router_lifecycle.py)
- [tests/unit/plugins/__init__.py](tests/unit/plugins/__init__.py)
- [website/public/docs/plugins.en.md](website/public/docs/plugins.en.md)
- [website/public/docs/plugins.zh.md](website/public/docs/plugins.zh.md)

</details>



## Purpose and Scope

The QwenPaw Plugin System provides an extensible architecture for enhancing both backend capabilities and the frontend user interface. It supports diverse plugin categories including LLM providers, middleware hooks, slash commands, HTTP API routes, memory backends, communication channels, and interactive frontend extensions known as PawApps via the public `qwenpaw.plugins` SDK [src/qwenpaw/app/routers/plugins.py:1-37](), [website/public/docs/plugins.en.md:1-15]().

The system relies on manifest-driven plugin discovery (`plugin.json`), dynamic dependency installation, and module isolation via `PluginLoader` to safely load and unload components without core recompilation. On the frontend, plugins integrate into the React SPA via a shared runtime exposed on `window.QwenPaw`, enabling dynamic route, menu, and tool-renderer injection through the PawApp SDK [console/src/ConsoleApp.tsx:1-13](), [src/qwenpaw/plugins/architecture.py:15-53]().

- For a detailed tour of shipped plugins and applications under `plugins/` (such as CloudPaw, QwenPaw Pet, computer-use, chrome extension, tool plugins, and apps like `qwenpaw-creator` and `agent-kanban`), see [Bundled Plugins & Apps](#6.4.1).
- For backend runtime internals regarding discovery, namespace isolation (`plugin_<id>`), and dependency management, see [Plugin Loader, Isolation & Dependency Management](#6.4.2).

Sources: [src/qwenpaw/app/routers/plugins.py:1-37](), [website/public/docs/plugins.en.md:1-15](), [console/src/ConsoleApp.tsx:1-13](), [src/qwenpaw/plugins/architecture.py:15-53]()

---

## System Architecture Overview

The QwenPaw plugin system divides responsibilities between backend Python modules and frontend TypeScript bundles to enable rich extensibility across the application stack.

- **Backend (`src/qwenpaw/plugins/`)**: Responsible for plugin discovery from filesystem directories, validation and parsing of the `plugin.json` manifest (`PluginManifest`), installation of declared Python dependencies into isolated environments, and safe dynamic import and execution of plugin modules. Capabilities exposed by plugins—middleware, providers, channels, hooks, commands—are registered through centralized registries [src/qwenpaw/app/routers/plugins.py:80-114](), [src/qwenpaw/plugins/registry.py:142-217]().
- **Frontend (`console/src/ConsoleApp.tsx`)**: Installs host externals and theme token synchronizations before any plugin module loads [console/src/ConsoleApp.tsx:1-13](), exposing core React, ReactDOM, and Ant Design components under the global `window.QwenPaw` namespace [console/src/plugins/hostSdk/install.ts:1-11]().
- **App Center UI (`console/src/pages/AppCenter/`)**: Implements the marketplace frontend for browsing, searching, filtering, and installing plugins and PawApps from official or community sources [console/src/pages/AppCenter/AppMarket.tsx:1-50]().

### Plugin Data Flow Diagram

```mermaid
graph TD
    FS_PLUGINS[""PluginDirectories""]
    PLUGIN_LOADER[""PluginLoaderDiscovery""]
    MANIFEST[""PluginManifest""]
    DEP_INSTALL[""DependencyInstallerGate""]
    PLUGIN_MODULE[""PluginPythonModule""]
    PLUGIN_REGISTRY[""PluginRegistrySingleton""]
    CORE_SYSTEM[""CoreSystemFastAPI""]

    FS_PLUGINS -->|""scan & locate""| PLUGIN_LOADER
    PLUGIN_LOADER -->|""load & validate""| MANIFEST
    MANIFEST --> DEP_INSTALL
    DEP_INSTALL --> PLUGIN_LOADER
    PLUGIN_LOADER -->|""import & exec_module""| PLUGIN_MODULE
    PLUGIN_MODULE -->|""register capabilities""| PLUGIN_REGISTRY
    PLUGIN_REGISTRY --> CORE_SYSTEM

    subgraph FrontendSpace ["Frontend Space"]
        HTTP_API[""FastAPIPluginHttpApi""]
        CONSOLE[""ConsoleSpaConsoleApp""]
        FRONTEND_PLUGIN[""FrontendPluginBundle""]
        WIN_QWENPAW[""WindowQwenPawRuntime""]
        UI_RENDER[""UIInjectionMenusRoutes""]

        PLUGIN_REGISTRY -.-> HTTP_API
        HTTP_API --> CONSOLE
        CONSOLE -->|""fetch frontend entry""| FRONTEND_PLUGIN
        FRONTEND_PLUGIN --> WIN_QWENPAW
        WIN_QWENPAW --> UI_RENDER
    end
```

Sources: [src/qwenpaw/app/routers/plugins.py:80-127](), [console/src/ConsoleApp.tsx:1-13](), [console/src/plugins/hostSdk/install.ts:1-11](), [src/qwenpaw/plugins/registry.py:142-217]()

---

## Plugin Manifest (`plugin.json`) & Manifest-Driven Discovery

Every plugin provides a `plugin.json` manifest at its root describing key metadata, dependencies, version compatibility, entry points, and plugin type (`PluginType`) [src/qwenpaw/plugins/architecture.py:15-184](). Manifests are validated on startup to ensure schema compliance [tests/unit/app/routers/test_plugins_router_helpers.py:105-120]().

### Core Manifest Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | Yes | Unique plugin identifier; also used as the directory name; no path separators allowed. |
| `version` | string | Yes | Semantic version string (e.g., `"1.0.0"`). |
| `name` | string/object | No | Display name, defaults to `id`. Supports localized object form `{ "zh-CN": "...", "en-US": "..." }`. |
| `type` | string | No | Plugin type (`tool`, `provider`, `hook`, `command`, `channel`, `memory`, `frontend`, `app`, `general`) [src/qwenpaw/plugins/architecture.py:15-53](). |
| `entry.backend` | string | Conditional | Relative path to Python backend entry module. |
| `entry.frontend` | string | Conditional | Path to frontend bundle. |
| `dependencies` | string array | No | Python packages to install via pip/uv. |
| `sdk` | object | No | SDK version and minimum capabilities required by the plugin [website/public/docs/plugins.en.md:30-46](). |

Sources: [src/qwenpaw/plugins/architecture.py:15-184](), [website/public/docs/plugins.en.md:30-46](), [tests/unit/app/routers/test_plugins_router_helpers.py:105-120]()

---

## Plugin Loader, Isolation & Dependency Management

Backend plugin runtime management handles discovery, validation, namespace isolation, dependency locking, and lifecycle reloads. Plugins execute within isolated namespaces (`plugin_<id>`) to prevent symbol leakage and interference.

For deep technical details on the `PluginLoader` discovery mechanism, namespace isolation models, dependency gates, wheel additions, install locks, execution worker processes, and failure recovery, see [Plugin Loader, Isolation & Dependency Management](#6.4.2).

Sources: [src/qwenpaw/app/routers/plugins.py:80-127](), [tests/unit/app/routers/test_plugins_router_lifecycle.py:120-155]()

---

## Frontend Architecture, Host Externals & PawApp SDK

Frontend plugins run inside the React SPA console (`console/src/ConsoleApp.tsx`), loaded dynamically from the plugin bundle URL specified in their manifest. They interact with the host via a globally-exposed runtime environment `window.QwenPaw` initialized through host setup utilities [console/src/ConsoleApp.tsx:1-7](), [console/src/plugins/hostSdk/install.ts:1-11]().

The runtime exposes React, ReactDOM, and Ant Design components alongside core registries such as `chatExtensions` [console/src/plugins/registry/chatExtensions.ts:1-20]() and theme token synchronization engines to allow plugins to register custom theme overrides, chat markdown extensions, action items, and UI slot widgets safely [console/src/plugins/registry/types.ts:1-50]().

Sources: [console/src/ConsoleApp.tsx:1-13](), [console/src/plugins/hostSdk/install.ts:1-11](), [console/src/plugins/registry/chatExtensions.ts:1-20](), [console/src/plugins/registry/types.ts:1-50]()

---

## App Center Marketplace & Bundled Plugins

The App Center front-end UI (`console/src/pages/AppCenter/AppMarket.tsx`) offers browsing, filtering (by `featured`, `trending`, or `all`), search, and installation of plugins and PawApps [console/src/pages/AppCenter/AppMarket.tsx:1-50](). It communicates with FastAPI backend endpoints (`/plugins/...`) to query catalog listings, verify dependencies, and handle upgrades or uninstalls [src/qwenpaw/app/routers/plugins.py:90-127](), [console/src/api/modules/plugin.ts:209-249]().

For a complete catalog of bundled plugins and applications shipped under `plugins/` (including CloudPaw, QwenPaw Pet, computer-use, chrome extension, and agent-kanban), see [Bundled Plugins & Apps](#6.4.1).

Sources: [src/qwenpaw/app/routers/plugins.py:90-127](), [console/src/pages/AppCenter/AppMarket.tsx:1-50](), [console/src/api/modules/plugin.ts:209-249]()

---

## Desktop OS Shell (`/os` route) & Dynamic Routes

The QwenPaw Desktop application provides an optional "OS Shell" accessible via the `/os` route. This shell provides a windowed environment for running PawApps, complete with a dock, app launcher, and customizable wallpapers.

Plugins can register dynamic routes and API endpoints in both the backend and frontend. Backend routes are exposed via FastAPI routers managed by plugin loaders, while frontend routes and menu entries are dynamically registered through the PawApp SDK and chat extension registries [src/qwenpaw/app/routers/plugins.py:22-38](), [console/src/plugins/registry/types.ts:1-163]().

Sources: [src/qwenpaw/app/routers/plugins.py:22-38](), [console/src/plugins/registry/types.ts:1-163]()

---

## Entity Mapping

### Backend Entity Bridge: Natural Language to Code Entities

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_LOADER[""Plugin Loader & Lifecycle Manager""]
    NL_UPGRADE[""Dependency Upgrade Manager""]
    NL_API[""Plugin API Router & Endpoints""]
    NL_MARKET_HELPER[""Market Provenance Stamping""]
  end

  subgraph "Code Entity Space"
    CE_LOADER["PluginLoader (src/qwenpaw/plugins/loader.py)"]
    CE_UPGRADE["dependency_upgrades (src/qwenpaw/plugins/dependency_upgrade.py)"]
    CE_ROUTER["APIRouter (src/qwenpaw/app/routers/plugins.py)"]
    CE_MARKET_STAMP["_read_market_id (src/qwenpaw/app/routers/plugins.py)"]
  end

  NL_LOADER --> CE_LOADER
  NL_UPGRADE --> CE_UPGRADE
  NL_API --> CE_ROUTER
  NL_MARKET_HELPER --> CE_MARKET_STAMP

  CE_ROUTER -->|""invokes upgrade manager via""| CE_UPGRADE
  CE_ROUTER -->|""reads market provenance via""| CE_MARKET_STAMP
```

Sources: [src/qwenpaw/app/routers/plugins.py:22-186](), [tests/unit/app/routers/test_plugins_router_helpers.py:21-30]()

---

### Frontend Entity Bridge: Natural Language to Code Entities

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_CONSOLE_BOOT[""Console App Bootstrapper""]
    NL_HOST_SDK[""Host SDK & Chat Extensions Registry""]
    NL_THEME_SYNC[""Theme Token Synchronizer""]
    NL_APP_MARKET[""App Center Market View""]
  end

  subgraph "Code Entity Space"
    CE_CONSOLE_APP["ConsoleApp (console/src/ConsoleApp.tsx)"]
    CE_HOST_INSTALL["installHostSdk (console/src/plugins/hostSdk/install.ts)"]
    CE_CHAT_EXT["ChatExtensionsRegistry (console/src/plugins/registry/chatExtensions.ts)"]
    CE_APP_MARKET["AppMarket (console/src/pages/AppCenter/AppMarket.tsx)"]
  end

  NL_CONSOLE_BOOT --> CE_CONSOLE_APP
  NL_HOST_SDK --> CE_HOST_INSTALL
  NL_THEME_SYNC --> CE_CONSOLE_APP
  NL_APP_MARKET --> CE_APP_MARKET

  CE_CONSOLE_APP -->|""invokes""| CE_HOST_INSTALL
  CE_HOST_INSTALL -->|""registers into""| CE_CHAT_EXT
  CE_CONSOLE_APP -->|""renders component""| CE_APP_MARKET
```

Sources: [console/src/ConsoleApp.tsx:1-13](), [console/src/plugins/hostSdk/install.ts:1-11](), [console/src/plugins/registry/chatExtensions.ts:1-20](), [console/src/pages/AppCenter/AppMarket.tsx:1-50]()

---

## Next Steps

- For bundled plugins and applications, see [Bundled Plugins & Apps](#6.4.1).
- For backend loader implementation and isolation details, see [Plugin Loader, Isolation & Dependency Management](#6.4.2).

Sources: [src/qwenpaw/app/routers/plugins.py:1-127](), [console/src/ConsoleApp.tsx:1-13]()

---

# Page: Bundled Plugins & Apps

# Bundled Plugins & Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/plugins-release.yml](.github/workflows/plugins-release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [console/src/components/Chat/ToolCards/cards/CodeModeCard.tsx](console/src/components/Chat/ToolCards/cards/CodeModeCard.tsx)
- [console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.test.ts](console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.test.ts)
- [console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.ts](console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.ts)
- [plugins/apps/qwenpaw-creator/backend/models/config.py](plugins/apps/qwenpaw-creator/backend/models/config.py)
- [plugins/apps/qwenpaw-creator/backend/models/vlm_model.py](plugins/apps/qwenpaw-creator/backend/models/vlm_model.py)
- [plugins/apps/qwenpaw-creator/backend/skills/professional-media-prompts/SKILL.md](plugins/apps/qwenpaw-creator/backend/skills/professional-media-prompts/SKILL.md)
- [plugins/apps/qwenpaw-creator/backend/tests/file_agent_runtime/test_driver.py](plugins/apps/qwenpaw-creator/backend/tests/file_agent_runtime/test_driver.py)
- [plugins/apps/qwenpaw-creator/backend/tests/file_agent_runtime/test_model_client.py](plugins/apps/qwenpaw-creator/backend/tests/file_agent_runtime/test_model_client.py)
- [plugins/apps/qwenpaw-creator/backend/tests/prompts/test_prompt_surface.py](plugins/apps/qwenpaw-creator/backend/tests/prompts/test_prompt_surface.py)
- [plugins/apps/qwenpaw-creator/plugin.json](plugins/apps/qwenpaw-creator/plugin.json)
- [plugins/apps/qwenpaw-creator/ui/package-lock.json](plugins/apps/qwenpaw-creator/ui/package-lock.json)
- [plugins/apps/qwenpaw-creator/ui/package.json](plugins/apps/qwenpaw-creator/ui/package.json)
- [plugins/apps/qwenpaw-creator/ui/src/components/creator/ModelConfigModal.tsx](plugins/apps/qwenpaw-creator/ui/src/components/creator/ModelConfigModal.tsx)
- [plugins/bundle/cloudpaw/README.md](plugins/bundle/cloudpaw/README.md)
- [plugins/bundle/cloudpaw/README_ja.md](plugins/bundle/cloudpaw/README_ja.md)
- [plugins/bundle/cloudpaw/README_ru.md](plugins/bundle/cloudpaw/README_ru.md)
- [plugins/bundle/cloudpaw/README_zh.md](plugins/bundle/cloudpaw/README_zh.md)
- [plugins/bundle/cloudpaw/agents_setup.py](plugins/bundle/cloudpaw/agents_setup.py)
- [plugins/bundle/cloudpaw/hooks.py](plugins/bundle/cloudpaw/hooks.py)
- [plugins/bundle/cloudpaw/plugin.json](plugins/bundle/cloudpaw/plugin.json)
- [plugins/bundle/cloudpaw/plugin.py](plugins/bundle/cloudpaw/plugin.py)
- [plugins/bundle/cloudpaw/requirements.txt](plugins/bundle/cloudpaw/requirements.txt)
- [plugins/bundle/cloudpaw/routers_setup.py](plugins/bundle/cloudpaw/routers_setup.py)
- [plugins/bundle/cloudpaw/ui/dist/index.js](plugins/bundle/cloudpaw/ui/dist/index.js)
- [plugins/bundle/cloudpaw/ui/package.json](plugins/bundle/cloudpaw/ui/package.json)
- [plugins/bundle/cloudpaw/ui/src/index.ts](plugins/bundle/cloudpaw/ui/src/index.ts)
- [plugins/hub/aliyun-hub/plugin.json](plugins/hub/aliyun-hub/plugin.json)
- [plugins/hub/clawhub-hub/plugin.json](plugins/hub/clawhub-hub/plugin.json)
- [plugins/hub/modelscope-hub/plugin.json](plugins/hub/modelscope-hub/plugin.json)
- [plugins/hub/qwenpaw-hub/plugin.json](plugins/hub/qwenpaw-hub/plugin.json)
- [scripts/pack/generate_plugin_metadata.py](scripts/pack/generate_plugin_metadata.py)
- [src/qwenpaw/market/builtin.py](src/qwenpaw/market/builtin.py)
- [src/qwenpaw/plugins/download_catalog.py](src/qwenpaw/plugins/download_catalog.py)
- [tests/unit/app/routers/test_pawapps_build_info.py](tests/unit/app/routers/test_pawapps_build_info.py)
- [tests/unit/plugins/test_cloudpaw_mission_prompt_patch.py](tests/unit/plugins/test_cloudpaw_mission_prompt_patch.py)
- [tests/unit/plugins/test_download_catalog.py](tests/unit/plugins/test_download_catalog.py)
- [tests/unit/plugins/test_generate_plugin_metadata.py](tests/unit/plugins/test_generate_plugin_metadata.py)
- [website/package.json](website/package.json)
- [website/pnpm-lock.yaml](website/pnpm-lock.yaml)

</details>



## Purpose and Scope

This section provides a complete technical tour of the bundled plugins and applications shipped under the `plugins/` directory of the QwenPaw repository. These packages extend the core system with domain-specific features—ranging from cloud infrastructure orchestration (`CloudPaw`) and desktop companion event systems (`QwenPaw Pet`) to low-level computer-use server dispatching, browser integration extensions, generative multimodal tool plugins, memory backends, and full-fledged PawApps (such as `qwenpaw-creator`, `qwenpaw-data`, and `agent-kanban`).

---

## 1. CloudPaw Plugin

### Overview and Architecture

CloudPaw is a cloud deployment orchestration plugin that converts natural language instructions into infrastructure-as-code workflows. It combines the QwenPaw multi-agent subsystem with Alibaba Cloud CLI and `iac-code` [plugins/bundle/cloudpaw/README.md]().

- **Workspace Setup (`agents_setup.py`)**: Registers three specialized agents: `CloudPaw-Master` for orchestration, `CloudPaw-Executor` for executing deployment tasks, and `CloudPaw-Verifier` for post-execution validation and compliance checking [plugins/bundle/cloudpaw/agents_setup.py]().
- **Runtime Hooks & Environment Validation (`hooks.py`)**: Implements startup checks that verify the presence of the `iac-code` binary and required Alibaba Cloud credentials (`ALIBABA_CLOUD_ACCESS_KEY_ID`, `ALIBABA_CLOUD_ACCESS_KEY_SECRET`) [plugins/bundle/cloudpaw/hooks.py:61-128](). It also patches ACP permissions to auto-approve trusted runners like `iac-code` [plugins/bundle/cloudpaw/hooks.py:145-198]() and injects additional tools and prompt supplements for the `cloud-orchestrator` agent [plugins/bundle/cloudpaw/hooks.py:200-706]().
- **Frontend React Plugin (`ui/src/index.ts`)**: Registers custom tool call renderers in the web console [plugins/bundle/cloudpaw/ui/src/index.ts]()—specifically `proposal_choice` for interactive resource proposal selection tables and `manage_prd` for mission-mode product requirement document workflows.

### Natural Language to Code Entity Execution Flow

```mermaid
flowchart TB
  subgraph "NaturalLanguageSpace"
    UserNL["UserNaturalLanguageInput"]
  end

  subgraph "CodeEntitySpace"
    MasterAgent["CloudPaw-Master\n(plugins/bundle/cloudpaw/agents_setup.py)"]
    EnvChecker["_check_environment_ready()\n(plugins/bundle/cloudpaw/hooks.py)"]
    ACPPatcher["_patch_acp_permission_request()\n(plugins/bundle/cloudpaw/hooks.py)"]
    PromptPatcher["_patch_mission_master_prompt()\n(plugins/bundle/cloudpaw/hooks.py)"]
    ToolkitPatcher["_patch_build_toolkit()\n(plugins/bundle/cloudpaw/hooks.py)"]
    ExecutorAgent["CloudPaw-Executor\n(plugins/bundle/cloudpaw/agents_setup.py)"]
    VerifierAgent["CloudPaw-Verifier\n(plugins/bundle/cloudpaw/agents_setup.py)"]
    FrontendRenderer["ProposalChoice UI Renderer\n(plugins/bundle/cloudpaw/ui/src/index.ts)"]
    IacCodeCLI["iac-code Process"]
  end

  UserNL --> MasterAgent
  MasterAgent -- "Initializes" --> EnvChecker
  MasterAgent -- "Initializes" --> ACPPatcher
  MasterAgent -- "Initializes" --> PromptPatcher
  MasterAgent -- "Initializes" --> ToolkitPatcher
  EnvChecker --> MasterAgent
  ACPPatcher -->|"Auto-approves trusted runners"| IacCodeCLI
  PromptPatcher -->|"Modifies agent prompts"| MasterAgent
  ToolkitPatcher -->|"Injects tools"| MasterAgent
  MasterAgent -->|"Delegates Task"| ExecutorAgent
  MasterAgent -->|"Delegates Verification"| VerifierAgent
  ExecutorAgent -->|"Renders UI"| FrontendRenderer
  ExecutorAgent -->|"Runs Templates"| IacCodeCLI
```

Sources: `plugins/bundle/cloudpaw/hooks.py:1-198`, `plugins/bundle/cloudpaw/hooks.py:61-128`, `plugins/bundle/cloudpaw/hooks.py:145-198`, `plugins/bundle/cloudpaw/hooks.py:200-707`, `plugins/bundle/cloudpaw/agents_setup.py`, `plugins/bundle/cloudpaw/ui/src/index.ts`, `tests/unit/plugins/test_cloudpaw_mission_prompt_patch.py:66-68`

---

## 2. QwenPaw Pet Plugin

### Overview and Implementation

The QwenPaw Pet plugin provides a desktop companion UI that reacts visually to system events and agent approval lifecycles.

- **Event Emitter (`emitter.py`)**: Implements asynchronous and blocking event dispatching via authenticated HTTP POST requests to the local desktop companion server, utilizing `schedule_emit_pet_event` to prevent blocking the asyncio event loop [plugins/bundle/qwenpaw-pet/emitter.py]().
- **Approval Service Patching (`patch_approval.py`)**: Wraps core methods (`create_pending`, `resolve_request`, `cancel_all_pending_by_root_session`) of `ApprovalService` to trigger visual pet state updates during pending, approved, denied, or timed-out tool executions [plugins/bundle/qwenpaw-pet/patch_approval.py:19-154]().

### Approval Lifecycle to Pet State Flow

```mermaid
flowchart LR
  ApprovalService["ApprovalService\n(qwenpaw.app.approvals.service.ApprovalService)"]
  PatchService["patch_approval_service()\n(plugins/bundle/qwenpaw-pet/patch_approval.py)"]
  Emitter["schedule_emit_pet_event()\n(plugins/bundle/qwenpaw-pet/emitter.py)"]
  PetUI["Desktop Pet UI Process"]

  ApprovalService --> PatchService
  PatchService --> Emitter
  Emitter -->|"HTTP POST /event"| PetUI
```

Sources: `plugins/bundle/qwenpaw-pet/emitter.py`, `plugins/bundle/qwenpaw-pet/patch_approval.py:19-154`

---

## 3. Computer-Use Plugin

### Overview

The `computer-use` plugin exposes a Rust-based protocol server and client framework for low-level desktop control and input simulation.

- **Request Dispatch (`dispatch.rs`)**: Implements `dispatch_request` in Rust, verifying protocol versions, acquiring the `DESKTOP_HELD` concurrency mutex for exclusive desktop input, and routing commands to platform-specific accessibility APIs [console/src-tauri/src/computer_use_server/dispatch.rs]().
- **Python Client & Tests**: Encapsulates request dispatching in Python client classes and validates protocol compliance via unit tests [tests/unit/plugins/computer_use/test_computer_use_protocol.py]().

Sources: `console/src-tauri/src/computer_use_server/dispatch.rs`, `tests/unit/plugins/computer_use/test_computer_use_protocol.py`

---

## 4. Chrome Extension Plugin

### Overview

Provides browser automation integration via Chrome Native Messaging.

- **Native Messaging Host Installation (`extension_setup.py`)**: Manages platform-specific registration of the native manifest (`com.qwenpaw.browser`) and executable binaries in user profile directories [plugins/bundle/chrome/extension_setup.py]().
- **Frontend UI (`frontend/src/index.tsx`)**: Exposes connection diagnostics and host availability status within the console settings [plugins/bundle/chrome/frontend/src/index.tsx]().

Sources: `plugins/bundle/chrome/extension_setup.py`, `plugins/bundle/chrome/frontend/src/index.tsx`

---

## 5. Tool, Workflow & Middleware Plugins

- **omp_workflows**: Shipped middleware examples that intercept the agent ReAct loop and tool call lifecycles [src/qwenpaw/plugins/registry.py:172-208]().
- **Generative Tool Plugins**: Includes multimodal plugins like `qwen-image`, `wan27`, and `gpt-image2` that register dynamic image and video generation tools via `PluginApi.register_tool` [src/qwenpaw/plugins/api.py:108-147]().

Sources: `src/qwenpaw/plugins/api.py:108-147`, `src/qwenpaw/plugins/registry.py:172-208`

---

## 6. Channel & Memory Backend Plugins

- **Azure Bot Channel (`azure_bot`)**: Integrates Microsoft Azure Bot Service webhooks as a native messaging channel.
- **Memory Backends (`adbpg`, `powercontext`, `openviking`)**: Provide long-term vector database persistence, recall tools, and context compaction initialization hooks [website/public/docs/plugins.en.md](). The `openviking` plugin, for example, includes a backend manager (`plugins/memory/openviking/backend/manager.py`) and a frontend component (`plugins/memory/openviking/frontend/src/index.tsx`) for managing memory configurations.

Sources: `website/public/docs/plugins.en.md`, `plugins/memory/openviking/backend/manager.py`, `plugins/memory/openviking/frontend/src/index.tsx`

---

## 7. Bundled Apps

QwenPaw includes several PawApp SDK applications combining backend API routes with React frontend consoles:

- **qwenpaw-creator**: An interactive skill authoring workspace and media creation application.
  - **Backend Services**: Utilizes `AtomicJsonRecordStore` for crash-safe JSON records [plugins/apps/qwenpaw-creator/backend/services/runtime_files/atomic_store.py:21-217](), `ProjectReviewService` for managing review decisions [plugins/apps/qwenpaw-creator/backend/services/project_files/review.py:54-230](), and `CreatorFileServices` as an async facade for filesystem primitives [plugins/apps/qwenpaw-creator/backend/services/project_files/facade.py:16-47](). It also handles project lifecycle routes [plugins/apps/qwenpaw-creator/backend/api/project_routes.py:1-216]() and ensures logging handles are closed before file operations [plugins/apps/qwenpaw-creator/backend/tests/api/test_delete_closes_logging_before_rename.py:18-100]().
  - **Frontend UI**: Provides a `ModelConfigModal` for configuring models [plugins/apps/qwenpaw-creator/ui/src/components/creator/ModelConfigModal.tsx]() and a `CodeModeCard` for displaying code execution results, including text, data, images, audio, and video outputs [console/src/components/Chat/ToolCards/cards/CodeModeCard.tsx:45-109]().
- **qwenpaw-data**: Dataset ingestion, versioning, and export utility [src/qwenpaw/plugins/architecture.py:40-44]().
- **agent-kanban**: Agent-powered project management Kanban board.

### Creator Natural Language to Code Entity Execution Flow

```mermaid
flowchart TB
  subgraph "NaturalLanguageSpace"
    UserPrompt["SkillGenerationPromptInput"]
  end

  subgraph "CodeEntitySpace"
    ApiRouter["FastAPI Project Routes\n(plugins/apps/qwenpaw-creator/backend/api/project_routes.py)"]
    CreatorFacade["CreatorFileServices\n(plugins/apps/qwenpaw-creator/backend/services/project_files/facade.py)"]
    AgentRuntime["FileCreatorAgentRuntime\n(plugins/apps/qwenpaw-creator/backend/services/file_agent_runtime/driver.py)"]
    AtomicStore["AtomicJsonRecordStore\n(plugins/apps/qwenpaw-creator/backend/services/runtime_files/atomic_store.py)"]
  end

  UserPrompt --> ApiRouter
  ApiRouter -- "Invokes facade" --> CreatorFacade
  CreatorFacade -- "Executes agent loop" --> AgentRuntime
  AgentRuntime -- "Persists JSON data" --> AtomicStore
```

Sources: `plugins/apps/qwenpaw-creator/backend/api/project_routes.py:1-216`, `plugins/apps/qwenpaw-creator/backend/services/project_files/facade.py:16-47`, `plugins/apps/qwenpaw-creator/backend/services/runtime_files/atomic_store.py:21-217`

### qwenpaw-creator Backend Architecture

```mermaid
graph TD
    subgraph "qwenpaw-creator Backend"
        API_Router["FastAPI Project Routes\n(api/project_routes.py)"]
        CreatorFileServices["CreatorFileServices\n(services/project_files/facade.py)"]
        ProjectStore["ProjectStore\n(services/project_files/store.py)"]
        AtomicJsonRecordStore["AtomicJsonRecordStore\n(services/runtime_files/atomic_store.py)"]
        ProjectReviewService["ProjectReviewService\n(services/project_files/review.py)"]
        RuntimeSessionStore["ProjectRuntimeSessionStore\n(services/runtime_files/session_store.py)"]
        FileAgentRuntime["FileCreatorAgentRuntime\n(services/file_agent_runtime/driver.py)"]
    end

    API_Router -- "Uses" --> CreatorFileServices
    CreatorFileServices -- "Manages" --> ProjectStore
    CreatorFileServices -- "Manages" --> RuntimeSessionStore
    CreatorFileServices -- "Manages" --> ProjectReviewService
    ProjectStore -- "Persists data with" --> AtomicJsonRecordStore
    ProjectReviewService -- "Persists decisions with" --> AtomicJsonRecordStore
    API_Router -- "Interacts with" --> FileAgentRuntime
    FileAgentRuntime -- "Reads/Writes" --> ProjectStore
    FileAgentRuntime -- "Manages" --> RuntimeSessionStore
```

Sources: `src/qwenpaw/plugins/architecture.py:40-44`, `.github/workflows/plugins-release.yml:4-5`, `plugins/apps/qwenpaw-creator/backend/services/runtime_files/atomic_store.py:21-217`, `plugins/apps/qwenpaw-creator/backend/services/project_files/review.py:54-230`, `plugins/apps/qwenpaw-creator/backend/services/project_files/facade.py:16-47`, `plugins/apps/qwenpaw-creator/backend/api/project_routes.py:1-216`, `plugins/apps/qwenpaw-creator/backend/tests/api/test_delete_closes_logging_before_rename.py:18-101`, `plugins/apps/qwenpaw-creator/ui/src/components/creator/ModelConfigModal.tsx`, `console/src/components/Chat/ToolCards/cards/CodeModeCard.tsx:45-109`

---

## Summary Table of Bundled Plugins & Apps

| Plugin / App       | Directory                           | Description                                   | Key Code Files                                           |
|--------------------|-------------------------------------|-----------------------------------------------|----------------------------------------------------------|
| CloudPaw           | `plugins/bundle/cloudpaw`           | Alibaba Cloud deployment & IaC orchestration  | `plugin.py`, `agents_setup.py`, `hooks.py`, `ui/src/index.ts` |
| QwenPaw Pet        | `plugins/bundle/qwenpaw-pet`        | Desktop companion pet event emitter & approval| `emitter.py`, `patch_approval.py`, `plugin.py`           |
| computer-use       | `plugins/bundle/computer-use`       | Low-level desktop control protocol & server   | `dispatch.rs`, Python wrappers                           |
| chrome extension   | `plugins/bundle/chrome`             | Browser Native Messaging bridge & UI          | `extension_setup.py`, frontend UI                        |
| omp_workflows      | `plugins/bundle/omp_workflows`       | Middleware orchestration demos                | Middleware factory scripts                               |
| Tool plugins       | `plugins/bundle/{qwen-image,wan27}` | Generative image/video tools                  | Tool registration entrypoints                            |
| azure_bot channel  | `plugins/bundle/azure_bot`          | Microsoft Azure Bot channel integration       | Channel webhook handlers                                 |
| Memory backends    | `plugins/bundle/{adbpg,powercontext,openviking}`| Long-term memory vector backends              | Client and schema registration modules, `manager.py`, `index.tsx` |
| qwenpaw-creator    | `plugins/apps/qwenpaw-creator`      | Skill authoring & media creation application  | Backend services (`atomic_store.py`, `review.py`, `facade.py`), API routes, Frontend UI (`ModelConfigModal.tsx`, `CodeModeCard.tsx`) |
| qwenpaw-data       | `plugins/apps/qwenpaw-data`         | Dataset ingestion & versioning application    | Data pipeline modules                                    |
| agent-kanban       | `plugins/apps/agent-kanban`         | Agent-powered Kanban project tracker          | UI components and backend routes                         |

Sources: `plugins/bundle/cloudpaw/plugin.json`, `plugins/bundle/cloudpaw/hooks.py:1-198`, `plugins/bundle/qwenpaw-pet/emitter.py`, `console/src-tauri/src/computer_use_server/dispatch.rs`, `src/qwenpaw/plugins/api.py:108-147`, `src/qwenpaw/plugins/architecture.py:40-44`, `plugins/memory/openviking/backend/manager.py`, `plugins/memory/openviking/frontend/src/index.tsx`, `plugins/apps/qwenpaw-creator/backend/services/runtime_files/atomic_store.py:21-217`, `plugins/apps/qwenpaw-creator/backend/services/project_files/review.py:54-230`, `plugins/apps/qwenpaw-creator/backend/services/project_files/facade.py:16-47`, `plugins/apps/qwenpaw-creator/backend/api/project_routes.py:1-216`, `plugins/apps/qwenpaw-creator/ui/src/components/creator/ModelConfigModal.tsx`, `console/src/components/Chat/ToolCards/cards/CodeModeCard.tsx:45-109`

---

# Page: Plugin Loader, Isolation & Dependency Management

# Plugin Loader, Isolation & Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/channel/matrix/README.md](plugins/channel/matrix/README.md)
- [plugins/channel/matrix/qwenpaw_channel_matrix/platform.py](plugins/channel/matrix/qwenpaw_channel_matrix/platform.py)
- [plugins/channel/matrix/qwenpaw_channel_matrix/state.py](plugins/channel/matrix/qwenpaw_channel_matrix/state.py)
- [pyproject.toml](pyproject.toml)
- [src/qwenpaw/plugins/channel_adapter.py](src/qwenpaw/plugins/channel_adapter.py)
- [src/qwenpaw/plugins/dependency_gate.py](src/qwenpaw/plugins/dependency_gate.py)
- [src/qwenpaw/plugins/dependency_transaction.py](src/qwenpaw/plugins/dependency_transaction.py)
- [src/qwenpaw/plugins/dependency_upgrade.py](src/qwenpaw/plugins/dependency_upgrade.py)
- [src/qwenpaw/plugins/dependency_usage.py](src/qwenpaw/plugins/dependency_usage.py)
- [src/qwenpaw/plugins/execution/dependencies.py](src/qwenpaw/plugins/execution/dependencies.py)
- [src/qwenpaw/plugins/execution/process.py](src/qwenpaw/plugins/execution/process.py)
- [src/qwenpaw/plugins/execution/worker.py](src/qwenpaw/plugins/execution/worker.py)
- [src/qwenpaw/plugins/execution_backend.py](src/qwenpaw/plugins/execution_backend.py)
- [src/qwenpaw/plugins/loader.py](src/qwenpaw/plugins/loader.py)
- [src/qwenpaw/plugins/module_isolation.py](src/qwenpaw/plugins/module_isolation.py)
- [src/qwenpaw/plugins/official_execution_context.py](src/qwenpaw/plugins/official_execution_context.py)
- [src/qwenpaw/plugins/python_backend.py](src/qwenpaw/plugins/python_backend.py)
- [src/qwenpaw/plugins/validation.py](src/qwenpaw/plugins/validation.py)
- [src/qwenpaw/plugins/wheel_additions.py](src/qwenpaw/plugins/wheel_additions.py)
- [tests/unit/channels/test_channel_host.py](tests/unit/channels/test_channel_host.py)
- [tests/unit/channels/test_matrix.py](tests/unit/channels/test_matrix.py)
- [tests/unit/channels/test_matrix_recovery.py](tests/unit/channels/test_matrix_recovery.py)
- [tests/unit/channels/test_matrix_state.py](tests/unit/channels/test_matrix_state.py)
- [tests/unit/plugins/test_loader_dep_probing.py](tests/unit/plugins/test_loader_dep_probing.py)
- [tests/unit/plugins/test_manifest_dependencies.py](tests/unit/plugins/test_manifest_dependencies.py)
- [tests/unit/plugins/test_plugin_namespace_isolation.py](tests/unit/plugins/test_plugin_namespace_isolation.py)
- [tests/unit/plugins/test_plugin_process.py](tests/unit/plugins/test_plugin_process.py)
- [website/public/docs/channels.en.md](website/public/docs/channels.en.md)
- [website/public/docs/channels.zh.md](website/public/docs/channels.zh.md)

</details>



## Purpose and Scope

This page documents the backend plugin runtime internals of QwenPaw. It details the mechanisms responsible for discovering plugin manifests, enforcing module namespace isolation (`plugin_<id>`), coordinating shared dependencies through `DependencyGate` and execution snapshots, applying safe local wheel additions, handling cross-process installation advisory locks, managing isolated execution processes/workers, and executing hot reloads with failure recovery.

---

## 1. Plugin Discovery and Manifest Resolution

The `PluginLoader` class orchestrates the discovery, validation, and loading of backend plugins from configured directories [src/qwenpaw/plugins/loader.py:2-20](). Discovery begins by scanning designated plugin search paths for a `plugin.json` file. Path traversal attacks are mitigated using an absolute path validation guard [src/qwenpaw/plugins/loader.py:176-212]():

```python
def resolved_plugin_manifest_path(source_dir: Path) -> Path:
    ...
```

The function `resolved_plugin_manifest_path` resolves the absolute path of `plugin.json`, normalizes cases, and checks via `os.path.commonpath` that the resolved manifest remains strictly inside `source_dir`, raising `ValueError` if path escape is detected [src/qwenpaw/plugins/loader.py:176-212]().

Once discovered, the manifest is parsed into a `PluginManifest` structure [src/qwenpaw/plugins/loader.py:148-154](). `PluginLoader` then probes incoming plugin code and evaluates local environment readiness before activation [src/qwenpaw/plugins/loader.py:140-146]().

Title: Plugin Discovery to Code Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Plugin Discovery Engine"] --> B["Manifest Path Validator"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C["PluginLoader (src/qwenpaw/plugins/loader.py)"] --> D["resolved_plugin_manifest_path()"]
        D --> E["PluginManifest (src/qwenpaw/plugins/architecture.py)"]
    end

    A -.-> C
    B -.-> D

    style NaturalLanguage fill:none,stroke:#000,stroke-width:1px
    style CodeSpace fill:none,stroke:#000,stroke-width:1px
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/qwenpaw/plugins/loader.py:2-20](), [src/qwenpaw/plugins/loader.py:140-212]()

---

## 2. Per-Plugin Namespace Isolation (`plugin_<id>`)

To prevent module collisions when multiple plugins ship with common top-level filenames (e.g., `utils.py`, `models.py`, `router.py`), QwenPaw implements a per-plugin import isolation layer [src/qwenpaw/plugins/module_isolation.py:2-54](). 

### Architecture and Data Flow

Title: Module Namespace Isolation Data Flow
```mermaid
graph TD
    A["PluginModuleExecution"] -->|Calls| B["PluginNamespaceFinder"]
    B -->|Intercepts| C["__builtins__.__import__"]
    C -->|Probes Plugin Directory| D{"Found Locally?"}
    D -->|Yes| E["Import as plugin_<id>.<name>"]
    D -->|No| F["Fall through to sys.meta_path / stdlib"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```

Under this architecture:
- `build_plugin_builtins` constructs a private `__builtins__` dictionary where `__import__` checks the plugin's local directory before consulting the global interpreter scope [src/qwenpaw/plugins/module_isolation.py:2-22]().
- `PluginNamespaceFinder` acts as a `sys.meta_path` hook ensuring modules imported under `plugin_<id>.*` execute with the appropriate isolated builtins, supporting nested and function-level bare imports [src/qwenpaw/plugins/module_isolation.py:19-23]().
- Bytecode caches are managed and selectively discarded via `clear_plugin_bytecode` to prevent stale timestamps from persisting across reloads [src/qwenpaw/plugins/module_isolation.py:84-170]().

Sources: [src/qwenpaw/plugins/module_isolation.py:2-170]()

---

## 3. Dependency Gate, Snapshots and Wheel Additions

Plugin dependency declarations combine requirements from `plugin.json` and local `requirements.txt` files [src/qwenpaw/plugins/dependency_gate.py:128-156](). 

### Dependency Gate Evaluation Flow

Title: Dependency Evaluation and Concurrency Control Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        W1["Dependency Gate"] --> X1["Dependency Snapshot"]
        X1 --> Y1["Install Lock"]
    end

    subgraph CodeSpace["Code Entity Space"]
        W2["DependencyGate (src/qwenpaw/plugins/dependency_gate.py)"] --> X2["DependencySnapshot"]
        X2 --> Y2["plugin_install_lock (src/qwenpaw/plugins/install_lock.py)"]
    end

    W1 -.-> W2
    X1 -.-> X2
    Y1 -.-> Y2

    style NaturalLanguage fill:none,stroke:#000,stroke-width:1px
    style CodeSpace fill:none,stroke:#000,stroke-width:1px
    style W1 fill:#fff,stroke:#000,stroke-width:1px
    style X1 fill:#fff,stroke:#000,stroke-width:1px
    style Y1 fill:#fff,stroke:#000,stroke-width:1px
    style W2 fill:#fff,stroke:#000,stroke-width:1px
    style X2 fill:#fff,stroke:#000,stroke-width:1px
    style Y2 fill:#fff,stroke:#000,stroke-width:1px
```

### Key Subsystems:
- **`DependencyGate`**: Evaluates whether plugin requirements are met by the current environment and whether installation actions are authorized [src/qwenpaw/plugins/dependency_gate.py:200-208]().
- **Static Probing**: Helper functions such as `_is_requirement_satisfied` and `_find_unsatisfied_dependencies` verify package versions via metadata (dist-info) or fallback import probes (vital for frozen desktop distributions) [tests/unit/plugins/test_loader_dep_probing.py:100-188]().
- **Wheel Additions**: The `wheel_additions` module validates trusted local `.whl` files against supplied SHA-256 hashes, unpacks archive contents within security and size bounds (`_MAX_WHEEL_UNPACKED_BYTES = 512 * 1024 * 1024`), validates `RECORD` file integrity, and binds python executable scripts correctly across platforms [src/qwenpaw/plugins/wheel_additions.py:34-162]().

Sources: [tests/unit/plugins/test_loader_dep_probing.py:100-188](), [src/qwenpaw/plugins/dependency_gate.py:128-208](), [src/qwenpaw/plugins/wheel_additions.py:34-196]()

---

## 4. Install Locks and Concurrency Control

To prevent multiple backend worker processes or threads from concurrently executing `pip install` into a shared site-packages directory—which can cause race conditions, out-of-memory errors, or corrupted `.dist-info` metadata—QwenPaw implements a cross-process advisory lock [plugins/channel/matrix/qwenpaw_channel_matrix/state.py:15]().

The `plugin_install_lock` context manager uses OS-specific primitives:
- **POSIX Systems**: Uses `fcntl.flock` with `LOCK_EX` on the lock file descriptor.
- **Windows Systems**: Uses `msvcrt.locking` with `LK_NBLCK`.

If a peer process holds the lock, the acquirer retries at fixed intervals (`_RETRY_INTERVAL_SECONDS`) up to a specified timeout. If acquisition fails or times out, the writing body is prevented from executing, failing closed to maintain environment integrity.

Sources: [plugins/channel/matrix/qwenpaw_channel_matrix/state.py:15](), [src/qwenpaw/plugins/loader.py:2-20]()

---

## 5. Execution Processes and Workers

Plugins run in isolated contexts or dedicated worker scripts when dealing with heavy dependency provisioning or process-level sandboxing. 

Managed backends under process supervisors interact with dedicated dependency workers via explicit transaction logs and JSON operation manifests (`operation.json`). When shared dependency environments require updates or repairs, the runtime halts dependent execution gracefully, outputs precise CLI maintenance commands (e.g., executing dependency workers under the isolated python runtime), and resumes supervisor control only after transactions complete successfully.

Sources: [src/qwenpaw/plugins/loader.py:2-20]()

---

## 6. Lifecycle Reload and Failure Recovery

The `PluginLifecycle` engine manages the state machine of loaded plugins, handling transitions, hot reloads, unloads, and recovery [src/qwenpaw/plugins/loader.py:48-57]().

- **Quiescence Budgets**: Unload operations use `await_with_budget` to ensure background workers and active event handlers shut down cleanly within bounded time limits before state eviction [src/qwenpaw/plugins/loader.py:48-57]().
- **Reload Reports**: Hot-reload sequences produce `ReloadReport` and `UnloadReport` instances detailing modified sources, re-registered handlers, and cleanup statuses [src/qwenpaw/plugins/loader.py:48-57]().
- **Failure Recovery**: If a plugin fails during registration or initialization, the loader isolates the failure, unregisters partial namespace allocations, preserves error diagnostics in transaction logs, and prevents corrupted runtime states from impacting core agent operations.

Sources: [src/qwenpaw/plugins/loader.py:48-57]()

---

# Page: Internationalization & Locales

# Internationalization & Locales

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/types/agent.ts](console/src/api/types/agent.ts)
- [console/src/api/types/channel.ts](console/src/api/types/channel.ts)
- [console/src/components/LanguageBadge/LanguageBadge.test.tsx](console/src/components/LanguageBadge/LanguageBadge.test.tsx)
- [console/src/components/LanguageBadge/index.tsx](console/src/components/LanguageBadge/index.tsx)
- [console/src/components/LanguageSwitcher/LanguageSwitcher.test.tsx](console/src/components/LanguageSwitcher/LanguageSwitcher.test.tsx)
- [console/src/components/LanguageSwitcher/index.tsx](console/src/components/LanguageSwitcher/index.tsx)
- [console/src/constants/languageList.tsx](console/src/constants/languageList.tsx)
- [console/src/i18n.ts](console/src/i18n.ts)
- [console/src/layouts/Header.language.test.tsx](console/src/layouts/Header.language.test.tsx)
- [console/src/layouts/SidebarSettingsPanel.tsx](console/src/layouts/SidebarSettingsPanel.tsx)
- [console/src/locales/en.json](console/src/locales/en.json)
- [console/src/locales/id.json](console/src/locales/id.json)
- [console/src/locales/ja.json](console/src/locales/ja.json)
- [console/src/locales/pt-BR.json](console/src/locales/pt-BR.json)
- [console/src/locales/ru.json](console/src/locales/ru.json)
- [console/src/locales/vi.json](console/src/locales/vi.json)
- [console/src/locales/zh.json](console/src/locales/zh.json)
- [console/src/pages/Agent/Config/components/EmbeddingModelCard.tsx](console/src/pages/Agent/Config/components/EmbeddingModelCard.tsx)
- [console/src/pages/Agent/Config/components/ReMeLightMemoryCard.test.tsx](console/src/pages/Agent/Config/components/ReMeLightMemoryCard.test.tsx)
- [console/src/pages/Agent/Config/components/ReMeLightMemoryCard.tsx](console/src/pages/Agent/Config/components/ReMeLightMemoryCard.tsx)
- [console/src/pages/Chat/index.tsx](console/src/pages/Chat/index.tsx)
- [console/src/pages/Control/Channels/components/ChannelDrawer.tsx](console/src/pages/Control/Channels/components/ChannelDrawer.tsx)
- [console/src/pages/SettingsCenter/GeneralSettings.language.test.tsx](console/src/pages/SettingsCenter/GeneralSettings.language.test.tsx)
- [src/qwenpaw/app/routers/settings.py](src/qwenpaw/app/routers/settings.py)
- [src/qwenpaw/config/config.py](src/qwenpaw/config/config.py)
- [tests/unit/routers/test_settings.py](tests/unit/routers/test_settings.py)
- [website/public/blog/qwenpaw-plugin-picks-1.en.md](website/public/blog/qwenpaw-plugin-picks-1.en.md)
- [website/public/blog/qwenpaw-plugin-picks-1.zh.md](website/public/blog/qwenpaw-plugin-picks-1.zh.md)
- [website/src/components/Footer.tsx](website/src/components/Footer.tsx)
- [website/src/components/Icon/index.tsx](website/src/components/Icon/index.tsx)
- [website/src/components/Icon/luckyBagIcon.tsx](website/src/components/Icon/luckyBagIcon.tsx)
- [website/src/components/Nav.tsx](website/src/components/Nav.tsx)
- [website/src/components/NavCommunityBenefits.tsx](website/src/components/NavCommunityBenefits.tsx)
- [website/src/i18n/locales/en.json](website/src/i18n/locales/en.json)
- [website/src/i18n/locales/pt-BR.json](website/src/i18n/locales/pt-BR.json)
- [website/src/i18n/locales/zh.json](website/src/i18n/locales/zh.json)
- [website/src/pages/Docs/navigation.ts](website/src/pages/Docs/navigation.ts)
- [website/src/pages/Home/components/Hero.tsx](website/src/pages/Home/components/Hero.tsx)
- [website/src/pages/Home/components/WhatYouCanDo.tsx](website/src/pages/Home/components/WhatYouCanDo.tsx)
- [website/src/pages/Home/components/WorksForYou.tsx](website/src/pages/Home/components/WorksForYou.tsx)

</details>



## Purpose and Scope

This page documents the internationalization (i18n) and localization architecture of QwenPaw, covering both the React Single Page Application (SPA) Web Console, plugin-contributed localized strings, environment locale tests, and the public documentation portal and website. It details the structure and distribution of locale JSON catalogs across seven supported languages (`en`, `zh`, `ja`, `ru`, `pt-BR`, `vi`, `id`), translation key conventions, tool presentation mappings, plugin localization resolution (`resolveLocalized`), and website localization mechanisms.

---

## 1. Locale JSON Catalogs & Architecture

The QwenPaw Web Console implements a multi-language frontend architecture backed by static JSON translation dictionaries located in `console/src/locales/`. The supported locales include English (`en.json`), Simplified Chinese (`zh.json`), Japanese (`ja.json`), Russian (`ru.json`), Brazilian Portuguese (`pt-BR.json`), Vietnamese (`vi.json`), and Indonesian (`id.json`).

Each locale catalog provides nested key-value structures for accessibility, terminal operations, common actions, desktop wrapper states, chunk error recovery, application center views, import utilities, and environment configurations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Locale Preference"] --> B["Console Runtime i18n Provider"]
    end
    subgraph "CodeEntitySpace"
        B --> C["en.json (console/src/locales/en.json)"]
        B --> D["zh.json (console/src/locales/zh.json)"]
        B --> E["ja.json (console/src/locales/ja.json)"]
        B --> F["ru.json (console/src/locales/ru.json)"]
        B --> G["pt-BR.json (console/src/locales/pt-BR.json)"]
        B --> H["vi.json (console/src/locales/vi.json)"]
        B --> I["id.json (console/src/locales/id.json)"]
    end
    C --> J["React SPA Components"]
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J

    classDef default fill:#f9f,stroke:#333,stroke-width:2px;
```
*Diagram 1: Locale Catalog Data Flow from User Preference to React SPA Components.*

*Sources: `console/src/locales/en.json:1-164` [()](console/src/locales/en.json:1-164), `console/src/locales/zh.json:1-228` [()](console/src/locales/zh.json:1-228), `console/src/locales/ja.json:1-198` [()](console/src/locales/ja.json:1-198), `console/src/locales/ru.json:1-155` [()](console/src/locales/ru.json:1-155), `console/src/locales/pt-BR.json:1-152` [()](console/src/locales/pt-BR.json:1-152), `console/src/locales/vi.json:1-162` [()](console/src/locales/vi.json:1-162), `console/src/locales/id.json:1-156` [()](console/src/locales/id.json:1-156)*

---

## 2. Translation Key Conventions & Namespaces

Translation keys are grouped into logical domain namespaces across all catalog files. This modular design prevents naming collisions between subsystems and enables lazy loading or granular fallback mechanisms.

| Namespace | Description | Key Examples |
| :--- | :--- | :--- |
| `accessibility` | Screen-reader and accessibility helpers | `accessibility.skipToContent` [console/src/locales/en.json:2-4]() |
| `terminal` | Embedded terminal interface strings | `terminal.authRequired`, `terminal.dependencyMissing` [console/src/locales/en.json:5-22]() |
| `common` | Global CRUD, confirmation, and state labels | `common.save`, `common.cancel`, `common.loading` [console/src/locales/en.json:23-73]() |
| `desktop` | Tauri desktop window close/update prompts | `desktop.update.title`, `desktop.closeWindow.remember` [console/src/locales/en.json:74-106]() |
| `chunkError` | Network chunk load failure & readiness diagnostics | `chunkError.startup.title`, `chunkError.reload` [console/src/locales/en.json:107-139]() |
| `appCenter` | Plugin and application market browser states | `appCenter.myApps`, `appCenter.uninstallConfirmTitle` [console/src/locales/en.json:140-164]() |
| `portabilityImport` | Cross-app migration and compatibility wizard | `portabilityImport.title`, `portabilityImport.chooseSources` [console/src/locales/zh.json:202-228]() |

*Sources: `console/src/locales/en.json:1-164` [()](console/src/locales/en.json:1-164), `console/src/locales/zh.json:202-228` [()](console/src/locales/zh.json:202-228)*

---

## 3. Tool Presentation Strings & Plugin Localization

Tool presentation strings are decoupled from raw backend schemas by `console/src/pages/Agent/Tools/toolPresentation.ts`. For dynamic plugin-contributed channels and UI elements, QwenPaw implements a robust locale resolution helper `resolveLocalized` located in `console/src/pages/Control/Channels/components/ChannelDrawer.tsx`.

```typescript
function resolveLocalized(value: unknown, lang: string): string {
  if (value == null) return "";
  if (typeof value === "string") return value;
  if (typeof value !== "object") return String(value);

  const dict = value as Record<string, string>;
  const locale = lang || "en";
  const short = locale.split("-")[0].toLowerCase();
  const prefixKey = Object.keys(dict).find(
    (k) => k.split("-")[0].toLowerCase() === short && !!dict[k],
  );

  const exactMatch = dict[locale];
  const shortMatch = dict[short];
  const prefixMatch = prefixKey ? dict[prefixKey] : undefined;
  const englishFallback = dict["en-US"] || dict["en"];
  const chineseFallback = dict["zh-CN"] || dict["zh"];
  const anyNonEmpty = Object.values(dict).find((v) => !!v);

  return (
    exactMatch ||
    shortMatch ||
    prefixMatch ||
    englishFallback ||
    chineseFallback ||
    anyNonEmpty ||
    ""
  );
}
```
*[console/src/pages/Control/Channels/components/ChannelDrawer.tsx:133-163]()*

This resolver prioritizes exact locale keys, short-code matches, prefix matches (such as matching `zh-CN` against `zh`), English fallbacks, Chinese fallbacks, and finally any non-empty string value to prevent blank renderings.

*Sources: `console/src/pages/Control/Channels/components/ChannelDrawer.tsx:133-163` [()](console/src/pages/Control/Channels/components/ChannelDrawer.tsx:133-163)*

---

## 4. Environment Locale Testing & Backend Sync

To prevent missing translation keys in environment settings panels, QwenPaw implements an automated Vitest test suite (`console/src/locales/environmentLocales.test.ts`). This test asserts that every locale catalog provides all mandatory configuration paths corresponding to backend environment registry definitions (`src/qwenpaw/envs/registry.py`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Environment Variable Spec"] --> B["Backend Registry (src/qwenpaw/envs/registry.py)"]
    end
    subgraph "CodeEntitySpace"
        B --> C["Vitest Suite (console/src/locales/environmentLocales.test.ts)"]
        C --> D["requiredPaths Validation"]
        D --> E["en.json / zh.json / ja.json / ru.json / pt-BR.json / vi.json / id.json"]
    end
    E --> F["Console Environments Settings UI"]

    classDef default fill:#f9f,stroke:#333,stroke-width:2px;
```
*Diagram 2: Environment Locale Validation Pipeline connecting backend specifications to frontend localization suites.*

*Sources: `console/src/locales/environmentLocales.test.ts:1-40` [()](console/src/locales/environmentLocales.test.ts:1-40), `src/qwenpaw/envs/registry.py:40-159` [()](src/qwenpaw/envs/registry.py:40-159)*

The test asserts the presence of required paths across all loaded locales:

```typescript
const requiredPaths = [
  "liveSettings",
  "customSettings",
  "readonlySettings",
  "readonlyReason.startup",
  "readonlyReason.initial_default",
  "variableDescriptions.QWENPAW_SHELL_MEMORY_LIMIT_MB",
  "variableDescriptions.QWENPAW_LLM_STREAM_FIRST_CONTENT_TIMEOUT",
  "variableDescriptions.QWENPAW_LLM_STREAM_IDLE_TIMEOUT",
];
```
*[console/src/locales/environmentLocales.test.ts:13-22]()*

---

## 5. Website & Documentation Localization

In addition to the Web Console interface, QwenPaw maintains localization structures for its public website and documentation portal under `website/src/i18n/locales/en.json` and `website/src/i18n/locales/zh.json`. These catalogs manage navigation, marketing copy, feature descriptions, and quickstart guides.

- **Website Locales**: Defined under `website/src/i18n/locales/en.json` [website/src/i18n/locales/en.json:1-28]() and `website/src/i18n/locales/zh.json` [website/src/i18n/locales/zh.json:1-28]().
- **Markdown Documentation**: Shipped under `docs/*.md` [pyproject.toml:109-109]() and packaged via setuptools package data rules.
- **Project Metadata**: Multi-lingual descriptions and repository endpoints are declared centrally in `pyproject.toml` under `[project]` and `[project.urls]` [pyproject.toml:1-70]().

*Sources: `website/src/i18n/locales/en.json:1-28` [()](website/src/i18n/locales/en.json:1-28), `website/src/i18n/locales/zh.json:1-28` [()](website/src/i18n/locales/zh.json:1-28)*

---

# Page: Backend Application & API

# Backend Application & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/auth.ts](console/src/api/modules/auth.ts)
- [console/src/pages/Login/index.tsx](console/src/pages/Login/index.tsx)
- [console/src/plugins/usePluginLoader.ts](console/src/plugins/usePluginLoader.ts)
- [src/qwenpaw/app/_app.py](src/qwenpaw/app/_app.py)
- [src/qwenpaw/app/auth.py](src/qwenpaw/app/auth.py)
- [src/qwenpaw/app/rate_limiter.py](src/qwenpaw/app/rate_limiter.py)
- [src/qwenpaw/app/routers/__init__.py](src/qwenpaw/app/routers/__init__.py)
- [src/qwenpaw/app/routers/agent_scoped.py](src/qwenpaw/app/routers/agent_scoped.py)
- [src/qwenpaw/app/routers/agent_status.py](src/qwenpaw/app/routers/agent_status.py)
- [src/qwenpaw/app/routers/auth.py](src/qwenpaw/app/routers/auth.py)
- [src/qwenpaw/app/routers/frontend_plugin.py](src/qwenpaw/app/routers/frontend_plugin.py)
- [tests/unit/app/routers/test_provider_oauth_router.py](tests/unit/app/routers/test_provider_oauth_router.py)

</details>



The QwenPaw backend is a high-performance asynchronous application built on **FastAPI**, serving as the orchestration layer connecting the React-based Web Console frontend, the AgentScope-based agent runtime, and various external messaging platforms (channels). It manages multiple isolated agent workspaces, orchestrates task scheduling (such as Cron jobs and Heartbeat), and exposes a secure, authenticated API surface for frontend, CLI clients, and plugins.

For detailed guides on specific backend subsystems, refer to the following child sections:
- [FastAPI Application & Router Architecture](#7.1)
- [CLI Reference](#7.2)
- [Runner, Sessions & Cron Jobs](#7.3)
- [QwenPaw Hub (Multi-user Deployment)](#7.4)
- [Portability & Import](#7.5)

---

## System Architecture & FastAPI Bootstrap

At its core, the backend is centered on a FastAPI application (`app`) initialized in `src/qwenpaw/app/_app.py` [src/qwenpaw/app/_app.py:15-68](). This application integrates specialized managers and services, including provider and local model managers, and exposes a comprehensive API composed of sub-routers handling distinct concerns like agents, skills, providers, crons, authentication, files, configuration, and messaging [src/qwenpaw/app/_app.py:15-68](), [src/qwenpaw/app/routers/__init__.py:40-75]().

The application lifecycle is controlled via FastAPI's lifespan event handlers which perform essential runtime migrations, telemetry, plugin initialization, and housekeeping tasks such as browser worker idle reclamation [src/qwenpaw/app/_app.py:11-121](). Middleware components manage authentication, request context (notably agent isolation), runtime boundary enforcement, and CORS [src/qwenpaw/app/_app.py:15-52]().

### Backend Concept to Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["Client HTTP Request / Chat Interaction"]
        ConfigChange["Global Configuration Update"]
    end

    subgraph "Code Entity Space"
        App["FastAPI app instance (src/qwenpaw/app/_app.py)"]
        ProviderMgr["ProviderManager (src/qwenpaw/providers/provider_manager.py)"]
        LocalModelMgr["LocalModelManager (src/qwenpaw/local_models/manager.py)"]
        ApiRouter["api_router (src/qwenpaw/app/routers/__init__.py)"]
        AgentScopeRouter["AgentScopedRouter (src/qwenpaw/app/routers/agent_scoped.py)"]
        AuthMiddleware["AuthMiddleware (src/qwenpaw/app/auth.py)"]
        RuntimeBoundaryMW["RuntimeBoundaryMiddleware (src/qwenpaw/app/auth.py)"]
        AgentContextMW["AgentContextMiddleware (src/qwenpaw/app/routers/agent_scoped.py)"]
        ResponseCompressionMW["ResponseCompressionMiddleware (src/qwenpaw/app/response_compression.py)"]
    end

    UserQuery --> App
    ConfigChange --> App
    App --> AuthMiddleware
    AuthMiddleware --> RuntimeBoundaryMW
    RuntimeBoundaryMW --> ResponseCompressionMW
    ResponseCompressionMW --> ApiRouter
    ApiRouter --> AgentScopeRouter
    AgentScopeRouter --> AgentContextMW
    App --> ProviderMgr
    App --> LocalModelMgr
```

Sources:  
[src/qwenpaw/app/_app.py:15-121](), [src/qwenpaw/app/routers/__init__.py:40-75](), [src/qwenpaw/app/routers/agent_scoped.py:16-64](), [src/qwenpaw/app/_app.py:15-52]()

---

## Router Composition & Agent Scoping

The FastAPI application mounts numerous sub-routers through `src/qwenpaw/app/routers/__init__.py` [src/qwenpaw/app/routers/__init__.py:43-80](), separating global administrative endpoints from agent-scoped operations. 

Agent isolation is achieved using `AgentContextMiddleware` defined in `src/qwenpaw/app/routers/agent_scoped.py` [src/qwenpaw/app/routers/agent_scoped.py:16-64](), which inspects request paths (`/api/agents/{agentId}/...`) and headers (`X-Agent-Id`) to dynamically inject the target agent context into `request.state` and thread-local state [src/qwenpaw/app/routers/agent_scoped.py:31-48](). The `create_agent_scoped_router` function mounts sub-routers like chats, workspace config, crons, and skills under the agent prefix [src/qwenpaw/app/routers/agent_scoped.py:67-112]().

For details on router bootstrap, sub-routers, rate limiting, and migrations, see [FastAPI Application & Router Architecture](#7.1).

Sources:  
[src/qwenpaw/app/routers/__init__.py:40-80](), [src/qwenpaw/app/routers/agent_scoped.py:16-112]()

---

## Authentication, Rate Limiting & Security

QwenPaw includes an optional authentication subsystem configured in `src/qwenpaw/app/auth.py` [src/qwenpaw/app/auth.py:4-16](). It is disabled by default and enabled when `QWENPAW_AUTH_ENABLED` is set [src/qwenpaw/app/auth.py:4-8](). The system uses a single-user model where credentials are registered via API and stored as salted SHA-256 hashed records in `auth.json` [src/qwenpaw/app/auth.py:11-16](), [src/qwenpaw/app/auth.py:124-138]().

Key elements include:
- **Bearer token generation and verification** using HMAC-SHA256 signatures with support for permanent tokens or custom expiry [src/qwenpaw/app/auth.py:157-213]().
- **AuthMiddleware** for protecting restricted endpoints while permitting public paths and static assets [src/qwenpaw/app/auth.py:75-99]().
- **LoginRateLimiter** in `src/qwenpaw/app/rate_limiter.py` [src/qwenpaw/app/rate_limiter.py:8-154]() for tracking failed login attempts across IP and username dimensions, preventing brute-force attacks via temporary account and IP locks [src/qwenpaw/app/rate_limiter.py:14-38]().

### Authentication & Request Flow Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLogin["User Submitting Credentials / API Request"]
    end

    subgraph "Code Entity Space"
        AuthRouter["auth_router (src/qwenpaw/app/routers/auth.py)"]
        RateLimiter["LoginRateLimiter (src/qwenpaw/app/rate_limiter.py)"]
        AuthModule["Auth Module (src/qwenpaw/app/auth.py)"]
        TokenStore["auth.json in SECRET_DIR"]
    end

    UserLogin --> AuthRouter
    AuthRouter --> RateLimiter
    RateLimiter -->|Passes Checks| AuthModule
    AuthModule --> TokenStore
```

Sources:  
[src/qwenpaw/app/auth.py:4-99](), [src/qwenpaw/app/auth.py:124-213](), [src/qwenpaw/app/rate_limiter.py:8-154](), [src/qwenpaw/app/routers/auth.py:51-104]()

---

## Runner, Sessions, Cron Jobs, Hub & Portability

Beyond the core FastAPI application and authentication layers, the backend coordinates several advanced asynchronous runtimes:

- **Runners & Sessions**: Manages agent execution turns, envelope plumbing, session lifecycles, and TaskTracker integrations [src/qwenpaw/app/workspace/workspace.py:141-193](). For details, see [Runner, Sessions & Cron Jobs](#7.3).
- **CLI Reference**: Administrative management via `qwenpaw` CLI commands. For details, see [CLI Reference](#7.2).
- **QwenPaw Hub**: Multi-tenant deployment, authorization, and process isolation. For details, see [QwenPaw Hub (Multi-user Deployment)](#7.4).
- **Portability & Import**: Importing agents, conversations, and skills from external frameworks. For details, see [Portability & Import](#7.5).

Sources:  
[src/qwenpaw/app/workspace/workspace.py:141-193](), [src/qwenpaw/cli/]()

---

# Page: FastAPI Application & Router Architecture

# FastAPI Application & Router Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/authHeaders.ts](console/src/api/authHeaders.ts)
- [console/src/api/modules/auth.ts](console/src/api/modules/auth.ts)
- [console/src/api/modules/workspace.test.ts](console/src/api/modules/workspace.test.ts)
- [console/src/api/modules/workspace.ts](console/src/api/modules/workspace.ts)
- [console/src/pages/Login/index.tsx](console/src/pages/Login/index.tsx)
- [console/src/plugins/usePluginLoader.ts](console/src/plugins/usePluginLoader.ts)
- [console/src/stores/agentStore.ts](console/src/stores/agentStore.ts)
- [src/qwenpaw/agents/tools/_html_to_markdown.py](src/qwenpaw/agents/tools/_html_to_markdown.py)
- [src/qwenpaw/agents/tools/agent_management.py](src/qwenpaw/agents/tools/agent_management.py)
- [src/qwenpaw/app/_app.py](src/qwenpaw/app/_app.py)
- [src/qwenpaw/app/agent_context.py](src/qwenpaw/app/agent_context.py)
- [src/qwenpaw/app/auth.py](src/qwenpaw/app/auth.py)
- [src/qwenpaw/app/rate_limiter.py](src/qwenpaw/app/rate_limiter.py)
- [src/qwenpaw/app/routers/__init__.py](src/qwenpaw/app/routers/__init__.py)
- [src/qwenpaw/app/routers/agent_scoped.py](src/qwenpaw/app/routers/agent_scoped.py)
- [src/qwenpaw/app/routers/agent_status.py](src/qwenpaw/app/routers/agent_status.py)
- [src/qwenpaw/app/routers/auth.py](src/qwenpaw/app/routers/auth.py)
- [src/qwenpaw/app/routers/console.py](src/qwenpaw/app/routers/console.py)
- [src/qwenpaw/app/routers/frontend_plugin.py](src/qwenpaw/app/routers/frontend_plugin.py)
- [src/qwenpaw/app/routers/workspace.py](src/qwenpaw/app/routers/workspace.py)
- [src/qwenpaw/cli/agents_cmd.py](src/qwenpaw/cli/agents_cmd.py)
- [src/qwenpaw/hooks/error/error_hook.py](src/qwenpaw/hooks/error/error_hook.py)
- [src/qwenpaw/hooks/request_setup/contextvars_hook.py](src/qwenpaw/hooks/request_setup/contextvars_hook.py)
- [src/qwenpaw/runtime/envelope.py](src/qwenpaw/runtime/envelope.py)
- [src/qwenpaw/runtime/runtime.py](src/qwenpaw/runtime/runtime.py)
- [src/qwenpaw/schemas.py](src/qwenpaw/schemas.py)
- [src/qwenpaw/tauri/sidecar_logging.py](src/qwenpaw/tauri/sidecar_logging.py)
- [src/qwenpaw/tool_calls/__init__.py](src/qwenpaw/tool_calls/__init__.py)
- [src/qwenpaw/tool_calls/_context.py](src/qwenpaw/tool_calls/_context.py)
- [src/qwenpaw/tool_calls/_coordinator.py](src/qwenpaw/tool_calls/_coordinator.py)
- [src/qwenpaw/tool_calls/_entry.py](src/qwenpaw/tool_calls/_entry.py)
- [src/qwenpaw/tool_calls/_hint.py](src/qwenpaw/tool_calls/_hint.py)
- [src/qwenpaw/tool_calls/_middleware.py](src/qwenpaw/tool_calls/_middleware.py)
- [src/qwenpaw/utils/logging.py](src/qwenpaw/utils/logging.py)
- [tests/integration/test_agent_scoped_misc.py](tests/integration/test_agent_scoped_misc.py)
- [tests/integration/test_agent_scoped_routing.py](tests/integration/test_agent_scoped_routing.py)
- [tests/integration/test_contract_batch_workspace.py](tests/integration/test_contract_batch_workspace.py)
- [tests/integration/test_multi_agent_lifecycle.py](tests/integration/test_multi_agent_lifecycle.py)
- [tests/integration/test_skills_agent_scoped.py](tests/integration/test_skills_agent_scoped.py)
- [tests/integration/test_skills_pool.py](tests/integration/test_skills_pool.py)
- [tests/integration/test_workspace_files.py](tests/integration/test_workspace_files.py)
- [tests/integration/test_workspace_router_files.py](tests/integration/test_workspace_router_files.py)
- [tests/unit/agents/test_tool_result_pruning_middleware.py](tests/unit/agents/test_tool_result_pruning_middleware.py)
- [tests/unit/agents/tools/test_agent_management.py](tests/unit/agents/tools/test_agent_management.py)
- [tests/unit/agents/tools/test_html_to_markdown.py](tests/unit/agents/tools/test_html_to_markdown.py)
- [tests/unit/app/approvals/test_service.py](tests/unit/app/approvals/test_service.py)
- [tests/unit/app/routers/test_console_chat_stop.py](tests/unit/app/routers/test_console_chat_stop.py)
- [tests/unit/app/routers/test_provider_oauth_router.py](tests/unit/app/routers/test_provider_oauth_router.py)
- [tests/unit/app/routers/test_tools_router.py](tests/unit/app/routers/test_tools_router.py)
- [tests/unit/app/routers/test_workspace_router.py](tests/unit/app/routers/test_workspace_router.py)
- [tests/unit/app/routers/test_workspace_router_agent_surface.py](tests/unit/app/routers/test_workspace_router_agent_surface.py)
- [tests/unit/app/routers/test_workspace_router_file_ops.py](tests/unit/app/routers/test_workspace_router_file_ops.py)
- [tests/unit/app/routers/test_workspace_router_fs_helpers.py](tests/unit/app/routers/test_workspace_router_fs_helpers.py)
- [tests/unit/cli/test_cli_agents.py](tests/unit/cli/test_cli_agents.py)
- [tests/unit/hooks/test_error_hook_cancel_cleanup.py](tests/unit/hooks/test_error_hook_cancel_cleanup.py)
- [tests/unit/runtime/test_envelope_heartbeat.py](tests/unit/runtime/test_envelope_heartbeat.py)
- [tests/unit/runtime/test_envelope_metadata.py](tests/unit/runtime/test_envelope_metadata.py)
- [tests/unit/tauri/test_sidecar_logging.py](tests/unit/tauri/test_sidecar_logging.py)
- [tests/unit/tool_calls/test_coordinator_completion.py](tests/unit/tool_calls/test_coordinator_completion.py)
- [tests/unit/utils/test_logging.py](tests/unit/utils/test_logging.py)

</details>



The QwenPaw backend server is implemented with **FastAPI**, delivering asynchronous, high-performance REST API serving. It orchestrates interactions between the frontend console, multi-agent runtime, skill/agent management, and local resources. This page provides an in-depth technical walk-through of the FastAPI app bootstrap sequence in `src/qwenpaw/app/_app.py`, the modular router assembly in `src/qwenpaw/app/routers/__init__.py`, agent-scoped routing wrappers, core middleware including authentication and rate limiting, response compression, and the integrated legacy migration system.

---

## 1. Application Bootstrap & Lifespan in `_app.py`

### 1.1 Environment Initialization & MIME Type Augmentation

At the module import stage, persisted environment variables are loaded into `os.environ` to populate runtime config early via `load_envs_into_environ()` [src/qwenpaw/app/_app.py:89-91]().

The system registers additional MIME types beyond OS defaults for static asset compatibility in browsers, specifically `.js`, `.mjs`, `.css`, `.wasm`, and `.svg` extensions [src/qwenpaw/app/_app.py:82-88]().

Graceful shutdown event handlers are installed via `install_shutdown_handlers()` to handle platform-specific termination signals [src/qwenpaw/app/_app.py:78]().

Sources:
- [src/qwenpaw/app/_app.py:78]()
- [src/qwenpaw/app/_app.py:82-88]()
- [src/qwenpaw/app/_app.py:89-91]()

### 1.2 Legacy Workspace and Skill Migration & Scroll History Sync

Before the FastAPI server fully launches, several migration steps ensure backward compatibility and data normalization:

- Legacy single-agent workspace folders are migrated into multi-agent structures via `migrate_legacy_workspace_to_default_agent()` [src/qwenpaw/app/_app.py:57]().
- Default and QA agents are verified via `ensure_default_agent_exists()` and `ensure_qa_agent_exists()` [src/qwenpaw/app/_app.py:54-55]().
- Legacy workspace skills are imported into the global skill pool via `migrate_legacy_skills_to_skill_pool()` [src/qwenpaw/app/_app.py:56]().

Sources:
- [src/qwenpaw/app/_app.py:54-57]()

### 1.3 Lifespan Context Manager: Startup & Shutdown Coordination

The FastAPI application utilizes an async lifespan context manager for startup and shutdown procedures [src/qwenpaw/app/_app.py:11-12]():

- **Startup phase** initializes global providers (`ProviderManager`), local model inference manager (`LocalModelManager`) [src/qwenpaw/app/_app.py:34-35](), cleans up backup artifacts via `cleanup_startup_restore_artifacts()` [src/qwenpaw/app/_app.py:22](), and starts browser housekeeping via `_start_browser_runtime()` [src/qwenpaw/app/_app.py:150-156]() with `_browser_idle_watchdog()` [src/qwenpaw/app/_app.py:137-148]().
- **Shutdown phase** tears down plugins via `_shutdown_plugins()` [src/qwenpaw/app/_app.py:94-135]() and stops workspaces via `_stop_workspaces_after_dependents()` [src/qwenpaw/app/_app.py:158-180](), governed by `_WORKSPACE_SHUTDOWN_DEADLINE_SECONDS` [src/qwenpaw/app/_app.py:73]().

Sources:
- [src/qwenpaw/app/_app.py:11-12]()
- [src/qwenpaw/app/_app.py:22]()
- [src/qwenpaw/app/_app.py:34-35]()
- [src/qwenpaw/app/_app.py:73]()
- [src/qwenpaw/app/_app.py:94-135]()
- [src/qwenpaw/app/_app.py:137-148]()
- [src/qwenpaw/app/_app.py:150-156]()
- [src/qwenpaw/app/_app.py:158-180]()

### 1.4 FastAPI Middleware and Static File Serving Configuration

The FastAPI app instance configures essential middleware:

- **CORS Middleware**: `CORSMiddleware` allows cross-origin requests governed by `CORS_ORIGINS` [src/qwenpaw/app/_app.py:16]().
- **Authentication & Security Middleware**: `AuthMiddleware`, `RuntimeBoundaryMiddleware`, and `TrustedProxySchemeMiddleware` manage security boundaries [src/qwenpaw/app/_app.py:44-50]().
- **Response Compression**: `ResponseCompressionMiddleware` compresses HTTP responses when eligible [src/qwenpaw/app/_app.py:52]().
- **Agent Context Middleware**: `AgentContextMiddleware` binds agent scope to incoming requests [src/qwenpaw/app/_app.py:63]().

Sources:
- [src/qwenpaw/app/_app.py:16]()
- [src/qwenpaw/app/_app.py:44-50]()
- [src/qwenpaw/app/_app.py:52]()
- [src/qwenpaw/app/_app.py:63]()

---

## 2. Comprehensive API Router Composition

Endpoints are organized into modular sub-routers assembled in `src/qwenpaw/app/routers/__init__.py` [src/qwenpaw/app/routers/__init__.py:43-81]().

### 2.1 Core Router Modules

| Router Variable / Module | Description & Role |
|---|---|
| `api_router` | Root composition router [src/qwenpaw/app/_app.py:61]() |
| `agents_router` | Multi-agent management endpoints (`/agents`) [src/qwenpaw/app/routers/__init__.py:6]() |
| `config_router` | Configuration persistence and management (`/config`) [src/qwenpaw/app/routers/__init__.py:7]() |
| `runner_router` | Session execution and chat runner (`/runner` or chats API) [src/qwenpaw/app/routers/__init__.py:20]() |
| `skills_router` | Skill pool and agent skill lifecycle (`/skills`) [src/qwenpaw/app/routers/__init__.py:12]() |
| `workspace_router` | Workspace files and markdown management (`/workspace`) [src/qwenpaw/app/routers/__init__.py:14]() |
| `auth_router` | Authentication, login, and registration (`/auth`) [src/qwenpaw/app/routers/__init__.py:26]() |
| `plugins_router` | Backend plugin management (`/plugins`) [src/qwenpaw/app/routers/__init__.py:30]() |
| `checkpoints_router` | Conversation git checkpoints and restore (`/checkpoints`) [src/qwenpaw/app/routers/__init__.py:40]() |

### 2.2 Agent-Scoped Router Generation

The helper `create_agent_scoped_router()` mounts routers under `/agents/{agentId}/`, automatically resolving agent context for downstream handlers [src/qwenpaw/app/routers/__init__.py:83-91]().

Sources:
- [src/qwenpaw/app/_app.py:59-69]()
- [src/qwenpaw/app/routers/__init__.py:43-91]()

---

## 3. Authentication & Security Middleware

Authentication is implemented in `src/qwenpaw/app/auth.py`.

### 3.1 Password Hashing & Token Validation

- Passwords are hashed with a cryptographic salt using SHA-256 via `_hash_password()` [src/qwenpaw/app/auth.py:124-132]().
- Passwords are verified via constant-time comparisons using `hmac.compare_digest()` [src/qwenpaw/app/auth.py:135-138]().
- Tokens are signed and verified via `create_token()` and `verify_token()` with revocation checks [src/qwenpaw/app/auth.py:157-212]().
- Runtime-specific internal tokens are validated via `runtime_token_matches()` [src/qwenpaw/app/auth.py:56-63]().

### 3.2 Public Paths & Prefixes

Public endpoints like `/api/auth/login`, `/api/auth/status`, `/api/auth/register`, and static asset prefixes like `/assets/` bypass authentication [src/qwenpaw/app/auth.py:75-99]().

Sources:
- [src/qwenpaw/app/auth.py:56-63]()
- [src/qwenpaw/app/auth.py:75-99]()
- [src/qwenpaw/app/auth.py:124-132]()
- [src/qwenpaw/app/auth.py:135-138]()
- [src/qwenpaw/app/auth.py:157-212]()

---

## 4. Rate Limiting & Response Compression

- Rate limiting protects endpoints against request flooding [src/qwenpaw/app/rate_limiter.py]().
- Response compression is handled via `ResponseCompressionMiddleware` [src/qwenpaw/app/_app.py:52]().

Sources:
- [src/qwenpaw/app/_app.py:52]()
- [src/qwenpaw/app/rate_limiter.py]()

---

## 5. Architectural Diagrams

### 5.1 From HTTP Request to Agent Runtime Execution

Title: "From HTTP Request to Agent Runtime Execution"
```mermaid
graph LR
    User["UserHTTPRequest"] --> FastAPIApp["_app.py:FastAPIInstance"]
    FastAPIApp --> AuthMiddleware["auth.py:AuthMiddleware"]
    AuthMiddleware --> AgentCtxMiddleware["agent_scoped.py:AgentContextMiddleware"]
    AgentCtxMiddleware --> AgentContext["ExtractAgentIDContext"]
    AgentContext --> AgentScopedRouter["routers/__init__.py:create_agent_scoped_router()"]
    AgentScopedRouter --> RunnerRouter["chats/api.py:runner_router"]
    RunnerRouter --> MultiAgentManager["MultiAgentManager"]
    MultiAgentManager --> AgentExecution["AgentRuntimeReplyLoop"]
```

*This diagram bridges natural language expectations to concrete code entities, illustrating the request flow from HTTP entry through authentication, context scoping, routing, and runner execution.*

Sources:
- [src/qwenpaw/app/_app.py:1-178]()
- [src/qwenpaw/app/auth.py:1-212]()

---

### 5.2 Router Composition & Sub-Routers

Title: "Router Composition & Sub-Routers"
```mermaid
graph TB
    API["RootAPIRouter"] --> AgentScopedRouter["create_agent_scoped_router()"]
    API --> ConfigRouter["config_router"]
    API --> AuthRouter["auth_router"]
    AgentScopedRouter --> AgentsRouter["agents_router"]
    AgentScopedRouter --> SkillsRouter["skills_router"]
    AgentScopedRouter --> WorkspaceRouter["workspace_router"]
```

*This diagram shows the composition of sub-routers under the root application router.*

Sources:
- [src/qwenpaw/app/routers/__init__.py:43-91]()

---

### 5.3 Auth Middleware Flow

Title: "Auth Middleware Flow"
```mermaid
graph LR
    IncomingRequest["IncomingHTTPRequest"] --> CheckPublicPath["auth.py:IsPublicPathOrPrefix"]
    CheckPublicPath -- Yes --> SkipAuth["SkipAuthCheck"]
    CheckPublicPath -- No --> AuthMiddleware["auth.py:AuthMiddleware"]
    AuthMiddleware -- Invalid --> AuthFailed["Reject401"]
    AuthMiddleware -- Valid --> AuthSuccess["ProceedToRouter"]
```

*This diagram illustrates authentication filtering for incoming HTTP requests.*

Sources:
- [src/qwenpaw/app/auth.py:75-99]()

---

# Summary

The backend FastAPI server bootstraps through `src/qwenpaw/app/_app.py`, managing environment setup, static MIME types, legacy workspace/skill migrations, and lifespan startup/shutdown hooks. It combines modular routers (`src/qwenpaw/app/routers/__init__.py`) with agent-scoped wrapping and custom authentication/security middleware.

---

# Sources

- [src/qwenpaw/app/_app.py:1-178]()
- [src/qwenpaw/app/auth.py:1-212]()
- [src/qwenpaw/app/routers/__init__.py:43-91]()
- [src/qwenpaw/app/rate_limiter.py]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/install.bat](scripts/install.bat)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [src/qwenpaw/cli/doctor_checks.py](src/qwenpaw/cli/doctor_checks.py)
- [src/qwenpaw/cli/doctor_cmd.py](src/qwenpaw/cli/doctor_cmd.py)
- [src/qwenpaw/cli/http.py](src/qwenpaw/cli/http.py)
- [src/qwenpaw/cli/plugin_commands.py](src/qwenpaw/cli/plugin_commands.py)
- [src/qwenpaw/cli/skills_cmd.py](src/qwenpaw/cli/skills_cmd.py)
- [src/qwenpaw/cli/update_cmd.py](src/qwenpaw/cli/update_cmd.py)
- [src/qwenpaw/hub/local_provisioner.py](src/qwenpaw/hub/local_provisioner.py)
- [src/qwenpaw/hub/process_isolation.py](src/qwenpaw/hub/process_isolation.py)
- [src/qwenpaw/utils/console_static.py](src/qwenpaw/utils/console_static.py)
- [src/qwenpaw/utils/runtime_api.py](src/qwenpaw/utils/runtime_api.py)
- [tests/unit/cli/test_cli_doctor_proxy.py](tests/unit/cli/test_cli_doctor_proxy.py)
- [tests/unit/cli/test_cli_update.py](tests/unit/cli/test_cli_update.py)
- [tests/unit/cli/test_doctor_health.py](tests/unit/cli/test_doctor_health.py)
- [tests/unit/hub/test_credentials.py](tests/unit/hub/test_credentials.py)
- [tests/unit/hub/test_process_isolation.py](tests/unit/hub/test_process_isolation.py)
- [tests/unit/plugins/test_plugin_api_extensions.py](tests/unit/plugins/test_plugin_api_extensions.py)
- [website/public/docs/cli.en.md](website/public/docs/cli.en.md)
- [website/public/docs/cli.zh.md](website/public/docs/cli.zh.md)
- [website/public/docs/console.en.md](website/public/docs/console.en.md)
- [website/public/docs/console.zh.md](website/public/docs/console.zh.md)
- [website/public/docs/faq.en.md](website/public/docs/faq.en.md)
- [website/public/docs/faq.zh.md](website/public/docs/faq.zh.md)
- [website/public/docs/quickstart.en.md](website/public/docs/quickstart.en.md)
- [website/public/docs/quickstart.zh.md](website/public/docs/quickstart.zh.md)
- [website/public/docs/skills.en.md](website/public/docs/skills.en.md)
- [website/public/docs/skills.zh.md](website/public/docs/skills.zh.md)
- [website/src/index.css](website/src/index.css)

</details>



The purpose of this page is to document the `qwenpaw` command-line interface (CLI), which serves as the primary administrative and operational entry point for QwenPaw. The CLI provides a complete command suite to initialize environments, run the backend FastAPI server, manage agents, configure LLM providers, schedule cron tasks, inspect system health, manage skills, and handle updates or uninstallation.

As a parent page, this document provides a high-level overview of all available `qwenpaw` CLI commands. For deep implementation details regarding the full-screen terminal chat client—such as its launch flow, Agent Control Protocol (ACP) transport, event normalization, markdown/CJK rendering, and permission overlays—see the child page [Terminal UI (TUI)](#7.2.1).

---

## CLI Architecture Overview

The CLI is implemented using the `click` package and structured around a custom `LazyGroup` class defined in `[src/qwenpaw/cli/main.py:60-118]`. This design defers loading subcommand modules until a specific command is invoked, keeping CLI startup latency minimal.

Network communication from CLI commands to the backend relies on HTTP helpers implemented in `[src/qwenpaw/cli/http.py:1-30]`. Furthermore, the CLI bridges natural language usage to code entities through components like the Agent Control Protocol (ACP) server defined in `[src/qwenpaw/agents/acp/meta.py:1-10]`, enabling external runners and internal processes to interact via structured JSON-RPC messages (`[src/qwenpaw/cli/tui/events.py:1-36]`).

Diagram: Natural Language to ACP Server Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserInput["UserInput"]
        AgentResponse["AgentResponse"]
    end

    subgraph "Code_Entity_Space"
        ACPServer["ACPServer"]
        EnvelopeTracker["EnvelopeTracker"]
        MessageSchemas["ACPMessage"]
    end

    UserInput --> ACPServer
    ACPServer --> EnvelopeTracker
    EnvelopeTracker --> MessageSchemas
    EnvelopeTracker --> ACPServer
    ACPServer --> AgentResponse
```

Sources:
- `[src/qwenpaw/cli/main.py:60-118]()`
- `[src/qwenpaw/cli/http.py:1-30]()`
- `[src/qwenpaw/agents/acp/meta.py:1-10]()`
- `[src/qwenpaw/cli/tui/events.py:1-36]()`

---

## Core Lifecycle Commands

### `qwenpaw init`

Initializes QwenPaw within a working directory (`~/.qwenpaw` by default). It guides the user through setting up a default workspace, choosing an LLM provider, providing API credentials, and initializing `HEARTBEAT.md`.
- `--defaults`: Runs non-interactively using default configurations.
- `--force`: Overwrites existing configuration files.

Sources:
- `[tests/unit/cli/test_local_runtime_init.py:10-65]()`

### `qwenpaw app`

Starts the FastAPI backend server hosting all runtime services, web console APIs, and channel adapters (`[src/qwenpaw/cli/app_cmd.py:82-129]`):
- `--host`: Bind address (default `127.0.0.1`, `[src/qwenpaw/cli/app_cmd.py:84-88]`).
- `--port`: Bind port (default `8088`, `[src/qwenpaw/cli/app_cmd.py:90-95]`).
- `--reload`: Enables auto-reload for development (`[src/qwenpaw/cli/app_cmd.py:96-96]`).
- `--log-level`: Sets logging verbosity (`[src/qwenpaw/cli/app_cmd.py:98-106]`).
- `--workers`: Deprecated; QwenPaw enforces a single worker process for state stability (`[src/qwenpaw/cli/app_cmd.py:115-121]`).

The server process configures access log filtering (`[src/qwenpaw/cli/app_cmd.py:74-78]`) and emits security warnings if bound to non-loopback interfaces without authentication (`[src/qwenpaw/cli/app_cmd.py:31-51]`).

Sources:
- `[src/qwenpaw/cli/app_cmd.py:31-184]()`

### `qwenpaw tui`

Launches the terminal chat UI. For detailed technical information on its launch sequence, transport protocols, and event dispatching, see [Terminal UI (TUI)](#7.2.1).

Sources:
- `[tests/unit/cli/tui/test_launch.py:1-233]()`
- `[tests/unit/cli/tui/test_app.py:1-218]()`

### `qwenpaw daemon`

Inspects and manages the background runtime status via subcommands (`status`, `restart`, `reload-config`, `version`, `logs`), supporting multi-agent selection via `--agent-id` (`[src/qwenpaw/cli/main.py:149-149]`).

Sources:
- `[src/qwenpaw/cli/main.py:149-149]()`

---

## Diagnostics and Repair: `doctor`

The `qwenpaw doctor` command executes read-only diagnostic checks across configuration files, workspace directory integrity, channel connectivity, MCP registrations, console static assets, and LLM provider reachability (`[src/qwenpaw/cli/doctor_cmd.py:1-118]`, `[src/qwenpaw/cli/doctor_checks.py:32-58]`).

When issues are detected, `qwenpaw doctor fix` applies conservative repairs under the working directory. It creates automated backups under `doctor-fix-backups/` and supports `--dry-run` to preview file changes safely.

Diagram: Doctor Diagnostic Logic Flow
```mermaid
graph TD
    subgraph CLI_Command ["CLI_Commands"]
        doctor["qwenpaw doctor"]
        fix["qwenpaw doctor fix"]
    end

    subgraph Doctor_Run_Context ["DoctorRunContext Controller"]
        DRC["DoctorRunContext"]
    end

    subgraph Diagnostics ["Diagnostics and Checks"]
        check_profiles["check_agent_workspace_writable"]
        check_log_writable["check_app_log_writable"]
        check_env["environment_summary_lines"]
        check_browser["check_browser_readiness"]
    end

    subgraph System_Resources ["System Entities"]
        config_json["config.json"]
        log_file["qwenpaw.log"]
        workspace_dirs["Agent Workspaces"]
        playwright["Playwright Browser Components"]
    end

    doctor --> DRC
    fix --> DRC

    DRC --> check_profiles
    DRC --> check_log_writable
    DRC --> check_env
    DRC --> check_browser

    check_profiles --> workspace_dirs
    check_log_writable --> log_file
    check_env --> config_json
    check_browser --> playwright
```

Sources:
- `[src/qwenpaw/cli/doctor_cmd.py:1-118]()`
- `[src/qwenpaw/cli/doctor_checks.py:32-58]()`
- `[src/qwenpaw/cli/doctor_checks.py:86-120]()`

---

## Management Commands Overview

- **`qwenpaw agents`**: Manages multi-agent workspaces, configurations, and profiles (`[src/qwenpaw/cli/main.py:176-177]`).
- **`qwenpaw channels`**: Configures messaging channels such as DingTalk, Feishu, Discord, and Telegram (`[src/qwenpaw/cli/main.py:143-148]`).
- **`qwenpaw models`**: Manages LLM provider credentials, model catalog settings, and `llama.cpp` local model downloads (`[src/qwenpaw/cli/providers_cmd.py:1-50]`).
- **`qwenpaw cron`**: Schedules and administers APScheduler-backed background jobs (`[src/qwenpaw/cli/main.py:153-153]`).
- **`qwenpaw skills`**: Handles skill registration, Hub imports, ZIP/URL uploads, and workspace broadcasting (`[src/qwenpaw/cli/skills_cmd.py:1-60]`).
- **`qwenpaw env`**: Manages secure environment variables and tool secrets (`[src/qwenpaw/cli/main.py:154-154]`).
- **`qwenpaw update`**: Upgrades QwenPaw packages (`[src/qwenpaw/cli/update_cmd.py:1-217]`).
- **`qwenpaw uninstall`**: Cleans up deployment assets and configurations (`[src/qwenpaw/cli/main.py:164-167]`).
- **`qwenpaw shutdown`**: Gracefully terminates background worker processes (`[src/qwenpaw/cli/shutdown_cmd.py:1-10]`).

Sources:
- `[src/qwenpaw/cli/main.py:143-177]()`
- `[src/qwenpaw/cli/providers_cmd.py:1-50]()`
- `[src/qwenpaw/cli/skills_cmd.py:1-60]()`
- `[src/qwenpaw/cli/update_cmd.py:1-217]()`
- `[src/qwenpaw/cli/shutdown_cmd.py:1-10]()`

---

## CLI Command Summary Table

| Command | Description | Source / Documentation |
|---|---|---|
| `init` | Interactive or default initialization | `[tests/unit/cli/test_local_runtime_init.py:10-65]()` |
| `app` | Start FastAPI backend server | `[src/qwenpaw/cli/app_cmd.py:82-129]()` |
| `tui` | Launch terminal chat UI | [Terminal UI (TUI)](#7.2.1) |
| `daemon` | Inspect/control daemon status | `[src/qwenpaw/cli/main.py:149-149]()` |
| `doctor` | Run system diagnostics and repairs | `[src/qwenpaw/cli/doctor_cmd.py:1-118]()` |
| `agents` | Manage multi-agent workspaces | `[src/qwenpaw/cli/main.py:176-177]()` |
| `channels` | Configure message platforms | `[src/qwenpaw/cli/main.py:143-148]()` |
| `models` | Manage LLM providers and models | `[src/qwenpaw/cli/providers_cmd.py:1-50]()` |
| `cron` | Manage scheduled tasks | `[src/qwenpaw/cli/main.py:153-153]()` |
| `skills` | Manage skills and skill pool | `[src/qwenpaw/cli/skills_cmd.py:1-60]()` |
| `env` | Manage environment secrets | `[src/qwenpaw/cli/main.py:154-154]()` |
| `update` | Upgrade installation package | `[src/qwenpaw/cli/update_cmd.py:1-217]()` |
| `uninstall` | Remove QwenPaw installation | `[src/qwenpaw/cli/main.py:164-167]()` |
| `shutdown` | Terminate running processes | `[src/qwenpaw/cli/shutdown_cmd.py:1-10]()` |

Sources:
- `[src/qwenpaw/cli/main.py:60-183]()`
- `[src/qwenpaw/cli/app_cmd.py:1-184]()`

---

## Mapping Natural Language Commands to Code Entities

The diagram below maps user CLI requests to their corresponding Python subcommand modules via `LazyGroup` (`[src/qwenpaw/cli/main.py:60-118]`).

Diagram: CLI Command Dispatch Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Commands"
        CLICommand["qwenpaw Root Command"]
    end

    subgraph "Code_Entity_Space"
        LazyGroup["LazyGroup"]
        AppCmd["app_cmd"]
        DoctorCmd["doctor_cmd"]
        SkillsCmd["skills_group"]
        UpdateCmd["update_cmd"]
        DaemonCmd["daemon_group"]
        AgentsCmd["agents_group"]
        ChannelsCmd["channels_group"]
        ModelsCmd["models_group"]
        CronCmd["cron_group"]
        EnvCmd["env_group"]
        UninstallCmd["uninstall_cmd"]
        ShutdownCmd["shutdown_cmd"]
    end

    CLICommand --> LazyGroup
    LazyGroup --> AppCmd
    LazyGroup --> DoctorCmd
    LazyGroup --> SkillsCmd
    LazyGroup --> UpdateCmd
    LazyGroup --> DaemonCmd
    LazyGroup --> AgentsCmd
    LazyGroup --> ChannelsCmd
    LazyGroup --> ModelsCmd
    LazyGroup --> CronCmd
    LazyGroup --> EnvCmd
    LazyGroup --> UninstallCmd
    LazyGroup --> ShutdownCmd
```

Sources:
- `[src/qwenpaw/cli/main.py:60-118]()`
- `[src/qwenpaw/cli/main.py:135-183]()`
- `[src/qwenpaw/cli/app_cmd.py:1-184]()`
- `[src/qwenpaw/cli/doctor_cmd.py:1-118]()`

---

# Page: Terminal UI (TUI)

# Terminal UI (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/agents/acp/meta.py](src/qwenpaw/agents/acp/meta.py)
- [src/qwenpaw/agents/acp/runtime_provider.py](src/qwenpaw/agents/acp/runtime_provider.py)
- [src/qwenpaw/agents/acp/server.py](src/qwenpaw/agents/acp/server.py)
- [src/qwenpaw/app/channels/renderer.py](src/qwenpaw/app/channels/renderer.py)
- [src/qwenpaw/cli/acp_cmd.py](src/qwenpaw/cli/acp_cmd.py)
- [src/qwenpaw/cli/main.py](src/qwenpaw/cli/main.py)
- [src/qwenpaw/cli/tui/app.py](src/qwenpaw/cli/tui/app.py)
- [src/qwenpaw/cli/tui/events.py](src/qwenpaw/cli/tui/events.py)
- [src/qwenpaw/cli/tui/launch.py](src/qwenpaw/cli/tui/launch.py)
- [src/qwenpaw/cli/tui/transport/acp.py](src/qwenpaw/cli/tui/transport/acp.py)
- [src/qwenpaw/cli/tui/widgets/messages.py](src/qwenpaw/cli/tui/widgets/messages.py)
- [src/qwenpaw/cli/tui/widgets/permission_overlay.py](src/qwenpaw/cli/tui/widgets/permission_overlay.py)
- [src/qwenpaw/hooks/session/session_hook.py](src/qwenpaw/hooks/session/session_hook.py)
- [src/qwenpaw/runtime/builtin_commands.py](src/qwenpaw/runtime/builtin_commands.py)
- [src/qwenpaw/utils/markdown_cjk.py](src/qwenpaw/utils/markdown_cjk.py)
- [tests/integration/_acp_fault_driver.py](tests/integration/_acp_fault_driver.py)
- [tests/integration/test_acp_fix_scope.py](tests/integration/test_acp_fix_scope.py)
- [tests/integration/test_acp_long_tool_liveness.py](tests/integration/test_acp_long_tool_liveness.py)
- [tests/unit/agents/acp/test_acp_exit_semantics.py](tests/unit/agents/acp/test_acp_exit_semantics.py)
- [tests/unit/agents/hooks/test_session_hook.py](tests/unit/agents/hooks/test_session_hook.py)
- [tests/unit/agents/test_acp_available_commands.py](tests/unit/agents/test_acp_available_commands.py)
- [tests/unit/agents/test_acp_runtime_provider.py](tests/unit/agents/test_acp_runtime_provider.py)
- [tests/unit/app/channels/__init__.py](tests/unit/app/channels/__init__.py)
- [tests/unit/app/channels/test_access_control.py](tests/unit/app/channels/test_access_control.py)
- [tests/unit/app/channels/test_command_registry.py](tests/unit/app/channels/test_command_registry.py)
- [tests/unit/app/channels/test_renderer.py](tests/unit/app/channels/test_renderer.py)
- [tests/unit/app/channels/test_schema.py](tests/unit/app/channels/test_schema.py)
- [tests/unit/app/channels/test_unified_queue_manager.py](tests/unit/app/channels/test_unified_queue_manager.py)
- [tests/unit/cli/test_cli_version.py](tests/unit/cli/test_cli_version.py)
- [tests/unit/cli/tui/_fake_acp_agent.py](tests/unit/cli/tui/_fake_acp_agent.py)
- [tests/unit/cli/tui/test_acp_transport.py](tests/unit/cli/tui/test_acp_transport.py)
- [tests/unit/cli/tui/test_app.py](tests/unit/cli/tui/test_app.py)
- [tests/unit/cli/tui/test_launch.py](tests/unit/cli/tui/test_launch.py)
- [tests/unit/modes/test_advisor_middleware.py](tests/unit/modes/test_advisor_middleware.py)
- [tests/unit/utils/test_markdown_cjk.py](tests/unit/utils/test_markdown_cjk.py)

</details>



The Terminal User Interface (TUI) provides a full-screen, interactive chat client for QwenPaw, delivering a rich user experience directly within the terminal. It tightly integrates with the backend via the Agent Control Protocol (ACP), enabling feature parity with the web console—including streaming chat, tool invocation, permission handling, session management, and specialized Markdown/CJK rendering.

This page fully documents:
- Launch flow for the TUI CLI command `[src/qwenpaw/cli/tui/launch.py:1-233]()`
- The ACP stdio transport managing subprocess communication `[src/qwenpaw/cli/tui/transport/acp.py:1-728]()`
- Event normalization converting ACP envelopes to typed UI events `[src/qwenpaw/cli/tui/events.py:1-227]()`
- Markdown & CJK rendering pipelines for proper formatting `[src/qwenpaw/utils/markdown_cjk.py:1-121]()`, `[src/qwenpaw/app/channels/renderer.py:1-216]()`
- The permission overlay widget for inline user approval on tool requests `[src/qwenpaw/cli/tui/widgets/permission_overlay.py]()`
- Parity maintenance via the ACP server agent providing session consistency with the web console `[src/qwenpaw/agents/acp/server.py:1-1921]()`

---

## Launch Flow

### Overview

The QwenPaw TUI is launched using the `qwenpaw` CLI with commands like:

```bash
qwenpaw
qwenpaw tui
qwenpaw tui --agent my-agent
qwenpaw tui --resume sess-123
qwenpaw tui /path/to/project
```

The primary CLI entrypoint for TUI is the `tui_cmd` command registered in the Click CLI lazy group hierarchy `[src/qwenpaw/cli/main.py:131-183]()`, which internally invokes `run_tui()` defined in `src/qwenpaw/cli/tui/launch.py` `[src/qwenpaw/cli/tui/launch.py:1-233]()`.

### Steps in `run_tui()`

1. **Apply Textual Compatibility**: Calls `apply_textual_compat()` to patch runtime quirks and enable smooth terminal rendering `[tests/unit/cli/tui/test_launch.py:200-230]()`.
2. **Build Transport**: Constructs an `AcpTransport` instance via `_build_transport()` responsible for spawning the `qwenpaw acp` subprocess, passing resolved working directories, and handling session resumption `[tests/unit/cli/tui/test_launch.py:30-78]()`.
3. **Run Textual Application**: Instantiates `PawApp` (`src/qwenpaw/cli/tui/app.py`), passing the transport, and launches the asynchronous UI event loop `[tests/unit/cli/tui/test_launch.py:168-199]()`.
4. **Print Resume Hint**: Upon exit, prints a command-line snippet informing users how to resume the session `[tests/unit/cli/tui/test_launch.py:168-199]()`.

### Launch Flow Diagram (Natural Language to Code Entity Space)

```mermaid
graph TD
    UserCmd["User runs `qwenpaw tui`"] -->|CLI invocation| TuiCmd["`tui_cmd` in src/qwenpaw/cli/main.py"]
    TuiCmd -->|calls| RunTui["`run_tui()` in src/qwenpaw/cli/tui/launch.py"]
    RunTui -->|builds transport| BuildTransport["`_build_transport()` -> `AcpTransport`"]
    BuildTransport -->|spawns subprocess| AcpProc["`qwenpaw acp` via src/qwenpaw/cli/acp_cmd.py"]
    RunTui -->|executes app| PawApp["`PawApp` in src/qwenpaw/cli/tui/app.py"]
    PawApp -->|on exit| PrintHint["Print resume command string"]
```
Sources: `[src/qwenpaw/cli/main.py:131-183]`, `[src/qwenpaw/cli/tui/launch.py:1-233]`, `[tests/unit/cli/tui/test_launch.py:30-230]`

---

## ACP Transport Layer

### Purpose

The TUI communicates with the backend `qwenpaw acp` agent process through the Agent Control Protocol (ACP) using stdio JSON-RPC. The ACP transport manages subprocess communication, session initialization, and message dispatch.

### `AcpTransport` and `_TuiClient` Implementation

Located in `src/qwenpaw/cli/tui/transport/acp.py`, `AcpTransport` encapsulates:
- **Process Management**: Spawns `qwenpaw acp` with proper command line arguments (`--agent`, `--local-diagnostics`) and routes stderr to `acp.log` to prevent pipe deadlocks `[src/qwenpaw/cli/tui/transport/acp.py:82-104]()`.
- **Subprocess Buffering**: Sets an increased stdio buffer limit of `_STDIO_BUFFER_LIMIT = 50 * 1024 * 1024` bytes (50 MB) to handle large tool outputs such as screenshots `[src/qwenpaw/cli/tui/transport/acp.py:64-68]()`.
- **`_TuiClient` Callbacks**: Implements ACP client handlers for `session_update`, `request_permission`, and related extensions, pushing normalized `TuiEvent` instances onto an internal `asyncio.Queue` `[src/qwenpaw/cli/tui/transport/acp.py:197-204]()`.

### ACP Transport Flow Diagram

```mermaid
graph TD
    UserInput["User input in TUI"] -->|`AcpTransport.send()`| TuiClient["`_TuiClient` in src/qwenpaw/cli/tui/transport/acp.py"]
    TuiClient -->|JSON-RPC stdio| ACPAgent["`QwenPawACPAgent` in src/qwenpaw/agents/acp/server.py"]
    ACPAgent -->|`stream_query` envelopes| EnvelopeTracker["`_EnvelopeTracker`"]
    EnvelopeTracker -->|Normalize updates| NormEvents["Normalized `TuiEvent` objects"]
    NormEvents -->|Asyncio queue| PawApp["`PawApp` consumer loop"]
```
Sources: `[src/qwenpaw/cli/tui/transport/acp.py:1-728]`, `[src/qwenpaw/agents/acp/server.py:1-1921]`

---

## Event Normalization

### Concept

The ACP server emits raw JSON-RPC messages and update envelopes during agent execution. The TUI normalizes these streams into strongly-typed `TuiEvent` dataclasses (`src/qwenpaw/cli/tui/events.py`).

### Key Event Classes

- `Connected`: Session established with ID, agent profile, and version data `[tests/unit/cli/tui/test_app.py:59-88]()`.
- `TextDelta`: Streamed chunks of text content for assistant replies `[tests/unit/cli/tui/test_app.py:105-106]()`.
- `ThoughtDelta`: Inner reasoning or thought blocks from the model `[tests/unit/cli/tui/test_acp_transport.py:83]()`.
- `ToolCall`: Status tracking and payloads for tool invocations `[tests/unit/cli/tui/test_app.py:108-115]()`.
- `PermissionRequest` / `PermissionExpired`: Approval prompts and timeouts `[tests/unit/cli/tui/test_app.py:92-103]()`.
- `TurnEnded`: Marks completion of an assistant turn `[tests/unit/cli/tui/test_app.py:116]()`.

`_EnvelopeTracker` in `src/qwenpaw/agents/acp/server.py` assists by disambiguating message IDs between reasoning thoughts and response texts `[src/qwenpaw/agents/acp/server.py:218-233]()`.

Sources: `[src/qwenpaw/cli/tui/events.py:1-227]`, `[src/qwenpaw/agents/acp/server.py:218-233]`, `[tests/unit/cli/tui/test_app.py:59-150]`

---

## Markdown & CJK Rendering

### Purpose

Terminal text renderers often misinterpret CJK punctuation placed immediately after markdown emphasis markers (`*`, `**`, `_`, `__`) due to strict flanking rules in standard Markdown parsers. QwenPaw handles this via specialized utilities to ensure renderable and clean documentation/chat transcripts.

### Key Components

- **CJK Emphasis Normalization**: `normalize_cjk_emphasis()` in `src/qwenpaw/utils/markdown_cjk.py` rewrites boundaries by moving trailing CJK punctuation outside the formatting delimiters `[src/qwenpaw/utils/markdown_cjk.py:98-108]()`. For example, converting `**粗体。**后文` into `**粗体**。后文` so that rich and textual markdown engines display emphasis properly `[tests/unit/utils/test_markdown_cjk.py:7-12]()`.
- **Pluggable Message Renderer**: `MessageRenderer` and `RenderStyle` in `src/qwenpaw/app/channels/renderer.py` map internal structured messages into parts compatible with terminal output styling (such as code blocks, emoji suppression options, and markdown capability flags) `[src/qwenpaw/app/channels/renderer.py:113-171]()`.

Sources: `[src/qwenpaw/utils/markdown_cjk.py:1-121]`, `[tests/unit/utils/test_markdown_cjk.py:1-121]`, `[src/qwenpaw/app/channels/renderer.py:1-216]`

---

## Permission Overlay Widget

### Purpose

To protect against unauthorized or dangerous tool executions, the TUI implements a `PermissionOverlay` widget that pauses input and prompts the user inline.

### Implementation Details

- **Event Listener**: Listens for `PermissionRequest` events emitted by the transport layer `[tests/unit/cli/tui/test_app.py:92-103]()`.
- **Parameter Inspection**: Displays tool call names, command inputs, and expiration deadlines parsed using metadata keys from `src/qwenpaw/agents/acp/meta.py` `[src/qwenpaw/cli/tui/transport/acp.py:134-154]()`.
- **Resolution**: User selections (e.g. allow once, deny) trigger `resolve_permission()`, sending an ACP response back to the background agent process `[tests/unit/cli/tui/test_app.py:142-145]()`.

Sources: `[src/qwenpaw/cli/tui/widgets/permission_overlay.py]()`, `[src/qwenpaw/cli/tui/transport/acp.py:134-186]`, `[src/qwenpaw/agents/acp/meta.py:1-10]`

---

## Parity with Web Console Sessions

### `QwenPawACPAgent` Backend

The TUI connects to `QwenPawACPAgent` (`src/qwenpaw/agents/acp/server.py`), ensuring complete parity with the web console. It shares:
- Full `Workspace` lifecycle management `[src/qwenpaw/agents/acp/server.py:7-10]()`
- MCP tool integration, memory stores, and sub-agent delegation `[src/qwenpaw/agents/acp/server.py:1-10]()`
- Dynamic slash-command discovery via `available_commands_update` notifications `[tests/unit/agents/test_acp_available_commands.py:173-195]()`

### UI Layout Components

The Textual application `PawApp` (`src/qwenpaw/cli/tui/app.py`) composes several visual elements:
- `TranscriptScroll`: Transcript view supporting lazy anchor scrolling `[src/qwenpaw/cli/tui/app.py:78-146]()`
- `PromptInput`: Interactive text area supporting recall, input history, and autocomplete
- `StatusBar`: Connection indicators, model names, and usage summary `[src/qwenpaw/cli/tui/app.py:69]()`
- `PermissionOverlay`: Intercepts flow for governance approvals `[src/qwenpaw/cli/tui/app.py:64]()`

### Parity Architecture Diagram (Natural Language to Code Entity Space)

```mermaid
graph TD
    SubConsole["Web Console User"] -->|HTTP / WebSocket| WebUI["Web Console Frontend"]
    WebUI -->|API Routes| QwenPawAgent["`QwenPawACPAgent` in src/qwenpaw/agents/acp/server.py"]

    SubTUI["Terminal User"] -->|Keystrokes| PawApp["`PawApp` in src/qwenpaw/cli/tui/app.py"]
    PawApp -->|Stdio JSON-RPC| AcpTransport["`AcpTransport` in src/qwenpaw/cli/tui/transport/acp.py"]
    AcpTransport -->|Spawns| QwenPawAgent

    subgraph SharedBackendCapabilities
        MCP["MCP Tools & Drivers"]
        Mem["Memory Management"]
        CmdReg["Slash Command Registry"]
        Perm["Permission Governance"]
    end

    QwenPawAgent --> MCP
    QwenPawAgent --> Mem
    QwenPawAgent --> CmdReg
    QwenPawAgent --> Perm
```
Sources: `[src/qwenpaw/agents/acp/server.py:1-20]`, `[src/qwenpaw/cli/tui/app.py:60-146]`, `[src/qwenpaw/cli/tui/transport/acp.py:1-60]`, `[tests/unit/agents/test_acp_available_commands.py:173-195]`

---

# References

| File/Module | Description |
| :--- | :--- |
| `src/qwenpaw/cli/tui/launch.py` | TUI launch command, workspace/agent resolution |
| `src/qwenpaw/cli/tui/transport/acp.py` | ACP protocol-based stdio subprocess transport |
| `src/qwenpaw/agents/acp/server.py` | ACP server agent implementation and envelope tracking |
| `src/qwenpaw/cli/tui/events.py` | Normalized TUI event dataclasses |
| `src/qwenpaw/utils/markdown_cjk.py` | CJK-friendly markdown emphasis normalization |
| `src/qwenpaw/app/channels/renderer.py` | Pluggable message rendering and style configuration |
| `src/qwenpaw/cli/tui/widgets/permission_overlay.py` | Permission dialog UI widget |
| `src/qwenpaw/cli/tui/app.py` | Main TUI application UI with Textual widgets |
| `tests/unit/agents/test_acp_available_commands.py` | Tests for slash-command advertising over ACP |

Sources:
`[src/qwenpaw/cli/tui/launch.py:1-233]()`,
`[src/qwenpaw/cli/tui/transport/acp.py:1-728]()`,
`[src/qwenpaw/agents/acp/server.py:1-1921]()`,
`[src/qwenpaw/cli/tui/events.py:1-227]()`,
`[src/qwenpaw/utils/markdown_cjk.py:1-121]()`,
`[src/qwenpaw/app/channels/renderer.py:1-216]()`,
`[src/qwenpaw/cli/tui/app.py:1-1460]()`,
`[tests/unit/agents/test_acp_available_commands.py:1-217]()`

---

# Page: Runner, Sessions & Cron Jobs

# Runner, Sessions & Cron Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/components/PageHeader/index.module.less](console/src/components/PageHeader/index.module.less)
- [console/src/features/session-settings/sessionModel.ts](console/src/features/session-settings/sessionModel.ts)
- [console/src/features/thinking/types.ts](console/src/features/thinking/types.ts)
- [console/src/os/SettingsApp.tsx](console/src/os/SettingsApp.tsx)
- [console/src/os/osRouteMap.ts](console/src/os/osRouteMap.ts)
- [console/src/os/osRouteStore.test.ts](console/src/os/osRouteStore.test.ts)
- [console/src/pages/Control/CronJobs/components/JobDrawer.tsx](console/src/pages/Control/CronJobs/components/JobDrawer.tsx)
- [console/src/pages/Control/CronJobs/components/columns.tsx](console/src/pages/Control/CronJobs/components/columns.tsx)
- [console/src/pages/Control/CronJobs/components/constants.ts](console/src/pages/Control/CronJobs/components/constants.ts)
- [console/src/pages/Control/CronJobs/components/parseCron.ts](console/src/pages/Control/CronJobs/components/parseCron.ts)
- [console/src/pages/Control/CronJobs/components/templates.ts](console/src/pages/Control/CronJobs/components/templates.ts)
- [console/src/pages/Control/CronJobs/index.module.less](console/src/pages/Control/CronJobs/index.module.less)
- [console/src/pages/Control/CronJobs/index.tsx](console/src/pages/Control/CronJobs/index.tsx)
- [console/src/pages/Control/Heartbeat/index.module.less](console/src/pages/Control/Heartbeat/index.module.less)
- [console/src/pages/Control/Sessions/components/FilterBar.tsx](console/src/pages/Control/Sessions/components/FilterBar.tsx)
- [console/src/pages/Control/Sessions/components/columns.tsx](console/src/pages/Control/Sessions/components/columns.tsx)
- [console/src/pages/Control/Sessions/components/constants.ts](console/src/pages/Control/Sessions/components/constants.ts)
- [console/src/pages/Control/Sessions/index.module.less](console/src/pages/Control/Sessions/index.module.less)
- [console/src/pages/Control/Sessions/index.tsx](console/src/pages/Control/Sessions/index.tsx)
- [src/qwenpaw/agents/skills/cron-en/SKILL.md](src/qwenpaw/agents/skills/cron-en/SKILL.md)
- [src/qwenpaw/agents/skills/cron-zh/SKILL.md](src/qwenpaw/agents/skills/cron-zh/SKILL.md)
- [src/qwenpaw/app/chats/api.py](src/qwenpaw/app/chats/api.py)
- [src/qwenpaw/app/chats/manager.py](src/qwenpaw/app/chats/manager.py)
- [src/qwenpaw/app/chats/session.py](src/qwenpaw/app/chats/session.py)
- [src/qwenpaw/app/chats/utils.py](src/qwenpaw/app/chats/utils.py)
- [src/qwenpaw/app/crons/executor.py](src/qwenpaw/app/crons/executor.py)
- [src/qwenpaw/app/crons/heartbeat.py](src/qwenpaw/app/crons/heartbeat.py)
- [src/qwenpaw/app/crons/manager.py](src/qwenpaw/app/crons/manager.py)
- [src/qwenpaw/app/crons/models.py](src/qwenpaw/app/crons/models.py)
- [src/qwenpaw/app/crons/repo/json_repo.py](src/qwenpaw/app/crons/repo/json_repo.py)
- [src/qwenpaw/app/task_tracker.py](src/qwenpaw/app/task_tracker.py)
- [src/qwenpaw/cli/cron_cmd.py](src/qwenpaw/cli/cron_cmd.py)
- [src/qwenpaw/config/timezone.py](src/qwenpaw/config/timezone.py)
- [src/qwenpaw/services/session_thinking.py](src/qwenpaw/services/session_thinking.py)
- [src/qwenpaw/utils/json_utils.py](src/qwenpaw/utils/json_utils.py)
- [tests/unit/app/chats/__init__.py](tests/unit/app/chats/__init__.py)
- [tests/unit/app/chats/test_api.py](tests/unit/app/chats/test_api.py)
- [tests/unit/app/chats/test_manager.py](tests/unit/app/chats/test_manager.py)
- [tests/unit/app/chats/test_models.py](tests/unit/app/chats/test_models.py)
- [tests/unit/app/chats/test_msg_block_conversion.py](tests/unit/app/chats/test_msg_block_conversion.py)
- [tests/unit/app/chats/test_repo.py](tests/unit/app/chats/test_repo.py)
- [tests/unit/app/chats/test_session.py](tests/unit/app/chats/test_session.py)
- [tests/unit/app/chats/test_utils.py](tests/unit/app/chats/test_utils.py)
- [tests/unit/app/conftest.py](tests/unit/app/conftest.py)
- [tests/unit/app/crons/__init__.py](tests/unit/app/crons/__init__.py)
- [tests/unit/app/crons/test_executor.py](tests/unit/app/crons/test_executor.py)
- [tests/unit/app/crons/test_heartbeat.py](tests/unit/app/crons/test_heartbeat.py)
- [tests/unit/app/crons/test_json_repo.py](tests/unit/app/crons/test_json_repo.py)
- [tests/unit/app/crons/test_manager.py](tests/unit/app/crons/test_manager.py)
- [tests/unit/app/crons/test_models.py](tests/unit/app/crons/test_models.py)
- [tests/unit/app/test_task_tracker.py](tests/unit/app/test_task_tracker.py)
- [tests/unit/config/test_timezone.py](tests/unit/config/test_timezone.py)
- [tests/unit/services/test_session_thinking.py](tests/unit/services/test_session_thinking.py)

</details>



## Purpose & Scope

This page documents the execution infrastructure of QwenPaw. It covers the core Runner process and its request orchestration (`Runtime`, `Envelope`, `AgentBuilder`, `AgentExecutor`), session lifecycle management, background task coordination via `TaskTracker`, and the scheduling subsystem driven by `CronManager`, `CronExecutor`, and repository backends.

Sources: `Runtime` [src/qwenpaw/runtime/runtime.py:35-179](), `Envelope` [src/qwenpaw/runtime/envelope.py:83-146](), `TaskTracker` [src/qwenpaw/app/task_tracker.py:51-123](), `CronExecutor` [src/qwenpaw/app/crons/executor.py:102-178]()

---

## Agent Runner & Request Orchestrator

The Runner executes agent turns, yielding streaming Server-Sent Events (SSE) compatible with the web console and CLI clients.

### Implementation & Data Flow

- **Request Orchestrator (`Runtime`)**: Located in `[src/qwenpaw/runtime/runtime.py:35-179]()`, `Runtime` manages lifecycle phases (`PRE_DISPATCH`, slash command dispatch, `POST_DISPATCH`, `PRE_AGENT_BUILD`, agent build, `POST_AGENT_BUILD`, `PRE_EXECUTE`, execution, and `POST_RESPONSE`). It normalizes incoming requests, handles short-circuiting or task skipping via hooks, and streams output via `Envelope`.
- **SSE State Machine (`Envelope`)**: Defined in `[src/qwenpaw/runtime/envelope.py:83-146]()`, `Envelope` translates agent events into the frontend streaming format. It tracks text blocks, reasoning blocks, tool calls, and data blocks while handling response status transitions, sequence numbering, and event metadata propagation `[src/qwenpaw/runtime/envelope.py:36-80]()`.
- **Agent Assembly (`AgentBuilder`)**: Instantiates and configures the agent per request with proper toolkits, skills, and middlewares `[src/qwenpaw/runtime/builder.py:102-138]()`.
- **Agent Execution (`AgentExecutor`)**: Wraps the agent reply generation loop with timeout, cancellation, and heartbeat support.

### Runner Entity Relationship Diagram

Title: Runner and Request Orchestration Code Bridge

```mermaid
graph TD
    UserMsg[""User: Submit chat query via Web UI or TUI""] -->|POST /console/chat| ConsoleRouter["qwenpaw.app.routers.console"]
    CLIExec[""Admin: Run direct agent request""] -->|direct stream| RuntimeEngine["qwenpaw.runtime.runtime.Runtime"]
    ConsoleRouter -->|invokes run()| RuntimeEngine
    RuntimeEngine -->|manages SSE stream| EnvelopeState["qwenpaw.runtime.envelope.Envelope"]
    RuntimeEngine -->|builds agent toolkit| Builder["qwenpaw.runtime.builder.AgentBuilder"]
    RuntimeEngine -->|executes turn| Executor["qwenpaw.runtime.executor.AgentExecutor"]
    RuntimeEngine -->|tracks background task| Tracker["qwenpaw.app.task_tracker.TaskTracker"]
```
*Figure 1: Runner and Request Orchestration Data Flow bridging user intent to code entities.*

Sources: `Runtime` [src/qwenpaw/runtime/runtime.py:35-179](), `Envelope` [src/qwenpaw/runtime/envelope.py:83-146](), `TaskTracker` [src/qwenpaw/app/task_tracker.py:51-123](), `console.py` [src/qwenpaw/app/routers/console.py:1-203]()

---

## Session Lifecycle & Context Management

Sessions encapsulate conversation state, configuration overrides, and transcript histories within each agent workspace.

- **Timestamp Normalization**: Messages (`Msg`) created by the agent or user are normalized to the user's local IANA timezone using `[src/qwenpaw/app/chats/utils.py:149-164]()`, preventing process-local naive offset bugs.
- **Oversized Output Capping**: `_cap_tool_output` (`[src/qwenpaw/app/chats/utils.py:57-93]()`) restricts oversized tool outputs and inline base64 blobs in served chat histories to protect request timeouts and transport performance.
- **Project Directory Binding**: Sessions support controlled overrides for project working directories (`[src/qwenpaw/app/chats/api.py:99-146]()`), allowing tools to operate in specific directories per chat session.
- **Synthetic Message Handling**: Internal control markers, loop gates, and rubric stubs are tagged to ensure they are omitted from client-facing chat transcripts `[src/qwenpaw/app/chats/utils.py:166-182]()`.

Sources: `_normalize_msg_timestamp` [src/qwenpaw/app/chats/utils.py:149-164](), `_cap_tool_output` [src/qwenpaw/app/chats/utils.py:57-93](), `ProjectDirsRequest` [src/qwenpaw/app/chats/api.py:128-146]()

---

## Background Tasks & `TaskTracker`

Long-running agent requests are executed asynchronously and monitored through `TaskTracker`.

- **State Management**: `TaskTracker` (`[src/qwenpaw/app/task_tracker.py:51-123]()`) stores active background tasks keyed by `run_key` (typically chat IDs), tracking task futures, event buffers, start/finish times, and active subscriber queues.
- **Buffer Replay & Multi-Subscriber Streaming**: New or reconnecting clients attach to an ongoing run via `[src/qwenpaw/app/task_tracker.py:191-206]()`, receiving replayed past events followed by a `replay_end` SSE marker (`[src/qwenpaw/app/task_tracker.py:37]`) before switching to live updates.

Sources: `TaskTracker` [src/qwenpaw/app/task_tracker.py:51-123]()

---

## Cron Jobs & Scheduling

Automated agent tasks and recurring routines are managed by `CronManager` (backed by APScheduler's `AsyncIOScheduler` and `_ReloadAwareExecutor` `[src/qwenpaw/app/crons/manager.py:69-91]()`), with execution handled via `CronExecutor`.

### Core Components

- **Job Specification (`CronJobSpec`)**: Defines schedules (cron expressions or one-time runs with count/until rules normalized via `ScheduleSpec` `[src/qwenpaw/app/crons/models.py:57-139]()`), dispatch targets (`DispatchSpec`), and execution parameters (`JobRuntimeSpec`) `[src/qwenpaw/app/crons/models.py:141-182]()`.
- **CronManager Lifecycle**: `CronManager` (`[src/qwenpaw/app/crons/manager.py:94-131]()`) loads jobs via repository backends (e.g., `JsonJobRepository`), prunes orphan history entries, registers APScheduler triggers, and maintains a periodic self-contained keepalive task (`CRON_KEEPALIVE_INTERVAL_SECONDS = 60` `[src/qwenpaw/app/crons/manager.py:59]`) to ensure the asyncio event loop ticks reliably even during idle states.
- **Execution (`CronExecutor`)**: `[src/qwenpaw/app/crons/executor.py:102-178]()` runs jobs according to their `task_type`:
  - `text`: Delivers fixed text strings directly to target channels.
  - `agent`: Executes agent queries within target user/session contexts, supporting both streaming and final-delivery modes while enforcing execution model validation `[src/qwenpaw/app/crons/executor.py:65-92]()`.
- **CLI & API Integration**: The `cron` command group (`[src/qwenpaw/cli/cron_cmd.py:28-65]()`) enables administrators to list, inspect, create, update, pause, resume, and manually trigger jobs via HTTP APIs, mirrored in the React console management interface (`[console/src/pages/Control/CronJobs/index.tsx:95-179]()`).

### Cron Job Scheduling Relationship Diagram

Title: Cron Job Scheduling Code Bridge

```mermaid
graph TD
    CronCLI[""Admin: Invoke CLI qwenpaw cron create""] -->|HTTP API| CronGroupRouter["qwenpaw.cli.cron_cmd"]
    WebCron[""User: Configure scheduled job in React UI""] -->|POST /cron/jobs| JsonRepo["qwenpaw.app.crons.repo.json_repo.JsonJobRepository"]
    CronGroupRouter -->|upsert job spec| JsonRepo
    JsonRepo -->|schedule job trigger| Scheduler["apscheduler.schedulers.asyncio.AsyncIOScheduler"]
    Scheduler -->|trigger execution| CronExec["qwenpaw.app.crons.executor.CronExecutor"]
    CronExec -->|stream_query| RuntimeEngine["qwenpaw.runtime.runtime.Runtime"]
```
*Figure 2: Cron Job Scheduling and Execution Architecture linking administrative intent to concrete backend code entities.*

Sources: `CronManager` [src/qwenpaw/app/crons/manager.py:94-131](), `CronExecutor` [src/qwenpaw/app/crons/executor.py:102-178](), `cron_group` [src/qwenpaw/cli/cron_cmd.py:28-65]()

---

# Page: QwenPaw Hub (Multi-user Deployment)

# QwenPaw Hub (Multi-user Deployment)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/App.runtime.test.tsx](console/src/App.runtime.test.tsx)
- [console/src/api/modules/hub.ts](console/src/api/modules/hub.ts)
- [console/src/api/modules/hubGovernance.ts](console/src/api/modules/hubGovernance.ts)
- [console/src/pages/Hub/governance/HubModelIdentityFields.tsx](console/src/pages/Hub/governance/HubModelIdentityFields.tsx)
- [console/src/pages/Hub/governance/OrganizationModels.test.tsx](console/src/pages/Hub/governance/OrganizationModels.test.tsx)
- [console/src/pages/Hub/governance/OrganizationModels.tsx](console/src/pages/Hub/governance/OrganizationModels.tsx)
- [console/src/pages/Settings/Models/components/modals/ModelTokenFields.tsx](console/src/pages/Settings/Models/components/modals/ModelTokenFields.tsx)
- [console/src/test/hubFixtures.ts](console/src/test/hubFixtures.ts)
- [src/qwenpaw/app/exception_handlers.py](src/qwenpaw/app/exception_handlers.py)
- [src/qwenpaw/hub/control_app.py](src/qwenpaw/hub/control_app.py)
- [src/qwenpaw/hub/database.py](src/qwenpaw/hub/database.py)
- [src/qwenpaw/hub/invitations.py](src/qwenpaw/hub/invitations.py)
- [src/qwenpaw/hub/model_service/api_models.py](src/qwenpaw/hub/model_service/api_models.py)
- [src/qwenpaw/hub/model_service/budget.py](src/qwenpaw/hub/model_service/budget.py)
- [src/qwenpaw/hub/model_service/catalog.py](src/qwenpaw/hub/model_service/catalog.py)
- [src/qwenpaw/hub/model_service/provider_setup.py](src/qwenpaw/hub/model_service/provider_setup.py)
- [src/qwenpaw/hub/service.py](src/qwenpaw/hub/service.py)
- [tests/unit/app/routers/test_config_router.py](tests/unit/app/routers/test_config_router.py)
- [tests/unit/config/test_channel_shape_consistency.py](tests/unit/config/test_channel_shape_consistency.py)
- [tests/unit/hub/test_control_app.py](tests/unit/hub/test_control_app.py)
- [tests/unit/hub/test_database.py](tests/unit/hub/test_database.py)
- [tests/unit/hub/test_invitations.py](tests/unit/hub/test_invitations.py)
- [tests/unit/hub/test_service.py](tests/unit/hub/test_service.py)

</details>



The QwenPaw Hub enables a multi-tenant deployment mode, allowing multiple users to share a single QwenPaw server instance with isolated user sessions, credentials, runtime environments, and process isolation. This wiki page details the internal components and workflows for Hub authentication, the control plane app, runtime provisioning (Docker/local), process isolation, invitations, model governance, token budgets, and management interfaces.

---

## Purpose and Scope

QwenPaw Hub targets trusted internal teams who centrally manage many QwenPaw users and their isolated runtime workloads on one server. It provides unified user authentication, runtime lifecycle control, model governance, token budgeting, resource governance, and secure multi-user isolation that desktop single-user apps lack. This page describes the internal architecture, key classes and functions, data flows between major subsystems, and development/testing patterns relevant to multi-user deployment.

Sources: `src/qwenpaw/hub/control_app.py:1-115()`, `src/qwenpaw/hub/service.py:1-50()`

---

## 1. Hub Authentication and Credentials

### HubAuthService: User, Roles, and Token Management

- User accounts are persisted in the SQLite control database (`control.db`) initialized via `initialize_hub_database()` [src/qwenpaw/hub/database.py:59-96()] with WAL journaling enabled [src/qwenpaw/hub/database.py:63()].
- The service supports roles (`admin`, `user`), with initial user registration ensuring the first user acquires the `admin` role atomically to avoid race conditions.
- Session authentication uses versioned HMAC bearer tokens, enabling stateless API and frontend session validation.
- Registration modes (`open`, `invite`, `closed`) are enforced dynamically during redemption and authentication checks [src/qwenpaw/hub/invitations.py:124-143()].
- The `TenantCredentialVault` manages secure per-tenant and per-runtime environment credentials, encrypting secrets at rest and controlling environment isolation.

### Authentication Data Flow

```mermaid
sequenceDiagram
    participant Client as "UserClient"
    participant HubAPI as "FastAPIHubControlPlane"
    participant AuthSvc as "HubAuthService"
    participant HubDB as "ControlDatabase"
    participant Vault as "TenantCredentialVault"

    Client->>HubAPI: "POST /api/auth/register"
    HubAPI->>AuthSvc: "register(username, password)"
    AuthSvc->>HubDB: "Begin transaction & check user count"
    alt "No existing users"
        HubDB-->>AuthSvc: "0 users"
        AuthSvc->>HubDB: "Insert first user (role=admin)"
    else
        HubDB-->>AuthSvc: "Users exist"
        AuthSvc->>HubDB: "Check registration mode"
        AuthSvc->>HubDB: "Insert user (role=user)"
    end
    AuthSvc->>Vault: "get_or_create_runtime_secret(tenant_id, runtime_id)"
    AuthSvc-->>HubAPI: "Return user info + bearer token"
    HubAPI-->>Client: "Return authentication token JSON"
```

Sources: `src/qwenpaw/hub/auth.py:84-179()`, `src/qwenpaw/hub/control_app.py:180-185()`, `src/qwenpaw/hub/database.py:59-96()`

---

## 2. Hub Control Plane Application

### Overview

- The Hub exposes a centralized FastAPI control plane app launched via `create_hub_app()`, providing HTTP APIs and WebSocket endpoints for user management, runtime provisioning, configuration control, and monitoring [src/qwenpaw/hub/control_app.py:158-196()].
- Core middleware includes authentication, CORS, rate limiting, and detailed exception handling to maintain stable and secure operation [src/qwenpaw/hub/control_app.py:24-36()]. Exception handlers are registered via `register_exception_handlers()` [src/qwenpaw/app/exception_handlers.py:1-62()].
- The app integrates subsystems such as runtime state management (`RuntimeService`), user authentication (`HubAuthService`), invitation redemption (`InvitationService`), credential vault (`TenantCredentialVault`), model governance, and Docker/runtime image catalogs.

### Key Components and Bootstrap Flow

- `build_runtime_service()` assembles the `RuntimeService` managing runtime metadata, registry, and provisioners [src/qwenpaw/hub/control_app.py:118-155()].
- `create_hub_app()` injects all services and registers routes for all control and API operations [src/qwenpaw/hub/control_app.py:158-196()].

### Natural Language to Code Entity Mapping: Control Plane Bootstrap

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        StartHub["Administrator starts Hub Control Plane"]
        InitProvisioners["Initialize Local & Docker Runtime Provisioners"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        BuildRuntimeService["build_runtime_service()"]
        CreateHubApp["create_hub_app()"]
        RuntimeSvc["RuntimeService"]
        AuthSvc["HubAuthService"]
        CredentialVault["TenantCredentialVault"]
        RuntimeRegistry["RuntimeRegistry"]
    end

    StartHub --> BuildRuntimeService
    BuildRuntimeService --> RuntimeRegistry
    BuildRuntimeService --> CredentialVault
    BuildRuntimeService --> RuntimeSvc
    InitProvisioners --> CreateHubApp
    CreateHubApp --> AuthSvc
    CreateHubApp --> RuntimeSvc
```

Sources: `src/qwenpaw/hub/control_app.py:116-196()`, `src/qwenpaw/hub/service.py:51-190()`, `src/qwenpaw/app/exception_handlers.py:1-62()`

---

## 3. Runtime Provisioners: Docker and Local Process Isolation

### Provisioner Interface and Implementations

- The Hub defines provisioners as abstractions with core methods: `preflight()`, `start()`, `stop()`, and `status()` [tests/unit/hub/test_control_app.py:55-98()].
- Two primary provisioners:
  - `LocalProcessRuntimeProvisioner` runs runtimes as isolated OS processes with sandboxing and provides a security level of `"isolated-local"` [tests/unit/hub/test_control_app.py:56-57()].
  - `DockerRuntimeProvisioner` runs user runtimes within containerized environments, enforcing resource limits [src/qwenpaw/hub/control_app.py:130-131()].

### Process Isolation and Security Controls

- Sandbox isolation for local process provisioners uses OS-specific isolation strategies (`bubblewrap` on Linux, `seatbelt` on macOS, and Job Object confinement on Windows).
- Docker provisioners leverage container boundaries and configurable resource policies.
- Each runtime's filesystem paths are partitioned under `runtimes/<runtime-id>/`, including working directories, secrets, backups, and logs [src/qwenpaw/hub/control_app.py:121-125()].
- Environment variables are carefully controlled to prevent tenants from overriding sensitive variables in runtime environments [src/qwenpaw/hub/control_app.py:132-143()].

### Runtime Environment Setup Flow

- The `runtime_environment()` callback for `RuntimeService` resolves tenant credentials and injects internal runtime secrets before provisioning [src/qwenpaw/hub/control_app.py:132-143()].

```mermaid
graph TD
    A["RuntimeService"] --> B["CredentialProviderCallback"]
    B --> C["TenantCredentialVault"]
    C --> D["ResolveEnvironmentVariables"]
    C --> E["GetOrCreateRuntimeSecret"]
    D --> F["SanitizedEnvironmentVariables"]
    E --> F
    F --> G["ProvisionedRuntimeProcess"]
```

Sources: `src/qwenpaw/hub/control_app.py:118-155()`, `tests/unit/hub/test_control_app.py:55-98()`

---

## 4. Single-Use Invitations and Registration

### InvitationService: Invitation Issuance and Redemption

- `InvitationService` creates batches of high-entropy single-use invitation codes, storing only salted digests (SHA256 hex) via `secret_digest()` for security [src/qwenpaw/hub/invitations.py:16-99()].
- Each invite code is tied to policies such as allowed model IDs, token budgets, and inheritance flags on token limits [src/qwenpaw/hub/invitations.py:89-95()].
- The atomic redemption process verifies:
  - The current registration mode (must be `invite`) [src/qwenpaw/hub/invitations.py:130-131()].
  - Code existence and digest match [src/qwenpaw/hub/invitations.py:132-136()].
  - Code not revoked, already redeemed, or expired [src/qwenpaw/hub/invitations.py:138-143()].
- On success, the user account is created inside a transaction, redeeming the invitation in the database [src/qwenpaw/hub/invitations.py:124-176()].
- Invitation errors (`registration_closed`, `not_found`, `revoked`, `already_used`, `expired`) raise `InvitationError` carrying structured reasons mapped to specific HTTP statuses by the control app [src/qwenpaw/hub/control_app.py:107-115()].

### Invitation Redemption Mapping: Natural Language to Code Space

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        UserAttemptsRedeem["User redeems invite code with username and password"]
        VerificationChecks["System validates code and registration mode"]
        AccountCreation["Create user account and mark code redeemed"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        RedeemMethod["InvitationService.redeem()"]
        PrepareUser["HubAuthService.prepare_user()"]
        InsertUser["HubAuthService.insert_user()"]
        InvitationError["InvitationError"]
    end

    UserAttemptsRedeem --> RedeemMethod
    VerificationChecks --> RedeemMethod
    RedeemMethod -.->|"Invalid code/condition"| InvitationError
    RedeemMethod --> PrepareUser --> InsertUser
    RedeemMethod --> AccountCreation
```

- Tests confirm priority of specific rejection reasons, ensuring actionable and accurate feedback to users when redeeming codes [tests/unit/hub/test_invitations.py:178-205()].

Sources: `src/qwenpaw/hub/invitations.py:42-177()`, `src/qwenpaw/hub/control_app.py:107-115()`, `tests/unit/hub/test_invitations.py:70-130()`

---

## 5. Model Governance & Token Budgets

### Model Governance Subsystem

- The Hub provides centralized model governance via `GovernanceStore`, `ModelCatalog`, and `ModelGateway` instantiated inside `create_hub_app()` [src/qwenpaw/hub/control_app.py:186-191()].
- Administrators configure server-owned model connections (`ConnectionBody`) and managed model aliases (`ModelBody`) using strict Pydantic inputs inheriting from `StrictBody` [src/qwenpaw/hub/model_service/api_models.py:23-151()].
- Access control to models is managed via policy definitions (`PolicyBody`) and user assignments (`all_members` flags or `user_ids` lists) [src/qwenpaw/hub/model_service/api_models.py:29-51(),103-151()].

### Token Budget Service

- `TokenBudgetService` calculates token consumption and manages organization and member usage quotas against the ledger table `hub_model_requests` [src/qwenpaw/hub/model_service/budget.py:18-74()].
- The `reserve()` method verifies member role, active runtime status, and ensures remaining token budgets are sufficient before dispatching model requests [src/qwenpaw/hub/model_service/budget.py:111-176()]. If limits are exceeded, `BudgetExceededError` is raised [src/qwenpaw/hub/model_service/budget.py:14-16()].

Sources: `src/qwenpaw/hub/model_service/api_models.py:23-151()`, `src/qwenpaw/hub/model_service/budget.py:18-176()`, `src/qwenpaw/hub/control_app.py:186-191()`

---

## 6. Data and Directory Layout of Hub

```
.qwenpaw/hub/
├── control.db                    # SQLite DB storing users, runtimes, credentials, configs
├── secrets/
│   └── .vault_key               # Encryption key for TenantCredentialVault secrets
└── runtimes/
    └── <runtime-id>/
        ├── working/             # User's isolated runtime workspace
        ├── secrets/             # Runtime-specific sensitive data and credentials
        ├── backups/             # Backup snapshots of runtime data
        └── logs/
            └── app.log          # Runtime process logs (stdout/stderr)
```

- Each runtime's isolation directories are created and maintained by `RuntimeService` upon runtime creation [src/qwenpaw/hub/control_app.py:121-125()].
- The underlying database uses `connect_hub_database()` with WAL journal mode, busy timeouts, and foreign key enforcement [src/qwenpaw/hub/database.py:40-63()].
- Non-secret extension documents are stored using `HubExtensionStore` without modifying core tables [src/qwenpaw/hub/database.py:176-201()].

Sources: `src/qwenpaw/hub/database.py:40-201()`, `src/qwenpaw/hub/control_app.py:121-125()`

---

## 7. Hub CLI and Runtime Provisioning Operations

- The Hub CLI commands support initializing the admin user, managing runtimes, user listing, and control workflows.
- Administrators can start, stop, restart, or delete runtimes via the CLI and Web UI, with runtime lifecycle states tracked persistently.
- The `RuntimeRegistry` implements runtimes metadata persistence and concurrency-safe updates [tests/unit/hub/test_database.py:158-169()].
- Comprehensive health checks verify API responsiveness and database consistency across CLI and server components.

Sources: `src/qwenpaw/hub/registry.py:1-50()`, `tests/unit/hub/test_database.py:158-169()`

---

## 8. Frontend and API Proxying

- The React SPA frontend serves as the Hub's administrative UI (e.g., `OrganizationModels.tsx` for model governance [console/src/pages/Hub/governance/OrganizationModels.tsx:47-94()]), communicating with the control plane via typed API modules (`hubGovernance.ts`).
- The control-plane proxy mechanism supports forwarding API and WebSocket requests securely to individual user runtimes with enforced request size and idle timeouts (`limited_request_stream()`, `send_with_response_header_timeout()`) [src/qwenpaw/hub/control_app.py:84-89()].

Sources: `console/src/pages/Hub/governance/OrganizationModels.tsx:47-94()`, `src/qwenpaw/hub/control_app.py:84-89()`

---

# Summary

QwenPaw's multi-user Hub deployment balances centralized management with secure runtime isolation per user. It leverages an extensible FastAPI-based control plane hosting authentication, invitation control, runtime lifecycle management, model governance, token budgeting, and Docker/local provisioning interfaces. Using a robust credential vault, strict environment filtering, and versioned database controls, it securely isolates user runtimes while providing comprehensive administrative tooling.

---

# Page: Portability & Import

# Portability & Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/app/routers/git.py](src/qwenpaw/app/routers/git.py)
- [src/qwenpaw/utils/command_runner.py](src/qwenpaw/utils/command_runner.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/test_access_control.py](tests/integration/test_access_control.py)
- [tests/integration/test_agent_management_tools.py](tests/integration/test_agent_management_tools.py)
- [tests/integration/test_agent_routing_config.py](tests/integration/test_agent_routing_config.py)
- [tests/integration/test_app_startup.py](tests/integration/test_app_startup.py)
- [tests/integration/test_console_chat_task.py](tests/integration/test_console_chat_task.py)
- [tests/integration/test_fork_and_coding_mode.py](tests/integration/test_fork_and_coding_mode.py)
- [tests/integration/test_inbox.py](tests/integration/test_inbox.py)
- [tests/integration/test_multi_agent_config_isolation.py](tests/integration/test_multi_agent_config_isolation.py)
- [tests/integration/test_plugins.py](tests/integration/test_plugins.py)
- [tests/integration/test_settings_envs.py](tests/integration/test_settings_envs.py)
- [tests/integration/test_skills_pool_autosync.py](tests/integration/test_skills_pool_autosync.py)
- [tests/integration/test_tool_calls_lifecycle.py](tests/integration/test_tool_calls_lifecycle.py)
- [tests/integration/test_version.py](tests/integration/test_version.py)
- [tests/integration/test_workspace_git.py](tests/integration/test_workspace_git.py)
- [tests/unit/routers/test_git.py](tests/unit/routers/test_git.py)
- [tests/unit/utils/test_command_runner.py](tests/unit/utils/test_command_runner.py)

</details>



## Purpose & Scope
The portability and import subsystem facilitates migration of agents, conversations, skills, and related tool configurations from third-party AI platforms such as Codex and Qoder into QwenPaw. It accomplishes this by discovery of external assets, schema adaptation, mission-mode compatibility testing, and managed asynchronous import jobs with transactional safety.

Sources: `src/qwenpaw/portability/import_jobs.py:35-35`

---

## 1. Portability Package Architecture & Import Jobs

The backend portability layer manages the lifecycle of migration operations via asynchronous, resumable job runners. These import jobs are capable of scanning migration sources, validating assets, and applying user selections in a fault-tolerant fashion.

### Key Classes and Workflow

- **`PortabilityImportJobManager`**  
  Central orchestrator for creating, managing, and persisting import jobs. It encapsulates multiple concurrent import sources per agent and maintains in-memory job state with `_LiveJob` instances.  
  [src/qwenpaw/portability/import_jobs.py:107-117]()

- **`ImportRun`**  
  Represents the durable state of an ongoing import operation. Tracks job id, agent id, state, and a list of `ImportProviderSnapshot`s for each source.  
  [src/qwenpaw/portability/import_jobs.py:56-65]()

- **`ImportProviderSnapshot`**  
  Holds the import state of one external source (e.g., Codex, Qoder), including asset list, plan, selection, and errors.  
  [src/qwenpaw/portability/import_jobs.py:42-54]()

- **`_LiveJob`**  
  In-memory runtime struct linking the snapshot, migration plans, agents' workspace, event queues for notification, and background async task managing the import flow.  
  [src/qwenpaw/portability/import_jobs.py:83-105]()

- **`ProviderImportService`**  
  An adaptor binding external provider inventories to QwenPaw's asset import APIs, applied by the job manager to perform asset writes safely and individually.  
  [src/qwenpaw/portability/importer.py:136-198]()

### Import Job State Transitions

1. **Creation**  
   `PortabilityImportJobManager.create()` is called with a workspace and source list (Codex, Qoder). It sets up a fresh `ImportRun` with empty provider snapshots and fires off asynchronous scanning background tasks to inventory external assets.  
   [src/qwenpaw/portability/import_jobs.py:119-147]()

2. **User Selection**  
   When scanning completes, the UI collects user selections on which assets to import. `PortabilityImportJobManager.start()` validates and applies these selections, marking providers "pending" and launching apply tasks for actual asset migration.  
   [src/qwenpaw/portability/import_jobs.py:148-197]()

3. **Cancellation, Progress & Finalization**  
   Jobs support cancellation with grace periods. Import events and asset states are tracked and serialized to allow UI real-time status and error reporting. Failed assets carry redacted error messages.  
   Tested behaviors ensure asset failure messages survive progress updates and are cleared on success.  
   [tests/unit/portability/test_import_jobs.py:61-100]()

### Portability Import Pipeline Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpaceMigrationPipeline"
    A["ExternalBackupOrWorkspaceDirectory"] --> B["ComponentDiscoveryScanner"]
    B --> C["CompatibilityTestingAndValidation"]
    C --> D["AdaptationLoopAndMissionConversion"]
    D --> E["TransactionalCommitToWorkspace"]
    end
    subgraph "CodeEntitySpaceBackendRuntime"
    A1["PortabilityImportJobManager"] --> B1["ProviderImportService.plan_from()"]
    B1 --> C1["CompatibilityTester"]
    C1 --> D1["MissionMode adaptation_loop"]
    D1 --> E1["ImportRun persisted state"]
    end
    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```

*Figure 1: Portability Pipeline linking third-party migrations to backend QwenPaw entities.*

Sources: `src/qwenpaw/portability/import_jobs.py:107-117`, `src/qwenpaw/portability/import_jobs.py:56-65`, `src/qwenpaw/portability/import_jobs.py:42-54`, `src/qwenpaw/portability/import_jobs.py:83-105`, `src/qwenpaw/portability/importer.py:136-198`, `tests/unit/portability/test_import_jobs.py:61-100`

---

## 2. Component Discovery & Adaptation Loop

Portability assets must be discovered and adapted from their original schema and layout (e.g., Codex `SKILL.md`, Qoder caches) into QwenPaw’s internal organization.

### Discovery and Staging

- The staging process copies identified skills and plugins into a dedicated staging directory within the import workspace.  
- `stage_local_assets()` manages safe copying with size controls and safety checks to prevent unsafe filesystem operations (no symlinks, directory escapes).  
- Uses `copy_bounded_tree()` and the `SkillTreeEntry` structure for recursive directory safewalking.  
- `component_map()` scans staged contents to identify components for adaptation.

### Adaptation Loop

- The adaptation loop is a mission-mode controlled asynchronous process that repeatedly tests (via `CompatibilityTester`) and repairs components against the QwenPaw skill and MCP tool contracts.
- It uses specialized repair prompts that guide model-based rectifications.
- The process is managed by `ActiveAdaptationContext`, which handles concurrency, tool call budgets, activity tracking, and publishing progress events for user feedback.

```mermaid
graph TD
    subgraph "NaturalLanguageSpaceComponentAdaptation"
    F["RawThirdPartyFilesCodexSkill"] --> G["MetadataExtractionSkillJson"]
    G --> H["SchemaNormalizationSkillTreeEntry"]
    H --> I["SkillAndToolBindingVerification"]
    end
    subgraph "CodeEntitySpacePortabilityModules"
    F1["read_bounded_tree()"] --> G1["stage_local_assets()"]
    G1 --> H1["SkillTreeEntry"]
    H1 --> I1["discover_components()"]
    end
    F --> F1
    G --> G1
    H --> H1
    I --> I1
```

*Figure 2: Component discovery and adaptation flow bridging external assets and QwenPaw internal formats.*

Sources: `src/qwenpaw/portability/adaptation_loop.py:1-5`, `src/qwenpaw/portability/adaptation_staging.py:30-89`, `src/qwenpaw/portability/adaptation_staging.py:21-27`, `src/qwenpaw/portability/skill_transfer.py:158-167`, `src/qwenpaw/portability/skill_transfer.py:91-150`, `src/qwenpaw/portability/skill_transfer.py:17-25`, `src/qwenpaw/portability/adaptation_staging.py:92-101`, `src/qwenpaw/portability/compatibility_testing.py:1-1`, `src/qwenpaw/portability/adaptation_loop.py:153-179`

---

## 3. Compatibility Testing & Transaction Journal

To safeguard agent integrity, all migrations are subject to pre-commit compatibility testing and transactional journaling.

### Compatibility Manifest & Assets

- **`CompatibilityManifest`** and **`CompatibilityAsset`** classes track the state of each importable asset, test results, changes made, and tool resource budgets for mitigation of infinite repair loops.  
- Assets represent individual skills, plugins, MCP servers, or scheduled tasks.

### Error Handling & Secret Redaction

- The system generates failure messages obscuring sensitive texts such as API keys, using the `redact_sensitive_text` utility, ensuring secure and user-friendly feedback.  
- This is crucial in tooling like MCP servers that may embed credentials.

### Reporting and Progress Updates

- Progress updates and asset state changes are propagated through the `report_result` and `report_progress` functions to the `PortabilityImportJobManager` for front-end display.  
- The manager updates `ImportAssetResult` states with retry and success status in real-time, allowing robust user notifications and retry flows.  
- Test coverage confirms that asset IDs with special characters (e.g., tabs) do not corrupt state attribution.

Sources: `src/qwenpaw/portability/compatibility.py:90-100`, `src/qwenpaw/portability/compatibility.py:65-88`, `src/qwenpaw/portability/compatibility.py:129-140`, `src/qwenpaw/portability/compatibility_safety.py:22-22`, `src/qwenpaw/portability/providers/base.py:74-93`, `src/qwenpaw/portability/import_jobs.py:42-54`, `src/qwenpaw/portability/models.py:18-25`, `tests/unit/portability/test_import_jobs.py:28-60`

---

## 4. Console Import Page & API Integration

The frontend user interface for portability import is implemented as the `Import` page in the settings center, providing a streamlined workflow for selecting and migrating data from supported external AI frameworks.

### UI Features

- Allows selecting import sources (Codex, Qoder), presenting detected assets grouped by type (memory, cron jobs, skills, MCP, plugins).
- Assets display status indicators with color-coded tags for pending, repairing, succeeded, failed, or existing states.
- Provides detailed progress reporting of conversation imports and tool synchronization.
- Supports retry of failed assets with confirmation modals.
- Pagination facilitates navigation through large sets of assets.
- Integrates with the agent context to filter and apply imports to the currently selected agent.

### Key Component References

- **ImportPage**: Root component managing import state & backend interaction.  
  [console/src/pages/Import/index.tsx:1-229]()

- **useImportJob**: Hook encapsulating import job state interactions with the backend API.

- **SettingsCenter**: The overarching settings UI includes the Import page under the "agent-configuration" group, registered with route `core.import`.  
  [console/src/pages/SettingsCenter/index.tsx:166-174]()

- **CSS Styles**: Styles for the page are maintained under `index.module.less` with responsive and dark-mode support for consistent look and feel.  
  [console/src/pages/SettingsCenter/index.module.less:1-922]()

### Data Flow from Frontend to Backend

```mermaid
graph TD
    subgraph "NaturalLanguageSpaceWebConsole"
    J["ImportPageUI"] --> K["FileUploadForm"]
    K --> L["JobProgressStatusCards"]
    end
    subgraph "CodeEntitySpaceFrontendAndAPI"
    J1["console/src/pages/Import/index.tsx"] --> K1["useMenuItems primary.settings"]
    K1 --> L1["/api/v1/import/jobs FastAPI"]
    L1 --> M1["PortabilityImportJobManager"]
    end
    J --> J1
    K --> K1
    L --> M1
```

*Figure 3: Web Console Import page interaction through API to backend job manager.*

Sources: `console/src/pages/SettingsCenter/index.tsx:166-174`, `console/src/pages/Import/index.tsx:1-229`, `console/src/pages/SettingsCenter/index.module.less:1-923`

---

# Summary

The portability & import subsystem is a critical bridging component allowing QwenPaw users to migrate agents and their supporting data from other AI ecosystems like Codex and Qoder safely and comprehensively. Its architecture hinges on rigorous discovery, mission-mode compatibility adaptation loops, transactional assurances, and rich status reporting integrated into the frontend Console for seamless user experience.

This design ensures imported agents and conversations continue working reliably while providing transparent visibility into the migration process for troubleshooting and retry.

Sources: `src/qwenpaw/portability/import_jobs.py:35-35`

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/cleanup_windows_sandbox.py](scripts/cleanup_windows_sandbox.py)
- [src/qwenpaw/sandbox/__init__.py](src/qwenpaw/sandbox/__init__.py)
- [src/qwenpaw/sandbox/bubblewrap_sandbox.py](src/qwenpaw/sandbox/bubblewrap_sandbox.py)
- [src/qwenpaw/sandbox/config.py](src/qwenpaw/sandbox/config.py)
- [src/qwenpaw/sandbox/linux_sandbox.py](src/qwenpaw/sandbox/linux_sandbox.py)
- [src/qwenpaw/sandbox/local_sandbox.py](src/qwenpaw/sandbox/local_sandbox.py)
- [src/qwenpaw/sandbox/macos_sandbox.py](src/qwenpaw/sandbox/macos_sandbox.py)
- [src/qwenpaw/sandbox/windows_appcontainer_sandbox.py](src/qwenpaw/sandbox/windows_appcontainer_sandbox.py)
- [src/qwenpaw/sandbox/windows_elevated_sandbox.py](src/qwenpaw/sandbox/windows_elevated_sandbox.py)
- [src/qwenpaw/sandbox/windows_unelevated_sandbox.py](src/qwenpaw/sandbox/windows_unelevated_sandbox.py)
- [tests/unit/sandbox/test_bubblewrap_sandbox.py](tests/unit/sandbox/test_bubblewrap_sandbox.py)
- [tests/unit/sandbox/test_config.py](tests/unit/sandbox/test_config.py)
- [tests/unit/sandbox/test_linux_sandbox.py](tests/unit/sandbox/test_linux_sandbox.py)
- [tests/unit/sandbox/test_unenforced_config.py](tests/unit/sandbox/test_unenforced_config.py)
- [website/public/docs/mcp.en.md](website/public/docs/mcp.en.md)
- [website/public/docs/mcp.zh.md](website/public/docs/mcp.zh.md)
- [website/public/docs/security.en.md](website/public/docs/security.en.md)
- [website/public/docs/security.zh.md](website/public/docs/security.zh.md)

</details>



Overview of QwenPaw's multi-layer security model. This page serves as a high-level parent overview of QwenPaw's security subsystem. For complete technical details, custom configurations, and deep-dive implementations, refer to the child pages:
- [Tool Guard & File Guard](#8.1)
- [Skill Scanner & Secret Store](#8.2)
- [Sandbox & Resource Governance](#8.3)

QwenPaw implements a robust multi-layer security model protecting agents from malicious inputs, unsafe skills, and unauthorized system access. This defense-in-depth strategy combines runtime validation, filesystem protections, OS-level isolation, pre-execution scanning, and access control policies to secure your AI agent environment. Configuration is managed primarily through the Web Console (**Settings → Security**) or via `config.json` [website/public/docs/security.en.md:1-29]().

---

## Security Architecture

The core architecture entails five complementary layers that interlock for comprehensive security coverage:

```
Security Architecture:
├─ Governance Policy — Runtime tool call protection
│  Detects dangerous commands, injections, and malicious patterns
│  using YAML regex rules plus quote-aware shell evasion analysis
│
├─ File Guard — Sensitive file access control
│  Prevents unauthorized filesystem operations on protected paths
│
├─ Sandbox — OS kernel-level execution isolation
│  Restricts command execution inside confined virtual environments
│  using native platform mechanisms (Seatbelt / bubblewrap / AppContainer)
│
├─ Skill Scanner — Pre-activation skill security scanning
│  Analyzes skill source code for embedded threats and secrets before enablement
│
└─ Access Policy — Declarative access control
   Applies fine-grained, source-aware authorization rules per capability
```

**Additional Feature:** Web Authentication optionally protects Console access via login verification.

This architecture uses a mixin-based approach to intercept tool calls (`ToolGuardMixin`), centralize policy enforcement (`GovernancePolicy`), manage sandbox execution (`ResourceGovernor`), and secure skills (`SkillScanner`). Decisions and audit records flow through a coherent pipeline that enforces layered checks [website/public/docs/security.en.md:9-29]().

### Diagram: Security Architecture Overview Bridging Natural Language and Code Entity Spaces

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserIntent["User Intent"]
    end

    subgraph "CodeEntitySpace"
        ToolGuardMixin["ToolGuardMixin"]
        GovernancePolicy["GovernancePolicy"]
        ResourceGovernor["ResourceGovernor"]
        SkillScanner["SkillScanner"]
        ShellEvasionGuardian["ShellEvasionGuardian"]
        AuditLog["AuditLog"]
        ToolRegistry["ToolRegistry"]
    end

    subgraph "ExecutionLayer"
        PolicyGuardedTool["PolicyGuardedTool"]
        ExecuteShellCommand["execute_shell_command"]
        ReadWriteFile["read_file / write_file"]
        SkillActivation["SkillActivation"]
    end

    UserIntent --> ToolGuardMixin
    ToolGuardMixin -- "ToolCallSpec" --> GovernancePolicy
    GovernancePolicy -- "ToolRegistry Lookup / Rule Matching" --> ToolRegistry
    GovernancePolicy -- "Shell Evasion Checks" --> ShellEvasionGuardian
    GovernancePolicy -- "GovernanceDecision (ALLOW / DENY / ASK)" --> ResourceGovernor
    ResourceGovernor -- "SandboxConfig applied" --> PolicyGuardedTool
    PolicyGuardedTool --> ExecuteShellCommand
    ToolGuardMixin -- "File Access Inspection" --> ReadWriteFile
    ResourceGovernor -- "Audit Recording" --> AuditLog
    SkillActivation -- "Pre-activation scanning" --> SkillScanner
```

Sources:  
[website/public/docs/security.en.md:9-29](),  
[src/qwenpaw/governance/policy.py:39-63](),  
[src/qwenpaw/governance/resource_governor.py:44-178](),  
[src/qwenpaw/governance/audit.py:26-90](),  
[src/qwenpaw/governance/tool_registry.py:27-45](),  
[src/qwenpaw/security/tool_guard/engine.py:59-201]()

---

## Tool Guard & File Guard

**Tool Guard** intercepts all tool invocation requests before execution to analyze inputs for dangerous patterns. It combines these detection mechanisms:

- **YAML-driven Regex Rules:** Configurable in `policy.yaml`, these rules detect command injections, reverse shells, data exfiltration commands, privilege escalations, and more by matching tool names and parameter patterns.
- **ShellEvasionGuardian:** A quote-aware, advanced heuristic detector that identifies shell obfuscation, command substitution, and evasion techniques that evade simplistic regex detection.

When high-severity (CRITICAL or HIGH) violations are detected, the system requires explicit user approval for the command in interactive contexts. Non-interactive invocations log findings and may be denied based on configuration (e.g., `denied_tools`). The guard's scope covers shell commands, file operations, and network calls and detects both high-level behavioral patterns and detailed payloads [website/public/docs/security.en.md:44-61]().

**File Guard** complements Tool Guard by blocking filesystem operations targeting explicitly protected files or directories. These deny lists include secret directories (e.g., `.qwenpaw.secret`), user-configured sensitive paths, and sensitive files. File paths are normalized for cross-platform consistency and expanded from environment variables for reliable detection, regardless of how tool parameters are specified. This adds a critical layer of protection against unauthorized file read/write operations [src/qwenpaw/security/tool_guard/guardians/file_guardian.py:1-204]().

### Key Components for Tool Guard & File Guard

| Component               | Code Entity                     | Role / Description                                                  |
|-------------------------|--------------------------------|--------------------------------------------------------------------|
| Governance Policy       | `GovernancePolicy` (`policy.py`)             | Core policy engine applying YAML rules, user rules, and deep scan findings to decide allow/deny/ask.  |
| Tool Call Specification | `ToolCallSpec` (`policy.py`)                 | Represents a tool call invocation including tool name, target, agent and session context.           |
| Tool Registry           | `ToolRegistry` (`tool_registry.py`)          | Central registry of tool metadata: type, target param names, sandbox requirements.                   |
| Shell Evasion Detector  | `ShellEvasionGuardian` (`shell_evasion_guardian.py`) | Stateful quote-aware scanner for command obfuscation evasion patterns.                              |
| File Guard              | `FilePathToolGuardian` (in `tool_guard/guardians/file_guardian.py`) | Detects and blocks access to sensitive file paths.                            |
| Tool Guard Engine       | `ToolGuardEngine` (`tool_guard/engine.py`)   | Orchestrates all active guardians, aggregates findings, and decides final verdict.                  |
| Policy Enforcement      | `PolicyGuardedTool` (conceptual wrapper)    | Applies governance and sandbox restrictions on tool execution.                                   |

For full technical details, including custom rule syntax, approval flows, and security settings UI, see the child page [Tool Guard & File Guard](#8.1).

Sources:  
[website/public/docs/security.en.md:44-96](),  
[src/qwenpaw/governance/policy.py:39-63](),  
[src/qwenpaw/security/tool_guard/engine.py:59-201](),  
[src/qwenpaw/security/tool_guard/guardians/file_guardian.py:1-204]()

---

## Skill Scanner & Secret Store

The **Skill Scanner** acts as a static code analyzer that inspects new skills before agent enablement. It detects embedded threats such as prompt injection attempts, unsafe code patterns, or hardcoded secrets. The scanner supports configurable enforcement modes:

- **Block:** Reject skill enablement for unsafe code detected.  
- **Warn:** Allow enablement but with a warning shown.  
- **Off:** Disable scanning for legacy compatibility.

A content-hash whitelist mechanism allows trusted skills to bypass scanning with explicit approval, improving flexibility without sacrificing security [website/public/docs/security.en.md:22-41]().

Complementing this, the **Secret Store** provides an encrypted vault for API keys and environment variables. Secrets loaded here are injected securely at runtime, never exposed or logged in plaintext, isolating sensitive credentials from source code or agent conversations.

For detailed mechanisms including prompt injection heuristics, whitelist management, and secret encryption, refer to the child page [Skill Scanner & Secret Store](#8.2).

Sources:  
[website/public/docs/security.en.md:22-41]()

---

## Sandbox & Resource Governance

QwenPaw enforces OS-level isolation to securely contain shell and tool executions. This is achieved via platform-native sandboxing backends:

- **Linux:** Uses `BubblewrapSandbox` as the primary container, with fallback `LinuxSandbox` leveraging Landlock LSM for fine policies.  
- **macOS:** Utilizes the Seatbelt kernel sandbox via `MacOSSandbox`.  
- **Windows:** Chooses among `WindowsAppContainerSandbox` (AppContainer with strict ACLs), `WindowsElevatedSandbox` (admin token with restricted rights), and `WindowsUnelevatedSandbox` (user token with restricted privileges) [src/qwenpaw/sandbox/config.py:9-25](), [src/qwenpaw/sandbox/windows_*.py](). 

At runtime, the **ResourceGovernor** class evaluates tool calls against governance policies, compiles sandbox configurations (mounts, network, I/O limits), enforces resource constraints, and logs all decisions for auditability [src/qwenpaw/governance/resource_governor.py:44-178]().

The **AuditLog** subsystem records every policy assertion and decision into a thread-safe SQLite database (`audit.db`), preserving immutable audit trails for security investigations or review [src/qwenpaw/governance/audit.py:26-90]().

### Diagram: Sandbox and Governance Subsystem Routing Bridging Natural Language and Code Entity Spaces

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        ToolInvocation["Tool Invocation Intent"]
    end

    subgraph "CodeEntitySpace"
        ResourceGovernor["ResourceGovernor"]
        GovernancePolicy["GovernancePolicy"]
        AuditLog["AuditLog"]
    end

    subgraph "SandboxBackends"
        BubblewrapSandbox["BubblewrapSandbox"]
        MacOSSandbox["MacOSSandbox"]
        WindowsAppContainerSandbox["WindowsAppContainerSandbox"]
        WindowsElevatedSandbox["WindowsElevatedSandbox"]
        WindowsUnelevatedSandbox["WindowsUnelevatedSandbox"]
        NoneSandbox["NoneSandbox"]
    end

    ToolInvocation --> ResourceGovernor
    ResourceGovernor -- "assert_policy(tool_call: ToolCallSpec)" --> GovernancePolicy
    GovernancePolicy -- "GovernanceDecision" --> ResourceGovernor
    ResourceGovernor -- "compile_sandbox_config()" --> BubblewrapSandbox
    ResourceGovernor -- "compile_sandbox_config()" --> MacOSSandbox
    ResourceGovernor -- "compile_sandbox_config()" --> WindowsAppContainerSandbox
    ResourceGovernor -- "compile_sandbox_config()" --> WindowsElevatedSandbox
    ResourceGovernor -- "compile_sandbox_config()" --> WindowsUnelevatedSandbox
    ResourceGovernor -- "compile_sandbox_config()" --> NoneSandbox
    ResourceGovernor -- "record_audit(tool_call, decision)" --> AuditLog
```

Sources:  
[website/public/docs/security.en.md:18-29](),  
[src/qwenpaw/governance/policy.py:39-63](),  
[src/qwenpaw/governance/resource_governor.py:44-178](),  
[src/qwenpaw/governance/audit.py:26-90](),  
[src/qwenpaw/sandbox/config.py:9-25](),  
[src/qwenpaw/sandbox/windows_elevated_sandbox.py:1-210](),  
[src/qwenpaw/sandbox/windows_unelevated_sandbox.py:1-229](),  
[src/qwenpaw/sandbox/windows_appcontainer_sandbox.py:1-227]()

For deep technical understanding of sandbox backends, policy evaluation, resource limits, and audit foundations, see the child page [Sandbox & Resource Governance](#8.3).

---

## Web Authentication & Auditing

QwenPaw optionally supports **Web Authentication** to restrict access to the Web Console, requiring user login for administrative control and enhancing operational security [website/public/docs/security.en.md:31-40]().

At runtime, **all tool calls, approval decisions, and policy assertions are logged** via the `AuditLog` singleton. This SQLite-backed log ensures tamper-resistant, detailed traceability of security-relevant operations across all agents and user sessions, critical for compliance and incident response [src/qwenpaw/governance/audit.py:26-90]().

Sources:  
[website/public/docs/security.en.md:31-40](),  
[src/qwenpaw/governance/audit.py:26-90]()

---

# Summary

QwenPaw's multi-layer security framework unites runtime inspection, static analysis, access control, and kernel-level isolation to protect AI agents and their environments. The major components work together:

- **Tool Guard & File Guard:** Runtime interception and blocking of unsafe tool parameters and sensitive file access.
- **Skill Scanner & Secret Store:** Pre-execution skill vetting and secure secret management.
- **Sandbox & Resource Governor:** Secure execution within OS-level sandboxes guided by dynamic policy decisions.
- **Access Policy:** Fine-grained, source- and tool-aware authorization rules governing capability invocation.
- **Web Authentication:** Optional user authentication for administrative console access.

This architecture ensures a defense-in-depth posture that balances flexibility with strong security guarantees.

For complete, in-depth exploration of each component, consult the child pages:

- [Tool Guard & File Guard](#8.1)  
- [Skill Scanner & Secret Store](#8.2)  
- [Sandbox & Resource Governance](#8.3)  

Sources:  
[website/public/docs/security.en.md:1-41]()

---

# Page: Tool Guard & File Guard

# Tool Guard & File Guard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/commands.test.ts](console/src/api/modules/commands.test.ts)
- [console/src/api/modules/commands.ts](console/src/api/modules/commands.ts)
- [console/src/api/modules/security.ts](console/src/api/modules/security.ts)
- [console/src/layouts/Sidebar.render.test.tsx](console/src/layouts/Sidebar.render.test.tsx)
- [console/src/pages/Settings/Environments/index.module.less](console/src/pages/Settings/Environments/index.module.less)
- [console/src/pages/Settings/Environments/index.tsx](console/src/pages/Settings/Environments/index.tsx)
- [console/src/pages/Settings/Security/components/AllowNoAuthHostsTab.tsx](console/src/pages/Settings/Security/components/AllowNoAuthHostsTab.tsx)
- [console/src/pages/Settings/Security/components/PreviewModal.tsx](console/src/pages/Settings/Security/components/PreviewModal.tsx)
- [console/src/pages/Settings/Security/components/RuleModal.tsx](console/src/pages/Settings/Security/components/RuleModal.tsx)
- [console/src/pages/Settings/Security/components/RuleTable.tsx](console/src/pages/Settings/Security/components/RuleTable.tsx)
- [console/src/pages/Settings/Security/components/ShellEvasionSection.tsx](console/src/pages/Settings/Security/components/ShellEvasionSection.tsx)
- [console/src/pages/Settings/Security/components/ToolGuardTab.tsx](console/src/pages/Settings/Security/components/ToolGuardTab.tsx)
- [console/src/pages/Settings/Security/components/index.ts](console/src/pages/Settings/Security/components/index.ts)
- [console/src/pages/Settings/Security/index.module.less](console/src/pages/Settings/Security/index.module.less)
- [console/src/pages/Settings/Security/index.tsx](console/src/pages/Settings/Security/index.tsx)
- [console/src/pages/Settings/Security/useSecurityPage.ts](console/src/pages/Settings/Security/useSecurityPage.ts)
- [console/src/pages/Settings/Security/useToolGuard.test.ts](console/src/pages/Settings/Security/useToolGuard.test.ts)
- [console/src/pages/Settings/Security/useToolGuard.ts](console/src/pages/Settings/Security/useToolGuard.ts)
- [console/src/utils/sidebarCollapsedPreference.test.ts](console/src/utils/sidebarCollapsedPreference.test.ts)
- [console/src/utils/sidebarCollapsedPreference.ts](console/src/utils/sidebarCollapsedPreference.ts)
- [src/qwenpaw/agents/tools/shell.py](src/qwenpaw/agents/tools/shell.py)
- [src/qwenpaw/app/approvals/driver_gate.py](src/qwenpaw/app/approvals/driver_gate.py)
- [src/qwenpaw/app/approvals/service.py](src/qwenpaw/app/approvals/service.py)
- [src/qwenpaw/app/routers/approval.py](src/qwenpaw/app/routers/approval.py)
- [src/qwenpaw/app/routers/config.py](src/qwenpaw/app/routers/config.py)
- [src/qwenpaw/governance/detectors.py](src/qwenpaw/governance/detectors.py)
- [src/qwenpaw/governance/tool_adapter.py](src/qwenpaw/governance/tool_adapter.py)
- [src/qwenpaw/runtime/commands/control/approval_handler.py](src/qwenpaw/runtime/commands/control/approval_handler.py)
- [src/qwenpaw/runtime/tool_guard.py](src/qwenpaw/runtime/tool_guard.py)
- [src/qwenpaw/security/tool_guard/engine.py](src/qwenpaw/security/tool_guard/engine.py)
- [src/qwenpaw/security/tool_guard/guardians/file_guardian.py](src/qwenpaw/security/tool_guard/guardians/file_guardian.py)
- [src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py](src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py)
- [src/qwenpaw/utils/shell_normalization.py](src/qwenpaw/utils/shell_normalization.py)
- [src/qwenpaw/utils/startup_display.py](src/qwenpaw/utils/startup_display.py)
- [tests/unit/agents/tools/test_shell.py](tests/unit/agents/tools/test_shell.py)
- [tests/unit/app/test_approval_scope.py](tests/unit/app/test_approval_scope.py)
- [tests/unit/governance/test_detectors.py](tests/unit/governance/test_detectors.py)
- [tests/unit/governance/test_off_mode_sandbox.py](tests/unit/governance/test_off_mode_sandbox.py)
- [tests/unit/security/tool_guard/guardians/test_file_guardian.py](tests/unit/security/tool_guard/guardians/test_file_guardian.py)
- [tests/unit/security/tool_guard/guardians/test_rule_guardian.py](tests/unit/security/tool_guard/guardians/test_rule_guardian.py)
- [tests/unit/security/tool_guard/test_engine.py](tests/unit/security/tool_guard/test_engine.py)
- [tests/unit/security/tool_guard/test_utils.py](tests/unit/security/tool_guard/test_utils.py)

</details>



## Purpose and Scope

QwenPaw implements a multi-layer security model to protect the host environment from malicious or unintended damage caused by autonomous agents. The **Tool Guard**, **File Guard**, and **Decision Model Gating** subsystems provide runtime interception, preflight checks, and policy enforcement on tool calls and file system operations, ensuring sensitive commands, files, and code executions are safeguarded by detection rules, sandboxing, and intelligent approval workflows.

This page details the internal architecture and implementation of the Tool Guard engine, `ShellEvasionGuardian` patterns, custom security rules and approval flow, Decision Model assessment, File Guard sensitive path protections, and the Security Settings UI in the Web Console.

---

## 1. Tool Guard Engine

The Tool Guard is a runtime protection layer that scans tool parameters before their execution to prevent command injection, unauthorized file access, and destructive system operations.

### 1.1 Architecture & Logic Flow

At the core is the `ToolGuardEngine` class which orchestrates a set of `BaseToolGuardian` implementations to scan tool invocations and aggregate findings into a unified `ToolGuardResult` [src/qwenpaw/security/tool_guard/engine.py:59-201]().

The key default guardians are:
- **SharedSafetyToolGuardian**: Performs always-on catastrophic risk and system power checks.
- **FilePathToolGuardian**: Blocks calls targeting sensitive files or directories [src/qwenpaw/security/tool_guard/guardians/file_guardian.py:1-204]().
- **RuleBasedToolGuardian**: Applies both built-in and user-defined regex-based rules to detect dangerous commands/patterns.
- **ShellEvasionGuardian**: Detects complex shell evasion/obfuscation techniques designed to bypass simple pattern matching [src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py:1-194]().

At runtime, when a tool call happens:
1. The call is forwarded to `ToolGuardEngine.guard(tool_name, params)`.
2. The engine calls each guardian's scan method with the tool name and parameters.
3. All findings are collected into a `ToolGuardResult` that indicates whether the call is safe or risky.
4. The calling code can check if the tool is outright denied or if any findings trigger auto-deny policies.

Enablement priority is: environment variable `QWENPAW_TOOL_GUARD_ENABLED` > persistent config > default enabled.

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant PGTool as "PolicyGuardedTool"
    participant Engine as "ToolGuardEngine"
    participant SharedSafety as "SharedSafetyToolGuardian"
    participant FileGuard as "FilePathToolGuardian"
    participant RuleGuard as "RuleBasedToolGuardian"
    participant ShellEvasion as "ShellEvasionGuardian"

    Agent->>PGTool: "invoke(tool_name, params)"
    PGTool->>Engine: "guard(tool_name, params)"
    Engine->>SharedSafety: "scan(tool_name, params)"
    SharedSafety-->>Engine: "GuardFindings[]"
    Engine->>FileGuard: "scan(tool_name, params)"
    FileGuard-->>Engine: "GuardFindings[]"
    Engine->>RuleGuard: "scan(tool_name, params)"
    RuleGuard-->>Engine: "GuardFindings[]"
    Engine->>ShellEvasion: "scan(tool_name, params)"
    ShellEvasion-->>Engine: "GuardFindings[]"
    Engine-->>PGTool: "ToolGuardResult"
    alt Unsafe or auto-denied findings
        PGTool->>Agent: "deny or request approval"
    else Safe
        PGTool->>Agent: "execute tool"
    end
```
Sources: [src/qwenpaw/security/tool_guard/engine.py:59-201]()

---

### 1.2 PolicyGuardedTool & GuardedFunctionTool

These classes wrap tool invocations to inject policy checks at runtime:
- `PolicyGuardedTool` extends `agentscope`'s `FunctionTool` to enforce governance checks before execution [src/qwenpaw/governance/tool_adapter.py:108-141]().
- `GuardedFunctionTool` wraps lower-level functions with permission checks via the `ToolGuardEngine` [src/qwenpaw/runtime/tool_guard.py:13-182]().

Key overridden methods include:
- `check_permissions`: Calls the tool guard engine and governance policy checks for risk evaluation, returning approval status or denial [src/qwenpaw/governance/tool_adapter.py:62-101](), [src/qwenpaw/runtime/tool_guard.py:73-108]().
- `__call__`: Handles tool execution including sandbox isolation and retries if blocked by policy [src/qwenpaw/governance/tool_adapter.py:108-141]().

This dynamic wrapping supports injecting request context (user/session info) to resolve effective policy approval levels.

Sources: [src/qwenpaw/governance/tool_adapter.py:62-141](), [src/qwenpaw/runtime/tool_guard.py:13-182]()

---

### 1.3 ShellEvasionGuardian & Regex Dangerous Command Detection

The `ShellEvasionGuardian` detects sophisticated shell command obfuscation techniques used to bypass regex-based detection [src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py:1-194]():
- **Command substitution patterns:** Detects `$()`, backticks (`` ` ``), `${}`, `=()`, `<()`, `>()`, Zsh-style expansions, and PowerShell comment syntax [src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py:28-46]().
- **Obfuscated flags:** Finds ANSI-C quoting (`$'...'`) and locale quoting (`$"..."`) which can hide malicious flags [src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py:51-55]().
- **Quote-aware parsing**: Uses quote state tracking while scanning to avoid false positives inside safe quoted strings [src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py:61-106]().
- **Other checks**: Identifies escaped shell operators, newline splitting, comment desynchronization evasion, and other obfuscation tricks.

In contrast, `detect_dangerous_patterns` applies user-defined regex rules over the normalized input, supporting exclusion patterns and tool filtering to catch dangerous commands such as `rm -rf` [src/qwenpaw/governance/detectors.py:108-117]().

Sources: [src/qwenpaw/governance/detectors.py:108-117](), [src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py:1-194]()

---

### 1.4 Custom Rules and Approval Flow

Users can define custom regex-based rules to complement built-in security patterns [console/src/api/modules/security.ts:3-13]():

| Field | Description |
|---|---|
| `id` | Unique identifier for the rule |
| `tools` | List of tool names the rule applies to |
| `params` | Parameter names of the tool to scan |
| `patterns` | Regex patterns that signal risky commands or inputs |
| `exclude_patterns` | Regex patterns to exclude matches (e.g., comments) |
| `category` | Classification e.g. "command_injection" |
| `severity` | Risk level (HIGH, MEDIUM, LOW, etc.) |
| `description` | Human-readable description of the rule |
| `remediation` | Suggested fix or guidance for rule violation |

The approval flow:
- Matching a rule that triggers an "ask" approval pauses execution, creating an approval request asynchronously, blocking the tool call until user approval or timeout [src/qwenpaw/runtime/tool_guard.py:131-182]().
- Rules in `auto_denied_rules` cause immediate denial without approval, enforcing fail-closed protections [src/qwenpaw/security/tool_guard/engine.py:186-201]().
- The approval service manages these pending approvals, allowing resolution via the Console API or ACP permission prompts.

Sources: [console/src/api/modules/security.ts:3-13](), [src/qwenpaw/security/tool_guard/engine.py:186-201](), [src/qwenpaw/runtime/tool_guard.py:131-182]()

---

### 1.5 Decision Model Gating & Smart Assessment

When executing under Smart Mode (or JEV execution level), deterministic guards run first. If a soft risk or benign ambiguity is flagged (`approval_origin="soft_risk"`), the Decision Model evaluates the operation using type-safe classifiers:
- **Preflight Checks**: Before calling the decision model with Python code (Code Mode scripts), the engine bounds script length and inspects for control characters or literal credentials to prevent prompt disclosure or unsafe evaluations.
- **Classifier Questions**: The decision model assesses questions regarding `impact`, `destructive` potential, `secret_exposure`, and `privilege_change`.
- **Relaxing vs Escalating**: A successful low-risk assessment from the decision model can relax a soft ask into an automatic approval, whereas high-risk determinations or service failures maintain or escalate restrictions.

Sources: [src/qwenpaw/security/decision_model.py:1-177]()

---

## 2. File Guard

File Guard specifically monitors tool calls that access the filesystem to block operations on sensitive files and directories such as credential stores and secret configuration folders.

### 2.1 Implementation Detail

File Guard's implementation centers on `detect_sensitive_paths` function and `FilePathToolGuardian` class which detect sensitive file targets through canonical path normalization and matching [src/qwenpaw/governance/detectors.py:58-178](), [src/qwenpaw/security/tool_guard/guardians/file_guardian.py:1-204]().
- **Sensitive Path Lists**: These lists (e.g., `.qwenpaw.secret`) are either user-configured or default to known secret directories [src/qwenpaw/security/tool_guard/guardians/file_guardian.py:48-65]().
- **Path Normalization**: Uses `_normalize_path` to convert input paths into canonical absolute forms, expanding environment variables, user home `~`, and resolving relative paths against the workspace directory [src/qwenpaw/governance/detectors.py:136-153](), [src/qwenpaw/security/tool_guard/guardians/file_guardian.py:131-155]().
- **Shell Command Tokenization**: Extracts candidate file paths from shell command strings by lexical splitting after normalizing POSIX line continuations, to catch sensitive files referenced inside shell commands [src/qwenpaw/governance/detectors.py:195-206]().

```mermaid
graph TD
    subgraph ExecutionSpace ["Execution Space"]
        AgentToolCall["Agent Tool Call"]
        DeepScan["run_deep_scan"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DS_sensPath["detect_sensitive_paths"]
        Normalize["_normalize_path"]
        IsSensitive["_is_sensitive"]
    end

    subgraph Policy ["Policy Enforcement"]
        Decision{"Is path Sensitive?"}
        GenFinding["Generate GuardFinding"]
        AllowExec["Allow Execution"]
    end

    AgentToolCall --> DeepScan
    DeepScan --> DS_sensPath
    DS_sensPath --> Normalize
    Normalize --> IsSensitive
    IsSensitive --> Decision
    Decision -- Yes --> GenFinding
    Decision -- No --> AllowExec
```
Sources: [src/qwenpaw/governance/detectors.py:58-178](), [src/qwenpaw/security/tool_guard/guardians/file_guardian.py:1-204]()

---

## 3. Web Console & Security Settings UI

QwenPaw provides a dedicated Security page in the Web Console implemented with React to configure Tool Guard, File Guard, custom rules, sandboxing, and approve policies interactively [console/src/pages/Settings/Security/index.tsx:16-219]().

### 3.1 Security Page Architecture & Hooks
- The `SecurityPage` component renders the tabbed interface containing sections for Tool Guard, File Guard, Skill Scanner, etc., using Ant Design UI elements and custom components [console/src/pages/Settings/Security/index.tsx:16-219]().
- The `useSecurityPage` React hook manages state and actions across the tabs, including loading configuration from REST APIs, managing modal dialogs for rule editing, scheduling auto-saves, and toggling sandbox/deny-paths protections.
- The `securityApi` object encapsulates REST endpoint calls for retrieving and updating Tool Guard config, sandbox enablement, deny-paths protection, file guard paths, and skill scanner settings [console/src/api/modules/security.ts:117-230]().

Sources: [console/src/pages/Settings/Security/index.tsx:16-219](), [console/src/api/modules/security.ts:117-230]()

### 3.2 Tool Guard Tab
- `ToolGuardTab` renders the UI for enabling/disabling the tool guard engine, toggling sandbox mode, selecting guarded/denied tools, viewing and managing custom and builtin rules, and configuring shell evasion checks [console/src/pages/Settings/Security/components/ToolGuardTab.tsx:40-197]().
- Rule management includes enabling/disabling rules, marking auto-deny rules, adding, editing, deleting rules, and previewing rule details.

Sources: [console/src/pages/Settings/Security/components/ToolGuardTab.tsx:40-197]()

### 3.3 File Guard Section
- `FileGuardSection` UI allows enabling file guard, specifying protected paths, managing deny-paths protection, and displays sandbox status and compatibility.

Sources: [console/src/pages/Settings/Security/index.tsx:16-219]()

---

## Summary Diagrams: Natural Language to Code Entity Mappings

### Diagram A: Tool Guard & Decision Model Mapping

```mermaid
graph TD
    subgraph NL["Natural Language Concept"]
        NL_TG["Tool Guard Engine & Rules"]
        NL_SE["Shell Evasion Guardian"]
        NL_DM["Decision Model Gating"]
        NL_AF["Approval Flow & Policy"]
    end

    subgraph CES["Code Entity Space"]
        CE_Engine["ToolGuardEngine (src/qwenpaw/security/tool_guard/engine.py)"]
        CE_Shell["ShellEvasionGuardian (src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py)"]
        CE_Decision["assess_tool_call (src/qwenpaw/security/decision_model.py)"]
        CE_Tool["PolicyGuardedTool / GuardedFunctionTool (src/qwenpaw/governance/tool_adapter.py & src/qwenpaw/runtime/tool_guard.py)"]
    end

    NL_TG --> CE_Engine
    NL_SE --> CE_Shell
    NL_DM --> CE_Decision
    NL_AF --> CE_Tool
```
Sources: [src/qwenpaw/governance/tool_adapter.py:108-141](), [src/qwenpaw/runtime/tool_guard.py:13-182](), [src/qwenpaw/security/tool_guard/engine.py:59-123](), [src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py:1-194](), [src/qwenpaw/security/decision_model.py:1-177]()

---

### Diagram B: File Guard & UI Mapping

```mermaid
graph TD
    subgraph NL["Natural Language Concept"]
        NL_FG["File Guard Path Interception"]
        NL_UI["Security Settings Web UI"]
    end

    subgraph CES["Code Entity Space"]
        CE_Detect["detect_sensitive_paths & _normalize_path (src/qwenpaw/governance/detectors.py)"]
        CE_UI["SecurityPage & useSecurityPage (console/src/pages/Settings/Security/index.tsx)"]
        CE_API["securityApi (console/src/api/modules/security.ts)"]
    end

    NL_FG --> CE_Detect
    NL_UI --> CE_UI
    NL_UI --> CE_API
```
Sources: [console/src/api/modules/security.ts:117-230](), [console/src/pages/Settings/Security/index.tsx:16-219](), [src/qwenpaw/governance/detectors.py:58-178]()

---

## Summary

The Tool Guard, File Guard, and Decision Model subsystems provide a comprehensive defense layer against unsafe tool invocations and file access in QwenPaw. The Tool Guard engine orchestrates multiple guardians to detect dangerous commands, shell evasion patterns, and enforce both built-in and user-defined rules. The Decision Model integrates smart JEV assessments for soft-risk evaluations, while File Guard focuses on sensitive filesystem path protections. Together, these integrate tightly with tool wrappers that enforce runtime policies and sandboxing.

Administrators manage guard configurations, custom rules, decision models, and sandboxing modes through a rich React-based Security Settings UI in the Web Console, backed by REST APIs.

Sources:
[console/src/api/modules/security.ts:3-230](),
[console/src/pages/Settings/Security/index.tsx:16-219](),
[console/src/pages/Settings/Security/components/ToolGuardTab.tsx:40-197](),
[src/qwenpaw/security/tool_guard/engine.py:59-201](),
[src/qwenpaw/security/tool_guard/guardians/shell_evasion_guardian.py:1-194](),
[src/qwenpaw/security/decision_model.py:1-177](),
[src/qwenpaw/governance/detectors.py:58-178](),
[src/qwenpaw/security/tool_guard/guardians/file_guardian.py:1-204](),
[src/qwenpaw/governance/tool_adapter.py:62-141](),
[src/qwenpaw/runtime/tool_guard.py:13-182]()

---

# Page: Skill Scanner & Secret Store

# Skill Scanner & Secret Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/modules/skill.ts](console/src/api/modules/skill.ts)
- [console/src/api/types/skill.ts](console/src/api/types/skill.ts)
- [console/src/pages/Agent/Skills/components/ImportHubModal.module.less](console/src/pages/Agent/Skills/components/ImportHubModal.module.less)
- [console/src/pages/Agent/Skills/components/ImportHubModal.tsx](console/src/pages/Agent/Skills/components/ImportHubModal.tsx)
- [console/src/pages/Agent/Skills/components/SkillCard.tsx](console/src/pages/Agent/Skills/components/SkillCard.tsx)
- [console/src/pages/Agent/Skills/components/index.ts](console/src/pages/Agent/Skills/components/index.ts)
- [console/src/pages/Agent/Skills/index.module.less](console/src/pages/Agent/Skills/index.module.less)
- [console/src/pages/Agent/Skills/index.tsx](console/src/pages/Agent/Skills/index.tsx)
- [console/src/pages/Agent/Skills/useSkills.ts](console/src/pages/Agent/Skills/useSkills.ts)
- [console/src/pages/Settings/SkillPool/index.tsx](console/src/pages/Settings/SkillPool/index.tsx)
- [console/src/pages/Settings/SkillPool/useSkillPool.tsx](console/src/pages/Settings/SkillPool/useSkillPool.tsx)
- [console/src/styles/layout.css](console/src/styles/layout.css)
- [src/qwenpaw/agents/skill_system/__init__.py](src/qwenpaw/agents/skill_system/__init__.py)
- [src/qwenpaw/agents/skill_system/hub.py](src/qwenpaw/agents/skill_system/hub.py)
- [src/qwenpaw/agents/skill_system/pool_service.py](src/qwenpaw/agents/skill_system/pool_service.py)
- [src/qwenpaw/agents/skill_system/registry.py](src/qwenpaw/agents/skill_system/registry.py)
- [src/qwenpaw/agents/skill_system/store.py](src/qwenpaw/agents/skill_system/store.py)
- [src/qwenpaw/agents/skill_system/workspace_service.py](src/qwenpaw/agents/skill_system/workspace_service.py)
- [src/qwenpaw/app/routers/skills.py](src/qwenpaw/app/routers/skills.py)
- [src/qwenpaw/browser/execution/subprocess_plane.py](src/qwenpaw/browser/execution/subprocess_plane.py)
- [src/qwenpaw/market/providers/clawhub.py](src/qwenpaw/market/providers/clawhub.py)
- [src/qwenpaw/providers/context_windows.py](src/qwenpaw/providers/context_windows.py)
- [src/qwenpaw/providers/data/model_capabilities.json](src/qwenpaw/providers/data/model_capabilities.json)
- [src/qwenpaw/providers/provider_catalog.py](src/qwenpaw/providers/provider_catalog.py)
- [src/qwenpaw/providers/provider_discovery_policy.py](src/qwenpaw/providers/provider_discovery_policy.py)
- [src/qwenpaw/providers/provider_manager_persistence.py](src/qwenpaw/providers/provider_manager_persistence.py)
- [src/qwenpaw/providers/typesafe_provider.py](src/qwenpaw/providers/typesafe_provider.py)
- [src/qwenpaw/security/decision_model.py](src/qwenpaw/security/decision_model.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/agents/skill_system/test_hub.py](tests/unit/agents/skill_system/test_hub.py)
- [tests/unit/agents/skill_system/test_pool_skill_lifecycle.py](tests/unit/agents/skill_system/test_pool_skill_lifecycle.py)
- [tests/unit/agents/skill_system/test_store_gap_paths.py](tests/unit/agents/skill_system/test_store_gap_paths.py)
- [tests/unit/app/routers/test_skills_router_mutations.py](tests/unit/app/routers/test_skills_router_mutations.py)
- [tests/unit/app/routers/test_skills_router_pool_ops.py](tests/unit/app/routers/test_skills_router_pool_ops.py)
- [tests/unit/channels/test_xiaoyi.py](tests/unit/channels/test_xiaoyi.py)
- [tests/unit/governance/test_decision_model_tool_gate.py](tests/unit/governance/test_decision_model_tool_gate.py)
- [tests/unit/providers/test_context_windows.py](tests/unit/providers/test_context_windows.py)
- [tests/unit/providers/test_kimi_provider.py](tests/unit/providers/test_kimi_provider.py)
- [tests/unit/providers/test_model_catalog.py](tests/unit/providers/test_model_catalog.py)
- [tests/unit/providers/test_typesafe_evaluation.py](tests/unit/providers/test_typesafe_evaluation.py)
- [tests/unit/security/test_decision_model.py](tests/unit/security/test_decision_model.py)

</details>



## Purpose and Scope

The QwenPaw security subsystem includes two critical components: the **Skill Scanner** and the **Secret Store**. These components enhance the platform’s security posture by auditing skill code before execution and securing sensitive API keys and environment variables on disk with strong symmetric encryption.

This page details their implementation, data flow, configuration, and how they interoperate within the system.

---

## Skill Scanner

The **Skill Scanner** acts as a security gatekeeper that scans skill code for potentially malicious content before skills can be enabled or used by an agent. It can block or warn on risky code, or be fully disabled depending on administrator preferences.

### Scanner Modes

The Skill Scanner supports three operational modes configurable globally through the Console at **Settings → Security**:

- **Block**
  Any skill with high-severity scan findings is prevented from being installed or enabled. The API returns an HTTP 422 (`security_scan_failed`) error in this scenario.

- **Warn**
  Skills with issues are allowed but flagged. The user or administrator is shown warnings in the UI via modals, and scan alerts are logged.

- **Off**
  Scanning is completely disabled and skills are accepted uninspected.

These modes enable flexible security policies balancing ease of use with risk appetite.

### Implementation and Static Analysis

The backend Skill Router intercepts skill creation and upload API calls to invoke the scanner before persisting skill code. Specifically, this applies to the `POST /skills` endpoint `[src/qwenpaw/app/routers/skills.py:212-223]()` and the skill upload endpoint.

The scanner analyzes skill source code to detect:

- **Dangerous Python imports:** usage of sensitive or unauthorized libraries.
- **Hardcoded secrets or tokens:** API keys, credentials, sensitive strings.
- **Prompt injection vectors:** code patterns that expose or manipulate LLM system prompts.

If the scan discovers any critical or high findings:

- In **Block** mode, the creation/import is rejected with a detailed scan error response `[src/qwenpaw/app/routers/skills.py:209-225]()`.
- In **Warn** mode, the skill is accepted but warnings are surfaced to the user.

Content hashing is used to whitelist previously approved skill contents (`[src/qwenpaw/agents/skill_system/store.py:7-32]()`), avoiding repeated scans for unchanged code. Updates to skill content automatically invalidate the whitelist to enforce rescanning.

### Data Flow: Skill Security Lifecycle

The following sequence diagram illustrates the flow from frontend skill management through backend scanning and storage, integrating UI components, API calls, scanner behavior, and persistence:

```mermaid
sequenceDiagram
    participant UI as "SkillsPage [console/src/pages/Agent/Skills/index.tsx:26]"
    participant Card as "SkillCard [console/src/pages/Agent/Skills/components/SkillCard.tsx:24]"
    participant Router as "skills_router [src/qwenpaw/app/routers/skills.py:76]"
    participant SkillAPI as "skillApi [console/src/api/modules/skill.ts:127]"
    participant Service as "SkillPoolService [src/qwenpaw/agents/skill_system/pool_service.py:135]"
    participant Scanner as "scan_skill_dir_or_raise [src/qwenpaw/agents/skill_system/pool_service.py:53]"

    Note over UI: "User views skill list and metadata"
    UI->>Card: "Render skill metadata and status"
    Card->>SkillAPI: "listSkills(agentId) [console/src/api/modules/skill.ts:128]"
    SkillAPI->>Router: "GET /skills?agent={id}"
    Router->>Service: "list_all_skills()"

    Note over Card: "User creates or uploads a skill"
    UI->>SkillAPI: "createSkill(name, content, ...) [console/src/api/modules/skill.ts:212]"
    SkillAPI->>Router: "POST /skills (skill content)"
    Router->>Service: "create_skill(name, content, ...)"
    Service->>Scanner: "scan_skill_dir_or_raise(staged_dir)"

    alt "Scan Fails with High Severity"
        Scanner-->>Service: "Raise SkillScanError"
        Service-->>Router: "Propagate SkillScanError"
        Router-->>UI: "422 security_scan_failed [src/qwenpaw/app/routers/skills.py:209]"
        Note over UI: "Show scan error modal [console/src/pages/Agent/Skills/useSkills.ts:117]"
    else "Scan Passes"
        Scanner->>Service: "Validation successful"
        Service->>Service: "Persist skill to skill_pool"
        Service-->>Router: "Skill created/uploaded"
        Router-->>UI: "200 OK (Created)"
    end
```

Sources: [src/qwenpaw/app/routers/skills.py:76-225](), [console/src/api/modules/skill.ts:127-140,212-222](), [console/src/pages/Agent/Skills/useSkills.ts:117-126](), [console/src/pages/Agent/Skills/index.tsx:26](), [console/src/pages/Agent/Skills/components/SkillCard.tsx:24](), [src/qwenpaw/agents/skill_system/pool_service.py:53-135]()

---

## Secret Store

The **Secret Store** handles the secure storage of API keys and environment variables needed by LLM providers and other integrated services. It transparently encrypts secrets on disk, ensuring sensitive credentials are never stored in plaintext.

### Encryption Implementation

Backend stores for environment variables (`envs.json`) and provider configuration utilize **Fernet symmetric encryption** (AES-128-CBC with HMAC-SHA256 for integrity) backed by master keys stored securely under `SECRET_DIR`.

- Encrypted secrets are distinguished to prevent legacy plaintext processing.
- On first decrypt access, stored secrets are transparently migrated to encrypted form.
- Directory and file permissions are strictly enforced (e.g., `0700` for secret directories and `0600` for key/env files) as validated in backup-restore workflows `[tests/unit/backup/test_restore_permissions.py:29-51]()`.

### Environment Variables & API Key Lifecycle

- When users add or modify secrets for providers and environments in the Console or via API, these values pass through the Secret Store encryption layer.
- During runtime, the system decrypts secrets on-demand, providing cleartext only in memory for tool or MCP client invocation.
- The Secret Store protects credentials both at rest and during their operational lifecycle without exposing cleartext on disk.

### Secret Store Entity Mapping

The diagram below shows the relationship between frontend environment configuration components, backend secret management classes, and encryption layers:

```mermaid
classDiagram
    direction LR
    class ProviderManager {
        <<src/qwenpaw/providers/provider_manager_persistence.py>>
        +get_provider(provider_id)
        +decrypt_dict_fields(dict)
    }
    class EnvStore {
        <<src/qwenpaw/envs/store.py>>
        +encrypt_value(value)
        +decrypt_value(value)
    }
    class SecretStore {
        <<src/qwenpaw/agents/skill_system/store.py>>
        +encrypt_dict_fields(dict)
        +decrypt_dict_fields(dict)
    }
    class EnvironmentsPage {
        <<console/src/pages/Settings/Environments/index.tsx>>
        +handleSaveEnv()
    }

    EnvironmentsPage ..> EnvStore : "Persists keys and variables"
    EnvStore ..> SecretStore : "Uses Fernet encryption for secrets"
    ProviderManager ..> SecretStore : "Transparent encryption/decryption"
```

Sources: [src/qwenpaw/agents/skill_system/store.py:1-32](), [console/src/pages/Settings/Environments/index.tsx:1](), [tests/unit/backup/test_restore_permissions.py:29-51]()

---

## Security Configuration & Protection Comparison

### Integration in QwenPaw Console

- The **Skill Scanner** controls are exposed in **Settings → Security**, with options to set scan mode and review scan results on existing skills.
- The **Secret Store** works transparently behind the scenes, encrypting API keys and environment variables configured via the Environment settings UI or API.

### Protection Layer Feature Summary

| Feature           | Skill Scanner                                 | Secret Store                          | Tool Guard                                            |
|-------------------|---------------------------------------------|-------------------------------------|------------------------------------------------------|
| **Primary Target** | Python skill code before enabling            | API keys and environment variables  | Shell command parameters and tool invocations        |
| **Enforcement**   | Block / Warn / Off                           | Fernet encryption (AES-128 + HMAC)  | Rule-based allow / deny / ask on dangerous commands  |
| **Backend Service**| `scan_skill_dir_or_raise`                    | `EnvStore` / `SecretStore`           | `ResourceGovernor` and `GovernancePolicy`            |
| **Verification**  | Content hash, static analyzer                 | Transparent encrypt/decrypt         | Regular expression matching and shell evasion checks |

This layered design ensures multiple aspects of code and credentials security are enforced coherently within QwenPaw.

Sources: [src/qwenpaw/app/routers/skills.py:209-225](), [console/src/pages/Agent/Skills/useSkills.ts:117-126](), [src/qwenpaw/agents/skill_system/pool_service.py:53-135]()

---

## Summary

The **Skill Scanner** secures the code executed by agents by analyzing skill content for malicious or unsafe patterns, enforceable via configurable modes (Block/Warn/Off). The **Secret Store** safeguards sensitive API credentials and environment variables by AES encryption with transparent management, critical for secrets lifecycle security.

These components integrate tightly with the agent skill management UI and provider configuration stack, providing an extensible foundation for secure skill execution and secrets management in QwenPaw.

---

## Additional Diagrams Bridging Natural Language Concepts to Code Entities

### Diagram 1: From Skill Management UI to Security Middleware

```mermaid
graph TD
    SkillsPage["SkillsPage UI<br/>[console/src/pages/Agent/Skills/index.tsx:26]"]
    SkillCard["SkillCard Component<br/>[console/src/pages/Agent/Skills/components/SkillCard.tsx:24]"]
    SkillAPI["Skill API<br/>[console/src/api/modules/skill.ts:127]"]
    SkillRouter["Skill Router<br/>[src/qwenpaw/app/routers/skills.py:76]"]
    SkillPoolService["SkillPoolService<br/>[src/qwenpaw/agents/skill_system/pool_service.py:135]"]
    SkillStore["SkillStore Persistence<br/>[src/qwenpaw/agents/skill_system/store.py:1]"]
    SkillScanner["scan_skill_dir_or_raise<br/>[src/qwenpaw/agents/skill_system/pool_service.py:53]"]

    SkillsPage --> SkillCard
    SkillCard --> SkillAPI
    SkillAPI -- "POST /skills" --> SkillRouter
    SkillRouter --> SkillPoolService
    SkillPoolService -- "create_skill()" --> SkillScanner
    SkillScanner -- "scan_skill_dir_or_raise()" --> SkillPoolService
    SkillPoolService --> SkillStore
```

Sources: [console/src/pages/Agent/Skills/index.tsx:26](), [console/src/pages/Agent/Skills/components/SkillCard.tsx:24](), [console/src/api/modules/skill.ts:127-140,212-222](), [src/qwenpaw/app/routers/skills.py:76](), [src/qwenpaw/agents/skill_system/pool_service.py:53-135](), [src/qwenpaw/agents/skill_system/store.py:1-32]()

### Diagram 2: Secret Store Integration Chain

```mermaid
graph TD
    EnvironmentsPage["EnvironmentsPage UI<br/>[console/src/pages/Settings/Environments/index.tsx:1]"]
    EnvStore["EnvStore Service<br/>[src/qwenpaw/envs/store.py:1]"]
    SecretStore["SecretStore Encryption<br/>[src/qwenpaw/agents/skill_system/store.py:1]"]
    ProviderManager["ProviderManager Service<br/>[src/qwenpaw/providers/provider_manager_persistence.py:1]"]

    EnvironmentsPage -- "Save Env Vars" --> EnvStore
    EnvStore -- "encrypt_value()" --> SecretStore
    ProviderManager -- "decrypt_dict_fields()" --> SecretStore
```

Sources: [console/src/pages/Settings/Environments/index.tsx:1](), [src/qwenpaw/agents/skill_system/store.py:1-32]()

---

# Page: Sandbox & Resource Governance

# Sandbox & Resource Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/cleanup_windows_sandbox.py](scripts/cleanup_windows_sandbox.py)
- [src/qwenpaw/app/workspace/local_workspace.py](src/qwenpaw/app/workspace/local_workspace.py)
- [src/qwenpaw/governance/__init__.py](src/qwenpaw/governance/__init__.py)
- [src/qwenpaw/governance/audit.py](src/qwenpaw/governance/audit.py)
- [src/qwenpaw/governance/policy.py](src/qwenpaw/governance/policy.py)
- [src/qwenpaw/governance/resource_governor.py](src/qwenpaw/governance/resource_governor.py)
- [src/qwenpaw/governance/tool_registry.py](src/qwenpaw/governance/tool_registry.py)
- [src/qwenpaw/runtime/tool_registry.py](src/qwenpaw/runtime/tool_registry.py)
- [src/qwenpaw/sandbox/__init__.py](src/qwenpaw/sandbox/__init__.py)
- [src/qwenpaw/sandbox/bubblewrap_sandbox.py](src/qwenpaw/sandbox/bubblewrap_sandbox.py)
- [src/qwenpaw/sandbox/config.py](src/qwenpaw/sandbox/config.py)
- [src/qwenpaw/sandbox/linux_sandbox.py](src/qwenpaw/sandbox/linux_sandbox.py)
- [src/qwenpaw/sandbox/local_sandbox.py](src/qwenpaw/sandbox/local_sandbox.py)
- [src/qwenpaw/sandbox/macos_sandbox.py](src/qwenpaw/sandbox/macos_sandbox.py)
- [src/qwenpaw/sandbox/windows_appcontainer_sandbox.py](src/qwenpaw/sandbox/windows_appcontainer_sandbox.py)
- [src/qwenpaw/sandbox/windows_elevated_sandbox.py](src/qwenpaw/sandbox/windows_elevated_sandbox.py)
- [src/qwenpaw/sandbox/windows_unelevated_sandbox.py](src/qwenpaw/sandbox/windows_unelevated_sandbox.py)
- [src/qwenpaw/security/tool_guard/utils.py](src/qwenpaw/security/tool_guard/utils.py)
- [tests/unit/governance/test_policy.py](tests/unit/governance/test_policy.py)
- [tests/unit/governance/test_unified_tool_registration.py](tests/unit/governance/test_unified_tool_registration.py)
- [tests/unit/sandbox/test_bubblewrap_sandbox.py](tests/unit/sandbox/test_bubblewrap_sandbox.py)
- [tests/unit/sandbox/test_config.py](tests/unit/sandbox/test_config.py)
- [tests/unit/sandbox/test_linux_sandbox.py](tests/unit/sandbox/test_linux_sandbox.py)
- [tests/unit/sandbox/test_unenforced_config.py](tests/unit/sandbox/test_unenforced_config.py)
- [website/public/docs/mcp.en.md](website/public/docs/mcp.en.md)
- [website/public/docs/mcp.zh.md](website/public/docs/mcp.zh.md)
- [website/public/docs/security.en.md](website/public/docs/security.en.md)
- [website/public/docs/security.zh.md](website/public/docs/security.zh.md)

</details>



## Purpose & Scope
This page provides full technical documentation for QwenPaw's sandbox and resource governance subsystem. It covers OS-level process isolation via platform-specific sandboxes (bubblewrap on Linux, macOS Seatbelt, Windows AppContainer/Job Objects), `GovernancePolicy` rule matching, `ResourceGovernor` evaluation, `PolicyGuardedTool` integration, audit logging, approvals, and unenforced configuration reporting.

Sources: `[src/qwenpaw/governance/policy.py:1-12]`, `[src/qwenpaw/governance/resource_governor.py:44-56]`, `[src/qwenpaw/sandbox/config.py:1-39]`

---

## Architecture Overview

QwenPaw implements a multi-layer security architecture to ensure that agent-driven code execution and tool usage remain within safe boundaries. The governance subsystem sits directly between the agent's intent (tool invocation) and the actual environment execution. Every tool call must pass through `ResourceGovernor` `[src/qwenpaw/governance/resource_governor.py:44-56]()` before reaching the runtime environment, enforced via `PolicyGuardedTool` wrappers.

### Governance & Execution Flow

**Diagram: Tool Call Governance Pipeline**
```mermaid
sequenceDiagram
    participant Agent as "QwenPawAgent"
    participant GuardedTool as "PolicyGuardedTool"
    participant Governor as "ResourceGovernor"
    participant Policy as "GovernancePolicy"
    participant Detectors as "DeepScanDetectors"
    participant Sandbox as "SandboxBackend"
    participant Kernel as "OSKernel"

    Governor->>Governor: "start()"
    Note over Governor: "Probe SandboxSupport via probe_sandbox_support()"
    Agent->>GuardedTool: "__call__(params)"
    GuardedTool->>GuardedTool: "_build_tc_spec()"
    GuardedTool->>Governor: "assert_policy(ToolCallSpec)"
    Governor->>Policy: "evaluate(tc_spec)"
    Note over Policy: "Phase 1: Deep Security Scan"
    Policy->>Detectors: "run_deep_scan(target, raw_params)"
    Note over Policy: "Phase 2: Rule Evaluation (builtin_rules + user_rules)"
    Policy-->>Governor: "GovernanceDecision (ALLOW/ASK/SANDBOX_FALLBACK)"
    
    alt "action == SANDBOX_FALLBACK"
        Governor->>Governor: "compile_sandbox_config(tc_spec)"
        Governor-->>GuardedTool: "Decision with SandboxConfig"
    else "action == ASK"
        Governor-->>GuardedTool: "Decision (Requires User Approval)"
    end

    GuardedTool->>Sandbox: "execute(cmd, SandboxConfig)"
    Note over Sandbox: "Bubblewrap / Seatbelt / AppContainer / Landlock"
    Sandbox->>Kernel: "execve() with isolated namespaces/tokens"
    Kernel-->>Sandbox: "process output"
    Sandbox-->>GuardedTool: "ExecutionResult"
    GuardedTool->>Governor: "audit(tc_spec, decision)"
```
Sources: `[src/qwenpaw/governance/resource_governor.py:171-182]`, `[src/qwenpaw/governance/policy.py:39-63]`

---

## Resource Governance

The `ResourceGovernor` `[src/qwenpaw/governance/resource_governor.py:44-56]()` is the central authority for policy enforcement and audit logging. It ensures that sensitive resources (such as `.ssh` directories or `.env` credential files) are protected and high-risk tool parameters are constrained.

### Key Classes and Data Entities

| Code Entity | Role / Responsibility |
|:---|:---|
| `ResourceGovernor` | Orchestrates policy loading, evaluation, audit logging, and sandbox configuration compilation. `[src/qwenpaw/governance/resource_governor.py:44-56]()` |
| `GovernancePolicy` | Maintains two layers of rules: `builtin_rules` (system protection) and `user_rules` (user-approved). `[src/qwenpaw/governance/policy.py:2-12]()` |
| `ToolCallSpec` | Encapsulates tool invocation metadata: `tool_name`, `target` (e.g., file path or shell cmd), `agent_id`, and `session_id`. `[src/qwenpaw/governance/policy.py:70-94]()` |
| `GovernanceDecision` | The result of an evaluation containing a `GovernanceAction`, `reason`, optional `SandboxConfig`, and `source`. `[src/qwenpaw/governance/policy.py:48-68]()` |
| `ToolRegistry` | Single source of truth for tool metadata, mapping Python function names to PascalCase policy names and defining sandbox requirements. `[src/qwenpaw/governance/tool_registry.py:27-44]()` |
| `AuditLog` | A SQLite-backed persistent record of every governance decision and execution outcome. |
| `GovernanceRule` | Unified policy rule using glob patterns (e.g., `Bash(git *)`) to match tool calls against targets. `[src/qwenpaw/governance/policy.py:97-130]()` |

Sources: `[src/qwenpaw/governance/resource_governor.py:44-89]`, `[src/qwenpaw/governance/policy.py:48-130]`, `[src/qwenpaw/governance/tool_registry.py:27-44]`

### Policy Evaluation Logic & Unenforced Constraint Reporting
The evaluation pipeline follows a rigorous order of checks:
1. **Phase 1: Deep Security Scan**: The deep scan detects sensitive paths, dangerous patterns (regex signatures), and shell evasions.
2. **Phase 2: Rule Evaluation**: Matches the `ToolCallSpec` against `builtin_rules` first, followed by `user_rules` `[src/qwenpaw/governance/policy.py:4-11]()`.
3. **Rule Generalization**: Smart generalization occurs upon user approval (e.g., generalizing a specific command to `git *`), while high-risk commands remain exact `[src/qwenpaw/governance/policy.py:10-12]()`.
4. **Global Fallback**: If no rules match, shell-type tools fall back to `SANDBOX_FALLBACK`, while explicit-resource tools default to `ASK` or `DENY` based on system configuration `[src/qwenpaw/governance/policy.py:39-63]()`.

Additionally, to prevent silent drops of requested security settings (such as unsupported memory constraints or partial network allowlists on certain backends), QwenPaw uses `report_unenforced_config` to log warnings or debug reports when constraints requested by `SandboxConfig` cannot be applied by a specific backend implementation `[tests/unit/sandbox/test_unenforced_config.py:3-10]()`.

Sources: `[src/qwenpaw/governance/policy.py:2-63]`, `[tests/unit/sandbox/test_unenforced_config.py:3-35]`, `[src/qwenpaw/sandbox/local_sandbox.py:101-124]`

---

## OS-Level Sandboxing

When a decision requires isolation, QwenPaw utilizes platform-specific sandbox backends inheriting from `LocalSandbox` `[src/qwenpaw/sandbox/local_sandbox.py:101-115]()`. The `ResourceGovernor` probes platform support during its `start()` lifecycle hook `[src/qwenpaw/governance/resource_governor.py:171-182]()`.

### Sandbox Implementation Matrix

| Platform | Backend Name | Code Entity | Isolation Mechanism |
|:---|:---|:---|:---|
| **Linux** | Bubblewrap | `BubblewrapSandbox` | Preferred. Uses Linux namespaces (mount, PID, network). `[src/qwenpaw/sandbox/bubblewrap_sandbox.py:54-68]()` |
| **Linux** | Landlock | `LinuxSandbox` | Fallback. Landlock LSM for path-based access control. `[src/qwenpaw/sandbox/config.py:58-74]()` |
| **macOS** | Seatbelt | `MacOSSandbox` | `sandbox-exec` with dynamically generated security profiles. `[src/qwenpaw/sandbox/config.py:58-74]()` |
| **Windows** | AppContainer | `WindowsAppContainerSandbox` | Used when `allow_read_all=False`. Native AppContainer isolation. `[src/qwenpaw/sandbox/windows_appcontainer_sandbox.py:2-10]()` |
| **Windows** | Elevated Sandbox | `WindowsElevatedSandbox` | Used with admin privileges (`WRITE_RESTRICTED` token + dedicated user). `[src/qwenpaw/sandbox/windows_elevated_sandbox.py:8-10]()` |
| **Windows** | Unelevated Sandbox | `WindowsUnelevatedSandbox` | Used without admin (`WRITE_RESTRICTED` token + capability SID). `[src/qwenpaw/sandbox/windows_unelevated_sandbox.py:8-12]()` |

Sources: `[src/qwenpaw/sandbox/config.py:9-27]`, `[src/qwenpaw/sandbox/bubblewrap_sandbox.py:54-68]`, `[src/qwenpaw/sandbox/windows_unelevated_sandbox.py:8-12]`

### Sandbox Capability Probing

**Diagram: Sandbox Probing & Configuration Flow**
```mermaid
graph TD
    subgraph "GovernanceRuntime"
        GovernorStart["ResourceGovernor.start()"]
        GovernorUsable["ResourceGovernor.sandbox_usable()"]
    end

    subgraph "SandboxConfigAndProbing"
        ProbeSupport["probe_sandbox_support()"]
        ProbeLinux["_probe_linux_landlock()"]
        ProbeMac["_probe_macos_seatbelt()"]
        ProbeWin["_probe_windows()"]
        GlobalSwitch["load_config().security.sandbox_enabled"]
    end

    GovernorStart --> ProbeSupport
    ProbeSupport --> ProbeLinux
    ProbeSupport --> ProbeMac
    ProbeSupport --> ProbeWin
    GovernorUsable -->|ValidatesGlobalSwitch| GlobalSwitch
```
Sources: `[src/qwenpaw/sandbox/config.py:190-210]`, `[src/qwenpaw/governance/resource_governor.py:109-143]`, `[src/qwenpaw/governance/resource_governor.py:171-182]`

---

## Governance Integration Pipeline (`PolicyGuardedTool`) & Approval Service

Governance is tightly coupled to tool execution through `PolicyGuardedTool` and the approval service workflow. This ensures that tool execution parameters are verified, sanitized, and explicitly approved when policies demand human intervention.

### `PolicyGuardedTool` Mechanics

`PolicyGuardedTool` dynamically subclasses `agentscope.tool.FunctionTool` and overrides critical execution hooks:
- `__new__`: Dynamically constructs the guarded class variant embedding initialization, metadata attributes, permission checking, and execution interception.
- `_policy_tool_init`: Attaches the `ResourceGovernor` instance, request context, and policy lookup identifiers.
- `check_permissions`: Evaluates the tool invocation against the active `GovernancePolicy` via `assert_policy()`.
- `__call__`: Intercepts execution to handle sandbox setup, execution result capture, and policy violation retry logic.

When a decision evaluates to `ASK`, the request is routed through the approval service, pausing execution until a user grants or denies authorization via the frontend console.

Sources: `[src/qwenpaw/governance/resource_governor.py:44-56]`, `[src/qwenpaw/governance/policy.py:39-68]`

---

## Audit Logging

The `AuditLog` records every tool invocation and policy decision into a SQLite database (`audit.db`). This provides an auditable history of agent actions, detailing whether a call was allowed by built-in rules, user rules, or required manual approval.

### Audit Data Flow
1. The `ResourceGovernor` receives a tool call, evaluates it, and invokes `audit(tool_call, decision)`.
2. `AuditLog.record()` writes the structured entry into the SQLite backend under thread-safe connection locks.
3. Audit records track the decision `source` (e.g., `"builtin_rules"`, `"user_rules"`, `"shell_evasion_checks"`, `"sensitive_paths"`, or `"sandbox"`) to provide complete transparency for security analysis `[src/qwenpaw/governance/policy.py:53-63]()`.

Sources: `[src/qwenpaw/governance/policy.py:48-64]`, `[tests/unit/governance/test_policy.py:53-134]`

---

## Natural Language to Code Entity Bridging Diagrams

### Diagram 1: Natural Language Tool Call → Governance Subsystem Code

```mermaid
graph LR
    NL["NaturalLanguageToolInvocation"]
    Agent["QwenPawAgent"]
    PGT["PolicyGuardedTool"]
    Gov["ResourceGovernor"]
    Policy["GovernancePolicy"]
    Audit["AuditLog"]
    Sandbox["SandboxBackend"]

    NL --> Agent
    Agent --> PGT
    PGT --> Gov
    Gov --> Policy
    Gov --> Audit
    Gov --> Sandbox
```
- `QwenPawAgent` makes tool calls wrapped by `PolicyGuardedTool`.
- `PolicyGuardedTool` consults `ResourceGovernor` `[src/qwenpaw/governance/resource_governor.py:44-56]()` to enforce `GovernancePolicy`, logs to `AuditLog`, and invokes sandboxed execution if needed.
- Sandbox backends (such as `BubblewrapSandbox` or `LocalSandbox`) provide OS-level isolation `[src/qwenpaw/sandbox/local_sandbox.py:101-115]()`, `[src/qwenpaw/sandbox/bubblewrap_sandbox.py:54-68]()`.

Sources: `[src/qwenpaw/governance/resource_governor.py:44-56]`, `[src/qwenpaw/sandbox/local_sandbox.py:101-115]`, `[src/qwenpaw/sandbox/bubblewrap_sandbox.py:54-68]`

### Diagram 2: GovernancePolicy Evaluation Layers

```mermaid
graph TD
    TC["ToolCallSpec"]
    Phase1["Phase1_DeepScanDetectors"]
    Phase2Builtin["Phase2_BuiltinRules"]
    Phase2User["Phase2_UserRules"]
    Fallback["Phase3_GlobalFallback"]
    Decision["GovernanceDecision"]

    TC --> Phase1
    Phase1 -->|NoFindings| Phase2Builtin
    Phase2Builtin -->|NoMatch| Phase2User
    Phase2User -->|NoMatch| Fallback
    Fallback --> Decision
    Phase1 -->|Findings| Decision
    Phase2Builtin -->|Match| Decision
    Phase2User -->|Match| Decision
```

Layers of evaluation in `GovernancePolicy` `[src/qwenpaw/governance/policy.py:2-63]()`: starting from deep scanning with detectors for unsafe patterns, then built-in static protection rules, followed by user configured rules, falling back to global defaults. Each layer can yield a `GovernanceDecision` that includes allow, deny, ask, or sandbox fallback actions.

Sources: `[src/qwenpaw/governance/policy.py:2-63]`

---

# Page: Infrastructure & DevOps

# Infrastructure & DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/e2e-release-gate-manifest.md](.github/ci/e2e-release-gate-manifest.md)
- [.github/ci/e2e-release-gate-tests.txt](.github/ci/e2e-release-gate-tests.txt)
- [.github/ci/e2e-release-watch-tests.txt](.github/ci/e2e-release-watch-tests.txt)
- [.github/workflows/_e2e-job.yml](.github/workflows/_e2e-job.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/fork-verify.yml](.github/workflows/fork-verify.yml)
- [.github/workflows/full-tests-nightly.yml](.github/workflows/full-tests-nightly.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/release-verify.yml](.github/workflows/release-verify.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [deploy/Dockerfile](deploy/Dockerfile)
- [deploy/entrypoint.sh](deploy/entrypoint.sh)
- [scripts/docker_build.sh](scripts/docker_build.sh)
- [tests/integration/README.md](tests/integration/README.md)
- [tests/integration/README_zh.md](tests/integration/README_zh.md)
- [tests/unit/agents/skill_system/test_hub_helpers.py](tests/unit/agents/skill_system/test_hub_helpers.py)
- [tests/unit/deploy/test_python_runtime.py](tests/unit/deploy/test_python_runtime.py)

</details>



The QwenPaw infrastructure provides portability and developer velocity, using robust installation scripts, multi-stage Docker builds, and automated CI/CD pipelines. The system supports diverse deployment targets including local environments (Linux/macOS/Windows), containerized clouds, and standalone desktop applications.

For deep technical details, see the child pages:
- [Docker Deployment](#9.1) — Multi-stage Dockerfile, supervisord config, volume layout, env vars, entrypoint script, dependency maintenance docs.
- [CI/CD & Testing](#9.2) — GitHub Actions workflows, packaging scripts, unit/contract/integration test structure, channel contract tests.
- [Backup & Restore](#9.3) — Snapshot lifecycle, backup zip contents, SQLite snapshots, safe-swap atomic restore, checkpoints, Backup settings UI.

### Deployment Overview
*   **Installation Scripts**: Automated `uv`-based installers and build wrappers for cross-platform local and container setup [scripts/docker_build.sh:1-40](), along with packaging scripts.
*   **Docker**: A production-ready container image defined in `deploy/Dockerfile` with pre-configured dependencies like Chromium and Xvfb for headless browser operations [deploy/Dockerfile:1-161]().
*   **CI/CD**: GitHub Actions workflows for automated testing, release orchestration (`.github/workflows/release.yml`), and multi-registry image publishing [.github/workflows/docker-release.yml:1-110](), [.github/workflows/publish-pypi.yml:1-117]().
*   **Backup & Restore**: A snapshot system for preserving workspaces, configurations, and encrypted secrets via atomic operations `[src/qwenpaw/backup/_ops/restore.py:60-68]()`.

### DevOps Entity Mapping
```mermaid
graph "DevOpsTopology" {
    subgraph "Build_and_Package"
        Dockerfile["deploy/Dockerfile"]
        docker_build["scripts/docker_build.sh"]
        release_verify[".github/workflows/release-verify.yml"]
        docker_release[".github/workflows/docker-release.yml"]
    end

    subgraph "Runtime_Control"
        entrypoint["deploy/entrypoint.sh"]
        supervisord_conf["deploy/config/supervisord.conf.template"]
        app_bootstrap["src/qwenpaw/app/_app.py"]
    end

    subgraph "Verification_Space"
        tests_yml[".github/workflows/tests.yml"]
        full_tests_nightly[".github/workflows/full-tests-nightly.yml"]
        restore_op["src/qwenpaw/backup/_ops/restore.py"]
    end

    Dockerfile --> supervisord_conf
    docker_build --> Dockerfile
    entrypoint --> supervisord_conf
    app_bootstrap --> restore_op
    tests_yml --> full_tests_nightly
}
```
Sources: [deploy/Dockerfile:1-161](), [scripts/docker_build.sh:1-40](), [src/qwenpaw/app/_app.py:1-92](), [src/qwenpaw/backup/_ops/restore.py:60-68](), [.github/workflows/tests.yml:1-174](), [.github/workflows/full-tests-nightly.yml:1-184]()

---

## Docker Deployment

The QwenPaw Docker environment is a multi-stage build that encapsulates both the React frontend and the FastAPI backend. It handles headless browser operations for web-based skills using Playwright and Chromium.

For details, see [Docker Deployment](#9.1).

### Key Components
*   **Multi-stage Build**: The first stage builds the console frontend using Node.js [deploy/Dockerfile:9-13](), while the second stage prepares a standalone Python runtime, system dependencies, and Chromium sandbox [deploy/Dockerfile:20-104]().
*   **Process Management**: Uses `supervisord` via templates configured in entrypoints to manage runtime services [deploy/config/supervisord.conf.template](), [deploy/entrypoint.sh:52-55]().
*   **Environment Configuration**: Supports filtering messaging channels via `QWENPAW_DISABLED_CHANNELS` and `QWENPAW_ENABLED_CHANNELS` [deploy/Dockerfile:46-49]().
*   **Auto-Initialization**: The `entrypoint.sh` script automatically checks for `config.json` and runs `qwenpaw init --defaults --accept-security` if missing [deploy/entrypoint.sh:41-48]().

Sources: [deploy/Dockerfile:1-161](), [deploy/entrypoint.sh:1-55](), [scripts/docker_build.sh:1-40](), [deploy/config/supervisord.conf.template:1-42]()

---

## CI/CD & Testing

QwenPaw employs a comprehensive GitHub Actions suite to ensure code quality, build verification, and reliable releases across platforms [.github/workflows/tests.yml:1-174](), [.github/workflows/full-tests-nightly.yml:1-184](), [.github/workflows/_e2e-job.yml:1-167](). Integration and contract tests run through structured priorities and automated fixtures [tests/integration/README.md:1-180]().

For details, see [CI/CD & Testing](#9.2).

### Workflow Architecture
*   **Testing Tiers**: `.github/workflows/tests.yml` executes unit tests and checks channel contracts for pull requests [.github/workflows/tests.yml:1-174](), while `.github/workflows/full-tests-nightly.yml` runs comprehensive nightly suites with coverage tracking [.github/workflows/full-tests-nightly.yml:1-184]().
*   **End-to-End Playwright Tests**: Runs browser-based validation via reusable jobs in `.github/workflows/_e2e-job.yml` against an isolated backend subprocess [._github/workflows/_e2e-job.yml:1-167]().
*   **Release Verification**: Ensures build output safety and server readiness across PyPI and Docker artifacts via `.github/workflows/release-verify.yml` [.github/workflows/release-verify.yml:1-198]().

Sources: [.github/workflows/tests.yml:1-174](), [.github/workflows/full-tests-nightly.yml:1-184](), [.github/workflows/_e2e-job.yml:1-167](), [.github/workflows/release-verify.yml:1-198](), [tests/integration/README.md:1-180]()

---

## Backup & Restore

QwenPaw implements robust state isolation and backup management to protect user data, agent workspaces, configurations, and encrypted secrets. SQLite databases are safely snapshotted using standalone worker isolation `[src/qwenpaw/backup/_ops/sqlite_snapshot.py:26-35]()`.

For details, see [Backup & Restore](#9.3).

### Backup & Restore Architecture
```mermaid
graph "BackupTopology" {
    subgraph "Backup_Pipeline"
        sqlite_snap["src/qwenpaw/backup/_ops/sqlite_snapshot.py"] --> zip_archive["Backup Archive ZIP"]
    end

    subgraph "Restore_Pipeline"
        zip_archive --> restore_mod["src/qwenpaw/backup/_ops/restore.py"]
        restore_mod --> preflight["preflight_restore()"]
        preflight --> safe_swap["safe_swap atomic restore"]
    end
}
```
Sources: [src/qwenpaw/backup/_ops/sqlite_snapshot.py:26-35](), [src/qwenpaw/backup/_ops/restore.py:60-92]()

### Backup Configuration
*   **Storage Path**: Backups reside in `QWENPAW_BACKUP_DIR`, defaulting to `/app/working.backups` in containerized setups [deploy/Dockerfile:42]().
*   **Working Directories**: Preserves state across `QWENPAW_WORKING_DIR` and `QWENPAW_SECRET_DIR` [deploy/Dockerfile:40-41]().

Sources: [deploy/Dockerfile:37-43](), [src/qwenpaw/backup/_ops/restore.py:60-92]()

---

## Installation Scripts & Environment Bootstrap

QwenPaw provides installation mechanisms via automated scripts and container entrypoints ensuring consistent environments across operating systems.

### Script Capabilities
| Component | Implementation | Key Features |
| :--- | :--- | :--- |
| **Docker Build Script** | `scripts/docker_build.sh` | Multi-stage image compilation with channel exclusions and tag management [scripts/docker_build.sh:1-40]() |
| **Python Runtime Stager** | `scripts/pack-tauri/stage_python_runtime.py` | Standalone CPython packaging and venv preparation tested via [tests/unit/deploy/test_python_runtime.py:1-69]() |
| **Container Entrypoint** | `deploy/entrypoint.sh` | Handles security warnings, config checks, and supervisord bootstrapping [deploy/entrypoint.sh:1-55]() |

Sources: [scripts/docker_build.sh:1-40](), [tests/unit/deploy/test_python_runtime.py:1-69](), [deploy/entrypoint.sh:1-55]()

---

## Startup & Profiling

Upon execution, the system initializes through application startup commands or container entrypoints managed by `supervisord` [deploy/config/supervisord.conf.template:1-42](). The FastAPI application bootstrap `[src/qwenpaw/app/_app.py:1-92]()` initializes background watchdogs such as `_browser_idle_watchdog` for browser resource management `[src/qwenpaw/app/_app.py:137-148]()`.

### Startup Configuration
*   **Port Mapping**: Defaults to `8088`, configurable via `QWENPAW_PORT` [deploy/Dockerfile:154]().
*   **Browser Sandbox**: Playwright uses system Chromium with `--no-sandbox` for container environments [deploy/Dockerfile:96]().
*   **Security Notice**: The entrypoint warns users if `QWENPAW_AUTH_ENABLED` is disabled in container binds [deploy/entrypoint.sh:20-38]().
*   **Initialization**: Automatic execution of `qwenpaw init` if `config.json` is absent [deploy/entrypoint.sh:41-48]().

Sources: [deploy/Dockerfile:96-161](), [deploy/entrypoint.sh:20-55](), [src/qwenpaw/app/_app.py:1-148](), [deploy/config/supervisord.conf.template:1-42]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/condarc](.github/condarc)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/fork-verify.yml](.github/workflows/fork-verify.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/release-verify.yml](.github/workflows/release-verify.yml)
- [deploy/Dockerfile](deploy/Dockerfile)
- [deploy/entrypoint.sh](deploy/entrypoint.sh)
- [scripts/docker_build.sh](scripts/docker_build.sh)
- [scripts/pack/README.md](scripts/pack/README.md)
- [scripts/pack/README_zh.md](scripts/pack/README_zh.md)
- [scripts/pack/assets/icon.icns](scripts/pack/assets/icon.icns)
- [scripts/pack/assets/icon.ico](scripts/pack/assets/icon.ico)
- [scripts/pack/assets/icon.svg](scripts/pack/assets/icon.svg)
- [scripts/pack/build_common.py](scripts/pack/build_common.py)
- [scripts/pack/build_macos.sh](scripts/pack/build_macos.sh)
- [scripts/pack/build_win.ps1](scripts/pack/build_win.ps1)
- [tests/unit/deploy/test_python_runtime.py](tests/unit/deploy/test_python_runtime.py)
- [website/public/docs/desktop.en.md](website/public/docs/desktop.en.md)
- [website/public/docs/desktop.zh.md](website/public/docs/desktop.zh.md)

</details>



## Purpose and Scope
The QwenPaw Docker deployment architecture provides a containerized environment bundling the FastAPI backend, the React-based Web Console, and system dependencies including Chromium for browser-based tools and `supervisord` for process control. The deployment uses a multi-stage Docker build to keep the production runtime lean while fulfilling all frontend compilation requirements [deploy/Dockerfile:1-161](), [deploy/entrypoint.sh:1-55]().

Sources: [deploy/Dockerfile:1-161](), [deploy/entrypoint.sh:1-55]()

---

## Multi-Stage Build Pipeline
The build process defined in `deploy/Dockerfile` separates the frontend compilation stage from the runtime environment [deploy/Dockerfile:1-150]().

### Stage 1: Console Builder (`console-builder`)
This stage uses a Node.js base image (`node:22.23.4-slim`) to compile the React console application. Because the distribution files are uncommitted in the source repository, `npm ci` and `npm run build` execute within `/app/console` [deploy/Dockerfile:3-13]().

### Stage 2: Runtime Image
The production image builds upon the Node.js slim base image [deploy/Dockerfile:21]() and equips it with:
* **Standalone Python Runtime**: Staged via `scripts/pack-tauri/stage_python_runtime.py` to `/opt/qwenpaw-python`, initializing a dedicated virtual environment at `/app/venv` [deploy/Dockerfile:107-116]().
* **Chromium & Sandbox Configuration**: System packages include `chromium`, `chromium-sandbox`, and related X11/GL libraries [deploy/Dockerfile:53-93](). The script modifies `/usr/bin/chromium` to pass `--no-sandbox` for container safety [deploy/Dockerfile:96]().
* **Virtual Framebuffer**: `xvfb` and `xfce4` run via `supervisord` to support GUI/browser automation [deploy/Dockerfile:53-69]().
* **Package Management**: Leverages `uv` copied from the `uv-src` stage to execute `uv pip install` rapidly [deploy/Dockerfile:129-150](). Setuptools is pinned to `setuptools<82` to preserve compatibility with `lark-oapi` namespace declarations [deploy/Dockerfile:136-150]().

### Diagram: Multi-Stage Build Architecture to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Frontend Console Builder"]
        B["Python Runtime Staging"]
        C["Package Installer"]
    end

    subgraph "Code Entity Space"
        D["console-builder (deploy/Dockerfile:9)"]
        E["stage_python_runtime.py (deploy/Dockerfile:107)"]
        F["uv pip install (deploy/Dockerfile:145)"]
    end

    A --> D
    B --> E
    C --> F
```
Sources: [deploy/Dockerfile:9-150]()

### Data Flow: Build to Runtime
```mermaid
graph TD
    subgraph "Stage1_ConsoleBuilder [console-builder]"
        A["console/ (Source)"] --> B["npm run build"]
        B --> C["/app/console/dist"]
    end

    subgraph "Stage2_Runtime [Runtime Container]"
        D["src/ (Backend Source)"] --> E["/app/src"]
        C -- "COPY --from" --> F["/app/src/qwenpaw/console/"]
        G["pyproject.toml"] --> H["uv pip install"]
        I["deploy/entrypoint.sh"] --> J["/entrypoint.sh"]
        K["scripts/pack-tauri/stage_python_runtime.py"] --> L["/tmp/stage_python_runtime.py"]
        L --> M["python3 /tmp/stage_python_runtime.py"]
        M --> N["/opt/qwenpaw-python"]
        N --> O["/app/venv"]
    end

    subgraph "Container_Initialization"
        P["qwenpaw init"]
        J --> P
        P --> Q["/app/working (QWENPAW_WORKING_DIR)"]
    end
```
Sources: [deploy/Dockerfile:8-150](), [deploy/entrypoint.sh:40-48]()

---

## Process Management with Supervisord
QwenPaw relies on `supervisord` to manage concurrent long-running processes inside the container.

### Configuration Template
The template at `deploy/config/supervisord.conf.template` defines daemon processes. At container startup, `deploy/entrypoint.sh` executes `envsubst` to inject `${QWENPAW_PORT}` into the target configuration `/etc/supervisor/conf.d/supervisord.conf` [deploy/entrypoint.sh:50-55]().

Sources: [deploy/entrypoint.sh:50-55](), [deploy/Dockerfile:156]()

---

## Volume Layout and Persistence
Persistent state across container lifecycles relies on dedicated volume mount points defined in `deploy/Dockerfile`:

| Path | Environment Variable | Description |
| :--- | :--- | :--- |
| `/app/working` | `QWENPAW_WORKING_DIR` | Stores agent workspaces, configuration (`config.json`), and state [deploy/Dockerfile:40]() |
| `/app/working.secret` | `QWENPAW_SECRET_DIR` | Stores secrets, tokens, and encrypted keys [deploy/Dockerfile:41]() |
| `/app/working.backups` | `QWENPAW_BACKUP_DIR` | Destination directory for backup snapshots [deploy/Dockerfile:42]() |

### Initialization and Security Safeguards
When the container boots, `deploy/entrypoint.sh` inspects `${QWENPAW_WORKING_DIR}/config.json`. If missing, it auto-initializes the environment by executing `qwenpaw init --defaults --accept-security` [deploy/entrypoint.sh:41-48](). 

Additionally, `is_auth_enabled()` evaluates whether authentication is active [deploy/entrypoint.sh:10-18](). If authentication is disabled in a container environment, `warn_if_auth_off_container_bind()` emits a prominent security warning to `stderr` [deploy/entrypoint.sh:20-38]().

Sources: [deploy/Dockerfile:38-43](), [deploy/entrypoint.sh:10-48]()

---

## Environment Variables
Container behaviors are configured via standard environment parameters in `deploy/Dockerfile` and `deploy/entrypoint.sh`:

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `QWENPAW_PORT` | `8088` | Port number bound by the FastAPI server [deploy/Dockerfile:154](), [deploy/entrypoint.sh:50]() |
| `QWENPAW_DISABLED_CHANNELS` | `imessage` | Comma-separated exclusion list for channels [deploy/Dockerfile:46-47]() |
| `QWENPAW_ENABLED_CHANNELS` | `""` | Whitelist override for channel loading [deploy/Dockerfile:48-49]() |
| `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` | `/usr/bin/chromium` | System path to Chromium for Playwright [deploy/Dockerfile:99]() |
| `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` | `1` | Disables automated Playwright browser downloads [deploy/Dockerfile:101]() |
| `QWENPAW_RUNNING_IN_CONTAINER` | `1` | Container execution flag [deploy/Dockerfile:103]() |
| `QWENPAW_MANAGED_RUNTIME_BOUNDARY_VERSION` | (build-arg) | Managed runtime version label [deploy/Dockerfile:23-25]() |

Sources: [deploy/Dockerfile:23-49](), [deploy/Dockerfile:99-103](), [deploy/Dockerfile:154](), [deploy/entrypoint.sh:50]()

---

## Entrypoint Script & Initialization Sequence

### Diagram: Container Initialization Sequence to Code Entities
```mermaid
sequenceDiagram
    participant NL as "Container Boot"
    participant EP as "entrypoint.sh"
    participant Auth as "is_auth_enabled() (deploy/entrypoint.sh:10)"
    participant Init as "qwenpaw init (deploy/entrypoint.sh:44)"
    participant Super as "supervisord (deploy/entrypoint.sh:55)"

    NL->>EP: Run ["/entrypoint.sh"]
    EP->>Auth: Evaluate security flags
    EP->>Init: Check config.json & bootstrap
    EP->>Super: Start daemon process control
```
Sources: [deploy/entrypoint.sh:1-55]()

### Entrypoint Execution Flow
```mermaid
sequenceDiagram
    participant Docker as "DockerEngine"
    participant EP as "entrypoint.sh"
    participant Auth as "is_auth_enabled()"
    participant Init as "qwenpaw init"
    participant Super as "supervisord"
    participant App as "qwenpaw app"

    Docker->>EP: Execute CMD ["/entrypoint.sh"]
    EP->>Auth: Check QWENPAW_AUTH_ENABLED
    alt Auth Disabled
        EP->>EP: warn_if_auth_off_container_bind()
    end
    EP->>EP: Check if config.json exists
    alt config.json missing
        EP->>Init: qwenpaw init --defaults --accept-security
    end
    EP->>EP: envsubst QWENPAW_PORT into supervisord.conf
    EP->>Super: exec /usr/bin/supervisord
    Super->>App: Start via supervisord.conf
```
Sources: [deploy/entrypoint.sh:1-55](), [deploy/Dockerfile:161]()

---

## Deployment Workflow & CI/CD

### CI/CD Multi-Architecture Builds
Releases trigger `.github/workflows/docker-release.yml`, building multi-architecture targets (`linux/amd64`, `linux/arm64`) for DockerHub and Aliyun ACR [.github/workflows/docker-release.yml:105-110](). Local builds utilize `scripts/docker_build.sh` which provisions default build arguments [scripts/docker_build.sh:21-36]().

### Verification Pipeline
The `verify-docker` step executes `.github/workflows/release-verify.yml` to confirm container health and route response integrity [.github/workflows/docker-release.yml:33-37]().

```mermaid
graph LR
    subgraph "Verification_Process"
        VC["release-verify.yml (verify_docker)"]
        VH["curl /api/version"]
    end

    subgraph "Code_Entities"
        CA["qwenpaw app (CLI)"]
        CV["/api/version (FastAPI Route)"]
    end

    VC -- "invokes" --> CA
    VH -- "queries" --> CV
```
Sources: [.github/workflows/release-verify.yml:1-198](), [.github/workflows/docker-release.yml:33-37]()

---

# Page: CI/CD & Testing

# CI/CD & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/actions/get-version/action.yml](.github/actions/get-version/action.yml)
- [.github/actions/verify-tauri-macos/action.yml](.github/actions/verify-tauri-macos/action.yml)
- [.github/actions/verify-tauri-windows/action.yml](.github/actions/verify-tauri-windows/action.yml)
- [.github/ci/e2e-release-gate-manifest.md](.github/ci/e2e-release-gate-manifest.md)
- [.github/ci/e2e-release-gate-tests.txt](.github/ci/e2e-release-gate-tests.txt)
- [.github/ci/e2e-release-watch-tests.txt](.github/ci/e2e-release-watch-tests.txt)
- [.github/codeql-config.yml](.github/codeql-config.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/rulesets/main-required-checks.json](.github/rulesets/main-required-checks.json)
- [.github/workflows/_e2e-job.yml](.github/workflows/_e2e-job.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/creator-app-tests.yml](.github/workflows/creator-app-tests.yml)
- [.github/workflows/creator-release.yml](.github/workflows/creator-release.yml)
- [.github/workflows/e2e-smoke.yml](.github/workflows/e2e-smoke.yml)
- [.github/workflows/first-time-contributor-welcome.yml](.github/workflows/first-time-contributor-welcome.yml)
- [.github/workflows/frontend-tests.yml](.github/workflows/frontend-tests.yml)
- [.github/workflows/full-tests-nightly.yml](.github/workflows/full-tests-nightly.yml)
- [.github/workflows/issue-welcome.yml](.github/workflows/issue-welcome.yml)
- [.github/workflows/npm-format.yml](.github/workflows/npm-format.yml)
- [.github/workflows/plugins-release.yml](.github/workflows/plugins-release.yml)
- [.github/workflows/pr-size.yml](.github/workflows/pr-size.yml)
- [.github/workflows/pr-spam-gate.yml](.github/workflows/pr-spam-gate.yml)
- [.github/workflows/pr-welcome.yml](.github/workflows/pr-welcome.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.test.ts](console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.test.ts)
- [console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.ts](console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.ts)
- [plugins/hub/aliyun-hub/plugin.json](plugins/hub/aliyun-hub/plugin.json)
- [plugins/hub/clawhub-hub/plugin.json](plugins/hub/clawhub-hub/plugin.json)
- [plugins/hub/modelscope-hub/plugin.json](plugins/hub/modelscope-hub/plugin.json)
- [plugins/hub/qwenpaw-hub/plugin.json](plugins/hub/qwenpaw-hub/plugin.json)
- [scripts/pack/generate_plugin_metadata.py](scripts/pack/generate_plugin_metadata.py)
- [src/qwenpaw/app/routers/git.py](src/qwenpaw/app/routers/git.py)
- [src/qwenpaw/market/builtin.py](src/qwenpaw/market/builtin.py)
- [src/qwenpaw/plugins/download_catalog.py](src/qwenpaw/plugins/download_catalog.py)
- [src/qwenpaw/utils/command_runner.py](src/qwenpaw/utils/command_runner.py)
- [tests/integration/README.md](tests/integration/README.md)
- [tests/integration/README_zh.md](tests/integration/README_zh.md)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/test_access_control.py](tests/integration/test_access_control.py)
- [tests/integration/test_agent_management_tools.py](tests/integration/test_agent_management_tools.py)
- [tests/integration/test_agent_routing_config.py](tests/integration/test_agent_routing_config.py)
- [tests/integration/test_app_startup.py](tests/integration/test_app_startup.py)
- [tests/integration/test_console_chat_task.py](tests/integration/test_console_chat_task.py)
- [tests/integration/test_fork_and_coding_mode.py](tests/integration/test_fork_and_coding_mode.py)
- [tests/integration/test_inbox.py](tests/integration/test_inbox.py)
- [tests/integration/test_multi_agent_config_isolation.py](tests/integration/test_multi_agent_config_isolation.py)
- [tests/integration/test_plugins.py](tests/integration/test_plugins.py)
- [tests/integration/test_settings_envs.py](tests/integration/test_settings_envs.py)
- [tests/integration/test_skills_pool_autosync.py](tests/integration/test_skills_pool_autosync.py)
- [tests/integration/test_tool_calls_lifecycle.py](tests/integration/test_tool_calls_lifecycle.py)
- [tests/integration/test_version.py](tests/integration/test_version.py)
- [tests/integration/test_workspace_git.py](tests/integration/test_workspace_git.py)
- [tests/unit/agents/skill_system/test_hub_helpers.py](tests/unit/agents/skill_system/test_hub_helpers.py)
- [tests/unit/plugins/test_download_catalog.py](tests/unit/plugins/test_download_catalog.py)
- [tests/unit/plugins/test_generate_plugin_metadata.py](tests/unit/plugins/test_generate_plugin_metadata.py)
- [tests/unit/routers/test_git.py](tests/unit/routers/test_git.py)
- [tests/unit/utils/test_command_runner.py](tests/unit/utils/test_command_runner.py)

</details>



This page provides a high-level overview of the automated workflows, testing strategies, and quality assurance infrastructure used in QwenPaw. The CI/CD pipelines ensure that all contributions—spanning backend core logic, LLM providers, messaging channels, and the React-based console—adhere to strict interface contracts and cross-platform reliability.

For detailed information on the Playwright-based browser test suites, Page Object patterns, and test execution configurations, see [End-to-End Test Framework](#9.2.1).

---

## GitHub Actions Workflows

QwenPaw utilizes GitHub Actions to automate the software development lifecycle, ranging from static analysis and PR spam control to multi-platform test suites, security vulnerability scanning, and release orchestration.

*   **Tests Workflow (`tests.yml`)**: Executes on every `push` and `pull_request` to primary branches `[.github/workflows/tests.yml:3-24]()`. It installs dependencies with `[dev,test,full]` extras `[.github/workflows/tests.yml:146-150]()`, and enforces a maintainer approval gate `[.github/workflows/tests.yml:76-89]()`. The console frontend build is explicitly excluded from this workflow to optimize PR gate speed `[.github/workflows/tests.yml:125-132]()`.
*   **Pre-commit Checks (`pre-commit.yml`)**: Runs static analysis and formatting validation across the repository using `pre-commit run --all-files` `[.github/workflows/pre-commit.yml:1-87]()`. This workflow also includes a spam gate to filter out suspicious PRs `[.github/workflows/pre-commit.yml:12-18]()`.
*   **Nightly Full Tests (`full-tests-nightly.yml`)**: Runs a comprehensive sweep of unit, contract, integration, and E2E Playwright suites across Ubuntu, macOS, and Windows with Python 3.11 and 3.13 `[.github/workflows/full-tests-nightly.yml:1-61]()`. This workflow also builds the console frontend `[.github/workflows/full-tests-nightly.yml:91-110]()`.
*   **Release & Deploy Workflows (`release.yml`, `plugins-release.yml`)**: Manages unified draft-driven releases `[.github/workflows/release.yml:1-37]()` and plugin packaging/publishing workflows `[.github/workflows/plugins-release.yml:1-32]()`.
*   **PR & Issue Welcome Bots (`pr-welcome.yml`, `issue-welcome.yml`)**: Automatically labels and welcomes first-time contributors while enforcing an open-PR/issue spam gate `[.github/workflows/pr-welcome.yml:1-30](), [.github/workflows/issue-welcome.yml:1-37]()`.

Sources: `[.github/workflows/tests.yml:3-150]`, `[.github/workflows/pre-commit.yml:1-87]`, `[.github/workflows/full-tests-nightly.yml:1-110]`, `[.github/workflows/release.yml:1-37]`, `[.github/workflows/plugins-release.yml:1-32]`, `[.github/workflows/pr-welcome.yml:1-30]`, `[.github/workflows/issue-welcome.yml:1-37]()`.

---

## Testing Structure & Tiers

The test suite is partitioned into four major isolation tiers to balance execution speed with comprehensive system verification.

| Test Category | Directory / Target | Purpose & Execution |
| :--- | :--- | :--- |
| **Unit Tests** | `tests/unit/` | Isolated tests for individual modules, agent profiles, and memory managers `[.github/workflows/tests.yml:90-160]()`. Coverage is collected on the `ubuntu-latest` and `python 3.13` matrix entry in nightly runs `[.github/workflows/full-tests-nightly.yml:144-160]()`. |
| **Contract Tests** | `tests/contract/` | Validates internal and external API boundaries, including messaging channel protocol conformance `[.github/workflows/tests.yml:170-181]()`. This includes checks for channel contract compliance using `scripts/check_channel_contracts.py` `[.github/workflows/tests.yml:10-10]()`. |
| **Integration Tests** | `tests/integration/` | End-to-end API and subprocess flows using a real FastAPI app server instance `[tests/integration/conftest.py:32-66]()`. These tests cover various subsystems like MCP, memory context, plugin lifecycles, and tool call routing `[tests/integration/test_plugins.py:1-40](), [tests/integration/test_tool_calls_lifecycle.py:1-50]()`. |
| **E2E Tests** | `e2e/` | Playwright browser automation suites using the Page Object pattern `[.github/workflows/_e2e-job.yml:33-64]()`. For details, see [End-to-End Test Framework](#9.2.1). |

Sources: `[.github/workflows/tests.yml:90-181]`, `[.github/workflows/full-tests-nightly.yml:144-160]`, `[.github/workflows/_e2e-job.yml:33-64]`, `[tests/integration/conftest.py:32-66]`, `[tests/integration/test_plugins.py:1-40]`, `[tests/integration/test_tool_calls_lifecycle.py:1-50]()`.

---

## Data Flow: CI Quality Gate

The following diagram bridges natural language proposal and review events to specific workflow code entities in the repository.

Title: Contribution Verification Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ContributorProposal["ContributorProposal"]
        PullRequestEvent["PullRequestEvent"]
    end

    subgraph "CodeEntitySpace"
        PrSpamGate["PrSpamGate [.github/workflows/pr-spam-gate.yml]"]
        PrSizeLabel["PrSizeLabel [.github/workflows/pr-size.yml]"]
        PreCommitChecks["PreCommitChecks [.github/workflows/pre-commit.yml]"]
        UnitTests["UnitTests [.github/workflows/tests.yml]"]
        ContractTests["ContractTests [.github/workflows/tests.yml]"]
        IntegrationTests["IntegrationTests [.github/workflows/tests.yml]"]
        NightlyFullTests["NightlyFullTests [.github/workflows/full-tests-nightly.yml]"]
    end

    ContributorProposal -->|Submits| PullRequestEvent
    PullRequestEvent -->|Triggers| PrSpamGate
    PullRequestEvent -->|Triggers| PrSizeLabel
    PrSpamGate -->|Passes| PreCommitChecks
    PrSpamGate -->|Passes| UnitTests
    PrSpamGate -->|Passes| ContractTests
    PrSpamGate -->|Passes| IntegrationTests
    PreCommitChecks -->|Validates Style| UnitTests
    UnitTests -->|Validates Core Logic| ContractTests
    ContractTests -->|Validates API Boundaries| IntegrationTests
    IntegrationTests -->|Verifies Subprocess Flows| NightlyFullTests
```
Sources: `[.github/workflows/tests.yml:1-181]`, `[.github/workflows/pre-commit.yml:1-25]`, `[.github/workflows/full-tests-nightly.yml:1-65]`, `[.github/workflows/pr-spam-gate.yml:1-15]`, `[.github/workflows/pr-size.yml:1-24]()`.

---

## Integration Testing & Coverage Infrastructure

Integration tests verify that the FastAPI backend bootstraps correctly and responds to requests properly. They rely on shared helpers and test fixtures defined in `tests/integration/conftest.py` which spawn isolated app subprocesses `[tests/integration/conftest.py:32-66]()`.

*   **Isolated Home**: Test fixtures redirect home directory lookups to temporary paths to prevent tests from modifying developer configuration or secrets `[tests/integration/conftest.py:60-66]()`.
*   **Subprocess Coverage**: When coverage is enabled, code tracing is executed across the spawned FastAPI subprocess. The `COVERAGE_PROCESS_START` environment variable points to a coverage configuration file, and `COVERAGE_FILE` specifies the output file for subprocess coverage data `[.github/workflows/_e2e-job.yml:139-166]()`.
*   **Dynamic Port Allocation**: Test modules discover loopback ports dynamically to prevent port collisions during parallel test execution `[tests/integration/conftest.py:212-218]()`.
*   **Specific Subsystem Suites**: Integration suites cover tool call lifecycles `[tests/integration/test_tool_calls_lifecycle.py:75-116]`, plugin installation/uploads `[tests/integration/test_plugins.py:137-167]`, and catalog downloads.

Sources: `[.github/workflows/_e2e-job.yml:139-166]`, `[tests/integration/conftest.py:32-218]`, `[tests/integration/test_plugins.py:137-167]`, `[tests/integration/test_tool_calls_lifecycle.py:75-116]()`.

---

## Release Orchestration & Nightly Pipeline

The following diagram bridges natural language release intent and scheduled operations to the release and nightly test orchestration workflows.

Title: Release & Nightly Pipeline Integration
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DraftReleaseIntent["DraftReleaseIntent"]
        NightlySchedule["NightlySchedule"]
    end

    subgraph "CodeEntitySpace"
        ReleaseOrchestrator["ReleaseOrchestrator [.github/workflows/release.yml]"]
        NightlyTests["NightlyTests [.github/workflows/full-tests-nightly.yml]"]
        E2EJob["E2EJob [.github/workflows/_e2e-job.yml]"]
        PluginsRelease["PluginsRelease [.github/workflows/plugins-release.yml]"]
    end

    DraftReleaseIntent -->|Triggers| ReleaseOrchestrator
    NightlySchedule -->|Triggers| NightlyTests
    ReleaseOrchestrator -->|Runs Gated Checks| E2EJob
    ReleaseOrchestrator -->|Publishes Plugins| PluginsRelease
    NightlyTests -->|Executes Full Matrix| E2EJob
```
Sources: `[.github/workflows/release.yml:1-49]`, `[.github/workflows/full-tests-nightly.yml:1-61]`, `[.github/workflows/_e2e-job.yml:1-30]`, `[.github/workflows/plugins-release.yml:1-32]()`.

---

## End-to-End Test Framework

For deeper coverage of the browser-based UI validation suites, fixtures, Page Object patterns, and test execution configurations, refer to the child page:

*   For details, see [End-to-End Test Framework](#9.2.1)

---

# Page: End-to-End Test Framework

# End-to-End Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-integration.yml](.github/workflows/e2e-integration.yml)
- [e2e/config/settings.py](e2e/config/settings.py)
- [e2e/conftest.py](e2e/conftest.py)
- [e2e/mocks/sidebar_sessions.py](e2e/mocks/sidebar_sessions.py)
- [e2e/pages/acp_page.py](e2e/pages/acp_page.py)
- [e2e/pages/agents_page.py](e2e/pages/agents_page.py)
- [e2e/pages/channels_page.py](e2e/pages/channels_page.py)
- [e2e/pages/chat_page.py](e2e/pages/chat_page.py)
- [e2e/pages/coding_page.py](e2e/pages/coding_page.py)
- [e2e/pages/cronjobs_page.py](e2e/pages/cronjobs_page.py)
- [e2e/pages/environments_page.py](e2e/pages/environments_page.py)
- [e2e/pages/files_page.py](e2e/pages/files_page.py)
- [e2e/pages/heartbeat_page.py](e2e/pages/heartbeat_page.py)
- [e2e/pages/inbox_page.py](e2e/pages/inbox_page.py)
- [e2e/pages/memory_page.py](e2e/pages/memory_page.py)
- [e2e/pages/plugin_page.py](e2e/pages/plugin_page.py)
- [e2e/pages/runtime_config_page.py](e2e/pages/runtime_config_page.py)
- [e2e/pages/security_page.py](e2e/pages/security_page.py)
- [e2e/pages/sessions_page.py](e2e/pages/sessions_page.py)
- [e2e/pages/skill_pool_page.py](e2e/pages/skill_pool_page.py)
- [e2e/pages/skills_page.py](e2e/pages/skills_page.py)
- [e2e/pages/voice_page.py](e2e/pages/voice_page.py)
- [e2e/pytest.ini](e2e/pytest.ini)
- [e2e/tests/conftest.py](e2e/tests/conftest.py)
- [e2e/tests/test_acp.py](e2e/tests/test_acp.py)
- [e2e/tests/test_agent_stats.py](e2e/tests/test_agent_stats.py)
- [e2e/tests/test_agents.py](e2e/tests/test_agents.py)
- [e2e/tests/test_backups.py](e2e/tests/test_backups.py)
- [e2e/tests/test_channels.py](e2e/tests/test_channels.py)
- [e2e/tests/test_chat.py](e2e/tests/test_chat.py)
- [e2e/tests/test_chat_sidebar.py](e2e/tests/test_chat_sidebar.py)
- [e2e/tests/test_coding.py](e2e/tests/test_coding.py)
- [e2e/tests/test_context_scroll.py](e2e/tests/test_context_scroll.py)
- [e2e/tests/test_cronjobs.py](e2e/tests/test_cronjobs.py)
- [e2e/tests/test_cross_module.py](e2e/tests/test_cross_module.py)
- [e2e/tests/test_environments.py](e2e/tests/test_environments.py)
- [e2e/tests/test_files.py](e2e/tests/test_files.py)
- [e2e/tests/test_inbox.py](e2e/tests/test_inbox.py)
- [e2e/tests/test_mcp.py](e2e/tests/test_mcp.py)
- [e2e/tests/test_memory.py](e2e/tests/test_memory.py)
- [e2e/tests/test_models.py](e2e/tests/test_models.py)
- [e2e/tests/test_plugins.py](e2e/tests/test_plugins.py)
- [e2e/tests/test_runtime_config.py](e2e/tests/test_runtime_config.py)
- [e2e/tests/test_sessions.py](e2e/tests/test_sessions.py)
- [e2e/tests/test_skill_pool.py](e2e/tests/test_skill_pool.py)
- [e2e/tests/test_skills.py](e2e/tests/test_skills.py)
- [e2e/tests/test_token_usage.py](e2e/tests/test_token_usage.py)
- [e2e/tests/test_tools.py](e2e/tests/test_tools.py)
- [e2e/tests/test_voice.py](e2e/tests/test_voice.py)

</details>



Purpose and Scope: This leaf page describes the Playwright-based end-to-end (E2E) testing suite housed under the `e2e/` directory. It covers configuration (`pytest.ini`), the Page Object pattern (`BasePage` derivatives in `e2e/pages/`), fixture and mock lifecycles, and a detailed catalog of module test suites spanning chat, coding mode, environments, backups, and cross-subsystem integration.

## Pytest Configuration

The test runner behavior is governed by `e2e/pytest.ini` [e2e/pytest.ini:1-169](). It configures test discovery (`test_*.py`), strict marker enforcement, and standard command-line options (`addopts`). Custom markers categorize tests by run mode (`ui_smoke`, `integration`, `requires_llm`), priority tiers (`p0`, `p1`, `p2`), and module domains (`chat`, `coding`, `memory`, `plugins`, `environments`, `backups`, etc.).

The test harness in `e2e/conftest.py` registers `pytest_collection_modifyitems` to automatically skip tests marked with `requires_llm` if `QWENPAW_DASHSCOPE_API_KEY` is absent from the execution environment.

Title: Pytest Configuration and Marker Architecture
```mermaid
graph TD
    pytestIni["e2e/pytest.ini"] --> discovery["TestDiscoveryAndAddopts"]
    pytestIni --> markers["CustomMarkers"]
    markers --> runMode["RunModes:ui_smoke,integration,requires_llm"]
    markers --> priority["Priorities:p0,p1,p2"]
    markers --> modules["ModuleMarkers:chat,coding,memory,environments,backups"]
    conftestPy["e2e/conftest.py"] --> skipHook["pytest_collection_modifyitems"]
    skipHook -- "MissingAPIKey" --> skipLLM["AutoSkipRequiresLLMTests"]
```

Sources:
* `e2e/pytest.ini:1-169`
* `e2e/conftest.py`

## Page Object Pattern

Interactions with the QwenPaw React single-page application are encapsulated using the Page Object Model (POM). Classes located in `e2e/pages/` inherit from `BasePage` and abstract raw DOM locators into domain-specific business actions.

* `ChatPage` [e2e/pages/chat_page.py:22-159]() manages conversation creation, message submission, session drawing, and menu interactions.
* `CodingPage` [e2e/pages/coding_page.py]() handles coding mode toggles, project creation dialogs, and IDE file tree navigation.
* `AgentsPage` [e2e/pages/agents_page.py:22-166]() handles agent CRUD operations, status indicators, and table cell locators.
* `InboxPage` [e2e/pages/inbox_page.py]() wraps event stores, push message tabs, and batch operations.
* Additional page objects cover `MemoryPage` [e2e/pages/memory_page.py:1-193](), `BackupsPage` [e2e/tests/test_backups.py:1-160](), `EnvironmentsPage` [e2e/tests/test_cross_module.py:1-171](), and `FilesPage` [e2e/pages/files_page.py]().

Title: Page Object Architecture
```mermaid
graph TD
    BasePage["BasePage"] --> ChatPage["ChatPage"]
    BasePage --> CodingPage["CodingPage"]
    BasePage --> AgentsPage["AgentsPage"]
    BasePage --> InboxPage["InboxPage"]
    BasePage --> MemoryPage["MemoryPage"]
    BasePage --> BackupsPage["BackupsPage"]
    BasePage --> EnvironmentsPage["EnvironmentsPage"]
    BasePage --> FilesPage["FilesPage"]
    BasePage --> ChannelsPage["ChannelsPage"]
    BasePage --> CronJobsPage["CronJobsPage"]
    BasePage --> PluginPage["PluginPage"]
    BasePage --> RuntimeConfigPage["RuntimeConfigPage"]
    BasePage --> SecurityPage["SecurityPage"]
    BasePage --> SessionsPage["SessionsPage"]
    BasePage --> SkillPoolPage["SkillPoolPage"]
    BasePage --> SkillsPage["SkillsPage"]
    BasePage --> VoicePage["VoicePage"]
    BasePage --> AcpPage["AcpPage"]
```

Sources:
* `e2e/pages/chat_page.py:22-159`
* `e2e/pages/agents_page.py:22-166`
* `e2e/pages/coding_page.py`
* `e2e/pages/memory_page.py:1-193`
* `e2e/tests/test_backups.py:1-160`
* `e2e/tests/test_cross_module.py:1-171`
* `e2e/pages/files_page.py`
* `e2e/pages/channels_page.py`
* `e2e/pages/cronjobs_page.py`
* `e2e/pages/plugin_page.py`
* `e2e/pages/runtime_config_page.py`
* `e2e/pages/security_page.py`
* `e2e/pages/sessions_page.py`
* `e2e/pages/skill_pool_page.py`
* `e2e/pages/skills_page.py`
* `e2e/pages/voice_page.py`
* `e2e/pages/acp_page.py`

## Mocks and Fixtures

The E2E suite avoids direct dependency on external state via modular fixtures defined in `e2e/conftest.py`. It disables pytest-playwright's auto-injected fixtures to retain synchronous control over the Playwright browser context.

*   **API Context (`api_context`)**: Provides an authenticated HTTP client for direct backend seeding and cleanup.
*   **Page Fixture Factory (`_make_page_fixture`)**: Dynamically instantiates page object fixtures on demand.
*   **UI Smoke Mocking (`mock_api`)**: Registers route interceptors using `mocks.register_all(page)` for offline UI smoke testing.
*   **Server Warmup (`warmup_server`)**: Session-scoped fixture guaranteeing the backend API is responsive before test execution.

Title: Fixture and Mock Lifecycle
```mermaid
graph TD
    conftest["conftest.py"] --> apiContext["api_context"]
    conftest --> pageFactory["make_page_fixture"]
    conftest --> mockApi["mock_api"]
    conftest --> warmup["warmup_server"]
    mockApi -- "Intercepts/api/" --> mockRegistry["mocks.register_all"]
    pageFactory --> pageObjects["PageObjectInstances"]
```

Sources:
* `e2e/conftest.py`
* `e2e/mocks/sidebar_sessions.py`

## Natural Language Space to Code Entity Space Mappings

To bridge natural language requirements and business workflows to concrete implementation artifacts, the following mapping diagrams link user scenarios to Python test modules, page objects, and backend API endpoints.

### Chat & Coding Workflow Mapping

Title: Chat and Coding NL to Code Mapping
```mermaid
graph TD
    NL1["UserScenario:NewChatAndBasicQA"] --> Test1["TestScript:TestNewChatAndBasicQA"]
    Test1 --> Page1["PageObject:ChatPage"]
    Page1 --> Locator1["Selectors:CHAT_INPUT,SEND_BTN,AI_MESSAGE"]

    NL2["UserScenario:CodingModeIDE"] --> Test2["TestScript:TestEnterAndExitCodingMode"]
    Test2 --> Page2["PageObject:CodingPage"]
    Page2 --> API2["Endpoints:/api/coding-mode,/api/workspace/project-directory"]
```

Sources:
* `e2e/tests/test_chat.py:1-192`
* `e2e/tests/test_coding.py`
* `e2e/pages/chat_page.py:22-159`
* `e2e/pages/coding_page.py`

### Cross-Module, Environments & Backups Workflow Mapping

Title: Cross-Module and Environments NL to Code Mapping
```mermaid
graph TD
    NL3["UserScenario:SkillAgentChatFlow"] --> Test3["TestScript:TestSkillAgentChatFlow"]
    Test3 --> Pages3["PageObjects:SkillsPage,AgentsPage,ChatPage"]
    Pages3 --> API3["Endpoints:/api/skills,/api/agents,/api/chat"]

    NL4["UserScenario:EnvironmentsCatalogue"] --> Test4["TestScript:TestEnvironmentsPageDisplay"]
    Test4 --> Page4["EnvironmentsPage"]
    Page4 --> API4["Endpoint:/environments"]
```

Sources:
* `e2e/tests/test_cross_module.py:1-171`
* `e2e/tests/test_environments.py`
* `e2e/pages/agents_page.py:22-166`
* `e2e/pages/skills_page.py`
* `e2e/pages/chat_page.py:22-159`
* `e2e/pages/environments_page.py`

## Test Suites Coverage

The `e2e/tests/` directory contains comprehensive suites organized by module. Each test case follows a structured four-phase pattern: setup (often via `api_context`), user action (via page objects), assertion (via Playwright `expect`), and teardown.

*   **Chat & Sessions**: `test_chat.py` [e2e/tests/test_chat.py:1-192]() and `test_chat_sidebar.py` [e2e/tests/test_chat_sidebar.py:1-166]() cover core chat functionalities, sidebar interactions, and multi-tab scenarios.
*   **Coding Mode**: `test_coding.py` [e2e/tests/test_coding.py]() covers entering/exiting coding mode, project creation, and file operations.
*   **Environments**: `test_environments.py` [e2e/tests/test_environments.py]() validates the unified environment management page, including variable display, addition, and modification.
*   **CronJobs**: `test_cronjobs.py` [e2e/tests/test_cronjobs.py:1-163]() verifies the full lifecycle of cron jobs (create, list, edit, delete) and schedule expressions.
*   **Cross-Module Linkage**: `test_cross_module.py` [e2e/tests/test_cross_module.py:1-171]() ensures business linkages between skills, agents, and chat, as well as model switching and security interception.
*   **Skills**: `test_skills.py` [e2e/tests/test_skills.py]() covers skill listing, filtering, creation, editing, and deletion.
*   **Tools**: `test_tools.py` [e2e/tests/test_tools.py:1-173]() validates the tools page display, global toggles, and individual tool card interactions.
*   **Channels**: `test_channels.py` [e2e/tests/test_channels.py:1-147]() tests channel list display, filtering, and configuration editing.
*   **Runtime Configuration**: `test_runtime_config.py` [e2e/tests/test_runtime_config.py]() verifies agent configuration tabs, language dropdowns, and timezone settings.
*   **Memory**: `test_memory.py` [e2e/tests/test_memory.py]() covers memory management features (`MemoryPage` [e2e/pages/memory_page.py:1-193]()).
*   **Plugins**: `test_plugins.py` [e2e/tests/test_plugins.py]() tests plugin installation and management.
*   **Backups**: `test_backups.py` [e2e/tests/test_backups.py:1-160]() validates backup and restore functionalities.
*   **Inbox**: `test_inbox.py` [e2e/tests/test_inbox.py]() covers inbox event display, filtering, and batch operations.
*   **Agent Stats**: `test_agent_stats.py` [e2e/tests/test_agent_stats.py:1-168]() covers summary metrics and date picker filters.
*   **ACP**: `test_acp.py` [e2e/tests/test_acp.py]() tests Agent Control Protocol configurations.
*   **Context Scroll**: `test_context_scroll.py` [e2e/tests/test_context_scroll.py]() covers context compression and truncation.
*   **Models**: `test_models.py` [e2e/tests/test_models.py]() tests local model management.
*   **Sessions**: `test_sessions.py` [e2e/tests/test_sessions.py]() covers session management.
*   **Token Usage**: `test_token_usage.py` [e2e/tests/test_token_usage.py]() tests token usage tracking.
*   **Voice**: `test_voice.py` [e2e/tests/test_voice.py]() covers voice interaction features.
*   **Files**: `test_files.py` [e2e/tests/test_files.py]() covers file management.
*   **MCP**: `test_mcp.py` [e2e/tests/test_mcp.py]() tests MCP client interactions.

Title: Test Suite Distribution and Coverage
```mermaid
graph TD
    TestSuites["TestSuitesDirectory"] --> Chat["test_chat.py"]
    TestSuites --> ChatSidebar["test_chat_sidebar.py"]
    TestSuites --> Coding["test_coding.py"]
    TestSuites --> Env["test_environments.py"]
    TestSuites --> Cron["test_cronjobs.py"]
    TestSuites --> Cross["test_cross_module.py"]
    TestSuites --> Skills["test_skills.py"]
    TestSuites --> Tools["test_tools.py"]
    TestSuites --> Channels["test_channels.py"]
    TestSuites --> RuntimeConfig["test_runtime_config.py"]
    TestSuites --> Memory["test_memory.py"]
    TestSuites --> Plugins["test_plugins.py"]
    TestSuites --> Backups["test_backups.py"]
    TestSuites --> Inbox["test_inbox.py"]
    TestSuites --> AgentStats["test_agent_stats.py"]
    TestSuites --> ACP["test_acp.py"]
    TestSuites --> ContextScroll["test_context_scroll.py"]
    TestSuites --> Models["test_models.py"]
    TestSuites --> Sessions["test_sessions.py"]
    TestSuites --> TokenUsage["test_token_usage.py"]
    TestSuites --> Voice["test_voice.py"]
    TestSuites --> Files["test_files.py"]
    TestSuites --> MCP["test_mcp.py"]

    Chat --> ChatP["ChatPage"]
    ChatSidebar --> ChatP
    Coding --> CodingP["CodingPage"]
    Env --> EnvP["EnvironmentsPage"]
    Cron --> CronP["CronJobsPage"]
    Cross --> CrossP["MultiPageCoordination"]
    Skills --> SkillsP["SkillsPage"]
    Tools --> ToolsP["ToolsPage"]
    Channels --> ChannelsP["ChannelsPage"]
    RuntimeConfig --> RuntimeConfigP["RuntimeConfigPage"]
    Memory --> MemoryP["MemoryPage"]
    Plugins --> PluginP["PluginPage"]
    Backups --> BackupsP["BackupsPage"]
    Inbox --> InboxP["InboxPage"]
    AgentStats --> AgentStatsP["AgentStatsPage"]
    ACP --> AcpP["AcpPage"]
    ContextScroll --> ContextScrollP["ContextScrollPage"]
    Models --> ModelsP["ModelsPage"]
    Sessions --> SessionsP["SessionsPage"]
    TokenUsage --> TokenUsageP["TokenUsagePage"]
    Voice --> VoiceP["VoicePage"]
    Files --> FilesP["FilesPage"]
    MCP --> McpP["McpPage"]
```

Sources:
* `e2e/tests/test_chat.py:1-192`
* `e2e/tests/test_coding.py`
* `e2e/tests/test_cross_module.py:1-171`
* `e2e/tests/test_agent_stats.py:1-168`
* `e2e/tests/test_chat_sidebar.py:1-166`
* `e2e/tests/test_environments.py`
* `e2e/tests/test_cronjobs.py:1-163`
* `e2e/tests/test_skills.py`
* `e2e/tests/test_tools.py:1-173`
* `e2e/tests/test_channels.py:1-147`
* `e2e/tests/test_runtime_config.py`
* `e2e/tests/test_memory.py`
* `e2e/tests/test_plugins.py`
* `e2e/tests/test_backups.py:1-160`
* `e2e/tests/test_inbox.py`
* `e2e/tests/test_acp.py`
* `e2e/tests/test_context_scroll.py`
* `e2e/tests/test_models.py`
* `e2e/tests/test_sessions.py`
* `e2e/tests/test_token_usage.py`
* `e2e/tests/test_voice.py`
* `e2e/tests/test_files.py`
* `e2e/tests/test_mcp.py`
* `e2e/pages/memory_page.py:1-193`

---

# Page: Backup & Restore

# Backup & Restore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/backup/_ops/create_helpers.py](src/qwenpaw/backup/_ops/create_helpers.py)
- [src/qwenpaw/backup/_ops/restore.py](src/qwenpaw/backup/_ops/restore.py)
- [src/qwenpaw/backup/_ops/restore_helpers.py](src/qwenpaw/backup/_ops/restore_helpers.py)
- [src/qwenpaw/backup/_ops/storage.py](src/qwenpaw/backup/_ops/storage.py)
- [src/qwenpaw/backup/_utils/_mount_swap.py](src/qwenpaw/backup/_utils/_mount_swap.py)
- [src/qwenpaw/backup/_utils/history_sqlite.py](src/qwenpaw/backup/_utils/history_sqlite.py)
- [src/qwenpaw/backup/_utils/safe_swap.py](src/qwenpaw/backup/_utils/safe_swap.py)
- [src/qwenpaw/backup/orchestration.py](src/qwenpaw/backup/orchestration.py)
- [src/qwenpaw/config/history_path.py](src/qwenpaw/config/history_path.py)
- [src/qwenpaw/envs/store.py](src/qwenpaw/envs/store.py)
- [tests/unit/agents/context/test_sync.py](tests/unit/agents/context/test_sync.py)
- [tests/unit/backup/__init__.py](tests/unit/backup/__init__.py)
- [tests/unit/backup/test_history_sqlite.py](tests/unit/backup/test_history_sqlite.py)
- [tests/unit/backup/test_restore_permissions.py](tests/unit/backup/test_restore_permissions.py)
- [tests/unit/backup/test_safe_swap.py](tests/unit/backup/test_safe_swap.py)
- [tests/unit/config/test_history_path.py](tests/unit/config/test_history_path.py)

</details>



## Purpose & Scope
The **Backup & Restore** subsystem provides complete snapshot lifecycle management for QwenPaw. It handles creating compressed archives of agent workspaces, global configuration, global skill pools, and encrypted secrets; streaming progress via Server-Sent Events (SSE); cross-machine imports; and crash-safe transactional restoration via an atomic directory swap protocol and mount-point fallback mechanism.

Sources: [src/qwenpaw/backup/_ops/restore.py:59-67]()

---

## Backup Archive Contents & Metadata Layout
Backups are archived as structured ZIP files stored within the backup directory relative to `WORKING_DIR` or `/app/working.backups` in Docker environments.

### Module Layout in ZIP
Every backup archive isolates user state under a `data/` prefix containing four primary components:
- **Agent Workspaces (`data/workspaces/<id>/`)**: Captures persona files, memory stores, session histories, and custom skill code [src/qwenpaw/backup/_ops/create_helpers.py:37-158]().
  - **Scroll History Database**: The scroll context manager persists live turns to `history.db` before any eviction. During backup, `backup_history_database()` creates a verified snapshot of the SQLite database [src/qwenpaw/backup/_ops/create_helpers.py:73-110](). The `agent.json` within the backup is rewritten via `history_agent_config_bytes()` to point to a portable filename (e.g., `history-1.db`) if the original path was outside the workspace or conflicted with existing files [src/qwenpaw/backup/_utils/history_sqlite.py:20-38]().
- **Global Config (`data/config.json`)**: System runtime parameters, model routing rules, and security profiles added via `add_global_config()` [src/qwenpaw/backup/_ops/create_helpers.py:161-172]().
- **Skill Pool (`data/skill_pool/`)**: Globally shared skill modules available across agents added via `add_skill_pool()` [src/qwenpaw/backup/_ops/create_helpers.py:197-264]().
- **Secrets (`data/secrets/`)**: Encrypted API keys, `.master_key`, and `envs.json` persistence store added via `add_secrets()` [src/qwenpaw/backup/_ops/create_helpers.py:174-194]().

### Metadata (`meta.json`)
The archive root contains a `meta.json` file deserialized into `BackupMeta` models [src/qwenpaw/backup/_ops/restore.py:35-35](), storing schema versions, user labels, agent counts, scopes, and cryptographic signature headers.

Sources: [src/qwenpaw/backup/_ops/create_helpers.py:37-194](), [src/qwenpaw/backup/_utils/history_sqlite.py:20-38](), [src/qwenpaw/backup/_ops/restore.py:35-35]()

---

## SQLite Snapshot & Worker Subprocess Architecture
To prevent application POSIX lock clashes and handle WAL (Write-Ahead Logging) consistency, SQLite backups are offloaded to an isolated interpreter process via `src/qwenpaw/backup/_ops/sqlite_snapshot.py` [src/qwenpaw/backup/_ops/sqlite_snapshot.py:1-7]().

### Staging & Isolation Flow
1. `stage_workspace_files()` writes a manifest of file entries to staging and spawns a standalone subprocess (`sys.executable`) running `sqlite_snapshot.py` [src/qwenpaw/backup/_ops/create_helpers.py:73-84]().
2. The standalone worker inspects file headers to identify SQLite databases and excludes sidecars (`-wal`, `-shm`, `-journal`) from direct raw copies [src/qwenpaw/backup/_utils/history_sqlite.py:17-18]().
3. `_snapshot()` connects to the database via read-only URIs (`?mode=ro`) and streams pages using safe backup calls accompanied by integrity validation checks [src/qwenpaw/backup/_ops/sqlite_snapshot.py:1-53]().

Title: "SQLite Snapshot Staging Flow"
```mermaid
graph TD
    Client["AgentWorkspaceBackup"] -->|"Calls stage_workspace_files"| StageFiles[stage_workspace_files]
    StageFiles -->|"Spawns subprocess"| SubprocessWorker["sys.executable sqlite_snapshot.py"]
    SubprocessWorker -->|"Reads manifest"| ReadManifest[_stage]
    ReadManifest -->|"Opens read-only URI"| SqliteConnect[sqlite3.connect]
    SqliteConnect -->|"Executes backup API"| SqliteBackup[_snapshot]
```
Sources: [src/qwenpaw/backup/_ops/create_helpers.py:73-84](), [src/qwenpaw/backup/_utils/history_sqlite.py:17-18]()

---

## Snapshot Lifecycle & Streaming (Create, Export, Import)
The lifecycle spans creation, SSE-backed progress reporting, file export/import handling, and conflict detection implemented across storage operations.

### Storage Operations Flow
1. API endpoints invoke storage routines running inside asynchronous threads via `list_backups()`, `get_backup()`, `delete_backups()`, and `export_backup()` [src/qwenpaw/backup/_ops/storage.py:39-185]().
2. Archives can be imported via `import_backup()` which validates uniqueness and signature requirements [src/qwenpaw/backup/_ops/storage.py:192-201]().

Title: "Storage Operations Data Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ClientRequest["Client Request"] -->|"Invoke backup action"| StorageRouter["Storage Router API"]
    end

    subgraph "Code_Entity_Space"
        StorageRouter -->|"Fetch or Stream"| ListSync["_list_sync"]
        StorageRouter -->|"Export archive"| ExportSync["_export_sync"]
        ExportSync -->|"Reads zip metadata"| ReadMeta["read_meta_from_zip"]
        ListSync -->|"Deserializes response"| BackupMeta["BackupMeta"]
    end
```
Sources: [src/qwenpaw/backup/_ops/storage.py:39-201](), [src/qwenpaw/backup/_utils/meta.py:1-30]()

---

## Safe-Swap Atomic Restore Architecture & Mount Fallback
To eliminate mid-restore corruption risks, QwenPaw implements a crash-safe directory swap protocol managed by `src/qwenpaw/backup/_utils/safe_swap.py` and mount fallback handlers.

### Three-Phase Protocol & Mount Points
1. **Phase 1 (Extract)**: Extract archive contents into a sibling `.restore_tmp` directory using `extract_to_tmp()` [src/qwenpaw/backup/_utils/safe_swap.py:1-39]().
2. **Phase 2 (Atomically Swap)**: Atomically rename the live destination directory (`dst`) to `.restore_old`, then rename `.restore_tmp` to `dst` via `commit_tmp()` [src/qwenpaw/backup/_utils/safe_swap.py:1-39](). If `dst` is a filesystem mount point where directory renames trigger `EBUSY`, mount fallback handlers perform a content swap: moving children into `.qwenpaw_restore_old` and staging new children from `.restore_tmp` [src/qwenpaw/backup/_utils/_mount_swap.py:1-60]().
3. **Phase 3 (Cleanup)**: Remove old backup remnants; old data becomes disposable via `discard_tmp()` or `cleanup_stale_restore_artifacts()` [src/qwenpaw/backup/_utils/safe_swap.py:173-193]().

### Concurrency, Locking & Orchestration
- **Thread & Process Locks**: Each destination path is guarded by a per-path `threading.Lock` via `_lock_for(dst)` [src/qwenpaw/backup/_utils/safe_swap.py:76-80](). Additionally, `restore_process_lock()` enforces cross-process mutual exclusion via file locking (`fcntl.flock` or `msvcrt.locking`) on `WORKING_DIR / .qwenpaw_restore.lock` with a configurable timeout (`QWENPAW_RESTORE_LOCK_TIMEOUT_SECONDS`) [src/qwenpaw/backup/_utils/safe_swap.py:84-96]().
- **Orchestration Workflow**: `restore()` coordinates running agents, executing preflight checks via `preflight_restore()`, performing the restore inside `_restore_sync()`, and safely handling asynchronous thread dispatch [src/qwenpaw/backup/_ops/restore.py:60-68]().

Title: "Safe-Swap Atomic Restore Architecture"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        OrchestrationTrigger["Orchestration Trigger"] -->|"Execute restore workflow"| ExecuteRestore["restore"]
    end

    subgraph "Code_Entity_Space"
        ExecuteRestore -->|"preflight"| PreflightRestore["preflight_restore"]
        PreflightRestore -->|"invokes file swap"| RestoreSync["_restore_sync"]
        RestoreSync -->|"acquires process lock"| RestoreProcessLock["restore_process_lock"]
        RestoreProcessLock -->|"checks mount status"| PrepareSwap["prepare_destination_for_swap"]
        PrepareSwap -->|"mount fallback if busy"| RecoverSwap["recover_mount_point_swap"]
    end
```
Sources: [src/qwenpaw/backup/_utils/safe_swap.py:76-96](), [src/qwenpaw/backup/_utils/_mount_swap.py:1-60](), [src/qwenpaw/backup/_ops/restore.py:60-91]()

---

## Checkpoints & History Synchronization
QwenPaw's context strategy ensures that older conversation turns are written to a durable SQLite history store (`history.db`). This history store acts as an episodic memory catalog [src/qwenpaw/agents/context/scroll/sync.py:1-29]().

During startup and backup integration, legacy session histories (`sessions/*.json`) can be synchronized into `history.db` non-destructively and idempotently using `sync.py` routines [src/qwenpaw/agents/context/scroll/sync.py:11-29](). During backup execution, `backup_history_database()` ensures WAL consistency and safe file encapsulation [src/qwenpaw/agents/context/scroll/history.py:1-50]().

Sources: [src/qwenpaw/agents/context/scroll/sync.py:1-29](), [src/qwenpaw/backup/_ops/create_helpers.py:73-110]()

---

## Signatures, Trust Management & Permission Hardening
Backups support cryptographic signing and trust verification before execution.
- **Preflight Validation**: `preflight_restore()` checks backup metadata, supported versions (`_SUPPORTED_BACKUP_VERSIONS = {"1"}`) [src/qwenpaw/backup/_ops/restore.py:52-105](), and signature status via `resolve_signature_action()` without modifying disk state [src/qwenpaw/backup/_ops/restore.py:70-92]().
- **Secret Directory Hardening**: Restored secret directories and master keys undergo permission hardening (`_harden_secret_dir`) to enforce strict POSIX permissions (`0o700` for directories, `0o600` for files) and master key conflict handling (`handle_master_key_conflict`) [src/qwenpaw/backup/_ops/restore_helpers.py:145-162](), [tests/unit/backup/test_restore_permissions.py:29-51]().

Sources: [src/qwenpaw/backup/_ops/restore.py:52-105](), [src/qwenpaw/backup/_ops/restore_helpers.py:145-162](), [tests/unit/backup/test_restore_permissions.py:29-51]()

---

## Backup Settings UI & Frontend Components
The Web Console provides complete UI management for snapshots under the settings center.
- **`RestoreBackupModal`**: Coordinates full vs. custom restore modes, displays trust banners, and validates dependencies.
- **`backupApi`**: Frontend API client handling backup streams, jobs, export/import requests, and conflict resolution.

Sources: [src/qwenpaw/backup/_ops/storage.py:39-201]()

---

# Page: Website & Documentation Portal

# Website & Documentation Portal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/index.html](website/index.html)
- [website/public/blog/qwenpaw-developer-day-collection.en.md](website/public/blog/qwenpaw-developer-day-collection.en.md)
- [website/public/blog/qwenpaw-developer-day-collection.zh.md](website/public/blog/qwenpaw-developer-day-collection.zh.md)
- [website/public/blog/qwenpaw-memory-tags.en.md](website/public/blog/qwenpaw-memory-tags.en.md)
- [website/public/blog/qwenpaw-memory-tags.zh.md](website/public/blog/qwenpaw-memory-tags.zh.md)
- [website/public/blog/qwenpaw-multimodal-memory.en.md](website/public/blog/qwenpaw-multimodal-memory.en.md)
- [website/public/blog/qwenpaw-multimodal-memory.zh.md](website/public/blog/qwenpaw-multimodal-memory.zh.md)
- [website/public/blog/qwenpaw-plugin-picks-1.en.md](website/public/blog/qwenpaw-plugin-picks-1.en.md)
- [website/public/blog/qwenpaw-plugin-picks-1.zh.md](website/public/blog/qwenpaw-plugin-picks-1.zh.md)
- [website/public/font/Inter.woff2](website/public/font/Inter.woff2)
- [website/public/font/Newsreader.woff2](website/public/font/Newsreader.woff2)
- [website/scripts/spa-fallback-pages.mjs](website/scripts/spa-fallback-pages.mjs)
- [website/src/App.tsx](website/src/App.tsx)
- [website/src/components/Footer.tsx](website/src/components/Footer.tsx)
- [website/src/components/Icon/index.tsx](website/src/components/Icon/index.tsx)
- [website/src/components/Icon/luckyBagIcon.tsx](website/src/components/Icon/luckyBagIcon.tsx)
- [website/src/components/Nav.tsx](website/src/components/Nav.tsx)
- [website/src/components/NavCommunityBenefits.tsx](website/src/components/NavCommunityBenefits.tsx)
- [website/src/config.ts](website/src/config.ts)
- [website/src/i18n/SiteLanguageContext.tsx](website/src/i18n/SiteLanguageContext.tsx)
- [website/src/i18n/index.ts](website/src/i18n/index.ts)
- [website/src/i18n/locales/en.json](website/src/i18n/locales/en.json)
- [website/src/i18n/locales/pt-BR.json](website/src/i18n/locales/pt-BR.json)
- [website/src/i18n/locales/zh.json](website/src/i18n/locales/zh.json)
- [website/src/lib/analytics.ts](website/src/lib/analytics.ts)
- [website/src/pages/Blog/Post.tsx](website/src/pages/Blog/Post.tsx)
- [website/src/pages/Blog/blogData.ts](website/src/pages/Blog/blogData.ts)
- [website/src/pages/Blog/index.tsx](website/src/pages/Blog/index.tsx)
- [website/src/pages/Docs/navigation.ts](website/src/pages/Docs/navigation.ts)
- [website/src/pages/Home/components/Hero.tsx](website/src/pages/Home/components/Hero.tsx)
- [website/src/pages/Home/components/WhatYouCanDo.tsx](website/src/pages/Home/components/WhatYouCanDo.tsx)
- [website/src/pages/Home/components/WorksForYou.tsx](website/src/pages/Home/components/WorksForYou.tsx)
- [website/vite.config.ts](website/vite.config.ts)

</details>



The QwenPaw Website and Documentation Portal serve as the primary public-facing interface and documentation system for the project. Built as a React Single Page Application (SPA) within the `website/` directory, it provides a localized, interactive experience for users to explore features, download desktop application packages, and access technical guides. Deployment and static hosting synchronization are handled automatically via GitHub Actions `[.github/workflows/deploy-website.yml:1-36]()`.

---

## System Architecture & Content Engine

The portal is architected to handle high-performance rendering of Markdown-based documentation while maintaining a rich, animated home page. It relies on `react-router-dom` for client-side routing, `i18next` for internationalization support, and `Vite` as the build system `[website/vite.config.ts:1-10]()`.

### Documentation & Content Rendering Flow

The portal dynamically processes documentation content using custom navigation mapping configurations `[website/src/pages/Docs/navigation.ts:11-95]()` and pre-renders static fallback pages for static hosting compatibility `[website/scripts/spa-fallback-pages.mjs:7-63]()`.

Title: "Documentation Rendering Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DOCS_MD["MarkdownDocs \"website/public/docs/*.md\""]
        BLOG_MD["BlogPosts \"website/public/blog/*.md\""]
        LOCALES["LocalesJSON \"website/src/i18n/locales/*.json\""]
    end

    subgraph "CodeEntitySpace"
        Router["BrowserRouter \"website/src/App.tsx\""]
        DocsComp["DocsComponent \"website/src/pages/Docs/index.tsx\""]
        BlogComp["BlogPostComponent \"website/src/pages/Blog/Post.tsx\""]
        DocGroups["DOC_GROUPS \"website/src/pages/Docs/navigation.ts:11-95\""]
        FetchContent["fetchDocContent \"website/src/pages/Docs/navigation.ts:151-175\""]
        SpaFallback["spaFallbackScript \"website/scripts/spa-fallback-pages.mjs:7-63\""]
    end

    Router -->|"path /docs/:slug"| DocsComp
    Router -->|"path /blog/:slug"| BlogComp
    DocsComp -->|Nav Mapping| DocGroups
    DocsComp -->|Fetch| FetchContent
    FetchContent -->|Load| DOCS_MD
    BlogComp -->|Load| BLOG_MD
    SpaFallback -->|Static Build| Router
    LOCALES -->|i18next| Router
```
Sources:
- `[website/src/pages/Docs/navigation.ts:11-95]()`
- `[website/src/App.tsx:74-86]()`
- `[website/scripts/spa-fallback-pages.mjs:7-63]()`

---

## Core Components & Routing

### 1. Website Structure & Routing
The application manages top-level navigation and configuration injection.
- **Routing**: Defined using `Routes` and `Route` from `react-router-dom`, mapping paths like `/docs/:slug`, `/blog`, and `/downloads` `[website/src/App.tsx:74-86]()`.
- **SPA Fallback**: A custom build script `spa-fallback-pages.mjs` generates `index.html` copies for all doc and blog slugs to support static hosting (e.g., GitHub Pages) without requiring a dedicated Node server `[website/scripts/spa-fallback-pages.mjs:7-63]()`.
- **Styling**: Uses Tailwind CSS with a custom theme defining "Newsreader" and "Inter" typography `[website/src/index.css:5-23]()`.
- **Navigation & UI**: Components such as `Nav` (`[website/src/components/Nav.tsx:69-126]()`) and `Hero` (`[website/src/pages/Home/components/Hero.tsx:28-102]()`) handle responsive layouts, mascot animations, and direct links to the AgentScope platform.

### 2. Documentation & Blog System
- **Blog Metadata**: Managed in `blogData.ts`, defining slugs and cover images for articles such as "QwenPaw Long-Term Memory" and "Loop Engineering" `[website/src/pages/Blog/blogData.ts:8-105]()`. The blog also features a collection of "Developer Day" recordings `[website/public/blog/qwenpaw-developer-day-collection.en.md:1-151]()`, `[website/public/blog/qwenpaw-developer-day-collection.zh.md:1-183]()`.
- **Content Prefetching**: Markdown files are cached in memory via `fetchDocContent()` to ensure near-instant navigation across documentation pages `[website/src/pages/Docs/navigation.ts:151-175]()`.

Sources:
- `[website/src/pages/Blog/blogData.ts:8-105]()`
- `[website/public/blog/qwenpaw-developer-day-collection.en.md:1-151]()`
- `[website/public/blog/qwenpaw-developer-day-collection.zh.md:1-183]()`
- `[website/src/pages/Docs/navigation.ts:151-175]()`
- `[website/src/index.css:5-23]()`
- `[website/scripts/spa-fallback-pages.mjs:7-63]()`

---

## Internationalization (i18n)

QwenPaw uses a JSON-based localization system managed via `i18next`, supporting English (`en`), Chinese (`zh`), and Portuguese (`pt-BR`) `[website/src/i18n/locales/en.json:1-13]()`, `[website/src/i18n/locales/zh.json:1-13]()`, `[website/src/i18n/locales/pt-BR.json:1-13]()`.

Title: "Internationalization Subsystem Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ZH["zhJson \"website/src/i18n/locales/zh.json\""]
        EN["enJson \"website/src/i18n/locales/en.json\""]
        PT["ptJson \"website/src/i18n/locales/pt-BR.json\""]
    end

    subgraph "CodeEntitySpace"
        I18N["i18nextInstance \"website/src/i18n/index.ts\""]
        SiteLang["SiteLanguageContext \"website/src/i18n/SiteLanguageContext.tsx\""]
        Hook["useTranslation \"website/src/components/Nav.tsx:72\""]
        UI["ReactUI \"website/src/components/Nav.tsx\""]
    end

    ZH --> I18N
    EN --> I18N
    PT --> I18N
    I18N --> SiteLang
    SiteLang --> Hook
    Hook -->|"t('nav.docs')"| UI
```
The system supports localized strings for all UI elements, project slogans, and technical terminology `[website/src/i18n/locales/en.json:28-38]()`, handling SEO metadata via localized `og:description` tags in the root HTML document `[website/index.html:7-46]()`.

Sources:
- `[website/src/i18n/SiteLanguageContext.tsx:1-20]()`
- `[website/src/i18n/locales/en.json:1-38]()`
- `[website/index.html:7-46]()`

---

## Sub-topics & Child Pages

This is a parent page. For deep technical details on agent persona files, workspace file editors, and community contribution pipelines, explore the following child pages:

- [Agent Persona & Workspace Files](#10.1) — Detailed specifications on agent identity files (`SOUL.md`, `AGENTS.md`, `PROFILE.md`, `HEARTBEAT.md`), prompt contributor pipelines, the workspace file editor, and recursive file watchers.
- [Contributing & Community](#10.2) — Guidelines for contributing code and documentation, PR and issue templates, pre-commit hooks, release duty rotations, real-behavior-proof policies, and instructions for integrating new providers and channels.

Sources:
- `[website/public/docs/console.en.md:212-241]()`
- `[website/public/docs/console.zh.md:210-241]()`

---

# Page: Agent Persona & Workspace Files

# Agent Persona & Workspace Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/authHeaders.ts](console/src/api/authHeaders.ts)
- [console/src/api/modules/workspace.test.ts](console/src/api/modules/workspace.test.ts)
- [console/src/api/modules/workspace.ts](console/src/api/modules/workspace.ts)
- [console/src/stores/agentStore.ts](console/src/stores/agentStore.ts)
- [src/qwenpaw/agents/command_handler.py](src/qwenpaw/agents/command_handler.py)
- [src/qwenpaw/agents/context/__init__.py](src/qwenpaw/agents/context/__init__.py)
- [src/qwenpaw/agents/context/scroll/history.py](src/qwenpaw/agents/context/scroll/history.py)
- [src/qwenpaw/agents/context/scroll/manager.py](src/qwenpaw/agents/context/scroll/manager.py)
- [src/qwenpaw/agents/context/scroll/recall_tool.py](src/qwenpaw/agents/context/scroll/recall_tool.py)
- [src/qwenpaw/agents/context/scroll/repl.py](src/qwenpaw/agents/context/scroll/repl.py)
- [src/qwenpaw/agents/context/scroll/sync.py](src/qwenpaw/agents/context/scroll/sync.py)
- [src/qwenpaw/app/routers/workspace.py](src/qwenpaw/app/routers/workspace.py)
- [src/qwenpaw/runtime/builder.py](src/qwenpaw/runtime/builder.py)
- [src/qwenpaw/runtime/prompt_contributors.py](src/qwenpaw/runtime/prompt_contributors.py)
- [tests/integration/test_agent_scoped_misc.py](tests/integration/test_agent_scoped_misc.py)
- [tests/integration/test_agent_scoped_routing.py](tests/integration/test_agent_scoped_routing.py)
- [tests/integration/test_contract_batch_workspace.py](tests/integration/test_contract_batch_workspace.py)
- [tests/integration/test_multi_agent_lifecycle.py](tests/integration/test_multi_agent_lifecycle.py)
- [tests/integration/test_skills_agent_scoped.py](tests/integration/test_skills_agent_scoped.py)
- [tests/integration/test_skills_pool.py](tests/integration/test_skills_pool.py)
- [tests/integration/test_workspace_files.py](tests/integration/test_workspace_files.py)
- [tests/integration/test_workspace_router_files.py](tests/integration/test_workspace_router_files.py)
- [tests/unit/agents/context/test_history_store.py](tests/unit/agents/context/test_history_store.py)
- [tests/unit/agents/context/test_scroll_first_run.py](tests/unit/agents/context/test_scroll_first_run.py)
- [tests/unit/agents/context/test_scroll_manager.py](tests/unit/agents/context/test_scroll_manager.py)
- [tests/unit/agents/test_command_handler.py](tests/unit/agents/test_command_handler.py)
- [tests/unit/app/routers/test_tools_router.py](tests/unit/app/routers/test_tools_router.py)
- [tests/unit/app/routers/test_workspace_router.py](tests/unit/app/routers/test_workspace_router.py)
- [tests/unit/app/routers/test_workspace_router_agent_surface.py](tests/unit/app/routers/test_workspace_router_agent_surface.py)
- [tests/unit/app/routers/test_workspace_router_file_ops.py](tests/unit/app/routers/test_workspace_router_file_ops.py)
- [tests/unit/app/routers/test_workspace_router_fs_helpers.py](tests/unit/app/routers/test_workspace_router_fs_helpers.py)
- [tests/unit/runtime/test_builder_scroll_migration.py](tests/unit/runtime/test_builder_scroll_migration.py)
- [tests/unit/runtime/test_prompt_contributors.py](tests/unit/runtime/test_prompt_contributors.py)
- [website/public/docs/context.en.md](website/public/docs/context.en.md)
- [website/public/docs/context.zh.md](website/public/docs/context.zh.md)

</details>



## Purpose and Scope
This page documents the technical implementation of agent identity definition, workspace file management, the prompt contributor pipeline, and recursive file synchronization in QwenPaw. It covers the role of persona files (`SOUL.md`, `AGENTS.md`, `PROFILE.md`, and `HEARTBEAT.md`), how `PromptManager` assembles them via `SyncPromptContributor` implementations, the FastAPI workspace API router (`src/qwenpaw/app/routers/workspace.py`), and workspace file services.

Sources: [src/qwenpaw/runtime/prompt_contributors.py:1-18]()

---

## 1. Persona Definition Files & YAML Frontmatter Processing

QwenPaw agents derive their behavior, identity, and operational limits from Markdown files located in the agent workspace. The default system prompt files are defined as a tuple containing `AGENTS.md`, `SOUL.md`, and `PROFILE.md` [src/qwenpaw/runtime/prompt_contributors.py:37-37]().

The backend reads these files utilizing `_read_prompt_file`, which resolves paths relative to the workspace root, prevents directory traversal attacks, and strips `---`-delimited YAML frontmatter blocks before injecting the body text into prompt assembly [src/qwenpaw/runtime/prompt_contributors.py:53-90]().

| File Name | Purpose | Implementation Reference |
| :--- | :--- | :--- |
| `SOUL.md` | Core agent identity, behavioral principles, and tone. | [src/qwenpaw/runtime/prompt_contributors.py:180-194]() |
| `AGENTS.md` | Operating manual, safety constraints, tool usage rules, and heartbeat integration. | [src/qwenpaw/runtime/prompt_contributors.py:148-178]() |
| `PROFILE.md` | Specific agent characteristics and persistent attributes. | [src/qwenpaw/runtime/prompt_contributors.py:37-37]() |
| `HEARTBEAT.md` | Periodic attention checks and proactive background task instructions. | [src/qwenpaw/runtime/prompt_contributors.py:109-118]() |

Sources: [src/qwenpaw/runtime/prompt_contributors.py:37-90](), [src/qwenpaw/runtime/prompt_contributors.py:148-194]()

---

## 2. Prompt Contributor Pipeline

System prompts are assembled dynamically during request execution via `PromptManager` and a series of `SyncPromptContributor` classes implemented in `src/qwenpaw/runtime/prompt_contributors.py` [src/qwenpaw/runtime/prompt_contributors.py:2-29](). Each contributor executes according to a defined `priority` order, injecting specific segments into the overall context given a `HookContext` object [src/qwenpaw/runtime/prompt_contributors.py:138-194]().

### Key Contributor Classes
*   `ProtectedExecutionContractContributor`: Injects the protected execution and authorization contract at priority `5` [src/qwenpaw/runtime/prompt_contributors.py:138-146](). The content is defined in `PROTECTED_EXECUTION_CONTRACT_PROMPT` [src/qwenpaw/runtime/protected_prompt.py:1-49]().
*   `AgentsMdContributor`: Loads `AGENTS.md`, processes conditional heartbeat and memory sections, and assigns priority `10` [src/qwenpaw/runtime/prompt_contributors.py:148-178](). The heartbeat section is conditionally included based on `heartbeat_enabled` [src/qwenpaw/runtime/prompt_contributors.py:162-166]().
*   `SoulMdContributor`: Loads `SOUL.md` at priority `20` [src/qwenpaw/runtime/prompt_contributors.py:180-194]().

### Diagram: Natural Language Space to Code Entity Space - Prompt Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Soul["SOUL.md Core Identity"]
        NL_Agents["AGENTS.md Operating Manual"]
        NL_Profile["PROFILE.md Agent Profile"]
        NL_Heartbeat["HEARTBEAT.md Proactive Tasks"]
        NL_Contract["Protected Execution Contract"]
    end

    subgraph "Code_Entity_Space"
        PM["PromptManager src/qwenpaw/runtime/prompt_manager.py"]
        SC1["SoulMdContributor src/qwenpaw/runtime/prompt_contributors.py:180"]
        SC2["AgentsMdContributor src/qwenpaw/runtime/prompt_contributors.py:148"]
        SC3["ProtectedExecutionContractContributor src/qwenpaw/runtime/prompt_contributors.py:138"]
        RFP["_read_prompt_file src/qwenpaw/runtime/prompt_contributors.py:53"]
        HEARTBEAT_PROC["_process_heartbeat_section src/qwenpaw/runtime/prompt_contributors.py:109"]
        MEMORY_PROC["_process_memory_section src/qwenpaw/runtime/prompt_contributors.py:119"]
    end

    NL_Soul --> SC1
    NL_Agents --> SC2
    NL_Profile --> SC2
    NL_Heartbeat --> SC2
    NL_Contract --> SC3

    SC1 --> RFP
    SC2 --> RFP
    SC3 --> PM

    RFP --> SC1
    RFP --> SC2

    SC2 --> HEARTBEAT_PROC
    SC2 --> MEMORY_PROC

    SC1 --> PM
    SC2 --> PM
```
Sources: [src/qwenpaw/runtime/prompt_contributors.py:27-194](), [src/qwenpaw/runtime/protected_prompt.py:1-49]()

---

## 3. Workspace File Management & Editor

The backend FastAPI application exposes file management endpoints via workspace services (`src/qwenpaw/app/routers/workspace.py`) and agent metadata managers (`AgentMdManager`).

### Backend API (`src/qwenpaw/app/routers/workspace.py`)
The `workspace` router handles file operations for agent workspaces.
*   `list_working_files`: Lists all Markdown files in the active agent's workspace [src/qwenpaw/app/routers/workspace.py:137-160](). It uses `AgentMdManager` to retrieve file metadata [src/qwenpaw/app/routers/workspace.py:149-156]().
*   `read_working_file`: Reads the content of a specified Markdown file from the workspace [src/qwenpaw/app/routers/workspace.py:162-185]().
*   `write_working_file`: Creates or updates a Markdown file in the workspace [src/qwenpaw/app/routers/workspace.py:187-210]().

Sources: [src/qwenpaw/app/routers/workspace.py:137-210]()

### Diagram: Natural Language Space to Code Entity Space - Workspace Management
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UI_Editor["Workspace File Editor UI"]
        File_Tree["Folder & File Navigation"]
        File_Content_Display["File Content Display/Edit"]
    end

    subgraph "Code_Entity_Space"
        API_W["workspaceApi.listDirectory console/src/api/modules/workspace.ts:68"]
        API_R["workspaceApi.loadFileText console/src/api/modules/workspace.ts:110"]
        API_WR["workspaceApi.saveFileContent console/src/api/modules/workspace.ts:161"]
        ROUTER_W_LIST["list_working_files src/qwenpaw/app/routers/workspace.py:137"]
        ROUTER_W_READ["read_working_file src/qwenpaw/app/routers/workspace.py:162"]
        ROUTER_W_WRITE["write_working_file src/qwenpaw/app/routers/workspace.py:187"]
        AMM["AgentMdManager src/qwenpaw/agents/memory/agent_md_manager.py"]
    end

    UI_Editor --> API_W
    UI_Editor --> API_R
    UI_Editor --> API_WR

    API_W --> ROUTER_W_LIST
    API_R --> ROUTER_W_READ
    API_WR --> ROUTER_W_WRITE

    ROUTER_W_LIST --> AMM
    ROUTER_W_READ --> AMM
    ROUTER_W_WRITE --> AMM

    File_Tree --> ROUTER_W_LIST
    File_Content_Display --> ROUTER_W_READ
    File_Content_Display --> ROUTER_W_WRITE
```
Sources: [src/qwenpaw/app/routers/workspace.py:137-210](), [console/src/api/modules/workspace.ts:68-185]()

---

## 4. Recursive File Watcher & Hot-Reloading

File synchronization relies on asynchronous file watching via `watchfiles` (`awatch`) and snapshot caching mechanisms [src/qwenpaw/app/routers/workspace.py:35-35](). The snapshot cache (`get_file_snapshot_cache()`) caches prompt and workspace file reads to minimize disk I/O overhead during agent turn execution [src/qwenpaw/runtime/prompt_contributors.py:76-78](). Changes to workspace files or configuration trigger scheduled reloads through `schedule_agent_reload` [src/qwenpaw/app/routers/workspace.py:38-38]().

Sources: [src/qwenpaw/app/routers/workspace.py:35-38](), [src/qwenpaw/runtime/prompt_contributors.py:76-78]()

---

# Page: Contributing & Community

# Contributing & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/actions/get-version/action.yml](.github/actions/get-version/action.yml)
- [.github/actions/verify-tauri-macos/action.yml](.github/actions/verify-tauri-macos/action.yml)
- [.github/actions/verify-tauri-windows/action.yml](.github/actions/verify-tauri-windows/action.yml)
- [.github/codeql-config.yml](.github/codeql-config.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/release-duty-roster.yml](.github/release-duty-roster.yml)
- [.github/rulesets/main-required-checks.json](.github/rulesets/main-required-checks.json)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/creator-app-tests.yml](.github/workflows/creator-app-tests.yml)
- [.github/workflows/creator-release.yml](.github/workflows/creator-release.yml)
- [.github/workflows/e2e-smoke.yml](.github/workflows/e2e-smoke.yml)
- [.github/workflows/first-time-contributor-welcome.yml](.github/workflows/first-time-contributor-welcome.yml)
- [.github/workflows/frontend-tests.yml](.github/workflows/frontend-tests.yml)
- [.github/workflows/issue-welcome.yml](.github/workflows/issue-welcome.yml)
- [.github/workflows/npm-format.yml](.github/workflows/npm-format.yml)
- [.github/workflows/pr-size.yml](.github/workflows/pr-size.yml)
- [.github/workflows/pr-spam-gate.yml](.github/workflows/pr-spam-gate.yml)
- [.github/workflows/pr-welcome.yml](.github/workflows/pr-welcome.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/real-behavior-proof.yml](.github/workflows/real-behavior-proof.yml)
- [.github/workflows/release-duty.yml](.github/workflows/release-duty.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_zh.md](CONTRIBUTING_zh.md)
- [scripts/README.md](scripts/README.md)
- [scripts/github/real_behavior_proof_check.py](scripts/github/real_behavior_proof_check.py)
- [scripts/github/real_behavior_proof_policy.py](scripts/github/real_behavior_proof_policy.py)
- [scripts/run_tests.py](scripts/run_tests.py)
- [tests/unit/github/test_real_behavior_proof_check.py](tests/unit/github/test_real_behavior_proof_check.py)
- [tests/unit/github/test_real_behavior_proof_policy.py](tests/unit/github/test_real_behavior_proof_policy.py)
- [tests/unit/test_run_tests_script.py](tests/unit/test_run_tests_script.py)

</details>



## Purpose & Scope

This page defines the contribution guidelines, architectural extension patterns, PR lifecycle governance, automated quality gates, real-behavior-proof validation policies, and release duty rotation workflows for the QwenPaw project. It is intended for developers contributing backend logic, frontend modules, model providers, communication channels, or modular skills to the codebase.

Sources: `[CONTRIBUTING.md:1-8]`, `[CONTRIBUTING_zh.md:1-8]`

---

## Contribution Workflow & Governance

QwenPaw enforces a structured contribution lifecycle managed through GitHub Actions automation and local validation pipelines to maintain code quality across its Python backend and React frontend.

### Issue & PR Lifecycle and Spam Gates
Before submitting code, contributors must check existing open issues or create new proposals to align with project direction `[CONTRIBUTING.md:15-21]()`. Automated GitHub workflows govern repository health:
- **Spam Gate**: Non-maintainers with more than 10 open issues or pull requests trigger the spam gate evaluation workflow `[.github/workflows/pr-welcome.yml:26-57]()`, `[.github/workflows/issue-welcome.yml:34-64]()`. Exceeding this limit results in automatic closure with a `Close-and-review-later` label and an explanatory warning comment `[.github/workflows/pr-welcome.yml:57-84]()`, `[.github/workflows/issue-welcome.yml:66-93]()`. Repository collaborators holding `admin` or `maintain` permissions bypass this threshold `[.github/workflows/pr-welcome.yml:31-41]`, `[.github/workflows/issue-welcome.yml:39-50]()`.
- **PR Size Labeling**: Pull requests are automatically analyzed for diff volume (additions plus deletions) and labeled via `[.github/workflows/pr-size.yml:49-58]()` into sizing buckets (`size/XS` through `size/XXXL`) to assist maintainers in review prioritization `[.github/workflows/pr-size.yml:81-106]()`.
- **Welcome Integration**: Automated bots welcome first-time contributors and prompt for metadata upon PR merging `[.github/workflows/pr-welcome.yml:16-107]()`, `[.github/workflows/first-time-contributor-welcome.yml:1-49]()`.

Title: "Pull Request Governance and Spam Gate Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ExternalContributorOpenPR"]
        B["SpamGateEvaluation"]
        C["SizeBucketAssignment"]
    end

    subgraph "CodeEntitySpace"
        D[".github/workflows/pr-welcome.yml"]
        E[".github/workflows/issue-welcome.yml"]
        F[".github/workflows/pr-size.yml"]
    end

    A --> D
    B -- "checked_by" --> D
    B -- "issue_checked_by" --> E
    C -- "calculated_by" --> F
```
Sources: `[CONTRIBUTING.md:11-21]`, `[.github/workflows/pr-welcome.yml:1-143]`, `[.github/workflows/issue-welcome.yml:1-148]`, `[.github/workflows/pr-size.yml:1-107]`, `[.github/workflows/first-time-contributor-welcome.yml:1-49]()`

### Quality Gates & Pre-commit Hooks
Contributors must execute static analysis and formatting checks locally before submitting code `[CONTRIBUTING.md:70-76]()`. The repository defines enforcement rules via `[.pre-commit-config.yaml]()`:
```bash
pip install -e ".[dev,test,full]"
pre-commit install
pre-commit run --all-files
pytest
```
- **Pre-commit Hooks**: Configured linters and checkers in `[.pre-commit-config.yaml]()` include code style enforcement and static checks.
- **CI Workflows**: Automated tests run via `[.github/workflows/pre-commit.yml:1-91]()` and `[.github/workflows/frontend-tests.yml:1-154]()`, enforcing lint checks and Vitest test coverage ratchets.

Title: "Quality Gates Natural Language to Code Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DeveloperLocalPush"]
        B["PreCommitConfigurationRules"]
        C["FrontendTestExecution"]
    end

    subgraph "CodeEntitySpace"
        D[".pre-commit-config.yaml"]
        E[".github/workflows/pre-commit.yml"]
        F[".github/workflows/frontend-tests.yml"]
    end

    A --> E
    B -- "enforced_by" --> D
    C -- "invoked_via" --> F
```
Sources: `[CONTRIBUTING.md:68-86]`, `[.pre-commit-config.yaml]()`, `[.github/workflows/pre-commit.yml:1-92]`, `[.github/workflows/frontend-tests.yml:1-154]()`

### Real-Behavior-Proof Policy
External contributions must validate their modifications using the Real-Behavior-Proof policy executed by `[.github/workflows/real-behavior-proof.yml:1-95]()` and validated via `[scripts/github/real_behavior_proof_policy.py]()`.

- **Evidence Validation**: Pull request bodies are evaluated using `evaluate_pull_request_context()` in `[scripts/github/real_behavior_proof_policy.py]()` to verify the presence of a problem description and an `## Evidence` section containing terminal output, screenshots, or CI artifact links `[tests/unit/github/test_real_behavior_proof_policy.py:32-132]()`.
- **Privileged Exemption**: Authors with elevated permissions skip the check entirely `[scripts/github/real_behavior_proof_policy.py]()`, `[tests/unit/github/test_real_behavior_proof_policy.py:187-210]()`.
- **Label Management**: Missing evidence prompts the workflow to apply the `triage: needs-pr-context` label `[.github/workflows/real-behavior-proof.yml:63-68]()`; valid evidence submissions result in the automatic removal of this label `[.github/workflows/real-behavior-proof.yml:88-93]()`.

Sources: `[.github/workflows/real-behavior-proof.yml:1-96]`, `[scripts/github/real_behavior_proof_policy.py]()`, `[tests/unit/github/test_real_behavior_proof_policy.py:1-210]`, `[.github/PULL_REQUEST_TEMPLATE.md:50-73]()`

### Release Duty Rota
QwenPaw manages release responsibilities via an automated workflow defined in `[.github/workflows/release-duty.yml:1-195]()` and a rotation roster stored in `[.github/release-duty-roster.yml]()`.
- **Rotation Calculation**: The release duty workflow derives the active rotation index by counting releases published prior to the current tag (`idx = len(previous)`) `[.github/workflows/release-duty.yml:132-138]()`.
- **Platform Assignees**: Assignees for platforms (`pypi`, `docker`, `macos`, `windows`) are assigned sequentially from the roster based on the computed modulo index `[.github/workflows/release-duty.yml:145-155]()`.

Sources: `[.github/workflows/release-duty.yml:1-195]`, `[.github/release-duty-roster.yml]()`

---

## Technical Extension Patterns

### Adding New Model Providers
QwenPaw supports extensible model providers `[CONTRIBUTING.md:95-111]()`. Contributed providers must satisfy specific architectural criteria:
1. **API Compatibility**: Must be natively compatible with OpenAI `chat.completions` or Anthropic `messages` endpoints `[CONTRIBUTING.md:101]()`.
2. **Implementation**: Define a provider implementation class and register it inside `src/qwenpaw/providers/provider_manager.py` `[CONTRIBUTING.md:104-105]()`.
3. **Verification**: Include tested models, capability tags, and chat session screenshots in the pull request `[CONTRIBUTING.md:108-110]()`.

Sources: `[CONTRIBUTING.md:95-112]()`

### Adding New Channels
Channels integrate QwenPaw with external messaging platforms `[CONTRIBUTING.md:114-127]()`. All channels adhere to a unified in-process data contract.

- **Base Subclass**: Implement a subclass of `BaseChannel` located in `src/qwenpaw/app/channels/base.py` setting the unique `channel` class attribute `[CONTRIBUTING.md:119-120]()`.
- **Payload Contract**: Normalize inbound traffic from platform payloads into `content_parts` (`TextContent`, `ImageContent`, `FileContent`) wrapped inside `AgentRequest` objects `[CONTRIBUTING.md:118]()`.
- **Registry Registration**: Register built-in channels within `src/qwenpaw/app/channels/registry.py` `[CONTRIBUTING.md:123]()`.

Sources: `[CONTRIBUTING.md:114-127]`, `[CONTRIBUTING_zh.md:114-128]()`

### Adding Base Skills
Skills encapsulate modular agent capabilities `[CONTRIBUTING.md:130-180]()`.
- **Directory Layout**: Each skill resides in a dedicated directory under `src/qwenpaw/agents/skills/<skill_name>/` containing a `SKILL.md` file with YAML front matter (`name`, `description`), alongside optional `references/` and `scripts/` subdirectories `[CONTRIBUTING.md:134-137]()`.
- **Trigger Parsing**: The LLM relies on explicit trigger phrases in the `description` field to match user intents to skill execution contexts `[CONTRIBUTING.md:143-155]()`.

Sources: `[CONTRIBUTING.md:130-180]()`

---

## Community Channels & Resources

QwenPaw maintains open channels for global collaboration:
- **GitHub**: Code repository, issue tracking, and pull request reviews `[CONTRIBUTING.md:7]()`.
- **Documentation**: Official portal hosted at `https://qwenpaw.agentscope.io/` `[CONTRIBUTING.md:7]()`.
- **Community Support**: Global and regional developer channels for technical discussion and assistance.

Sources: `[CONTRIBUTING.md:1-8]`, `[CONTRIBUTING_zh.md:1-10]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ru.md](README_ru.md)
- [README_vi.md](README_vi.md)
- [README_zh.md](README_zh.md)
- [src/qwenpaw/__version__.py](src/qwenpaw/__version__.py)
- [src/qwenpaw/agents/context/decision_compaction.py](src/qwenpaw/agents/context/decision_compaction.py)
- [src/qwenpaw/agents/context/overflow_recovery.py](src/qwenpaw/agents/context/overflow_recovery.py)
- [src/qwenpaw/agents/model_factory.py](src/qwenpaw/agents/model_factory.py)
- [src/qwenpaw/agents/react_agent.py](src/qwenpaw/agents/react_agent.py)
- [src/qwenpaw/agents/utils/message_request_normalizer.py](src/qwenpaw/agents/utils/message_request_normalizer.py)
- [src/qwenpaw/exceptions.py](src/qwenpaw/exceptions.py)
- [src/qwenpaw/providers/capping_formatter.py](src/qwenpaw/providers/capping_formatter.py)
- [src/qwenpaw/providers/error_utils.py](src/qwenpaw/providers/error_utils.py)
- [src/qwenpaw/providers/model_capability_cache.py](src/qwenpaw/providers/model_capability_cache.py)
- [src/qwenpaw/providers/model_error_policy.py](src/qwenpaw/providers/model_error_policy.py)
- [src/qwenpaw/providers/model_resolution.py](src/qwenpaw/providers/model_resolution.py)
- [src/qwenpaw/utils/image_resize.py](src/qwenpaw/utils/image_resize.py)
- [tests/unit/agents/context/test_decision_compaction.py](tests/unit/agents/context/test_decision_compaction.py)
- [tests/unit/agents/test_context_overflow_recovery.py](tests/unit/agents/test_context_overflow_recovery.py)
- [tests/unit/agents/test_create_model_and_formatter_override.py](tests/unit/agents/test_create_model_and_formatter_override.py)
- [tests/unit/agents/test_cross_provider_normalization.py](tests/unit/agents/test_cross_provider_normalization.py)
- [tests/unit/agents/test_message_request_normalizer.py](tests/unit/agents/test_message_request_normalizer.py)
- [tests/unit/agents/test_model_factory_message_normalization.py](tests/unit/agents/test_model_factory_message_normalization.py)
- [tests/unit/agents/test_model_factory_video_capping.py](tests/unit/agents/test_model_factory_video_capping.py)
- [tests/unit/agents/test_react_agent_audio_fallback.py](tests/unit/agents/test_react_agent_audio_fallback.py)
- [tests/unit/agents/test_react_agent_media_strip.py](tests/unit/agents/test_react_agent_media_strip.py)
- [tests/unit/providers/test_capping_formatter.py](tests/unit/providers/test_capping_formatter.py)
- [tests/unit/providers/test_model_error_policy.py](tests/unit/providers/test_model_error_policy.py)
- [tests/unit/providers/test_model_metadata.py](tests/unit/providers/test_model_metadata.py)
- [website/public/docs/comparison.en.md](website/public/docs/comparison.en.md)
- [website/public/docs/comparison.zh.md](website/public/docs/comparison.zh.md)
- [website/public/docs/config.en.md](website/public/docs/config.en.md)
- [website/public/docs/config.zh.md](website/public/docs/config.zh.md)
- [website/public/docs/memory-evolving-and-proactive.en.md](website/public/docs/memory-evolving-and-proactive.en.md)
- [website/public/docs/memory-evolving-and-proactive.zh.md](website/public/docs/memory-evolving-and-proactive.zh.md)
- [website/public/docs/memory.en.md](website/public/docs/memory.en.md)
- [website/public/docs/memory.zh.md](website/public/docs/memory.zh.md)
- [website/public/docs/roadmap.en.md](website/public/docs/roadmap.en.md)
- [website/public/docs/roadmap.zh.md](website/public/docs/roadmap.zh.md)
- [website/public/release-notes/v2.0.1.md](website/public/release-notes/v2.0.1.md)
- [website/public/release-notes/v2.0.1.zh.md](website/public/release-notes/v2.0.1.zh.md)
- [website/public/release-notes/v2.1.0.md](website/public/release-notes/v2.1.0.md)
- [website/public/release-notes/v2.1.0.zh.md](website/public/release-notes/v2.1.0.zh.md)
- [website/public/release-notes/v2.2.2.md](website/public/release-notes/v2.2.2.md)
- [website/public/release-notes/v2.2.2.zh.md](website/public/release-notes/v2.2.2.zh.md)
- [website/src/pages/ReleaseNotes.tsx](website/src/pages/ReleaseNotes.tsx)
- [website/src/pages/releaseNotesData.ts](website/src/pages/releaseNotesData.ts)

</details>



## Purpose and Scope

This page provides technical definitions, architectural explanations, and implementation pointers for core codebase-specific terms and domain concepts within the QwenPaw ecosystem. It serves as a comprehensive reference for onboarding engineers to bridge the gap between high-level natural language concepts and their underlying code entities.

Sources:
*   [README.md:1-44]()
*   [website/public/docs/config.en.md:1-14]()

---

## Core Architectural Concepts

### Agent (`QwenPawAgent`)
The primary execution entity in QwenPaw. Unlike a stateless LLM wrapper, a QwenPaw Agent is a persistent entity equipped with its own workspace, memory, and configuration.
*   **Implementation**: Defined by `QwenPawAgent`, which extends the AgentScope `Agent` class and incorporates `CodingModeMixin` for software development tasks [src/qwenpaw/agents/react_agent.py:42-49]().
*   **Initialization**: Delegated to `AgentBuilder`, accepting dependencies as constructor parameters [src/qwenpaw/agents/react_agent.py:7-10]().
*   **Execution Loop**: Utilizes a ReAct (Reasoning and Acting) loop to process messages, execute tools, and handle media fallbacks [src/qwenpaw/agents/react_agent.py:2-10]().

Sources:
*   [src/qwenpaw/agents/react_agent.py:2-49]()

### Skill
A high-level capability provided to an agent. It represents a bundle of functionality that can be dynamically loaded into an agent's workspace.
*   **Skill System**: The `QwenPawAgent` dynamically loads skills from the working directory and registers them to the agent's toolkit [src/qwenpaw/agents/react_agent.py:35-36]().
*   **Skill Pool**: A global shared repository of skills managed by the backend and exposed via the UI.
*   **Storage**: Metadata for skills is persisted in `skill.json` files within the agent workspace or global pool [website/public/docs/config.zh.md:41-48]().

Sources:
*   [src/qwenpaw/agents/react_agent.py:35-36]()
*   [website/public/docs/config.zh.md:41-48]()

### Channel
An abstraction layer that allows QwenPaw to communicate over various messaging platforms.
*   **Base Class**: `BaseChannel` defines the lifecycle and message handling logic for all integrations.
*   **Platform Support**: Includes specialized implementations for DingTalk, Feishu, WeChat, Discord, Telegram, SIP/VoIP, etc.
*   **Configuration**: Handled globally and per-agent via workspace configuration files.

Sources:
*   [README.md:32-42]()

---

## Relationship: Natural Language to Code Entities

The following diagrams illustrate how user-facing concepts map to specific classes and files in the codebase, bridging natural language spaces to code entity spaces.

### Diagram 1: Message Flow and Model Normalization
This diagram shows how a user's natural language input is transformed through the channel layer, normalized for specific LLM providers, and executed via the model factory and retry wrapper.

```mermaid
graph TD
    User["UserInput"] --> Channel["BaseChannel"]
    Channel --> Agent["QwenPawAgent"]
    
    subgraph Execution_Context
        Agent --> ModelFactory["create_model_and_formatter"]
        ModelFactory --> Normalizer["normalize_messages_for_model_request"]
        ModelFactory --> RetryModel["RetryChatModel"]
    end
    
    RetryModel --> ProviderManager["ProviderManager"]
    ProviderManager --> LLM["UpstreamLLMAPI"]
```
Sources:
*   [src/qwenpaw/agents/react_agent.py:2-49]()
*   [src/qwenpaw/agents/model_factory.py:4-50]()
*   [src/qwenpaw/providers/retry_chat_model.py:28-35]()
*   [src/qwenpaw/agents/utils/message_request_normalizer.py]()

### Diagram 2: Scroll Context & Memory Management
This diagram bridges the concept of "Long-term Memory" and "Scroll Context" to their concrete runtime implementations in `ScrollContextManager` and storage components.

```mermaid
graph LR
    subgraph Natural_Language_Space
        ScrollCtx["ScrollContext"]
        LongTermMem["LongTermMemoryReMe"]
    end

    subgraph Code_Entity_Space
        Scm["ScrollContextManager"]
        History["HistoryStore"]
        EvictionIndex["EvictionIndex"]
        RMM["ReMeLightMemoryManager"]
    end

    ScrollCtx --> Scm
    Scm --> History
    Scm --> EvictionIndex
    LongTermMem --> RMM
```
Sources:
*   [src/qwenpaw/agents/context/scroll/manager.py]()
*   [src/qwenpaw/agents/context/scroll/history_store.py]()
*   [src/qwenpaw/agents/context/scroll/eviction_index.py]()
*   [src/qwenpaw/memory/reme_light.py]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent OS** | The overarching architecture of QwenPaw, emphasizing resource management, governance, and sandboxing for agents. | |
| **ACP** | **Agent Communication Protocol**. Protocol for delegating tasks to external runners. Defined by `ACPAgentConfig`. | [src/qwenpaw/config/config.py:220-227]() |
| **MCP** | **Multi-Capability Protocol**. A protocol for integrating external tools and capabilities, often used by the Driver subsystem. | |
| **ReMe** | **Recall Memory**. The memory system powered by `reme-ai` for long-term knowledge retrieval and self-evolving personal knowledge base. | [website/public/docs/memory.en.md:3-3]() |
| **Scroll Context** | A memory strategy that stores full verbatim history with an eviction index, allowing for recall without summarization loss. | [src/qwenpaw/agents/context/scroll/manager.py:79-110]() |
| **Loop Engineering** | A system providing advanced agent loop templates (e.g., Coding Mode, Mission Mode) with composable approval gates. The `LOOP_CONTINUATION_MESSAGE_TAG` is used for loop control. | [src/qwenpaw/constant.py:45-45]() |
| **Tool Guard** | Security engine that blocks dangerous commands via security guard modules, using pattern-based detection and approval flows. The `ToolGuardMixin` integrates this into agents. | [src/qwenpaw/security/tool_guard/utils.py]() |
| **Driver** | A protocol-neutral capability layer over MCP, handling credential management and policy enforcement for tools. | |
| **PawApp** | A mini-application platform within QwenPaw, allowing for user-editable agent modes and plugins. Managed via the App Center. | |
| **SessionOwnerToken** | A token used for authentication and authorization, typically associated with a user session. | |
| **Desktop OS Shell** | A frontend feature (`/os` route) that provides a desktop-like environment within the QwenPaw console, allowing windowed apps, a dock, launcher, and wallpapers. | |
| **Checkpoints** | Conversation-level snapshots that allow users to save and restore the state of a conversation. | |
| **SIP Channel** | A channel integration for Session Initiation Protocol (VoIP) communication. | |
| **Visual Compression** | A process within the memory system to reduce the size of visual media (images, videos) to fit within context windows, often involving resizing or summarization. Implemented via `resize_base64_image`. | [src/qwenpaw/utils/image_resize.py:68-69]() |
| **GovernancePolicy** | A system for defining and enforcing security and resource usage policies across agents and tools. | [src/qwenpaw/governance/policy.py]() |
| **Coding Mode** | A specialized agent state for software development, providing AST search and LSP tools. Integrated via `CodingModeMixin`. | [src/qwenpaw/agents/react_agent.py:42-42]() |
| **Mission Mode** | Autonomous multi-step execution loop for complex goals. | |
| **Provider** | An abstraction for LLM services managed by `ProviderManager`. | [src/qwenpaw/agents/model_factory.py:49-50]() |
| **Workspace** | The local directory containing an agent's files, memory, and local configuration. | [website/public/docs/config.en.md:21-46]() |
| **Heartbeat** | A scheduled mechanism for agents to perform proactive tasks or self-reflection. Uses `HEARTBEAT_DEFAULT_EVERY` constant. | [src/qwenpaw/config/config.py:42-42]() |
| **LSP Integration** | Integration with Language Server Protocol for code intelligence (go-to-definition, etc.). | |
| **ThinkingPreference** | Configuration settings controlling model reasoning behaviors, budgets, and relay mechanics within model parameters. | [src/qwenpaw/providers/provider.py:22-22]() |
| **plugin_<id> namespace** | Isolation boundary used by the plugin architecture to segment runtime states and dependencies. | [src/qwenpaw/constant.py:9-10]() |
| **DependencyGate** | Control mechanism ensuring required packages and dependencies are met before execution. | |

Sources:
*   [src/qwenpaw/config/config.py:42-227]()
*   [src/qwenpaw/agents/react_agent.py:42-42]()
*   [src/qwenpaw/agents/context/scroll/manager.py:79-110]()
*   [src/qwenpaw/constant.py:9-45]()
*   [src/qwenpaw/security/tool_guard/utils.py]()
*   [src/qwenpaw/utils/image_resize.py:68-69]()
*   [src/qwenpaw/governance/policy.py]()
*   [src/qwenpaw/agents/model_factory.py:49-50]()
*   [website/public/docs/config.en.md:21-46]()
*   [website/public/docs/memory.en.md:3-3]()
*   [src/qwenpaw/providers/provider.py:22-22]()

---

## Detailed Component Definitions

### ScrollContextManager
The `ScrollContextManager` implements the Scroll Context strategy as an injectable context manager rather than an agent subclass [src/qwenpaw/agents/context/scroll/manager.py:79-87]().
*   **Write-Through Persistence**: Every live turn is persisted to a durable `HistoryStore` as it enters the context window (`on_save`).
*   **Eviction Index**: When token pressure exceeds thresholds, past turns are folded into an in-context `EvictionIndex` backed by a continuation summary.

Sources:
*   [src/qwenpaw/agents/context/scroll/manager.py:79-166]()

### Model Factory & Normalization
The `model_factory.py` provides a unified factory for creating chat model instances and formatters based on configuration [src/qwenpaw/agents/model_factory.py:2-10]().
*   **Message Normalization**: Normalizes messages across providers via `normalize_messages_for_model_request` and handles media attachments, base64 encoding, and resizing [src/qwenpaw/agents/model_factory.py:45-75](). The `_stabilize_promoted_tool_result_media_identifiers` function ensures consistent media identifiers [src/qwenpaw/agents/model_factory.py:84-111]().
*   **Retry Wrapper**: Wrapped by `RetryChatModel` to handle transient API errors (rate limits, timeouts, connection drops) with exponential back-off and concurrency rate limiting (`LLMRateLimiter`) [src/qwenpaw/providers/retry_chat_model.py:2-24]().

Sources:
*   [src/qwenpaw/agents/model_factory.py:2-111]()
*   [src/qwenpaw/providers/retry_chat_model.py:2-56]()

### Environment & Configuration Constants
Environment variables and directory layouts are centralized via loader utilities and `constant.py` [src/qwenpaw/constant.py:13-112]().
*   **Working Directory (`WORKING_DIR`)**: Defaults to `~/.qwenpaw`, storing global configs, workspaces, and skill pools [src/qwenpaw/constant.py:47-47]().
*   **Secret Directory (`SECRET_DIR`)**: Defaults to `~/.qwenpaw.secret`, securing provider API keys and environment overrides.

Sources:
*   [src/qwenpaw/constant.py:13-112]()