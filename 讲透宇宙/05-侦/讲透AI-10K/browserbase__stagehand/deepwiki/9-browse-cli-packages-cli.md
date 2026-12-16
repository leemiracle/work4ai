<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 9 Browse CLI (packages/cli) · fetched 2026-11-19 -->

# Browse CLI (packages/cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/bin/run.js](packages/cli/bin/run.js)
- [packages/cli/skills/browse/SKILL.md](packages/cli/skills/browse/SKILL.md)
- [packages/cli/src/commands/cloud/search.ts](packages/cli/src/commands/cloud/search.ts)
- [packages/cli/src/commands/screenshot.ts](packages/cli/src/commands/screenshot.ts)
- [packages/cli/src/commands/snapshot.ts](packages/cli/src/commands/snapshot.ts)
- [packages/cli/src/lib/driver/commands/snapshot.ts](packages/cli/src/lib/driver/commands/snapshot.ts)
- [packages/cli/src/lib/driver/commands/types.ts](packages/cli/src/lib/driver/commands/types.ts)
- [packages/cli/tests/cli-cloud-contract.test.ts](packages/cli/tests/cli-cloud-contract.test.ts)

</details>



This page provides an overview of the `browse` CLI (`packages/cli`), an `oclif`-based, agent-friendly command-line tool designed for browser automation, Browserbase cloud resource management, skill discovery, and template scaffolding [packages/cli/skills/browse/SKILL.md:1-17](), [packages/cli/README.md:5-29]().

As a PARENT page, this document outlines the high-level architecture and subsystem organization of the CLI. For deep technical details, refer to the child pages:
- [CLI Architecture and Daemon](#9.1) — Oclif bootstrap via `bin/run.js`, local driver daemon, session manager, and mode resolution [packages/cli/bin/run.js:1-36](), [packages/cli/README.md:44-74]().
- [CLI Commands and Ref System](#9.2) — Browser interaction commands, driver command handlers, cursor overlay, and element reference / XPath maps [packages/cli/src/lib/driver/commands/snapshot.ts:1-36](), [packages/cli/README.md:89-136]().
- [Cloud Resource Management Commands](#9.3) — `browse cloud` commands for sessions, projects, named contexts, extensions, fetch, and search APIs [packages/cli/src/commands/cloud/search.ts:32-72](), [packages/cli/README.md:28-28]().
- [Skills, Functions, and Templates](#9.4) — Browse.sh catalog integration (`browse skills`), Browserbase Functions development/invocation, and template scaffolding [packages/cli/skills/browse/SKILL.md:21-34]().
- [CLI Telemetry, Diagnostics, and Self-Healing](#9.5) — Anonymous install-id tracking, PostHog telemetry, structured errors, `browse doctor`, and daemon recovery [packages/cli/bin/run.js:23-27](), [packages/cli/README.md:74-74]().

Sources: [packages/cli/bin/run.js:1-36](), [packages/cli/README.md:5-74](), [packages/cli/skills/browse/SKILL.md:1-34](), [packages/cli/src/commands/cloud/search.ts:32-72](), [packages/cli/src/lib/driver/commands/snapshot.ts:1-36]()

---

## Overview of the Browse CLI

The `browse` CLI serves as a unified interface for developers and AI agents to drive browser sessions and interact with Browserbase cloud APIs [packages/cli/skills/browse/SKILL.md:1-17](), [packages/cli/README.md:5-29](). Built using `@oclif/core` [packages/cli/bin/run.js:35-36](), the CLI handles command routing, flag parsing, and help generation through an executable entry point (`bin/run.js`) [packages/cli/bin/run.js:1-36]().

It operates in two major modes: 
- **Local mode**, launching or attaching to a managed Chrome/Chromium browser instance on the user’s machine [packages/cli/README.md:54-62]().
- **Remote mode**, connecting to Browserbase’s managed cloud browser sessions via API key authentication (`BROWSERBASE_API_KEY`) [packages/cli/skills/browse/SKILL.md:4-68]().

To maintain state and enable persistent browser sessions, `browse` runs a lightweight per-session daemon process that handles cookies, local storage, open tabs, and snapshot references across multiple CLI invocations [packages/cli/README.md:44-47]().

Common browser automation commands include navigation, clicking, typing, selecting, mouse coordination, network capture, session management, and telemetry [packages/cli/README.md:25-28](). Support for raw coordinates and accessibility-tree references (`@0-12`) enables flexible interaction models [packages/cli/README.md:89-121]().

Sources: [packages/cli/bin/run.js:1-36](), [packages/cli/README.md:5-121](), [packages/cli/skills/browse/SKILL.md:1-34]()

---

## Architecture and Command Organization

The CLI architecture centers around an `oclif` command structure executed via `bin/run.js` [packages/cli/bin/run.js:1-36](). Commands are categorized into core topics such as browser driver operations (`browse open`, `browse snapshot`), cloud management (`browse cloud fetch`, `browse cloud search`) [packages/cli/src/commands/cloud/search.ts:32-72](), skill discovery (`browse skills`) [packages/cli/skills/browse/SKILL.md:32-33](), and media capture (`browse screenshot`) [packages/cli/src/commands/screenshot.ts:13-24]().

The system uses a layered design with a daemon/service manager at its core to maintain persistent browser sessions and state across commands, routing communication via a JSON-RPC protocol to a session manager responsible for handling page and browser interactions [packages/cli/README.md:44-47]().

### Diagram: CLI Command and Subsystem Architecture

```mermaid
graph TB
    subgraph OclifBootstrap["Oclif Bootstrap & Runtime"]
        BinRun["bin/run.js<br/>packages/cli/bin/run.js:1-37"]
        DotenvLoad["loadDotenvConfig()<br/>packages/cli/bin/run.js:18-18"]
        OclifExecute["execute()<br/>packages/cli/bin/run.js:35-36"]
    end

    subgraph CommandModules["Command Modules"]
        DriverCmds["Driver Commands<br/>packages/cli/src/commands/snapshot.ts:9-57"]
        CloudCmds["Cloud Commands<br/>packages/cli/src/commands/cloud/search.ts:32-120"]
        ScreenshotCmd["Screenshot Command<br/>packages/cli/src/commands/screenshot.ts:13-86"]
    end

    subgraph DaemonLayer["Daemon & Session Layer"]
        DriverHandlers["snapshotHandlers<br/>packages/cli/src/lib/driver/commands/snapshot.ts:6-36"]
        CommandNames["DriverCommandNameSchema<br/>packages/cli/src/lib/driver/commands/types.ts:38-40"]
    end

    BinRun --> DotenvLoad
    BinRun --> OclifExecute
    OclifExecute --> DriverCmds
    OclifExecute --> CloudCmds
    OclifExecute --> ScreenshotCmd

    DriverCmds --> DriverHandlers
    ScreenshotCmd --> DriverHandlers
    CloudCmds --> CommandNames
```

Sources: [packages/cli/bin/run.js:1-36](), [packages/cli/src/commands/cloud/search.ts:32-120](), [packages/cli/src/commands/screenshot.ts:13-86](), [packages/cli/src/commands/snapshot.ts:9-57](), [packages/cli/src/lib/driver/commands/snapshot.ts:6-36](), [packages/cli/src/lib/driver/commands/types.ts:38-40]()

---

## Natural Language Space to Code Entity Space

The `browse` CLI bridges natural language or terminal command inputs with internal TypeScript classes and command handlers. The mapping process routes user intents through `oclif` commands and driver abstractions to execute concrete browser operations.

User-level commands (e.g., `browse snapshot --full` or `browse cloud search`) map to dedicated `oclif` command classes in `src/commands/`, which then invoke runtime driver commands that call handlers implementing interactions in `src/lib/driver/commands/`.

### Diagram: Natural Language Space to Code Entity Space Mapping

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        PromptUser["Agent Instruction:<br/>'Take an accessibility snapshot'"]
        CliInvoke["Terminal Command:<br/>'browse snapshot --full'"]
    end

    subgraph OclifRouting["Oclif Routing & Parsers"]
        SnapshotCmd["Snapshot Command Class<br/>packages/cli/src/commands/snapshot.ts:9-57"]
        SearchCmd["Search Command Class<br/>packages/cli/src/commands/cloud/search.ts:32-120"]
        ScreenshotCmd["Screenshot Command Class<br/>packages/cli/src/commands/screenshot.ts:13-86"]
    end

    subgraph CodeEntities["Code Entity Space"]
        RunDriverCommand["runDriverCommandFromFlags()<br/>packages/cli/src/commands/snapshot.ts:47-55"]
        SnapshotHandlers["snapshotHandlers<br/>packages/cli/src/lib/driver/commands/snapshot.ts:6-36"]
        SearchApi["requestBrowserbaseJson()<br/>packages/cli/src/commands/cloud/search.ts:78-91"]
    end

    PromptUser --> CliInvoke
    CliInvoke --> SnapshotCmd
    CliInvoke --> SearchCmd
    CliInvoke --> ScreenshotCmd

    SnapshotCmd --> RunDriverCommand
    RunDriverCommand --> SnapshotHandlers
    SearchCmd --> SearchApi
```

Sources: [packages/cli/src/commands/cloud/search.ts:32-120](), [packages/cli/src/commands/screenshot.ts:13-86](), [packages/cli/src/commands/snapshot.ts:9-57](), [packages/cli/src/lib/driver/commands/snapshot.ts:6-36]()

---

## Subsystem Overviews and Child Page Links

### 1. CLI Architecture and Daemon
The CLI utilizes a background driver daemon to maintain session persistence, allowing cookies, local storage, and snapshot reference maps (`xpathMap`, `urlMap`) to endure across distinct command invocations. This daemon handles local versus remote browser target resolution based on command flags, manages connection reuse, and supports direct CDP endpoints or auto-discovery of running browsers [packages/cli/README.md:44-72](). For a comprehensive technical breakdown, see [CLI Architecture and Daemon](#9.1).

Sources: [packages/cli/README.md:44-72]()

---

### 2. CLI Commands and Ref System
The core browser interaction commands allow users and agents to perform actions like click, fill, type, tab-switching, and navigation, using either accessibility snapshot refs (e.g., `@0-12`) or standard CSS/XPath selectors. The system supports raw coordinate mouse input commands and screenshot generation [packages/cli/src/commands/screenshot.ts:13-86](). These commands delegate to well-typed command handlers that parse and validate inputs rigorously using Zod schemas [packages/cli/src/lib/driver/commands/snapshot.ts:8-14](). For detailed command and ref system documentation, consult [CLI Commands and Ref System](#9.2).

Sources: [packages/cli/README.md:89-136](), [packages/cli/src/commands/screenshot.ts:13-86](), [packages/cli/src/lib/driver/commands/snapshot.ts:8-14]()

---

### 3. Cloud Resource Management Commands
The `browse cloud` namespace exposes commands to manage Browserbase cloud resources such as browser sessions, projects, context aliases, Chrome extensions, and fetch/search APIs [packages/cli/README.md:28-28](). For example, the `browse cloud search` command queries the Browserbase Search API with configurable providers (`parallel`, `exa`) and output formats [packages/cli/src/commands/cloud/search.ts:32-120](). Full technical details appear in [Cloud Resource Management Commands](#9.3).

Sources: [packages/cli/README.md:28-28](), [packages/cli/src/commands/cloud/search.ts:32-120]()

---

### 4. Skills, Functions, and Templates
The CLI integrates with Browse.sh, the open web skills catalog, enabling discovery, addition, and display of skills that codify interactions with popular websites [packages/cli/skills/browse/SKILL.md:2-33](). It supports Browserbase Functions command lines for local development, publishing, and invocation, alongside template scaffolding commands that help bootstrap new projects or functions aligned with Stagehand’s architecture [packages/cli/skills/browse/SKILL.md:21-34](). See [Skills, Functions, and Templates](#9.4) for a detailed guide.

Sources: [packages/cli/skills/browse/SKILL.md:1-34]()

---

### 5. CLI Telemetry, Diagnostics, and Self-Healing
To improve reliability and observability, the CLI implements install-id-based anonymous telemetry, environment loading checks (`bin/run.js`), structured error hints, and diagnostics via `browse doctor` [packages/cli/bin/run.js:11-28](), [packages/cli/README.md:74-74](). Self-healing capabilities attempt to recover from common daemon or browser failures with automatic retries and backoff. Detailed explanations and mechanisms are available in [CLI Telemetry, Diagnostics, and Self-Healing](#9.5).

Sources: [packages/cli/bin/run.js:11-28](), [packages/cli/README.md:74-74]()

---

This page serves as a top-level overview for the Browse CLI package. Navigate to the linked child pages for deeper technical details on specific subsystems and command groups.

---

