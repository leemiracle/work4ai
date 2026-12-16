<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [cli/cli.js](cli/cli.js)
- [cli/package.json](cli/package.json)
- [cli/src/cli/utils/launcherProcess.js](cli/src/cli/utils/launcherProcess.js)
- [next.config.mjs](next.config.mjs)
- [open-sse/utils/proxyFetch.js](open-sse/utils/proxyFetch.js)
- [package.json](package.json)
- [tests/unit/cli-launcher-process.test.js](tests/unit/cli-launcher-process.test.js)
- [tests/unit/econnreset-repro.test.js](tests/unit/econnreset-repro.test.js)
- [tests/unit/proxy-keepalive-dead-socket.test.js](tests/unit/proxy-keepalive-dead-socket.test.js)

</details>



This page is a parent-level guide to setting up and beginning to use **9Router**. It outlines the available setup routes, the first-use workflow, the basic configuration concepts, and where the CLI fits. For detailed instructions, see [Installation](#2.1), [Quick Start](#2.2), [Configuration Basics](#2.3), and [CLI Terminal App](#2.4).

Sources: [README.md:74-108](), [package.json:6-20](), [cli/package.json:1-23]()

---

## 1. Installation Overview

The project documents a global npm installation for using the published `9router` CLI. For running the repository locally, the README describes a source-based setup; it also identifies source or Docker execution as the expected path because the root package is private. The repository’s root package requires Node.js `>=20.18.1`. [README.md:76-108](), [package.json:1-8]()

The installation route determines what you do next: start the CLI, or run the application from the source checkout. For prerequisites and detailed installation instructions, see [Installation](#2.1).

Sources: [README.md:76-108](), [package.json:1-8]()

### Installation Channels to Code Entity Mappings

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        GlobalNpm["Global npm installation"]
        SourceSetup["Source setup"]
        DockerPath["Docker execution path"]
    end

    subgraph "Code_Entity_Space"
        NpmCommand["README.md npm install -g 9router"]
        SourceCommand["README.md npm install and npm run dev"]
        PrivatePackage["package.json private true"]
        DockerMention["README.md source/Docker execution note"]
    end

    GlobalNpm --> NpmCommand
    SourceSetup --> SourceCommand
    SourceSetup --> PrivatePackage
    DockerPath --> DockerMention
```

Sources: [README.md:76-108](), [package.json:1-8]()

---

## 2. Quick Start Overview

The documented first-use path is to start 9Router, open its dashboard, connect a provider, and configure a compatible client to use the local API endpoint. The README identifies `http://localhost:20128` as the dashboard address and `http://localhost:20128/v1` as the API endpoint. [README.md:74-98](), [README.md:132-135]()

The README’s example uses Kiro AI or OpenCode Free as provider choices and shows a client configuration with an API key and model identifier. For the full first-time workflow, see [Quick Start](#2.2). [README.md:85-98]()

Sources: [README.md:74-98](), [README.md:132-135]()

---

## 3. Configuration Basics Overview

At a high level, getting started involves connecting upstream providers and choosing models for client requests. The README describes automatic fallback between subscription, low-cost, and free model tiers, alongside multiple provider accounts and format translation. [README.md:38-42](), [README.md:55-69]()

Providers, models, aliases, combos, and settings are covered in more detail on [Configuration Basics](#2.3). This page introduces how those concepts fit into the setup workflow rather than detailing configuration schemas.

Sources: [README.md:38-42](), [README.md:55-69]()

---

## 4. CLI Terminal App & Runtime Architecture

The `9router` package exposes the `9router` binary. Its launcher supports options such as selecting a port or host, suppressing browser launch, showing logs, and tray mode; it also provides `connect` and `show` commands for configuring or inspecting local CLI-tool settings. [cli/package.json:1-7](), [cli/cli.js:146-191]()

The CLI launcher also checks or installs runtime dependencies for SQLite and tray support. For the CLI’s menus, API client, tray behavior, and runtime hooks, see [CLI Terminal App](#2.4). [cli/cli.js:76-77](), [cli/cli.js:107-113]()

### Terminal and Runtime Entity Mappings

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        TerminalBinary["Terminal binary"]
        ToolConfiguration["CLI tool configuration"]
        SqliteRuntime["SQLite runtime dependencies"]
        TrayRuntime["Tray runtime"]
    end

    subgraph "Code_Entity_Space"
        RouterBin["cli/package.json bin 9router"]
        Launcher["cli/cli.js"]
        ConnectCommand["cli/cli.js connect command"]
        ShowCommand["cli/cli.js show command"]
        SqliteHook["cli/hooks/sqliteRuntime"]
        TrayHook["cli/hooks/trayRuntime"]
    end

    TerminalBinary --> RouterBin
    TerminalBinary --> Launcher
    ToolConfiguration --> ConnectCommand
    ToolConfiguration --> ShowCommand
    SqliteRuntime --> SqliteHook
    TrayRuntime --> TrayHook
```

Sources: [cli/package.json:1-7](), [cli/cli.js:76-77](), [cli/cli.js:93-113](), [cli/cli.js:146-191]()

---

## Next Steps

1. Review supported setup routes and prerequisites in [Installation](#2.1).
2. Follow [Quick Start](#2.2) to connect a provider and make an initial request.
3. Learn how providers, models, combos, and settings relate in [Configuration Basics](#2.3).
4. Explore the launcher and CLI features in [CLI Terminal App](#2.4).

Sources: [README.md:18-18](), [README.md:74-98](), [cli/package.json:1-7]()

---

