# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/README_en.md](docs/README_en.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [llms.txt](llms.txt)

</details>



This page introduces Agent Reach: an internet access bridge for AI agents via a single JSON-emitting command-line interface (`agent-reach`), the channel model, the `~/.agent-reach/` state root, the read-only security boundary, and the v1.6 unified-entry rebuild [CHANGELOG.md:26-27](), [llms.txt:3-16](). 

For detailed module-level architecture, see [Architecture](#1.1). For installation and verification steps, see [Getting Started](#1.2).

---

## Core Concepts & The v1.6 Rebuild

Agent Reach acts as a bridge connecting AI agents (such as Claude Code, Codex, and OpenClaw) to platforms that require login walls, specialized search capabilities, or structured parsing (e.g., Bilibili, YouTube, GitHub, V2EX, Xiaohongshu, Twitter/X) [README.md:79-85](), [llms.txt:3-4](). 

The v1.6 architecture introduces several foundational design pillars:
- **Unified Entry**: Agents invoke a single CLI binary (`agent-reach`), routing requests uniformly and emitting a standardized JSON result envelope (`schema_version`, `ok`, `channel`, `action`, `backend`, `items`, `meta`, `error`) [CHANGELOG.md:26-27](), [llms.txt:16]().
- **The Channel Model**: Channels encapsulate platform-specific integrations categorized into `default`, `optional`, and `experimental` tiers [CHANGELOG.md:49](), [llms.txt:22-26]().
- **State Root (`~/.agent-reach/`)**: All binaries, tool versions, isolated browser profiles, cookies, and configuration are consolidated under `~/.agent-reach/` rather than scattering files across the host system [CHANGELOG.md:26-28](), [llms.txt:18-20]().
- **Read-Only Boundary**: Browser sessions and site tool operations execute read-only queries against local user sessions or a dedicated isolated browser (`CloakBrowser`), preserving privacy and avoiding credential harvesting [README.md:94-98](), [CHANGELOG.md:53](), [docs/troubleshooting.md:43-45]().

Sources: [README.md:79-98](), [CHANGELOG.md:26-53](), [llms.txt:3-26](), [docs/troubleshooting.md:43-45]()

---

## System Architecture Bridge

The following diagram maps natural language agent intents and CLI commands down to the exact Python execution entities in the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL[""Agent Natural Language Request""]
        Cmd[""agent-reach <channel> <action> [args]""]
    end

    subgraph "Code Entity Space"
        CLI[""agent_reach/runtime/cli.py\n(Unified Entrypoint)""]
        Dispatch[""agent_reach/runtime/dispatch.py\n(run_action & Fallback)""]
        Registry[""agent_reach/channels/__init__.py\n(Channel Registry)""]
        BaseChannel[""agent_reach/channels/base.py\n(BaseChannel ABC)""]
        Backend[""agent_reach/backends/\n(clis, cdp, opencli, cloak)""]
    end

    NL --> Cmd
    Cmd --> CLI
    CLI --> Dispatch
    Dispatch --> Registry
    Registry --> BaseChannel
    BaseChannel --> Backend
```
Sources: [CHANGELOG.md:26-62](), [llms.txt:11-17]()

---

## State & Storage Layout

Agent Reach maintains a strict isolation boundary by placing all runtime data under a single state root directory (`~/.agent-reach/`) [CHANGELOG.md:26-27]().

```mermaid
graph TD
    subgraph "State Root Space"
        Root[""~/.agent-reach/""]
        Tools[""tools/\n(Private tool binaries, node, ffmpeg)""]
        Sessions[""sessions/\n(CLI tool login tokens)""]
        Browser[""browser/\n(Dedicated CloakBrowser profile & CDP)""]
        StateJson[""state.json\n(Channels, cooldowns, check evidence)""]
        ConfigYaml[""config.yaml\n(Restricted permissions, API keys)""]
    end

    Root --> Tools
    Root --> Sessions
    Root --> Browser
    Root --> StateJson
    Root --> ConfigYaml
```
Sources: [CHANGELOG.md:26-68](), [docs/troubleshooting.md:72-76]()

---

## Child Pages & Further Reading

- [Architecture](#1.1) — Detailed end-to-end flow from `agent_reach/cli.py` bootstrap to `runtime/cli.py` unified dispatch, channel action backends, URL routing, directory layout (`~/.agent-reach/tools/`, `sessions/`, `state.json`, `config.yaml`), and layer separation (`runtime/`, `channels/`, `backends/`, `utils/`).
- [Getting Started](#1.2) — Instructions for installation via `uv tool install` from release archives, executing `agent-reach setup`, adding optional channels, running diagnostic checks (`doctor`/`check`), and upgrading from v1.5 `pip`/`pipx` installations.

Sources: [CHANGELOG.md:43-57](), [llms.txt:5-10]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [agent_reach/channels/__init__.py](agent_reach/channels/__init__.py)
- [agent_reach/cli.py](agent_reach/cli.py)
- [agent_reach/runtime/cli.py](agent_reach/runtime/cli.py)
- [agent_reach/runtime/dispatch.py](agent_reach/runtime/dispatch.py)
- [tests/test_channel_contracts.py](tests/test_channel_contracts.py)
- [tests/test_public_first.py](tests/test_public_first.py)

</details>



This page details Agent Reach's end-to-end architecture: the execution pipeline from `agent_reach/cli.py` bootstrap through `agent_reach/runtime/cli.py` and `dispatch.run_action` to platform-specific action backends; system layering across `runtime/`, `channels/`, `backends/`, and `utils/`; channel registry and URL routing for `read`; and the local state root located at `~/.agent-reach/`.

---

## End-to-End Execution Flow

When an agent or user invokes the console script, execution flows from the lightweight console entry point to the unified runtime CLI, passes through action validation and dispatch, and invokes the appropriate channel backend.

**Diagram: End-to-End Execution Pipeline (Natural Language to Code Entities)**

```mermaid
graph TD
    user["User / AI Agent"] --> cli["agent_reach/cli.py:main"]
    cli --> runtime["agent_reach/runtime/cli.py:main"]
    runtime --> router{"Command Type"}
    
    router -->|"Channel Action"| cmdAction["agent_reach/runtime/cli.py:_cmd_action"]
    router -->|"Read URL"| cmdRead["agent_reach/runtime/cli.py:_cmd_read"]
    router -->|"Management"| cmdMgmt["agent_reach/runtime/cli.py:_mgmt"]
    
    cmdAction --> findAction["agent_reach/runtime/dispatch.py:find_action"]
    cmdRead --> routeUrl["agent_reach/runtime/cli.py:_cmd_read"]
    
    findAction --> runAction["agent_reach/runtime/dispatch.py:run_action"]
    routeUrl --> runAction
    
    runAction --> validate["agent_reach/runtime/dispatch.py:validate_action"]
    validate --> backends["Channel Action Backends\n(e.g. _jobs, _search, _read)"]
    
    backends --> envelope["agent_reach/runtime/result.py:envelope"]
    envelope --> emit["agent_reach/runtime/cli.py:_emit"]
    emit --> stdout["JSON Output to stdout"]
```

Sources: [agent_reach/cli.py:34-44](), [agent_reach/runtime/cli.py:78-161](), [agent_reach/runtime/dispatch.py:67-80]()

---

## System Layering

Agent Reach enforces strict modular layering to separate interface routing, runtime orchestration, channel definitions, external backend wrappers, and shared utilities.

| Layer | Path | Core Responsibilities |
|---|---|---|
| **CLI / Entry** | `agent_reach/cli.py`<br>`agent_reach/runtime/cli.py` | Console bootstrap, UTF-8 environment patching, command parsing, output formatting into single JSON envelopes. |
| **Runtime** | `agent_reach/runtime/` | Action dispatching, parameter validation, rate-limiting/cooldown tracking, shared browser lifecycle (`browser.py`), tool installation (`tools.py`), and public-web access (`public_web.py`). |
| **Channels** | `agent_reach/channels/` | Platform definitions (`Channel` ABC), action schema declarations (`Action`, `Param`), and platform-specific extraction/search adapters. |
| **Backends** | `agent_reach/backends/` | Low-level execution wrappers for external tools and headless integration (e.g., `cloak.py`, `opencli.py`). |
| **Utils** | `agent_reach/utils/` | Shared utility helpers, logging configuration, and subprocess bridges. |

Sources: [agent_reach/cli.py:1-47](), [agent_reach/runtime/cli.py:1-66](), [agent_reach/runtime/dispatch.py:1-32](), [agent_reach/channels/base.py:1-75]()

---

## The Local State Root (`~/.agent-reach/`)

All state, binaries, session cookies, and runtime data generated or required by Agent Reach reside strictly under the `~/.agent-reach/` directory.

**Diagram: State Root Directory Layout**

```mermaid
graph TD
    root["~/.agent-reach/"] --> config["config.yaml\n(User settings, keys, proxies)"]
    root --> state["state.json\n(Channel status, cooldowns, tool versions)"]
    root --> tools["tools/\n(Private binaries: node, ffmpeg, gh, bili-cli)"]
    root --> sessions["sessions/\n(Isolated cookie jars and browser profile states)"]
```

- `config.yaml`: Stores global configuration keys (such as `groq-key`, `openai-key`, `github-token`, and per-channel proxy settings). Managed via [agent_reach/runtime/cli.py]() configuration commands.
- `state.json`: Maintains runtime ledgers including active channel registration timestamps, backend failure health, rate-limit cooldown timers, check evidence fingerprints, and installed tool version pins.
- `tools/`: Houses private command binaries and node environments isolated from the host system path.
- `sessions/`: Stores isolated session cookies and persistent browser state for authenticated platform interactions.

Sources: [CHANGELOG.md:26-28](), [agent_reach/runtime/cli.py:64-65]()

---

## Channel Registry and URL Routing for `read`

Platform discovery and input routing rely on a centralized channel registry defined in [agent_reach/channels/__init__.py:24-39](). When an agent invokes `agent-reach read <url>`, the command invokes URL matching logic across registered channels.

**Diagram: URL Routing for `read` (Natural Language to Code Entities)**

```mermaid
graph TD
    readCmd["agent-reach read <url>"] --> parseRead["agent_reach/runtime/cli.py:_cmd_read"]
    parseRead --> getAll["agent_reach/channels/__init__.py:get_all_channels"]
    getAll --> loopChannels["Iterate ALL_CHANNELS"]
    
    loopChannels --> canHandle["channel.can_handle(url)"]
    canHandle -->|"False"| nextCh["Next Channel"]
    nextCh --> loopChannels
    
    canHandle -->|"True"| matchFound["Matched Channel ABC\n(agent_reach/channels/base.py:Channel)"]
    matchFound --> runRead["run_action(channel, 'read', {'target': url})"]
    
    runRead --> webFallback["WebChannel Fallback\n(agent_reach/channels/web.py)"]
```

### Registry Operations

- `get_channel(name)`: Retrieves a specific channel instance by its string identifier [agent_reach/channels/__init__.py:42-47]().
- `get_all_channels()`: Returns the complete ordered sequence of registered channels (`ALL_CHANNELS`), with general catch-alls like `WebChannel` positioned last [agent_reach/channels/__init__.py:38]().

Sources: [agent_reach/channels/__init__.py:24-53](), [agent_reach/runtime/cli.py:163-175](), [tests/test_channel_contracts.py:7-22]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [agent_reach/runtime/manage.py](agent_reach/runtime/manage.py)
- [docs/install.md](docs/install.md)
- [docs/update.md](docs/update.md)
- [tests/test_manage.py](tests/test_manage.py)

</details>



## Purpose and Scope

This page covers the technical procedure for installing and configuring Agent Reach (v1.6 and later). It details installation via `uv tool install` from the GitHub release archive, running the automated setup routine (`agent-reach setup`), adding and managing optional channels, verifying operational status with diagnostics (`doctor` and `check`), migrating from legacy v1.5 `pip`/`pipx` installations, and locating runtime configuration and state files.

Sources: [docs/install.md:1-61]()

---

## Installation via `uv` and GitHub Release Zip

Agent Reach is distributed as a pre-packaged release zip on GitHub and installed via `uv tool` for complete environment isolation without requiring root/admin privileges [docs/install.md:14-22](). Note that the package on PyPI named `agent-reach` is unrelated; installation must target the official GitHub repository releases [docs/install.md:5-5]().

### Prerequisites Check
Before installing, verify whether `uv` is available on the system PATH by running `uv --version` [docs/install.md:14-14](). If missing, install it via the official Astral scripts:
- **macOS / Linux**: `curl -LsSf https://astral.sh/uv/install.sh | sh` [docs/install.md:15-15]()
- **Windows**: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` [docs/install.md:16-16]()

### Installation Command
Execute the tool installation using the pinned GitHub release zip URL, which guarantees a stable static asset pointer for downstream automation [docs/install.md:21-23]():

```bash
uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip
```

If the `agent-reach` executable is not found in your shell PATH after installation, refresh the shell bindings by running `uv tool update-shell` and opening a new terminal session [docs/install.md:26-27]().

Sources: [docs/install.md:1-29]()

---

## Automated Setup and Environment Initialization

Once installed, the runtime environment must be initialized using the setup command [docs/install.md:23-23]():

```bash
agent-reach setup
```

The `setup` routine (implemented in `agent_reach/runtime/manage.py`) performs the following actions:
1. Enables default channels (`Web`, `GitHub`, `V2EX`) in the state store [agent_reach/runtime/manage.py:50-53]().
2. Installs required base tools and prerequisites [agent_reach/runtime/manage.py:109-113]().
3. Deploys the agent skill bundle (e.g., `SKILL.md`) so AI assistants can consume the JSON interface [docs/install.md:28-28]().

**Diagram: Setup Execution Flow**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["'Run agent-reach setup'"]
    end

    subgraph "Code Entity Space: CLI & Runtime"
        CLI["agent_reach/cli.py: main()"] --> Manage["agent_reach/runtime/manage.py: setup()"]
    end

    subgraph "Code Entity Space: State & Tools"
        Manage --> StateInit["agent_reach/runtime/state.py: save()\nWrites state.json"]
        Manage --> ToolEnsure["agent_reach/runtime/tools.py: ensure()\nInstalls prerequisites"]
        Manage --> SkillDeploy["agent_reach/runtime/manage.py\nDeploys SKILL.md"]
    end

    User --> CLI
```
Sources: [docs/install.md:21-29](), [agent_reach/runtime/manage.py:1-40]()

---

## Channel Lifecycle Management: Adding Optional Channels

Beyond default channels, optional or experimental channels can be added on-demand. When a channel is added, the runtime evaluates its dependency closure and installs required third-party tools (such as Node.js, `bili-cli`, `ffmpeg`, or browser binaries) in private or global tool scopes without administrative privileges [agent_reach/runtime/manage.py:109-113]().

- **Add a channel**: `agent-reach add <channel>` (e.g., `agent-reach add xiaohongshu`) [docs/install.md:57-57]()
- **Remove a channel**: `agent-reach remove <channel>` (clears session state and prunes unshared tools) [docs/install.md:57-57]()

Sources: [docs/install.md:56-59](), [agent_reach/runtime/manage.py:109-113]()

---

## Diagnostics, Verification, and Health Checks (`doctor` and `check`)

To inspect system health, channel configurations, and credential validity, Agent Reach provides diagnostic commands.

### `agent-reach doctor`
Performs an offline evaluation of all added channels and underlying tools, categorizing statuses into codes such as `not_added`, `needs_setup`, `needs_login`, `unverified`, `search_ready`, `ready`, `cooldown`, `broken`, and `regressed` [tests/test_manage.py:2-7]().

### `agent-reach check [channel] [--search]`
Executes live probes against active channels to verify upstream availability and freshness of check evidence, respecting rate limits and fingerprint signatures [agent_reach/runtime/manage.py:73-106]().

**Diagram: Diagnostic Evidence and Fingerprinting**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["'Run agent-reach doctor/check'"]
    end

    subgraph "Code Entity Space: Diagnostics"
        CheckCLI["agent_reach/runtime/manage.py: run_checks()"] --> Fingerprint["agent_reach/runtime/manage.py: fingerprint()"]
        Fingerprint --> Hash["Computes sha256 hash over build version, proxy, session revision"]
        CheckCLI --> Fresh["agent_reach/runtime/manage.py: fresh_actions()\nValidates evidence age & freshness"]
    end

    User --> CheckCLI
```
Sources: [tests/test_manage.py:2-7](), [agent_reach/runtime/manage.py:73-108]()

---

## Upgrading from v1.5 (`pip`/`pipx`)

Version 1.6 introduces a unified entrypoint and migrates from legacy `pip`/`pipx` installations to `uv tool` [docs/install.md:42-45](). Existing configuration and session state stored under `~/.agent-reach/` are preserved during migration [docs/install.md:44-45]().

### Upgrade Steps
1. Ensure `uv` is installed [docs/install.md:46-46]().
2. Force-install the v1.6 release archive using `uv tool` [docs/install.md:47-50]():
   ```bash
   uv tool install --force https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip
   ```
3. Update shell paths if necessary: `uv tool update-shell` [docs/install.md:51-51]().
4. Run `agent-reach setup` to migrate state schemas and refresh agent skill bindings [docs/install.md:52-52]().

Sources: [docs/install.md:42-54]()

---

## Configuration and State Storage Layout (`~/.agent-reach/`)

All persistent state, configuration files, credentials, and tool binaries are isolated within the user's home directory under the `.agent-reach` root:

| Path | Purpose |
|---|---|
| `~/.agent-reach/config.yaml` | User configuration (API keys, proxies, per-channel cookie overrides) stored with restricted permissions [agent_reach/config.py:1-50](). |
| `~/.agent-reach/state.json` | Runtime state store tracking added channels, check evidence, cooldown timers, tool versions, and removed defaults [agent_reach/runtime/state.py:1-60](). |
| `~/.agent-reach/sessions/` | Browser session profiles, cookies, and CDP state for browser-backed channels [docs/install.md:60-60](). |
| `~/.agent-reach/tools/` | Private tool installation directory (virtual environments and Node modules isolated per tool) [tests/test_manage.py:102-120](). |

Sources: [docs/install.md:60-60](), [agent_reach/runtime/state.py:1-30]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/cli.py](agent_reach/cli.py)
- [agent_reach/runtime/cli.py](agent_reach/runtime/cli.py)
- [tests/test_unified_entry.py](tests/test_unified_entry.py)

</details>



The `agent-reach` command-line interface provides a single unified entry point for AI agents and human operators. All agent-facing and management commands are routed through `agent_reach/cli.py` to `agent_reach/runtime/cli.py`, which enforces a strict single-JSON-object output contract, consistent exit codes, and automated update notices.

For details on configuration storage, see [Configure Command](#2.5). For guided setup workflows, refer to the channel lifecycle and diagnostic guides.

---

## Architecture and Command Surface

The CLI bootstrap occurs in `agent_reach/cli.py`, which configures console UTF-8 support on Windows [agent_reach/cli.py:8-23](), manages loguru verbosity flags [agent_reach/cli.py:26-32](), and delegates execution to `agent_reach/runtime/cli.py` [agent_reach/cli.py:34-43]().

```mermaid
flowchart TD
    cli["agent-reach\nagent_reach/cli.py"] --> runtime["Unified Entry\nagent_reach/runtime/cli.py"]
    runtime --> agents["Agent Commands\nchannels, <channel> <action>, read"]
    runtime --> mgmt["Management Commands\nsetup, add, remove, login, browser, doctor, configure"]
    agents --> json["Single JSON Envelope\n{schema_version, ok, channel, action, items, error, meta}"]
    mgmt --> json
```
Sources: [agent_reach/cli.py:5-47](), [agent_reach/runtime/cli.py:3-114]()

---

## Output Contract, Text Modes, and Exit Codes

To ensure AI assistants never parse unpredictable prose, `agent-reach` guarantees that every command emits exactly one JSON object to `stdout` [agent_reach/runtime/cli.py:7-13](). Diagnostic logs and interactive upstream prompts (such as QR codes or login windows) are directed to `stderr` [agent_reach/runtime/cli.py:9-10]().

- **Exit Codes**: `0` indicates success (`ok: true`), while `1` indicates failure (`ok: false`) [agent_reach/runtime/cli.py:7-8](). Even when errors occur (such as `BAD_INPUT` or `NEED_SETUP`), a valid JSON envelope containing error metadata is emitted.
- **Human Modes (`--text`)**: Commands like `setup`, `doctor`, and `check` support a `--text` flag for human operators, rendering formatted capability tables and status summaries instead of raw JSON [agent_reach/runtime/cli.py:54-62]().
- **Update Notices**: When a newer release is detected, emitted JSON objects automatically include a `meta.update` dictionary containing version details and release notes [agent_reach/runtime/cli.py:12-13]().

Sources: [agent_reach/runtime/cli.py:7-114](), [tests/test_unified_entry.py:153-190]()

---

## Command Summary and Child Pages

The `agent-reach` command surface is divided into agent-facing execution commands and administrative management commands. 

| Category | Subcommands | Description | Details Link |
|----------|-------------|-------------|--------------|
| **Agent Execution** | `channels`, `<channel> <action>`, `read <url>` | Structured data retrieval and URL parsing across backends | [Agent Commands: channels, read, and actions](#2.1) |
| **Channel Lifecycle** | `setup`, `add`, `remove`, `update`, `uninstall` | Installation management, dependency closure, and version sync | [Channel Lifecycle: setup, add, remove, update, uninstall](#2.2) |
| **Auth & Browser** | `login`, `logout`, `browser` | Shared headless browser daemon, profiles, and cookie sessions | [Login, Logout, and Browser Commands](#2.3) |
| **Diagnostics** | `doctor`, `check` | Offline tool status checking and live platform probing | [Diagnostics and Monitoring](#2.4) |
| **Configuration** | `configure` | Persistent storage of API keys, tokens, and proxy settings | [Configure Command](#2.5) |

Sources: [agent_reach/runtime/cli.py:40-66]()

---

# Page: Agent Commands: channels, read, and actions

# Agent Commands: channels, read, and actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/runtime/cli.py](agent_reach/runtime/cli.py)
- [agent_reach/runtime/public_web.py](agent_reach/runtime/public_web.py)
- [tests/test_unified_entry.py](tests/test_unified_entry.py)

</details>



## Overview and Scope
This page documents the primary command-line interface (CLI) commands exposed to AI agents in Agent Reach: `agent-reach channels`, `agent-reach <channel> <action> [args]`, and `agent-reach read <url>`. These commands serve as the unified data-retrieval entry points, mapping agent requests into structured JSON output envelopes handled by `agent_reach/runtime/cli.py` [agent_reach/runtime/cli.py:1-13]().

Sources: [agent_reach/runtime/cli.py:1-13]()

---

## Command Surface and Argument Parsing
The command line interface processes three primary command structures for data acquisition:
1. `agent-reach channels`: Lists all registered channels, supported actions, parameter schemas, and documentation [agent_reach/runtime/cli.py:46-47]().
2. `agent-reach <channel> <action> [args]`: Executes a specific platform action (e.g., `agent-reach bilibili search python`) [agent_reach/runtime/cli.py:48]().
3. `agent-reach read <url>`: Reads a URL by matching it against channel routing rules [agent_reach/runtime/cli.py:49]().

Argument parsing for actions is handled by `_parse_action_args()` in `agent_reach/runtime/cli.py`, which uses a custom `_Parser` subclass inheriting from `argparse.ArgumentParser` to raise `_ArgError` exceptions instead of printing usage messages and terminating the process [agent_reach/runtime/cli.py:89-144]().

- **Required Parameters**: Declared with `nargs="+"` for string types, allowing multi-word unquoted queries (e.g., `two words`) to be automatically joined into a single space-separated string [agent_reach/runtime/cli.py:131-133](), [agent_reach/runtime/cli.py:141-142]().
- **Optional Parameters**: Mapped to standard command-line flags prefixed with `--` (e.g., `--limit 5`) [agent_reach/runtime/cli.py:134-135]().
- **Execution Flags**: Every action automatically supports `--backend` (filtered against valid action backends plus `"public-web"` if supported) and `--timeout` (defaulting to action specifications or `DEFAULT_TIMEOUT`) [agent_reach/runtime/cli.py:136-138]().

**Diagram: Action Argument Parsing Flow**

```mermaid
flowchart TD
    A["AgentInvocation: agent-reach <channel> <action> [args]"] --> B["_cmd_action(channel, args) in agent_reach/runtime/cli.py"]
    B --> C["find_action(channel, action_name)"]
    C --> D["_parse_action_args(action, args[1:])"]
    D --> E["_Parser parses flags & params"]
    E --> F{"Required string params?"}
    F -- "Yes" --> G["Join word list into single string"]
    F -- "No" --> H["Extract --backend & --timeout"]
    G --> I["Return parameter dictionary (ns)"]
    H --> I
    I --> J["run_action(channel, action_name, ns, timeout, only_backend)"]
```

Sources: [agent_reach/runtime/cli.py:117-161](), [tests/test_unified_entry.py:160-167]()

---

## URL-to-Channel Matching (`can_handle`) and `read`
The `agent-reach read <url>` command resolves arbitrary HTTP/HTTPS links to the appropriate channel handler [agent_reach/runtime/cli.py:163-173]().

The command executes `_cmd_read(args)`, which validates the target URL and iterates through registered channels via `unified_channels()`, invoking `channel.can_handle(url)` on each [agent_reach/runtime/cli.py:163-181](). The first channel returning `True` handles the read operation [agent_reach/runtime/cli.py:175-180](). If no specialized channel claims the URL, `WebChannel` acts as the universal fallback [tests/test_unified_entry.py:180-182]().

**Diagram: URL Routing via `can_handle`**

```mermaid
flowchart TD
    A["AgentRead: agent-reach read <url>"] --> B["_cmd_read(args) in agent_reach/runtime/cli.py"]
    B --> C["Normalize and validate URL"]
    C --> D["Iterate unified_channels()"]
    D --> E{"channel.can_handle(url)?"}
    E -- "Yes" --> F["Execute channel read action"]
    E -- "No" --> G["Try next channel in registry"]
    G --> H{"Fallback reached?"}
    H -- "Yes" --> I["WebChannel (Jina Reader / public-web)"]
    F --> J["Emit JSON envelope"]
    I --> J
```

Sources: [agent_reach/runtime/cli.py:163-181](), [tests/test_unified_entry.py:177-182]()

---

## Action Dispatch, Backends, and Public Web
Once an action or read request is parsed, execution is handed over to `run_action()` in `agent_reach/runtime/dispatch.py`. 

- **Backend Fallback**: Actions define an ordered tuple of backends (e.g., `(("first", "_first"), ("second", "_second"))`) [tests/test_unified_entry.py:27-35](). If a backend raises a retryable error (such as `TIMEOUT` or `RATE_LIMITED`), `run_action` automatically falls back to subsequent backends [tests/test_unified_entry.py:66-72](). Final errors like `NOT_FOUND` halt fallback immediately [tests/test_unified_entry.py:74-80]().
- **The `--backend` Override**: Users or agents can force a specific backend using `--backend <name>`, or opt for public web access via `--backend public-web` [agent_reach/runtime/cli.py:136-137]().
- **Public Web Integration**: Handled via `agent_reach/runtime/public_web.py`, actions with `public_web` scopes attempt anonymous public web routes (such as search queries restricted via `site:` operators) before falling back to authenticated site-specific tools [agent_reach/runtime/public_web.py:48-67]().

**Diagram: Natural Language Space to Code Entity Space (`read` & Action Dispatch)**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        NL1["Agent asks to read URL"]
        NL2["Agent invokes channel action"]
    end
    subgraph "CodeEntitySpace"
        CLI["agent_reach/runtime/cli.py: _cmd_read() / _cmd_action()"]
        DSP["agent_reach/runtime/dispatch.py: run_action()"]
        PUB["agent_reach/runtime/public_web.py: attempt()"]
        CH["agent_reach/channels/base.py: Channel.can_handle() / Action"]
    end
    NL1 --> CLI
    NL2 --> CLI
    CLI --> CH
    CH --> DSP
    DSP --> PUB
```

Sources: [agent_reach/runtime/cli.py:128-161](), [agent_reach/runtime/dispatch.py:1](), [agent_reach/runtime/public_web.py:48-89](), [tests/test_unified_entry.py:22-72]()

---

## Summary of Command Options

| Command / Flag | Target / Choice | Description |
|---|---|---|
| `agent-reach channels` | None | Emits JSON envelope listing all channels, actions, and parameter signatures. |
| `agent-reach <channel> <action>` | Channel & Action names | Executes the specified action with positional/optional arguments. |
| `agent-reach read <url>` | `<url>` | Resolves URL via `can_handle()` and executes the read operation. |
| `--backend <name>` | Registered backend or `public-web` | Overrides automatic backend selection with a specific implementation. |
| `--timeout <seconds>` | Float | Sets execution timeout for backends (default: channel/action limit). |

Sources: [agent_reach/runtime/cli.py:44-66](), [agent_reach/runtime/cli.py:128-144]()

---

# Page: Channel Lifecycle: setup, add, remove, update, uninstall

# Channel Lifecycle: setup, add, remove, update, uninstall

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [agent_reach/runtime/legacy.py](agent_reach/runtime/legacy.py)
- [agent_reach/runtime/manage.py](agent_reach/runtime/manage.py)
- [docs/install.md](docs/install.md)
- [docs/update.md](docs/update.md)
- [tests/test_browser_slots.py](tests/test_browser_slots.py)
- [tests/test_manage.py](tests/test_manage.py)

</details>



This page documents the channel lifecycle and management commands implemented in `agent_reach/runtime/manage.py` [agent_reach/runtime/manage.py:1-5]() and associated modules. These commands govern channel registration, default channel bootstrap, tool and prerequisite closure, synchronization, legacy migration, and clean uninstallation.

---

## Overview

The runtime management subsystem (`agent_reach/runtime/manage.py`) provides the programmatic and CLI interface for modifying the Agent Reach environment state (`~/.agent-reach/state.json`) and installing necessary external binaries [agent_reach/runtime/manage.py:1-5](). 

The core lifecycle actions comprise:
- **`setup()`**: Initializes default channels, installs base tools, writes agent skills, and produces an installation report (`installation_report.markdown`) [docs/install.md:28]().
- **`add()` / `remove()`**: Dynamically adds or removes optional/default channels, calculating tool closures and installing missing prerequisites (`PREREQS`) [agent_reach/runtime/manage.py:29-32]().
- **`update()`**: Synchronizes program binaries, skill files, and channel tool versions via `uv`.
- **`migrate()`**: Detects and transitions legacy v1.5 installations (`agent_reach/runtime/legacy.py`) [agent_reach/runtime/legacy.py:1-7]().
- **`uninstall()`**: Cleans up state and files, supporting `--dry-run`.

**Management Command Architecture & Code Mapping**

```mermaid
flowchart TD
    CLI["agent_reach/runtime/cli.py\nCLI Entrypoint"] --> Dispatch["agent_reach/runtime/manage.py\nDispatch Action"]
    Dispatch --> Setup["setup()\nDefault Channels + Report"]
    Dispatch --> Add["add(channel)\nPrereqs + Tool Closure"]
    Dispatch --> Remove["remove(channel)\nState Update + Cleanup"]
    Dispatch --> Update["update()\nuv Sync + Tool Upgrades"]
    Dispatch --> Uninstall["uninstall(dry_run)\nRemoval & Safety Checks"]
    
    Add --> Tools["agent_reach/runtime/tools.py\nensure() / prune"]
    Remove --> Tools
    Update --> UV["uv tool update"]
    Uninstall --> Legacy["agent_reach/runtime/legacy.py\nfind() / remove()"]
```

Sources: [agent_reach/runtime/manage.py:1-5](), [agent_reach/runtime/legacy.py:1-7]()

---

## Setup and Default Channels

The `setup()` function initializes a fresh Agent Reach environment. It activates all channels defined with `level == "default"` (such as Web and GitHub channels) and clears any explicit removal flags from `removed_defaults` in `state.json` [docs/install.md:28]().

### Installation Report Generation

Upon completion, `setup()` generates an installation report containing a markdown-formatted summary (`installation_report.markdown`) [docs/install.md:32](). AI agents consuming Agent Reach are instructed to display this report directly to the user without modification [docs/install.md:30-33]().

**Setup Data Flow**

```mermaid
sequenceDiagram
    participant CLI as "agent_reach/runtime/cli.py"
    participant Mgr as "agent_reach/runtime/manage.py"
    participant State as "agent_reach/runtime/state.py"
    participant Tools as "agent_reach/runtime/tools.py"

    CLI->>Mgr: setup()
    Mgr->>State: load() / mutate()
    Note over Mgr,State: Enable default channels<br/>Clear removed_defaults
    Mgr->>Tools: ensure() base dependencies
    Mgr->>Mgr: generate installation_report.markdown
    Mgr-->>CLI: Return result dict with report
```

Sources: [agent_reach/runtime/manage.py:1-5](), [docs/install.md:28-33]()

---

## Add and Remove Operations

Adding a channel via `add(channel_name)` activates the channel and provisions all required tools and prerequisites. Removing a channel via `remove(channel_name)` deactivates it and updates `state.json` [docs/install.md:57]().

### Tool Closure and Prerequisite Installation

When a channel is added, `channel_tools(ch)` determines the exact closure of external binaries required [agent_reach/runtime/manage.py:109-112]():
1. Browser binaries and `opencli` if `_uses_browser(ch)` is true [agent_reach/runtime/manage.py:111]().
2. Channel-specific prerequisites listed in `ch.prereqs` (validated against `PREREQS = ("node", "uv", "ffmpeg", "chrome")`) [agent_reach/runtime/manage.py:29-32]().
3. Channel tools listed in `ch.tools` [agent_reach/runtime/manage.py:111]().

**`add()` Execution Pipeline**

```mermaid
flowchart LR
    Start["agent-reach add <channel>"] --> Find["_channel(name)\nLookup in unified_channels()"]
    Find --> Tools["channel_tools(ch)\nCompute Prereqs & Tools Closure"]
    Tools --> Ensure["tools.ensure(tool)\nInstall missing binaries"]
    Ensure --> State["state.mutate()\nAdd to channels list / clear removed_defaults"]
    State --> Report["Return success envelope"]
```

Sources: [agent_reach/runtime/manage.py:40-46](), [agent_reach/runtime/manage.py:109-112](), [agent_reach/runtime/legacy.py:1-7]()

For default channels, removal does not delete the code but adds the channel name to `removed_defaults` in `state.json` so that subsequent `setup()` or check routines ignore it [agent_reach/runtime/manage.py:48-53]().

Sources: [agent_reach/runtime/manage.py:29-53](), [tests/test_manage.py:100-165]()

---

## Sync and Update via `uv`

The `update()` management command synchronizes the Agent Reach package and all associated channel tools to their latest versions [docs/install.md:34-41]().

- **Package Upgrade**: Invokes `uv tool update agent-reach` or equivalent package management primitives.
- **Tool Refresh**: Iterates over installed tools tracked in `state.json` and invokes `tools.ensure(tool, upgrade=True)` [tests/test_manage.py:161-163]().
- **Skill Refresh**: Re-copies `SKILL.md` into recognized AI agent directories (e.g., OpenClaw, Claude) [docs/install.md:28]().

If an update fails, `error.hint` provides the exact recovery command for the user or agent [docs/install.md:40]().

Sources: [docs/install.md:34-41](), [tests/test_manage.py:156-165]()

---

## Migration from v1.5 and Uninstall

Upgrading from legacy v1.5 installations (which used `pipx` or `~/.agent-reach-venv`) is handled by `agent_reach/runtime/legacy.py` [agent_reach/runtime/legacy.py:1-7]().

### Legacy Detection and Cleanup
`legacy.find()` scans common `pipx` venv locations and `~/.agent-reach-venv` [agent_reach/runtime/legacy.py:36-47](). During migration or setup, `legacy.remove()` ensures that only the legacy Agent Reach package and shims are uninstalled, strictly preserving user data and independent third-party CLI tools (like `twitter-cli` or `bili`) [agent_reach/runtime/legacy.py:79-118]().

### Uninstall with `--dry-run`
The `uninstall` command removes configuration and state files. When invoked with `--dry-run`, it performs safety checks and prints intended file deletions and package removals without making actual filesystem changes.

Sources: [agent_reach/runtime/legacy.py:1-124](), [docs/install.md:42-54]()

---

## Fingerprinting and State Integrity

To prevent stale validation evidence when binaries or dependencies change, `manage.py` computes a cryptographic `fingerprint(channel)` [agent_reach/runtime/manage.py:73-89](). 

The fingerprint incorporates:
- Package version (`__version__`) [agent_reach/runtime/manage.py:85]()
- Codebase signature hash (`code_signature()`) [agent_reach/runtime/manage.py:62-70]()
- Channel name and browser profile mapping [agent_reach/runtime/manage.py:85]()
- Proxy configuration and session revision [agent_reach/runtime/manage.py:86]()
- Version strings of all tools in the channel's closure [agent_reach/runtime/manage.py:87]()

If any of these components change, check evidence is invalidated, forcing a re-probe during subsequent `agent-reach check` executions [agent_reach/runtime/manage.py:91-106]().

Sources: [agent_reach/runtime/manage.py:61-106](), [tests/test_manage.py:1-20]()

---

# Page: Login, Logout, and Browser Commands

# Login, Logout, and Browser Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/runtime/browser.py](agent_reach/runtime/browser.py)
- [agent_reach/runtime/onboarding.py](agent_reach/runtime/onboarding.py)
- [agent_reach/runtime/session_reuse.py](agent_reach/runtime/session_reuse.py)
- [agent_reach/runtime/sessions.py](agent_reach/runtime/sessions.py)
- [agent_reach/skill/references/sessions.md](agent_reach/skill/references/sessions.md)
- [tests/test_session_onboarding.py](tests/test_session_onboarding.py)

</details>



## Purpose and Scope
This document details the technical implementation of channel authentication (`agent-reach login/logout <channel>`), dedicated browser orchestration (`agent-reach browser setup|status|stop|profiles|use`), native session isolation under `sessions/`, legacy state importation (`--import-existing`), `sync_login` execution, and secure cookie clearing upon channel removal.

---

## 1. Browser Subsystem and Management Commands
Agent Reach maintains a dedicated, isolated browser profile (`~/.agent-reach/browser/profile`) separate from the user's daily browser [agent_reach/runtime/browser.py:1-7](). CloakBrowser is preferred, falling back to local Chrome upon download or installation failures [agent_reach/runtime/browser.py:1-7]().

The browser management CLI exposes five primary operations:
* `agent-reach browser setup`: Prepares the browser core, initializes dependencies, and loads the OpenCLI extension [agent_reach/skill/references/sessions.md:5-13]().
* `agent-reach browser status`: Reports running state, CDP connectivity, and PID counts [agent_reach/runtime/browser.py:56-87]().
* `agent-reach browser stop`: Shuts down the managed browser instance and releases active file locks [agent_reach/runtime/browser.py:84-86]().
* `agent-reach browser profiles`: Enumerates available local browser contexts/profiles for session reuse [agent_reach/runtime/session_reuse.py:38-40]().
* `agent-reach browser use <ID>`: Selects a specific local browser profile source to bind session reuse [agent_reach/runtime/session_reuse.py:43-51]().

### Idle Shutdown and Concurrency Constraints
The browser watcher automatically terminates the browser instance after 600 seconds of inactivity (`IDLE_LIMIT`), restarting it automatically on the next invocation [agent_reach/runtime/browser.py:41-42](). Concurrency is bounded to a maximum of 2 parallel operations per platform and 4 globally [agent_reach/skill/references/sessions.md:12]().

Sources:
- `agent_reach/runtime/browser.py:1-218`
- `agent_reach/runtime/session_reuse.py:38-51`
- `agent_reach/skill/references/sessions.md:5-13`

---

## 2. Channel Login, Logout, and Session Synchronization
Authentication workflows differ between browser-driven platforms and native CLI tools. 

### Login and Logout Flows
* `agent-reach login <channel>`: Opens a visible browser window to the target site's login page, allowing the user to authenticate manually [agent_reach/skill/references/sessions.md:27](). No credentials or cookies are intercepted or stored outside the isolated profile.
* `agent-reach logout <channel>`: Clears site-specific cookies and session records in the dedicated browser or native storage without purging other domains [agent_reach/skill/references/sessions.md:37-40]().
* **Cookie Clearing on Removal**: When a channel is removed via `agent-reach remove <channel>`, `agent_reach/runtime/sessions.py:clear_session()` safely purges the corresponding session directory and associated cookie jars [agent_reach/runtime/sessions.py:45-53]().

### Automatic Site Session Reuse & `sync_login`
When interacting with sites requiring authentication, Agent Reach attempts to safely bootstrap cookies from connected local browser instances via OpenCLI without cloning entire profile directories [agent_reach/runtime/session_reuse.py:54-126](). 

Some native tool channels (such as Xueqiu) require a post-login synchronization step (`sync_login`) to convert raw browser states into tool-consumable native configuration files [agent_reach/skill/references/sessions.md:28]().

Sources:
- `agent_reach/runtime/session_reuse.py:54-126`
- `agent_reach/runtime/sessions.py:45-53`
- `agent_reach/skill/references/sessions.md:24-42`

---

## 3. Session Directories and Legacy State (`--import-existing`)
Native CLI tools (such as `gh`, `yt-dlp`, etc.) store their login credentials in standard home directory structures. Agent Reach isolates these by pointing environment variables (`HOME` and `USERPROFILE`) to private session directories under `sessions/` [agent_reach/runtime/sessions.py:17-36]().

### Key Functions in Session Management
* `agent_reach/runtime/sessions.py:sessions_root()`: Returns the root path `~/.agent-reach/sessions/`.
* `agent_reach/runtime/sessions.py:session_dir(tool)`: Ensures and returns the private home directory for a given tool [agent_reach/runtime/sessions.py:21-30]().
* `agent_reach/runtime/sessions.py:session_env(tool)`: Constructs environment overrides (`HOME`, `USERPROFILE`) forcing CLI tools to write strictly inside the isolated store [agent_reach/runtime/sessions.py:33-36]().
* `--import-existing`: Explicitly opts into migrating legacy credentials from the unmanaged host environment into the isolated store via `agent_reach/runtime/sessions.py:import_legacy_state()` [agent_reach/runtime/sessions.py:56-65]().

Sources:
- `agent_reach/runtime/sessions.py:1-66`

---

## 4. Technical Data Flow and Architecture

### Diagram: Session Reuse and Browser Initialization Architecture
The following diagram bridges the natural language command space to the underlying code entities in `browser.py`, `session_reuse.py`, and `sessions.py`.

```mermaid
title "Session Reuse and Browser Architecture"
graph TD
    UserCmd["User Command: agent-reach login/browser use"] --> CLI["agent_reach/runtime/cli.py"]
    CLI --> BrowserSub["agent_reach/runtime/browser.py:ensure_running"]
    BrowserSub --> CDP["agent_reach/runtime/cdp.py"]
    
    SessionSelect["agent-reach browser use <id>"] --> ReuseMod["agent_reach/runtime/session_reuse.py:use"]
    ReuseMod --> StateMutate["agent_reach/runtime/state.py:mutate"]

    SiteLogin["agent-reach login <channel>"] --> OpenCLIExport["agent_reach/backends/opencli.py:export_site_cookies"]
    OpenCLIExport --> SessionPrep["agent_reach/runtime/session_reuse.py:prepare"]
    SessionPrep --> CDPCookies["Storage.setCookies via cdp.call"]

    NativeTool["Native Tool Execution"] --> SessionEnv["agent_reach/runtime/sessions.py:session_env"]
    SessionEnv --> IsolatedHome["~/.agent-reach/sessions/<tool>/"]
```

Sources:
- `agent_reach/runtime/browser.py:1-218`
- `agent_reach/runtime/session_reuse.py:38-126`
- `agent_reach/runtime/sessions.py:17-66`

### Diagram: Cookie Lifecycle and Cleanup Flow
This diagram details how cookies are isolated, imported, synchronized, and purged upon channel removal.

```mermaid
title "Cookie Lifecycle and Removal Flow"
graph TD
    StartLogin["agent-reach login <channel>"] --> DedicatedWindow["Launch Headful Browser"]
    DedicatedWindow --> SaveSession["agent_reach/runtime/browser.py:save_session"]
    
    CheckReuse["Action Request Requiring Auth"] --> ReusePrepare["agent_reach/runtime/session_reuse.py:prepare"]
    ReusePrepare --> ExtractCookies["_source_cookies()"]
    ExtractCookies --> ApplyCDP["cdp.call Storage.setCookies"]
    
    ChannelRemove["agent-reach remove <channel>"] --> ClearSessionFn["agent_reach/runtime/sessions.py:clear_session"]
    ClearSessionFn --> RemoveFiles["shutil.rmtree(~/.agent-reach/sessions/<tool>)"]
```

Sources:
- `agent_reach/runtime/browser.py:1-218`
- `agent_reach/runtime/session_reuse.py:54-126`
- `agent_reach/runtime/sessions.py:45-53`

---

# Page: Diagnostics and Monitoring

# Diagnostics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/runtime/dispatch.py](agent_reach/runtime/dispatch.py)
- [agent_reach/runtime/manage.py](agent_reach/runtime/manage.py)
- [docs/README_en.md](docs/README_en.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [tests/test_manage.py](tests/test_manage.py)
- [tests/test_public_first.py](tests/test_public_first.py)

</details>



This section details the diagnostic and monitoring subsystem of Agent Reach, implemented primarily in `agent_reach/runtime/manage.py` and documented in `docs/troubleshooting.md`. It covers offline channel and tool status evaluation via `agent-reach doctor`, active channel probing and evidence freshness management via `agent-reach check [channel] [--search]`, and the comprehensive troubleshooting guide for operational error recovery.

---

## Overview of Diagnostics and Monitoring

Agent Reach splits verification into two distinct modes to balance speed and reliability:
1. **Offline Status (`agent-reach doctor`)**: Inspects local state, installed binaries, version pins, configuration files, and cached check evidence without triggering network requests or launching browser instances.
2. **Live Probes (`agent-reach check`)**: Executes live test actions against registered channels, validates responses, and records cryptographically fingerprinted evidence in `~/.agent-reach/state.json`.

```mermaid
flowchart TD
    CLI[""agent-reach CLI Entry Point\nagent_reach/runtime/cli.py""] -->|"doctor"| Doc[""Offline Doctor Engine\nmanage.py:run_checks()""]
    CLI -->|"check [channel]"| Chk[""Live Probe Engine\nmanage.py:run_checks()""]
    Doc --> StateRead[""State Store\nagent_reach/runtime/state.py""]
    Chk --> Dispatch[""Action Dispatcher\nagent_reach/runtime/dispatch.py""]
    Dispatch --> Backends[""Channel Backends\nagent_reach/channels/""]
    Chk --> Fingerprint[""Fingerprint & Freshness\nmanage.py:fingerprint()""]
    Fingerprint --> StateSave[""Persist Evidence\nstate.json""]
```
Sources: [agent_reach/runtime/manage.py:73-172](), [agent_reach/runtime/dispatch.py:1-25]()

---

## Offline Channel Status: `agent-reach doctor`

The `doctor` command inspects the local installation state, verifying prerequisites, tool versions, login indicators, and check evidence age. Every channel is categorized into one of several distinct operational statuses:

### Status Vocabulary
* `not_added`: Optional channels that are not currently enabled in local state (`state.json`) [docs/troubleshooting.md:28]().
* `needs_setup`: Required tools, binary prerequisites (such as `node`, `uv`, `ffmpeg`, `chrome`), or mandatory configuration keys are missing [docs/troubleshooting.md:29]().
* `needs_login`: The channel is set up, but the last live check failed specifically due to an authentication or login barrier [docs/troubleshooting.md:30]().
* `unverified`: The channel is fully set up, but no live check has been successfully executed within the last 24 hours (`24 * 3600` seconds) [docs/troubleshooting.md:31]().
* `search_ready`: Search or discovery actions returned non-empty results within the last 24 hours, though deep read actions may still require separate verification [docs/troubleshooting.md:32]().
* `ready`: The channel passed all recorded live checks within the last 24 hours [docs/troubleshooting.md:33]().
* `cooldown`: A platform-level rate limit (`RATE_LIMITED`) is active, suppressing requests until `retry_after_seconds` elapses [docs/troubleshooting.md:34]().
* `broken`: The latest live check failed due to an unexpected upstream error or tool crash [docs/troubleshooting.md:35]().
* `regressed`: A special modifier (`regressed: true`) indicating that an action passed in a previous check cycle but failed in the most recent evaluation [docs/troubleshooting.md:37]().

Sources: [agent_reach/runtime/manage.py:48-114](), [docs/troubleshooting.md:24-38]()

---

## Live Probes and Evidence Freshness: `agent-reach check [channel] [--search]`

The `agent-reach check` command executes live probes against channels, using stored test parameters (`live_test` definitions on actions) to verify end-to-end functionality [agent_reach/runtime/manage.py:141-172]().

### Evidence Freshness and Fingerprints

To avoid redundant network calls while ensuring reliability, Agent Reach computes a cryptographic `fingerprint` for each channel [agent_reach/runtime/manage.py:73-89](). 

```mermaid
flowchart TD
    FPStart[""fingerprint(channel: str)\nmanage.py:73""] --> LoadState[""Load state.json\nstate.load()""]
    FPStart --> LoadCfg[""Load Config\nconfig.py""]
    LoadState --> HashInput[""Collect Build Version (__version__)\nCode Signature (code_signature())\nChannel Name & Profile\nProxy Config & Session Revision\nTool Versions (relevant dependencies)""]
    LoadCfg --> HashInput
    HashInput --> Digest[""SHA-256 Digest\nTruncated to 16 hex chars""]
    Digest --> FreshEval[""fresh_actions(channel, check)\nmanage.py:91""]
    FreshEval --> AgeCheck[""Check age < 24 hours\nVerify fingerprint match\nCheck verified status""]
```
Sources: [agent_reach/runtime/manage.py:61-108]()

As implemented in `agent_reach/runtime/manage.py`, `fresh_actions()` ensures that cached test evidence is invalidated whenever the Agent Reach binary is updated, source code changes, backend dependencies shift, browser profiles alter, or proxies are reconfigured [agent_reach/runtime/manage.py:91-102]().

Sources: [agent_reach/runtime/manage.py:61-108](), [tests/test_manage.py:1-169]()

---

## Troubleshooting Guide

When an error occurs during execution, Agent Reach returns a structured JSON envelope containing `ok: false` along with an error code, message, and recovery hint [docs/troubleshooting.md:10-12]().

### Error Code Vocabulary and Resolutions

| Error Code | Meaning | Recovery Action |
|---|---|---|
| `NEED_SETUP` | A required tool, API key, or browser binding is missing. | Run `agent-reach doctor --text` and follow channel-specific instructions; use `agent-reach add <channel>` [docs/troubleshooting.md:16](). |
| `NEED_LOGIN` | Platform login is missing, expired, or blocked. | The user runs `agent-reach login <channel>` to authenticate interactively [docs/troubleshooting.md:17](). |
| `UPSTREAM_BROKEN` | Upstream CLI tool or target website structure changed. | Inspect upstream error, verify pinned dependency versions, run `agent-reach update`, then `agent-reach check <channel>` [docs/troubleshooting.md:18](). |
| `TIMEOUT` | No backend responded within the allocated time limit. | Retry later, increase `--timeout`, or configure a proxy for restricted networks [docs/troubleshooting.md:19](). |
| `RATE_LIMITED` | Platform anti-bot or rate-limiting is throttling requests. | Wait for `retry_after_seconds` to elapse; do not switch accounts or loop requests [docs/troubleshooting.md:20](). |
| `NOT_FOUND` | Requested target resource does not exist. | Verify target link, ID, or username parameters [docs/troubleshooting.md:21](). |
| `BAD_INPUT` | Malformed arguments or unknown channel/action specified. | Run `agent-reach channels` to inspect valid syntax and action parameters [docs/troubleshooting.md:22](). |

Sources: [docs/troubleshooting.md:10-23]()

---

## Proxy Configuration and Network Resilience

Some target platforms enforce strict regional blocks or network restrictions. Proxies can be configured globally and are respected by all underlying backends and diagnostics checks [docs/troubleshooting.md:70-80]().

```bash
agent-reach configure proxy
agent-reach configure proxy --stdin
```

The configuration is persisted securely in `~/.agent-reach/config.yaml` with restricted file permissions (`0o600`), ensuring credentials stored within proxy URLs remain protected.

Sources: [docs/troubleshooting.md:70-81]()

---

# Page: Configure Command

# Configure Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/config.py](agent_reach/config.py)
- [agent_reach/runtime/manage.py](agent_reach/runtime/manage.py)
- [agent_reach/utils/paths.py](agent_reach/utils/paths.py)
- [agent_reach/utils/text.py](agent_reach/utils/text.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_manage.py](tests/test_manage.py)

</details>



The `configure` command manages persistent credentials and settings required by channels and runtime subsystems. It provides a secure interface to read, write, and validate configuration options—such as API keys (`groq-key`, `openai-key`, `github-token`), network proxies (`proxy`), and per-channel cookies—persisting them into `~/.agent-reach/config.yaml` with strict user-only file permissions.

For related details on configuration architecture, see [Channels](#4). For environment variable fallbacks and security boundaries, see [State Store and Tool Installation](#3.3).

---

## Command Syntax and Supported Keys

The `configure` command accepts a target configuration key and either an explicit value argument or the `--stdin` flag to read sensitive payloads securely from standard input.

```bash
agent-reach configure <key> [value]
agent-reach configure <key> --stdin
```

### Supported Configuration Keys

| CLI Key | Internal Config Key | Description |
|---|---|---|
| `proxy` | `proxy` | Global proxy URL used by channels (e.g., Reddit, Bilibili) to bypass network restrictions [agent_reach/config.py:155-164]() |
| `github-token` | `github_token` | Personal access token for `GitHubChannel` to elevate API rate limits [agent_reach/config.py:155-164]() |
| `groq-key` | `groq_api_key` | Groq API key used by the Whisper transcription pipeline [agent_reach/config.py:155-164]() |
| `openai-key` | `openai_api_key` | OpenAI API key for alternative LLM or transcription endpoints [agent_reach/config.py:155-164]() |
| `twitter-cookies` | `twitter_auth_token`, `twitter_ct0` | Session tokens for `TwitterChannel` [agent_reach/config.py:155-164]() |
| `youtube-cookies` | `youtube_cookies_from` | Browser source profile for `yt-dlp` cookie extraction [agent_reach/config.py:155-164]() |
| `xhs-cookies` | `xhs_cookies` | Session cookies for `XiaohongshuChannel` [agent_reach/config.py:155-164]() |

Sources: [agent_reach/config.py:100-112]()

---

## Validation and `--stdin` Option

When configuring sensitive secrets (such as API keys or cookies), passing values via command-line arguments can expose them in shell history files and process argument lists (`ps`). To mitigate this risk, Agent Reach supports the `--stdin` flag.

- **Validation:** The `Config` class verifies that the top-level YAML payload decodes into a valid dictionary structure before committing changes [agent_reach/config.py:140-143]().
- **Stdin Ingestion:** When `--stdin` is specified, the CLI reads up to the maximum configuration byte limit from `sys.stdin`, stripping trailing whitespace before invoking `Config.set()` [agent_reach/config.py:25]().

```mermaid
title "Configure Input and Validation Flow"

flowchart TD
    A["CLICommandInput[\"agent-reach configure <key> --stdin\"]" --> B{StdinFlagProvided?}
    B -- "Yes" --> C["ReadSystemStdin[\"sys.stdin.read()\"]"]
    B -- "No" --> D["ParsePositionalArg[\"value\"]"]
    C & D --> E["ConfigSetMethod[\"Config.set(key, value)\"]"]
    E --> F["YAMLValidation[\"yaml.safe_load(payload)\"]"]
    F --> G["AtomicWriteFunction[\"_atomic_write_yaml()\"]"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [agent_reach/config.py:25](), [agent_reach/config.py:140-143](), [agent_reach/config.py:166-181]()

---

## Persistence and Restricted Permissions

All configuration data is persisted in `~/.agent-reach/config.yaml`. To protect sensitive credentials from unauthorized local access, the `Config` management system enforces strict permission boundaries during file creation and modification:

1. **Private Directory Creation:** The parent directory (`~/.agent-reach/`) is created with `0o700` permissions via `make_private_dir()`, ensuring only the owner can traverse or read directory contents [agent_reach/utils/paths.py:69-87]().
2. **Atomic Writing & Mode Enforcement:** Files are written using `_atomic_write_yaml()`, which writes to a temporary file in the same directory, applies `0o600` permissions (owner read/write only) via `os.fchmod()` or `os.chmod()`, and performs an atomic `os.replace()` [agent_reach/config.py:47-81]().
3. **Symlink Protection:** The configuration loader and writer reject symbolic links at any component of the path to prevent symlink redirection attacks, raising a `ConfigSecurityError` if a symlink is encountered [agent_reach/config.py:40-45](), [agent_reach/utils/paths.py:53-66]().

```mermaid
title "Code Entity Space: Persistence and Security Architecture"

graph TD
    subgraph ConfigModule["agent_reach/config.py"]
        ConfigInit["Config.__init__()"] --> ConfigLoad["Config.load()"]
        ConfigSet["Config.set(key, value)"] --> AtomicWrite["_atomic_write_yaml(target, data)"]
        AtomicWrite --> RejectSym["_reject_symlink(target)"]
    end

    subgraph PathsModule["agent_reach/utils/paths.py"]
        RejectSym --> EnsureNoSym["ensure_no_symlink_path()"]
        AtomicWrite --> MakePrivDir["make_private_dir(target.parent)"]
        MakePrivDir --> FChmod["os.fchmod(fd, 0o600)"]
    end

    subgraph FileSystem["Filesystem Storage"]
        FChmod --> YamlFile["~/.agent-reach/config.yaml (Mode 0o600)"]
    end

    style ConfigInit fill:#fff,stroke:#333,stroke-width:2px
    style ConfigSet fill:#fff,stroke:#333,stroke-width:2px
    style AtomicWrite fill:#fff,stroke:#333,stroke-width:2px
    style YamlFile fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [agent_reach/config.py:40-97](), [agent_reach/utils/paths.py:53-87]()

---

## Environment Variable Fallback

When code queries a setting via `Config.get(key)`, the configuration manager checks sources in a specific order of precedence:

1. **Config File (`config.yaml`):** Explicitly stored keys take highest precedence [agent_reach/config.py:157-160]().
2. **Environment Variables:** If the key is absent from `config.yaml`, `Config.get()` checks `os.environ` using the uppercase representation of the key name [agent_reach/config.py:161-164]().

| Internal Key | Environment Variable Equivalent |
|---|---|
| `proxy` | `PROXY` |
| `github_token` | `GITHUB_TOKEN` |
| `groq_api_key` | `GROQ_API_KEY` |
| `openai_api_key` | `OPENAI_API_KEY` |
| `twitter_auth_token` | `TWITTER_AUTH_TOKEN` |

Sources: [agent_reach/config.py:155-164]()

---

# Page: Runtime Internals

# Runtime Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/backends/boss_native.py](agent_reach/backends/boss_native.py)
- [agent_reach/runtime/dispatch.py](agent_reach/runtime/dispatch.py)
- [agent_reach/runtime/run.py](agent_reach/runtime/run.py)
- [agent_reach/runtime/state.py](agent_reach/runtime/state.py)
- [agent_reach/runtime/tools.py](agent_reach/runtime/tools.py)
- [agent_reach/runtime/update_notice.py](agent_reach/runtime/update_notice.py)
- [docs/plans/2026-10-20-shared-cloak-browser.md](docs/plans/2026-10-20-shared-cloak-browser.md)
- [tests/test_public_first.py](tests/test_public_first.py)

</details>



The `agent_reach/runtime/` package serves as the core execution engine of Agent Reach [agent_reach/runtime/dispatch.py:1-2](). It coordinates parameter validation, ordered backend fallback execution [agent_reach/runtime/dispatch.py:1](), strict process isolation and timeout management [agent_reach/runtime/run.py:30-44](), dynamic tool installation [agent_reach/runtime/tools.py:1-17](), a shared dedicated browser lifecycle, and structured JSON envelope construction. 

This page provides a high-level overview of the runtime subsystems. For detailed documentation on each subsystem, refer to the child pages linked below.

```mermaid
graph TD
    CLI["agent_reach/cli.py"] --> UnifiedRuntime["agent_reach/runtime/cli.py"]
    UnifiedRuntime --> Dispatcher["agent_reach/runtime/dispatch.py:run_action"]
    Dispatcher --> Val["agent_reach/runtime/dispatch.py:validate_action"]
    Dispatcher --> Public["agent_reach/runtime/public_web.py"]
    Dispatcher --> Backends["agent_reach/channels/base.py"]
    Backends --> Runner["agent_reach/runtime/run.py:run_cmd"]
    Backends --> ToolMgr["agent_reach/runtime/tools.py:resolve"]
    Dispatcher --> State["agent_reach/runtime/state.py:mutate"]
    Dispatcher --> Envelope["agent_reach/runtime/result.py:envelope"]
```
*Sources: [agent_reach/runtime/dispatch.py:1-162](), [agent_reach/runtime/tools.py:1-68](), [agent_reach/runtime/run.py:30-44](), [agent_reach/runtime/state.py:74-90]() *

---

## Action Dispatch and Backend Fallback

The action dispatcher (`agent_reach/runtime/dispatch.py`) receives validated unified action parameters and executes them through a sequence of ordered channel backends [agent_reach/runtime/dispatch.py:1-80](). It handles input cleaning [agent_reach/runtime/dispatch.py:37-64](), platform rate-limit cooldown tracking [agent_reach/runtime/dispatch.py:93-102](), backend error pauses [agent_reach/runtime/dispatch.py:105-115](), and process-level timeouts using bounded daemon threads or subprocess process-group termination [agent_reach/runtime/run.py:30-97]().

For detailed deep dives on parameter validation, retryable vs final error codes, backend pauses, browser slot throttling, and subprocess execution via `agent_reach/runtime/run.py`, see [Action Dispatch and Backend Fallback](#3.1).

*Sources: [agent_reach/runtime/dispatch.py:1-162](), [agent_reach/runtime/run.py:30-133]() *

---

## Result Envelope and Error Codes

All runtime outputs are wrapped in a strictly typed JSON result envelope defined in `agent_reach/runtime/result.py`. This module manages the `SCHEMA_VERSION`, standardizes success/error structures, and maps upstream exceptions via `classify()` into a consistent vocabulary of error codes: `NEED_SETUP`, `NEED_LOGIN`, `UPSTREAM_BROKEN`, `TIMEOUT`, `RATE_LIMITED`, `PLATFORM_BLOCKED`, `BUSY`, `NOT_FOUND`, and `BAD_INPUT`. It also applies comprehensive credential scrubbing to prevent raw cookies, tokens, or security identifiers from leaking into agent contexts.

For a complete specification of error codes, default hint texts, and envelope formatting rules, see [Result Envelope and Error Codes](#3.2).

*Sources: [agent_reach/runtime/dispatch.py:15-25](), [agent_reach/runtime/tools.py:34-34]() *

---

## State Store and Tool Installation

The state store (`agent_reach/runtime/state.py`) maintains `~/.agent-reach/state.json`, tracking active channels, rate-limit cooldowns, check evidence fingerprints, removed default channels, and installed tool metadata [agent_reach/runtime/state.py:1-15](). Concurrency across CLI executions is managed via atomic file locks (`mutate()`) [agent_reach/runtime/state.py:74-90](). 

Accompanying this, `agent_reach/runtime/tools.py` defines the `TOOLS` registry (covering pip packages, npm singletons like `opencli`, and prerequisites such as `node`, `uv`, `ffmpeg`, and `chrome`) [agent_reach/tools.py:39-68](). It manages private scopes, version floors, and automated installations without requiring admin privileges [agent_reach/runtime/tools.py:1-17]().

For detailed information on the state ledger schema and tool management routines, see [State Store and Tool Installation](#3.3).

*Sources: [agent_reach/runtime/state.py:1-123](), [agent_reach/runtime/tools.py:1-68]() *

---

## Shared Browser, CDP, and Session Reuse

Agent Reach utilizes a dedicated, persistent browser subsystem (`agent_reach/runtime/browser.py`) configured with a 10-minute idle shutdown timer, concurrency slot locking, and automated Chrome fallback [docs/plans/2026-10-20-shared-cloak-browser.md:1-16]()]. The subsystem integrates Chrome DevTools Protocol (`cdp.py`), read-only cookie verification, session reuse bootstrapping from local Chrome or OpenCLI extensions, and `backends/cloak.py` (`CloakBrowser`) for anti-bot resilience.

For architectural specifics on browser lifecycle management, session imports, and profile isolation, see [Shared Browser, CDP, and Session Reuse](#3.4).

*Sources: [docs/plans/2026-10-20-shared-cloak-browser.md:1-16]() *

---

## Public-Web-First Access

To minimize unnecessary authentication walls and browser overhead, search and read actions prioritize anonymous public web routes (`agent_reach/runtime/public_web.py`) before attempting authenticated site-specific tools [tests/test_public_first.py:1-37]()]. Public results are explicitly labelled with metadata scopes (`search_results`, `page_text`) [tests/test_public_first.py:34-36](). Users and embedders can also force this behavior using the `--backend public-web` override [tests/test_public_first.py:126-132]().

```mermaid
graph TD
    UserAction["run_action()"] --> PublicCheck{Public Scope Available?}
    PublicCheck -->|Yes| JinaOrExa["public_web.py / WebChannel._exa_search()"]
    JinaOrExa -->|Success| ReturnPublic["Envelope with public-web backend"]
    PublicCheck -->|No or Incomplete| AuthTool["Site-Specific Backend (opencli / native)"]
    AuthTool --> ReturnAuth["Envelope with site backend"]
```
*Sources: [tests/test_public_first.py:25-56]() *

For full details on public data routing, verification rules, and fallback mechanisms, see [Public-Web-First Access](#3.5).

*Sources: [tests/test_public_first.py:1-132]() *

---

# Page: Action Dispatch and Backend Fallback

# Action Dispatch and Backend Fallback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/backends/boss_native.py](agent_reach/backends/boss_native.py)
- [agent_reach/runtime/clock.py](agent_reach/runtime/clock.py)
- [agent_reach/runtime/dispatch.py](agent_reach/runtime/dispatch.py)
- [agent_reach/runtime/run.py](agent_reach/runtime/run.py)
- [agent_reach/runtime/tools.py](agent_reach/runtime/tools.py)
- [agent_reach/runtime/update_notice.py](agent_reach/runtime/update_notice.py)
- [docs/plans/2026-10-20-shared-cloak-browser.md](docs/plans/2026-10-20-shared-cloak-browser.md)
- [tests/test_public_first.py](tests/test_public_first.py)

</details>



## Purpose and Scope

This page provides a deep technical dive into the runtime dispatch mechanics of Agent Reach, implemented primarily in `agent_reach/runtime/dispatch.py`, `agent_reach/runtime/clock.py`, and `agent_reach/runtime/run.py`. It covers parameter validation, ordered backend fallback strategies, error classifications (`FINAL_CODES` vs retryable errors), backend pauses, platform-wide rate-limit cooldowns, browser slot acquisition, search throttling, timeout budgeting, and subprocess execution isolation.

---

## 1. Parameter Validation and Sanitization

Before an action executes against any channel or backend, incoming parameters undergo strict validation in `agent_reach/runtime/dispatch.py`. The validation entry point is `validate_action()`, which fetches the action schema for a given channel and runs `_validate()` [agent_reach/runtime/dispatch.py:37-80]().

`_validate()` enforces the following rules:
- **Type Checking**: Ensures parameters match their declared types (`str`, `int`, `float`, `bool`). Floating point numbers provided for integer fields are checked to ensure they have no fractional components [agent_reach/runtime/dispatch.py:51-57].
- **Required Fields**: Missing or empty values for required parameters trigger a `BAD_INPUT` error [agent_reach/runtime/dispatch.py:45-47]. Optional parameters fall back to their defaults [agent_reach/runtime/dispatch.py:48].
- **String Stripping**: String parameters are automatically trimmed of leading and trailing whitespace [agent_reach/runtime/dispatch.py:43-44].
- **Numeric Bounds**: Integer parameters named `limit` or `page` must be positive integers (`>= 1`) [agent_reach/runtime/dispatch.py:58-59].
- **Unknown Arguments**: Providing parameters not defined in the action schema results in a `BAD_INPUT` error listing the unexpected keys [agent_reach/runtime/dispatch.py:61-63].

```mermaid
graph TD
    Start["IncomingActionParams"] --> CheckDict["Is Dict?"]
    CheckDict -->|No| ErrInput["Raise ReachError(BAD_INPUT)"]
    CheckDict -->|Yes| IterateParams["Iterate Action.params"]
    IterateParams --> CheckValue["Validate Type & Required"]
    CheckValue -->|Invalid| ErrInput
    CheckValue -->|Valid| CleanParams["Build Clean Dict"]
    CleanParams --> CheckUnknown["Check Unknown Keys"]
    CheckUnknown -->|Present| ErrInput
    CheckUnknown -->|None| ReturnClean["Return clean params & action"]
```
*Sources: [agent_reach/runtime/dispatch.py:37-80]()*

---

## 2. Ordered Backend Attempts and Public-Web First

Channels declare backends in an ordered sequence. The dispatcher iterates through these backends, falling back from public/anonymous layers to authenticated or browser-backed tool integrations.

When an action executes, `run_action()` checks whether a platform cooldown or backend pause is active [agent_reach/runtime/dispatch.py:93-115]. If no blocks exist, backends are tried sequentially:
1. **Public Web Layer**: By default, search and read actions attempt anonymous public web routes (e.g., Jina Reader, Exa search) via `WebChannel` before touching site-specific tools or browsers [tests/test_public_first.py:25-37].
2. **Site-Specific Backends**: If public web access returns insufficient content or fails with non-terminal errors, the dispatcher falls back to native CLI clients, site APIs (`opencli`), or dedicated browser sessions.
3. **Explicit Backend Override**: Users or agents may pass `--backend <name>` to bypass public-web routing and invoke a specific backend directly [tests/test_public_first.py:39-45].

Sources: [agent_reach/runtime/dispatch.py:93-115](), [tests/test_public_first.py:25-45]()

---

## 3. Error Classification, Final Codes, and Backend Pauses

During backend execution, errors raised by upstream commands or HTTP calls are caught, classified, and stored in state tracking files via `_remember()` [agent_reach/runtime/dispatch.py:117-130].

### Retryable vs. Final Codes
- **`FINAL_CODES`**: Errors such as `BAD_INPUT`, `NOT_FOUND`, or permanent blocks (`PLATFORM_BLOCKED`) halt backend fallback loops immediately, as subsequent retries or alternate backends are guaranteed to fail.
- **Retryable / Pausable Codes**: Errors such as `TIMEOUT`, `UPSTREAM_BROKEN`, or `NEED_SETUP` allow the dispatcher to fall back to the next registered backend in the channel's fallback chain.

### Backend Pauses and Rate-Limit Cooldowns
- **Backend Health State**: When a backend fails with a pausable error code (tracked in `BACKEND_PAUSE_SECONDS`, e.g., 60s for `TIMEOUT`, 120s for `UPSTREAM_BROKEN`), the failure is logged against the channel, action, and backend signature [agent_reach/runtime/dispatch.py:29, 105-115].
- **Platform Cooldowns**: Confirmed platform rate limits (`RATE_LIMITED`) trigger a 1-hour global cooldown (`RATE_LIMIT_SECONDS = 3600`) for the channel across all entry points and backends [agent_reach/runtime/dispatch.py:30, 93-102].

```mermaid
graph TD
    CallBackend["Execute Backend"] --> CatchError{Exception Raised?}
    CatchError -->|No| Success["Clear Backend Health & Return Data"]
    CatchError -->|Yes| Classify["Classify Error Code"]
    Classify --> CheckFinal{Is in FINAL_CODES?}
    CheckFinal -->|Yes| Halt["Halt Fallback & Return Envelope"]
    CheckFinal -->|No| Remember["Call _remember() & Record Pause"]
    Remember --> HasNext{More Backends?}
    HasNext -->|Yes| CallBackend
    HasNext -->|No| ReturnError["Return Final Error Envelope"]
```
*Sources: [agent_reach/runtime/dispatch.py:15-30, 105-130]()*

---

## 4. Concurrency, Browser Slots, and Search Throttling

Browser-driven actions (such as searching or retrieving jobs) require concurrency controls to avoid tripping platform anti-bot protections and to manage system resource usage.

- **Search Throttling (`_pace_browser`)**: For actions like `search` or `jobs`, the dispatcher enforces a minimum interval (`BROWSER_SEARCH_INTERVAL = 10.0` seconds) between queries on the same channel [agent_reach/runtime/dispatch.py:28, 133-147].
- **Inter-Process Locking**: Pacing is synchronized across processes using `wait_lock()` with a channel-specific key (`f"pace:{channel}"`) to ensure multiple concurrent invocations do not bypass the rate window [agent_reach/runtime/dispatch.py:138]. If the remaining timeout budget is smaller than the required wait time, a `TIMEOUT` error is raised [agent_reach/runtime/dispatch.py:143-144].

Sources: [agent_reach/runtime/dispatch.py:28, 133-147]()

---

## 5. Timeouts and Clock Management

Actions operate under a strict execution time budget enforced by the `Clock` class (`agent_reach/runtime/clock.py`).

- **Clock Budgeting**: `Clock` tracks remaining execution time via `time.monotonic()` [agent_reach/runtime/clock.py:11-23].
- **Thread Binding**: The active clock is bound to thread-local storage via `bind(clock)` so that nested execution steps and subprocess managers can query remaining time [agent_reach/runtime/clock.py:42-48].
- **Off-The-Clock Pauses**: Setup routines (such as browser cold starts or dependency installation) can wrap execution blocks in `off_the_clock()`, which pauses clock expiration while waiting for external prerequisites [agent_reach/runtime/clock.py:50-61].
- **Threaded Deadlines**: In-process HTTP calls or non-interruptible steps are executed inside daemon threads via `_call_with_deadline()`, ensuring strict adherence to the overall action timeout budget [agent_reach/runtime/dispatch.py:149-162].

```mermaid
graph TD
    StartClock["Initialize Clock(budget)"] --> BindThread["bind(clock) in Thread"]
    BindThread --> Exec["Execute Action Step"]
    Exec --> CheckSetup{Needs Setup/Browser Start?}
    CheckSetup -->|Yes| PauseClock["off_the_clock() context manager"]
    PauseClock --> WaitSetup["Wait for browser/deps"]
    WaitSetup --> ResumeClock["Resume Clock & Add Elapsed Time"]
    CheckSetup -->|No| CheckBudget["Check clock.remaining()"]
    ResumeClock --> CheckBudget
    CheckBudget -->|Expired| TimeoutErr["Raise TIMEOUT Error"]
    CheckBudget -->|Remaining > 0| Complete["Return Result"]
```
*Sources: [agent_reach/runtime/clock.py:11-61](), [agent_reach/runtime/dispatch.py:149-162]()*

---

## 6. Subprocess and Process Execution (`run.py`)

Upstream tools and CLI wrappers are executed via `run_cmd()` in `agent_reach/runtime/run.py` [agent_reach/runtime/run.py:30-109].

- **Environment Isolation**: Subprocesses run with an isolated environment built by `utf8_subprocess_env()` and default their working directory to the user's home folder (`~`) to prevent contamination from local project configurations [agent_reach/runtime/run.py:51, 63].
- **Process Groups & Cleanup**: On POSIX systems, processes spawn in a new session (`start_new_session=True`), enabling robust termination of entire process trees (including Playwright drivers and browser helper processes) via `os.killpg()` upon timeout [agent_reach/runtime/run.py:64, 82]. On Windows, descendants are terminated using `taskkill.exe /PID <pid> /T /F` [agent_reach/runtime/run.py:70-79].
- **Stream Redirection & Size Caps**: `stdout` and `stderr` are captured with a strict text decoding fallback (`errors="replace"`), and HTTP requests enforce a maximum payload limit (`_DEFAULT_MAX_BYTES = 8MB`) to prevent memory exhaustion [agent_reach/runtime/run.py:98-99, 111-133].
- **Error Propagation**: Non-zero exit codes from upstream tools raise a `CommandFailed` exception (inheriting from `ReachError`), extracting the last non-empty line of `stderr` for clean diagnostics [agent_reach/runtime/run.py:21-28, 100-107].

Sources: [agent_reach/runtime/run.py:1-133]()

---

Sources:
- [agent_reach/runtime/dispatch.py:1-162]()
- [agent_reach/runtime/clock.py:1-61]()
- [agent_reach/runtime/run.py:1-133]()
- [tests/test_public_first.py:25-45]()

---

# Page: Result Envelope and Error Codes

# Result Envelope and Error Codes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/channels/xueqiu.py](agent_reach/channels/xueqiu.py)
- [agent_reach/runtime/result.py](agent_reach/runtime/result.py)
- [tests/test_channels.py](tests/test_channels.py)
- [tests/test_native_access_errors.py](tests/test_native_access_errors.py)
- [tests/test_scrub_credentials.py](tests/test_scrub_credentials.py)
- [tests/test_xueqiu_channel.py](tests/test_xueqiu_channel.py)

</details>



This page documents the result envelope contract, error code vocabulary, exception classification, and credential scrubbing implemented in `agent_reach/runtime/result.py` and `agent_reach/utils/text.py`. Agent Reach enforces a strict single-JSON-object output contract across all commands, allowing AI agents to consume structured responses without parsing raw upstream HTML or CLI text [agent_reach/runtime/result.py:1-9]().

---

## 1. The Unified Result Envelope (`SCHEMA_VERSION` and `envelope()`)

Every unified command execution concludes by wrapping its output or caught exception into a standardized dictionary layout governed by `SCHEMA_VERSION = 1` [agent_reach/runtime/result.py:21-21](), [agent_reach/runtime/result.py:116-142](). The envelope ensures that downstream consumers can programmatically check success via `ok` and branch on error codes without needing channel-specific parsing logic [agent_reach/runtime/result.py:7-9]().

### Envelope Structure
```json
{
  "schema_version": 1,
  "ok": true,
  "channel": "github",
  "action": "search",
  "backend": "github-api",
  "items": [...],
  "meta": {
    "elapsed_ms": 142,
    "attempts": [...]
  },
  "error": null
}
```

### Key Functions
- `envelope(...)`: Constructs the dictionary container. If `error` is provided, `ok` is set to `false`, `backend` and `items` are cleared, and the error dictionary is populated with `code`, `message`, and `hint` [agent_reach/runtime/result.py:116-142]().
- `make_item(...)`: Standardizes normalized record fields (`title`, `url`, `author`, `published_at`, `text`, `raw`) [agent_reach/runtime/result.py:85-103]().
- `unix_to_iso(...)`: Converts unix epoch integers into ISO 8601 UTC timestamp strings (`%Y-%m-%dT%H:%M:%SZ`) [agent_reach/runtime/result.py:105-114]().

### Data Flow: Envelope Assembly

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentCLICommand"] --> B["DispatchEngineRunAction"]
    end

    subgraph "CodeEntitySpace"
        B --> C["channel.action(...)"]
        C --> D["runtime.result.make_item()"]
        C --> E["runtime.result.ReachError"]
        D --> F["runtime.result.envelope()"]
        E --> G["runtime.result.classify()"]
        G --> F
        F --> H["JSONStdoutEmission"]
    end

    style B fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```

*Sources: [agent_reach/runtime/result.py:21-142](), [agent_reach/runtime/dispatch.py]()*

---

## 2. Error Code Vocabulary and `DEFAULT_HINTS`

Agent Reach uses a constrained vocabulary of error codes [agent_reach/runtime/result.py:23-30](). Each error code maps to a default recovery hint (`DEFAULT_HINTS`) that guides AI agents on how to recover [agent_reach/runtime/result.py:35-45]().

### Error Code Summary

| Error Code | Meaning | Finality (`FINAL_CODES`) | Recovery Guidance (`DEFAULT_HINTS`) |
| :--- | :--- | :--- | :--- |
| `NEED_SETUP` | Missing tool executable or uninstalled dependency | No | Ask user to run `agent-reach doctor` [agent_reach/runtime/result.py:38-38]() |
| `NEED_LOGIN` | Expired or missing authentication session | **Yes** | Use local session reuse or prompt user; never ask for passwords [agent_reach/runtime/result.py:39-39]() |
| `UPSTREAM_BROKEN` | Network error, HTTP 5xx, or invalid upstream payload | No | Report platform problem; suggest `agent-reach update` if tool is outdated [agent_reach/runtime/result.py:40-40]() |
| `TIMEOUT` | Operation exceeded deadline | No | Inspect channel status; do not loop requests [agent_reach/runtime/result.py:41-41]() |
| `RATE_LIMITED` | HTTP 429 or rate limit header encountered | **Yes** | Pause channel; respect `retry_after_seconds` [agent_reach/runtime/result.py:42-42]() |
| `PLATFORM_BLOCKED` | Anti-bot challenge or verification screen (e.g. captcha) | **Yes** | Stop automation; user must resolve in official page [agent_reach/runtime/result.py:37-37]() |
| `BUSY` | Browser slot locked or login window active | **Yes** | Retry later; do not switch profiles [agent_reach/runtime/result.py:36-36]() |
| `NOT_FOUND` | Content does not exist (HTTP 404) | **Yes** | Check the target link or ID [agent_reach/runtime/result.py:43-43]() |
| `BAD_INPUT` | Invalid parameters or malformed invocation | **Yes** | Run `agent-reach channels` for valid usage [agent_reach/runtime/result.py:44-44]() |

### Final Codes (`FINAL_CODES`)
`FINAL_CODES` defines the set of error codes where attempting fallback backends is futile [agent_reach/runtime/result.py:32-33]():
```python
FINAL_CODES = frozenset({NOT_FOUND, BAD_INPUT, PLATFORM_BLOCKED, RATE_LIMITED, NEED_LOGIN, "BUSY"})
```
When a backend raises an exception classified into a final code, the dispatcher immediately halts execution and returns the failure envelope without trying secondary backends.

*Sources: [agent_reach/runtime/result.py:23-45]()`*

---

## 3. Exception Classification (`classify()` and `ReachError`)

When backends raise arbitrary Python exceptions, `classify()` maps them into unified `ReachError` instances [agent_reach/runtime/result.py:64-83]().

### Classification Logic

```mermaid
graph TD
    Start([RaiseBaseException]) --> IsReachError{IsInstance ReachError?}
    IsReachError -- Yes --> ReturnDirect[ReturnExcUnchanged]
    IsReachError -- No --> IsHTTP{IsInstance HTTPError?}
    
    IsHTTP -- Code 404 --> Code404[NOT_FOUND]
    IsHTTP -- Code 429 --> Code429[RATE_LIMITED]
    IsHTTP -- Other Code --> CodeHTTP[UPSTREAM_BROKEN]
    
    IsHTTP -- No --> IsTimeout{IsInstance Timeout/SocketTimeout?}
    IsTimeout -- Yes --> CodeTimeout[TIMEOUT]
    IsTimeout -- No --> IsURL{IsInstance URLError?}
    
    IsURL -- Timeout Reason --> CodeTimeout
    IsURL -- Network Failure --> CodeNetwork[UPSTREAM_BROKEN]
    
    IsURL -- No --> IsFile{IsInstance FileNotFoundError?}
    IsFile -- Yes --> CodeSetup[NEED_SETUP]
    IsFile -- No --> CodeDefault[UPSTREAM_BROKEN]

    style Start fill:none,stroke:#000,stroke-width:1px
    style ReturnDirect fill:none,stroke:#000,stroke-width:1px
```

### Implementation Details
- `ReachError`: Inherits from `Exception` and carries `code`, `message`, and an optional custom `hint` [agent_reach/runtime/result.py:50-58]().
- `classify(exc)`: Inspects exception types (`urllib.error.HTTPError`, `TimeoutError`, `socket.timeout`, `subprocess.TimeoutExpired`, `urllib.error.URLError`, `FileNotFoundError`) and sanitizes messages via `_clean()` [agent_reach/runtime/result.py:60-83]().

*Sources: [agent_reach/runtime/result.py:50-83]()*

---

## 4. Credential Scrubbing

To prevent sensitive tokens, API keys, passwords, and cookie values from leaking into user-facing diagnostics or error envelopes, `_clean()` applies `scrub_url_credentials` from `agent_reach.utils.text` [agent_reach/runtime/result.py:19-19](), [agent_reach/runtime/result.py:60-61]().

### Scrubbing Rules
- Strips basic auth userinfo from URLs (`http://user:pass@host` $\rightarrow$ `http://***@host`) [tests/test_scrub_credentials.py:8-24]()
- Redacts sensitive query parameters (such as `access_token`, `api_key`, `auth_token`) [tests/test_scrub_credentials.py:8-24]()
- Redacts fragment identifiers containing tokens [tests/test_scrub_credentials.py:26-37]()

```python
def _clean(text: object) -> str:
    return scrub_url_credentials(str(text)).strip()[:_MAX_MESSAGE_CHARS]
```

*Sources: [agent_reach/runtime/result.py:19-20](), [agent_reach/runtime/result.py:60-61](), [tests/test_scrub_credentials.py:1-42]()*

---

# Page: State Store and Tool Installation

# State Store and Tool Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/backends/boss_native.py](agent_reach/backends/boss_native.py)
- [agent_reach/runtime/manage.py](agent_reach/runtime/manage.py)
- [agent_reach/runtime/run.py](agent_reach/runtime/run.py)
- [agent_reach/runtime/state.py](agent_reach/runtime/state.py)
- [agent_reach/runtime/tools.py](agent_reach/runtime/tools.py)
- [agent_reach/runtime/update_notice.py](agent_reach/runtime/update_notice.py)
- [docs/plans/2026-10-20-shared-cloak-browser.md](docs/plans/2026-10-20-shared-cloak-browser.md)
- [tests/test_manage.py](tests/test_manage.py)
- [tests/test_tools_install.py](tests/test_tools_install.py)

</details>



This section documents the state persistence and tool management subsystems of Agent Reach, implemented in `agent_reach/runtime/state.py`, `agent_reach/runtime/tools.py`, and `agent_reach/runtime/update_notice.py`. These modules manage the `~/.agent-reach/` state directory, guarantee transactional modifications of `state.json`, govern local or global tool installations with precise version floors/pinning, handle upstream machine prerequisites, and check for explicit updates.

---

## 1. State Store Schema and Concurrency

The state store (`agent_reach/runtime/state.py`) controls all persistent runtime metadata under `~/.agent-reach/`, anchored by `state.json`. 

### State Ledger Structure
The state file maintains a versioned JSON ledger (`agent_reach/runtime/state.py:3-10`) containing:
- `version`: The schema version integer (`STATE_VERSION = 1`) [agent_reach/runtime/state.py:34].
- `channels`: Dictionary tracking active channel registrations and their timestamps (`{"bilibili": {"added_at": "..."}}`) [agent_reach/runtime/state.py:5].
- `removed_defaults`: List of default channels explicitly removed by the user (e.g., `["youtube"]`), ensuring setup and updates do not re-add them [agent_reach/runtime/state.py:6,14].
- `tools`: Dictionary recording installed tools, tracking their owner (`"agent-reach"` vs `"user"`), installation scope (`"private"` vs `"global"`), and installed version [agent_reach/runtime/state.py:7,12].
- `checks`: Nested verification evidence and pass/fail states per channel and action [agent_reach/runtime/state.py:8].
- `skill`: Bundled skill integration metadata, including `links` tracking paths and installation kinds (`"link"` or `"copy"`) [agent_reach/runtime/state.py:9,15].
- `owned_paths`: Ledger tracking files/directories created and managed by Agent Reach to enforce safe cleanup policies during uninstallation [agent_reach/runtime/state.py:66,105-112].

### Concurrency and Mutation Locking
To prevent race conditions across parallel CLI processes, state modifications are serialized via `state.mutate()` [agent_reach/runtime/state.py:74-91]. It acquires an inter-process execution lock (`execution_lock("reach-state-write")`), loads the current ledger via `state.load()`, executes the user-supplied callback, and commits atomically using `state.save()` [agent_reach/runtime/state.py:80-85]. If another process holds the lock, it raises or sleeps with a `BUSY` error code retry loop up to 100 times [agent_reach/runtime/state.py:79-90].

```mermaid
title "State Store Read-Modify-Write Flow"
graph TD
    A["CLI Command"] --> B["state.mutate(change)"]
    B --> C["execution_lock('reach-state-write')"]
    C --> D["state.load()"]
    D --> E["change(data)"]
    E --> F["state.save(data)"]
    F --> G["atomic_write_private_text(state_path())"]
    
    subnames["Code Entities: state.py"]
    style subnames fill:none,stroke:none
```
Sources: `agent_reach/runtime/state.py`

---

## 2. Tool Registry, Scopes, and Prerequisites

Tool management (`agent_reach/runtime/tools.py`) defines the upstream dependencies and CLI tools required by Agent Reach channels. 

### The `Tool` Dataclass and Registry
Each tool is defined via the `Tool` dataclass (`agent_reach/runtime/tools.py:39-50`):
- `name`: Unique identifier (e.g., `"bili-cli"`, `"opencli"`, `"ffmpeg"`).
- `kind`: Package manager or prerequisite type (`"pip"`, `"npm"`, `"ffmpeg"`, `"node"`, `"uv"`, `"chrome"`).
- `package`: Pip requirement string or npm package name (`""` for prerequisites) [agent_reach/runtime/tools.py:43].
- `commands`: Tuple of executable names provided by the tool [agent_reach/runtime/tools.py:44].
- `singleton`: Boolean indicating whether the tool must exist uniquely per machine (e.g., `opencli`) [agent_reach/runtime/tools.py:45].
- `floor`: Oldest acceptable version string [agent_reach/runtime/tools.py:46].
- `exclude`: Tuple of known-bad version strings [agent_reach/runtime/tools.py:47].
- `tested`: Reproducible default version for newly installed tools [agent_reach/runtime/tools.py:48].
- `needs`: Prerequisite tools that must be installed first [agent_reach/runtime/tools.py:49].

The global `TOOLS` registry maps tool names to `Tool` instances (`agent_reach/runtime/tools.py:52-68`), including `cloakbrowser`, `bili-cli`, `boss-agent-cli`, `opencli`, `ffmpeg`, `node`, `uv`, and `chrome`.

### Installation Scopes
Agent Reach segregates tools into two distinct installation scopes:
1. **Private Scope (`pip`, `npm`, prerequisites)**: Installed in isolated environments beneath `~/.agent-reach/tools/<name>/` (such as dedicated virtual environments or npm local prefixes). These executables never pollute the user's global `PATH` unless explicitly resolved via `tools.resolve()`, leaving external user tools completely untouched [agent_reach/runtime/tools.py:9-10].
2. **Global Singletons (`npm` singletons like `opencli`)**: Installed via a dedicated npm prefix at `~/.agent-reach/tools/npm-global/` requiring no administrator privileges [agent_reach/runtime/tools.py:11-14,85-88].
3. **System Prerequisites (`node`, `uv`, `ffmpeg`, `chrome`)**: If a valid system copy exists, it is utilized; otherwise, a private fallback copy is installed locally without admin passwords [agent_reach/runtime/tools.py:15-17].

```mermaid
title "Tool Resolution and Scope Hierarchy"
graph TD
    A["tools.resolve(command)"] --> B{"Is tool singleton?"}
    B -- "No" --> C["Check private bin: tools._private_bin()"]
    C -- "Exists" --> D["Return private path"]
    C -- "Does not exist" --> E["shutil.which(command)"]
    B -- "Yes" --> F["shutil.which(command)"]
    F -- "Not found" --> G["Check npm-global bin: tools._npm_global_bin()"]

    subnames["Code Entities: tools.py"]
    style subnames fill:none,stroke:none
```
Sources: `agent_reach/runtime/tools.py`

---

## 3. Version Pinning, Floors, and Installation Flow

When installing or verifying tools, Agent Reach validates versions against strict boundaries (`agent_reach/runtime/tools.py:160-182`).

### Version Validation
- `tools.allowed(tool, version)` parses version strings into numeric tuples (`_version_tuple`), checking that the version meets or exceeds `tool.floor` and is not listed in `tool.exclude` [agent_reach/runtime/tools.py:161-173].
- `tools.install_spec(tool)` constructs package specifiers using the exact `tested` version when available, or constrained floor ranges otherwise [agent_reach/runtime/tools.py:175-182].

### Installation Mechanics
- **Pip Packages**: Managed via isolated virtual environments created under `tools_root() / name / "venv"` [agent_reach/runtime/tools.py:105-106].
- **Npm Packages**: Installed with `--ignore-scripts` to ensure pristine, compatible releases without arbitrary execution hooks [tests/test_tools_install.py:92-100].
- **Credential Scrubbing and Timeouts**: Subprocess execution traps timeouts and cleans up environment variables, ensuring that sensitive upstream proxy URLs or authentication tokens embedded in download logs are fully scrubbed [tests/test_tools_install.py:47-71].

Sources: `agent_reach/runtime/tools.py`, `tests/test_tools_install.py`

---

## 4. Update Notices and Release Checking

Version checking and upstream release discovery are handled by `agent_reach/runtime/update_notice.py` via explicit user commands rather than background daemons [agent_reach/runtime/update_notice.py:1].

### Key Functions
- `version_tuple(v)`: Parses semver strings into comparable tuples, safely stripping leading `v` prefixes [agent_reach/runtime/update_notice.py:29-34].
- `fetch_latest(timeout)`: Queries the GitHub REST API (`https://api.github.com/repos/Panniantong/Agent-Reach/releases/latest`) to retrieve the latest tag name and release notes [agent_reach/runtime/update_notice.py:20,36-42].
- `write_cache(info)`: Atomically writes release metadata to `~/.agent-reach/update-check.json` with private file permissions [agent_reach/runtime/update_notice.py:45-50].
- `notice()`: Compares the cached release version against `__version__`, returning a notification dictionary (`{current, latest, notes}`) only when a newer release is available [agent_reach/runtime/update_notice.py:60-69].

Sources: `agent_reach/runtime/update_notice.py`

---

# Page: Shared Browser, CDP, and Session Reuse

# Shared Browser, CDP, and Session Reuse

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/backends/cloak.py](agent_reach/backends/cloak.py)
- [agent_reach/runtime/browser.py](agent_reach/runtime/browser.py)
- [agent_reach/runtime/browser_binding.py](agent_reach/runtime/browser_binding.py)
- [agent_reach/runtime/browser_watcher.py](agent_reach/runtime/browser_watcher.py)
- [agent_reach/runtime/cdp.py](agent_reach/runtime/cdp.py)
- [agent_reach/runtime/session_reuse.py](agent_reach/runtime/session_reuse.py)
- [agent_reach/skill/references/sessions.md](agent_reach/skill/references/sessions.md)
- [docs/cloakbrowser.md](docs/cloakbrowser.md)
- [tests/test_boss_channel.py](tests/test_boss_channel.py)
- [tests/test_browser.py](tests/test_browser.py)
- [tests/test_session_onboarding.py](tests/test_session_onboarding.py)

</details>



## Purpose and Scope

This section documents the dedicated browser subsystem in Agent Reach, responsible for managing a single isolated browser instance shared across all browser-backed channels. This subsystem handles process lifecycles, 10-minute idle shutdowns (`IDLE_LIMIT`), concurrency slots (`SITE_SLOTS` and `BROWSER_SLOTS`), Chrome DevTools Protocol (CDP) interactions, read-only session bootstrapping from local Chrome installations via the OpenCLI extension, and the `CloakBrowser` backend.

Sources: `agent_reach/runtime/browser.py:1-7`, `docs/cloakbrowser.md:1-16`, `agent_reach/skill/references/sessions.md:1-14`

---

## 1. Browser Lifecycle and `runtime/browser.py`

The Agent Reach browser subsystem isolates automated scraping and logins from the user's personal browser. A single profile is maintained at `~/.agent-reach/browser/profile` [agent_reach/runtime/browser.py:56-61, docs/cloakbrowser.md:3]. 

### Key Lifecycle Mechanics
- **Backend Selection**: `CloakBrowser` is preferred (`agent_reach/backends/cloak.py`) [agent_reach/runtime/browser.py:3, tests/test_browser.py:70-82]. If installation or downloading fails, Agent Reach falls back to the system's installed Chrome [agent_reach/runtime/browser.py:3, tests/test_browser.py:84-95].
- **Idle Shutdown**: The background watcher monitors browser utilization and terminates the process after 600 seconds (`IDLE_LIMIT`) of inactivity [agent_reach/runtime/browser.py:41-42, agent_reach/runtime/browser_watcher.py:1-10]. Real user inputs or Reach CLI calls trigger `touch()` to reset the timer [agent_reach/runtime/browser.py:120-128, agent_reach/skill/references/sessions.md:11].
- **Headless by Default**: Browser operations run headless unless explicitly requested via `agent-reach login <channel>`, which opens a visible window [agent_reach/skill/references/sessions.md:10].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserActionOrCLI"] --> B["EnsureBrowserRunning"]
    end
    subgraph "CodeEntitySpace"
        B --> C["agent_reach.runtime.browser.ensure_running"]
        C --> D{"CloakBrowserPreferred"}
        D -- Yes --> E["agent_reach.backends.cloak.setup"]
        D -- No --> F["agent_reach.runtime.browser.ensure_chrome"]
        E --> G["agent_reach.runtime.browser_watcher.watch"]
        F --> G
        G --> H["agent_reach.runtime.browser.touch"]
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Browser Bootstrap and Lifecycle Execution Flow*

Sources: `agent_reach/runtime/browser.py:1-135`, `agent_reach/runtime/browser_watcher.py:73-101`, `docs/cloakbrowser.md:1-10`

---

## 2. Watcher and Extension Supervision (`browser_watcher.py`)

The browser watcher (`agent_reach/runtime/browser_watcher.py`) runs as a detached background process holding an exclusive file lock (`watcher.lock`) to ensure only one watcher coordinates the browser lifecycle [agent_reach/runtime/browser_watcher.py:1-10, 99-109].

### Responsibilities
- **Extension Loading**: When running via the legacy pipe transport on POSIX, it loads the unpacked OpenCLI extension via `_load_extension()` using `Extensions.loadUnpacked` [agent_reach/runtime/browser_watcher.py:26-72].
- **Activity Polling**: Periodically invokes `observe_activity()` to track trusted browser inputs and record visited origins [agent_reach/runtime/browser.py:151-170, agent_reach/runtime/browser_watcher.py:140].
- **Idle Monitoring**: Computes time elapsed since the last `touch()` timestamp, executing an idle shutdown when `IDLE_LIMIT` (600 seconds) is reached [agent_reach/runtime/browser.py:41-42, agent_reach/runtime/browser_watcher.py:142-150].

Sources: `agent_reach/runtime/browser_watcher.py:1-154`, `agent_reach/runtime/browser.py:120-170`

---

## 3. Concurrency Slots and Bindings (`browser_binding.py`)

To prevent triggering anti-bot mechanisms and resource contention, `agent_reach/runtime/browser_binding.py` implements strict concurrency limits across browser actions [agent_reach/runtime/browser_binding.py:1-16]:

| Constant | Value | Description |
| :--- | :--- | :--- |
| `SITE_SLOTS` | 2 | Maximum concurrent reads allowed for a single target site [agent_reach/runtime/browser_binding.py:12] |
| `BROWSER_SLOTS` | 4 | Maximum total concurrent browser queries across all sites [agent_reach/runtime/browser_binding.py:14] |
| `QUEUE_WAIT` | 120.0 seconds | Maximum time a query waits in queue before raising a `BUSY` error [agent_reach/runtime/browser_binding.py:16, 110] |

### Key Functions
- `query_slot(site)`: Context manager that acquires a slot in the site queue (up to `SITE_SLOTS`) and global browser queue (up to `BROWSER_SLOTS`), pausing the timeout clock while waiting [agent_reach/runtime/browser_binding.py:128-144].
- `exclusive_browser()`: Acquires locks on all browser slots, blocking new queries to perform administrative tasks like login windows or session resets [agent_reach/runtime/browser_binding.py:147-155].
- `environment(channel)`: Prepares the environment dictionary for subprocess actions, verifying session freshness and bridge compatibility [agent_reach/runtime/browser_binding.py:33-45].

Sources: `agent_reach/runtime/browser_binding.py:1-155`

---

## 4. CDP Client and Read-Only Cookie Checks (`cdp.py`)

`agent_reach/runtime/cdp.py` provides a lightweight, dependency-free implementation of the Chrome DevTools Protocol operating strictly over loopback (`127.0.0.1`) [agent_reach/runtime/cdp.py:1-7].

### Core Utilities
- `call(method, params, *, page, target_id)`: Sends a JSON-RPC command over WebSocket to the debugging port (`CDP_PORT = 9222`) and awaits the response [agent_reach/runtime/cdp.py:37-38, 77-117].
- `cookies(domain)`: Inspects cookies in the dedicated browser using `Storage.getCookies` and filters them via `domain_matches()` [agent_reach/runtime/cdp.py:119-129].
- `extension_value(key)`: Evaluates JavaScript expressions within extension service workers to retrieve configuration or state saved by the OpenCLI extension (`chrome.storage.local`) [agent_reach/runtime/cdp.py:131-143].
- `PipeConnection`: Manages CDP communication over `--remote-debugging-pipe` with a dedicated daemon thread draining input buffers [agent_reach/runtime/cdp.py:145-174].

Sources: `agent_reach/runtime/cdp.py:1-174`, `tests/test_browser.py:35-38`

---

## 5. Local Session Reuse (`session_reuse.py`)

`agent_reach/runtime/session_reuse.py` implements site-scoped cookie bootstrapping from local user browsers without modifying or cloning the source browser profile [agent_reach/runtime/session_reuse.py:1-16, tests/test_session_onboarding.py:1-5].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ChannelNeedsAuth"] --> B["PrepareSessionReuse"]
    end
    subgraph "CodeEntitySpace"
        B --> C["agent_reach.runtime.session_reuse.prepare"]
        C --> D["agent_reach.runtime.session_reuse._source_cookies"]
        D --> E["agent_reach.backends.opencli.export_site_cookies"]
        E --> F["agent_reach.runtime.cdp.call(Storage.getCookies)"]
        F --> G["agent_reach.runtime.cdp.call(Storage.setCookies)"]
        G --> H["agent_reach.runtime.browser.save_session"]
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Site-Scoped Session Reuse and Cookie Injection Data Flow*

### Session Reuse Mechanics
- **Read-Only Source Extraction**: Calls `export_site_cookies()` on connected local browser profiles to fetch cookies restricted strictly to the target site domain [agent_reach/runtime/session_reuse.py:54-75, tests/test_session_onboarding.py:34-72].
- **Targeted Injection**: Merges source cookies into the dedicated browser via `Storage.setCookies`, expiring destination-only leftovers while preserving cookies for other domains [agent_reach/runtime/session_reuse.py:105-122, tests/test_session_onboarding.py:52-72].
- **Explicit Logout Protection**: Respects explicit user `logout` actions or blocked session flags, preventing automated revival of discarded accounts [agent_reach/runtime/session_reuse.py:101, tests/test_session_onboarding.py:121-126].

Sources: `agent_reach/runtime/session_reuse.py:1-127`, `tests/test_session_onboarding.py:1-136`

---

## 6. CloakBrowser Backend (`backends/cloak.py`)

`agent_reach/backends/cloak.py` interfaces with the `cloakbrowser` SDK package to download, configure, and initialize the isolated browser runtime [agent_reach/backends/cloak.py:1-40].

### Setup and Configuration
- **Caching**: Binaries are cached in `~/.agent-reach/cloak-binaries` with `CLOAKBROWSER_AUTO_UPDATE` explicitly disabled to guarantee reproducible test and execution environments [agent_reach/backends/cloak.py:11-23, docs/cloakbrowser.md:3-5].
- **Fallback Execution**: If `cloak.setup()` raises an exception during binary downloads or execution, Agent Reach catches the error and falls back gracefully to the local system Chrome installation [agent_reach/backends/cloak.py:24-30, tests/test_browser.py:84-95].

Sources: `agent_reach/backends/cloak.py:1-40`, `docs/cloakbrowser.md:1-10`, `tests/test_browser.py:70-95`

---

# Page: Public-Web-First Access

# Public-Web-First Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/channels/github.py](agent_reach/channels/github.py)
- [agent_reach/channels/web.py](agent_reach/channels/web.py)
- [agent_reach/runtime/dispatch.py](agent_reach/runtime/dispatch.py)
- [agent_reach/runtime/public_web.py](agent_reach/runtime/public_web.py)
- [tests/test_public_first.py](tests/test_public_first.py)
- [tests/test_reddit_channel.py](tests/test_reddit_channel.py)
- [tests/test_web_channel.py](tests/test_web_channel.py)

</details>



## Purpose and Scope
This document details the public-web-first access subsystem implemented in `agent_reach/runtime/public_web.py` [agent_reach/runtime/public_web.py:1-89]() and anchored by the `Action.public_web` scoping rules across channel definitions. The subsystem ensures that search and read operations attempt anonymous, unauthenticated public web routes (such as Jina Reader, Exa semantic search, and public APIs via `WebChannel`) before invoking authenticated site tools, headless browser sessions, or requiring user login credentials. It also covers metadata labeling for public versus authenticated data and the `--backend public-web` CLI override.

Sources: [agent_reach/runtime/public_web.py:1-89](), [agent_reach/channels/web.py:1-183]()

---

## 1. Core Architecture and Execution Flow
When an agent invokes an action on a channel (e.g., searching for job listings or reading a target URL), the runtime dispatcher evaluates whether a public-web route exists before spawning browser automation or checking site authentication state.

The following diagram bridges natural language concepts to the exact code entities responsible for routing public-web queries prior to site-specific tool execution.

```mermaid
graph TD
    A["User Natural Language Request"] --> B["run_action() dispatch.py"]
    B --> C["public_web.attempt() public_web.py"]
    C -->|Has public_web scope| D["WebChannel.search() / read() web.py"]
    D --> E["Exa MCP or Jina Reader API"]
    E -->|Valid Items| F["Return Public Envelope with access=public"]
    E -->|No Hits / Failure| G["Fallback to Authenticated Site Tool (e.g., OpenCLI/Browser)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [agent_reach/runtime/dispatch.py:1-162](), [agent_reach/runtime/public_web.py:48-89]()

---

## 2. Implementation of `public_web.py`
The runtime module `agent_reach/runtime/public_web.py` coordinates anonymous public web fallback logic. It defines three key operations: scope validation (`_in_scope`), content readability validation (`_readable`), and execution bridging (`attempt`).

### Scope Validation (`_in_scope`)
The `_in_scope` function checks whether a given URL matches any domain or path prefix defined in `Action.public_web` [agent_reach/runtime/public_web.py:17-27](). It normalizes the target URL via `normalize_public_http_url` and compares hostnames and path prefixes [agent_reach/runtime/public_web.py:18-26]().

### Content Readability Filtering (`_readable`)
To prevent empty shells, error pages, or security challenge screens from being accepted as valid read results, `_readable` scans textual items [agent_reach/runtime/public_web.py:30-45](). It rejects empty bodies, title-only duplicates, Cloudflare/Captcha challenge indicators, and pure login/sign-in walls (`log in`, `sign in`, `登录`, `验证码`) [agent_reach/runtime/public_web.py:36-45]().

### Action Attempt Routing (`attempt`)
The primary entry point `attempt(channel, action, params, *, timeout)` inspects whether `action.public_web` is defined [agent_reach/runtime/public_web.py:48-51]():
1. **Search Actions**: Constructs an Exa-compatible query combining the user query terms with `site:` operators derived from `action.public_web` [agent_reach/runtime/public_web.py:56-60]().
2. **Read Actions**: Validates that the target URL falls within the `action.public_web` scope and dispatches a read action to `WebChannel` [agent_reach/runtime/public_web.py:61-63]().
3. **Execution**: Invokes `run_action(WebChannel(), web_action, web_params, timeout=timeout)` [agent_reach/runtime/public_web.py:67]().

```mermaid
graph TD
    sub-flow["Public Web Attempt Pipeline"]
    I["action.public_web defined?"] -->|Yes| S["Format query with site: filters"]
    I -->|No| N["Return None (Proceed to Site Tool)"]
    S --> W["Execute WebChannel via run_action()"]
    W --> F1["_in_scope() verify URLs"]
    F1 --> F2["_readable() filter login/error shells"]
    F2 -->|Has Valid Items| R["Format public envelope"]
    F2 -->|No Valid Items| U["Return UPSTREAM_BROKEN with hint"]

    style sub-flow fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style S fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style W fill:#fff,stroke:#333,stroke-width:2px
    style F1 fill:#fff,stroke:#333,stroke-width:2px
    style F2 fill:#fff,stroke:#333,stroke-width:2px
    style R fill:#fff,stroke:#333,stroke-width:2px
    style U fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [agent_reach/runtime/public_web.py:17-89]()

---

## 3. Data Labelling and Access Metadata
When public web routes successfully resolve items, Agent Reach injects explicit metadata into the result envelope to distinguish anonymous public data from authenticated site tool data. 

Items returned via public-web access are decorated with:
* `content_scope`: `"search_results"` or `"page_text"` [agent_reach/runtime/public_web.py:79-82]()
* `access`: `"public"` [agent_reach/runtime/public_web.py:82]()
* `completeness_verified`: `False` [agent_reach/runtime/public_web.py:82]()

Additionally, the envelope's `meta.access` block includes a descriptive note informing consumers that public web results do not guarantee internal site sorting, latest state, full comments, or complete coverage, instructing them to specify `--backend` if authenticated site data is strictly required [agent_reach/runtime/public_web.py:84-85]().

Sources: [agent_reach/runtime/public_web.py:79-88](), [tests/test_public_first.py:25-37]()

---

## 4. Error Isolation and `--backend public-web` Override
Provider errors encountered during public web fallback (such as Exa rate limits or Jina Reader upstream timeouts) are isolated to the `web` channel. They do not trigger platform login requirements or platform cooldown penalties on the destination channel [agent_reach/runtime/public_web.py:86-88](), [tests/test_public_first.py:58-67]().

### `--backend public-web` Override
Users or agents can explicitly force public-web access by passing `--backend public-web` on the CLI. When specified:
* The dispatcher bypasses local browser setup, tool installation checks, and authenticated site tool execution [tests/test_public_first.py:126-132]().
* If no public web hits are found, the command fails immediately with an `UPSTREAM_BROKEN` error rather than falling back to browser automation [tests/test_public_first.py:126-132]().

Sources: [agent_reach/runtime/public_web.py:86-89](), [tests/test_public_first.py:39-67](), [tests/test_public_first.py:126-132]()

---

# Page: Channels

# Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent_reach/channels/__init__.py](agent_reach/channels/__init__.py)
- [agent_reach/channels/xueqiu.py](agent_reach/channels/xueqiu.py)
- [tests/test_channel_contracts.py](tests/test_channel_contracts.py)
- [tests/test_channels.py](tests/test_channels.py)
- [tests/test_native_access_errors.py](tests/test_native_access_errors.py)
- [tests/test_xueqiu_channel.py](tests/test_xueqiu_channel.py)

</details>



This page provides a high-level overview of the channel system in Agent Reach: what a channel is, the default, optional, and experimental tier levels, the registry in `agent_reach/channels/__init__.py`, unified actions, and the complete list of supported platforms. For detailed implementations and per-channel mechanics, consult the child pages linked below.

---

## What Is a Channel?

A **channel** is a modular integration in `agent_reach/channels/` that wraps an external CLI tool, API, or browser automation routine to expose standardized, unified operations (`Action`s) to AI agents. Every channel inherits from the `Channel` abstract base class defined in `agent_reach/channels/base.py`.

Key responsibilities of a channel include:
- **URL Routing (`can_handle`)**: Determining whether a given target URL belongs to the platform [tests/test_channels.py:33-47]().
- **Ordered Backends**: Selecting between native APIs, CLI wrappers (e.g., `gh` or `bili-cli`), or public fallback mechanisms.
- **Metadata and Lifecycle**: Declaring required tools, prerequisites, session requirements, and handling setup or teardown hooks (`on_add`, `on_remove`) [agent_reach/channels/base.py]().

For deep technical details on the `Channel` ABC, `Action`/`Param` dataclasses, and contract tests, see [Channel Architecture](#4.1).

Sources: [agent_reach/channels/base.py:1-60](), [tests/test_channels.py:33-47]()

---

## Channel Registry and Levels

All available channels are registered in `agent_reach/channels/__init__.py` within the `ALL_CHANNELS` list [agent_reach/channels/__init__.py:24-39](). The order in this list dictates fallback routing priority when processing raw URLs via `agent-reach read <url>`.

Channels are categorized into three operational levels (`Channel.level`):
- **`default`**: Zero-config channels that work immediately out of the box using public APIs or standard tools (e.g., GitHub, V2EX, YouTube, Bilibili, Web).
- **`optional`**: Channels that require specific API keys, setup commands, or authenticated sessions (e.g., Xueqiu, Boss Zhipin, Xiaohongshu, Xiaoyuzhou, Reddit, LinkedIn).
- **`experimental`**: Channels subject to high platform anti-bot volatility or requiring browser session reuse (e.g., Twitter, Facebook, Instagram).

### URL Routing & Named Lookup

**Figure 1: Natural Language Space to Code Entity Space (URL Routing)**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        URL[""https://xueqiu.com/S/SH600519""]
    end

    subgraph "Code Entity Space (agent_reach/channels/__init__.py)"
        INIT["ALL_CHANNELS"]
        GH["GitHubChannel.can_handle(url)"]
        XQ["XueqiuChannel.can_handle(url)"]
        WEB["WebChannel.can_handle(url)"]
    end

    URL --> INIT
    INIT -->|"iterates"| GH
    GH -->|"returns False"| XQ
    XQ -->|"returns True"| MATCH["XueqiuChannel Selected"]
    GH -.->|"if false"| WEB
```
Sources: [agent_reach/channels/__init__.py:24-39](), [agent_reach/channels/xueqiu.py:60-67]()

**Figure 2: Named Channel Lookup for CLI Dispatches**

```mermaid
flowchart LR
    subgraph "CLI/Agent Request"
        REQ["agent-reach xueqiu quote SH600519"]
    end

    subgraph "agent_reach/channels/__init__.py"
        GC["get_channel('xueqiu')"]
        AC["ALL_CHANNELS"]
    end

    subgraph "agent_reach/channels/xueqiu.py"
        XQ["XueqiuChannel"]
    end

    REQ --> GC
    GC --> AC
    AC -->|"find ch.name == 'xueqiu'"| XQ
```
Sources: [agent_reach/channels/__init__.py:42-47](), [agent_reach/channels/xueqiu.py:1-22]()

---

## Complete Platform List

The following table summarizes all supported platforms, their corresponding Python classes, channel registry names, deployment levels, and primary backend engines:

| Platform | Channel Class | Channel Name | Level | Primary Backend(s) |
|----------|--------------|--------------|-------|-----------------|
| 📦 GitHub | `GitHubChannel` | `github` | default | `gh` CLI, GitHub Public API [tests/test_native_access_errors.py:13-22]() |
| 🟢 V2EX | `V2EXChannel` | `v2ex` | default | Public JSON API [tests/test_channels.py:50-57]() |
| 📺 YouTube | `YouTubeChannel` | `youtube` | default | `yt-dlp` |
| 📺 Bilibili | `BilibiliChannel` | `bilibili` | default | `bili-cli`, Public Search API |
| 🌐 Web | `WebChannel` | `web` | default | Public Web Reader / Jina Reader |
| 📕 Xiaohongshu | `XiaoHongShuChannel` | `xiaohongshu` | optional | Browser Session, MCP / OpenCLI |
| 📈 Xueqiu | `XueqiuChannel` | `xueqiu` | optional | Tencent Quote APIs, Xueqiu JSON APIs [agent_reach/channels/xueqiu.py:1-120]() |
| 💼 Boss Zhipin | `BossChannel` | `boss` | optional | `backends/boss_native.py`, CDP wt2 Cookie |
| 🎙️ Xiaoyuzhou | `XiaoyuzhouChannel` | `xiaoyuzhou` | optional | Podcast RSS, Groq/OpenAI Whisper |
| 💼 LinkedIn | `LinkedInChannel` | `linkedin` | optional | Browser Session, Public Fallback |
| 📖 Reddit | `RedditChannel` | `reddit` | optional | Proxy APIs, Recursive Comment Extraction |
| 🐦 Twitter/X | `TwitterChannel` | `twitter` | experimental | Login-based Read/Search/Timeline |
| 👥 Facebook | `FacebookChannel` | `facebook` | experimental | `_opencli_site.py`, OpenCLI Browser Session [tests/test_channels.py:32-40]() |
| 📸 Instagram | `InstagramChannel` | `instagram` | experimental | `_opencli_site.py`, OpenCLI Browser Session [tests/test_channels.py:41-47]() |

Sources: [agent_reach/channels/__init__.py:24-39](), [agent_reach/channels/base.py:1-60]()

---

## Detailed Channel Documentation

For comprehensive technical specifications, refer to the child pages:
- [Channel Architecture](#4.1) — Base ABC, Action/Param dataclasses, ordered backends, and test harnesses.
- [Web, GitHub, and V2EX Channels](#4.2) — Zero-config default channels and catch-all URL handling.
- [YouTube and Bilibili Channels](#4.3) — Video metadata, subtitle extraction, proxy handling, and transcription hand-off.
- [Xiaohongshu Channel](#4.4) — Search, read, comment extraction, and `xsec_token` handling.
- [Twitter, Reddit, and LinkedIn Channels](#4.5) — Experimental timelines, proxy requirements, and recursive comments.
- [Facebook and Instagram Channels](#4.6) — OpenCLI browser-session channels and anti-bot volatility.
- [Xueqiu and Boss Zhipin Channels](#4.7) — Financial quote endpoints, cookie jars, and CDP login verification.
- [Xiaoyuzhou Channel and Transcription](#4.8) — Podcast episodes, `ffmpeg` requirements, and Groq/OpenAI transcription pipelines.

---

# Page: Channel Architecture

# Channel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/channels/__init__.py](agent_reach/channels/__init__.py)
- [agent_reach/channels/_opencli_site.py](agent_reach/channels/_opencli_site.py)
- [agent_reach/channels/base.py](agent_reach/channels/base.py)
- [agent_reach/channels/bilibili.py](agent_reach/channels/bilibili.py)
- [agent_reach/channels/xiaoyuzhou.py](agent_reach/channels/xiaoyuzhou.py)
- [agent_reach/scripts/transcribe_xiaoyuzhou.sh](agent_reach/scripts/transcribe_xiaoyuzhou.sh)
- [tests/test_channel_contracts.py](tests/test_channel_contracts.py)

</details>



This page documents the internal architecture of the channels subsystem in Agent Reach: the `Channel` abstract base class, the `Action` and `Param` dataclasses, ordered backends, execution metadata (`tools`, `prereqs`, `session`, `login_url`, `domains`), lifecycle hooks (`setup_problems`, `on_add`, `on_remove`, `sync_login`), URL routing via `can_handle`, the `OpenCLISiteChannel` helper, and the channel contract tests.

---

## The Channel ABC and Dataclasses

Every platform integration in Agent Reach inherits from the `Channel` abstract base class defined in `agent_reach/channels/base.py`. Actions exposed by channels are structured using the `Action` and `Param` dataclasses.

### `Param` and `Action` Dataclasses
*   **`Param`**: Defines a single argument for a unified action, holding its name, help description, requirement status, type, and default value [agent_reach/channels/base.py:19-28]().
*   **`Action`**: Represents a unified CLI action (`agent-reach <channel> <action>`). It contains an ordered sequence of backends `(backend label, channel method name)`, parameters, a `live_test` dictionary for diagnostics, a `timeout` override, and `public_web` scopes [agent_reach/channels/base.py:30-50]().

### `Channel` Class Attributes and Methods
Subclasses configure metadata and behavior through class attributes and override abstract or optional methods:
*   `name`: Unique string identifier for the channel (e.g., `"youtube"`, `"github"`) [agent_reach/channels/base.py:55]().
*   `level`: Stability or installation classification: `"default"`, `"optional"`, or `"experimental"` [agent_reach/channels/base.py:58]().
*   `actions`: Tuple of `Action` objects exposed by the channel [agent_reach/channels/base.py:61]().
*   `session`: Name of the session root directory under `~/.agent-reach/sessions/` [agent_reach/channels/base.py:63]().
*   `login_argv`: CLI command arguments executed to initiate an interactive login [agent_reach/channels/base.py:65]().
*   `login_url`: Target URL opened in the shared browser by `agent-reach login` [agent_reach/channels/base.py:71]().
*   `domains`: Cookie domains cleared during `agent-reach remove` [agent_reach/channels/base.py:74]().
*   `tools` / `prereqs`: Upstream tool dependencies and machine prerequisites installed by `agent-reach add` [agent_reach/channels/base.py:75-79]().
*   `setup_problems()`: Returns a list of unresolved configuration or browser barriers blocking channel use [agent_reach/channels/base.py:88-90]().
*   `on_add()` / `on_remove()`: Lifecycle hooks executed when adding or removing the channel [agent_reach/channels/base.py:95-99]().
*   `sync_login()`: Pulls login cookies or state directly from the shared browser session [agent_reach/channels/base.py:101-106]().
*   `can_handle(url: str) -> bool`: Abstract method to determine if a URL belongs to the channel [agent_reach/channels/base.py:108-111]().

Sources: [agent_reach/channels/base.py:14-111]()

---

**Diagram: Channel ABC and Metadata Hierarchy**

```mermaid
classDiagram
    class Channel {
        <<abstract>>
        +name: str
        +description: str
        +level: str
        +actions: Tuple~Action~
        +session: str
        +login_argv: Tuple~str~
        +login_url: str
        +domains: Tuple~str~
        +tools: Tuple~str~
        +prereqs: Tuple~str~
        +setup_problems() List~str~
        +validate_params(action, params) void
        +on_add() void
        +on_remove() void
        +sync_login() Optional~dict~
        +can_handle(url) bool*
    }

    class Action {
        +name: str
        +help: str
        +params: Tuple~Param~
        +backends: Tuple~Tuple~str,str~
        +live_test: Optional~Dict~
        +timeout: Optional~float~
        +public_web: Tuple~str~
    }

    class Param {
        +name: str
        +help: str
        +required: bool
        +type: type
        +default: object
    }

    Channel --> Action : "exposes"
    Action --> Param : "accepts"

    note for Channel "Defined in\nagent_reach/channels/base.py"
```

Sources: [agent_reach/channels/base.py:14-111]()

---

## Ordered Backends and Execution Model

When an agent or user invokes a unified action (e.g., `agent-reach bilibili search --query "python"`), the runtime dispatcher inspects the target `Action.backends` tuple. Each action defines an ordered list of backend candidates represented as `(backend_label, method_name)` pairs [agent_reach/channels/base.py:30-43]().

### Backend Execution Flow
1.  **Dispatch Iteration**: The runtime dispatcher iterates through `Action.backends` sequentially [agent_reach/channels/base.py:30-43]().
2.  **Method Invocation**: It calls the channel method corresponding to the backend label (e.g., `_cli_search` or `_script_transcribe`) [agent_reach/channels/bilibili.py:174]().
3.  **Error Fallback**: If a backend raises a retryable exception or fails due to transient upstream errors, the dispatcher falls back to the next backend in the tuple.
4.  **Live Testing**: During `agent-reach check`, the runtime validates backends using `Action.live_test` parameters, confirming that execution succeeds and yields valid structured items [agent_reach/channels/base.py:36-37]().
5.  **Public-Web Scopes**: Actions can declare `public_web` URL scopes to attempt anonymous public web access (such as Jina Reader or Exa) via `runtime/public_web.py` before executing authenticated site-specific tool calls [agent_reach/channels/base.py:47-49]().

Sources: [agent_reach/channels/base.py:30-50](), [agent_reach/channels/bilibili.py:166-174]()

---

**Diagram: Action Dispatch and Backend Fallback Bridge**

```mermaid
flowchart TD
    A["User Command: agent-reach bilibili search"] --> B["Runtime Dispatcher\n(agent_reach/runtime/dispatch.py)"]
    B --> C["Inspect Action.backends\n(agent_reach/channels/base.py)"]
    C --> D["Try Backend 1: _cli_search"]
    D -- "Retryable Error / Failure" --> E["Try Backend 2: _api_search"]
    D -- "Success" --> F["Return Structured JSON Envelope"]
    E --> F

    subgraph "Natural Language Space"
    A
    end

    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    end
```

Sources: [agent_reach/channels/base.py:30-50](), [agent_reach/channels/bilibili.py:166-174]()

---

## Browser Sessions and `_opencli_site.py`

Platforms that depend strictly on authenticated browser sessions (such as Facebook, Instagram, and other OpenCLI integrations) share a common helper base class: `OpenCLISiteChannel` located in `agent_reach/channels/_opencli_site.py` [agent_reach/channels/_opencli_site.py:1-11]().

### `OpenCLISiteChannel` Implementation
*   **Dependencies**: Automatically declares `"opencli"` in `tools` and `("node", "chrome")` in `prereqs` [agent_reach/channels/_opencli_site.py:21-22]().
*   **Health Probing**: Delegates setup verification to `browser_binding.setup_problems(self.name)` [agent_reach/channels/_opencli_site.py:24-27]().
*   **URL Matching**: Implements `can_handle()` by matching URL hostnames against `self.domains` [agent_reach/channels/_opencli_site.py:29-30]().
*   **Command Execution (`_opencli`)**: Executes site actions via `opencli_call` and normalizes output items with `opencli_items` [agent_reach/channels/_opencli_site.py:34-41]().
*   **Session State Verification (`_logged_out`)**: Inspects running browser cookies using `cdp.cookies()` to verify whether the site's required `login_cookie` is present, automatically converting upstream failures into `NEED_LOGIN` exceptions when cookies are missing [agent_reach/channels/_opencli_site.py:52-59]().

Sources: [agent_reach/channels/_opencli_site.py:1-59]()

---

## Channel Contract Tests

The integrity of all channel adapters and registries is validated by automated test suites under `tests/test_channel_contracts.py`.

### Contract Test Suites
*   **`test_channel_registry_contract()`**: Verifies that `get_all_channels()` returns a non-empty list with unique channel names, valid descriptions, recognized `level` values (`default`, `optional`, `experimental`), and that every backend method referenced in `Action.backends` is a callable attribute on the channel instance [tests/test_channel_contracts.py:7-22]().
*   **`test_channel_can_handle_contract()`**: Tests standard URL samples across all registered channels (including GitHub, Twitter, YouTube, Reddit, Facebook, Instagram, Bilibili, Xiaohongshu, LinkedIn, Xueqiu, and Web) to ensure `can_handle()` correctly returns boolean routing matches [tests/test_channel_contracts.py:24-41]().

Sources: [tests/test_channel_contracts.py:1-41]()

---
Sources: [agent_reach/channels/base.py:1-111](), [agent_reach/channels/__init__.py:1-60](), [agent_reach/channels/_opencli_site.py:1-59](), [tests/test_channel_contracts.py:1-41]()

---

# Page: Web, GitHub, and V2EX Channels

# Web, GitHub, and V2EX Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/channels/github.py](agent_reach/channels/github.py)
- [agent_reach/channels/v2ex.py](agent_reach/channels/v2ex.py)
- [agent_reach/channels/web.py](agent_reach/channels/web.py)
- [agent_reach/utils/url.py](agent_reach/utils/url.py)
- [tests/test_reddit_channel.py](tests/test_reddit_channel.py)
- [tests/test_v2ex_channel.py](tests/test_v2ex_channel.py)
- [tests/test_web_channel.py](tests/test_web_channel.py)

</details>



## Purpose and Scope

This page documents the zero-configuration default channels (`level = "default"`): `WebChannel` ([agent_reach/channels/web.py:153]()), `GitHubChannel` ([agent_reach/channels/github.py:107]()), and `V2EXChannel` ([agent_reach/channels/v2ex.py:168]()). These channels operate immediately upon installation without requiring complex authentication setups or manual browser profiles. `WebChannel` serves as the universal read-only catch-all fallback; `GitHubChannel` interfaces with repositories, issues, and PRs via the `gh` CLI and public REST API; and `V2EXChannel` communicates with the public V2EX JSON API.

---

## 1. WebChannel (`web`)

`WebChannel` provides semantic web search via Exa MCP and page reading via the Jina Reader HTTP service [agent_reach/channels/web.py:2](). 

### Catch-All Fallback Behavior
`WebChannel` implements `can_handle(url)` to return `True` for any input [agent_reach/channels/web.py:178-179](). When an agent attempts to read a URL that is not claimed by any specialized channel, the runtime routes the request to `WebChannel`.

### Key Implementation Mechanisms
- **URL Normalization & SSRF Defense**: Targets passed to `read()` are validated through `normalize_public_http_url` [agent_reach/utils/url.py:47-84]() to reject local loopbacks, private subnets, and non-HTTP schemes.
- **Anti-Bot Detection**: The helper `_is_antibot_page` inspects the initial bytes of HTTP payloads for Cloudflare challenge markers or Jina captcha warnings [agent_reach/channels/web.py:51-68]().
- **Search Backend**: Action `search` invokes Exa's hosted MCP endpoint (`_exa_call`) with fallback safety limits and rate-limit classification (`_exa_error`) [agent_reach/channels/web.py:40-49]().

```mermaid
graph TD
    "AgentAction[run_action]" --> "WebChannel.read"
    "WebChannel.read" --> "normalize_public_http_url[agent_reach/utils/url.py:47]"
    "normalize_public_http_url[agent_reach/utils/url.py:47]" --> "_is_antibot_page[agent_reach/channels/web.py:51]"
    "_is_antibot_page[agent_reach/channels/web.py:51]" -->|"Clean Content"| "JinaReader[https://r.jina.ai]"
    
    subgraph "Security Layer"
    "normalize_public_http_url[agent_reach/utils/url.py:47]"
    "_is_antibot_page[agent_reach/channels/web.py:51]"
    end
```
Sources: [agent_reach/channels/web.py:1-183](), [agent_reach/utils/url.py:47-84]()

---

## 2. GitHubChannel (`github`)

`GitHubChannel` manages repositories, issues, and pull requests [agent_reach/channels/github.py:2](). It uses the local `gh` CLI as its primary execution path, falling back to the unauthenticated or token-authorized GitHub REST API (`_api_get`) [agent_reach/channels/github.py:70-89]().

### Target Parsing and Execution Flow
- **Target Grammar**: `_parse_target` processes inputs matching `owner/repo`, repo links, or issue/PR URLs [agent_reach/channels/github.py:42-48]().
- **Read-Only Telemetry Isolation**: Subprocess execution via `run_cmd` injects `_GH_READ_ONLY_ENV` to suppress telemetry files and update notifications under `~/.local/state/gh/` [agent_reach/channels/github.py:32-39]().
- **Backend Fallback**: `_gh_get` attempts `gh api` calls. If `gh` lacks credentials (`NEED_SETUP`) or hits execution barriers, the runtime transparently falls back to `_api_get` using `GH_TOKEN`, `GITHUB_TOKEN`, or configured tokens from `Config` [agent_reach/channels/github.py:51-89]().

```mermaid
graph TD
    "GitHubChannel._read" --> "_parse_target[agent_reach/channels/github.py:42]"
    "_parse_target[agent_reach/channels/github.py:42]" --> "_gh_get[agent_reach/channels/github.py:51]"
    "_gh_get[agent_reach/channels/github.py:51]" -->|"CommandFailed / NEED_SETUP"| "_api_get[agent_reach/channels/github.py:70]"
    "_api_get[agent_reach/channels/github.py:70]" --> "http_request[agent_reach/runtime/run.py]"
    
    subgraph "Code Entity Space"
    "_parse_target[agent_reach/channels/github.py:42]"
    "_gh_get[agent_reach/channels/github.py:51]"
    "_api_get[agent_reach/channels/github.py:70]"
    end
```
Sources: [agent_reach/channels/github.py:1-179]()

---

## 3. V2EXChannel (`v2ex`)

`V2EXChannel` interacts with the public V2EX JSON API to retrieve hot topics, node lists, user profiles, and specific discussion threads with replies [agent_reach/channels/v2ex.py:2]().

### Resilient Transport and TLS Fallback
- **API URL Validation**: `_validate_api_url` restricts outbound requests exclusively to `https://www.v2ex.com/api/` endpoints, rejecting query tampering, non-HTTPS schemes, and credentials [agent_reach/channels/v2ex.py:30-46]().
- **TLS EOF Resilience**: `_get_json` initially executes standard `urllib` requests [agent_reach/channels/v2ex.py:48-56](). If an `SSLError` involving `unexpected_eof_while_reading` or an `IncompleteRead` occurs, it automatically falls back to native system `curl` (`_get_json_with_curl`) to bypass protocol discrepancies [agent_reach/channels/v2ex.py:59-140]().
- **Topic Parsing**: `_parse_topic_id` normalizes numeric IDs and `https://www.v2ex.com/t/<id>` URLs [agent_reach/channels/v2ex.py:145-154]().

```mermaid
graph TD
    "V2EXChannel.actions" --> "_get_json[agent_reach/channels/v2ex.py:130]"
    "_get_json[agent_reach/channels/v2ex.py:130]" --> "_validate_api_url[agent_reach/channels/v2ex.py:30]"
    "_validate_api_url[agent_reach/channels/v2ex.py:30]" --> "_get_json_with_urllib[agent_reach/channels/v2ex.py:48]"
    "_get_json_with_urllib[agent_reach/channels/v2ex.py:48]" -->|"SSLError EOF / IncompleteRead"| "_is_unexpected_tls_eof[agent_reach/channels/v2ex.py:59]"
    "_is_unexpected_tls_eof[agent_reach/channels/v2ex.py:59]" --> "_get_json_with_curl[agent_reach/channels/v2ex.py:87]"
    
    subgraph "Code Entity Space"
    "_get_json[agent_reach/channels/v2ex.py:130]"
    "_get_json_with_urllib[agent_reach/channels/v2ex.py:48]"
    "_get_json_with_curl[agent_reach/channels/v2ex.py:87]"
    end
```
Sources: [agent_reach/channels/v2ex.py:1-206]()

---

## Channel Comparison Matrix

| Channel Name | Class Identifier | Primary Backend | Fallback Backend | Security / Protection |
| :--- | :--- | :--- | :--- | :--- |
| **Web** | `WebChannel` [agent_reach/channels/web.py:153]() | Jina Reader [agent_reach/channels/web.py:37]() | Exa MCP [agent_reach/channels/web.py:29]() | SSRF URL normalizer [agent_reach/utils/url.py:47]() |
| **GitHub** | `GitHubChannel` [agent_reach/channels/github.py:107]() | `gh` CLI [agent_reach/channels/github.py:53]() | REST API (`_api_get`) [agent_reach/channels/github.py:70]() | Read-only telemetry environment [agent_reach/channels/github.py:32]() |
| **V2EX** | `V2EXChannel` [agent_reach/channels/v2ex.py:168]() | Python `urllib` [agent_reach/channels/v2ex.py:48]() | System `curl` [agent_reach/channels/v2ex.py:87]() | Strict API URL host/path whitelist [agent_reach/channels/v2ex.py:30]() |

Sources: [agent_reach/channels/web.py:153-176](), [agent_reach/channels/github.py:107-130](), [agent_reach/channels/v2ex.py:168-205](), [agent_reach/utils/url.py:47-84]()

---

# Page: YouTube and Bilibili Channels

# YouTube and Bilibili Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/channels/_opencli_site.py](agent_reach/channels/_opencli_site.py)
- [agent_reach/channels/bilibili.py](agent_reach/channels/bilibili.py)
- [agent_reach/channels/youtube.py](agent_reach/channels/youtube.py)
- [tests/test_private_file_writes.py](tests/test_private_file_writes.py)
- [tests/test_youtube_channel.py](tests/test_youtube_channel.py)

</details>



This page documents `YouTubeChannel` and `BilibiliChannel`: the two primary video platform channels in Agent Reach. While `YouTubeChannel` leverages `yt-dlp` for video info, search, and subtitles, `BilibiliChannel` utilizes a multi-backend strategy involving `bili-cli` as primary, public search API fallbacks, and browser-session subtitles via OpenCLI to navigate aggressive platform risk controls.

---

## Overview

| Property | `YouTubeChannel` | `BilibiliChannel` |
|---|---|---|
| File | [agent_reach/channels/youtube.py:92-221]() | [agent_reach/channels/bilibili.py:157-238]() |
| Class | `YouTubeChannel` | `BilibiliChannel` |
| `name` | `"youtube"` | `"bilibili"` |
| `level` | `"default"` | `"default"` |
| Backends | `yt-dlp` | `bili-cli`, `OpenCLI`, API fallback |
| `can_handle` domains | `youtube.com`, `youtu.be` | `bilibili.com`, `b23.tv` |
| Key Requirement | JS Runtime (Node/Deno), `ffmpeg` for transcribe | `bili-cli`, browser session for subtitles |

Sources: [agent_reach/channels/youtube.py:92-140](), [agent_reach/channels/bilibili.py:157-175]()

---

## Architecture

The following diagrams map the natural language requirements for video processing and subtitles to the specific code entities and data flows that implement them.

**Diagram: Video Channel Code Entities**

```mermaid
classDiagram
    class Channel {
        <<abstract>>
        +can_handle(url) bool
        +check(config) tuple
        +ordered_backends(config) list
    }

    class YouTubeChannel {
        +name = "youtube"
        +level = "default"
        +_ytdlp_read()
        +_ytdlp_search()
        +_ytdlp_subtitle()
        +_whisper_transcribe()
    }

    class BilibiliChannel {
        +name = "bilibili"
        +level = "default"
        +_bili_json()
        +_bili_api()
        +_reuse_subtitle_login()
    }

    Channel <|-- YouTubeChannel
    Channel <|-- BilibiliChannel

    class YouTubeBackend {
        +_run_ytdlp()
        +_ytdlp_argv()
        +vtt_to_text()
    }

    class BilibiliBackend {
        +bili-cli
        +_opencli()
        +_bvid()
    }

    YouTubeChannel ..> YouTubeBackend : uses
    BilibiliChannel ..> BilibiliBackend : uses
```

Sources: [agent_reach/channels/youtube.py:30-140](), [agent_reach/channels/bilibili.py:33-151]()

---

## YouTube Channel

The `YouTubeChannel` focuses on extracting video information, searching, and fetching subtitles using `yt-dlp`. It is a zero-config default channel (`level = "default"`) [agent_reach/channels/youtube.py:96]().

### Runtime and Actions
- **`read`**: Invokes `_ytdlp_read` using `--dump-json` and `--skip-download` via [agent_reach/channels/youtube.py:143-155]().
- **`search`**: Executes `_ytdlp_search` via `ytsearch{limit}:{query}` [agent_reach/channels/youtube.py:157-174]().
- **`subtitle`**: Runs `_ytdlp_subtitle` to download auto or manual subtitles and convert them via `vtt_to_text()` [agent_reach/channels/youtube.py:73-89](), [agent_reach/channels/youtube.py:176-184]().
- **`transcribe`**: Uses the Whisper transcription provider (`_whisper_transcribe`), requiring `ffmpeg` [agent_reach/channels/youtube.py:98](), [agent_reach/channels/youtube.py:128-133]().

Sources: [agent_reach/channels/youtube.py:92-140](), [agent_reach/channels/youtube.py:143-184]()

---

## Bilibili Channel

The `BilibiliChannel` handles video content and search [agent_reach/channels/bilibili.py:157-160](). `yt-dlp` was removed from Bilibili due to 412 risk-control blocks [agent_reach/channels/bilibili.py:4-10](). Instead, it uses `bili-cli` as primary, public search API fallbacks, and browser-session subtitles [agent_reach/channels/bilibili.py:2-9]().

### Multi-Backend and Subtitle Session Reuse
- **`bili-cli` execution**: `_bili_json()` runs `bili` with `--json` and maps error codes (such as `risk`, `rate`, `not_found`, `login`) to unified error types (`PLATFORM_BLOCKED`, `RATE_LIMITED`, `NOT_FOUND`, `NEED_LOGIN`) [agent_reach/channels/bilibili.py:56-82]().
- **Credential Reuse**: `_reuse_subtitle_login()` bridges local browser cookies to `bili-cli`'s credential storage without launching a browser or reading databases directly [agent_reach/channels/bilibili.py:85-113]().
- **API Fallback**: `_bili_api()` queries `https://api.bilibili.com` directly for metadata or video details when needed [agent_reach/channels/bilibili.py:137-151]().

**Diagram: Bilibili Subtitle & Login Flow**

```mermaid
flowchart TD
    Start["BilibiliChannel Action"] --> CheckLogin["_reuse_subtitle_login()"]
    CheckLogin --> LoadSaved["state.load().get('session_reuse')"]
    LoadSaved --> SourceCookies["session_reuse._source_cookies()"]
    SourceCookies --> CheckSessData{"SESSDATA present?"}
    CheckSessData -- "Yes" --> SaveCred["save_credential() via python inline script"]
    CheckSessData -- "No" --> RunBili["Run bili-cli command"]
    SaveCred --> RunBili
    RunBili --> Output["Return JSON payload or raise ReachError"]
```

Sources: [agent_reach/channels/bilibili.py:56-113](), [agent_reach/channels/bilibili.py:137-151]()

---

## Proxy Handling and Transcription Hand-off

Both channels inherit proxy configurations via standard HTTP environment variables and Agent Reach's proxy settings.

- **Proxy Support**: Network calls in `_bili_json()`, `_bili_api()`, and `_run_ytdlp()` respect system proxy environments and configured proxy settings.
- **Transcription Hand-off**: For YouTube videos where native subtitles are missing or unavailable, the `transcribe` action downloads the audio stream using `yt-dlp` and hands it off to the Whisper transcription pipeline (`agent_reach/transcribe.py`), utilizing `ffmpeg` for audio conversion and chunking [agent_reach/channels/youtube.py:97-98](), [agent_reach/channels/youtube.py:128-133]().

Sources: [agent_reach/channels/bilibili.py:56-82](), [agent_reach/channels/bilibili.py:137-151](), [agent_reach/channels/youtube.py:97-133]()

---

# Page: Xiaohongshu Channel

# Xiaohongshu Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/channels/xiaohongshu.py](agent_reach/channels/xiaohongshu.py)
- [tests/test_xiaohongshu_comments.py](tests/test_xiaohongshu_comments.py)

</details>



This page documents `XiaoHongShuChannel`, the Agent Reach channel dedicated to searching, reading, and extracting comments from Xiaohongshu (小红书) notes via OpenCLI and the Reach-owned browser runtime [agent_reach/channels/xiaohongshu.py:2-7]().

---

## 1. Overview and Metadata

`XiaoHongShuChannel` is configured as an optional channel (`level = "optional"`) that relies on the `opencli` tool and browser prerequisites (`node` and `chrome`) [agent_reach/channels/xiaohongshu.py:15-23](). 

| Property | Value | Code Pointer |
|---|---|---|
| Class Name | `XiaoHongShuChannel` | [agent_reach/channels/xiaohongshu.py:15-16]() |
| Channel Name | `"xiaohongshu"` | [agent_reach/channels/xiaohongshu.py:16]() |
| Description | `"小红书笔记"` | [agent_reach/channels/xiaohongshu.py:17]() |
| Level | `"optional"` | [agent_reach/channels/xiaohongshu.py:19]() |
| Login URL | `https://www.xiaohongshu.com/explore` | [agent_reach/channels/xiaohongshu.py:20]() |
| Required Tools | `("opencli",)` | [agent_reach/channels/xiaohongshu.py:21]() |
| Prerequisites | `("node", "chrome")` | [agent_reach/channels/xiaohongshu.py:22]() |
| Supported Domains | `xiaohongshu.com`, `xhslink.com` | [agent_reach/channels/xiaohongshu.py:62]() |

Sources: [agent_reach/channels/xiaohongshu.py:15-23](), [agent_reach/channels/xiaohongshu.py:59-63]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Search for coffee notes on Xiaohongshu'"]
    end

    subgraph "Code Entity Space"
        CLI["agent-reach xiaohongshu search"]
        Channel["XiaoHongShuChannel\n(agent_reach/channels/xiaohongshu.py:15)"]
        OpenCLICall["opencli_call()\n(agent_reach/channels/xiaohongshu.py:67)"]
        OpenCLIItems["opencli_items()\n(agent_reach/channels/xiaohongshu.py:71)"]
        
        CLI -->|"invokes"| Channel
        Channel -->|"calls search action"| OpenCLICall
        OpenCLICall -->|"parses items via"| OpenCLIItems
    end
    
    UserPrompt -.-> CLI
```
Sources: [agent_reach/channels/xiaohongshu.py:15-77]()

---

## 2. Supported Actions and Implementations

`XiaoHongShuChannel` defines three primary actions: `search`, `read`, and `comments` [agent_reach/channels/xiaohongshu.py:29-57](). Each action executes through OpenCLI bindings under the hood.

### Action Specifications
- **`search`**: Searches notes based on a `query` string with an optional `limit` (default: 5) [agent_reach/channels/xiaohongshu.py:30-36](). Bound to `_opencli_search` [agent_reach/channels/xiaohongshu.py:37]().
- **`read`**: Retrieves note details given a full target link including `xsec_token` [agent_reach/channels/xiaohongshu.py:41-44](). Bound to `_opencli_read` [agent_reach/channels/xiaohongshu.py:45]().
- **`comments`**: Fetches loaded comments and replies from a note URL with a configurable top-level comment `limit` (default: 20, max: 50) and a timeout of 60 seconds [agent_reach/channels/xiaohongshu.py:48-56](). Bound to `_opencli_comments` [agent_reach/channels/xiaohongshu.py:54]().

```mermaid
flowchart TD
    subgraph "Action Dispatch Flow"
        Req["Run Action Request"] --> Val["validate_params()\n(agent_reach/channels/xiaohongshu.py:96)"]
        Val --> CheckAction{Action Type}
        CheckAction -->|search| Search["_opencli_search()\n(agent_reach/channels/xiaohongshu.py:66)"]
        CheckAction -->|read| Read["_opencli_read()\n(agent_reach/channels/xiaohongshu.py:79)"]
        CheckAction -->|comments| Comments["_opencli_comments()\n(agent_reach/channels/xiaohongshu.py:116)"]
    end
```
Sources: [agent_reach/channels/xiaohongshu.py:29-129]()

---

## 3. Browser-Session Requirement and Login Flow

The channel requires an active browser session managed via OpenCLI in the Agent Reach dedicated browser runtime [agent_reach/channels/xiaohongshu.py:2-12](). 

- **Session Setup**: `setup_problems` delegates to browser binding checks [agent_reach/channels/xiaohongshu.py:24-27]() (`agent_reach.runtime.browser_binding.setup_problems`).
- **Login Hint**: When authentication fails or is missing, `_XHS_LOGIN_HINT` guides the user to invoke `agent-reach login xiaohongshu` without requesting manual password exposure [agent_reach/channels/xiaohongshu.py:9-12]().
- **Execution Flow**: `opencli_call` is executed with the login hint attached [agent_reach/channels/xiaohongshu.py:67-70](), prompting the user to complete session steps in the Reach-owned browser if required.

Sources: [agent_reach/channels/xiaohongshu.py:9-28](), [agent_reach/channels/xiaohongshu.py:66-70]()

---

## 4. Parameter Validation and Error Mapping

Strict validation occurs prior to initiating any browser or OpenCLI operations, ensuring invalid requests fail fast [tests/test_xiaohongshu_comments.py:49-54]().

### URL and Parameter Rules
- **Target URL Validation**: `_validate_comments` ensures that note targets are valid HTTPS URLs matching `xiaohongshu.com`, contain no embedded credentials or unexpected ports, and follow the required path structure `/(?:explore|search_result)/[A-Za-z0-9_-]+` [agent_reach/channels/xiaohongshu.py:100-112]().
- **Limit Enforcement**: Comment limits must be integers strictly between 1 and 50 [agent_reach/channels/xiaohongshu.py:113-114]().

### Error Mapping Vocabulary
- **`BAD_INPUT`**: Raised when parameters fail format validation (e.g., malformed note URL or out-of-range comment limit) [agent_reach/channels/xiaohongshu.py:84](), [agent_reach/channels/xiaohongshu.py:112]().
- **`NOT_FOUND`**: Raised when OpenCLI completes successfully but returns no matching note items [agent_reach/channels/xiaohongshu.py:91-92]().
- **`UPSTREAM_BROKEN`**: Raised when OpenCLI finishes execution but returns empty search results [agent_reach/channels/xiaohongshu.py:72-76]().

Sources: [agent_reach/channels/xiaohongshu.py:72-76](), [agent_reach/channels/xiaohongshu.py:84](), [agent_reach/channels/xiaohongshu.py:91-92](), [agent_reach/channels/xiaohongshu.py:100-114](), [tests/test_xiaohongshu_comments.py:49-54]()

---

# Page: Twitter, Reddit, and LinkedIn Channels

# Twitter, Reddit, and LinkedIn Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/channels/linkedin.py](agent_reach/channels/linkedin.py)
- [agent_reach/channels/reddit.py](agent_reach/channels/reddit.py)
- [agent_reach/channels/twitter.py](agent_reach/channels/twitter.py)

</details>



This page documents the implementation and data flow for `TwitterChannel`, `RedditChannel`, and `LinkedInChannel`. These channels leverage upstream OpenCLI tools and managed browser sessions within the Agent Reach runtime to handle platform-specific actions like searching tweets, parsing Reddit threads with recursive comment extraction, and searching or reading LinkedIn jobs.

---

## 1. Twitter Channel

`TwitterChannel` is classified as an experimental channel that provides search, profile lookup, tweet timeline fetching, and thread inspection. Rather than utilizing direct API keys or fragile CLI wrappers, it delegates execution to OpenCLI via the Agent Reach shared browser architecture [agent_reach/channels/twitter.py:22-32]().

### Implementation and Actions

`TwitterChannel` is defined in [agent_reach/channels/twitter.py:22-72](). It matches URLs belonging to `x.com` and `twitter.com` [agent_reach/channels/twitter.py:74-75](). 

The channel defines four primary actions:
* `search`: Searches tweets using a query string and optional limit [agent_reach/channels/twitter.py:39-49]().
* `profile`: Retrieves a user profile by handle [agent_reach/channels/twitter.py:50-56]().
* `tweets`: Fetches recent tweets for a user handle [agent_reach/channels/twitter.py:57-65]().
* `thread`: Retrieves a specific tweet and its replies given a tweet ID or URL [agent_reach/channels/twitter.py:66-71]().

Execution is routed through the helper function `_x()`, which invokes `opencli_call("twitter", ...)` and parses item outputs via `opencli_items()`, raising `UPSTREAM_BROKEN` if no items are returned [agent_reach/channels/twitter.py:15-19](). A strict login hint is enforced: `_TWITTER_LOGIN_HINT` instructs agents to direct users to log in manually via the Agent Reach dedicated browser rather than attempting automated credential stuffing [agent_reach/channels/twitter.py:10-12]().

### Data Flow Diagram: Twitter Search and Thread Execution

The following diagram bridges natural language queries to code entities inside `TwitterChannel`.

```mermaid
flowchart TD
    NL["Natural Language: Search tweets or read thread"] --> Dispatcher["dispatch.run_action"]
    Dispatcher --> TC["TwitterChannel"]
    
    subgraph "Code Entity Space"
        TC --> Search["_opencli_search(query, limit, timeout)"]
        TC --> Thread["_opencli_thread(target, timeout)"]
        Search --> Helper["_x(args, timeout)"]
        Thread --> Helper
        Helper --> Call["opencli_call('twitter', args)"]
        Call --> Items["opencli_items()"]
    end
    
    Items --> Result["Result Envelope"]
```

Sources: [agent_reach/channels/twitter.py:15-19](), [agent_reach/channels/twitter.py:38-72](), [agent_reach/channels/twitter.py:79-91]()

---

## 2. Reddit Channel

`RedditChannel` supplements public web search and reading by providing structured access to posts, comment trees, and subreddit listings via managed browser sessions [agent_reach/channels/reddit.py:2-8]().

### Implementation and Actions

`RedditChannel` is defined in [agent_reach/channels/reddit.py:27-70]() with an `optional` level, utilizing `opencli` and requiring Node and Chrome prerequisites [agent_reach/channels/reddit.py:31-34](). It handles URLs matching `reddit.com` and `redd.it` [agent_reach/channels/reddit.py:72-75]().

The channel defines three main actions:
* `search`: Searches public posts with site search capabilities [agent_reach/channels/reddit.py:41-52]().
* `read`: Retrieves a post and its top comments [agent_reach/channels/reddit.py:53-59]().
* `subreddit`: Fetches the latest posts in a given subreddit [agent_reach/channels/reddit.py:60-70]().

### Recursive Comment Extraction

A notable implementation detail resides in `_opencli_read()`, which processes the flat items returned by OpenCLI to construct a unified post and comment representation [agent_reach/channels/reddit.py:83-93](). If comments are present, they are formatted hierarchically and appended to the primary post body text [agent_reach/channels/reddit.py:88-92]().

### Data Flow Diagram: Reddit Read and Comment Flattening

```mermaid
flowchart TD
    Target["Target URL or Post ID"] --> TC["RedditChannel._opencli_read()"]
    
    subgraph "Code Entity Space"
        TC --> Call["_reddit(['read', t, '--limit', '20'])"]
        Call --> Parse["Extract items[0] as post, items[1:] as comments"]
        Parse --> Format{"Comments exist?"}
        Format -- "Yes" --> Append["Join post text and author comments into single markdown block"]
        Format -- "No" --> Return["Return [post]"]
        Append --> Return
    end
    
    Return --> Output["Structured Result Envelope"]
```

Sources: [agent_reach/channels/reddit.py:27-70](), [agent_reach/channels/reddit.py:83-93]()

---

## 3. LinkedIn Channel

`LinkedInChannel` manages job searches and job description extraction through upstream OpenCLI integration and the shared Reach browser [agent_reach/channels/linkedin.py:1-10]().

### Implementation and Actions

`LinkedInChannel` inherits from `OpenCLISiteChannel` and is configured as an `optional` channel [agent_reach/channels/linkedin.py:12-19](). It targets `linkedin.com` domains, expecting the `li_at` authentication cookie [agent_reach/channels/linkedin.py:15-18]().

Actions supported:
* `jobs`: Searches LinkedIn jobs with query, location, and limit parameters [agent_reach/channels/linkedin.py:20-25]().
* `read`: Reads a LinkedIn job description given a job URL [agent_reach/channels/linkedin.py:26-27]().

### Parameter Validation and Job URL Parsing

The channel enforces strict URL parsing for the `read` action. The `_job_url()` helper validates that target URLs match `linkedin.com` and extracts numeric job identifiers using a regular expression against the `/jobs/view/` path segment [agent_reach/channels/linkedin.py:41-49](). `validate_params()` normalizes the target parameter prior to execution [agent_reach/channels/linkedin.py:51-53]().

```python
# Normalization logic pattern in LinkedInChannel
match = re.fullmatch(r"/jobs/view/(?:[^/]+-)?([0-9]+)/?", urlsplit(target).path)
```

Sources: [agent_reach/channels/linkedin.py:1-53]()

---
Sources: [agent_reach/channels/twitter.py:1-91](), [agent_reach/channels/reddit.py:1-96](), [agent_reach/channels/linkedin.py:1-53]()

---

# Page: Facebook and Instagram Channels

# Facebook and Instagram Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/backends/opencli.py](agent_reach/backends/opencli.py)
- [agent_reach/channels/_opencli_site.py](agent_reach/channels/_opencli_site.py)
- [agent_reach/channels/bilibili.py](agent_reach/channels/bilibili.py)
- [agent_reach/channels/facebook.py](agent_reach/channels/facebook.py)
- [agent_reach/channels/instagram.py](agent_reach/channels/instagram.py)

</details>



This page documents the experimental OpenCLI and browser-session-backed channels `FacebookChannel` and `InstagramChannel`. These channels leverage `_opencli_site.py` [agent_reach/channels/_opencli_site.py:1-60] and `backends/opencli.py` [agent_reach/backends/opencli.py:1-140] to drive Chrome/Edge via an extension bridge, allowing AI agents to interact with platforms that enforce strict login walls and anti-bot measures. Due to constant upstream volatility and captcha protections, these channels report an **unverified** status.

---

## 1. Channel Architecture and Base Class (`OpenCLISiteChannel`)

Both `FacebookChannel` and `InstagramChannel` inherit from `OpenCLISiteChannel`, defined in `agent_reach/channels/_opencli_site.py` [agent_reach/channels/_opencli_site.py:11-59](). This base class provides shared plumbing for site domains, requirement checking for `opencli`, `node`, and `chrome`, and command dispatch via the OpenCLI CLI tool.

The base class implements `can_handle(url)` using host matching [agent_reach/channels/_opencli_site.py:29-30](), and supplies the `_opencli()` helper method which maps CLI outputs to unified items while catching upstream auth errors and triggering `NEED_LOGIN` when login cookies are missing [agent_reach/channels/_opencli_site.py:34-50]().

### Natural Language to Code Entity Space: Execution Flow

**Diagram: Facebook and Instagram OpenCLI Dispatch**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserPrompt["'Search Facebook for openai'"]
    end

    subgraph "Code Entity Space"
        ChannelRegistry["ALL_CHANNELS Registry"]
        FBClass["FacebookChannel._opencli_search()"]
        BaseSite["OpenCLISiteChannel._opencli()"]
        OpenCLICall["opencli_call()"]
    end

    subgraph "External System Space"
        CLI["opencli binary"]
        Bridge["OpenCLI Extension Bridge"]
        Browser["Shared Chrome Profile"]
    end

    UserPrompt --> ChannelRegistry
    ChannelRegistry -- "can_handle('facebook.com')" --> FBClass
    FBClass -- "Calls" --> BaseSite
    BaseSite -- "Executes" --> OpenCLICall
    OpenCLICall -- "Subprocess argv" --> CLI
    CLI <--> Bridge
    Bridge <--> Browser
```

Sources: [agent_reach/channels/_opencli_site.py:11-50](), [agent_reach/backends/opencli.py:59-79](), [agent_reach/channels/facebook.py:8-40]()

---

## 2. OpenCLI Backend and Error Mapping

The OpenCLI backend (`agent_reach/backends/opencli.py`) handles communication with the `opencli` CLI tool, which interfaces with Chrome through a browser-bridge extension [agent_reach/backends/opencli.py:1-6]().

### Error Handling and Classification (`_opencli_error`)

When OpenCLI execution fails, `_opencli_error()` parses the YAML error output block and maps upstream failures into unified `ReachError` codes [agent_reach/backends/opencli.py:16-56]():
- **`PLATFORM_BLOCKED`**: Triggered when upstream indicates environment exceptions, captchas, or account risk (`ACCOUNT_RISK`, `CAPTCHA_REQUIRED`, `环境异常`, `验证码`) [agent_reach/backends/opencli.py:47-48]().
- **`RATE_LIMITED`**: Triggered on HTTP 429 or frequency limits (`RATE_LIMITED`, `访问过于频繁`) [agent_reach/backends/opencli.py:49-50]().
- **`NEED_LOGIN`**: Triggered when authentication/login words or HTTP 401 errors are detected, providing a channel-specific login hint [agent_reach/backends/opencli.py:51-55]().
- **`UPSTREAM_BROKEN`**: Default fallback for unhandled upstream failures [agent_reach/backends/opencli.py:56]().

### Natural Language to Code Entity Space: Error Flow

**Diagram: OpenCLI Error Translation**

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        OpenCall["opencli_call()"]
        ErrParser["_opencli_error()"]
        UnifiedErr["ReachError"]
    end

    subgraph "External System Space"
        RawOutput["OpenCLI YAML / JSON Output"]
        RiskCheck{"Contains captcha or risk?"}
        RateCheck{"Contains 429 / rate limit?"}
        AuthCheck{"Contains 401 / login?"}
    end

    OpenCall -- "CommandException / Bad JSON" --> RawOutput
    RawOutput --> ErrParser
    ErrParser --> RiskCheck
    RiskCheck -- "Yes" --> PLATFORM_BLOCKED["PLATFORM_BLOCKED"]
    RiskCheck -- "No" --> RateCheck
    RateCheck -- "Yes" --> RATE_LIMITED["RATE_LIMITED"]
    RateCheck -- "No" --> AuthCheck
    AuthCheck -- "Yes" --> NEED_LOGIN["NEED_LOGIN"]
    AuthCheck -- "No" --> UPSTREAM_BROKEN["UPSTREAM_BROKEN"]
    
    PLATFORM_BLOCKED --> UnifiedErr
    RATE_LIMITED --> UnifiedErr
    NEED_LOGIN --> UnifiedErr
    UPSTREAM_BROKEN --> UnifiedErr
```

Sources: [agent_reach/backends/opencli.py:16-79]()

---

## 3. Anti-Bot Volatility and Unverified Status

Both `FacebookChannel` and `InstagramChannel` are classified as **experimental** levels with **unverified** status indicators in diagnostics. 

### Why Unverified Status?
1. **Dynamic Risk Control**: Platforms like Facebook and Instagram employ aggressive, frequently updated browser fingerprinting, behavioral analysis, and challenge walls (such as interstitial captchas or sudden re-authentications) that can invalidate headless or automated CLI browser sessions without warning.
2. **Passive Session State**: Unlike API-backed channels that test endpoints with lightweight HTTP probes during health checks, OpenCLI channels rely entirely on the shared browser profile's active cookie jar. Running active live probes during routine `agent-reach doctor` checks risks triggering rate limits or account flags.
3. **Session Dependency**: They require the user to manually log in through the Agent Reach browser window (`agent-reach login facebook` or `agent-reach login instagram`). Because session validity decays or gets challenged abruptly, doctor checks cannot guarantee operational readiness without executing live browser traffic.

Sources: [agent_reach/channels/_opencli_site.py:11-59](), [agent_reach/channels/facebook.py:8-17](), [agent_reach/channels/instagram.py:8-17]()

---

## 4. Channel-Specific Implementations

### Facebook Channel (`FacebookChannel`)

Defined in `agent_reach/channels/facebook.py`, the Facebook channel supports searching and profile retrieval [agent_reach/channels/facebook.py:8-43]().

- **Domains**: `facebook.com`, `fb.com`, `fb.watch` [agent_reach/channels/facebook.py:12]()
- **Login URL**: `https://www.facebook.com/login` [agent_reach/channels/facebook.py:17]()
- **Actions**:
  - `search`: Searches Facebook posts/pages with `query` and `limit` parameters [agent_reach/channels/facebook.py:19-29](). Supports public web fallback scopes [agent_reach/channels/facebook.py:28]().
  - `profile`: Retrieves user or page profiles via `username` [agent_reach/channels/facebook.py:31-36]().

Sources: [agent_reach/channels/facebook.py:8-43]()

### Instagram Channel (`InstagramChannel`)

Defined in `agent_reach/channels/instagram.py`, the Instagram channel supports user searching, profile inspection, and fetching recent posts [agent_reach/channels/instagram.py:8-55]().

- **Domains**: `instagram.com`, `instagr.am` [agent_reach/channels/instagram.py:12]()
- **Login URL**: `https://www.instagram.com/accounts/login/` [agent_reach/channels/instagram.py:17]()
- **Actions**:
  - `search`: Searches Instagram users (not posts) with `query` and `limit` [agent_reach/channels/instagram.py:19-28]().
  - `profile`: Retrieves a user profile via `username` [agent_reach/channels/instagram.py:29-35]().
  - `posts`: Retrieves a user's recent posts via `username` and `limit` [agent_reach/channels/instagram.py:37-45]().

Sources: [agent_reach/channels/instagram.py:8-55]()

---

# Page: Xueqiu and Boss Zhipin Channels

# Xueqiu and Boss Zhipin Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/channels/boss.py](agent_reach/channels/boss.py)
- [agent_reach/channels/xueqiu.py](agent_reach/channels/xueqiu.py)
- [docs/cloakbrowser.md](docs/cloakbrowser.md)
- [tests/test_boss_channel.py](tests/test_boss_channel.py)
- [tests/test_channels.py](tests/test_channels.py)
- [tests/test_native_access_errors.py](tests/test_native_access_errors.py)
- [tests/test_xueqiu_channel.py](tests/test_xueqiu_channel.py)

</details>



## Purpose and Scope
This page documents the implementation details of two specialized channels in Agent Reach: `XueqiuChannel` (financial data, stock quotes, and community discussions via Tencent quote endpoints and Xueqiu JSON APIs) and `BossChannel` (job search and direct job description reading via `backends/boss_native.py` and CDP-verified browser sessions) [agent_reach/channels/xueqiu.py:1-20](), [agent_reach/channels/boss.py:1-25](). It covers cookie management, symbol mapping, native execution loops, and error classification.

---

## Xueqiu Channel Implementation
`XueqiuChannel` provides access to stock quotes, market data, and community posts on the Xueqiu platform (`xueqiu.com`) [agent_reach/channels/xueqiu.py:2-10](). Because Xueqiu employs strict anti-bot measures and requires authentication for community actions, the channel combines cookie-aware HTTP handling with browser session syncing.

### Cookie Jar and Session Management
The channel maintains a dedicated cookie jar using Python's standard `http.cookiejar.CookieJar` combined with a custom opener [agent_reach/channels/xueqiu.py:41-44](). 
*   `_ensure_cookies()` prioritizes saved cookies from `~/.agent-reach/config.yaml` under the `xueqiu_cookie` key [agent_reach/channels/xueqiu.py:76-88](), [agent_reach/channels/xueqiu.py:91-104]().
*   If no configured cookie string is found, it performs a fallback visit to `https://xueqiu.com` to ingest public anti-DDoS cookies like `acw_tc` [agent_reach/channels/xueqiu.py:105-110]().
*   `_import_from_browser()` queries the active shared browser via CDP (`cdp.cookies("xueqiu.com")`) to extract `xq_a_token` and synchronize session state [agent_reach/channels/xueqiu.py:158-174]().

### Symbol Mapping (`_tencent_code`)
To normalize financial requests across different exchanges (A-shares, Hong Kong, US), `_tencent_code()` translates market symbols into Tencent-compatible quote identifiers before querying underlying data feeds [agent_reach/channels/xueqiu.py:131-146]():
*   `SH600519` / `600519` $\rightarrow$ `sh600519`
*   `00700` $\rightarrow$ `hk00700`
*   `AAPL` $\rightarrow$ `usAAPL`
*   Invalid formats raise a `ReachError` with code `BAD_INPUT` [agent_reach/channels/xueqiu.py:145]().

### Community Actions and Authentication Mapping
Community and posting APIs require an authenticated session. The helper `_xq_json()` wraps JSON requests and intercepts upstream errors [agent_reach/channels/xueqiu.py:183-194]():
*   HTTP `401 Unauthorized` responses trigger a `NEED_LOGIN` exception [agent_reach/channels/xueqiu.py:189-190]().
*   HTTP `400` responses containing error code `"400016"` (indicating a missing or expired login token) are translated into `NEED_LOGIN` with detailed remediation hints (`_XQ_LOGIN_HINT`) [agent_reach/channels/xueqiu.py:191-192]().
*   Unreadable payloads or malformed JSON responses raise `UPSTREAM_BROKEN` [agent_reach/channels/xueqiu.py:186-187]().

Sources: [agent_reach/channels/xueqiu.py:1-198](), [tests/test_channels.py:59-153]()

---

## Boss Zhipin Channel Implementation
`BossChannel` handles job searches and direct job description (`JD`) retrieval on `zhipin.com` [agent_reach/channels/boss.py:25-53](). It relies on an isolated execution architecture utilizing `boss-agent-cli` and `backends/boss_native.py` [agent_reach/channels/boss.py:71-87]().

### Native Execution Backend (`boss_native.py`)
When executing `search` or `read` actions, `BossChannel._native()` performs the following steps:
1.  Resolves the `boss` tool binary path and locates its associated Python interpreter [agent_reach/channels/boss.py:76-79]().
2.  Loads session timestamps from state storage (`state.json`) to verify credential validity [agent_reach/channels/boss.py:80]().
3.  Acquires a process lock via `wait_lock()` against the shared browser's CDP endpoint (`http://127.0.0.1:9222`) [agent_reach/channels/boss.py:75](), [agent_reach/channels/boss.py:86]().
4.  Spawns `backends/boss_native.py` as a controlled subprocess passing JSON payloads via `sys.argv` [agent_reach/channels/boss.py:87]().

### CDP Login Verification and Error Handling
The native backend validates login status and parses upstream platform responses, mapping errors to Agent Reach standard error codes [agent_reach/channels/boss.py:96-113]():
*   **Platform Blocks / Captchas:** Error codes like `PLATFORM_BLOCKED`, `ACCOUNT_RISK`, `ENVIRONMENT_RISK`, `CAPTCHA_REQUIRED`, or messages referencing security verification ("验证码", "风控") map to `PLATFORM_BLOCKED` [agent_reach/channels/boss.py:99-103]().
*   **Rate Limits:** `RATE_LIMITED` or `RATE_LIMIT` codes map to `RATE_LIMITED` [agent_reach/channels/boss.py:104-105]().
*   **Authentication Failures:** Errors containing `AUTH` or `LOGIN` raise `NEED_LOGIN` with recovery instructions prompting session reuse via CDP [agent_reach/channels/boss.py:108-112]().

Sources: [agent_reach/channels/boss.py:1-158](), [agent_reach/backends/boss_native.py:1-80](), [docs/cloakbrowser.md:1-17]()

---

## Natural Language to Code Entity Mapping

The following diagrams illustrate how user intents flow from natural language requests to specific code implementations and execution handlers in both channels.

### Diagram 1: Xueqiu Symbol Resolution and Cookie Routing
```mermaid
graph TD
    User[""Get quote for SH600519""] --> Channel["XueqiuChannel"]
    Channel --> Map["_tencent_code()"]
    Map --> |"SH600519"| Validate["_ensure_cookies()"]
    Validate --> |"Check Config"| Config["Config.get('xueqiu_cookie')"]
    Config --> |"Missing"| Fallback["Homepage Visit acw_tc"]
    Config --> |"Found"| Jar["CookieJar Injection"]
    Jar --> API["_get_json() Request"]
    API --> Result["Normalized Quote JSON"]
```
Sources: [agent_reach/channels/xueqiu.py:91-146](), [agent_reach/channels/xueqiu.py:183-194]()

### Diagram 2: Boss Zhipin Native Execution and CDP Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        Query[""Search Python jobs in Shenzhen""]
    end

    subgraph "Code Entity Space"
        BC["BossChannel._native()"]
        Lock["wait_lock() (CDP 9222)"]
        Runner["backends/boss_native.py"]
        APIClient["boss_agent_cli.api.client"]
    end

    Query --> BC
    BC --> Lock
    Lock --> Runner
    Runner --> APIClient
    APIClient --> |"Structured Job List"| Result["make_item() Collection"]
```
Sources: [agent_reach/channels/boss.py:71-130](), [agent_reach/backends/boss_native.py:1-75]()

---

## Channel Comparison Summary

| Feature | XueqiuChannel | BossChannel |
| :--- | :--- | :--- |
| **Primary Domain** | `xueqiu.com` | `zhipin.com` |
| **Backend Implementation** | `urllib` + `CookieJar` | `backends/boss_native.py` + CDP |
| **Authentication Strategy** | Config cookie string or browser CDP sync | CDP session reuse (`wt2` cookies) |
| **Key Error Mapping** | `400016` / `401` $\rightarrow$ `NEED_LOGIN` | Risk/Captcha codes $\rightarrow$ `PLATFORM_BLOCKED` |
| **Supported Actions** | Quote, search, hot posts, hot stocks | Job search, direct job description read |

Sources: [agent_reach/channels/xueqiu.py:41-194](), [agent_reach/channels/boss.py:25-53]()

---

# Page: Xiaoyuzhou Channel and Transcription

# Xiaoyuzhou Channel and Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/channels/base.py](agent_reach/channels/base.py)
- [agent_reach/channels/xiaoyuzhou.py](agent_reach/channels/xiaoyuzhou.py)
- [agent_reach/scripts/transcribe_xiaoyuzhou.sh](agent_reach/scripts/transcribe_xiaoyuzhou.sh)
- [agent_reach/transcribe.py](agent_reach/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



### Purpose and Scope

This page documents the integration for Xiaoyuzhou Podcast (小宇宙播客) within Agent Reach, along with the underlying audio transcription architecture. It covers the `XiaoyuzhouChannel` definition, the transcription shell script pipeline (`transcribe_xiaoyuzhou.sh`), the Python transcription module (`transcribe.py`), external binary prerequisites like `ffmpeg`, configuration parameters (`groq-key`, `openai-key`), and long-running action timeout management.

---

### 1. Xiaoyuzhou Channel Implementation

The `XiaoyuzhouChannel` class defines the interface for interacting with Xiaoyuzhou podcast episodes. It is classified as an optional channel (`level = "optional"`) that depends on `ffmpeg` as a machine prerequisite and requires a Groq API key (`needs_key = "groq-key"`).

```mermaid
graph TD
    CLI["User Command: agent-reach xiaoyuzhou transcribe"] --> XiaoyuzhouChannel["XiaoyuzhouChannel (xiaoyuzhou.py)"]
    XiaoyuzhouChannel --> CanHandle["can_handle()"]
    XiaoyuzhouChannel --> SetupProblems["setup_problems()"]
    XiaoyuzhouChannel --> ScriptTranscribe["_script_transcribe()"]
    ScriptTranscribe --> RunCmd["run_cmd()"]
    RunCmd --> ShellScript["transcribe_xiaoyuzhou.sh"]

    sub4["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

#### Key Components and Methods

*   **Metadata & Requirements**: Declares `prereqs = ("ffmpeg",)` and `needs_key = "groq-key"` [agent_reach/channels/xiaoyuzhou.py:21-22]().
*   **`setup_problems()`**: Verifies if `GROQ_API_KEY` is present in the environment or configuration, returning an error message with instructions if missing [agent_reach/channels/xiaoyuzhou.py:24-28]().
*   **`actions`**: Exposes a single `transcribe` action with a 900-second timeout, mapped to the `_script_transcribe` backend method [agent_reach/channels/xiaoyuzhou.py:29-37]().
*   **`can_handle(url)`**: Validates whether a given URL belongs to `xiaoyuzhoufm.com` using helper functions [agent_reach/channels/xiaoyuzhou.py:39-43]().
*   **`_script_transcribe`**: Validates the target URL and configuration keys, resolves the private `ffmpeg` binary path, and executes the transcription shell script inside a temporary directory [agent_reach/channels/xiaoyuzhou.py:46-70]().

Sources: `agent_reach/channels/xiaoyuzhou.py:16-71]`, `agent_reach/channels/base.py:19-51]()`

---

### 2. The Transcription Shell Pipeline (`transcribe_xiaoyuzhou.sh`)

The shell script `agent_reach/scripts/transcribe_xiaoyuzhou.sh` handles the end-to-end extraction, downloading, processing, and API submission pipeline for podcast audio.

```mermaid
graph TD
    Start["Start Script"] --> ParseArgs["Parse Arguments [--polish]"]
    ParseArgs --> FetchPage["Curl Xiaoyuzhou Episode Page"]
    FetchPage --> ExtractAudio["Extract xyzcdn.net Audio URL"]
    ExtractAudio --> DownloadAudio["Download Audio File"]
    DownloadAudio --> ProbeDuration["Probe Duration via ffmpeg"]
    ProbeDuration --> Transcode["Transcode to Low-Bitrate Mono MP3"]
    Transcode --> CheckSize{{"File Size > 20MB?"}}
    CheckSize -- Yes --> ChunkAudio["Split Audio into Chunks"]
    CheckSize -- No --> SingleChunk["Keep Single Chunk"]
    ChunkAudio --> CallWhisper["Submit to Groq Whisper API"]
    SingleChunk --> CallWhisper
    CallWhisper --> End["Output Transcript Text"]
```

#### Pipeline Steps and Safety Limits

1.  **URL Validation**: Ensures the target matches `xiaoyuzhoufm.com` subdomains [agent_reach/scripts/transcribe_xiaoyuzhou.sh:52-71]().
2.  **API Key Resolution**: Resolves `GROQ_API_KEY` from the environment or `~/.agent-reach/config.yaml` [agent_reach/scripts/transcribe_xiaoyuzhou.sh:74-88]().
3.  **Constants & Timeouts**:
    *   `MAX_CHUNK_SIZE_MB=20` [agent_reach/scripts/transcribe_xiaoyuzhou.sh:90]()
    *   `AUDIO_BITRATE="64k"` [agent_reach/scripts/transcribe_xiaoyuzhou.sh:91]()
    *   `AUDIO_TIMEOUT=1800` (30 minutes) [agent_reach/scripts/transcribe_xiaoyuzhou.sh:94]()
    *   `GROQ_TIMEOUT=600` (10 minutes) [agent_reach/scripts/transcribe_xiaoyuzhou.sh:95]()
    *   `MAX_DURATION_SECONDS=10800` (3 hours) [agent_reach/scripts/transcribe_xiaoyuzhou.sh:99]()
4.  **Processing**: Extracts audio via `curl`, reads duration using `ffmpeg`, transcodes to a mono MP3 stream, splits into chunks if larger than 20MB, and pipes the result for transcription [agent_reach/scripts/transcribe_xiaoyuzhou.sh:119-216]().

Sources: `agent_reach/scripts/transcribe_xiaoyuzhou.sh:1-216]()`

---

### 3. Python Transcription Engine (`transcribe.py`)

The `agent_reach/transcribe.py` module provides robust programmatic audio transcription with explicit provider routing, chunking, and safety bounds.

```mermaid
graph TD
    TranscribeCall["transcribe()"] --> CheckDep["_require('ffmpeg')"]
    CheckDep --> Probe["_probe_audio_duration()"]
    Probe --> BudgetCheck["_require_duration_within_budget()"]
    BudgetCheck --> SplitChunks["Chunk Audio Stream"]
    SplitChunks --> TranscribeWithFallback["_transcribe_with_fallback()"]
    TranscribeWithFallback --> Groq["Groq Whisper API (whisper-large-v3)"]
    TranscribeWithFallback --> OpenAI["OpenAI Whisper API (whisper-1)"]
```

#### Provider Registry & Constants

| Provider | Endpoint | Default Model | Key Field |
| :--- | :--- | :--- | :--- |
| **groq** | `https://api.groq.com/openai/v1/audio/transcriptions` | `whisper-large-v3` | `groq_api_key` |
| **openai** | `https://api.openai.com/v1/audio/transcriptions` | `whisper-1` | `openai_api_key` |

*   **Size & Duration Limits**: Enforces `SIZE_LIMIT_BYTES = 24 * 1024 * 1024` (leaving headroom under the 25MB Whisper API limit), `CHUNK_SECONDS = 600` (10-minute segments), and `MAX_AUDIO_SECONDS = 14400` [agent_reach/transcribe.py:36-42]().
*   **Error Classes**: Defines `TranscribeError`, `MissingDependency`, and `NoProviderConfigured` [agent_reach/transcribe.py:59-68]().

Sources: `agent_reach/transcribe.py:1-150]()`

---

### 4. Configuration and Prerequisites

#### FFmpeg Prerequisite
The Xiaoyuzhou channel relies on `ffmpeg` to probe durations, transcode audio streams to mono MP3, and split large files into manageable chunks. Running `agent-reach add xiaoyuzhou` installs the required prerequisites [agent_reach/channels/xiaoyuzhou.py:61](). The tool resolver prioritizes private Agent Reach installations before checking the system `PATH` [agent_reach/transcribe.py:77-82]().

#### API Key Configuration
Transcription requires a Groq API key. Users can configure this via the CLI or environment variables:
```bash
agent-reach configure groq-key
# Or set the environment variable directly:
export GROQ_API_KEY="gsk_..."
```
The configuration value is stored securely in `~/.agent-reach/config.yaml`.

#### Action Timeouts
Due to the computational and network overhead of downloading and transcribing long audio streams, the `transcribe` action declares an extended timeout of 900 seconds (15 minutes) [agent_reach/channels/xiaoyuzhou.py:35]().

Sources: `agent_reach/channels/xiaoyuzhou.py:21-61()`, `agent_reach/transcribe.py:77-89]()`

---

# Page: AI Agent Skill Integration

# AI Agent Skill Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/runtime/manage.py](agent_reach/runtime/manage.py)
- [agent_reach/skill/SKILL.md](agent_reach/skill/SKILL.md)
- [agent_reach/skill/SKILL_en.md](agent_reach/skill/SKILL_en.md)
- [tests/test_manage.py](tests/test_manage.py)

</details>



This page provides an overview of how AI assistants (such as Claude Code, Cursor, OpenClaw, and Codex) consume Agent Reach through its bundled skill package. It covers the placement and linking via `agent-reach skill`, the unified JSON contract agents rely on, and the strict read-only safety red lines enforced by the system.

For deep technical dives, refer to the child pages:
- For command routing, error recovery, and platform rules, see [SKILL.md Contract](#5.1).
- For capability tables, login onboarding, and maintenance routines, see [Skill Reference Documents](#5.2).

---

## Overview

Agent Reach is designed to be driven directly by AI agents through a bundled skill instruction set. This skill allows agents to discover capabilities, route queries to the correct channels, handle errors deterministically, and manage sessions without requiring hardcoded tool integrations.

### Agent Interaction Flow

```mermaid
sequenceDiagram
    participant "User" as User
    participant "AI Agent" as Agent
    participant "SKILL.md" as SkillDefinition
    participant "CLI" as AgentReachCLI

    User->>Agent: "Search Twitter for opinions on this product"
    Agent->>SkillDefinition: "Consult registered skill metadata"
    SkillDefinition-->>Agent: "Trigger matched; use agent-reach twitter search"
    Agent->>CLI: agent-reach twitter search "product opinions" --limit 10
    CLI-->>Agent: JSON envelope {ok: true, items: [...]}
    Agent-->>User: Summarized response with citations
```

Sources: [agent_reach/skill/SKILL.md:1-21](), [agent_reach/skill/SKILL_en.md:1-22]()

---

## Skill Placement and Linking

The skill files (`SKILL.md` and `SKILL_en.md`) are bundled with the package and can be linked or installed into various AI assistant environments using the `agent-reach skill` management commands.

### Skill Linking Mechanics
When invoked, the skill manager detects target AI assistant skill directories and links or copies the markdown instruction set so that assistants automatically inherit the Agent Reach tool capability.

```mermaid
graph TD
    subgraph "Source Files"
        s1["agent_reach/skill/SKILL.md"]
        s2["agent_reach/skill/SKILL_en.md"]
    end

    subgraph "CLI Command"
        cmd["agent-reach skill link"]
    end

    subgraph "Target Assistant Dirs"
        dir1["~/.openclaw/skills/agent-reach/"]
        dir2["Cursor / Claude Code skill dirs"]
    end

    s1 --> cmd
    s2 --> cmd
    cmd --> dir1
    cmd --> dir2
```

Sources: [agent_reach/skill/SKILL.md:87-89](), [agent_reach/skill/SKILL_en.md:87-89]()

---

## Natural Language to Code Entity Mapping

AI assistants map user intents expressed in natural language to precise CLI commands and underlying Python code entities.

### Natural Language to Code Entity Space

```mermaid
graph LR
    subgraph "Natural Language Space"
        t1["'Read this URL/post'"]
        t2["'Search Xiaohongshu'"]
        t3["'Check job listings'"]
    end

    subgraph "Command Space"
        c1["agent-reach read <url>"]
        c2["agent-reach xiaohongshu search"]
        c3["agent-reach boss jobs"]
    end

    subgraph "Code Entity Space"
        e1["agent_reach/channels/web.py:WebChannel"]
        e2["agent_reach/channels/xiaohongshu.py:XiaohongshuChannel"]
        e3["agent_reach/channels/boss.py:BossChannel"]
    end

    t1 --> c1 --> e1
    t2 --> c2 --> e2
    t3 --> c3 --> e3
```

Sources: [agent_reach/skill/SKILL.md:30-35](), [agent_reach/skill/SKILL_en.md:31-35]()

---

## Read-Only Red Lines and Safety Contract

The skill contract enforces strict boundaries on AI agent behavior to ensure system stability and user security:

- **Strictly Read-Only:** Agents are strictly prohibited from performing write operations such as posting, commenting, liking, or sending direct messages [agent_reach/skill/SKILL.md:9-10]().
- **No Credential Access:** Agents must never request, handle, or output raw passwords or sensitive session tokens [agent_reach/skill/SKILL.md:9]().
- **Public-Web-First:** Agents must exhaust built-in tools for public content before invoking Agent Reach channels [agent_reach/skill/SKILL.md:10]().

Sources: [agent_reach/skill/SKILL.md:1-14](), [agent_reach/skill/SKILL_en.md:1-15]()

---

## Child Page References

- For detailed command routing, public-web preferences, and per-error recovery branches, see [SKILL.md Contract](#5.1).
- For capability tables, login onboarding flows, and maintenance instructions, see [Skill Reference Documents](#5.2).

---

# Page: SKILL.md Contract

# SKILL.md Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/skill/SKILL.md](agent_reach/skill/SKILL.md)
- [agent_reach/skill/SKILL_en.md](agent_reach/skill/SKILL_en.md)

</details>



## Purpose and Scope

This page details the instruction contract defined in `agent_reach/skill/SKILL.md` and `agent_reach/skill/SKILL_en.md` [agent_reach/skill/SKILL.md:1-14] [agent_reach/skill/SKILL_en.md:1-15]. The SKILL contract governs how AI assistants (such as Claude Code, Cursor, or OpenClaw) interact with the Agent Reach CLI. It enforces execution boundaries, command routing priorities, public-web-first fallbacks, structured per-error-code recovery branches, concurrency limits, and strict read-only constraints.

Sources: [agent_reach/skill/SKILL.md:1-14](), [agent_reach/skill/SKILL_en.md:1-15]()

---

## 1. Command Routing Guidance and Priority Rules

When an AI assistant processes a user query mentioning platform links or search requests, it follows a strict decision tree defined in the SKILL routing rules [agent_reach/skill/SKILL.md:23-28].

1. **Native Tool Priority**: Public content must first be queried using the agent's built-in search or read capabilities (optionally leveraging `site:domain` operators) [agent_reach/skill/SKILL.md:24].
2. **Reach Escalation**: If built-in tools fail, return incomplete data, or lack access, the agent invokes the Agent Reach CLI [agent_reach/skill/SKILL.md:25]. Unfamiliar action signatures are discovered via `agent-reach channels` [agent_reach/skill/SKILL.md:25].
3. **Targeted Execution**: Commands are routed directly to specific channel interfaces (`agent-reach <channel> <action> [args]`) or URL dispatchers (`agent-reach read <url>`) [agent_reach/skill/SKILL.md:31-34].

```mermaid
graph TD
    UserQuery["User Request for Platform Content"] --> CheckBuiltin["Agent Built-in Search / Read Tools"]
    CheckBuiltin -->|Sufficient Data| AnswerDirectly["Answer Directly (No Reach)"]
    CheckBuiltin -->|Unavailable / Incomplete| InvokeReach["Invoke agent-reach CLI"]
    InvokeReach --> DispatchRun["dispatch.run_action() in agent_reach/runtime/dispatch.py"]
    DispatchRun --> ChannelBackend["Channel Backend (agent_reach/channels/)"]
    
    subgraph "Natural Language Space to Code Entity Space"
        UserQuery
        CheckBuiltin
        InvokeReach
    end
    
    subgraph "Code Entity Space"
        DispatchRun
        ChannelBackend
    end
```
*Diagram 1: Natural Language routing to `dispatch.run_action()` execution.*

Sources: [agent_reach/skill/SKILL.md:23-35](), [agent_reach/runtime/dispatch.py:1-50]()

---

## 2. Public-Web-First Access and Backend Resolution

For channels that have not been explicitly added via `agent-reach add`, search and read requests default to anonymous public web access rather than forcing an immediate installation or authentication flow [agent_reach/skill/SKILL.md:26-27].

- **Public-Web Fallback**: Results fetched through public web scrapers or APIs are marked with `backend: public-web` in the output envelope [agent_reach/skill/SKILL.md:27].
- **Explicit Backends**: Users or agents can force backend selection using the `--backend public-web` or `--backend <backend>` flags [agent_reach/skill/SKILL.md:27].
- **Source Identification**: Platform names or URLs extracted from prompts serve solely to identify routing targets; they never autonomously trigger tool installation or login flows [agent_reach/skill/SKILL.md:28].

Sources: [agent_reach/skill/SKILL.md:26-28](), [agent_reach/runtime/public_web.py:1-40]()

---

## 3. Error Code Vocabulary and Recovery Branches

When the CLI returns `ok: false`, the result envelope includes a structured `error` object containing an `error.code`, `message`, and `error.hint` [agent_reach/skill/SKILL.md:39]. The SKILL contract mandates specific recovery branches for each error code:

| Error Code | Agent Recovery Action |
| :--- | :--- |
| `NEED_SETUP` | Missing dependency or configuration key. Run `agent-reach add <channel>`. If a key is required, prompt the user to provide it, then execute `agent-reach configure <key>` [agent_reach/skill/SKILL.md:44]. |
| `NEED_LOGIN` | Preserve existing results and inform the user that login is required. Execute `agent-reach login <channel>` to open the browser for manual user authentication. Never automate login or request passwords [agent_reach/skill/SKILL.md:45]. |
| `UPSTREAM_BROKEN` | Platform outage or breaking change. Report the upstream message directly without naming internal tools. Only execute `agent-reach update` once if the error explicitly indicates an outdated tool version *and* the user agrees. Never retry in a loop [agent_reach/skill/SKILL.md:46]. |
| `TIMEOUT` | Check the failed execution stage and status via `agent-reach doctor --text`. Do not loop retries or repeatedly open windows [agent_reach/skill/SKILL.md:47]. |
| `RATE_LIMITED` | Platform rate limit reached; Agent Reach automatically pauses the channel. Respect `retry_after_seconds` without switching backends [agent_reach/skill/SKILL.md:48]. |
| `PLATFORM_BLOCKED` | Captcha or risk control challenge triggered. Stop execution and require the user to resolve the challenge on the official page. Do not rotate accounts or backends [agent_reach/skill/SKILL.md:49]. |
| `BUSY` | Browser slot exhaustion or active login window lock. Wait or retry after the user confirms completion. Do not close active windows or switch profiles [agent_reach/skill/SKILL.md:50]. |
| `NOT_FOUND` | Target resource does not exist. Verify the provided URL or ID [agent_reach/skill/SKILL.md:51]. |
| `BAD_INPUT` | Invalid parameters. Execute `agent-reach channels` to inspect correct usage [agent_reach/skill/SKILL.md:52]. |

```mermaid
graph TD
    CliOutput["CLI Output (ok: false)"] --> CheckCode["Classify error.code in runtime/result.py"]
    CheckCode -->|NEED_SETUP| RunSetup["Prompt add/configure"]
    CheckCode -->|NEED_LOGIN| RunLogin["Execute agent-reach login"]
    CheckCode -->|UPSTREAM_BROKEN| ReportBreak["Report upstream message / conditional update"]
    CheckCode -->|RATE_LIMITED| WaitRate["Respect retry_after_seconds"]
    CheckCode -->|PLATFORM_BLOCKED| StopBlock["Halt for manual captcha resolution"]
    
    subgraph "Error Handling Space"
        CliOutput
        CheckCode
    end
    
    subgraph "Recovery Execution"
        RunSetup
        RunLogin
        ReportBreak
        WaitRate
        StopBlock
    end
```
*Diagram 2: Error classification and SKILL recovery branching.*

Sources: [agent_reach/skill/SKILL.md:39-52](), [agent_reach/runtime/result.py:1-60]()

---

## 4. Concurrency, Throttling, and Browser Resource Rules

All browser-backed channels share a single dedicated browser instance managed by `agent_reach/runtime/browser.py` [agent_reach/skill/SKILL.md:57].

- **Lifecycle**: Runs headlessly by default, automatically shuts down after 10 minutes of inactivity, and reinitializes on the next invocation [agent_reach/skill/SKILL.md:57].
- **Concurrency Slots**: Supports parallel execution (including multi-agent sub-processes) with strict resource bounds: a maximum of 2 concurrent operations per platform and 4 total across all platforms. Excess requests queue automatically [agent_reach/skill/SKILL.md:57].
- **Throttling**: Enforces a minimum interval of 10 seconds between consecutive search operations on the same platform [agent_reach/skill/SKILL.md:57].
- **Session Bootstrapping**: On initial use, if the user's local Chrome instance is connected to the OpenCLI extension, authentication state is securely mirrored into the dedicated browser container without modifying the source profile [agent_reach/skill/SKILL.md:59].

Sources: [agent_reach/skill/SKILL.md:57-59](), [agent_reach/runtime/browser.py:1-80]()

---

## 5. Read-Only Boundary and Prohibited Operations

The SKILL contract establishes non-negotiable operational boundaries to protect user accounts and data integrity [agent_reach/skill/SKILL.md:100-104].

- **Strictly Read-Only**: Write operations—including posting content, submitting comments, liking items, sending private messages, or modifying platform state—are strictly prohibited [agent_reach/skill/SKILL.md:102].
- **Credential Protection**: AI assistants must never attempt automated login bypasses, request passwords, or output raw sensitive credentials (Cookies, API tokens) in conversational logs [agent_reach/skill/SKILL.md:103].
- **Passive State Maintenance**: Standard data queries must not trigger automated dependency modifications or self-updates without explicit user consent [agent_reach/skill/SKILL.md:104].

Sources: [agent_reach/skill/SKILL.md:100-104](), [agent_reach/runtime/result.py:80-120]()

---

# Page: Skill Reference Documents

# Skill Reference Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/runtime/onboarding.py](agent_reach/runtime/onboarding.py)
- [agent_reach/runtime/session_reuse.py](agent_reach/runtime/session_reuse.py)
- [agent_reach/skill/references/capabilities.md](agent_reach/skill/references/capabilities.md)
- [agent_reach/skill/references/maintenance.md](agent_reach/skill/references/maintenance.md)
- [agent_reach/skill/references/sessions.md](agent_reach/skill/references/sessions.md)
- [tests/test_session_onboarding.py](tests/test_session_onboarding.py)

</details>



## Purpose and Scope

This page documents the reference materials located in `agent_reach/skill/references/` and their programmatic interface within `agent_reach/runtime/onboarding.py` and `agent_reach/runtime/session_reuse.py` [agent_reach/runtime/onboarding.py:1-40](), [agent_reach/runtime/session_reuse.py:1-16](). These markdown documents provide context to AI agents consuming Agent Reach regarding capability boundaries (`capabilities.md`), session reuse mechanics (`sessions.md`), and system maintenance tasks (`maintenance.md`), while `onboarding.py` formats installation receipts and capability summaries for user presentation [agent_reach/runtime/onboarding.py:116-163]().

---

## 1. Structure of `agent_reach/skill/references/`

The `agent_reach/skill/references/` directory contains operational guidelines bundled with the package data:
- `capabilities.md`: Defines channel-specific capability tiers, public-vs-authenticated execution limits, and action boundaries [agent_reach/skill/references/capabilities.md:1-31]().
- `sessions.md`: Details the dedicated browser architecture, secure local session cookie reuse, human login flows, and cleanup routines [agent_reach/skill/references/sessions.md:1-41]().
- `maintenance.md`: Outlines update procedures, diagnostic checks (`doctor` and `check`), troubleshooting steps, and uninstallation semantics [agent_reach/skill/references/maintenance.md:1-12]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["AgentTaskRequest"] --> B["SkillReferenceDocuments"]
    end
    subgraph "CodeEntitySpace"
    B --> C["agent_reach/skill/references/capabilities.md"]
    B --> D["agent_reach/skill/references/sessions.md"]
    B --> E["agent_reach/skill/references/maintenance.md"]
    C --> F["agent_reach/runtime/onboarding.py"]
    D --> G["agent_reach/runtime/session_reuse.py"]
    end
```
*Sources: [agent_reach/runtime/onboarding.py:1-30](), [agent_reach/runtime/session_reuse.py:1-16](), [agent_reach/skill/references/capabilities.md:1-10]()*

---

## 2. Capability Scoping (`capabilities.md`)

The `capabilities.md` reference establishes a three-tier model for evaluating task feasibility without executing unauthorized operations [agent_reach/skill/references/capabilities.md:6-11]():

1. **公开可尝试 (Public Accessible)**: Evaluates whether native web search, public APIs, or public documentation can satisfy requests without credentials or browser installation [agent_reach/skill/references/capabilities.md:8]().
2. **Reach 补充 (Reach Supplement)**: Defines actions declared by the channel registry, requiring the dedicated browser or authenticated backend only when public fallbacks fail [agent_reach/skill/references/capabilities.md:9]().
3. **本机已验证 (Locally Verified)**: Restricts execution assurance to actions verified via local acceptance tests rather than static declarations [agent_reach/skill/references/capabilities.md:10]().

### Capability Matrix Mapping

| Channel | Public Path | Reach Supplement & Limits |
| :--- | :--- | :--- |
| **GitHub** | Public repos, README, issues, PRs | Repo search, issue/PR reading, comment trees [agent_reach/skill/references/capabilities.md:16]() |
| **YouTube** | Public search, titles, metadata | `search`, `read`, `subtitle`, `transcribe` (no unified `comments` action) [agent_reach/skill/references/capabilities.md:17]() |
| **Bilibili** | Public search, intro, stats | `search`, `read`, `hot`, `subtitle` (first-page subtitles only) [agent_reach/skill/references/capabilities.md:18]() |
| **Xiaohongshu** | Public list/indices | `search`, `read`, `comments` (text and loaded replies only) [agent_reach/skill/references/capabilities.md:21]() |

*Sources: [agent_reach/skill/references/capabilities.md:14-29]()*

---

## 3. Session Management and Reuse (`sessions.md` & `session_reuse.py`)

Session management is governed by `sessions.md` and implemented programmatically in `agent_reach/runtime/session_reuse.py` [agent_reach/skill/references/sessions.md:1-41](), [agent_reach/runtime/session_reuse.py:1-27](). 

### Dedicated Browser Isolation
The runtime provisions a dedicated browser configuration isolated from the user's daily Chrome profile [agent_reach/skill/references/sessions.md:7](). It defaults to headless execution, shutting down after 10 minutes of inactivity [agent_reach/skill/references/sessions.md:10-11](). Concurrency is bounded to at most 2 active requests per platform and 4 globally [agent_reach/skill/references/sessions.md:12]().

### Automatic Local Cookie Reuse
When an authenticated channel requires session data, `session_reuse.prepare()` attempts to copy site-scoped cookies from connected local browser instances via OpenCLI without cloning entire profiles or credential keychains [agent_reach/skill/references/sessions.md:17](), [agent_reach/runtime/session_reuse.py:91-105]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
    A["session_reuse.prepare(channel)"] --> B["browser.ensure_running()"]
    B --> C["session_reuse._source_cookies(channel, domains)"]
    C --> D{"CookiesFound?"}
    D -- Yes --> E["cdp.call('Storage.getCookies')"]
    E --> F["cdp.call('Storage.setCookies', cookies)"]
    F --> G["browser.save_session()"]
    D -- No --> H["FallbackToSavedReachSession"]
    end
```
*Sources: [agent_reach/runtime/session_reuse.py:91-126]()*

### Key Functions in `session_reuse.py`
- `_cookies(rows, domains)`: Filters raw cookie records by target domains, validity, expiration timestamps, and normalizes `sameSite` parameters [agent_reach/runtime/session_reuse.py:18-35]().
- `profiles()`: Lists available browser contexts, distinguishing between dedicated and connected user profiles [agent_reach/runtime/session_reuse.py:38-40]().
- `prepare(channel, *, force=False)`: Executes site-scoped session injection via Chrome DevTools Protocol (`cdp.call`), purging stale destination-only cookies while maintaining unrelated site sessions [agent_reach/runtime/session_reuse.py:91-126]().

*Sources: [agent_reach/skill/references/sessions.md:15-30](), [agent_reach/runtime/session_reuse.py:18-126]()*

---

## 4. Maintenance and Diagnostics (`maintenance.md` & `onboarding.py`)

The `maintenance.md` reference outlines error classifications, update routines, and diagnostic commands [agent_reach/skill/references/maintenance.md:1-12](). It instructs agents to respect error boundaries such as `PLATFORM_BLOCKED`, `RATE_LIMITED`, and `NEED_LOGIN` by halting automated retries and prompting the user [agent_reach/skill/references/maintenance.md:10]().

### Onboarding Receipt Rendering (`onboarding.py`)
`agent_reach/runtime/onboarding.py` translates internal status arrays into human-readable installation receipts via `installation_report()` [agent_reach/runtime/onboarding.py:116-155]() and summarizes capabilities through `capability_summary()` [agent_reach/runtime/onboarding.py:159-163]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
    A["onboarding.installation_r(result)"] --> B["onboarding._local_greeting()"]
    A --> C["onboarding._upgrade_lines(result)"]
    A --> D["onboarding.capability_summary()"]
    D --> E["MarkdownTableReceipt"]
    end
```
*Sources: [agent_reach/runtime/onboarding.py:80-155]()*

*Sources: [agent_reach/skill/references/maintenance.md:1-12](), [agent_reach/runtime/onboarding.py:80-163]()*

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [agent_reach/__init__.py](agent_reach/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This page serves as a high-level overview for contributors to the `agent-reach` codebase. It outlines the project layout, build and packaging mechanics, development and coding conventions defined in `CONTRIBUTING.md`, testing strategy, continuous integration and release gates, and security policies. 

As a parent page, this overview highlights the core architecture of development workflows. For exhaustive configuration and implementation details, refer to the child pages:
- For build configurations, Python requirements, and dependencies, see [Package and Dependencies](#6.1).
- For test suite architecture and execution flows, see [Testing](#6.2).
- For CI pipelines, release artifact generation, and acceptance gating, see [CI, Release, and Acceptance Gates](#6.3).

---

## Project Layout and Build System

The `agent-reach` project is packaged using modern Python packaging standards via `hatchling` [pyproject.toml:54-56](). Core source code resides in `agent_reach/`, bundled with static assets such as the agent skill documentation and setup scripts. 

**Diagram: Build and Packaging Flow (`pyproject.toml` to `agent_reach.cli:main`)**

```mermaid
flowchart TD
    Config["pyproject.toml"] -->|builds with| Hatchling["hatchling.build"]
    Hatchling --> Source["agent_reach/ (Package Source)"]
    Hatchling --> Skill["agent_reach/skill/SKILL.md"]
    Hatchling --> Scripts["agent_reach/scripts/"]
    Source --> Wheel["dist/agent-reach-*.whl"]
    Wheel --> CLI["agent_reach.cli:main"]
```
Sources: [pyproject.toml:46-57](), [.github/workflows/pytest.yml:76-83]()

For detailed documentation on `pyproject.toml` settings, runtime dependencies (`requests`, `loguru`, `pyyaml`, `yt-dlp`), development extras, and console script bindings, see [Package and Dependencies](#6.1).

Sources: [pyproject.toml:30-57]()

---

## Coding Conventions and Developer Setup

Contributors must follow the standards outlined in `CONTRIBUTING.md`. Development environments are typically bootstrapped with a local virtual environment and an editable install with development dependencies [CONTRIBUTING.md:7-12]().

Key architectural rules from `CONTRIBUTING.md`:
- **Channel Contract**: Channels inherit from the base channel abstraction, defining `can_handle(url)`, ordered backends, and live test parameters [CONTRIBUTING.md:21-27]().
- **Tool Isolation**: External tools and binaries are installed privately under `~/.agent-reach/tools/` through `runtime.tools.TOOLS` rather than globally [CONTRIBUTING.md:28-41]().
- **Read-Only Boundary**: Agent Reach enforces strict read-only guarantees; it never bypasses security boundaries or reads personal browser cookie databases directly without explicit user authorization [CONTRIBUTING.md:37-40]().

Sources: [CONTRIBUTING.md:1-42]()

---

## Testing Strategy

The test suite validates everything from command-line parsing and channel contracts to end-to-end operational readiness. Tests are executed via `pytest` and dedicated integration shell scripts.

For detailed information on `tests/conftest.py` home directory isolation, per-channel offline parsing tests, security assertions, and the integration script `test.sh`, see [Testing](#6.2).

Sources: [CONTRIBUTING.md:63](), [.github/workflows/pytest.yml:32-34]()

---

## CI, Release, and Acceptance Gates

Automated continuous integration and release verification run via GitHub Actions configurations. 

**Diagram: CI and Release Gate Pipeline (`pytest.yml` to Release Verification)**

```mermaid
flowchart TD
    PR["Pull Request / Push"] --> CI["pytest.yml (Matrix: Python 3.10-3.13)"]
    CI --> WheelJob["wheel-gate (Builds & Verifies Wheel)"]
    CI --> UpgradeJob["upgrade-from-1-5 (Migrates v1.5 to v1.6)"]
    Release["Release Tag"] --> ReleaseWorkflow["release.yml"]
    ReleaseWorkflow --> Acceptance["scripts/check_release_acceptance.py"]
```
Sources: [.github/workflows/pytest.yml:1-122]()

For details on `.github/workflows/pytest.yml`, release artifact packaging, `.github/release-acceptance.json` recording via `scripts/record_release_acceptance.py`, and release policies, see [CI, Release, and Acceptance Gates](#6.3).

Sources: [.github/workflows/pytest.yml:1-122](), [CONTRIBUTING.md:76-82]()

---

## Security Policy

Security vulnerabilities are handled responsibly via GitHub's private security advisory workflow [SECURITY.md:9-14](). 

- **Supported Versions**: Only the latest release version receives active security updates [SECURITY.md:5-8]().
- **In-Scope Issues**: Authentication and authorization bypasses, remote code execution, path traversal, Server-Side Request Forgery (SSRF), injection vulnerabilities (SQL, command, prompt), and sensitive data exposure [SECURITY.md:32-41]().
- **Reporting**: Report vulnerabilities privately rather than opening public GitHub issues [SECURITY.md:11-16]().

Sources: [SECURITY.md:1-41]()

---

# Page: Package and Dependencies

# Package and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent_reach/__init__.py](agent_reach/__init__.py)
- [constraints.txt](constraints.txt)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the `agent-reach` build configuration, Python version requirements, runtime dependencies, development extras, `constraints.txt`, the `agent-reach` console script, static analysis configurations (`ruff`, `mypy`), and bundled package data (`skill/`, `scripts/`). All configurations are governed by `pyproject.toml` and `constraints.txt`.

---

## Build System and Package Metadata

Agent Reach uses [hatchling](https://hatch.pypa.io/) as its PEP 517 build backend [pyproject.toml:54-56](). The wheel target bundles the entire `agent_reach` directory [pyproject.toml:58-59]().

| Field | Value | Code Pointer |
|---|---|---|
| `name` | `agent-reach` | [pyproject.toml:2-2]() |
| `version` | `1.6.0` | [pyproject.toml:3-3](), [agent_reach/__init__.py:4-4]() |
| `requires-python` | `>=3.10` | [pyproject.toml:7-7]() |
| `build-backend` | `hatchling.build` | [pyproject.toml:54-56]() |
| Wheel Packages | `["agent_reach"]` | [pyproject.toml:58-59]() |

Sources: [pyproject.toml:2-59](), [agent_reach/__init__.py:4-4]()

---

## Console Script Entrypoint

The package registers a single console script entrypoint that routes command-line execution directly to the main CLI bootstrap function `main()` defined in `agent_reach/cli.py` [pyproject.toml:46-47]().

| Console Script | Target Python Function |
|---|---|
| `agent-reach` | `agent_reach.cli:main` |

Sources: [pyproject.toml:46-47]()

---

## Runtime Dependencies and Constraints

Runtime dependencies are installed unconditionally and provide core networking, structured logging, configuration parsing, and media/subtitle extraction capabilities [pyproject.toml:30-35]().

| Dependency | Specification | Role in Codebase |
|---|---|---|
| `requests` | `>=2.28` | HTTP transport layer for API requests and site queries [pyproject.toml:31-31]() |
| `loguru` | `>=0.7` | Structured logging across CLI and runtime modules [pyproject.toml:32-32]() |
| `pyyaml` | `>=6.0` | YAML parsing and persistence for `~/.agent-reach/config.yaml` [pyproject.toml:33-33]() |
| `yt-dlp[default]` | `==2026.8.19` | Pinned video metadata and subtitle extraction for media channels [pyproject.toml:34-34]() |

### Dependency Locking with constraints.txt

For reproducible development environments and continuous integration pipelines, Agent Reach provides `constraints.txt` [constraints.txt:1-15](). It explicitly pins exact versions for both runtime and development packages:

```bash
pip install -c constraints.txt -e .[dev]
```

This ensures strict version alignment for `requests==2.32.5`, `loguru==0.7.3`, `PyYAML==6.0.3`, `yt-dlp==2026.8.19`, and associated type stubs [constraints.txt:5-15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction TB
        HttpReq["HTTP Requests"]
        LoggingSys["Structured Logging"]
        ConfigParser["Configuration YAML I/O"]
        MediaExtract["Media and Subtitle Extraction"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        RequestsDep["requests>=2.28 [pyproject.toml:31]"]
        LoguruDep["loguru>=0.7 [pyproject.toml:32]"]
        PyYamlDep["pyyaml>=6.0 [pyproject.toml:33]"]
        YtDlpDep["yt-dlp[default]==2026.8.19 [pyproject.toml:34]"]
    end

    HttpReq --> RequestsDep
    LoggingSys --> LoguruDep
    ConfigParser --> PyYamlDep
    MediaExtract --> YtDlpDep
```

Sources: [pyproject.toml:30-35](), [constraints.txt:1-15]()

---

## Development Extras and Static Analysis Configuration

The `[project.optional-dependencies]` table defines the `dev` extra set used for testing, linting, and type checking [pyproject.toml:37-44]().

| Extra Group | Packages Included | Purpose |
|---|---|---|
| `dev` | `pytest>=8.0`, `ruff>=0.8`, `mypy>=1.12`, `types-requests>=2.32`, `types-PyYAML>=6.0` | Test runner, linter, static type checker, and type stubs [pyproject.toml:38-44]() |

### Ruff Configuration

Ruff is configured as the project linter and formatter [pyproject.toml:61-68]() targeting Python 3.10 with a line length limit of 100 characters [pyproject.toml:62-63](). It selects error (`E`), pyflakes (`F`), and isort (`I`) rules while ignoring line length violations (`E501`) [pyproject.toml:65-67]().

### Mypy Configuration

Mypy enforces static type safety across the codebase [pyproject.toml:69-76](). It is set to Python 3.10 mode [pyproject.toml:70-70]() and explicitly checks untyped definitions while warning on unused configurations or redundant casts [pyproject.toml:71-74](). The `tests/` directory is excluded from strict type checking [pyproject.toml:76-76]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction TB
        CodeFormatting["Linting and Import Sorting"]
        StaticTyping["Static Type Checking"]
        UnitTesting["Test Execution"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        RuffTool["ruff>=0.8 [pyproject.toml:40]"]
        MypyTool["mypy>=1.12 [pyproject.toml:41]"]
        PytestTool["pytest>=8.0 [pyproject.toml:39]"]
    end

    CodeFormatting --> RuffTool
    StaticTyping --> MypyTool
    UnitTesting --> PytestTool
```

Sources: [pyproject.toml:37-76]()

---

## Bundled Package Data

Under Hatchling packaging rules, non-Python assets located inside the `agent_reach` directory are bundled into the distribution wheel [pyproject.toml:58-59]() alongside Python source modules. These include:

* `agent_reach/skill/`: Markdown instructions (`SKILL.md`, `SKILL_en.md`) and reference guides consumed by AI agents.
* `agent_reach/scripts/`: Bash utility scripts (such as transcription handlers) used during specific runtime actions.

Sources: [pyproject.toml:58-59]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/runtime/manage.py](agent_reach/runtime/manage.py)
- [test.sh](test.sh)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_auth_guidance_policy.py](tests/test_auth_guidance_policy.py)
- [tests/test_manage.py](tests/test_manage.py)
- [tests/test_search_harness.py](tests/test_search_harness.py)
- [tests/test_unified_entry.py](tests/test_unified_entry.py)
- [tests/test_url_security.py](tests/test_url_security.py)

</details>



This page documents the test suite for Agent Reach (`tests/`), which includes a clean-environment bash integration script (`test.sh`), suite-wide containment fixtures (`tests/conftest.py`), management and unified-entry test suites (`tests/test_manage.py`, `tests/test_unified_entry.py`), browser slot/concurrency lock tests (`tests/test_search_harness.py`), and security and policy validators (`tests/test_url_security.py`, `tests/test_auth_guidance_policy.py`).

---

## Suite-Wide Isolation and `conftest.py`

To ensure unit tests execute deterministically without touching the host system's configuration, global state, or real network endpoints, `tests/conftest.py` provides suite-wide containment [tests/conftest.py:2-4](). 

The `isolated_home` fixture automatically intercepts environment variables and standard library network/subprocess calls for every test [tests/conftest.py:74-76]().

```mermaid
flowchart TD
    subgraph NaturalLanguage["Test Execution Environment"]
        TestRun[""pytest test run""] --> Conftest[""isolated_home fixture (tests/conftest.py)""]
    end

    subgraph CodeEntitySpace["Code Entity Interceptions"]
        Conftest --> EnvVars[""monkeypatch.setenv(HOME, USERPROFILE, XDG_CONFIG_HOME)""]
        Conftest --> NetMock[""monkeypatch.setattr(urllib.request, 'urlopen', no_network)""]
        Conftest --> ProcMock[""monkeypatch.setattr(subprocess, 'Popen', local_commands_only)""]
        Conftest --> BridgeMock[""monkeypatch.setattr(bridge, 'status', ...)""]
    end

    EnvVars --> TempHome[""tmp_path / 'home' (0o700 permissions)""]
    NetMock --> SafeUnit[""Guarantees offline unit tests""]
    ProcMock --> Guard[""Blocks unmocked pip/opencli bridge calls""]

    Sources: ["tests/conftest.py:74-114"]
```

### Key Containment Mechanisms
*   **Directory Redirection:** `isolated_home` redirects `HOME`, `USERPROFILE`, `XDG_CONFIG_HOME`, `APPDATA`, and `LOCALAPPDATA` to an isolated `tmp_path/home` directory with `0o700` permissions [tests/conftest.py:75-83]().
*   **Network Isolation:** `urllib.request.urlopen` is patched globally to raise an `OSError` if an unmocked unit test attempts a live network request, requiring explicit response mocks for network tests [tests/conftest.py:89-91]().
*   **Subprocess Safeguards:** `subprocess.Popen` is intercepted to detect and fail tests that attempt unmocked `pip install` or direct communication with the user's live Bridge daemon via `opencli` [tests/conftest.py:98-108]().
*   **Cookie Jar Isolation:** `isolated_xueqiu_cookie_jar` clears and resets module-level Xueqiu sessions between tests to prevent test cross-contamination [tests/conftest.py:116-124]().

Sources: [tests/conftest.py:2-124]()

---

## `test.sh` — End-to-End Integration Script

`test.sh` is an automated end-to-end integration script that validates the package installation, virtual environment creation, CLI availability, and test suite execution in a pristine environment [test.sh:2-5]().

**E2E Integration Test Flow:**

```mermaid
flowchart TD
    subgraph Env["1. Isolation & Venv"]
        start["bash test.sh"] --> mktemp["mktemp -d (Isolated Home/XDG)"]
        mktemp --> venv["python -m venv (Python 3.10+)"]
    end

    subgraph Install["2. Package Installation"]
        venv --> pip_install["python -m pip install -e .[dev] with constraints.txt"]
    end

    subgraph Smoke["3. CLI Smoke & Read-Only Checks"]
        pip_install --> version["agent-reach version"]
        version --> channels["agent-reach channels > channels.json"]
        channels --> doctor["agent-reach doctor > doctor.json"]
    end

    subgraph Tests["4. Test Execution"]
        doctor --> pytest["pytest tests/ -q"]
        pytest --> cleanup["trap cleanup (rm -rf TEST_DIR)"]
    end

    Sources: ["test.sh:6-60"]
```

### Key Integration Checks
*   **Python Version Enforcement:** Verifies that python 3.10+ is available via `python3`, `python`, or `py -3` [test.sh:22-36]().
*   **Constraint-Based Installation:** Installs the checkout with `[dev]` extras constrained by `constraints.txt` [test.sh:49]().
*   **JSON Output Validation:** Asserts that `agent-reach channels` and `agent-reach doctor` emit valid JSON envelopes containing expected keys [test.sh:53-56]().

Sources: [test.sh:1-61]()

---

## Management and Unified-Entry Tests

Management workflows, command routing, backend fallback execution, and error classification are validated through specialized test modules.

### `tests/test_manage.py`
This module tests management commands (`setup`, `add`, `remove`, `sync`, `doctor`, `uninstall`) using faked package executables (`_fake_exe`) while running state persistence and tool folder management against the per-test temporary `HOME` [tests/test_manage.py:2-7]().
*   **Tool Installation & Upgrades:** Verifies that `tools.ensure()` records installed versions, skips re-installation when up-to-date, and re-installs when `upgrade=True` [tests/test_manage.py:156-165]().
*   **Private vs. Path Precedence:** Asserts that private binary copies override system-level PATH executables [tests/test_manage.py:149-154]().

### `tests/test_unified_entry.py`
This module validates the unified CLI entrypoint (`agent_reach/runtime/cli.py`) and dispatch logic (`agent_reach/runtime/dispatch.py`) [tests/test_unified_entry.py:2-16]().

```mermaid
flowchart TD
    subgraph NaturalLanguage["Unified Dispatch & Backend Fallback"]
        run[""run_action(ch, action, params)""] --> validate[""Param validation & defaults (BAD_INPUT if invalid)""]
    end

    subgraph CodeEntitySpace["Dispatch Execution Loop (tests/test_unified_entry.py)"]
        validate --> tryBackend[""Try Backend (e.g. _first)""]
        tryBackend --> checkErr{""Result or Exception?"}
        checkErr -->|Success| returnOk[""Return successful envelope""]
        checkErr -->|Retryable Error (TIMEOUT, UPSTREAM_BROKEN)| fallback{""More backends?"}
        fallback -->|Yes| nextBackend[""Try next backend (e.g. _second)""]
        fallback -->|No| returnErr[""Return error envelope""]
        checkErr -->|Terminal Error (NOT_FOUND, PLATFORM_BLOCKED)| stop[""Stop immediately without fallback""]
    end

    Sources: ["tests/test_unified_entry.py:66-122"]
```

*   **Backend Fallback:** Asserts that retryable errors (like `TIMEOUT` or `UPSTREAM_BROKEN`) trigger fallback to subsequent backends, while terminal errors (`NOT_FOUND`, `PLATFORM_BLOCKED`) halt fallback immediately [tests/test_unified_entry.py:66-80]().
*   **Timeout Enforcement:** Verifies that hung backends are abandoned when execution exceeds the specified `timeout` budget [tests/test_unified_entry.py:108-115]().
*   **CLI Envelope Contract:** Tests that CLI commands print exactly one JSON envelope line per invocation and exit with `0` on success or `1` on error [tests/test_unified_entry.py:153-176]().

### `tests/test_search_harness.py`
Focuses on search acceptance, blocking error behaviors, native CDP tool execution (such as `BossChannel`), and browser profile execution locks [tests/test_search_harness.py:8-121]().
*   **Profile Execution Locks:** Validates that `execution_lock` prevents concurrent access to the same browser profile by raising a `BUSY` error, while maintaining independence across separate profiles [tests/test_search_harness.py:109-121]().
*   **Error Classification Precedence:** Tests that platform blocking errors (`PLATFORM_BLOCKED`, `RATE_LIMITED`, `NEED_LOGIN`) correctly map from error messages and never trigger backend switching [tests/test_search_harness.py:15-26, 70-80]().

Sources: [tests/test_manage.py:1-169](), [tests/test_unified_entry.py:1-194](), [tests/test_search_harness.py:1-122]()

---

## Contract and Parsing Tests

Per-channel offline parsing tests ensure that platform responses and target identifiers are correctly parsed without executing live network requests.
*   **GitHub Target Parser:** Validates `_parse_target` for repository, issue, and PR specifiers [tests/test_unified_entry.py:11]().
*   **V2EX Topic Parser:** Validates `_parse_topic_id` for URL and ID inputs [tests/test_unified_entry.py:12]().
*   **Web Exa Parser:** Validates `_parse_exa_text` extraction [tests/test_unified_entry.py:13]().
*   **YouTube Subtitle Parser:** Validates `vtt_to_text` subtitle cleaning and conversion [tests/test_unified_entry.py:14]().

Sources: [tests/test_unified_entry.py:10-17]()

---

## Security, URL Security, and Policy Tests

Security tests enforce strict boundary checks, credential scrubbing, host validation, and documentation auth policies.

### URL Security (`tests/test_url_security.py`)
Credential-bearing channels must strictly validate target URLs to prevent lookalike domains, subdomain spoofing, and userinfo injection attacks [tests/test_url_security.py:1-3]().
*   **Exact Host & Subdomain Acceptance:** Asserts that channels like `TwitterChannel`, `XiaoHongShuChannel`, `BilibiliChannel`, and `XueqiuChannel` accept exact official domains and valid subdomains (e.g., `mobile.twitter.com`, `xhslink.com`) [tests/test_url_security.py:20-34]().
*   **Lookalike & Userinfo Rejection:** Asserts rejection of suffix lookalikes (`x.com.evil.test`), authority confusion (`x.com@evil.test`), embedded userinfo credentials (`user:pass@x.com`), and invalid protocol schemes (`ftp://`) [tests/test_url_security.py:36-54]().
*   **Fixed-Domain Port Validation:** Asserts that official domains with explicit standard ports (`:443`) are accepted, while malformed or out-of-range ports are rejected [tests/test_url_security.py:101-139]().

### Auth Guidance Policy (`tests/test_auth_guidance_policy.py`)
Validates that project documentation and skill files adhere strictly to the project's security and architecture policies [tests/test_auth_guidance_policy.py:1-8]().
*   **No Implicit XHS Login Guidance:** Ensures documentation never reintroduces QR code scanning or automated browser-cookie extraction guides for Xiaohongshu [tests/test_auth_guidance_policy.py:21-54]().
*   **Package Name Protection:** Asserts that public installation guides reference the correct GitHub repository URL (`github.com/Panniantong/agent-reach`) rather than bare PyPI installation commands that might target unowned package names [tests/test_auth_guidance_policy.py:56-76]().
*   **No Cleartext Secrets in CLI Examples:** Asserts that operational documentation and guides never pass tokens, API keys (Groq/OpenAI), or cookies as cleartext arguments on command lines, requiring hidden prompts or stdin instead [tests/test_auth_guidance_policy.py:78-97]().

Sources: [tests/test_url_security.py:1-139](), [tests/test_auth_guidance_policy.py:1-97]()

---

# Page: CI, Release, and Acceptance Gates

# CI, Release, and Acceptance Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-acceptance.json](.github/release-acceptance.json)
- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [agent_reach/runtime/bridge.py](agent_reach/runtime/bridge.py)
- [docs/plans/2026-10-20-release-policy-guards.md](docs/plans/2026-10-20-release-policy-guards.md)
- [docs/update.md](docs/update.md)
- [scripts/accept-search.py](scripts/accept-search.py)
- [scripts/check_release_acceptance.py](scripts/check_release_acceptance.py)
- [scripts/record_release_acceptance.py](scripts/record_release_acceptance.py)
- [tests/test_release_policy.py](tests/test_release_policy.py)

</details>



This page documents the continuous integration pipelines, release automation workflows, package verification procedures, and release acceptance gates used in Agent Reach. It covers GitHub Actions workflows (`.github/workflows/pytest.yml`, `.github/workflows/release.yml`), the release artifact delivery model for `uv`, verification scripts (`scripts/check_release_acceptance.py`, `scripts/record_release_acceptance.py`, `scripts/accept-search.py`), the release acceptance manifest (`.github/release-acceptance.json`), and release policy plans (`docs/plans/`).

Sources: [.github/workflows/pytest.yml:1-179](), [.github/workflows/release.yml:1-71](), [scripts/check_release_acceptance.py:1-90]()

---

## 1. Continuous Integration Workflows (`pytest.yml`)

The CI workflow `.github/workflows/pytest.yml` validates code across multiple operating systems and Python versions (`3.10`, `3.11`, `3.12`, `3.13` on `ubuntu-latest`, `macos-latest`, and `windows-latest`) [.github/workflows/pytest.yml:1-61]().

### Key Jobs in `pytest.yml`

- **`test`**: Sets up Python, installs dependencies using `constraints.txt` in editable mode with dev extras (`pip install -c constraints.txt -e .[dev]`), runs `pytest -q`, and executes `mypy agent_reach` [.github/workflows/pytest.yml:8-39]().
- **`windows-test`**: Runs the test suite on `windows-latest` using Python `3.12` with Git Bash path configurations [.github/workflows/pytest.yml:40-61]().
- **`wheel-gate`**: Builds the actual wheel package via `python -m build`, verifies that the wheel contains no duplicate entries and ships all required bundled data files (such as `agent_reach/skill/SKILL.md`, references, xiaoyuzhou scripts, while asserting retired modules like `mcp_server.py` or `ask.py` are absent), and smoke-installs the wheel into a clean virtual environment (`/tmp/smoke`) to verify CLI execution and importability [.github/workflows/pytest.yml:62-112]().
- **`upgrade-from-1-5`**: Rehearses upgrading from legacy version `1.5.0` (installed via `pipx`) to the current version using `uv tool install --force .`, asserting that migration correctly detects old copies, preserves configuration, and cleans up legacy binaries [.github/workflows/pytest.yml:116-179]().

Sources: [.github/workflows/pytest.yml:1-179]()

---

## 2. Release Workflow (`release.yml`)

When a version tag (matching `v*`) is pushed, `.github/workflows/release.yml` executes the publishing pipeline [.github/workflows/release.yml:1-10]().

### Release Steps

1. **Tag Version Validation**: Verifies that the tag matches the package version defined in `pyproject.toml` and `agent_reach/__init__.py` [.github/workflows/release.yml:24-31]().
2. **Testing**: Installs development dependencies and executes `pytest -q` [.github/workflows/release.yml:32-37]().
3. **Acceptance Gate Enforcement**: Executes `python scripts/check_release_acceptance.py` to ensure all declared channel actions have real acceptance records [.github/workflows/release.yml:38-39]().
4. **Wheel Build and Zip Archive Generation**: Builds the wheel package and creates a fixed-name release zip archive (`dist/agent-reach.zip`) via `git archive --format=zip --prefix=agent-reach/ -o dist/agent-reach.zip HEAD`, which is consumed by users via `uv tool install` [.github/workflows/release.yml:41-55]().
5. **Release Notes Extraction**: Extracts the relevant release section from `CHANGELOG.md` for the GitHub release body [.github/workflows/release.yml:56-66]().
6. **GitHub Release Publication**: Publishes the release and assets using `gh release create` [.github/workflows/release.yml:68-71]().

Sources: [.github/workflows/release.yml:1-71]()

---

## Architecture: CI and Release Gates

```mermaid
flowchart TD
    A["git push tag vX.Y.Z"] --> B["release.yml GitHub Action"]
    B --> C["Validate tag matches pyproject.toml & __init__.py"]
    C --> D["Run pytest -q"]
    D --> E["scripts/check_release_acceptance.py\nValidate .github/release-acceptance.json"]
    E -- "Failure (Stale/Missing)" --> F["Abort Release"]
    E -- "Success" --> G["Build Wheel & git archive agent-reach.zip"]
    G --> H["Extract CHANGELOG Notes"]
    H --> I["gh release create publish dist/*"]
    I --> J["Consumable by uv tool install"]

    subgraph AcceptanceCheck["Acceptance Gate Validation"]
        K["source_digest() calculation"]
        L["Check .github/release-acceptance.json"]
        M["Verify 7-day freshness & real-cli method"]
        K --> L --> M
    end

    E -.-> AcceptanceCheck
```
Sources: [.github/workflows/release.yml:1-71](), [scripts/check_release_acceptance.py:1-90]()

---

## 3. Release Acceptance Gates (`check_release_acceptance.py` & `record_release_acceptance.py`)

Unit tests alone cannot guarantee that external platforms or web channels are fully functional. Agent Reach enforces a strict **Release Acceptance Gate**: a tag cannot publish an untested channel or action [scripts/check_release_acceptance.py:1-2]().

### `scripts/check_release_acceptance.py`
This script verifies the integrity and freshness of `.github/release-acceptance.json` without making network calls or requiring credentials [scripts/check_release_acceptance.py:1-9]().
- **Source Digest**: Computes an SHA-256 digest over all `.py` files in `agent_reach/` (excluding `api/`), `pyproject.toml`, and `constraints.txt` [scripts/check_release_acceptance.py:13-22]().
- **Validation Rules**:
  - The manifest must be a valid JSON object [scripts/check_release_acceptance.py:27-28]().
  - `source_sha256` in the manifest must match the current source code digest [scripts/check_release_acceptance.py:29-30]().
  - `release_ready` must be `true`, with no pending actions [scripts/check_release_acceptance.py:31-34]().
  - Every required action across all unified channels must have a corresponding result where `method` is `real-cli`, `passed` is `true`, `item_count > 0`, and the timestamp is within the last 7 days (`0 <= age <= 7 * 86400`) [scripts/check_release_acceptance.py:46-67]().

### `scripts/record_release_acceptance.py`
Executed on a maintainer's machine (with valid logins and keys configured) prior to tagging a release, this script exercises every declared channel action through the real CLI and updates `.github/release-acceptance.json` [scripts/record_release_acceptance.py:1-12]().
- Invokes `agent_reach.cli` via subprocess with test parameters or chained search targets (`FROM_SEARCH`) [scripts/record_release_acceptance.py:44-63]().
- Records success status, item counts, backends, execution timestamps, and OS metadata [scripts/record_release_acceptance.py:110-122]().

Sources: [scripts/check_release_acceptance.py:1-90](), [scripts/record_release_acceptance.py:1-139]()

---

## 4. Search Acceptance Probes (`accept-search.py`)

The script `scripts/accept-search.py` performs sequential search/job checks across channels, ensuring that core discovery routes operate correctly and persisting compact json summaries for auditing [scripts/accept-search.py:1-36]().
- Invokes `agent-reach check <channel> --search --timeout 120` for specified channels [scripts/accept-search.py:10-21]().
- Captures stdout JSON envelopes while stripping raw stderr to prevent credential or token leakage [scripts/accept-search.py:22-28]().
- Writes per-channel inspection files and a `summary.json` report under the designated output directory [scripts/accept-search.py:28-36]().

Sources: [scripts/accept-search.py:1-36]()

---

## 5. Release Policy Plans and Audit Guardrails

Release governance and security hardening are specified in planning documents under `docs/plans/` (such as `docs/plans/2026-10-20-release-policy-guards.md`) and tested in `tests/test_release_policy.py` [docs/plans/2026-10-20-release-policy-guards.md:1-15](), [tests/test_release_policy.py:1-146]().

### Core Policy Guardrails
- **Dedicated Browser Isolation**: Personal browser cookie databases are never read; authentication occurs exclusively within the Reach-managed Cloak profile [docs/plans/2026-10-20-release-policy-guards.md:1-8]().
- **Cleanup and Rollback Integrity**: Cleanup failures (e.g., site cookie clearing errors) prevent channel deregistration, ensuring tools and registrations remain intact [tests/test_release_policy.py:12-21]().
- **Strict Gate Enforcement**: Unit tests, mocks, or doctor commands cannot substitute for real CLI acceptance records in release manifests [tests/test_release_policy.py:132-146]().

Sources: [docs/plans/2026-10-20-release-policy-guards.md:1-15](), [tests/test_release_policy.py:1-146]()

---

## Code Entity to System Mapping

```mermaid
graph TB
    subgraph CI["GitHub Actions CI/CD"]
        PYTEST[".github/workflows/pytest.yml"]
        RELEASE[".github/workflows/release.yml"]
    end

    subgraph Scripts["Release & Acceptance Scripts"]
        CHECK["scripts/check_release_acceptance.py\nvalidate() & source_digest()"]
        RECORD["scripts/record_release_acceptance.py\n_run() & _argv()"]
        SEARCH["scripts/accept-search.py\nmain search probe loop"]
    end

    subgraph State["Artifacts & Manifests"]
        MANIFEST[".github/release-acceptance.json"]
        ZIP["dist/agent-reach.zip"]
    end

    PYTEST --> RELEASE
    RELEASE --> CHECK
    CHECK --> MANIFEST
    RECORD --> MANIFEST
    SEARCH --> ZIP
    CHECK -->|reads sha256| MANIFEST
```
Sources: [.github/workflows/pytest.yml:1-179](), [.github/workflows/release.yml:1-71](), [scripts/check_release_acceptance.py:1-90](), [scripts/record_release_acceptance.py:1-139](), [scripts/accept-search.py:1-36]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [agent_reach/channels/__init__.py](agent_reach/channels/__init__.py)
- [agent_reach/runtime/manage.py](agent_reach/runtime/manage.py)
- [agent_reach/runtime/result.py](agent_reach/runtime/result.py)
- [agent_reach/skill/SKILL.md](agent_reach/skill/SKILL.md)
- [tests/test_channel_contracts.py](tests/test_channel_contracts.py)
- [tests/test_manage.py](tests/test_manage.py)

</details>



This page provides precise technical definitions for codebase-specific terms, architectural abstractions, data structures, and error codes used across Agent Reach v1.6. It serves as an authoritative reference for engineers mapping natural language operations to the internal code entity space.

---

## 1. Core Structural Concepts: Channels, Actions, and Parameters

### Channel
A **Channel** is a pluggable adapter class inheriting from the `Channel` abstract base class [agent_reach/channels/base.py:1-23](). It defines how Agent Reach discovers, validates, and executes queries for a specific platform (e.g., GitHub, Twitter, YouTube). Each channel declares metadata such as its supported actions, required tools, domains, and authentication URLs [agent_reach/channels/base.py:20-50]().

### Action
An **Action** is a dataclass instance representing a specific operation a channel can perform (e.g., `search`, `read`, `comments`, `timeline`) [agent_reach/channels/base.py:25-35](). It binds action names to ordered backend execution methods and sample parameters (`live_test`) [tests/test_manage.py:36-37]().

### Param
A **Param** is a dataclass defining an argument accepted by an Action, specifying its key, expected type, and whether it is required or optional [agent_reach/channels/base.py:37-45]().

### Level (Default / Optional / Experimental)
The classification tier of a channel determining its installation policy:
*   `default`: Installed automatically during `agent-reach setup`. Can be explicitly removed by the user [CHANGELOG.md:34-34]().
*   `optional`: Installed on demand via `agent-reach add <channel>` [CHANGELOG.md:22-22]().
*   `experimental`: Advanced or volatile channels that require explicit user addition and may rely on browser sessions or proxy configurations [tests/test_channel_contracts.py:17-17]().

**Channel and Action Routing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NLQuery["'Search GitHub for python agents'"]
        NLURL["'Read https://github.com/panniantong/agent-reach'"]
    end

    subgraph "Code Entity Space"
        CLI["agent_reach/cli.py"]
        Registry["ALL_CHANNELS (agent_reach/channels/__init__.py)"]
        ChannelClass["GitHubChannel (Channel ABC)"]
        ActionObj["Action(name='search', backends=...)"]
        ParamObj["Param(query='python agents')"]
    end

    NLQuery --> CLI
    NLURL --> CLI
    CLI --> Registry
    Registry --> ChannelClass
    ChannelClass --> ActionObj
    ActionObj --> ParamObj
```
Sources: [agent_reach/channels/__init__.py:24-40](), [agent_reach/channels/base.py:1-45](), [agent_reach/skill/SKILL.md:30-34]()

---

## 2. Backends and Execution Routing

### Backend
A **backend** is a concrete execution strategy or underlying tool invoked by an Action (e.g., a native CLI tool like `gh`, an API client, or a browser automation script). Actions define an ordered list of backend attempts; the dispatcher tries them sequentially until one succeeds [agent_reach/channels/base.py:25-35](), [agent_reach/runtime/dispatch.py:1-50]().

### Public-Web Backend
The **public-web backend** (`public-web`) is a fallback execution path implemented in `agent_reach/runtime/public_web.py` that queries anonymous public web scrapers, aggregators, or search APIs (such as Jina Reader) before attempting authenticated site-specific tool execution [CHANGELOG.md:51-51](). It can be explicitly forced via `--backend public-web` [agent_reach/skill/SKILL.md:26-27]().

### Dispatcher
The **dispatcher** (`agent_reach/runtime/dispatch.py`) is the orchestration engine that handles parameter validation, ordered backend iteration, timeout enforcement, rate-limit cooldown checks, and subprocess execution via `runtime/run.py` and `bridge.py` [agent_reach/runtime/dispatch.py:1-60]().

Sources: [agent_reach/runtime/dispatch.py:1-60](), [agent_reach/runtime/public_web.py:1-40](), [agent_reach/channels/base.py:25-35]()

---

## 3. Result Envelope, Errors, and Serialization

### Envelope
The **envelope** is the standard JSON structure emitted by every unified Agent Reach command [agent_reach/runtime/result.py:1-10](). It guarantees a predictable format containing `schema_version`, `ok`, `channel`, `action`, `backend`, `items`, `meta`, and `error` [agent_reach/runtime/result.py:116-142]().

### Schema Version
`SCHEMA_VERSION` is an integer constant (`1`) representing the current layout version of the result envelope [agent_reach/runtime/result.py:21-21](). It increments only upon breaking structural changes, allowing AI agents to reliably parse output without upstream code volatility [agent_reach/runtime/result.py:7-9]().

### ReachError and Error Codes
`ReachError` is the standard exception class carrying unified error codes and human-readable hints [agent_reach/runtime/result.py:50-58](). The complete vocabulary of error codes includes:
*   `NEED_SETUP`: Missing executable or environment dependency; prompts running `agent-reach doctor` or `agent-reach add` [agent_reach/runtime/result.py:23-38]().
*   `NEED_LOGIN`: Saved or local session lacks access; prompts local session reuse or browser login [agent_reach/runtime/result.py:24-39]().
*   `UPSTREAM_BROKEN`: Platform or upstream tool error; returns the raw upstream message without looping [agent_reach/runtime/result.py:25-40]().
*   `TIMEOUT`: Operation exceeded the allotted time limit [agent_reach/runtime/result.py:26-41]().
*   `RATE_LIMITED`: Platform rate limit triggered; Reach pauses the channel according to `retry_after_seconds` [agent_reach/runtime/result.py:27-42]().
*   `PLATFORM_BLOCKED`: Anti-bot protection, CAPTCHA, or verification wall encountered; requires manual user intervention [agent_reach/runtime/result.py:28-37]().
*   `NOT_FOUND`: Requested resource does not exist [agent_reach/runtime/result.py:29-43]().
*   `BAD_INPUT`: Invalid argument or parameter combination supplied [agent_reach/runtime/result.py:30-44]().
*   `BUSY`: Shared browser slots saturated or login window actively open; commands queue up or request a retry [agent_reach/runtime/result.py:33-36]().

Sources: [agent_reach/runtime/result.py:1-142]()

---

## 4. State, Diagnostics, and Tracking

### Cooldown
A temporary pause state assigned to a channel when a rate limit (`RATE_LIMITED`) is hit, preventing further automated requests until the cool-down period elapses [agent_reach/runtime/result.py:27-42]().

### Fingerprint
A 16-character cryptographic hash (`fingerprint()`) generated in `agent_reach/runtime/manage.py` that invalidates check evidence whenever the codebase version, channel dependencies, environment proxy, or session revision changes [agent_reach/runtime/manage.py:73-88]().

### Check Evidence
Stored diagnostic records (`fresh_actions()` / `fresh_check()`) indicating whether a channel's actions successfully passed live verification within the freshness window (24 hours) [agent_reach/runtime/manage.py:91-106]().

### Regressed
A diagnostic status indicating that a previously verified channel or tool has failed subsequent health checks due to upstream API changes or broken dependencies.

### State.json
The persistent JSON state database stored at `~/.agent-reach/state.json` recording installed channels, active cooldowns, check evidence, removed default platforms, and tool version pins [CHANGELOG.md:66-66]().

### Removed Defaults
A set in `state.json` tracking default channels (`removed_defaults`) that the user has explicitly uninstalled, ensuring subsequent updates do not automatically re-add them [CHANGELOG.md:34-34]().

**Diagnostic and State Verification Flow**
```mermaid
graph TD
    subgraph "Diagnostic Space"
        Doctor["agent-reach doctor"]
        Check["agent-reach check <channel>"]
    end

    subgraph "Code Entity Space (manage.py)"
        StateLoad["state.load() (~/.agent-reach/state.json)"]
        Fingerprint["fingerprint(channel)"]
        Fresh["fresh_actions() / fresh_check()"]
        RunChecks["run_checks()"]
    end

    Doctor --> StateLoad
    Check --> StateLoad
    StateLoad --> Fingerprint
    Fingerprint --> Fresh
    Fresh -- "Stale/Invalid" --> RunChecks
    Fresh -- "Valid" --> Report["Diagnostic Report Output"]
    RunChecks --> Report
```
Sources: [agent_reach/runtime/manage.py:73-106](), [CHANGELOG.md:66-66]()

---

## 5. Tool Management and Prerequisites

### Prereqs
External system or runtime prerequisites declared by a channel (e.g., `node`, `uv`, `ffmpeg`, `chrome`) [agent_reach/runtime/manage.py:29-31]() that `agent-reach add` installs automatically without requiring admin privileges [CHANGELOG.md:67-67]().

### Tool Scope (Private vs. Global)
*   `private`: Tools installed strictly within Agent Reach's internal directory structure (`~/.agent-reach/tools/`), keeping the host system's global environment untouched [CHANGELOG.md:66-66]().
*   `global`: System-level singletons or user-provided tool installations (such as pre-installed Node.js or Chrome binaries) reused by Agent Reach [CHANGELOG.md:66-66]().

### Installation Report
A structured Markdown summary (`result.installation_report.markdown`) generated automatically by `agent-reach setup` detailing what tools were installed, which features are ready, and what login steps remain [agent_reach/skill/SKILL.md:73-76]().

### UV Tool Install
The underlying installation mechanism powered by `uv` used to fetch and set up Python-based CLI dependencies and virtual environments inside Agent Reach [CHANGELOG.md:43-43]().

Sources: [agent_reach/runtime/manage.py:29-31](), [CHANGELOG.md:43-67]()

---

## 6. Browser Subsystem and Session Management

### Session Dir
The directory located at `~/.agent-reach/sessions/` where CLI tool credentials, cookies, and session state files are stored [CHANGELOG.md:68-68]().

### Dedicated Browser
An isolated, background browser instance managed by `agent_reach/runtime/browser.py` that operates headlessly by default, automatically shuts down after 10 minutes of inactivity, and supports concurrent execution slots [agent_reach/skill/SKILL.md:57-58]().

### CloakBrowser
An anti-detection browser wrapper (`agent_reach/backends/cloak.py`) used as the primary dedicated browser instance to bypass automated bot detection on platforms like Xiaohongshu and Twitter [CHANGELOG.md:68-68]().

### OpenCLI Extension
A browser extension automatically loaded into the CloakBrowser instance that allows secure, read-only cookie extraction and session bootstrapping from the user's existing local Chrome installation [CHANGELOG.md:68-68]().

### CDP (Chrome DevTools Protocol)
The low-level protocol utilized via `agent_reach/runtime/cdp.py` to inspect cookies, verify authentication states, and control browser navigation programmatically [CHANGELOG.md:68-68]().

### Session Reuse
The mechanism by which Agent Reach bootstrap-copies authenticated site cookies read-only from a connected local browser or OpenCLI extension upon first use, avoiding manual password entry [CHANGELOG.md:68-68]().

### Browser Slots
Concurrency control limits enforced across the browser subsystem (maximum 2 parallel queries per platform, 4 total system-wide) with automatic request queueing to prevent resource saturation [CHANGELOG.md:55-55]().

Sources: [agent_reach/runtime/browser.py:1-50](), [agent_reach/skill/SKILL.md:57-60](), [CHANGELOG.md:55-68]()

---

## 7. AI Integration and Transcriptions

### SKILL.md
The structured Markdown instruction document (`agent_reach/skill/SKILL.md`) placed in AI agent skill directories that guides assistants (like Claude Code, Cursor, and Codex) on command routing, error recovery protocols, and safety boundaries [agent_reach/skill/SKILL.md:1-14]().

### Read-Only Boundary
A strict architectural invariant prohibiting Agent Reach and consuming AI agents from performing write operations such as posting, commenting, liking, or sending direct messages [agent_reach/skill/SKILL.md:9-10](), [agent_reach/skill/SKILL.md:100-104]().

### Groq Transcription
The podcast transcription pipeline implemented in `agent_reach/transcribe.py` and supported by `scripts/transcribe_xiaoyuzhou.sh` that leverages Groq's Whisper API and `ffmpeg` to convert audio episodes into text [CHANGELOG.md:37-37]().

Sources: [agent_reach/skill/SKILL.md:1-14](), [agent_reach/skill/SKILL.md:100-104](), [CHANGELOG.md:37-37]()