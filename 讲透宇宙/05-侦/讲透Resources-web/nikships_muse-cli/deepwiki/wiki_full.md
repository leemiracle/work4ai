# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/hero.webp](assets/hero.webp)
- [assets/how-it-works.webp](assets/how-it-works.webp)
- [src/muse_cli/__init__.py](src/muse_cli/__init__.py)
- [src/muse_cli/__main__.py](src/muse_cli/__main__.py)
- [src/muse_cli/desc0.bin](src/muse_cli/desc0.bin)

</details>



## Purpose and Scope

`muse-cli` is a Python command-line client designed to interact with a personal `muse.ai` AI agent directly from the terminal [README.md:5-21](). It enables users to chat, monitor events, download files, and manage side chats, feeds, goals, ideas, and sessions without opening a browser [AGENTS.md:5-7](). 

This page serves as a parent overview of the `muse-cli` architecture and repository structure. For detailed installation guides, see [Installation and Getting Started](#1.1). For configuration files and environment variable references, see [Configuration and Environment Variables](#1.2).

Sources: `README.md:5-21`, `AGENTS.md:5-7`

---

## High-Level Architecture

The system bridges user inputs to a personal virtual machine (VM) via an authenticated, encrypted protocol stack. The client parses commands via Python's `argparse`, retrieves authentication tokens using browser cookies, establishes a secure WebSocket transport using the **Noise-XX** protocol framework, and frames messages using Protocol Buffers.

### System Architecture and Code Mapping

```mermaid
graph TD
    UserCLI["User CLI Entrypoint\nsrc/muse_cli/cli.py:main"] --> AuthLayer["Auth & Cookie Exporter\nsrc/muse_cli/browsers.py:load_cookies"]
    AuthLayer --> GatewayClient["Gateway Client\nsrc/muse_cli/gateway.py:Gateway"]
    GatewayClient --> NoiseTransport["Noise-XX WebSocket\nsrc/muse_cli/gateway.py:_read_frame"]
    NoiseTransport --> PersonalVM["Personal VM Gateway\n(Noise-XX / Protobuf)"]
    
    subgraph PythonClient ["muse-cli Python Package"]
        UserCLI
        AuthLayer
        GatewayClient
        NoiseTransport
    end
```
*Figure 1: High-level request lifecycle mapping natural language interactions to specific code entities.*

When a user executes a command, `src/muse_cli/cli.py` invokes corresponding command handlers (`cmd_*`) [AGENTS.md:21-23](). These handlers utilize the `Gateway` class defined in `src/muse_cli/gateway.py` to interact with the backend [AGENTS.md:26-27]().

### Protocol Flow

```mermaid
graph LR
    Command["src/muse_cli/cli.py:cmd_*"] --> TokenCheck["src/muse_cli/gateway.py:Gateway.auth"]
    TokenCheck --> FrameEncoding["src/muse_cli/desc0.bin\nNoiseTransportFrame"]
    FrameEncoding --> WebSocketSend["WebSocket Transport\nsrc/muse_cli/gateway.py"]
```
*Figure 2: Protocol framing pipeline connecting CLI routines to encrypted transport blocks.*

Sources: `AGENTS.md:21-27`, `src/muse_cli/cli.py:1-3`, `src/muse_cli/gateway.py:1-40`

---

## Repository Layout

The codebase is organized into modular Python scripts for CLI parsing, gateway communication, browser extraction, and UI launching, alongside a TypeScript frontend for the full-screen terminal user interface (TUI).

| Path | Description |
| :--- | :--- |
| `src/muse_cli/cli.py` | Argparse setup (`main()`), command dispatchers (`cmd_*`), and configuration loading [AGENTS.md:21-23]() |
| `src/muse_cli/browsers.py` | macOS-only direct extraction of cookies from Chromium browsers [AGENTS.md:24-25]() |
| `src/muse_cli/gateway.py` | `Gateway` client managing tokens, Noise transport, requests, and subscriptions [AGENTS.md:26-27]() |
| `src/muse_cli/chat.py` | Interactive plain text REPL (`muse-cli chat`) [AGENTS.md:28-29]() |
| `src/muse_cli/tui.py` | Python launcher for the Bun/OpenTUI full-screen interface [AGENTS.md:30-32]() |
| `src/muse_cli/tui/` | TypeScript full-screen app built on OpenTUI and Bun [AGENTS.md:33-37]() |
| `src/muse_cli/update.py` | Daily PyPI update check and `muse-cli update` routine [AGENTS.md:38-39]() |
| `src/muse_cli/skill.py` | Skill installation utility copying `SKILL.md` to `~/.agents/skills` [AGENTS.md:40-43]() |
| `tests/` | Unit testing suite using `unittest` with network mocking [AGENTS.md:49-68]() |

Sources: `AGENTS.md:21-59`

---

## Child Pages

For more detailed information, refer to the following child documentation pages:

- [Installation and Getting Started](#1.1) — Covers `install.sh` bootstrapping, `uv`/`pipx` installation methods, first-run authentication export, verification steps, environment variables, and the configuration directory layout.
- [Configuration and Environment Variables](#1.2) — Covers `config.json`, `cookies.txt`, `chat.json`, `update.json`, the `MUSE_*` environment variable reference, and process exit codes.

Sources: `README.md:36-100`, `AGENTS.md:60-110`

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [install.sh](install.sh)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope
This document covers the complete installation, bootstrap flow, first-run authentication, environment configuration, and verification process for `muse-cli`. It details how the installer script sets up tool environments using `uv` [install.sh:16-27] or `pipx`, provisions agent skills [install.sh:36-39], and configures local state persistence under the user home directory.

Sources: [`install.sh:1-122`](), [`README.md:36-112`](), [`pyproject.toml:1-93`]()

---

## 1. Installation Methods and Bootstrap (`install.sh`)

The standard bootstrap method uses a shell curl-to-bash pipeline that downloads and executes `install.sh` [install.sh:3]. The script performs environment validation, installs or verifies `uv` [install.sh:16-21], installs `muse-cli` as an isolated tool [install.sh:23-27], cleans up legacy binary paths [install.sh:31-34], and deploys the bundled agent skill [install.sh:36-39].

### Installation Workflow
The bootstrapping process evaluates system dependencies and selects the appropriate installation path:

```mermaid
graph TD
    Start["Start Install Script"] --> CheckCurl["Check curl binary install.sh:14"]
    CheckCurl --> CheckUV{"uv installed? install.sh:16"}
    CheckUV -- "No" --> InstallUV["Download & Install uv astral.sh/uv/install.sh:18"]
    CheckUV -- "Yes" --> ToolInstall["Run uv tool install muse-cli install.sh:24"]
    InstallUV --> ToolInstall
    ToolInstall --> FallbackGit{"PyPI Install Success? install.sh:24"}
    FallbackGit -- "No" --> GitInstall["uv tool install git+REPO_URL install.sh:26"]
    FallbackGit -- "Yes" --> CleanLegacy["Remove LEGACY_BIN cli.py install.sh:31"]
    GitInstall --> CleanLegacy
    CleanLegacy --> DeploySkill["Download SKILL.md to SKILL_DIR install.sh:36"]
    DeploySkill --> PrintNextSteps["Print Verification Instructions install.sh:46"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style ToolInstall fill:none,stroke:#000,stroke-width:2px
    style DeploySkill fill:none,stroke:#000,stroke-width:2px
```
Sources: [`install.sh:1-40`](), [`README.md:38-51`]()

### Alternative Installation Commands
Users can also install `muse-cli` directly via package managers:
* **uv (Recommended):** `uv tool install muse-cli` [README.md:39]
* **pipx:** `pipx install muse-cli` [README.md:39]
* **pip:** `pip install muse-cli` [README.md:39]

The console entry point is defined in project metadata as `muse-cli = "muse_cli.cli:main"` [pyproject.toml:69-70].

Sources: [`README.md:36-40`](), [`pyproject.toml:69-70`]()

---

## 2. Configuration Directory Layout and Files

`muse-cli` stores persistent configuration and authentication state in a dedicated configuration directory located at `~/.config/muse-cli/`.

| File Path / Component | Description | Permissions / Access |
|-----------------------|-------------|---------------------|
| `~/.config/muse-cli/` | Base configuration directory | User read/write/execute (`700` typically) |
| `~/.config/muse-cli/cookies.txt` | Stores extracted browser cookies (including `hatch_sess`) | Restricted mode `600` (User read/write only) [README.md:59-60] |
| `~/.agents/skills/muse-cli/` | Deployed agent skill directory containing `SKILL.md` | User read/write [install.sh:36-39] |

Sources: [`install.sh:8-10`](), [`README.md:59-63`]()

---

## 3. First-Run Authentication and Credential Export (`auth export`)

To communicate with the gateway, `muse-cli` reuses active browser sessions by exporting authentication cookies into `~/.config/muse-cli/cookies.txt` [README.md:59-60]. 

### macOS vs. Linux/Windows/Safari Extraction Flow
The credential extraction mechanism adapts depending on the host operating system and browser selection:

```mermaid
graph TD
    Cmd["muse-cli auth export"] --> CheckOS{"OS is macOS? install.sh:47"}
    CheckOS -- "Yes" --> MacExport["Read Chromium profiles browsers.py"]
    MacExport --> KeychainPrompt["macOS prompts for Safe Storage Key README.md:75"]
    KeychainPrompt --> DecryptCookies["Decrypt AES-128-CBC cookies browsers.py"]
    CheckOS -- "No" --> AgentBrowserCheck{"Use agent-browser or Linux/Windows? README.md:98"}
    AgentBrowserCheck --> RemoteDebug["Connect to Chrome Remote Debugging Port README.md:128"]
    RemoteDebug --> FetchTab["Read active muse.ai Tab DOM/Cookies README.md:93"]
    DecryptCookies --> WriteCookies["Save to ~/.config/muse-cli/cookies.txt README.md:83"]
    FetchTab --> WriteCookies
    WriteCookies --> VerifyStatus["muse-cli status verification README.md:72"]

    style Cmd fill:none,stroke:#000,stroke-width:2px
    style MacExport fill:none,stroke:#000,stroke-width:2px
    style WriteCookies fill:none,stroke:#000,stroke-width:2px
```
Sources: [`install.sh:47-112`](), [`README.md:65-112`]()

### Manual Cookie Configuration
If automated extraction fails or when using unsupported browsers like Safari, users can provision cookies manually:
1. Open browser developer tools (`F12`) -> **Application** -> **Cookies** -> `https://muse.ai` [install.sh:57].
2. Format the `hatch_sess` cookie line into `~/.config/muse-cli/cookies.txt` [install.sh:58-59]:
   ```text
   hatch_sess=YOUR_SESSION_VALUE; other_cookie=value
   ```
3. Secure the file permissions [install.sh:60]:
   ```bash
   chmod 600 ~/.config/muse-cli/cookies.txt
   ```

Sources: [`install.sh:56-61`](), [`README.md:98-111`]()

---

## 4. Verification and Environment Variables

### Verification via `status`
After setting up authentication, verify the installation by executing the status command [install.sh:54,99]:
```bash
muse-cli status
```
A successful response returns JSON output detailing the connected VM ID, chat counts, unread message tallies, and user identity [README.md:93-96].

### Environment Variables
The installer and runtime respect several environment variables to override default paths and behaviors:
* `MUSE_CLI_REPO`: Override the default GitHub repository URL for source checkouts [install.sh:6].
* `MUSE_CLI_RAW`: Override the raw content base URL for fetching assets and skill definitions [install.sh:7].
* `MUSE_CLI_SKILLS`: Override the target installation directory for agent skills (defaults to `~/.agents/skills`) [install.sh:8].
* `MUSE_CLI_BIN`: Override legacy binary cleanup paths [install.sh:10].
* `MUSE_NO_UPDATE_CHECK`: Set to `1` to suppress the daily PyPI release check notices [README.md:51].

Sources: [`install.sh:6-10`](), [`README.md:51`]()

---

# Page: Configuration and Environment Variables

# Configuration and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [src/muse_cli/cli.py](src/muse_cli/cli.py)

</details>



## Purpose and Scope

This page covers the configuration storage layout, file formats (`config.json`, `cookies.txt`, `chat.json`, `update.json`), environment variable reference (`MUSE_*`), and exit code semantics for `muse-cli`. 

All configuration state and local credentials reside under the user configuration directory (`~/.config/muse-cli/`). The CLI handles automatic directory creation, default parameter population, and secure file handling for session cookies.

Sources: `[src/muse_cli/cli.py:24-49]`, `[AGENTS.md:69-76]()`

---

## Configuration Directory Layout and Files

The CLI initializes and reads its local state from `~/.config/muse-cli/`. The directory contains the following core files:

| File Name | Path | Description |
| :--- | :--- | :--- |
| `config.json` | `~/.config/muse-cli/config.json` | Persistent user configuration (VM ID, node ID, custom cookie path). |
| `cookies.txt` | `~/.config/muse-cli/cookies.txt` | Raw HTTP session cookies (`hatch_sess=...`) required for gateway authentication. |
| `chat.json` | `~/.config/muse-cli/chat.json` | Interactive REPL session persistence and state. |
| `update.json` | `~/.config/muse-cli/update.json` | PyPI version check cache and update notification metadata. |

### Configuration Loading Implementation

Configuration is loaded via `load_config()`, which checks for the existence of `CONFIG_FILE`, merges environment variable overrides, generates a random node identifier if missing, and serializes updates back to disk.

```python
# Conceptual representation of configuration loading
CONFIG_DIR = os.path.expanduser("~/.config/muse-cli")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
COOKIES_FILE = os.path.join(CONFIG_DIR, "cookies.txt")
```

Sources: `[src/muse_cli/cli.py:24-49]`, `[AGENTS.md:69-70]()`

### Diagram: Configuration Initialization Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["CLI Startup Request"] --> B["Environment Configuration"]
        C["Filesystem State"] --> D["Configuration Directory (~/.config/muse-cli)"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
    B --> E["os.environ Lookup MUSE_VM_ID / MUSE_NODE_ID"]
    D --> F["CONFIG_FILE path resolution"]
    F --> G["load_config function in src/muse_cli/cli.py"]
    E --> G
    G --> H["json.load / json.dump"]
    H --> I["cfg Dictionary Object Returned"]
    end
```
Sources: `[src/muse_cli/cli.py:29-49]`, `[AGENTS.md:69-70]()`

---

## Environment Variable Reference (`MUSE_*`)

The behavior of `muse-cli` can be customized using environment variables. These variables override defaults or control feature toggles at runtime.

| Environment Variable | Description |
| :--- | :--- |
| `MUSE_VM_ID` | Overrides or sets the personal Virtual Machine identifier, skipping automatic discovery. |
| `MUSE_NODE_ID` | Specifies a fixed client device node identifier. If unset, a random 16-char hex token is generated and persisted to `config.json`. |
| `MUSE_NO_UPDATE_CHECK` | Set to `1` to suppress background PyPI update checks. |
| `MUSE_CLI_SKILLS` | Overrides the root directory where `muse-cli` installs its agent skill (`SKILL.md`). Defaults to `~/.agents/skills`. |
| `MUSE_CLI_UI` | Set to `plain` to force the plain chat REPL instead of launching the full-screen terminal app. |
| `MUSE_CLI_TUI_DIR` | Runs the TUI app from a custom development directory instead of the cached package path. |
| `MUSE_CLI_DEMO` | Set to `1` to launch the TUI in demo mode (using mock backend data). |

Sources: `[src/muse_cli/cli.py:37-44]`, `[AGENTS.md:71-76]()`

### Diagram: Environment and File Precedence

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        J["Browser Authentication State"] --> K["Cookies File Storage"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
    K --> L["COOKIES_FILE at ~/.config/muse-cli/cookies.txt"]
    L --> M["connect function in src/muse_cli/cli.py"]
    M --> N["load_cookies function in src/muse_cli/gateway.py"]
    N --> O["Gateway Client Instantiation"]
    end
```
Sources: `[src/muse_cli/cli.py:52-61]`, `[src/muse_cli/gateway.py:27]()`

---

## Exit Codes

The CLI returns specific integer exit codes from `main()` to communicate error states and signal conditions to parent processes and automated agents.

| Exit Code | Exception / Trigger | Description |
| :--- | :--- | :--- |
| `0` | Success | Command executed successfully with no fatal errors. |
| `2` | `AuthError` / Argument Error | Missing or empty cookies file, invalid credentials, or malformed CLI arguments. |
| `3` | `GatewayError` | Server-side gateway communication failure or protocol rejection. |
| `4` | `TimeoutError` | Network operation or response polling timed out. |
| `130` | KeyboardInterrupt | User interrupted execution via `Ctrl-C` (exits cleanly without stack trace). |
| `141` | BrokenPipeError | Output stream reader closed early (exits cleanly without stack trace). |

Sources: `[AGENTS.md:106-109]()`

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/__init__.py](src/muse_cli/__init__.py)
- [src/muse_cli/__main__.py](src/muse_cli/__main__.py)
- [src/muse_cli/cli.py](src/muse_cli/cli.py)
- [src/muse_cli/desc0.bin](src/muse_cli/desc0.bin)

</details>



This page provides a high-level overview of the `muse-cli` command-line interface, detailing the entrypoint mechanics, configuration management, `argparse`-based parser construction, and command dispatch routing. 

As a parent page, this section introduces the primary execution path and links to dedicated child pages for specialized command suites and interactive sessions.

---

## CLI Entrypoint and Parser Construction

The command-line interface is orchestrated through `src/muse_cli/cli.py`, which acts as the primary entrypoint for executing commands, loading persistent user settings, and connecting to the personal AI gateway [src/muse_cli/cli.py:1-62](). 

Argument parsing is structured using Python's standard `argparse` library, building a hierarchy of subcommands that map directly to gateway actions, configuration utilities, and interactive shells. The execution flow begins at `main()`, which parses arguments, initializes configuration parameters via `load_config()`, and delegates execution to the appropriate handler.

```mermaid
graph TD
    title "CLI Dispatch Flow"
    UserInput["User Command"] --> MainEntry["src/muse_cli/cli.py:main()"]
    MainEntry --> LoadCfg["src/muse_cli/cli.py:load_config()"]
    LoadCfg --> ArgParse["argparse Parser Construction"]
    ArgParse --> Dispatch{"Command Dispatch"}
    Dispatch -->|status/auth| AuthHandler["Gateway / browsers.py"]
    Dispatch -->|send/threads/history| GatewayCmds["Gateway API Calls"]
    Dispatch -->|chat| ReplLauncher["src/muse_cli/chat.py:Chat"]
```
Sources: `src/muse_cli/cli.py:1-62`

---

## Command Groups and Subsystem Mapping

The CLI organizes capabilities into logical command groups. Detailed implementations and specific flag usage for each group are documented in their respective child pages:

- **Chat, Threads and Messaging Commands**: Covers active messaging, polling and settle semantics, thread listing, history retrieval, watch loops, and unread state management. For details, see [Chat, Threads and Messaging Commands](#2.1).
- **Agent Data Commands**: Covers data feeds, goals, ideas, tasks, voice configurations, email tools, peer networks, and data exports. For details, see [Agent Data Commands](#2.2).
- **File and Media Handling**: Covers `sandbox://` URI resolution, resource saving, file downloads, and deferred media capture. For details, see [File and Media Handling](#2.3).
- **Interactive Plain Chat REPL**: Covers the interactive terminal loop, `chat.py` state management, slash commands, readline history completion, and error recovery. For details, see [Interactive Plain Chat REPL](#2.4).

```mermaid
graph TD
    title "Command Groups to Code Architecture"
    CliEntry["src/muse_cli/cli.py"] --> Child21["2.1 Chat & Messaging (#2.1)"]
    CliEntry --> Child22["2.2 Agent Data (#2.2)"]
    CliEntry --> Child23["2.3 File & Media (#2.3)"]
    CliEntry --> Child24["2.4 Plain REPL (#2.4)"]
    Child24 --> ChatImpl["src/muse_cli/chat.py:Chat"]
    CliEntry --> GatewayBridge["src/muse_cli/gateway.py:Gateway"]
```
Sources: `src/muse_cli/cli.py:1-62`

---

## Configuration and Connection Management

Before any command is dispatched to the gateway, `cli.py` ensures that local configuration profiles and session cookies are present. 

- **Configuration Files**: Stored under `~/.config/muse-cli/`, including `config.json` for runtime preferences and `cookies.txt` for session authentication [src/muse_cli/cli.py:24-49]().
- **Gateway Initialization**: The `connect(cfg)` function validates the existence of session cookies and instantiates the `Gateway` client using loaded credentials and environment configurations like `MUSE_VM_ID` [src/muse_cli/cli.py:52-62]().

Sources: `src/muse_cli/cli.py:24-62`

---

# Page: Chat, Threads and Messaging Commands

# Chat, Threads and Messaging Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/cli.py](src/muse_cli/cli.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose and Scope
This page details the implementation and data flow for chat, thread, and messaging commands within `muse-cli`. These commands allow users and automated agents to interact with their personal muse agent, manage conversation threads, send messages with advanced polling and settle semantics, monitor live execution via the `watch` command, track read/unread states, and initialize or rename sessions.

Sources: `src/muse_cli/cli.py:1-171` [src/muse_cli/cli.py:1-171]()

---

## Thread and Session Management Commands
Thread management commands interact with the remote personal VM to list existing conversation threads (`threads`), initialize new sessions (`session-start`), and rename active sessions (`session-rename`). 

The CLI parses arguments via `argparse` and dispatches requests through the `Gateway` client initialized in `connect(cfg)` [src/muse_cli/cli.py:52-62](). Configuration settings such as `vm_id` and `node_id` are loaded persistently from `~/.config/muse-cli/config.json` [src/muse_cli/cli.py:24-49]().

### Natural Language Space to Code Entity Space: Thread & Session Routing
The following diagram illustrates how user-facing commands map to internal Python functions and gateway transport routines.

```mermaid
graph TD
    UserCommand[""User Command: threads / session-start""] --> CLIParser[""argparse Parser in src/muse_cli/cli.py""]
    CLIParser --> ConnectFunc[""connect(cfg) in src/muse_cli/cli.py:52""]
    ConnectFunc --> GatewayClient[""Gateway Class in src/muse_cli/gateway.py""]
    GatewayClient --> RemoteVM[""Personal VM Gateway Endpoint""]

    sub5[""Sources: src/muse_cli/cli.py:52-62""]
    style sub5 fill:none,stroke:none
```
Sources: `src/muse_cli/cli.py:52-62` [src/muse_cli/cli.py:52-62]()

---

## Messaging, History and Send Commands
Messaging commands retrieve past transcripts (`history`) and dispatch new user prompts (`send`). 

### Polling and Settle Semantics
The `send` command implements sophisticated polling and settle semantics to ensure that user prompts are fully processed by the agent before returning control or printing output. Because agent responses can trigger intermediate tool execution, streaming chunks, and asynchronous background tasks, `send` polls the gateway state until transmission and response generation *settle*.

```mermaid
sequenceDiagram
    participant User as "CLI User"
    participant CLI as "cli.py:cmd_send"
    participant GW as "Gateway Client"
    participant VM as "Personal VM Agent"

    User->>CLI: muse-cli send "Hello agent"
    CLI->>GW: request_to / send message payload
    activate GW
    GW->>VM: Encrypted Noise-XX Frame
    loop Polling & Settle Loop
        VM-->>GW: Stream chunks / status update
        GW-->>CLI: Intermediate event / pending state
    end
    VM-->>GW: Settlement reached (done)
    deactivate GW
    GW-->>CLI: Final response payload
    CLI->>User: JSON or formatted output via out()
```
Sources: `src/muse_cli/cli.py:64-66` [src/muse_cli/cli.py:64-66](), `tests/test_cli.py:1-30` [tests/test_cli.py:1-30]()

Sources: `src/muse_cli/cli.py:64-66` [src/muse_cli/cli.py:64-66](), `tests/test_cli.py:1-30` [tests/test_cli.py:1-30]()

---

## Real-Time Observation, Seen and Unread Commands
The CLI provides observation commands such as `watch` for real-time log or stream tailing, alongside message status markers (`seen` and `unread`). These commands leverage the underlying NDJSON streaming and subscription capabilities of the gateway layer to update conversation read states on the remote VM.

Sources: `src/muse_cli/cli.py:52-62` [src/muse_cli/cli.py:52-62]()

---

# Page: Agent Data Commands

# Agent Data Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/cli.py](src/muse_cli/cli.py)
- [src/muse_cli/desc1.bin](src/muse_cli/desc1.bin)
- [src/muse_cli/routes.json](src/muse_cli/routes.json)

</details>



## Purpose and Scope

This page provides full technical documentation for the agent data command group in `muse-cli`. These commands allow users, autonomous agents, and scripts to query and mutate personal agent state—including activity feeds, background tasks, goals, ideas, email integration, peer networks, comprehensive data exports (`dyi.export`), and a raw gateway escape hatch for arbitrary service requests.

Sources: [src/muse_cli/cli.py:1-10](), [src/muse_cli/routes.json:1-12]()

---

## 1. Feed and Activity Commands

The activity feed surfaces chronological events from the user's personal virtual machine (VM). The underlying route, `activity.list`, queries the `/activity` endpoint to fetch structured feed units and agent actions.

```mermaid
graph TD
    A["UserCommandFeed"] --> B["cli.py"]
    B --> C["Gateway.call_json"]
    C --> D["RouteActivityList[/activity]"]
    D --> E["ServiceDaemon"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Feed and Activity commands.*

Sources: [src/muse_cli/routes.json:77-80]()

---

## 2. Tasks, Goals, and Ideas Management

Background tasks, recurrent jobs, and agent execution runs are exposed through dedicated task routes defined in `routes.json`. These endpoints support listing tasks, viewing job runs, and triggering task execution.

*   `tasks.list`: Retrieves registered tasks via `GET /tasks` [src/muse_cli/routes.json:87-90]().
*   `tasks.runs`: Fetches execution history via `GET /tasks/runs` [src/muse_cli/routes.json:92-95]().
*   `tasks.run`: Triggers an immediate execution via `POST /tasks/{job_id}/run` [src/muse_cli/routes.json:97-100]().
*   `tasks.delete`: Deletes a specific job via `DELETE /api/tasks/{job_id}` [src/muse_cli/routes.json:102-106]().

```mermaid
graph TD
    A["CLIInvokeTasksList"] --> B["cli.py"]
    B --> C["Gateway.request"]
    C --> D["RouteTasksList[/tasks]"]
    D --> E["ServiceDaemon"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Task command dispatch path linking CLI handlers to route definitions.*

Sources: [src/muse_cli/routes.json:87-106]()

---

## 3. Email Integration Commands

The email subsystem allows management of mailboxes, threads, and individual messages through the daemon service layer. All email routes enforce noise-only transport and require authenticated cookie sessions.

*   `email.mailbox.get`: Fetches mailbox configuration via `GET /api/email/mailbox` [src/muse_cli/routes.json:209-214]().
*   `email.threads.list`: Lists email threads via `GET /api/email/threads` [src/muse_cli/routes.json:283-288]().
*   `email.messages.get`: Retrieves a specific message via `GET /api/email/messages/{message_id}` [src/muse_cli/routes.json:260-265]().
*   `email.attachment.get`: Downloads binary attachments with a response size cap via `GET /api/email/messages/{message_id}/attachments/{index}` [src/muse_cli/routes.json:275-281]().

Sources: [src/muse_cli/routes.json:209-281]()

---

## 4. Data Export (`dyi.export`)

The "Do It Yourself" (DYI) export command packages user data for offline archiving or migration. It executes via a high-timeout binary media channel request.

```mermaid
graph TD
    A["UserCommandExportData"] --> B["Gateway.request_binary"]
    B --> C["RouteDyiExport[/api/dyi/export]"]
    C --> D["NoiseTransportFrame"]
    D --> E["MediaChannelStream"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Natural Language Space to Code Entity Space mapping for `dyi.export`.*

Key routing attributes for `dyi.export`:
*   HTTP Method: `POST` [src/muse_cli/routes.json:183-193]()
*   Path: `/api/dyi/export` [src/muse_cli/routes.json:183-193]()
*   Service: `daemon` [src/muse_cli/routes.json:183-193]()
*   Response Type: `binary` over the `media` channel [src/muse_cli/routes.json:183-193]()
*   Timeouts: `requestTimeoutMs: 3900000`, `responseIdleTimeoutMs: 3900000` [src/muse_cli/routes.json:183-193]()

Sources: [src/muse_cli/routes.json:183-193]()

---

## 5. Raw Escape Hatch

When new or unexposed daemon APIs are needed before a dedicated CLI wrapper is implemented, the raw escape hatch bypasses high-level argument parsers to invoke arbitrary endpoints defined in `routes.json` or `desc1.bin`. 

The escape hatch constructs an `ApplicationRequest` via protobuf framing (`ServiceRequest` containing `ApplicationRequest` verbs, paths, headers, and binary bodies) as defined in the compiled protocol descriptors [src/muse_cli/desc1.bin:19-24]().

Sources: [src/muse_cli/desc1.bin:1-24]()

---

# Page: File and Media Handling

# File and Media Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/cli.py](src/muse_cli/cli.py)
- [tests/test_media.py](tests/test_media.py)

</details>



This page covers file and media handling within `muse-cli`, detailing how workspace file references (`sandbox://`) are parsed and secured, how media and documents are extracted from event streams via `event_resources`, how resources are saved, and how file download operations interact with the gateway.

---

## 1. Sandbox URIs and Path Resolution

Media items and workspace files generated during agent tasks are referenced using the `sandbox://` URI scheme (or equivalent gateway URLs). The CLI provides robust parsing and path-traversal protection to ensure only valid sandbox-relative paths are accepted by the gateway [tests/test_media.py:6-21]().

The function `media_path()` normalizes various inputs—including raw `sandbox://` URIs, full gateway URLs, absolute media routes, and dictionary representations containing variants—into a standardized relative path [tests/test_media.py:10-17](). Any attempt to perform directory traversal (such as `sandbox://workspace/../etc/passwd`) is explicitly rejected with a `ValueError` [tests/test_media.py:18-21]().

```mermaid
graph TD
    Input["Input Media Ref"] --> Check{"Format Type"}
    Check -->|SandboxURI| ParseSandbox["Extract Path after sandbox://"]
    Check -->|FullGatewayURL| ParseURL["Extract Path after /media/raw/"]
    Check -->|DictObject| ParseDict["Read path and variants.original"]
    ParseSandbox --> Normalize["media_path() Normalization"]
    ParseURL --> Normalize
    ParseDict --> Normalize
    Normalize --> Validate{"Path Traversal Check"}
    Validate -->|Valid| Output["Raw Media Path Route"]
    Validate -->|Traversal Detected| Error["Raise ValueError"]

    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
    classDef codeclass font-family:monospace;
    class Normalize,Validate codeclass;
```
*Sources: [tests/test_media.py:6-21]()*

---

## 2. Event Resource Extraction (`event_resources`)

Chat messages, tool executions, and agent events frequently embed media elements (videos, images, binary files) alongside markdown fallback text. The `event_resources()` function scans an event payload dictionary, detects embedded media (such as `videos`, `images`, or single `file` entries), and deduplicates them against markdown links found in `fallback_text` [tests/test_media.py:23-45]().

### Resource Types Handled:
- **Videos**: Extracted from payload data arrays, including MIME types and byte lengths [tests/test_media.py:25-34]().
- **Files / Documents**: Extracted from single file descriptors or payloads, preserving labels and MIME types [tests/test_media.py:35-41]().
- **Images**: Parsed from event metadata, handling missing flags gracefully [tests/test_media.py:28-29]().

```mermaid
graph TD
    Event["Raw Event Dict ev"] --> Scan["event_resources(ev)"]
    Scan --> CheckPayload{"Payload Data Fields"}
    CheckPayload -->|videos/images| ExtractMedia["Extract Media Objects"]
    CheckPayload -->|file descriptor| ExtractFile["Extract File Object"]
    CheckPayload -->|fallback_text match| Dedupe["Deduplicate against Markdown Links"]
    ExtractMedia --> Result["Normalized Resource List"]
    ExtractFile --> Result
    Dedupe --> Result

    sub6["Code Entities"]
    style sub6 fill:none,stroke:none
    classDef codeclass font-family:monospace;
    class Scan,event_resources codeclass;
```
*Sources: [tests/test_media.py:23-45]()*

---

## 3. File and Media Download Architecture

Once a resource path has been validated via `media_path()` and extracted via `event_resources()`, the CLI retrieves the binary asset through authenticated gateway channels. 

- **Gateway Integration**: Downloads flow through the Noise-XX encrypted transport layer or HTTP endpoints provided by the personal VM gateway.
- **Deduplication and Safety**: Before saving or rendering resources in UI components (like the TUI or plain REPL), resource lists are scrubbed to eliminate duplicate references across text payloads and structured payload blocks [tests/test_media.py:24-34]().

*Sources: [tests/test_media.py:1-47]() *

---

# Page: Interactive Plain Chat REPL

# Interactive Plain Chat REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/chat.py](src/muse_cli/chat.py)
- [tests/test_chat.py](tests/test_chat.py)

</details>



## Purpose and Scope
This section covers the technical architecture and implementation of the interactive plain text Read-Eval-Print Loop (REPL) provided by `src/muse_cli/chat.py`. The chat REPL serves as the default entry point (`muse-cli chat` or bare `muse-cli`) for conversing with a personal muse.ai agent via the encrypted gateway [src/muse_cli/chat.py:1-5](). It handles line editing, GNU/libedit readline completion, slash command dispatch, dynamic subcommand delegation into the broader CLI parser, state persistence (`chat.json`), history management (`chat_history`), and robust error recovery when side chats are deleted.

Sources: [src/muse_cli/chat.py:1-5]()

---

## Core Class and Initialization (`Chat`)

The central driver of the REPL is the `Chat` class [src/muse_cli/chat.py:57-88](). Upon instantiation, it loads local configurations and persistent state, establishes an encrypted WebSocket connection via the gateway manager, and configures line editing facilities.

```mermaid
graph TD
    A["User Command / Bare CLI"] --> B["chat.py:start()"]
    B --> C["Chat.__init__()"]
    C --> D["load_config()"]
    C --> E["load_state()"]
    C --> F["connect(self.cfg)"]
    C --> G["readline Setup"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Chat initialization.*

Sources: [src/muse_cli/chat.py:57-88]()

---

## Readline Completion and Line Editing

The REPL attempts to import the standard library `readline` module [src/muse_cli/chat.py:10-16](). If available (supported on POSIX systems), it dynamically registers custom tab-completion for both built-in REPL slash commands (`/chats`, `/open`, `/main`, `/new`, `/history`, `/login`, `/help`, `/exit`, `/quit`) and any standard `muse-cli` subcommand derived from `build_parser()` [src/muse_cli/chat.py:63-68]().

Key completion behaviors:
- Extracts subcommands from `self.parser` excluding the `chat` command itself [src/muse_cli/chat.py:65-66]().
- Configures completer delimiters by stripping `/` and `-` to allow seamless subcommand completion [src/muse_cli/chat.py:79-80]().
- Handles both GNU readline and macOS `libedit` bindings (`bind ^I rl_complete` vs `tab: complete`) [src/muse_cli/chat.py:84-87]().

Sources: [src/muse_cli/chat.py:10-88](), [tests/test_chat.py:7-27]()

---

## Slash Commands and CLI Delegation

When the user enters a command prefixed with `/`, `Chat` evaluates whether it is a built-in REPL navigation command or a forwarded CLI command. Any standard CLI command (e.g., `/status`, `/goals`, `/ideas`, `/files`) is parsed and dispatched directly through the CLI handler infrastructure, automatically injecting the current active `session_id` as the thread scope if not explicitly provided [tests/test_chat.py:104-132]().

```mermaid
graph TD
    UserInput["User Input (/command)"] --> Check{"StartsWith /?"}
    Check -- Yes --> IsBuiltin{"Builtin REPL Command?"}
    IsBuiltin -- Yes --> ExecRepl["Execute REPL Action (e.g. /chats, /open)"]
    IsBuiltin -- No --> ExecCLI["Parse & Run via build_parser() / run_cli()"]
    Check -- No --> SendMsg["Chat.send(text) -> chat.stream"]
    
    style UserInput fill:none,stroke:#000,stroke-width:2px
    style ExecCLI fill:none,stroke:#000,stroke-width:2px
    style SendMsg fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Natural Language Space to Code Entity Space mapping for REPL input dispatch.*

Sources: [src/muse_cli/chat.py:27-35](), [tests/test_chat.py:98-167]()

---

## State Persistence and Session Management

Conversation state and history are persisted locally within the configuration directory (`CONFIG_DIR`) [src/muse_cli/chat.py:24-25]() defined by the CLI framework:
- `chat.json`: Stores the active `session_id` and conversation `title` [src/muse_cli/chat.py:24, 38-48]().
- `chat_history`: GNU readline history file saved and loaded across REPL sessions [src/muse_cli/chat.py:25](), [tests/test_chat.py:17-27]().

Functions `load_state()` and `save_state(st)` manage reading and writing `chat.json` with fallback handling for malformed or missing state files [src/muse_cli/chat.py:38-48]().

Sources: [src/muse_cli/chat.py:24-48](), [tests/test_chat.py:17-27]()

---

## Messaging, Streaming, and Polling Loop

When text is submitted without a leading slash, `Chat.send(text)` initiates a message stream request to the gateway [src/muse_cli/chat.py:136-141]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant Chat as "Chat.send()"
    participant GW as "Gateway Client"
    participant Agent as "Personal VM Agent"

    User->>Chat: Enter plain text message
    Chat->>GW: _open("chat.stream", body=items, node_id, scope)
    Note over Chat,GW: Opens streaming RPC channel
    GW-->>Agent: Forward message items
    
    loop Polling Loop (WAIT=300s, POLL=1s)
        Chat->>GW: call_json("chat.history")
        GW-->>Chat: Return chat events
        Chat->>Chat: new_replies(after_seq)
    end
    
    Agent-->>GW: stream response / message.assistant
    GW-->>Chat: Event received
    Chat->>User: Print "Muse: [text]"
```
*Sources: [src/muse_cli/chat.py:21-23, 136-165]()*, [tests/test_chat.py:64-82]()

The message sending and reply collection process relies on three primary tuning constants:
- `WAIT = 300`: Maximum seconds to wait for the initial agent response [src/muse_cli/chat.py:21]().
- `POLL = 1`: Polling interval in seconds between history reads while waiting for replies [src/muse_cli/chat.py:23]().
- `QUIET = 10`: Grace period of silence after receiving a reply before releasing the prompt, allowing the agent to send follow-up thoughts [src/muse_cli/chat.py:22, 159-162]().

Sources: [src/muse_cli/chat.py:21-23, 136-165]()

---

## Error Recovery and Deleted Session Handling

If a conversation or side chat has been deleted remotely, gateway calls returning `404 Not Found` or matching `"not_found"` / `"session not found"` errors are caught by `is_not_found(err)` [src/muse_cli/chat.py:50-55]() and handled gracefully:
- `show_history()` and `send()` catch the `GatewayError` [src/muse_cli/chat.py:108-112, 142-146]() and trigger an automatic fallback switch back to the main chat (`session_id = None`, title `"main chat"`), updating persistent state without crashing the REPL [src/muse_cli/chat.py:110-111](), [tests/test_chat.py:31-97]().

Sources: [src/muse_cli/chat.py:50-55, 108-113, 142-146](), [tests/test_chat.py:31-97]()

---

# Page: Gateway and Protocol Layer

# Gateway and Protocol Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PROTOCOL.md](docs/PROTOCOL.md)
- [src/muse_cli/gateway.py](src/muse_cli/gateway.py)
- [tests/test_gateway.py](tests/test_gateway.py)

</details>



The Gateway and Protocol Layer establishes an authenticated, end-to-end encrypted transport channel between `muse-cli` and the user's personal virtual machine (VM) gateway [docs/PROTOCOL.md:1-25](). It handles credential exchange, WebSocket connection initialization using the Noise-XX protocol, protobuf framing, route resolution, and request/response serialization without requiring an active browser session [src/muse_cli/gateway.py:1-6]().

```mermaid
graph TD
    CLI["muse-cli Gateway Client"] -->|"fetch_access_token()"| AuthCheck["/api/auth/check"]
    AuthCheck -->|"fetch_hatch_token()"| HatchToken["/api/hatch/token"]
    HatchToken -->|"fetch_session_info()"| Session["/api/session"]
    Session -->|"WebSocket Connect"| NoiseTunnel["wss://hatch.metaaivm.com/v1/noise"]
    NoiseTunnel -->|"NoiseTransportFrame"| PersonalVM["Personal VM Gateway"]
```
Sources: `src/muse_cli/gateway.py:101-180`, `docs/PROTOCOL.md:1-25`

---

## 3.1. Authentication and Token Flow

Authentication relies on exported browser cookies (`hatch_sess`) to query `muse.ai` endpoints for short-lived access tokens and VM-specific hatch tokens [docs/PROTOCOL.md:14-15](). The client discovers the assigned personal VM identifier, checks availability, and manages `AuthError` exceptions when cookies expire [src/muse_cli/gateway.py:101-168]().

For deep technical details, see [Authentication and Token Flow](#3.1).
Sources: `docs/PROTOCOL.md:14-16`, `src/muse_cli/gateway.py:101-168`

---

## 3.2. Noise-XX Transport and Protobuf Framing

Communication with the personal VM runs over a WebSocket connection to `hatch.metaaivm.com` using the `Noise_XX_25519_AESGCM_SHA256` protocol handshake [docs/PROTOCOL.md:17-18](). Payload delivery uses `NoiseTransportFrame` protobuf structures, implementing chunking, reassembly for payloads exceeding 64KB, and thread-safe receive locks [docs/PROTOCOL.md:35-42]().

For deep technical details, see [Noise-XX Transport and Protobuf Framing](#3.2).
Sources: `docs/PROTOCOL.md:17-42`, `src/muse_cli/gateway.py:38-41`

---

## 3.3. Route Table and Descriptors

The protocol layer uses compiled protocol buffer descriptors (`desc0.bin`, `desc1.bin`) loaded into a shared descriptor pool to parse binary envelopes [src/muse_cli/gateway.py:26-32](). High-level application verbs and HTTP-like paths map to numeric service IDs (`daemon`, `sentinel`, `vault`, `authd`, `ssh_access`, `yolk`) using `routes.json` [docs/PROTOCOL.md:43-54](), [src/muse_cli/gateway.py:44-47]().

```mermaid
graph TD
    GatewayClass["Gateway"] -->|"_open()"| ServiceRequest["ServiceRequest"]
    ServiceRequest -->|"ServiceFrame"| ApplicationRequest["ApplicationRequest"]
    GatewayClass -->|"_read_frame()"| NoiseTransportFrame["NoiseTransportFrame"]
    NoiseTransportFrame -->|"Decrypt & Parse"| ServiceResponse["ServiceResponse"]
    ServiceResponse -->|"request_to() / call_json()"| CallJson["call_json() / NDJSON"]
```
Sources: `src/muse_cli/gateway.py:170-182`, `tests/test_gateway.py:14-106`

For deep technical details, see [Route Table and Descriptors](#3.3).
Sources: `docs/PROTOCOL.md:21-55`, `src/muse_cli/gateway.py:26-47`

---

## 3.4. Requests, Subscriptions and Downloads

Interactions are driven by unary requests (`call_json`), streaming file downloads (`request_to`, `media_path`), newline-delimited JSON (`NDJSON`) event subscriptions, and timeout management wrapped by `GatewayError` status handling [docs/PROTOCOL.md:43-52](), [src/muse_cli/gateway.py:55-82](), [tests/test_gateway.py:130-159]().

For deep technical details, see [Requests, Subscriptions and Downloads](#3.4).
Sources: `docs/PROTOCOL.md:43-52`, `src/muse_cli/gateway.py:55-82`, `tests/test_gateway.py:130-159`

---

# Page: Authentication and Token Flow

# Authentication and Token Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PROTOCOL.md](docs/PROTOCOL.md)
- [src/muse_cli/gateway.py](src/muse_cli/gateway.py)
- [tests/test_gateway.py](tests/test_gateway.py)

</details>



## Purpose and Scope

This section details the authentication pipeline, session discovery mechanisms, token acquisition workflows, and error handling strategies implemented in `muse-cli`. The CLI bypasses the need for an active browser session after initial credential extraction by directly hitting `muse.ai` HTTPS REST endpoints with a browser-impersonated TLS fingerprint (`curl_cffi`). These tokens are then used to authenticate a secure WebSocket connection to the user's personal virtual machine (VM) gateway.

Sources: `docs/PROTOCOL.md:1-25`, `src/muse_cli/gateway.py:1-6`

---

## Cookie Loading and Ingestion

Before any network calls can be made, raw user cookies (such as `hatch_sess` and `datr`) must be parsed into a standard HTTP cookie header string. The `load_cookies()` function handles multiple input formats, including Netscape cookie jar files, JSON objects containing cookie dicts, or raw curl-style string blocks.

- **JSON Format**: Parses files starting with `{` and extracts key-value pairs from a `"cookies"` dictionary or top-level keys [src/muse_cli/gateway.py:121-131]().
- **Raw/Curl Format**: Looks for lines containing `hatch_sess=` or `datr=` and normalizes whitespace [src/muse_cli/gateway.py:132-137]().
- **Netscape Cookie Jar**: Parses tab-separated format lines where column indices 5 and 6 correspond to cookie names and values [src/muse_cli/gateway.py:138-148]().

If parsing fails or no valid cookies are discovered, an `AuthError` is raised [src/muse_cli/gateway.py:147-148]().

Sources: `src/muse_cli/gateway.py:121-149`

---

## REST Authentication and Token Acquisition Chain

The authentication chain consists of three sequential REST requests directed at `muse.ai` using `curl_cffi` configured with a Chrome browser impersonation profile (`impersonate="chrome"`) and standard headers generated by `_hatch_headers()` [src/muse_cli/gateway.py:84-98]().

```mermaid
sequenceDiagram
    participant CLI as "Gateway.__init__"
    participant Session as "fetch_session_info()"
    participant AuthCheck as "fetch_access_token()"
    participant HatchToken as "fetch_hatch_token()"
    participant API as "muse.ai REST API"

    CLI->>Session: "GET /api/session"
    Session->>API: "rq.get(api/session)"
    API-->>Session: "JSON info (vm_id)"
    Session-->>CLI: "vm_id"

    CLI->>AuthCheck: "POST /api/auth/check"
    AuthCheck->>API: "rq.post(api/auth/check)"
    API-->>AuthCheck: "access_token"
    AuthCheck-->>CLI: "access_token"

    CLI->>HatchToken: "POST /api/hatch/token"
    HatchToken->>API: "rq.post(api/hatch/token)"
    API-->>HatchToken: "hatch_token"
    HatchToken-->>CLI: "hatch_token"
```

Sources: `docs/PROTOCOL.md:12-19`, `src/muse_cli/gateway.py:84-119`, `src/muse_cli/gateway.py:151-168`

### 1. Session Discovery (`fetch_session_info`)
`fetch_session_info()` issues a `GET` request to `https://muse.ai/api/session` [src/muse_cli/gateway.py:151-154](). 
- If the endpoint returns a non-200 status code, an `AuthError` is raised indicating expired cookies [src/muse_cli/gateway.py:155-156]().
- If the response payload lacks a `vm_id` field (indicating the personal VM is restarting or unavailable with a `vm_resolution_issue`), a `GatewayError` is raised with status `-1`, prompting the user to retry or wake a specific VM id manually via `MUSE_VM_ID=<id> muse-cli wake` [src/muse_cli/gateway.py:157-167]().

### 2. Access Token Generation (`fetch_access_token`)
`fetch_access_token()` executes a `POST` request to `https://muse.ai/api/auth/check` with an empty body [src/muse_cli/gateway.py:101-103](). 
- A non-200 response triggers an `AuthError` stating that cookies may have expired and require re-exporting [src/muse_cli/gateway.py:104-105]().
- A successful response returns the `access_token` string [src/muse_cli/gateway.py:106]().

### 3. Hatch Token Generation (`fetch_hatch_token`)
`fetch_hatch_token()` issues a `POST` request to `https://muse.ai/api/hatch/token` [src/muse_cli/gateway.py:109-115]() carrying a JSON payload containing `vmAddress` (`wss://{vm_id}.metaaivm.com/`) and `vmName` (`vm_id`). 
- On failure, it raises an `AuthError` [src/muse_cli/gateway.py:116-117]().
- On success, it returns the `token` used for WebSocket Noise handshake authorization [src/muse_cli/gateway.py:118]().

Sources: `src/muse_cli/gateway.py:84-168`

---

## Gateway Connection Initialization

Once the session ID, access token, and hatch token are resolved, `Gateway.__init__()` constructs the secure WebSocket URL targeting the shared gateway host (`hatch.metaaivm.com`) [src/muse_cli/gateway.py:24]():

```python
wss://hatch.metaaivm.com/v1/noise?vm_id={vm_id}&auth_token={hatch_token}
```

The client instantiates a `curl_cffi.requests.WebSocket` instance and begins the Noise protocol handshake (`Noise_XX_25519_AESGCM_SHA256`) [docs/PROTOCOL.md:18](), establishing an encrypted transport layer over the WebSocket connection [src/muse_cli/gateway.py:170-182]().

Sources: `docs/PROTOCOL.md:12-25`, `src/muse_cli/gateway.py:170-182`

---

## Error Handling: `AuthError` and `GatewayError`

The codebase implements distinct exception classes to separate authentication failures from protocol-level or gateway transport issues:

- `AuthError` (inherits from `RuntimeError`): Raised during cookie parsing failures [src/muse_cli/gateway.py:147](), expired or invalid `/api/auth/check` responses [src/muse_cli/gateway.py:105](), or rejected hatch token requests [src/muse_cli/gateway.py:117](). Signals to the user that re-authentication or re-exporting browser cookies is required.
- `GatewayError` (inherits from `RuntimeError`): Stores an HTTP-like `status` code and a `payload` description [src/muse_cli/gateway.py:77-82](). Raised when the remote personal VM gateway returns error statuses, or when the VM is temporarily unavailable during session discovery [src/muse_cli/gateway.py:165]().

Sources: `src/muse_cli/gateway.py:51-82`, `src/muse_cli/gateway.py:151-168`

---

# Page: Noise-XX Transport and Protobuf Framing

# Noise-XX Transport and Protobuf Framing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PROTOCOL.md](docs/PROTOCOL.md)
- [src/muse_cli/__init__.py](src/muse_cli/__init__.py)
- [src/muse_cli/__main__.py](src/muse_cli/__main__.py)
- [src/muse_cli/desc0.bin](src/muse_cli/desc0.bin)
- [src/muse_cli/gateway.py](src/muse_cli/gateway.py)
- [tests/test_gateway.py](tests/test_gateway.py)

</details>



## Purpose and Scope
This page covers the low-level transport and framing layers used by `muse-cli` to communicate with the user's personal Virtual Machine (VM) gateway. It details the WebSocket connection process, the Noise-XX cryptographic handshake, the Protobuf serialization schemes (`NoiseTransportFrame`, `ServiceRequest`, `ServiceResponse`), chunking and out-of-order reassembly mechanics, stream multiplexing via service IDs, and concurrency protection using the receive lock.

Sources: `docs/PROTOCOL.md:1-25`[], `src/muse_cli/gateway.py:1-19`[]

---

## WebSocket Handshake and Noise-XX Protocol
Communication with the personal VM gateway does not occur over plain TLS to the per-VM host (which is reset at the edge), but rather through a shared proxy host (`hatch.metaaivm.com`) using a Chrome-impersonated WebSocket client session (`curl_cffi`).

The connection lifecycle proceeds as follows:
1. The client discovers the assigned personal VM id via `fetch_session_info()` [src/muse_cli/gateway.py:151-168]().
2. An access token is fetched using browser cookies via `fetch_access_token()` [src/muse_cli/gateway.py:101-106]().
3. A short-lived hatch token is requested via `fetch_hatch_token()` [src/muse_cli/gateway.py:109-118]().
4. A WebSocket connection is opened to `wss://hatch.metaaivm.com/v1/noise?vm_id=..&auth_token=..` [docs/PROTOCOL.md:17](), [src/muse_cli/gateway.py:179-180]().
5. The transport executes a standard Noise XX handshake (`Noise_XX_25519_AESGCM_SHA256`) with empty payloads exchanged in both directions (standard mode, message 3 is empty) [docs/PROTOCOL.md:18](), [docs/PROTOCOL.md:32-34]().

### Diagram: Gateway Connection and Noise Handshake Space
```mermaid
graph TD
    A["AuthCookies"] --> B["fetch_access_token"]
    B --> C["fetch_hatch_token"]
    C --> D["fetch_session_info"]
    D --> E["Gateway.__init__"]
    E --> F["WebSocket.connect"]
    F --> G["NoiseConnection"]
    G --> H["Noise_XX_25519_AESGCM_SHA256"]
    
    classDef default stroke:#000,fill:none;
```
Sources: `docs/PROTOCOL.md:12-34`[], `src/muse_cli/gateway.py:101-182`[]

---

## Protobuf Framing and Chunk Reassembly
All binary messages flowing through the WebSocket tunnel are wrapped in Protobuf envelopes defined in compiled descriptors (`desc0.bin` and `desc1.bin`). 

The outer transport envelope is `NoiseTransportFrame` [src/muse_cli/gateway.py:38](), defined in `desc0.bin`:
- `chunk_id` (`i64`): Identifies a logical multi-frame message group.
- `chunk_index` (`i64`): 0-based index of the current chunk.
- `total_chunks` (`i64`): Total number of chunks belonging to this `chunk_id`.
- `payload` (`bytes`): Encrypted or unencrypted payload segment.

### Chunking and Interleaving Behavior
When a server response exceeds the standard Noise message limit (65,535 bytes), the response is split across multiple transport frames sharing a single `chunk_id` [docs/PROTOCOL.md:35-38](). 
- Frames from different `chunk_id` streams can interleave over the WebSocket [docs/PROTOCOL.md:40-41]().
- The `Gateway._read_frame()` method buffers incoming fragments per `chunk_id` until `total_chunks` are collected, concatenated, and parsed [tests/test_gateway.py:40-84]().
- If a frame arrives without `total_chunks` explicitly specified, it defaults or is treated as a single-chunk frame (`total_chunks = 1`) [tests/test_gateway.py:46-48]().

### Diagram: Frame Reassembly Flow
```mermaid
graph TD
    A["WebSocket.recv"] --> B["NoiseConnection.decrypt"]
    B --> C["NoiseTransportFrame.ParseFromString"]
    C --> D{"total_chunks > 1?"}
    D -- "Yes" --> E["Buffer in gw._chunks[chunk_id]"]
    E --> F{"All chunks received?"}
    F -- "No" --> A
    F -- "Yes" --> G["Concatenate payload parts"]
    D -- "No" --> G
    G --> H["ServiceResponse.ParseFromString"]

    classDef default stroke:#000,fill:none;
```
Sources: `docs/PROTOCOL.md:35-42`[], `src/muse_cli/gateway.py:26-41`[], `tests/test_gateway.py:14-84`[]

---

## Service Requests and Responses
Once a transport frame's payload is reassembled and parsed, it maps to inner service-level routing structures defined in `desc0.bin` / `desc1.bin`.

- **`ServiceRequest`**: Encapsulates a target service and an inner `ServiceFrame` containing an `ApplicationRequest` [docs/PROTOCOL.md:43-47]().
- **`ServiceResponse`**: Encapsulates an inner `ServiceFrame` containing an `ApplicationResponse` status, headers, and body chunks [docs/PROTOCOL.md:48-52]().
- **Stream IDs**: Stream identifiers begin at `1` and increment per request session [docs/PROTOCOL.md:45]().
- **Service IDs**: Routed services include `daemon` (0), `sentinel` (1), `vault` (2), `authd` (3), `ssh_access` (4), and `yolk` (5) [docs/PROTOCOL.md:46-47](), [src/muse_cli/gateway.py:47]().

Sources: `docs/PROTOCOL.md:43-52`[], `src/muse_cli/gateway.py:39-47`[]

---

## Receive Lock and Concurrency Control
Because the underlying Noise protocol maintains stateful encryption counters, concurrent read operations on the WebSocket tunnel lead to frame interleaving and fatal decryption errors (`BAD_DECRYPT`) [docs/PROTOCOL.md:78-81]().

To safeguard against this:
- `Gateway` instantiates a dedicated receive lock (`self._recv_lock = threading.Lock()`) [tests/test_gateway.py:17]() to serialize all read operations.
- Callers must ensure that exactly one frame consumer reads from the tunnel at any given time [docs/PROTOCOL.md:80-81]().

Sources: `docs/PROTOCOL.md:78-81`[], `src/muse_cli/gateway.py:10-18`[], `tests/test_gateway.py:14-23`[]

---

# Page: Route Table and Descriptors

# Route Table and Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/extract_routes.py](scripts/extract_routes.py)
- [src/muse_cli/desc1.bin](src/muse_cli/desc1.bin)
- [src/muse_cli/routes.json](src/muse_cli/routes.json)

</details>



This page documents the route table (`routes.json`), the protobuf binary descriptors (`desc0.bin` and `desc1.bin`), service identifiers, and the automated extraction pipeline (`scripts/extract_routes.py`) used by `muse-cli` to map high-level RPC method calls to the underlying gateway endpoints and Noise-XX envelope framing.

---

## 1. The Route Table (`routes.json`)

The `routes.json` file defines 402 remote procedure call (RPC) methods supported by the personal VM gateway. Each entry specifies how a logical method name maps to an HTTP verb, a URI path, target microservice, timeout configuration, and response serialization expectations.

### Schema and Properties

Each entry in `routes.json` conforms to a standard schema containing fields such as:
- `method`: The dot-separated logical identifier (e.g., `chat.history`, `vault.luks_status`, `dyi.export`) [src/muse_cli/routes.json:1-193]().
- `http`: The HTTP method used when tunneling over the gateway (`GET`, `POST`, `PATCH`, `DELETE`) [src/muse_cli/routes.json:1-298]().
- `path`: The URI route path, which may include path parameters like `{thread_id}` or `{action_id}` [src/muse_cli/routes.json:1-298]().
- `service`: The target internal service routing target (e.g., `yolk`, `vault`, `daemon`) [src/muse_cli/routes.json:1-298]().
- `noiseOnly`: A boolean flag indicating whether the method is strictly restricted to the encrypted Noise-XX transport layer [src/muse_cli/routes.json:1-298]().
- `requestBody`: Optional specification for request bodies, such as `"empty"` [src/muse_cli/routes.json:1-106]().
- `requestTimeoutMs` / `responseIdleTimeoutMs`: Custom timeout bounds for long-running operations like bug report collection or large data exports [src/muse_cli/routes.json:1-193]().
- `responseType`: Data handling hint, typically set to `"binary"` for streams or file downloads [src/muse_cli/routes.json:1-193]().
- `maxResponseBytes`: Safety limit on inbound payload sizes [src/muse_cli/routes.json:1-281]().

### Example Route Entries

```json
{
 "method": "vault.luks_status",
 "http": "GET",
 "path": "/luks/status",
 "service": "vault",
 "noiseOnly": true
}
```
[src/muse_cli/routes.json:13-18]()

```json
 {
  "method": "dyi.export",
  "http": "POST",
  "path": "/api/dyi/export",
  "service": "daemon",
  "requestBody": "empty",
  "noiseOnly": true,
  "responseType": "binary",
  "requestTimeoutMs": 3900000,
  "responseIdleTimeoutMs": 3900000,
  "channel": "media"
 }
```
[src/muse_cli/routes.json:183-193]()

Sources: `src/muse_cli/routes.json`

---

## 2. Protocol Descriptors (`desc0.bin` and `desc1.bin`)

The `muse-cli` package embeds compiled protocol buffer descriptor files (`desc0.bin` for `noise_transport.proto` and `desc1.bin` for `noise_envelope.proto`) to dynamically construct and decode binary frames transmitted over the WebSocket gateway connection.

### `noise_envelope.proto` Structure

The `desc1.bin` descriptor defines the envelope structures used for multiplexing application traffic over the Noise session [src/muse_cli/desc1.bin:1-50]():
- `ServiceRequest` / `ServiceResponse`: Encapsulates service selection (`ServiceType`) and payload byte arrays [src/muse_cli/desc1.bin:3-7]().
- `ServiceFrame`: Multiplexes streams via `stream_id` across `request`, `response`, `body_chunk`, and `reset` channels [src/muse_cli/desc1.bin:8-14]().
- `ApplicationRequest` / `ApplicationResponse`: Carries HTTP-like verbs, paths, headers, and body chunks [src/muse_cli/desc1.bin:19-29]().
- `ServiceType` Enum: Identifies target system daemons [src/muse_cli/desc1.bin:44-50]():
  - `SERVICE_DAEMON` (`0`) [src/muse_cli/desc1.bin:45]()
  - `SERVICE_SENTINEL` (`1`) [src/muse_cli/desc1.bin:46]()
  - `SERVICE_VAULT` (`2`) [src/muse_cli/desc1.bin:47]()
  - `SERVICE_AUTHD` (`3`) [src/muse_cli/desc1.bin:48]()
  - `SERVICE_SSH_ACCESS` (`4`) [src/muse_cli/desc1.bin:49]()
  - `SERVICE_YOLK` (`5`) [src/muse_cli/desc1.bin:50]()

### Protocol Mapping Diagram

```mermaid
graph TD
    A["ServiceRequest"] --> B["ServiceType"]
    A --> C["payload (bytes)"]
    D["ServiceFrame"] --> E["stream_id (uint64)"]
    D --> F["ApplicationRequest"]
    D --> G["ApplicationResponse"]
    D --> H["BodyChunk"]
    D --> I["Reset"]
    F --> J["verb"]
    F --> K["path"]
    F --> L["headers"]
    F --> M["body"]
```

Sources: `src/muse_cli/desc1.bin`

---

## 3. Extraction Pipeline (`scripts/extract_routes.py`)

Because the web application bundle evolves alongside the gateway backend, `muse-cli` includes an extraction script (`scripts/extract_routes.py`) that crawls `https://muse.ai/`, discovers JavaScript static chunks, and parses out both the route table and binary descriptor protobuf blobs [scripts/extract_routes.py:1-144]().

### Crawling and Chunk Discovery

The `crawl()` function uses `curl_cffi` with Chrome impersonation to fetch the root application shell using existing user authentication cookies (`_hatch_headers`) [scripts/extract_routes.py:21-49](). It recursively extracts all referenced Next.js static chunk references matching `CHUNK_RE` via a thread pool executor [scripts/extract_routes.py:29-49]().

```mermaid
graph TD
    A["scripts/extract_routes.py:main"] --> B["scripts/extract_routes.py:crawl"]
    B --> C["curl_cffi requests.get"]
    C --> D["Parse static/chunks/*.js"]
    D --> E["scripts/extract_routes.py:extract"]
    E --> F["Parse route table literals"]
    E --> G["Decode FileDescriptorProto blobs"]
    F --> H["src/muse_cli/routes.json"]
    G --> I["src/muse_cli/desc0.bin / desc1.bin"]
```

Sources: `scripts/extract_routes.py`

### Literal Parsing and Descriptors Extraction

Once chunks are retrieved:
- `extract()` searches through the chunk source code for anchor patterns like `{method:"chat.history",httpMethod:` [scripts/extract_routes.py:92-99]().
- `literal()` scans character arrays while tracking brace depth and string token states to extract balanced JSON-like JavaScript object literals [scripts/extract_routes.py:52-71]().
- `parse_route()` normalizes keys, handles boolean flags (`!0`, `!1`), integers, hex numbers, and JSON arrays [scripts/extract_routes.py:73-89]().
- Base64-encoded protobuf file descriptors (`FileDescriptorProto`) are decoded and verified against expected target names (`noise_transport.proto` and `noise_envelope.proto`) [scripts/extract_routes.py:100-109]().

Sources: `scripts/extract_routes.py`

---

# Page: Requests, Subscriptions and Downloads

# Requests, Subscriptions and Downloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/gateway.py](src/muse_cli/gateway.py)
- [tests/test_gateway.py](tests/test_gateway.py)

</details>



## Purpose and Scope

This page details the implementation of remote procedure calls, data streaming subscriptions, and binary file downloads within `muse-cli`. Built on top of the Noise-XX encrypted transport layer [src/muse_cli/gateway.py:1](), the `Gateway` class translates high-level method calls into protobuf-framed service requests [src/muse_cli/gateway.py:38-43] routed to the user's personal virtual machine (VM). 

---

## 1. Synchronous Requests (`request_to` and `call_json`)

Synchronous communication with the gateway involves opening a request against a named remote route (defined in `routes.json`) [src/muse_cli/gateway.py:44-45], streaming or writing response chunks into an output target (such as an `io.BytesIO` buffer) [tests/test_gateway.py:138-142], and returning parsed headers or JSON objects [tests/test_gateway.py:154-157].

The core methods involved in this lifecycle are:
- `Gateway._open()`: Translates method names, query parameters [tests/test_gateway.py:110-115], and bodies [tests/test_gateway.py:116-121] into a `ServiceRequest` envelope dispatched across a unique stream ID.
- `Gateway.request_to()`: Streams incoming response chunks from `_read_frame()` into a target file-like object while invoking optional progress callbacks [tests/test_gateway.py:131-143].
- `Gateway.call_json()`: A convenience wrapper around request methods that accumulates body chunks [tests/test_gateway.py:154-157] and parses them as JSON.

```mermaid
graph TD
    UserCode["User Code"] -->|Calls| CallJson["Gateway.call_json"]
    UserCode -->|Calls| ReqTo["Gateway.request_to"]
    CallJson -->|Invokes| Open["Gateway._open"]
    ReqTo -->|Invokes| Open
    Open -->|Sends ServiceRequest| Transport["NoiseTransportFrame"]
    Transport -->|WebSocket| VM["Personal VM Gateway"]
    VM -->|Streams ServiceResponse| ReadFrame["Gateway._read_frame"]
    ReadFrame -->|Reassembles Chunks| Target["io.BytesIO / JSON Payload"]

    subcode[“Code Entity Space”]
    style subcode fill:none,stroke:none
```
*Sources: `src/muse_cli/gateway.py:44-45`, `tests/test_gateway.py:109-158`*

---

## 2. Asynchronous and NDJSON Streaming Subscriptions (`subscribe_raw` and `subscribe_json`)

For real-time data feeds, agent updates, and long-running event channels, `muse-cli` utilizes streaming subscriptions. The gateway client reads continuous frames from the WebSocket connection, unspooling line-delimited JSON (NDJSON) or raw byte streams.

- `subscribe_raw()`: Yields raw byte chunks as they arrive from the active service stream.
- `subscribe_json()`: Parses incoming lines or chunks as JSON objects, filtering out empty heartbeats or keep-alives to supply structured event dicts to consumers.

```mermaid
sequenceDiagram
    participant CLI as "muse-cli"
    participant GW as "Gateway.subscribe_json"
    participant Read as "Gateway._read_frame"
    participant VM as "Personal VM"

    CLI->>GW: subscribe_json(method, query)
    GW->>VM: _open(method) via ServiceRequest
    loop Stream Processing
        VM-->>Read: NoiseTransportFrame (Chunk)
        Read-->>GW: ServiceResponse / BodyChunk
        GW-->>CLI: Yield Parsed JSON Dict
    end
```
*Sources: `src/muse_cli/gateway.py:1-48`, `tests/test_gateway.py:86-107`*

---

## 3. File Downloads (`download_file`)

Binary downloads (such as sandbox artifacts, archives, or media assets via `media_path()`) [src/muse_cli/gateway.py:55-74] are handled by streaming responses directly to disk or destination buffers using `request_to()`. Content-type headers and length attributes are extracted from the initial response frame to verify transmission success before flushing buffers.

*Sources: `src/muse_cli/gateway.py:55-74`, `tests/test_gateway.py:130-143`*

---

## 4. Timeouts and Error Handling (`GatewayError`)

Network operations enforce a default timeout (`DEFAULT_TIMEOUT = 30`) [src/muse_cli/gateway.py:48] across requests. When the gateway returns a non-200 HTTP-equivalent status code within a `ServiceResponse` [tests/test_gateway.py:144-152], the client intercepts the payload and raises a `GatewayError` [src/muse_cli/gateway.py:77-82]:

```python
class GatewayError(RuntimeError):
    def __init__(self, status, payload):
        super().__init__(f"gateway status={status} payload={payload!r}")
        self.status = status
        self.payload = payload
```
*[src/muse_cli/gateway.py:77-82]*

Additionally, authentication failures during token negotiation trigger an `AuthError` [src/muse_cli/gateway.py:51-52, 101-118], prompting cookie re-export or session refreshing [src/muse_cli/gateway.py:105].

*Sources: `src/muse_cli/gateway.py:48-82`, `tests/test_gateway.py:144-152`*

---

# Page: Browser Cookie Extraction

# Browser Cookie Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PROTOCOL.md](docs/PROTOCOL.md)
- [src/muse_cli/browsers.py](src/muse_cli/browsers.py)
- [tests/test_browsers.py](tests/test_browsers.py)

</details>



This page provides an overview of credential acquisition across platforms for `muse-cli`, detailing how authentication tokens (`hatch_sess`) are extracted from local browser profiles to establish communication with the personal VM gateway [docs/PROTOCOL.md:14-16](). 

As a parent page, this document summarizes the cross-platform extraction strategy and links to detailed child pages for macOS automated decryption and cross-platform fallbacks.

## Credential Acquisition Overview

The CLI authenticates with the gateway using browser session cookies, primarily `hatch_sess`. Rather than prompting users for manual credential entry during standard workflows, `muse-cli` inspects local browser storage directories. 

The primary implementation resides in `src/muse_cli/browsers.py`, which targets Chromium-based browsers on macOS. For other operating systems or browsers like Safari, alternative strategies such as remote debugging via `agent-browser` or manual cookie file placement are used.

```mermaid
graph TD
    User["UserCommand"] --> Dispatch["browsers.read_browser_cookies"]
    Dispatch --> PlatformCheck{"sys.platform == 'darwin'"}
    PlatformCheck -- "Yes (macOS)" --> MacExtract["src/muse_cli/browsers.py:read_cookies"]
    PlatformCheck -- "No (Linux/Windows)" --> Fallback["agent-browser Fallback Path (#4.2)"]
    MacExtract --> DBScan["browsers.cookie_stores"]
    DBScan --> SQLiteRead["browsers._muse_rows"]
    SQLiteRead --> Keychain["browsers._safe_storage_key"]
    Keychain --> Decrypt["browsers._decrypt"]
```
Sources: [src/muse_cli/browsers.py:36-64](), [src/muse_cli/browsers.py:153-164]()

## macOS Chromium Cookie Decryption

On macOS, Chromium-based browsers (Google Chrome, Brave, Arc, Microsoft Edge, and Chromium) store cookies in SQLite databases under user application support directories. Values are encrypted using AES-128-CBC with a key derived from the macOS Keychain's "Safe Storage" item.

```mermaid
graph TD
    ProfileDiscovery["browsers.cookie_stores"] --> DBFiles["Cookies / Network/Cookies"]
    DBFiles --> SafeCopy["browsers._muse_rows"]
    SafeCopy --> SQLiteDB[("SQLite DB")]
    KeychainQuery["browsers._safe_storage_key"] --> KeyDerivation["PBKDF2-HMAC-SHA1"]
    KeyDerivation --> Decryption["browsers._aes_cbc_decrypt"]
    SQLiteDB --> Decryption
    Decryption --> OutputJar["Cookie Jar & Source"]
```
Sources: [src/muse_cli/browsers.py:40-64](), [src/muse_cli/browsers.py:75-103](), [src/muse_cli/browsers.py:105-117](), [src/muse_cli/browsers.py:120-133]()

For comprehensive details on profile discovery, WAL file handling, keychain integration, and handling of AES-128-CBC v10/v24 encryption formats, see [macOS Chromium Cookie Decryption (#4.1)]().

## agent-browser Fallback Path

When running on Linux or Windows, or when automated macOS keychain access is unavailable, direct SQLite decryption is not supported by the native Python module. Under these conditions, `muse-cli` falls back to remote-debugging automation via `agent-browser` or relies on manual configuration files like `cookies.txt`.

For details on the remote-debugging protocol, browser automation steps, and manual cookie configuration, see [agent-browser Fallback Path (#4.2)]().

Sources: [docs/PROTOCOL.md:3-6]()

---

# Page: macOS Chromium Cookie Decryption

# macOS Chromium Cookie Decryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/browsers.py](src/muse_cli/browsers.py)
- [tests/test_browsers.py](tests/test_browsers.py)

</details>



## Purpose and Scope

This page details the implementation of macOS Chromium cookie extraction within `src/muse_cli/browsers.py`. The module allows `muse-cli` to read `muse.ai` session tokens (`hatch_sess` and related authentication cookies) directly from installed Chromium-based browsers (Google Chrome, Brave, Arc, Microsoft Edge, and Chromium) on macOS. This process operates entirely offline without requiring Node.js or an active browser debugging port, reading local SQLite databases and decrypting values using the macOS Keychain Safe Storage password.

Sources: [src/muse_cli/browsers.py:1-7]()

---

## Browser and Profile Discovery

The module defines a static mapping of supported browsers to their respective Application Support subdirectories, macOS Keychain service names, and keychain accounts in the `BROWSERS` dictionary [src/muse_cli/browsers.py:21-27]():

| Browser Key | Application Support Subpath | Keychain Service | Keychain Account |
| :--- | :--- | :--- | :--- |
| `chrome` | `Google/Chrome` | `Chrome Safe Storage` | `Chrome` |
| `brave` | `BraveSoftware/Brave-Browser` | `Brave Safe Storage` | `Brave` |
| `arc` | `Arc/User Data` | `Arc Safe Storage` | `Arc` |
| `edge` | `Microsoft Edge` | `Microsoft Edge Safe Storage` | `Microsoft Edge` |
| `chromium` | `Chromium` | `Chromium Safe Storage` | `Chromium` |

The function `cookie_stores(names)` scans `~/Library/Application Support` for these browser paths, inspecting profiles named `Default` or matching `Profile *` [src/muse_cli/browsers.py:40-64](). For each valid profile, it checks for cookie database files in order of precedence: `Network/Cookies` (Chromium 96+) and fallback `Cookies` [src/muse_cli/browsers.py:59-63]().

Sources: [src/muse_cli/browsers.py:18-64]()

---

## SQLite Database and WAL-Safe Parsing

Because browsers frequently lock their SQLite databases during execution, `_muse_rows(path)` safely extracts cookie records without causing database contention or corruption [src/muse_cli/browsers.py:75-103](). 

It creates a temporary directory (`muse-cli-*` with mode `0700`) [src/muse_cli/browsers.py:81]() and copies the target database along with any active Write-Ahead Log (`-wal`) or journal files [src/muse_cli/browsers.py:77-87](). To guard against race conditions where a browser checkpoints the WAL while files are being copied, `_muse_rows` verifies file statistics (`_file_stamp`) before and after copying, retrying up to 3 times [src/muse_cli/browsers.py:79-92]().

Once safely isolated, it queries the SQLite database for cookies scoped to `muse.ai` and `.muse.ai`:
```sql
SELECT host_key, name, path, is_secure, expires_utc, value, encrypted_value 
FROM cookies WHERE host_key IN ('muse.ai', '.muse.ai')
```
Sources: [src/muse_cli/browsers.py:67-103]()

---

## Keychain Integration and Safe Storage Key Derivation

Encrypted cookie values in Chromium are protected by an AES-128 key derived from the browser's Safe Storage password stored in the macOS Keychain [src/muse_cli/browsers.py:3-5](). 

The `_safe_storage_key(service, account)` function queries the keychain using the native `security` command-line tool [src/muse_cli/browsers.py:105-108]():
```python
subprocess.run(["security", "find-generic-password", "-w", "-s", service, "-a", account], ...)
```

Upon retrieval, the password is fed into Chromium's standard PBKDF2 key derivation function using 1003 iterations, a fixed salt (`saltysalt`), and a 16-byte output length to produce the raw AES key [src/muse_cli/browsers.py:116-117]():
```python
hashlib.pbkdf2_hmac("sha1", r.stdout.strip().encode(), b"saltysalt", 1003, 16)
```
macOS prompts the user with an "Allow" dialog the first time `security` accesses the keychain item, subject to a 120-second timeout (`KEYCHAIN_WAIT`) [src/muse_cli/browsers.py:29(), 107-110]().

Sources: [src/muse_cli/browsers.py:29(), 105-118]()

---

## AES-128-CBC Decryption and Version Handling

Decryption leverages native macOS CommonCrypto libraries via `ctypes` accessing `/usr/lib/libSystem.B.dylib` [src/muse_cli/browsers.py:120-121]().

```mermaid
graph TD
    A["_decrypt"] --> B["Check Blob Prefix v10/v11"]
    B --> C["_aes_cbc_decrypt"]
    C --> D["lib.CCCrypt op=1 alg=0 opt=1"]
    D --> E["Strip SHA-256 Host Prefix v24"]
    E --> F["UTF-8 Decode Plaintext"]
```
Sources: [src/muse_cli/browsers.py:120-146]()

### Decryption Pipeline Steps
1. **Blob Prefix Validation**: Ciphertext blobs must start with either `v10` or `v11` [src/muse_cli/browsers.py:135-137]().
2. **Block Decryption**: `_aes_cbc_decrypt` calls `CCCrypt` with operation `1` (decrypt), algorithm `0` (AES), options `1` (PKCS7 padding), and an Initialization Vector (IV) consisting of 16 spaces (`b" " * 16`) [src/muse_cli/browsers.py:128-132, 138]().
3. **Host Hash Stripping (v24 / Chromium 130+)**: Modern Chromium versions prefix decrypted values with the SHA-256 hash of the cookie's host key [src/muse_cli/browsers.py:139-141](). `_decrypt` checks for this 32-byte prefix and strips it if present [src/muse_cli/browsers.py:140-141]().
4. **Timestamp Conversion**: Expiration times stored as microseconds since `1601-01-01` (`expires_utc`) are converted to Unix epoch timestamps via `_expires()` [src/muse_cli/browsers.py:148-150]().

Sources: [src/muse_cli/browsers.py:120-150]()

---

## Architecture and Entity Mapping

The following diagram bridges the natural language concepts of profile discovery and keychain decryption to the concrete code entities defined in `src/muse_cli/browsers.py`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BrowserDiscovery["Browser Profile Discovery"]
        WALSafeCopy["WAL-Safe Database Copy"]
        KeychainQuery["macOS Keychain Query"]
        AESDecrypt["AES-128-CBC Decryption"]
    end

    subgraph "CodeEntitySpace"
        BrowserDiscovery --> cookie_stores[cookie_stores]
        cookie_stores --> BROWSERS[BROWSERS]
        
        WALSafeCopy --> _muse_rows[_muse_rows]
        _muse_rows --> _file_stamp[_file_stamp]
        
        KeychainQuery --> read_cookies[read_cookies]
        read_cookies --> _safe_storage_key[_safe_storage_key]
        
        AESDecrypt --> _decrypt[_decrypt]
        _decrypt --> _aes_cbc_decrypt[_aes_cbc_decrypt]
        _decrypt --> _expires[_expires]
    end
```
Sources: [src/muse_cli/browsers.py:21-64, 67-150, 153-164]()

---

# Page: agent-browser Fallback Path

# agent-browser Fallback Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/muse-cli/SKILL.md](skills/muse-cli/SKILL.md)
- [src/muse_cli/cli.py](src/muse_cli/cli.py)

</details>



## Purpose and Scope

This page documents the fallback credential acquisition path used by `muse-cli` when direct SQLite/keychain cookie extraction is unavailable (such as on Linux, Windows, or when targeting Safari). Because these platforms lack a unified, accessible keychain mechanism equivalent to macOS Safe Storage or have restricted browser cookie stores, `muse-cli` leverages the `agent-browser` utility to interface with Google Chrome's remote debugging protocol, extract valid `hatch_sess` authentication cookies from active browser tabs, and persist them securely to disk.

Sources: `skills/muse-cli/SKILL.md:74-139`(), `src/muse_cli/cli.py:1-10`()

---

## Architecture and Execution Flow

When native browser profile parsing fails or is unsupported, the authentication export command switches to the `agent-browser` driver path. The command executes external subprocess commands, parses stdout/stderr JSON envelopes, and validates the presence of the required `hatch_sess` cookie before saving it to `~/.config/muse-cli/cookies.txt`.

```mermaid
graph TD
    Start["User CLI Command"] --> CheckOS["Check Platform / Browser Target"]
    CheckOS -->|"Linux / Windows / Safari"| AgentBrowserCheck["Check agent-browser & Node.js"]
    AgentBrowserCheck -->|"Available"| RunBrowser["cli.py:_browser_run()"]
    RunBrowser -->|"Subprocess Call"| ExecSub["agent-browser cookies / tabs"]
    ExecSub --> ParseDoc["cli.py:_parse_browser_doc()"]
    ParseDoc --> Interpret["cli.py:_interpret_browser()"]
    Interpret -->|"Success"| SaveCookies["Write ~/.config/muse-cli/cookies.txt"]
    Interpret -->|"Error / Missing Tab"| HandleErr["cli.py:_export_error_kind()"]
    HandleErr --> PrintGuide["cli.py:_print_chrome_debug_steps()"]

    subcode["Code Entity Space"]
    classDef codeClass fill:none,stroke:black,stroke-width:1px;
    class RunBrowser,ParseDoc,Interpret,HandleErr,PrintGuide codeClass
```

Sources: `skills/muse-cli/SKILL.md:74-136`(), `src/muse_cli/cli.py:68-122`()

---

## Key Functions and Subprocess Integration

The core parsing and execution logic resides in `src/muse_cli/cli.py`, where subprocess output from `agent-browser` is decoded from JSON envelopes and translated into structured dictionaries or runtime exceptions.

### Document Parsing and Envelope Interpretation

`_parse_browser_doc` scans command outputs for JSON payloads, handling potential warning prefixes emitted by Node.js runtimes or browser automation daemons:

* `_parse_browser_doc(stdout)`: Iterates through lines in reverse order to locate valid JSON object boundaries `[src/muse_cli/cli.py:68-86]()`.
* `_interpret_browser(returncode, stdout, stderr, require_json)`: Inspects error states, evaluates `success: false` flags in the JSON envelope, and normalizes item lists or cookie dictionaries `[src/muse_cli/cli.py:88-111]()`.
* `_browser_run(argv, require_json)`: Wraps `subprocess.run` to invoke `agent-browser` arguments and return validated output data `[src/muse_cli/cli.py:113-122]()`.

```mermaid
sequenceDiagram
    participant CLI as "cli.py:_browser_run()"
    participant Sub as "subprocess"
    participant AB as "agent-browser CLI"
    participant Chrome as "Chrome Remote Debugging"

    CLI->>Sub: subprocess.run(argv)
    Sub->>AB: Execute command
    AB->>Chrome: Fetch debugging state / cookies
    Chrome-->>AB: Return session data
    AB-->>Sub: Print JSON envelope
    Sub-->>CLI: Returncode, stdout, stderr
    CLI->>CLI: cli.py:_parse_browser_doc()
    CLI->>CLI: cli.py:_interpret_browser()
    CLI-->>User: Structured cookie data or RuntimeError
```

Sources: `src/muse_cli/cli.py:68-122`()

---

## Error Classification and Guidance

Because remote debugging relies on user configuration (such as enabling remote debugging ports and keeping the target tab active), `muse-cli` classifies runtime failures into distinct error categories using `_export_error_kind` [src/muse_cli/cli.py:124-137]() and presents targeted remediation steps.

| Error Condition | Trigger Pattern | Remediation Handler |
| :--- | :--- | :--- |
| **Daemon Conflict** | `"daemon already running"` [src/muse_cli/cli.py:126]() | Suggests running `agent-browser close` prior to retry [skills/muse-cli/SKILL.md:134]() |
| **Debugging Disabled** | `"no running chrome"`, `"remote-debugging"` [src/muse_cli/cli.py:128-129]() | Invokes `_print_chrome_debug_steps()` to guide the user through `chrome://inspect/#remote-debugging` [src/muse_cli/cli.py:150-169]() |
| **Missing Tab** | `"no muse.ai tab open in Chrome"` [src/muse_cli/cli.py:131]() | Instructs the user to open and focus `https://muse.ai/` in the active browser window [skills/muse-cli/SKILL.md:130-131]() |
| **Manual Fallback** | Unresolvable environment or Safari usage [skills/muse-cli/SKILL.md:139]() | Invokes `_print_hand_copy()` to direct manual DevTools cookie extraction [src/muse_cli/cli.py:139-148]() |

Sources: `skills/muse-cli/SKILL.md:100-155`(), `src/muse_cli/cli.py:124-171`()

---

# Page: Terminal User Interface (TUI)

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/tui.png](assets/tui.png)
- [docs/TUI.md](docs/TUI.md)
- [src/muse_cli/bridge.py](src/muse_cli/bridge.py)
- [src/muse_cli/tui.py](src/muse_cli/tui.py)

</details>



The `muse-cli tui` command (along with bare invocation of `muse-cli` on interactive terminals) opens a full-screen terminal user interface built on [OpenTUI](https://github.com/anomalyco/opentui) and TypeScript, running on the Bun runtime [docs/TUI.md:1-4]. While `muse-cli chat` provides a line-by-line interface suited for screen readers, the TUI offers a rich, interactive window into the personal VM [docs/TUI.md:3-6]. 

The architecture separates concerns cleanly: the Python layer manages environment bootstrap, caching, and network gateways, while the Bun/TypeScript frontend completely owns the terminal rendering and user input loop [docs/TUI.md:8-22].

```mermaid
graph TD
    User["User Terminal"] -->|spawns| PythonLauncher["tui.py\n(find_bun / prepare / run_app)"]
    PythonLauncher -->|copies and installs| CacheDir["~/.cache/muse-cli/tui/<hash>"]
    CacheDir -->|executes| BunApp["bun src/main.tsx\n(OpenTUI + React Frontend)"]
    BunApp -->|spawns via pipes| PythonBridge["muse_cli.bridge\n(bridge.py / Gateway worker)"]
    PythonBridge -->|WebSocket / Noise-XX| Gateway["Muse Gateway Server"]

    subgraph Python Space
        PythonLauncher
        CacheDir
        PythonBridge
    end

    subgraph TypeScript Space
        BunApp
    end
```
**Sources:** `docs/TUI.md:8-18`, `src/muse_cli/tui.py:1-203`, `src/muse_cli/bridge.py:1-22`

---

## 5.1 Python Launcher and JSON-Lines Bridge

The Python launcher module (`src/muse_cli/tui.py`) detects a suitable Bun installation, computes a content hash of the TypeScript application files, caches a frozen-dependency copy under `~/.cache/muse-cli/tui/<hash>`, and launches the app subprocess [docs/TUI.md:28-37, src/muse_cli/tui.py:18-155]. It also manages demo mode execution utilizing mock backends [docs/TUI.md:43-47].

Concurrently, the JSON-lines bridge (`src/muse_cli/bridge.py`) acts as the exclusive process holding a `Gateway` connection [docs/TUI.md:21-22]. It communicates with the TypeScript frontend over standard input/output pipes using newline-delimited JSON messages, serializing asynchronous backend events and polling chat history [docs/TUI.md:49-141, src/muse_cli/bridge.py:1-163].

For details, see [Python Launcher and JSON-Lines Bridge](#5.1).

**Sources:** `docs/TUI.md:28-147`, `src/muse_cli/tui.py:1-203`, `src/muse_cli/bridge.py:1-163`

---

## 5.2 TypeScript App Architecture

The frontend codebase residing in the bundled TUI directory is driven by React and OpenTUI, initializing through `main.tsx` and `app.tsx` [docs/TUI.md:14]. It utilizes centralized stores, context providers, and typed bridge bindings (`bridge.ts`, `protocol.ts`) to manage session states, user actions, theme variables, and text formatting without directly performing network I/O [docs/TUI.md:20-22].

For details, see [TypeScript App Architecture](#5.2).

**Sources:** `docs/TUI.md:1-27`

---

## 5.3 TUI Components

The user-facing layout is divided into distinct modular components. The `Header` displays connectivity and system status, the `Sidebar` lists active chats and threads, the `Transcript` renders streaming messages and presentation widgets, and the `Composer` handles input submission and file attachments [docs/TUI.md:88-121]. Overlays, splash screens, and shared common components manage modals, loading states, and error handling.

For details, see [TUI Components](#5.3).

**Sources:** `docs/TUI.md:88-121`

---

## 5.4 TUI Build and Tests

The TypeScript project dependencies, compilation rules, and type definitions are specified in `package.json`, `bun.lock`, and `tsconfig.json`. Testing suites executed via Bun verify frontend logic, component behaviours, and mock bridge interactions [docs/TUI.md:43-46].

For details, see [TUI Build and Tests](#5.4).

**Sources:** `docs/TUI.md:43-46`

---

## Data Flow and Protocol Integration

```mermaid
graph LR
    UserAction["User Input / Composer"] -->|RPC Method Request| AppProtocol["protocol.ts / bridge.ts"]
    AppProtocol -->|JSON-Lines over Pipe| BridgeMain["muse_cli.bridge\n(bridge.py)"]
    BridgeMain -->|Gateway Client Call| GatewayAPI["muse_cli.gateway"]
    GatewayAPI -->|Events & Deltas| BridgeMain
    BridgeMain -->|JSON-Lines Event| AppProtocol
    AppProtocol -->|State Update| ReactStore["React Store / Context"]
    ReactStore -->|Re-render| UIComponents["TUI Components\n(Transcript / Sidebar)"]

    subgraph Bridge Process
        BridgeMain
        GatewayAPI
    end

    subgraph OpenTUI Process
        AppProtocol
        ReactStore
        UIComponents
    end
```
**Sources:** `docs/TUI.md:49-141`, `src/muse_cli/bridge.py:1-35`

---

# Page: Python Launcher and JSON-Lines Bridge

# Python Launcher and JSON-Lines Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/tui.png](assets/tui.png)
- [docs/TUI.md](docs/TUI.md)
- [src/muse_cli/bridge.py](src/muse_cli/bridge.py)
- [src/muse_cli/demo.py](src/muse_cli/demo.py)
- [src/muse_cli/tui.py](src/muse_cli/tui.py)
- [tests/test_bridge.py](tests/test_bridge.py)
- [tests/test_tui_launcher.py](tests/test_tui_launcher.py)

</details>



## Purpose and Scope

This page covers the technical architecture and implementation details of the `muse-cli` Terminal User Interface (TUI) launcher subsystem and its underlying JSON-Lines bridge. Specifically, it details `src/muse_cli/tui.py` for Bun discovery, caching, and process management [src/muse_cli/tui.py:1-245](), `src/muse_cli/bridge.py` for bidirectional newline-delimited JSON IPC framing and gateway orchestration [src/muse_cli/bridge.py:1-163](), `src/muse_cli/demo.py` for mock state generation during demo runs [src/muse_cli/demo.py:1-137](), and the associated unit test suites [tests/test_tui_launcher.py:1-151](), [tests/test_bridge.py:1-154]().

Sources: `src/muse_cli/tui.py:1-246](), `src/muse_cli/bridge.py:1-163](), `src/muse_cli/demo.py:1-137](), `docs/TUI.md:1-147]()

---

## TUI Launcher and Bun Integration (`tui.py`)

The Python launcher (`src/muse_cli/tui.py`) manages the lifecycle of the OpenTUI/Bun full-screen application. Because the full-screen terminal app is built in TypeScript on top of React and OpenTUI, the launcher handles environment validation, Bun runtime discovery, dependency caching, and process execution [docs/TUI.md:10-48]().

### Bun Discovery and Version Verification

The launcher resolves the Bun executable by checking the system `PATH` via `shutil.which("bun")`, falling back to the standard user home path (`~/.bun/bin/bun` or `bun.exe` on Windows) [src/muse_cli/tui.py:30-36](). 

Once a binary path is located, `bun_version(bun)` invokes `[bun, "--version"]` using `subprocess.run` with a timeout of 15 seconds [src/muse_cli/tui.py:38-44](). The version string is parsed using regular expressions to ensure it satisfies `MIN_BUN = (1, 3, 14)` [src/muse_cli/tui.py:19](). If Bun is missing or too old, `usable_bun()` returns `None` [src/muse_cli/tui.py:47-55]().

### Caching and Atomic Installation

To avoid redundant network calls and package installations, the launcher maintains a content-addressed cache directory under `~/.cache/muse-cli/tui/<hash>` [docs/TUI.md:31-33](), [src/muse_cli/tui.py:75-78](). 

1. **App Hashing**: `app_files(src)` walks the source app directory (`src/muse_cli/tui`), excluding volatile directories like `node_modules`, `__pycache__`, and `.DS_Store` [src/muse_cli/tui.py:21](), [src/muse_cli/tui.py:56-64](). `app_hash(src)` computes a SHA-256 hash over all relative file paths and file contents, returning a 12-character hex digest [src/muse_cli/tui.py:67-72]().
2. **Atomic Copying**: `copy_app(src, dest)` creates a temporary directory prefixed with `.tmp-` inside `dest.parent`, copies all filtered files recursively, and executes an atomic replacement via `os.replace(tmp, dest)` [src/muse_cli/tui.py:92-109]().
3. **Dependency Installation**: If the destination marker file (`.muse-cli-installed`) does not exist, `bun_install(bun, directory)` runs `bun install --frozen-lockfile` [src/muse_cli/tui.py:22](), [src/muse_cli/tui.py:80-90](), [src/muse_cli/tui.py:143-153](). Upon success, the marker file is written, and older stale cached builds older than `STALE_AFTER` (3600 seconds) are pruned via `prune_cache(keep)` [src/muse_cli/tui.py:111-128](), [src/muse_cli/tui.py:154]().

### Process Execution and Environment Setup

`run_app(bun, directory, demo)` spawns the Bun process running `src/main.tsx` [src/muse_cli/tui.py:194-200](). It injects environment variables:
- `MUSE_CLI_PYTHON=sys.executable`: Ensures the TypeScript app can spawn the Python bridge using the exact active Python interpreter [docs/TUI.md:35-37](), [src/muse_cli/tui.py:195]().
- `NODE_ENV=production`: Disables React's slower development rendering build [src/muse_cli/tui.py:197]().
- `MUSE_CLI_DEMO=1`: Set when `--demo` is passed to enable the offline mock backend [docs/TUI.md:43-47](), [src/muse_cli/tui.py:198-199]().

```mermaid
title "Launcher Lifecycle and Component Mapping"
graph TD
    UserCmd["muse-cli tui / bare entry"] --> TUIModule["tui.py (Launcher Module)"]
    TUIModule --> FindBun["tui.find_bun() & tui.usable_bun()"]
    FindBun -->|Bun found & >= 1.3.14| CalcHash["tui.app_hash() & tui.cache_root()"]
    CalcHash --> PrepareDir["tui.prepare()"]
    PrepareDir --> AtomicCopy["tui.copy_app()"]
    AtomicCopy --> BunInstall["tui.bun_install() [bun install --frozen-lockfile]"]
    BunInstall --> RunProc["tui.run_app() [subprocess.Popen(bun src/main.tsx)]"]
    RunProc --> TypeScriptApp["OpenTUI / React App (main.tsx)"]
```
Sources: `src/muse_cli/tui.py:1-246](), `docs/TUI.md:1-147]()

---

## JSON-Lines Bridge Protocol (`bridge.py`)

The bridge (`src/muse_cli/bridge.py`) runs as a subprocess spawned by the TypeScript application, communicating over standard input/output streams using newline-delimited JSON objects [docs/TUI.md:10-27](), [docs/TUI.md:49-52](). It acts as the exclusive intermediary to the Muse Gateway, ensuring that all network operations flow through a single worker thread [docs/TUI.md:21-22]().

### Protocol Framing and Piping

- **Request / Response**: The app sends JSON objects containing an `id`, a `method`, and a `params` dictionary [docs/TUI.md:53-57](). The bridge responds with matching `id` keys containing either `result` or an `error` object [docs/TUI.md:59-64]().
- **Unsolicited Events**: The bridge emits event notifications asynchronously (such as `message`, `draft`, `thinking`, `idle`, `unread`, and `log`) without an `id` field [docs/TUI.md:73-77](), [docs/TUI.md:122-134]().
- **Descriptor Separation**: To prevent stray logging or debugging `print()` statements from corrupting the IPC stream, the bridge binds its protocol parser to raw stdout file descriptors while redirecting `sys.stdout` to stderr [docs/TUI.md:23-26]().

### Message Mapping and Formatting

The bridge parses raw server chat events into normalized protocol `Message` dictionaries via `to_message(ev)` [src/muse_cli/bridge.py:80-111](). 

- **Role and Status**: Maps `message.user` and `message.assistant` event names. Assistant replies that are actively streaming have `final: false` (i.e. lacking a `status` payload field) [src/muse_cli/bridge.py:85](), [src/muse_cli/bridge.py:108]().
- **Attachments and Uploads**: User uploads parsed from `payload.metadata.attachments` are translated into `sandbox://` prefixed paths [src/muse_cli/bridge.py:51-62](), [src/muse_cli/bridge.py:118-120]().
- **Widgets and Choices**: Quick-reply options are extracted from `payload.widgets` where `kind == "option"`, exposing selectable options and current user selections [src/muse_cli/bridge.py:65-77](), [src/muse_cli/bridge.py:114-117]().
- **Cards and Presentations**: `delta.presentation` events with external links, browser tasks, or completed builds are parsed via `card(p)` into structured summary cards [src/muse_cli/bridge.py:121-163]().

```mermaid
title "Bridge Data Flow and Event Processing"
graph TD
    GatewayWS["Muse Gateway WebSocket"] --> WorkerThread["bridge.py Worker Thread"]
    WorkerThread --> PollLoop["History Polling Loop (SEND_POLL / IDLE_POLL)"]
    PollLoop --> ToMessage["bridge.to_message(ev)"]
    ToMessage --> ExtractParts["Extract uploads(), choices(), card()"]
    ExtractParts --> NDJSONOut["Stdout JSON-Lines Stream"]
    NDJSONOut --> TSApp["TypeScript App Controller / Store"]
```
Sources: `src/muse_cli/bridge.py:1-163](), `docs/TUI.md:1-147]()

---

## Demo Backend Mock (`demo.py`)

When launching with `--demo` (`MUSE_CLI_DEMO=1`), `src/muse_cli/demo.py` provides an offline mock backend (`DemoGateway`) that simulates full gateway interactions without network overhead [docs/TUI.md:43-47](), [src/muse_cli/demo.py:1-7]().

### Mock Data Structures

- **Gradient PNG Generator**: `_png(w, h)` dynamically constructs a valid raw binary PNG image buffer containing a generated color gradient, ensuring that media download commands return valid asset files [src/muse_cli/demo.py:26-39]().
- **Main Chat & Side Chats**: `MAIN_CHAT` defines a realistic script of user queries, assistant markdown responses, code blocks, presentation widgets, and proactive push notifications [src/muse_cli/demo.py:41-82](). `SIDE_CHATS` provides mocked thread archives (e.g., Lisbon trip planning, sourdough lab, Q4 launch plan) complete with pins and unread counts [src/muse_cli/demo.py:84-135]().
- **Streaming Simulation**: The demo backend responds to methods (`chat.history`, `send`, `sessions`, `open`) by streaming incremental response updates mirroring real-time token generation, governed by speed scaling multipliers (`MUSE_CLI_DEMO_SPEED`) [docs/TUI.md:43-47](), [src/muse_cli/demo.py:3-7]().

Sources: `src/muse_cli/demo.py:1-137](), `docs/TUI.md:1-147]()

---

## Launcher and Bridge Test Suites

The test suite validates launcher robustness and bridge serialization correctness.

### Launcher Tests (`tests/test_tui_launcher.py`)

- `BunDiscoveryTest`: Verifies `find_bun()` searches the system `PATH` before inspecting `~/.bun/bin/`, and tests robust regex parsing of version outputs (`1.3.14`, `1.4.0-canary`) against `MIN_BUN` [tests/test_tui_launcher.py:24-55]().
- `PrepareTest`: Validates `app_hash()` stability across `node_modules` modifications, atomic copying procedures, handling of frozen lockfile installations (`bun install --frozen-lockfile`), and stale directory pruning [tests/test_tui_launcher.py:57-140]().
- `RunAppTest`: Asserts correct environment variable injection (`MUSE_CLI_PYTHON`) and subprocess invocation parameters [tests/test_tui_launcher.py:142-151]().

### Bridge Tests (`tests/test_bridge.py`)

- `MessageMappingTest`: Tests mapping of raw event payloads to protocol messages, validating assistant streaming status (`final`), user file attachment prefixing (`sandbox://`), interactive option widget extraction (`choices`), and presentation card parsing [tests/test_bridge.py:100-154]().

Sources: `tests/test_tui_launcher.py:1-151](), `tests/test_bridge.py:1-154]()

---

# Page: TypeScript App Architecture

# TypeScript App Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/tui/src/app.tsx](src/muse_cli/tui/src/app.tsx)
- [src/muse_cli/tui/src/bridge.ts](src/muse_cli/tui/src/bridge.ts)
- [src/muse_cli/tui/src/context.tsx](src/muse_cli/tui/src/context.tsx)
- [src/muse_cli/tui/src/controller.ts](src/muse_cli/tui/src/controller.ts)
- [src/muse_cli/tui/src/format.ts](src/muse_cli/tui/src/format.ts)
- [src/muse_cli/tui/src/main.tsx](src/muse_cli/tui/src/main.tsx)
- [src/muse_cli/tui/src/protocol.ts](src/muse_cli/tui/src/protocol.ts)
- [src/muse_cli/tui/src/store.ts](src/muse_cli/tui/src/store.ts)
- [src/muse_cli/tui/src/theme.ts](src/muse_cli/tui/src/theme.ts)

</details>



This page details the architecture of the TypeScript-based Terminal User Interface (TUI) for `muse-cli`, built using OpenTUI, React, and Bun. It covers root application initialization, reactive state management via `Store`, the event-driven `Controller`, the JSON-lines inter-process communication `Bridge`, protocol definitions, and presentation utilities including formatting and theming.

---

## 1. Initialization and Root Layout (`main.tsx` & `app.tsx`)

The TUI execution begins in `src/muse_cli/tui/src/main.tsx` [src/muse_cli/tui/src/main.tsx:1-50](). It reads environment variables such as `MUSE_CLI_DEMO` and `MUSE_CLI_TUI_FAKE` [src/muse_cli/tui/src/main.tsx:10-18]() to decide whether to spawn a mock testing transport [src/muse_cli/tui/src/main.tsx:13-16]() or spawn the Python bridge process [src/muse_cli/tui/src/main.tsx:17](). 

It instantiates three core pillars of the frontend:
1. `Bridge`: Wraps the transport layer for JSON-RPC communication [src/muse_cli/tui/src/bridge.ts:29-46]().
2. `Store`: Manages immutable UI and session state [src/muse_cli/tui/src/store.ts:131-151]().
3. `Controller`: Handles business logic, network requests, and event subscriptions [src/muse_cli/tui/src/controller.ts:7-17]().

It then initializes an OpenTUI CLI renderer [src/muse_cli/tui/src/main.tsx:25-34]() and mounts the root `<App />` component [src/muse_cli/tui/src/app.tsx:52-155]() wrapped in `AppContext.Provider` [src/muse_cli/tui/src/main.tsx:44-48]().

```mermaid
graph TD
    sub0["Natural Language Space: Startup & Mount"]
    A["Bun Runtime Execution"] --> B["src/muse_cli/tui/src/main.tsx"]
    B -->|Spawns| C["src/muse_cli/tui/src/bridge.ts:spawnPythonBridge"]
    B -->|Instantiates| D["src/muse_cli/tui/src/bridge.ts:Bridge"]
    B -->|Instantiates| E["src/muse_cli/tui/src/store.ts:Store"]
    B -->|Instantiates| F["src/muse_cli/tui/src/controller.ts:Controller"]
    B -->|Creates Renderer| G["OpenTUI CLI Renderer"]
    B -->|Renders Root| H["src/muse_cli/tui/src/app.tsx:App"]
    H -->|Consumes Context| I["src/muse_cli/tui/src/context.tsx:AppContext"]
```
*Sources: [src/muse_cli/tui/src/main.tsx:1-50](), [src/muse_cli/tui/src/bridge.ts:29-170](), [src/muse_cli/tui/src/store.ts:131-151](), [src/muse_cli/tui/src/controller.ts:7-17](), [src/muse_cli/tui/src/app.tsx:52-65]()*

Inside `src/muse_cli/tui/src/app.tsx` [src/muse_cli/tui/src/app.tsx:52-155](), the `App` component organizes layout regions: the status bar (`StatusBar`) [src/muse_cli/tui/src/app.tsx:16-33](), modal overlays (`Overlay`) [src/muse_cli/tui/src/app.tsx:35-50](), sidebar navigation, transcript scrolling, and message composition. It manages terminal dimension measurements (`useTerminalDimensions`) and keyboard events to handle responsive layouts and side panels (`sidebarVisible`) [src/muse_cli/tui/src/app.tsx:60-69]().

*Sources: [src/muse_cli/tui/src/main.tsx:1-50](), [src/muse_cli/tui/src/app.tsx:1-155]()*

---

## 2. State Management and Store (`store.ts`)

State is managed by an external store pattern in `src/muse_cli/tui/src/store.ts` [src/muse_cli/tui/src/store.ts:1-167](). The `Store` class maintains an immutable `State` object [src/muse_cli/tui/src/store.ts:131-136]() and a set of listener callbacks [src/muse_cli/tui/src/store.ts:133](). React components subscribe to fine-grained selectors via `useStore`, which leverages React's `useSyncExternalStore` hook [src/muse_cli/tui/src/store.ts:153-155]().

The state structure (`State`) tracks:
- Boot phases (`BootPhase`: `starting`, `connecting`, `auth`, `ready`, `fatal`) [src/muse_cli/tui/src/store.ts:42, 46-48]()
- Connection state and VM identifiers [src/muse_cli/tui/src/store.ts:51-54]()
- Active chat session and message streams [src/muse_cli/tui/src/store.ts:55-58]()
- UI views (`View`: `chat`, `feed`, `goals`, `ideas`, `tasks`, `mail`, `files`) [src/muse_cli/tui/src/store.ts:17, 63]()
- Loadable asynchronous entities (`Loadable<T>`) representing idle, loading, ready, error, or disabled states [src/muse_cli/tui/src/store.ts:30]()
- Active overlays, toasts, unread counts, and sidebar focus states [src/muse_cli/tui/src/store.ts:64-79]()

Message reconciliation is handled by `mergeMessages`, which deduplicates and sorts incoming message chunks or updated cards by sequence number (`seq`) [src/muse_cli/tui/src/store.ts:159-167]().

*Sources: [src/muse_cli/tui/src/store.ts:1-168]*

---

## 3. Controller Logic and Event Wiring (`controller.ts`)

The `Controller` class in `src/muse_cli/tui/src/controller.ts` [src/muse_cli/tui/src/controller.ts:7-173]() bridges asynchronous UI interactions with the backend bridge. Upon instantiation, `wire()` registers event listeners on the `Bridge` instance [src/muse_cli/tui/src/controller.ts:16, 23-66]():

```mermaid
graph TD
    sub0["Natural Language Space: Bridge Event Routing"]
    A["Python Bridge Process"] -->|JSON-Lines over Stdout| B["src/muse_cli/tui/src/bridge.ts:Bridge"]
    B -->|Event Emission| C["src/muse_cli/tui/src/controller.ts:Controller.wire"]
    C -->|updates State| D["src/muse_cli/tui/src/store.ts:Store"]
    D -->|triggers re-render| E["React Components via useS"]
```
*Sources: [src/muse_cli/tui/src/bridge.ts:36-37](), [src/muse_cli/tui/src/controller.ts:23-66](), [src/muse_cli/tui/src/store.ts:141-145]()*

Key controller responsibilities include:
- **Boot Sequence (`boot`)**: Requests connection data, loads the initial chat, and transitions the app to the `ready` phase [src/muse_cli/tui/src/controller.ts:98-113]().
- **Authentication & Login (`login`, `askLogin`)**: Handles token expiration, reading browser credentials via the bridge, and managing recovery prompts [src/muse_cli/tui/src/controller.ts:115-142]().
- **Session & Chat Management (`openChat`, `refreshSessions`)**: Switches active sessions, fetches history slices, and updates unread badge states [src/muse_cli/tui/src/controller.ts:144-173]().

*Sources: [src/muse_cli/tui/src/controller.ts:1-173]*

---

## 4. Bridge and JSON-Lines Protocol Transport (`bridge.ts` & `protocol.ts`)

The transport layer in `src/muse_cli/tui/src/bridge.ts` [src/muse_cli/tui/src/bridge.ts:1-170]() implements JSON-RPC over line-delimited JSON streams. 

### Transport Interface and Bridge Execution
- `Transport`: An interface abstracting `send(line)`, `onLine(cb)`, `onClose(cb)`, and `close()` [src/muse_cli/tui/src/bridge.ts:20-25]().
- `spawnPythonBridge`: Spawns `muse_cli.bridge` using Bun's process API (`Bun.spawn`), piping `stdin` and parsing `stdout` line-by-line using a `TextDecoder` buffer [src/muse_cli/tui/src/bridge.ts:114-170]().
- `Bridge`: Manages request IDs, pending promise mappings with timeouts (default 120 seconds), and event routing [src/muse_cli/tui/src/bridge.ts:29-106]().

### Protocol Types (`protocol.ts`)
`src/muse_cli/tui/src/protocol.ts` [src/muse_cli/tui/src/protocol.ts:1-148]() defines TypeScript type mappings for all RPC methods (`Methods`) and asynchronous push events (`Events`), ensuring strict typing across the process boundary for chat sessions, messages, file references, widgets, feed units, goals, ideas, tasks, and mail threads [src/muse_cli/tui/src/protocol.ts:1-148]().

*Sources: [src/muse_cli/tui/src/bridge.ts:1-170](), [src/muse_cli/tui/src/protocol.ts:1-149]*

---

## 5. Context, Hooks, and Rendering Utilities (`context.tsx`)

`src/muse_cli/tui/src/context.tsx` [src/muse_cli/tui/src/context.tsx:1-123]() provides React Context sharing the controller and store (`AppContext`, `useApp`, `useS`) [src/muse_cli/tui/src/context.tsx:8-19](). 

It also defines specialized hooks:
- `useTick(ms, active)`: Returns a ticking counter that only updates when active, preventing idle resource consumption [src/muse_cli/tui/src/context.tsx:22-30]().
- `useNow(ms)`: Periodically updates current timestamps for relative time calculations [src/muse_cli/tui/src/context.tsx:32-39]().
- `useRenderNode()`: Customizes Markdown code-block rendering by wrapping code snippets in framed boxes with syntax title cards [src/muse_cli/tui/src/context.tsx:46-74]().
- `useSyntaxStyle()`: Caches and returns an OpenTUI `SyntaxStyle` definition mapped to theme tokens for syntax-highlighted code blocks [src/muse_cli/tui/src/context.tsx:79-123]().

*Sources: [src/muse_cli/tui/src/context.tsx:1-124]*

---

## 6. Formatting and Theming (`format.ts` & `theme.ts`)

### Formatting (`format.ts`)
`src/muse_cli/tui/src/format.ts` [src/muse_cli/tui/src/format.ts:1-170]() contains pure presentation utility functions:
- `width(s)`: Computes display cell width using `Bun.stringWidth` [src/muse_cli/tui/src/format.ts:1-3]().
- `truncate(s, n)`: Clips strings to maximum display cells with an ellipsis [src/muse_cli/tui/src/format.ts:6-15]().
- Relative time & date parsers (`ago`, `clock`, `dayLabel`, `when`, `cadence`) for human-readable timestamps and task intervals [src/muse_cli/tui/src/format.ts:38-127]().
- `fuzzyScore(query, target)`: Implements subsequence fuzzy-matching scoring for command palettes and search filters [src/muse_cli/tui/src/format.ts:152-170]().

### Theming (`theme.ts`)
`src/muse_cli/tui/src/theme.ts` [src/muse_cli/tui/src/theme.ts:1-58]() implements a Meta/Facebook-inspired dark mode palette (`theme`) [src/muse_cli/tui/src/theme.ts:3-26]() alongside gradient generation utilities (`gradient`, `mix`, `gradientAt`, `gradientWave`) for rendering animated AI rings and glowing accents [src/muse_cli/tui/src/theme.ts:28-58]().

*Sources: [src/muse_cli/tui/src/format.ts:1-170](), [src/muse_cli/tui/src/theme.ts:1-59]*

---

# Page: TUI Components

# TUI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/tui/src/components/Composer.tsx](src/muse_cli/tui/src/components/Composer.tsx)
- [src/muse_cli/tui/src/components/Header.tsx](src/muse_cli/tui/src/components/Header.tsx)
- [src/muse_cli/tui/src/components/Overlays.tsx](src/muse_cli/tui/src/components/Overlays.tsx)
- [src/muse_cli/tui/src/components/Panels.tsx](src/muse_cli/tui/src/components/Panels.tsx)
- [src/muse_cli/tui/src/components/Sidebar.tsx](src/muse_cli/tui/src/components/Sidebar.tsx)
- [src/muse_cli/tui/src/components/Splash.tsx](src/muse_cli/tui/src/components/Splash.tsx)
- [src/muse_cli/tui/src/components/Transcript.tsx](src/muse_cli/tui/src/components/Transcript.tsx)
- [src/muse_cli/tui/src/components/common.tsx](src/muse_cli/tui/src/components/common.tsx)

</details>



This page documents the Terminal User Interface (TUI) component architecture of `muse-cli`. Built using OpenTUI and React [src/muse_cli/tui/src/components/Header.tsx:2](), the TUI is structured around modular functional components located in `src/muse_cli/tui/src/components/`. These components render state managed by the central application store and dispatch actions through the `Controller` interface.

---

## Component Architecture Overview

The TUI component hierarchy maps high-level user interface elements to specific React components and files.

```mermaid
graph TD
    Root["App Root"] --> Header["Header (Header.tsx)"]
    Root --> MainArea["Main Content Area"]
    MainArea --> Sidebar["Sidebar (Sidebar.tsx)"]
    MainArea --> ChatView["Chat View"]
    MainArea --> PanelView["Data Panels (Panels.tsx)"]
    ChatView --> Transcript["Transcript (Transcript.tsx)"]
    ChatView --> Composer["Composer (Composer.tsx)"]
    Root --> Overlays["Overlays & Palette (Overlays.tsx)"]
    Root --> Splash["Splash Screen (Splash.tsx)"]

    style Root fill:none,stroke:#000,stroke-width:2px
    style Header fill:none,stroke:#000,stroke-width:1px
    style MainArea fill:none,stroke:#000,stroke-width:1px
    style Sidebar fill:none,stroke:#000,stroke-width:1px
    style ChatView fill:none,stroke:#000,stroke-width:1px
    style PanelView fill:none,stroke:#000,stroke-width:1px
    style Transcript fill:none,stroke:#000,stroke-width:1px
    style Composer fill:none,stroke:#000,stroke-width:1px
    style Overlays fill:none,stroke:#000,stroke-width:1px
    style Splash fill:none,stroke:#000,stroke-width:1px
```

*Sources: `src/muse_cli/tui/src/components/Header.tsx`, `src/muse_cli/tui/src/components/Sidebar.tsx`, `src/muse_cli/tui/src/components/Transcript.tsx`, `src/muse_cli/tui/src/components/Composer.tsx`, `src/muse_cli/tui/src/components/Panels.tsx`, `src/muse_cli/tui/src/components/Overlays.tsx`, `src/muse_cli/tui/src/components/Splash.tsx`*

---

## 1. Header Component

The `Header` component (`src/muse_cli/tui/src/components/Header.tsx`) occupies the top row of the TUI interface (`height={1}`) [src/muse_cli/tui/src/components/Header.tsx:23](). It displays the application branding using `GradientText`, view navigation tabs (`VIEWS`), current chat title truncation, unread message badges, and the live connection status indicator (`online`, `connecting`, `offline`, `auth_needed`) [src/muse_cli/tui/src/components/Header.tsx:10-20]().

When terminal width drops below 100 columns (`compact`), the header renders icon-only representations for unselected tabs to conserve horizontal space [src/muse_cli/tui/src/components/Header.tsx:17-32]().

*Sources: `src/muse_cli/tui/src/components/Header.tsx`*

---

## 2. Sidebar Component

The `Sidebar` component (`src/muse_cli/tui/src/components/Sidebar.tsx`) manages conversation list navigation. It renders fixed-width columns (`SIDEBAR_WIDTH = 30`) containing main chats, pinned sessions, and sub-threads [src/muse_cli/tui/src/components/Sidebar.tsx:8-35]().

```mermaid
graph TD
    SidebarState["Sidebar State (State.sessions)"] --> RenderList["Map Sessions to Box Elements"]
    RenderList --> SelectionCheck{"focused && i === index"}
    SelectionCheck -->|Yes| Highlight["Apply Raised Background & Focus Border"]
    SelectionCheck -->|No| Normal["Standard Card Background"]
    RenderList --> ClickEvent["onMouseDown: ctl.openChat()"]
    
    style SidebarState fill:none,stroke:#000,stroke-width:1px
    style RenderList fill:none,stroke:#000,stroke-width:1px
    style SelectionCheck fill:none,stroke:#000,stroke-width:1px
    style Highlight fill:none,stroke:#000,stroke-width:1px
    style Normal fill:none,stroke:#000,stroke-width:1px
    style ClickEvent fill:none,stroke:#000,stroke-width:1px
```

*Key Interactions:*
* **Keyboard Navigation:** When `focus === "sidebar"`, shortcut hints (`↵` to open, `n` for new, `r` to rename, `p` to pin, `a` to archive, `x` to delete) are rendered at the footer [src/muse_cli/tui/src/components/Sidebar.tsx:20,99-113]().
* **Auto-scrolling:** Uses `useRef<ScrollBoxRenderable>()` to ensure the selected session scrolls into view automatically via `scrollChildIntoView()` [src/muse_cli/tui/src/components/Sidebar.tsx:19,25-27]().

*Sources: `src/muse_cli/tui/src/components/Sidebar.tsx`*

---

## 3. Transcript Component

The `Transcript` component (`src/muse_cli/tui/src/components/Transcript.tsx`) renders message histories, tool widgets, and interactive file chips within chat views.

### Sub-Components
* `FileChips`: Renders attachment previews with MIME-type icons (`FILE_ICON`) and download triggers (`ctl.download()`) [src/muse_cli/tui/src/components/Transcript.tsx:10-41]().
* `WidgetCard`: Formats interactive structured card events (browser tasks, links, build summaries) with status badges [src/muse_cli/tui/src/components/Transcript.tsx:43-90]().
* `Choices`: Renders inline prompt options that lock upon selection and dispatch messages back through `ctl.send()` [src/muse_cli/tui/src/components/Transcript.tsx:91-132]().
* `AssistantMessage`: Memoized wrapper incorporating `useTypewriter` to stream incoming text chunks smoothly [src/muse_cli/tui/src/components/Transcript.tsx:134-169]().

```mermaid
graph TD
    IncomingMsg["New Message Data Stream"] --> Typewriter["useTypewriter Hook (target, active)"]
    Typewriter --> StepCalc["Calculate Backlog & Step Size (33ms interval)"]
    StepCalc --> StateUpdate["Update Shown Substring"]
    StateUpdate --> Render["AssistantMessage Box Rendering"]

    style IncomingMsg fill:none,stroke:#000,stroke-width:1px
    style Typewriter fill:none,stroke:#000,stroke-width:1px
    style StepCalc fill:none,stroke:#000,stroke-width:1px
    style StateUpdate fill:none,stroke:#000,stroke-width:1px
    style Render fill:none,stroke:#000,stroke-width:1px
```

*Sources: `src/muse_cli/tui/src/components/Transcript.tsx`*

---

## 4. Composer Component

The `Composer` component (`src/muse_cli/tui/src/components/Composer.tsx`) provides multi-line text input capabilities backed by OpenTUI's `TextareaRenderable` [src/muse_cli/tui/src/components/Composer.tsx:1,46]().

### Features
* **Slash Command Integration:** Typing `/` triggers fuzzy matching against the `SLASH` array (containing `/new`, `/main`, `/chats`, `/feed`, `/help`, etc.) [src/muse_cli/tui/src/components/Composer.tsx:8-23,59-69]().
* **Shell-Style History Recall:** Users can press `Up` / `Down` arrows to recall previously sent messages or user messages existing in the current transcript context via `recallList()` [src/muse_cli/tui/src/components/Composer.tsx:25-34,154-170]().
* **Imperative Handle:** Exposes `clear()`, `insert()`, `isEmpty()`, and `menuOpen()` methods via `useImperativeHandle` [src/muse_cli/tui/src/components/Composer.tsx:36,70-88]().

*Sources: `src/muse_cli/tui/src/components/Composer.tsx`*

---

## 5. Panels Component

The `Panels` component (`src/muse_cli/tui/src/components/Panels.tsx`) handles non-chat data views (`feed`, `goals`, `ideas`, `tasks`, `mail`, `files`) [src/muse_cli/tui/src/components/Panels.tsx:19-50]().

* **Panel Items:** `panelItems()` maps state slices into union types (`PanelItem`) [src/muse_cli/tui/src/components/Panels.tsx:10-18]().
* **Sorting Logic:** Tasks are prioritized with running tasks first, followed by upcoming tasks ordered by `next_run` timestamps via `sortTasks()` [src/muse_cli/tui/src/components/Panels.tsx:56-63]().
* **Contextual Help:** `PANEL_HINTS` provides bottom-bar keyboard shortcuts tailored to the active panel view [src/muse_cli/tui/src/components/Panels.tsx:105-112]().

*Sources: `src/muse_cli/tui/src/components/Panels.tsx`*

---

## 6. Overlays and Modals

Overlays (`src/muse_cli/tui/src/components/Overlays.tsx`) manage modal dialogs, confirmation prompts, and the command palette (`Palette`) [src/muse_cli/tui/src/components/Overlays.tsx]().

* **Command Palette (`Palette`)**: Indexes navigation views, session shortcuts, and global actions via `paletteCommands()` [src/muse_cli/tui/src/components/Overlays.tsx:13-61,86](). It filters user queries using fuzzy scoring and manages selection index updates via keyboard hooks (`up`, `down`, `return`) [src/muse_cli/tui/src/components/Overlays.tsx:95-121]().
* **Modal Component**: Renders centered, absolute-positioned boxes with rounded borders, semi-transparent backgrounds (`#000000AA`), and customizable z-index layers (`zIndex={50}`) [src/muse_cli/tui/src/components/Overlays.tsx:63-84]().

*Sources: `src/muse_cli/tui/src/components/Overlays.tsx`*

---

## 7. Splash Screen

The `Splash` component (`src/muse_cli/tui/src/components/Splash.tsx`) acts as the initial entry screen handling startup states, connection failures (`fatal`), and browser authentication requests (`auth`) [src/muse_cli/tui/src/components/Splash.tsx:7]().

* **Ascii Font Header:** Utilizes OpenTUI's `<ascii-font>` tag for large terminal typography when terminal dimensions allow (`width >= 44 && height >= 16`) [src/muse_cli/tui/src/components/Splash.tsx:24,31]().
* **Interactive Prompts:** Listens for keyboard triggers (`L` to sign in, `R` to retry, `Q` or `Escape` to quit) [src/muse_cli/tui/src/components/Splash.tsx:18-22]().

*Sources: `src/muse_cli/tui/src/components/Splash.tsx`*

---

## 8. Common Components

Shared UI primitives reside in `src/muse_cli/tui/src/components/common.tsx`:
* `spinner(tick)`: Cycles through Braille spinner characters (`⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏`) based on tick intervals [src/muse_cli/tui/src/components/common.tsx:4-8]().
* `GradientText`: Applies a per-character color gradient with optional wave translation phases [src/muse_cli/tui/src/components/common.tsx:10-24]().
* `Kbd`: Renders styled keyboard shortcut pills (e.g., `[ L ] sign in`) [src/muse_cli/tui/src/components/common.tsx:26-35]().
* `statusColor(status)`: Maps status strings to standardized theme colors (green for success/active, red for failure/error, yellow for running/pending) [src/muse_cli/tui/src/components/common.tsx:37-43]().

*Sources: `src/muse_cli/tui/src/components/common.tsx`*

---

# Page: TUI Build and Tests

# TUI Build and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/tui/bun.lock](src/muse_cli/tui/bun.lock)
- [src/muse_cli/tui/package.json](src/muse_cli/tui/package.json)
- [src/muse_cli/tui/test/app.test.tsx](src/muse_cli/tui/test/app.test.tsx)
- [src/muse_cli/tui/test/fake.ts](src/muse_cli/tui/test/fake.ts)
- [src/muse_cli/tui/test/logic.test.ts](src/muse_cli/tui/test/logic.test.ts)
- [src/muse_cli/tui/tsconfig.json](src/muse_cli/tui/tsconfig.json)

</details>



## Purpose and Scope
This page covers the build setup, dependency management, TypeScript configuration, testing framework, and mock transport harness for the `muse-cli` Terminal User Interface (TUI). The TUI is written in TypeScript/React using OpenTUI [src/muse_cli/tui/package.json:1-21]() and executed via Bun [src/muse_cli/tui/package.json:6-9](). Testing relies on Bun's native test runner (`bun test`) combined with React test utilities and an in-memory transport harness (`createFakeTransport`) [src/muse_cli/tui/test/app.test.tsx:1-8](), [src/muse_cli/tui/test/fake.ts:36-47]().

Sources:
- `src/muse_cli/tui/package.json:1-21`
- `src/muse_cli/tui/test/app.test.tsx:1-8`
- `src/muse_cli/tui/test/fake.ts:36-47`

---

## Build Configuration and Dependencies

The TUI package is defined as a private module (`muse-cli-tui`) inside the Python project tree [src/muse_cli/tui/package.json:1-21](). It relies on the following build files:

- `package.json`: Declares scripts for execution (`start`), test suites (`test`), and static analysis (`typecheck`). It defines core dependencies on `@opentui/core` and `@opentui/react` (version `0.8.3`), along with `react` (`19.2.0`) [src/muse_cli/tui/package.json:1-21]().
- `bun.lock`: Locks dependency graphs using lockfile version 2, resolving optional platform-specific native binaries for OpenTUI across macOS, Linux, and Windows (e.g., `@opentui/core-darwin-arm64`, `@opentui/core-linux-x64`) [src/muse_cli/tui/bun.lock:1-37]().
- `tsconfig.json`: Configures the TypeScript compiler (`tsc`) with `ESNext` target, `bundler` module resolution, and React JSX configuration using `jsxImportSource` set to `@opentui/react` [src/muse_cli/tui/tsconfig.json:1-15]().

```mermaid
graph TD
  A["package.json"] -->|Resolves packages| B["bun.lock"]
  A -->|Typechecking & Compilation| C["tsconfig.json"]
  C -->|Targets JSX| D["@opentui/react"]
  B -->|Platform Binaries| E["@opentui/core-darwin-arm64"]
  B -->|Platform Binaries| F["@opentui/core-linux-x64"]
```
*Figure 1: TUI Build System Dependency Graph*

Sources:
- `src/muse_cli/tui/package.json:1-21`
- `src/muse_cli/tui/bun.lock:1-37`
- `src/muse_cli/tui/tsconfig.json:1-15`

---

## Test Infrastructure and Fake Bridge

To test the TUI without spawning a live Python bridge process, the test suite uses an in-memory mock implementation called `createFakeTransport` [src/muse_cli/tui/test/fake.ts:36-47](). 

The fake transport implements the `Transport` interface [src/muse_cli/tui/test/fake.ts:3-5]() and simulates:
- Connection bootstrapping and authentication validation (`connect`, `login`) [src/muse_cli/tui/test/fake.ts:50-57]()
- Session listing, creation, history retrieval, and session operations (`sessions`, `open`, `history`, `new_chat`, `session_op`) [src/muse_cli/tui/test/fake.ts:58-112]()
- Message streaming semantics (`send`) which emit incremental `draft` events followed by a final `message` event [src/muse_cli/tui/test/fake.ts:70-97]()
- Feed, goals, ideas, and task endpoints [src/muse_cli/tui/test/fake.ts:113-129]()
- Fault injection configurations via `FakeOptions` (e.g., `authFails`, `mailOff`, delay overrides) [src/muse_cli/tui/test/fake.ts:6-7]()

```mermaid
graph TD
  subgraph "Test Harness Space"
    A["app.test.tsx"] -->|Initializes| B["createFakeTransport"]
    C["logic.test.ts"] -->|Pipes requests| B
  end
  subgraph "Transport Code Entities"
  B -->|"handle(method, params)"| D["Session & Message Store"]
  B -->|"emit(jsonObj)"| E["onLine callbacks"]
  end
  D -->|"Returns mock data"| B
  E -->|"Streams JSON-Lines"| A
```
*Figure 2: Fake Transport Data Flow Architecture*

Sources:
- `src/muse_cli/tui/test/fake.ts:1-175`
- `src/muse_cli/tui/test/app.test.tsx:1-20`
- `src/muse_cli/tui/test/logic.test.ts:1-20`

---

## Bun Test Suites

The TUI test suite is divided into integration tests for the React application (`test/app.test.tsx`) [src/muse_cli/tui/test/app.test.tsx:1-177]() and unit tests for the core logic layer (`test/logic.test.ts`) [src/muse_cli/tui/test/logic.test.ts:1-364]().

### Application Integration Tests (`test/app.test.tsx`)
Integration tests mount the React component hierarchy using `testRender` from `@opentui/react/test-utils` wrapped with an `AppContext` providing the `Controller` and `Store` [src/muse_cli/tui/test/app.test.tsx:1-32](). 

Key behaviors verified:
- **Chat Exploration**: Verifies initial chat list and transcript rendering [src/muse_cli/tui/test/app.test.tsx:48-54]()
- **Message Dispatch**: Tests typing text and pressing `Enter` via `s.mockInput` and verifies outbound requests in `fake.sent` [src/muse_cli/tui/test/app.test.tsx:56-63]()
- **Overlays and Focus**: Verifies shortcut handling (`Ctrl+K` palette invocation, `Tab` navigation between sidebar and composer) [src/muse_cli/tui/test/app.test.tsx:65-86]()
- **Feature Flag Handling**: Validates graceful degradation when specific backend features (such as Mail) are disabled (`mailOff: true`) [src/muse_cli/tui/test/app.test.tsx:115-125]()
- **Responsive Layout**: Asserts correct view layout transformations on narrow and 80-column terminals [src/muse_cli/tui/test/app.test.tsx:140-158]()

### Logic Unit Tests (`test/logic.test.ts`)
Unit tests validate lower-level abstractions without mounting React renderers:
- **`Bridge` Protocol**: Tests request-response correlation by ID, error mapping to `BridgeError` structures with HTTP-like status codes, timeout handling, and cleanup on transport closure [src/muse_cli/tui/test/logic.test.ts:31-87]()
- **`Controller` State Management**: Verifies boot sequences, authentication recovery flows, URL safety checks using mocked `Bun.spawn` wrappers, and draft streaming/landing synchronization [src/muse_cli/tui/test/logic.test.ts:89-170]()

Sources:
- `src/muse_cli/tui/test/app.test.tsx:1-178`
- `src/muse_cli/tui/test/logic.test.ts:1-365`

---

# Page: Agent Skill and Automation

# Agent Skill and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/muse-cli/SKILL.md](skills/muse-cli/SKILL.md)

</details>



This page provides a high-level overview of using `muse-cli` from autonomous agents and scripted pipelines. The agent skill enables AI agents to drive a personal `muse.ai` agent directly from the terminal, handle authentication across different operating systems, and perform everyday read/write tasks without manual browser interaction. 

For deep technical details, see the child pages:
- [SKILL.md Reference](#6.1) — Contents and conventions of `skills/muse-cli/SKILL.md`, read-only vs write commands, agent guidance.
- [Skill Deployment and Self-Update](#6.2) — `skill.py` installation into `~/.agents/skills`, `update.py` daily PyPI check, `muse-cli update --skill`.

---

## Agent Integration Overview

Autonomous agents can bootstrap `muse-cli` on a bare machine using isolated Python environments (`uv` or `pipx`) and interact with the personal gateway via JSON-outputting CLI commands. Agents must strictly adhere to headless execution guidelines, avoiding interactive terminal components entirely.

```mermaid
graph TD
    AgentSpace["AgentExecutionSpace"] -->|Installs| CLIInstall["uv tool install muse-cli"]
    CLIInstall -->|DeploysSkill| SkillDir["~/.agents/skills/muse-cli"]
    AgentSpace -->|ExecutesReadWrite| CLICommands["muse-cli status / threads / send"]
    CLICommands -->|ReadsCookies| AuthStore["~/.config/muse-cli/cookies.txt"]
    
    subgraph CodeSpace
        CLICommands -->|MappedIn| SkillDoc["skills/muse-cli/SKILL.md:6-164"]
    end
```
*Diagram: Bridging Agent Execution Space to CLI Code Entities.*

Sources: `skills/muse-cli/SKILL.md:6-164`

---

## 6.1. SKILL.md Reference

The `skills/muse-cli/SKILL.md` file serves as the canonical instruction manual for autonomous agents encountering a bare machine [skills/muse-cli/SKILL.md:6-10](). It defines strict behavioral boundaries, specifying that agents must interact via structured, JSON-outputting commands while strictly prohibiting interactive elements like the full-screen terminal app or plain chat REPL [skills/muse-cli/SKILL.md:12-16]().

The skill outlines a four-tier authentication sequence depending on the operating system (macOS Keychain Safe Storage, Node-based `agent-browser`, Chrome remote debugging, or manual cookie file placement) [skills/muse-cli/SKILL.md:35-155](). For comprehensive documentation on parsing rules, read-only vs. write command classifications, and recovery workflows, see [SKILL.md Reference](#6.1).

Sources: `skills/muse-cli/SKILL.md:6-155`

---

## 6.2. Skill Deployment and Self-Update

Deploying `muse-cli` involves installing the package from PyPI while simultaneously provisioning the skill bundle into the agent's local registry directory (`~/.agents/skills`) [skills/muse-cli/SKILL.md:21-25](). Automated pipelines and daemons utilize self-update routines, such as daily PyPI version checks and explicit CLI update flags, to ensure credentials, gateway protocol definitions, and skill schemas remain synchronized.

```mermaid
graph TD
    Installer["install.sh"] -->|Runs| UvInstall["uv tool install muse-cli"]
    Installer -->|CopiesSkill| TargetDir["~/.agents/skills/muse-cli"]
    
    subgraph AutomationScripts
        UpdatePy["update.py"] -->|ChecksPyPI| VersionCheck["muse-cli update --skill"]
    end
    
    TargetDir -->|MaintainedBy| UpdatePy
```
*Diagram: Skill Deployment and Update Pathways.*

Sources: `skills/muse-cli/SKILL.md:21-28`

For full details on installation bootstrapping scripts, daily version checking logic in `update.py`, and target environment mappings, see [Skill Deployment and Self-Update](#6.2).

---

# Page: SKILL.md Reference

# SKILL.md Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/muse-cli/SKILL.md](skills/muse-cli/SKILL.md)

</details>



## Purpose and Scope

This page documents the structure, operational conventions, and instruction workflows defined in `skills/muse-cli/SKILL.md`. This file serves as an embedded operational skill for autonomous AI agents, enabling them to discover, install, authenticate, and drive the `muse-cli` terminal client without human intervention. It defines strict boundaries between human-interactive tools and automated agent pipelines, handles multi-platform credential extraction, and dictates failure-handling routines.

---

## 1. Skill Metadata and Operational Conventions

The skill file begins with a YAML frontmatter block defining its agent-facing identifier and capability description, followed by directives tailored for autonomous tool execution [skills/muse-cli/SKILL.md:1-17](). 

Key conventions mandated by the skill include:
- **Environment Assumption**: Assumes a bare machine containing only the skill context, requiring zero pre-existing repositories or dependencies [skills/muse-cli/SKILL.md:8-10]().
- **Output Format**: Every command execution must print JSON to standard output, permitting automated parsing, except for explicitly designated human-only interfaces [skills/muse-cli/SKILL.md:12-14]().
- **Agent Prohibitions**: Interactive interfaces such as bare `muse-cli`, `muse-cli tui`, and `muse-cli chat` are strictly reserved for human operators and must never be invoked by agents [skills/muse-cli/SKILL.md:14-16]().

```mermaid
graph TD
    sub5[""Natural Language Prompt""] -->|"Request Muse Operation"| sub6[""Agent Skill Context""]
    sub6 -->|"Read SKILL.md Instructions"| sub7[""skills/muse-cli/SKILL.md""]
    sub7 -->|"Execute Non-Interactive"| sub8[""muse-cli status / send""]
    sub7 -->|"Forbidden Execution"| sub9[""muse-cli tui / chat""]
    sub8 -->|"Return JSON Output"| sub10[""Agent Processing Pipeline""]
    sub9 -->|"Halt / Error"| sub11[""Human-Only Enforcement""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Agent Execution Boundaries mapping natural language prompts to CLI operations.*

Sources: `skills/muse-cli/SKILL.md:1-17`

---

## 2. Installation Procedures

The skill dictates a strict top-to-bottom installation routine using the automated bootstrap script or isolated Python package managers [skills/muse-cli/SKILL.md:18-34]().

- **Bootstrap Script**: Downloads and executes the installation wrapper from the official repository [skills/muse-cli/SKILL.md:20-22]().
- **Isolation**: Installs the package from PyPI via `uv tool install muse-cli` into an isolated environment, deploying the skill definition to `~/.agents/skills/muse-cli` [skills/muse-cli/SKILL.md:24-25]().
- **Verification**: Agents must verify binary availability and execution sanity before proceeding to authentication [skills/muse-cli/SKILL.md:30-33]().

Sources: `skills/muse-cli/SKILL.md:18-34`

---

## 3. Authentication Pathways

Authentication relies on capturing browser session cookies—specifically the `hatch_sess` cookie—and storing them securely at `~/.config/muse-cli/cookies.txt` with mode `0600` [skills/muse-cli/SKILL.md:35-40](). The skill outlines four fallback strategies depending on the host OS and environment configuration:

1. **macOS Direct Keychain Extraction**: Queries local Chromium-based browser profile SQLite databases and decrypts AES-encrypted cookies using the macOS Keychain Safe Storage key via `muse-cli auth export` [skills/muse-cli/SKILL.md:42-73]().
2. **Node.js `agent-browser` Fallback**: Uses `agent-browser` via Node.js to interface with browser instances on Linux and Windows [skills/muse-cli/SKILL.md:74-98]().
3. **Chrome Remote Debugging**: Guides users to enable `chrome://inspect/#remote-debugging` in Chrome 144+ to extract active session tokens [skills/muse-cli/SKILL.md:100-136]().
4. **Manual Cookie Injection**: Direct file write for restricted environments or unsupported browsers like Safari [skills/muse-cli/SKILL.md:137-155]().

```mermaid
graph TD
    sub12[""auth export Execution""] --> sub13{"Platform Check"}
    sub13 -->|"macOS"| sub14[""browser.py SQLite/Keychain Parser""]
    sub13 -->|"Linux/Windows"| sub15[""agent-browser Bridge""]
    sub14 --> sub16[""Extract hatch_sess Cookie""]
    sub15 --> sub16
    sub16 --> sub17[""Write ~/.config/muse-cli/cookies.txt""]
    sub17 --> sub18[""muse-cli status Verification""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Authentication and Cookie Resolution Pipeline.*

Sources: `skills/muse-cli/SKILL.md:35-155`

---

## 4. Verification and Everyday Operation

Once authentication succeeds, agents confirm operational status using non-blocking status calls that query the personal VM state, thread counts, and unread metrics [skills/muse-cli/SKILL.md:156-164]().

Sources: `skills/muse-cli/SKILL.md:156-164`

---

# Page: Skill Deployment and Self-Update

# Skill Deployment and Self-Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/skill.py](src/muse_cli/skill.py)
- [src/muse_cli/update.py](src/muse_cli/update.py)
- [tests/test_skill.py](tests/test_skill.py)

</details>



## Purpose and Scope

This page documents the implementation of agent skill distribution and software self-update mechanisms within `muse-cli`. The system consists of two primary modules:
- `src/muse_cli/skill.py` [src/muse_cli/skill.py:1-62](): Manages the deployment, discovery, and atomic synchronization of the agent integration guide (`SKILL.md`) into local agent environments like `~/.agents/skills`.
- `src/muse_cli/update.py` [src/muse_cli/update.py:1-178](): Handles non-blocking daily background checks against PyPI, version comparison, tool-specific upgrade command generation (`uv`, `pipx`, or `pip`), and skill refreshing after package upgrades.

---

## 1. Skill Deployment Mechanics (`skill.py`)

Coding agents discover integration instructions by inspecting `SKILL.md` files placed in well-known locations. `muse-cli` bundles its skill document directly inside the wheel so that it always matches the installed software version [src/muse_cli/skill.py:1-5]().

### Path Resolution and Discovery
The module resolves paths using two core functions:
- `skill_path()` [src/muse_cli/skill.py:12-15](): Determines the destination path where coding agents look for the skill. It checks the `MUSE_CLI_SKILLS` environment variable, falling back to `~/.agents/skills/muse-cli/SKILL.md` [src/muse_cli/skill.py:14-15]().
- `bundled_skill()` [src/muse_cli/skill.py:18-27](): Locates the bundled `SKILL.md` file within the built wheel or within source checkouts (`skills/muse-cli/SKILL.md`) [src/muse_cli/skill.py:20-27]().

### Atomic Synchronization (`sync_skill`)
The function `sync_skill(create=False)` [src/muse_cli/skill.py:30-62]() synchronizes the bundled skill file with the destination path safely:
1. It retrieves the source path via `bundled_skill()` [src/muse_cli/skill.py:36](). If unavailable, it returns a `"no-source"` status [src/muse_cli/skill.py:38-39]().
2. It compares the content of the target file with the source. If they match, it returns `"current"` [src/muse_cli/skill.py:43-46]().
3. If the target does not exist and `create` is `False`, it returns `"absent"` [src/muse_cli/skill.py:47-48]().
4. If an update is required, it writes to a temporary file (`.SKILL.md.*`) in the destination directory using `tempfile.mkstemp` [src/muse_cli/skill.py:52](), sets appropriate permissions matching existing files [src/muse_cli/skill.py:51](), and atomically replaces the target via `os.replace` [src/muse_cli/skill.py:57]().

```mermaid
graph TD
    Start["User/CLI Invokes sync_skill(create)"] --> GetSrc["bundled_skill()"]
    GetSrc --> CheckSrc{"Source Exists?"}
    CheckSrc -->|No| ReturnNoSource["Return ('no-source', dest)"]
    CheckSrc -->|Yes| CheckDest{"Destination Exists?"}
    CheckDest -->|Yes| ReadCompare["Compare File Contents"]
    ReadCompare --> ContentsMatch{"Identical?"}
    ContentsMatch -->|Yes| ReturnCurrent["Return ('current', dest)"]
    ContentsMatch -->|No| WriteTemp["Write to tempfile.mkstemp()"]
    CheckDest -->|No| CheckCreate{"create == True?"}
    CheckCreate -->|No| ReturnAbsent["Return ('absent', dest)"]
    CheckCreate -->|Yes| WriteTemp
    WriteTemp --> SetMode["os.chmod() & os.replace()"]
    SetMode --> ReturnStatus["Return ('updated' or 'installed', dest)"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style sync_skill fill:none,stroke:#000,stroke-width:1px
```
*Sources: [src/muse_cli/skill.py:18-62](), [tests/test_skill.py:23-65]()*

---

## 2. Daily Update Check and PyPI Polling (`update.py`)

To keep users informed of new releases without disrupting automated pipelines or piped output, `muse-cli` performs a non-blocking daily check against PyPI.

### Conditions for Checking
`_should_check()` [src/muse_cli/update.py:55-63]() ensures update checks run only under safe interactive conditions:
- Suppressed if `MUSE_NO_UPDATE_CHECK` is set [src/muse_cli/update.py:56-57]().
- Suppressed in CI environments (`CI` environment variable) [src/muse_cli/update.py:58-59]().
- Suppressed if `sys.stdout` or `sys.stderr` are not attached to a TTY [src/muse_cli/update.py:60-63]().

### State Tracking and Version Comparison
- State is persisted in `~/.config/muse-cli/update.json` via `_load_state()` [src/muse_cli/update.py:66-72]() and `_save_state()` [src/muse_cli/update.py:75-83]().
- `version_key(value)` [src/muse_cli/update.py:24-33]() normalizes version strings into tuples of integers, ignoring pre-releases and suffixes.
- `is_newer(latest, current)` [src/muse_cli/update.py:35-37]() evaluates if the PyPI release exceeds the installed version.
- `start_update_check()` [src/muse_cli/update.py:96-123]() spawns a daemon `threading.Thread` to query `https://pypi.org/pypi/muse-cli/json` if the 24-hour `CHECK_INTERVAL` has elapsed [src/muse_cli/update.py:18, 86-123]().
- `finish_update_check(holder)` [src/muse_cli/update.py:126-140]() joins the background thread with a short timeout and prints an upgrade notice to `sys.stderr` if a newer version is detected [src/muse_cli/update.py:130-140]().

---

## 3. CLI Update and Skill Refresh Commands

The CLI supports explicit self-updates and manual skill synchronization via `muse-cli update` and `muse-cli update --skill`.

### Upgrade Command Resolution
`upgrade_argv()` [src/muse_cli/update.py:40-49]() inspects `sys.prefix` to detect how the tool was installed and returns the correct upgrade command array:
- If installed via `uv tools`: `["uv", "tool", "upgrade", "muse-cli"]` [src/muse_cli/update.py:44-45]()
- If installed via `pipx`: `["pipx", "upgrade", "muse-cli"]` [src/muse_cli/update.py:46-47]()
- Fallback standard pip: `[sys.executable, "-m", "pip", "install", "-U", "muse-cli"]` [src/muse_cli/update.py:48]()

### Executing `cmd_update`
When `cmd_update(args)` [src/muse_cli/update.py:161-178]() runs:
1. If `--skill` is passed, it invokes `sync_skill_cmd()` [src/muse_cli/update.py:162-163]() to update `SKILL.md` directly.
2. Otherwise, it checks that the package manager executable is available on `PATH` [src/muse_cli/update.py:165-168]().
3. It runs the package upgrade via `subprocess.call(argv)` [src/muse_cli/update.py:171]().
4. If the upgrade succeeds and the skill file exists locally, it invokes a new interpreter instance to refresh the skill from the newly installed package: `[sys.executable, "-m", "muse_cli", "update", "--skill"]` [src/muse_cli/update.py:172-177]().

```mermaid
graph TD
    CLI["User runs muse-cli update"] --> ParseArgs{"args.skill provided?"}
    ParseArgs -->|Yes| SyncSkill["sync_skill_cmd()"]
    SyncSkill --> End1["Exit with status code"]
    ParseArgs -->|No| CheckPath["Verify package manager on PATH via shutil.which()"]
    CheckPath --> RunUpgrade["subprocess.call(upgrade_argv())"]
    RunUpgrade --> UpgradeSuccess{"Exit Code == 0?"}
    UpgradeSuccess -->|No| End2["Exit with upgrade error code"]
    UpgradeSuccess -->|Yes| CheckSkillExists{"skill_path() exists?"}
    CheckSkillExists -->|No| End3["Exit 0"]
    CheckSkillExists -->|Yes| SpawnRefresh["subprocess.call([sys.executable, -m, muse_cli, update, --skill])"]
    SpawnRefresh --> End4["Exit with refresh code"]

    style CLI fill:none,stroke:#000,stroke-width:2px
    style cmd_update fill:none,stroke:#000,stroke-width:1px
```
*Sources: [src/muse_cli/update.py:143-178](), [tests/test_skill.py:73-108]()*

---

## Summary of Exit Codes and Messages

| Status / Outcome | Return Code | Message / Action (`sys.stderr`) |
| :--- | :--- | :--- |
| `"installed"` | `0` | `skill installed: ~/.agents/skills/muse-cli/SKILL.md` [src/muse_cli/update.py:153]() |
| `"updated"` | `0` | `skill updated: ~/.agents/skills/muse-cli/SKILL.md` [src/muse_cli/update.py:152]() |
| `"current"` | `0` | `skill already up to date: ~/.agents/skills/muse-cli/SKILL.md` [src/muse_cli/update.py:154]() |
| `"no-source"` | `1` | `this install has no bundled skill; run install.sh to fetch it` [src/muse_cli/update.py:155]() |
| `OSError` | `1` | `could not write the skill: <error>` [src/muse_cli/update.py:149]() |

Sources: [src/muse_cli/update.py:143-159](), [src/muse_cli/skill.py:30-62]()

---

# Page: Development, Testing and Release

# Development, Testing and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides an overview of the contributor workflow, test strategies, continuous integration and delivery pipelines, and the marketing site deployment for `muse-cli`. 

As a PARENT page, this section outlines the high-level architecture of testing, release engineering, and site hosting. For deep technical details, refer to the following child pages:
- [Python Test Suite](#7.1)
- [Versioning, CI and Publishing](#7.2)
- [Marketing Site and Assets](#7.3)

Sources: [AGENTS.md:1-134](), [pyproject.toml:1-92]()

---

## 7.1 Python Test Suite

The test suite relies on Python's built-in `unittest` framework and `unittest.mock` utilities [AGENTS.md:84](). Tests are isolated and do not execute real network requests against muse.ai; instead, network calls and the `Gateway` client are mocked [AGENTS.md:84](). 

For full details on test layout, mocking strategies, and test coverage across modules like `cli.py`, `chat.py`, `gateway.py`, `browsers.py`, `media.py`, and `skill.py`, see [Python Test Suite](#7.1).

```mermaid
graph TD
    sub5["Test Execution Space"]
    sub5 --> unittest["unittest Framework"]
    unittest --> discover["python -m unittest discover -s tests -v"]
    discover --> testChat["tests.test_chat"]
    discover --> testMedia["tests.test_media"]
    discover --> testRelease["tests.test_release"]
    
    sub6["Mocking Strategy"]
    sub6 --> mockGateway["Gateway Client Mocking"]
    sub6 --> mockNetwork["Network Isolation"]
```
*Figure 7.1: Test Suite Architecture mapping Python test commands to execution modules.*

Sources: [AGENTS.md:78-95]()

---

## 7.2 Versioning, CI and Publishing

Release version management is automated via scripts and GitHub Actions workflows [AGENTS.md:50](). Packaging uses `hatchling` as the build backend, configured via `pyproject.toml` [pyproject.toml:1-3](), while version numbers are sourced directly from `src/muse_cli/__init__.py` [AGENTS.md:47]().

For detailed information regarding release scripts (`scripts/bump_version.py`), throwaway repository testing (`tests/test_release.py`), publishing workflows, and packaging metadata, see [Versioning, CI and Publishing](#7.2).

```mermaid
graph TD
    sub7["Versioning & Release Space"]
    sub7 --> bump["scripts/bump_version.py"]
    sub7 --> testReleaseScript["tests/test_release.py"]
    sub7 --> pyproj["pyproject.toml"]
    sub7 --> initVer["src/muse_cli/__init__.py"]
    
    sub8["CI/CD Pipeline"]
    sub8 --> pubWorkflow["GitHub Actions publish workflow"]
    pubWorkflow --> wheelBuild["Hatchling Wheel & SDist Build"]
    pubWorkflow --> pypiPublish["PyPI Publication"]
```
*Figure 7.2: Versioning and Publishing entity workflow.*

Sources: [AGENTS.md:47-50](), [pyproject.toml:1-92]()

---

## 7.3 Marketing Site and Assets

The project includes a static landing page and associated media assets designed for project presentation and hosted on Firebase Hosting under the project ID `muse-cli-web` [AGENTS.md:57](). 

For details regarding `site/index.html`, visual media assets, Firebase configuration (`firebase.json`, `.firebaserc`), and deployment procedures, see [Marketing Site and Assets](#7.3).

Sources: [AGENTS.md:57-58]()

---

# Page: Python Test Suite

# Python Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/browsers.py](src/muse_cli/browsers.py)
- [src/muse_cli/chat.py](src/muse_cli/chat.py)
- [tests/test_browsers.py](tests/test_browsers.py)
- [tests/test_chat.py](tests/test_chat.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_media.py](tests/test_media.py)

</details>



The Python test suite for `muse-cli` provides unit and integration test coverage across the CLI entrypoints, interactive chat REPL, browser cookie extraction routines, gateway client interactions, media path resolution, and skill deployments. Built on Python's standard `unittest` framework and `unittest.mock`, tests execute without requiring a live personal VM or network connection by utilizing targeted mocking for gateway endpoints, filesystem state, and platform-specific keychain interactions.

Sources: `[tests/test_cli.py:1-12]()`, `[tests/test_chat.py:1-5]()`, `[tests/test_browsers.py:1-13]()`, `[tests/test_media.py:1-8]()`

## Test Suite Layout and Test Execution

The test suite resides in the `tests/` directory at the root of the repository. Each core Python module in `src/muse_cli/` corresponds to a dedicated test module in `tests/`:

| Module Under Test | Test File Path | Primary Test Classes / Focus |
| --- | --- | --- |
| `src/muse_cli/cli.py` | `tests/test_cli.py` | `LocalNameTest`, `AuthExportTest` (`[tests/test_cli.py:18-136]()`) |
| `src/muse_cli/chat.py` | `tests/test_chat.py` | `ChatReadLineTest`, `DeletedSideChatRecoveryTest`, `ChatSubcommandsTest` (`[tests/test_chat.py:7-167]()`) |
| `src/muse_cli/browsers.py` | `tests/test_browsers.py` | `ReadCookiesTest` (`[tests/test_browsers.py:40-160]()`) |
| `src/muse_cli/gateway.py` | `tests/test_gateway.py` | Protocol framing, WebSocket connections, JSON-RPC calls |
| `src/muse_cli/gateway.py` (media) | `tests/test_media.py` | `MediaPathTest`, `EventResourcesTest` (`[tests/test_media.py:10-44]()`) |

Tests are executed via standard test runners or directly through `unittest`:
```bash
python3 -m unittest discover tests
```

Sources: `[tests/test_cli.py:1-12]()`, `[tests/test_chat.py:1-5]()`, `[tests/test_browsers.py:1-13]()`, `[tests/test_media.py:1-44]()`

## Mocking Strategy for Gateway and Network

To isolate unit logic from live network environments and personal VM instances, the test suite implements a comprehensive mocking strategy:

1. **Filesystem Isolation (`tempfile.TemporaryDirectory`)**: Temporary directories isolate configuration files (`CONFIG_DIR`, `COOKIES_FILE`) and simulated Chromium SQLite cookie databases (`[tests/test_cli.py:35-36]()`, `[tests/test_browsers.py:41-43]()`).
2. **Gateway Call Mocking (`MagicMock` and `patch.object`)**: Gateway interactions are intercepted using `MagicMock` instances injected into `Chat.gw` or CLI helper functions, allowing controlled inspection of `call_json` payloads, `_open` streaming calls, and simulated `GatewayError` responses (such as 404 `not_found` errors) (`[tests/test_chat.py:48-75]()`).
3. **Keychain and Decryption Interception**: macOS keychain calls (`security find-generic-password`) and AES-CBC decryption functions (`_aes_cbc_decrypt`) are monkeypatched in `ReadCookiesTest` to return deterministic test keys (`KEY = b"k" * 16`) and pass-through decryption (`fake_decrypt`) without triggering modal OS permission prompts (`[tests/test_browsers.py:14-18]()`, `[tests/test_browsers.py:40-60]()`).

```mermaid
graph TD
    TestModule["TestModule (test_chat.py/test_cli.py)"] -->|PatchObject| TargetFunction["TargetFunction (cli.cmd_auth_export/chat.Chat)"]
    TargetFunction -->|MockedGateway| MockGW["MagicMock (gw.call_json)"]
    TargetFunction -->|MockedKeychain| MockKeychain["fake_decrypt / key_for"]
    TargetFunction -->|TemporaryStorage| TempDir["tempfile.TemporaryDirectory()"]

    subgraph "Isolation Boundary"
        MockGW
        MockKeychain
        TempDir
    end
```

Sources: `[tests/test_cli.py:32-81]()`, `[tests/test_chat.py:44-96]()`, `[tests/test_browsers.py:14-61]()`

## Submodule Coverage Details

### CLI and Auth Export (`tests/test_cli.py`)
`LocalNameTest` validates safe local filename generation from `sandbox://` URIs and remote URLs, ensuring directory traversal attempts (e.g., `sandbox://workspace/..%2F..%2Fevil.sh`) are securely constrained to target output directories (`[tests/test_cli.py:18-30]()`).
`AuthExportTest` covers cookie file permissions enforcement (`0o600`), backup file creation (`cookies.txt.bak`), fallback handling between direct browser reading and `agent-browser`, and strict validation rules preventing empty or expired session cookies from overwriting valid existing authentication states (`[tests/test_cli.py:32-136]()`).

Sources: `[tests/test_cli.py:18-136]()`

### Chat REPL and Deleted Side-Chat Recovery (`tests/test_chat.py`)
`ChatReadLineTest` checks GNU readline/libedit initialization and REPL command history file bindings (`[tests/test_chat.py:7-27]()`).
`DeletedSideChatRecoveryTest` tests `chat.is_not_found()` error detection against 404 responses and verifies that attempting to view history or send messages in a deleted side-chat triggers automatic fallback and state reset to the main chat via `save_state()` (`[tests/test_chat.py:31-96]()`).
`ChatSubcommandsTest` ensures slash commands correctly parse and dispatch to CLI handlers (such as `cmd_files` and `cmd_status`), injecting active thread IDs (`session_id`) when appropriate (`[tests/test_chat.py:98-167]()`).

Sources: `[src/muse_cli/chat.py:38-168]()`, `[tests/test_chat.py:7-167]()`

### Browser Cookie Extraction (`tests/test_browsers.py`)
`ReadCookiesTest` sets up mock SQLite databases modeling Chromium cookie stores across various profiles (`Default`, `Profile 1`, etc.). It verifies:
- Correct decryption and extraction of `hatch_sess` and `hatch_native_auth_device` cookies for `muse.ai` domains (`[tests/test_browsers.py:66-82]()`).
- Chromium v24 hash-prefix stripping (`[tests/test_browsers.py:83-90]()`).
- Profile selection logic favoring active logged-in sessions while avoiding keychain invocation for unauthenticated or expired profiles (`[tests/test_browsers.py:92-127]()`).

Sources: `[tests/test_browsers.py:40-160]()`, `[src/muse_cli/browsers.py:36-164]()`

### Media and Path Resolution (`tests/test_media.py`)
`MediaPathTest` verifies `media_path()` transformations across `sandbox://` URIs, absolute HTTP URLs, and raw paths while rejecting path traversal sequences (`[tests/test_media.py:10-21]()`).
`EventResourcesTest` tests `event_resources()` extraction from event payloads, confirming proper deduplication and identification of video, image, and file resource attachments (`[tests/test_media.py:23-44]()`).

Sources: `[tests/test_media.py:10-44]()`

## Natural Language Space to Code Entity Space Mappings

The following diagrams map conceptual testing domains and subsystems to their concrete Python test classes and modules within the codebase.

```mermaid
graph TD
    "AuthenticationAndBrowserCookies" -->|TestedBy| ReadCookiesTest["ReadCookiesTest (test_browsers.py)"]
    "CLICommandsAndAuthExport" -->|TestedBy| AuthExportTest["AuthExportTest (test_cli.py)"]
    "FilenameAndPathSafety" -->|TestedBy| LocalNameTest["LocalNameTest (test_cli.py)"]
    "ChatREPLAndSideChatRecovery" -->|TestedBy| DeletedSideChatRecoveryTest["DeletedSideChatRecoveryTest (test_chat.py)"]
    "MediaAndResourceExtraction" -->|TestedBy| EventResourcesTest["EventResourcesTest (test_media.py)"]
    
    ReadCookiesTest -->|Inspects| browsersPy["browsers.py:read_cookies()"]
    AuthExportTest -->|Inspects| cliPy["cli.py:cmd_auth_export()"]
    LocalNameTest -->|Inspects| cliNamePy["cli.py:_local_name()"]
    DeletedSideChatRecoveryTest -->|Inspects| chatPy["chat.py:Chat"]
    EventResourcesTest -->|Inspects| mediaPy["cli.py:event_resources()"]
```

Sources: `[tests/test_cli.py:18-136]()`, `[tests/test_chat.py:31-96]()`, `[tests/test_browsers.py:40-160]()`, `[tests/test_media.py:10-44]()`

```mermaid
graph TD
    SubsystemTest["SubsystemTest"] -->|test_cli.py| CLIModule["cli.py"]
    SubsystemTest -->|test_chat.py| ChatModule["chat.py"]
    SubsystemTest -->|test_browsers.py| BrowsersModule["browsers.py"]
    SubsystemTest -->|test_media.py| MediaModule["gateway.py"]

    CLIModule -->|Functions| f1["_local_name()"]
    CLIModule -->|Functions| f2["cmd_auth_export()"]
    ChatModule -->|Classes| c1["Chat"]
    ChatModule -->|Functions| f3["is_not_found()"]
    BrowsersModule -->|Functions| f4["read_cookies()"]
    BrowsersModule -->|Functions| f5["_aes_cbc_decrypt()"]
    MediaModule -->|Functions| f6["media_path()"]
    MediaModule -->|Functions| f7["event_resources()"]
```

Sources: `[src/muse_cli/chat.py:38-168]()`, `[src/muse_cli/browsers.py:36-164]()`, `[tests/test_cli.py:1-136]()`, `[tests/test_chat.py:1-167]()`, `[tests/test_browsers.py:1-160]()`, `[tests/test_media.py:1-44]()`

---

# Page: Versioning, CI and Publishing

# Versioning, CI and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [scripts/bump_version.py](scripts/bump_version.py)
- [tests/test_release.py](tests/test_release.py)

</details>



## Purpose and Scope
This page details the release engineering, packaging specification, automated version bumping, testing suites, and Continuous Integration/Continuous Deployment (CI/CD) pipelines for `muse-cli`. It covers the build configuration (`pyproject.toml`), local ignore rules (`.gitignore`), version management script (`scripts/bump_version.py`), release validation unit tests (`tests/test_release.py`), and the GitHub Actions workflow (`.github/workflows/publish.yml`).

---

## 1. Packaging Metadata and Build Specification

The project uses `hatchling` as its build backend, declared in `pyproject.toml` [pyproject.toml:1-3](). The project defines core dependencies (`curl_cffi`, `noiseprotocol`, `protobuf`) [pyproject.toml:55-59](), script entry points mapping `muse-cli` to `muse_cli.cli:main` [pyproject.toml:69-70](), and wheel build targets that bundle the TUI skill metadata (`SKILL.md`) [pyproject.toml:79-84]().

Local state, build artifacts, and dependency directories are excluded from source control via `.gitignore` [.gitignore:1-23]().

```mermaid
graph TD
    sub5["pyproject.toml"]
    sub6[".gitignore"]
    sub5 -->|"Defines project.scripts"| sub7["muse_cli.cli:main"]
    sub5 -->|"Defines tool.hatch.version"| sub8["muse_cli.__init__.py"]
    sub5 -->|"Excludes node_modules"| sub6
    sub6 -->|"Ignores local artifacts"| sub9["dist/ build/ .venv/ cookies.txt"]

    style sub5 fill:none,stroke:#333,stroke-width:2px
    style sub6 fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Packaging configuration mapping project metadata to runtime entrypoints and build exclusions.*

Sources: [pyproject.toml:1-92](), [.gitignore:1-23]()

---

## 2. Version Bumping Implementation and Tests

Version management is automated via `scripts/bump_version.py` and validated by `tests/test_release.py`. 

### Version Calculation Logic
The script reads `src/muse_cli/__init__.py` using a regular expression `VERSION` to capture the current semantic version [scripts/bump_version.py:7](). It queries local/remote git tags via `git tag --list v*` [scripts/bump_version.py:25-27]() and computes the next patch version via `next_version(current, tags)` [scripts/bump_version.py:10-16]().

```mermaid
graph TD
    sub1["scripts/bump_version.py"]
    sub2["tests/test_release.py"]
    sub3["muse_cli.__init__.py"]

    sub1 -->|"Reads __version__"| sub3
    sub1 -->|"Executes next_version()"| sub4["git tag list"]
    sub2 -->|"Validates patch increment"| sub1
    sub2 -->|"Exercises AtomicReleasePushTest"| sub5["git push --atomic"]

    style sub1 fill:none,stroke:#333,stroke-width:2px
    style sub2 fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Version increment pipeline bridging script utility functions to git operations.*

- `next_version(current, tags)`: Parses existing `vX.Y.Z` tags, finds the highest major/minor/patch tuple, and increments the patch digit [scripts/bump_version.py:10-16]().
- `bump_version(root)`: Updates `src/muse_cli/__init__.py` in-place with the newly computed version string [scripts/bump_version.py:19-30]().
- `AtomicReleasePushTest`: Validates that version commits and version tags are pushed atomically, rejecting pushes if `main` has concurrently advanced [tests/test_release.py:56-113]().

Sources: [scripts/bump_version.py:1-34](), [tests/test_release.py:1-116]()

---

## 3. GitHub Actions CI/CD Pipeline

The publishing workflow is defined in `.github/workflows/publish.yml` [.github/workflows/publish.yml:1-176](). It coordinates jobs across testing, building, tagging, and publishing.

```mermaid
graph TD
    sub1["job:build"] -->|"Outputs wheel/sdist & version"| sub3["job:record-release"]
    sub2["job:app"] -->|"Validates Bun / TUI tests"| sub3
    sub3 -->|"Git commit & atomic tag push"| sub4["job:publish"]
    sub4 -->|"Trusted publishing to PyPI"| sub5["job:github-release"]

    style sub1 fill:none,stroke:#333,stroke-width:2px
    style sub3 fill:none,stroke:#333,stroke-width:2px
    style sub4 fill:none,stroke:#333,stroke-width:2px
    style sub5 fill:none,stroke:#333,stroke-width:2px
```
*Figure 3: CI/CD workflow job dependency tree executing build, test, atomic recording, and publishing steps.*

### Workflow Jobs
1. `build`: Checks out code, executes `scripts/bump_version.py` on `main`, runs Python unit tests, builds source distributions and wheels, and runs wheel smoke tests [.github/workflows/publish.yml:17-86]().
2. `app`: Installs Bun, executes TypeScript type checks (`tsc --noEmit`), and runs full-screen app unit tests (`bun test`) [.github/workflows/publish.yml:87-106]().
3. `record-release`: Commits the version bump and creates an annotated tag (`vX.Y.Z`), pushing atomically to `main` without forcing [.github/workflows/publish.yml:107-137]().
4. `publish`: Publishes artifacts to PyPI using OpenID Connect (OIDC) trusted publishing (`pypa/gh-action-pypi-publish`) [.github/workflows/publish.yml:138-158]().
5. `github-release`: Generates release notes and attaches built distribution artifacts to a GitHub Release via `gh release create` [.github/workflows/publish.yml:159-176]().

Sources: [.github/workflows/publish.yml:1-176]()

---

# Page: Marketing Site and Assets

# Marketing Site and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.firebaserc](.firebaserc)
- [LICENSE](LICENSE)
- [assets/demo-agent.png](assets/demo-agent.png)
- [assets/flow.webp](assets/flow.webp)
- [assets/hero.webp](assets/hero.webp)
- [assets/how-it-works.webp](assets/how-it-works.webp)
- [firebase.json](firebase.json)
- [site/demo-agent.png](site/demo-agent.png)
- [site/hero.webp](site/hero.webp)
- [site/index.html](site/index.html)
- [site/muse-cli-poster.jpg](site/muse-cli-poster.jpg)
- [site/muse-cli.mp4](site/muse-cli.mp4)

</details>



## Purpose and Scope
This section covers the technical architecture, layout implementation, asset management, and hosting configuration for the `muse-cli` marketing and documentation landing page. The landing page functions as the public face of the project, hosted on Firebase Hosting at `https://muse-cli-web.web.app/`, and provides installation instructions, command summaries, agent skill details, and visual demonstrations of the terminal client.

---

## Landing Page Implementation (`site/index.html`)

The public landing page is structured as a single-file, responsive HTML document located at `[site/index.html:1-202]()`. It uses native semantic HTML5 elements (`header`, `main`, `section`, `figure`, `footer`) combined with an embedded CSS design system and minimalist vanilla JavaScript for copy-to-clipboard functionality.

### Metadata and SEO
The document head includes comprehensive Open Graph and Twitter Card metadata to ensure rich link previews across social platforms and documentation aggregators:
* Page Title: `[site/index.html:6-6]()`
* Description & Open Graph tags: `[site/index.html:7-12]()`
* Twitter Card configuration: `[site/index.html:13-16]()`
* Custom inline SVG data-URI favicon representing the CLI prompt (`>_`): `[site/index.html:17-17]()`

### CSS Custom Properties and Design System
Styling is self-contained within an internal `<style>` block using CSS custom properties (`:root`) to define a cohesive, dark-themed terminal aesthetic:
* Colors: `--bg` (`#0a0e14`), `--panel` (`#111927`), `--line` (`#1e2a3f`), `--text` (`#e9eff8`), `--body` (`#a7b4c9`), `--dim` (`#7a89a3`), and `--accent` (`#4cc38a`) `[site/index.html:19-29]`.
* Typography: System sans-serif stacks for prose (`--sans`) and fallback monospace stacks for command lines and code blocks (`--mono`) `[site/index.html:27-28]`.
* Accessibility: Explicit focus-visible outlines tied to `--accent` (`[site/index.html:33-33]()`) and an off-screen skip link (`.skip`) for screen reader users (`[site/index.html:34-35]()`).

```mermaid
graph TD
    subgraph "Document Structure [site/index.html]"
        Head["HTML Head <head> (SEO & Meta)"] --> Body["HTML Body <body>"]
        Body --> Skip["Skip Link [.skip]"]
        Body --> Header["Header Nav [<header>]"]
        Body --> Main["Main Content [<main id='main'>]"]
        Main --> Intro["Intro Section [.intro]"]
        Main --> Demo["Video Demo Section"]
        Main --> Commands["Commands Section"]
        Body --> Footer["Footer Links [<footer>]"]
    end

    Sources: site/index.html:1-203
```

Sources: `[site/index.html:1-202]()`

---

## Media Assets and Visual Presentation

The marketing site integrates multiple binary and compressed visual assets to demonstrate the terminal workflow without requiring an immediate local installation:

* **Hero & Flow Images**: `[assets/hero.webp]()` and `[assets/flow.webp]()` provide compressed WebP visual context for social previews and page headers.
* **Demonstration Video**: `[site/muse-cli.mp4]()` paired with `[site/muse-cli-poster.jpg]()` delivers a 30-second loop showcasing interactive terminal usage.
* **Agent Integration Illustration**: `[assets/demo-agent.png]()` and `[assets/how-it-works.webp]()` illustrate the underlying architecture connecting the user terminal to the personal VM gateway.

```mermaid
graph LR
    subgraph "Asset Pipeline [Natural Language Space]"
        MP4["muse-cli.mp4"] --> HTMLVideo["Figure Video Element"]
        JPG["muse-cli-poster.jpg"] --> VideoPoster["Video Poster Attribute"]
        WEBP["hero.webp"] --> OpenGraph["OG Image Meta Tag"]
        PNG["demo-agent.png"] --> DocFigure["Illustration Figure"]
    end

    subgraph "Code Entity Space"
        HTML["site/index.html"] --> Render["Firebase Hosting Runtime"]
    end

    HTMLVideo --> HTML
    VideoPoster --> HTML
    OpenGraph --> HTML
    DocFigure --> HTML

    Sources: site/index.html:11-16, site/index.html:63-68
```

Sources: `[site/index.html:11-16](), [site/index.html:63-68]()`

---

## Firebase Hosting Configuration and Deployment

The marketing site is deployed and hosted using Firebase Hosting. The deployment is governed by two root configuration files: `.firebaserc` and `firebase.json`.

### Project Mapping (`.firebaserc`)
The `.firebaserc` file maps the default Firebase project alias to `muse-cli-web`:
```json
{
  "projects": {
    "default": "muse-cli-web"
  }
}
```
*Sources: `[.firebaserc:1-5]()`*

### Hosting Rules (`firebase.json`)
The `firebase.json` file configures the hosting module, pointing the public web root to the `site` directory while ignoring configuration manifests and local development artifacts:
```json
{
  "hosting": {
    "public": "site",
    "ignore": ["firebase.json", "**/.*", "**/node_modules/**"]
  }
}
```
*Sources: `[firebase.json:1-6]()`*

```mermaid
graph TD
    subgraph "Deployment Pipeline [Code Entity Space]"
        Dev["Local Workspace Directory"] -->|firebase.json| PublicDir["Public Directory: site/"]
        Dev -->|.firebaserc| ProjectAlias["Project ID: muse-cli-web"]
        PublicDir --> CLI["Firebase CLI Deployment"]
        ProjectAlias --> CLI
        CLI --> Hosting["Firebase Hosting CDN (muse-cli-web.web.app)"]
    end

    Sources: firebase.json:1-6, .firebaserc:1-5
```

Sources: `[firebase.json:1-6](), [.firebaserc:1-5]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/PROTOCOL.md](docs/PROTOCOL.md)
- [src/muse_cli/cli.py](src/muse_cli/cli.py)
- [src/muse_cli/gateway.py](src/muse_cli/gateway.py)
- [tests/test_gateway.py](tests/test_gateway.py)

</details>



## Purpose and Scope

This page provides precise technical definitions for codebase-specific terms, architectural primitives, protocol components, and data structures used across `muse-cli`. Each entry details its architectural role, behavior, data flow, and code pointers to the relevant implementation modules.

---

## 1. Authentication and Credential Terms

### hatch_sess
The primary session cookie required by the muse.ai gateway to authenticate API calls and WebSocket connections. It must be present in the local cookie file (`~/.config/muse-cli/cookies.txt`) before any gateway commands can be executed.
- **Code Pointer:** `[src/muse_cli/cli.py:144-145]()`, `[src/muse_cli/gateway.py:132-136]()`
- **Sources:** `[src/muse_cli/cli.py:144-145]()`, `[src/muse_cli/gateway.py:132-136]()`

### Safe Storage key
The cryptographic key retrieved from the macOS Keychain (stored under entries like "Chrome Safe Storage") used by Chromium browsers to encrypt and decrypt stored session cookies on macOS.
- **Code Pointer:** `[src/muse_cli/browsers.py:1-40]()` (referenced in AGENTS overview)
- **Sources:** `[AGENTS.md:24-25]()`

### agent-browser
An external helper tool or automation script utilized on Linux and Windows platforms to interact with a running Chrome instance via remote debugging ports to extract authentication cookies when direct SQLite database reads (such as on macOS) are unavailable.
- **Code Pointer:** `[src/muse_cli/cli.py:68-122]()`
- **Sources:** `[src/muse_cli/cli.py:68-122]()`, `[AGENTS.md:21-23]()`

---

## Diagram: Natural Language to Code Entity Space (Authentication Flow)

```mermaid
graph TD
    sub5["Natural Language Space"] --> sub6["Code Entity Space"]
    sub5_1[""Export login cookies from browser""] --> sub6_1[""cli.cmd_auth_export()""]
    sub5_2[""Verify authentication token""] --> sub6_2[""gateway.fetch_access_token()""]
    sub5_3[""Discover assigned personal VM""] --> sub6_3[""gateway.fetch_session_info()""]
    sub5_4[""Obtain hatch connection token""] --> sub6_4[""gateway.fetch_hatch_token()""]

    sub6_1 --> sub6_2
    sub6_2 --> sub6_3
    sub6_3 --> sub6_4

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
```
Sources: `[src/muse_cli/cli.py:5-7]()`, `[src/muse_cli/gateway.py:101-168]()`

---

## 2. Gateway and Protocol Layer Terms

### Noise-XX
The cryptographic handshake and transport encryption protocol (`Noise_XX_25519_AESGCM_SHA256`) used over WebSockets to secure communication between `muse-cli` and the user's personal virtual machine (VM) gateway.
- **Code Pointer:** `[docs/PROTOCOL.md:18-34]()`, `[src/muse_cli/gateway.py:18-185]()`
- **Sources:** `[docs/PROTOCOL.md:18-34]()`, `[src/muse_cli/gateway.py:18-185]()`

### NoiseTransportFrame
A protobuf message structure (`ingress_rev_proxy.NoiseTransportFrame`) that wraps service request and response payloads, handling multiplexing, chunking indices, total chunks, and binary transport payload containers.
- **Code Pointer:** `[src/muse_cli/gateway.py:38-40]()`, `[tests/test_gateway.py:34-36]()`
- **Sources:** `[src/muse_cli/gateway.py:38-40]()`, `[tests/test_gateway.py:34-36]()`

### stream_id
An integer identifier assigned to multiplexed application requests and responses flowing over the encrypted Noise tunnel, allowing concurrent or interleaved traffic segregation.
- **Code Pointer:** `[docs/PROTOCOL.md:43-45]()`, `[tests/test_gateway.py:26-31]()`
- **Sources:** `[docs/PROTOCOL.md:43-45]()`, `[tests/test_gateway.py:26-31]()`

### chunk_id
An 64-bit integer identifier (`chunk_id`) used to track fragmented payloads split across multiple transport frames when messages exceed standard Noise message limits (65,535 bytes).
- **Code Pointer:** `[docs/PROTOCOL.md:35-42]()`, `[tests/test_gateway.py:34-36]()`
- **Sources:** `[docs/PROTOCOL.md:35-42]()`, `[tests/test_gateway.py:34-36]()`

### hatch
The shared gateway infrastructure host (`hatch.metaaivm.com`) and VM management architecture that orchestrates authentication, token issuance, and secure WebSocket proxying to individual personal VMs.
- **Code Pointer:** `[docs/PROTOCOL.md:29-31]()`, `[src/muse_cli/gateway.py:24-25]()`
- **Sources:** `[docs/PROTOCOL.md:29-31]()`, `[src/muse_cli/gateway.py:24-25]()`

### yolk
Service ID `5` within the gateway protocol, representing auxiliary daemon functions or internal service hooks exposed over the encrypted transport layer.
- **Code Pointer:** `[src/muse_cli/gateway.py:47]()`, `[tests/test_gateway.py:123-128]()`
- **Sources:** `[src/muse_cli/gateway.py:47]()`, `[tests/test_gateway.py:123-128]()`

### routes.json
A generated JSON file containing the 402 reverse-engineered gateway API methods, paths, and associated service mappings extracted from the muse.ai web application bundles.
- **Code Pointer:** `[src/muse_cli/routes.json:1-1]()` (loaded at `[src/muse_cli/gateway.py:44-45]()`)
- **Sources:** `[AGENTS.md:44-46]()`, `[src/muse_cli/gateway.py:44-45]()`

### desc0.bin / desc1.bin
Compiled protobuf FileDescriptorProto binary files used by `descriptor_pool` to dynamically construct message classes (`_msg()`) for framing, service requests, and responses without static stub compilation.
- **Code Pointer:** `[src/muse_cli/gateway.py:26-36]()`
- **Sources:** `[AGENTS.md:44-46]()`, `[src/muse_cli/gateway.py:26-36]()`

### Trusted Network
The secure internal network topology or access authorization context enforced by the personal VM gateway for routing authenticated instructions.
- **Code Pointer:** `[docs/PROTOCOL.md:1-25]()`
- **Sources:** `[docs/PROTOCOL.md:1-25]()`

---

## Diagram: Natural Language to Code Entity Space (Gateway Framing)

```mermaid
graph TD
    sub3["Natural Language Space"] --> sub4["Code Entity Space"]
    sub3_1[""Read incoming encrypted transport frame""] --> sub4_1[""gateway.Gateway._read_frame()""]
    sub3_2[""Reassemble chunked payloads""] --> sub4_2[""gateway.NoiseTransportFrame""]
    sub3_3[""Dispatch service application request""] --> sub4_3[""gateway.Gateway._open()""]
    sub3_4[""Parse method route table""] --> sub4_4[""gateway.ROUTES""]

    sub4_1 --> sub4_2
    sub4_1 --> sub4_3
    sub4_3 --> sub4_4

    style sub3 fill:none,stroke:#000,stroke-width:1px
    style sub4 fill:none,stroke:#000,stroke-width:1px
```
Sources: `[src/muse_cli/gateway.py:38-46]()`, `[tests/test_gateway.py:40-59]()`

---

## 3. Data and Application Concepts

### sandbox://
A virtual URI scheme (`sandbox://workspace/...`) used by the agent to reference files located inside the agent's sandboxed workspace storage. These are mapped directly to `/media/raw/` paths for binary retrieval.
- **Code Pointer:** `[src/muse_cli/gateway.py:55-75]()`, `[docs/PROTOCOL.md:82-88]()`
- **Sources:** `[src/muse_cli/gateway.py:55-75]()`, `[docs/PROTOCOL.md:82-88]()`

### side chat
A secondary, isolated chat thread scoped by a specific `session_id` parameter, allowing parallel conversations with the agent apart from the main transcript.
- **Code Pointer:** `[docs/PROTOCOL.md:58-59]()`, `[src/muse_cli/gateway.py:151-168]()`
- **Sources:** `[docs/PROTOCOL.md:58-59]()`, `[src/muse_cli/cli.py:1-10]()`

### feed unit
An individual item, post, or reaction unit in the personal agent feed stream supporting interactions like likes, loves, or dislikes.
- **Code Pointer:** `[docs/PROTOCOL.md:116-117]()`
- **Sources:** `[docs/PROTOCOL.md:116-117]()`

### idea card
Structured interactive cards or prompts executed via API endpoints (`api.idea-cards.execute`) to trigger specialized workflows or agent tasks.
- **Code Pointer:** `[docs/PROTOCOL.md:118-120]()`
- **Sources:** `[docs/PROTOCOL.md:118-120]()`

### Muse Mail
Messaging and email integration channels handled via the personal agent environment.
- **Code Pointer:** `[docs/PROTOCOL.md:1-25]()`
- **Sources:** `[docs/PROTOCOL.md:1-25]()`

### DYI export
The Do-It-Yourself data export mechanism invoked via service requests to bundle and download user workspace archives or account data streams.
- **Code Pointer:** `[src/muse_cli/gateway.py:118-122]()`, `[tests/test_gateway.py:131-143]()`
- **Sources:** `[src/muse_cli/gateway.py:118-122]()`, `[tests/test_gateway.py:131-143]()`

### presentation event
A specialized history event (`delta.presentation`) carrying rich widgets, images, files, or external links rendered by the agent following text replies.
- **Code Pointer:** `[docs/PROTOCOL.md:89-101]()`
- **Sources:** `[docs/PROTOCOL.md:89-101]()`

---

## 4. User Interface Architecture Terms

### OpenTUI
The TypeScript full-screen TUI framework built with React and Bun used for rendering interactive terminal dashboards and user interfaces.
- **Code Pointer:** `[AGENTS.md:33-37]()` (implemented in `src/muse_cli/tui/`)
- **Sources:** `[AGENTS.md:33-37]()`

### bridge
The JSON-lines protocol over stdio pipes that facilitates communication between the Python CLI launcher and the TypeScript OpenTUI process.
- **Code Pointer:** `[src/muse_cli/bridge.py:1-10]()` (referenced in `[AGENTS.md:35-37]()`)
- **Sources:** `[AGENTS.md:35-37]()`