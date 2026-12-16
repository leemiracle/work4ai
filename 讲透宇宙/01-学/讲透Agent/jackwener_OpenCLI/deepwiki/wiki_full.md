# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cli-manifest.json](cli-manifest.json)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/adapters/index.md](docs/adapters/index.md)
- [docs/comparison.md](docs/comparison.md)
- [docs/design/browser-agent-runtime.md](docs/design/browser-agent-runtime.md)
- [docs/design/mercury-fix-mvp.md](docs/design/mercury-fix-mvp.md)
- [docs/guide/agent-browser-alternative.md](docs/guide/agent-browser-alternative.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/zh/comparison.md](docs/zh/comparison.md)
- [docs/zh/guide/agent-browser-alternative.md](docs/zh/guide/agent-browser-alternative.md)
- [docs/zh/guide/getting-started.md](docs/zh/guide/getting-started.md)
- [docs/zh/index.md](docs/zh/index.md)
- [extension/manifest.json](extension/manifest.json)
- [extension/package-lock.json](extension/package-lock.json)
- [extension/package.json](extension/package.json)
- [llms.txt](llms.txt)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [skills/opencli-browser/SKILL.md](skills/opencli-browser/SKILL.md)
- [skills/opencli-usage/SKILL.md](skills/opencli-usage/SKILL.md)
- [src/browser/base-page.test.ts](src/browser/base-page.test.ts)
- [src/browser/base-page.ts](src/browser/base-page.ts)
- [src/cli.test.ts](src/cli.test.ts)
- [src/cli.ts](src/cli.ts)
- [src/help.test.ts](src/help.test.ts)
- [src/help.ts](src/help.ts)

</details>



This page introduces OpenCLI: a general-purpose browser automation tool that converts any website into a deterministic command-line interface and runs browser automation against the user's logged-in Chrome session [README.md:1-5](), [README.zh-CN.md:1-5](). 

For installation instructions, profile naming, and `opencli doctor` checks, see [Installation and Setup](#1.1). For a hands-on walkthrough of running built-in commands, JSON output contracts, and browser sessions, see [Quick Start Tutorial](#1.2).

---

## Three Usage Modes

OpenCLI provides a single unified surface for three distinct automation workflows:

1. **Built-in Adapters**: Reusable, deterministic site commands for platforms like Bilibili, Zhihu, Xiaohongshu, Twitter/X, Reddit, and 100+ others [README.md:14-16](), [docs/adapters/index.md:7-27]().
2. **Agent-Driven Browser Primitives**: Ad-hoc browser automation (`opencli browser ...`) that allows AI agents (Claude Code, Cursor, etc.) to navigate, click, fill forms, extract data, and inspect pages using the user's authenticated Chrome profile [README.md:12-17](), [README.zh-CN.md:110-112]().
3. **Custom Adapters**: End-to-end adapter authoring workflows using `opencli browser` primitives combined with `opencli adapter init`, `check`, and `test` [README.md:18-19](), [CHANGELOG.md:7-11]().

Sources: [README.md:14-19](), [README.zh-CN.md:14-19](), [CHANGELOG.md:7-11]()

---

## Agent JSON Command Contract

To support reliable machine and AI-agent consumption, OpenCLI commands default to structured JSON outputs on `stdout`, reserving `stderr` for logs and diagnostics [README.md:21-27]().

- **Success**: Returns `{ "ok": true, "data": ... }` with exit code `0` [README.md:23-25]().
- **Failure**: Returns `{ "ok": false, "error": { "code": "...", "message": "...", "hint": "..." } }` with a nonzero exit code [README.md:23-25]().
- **Exceptions**: Explicit human-readable flags, `help`, `version`, and shell completion retain their standard text layouts, while browser follow modes emit JSON Lines [README.md:25-27]().

Sources: [README.md:21-27](), [README.zh-CN.md:21-27]()

---

## Three-Tier System Architecture

OpenCLI implements a three-tier architecture separating the terminal interface, local orchestration, and browser extension control plane. Commands flow from the CLI runner through a local micro-daemon (`localhost:19825`) to the Browser Bridge extension running inside Chrome [README.md:65-67](), [CHANGELOG.md:18-21]().

**Diagram: System Architecture & Code Entity Mapping**

```mermaid
graph TB
    subgraph "CLI Tier (Code Entity Space)"
        MainTS["src/main.ts<br/>Fast-Path & Entry"]
        CliTS["src/cli.ts<br/>createProgram()"]
        DiscoveryTS["src/discovery.ts<br/>discoverClis()"]
        RegistryTS["src/registry.ts<br/>cli() Registry"]
    end

    subgraph "Daemon Tier (Code Entity Space)"
        Daemon["src/daemon.ts<br/>Local HTTP/WS Daemon (19825)"]
        ExecutionTS["src/execution.ts<br/>executeCommand()"]
        RuntimeTS["src/runtime.ts<br/>browserSession()"]
    end

    subgraph "Extension Tier (Browser Space)"
        ExtensionWorker["extension/src/background.ts<br/>MV3 Service Worker"]
        CDP["Chrome DevTools Protocol (CDP)<br/>chrome.debugger"]
        Chrome["Chrome Tab / Window Leases"]
    end

    MainTS --> DiscoveryTS
    DiscoveryTS --> RegistryTS
    CliTS --> ExecutionTS
    ExecutionTS --> RuntimeTS
    RuntimeTS --> Daemon
    Daemon <--->|"JSON-RPC over HTTP/WS"| ExtensionWorker
    ExtensionWorker --> CDP
    CDP --> Chrome
```

**Key Code Entities**:
- **CLI & Dispatch**: `src/main.ts` initializes process execution [package.json:12-15](), while `src/cli.ts` configures Commander programs and built-in subcommands (`list`, `browser`, `adapter`, `auth`, `daemon`) [src/cli.ts:48-160]().
- **Registry & Discovery**: `src/registry.ts` holds adapter definitions (`cli()`) [src/cli.test.ts:124-131](), loaded via fast-path `cli-manifest.json` [cli-manifest.json:1-10]() or filesystem scanning in `src/discovery.ts`.
- **Daemon & Transport**: `src/daemon.ts` manages local communication on port `19825`, while `extension/src/background.ts` receives commands inside the Chrome extension [extension/manifest.json:19-22]().

Sources: [README.md:65-67](), [src/cli.ts:48-160](), [package.json:12-15](), [extension/manifest.json:19-22]()

---

## Child Pages & Navigation

For detailed operational guidance, refer to the child pages:
- [Installation and Setup](#1.1) — Node requirements, OpenCLIApp vs npm installation, Browser Bridge extension setup, `opencli doctor`, and profile aliasing.
- [Quick Start Tutorial](#1.2) — Executing your first built-in commands, exploring the JSON command contract, and running `opencli browser --session` flows.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/installation.md](docs/guide/installation.md)
- [docs/zh/guide/installation.md](docs/zh/guide/installation.md)
- [scripts/postinstall.js](scripts/postinstall.js)
- [skills/smart-search/SKILL.md](skills/smart-search/SKILL.md)
- [skills/smart-search/references/sources-ai.md](skills/smart-search/references/sources-ai.md)
- [skills/smart-search/references/sources-info.md](skills/smart-search/references/sources-info.md)
- [skills/smart-search/references/sources-media.md](skills/smart-search/references/sources-media.md)
- [skills/smart-search/references/sources-other.md](skills/smart-search/references/sources-other.md)
- [skills/smart-search/references/sources-shopping.md](skills/smart-search/references/sources-shopping.md)
- [skills/smart-search/references/sources-social.md](skills/smart-search/references/sources-social.md)
- [skills/smart-search/references/sources-tech.md](skills/smart-search/references/sources-tech.md)
- [skills/smart-search/references/sources-travel.md](skills/smart-search/references/sources-travel.md)
- [src/completion-fast.test.ts](src/completion-fast.test.ts)
- [src/completion-fast.ts](src/completion-fast.ts)
- [src/completion.test.ts](src/completion.test.ts)
- [src/completion.ts](src/completion.ts)

</details>



This document provides comprehensive technical instructions for installing OpenCLI, setting up the Browser Bridge extension, configuring Chrome profiles, verifying system health, and enabling shell tab completion. OpenCLI converts any website or web application into a terminal-accessible CLI command by reusing active browser sessions, ensuring a zero-token, local-only authentication model.

Sources: [docs/guide/installation.md:1-50](), [scripts/postinstall.js:1-184]()

## Overview and Prerequisites

OpenCLI requires a Node.js runtime environment and an active instance of Google Chrome or a Chromium-based browser. Because OpenCLI interacts with logged-in user sessions via a browser bridge, no API tokens or manual credential management are necessary; the background micro-daemon auto-starts on demand [scripts/postinstall.js:1-184]().

**System Requirements:**
- **Node.js**: `>= 20.18.1` (Node.js 21+ or Bun >= 1.0 recommended) [docs/guide/installation.md:5-5]().
- **Chrome / Chromium**: Must be installed and running, logged into target sites for browser automation commands [docs/guide/installation.md:6-6]().
- **Browser Bridge Extension**: Installed in Chrome from the Web Store or as an unpacked extension [docs/guide/installation.md:6-6]().

Sources: [docs/guide/installation.md:3-7]()

---

## Installation Methods

### Method 1: OpenCLIApp (Recommended for Desktop)
For macOS and Windows desktop users, **OpenCLIApp** bundles the runtime, manages the `opencli` binary, and provides a system tray utility for automatic updates and bridge status monitoring.
1. Download the latest desktop application release.
2. Launch the application and use its internal system dashboard to install or repair the global `opencli` command link.

### Method 2: npm Global Install (CLI & CI Environments)
For standard terminal users and CI/CD pipelines, install the package globally via npm [docs/guide/installation.md:8-12]():

```bash
# Verify Node version requirement (>= 20.18.1)
node --version

# Install globally
npm install -g @jackwener/opencli
```

### Method 3: Source Installation (For Contributors)
Developers modifying adapters or contributing to the core codebase can install directly from source [docs/guide/installation.md:14-23]():

```bash
git clone git@github.com:jackwener/opencli.git
cd opencli
npm install
npm run build
npm link
```

Sources: [docs/guide/installation.md:8-23](), [scripts/postinstall.js:93-106]()

---

## Browser Bridge Extension and Daemon Architecture

OpenCLI communicates with Chrome through a three-tier architecture: the CLI binary invokes a micro-daemon, which connects via WebSocket to the **Browser Bridge** extension, which in turn drives Chrome via the Chrome DevTools Protocol (CDP).

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs 'opencli bilibili hot'"]
        Site["Bilibili Web Application"]
    end

    subgraph "Code Entity Space"
        CLI["opencli binary (src/main.ts)"]
        Daemon["Micro-Daemon (localhost:19825)"]
        Ext["Browser Bridge Extension (extension/background.ts)"]
        Browser["Chrome CDP Session"]
    end

    User --> CLI
    CLI -- "HTTP / JSON-RPC" --> Daemon
    Daemon -- "WebSocket" --> Ext
    Ext -- "CDP Commands" --> Browser
    Browser -- "DOM & Network" --> Site
```
**Diagram: Connectivity flow bridging natural language execution to code entity components**

### Extension Installation
1. **Chrome Web Store**: Install directly from the official store listing.
2. **Unpacked Zip**: Download `opencli-extension-v{version}.zip` from GitHub Releases, extract the folder, open `chrome://extensions`, enable **Developer mode**, and click **Load unpacked** to select the directory.

### Daemon Lifecycle & Zero-Token Model
The local background daemon automatically starts upon the execution of any browser-dependent command and listens on port `19825`. No external API keys, OAuth secrets, or user tokens are required for core adapter execution because OpenCLI piggybacks on your existing browser authentication cookies.

Sources: [docs/guide/installation.md:44-50](), [scripts/postinstall.js:182-184]()

---

## Verifying the Installation with `opencli doctor`

To ensure that the CLI binary, local daemon, browser extension, and Chrome CDP interface are operating correctly, execute the built-in diagnostic utility:

```bash
opencli doctor
```

The `doctor` command executes a connectivity probe, verifying daemon availability, extension handshakes, and browser evaluation capabilities [docs/guide/installation.md:49-50]().

```mermaid
sequenceDiagram
    participant User as User
    participant CLI as "opencli doctor (CLI)"
    participant Daemon as "Micro-Daemon (localhost:19825)"
    participant Ext as "Browser Bridge Extension"
    participant Browser as "Chrome Instance"

    User->>CLI: opencli doctor
    CLI->>Daemon: Ping status & version check
    Daemon-->>CLI: Return daemon health report
    CLI->>Ext: Check background service worker connection
    Ext-->>CLI: Return WebSocket bridge status
    CLI->>Browser: Evaluate test expression (e.g. 1+1)
    Browser-->>CLI: Return evaluation result
    CLI-->>User: Print DoctorReport output table
```
**Diagram: Verification sequence for `opencli doctor`**

Sources: [docs/guide/installation.md:44-50]()

---

## Chrome Profile Management

OpenCLI supports multi-profile Chrome environments through session mapping. You can list, rename, and switch active Chrome profiles using the profile management commands.

### Profile Commands
- **List available profiles**:
  ```bash
  opencli profile list
  ```
- **Rename an existing profile alias**:
  ```bash
  opencli profile rename <old-name> <new-name>
  ```
- **Select an active profile for subsequent commands**:
  ```bash
  opencli profile use <profile-name>
  ```

Profiles correspond to distinct browser contexts and data directories managed by the daemon's routing table.

Sources: [docs/guide/installation.md:1-50]()

---

## Shell Tab Completion Setup

OpenCLI includes built-in dynamic tab completion for Bash, Zsh, and Fish. During global installation via npm, the `postinstall` script (`[scripts/postinstall.js:1-184]()`) automatically attempts to provision completion scripts [scripts/postinstall.js:3-15]().

### Configuration by Shell

| Shell | Completion Script Location | Activation Instructions |
|:------|:---------------------------|:------------------------|
| **Zsh** | `~/.zsh/completions/_opencli` [scripts/postinstall.js:119-120]() | Add `fpath=(~/.zsh/completions $fpath)` and `autoload -Uz compinit && compinit` to `~/.zshrc` [scripts/postinstall.js:127-128]() |
| **Bash** | `~/.bash_completion.d/opencli` [scripts/postinstall.js:135-136]() | Add `[ -f "~/.bash_completion.d/opencli" ] && source "~/.bash_completion.d/opencli"` to `~/.bashrc` [scripts/postinstall.js:143-143]() |
| **Fish** | `~/.config/fish/completions/opencli.fish` [scripts/postinstall.js:149-150]() | Automatically loaded upon shell restart [scripts/postinstall.js:155-155]() |

Under the hood, completion queries are handled dynamically by `[src/completion.ts:30-61]()` and optimized via manifest pre-filtering in `[src/completion-fast.ts:43-74]()`.

Sources: [scripts/postinstall.js:3-157](), [src/completion.ts:30-61](), [src/completion-fast.ts:43-74]()

---

## Environment Variables Reference

OpenCLI behavior can be customized using environment variables configured in your shell environment:

| Variable | Default | Purpose |
|:---------|:--------|:--------|
| `OPENCLI_WINDOW` | `foreground` | Controls browser window visibility (`foreground` or `background`) |
| `OPENCLI_BROWSER_CONNECT_TIMEOUT` | `45` | Seconds to wait for the browser bridge connection |
| `OPENCLI_BROWSER_COMMAND_TIMEOUT` | `60` | Maximum execution timeout per browser command in seconds |
| `OPENCLI_CDP_ENDPOINT` | — | Manual WebSocket endpoint for remote Chrome or Electron debugging |
| `OPENCLI_CDP_TARGET` | — | Filter CDP automation targets by URL substring |
| `OPENCLI_VERBOSE` | `false` | Enables verbose diagnostic logging |
| `DEBUG_SNAPSHOT` | — | Dumps DOM snapshots for debugging element targeting |

Sources: [docs/guide/installation.md:1-50](), [scripts/postinstall.js:1-184]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/comparison.md](docs/comparison.md)
- [docs/guide/agent-browser-alternative.md](docs/guide/agent-browser-alternative.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/zh/comparison.md](docs/zh/comparison.md)
- [docs/zh/guide/agent-browser-alternative.md](docs/zh/guide/agent-browser-alternative.md)
- [docs/zh/guide/getting-started.md](docs/zh/guide/getting-started.md)
- [docs/zh/index.md](docs/zh/index.md)
- [llms.txt](llms.txt)
- [src/commanderAdapter.test.ts](src/commanderAdapter.test.ts)
- [src/commanderAdapter.ts](src/commanderAdapter.ts)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/output.test.ts](src/output.test.ts)
- [src/output.ts](src/output.ts)
- [tests/e2e/management.test.ts](tests/e2e/management.test.ts)

</details>



This page provides a hands-on technical walkthrough of OpenCLI, covering capability discovery via `opencli list`, executing built-in site adapter commands, handling output formats, understanding the JSON-by-default agent contract, and initiating an interactive `opencli browser --session` flow.

Sources: [docs/guide/getting-started.md:1-50](), [tests/e2e/management.test.ts:30-42]()

## Discovering Capabilities with `opencli list`

OpenCLI indexes all registered commands dynamically. The `opencli list` command [tests/e2e/management.test.ts:31-42]() inspects the registry and prints available capabilities with filtering and pagination options.

```bash
opencli list --limit 5
opencli list top --site hackernews
```

### Discovery Data Flow

The following diagram traces capability discovery from user input to the registry and output rendering.

Title: Discovery Execution Flow
```mermaid
graph LR
    subgraph "Code Entity Space"
        MAIN["src/commanderAdapter.ts"]
        REG["getRegistry() in src/registry.ts"]
        EXEC["executeCommand()"]
        OUT["render() in src/output.ts"]
    end

    subgraph "Natural Language Space"
        INPUT["'opencli list --limit 5'"]
        MATCH["Query Registry Index"]
        PAGINATE["Slice Commands & Compute nextOffset"]
        DISP["Render Structured Command Table/JSON"]
    end

    INPUT --> MAIN
    MAIN --> REG
    REG --> MATCH
    MATCH --> EXEC
    EXEC --> PAGINATE
    PAGINATE --> DISP
    DISP --> OUT
```

Sources: [tests/e2e/management.test.ts:31-42](), [src/commanderAdapter.ts:34-143](), [src/output.ts:31-41]()

## Running Built-In Adapter Commands & Output Formats

Built-in commands wrap public APIs or browser sessions into structured CLI actions. Every command accepts the `--format` (`-f`) flag [src/commanderAdapter.ts:56]() to control output presentation (`table`, `json`, `yaml`, `md`, `csv`, `plain`) [src/output.ts:31-41]().

```bash
opencli hackernews top --limit 5 -f json
opencli bilibili hot --limit 5 -f table
```

### Format Rendering Matrix

| Format | Option Flag | Implementation Function | Behavior |
|--------|-------------|-------------------------|----------|
| `json` | `-f json` | `emitResult()` [src/output.ts:33]() | Raw structured envelope (`{ok:true, data}`) |
| `table`| `-f table` | `renderTable()` [src/output.ts:43]() | CLI table with columns and summary footer |
| `yaml` | `-f yaml` | `renderYaml()` [src/output.ts:139]() | YAML dump via `js-yaml` [src/output.ts:7]() |
| `md`   | `-f md` | `renderMarkdown()` [src/output.ts:101]() | Markdown table or raw content shortcut |
| `csv`  | `-f csv` | `renderCsv()` [src/output.ts:125()` | Comma-separated values with escaping |
| `plain`| `-f plain` | `renderPlain()` [src/output.ts:74]() | Single-field shortcut or key-value dump |

Sources: [src/commanderAdapter.ts:56](), [src/output.ts:31-145]()

## JSON-by-Default Agent Contract

When executed in non-TTY environments (such as pipes, background jobs, or AI agent processes), OpenCLI automatically downgrades default table outputs to structured JSON envelopes complying with the agent contract: `{ok: true, data}` on success or `{ok: false, error}` on failure [src/output.test.ts:30-36]().

### Execution and Auto-Downgrade Flow

Title: Output Downgrade and Agent Contract Flow
```mermaid
graph TB
    subgraph "Code Entity Space"
        CMD["registerCommandToProgram() in src/commanderAdapter.ts"]
        EXEC["executeCommand() in src/execution.ts"]
        REND["render() in src/output.ts"]
        TEST["render.test.ts"]
    end

    subgraph "Natural Language Space"
        INPUT["Non-TTY Execution / Piping"]
        DETECT["Check process.stdout.isTTY"]
        FALLBACK["Auto-downgrade to JSON Envelope"]
        CONTRACT["Emit {ok:true, data:rows}"]
    end

    INPUT --> CMD
    CMD --> EXEC
    EXEC --> REND
    REND --> DETECT
    DETECT -->|IsTTY: false| FALLBACK
    FALLBACK --> CONTRACT
    CONTRACT --> TEST
```

Sources: [src/commanderAdapter.ts:76-142](), [src/output.ts:31-41](), [src/output.test.ts:30-36]()

## First `opencli browser --session` Flow

For web pages lacking static adapters or when driving ad-hoc automation, AI agents and users employ the general-purpose `opencli browser` primitives [docs/guide/getting-started.md:31-41]().

Run an isolated browser session walkthrough:

```bash
opencli browser --session work open https://example.com
opencli browser --session work state --diagnostics
opencli browser --session work extract
opencli browser --session work close
```

### Browser Session Architecture

Title: Browser Session Execution Path
```mermaid
graph LR
    subgraph "Code Entity Space"
        CLI["src/commanderAdapter.ts"]
        EXEC["executeCommand()"]
        DAEMON["Daemon Bridge Manager"]
        EXT["Browser Bridge Extension CDP"]
    end

    subgraph "Natural Language Space"
        USER["'opencli browser --session work open'"]
        LEASE["Acquire Named Session Lease"]
        NAV["Navigate Page via CDP"]
        RESP["Return Session State / Extraction"]
    end

    USER --> CLI
    CLI --> EXEC
    EXEC --> LEASE
    LEASE --> DAEMON
    DAEMON --> EXT
    EXT --> NAV
    NAV --> RESP
```

Sources: [docs/guide/getting-started.md:31-41](), [src/commanderAdapter.ts:59-64]()

## Real-World Examples & Management Commands

OpenCLI commands span complex platform interactions and utility management surfaces [tests/e2e/management.test.ts:14-80]().

```bash
# Check environment and browser bridge connectivity
opencli doctor

# Inspect adapter definitions and validity
opencli adapter check hackernews

# Run session-scoped scraping
opencli xiaohongshu search "AI workflows" --limit 5 -f json
```

Sources: [tests/e2e/management.test.ts:14-80](), [docs/guide/getting-started.md:36-69]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cli-manifest.json](cli-manifest.json)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/adapters/index.md](docs/adapters/index.md)
- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [skills/opencli-usage/SKILL.md](skills/opencli-usage/SKILL.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)

</details>



This page introduces the fundamental architectural concepts that underpin OpenCLI's design. Understanding these four pillars—adapters and registration, authentication strategies, browser sessions and tab leases, and the declarative pipeline/template layer—is essential for both using and extending OpenCLI.

**Scope**: This document provides conceptual overviews with architectural context. For detailed implementation guides, see child pages:
- [Adapters and the Registry](#2.1) — What an adapter is, registration via `cli()`, metadata, and the `cli-manifest.json` fast path.
- [Authentication Strategies](#2.2) — The `Strategy` enum (`PUBLIC`, `COOKIE`, `HEADER/INTERCEPT`, `UI`, `LOCAL`), performance tradeoffs, and capability routing.
- [Browser Sessions, Tabs and Slots](#2.3) — Browser Bridge extension, session leases, foreground/background windows, and the slot scheduler (`OPENCLI_SITE_SLOTS`).
- [Template Engine and Expression Syntax](#2.4) — The `${{}}` syntax, pipeline variables, and `render()` / `evalExpr()` implementation.

---

## Adapters and the Registry

An **adapter** is the fundamental unit of functionality in OpenCLI. Each adapter defines how to retrieve data from a specific website endpoint or application, transforming it into a standardized CLI command [cli-manifest.json:1-31](). OpenCLI maintains a central registry of commands [src/registry.ts:125-130]().

The registration system supports a high-performance **Fast Path** via `cli-manifest.json` compiled by `src/build-manifest.ts`, which registers command definitions instantly without loading full implementations [src/discovery.ts:98-116](). When a command is invoked, the execution engine (`src/execution.ts`) validates arguments (`coerceAndValidateArgs`) and dispatches to either an imperative JavaScript function `func(args)` or `func(page, args)`, or executes a declarative pipeline [src/execution.ts:53-153]().

For details, see [Adapters and the Registry](#2.1).

**Adapter Discovery and Execution Flow**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
    A[""User Command""] --> B[""Fast Path Manifest""]
    end

    subgraph "Code_Entity_Space"
    B --> C[""loadFromManifest() in src/discovery.ts""]
    C --> D[""registerCommand() in src/registry.ts""]
    D --> E[""coerceAndValidateArgs() in src/execution.ts""]
    E --> F[""runCommand() in src/execution.ts""]
    end

    Sources: ["src/discovery.ts:122-161, src/registry.ts:131-157, src/execution.ts:53-153"]
```

---

## Authentication Strategies

The `Strategy` enum defines authentication tiers that balance performance against access requirements [src/registry.ts:7-13](). Strategies dictate whether commands execute in a lightweight Node.js context or inside an authenticated browser session via the Browser Bridge daemon [src/registry.ts:184-201]().

### Strategy Summary

| Strategy Enum | Auth Model | Execution Context | Description |
|---|---|---|---|
| `PUBLIC` | None | Node.js (Fastest) | Unauthenticated public APIs and public endpoints [src/registry.ts:8]() |
| `LOCAL` | Local file/env | Node.js | Local device or environment inspection [src/registry.ts:9]() |
| `COOKIE` | Session cookies | Browser Bridge | Reuses logged-in browser cookies [src/registry.ts:10]() |
| `INTERCEPT` | XHR / Store Tapping | Browser Bridge | Intercepts internal API payloads and responses [src/registry.ts:11]() |
| `UI` | DOM Automation | Browser Bridge | Drives UI interactions (click, type, navigate) [src/registry.ts:12]() |

For details, see [Authentication Strategies](#2.2).

**Strategy Routing to Execution Context**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
    NL1[""Public API Request""] --> S1[""Strategy.PUBLIC""]
    NL2[""Browser Login Session""] --> S2[""Strategy.COOKIE / INTERCEPT / UI""]
    end

    subgraph "Code_Entity_Space"
    S1 --> C1[""NonBrowserCommandFunc in src/registry.ts""]
    S2 --> C2[""browserSession() in src/runtime.ts""]
    end

    Sources: ["src/registry.ts:7-13, src/registry.ts:86-90, src/runtime.ts:60-82"]
```

---

## Browser Sessions, Tabs and Slots

OpenCLI implements a three-tier architecture connecting the CLI client, a local micro-daemon (`localhost:19825`), and the Chrome extension [src/runtime.ts:1-15](). Browser automation relies on named `--session` leases, ephemeral vs persistent `siteSession` lifecycles, and owned-tab cleanup (`OPENCLI_CLOSE_OWNED_TAB`) [README.md:124-140]().

To prevent site rate-limiting or concurrency contention, the `OPENCLI_SITE_SLOTS` scheduler queues concurrent requests per domain using `src/site-slots.ts` [src/execution.ts:33-34]().

For details, see [Browser Sessions, Tabs and Slots](#2.3).

**Browser Session and Slot Architecture**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
    NL[""Concurrent Browser Task""] --> S[""Site Slot Scheduler""]
    end

    subgraph "Code_Entity_Space"
    S --> C1[""acquireSiteSlot() in src/browser/daemon-client.ts""]
    C1 --> C2[""browserSession() in src/runtime.ts""]
    C2 --> C3[""BrowserBridge in src/browser/index.js""]
    end

    Sources: ["src/execution.ts:33-34, src/runtime.ts:1-15, src/browser/daemon-client.ts:34"]
```

---

## Template Engine and Expression Syntax

Pipeline adapters and declarative definitions utilize a `${{ }}` expression template syntax for dynamic argument resolution and data manipulation. The evaluation engine (`src/pipeline/template.ts`) binds variables such as `args`, `item`, `index`, and `data`, supporting pipe filters, path resolution, and arithmetic operations.

For details, see [Template Engine and Expression Syntax](#2.4).

**Template Evaluation Pipeline**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
    T[""Expression Template ${{ item.title }}""] --> E[""Template Evaluator""]
    end

    subgraph "Code_Entity_Space"
    E --> F[""render() / evalExpr() in src/pipeline/template.ts""]
    F --> G[""executePipeline() in src/pipeline/index.ts""]
    end

    Sources: ["src/execution.ts:28, src/registry.ts:49"]
```

---

## Core Entity Mapping

This diagram maps high-level OpenCLI concepts to their corresponding code entities in the codebase:

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
    NC1[""Adapter Registry""]
    NC2[""Authentication Tier""]
    NC3[""Browser Factory""]
    NC4[""Site Slot Queue""]
    end

    subgraph "Code_Entity_Space"
    CE1[""getRegistry() in src/registry.ts""]
    CE2[""Strategy enum in src/registry.ts""]
    CE3[""BrowserBridge in src/runtime.ts""]
    CE4[""acquireSiteSlot() in src/site-slots.ts""]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
    NC4 --> CE4

    Sources: ["src/registry.ts:7-13, src/registry.ts:159-161, src/runtime.ts:1-15, src/site-slots.ts"]
```

---

## Summary of Relationships

- **Adapters** are registered via `cli()` and stored in the central registry managed in `src/registry.ts` [src/registry.ts:125-157]().
- The **Strategy** assigned to an adapter determines execution routing, opting into `browserSession` execution when credentials or DOM interaction are required [src/registry.ts:184-201](), [src/runtime.ts:60-82]().
- **Browser Automation** coordinates through the daemon and `BrowserBridge` with concurrency managed by `acquireSiteSlot()` [src/runtime.ts:1-15](), [src/browser/daemon-client.ts:34]().
- **Pipelines and Templates** provide declarative transformation capabilities using `${{ }}` syntax processed via `src/pipeline/index.ts` [src/execution.ts:28]().

For deep dives into each sub-topic, see the child pages:
- [Adapters and the Registry](#2.1)
- [Authentication Strategies](#2.2)
- [Browser Sessions, Tabs and Slots](#2.3)
- [Template Engine and Expression Syntax](#2.4)

---

# Page: Adapters and the Registry

# Adapters and the Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cli-manifest.json](cli-manifest.json)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/adapters/index.md](docs/adapters/index.md)
- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [skills/opencli-usage/SKILL.md](skills/opencli-usage/SKILL.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)

</details>



## Purpose and Scope

This page covers OpenCLI's adapter system and command registry architecture. An **adapter** is the core abstraction that transforms websites and browser sessions into deterministic CLI commands. This section details what an adapter comprises, how the `cli({...})` registration API works in `src/registry.ts`, the distinction between `func(args)` and `func(page, args)`, command metadata properties, the pre-compiled `cli-manifest.json` fast path in `src/discovery.ts`, and the deprecation of YAML adapters in favor of JavaScript and TypeScript.

Sources: `[src/registry.ts:1-157]()`, `[src/discovery.ts:1-161]()`

---

## What is an Adapter?

An **adapter** is a self-contained module defining the interface, metadata, authentication strategy, and execution logic for a specific website capability. When a user runs a command like `opencli bilibili search --keyword opencli`, OpenCLI routes the invocation to the corresponding adapter module.

Each adapter encapsulates:
- **Metadata**: Target site, command name, human-readable description, and domain constraints `[src/registry.ts:38-45]()`.
- **Strategy & Access**: Authentication requirements and read/write access classification `[src/registry.ts:29,42,46]()`.
- **Arguments**: Strongly-typed CLI parameters with default values, validation rules, and help text `[src/registry.ts:15-24]()`.
- **Execution Logic**: Either an imperative `func` implementation or a declarative execution payload `[src/registry.ts:83,89]()`.
- **Output Columns**: Structured data field mappings for table formatting and serialization `[src/registry.ts:48]()`.

Sources: `[src/registry.ts:37-92]`, `[cli-manifest.json:1-65]()`

---

## The `cli({...})` Registration API

Commands are registered at runtime using the `cli()` function exported by `src/registry.ts`. To ensure commands registered across different plugin packages or module boundaries share a single source of truth, the registry uses `globalThis.__opencli_registry__` as a shared `Map` instance `[src/registry.ts:127-130]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserDef["Adapter Author Definition"]
        CommandCall["opencli <site> <name>"]
    end

    subgraph "Code Entity Space"
        CliFunc["cli(opts: CliOptions)"]
        RawCmd["RawCliCommand"]
        NormalizeCmd["normalizeCommand(cmd)"]
        SharedRegistry["globalThis.__opencli_registry__"]
        RegCmd["registerCommand(cmd)"]
        GetRegistry["getRegistry()"]
    end

    UserDef --> CliFunc
    CliFunc --> RawCmd
    RawCmd --> NormalizeCmd
    NormalizeCmd --> RegCmd
    RegCmd --> SharedRegistry
    CommandCall --> GetRegistry
    GetRegistry --> SharedRegistry

    style UserDef fill:#fff,stroke:#333,stroke-width:2px
    style CommandCall fill:#fff,stroke:#333,stroke-width:2px
    style CliFunc fill:#f9f,stroke:#333,stroke-width:2px
    style RawCmd fill:#f9f,stroke:#333,stroke-width:2px
    style NormalizeCmd fill:#f9f,stroke:#333,stroke-width:2px
    style SharedRegistry fill:#f9f,stroke:#333,stroke-width:2px
    style RegCmd fill:#f9f,stroke:#333,stroke-width:2px
    style GetRegistry fill:#f9f,stroke:#333,stroke-width:2px
```

When `cli(opts)` is invoked:
1. It constructs a `RawCliCommand` object from the provided `CliOptions` `[src/registry.ts:132-153]()`.
2. It passes the command to `registerCommand()`, which runs `normalizeCommand()` to decode authentication strategies and default behaviors `[src/registry.ts:155,184]()`.
3. It stores the resulting normalized command in the global registry `[src/registry.ts:127-130]()`.

Sources: `[src/registry.ts:127-157]`

---

## Function Signatures: `func(args)` vs `func(page, args)`

OpenCLI differentiates commands based on whether they require an active browser context. This distinction determines the parameters passed to the execution function:

- **Browser Commands (`browser: true` or derived from strategy)**: Receive an instance of `IPage` as their first argument and parsed command arguments (`CommandArgs`) as their second argument: `(page: IPage, kwargs: CommandArgs, debug?: boolean) => Promise<unknown>` `[src/registry.ts:27,83]()`.
- **Non-Browser Commands (`browser: false`, e.g., `PUBLIC` or `LOCAL` strategy)**: Receive only parsed arguments (`CommandArgs`) and an optional debug flag: `(kwargs: CommandArgs, debug?: boolean) => Promise<unknown>` `[src/registry.ts:28,89]()`.

During execution, `runCommandFunc()` inspects the command configuration and manages browser sessions before invoking the handler `[src/execution.ts:155-156]()`.

Sources: `[src/registry.ts:27-90]`, `[src/execution.ts:155-156]()`

---

## Command Metadata Fields

Every adapter command is defined with rich metadata that drives CLI help generation, argument coercion, authorization routing, and output formatting. The core properties defined on `BaseCliCommand` include:

| Metadata Field | Type | Description |
|----------------|------|-------------|
| `site` | `string` | The parent service namespace (e.g., `'12306'`, `'github'`, `'bilibili'`) `[src/registry.ts:38]()`. |
| `name` | `string` | The subcommand name (e.g., `'search'`, `'hot'`, `'login'`) `[src/registry.ts:39]()`. |
| `domain` | `string` | The target website domain used for cookie scoping and pre-navigation `[src/registry.ts:45]()`. |
| `args` | `Arg[]` | Array of argument definitions specifying name, type (`int`, `str`, `bool`), default values, and help descriptions `[src/registry.ts:15-24,47]()`. |
| `columns` | `string[]` | Ordered list of keys extracted from result rows for tabular formatting (`-f table`) `[src/registry.ts:48]()`. |
| `access` | `'read' \| 'write'` | Security categorization indicating whether the command reads data or performs write actions `[src/registry.ts:29,42]()`. |
| `siteSession` | `'ephemeral' \| 'persistent'` | Controls whether the browser session container is isolated per-run or persisted across calls `[src/registry.ts:30,70-71]()`. |

Sources: `[src/registry.ts:37-78]`, `[cli-manifest.json:1-65]()`

---

## The `cli-manifest.json` Fast Path

To prevent the performance overhead of statically importing hundreds of TypeScript adapter modules during CLI cold-start, OpenCLI implements a manifest fast path.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Invocation["User executes 'opencli <site> <cmd>'"]
    end

    subgraph "Code Entity Space"
        MainEntry["src/main.ts (CLI entrypoint)"]
        DiscoverClis["discoverClis(dirs)"]
        LoadManifest["loadFromManifest(manifestPath, clisDir)"]
        ManifestJson["cli-manifest.json"]
        LazyRegister["registerCommand() with _lazy: true"]
        RunCommand["runCommand() triggers import(modulePath)"]
    end

    Invocation --> MainEntry
    MainEntry --> DiscoverClis
    DiscoverClis --> LoadManifest
    LoadManifest --> ManifestJson
    ManifestJson --> LazyRegister
    LazyRegister --> RunCommand

    style Invocation fill:#fff,stroke:#333,stroke-width:2px
    style MainEntry fill:#f9f,stroke:#333,stroke-width:2px
    style DiscoverClis fill:#f9f,stroke:#333,stroke-width:2px
    style LoadManifest fill:#f9f,stroke:#333,stroke-width:2px
    style ManifestJson fill:#f9f,stroke:#333,stroke-width:2px
    style LazyRegister fill:#f9f,stroke:#333,stroke-width:2px
    style RunCommand fill:#f9f,stroke:#333,stroke-width:2px
```

1. **Build-Time Compilation**: `src/build-manifest.ts` scans all adapter files matching module patterns and extracts their metadata into a pre-compiled `cli-manifest.json` file `[src/build-manifest.ts:46-131]()`.
2. **Instant Registration**: `src/discovery.ts` reads `cli-manifest.json` and registers every command with the `_lazy: true` internal flag `[src/discovery.ts:122-155]()`.
3. **Lazy Module Loading**: Adapter implementation modules are only imported dynamically via `import()` when the user explicitly invokes that specific command `[src/execution.ts:107-138]()`.

Sources: `[src/build-manifest.ts:1-131]`, `[src/discovery.ts:122-161]`, `[src/execution.ts:107-138]()`

---

## Deprecation of YAML Adapters

Earlier versions of OpenCLI supported declarative YAML-based adapters for simple API fetches and DOM evaluations. However, YAML adapters have been fully deprecated and removed in favor of JavaScript and TypeScript adapters.

The reasons for deprecating YAML adapters include:
- **Type Safety and Complexity**: Modern site adapters require sophisticated multi-step workflows, cryptographic signing (such as Bilibili WBI), session cookie management, and error handling that cannot be expressed robustly in static configuration files.
- **Maintainability**: TypeScript adapters allow direct integration with helper functions, shared authentication strategies, and robust test suites under `clis/*/__fixtures__`.
- **Manifest Uniformity**: Transitioning exclusively to JS/TS modules simplifies discovery and manifest compilation in `src/build-manifest.ts`. Legacy `.yaml` or `.yml` files in adapter roots are ignored during registry discovery `[src/discovery.ts:31-32]()`.

Sources: `[src/discovery.ts:31-32]`

---

# Page: Authentication Strategies

# Authentication Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/_shared/site-auth.js](clis/_shared/site-auth.js)
- [clis/_shared/site-auth.test.js](clis/_shared/site-auth.test.js)
- [clis/bilibili/auth.js](clis/bilibili/auth.js)
- [clis/douyin/auth.js](clis/douyin/auth.js)
- [clis/github/auth.js](clis/github/auth.js)
- [clis/twitter/auth.js](clis/twitter/auth.js)
- [clis/twitter/auth.test.js](clis/twitter/auth.test.js)
- [clis/xiaohongshu/auth.js](clis/xiaohongshu/auth.js)
- [docs/adapters/browser/github.md](docs/adapters/browser/github.md)
- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/capabilityRouting.test.ts](src/capabilityRouting.test.ts)
- [src/capabilityRouting.ts](src/capabilityRouting.ts)
- [src/commands/auth.test.ts](src/commands/auth.test.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/pipeline/executor.test.ts](src/pipeline/executor.test.ts)
- [src/pipeline/executor.ts](src/pipeline/executor.ts)
- [src/pipeline/registry.ts](src/pipeline/registry.ts)
- [src/pipeline/steps/download.test.ts](src/pipeline/steps/download.test.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)

</details>



This page details OpenCLI's authentication and execution framework, defining how commands interact with target websites across different security and isolation models. It covers the `Strategy` enum (`PUBLIC`, `LOCAL`, `COOKIE`, `INTERCEPT`, `UI`), performance and authentication tradeoffs, capability routing, browser session lifecycle requirements, and the shared site-auth helpers located in `clis/_shared/`.

---

## Strategy Enum and Core Tiers

OpenCLI defines five execution strategies in the `Strategy` enum, ranging from unauthenticated local operations to full browser UI automation [src/registry.ts:7-13]():

1. `PUBLIC`: Unauthenticated public APIs or static requests requiring no session context [src/registry.ts:8]().
2. `LOCAL`: Local operations that execute entirely within the CLI runtime without network or browser dependencies [src/registry.ts:9]().
3. `COOKIE`: Browser session cookie authentication leveraging existing logged-in browser profiles [src/registry.ts:10]().
4. `INTERCEPT`: XHR/network request interception and framework store tapping (Pinia/Vuex) for signed or proprietary protocols [src/registry.ts:11]().
5. `UI`: Full browser DOM automation via direct interaction (clicking, typing, filling forms) when APIs or intercepts are unavailable [src/registry.ts:12]().

### Natural Language to Code Entity Space: Execution Flow

This diagram bridges conceptual strategy tiers to the internal classes and functions handling command execution and session routing.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["Tier1:PUBLIC/LOCAL"]
        T2["Tier2:COOKIE"]
        T3["Tier3:INTERCEPT"]
        T4["Tier4:UI"]
    end

    subgraph "CodeEntitySpace_Execution"
        Execute["executeCommand() in src/execution.ts"]
        CheckBrowser["shouldUseBrowserSession() in src/capabilityRouting.ts"]
        RunCmd["runCommand() in src/execution.ts"]
        ResolveNav["normalizeCommand() in src/registry.ts"]
    end

    subgraph "CodeEntitySpace_Runtime"
        Sess["browserSession() in src/runtime.ts"]
        Factory["getBrowserFactory() in src/runtime.ts"]
        Bridge["BrowserBridge / CDPBridge"]
    end

    T1 --> Execute
    T2 & T3 & T4 --> Execute
    Execute --> CheckBrowser
    
    CheckBrowser -->|"false"| RunCmd
    CheckBrowser -->|"true"| Sess
    
    ResolveNav --> Sess
    Sess --> Factory
    Factory --> Bridge
    Bridge --> RunCmd
```
**Sources:** [src/registry.ts:7-13](), [src/registry.ts:184-199](), [src/execution.ts:100-153](), [src/runtime.ts:11-15](), [src/runtime.ts:60-82]()

---

## Strategy Tradeoffs and Runtime Characteristics

The selected strategy dictates performance overhead, startup latency, and authentication complexity. 

| Strategy Enum | Browser Required | Domain Pre-nav | Typical Use Case | Tradeoffs |
|---------------|------------------|----------------|------------------|-----------|
| `PUBLIC` | No | No | Public APIs, RSS, static endpoints | Fastest execution, zero setup, but limited to public data. |
| `LOCAL` | No | No | Meta commands, diagnostics, local cache | Instant execution, isolated from network/browser state. |
| `COOKIE` | Yes | Yes (Domain) | Authenticated APIs using browser cookies | High fidelity, uses user session, requires browser daemon/bridge. |
| `INTERCEPT` | Yes | Optional | GraphQL, signed API requests, store tapping | Bypasses complex request signing, but sensitive to UI/API changes. |
| `UI` | Yes | Optional | Automated publishing, messaging, forms | Works when no API exists, but slower and more fragile against DOM changes. |

**Performance Note:** `PUBLIC` and `LOCAL` strategies bypass browser initialization entirely, executing directly via Node.js network primitives. `COOKIE`, `INTERCEPT`, and `UI` strategies require a browser context via `BrowserBridge`, incurring connection overhead and session slot management.

**Sources:** [src/registry.ts:7-13](), [src/registry.ts:184-199](), [src/runtime.ts:11-82]()

---

## Strategy-Driven Capability Routing and Browser Sessions

During command normalization (`normalizeCommand`), the strategy is decoded into concrete runtime execution flags (`browser`, `navigateBefore`) [src/registry.ts:171-199]():

1. **Capability Check**: `shouldUseBrowserSession(cmd)` evaluates whether the command requires a browser context based on its resolved configuration [src/execution.ts:30]().
2. **Factory Resolution**: `getBrowserFactory()` selects either `BrowserBridge` or `CDPBridge` depending on whether an explicit CDP endpoint (`OPENCLI_CDP_ENDPOINT`) is configured [src/runtime.ts:12-15]().
3. **Session Lease**: `browserSession()` establishes a connection to the daemon, securing a tab lease and applying profile routing (`contextId`, `session`) [src/runtime.ts:60-82]().
4. **Pre-navigation**: If `navigateBefore` is configured as a URL string (common for `COOKIE` strategies), the page navigates to that domain before executing the adapter logic, ensuring origin-specific cookies and `localStorage` are active [src/registry.ts:191-199](), [src/execution.ts:7-11]().

### Strategy Routing Architecture

```mermaid
graph LR
    Cmd["CliCommand"] --> Norm["normalizeCommand() in src/registry.ts"]
    Norm --> Check["shouldUseBrowserSession()"]
    Check -->|"false"| Direct["Direct Node Execution"]
    Check -->|"true"| Factory["getBrowserFactory() in src/runtime.ts"]
    Factory --> Bridge["BrowserBridge.connect()"]
    Bridge --> Nav["Pre-navigate Domain"]
    Nav --> Exec["Adapter Function / Pipeline"]
```
**Sources:** [src/registry.ts:171-199](), [src/execution.ts:1-38](), [src/runtime.ts:11-82](), [src/capabilityRouting.ts:1-20]()

---

## Shared Site-Auth Helpers in `clis/_shared`

OpenCLI centralizes common authentication verification and token refresh routines in shared modules under `clis/_shared/` (e.g., `site-auth.js` and family-specific auth helpers like `clis/twitter/auth.js` and `clis/bilibili/auth.js`).

### Key Functions and Metadata
Adapters that require login status checking attach `authStatus` metadata to their command definitions [src/registry.ts:32-35](), [src/registry.ts:76-77]():
- `quickCheck`: A lightweight browser command function (`BrowserCommandFunc`) that inspects DOM state, cookies, or local storage to verify if the session is currently authenticated [src/registry.ts:33]().
- `refresh`: A browser command function that automates token refresh or prompts re-authentication flows when a session expires [src/registry.ts:34]().

These helpers integrate with meta-commands such as `opencli auth status` and `opencli auth refresh`, allowing agents and users to validate credentials before executing complex write or scrape pipelines.

**Sources:** [src/registry.ts:32-37](), [src/registry.ts:76-78](), [clis/_shared/site-auth.js:1-50](), [clis/twitter/auth.js:1-30]()

---

# Page: Browser Sessions, Tabs and Slots

# Browser Sessions, Tabs and Slots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [docs/guide/browser-bridge.md](docs/guide/browser-bridge.md)
- [docs/guide/troubleshooting.md](docs/guide/troubleshooting.md)
- [docs/zh/guide/browser-bridge.md](docs/zh/guide/browser-bridge.md)
- [src/browser.test.ts](src/browser.test.ts)
- [src/browser/bridge.ts](src/browser/bridge.ts)
- [src/browser/daemon-client.test.ts](src/browser/daemon-client.test.ts)
- [src/browser/discover.ts](src/browser/discover.ts)
- [src/browser/index.ts](src/browser/index.ts)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/commands/daemon.test.ts](src/commands/daemon.test.ts)
- [src/commands/daemon.ts](src/commands/daemon.ts)
- [src/daemon-utils.ts](src/daemon-utils.ts)
- [src/daemon.test.ts](src/daemon.test.ts)
- [src/daemon.ts](src/daemon.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/doctor.test.ts](src/doctor.test.ts)
- [src/doctor.ts](src/doctor.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)

</details>



## Purpose and Scope

This document details OpenCLI's browser session, tab leasing, and concurrency control architecture. Powered by the **Browser Bridge** Chrome extension and a local micro-daemon (`src/daemon.ts`), OpenCLI manages browser automation tasks through named session leases, window mode routing, ephemeral versus persistent site sessions, owned-tab cleanup, and per-site slot scheduling.

This page covers:
- Named `--session` leases and session write serialization via `SessionLeaseRegistry`.
- Foreground and background automation window modes (`BrowserWindowMode`).
- Ephemeral versus persistent `siteSession` execution models (`SiteSessionMode`).
- Owned-tab cleanup rules driven by `OPENCLI_CLOSE_OWNED_TAB`.
- The `OPENCLI_SITE_SLOTS` concurrency scheduler implemented in `site-slots.ts` and `src/daemon.ts`.

---

## Session Architecture and Code Entity Mapping

The browser automation bridge coordinates CLI commands with active Chrome extension sockets. The following diagram maps the natural language concepts of session and slot management to their concrete implementation classes and source files.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Daemon["Micro-Daemon Server"]
        SessionLease["Session Write Lease"]
        SlotScheduler["Site Slot Scheduler"]
        Bridge["Browser Factory"]
    end

    subgraph "Code Entity Space"
        DaemonTS["src/daemon.ts"]
        LeaseReg["SessionLeaseRegistry<br/>(src/daemon.ts:93-96)"]
        SlotSch["SiteSlotScheduler & SlotAdmission<br/>(src/site-slots.ts & src/daemon.ts:96-108)"]
        BrowserBridge["BrowserBridge & CDPBridge<br/>(src/browser/index.ts)"]
    end

    Daemon --> DaemonTS
    SessionLease --> LeaseReg
    SlotScheduler --> SlotSch
    Bridge --> BrowserBridge
```

**Diagram: Natural Language to Code Entities for Session Control**

**Sources:** [src/daemon.ts:93-108](), [src/browser/index.ts:1-1]()

---

## Named `--session` Leases and Write Serialization

When running browser automation or adapter commands, users can isolate execution using explicit session identifiers via the `--session` flag. 

To prevent race conditions where multiple concurrent CLI processes attempt to mutate the same browser tab or context simultaneously, the daemon implements a write lease mechanism:
- **Write Leases**: One logical write lease is permitted per `(contextId, surface, session)` tuple `[src/daemon.ts:89-91]`.
- **Session Registry**: Managed by `SessionLeaseRegistry`, leases ensure that adapter commands execute sequentially within a named session `[src/daemon.ts:93-96]`.
- **Heartbeats and TTL**: While a command is actively pending, its lease holder is treated as active. Settling a command refreshes the lease expiration timer `[src/daemon.ts:121-123]`.
- **Busy Rejection**: If a session is currently locked by another command process, the daemon rejects the execution with a session busy failure containing the active holder's process details `[src/daemon.ts:42-45]`, `[src/browser/daemon-client.ts:14-14]`.

**Sources:** [src/daemon.ts:40-45](), [src/daemon.ts:89-123](), [src/browser/daemon-client.ts:14-14]()

---

## Automation Windows: Foreground vs. Background

Commands that require visual observation or user intervention (such as authentication flows or UI checks) operate within specific browser window modes (`BrowserWindowMode`).

- **Window Modes**: The runtime supports `'foreground'` and `'background'` window configurations `[src/runtime.ts:17-18]`.
- **Default Window Mode**: Adapters can declare a `defaultWindowMode` in their command definitions to force UI visibility when necessary `[src/registry.ts:72-73]`.
- **Factory Propagation**: Options like `windowMode` are threaded through `BrowserBridge.connect()` and the `browserSession()` helper utility `[src/runtime.ts:55-77]`.

**Sources:** [src/runtime.ts:17-77](), [src/registry.ts:72-73]()

---

## Ephemeral vs. Persistent `siteSession`

Adapter commands interact with websites across two distinct session lifecycles governed by `SiteSessionMode` (`'ephemeral'` or `'persistent'`) `[src/registry.ts:30-30]`:

- **Ephemeral Sessions (`ephemeral`)**: The browser context, state, or temporary tab is torn down or released immediately after the command execution completes.
- **Persistent Sessions (`persistent`)**: The underlying site session, cookies, and page references are maintained across multiple command invocations within the same session lease.
- **Lease Release**: When a persistent session operation finishes, `releaseSiteSessionLease` signals the daemon to release resources or hold state depending on the adapter's declared metadata `[src/execution.ts:34-34]`.

**Sources:** [src/registry.ts:30-30](), [src/execution.ts:34-34]()

---

## Tab Ownership and Cleanup (`OPENCLI_CLOSE_OWNED_TAB`)

When automation commands spawn new tabs or manage navigation windows, OpenCLI tracks tab ownership to maintain a clean browser workspace.

- **Owned Tabs**: Tabs created explicitly during a command's execution pipeline are marked as owned resources.
- **Cleanup Configuration**: The environment variable `OPENCLI_CLOSE_OWNED_TAB` (along with programmatic options) controls whether owned tabs are automatically closed upon command completion or preserved for inspection `[src/main.ts:150-155]`.
- **Implementation**: The execution lifecycle guarantees that tab teardown occurs safely even if pipeline steps encounter runtime errors or timeouts `[src/execution.ts:28-34]`.

**Sources:** [src/execution.ts:28-34](), [src/main.ts:150-155]()

---

## The Slot Scheduler (`OPENCLI_SITE_SLOTS`)

To manage concurrency limits per target website (preventing rate-limiting or resource exhaustion when running batch or pipeline commands), OpenCLI incorporates a slot scheduler (`site-slots.ts`) `[src/daemon.ts:46-46]`.

```mermaid
sequenceDiagram
    participant CLI as "CLI Execution"
    participant Daemon as "daemon.ts"
    participant Scheduler as "SiteSlotScheduler<br/>(site-slots.ts)"
    participant Extension as "Extension Bridge"

    CLI->>Daemon: POST /command (acquire slot for site)
    Daemon->>Scheduler: acquireSiteSlot(runId, sitePolicy)
    alt Slots Available
        Scheduler--->Daemon: Admission Granted
        Daemon->>Extension: Dispatch WebSocket Command
        Extension--->Daemon: Return Execution Result
        Daemon->>Scheduler: onWorkSettled(runId)
        Scheduler--->Daemon: Release Slot
        Daemon--->CLI: Return HTTP Response
    else Slots Exhausted
        Scheduler--->Daemon: Queue Request (Pending)
        Note over Daemon,Scheduler: Request waits in HTTP connection pool until slot frees up
    end
```

**Diagram: Slot Admission and Concurrency Flow**

- **Scheduler Classes**: `SiteSlotScheduler` manages allocation pools per site, while `SlotAdmission` coordinates incoming HTTP command requests with queue timeouts and admission policies `[src/daemon.ts:96-107]`.
- **Environment Configuration**: The scheduler behavior can be tuned or inspected via `OPENCLI_SITE_SLOTS` and associated timeout policies `[src/execution.ts:33-33]`.
- **Pending Work Tracking**: The daemon monitors running execution IDs (`runId`) to ensure slots are held as long as background work or retries remain active `[src/daemon.ts:109-115]`.

**Sources:** [src/daemon.ts:46-46](), [src/daemon.ts:96-115](), [src/execution.ts:33-33]()

---

# Page: Template Engine and Expression Syntax

# Template Engine and Expression Syntax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/reddit/subscribed.js](clis/reddit/subscribed.js)
- [clis/reddit/subscribed.test.js](clis/reddit/subscribed.test.js)
- [src/browser/stealth.test.ts](src/browser/stealth.test.ts)
- [src/browser/stealth.ts](src/browser/stealth.ts)
- [src/interceptor.ts](src/interceptor.ts)
- [src/pipeline/steps/browser.ts](src/pipeline/steps/browser.ts)
- [src/pipeline/steps/fetch.test.ts](src/pipeline/steps/fetch.test.ts)
- [src/pipeline/steps/fetch.ts](src/pipeline/steps/fetch.ts)
- [src/pipeline/steps/transform.ts](src/pipeline/steps/transform.ts)
- [src/pipeline/template.test.ts](src/pipeline/template.test.ts)
- [src/pipeline/template.ts](src/pipeline/template.ts)
- [src/pipeline/transform.test.ts](src/pipeline/transform.test.ts)
- [src/utils.test.ts](src/utils.test.ts)
- [src/utils.ts](src/utils.ts)

</details>



The template engine provides dynamic expression evaluation within pipeline adapters and steps using the `${{ }}` syntax. It enables parameter substitution, field mapping, filtering, and data transformation without requiring custom JavaScript code. The engine is central to OpenCLI's declarative adapter model, allowing adapters to execute robust workflows entirely via pipelines.

---

## Expression Syntax Overview

Template expressions use the delimiter `${{ <expression> }}` and appear in three distinct contexts:

1.  **Full expression**: The entire string is a single expression, returning its native evaluation type (e.g., `number`, `Array`, `boolean`, or `object`).
2.  **Inline expression**: Embedded within text, returning a string representation of the evaluated result.
3.  **Multiple expressions**: Multiple expressions within a single string, each evaluated and concatenated.

```yaml
# Full expression - returns native integer
limit: ${{ args.limit }}

# Inline expression - returns string
url: https://api.example.com?q=${{ args.keyword }}

# Multiple expressions - returns concatenated string
title: ${{ item.rank }}: ${{ item.title }}
```

The distinction is critical because full expressions preserve data types, while inline or multiple expressions coerce output to strings. The engine uses regular expressions to detect full matches before deciding whether to perform interpolation or return native evaluated types directly [src/pipeline/template.ts:18-33]().

Sources: [src/pipeline/template.ts:18-33](), [src/pipeline/template.test.ts:127-156]()

---

## Template Rendering Flow

The `render()` function is the primary entry point for processing template strings [src/pipeline/template.ts:18](). It evaluates whether to return a raw value, execute path resolution, or fall back to a sandboxed JavaScript evaluation via `evalExpr()` [src/pipeline/template.ts:35-67]().

Title: "Template rendering decision flow"
```mermaid
graph TB
    Input["Template Value<br/>(from pipeline/YAML)"]
    TypeCheck{"Value Type?"}
    
    Input --> TypeCheck
    
    TypeCheck -->|"Non-string"| Passthrough["Return value as-is"]
    TypeCheck -->|"String"| PatternMatch{"Pattern Match"}
    
    PatternMatch -->|"Full: ^\$\{\{ expr \}\}$"| EvalFull["evalExpr(expr, ctx)<br/>Return native type"]
    PatternMatch -->|"Inline/Multiple"| ReplaceAll["Replace all \$\{\{ \}\}<br/>Return interpolated string"]
    PatternMatch -->|"No \$\{\{ \}\}"| ReturnString["Return original string"]
    
    EvalFull --> EvalExpr["evalExpr()"]
    ReplaceAll --> EvalExpr
    
    subgraph "evalExpr_execution"
        EvalExpr --> PipeCheck{"Contains '|'?"}
        PipeCheck -->|"Yes (not '||')"| PipeChain["Parse pipe filters<br/>Apply sequentially"]
        PipeCheck -->|"No"| LitCheck{"Literal?"}
        
        LitCheck -->|"Quoted/Numeric"| FastPath["Return primitive literal"]
        LitCheck -->|"No"| PathResolve["resolvePath()"]
        
        PathResolve -->|"Found"| Result["Return resolved value"]
        PathResolve -->|"Undefined/Null"| VMFallback["evalJsExpr()<br/>(sandboxed fallback)"]
    end
    
    PipeChain --> Result
    FastPath --> Result
    VMFallback --> Result
    ReturnString --> Result
    Passthrough --> Result
```

Sources: [src/pipeline/template.ts:18-67](), [src/pipeline/template.test.ts:38-124]()

---

## Render Context Variables

The `RenderContext` interface defines the scope of variables available during template evaluation [src/pipeline/template.ts:7-13](). These variables are populated by the pipeline execution engine [src/pipeline/executor.ts:20-27]() and step handlers like `stepMap` [src/pipeline/steps/transform.ts:44]().

| Variable | Type | Scope | Description | Example Access |
| :--- | :--- | :--- | :--- | :--- |
| `args` | `Record<string, unknown>` | Global | Command-line arguments and flags | `${{ args.limit }}` |
| `item` | `unknown` | Iteration | Current item in `map` or `filter` steps | `${{ item.title }}` |
| `index` | `number` | Iteration | Zero-based iteration index | `${{ index + 1 }}` |
| `data` | `unknown` | Pipeline | Current data payload flowing through the pipeline | `${{ data.items }}` |
| `root` | `unknown` | Iteration | Original root data before any `select` narrowing | `${{ root.summary }}` |

Title: "RenderContext variable availability across code entities"
```mermaid
graph LR
    subgraph "RenderContext_Definition"
        Args["args:<br/>Record&lt;string, unknown&gt;"]
        Data["data:<br/>unknown"]
        Item["item:<br/>unknown"]
        Index["index:<br/>number"]
        Root["root:<br/>unknown"]
    end
    
    subgraph "Pipeline_Step_Handlers"
        AllSteps["stepFetch<br/>stepNavigate<br/>stepEvaluate<br/>stepClick<br/>stepType<br/>stepFill<br/>stepWait<br/>stepPress"]
        MapFilter["stepMap<br/>stepFilter<br/>stepLimit"]
    end
    
    Args --> AllSteps
    Data --> AllSteps
    Item --> MapFilter
    Index --> MapFilter
    Root --> MapFilter
```

Sources: [src/pipeline/template.ts:7-13](), [src/pipeline/steps/transform.ts:24-54](), [src/pipeline/steps/fetch.ts:124-162]()

---

## Path Resolution Algorithm

The `resolvePath()` function resolves dot-notation property chains using a multi-stage lookup strategy [src/pipeline/template.ts:153-175](). If no explicit root identifier (such as `args.` or `item.`) is provided, lookup defaults to the `item` scope [src/pipeline/template.ts:168]().

### Resolution Rules

1.  **Explicit Root Prefix**: `args.limit`, `item.title`, `data.items`, `root.items`, `index` [src/pipeline/template.ts:163-167]().
2.  **Implicit Item Fallback**: `title` resolves directly to `item.title` [src/pipeline/template.ts:168]().
3.  **Nested Property Traversal**: `args.query.keyword` traverses `args['query']['keyword']` [src/pipeline/template.ts:169-173]().
4.  **Array Indexing**: `data.0` evaluates to array index `data[0]` [src/pipeline/template.ts:171]().

Title: "Path resolution algorithm in resolvePath"
```mermaid
graph TB
    PathStr["Path String<br/>(e.g., 'args.query.keyword')"]
    
    PathStr --> Split["Split by '.'"]
    
    Split --> RootCheck{"Root Name?"}
    
    RootCheck -->|"'args'"| ArgsRoot["obj = ctx.args<br/>rest = parts[1:]"]
    RootCheck -->|"'item'"| ItemRoot["obj = ctx.item<br/>rest = parts[1:]"]
    RootCheck -->|"'data'"| DataRoot["obj = ctx.data<br/>rest = parts[1:]"]
    RootCheck -->|"'root'"| GlobalRoot["obj = ctx.root<br/>rest = parts[1:]"]
    RootCheck -->|"'index'"| IndexRoot["return ctx.index"]
    RootCheck -->|"Other"| ImplicitItem["obj = ctx.item<br/>rest = parts"]
    
    ArgsRoot --> Traverse
    ItemRoot --> Traverse
    DataRoot --> Traverse
    GlobalRoot --> Traverse
    ImplicitItem --> Traverse
    
    subgraph "resolvePath_Traversal"
        Traverse["For each part in rest:"]
        Traverse --> TypeCheck{"obj type?"}
        
        TypeCheck -->|"Object (isRecord)"| ObjAccess["obj = obj[part]"]
        TypeCheck -->|"Array + digit part"| ArrAccess["obj = obj[parseInt(part)]"]
        TypeCheck -->|"Neither"| ReturnNull["return null"]
    end
    
    ObjAccess --> Traverse
    ArrAccess --> Traverse
    ReturnNull --> End["Return result"]
    IndexRoot --> End
```

Sources: [src/pipeline/template.ts:153-175](), [src/pipeline/template.test.ts:8-36]()

---

## Pipe Filters

Pipe filters transform values using the `|` operator [src/pipeline/template.ts:44](). Filters can be chained sequentially from left to right. The engine splits on single pipes while ignoring double pipes (`||`) to avoid conflicts with logical OR operators [src/pipeline/template.ts:44]().

### Supported Filters

| Filter | Syntax | Description | Implementation |
| :--- | :--- | :--- | :--- |
| `default` | `default(val)` | Fallback if value is null/undefined/empty | [src/pipeline/template.ts:82-89]() |
| `join` | `join(sep)` | Join array elements into string | [src/pipeline/template.ts:90-91]() |
| `upper` | `upper` | Convert string to uppercase | [src/pipeline/template.ts:92-93]() |
| `lower` | `lower` | Convert string to lowercase | [src/pipeline/template.ts:94-95]() |
| `truncate` | `truncate(n)` | Truncate string to `n` chars + `...` | [src/pipeline/template.ts:98-101]() |
| `trim` | `trim` | Strip leading and trailing whitespace | [src/pipeline/template.ts:96-97]() |
| `replace` | `replace(o,n)` | Replace substring occurrences | [src/pipeline/template.ts:102-106]() |
| `keys` | `keys` | Return object keys as an array | [src/pipeline/template.ts:107-108]() |
| `length` | `length` | Return array or string length | [src/pipeline/template.ts:109-110]() |
| `json` | `json` | Serialize value to JSON string | [src/pipeline/template.ts:115-116]() |
| `slugify` | `slugify` | Convert string to URL-safe slug | [src/pipeline/template.ts:117-124]() |
| `sanitize` | `sanitize` | Remove invalid filename characters | [src/pipeline/template.ts:125-130]() |
| `basename` | `basename` | Extract filename from path or URL | [src/pipeline/template.ts:138-143]() |
| `ext` | `ext` | Extract file extension | [src/pipeline/template.ts:131-137]() |
| `urlencode` | `urlencode` | URL encode string | [src/pipeline/template.ts:144-145]() |
| `urldecode` | `urldecode` | URL decode string | [src/pipeline/template.ts:146-147]() |

Sources: [src/pipeline/template.ts:75-151](), [src/pipeline/template.test.ts:100-124]()

---

## Complex Expressions and Sandboxing

When expressions exceed simple path resolution (e.g., arithmetic, logical fallback chains, ternary operations, or method calls), the engine evaluates them as JavaScript expressions [src/pipeline/template.ts:64-66]().

### Capabilities and Examples
- **Arithmetic**: `${{ index + 1 }}` or `${{ item.score * 10 }}` [src/pipeline/template.test.ts:48-52]()
- **Logical Fallbacks**: `${{ item.name || args.default_name || 'N/A' }}` [src/pipeline/template.test.ts:54-84]()
- **Ternary Logic**: `${{ args.kind === 'tech' ? 'technology' : args.kind }}` [src/pipeline/template.test.ts:91-93]()
- **Built-in Methods**: `${{ encodeURIComponent(args.keyword) }}` [src/pipeline/template.test.ts:88-90]()

Sources: [src/pipeline/template.ts:64-67](), [src/pipeline/template.test.ts:48-99]()

---

## Integration in Pipeline Steps

Pipeline execution steps heavily rely on `render()` and `evalExpr()` for context-aware data transformation:
- **`stepMap`**: Evaluates templates for each mapped object key against `RenderContext` containing `args`, `data`, `root`, `item`, and `index` [src/pipeline/steps/transform.ts:24-49]().
- **`stepFilter`**: Evaluates truthiness via `evalExpr()` for each collection element [src/pipeline/steps/transform.ts:51-54]().
- **`stepLimit`**: Renders dynamic limit parameters [src/pipeline/steps/transform.ts:68-71]().
- **`stepFetch`**: Renders request URLs, headers, and bodies, supporting batch iterations over array data [src/pipeline/steps/fetch.ts:33-64]() and [src/pipeline/steps/fetch.ts:124-162]().

Sources: [src/pipeline/steps/transform.ts:10-71](), [src/pipeline/steps/fetch.ts:33-162]()

---

# Page: Using OpenCLI

# Using OpenCLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cli-manifest.json](cli-manifest.json)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/adapters/index.md](docs/adapters/index.md)
- [skills/opencli-usage/SKILL.md](skills/opencli-usage/SKILL.md)
- [src/commanderAdapter.test.ts](src/commanderAdapter.test.ts)
- [src/commanderAdapter.ts](src/commanderAdapter.ts)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/output.test.ts](src/output.test.ts)
- [src/output.ts](src/output.ts)
- [tests/e2e/management.test.ts](tests/e2e/management.test.ts)

</details>



This page covers how to execute commands with OpenCLI once it is installed and configured. It provides a high-level overview of discovering and running built-in site adapters, configuring output formats for AI agents and humans, and utilizing management commands for system administration.

For installation instructions, see [Installation and Setup](#1.1). For creating custom adapters, see [Adapter Development Guide](#5).

---

## 3.1 Built-in Commands Reference

OpenCLI includes over 170 built-in site adapters located in the `clis/` directory [docs/adapters/index.md:7-27](), [cli-manifest.json:1-30]() that convert popular websites and web services into deterministic CLI commands. These adapters span social platforms, AI assistants, e-commerce, travel, and finance, supporting both anonymous public endpoints and authenticated browser sessions via the `cli({...})` registry [cli-manifest.json:8-37]().

Capabilities can be dynamically discovered using paginated listing commands (`opencli list`) which return compact summaries of matching commands without flooding context [README.md:36](), [skills/opencli-usage/SKILL.md:17-19](). For a comprehensive catalog of adapter families, command references, and documentation pointers, see [Built-in Commands Reference](#3.1).

Sources: `cli-manifest.json:1-30](), [docs/adapters/index.md:7-27](), [README.md:36](), [skills/opencli-usage/SKILL.md:17-19]()

---

## 3.2 Output Formats and Options

OpenCLI implements a JSON-by-default agent contract where commands return structured JSON envelopes (`{ "ok": true, "data": ... }` or `{ "ok": false, "error": ... }`) [README.md:21-27](). When invoked interactively by humans in a TTY environment, output automatically renders into formatted tables via `cli-table3` [src/output.ts:6-65](), YAML, Markdown, CSV, or plain text [src/output.ts:31-41](). If standard output is not connected to a TTY, OpenCLI automatically downgrades formatting to the JSON contract unless explicitly overridden [src/output.test.ts:30-36]().

Title: Output Rendering Flow
```mermaid
graph TB
    Data["CommandResult"] --> FormatCheck{"FormatSelector<br/>[src/output.ts]"}
    FormatCheck -->|"-f json / Non-TTY"| JSON["JsonEnvelope<br/>[src/command-output.ts]"]
    FormatCheck -->|"-f table"| Table["CliTable<br/>[src/output.ts:43]"]
    FormatCheck -->|"-f yaml"| Yaml["YamlDump<br/>[src/output.ts:139]"]
    FormatCheck -->|"-f md"| Md["MarkdownTable<br/>[src/output.ts:101]"]
    FormatCheck -->|"-f csv"| Csv["CsvExport<br/>[src/output.ts:125]"]
    FormatCheck -->|"-f plain"| Plain["PlainText<br/>[src/output.ts:74]"]
```

Common command-line options include `--limit N`, verbose debugging (`-v`), and browser-specific parameters such as `--window`, `--site-session`, `--keep-tab`, and `--profile` [src/commanderAdapter.ts:56-64](). For details on the rendering implementation, format options, and TTY handling, see [Output Formats and Options](#3.2).

Sources: `[README.md:21-27](), [src/output.ts:6-145](), [src/output.test.ts:30-36](), [src/commanderAdapter.ts:56-64]()

---

## 3.3 Management Commands

Management and meta-commands allow users and AI agents to inspect system state, manage background daemon processes, configure Chrome profiles, and verify adapter integrity [skills/opencli-usage/SKILL.md:44-63](). Key management utilities include `opencli list` for capability discovery, `opencli doctor` for diagnosing daemon and browser extension connectivity, and `opencli daemon` controls for managing the local background bridge [skills/opencli-usage/SKILL.md:44-63]().

Additionally, commands like `opencli profile`, `opencli auth`, and `opencli adapter check/test/eject/reset` handle profile switching, authentication status checks, and local adapter overriding [skills/opencli-usage/SKILL.md:44-63](). For complete reference on management operations, shell completion, and update checks, see [Management Commands](#3.3).

Sources: `[skills/opencli-usage/SKILL.md:44-63]()

---

# Page: Built-in Commands Reference

# Built-in Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cli-manifest.json](cli-manifest.json)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/adapters/browser/arxiv.md](docs/adapters/browser/arxiv.md)
- [docs/adapters/browser/coingecko.md](docs/adapters/browser/coingecko.md)
- [docs/adapters/browser/hf.md](docs/adapters/browser/hf.md)
- [docs/adapters/browser/jike.md](docs/adapters/browser/jike.md)
- [docs/adapters/browser/linux-do.md](docs/adapters/browser/linux-do.md)
- [docs/adapters/browser/stackoverflow.md](docs/adapters/browser/stackoverflow.md)
- [docs/adapters/browser/twitter.md](docs/adapters/browser/twitter.md)
- [docs/adapters/browser/weread.md](docs/adapters/browser/weread.md)
- [docs/adapters/browser/wikipedia.md](docs/adapters/browser/wikipedia.md)
- [docs/adapters/index.md](docs/adapters/index.md)
- [skills/opencli-usage/SKILL.md](skills/opencli-usage/SKILL.md)

</details>



This page provides a high-level catalog of the 170+ site adapters built into OpenCLI, located under the `clis/` directory and cataloged in the manifest [cli-manifest.json:1-31](). OpenCLI transforms websites and web apps into deterministic CLI commands, allowing humans and AI agents to execute recurring tasks through authenticated browser sessions or public APIs [README.md:1-19](). 

For detailed reference documentation on specific adapter families, see the child pages:
- [Social and Content Adapters](#3.1.1)
- [AI Chat, Commerce and Utility Adapters](#3.1.2)

Sources: [cli-manifest.json:1-31](), [README.md:1-19]()

---

## Command Discovery and Pagination (`opencli list`)

Rather than relying on static documentation or loading all adapter schemas into context, OpenCLI provides dynamic capability discovery via `opencli list` [skills/opencli-usage/SKILL.md:17-20](). The registry supports keyword queries, filtering by site, and compact pagination returning `{ok: true, data: {commands, total, nextOffset}}` [README.md:36](), [skills/opencli-usage/SKILL.md:18]().

```mermaid
graph TB
    User["User / AI Agent"] -->|"opencli list --site twitter"| Registry["Registry / cli-manifest.json"]
    Registry -->|"Paginated JSON Response"| Response["{ok: true, data: {commands, total, nextOffset}}"]
    User -->|"opencli <site> <command> --help -f json"| CommandHelp["Detailed Schema & Arguments"]
```
Sources: [README.md:36](), [skills/opencli-usage/SKILL.md:11-20]()

Sources: [README.md:36](), [skills/opencli-usage/SKILL.md:11-20]()

---

## Adapter Families Overview

OpenCLI's built-in adapters are organized into broad functional categories, spanning social networks, video streaming, developer forums, AI assistants, e-commerce, and travel booking [docs/adapters/index.md:5-27]().

```mermaid
graph TB
    subgraph "Natural Language Space"
    NL_Social["'Show me trending Twitter posts'"]
    NL_AI["'Ask ChatGPT to analyze code'"]
    NL_Travel["'Look up 12306 train prices'"]
    end

    subgraph "Code Entity Space"
    TwitterTweets["clis/twitter/tweets.js<br/>(Strategy: COOKIE)"]
    ChatGPTAsk["clis/chatgpt/ask.js<br/>(Strategy: COOKIE)"]
    TrainPrice["cli-manifest.json<br/>12306/price.js<br/>(Strategy: PUBLIC)"]
    end

    NL_Social --> TwitterTweets
    NL_AI --> ChatGPTAsk
    NL_Travel --> TrainPrice
```
Sources: [cli-manifest.json:140-188](), [clis/twitter/tweets.js:1-10](), [docs/adapters/index.md:9-15]()

### 3.1.1 Social and Content Adapters

The social and content adapter family covers major blogging, microblogging, professional networking, and video platforms. These adapters predominantly rely on `Strategy.COOKIE` or `Strategy.INTERCEPT` to execute actions against the user's logged-in browser session [docs/adapters/index.md:5-27]().

For deep dives into command arguments, listing columns, and usage examples, see [Social and Content Adapters](#3.1.1) (covered in detail in `docs/adapters/browser/*.md`):
- **Twitter/X**: Timeline, search, bookmarks, likes, lists, posting, and moderation [docs/adapters/index.md:9]()
- **Xiaohongshu / Rednote**: Search, note inspection, comments, publishing, and creator analytics [docs/adapters/index.md:16-17]()
- **Reddit & Tieba**: Subreddits, feeds, voting, saving, and thread reading [docs/adapters/index.md:10-11]()
- **Bilibili & YouTube**: Hot feeds, video metadata, transcripts, comments, and subscriptions [docs/adapters/index.md:14](), [docs/adapters/index.md:20]()
- **LinkedIn & Weibo**: Professional search, timelines, and post analytics [docs/adapters/index.md:25](), [docs/adapters/index.md:69]()
- **Zhihu**: Questions, answers, hot recommendations, and commenting [docs/adapters/index.md:15]()

Sources: [docs/adapters/index.md:5-27](), [docs/.vitepress/config.mts:54-124]()

### 3.1.2 AI Chat, Commerce and Utility Adapters

This category encompasses conversational AI assistants, e-commerce marketplaces, travel booking engines, and general utility scrapers [docs/.vitepress/config.mts:54-124](). AI chat adapters share a unified `ask`/`send`/`read`/`history` interaction pattern across providers [README.md:16]().

For detailed reference documentation, see [AI Chat, Commerce and Utility Adapters](#3.1.2):
- **AI Assistants**: ChatGPT, Claude, Gemini, DeepSeek, Grok, Kimi, Qwen, Doubao, and NotebookLM [docs/.vitepress/config.mts:88-104]()
- **Commerce & Travel**: Taobao, Amazon, JD, Dianping, Ctrip, Trip.com, and 12306 (China Railway) [cli-manifest.json:3-188](), [docs/.vitepress/config.mts:74-76](), [docs/.vitepress/config.mts:112]()
- **Finance & Developer Communities**: Xueqiu, Boss Zhipin, DBLP, LINUX DO, and Stack Overflow [docs/adapters/browser/stackoverflow.md:1-17](), [docs/adapters/browser/linux-do.md:1-17]()
- **Utilities**: Web read (`web read`) and document conversion [docs/adapters/index.md:117]()

Sources: [cli-manifest.json:3-188](), [docs/adapters/browser/stackoverflow.md:1-17](), [docs/adapters/browser/linux-do.md:1-17](), [docs/.vitepress/config.mts:54-124]()

---

# Page: Social and Content Adapters

# Social and Content Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/bilibili/comment.js](clis/bilibili/comment.js)
- [clis/bilibili/comment.test.js](clis/bilibili/comment.test.js)
- [clis/bilibili/comments.js](clis/bilibili/comments.js)
- [clis/bilibili/feed.js](clis/bilibili/feed.js)
- [clis/bilibili/follow.js](clis/bilibili/follow.js)
- [clis/bilibili/follow.test.js](clis/bilibili/follow.test.js)
- [clis/bilibili/relation.js](clis/bilibili/relation.js)
- [clis/bilibili/search.js](clis/bilibili/search.js)
- [clis/bilibili/unfollow.js](clis/bilibili/unfollow.js)
- [clis/bilibili/user-videos.js](clis/bilibili/user-videos.js)
- [clis/bilibili/utils.js](clis/bilibili/utils.js)
- [clis/bilibili/utils.test.js](clis/bilibili/utils.test.js)
- [clis/bilibili/video.js](clis/bilibili/video.js)
- [clis/douban/auth.js](clis/douban/auth.js)
- [clis/douban/auth.test.js](clis/douban/auth.test.js)
- [clis/douyin/_shared/browser-fetch.js](clis/douyin/_shared/browser-fetch.js)
- [clis/douyin/_shared/browser-fetch.test.js](clis/douyin/_shared/browser-fetch.test.js)
- [clis/douyin/_shared/evaluate-result.js](clis/douyin/_shared/evaluate-result.js)
- [clis/douyin/_shared/tos-upload.js](clis/douyin/_shared/tos-upload.js)
- [clis/douyin/_shared/vod-upload.js](clis/douyin/_shared/vod-upload.js)
- [clis/douyin/_shared/vod-upload.test.js](clis/douyin/_shared/vod-upload.test.js)
- [clis/douyin/delete.js](clis/douyin/delete.js)
- [clis/douyin/delete.test.js](clis/douyin/delete.test.js)
- [clis/douyin/detail.LICENSE](clis/douyin/detail.LICENSE)
- [clis/douyin/detail.js](clis/douyin/detail.js)
- [clis/douyin/detail.test.js](clis/douyin/detail.test.js)
- [clis/douyin/hashtag.js](clis/douyin/hashtag.js)
- [clis/douyin/hashtag.test.js](clis/douyin/hashtag.test.js)
- [clis/douyin/publish-upload-id.test.js](clis/douyin/publish-upload-id.test.js)
- [clis/douyin/publish.js](clis/douyin/publish.js)
- [clis/facebook/feed.js](clis/facebook/feed.js)
- [clis/facebook/feed.test.js](clis/facebook/feed.test.js)
- [clis/facebook/profile.js](clis/facebook/profile.js)
- [clis/facebook/profile.test.js](clis/facebook/profile.test.js)
- [clis/facebook/search.js](clis/facebook/search.js)
- [clis/facebook/search.test.js](clis/facebook/search.test.js)
- [clis/instagram/_shared/navigation.js](clis/instagram/_shared/navigation.js)
- [clis/instagram/_shared/navigation.test.js](clis/instagram/_shared/navigation.test.js)
- [clis/instagram/_shared/private-publish.js](clis/instagram/_shared/private-publish.js)
- [clis/instagram/_shared/private-publish.test.js](clis/instagram/_shared/private-publish.test.js)
- [clis/instagram/_shared/read-response.js](clis/instagram/_shared/read-response.js)
- [clis/instagram/_shared/read-response.test.js](clis/instagram/_shared/read-response.test.js)
- [clis/instagram/_shared/runtime-info.js](clis/instagram/_shared/runtime-info.js)
- [clis/instagram/_shared/runtime-info.test.js](clis/instagram/_shared/runtime-info.test.js)
- [clis/instagram/collection-create.js](clis/instagram/collection-create.js)
- [clis/instagram/collection-delete.js](clis/instagram/collection-delete.js)
- [clis/instagram/download.js](clis/instagram/download.js)
- [clis/instagram/download.test.js](clis/instagram/download.test.js)
- [clis/instagram/instagram.test.js](clis/instagram/instagram.test.js)
- [clis/instagram/post.js](clis/instagram/post.js)
- [clis/instagram/profile.js](clis/instagram/profile.js)
- [clis/instagram/reel.js](clis/instagram/reel.js)
- [clis/instagram/saved.js](clis/instagram/saved.js)
- [clis/instagram/search.js](clis/instagram/search.js)
- [clis/instagram/story.js](clis/instagram/story.js)
- [clis/instagram/user.js](clis/instagram/user.js)
- [clis/instagram/user.test.js](clis/instagram/user.test.js)
- [clis/linkedin/connect.js](clis/linkedin/connect.js)
- [clis/linkedin/connect.test.js](clis/linkedin/connect.test.js)
- [clis/linkedin/inbox.js](clis/linkedin/inbox.js)
- [clis/linkedin/inbox.test.js](clis/linkedin/inbox.test.js)
- [clis/linkedin/job-detail.js](clis/linkedin/job-detail.js)
- [clis/linkedin/job-detail.test.js](clis/linkedin/job-detail.test.js)
- [clis/linkedin/jobs-preferences.js](clis/linkedin/jobs-preferences.js)
- [clis/linkedin/jobs-preferences.test.js](clis/linkedin/jobs-preferences.test.js)
- [clis/linkedin/people-search.js](clis/linkedin/people-search.js)
- [clis/linkedin/people-search.test.js](clis/linkedin/people-search.test.js)
- [clis/linkedin/post-analytics.js](clis/linkedin/post-analytics.js)
- [clis/linkedin/post-analytics.test.js](clis/linkedin/post-analytics.test.js)
- [clis/linkedin/post-roots.js](clis/linkedin/post-roots.js)
- [clis/linkedin/post-roots.test.js](clis/linkedin/post-roots.test.js)
- [clis/linkedin/posts-core.js](clis/linkedin/posts-core.js)
- [clis/linkedin/posts.js](clis/linkedin/posts.js)
- [clis/linkedin/profile-experience.js](clis/linkedin/profile-experience.js)
- [clis/linkedin/profile-experience.test.js](clis/linkedin/profile-experience.test.js)
- [clis/linkedin/profile-projects.js](clis/linkedin/profile-projects.js)
- [clis/linkedin/profile-projects.test.js](clis/linkedin/profile-projects.test.js)
- [clis/linkedin/safe-send.js](clis/linkedin/safe-send.js)
- [clis/linkedin/safe-send.test.js](clis/linkedin/safe-send.test.js)
- [clis/linkedin/salesnav-inbox.js](clis/linkedin/salesnav-inbox.js)
- [clis/linkedin/salesnav-inbox.test.js](clis/linkedin/salesnav-inbox.test.js)
- [clis/linkedin/salesnav-message.js](clis/linkedin/salesnav-message.js)
- [clis/linkedin/salesnav-message.test.js](clis/linkedin/salesnav-message.test.js)
- [clis/linkedin/salesnav-search.js](clis/linkedin/salesnav-search.js)
- [clis/linkedin/salesnav-search.test.js](clis/linkedin/salesnav-search.test.js)
- [clis/linkedin/salesnav-thread.js](clis/linkedin/salesnav-thread.js)
- [clis/linkedin/salesnav-thread.test.js](clis/linkedin/salesnav-thread.test.js)
- [clis/linkedin/search.js](clis/linkedin/search.js)
- [clis/linkedin/search.test.js](clis/linkedin/search.test.js)
- [clis/linkedin/sent-invitations.js](clis/linkedin/sent-invitations.js)
- [clis/linkedin/sent-invitations.test.js](clis/linkedin/sent-invitations.test.js)
- [clis/linkedin/shared.js](clis/linkedin/shared.js)
- [clis/linkedin/shared.test.js](clis/linkedin/shared.test.js)
- [clis/linkedin/thread-snapshot.js](clis/linkedin/thread-snapshot.js)
- [clis/linkedin/thread-snapshot.test.js](clis/linkedin/thread-snapshot.test.js)
- [clis/powerchina/search.js](clis/powerchina/search.js)
- [clis/powerchina/search.test.js](clis/powerchina/search.test.js)
- [clis/reddit/comment.js](clis/reddit/comment.js)
- [clis/reddit/frontpage.js](clis/reddit/frontpage.js)
- [clis/reddit/popular.js](clis/reddit/popular.js)
- [clis/reddit/read.js](clis/reddit/read.js)
- [clis/reddit/read.test.js](clis/reddit/read.test.js)
- [clis/reddit/save.js](clis/reddit/save.js)
- [clis/reddit/saved.js](clis/reddit/saved.js)
- [clis/reddit/search.js](clis/reddit/search.js)
- [clis/reddit/search.test.js](clis/reddit/search.test.js)
- [clis/reddit/subreddit.js](clis/reddit/subreddit.js)
- [clis/reddit/subscribe.js](clis/reddit/subscribe.js)
- [clis/reddit/upvoted.js](clis/reddit/upvoted.js)
- [clis/reddit/web-search.js](clis/reddit/web-search.js)
- [clis/reddit/web-search.test.js](clis/reddit/web-search.test.js)
- [clis/rednote/comments.js](clis/rednote/comments.js)
- [clis/rednote/download.js](clis/rednote/download.js)
- [clis/rednote/feed.js](clis/rednote/feed.js)
- [clis/rednote/note.js](clis/rednote/note.js)
- [clis/rednote/notifications.js](clis/rednote/notifications.js)
- [clis/rednote/search.js](clis/rednote/search.js)
- [clis/spotify/spotify.js](clis/spotify/spotify.js)
- [clis/tiktok/auth.js](clis/tiktok/auth.js)
- [clis/tiktok/comment.js](clis/tiktok/comment.js)
- [clis/tiktok/creator-videos.js](clis/tiktok/creator-videos.js)
- [clis/tiktok/creator-videos.test.js](clis/tiktok/creator-videos.test.js)
- [clis/tiktok/explore.js](clis/tiktok/explore.js)
- [clis/tiktok/follow.js](clis/tiktok/follow.js)
- [clis/tiktok/following.js](clis/tiktok/following.js)
- [clis/tiktok/friends.js](clis/tiktok/friends.js)
- [clis/tiktok/live.js](clis/tiktok/live.js)
- [clis/tiktok/notifications.js](clis/tiktok/notifications.js)
- [clis/tiktok/refactor.test.js](clis/tiktok/refactor.test.js)
- [clis/tiktok/unfollow.js](clis/tiktok/unfollow.js)
- [clis/tiktok/user-capture.test.js](clis/tiktok/user-capture.test.js)
- [clis/tiktok/user.js](clis/tiktok/user.js)
- [clis/tiktok/utils.js](clis/tiktok/utils.js)
- [clis/tiktok/write-refactor.test.js](clis/tiktok/write-refactor.test.js)
- [clis/twitter/article.js](clis/twitter/article.js)
- [clis/twitter/article.test.js](clis/twitter/article.test.js)
- [clis/twitter/block.js](clis/twitter/block.js)
- [clis/twitter/block.test.js](clis/twitter/block.test.js)
- [clis/twitter/bookmark-folder.js](clis/twitter/bookmark-folder.js)
- [clis/twitter/bookmark-folder.test.js](clis/twitter/bookmark-folder.test.js)
- [clis/twitter/bookmark-folders.js](clis/twitter/bookmark-folders.js)
- [clis/twitter/bookmark.js](clis/twitter/bookmark.js)
- [clis/twitter/bookmark.test.js](clis/twitter/bookmark.test.js)
- [clis/twitter/bookmarks.js](clis/twitter/bookmarks.js)
- [clis/twitter/bookmarks.test.js](clis/twitter/bookmarks.test.js)
- [clis/twitter/delete-hydration.test.js](clis/twitter/delete-hydration.test.js)
- [clis/twitter/delete.js](clis/twitter/delete.js)
- [clis/twitter/delete.test.js](clis/twitter/delete.test.js)
- [clis/twitter/followers.js](clis/twitter/followers.js)
- [clis/twitter/followers.test.js](clis/twitter/followers.test.js)
- [clis/twitter/following.js](clis/twitter/following.js)
- [clis/twitter/following.test.js](clis/twitter/following.test.js)
- [clis/twitter/hide-reply.js](clis/twitter/hide-reply.js)
- [clis/twitter/hide-reply.test.js](clis/twitter/hide-reply.test.js)
- [clis/twitter/like.js](clis/twitter/like.js)
- [clis/twitter/like.test.js](clis/twitter/like.test.js)
- [clis/twitter/likes.js](clis/twitter/likes.js)
- [clis/twitter/likes.test.js](clis/twitter/likes.test.js)
- [clis/twitter/list-add.js](clis/twitter/list-add.js)
- [clis/twitter/list-add.test.js](clis/twitter/list-add.test.js)
- [clis/twitter/list-delete.js](clis/twitter/list-delete.js)
- [clis/twitter/list-remove-core.js](clis/twitter/list-remove-core.js)
- [clis/twitter/list-remove.js](clis/twitter/list-remove.js)
- [clis/twitter/list-remove.test.js](clis/twitter/list-remove.test.js)
- [clis/twitter/list-tweets.js](clis/twitter/list-tweets.js)
- [clis/twitter/list-tweets.test.js](clis/twitter/list-tweets.test.js)
- [clis/twitter/lists.js](clis/twitter/lists.js)
- [clis/twitter/lists.test.js](clis/twitter/lists.test.js)
- [clis/twitter/post.js](clis/twitter/post.js)
- [clis/twitter/post.test.js](clis/twitter/post.test.js)
- [clis/twitter/profile.js](clis/twitter/profile.js)
- [clis/twitter/profile.test.js](clis/twitter/profile.test.js)
- [clis/twitter/reply.js](clis/twitter/reply.js)
- [clis/twitter/reply.test.js](clis/twitter/reply.test.js)
- [clis/twitter/search.js](clis/twitter/search.js)
- [clis/twitter/search.test.js](clis/twitter/search.test.js)
- [clis/twitter/shared.js](clis/twitter/shared.js)
- [clis/twitter/shared.test.js](clis/twitter/shared.test.js)
- [clis/twitter/test-dom-utils.js](clis/twitter/test-dom-utils.js)
- [clis/twitter/thread.js](clis/twitter/thread.js)
- [clis/twitter/thread.test.js](clis/twitter/thread.test.js)
- [clis/twitter/timeline.js](clis/twitter/timeline.js)
- [clis/twitter/tweets.js](clis/twitter/tweets.js)
- [clis/twitter/tweets.test.js](clis/twitter/tweets.test.js)
- [clis/twitter/unblock.js](clis/twitter/unblock.js)
- [clis/twitter/unblock.test.js](clis/twitter/unblock.test.js)
- [clis/twitter/utils.js](clis/twitter/utils.js)
- [clis/weibo/delete.js](clis/weibo/delete.js)
- [clis/weibo/delete.test.js](clis/weibo/delete.test.js)
- [clis/weibo/user-posts.js](clis/weibo/user-posts.js)
- [clis/weibo/user-posts.test.js](clis/weibo/user-posts.test.js)
- [clis/xiaohongshu/ask.js](clis/xiaohongshu/ask.js)
- [clis/xiaohongshu/ask.test.js](clis/xiaohongshu/ask.test.js)
- [clis/xiaohongshu/comment-delete.js](clis/xiaohongshu/comment-delete.js)
- [clis/xiaohongshu/comment-delete.test.js](clis/xiaohongshu/comment-delete.test.js)
- [clis/xiaohongshu/comment-helpers.js](clis/xiaohongshu/comment-helpers.js)
- [clis/xiaohongshu/comment-script.test.js](clis/xiaohongshu/comment-script.test.js)
- [clis/xiaohongshu/comment.js](clis/xiaohongshu/comment.js)
- [clis/xiaohongshu/comment.test.js](clis/xiaohongshu/comment.test.js)
- [clis/xiaohongshu/comments.js](clis/xiaohongshu/comments.js)
- [clis/xiaohongshu/comments.test.js](clis/xiaohongshu/comments.test.js)
- [clis/xiaohongshu/creator-note-detail.js](clis/xiaohongshu/creator-note-detail.js)
- [clis/xiaohongshu/creator-note-detail.test.js](clis/xiaohongshu/creator-note-detail.test.js)
- [clis/xiaohongshu/creator-notes-summary.js](clis/xiaohongshu/creator-notes-summary.js)
- [clis/xiaohongshu/creator-notes.js](clis/xiaohongshu/creator-notes.js)
- [clis/xiaohongshu/creator-notes.test.js](clis/xiaohongshu/creator-notes.test.js)
- [clis/xiaohongshu/creator-stats.js](clis/xiaohongshu/creator-stats.js)
- [clis/xiaohongshu/delete-note.js](clis/xiaohongshu/delete-note.js)
- [clis/xiaohongshu/download.js](clis/xiaohongshu/download.js)
- [clis/xiaohongshu/download.test.js](clis/xiaohongshu/download.test.js)
- [clis/xiaohongshu/feed.js](clis/xiaohongshu/feed.js)
- [clis/xiaohongshu/feed.test.js](clis/xiaohongshu/feed.test.js)
- [clis/xiaohongshu/follow.js](clis/xiaohongshu/follow.js)
- [clis/xiaohongshu/follow.test.js](clis/xiaohongshu/follow.test.js)
- [clis/xiaohongshu/note-helpers.js](clis/xiaohongshu/note-helpers.js)
- [clis/xiaohongshu/note.js](clis/xiaohongshu/note.js)
- [clis/xiaohongshu/note.test.js](clis/xiaohongshu/note.test.js)
- [clis/xiaohongshu/pinia-helpers.js](clis/xiaohongshu/pinia-helpers.js)
- [clis/xiaohongshu/pinia-helpers.test.js](clis/xiaohongshu/pinia-helpers.test.js)
- [clis/xiaohongshu/publish.js](clis/xiaohongshu/publish.js)
- [clis/xiaohongshu/publish.test.js](clis/xiaohongshu/publish.test.js)
- [clis/xiaohongshu/risk-control.js](clis/xiaohongshu/risk-control.js)
- [clis/xiaohongshu/risk-control.test.js](clis/xiaohongshu/risk-control.test.js)
- [clis/xiaohongshu/search.js](clis/xiaohongshu/search.js)
- [clis/xiaohongshu/search.test.js](clis/xiaohongshu/search.test.js)
- [clis/xiaohongshu/shared.js](clis/xiaohongshu/shared.js)
- [clis/xiaohongshu/shared.test.js](clis/xiaohongshu/shared.test.js)
- [clis/xiaohongshu/unfollow.js](clis/xiaohongshu/unfollow.js)
- [clis/xiaohongshu/user-helpers.test.js](clis/xiaohongshu/user-helpers.test.js)
- [clis/xiaohongshu/user.js](clis/xiaohongshu/user.js)
- [clis/xiaohongshu/user.test.js](clis/xiaohongshu/user.test.js)
- [clis/youtube/channel.js](clis/youtube/channel.js)
- [clis/youtube/channel.test.js](clis/youtube/channel.test.js)
- [clis/youtube/comment-script.test.js](clis/youtube/comment-script.test.js)
- [clis/youtube/comment.js](clis/youtube/comment.js)
- [clis/youtube/comment.test.js](clis/youtube/comment.test.js)
- [clis/youtube/feed.js](clis/youtube/feed.js)
- [clis/youtube/feed.test.js](clis/youtube/feed.test.js)
- [clis/youtube/history.js](clis/youtube/history.js)
- [clis/youtube/history.test.js](clis/youtube/history.test.js)
- [clis/youtube/like.js](clis/youtube/like.js)
- [clis/youtube/playlist.js](clis/youtube/playlist.js)
- [clis/youtube/search.js](clis/youtube/search.js)
- [clis/youtube/search.test.js](clis/youtube/search.test.js)
- [clis/youtube/subscribe.js](clis/youtube/subscribe.js)
- [clis/youtube/subscriptions.js](clis/youtube/subscriptions.js)
- [clis/youtube/transcript.js](clis/youtube/transcript.js)
- [clis/youtube/unlike.js](clis/youtube/unlike.js)
- [clis/youtube/unsubscribe.js](clis/youtube/unsubscribe.js)
- [clis/youtube/utils.js](clis/youtube/utils.js)
- [clis/youtube/utils.test.js](clis/youtube/utils.test.js)
- [clis/youtube/video.js](clis/youtube/video.js)
- [clis/zhihu/answer-comments-helpers.js](clis/zhihu/answer-comments-helpers.js)
- [clis/zhihu/answer-comments.js](clis/zhihu/answer-comments.js)
- [clis/zhihu/answer-comments.test.js](clis/zhihu/answer-comments.test.js)
- [clis/zhihu/answer-detail.js](clis/zhihu/answer-detail.js)
- [clis/zhihu/answer-normalize.js](clis/zhihu/answer-normalize.js)
- [clis/zhihu/answer-normalize.test.js](clis/zhihu/answer-normalize.test.js)
- [clis/zhihu/answer-target.js](clis/zhihu/answer-target.js)
- [clis/zhihu/answer-target.test.js](clis/zhihu/answer-target.test.js)
- [clis/zhihu/collection.js](clis/zhihu/collection.js)
- [clis/zhihu/collection.test.js](clis/zhihu/collection.test.js)
- [clis/zhihu/download-helpers.js](clis/zhihu/download-helpers.js)
- [clis/zhihu/download.js](clis/zhihu/download.js)
- [clis/zhihu/download.test.js](clis/zhihu/download.test.js)
- [clis/zhihu/question.js](clis/zhihu/question.js)
- [clis/zhihu/question.test.js](clis/zhihu/question.test.js)
- [clis/zhihu/search.js](clis/zhihu/search.js)
- [clis/zhihu/search.test.js](clis/zhihu/search.test.js)
- [clis/zhihu/text.js](clis/zhihu/text.js)
- [clis/zhihu/text.test.js](clis/zhihu/text.test.js)
- [docs/adapters/browser/bilibili.md](docs/adapters/browser/bilibili.md)
- [docs/adapters/browser/chess.md](docs/adapters/browser/chess.md)
- [docs/adapters/browser/douyin.md](docs/adapters/browser/douyin.md)
- [docs/adapters/browser/geogebra.md](docs/adapters/browser/geogebra.md)
- [docs/adapters/browser/instagram.md](docs/adapters/browser/instagram.md)
- [docs/adapters/browser/linkedin.md](docs/adapters/browser/linkedin.md)
- [docs/adapters/browser/reddit.md](docs/adapters/browser/reddit.md)
- [docs/adapters/browser/rednote.md](docs/adapters/browser/rednote.md)
- [docs/adapters/browser/tiktok.md](docs/adapters/browser/tiktok.md)
- [docs/adapters/browser/weibo.md](docs/adapters/browser/weibo.md)
- [docs/adapters/browser/xiaohongshu.md](docs/adapters/browser/xiaohongshu.md)
- [docs/adapters/browser/youtube.md](docs/adapters/browser/youtube.md)
- [docs/adapters/browser/zhihu.md](docs/adapters/browser/zhihu.md)
- [src/download/article-download.test.ts](src/download/article-download.test.ts)
- [src/download/article-download.ts](src/download/article-download.ts)
- [src/output-format.ts](src/output-format.ts)

</details>



## Purpose and Scope
This page provides a deep technical dive into OpenCLI's largest social and content adapter families located under `clis/`. These adapters bridge natural language command requests or programmatic API invocations to real-time browser execution and network interception against platforms including Twitter/X, Xiaohongshu, Bilibili, YouTube, LinkedIn, Reddit, and Zhihu. We examine how each family handles authentication, GraphQL query resolution, DOM extraction, cursor-based pagination, and platform-specific risk controls.

---

## 1. Twitter/X GraphQL Command Family

The Twitter/X adapter family (`clis/twitter/`) implements commands for user timelines (`tweets.js`), likes (`likes.js`), bookmarks (`bookmarks.js`), following lists (`following.js`), and posting/moderation. Because Twitter's web client relies heavily on internal GraphQL endpoints, these adapters execute authenticated fetches against `/i/api/graphql/<queryId>/<Operation>` using cookies extracted from the active browser session `[clis/twitter/tweets.js:112-147]`, `[clis/twitter/following.js:152-155]()`.

### Architecture and Data Flow

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub5 -->| "opencli twitter tweets @jack --limit 250" | cmdTweets["tweets.js cli() Definition"]
    cmdTweets -->| "resolveUserTimelineContext()" | contextResolver["clis/twitter/user-timeline.js"]
    contextResolver -->| "UserByScreenName GraphQL" | graphqlResolve["clis/twitter/shared.js resolveTwitterQueryId()"]
    graphqlResolve -->| "Fetch Paginated Pages" | fetchPage["fetchUserTimelinePage()"]
    fetchPage -->| "Parse Response Data" | parseTweets["parseUserTweets()"]
    parseTweets -->| "Deduplicate & Extract" | extractTweet["extractTweet()"]
    extractTweet -->| "Output JSON / Table" | output["Command Result Stream"]

    sub "Code Entity Space"
        cmdTweets
        contextResolver
        graphqlResolve
        fetchPage
        parseTweets
        extractTweet
    end
```
**Sources:** `[clis/twitter/tweets.js:1-155]`, `[clis/twitter/likes.js:1-144]`, `[clis/twitter/shared.js:1-169]()`

### Key Implementation Mechanisms
* **Query ID Sanitsation & Resolution:** Twitter frequently rotates internal GraphQL query hashes. The shared module `[clis/twitter/shared.js:115-117]()` provides `sanitizeQueryId()` to validate resolved query IDs against `QUERY_ID_PATTERN` (`/^[A-Za-z0-9_-]+$/`), falling back to hardcoded defaults (e.g., `LIKES_QUERY_ID = 'CDWHmpZeSdIJ3HGeRbNm0w'` in `[clis/twitter/likes.js:8]()` and `BOOKMARKS_QUERY_ID = 'Fy0QMy4q_aZCpkO0PnyLYw'` in `[clis/twitter/bookmarks.js:8]()`).
* **Feature Flags:** Every GraphQL query payload includes an extensive set of client feature toggles (e.g., `FEATURES` object in `[clis/twitter/likes.js:10-48]()` and `[clis/twitter/bookmarks.js:9-36]()`) required by Twitter's API gateway to return uncompressed response structures.
* **Cursor Pagination & Deduplication:** Timeline parsers (`parseUserTweets`, `parseLikes`, `parseBookmarks`) maintain a `seen` `Set` of tweet `rest_id` values to prevent duplicate ingestion across cursor boundaries (`[clis/twitter/tweets.js:25-26]`, `[clis/twitter/likes.js:69-71]`, `[clis/twitter/bookmarks.js:53-55]()`). Cursors are extracted from `TimelineTimelineCursor` instructions or `cursor-bottom-` entry IDs.

**Sources:** `[clis/twitter/tweets.js:1-155]`, `[clis/twitter/likes.js:1-144]`, `[clis/twitter/bookmarks.js:1-140]`, `[clis/twitter/shared.js:1-169]()`

---

## 2. Xiaohongshu (Rednote) Adapter Family

The Xiaohongshu adapter family (`clis/xiaohongshu/`) supports search (`search.js`), note reading (`note.js`), comments (`comments.js`), publishing (`publish.js`), and AI assistant querying (`ask.js`). 

### Search and URL Signature (`xsec_token`)
Due to frequent client-side rendering updates where API endpoints return empty structures, search results are harvested directly from rendered DOM elements using MutationObservers and bounding box evaluations `[clis/xiaohongshu/search.js:23-52]()`. 
* **Signed URLs:** Xiaohongshu note URLs require an `xsec_token` query parameter for deep-linking. The helper `noteUrlInfo(url, webHost)` validates the host and extracts both the 24-character hexadecimal MongoDB-format note ID and its signing state `[clis/xiaohongshu/search.js:95-113]()`.
* **Deduplication:** `mergeHarvestedRow()` merges incremental scroll results into an accumulator map using the note key, upgrading partial cards when titles, authors, or signed tokens become available `[clis/xiaohongshu/search.js:119-146]()`.

### Creator Center Publishing Automation
The `publish.js` module automates the creator center UI (`https://creator.xiaohongshu.com/publish/...`) to post image-text notes (`[clis/xiaohongshu/publish.js:22]()`).
1. **File Upload:** Leverages CDP `DOM.setFileInputFiles` via `page.setFileInput()` when available to push local image paths directly into Chrome file inputs, avoiding base64 payload size limits (`[clis/xiaohongshu/publish.js:151-168]()`). Falls back to DataTransfer simulation if necessary.
2. **Shadow DOM Traversal:** Creator publish buttons are encapsulated inside `<xhs-publish-btn>` web components with closed shadow roots. Host-level `.click()` events do not trigger internal handlers; instead, the adapter invokes instance methods (`_onPublish`, `_onSubmit`) directly on the host element (`[clis/xiaohongshu/publish.js:65-71]()`).

```mermaid
graph TD
    sub6["NaturalLanguageSpace"]
    sub6 -->| "opencli xiaohongshu publish --title 'Hello' --images ./demo.jpg" | cmdPub["publish.js cli() Definition"]
    cmdPub -->| "validateImagePaths()" | pathCheck["Verify Local File System"]
    pathCheck -->| "page.setFileInput()" | cdpUpload["CDP DOM.setFileInputFiles"]
    cdpUpload -->| "Fill Title & ProseMirror Body" | fillForm["ContentEditable & Input Insertion"]
    fillForm -->| "Invoke Shadow DOM Methods" | shadowInvoke["_onPublish() / _onSubmit()"]
    shadowInvoke -->| "Verify Success Banner" | result["Command Success Envelope"]

    sub "Code Entity Space"
        cmdPub
        pathCheck
        cdpUpload
        fillForm
        shadowInvoke
    end
```
**Sources:** `[clis/xiaohongshu/search.js:1-179]`, `[clis/xiaohongshu/publish.js:1-171]`, `[docs/adapters/browser/xiaohongshu.md:1-91]()`

---

## 3. Bilibili and Video Platform Adapters

The Bilibili adapter (`docs/adapters/browser/bilibili.md`) provides comprehensive access to video metadata, subtitles, user feeds, favorite folders, comments, and creator analytics.

### Key Capabilities & Implementation Details
* **Video & Stream Metadata:** Commands like `opencli bilibili video` and `opencli bilibili summary` resolve BV IDs, URLs, or `b23.tv` short links to fetch official metadata and AI-generated timestamped outlines (`[docs/adapters/browser/bilibili.md:17-18]()`).
* **Comments & Nested Replies:** The `comments` command extracts top-level comments and supports `--parent <rpid>` to read threaded `楼中楼` replies (`[docs/adapters/browser/bilibili.md:19]`, `[docs/adapters/browser/bilibili.md:111]()`). Pinned comments are fetched via `--top` (`[docs/adapters/browser/bilibili.md:113]()`).
* **Write Guard:** Mutation commands (`comment`, `follow`, `unfollow`) enforce strict dry-run behavior, refusing to dispatch network requests unless `--execute` is explicitly supplied (`[docs/adapters/browser/bilibili.md:20]`, `[docs/adapters/browser/bilibili.md:114-116]()`).
* **Creator Stats:** `opencli bilibili creator-stats` queries the logged-in creator center comparison endpoint, parsing manuscript-level metric rows into a normalized schema (`{ bvid, metric, value, unit }`) (`[docs/adapters/browser/bilibili.md:28]`, `[docs/adapters/browser/bilibili.md:118-120]()`).

| Command Group | Typical Invocation | Strategy / Access | Output Columns / Structure |
| :--- | :--- | :--- | :--- |
| **Bilibili Video** | `opencli bilibili video BV1xx...` | `COOKIE` / `read` | `title`, `author`, `duration`, `plays`, `likes`, `danmaku`, `bvid`, `url` |
| **Bilibili Comments** | `opencli bilibili comments BV1xx... --limit 20` | `COOKIE` / `read` | `rpid`, `author`, `text`, `likes`, `created_at`, `replies_count` |
| **Bilibili Creator** | `opencli bilibili creator-stats BV1xx...` | `COOKIE` / `read` | `bvid`, `metric`, `value`, `unit` |

**Sources:** `[docs/adapters/browser/bilibili.md:1-120]()`

---

## 4. Other Major Social and Content Platforms

OpenCLI registers adapters for several other prominent social and content networks under `clis/`:

* **YouTube (`clis/youtube/`):** Implements channel inspection, video metadata extraction, and transcript scraping (`[docs/adapters/browser/youtube.md]()`), normalizing timestamps and subtitle text tracks into structured JSON or tabular outputs.
* **Reddit (`clis/reddit/`):** Provides subreddit and post search (`[clis/reddit/search.js]()`), thread traversal, and comment tree extraction leveraging Reddit's JSON endpoints or DOM fallbacks.
* **LinkedIn (`clis/linkedin/`):** Features people search (`[clis/linkedin/people-search.js]()`) and professional profile data extraction using authenticated browser sessions and DOM inspection.
* **Zhihu (`clis/zhihu/`):** Handles answer extraction, comment threading (`[clis/zhihu/answer-comments.js]()`), and user profile analysis through authenticated cookie sessions.
* **Instagram, TikTok, Douyin, Weibo, Facebook:** Standardize content discovery, media downloading, and timeline parsing across diverse DOM layouts and API transport mechanisms.

**Sources:** `[clis/xiaohongshu/search.js:1-179]`, `[clis/twitter/tweets.js:1-155]`, `[docs/adapters/browser/bilibili.md:1-120]()`

---

# Page: AI Chat, Commerce and Utility Adapters

# AI Chat, Commerce and Utility Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/12306/me.js](clis/12306/me.js)
- [clis/12306/orders.js](clis/12306/orders.js)
- [clis/12306/passengers.js](clis/12306/passengers.js)
- [clis/12306/price.js](clis/12306/price.js)
- [clis/12306/stations.js](clis/12306/stations.js)
- [clis/12306/train.js](clis/12306/train.js)
- [clis/12306/trains.js](clis/12306/trains.js)
- [clis/12306/utils.js](clis/12306/utils.js)
- [clis/12306/utils.test.js](clis/12306/utils.test.js)
- [clis/1688/auth.js](clis/1688/auth.js)
- [clis/1point3acres/auth.js](clis/1point3acres/auth.js)
- [clis/1point3acres/auth.test.js](clis/1point3acres/auth.test.js)
- [clis/_shared/google-account.js](clis/_shared/google-account.js)
- [clis/amazon/auth.js](clis/amazon/auth.js)
- [clis/amazon/discussion.js](clis/amazon/discussion.js)
- [clis/amazon/discussion.test.js](clis/amazon/discussion.test.js)
- [clis/amazon/product.js](clis/amazon/product.js)
- [clis/amazon/shared.js](clis/amazon/shared.js)
- [clis/amazon/shared.test.js](clis/amazon/shared.test.js)
- [clis/band/auth.js](clis/band/auth.js)
- [clis/boss/__fixtures__/detail.html](clis/boss/__fixtures__/detail.html)
- [clis/boss/auth.js](clis/boss/auth.js)
- [clis/boss/auth.test.js](clis/boss/auth.test.js)
- [clis/boss/chatlist.js](clis/boss/chatlist.js)
- [clis/boss/chatmsg.js](clis/boss/chatmsg.js)
- [clis/boss/detail.js](clis/boss/detail.js)
- [clis/boss/detail.test.js](clis/boss/detail.test.js)
- [clis/boss/search.js](clis/boss/search.js)
- [clis/boss/search.test.js](clis/boss/search.test.js)
- [clis/boss/utils.js](clis/boss/utils.js)
- [clis/boss/utils.test.js](clis/boss/utils.test.js)
- [clis/chaoxing/auth.js](clis/chaoxing/auth.js)
- [clis/chatgpt/ask-file.js](clis/chatgpt/ask-file.js)
- [clis/chatgpt/ask-file.test.js](clis/chatgpt/ask-file.test.js)
- [clis/chatgpt/ask.js](clis/chatgpt/ask.js)
- [clis/chatgpt/commands.test.js](clis/chatgpt/commands.test.js)
- [clis/chatgpt/current-ui.test.js](clis/chatgpt/current-ui.test.js)
- [clis/chatgpt/detail.js](clis/chatgpt/detail.js)
- [clis/chatgpt/file-upload-scope.test.js](clis/chatgpt/file-upload-scope.test.js)
- [clis/chatgpt/history.js](clis/chatgpt/history.js)
- [clis/chatgpt/image.js](clis/chatgpt/image.js)
- [clis/chatgpt/image.test.js](clis/chatgpt/image.test.js)
- [clis/chatgpt/model.js](clis/chatgpt/model.js)
- [clis/chatgpt/model.test.js](clis/chatgpt/model.test.js)
- [clis/chatgpt/new.js](clis/chatgpt/new.js)
- [clis/chatgpt/read.js](clis/chatgpt/read.js)
- [clis/chatgpt/send.js](clis/chatgpt/send.js)
- [clis/chatgpt/utils.js](clis/chatgpt/utils.js)
- [clis/chatgpt/utils.test.js](clis/chatgpt/utils.test.js)
- [clis/claude/ask.js](clis/claude/ask.js)
- [clis/claude/ask.test.js](clis/claude/ask.test.js)
- [clis/claude/commands.test.js](clis/claude/commands.test.js)
- [clis/claude/detail.js](clis/claude/detail.js)
- [clis/claude/history.js](clis/claude/history.js)
- [clis/claude/new.js](clis/claude/new.js)
- [clis/claude/read.js](clis/claude/read.js)
- [clis/claude/send.js](clis/claude/send.js)
- [clis/claude/status.js](clis/claude/status.js)
- [clis/claude/utils.js](clis/claude/utils.js)
- [clis/ctrip/attraction.js](clis/ctrip/attraction.js)
- [clis/ctrip/bus.js](clis/ctrip/bus.js)
- [clis/ctrip/cruise.js](clis/ctrip/cruise.js)
- [clis/ctrip/ctrip.test.js](clis/ctrip/ctrip.test.js)
- [clis/ctrip/ferry.js](clis/ctrip/ferry.js)
- [clis/ctrip/flight-round.js](clis/ctrip/flight-round.js)
- [clis/ctrip/flight.js](clis/ctrip/flight.js)
- [clis/ctrip/hotel-search.js](clis/ctrip/hotel-search.js)
- [clis/ctrip/hotel-suggest.js](clis/ctrip/hotel-suggest.js)
- [clis/ctrip/hotel.js](clis/ctrip/hotel.js)
- [clis/ctrip/search.js](clis/ctrip/search.js)
- [clis/ctrip/utils.js](clis/ctrip/utils.js)
- [clis/dblp/author.js](clis/dblp/author.js)
- [clis/dblp/browser.js](clis/dblp/browser.js)
- [clis/dblp/browser.test.js](clis/dblp/browser.test.js)
- [clis/dblp/dblp.test.js](clis/dblp/dblp.test.js)
- [clis/dblp/paper.js](clis/dblp/paper.js)
- [clis/dblp/search.js](clis/dblp/search.js)
- [clis/dblp/utils.js](clis/dblp/utils.js)
- [clis/dblp/venue.js](clis/dblp/venue.js)
- [clis/deepseek/ask.js](clis/deepseek/ask.js)
- [clis/deepseek/ask.test.js](clis/deepseek/ask.test.js)
- [clis/deepseek/detail.js](clis/deepseek/detail.js)
- [clis/deepseek/history.js](clis/deepseek/history.js)
- [clis/deepseek/new.js](clis/deepseek/new.js)
- [clis/deepseek/read.js](clis/deepseek/read.js)
- [clis/deepseek/send.js](clis/deepseek/send.js)
- [clis/deepseek/send.test.js](clis/deepseek/send.test.js)
- [clis/deepseek/status.js](clis/deepseek/status.js)
- [clis/deepseek/usage.js](clis/deepseek/usage.js)
- [clis/deepseek/utils.js](clis/deepseek/utils.js)
- [clis/deepseek/utils.test.js](clis/deepseek/utils.test.js)
- [clis/dianping/__fixtures__/search.html](clis/dianping/__fixtures__/search.html)
- [clis/dianping/__fixtures__/shop.html](clis/dianping/__fixtures__/shop.html)
- [clis/dianping/auth.js](clis/dianping/auth.js)
- [clis/dianping/cityResolver.js](clis/dianping/cityResolver.js)
- [clis/dianping/dianping.test.js](clis/dianping/dianping.test.js)
- [clis/dianping/search.js](clis/dianping/search.js)
- [clis/dianping/shop.js](clis/dianping/shop.js)
- [clis/dianping/utils.js](clis/dianping/utils.js)
- [clis/douban/movie-hot.js](clis/douban/movie-hot.js)
- [clis/douban/search.js](clis/douban/search.js)
- [clis/douban/subject.js](clis/douban/subject.js)
- [clis/douban/utils.js](clis/douban/utils.js)
- [clis/douban/utils.test.js](clis/douban/utils.test.js)
- [clis/doubao/ask.js](clis/doubao/ask.js)
- [clis/doubao/utils.js](clis/doubao/utils.js)
- [clis/doubao/utils.test.js](clis/doubao/utils.test.js)
- [clis/douyin/draft.test.js](clis/douyin/draft.test.js)
- [clis/dribbble/auth.js](clis/dribbble/auth.js)
- [clis/dribbble/collection.js](clis/dribbble/collection.js)
- [clis/dribbble/designer.js](clis/dribbble/designer.js)
- [clis/dribbble/dribbble.test.js](clis/dribbble/dribbble.test.js)
- [clis/dribbble/member.js](clis/dribbble/member.js)
- [clis/dribbble/portfolio.js](clis/dribbble/portfolio.js)
- [clis/dribbble/profile.js](clis/dribbble/profile.js)
- [clis/dribbble/service.js](clis/dribbble/service.js)
- [clis/dribbble/shot-detail.js](clis/dribbble/shot-detail.js)
- [clis/dribbble/shot.js](clis/dribbble/shot.js)
- [clis/dribbble/utils.js](clis/dribbble/utils.js)
- [clis/gemini/ask.js](clis/gemini/ask.js)
- [clis/gemini/ask.test.js](clis/gemini/ask.test.js)
- [clis/gemini/auth.test.js](clis/gemini/auth.test.js)
- [clis/gemini/current-ui.test.js](clis/gemini/current-ui.test.js)
- [clis/gemini/deep-research-result.js](clis/gemini/deep-research-result.js)
- [clis/gemini/deep-research.js](clis/gemini/deep-research.js)
- [clis/gemini/models.js](clis/gemini/models.js)
- [clis/gemini/models.test.js](clis/gemini/models.test.js)
- [clis/gemini/reply-state.test.js](clis/gemini/reply-state.test.js)
- [clis/gemini/utils.js](clis/gemini/utils.js)
- [clis/gemini/utils.test.js](clis/gemini/utils.test.js)
- [clis/gmail/attachments.js](clis/gmail/attachments.js)
- [clis/gmail/auth.js](clis/gmail/auth.js)
- [clis/gmail/labels.js](clis/gmail/labels.js)
- [clis/gmail/search.js](clis/gmail/search.js)
- [clis/gmail/thread.js](clis/gmail/thread.js)
- [clis/gmail/utils.js](clis/gmail/utils.js)
- [clis/gmail/utils.test.js](clis/gmail/utils.test.js)
- [clis/grok/ask.js](clis/grok/ask.js)
- [clis/grok/ask.test.js](clis/grok/ask.test.js)
- [clis/grok/delete.js](clis/grok/delete.js)
- [clis/grok/export-all.js](clis/grok/export-all.js)
- [clis/grok/export-utils.js](clis/grok/export-utils.js)
- [clis/grok/export.js](clis/grok/export.js)
- [clis/grok/export.test.js](clis/grok/export.test.js)
- [clis/grok/image.js](clis/grok/image.js)
- [clis/grok/image.test.ts](clis/grok/image.test.ts)
- [clis/grok/pin.js](clis/grok/pin.js)
- [clis/grok/utils.js](clis/grok/utils.js)
- [clis/grok/utils.test.js](clis/grok/utils.test.js)
- [clis/instagram/note.test.js](clis/instagram/note.test.js)
- [clis/instagram/story.test.js](clis/instagram/story.test.js)
- [clis/jd/commands.test.js](clis/jd/commands.test.js)
- [clis/jianyu/search.js](clis/jianyu/search.js)
- [clis/jianyu/search.test.js](clis/jianyu/search.test.js)
- [clis/jianyu/shared/procurement-detail.js](clis/jianyu/shared/procurement-detail.js)
- [clis/jianyu/shared/procurement-detail.test.js](clis/jianyu/shared/procurement-detail.test.js)
- [clis/jike/auth-read.test.js](clis/jike/auth-read.test.js)
- [clis/jike/auth.js](clis/jike/auth.js)
- [clis/jike/feed.js](clis/jike/feed.js)
- [clis/jike/notifications.js](clis/jike/notifications.js)
- [clis/jike/notifications.test.js](clis/jike/notifications.test.js)
- [clis/jike/search.js](clis/jike/search.js)
- [clis/jike/search.test.js](clis/jike/search.test.js)
- [clis/jike/utils.js](clis/jike/utils.js)
- [clis/jimeng/auth.js](clis/jimeng/auth.js)
- [clis/kimi/_utils.js](clis/kimi/_utils.js)
- [clis/kimi/audit-extras.js](clis/kimi/audit-extras.js)
- [clis/kimi/chat.js](clis/kimi/chat.js)
- [clis/kimi/kimi.test.js](clis/kimi/kimi.test.js)
- [clis/kimi/storage.js](clis/kimi/storage.js)
- [clis/kimi/ui.js](clis/kimi/ui.js)
- [clis/kimi/usage.js](clis/kimi/usage.js)
- [clis/linkedin-learning/course.js](clis/linkedin-learning/course.js)
- [clis/linkedin-learning/course.test.js](clis/linkedin-learning/course.test.js)
- [clis/linkedin-learning/search.js](clis/linkedin-learning/search.js)
- [clis/linkedin-learning/search.test.js](clis/linkedin-learning/search.test.js)
- [clis/linkedin-learning/shared.js](clis/linkedin-learning/shared.js)
- [clis/linkedin-learning/shared.test.js](clis/linkedin-learning/shared.test.js)
- [clis/linkedin-learning/test-helpers.js](clis/linkedin-learning/test-helpers.js)
- [clis/linkedin-learning/trending.js](clis/linkedin-learning/trending.js)
- [clis/linkedin-learning/trending.test.js](clis/linkedin-learning/trending.test.js)
- [clis/linux-do/feed.js](clis/linux-do/feed.js)
- [clis/linux-do/feed.test.js](clis/linux-do/feed.test.js)
- [clis/linux-do/format.js](clis/linux-do/format.js)
- [clis/linux-do/format.test.js](clis/linux-do/format.test.js)
- [clis/linux-do/topic-content.js](clis/linux-do/topic-content.js)
- [clis/linux-do/topic.js](clis/linux-do/topic.js)
- [clis/linux-do/user-posts.js](clis/linux-do/user-posts.js)
- [clis/linux-do/user-topics.js](clis/linux-do/user-topics.js)
- [clis/maimai/auth.js](clis/maimai/auth.js)
- [clis/notebooklm/add-source.js](clis/notebooklm/add-source.js)
- [clis/notebooklm/auth.js](clis/notebooklm/auth.js)
- [clis/notebooklm/list.js](clis/notebooklm/list.js)
- [clis/notebooklm/rpc.js](clis/notebooklm/rpc.js)
- [clis/notebooklm/rpc.test.js](clis/notebooklm/rpc.test.js)
- [clis/notebooklm/shared.js](clis/notebooklm/shared.js)
- [clis/notebooklm/status.js](clis/notebooklm/status.js)
- [clis/notebooklm/utils.js](clis/notebooklm/utils.js)
- [clis/notebooklm/utils.test.js](clis/notebooklm/utils.test.js)
- [clis/nowcoder/auth.js](clis/nowcoder/auth.js)
- [clis/pixiv/bookmark-download.js](clis/pixiv/bookmark-download.js)
- [clis/pixiv/bookmark-download.test.js](clis/pixiv/bookmark-download.test.js)
- [clis/pixiv/bookmark-utils.js](clis/pixiv/bookmark-utils.js)
- [clis/pixiv/bookmarks.js](clis/pixiv/bookmarks.js)
- [clis/pixiv/bookmarks.test.js](clis/pixiv/bookmarks.test.js)
- [clis/pixiv/me.js](clis/pixiv/me.js)
- [clis/pixiv/novel-download-utils.js](clis/pixiv/novel-download-utils.js)
- [clis/pixiv/novel-download.js](clis/pixiv/novel-download.js)
- [clis/pixiv/novel-download.test.js](clis/pixiv/novel-download.test.js)
- [clis/proton/helpers.js](clis/proton/helpers.js)
- [clis/proton/helpers.test.js](clis/proton/helpers.test.js)
- [clis/proton/inbox.js](clis/proton/inbox.js)
- [clis/proton/login.js](clis/proton/login.js)
- [clis/proton/whoami.js](clis/proton/whoami.js)
- [clis/qwen/ask.js](clis/qwen/ask.js)
- [clis/qwen/ask.test.js](clis/qwen/ask.test.js)
- [clis/qwen/detail.js](clis/qwen/detail.js)
- [clis/qwen/history.js](clis/qwen/history.js)
- [clis/qwen/image.js](clis/qwen/image.js)
- [clis/qwen/new.js](clis/qwen/new.js)
- [clis/qwen/read.js](clis/qwen/read.js)
- [clis/qwen/send.js](clis/qwen/send.js)
- [clis/qwen/status.js](clis/qwen/status.js)
- [clis/qwen/utils.js](clis/qwen/utils.js)
- [clis/qwen/utils.test.js](clis/qwen/utils.test.js)
- [clis/taobao/add-cart.js](clis/taobao/add-cart.js)
- [clis/taobao/cart-action.js](clis/taobao/cart-action.js)
- [clis/taobao/cart-action.test.js](clis/taobao/cart-action.test.js)
- [clis/taobao/commands.test.js](clis/taobao/commands.test.js)
- [clis/taobao/detail.js](clis/taobao/detail.js)
- [clis/taobao/page-state.js](clis/taobao/page-state.js)
- [clis/taobao/reviews.js](clis/taobao/reviews.js)
- [clis/taobao/search.js](clis/taobao/search.js)
- [clis/test-utils.js](clis/test-utils.js)
- [clis/toutiao/articles.js](clis/toutiao/articles.js)
- [clis/toutiao/hot.js](clis/toutiao/hot.js)
- [clis/toutiao/recommend.js](clis/toutiao/recommend.js)
- [clis/toutiao/toutiao.test.js](clis/toutiao/toutiao.test.js)
- [clis/toutiao/utils.js](clis/toutiao/utils.js)
- [clis/trip/attraction.js](clis/trip/attraction.js)
- [clis/trip/car.js](clis/trip/car.js)
- [clis/trip/deals.js](clis/trip/deals.js)
- [clis/trip/flight-round.js](clis/trip/flight-round.js)
- [clis/trip/flight.js](clis/trip/flight.js)
- [clis/trip/hotel-search.js](clis/trip/hotel-search.js)
- [clis/trip/hotel.js](clis/trip/hotel.js)
- [clis/trip/package.js](clis/trip/package.js)
- [clis/trip/search.js](clis/trip/search.js)
- [clis/trip/tour.js](clis/trip/tour.js)
- [clis/trip/trip.test.js](clis/trip/trip.test.js)
- [clis/trip/utils.js](clis/trip/utils.js)
- [clis/web/read.js](clis/web/read.js)
- [clis/web/read.test.js](clis/web/read.test.js)
- [clis/weixin/create-draft.js](clis/weixin/create-draft.js)
- [clis/weixin/download.js](clis/weixin/download.js)
- [clis/weixin/download.test.js](clis/weixin/download.test.js)
- [clis/weixin/drafts.js](clis/weixin/drafts.js)
- [clis/weixin/drafts.test.js](clis/weixin/drafts.test.js)
- [clis/weixin/search.js](clis/weixin/search.js)
- [clis/weixin/search.test.js](clis/weixin/search.test.js)
- [clis/xianyu/chat.js](clis/xianyu/chat.js)
- [clis/xianyu/chat.test.js](clis/xianyu/chat.test.js)
- [clis/xianyu/im.js](clis/xianyu/im.js)
- [clis/xianyu/im.test.js](clis/xianyu/im.test.js)
- [clis/xianyu/inbox.js](clis/xianyu/inbox.js)
- [clis/xianyu/messages.js](clis/xianyu/messages.js)
- [clis/xianyu/reply.js](clis/xianyu/reply.js)
- [clis/xianyu/search.js](clis/xianyu/search.js)
- [clis/xianyu/search.test.js](clis/xianyu/search.test.js)
- [clis/xueqiu/comments.js](clis/xueqiu/comments.js)
- [clis/xueqiu/comments.test.js](clis/xueqiu/comments.test.js)
- [clis/xueqiu/earnings-date.js](clis/xueqiu/earnings-date.js)
- [clis/xueqiu/feed.js](clis/xueqiu/feed.js)
- [clis/xueqiu/hot.js](clis/xueqiu/hot.js)
- [clis/xueqiu/kline.js](clis/xueqiu/kline.js)
- [clis/xueqiu/search.js](clis/xueqiu/search.js)
- [clis/xueqiu/utils.js](clis/xueqiu/utils.js)
- [clis/xueqiu/utils.test.js](clis/xueqiu/utils.test.js)
- [docs/adapters/browser/12306.md](docs/adapters/browser/12306.md)
- [docs/adapters/browser/1point3acres.md](docs/adapters/browser/1point3acres.md)
- [docs/adapters/browser/amazon.md](docs/adapters/browser/amazon.md)
- [docs/adapters/browser/chatgpt.md](docs/adapters/browser/chatgpt.md)
- [docs/adapters/browser/claude.md](docs/adapters/browser/claude.md)
- [docs/adapters/browser/ctrip.md](docs/adapters/browser/ctrip.md)
- [docs/adapters/browser/dblp.md](docs/adapters/browser/dblp.md)
- [docs/adapters/browser/deepseek.md](docs/adapters/browser/deepseek.md)
- [docs/adapters/browser/dianping.md](docs/adapters/browser/dianping.md)
- [docs/adapters/browser/douban.md](docs/adapters/browser/douban.md)
- [docs/adapters/browser/gemini.md](docs/adapters/browser/gemini.md)
- [docs/adapters/browser/gmail.md](docs/adapters/browser/gmail.md)
- [docs/adapters/browser/grok.md](docs/adapters/browser/grok.md)
- [docs/adapters/browser/jd.md](docs/adapters/browser/jd.md)
- [docs/adapters/browser/jianyu.md](docs/adapters/browser/jianyu.md)
- [docs/adapters/browser/kimi.md](docs/adapters/browser/kimi.md)
- [docs/adapters/browser/notebooklm.md](docs/adapters/browser/notebooklm.md)
- [docs/adapters/browser/proton.md](docs/adapters/browser/proton.md)
- [docs/adapters/browser/qwen.md](docs/adapters/browser/qwen.md)
- [docs/adapters/browser/taobao.md](docs/adapters/browser/taobao.md)
- [docs/adapters/browser/toutiao.md](docs/adapters/browser/toutiao.md)
- [docs/adapters/browser/web.md](docs/adapters/browser/web.md)
- [docs/adapters/browser/weixin.md](docs/adapters/browser/weixin.md)
- [docs/adapters/browser/xianyu.md](docs/adapters/browser/xianyu.md)
- [docs/conventions/listing-detail-id-pairing.md](docs/conventions/listing-detail-id-pairing.md)
- [scripts/check-listing-id-pairing.mjs](scripts/check-listing-id-pairing.mjs)
- [src/browser/__fixtures__/article-extract/deno-v2.html](src/browser/__fixtures__/article-extract/deno-v2.html)
- [src/browser/__fixtures__/article-extract/openai-cookbook-readme.txt](src/browser/__fixtures__/article-extract/openai-cookbook-readme.txt)
- [src/browser/__fixtures__/article-extract/wikipedia-markdown.html](src/browser/__fixtures__/article-extract/wikipedia-markdown.html)
- [src/browser/article-extract.e2e.test.ts](src/browser/article-extract.e2e.test.ts)
- [src/browser/article-extract.test.ts](src/browser/article-extract.test.ts)
- [src/browser/article-extract.ts](src/browser/article-extract.ts)
- [src/download/progress.test.ts](src/download/progress.test.ts)
- [src/download/progress.ts](src/download/progress.ts)
- [src/logger.ts](src/logger.ts)
- [src/types/turndown-plugin-gfm.d.ts](src/types/turndown-plugin-gfm.d.ts)
- [tests/e2e/douban.test.ts](tests/e2e/douban.test.ts)

</details>



This page provides a deep technical dive into OpenCLI's AI-assistant adapters (`chatgpt`, `claude`, `gemini`, `deepseek`, `grok`, `kimi`, `qwen`, `doubao`, `notebooklm`) and their shared interaction patterns, alongside commerce (`taobao`, `amazon`, `jd`, `dianping`), travel and transit (`ctrip`, `trip`, `12306`), finance (`xueqiu`), professional networks (`boss`), and utility/developer platforms (`dblp`, `linux-do`, `gmail`, `proton`, `pixiv`, `web read`).

---

## 1. AI-Assistant Adapters and Shared Patterns

OpenCLI provides robust browser automation adapters for major proprietary and open-weights conversational AI web interfaces. Rather than depending on changing, undocumented backend REST APIs or official developer keys (which often restrict tool use or web browsing), OpenCLI drives the authenticated user's active browser session via the Browser Bridge extension and Chrome DevTools Protocol (CDP).

Across nearly all conversational AI adapters, a consistent core command set is implemented:
- `ask`: Submits a prompt to the active session composer, waits for the generation to complete, and returns the response text [docs/adapters/browser/chatgpt.md]().
- `send`: Submits a prompt into the active session composer without blocking or waiting for the model completion [docs/adapters/browser/chatgpt.md]().
- `read`: Extracts the transcript or message history from the current conversation view [docs/adapters/browser/chatgpt.md]().
- `history`: Scrapes the visible sidebar links to list prior conversation threads [docs/adapters/browser/chatgpt.md]().
- `detail`: Opens a specific historical conversation ID or URL and extracts its content [docs/adapters/browser/chatgpt.md]().

### Natural Language Space to Code Entity Space: AI Chat Routing

```mermaid
graph TD
    NL1[""opencli chatgpt ask 'prompt'""] --> CLI1["askCommand in clis/chatgpt/ask.js"]
    NL2[""opencli deepseek ask --think""] --> CLI2["askCommand in clis/deepseek/ask.js"]
    NL3[""opencli gemini ask 'prompt'""] --> CLI3["askCommand in clis/gemini/ask.js"]
    CLI1 --> U1["ensureOnChatGPT / sendChatGPTMessage in clis/chatgpt/utils.js"]
    CLI2 --> U2["ensureOnDeepSeek / sendMessage / parseThinkingResponse in clis/deepseek/utils.js"]
    CLI3 --> U3["ensureOnGemini / sendGeminiMessage in clis/gemini/utils.js"]
    U1 --> CDP["Browser Bridge CDP page.evaluate()"]
    U2 --> CDP
    U3 --> CDP
```
*Sources: [docs/adapters/browser/chatgpt.md](), [clis/chatgpt/utils.js](), [clis/deepseek/ask.js](), [clis/deepseek/utils.js](), [clis/gemini/utils.js]()*

---

## 2. Advanced AI Capabilities: Reasoning, Models, and Attachments

AI adapters manage complex client-side Single Page Application (SPA) DOM structures, dynamic React/Vue state trees, and asynchronous streaming output.

### Model Selection and Intelligence Tiers
Adapters expose model configuration through flags like `--model` or dedicated subcommands. For instance, the ChatGPT adapter supports intelligence tiers (`fast`, `balanced`, `advanced`, `very-high`, `pro`) which map to internal configuration slugs and localized option labels [clis/chatgpt/utils.js:12-68](). DeepSeek supports explicit model switching (`instant`, `expert`, `vision`) via DOM radio button clicks [clis/deepseek/utils.js:72-84](), failing fast if a user attempts to switch models inside an existing thread [clis/deepseek/ask.js:83-90]().

### Reasoning and DeepThink Parsing
Adapters handling reasoning models (such as DeepSeek's DeepThink or ChatGPT's extended thinking) separate chain-of-thought blocks from final answers. The DeepSeek utility inspects raw response bubbles for thinking headers (e.g., `Thought for X seconds` or `已思考（用时 X 秒）`) and parses them into distinct structured fields (`thinking`, `thinking_time`, and `response`) rather than naive newline splitting that might corrupt multi-paragraph answers [clis/deepseek/utils.js:148-165](), [clis/deepseek/utils.test.js:48-128]().

### File and Image Attachments
Command variants such as `ask-file` [docs/adapters/browser/chatgpt.md]() and file-augmented prompts [clis/deepseek/ask.js:119-140]() interact with hidden file inputs or drag-and-drop zones. The DeepSeek `sendWithFile` helper verifies that file preview chips mount successfully and that the send button becomes active before triggering submission [clis/deepseek/utils.test.js:141-182](). Similarly, the ChatGPT image generation command (`opencli chatgpt image`) uploads local reference assets, monitors generation streams, handles dynamic transient-to-persisted conversation ID transitions, and saves resulting binary assets locally [clis/chatgpt/image.js:61-158](), [clis/chatgpt/utils.test.js:81-172]().

### AI Prompt Execution Flow

```mermaid
graph TD
    Start["CLI Invocation"] --> CheckSession["Resolve siteSession persistent or ephemeral"]
    CheckSession --> Navigate["ensureOnChatGPT / ensureOnDeepSeek"]
    Navigate --> SelectModel["selectChatGPTModel or selectModel"]
    SelectModel --> SetFeatures["setFeature DeepThink or Search"]
    SetFeatures --> AttachFiles["sendWithFile or uploadChatGPTImages"]
    AttachFiles --> Send["sendMessage or sendChatGPTMessage"]
    Send --> Poll["waitForResponse or waitForChatGPTImages"]
    Poll --> Render["Return Structured JSON or Markdown Rows"]
```
*Sources: [clis/chatgpt/image.js](), [clis/chatgpt/utils.js](), [clis/deepseek/ask.js](), [clis/deepseek/utils.js]() *

---

## 3. Commerce, Travel, and Finance Adapters

Beyond conversational assistants, OpenCLI features a rich ecosystem of structured adapters for high-value transactional and informational domains.

### Commerce and Local Discovery (Taobao, Amazon, JD, Dianping)
Commerce adapters execute search queries, parse product grids, extract pricing matrices, and inspect reviews. Because e-commerce platforms heavily rely on anti-scraping measures, these adapters utilize the user's authenticated Chrome session (`Strategy.COOKIE` or `Strategy.HEADER`), navigating category pages and extracting structured item records while respecting rate limits and handling dynamic DOM hydration.

### Travel and Transit Automation (Ctrip, Trip, 12306)
Travel adapters like `ctrip`, `trip`, and `12306` parse complex multi-parameter transit schedules, hotel availability, and landmark lookups. 
- The Ctrip test suite validates strict argument parsing boundaries—such as ensuring `--limit` falls strictly between `1` and `50` without silent clamping [clis/ctrip/ctrip.test.js:107-130]()—and coordinate resolution prioritizing mainland GCJ-02 coordinates (`gdLat`/`gdLon`) over global WGS-84 variants (`lat`/`lon`) [clis/ctrip/ctrip.test.js:132-142]().
- Railway adapters (`12306`) automate station code resolution, date parsing, and ticket availability checks against live booking interfaces.

### Finance and Professional Networks (Xueqiu, Boss)
- **Xueqiu**: Scrapes real-time stock quotes, financial discussions, hot stock rankings, and portfolio sentiment using authenticated session tokens [clis/xueqiu/hot.js]().
- **Boss (Zhipin)**: Automates job searches, company profile inspection, and recruiter interaction flows.

---

## 4. Utility, Dev, and Web Reading Adapters

Utility adapters bridge developer platforms, email providers, and generic web content extraction.

### Developer & Community Platforms (DBLP, Linux-Do, Gmail, Proton, Pixiv)
- **DBLP**: Queries computer science bibliography databases for author publications and citation metrics.
- **Linux-Do**: Interacts with the Discourse-based Linux-Do community forum to read topics and fetch user feeds.
- **Gmail & Proton**: Provide secure mailbox inspection and message searching within the authenticated browser context.
- **Pixiv**: Searches and downloads high-resolution illustrations and manga assets.

### Generic Web Reading (`web read`)
The generic `web read` adapter fetches any arbitrary URL and converts it into clean Markdown [clis/web/read.js:1-15](). It employs browser-side DOM heuristic parsing to locate primary content blocks in order of precedence:
1. `<article>` elements [clis/web/read.js:5]()
2. `[role="main"]` elements [clis/web/read.js:6]()
3. `<main>` elements [clis/web/read.js:7]()
4. The largest text-dense container block as a fallback [clis/web/read.js:8]()

It then pipes the extracted DOM subtree through the shared article download subsystem (Turndown HTML-to-Markdown conversion combined with image asset downloader steps) [clis/web/read.js:10-17]().

---

## Sources
- [docs/adapters/browser/chatgpt.md]()
- [clis/chatgpt/utils.js]()
- [clis/chatgpt/utils.test.js]()
- [clis/chatgpt/image.js]()
- [clis/deepseek/utils.js]()
- [clis/deepseek/utils.test.js]()
- [clis/deepseek/ask.js]()
- [clis/gemini/utils.js]()
- [clis/ctrip/ctrip.test.js]()
- [clis/web/read.js]()

---

# Page: Output Formats and Options

# Output Formats and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/rate-limiter-plugin.md](docs/advanced/rate-limiter-plugin.md)
- [src/command-output.test.ts](src/command-output.test.ts)
- [src/command-output.ts](src/command-output.ts)
- [src/commanderAdapter.test.ts](src/commanderAdapter.test.ts)
- [src/commanderAdapter.ts](src/commanderAdapter.ts)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/commands/browser.ts](src/commands/browser.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/hooks.ts](src/hooks.ts)
- [src/output.test.ts](src/output.test.ts)
- [src/output.ts](src/output.ts)
- [tests/e2e/management.test.ts](tests/e2e/management.test.ts)

</details>



This document details OpenCLI's output formatting architecture, the JSON-by-default agent contract, human-readable format renderers (`table`, `yaml`, `markdown`, `csv`, `plain`), TTY auto-downgrade behavior, and command-line options including verbose mode (`-v`), result limiting (`--limit`), and browser session options (`--window`, `--site-session`, `--keep-tab`, `--profile`).

## Agent JSON-by-Default Contract and Command Output

OpenCLI operates under a JSON-by-default agent contract. All execution results and failures are serialized into structured JSON envelopes by `src/command-output.ts` unless a human-readable format is explicitly requested or negotiated via TTY detection.

- **`emitResult(data)`**: Wraps successful payloads into `{ ok: true, data: data ?? null }` and prints them via `console.log` [src/command-output.ts:16-20]().
- **`emitFailure(error, exitCode)`**: Converts thrown errors (including `CliError` and raw exceptions) into structured error envelopes containing `ok: false`, error `code`, `message`, optional `hint`, and Unix process exit codes [src/command-output.ts:22-49]().

The following diagram illustrates how execution results are processed by the command output subsystem to fulfill the agent contract.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CommandRun["CLI Command Execution"]
        RawResult["Command Data / Error"]
        EnvelopeOutput["JSON Wire Envelope"]
    end

    subgraph "Code Entity Space"
        CommandRun --> ExecCmd["executeCommand()<br/>src/execution.ts"]
        ExecCmd --> SuccessBranch{"Success?"}
        
        SuccessBranch -->|Yes| EmitRes["emitResult(data)<br/>src/command-output.ts:16"]
        EmitRes --> WireSuccess["{ok: true, data}<br/>src/command-output.ts:19"]
        
        SuccessBranch -->|No| EmitFail["emitFailure(error, exitCode)<br/>src/command-output.ts:22"]
        EmitFail --> ToEnv["toEnvelope(error)<br/>src/errors.ts"]
        ToEnv --> WireError["{ok: false, error}<br/>src/command-output.ts:47"]
    end

    WireSuccess --> EnvelopeOutput
    WireError --> EnvelopeOutput
```
**Sources:** [src/command-output.ts:16-49](), [src/errors.ts]()

---

## Format Selection Architecture and TTY Auto-Downgrade

When executing commands via Commander subcommands, options such as `-f`, `--format`, `-v`, `--verbose`, and browser parameters are parsed in `src/commanderAdapter.ts` [src/commanderAdapter.ts:55-64]() and dispatched to `src/output.ts` via `render()` [src/output.ts:31-41]().

### TTY Detection and Downgrade Rules
The `render()` function inspects `process.stdout.isTTY` to determine whether to emit structured JSON/YAML or human-formatted tables:
1. **Explicit Flag (`fmtExplicit: true`)**: If the user explicitly passes `-f <format>` on the command line, that format is honored regardless of TTY status [src/output.test.ts:59-66]().
2. **Non-TTY Auto-Downgrade**: If `process.stdout.isTTY` is `false` and no explicit format was provided, `render()` falls back to JSON or YAML formatting to support machine consumption and piping [src/output.test.ts:30-36]().
3. **TTY Default**: When running in an interactive terminal without an explicit format, the default `table` format is rendered [src/output.test.ts:38-43]().

The following diagram maps the format selection and TTY auto-downgrade data flow.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCmd["CLI Request with -f / Pipe"]
        RenderedTerminal["Formatted Terminal Output"]
    end

    subgraph "Code Entity Space"
        UserCmd --> Action["subCmd.action()<br/>src/commanderAdapter.ts:76"]
        Action --> RenderCall["render(result, opts)<br/>src/output.ts:31"]
        
        RenderCall --> NormFmt["normalizeOutputFormat(opts.fmt)<br/>src/output.ts:32"]
        NormFmt --> CheckExplicit{"opts.fmtExplicit === true<br/>or isTTY?"}
        
        CheckExplicit -->|Json Format| EmitJson["emitResult(data)<br/>src/output.ts:33"]
        CheckExplicit -->|Human Format + Non-TTY| AutoDown["Auto-downgrade to YAML/JSON<br/>src/output.test.ts:30"]
        CheckExplicit -->|Human Format + TTY| FormatSwitch{"Switch fmt"}
        
        FormatSwitch -->|"plain"| RenderPlain["renderPlain()<br/>src/output.ts:74"]
        FormatSwitch -->|"md/markdown"| RenderMd["renderMarkdown()<br/>src/output.ts:101"]
        FormatSwitch -->|"csv"| RenderCsv["renderCsv()<br/>src/output.ts:125"]
        FormatSwitch -->|"yaml/yml"| RenderYaml["renderYaml()<br/>src/output.ts:139"]
        FormatSwitch -->|"table" (default)| RenderTable["renderTable()<br/>src/output.ts:43"]
    end

    EmitJson --> RenderedTerminal
    AutoDown --> RenderedTerminal
    RenderPlain --> RenderedTerminal
    RenderMd --> RenderedTerminal
    RenderCsv --> RenderedTerminal
    RenderYaml --> RenderedTerminal
    RenderTable --> RenderedTerminal
```
**Sources:** [src/output.ts:31-41](), [src/commanderAdapter.ts:76-142](), [src/output.test.ts:30-66]()

---

## Supported Output Formats

OpenCLI supports six output formats, configurable via `-f` or `--format`:

| Format | Aliases | Use Case | Implementation Function |
|--------|---------|----------|-------------------------|
| `table` | (default) | Interactive terminal viewing | `renderTable()` [src/output.ts:43]() |
| `json` | - | Piping to `jq`, AI agent contracts | `emitResult()` [src/output.ts:33]() |
| `md` | `markdown` | Documentation generation and README exports | `renderMarkdown()` [src/output.ts:101]() |
| `csv` | - | Spreadsheet ingestion (Excel/Numbers) | `renderCsv()` [src/output.ts:125]() |
| `yaml` | `yml` | Configuration files and human-readable logging | `renderYaml()` [src/output.ts:139]() |
| `plain` | - | Single-value chat responses or raw text | `renderPlain()` [src/output.ts:74]() |

### Format-Specific Details
- **Table**: Built on `cli-table3` with word wrapping enabled (`wordWrap: true`) [src/output.ts:43-54](). Appends a metadata footer showing item count, elapsed time, and command source [src/output.ts:66-71]().
- **Plain**: Optimized for single-row single-field shortcuts (such as chat responses with keys like `response`, `content`, `markdown`, `text`, or `value`) [src/output.ts:78-89]().
- **Markdown**: Formats row data into standard Markdown tables while escaping internal pipes (`\|`) and normalizing embedded line breaks to `<br>` [src/output.ts:101-123]().
- **CSV**: Automatically escapes fields containing commas, quotes, or newlines by wrapping them in double quotes and escaping internal quotes (`""`) [src/output.ts:125-137]().

**Sources:** [src/output.ts:43-141]()

---

## Command-Line Options and Browser Parameters

Commands registered through `registerCommandToProgram()` accept standard global flags as well as browser-specific lease controls [src/commanderAdapter.ts:55-64]():

### Global Flags
- **`-f, --format <fmt>`**: Specifies the output format (`table`, `plain`, `json`, `yaml`, `md`, `csv`) [src/commanderAdapter.ts:56]().
- **`-v, --verbose`**: Enables debug logging and sets `process.env.OPENCLI_VERBOSE = '1'` [src/commanderAdapter.ts:58,110]().
- **--trace <mode>`**: Controls network and action trace capture (`off`, `on`, `retain-on-failure`) [src/commanderAdapter.ts:57]().

### Browser Options
Available when `cmd.browser` is enabled:
- **`--window <mode>`**: Controls browser window visibility (`foreground` or `background`) [src/commanderAdapter.ts:61]().
- **`--site-session <mode>`**: Specifies the site session lifecycle (`ephemeral` or `persistent`) [src/commanderAdapter.ts:62]().
- **`--keep-tab <bool>`**: Retains the browser tab lease after command termination [src/commanderAdapter.ts:63]().
- **`--profile <name>`**: Selects a specific Chrome user data profile context [src/commanderAdapter.ts:114]().

**Sources:** [src/commanderAdapter.ts:55-119]()

---

## Summary of `RenderOptions`

The `RenderOptions` interface defines parameters passed to `render()` by adapters and internal command executors [src/output.ts:10-19]():

```typescript
export interface RenderOptions {
  fmt?: string;
  fmtExplicit?: boolean;
  columns?: string[];
  title?: string;
  elapsed?: number;
  source?: string;
  footerExtra?: string;
}
```

**Sources:** [src/output.ts:10-19]()

---

# Page: Management Commands

# Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/maimai/search-talents.js](clis/maimai/search-talents.js)
- [clis/pixiv/download.js](clis/pixiv/download.js)
- [clis/pixiv/download.test.js](clis/pixiv/download.test.js)
- [docs/adapters/browser/binance.md](docs/adapters/browser/binance.md)
- [docs/adapters/browser/maimai.md](docs/adapters/browser/maimai.md)
- [docs/guide/browser-bridge.md](docs/guide/browser-bridge.md)
- [docs/guide/troubleshooting.md](docs/guide/troubleshooting.md)
- [docs/zh/guide/browser-bridge.md](docs/zh/guide/browser-bridge.md)
- [src/browser.test.ts](src/browser.test.ts)
- [src/browser/bridge.ts](src/browser/bridge.ts)
- [src/browser/daemon-client.test.ts](src/browser/daemon-client.test.ts)
- [src/browser/discover.ts](src/browser/discover.ts)
- [src/browser/index.ts](src/browser/index.ts)
- [src/commanderAdapter.test.ts](src/commanderAdapter.test.ts)
- [src/commanderAdapter.ts](src/commanderAdapter.ts)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/commands/daemon.test.ts](src/commands/daemon.test.ts)
- [src/commands/daemon.ts](src/commands/daemon.ts)
- [src/completion-fast.test.ts](src/completion-fast.test.ts)
- [src/completion-fast.ts](src/completion-fast.ts)
- [src/completion.test.ts](src/completion.test.ts)
- [src/completion.ts](src/completion.ts)
- [src/daemon-utils.ts](src/daemon-utils.ts)
- [src/daemon.test.ts](src/daemon.test.ts)
- [src/daemon.ts](src/daemon.ts)
- [src/doctor.test.ts](src/doctor.test.ts)
- [src/doctor.ts](src/doctor.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/output.test.ts](src/output.test.ts)
- [src/output.ts](src/output.ts)
- [src/update-check.test.ts](src/update-check.test.ts)
- [src/update-check.ts](src/update-check.ts)
- [tests/e2e/management.test.ts](tests/e2e/management.test.ts)

</details>



**Purpose and Scope**: This document covers the meta-commands for managing and inspecting OpenCLI adapters, browser daemon lifecycles, Chrome profiles, authentication states, adapter maintenance, update checks, and shell completion. These commands operate on the global adapter registry, the local execution environment, and the background micro-daemon.

---

## Overview

OpenCLI provides several meta-commands for administrative and diagnostic tasks:

| Command | Purpose | Implementation | Use Case |
|---------|---------|----------------|----------|
| `opencli list` | Paginated capability discovery | [src/cli.ts:113]() | Discovering available site commands |
| `opencli doctor` | Diagnose browser/daemon connectivity | [src/doctor.ts:109]() | Troubleshooting environment setup |
| `opencli daemon` | Manage background browser bridge | [src/commands/daemon.ts:1]() | Manual daemon lifecycle control |
| `opencli profile` | Manage Chrome profiles | [src/browser/profile.ts:1]() | Multi-profile context switching |
| `opencli auth` | Inspect or refresh site auth | [src/commands/auth.ts:1]() | Verifying session credentials |
| `opencli adapter` | Check, test, eject, or reset adapters | [src/registry.ts:1]() | Adapter development and shadowing |
| `opencli skills` | Manage AI agent skill packages | [src/completion.ts:1]() | Agent integration |
| `opencli completion` | Generate shell completion scripts | [src/completion.ts:1]() | Tab completion setup |

**Sources:** [src/cli.ts:113-140](), [src/doctor.ts:109-123](), [src/commands/daemon.ts:1-10](), [src/browser/profile.ts:1-35](), [src/commands/auth.ts:1-20]()

---

## Management Command Dispatch

Management commands are registered as built-in subcommands in the main CLI entry point and delegated through the Commander adapter.

```mermaid
graph TB
    User["User: opencli <command>"]
    Parse["Commander Registry<br/>[src/commanderAdapter.ts]"]
    
    subgraph "Management Handlers"
        ListHandler["list action<br/>[src/cli.ts:113]"]
        DoctorHandler["runBrowserDoctor()<br/>[src/doctor.ts:102]"]
        DaemonHandler["daemon status/stop/restart<br/>[src/commands/daemon.ts:1]"]
        ProfileHandler["resolveProfileSelection()<br/>[src/browser/profile.ts:14]"]
        AuthHandler["auth command<br/>[src/commands/auth.ts:1]"]
    end
    
    subgraph "Code Entity Space"
        Bridge["BrowserBridge.connect()<br/>[src/browser/bridge.ts:26]"]
        DClient["getDaemonHealth()<br/>[src/browser/daemon-transport.ts:10]"]
        Daemon["daemon.ts<br/>(Background Process)"]
        Registry["getRegistry()<br/>[src/registry.ts:159]"]
    end
    
    User --> Parse
    Parse --> ListHandler
    Parse --> DoctorHandler
    Parse --> DaemonHandler
    Parse --> ProfileHandler
    Parse --> AuthHandler
    
    DoctorHandler --> Bridge
    DoctorHandler --> DClient
    DaemonHandler --> DClient
    ListHandler --> Registry
    
    Bridge --> Daemon
    DClient -- "HTTP /status" --> Daemon
```

**Diagram: Management Command Dispatch and Data Flow**

The execution flow demonstrates how management commands bridge user intent to core subsystems like `BrowserBridge` and `getDaemonHealth`.

**Sources:** [src/commanderAdapter.ts:34-81](), [src/doctor.ts:102-120](), [src/browser/bridge.ts:26-51](), [src/commands/daemon.ts:1-40](), [src/registry.ts:159-170]()

---

## Capability Discovery (`opencli list`)

### Purpose
Allows users and AI agents to discover registered commands across built-in adapters and user plugins with pagination support.

### Implementation Details
1. **Registry Loading**: `getRegistry()` aggregates all commands from built-in modules (`clis/`), user overrides (`~/.opencli/clis/`), and plugins [src/registry.ts:159-180]().
2. **Fast Path**: Utilizes `cli-manifest.json` for instant capability indexing without parsing every script file on disk [src/discovery.ts:95-108]().
3. **Filtering & Pagination**: Commands can be filtered by site or access mode (`read`/`write`) and paginated for large registries.

**Sources:** [src/cli.ts:113-145](), [src/registry.ts:159-190](), [src/discovery.ts:95-108]()

---

## Environment and Connectivity Diagnosis (`opencli doctor`)

### Purpose
Diagnoses the health of the OpenCLI environment, verifying the end-to-end communication channel between the CLI, the local daemon, and the Chrome extension.

### Implementation: `runBrowserDoctor`
The diagnostic suite is implemented in `src/doctor.ts`:
1. **Live Connectivity**: `checkConnectivity()` probes the Browser Bridge by executing a lightweight command against session `__doctor__` [src/doctor.ts:82-100]().
2. **Daemon Auto-Start**: Automatically triggers daemon initialization if not running [src/browser/bridge.ts:62-68]().
3. **Health Aggregation**: Calls `getDaemonHealth()` to inspect daemon state, extension version, and connected Chrome profiles [src/doctor.ts:110-117]().
4. **Shadowed Adapters**: Identifies if user-installed adapters override built-in counterparts via `findShadowedUserAdapters()` [src/doctor.ts:119-123]().
5. **Version Compatibility**: Validates daemon and extension version constraints against the CLI runtime version [src/doctor.ts:130-135]().

**Sources:** [src/doctor.ts:82-175](), [src/browser/bridge.ts:62-68](), [src/browser/daemon-transport.ts:10-50]()

---

## Daemon Lifecycle Management (`opencli daemon`)

### Purpose
Provides manual lifecycle control over the background HTTP/WebSocket daemon running on `localhost:19825` [src/daemon.ts:1-25]().

### Subcommands
- **`status`**: Queries `GET /status` to report process PID, uptime, memory usage, connected extension version, and active Chrome profiles [src/commands/daemon.ts:15-41]().
- **`stop`**: Sends a shutdown request to `POST /shutdown` via `requestDaemonShutdown()` [src/commands/daemon.ts:41]().
- **`restart`**: Gracefully terminates the running daemon instance and spawns a fresh process [src/commands/daemon.ts:41]().

**Sources:** [src/commands/daemon.ts:1-41](), [src/daemon.ts:1-25](), [src/browser/daemon-client.ts:10-45]()

---

## Chrome Profile Management (`opencli profile`)

### Purpose
Manages multi-profile Chrome contexts (`contextId`) so users can isolate sessions between work, personal, and testing profiles.

```mermaid
graph TB
    CLIArgs["CLI Flag: --profile <name>"] --> Resolve["resolveProfileSelection()<br/>[src/browser/profile.ts:14]"]
    Config["Load Profile Config<br/>[src/browser/profile.ts:22]"] --> Resolve
    Resolve --> RouteParams["profileRouteParams()<br/>[src/browser/profile.ts:30]"]
    RouteParams --> DaemonHealth["getDaemonHealth(routing)<br/>[src/browser/daemon-transport.ts:15]"]
    DaemonHealth --> ActiveConnection["ExtensionProfileConnection<br/>[src/daemon.ts:56]"]

    subgraph "Profile Resolution Code Space"
        Resolve
        RouteParams
        DaemonHealth
    end
    
    subgraph "Daemon State"
        ActiveConnection
    end
```

**Diagram: Profile Resolution and Routing Flow**

### Subcommands and Operations
- **`list`**: Enumerates connected Chrome profile contexts and their extension statuses [src/doctor.ts:139-154]().
- **`use <name>`**: Sets the default active profile configuration in `~/.opencli/config.json`.
- **`rename`**: Updates profile alias mappings via `aliasForContextId()` [src/doctor.ts:14]().

**Sources:** [src/browser/profile.ts:1-45](), [src/doctor.ts:14-20](), [src/daemon.ts:56-70]()

---

## Authentication Status and Refresh (`opencli auth`)

### Purpose
Inspects or refreshes authentication state for target websites without executing full adapter runs.

### Implementation
- **`opencli auth status`**: Verifies whether required cookies or headers are present in the active Chrome session for a given adapter domain.
- **`opencli auth refresh`**: Triggers site-specific re-authentication workflows or prompts the user to log in via the browser automation window.

**Sources:** [src/commands/auth.ts:1-40](), [src/errors.ts:104-115]()

---

## Adapter Maintenance (`opencli adapter`)

### Purpose
Provides maintenance operations for adapter development, testing, and debugging.

### Subcommands
- **`opencli adapter check`**: Validates adapter syntax, schema compliance, and argument declarations [src/validate.ts:36-50]().
- **`opencli adapter test`**: Runs unit or integration tests associated with adapter fixtures under `clis/*/__fixtures__/`.
- **`opencli adapter eject`**: Copies a built-in adapter to the user directory (`~/.opencli/clis/`) for local customization.
- **`opencli adapter reset`**: Removes user-ejected overrides to restore the built-in adapter version.

**Sources:** [src/validate.ts:36-60](), [src/adapter-shadow.ts:1-30]()

---

## AI Skills and Update Checks

### Purpose
Maintains integration with AI agent frameworks via `opencli skills` and performs background version checks against latest CLI and extension releases.

### Implementation
- **`opencli skills`**: Outputs instructions and configuration metadata for exposing OpenCLI capabilities to LLM agent runtimes (e.g., via `npx skills add`) [docs/guide/browser-bridge.md:1-25]().
- **Update Checks**: `src/update-check.ts` caches release metadata to warn users when the CLI or the Browser Bridge extension is outdated.

**Sources:** [src/update-check.ts:1-50](), [docs/guide/browser-bridge.md:1-30]()

---

## Shell Completion (`opencli completion`)

### Purpose
Generates dynamic shell completion scripts for Bash, Zsh, and Fish, enabling tab-completion for site names, commands, and arguments.

### Implementation
- **`src/completion.ts`**: Inspects the active registry via `getRegistry()` and generates completion specifications [src/completion.ts:1-60]().
- **`src/completion-fast.ts`**: Provides low-latency completion resolution for large registries by caching command structures [src/completion-fast.ts:1-40]().

**Sources:** [src/completion.ts:1-75](), [src/completion-fast.ts:1-50](), [src/registry.ts:159-180]()

---

# Page: AI Agents and Skills

# AI Agents and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/design/browser-agent-runtime.md](docs/design/browser-agent-runtime.md)
- [docs/design/mercury-fix-mvp.md](docs/design/mercury-fix-mvp.md)
- [extension/manifest.json](extension/manifest.json)
- [extension/package-lock.json](extension/package-lock.json)
- [extension/package.json](extension/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [skills/opencli-adapter-author/SKILL.md](skills/opencli-adapter-author/SKILL.md)
- [skills/opencli-adapter-author/references/adapter-template.md](skills/opencli-adapter-author/references/adapter-template.md)
- [skills/opencli-adapter-author/references/api-discovery.md](skills/opencli-adapter-author/references/api-discovery.md)
- [skills/opencli-adapter-author/references/coverage-matrix.md](skills/opencli-adapter-author/references/coverage-matrix.md)
- [skills/opencli-adapter-author/references/deep-recon.md](skills/opencli-adapter-author/references/deep-recon.md)
- [skills/opencli-adapter-author/references/site-memory.md](skills/opencli-adapter-author/references/site-memory.md)
- [skills/opencli-adapter-author/references/site-memory/gmail.md](skills/opencli-adapter-author/references/site-memory/gmail.md)
- [skills/opencli-adapter-author/references/site-recon.md](skills/opencli-adapter-author/references/site-recon.md)
- [skills/opencli-adapter-author/references/strategy-selection.md](skills/opencli-adapter-author/references/strategy-selection.md)
- [skills/opencli-adapter-author/references/success-rate-pitfalls.md](skills/opencli-adapter-author/references/success-rate-pitfalls.md)
- [skills/opencli-adapter-author/references/typed-errors.md](skills/opencli-adapter-author/references/typed-errors.md)
- [skills/opencli-autofix/SKILL.md](skills/opencli-autofix/SKILL.md)
- [skills/opencli-browser/SKILL.md](skills/opencli-browser/SKILL.md)
- [src/browser/base-page.test.ts](src/browser/base-page.test.ts)
- [src/browser/base-page.ts](src/browser/base-page.ts)
- [src/browser/network-cache.ts](src/browser/network-cache.ts)
- [src/browser/network-request.test.ts](src/browser/network-request.test.ts)
- [src/browser/network-request.ts](src/browser/network-request.ts)
- [src/cli.test.ts](src/cli.test.ts)
- [src/cli.ts](src/cli.ts)
- [src/help.test.ts](src/help.test.ts)
- [src/help.ts](src/help.ts)

</details>



## Purpose and Scope

This page outlines how OpenCLI serves AI agents through installable skills, a standardized JSON command contract, and a generic browser primitive surface. This architecture replaces the former exploration and synthesis pipeline with a direct, evidence-driven interaction model. 

For detailed reference material, see the following child pages:
- [Browser Primitive Command Reference](#4.1) — Detailed usage of `opencli browser` primitives, routing, and flags.
- [Agent Skills Catalog](#4.2) — Bundled skills in `skills/` for browser operation, adapter authoring, and self-repair.
- [Site Recon and Memory](#4.3) — Modern site recon flows using static analysis, network capture, and persistent site knowledge.

---

## Agent Command Contract and Integration

OpenCLI is designed from the ground up to be consumed by autonomous AI agents and automated pipelines. Every command adheres to a strict JSON contract: successful executions return `{ "ok": true, "data": ... }`, while failures return `{ "ok": false, "error": { "code", "message", "hint", ... } }` accompanied by a non-zero exit code [CHANGELOG.md:10-10]().

To interact with OpenCLI, agents rely on bundled skill definitions exposed via `opencli skills list` and `opencli skills read` [src/cli.ts:62-97](), packaged directly inside the npm distribution [package.json:35-35]().

### Natural Language Space to Code Entity Space: Agent Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentGoal["Agent Task Request"]
        SkillGuide["Skill Instructions (SKILL.md)"]
        CLICommand["CLI Command Invocation"]
    end

    subgraph "Code Entity Space"
        MainScript["src/main.ts"]
        CreateProgram["createProgram() [src/cli.ts:48]"]
        BrowserCmds["registerBrowserCommands() [src/commands/browser.ts]"]
        JsonOutput["emitResult() / emitFailure() [src/command-output.ts]"]
    end

    AgentGoal --> SkillGuide
    SkillGuide --> CLICommand
    CLICommand --> MainScript
    MainScript --> CreateProgram
    CreateProgram --> BrowserCmds
    BrowserCmds --> JsonOutput
```

*Sources:* [src/cli.ts:48-97](), [src/command-output.ts](), [skills/opencli-browser/SKILL.md:1-31]()

---

## The Generic `opencli browser` Primitive Surface

Instead of requiring pre-written site adapters for every target, OpenCLI provides a comprehensive generic browser automation surface under `opencli browser`. This surface allows agents to drive Chrome instances directly via the Browser Bridge extension and local daemon.

Key capabilities include:
- **Navigation & Inspection**: `opencli browser open`, `state --diagnostics`, `get`, `find`, and `extract`.
- **Interaction**: `opencli browser click`, `type`, `fill`, `select`, `keys`, `scroll`, and `wait`.
- **Advanced Control**: Tab lease routing (`--session`, `--tab`), frame traversal (`--frame`), network inspection (`network --static`), and direct native Chrome API calls (`chrome describe/call`).

For details, see [Browser Primitive Command Reference](#4.1).

---

## Agent Skills Catalog

OpenCLI bundles version-bound agent skills in the `skills/` directory [CHANGELOG.md:38-38](). These directories provide instructions and references for specific agent workflows:
- **`opencli-browser`**: Ad-hoc Chrome driving using an observe-act-observe loop [skills/opencli-browser/SKILL.md:1-51]().
- **`opencli-adapter-author`**: Structured workflow covering recon, discovery, authentication, decoding, and verification [skills/opencli-adapter-author/SKILL.md:1-40]().
- **`opencli-autofix`**: Self-repair protocols for repairing broken adapters or selectors [CHANGELOG.md:5-5]().
- **`opencli-usage` & `smart-search`**: General usage guidelines and capability lookups.

For details, see [Agent Skills Catalog](#4.2).

---

## Site Recon and Persistent Memory

The legacy exploration, cascade, synthesis, and code-generation pipeline has been replaced by a streamlined recon model. Agents use `opencli browser network --static` [CHANGELOG.md:20-20]() and `opencli browser state --diagnostics` to inspect page layout and compile endpoint evidence. Persistent site knowledge is stored locally under `~/.opencli/sites/<site>/`.

### Natural Language Space to Code Entity Space: Recon & Memory Subsystem

```mermaid
graph TD
    subgraph "Natural Language Space"
        ReconGoal["Analyze Target Site"]
        StaticAnalysis["Static AST Endpoint Discovery"]
        PersistentKnowledge["Saved Site Notes & Fixtures"]
    end

    subgraph "Code Entity Space"
        NetworkStatic["opencli browser network --static [src/commands/browser.ts]"]
        NetworkCache["networkCache / networkRequestsJs [src/browser/network-cache.ts]"]
        BasePageEval["BasePage.evaluate() [src/browser/base-page.ts]"]
        SiteDir["~/.opencli/sites/<site>/"]
    end

    ReconGoal --> NetworkStatic
    NetworkStatic --> NetworkCache
    NetworkCache --> BasePageEval
    BasePageEval --> SiteDir
    PersistentKnowledge --> SiteDir
```

*Sources:* [src/browser/base-page.ts:167-185](), [src/browser/network-cache.ts](), [skills/opencli-adapter-author/SKILL.md:20-30]()

For details, see [Site Recon and Memory](#4.3).

---

# Page: Browser Primitive Command Reference

# Browser Primitive Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/advanced/rate-limiter-plugin.md](docs/advanced/rate-limiter-plugin.md)
- [docs/design/browser-agent-runtime.md](docs/design/browser-agent-runtime.md)
- [docs/design/mercury-fix-mvp.md](docs/design/mercury-fix-mvp.md)
- [extension/manifest.json](extension/manifest.json)
- [extension/package-lock.json](extension/package-lock.json)
- [extension/package.json](extension/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [skills/opencli-browser/SKILL.md](skills/opencli-browser/SKILL.md)
- [src/browser/base-page.test.ts](src/browser/base-page.test.ts)
- [src/browser/base-page.ts](src/browser/base-page.ts)
- [src/browser/compound.test.ts](src/browser/compound.test.ts)
- [src/browser/compound.ts](src/browser/compound.ts)
- [src/browser/dom-helpers.test.ts](src/browser/dom-helpers.test.ts)
- [src/browser/dom-helpers.ts](src/browser/dom-helpers.ts)
- [src/browser/dom-snapshot.test.ts](src/browser/dom-snapshot.test.ts)
- [src/browser/dom-snapshot.ts](src/browser/dom-snapshot.ts)
- [src/browser/html-tree.test.ts](src/browser/html-tree.test.ts)
- [src/browser/html-tree.ts](src/browser/html-tree.ts)
- [src/cli.test.ts](src/cli.test.ts)
- [src/cli.ts](src/cli.ts)
- [src/command-output.test.ts](src/command-output.test.ts)
- [src/command-output.ts](src/command-output.ts)
- [src/commands/browser.ts](src/commands/browser.ts)
- [src/help.test.ts](src/help.test.ts)
- [src/help.ts](src/help.ts)
- [src/hooks.ts](src/hooks.ts)
- [src/pipeline/steps/intercept.ts](src/pipeline/steps/intercept.ts)
- [src/pipeline/steps/tap.ts](src/pipeline/steps/tap.ts)

</details>



The `opencli browser` command set provides a low-level, direct control surface for driving Google Chrome via the OpenCLI Browser Bridge daemon and extension. This reference documents the complete suite of browser primitive commands, covering session routing (`--session`), tab targeting (`--tab`), profile selection (`--profile`), and follow modes that stream JSON Lines. These primitives enable AI agents and developers to perform observe-act-observe automation loops without relying on pre-built site adapters.

Sources: [skills/opencli-browser/SKILL.md:1-86](), [CHANGELOG.md:1-31]()

---

## Session, Tab, and Profile Routing Architecture

Every browser command interacts with a specific Chrome execution context managed by the local OpenCLI daemon. The routing layer translates CLI flags into session leases, tab attachments, and profile contexts.

- **`--session <name>`**: Isolates page work into named leases. Reusing a session name across commands maintains navigation state, cookies, and local storage within that session. Page commands require an explicit session name [skills/opencli-browser/SKILL.md:15-16]().
- **`--tab <id>`**: Targets a specific tab within the session, distinct from native Chrome numeric IDs. Returned by tab management commands [skills/opencli-browser/SKILL.md:49-50]().
- **`--profile <name>`**: Selects a distinct Chrome profile or context alias when establishing the browser connection [src/cli.ts:55]().
- **Window and Site Session Controls**: Options such as `--window foreground|background`, `--site-session ephemeral|persistent`, and `--keep-tab` dictate whether automation windows are visible, how long site tokens persist, and whether leased tabs are closed upon completion [skills/opencli-browser/SKILL.md:55-56](), [src/help.ts:58-77]().

```mermaid
graph TD
  CLI["CLICommandArgs"] -->|"--session name --profile profile"| Daemon["OpenCLI_Daemon"]
  Daemon -->|Lookup_Lease| Lease["SessionLease"]
  Lease -->|CDP_Attach| Tab["BrowserTab"]
  Tab -->|Execute| BasePage["BasePageImplementation"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Session and Tab Routing to Daemon Leases*

Sources: [skills/opencli-browser/SKILL.md:13-56](), [src/cli.ts:48-59](), [src/help.ts:58-77]()

---

## Core Navigation and State Commands

Navigation primitives control page loading, state inspection, and session teardown.

- **`open <url>`**: Navigates the active session tab to the specified URL. Supports wait conditions and settlement options.
- **`state`**: Inspects the current page state, returning URL, interactive element references (`BrowserRef`), and accessibility tree nodes. 
  - `--diagnostics`: Reports page title, available initial-state globals, and error states [skills/opencli-browser/SKILL.md:37-38]().
  - `--source ax`: Selects the Accessibility (AX) tree snapshot rather than the default DOM structure [skills/opencli-browser/SKILL.md:37-38]().
- **`back`**: Navigates backward in the session tab's history.
- **`close`**: Terminates the session, releases tab leases, and closes owned windows or tabs [skills/opencli-browser/SKILL.md:55-56]().

Sources: [skills/opencli-browser/SKILL.md:20-24](), [skills/opencli-browser/SKILL.md:37-38](), [src/browser/base-page.ts:167-185]()

---

## Interaction and Input Commands

Interaction primitives simulate user input by resolving target elements via semantic attributes or references and dispatching trusted input events.

- **`click`**: Clicks a target resolved via ref, CSS selector, or semantic flags (`--role`, `--name`, `--label`, `--text`, `--testid`). Supports `--nth` for multiple matches [skills/opencli-browser/SKILL.md:39-42]().
- **`type`**: Types text into an active or resolved input field using character-by-character dispatch or native key events.
- **`fill`**: Replaces the value of an input field, textarea, or contenteditable element and verifies the resulting state [skills/opencli-browser/SKILL.md:43-44](), [src/browser/base-page.ts:80-87]().
- **`select`**: Selects option elements within dropdown controls.
- **`keys`**: Dispatches key combinations and chords (e.g., `ctrl+a`, `Enter`) to the page or focused element.
- **`scroll`**: Scrolls the viewport or a targeted scrollable container by pixel offsets or into view.

Sources: [skills/opencli-browser/SKILL.md:39-46](), [src/browser/base-page.ts:80-112]()

---

## Extraction and Observation Commands

Extraction primitives harvest data, structure DOM snapshots, and monitor asynchronous events.

- **`get <text|value|attributes|html>`**: Retrieves specific text content, input values, attributes, or raw HTML markup from matched elements [skills/opencli-browser/SKILL.md:45]().
- **`find`**: Locates elements matching a selector or semantic criteria without performing actions [skills/opencli-browser/SKILL.md:39]().
- **`extract`**: Executes structured data extraction routines against the active DOM view.
- **`frames`**: Lists available nested frame targets and iframe contexts within the page [skills/opencli-browser/SKILL.md:49]().
- **`screenshot`**: Captures a visual snapshot of the viewport or targeted element, supporting visual reference overlays (`--annotate`) [src/browser/base-page.ts:139-157]().
- **`eval`**: Executes arbitrary JavaScript snippets within the page context. Supports `--frame` to evaluate code inside specific iframe contexts [skills/opencli-browser/SKILL.md:45-49]().
- **`wait <xhr|selector|text|download>`**: Pauses execution until a specific DOM condition, network request, or download event is satisfied [skills/opencli-browser/SKILL.md:47-48]().

Sources: [skills/opencli-browser/SKILL.md:37-52](), [src/browser/base-page.ts:139-157]()

---

## Network Analysis and Streaming Commands

Network commands capture HTTP exchanges, intercept XHR/fetch traffic, and expose static AST analysis.

- **`network`**: Returns captured request keys, method names, response headers, and payloads [skills/opencli-browser/SKILL.md:66-73]().
  - `--detail <RequestKey>`: Inspects cached headers and bodies for a specific request [skills/opencli-browser/SKILL.md:66-67]().
  - `--static`: Integrates Acorn AST candidates derived from loaded client-side scripts, listing potential endpoint URLs, HTTP methods, and parameter signatures alongside live request evidence [skills/opencli-browser/SKILL.md:68-71]().
  - `--follow`: Streams network activity as newline-delimited JSON (JSON Lines), emitting one envelope per event [skills/opencli-browser/SKILL.md:28-29]().
- **Console Streaming**: Commands like `console --follow` stream browser console logs in real time as JSON Lines.

Sources: [skills/opencli-browser/SKILL.md:28-29](), [skills/opencli-browser/SKILL.md:58-73]()

---

## Tab and Chrome Native Management Commands

Native Chrome management commands interact directly with the browser application layer without attaching a page automation session [skills/opencli-browser/SKILL.md:74-76]().

- **`tab list|new|select|close`**: Manages browser tabs within the active session [skills/opencli-browser/SKILL.md:49-50]().
- **`chrome describe`**: Lists supported Chrome extension API methods, method signatures, live permissions, and official documentation references [skills/opencli-browser/SKILL.md:79-80]().
- **`chrome call <method> <json-args>`**: Executes native Chrome extension/CDP methods directly (e.g., `tabs.query`, `tabs.group`, `tabGroups.update`) [skills/opencli-browser/SKILL.md:81-84](). Mutations affecting active OpenCLI session resources return managed resource conflicts to protect internal stability [CHANGELOG.md:18]().

Sources: [CHANGELOG.md:17-18](), [skills/opencli-browser/SKILL.md:49-50](), [skills/opencli-browser/SKILL.md:74-86]()

---

## Execution Data Flow and Implementation Mapping

The following diagram bridges the natural language space of agent-driven browser primitives to the concrete code entities within the OpenCLI codebase.

```mermaid
graph TD
  AgentCmd["AgentPrimitiveCommand"] -->|ParserRouting| RegisterCmd["registerBrowserCommands"]
  RegisterCmd -->|Invoke| BasePageClass["BasePage"]
  BasePageClass -->|Call_TargetResolver| TargetResolver["resolveTargetJs"]
  BasePageClass -->|Dispatch_CDP| CDPClient["DaemonClientAndCDP"]
  TargetResolver -->|Match_Element| DOMNode["DOMElement"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Natural Language Space to Code Entity Space for Browser Primitives*

Sources: [src/commands/browser.ts:1-120](), [src/browser/base-page.ts:120-142](), [src/browser/target-resolver.ts:1-50]()

---

# Page: Agent Skills Catalog

# Agent Skills Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/design/browser-agent-runtime.md](docs/design/browser-agent-runtime.md)
- [docs/design/mercury-fix-mvp.md](docs/design/mercury-fix-mvp.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [docs/zh/guide/installation.md](docs/zh/guide/installation.md)
- [extension/manifest.json](extension/manifest.json)
- [extension/package-lock.json](extension/package-lock.json)
- [extension/package.json](extension/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [skills/opencli-adapter-author/SKILL.md](skills/opencli-adapter-author/SKILL.md)
- [skills/opencli-adapter-author/references/adapter-template.md](skills/opencli-adapter-author/references/adapter-template.md)
- [skills/opencli-adapter-author/references/api-discovery.md](skills/opencli-adapter-author/references/api-discovery.md)
- [skills/opencli-adapter-author/references/coverage-matrix.md](skills/opencli-adapter-author/references/coverage-matrix.md)
- [skills/opencli-adapter-author/references/deep-recon.md](skills/opencli-adapter-author/references/deep-recon.md)
- [skills/opencli-adapter-author/references/site-memory.md](skills/opencli-adapter-author/references/site-memory.md)
- [skills/opencli-adapter-author/references/site-memory/gmail.md](skills/opencli-adapter-author/references/site-memory/gmail.md)
- [skills/opencli-adapter-author/references/site-recon.md](skills/opencli-adapter-author/references/site-recon.md)
- [skills/opencli-adapter-author/references/strategy-selection.md](skills/opencli-adapter-author/references/strategy-selection.md)
- [skills/opencli-adapter-author/references/success-rate-pitfalls.md](skills/opencli-adapter-author/references/success-rate-pitfalls.md)
- [skills/opencli-adapter-author/references/typed-errors.md](skills/opencli-adapter-author/references/typed-errors.md)
- [skills/opencli-autofix/SKILL.md](skills/opencli-autofix/SKILL.md)
- [skills/opencli-browser/SKILL.md](skills/opencli-browser/SKILL.md)
- [skills/smart-search/SKILL.md](skills/smart-search/SKILL.md)
- [skills/smart-search/references/sources-ai.md](skills/smart-search/references/sources-ai.md)
- [skills/smart-search/references/sources-info.md](skills/smart-search/references/sources-info.md)
- [skills/smart-search/references/sources-media.md](skills/smart-search/references/sources-media.md)
- [skills/smart-search/references/sources-other.md](skills/smart-search/references/sources-other.md)
- [skills/smart-search/references/sources-shopping.md](skills/smart-search/references/sources-shopping.md)
- [skills/smart-search/references/sources-social.md](skills/smart-search/references/sources-social.md)
- [skills/smart-search/references/sources-tech.md](skills/smart-search/references/sources-tech.md)
- [skills/smart-search/references/sources-travel.md](skills/smart-search/references/sources-travel.md)
- [src/browser/base-page.test.ts](src/browser/base-page.test.ts)
- [src/browser/base-page.ts](src/browser/base-page.ts)
- [src/browser/network-cache.ts](src/browser/network-cache.ts)
- [src/browser/network-request.test.ts](src/browser/network-request.test.ts)
- [src/browser/network-request.ts](src/browser/network-request.ts)
- [src/cli.test.ts](src/cli.test.ts)
- [src/cli.ts](src/cli.ts)
- [src/help.test.ts](src/help.test.ts)
- [src/help.ts](src/help.ts)

</details>



## Purpose and Scope
This page details the bundled agent skills located under the `skills/` directory of OpenCLI. These skills are version-bound, published directly in the npm package via `package.json` [package.json:35](), and exposed to end users and AI agents through meta-commands like `opencli skills list` and `opencli skills read` [src/cli.ts:67-96](). The catalog covers `opencli-browser`, `opencli-adapter-author`, `opencli-autofix`, `opencli-usage`, and `smart-search` with its associated reference libraries.

---

## 1. Overview of Bundled Agent Skills and CLI Access

OpenCLI bundles domain-specific documentation and operating guidelines as markdown-based "skills" within the package distribution. These skills provide structured guidance for AI agents executing tasks against browser sessions, authoring JavaScript site adapters, repairing broken integrations, or querying specialized domain sources.

The CLI interface exposes two primary commands under the `skills` namespace:
- `opencli skills list`: Enumerates all bundled `opencli-*` skills in tabular, JSON, or YAML formats [src/cli.ts:67-79]().
- `opencli skills read`: Retrieves the contents of a skill's `SKILL.md` or a specified reference file under its `references/` subdirectory [src/cli.ts:81-97]().

```mermaid
graph TD
    A["NaturalLanguageQuery: opencli skills read opencli-browser"] --> B["createProgram() in src/cli.ts"]
    B --> C["skillsCmd.command('read') in src/cli.ts"]
    C --> D["readOpenCliSkill() in src/skills.ts"]
    D --> E["skills/opencli-browser/SKILL.md"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Natural Language to Code Entity Mapping for Skill Execution.*

Sources: `package.json:35`, `src/cli.ts:62-97`, `skills/opencli-browser/SKILL.md`.

---

## 2. The `opencli-browser` Skill

The `opencli-browser` skill guides agents through ad-hoc Chrome automation via the core observe-act-observe execution loop. 

### Execution Model and Contract
- **Session Isolation**: All page-level interactions require an explicit `--session <name>` flag to isolate execution contexts [skills/opencli-browser/SKILL.md:15-16]().
- **JSON Command Contract**: Successful operations return `{ "ok": true, "data": ... }`. Errors return `{ "ok": false, "error": { "code", "message", "hint" } }` accompanied by a non-zero exit code [skills/opencli-browser/SKILL.md:26-28]().
- **Streaming Follow Modes**: Commands like `network --follow` and `console --follow` emit newline-delimited JSON envelopes [skills/opencli-browser/SKILL.md:28-29]().

### Element Targeting and Interaction Primitives
- **Observation**: `state` returns URL, AX-tree paths, and interactive element refs (`BrowserRef`). `--diagnostics` surfaces page titles and initial globals [skills/opencli-browser/SKILL.md:37-38]().
- **Resolution**: Elements are located via `find` or semantic flags (`--role`, `--name`, `--label`, `--text`, `--testid`) [skills/opencli-browser/SKILL.md:38-40]().
- **Actions**: `fill` replaces field contents and verifies the resulting value; `type` inputs text sequence; standard actions include `click`, `select`, `check`, `upload`, `drag`, `keys`, and `dialog` [skills/opencli-browser/SKILL.md:43-45]().
- **Network Analysis**: `network --static` integrates Acorn AST script parsing to extract potential API endpoints and query parameter signatures from loaded JavaScript sources without executing them [skills/opencli-browser/SKILL.md:68-71]().

Sources: `skills/opencli-browser/SKILL.md`.

---

## 3. The `opencli-adapter-author` Skill and Reference Library

The `opencli-adapter-author` skill outlines the authoring, testing, and validation workflow for JavaScript-based site adapters (`clis/<site>/`) [skills/opencli-adapter-author/SKILL.md:41-45]().

### Authoring Lifecycle
1. **Reconnaissance**: Inspect target site using `opencli browser open`, `state --diagnostics`, and `network --static` [skills/opencli-adapter-author/SKILL.md:22-28]().
2. **Initialization**: Scaffold a new adapter using `opencli adapter init <site>/<command>` [skills/opencli-adapter-author/SKILL.md:46-48]().
3. **Implementation**: Register commands using the `cli({...})` API, defining args schema, `access` levels (`read` or `write`), strategies (`Strategy.PUBLIC`, `Strategy.COOKIE`, etc.), and handler execution (`func(args)` or `func(page, args)`) [skills/opencli-adapter-author/SKILL.md:50-68]().
4. **Verification**: Validate definitions with `opencli adapter check` and execute integration tests via `opencli adapter test` [skills/opencli-adapter-author/SKILL.md:74-78]().

```mermaid
graph TD
    A["NaturalLanguage: opencli adapter init example/search"] --> B["registerAdapterCommands() in src/commands/adapter.ts"]
    B --> C["cli() Registry in src/registry.ts"]
    C --> D["clis/example/search.js"]
    D --> E["opencli adapter check example/search"]
    E --> F["runAdapterCheck() in src/adapter-check.ts"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Natural Language to Code Entity Mapping for Adapter Authoring & Checks.*

### Reference Subdirectory (`references/`)
The skill bundles specialized reference playbooks in `skills/opencli-adapter-author/references/`:
- `adapter-template.md`: Structural patterns for standard and browser-backed adapters.
- `api-discovery.md`: Techniques for XHR/fetch endpoint interception.
- `output-design.md`: Guidelines for structuring result fields and tabular columns.
- `field-decode-playbook.md`: Strategies for decoding opaque token parameters and encrypted fields.
- `deep-recon.md`: Advanced protocols for handling complex SPAs and anti-bot systems.

Sources: `skills/opencli-adapter-author/SKILL.md`, `src/cli.ts`.

---

## 4. The `opencli-autofix` Skill

The `opencli-autofix` skill defines the self-repair protocol for identifying and resolving broken or deprecated built-in adapters. When a site layout changes or an API endpoint shifts:
- **Error Capture**: Failures yield typed errors with structured exit codes (e.g., `66` for empty results, `75` for timeouts) [CHANGELOG.md]().
- **Re-Recon**: Agents use `opencli browser network --static` and `state --diagnostics` to capture current DOM selectors or GraphQL query signatures.
- **Adapter Adjustment**: Modifiers update the respective file under `clis/<site>/<command>.js` and validate fixes via `opencli adapter test`.

Sources: `skills/opencli-autofix/SKILL.md`, `CHANGELOG.md`.

---

## 5. The `smart-search` Skill and Domain Source Cataloging

The `smart-search` skill provides structured strategies for locating information across diverse web ecosystems. It delegates to specialized domain source references located under `skills/smart-search/references/`:
- `sources-tech.md`: Technical documentation platforms, code repositories, and developer forums.
- `sources-ai.md`: AI model interfaces, LLM benchmarks, and research repositories.
- `sources-social.md`: Social media networks, microblogs, and community discussions.
- `sources-shopping.md`: E-commerce catalogs, price tracking, and product metadata.
- `sources-travel.md`: Flight booking, hotel aggregation, and travel advisory boards.
- `sources-media.md`, `sources-info.md`, `sources-other.md`: Media streaming, news wires, and auxiliary platforms.

Sources: `skills/smart-search/SKILL.md`, `skills/smart-search/references/sources-tech.md`.

---

# Page: Site Recon and Memory

# Site Recon and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/ai-workflow.md](docs/developer/ai-workflow.md)
- [docs/guide/extending-opencli.md](docs/guide/extending-opencli.md)
- [docs/zh/guide/extending-opencli.md](docs/zh/guide/extending-opencli.md)
- [skills/opencli-adapter-author/SKILL.md](skills/opencli-adapter-author/SKILL.md)
- [skills/opencli-adapter-author/references/adapter-template.md](skills/opencli-adapter-author/references/adapter-template.md)
- [skills/opencli-adapter-author/references/api-discovery.md](skills/opencli-adapter-author/references/api-discovery.md)
- [skills/opencli-adapter-author/references/coverage-matrix.md](skills/opencli-adapter-author/references/coverage-matrix.md)
- [skills/opencli-adapter-author/references/deep-recon.md](skills/opencli-adapter-author/references/deep-recon.md)
- [skills/opencli-adapter-author/references/site-memory.md](skills/opencli-adapter-author/references/site-memory.md)
- [skills/opencli-adapter-author/references/site-memory/gmail.md](skills/opencli-adapter-author/references/site-memory/gmail.md)
- [skills/opencli-adapter-author/references/site-recon.md](skills/opencli-adapter-author/references/site-recon.md)
- [skills/opencli-adapter-author/references/strategy-selection.md](skills/opencli-adapter-author/references/strategy-selection.md)
- [skills/opencli-adapter-author/references/success-rate-pitfalls.md](skills/opencli-adapter-author/references/success-rate-pitfalls.md)
- [skills/opencli-adapter-author/references/typed-errors.md](skills/opencli-adapter-author/references/typed-errors.md)
- [skills/opencli-autofix/SKILL.md](skills/opencli-autofix/SKILL.md)
- [src/browser/extract.test.ts](src/browser/extract.test.ts)
- [src/browser/extract.ts](src/browser/extract.ts)
- [src/browser/network-cache.ts](src/browser/network-cache.ts)
- [src/browser/network-request.test.ts](src/browser/network-request.test.ts)
- [src/browser/network-request.ts](src/browser/network-request.ts)
- [src/browser/verify-fixture.test.ts](src/browser/verify-fixture.test.ts)
- [src/browser/verify-fixture.ts](src/browser/verify-fixture.ts)
- [src/package-paths.ts](src/package-paths.ts)

</details>



## Purpose and Scope

The site recon and memory subsystem replaces the deprecated automated explore/synthesize/cascade pipeline with an evidence-first, agent-driven reconnaissance workflow [skills/opencli-adapter-author/SKILL.md:3](). Instead of relying on heuristic-heavy automation to auto-generate adapters, OpenCLI provides precise diagnostic primitives (`opencli browser network --static`, `opencli browser state --diagnostics`), a persistent network cache [src/browser/network-cache.ts:1-11](), structured verification fixtures [src/browser/verify-fixture.ts:1-29](), and a local site knowledge store under `~/.opencli/sites/<site>/` [skills/opencli-adapter-author/references/site-memory.md:14-17]().

This page documents the internal mechanics of these reconnaissance tools, caching layers, fixture validation rules, and persistent memory structures.

Sources: [skills/opencli-adapter-author/SKILL.md:3](), [src/browser/network-cache.ts:1-11](), [src/browser/verify-fixture.ts:1-29](), [skills/opencli-adapter-author/references/site-memory.md:14-17]()

---

## 1. Recon Workflow Architecture

The modern recon workflow relies on direct agent inspection of page diagnostics, network interception, static AST script analysis, and persistent caching, bridging natural language debugging commands directly to execution functions.

### Recon Workflow & Code Entity Mapping

Title: "ReconWorkflowDataFlow"
```mermaid
graph TD
    UserCmd[""opencli browser network --static""] --> CLI[""src/main.ts (CLI Dispatch)""]
    CLI --> NetCache[""src/browser/network-cache.ts (loadNetworkCache / saveNetworkCache)""]
    NetCache --> Disk["""~/.opencli/cache/browser-network/<session>.json""]
    
    DiagCmd[""opencli browser state --diagnostics""] --> Bridge[""BrowserBridge / CDPBridge""]
    Bridge --> Diag[""Diagnostics & Anti-Bot Analysis""]
    
    TestCmd[""opencli adapter test <site>/<cmd>""] --> Verify[""src/browser/verify-fixture.ts (validateRows)""]
    Verify --> Fixture["""~/.opencli/sites/<site>/verify/<cmd>.json""]
```

Sources: [skills/opencli-adapter-author/SKILL.md:22-28](), [src/browser/network-cache.ts:47-81](), [src/browser/verify-fixture.ts:110-112]()

---

## 2. Diagnostic and Static Analysis Primitives

Reconnaissance begins by inspecting browser state and network traffic through dedicated primitives [skills/opencli-adapter-author/SKILL.md:22-28]().

### State Diagnostics (`opencli browser state --diagnostics`)
The diagnostics command inspects the live browser context to extract page metadata, initial state globals (`__INITIAL_STATE__`, `__NEXT_DATA__`), and anti-bot signals [skills/opencli-adapter-author/references/api-discovery.md:74-80](). The `anti_bot` analysis evaluates cookies and body signatures to determine whether native `fetch` requests can bypass WAFs or if browser context execution is mandatory [skills/opencli-adapter-author/references/api-discovery.md:25-36]().

### Network Capture and Static Analysis (`opencli browser network --static`)
The network primitive combines live captured XHR/Fetch/GraphQL traffic with static AST candidate scanning of loaded scripts (using tools like `jsluice` or internal parsers) without executing them [skills/opencli-adapter-author/references/api-discovery.md:17]().
- `network` entries capture method, URL, status, content-type, size, and response shape paths [skills/opencli-adapter-author/references/api-discovery.md:66-72]().
- `--static` surfaces unexecuted candidate endpoints found in script sources, labeled as `static` or `network+static` [skills/opencli-adapter-author/references/api-discovery.md:17]().
- `--filter <fields>` narrows list payloads by checking if shape paths contain specific comma-separated property names [skills/opencli-adapter-author/references/api-discovery.md:95-100]().
- `--detail <key>` fetches full response bodies and sanitized request headers [skills/opencli-adapter-author/references/api-discovery.md:110-117]().

Sources: [skills/opencli-adapter-author/SKILL.md:22-28](), [skills/opencli-adapter-author/references/api-discovery.md:17-36](), [skills/opencli-adapter-author/references/api-discovery.md:66-117]()

---

## 3. Network Cache and Request Capture Helpers

Because live capture buffers in the browser bridge or daemon ring buffer can be cleared by page navigation or CLI process termination, OpenCLI persists every `browser network` result to disk [src/browser/network-cache.ts:1-8]().

### Cache Implementation (`src/browser/network-cache.ts`)
Network cache files are stored under `<cacheDir>/browser-network/<session>.json` with a 24-hour default TTL (`DEFAULT_TTL_MS`) [src/browser/network-cache.ts:9-18]().

| Function / Interface | Role |
|----------------------|------|
| `getCachePath(session, baseDir)` | Resolves and sanitizes session names into a safe JSON file path [src/browser/network-cache.ts:51-54](). |
| `saveNetworkCache(session, entries, baseDir)` | Writes captured entries with strict `0o600` file permissions to protect tokens and PII [src/browser/network-cache.ts:56-81](). |
| `loadNetworkCache(session, opts)` | Reads, validates file versioning (`version: 1`), and checks TTL expiration [src/browser/network-cache.ts:95-120](). |
| `findEntry(file, key)` | Locates a specific `CachedNetworkEntry` by its stable request key [src/browser/network-cache.ts:122-124](). |

### Network Cache Data Flow

Title: "NetworkCacheAndDetailResolution"
```mermaid
graph TD
    Exec[""browser network --detail <key>""] --> Load[""src/browser/network-cache.ts: loadNetworkCache(session)""]
    Load --> Check{Cache status?}
    Check -->|ok| Find[""src/browser/network-cache.ts: findEntry(file, key)""]
    Check -->|missing/expired| Fallback[""Re-run browser network capture""]
    Find --> Return[""Return CachedNetworkEntry (with sanitized SafeNetworkRequest)""]
```

Sources: [src/browser/network-cache.ts:1-124](), [skills/opencli-adapter-author/references/api-discovery.md:110-115]()

---

## 4. Adapter Verification and Fixture System

Published adapters require validation fixtures under `~/.opencli/sites/<site>/verify/<command>.json` to catch shape regressions without enforcing volatile value equality [src/browser/verify-fixture.ts:1-9]().

### Fixture Schema and Validation (`src/browser/verify-fixture.ts`)
The validation engine checks adapter outputs against structural rules defined in the `Fixture` type [src/browser/verify-fixture.ts:59-64]().

- **`rowCount`**: Inclusive bounds (`min`, `max`) for array length [src/browser/verify-fixture.ts:35]().
- **`columns`**: Required top-level keys present in every row [src/browser/verify-fixture.ts:36]().
- **`types`**: Observed JavaScript types (supporting union types like `string|null`) [src/browser/verify-fixture.ts:37]().
- **`patterns`**: Regular expression string validation for formatted fields like URLs or dates [src/browser/verify-fixture.ts:38]().
- **`notEmpty`**: Enforces that trimmed string values are non-empty [src/browser/verify-fixture.ts:39]().
- **`mustNotContain`**: Substring guards against content contamination (e.g., catching sibling DOM text bleeding into a description field) [src/browser/verify-fixture.ts:41-49]().
- **`mustBeTruthy`**: Prevents silent `|| 0` or `|| false` fallbacks in numeric or boolean fields [src/browser/verify-fixture.ts:51-56]().

```typescript
export type FixtureExpect = {
  rowCount?: { min?: number; max?: number };
  columns?: string[];
  types?: Record<string, string>;
  patterns?: Record<string, string>;
  notEmpty?: string[];
  mustNotContain?: Record<string, string[]>;
  mustBeTruthy?: string[];
};
```

Sources: [src/browser/verify-fixture.ts:1-65](), [src/browser/verify-fixture.ts:169-203]()

---

## 5. Persistent Site Knowledge (`~/.opencli/sites/<site>/`)

OpenCLI organizes persistent site knowledge into a two-tier model separating repository-level shared seeds from local machine accumulation [skills/opencli-adapter-author/references/site-memory.md:3-17]().

### Two-Tier Site Memory Structure

| Tier | Location | Purpose |
|------|----------|---------|
| **Layer 1 (In-Repo Seed)** | `skills/opencli-adapter-author/references/site-memory/<site>.md` | Curated community consensus knowledge for major sites (domains, strategies, known pitfalls) [skills/opencli-adapter-author/references/site-memory.md:10-12](). |
| **Layer 2 (Local Working Dir)** | `~/.opencli/sites/<site>/` | Machine-local runtime accumulation produced during agent execution and testing [skills/opencli-adapter-author/references/site-memory.md:14-17](). |

### Local Working Directory Files (`~/.opencli/sites/<site>/`)

- **`notes.md`**: Timestamped chronological logs of discoveries, parameter requirements, and quirks [skills/opencli-adapter-author/references/site-memory.md:61]().
- **`endpoints.json`**: Verified endpoint registry mapping short names to HTTP methods, required/optional parameters, and response shapes [skills/opencli-adapter-author/references/site-memory.md:62]().
- **`field-map.json`**: Dictionary mapping opaque field codes (e.g., `f237`) to semantic meanings, units, and verification sources [skills/opencli-adapter-author/references/site-memory.md:63]().
- **`verify/`**: Contains `<command>.json` fixture files used by `opencli adapter test` [skills/opencli-adapter-author/references/site-memory.md:64-65]().
- **`fixtures/`**: Safe, sanitized response samples used for regression analysis and offline diffing [skills/opencli-adapter-author/references/site-memory.md:66-67]().
- **`last-probe.log`**: Raw output capture of the most recent reconnaissance run [skills/opencli-adapter-author/references/site-memory.md:68]().

Sources: [skills/opencli-adapter-author/references/site-memory.md:3-69]()

---

# Page: Adapter Development Guide

# Adapter Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TESTING.md](TESTING.md)
- [clis/_shared/auth-regressions.test.js](clis/_shared/auth-regressions.test.js)
- [clis/indeed/indeed.test.js](clis/indeed/indeed.test.js)
- [clis/jd/item.test.js](clis/jd/item.test.js)
- [docs/developer/contributing.md](docs/developer/contributing.md)
- [docs/developer/testing.md](docs/developer/testing.md)
- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [docs/developer/yaml-adapter.md](docs/developer/yaml-adapter.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)
- [tests/e2e/auth-contract.test.ts](tests/e2e/auth-contract.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



The Adapter Development Guide is the technical reference for building, testing, and maintaining site adapters in OpenCLI. Adapters transform external websites and web applications into robust CLI commands by defining metadata, authentication strategies, request pipelines, and data transformations.

**Scope**: This page provides a high-level overview of adapter architecture, command registration, execution lifecycles, and quality assurance. For detailed implementation guides, see the child pages:
- [Writing JS/TS Adapters](#5.1) — Adapter anatomy, `cli()` options, argument schemas and coercion, columns, access metadata (`read`/`write`), domains, authentication strategies, site sessions, and file locations (`clis/`, `~/.opencli/clis/`, plugins).
- [Pipeline Steps Reference](#5.2) — Declarative pipeline reference (`navigate`, `fetch`, `evaluate`, `tap`, `map`, `filter`, `sort`, `limit`, `click`, `type`, `wait`, `press`, `intercept`, `download`), parameters, examples, and the underlying implementation in `src/pipeline/steps/`.
- [Testing and Debugging Adapters](#5.3) — Testing guides using `opencli adapter check/test`, the Vitest adapter project, fixtures in `clis/*/__fixtures__/`, verbose/diagnostic modes, and the autofix protocol.
- [Advanced Techniques](#5.4) — Advanced adapter patterns including XHR/network interception, Pinia/Store tapping, in-browser authenticated fetches, query ID resolution, signed requests, and auto-pagination.
- [Downloads and Content Extraction](#5.5) — The `src/download` subsystem, article extraction, HTML-to-Markdown conversion, `web read`, and per-adapter download commands.
- [Coding Conventions and Audits](#5.6) — Repository conventions enforced via tooling, including `convention-audit`, typed-error linters, silent-column-drop checks, and listing/detail ID pairing.

---

## Adapter Architecture and Registration

OpenCLI uses a modular JavaScript/TypeScript architecture where adapters register themselves via the `cli()` function defined in `src/registry.ts` [src/registry.ts:131-157](). To optimize startup performance, the build system compiles these definitions into `cli-manifest.json`, allowing the CLI to load commands lazily without parsing every adapter file at launch [src/discovery.ts:96-116](), [src/build-manifest.ts:5-23]().

### Natural Language to Code Entity Mapping: Registration and Execution

The following diagram maps high-level adapter development concepts to their underlying code entities across the registry, discovery, and execution subsystems.

Title: "AdapterRegistrationAndExecutionMapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        AdapterDef[""Adapter Definition""]
        CommandExec[""Command Execution""]
        ManifestFastPath[""Manifest Fast Path""]
    end

    subgraph "Code Entity Space"
        RegAPI[""cli() in src/registry.ts""]
        Registry["""__opencli_registry__" in src/registry.ts""]
        Discovery[""loadFromManifest() in src/discovery.ts""]
        Executor[""runCommand() in src/execution.ts""]
        Validator[""coerceAndValidateArgs() in src/execution.ts""]
    end

    AdapterDef --> RegAPI
    RegAPI --> Registry
    ManifestFastPath --> Discovery
    Discovery --> Registry
    CommandExec --> Executor
    Executor --> Validator
```
Sources: [src/registry.ts:131-157](), [src/discovery.ts:122-161](), [src/execution.ts:53-98]()

---

## Writing JS/TS Adapters

Adapters are authored as TypeScript modules that export command definitions using `cli({...})`. Each adapter specifies its site namespace, command name, permissions via `access: 'read' | 'write'`, authentication strategy (`Strategy`), arguments schema, and a handler function (`func(page, args)` or a declarative `pipeline`) [docs/developer/ts-adapter.md:11-47]().

For detailed documentation on argument coercion, `Strategy` choices (`PUBLIC`, `COOKIE`, `INTERCEPT`, `UI`, `LOCAL`), default formats, and module locations, see [Writing JS/TS Adapters](#5.1).

Sources: [src/registry.ts:7-13](), [docs/developer/ts-adapter.md:11-47]()

---

## Declarative Pipelines and Template Engine

When commands avoid custom imperative page manipulation, they express workflows through declarative pipelines. Pipeline steps support variable substitution via `${{ args.query }}` and `${{ item.id }}` expressions evaluated by the template engine [docs/developer/ts-adapter.md:60-70]().

For a full reference on available steps (`fetch`, `navigate`, `evaluate`, `intercept`, etc.), parameters, and the underlying step executor implementation, see [Pipeline Steps Reference](#5.2).

Sources: [docs/developer/ts-adapter.md:50-112]()

---

## Testing and Quality Assurance

OpenCLI features dedicated Vitest configurations (`vitest.config.ts`) targeting unit logic, adapter wiring, and end-to-end flows [vitest.config.ts:8-64](). Adapters are validated using `opencli adapter check` and test fixtures stored under `clis/*/__fixtures__/`.

### Natural Language to Code Entity Mapping: Testing and Build Infrastructure

The following diagram maps test suites and build tools to their respective codebase entities.

Title: "TestingAndBuildInfrastructureMapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        AdapterTests[""Adapter Test Project""]
        ManifestCompiler[""Manifest Compiler""]
        TestRunner[""Vitest Test Runner""]
    end

    subgraph "Code Entity Space"
        VitestProject[""vitest.config.ts""]
        ManifestBuilder[""src/build-manifest.ts""]
        ManifestLoader[""loadManifestEntries() in src/build-manifest.ts""]
        ExecutionTest[""src/execution.test.ts""]
    end

    TestRunner --> VitestProject
    AdapterTests --> VitestProject
    ManifestCompiler --> ManifestBuilder
    ManifestBuilder --> ManifestLoader
    VitestProject --> ExecutionTest
```
Sources: [vitest.config.ts:8-64](), [src/build-manifest.ts:5-47]()

For detailed instructions on running tests, debugging with verbose output, and the autofix protocol, see [Testing and Debugging Adapters](#5.3).

Sources: [vitest.config.ts:25-30](), [docs/developer/testing.md:5-15]()

---

## Advanced Techniques and Content Extraction

Complex adapters often require network interception, store tapping (Pinia/Vuex), signed request generation, or auto-pagination [docs/developer/ts-adapter.md:50-112](). Furthermore, the `src/download` subsystem handles article extraction, HTML-to-Markdown conversion, and streaming progress for media-heavy adapters like Bilibili, Xiaoyuzhou, and Pixiv.

For advanced patterns, anti-detection strategies, and content extraction pipelines, refer to [Advanced Techniques](#5.4) and [Downloads and Content Extraction](#5.5).

Sources: [docs/developer/ts-adapter.md:50-126]()

---

## Conventions and Audits

Repository health is maintained via automated auditing scripts. The `convention-audit` command checks for typed-error adherence, silent column drops, listing-to-detail ID pairing, and documentation coverage.

For details on repository conventions and audit scripts, see [Coding Conventions and Audits](#5.6).

Sources: [src/main.ts:113-124]()

---

# Page: Writing JS/TS Adapters

# Writing JS/TS Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/uiverse/_shared.js](clis/uiverse/_shared.js)
- [clis/uiverse/_shared.test.js](clis/uiverse/_shared.test.js)
- [clis/uiverse/code.js](clis/uiverse/code.js)
- [clis/uiverse/preview.js](clis/uiverse/preview.js)
- [docs/developer/ai-workflow.md](docs/developer/ai-workflow.md)
- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [docs/guide/extending-opencli.md](docs/guide/extending-opencli.md)
- [docs/zh/guide/extending-opencli.md](docs/zh/guide/extending-opencli.md)
- [src/browser/bridge-readiness.test.ts](src/browser/bridge-readiness.test.ts)
- [src/browser/bridge-readiness.ts](src/browser/bridge-readiness.ts)
- [src/browser/daemon-lifecycle.ts](src/browser/daemon-lifecycle.ts)
- [src/browser/daemon-transport.ts](src/browser/daemon-transport.ts)
- [src/browser/errors.test.ts](src/browser/errors.test.ts)
- [src/browser/errors.ts](src/browser/errors.ts)
- [src/browser/verify-fixture.test.ts](src/browser/verify-fixture.test.ts)
- [src/browser/verify-fixture.ts](src/browser/verify-fixture.ts)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)

</details>



This page covers the architecture, anatomy, and authoring guidelines for JavaScript and TypeScript adapters in OpenCLI. JS/TS adapters are programmatic command implementations that provide full programmatic control over browser automation, network fetching, argument coercion, and data processing.

---

## Where Adapters Live and How They Are Discovered

OpenCLI supports a multi-tier discovery architecture that loads built-in adapters, user-authored overrides, and installed plugins. During startup, `discoverClis` scans designated directories [src/discovery.ts:100-116]() using either a fast manifest lookup (`cli-manifest.json`) or a filesystem scan fallback [src/discovery.ts:98-115]().

### Directory Layout

```
opencli root/
├── clis/                               # Built-in adapters package root
│   ├── _shared/                        # Shared site-auth helpers and factories
│   └── <site>/                         # Site command directory (e.g. twitter/, bilibili/)
│       ├── <command>.js                # Compiled JS adapter module
│       └── <command>.ts                # TypeScript source adapter
~/.opencli/clis/ (USER_CLIS_DIR)        # User override and autofix directory
├── <site>/
│   └── <command>.js                    # User-defined or autofixed adapters
```

Built-in adapters reside within the package `clis/` folder. User overrides and custom local adapters live in `~/.opencli/clis/` [src/main.ts:29-30](), where `ensureUserAdapters` ensures the directory exists [src/discovery.ts:92-94](). To allow user adapters to import core registry functions, `ensureUserCliCompatShims` automatically sets up the local `node_modules/@jackwener/opencli` symlink pointing back to the package root [src/discovery.ts:44-51]().

At build time, `build-manifest.ts` scans all adapter files and compiles them into `cli-manifest.json` [src/build-manifest.ts:2-6](). Adapters that do not match `CLI_MODULE_PATTERN` (e.g., utility modules or type declarations) are silently skipped [src/build-manifest.ts:46-47](); files matching the pattern that fail import throw a `ManifestImportError` to prevent silent entry drops [src/build-manifest.ts:53-61]().

### Diagram: Natural Language Space to Code Entity Space — Discovery & Registration

```mermaid
graph TD
    UserCommand["User CLI Command Space: 'opencli <site> <cmd>'"]
    ManifestFile["Manifest Fast Path Space: 'cli-manifest.json' [src/discovery.ts:103]"]
    FsScan["Filesystem Scan Space: 'clis/' or '~/.opencli/clis/' [src/discovery.ts:114]"]
    RegistryMap["Registry Space: globalThis.__opencli_registry__ [src/registry.ts:127]"]
    
    UserCommand -->|Invokes| DiscoveryEngine["discoverClis() [src/discovery.ts:100]"]
    DiscoveryEngine -->|Tries Manifest| ManifestFile
    ManifestFile -->|Registers Entries| RegisterCmd["registerCommand(cmd) [src/registry.ts:154]"]
    DiscoveryEngine -->|Fallback Scan| FsScan
    FsScan -->|Dynamic Import| ModImport["import(moduleHref) [src/build-manifest.ts:148]"]
    ModImport -->|Calls cli()| CliFunction["cli(opts) [src/registry.ts:131]"]
    CliFunction -->|Populates| RegistryMap
    RegisterCmd -->|Populates| RegistryMap
```

**Sources:** [src/discovery.ts:23-116](), [src/build-manifest.ts:2-131](), [src/registry.ts:127-157]()

---

## Anatomy of the `cli()` Registration API

Every adapter registers itself by invoking the `cli()` function imported from `@jackwener/opencli/registry` [src/registry.ts:131](). The function validates and registers the command into the shared global registry Map (`globalThis.__opencli_registry__`) [src/registry.ts:127-129]().

### Core `CliOptions` Fields

| Option | Type | Description |
|--------|------|-------------|
| `site` | `string` | Namespace or platform name (e.g., `'twitter'`, `'bilibili'`) [src/registry.ts:38]() |
| `name` | `string` | Subcommand name (e.g., `'search'`, `'timeline'`) [src/registry.ts:39]() |
| `access` | `'read' \| 'write'` | Declares whether the command retrieves data (`read`) or mutates state (`write`) [src/registry.ts:42]() |
| `description` | `string` | Short summary displayed in help text [src/registry.ts:41]() |
| `domain` | `string` | Target domain used for cookie scope and pre-navigation [src/registry.ts:45]() |
| `strategy` | `Strategy` | Authentication strategy (`PUBLIC`, `COOKIE`, `INTERCEPT`, `UI`, `LOCAL`) [src/registry.ts:7-13]() |
| `siteSession` | `'ephemeral' \| 'persistent'` | Session lease model (`ephemeral` for one-shot tabs, `persistent` for multi-command state) [src/registry.ts:30]() |
| `defaultFormat` | string | Overrides the default CLI output format (`json`, `table`, `yaml`, `md`, etc.) [src/registry.ts:75]() |
| `columns` | `string[]` | Ordered column keys used when rendering table outputs [src/registry.ts:48]() |
| `args` | `Arg[]` | Schema definition for command-line arguments [src/registry.ts:47]() |
| `func` | `Function` | The programmatic implementation `func(args)` or `func(page, args)` [src/registry.ts:83,89]() |
| `pipeline` | `Object[]` | Declarative pipeline steps alternative to `func` [src/registry.ts:49]() |

**Sources:** [src/registry.ts:37-78](), [src/registry.ts:131-157]()

---

## Arguments Schema and Automatic Coercion

The `args` property takes an array of `Arg` definitions [src/registry.ts:15-24](). Before an adapter's `func` or `pipeline` executes, OpenCLI passes raw CLI arguments through `coerceAndValidateArgs` in `src/execution.ts` [src/execution.ts:53-98]().

### Argument Coercion Rules
- **Required check**: Throws an `ArgumentError` if a required argument is missing or empty [src/execution.ts:59-64]().
- **Numeric types (`int`, `number`)**: Converts strings to numbers, validating against finiteness [src/execution.ts:67-71](). For `int`, it enforces integer bounds [src/execution.ts:72-74](). Fractional numbers supplied to integer fields are rejected.
- **Boolean types (`boolean`, `bool`)**: Parses string representations (`'true'`, `'false'`, `'1'`, `'0'`) into booleans [src/execution.ts:76-85]().
- **Choices**: Validates that coerced values match permitted `choices` arrays [src/execution.ts:88-92]().
- **Defaults**: Applies declared `default` values when arguments are omitted [src/execution.ts:93-95]().

### Diagram: Natural Language Space to Code Entity Space — Argument Processing

```mermaid
graph TD
    CLIInput["CLI Input Space: process.argv / CLI Flags"]
    ArgSchema["Schema Space: Arg[] [src/registry.ts:15]"]
    CoerceEngine["Execution Space: coerceAndValidateArgs() [src/execution.ts:53]"]
    ValidatedArgs["Output Space: CommandArgs Record [src/registry.ts:26]"]
    
    CLIInput -->|Raw string inputs| CoerceEngine
    ArgSchema -->|Definitions (type, required, default)| CoerceEngine
    CoerceEngine -->|Enforce required| CheckReq["ArgumentError if missing [src/execution.ts:59]"]
    CoerceEngine -->|Parse types| CheckType["Number / Integer / Boolean cast [src/execution.ts:67]"]
    CoerceEngine -->|Validate choices| CheckChoices["Choices inclusion check [src/execution.ts:88]"]
    CheckReq --> ValidatedArgs
    CheckType --> ValidatedArgs
    CheckChoices --> ValidatedArgs
```

**Sources:** [src/registry.ts:15-26](), [src/execution.ts:53-98]()

---

## Handler Signatures: `func(args)` vs `func(page, args)`

Adapters distinguish between non-browser commands and browser-backed commands via the `browser` flag or their handler signature.

### Non-Browser Commands (`browser: false`)
Executed without launching or attaching to a browser session [src/registry.ts:86-90](). They receive a single `kwargs` object:
```typescript
type NonBrowserCommandFunc = (kwargs: CommandArgs, debug?: boolean) => Promise<unknown>;
```
**Sources:** [src/registry.ts:28](), [src/registry.ts:86-90]()

### Browser Commands (`browser: true` or default)
Automate a browser session and receive an `IPage` instance alongside `kwargs` [src/registry.ts:80-84]():
```typescript
type BrowserCommandFunc = (page: IPage, kwargs: CommandArgs, debug?: boolean) => Promise<unknown>;
```
The execution engine checks `cmd.browser` in `runCommandFunc` [src/execution.ts:155-156](); if true, it wraps execution inside `browserSession` or leases a tab via the Browser Bridge daemon.

**Sources:** [src/registry.ts:27](), [src/registry.ts:80-84](), [src/execution.ts:155-156]()

---

## Typed Errors and Exit Codes

Adapters should raise specific error classes imported from `@jackwener/opencli/errors` (or defined in `src/errors.ts`) to ensure clean exit codes and actionable diagnostic hints for agents and human operators.

- `ArgumentError`: Invalid argument types or missing required flags (maps to configuration/argument exit codes).
- `AuthRequiredError`: Missing or expired site credentials (maps to Exit Code 77).
- `EmptyResultError`: Queries or searches returning zero records (maps to Exit Code 66).
- `TimeoutError`: Operations exceeding timeout thresholds (maps to Exit Code 75).
- `CommandExecutionError`: General execution failures inside adapter logic.

**Sources:** [src/errors.ts:1-122](), [docs/developer/ts-adapter.md:8-9]()

---

## Example: Complete TypeScript Adapter

```typescript
import { cli, Strategy } from '@jackwener/opencli/registry';
import { CommandExecutionError, EmptyResultError } from '@jackwener/opencli/errors';
import type { IPage } from '@jackwener/opencli/types';

cli({
  site: 'mysite',
  name: 'search',
  description: 'Search MySite records',
  access: 'read',
  example: 'opencli mysite search <query> -f yaml',
  domain: 'www.mysite.com',
  strategy: Strategy.COOKIE,
  args: [
    { name: 'query', required: true, help: 'Search query string', positional: true },
    { name: 'limit', type: 'int', default: 10, help: 'Maximum number of results' },
  ],
  columns: ['title', 'url', 'date'],
  defaultFormat: 'json',
  siteSession: 'ephemeral',

  func: async (page: IPage, kwargs: Record<string, any>) => {
    const { query, limit = 10 } = kwargs;

    await page.goto('https://www.mysite.com');

    const data = await page.evaluate(async (q: string) => {
      const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`, {
        credentials: 'include',
      });
      return (await res.json()).results;
    }, String(query));

    if (!Array.isArray(data)) {
      throw new CommandExecutionError('MySite returned an unexpected non-array response.');
    }
    if (data.length === 0) {
      throw new EmptyResultError('mysite search', 'Try a different keyword or check authentication.');
    }

    return data.slice(0, Number(limit)).map((item: any) => ({
      title: item.title,
      url: item.url,
      date: item.created_at,
    }));
  },
});
```

**Sources:** [docs/developer/ts-adapter.md:7-48](), [src/registry.ts:37-78]()

---

# Page: Pipeline Steps Reference

# Pipeline Steps Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/reddit/subscribed.js](clis/reddit/subscribed.js)
- [clis/reddit/subscribed.test.js](clis/reddit/subscribed.test.js)
- [src/browser/compound.test.ts](src/browser/compound.test.ts)
- [src/browser/compound.ts](src/browser/compound.ts)
- [src/browser/dom-helpers.test.ts](src/browser/dom-helpers.test.ts)
- [src/browser/dom-helpers.ts](src/browser/dom-helpers.ts)
- [src/browser/dom-snapshot.test.ts](src/browser/dom-snapshot.test.ts)
- [src/browser/dom-snapshot.ts](src/browser/dom-snapshot.ts)
- [src/browser/html-tree.test.ts](src/browser/html-tree.test.ts)
- [src/browser/html-tree.ts](src/browser/html-tree.ts)
- [src/browser/stealth.test.ts](src/browser/stealth.test.ts)
- [src/browser/stealth.ts](src/browser/stealth.ts)
- [src/capabilityRouting.test.ts](src/capabilityRouting.test.ts)
- [src/capabilityRouting.ts](src/capabilityRouting.ts)
- [src/interceptor.ts](src/interceptor.ts)
- [src/pipeline/executor.test.ts](src/pipeline/executor.test.ts)
- [src/pipeline/executor.ts](src/pipeline/executor.ts)
- [src/pipeline/registry.ts](src/pipeline/registry.ts)
- [src/pipeline/steps/browser.ts](src/pipeline/steps/browser.ts)
- [src/pipeline/steps/download.test.ts](src/pipeline/steps/download.test.ts)
- [src/pipeline/steps/fetch.test.ts](src/pipeline/steps/fetch.test.ts)
- [src/pipeline/steps/fetch.ts](src/pipeline/steps/fetch.ts)
- [src/pipeline/steps/intercept.ts](src/pipeline/steps/intercept.ts)
- [src/pipeline/steps/tap.ts](src/pipeline/steps/tap.ts)
- [src/pipeline/steps/transform.ts](src/pipeline/steps/transform.ts)
- [src/pipeline/template.test.ts](src/pipeline/template.test.ts)
- [src/pipeline/template.ts](src/pipeline/template.ts)
- [src/pipeline/transform.test.ts](src/pipeline/transform.test.ts)
- [src/utils.test.ts](src/utils.test.ts)
- [src/utils.ts](src/utils.ts)

</details>



This page provides full technical documentation for the declarative pipeline system used in OpenCLI adapters. It covers the pipeline execution model, the step registry, core step implementations, the template expression engine, and data transformation primitives.

For instructions on writing YAML adapters or choosing between YAML and TypeScript adapters, refer to the adapter development guides.

---

## Pipeline Execution Model & Executor Architecture

The pipeline execution engine processes sequences of step operations sequentially, threading state (the `data` object) through each step. Execution is managed by `executePipeline()` in `src/pipeline/executor.ts` [src/pipeline/executor.ts:20-58]().

Each step is resolved dynamically via the step registry [src/pipeline/registry.ts:28-35](). If a step throws a transient browser error (e.g., an extension disconnection), `executeStepWithRetry()` retries the operation up to configured limits [src/pipeline/executor.ts:60-84]().

### Diagram: Pipeline Execution Architecture Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Run[""Run Pipeline Steps""] --> NL_Resolve[""Resolve Step Handler""]
        NL_Resolve --> NL_Retry[""Retry Transient Failures""]
    end

    subgraph "Code Entity Space"
        CE_Run[""executePipeline() in src/pipeline/executor.ts""] --> CE_Resolve[""getStep() in src/pipeline/registry.ts""]
        CE_Resolve --> CE_Retry[""executeStepWithRetry() in src/pipeline/executor.ts""]
    end

    NL_Run -.-> CE_Run
    NL_Resolve -.-> CE_Resolve
    NL_Retry -.-> CE_Retry
```

Sources: [src/pipeline/executor.ts:20-84](), [src/pipeline/registry.ts:28-35]()

---

## Step Registry (`src/pipeline/registry.ts`)

The step registry maintains a central mapping of step operation names to their respective `StepHandler` implementations [src/pipeline/registry.ts:21-28](). Core steps are auto-registered upon importing the module [src/pipeline/registry.ts:56-75]().

### Key Registry Functions

- `getStep(name: string): StepHandler | undefined`: Retrieves a registered step handler by its operation string [src/pipeline/registry.ts:33-35]().
- `getRegisteredStepNames(): string[]`: Returns all registered step names for validation [src/pipeline/registry.ts:45-47]().
- `registerStep(name: string, handler: StepHandler): void`: Registers custom or plugin-provided step handlers [src/pipeline/registry.ts:52-54]().

Sources: [src/pipeline/registry.ts:21-55]()

---

## Navigation & Browser Control Steps

These steps interact directly with browser automation contexts (`IPage`).

| Step | Purpose | Browser Required | Implementation Source |
|------|---------|------------------|-----------------------|
| `navigate` | Navigate to URL | Yes | `src/pipeline/steps/browser.ts` [src/pipeline/steps/browser.ts:11-20]() |
| `click` | Click DOM element | Yes | `src/pipeline/steps/browser.ts` [src/pipeline/steps/browser.ts:21-26]() |
| `type` | Simulate keyboard typing | Yes | `src/pipeline/steps/browser.ts` [src/pipeline/steps/browser.ts:27-36]() |
| `fill` | Set input value via native setter | Yes | `src/pipeline/steps/browser.ts` [src/pipeline/steps/browser.ts:37-46]() |
| `wait` | Wait for delay or condition | Yes | `src/pipeline/steps/browser.ts` [src/pipeline/steps/browser.ts:47-59]() |
| `press` | Dispatch keyboard press event | Yes | `src/pipeline/steps/browser.ts` [src/pipeline/steps/browser.ts:60-64]() |
| `snapshot` | Capture DOM accessibility tree | Yes | `src/pipeline/steps/browser.ts` [src/pipeline/steps/browser.ts:65-74]() |

Sources: [src/pipeline/steps/browser.ts:11-74](), [src/browser/dom-helpers.ts:1-172]()

---

## Data Fetching & Execution Steps

These steps retrieve external data via HTTP APIs or in-page script execution.

### `fetch`

Executes HTTP requests. Supports **Batch IPC Optimization**: when input `data` is an array and the URL template references `item`, `stepFetch` packs requests into an array and executes them concurrently inside the V8 browser engine via `fetchBatchInBrowser()` [src/pipeline/steps/fetch.ts:86-122]().

### `evaluate`

Evaluates arbitrary JavaScript within the active page context via `page.evaluate()` [src/pipeline/steps/browser.ts:75-86]().

### `tap` & `intercept`

- `tap`: Extracts state directly from client store singletons (e.g., Pinia or Vuex stores) [src/pipeline/steps/tap.ts:13]().
- `intercept`: Declaratively intercepts network responses matching globs or URLs [src/pipeline/steps/intercept.ts:12]().

### `download`

Manages direct HTTP downloads or `yt-dlp` video retrieval, automatically scoping browser cookies to target domains and exporting them into Netscape cookie formats [src/pipeline/steps/download.ts:14](), [src/pipeline/steps/download.test.ts:61-137]().

Sources: [src/pipeline/steps/fetch.ts:86-122](), [src/pipeline/steps/browser.ts:75-86](), [src/pipeline/steps/tap.ts:13](), [src/pipeline/steps/intercept.ts:12](), [src/pipeline/steps/download.ts:14]()

---

## Data Extraction & Transformation Steps

These steps shape, filter, and limit datasets in memory without requiring browser round-trips.

| Step | Purpose | Implementation Source |
|------|---------|-----------------------|
| `select` | Extract nested sub-paths via dotted notation | `src/pipeline/steps/transform.ts` [src/pipeline/steps/transform.ts:10-23]() |
| `map` | Transform each element in an array | `src/pipeline/steps/transform.ts` [src/pipeline/steps/transform.ts:24-50]() |
| `filter` | Filter array items by JS expression | `src/pipeline/steps/transform.ts` [src/pipeline/steps/transform.ts:51-55]() |
| `sort` | Sort array items by field and order | `src/pipeline/steps/transform.ts` [src/pipeline/steps/transform.ts:56-67]() |
| `limit` | Cap array length to specified count | `src/pipeline/steps/transform.ts` [src/pipeline/steps/transform.ts:68-71]() |

Sources: [src/pipeline/steps/transform.ts:10-71]()

---

## Template Expression Engine (`src/pipeline/template.ts`)

The template engine processes `${{ ... }}` blocks embedded in configuration values [src/pipeline/template.ts:18-33]().

### Context Variables

- `args`: Command-line arguments passed to the CLI command [src/pipeline/template.ts:36]().
- `item`: Current item when iterating in a loop [src/pipeline/template.ts:37]().
- `data`: Input data flowing from the preceding step [src/pipeline/template.ts:38]().
- `root`: Initial input data at the pipeline root [src/pipeline/template.ts:39]().
- `index`: Zero-based iteration index [src/pipeline/template.ts:40]().

### Key Functions

- `render(template, ctx)`: Parses strings containing template blocks or full expression wrappers [src/pipeline/template.ts:18-33]().
- `evalExpr(expr, ctx)`: Evaluates expressions, handles pipe filters (`|`), property paths, and sandboxed VM execution [src/pipeline/template.ts:35-67]().
- `resolvePath(pathStr, ctx)`: Resolves dotted paths directly against context objects without VM overhead [src/pipeline/template.ts:153-175]().
- `applyFilter(filterExpr, value)`: Applies built-in transforms like `upper`, `lower`, `default`, `truncate`, `json`, and `slugify` [src/pipeline/template.ts:75-151]().

### Diagram: Template Engine Resolution Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Render[""Render Template String""] --> NL_Eval[""Evaluate Expression""]
        NL_Eval --> NL_Filter[""Apply Pipe Filter""]
    end

    subgraph "Code Entity Space"
        CE_Render[""render() in src/pipeline/template.ts""] --> CE_Eval[""evalExpr() & resolvePath() in src/pipeline/template.ts""]
        CE_Eval --> CE_Filter[""applyFilter() in src/pipeline/template.ts""]
    end

    NL_Render -.-> CE_Render
    NL_Eval -.-> CE_Eval
    NL_Filter -.-> CE_Filter
```

Sources: [src/pipeline/template.ts:18-175]()

---

# Page: Testing and Debugging Adapters

# Testing And Debugging Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TESTING.md](TESTING.md)
- [clis/_shared/auth-regressions.test.js](clis/_shared/auth-regressions.test.js)
- [clis/indeed/indeed.test.js](clis/indeed/indeed.test.js)
- [clis/jd/item.test.js](clis/jd/item.test.js)
- [docs/developer/ai-workflow.md](docs/developer/ai-workflow.md)
- [docs/developer/contributing.md](docs/developer/contributing.md)
- [docs/developer/testing.md](docs/developer/testing.md)
- [docs/developer/yaml-adapter.md](docs/developer/yaml-adapter.md)
- [docs/guide/extending-opencli.md](docs/guide/extending-opencli.md)
- [docs/zh/guide/extending-opencli.md](docs/zh/guide/extending-opencli.md)
- [skills/opencli-adapter-author/SKILL.md](skills/opencli-adapter-author/SKILL.md)
- [skills/opencli-adapter-author/references/adapter-template.md](skills/opencli-adapter-author/references/adapter-template.md)
- [skills/opencli-adapter-author/references/api-discovery.md](skills/opencli-adapter-author/references/api-discovery.md)
- [skills/opencli-adapter-author/references/coverage-matrix.md](skills/opencli-adapter-author/references/coverage-matrix.md)
- [skills/opencli-adapter-author/references/deep-recon.md](skills/opencli-adapter-author/references/deep-recon.md)
- [skills/opencli-adapter-author/references/site-memory.md](skills/opencli-adapter-author/references/site-memory.md)
- [skills/opencli-adapter-author/references/site-memory/gmail.md](skills/opencli-adapter-author/references/site-memory/gmail.md)
- [skills/opencli-adapter-author/references/site-recon.md](skills/opencli-adapter-author/references/site-recon.md)
- [skills/opencli-adapter-author/references/strategy-selection.md](skills/opencli-adapter-author/references/strategy-selection.md)
- [skills/opencli-adapter-author/references/success-rate-pitfalls.md](skills/opencli-adapter-author/references/success-rate-pitfalls.md)
- [skills/opencli-adapter-author/references/typed-errors.md](skills/opencli-adapter-author/references/typed-errors.md)
- [skills/opencli-autofix/SKILL.md](skills/opencli-autofix/SKILL.md)
- [src/browser/network-cache.ts](src/browser/network-cache.ts)
- [src/browser/network-request.test.ts](src/browser/network-request.test.ts)
- [src/browser/network-request.ts](src/browser/network-request.ts)
- [src/browser/verify-fixture.test.ts](src/browser/verify-fixture.test.ts)
- [src/browser/verify-fixture.ts](src/browser/verify-fixture.ts)
- [tests/e2e/auth-contract.test.ts](tests/e2e/auth-contract.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

This page documents the testing, debugging, and self-repair architecture for OpenCLI adapters. Because `npm run build` only verifies TypeScript compilation [docs/developer/contributing.md:107-108](), runtime validation against target websites is mandatory. This page details the tooling, command-line interfaces, diagnostic artifacts, verification fixtures, automated test projects, and the automated self-repair protocol used to maintain adapter health.

Covered subsystems include:
- Definition checking and test execution via `opencli adapter check/test` [skills/opencli-adapter-author/SKILL.md:71-87]().
- Vitest project sharding (`unit`, `extension`, `adapter`, `e2e-fixed-port`, `e2e`, `smoke`) configured in `vitest.config.ts` [vitest.config.ts:8-63]().
- Fixture management under `clis/*/__fixtures__/` and local verification stores `~/.opencli/sites/<site>/verify/` [skills/opencli-adapter-author/references/site-memory.md:55-67]().
- Verbose flags (`-v`), diagnostic logging, and failure-retained trace artifact bundles (`--trace retain-on-failure`) [skills/opencli-autofix/SKILL.md:54-74]().
- The `opencli-autofix` protocol for automated adapter self-repair [skills/opencli-autofix/SKILL.md:1-10]().

Sources: [skills/opencli-adapter-author/SKILL.md:9-14](), [skills/opencli-autofix/SKILL.md:1-10](), [vitest.config.ts:8-63]()

---

## Testing Workflow Overview

Adapter validation progresses through static definition checks, mock or live execution tests, structured verification constraints, and trace-backed debugging upon failure. 

**Diagram: Adapter Testing and Repair Lifecycle**
```mermaid
graph TB
    Write["Write Adapter<br/>(clis/*/*.js)"]
    Build["Build & Typecheck<br/>(npm run build)"]
    Check["Static Check<br/>(opencli adapter check)"]
    Test["Execution Test<br/>(opencli adapter test)"]
    Verify["Fixture Verification<br/>(opencli browser verify)"]
    Trace["Failure Trace<br/>(--trace retain-on-failure)"]
    AutoFix["AutoFix Self-Repair<br/>(skills/opencli-autofix)"]

    Write --> Build
    Build -->|"OK"| Check
    Build -->|"Error"| Write
    Check -->|"Valid"| Test
    Check -->|"Invalid"| Write
    Test -->|"Pass"| Verify
    Test -->|"Fail"| Trace
    Trace -->|"summary.md & receipt.json"| AutoFix
    AutoFix -->|"Patch Adapter"| Write
    Verify -->|"Match"| Deploy["Release Ready"]
```
Sources: [skills/opencli-adapter-author/SKILL.md:71-87](), [skills/opencli-autofix/SKILL.md:54-74]()

---

## Static Checking and Execution Testing

Before executing an adapter against live endpoints, developers can validate module declarations and test functional behavior using dedicated CLI subcommands.

### `opencli adapter check`
The `opencli adapter check <site>/<command>` command parses the target adapter file, validates its export structure against the `cli()` registry schema, ensures argument definitions and return column types match requirements, and confirms that module imports resolve cleanly without executing network or browser operations [skills/opencli-adapter-author/SKILL.md:79-80]().

### `opencli adapter test`
The `opencli adapter test <site>/<command>` command executes the normal command pipeline or `func(args)` handler in an isolated environment [skills/opencli-adapter-author/SKILL.md:79-80](). 
- `--args '<json>'`: Injects structured command arguments.
- `--write-fixture`: Generates a baseline verification seed.
- `--update-fixture`: Updates existing fixture assertions against new valid output [skills/opencli-adapter-author/SKILL.md:80-82]().

Sources: [skills/opencli-adapter-author/SKILL.md:71-87]()

---

## Fixtures and Verification Architecture

The verification layer compares live command execution outputs against stored expectations to prevent silent regression, schema drift, or data degradation.

### Fixture Locations
- Repository-level fixtures reside under `clis/<site>/__fixtures__/`.
- Local working memory fixtures reside in `~/.opencli/sites/<site>/verify/<cmd>.json` [skills/opencli-adapter-author/references/site-memory.md:64-65]().

### Verification Schema and Assertions
Verification rules are enforced by validation logic in `src/browser/verify-fixture.ts`:
- **`rowCount`**: Asserts minimum and maximum record counts (`{ min, max }`) [skills/opencli-adapter-author/references/site-memory.md:151-151]().
- **`columns`**: Ensures all required output keys are present in each result object [skills/opencli-adapter-author/references/site-memory.md:152-152]().
- **`types`**: Validates scalar types (supporting union patterns like `string|null` and `any`) [skills/opencli-adapter-author/references/site-memory.md:153-153]().
- **`patterns`**: Validates format constraints on URLs, dates, or IDs using regular expression strings [skills/opencli-adapter-author/references/site-memory.md:154-154]().
- **`notEmpty`**: Guesses against whitespace-only or null values in critical columns [skills/opencli-adapter-author/references/site-memory.md:155-155]().
- **`mustBeTruthy`**: Prevents silent fallbacks (`|| 0` or `|| false`) on numeric/boolean business fields [skills/opencli-adapter-author/references/site-memory.md:158-158]().

Sources: [skills/opencli-adapter-author/references/site-memory.md:122-158](), [src/browser/network-cache.ts:1-25]()

---

## Verbose, Diagnostic Modes, and Trace Artifacts

When debugging unexpected adapter behavior, OpenCLI provides multiple inspection tiers.

### Verbose Mode (`-v`)
Passing `-v` to any command prints intermediate pipeline execution steps, HTTP request payloads, parameter coercion results, and data transformation stages to stderr.

### Failure-Retained Traces (`--trace retain-on-failure`)
When a command fails with `--trace retain-on-failure`, OpenCLI dumps a diagnostic bundle into the profile trace directory [skills/opencli-autofix/SKILL.md:54-74](). The bundle includes:
- `summary.md`: LLM-optimized Markdown entry point containing front matter (`adapterSourcePath`, `errorCode`, `errorMessage`) [skills/opencli-autofix/SKILL.md:76-90]().
- `receipt.json`: Machine-readable execution receipt [skills/opencli-autofix/SKILL.md:96-96]().
- `network.jsonl`: Redacted timeline of network exchanges captured via `src/browser/network-cache.ts` [skills/opencli-autofix/SKILL.md:98-98](), [src/browser/network-cache.ts:36-38]().
- `state/` and `screenshots/`: DOM snapshots and visual evidence captured at the moment of failure [skills/opencli-autofix/SKILL.md:100-101]().

Sources: [skills/opencli-autofix/SKILL.md:52-106](), [src/browser/network-cache.ts:36-38]()

---

## The AutoFix Self-Repair Protocol

The `opencli-autofix` skill defines an automated self-repair loop executed when commands encounter infrastructure or structural errors [skills/opencli-autofix/SKILL.md:1-10]().

### Safety Boundaries and Hard Stops
- **`AUTH_REQUIRED`** (Exit Code 77): Stop immediately; do not modify code. Prompt user to authenticate in Chrome [skills/opencli-autofix/SKILL.md:15-15]().
- **`BROWSER_CONNECT`** (Exit Code 69): Stop immediately; advise running `opencli doctor` [skills/opencli-autofix/SKILL.md:16-16]().
- **Scope Limitation**: Modifications are strictly restricted to `adapterSourcePath` (e.g., `clis/<site>/<cmd>.js`). Core framework files (`src/`, `extension/`, `tests/`) must never be modified [skills/opencli-autofix/SKILL.md:19-21]().
- **Retry Budget**: Maximum of 3 repair iterations per failure [skills/opencli-autofix/SKILL.md:23-23]().

### Error Classification and Repair Mapping
| Error Code | Root Cause | Repair Action |
|---|---|---|
| `SELECTOR` | DOM structure or CSS class renamed | Inspect current DOM state via `opencli browser state` [skills/opencli-autofix/SKILL.md:114-114]() |
| `EMPTY_RESULT` | API endpoint schema modified | Analyze `network.jsonl` to locate new response paths [skills/opencli-autofix/SKILL.md:115-115]() |
| `API_ERROR` | Endpoint URL or parameters changed | Re-discover endpoint via network capture [skills/opencli-autofix/SKILL.md:116-116]() |
| `TIMEOUT` | Slow loading or modal blocking | Adjust wait conditions and selectors [skills/opencli-autofix/SKILL.md:118-118]() |

Sources: [skills/opencli-autofix/SKILL.md:1-50](), [skills/opencli-autofix/SKILL.md:110-120]()

---

## Automated Testing Infrastructure

OpenCLI relies on Vitest to run sharded test suites defined in `vitest.config.ts` [vitest.config.ts:6-65]().

### Vitest Project Matrix
- **`unit`**: Core business logic, parsers, and error classification (`src/**/*.test.ts`) [vitest.config.ts:11-15]()
- **`extension`**: Chrome extension behaviors using mocked Chrome APIs (`extension/src/**/*.test.ts`) [vitest.config.ts:18-22]()
- **`adapter`**: Site-specific parsing, normalization, and wiring (`clis/**/*.test.{ts,js}`) [vitest.config.ts:25-29]()
- **`e2e-fixed-port`**: Daemon transport and browser tab leases (`tests/e2e/browser-tabs.test.ts`, `daemon-transport.test.ts`) [vitest.config.ts:33-37]()
- **`e2e`**: Authentication contracts, management commands, and optional live-site tests (`tests/e2e/`) [vitest.config.ts:40-54]()
- **`smoke`**: Public API and command registration health checks (`tests/smoke/**/*.test.ts`) [vitest.config.ts:58-61]()

**Diagram: Testing Space to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Testing Space"
        Unit[unit project]
        Adapter[adapter project]
        E2E[e2e project]
        Verify[opencli verify]
    end

    subgraph "Code Entity Space"
        SrcOutput[src/output.test.ts]
        VerifyFixture[src/browser/verify-fixture.ts]
        Helpers[tests/e2e/helpers.ts]
        AuthContract[tests/e2e/auth-contract.test.ts]
    end

    Unit --> SrcOutput
    Adapter --> VerifyFixture
    E2E --> Helpers
    Helpers --> AuthContract
    Verify --> VerifyFixture
```
Sources: [vitest.config.ts:8-63](), [docs/developer/testing.md:5-15]()

---

## Common Debugging Practices

- **Silent Column Drops**: The CI suite enforces that adapter outputs cannot emit keys absent from the declared `columns` array.
- **Typed Error Enforcement**: Adapters should throw `CliError` subclasses (e.g., `SelectorError`, `EmptyResultError`) rather than generic errors to support diagnostic capture [docs/developer/contributing.md:33-33]().
- **Transient Retries**: Integration test runners use helpers like `runCliWithTransientRetry` to handle brief CDP detachment or browser slot congestion during heavy parallel E2E runs.

Sources: [docs/developer/contributing.md:30-40](), [docs/developer/testing.md:47-56]()

---

# Page: Advanced Techniques

# Advanced Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/douyin/_shared/browser-fetch.js](clis/douyin/_shared/browser-fetch.js)
- [clis/douyin/_shared/browser-fetch.test.js](clis/douyin/_shared/browser-fetch.test.js)
- [clis/douyin/_shared/evaluate-result.js](clis/douyin/_shared/evaluate-result.js)
- [clis/douyin/_shared/tos-upload.js](clis/douyin/_shared/tos-upload.js)
- [clis/douyin/_shared/vod-upload.js](clis/douyin/_shared/vod-upload.js)
- [clis/douyin/_shared/vod-upload.test.js](clis/douyin/_shared/vod-upload.test.js)
- [clis/douyin/delete.js](clis/douyin/delete.js)
- [clis/douyin/delete.test.js](clis/douyin/delete.test.js)
- [clis/douyin/detail.LICENSE](clis/douyin/detail.LICENSE)
- [clis/douyin/detail.js](clis/douyin/detail.js)
- [clis/douyin/detail.test.js](clis/douyin/detail.test.js)
- [clis/douyin/hashtag.js](clis/douyin/hashtag.js)
- [clis/douyin/hashtag.test.js](clis/douyin/hashtag.test.js)
- [clis/douyin/publish-upload-id.test.js](clis/douyin/publish-upload-id.test.js)
- [clis/douyin/publish.js](clis/douyin/publish.js)
- [clis/reddit/subscribed.js](clis/reddit/subscribed.js)
- [clis/reddit/subscribed.test.js](clis/reddit/subscribed.test.js)
- [clis/rednote/comments.js](clis/rednote/comments.js)
- [clis/rednote/download.js](clis/rednote/download.js)
- [clis/rednote/feed.js](clis/rednote/feed.js)
- [clis/rednote/note.js](clis/rednote/note.js)
- [clis/rednote/notifications.js](clis/rednote/notifications.js)
- [clis/twitter/bookmark-folder.js](clis/twitter/bookmark-folder.js)
- [clis/twitter/bookmark-folder.test.js](clis/twitter/bookmark-folder.test.js)
- [clis/twitter/bookmarks.js](clis/twitter/bookmarks.js)
- [clis/twitter/bookmarks.test.js](clis/twitter/bookmarks.test.js)
- [clis/twitter/likes.js](clis/twitter/likes.js)
- [clis/twitter/list-tweets.js](clis/twitter/list-tweets.js)
- [clis/twitter/list-tweets.test.js](clis/twitter/list-tweets.test.js)
- [clis/twitter/search.js](clis/twitter/search.js)
- [clis/twitter/search.test.js](clis/twitter/search.test.js)
- [clis/twitter/shared.js](clis/twitter/shared.js)
- [clis/twitter/shared.test.js](clis/twitter/shared.test.js)
- [clis/twitter/thread.js](clis/twitter/thread.js)
- [clis/twitter/thread.test.js](clis/twitter/thread.test.js)
- [clis/twitter/timeline.js](clis/twitter/timeline.js)
- [clis/twitter/tweets.js](clis/twitter/tweets.js)
- [clis/twitter/tweets.test.js](clis/twitter/tweets.test.js)
- [clis/xiaohongshu/comments.js](clis/xiaohongshu/comments.js)
- [clis/xiaohongshu/comments.test.js](clis/xiaohongshu/comments.test.js)
- [clis/xiaohongshu/download.js](clis/xiaohongshu/download.js)
- [clis/xiaohongshu/download.test.js](clis/xiaohongshu/download.test.js)
- [clis/xiaohongshu/feed.test.js](clis/xiaohongshu/feed.test.js)
- [clis/xiaohongshu/note-helpers.js](clis/xiaohongshu/note-helpers.js)
- [clis/xiaohongshu/note.js](clis/xiaohongshu/note.js)
- [clis/xiaohongshu/note.test.js](clis/xiaohongshu/note.test.js)
- [clis/xiaohongshu/risk-control.js](clis/xiaohongshu/risk-control.js)
- [clis/xiaohongshu/risk-control.test.js](clis/xiaohongshu/risk-control.test.js)
- [docs/adapters/browser/douyin.md](docs/adapters/browser/douyin.md)
- [docs/adapters/browser/rednote.md](docs/adapters/browser/rednote.md)
- [src/browser/stealth.test.ts](src/browser/stealth.test.ts)
- [src/browser/stealth.ts](src/browser/stealth.ts)
- [src/interceptor.ts](src/interceptor.ts)
- [src/pipeline/steps/browser.ts](src/pipeline/steps/browser.ts)
- [src/pipeline/steps/fetch.test.ts](src/pipeline/steps/fetch.test.ts)
- [src/pipeline/steps/fetch.ts](src/pipeline/steps/fetch.ts)
- [src/pipeline/steps/transform.ts](src/pipeline/steps/transform.ts)
- [src/pipeline/template.test.ts](src/pipeline/template.test.ts)
- [src/pipeline/template.ts](src/pipeline/template.ts)
- [src/pipeline/transform.test.ts](src/pipeline/transform.test.ts)
- [src/utils.test.ts](src/utils.test.ts)
- [src/utils.ts](src/utils.ts)

</details>



This page details advanced adapter development patterns for complex scraping and automation scenarios. Topics include XHR/network interception, framework state manager tapping (Pinia/Vuex), in-browser authenticated fetch (such as Douyin's `browser-fetch` and Twitter's GraphQL queryId resolution), cryptographic request signing, auto-pagination with resume files and JSONL archiving, stealth anti-detection, and site-specific risk-control handling.

---

## 1. XHR/Network Interception Pattern

Interception allows adapters to capture network responses from requests initiated by the target website's own JavaScript. This bypasses the need to reverse-engineer complex request signing, dynamic headers, or proprietary anti-bot measures by leveraging the browser's native execution context.

### Core Mechanism

The interception pipeline operates through specific execution stages:
1.  **Installation**: The `stepIntercept` function invokes `page.installInterceptor(capturePattern)` [src/pipeline/steps/intercept.ts:15-30]().
2.  **Trigger**: Navigation, clicking, or scrolling actions are executed to stimulate network traffic [src/pipeline/steps/intercept.ts:33-44]().
3.  **Capture**: The browser bridge patches `window.fetch` and `XMLHttpRequest` to clone responses matching the filter pattern [src/interceptor.ts:58-119]().
4.  **Retrieval**: The CLI retrieves captured JSON payloads via `page.getInterceptedRequests()` [src/pipeline/steps/intercept.ts:50]().

To evade detection, OpenCLI applies `generateStealthJs()` to mask automation fingerprints, ensuring intercepted functions mimic native browser environments [src/browser/stealth.ts:22-158]().

**Diagram: Interceptor Injection and Data Flow**

```mermaid
sequenceDiagram
    participant Executor as "pipeline/executor.ts"
    participant StepIntercept as "stepIntercept"
    participant IPage as "IPage"
    participant Browser as "ChromeContext"
    participant API as "BackendAPI"

    Executor->>StepIntercept: "execute(params)"
    StepIntercept->>IPage: "installInterceptor('*/api/v1/list*')"
    IPage->>Browser: "Inject patch via generateInterceptorJs()"
    StepIntercept->>IPage: "click('@load-button')"
    IPage->>Browser: "Dispatch DOM click"
    Browser->>API: "XHR/Fetch Request"
    API-->>Browser: "JSON Response"
    Note over Browser: "stealth.ts hides interception"
    StepIntercept->>IPage: "getInterceptedRequests()"
    IPage->>Browser: "Fetch window.__opencli_intercepted"
    Browser-->>StepIntercept: "Array of responses"
    StepIntercept-->>Executor: "Data result"
```
Sources: [src/pipeline/steps/intercept.ts:15-67](), [src/interceptor.ts:58-119](), [src/browser/stealth.ts:22-158]()

---

## 2. Framework State Tapping (Pinia/Vuex)

Modern single-page applications (SPAs) store application data directly in global state managers. Rather than triggering redundant network requests, OpenCLI utilizes `stepTap` to directly inspect and manipulate application state.

### Implementation Pattern

The `stepTap` handler executes an IIFE in the browser context that:
1.  **Locates the Root App**: Queries the Vue application instance via `document.querySelector('#app').__vue_app__` [src/pipeline/steps/tap.ts:74-77]().
2.  **Resolves the Store**: Accesses `$pinia` for Pinia stores or `$store` for Vuex instances [src/pipeline/steps/tap.ts:77-88]().
3.  **Executes Actions**: Dispatches actions or reads state properties directly [src/pipeline/steps/tap.ts:98]().
4.  **Returns Data**: Extracts structured records into the pipeline context [src/pipeline/steps/tap.ts:101-103]().

Sources: [src/pipeline/steps/tap.ts:27-116](), [src/interceptor.ts:143-184]()

---

## 3. In-Browser Authenticated Fetch & GraphQL Resolution

Complex platforms like Twitter/X and Douyin rely heavily on GraphQL endpoints or proprietary authenticated fetch wrappers that require live session cookies and dynamic query identifiers.

### Twitter GraphQL QueryId Resolution
Twitter's `queryId` parameters rotate frequently. Adapters such as `clis/twitter/list-tweets.js` and `clis/twitter/shared.js` employ `resolveTwitterOperationMetadata` to dynamically parse active script bundles for current IDs [clis/twitter/list-tweets.js:142-150](), [clis/twitter/shared.js:75-99](). These are combined with feature flags to construct valid API queries [clis/twitter/tweets.js:121-131]().

### Douyin Browser-Fetch Pattern
Similarly, Douyin utilizes encapsulated request helpers under `clis/douyin/_shared/browser-fetch.js` that execute authenticated `fetch` calls directly within the browser context, preserving local signature headers and cookies.

Sources: [clis/twitter/shared.js:75-99](), [clis/twitter/list-tweets.js:142-150](), [clis/twitter/tweets.js:121-131](), [clis/douyin/_shared/browser-fetch.js:1-50]()

---

## 4. Cryptographic and Signed Requests (WBI Signing)

Platforms such as Bilibili require cryptographic query parameter signing (Web-side Business Interface / WBI signing) to prevent unauthorized API access.

### Implementation Details
Rather than reimplementing proprietary signing algorithms in Node.js, OpenCLI executes signing procedures within the browser context where the host application's crypto keys and functions are already resident:
1.  **Page Navigation**: Navigates to target views to load client-side scripts [clis/bilibili/video.js:100]().
2.  **Key Extraction**: Extracts dynamic WBI keys from the `window` environment [clis/bilibili/video.js:102-110]().
3.  **URL Construction**: Invokes internal signing functions via `page.evaluate()` [clis/bilibili/video.js:112-120]().
4.  **Execution**: Performs the authenticated fetch call [clis/bilibili/video.js:122-126]().

**Diagram: Bilibili WBI Signing Flow**

```mermaid
sequenceDiagram
    participant CLI as "Adapter (video.js)"
    participant Browser as "ChromeContext"
    participant API as "BilibiliAPI"

    CLI->>Browser: "page.goto('bilibili.com/...')"
    Browser->>Browser: "Load WBI script routines"
    CLI->>Browser: "page.evaluate('extractWbiKeys()')"
    Browser-->>CLI: "Return img_key and sub_key"
    CLI->>Browser: "page.evaluate('buildSignedUrl()')"
    Browser-->>CLI: "Return signed request URL"
    CLI->>Browser: "page.evaluate('fetch(signedUrl)')"
    Browser->>API: "Signed HTTP Request"
    API-->>Browser: "JSON Response"
    Browser-->>CLI: "Extracted Data"
```
Sources: [clis/bilibili/video.js:100-126]()

---

## 5. Auto-Pagination with Resume Files and JSONL Archive State

For large-scale data extraction (such as Twitter likes, bookmarks, or user timelines), adapters implement robust cursor-based pagination with state checkpointing.

### Cursor Pagination and Resume Files
Adapters such as `clis/twitter/likes.js` and `clis/twitter/bookmarks.js` track pagination cursors across requests up to `MAX_PAGINATION_PAGES` [clis/twitter/likes.js:49-63](), [clis/twitter/bookmarks.js:37-47](). Using helpers from `clis/twitter/archive.js`, they support writing incremental rows to JSONL files and resume state files, allowing interrupted extraction jobs to resume safely [clis/twitter/likes.js:124-144](), [clis/twitter/bookmarks.js:109-140](), [clis/twitter/archive.js:1-60]().

Sources: [clis/twitter/likes.js:49-144](), [clis/twitter/bookmarks.js:37-140](), [clis/twitter/archive.js:1-60]()

---

## 6. Stealth, Human-Delay Anti-Detection, and Risk-Control Handling

Anti-bot systems monitor timing patterns, browser fingerprints, and abrupt error responses.

### Anti-Detection Strategies
*   **Stealth Patches**: `src/browser/stealth.ts` modifies browser globals (e.g., `navigator.webdriver`) to prevent bot identification [src/browser/stealth.ts:22-47]().
*   **Human-Like Delays**: Adapters incorporate random or configured delays (`page.wait`) between paginated requests to remain under rate-limit thresholds [clis/twitter/tweets.js:123-133]().
*   **Risk-Control Handling**: Sites like Xiaohongshu employ specialized risk-control detection routines (`clis/xiaohongshu/risk-control.js` and `assertCommentsLoaded` in `clis/xiaohongshu/comments.js`) to verify whether a comment list or detail view was successfully rendered or blocked by a verification wall [clis/xiaohongshu/risk-control.js:1-50](), [clis/xiaohongshu/comments.js:107-120]().

Sources: [src/browser/stealth.ts:22-47](), [clis/twitter/tweets.js:123-133](), [clis/xiaohongshu/risk-control.js:1-50](), [clis/xiaohongshu/comments.js:107-120]()

---

# Page: Downloads and Content Extraction

# Downloads and Content Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/36kr/article.js](clis/36kr/article.js)
- [clis/web/read.js](clis/web/read.js)
- [clis/web/read.test.js](clis/web/read.test.js)
- [clis/weixin/download.js](clis/weixin/download.js)
- [clis/weixin/download.test.js](clis/weixin/download.test.js)
- [clis/wikipedia/trending.js](clis/wikipedia/trending.js)
- [clis/xiaoyuzhou/auth.js](clis/xiaoyuzhou/auth.js)
- [clis/xiaoyuzhou/auth.test.js](clis/xiaoyuzhou/auth.test.js)
- [clis/xiaoyuzhou/download.js](clis/xiaoyuzhou/download.js)
- [clis/xiaoyuzhou/download.test.js](clis/xiaoyuzhou/download.test.js)
- [clis/xiaoyuzhou/history.js](clis/xiaoyuzhou/history.js)
- [clis/xiaoyuzhou/history.test.js](clis/xiaoyuzhou/history.test.js)
- [clis/xiaoyuzhou/transcript.js](clis/xiaoyuzhou/transcript.js)
- [docs/adapters/browser/jd.md](docs/adapters/browser/jd.md)
- [docs/adapters/browser/web.md](docs/adapters/browser/web.md)
- [docs/adapters/browser/xiaoyuzhou.md](docs/adapters/browser/xiaoyuzhou.md)
- [docs/advanced/download.md](docs/advanced/download.md)
- [src/browser/__fixtures__/article-extract/deno-v2.html](src/browser/__fixtures__/article-extract/deno-v2.html)
- [src/browser/__fixtures__/article-extract/openai-cookbook-readme.txt](src/browser/__fixtures__/article-extract/openai-cookbook-readme.txt)
- [src/browser/__fixtures__/article-extract/wikipedia-markdown.html](src/browser/__fixtures__/article-extract/wikipedia-markdown.html)
- [src/browser/article-extract.e2e.test.ts](src/browser/article-extract.e2e.test.ts)
- [src/browser/article-extract.test.ts](src/browser/article-extract.test.ts)
- [src/browser/article-extract.ts](src/browser/article-extract.ts)
- [src/browser/extract.test.ts](src/browser/extract.test.ts)
- [src/browser/extract.ts](src/browser/extract.ts)
- [src/download/index.test.ts](src/download/index.test.ts)
- [src/download/index.ts](src/download/index.ts)
- [src/node-network.test.ts](src/node-network.test.ts)
- [src/node-network.ts](src/node-network.ts)
- [src/package-paths.ts](src/package-paths.ts)
- [src/pipeline/steps/download.ts](src/pipeline/steps/download.ts)
- [src/types/turndown-plugin-gfm.d.ts](src/types/turndown-plugin-gfm.d.ts)
- [src/validate.test.ts](src/validate.test.ts)
- [src/validate.ts](src/validate.ts)
- [src/verify.ts](src/verify.ts)

</details>



The downloads and content extraction subsystem (`src/download/` and related browser channels) provides robust file downloading, yt-dlp video acquisition, cookie forwarding, DOM-aware article extraction, and HTML-to-Markdown conversion across OpenCLI [src/download/index.ts:1-3](), [src/browser/extract.ts:1-18]().

---

## 1. The `src/download` Subsystem Architecture

The core download engine in `src/download/index.ts` handles direct HTTP downloads with progress tracking, cookie serialization to Netscape format for subprocesses, content type detection, and host-boundary checks for video platform routing [src/download/index.ts:1-110]().

```mermaid
graph TD
    A["User Command or Pipeline"] --> B["requiresYtdlp(url)<br/>[src/download/index.ts:106-110]"]
    B -- "Video Host Match" --> C["ytdlpDownload()<br/>[src/download/index.ts:38-44]"]
    B -- "Standard File/URL" --> D["httpDownload()<br/>[src/download/index.ts:115-120]"]
    D --> E["fetchWithNodeNetwork()<br/>[src/download/index.ts:147-151]"]
    E --> F["Transform Progress Stream<br/>[src/download/index.ts:186-192]"]
    F --> G["Atomic Rename from .tmp<br/>[src/download/index.ts:201]()"]

    subCode["Code Entities: src/download/index.ts"]
```
*Figure 1: Download Routing and HTTP Execution Engine bridging request initiation to file storage.*

### Key Functions and Data Flow
- **`isVideoPlatformUrl(url)`**: Parses hostnames safely with exact-host or subdomain boundary checks (`youtube.com`, `bilibili.com`, `twitter.com`, `x.com`, `tiktok.com`, `vimeo.com`, `twitch.tv`) to prevent substring misclassifications [src/download/index.ts:57-80]().
- **`detectContentType(url, contentType)`**: Classifies downloads into `'image'`, `'video'`, `'document'`, or `'binary'` based on response MIME headers or file extensions [src/download/index.ts:89-103]().
- **`httpDownload()`**: Performs robust HTTP fetching using `fetchWithNodeNetwork`, supporting manual redirect tracking, cookie injection, timeout management via `AbortController`, and atomic file commits by writing to a `.tmp` file before renaming [src/download/index.ts:115-201]().

Sources: `[src/download/index.ts:1-202]()`, `[src/download/index.test.ts:1-164]()`

---

## 2. Pipeline Download Step Implementation

Declarative YAML pipelines invoke file downloading via `stepDownload` defined in `src/pipeline/steps/download.ts` [src/pipeline/steps/download.ts:1-30]()].

```mermaid
graph TD
    A["stepDownload()<br/>[src/pipeline/steps/download.ts:118-123]"] --> B["Render Output Directory<br/>[src/pipeline/steps/download.ts:143-144]"]
    B --> C["Extract & Dedupe Cookies<br/>[src/pipeline/steps/download.ts:44-85]"]
    C --> D["Export Netscape Cookies<br/>[src/download/index.ts:141-147]"]
    D --> E["mapConcurrent()<br/>[src/pipeline/steps/download.ts:197]()"]
    E --> F["DownloadProgressTracker<br/>[src/download/progress.ts]"]

    subCode["Code Entities: src/pipeline/steps/download.ts"]
```
*Figure 2: Pipeline Download Step processing sequence with concurrent mapping and cookie forwarding.*

### Step Parameters and Execution
`stepDownload` reads parameters such as `url`, `dir`, `filename`, `concurrency`, `skip_existing`, `timeout`, `use_ytdlp`, and `type` [src/pipeline/steps/download.ts:103-141](). It evaluates template expressions (`${{ ... }}`) per item, extracts browser cookies for authenticated streams, and executes concurrent downloads via `mapConcurrent` [src/pipeline/steps/download.ts:143-197]().

Sources: `[src/pipeline/steps/download.ts:1-123]()`, `[src/pipeline/steps/download.ts:124-207]()`

---

## 3. Article Extraction and HTML-to-Markdown Conversion

The browser extraction engine in `src/browser/extract.ts` and `src/browser/article-extract.ts` extracts core content from DOM trees, removing noise (scripts, styles, navigation, footers, sidebars) and converting clean HTML to structured Markdown using Turndown [src/browser/extract.ts:1-20]().

### Content Denoising and Chunking
- **`buildExtractHtmlJs(selector)`**: Generates JavaScript expression strings executed via `page.evaluate` to clone the target element (`<main>`, `<article>`, or fallback selectors), strip noise elements (`script`, `style`, `nav`, `footer`, `aside`, `iframe`, `svg`, `form`, etc.), and purge bloat attributes (`on*`, `style`, `data-*`) [src/browser/extract.ts:33-73]().
- **`chunkMarkdown(opts)`**: Slices large Markdown documents at paragraph boundaries (`\n\n` or `\n`) within a sliding window ratio (`15%`) to preserve readability across continuation requests [src/browser/extract.ts:95-122]().
- **`runExtractFromHtml(opts)`**: Coordinates the end-to-end host-side pipeline: HTML string $\rightarrow$ `htmlToMarkdown()` $\rightarrow$ `chunkMarkdown()` $\rightarrow$ envelope structure carrying `total_chars`, `start`, `end`, and `next_start_char` [src/browser/extract.ts:146-164]().

Sources: `[src/browser/extract.ts:1-164]()`, `[src/browser/article-extract.ts:1-100]()`

---

## 4. Generic Web Reader Command (`web read`)

The built-in `web read` adapter (`clis/web/read.js`) fetches any URL in Chrome and exports it as Markdown using DOM heuristics [clis/web/read.js:1-15]().

### Heuristics and Options
1. **Content Root Discovery**: Prioritizes `<article>`, `[role="main"]`, `<main>`, and falls back to the largest text-dense block.
2. **IFrame Merging (`--frames`)**: Merges accessible same-origin iframe bodies (`same-origin`, `all-same-origin`, or `none`) into the extracted HTML [clis/web/read.js:33-37]().
3. **Wait-For & Network Idle (`--wait-for`, `--wait-until`)**: Polls across document and same-origin iframe scopes for CSS selectors and tracks network quiet states [clis/web/read.js:93-142]().
4. **Diagnostics (`--diagnose`)**: Captures XHR/fetch traffic and logs structural frames and empty containers to `stderr` [clis/web/read.js:76-104](), [docs/adapters/browser/web.md:34-47]().

Sources: `[clis/web/read.js:1-142]()`, `[clis/web/read.test.js:1-100]()`, `[docs/adapters/browser/web.md:1-52]()`

---

## 5. Platform-Specific Download Adapters

OpenCLI provides dedicated adapter commands for downloading media and content across supported platforms:

| Platform | Command / Action | Key Options / Requirements |
|----------|------------------|----------------------------|
| **Bilibili** | `opencli bilibili download` | Requires `yt-dlp` installed; supports `--bvid`, `--quality` [docs/advanced/download.md:10,36-38]() |
| **Zhihu** | `opencli zhihu download` | Exports articles to Markdown; supports `--download-images` [docs/advanced/download.md:14,55-60]() |
| **Xiaoyuzhou** | `opencli xiaoyuzhou download` / `transcript` | Requires local credentials in `~/.opencli/xiaoyuzhou.json` [docs/advanced/download.md:13,49-53]() |
| **Instagram** | `opencli instagram download` | Downloads media items from user profiles or posts [docs/advanced/download.md:7-16]() |
| **Weixin** | `opencli weixin download` | Exports WeChat Official Account articles to Markdown [docs/advanced/download.md:15,61-62]() |
| **Pixiv** | `opencli pixiv download` | Downloads illustrations and mangas via authenticated session |

Sources: `[docs/advanced/download.md:1-68]`, `[docs/adapters/browser/xiaoyuzhou.md:1-68]()`

---

# Page: Coding Conventions and Audits

# Coding Conventions and Audits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/linux-do/topic-content.test.js](clis/linux-do/topic-content.test.js)
- [clis/uiverse/_shared.js](clis/uiverse/_shared.js)
- [clis/uiverse/_shared.test.js](clis/uiverse/_shared.test.js)
- [clis/uiverse/code.js](clis/uiverse/code.js)
- [clis/uiverse/preview.js](clis/uiverse/preview.js)
- [docs/conventions/convention-audit.md](docs/conventions/convention-audit.md)
- [scripts/check-doc-coverage.sh](scripts/check-doc-coverage.sh)
- [scripts/check-silent-column-drop.mjs](scripts/check-silent-column-drop.mjs)
- [scripts/check-typed-error-lint.mjs](scripts/check-typed-error-lint.mjs)
- [scripts/fetch-adapters.js](scripts/fetch-adapters.js)
- [scripts/silent-column-drop-baseline.json](scripts/silent-column-drop-baseline.json)
- [scripts/typed-error-lint-baseline.json](scripts/typed-error-lint-baseline.json)
- [src/browser/bridge-readiness.test.ts](src/browser/bridge-readiness.test.ts)
- [src/browser/bridge-readiness.ts](src/browser/bridge-readiness.ts)
- [src/browser/daemon-lifecycle.ts](src/browser/daemon-lifecycle.ts)
- [src/browser/daemon-transport.ts](src/browser/daemon-transport.ts)
- [src/browser/errors.test.ts](src/browser/errors.test.ts)
- [src/browser/errors.ts](src/browser/errors.ts)
- [src/convention-audit.test.ts](src/convention-audit.test.ts)
- [src/convention-audit.ts](src/convention-audit.ts)

</details>



## Purpose and Scope

This page documents the repository-wide coding conventions enforced across OpenCLI. To maintain strict agent-stable contracts, consistent metadata, and robust error handling across over 170 site adapters, OpenCLI implements an automated static convention audit tool [`src/convention-audit.ts:1-188`](), CI baseline gates [docs/conventions/convention-audit.md:41-58](), documentation coverage checks [scripts/check-doc-coverage.sh:1-72](), and supporting maintenance scripts [scripts/fetch-adapters.js:1-35]().

---

## The Convention Audit Engine (`src/convention-audit.ts`)

The core auditing framework is implemented in [`src/convention-audit.ts:1-188`](). It parses the generated command manifest (`cli-manifest.json`), iterates over registered commands matching specified filters (`site` or `target`), checks access metadata and column schemas, and performs Abstract Syntax Tree / text-based linting on adapter source files.

The audit report aggregates findings into `ConventionCategory` buckets categorized by `ConventionRuleId` [`src/convention-audit.ts:4-11`]():

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      CLI["cli-manifest.json"] -->| "Parsed by" | AuditEngine["runConventionAudit()"]
      AuditEngine -->| "Validates Metadata" | AccessCheck["Missing Access Metadata Rule"]
      AuditEngine -->| "Inspects Columns" | ColumnCheck["camelCase-in-columns Rule"]
      AuditEngine -->| "Reads Source Files" | SourceParser["readSource()"]
      SourceParser -->| "Lints Pipeline & JS" | RuleEvaluator["auditColumnDrop() & auditTypedErrorPatterns()"]
      RuleEvaluator -->| "Outputs Report" | Report["ConventionAuditReport"]
    end
```
*Sources: [src/convention-audit.ts:1-188](), [src/convention-audit.test.ts:29-100]()*

---

## Enforced Rules Catalog

OpenCLI enforces seven primary rules during static analysis [`src/convention-audit.ts:4-11`]():

1. **`silent-column-drop`**: Detects when source rows emit top-level object keys that are absent from the adapter's declared `columns` schema [docs/conventions/convention-audit.md:29]().
2. **`camelCase-in-columns`**: Enforces that output columns use stable `snake_case` keys rather than `camelCase` to ensure agent stability [docs/conventions/convention-audit.md:30](), [src/convention-audit.ts:148-157]().
3. **`missing-access-metadata`**: Requires every adapter command to explicitly declare its access level (`access: 'read' | 'write'`) [docs/conventions/convention-audit.md:31](), [src/convention-audit.ts:140-146]().
4. **`silent-clamp`**: Flags silent parameter clamping such as `Math.min(...limit...)` that modifies user inputs instead of throwing a structured `ArgumentError` [docs/conventions/convention-audit.md:32](), [scripts/typed-error-lint-baseline.json:1-10]().
5. **`silent-empty-fallback`**: Flags broad catch blocks or fallbacks (e.g., `return []`) that hide fetch or parsing failures from automated agents [docs/conventions/convention-audit.md:33]().
6. **`silent-sentinel`**: Flags fallbacks like `?? 'unknown'` or `|| 'N/A'` that convert missing data into synthetic/fake values [docs/conventions/convention-audit.md:34]().
7. **`write-without-delete-pair`**: Enforces that write operations (`like`, `save`, `follow`, `create`, `post`) have a corresponding undo/delete counterpart command when supported by the target site [docs/conventions/convention-audit.md:35](), [src/convention-audit.ts:80-126]().

*Sources: [src/convention-audit.ts:4-126](), [docs/conventions/convention-audit.md:25-36]()*

---

## Baseline Gates and Incremental Enforcement

To allow the repository to adopt strict invariants without breaking existing codebases immediately, lint checks for `silent-column-drop` and typed-error patterns (`silent-clamp`, `silent-empty-fallback`, `silent-sentinel`) operate against JSON baseline files [docs/conventions/convention-audit.md:41-58]().

```mermaid
graph TD
    subgraph "Baseline Enforcement Flow"
      GitCommit["Code Change / PR"] --> RunCheck["npm run check:silent-column-drop"]
      RunCheck --> Script["node scripts/check-silent-column-drop.mjs"]
      Script --> Compare["Compare Current Violations vs Baseline"]
      Compare -->| "New Violations > Baseline" | Fail["Exit 1 (Fail CI Gate)"]
      Compare -->| "Violations <= Baseline" | Pass["Exit 0 (Pass CI Gate)"]
      Baseline["scripts/silent-column-drop-baseline.json"] -.-> Compare
    end
```
*Sources: [docs/conventions/convention-audit.md:41-72](), [scripts/silent-column-drop-baseline.json:1-35](), [scripts/typed-error-lint-baseline.json:1-20]()*

When sweeping and fixing violations, engineers can update the baselines using command flags [docs/conventions/convention-audit.md:60-72]():

```bash
npm run build
node scripts/check-silent-column-drop.mjs --update-baseline
node scripts/check-typed-error-lint.mjs --update-baseline
```
*Sources: [docs/conventions/convention-audit.md:60-72]()*

---

## Documentation Coverage Enforcement

Documentation coverage is automatically verified by shell automation in `scripts/check-doc-coverage.sh` [scripts/check-doc-coverage.sh:1-72](). This script ensures that every website adapter directory under `clis/` possesses a corresponding markdown file under `docs/adapters/browser/<adapter_name>.md` [scripts/check-doc-coverage.sh:22-51]().

```bash
bash scripts/check-doc-coverage.sh          # report only
bash scripts/check-doc-coverage.sh --strict  # exit 1 on missing docs
```
*Sources: [scripts/check-doc-coverage.sh:1-17]()*

---

## Tooling Scripts Reference

The repository maintains several maintenance and check scripts under `scripts/`:

| Script Path | Purpose |
| :--- | :--- |
| `scripts/fetch-adapters.js` | Sparse adapter synchronization and cleanup of stale overrides in `~/.opencli/clis/` [scripts/fetch-adapters.js:1-35](). |
| `scripts/check-doc-coverage.sh` | Verifies adapter documentation coverage across `docs/adapters/browser/` [scripts/check-doc-coverage.sh:1-51](). |
| `scripts/check-silent-column-drop.mjs` | Evaluates silent column drop violations against `scripts/silent-column-drop-baseline.json` [docs/conventions/convention-audit.md:41-45](). |
| `scripts/check-typed-error-lint.mjs` | Evaluates silent clamp, sentinel, and empty fallback rules against `scripts/typed-error-lint-baseline.json` [docs/conventions/convention-audit.md:47-54](). |

*Sources: [scripts/fetch-adapters.js:1-35](), [scripts/check-doc-coverage.sh:1-51](), [docs/conventions/convention-audit.md:41-58]()*

---

# Page: Architecture Deep Dive

# Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [extension/dist/background.js](extension/dist/background.js)
- [extension/src/background.test.ts](extension/src/background.test.ts)
- [extension/src/background.ts](extension/src/background.ts)
- [extension/src/cdp.test.ts](extension/src/cdp.test.ts)
- [extension/src/cdp.ts](extension/src/cdp.ts)
- [extension/src/protocol.ts](extension/src/protocol.ts)
- [src/browser/cdp.test.ts](src/browser/cdp.test.ts)
- [src/browser/cdp.ts](src/browser/cdp.ts)
- [src/browser/daemon-client.ts](src/browser/daemon-client.ts)
- [src/browser/page.test.ts](src/browser/page.test.ts)
- [src/browser/page.ts](src/browser/page.ts)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)
- [src/types.ts](src/types.ts)

</details>



This page serves as a high-level architectural guide for contributors and advanced users working with OpenCLI. It outlines the internal subsystems, command execution lifecycles, browser transport mechanisms, pipeline engines, build systems, and observability layers. 

For detailed technical implementations, refer to the child pages linked throughout this document.

Sources: [src/main.ts:1-40](), [src/registry.ts:1-30]()

---

## 1. System Architecture Overview

OpenCLI maps web applications to a unified command-line interface through a three-tier architecture: the CLI runner process, the local daemon bridge, and the Chrome Extension background service worker communicating via Chrome Debugger Protocol (CDP).

### Architecture Mapping: Natural Language to Code Entities

The following diagram associates high-level system concepts with their exact code entities and entry points in the repository:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["CLI Entrypoint"]
        CommandRegistry["Command Registry"]
        BrowserSession["Browser Session"]
        BrowserBridgeExtension["Chrome Extension"]
    end

    subgraph "CodeEntitySpace"
        MainScript["src/main.ts"]
        RegistryMap["src/registry.ts"]
        DaemonClient["src/browser/daemon-client.ts"]
        ExtensionBackground["extension/src/background.ts"]
    end

    CLI --> MainScript
    CommandRegistry --> RegistryMap
    BrowserSession --> DaemonClient
    BrowserBridgeExtension --> ExtensionBackground
```

Sources: [src/main.ts:1-154](), [src/registry.ts:1-50](), [src/browser/daemon-client.ts:1-30](), [extension/src/background.ts:1-25]()

---

## 2. Command Execution Flow

When a user executes `opencli <site> <cmd>`, execution passes through `src/main.ts` where ultra-fast paths (such as version flags or shell completions) bypass full initialization [src/main.ts:34-91](). Standard commands trigger `discoverClis()`, loading either from the pre-compiled `cli-manifest.json` fast path or scanning `clis/` dynamically [src/discovery.ts:95-116](). Arguments are subsequently coerced and validated via `coerceAndValidateArgs` in `src/execution.ts` before capability routing and module import [src/execution.ts:53-97]().

For details, see [Command Execution Flow](#6.1).

Sources: [src/main.ts:34-91](), [src/discovery.ts:95-116](), [src/execution.ts:53-97]()

---

## 3. Browser Integration Implementation

OpenCLI abstracts browser automation via an `IPage` interface implemented by both the daemon-backed `Page` class (`src/browser/page.ts`) and the direct `CDPBridge` (`src/browser/cdp.ts`) [src/browser/page.ts:43](), [src/browser/cdp.ts:52](). The local daemon runs an HTTP and WebSocket server on `localhost:19825`, handling session leases, timeouts, and multi-profile context routing. The Chrome extension (`extension/src/background.ts`) listens via WebSocket and issues `chrome.debugger` commands [extension/src/background.ts:1-16]().

### Browser Subsystem Mapping: Concepts to Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        BrowserAbstraction["Browser Page IPage"]
        LocalDaemon["Local Daemon Server"]
        ExtensionWorker["Extension Service Worker"]
    end

    subgraph "CodeEntitySpace"
        PageClass["src/browser/page.ts"]
        DaemonClient["src/browser/daemon-client.ts"]
        BackgroundScript["extension/src/background.ts"]
    end

    BrowserAbstraction --> PageClass
    LocalDaemon --> DaemonClient
    ExtensionWorker --> BackgroundScript
```

For details, see [Browser Integration Implementation](#6.2).

Sources: [src/browser/page.ts:42-58](), [src/browser/daemon-client.ts:1-25](), [extension/src/background.ts:1-20]()

---

## 4. Pipeline Execution Engine

Declarative adapters and pipeline workflows are processed by the modular execution engine located in `src/pipeline/`. The engine manages step registry lookups, context propagation across step boundaries, template rendering hooks, and request interception. Capability routing dynamically determines whether an operation executes in a browser instance or via node-network requests.

For details, see [Pipeline Execution Engine](#6.3).

Sources: [src/execution.ts:28-35]()

---

## 5. Build System and Release

The build system compiles TypeScript modules, generates performance manifests (`cli-manifest.json`) via `src/build-manifest.ts`, and configures package exports and postinstall shims [src/build-manifest.ts:1-23](). Automated release pipelines and CI checks are governed by GitHub Actions workflows covering compilation, extension packaging, and security audits.

For details, see [Build System and Release](#6.4).

Sources: [src/build-manifest.ts:1-40](), [src/discovery.ts:51-83]()

---

## 6. AutoResearch Engine

The AutoResearch engine provides autonomous self-improvement loops for adapters. It utilizes task definition files, evaluation runners (`eval-*`), and save adapters to measure command success rates and iteratively patch broken scraper logic when target website structures evolve.

For details, see [AutoResearch Engine](#6.5).

Sources: [src/execution.ts:37-39]()

---

## 7. Observation and Tracing System

The observation subsystem (`src/observation/`) captures telemetry streams including actions, network requests, console logs, screenshots, and error envelopes. It maintains a ring buffer for active sessions and supports exporting structured trace artifacts for diagnostics and error reporting.

For details, see [Observation and Tracing System](#6.6).

Sources: [src/execution.ts:37-39]()

---

## Related Child Pages
- [Command Execution Flow](#6.1)
- [Browser Integration Implementation](#6.2)
- [Pipeline Execution Engine](#6.3)
- [Build System and Release](#6.4)
- [AutoResearch Engine](#6.5)
- [Observation and Tracing System](#6.6)

---

# Page: Command Execution Flow

# Command Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/capabilityRouting.test.ts](src/capabilityRouting.test.ts)
- [src/capabilityRouting.ts](src/capabilityRouting.ts)
- [src/cli-argv-preprocess.test.ts](src/cli-argv-preprocess.test.ts)
- [src/cli-argv-preprocess.ts](src/cli-argv-preprocess.ts)
- [src/commanderAdapter.test.ts](src/commanderAdapter.test.ts)
- [src/commanderAdapter.ts](src/commanderAdapter.ts)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/output.test.ts](src/output.test.ts)
- [src/output.ts](src/output.ts)
- [src/pipeline/executor.test.ts](src/pipeline/executor.test.ts)
- [src/pipeline/executor.ts](src/pipeline/executor.ts)
- [src/pipeline/registry.ts](src/pipeline/registry.ts)
- [src/pipeline/steps/download.test.ts](src/pipeline/steps/download.test.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)
- [tests/e2e/management.test.ts](tests/e2e/management.test.ts)

</details>



This page traces the complete execution lifecycle of an OpenCLI command, from user invocation through `src/main.ts` fast paths, argument preprocessing, manifest-based or filesystem discovery, Commander subcommand registration, argument coercion, capability routing, session/slot admission, timeout enforcement, lazy module import, and final rendering.

---

## 1. Fast Paths and Argv Preprocessing (`src/main.ts`)

When an `opencli` command starts, `src/main.ts` executes an ultra-fast path to bypass full discovery for high-frequency or trivial commands (such as `--version`, shell completion scripts, and cached argument completions). If none of the fast paths match, it proceeds to load discovery modules, install node networks, and register update notices.

Title: OpenCLI Main Startup Bifurcation
```mermaid
graph TB
    Start["Process Entry src/main.ts"] --> CheckFast{"Fast Path Match?"}
    CheckFast -->|"--version / -V"| PrintVersion["Print Version & Exit"]
    CheckFast -->|"completion <shell>"| PrintCompletion["Print Completion Script Fast"]
    CheckFast -->|"--get-completions"| ReadManifest["Read cli-manifest.json & Complete"]
    CheckFast -->|No Match| FullPath["Full Discovery & Execution Path"]
    
    FullPath --> Discover["discoverClis() & discoverPlugins()"]
    Discover --> Preprocess["escapeLeadingDashPositional()"]
    Preprocess --> Commander["Commander parseAsync()"]
```
Sources: [src/main.ts:34-91](), [src/main.ts:95-154]()

---

## 2. Discovery: Manifest Fast Path vs Filesystem Scan (`src/discovery.ts`)

OpenCLI supports two discovery modes to populate the command registry in `registry.ts`:
1. **Manifest Fast Path**: If a pre-compiled `cli-manifest.json` exists in the CLI directory, `loadFromManifest()` registers all commands instantly as lazy stubs (`_lazy: true`, `_modulePath`) without parsing or importing individual adapter files upfront.
2. **Filesystem Scan (Fallback)**: During development or when the manifest is absent, `discoverClisFromFs()` scans directories for TypeScript/JavaScript adapter files.

Title: Discovery Flow and Lazy Stub Registration
```mermaid
graph TB
    Invoke["discoverClis(dir)"] --> HasManifest{"cli-manifest.json exists?"}
    HasManifest -->|Yes| LoadManifest["loadFromManifest()"]
    LoadManifest --> RegisterStubs["registerCommand(InternalCliCommand)"]
    RegisterStubs --> LazyFlag["Set _lazy: true & _modulePath"]
    
    HasManifest -->|No| ScanFS["discoverClisFromFs()"]
    ScanFS --> ImportFiles["Import JS/TS Adapter Modules"]
    ImportFiles --> RegisterDirect["registerCommand(CliCommand)"]
```
Sources: [src/discovery.ts:100-116](), [src/discovery.ts:122-161]()

---

## 3. Commander Registration and Options (`src/commanderAdapter.ts`)

Once commands are registered in the global registry, `src/commanderAdapter.ts` bridges them into Commander.js subcommands. It configures positional arguments, named flags, and global options (`--format`, `--trace`, `--verbose`, `--window`, `--site-session`, `--keep-tab`).

Title: Bridging Registry to Commander Subcommands
```mermaid
graph TB
    GetReg["getRegistry()"] --> Loop["For each CliCommand"]
    Loop --> CreateSub["siteCmd.command(cmd.name)"]
    CreateSub --> PosArgs["Register Positional Arguments"]
    CreateSub --> OptArgs["Register Named Options & Globals"]
    OptArgs --> ActionHandler["subCmd.action(async (...actionArgs) => { ... })"]
    ActionHandler --> Execute["executeCommand()"]
```
Sources: [src/commanderAdapter.ts:34-75](), [src/commanderAdapter.ts:76-119]()

Sources: [src/commanderAdapter.ts:34-119]()

---

## 4. Argument Coercion and Validation (`src/execution.ts`)

Inside the Commander action handler, raw arguments are collected into `rawKwargs`, processed by `prepareCommandArgs`, and passed to `executeCommand()`. Here, `coerceAndValidateArgs()` strictly enforces types, boundaries, required flags, and choices.

| Argument Type | Coercion & Validation Rule | File Reference |
|---------------|----------------------------|----------------|
| `int` / `number` | Converts via `Number(val)` and validates finiteness/integer constraints | [src/execution.ts:67-75]() |
| `boolean` / `bool` | Normalizes string representations (`true`, `1`, `false`, `0`) to real booleans | [src/execution.ts:76-85]() |
| `choices` | Checks that coerced values match allowed `argDef.choices` | [src/execution.ts:87-92]() |
| `required` | Throws `ArgumentError` if the value is missing or null | [src/execution.ts:59-64]() |

Sources: [src/execution.ts:53-98]()

---

## 5. Capability Routing, Session & Slot Admission (`src/execution.ts`, `src/capabilityRouting.ts`, `src/site-slots.ts`)

After validating arguments, `executeCommand()` determines whether the command requires a browser session using `shouldUseBrowserSession()`. If required, it acquires a site slot via `acquireSiteSlot()` and establishes a browser session via `browserSession()` from `src/runtime.ts`.

Title: Session and Slot Admission Flow
```mermaid
graph TB
    Exec["executeCommand(cmd, kwargs)"] --> CheckCap{"shouldUseBrowserSession(cmd)?"}
    CheckCap -->|No| RunNonBrowser["Run Non-Browser Command / Pipeline"]
    CheckCap -->|Yes| AcquireSlot["acquireSiteSlot(cmd.site)"]
    AcquireSlot --> ConnectBrowser["browserSession(BrowserFactory, fn, opts)"]
    ConnectBrowser --> PreNav["resolvePreNav(cmd)"]
    PreNav --> RunCommand["runCommand(page, cmd, kwargs)"]
    RunCommand --> Release["Release Site Session Lease / Slot"]
```
Sources: [src/execution.ts:155-210](), [src/capabilityRouting.ts:1-25](), [src/site-slots.ts:1-50]()

Sources: [src/execution.ts:155-210](), [src/capabilityRouting.ts](), [src/site-slots.ts]()

---

## 6. Timeouts and Ceiling Enforcement (`src/execution.ts`, `src/runtime.ts`)

OpenCLI enforces strict time bounds on command execution. For both browser and non-browser commands, any user-supplied `--timeout` argument (or adapter default) acts as a ceiling. A padding (typically 30 seconds for adapter completion) is added, and `runWithTimeout()` wraps the execution promise, throwing a `TimeoutError` if exceeded.

Sources: [src/execution.ts:1-50](), [src/runtime.ts:23-52](), [src/errors.ts:1-40]()

---

## 7. Lazy Module Import and Execution (`src/execution.ts`)

For commands loaded via the manifest fast path, `runCommand()` checks if the module is marked with `_internal._lazy`. If so, it dynamically imports the module path (with hot-reload timestamp invalidation support for user adapters in `~/.opencli/clis/`), re-fetches the updated registry entry, and executes either `func(page, kwargs)` or `executePipeline()`.

Title: Lazy Module Import and Execution Dispatch
```mermaid
graph TB
    RunCmd["runCommand(cmd, page, kwargs)"] --> CheckLazy{"cmd._lazy && cmd._modulePath?"}
    CheckLazy -->|Yes| CheckMtime["Check user adapter mtime for hot-reload"]
    CheckMtime --> ImportMod["import(modulePath)"]
    ImportMod --> GetUpdated["Get updated registry command"]
    GetUpdated --> Dispatch["Execute func(page, kwargs) or executePipeline()"]
    CheckLazy -->|No| Dispatch
```
Sources: [src/execution.ts:100-153]()

Sources: [src/execution.ts:100-153]()

---

## 8. Output Formatting and Rendering (`src/output.ts`)

Once execution resolves with a data payload, control returns to `commanderAdapter.ts`, which invokes `render(result, opts)` from `src/output.ts`. The output formatter checks terminal TTY status, applies format specifications (`table`, `json`, `yaml`, `markdown`, `csv`, `plain`), and auto-downgrades to a JSON envelope (`{ok: true, data}`) when running in non-TTY environments.

Sources: [src/commanderAdapter.ts:120-138](), [src/output.ts:31-41]()

---

# Page: Browser Integration Implementation

# Browser Integration Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/uiverse/_shared.js](clis/uiverse/_shared.js)
- [clis/uiverse/_shared.test.js](clis/uiverse/_shared.test.js)
- [clis/uiverse/code.js](clis/uiverse/code.js)
- [clis/uiverse/preview.js](clis/uiverse/preview.js)
- [docs/guide/browser-bridge.md](docs/guide/browser-bridge.md)
- [docs/guide/troubleshooting.md](docs/guide/troubleshooting.md)
- [docs/zh/guide/browser-bridge.md](docs/zh/guide/browser-bridge.md)
- [extension/dist/background.js](extension/dist/background.js)
- [extension/src/background.test.ts](extension/src/background.test.ts)
- [extension/src/background.ts](extension/src/background.ts)
- [extension/src/cdp.test.ts](extension/src/cdp.test.ts)
- [extension/src/cdp.ts](extension/src/cdp.ts)
- [extension/src/protocol.ts](extension/src/protocol.ts)
- [src/browser.test.ts](src/browser.test.ts)
- [src/browser/bridge-readiness.test.ts](src/browser/bridge-readiness.test.ts)
- [src/browser/bridge-readiness.ts](src/browser/bridge-readiness.ts)
- [src/browser/bridge.ts](src/browser/bridge.ts)
- [src/browser/cdp.test.ts](src/browser/cdp.test.ts)
- [src/browser/cdp.ts](src/browser/cdp.ts)
- [src/browser/daemon-client.test.ts](src/browser/daemon-client.test.ts)
- [src/browser/daemon-client.ts](src/browser/daemon-client.ts)
- [src/browser/daemon-lifecycle.ts](src/browser/daemon-lifecycle.ts)
- [src/browser/daemon-transport.ts](src/browser/daemon-transport.ts)
- [src/browser/discover.ts](src/browser/discover.ts)
- [src/browser/errors.test.ts](src/browser/errors.test.ts)
- [src/browser/errors.ts](src/browser/errors.ts)
- [src/browser/index.ts](src/browser/index.ts)
- [src/browser/page.test.ts](src/browser/page.test.ts)
- [src/browser/page.ts](src/browser/page.ts)
- [src/commands/daemon.test.ts](src/commands/daemon.test.ts)
- [src/commands/daemon.ts](src/commands/daemon.ts)
- [src/daemon-utils.ts](src/daemon-utils.ts)
- [src/daemon.test.ts](src/daemon.test.ts)
- [src/daemon.ts](src/daemon.ts)
- [src/doctor.test.ts](src/doctor.test.ts)
- [src/doctor.ts](src/doctor.ts)
- [src/types.ts](src/types.ts)

</details>



This page documents OpenCLI's browser integration layer. OpenCLI reuses existing Chrome user sessions via a tiered automation architecture consisting of a Node.js CLI client, a local micro-daemon (`localhost:19825`), and a Chrome Extension (`Browser Bridge`). 

For details on element observation and AX-tree snapshots, see [DOM Snapshots and Element Targeting](#6.2.1). For details on Manifest V3 permissions, background service workers, and extension internals, see [Chrome Extension Internals](#6.2.2).

---

## 1. Three-Tier Architecture & `BrowserBridge` / `IBrowserFactory`

OpenCLI abstracts browser connections through the `IBrowserFactory` interface, implemented by two primary providers: `BrowserBridge` (the default daemon-managed extension bridge) and `CDPBridge` (direct WebSocket connection to Chrome DevTools Protocol). The CLI client interacts with the browser via the `Page` class (`src/browser/page.ts`), which delegates command execution to the daemon client (`src/browser/daemon-client.ts`).

### System Entity Map

```mermaid
graph TB
    subgraph "Node.js CLI Process"
        PC["Page class<br/>src/browser/page.ts"]
        DC["daemon-client.ts<br/>src/browser/daemon-client.ts"]
        RT["requestDaemon<br/>src/browser/daemon-transport.ts"]
    end
    
    subgraph "Micro-Daemon Process (Localhost:19825)"
        D["daemon.ts<br/>src/daemon.ts"]
        WS["WebSocketServer<br/>src/daemon.ts:24"]
        HTTP["createServer<br/>src/daemon.ts:23"]
        PEND["pending Map<br/>src/daemon.ts:89"]
        PROF["extensionProfiles Map<br/>src/daemon.ts:64"]
        SLR["SessionLeaseRegistry<br/>src/daemon.ts:95"]
    end
    
    subgraph "Chrome Extension (Service Worker)"
        BG["background.ts<br/>extension/src/background.ts"]
        CDP["cdp.ts<br/>extension/src/cdp.ts"]
        WS_EXT["WebSocket client<br/>extension/src/background.ts:16"]
    end
    
    PC -->|"sendCommandFull()"| DC
    DC -->|"requestDaemon()"| RT
    RT -->|"HTTP POST /command"| HTTP
    HTTP -->|"JSON Command"| D
    D -->|"forwards to WebSocket"| WS
    WS -->|"WebSocket Message"| WS_EXT
    WS_EXT -->|"handleCommand()"| BG
    BG -->|"chrome.debugger API"| CDP
    CDP -->|"CDP Protocol"| BROWSER["Chrome Browser"]
```

Sources: [src/browser/page.ts:42-55](), [src/daemon.ts:23-24](), [src/daemon.ts:62-95](), [extension/src/background.ts:16-30](), [src/browser/daemon-client.ts:1-10]()

---

## 2. Micro-Daemon (`localhost:19825`)

The micro-daemon (`src/daemon.ts`) acts as a secure HTTP-to-WebSocket relay between CLI processes and the Chrome Extension background service worker.

### Security Defenses
To protect against browser-based Cross-Site Request Forgery (CSRF) and unauthorized local applications, the daemon enforces strict security checks:
1. **Origin Header Validation**: Incoming requests from non-`chrome-extension://` origins are rejected [src/daemon.ts:9]().
2. **Custom Header Requirement**: Commands must present the `X-OpenCLI` header, which web browsers cannot send via standard `fetch()` without invoking an unauthorized CORS preflight [src/daemon.ts:10-11]().
3. **Restricted CORS**: Command endpoints do not expose permissive CORS headers; only `/ping` is readable by the extension [src/daemon.ts:12-13]().
4. **Payload Size Limit**: Request bodies are capped at `1 MB` to prevent out-of-memory exploits [src/daemon.ts:14]().
5. **WebSocket Handshake Verification**: `verifyClient` checks incoming WebSocket upgrade requests [src/daemon.ts:15]().

### Profile Routing
When multiple Chrome profiles connect to the daemon, `resolveProfileRoute` handles context arbitration based on `contextId` and `preferredContextId` parameters, falling back or reporting profile disconnection errors [src/daemon.ts:37](), [src/daemon.ts:159-173]().

Sources: [src/daemon.ts:1-48](), [src/daemon.ts:159-173]()

---

## 3. Daemon-Client Retries, Error Classification, and Command Journal

The communication layer between the CLI and daemon incorporates fault tolerance via client-side retries, structured error classification, and deduplication via the extension command journal.

### Error Classification and Retries
Client commands that fail due to transient transport errors or extension reloads are handled via `classifyBrowserError` (`src/browser/errors.ts`), distinguishing between page-level navigation shifts, transient extension disconnects (`extension-transient`), and non-retryable user script errors [src/browser.test.ts:19-33]().

### Command Journaling
Starting from version `1.0.22`, the extension records executed command outcomes in a command journal (`extension/src/journal.ts`). If a CLI client retries a request with an identical command ID, the executor replays the recorded result rather than re-executing state-mutating actions [src/browser/daemon-client.ts:148-166]().

Sources: [src/browser/daemon-client.ts:148-170](), [src/browser/errors.ts:1-30](), [src/browser.test.ts:19-33]()

---

## 4. Extension Background Service Worker and CDP Attach

The Chrome Extension background worker (`extension/src/background.ts`) maintains the WebSocket connection to the daemon, monitors reachability via `/ping`, and attaches to target tabs using the `chrome.debugger` API (`extension/src/cdp.ts`).

### Command Execution Trace

```mermaid
sequenceDiagram
    participant CLI as "Page (src/browser/page.ts)"
    participant DC as "daemon-client.ts"
    participant D as "Daemon (src/daemon.ts)"
    participant EXT as "Extension (background.ts)"
    participant CDP as "cdp.ts"
    participant BROWSER as "Chrome Browser"
    
    CLI->>DC: sendCommandFull('navigate', {url: "..."})
    DC->>D: HTTP POST /command
    D->>EXT: WebSocket message (Action: navigate)
    EXT->>BROWSER: chrome.tabs.update(url)
    EXT-->>D: WebSocket Result (page: targetId)
    D-->>DC: HTTP Result (page: targetId)
    DC-->>CLI: {data, page: targetId}
    
    Note over CLI: Page caches targetId in _page
    
    CLI->>DC: sendCommand('exec', {code: "...", page: targetId})
    DC->>D: HTTP POST /command
    D->>EXT: WebSocket message (Action: exec)
    EXT->>CDP: ensureAttached(tabId)
    CDP->>BROWSER: chrome.debugger.sendCommand('Runtime.evaluate')
    BROWSER-->>CDP: evaluation result
    CDP-->>EXT: data
    EXT-->>D: WebSocket Result (data)
    D-->>DC: HTTP Result (data)
    DC-->>CLI: data
```

Sources: [src/browser/page.ts:91-114](), [src/browser/daemon-client.ts:31-55](), [extension/src/background.ts:156-173](), [extension/src/cdp.ts:116-170]()

---

## 5. Direct `CDPBridge` Mode

When operating without the Browser Bridge extension (e.g. in headless CI environments or custom CDP setups), OpenCLI can connect directly to a Chrome DevTools endpoint using `CDPBridge` (`src/browser/cdp.ts`).

- **Connection Endpoint**: Controlled via `opts.cdpEndpoint` or the `OPENCLI_CDP_ENDPOINT` environment variable [src/browser/cdp.ts:58-61]()
- **Target Discovery**: Automatically queries `${endpoint}/json` and selects a valid inspectable page target via `selectCDPTarget()` [src/browser/cdp.ts:73-78]()
- **Initialization Script**: Supports injection of stealth scripts (`generateStealthJs()`) and optional custom initialization scripts via `OPENCLI_CDP_INIT_SCRIPT` [src/browser/cdp.ts:64-97]()

Sources: [src/browser/cdp.ts:52-105]()

---

## 6. Child Pages

- [DOM Snapshots and Element Targeting](#6.2.1) — AX-tree snapshots, `BrowserRef` refs, stale-ref recovery, native CDP input dispatch, and frame handling.
- [Chrome Extension Internals](#6.2.2) — Manifest V3 permissions, service worker protocol, command journal, popup UI, and tab lease management.

---

# Page: DOM Snapshots and Element Targeting

# DOM Snapshots and Element Targeting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/design/browser-agent-runtime.md](docs/design/browser-agent-runtime.md)
- [docs/design/mercury-fix-mvp.md](docs/design/mercury-fix-mvp.md)
- [extension/manifest.json](extension/manifest.json)
- [extension/package-lock.json](extension/package-lock.json)
- [extension/package.json](extension/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [skills/opencli-browser/SKILL.md](skills/opencli-browser/SKILL.md)
- [src/browser/base-page.test.ts](src/browser/base-page.test.ts)
- [src/browser/base-page.ts](src/browser/base-page.ts)
- [src/browser/compound.test.ts](src/browser/compound.test.ts)
- [src/browser/compound.ts](src/browser/compound.ts)
- [src/browser/dom-helpers.test.ts](src/browser/dom-helpers.test.ts)
- [src/browser/dom-helpers.ts](src/browser/dom-helpers.ts)
- [src/browser/dom-snapshot.test.ts](src/browser/dom-snapshot.test.ts)
- [src/browser/dom-snapshot.ts](src/browser/dom-snapshot.ts)
- [src/browser/find.test.ts](src/browser/find.test.ts)
- [src/browser/find.ts](src/browser/find.ts)
- [src/browser/html-tree.test.ts](src/browser/html-tree.test.ts)
- [src/browser/html-tree.ts](src/browser/html-tree.ts)
- [src/browser/target-errors.test.ts](src/browser/target-errors.test.ts)
- [src/browser/target-errors.ts](src/browser/target-errors.ts)
- [src/browser/target-resolver.test.ts](src/browser/target-resolver.test.ts)
- [src/browser/target-resolver.ts](src/browser/target-resolver.ts)
- [src/cli.test.ts](src/cli.test.ts)
- [src/cli.ts](src/cli.ts)
- [src/help.test.ts](src/help.test.ts)
- [src/help.ts](src/help.ts)
- [src/pipeline/steps/intercept.ts](src/pipeline/steps/intercept.ts)
- [src/pipeline/steps/tap.ts](src/pipeline/steps/tap.ts)

</details>



## Purpose and Scope

This page details the observation, element targeting, and action execution mechanisms in OpenCLI's browser subsystem (`src/browser/`). It covers how web pages are converted into structured accessibility and HTML snapshots, how unique `BrowserRef` identifiers are assigned, how the `target-resolver` maps selectors or semantic traits to live elements, how stale references are recovered, and how actions use either native Chrome DevTools Protocol (CDP) input dispatch or synthetic DOM operations across frames and compound components.

Sources: `src/browser/base-page.ts:1-181]`, `src/browser/ax-snapshot.ts:1-30]`, `src/browser/target-resolver.ts:1-50]()`

---

## 1. Observation Subsystem: AX-Tree Snapshots and BrowserRef Refs

OpenCLI exposes page structure to AI agents and pipeline steps by serializing the browser's accessibility (AX) tree and Document Object Model (DOM). The observation engine creates compact hierarchical text representations tagged with stable short identifiers known as `BrowserRef` refs.

The core data structures and mapping functions reside in `src/browser/ax-snapshot.ts` and `src/browser/dom-snapshot.ts`. When an agent requests a page state via `opencli browser state --source ax`, the daemon requests the AX tree from Chrome via CDP, translates nodes into structured records, and injects `[data-opencli-ref]` attributes into the DOM elements to bind visual nodes to their accessibility counterparts.

```mermaid
graph TD
    A["Chrome CDP Access"] --> B["buildAxSnapshotFromTrees() src/browser/ax-snapshot.ts"]
    B --> C["AxSnapshotTree Collection"]
    C --> D["BrowserRef Mapping src/browser/ax-snapshot.ts"]
    D --> E["Interactive Element State"]
    
    sub: "Code Entity Space"
    click["findAxRefReplacement()"] -.-> D
    ax["BrowserRef"] -.-> D
```
*Figure 1: Observation pipeline bridging CDP accessibility trees to `BrowserRef` handles.*

Sources: `src/browser/ax-snapshot.ts:1-45]`, `src/browser/base-page.ts:167-185]()`

---

## 2. DOM-Snapshot and HTML-Tree Builders

Page content extraction and distillation rely on dedicated snapshot builders. `src/browser/dom-snapshot.ts` runs scripts inside the browser context to gather form state, interactive elements, and layout attributes, while `src/browser/html-tree.ts` constructs clean DOM subtrees for readability processing and markdown conversion.

- `generateSnapshotJs` (`src/browser/dom-snapshot.ts`): Scrapes the document, computes visibility, trims redundant wrappers, and emits a compact JSON tree.
- `getFormStateJs` (`src/browser/dom-snapshot.ts`): Captures inputs, textareas, selects, and checkboxes along with their current values.
- `src/browser/html-tree.ts`: Converts raw DOM nodes into structured text trees used by extraction commands and article downloaders.

```mermaid
graph TD
    DOM["Browser DOM"] --> Gen["generateSnapshotJs() src/browser/dom-snapshot.ts"]
    DOM --> Form["getFormStateJs() src/browser/dom-snapshot.ts"]
    DOM --> Html["src/browser/html-tree.ts"]
    Gen --> Output["Compact Agent-Readable Snapshot"]
    Form --> Output
    Html --> Reader["Readability / Markdown Pipeline"]

    sub: "Code Entity Space"
    GenFn["generateSnapshotJs"] -.-> Gen
    FormFn["getFormStateJs"] -.-> Form
```
*Figure 2: DOM builders translating raw browser markup into structured intermediate representations.*

Sources: `src/browser/dom-snapshot.ts:1-60]`, `src/browser/html-tree.ts:1-50]()`

---

## 3. Element Targeting: target-resolver, find, and Cascading Match Levels

When an agent or pipeline step executes an action like `click` or `type`, OpenCLI does not rely solely on raw CSS selectors. Instead, it uses `src/browser/target-resolver.ts` and `src/browser/find.ts` to resolve targets via a cascading match hierarchy defined by `TargetMatchLevel`.

The resolution helper `runResolve` (`src/browser/base-page.ts`) invokes `resolveTargetJs` (`src/browser/target-resolver.ts`) with semantic flags (`--role`, `--name`, `--label`, `--text`, `--testid`), raw CSS selectors, or `BrowserRef` tags.

```mermaid
graph TD
    Input["Command Target Specifier ref / selector / role"] --> Resolve["runResolve() src/browser/base-page.ts"]
    Resolve --> Script["resolveTargetJs() src/browser/target-resolver.ts"]
    Script --> MatchExact["Match Level: exact"]
    Script --> MatchStable["Match Level: stable"]
    Script --> MatchReidentified["Match Level: reidentified"]
    MatchExact --> Success["ResolveSuccess"]
    MatchStable --> Success
    MatchReidentified --> Success
    Script -->|Failure| Err["TargetError src/browser/target-errors.ts"]

    sub: "Code Entity Space"
    res["runResolve"] -.-> Resolve
    tjs["resolveTargetJs"] -.-> Script
    ter["TargetError"] -.-> Err
```
*Figure 3: Target resolution flow and cascading match levels handled by `target-resolver.ts`.*

`TargetMatchLevel` values indicate how the element was matched:
1. `exact`: Direct match on `[data-opencli-ref]` or exact selector hit.
2. `stable`: Structural fallback when attributes shifted slightly.
3. `reidentified`: Semantic re-matching using roles, text content, or bounding box proximity when the original ref is stale.

Sources: `src/browser/base-page.ts:124-142]`, `src/browser/target-resolver.ts:1-60]`, `src/browser/target-errors.ts:1-35]()`

---

## 4. Stale-Ref Recovery Mechanisms

Because web applications mutate DOM trees dynamically, elements observed during an earlier `state` command can become stale. OpenCLI handles this via `findAxRefReplacement()` (`src/browser/ax-snapshot.ts`) and the re-identification tier of `target-resolver.ts`.

When a target lookup fails because an element reference no longer exists in the DOM, the resolver:
- Inspects the recorded accessibility tree node properties (role, name, text signature).
- Searches the live DOM for elements satisfying the same semantic fingerprint.
- Automatically updates the reference mapping and completes the action if a unique high-confidence replacement is found. Otherwise, it throws a structured `TargetError` with candidate suggestions.

Sources: `src/browser/ax-snapshot.ts:12-28]`, `src/browser/target-resolver.ts:40-90]`, `src/browser/target-errors.ts:1-40]()`

---

## 5. Action Dispatch: Native CDP Input vs Synthetic DOM Clicks

OpenCLI distinguishes between untrusted synthetic JavaScript actions (e.g., `element.click()`) and trusted native input dispatch via the Chrome DevTools Protocol (`Input.dispatchMouseEvent`, `Input.dispatchKeyEvent`).

In `src/browser/base-page.ts` and `src/browser/dom-helpers.ts`:
- **Native CDP Clicks**: Coordinates are resolved via bounding client rects (`boundingRectResolvedJs`), and CDP dispatches mouse down/up events at the precise center point. Hit-testing verifies that no overlay element intercepts the click.
- **Synthetic JS Fallback**: If CDP transport is unavailable or restricted by browser state, `clickResolvedJs` falls back to `el.click()`.
- **Text Insertion & Rich Editors**: Text input uses CDP `Input.insertText` or dispatches keystrokes via `pressKeyJs`, supporting `contenteditable` hosts and custom React/Vue input event handlers.

```mermaid
graph TD
    Action["Action Dispatch click / typeText"] --> Page["BasePage subclasses src/browser/base-page.ts"]
    Page --> CheckCapability{"CDP Transport Available?"}
    CheckCapability -->|Yes| CDP["Native CDP Input dispatchMouseEvent / insertText"]
    CheckCapability -->|No| JS["Synthetic Fallback el.click() / evaluate()"]
    CDP --> HitTest["Hit-Test Overlay Verification src/browser/target-resolver.ts"]
    HitTest --> Complete["Action Executed"]
    JS --> Complete

    sub: "Code Entity Space"
    bp["BasePage"] -.-> Page
    dh["pressKeyJs"] -.-> JS
    tr["boundingRectResolvedJs"] -.-> HitTest
```
*Figure 4: Decision tree between native CDP input dispatch and synthetic DOM actions.*

Sources: `src/browser/base-page.ts:150-185]`, `src/browser/dom-helpers.ts:1-45]`, `src/browser/target-resolver.ts:25-55]()`

---

## 6. Compound and Frame Handling

Complex web applications encapsulate widgets inside Shadow DOM boundaries or nested `<iframe>` elements. OpenCLI handles frames and compound components through `src/browser/compound.ts` and frame traversal utilities in `src/browser/base-page.ts`.

- **Compound Components**: `src/browser/compound.ts` resolves composite selectors (e.g., dropdowns, date pickers, multi-part buttons) by querying parent containers and piercing shadow roots when necessary.
- **Frame Traversal**: `BasePage` methods inspect frame trees reported by CDP (`Page.getFrameTree`), allowing commands like `opencli browser eval --frame <name>` or targeted interaction steps to execute scripts inside isolated cross-origin or same-origin frames.

Sources: `src/browser/compound.ts:1-50]`, `src/browser/base-page.ts:100-150]()`

---

# Page: Chrome Extension Internals

# Chrome Extension Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [extension/.gitignore](extension/.gitignore)
- [extension/dist/background.js](extension/dist/background.js)
- [extension/icons/icon-128.png](extension/icons/icon-128.png)
- [extension/icons/icon-16.png](extension/icons/icon-16.png)
- [extension/icons/icon-32.png](extension/icons/icon-32.png)
- [extension/icons/icon-48.png](extension/icons/icon-48.png)
- [extension/popup.html](extension/popup.html)
- [extension/popup.js](extension/popup.js)
- [extension/src/background.test.ts](extension/src/background.test.ts)
- [extension/src/background.ts](extension/src/background.ts)
- [extension/src/cdp.test.ts](extension/src/cdp.test.ts)
- [extension/src/cdp.ts](extension/src/cdp.ts)
- [extension/src/protocol.ts](extension/src/protocol.ts)
- [src/browser/cdp.test.ts](src/browser/cdp.test.ts)
- [src/browser/cdp.ts](src/browser/cdp.ts)
- [src/browser/daemon-client.ts](src/browser/daemon-client.ts)
- [src/browser/page.test.ts](src/browser/page.test.ts)
- [src/browser/page.ts](src/browser/page.ts)
- [src/extension-manifest-regression.test.ts](src/extension-manifest-regression.test.ts)
- [src/types.ts](src/types.ts)

</details>



This page covers the technical internals of the `extension/` package, which acts as the Browser Bridge extension for OpenCLI. It implements a Manifest V3 background service worker, a Chrome Debugger Protocol (CDP) client wrapper, a command journal for idempotent execution, a popup UI, and container-window lease management.

---

## 1. Manifest V3 Permissions and Service Worker Lifecycle

The extension runs under Chrome Manifest V3, communicating with the OpenCLI daemon over a WebSocket (`ws://localhost:19825/ext`). The background service worker initializes its runtime identity, handles reconnect loops, and forwards console logs to the daemon [extension/src/background.ts:1-110]().

The service worker gate keeps state rehydration safe: because MV3 workers can be woken by background events before storage has fully reloaded lease states, `workerReady` acts as a synchronization promise that event handlers `await` before processing [extension/src/background.ts:24-36]().

### Natural Language Space to Code Entity Space: Extension Initialization & Connection

```mermaid
graph TD
    A["BackgroundServiceWorkerWake"] --> B["initialize()"]
    B --> C["workerReadyPromise"]
    C --> D["getCurrentContextId()"]
    D --> E["chrome.storage.local.get('opencli_context_id_v1')"]
    E --> F["connect()"]
    F --> G["fetch(DAEMON_PING_URL)"]
    G --> H["WebSocket(DAEMON_WS_URL)"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: [extension/src/background.ts:1-166](), [extension/src/protocol.ts:1-135]()*

---

## 2. Background Service Worker Protocol and Command Journal

The extension processes commands received from the daemon via WebSocket. Each command conforms to the `Command` interface, specifying an `action` and associated parameters [extension/src/protocol.ts:27-106]().

To protect against transient network failures or duplicate deliveries, commands pass through an execution journal (`executeWithJournal`), which caches outcomes for identical command IDs [extension/src/background.ts:15]().

### Command & Journal Execution Flow

```mermaid
graph TD
    A["DaemonWebSocketMessage"] --> B["executeWithJournal"]
    B --> C["CheckJournalCache"]
    C -->|Hit| D["ReturnCachedResult"]
    C -->|Miss| E["DispatchToExecutor"]
    E --> F["cdp.ts / chrome-api.ts"]
    F --> G["StoreInJournalCache"]
    G --> H["ReturnResultToDaemon"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: [extension/src/background.ts:10-16](), [extension/src/protocol.ts:27-124]() *

---

## 3. CDP Attach Logic and Debugger Integration

The CDP wrapper (`extension/src/cdp.ts`) manages connections using `chrome.debugger`. It enforces safety checks by filtering out uninspectable URLs like `chrome://` or `chrome-extension://` tabs [extension/src/cdp.ts:111-114]().

`ensureAttached(tabId, aggressiveRetry)` handles attaching the debugger, running health checks via `Runtime.evaluate`, and retrying upon interference from other extensions [extension/src/cdp.ts:116-171](). `sendDebuggerCommand` wraps `chrome.debugger.sendCommand` with a timeout guard (`CDP_COMMAND_TIMEOUT_MS`) to prevent infinite hangs when pages hit native dialogs [extension/src/cdp.ts:77-108]().

### Sources
*Sources: [extension/src/cdp.ts:1-171]*

---

## 4. Popup UI and Context Management

The extension includes a popup interface (`extension/popup.html`, `extension/popup.js`) that displays connection status, active leases, and profile identities. The profile identity (`context_id`) is stored via `chrome.storage.local` under the key `opencli_context_id_v1` [extension/src/background.ts:20-21]().

### Sources
*Sources: [extension/src/background.ts:38-59](), [extension/popup.html](), [extension/popup.js]()*

---

## 5. Tab Lease and Container-Window Management

OpenCLI manages automation sessions using tab leases and container windows. The background worker tracks attached tabs, window modes (`foreground` vs `background`), and ownership flags (`OPENCLI_CLOSE_OWNED_TAB`) [extension/src/background.test.ts:1-30]() to ensure tabs are correctly grouped, reused, or cleaned up when sessions terminate.

### Sources
*Sources: [extension/src/background.test.ts:1-178]*

---

## 6. Build Scripts and Extension Regression Tests

The extension build pipeline bundles TypeScript modules into distributable artifacts. Regression tests validate the extension manifest structure, permissions, and background compatibility ranges against expected specifications [src/extension-manifest-regression.test.ts]().

### Sources
*Sources: [src/extension-manifest-regression.test.ts]()*

---

# Page: Pipeline Execution Engine

# Pipeline Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/reddit/subscribed.js](clis/reddit/subscribed.js)
- [clis/reddit/subscribed.test.js](clis/reddit/subscribed.test.js)
- [src/browser/stealth.test.ts](src/browser/stealth.test.ts)
- [src/browser/stealth.ts](src/browser/stealth.ts)
- [src/capabilityRouting.test.ts](src/capabilityRouting.test.ts)
- [src/capabilityRouting.ts](src/capabilityRouting.ts)
- [src/download/index.test.ts](src/download/index.test.ts)
- [src/download/index.ts](src/download/index.ts)
- [src/interceptor.ts](src/interceptor.ts)
- [src/node-network.test.ts](src/node-network.test.ts)
- [src/node-network.ts](src/node-network.ts)
- [src/pipeline/executor.test.ts](src/pipeline/executor.test.ts)
- [src/pipeline/executor.ts](src/pipeline/executor.ts)
- [src/pipeline/registry.ts](src/pipeline/registry.ts)
- [src/pipeline/steps/browser.ts](src/pipeline/steps/browser.ts)
- [src/pipeline/steps/download.test.ts](src/pipeline/steps/download.test.ts)
- [src/pipeline/steps/download.ts](src/pipeline/steps/download.ts)
- [src/pipeline/steps/fetch.test.ts](src/pipeline/steps/fetch.test.ts)
- [src/pipeline/steps/fetch.ts](src/pipeline/steps/fetch.ts)
- [src/pipeline/steps/transform.ts](src/pipeline/steps/transform.ts)
- [src/pipeline/template.test.ts](src/pipeline/template.test.ts)
- [src/pipeline/template.ts](src/pipeline/template.ts)
- [src/pipeline/transform.test.ts](src/pipeline/transform.test.ts)
- [src/utils.test.ts](src/utils.test.ts)
- [src/utils.ts](src/utils.ts)
- [src/validate.test.ts](src/validate.test.ts)
- [src/validate.ts](src/validate.ts)
- [src/verify.ts](src/verify.ts)

</details>



The Pipeline Execution Engine is the modular core orchestration system defined in `src/pipeline/` responsible for executing sequential, YAML- or JS-defined adapter pipelines. It provides a step-based execution model where each step modifies and transforms the shared pipeline context and passes data sequentially through the pipeline until the final output is produced. The engine integrates directly with the Template Rendering System in `src/pipeline/template.ts` to evaluate `${{ }}` expressions dynamically at each step.

Sources: [src/pipeline/executor.ts:1-24](), [src/pipeline/template.ts:1-13]()

---

## Architecture Overview

The pipeline system decouples execution control from individual step implementations. The central executor coordinates step handlers retrieved dynamically from the step registry.

### Pipeline Execution Flow

```mermaid
graph TB
    subgraph "Entry Point"
        executePipeline["executePipeline(page, pipeline, ctx)"]
        AdapterDef["Adapter Definition<br/>{pipeline: [...]}"]
    end
    
    subgraph "src/pipeline/executor.ts"
        StepLoop["Sequential Step Iterator"]
        RetryLogic["executeStepWithRetry()"]
    end
    
    subgraph "src/pipeline/registry.ts"
        getStep["getStep(op)"]
        Registry["_stepRegistry (Map)"]
    end
    
    subgraph "Step Handlers (src/pipeline/steps/)"
        stepFetch["stepFetch()"]
        stepNavigate["stepNavigate()"]
        stepEvaluate["stepEvaluate()"]
        stepMap["stepMap()"]
        stepIntercept["stepIntercept()"]
        stepDownload["stepDownload()"]
    end
    
    subgraph "src/pipeline/template.ts"
        render["render(template, ctx)"]
        evalExpr["evalExpr(expr, ctx)"]
        resolvePath["resolvePath(path, ctx)"]
    end
    
    AdapterDef -->|"pipeline: steps[]"| executePipeline
    executePipeline --> StepLoop
    StepLoop --> getStep
    getStep --> Registry
    StepLoop --> RetryLogic
    RetryLogic --> stepFetch
    RetryLogic --> stepNavigate
    RetryLogic --> stepEvaluate
    RetryLogic --> stepMap
    RetryLogic --> stepIntercept
    RetryLogic --> stepDownload
    
    stepFetch -.->|"evaluates expressions"| render
    stepMap -.->|"evaluates fields"| render
    
    render --> evalExpr
    evalExpr --> resolvePath
```

Sources: [src/pipeline/executor.ts:20-58](), [src/pipeline/registry.ts:28-54](), [src/pipeline/template.ts:18-33]()

---

## Pipeline Context and State

The execution engine maintains state via `PipelineContext` and local data mutation across steps.

### Context and Data Flow

| Entity | Location | Purpose |
|-------|----------|---------|
| `PipelineContext` | [src/pipeline/executor.ts:13-18]() | Holds `args`, `debug` flag, and `stepRetries` configuration. |
| `data` | [src/pipeline/executor.ts:27-57]() | Local variable in the executor that captures the return value of the previous step and passes it to the next. Initialized to `null`. |
| `args` | [src/pipeline/executor.ts:25-25]() | User-provided command arguments used for template rendering. |
| `page` | [src/pipeline/executor.ts:21-21]() | The `IPage` instance used for browser-backed steps. |

Sources: [src/pipeline/executor.ts:13-18](), [src/pipeline/executor.ts:20-58]()

---

## Step Execution and Retry Logic

The executor manages fault tolerance by wrapping step invocation in a retry mechanism targeting transient errors.

### Execution Sequence
1. **Registry Lookup**: For each step in the pipeline array, the executor calls `getStep(op)` to look up the registered `StepHandler` [src/pipeline/executor.ts:37-38]().
2. **Retry Wrapper**: Steps are executed inside `executeStepWithRetry`. Browser-only steps (defined in `BROWSER_ONLY_STEPS`) default to 2 retry attempts, whereas non-browser steps default to 0 [src/pipeline/executor.ts:69-69]().
3. **Transient Error Detection**: Caught errors are passed to `isTransientBrowserError` to verify if they are temporary network or browser glitches before backing off and retrying [src/pipeline/executor.ts:71-80]().
4. **Debugging Logs**: If `debug` mode is active, `debugStepStart` and `debugStepResult` print step execution progress and data summaries [src/pipeline/executor.ts:86-110]().

Sources: [src/pipeline/executor.ts:31-49](), [src/pipeline/executor.ts:60-84](), [src/capabilityRouting.ts:16-27]()

---

## Template Engine Integration

The template engine implemented in `src/pipeline/template.ts` provides evaluation of `${{ }}` expressions across pipeline steps.

### Expression Evaluation Types

| Pattern | Implementation | Logic |
|---------|----------------|-------|
| **Full Expression** | [src/pipeline/template.ts:23-24]() | `${{ args.limit }}`: Evaluates the entire string as an expression and returns its native type. |
| **Inline String** | [src/pipeline/template.ts:32-32]() | `Hello ${{ item.name }}`: Replaces template expressions embedded within a string using `String()`. |
| **Pipe Filters** | [src/pipeline/template.ts:44-51]() | `expr \| filter`: Supports piping transformations like `default`, `join`, `upper`, `lower`, `truncate`, `replace`, `keys`, `length`, `first`, `last`, `json`, `slugify`, `sanitize`, `ext`, `basename`, `urlencode`, and `urldecode` [src/pipeline/template.ts:81-150](). |
| **Arithmetic & JS Fallback** | [src/pipeline/template.ts:58-66]() | Evaluates arithmetic (`index + 1`) or complex JS expressions via a sandboxed `node:vm` environment [src/pipeline/template.ts:178-184](). |

### Path Resolution
The `resolvePath()` function resolves property paths [src/pipeline/template.ts:153-175]():
- `args.*`: Accesses command arguments.
- `item.*`: Accesses current item during iteration (`map`).
- `data.*`: Accesses accumulated step output.
- `root.*`: Accesses root payload before nested selection.
- `index`: Returns the loop index.

Sources: [src/pipeline/template.ts:18-33](), [src/pipeline/template.ts:35-67](), [src/pipeline/template.ts:153-175]()

---

## Key Step Handlers

### Fetch (Network Requests)
The `stepFetch` handler handles HTTP API calls.
- **Batch Optimization**: If `data` is an array and the URL contains `item`, it executes `fetchBatchInBrowser` [src/pipeline/steps/fetch.ts:140-160](). This batches requests inside the browser's V8 engine via a single `page.evaluate()` call, eliminating multiple IPC round trips.
- **Concurrency**: Governed by the `concurrency` parameter (default: 5) [src/pipeline/steps/fetch.ts:142-142]().

### Transform Steps
- **Map**: Iterates over arrays, mapping fields using templates. Supports inline `select` [src/pipeline/steps/transform.ts:28-31](), [src/pipeline/executor.test.ts:98-105]().
- **Select**: Extracts sub-paths from data [src/pipeline/steps/transform.ts:10-21](), [src/pipeline/executor.test.ts:63-66]().
- **Filter/Sort/Limit**: Array transformations [src/pipeline/steps/transform.ts:68-71](), [src/pipeline/executor.test.ts:117-120]().

### Browser Primitives & Downloads
- **Navigate/Evaluate/Snapshot/Interactions**: Standard browser automation steps using `IPage` [src/pipeline/steps/browser.ts:11-86](), [src/pipeline/executor.test.ts:51-57]().
- **Download**: Managed by `stepDownload`, exporting cookies for external tools and choosing between standard HTTP and `yt-dlp` based on platform domain rules [src/download/index.ts:72-80](), [src/pipeline/steps/download.test.ts:98-137]().

Sources: [src/pipeline/steps/fetch.ts:124-162](), [src/pipeline/steps/transform.ts:1-71](), [src/pipeline/steps/browser.ts:1-86]()

---

## Code Entity Mapping

### Pipeline Registration Map
This diagram associates YAML step names with their internal TypeScript handler functions.

```mermaid
graph LR
    subgraph "YAML Step Name"
        nav[""navigate""]
        fet[""fetch""]
        sel[""select""]
        map[""map""]
        eval[""evaluate""]
        snap[""snapshot""]
        tap[""tap""]
        down[""download""]
        click[""click""]
        type[""type""]
        fill[""fill""]
        wait[""wait""]
        press[""press""]
        filter[""filter""]
        sort[""sort""]
        limit[""limit""]
        intercept[""intercept""]
    end

    subgraph "src/pipeline/steps/"
        stepNavigate["stepNavigate()"]
        stepFetch["stepFetch()"]
        stepSelect["stepSelect()"]
        stepMap["stepMap()"]
        stepEvaluate["stepEvaluate()"]
        stepSnapshot["stepSnapshot()"]
        stepClick["stepClick()"]
        stepType["stepType()"]
        stepFill["stepFill()"]
        stepWait["stepWait()"]
        stepPress["stepPress()"]
        stepFilter["stepFilter()"]
        stepSort["stepSort()"]
        stepLimit["stepLimit()"]
        stepIntercept["stepIntercept()"]
        stepTap["stepTap()"]
        stepDownload["stepDownload()"]
    end

    nav --- stepNavigate
    fet --- stepFetch
    sel --- stepSelect
    map --- stepMap
    eval --- stepEvaluate
    snap --- stepSnapshot
    click --- stepClick
    type --- stepType
    fill --- stepFill
    wait --- stepWait
    press --- stepPress
    filter --- stepFilter
    sort --- stepSort
    limit --- stepLimit
    intercept --- stepIntercept
    tap --- stepTap
    down --- stepDownload
```

Sources: [src/pipeline/registry.ts:59-75]()

### Template Context Mapping
This diagram bridges template expressions to `RenderContext` code entities.

```mermaid
graph TD
    subgraph "Template Expression Space"
        T_Args["args.limit"]
        T_Item["item.id"]
        T_Index["index"]
        T_Data["data.results"]
        T_Root["root.metadata"]
    end

    subgraph "Code Entity Space (RenderContext)"
        RC_Args["ctx.args"]
        RC_Item["ctx.item"]
        RC_Index["ctx.index"]
        RC_Data["ctx.data"]
        RC_Root["ctx.root"]
    end

    T_Args --> RC_Args
    T_Item --> RC_Item
    T_Index --> RC_Index
    T_Data --> RC_Data
    T_Root --> RC_Root
```

Sources: [src/pipeline/template.ts:7-13](), [src/pipeline/template.ts:153-168]()

---

# Page: Build System and Release

# Build System and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-chrome/action.yml](.github/actions/setup-chrome/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build-extension.yml](.github/workflows/build-extension.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/doc-check.yml](.github/workflows/doc-check.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/e2e-headed.yml](.github/workflows/e2e-headed.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/adapters/browser/apple-podcasts.md](docs/adapters/browser/apple-podcasts.md)
- [docs/adapters/browser/barchart.md](docs/adapters/browser/barchart.md)
- [docs/adapters/browser/boss.md](docs/adapters/browser/boss.md)
- [docs/adapters/browser/chaoxing.md](docs/adapters/browser/chaoxing.md)
- [docs/adapters/browser/jimeng.md](docs/adapters/browser/jimeng.md)
- [docs/design/browser-agent-runtime.md](docs/design/browser-agent-runtime.md)
- [docs/design/mercury-fix-mvp.md](docs/design/mercury-fix-mvp.md)
- [extension/manifest.json](extension/manifest.json)
- [extension/package-lock.json](extension/package-lock.json)
- [extension/package.json](extension/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/postinstall.js](scripts/postinstall.js)
- [skills/opencli-browser/SKILL.md](skills/opencli-browser/SKILL.md)
- [src/browser/base-page.test.ts](src/browser/base-page.test.ts)
- [src/browser/base-page.ts](src/browser/base-page.ts)
- [src/browser/extract.test.ts](src/browser/extract.test.ts)
- [src/browser/extract.ts](src/browser/extract.ts)
- [src/cli.test.ts](src/cli.test.ts)
- [src/cli.ts](src/cli.ts)
- [src/help.test.ts](src/help.test.ts)
- [src/help.ts](src/help.ts)
- [src/package-paths.ts](src/package-paths.ts)
- [tests/e2e/browser-ax-chrome.test.ts](tests/e2e/browser-ax-chrome.test.ts)
- [tests/e2e/daemon-transport.test.ts](tests/e2e/daemon-transport.test.ts)
- [tests/e2e/helpers.ts](tests/e2e/helpers.ts)

</details>



## Purpose and Scope

This page documents OpenCLI's build system, dependency management, package structure, and release automation. It covers TypeScript compilation via `tsc`, the manifest generation subsystem (`src/build-manifest.ts`), package exports and path resolution (`src/package-paths.ts`), lifecycle scripts (`postinstall`, `preuninstall`), the Chrome extension build/release process, and the comprehensive suite of GitHub Actions workflows (`ci`, `e2e-headed`, `release`, `build-extension`, `security`, `docs`, and `doc-check`).

---

## 1. Package Structure, Exports, and Entry Points

OpenCLI is published as an ECMAScript module (`"type": "module"`) under the scoped package name `@jackwener/opencli` [package.json:1-11](). The package exposes a rich set of subpath exports for programmatic consumption of its internal modules, registries, and pipeline layers.

### Package Exports and Binaries

The root entry point points to compiled distribution output, while `bin` wires the `opencli` command [package.json:12-15](). Subpath exports map directory paths to their compiled targets under `dist/` [package.json:16-32]().

```json
{
  "main": "dist/src/main.js",
  "bin": {
    "opencli": "dist/src/main.js"
  },
  "exports": {
    ".": "./dist/src/main.js",
    "./registry": "./dist/src/registry-api.js",
    "./errors": "./dist/src/errors.js",
    "./types": "./dist/src/types.js",
    "./utils": "./dist/src/utils.js",
    "./logger": "./dist/src/logger.js",
    "./browser/cdp": "./dist/src/browser/cdp.js",
    "./browser/page": "./dist/src/browser/page.js",
    "./browser/utils": "./dist/src/browser/utils.js",
    "./download": "./dist/src/download/index.js",
    "./download/article-download": "./dist/src/download/article-download.js",
    "./download/media-download": "./dist/src/download/media-download.js",
    "./download/progress": "./dist/src/download/progress.js",
    "./pipeline": "./dist/src/pipeline/index.js"
  }
}
```

Package inclusion filters (`files`) dictate which folders ship to npm, ensuring compiled code, built-in adapter definitions (`clis/`), bundled agent skills (`skills/opencli-*/**`), and release scripts are bundled while excluding test suites and fixtures [package.json:32-42]().

Sources: [package.json:1-42](), [src/package-paths.ts]()

---

## 2. Build Pipeline and Manifest Generation

The build process is orchestrated through root npm scripts defined in [package.json:43-56](). It coordinates cleaning distribution directories, TypeScript compilation, file permissions adjustments, and registry manifest generation.

### Build Pipeline Natural Language to Code Entity Mapping

The diagram below bridges natural language build steps to their exact implementation entities in the codebase.

```mermaid
graph TD
    Title["Build Pipeline Execution Flow"]
    Start["npm run build"] --> CleanDist["scripts/clean-dist.cjs"]
    CleanDist --> PreBuild["npm run prebuild-manifest"]
    PreBuild --> TSC["tsc --build"]
    PreBuild --> Chmod["node -e chmodSync dist/src/main.js"]
    TSC --> BuildManifest["tsx src/build-manifest.ts"]
    BuildManifest --> Ready["cli-manifest.json Generated"]

    subgraph "Code Entities"
        CleanDist --> CleanScript["scripts/clean-dist.cjs"]
        TSC --> TypeScriptCompiler["tsconfig.json / tsc"]
        BuildManifest --> ManifestScript["src/build-manifest.ts"]
    end
```
Sources: [package.json:43-51](), [.github/workflows/ci.yml:35-48]()

### Manifest Generation (`build-manifest`)

The `build-manifest` script (`src/build-manifest.ts`) scans the adapter directories and generates `cli-manifest.json` [package.json:48](). This manifest acts as a fast-path cache, allowing OpenCLI to discover site capabilities, arguments, and metadata at startup without parsing every adapter module dynamically on the critical path.

Sources: [package.json:43-51](), [.github/workflows/ci.yml:38-48]()

---

## 3. Lifecycle Scripts and Postinstall Setup

OpenCLI configures local execution environments and cleans up background daemons via npm lifecycle hooks [package.json:52-56]().

### Script Behaviors
- **`postinstall`**: Executes `scripts/postinstall.js` to set up shell auto-completion scripts for `bash`, `zsh`, and `fish`, and invokes `scripts/fetch-adapters.js` to initialize local adapter overrides under `~/.opencli/clis/` [package.json:53](), [scripts/postinstall.js](), [scripts/fetch-adapters.js]().
- **`preuninstall`**: Attempts a graceful HTTP shutdown of the background browser daemon by posting to `http://127.0.0.1:19825/shutdown` with a 3-second abort timeout [package.json:52]().
- **`prepare`**: Runs `scripts/prepare.cjs` to ensure the distribution bundle exists when installed from Git repositories or local sources [package.json:55]().

Sources: [package.json:52-56](), [scripts/postinstall.js](), [scripts/fetch-adapters.js]()

---

## 4. Extension Build and Release

The browser automation bridge relies on a companion Chrome Extension located in the `extension/` directory [extension/package.json:1-20](), [extension/manifest.json:1-41]().

### Extension Build Architecture

```mermaid
graph TD
    Title["Extension Build and Release Flow"]
    ExtSource["extension/src/background.ts"] --> ViteBundle["vite build"]
    ViteBundle --> DistOutput["extension/dist/background.js"]
    DistOutput --> PackageScript["extension/scripts/package-release.mjs"]
    PackageScript --> ReleaseZip["opencli-extension-v1.0.25.zip"]

    subgraph "Extension Code Entities"
        ViteBundle --> ViteConfig["extension/package.json"]
        PackageScript --> ReleaseScript["extension/scripts/package-release.mjs"]
        ReleaseZip --> Manifest["extension/manifest.json"]
    end
```
Sources: [extension/package.json:9-14](), [extension/manifest.json:1-41]()

The extension uses Manifest V3 permissions (`debugger`, `tabs`, `cookies`, `activeTab`, `alarms`, `storage`, `tabGroups`, `downloads`) and communicates with the local daemon [extension/manifest.json:6-15](). The release script packages these components into a verified distribution zip.

Sources: [extension/package.json:1-20](), [extension/manifest.json:1-41]()

---

## 5. GitHub Actions Workflows and CI/CD Gates

OpenCLI maintains a rigorous CI/CD pipeline using GitHub Actions under `.github/workflows/`.

### Workflow Catalog

| Workflow File | Trigger | Purpose |
|---------------|---------|---------|
| `ci.yml` | Push, PR, Weekly Schedule | Typechecking, cross-platform compilation, unit test sharding, and quality gates [.github/workflows/ci.yml:1-141]() |
| `release.yml` | Tag (`v*`) | Builds core and extension packages, creates GitHub Release, publishes to npm with `--provenance` [.github/workflows/release.yml]() |
| `e2e-headed.yml` | Push, PR, Manual | Runs headed E2E Chrome automation tests via `xvfb` and daemon transport checks [.github/workflows/e2e-headed.yml]() |
| `build-extension.yml` | Tag, Manual | Builds and packages the companion Chrome Extension ZIP artifact [.github/workflows/build-extension.yml]() |
| `security.yml` | Scheduled, Push | Performs security scanning and dependency vulnerability checks [.github/workflows/security.yml]() |
| `docs.yml` | Push to main/dev | Builds and deploys VitePress documentation site [.github/workflows/docs.yml]() |
| `doc-check.yml` | Push, PR | Validates documentation link coverage and syntax [.github/workflows/doc-check.yml]() |

### Quality Gates in CI
The `build` job in `ci.yml` enforces strict non-drift policies before tests run:
1. **Manifest Drift Guard**: Ensures committed `cli-manifest.json` matches the output generated by `npm run build` [.github/workflows/ci.yml:38-48]().
2. **Silent Column Drop Guard**: Rejects newly introduced adapter column data drops via `npm run check:silent-column-drop` [.github/workflows/ci.yml:53-56]().
3. **Typed Error Lint Baseline**: Ensures adapters throw structured typed errors rather than raw strings via `npm run check:typed-error-lint` [.github/workflows/ci.yml:59-63]().

Sources: [.github/workflows/ci.yml:1-141](), [.github/workflows/release.yml](), [.github/workflows/e2e-headed.yml](), [.github/workflows/build-extension.yml](), [.github/workflows/security.yml](), [.github/workflows/docs.yml](), [.github/workflows/doc-check.yml]()

---

## 6. Dependency Management

OpenCLI strictly limits production dependencies to maintain fast CLI startup times and reliable execution across Node.js versions `>=20.18.1` [package.json:8-10, 81-91]().

### Production Dependencies
- **`commander`**: CLI routing and option parsing [package.json:85]().
- **`js-yaml`**: Parsing legacy YAML adapter definitions [package.json:86]().
- **`ws`**: WebSocket transport for daemon-extension communication [package.json:90]().
- **`undici`**: High-performance HTTP client for Node.js [package.json:89]().
- **`@mozilla/readability`**, **`turndown`**, **`turndown-plugin-gfm`**: Article extraction and HTML-to-Markdown conversion pipelines [package.json:82, 87-88]().
- **`cli-table3`**: Formatted tabular rendering for human CLI outputs [package.json:84]().

### Development Dependencies
Includes TypeScript (`typescript`), Vite (`vite`), Vitest (`vitest`), TSX (`tsx`), JSDOM (`jsdom`), and VitePress (`vitepress`) [package.json:92-103]().

Sources: [package.json:8-10, 81-103]()

---

# Page: AutoResearch Engine

# AutoResearch Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoresearch/browse-tasks.json](autoresearch/browse-tasks.json)
- [autoresearch/commands/run.ts](autoresearch/commands/run.ts)
- [autoresearch/eval-all.ts](autoresearch/eval-all.ts)
- [autoresearch/eval-browse.ts](autoresearch/eval-browse.ts)
- [autoresearch/eval-publish.ts](autoresearch/eval-publish.ts)
- [autoresearch/eval-save.ts](autoresearch/eval-save.ts)
- [autoresearch/eval-skill.ts](autoresearch/eval-skill.ts)
- [autoresearch/eval-zhihu.ts](autoresearch/eval-zhihu.ts)
- [autoresearch/presets/combined-reliability.ts](autoresearch/presets/combined-reliability.ts)
- [autoresearch/presets/index.ts](autoresearch/presets/index.ts)
- [autoresearch/presets/save-reliability.ts](autoresearch/presets/save-reliability.ts)
- [autoresearch/presets/zhihu-reliability.ts](autoresearch/presets/zhihu-reliability.ts)
- [autoresearch/publish-tasks.json](autoresearch/publish-tasks.json)
- [autoresearch/run-save.sh](autoresearch/run-save.sh)
- [autoresearch/save-adapters/xhs-explore-deep.ts](autoresearch/save-adapters/xhs-explore-deep.ts)
- [autoresearch/save-adapters/xhs-note-comments.ts](autoresearch/save-adapters/xhs-note-comments.ts)
- [autoresearch/save-adapters/xhs-search-full.ts](autoresearch/save-adapters/xhs-search-full.ts)
- [autoresearch/save-adapters/zhihu-hot-detail.ts](autoresearch/save-adapters/zhihu-hot-detail.ts)
- [autoresearch/save-adapters/zhihu-question-full.ts](autoresearch/save-adapters/zhihu-question-full.ts)
- [autoresearch/v2ex-tasks.json](autoresearch/v2ex-tasks.json)
- [autoresearch/zhihu-tasks.json](autoresearch/zhihu-tasks.json)
- [src/autoresearch-run.test.ts](src/autoresearch-run.test.ts)

</details>



The **AutoResearch Engine** is an autonomous improvement system within OpenCLI designed to iteratively optimize adapter reliability and system performance. Inspired by the "Karpathy Loop," it enables the codebase to self-correct by executing a continuous cycle of experimentation, verification, and refinement.

## Purpose and Scope

The engine is primarily used to improve adapter reliability metrics across diverse web platforms. By automating the "Review → Modify → Verify" cycle, it can eliminate regression errors in complex browser automation flows, optimize authentication strategies, and refine the AI-driven adapter generation pipeline. It bridges the gap between static code and the dynamic nature of web interfaces by treating "pass rate" as a first-class optimization metric.

Sources: [autoresearch/commands/run.ts:1-12](), [autoresearch/presets/save-reliability.ts:1-7]()

## The Karpathy Loop Implementation

The core execution loop is driven by `autoresearch/commands/run.ts`, which sets up configuration presets, invokes Claude Code via stdin-bound prompts (ensuring safe parameter passing without shell injection vulnerabilities), and monitors iteration progress [autoresearch/commands/run.ts:25-105](), [src/autoresearch-run.test.ts:1-23]().

### Diagram: Engine Execution Flow
"The AutoResearch Loop"
```mermaid
graph TD
    P0["Precondition Check"] --> P1["Review Context"]
    P1 --> P2["Ideate Change"]
    P2 --> P3["Modify Code via modify()"]
    P3 --> P4["Commit Experiment"]
    P4 --> P5["Verify Metric via runVerify()"]
    P5 --> P6["Decide (Keep or Revert)"]
    P6 --> P7["Log Result (TSV)"]
    P7 --> P8["Repeat Iteration"]

    subgraph "Natural Language Space"
    P1["Review git log & scope files"]
    P2["Ideate atomic code fix"]
    end

    subgraph "Code Entity Space"
    P3["buildClaudeModifyInvocation()"]
    P5["execFileSync()"]
    P6["safeRevert()"]
    end
```
Sources: [autoresearch/commands/run.ts:25-47](), [autoresearch/commands/run.ts:49-81](), [src/autoresearch-run.test.ts:1-23]()

## Evaluation Frameworks

The engine relies on specialized evaluation scripts that execute discrete task suites against real websites or local scaffolding workflows.

### Evaluation Subsystems

| Evaluator Script | Task Definition | Purpose |
| :--- | :--- | :--- |
| `eval-browse.ts` [autoresearch/eval-browse.ts:1-11]() | `browse-tasks.json` [autoresearch/browse-tasks.json:1-12]() | Verifies deterministic browser automation commands (`open`, `eval`, `wait`) across sites like GitHub, Wikipedia, and NPM. |
| `eval-save.ts` [autoresearch/eval-save.ts:1-11]() | `save-tasks.json` | Tests the full "Save as CLI" pipeline: browser init scaffold → write adapter code → verify execution. |
| `eval-publish.ts` [autoresearch/eval-publish.ts:1-17]() | `publish-tasks.json` [autoresearch/publish-tasks.json:1-6]() | Tests end-to-end content creation (fill-only and publish/cleanup chains) on platforms like Twitter/X. |
| `eval-skill.ts` [autoresearch/eval-skill.ts:1-13]() | Inline Task Definitions | Evaluates Claude Code skills (`opencli-adapter-author`) with multi-criteria LLM judges. |

Sources: [autoresearch/eval-browse.ts:1-11](), [autoresearch/eval-save.ts:1-11](), [autoresearch/eval-publish.ts:1-17](), [autoresearch/eval-skill.ts:1-13](), [autoresearch/browse-tasks.json:1-12](), [autoresearch/publish-tasks.json:1-6]()

### Diagram: Evaluation Pipeline Architecture
"Evaluation Pipeline Architecture"
```mermaid
graph LR
    E["eval-save.ts"] --> INIT["opencli browser init"]
    INIT --> WRITE["Write Adapter Code"]
    WRITE --> VERIFY["opencli browser verify"]
    VERIFY --> JUDGE["Judge Criteria Evaluation"]

    subgraph "Natural Language Space"
    JUDGE --> CRIT["JudgeCriteria (contains, arrayMinLength, nonEmpty)"]
    end

    subgraph "Code Entity Space"
    E --> RUN["runCommand()"]
    VERIFY --> LOC["dist/src/main.js"]
    JUDGE --> JFUNC["judge()"]
    end
```
Sources: [autoresearch/eval-save.ts:37-79](), [autoresearch/eval-save.ts:83-98](), [autoresearch/eval-save.ts:113-181]()

## Presets and Configuration

OpenCLI defines optimization targets via configuration presets exported by `autoresearch/presets/index.ts` [autoresearch/presets/index.ts:1-23]().

### Available Presets

| Preset Name | Target Goal | Scope Files |
| :--- | :--- | :--- |
| `browser-reliability` | Improve general browser automation stability | `src/pipeline/`, `src/browser/` |
| `save-reliability` [autoresearch/presets/save-reliability.ts:1-26]() | 100% pass rate for "Save as CLI" pipeline | `src/cli.ts`, `src/discovery.ts`, `src/registry.ts`, `skills/`, `autoresearch/save-tasks.json` |
| `skill-quality` | Refine AI agent adapter authoring capabilities | `skills/` |
| `v2ex-reliability` | Platform reliability for V2EX tasks | `clis/v2ex/`, `autoresearch/v2ex-tasks.json` |
| `zhihu-reliability` | Platform reliability for Zhihu tasks | `clis/zhihu/`, `autoresearch/zhihu-tasks.json` |
| `combined` | Aggregate cross-domain reliability | Multi-scope aggregate |

Sources: [autoresearch/presets/index.ts:1-23](), [autoresearch/presets/save-reliability.ts:1-26]()

Sources: [autoresearch/commands/run.ts:1-12](), [autoresearch/presets/save-reliability.ts:1-26](), [autoresearch/presets/index.ts:1-23](), [src/autoresearch-run.test.ts:1-23](), [autoresearch/eval-save.ts:1-181](), [autoresearch/eval-browse.ts:1-81](), [autoresearch/eval-publish.ts:1-139](), [autoresearch/eval-skill.ts:1-40](), [autoresearch/browse-tasks.json:1-12](), [autoresearch/publish-tasks.json:1-20]()

---

# Page: Observation and Tracing System

# Observation and Tracing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/boss/chatlist.js](clis/boss/chatlist.js)
- [clis/boss/chatmsg.js](clis/boss/chatmsg.js)
- [clis/boss/utils.js](clis/boss/utils.js)
- [clis/boss/utils.test.js](clis/boss/utils.test.js)
- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/commanderAdapter.test.ts](src/commanderAdapter.test.ts)
- [src/commanderAdapter.ts](src/commanderAdapter.ts)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/download/progress.test.ts](src/download/progress.test.ts)
- [src/download/progress.ts](src/download/progress.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/logger.ts](src/logger.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/output.test.ts](src/output.test.ts)
- [src/output.ts](src/output.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)
- [tests/e2e/management.test.ts](tests/e2e/management.test.ts)

</details>



The Observation and Tracing System in OpenCLI provides detailed insights into command execution, especially for browser-based operations. It captures various events during a command's lifecycle, stores them in a ring buffer, and allows for their export as a trace artifact. This system is crucial for debugging adapters, understanding unexpected behavior, and diagnosing issues within the browser automation layer.

## Purpose and Scope

This section documents the `src/observation/` subsystem, explaining how different types of `ObservationEvent` streams (action, network, console, screenshot, state, error) are captured. It covers the `ObservationScope` for contextualizing events, the use of a ring-buffer for efficient storage, and how sessions are managed. We will also explore the process of exporting these artifacts, the role of `ObservationTraceReceipt`, and how the `--trace` flag and diagnostic environment variables enable and control tracing.

Sources: [src/execution.ts:37-38]()

## Observation Event Streams

OpenCLI captures several types of events during command execution, providing a comprehensive view of what transpired. These events are categorized as follows:

*   **Action Events**: Represent user-like interactions with the browser, such as clicks, typing, navigation, and evaluations.
*   **Network Events**: Detail HTTP requests and responses made by the browser, including URLs, methods, statuses, and timings.
*   **Console Events**: Capture messages logged to the browser's console (e.g., `console.log`, `console.error`).
*   **Screenshot Events**: Record visual snapshots of the browser page at critical moments, aiding in visual debugging.
*   **State Events**: Track changes in the browser's internal state or the adapter's execution context.
*   **Error Events**: Log any errors or exceptions encountered during execution.

These events are structured to provide rich metadata, including timestamps, event types, and specific details relevant to the event.

Sources: [src/execution.ts:37-38]()

## ObservationScope

The `ObservationScope` is a key mechanism for organizing and contextualizing observation events. It allows events to be grouped logically, typically corresponding to a specific operation or a segment of an adapter's execution. When an event is emitted, it's associated with the currently active scope, creating a hierarchical trace. This helps in understanding the flow of execution and pinpointing the origin of issues.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAction["User Action (Click/Type)"]
        NetReq["Network Request"]
        Visual["Visual Snapshot"]
    end

    subgraph "CodeEntitySpace"
        Scope["ObservationScope"]
        ActionEvent["ActionEvent"]
        NetworkEvent["NetworkEvent"]
        ScreenshotEvent["ScreenshotEvent"]
        ConsoleEvent["ConsoleEvent"]
        StateEvent["StateEvent"]
        ErrorEvent["ErrorEvent"]
    end

    UserAction -.-> ActionEvent
    NetReq -.-> NetworkEvent
    Visual -.-> ScreenshotEvent

    Scope --> ActionEvent
    Scope --> NetworkEvent
    Scope --> ConsoleEvent
    Scope --> ScreenshotEvent
    Scope --> StateEvent
    Scope --> ErrorEvent
```
Title: "ObservationScope and Event Streams Mapping"
Sources: [src/execution.ts:37-38]()

## Ring Buffer and Session Management

Observation events are stored in a ring buffer implementation to manage memory usage efficiently. A ring buffer has a fixed size, and when it becomes full, the oldest events are overwritten by new ones. This ensures that only the most recent and relevant events are retained, preventing unbounded memory growth during long-running or verbose tracing sessions.

Each command execution that involves browser interaction can be associated with an `ObservationSession` [src/execution.ts:37-38](). This session encapsulates all events captured during that specific command's execution. The `ObservationSession` manages the lifecycle of the ring buffer and provides methods for adding events.

```mermaid
graph TD
    A["CommandExecution"] --> B["ObservationSession"]
    B --> C["RingBuffer"]
    C -- "Add Event" --> D["ObservationEvent"]
    D -- "OldestEventsOverwritten" --> C
```
Title: "Ring Buffer and Observation Session"
Sources: [src/execution.ts:37-38]()

## Artifact Export and ObservationTraceReceipt

When tracing is enabled, the captured observation events can be exported as a trace artifact. This artifact is a JSON file containing all the events, which can then be used for post-mortem analysis. The `exportObservationSession` function [src/execution.ts:37-38]() is responsible for this process.

Upon successful export, an `ObservationTraceReceipt` is generated. This receipt contains metadata about the exported trace, such as its file path. This receipt is then attached to any `CliError` that occurs during the command execution using error handling helpers [src/execution.ts:29-29](). This allows users to easily locate the relevant trace file when an error occurs.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Exec["executeCommand()"]
        Session["ObservationSession"]
        Export["exportObservationSession()"]
        Receipt["ObservationTraceReceipt"]
        Error["CliError"]
        Attach["attachTraceReceipt()"]
    end

    Exec --> Session
    Session --> Export
    Export --> Receipt
    Receipt --> Attach
    Attach --> Error
```
Title: "Trace Artifact Export and Error Attachment"
Sources: [src/execution.ts:29-39]()

## Tracing with --trace Flag and OPENCLI_DIAGNOSTIC

The tracing system is controlled by the `--trace` flag and execution environment variables.

### --trace Flag

The `--trace` flag can be passed to OpenCLI commands. It is handled by `normalizeTraceMode` [src/execution.ts:47-52](), which supports three modes:

*   `off` (default): No tracing is performed.
*   `on`: Tracing is enabled, and a trace artifact is always exported.
*   `retain-on-failure`: Tracing is enabled, but the trace artifact is only exported if the command fails.

### OPENCLI_DIAGNOSTIC Environment Variable

Setting diagnostic flags enables a more verbose diagnostic mode. This flag triggers additional health checks and can influence how errors are reported and logged through the underlying logger [src/main.ts:1-167]().

### Trace Integration in Command Execution

The command execution entry point is where tracing is initiated [src/execution.ts:1-11](). It checks the trace mode and, if enabled, creates an `ObservationSession`. All subsequent browser operations within that command's execution will then emit events to this session's ring buffer.

```mermaid
graph TD
    A["User runs command with --trace"] --> B["executeCommand()"]
    B -- "normalizeTraceMode()" --> C["TraceMode"]
    C -- "'on' or 'retain-on-failure'" --> D["new ObservationSession()"]
    D --> E["Browser Operations"]
    E -- "Emit events" --> F["ObservationSession.addEvent()"]
    F --> G["RingBuffer"]
    B -- "Command finishes or errors" --> H{"Should Export?"}
    H -- "Yes" --> I["exportObservationSession()"]
    I --> J["Trace Artifact"]
    J --> K["ObservationTraceReceipt"]
    K -- "attachTraceReceipt()" --> L["CliError"]
```
Title: "Trace System Data Flow"
Sources: [src/execution.ts:1-52]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser.test.ts](src/browser.test.ts)
- [src/browser/bridge.ts](src/browser/bridge.ts)
- [src/browser/daemon-client.test.ts](src/browser/daemon-client.test.ts)
- [src/browser/discover.ts](src/browser/discover.ts)
- [src/browser/index.ts](src/browser/index.ts)
- [src/constants.ts](src/constants.ts)
- [src/daemon-utils.ts](src/daemon-utils.ts)
- [src/daemon.test.ts](src/daemon.test.ts)
- [src/daemon.ts](src/daemon.ts)
- [src/doctor.test.ts](src/doctor.test.ts)
- [src/doctor.ts](src/doctor.ts)

</details>



This page provides a high-level reference for all configuration mechanisms in OpenCLI: the daemon endpoints that enable browser automation [src/daemon.ts:1-21](), environment variables that control runtime behavior [src/constants.ts:1-13](), and the adapter/manifest schemas that define command structures [src/doctor.ts:16-16](). 

As a PARENT page, this document outlines the configuration surfaces and links to dedicated child pages for detailed specifications.

- For daemon endpoints, auto-start behavior, and multi-profile Chrome routing, see [Daemon and Profile Configuration](#7.1).
- For environment variables, timeout defaults, and diagnostic flags, see [Environment Variables](#7.2).
- For `cli()` adapter definitions, manifest entries, and validation rules, see [Adapter and Manifest Schema](#7.3).

## Configuration Architecture Overview

OpenCLI manages configuration through three distinct tiers: runtime daemon connectivity, environment overrides, and static/dynamic adapter schemas. 

### Configuration Flow Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>OPENCLI_*"]
        Manifest["cli-manifest.json<br/>Fast Path Registry"]
        UserAdapters["User Adapters<br/>~/.opencli/clis/"]
        BuiltinAdapters["Built-in Adapters<br/>clis/"]
    end

    subgraph "Core Registry & Execution"
        Registry["Registry<br/>src/registry.ts"]
        Discovery["Discovery Engine<br/>src/discovery.ts"]
        Exec["executeCommand()<br/>src/execution.ts"]
    end

    subgraph "Runtime Connectivity"
        Daemon["Daemon<br/>localhost:19825"]
        Bridge["BrowserBridge<br/>src/browser/bridge.ts"]
        Extension["Browser Bridge Extension<br/>WebSocket/HTTP"]
    end

    Manifest -->|loadFromManifest()| Discovery
    UserAdapters -->|discoverClisFromFs()| Discovery
    BuiltinAdapters -->|discoverClisFromFs()| Discovery
    Discovery -->|registerCommand()| Registry

    Registry -->|CliCommand| Exec
    EnvVars -->|Timeouts/Flags| Exec

    Exec -->|browserSession()| Bridge
    Bridge -->|JSON-RPC| Daemon
    Daemon <-->|WebSocket| Extension
```

**Sources:** [src/discovery.ts:94-122](), [src/registry.ts:1-20](), [src/browser/bridge.ts:18-51]()

## Configuration Summary

| Configuration Surface | Primary Purpose | Scope & Storage | Key Code Reference |
| :--- | :--- | :--- | :--- |
| **Daemon Endpoints** | Micro-daemon communication between CLI and Browser Bridge extension. | Localhost TCP port `19825` [src/constants.ts:5-6]() | [src/daemon.ts:1-21]() |
| **Environment Variables** | Override timeouts, verbosity, CDP targets, and sessions. | Process Environment (`process.env`) | [src/constants.ts:1-27]() |
| **Adapter Manifest** | Fast-path caching of adapter metadata to accelerate CLI startup. | `cli-manifest.json` | [src/doctor.ts:16-16]() |
| **JS/TS Adapters** | Programmatic definitions of commands, pipelines, and schemas. | `clis/` and `~/.opencli/clis/` | [src/registry.ts:1-50]() |

**Sources:** [src/constants.ts:1-27](), [src/daemon.ts:1-21](), [src/registry.ts:1-50]()

## Daemon and Profile Configuration

The OpenCLI micro-daemon runs locally on `localhost:19825` [src/constants.ts:5-6]() to coordinate commands between the CLI execution context and the Chrome extension. It enforces strict security boundaries using custom headers (`X-OpenCLI: 1`) and origin verification [src/daemon.ts:8-16]().

For detailed information regarding HTTP/WebSocket endpoints (`/ping`, `/status`, `/logs`, `/shutdown`, `/command`, `/ext`), idle timeouts, context isolation, and `opencli profile` management, see [Daemon and Profile Configuration](#7.1).

**Sources:** [src/constants.ts:5-6](), [src/daemon.ts:8-21]()

## Environment Variables

OpenCLI behavior is adjustable via standard environment variables. These govern connection parameters, browser timeout ceilings, debug logging, and end-to-end test execution flags.

For a comprehensive catalog of variables (including `OPENCLI_PROFILE`, `OPENCLI_WINDOW`, `OPENCLI_SITE_SESSION`, `OPENCLI_CLOSE_OWNED_TAB`, `OPENCLI_SITE_SLOTS`, and `OPENCLI_CDP_ENDPOINT`) with their default values from `src/constants.ts`, see [Environment Variables](#7.2).

**Sources:** [src/constants.ts:1-27]()

## Adapter and Manifest Schema

Adapters define how websites are converted into structured CLI commands. They are registered via the `cli()` function [src/registry.ts:1-30]() and compiled into `cli-manifest.json` for fast startup.

For the complete field specifications, validation logic in `src/validate.ts`, shadowing and ejection semantics, and plugin manifest requirements, see [Adapter and Manifest Schema](#7.3).

**Sources:** [src/registry.ts:1-30](), [src/doctor.ts:16-16]()

---

### Bridge: Configuration to Code Entities

```mermaid
classDiagram
    class Registry {
        +Map<string, CliCommand> _registry
        +cli(CliOptions): CliCommand
        +getRegistry(): Map<string, CliCommand>
        +fullName(cmd: Pick<BaseCliCommand, 'site' | 'name'>): string
        +strategyLabel(cmd: CliCommand): string
        -normalizeCommand(cmd: RawCliCommand): CliCommand
    }
    class CliCommand {
        +string site
        +string name
        +Strategy strategy
        +Arg[] args
        +string source
        +boolean browser
        +string navigateBefore
        +string description
        +CommandAccess access
        +string[] columns
        +string defaultFormat
        +string modulePath
        +string sourceFile
    }
    class DaemonStatus {
        +boolean ok
        +number pid
        +number uptime
        +boolean extensionConnected
        +number memoryMB
        +number port
    }
    class ManifestEntry {
        +string site
        +string name
        +string modulePath
        +string strategy
        +string sourceFile
        +string description
        +string access
        +Arg[] args
        +string[] columns
    }
    class Discovery {
        +discoverClis(...dirs: string[]): Promise<void>
        +loadFromManifest(manifestPath: string, clisDir: string): Promise<boolean>
        +discoverClisFromFs(dir: string): Promise<void>
    }

    ManifestEntry --> Registry : loadFromManifest()
    Registry --> CliCommand : stores
    Discovery ..> Registry : registerCommand()
    Discovery ..> ManifestEntry : reads
    Registry "1" -- "1..*" CliCommand : contains
    ManifestEntry "1" -- "1" CliCommand : maps to
```

**Sources:** [src/registry.ts:1-170](), [src/discovery.ts:95-149]()

---

# Page: Daemon and Profile Configuration

# Daemon and Profile Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/browser-bridge.md](docs/guide/browser-bridge.md)
- [docs/guide/troubleshooting.md](docs/guide/troubleshooting.md)
- [docs/zh/guide/browser-bridge.md](docs/zh/guide/browser-bridge.md)
- [extension/dist/background.js](extension/dist/background.js)
- [extension/src/background.test.ts](extension/src/background.test.ts)
- [extension/src/background.ts](extension/src/background.ts)
- [extension/src/cdp.test.ts](extension/src/cdp.test.ts)
- [extension/src/cdp.ts](extension/src/cdp.ts)
- [extension/src/protocol.ts](extension/src/protocol.ts)
- [src/browser.test.ts](src/browser.test.ts)
- [src/browser/bridge.ts](src/browser/bridge.ts)
- [src/browser/cdp.test.ts](src/browser/cdp.test.ts)
- [src/browser/cdp.ts](src/browser/cdp.ts)
- [src/browser/daemon-client.test.ts](src/browser/daemon-client.test.ts)
- [src/browser/daemon-client.ts](src/browser/daemon-client.ts)
- [src/browser/discover.ts](src/browser/discover.ts)
- [src/browser/index.ts](src/browser/index.ts)
- [src/browser/page.test.ts](src/browser/page.test.ts)
- [src/browser/page.ts](src/browser/page.ts)
- [src/commands/daemon.test.ts](src/commands/daemon.test.ts)
- [src/commands/daemon.ts](src/commands/daemon.ts)
- [src/daemon-utils.ts](src/daemon-utils.ts)
- [src/daemon.test.ts](src/daemon.test.ts)
- [src/daemon.ts](src/daemon.ts)
- [src/doctor.test.ts](src/doctor.test.ts)
- [src/doctor.ts](src/doctor.ts)
- [src/types.ts](src/types.ts)

</details>



The OpenCLI daemon serves as the central HTTP/WebSocket bridge between the Node.js CLI process and the Chrome Browser Extension [src/daemon.ts:2-6](). It manages browser session lifecycles, serializes write operations, isolates multi-profile Chrome contexts, and protects against cross-site request forgery (CSRF).

## Purpose and Scope

The daemon is designed to run locally as a zero-config background service [src/browser/daemon-lifecycle.ts:31-45](). It listens on loopback and acts as a translation layer, turning CLI commands into JSON-RPC / CDP commands executed inside the user's logged-in Chrome browser via the extension [src/daemon.ts:2-6]().

**Key Implementation Responsibilities:**
- **Auto-Start**: Automatically spawned by the CLI on the first browser-dependent invocation [src/browser/daemon-lifecycle.ts:31-45]().
- **Persistence & Idle Shutdown**: Stays resident until an explicit shutdown request, package uninstall, or signal termination [src/daemon.ts:17-21]().
- **Security & Origin Filtering**: Enforces strict origin checking and custom request headers to block unauthorized web page access [src/daemon.ts:8-16]().
- **Multi-Profile Isolation**: Manages multiple concurrent Chrome extension connections using unique `contextId` identifiers [extension/src/background.ts:37-52]().

Sources: [src/daemon.ts:2-21](), [src/browser/daemon-lifecycle.ts:31-45](), [extension/src/background.ts:37-52]()

## Connection, Network Settings, and Lifecycle

The daemon binds exclusively to localhost on port `19825` [src/daemon.ts:48-52]().

| Setting | Default Value | Environment Variable | Description |
|---------|---------------|----------------------|-------------|
| **Daemon Port** | `19825` | `OPENCLI_DAEMON_PORT` | Local TCP port for daemon HTTP and WebSocket listeners [src/daemon.ts:48-52](). |
| **Daemon Host** | `localhost` | N/A | Restricted loopback interface for isolation [extension/src/protocol.ts:121-121](). |
| **Extension WS URL** | `ws://localhost:19825/ext` | N/A | WebSocket endpoint where the Browser Bridge background worker registers [extension/src/protocol.ts:122-122](). |
| **Health Ping URL** | `http://localhost:19825/ping` | N/A | Lightweight probe endpoint used before opening WebSockets [extension/src/protocol.ts:124-124](). |

Sources: [src/daemon.ts:48-52](), [extension/src/protocol.ts:120-124]()

## Security, CSRF, and Origin Protections

To protect the browser bridge from browser-based attacks (such as malicious websites executing local CLI operations via fetch), the daemon implements defense-in-depth security checks:

1. **Origin Verification**: The request handler inspects incoming `Origin` headers. Non-extension browser origins are rejected; Node.js CLI requests (which lack an `Origin` header) are permitted [src/daemon.ts:8-9]().
2. **Custom Header Requirement**: All mutating HTTP requests must include the `X-OpenCLI: 1` header [src/daemon.ts:10-11](). Because browsers block cross-origin requests from setting custom headers without a CORS preflight, and the daemon denies arbitrary CORS headers, web pages cannot invoke daemon APIs [src/daemon.ts:10-11](), [src/browser/daemon-client.test.ts:49-49]().
3. **Restricted CORS**: CORS headers are only emitted for `/ping`, and solely when requested by the valid Browser Bridge extension origin [src/daemon.ts:12-13](), [src/daemon-utils.ts:31-38]().
4. **Payload Limits**: Incoming POST bodies are strictly capped at 1 MB to mitigate memory exhaustion risks [src/daemon.ts:14-14]().

Sources: [src/daemon.ts:8-16](), [src/daemon-utils.ts:31-38](), [src/browser/daemon-client.test.ts:49-49]()

## Daemon HTTP and WebSocket API Endpoints

The daemon exposes a concise API surface for operational control and command tunneling:

- **`GET /ping`**: A fast, minimal health-check endpoint probed by the extension prior to WebSocket connection attempts [extension/src/background.ts:121-124]().
- **`GET /status`**: Returns operational telemetry including PID, uptime, memory utilization, connected profiles, and extension status [src/daemon.ts:228-243]().
- **`GET /logs`**: Retrieves the in-memory ring buffer holding recent log entries forwarded from the browser extension [src/daemon.ts:117-118]().
- **`POST /shutdown`**: Triggers a graceful shutdown sequence, terminating the daemon process [src/commands/daemon.ts:41]().
- **`POST /command`**: The primary command execution endpoint. Accepts payloads, validates write leases or site slots, routes to the appropriate browser profile via WebSocket, and waits for completion [src/daemon.ts:268-285](), [src/browser/daemon-client.ts:174-210]().
- **`GET /ext`**: The WebSocket upgrade endpoint used by the extension background script to maintain a persistent bi-directional control stream [extension/src/protocol.ts:122-122]().

Sources: [src/daemon.ts:117-118](), [src/daemon.ts:228-285](), [extension/src/background.ts:121-124](), [src/browser/daemon-client.ts:174-210](), [src/commands/daemon.ts:41]()

Title: "DaemonCommandRoutingFlow"
```mermaid
graph TD
    subgraph "CLI_Space"
        CLI["Page.goto (src/browser/page.ts)"]
        Client["sendCommandFull (src/browser/daemon-client.ts)"]
    end

    subgraph "Daemon_Process"
        Server["handleRequest (src/daemon.ts)"]
        Route["resolveExtensionConnection (src/daemon.ts)"]
        Lease["SessionLeaseRegistry (src/daemon.ts)"]
    end

    subgraph "Extension_Space"
        Worker["background.ts (extension/src/background.ts)"]
        CDP["cdp.ts (extension/src/cdp.ts)"]
    end

    CLI --> Client
    Client -->|"POST /command"| Server
    Server --> Route
    Route --> Lease
    Lease -->|"WebSocket"| Worker
    Worker --> CDP
```
Sources: [src/browser/page.ts:95-98](), [src/browser/daemon-client.ts:78-90](), [src/daemon.ts:159-173](), [extension/src/background.ts:4-13]()

## Multi-Chrome-Profile Context IDs and Aliasing

OpenCLI supports connecting multiple Chrome browser profiles simultaneously to a single local daemon instance [src/daemon.ts:54-62]().

- **Context Isolation**: Each browser extension instance generates and persists a random 8-character `contextId` in `chrome.storage.local` [extension/src/background.ts:20-52]().
- **Profile Aliasing**: Users can manage friendly names for these profiles using `opencli profile` commands, mapping human-readable identifiers to underlying `contextId` strings [src/doctor.ts:14-14]() (see also `src/browser/profile.ts`).
- **Route Resolution**: When a command is dispatched, `resolveExtensionConnection()` evaluates the requested `contextId` or falls back to the configured default profile, returning structured profile-required or profile-disconnected errors if ambiguity arises [src/daemon.ts:159-173]().

Title: "ProfileContextResolutionFlow"
```mermaid
graph TD
    subgraph "CLI_Configuration"
        Profile["resolveProfileSelection (src/browser/profile.ts)"]
        RouteParams["profileRouteParams (src/browser/profile.ts)"]
    end

    subgraph "Daemon_Dispatcher"
        Health["getDaemonHealth (src/browser/daemon-transport.js)"]
        ResolveConn["resolveExtensionConnection (src/daemon.ts)"]
    end

    subgraph "Extension_Storage"
        Storage["getCurrentContextId (extension/src/background.ts)"]
    end

    Storage -->|"contextId"| ResolveConn
    Profile --> RouteParams
    RouteParams --> Health
    Health --> ResolveConn
```
Sources: [src/browser/profile.ts](), [src/doctor.ts:14-14](), [src/daemon.ts:159-173](), [extension/src/background.ts:38-59]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/constants.ts](src/constants.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)

</details>



This page documents all environment variables recognized by OpenCLI, their default values, implementation details, and how they control system behavior. Environment variables in OpenCLI manage browser connection and command timeouts, profile routing, session persistence, site slot scheduling, CDP endpoints, debugging flags, and diagnostic recording.

Sources: [src/runtime.ts:1-82](), [src/execution.ts:1-39](), [src/constants.ts:1-27]()

---

## Overview

OpenCLI uses environment variables to configure runtime behavior across the CLI process, the local daemon, and the browser automation bridge.

| Variable | Type | Default | Purpose |
|----------|------|---------|---------|
| `OPENCLI_BROWSER_CONNECT_TIMEOUT` | int | 45 | Timeout for daemon startup and extension connection (seconds) [src/runtime.ts:68-68]() |
| `OPENCLI_BROWSER_COMMAND_TIMEOUT` | int | 60 | Default timeout for individual browser commands (seconds) [src/execution.ts:209-211]() |
| `OPENCLI_PROFILE` | string | `default` | Selects the active Chrome profile context ID [src/browser/profile.ts:1-30]() |
| `OPENCLI_WINDOW` | string | adapter-specific | Controls window visibility (`foreground` or `background`) [src/runtime.ts:61-75]() |
| `OPENCLI_SITE_SESSION` | string | command-specific | Controls site session lifecycle (`ephemeral` or `persistent`) [src/registry.ts:30-30]() |
| `OPENCLI_CLOSE_OWNED_TAB` | bool | `true` | Determines whether owned automation tabs are closed upon command completion [src/execution.ts:1-39]() |
| `OPENCLI_SITE_SLOTS` | int | 5 | Concurrency slot limit for parallel site operations [src/site-slots.ts:1-40]() |
| `OPENCLI_CDP_ENDPOINT` | string | - | Direct DevTools Protocol URL override for Electron or remote Chrome [src/runtime.ts:13-13]() |
| `OPENCLI_CDP_TARGET` | string | - | Filters CDP targets by URL substring [src/runtime.ts:55-58]() |
| `OPENCLI_VERBOSE` | boolean | `false` | Enables detailed debug logging and internal JSON-RPC tracing [src/main.ts:1-167]() |
| `DEBUG_SNAPSHOT` | boolean | `false` | Outputs raw DOM snapshot debugging information [src/execution.ts:1-39]() |
| `OPENCLI_DIAGNOSTIC` | boolean | `false` | Enables observation recording for failed commands [src/execution.ts:37-37]() |
| `OPENCLI_E2E` | boolean | `false` | Enables end-to-end test execution flags and bypasses [src/execution.ts:1-39]() |

Sources: [src/runtime.ts:1-82](), [src/execution.ts:1-39](), [src/site-slots.ts:1-40]()

---

## Connection and Timeout Variables

### OPENCLI_BROWSER_CONNECT_TIMEOUT
* **Purpose:** Bounds the time OpenCLI waits for the local daemon process to spawn and for the Browser Bridge extension to complete its connection handshake.
* **Implementation:** Default value is 45 seconds, defined via `DEFAULT_BROWSER_CONNECT_TIMEOUT` [src/runtime.ts:4-6](). Bound into `IBrowserFactory.connect()` [src/runtime.ts:55-58]() during session establishment.
* **Sources:** [src/runtime.ts:4-6](), [src/runtime.ts:55-58]()

### OPENCLI_BROWSER_COMMAND_TIMEOUT
* **Purpose:** Sets the maximum execution ceiling for individual browser-backed adapter actions or pipeline steps.
* **Implementation:** Defaults to 60 seconds (`DEFAULT_BROWSER_COMMAND_TIMEOUT`) [src/runtime.ts:4-6](). Enforced via `runWithTimeout` [src/execution.ts:100-153]() to prevent hanging network requests or frozen DOM evaluations.
* **Sources:** [src/runtime.ts:4-6](), [src/execution.ts:100-153]()

### OPENCLI_EXTENSION_LOCK_TIMEOUT
* **Purpose:** Controls the extension-side window idle timeout before automation lease locks are forcefully released.
* **Implementation:** Managed inside the background service worker to reclaim inactive extension tabs [src/runtime.ts:1-82]().
* **Sources:** [src/runtime.ts:1-82]()

---

## Profile, Session, and Concurrency Variables

### OPENCLI_PROFILE
* **Purpose:** Selects the target Chrome profile context ID (`contextId`) for multi-account isolation and profile switching.
* **Implementation:** Resolved by `resolveProfileSelection()` and `profileRouteParams()` [src/execution.ts:32-32]() to pass profile route parameters to `BrowserBridge.connect()` [src/runtime.ts:55-58]().
* **Sources:** [src/execution.ts:32-32](), [src/runtime.ts:55-58]()

### OPENCLI_WINDOW
* **Purpose:** Overrides the default browser window mode (`foreground` or `background`) for automation tasks.
* **Implementation:** Passed to `BrowserWindowMode` [src/runtime.ts:17-17]() options in `browserSession()` [src/runtime.ts:60-82]() to determine whether launched Chrome windows are minimized/headless or visible.
* **Sources:** [src/runtime.ts:17-17](), [src/runtime.ts:60-82]()

### OPENCLI_SITE_SESSION
* **Purpose:** Controls whether a site adapter uses an `ephemeral` (one-shot tab per command) or `persistent` (reused across successive commands) session [src/registry.ts:30-30]().
* **Implementation:** Read during session lease acquisition in `acquireSiteSlot()` and `releaseSiteSessionLease()` [src/execution.ts:34-34]().
* **Sources:** [src/registry.ts:30-30](), [src/execution.ts:34-34]()

### OPENCLI_CLOSE_OWNED_TAB
* **Purpose:** Determines whether OpenCLI automatically closes automation tabs that it created and owned upon command termination.
* **Implementation:** Checked during cleanup phases in command execution to preserve or prune tabs [src/execution.ts:1-39]().
* **Sources:** [src/execution.ts:1-39]()

### OPENCLI_SITE_SLOTS
* **Purpose:** Controls concurrency limits for parallel site requests and operations.
* **Implementation:** Parsed and enforced by slot policy helpers in `src/site-slots.ts` [src/site-slots.ts:1-40]() with default limits (`SLOT_WAIT_DEFAULT_MS`, `MAX_SLOT_DELAY_MS`) [src/execution.ts:33-33]().
* **Sources:** [src/execution.ts:33-33](), [src/site-slots.ts:1-40]()

---

## CDP and Transport Variables

### OPENCLI_CDP_ENDPOINT
* **Purpose:** Bypasses the default `BrowserBridge` extension transport and connects directly to a manual Chrome DevTools Protocol URL (such as an Electron app or remote debugging instance).
* **Implementation:** Read by `getBrowserFactory()` [src/runtime.ts:12-15]() to return `CDPBridge` instead of `BrowserBridge`.
* **Sources:** [src/runtime.ts:12-15]()

### OPENCLI_CDP_TARGET
* **Purpose:** Filters available CDP targets by matching a URL substring (e.g., target page inspection in multi-window environments).
* **Implementation:** Passed into CDP connection options during target discovery [src/runtime.ts:55-58]().
* **Sources:** [src/runtime.ts:55-58]()

---

## Debugging and Diagnostic Variables

### OPENCLI_VERBOSE
* **Purpose:** Enables verbose diagnostic logging across CLI execution and daemon communication.
* **Implementation:** Triggers detailed internal trace output and JSON-RPC message logging [src/main.ts:1-167]().
* **Sources:** [src/main.ts:1-167]()

### DEBUG_SNAPSHOT
* **Purpose:** Forces the generation and output of raw DOM snapshot debugging artifacts.
* **Implementation:** Checked by observation and snapshot subsystems to dump tree payloads on evaluation failures [src/execution.ts:1-39]().
* **Sources:** [src/execution.ts:1-39]()

### OPENCLI_DIAGNOSTIC
* **Purpose:** Enables flight recorder observation recording (`ObservationSession`) [src/execution.ts:37-37]() to capture network logs, actions, and states upon command errors.
* **Implementation:** Initializes `ObservationSession` and exports trace receipts via `exportObservationSession()` [src/execution.ts:37-37]().
* **Sources:** [src/execution.ts:37-37]()

### OPENCLI_E2E
* **Purpose:** Flags test execution environments to adjust timeouts, mock behaviors, or bypass certain extension checks.
* **Implementation:** Evaluated across test harnesses and execution routines [src/execution.ts:1-39]().
* **Sources:** [src/execution.ts:1-39]()

---

## Environment Variable Propagation Flow

Title: "Environment_Variable_Propagation_Flow"
```mermaid
graph TD
    subgraph "Environment_Space"
        E_PROF["OPENCLI_PROFILE"]
        E_WIN["OPENCLI_WINDOW"]
        E_SESS["OPENCLI_SITE_SESSION"]
        E_SLOTS["OPENCLI_SITE_SLOTS"]
        E_CDP["OPENCLI_CDP_ENDPOINT"]
        E_VERB["OPENCLI_VERBOSE"]
        E_DIAG["OPENCLI_DIAGNOSTIC"]
    end

    subgraph "Code_Entity_Space"
        MAIN["src/main.ts"]
        EXEC["src/execution.ts"]
        RUNTIME["src/runtime.ts"]
        PROFILE["src/browser/profile.ts"]
        SLOTS["src/site-slots.ts"]
        DAEMON["src/browser/daemon-client.ts"]
        OBS["src/observation/index.ts"]
    end

    E_PROF --> PROFILE --> RUNT["src/runtime.ts::browserSession"]
    E_WIN --> EXEC --> RUNTIME
    E_SESS --> EXEC --> DAEMON
    E_SLOTS --> SLOTS --> EXEC
    E_CDP --> RUNTIME --> FACT["src/runtime.ts::getBrowserFactory"]
    E_VERB --> MAIN
    E_DIAG --> EXEC --> OBS
```
Sources: [src/execution.ts:32-38](), [src/runtime.ts:12-78](), [src/site-slots.ts:1-40]()

---

## Variable to Code Entity Mapping

Title: "Variable_to_Code_Entity_Mapping"
```mermaid
graph LR
    subgraph "Variables"
        V_PROF["OPENCLI_PROFILE"]
        V_CDP["OPENCLI_CDP_ENDPOINT"]
        V_SLOTS["OPENCLI_SITE_SLOTS"]
        V_DIAG["OPENCLI_DIAGNOSTIC"]
    end

    subgraph "Entities"
        C_PROF["src/browser/profile.ts::resolveProfileSelection"]
        C_FACT["src/runtime.ts::getBrowserFactory"]
        C_SLOTS["src/site-slots.ts::acquireSiteSlot"]
        C_OBS["src/observation/index.ts::ObservationSession"]
    end

    V_PROF --> C_PROF
    V_CDP --> C_FACT
    V_SLOTS --> C_SLOTS
    V_DIAG --> C_OBS
```
Sources: [src/execution.ts:32-38](), [src/runtime.ts:12-15](), [src/site-slots.ts:1-40]()

---

## Setting Variables

### Unix-like (Bash/Zsh)
```bash
# Set active profile and force foreground window
export OPENCLI_PROFILE=work
export OPENCLI_WINDOW=foreground
export OPENCLI_DIAGNOSTIC=1
opencli bilibili hot
```

### Windows (PowerShell)
```powershell
$env:OPENCLI_PROFILE="work"
$env:OPENCLI_WINDOW="foreground"
$env:OPENCLI_DIAGNOSTIC="1"
opencli bilibili hot
```

Sources: [src/execution.ts:32-38](), [src/runtime.ts:12-78]()

---

# Page: Adapter and Manifest Schema

# Adapter and Manifest Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cli-manifest.json](cli-manifest.json)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/adapters/index.md](docs/adapters/index.md)
- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [skills/opencli-usage/SKILL.md](skills/opencli-usage/SKILL.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/download/index.test.ts](src/download/index.test.ts)
- [src/download/index.ts](src/download/index.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/node-network.test.ts](src/node-network.test.ts)
- [src/node-network.ts](src/node-network.ts)
- [src/pipeline/steps/download.ts](src/pipeline/steps/download.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)
- [src/validate.test.ts](src/validate.test.ts)
- [src/validate.ts](src/validate.ts)
- [src/verify.ts](src/verify.ts)

</details>



This page provides complete schema documentation for adapter definitions (`cli()` registrations) and `cli-manifest.json` entries in OpenCLI. It serves as a technical reference for all fields, types, and validation rules used by the engine to register, validate, and execute commands, along with adapter shadowing, ejection semantics, and plugin manifest structures.

Sources: [src/registry.ts:1-191](), [src/build-manifest.ts:1-184](), [src/discovery.ts:1-165]()

## Adapter Definition Schema

Adapters are authored using TypeScript and registered programmatically via the `cli()` function (`src/registry.ts`). They define metadata, argument schemas, execution strategies, and either a direct `func` or a declarative `pipeline`.

### Schema Overview Diagram

The following diagram bridges natural language adapter definitions to the code entity space, illustrating how `cli()` options map to `CliCommand` and `ManifestEntry` interfaces during compilation.

Title: Adapter Definition to Registry Compilation Flow
```mermaid
graph TB
    subgraph "Natural Language Space (Adapter Authoring)"
        AdapterSource["TypeScript Adapter Source<br/>clis/<site>/<name>.ts"]
    end

    subgraph "Code Entity Space"
        CliFunc["cli(opts: CliOptions)<br/>src/registry.ts"]
        NormalizeCmd["normalizeCommand(cmd)<br/>src/registry.ts"]
        RegistryMap["_registry: Map<string, CliCommand><br/>globalThis.__opencli_registry__"]
        
        subgraph "CliCommand Interface"
            Site["site: string"]
            Name["name: string"]
            Access["access: CommandAccess"]
            Strategy["strategy: Strategy"]
            Func["func?: BrowserCommandFunc | NonBrowserCommandFunc"]
            Pipeline["pipeline?: Record<string, unknown>[]"]
            Args["args: Arg[]"]
        end
    end
    
    AdapterSource --> CliFunc
    CliFunc --> NormalizeCmd
    NormalizeCmd --> RegistryMap
    RegistryMap --> Site
    RegistryMap --> Name
    RegistryMap --> Access
    RegistryMap --> Strategy
    RegistryMap --> Func
    RegistryMap --> Pipeline
    RegistryMap --> Args
```
Sources: [src/registry.ts:37-92](), [src/registry.ts:131-157](), [src/registry.ts:184-207]()

### Complete Field Reference

The following options are accepted by `cli()` and stored on the `CliCommand` interface (`src/registry.ts`).

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `site` | `string` | ✅ | - | Site identifier (e.g., `12306`, `bilibili`, `reddit`) |
| `name` | `string` | ✅ | - | Command name (e.g., `search`, `hot`, `login`) |
| `access` | `'read' \| 'write'` | ✅ | - | Permission level for the command |
| `description` | `string` | ❌ | `""` | Human-readable command description |
| `domain` | `string` | ❌ | `undefined` | Target website domain for cookie context |
| `strategy` | `Strategy` | ❌ | `COOKIE`* | Auth strategy: `public`, `local`, `cookie`, `intercept`, `ui` |
| `browser` | `boolean` | ❌ | derived | Whether command requires a browser session |
| `args` | `Arg[]` | ❌ | `[]` | Array of [Arg Definitions](#args-schema) |
| `pipeline` | `array` | ❌** | `undefined` | Array of declarative pipeline step objects |
| `func` | `function` | ❌** | `undefined` | TypeScript execution handler: `func(page, args, debug)` or `func(args, debug)` |
| `columns` | `string[]` | ❌ | `undefined` | Default columns for table output formatting |
| `navigateBefore`| `boolean \| string` | ❌ | derived | Pre-navigation behavior control |
| `aliases` | `string[]` | ❌ | `undefined` | Alternative names for the command |
| `defaultFormat` | `string` | ❌ | `undefined` | Preferred output format (e.g., `table`, `json`, `md`) |
| `siteSession` | `'ephemeral' \| 'persistent'` | ❌ | `persistent` | Lifecycle mode of the browser session |
| `defaultWindowMode` | `'foreground' \| 'background'` | ❌ | `undefined` | Default browser window mode for UI-heavy UX |
| `example` | `string` | ❌ | `undefined` | Canonical invocation shown in agent-facing help |
| `footerExtra` | `(kwargs: CommandArgs) => string` | ❌ | `undefined` | Function to add extra text to command footers |
| `validateArgs` | `(kwargs: CommandArgs) => void` | ❌ | `undefined` | Custom argument validation hook |

\* Defaults to `COOKIE` for browser commands, `PUBLIC` for non-browser commands [src/registry.ts:188]().
\** Required either `func` or `pipeline`.

Sources: [src/registry.ts:37-92](), [src/registry.ts:131-157]()

---

## Manifest Schema and Compilation (`cli-manifest.json`)

To achieve instant cold starts without parsing filesystem TypeScript files at startup, OpenCLI compiles adapter definitions into `cli-manifest.json` using `src/build-manifest.ts`.

### Manifest Compilation Flow Diagram

Title: Manifest Compilation and Fast-Path Discovery
```mermaid
graph TB
    subgraph "Natural Language Space (Source Files)"
        TSFiles["clis/**/*.ts<br/>src/build-manifest.ts"]
    end

    subgraph "Code Entity Space"
        LoadEntries["loadManifestEntries()<br/>src/build-manifest.ts"]
        ManifestEntries["ManifestEntry[]<br/>src/manifest-types.ts"]
        DiskManifest["cli-manifest.json"]
        FastPathDiscovery["loadFromManifest()<br/>src/discovery.ts"]
        LazyImport["_lazy: true<br/>_modulePath: string"]
    end
    
    TSFiles --> LoadEntries
    LoadEntries --> ManifestEntries
    ManifestEntries --> DiskManifest
    DiskManifest --> FastPathDiscovery
    FastPathDiscovery --> LazyImport
```
Sources: [src/build-manifest.ts:110-131](), [src/discovery.ts:122-156](), [src/manifest-types.ts:1-25]()

### `ManifestEntry` Interface Reference

The compiled `cli-manifest.json` contains an array of `ManifestEntry` objects with the following schema:

| Field | Type | Description |
|-------|------|-------------|
| `site` | `string` | Site namespace |
| `name` | `string` | Command identifier |
| `access` | `'read' \| 'write'` | Command access level |
| `strategy` | `string` | Lowercased auth strategy name |
| `browser` | `boolean` | Resolved browser requirement flag |
| `modulePath` | `string` | Relative path to compiled `.js` module for lazy loading |
| `sourceFile` | `string` | Relative path to original source file |
| `navigateBefore` | `boolean \| string` | Pre-navigation instruction |
| `args` | `ManifestEntry['args']` | Serialized argument definitions |
| `columns` | `string[]` | Default table output columns |
| `siteSession` | `SiteSessionMode` | Ephemeral or persistent session policy |
| `pipeline` | `Record<string, unknown>[]` | Serialized pipeline steps |

Sources: [src/build-manifest.ts:110-131](), [src/manifest-types.ts:1-25]()

---

## Argument Schema and Coercion

Arguments are defined in the `args` array and processed by `coerceAndValidateArgs` in `src/execution.ts` as well as Commander adapters.

### Argument Field Reference

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `name` | `string` | - | Argument identifier (kebab-case recommended) |
| `type` | `string` | `"str"` | Data type: `str`, `int`, `number`, `bool`, `boolean` |
| `default` | `any` | `undefined` | Default fallback value if omitted |
| `required` | `boolean` | `false` | Throws `ArgumentError` if missing |
| `valueRequired` | `boolean` | `false` | Requires value for named options (`--option <val>`) |
| `positional` | `boolean` | `false` | Treated as a positional CLI argument |
| `help` | `string` | `""` | Description for CLI help text |
| `choices` | `string[]` | `undefined` | Restricts input to allowed literal choices |

Sources: [src/registry.ts:15-24](), [src/execution.ts:53-97]()

---

## Strategy, Authentication, and Browser Routing

The `Strategy` enum determines authentication strategy and routing behavior. During registration, `normalizeCommand()` (`src/registry.ts`) decodes the strategy into execution flags (`browser` and `navigateBefore`).

### Strategy Enum Definitions
- `PUBLIC`: Anonymous network requests. No browser session required. [src/registry.ts:8]()
- `LOCAL`: Local environment / file access. No browser session. [src/registry.ts:9]()
- `COOKIE`: Browser session required, reuses stored session cookies. [src/registry.ts:10]()
- `INTERCEPT`: Browser session required, intercepts background XHR/Fetch traffic. [src/registry.ts:11]()
- `UI`: Browser session required, interacts directly with the DOM. [src/registry.ts:12]()

Sources: [src/registry.ts:7-13](), [src/registry.ts:184-207]()

---

## Validation Engine

Validation is performed statically during manifest compilation (`src/build-manifest.ts`) and dynamically via `validateClisWithTarget()` in `src/validate.ts`.

### Key Validation Checks
1. **Access Level**: Commands must explicitly define `access: 'read'` or `access: 'write'`. [src/registry.ts:185]()
2. **Session Lifecycle**: `siteSession` must be either `'ephemeral'` or `'persistent'`. [src/registry.ts:186]()
3. **Execution Handler**: Commands must provide either a `func`, a `pipeline`, or be loaded via lazy manifest entries. [src/validate.ts:114-117]()
4. **Argument Consistency**: `coerceAndValidateArgs` validates types (`int`, `boolean`, `choices`), while `validateCommand` checks for duplicate argument names and misordered positional arguments. [src/execution.ts:53-97](), [src/validate.ts:120-134]()
5. **Net-Deletion Safety Net**: `build-manifest.ts` checks against net-deletions vs existing manifests to prevent accidental removal of commands unless `--allow-removals` is passed. [src/build-manifest.ts:12-23]()

Sources: [src/registry.ts:184-219](), [src/validate.ts:84-137](), [src/execution.ts:53-97](), [src/build-manifest.ts:12-23]()

---

## Adapter Shadowing, Eject, and Reset Semantics

OpenCLI supports layered discovery across built-in adapters, user-installed adapters (`~/.opencli/clis/`), and plugins (`~/.opencli/plugins/`).

- **Shadowing**: User adapters placed in `~/.opencli/clis/<site>/<cmd>.ts` automatically shadow built-in adapters with the same `site/name` signature during registration (`src/discovery.ts`).
- **Eject (`opencli adapter eject <site>`)**: Copies official built-in adapters into the user CLI directory (`~/.opencli/clis/<site>/`), making them fully editable.
- **Reset (`opencli adapter reset <site>`)**: Removes local user overrides and restored upstream package defaults.

Sources: README.md:116-121, [src/discovery.ts:96-124]()

---

## Plugin Manifest Fields

Plugins extend OpenCLI by registering custom adapters and hooks via an `opencli-plugin.json` manifest located in plugin packages under `~/.opencli/plugins/`.

- **Plugin Structure**: Packages declare module entry points, compatibility version ranges, and host bindings.
- **Symlinking & Resolution**: Host bindings are linked into `~/.opencli/node_modules/@jackwener/opencli` to ensure shared registry instance integration (`globalThis.__opencli_registry__`).

Sources: [src/discovery.ts:43-83](), [src/discovery.ts:123]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/uiverse/_shared.js](clis/uiverse/_shared.js)
- [clis/uiverse/_shared.test.js](clis/uiverse/_shared.test.js)
- [clis/uiverse/code.js](clis/uiverse/code.js)
- [clis/uiverse/preview.js](clis/uiverse/preview.js)
- [docs/guide/browser-bridge.md](docs/guide/browser-bridge.md)
- [docs/guide/troubleshooting.md](docs/guide/troubleshooting.md)
- [docs/zh/guide/browser-bridge.md](docs/zh/guide/browser-bridge.md)
- [src/browser/bridge-readiness.test.ts](src/browser/bridge-readiness.test.ts)
- [src/browser/bridge-readiness.ts](src/browser/bridge-readiness.ts)
- [src/browser/daemon-lifecycle.ts](src/browser/daemon-lifecycle.ts)
- [src/browser/daemon-transport.ts](src/browser/daemon-transport.ts)
- [src/browser/errors.test.ts](src/browser/errors.test.ts)
- [src/browser/errors.ts](src/browser/errors.ts)
- [src/commands/daemon.test.ts](src/commands/daemon.test.ts)
- [src/commands/daemon.ts](src/commands/daemon.ts)

</details>



This wiki page provides high-level troubleshooting guidance, error taxonomy, and an FAQ for OpenCLI. It serves as a parent page linking to detailed documentation on specific error codes, exit statuses, and performance optimization techniques.

**Child Pages:**
- [Common Errors and Exit Codes](#8.1) — Error taxonomy and sysexits exit codes (66 empty result, 69 bridge down, 75 timeout/session busy, 77 auth required, 78 config error), CliError subclasses, and fixes.
- [Performance Optimization](#8.2) — Tuning: strategy choice, manifest fast path and lazy loading, slot pools, sessions, and stealth tradeoffs.

---

## System Health and Diagnostics

The primary entry point for diagnosing environment and bridge issues is `opencli doctor`, which verifies the background daemon status, Chrome extension connectivity, and live bridge evaluation [src/doctor.ts:81-101]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        HealthCheck["System Health Check"]
        DaemonService["Background Micro-Daemon"]
        BrowserExtension["Browser Bridge Extension"]
    end

    subgraph "Code Entity Space"
        DoctorFn["src/doctor.ts:runBrowserDoctor"]
        TransportFn["src/browser/daemon-transport.ts:fetchDaemonStatus"]
        BridgeConnect["src/browser/bridge.ts:BrowserBridge"]
    end

    HealthCheck --> DoctorFn
    DoctorFn --> TransportFn
    TransportFn --> BridgeConnect
    BridgeConnect --> BrowserExtension
```
Sources: [src/doctor.ts:81-123](), [src/browser/bridge.ts:28-53](), [src/browser/daemon-transport.ts:69-82]()

---

## Unified Error Taxonomy and Exit Codes

OpenCLI maps runtime failures to standard sysexits-based error classes via `CliError` subclasses [src/errors.ts:25-57](). For detailed breakdowns of each exit code, error handling flows, and recovery steps, see [Common Errors and Exit Codes](#8.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        CommandFailure["Runtime Command Failure"]
        ErrorClassification["Transient vs Permanent Classification"]
        ExitMapping["Standard Unix Exit Code"]
    end

    subgraph "Code Entity Space"
        CliErrorClass["src/errors.ts:CliError"]
        ClassifyBrowser["src/browser/errors.ts:classifyBrowserError"]
        AuthErrorClass["src/errors.ts:AuthRequiredError"]
    end

    CommandFailure --> CliErrorClass
    CliErrorClass --> AuthErrorClass
    CommandFailure --> ClassifyBrowser
```
Sources: [src/errors.ts:25-115](), [src/browser/errors.ts:88-114]()

---

## Performance Tuning Overview

Adapter execution speed and resource consumption depend on strategy choices, manifest pre-loading, and browser session caching. For optimization parameters, cache tuning, and concurrency limits, see [Performance Optimization](#8.2).

Sources: [clis/_shared.js:1-49](), [src/browser/daemon-transport.ts:1-101]()

---

## Frequently Asked Questions

### Q: Why does OpenCLI use YAML and TypeScript adapters?
**A:** YAML provides a declarative syntax for simple pipeline adapters, while TypeScript supports complex state manipulation, direct `IPage` usage, and custom handlers. For details, see [Adapters and the Registry](#2.1).

### Q: How do I resolve a "Stale daemon" warning?
**A:** When the CLI version changes, OpenCLI checks the background daemon version and attempts an automated graceful shutdown or `SIGKILL` fallback [src/browser/daemon-lifecycle.ts:105-136](). You can also manually manage it using `opencli daemon stop` [src/commands/daemon.ts:19-27]().

### Q: Does OpenCLI store or transmit my login credentials?
**A:** No. OpenCLI interacts directly with your existing Chrome profile sessions via the Browser Bridge extension [docs/guide/browser-bridge.md:3-5](). Credentials never leave the local browser environment.

Sources: [src/browser/daemon-lifecycle.ts:105-136](), [src/commands/daemon.ts:19-27](), [docs/guide/browser-bridge.md:1-5]()

---

# Page: Common Errors and Exit Codes

# Common Errors and Exit Codes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/uiverse/_shared.js](clis/uiverse/_shared.js)
- [clis/uiverse/_shared.test.js](clis/uiverse/_shared.test.js)
- [clis/uiverse/code.js](clis/uiverse/code.js)
- [clis/uiverse/preview.js](clis/uiverse/preview.js)
- [src/browser.test.ts](src/browser.test.ts)
- [src/browser/bridge-readiness.test.ts](src/browser/bridge-readiness.test.ts)
- [src/browser/bridge-readiness.ts](src/browser/bridge-readiness.ts)
- [src/browser/bridge.ts](src/browser/bridge.ts)
- [src/browser/daemon-client.test.ts](src/browser/daemon-client.test.ts)
- [src/browser/daemon-lifecycle.ts](src/browser/daemon-lifecycle.ts)
- [src/browser/daemon-transport.ts](src/browser/daemon-transport.ts)
- [src/browser/discover.ts](src/browser/discover.ts)
- [src/browser/errors.test.ts](src/browser/errors.test.ts)
- [src/browser/errors.ts](src/browser/errors.ts)
- [src/browser/index.ts](src/browser/index.ts)
- [src/commanderAdapter.test.ts](src/commanderAdapter.test.ts)
- [src/commanderAdapter.ts](src/commanderAdapter.ts)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/daemon-utils.ts](src/daemon-utils.ts)
- [src/daemon.test.ts](src/daemon.test.ts)
- [src/daemon.ts](src/daemon.ts)
- [src/doctor.test.ts](src/doctor.test.ts)
- [src/doctor.ts](src/doctor.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/output.test.ts](src/output.test.ts)
- [src/output.ts](src/output.ts)
- [tests/e2e/management.test.ts](tests/e2e/management.test.ts)

</details>



This page defines the error taxonomy, sysexits-based exit codes, `CliError` subclasses, and resolution strategies implemented across OpenCLI. It serves as a reference for diagnosing failures in CLI execution, micro-daemon connectivity, browser bridge communication, and adapter pipelines.

---

## Exit Code Taxonomy and Mapping

OpenCLI follows Unix conventions (`sysexits.h`) for process exit codes to allow scripts and AI agents to reliably classify failures and determine whether to retry, re-authenticate, or report configuration errors.

| Exit Code | Constant / Name | Description & Associated Subclasses |
| :--- | :--- | :--- |
| `0` | `SUCCESS` [src/errors.ts:27-27]() | Command completed successfully with data or expected output. |
| `1` | `GENERIC_ERROR` [src/errors.ts:28-28]() | Unexpected runtime errors, selector mismatches, or plugin failures (`CommandExecutionError`, `SelectorError`, `PluginError`). |
| `2` | `USAGE_ERROR` [src/errors.ts:29-29]() | Invalid CLI arguments, missing required positional parameters (`ArgumentError`). |
| `66` | `EMPTY_RESULT` [src/errors.ts:30-30]() | The command pipeline executed successfully, but returned no data (`EmptyResultError`). |
| `69` | `SERVICE_UNAVAIL` [src/errors.ts:31-31]() | Daemon is not running, Chrome extension is disconnected, or adapter failed to load (`BrowserConnectError`, `AdapterLoadError`). |
| `75` | `TEMPFAIL` [src/errors.ts:32-32]() | Temporary failure, command timeout, or session lease contention (`TimeoutError`, `SessionBusyError`). |
| `77` | `NOPERM` [src/errors.ts:33-33]() | Missing authentication, expired cookies, or WAF/login wall (`AuthRequiredError`, `LoginWallError`). |
| `78` | `CONFIG_ERROR` [src/errors.ts:34-34]() | Invalid configuration schema or shadowed user adapters (`ConfigError`). |
| `130` | `INTERRUPTED` [src/errors.ts:35-35]() | Process terminated by user via `Ctrl-C` (`SIGINT`). |

Sources: [src/errors.ts:26-36]()

---

## Error Hierarchy and Code Entities

The error handling system centers around the base class `CliError`, which binds a machine-readable error code, an actionable hint, and a Unix process exit code.

**Error Taxonomy Architecture**
```mermaid
graph TB
    subgraph "Base Class [src/errors.ts]"
        CliError["CliError"]
    end

    subgraph "Sysexits Mapping"
        CliError -->|"Exit 69"| BrowserConnectError["BrowserConnectError [src/errors.ts]"]
        CliError -->|"Exit 77"| AuthRequiredError["AuthRequiredError [src/errors.ts]"]
        CliError -->|"Exit 75"| TimeoutError["TimeoutError [src/errors.ts]"]
        CliError -->|"Exit 75"| SessionBusyError["SessionBusyError [src/errors.ts]"]
        CliError -->|"Exit 66"| EmptyResultError["EmptyResultError [src/errors.ts]"]
        CliError -->|"Exit 77"| LoginWallError["LoginWallError [src/errors.ts]"]
        CliError -->|"Exit 78"| ConfigError["ConfigError [src/errors.ts]"]
        CliError -->|"Exit 2"| ArgumentError["ArgumentError [src/errors.ts]"]
    end

    subgraph "Browser Classification [src/browser/errors.ts]"
        BrowserConnectError --> classifyBrowserError["classifyBrowserError()"]
        classifyBrowserError -->|"extension-transient"| RetryDaemon["Daemon Client Retry"]
        classifyBrowserError -->|"target-navigation"| RetryPage["Page Settle Retry"]
        classifyBrowserError -->|"non-retryable"| FatalError["Permanent Failure"]
    end
```
Sources: [src/errors.ts:42-186](), [src/browser/errors.ts:17-114]()

---

## Browser Connection and Bridge Errors (Exit 69)

Browser automation relies on the micro-daemon running on `localhost:19825` and the Browser Bridge Chrome extension [src/daemon.ts:20-20]().

### "Browser Bridge extension not connected"
* **Cause:** The daemon is reachable, but no active WebSocket connection exists from the Chrome extension.
* **Fix:** Verify the extension is loaded and enabled in `chrome://extensions`. Run `opencli doctor` to inspect extension health [src/doctor.ts:127-160]().

### "Daemon is not running" & Stale Daemons
* **Cause:** The daemon process is absent or running an older binary version incompatible with the current CLI `PKG_VERSION` [src/doctor.ts:115-132]().
* **Fix:** Force restart the daemon service using `opencli daemon restart` [src/doctor.ts:131-132]() or kill stale background nodes.

Sources: [src/doctor.ts:81-160](), [src/browser/bridge.ts:26-51]()

---

## Authentication and WAF Errors (Exit 77)

### AuthRequiredError
* **Cause:** Thrown when an adapter requiring authenticated cookies or HTTP headers (`Strategy.COOKIE` or `Strategy.HEADER`) executes without a valid user session [src/errors.ts:104-115]().
* **Fix:** Open the corresponding Chrome profile, navigate to the target domain, and complete manual login [src/doctor.ts:145-148]().

### LoginWallError
* **Cause:** A JSON/API endpoint returned HTML instead of structured data (e.g., Cloudflare challenge, CAPTCHA page, or redirect to login) [src/errors.ts:186-200]().
* **Fix:** Inspect `bodyPreview` within the error payload, open the URL in a headed browser window, and resolve the challenge manually [src/errors.ts:186-201]().

Sources: [src/errors.ts:104-115](), [src/errors.ts:186-201]()

---

## Resource, Timeout, and Concurrency Errors (Exit 75)

### SessionBusyError
* **Cause:** Raised by `SessionLeaseRegistry` when a write command attempts to execute against a persistent site session already locked by an in-flight command [src/daemon.ts:95-95](), [src/errors.ts:139-143]().
* **Fix:** Wait for the active background operation to complete, or specify a distinct `--session <name>` slot.

### TimeoutError & CDP Timeouts
* **Cause:** Command execution or a Chrome DevTools Protocol (CDP) request exceeded `OPENCLI_BROWSER_COMMAND_TIMEOUT` [src/errors.ts:117-126](), [extension/src/cdp.ts:96-98]().
* **Fix:** Inspect the target tab for blocking native dialogs (`alert()`, `print()`), or increase the timeout limit via CLI flags [src/commanderAdapter.ts:112-119]().

Sources: [src/errors.ts:117-143](), [src/daemon.ts:95-107](), [src/browser/daemon-client.ts:121-126]()

---

## Result and Parsing Errors (Exit 66 & Unknown Results)

### EmptyResultError
* **Cause:** The adapter pipeline finished executing without populating any items, often due to DOM structure changes or invalid selectors [src/errors.ts:145-154]().
* **Fix:** Verify adapter selectors against the current site UI or check authentication status [src/errors.ts:150-150]().

### COMMAND_RESULT_UNKNOWN
* **Cause:** A background daemon command completed without a well-formed success or failure envelope, leaving the outcome ambiguous.
* **Fix:** Inspect daemon logs via `opencli daemon status` or run with `-v` (verbose) to output diagnostic payloads [src/commanderAdapter.ts:107-110]().

Sources: [src/errors.ts:145-154](), [src/commanderAdapter.ts:120-141]()

---

## Configuration and Adapter Shadowing Errors (Exit 78)

### ConfigError and Adapter Shadows
* **Cause:** Malformed local configuration structures or user-defined adapters in `~/.opencli/clis/` shadowing built-in adapters (`AdapterShadow`) [src/doctor.ts:16-16](), [src/errors.ts:98-102]().
* **Fix:** Run `opencli adapter check` or `opencli adapter eject/reset` to resolve shadowed namespace conflicts.

Sources: [src/doctor.ts:16-16](), [src/errors.ts:98-102](), [src/adapter-shadow.js]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cli-manifest.json](cli-manifest.json)
- [clis/reddit/subscribed.js](clis/reddit/subscribed.js)
- [clis/reddit/subscribed.test.js](clis/reddit/subscribed.test.js)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/adapters/index.md](docs/adapters/index.md)
- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [skills/opencli-usage/SKILL.md](skills/opencli-usage/SKILL.md)
- [src/browser/stealth.test.ts](src/browser/stealth.test.ts)
- [src/browser/stealth.ts](src/browser/stealth.ts)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/interceptor.ts](src/interceptor.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/pipeline/steps/browser.ts](src/pipeline/steps/browser.ts)
- [src/pipeline/steps/fetch.test.ts](src/pipeline/steps/fetch.test.ts)
- [src/pipeline/steps/fetch.ts](src/pipeline/steps/fetch.ts)
- [src/pipeline/steps/transform.ts](src/pipeline/steps/transform.ts)
- [src/pipeline/template.test.ts](src/pipeline/template.test.ts)
- [src/pipeline/template.ts](src/pipeline/template.ts)
- [src/pipeline/transform.test.ts](src/pipeline/transform.test.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)
- [src/utils.test.ts](src/utils.test.ts)
- [src/utils.ts](src/utils.ts)

</details>



This document provides technical guidance on optimizing OpenCLI adapter performance. It covers strategy tier selection, browser overhead minimization, the impact of the manifest fast path, slot pools, session management, and human-delay/stealth tradeoffs.

## Purpose and Scope

OpenCLI's performance is primarily determined by the authentication strategy and the level of browser interaction required. Latency ranges from ~1 second for public APIs to ~15+ seconds for complex UI automation. This page explains how to choose the right strategy, minimize overhead in `src/execution.ts` [src/execution.ts:100-153](), leverage the manifest fast-path for instant cold starts [src/discovery.ts:100-116](), configure slot pools, and understand session persistence.

## Strategy-Based Performance Tiers

The most significant performance factor is the `Strategy` chosen in the adapter definition (`src/registry.ts`). OpenCLI implements a hierarchy that trades execution speed for access capability.

### Performance Comparison Matrix

| Tier | Strategy | Typical Latency | Mechanism | Use Case | Browser Required |
|------|----------|----------------|-----------|----------|------------------|
| 1 | `PUBLIC` | ~1 second | Node.js `fetch` | Public APIs (no auth) | ❌ No |
| 2 | `LOCAL` | ~1 second | Local endpoint | Dev tools / Local CLIs | ❌ No |
| 3 | `COOKIE` | ~7 seconds | `page.evaluate` with XHR | Cookie-based auth | ✅ Yes |
| 4 | `INTERCEPT`| ~10 seconds | `page.intercept` | Complex signing/WBI | ✅ Yes |
| 5 | `UI` | ~15+ seconds | DOM Automation | Scraping (no API) | ✅ Yes |

**Sources:** [src/registry.ts:7-13](), [src/registry.ts:184-189](), [src/discovery.ts:35-39]()

### Strategy Selection and Code Entities

The following diagram maps natural language requirements to specific code entities in the `Strategy` enum and execution flow.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        ReqPublic["No Auth Needed"]
        ReqCookie["Need Browser Cookies"]
        ReqStore["Need Vuex/Pinia State"]
        ReqDOM["No API Available"]
    end

    subgraph "Code_Entity_Space"
        S_PUBLIC["Strategy.PUBLIC (src/registry.ts)"]
        S_COOKIE["Strategy.COOKIE (src/registry.ts)"]
        S_INTERCEPT["Strategy.INTERCEPT (src/registry.ts)"]
        S_UI["Strategy.UI (src/registry.ts)"]
        
        Exec["runCommand() (src/execution.ts)"]
        RunCmd["runCommandFunc() (src/execution.ts)"]
    end

    ReqPublic --> S_PUBLIC
    ReqCookie --> S_COOKIE
    ReqStore --> S_INTERCEPT
    ReqDOM --> S_UI

    S_PUBLIC --> Exec
    S_COOKIE --> Exec
    S_INTERCEPT --> Exec
    S_UI --> Exec
    
    Exec --> RunCmd
```

**Sources:** [src/registry.ts:7-13](), [src/execution.ts:100-153](), [src/execution.ts:155-157]()

---

## Fast-Path Registration and Lazy Loading

OpenCLI optimizes cold-start performance by avoiding full filesystem scans and heavy module imports during command discovery.

### Manifest Fast-Path
The `discoverClis` function first attempts to load from a pre-compiled `cli-manifest.json` [src/discovery.ts:100-116](). This manifest, compiled by `src/build-manifest.ts` [src/build-manifest.ts:3-10](), contains metadata for all commands, allowing the CLI to register them instantly without reading individual adapter files. This is checked via `getCompletionsFromManifest` in the ultra-fast startup path [src/main.ts:63-91]().

### Lazy Module Loading
When a command is registered via the manifest, it is marked as `_lazy: true` [src/discovery.ts:150-152](). The actual JavaScript module is only imported at execution time within `runCommand` [src/execution.ts:107-139](). This ensures that a system with hundreds of adapters only pays the I/O cost for the specific adapter being executed.

### Hot-Reload Performance
In development or daemon mode, OpenCLI tracks the `mtime` of loaded user adapter files [src/execution.ts:41-42](). If a file changes, the cache is invalidated, and it is re-imported with a timestamp query string to bypass the Node.js module cache [src/execution.ts:109-124]().

**Sources:** [src/discovery.ts:100-116](), [src/discovery.ts:122-161](), [src/execution.ts:41-44](), [src/execution.ts:107-139](), [src/build-manifest.ts:3-10](), [src/main.ts:63-91]()

---

## Browser Overhead, Slot Pools, and Render-Dependent Commands

Browser-based commands incur initialization overhead. OpenCLI manages concurrency and resource usage through slot pools and render-dependent execution controls.

### Browser Connection Lifecycle

```mermaid
sequenceDiagram
    participant CLI as "runCommand (src/execution.ts)"
    participant Runtime as "browserSession (src/runtime.ts)"
    participant BrowserFactory as "getBrowserFactory (src/runtime.ts)"
    participant Bridge as "BrowserBridge / CDPBridge"
    
    CLI->>BrowserFactory: getBrowserFactory()
    BrowserFactory-->>CLI: new BrowserFactory()
    CLI->>Runtime: browserSession(Factory, fn, opts)
    Runtime->>Bridge: connect(opts)
    Note over Bridge: Negotiates with Daemon/Extension or CDP
    Bridge-->>Runtime: IPage instance
    
    Runtime->>CLI: fn(page)
    CLI->>CLI: runCommandFunc / executePipeline
    
    Note over CLI: page.evaluate / page.navigate
    
    CLI-->>Runtime: Result
    Runtime->>Bridge: close()
```

**Sources:** [src/runtime.ts:12-15](), [src/runtime.ts:60-82](), [src/execution.ts:100-153]()

### Slot Pools (`src/site-slots.ts`)
To prevent overwhelming target websites or exhausting browser tabs, OpenCLI implements a site slot scheduler via `acquireSiteSlot` [src/execution.ts:34-34](). Slot policies limit concurrent executions per domain, preventing rate limits and anti-bot trigger thresholds while queuing excessive parallel requests safely.

### Render-Dependent Commands and Windows
Commands that require DOM rendering or user interaction specify `defaultWindowMode` (`foreground` or `background`) [src/registry.ts:72-73](). Foreground windows incur extra compositor overhead but are necessary for UI strategies and CAPTCHA handling, whereas background windows speed up headless-like automated extractions.

**Sources:** [src/execution.ts:33-34](), [src/runtime.ts:17-18](), [src/registry.ts:72-73]()

---

## Persistent vs. Ephemeral Sessions

OpenCLI supports two distinct session lifecycles for browser-backed commands, dictating memory overhead and auth preservation.

### Session Modes (`SiteSessionMode`)
- **Persistent (`persistent`)**: Reuses an existing tab lease across multiple commands for the same site [src/registry.ts:30-30](). This eliminates repeated navigation and cookie-loading overhead, making it ideal for multi-step workflows.
- **Ephemeral (`ephemeral`)**: Cleans up and releases the tab and its resources immediately upon command completion. It prevents memory leaks and session pollution when executing one-off tasks.

**Sources:** [src/registry.ts:30-30](), [src/registry.ts:70-71]()

---

## Pagination Delays and Human-Delay/Stealth Tradeoffs

Scraping large result sets requires balancing throughput speed against rate limits and bot detection mechanisms.

### Stealth and Anti-Detection
OpenCLI incorporates browser stealth configurations (`src/browser/stealth.ts`) to mask automation properties (such as removing `navigator.webdriver`). While essential for high-security sites, stealth execution adds slight startup initialization costs.

### Pagination and Human Delays
Hardcoded busy loops are avoided in favor of stability checks, but paginated scraping commands often require intentional inter-page delays. Tuning `--limit` parameters alongside step pacing prevents triggers from IP rate limiters and WAF challenge walls.

**Sources:** [src/browser/stealth.ts:1-15]()

---

## Pipeline Performance Tuning Summary

1. **Argument Validation First**: Always use `coerceAndValidateArgs` before initializing a browser session [src/execution.ts:53-98](). This prevents unnecessary browser startup costs for invalid inputs.
2. **Strategy Selection**: Prefer `PUBLIC` strategies when unauthenticated APIs are available to avoid heavy browser overhead.
3. **Manifest Fast-Path**: Ensure `cli-manifest.json` is generated for production deployments to skip filesystem scanning overhead [src/discovery.ts:100-116](), [src/build-manifest.ts:3-10]().

**Sources:** [src/execution.ts:53-98](), [src/discovery.ts:100-116](), [src/build-manifest.ts:3-10]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/plugins.md](docs/guide/plugins.md)
- [docs/zh/guide/plugins.md](docs/zh/guide/plugins.md)
- [src/plugin-path.test.ts](src/plugin-path.test.ts)
- [src/plugin-path.ts](src/plugin-path.ts)
- [src/plugin-runtime.test.ts](src/plugin-runtime.test.ts)
- [src/plugin-runtime.ts](src/plugin-runtime.ts)
- [src/plugin.test.ts](src/plugin.test.ts)
- [src/plugin.ts](src/plugin.ts)

</details>



This page provides a high-level overview of the OpenCLI plugin system, which enables users and authors to extend the core CLI with third-party adapters and custom commands. Plugins are discovered at startup and treated as first-class commands, supporting the same features as built-in adapters, including multiple authentication strategies and output formats. 

For end-user installation and management commands, see [Installing and Managing Plugins](#9.1). For authoring guides, manifests, and scaffolding, see [Creating Plugins](#9.2).

---

## Plugin Lifecycle and Installation Pipeline

The plugin system manages the entire lifecycle of an external adapter, from source resolution to local execution. Plugins are stored in the `OPENCLI_HOME` directory, specifically within `~/.opencli/plugins/` [src/discovery.js:15]().

When installing or updating a plugin, OpenCLI executes a sequential pipeline to ensure the package is safely retrieved, validated, linked against the host, transpiled, and promoted.

**Installation Pipeline (Natural Language to Code Entity Space)**

```mermaid
graph TD
    Start["opencli plugin install <source>"]
    Parse["_parseSource()<br/>src/plugin.test.ts"]
    Clone["_cloneGitRepo() / _copyLocalDir()<br/>src/plugin.ts"]
    Validate["_validatePluginStructure()<br/>src/plugin.ts"]
    Deps["_installDependencies() (npm install)<br/>src/plugin.ts"]
    Link["linkHostOpencli()<br/>src/plugin-runtime.ts"]
    Transpile["_transpileTS() (esbuild)<br/>src/plugin.ts"]
    Promote["_promoteDir() (Move to plugins/)<br/>src/plugin.ts"]
    Lock["_writeLockFile()<br/>src/plugin.ts"]

    Start --> Parse
    Parse --> Clone
    Clone --> Validate
    Validate --> Deps
    Deps --> Link
    Link --> Transpile
    Transpile --> Promote
    Promote --> Lock
```

Sources: [src/plugin.ts:1330-1415](), [src/plugin.test.ts:48-174](), [src/plugin-runtime.ts:34-72]()

---

## Plugin Architecture and Monorepo Support

### Manifest and Version Tracking
Plugins can include an `opencli-plugin.json` manifest file at the root to declare metadata, descriptions, and compatibility ranges [docs/guide/plugins.md:51-62](). Installed versions, source descriptors, and commit hashes are tracked globally via a lock file located at `~/.opencli/plugins.lock.json` [src/plugin.ts:38-40](), [docs/guide/plugins.md:137-140]().

**Manifest and Lock Structure (Natural Language to Code Entity Space)**

```mermaid
classDiagram
    class PluginManifest {
        +String name
        +String version
        +String opencli
        +String description
        +Map~String, SubPluginEntry~ plugins
    }
    class SubPluginEntry {
        +String path
        +String version
        +String opencli
        +Boolean disabled
    }
    class LockEntry {
        +PluginSourceRecord source
        +String commitHash
        +String installedAt
    }
    PluginManifest *-- SubPluginEntry : "monorepo support"
    LockEntry --o PluginManifest : "tracked in plugins.lock.json"
```

Sources: [src/plugin.ts:38-57](), [docs/guide/plugins.md:51-71]()

### Monorepo Support
OpenCLI supports multi-plugin repositories (monorepos) where a single repository contains multiple distinct sub-plugins [docs/guide/plugins.md:74-82](). 
- The parent repository is cloned once into `~/.opencli/monorepos/` [src/plugin.ts:42-45](), [docs/guide/plugins.md:115]().
- Each active sub-plugin is symlinked into `~/.opencli/plugins/` based on its declarative path [docs/guide/plugins.md:116]().
- Safety checks in `managedPluginPath` ensure that plugin directory names and monorepo configurations cannot escape their managed roots [src/plugin-path.ts:5-17]().

Sources: [src/plugin.ts:42-45](), [src/plugin-path.ts:5-17](), [docs/guide/plugins.md:74-136]()

---

## Authoring and Host Integration

### Host Symlink Mechanism
To ensure that TypeScript and JavaScript plugins interact with the correct runtime interfaces of the host application, `linkHostOpencli` establishes a symlink from the host's `@jackwener/opencli` package root into the plugin's `node_modules/@jackwener/opencli` directory [src/plugin-runtime.ts:34-72](). This guarantees that registry imports like `import { cli } from '@jackwener/opencli/registry'` resolve correctly [docs/guide/plugins.md:191-199]().

Sources: [src/plugin-runtime.ts:34-72](), [src/plugin.test.ts:24-64]()

---

## Child Pages

- **[Installing and Managing Plugins](#9.1)** — End-user guide covering `opencli plugin install/list/update/uninstall`, lock files, `OPENCLI_HOME` layouts, and discovery.
- **[Creating Plugins](#9.2)** — Author guide covering scaffolding, `opencli-plugin.json` manifests, monorepo structures, esbuild transpilation, and safety rules.

---

# Page: Installing and Managing Plugins

# Installing and Managing Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [docs/guide/plugins.md](docs/guide/plugins.md)
- [docs/zh/guide/plugins.md](docs/zh/guide/plugins.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/plugin-path.test.ts](src/plugin-path.test.ts)
- [src/plugin-path.ts](src/plugin-path.ts)
- [src/plugin-runtime.test.ts](src/plugin-runtime.test.ts)
- [src/plugin-runtime.ts](src/plugin-runtime.ts)
- [src/plugin.test.ts](src/plugin.test.ts)
- [src/plugin.ts](src/plugin.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)

</details>



This page serves as the end-user technical guide for OpenCLI's plugin system. It details the plugin lifecycle management commands (`opencli plugin install/list/update/uninstall`), parsing of various installation sources (GitHub, generic git URLs, and local paths), storage layout under `OPENCLI_HOME`, version tracking via `plugins.lock.json`, monorepo symlink handling, and command discovery integration.

---

## 1. Plugin Architecture and Storage Layout (`OPENCLI_HOME`)

OpenCLI stores all third-party plugins, monorepo clones, and locking state inside the user's home directory under the `.opencli` layout (`OPENCLI_HOME`). 

### Core Storage Paths
- **Plugins Directory**: `~/.opencli/plugins/` (defined by `PLUGINS_DIR` in `src/discovery.ts`) contains active plugins or symlinks pointing to monorepo sub-plugins [src/discovery.ts:26]().
- **Monorepos Directory**: `~/.opencli/monorepos/` (returned by `getMonoreposDir()`) holds full local git clones of multi-plugin repositories [src/plugin.ts:43-45]().
- **Lock File**: `~/.opencli/plugins.lock.json` (returned by `getLockFilePath()`) tracks exact commit hashes, installation timestamps, and source records for reproducibility [src/plugin.ts:38-40]().

### Discovery and Transpilation
During cold startup, `discoverPlugins()` scans `PLUGINS_DIR` for subdirectories [src/main.ts:121](). Because standard production Node.js cannot execute TypeScript files directly, plugins containing `.ts` files undergo transpilation via `esbuild` during the installation phase [docs/guide/plugins.md:193-201](). The host's runtime package is linked into the plugin's `node_modules/` via `linkHostOpencli()` to guarantee that imports like `@jackwener/opencli/registry` resolve correctly [src/discovery.ts:21](), [src/plugin.ts:20]().

Title: Plugin Installation Data Flow
```mermaid
graph TD
    User[""opencli plugin install <source>""] --> Parse["_parseSource()"]
    Parse -- "Git URL" --> GitFlow["git clone --depth 1"]
    Parse -- "Local Path" --> LocalFlow["_installLocalPlugin()"]
    
    GitFlow --> Validate["_validatePluginStructure()"]
    LocalFlow --> Validate
    
    Validate -- "Valid" --> Deps["_installDependencies()"]
    Deps -- "npm install" --> Transpile["_transpileTs()"]
    Transpile --> HostLink["_linkHostOpencli()"]
    HostLink --> Promote["_promoteDir() to ~/.opencli/plugins"]
    Promote --> Lock["_writeLockFile()"]
    
    subgraph "Filesystem Space"
        Lock -.-> LockFile["plugins.lock.json"]
        Promote -.-> DestDir["~/.opencli/plugins/<name>"]
    end
```
Sources: [src/plugin.ts:404-450](), [src/plugin.ts:544-580](), [src/plugin.ts:725-750](), [src/plugin.test.ts:19-46]()

---

## 2. Managing Plugins via CLI Commands

OpenCLI exposes four meta-commands under `opencli plugin` to handle the full plugin lifecycle.

### Installing Plugins (`opencli plugin install`)
The `installPlugin()` function handles parsing sources, cloning repositories, validating directory layout, running dependency resolution, transpiling TypeScript, linking the host environment, and writing lock records [src/plugin.test.ts:23](). Supported source syntaxes include:
- **GitHub Shorthand**: `github:user/repo` or `github:user/repo/subpath` [src/plugin.ts:6-7]().
- **Git URLs**: `https://github.com/user/repo`, `ssh://git@...`, or `git@...` [src/plugin.test.ts:110-144]().
- **Local Directories**: `file:///path/to/plugin` or an absolute file path [src/plugin.test.ts:82-101]().

The repository prefix `opencli-plugin-` is automatically stripped from the directory name during parsing to yield a clean command namespace (e.g., `opencli-plugin-github-trending` becomes `github-trending`) [src/plugin.test.ts:67-75]().

### Listing Plugins (`opencli plugin list`)
The `listPlugins()` function inspects `PLUGINS_DIR` and cross-references `plugins.lock.json` to present installed plugins, commit hashes, and exposed commands [src/plugin.ts:24](). Passing `-f json` outputs machine-readable structures containing full command arrays [tests/e2e/plugin-management.test.ts:77-88]().

### Updating Plugins (`opencli plugin update`)
- **Single Plugin**: `opencli plugin update <name>` executes `updatePlugin()`, pulling latest changes from upstream, updating dependencies, and rebuilding [src/plugin.ts:30]().
- **All Plugins**: `opencli plugin update --all` runs `_updateAllPlugins()`, iterating across all entries recorded in the lock file [src/plugin.ts:32]().

### Uninstalling Plugins (`opencli plugin uninstall`)
The `uninstallPlugin()` function deletes the plugin directory from `~/.opencli/plugins/` and removes its key from `plugins.lock.json` [src/plugin.ts:29](). If the uninstalled plugin belonged to a monorepo, the system evaluates whether other active sub-plugins still depend on that monorepo; if no sibling plugins remain, the parent repository clone under `~/.opencli/monorepos/` is purged [docs/guide/plugins.md:135]().

Sources: [src/plugin.ts:1-1546](), [src/plugin.test.ts:1-1469](), [docs/guide/plugins.md:1-242]()

---

## 3. Version Tracking and the Lock File (`plugins.lock.json`)

To ensure deterministic upgrades and traceable environments, OpenCLI maintains `~/.opencli/plugins.lock.json`. The file is read via `_readLockFile()` and written via `_writeLockFile()` [src/plugin.test.ts:25-34]().

### Lock Entry Structure
Each installed plugin or sub-plugin maps to a `LockEntry` object containing source records and VCS state [src/plugin.ts:52-57]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `source` | `PluginSourceRecord` | Union type storing `kind` (`git`, `local`, or `monorepo`) and associated URLs or paths [src/plugin.ts:47-50](). |
| `commitHash` | `string` | The active git commit hash associated with the installation [src/plugin.ts:53](). |
| `installedAt` | `string` | ISO timestamp marking initial acquisition [src/plugin.ts:54](). |
| `updatedAt` | `string` | Optional ISO timestamp marking the most recent update [src/plugin.ts:55](). |

Title: LockEntry and PluginSourceRecord Type Hierarchy
```mermaid
classDiagram
    class LockEntry {
        +PluginSourceRecord source
        +String commitHash
        +String installedAt
        +String updatedAt
    }
    class PluginSourceRecord {
        <<interface>>
        +String kind
    }
    class GitSourceRecord {
        +String kind = "git"
        +String url
    }
    class LocalSourceRecord {
        +String kind = "local"
        +String path
    }
    class MonorepoSourceRecord {
        +String kind = "monorepo"
        +String url
        +String repoName
        +String subPath
    }

    PluginSourceRecord <|-- GitSourceRecord
    PluginSourceRecord <|-- LocalSourceRecord
    PluginSourceRecord <|-- MonorepoSourceRecord
    LockEntry "1" *-- "1" PluginSourceRecord : references
```
Sources: [src/plugin.ts:47-57](), [src/plugin.ts:132-155]()

---

## 4. Monorepo Support and Manifest Configuration

OpenCLI supports repositories containing multiple plugins via an optional `opencli-plugin.json` manifest at the repository root [src/plugin-manifest.ts:15-37]().

### Monorepo Layout and Workflow
1. **Single Clone**: The parent repository is cloned once into `~/.opencli/monorepos/<repo-name>/` [src/plugin.ts:456-460]().
2. **Sub-Plugin Symlinking**: Enabled sub-plugins defined in the manifest are symlinked from their subpaths into `~/.opencli/plugins/<plugin-name>/` [docs/guide/plugins.md:115]().
3. **Compatibility Validation**: `checkCompatibility()` evaluates the host CLI version against the `opencli` semver constraint specified in the manifest [src/plugin-manifest.ts:103-106]().
4. **Filtering**: `getEnabledPlugins()` filters out sub-plugins marked with `"disabled": true` [src/plugin-manifest.ts:75-83]().

Title: Monorepo Manifest and Locking Relationship
```mermaid
classDiagram
    class PluginManifest {
        +String name
        +String version
        +String opencli
        +Map plugins
    }
    class SubPluginEntry {
        +String path
        +String version
        +Boolean disabled
    }
    class LockEntry {
        +PluginSourceRecord source
        +String commitHash
    }
    
    PluginManifest "1" *-- "0..*" SubPluginEntry : declares
    LockEntry "1" --> "1" PluginManifest : validatesAgainst
    
    style PluginManifest font-family:monospace
    style SubPluginEntry font-family:monospace
    style LockEntry font-family:monospace
```
Sources: [src/plugin-manifest.ts:15-120](), [src/plugin.ts:50-55]()

---

# Page: Creating Plugins

# Creating Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/rate-limiter-plugin.md](docs/advanced/rate-limiter-plugin.md)
- [docs/guide/plugins.md](docs/guide/plugins.md)
- [docs/zh/guide/plugins.md](docs/zh/guide/plugins.md)
- [src/command-output.test.ts](src/command-output.test.ts)
- [src/command-output.ts](src/command-output.ts)
- [src/commands/browser.ts](src/commands/browser.ts)
- [src/hooks.ts](src/hooks.ts)
- [src/plugin-path.test.ts](src/plugin-path.test.ts)
- [src/plugin-path.ts](src/plugin-path.ts)
- [src/plugin-runtime.test.ts](src/plugin-runtime.test.ts)
- [src/plugin-runtime.ts](src/plugin-runtime.ts)
- [src/plugin.test.ts](src/plugin.test.ts)
- [src/plugin.ts](src/plugin.ts)

</details>



This page covers the authoring guide for OpenCLI plugins, detailing the `opencli plugin scaffold` (or `create`) workflow, the `opencli-plugin.json` manifest and compatibility ranges, monorepo structures, `esbuild` transpilation, host `@jackwener/opencli` symlinking, managed path safety rules, and a complete hook-based rate-limiter plugin example.

---

## 1. Scaffolding and Authoring Workflow

To bootstrap a new plugin, OpenCLI provides scaffolding utilities that generate a standard structure containing command templates, configuration metadata, and package definitions [docs/guide/plugins.md:141-163]().

### Scaffolding Command
```bash
opencli plugin scaffold <name> [--dir <path>]
```

The scaffolding process establishes the baseline directory layout:
- `opencli-plugin.json`: Declares metadata such as plugin name, version, and OpenCLI version range requirements [docs/guide/plugins.md:51-61]().
- `package.json`: Configures the package as an ESM module (`"type": "module"`) with `@jackwener/opencli` declared under `peerDependencies` [docs/guide/plugins.md:152-163]().
- `my-command.ts`: A template adapter command utilizing the `cli()` registration API [docs/guide/plugins.md:165-191]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_ACTION["User scaffolds a new plugin"]
        CLI_COMMAND["opencli plugin scaffold"]
    end

    subgraph "Code Entity Space"
        PLUGIN_TS["src/plugin.ts"]
        DISCOVERY["src/discovery.js"]
        MANIFEST_JSON["opencli-plugin.json"]
        COMMAND_TS["my-command.ts"]
    end

    USER_ACTION -- "invokes" --> CLI_COMMAND
    CLI_COMMAND -- "handled by" --> PLUGIN_TS
    PLUGIN_TS -- "creates" --> MANIFEST_JSON
    PLUGIN_TS -- "creates" --> COMMAND_TS
    DISCOVERY -- "scans output at startup" --> COMMAND_TS

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [docs/guide/plugins.md:141-163](), [src/plugin.ts:1-8]()

---

## 2. Plugin Manifest (`opencli-plugin.json`) and Compatibility Ranges

Plugins may include an optional `opencli-plugin.json` manifest at their root directory to declare identity and compatibility rules [docs/guide/plugins.md:51-72]().

### Manifest Fields and Types
| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Logical name of the plugin (overrides directory-derived name) [docs/guide/plugins.md:66-66](). |
| `version` | `string` | Semantic version string [docs/guide/plugins.md:67-67](). |
| `opencli` | `string` | Semver compatibility range (e.g., `>=1.0.0`, `^1.2.0`) [docs/guide/plugins.md:68-68](). |
| `description` | `string` | Human-readable description [docs/guide/plugins.md:69-69](). |
| `plugins` | `Record` | Sub-plugin declarations for monorepo layouts [docs/guide/plugins.md:70-70](). |

### Compatibility Checks
OpenCLI evaluates compatibility via `checkCompatibility` [src/plugin.ts:25-25]() defined in `src/plugin-manifest.ts`. It supports exact versions, caret ranges, and inequality bounds [docs/guide/plugins.md:68-68](). Sub-plugins within a monorepo may declare independent version range constraints that override or refine the root manifest [docs/guide/plugins.md:119-119]().

**Sources:** [src/plugin.ts:21-27](), [docs/guide/plugins.md:51-72](), [docs/guide/plugins.md:119-119]()

---

## 3. Monorepo Structure and Safety Rules

A single repository can bundle multiple plugins by defining a `plugins` map inside `opencli-plugin.json` [docs/guide/plugins.md:74-101](). 

### Monorepo Installation Flow
1. The repository is cloned once into `~/.opencli/monorepos/<repo-name>/` [src/plugin.ts:4-5]().
2. Enabled sub-plugins are evaluated via `getEnabledPlugins` [src/plugin.ts:24-24]().
3. Symlinks are created under `~/.opencli/plugins/<name>/` pointing to each sub-plugin's path [docs/guide/plugins.md:113-120]().

```mermaid
graph TD
    subgraph "Filesystem Space"
        MONOREPO_DIR["~/.opencli/monorepos/repo-name/"]
        PLUGINS_DIR["~/.opencli/plugins/"]
        SYM_LINK["~/.opencli/plugins/polymarket/ (Symlink)"]
    end

    subgraph "Code Entity Space"
        PLUGIN_MANIFEST["src/plugin-manifest.ts"]
        MANAGED_PATH["src/plugin-path.ts: managedPluginPath()"]
        PLUGIN_CORE["src/plugin.ts: installPlugin()"]
    end

    PLUGIN_CORE -- "calls" --> MANAGED_PATH
    MANAGED_PATH -- "validates paths against" --> PLUGINS_DIR
    PLUGIN_MANIFEST -- "reads plugins object" --> MONOREPO_DIR
    SYM_LINK -- "points to target subdirectory" --> MONOREPO_DIR

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

### Path Safety Rules (`managedPluginPath`)
To prevent directory traversal attacks (e.g., malicious plugin names containing `../` or absolute paths), OpenCLI enforces strict validation via `managedPluginPath` [src/plugin.ts:16-16](). Any plugin name or monorepo sub-path containing path traversal tokens, control characters, or unsafe identifiers is rejected prior to filesystem mutation [src/plugin-path.test.ts:50-57]().

**Sources:** [src/plugin.ts:4-16](), [src/plugin-path.test.ts:50-112](), [docs/guide/plugins.md:74-136]()

---

## 4. TypeScript Transpilation and Host Symlinking

TypeScript plugins require transpilation and linkage against the host runtime to resolve imports like `@jackwener/opencli/registry` [docs/guide/plugins.md:193-200]().

### Installation Lifecycle
1. **Clone / Fetch**: Repository source is retrieved and parsed [src/plugin.test.ts:48-56]().
2. **Dependency Installation**: `_installDependencies` runs `npm install` within the plugin workspace [src/plugin.test.ts:21-21]().
3. **Host Symlinking**: `linkHostOpencli` locates the host root via `resolveHostOpencliRoot` [src/plugin-runtime.ts:10-32]() and links `@jackwener/opencli` into `plugin/node_modules/@jackwener/opencli` [src/plugin-runtime.ts:34-72]().
4. **Transpilation**: `esbuild` compiles `.ts` command files into `.js` equivalents so that production Node.js can execute them without direct `.ts` loader hooks [docs/guide/plugins.md:193-203]().

```mermaid
graph LR
    subgraph "Source Space"
        TS_SRC["my-command.ts"]
    end

    subgraph "Code Entity Space"
        HOST_ROOT["src/plugin-runtime.ts: resolveHostOpencliRoot()"]
        LINK_HOST["src/plugin-runtime.ts: linkHostOpencli()"]
        PLUGIN_MOD["src/plugin.ts: installPlugin()"]
    end

    subgraph "Runtime Space"
        JS_DIST["my-command.js"]
        REGISTRY["@jackwener/opencli/registry"]
    end

    TS_SRC -- "transpiled by esbuild" --> JS_DIST
    HOST_ROOT -- "locates root" --> LINK_HOST
    LINK_HOST -- "links host into node_modules" --> PLUGIN_MOD
    PLUGIN_MOD -- "exposes" --> REGISTRY
    JS_DIST -- "imports from" --> REGISTRY

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [src/plugin-runtime.ts:10-72](), [src/plugin.test.ts:21-28](), [docs/guide/plugins.md:193-203]()

---

## 5. Rate-Limiter Plugin Example

The rate-limiter plugin is an advanced hook-based extension that intercepts execution lifecycles to introduce randomized pacing between browser automation commands, reducing platform rate-limiting and detection risks [docs/advanced/rate-limiter-plugin.md:1-17]().

### Implementation Structure
A hook plugin exports a lifecycle handler registered via `onAfterExecute` [src/hooks.ts:53-65](). It inspects the executing command context (`HookContext`) and delays control return when targeting browser-backed platforms [docs/advanced/rate-limiter-plugin.md:58-70]().

```js
import { onAfterExecute } from '@jackwener/opencli/registry'

const BROWSER_DOMAINS = [
  'xiaohongshu', 'weibo', 'bilibili', 'douyin', 'tiktok',
  'instagram', 'twitter', 'youtube', 'zhihu', 'douban',
  'jike', 'weixin', 'xiaoyuzhou',
]

onAfterExecute(async (ctx) => {
  if (process.env.OPENCLI_NO_RATE === '1') return

  const site = ctx.command?.split('/')?.[0] ?? ''
  if (!BROWSER_DOMAINS.includes(site)) return

  const min = Number(process.env.OPENCLI_RATE_MIN ?? 5)
  const max = Number(process.env.OPENCLI_RATE_MAX ?? 30)
  const ms = Math.floor(Math.random() * (max - min + 1) + min) * 1000

  process.stderr.write(`[rate-limiter] ${site}: sleeping ${(ms / 1000).toFixed(0)}s\n`)
  await new Promise(r => setTimeout(r, ms))
})
```

### Lifecycle Hook Context
The `HookContext` object provided to `onAfterExecute` contains [src/hooks.ts:18-31]():
- `command`: The executed route identifier (e.g., `"bilibili/comments"`) [src/hooks.ts:19-19]().
- `args`: Coerced and validated command arguments [src/hooks.ts:21-22]().
- `error`: Populated if the command execution threw an unhandled exception [src/hooks.ts:27-28]().

**Sources:** [src/hooks.ts:18-65](), [docs/advanced/rate-limiter-plugin.md:1-99]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-chrome/action.yml](.github/actions/setup-chrome/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build-extension.yml](.github/workflows/build-extension.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/doc-check.yml](.github/workflows/doc-check.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/e2e-headed.yml](.github/workflows/e2e-headed.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TESTING.md](TESTING.md)
- [clis/_shared/auth-regressions.test.js](clis/_shared/auth-regressions.test.js)
- [clis/indeed/indeed.test.js](clis/indeed/indeed.test.js)
- [clis/jd/item.test.js](clis/jd/item.test.js)
- [docs/adapters/browser/apple-podcasts.md](docs/adapters/browser/apple-podcasts.md)
- [docs/adapters/browser/barchart.md](docs/adapters/browser/barchart.md)
- [docs/adapters/browser/boss.md](docs/adapters/browser/boss.md)
- [docs/adapters/browser/chaoxing.md](docs/adapters/browser/chaoxing.md)
- [docs/adapters/browser/jimeng.md](docs/adapters/browser/jimeng.md)
- [docs/developer/contributing.md](docs/developer/contributing.md)
- [docs/developer/testing.md](docs/developer/testing.md)
- [docs/developer/yaml-adapter.md](docs/developer/yaml-adapter.md)
- [tests/e2e/auth-contract.test.ts](tests/e2e/auth-contract.test.ts)
- [tests/e2e/browser-ax-chrome.test.ts](tests/e2e/browser-ax-chrome.test.ts)
- [tests/e2e/daemon-transport.test.ts](tests/e2e/daemon-transport.test.ts)
- [tests/e2e/helpers.ts](tests/e2e/helpers.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



This page provides a high-level guide for developers and AI agents looking to contribute to the OpenCLI ecosystem. It covers the environment setup, testing standards, code organization, and the general workflow for adding new features or adapters.

OpenCLI is designed to be highly modular, separating the core execution engine from the site-specific adapters. Contributions typically fall into two categories: **Core Engine** improvements (CLI logic, daemon, browser bridge) and **Adapter Development** (adding support for new websites).

For details on setting up your local workspace, see [Development Setup](#10.1). For details on the test suites and continuous integration gates, see [Testing Infrastructure](#10.2).

## Development Environment and Code Organization

Setting up the development environment requires Node.js (v22 or later) and a Chromium-based browser [CONTRIBUTING.md:12-13](). The codebase is structured into distinct directories separating core runtimes, site-specific commands, browser extension code, and autonomous research utilities.

### Code Organization

| Directory | Purpose |
| :--- | :--- |
| `src/` | Core logic: execution engine (`src/execution.ts`), discovery, registry (`src/registry.ts`), and pipeline execution (`src/pipeline/`) [TESTING.md:9-9](). |
| `clis/` | Built-in site-specific adapters (e.g., `clis/twitter/` or `clis/hackernews/top.js`) [CONTRIBUTING.md:63-63](). |
| `extension/` | Source code for the Chrome Extension (Browser Bridge, Manifest V3) [.github/workflows/build-extension.yml:8-8](). |
| `autoresearch/` | Autonomous improvement system, task definitions, and evaluation loops [vitest.config.ts:8-63](). |
| `tests/` | E2E, smoke, and transport test suites [TESTING.md:12](). |

Sources: [CONTRIBUTING.md:38-39](), [.github/workflows/ci.yml:44-51](), [.github/workflows/build-extension.yml:12-14](), [vitest.config.ts:8-63]()

## Testing Infrastructure

OpenCLI employs a multi-tier testing strategy powered by **Vitest** (`vitest.config.ts`) [vitest.config.ts:6-65](). Tests are categorized across execution projects to balance speed, isolation, and real-browser coverage.

### Test Categories

| Project | Location | Description |
| :--- | :--- | :--- |
| `unit` | `src/**/*.test.ts` | Tests core logic, argument parsing, output formatters, and runtime error classification [vitest.config.ts:11-12](). |
| `extension` | `extension/src/**/*.test.ts` | Validates the Browser Bridge extension behavior using mocked Chrome APIs [vitest.config.ts:19-20](). |
| `adapter` | `clis/**/*.test.{ts,js}` | Focuses on site response parsing, data normalization, and command wiring [vitest.config.ts:26-27](). |
| `e2e-fixed-port` | `tests/e2e/browser-tabs.test.ts`, `tests/e2e/daemon-transport.test.ts` | Validates the real daemon process and browser tab management protocols under a fixed port [vitest.config.ts:33-34](). |
| `e2e` | `tests/e2e/*.test.ts` | Runs offline CLI commands, management flows, and optional authenticated live-site tests [vitest.config.ts:41-51](). |
| `smoke` | `tests/smoke/**/*.test.ts` | Verifies public API health and command registrations without requiring Chrome [vitest.config.ts:58-59](). |

For details on test helpers, JSDOM mocks, and runner options, see [Testing Infrastructure](#10.2).

Sources: [vitest.config.ts:6-65](), [docs/developer/testing.md:5-15]()

## Adapter Development Workflow

Adding a new site adapter follows a strict lifecycle, combining declarative pipelines for data-fetching or programmatic `func()` routines for complex interactions [CONTRIBUTING.md:28-107]().

### From Natural Language to Adapter Code
This diagram maps how a user's high-level requirement translates into registry entities and built-in adapter modules.

User Intent to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Goal: 'Fetch Trending Posts on MySite'"]
    end

    subgraph "Registry Entities"
        E["cli({...}) registration in src/registry.ts"]
        F["Strategy.PUBLIC enum"]
        G["pipeline: [{ fetch: ... }, { map: ... }]"]
    end

    subgraph "Code Entity Space"
        H["clis/mysite/trending.js"]
        I["cli-manifest.json entry via build-manifest"]
    end

    A --> E
    E --> G
    F --> G
    G --> H
    H --> I
```
Sources: [CONTRIBUTING.md:37-60](), [src/registry.ts:1-50]()

### Adapter Guidelines
- **Positional vs Named Arguments**: Use positional arguments for primary required targets (e.g., query, symbol, ID, URL) and named options (`--flag`) for modifiers like limits, sorts, or output formats [CONTRIBUTING.md:127-134]().
- **Typed Errors**: Normalize expected failures to `CliError` subclasses (e.g., `AuthRequiredError`, `EmptyResultError`, `CommandExecutionError`, `TimeoutError`) rather than throwing raw `Error` objects [docs/developer/contributing.md:33-33]().
- **Manifest Synchronization**: Always run `npm run build` after adding or editing adapters to regenerate `cli-manifest.json` [.github/workflows/ci.yml:41-48]().

Sources: [CONTRIBUTING.md:125-153](), [docs/developer/contributing.md:32-68]()

## Continuous Integration and PR Expectations

OpenCLI uses GitHub Actions to enforce strict build gates, static code conventions, and multi-platform testing [:.github/workflows/ci.yml:1-141]().

### CI/CD Pipeline Flow
This diagram illustrates the relationship between developer commits, workflow triggers, and automated verification checks.

Developer Action to CI Workflow Mapping
```mermaid
graph LR
    subgraph "Developer Actions"
        A["git push (main / dev)"]
        B["git tag (v*)"]
    end

    subgraph "GitHub Workflows"
        CI_WF["ci.yml"]
        E2E_WF["e2e-headed.yml"]
        REL_WF["release.yml"]
    end

    subgraph "CI Gates & Jobs"
        T_CHECK["npm run build & tsc --noEmit"]
        MANIFEST_CHK["Check cli-manifest.json sync"]
        LINT_CHK["Silent column drop & typed error lints"]
        UNIT_J["unit-test (Vitest shards)"]
        AX_SMOKE["AX Chrome smoke (Linux xvfb)"]
        PUB_J["npm publish & extension package"]
    end

    A --> CI_WF
    A --> E2E_WF
    B --> REL_WF

    CI_WF --> T_CHECK
    CI_WF --> MANIFEST_CHK
    CI_WF --> LINT_CHK
    CI_WF --> UNIT_J
    E2E_WF --> AX_SMOKE
    REL_WF --> PUB_J
```
Sources: [.github/workflows/ci.yml:1-141](), [.github/workflows/e2e-headed.yml:1-93](), [.github/workflows/release.yml:1-75]()

### Pull Request Expectations
1. **Branching & Commits**: Use [Conventional Commits](https://www.conventionalcommits.org/) (e.g., `feat(twitter): add thread command`) [CONTRIBUTING.md:172-182]().
2. **Build and Manifest Health**: Ensure `npm run build` passes locally and leaves no uncommitted changes in `cli-manifest.json` [.github/workflows/ci.yml:41-48]().
3. **Lint Gates**: Verify that changes adhere to the silent column drop baseline and typed-error lint rules [CONTRIBUTING.md:53-62]().
4. **Test Coverage**: Include unit or adapter tests corresponding to your changes under `src/**/*.test.ts` or `clis/**/*.test.js` [vitest.config.ts:11-29]().

Sources: [.github/workflows/ci.yml:35-63](), [CONTRIBUTING.md:172-198](), [docs/developer/contributing.md:101-120]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TESTING.md](TESTING.md)
- [clis/_shared/auth-regressions.test.js](clis/_shared/auth-regressions.test.js)
- [clis/indeed/indeed.test.js](clis/indeed/indeed.test.js)
- [clis/jd/item.test.js](clis/jd/item.test.js)
- [docs/comparison.md](docs/comparison.md)
- [docs/design/browser-agent-runtime.md](docs/design/browser-agent-runtime.md)
- [docs/design/mercury-fix-mvp.md](docs/design/mercury-fix-mvp.md)
- [docs/developer/contributing.md](docs/developer/contributing.md)
- [docs/developer/testing.md](docs/developer/testing.md)
- [docs/developer/yaml-adapter.md](docs/developer/yaml-adapter.md)
- [docs/guide/agent-browser-alternative.md](docs/guide/agent-browser-alternative.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/zh/comparison.md](docs/zh/comparison.md)
- [docs/zh/guide/agent-browser-alternative.md](docs/zh/guide/agent-browser-alternative.md)
- [docs/zh/guide/getting-started.md](docs/zh/guide/getting-started.md)
- [docs/zh/index.md](docs/zh/index.md)
- [extension/manifest.json](extension/manifest.json)
- [extension/package-lock.json](extension/package-lock.json)
- [extension/package.json](extension/package.json)
- [llms.txt](llms.txt)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [skills/opencli-browser/SKILL.md](skills/opencli-browser/SKILL.md)
- [src/browser/base-page.test.ts](src/browser/base-page.test.ts)
- [src/browser/base-page.ts](src/browser/base-page.ts)
- [src/cli.test.ts](src/cli.test.ts)
- [src/cli.ts](src/cli.ts)
- [src/help.test.ts](src/help.test.ts)
- [src/help.ts](src/help.ts)
- [tests/e2e/auth-contract.test.ts](tests/e2e/auth-contract.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



This page provides a comprehensive step-by-step guide for setting up the OpenCLI development environment. OpenCLI employs a distinctive three-tier architecture — the CLI, the daemon, and the Browser Bridge extension — to provide zero-risk authenticated browser session reuse for executing web and automation commands from the CLI [package.json:1-110](), [extension/manifest.json:1-41]().

The setup below covers cloning the repository, installing dependencies, building the core CLI and the Chrome extension, running the local daemon in development mode, utilizing the `tsx`/ESM workflow for rapid iteration, iterating on local adapters, and developing the Vitepress documentation site [package.json:43-68]().

---

## 1. Prerequisites

Ensure your development environment meets the following requirements:

- **Node.js** version **≥20.18.1** (mandatory due to ESM and latest JavaScript feature requirements) [package.json:8-10]()
- **npm** (bundled with Node.js) to manage dependencies and package scripts [package.json:43-68]()
- **Google Chrome** (required as the browser target for automated commands and extension loading) [extension/manifest.json:6-18]()
- Optional: **Bun** runtime for faster script execution (supported via separate scripts) [package.json:45](), [package.json:51]()

Sources: [package.json:8-10](), [package.json:43-68](), [extension/manifest.json:6-18]()

---

## 2. Cloning and Installing Dependencies

Clone the OpenCLI GitHub repository and install dependencies both for the root core CLI and the browser extension:

```bash
# Clone the repository
git clone https://github.com/jackwener/opencli.git
cd opencli

# Install dependencies for the core CLI
npm install

# Enter the extension directory and install its dependencies
cd extension
npm install
cd ..
```

### Explanation

- The root `package.json` manages the main CLI dependencies (`commander`, `undici`, `ws`, etc.), build scripts, and test suites [package.json:1-110]().
- The `extension` directory is a standalone npm package for the Browser Bridge Chrome extension (`opencli-extension`), containing its own dependencies and Vite build configuration [extension/package.json:1-20]().
- Installing both is required because the daemon and CLI interact with the extension during browser automation runtime.

Sources: [package.json:1-110](), [package-lock.json:1-40](), [extension/package.json:1-20](), [extension/package-lock.json:1-14]()

---

## 3. Building the Project

OpenCLI requires building both the core CLI distribution and the Browser Bridge extension.

### 3.1 Core CLI Build

Run the following command at the root to perform TypeScript compilation, artifact cleanup, and manifest indexing:

```bash
npm run build
```

This script executes the lifecycle steps defined in `package.json`:
- `clean-dist`: invokes `scripts/clean-dist.cjs` to remove old distribution files [package.json:49]()
- `prebuild-manifest`: runs `tsc --build` and fixes executable permissions on `dist/src/main.js` [package.json:47]()
- `build-manifest`: runs `tsx src/build-manifest.ts` to scan adapters and generate `cli-manifest.json` [package.json:48]()

The resulting build artifacts are written to `dist/src/` [package.json:12-32]().

### 3.2 Extension Build

Change into the extension directory and execute the Vite build script:

```bash
cd extension
npm run build
cd ..
```

This compiles the extension background service worker into `extension/dist/background.js` as specified in `extension/manifest.json` [extension/manifest.json:19-22](), [extension/package.json:11]().

Sources: [package.json:46-49](), [extension/package.json:8-12](), [extension/manifest.json:1-41]()

---

## 4. Loading the Browser Bridge Extension in Chrome

To connect the CLI and daemon to Chrome for browser automation, load the extension in developer mode:

1. Open Google Chrome and navigate to `chrome://extensions/`.
2. Toggle **Developer mode** on in the top-right corner.
3. Click **Load unpacked**, then select the root `extension/` directory (which contains `manifest.json` [extension/manifest.json:1-41]() and the built `dist/` folder).
4. The extension requests permissions such as `debugger`, `tabs`, `cookies`, `storage`, `activeTab`, `alarms`, `tabGroups`, and `downloads` [extension/manifest.json:6-15]().

The extension listens for WebSocket connections from the local daemon to drive automation tasks via the Chrome DevTools Protocol (CDP) [extension/manifest.json:5]().

Sources: [extension/manifest.json:1-41]()

---

## 5. Running the Daemon in Development Mode

The daemon is a local HTTP and WebSocket server running on port `19825` that bridges the CLI client and the Chrome extension.

During development, you can run the daemon directly using `tsx` without a prior full build:

```bash
# Start the daemon manually in development mode
npx tsx src/main.ts daemon

# Check daemon status
npx tsx src/main.ts daemon status

# Run diagnostic checks covering CLI, daemon, and browser bridge connectivity
npx tsx src/main.ts doctor
```

### Implementation Details

- The daemon binds to `localhost:19825` and coordinates session leases, profile routing, and WebSocket messages.
- Graceful shutdown hooks and a `preuninstall` script ensure lingering daemon processes are terminated cleanly [package.json:52]().

Sources: [package.json:43](), [package.json:52](), [src/cli.ts:133-142]()

---

## 6. Development Workflow with TSX, ESM, and Local Adapters

OpenCLI is fully ESM-based (`"type": "module"`) [package.json:11]() and leverages `tsx` (`tsx src/main.ts`) for direct TypeScript execution [package.json:44]().

### Running Commands in Dev Mode

You can execute any command directly from source without rebuilding:

```bash
npm run dev -- <site> <command> [args]
# Or explicitly:
npx tsx src/main.ts <site> <command> [args]
```

### Local Adapter Iteration

Adapters are registered in the `clis/` directory [package.json:34]() using the `cli({...})` API [src/cli.test.ts:124-131](). When modifying existing adapters or adding new ones under `clis/<site>/`, the changes are picked up dynamically or via `npm run build` which regenerates `cli-manifest.json` [package.json:48](). You can test local adapters using Vitest:

```bash
# Run adapter-specific tests
npm run test:adapter
```

Sources: [package.json:11](), [package.json:34](), [package.json:44](), [package.json:59](), [src/cli.test.ts:124-131]()

---

## 7. Documentation Site (Vitepress) Development

OpenCLI uses Vitepress for its documentation site located in the `docs/` directory [package.json:65-67]().

To run the documentation site locally for authoring and previewing:

```bash
# Start Vitepress local dev server with hot reload
npm run docs:dev

# Build the documentation site static output
npm run docs:build

# Preview the built documentation site locally
npm run docs:preview
```

Sources: [package.json:65-67]()

---

## 8. Architecture and Data Flow

OpenCLI's development setup relies on a three-tier architecture connecting the CLI runner, the local daemon, and the Chrome extension.

### Diagram: Natural Language to Code Entity Space (Development Topology)

```mermaid
graph TD
    CLI_Entry["CLI Entrypoint\n(src/main.ts)"] --> Program["Program Creator\n(src/cli.ts:createProgram)"]
    Program --> Registry["Adapter Registry\n(src/registry.ts)"]
    Program --> BrowserCmds["Browser Commands\n(src/commands/browser.ts)"]
    BrowserCmds --> DaemonClient["Daemon Client\n(src/browser/daemon-client.ts)"]
    DaemonClient -->|HTTP / WS| DaemonServer["Daemon Launcher\n(src/launcher.ts)"]
    DaemonServer -->|CDP / WebSocket| ExtensionWorker["Extension Background\n(extension/dist/background.js)"]

    subgraph NaturalLanguageSpace["System Concepts"]
        CLI_Concept["CLI Runner"]
        Daemon_Concept["Local Daemon"]
        Ext_Concept["Chrome Extension"]
    end

    CLI_Entry -.-> CLI_Concept
    DaemonServer -.-> Daemon_Concept
    ExtensionWorker -.-> Ext_Concept
```

Sources: [package.json:13-32](), [src/cli.ts:48](), [extension/manifest.json:20]()

### Diagram: Command Execution Sequence in Dev Mode

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Main as "src/main.ts"
    participant Registry as "src/registry.ts"
    participant Client as "src/browser/daemon-client.ts"
    participant Daemon as "src/launcher.ts"
    participant Ext as "extension/dist/background.js"

    Dev->>Main: "npx tsx src/main.ts <site> <cmd>"
    Main->>Registry: "Lookup adapter or command"
    Registry-->>Main: "Return executable definition"
    Main->>Client: "Dispatch browser/adapter task"
    Client->>Daemon: "HTTP POST /command (:19825)"
    Daemon->>Ext: "WebSocket message dispatch"
    Ext->>Ext: "Execute via Chrome APIs / CDP"
    Ext-->>Daemon: "Return JSON result"
    Daemon-->>Client: "HTTP Response {ok, data}"
    Client-->>Main: "Return structured data"
    Main-->>Dev: "Render output (table/json)"
```

Sources: [package.json:43](), [src/cli.ts:48](), [extension/manifest.json:20]()

---

## 9. Verifying Setup and Running Tests

Verify your environment and run the test suite using Vitest projects configured in `vitest.config.ts` [vitest.config.ts:8-63]().

### Verification Commands

```bash
# Check TypeScript type correctness without emitting files
npm run typecheck

# Check daemon and browser bridge health
npx tsx src/main.ts doctor

# List available capabilities
npx tsx src/main.ts list
```

### Running Test Suites

| Vitest Project / Command | Command | Description |
|--------------------------|---------|-------------|
| Type check | `npm run typecheck` | Validates types via `tsc --noEmit` [package.json:54]() |
| Core Test Suite | `npm test` | Runs unit, extension, and adapter projects [package.json:57]() |
| Adapter Tests | `npm run test:adapter` | Runs adapter test suite under `clis/` [package.json:59]() |
| E2E Tests | `npm run test:e2e` | Runs fixed-port and e2e integration suites [package.json:61]() |
| Full Test Suite | `npm run test:all` | Executes all Vitest projects [package.json:60]() |

Sources: [package.json:54-61](), [vitest.config.ts:8-63]()

---

## Summary Table: Development Setup Actions

| Action | Command | Purpose |
|---|---|---|
| Clone & Install | `git clone ... && npm install` | Install root and extension packages [package.json:1-110]() |
| Build CLI | `npm run build` | Compile TypeScript, copy assets, build manifest [package.json:46-48]() |
| Build Extension | `cd extension && npm run build` | Bundle Chrome extension with Vite [extension/package.json:11]() |
| Run Dev CLI | `npx tsx src/main.ts <site> <cmd>` | Execute commands directly from source using `tsx` [package.json:43-44]() |
| Run Documentation | `npm run docs:dev` | Start Vitepress local development server [package.json:65]() |
| Run Tests | `npm test` | Execute unit, extension, and adapter tests via Vitest [package.json:57]() |

Sources: [package.json:43-65](), [extension/package.json:11]()

---

## References and Sources

- [package.json:1-110]()
- [package-lock.json:1-40]()
- [extension/package.json:1-20]()
- [extension/package-lock.json:1-14]()
- [extension/manifest.json:1-41]()
- [vitest.config.ts:1-65]()
- [src/cli.ts:1-209]()
- [src/cli.test.ts:1-3373]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-chrome/action.yml](.github/actions/setup-chrome/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build-extension.yml](.github/workflows/build-extension.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/doc-check.yml](.github/workflows/doc-check.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/e2e-headed.yml](.github/workflows/e2e-headed.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TESTING.md](TESTING.md)
- [clis/_shared/auth-regressions.test.js](clis/_shared/auth-regressions.test.js)
- [clis/indeed/indeed.test.js](clis/indeed/indeed.test.js)
- [clis/jd/item.test.js](clis/jd/item.test.js)
- [docs/adapters/browser/apple-podcasts.md](docs/adapters/browser/apple-podcasts.md)
- [docs/adapters/browser/barchart.md](docs/adapters/browser/barchart.md)
- [docs/adapters/browser/boss.md](docs/adapters/browser/boss.md)
- [docs/adapters/browser/chaoxing.md](docs/adapters/browser/chaoxing.md)
- [docs/adapters/browser/jimeng.md](docs/adapters/browser/jimeng.md)
- [docs/developer/contributing.md](docs/developer/contributing.md)
- [docs/developer/testing.md](docs/developer/testing.md)
- [docs/developer/yaml-adapter.md](docs/developer/yaml-adapter.md)
- [tests/e2e/auth-contract.test.ts](tests/e2e/auth-contract.test.ts)
- [tests/e2e/browser-ax-chrome.test.ts](tests/e2e/browser-ax-chrome.test.ts)
- [tests/e2e/browser-public.test.ts](tests/e2e/browser-public.test.ts)
- [tests/e2e/browser-tabs.test.ts](tests/e2e/browser-tabs.test.ts)
- [tests/e2e/daemon-transport.test.ts](tests/e2e/daemon-transport.test.ts)
- [tests/e2e/helpers.ts](tests/e2e/helpers.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



OpenCLI employs a comprehensive, multi-tiered testing strategy powered by **Vitest** to ensure the correctness of its core command engine, the accuracy of its site adapters, and the integrity of the browser-daemon-extension communication bridge. Because web automation inherently involves dynamic DOM structures, rate limits, and network volatility, the testing infrastructure uses specialized projects, isolated E2E harnesses, and automated lint gates.

---

### Vitest Projects and Test Organization

The test suite is partitioned into dedicated Vitest projects defined in `vitest.config.ts` [vitest.config.ts:8-64](). Each project targets a specific architectural layer, separating fast unit tests from heavyweight browser integration suites.

| Project Name | Path / Include Pattern | Purpose | Group Order |
| :--- | :--- | :--- | :--- |
| **unit** | `src/**/*.test.ts` | Validates internal modules, pipeline evaluation, argument coercion, and runtime error classifications [vitest.config.ts:11-15] | `0` |
| **extension** | `extension/src/**/*.test.ts` | Tests Chrome extension background service workers using mocked Chrome extension APIs [vitest.config.ts:18-22] | `0` |
| **adapter** | `clis/**/*.test.{ts,js}` | Validates individual site adapters, data normalization logic, and parameter wiring [vitest.config.ts:26-30] | `1` |
| **e2e-fixed-port** | `tests/e2e/browser-tabs.test.ts`, `tests/e2e/daemon-transport.test.ts` | Exercises real daemon transport contracts and CLI tab selection against a simulated extension without launching a real browser [vitest.config.ts:33-37] | `2` |
| **e2e** | `tests/e2e/*.test.ts` | Integration tests executing the compiled CLI binary in subprocesses (`auth-contract.test.ts`, `management.test.ts`, etc.) [vitest.config.ts:41-54] | `3` |
| **smoke** | `tests/smoke/**/*.test.ts` | Health checks verifying public API responsiveness and registry integrity [vitest.config.ts:58-61] | `4` |

**Natural Language to Code Mapping: Vitest Project Layout**
```mermaid
graph TD
    subgraph "Vitest Configuration [vitest.config.ts]"
        V["defineConfig()"] --> P0["unit: src/**/*.test.ts"]
        V --> P1["extension: extension/src/**/*.test.ts"]
        V --> P2["adapter: clis/**/*.test.{ts,js}"]
        V --> P3["e2e-fixed-port: daemon-transport.test.ts"]
        V --> P4["e2e: auth-contract.test.ts / management.test.ts"]
        V --> P5["smoke: tests/smoke/**/*.test.ts"]
    end

    subgraph "Code Entity Space"
        P0 --> S1["src/"]
        P1 --> S2["extension/src/"]
        P2 --> S3["clis/"]
        P3 --> S4["tests/e2e/daemon-transport.test.ts"]
        P4 --> S5["tests/e2e/auth-contract.test.ts"]
        P5 --> S6["tests/smoke/"]
    end
```
Sources: [vitest.config.ts:8-64](), [docs/developer/testing.md:7-14]()

---

### E2E Helpers and Transport Suites

End-to-end tests verify command execution flows from CLI invocation to output formatting using subprocess execution helpers located in `tests/e2e/helpers.ts` [tests/e2e/helpers.ts:1-79]().

#### Core Test Helpers
- **`runCli(args, opts)`**: Spawns the compiled CLI binary (`dist/src/main.js`) with configured environment variables, disabling chalk colors (`FORCE_COLOR: '0'`) and enforcing a 16MB max buffer (`DEFAULT_MAX_BUFFER_BYTES`) to prevent output truncation on large adapter listings [tests/e2e/helpers.ts:35-66]().
- **`parseJsonOutput(stdout)`**: Parses JSON responses, automatically unwrapping OpenCLI agent envelopes (`{ok: true, data}`) when present [tests/e2e/helpers.ts:72-78]().

#### Daemon and Browser Suites (`e2e-fixed-port` & `AX-Chrome`)
- **`daemon-transport.test.ts`**: Verifies daemon-client transport contracts, idle shutdowns, CSRF origin checks, and timeout recovery without depending on an active browser instance [vitest.config.ts:33-37]().
- **`browser-ax-chrome.test.ts`**: Runs real-browser integration testing under `xvfb`. It spins up a `FakeBridge` HTTP/WebSocket server (`startFakeBridge`) to simulate the Chrome extension background worker connecting to the daemon, exercising accessibility-tree snapshots and CDP command dispatch [tests/e2e/browser-ax-chrome.test.ts:43-151]().

**E2E Daemon Transport & FakeBridge Architecture**
```mermaid
graph TD
    subgraph "Test Harness [tests/e2e/browser-ax-chrome.test.ts]"
        FB["startFakeBridge()"] --> Srv["HTTP /ping, /status"]
        FB --> WSS["WebSocketServer /ext"]
    end

    subgraph "Daemon & Client Space"
        WSS -->|WebSocket Message| WSClient["BrowserBridge Client"]
        WSClient -->|CDP Command| CDP["CDPBridge [src/browser/cdp.ts]"]
    end

    subgraph "Execution Validation"
        CDP --> Assert["expect(result.ok).toBe(true)"]
    end
```
Sources: [tests/e2e/browser-ax-chrome.test.ts:43-151](), [tests/e2e/helpers.ts:35-78]()

---

### JSDOM Mocking and Auth-Contract Tests

To ensure deterministic testing without requiring live third-party credentials or network sessions, OpenCLI uses isolated contract suites:

- **`auth-contract.test.ts`**: Verifies that commands requiring site authentication fail gracefully with standardized exit codes (such as `77` for `AUTH_REQUIRED`) and structured error envelopes when session tokens or cookies are absent, rather than crashing or returning malformed data [tests/e2e/auth-contract.test.ts]().
- **Extension Mocking (`extension/src/**/*.test.ts`)**: The extension test suite mocks Chrome extension APIs (`chrome.tabs`, `chrome.debugger`, `chrome.runtime`) using JSDOM and Vitest mocks to validate background event handling, command journaling, and tab lease tracking independently of a real browser binary [vitest.config.ts:18-22]().

Sources: [vitest.config.ts:18-22](), [tests/e2e/auth-contract.test.ts]()

---

### CI/CD Workflow Integration

Continuous Integration is orchestrated via GitHub Actions workflows (`.github/workflows/ci.yml` and `.github/workflows/e2e-headed.yml`) to enforce build gates, test sharding, and cross-platform compatibility [.github/workflows/ci.yml:1-141](), [.github/workflows/e2e-headed.yml:1-93]().

#### CI Workflow Jobs
1. **`build` (Fast Gate)**: Runs on Linux, installs dependencies, builds the package (`npm run build`), and checks that `cli-manifest.json` is fully synchronized. It also executes static analysis guards such as silent column drop checks and typed-error lint baselines [.github/workflows/ci.yml:18-67]().
2. **`unit-test`**: Parallelizes offline test execution across two shards on Linux for every PR/push, with weekly cross-platform runs on macOS and Windows [.github/workflows/ci.yml:71-97]().
3. **`e2e-headed`**: Runs in dedicated workflows on Linux, macOS, and Windows. Linux runs headed Chrome under `xvfb` (`OPENCLI_AX_E2E=1`) to validate the real extension browser bridge, while macOS and Windows validate daemon transport contracts and CLI tab selection against fixed ports [.github/workflows/e2e-headed.yml:32-93]().
4. **`smoke-test`**: Scheduled weekly jobs that verify external public API health across core site adapters [.github/workflows/ci.yml:121-141]().

**CI Pipeline and Quality Gates**
```mermaid
graph TD
    subgraph "GitHub Actions CI [.github/workflows/ci.yml]"
        Trigger["Push / PR / Schedule"] --> BuildJob["Job: build"]
        BuildJob -->|npm run build| Manifest["Check cli-manifest.json"]
        Manifest --> Lint["Check Typed-Error Lint & Silent Drops"]
        Lint --> UnitJob["Job: unit-test (Sharded)"]
        UnitJob --> E2EJob["Job: e2e-headed / e2e-fixed-port"]
    end

    subgraph "Validation Output"
        E2EJob --> Result["Green CI Status / Release Artifacts"]
    end
```
Sources: [.github/workflows/ci.yml:1-141](), [.github/workflows/e2e-headed.yml:32-93]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [docs/guide/plugins.md](docs/guide/plugins.md)
- [docs/zh/guide/plugins.md](docs/zh/guide/plugins.md)
- [extension/dist/background.js](extension/dist/background.js)
- [extension/src/background.test.ts](extension/src/background.test.ts)
- [extension/src/background.ts](extension/src/background.ts)
- [extension/src/cdp.test.ts](extension/src/cdp.test.ts)
- [extension/src/cdp.ts](extension/src/cdp.ts)
- [extension/src/protocol.ts](extension/src/protocol.ts)
- [src/browser/cdp.test.ts](src/browser/cdp.test.ts)
- [src/browser/cdp.ts](src/browser/cdp.ts)
- [src/browser/daemon-client.ts](src/browser/daemon-client.ts)
- [src/browser/page.test.ts](src/browser/page.test.ts)
- [src/browser/page.ts](src/browser/page.ts)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/commanderAdapter.test.ts](src/commanderAdapter.test.ts)
- [src/commanderAdapter.ts](src/commanderAdapter.ts)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/output.test.ts](src/output.test.ts)
- [src/output.ts](src/output.ts)
- [src/plugin-path.test.ts](src/plugin-path.test.ts)
- [src/plugin-path.ts](src/plugin-path.ts)
- [src/plugin-runtime.test.ts](src/plugin-runtime.test.ts)
- [src/plugin-runtime.ts](src/plugin-runtime.ts)
- [src/plugin.test.ts](src/plugin.test.ts)
- [src/plugin.ts](src/plugin.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)
- [src/types.ts](src/types.ts)
- [tests/e2e/management.test.ts](tests/e2e/management.test.ts)

</details>



## Purpose and Scope
This wiki page provides formal technical definitions for codebase-specific terms, architectural concepts, and internal components across the OpenCLI repository. It includes explicit code pointers, implementation references, and architectural mappings for engineers contributing to or building upon OpenCLI.

Sources: [src/registry.ts:1-20](), [src/browser/page.ts:1-10]()

---

## Core Architectural Entities

### Adapter
The fundamental unit of extensibility in OpenCLI. An adapter maps a website or external API to one or more CLI commands.
*   **TypeScript/JS Adapter**: Programmatic definitions using the `cli()` builder function [src/registry.ts:71-93](). These support direct use of the `IPage` interface [src/types.ts:72-143]() and custom pipelines.
*   **Implementation**: Represented by the `CliCommand` interface [src/registry.ts:25-50]().
Sources: [src/registry.ts:25-50](), [src/registry.ts:71-93](), [src/types.ts:72-143]()

### cli() Registry
The central registry that stores and indexes all discovered CLI commands.
*   **Implementation**: Managed via `getRegistry()` and `registerCommand()` in [src/registry.ts:14-50]().
Sources: [src/registry.ts:14-50]()

### Strategy
The authentication approach used by an adapter. OpenCLI categorizes authentication requirements to drive capability routing and browser session requirements.
*   **Definitions**: `enum Strategy` (PUBLIC, COOKIE, HEADER/INTERCEPT, UI, LOCAL) [src/registry.ts:7-13]().
Sources: [src/registry.ts:7-13]()

### Access (read/write)
A security and execution attribute assigned to every command, declaring whether it mutates state (`write`) or purely reads data (`read`).
*   **Implementation**: Defined in `CliCommand` [src/registry.ts:35](), used by daemon write lease arbiters.
Sources: [src/registry.ts:35](), [src/browser/daemon-client.ts:46-50]()

### Pipeline
A sequence of declarative operations (steps) executed by the execution engine.
*   **Implementation**: Executed via `executePipeline()` in [src/execution.ts:144]().
*   **Step Registry**: Modular step definitions in `src/pipeline/steps/`.
Sources: [src/execution.ts:144]()

### Template Expression
Dynamic string interpolation using `${{ ... }}` syntax within YAML and pipeline adapters for data binding, path resolution, and argument evaluation.
Sources: [src/execution.ts:1-20]()

### BrowserBridge
The client-side abstraction used by the CLI to interface with the browser runtime.
*   **Implementation**: Implemented across `src/browser/page.ts` [src/browser/page.ts:43-58]() and `src/browser/cdp.ts` [src/browser/cdp.ts:52-104]().
Sources: [src/browser/page.ts:43-58](), [src/browser/cdp.ts:52-104]()

### Daemon
A background local HTTP/WebSocket proxy process running on port `19825` that coordinates between CLI runs and the Chrome Extension bridge.
*   **Implementation**: `src/daemon.ts` [src/daemon.ts:1-20]().
Sources: [src/daemon.ts:1-20]()

### Browser Bridge Extension
A Manifest V3 Chrome Extension that receives commands from the daemon via WebSocket and executes them against Chrome tabs using `chrome.tabs`, `chrome.cookies`, and `chrome.debugger` (CDP).
*   **Implementation**: `extension/src/background.ts` [extension/src/background.ts:1-16]().
Sources: [extension/src/background.ts:1-16]()

### CDP (Chrome DevTools Protocol)
The low-level protocol used to inspect and control Chromium browser instances.
*   **Extension Bridge CDP**: `extension/src/cdp.ts` [extension/src/cdp.ts:82-108]().
*   **Direct CDP Bridge**: `src/browser/cdp.ts` [src/browser/cdp.ts:52-104]().
Sources: [extension/src/cdp.ts:82-108](), [src/browser/cdp.ts:52-104]()

---

## Session and State Management

### Context ID / Profile
An isolation key (`contextId`) that partitions browser sessions, cookies, and storage to separate concurrent user profiles.
*   **Implementation**: Resolved via profile helpers in [src/browser/profile.ts:1-40]() and extension storage [extension/src/background.ts:38-59]().
Sources: [src/browser/profile.ts:1-40](), [extension/src/background.ts:38-59]()

### Session
A logical session name used to group browser tabs and automation state across CLI invocations.
Sources: [src/browser/page.ts:46-55]()

### Tab Lease
A mechanism where the browser extension leases a specific tab to a CLI session, ensuring other commands do not interfere with it.
Sources: [extension/src/background.test.ts:26-30]()

### Owned Tab
A tab explicitly created and owned by OpenCLI automation, subject to automated cleanup policies.
Sources: [src/main.ts:1-20]()

### Automation Window
A dedicated Chrome browser window managed by the extension for OpenCLI operations, separate from the user's primary browsing windows.
Sources: [extension/src/background.ts:179-195]()

### siteSession (ephemeral/persistent)
The persistence mode for site-bound sessions. `ephemeral` sessions are torn down after command completion, while `persistent` sessions retain cookies and local storage across CLI runs.
*   **Implementation**: `Page` constructor options [src/browser/page.ts:52]() and daemon session leases.
Sources: [src/browser/page.ts:52]()

### Site Slots
A concurrency scheduling mechanism that pools access to sites with strict rate limits or single-session requirements.
*   **Implementation**: `src/site-slots.ts` [src/site-slots.ts:1-45]().
Sources: [src/site-slots.ts:1-45]()

### Session Write Lease
An exclusive lease granted to a running `write` command to prevent concurrent mutations from colliding on the same site session.
*   **Implementation**: `DaemonRunContext` and lease arbitration in [src/browser/daemon-client.ts:46-66]().
Sources: [src/browser/daemon-client.ts:46-66]()

### Command Result Unknown
An error state indicating that a command execution result could not be definitively verified (e.g., due to connection drop mid-mutation), preventing unsafe automatic retries.
*   **Implementation**: `UNKNOWN_OUTCOME_CODES` in [src/browser/daemon-client.ts:168-169]().
Sources: [src/browser/daemon-client.ts:168-169]()

---

## Discovery and Build Artifacts

### Manifest / Fast Path
An optimization where OpenCLI loads pre-compiled command metadata from `cli-manifest.json` at startup, bypassing full recursive filesystem scans.
*   **Compiler**: `src/build-manifest.ts` [src/build-manifest.ts:1-10]().
*   **Loader**: `loadFromManifest()` in [src/discovery.ts:122-161]().
Sources: [src/build-manifest.ts:1-10](), [src/discovery.ts:122-161]()

### Discovery
The subsystem responsible for scanning built-in directories, user override folders (`~/.opencli/clis/`), and plugins to register available commands.
*   **Implementation**: `discoverClis()` in [src/discovery.ts:100-116]().
Sources: [src/discovery.ts:100-116]()

### Adapter Shadow / Eject
Mechanisms for overriding built-in adapters with custom user definitions or extracting built-in adapters into `~/.opencli/clis/`.
Sources: [src/discovery.ts:92-94]()

---

## Browser Automation Primitives

### IPage
The core TypeScript interface providing type-safe browser automation operations (navigation, script evaluation, element interaction).
*   **Interface**: `IPage` [src/types.ts:72-143]().
Sources: [src/types.ts:72-143]()

### BasePage
A base abstract class providing common state handling (`_lastUrl`) for browser implementations.
*   **Class**: `BasePage` [src/browser/base-page.ts:1-25]().
Sources: [src/browser/base-page.ts:1-25]()

### BrowserRef
A reference identifier assigned to interactive elements in the DOM snapshot tree, used by actions like `click` and `fillText`.
Sources: [src/types.ts:88-105]()

### AX Tree & DOM Snapshot
Structured representations of the browser page's element hierarchy used by AI agents and command handlers to inspect page state.
*   **Options**: `SnapshotOptions` [src/types.ts:18-27]().
Sources: [src/types.ts:18-27]()

### Stale-Ref Recovery
The mechanism by which the browser bridge detects when a cached target element or page identity has become invalid (e.g., due to DOM re-rendering or tab closure) and re-resolves it.
*   **Implementation**: `isStalePageIdentityError()` in [src/browser/page.ts:35-38]().
Sources: [src/browser/page.ts:35-38]()

### Intercept & Tap
*   **Intercept**: Capturing network requests and responses via CDP or extension listeners.
*   **Tap**: Extracting data directly from global JavaScript state variables in the page context (e.g., `window.__INITIAL_STATE__`).
Sources: [src/types.ts:121-122]()

---

## Error Handling and Observation

### Error Envelope
A standardized JSON structure wrapping command output and error details (`{ok: true, data} / {ok: false, error}`).
Sources: [src/command-output.ts:1-20]()

### Exit Codes
System exit codes returned by the CLI process mapped to specific failure domains.
*   **Implementation**: `EXIT_CODES` in [src/errors.ts:1-35]().
Sources: [src/errors.ts:1-35]()

### Observation Stream & Trace Receipt
Continuous streams of events (network, console, actions) captured during execution, summarized into a trace receipt when errors occur or tracing is enabled.
*   **Implementation**: `src/observation/` subsystem.
Sources: [src/observation/index.ts:1-7]()

---

## Plugins, Extensibility, and Advanced Engines

### Skill
Installable agent capabilities or workflows that guide LLMs in using OpenCLI primitives.
Sources: [README.md:1-20]()

### Plugin & Monorepo Plugin
External packages that register custom commands or adapters into OpenCLI. Monorepo plugins contain multiple adapters under a single repository structure.
*   **Implementation**: `src/plugin.ts` [src/plugin.ts:1-68]().
Sources: [src/plugin.ts:1-68]()

### LockEntry
A record within `plugins.lock.json` capturing the exact source, commit hash, and installation metadata for a plugin.
Sources: [src/plugin.ts:50-60]()

### AutoResearch
An autonomous self-improvement engine that runs evaluation tasks to iteratively optimize adapter reliability and success rates.
Sources: [src/main.ts:1-20]()

### Convention Audit
A repository tooling check that enforces internal coding standards, error lint baselines, and documentation coverage across adapters.
Sources: [src/main.ts:113]()

### Stealth & Human Delay
Anti-detection measures that inject evasion scripts (e.g., modifying `navigator.webdriver`) and add randomized delays to mimic human interaction patterns.
*   **Implementation**: `generateStealthJs()` in [src/browser/base-page.ts:1-15]() and [src/browser/stealth.ts:1-20]().
Sources: [src/browser/base-page.ts:1-15](), [src/browser/stealth.ts:1-20]()

---

## Architectural Mapping Diagrams

### Command Execution Context Map
The following diagram maps user CLI invocation to internal registry resolution, execution pipelines, and browser communication layers.

**Code Entity Mapping: Command Execution**

```mermaid
graph TD
    User["User Input"] --> Main["src/main.ts"]
    Main --> Discovery["Discovery src/discovery.ts"]
    Discovery --> Registry["Registry src/registry.ts"]
    Registry --> Execution["Execution src/execution.ts"]
    
    subgraph "Execution_Domain"
        Execution --> Pipeline["Pipeline Engine src/pipeline/"]
        Execution --> Page["IPage / Page src/browser/page.ts"]
    end
    
    Page --> DaemonClient["DaemonClient src/browser/daemon-client.ts"]
    DaemonClient --> Daemon["Daemon src/daemon.ts"]
    Daemon --> Extension["Extension background.ts"]
    Extension --> CDP["CDP extension/src/cdp.ts"]
```
Sources: [src/main.ts:1-120](), [src/discovery.ts:100-116](), [src/registry.ts:14-50](), [src/execution.ts:100-150](), [src/browser/page.ts:43-58](), [src/browser/daemon-client.ts:1-30](), [src/daemon.ts:1-20](), [extension/src/background.ts:1-16]()

### Browser Bridge Entity Map
The following diagram illustrates the concrete classes and protocols used during browser command execution.

**Code Entity Mapping: Browser Bridge Transport**

```mermaid
sequenceDiagram
    participant CLI as "CLI execution.ts"
    participant Page as "Page src/browser/page.ts"
    participant DC as "daemon-client.ts"
    participant Daemon as "daemon.ts"
    participant Ext as "background.ts"
    participant CDP as "extension/src/cdp.ts"

    CLI->>Page: evaluate(js)
    Page->>DC: sendCommand('exec', {code})
    DC->>Daemon: HTTP POST /command
    Daemon->>Ext: WebSocket.send(command)
    Ext->>CDP: sendDebuggerCommand('Runtime.evaluate')
    CDP-->>Ext: result
    Ext-->>Daemon: WebSocket message
    Daemon-->>DC: HTTP Response
    DC-->>Page: data
    Page-->>CLI: return result
```
Sources: [src/execution.ts:100-150](), [src/browser/page.ts:120-150](), [src/browser/daemon-client.ts:70-110](), [src/daemon.ts:1-50](), [extension/src/background.ts:1-50](), [extension/src/cdp.ts:80-110]()