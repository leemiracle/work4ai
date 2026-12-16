<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/composio · page 5 CLI Tool (@composio/cli) · fetched 2026-11-13 -->

# CLI Tool (@composio/cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ts/packages/cli/README.md](ts/packages/cli/README.md)
- [ts/packages/cli/src/bin.ts](ts/packages/cli/src/bin.ts)
- [ts/packages/cli/src/commands/index.ts](ts/packages/cli/src/commands/index.ts)
- [ts/packages/cli/src/commands/root-help.ts](ts/packages/cli/src/commands/root-help.ts)
- [ts/packages/cli/src/effects/create-tool-router-session.ts](ts/packages/cli/src/effects/create-tool-router-session.ts)
- [ts/packages/cli/src/models/toolkits.ts](ts/packages/cli/src/models/toolkits.ts)
- [ts/packages/cli/src/services/composio-clients-cached.ts](ts/packages/cli/src/services/composio-clients-cached.ts)
- [ts/packages/cli/src/services/composio-clients.ts](ts/packages/cli/src/services/composio-clients.ts)
- [ts/packages/cli/src/services/tools-executor.ts](ts/packages/cli/src/services/tools-executor.ts)
- [ts/packages/cli/test/__utils__/services/test-layer.ts](ts/packages/cli/test/__utils__/services/test-layer.ts)
- [ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts](ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts)
- [ts/packages/cli/test/src/commands/$default.cmd.test.ts](ts/packages/cli/test/src/commands/$default.cmd.test.ts)
- [ts/packages/cli/test/src/commands/root-help-consistency.test.ts](ts/packages/cli/test/src/commands/root-help-consistency.test.ts)
- [ts/packages/cli/test/src/services/composio-client-singleton.test.ts](ts/packages/cli/test/src/services/composio-client-singleton.test.ts)
- [ts/packages/cli/test/src/services/composio-clients-cached.test.ts](ts/packages/cli/test/src/services/composio-clients-cached.test.ts)

</details>



## Purpose and Scope

The `@composio/cli` package provides a command-line interface for interacting with the Composio Platform. It enables developers to manage tools, toolkits, authentication, connected accounts, and triggers directly from the terminal. The CLI supports both TypeScript and Python project workflows and is distributed as pre-compiled binaries for Linux and macOS platforms.

The CLI acts as a bridge between Natural Language intent and Code Entity execution, allowing users to search for tools using semantic queries and execute them with validated JSON payloads.

For detailed command parameters and outputs, see [Commands Reference](#5.1). For internal service design and Effect-based dependency injection, see [Services Architecture](#5.2). For code generation and setup plugin details, see [Code Generation & Setup Plugins](#5.3). For binary distribution and upgrade pipelines, see [Binary Build, Distribution & Upgrade](#5.4).

Sources: [ts/packages/cli/README.md:1-167](), [ts/packages/cli/package.json:1-99](), [docs/content/docs/cli.mdx:1-15]()

---

## Installation Methods

### Binary Installation (Recommended)

The primary installation method uses a shell script that downloads pre-compiled binaries from GitHub Releases:

```bash
curl -fsSL https://composio.dev/install | bash
```

The `install.sh` script performs the following steps:

1. Detects the operating system and architecture (`uname -ms`)
2. Resolves the target artifact name based on platform:
   - `Darwin x86_64` → `composio-darwin-x64.zip`
   - `Darwin arm64` → `composio-darwin-aarch64.zip`
   - `Linux x86_64` → `composio-linux-x64.zip`
   - `Linux aarch64` → `composio-linux-aarch64.zip`
3. Downloads the appropriate `.zip` archive from the latest GitHub Release
4. Extracts the binary to `~/.composio/bin/composio`
5. Updates shell configuration files (`.bashrc`, `.zshrc`) to add `~/.composio/bin` to `PATH`

Sources: [docs/content/docs/cli.mdx:17-35](), [ts/packages/cli/package.json:29-33]()

### npm Installation (Fallback)

The CLI is also available via npm as a fallback for platforms without pre-built binaries:

```bash
npm install -g @composio/cli
```

Note that `@composio/cli` is marked as private in `package.json` and is not published to npm via the standard Changesets workflow. The npm package serves as a compatibility layer.

Sources: [ts/packages/cli/package.json:6]()

---

## CLI Architecture Overview

The CLI is built using the **Bun** runtime and leverages the **Effect** library for dependency injection, structured concurrency, and command-line parsing.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User["UserTerminal"]
        SearchIntent["SemanticSearchQuery"]
        ExecuteIntent["ToolExecutionIntent"]
    end

    subgraph "CodeEntitySpace"
        BinEntry["bin.ts"]
        CliMain["cli-main.ts"]
        RootCmd["buildRootCommand src/commands/index.ts"]
        ToolsExec["ToolsExecutor src/services/tools-executor.ts"]
        ClientSingleton["ComposioClientSingleton src/services/composio-clients.ts"]
        ToolkitRepo["ComposioToolkitsRepositoryCached src/services/composio-clients-cached.ts"]
        UserConfig["ComposioCliUserConfig src/services/cli-user-config.ts"]
    end

    subgraph "ExternalInfrastructure"
        API["backend.composio.dev"]
        Keyring["OSKeyring"]
        FileSystem["FileSystem ~/.composio/"]
    end

    User -->|"composio execute GITHUB_ISSUE"| BinEntry
    User -->|"composio search"| BinEntry
    BinEntry --> CliMain
    CliMain --> RootCmd
    RootCmd --> ExecuteIntent
    RootCmd --> SearchIntent
    
    ExecuteIntent --> ToolsExec
    SearchIntent --> ToolkitRepo
    
    ToolsExec --> ClientSingleton
    ToolkitRepo --> ClientSingleton
    ClientSingleton --> API
    
    CliMain --> UserConfig
    UserConfig --> Keyring
    UserConfig --> FileSystem
```
*CLI Architecture Overview: Natural Language Mapping to Code Entities*

The entry point [ts/packages/cli/src/bin.ts:1-27]() handles background worker invocation and dispatches CLI execution to `cli-main.ts`, which wires up Effect layers and executes commands defined in [ts/packages/cli/src/commands/index.ts:73-102]().

Sources: [ts/packages/cli/src/bin.ts:1-27](), [ts/packages/cli/src/commands/index.ts:73-102](), [ts/packages/cli/src/services/tools-executor.ts:113-134](), [ts/packages/cli/src/services/composio-clients.ts:105-126]()

---

## Command Structure & Reference

The CLI uses a hierarchical command structure defined with `effect/cli`.

### Core Command Mapping

| CLI Command | Code Entity / Service | Purpose |
|-------------|-----------------------|---------|
| `login` | `loginCmd` (`src/commands/login/login.cmd.ts`) | Authenticates user and saves key to OS Keyring |
| `execute` | `ToolsExecutor` (`src/services/tools-executor.ts`) | Runs a tool by slug with JSON data |
| `search` | `toolsCmd$Search` (`src/commands/tools/search/tools.search.cmd.ts`) | Semantic search for tools/toolkits |
| `link` | `connectedAccountsCmd$Link` (`src/commands/connected-accounts/link/connected-accounts.link.cmd.ts`) | Connects a new external account (OAuth/API Key) |
| `listen` | `listenCmd` (`src/commands/listen.cmd.ts`) | Real-time trigger event monitoring via Pusher |
| `run` | `runCmd` (`src/commands/run/run.cmd.ts`) | Executes scripts or subagents |

For a complete list of parameters, flags, and usage patterns, see **[Commands Reference](#5.1)**.

Sources: [ts/packages/cli/src/commands/index.ts:73-102](), [ts/packages/cli/src/commands/root-help.ts:55-84](), [ts/packages/cli/README.md:27-52]()

---

## Internal Services & Design Patterns

The CLI utilizes an **Effect-based dependency injection** pattern to manage its internal services, configuration layers, and caching strategies.

### Key Services

- **ComposioClientSingleton**: Manages lazily instantiated clients (`ComposioClientShape`) configured with user API keys, project scopes, and telemetry headers [ts/packages/cli/src/services/composio-clients.ts:105-126]().
- **ToolsExecutor**: Orchestrates tool execution via the Tool Router, handling parameter normalization, permission gates, and file uploads [ts/packages/cli/src/services/tools-executor.ts:113-134]().
- **ComposioToolkitsRepositoryCached**: Provides a caching wrapper around toolkit, tool, and trigger catalogs using atomic writes [ts/packages/cli/src/services/composio-clients-cached.ts:167-173]().
- **ComposioCliUserConfig**: Manages user preferences, developer mode settings, and feature flags.

For a deep dive into the service implementations, caching logic, and Effect dependency layers, see **[Services Architecture](#5.2)**.

Sources: [ts/packages/cli/src/services/composio-clients.ts:105-172](), [ts/packages/cli/src/services/tools-executor.ts:113-134](), [ts/packages/cli/src/services/composio-clients-cached.ts:167-173]()

---

## Execution Flow: Natural Language to Tool Result

This sequence diagram bridges natural language execution intent to the specific TypeScript classes and service methods invoked during tool execution.

```mermaid
sequenceDiagram
    participant User as "UserTerminal"
    participant Cmd as "rootToolsCmd$Execute<br/>tools.execute.cmd.ts"
    participant Exec as "ToolsExecutorLive<br/>tools-executor.ts"
    participant Context as "resolveToolRouterSessionContext<br/>create-tool-router-session.ts"
    participant API as "ComposioBackendAPI<br/>backend.composio.dev"

    User->>Cmd: "composio execute GITHUB_CREATE_ISSUE -d '{}'"
    Cmd->>Exec: execute("GITHUB_CREATE_ISSUE", params)
    Note over Exec: Validate tool input definitions & setup uploadable files
    Exec->>Context: resolveToolRouterSessionContext(client, userId, options)
    Context->>API: POST /api/v1/tool-router/sessions
    API-->>Context: SessionId & Connection Details
    Context-->>Exec: ToolRouterSessionContext
    Exec->>API: POST /api/v1/tool-router/execute
    API-->>Exec: SessionExecuteResponse
    Exec-->>Cmd: ToolExecuteResponse
    Cmd->>User: Formatted JSON/Table Output
```
*Execution Flow: Command Line Invocation to Tool Router API*

Sources: [ts/packages/cli/src/services/tools-executor.ts:113-134](), [ts/packages/cli/src/effects/create-tool-router-session.ts:58-75](), [ts/packages/cli/src/commands/index.ts:97]()

---

## Code Generation & Setup Plugins

The CLI includes advanced pipeline generators that introspect remote toolkit schemas and produce typed client code and agent host integrations.

- **`generate` Pipelines**: Automatically detect project language (Python or TypeScript) and generate type stubs for toolkits, tools, and triggers using `ts-builders` [ts/packages/cli/README.md:45-47]().
- **`setup` Plugin Installation**: Installs CLI skills and agent host configurations for platforms like Claude Code, Codex, and OpenClaw [ts/packages/cli/README.md:25,49]().

For detailed implementation of generation pipelines and stub builders, see [Code Generation & Setup Plugins](#5.3).

Sources: [ts/packages/cli/README.md:25,45-49](), [ts/packages/cli/src/commands/generate/generate.cmd.ts]()

---

## Binary Build, Distribution & Upgrade

The CLI is packaged and distributed via automated release workflows targeting multiple OS platforms.

- **Bun Cross-Compilation**: Compiles self-contained binaries for `linux-x64`, `linux-arm64`, `darwin-x64`, and `darwin-arm64`.
- **Distribution & Self-Upgrade**: Integrates with GitHub Releases to provide seamless binary downloads via `install.sh` and self-upgrade checks via `composio upgrade` [ts/packages/cli/README.md:48]().

For build scripts, cross-compilation configurations, and release mechanics, see [Binary Build, Distribution & Upgrade](#5.4).

Sources: [ts/packages/cli/README.md:48](), [ts/packages/cli/package.json:29-33]()

---

## Child Pages
- [Commands Reference](#5.1) — Detailed documentation of all CLI commands, parameters, and usage patterns.
- [Services Architecture](#5.2) — Internal logic of the CLI, including Effect-based DI, caching, and client singletons.
- [Code Generation & Setup Plugins](#5.3) — Technical details of code generation pipelines, stub builders, and setup skills.
- [Binary Build, Distribution & Upgrade](#5.4) — Bun compilation targets, release workflows, and upgrade management.

---

