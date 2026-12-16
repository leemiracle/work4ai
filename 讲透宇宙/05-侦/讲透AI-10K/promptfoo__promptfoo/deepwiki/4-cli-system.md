<!-- source: DeepWiki mcp.deepwiki.com · repo promptfoo/promptfoo · page 4 CLI System · fetched 2026-11-19 -->

# CLI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [site/docs/configuration/expected-outputs/deterministic.md](site/docs/configuration/expected-outputs/deterministic.md)
- [site/docs/configuration/expected-outputs/index.md](site/docs/configuration/expected-outputs/index.md)
- [site/docs/configuration/reference.md](site/docs/configuration/reference.md)
- [site/docs/usage/command-line.md](site/docs/usage/command-line.md)
- [src/app/src/pages/eval-creator/components/AssertsForm.tsx](src/app/src/pages/eval-creator/components/AssertsForm.tsx)
- [src/assertions/index.ts](src/assertions/index.ts)
- [src/commands/eval.ts](src/commands/eval.ts)
- [src/commands/logs.ts](src/commands/logs.ts)
- [src/commands/mcp/lib/toolRegistry.ts](src/commands/mcp/lib/toolRegistry.ts)
- [src/commands/mcp/server.ts](src/commands/mcp/server.ts)
- [src/commands/mcp/tools/logs.ts](src/commands/mcp/tools/logs.ts)
- [src/evaluator.ts](src/evaluator.ts)
- [src/index.ts](src/index.ts)
- [src/logger.ts](src/logger.ts)
- [src/main.ts](src/main.ts)
- [src/types/index.ts](src/types/index.ts)
- [src/util/logs.ts](src/util/logs.ts)
- [test/commands/logs.test.ts](test/commands/logs.test.ts)
- [test/commands/mcp/lib/toolRegistry.test.ts](test/commands/mcp/lib/toolRegistry.test.ts)
- [test/commands/mcp/server.test.ts](test/commands/mcp/server.test.ts)
- [test/index.test.ts](test/index.test.ts)
- [test/logger.test.ts](test/logger.test.ts)
- [test/smoke/filters-and-flags.test.ts](test/smoke/filters-and-flags.test.ts)
- [test/smoke/mcp.test.ts](test/smoke/mcp.test.ts)
- [test/types/index.test.ts](test/types/index.test.ts)

</details>



This page documents the architecture and command surface of the `promptfoo` command-line interface — how it is bootstrapped, how commands are registered, and the global mechanisms (option propagation, logging, graceful shutdown) that apply to all commands.

For documentation on the evaluation logic that `promptfoo eval` triggers, see [Eval Command](#4.2). For the red team subcommands in detail, see [Red Team System](#5). For environment variable resolution logic and all `PROMPTFOO_` variables, see [Environment and Logging](#4.4).

---

## Entry Point

The CLI is defined in [src/main.ts](), which exports the `main()` async function and serves as the top-level entry point for the `promptfoo` binary.

The module determines whether it is being run directly using `isMainModule()` [src/mainUtils.ts:34](), which resolves symlinks correctly to handle npm global bin symlinks [src/main.ts:153-158]().

When run as the main module, the sequence is:
1.  **Environment Setup**: Call `setupEnvFilesFromArgv()` and `initializeRunLogging()` [src/main.ts:55-56]().
2.  **Infrastructure**: Check for updates via `checkForUpdates()` [src/main.ts:63]() and run database migrations via `runDbMigrations()` [src/main.ts:64]().
3.  **Config Loading**: Load the default configuration via `loadDefaultConfig()` unless skipped [src/main.ts:66-69]().
4.  **Command Registration**: Initialize the `Commander.js` program and register all commands [src/main.ts:71-135]().
5.  **Execution**: Parse arguments via `program.parseAsync()` [src/main.ts:147]().
6.  **Cleanup**: Call `shutdownGracefully()` in the `finally` block of `main()` to flush telemetry and close resources [src/mainUtils.ts:37]().

For details, see [CLI Architecture](#4.1).

Sources: [src/main.ts:53-176](), [src/mainUtils.ts:34-37]()

---

## Startup Sequence

**Diagram: main() startup sequence**

```mermaid
sequenceDiagram
    participant "process" as "Node process"
    participant "main.ts" as "main()"
    participant "logger.ts" as "initializeRunLogging()"
    participant "updates.ts" as "checkForUpdates()"
    participant "migrate.ts" as "runDbMigrations()"
    participant "config/default.ts" as "loadDefaultConfig()"
    participant "Commander" as "program: Command"
    participant "commands/*" as "command modules"

    "process"->"main.ts": "isMainModule()" = true
    "main.ts"->"logger.ts": "initializeRunLogging()"
    "main.ts"->"updates.ts": "checkForUpdates()"
    "main.ts"->"migrate.ts": "runDbMigrations()"
    "main.ts"->"config/default.ts": "loadDefaultConfig()"
    "main.ts"->"Commander": "new Command('promptfoo')"
    "main.ts"->"commands/*": register each command
    "main.ts"->"main.ts": "addCommonOptionsRecursively(program)"
    "main.ts"->"Commander": "program.parseAsync()"
```

Sources: [src/main.ts:53-147]()

---

## Command Registration

All commands are registered inside `main()` by calling module-level factory functions that receive the root `program: Command` object and, where needed, `defaultConfig` and `defaultConfigPath` [src/main.ts:87-135]().

**Diagram: command module map (factory function → registered command)**

```mermaid
graph LR
    program["program: Command"]

    subgraph "src/commands/"
        evalCommand["evalCommand()"]
        initCommand["initCommand()"]
        viewCommand["viewCommand()"]
        mcpCommand["mcpCommand()"]
        shareCommand["shareCommand()"]
        authCommand["authCommand()"]
        cacheCommand["cacheCommand()"]
        configCommand["configCommand()"]
        debugCommand["debugCommand()"]
        deleteCommand["deleteCommand()"]
        exportCommand["exportCommand()"]
        feedbackCommand["feedbackCommand()"]
        importCommand["importCommand()"]
        listCommand["listCommand()"]
        logsCommand["logsCommand()"]
        modelScanCommand["modelScanCommand()"]
        setupRetryCommand["setupRetryCommand()"]
        validateCommand["validateCommand()"]
        showCommand["showCommand()"]
        generateDatasetCommand["generateDatasetCommand()"]
        generateAssertionsCommand["generateAssertionsCommand()"]
    end

    subgraph "src/codeScan/"
        codeScansCommand["codeScansCommand()"]
    end

    subgraph "src/redteam/commands/"
        redteamInitCommand["initCommand()"]
        redteamGenerateCommand["redteamGenerateCommand()"]
        redteamRunCommand["redteamRunCommand()"]
        redteamDiscoverCommand["discoverCommand()"]
        redteamReportCommand["redteamReportCommand()"]
        redteamSetupCommand["redteamSetupCommand()"]
        redteamPluginsCommand["pluginsCommand()"]
    end

    program --> evalCommand
    program --> initCommand
    program --> viewCommand
    program --> mcpCommand
    program --> shareCommand
    program --> authCommand
    program --> cacheCommand
    program --> configCommand
    program --> debugCommand
    program --> deleteCommand
    program --> exportCommand
    program --> feedbackCommand
    program --> importCommand
    program --> listCommand
    program --> logsCommand
    program --> modelScanCommand
    program --> setupRetryCommand
    program --> validateCommand
    program --> showCommand
    program --> generateDatasetCommand
    program --> generateAssertionsCommand
    program --> codeScansCommand

    redteamBase["redteamBaseCommand: Command"]
    program --> redteamBase
    redteamBase --> redteamInitCommand
    redteamBase --> redteamGenerateCommand
    redteamBase --> redteamRunCommand
    redteamBase --> redteamDiscoverCommand
    redteamBase --> redteamReportCommand
    redteamBase --> redteamSetupCommand
    redteamBase --> redteamPluginsCommand
```

Sources: [src/main.ts:87-135]()

---

## Common Options — `addCommonOptionsRecursively`

`addCommonOptionsRecursively(command: Command)` walks the entire command tree and attaches global options and a `postAction` hook to every node [src/main.ts:137]().

| Option | Flag | Description |
|--------|------|-------------|
| Verbose | `-v, --verbose` | Show debug logs [site/docs/usage/command-line.md:75]() |
| Env file | `--env-file, --env-path <path>` | Path to a `.env` file (supports multiple) [site/docs/usage/command-line.md:74]() |
| Help | `--help` | Display help information [site/docs/usage/command-line.md:76]() |

The `postAction` hook ensures that error information is printed from `cliState.errorLogFile` and `cliState.debugLogFile` after command completion [src/main.ts:139-145]().

For details, see [CLI Architecture](#4.1).

Sources: [src/main.ts:137-145](), [site/docs/usage/command-line.md:72-77]()

---

## Command Reference

### Primary Evaluation Commands
*   **`eval`**: The core command for running evaluations. It supports extensive filtering, watch mode, and result persistence [src/commands/eval.ts:31-177]().
*   **`retry <evalId>`**: Retries failed or error-prone results from a previous evaluation [src/main.ts:111]().

For details, see [Eval Command](#4.2).

### Utility Commands
*   **`init`**: Scaffolds new projects with prompts and providers [src/commands/init.ts:16]().
*   **`view`**: Starts the local web server to visualize results [src/commands/view.ts:26]().
*   **`share`**: Generates a shareable URL for evaluation results [src/commands/share.ts:23]().
*   **`mcp`**: Starts a Model Context Protocol server to expose tools to AI agents [src/commands/mcp/index.ts:19]().
*   **`auth`**: Manages cloud authentication (login, logout, whoami) [src/commands/auth.ts:13]().
*   **`logs`**: View and list promptfoo log files [src/main.ts:108]().

For details, see [Utility Commands](#4.3).

---

## Environment and Logging

`promptfoo` uses a centralized environment variable management system. The `cliState` singleton maintains the current run's configuration, including paths to log files and the base path for relative file resolution [src/cliState.ts:10-44]().

Logging is handled by a Winston-based logger, supporting different log levels and file-based persistence for debugging [src/logger.ts:22-106](). The `initializeRunLogging()` function sets up the default logging configuration at the start of every execution [src/main.ts:56]().

For details, see [Environment and Logging](#4.4).

---

## Command Lifecycle Diagram

**Diagram: full command lifecycle from invocation to exit**

```mermaid
sequenceDiagram
    participant "shell" as "Shell"
    participant "main.ts:isMainModule" as "isMainModule()"
    participant "main.ts:main" as "main()"
    participant "main.ts:addCommonOptions" as "addCommonOptionsRecursively()"
    participant "program" as "Commander program"
    participant "command module" as "command handler"
    participant "mainUtils.ts:shutdownGracefully" as "shutdownGracefully()"

    "shell"->>"main.ts:isMainModule": "process.argv[1]"
    "main.ts:isMainModule"->>"main.ts:main": "isMain = true" → "await main()"
    "main.ts:main"->>"main.ts:main": "initializeRunLogging()"
    "main.ts:main"->>"main.ts:main": "checkForUpdates()"
    "main.ts:main"->>"main.ts:main": "runDbMigrations()"
    "main.ts:main"->>"main.ts:main": "loadDefaultConfig()"
    "main.ts:main"->>"program": "new Command('promptfoo')"
    "main.ts:main"->>"program": register commands
    "main.ts:main"->>"main.ts:addCommonOptions": "addCommonOptionsRecursively(program)"
    "main.ts:main"->>"program": "program.parseAsync(process.argv)"
    "program"->>"command module": command handler executes
    "program"->>"program": "postAction" hook: "printErrorInformation"
    "main.ts:main"->>"mainUtils.ts:shutdownGracefully": "finally" block
    "mainUtils.ts:shutdownGracefully"->>"mainUtils.ts:shutdownGracefully": "telemetry.shutdown()"
    "mainUtils.ts:shutdownGracefully"->>"mainUtils.ts:shutdownGracefully": "closeLogger()"
    "mainUtils.ts:shutdownGracefully"->>"shell": "process.exit(exitCode)"
```

Sources: [src/main.ts:53-176](), [src/mainUtils.ts:37-126]()

---

