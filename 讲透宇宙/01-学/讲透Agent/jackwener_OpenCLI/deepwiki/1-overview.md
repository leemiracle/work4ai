<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 1 Overview · fetched 2026-11-13 -->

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

