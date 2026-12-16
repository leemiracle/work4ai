# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nvmrc](.nvmrc)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [package.json](package.json)
- [src/index.ts](src/index.ts)
- [src/subcommands/bootstrap.ts](src/subcommands/bootstrap.ts)
- [src/subcommands/version.ts](src/subcommands/version.ts)

</details>



The `lms` CLI is a command-line interface for LM Studio that provides programmatic access to model management, server control, runtime configuration, and artifact publishing. This tool acts as the bridge between terminal-based workflows and the LM Studio inference engine.

For detailed information about specific subsystems, see:
- Installation and bootstrapping: [Installation and Setup](#2)
- Command execution lifecycle: [CLI Architecture](#3)
- Model operations: [Model Management](#4)
- Server and runtime control: [Server and Runtime Management](#5)
- Artifact publishing: [Development and Publishing](#6)
- System monitoring: [Logging and Diagnostics](#7)

---

## Purpose and Scope

The `lms` CLI serves as the primary command-line interface to the LM Studio ecosystem. It enables users to:

- **Manage models**: Load, unload, list, and download language models and embedding models [src/index.ts:16-28]().
- **Control servers**: Start, stop, and configure the local HTTP API server [src/index.ts:26]().
- **Manage runtimes**: Install, select, and update inference engines (llama.cpp, MLX, etc.) [src/index.ts:25]().
- **Develop artifacts**: Create, publish, and clone plugins and virtual models [src/index.ts:11-24]().
- **Monitor systems**: Stream logs and check system status [src/index.ts:21-27]().

The CLI is distributed as an npm package (`@lmstudio/lms-cli`) [package.json:2]() and ships with LM Studio 0.2.22 and newer [README.md:17](). It communicates with the LM Studio backend through the `@lmstudio/sdk` package [package.json:32]().

**Sources:** [package.json:1-42](), [README.md:1-74](), [src/index.ts:1-30]()

---

## CLI Entry Point and Command Registration

### Entry Point Structure

The CLI entry point is located at [src/index.ts](), which initializes the command hierarchy using `Commander.js` [src/index.ts:1-6]() and registers all subcommands.

```mermaid
graph TB
    EntryPoint["index.ts<br/>CLI Entry Point"]
    Program["Commander.js program<br/>program object"]
    
    subgraph CommandGroups["Command Groups (addCommandsGroup)"]
        LocalModels["Local models group<br/>chat, get, load, unload, ls, ps, importCmd"]
        Serve["Serve group<br/>server, log"]
        RemoteInstances["Remote Instances group<br/>link"]
        Runtime["Runtime group<br/>runtime"]
        DevPublish["Develop & Publish group<br/>clone, push, dev, login, logout, whoami"]
    end
    
    subgraph HiddenCommands["Hidden Commands (program.addCommand)"]
        Create["create command"]
        Bootstrap["bootstrap command"]
        Daemon["daemon command"]
        Flags["flags command"]
        Status["status command"]
    end
    
    subgraph HelpSystem["Help Configuration (createHelpConfiguration)"]
        RootHelp["rootHelpConfig<br/>HELP_MESSAGE_MAX_WIDTH=90"]
        SubHelp["subcommandHelpConfig"]
        Formatter["formatCommandTerm()<br/>commandColorByPath Map"]
    end
    
    EntryPoint --> Program
    Program --> CommandGroups
    Program --> HiddenCommands
    Program --> HelpSystem
    
    LocalModels -.-> EntryPoint
    Serve -.-> EntryPoint
    Runtime -.-> EntryPoint
    DevPublish -.-> EntryPoint
```

**Diagram: CLI Entry Point and Command Registration System**

The entry point follows this initialization sequence:

1. Parse command-line arguments from `process.argv` [src/index.ts:33-48]().
2. Initialize the `Commander.js` `program` object [src/index.ts:156-157]().
3. Register command groups with color coding using `addCommandsGroup` [src/index.ts:168-172]().
4. Apply help configuration recursively via `applyHelpConfigurationRecursively` [src/index.ts:144-154]().
5. Execute the matched command.

Commands are organized into visible groups (displayed in help) and hidden commands (accessible but not shown in primary help output) [src/index.ts:174-178]().

**Sources:** [src/index.ts:1-180](), [src/subcommands/version.ts:39-50]()

---

## Command Categories

The CLI organizes commands into functional categories to improve discoverability in the terminal.

| Category | Purpose | Commands | Color Hex |
|----------|---------|----------|-----------|
| Local models | Model lifecycle operations | `chat`, `get`, `load`, `unload`, `ls`, `ps`, `import` | #22D3EE |
| Serve | Server and logging operations | `server`, `log` | #34D399 |
| Remote Instances | LM Link configuration | `link` | #818CF8 |
| Runtime | Inference engine management | `runtime` | #C084FC |
| Develop & Publish | Artifact development workflow | `clone`, `push`, `dev`, `login`, `logout`, `whoami` | #F9A8D4 |
| Hidden | Utility and internal commands | `create`, `bootstrap`, `daemon`, `flags`, `status`, `version` | (none) |

**Sources:** [src/index.ts:168-178]()

---

## Core Infrastructure Components

### Infrastructure Layer Architecture

```mermaid
graph TB
    subgraph CommandLayer["Command Action Handlers"]
        LoadAction["load.ts action()"]
        ServerAction["server.ts action()"]
        PushAction["push.ts action()"]
    end
    
    subgraph SDKLayer["@lmstudio/sdk"]
        LMStudioClient["LMStudioClient class"]
    end
    
    subgraph Backend["LM Studio Backend"]
        WebSocketServer["WebSocket Server"]
        ModelRegistry["Model Registry"]
    end
    
    LoadAction --> LMStudioClient
    ServerAction --> LMStudioClient
    PushAction --> LMStudioClient
    
    LMStudioClient --> WebSocketServer
    WebSocketServer --> ModelRegistry
```

**Diagram: Core Infrastructure and Service Dependencies**

The CLI utilizes the `@lmstudio/sdk` to interact with the LM Studio backend. This handles local connection discovery or remote connection identifiers. Commands also use `chalk` for terminal styling [package.json:33]() and `columnify` for tabular data display [package.json:34]().

**Sources:** [package.json:23-42](), [src/index.ts:1-30]()

---

## Command Execution Flow

The following diagram illustrates how a command is executed from invocation to completion:

```mermaid
sequenceDiagram
    participant Shell
    participant index_ts as "index.ts<br/>Entry Point"
    participant Commander as "Commander.js<br/>program.parseAsync()"
    participant Action as "Command Action"
    participant SDK as "@lmstudio/sdk"
    participant Backend as "LM Studio Backend"
    
    Shell->>index_ts: Execute dist/index.js with args
    index_ts->>index_ts: Register commands<br/>addCommandsGroup()
    index_ts->>index_ts: Apply help config
    
    index_ts->>Commander: program.parseAsync()
    Commander->>Action: Execute action()
    
    Action->>SDK: Request Operation
    SDK->>Backend: WebSocket message
    Backend-->>SDK: Response
    SDK-->>Action: Result
    
    Action->>Shell: Display result & exit
    
    alt Error Handling
        Action->>Action: Catch UserInputError
        Action->>Shell: Clean message (no stack trace)
    end
```

**Diagram: Command Execution Lifecycle**

The execution flow follows these phases:
1. **Initialization**: Parse arguments and register command groups [src/index.ts:168-172]().
2. **Command Matching**: `Commander.js` identifies the command.
3. **Action Execution**: The command's action handler runs.
4. **API Interaction**: SDK methods communicate with the backend.
5. **Error Handling**: `UserInputError` [src/index.ts:31]() is used for invalid user input to suppress stack traces in the terminal.

**Sources:** [src/index.ts:144-200](), [src/types/UserInputError.ts]()

---

## Package Structure and Dependencies

The CLI is packaged as `@lmstudio/lms-cli` with the following key characteristics:

| Property | Value |
|----------|-------|
| Package Name | `@lmstudio/lms-cli` |
| Entry Point | `dist/index.js` |
| Module Type | ESM (`"type": "module"`) |
| Node Version | `^25.5.0` |
| Distribution | Ships with LM Studio 0.2.22+ |

### Key Dependencies
- **@lmstudio/sdk**: Primary interface for LM Studio operations [package.json:32]().
- **@commander-js/extra-typings**: Command-line argument parsing with TypeScript support [package.json:24]().
- **ink / react**: Terminal UI components for complex interactive commands like `chat` [package.json:37-38]().
- **@inquirer/prompts**: Interactive CLI prompts for user selection [package.json:25]().

**Sources:** [package.json:1-42](), [.nvmrc:1]()

---

## Model State Transitions

The CLI manages models through distinct states visible via different commands:

```mermaid
stateDiagram-v2
    [*] --> Disk: lms get
    Disk --> Memory: lms load
    Memory --> Disk: lms unload
    Disk --> [*]: (Deletion)
    
    Disk: Local Storage<br/>(lms ls)
    Memory: Loaded Instance<br/>(lms ps)
```

**Diagram: Model Lifecycle State Machine**

Models progress through these states via CLI commands:
- **Disk**: Models downloaded and stored locally. Viewable via `lms ls` [src/index.ts:19]().
- **Memory**: Models loaded into the inference engine. Viewable via `lms ps` [src/index.ts:19]().
- **Loading**: Models moved from disk to memory via `lms load` [src/index.ts:20]().
- **Unloading**: Models removed from memory via `lms unload` [src/index.ts:28]().

**Sources:** [README.md:38-45](), [src/index.ts:19-28]()

---

## Bootstrap and Installation

The CLI provides a `bootstrap` command for system PATH configuration, typically invoked via `npx lmstudio install-cli` [README.md:19]().

| Command | Purpose | Platform Behavior |
|---------|---------|-------------------|
| `lms bootstrap` | Add CLI to PATH | Uses `installCli` from `@lmstudio/lms-lmstudio` [src/subcommands/bootstrap.ts:11]() |
| `lms bootstrap -y` | Skip confirmation | Non-interactive installation (default on Linux) [src/subcommands/bootstrap.ts:11]() |

**Sources:** [src/subcommands/bootstrap.ts:1-13](), [README.md:15-25]()

---

## Version Information

The CLI provides multiple ways to check its version and build metadata:
- `lms version`: Prints a stylized ASCII logo and detailed version info [src/subcommands/version.ts:8-29]().
- `lms version --json`: Returns the commit hash in JSON format for scripts [src/subcommands/version.ts:46]().
- `lms -v / --version`: A hidden option for quick version checks that doesn't clutter help output [src/index.ts:160]().

**Sources:** [src/subcommands/version.ts:1-51](), [src/index.ts:156-160]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.nvmrc](.nvmrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [package.json](package.json)
- [src/openUrl.ts](src/openUrl.ts)
- [src/subcommands/bootstrap.ts](src/subcommands/bootstrap.ts)

</details>



This page explains how to install the `lms` CLI tool, bootstrap it into the system PATH, and covers Node.js version requirements and the build process for development.

## Installation Methods

### Bundled with LM Studio

The `lms` CLI is distributed as part of LM Studio version 0.2.22 and newer. The package is published as `@lmstudio/lms-cli` [package.json:2-3](). The binary entry point is defined in the `bin` field as `dist/index.js` [package.json:7-7]().

Sources: [README.md:15-17](), [package.json:1-8]()

### Manual PATH Installation

If the CLI is not accessible in your PATH after installing LM Studio, run:

```bash
npx lmstudio install-cli
```

This invokes the installation logic to add the CLI to your system PATH [README.md:19-19](). After running this command, open a new terminal window for the PATH changes to take effect [README.md:21-21]().

Sources: [README.md:19-21]()

## Node.js Version Requirements

The CLI has specific Node.js version requirements defined in `package.json` and `.nvmrc`. The project targets Node.js 25.

| Requirement | Version |
|-------------|---------|
| Node.js | `^25.5.0` |
| npm | `>=8` |

The version `v25.5.0` is specified in the `.nvmrc` file for environment managers and enforced via the `engines` field in the package manifest.

Sources: [package.json:17-20](), [.nvmrc:1]()

## Bootstrap Process

The bootstrap mechanism adds the CLI to the system PATH. This is implemented in the `bootstrap` subcommand which utilizes the `installCli` function from the `@lmstudio/lms-lmstudio` internal package [src/subcommands/bootstrap.ts:2-2]().

### Bootstrap Command Flow

```mermaid
flowchart TD
    User["User runs: lms bootstrap"] --> Command["bootstrap Command<br/>(src/subcommands/bootstrap.ts)"]
    Command --> ParseOptions["Parse --yes option"]
    ParseOptions --> PlatformCheck{"platform() check<br/>(from os module)"}
    PlatformCheck -->|"platform() !== 'linux'"| SkipConfirm["skipConfirmation = true"]
    PlatformCheck -->|"platform() === 'linux'"| UseOption["Use --yes flag value"]
    SkipConfirm --> InstallCli["installCli({skipConfirmation})<br/>(@lmstudio/lms-lmstudio/install-cli)"]
    UseOption --> InstallCli
    InstallCli --> PathUpdate["Update system PATH"]
    PathUpdate --> Complete["Bootstrap complete"]
```

The `bootstrap` command [src/subcommands/bootstrap.ts:5-12]() accepts a `-y, --yes` flag to skip confirmation prompts. On Windows (`win32`) and macOS (`darwin`), confirmation is automatically skipped by default within the action handler via the logic `skipConfirmation: skipConfirmation || platform() !== "linux"` [src/subcommands/bootstrap.ts:11-11](). On Linux, the user must explicitly provide `-y` or respond to the interactive prompt.

### Usage

```bash
# Interactive bootstrap (Linux prompts for confirmation)
lms bootstrap

# Skip confirmation
lms bootstrap -y
```

Sources: [src/subcommands/bootstrap.ts:5-12]()

## Build Process

The CLI is built using TypeScript (`tsc`) [package.json:10-10](). The build pipeline produces a hybrid output in the `dist/` directory.

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `tsc` | Compile TypeScript to JavaScript in `dist/` |
| `watch` | `tsc -w` | Compile in watch mode for development |
| `clean` | `shx rm -rf ./dist ./tsconfig.tsbuildinfo` | Remove build artifacts |
| `postinstall` | `patch-package` | Apply patches to dependencies |

### Build Output Structure

```mermaid
flowchart LR
    Source["src/<br/>TypeScript source"] --> TSC["tsc compiler"]
    TSC --> DistJS["dist/index.js<br/>(main entry)"]
    TSC --> DistTypes["dist/index.d.ts<br/>(type definitions)"]
    DistJS --> Binary["bin: dist/index.js<br/>(executable)"]
```

The `dist/index.js` file serves as both the package main entry point and the executable binary [package.json:5-7](). The `postinstall` script ensures that any local fixes to node_modules are applied via `patch-package` [package.json:15-15]().

Sources: [package.json:5-15]()

### Development Build

The CLI is part of the `lmstudio.js` monorepo and cannot be built standalone [README.md:51-51](). It relies on internal workspace dependencies like `@lmstudio/lms-common` [package.json:27-27]() and `@lmstudio/lms-isomorphic` [package.json:30-30]().

```bash
# Clone and build the entire monorepo
git clone https://github.com/lmstudio-ai/lmstudio-js.git --recursive
cd lmstudio-js
npm install
npm run build

# Test your CLI changes using the compiled entry point
node publish/cli/dist/index.js status
```

Sources: [README.md:51-64]()

## Verifying Installation

After installation or bootstrap, verify the CLI is accessible:

1. Open a **new terminal window**.
2. Run: `lms`

This should display the help text. If it fails, check if the bootstrapping successfully modified your shell profile (e.g., `.zshrc`, `.bashrc`, or Windows Environment Variables).

Sources: [README.md:21-25]()

## Package Dependencies

The CLI utilizes several specialized libraries for its operation:

| Category | Package | Purpose |
|----------|---------|---------|
| **Core Logic** | `@lmstudio/sdk` | Primary interface for LM Studio communication [package.json:32-32]() |
| **CLI Framework** | `@commander-js/extra-typings` | Type-safe command and argument parsing [package.json:24-24]() |
| **UI/TUI** | `ink` & `react` | Terminal UI rendering for commands like `lms chat` [package.json:37-38]() |
| **Interactivity** | `@inquirer/prompts` | Interactive terminal prompts and selections [package.json:25-25]() |
| **Data Handling** | `zod` | Runtime schema validation [package.json:41-41]() |
| **Formatting** | `chalk` & `columnify` | Terminal text styling and table layout [package.json:33-34]() |

Sources: [package.json:23-41]()

## Troubleshooting and Utilities

### URL Handling
The CLI includes a utility `openUrl` [src/openUrl.ts:16-41]() for opening URLs across different platforms. This is used for documentation links or authentication flows. It maps platforms to their respective openers:
- **Darwin (macOS)**: `open` [src/openUrl.ts:6-6]()
- **Win32 (Windows)**: `explorer.exe` [src/openUrl.ts:8-8]()
- **Linux**: `xdg-open` [src/openUrl.ts:10-10]()

Sources: [src/openUrl.ts:3-14]()

### Communication Channels
While most commands use the `lmstudio.js` SDK over RPC, certain lifecycle commands (like `lms server start`) use a file-system-based communication scheme to interact with the LM Studio application state directly [CONTRIBUTING.md:59-61]().

Sources: [CONTRIBUTING.md:57-61]()

---

# Page: CLI Architecture

# CLI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/createClient.ts](src/createClient.ts)
- [src/index.ts](src/index.ts)
- [src/logLevel.ts](src/logLevel.ts)
- [src/subcommands/log.ts](src/subcommands/log.ts)
- [src/subcommands/version.ts](src/subcommands/version.ts)

</details>



## Purpose and Scope

This document describes the internal architecture of the `lms` CLI, focusing on how the application is structured at the code level. It covers the entry point initialization, command registration patterns, help system configuration, and the core infrastructure components that all commands share. For details about specific command implementations, see their respective sections: [Model Management](#4), [Server and Runtime Management](#5), [Development and Publishing](#6), and [Logging and Diagnostics](#7).

## Entry Point and Initialization

The CLI's entry point is located in `src/index.ts` [src/index.ts:1-201](). When executed, the application performs the following initialization sequence:

1.  **Argument Processing** [src/index.ts:33-48]() - Processes `process.argv` to extract command arguments, with special handling for the Bun runtime's `execPath` edge cases.
2.  **Version Display** [src/index.ts:50-53]() - If no arguments are provided, displays a compact version message via `printVersionCompact()` [src/subcommands/version.ts:31-37]().
3.  **Program Setup** [src/index.ts:156-166]() - Initializes the Commander.js `program` object with the name "lms", enables the help command, and adds a hidden global version option.
4.  **Command Registration** [src/index.ts:168-175]() - Registers all subcommands organized into logical groups (e.g., "Local models", "Serve").
5.  **Help Configuration** [src/index.ts:176]() - Applies a custom, recursive help formatting configuration to all commands.
6.  **Argument Parsing** [src/index.ts:190-201]() - Parses command arguments and executes the matched command within a `try/catch` block for unified error handling.

### Entry Point Flow

```mermaid
flowchart TD
    Start["process.argv"] --> ArgProc["Argument Processing<br/>(index.ts:33-48)"]
    ArgProc --> NoArgs{No arguments?}
    NoArgs -->|Yes| Version["printVersionCompact()<br/>(index.ts:51)"]
    NoArgs -->|No| ProgramInit["Program Initialization<br/>(index.ts:156-157)"]
    
    ProgramInit --> GlobalOpts["Add Global Options<br/>(index.ts:160)"]
    GlobalOpts --> HelpText["Add Help Text<br/>(index.ts:161-166)"]
    HelpText --> GroupReg["Register Command Groups<br/>addCommandsGroup()<br/>(index.ts:168-172)"]
    
    GroupReg --> HiddenCmds["Register Hidden Commands<br/>(index.ts:174-175)"]
    HiddenCmds --> HelpConfig["Apply Help Configuration<br/>applyHelpConfigurationRecursively()<br/>(index.ts:176)"]
    
    HelpConfig --> VersionCheck{"-v or --version?"}
    VersionCheck -->|Yes| PrintHash["Print Commit Hash<br/>(index.ts:180)"]
    VersionCheck -->|No| Parse["program.parseAsync()<br/>(index.ts:190)"]
    
    Parse --> Match{Command matched?}
    Match -->|Yes| Execute["Execute Command Action"]
    Match -->|No| ErrorHelp["Display Error & Help"]
    
    Execute --> ErrorOccurred{Error?}
    ErrorOccurred -->|UserInputError| CleanError["Display message only<br/>(index.ts:191-193)"]
    ErrorOccurred -->|Other Error| StackTrace["Display stack trace<br/>(index.ts:194-196)"]
    ErrorOccurred -->|No| Exit0["process.exit(0)"]
    
    CleanError --> Exit1["process.exit(1)<br/>(index.ts:199)"]
    StackTrace --> Exit1
    ErrorHelp --> Exit1
    PrintHash --> Exit0
    Version --> EndNoExit["Continue"]
```

**Sources:** [src/index.ts:1-201](), [src/subcommands/version.ts:31-37]()

## Command Registration and Organization

Commands are organized into functional groups using the `addCommandsGroup` function [src/index.ts:70-84](). Each group has a title and an optional color hex code for terminal display.

### Command Groups

| Group Title | Commands | Color | Purpose |
|------------|----------|-------|---------|
| **Local models** | `chat`, `get`, `load`, `unload`, `ls`, `ps`, `importCmd` | `#22D3EE` | Model management operations |
| **Serve** | `server`, `log` | `#34D399` | Server lifecycle and logging |
| **Remote Instances** | `link` | `#818CF8` | Remote connection management |
| **Runtime** | `runtime` | `#C084FC` | Runtime engine management |
| **Develop & Publish (Beta)** | `clone`, `push`, `dev`, `login`, `logout`, `whoami` | `#F9A8D4` | Development workflow |
| **Hidden** | `create`, `bootstrap`, `daemon`, `flags`, `status`, `version` | None | Internal/utility commands |

For more information on the organization of these commands, see [Command Structure](#3.1).

**Sources:** [src/index.ts:168-175]()

## Help System Configuration

The help system is configured through the `HelpConfiguration` interface from Commander.js, which customizes the formatting of all help output.

### Help Configuration Parameters

The system defines constants for help formatting [src/index.ts:55-57]():
- `HELP_MESSAGE_PADDING_LEFT`: 1
- `HELP_MESSAGE_MAX_WIDTH`: 90
- `HELP_MESSAGE_GAP`: 10

The `createHelpConfiguration` function [src/index.ts:110-134]() returns a configuration object with custom formatters for command usage, subcommand terms (applying colors from `commandColorByPath`), and argument descriptions. The recursive application `applyHelpConfigurationRecursively` [src/index.ts:144-154]() ensures that all nested commands receive consistent formatting.

For details on how the help system and command hierarchy works, see [Command Structure](#3.1).

**Sources:** [src/index.ts:55-154]()

## Client Connection System

The `createClient` function [src/createClient.ts:92-193]() is the central factory for establishing connections to the LM Studio backend. It manages the lifecycle of the `LMStudioClient` from the SDK.

### Connection and Authentication

The system handles both local and remote connections:
- **Local Connections**: Attempts to find or start the `llmster` daemon [src/createClient.ts:148]() using the `findOrStartLlmster` utility from `@lmstudio/lms-common-server`. It uses a `clientPasskey` composed of a built-in `lmsKey` and a local `lms-key-2` file [src/createClient.ts:130-135]() for privileged access.
- **Remote Connections**: Triggered when a `--host` is specified [src/createClient.ts:110-114](). It uses a random `clientIdentifier` and operates in an unprivileged mode, restricting certain functionalities like `lms push`.

For details on the daemon and authentication, see [Client Connection System](#3.2).

**Sources:** [src/createClient.ts:92-193]()

## Configuration and Logging

The CLI manages configuration through command-line options and shared patterns.

### Shared Option Patterns
- **Connection Options**: Added via `addCreateClientOptions` [src/createClient.ts:53-81](), providing `--host` and `--port`.
- **Logging Options**: Added via `addLogLevelOptions` [src/logLevel.ts:17-32](), providing `--log-level`, `--verbose`, and `--quiet`.

### Logging Infrastructure
The `createLogger` function [src/logLevel.ts:85-105]() initializes a `SimpleLogger` that redirects output to `process.stderr` [src/logLevel.ts:87-88]() to avoid polluting `stdout` (which is often used for command results or JSON output). It maps user flags to specific log levels via `getLogLevelMap` [src/logLevel.ts:47-83]().

For more information on configuration options and logging, see [Configuration System](#3.3).

**Sources:** [src/createClient.ts:53-81](), [src/logLevel.ts:17-105]()

## Command Execution Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Entry Point (index.ts)"
    participant Action as "Command Action Handler (e.g., log.ts)"
    participant Client as "createClient (createClient.ts)"
    participant SDK as "LMStudioClient (@lmstudio/sdk)"
    
    User->>CLI: lms <command> [options]
    CLI->>Action: action(options)
    Action->>Client: createClient(logger, options)
    Client->>Client: findOrStartLlmster()
    Client-->>Action: LMStudioClient instance
    Action->>SDK: diagnostics.unstable_streamLogs()
    SDK-->>Action: Log Events
    Action->>User: printFormattedLog()
```

**Sources:** [src/index.ts:190-201](), [src/subcommands/log.ts:36-105](), [src/createClient.ts:92-193]()

---

# Page: Command Structure

# Command Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/index.ts](src/index.ts)
- [src/subcommands/flags.ts](src/subcommands/flags.ts)
- [src/subcommands/version.ts](src/subcommands/version.ts)
- [src/types/UserInputError.ts](src/types/UserInputError.ts)

</details>



This document details how commands are organized, registered, and presented within the `lms` CLI. The CLI is built on [Commander.js](https://github.com/tj/commander.js) (specifically the `@commander-js/extra-typings` variant) to provide a type-safe, hierarchical command-line interface.

## Command Hierarchy and Registration

The `lms` CLI organizes commands into logical groups. Unlike a flat structure, it uses a parent-child hierarchy where `lms` is the root `program` [src/index.ts:156](). Subcommands are registered using `program.addCommand` or grouped via the `addCommandsGroup` helper function [src/index.ts:70-84]().

### Visualizing the Command Space

The following diagram maps the CLI's logical command groups to their corresponding code entities and entry points.

```mermaid
graph TD
    subgraph "Natural Language Space (User Interface)"
        LMS["lms (Root)"]
        GRP1["Local models"]
        GRP2["Serve"]
        GRP3["Remote Instances"]
        GRP4["Runtime"]
        GRP5["Develop & Publish"]
    end

    subgraph "Code Entity Space (src/index.ts)"
        ROOT["program: Command"]
        ADD_GRP["addCommandsGroup()"]
        
        subgraph "Subcommand Modules"
            CHAT["chat: Command (subcommands/chat/index.ts)"]
            GET["get: Command (subcommands/get.ts)"]
            LOAD["load: Command (subcommands/load.ts)"]
            LS["ls: Command (subcommands/list.ts)"]
            SERVER["server: Command (subcommands/server.ts)"]
            LINK["link: Command (subcommands/link/index.ts)"]
            RUNTIME["runtime: Command (subcommands/runtime/index.ts)"]
            DEV["dev: Command (subcommands/dev/index.ts)"]
        end
    end

    LMS --> ROOT
    GRP1 --- ADD_GRP
    GRP2 --- ADD_GRP
    GRP3 --- ADD_GRP
    GRP4 --- ADD_GRP
    GRP5 --- ADD_GRP

    ADD_GRP --> CHAT
    ADD_GRP --> GET
    ADD_GRP --> LOAD
    ADD_GRP --> LS
    ADD_GRP --> SERVER
    ADD_GRP --> LINK
    ADD_GRP --> RUNTIME
    ADD_GRP --> DEV

    style ROOT stroke-dasharray: 5 5
```

**Sources:** [src/index.ts:1-30](), [src/index.ts:168-172]()

## Command Grouping and Help System

The CLI uses a custom help configuration to provide a clean, color-coded terminal experience. Commands are categorized into specific groups which are then rendered with distinct headers in the help output [src/index.ts:77-79]().

### Help Formatting Logic
The help system is customized via `createHelpConfiguration` [src/index.ts:110-134](). Key features include:
*   **Command Paths**: Uses `getCommandPath` to recursively determine the full command string (e.g., `lms server start`) for usage displays [src/index.ts:88-101]().
*   **Color Themes**: Commands are assigned hex colors based on their group (e.g., `#22D3EE` for Local models) [src/index.ts:168]().
*   **Dimmed Parameters**: Optional and required arguments in help text are dimmed using `dimOptionParameters` [src/index.ts:103-108]().

### Command Registration Table

| Group Name | Commands | Color | Source |
| :--- | :--- | :--- | :--- |
| **Local models** | `chat`, `get`, `load`, `unload`, `ls`, `ps`, `import` | `#22D3EE` | [src/index.ts:168]() |
| **Serve** | `server`, `log` | `#34D399` | [src/index.ts:169]() |
| **Remote Instances** | `link` | `#818CF8` | [src/index.ts:170]() |
| **Runtime** | `runtime` | `#C084FC` | [src/index.ts:171]() |
| **Develop & Publish** | `clone`, `push`, `dev`, `login`, `logout`, `whoami` | `#F9A8D4` | [src/index.ts:172]() |

## Implementation Detail: Command Registration

Commands are defined in separate files and imported into the main entry point. Each command is an instance of `Command` from Commander.js.

```mermaid
graph TD
    START["process.argv"] --> RESOLVE["Path Resolution & Cleaning"]
    RESOLVE --> PROGRAM["program.name('lms')"]
    
    subgraph "Registration Phase"
        PROGRAM --> GRP_REG["addCommandsGroup()"]
        GRP_REG --> COLOR_MAP["commandColorByPath.set()"]
        GRP_REG --> ADD_CMD["program.addCommand()"]
    end
    
    subgraph "Help Configuration"
        ADD_CMD --> RECURSE["applyHelpConfigurationRecursively()"]
        RECURSE --> CONF["command.configureHelp()"]
    end
    
    CONF --> PARSE["program.parseAsync()"]
```

**Sources:** [src/index.ts:33-48](), [src/index.ts:70-84](), [src/index.ts:144-154]()

### Special Command: Versioning
The CLI includes a dedicated `version` command and a global `-v/--version` flag. 
*   The `version` command [src/subcommands/version.ts:39-50]() can output raw JSON via `--json` or a styled ASCII logo via `printVersionWithLogo()` [src/subcommands/version.ts:8-29]().
*   The global `-v` flag is hidden from help text to avoid clutter [src/index.ts:160]().
*   The `getCommitHash` function returns a placeholder string `<LMS-CLI-COMMIT-HASH>` which is typically replaced during the build process [src/subcommands/version.ts:4-6]().

## Argument and Option Parsing

Individual commands define their own arguments and options using Commander's fluent API.

### Example: Flags Command
The `flags` command demonstrates argument parsing with custom logic:
1.  **Arguments**: It accepts an optional `[flag]` and an optional `[value]` [src/subcommands/flags.ts:36-37]().
2.  **Custom Parsers**: The `value` argument uses `trueFalseParser` to convert strings like "true" or "false" into booleans, throwing `InvalidArgumentError` otherwise [src/subcommands/flags.ts:11-19]().
3.  **Shared Options**: It incorporates shared client connection and logging options via `addCreateClientOptions` and `addLogLevelOptions` [src/subcommands/flags.ts:39-40]().
4.  **Action Logic**: The `flagsCommand.action` handles three states: listing all flags (no args), checking a specific flag (one arg), or setting a flag (two args) [src/subcommands/flags.ts:42-83]().

### Error Handling
The CLI uses a custom `UserInputError` class for errors that should be reported back to the user without a full stack trace [src/types/UserInputError.ts:1-7](). General execution errors are caught at the root level during `program.parseAsync()` and printed to the console.

**Sources:** [src/subcommands/flags.ts:27-41](), [src/types/UserInputError.ts:1-7]()

---

# Page: Client Connection System

# Client Connection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/architectureStylizations.ts](src/architectureStylizations.ts)
- [src/createClient.ts](src/createClient.ts)
- [src/ensureAuthenticated.ts](src/ensureAuthenticated.ts)

</details>



This page documents how the CLI establishes and manages connections to the LM Studio backend. The client connection system is a core infrastructure component that handles connection establishment, authentication, and communication channel setup for all CLI commands.

## Overview

The client connection system is implemented primarily in `src/createClient.ts` and provides the `createClient()` function that all CLI commands use to obtain an `LMStudioClient` instance. This system handles connection mode detection, daemon management via shared helpers, and authentication configuration based on the environment.

```mermaid
graph TB
    subgraph "CLI Command Layer"
        [lms_load] --> [createClient_fn]
        [lms_ls_ps] --> [createClient_fn]
        [lms_server] --> [createClient_fn]
    end
    
    subgraph "Client Connection System [src/createClient.ts]"
        [createClient_fn] -- "Uses" --> [addCreateClientOptions_fn]
        [createClient_fn] -- "Checks" --> [checkHttpServer_fn]
        [createClient_fn] -- "Calls" --> [findOrStartLlmster_common]
    end
    
    subgraph "LM Studio SDK [@lmstudio/sdk]"
        [LMStudioClient_Class] -- "WS Connection" --> [Backend_API]
    end
    
    subgraph "Backend Services"
        [findOrStartLlmster_common] -- "Spawns/Connects" --> [llmster_daemon]
        [llmster_daemon] -- "Hosts" --> [Backend_API]
    end

    [createClient_fn] -- "Instantiates" --> [LMStudioClient_Class]
```

**Diagram: Client Connection System Architecture**

Sources: [src/createClient.ts:1-193](), [src/subcommands/daemon/status.ts:30-31]()

## Connection Options

The `addCreateClientOptions()` function adds connection-related options to CLI commands. These options control how the client connects to the LM Studio backend:

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--host` | string | undefined (local) | Remote LM Studio host address. Triggers remote connection mode. |
| `--port` | number (0-65535) | Auto-detected (local) or 1234 (remote) | Port where LM Studio API server is accessible. |

**Remote Connection Behavior:**
When `--host` is specified, the client:
*   Connects as an unprivileged remote client with identifier `lms-cli-remote-<random chars>` [src/createClient.ts:111-114]().
*   Restricts access to privileged operations like `lms push` [src/createClient.ts:63-66]().
*   Does not attempt to start or manage the llmster daemon [src/createClient.ts:170-192]().
*   Uses the specified port or defaults to `DEFAULT_SERVER_PORT` (1234) [src/createClient.ts:171-172]().

**Local Connection Behavior:**
When `--host` is not specified, the client:
*   Connects to `127.0.0.1` (localhost) [src/createClient.ts:101]().
*   Uses privileged client identifier `lms-cli` with authentication keys [src/createClient.ts:133-135]().
*   Automatically finds or starts the llmster daemon via `findOrStartLlmster` [src/createClient.ts:148]().
*   Uses the port discovered from the daemon [src/createClient.ts:151]().

Sources: [src/createClient.ts:13](), [src/createClient.ts:53-81](), [src/createClient.ts:97-114](), [src/createClient.ts:146-168]()

## Connection Establishment Process

The `createClient()` function is the central entry point for all CLI commands to obtain an `LMStudioClient` instance. It orchestrates connection mode detection, authentication, daemon management, and client instantiation.

### Connection Flow

```mermaid
flowchart TD
    [Start] --> [Validate_Host_Format]
    [Validate_Host_Format] --> [Determine_Mode]
    
    [Determine_Mode] -- "host == undefined" --> [Local_Mode]
    [Determine_Mode] -- "host specified" --> [Remote_Mode]
    
    [Local_Mode] --> [Check_Dev_Build]
    [Check_Dev_Build] -- "No lmsKey" --> [Dev_Auth_Config]
    [Check_Dev_Build] -- "lmsKey exists" --> [Prod_Auth_Config]
    
    [Dev_Auth_Config] --> [Find_Start_Daemon]
    [Prod_Auth_Config] --> [Find_Start_Daemon]
    
    [Find_Start_Daemon] -- "findOrStartLlmster" --> [Daemon_Status]
    [Daemon_Status] -- "Success" --> [Refetch_lmsKey2]
    [Refetch_lmsKey2] --> [Create_Local_Client]
    
    [Remote_Mode] --> [Verify_Remote_Server]
    [Verify_Remote_Server] -- "checkHttpServer" --> [Create_Remote_Client]
    
    [Create_Local_Client] --> [Return_Client]
    [Create_Remote_Client] --> [Return_Client]
```

**Diagram: Client Creation and Connection Flow**

Sources: [src/createClient.ts:92-193]()

## Authentication Mechanisms

The client connection system implements different authentication strategies based on connection mode and build type:

### Authentication Types

| Connection Mode | Build Type | Client Identifier | Client Passkey | Privilege Level |
| :--- | :--- | :--- | :--- | :--- |
| Local | Production | `lms-cli` | `lmsKey + lmsKey2` | **Privileged** - Full access including `push` [src/createClient.ts:131-135](). |
| Local | Development | `lms-cli-dev` | None | **Unprivileged** - Limited access [src/createClient.ts:122-128](). |
| Remote | Any | `lms-cli-remote-<random>` | None | **Unprivileged** - Restricted remote access [src/createClient.ts:111-114](). |

### Authentication Key System

The production CLI uses a two-part authentication key system for privileged local access:

1.  **lmsKey (Part 1)**: Embedded in the CLI binary at build time using placeholder replacement.
    *   Placeholder: `<LMS-CLI-LMS-KEY>` in source code [src/createClient.ts:90]().
    *   Checked at runtime: if placeholder remains and `LMS_FORCE_PROD` is not set, it treats the binary as a development build [src/createClient.ts:117-121]().

2.  **lmsKey2 (Part 2)**: Read from the local file system at runtime.
    *   Path: Retrieved via `lmsKey2Path` [src/createClient.ts:9]().
    *   Refetched after daemon startup to ensure the latest key is used in case a new one was generated [src/createClient.ts:155-161]().

**Combined Authentication:**
The full `clientPasskey` is constructed as: `lmsKey + lmsKey2` [src/createClient.ts:134]().

### Hub Authentication
For repository operations, the CLI uses `ensureAuthenticated()` to check the user's login status. It interacts with `client.repository.getAuthenticationStatus()` and `client.repository.ensureAuthenticated()` to handle the OAuth-like flow where a code is presented to the user [src/ensureAuthenticated.ts:14-54]().

Sources: [src/createClient.ts:90](), [src/createClient.ts:117-144](), [src/createClient.ts:154-161](), [src/ensureAuthenticated.ts:9-57]()

## The llmster Daemon

The `llmster` daemon is the background service process that hosts the LM Studio API server. The CLI provides lifecycle management via the `lms daemon` command group and automatic startup via `findOrStartLlmster`.

### Daemon Lifecycle Commands

| Command | Function | Source |
| :--- | :--- | :--- |
| `lms daemon up` | Starts the daemon if not running | `src/subcommands/daemon/up.ts` |
| `lms daemon down` | Shuts down the daemon via SDK | `src/subcommands/daemon/down.ts` |
| `lms daemon status` | Checks PID and version | `src/subcommands/daemon/status.ts` |
| `lms daemon update` | Triggers self-upgrade | `src/subcommands/daemon/update.ts` |

### Daemon Discovery and Startup

When connecting locally without a specified port, the client uses `findOrStartLlmster()` from `@lmstudio/lms-common-server` [src/createClient.ts:3](). This function handles searching for an existing process or launching a new one if necessary [src/createClient.ts:148-150]().

```mermaid
sequenceDiagram
    participant CLI as "lms CLI"
    participant CC as "createClient()"
    participant CS as "@lmstudio/lms-common-server"
    participant D as "llmster daemon"
    
    CLI->>CC: Call createClient()
    CC->>CS: findOrStartLlmster()
    alt "Daemon not running"
        CS->>D: Spawn process
        D-->>CS: Server up on port X
    else "Daemon running"
        CS-->>CC: Return existing port X
    end
    CC->>D: Establish WebSocket (ws://127.0.0.1:X)
    CC-->>CLI: Return LMStudioClient
```

**Diagram: Daemon Discovery and SDK Connection**

Sources: [src/createClient.ts:146-168](), [src/subcommands/daemon/status.ts:11-41]()

## Server Health Verification

For remote connections and explicit port specifications, the client verifies server availability using the `checkHttpServer()` function:

**Health Check Process:**
1.  Constructs health check URL: `http://{host}:{port}/lmstudio-greeting` [src/createClient.ts:20]().
2.  Sends HTTP GET request with 500ms timeout using `fetch` [src/createClient.ts:23-30]().
3.  Validates response status is 200 [src/createClient.ts:34]().
4.  Verifies response JSON contains `{lmstudio: true}` [src/createClient.ts:39]().

Sources: [src/createClient.ts:18-48](), [src/createClient.ts:175-183]()

## Error Handling

The client connection system implements several error checks to provide clear feedback:

*   **Invalid Host Format**: Detects if the host includes a protocol (`://`) or port (`:`) and directs the user to the `--port` flag [src/createClient.ts:102-108]().
*   **Daemon Failure**: If `findOrStartLlmster` fails, the CLI logs an error and exits [src/createClient.ts:166-167]().
*   **Connection Timeout**: The health check for remote servers includes an `AbortController` timeout [src/createClient.ts:23-27]().
*   **Authentication Requirements**: `ensureAuthenticated` throws specialized errors if the user is not logged in or is currently identified as a `computeDevice` [src/ensureAuthenticated.ts:17-22]().

Sources: [src/createClient.ts:23-27](), [src/createClient.ts:102-108](), [src/createClient.ts:166-167](), [src/ensureAuthenticated.ts:17-22]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FileData.ts](src/FileData.ts)
- [src/SimpleFileData.ts](src/SimpleFileData.ts)
- [src/cliPref.ts](src/cliPref.ts)
- [src/logLevel.ts](src/logLevel.ts)
- [src/subcommands/create.ts](src/subcommands/create.ts)
- [src/subcommands/importCmd.ts](src/subcommands/importCmd.ts)
- [src/subcommands/log.ts](src/subcommands/log.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document describes the configuration options system used throughout the `lms` CLI. It covers command-line option parsing, logging level configuration, help system formatting, shared option patterns, and the persistent preferences system.

For information about client connection configuration, see [3.2 Client Connection System](). For server runtime configuration, see [5.1 Server Commands]().

## Configuration Architecture Overview

The CLI configuration system is built on Commander.js and provides a layered approach to option handling, with reusable option patterns shared across commands.

**Configuration Flow Diagram**

```mermaid
graph LR
    User["User Input"] --> ProcessArgv["process.argv"]
    ProcessArgv --> CommanderParse["program.parseAsync()"]
    CommanderParse["Commander.js Parse"] --> OptionParsing["Option Parsing"]
    OptionParsing --> CustomParsers["Custom Parsers"]
    OptionParsing --> DefaultValues["Default Values"]
    
    CustomParsers --> ValidationLayer["Validation Layer"]
    DefaultValues --> ValidationLayer
    
    ValidationLayer --> ActionHandler["Subcommand Action"]
    ActionHandler --> LoggerInit["createLogger()"]
    ActionHandler --> ClientInit["createClient()"]
    
    LoggerInit --> SimpleLogger["SimpleLogger Instance"]
    ClientInit --> LMStudioClient["LMStudioClient Instance"]
```

The configuration system processes command-line arguments through several stages: parsing by Commander.js, validation through custom parsers (such as `parseUserRepo` in `importCmd.ts` [src/subcommands/importCmd.ts:28-34]()), and consumption by subcommand action handlers that initialize logging and client connections.

Sources: [src/logLevel.ts:1-106](), [src/subcommands/importCmd.ts:28-34](), [src/subcommands/log.ts:36-40]()

## Logging Configuration System

The CLI implements a hierarchical logging system with multiple verbosity levels and configurable output.

**Logging System Architecture**

```mermaid
graph TD
    CommandOptions["Command Options"] --> LogLevelArgs["LogLevelArgs Interface"]
    LogLevelArgs --> logLevel["--log-level &lt;level&gt;"]
    LogLevelArgs --> verbose["--verbose flag"]
    LogLevelArgs --> quiet["--quiet flag"]
    
    LogLevelArgs --> getLogLevelMap["getLogLevelMap()"]
    getLogLevelMap --> LogLevelMap["LogLevelMap Object"]
    
    LogLevelMap --> debug["debug: boolean"]
    LogLevelMap --> info["info: boolean"]
    LogLevelMap --> warn["warn: boolean"]
    LogLevelMap --> error["error: boolean"]
    
    LogLevelMap --> createLogger["createLogger()"]
    createLogger --> SimpleLogger["SimpleLogger Instance"]
    SimpleLogger --> stderr["Output to stderr"]
```

The logging system processes user-specified log level options and creates a `SimpleLogger` instance configured to output at the appropriate verbosity level [src/logLevel.ts:85-105]().

Sources: [src/logLevel.ts:6-83](), [src/logLevel.ts:85-105]()

### Log Level Options

Commands that support logging configuration use the `addLogLevelOptions()` function to register three mutually exclusive options:

| Option | Type | Description | Effect |
|--------|------|-------------|--------|
| `--log-level <level>` | choice | Explicit level selection | Sets level to: `debug`, `info`, `warn`, `error`, or `none` [src/logLevel.ts:6-25]() |
| `--verbose` | flag | Enable debug output | Shorthand for `--log-level debug` [src/logLevel.ts:27-73]() |
| `--quiet` | flag | Suppress all logging | Shorthand for `--log-level none` [src/logLevel.ts:26-71]() |

The `addLogLevelOptions()` function is defined as a type-safe helper that extends a command's option types using `@commander-js/extra-typings` [src/logLevel.ts:17-32](). All three options are marked as hidden from help output using `.hideHelp()`.

Sources: [src/logLevel.ts:17-32](), [src/logLevel.ts:70-75]()

### Log Level Mapping

The `getLogLevelMap()` function converts user options into a boolean map that determines which log methods are enabled [src/logLevel.ts:47-83](). It enforces that only one of `--log-level`, `--verbose`, or `--quiet` can be specified, throwing a `PrettyError` if multiple are detected [src/logLevel.ts:62-69](). The default level is `info` [src/logLevel.ts:76]().

Sources: [src/logLevel.ts:47-83]()

### Logger Initialization

The `createLogger()` function creates a `SimpleLogger` instance [src/logLevel.ts:85](). The logger directs all output to `stderr` rather than `stdout`, following Unix conventions that separate data output (stdout) from diagnostic messages (stderr) [src/logLevel.ts:86-89]().

**Logger Configuration Details**
- **Prefixes**: The `info` prefix is omitted unless verbose mode is enabled (`logLevel === "debug"`) [src/logLevel.ts:99-102]().
- **Error Formatting**: Errors are prefixed with `chalk.redBright("Error:")` [src/logLevel.ts:103]().
- **Level Filtering**: Methods (`debug`, `info`, `warn`, `error`) are mapped to either `console` methods or no-op functions based on the `LogLevelMap` [src/logLevel.ts:91-96]().

Sources: [src/logLevel.ts:85-105]()

## Persistent Preferences System

The CLI maintains persistent user preferences and state across sessions using a JSON-based file system.

### CliPref and SimpleFileData

Preferences are managed by the `cliPrefSchema` [src/cliPref.ts:6-12]() and the `SimpleFileData` class [src/SimpleFileData.ts:5](), which provides a type-safe wrapper around a JSON file.

**Preferences Data Model (`CliPref`)**
| Field | Type | Description |
|-------|------|-------------|
| `autoLaunchMinimizedWarned` | boolean | Whether the user has been warned about auto-launch behavior. |
| `importWillMoveWarned` | boolean | Whether the user has been warned that `lms import` moves files by default. |
| `lastLoadedModels` | string[] | A list of identifiers for models loaded in the previous session. |
| `autoStartServer` | boolean | User preference for starting the server automatically. |
| `fetchModelCatalog` | boolean | Whether to fetch the model catalog for the chat interface. |

Sources: [src/cliPref.ts:6-12](), [src/cliPref.ts:17-23]()

### FileData Lifecycle

The `FileData` class handles the serialization, deserialization, and persistence of data [src/FileData.ts:27-54]().

```mermaid
graph TD
    FileData["FileData&lt;TData&gt;"] --> Init["init()"]
    Init --> Read["readData()"]
    Read --> Parse["Zod Schema Validation"]
    Parse --> SetSignal["setData() via Signal"]
    
    SetSignal --> Update["set() / setWithProducer()"]
    Update --> Write["writeData()"]
    Write --> LastWroteString["Cache check (prevent redundant writes)"]
```

The system uses `Zod` for schema validation during reads [src/FileData.ts:95]() and `Signals` to manage internal state [src/FileData.ts:52](). To prevent unnecessary disk I/O, it maintains a `lastWroteString` cache to skip writes if the data hasn't changed [src/FileData.ts:107-110]().

Sources: [src/FileData.ts:27-54](), [src/FileData.ts:70-85](), [src/FileData.ts:104-116]()

## Shared Option Patterns

The CLI provides reusable option registration functions to ensure consistent behavior across subcommands.

### Client Connection Options
The `addCreateClientOptions` function (imported in `log.ts` [src/subcommands/log.ts:9]()) adds standardized connection parameters like host and port.

Sources: [src/subcommands/log.ts:33](), [src/subcommands/importCmd.ts:132]()

### Specialized Subcommand Options
Certain commands implement complex option patterns:
- **`lms import`**: Supports mutually exclusive flags for file handling: `--copy`, `--hard-link`, and `--symbolic-link` [src/subcommands/importCmd.ts:91-110](). It also includes a custom output configuration to provide specific help messages when the required `<file-path>` argument is missing [src/subcommands/importCmd.ts:118-130]().
- **`lms log stream`**: Includes source-specific filtering (`--source` choice of `model`, `server`, or `runtime` [src/subcommands/log.ts:26-30]()) and validation logic that prevents using `--stats` or `--filter` with non-model sources [src/subcommands/log.ts:44-53]().

Sources: [src/subcommands/importCmd.ts:118-130](), [src/subcommands/importCmd.ts:151-159](), [src/subcommands/log.ts:21-31](), [src/subcommands/log.ts:43-54]()

### Scaffold Configuration
The `lms create` command uses a dynamic configuration system where scaffolds are fetched from a remote manifest [src/subcommands/create.ts:68-76]() and validated against a Zod schema `scaffoldSchema` [src/subcommands/create.ts:36-56](). This allows the CLI to support new project templates without requiring a CLI update.

Sources: [src/subcommands/create.ts:36-56](), [src/subcommands/create.ts:126-138]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/get.ts](src/subcommands/get.ts)
- [src/subcommands/list.ts](src/subcommands/list.ts)
- [src/subcommands/load.ts](src/subcommands/load.ts)
- [src/subcommands/unload.ts](src/subcommands/unload.ts)

</details>



## Purpose and Scope

This document provides an overview of the model management system within the `lms` CLI. Model management encompasses the complete lifecycle of AI models: discovering and downloading models from remote registries, storing them on local disk, loading them into memory for inference, and unloading them when no longer needed.

The model management system consists of four primary commands: `load`, `ls`/`ps`, `unload`, and `get`. Each command is responsible for specific state transitions and operations within the model lifecycle.

**Sources:** [src/subcommands/load.ts:116-118](), [src/subcommands/list.ts:229-232](), [src/subcommands/unload.ts:20-22](), [src/subcommands/get.ts:73-75]()

## Model States and Lifecycle

Models in the LM Studio ecosystem exist in three distinct states, each representing different stages of availability and resource commitment:

| State | Location | Description | Commands |
|-------|----------|-------------|----------|
| **Remote** | LM Studio Hub, Hugging Face | Models available for download but not yet on local disk | `lms get` |
| **Disk** | Local Storage | Models downloaded to local storage but not loaded into memory | `lms ls`, `lms load` |
| **Memory** | Inference Engine | Models actively loaded and ready for inference operations | `lms ps`, `lms unload` |

The state transitions are unidirectional in the download direction (Remote → Disk → Memory) but can move backward through unloading (Memory → Disk). Models must be downloaded to disk before being loaded into memory.

**Sources:** [src/subcommands/get.ts:76-84](), [src/subcommands/load.ts:119-124](), [src/subcommands/list.ts:49-53]()

## Model Types

The system supports multiple types of models, managed through distinct SDK namespaces:

### LLM Models
Language models used for text generation. These support features like GPU offload ratios [src/subcommands/load.ts:125-134](), context length configuration [src/subcommands/load.ts:135-143](), and speculative decoding [src/subcommands/load.ts:164-184]().

### Embedding Models
Models that generate vector embeddings from text. These are listed alongside LLMs in memory using `client.embedding.listLoaded()` [src/subcommands/list.ts:52](). Speculative decoding is explicitly unsupported for embedding models [src/subcommands/load.ts:83-95]().

**Sources:** [src/subcommands/load.ts:67-96](), [src/subcommands/list.ts:49-64](), [src/subcommands/unload.ts:55-57]()

## Command Overview

The following table summarizes the model management commands:

| Command | Purpose | Details |
|---------|---------|---------|
| `lms load` | Load a model from disk into memory | See [Loading Models](#4.1) |
| `lms ls` | List models available on disk | See [Listing Models](#4.2) |
| `lms ps` | List models currently loaded in memory | See [Listing Models](#4.2) |
| `lms unload` | Remove a model from memory | See [Unloading Models](#4.3) |
| `lms get` | Search and download models | See [Downloading Models](#4.4) |

**Sources:** [src/subcommands/load.ts:116-118](), [src/subcommands/list.ts:229-232](), [src/subcommands/unload.ts:20-22](), [src/subcommands/get.ts:73-75]()

## Model State Transition Flow

```mermaid
stateDiagram-v2
    [*] --> Remote: "Model on Hub/HF"
    
    Remote --> Disk: "lms get [name]"
    note right of Remote: "ArtifactDownloadPlanner"
    
    Disk --> Memory: "lms load [model-key]"
    note right of Disk: "client.llm.load()" / "client.embedding.load()"
    
    Memory --> Disk: "lms unload [identifier]"
    note right of Memory: "model.unload()" or "TTL" expiration
    
    state Remote {
        [*] --> Search: "lms get"
        Search --> Selection: "ArtifactDownloadPlan"
        Selection --> Download: "handleDownloadWithProgressBar"
    }
    
    state Disk {
        [*] --> ListDownloaded: "lms ls"
        ListDownloaded --> Filter: "ModelInfo"
    }
    
    state Memory {
        [*] --> ListLoaded: "lms ps"
        ListLoaded --> AutoUnload: "ttl" check
    }
```

**Diagram: Model State Transitions and SDK Mapping**

This diagram illustrates how models transition between states and the specific SDK actions involved. `ArtifactDownloadPlanner` handles remote discovery and resolution [src/subcommands/get.ts:14-18](), while `client.llm` and `client.embedding` manage memory lifecycle [src/subcommands/list.ts:51-52]().

**Sources:** [src/subcommands/get.ts:64-71](), [src/subcommands/load.ts:154-161](), [src/subcommands/unload.ts:154-168]()

## Model Management Architecture

```mermaid
graph TB
    subgraph "CLI Command Layer"
        LoadCmd["load.ts"]
        ListCmd["list.ts"]
        UnloadCmd["unload.ts"]
        GetCmd["get.ts"]
    end
    
    subgraph "SDK API Layer"
        LLMAPI["client.llm"]
        EmbeddingAPI["client.embedding"]
        RepoAPI["client.repository"]
        Planner["ArtifactDownloadPlanner"]
    end
    
    subgraph "Data Entities"
        ModelInfo["ModelInfo"]
        LoadConfig["LLMLoadModelConfig"]
        DownloadPlan["ArtifactDownloadPlan"]
    end
    
    GetCmd --> Planner
    GetCmd --> DownloadPlan
    
    LoadCmd --> LLMAPI
    LoadCmd --> LoadConfig
    
    ListCmd --> LLMAPI
    ListCmd --> EmbeddingAPI
    ListCmd --> ModelInfo
    
    UnloadCmd --> LLMAPI
    UnloadCmd --> EmbeddingAPI
    
    LLMAPI --> ModelInfo
    EmbeddingAPI --> ModelInfo
```

**Diagram: Model Management Command Architecture**

This diagram maps the CLI implementation files to the SDK namespaces they utilize. `load.ts` uses `LLMLoadModelConfig` to define parameters like GPU offload [src/subcommands/load.ts:12-15](). `get.ts` uses `ArtifactDownloadPlanner` to handle complex downloads and quantization selection [src/subcommands/get.ts:14-18]().

**Sources:** [src/subcommands/load.ts:10-15](), [src/subcommands/list.ts:3-15](), [src/subcommands/get.ts:5-18](), [src/subcommands/unload.ts:1-12]()

## Core Capabilities

### Loading Models
The `load` command transitions models from disk to memory. It supports configuring the GPU offload ratio (`--gpu`), context length (`--context-length`), parallel prediction counts (`--parallel`), and automatic unloading via TTL (`--ttl`). It also supports speculative decoding configuration [src/subcommands/load.ts:164-184](). For details, see [Loading Models](#4.1).

**Sources:** [src/subcommands/load.ts:125-161]()

### Listing Models
The `ls` command lists models available on local disk, including their architecture, parameter count, and size [src/subcommands/list.ts:100-131](). The `ps` command lists models currently occupying system memory. Both support JSON output for automation. For details, see [Listing Models](#4.2).

**Sources:** [src/subcommands/list.ts:77-131](), [src/subcommands/list.ts:229-284]()

### Unloading Models
The `unload` command removes models from memory to free up resources. It supports unloading specific models by identifier or unloading all models at once with the `--all` flag [src/subcommands/unload.ts:31](). For details, see [Unloading Models](#4.3).

**Sources:** [src/subcommands/unload.ts:23-31]()

### Downloading Models
The `get` command facilitates searching and downloading models from the LM Studio Hub or Hugging Face [src/subcommands/get.ts:76-84](). It allows restricting formats to MLX or GGUF [src/subcommands/get.ts:86-99]() and provides an interactive variant selection [src/subcommands/get.ts:110-115](). For details, see [Downloading Models](#4.4).

**Sources:** [src/subcommands/get.ts:73-115]()

---

# Page: Loading Models

# Loading Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/load.test.ts](src/subcommands/load.test.ts)
- [src/subcommands/load.ts](src/subcommands/load.ts)
- [src/subcommands/loadSpeculativeDecoding.ts](src/subcommands/loadSpeculativeDecoding.ts)

</details>



This document covers the `lms load` command, which is used to bring downloaded models into memory for inference. The loading process includes model selection, GPU offload configuration, context length settings, resource estimation, speculative decoding configuration, and TTL (Time-To-Live) management.

## Command Overview

The `load` command is defined in [src/subcommands/load.ts:116-177]() and provides a robust interface for loading LLMs with specific runtime parameters. It supports both interactive model selection and programmatic loading via CLI flags.

### Command Arguments and Options

The command structure is built using `Commander.js` and includes several specialized parsers for numeric, GPU-specific, and speculative decoding inputs.

| Option | Argument Type | Description |
|--------|---------------|-------------|
| `[model-key]` | Positional | The key of the model to load. Triggers interactive search if omitted [src/subcommands/load.ts:119-124](). |
| `--gpu` | `off` \| `max` \| `0-1` | GPU offload ratio. Parsed by `gpuOptionParser` [src/subcommands/load.ts:30-45](). |
| `-c, --context-length`| `number` | Number of tokens for the context window [src/subcommands/load.ts:137-142](). |
| `--parallel` | `number` | Max concurrent predictions (throughput vs. latency tradeoff) [src/subcommands/load.ts:146-152](). |
| `--ttl` | `number` | Seconds of inactivity before the model is automatically unloaded [src/subcommands/load.ts:156-160](). |
| `--identifier` | `string` | Custom identifier to refer to this loaded model in the API [src/subcommands/load.ts:62](). |
| `--estimate-only` | Flag | Calculates required VRAM/RAM without actually loading the model [src/subcommands/load.ts:64](). |
| `--local` | Flag | Filters out models provided via LM Link (remote models) [src/subcommands/load.ts:61](). |
| `--yes` | Flag | Automatically approves prompts; uses preferred device if multiple matches exist [src/subcommands/load.ts:63](). |

Sources: [src/subcommands/load.ts:30-65](), [src/subcommands/load.ts:116-177]()

## Model Selection and Filtering

Before a model is loaded, the CLI performs filtering and sorting to help the user find the correct model.

### Selection Logic Diagram

This diagram bridges the "Natural Language Space" of user intent to the "Code Entity Space" of filtering and sorting logic.

```mermaid
graph TD
    Input["User Input: [model-key]"] --> Fetch["client.llm.listDownloadedModels()"]
    Fetch --> Filter1["Filter: architecture != 'clip'"]
    Filter1 --> Filter2["Filter: local ? deviceIdentifier === null : true"]
    Filter2 --> Sort["Sort by lastLoadedModels history"]
    Sort --> MatchCheck{"Is exact match?"}
    
    MatchCheck -- "Yes (exact flag)" --> LoadTarget["Load specific model"]
    MatchCheck -- "No / Missing" --> Search["search() from @inquirer/prompts"]
    
    subgraph "History Ranking"
        CliPref["getCliPref(logger)"]
        LastLoadedMap["lastLoadedMap (Map<string, number>)"]
    end
    
    CliPref --> LastLoadedMap
    LastLoadedMap --> Sort
```

Sources: [src/subcommands/load.ts:192-212](), [src/subcommands/load.ts:213-228]()

### Device Resolution

The CLI uses a `DeviceNameResolver` to handle models that might be on the local machine or remote machines via LM Link.

*   **`createDeviceNameResolver`**: Fetches `client.repository.lmLink.status()` to map device identifiers to human-readable names [src/deviceNameLookup.ts:57-80]().
*   **`deviceNameResolver.label()`**: Returns the device name (e.g., "MacBook Pro" or "remote:a1b2c3") [src/deviceNameLookup.ts:25-34]().

Sources: [src/deviceNameLookup.ts:13-45](), [src/deviceNameLookup.ts:57-80]()

## Speculative Decoding Configuration

The CLI supports advanced speculative decoding options to increase inference speed by using a draft model or Multi-Token Prediction (MTP).

The configuration is resolved via `resolveCliSpeculativeDecodingLoadConfig` [src/subcommands/loadSpeculativeDecoding.ts:12-108](), which enforces several validation rules:
*   **MTP vs Simple**: `--speculative-draft-mtp` and `--speculative-draft-simple` are mutually exclusive [src/subcommands/loadSpeculativeDecoding.ts:33-35]().
*   **Draft Model Requirement**: `--speculative-draft-simple` requires an accompanying `--speculative-draft-model` [src/subcommands/loadSpeculativeDecoding.ts:49-51]().
*   **Tuning Parameters**: Options like `--speculative-draft-max-tokens` and `--speculative-draft-min-continue-probability` can be applied to either MTP or Simple modes [src/subcommands/loadSpeculativeDecoding.ts:69-79]().
*   **Model Type Validation**: Speculative decoding is restricted to LLM models; it is explicitly blocked for embedding models via `assertSpeculativeDecodingSupportedForCliModel` [src/subcommands/load.ts:67-96]().

Sources: [src/subcommands/load.ts:67-96](), [src/subcommands/loadSpeculativeDecoding.ts:12-108]()

## Resource Estimation

If the `--estimate-only` flag is used, the CLI does not proceed to load the model. Instead, it calls the estimation API to provide the user with resource requirements.

```mermaid
sequenceDiagram
    participant CLI as "lms load --estimate-only"
    participant Client as "LMStudioClient"
    participant SDK as "@lmstudio/sdk"

    CLI->>Client: client.llm.estimateResourceUsage(modelPath, loadConfig)
    Client->>SDK: Internal RPC Request
    SDK-->>CLI: EstimatedResourcesUsage
    CLI->>CLI: formatSizeBytes1024(usage.ramBytes)
    CLI->>CLI: Print table of VRAM/RAM requirements
```

Sources: [src/subcommands/load.ts:279-302]()

## Loading Implementation

The actual loading process is handled by the `LMStudioClient` and includes real-time progress tracking via a terminal spinner.

### Data Flow: Config to Load

```mermaid
graph LR
    subgraph "CLI Inputs"
        GPU["--gpu"]
        Ctx["--context-length"]
        Spec["Speculative Flags"]
    end

    subgraph "Logic & SDK"
        ResolveSpec["resolveCliSpeculativeDecodingLoadConfig"]
        LLMLoadConfig["LLMLoadModelConfig"]
        LMSClient["LMStudioClient"]
    end

    GPU -->|gpuOptionParser| LLMLoadConfig
    Ctx -->|createRefinedNumberParser| LLMLoadConfig
    Spec --> ResolveSpec
    ResolveSpec --> LLMLoadConfig

    LLMLoadConfig -->|client.llm.load| LMSClient
    LMSClient -->|Progress Callback| Spinner["Spinner.setLabel()"]
```

Sources: [src/subcommands/load.ts:182-190](), [src/subcommands/load.ts:316-330](), [src/subcommands/loadSpeculativeDecoding.ts:12-27]()

### Key Implementation Details

1.  **TTL Management**: If `ttlSeconds` is provided, it is passed to the `client.llm.load` method. The backend daemon (llmster) handles the countdown and unloading [src/subcommands/load.ts:316-330]().
2.  **Progress Tracking**: The command uses a `Spinner` class. The `onProgress` callback from the SDK updates the spinner label with the percentage completion [src/subcommands/load.ts:322-327]().
3.  **History Persistence**: Upon successful load, the model key is added to the top of the `lastLoadedModels` list in the CLI preferences via `cliPref.setWithProducer` [src/subcommands/load.ts:344-357]().

Sources: [src/subcommands/load.ts:316-357]()

## Error Handling

The command includes specific checks for common failure modes:
*   **Ambiguous Models**: If multiple models match a key and `--yes` is not provided, the CLI prompts the user to select a specific device [src/subcommands/load.ts:249-264]().
*   **Missing Path with Exact**: If `--exact` is used without a positional `model-key`, a `makeTitledPrettyError` is thrown [src/subcommands/load.ts:214-222]().
*   **Incompatible Architectures**: The CLI explicitly filters out models with "clip" in the architecture during the load selection process [src/subcommands/load.ts:205]().

Sources: [src/subcommands/load.ts:205](), [src/subcommands/load.ts:214-222](), [src/subcommands/load.ts:249-264]()

---

# Page: Listing Models

# Listing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/list.ts](src/subcommands/list.ts)

</details>



This document covers the model listing functionality provided by the `lms ls` and `lms ps` commands. These commands query the LM Studio backend to display information about downloaded models on disk and loaded models in memory, including support for remote devices via LM Link.

## Overview

The lms CLI implements two commands for model visibility:

- **`lms ls`** - Lists downloaded models on disk via `client.system.listDownloadedModels()`, with optional model variant expansion and device filtering. [src/subcommands/list.ts:203-363]()
- **`lms ps`** - Lists loaded models in memory via `client.llm.listLoaded()` and `client.embedding.listLoaded()`, showing runtime state and TTL. [src/subcommands/list.ts:373-476]()

Both commands are implemented in [src/subcommands/list.ts]() and utilize `DeviceNameResolver` to handle local and remote model identification. [src/deviceNameLookup.ts:4-11]()

Sources: [src/subcommands/list.ts:203-363](), [src/subcommands/list.ts:373-476](), [src/deviceNameLookup.ts:4-11]()

## Command Implementation Architecture

**`lms ls` Command Flow**

```mermaid
graph TD
    lsCommand["lsCommand.action()"] --> createClient["createClient(logger, options)"]
    createClient --> Resolver["createDeviceNameResolver(client, logger)"]
    Resolver --> CheckVariant{"modelKey argument?"}
    
    CheckVariant -->|"Yes"| ListVariants["client.system.listDownloadedModelVariants(modelKey)"]
    CheckVariant -->|"No"| ListAll["client.system.listDownloadedModels()"]
    
    ListVariants --> GetLoaded1["listLoadedModels(client)"]
    ListAll --> GetLoaded2["listLoadedModels(client)"]
    
    GetLoaded1 --> CheckJSON1{"--json flag?"}
    GetLoaded2 --> FilterTypes["Filter by --llm/--embedding"]
    
    FilterTypes --> CheckJSON2{"--json flag?"}
    
    CheckJSON1 -->|"Yes"| JSONOutput1["JSON.stringify(variants)"]
    CheckJSON1 -->|"No"| PrintVariantTable["printDownloadedModelsTable()"]
    
    CheckJSON2 -->|"Yes"| CheckVariantsOpt{"--variants flag?"}
    CheckJSON2 -->|"No"| CheckVariantsFormat{"--variants flag?"}
    
    CheckVariantsOpt -->|"Yes"| JSONWithVariants["Fetch all variants + JSON output"]
    CheckVariantsOpt -->|"No"| JSONSimple["JSON.stringify(models)"]
    
    CheckVariantsFormat -->|"Yes"| PrintWithVariants["printModelsWithVariantRows()"]
    CheckVariantsFormat -->|"No"| PrintSimple["printDownloadedModelsTable() by type"]
```

Sources: [src/subcommands/list.ts:203-363](), [src/deviceNameLookup.ts:57-80]()

**`lms ps` Command Flow**

```mermaid
graph TD
    psCommand["psCommand.action()"] --> createClient["createClient(logger, options)"]
    createClient --> Resolver["createDeviceNameResolver(client, logger)"]
    createClient --> GetLLM["client.llm.listLoaded()"]
    createClient --> GetEmbed["client.embedding.listLoaded()"]
    
    GetLLM --> Combine["Combine loaded models array"]
    GetEmbed --> Combine
    
    Combine --> CheckJSON{"--json flag?"}
    
    CheckJSON -->|"Yes"| FetchDetails["model.getModelInfo() + getInstanceProcessingState()"]
    CheckJSON -->|"No"| CheckEmpty{"loadedModels.length === 0?"}
    
    FetchDetails --> JSONOutput["JSON.stringify(modelInfos)"]
    
    CheckEmpty -->|"Yes"| HelpMessage["Display 'lms load' help message"]
    CheckEmpty -->|"No"| FormatTable["Format with identifier, path, status, size, context, ttlMs"]
    
    FormatTable --> Columnify["columnify() with config"]
```

Sources: [src/subcommands/list.ts:373-476](), [src/deviceNameLookup.ts:57-80]()

## Model Variants System

Models in LM Studio can have multiple quantization variants stored under a single model key. The `ls` command provides three ways to view variants:

1. **Single Model Variants**: `lms ls <modelKey>` - Lists all variants for a specific model. [src/subcommands/list.ts:210-244]()
2. **All Variants**: `lms ls --variants` - Expands all models to show their variants. [src/subcommands/list.ts:300-331]()
3. **Base Models Only**: `lms ls` (default) - Shows base models with variant counts. [src/subcommands/list.ts:333-353]()

**Variant Display Logic**

```mermaid
graph LR
    ModelInfo["ModelInfo object"] --> CheckVariants{"model.variants !== undefined?"}
    
    CheckVariants -->|"Yes"| HasVariants["model.variants.length > 0"]
    CheckVariants -->|"No"| NoVariants["Display as single model"]
    
    HasVariants --> DisplayBase["formatModelKeyWithVariantCount()"]
    DisplayBase --> BaseRow["model.modelKey + '(N variants)'"]
    
    HasVariants --> FetchVariants["client.system.listDownloadedModelVariants()"]
    FetchVariants --> VariantRows["Indented variant rows"]
    
    VariantRows --> CheckSelected{"variant === model.selectedVariant?"}
    CheckSelected -->|"Yes"| MarkSelected["Prefix with ' * '"]
    CheckSelected -->|"No"| Standard["Prefix with '   '"]
```

Sources: [src/subcommands/list.ts:34-41](), [src/subcommands/list.ts:141-191](), [src/subcommands/list.ts:226-243]()

## Data Retrieval and Transformation

| Stage | `ls` Command | `ps` Command |
|-------|--------------|--------------|
| **API Calls** | `client.system.listDownloadedModels()` or `listDownloadedModelVariants(modelKey)` | `client.llm.listLoaded()` + `client.embedding.listLoaded()` |
| **Loaded Status** | `listLoadedModels(client)` helper for cross-reference | Inherent in result (all models are loaded) |
| **Type Filtering** | `--llm` or `--embedding` flags filter by `model.type` | None (shows all loaded types) |
| **Sorting** | `modelKey.localeCompare()` ascending | `identifier.localeCompare()` ascending |
| **Device Resolution** | `formatDeviceLabel(deviceNameResolver, ...)` | `formatDeviceLabel(deviceNameResolver, ...)` |
| **JSON Mode** | Raw `ModelInfo[]` or variant groups | `modelInfo + instanceProcessingState` objects |

Sources: [src/subcommands/list.ts:49-64](), [src/subcommands/list.ts:77-131](), [src/subcommands/list.ts:379-398](), [src/subcommands/list.ts:412-439](), [src/deviceNameLookup.ts:47-55]()

## Table Formatting Functions

**`printDownloadedModelsTable()` Function**

Renders a table of models using `columnify()` with columns: path, params, arch, sizeBytes, device, and loaded status. The `device` column uses `formatDeviceLabel` to resolve local vs remote names. [src/subcommands/list.ts:77-131]()

```mermaid
graph TD
    ModelsArray["Array&lt;ModelInfo&gt;"] --> Sort["sort by modelKey.localeCompare()"]
    Sort --> MapRows["map to table rows"]
    
    MapRows --> FormatPath["formatModelKeyWithVariantCount()"]
    MapRows --> FormatSize["formatSizeBytes1000(sizeBytes)"]
    MapRows --> GetParams["model.paramsString"]
    MapRows --> GetArch["architecture(model.architecture)"]
    MapRows --> GetDevice["formatDeviceLabel(resolver, id)"]
    MapRows --> CheckLoaded["loadedCheck(count)"]
    
    CheckLoaded --> CountLoaded["countLoadedOnDevice()"]
    CountLoaded --> LoadedStatus["✓ LOADED or ✓ LOADED (N)"]
    
    PathValue --> ColumnifyInput
    GetDevice --> ColumnifyInput
    LoadedStatus --> ColumnifyInput
    
    ColumnifyInput["Row objects array"] --> Columnify["columnify(rows, config)"]
    Columnify --> ConsoleOutput["console.info(table)"]
```

Sources: [src/subcommands/list.ts:17-25](), [src/subcommands/list.ts:66-75](), [src/subcommands/list.ts:77-131](), [src/deviceNameLookup.ts:47-55]()

**`printModelsWithVariantRows()` Function**

Renders expandable model listings where base models are followed by indented variant rows. Selected variants are marked with asterisks (`*`). This function is used when the `--variants` flag is provided. [src/subcommands/list.ts:141-191]()

## Device Name Resolution

The `DeviceNameResolver` interface and `DeviceNameResolverImpl` class handle mapping internal `deviceIdentifier` strings to human-readable labels. It queries `client.repository.lmLink.status()` to find peer device names. [src/deviceNameLookup.ts:13-45]()

- **Local Device**: Returns "Local" or the configured device name. [src/deviceNameLookup.ts:26-28]()
- **Remote Device**: Returns the peer's name if known, or a truncated ID prefixed with `remote:`. [src/deviceNameLookup.ts:29-34]()

Sources: [src/deviceNameLookup.ts:13-45](), [src/deviceNameLookup.ts:57-80]()

## Command Options

### `ls` Command

**Positional Argument**
- `[modelKey]` - Optional model key to show variants for a specific model. [src/subcommands/list.ts:204]()

**Flags**

| Flag | Type | Description | Implementation |
|------|------|-------------|----------------|
| `--llm` | boolean | Show only LLM models | Filters by `model.type === "llm"` [src/subcommands/list.ts:254]() |
| `--embedding` | boolean | Show only embedding models | Filters by `model.type === "embedding"` [src/subcommands/list.ts:258]() |
| `--detailed` | boolean | Deprecated flag (no-op) | Shows warning [src/subcommands/list.ts:222]() |
| `--variants` | boolean | Show variants for all models | Uses `printModelsWithVariantRows()` [src/subcommands/list.ts:326]() |
| `--json` | boolean | JSON output to stdout | Bypasses table formatting [src/subcommands/list.ts:263]() |

Sources: [src/subcommands/list.ts:193-201](), [src/subcommands/list.ts:220-224](), [src/subcommands/list.ts:251-261]()

### `ps` Command

**Flags**

| Flag | Type | Description | Implementation |
|------|------|-------------|----------------|
| `--json` | boolean | JSON output to stdout | Outputs array of objects with `modelInfo` and `instanceProcessingState` [src/subcommands/list.ts:384]() |

Sources: [src/subcommands/list.ts:365-368](), [src/subcommands/list.ts:384-398]()

## Formatting Utilities

**`loadedCheck()` Function**
Returns a green checkmark if a model is loaded. If multiple instances of the same model/device pair are loaded, it includes the count. [src/subcommands/list.ts:17-25]()

**`architecture()` Function**
Maps architecture identifiers (e.g., "llama") to stylized display names (e.g., "Llama") via `architectureInfoLookup`. [src/subcommands/list.ts:27-32]()

**`formatModelKeyWithVariantCount()` Function**
Appends the number of available variants to a model key in dimmed text. [src/subcommands/list.ts:34-41]()

**Size and Time Formatting**
- `formatSizeBytes1000()` - Converts bytes to human-readable format (KB, MB, GB) using 1000-based units. [src/formatBytes.ts:1-20]()
- `formatTimeLean()` - Formats milliseconds as lean time strings (e.g., "5m 30s") for TTL display. [src/formatElapsedTime.ts:1-32]()

Sources: [src/subcommands/list.ts:17-41](), [src/formatBytes.ts:1-20](), [src/formatElapsedTime.ts:1-32]()

---

# Page: Unloading Models

# Unloading Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/unload.ts](src/subcommands/unload.ts)

</details>



## Purpose and Scope

This document covers the `unload` command, which removes loaded models from memory in LM Studio. The unload operation frees up system resources by terminating model instances that are currently running. It interacts with the LM Studio backend to release memory and compute resources previously allocated to Large Language Models (LLMs) or Embedding models.

The unload command supports three operational modes:
1. **Unloading by Identifier**: Removing a specific model instance by its unique identifier.
2. **Unloading All Models**: A bulk operation to clear all loaded models from memory.
3. **Interactive Selection**: Providing a searchable list of currently loaded models for the user to pick from.

Sources: [src/subcommands/unload.ts:20-31]()

## Command Overview

The `unload` command is implemented as a Commander.js command [src/subcommands/unload.ts:20-31](). It aggregates models from both the LLM and Embedding services to provide a unified management interface.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        USER_CMD["'lms unload my-model'"]
        USER_ALL["'lms unload --all'"]
    end

    subgraph "Code Entity Space (src/subcommands/unload.ts)"
        CMD["unloadCommand (Command)"]
        ACTION["unloadCommand.action()"]
        CLIENT["client (LMStudioClient)"]
        RESOLVER["deviceNameResolver (DeviceNameResolver)"]
        
        LLM_LIST["client.llm.listLoaded()"]
        EMB_LIST["client.embedding.listLoaded()"]
        
        UNLOAD_CALL["model.unload()"]
    end

    USER_CMD --> CMD
    USER_ALL --> CMD
    CMD --> ACTION
    ACTION --> CLIENT
    ACTION --> RESOLVER
    ACTION --> LLM_LIST
    ACTION --> EMB_LIST
    LLM_LIST & EMB_LIST --> UNLOAD_CALL
```

**Bridge: User Commands to Code Entities**

Sources: [src/subcommands/unload.ts:36-57](), [src/subcommands/unload.ts:161-161]()

## Data Flow and Logic

When the command is executed, it first establishes a connection to the LM Studio daemon using `createClient` [src/subcommands/unload.ts:39-39](). It then fetches all currently loaded LLMs and Embedding models [src/subcommands/unload.ts:55-57]().

### Unloading All Models
If the `--all` flag is present, the command iterates through the combined list of models and calls the `.unload()` method on each instance [src/subcommands/unload.ts:154-168]().

### Unloading by Identifier
If a specific `identifier` is provided:
1. The system filters the loaded models for matches [src/subcommands/unload.ts:170-170]().
2. If exactly one match is found, it is unloaded [src/subcommands/unload.ts:186-190]().
3. If multiple models share the same identifier (e.g., loaded on different devices), the user is prompted to select the specific instance [src/subcommands/unload.ts:192-202]().

### Interactive Selection
If no identifier is provided and `--all` is not set, the command enters an interactive mode using `@inquirer/prompts` [src/subcommands/unload.ts:120-152]().

```mermaid
sequenceDiagram
    participant U as User
    participant C as unloadCommand
    participant S as SDK (LMStudioClient)
    participant D as Daemon/Server

    U->>C: lms unload
    C->>S: listLoaded() (LLM & Embedding)
    S->>D: Fetch loaded models
    D-->>S: Model list
    S-->>C: Array<LLM | EmbeddingModel>
    C->>C: Generate search strings (identifier + path + device)
    C->>U: Show interactive search prompt
    U->>C: Selects model
    C->>S: model.unload()
    S->>D: Request unload
    D-->>S: Success
    C->>U: "Model [name] unloaded"
```

**Interactive Unload Sequence**

Sources: [src/subcommands/unload.ts:55-65](), [src/subcommands/unload.ts:120-152](), [src/subcommands/unload.ts:161-161]()

## Implementation Details

### Model Identification and Formatting
To help users distinguish between models, especially in multi-device or remote scenarios, the command uses a `deviceNameResolver` [src/subcommands/unload.ts:40-40]().

- **Device Suffix**: If a model is on a remote device, it appends the device label (e.g., `· My-Macbook`) [src/subcommands/unload.ts:75-81]().
- **Path Suffix**: If the model's identifier differs from its file path, the path is shown in parentheses [src/subcommands/unload.ts:83-91]().
- **Search Delimiter**: Internally, a hidden character `\u0001` is used to separate the identifier from the suffix during fuzzy searching to maintain clean display formatting while allowing searches across both fields [src/subcommands/unload.ts:101-118]().

### Error Handling
The command performs several safety checks:
- **Mutual Exclusivity**: Prevents using an identifier and the `--all` flag simultaneously [src/subcommands/unload.ts:42-53]().
- **Not Found**: If a provided identifier does not match any loaded model, it suggests running `lms ps` [src/subcommands/unload.ts:171-184]().

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Fuzzy Search** | `fuzzy.filter` with `searchStrings` | [src/subcommands/unload.ts:135-135]() |
| **Terminal Scaling** | `pageSize` calculated via `terminalSize().rows - 5` | [src/subcommands/unload.ts:125-125]() |
| **Client Options** | `addCreateClientOptions(unloadCommand)` | [src/subcommands/unload.ts:33-33]() |
| **Log Levels** | `addLogLevelOptions(unloadCommand)` | [src/subcommands/unload.ts:34-34]() |

Sources: [src/subcommands/unload.ts:33-40](), [src/subcommands/unload.ts:75-118](), [src/subcommands/unload.ts:125-135]()

---

# Page: Downloading Models

# Downloading Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ProgressBar.ts](src/ProgressBar.ts)
- [src/Spinner.ts](src/Spinner.ts)
- [src/confirm.ts](src/confirm.ts)
- [src/handleDownloadWithProgressBar.ts](src/handleDownloadWithProgressBar.ts)
- [src/subcommands/chat/react/Spinner.tsx](src/subcommands/chat/react/Spinner.tsx)
- [src/subcommands/get.ts](src/subcommands/get.ts)
- [src/subcommands/parseLmStudioArtifactUrl.test.ts](src/subcommands/parseLmStudioArtifactUrl.test.ts)
- [src/subcommands/parseLmStudioArtifactUrl.ts](src/subcommands/parseLmStudioArtifactUrl.ts)

</details>



This document describes the `lms get` command, which provides functionality for searching and downloading models from the LM Studio Hub catalog, Hugging Face repositories, and direct artifact URLs. The command supports multiple resolution paths: searching by name/keyword, downloading via specific artifact identifiers (owner/name), or resolving Hugging Face and LM Studio artifact URLs directly.

**Sources:** [src/subcommands/get.ts:1-804]()

---

## Command Overview

The `get` command implements a flexible dispatcher that determines the download source based on the input argument format.

### Input Parsing and Mode Selection

The command uses several parsers to identify the target source at [src/subcommands/get.ts:722-756]():

| Input Format | Detected Type | Description |
|--------------|---------------|-------------|
| `https://huggingface.co/...` | **Hugging Face URL** | Resolves user, repo, and optional filename preference. |
| `https://lmstudio.ai/...` | **LM Studio URL** | Resolves owner and artifact name. |
| `owner/name` | **Artifact ID** | Interpreted as a direct LM Studio artifact identifier. |
| `searchTerm[@quant]` | **Legacy Search** | Searches catalogs for the term; uses `@quant` for specific filtering. |

```mermaid
graph TD
    Start["lms get [name]"] --> SplitQuant["splitModelNameAndQuantization()"]
    SplitQuant --> ParseHF["tryParseHuggingFaceUrl()"]
    
    ParseHF -->|Success| HFRequest["ResolvedGetRequest: huggingface"]
    ParseHF -->|Failure| ParseLMS["tryParseLmStudioArtifactUrl()"]
    
    ParseLMS -->|Success| ArtRequest["ResolvedGetRequest: artifact"]
    ParseLMS -->|Failure| ParseID["tryParseArtifactIdentifier()"]
    
    ParseID -->|Success| ArtRequest
    ParseID -->|Failure| LegacySearch["Legacy Search & Download"]
    
    HFRequest --> Planner["downloadWithPlanner()"]
    ArtRequest --> Planner
    LegacySearch --> LegacyFlow["Search catalogs & select"]

    subgraph "Resolution Logic"
    SplitQuant["splitModelNameAndQuantization"]
    ParseHF["tryParseHuggingFaceUrl"]
    ParseLMS["tryParseLmStudioArtifactUrl"]
    ParseID["tryParseArtifactIdentifier"]
    end

    style Planner fill:#f9f9f9
    style LegacyFlow fill:#f9f9f9
```

**Diagram: Target Resolution and Mode Dispatching**

**Sources:** [src/subcommands/get.ts:140-162](), [src/subcommands/get.ts:164-201](), [src/subcommands/get.ts:203-221](), [src/subcommands/get.ts:722-756](), [src/subcommands/parseLmStudioArtifactUrl.ts:9-45]()

---

## Legacy Model Download Mode

The legacy mode searches model catalogs and presents interactive selection interfaces for both model and quantization selection.

### Search Result Aggregation

The command queries two separate sources and combines their results at [src/subcommands/get.ts:268-316]():

1.  **Hugging Face Search**: Uses `client.repository.searchModels()` to find repositories.
2.  **LM Studio Staff Picks**: Uses `client.repository.unstable.getModelCatalog()` for curated recommendations.

Results are filtered based on compatibility types (MLX/GGUF) if specified via `--mlx` or `--gguf` flags [src/subcommands/get.ts:120-138]().

### Model and Quantization Selection

Heuristics are applied to minimize friction at [src/subcommands/get.ts:323-431]():

- **Exact Match**: If the search term exactly matches a staff pick, it is auto-selected unless `--select` is used.
- **Quantization Hint**: If the input includes `@quant`, the system filters for that specific quantization [src/subcommands/get.ts:367-387]().
- **Hardware Estimation**: For Hugging Face models, the CLI displays hardware fit assessments (`fullGPUOffload`, `partialGPUOffload`, etc.) retrieved via `ModelSearchResultDownloadOptionFitEstimation` [src/subcommands/get.ts:11]().

**Sources:** [src/subcommands/get.ts:268-316](), [src/subcommands/get.ts:323-431](), [src/subcommands/get.ts:555-605]()

---

## Artifact Download Mode (Planner)

When a specific artifact or URL is identified, the CLI uses the `ArtifactDownloadPlanner` from the SDK to manage dependencies and version resolution.

### Planner Execution Flow

The `downloadWithPlanner` function at [src/subcommands/get.ts:766-876]() manages the lifecycle of an artifact download:

```mermaid
graph TD
    subgraph "Code Entity Space"
        Planner["ArtifactDownloadPlanner"]
        Client["LMStudioClient"]
        Get["get.ts: downloadWithPlanner"]
        ProgressBar["ProgressBar"]
    end

    Get -->|1. Create| Planner
    Client -->|factory| Planner
    
    Get -->|2. untilReady| Resolve["Resolve Dependencies & Quants"]
    Resolve -->|Update UI| PrintPlan["artifactDownloadPlanToString"]
    
    Get -->|3. Confirmation| Confirm["askQuestion"]
    
    Confirm -->|4. download| Exec["handleDownloadWithProgressBar"]
    Exec -->|onProgress| ProgressBar
```

**Diagram: Artifact Planner Implementation**

**Sources:** [src/subcommands/get.ts:766-876](), [src/subcommands/get.ts:638-745](), [src/handleDownloadWithProgressBar.ts:7-14]()

### Plan Visualization

The `artifactDownloadPlanToString` function [src/subcommands/get.ts:638-745]() renders a live-updating tree showing the status of each node in the `ArtifactDownloadPlan`:

- `pending`: Waiting for resolution.
- `fetching`: Currently resolving (shows a spinner from [src/Spinner.ts:3]()).
- `satisfied`: Already downloaded/installed.
- `completed`: Resolved and ready for download.

**Sources:** [src/subcommands/get.ts:638-745](), [src/subcommands/get.ts:617-621](), [src/Spinner.ts:1-68]()

---

## Download Execution and Progress

All download paths eventually converge on `handleDownloadWithProgressBar` [src/handleDownloadWithProgressBar.ts:7]().

### Progress Bar Integration

The CLI uses a `ProgressBar` instance [src/ProgressBar.ts:4]() to provide visual feedback. The `createDownloadPbUpdater` utility [src/handleDownloadWithProgressBar.ts:18]() maps `DownloadProgressUpdate` objects from the SDK to the terminal UI. The bar uses specific characters like `█` and `▏▎▍▌▋▊▉` for smooth rendering [src/ProgressBar.ts:88-89]().

### SIGINT (Ctrl+C) Handling

The system implements a specialized interrupt handler to prevent data loss or orphaned downloads at [src/handleDownloadWithProgressBar.ts:20-39]():

1.  **First Interrupt**: Stops the progress bar and resumes `stdin` to ask: *"Continue to download in the background?"*.
2.  **Background Option**: If confirmed, the process exits, but the LM Studio daemon continues the download.
3.  **Cancel Option**: If declined, `abortController.abort()` is called to stop the download task.
4.  **Second Interrupt**: If the user presses Ctrl+C again while the prompt is active, the process exits immediately.

**Sources:** [src/handleDownloadWithProgressBar.ts:7-72](), [src/confirm.ts:11-66](), [src/ProgressBar.ts:23-46]()

---

## Compatibility and Selection Logic

### Format Filtering

Users can restrict downloads to specific formats using CLI flags:

- `--mlx`: Maps to `safetensors` compatibility type [src/subcommands/get.ts:132]().
- `--gguf`: Maps to `gguf` compatibility type [src/subcommands/get.ts:135]().

### Fit Estimation

The CLI provides visual cues for how well a model will fit on the user's hardware during selection [src/subcommands/get.ts:575-605]():

| Fit Estimation | UI Color/Label | Description |
|----------------|----------------|-------------|
| `willNotFit` | Red / `[Likely too large]` | Exceeds total system RAM/VRAM. |
| `partialGPUOffload` | Yellow / `[Partial GPU]` | Fits in RAM, but only some layers offload to GPU. |
| `fullGPUOffload` | Green / `[Full GPU]` | Fits entirely within available VRAM. |
| `fitWithoutGPU` | Green / `[Likely fit]` | Fits in RAM, but will run on CPU. |

**Sources:** [src/subcommands/get.ts:120-138](), [src/subcommands/get.ts:575-605](), [src/formatBytes.ts:1-20]()

---

# Page: Server and Runtime Management

# Server and Runtime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/downloadPbUpdater.ts](src/downloadPbUpdater.ts)
- [src/formatBytes.ts](src/formatBytes.ts)
- [src/subcommands/runtime/survey.ts](src/subcommands/runtime/survey.ts)
- [src/subcommands/server.ts](src/subcommands/server.ts)

</details>



This document provides an overview of the server and runtime management capabilities in the `lms` CLI. These features control the local HTTP API server lifecycle and the inference runtime engines that power model execution.

The server management subsystem controls the local HTTP API server that exposes LM Studio's capabilities through REST/WebSocket endpoints. The runtime management subsystem handles the installation, selection, and hardware surveying of inference engines (such as llama.cpp, MLX, etc.) that execute model predictions.

For detailed information about individual server commands, see [Server Commands](#5.1). For runtime engine management specifics, see [Runtime Management](#5.2).

---

## System Architecture

The server and runtime management systems operate as parallel subsystems that interact through the LM Studio backend. The server subsystem manages the HTTP API server process, while the runtime subsystem manages inference engine installations and hardware compatibility.

### Server and Runtime Management Components

```mermaid
graph TB
    subgraph CLI["CLI Layer"]
        ServerCmd["server command<br/>src/subcommands/server.ts"]
        RuntimeCmd["runtime command<br/>src/subcommands/runtime/index.ts"]
    end
    
    subgraph ServerSubcommands["Server Subcommands"]
        StartCmd["start<br/>ServerStartCommandOptions"]
        StopCmd["stop<br/>ServerStopCommandOptions"]
        StatusCmd["status<br/>ServerStatusCommandOptions"]
    end
    
    subgraph RuntimeSubcommands["Runtime Subcommands"]
        SurveyCmd["survey<br/>src/subcommands/runtime/survey.ts"]
        LsCmd["ls<br/>src/subcommands/runtime/list.ts"]
        SelectCmd["select<br/>src/subcommands/runtime/select.ts"]
        RemoveCmd["remove<br/>src/subcommands/runtime/remove.ts"]
    end
    
    subgraph ConfigMgmt["Configuration Management"]
        ServerConfig["HttpServerConfig<br/>port, networkInterface"]
        ServerConfigPath["serverConfigPath<br/>lmstudioPaths.ts"]
        GetConfigFn["getServerConfig()<br/>Read persisted config"]
    end
    
    subgraph BackendAPIs["Backend API Clients"]
        SystemAPI["client.system<br/>startHttpServer()<br/>stopHttpServer()"]
        RuntimeAPI["client.runtime.engine<br/>list()<br/>select()"]
        DiagnosticsAPI["client.diagnostics<br/>getHardwareSurvey()"]
    end
    
    subgraph BackendServices["Backend Services"]
        HTTPServer["HTTP API Server<br/>Port binding<br/>CORS configuration"]
        EngineRegistry["Runtime Engine Registry<br/>Installed engines<br/>Selected engine"]
        HardwareSurveyor["Hardware Surveyor<br/>GPU/CPU Detection"]
    end
    
    ServerCmd --> ServerSubcommands
    RuntimeCmd --> RuntimeSubcommands
    
    StartCmd --> GetConfigFn
    StartCmd --> SystemAPI
    StopCmd --> GetConfigFn
    StopCmd --> SystemAPI
    StatusCmd --> GetConfigFn
    
    GetConfigFn --> ServerConfigPath
    ServerConfigPath --> ServerConfig
    
    SurveyCmd --> DiagnosticsAPI
    LsCmd --> RuntimeAPI
    SelectCmd --> RuntimeAPI
    RemoveCmd --> RuntimeAPI
    
    SystemAPI --> HTTPServer
    DiagnosticsAPI --> HardwareSurveyor
    RuntimeAPI --> EngineRegistry
    
    EngineRegistry -.->|"Used by"| HTTPServer
```

Sources: [src/subcommands/server.ts:69-214](), [src/subcommands/runtime/survey.ts:219-230](), [src/subcommands/server.ts:15-18](), [src/subcommands/server.ts:59-67]()

---

## Server Management System

The server management system controls the lifecycle of the local HTTP API server. The server exposes LM Studio's model inference and management capabilities through a REST API, typically running on port 1234.

### Server Configuration and Persistence

Server configuration is persisted to disk at the location specified by `serverConfigPath` in [src/lmstudioPaths.ts:11](). The `HttpServerConfig` interface defines the persisted state:

| Property | Type | Description |
|----------|------|-------------|
| `port` | `number` | TCP port for the HTTP server |
| `networkInterface` | `string` | Network binding address (e.g., "127.0.0.1" or "0.0.0.0") |

The `getServerConfig()` function at [src/subcommands/server.ts:59-67]() reads this persisted configuration, which is used to:
- Restore the last-used port when starting the server without explicit port specification [src/subcommands/server.ts:116]().
- Determine the server status by checking connectivity at the persisted address [src/subcommands/server.ts:187-195]().
- Display the current server configuration in status commands [src/subcommands/server.ts:203]().

### Server Lifecycle Operations

```mermaid
sequenceDiagram
    participant User
    participant StartCmd as "start command"
    participant GetConfig as "getServerConfig()"
    participant SystemAPI as "client.system"
    participant CheckServer as "checkHttpServerWithRetries()"
    participant HTTPServer as "HTTP API Server"
    
    User->>StartCmd: lms server start --port 1234 --cors
    StartCmd->>GetConfig: Read persisted config
    GetConfig-->>StartCmd: HttpServerConfig or undefined
    Note over StartCmd: Priority: CLI > Env > Persisted > Default
    StartCmd->>StartCmd: Resolve port and networkInterface
    StartCmd->>SystemAPI: startHttpServer({port, cors, networkInterface})
    SystemAPI->>HTTPServer: Start server process
    HTTPServer-->>SystemAPI: Started
    StartCmd->>CheckServer: Verify server running (5 attempts)
    loop Retry up to 5 times
        CheckServer->>HTTPServer: Check /lmstudio-greeting
        HTTPServer-->>CheckServer: Response or timeout
    end
    CheckServer-->>StartCmd: Server verified
    StartCmd->>User: Success message with port
```

Sources: [src/subcommands/server.ts:99-138](), [src/subcommands/server.ts:38-54](), [src/createClient.ts:5-9]()

---

## Runtime Management System

The runtime management system handles inference engines—the underlying execution frameworks that perform model inference. It also includes hardware diagnostic capabilities to ensure compatibility between engines and the host system.

### Hardware Survey and Compatibility

The `survey` subcommand at [src/subcommands/runtime/survey.ts]() provides visibility into the system's hardware capabilities as seen by the LM Studio backend.

- **GPU Detection**: Identifies GPU names, detection platforms (CUDA, Metal, ROCm, etc.), and VRAM capacity [src/subcommands/runtime/survey.ts:144-171]().
- **CPU Analysis**: Reports CPU architecture (x86_64, ARM64) and supported instruction set extensions [src/subcommands/runtime/survey.ts:173-184]().
- **Compatibility Status**: Maps backend survey results to human-readable status labels like `incompatibleBackendVersion` or `gpuDriverUnsupported` [src/subcommands/runtime/survey.ts:32-77]().

### Hardware Logic Mapping

| Code Entity | Purpose | Source |
|-------------|---------|--------|
| `RuntimeHardwareSurveyEngine` | Interface for hardware and memory survey results | [src/subcommands/runtime/survey.ts:8-9]() |
| `getGpuMemoryMetrics` | Extracts VRAM capacity from GPU info | [src/subcommands/runtime/survey.ts:22-30]() |
| `formatSizeBytes1024` | Formats RAM/VRAM using base-1024 units (KiB, MiB, GiB) | [src/formatBytes.ts:44-50]() |

### Runtime Engine Management

The CLI provides commands to list, select, and remove runtime extensions.

| Operation | Logic Location | Code Entity |
|-----------|----------------|-------------|
| **Listing** | [src/subcommands/runtime/list.ts]() | `listEngines` |
| **Selection** | [src/subcommands/runtime/select.ts]() | `selectRuntimeEngine` |
| **Removal** | [src/subcommands/runtime/remove.ts]() | `removeRuntimeEngine` |

---

## Command Summary

### Server Commands

For details, see [Server Commands](#5.1).

| Command | Purpose | Key Options |
|---------|---------|-------------|
| `lms server start` | Start HTTP API server | `--port`, `--bind`, `--cors` |
| `lms server stop` | Stop HTTP API server | N/A |
| `lms server status` | Display server status | `--json` |

Sources: [src/subcommands/server.ts:69-214]()

### Runtime Commands

For details, see [Runtime Management](#5.2).

| Command | Purpose | Key Options |
|---------|---------|-------------|
| `lms runtime survey` | Diagnostic hardware survey | N/A |
| `lms runtime ls` | List installed LLM engines | N/A |
| `lms runtime select` | Select active runtime engine | `--latest` |
| `lms runtime remove` | Remove extension packs | `--yes` |

Sources: [src/subcommands/runtime/survey.ts:1-218](), [src/subcommands/runtime/index.ts:1-22]()

---

## Configuration Priority and Environment Variables

### Server Environment Variables

- **`LMS_SERVER_HOST`**: Overrides default network binding address.
  - Checked at [src/subcommands/server.ts:110-113]().
  - Priority: CLI `--bind` > `LMS_SERVER_HOST` > persisted config > "127.0.0.1" [src/subcommands/server.ts:109-114]().

Sources: [src/subcommands/server.ts:109-116]()

---

# Page: Server Commands

# Server Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/createClient.ts](src/createClient.ts)
- [src/subcommands/server.ts](src/subcommands/server.ts)

</details>



This document covers the three server management commands (`lms server start`, `lms server stop`, and `lms server status`) that control the lifecycle of the LM Studio HTTP API server. These commands manage the local server that provides OpenAI-compatible API endpoints for model inference. For runtime engine management (the underlying inference backends), see [Runtime Management](5.2). For overall system health monitoring, see [System Status](7.2).

## Overview

The server commands provide control over the LM Studio HTTP API server, which listens on a configurable port (default: 1234) and exposes endpoints for model interaction. The server can be bound to different network interfaces, supports CORS configuration, and persists its configuration between restarts.

### Code Entity Mapping
The following diagram maps the CLI commands to their respective action handlers and SDK method calls.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCmd["'lms server start/stop/status'"]
    end

    subgraph "Code Entity Space (src/subcommands/server.ts)"
        ServerCmd["server: Command"]
        StartCmd["start: Command"]
        StopCmd["stop: Command"]
        StatusCmd["status: Command"]
        
        StartAction["start.action()"]
        StopAction["stop.action()"]
        StatusAction["status.action()"]
        
        GetConfig["getServerConfig()"]
        CheckRetry["checkHttpServerWithRetries()"]
    end

    subgraph "SDK / Backend Space"
        StartHTTP["client.system.startHttpServer()"]
        StopHTTP["client.system.stopHttpServer()"]
        CheckHTTP["checkHttpServer()"]
    end

    UserCmd --> ServerCmd
    ServerCmd --> StartCmd
    ServerCmd --> StopCmd
    ServerCmd --> StatusCmd

    StartCmd --> StartAction
    StopCmd --> StopAction
    StatusCmd --> StatusAction

    StartAction --> StartHTTP
    StopAction --> StopHTTP
    
    StartAction --> CheckRetry
    StopAction --> CheckHTTP
    StatusAction --> CheckHTTP

    StartAction -.-> GetConfig
    StopAction -.-> GetConfig
    StatusAction -.-> GetConfig
```

**Sources:** [src/subcommands/server.ts:69-214]()

## Command Structure

The server commands are implemented as a Commander.js command group with three subcommands. Each subcommand is defined as a separate `Command` instance and then added to the parent `server` command.

| Command | Description | Primary Function |
|---------|-------------|-----------------|
| `lms server start` | Starts the local HTTP API server | Launches the server with configuration |
| `lms server stop` | Stops the running server | Terminates the server process |
| `lms server status` | Checks server running state | Reports whether server is active |

**Sources:** [src/subcommands/server.ts:69-214]()

## Server Start Command

The `start` subcommand launches the LM Studio HTTP API server with configurable port, network interface, and CORS settings. Configuration is persisted to disk for subsequent starts.

### Options

```mermaid
graph LR
    subgraph "Options (ServerStartCommandOptions)"
        PortOption["--port, -p"]
        BindOption["--bind"]
        CorsOption["--cors"]
    end
    
    PortOption --> PortResolution["Port Resolution Priority"]
    BindOption --> InterfaceResolution["Interface Resolution Priority"]
    
    PortResolution --> Priority1["1. CLI flag (port)"]
    PortResolution --> Priority2["2. getServerConfig().port"]
    PortResolution --> Priority3["3. DEFAULT_SERVER_PORT (1234)"]
    
    InterfaceResolution --> Priority4["1. CLI flag (bind)"]
    InterfaceResolution --> Priority5["2. process.env.LMS_SERVER_HOST"]
    InterfaceResolution --> Priority6["3. Default ('127.0.0.1')"]
```

**Port Option (`--port`, `-p`):**
- Accepts integer values between 0 and 65535 [src/subcommands/server.ts:79]().
- Uses `createRefinedNumberParser` for validation [src/subcommands/server.ts:79]().
- If not provided, resolves from persisted configuration via `getServerConfig` or defaults to `DEFAULT_SERVER_PORT` (1234) [src/subcommands/server.ts:116]().
- Priority: CLI flag > persisted setting > default value [src/subcommands/server.ts:116]().

**Bind Option (`--bind`):**
- Specifies the network interface to bind to [src/subcommands/server.ts:82-88]().
- `"127.0.0.1"` (default) restricts access to localhost [src/subcommands/server.ts:114]().
- `"0.0.0.0"` allows connections from the local network [src/subcommands/server.ts:84-85]().
- Can also be set via `LMS_SERVER_HOST` environment variable [src/subcommands/server.ts:110-114]().
- Priority: CLI flag > environment variable > default (`"127.0.0.1"`) [src/subcommands/server.ts:114]().

**CORS Option (`--cors`):**
- Boolean flag to enable Cross-Origin Resource Sharing [src/subcommands/server.ts:89-95]().
- Required for web applications to access the server [src/subcommands/server.ts:92-93]().
- Issues a warning when enabled due to security implications [src/subcommands/server.ts:103-107]().

**Sources:** [src/subcommands/server.ts:69-116](), [src/createClient.ts:13]()

### Execution Flow

The start command follows this sequence:

1. **Option Resolution:** Resolves port and network interface from CLI flags, environment variables, persisted config, or defaults [src/subcommands/server.ts:109-116]().
2. **Security Warnings:** Logs warnings if CORS is enabled or if binding to non-localhost interfaces [src/subcommands/server.ts:103-107](), [src/subcommands/server.ts:119-123]().
3. **Server Start:** Calls `client.system.startHttpServer()` with resolved configuration [src/subcommands/server.ts:125-129]().
4. **Verification:** Uses `checkHttpServerWithRetries()` to verify the server is accessible [src/subcommands/server.ts:132]().
5. **Success/Failure:** Logs success message or exits with error code [src/subcommands/server.ts:133-137]().

```mermaid
sequenceDiagram
    participant User
    participant StartAction as "start.action()"
    participant Resolver as "Option Resolution"
    participant Client as "LMStudioClient"
    participant Checker as "checkHttpServerWithRetries()"
    participant ConfigFile as "serverConfigPath"
    
    User->>StartAction: "lms server start --port 8080"
    StartAction->>Resolver: "Resolve port and interface"
    Resolver->>ConfigFile: "getServerConfig()"
    ConfigFile-->>Resolver: "Previous settings"
    Resolver-->>StartAction: "Resolved: port=8080, interface=127.0.0.1"
    
    StartAction->>Client: "client.system.startHttpServer({...})"
    Client-->>StartAction: "Server start initiated"
    
    StartAction->>Checker: "Verify server (5 attempts)"
    loop "Every 1 second, max 5 times"
        Checker->>Checker: "checkHttpServer()"
    end
    Checker-->>StartAction: "true/false"
    
    alt "Server verified"
        StartAction->>User: "Success! Server is now running on port 8080"
    else "Verification failed"
        StartAction->>User: "Failed to verify (exit 1)"
    end
```

**Sources:** [src/subcommands/server.ts:99-138]()

## Server Stop Command

The `stop` subcommand terminates the running HTTP API server. It reads the persisted server configuration to determine the port and interface, verifies the server is running, then issues the stop command.

### Execution Flow

1. **Read Configuration:** Loads `HttpServerConfig` from `serverConfigPath` using `getServerConfig()` [src/subcommands/server.ts:151-153]().
2. **Verify Running:** Uses `checkHttpServer()` to confirm the server is active [src/subcommands/server.ts:158]().
3. **Stop Server:** Calls `client.system.stopHttpServer()` [src/subcommands/server.ts:165]().
4. **Confirmation:** Logs success message with the port number [src/subcommands/server.ts:166]().

If the configuration file doesn't exist or the server is not running, the command exits with error code 1 [src/subcommands/server.ts:154-162]().

**Sources:** [src/subcommands/server.ts:140-167]()

## Server Status Command

The `status` subcommand reports whether the HTTP API server is currently running. It reads the persisted configuration and checks server accessibility.

### Options

**JSON Option (`--json`):**
- Outputs structured JSON to stdout instead of human-readable messages [src/subcommands/server.ts:172-176]().
- Format: `{"running": boolean, "port": number | undefined}` [src/subcommands/server.ts:198]().

**Sources:** [src/subcommands/server.ts:169-177]()

## Configuration Persistence

Server configuration is persisted to `serverConfigPath` [src/lmstudioPaths.js]() to maintain settings between restarts. The configuration is saved as JSON containing port and network interface information.

### Configuration Schema

The `HttpServerConfig` interface defines the persisted configuration structure:

```typescript
interface HttpServerConfig {
  port: number;
  networkInterface: string;
}
```
[src/subcommands/server.ts:15-18]()

### Configuration Loading

The `getServerConfig` function handles reading the persistence file:

```typescript
export async function getServerConfig(logger: SimpleLogger): Promise<HttpServerConfig | undefined> {
  const lastStatusPath = serverConfigPath;
  if (!(await exists(lastStatusPath))) {
    return undefined;
  }
  logger.debug(`Reading last status from ${lastStatusPath}`);
  const lastStatus = JSON.parse(await readFile(lastStatusPath, "utf-8")) as HttpServerConfig;
  return lastStatus;
}
```
[src/subcommands/server.ts:59-67]()

## Server Health Checking

The commands use `checkHttpServer` and `checkHttpServerWithRetries` to verify server accessibility.

### checkHttpServer Function

Defined in `createClient.ts`, this function performs a fetch request to the `/lmstudio-greeting` endpoint to verify both the network availability and that the responder is an LM Studio server [src/createClient.ts:18-48]().

```mermaid
graph TD
    A["checkHttpServer(logger, port, host)"] --> B["Construct URL: /lmstudio-greeting"]
    B --> C["fetch(url, { signal })"]
    C --> D{{"Status == 200?"}}
    D -- "No" --> E["Return false"]
    D -- "Yes" --> F{{"json.lmstudio == true?"}}
    F -- "No" --> E
    F -- "Yes" --> G["Return true"]
    C -- "Timeout/Error" --> E
```

**Sources:** [src/createClient.ts:18-48]()

### checkHttpServerWithRetries Function

This function implements a retry loop (1-second delay between attempts) to wait for the server to become ready after a `start` command is issued [src/subcommands/server.ts:38-54]().

**Sources:** [src/subcommands/server.ts:38-54]()

---

# Page: Runtime Management

# Runtime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/downloadPbUpdater.ts](src/downloadPbUpdater.ts)
- [src/formatBytes.ts](src/formatBytes.ts)
- [src/subcommands/runtime/get.ts](src/subcommands/runtime/get.ts)
- [src/subcommands/runtime/helpers/runtimeExtensionDownload.ts](src/subcommands/runtime/helpers/runtimeExtensionDownload.ts)
- [src/subcommands/runtime/index.ts](src/subcommands/runtime/index.ts)
- [src/subcommands/runtime/list.ts](src/subcommands/runtime/list.ts)
- [src/subcommands/runtime/remove.ts](src/subcommands/runtime/remove.ts)
- [src/subcommands/runtime/select.ts](src/subcommands/runtime/select.ts)
- [src/subcommands/runtime/survey.ts](src/subcommands/runtime/survey.ts)
- [src/subcommands/runtime/update.ts](src/subcommands/runtime/update.ts)

</details>



## Purpose and Scope

This document describes the runtime extension management system in the `lms` CLI. Runtime extensions are inference engines (such as `llama.cpp`, `MLX`, etc.) that execute model inference operations. The CLI provides commands to list, select, download, update, and remove these engines, as well as survey system hardware compatibility.

For information about managing the HTTP server that uses these runtimes, see [Server Commands](5.1). For information about loading models that run on these runtimes, see [Loading Models](4.1).

## System Overview

The runtime management system operates on runtime extensions distributed through LM Studio's extension registry. Each runtime extension represents a specific inference engine with a particular version and supported model formats. Users manage a local collection of installed runtime extensions and select which ones are active for specific model formats (e.g., GGUF, MLX).

### Runtime Command Structure

```mermaid
graph TB
    subgraph "CLI Layer"
        RuntimeCmd["runtime command<br/>(subcommands/runtime/index.ts)"]
        
        GetCmd["get<br/>(subcommands/runtime/get.ts)"]
        LsCmd["ls<br/>(subcommands/runtime/list.ts)"]
        SelectCmd["select<br/>(subcommands/runtime/select.ts)"]
        UpdateCmd["update<br/>(subcommands/runtime/update.ts)"]
        RemoveCmd["remove<br/>(subcommands/runtime/remove.ts)"]
        SurveyCmd["survey<br/>(subcommands/runtime/survey.ts)"]
    end

    subgraph "SDK / Client Space"
        RuntimeAPI["LMStudioClient.runtime.extensions"]
        EngineAPI["LMStudioClient.runtime.engine"]
    end
    
    RuntimeCmd --> GetCmd
    RuntimeCmd --> LsCmd
    RuntimeCmd --> SelectCmd
    RuntimeCmd --> UpdateCmd
    RuntimeCmd --> RemoveCmd
    RuntimeCmd --> SurveyCmd
    
    GetCmd --> RuntimeAPI
    LsCmd --> EngineAPI
    SelectCmd --> EngineAPI
    UpdateCmd --> RuntimeAPI
    UpdateCmd --> EngineAPI
    RemoveCmd --> EngineAPI
    SurveyCmd --> EngineAPI
```

**Sources:** [src/subcommands/runtime/index.ts:1-23](), [src/subcommands/runtime/survey.ts:219-224]()

## Runtime Extension Lifecycle

Runtime extensions transition through several states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Remote: Extension published
    Remote --> Downloading: "lms runtime get"
    Downloading --> Installed: Download complete
    Installed --> Selected: "lms runtime select"
    Selected --> Installed: "lms runtime select" (different)
    Installed --> Updated: "lms runtime update"
    Updated --> Installed: New version replaces old
    Installed --> [*]: "lms runtime remove"
    
    note right of Remote
        Available in registry
        Searchable via "client.runtime.extensions.search"
    end note
    
    note right of Installed
        Multiple versions can coexist
        Stored locally
    end note
    
    note right of Selected
        Active for model formats
        Managed via "client.runtime.engine.select"
    end note
```

**Sources:** [src/subcommands/runtime/get.ts:192-207](), [src/subcommands/runtime/update.ts:144-165](), [src/subcommands/runtime/select.ts:73-92]()

## Command Reference

### `lms runtime ls` - List Installed Engines

Lists all installed runtime engines, their versions, supported model formats, and current selection status.

**Execution Logic:**
1. Fetches installed engines via `client.runtime.engine.list()` [src/subcommands/runtime/list.ts:61]().
2. Fetches current selections via `client.runtime.engine.getSelections()` [src/subcommands/runtime/list.ts:62]().
3. Constructs display info using `constructDisplayInfo` which maps formats to engines using a reverse lookup generated by `invertSelections` [src/subcommands/runtime/list.ts:29-43]().

**Sources:** [src/subcommands/runtime/list.ts:1-144]()

### `lms runtime select` - Choose Active Engines

Sets which installed engine should be used for specific model formats.

| Logic Path | Code Entity | Behavior |
|------------|-------------|----------|
| **Specific Alias** | `selectRuntimeEngine` | Resolves alias to specific version and calls `client.runtime.engine.select` for all its supported formats [src/subcommands/runtime/select.ts:23-93](). |
| **Latest Flag** | `selectLatestVersionOfSelectedEngines` | Finds the latest installed version for every currently selected engine and updates the selection [src/subcommands/runtime/select.ts:101-143](). |

**Sources:** [src/subcommands/runtime/select.ts:1-172]()

### `lms runtime get` - Download Engines

Searches and downloads runtime extensions from the LM Studio registry.

**Key Components:**
- **Interactive Selection**: If multiple versions match a query, `selectRuntimeExtensionToDownload` prompts the user using `@inquirer/prompts` [src/subcommands/runtime/get.ts:123-182]().
- **Progress Tracking**: Uses `handleDownloadWithProgressBar` and `createDownloadPbUpdater` to render terminal progress bars during engine downloads [src/subcommands/runtime/get.ts:198-201](), [src/downloadPbUpdater.ts:20-48]().

**Sources:** [src/subcommands/runtime/get.ts:1-263](), [src/downloadPbUpdater.ts:1-49]()

### `lms runtime update` - Update Engines

Updates installed engines to the latest available remote version.

**Update Plan Logic:**
1. Filters for extensions with `localVersions.length > 0` [src/subcommands/runtime/update.ts:62-64]().
2. Compares `runtimeExtension.version` (remote) against `latestLocalVersion` using `compareVersions` [src/subcommands/runtime/update.ts:82]().
3. If `--all` is false, it only targets engines currently in the selection set via `getSelectedRuntimeNames` [src/subcommands/runtime/update.ts:48-55](), [src/subcommands/runtime/update.ts:70-73]().

**Sources:** [src/subcommands/runtime/update.ts:1-265]()

### `lms runtime survey` - Hardware Compatibility

Performs a hardware survey to determine engine compatibility.

**Data Flow:**
1. Calls `client.runtime.engine.survey()` [src/subcommands/runtime/survey.ts:221]().
2. Processes `RuntimeHardwareSurveyResult` which contains `cpuSurveyResult` and `gpuSurveyResult` [src/subcommands/runtime/survey.ts:144-184]().
3. Renders a compatibility status label (e.g., `gpuDriverUnsupported`, `missingLibraries`) via `getBackendCompatibilityStatusLabel` [src/subcommands/runtime/survey.ts:32-77]().

**Sources:** [src/subcommands/runtime/survey.ts:1-230]()

## Implementation Details

### Version Management
The CLI uses `compareVersions` to order engine releases. The `determineLatestLocalVersion` helper identifies the highest version in a collection of local strings [src/subcommands/runtime/helpers/runtimeExtensionDownload.ts:8-20]().

### Specifier Resolution
The `resolveMultipleRuntimeExtensions` helper parses strings to filter the list of available engines [src/subcommands/runtime/remove.ts:25](). It can handle disambiguation by version if multiple versions of the same engine name are installed [src/subcommands/runtime/select.ts:60-69]().

### Memory and Size Formatting
For hardware surveys (RAM/VRAM), the system uses `formatSizeBytes1024` (binary units) to match the GUI's memory display [src/formatBytes.ts:44-50](). For download and file sizes, it uses `formatSizeBytes1000` (decimal units) [src/formatBytes.ts:11-23]().

**Sources:** [src/formatBytes.ts:1-51](), [src/subcommands/runtime/helpers/runtimeExtensionDownload.ts:1-44]()

---

# Page: Development and Publishing

# Development and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cliPref.ts](src/cliPref.ts)
- [src/findProjectFolder.ts](src/findProjectFolder.ts)
- [src/lmstudioPaths.ts](src/lmstudioPaths.ts)
- [src/subcommands/create.ts](src/subcommands/create.ts)
- [src/subcommands/dev/DenoPluginProcess.ts](src/subcommands/dev/DenoPluginProcess.ts)
- [src/subcommands/dev/NodePluginProcess.ts](src/subcommands/dev/NodePluginProcess.ts)
- [src/subcommands/dev/PluginProcess.ts](src/subcommands/dev/PluginProcess.ts)
- [src/subcommands/dev/index.ts](src/subcommands/dev/index.ts)
- [src/subcommands/importCmd.ts](src/subcommands/importCmd.ts)
- [src/subcommands/push.ts](src/subcommands/push.ts)

</details>



The LM Studio development and publishing system provides a complete workflow for creating, validating, and distributing artifacts to LM Studio Hub. Artifacts include plugins, virtual models, and other extensions that enhance LM Studio functionality. The workflow is built around four core commands: `lms create`, `lms push`, `lms clone`, and `lms login`.

The system supports multiple artifact types with manifest-based validation and dependency resolution. For detailed information on specific commands, see the child pages of this section.

## Development and Publishing Workflow

The artifact development and publishing workflow consists of project creation, local development, authentication, and distribution. Each phase is managed by dedicated CLI commands that interact with external systems.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Project Creation"
        CreateCmd["lms create"]
        CreateCmd --> GetScaffolds["getScaffolds()"]
        GetScaffolds --> ScaffoldsManifest["scaffolds-manifest.lmstudio.ai"]
        CreateCmd --> CreateWithScaffold["createWithScaffold()"]
        CreateWithScaffold --> LocalFiles["Local Project Files"]
    end
    
    subgraph "Local Development"
        LocalFiles --> DevLoop["Edit manifest.json<br/>or model.yaml"]
        DevLoop --> DevCmd["lms dev"]
        DevCmd --> PluginRunner["Node/Deno RunnerWatcher"]
    end
    
    subgraph "Authentication"
        LoginCmd["lms login"]
        LoginCmd --> EnsureAuthenticated["ensureAuthenticated()"]
        LoginCmd --> PreAuthKeys["loginWithPreAuthenticatedKeys()"]
        EnsureAuthenticated --> AuthURL["Open browser for OAuth"]
        PreAuthKeys --> StoreKeys["Store credentials"]
    end
    
    subgraph "Publishing"
        PushCmd["lms push"]
        PushCmd --> MaybeGenerateManifest["maybeGenerateManifestJson()"]
        MaybeGenerateManifest --> ValidateManifest["artifactManifestSchema.parse()"]
        ValidateManifest --> GetFileList["getLocalArtifactFileList()"]
        GetFileList --> PushArtifact["client.repository.pushArtifact()"]
        PushArtifact --> HubRegistry["LM Studio Hub Registry"]
    end
    
    subgraph "Distribution"
        CloneCmd["lms clone"]
        CloneCmd --> ParseIdentifier["artifactIdentifierParser()"]
        ParseIdentifier --> DownloadArtifact["client.repository.downloadArtifact()"]
        HubRegistry --> DownloadArtifact
        DownloadArtifact --> ClonedProject["Cloned Project"]
    end
```

Sources: [src/subcommands/create.ts:85-141](), [src/subcommands/push.ts:84-132](), [src/subcommands/dev/index.ts:53-76]()

## Artifact Manifest System

All artifacts require a `manifest.json` file validated against `artifactManifestSchema` from `@lmstudio/lms-shared-types` [src/subcommands/push.ts:100](). The manifest defines artifact metadata, dependencies, and type-specific configuration.

### Manifest Schema Types

```mermaid
graph TB
    ArtifactManifest["artifactManifestSchema"]
    
    subgraph "Plugin Manifest"
        PluginType["type: 'plugin'"]
        PluginRunner["runner: 'ecmascript' | 'node' | 'deno'"]
        PluginOwner["owner: string"]
        PluginName["name: string"]
    end
    
    subgraph "Model Manifest"
        ModelType["type: 'model'"]
        ModelOwner["owner: string"]
        ModelName["name: string"]
        ModelDeps["dependencies: ArtifactDependency[]"]
    end
    
    subgraph "Generation from YAML"
        ModelYaml["model.yaml"]
        VirtualModelDef["virtualModelDefinitionSchema"]
        GenerateManifest["generateManifestJsonFromModelYaml()"]
    end
    
    ArtifactManifest --> PluginType
    ArtifactManifest --> ModelType
    
    ModelYaml --> VirtualModelDef
    VirtualModelDef --> GenerateManifest
    GenerateManifest --> ArtifactManifest
```

### Manifest Validation Process

The `push` command validates manifests before uploading:

1.  **YAML Conversion**: Checks for `model.yaml` and generates `manifest.json` if found [src/subcommands/push.ts:161-167]().
2.  **Schema Validation**: Parses `manifest.json` using `artifactManifestSchema` [src/subcommands/push.ts:100]().
3.  **Owner Check**: Ensures the `owner` field is not set to "local" [src/subcommands/push.ts:104-110]().
4.  **File Collection**: Gathers local files via `client.repository.getLocalArtifactFileList(projectPath)` [src/subcommands/push.ts:114]().

| Artifact Type | Manifest Source | Key Code Entity |
| :--- | :--- | :--- |
| **Plugin** | `manifest.json` | `pluginManifestSchema` [src/subcommands/dev/index.ts:6]() |
| **Virtual Model** | `model.yaml` | `virtualModelDefinitionSchema` [src/subcommands/push.ts:16]() |

Sources: [src/subcommands/push.ts:95-115](), [src/subcommands/push.ts:161-167](), [src/subcommands/push.ts:192-200]()

## Core Development Workflows

### Project Creation
The `lms create` command [src/subcommands/create.ts:78-81]() scaffolds new projects by fetching templates from a remote manifest [src/subcommands/create.ts:68](). It uses an interactive prompt system [src/subcommands/create.ts:143-178]() to collect user arguments and a `Replacer` class [src/subcommands/create.ts:180-194]() to perform variable substitution in template files.
For details, see [Project Creation](#6.1).

### Plugin Development
The `lms dev` command [src/subcommands/dev/index.ts:26-28]() manages the lifecycle of a plugin during development. It supports both Node.js and Deno runtimes via `NodePluginProcess` [src/subcommands/dev/NodePluginProcess.ts:7]() and `DenoPluginProcess` [src/subcommands/dev/DenoPluginProcess.ts:7](). The command establishes a hot-reload loop using `RunnerWatcher` classes such as `NodePluginRunnerWatcher` and `DenoPluginRunnerWatcher` [src/subcommands/dev/index.ts:157-175]().
For details, see [Plugin Development](#6.4).

### Publishing and Distribution
Publishing is handled by `lms push` [src/subcommands/push.ts:49-51](), which uploads artifacts to the LM Studio Hub after ensuring the user is authenticated [src/subcommands/push.ts:112](). Conversely, `lms clone` allows users to download existing artifacts from the Hub to a local directory. The CLI also provides `lms import` [src/subcommands/importCmd.ts:68-70]() to bring external model files (e.g., `.gguf`) into the LM Studio models directory [src/lmstudioPaths.ts:18]().
For details, see [Publishing Artifacts](#6.2) and [Cloning and Authentication](#6.3).

## Authentication System

Authentication is a prerequisite for publishing and accessing private artifacts. The `lms login` command manages this state by interacting with the Hub.

### Authentication State and Paths

The CLI stores and retrieves credentials and preferences from internal paths within the LM Studio home directory:

| Path Constant | Purpose | File Path |
| :--- | :--- | :--- |
| `lmsKey2Path` | Authentication keys | `~/.lmstudio/.internal/lms-key-2` [src/lmstudioPaths.ts:6]() |
| `cliPrefPath` | CLI preferences | `~/.lmstudio/.internal/cli-pref.json` [src/lmstudioPaths.ts:7]() |
| `pluginsFolderPath` | Local plugin storage | `~/.lmstudio/extensions/plugins` [src/lmstudioPaths.ts:5]() |

The `getCliPref` function [src/cliPref.ts:16]() initializes the `SimpleFileData` [src/cliPref.ts:24]() used to manage these persistent settings.

Sources: [src/lmstudioPaths.ts:1-20](), [src/cliPref.ts:6-32]()

---

# Page: Project Creation

# Project Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cliPref.ts](src/cliPref.ts)
- [src/subcommands/create.ts](src/subcommands/create.ts)
- [src/subcommands/importCmd.ts](src/subcommands/importCmd.ts)

</details>



## Purpose and Scope

This document describes the `lms create` command, which scaffolds new projects from pre-defined templates. The command provides an interactive interface for selecting and initializing projects such as plugins, virtual models, and other LM Studio artifacts. For information about publishing created projects to the Hub, see [6.2 Publishing Artifacts]().

---

## Overview

The `lms create` command implements a scaffold-based project generation system. It retrieves available project templates from a remote manifest service, presents them in an interactive fuzzy-search interface, and generates a fully-configured project directory with dependencies installed and template variables replaced.

**Sources:** [src/subcommands/create.ts:77-84]()

---

## Scaffold System Architecture

### Scaffold Manifest Service

Project templates are hosted as npm packages with the naming convention `@lmstudio/scaffold-{name}`. The scaffold manifest service at `https://scaffolds-manifest.lmstudio.ai` provides a JSON array describing all available scaffolds [src/subcommands/create.ts:68-76](). Each scaffold entry conforms to the `scaffoldBasicsListSchema` for listing and `scaffoldSchema` for full details [src/subcommands/create.ts:36-65]().

**Scaffold Code Entities Map**

```mermaid
graph TB
    ManifestService["Scaffold Manifest Service<br/>scaffolds-manifest.lmstudio.ai"]
    NPMRegistry["npm Registry<br/>@lmstudio/scaffold-* packages"]
    CreateCommand["createCommand (src/subcommands/create.ts)"]
    
    ManifestService -->|"JSON array"| CreateCommand
    CreateCommand -->|"spawn('npm pack')"| NPMRegistry
    NPMRegistry -->|"tarball download"| CreateCommand
    
    subgraph "Data Schemas (Zod)"
        BasicsList["scaffoldBasicsListSchema (src/subcommands/create.ts:59)"]
        FullSchema["scaffoldSchema (src/subcommands/create.ts:36)"]
    end
    
    ManifestService --> BasicsList
    ManifestService --> FullSchema
    
    subgraph "Local Initialization"
        ExtractedFiles["tar.extract()"]
        Replacer["Replacer class (src/subcommands/create.ts:180)"]
        FinalProject["npm install"]
    end
    
    CreateCommand --> ExtractedFiles
    ExtractedFiles --> Replacer
    Replacer --> FinalProject
```

**Sources:** [src/subcommands/create.ts:36-76](), [src/subcommands/create.ts:180-194](), [src/subcommands/create.ts:262-305]()

### Scaffold Data Schema

The scaffold metadata structure defines two schemas:

| Schema | Purpose | Key Fields |
|--------|---------|------------|
| `scaffoldBasicsListSchema` | Quick listing for selection UI | `name`, `displayName`, `description`, `scaffoldVersion` [src/subcommands/create.ts:59-64]() |
| `scaffoldSchema` | Complete scaffold configuration | `args` (template arguments), `renames` (file renames), `motd` (message of the day) [src/subcommands/create.ts:36-56]() |

The `scaffoldSchema` includes:
- **args**: Array of template arguments with `name`, `replaceFrom` (template strings), `default` value, and `isProjectName` flag [src/subcommands/create.ts:41-48]().
- **renames**: Optional file/directory rename operations after extraction [src/subcommands/create.ts:49]().
- **motd**: Message of the day displayed after project creation, with type-based styling [src/subcommands/create.ts:50-55]().

**Sources:** [src/subcommands/create.ts:36-65]()

---

## Interactive Scaffold Selection

### Fuzzy Search Interface

The command presents scaffolds using the `@inquirer/prompts` search interface with fuzzy matching. The selection process adapts to terminal size and provides real-time filtering [src/subcommands/create.ts:143-178]().

**Scaffold Selection Flow**

```mermaid
sequenceDiagram
    participant User
    participant Action as createCommand.action()
    participant GetS as getScaffolds()
    participant SelectS as selectScaffold()
    participant Inq as @inquirer/prompts (search)
    participant Fuzzy as fuzzy.filter()
    
    User->>Action: lms create [scaffold-name]
    Action->>GetS: fetch("https://scaffolds-manifest.lmstudio.ai")
    GetS-->>Action: Array<unknown>
    
    Action->>Action: filteredArray(scaffoldBasicsListSchema).parse()
    
    alt No exact match found
        Action->>SelectS: prompt for selection
        SelectS->>Inq: search()
        
        loop User types
            Inq->>Fuzzy: filter(searchTerm, searchKeys, fuzzyHighlightOptions)
            Fuzzy-->>Inq: results with highlights
            Inq-->>User: Render filtered list
        end
        
        User->>Inq: Select item
        Inq-->>SelectS: index
        SelectS-->>Action: selectedIndex
    end
    
    Action->>Action: createWithScaffold(logger, scaffold.data)
```

**Sources:** [src/subcommands/create.ts:85-141](), [src/subcommands/create.ts:143-178]()

### Search Implementation Details

The `selectScaffold()` function implements the interactive selection:

- **Terminal Size Adaptation**: Calculates `pageSize` based on `terminalSize().rows` [src/subcommands/create.ts:149]().
- **Fuzzy Matching**: Uses `fuzzy.filter()` with `fuzzyHighlightOptions` [src/subcommands/create.ts:159]().
- **Display Format**: Shows `displayName (name)` with the name portion dimmed using `chalk.dim` [src/subcommands/create.ts:163-165]().
- **Exit Handling**: Wrapped with `runPromptWithExitHandling()` for graceful Ctrl+C handling [src/subcommands/create.ts:150]().

**Sources:** [src/subcommands/create.ts:143-178](), [src/prompt.ts:1-20]()

---

## Project Initialization Workflow

### End-to-End Creation Process

The core logic resides in `createWithScaffold` [src/subcommands/create.ts:196-393]().

```mermaid
graph TB
    Start["createWithScaffold()"]
    ArgPrompt["runPromptWithExitHandling() prompts for args"]
    CheckEnv["checkIfCommandExists('node') & ('npm')"]
    NPMpack["spawn('npm pack') in os.tmpdir()"]
    Extract["tar.extract() with strip: 1"]
    Replace["Replacer.replace() via fast-glob"]
    Install["spawn('npm install')"]
    Finalize["fs.rename() & package.json version reset"]
    MOTD["Print Styled MOTD"]
    
    Start --> ArgPrompt
    ArgPrompt --> CheckEnv
    CheckEnv --> NPMpack
    NPMpack --> Extract
    Extract --> Replace
    Replace --> Install
    Install --> Finalize
    Finalize --> MOTD
```

**Sources:** [src/subcommands/create.ts:196-393]()

### Validation and Requirements Checking

**Project Name Validation:**
- Checked against `illegalPaths`: `[".", ".."]` [src/subcommands/create.ts:22]().
- Checked for `illegalPathChars`: `/`, `\`, `:`, `*`, `?`, `"`, `<`, `>`, `|` [src/subcommands/create.ts:21]().
- Verified that path doesn't already exist via `existsSync(projectName)` [src/subcommands/create.ts:250-254]().

**Command Availability:**
- `checkIfCommandExists()` verifies `node --version` and `npm --version` [src/subcommands/create.ts:24-34]().
- Both commands are required for scaffold extraction and dependency installation [src/subcommands/create.ts:256-260]().

**Sources:** [src/subcommands/create.ts:21-34](), [src/subcommands/create.ts:250-260]()

---

## Template Processing System

### Replacer Class

The `Replacer` class manages template variable substitution [src/subcommands/create.ts:180-194]().

- `addReplace(from, to)`: Registers a string replacement pair [src/subcommands/create.ts:185-187]().
- `replace(text)`: Iteratively applies all registered replacements using `text.replaceAll(from, to)` [src/subcommands/create.ts:188-193]().

### Template Argument Resolution

1. **Find Project Name**: Identifies the argument where `arg.isProjectName === true` [src/subcommands/create.ts:198-203]().
2. **Sequential Prompting**: Iterates through `scaffold.args` [src/subcommands/create.ts:209]().
3. **Default Value Processing**: Applies existing replacements to the `default` value before prompting [src/subcommands/create.ts:211]().
4. **User Input**: Uses `promptInput()` from `@inquirer/prompts` [src/subcommands/create.ts:213]().
5. **Replacement Registration**: Registers the user's value for every string in `arg.replaceFrom` [src/subcommands/create.ts:225-227]().

**Sources:** [src/subcommands/create.ts:180-231]()

### File Content Replacement

After extraction, the CLI globs all files in the new project directory using `fast-glob` [src/subcommands/create.ts:309]().

- **Pattern**: `['./${projectName}/**/*', '!./${projectName}/node_modules/**/*']` [src/subcommands/create.ts:310]().
- **Process**: Reads each file as UTF-8, applies `replacer.replace(content)`, and writes it back [src/subcommands/create.ts:316-320]().
- **Progress**: Displays a `ProgressBar` while processing files [src/subcommands/create.ts:312-323]().

**Sources:** [src/subcommands/create.ts:309-323](), [src/ProgressBar.ts:1-20]()

---

## Package Download and Extraction

### NPM Pack Process

The CLI downloads the scaffold by running `npm pack @lmstudio/scaffold-{name}@latest` in the system's temporary directory [src/subcommands/create.ts:262-282]().

- **Platform Handling**: Uses `npm.cmd` on Windows and `npm` on other platforms [src/subcommands/create.ts:271]().
- **Tar Extraction**: Uses the `tar` library to extract the resulting `.tgz` file [src/subcommands/create.ts:290-302]().
- **Strip Prefix**: Uses `strip: 1` to remove the default `package/` folder prefix inside the tarball [src/subcommands/create.ts:291]().
- **Bun Workaround**: Sets `__FAKE_PLATFORM__` to `__BUN_WORKAROUND__` on Windows to bypass specific Bun/Tar extraction issues [src/subcommands/create.ts:292-295]().

**Sources:** [src/subcommands/create.ts:262-305]()

---

## Finalization Steps

### Post-Installation Processing

1. **Dependency Installation**: Runs `npm install` with `stdio: "inherit"` to show output to the user [src/subcommands/create.ts:325-341]().
2. **Version Reset**: Updates `package.json` to set `version: "0.0.0"` [src/subcommands/create.ts:346-348]().
3. **Metadata Cleanup**: Deletes the `lms-scaffold.json` file if it exists [src/subcommands/create.ts:350]().
4. **File Renames**: Executes rename operations defined in `scaffold.renames`, applying template replacements to the paths [src/subcommands/create.ts:352-358]().

### Message of the Day (MOTD)

The `motd` field in the scaffold allows displaying instructions. Styling is applied based on the entry type [src/subcommands/create.ts:362-392]():
- `title`: Green underlined text [src/subcommands/create.ts:373]().
- `command`: Yellow text with indentation [src/subcommands/create.ts:379]().
- `hint`: Dimmed text [src/subcommands/create.ts:382]().
- `regular`: Standard output [src/subcommands/create.ts:376]().

Template variables and `<hl>` (highlight) tags are replaced before printing [src/subcommands/create.ts:366-370]().

**Sources:** [src/subcommands/create.ts:325-392]()

---

# Page: Publishing Artifacts

# Publishing Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/architectureStylizations.ts](src/architectureStylizations.ts)
- [src/ensureAuthenticated.ts](src/ensureAuthenticated.ts)
- [src/findProjectFolder.ts](src/findProjectFolder.ts)
- [src/lmstudioPaths.ts](src/lmstudioPaths.ts)
- [src/subcommands/push.ts](src/subcommands/push.ts)

</details>



This document covers the artifact publishing system, specifically the `lms push` command used to upload artifacts (models, plugins, and virtual models) to LM Studio Hub. Publishing involves manifest validation, file list preparation, authentication, and upload operations.

For information about creating new projects from templates, see [Project Creation](#6.1). For details on downloading artifacts and Hub authentication, see [Cloning and Authentication](#6.3).

---

## Overview

The `lms push` command uploads local artifacts to LM Studio Hub, making them available for download by other users. The publishing process validates project structure, generates required manifests, filters files based on ignore rules, and handles versioning through revision numbers.

**Sources:** [src/subcommands/push.ts:49-134]()

---

## Command Syntax and Options

```bash
lms push [options]
```

The command must be executed from within a project directory containing a `manifest.json` file, or from a subdirectory of such a project.

### Available Options

| Option | Description |
|--------|-------------|
| `--description <value>` | Overwrites the artifact description on Hub |
| `--overrides <value>` | JSON string for additional overrides. Parsed via `overridesParser`. |
| `--write-revision` | Writes the revision number back to manifest.json |
| `--private` | Marks new artifacts as private (only affects first publish) |
| `-y, --yes` | Auto-approves all prompts |
| `--base-url <url>` | Remote connection URL (inherited from client options) |
| `--log-level <level>` | Controls logging verbosity (inherited from logger options) |

**Sources:** [src/subcommands/push.ts:31-82]()

---

## Publishing Process Flow

```mermaid
sequenceDiagram
    participant User
    participant PushCommand as "push.ts action"
    participant Logger as "SimpleLogger"
    participant Client as "LMStudioClient"
    participant FileSystem as "File System"
    participant Hub as "LM Studio Hub"
    
    User->>PushCommand: "lms push [options]"
    PushCommand->>Logger: "createLogger(options)"
    PushCommand->>Client: "createClient(logger, options)"
    
    PushCommand->>FileSystem: "Check for model.yaml"
    alt model.yaml exists
        PushCommand->>PushCommand: "maybeGenerateManifestJson()"
        PushCommand->>FileSystem: "Read model.yaml"
        PushCommand->>FileSystem: "Parse virtualModelDefinition"
        PushCommand->>FileSystem: "Write manifest.json"
    end
    
    PushCommand->>FileSystem: "findProjectFolderOrExit()"
    FileSystem-->>PushCommand: "projectPath"
    
    PushCommand->>FileSystem: "Read manifest.json"
    FileSystem-->>PushCommand: "manifestContent"
    PushCommand->>PushCommand: "artifactManifestSchema.parse()"
    
    alt manifest.owner === 'local'
        PushCommand->>User: "Error: Set owner field"
        PushCommand->>User: "process.exit(1)"
    end
    
    PushCommand->>Client: "ensureAuthenticated()"
    Client->>Hub: "Verify authentication"
    Hub-->>Client: "Auth token"
    
    PushCommand->>Client: "repository.getLocalArtifactFileList()"
    Client-->>PushCommand: "LocalArtifactFileList"
    PushCommand->>Logger: "printFileList()"
    
    alt needsConfirmation && !yes
        PushCommand->>User: "askQuestion('Continue?')"
        User-->>PushCommand: "response"
        alt user declined
            PushCommand->>User: "process.exit(1)"
        end
    end
    
    PushCommand->>Client: "repository.pushArtifact()"
    Client->>Hub: "Upload artifact bundle"
    Hub-->>Client: "Upload progress"
    Client->>Logger: "onMessage callbacks"
    Hub-->>Client: "Success response"
    Client-->>PushCommand: "Complete"
    PushCommand-->>User: "Published successfully"
```

**Sources:** [src/subcommands/push.ts:84-132]()

---

## Project Discovery

Before publishing, the system locates the project root by searching for `manifest.json` in the current directory and ancestor directories using `recursiveFindAncestorFolderWithFile` [src/findProjectFolder.ts:9-36]().

```mermaid
graph TD
    Start["cwd()"]
    Check["Check for manifest.json"]
    Found["Return projectPath"]
    Parent["Move to parent directory"]
    Root["At root directory?"]
    Error["Error: No manifest.json"]
    Exit["process.exit(1)"]
    MaxDepth["Depth > 20?"]
    
    Start --> Check
    Check -->|"File exists"| Found
    Check -->|"Not found"| Root
    Root -->|"Yes"| Error
    Root -->|"No"| MaxDepth
    MaxDepth -->|"Yes"| Error
    MaxDepth -->|"No"| Parent
    Parent --> Check
    Error --> Exit
```

The `recursiveFindAncestorFolderWithFile` function searches up to 20 levels for a directory containing `manifest.json` [src/findProjectFolder.ts:16-33](). This allows developers to run `lms push` from subdirectories within their project.

**Sources:** [src/findProjectFolder.ts:9-53]()

---

## Manifest Generation from model.yaml

For virtual model projects, the system can automatically generate `manifest.json` from a `model.yaml` file via `maybeGenerateManifestJson` [src/subcommands/push.ts:161-167](). This simplifies development by allowing a more human-readable format for virtual model definitions.

### Virtual Model Definition Structure

```mermaid
classDiagram
    class VirtualModelDefinition {
        +string model
        +string|ConcreteModelBase[] base
        +string[] tags
    }
    
    class ConcreteModelBase {
        +string key
        +ModelDownloadSource[] sources
    }
    
    class ModelDownloadSource {
        +string type
        +string url
        +string format
    }
    
    class ModelManifest {
        +string type
        +string owner
        +string name
        +ArtifactDependency[] dependencies
        +string[] tags
    }
    
    class ArtifactDependency {
        +string type
        +string purpose
    }
    
    class ModelDependency {
        +string[] modelKeys
        +ModelDownloadSource[] sources
    }
    
    class ArtifactRefDependency {
        +string owner
        +string name
    }
    
    VirtualModelDefinition --> ConcreteModelBase
    ConcreteModelBase --> ModelDownloadSource
    VirtualModelDefinition ..> ModelManifest : "generates"
    ModelManifest --> ArtifactDependency
    ArtifactDependency <|-- ModelDependency
    ArtifactDependency <|-- ArtifactRefDependency
```

### Generation Process

The `generateManifestJsonFromModelYaml` function:

1. Reads and parses `model.yaml` using `virtualModelDefinitionSchema` [src/subcommands/push.ts:193-196]()
2. Extracts owner and name from the `model` field using `parseArtifactIdentifierToOwnerName` [src/subcommands/push.ts:199]()
3. Processes the `base` field to create dependencies:
   - If `base` is a string: Creates an artifact dependency (depends on another virtual model) [src/subcommands/push.ts:203-214]()
   - If `base` is an array: Creates a model dependency with concrete model sources [src/subcommands/push.ts:215-231]()
4. Constructs a `ModelManifest` object with type, owner, name, dependencies, and tags [src/subcommands/push.ts:233-240]()
5. Writes `manifest.json` to disk [src/subcommands/push.ts:241]()

**Sources:** [src/subcommands/push.ts:192-241]()

### Artifact Identifier Parsing

The system validates artifact identifiers using `parseArtifactIdentifierToOwnerName` [src/subcommands/push.ts:176-190](). It enforces naming conventions using `kebabCaseRegex` and `kebabCaseWithDotsRegex` [src/subcommands/push.ts:184-185]().

**Sources:** [src/subcommands/push.ts:11-12](), [src/subcommands/push.ts:176-190]()

---

## Manifest Validation

After loading the manifest, the system performs validation checks:

### Schema Validation

The manifest is parsed against `artifactManifestSchema` from `@lmstudio/lms-shared-types`, ensuring all required fields are present and correctly typed [src/subcommands/push.ts:100]().

**Sources:** [src/subcommands/push.ts:10-17](), [src/subcommands/push.ts:100]()

### Owner Validation

```typescript
if (manifest.owner === "local") {
  logger.error("This artifact was created without a username.");
  logger.error(
    "Please edit the manifest.json and set the owner field to your LM Studio Hub username.",
  );
  process.exit(1);
}
```

Projects created with owner set to `"local"` cannot be published. Users must update the owner field to their Hub username before publishing.

**Sources:** [src/subcommands/push.ts:104-110]()

---

## File List Preparation

The system determines which files to include in the artifact bundle using `client.repository.getLocalArtifactFileList`, which respects ignore files [src/subcommands/push.ts:114]().

### Ignore File Priority

```mermaid
graph LR
    Start["Scan project directory"]
    CheckLMS["Check for .lmsignore"]
    CheckGit["Check for .gitignore"]
    NoIgnore["No ignore file"]
    UseLMS["Use .lmsignore rules"]
    UseGit["Use .gitignore rules"]
    Default["Use default rules"]
    Result["LocalArtifactFileList"]
    
    Start --> CheckLMS
    CheckLMS -->|"Exists"| UseLMS
    CheckLMS -->|"Not found"| CheckGit
    CheckGit -->|"Exists"| UseGit
    CheckGit -->|"Not found"| NoIgnore
    NoIgnore --> Default
    UseLMS --> Result
    UseGit --> Result
    Default --> Result
```

### File List Output

The `printFileList` function displays:
- Each file's relative path [src/subcommands/push.ts:141]()
- File size in human-readable format (using `formatSizeBytes1000`) [src/subcommands/push.ts:141]()
- Which ignore file was used (`.lmsignore` or `.gitignore`) [src/subcommands/push.ts:144-145]()
- Helpful message if no ignore file exists [src/subcommands/push.ts:147-152]()

**Sources:** [src/subcommands/push.ts:136-155]()

---

## User Confirmation

For plugin-type artifacts, the system requires user confirmation before uploading (unless `--yes` flag is provided):

```typescript
const needsConfirmation = !yes && manifest.type === "plugin";

if (needsConfirmation) {
  if (!(await askQuestion("Continue?"))) {
    logger.info("Aborting push.");
    process.exit(1);
  }
}
```

This safety measure prevents accidental publication of plugin code that may have unintended behavior.

**Sources:** [src/subcommands/push.ts:102-122]()

---

## Upload Process

The actual upload is delegated to `client.repository.pushArtifact` from the `@lmstudio/sdk` package [src/subcommands/push.ts:124-131]().

### Push Parameters

| Parameter | Purpose |
|-----------|---------|
| `path` | Project directory path containing manifest.json |
| `description` | Optional description override for Hub listing |
| `writeRevision` | If true, writes assigned revision number back to manifest.json |
| `makePrivate` | Marks artifact as private (only effective for new artifacts) |
| `overrides` | Additional metadata overrides as JSON object |
| `onMessage` | Callback function for progress messages |

**Sources:** [src/subcommands/push.ts:124-131]()

---

## Code Entity Map

```mermaid
graph TB
    subgraph "Command Registration"
        PushCommand["pushCommand (Command)"]
        Options["PushCommandOptions (type)"]
    end
    
    subgraph "Main Action Handler"
        ActionFunc["pushCommand.action()"]
        CreateLogger["createLogger()"]
        CreateClient["createClient()"]
    end
    
    subgraph "Validation & Generation"
        MaybeGen["maybeGenerateManifestJson()"]
        FindProject["findProjectFolderOrExit()"]
        ParseIdent["parseArtifactIdentifierToOwnerName()"]
        GenManifest["generateManifestJsonFromModelYaml()"]
    end
    
    subgraph "Display & Interaction"
        PrintFiles["printFileList()"]
        AskQ["askQuestion()"]
        EnsureAuth["ensureAuthenticated()"]
    end
    
    subgraph "Data Schemas"
        ArtifactSchema["artifactManifestSchema"]
        VirtualSchema["virtualModelDefinitionSchema"]
    end
    
    PushCommand --> ActionFunc
    ActionFunc --> CreateLogger
    ActionFunc --> CreateClient
    ActionFunc --> MaybeGen
    ActionFunc --> FindProject
    ActionFunc --> EnsureAuth
    ActionFunc --> PrintFiles
    ActionFunc --> PushArtifact["client.repository.pushArtifact()"]
    
    MaybeGen --> GenManifest
    GenManifest --> VirtualSchema
    GenManifest --> ParseIdent
    GenManifest --> ArtifactSchema
```

**Sources:** [src/subcommands/push.ts:49-132](), [src/findProjectFolder.ts:42-53]()

---

## Authentication Flow

Before uploading, the system ensures Hub authentication via `ensureAuthenticated` [src/ensureAuthenticated.ts:9-57]().

```mermaid
sequenceDiagram
    participant Push as "push.ts"
    participant Ensure as "ensureAuthenticated()"
    participant Client as "LMStudioClient"
    participant Hub as "LM Studio Hub"
    
    Push->>Ensure: "ensureAuthenticated(client, logger, {yes})"
    Ensure->>Client: "repository.getAuthenticationStatus()"
    
    alt Status is loggedInUser
        Ensure-->>Push: "Return"
    else Status is computeDevice
        Ensure-->>Push: "Throw Error"
    else Needs Login
        Ensure->>Client: "repository.ensureAuthenticated()"
        Client->>User: "Provide Code & URL"
        User->>Hub: "Authenticate"
        Hub-->>Client: "Token"
        Ensure-->>Push: "Return"
    end
```

If the `--yes` flag is used and the user is not authenticated, the command will reject with an error instead of prompting for login [src/ensureAuthenticated.ts:28-38]().

**Sources:** [src/ensureAuthenticated.ts:9-57](), [src/subcommands/push.ts:112]()

---

## Error Handling

The push command handles several error conditions:

| Condition | Action |
|-----------|--------|
| No manifest.json found | Exit with error message suggesting `lms create` [src/findProjectFolder.ts:45-51]() |
| owner === "local" | Exit with error instructing user to set owner field [src/subcommands/push.ts:105-109]() |
| Invalid JSON in --overrides | Throw `InvalidArgumentError` [src/subcommands/push.ts:35]() |
| Authentication failure | Reject via `ensureAuthenticated` flow [src/ensureAuthenticated.ts:29-38]() |
| User declines confirmation | Exit with "Aborting push." message [src/subcommands/push.ts:119-120]() |

**Sources:** [src/subcommands/push.ts:31-132](), [src/findProjectFolder.ts:42-53]()

---

# Page: Cloning and Authentication

# Cloning and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/authenticationStatusUtils.ts](src/authenticationStatusUtils.ts)
- [src/confirm.ts](src/confirm.ts)
- [src/handleDownloadWithProgressBar.ts](src/handleDownloadWithProgressBar.ts)
- [src/subcommands/clone.ts](src/subcommands/clone.ts)
- [src/subcommands/login.ts](src/subcommands/login.ts)
- [src/subcommands/logout.ts](src/subcommands/logout.ts)
- [src/subcommands/parseLmStudioArtifactUrl.test.ts](src/subcommands/parseLmStudioArtifactUrl.test.ts)
- [src/subcommands/parseLmStudioArtifactUrl.ts](src/subcommands/parseLmStudioArtifactUrl.ts)
- [src/subcommands/whoami.ts](src/subcommands/whoami.ts)

</details>



This document covers the Hub-related commands: `lms login`, `lms logout`, and `lms whoami` for managing authentication with LM Studio Hub, and `lms clone` for downloading artifacts. These commands enable access to the Hub's artifact registry, which distributes plugins, models, and virtual models within the LM Studio ecosystem.

For information about publishing artifacts to the Hub, see page 6.2.

## Authentication Management

The authentication system handles three primary identity types: unauthenticated users, logged-in users, and compute devices.

### Command Overview

| Command | Description | File |
|---------|-------------|------|
| `lms login` | Authenticate with LM Studio Hub | [src/subcommands/login.ts:25-27]() |
| `lms logout` | Terminate the current session and clear identity | [src/subcommands/logout.ts:10-12]() |
| `lms whoami` | Check current identity and connection status | [src/subcommands/whoami.ts:12-14]() |

### Identity Flow and Validation

The CLI enforces strict rules regarding identity transitions. For example, a user cannot log in as a compute device if they are already logged in as a user without first logging out.

**Authentication State Machine**

```mermaid
graph TD
    NONE["Type: 'none' (Logged Out)"]
    USER["Type: 'loggedInUser'"]
    COMPUTE["Type: 'computeDevice'"]

    NONE -- "lms login" --> USER
    NONE -- "lms login --as-compute-device" --> COMPUTE
    USER -- "lms logout" --> NONE
    COMPUTE -- "lms logout" --> NONE
    
    USER -- "lms login --as-compute-device" --> ERR1["Error: Cannot login as compute<br/>device while logged in as user"]
    COMPUTE -- "lms login" --> ERR2["Error: Cannot login while<br/>compute device"]
```

Sources: [src/subcommands/login.ts:107-166](), [src/authenticationStatusUtils.ts:37-54]()

### Authentication Methods

#### 1. Interactive Browser-based OAuth
By default, `lms login` triggers an interactive flow via `ensureAuthenticated`. It provides a code and a URL for the user to visit in their browser.

Sources: [src/subcommands/login.ts:167]()

#### 2. Pre-Authenticated Keys (CI/CD)
For automated environments, the `--with-pre-authenticated-keys` flag allows non-interactive login using a `keyId`, `publicKey`, and `privateKey`. This is executed via `client.repository.loginWithPreAuthenticatedKeys`.

Sources: [src/subcommands/login.ts:41-67](), [src/subcommands/login.ts:131-146]()

#### 3. Compute Device Token
Users can authenticate an instance as a "compute device" using a token generated from the LM Studio Hub dashboard via the `--as-compute-device <token>` flag. This calls `client.repository.loginAsComputeDevice`.

Sources: [src/subcommands/login.ts:34-39](), [src/subcommands/login.ts:107-129]()

## Cloning Artifacts (`lms clone`)

The `clone` command downloads artifacts (such as plugins or virtual models) from the Hub to a local directory.

### Identifier Parsing and Validation

Artifacts are identified by an `owner/name` string. The CLI performs strict validation using regex before initiating the download. It also supports parsing full `lmstudio.ai` URLs.

**Artifact Parsing Logic**

```mermaid
graph TD
    Input["'owner/name' string"] --> Split["split('/')"]
    Split --> Count{"Parts == 2?"}
    Count -- "No" --> Fail["InvalidArgumentError"]
    Count -- "Yes" --> Regex{"Validate Parts"}
    Regex -- "owner matches kebabCaseRegex" --> NameCheck
    Regex -- "owner fails" --> Fail
    NameCheck -- "name matches kebabCaseWithDotsRegex" --> Success["Parsed: {owner, name}"]
    NameCheck -- "name fails" --> Fail
```

Sources: [src/subcommands/clone.ts:11-27](), [src/subcommands/parseLmStudioArtifactUrl.ts:9-45]()

### Path Resolution

If no path is provided, the CLI defaults to creating a folder named after the artifact in the current working directory. The command will exit with an error if the target path already exists to prevent accidental overwrites.

Sources: [src/subcommands/clone.ts:52-72]()

### Download Execution

The download is handled by the SDK's `downloadArtifact` method. It includes a progress bar and a finalization phase. The CLI can also handle backgrounding downloads if interrupted by a SIGINT.

**Download and Interaction Flow**

```mermaid
sequenceDiagram
    participant CLI as "lms clone"
    participant SDK as "client.repository"
    participant PB as "ProgressBar"
    participant Prompt as "askQuestion (confirm.ts)"
    
    CLI->>SDK: "downloadArtifact({ owner, name, path, ... })"
    loop "Downloading"
        SDK->>CLI: "onProgress(update)"
        CLI->>PB: "updatePb(update)"
    end
    Note over CLI, SDK: User presses Ctrl+C (SIGINT)
    CLI->>Prompt: "Continue in background?"
    Prompt-->>CLI: "true/false"
    alt "User confirms background"
        CLI->>CLI: "process.exit(1)"
    else "User cancels"
        CLI->>SDK: "abortController.abort()"
    end
    SDK->>CLI: "onStartFinalizing()"
    CLI->>PB: "stop()"
    SDK-->>CLI: "Done"
```

Sources: [src/subcommands/clone.ts:73-89](), [src/handleDownloadWithProgressBar.ts:20-39](), [src/confirm.ts:63-66]()

## Utility Classes and Functions

### Authentication Utilities
The CLI uses several helper functions to normalize and format authentication data received from the backend.

*   `normalizeAuthenticationStatus`: Handles legacy status formats and ensures a consistent `AuthenticationStatus` type. [src/authenticationStatusUtils.ts:13-28]()
*   `formatAuthenticationStatusMessage`: Converts the status object into a human-readable string for `whoami` and `login --status`. [src/authenticationStatusUtils.ts:37-54]()
*   `makePrettyError` variants: Standardized error generators for common authentication conflicts (e.g., `makeCannotLoginWhileComputeDeviceError`). [src/authenticationStatusUtils.ts:56-100]()

### User Interaction
The CLI utilizes a `readline`-based interaction system for confirmations and choices.

*   `askQuestionWithChoices`: A generic prompt that handles `SIGINT` and validates user input against a list of allowed strings. [src/confirm.ts:11-61]()
*   `askQuestion`: A wrapper around `askQuestionWithChoices` specifically for Y/N prompts. [src/confirm.ts:63-66]()

### Download Progress Tracking
The `createDownloadPbUpdater` function bridges the SDK's `DownloadProgressUpdate` objects to the CLI's `ProgressBar` component.

Sources: [src/subcommands/clone.ts:74](), [src/handleDownloadWithProgressBar.ts:18]()

---

# Page: Plugin Development

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/dev/DenoPluginProcess.ts](src/subcommands/dev/DenoPluginProcess.ts)
- [src/subcommands/dev/NodePluginProcess.ts](src/subcommands/dev/NodePluginProcess.ts)
- [src/subcommands/dev/PluginProcess.ts](src/subcommands/dev/PluginProcess.ts)
- [src/subcommands/dev/index.ts](src/subcommands/dev/index.ts)

</details>



The `lms dev` command provides a local development environment for building, testing, and installing LM Studio plugins. It manages the lifecycle of plugin processes, handles hot-reloading by watching source files, and facilitates communication between the local development process and the LM Studio host.

## The `lms dev` Command

The `dev` command serves two primary purposes: starting a development server with hot-reload or installing a plugin locally into LM Studio [src/subcommands/dev/index.ts:26-48]().

### Command Options
| Option | Description |
| :--- | :--- |
| `-i, --install` | Installs the plugin to LM Studio instead of starting the dev server [src/subcommands/dev/index.ts:30-35](). |
| `-y, --yes` | Automatically approve all prompts. When used with `--install`, it overwrites the plugin without asking [src/subcommands/dev/index.ts:37-42](). |
| `--no-notify` | Suppresses the "Plugin started" notification in the LM Studio UI [src/subcommands/dev/index.ts:44-48](). |

### Execution Flow
When executed, the command identifies the project folder via `findProjectFolderOrExit`, parses the `manifest.json`, and validates it against the `pluginManifestSchema` [src/subcommands/dev/index.ts:59-69](). Depending on the `--install` flag, it either triggers `handleInstall` or `handleDevServer` [src/subcommands/dev/index.ts:71-76]().

Sources: [src/subcommands/dev/index.ts:26-77](), [src/subcommands/dev/index.ts:59-69]()

---

## Plugin Installation Workflow

The installation workflow (`lms dev --install`) registers a local project folder as a permanent plugin within LM Studio's internal repository.

### Installation Process
1.  **Identify Project**: Locates the `manifest.json` and project root [src/subcommands/dev/index.ts:59-60]().
2.  **Invoke SDK**: Calls `client.repository.installLocalPlugin({ path: projectPath })` [src/subcommands/dev/index.ts:86]().
3.  **Completion**: The plugin is now managed by LM Studio and will persist across restarts.

Sources: [src/subcommands/dev/index.ts:79-89]()

---

## Development Server Architecture

The development server uses a "Watcher-Process" pattern. A watcher monitors the filesystem for changes and triggers a restart of the plugin process whenever code is updated.

### Process Management Hierarchy

The following diagram illustrates how the `lms dev` command manages different runner types through the `PluginProcess` abstraction.

**Plugin Development Entity Map**

```mermaid
graph TD
    subgraph "CLI Entry"
        DEV["devCommand (index.ts)"]
    end

    subgraph "Process Management"
        PP["PluginProcess (Abstract)"]
        NPP["NodePluginProcess (NodePluginProcess.ts)"]
        DPP["DenoPluginProcess (DenoPluginProcess.ts)"]
    end

    subgraph "Watchers"
        NRW["NodePluginRunnerWatcher (lms-es-plugin-runner)"]
        DRW["DenoPluginRunnerWatcher (lms-es-plugin-runner)"]
    end

    DEV -- "startNodeDevServer" --> NRW
    DEV -- "startDenoDevServer" --> DRW
    DEV -- "new" --> NPP
    DEV -- "new" --> DPP

    NRW -- "updatedEvent.subscribe" --> NPP
    DRW -- "updatedEvent.subscribe" --> DPP

    NPP -- "extends" --> PP
    DPP -- "extends" --> PP

    PP -- "spawn()" --> BIN["UtilBinary (node/deno)"]
```

### Key Classes and Roles

| Class | Responsibility |
| :--- | :--- |
| `PluginProcess` | Abstract base class managing the lifecycle (`starting`, `running`, `restarting`, `stopped`) of the plugin child process [src/subcommands/dev/PluginProcess.ts:13-31](). |
| `NodePluginProcess` | Specialization for Node.js plugins. Executes `node --enable-source-maps .lmstudio/dev.js` [src/subcommands/dev/NodePluginProcess.ts:7-12](). |
| `DenoPluginProcess` | Specialization for Deno plugins. Handles Deno-specific arguments like `--allow-all` or sandbox configurations [src/subcommands/dev/DenoPluginProcess.ts:7-21](). |
| `NodePluginRunnerWatcher` | Uses `esbuild` to watch and rebuild the plugin project [src/subcommands/dev/index.ts:157](). |
| `DenoPluginRunnerWatcher` | Watches Deno source files for changes [src/subcommands/dev/index.ts:175](). |

Sources: [src/subcommands/dev/PluginProcess.ts:13-31](), [src/subcommands/dev/NodePluginProcess.ts:7-12](), [src/subcommands/dev/DenoPluginProcess.ts:7-21](), [src/subcommands/dev/index.ts:150-184]()

---

## Hot-Reload and Lifecycle

The `PluginProcess.run()` method implements a state machine to handle restarts safely. When a file change is detected, the status moves to `restarting`, the current process is killed (using `SIGKILL`), and the plugin is unregistered from the host before a new process is spawned [src/subcommands/dev/PluginProcess.ts:110-139]().

### Lifecycle Sequence

```mermaid
sequenceDiagram
    participant W as Node/DenoWatcher
    participant PP as PluginProcess
    participant LMS as LM Studio Host
    participant CP as Child Process (node/deno)

    W->>PP: updatedEvent.subscribe(() => pluginProcess.run())
    Note over W, PP: File change detected
    PP->>LMS: client.plugins.registerDevelopmentPlugin({ manifest })
    LMS-->>PP: Returns clientIdentifier, clientPasskey, baseUrl
    PP->>CP: binary.spawn(args, { env })
    CP->>PP: stdout.on("data") / stderr.on("data")
    Note over W, PP: Another file change detected
    PP->>PP: Set status to "restarting"
    PP->>LMS: unregister()
    PP->>CP: kill("SIGKILL")
    CP-->>PP: on("exit")
    PP->>PP: startProcess() (Recursive restart)
```

### Environment Configuration
When the process starts, the CLI injects several environment variables required for the SDK inside the plugin to connect back to the host:
- `LMS_PLUGIN_CLIENT_IDENTIFIER`: Unique ID for the dev session [src/subcommands/dev/PluginProcess.ts:72]().
- `LMS_PLUGIN_CLIENT_PASSKEY`: Authentication token [src/subcommands/dev/PluginProcess.ts:73]().
- `LMS_PLUGIN_BASE_URL`: The URL of the LM Studio server [src/subcommands/dev/PluginProcess.ts:74]().
- `DENO_PERMISSION_BROKER_PATH`: (Deno only) Path for the sandbox permission broker [src/subcommands/dev/PluginProcess.ts:79]().

Sources: [src/subcommands/dev/PluginProcess.ts:57-85](), [src/subcommands/dev/PluginProcess.ts:110-139]()

---

## Runner Specifics

### Node.js / ECMAScript
For Node.js plugins, the CLI ensures `npm` dependencies are installed before starting. It checks for `node_modules` and, if missing, calls `client.repository.installPluginDependencies(path)` [src/subcommands/dev/index.ts:91-103](). It uses `esbuild` via `UtilBinary` to perform the build and watch tasks [src/subcommands/dev/index.ts:156-157]().

### Deno
Deno plugins support optional sandboxing. If `manifest.sandbox.enabled` is false or undefined, the CLI passes `--allow-all` [src/subcommands/dev/DenoPluginProcess.ts:12-14](). If sandboxing is enabled, the `--allow-all` flag is omitted, and the process relies on the `DENO_PERMISSION_BROKER_PATH` provided by LM Studio for granular permission management [src/subcommands/dev/PluginProcess.ts:76-81]().

Sources: [src/subcommands/dev/index.ts:91-103](), [src/subcommands/dev/DenoPluginProcess.ts:10-21](), [src/subcommands/dev/PluginProcess.ts:76-81]()

---

# Page: Logging and Diagnostics

# Logging and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/logLevel.ts](src/logLevel.ts)
- [src/subcommands/log.ts](src/subcommands/log.ts)
- [src/subcommands/status.ts](src/subcommands/status.ts)

</details>



The logging and diagnostics system provides comprehensive visibility into both CLI operations and LM Studio backend behavior. The system has two primary components: CLI internal logging controlled by `SimpleLogger`, and backend log streaming through the Diagnostics API. Additionally, the system provides system status monitoring for checking server health and loaded models.

This page provides an overview of the logging architecture. For detailed information on specific commands, see [Log Streaming](#7.1) and [System Status](#7.2).

## System Architecture

The logging system has three distinct layers that serve different purposes:

### Logging System Architecture

```mermaid
graph TB
    subgraph "CLI Internal Logging"
        CLILogger["SimpleLogger"]
        LogLevelArgs["LogLevelArgs interface"]
        createLogger["createLogger()"]
        LogLevelMap["LogLevelMap"]
    end
    
    subgraph "Backend Log Sources"
        ModelLogs["Model Logs<br/>llm.prediction.input<br/>llm.prediction.output"]
        ServerLogs["Server Logs<br/>server.log events"]
        RuntimeLogs["Runtime Logs<br/>runtime.log events"]
    end
    
    subgraph "Diagnostics API"
        DiagnosticsAPI["client.diagnostics"]
        unstable_streamLogs["unstable_streamLogs()"]
        DiagnosticsLogEvent["DiagnosticsLogEvent"]
    end
    
    subgraph "Output Channels"
        Stderr["process.stderr<br/>CLI diagnostics"]
        Stdout["process.stdout<br/>Command output"]
    end
    
    LogLevelArgs --> createLogger
    createLogger --> CLILogger
    CLILogger --> Stderr
    
    ModelLogs --> DiagnosticsAPI
    ServerLogs --> DiagnosticsAPI
    RuntimeLogs --> DiagnosticsAPI
    
    DiagnosticsAPI --> unstable_streamLogs
    unstable_streamLogs --> DiagnosticsLogEvent
    DiagnosticsLogEvent --> Stderr
    DiagnosticsLogEvent --> Stdout
```

**Sources:** [src/logLevel.ts:1-105](), [src/subcommands/log.ts:1-183]()

## CLI Internal Logging

The CLI maintains its own internal logging system for diagnostic messages about CLI operations. This is separate from backend log streaming and is controlled through log level arguments.

### Log Level Configuration

The `addLogLevelOptions` function [src/logLevel.ts:17-32]() adds three mutually-exclusive options to commands:

| Option | Description |
|--------|-------------|
| `--log-level <level>` | Explicit level: `debug`, `info`, `warn`, `error`, or `none` |
| `--verbose` | Shorthand for `--log-level debug` |
| `--quiet` | Shorthand for `--log-level none` |

The `getLogLevelMap` function [src/logLevel.ts:47-83]() enforces mutual exclusion and converts these arguments into a `LogLevelMap` object with boolean flags for each level. If multiple conflicting options are specified, the function throws a `makePrettyError` [src/logLevel.ts:63-69]().

**Sources:** [src/logLevel.ts:17-32](), [src/logLevel.ts:47-83]()

### Logger Creation

The `createLogger` function [src/logLevel.ts:85-105]() creates a `SimpleLogger` instance that writes to `process.stderr`. All CLI diagnostic messages go through stderr, leaving stdout clean for command output (e.g., JSON data, model lists).

#### Logger Configuration Flow

```mermaid
flowchart TD
    LogLevelArgs["LogLevelArgs"] --> getLogLevelMap["getLogLevelMap()"]
    getLogLevelMap --> LogLevelMap["LogLevelMap<br/>{debug, info, warn, error}"]
    
    LogLevelMap --> consoleObj["Console object mapping"]
    consoleObj --> debugFn["debug: console.debug or noop"]
    consoleObj --> infoFn["info: console.info or noop"]
    consoleObj --> warnFn["warn: console.warn or noop"]
    consoleObj --> errorFn["error: console.error or noop"]
    
    Console["new Console({stdout: stderr, stderr})"] --> consoleObj
    
    consoleObj --> SimpleLogger["new SimpleLogger"]
    LogLevelArgs --> infoPrefixConfig["infoPrefix config"]
    infoPrefixConfig --> SimpleLogger
```

The logger uses conditional prefix configuration:
- In verbose/debug mode: Uses default "I" prefix for info messages [src/logLevel.ts:100-101]().
- In normal mode: Sets `infoPrefix: null` for cleaner output [src/logLevel.ts:102]().
- Error messages: Always prefixed with red "Error:" text [src/logLevel.ts:103]().

**Sources:** [src/logLevel.ts:85-105]()

## Backend Log Streaming

The `client.diagnostics.unstable_streamLogs` method [src/subcommands/log.ts:81]() provides access to real-time logs from the LM Studio backend. The stream emits `DiagnosticsLogEvent` objects containing log data from three sources: model operations, server activity, and runtime engine processes.

### Log Event Types

The backend generates three categories of log events [src/subcommands/log.ts:107-128]():

| Event Type | Description | Data Fields |
|------------|-------------|-------------|
| `llm.prediction.input` | Model input data before inference | `modelIdentifier`, `modelPath`, `input` |
| `llm.prediction.output` | Model output data after inference | `modelIdentifier`, `output`, `stats` (optional) |
| `server.log` | HTTP server activity logs | `content` |
| `runtime.log` | Runtime engine process logs | `engineName`, `engineVersion`, `engineType`, `level`, `message`, `modelIdentifier`, `pid` |

**Sources:** [src/subcommands/log.ts:3-7](), [src/subcommands/log.ts:130-177]()

### Event Stream Architecture

```mermaid
flowchart LR
    Backend["LM Studio Backend"] --> DiagnosticsAPI["client.diagnostics"]
    DiagnosticsAPI --> unstable_streamLogs["unstable_streamLogs(callback)"]
    
    unstable_streamLogs --> DiagnosticsLogEvent["DiagnosticsLogEvent"]
    DiagnosticsLogEvent --> timestamp["timestamp: number"]
    DiagnosticsLogEvent --> data["data: DiagnosticsLogEventData"]
    
    data --> ModelEventData["Model Events<br/>llm.prediction.*"]
    data --> ServerEventData["Server Events<br/>server.log"]
    data --> RuntimeEventData["Runtime Events<br/>runtime.log"]
```

The `unstable_streamLogs` method returns an unsubscribe function. The CLI handles `SIGINT` and `SIGTERM` signals [src/subcommands/log.ts:95-104]() to properly unsubscribe and dispose of the client before exiting.

**Sources:** [src/subcommands/log.ts:81-105]()

## Log Filtering and Formatting

The `lms log stream` command implements a filtering layer on top of the diagnostic stream, allowing users to focus on specific log sources and event types.

### Filter Logic

The `shouldShowLogEvent` function [src/subcommands/log.ts:107-128]() implements the filtering logic:

```mermaid
flowchart TD
    DiagnosticsLogEvent["DiagnosticsLogEvent"] --> sourceCheck{"source parameter"}
    
    sourceCheck -->|"model"| modelFilter["Filter by type"]
    modelFilter --> filterTypes{"filterTypes array"}
    filterTypes -->|"Not empty"| matchFilter["Match llm.prediction.{type}"]
    filterTypes -->|"Empty"| allPrediction["Match llm.prediction.*"]
    
    sourceCheck -->|"server"| serverFilter["Match server.log"]
    sourceCheck -->|"runtime"| runtimeFilter["Match runtime.log"]
```

For model logs, the `--filter` option accepts comma-separated values like `input` or `output` [src/subcommands/log.ts:67-77]().

**Sources:** [src/subcommands/log.ts:107-128](), [src/subcommands/log.ts:56-78]()

## System Status Monitoring

The `lms status` command [src/subcommands/status.ts:21]() provides a high-level overview of the current system state. It checks the health of the local server and retrieves lists of loaded and downloaded models.

### Status Check Flow

```mermaid
sequenceDiagram
    participant CLI as lms status
    participant Config as getServerConfig()
    participant Server as HTTP Server
    participant Client as LMStudioClient
    
    CLI->>Config: Get port/host
    Config-->>CLI: Return 127.0.0.1:1234
    CLI->>Server: checkHttpServer(port, host)
    Server-->>CLI: ON / OFF
    
    alt Server is ON
        CLI->>Client: createClient()
        CLI->>Client: llm.listLoaded()
        CLI->>Client: embedding.listLoaded()
        CLI->>Client: system.listDownloadedModels()
        Client-->>CLI: Model lists
        CLI->>CLI: Format & Print Status
    else Server is OFF
        CLI->>CLI: Suggest 'lms server start'
    end
```

The command retrieves loaded models from both `llm` and `embedding` namespaces [src/subcommands/status.ts:55-57]() and correlates them with downloaded models to display file sizes [src/subcommands/status.ts:64-68]().

**Sources:** [src/subcommands/status.ts:28-82]()

## Child Pages

- [Log Streaming](#7.1) — Detailed documentation of the `lms log stream` command, including source filtering (`model`, `server`, `runtime`) and the `--stats` flag.
- [System Status](#7.2) — Detailed documentation of the `lms status` command for checking server availability and model inventory.

---

# Page: Log Streaming

# Log Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/logLevel.ts](src/logLevel.ts)
- [src/subcommands/log.ts](src/subcommands/log.ts)

</details>



## Purpose and Scope

This document describes the `lms log stream` command, which provides real-time monitoring of log events from LM Studio operations. The command subscribes to a continuous event stream from the LM Studio backend and displays logs from three sources: model inference operations, HTTP server events, and runtime engine messages. Users can filter logs by source type and output format, enabling targeted diagnostics and debugging.

For information about static system status snapshots, see [System Status](#7.2). For information about the CLI's internal logging system, see [Configuration System](#3.3).

**Sources:** [src/subcommands/log.ts:1-183]()

---

## Command Overview

The log streaming functionality is implemented as a subcommand of the `log` command group. The command structure is defined using `Commander.js` in [src/subcommands/log.ts:21-34]() and exported as the `log` command at [src/subcommands/log.ts:179-182]().

```bash
lms log stream [options]
```

The command establishes a connection to the LM Studio backend's Diagnostics API and continuously receives `DiagnosticsLogEvent` objects. Events are filtered based on user-specified criteria and output in either JSON or formatted text.

**Command Registration:**

```mermaid
graph TB
    LogCommand["log Command<br/>(log.ts:179)"]
    StreamSubcommand["stream Subcommand<br/>(log.ts:21)"]
    Action["Action Handler<br/>(log.ts:36-105)"]
    
    LogCommand --> StreamSubcommand
    StreamSubcommand --> Action
    
    StreamSubcommand --> CreateClientOptions["addCreateClientOptions<br/>(log.ts:33)"]
    StreamSubcommand --> LogLevelOptions["addLogLevelOptions<br/>(log.ts:34)"]
    StreamSubcommand --> CommandOptions["Command-Specific Options<br/>(log.ts:24-31)"]
```

**Sources:** [src/subcommands/log.ts:21-34](), [src/subcommands/log.ts:179-182]()

---

## Log Sources

The command supports three distinct log sources, specified via the `-s, --source` option:

| Source | Description | Event Type(s) | Default |
|--------|-------------|---------------|---------|
| `model` | Model inference logs (inputs/outputs) | `llm.prediction.input`, `llm.prediction.output` | Yes |
| `server` | HTTP server event logs | `server.log` | No |
| `runtime` | Runtime engine process logs | `runtime.log` | No |

The source selection is enforced in [src/subcommands/log.ts:107-128]() within the `shouldShowLogEvent()` function, which filters incoming events based on their `data.type` field.

**Log Source Decision Flow:**

```mermaid
graph LR
    IncomingEvent["DiagnosticsLogEvent"]
    SourceCheck{"source option"}
    
    IncomingEvent --> SourceCheck
    
    SourceCheck -->|"model"| ModelFilter["Filter by filterTypes<br/>llm.prediction.input<br/>llm.prediction.output<br/>(log.ts:112-117)"]
    SourceCheck -->|"server"| ServerFilter["Match server.log<br/>(log.ts:119-121)"]
    SourceCheck -->|"runtime"| RuntimeFilter["Match runtime.log<br/>(log.ts:123-125)"]
    
    ModelFilter --> Output["Display Event"]
    ServerFilter --> Output
    RuntimeFilter --> Output
```

**Sources:** [src/subcommands/log.ts:27-30](), [src/subcommands/log.ts:107-128]()

---

## Command Options

### Core Options

The `stream` command accepts the following options:

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `--json` | boolean | Output events as JSON, one per line | `false` |
| `--stats` | boolean | Include prediction statistics (model source only) | `false` |
| `-s, --source <source>` | choice | Source of logs: `model`, `server`, or `runtime` | `model` |
| `--filter <filter>` | string | Filter for model source: `input`, `output` | `input,output` (all model) |

**Option Definitions:** [src/subcommands/log.ts:24-31]()

### Inherited Options

The command also inherits options from two option groups:

1. **Client Connection Options** (added via `addCreateClientOptions()` at [src/subcommands/log.ts:33]()):
   - Handles the creation of the `LMStudioClient` instance.

2. **Log Level Options** (added via `addLogLevelOptions()` at [src/subcommands/log.ts:34]()):
   - `--log-level <level>` - CLI internal log level (debug/info/warn/error/none)
   - `--verbose` - Enable verbose CLI logging
   - `--quiet` - Suppress CLI logging

**Sources:** [src/subcommands/log.ts:33-34](), [src/logLevel.ts:17-32]()

### Option Validation

The command performs validation to prevent invalid option combinations:

**Stats Validation:** [src/subcommands/log.ts:44-47]()
- `--stats` can only be used with `--source model`.
- Using `--stats` with `server` or `runtime` sources causes an error exit.

**Filter Validation:** [src/subcommands/log.ts:50-53]()
- `--filter` can only be used with `--source model`.
- Using `--filter` with `server` or `runtime` sources causes an error exit.

**Filter Parsing:** [src/subcommands/log.ts:56-78]()
- If `source` is `model` and no filter is provided, it defaults to both `["input", "output"]`.
- Empty filter strings are rejected.
- Filter values must be `input`, `output`, or both (comma-separated).
- Invalid filter values cause an error exit.

**Sources:** [src/subcommands/log.ts:44-78]()

---

## Log Event Types

Log events are represented by the `DiagnosticsLogEvent` type [src/subcommands/log.ts:4](). Each event contains a `timestamp` and a `data` field with a type-specific structure.

### Model Prediction Events

**Type:** `llm.prediction.input`

Emitted when a model receives input for inference.

**Fields:**
- `modelIdentifier` - Identifier of the loaded model instance.
- `modelPath` - File path to the model on disk.
- `input` - The input text sent to the model.

**Output Handler:** [src/subcommands/log.ts:159-163]()

---

**Type:** `llm.prediction.output`

Emitted when a model produces output.

**Fields:**
- `modelIdentifier` - Identifier of the loaded model instance.
- `output` - The generated output text.
- `stats` (optional) - Prediction statistics object containing performance metrics.

**Output Handler:** [src/subcommands/log.ts:164-176]()

### Server Events

**Type:** `server.log`

Server-level log messages from the HTTP API server.

**Fields:**
- `content` - The log message text.

**Output Handler:** [src/subcommands/log.ts:131-134]()

### Runtime Events

**Type:** `runtime.log`

Runtime engine process logs, represented by the `DiagnosticsLogRuntimeEventData` type [src/subcommands/log.ts:6]().

**Fields:**
- `engineName` - Name of the runtime engine (e.g., "llama.cpp").
- `engineVersion` - Version of the runtime engine.
- `engineType` - Type descriptor for the engine.
- `level` - Log level (debug/info/warn/error).
- `message` - The log message.
- `modelIdentifier` (optional) - Associated model identifier.
- `pid` (optional) - Process ID of the runtime process.

**Output Handler:** [src/subcommands/log.ts:148-154]()

**Event Type Hierarchy:**

```mermaid
graph TB
    DiagnosticsLogEvent["DiagnosticsLogEvent<br/>(timestamp, data)"]
    
    DiagnosticsLogEvent --> ModelInput["llm.prediction.input<br/>modelIdentifier<br/>modelPath<br/>input"]
    DiagnosticsLogEvent --> ModelOutput["llm.prediction.output<br/>modelIdentifier<br/>output<br/>stats?"]
    DiagnosticsLogEvent --> ServerLog["server.log<br/>content"]
    DiagnosticsLogEvent --> RuntimeLog["runtime.log<br/>DiagnosticsLogRuntimeEventData"]
    
    RuntimeLog --> RuntimeFields["engineName<br/>engineVersion<br/>engineType<br/>level<br/>message<br/>modelIdentifier?<br/>pid?"]
```

**Sources:** [src/subcommands/log.ts:3-7](), [src/subcommands/log.ts:130-177]()

---

## Output Formats

### JSON Output

When `--json` is specified [src/subcommands/log.ts:24](), each event is serialized as a JSON object and printed on a single line [src/subcommands/log.ts:87-88](). This format is suitable for machine parsing.

### Formatted Text Output

Without `--json`, events are formatted for human readability using the `printFormattedLog()` function [src/subcommands/log.ts:130-146]().

**Server Logs:** [src/subcommands/log.ts:131-134]()
- Output directly as plain text from the `content` field.

**Runtime Logs:** [src/subcommands/log.ts:136-139]()
- Formatted with a header line containing the engine descriptor, version, type, and optional PID.
- Formatted via `printRuntimeLogEvent()` [src/subcommands/log.ts:148-154]().

**Model Logs:** [src/subcommands/log.ts:141-144]()
- Displays timestamp, type, and model identifier.
- Uses `chalk.green()` for syntax highlighting of values.
- If `--stats` is enabled, iterates through `data.stats` and prints key-value pairs [src/subcommands/log.ts:167-175]().

**Sources:** [src/subcommands/log.ts:130-177]()

---

## Event Stream Architecture

### Connection Establishment

The command creates a client connection using `createClient()` [src/subcommands/log.ts:40](). The client instance is not disposed immediately; instead, it is disposed when the process exits [src/subcommands/log.ts:38-40]().

### Subscription Flow

**Event Stream Subscription:**

```mermaid
sequenceDiagram
    participant CLI as "stream command<br/>(log.ts:36)"
    participant Client as "LMStudioClient"
    participant Diagnostics as "client.diagnostics"
    participant Backend as "LM Studio Backend"
    
    CLI->>Client: createClient(logger, options)
    CLI->>Diagnostics: unstable_streamLogs(callback)<br/>(log.ts:81)
    Diagnostics->>Backend: Subscribe to log stream
    
    loop Continuous Stream
        Backend->>Diagnostics: DiagnosticsLogEvent
        Diagnostics->>CLI: callback(log)
        CLI->>CLI: shouldShowLogEvent(log, source, filterTypes)<br/>(log.ts:83)
        
        alt Should display
            CLI->>CLI: json ? console.log(JSON) : printFormattedLog<br/>(log.ts:87-91)
            CLI->>StdOut: Output log
        end
    end
    
    Diagnostics-->>CLI: unsubscribe function
```

The `unstable_streamLogs()` method [src/subcommands/log.ts:81]() accepts a callback function that receives each `DiagnosticsLogEvent`. The method returns an `unsubscribe` function used during cleanup.

**Sources:** [src/subcommands/log.ts:36-105]()

---

## Signal Handling and Cleanup

The command registers signal handlers for graceful termination [src/subcommands/log.ts:95-104]():

### SIGINT/SIGTERM Handler

1. Call `unsubscribe()` to stop receiving events from the backend.
2. Dispose the client asynchronously with `client[Symbol.asyncDispose]()`.
3. Exit with code 0.

```mermaid
graph TB
    Signal["SIGINT or SIGTERM"]
    Unsubscribe["unsubscribe()<br/>(log.ts:96, 101)"]
    Dispose["await client[Symbol.asyncDispose]()<br/>(log.ts:97, 102)"]
    Exit["process.exit(0)<br/>(log.ts:98, 103)"]
    
    Signal --> Unsubscribe
    Unsubscribe --> Dispose
    Dispose --> Exit
```

**Sources:** [src/subcommands/log.ts:95-104]()

---

# Page: System Status

# System Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/status.ts](src/subcommands/status.ts)

</details>



## Purpose and Scope

This document describes the system status monitoring capabilities of the lms CLI, specifically the `lms status` command. This command provides a consolidated view of the LM Studio system's health, including HTTP server status and loaded model information. 

For monitoring real-time log events, see [Log Streaming](#7.1). For detailed server lifecycle management commands (`server start`, `server stop`, `server status`), see [Server Commands](#5.1).

**Sources:** [src/subcommands/status.ts:1-85]()

---

## Command Overview

The `lms status` command serves as the primary entry point for checking the overall health of a LM Studio installation. It aggregates information from multiple backend APIs to present a unified status view.

### Command Syntax

```bash
lms status [options]
```

### Available Options

| Option | Description |
|--------|-------------|
| `--host <address>` | Host address of LM Studio server (default: `127.0.0.1`) |
| `--port <port>` | Port number of LM Studio server (default: reads from server config or uses `1234`) |
| `--json` | Output status in JSON format to stdout |
| `--log-level <level>` | Control diagnostic output verbosity |
| `--verbose` | Enable verbose logging |
| `--quiet` | Suppress non-essential output |

**Sources:** [src/subcommands/status.ts:21-26]()

---

## Status Information Display

The status command displays different information depending on whether the server is running.

### When Server Is Running

When the HTTP server is active, the command displays:

1. **Server Status**: Indicates the server is `ON` (colored green via `chalk.green`) with the active port number. [src/subcommands/status.ts:49-51]()
2. **Loaded Models**: Lists all currently loaded models with their identifiers and sizes. [src/subcommands/status.ts:62-70]()
   - Includes both LLM models (from `client.llm.listLoaded()`). [src/subcommands/status.ts:56]()
   - Includes embedding models (from `client.embedding.listLoaded()`). [src/subcommands/status.ts:56]()
   - Shows model size in human-readable format when available using `formatSizeBytes1000`. [src/subcommands/status.ts:67]()

### When Server Is Stopped

When the HTTP server is not running, the command displays:

1. **Server Status**: Indicates the server is `OFF` (colored red via `chalk.red`). [src/subcommands/status.ts:74]()
2. **Helpful Message**: Suggests running `lms server start` to start the server. [src/subcommands/status.ts:76-79]()

### Example Output

**Server Running:**
```
Server: ON (port: 1234)

Loaded Models
  · my-model-v1 - 7.5 GB
  · embedding-model - 500 MB
```

**Server Stopped:**
```
Server:  OFF 

(i) To start the server, run the following command:

    lms server start
```

**Sources:** [src/subcommands/status.ts:47-81]()

---

## Command Execution Flow

The following diagram illustrates how the `lms status` command executes and gathers information:

**Logic Flow for statusCommand.action**
```mermaid
flowchart TD
    Start["statusCommand.action()"] --> ParseOptions["Parse options<br/>(host, port, logger)"]
    ParseOptions --> ResolveHost{"host provided?"}
    ResolveHost -->|No| DefaultHost["host = '127.0.0.1'"]
    ResolveHost -->|Yes| UseHost["Use provided host"]
    
    DefaultHost --> ResolvePort
    UseHost --> ResolvePort
    
    ResolvePort{"port provided?"}
    ResolvePort -->|No| CheckLocal{"host == '127.0.0.1'?"}
    ResolvePort -->|Yes| UsePort["Use provided port"]
    
    CheckLocal -->|Yes| GetConfig["getServerConfig(logger)"]
    CheckLocal -->|No| DefaultPort["port = DEFAULT_SERVER_PORT"]
    
    GetConfig --> ConfigPort["port = config.port || 1234"]
    
    ConfigPort --> CheckServer
    DefaultPort --> CheckServer
    UsePort --> CheckServer
    
    CheckServer["checkHttpServer(logger, port, host)"]
    CheckServer --> IsRunning{"running?"}
    
    IsRunning -->|No| DisplayOff["Display 'Server: OFF'<br/>Show start command"]
    IsRunning -->|Yes| DisplayOn["Display 'Server: ON'"]
    
    DisplayOn --> CreateClient["createClient(logger, options)"]
    CreateClient --> QueryLLM["client.llm.listLoaded()"]
    CreateClient --> QueryEmbed["client.embedding.listLoaded()"]
    CreateClient --> QueryDL["client.system.listDownloadedModels()"]
    
    QueryLLM --> MergeModels["Merge loaded models"]
    QueryEmbed --> MergeModels
    QueryDL --> GetSizes["Match sizes from<br/>downloaded models"]
    
    MergeModels --> GetSizes
    GetSizes --> FormatOutput["Format model list<br/>with identifiers & sizes"]
    
    FormatOutput --> OutputConsole["console.info(content)"]
    DisplayOff --> OutputConsole
    OutputConsole --> End["End"]
```

**Sources:** [src/subcommands/status.ts:28-82]()

---

## Data Sources and Backend Queries

The status command aggregates data from multiple backend API endpoints and local configuration files.

**Entity Mapping: CLI to Code Entities**
```mermaid
graph TB
    StatusCmd["lms status command"]
    
    subgraph "Server Detection Logic"
        CheckHTTP["checkHttpServer()"]
        ServerConfig["getServerConfig()"]
        ConfigFile["serverConfigPath<br/>(persisted JSON file)"]
    end
    
    subgraph "Backend API Space"
        SystemAPI["client.system"]
        LLMAPI["client.llm"]
        EmbedAPI["client.embedding"]
    end
    
    subgraph "Data Entities"
        ServerRunning["Server running state<br/>(boolean)"]
        ServerPort["Server port number"]
        LoadedLLMs["Loaded LLM models<br/>(array)"]
        LoadedEmbeds["Loaded embedding models<br/>(array)"]
        DownloadedModels["Downloaded models<br/>(with size metadata)"]
    end
    
    StatusCmd --> CheckHTTP
    StatusCmd --> ServerConfig
    ServerConfig --> ConfigFile
    
    CheckHTTP --> ServerRunning
    ServerConfig --> ServerPort
    
    StatusCmd --> SystemAPI
    StatusCmd --> LLMAPI
    StatusCmd --> EmbedAPI
    
    LLMAPI --> LoadedLLMs
    EmbedAPI --> LoadedEmbeds
    SystemAPI --> DownloadedModels
    
    LoadedLLMs --> FormatDisplay["Format display output"]
    LoadedEmbeds --> FormatDisplay
    DownloadedModels --> FormatDisplay
    ServerRunning --> FormatDisplay
    ServerPort --> FormatDisplay
```

**Sources:** [src/subcommands/status.ts:46-70](), [src/subcommands/server.ts:59-67](), [src/createClient.ts:5-8]()

---

## Server Status Detection

### HTTP Server Health Check

The command uses `checkHttpServer()` to determine if the server is running. This function attempts to connect to the configured port and host address. [src/subcommands/status.ts:46]()

**Process:**
1. Construct HTTP endpoint URL using resolved host and port.
2. Attempt HTTP connection to the server via `checkHttpServer`. [src/createClient.ts:6-7]()
3. Return `true` if connection succeeds, `false` otherwise.

### Server Configuration Resolution

The port resolution follows this priority order:

1. **CLI Flag**: `--port` option if provided. [src/subcommands/status.ts:30]()
2. **Server Config File**: Reads last used port from `serverConfigPath` via `getServerConfig`. [src/subcommands/status.ts:37](), [src/subcommands/server.ts:60]()
3. **Default Port**: Falls back to `DEFAULT_SERVER_PORT` (1234). [src/subcommands/status.ts:40]()

For localhost connections (`127.0.0.1`), the command reads the server configuration file to determine the last used port. This allows the status command to check the correct port even if the user hasn't specified one. [src/subcommands/status.ts:35-37]()

**Implementation Details:**

| Component | Description |
|-----------|-------------|
| `getServerConfig()` | Reads persisted server configuration from disk. [src/subcommands/server.ts:59-67]() |
| `serverConfigPath` | File path to persisted server configuration JSON. [src/subcommands/server.ts:60]() |
| `HttpServerConfig` | Interface defining `port` and `networkInterface` fields. [src/subcommands/server.ts:15-18]() |
| `DEFAULT_SERVER_PORT` | Constant value of `1234`. [src/createClient.ts:8]() |

**Sources:** [src/subcommands/status.ts:30-45](), [src/subcommands/server.ts:59-67](), [src/subcommands/server.ts:15-18]()

---

## Model Information Aggregation

When the server is running, the status command queries three separate backend APIs and merges their results.

### Query Process

**Sequence: Data Aggregation**
```mermaid
sequenceDiagram
    participant Cmd as status.action()
    participant Client as LMStudioClient
    participant LLM as client.llm
    participant Embed as client.embedding
    participant System as client.system
    
    Cmd->>Client: createClient(logger, options)
    Client-->>Cmd: client instance
    
    par Parallel Queries
        Cmd->>LLM: listLoaded()
        LLM-->>Cmd: LLM models array
    and
        Cmd->>Embed: listLoaded()
        Embed-->>Cmd: Embedding models array
    end
    
    Note over Cmd: Merge loaded models via .flat()
    
    Cmd->>System: listDownloadedModels()
    System-->>Cmd: Downloaded models with metadata
    
    Note over Cmd: Match sizes by model.path
    
    loop For each loaded model
        Cmd->>Cmd: Find sizeBytes from downloaded models
        Cmd->>Cmd: Format with formatSizeBytes1000()
        Cmd->>Cmd: Append to display content
    end
    
    Cmd->>Cmd: console.info(content)
```

**Sources:** [src/subcommands/status.ts:54-70]()

### Data Matching Logic

The command matches loaded models with downloaded models by file path to retrieve size information:

1. Query `client.llm.listLoaded()` and `client.embedding.listLoaded()` in parallel using `Promise.all`. [src/subcommands/status.ts:56]()
2. Flatten both arrays into a single `loadedModels` list. [src/subcommands/status.ts:57]()
3. Query `client.system.listDownloadedModels()` to get model metadata including sizes. [src/subcommands/status.ts:58]()
4. For each loaded model:
   - Find matching downloaded model using `path` field. [src/subcommands/status.ts:64]()
   - Extract `sizeBytes` if found.
   - Format using `formatSizeBytes1000()` utility. [src/subcommands/status.ts:67]()
   - Display as `identifier - size`. [src/subcommands/status.ts:69]()

**Sources:** [src/subcommands/status.ts:55-70](), [src/formatBytes.ts:11]()

---

## Relationship to Server Status Command

The CLI provides two distinct status commands with different scopes:

| Command | Scope | Information Displayed |
|---------|-------|----------------------|
| `lms status` | System-wide | Server status + loaded models |
| `lms server status` | Server-specific | Server running state + port |

### `lms server status` Command

This subcommand under the `server` command group provides focused server status information:

- **Purpose**: Check if HTTP server is running and on which port. [src/subcommands/server.ts:171]()
- **Output**: Running state (true/false) and port number. [src/subcommands/server.ts:198-203]()
- **JSON Support**: Can output structured JSON with `--json` flag. [src/subcommands/server.ts:173-177]()
- **Implementation**: Uses `checkHttpServer` and `getServerConfig` to determine state. [src/subcommands/server.ts:187-196]()

**Sources:** [src/subcommands/server.ts:169-205]()

---

## Implementation Architecture

### Type Definitions

```typescript
type StatusCommandOptions = OptionValues &
  CreateClientArgs &
  LogLevelArgs & {
    json?: boolean;
  };
```

The command options combine:
- `CreateClientArgs`: Host and port configuration.
- `LogLevelArgs`: Logging verbosity control.
- `json`: Optional JSON output flag.

**Sources:** [src/subcommands/status.ts:15-19]()

### Key Functions and Imports

| Import | Purpose |
|--------|---------|
| `createClient()` | Establishes connection to LM Studio backend. [src/createClient.ts:7]() |
| `checkHttpServer()` | Verifies HTTP server is reachable. [src/createClient.ts:6]() |
| `getServerConfig()` | Reads persisted server configuration. [src/subcommands/server.ts:59]() |
| `createLogger()` | Initializes logging system. [src/logLevel.ts:12]() |
| `formatSizeBytes1000()` | Formats byte counts in human-readable format. [src/formatBytes.ts:11]() |
| `chalk` | Terminal text styling and coloring. [src/subcommands/status.ts:3]() |

**Sources:** [src/subcommands/status.ts:1-13]()

---

## Error Handling and Edge Cases

### Server Configuration Not Found

If `getServerConfig()` fails (file doesn't exist or is corrupted):
- Command catches the error silently (logs to debug level). [src/subcommands/status.ts:39]()
- Falls back to `DEFAULT_SERVER_PORT` for status check. [src/subcommands/status.ts:40]()
- Does not exit with error, continues to check server.

### No Models Loaded

When server is running but no models are loaded:
- Displays "No Models Loaded" message. [src/subcommands/status.ts:60]()
- Does not show an error, as this is a valid state.

### Remote Connections

For non-localhost connections (where `host !== "127.0.0.1"`):
- Port defaults to `DEFAULT_SERVER_PORT` only. [src/subcommands/status.ts:43]()
- Does not attempt to read local server config file. [src/subcommands/status.ts:35]()
- Assumes remote server uses standard port unless explicitly specified via `--port`.

**Sources:** [src/subcommands/status.ts:30-45]()

---

# Page: Interactive Chat

# Interactive Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/chat/index.tsx](src/subcommands/chat/index.tsx)
- [src/subcommands/chat/react/Chat.tsx](src/subcommands/chat/react/Chat.tsx)

</details>



The `lms chat` command provides a rich, terminal-based interactive interface for conversing with Large Language Models (LLMs). It leverages a Terminal User Interface (TUI) built with React and Ink to provide features like streaming responses, slash commands, and real-time status indicators.

## Overview

The chat system is designed to handle both interactive TUI sessions and non-interactive single-prompt executions. When running interactively, it manages a stateful conversation, allowing users to switch models, adjust settings, and view prediction statistics without leaving the terminal environment.

### Core Workflow

1.  **Initialization**: The CLI parses options like `--system-prompt`, `--ttl`, and `--reasoning` [src/subcommands/chat/index.tsx:184-202]().
2.  **Model Resolution**: The system ensures a model is loaded. If no model is specified or loaded, it triggers an interactive selection and download flow [src/subcommands/chat/index.tsx:219-230]().
3.  **UI Rendering**: For interactive mode, it initializes the `ChatComponent` using the Ink reconciler [src/subcommands/chat/index.tsx:154-182]().
4.  **Prediction Loop**: User input is sent to the LLM via the SDK, and fragments are streamed back to the terminal [src/subcommands/chat/index.tsx:120-149]().

### System Architecture

The following diagram illustrates the relationship between the CLI command and the underlying TUI components.

**Chat System Architecture**
```mermaid
graph TD
  subgraph "CLI Layer"
    CMD["chatCommand (Commander.js)"]
    INDEX["src/subcommands/chat/index.tsx"]
  end

  subgraph "TUI Layer (React/Ink)"
    CC["ChatComponent (src/subcommands/chat/react/Chat.tsx)"]
    CI["ChatInput (src/subcommands/chat/react/ChatInput.tsx)"]
    CML["ChatMessagesList (src/subcommands/chat/react/ChatMessagesList.tsx)"]
    CS["ChatSuggestions (src/subcommands/chat/react/ChatSuggestions.tsx)"]
  end

  subgraph "Logic & SDK"
    GL["maybeGetLLM (src/subcommands/chat/getLLM.ts)"]
    EP["executePrediction (src/subcommands/chat/util.ts)"]
    SDK["@lmstudio/sdk (Chat / LLM)"]
  end

  CMD --> INDEX
  INDEX --> GL
  INDEX --> CC
  CC --> CI
  CC --> CML
  CC --> CS
  CC --> EP
  EP --> SDK
```
Sources: [src/subcommands/chat/index.tsx:154-182](), [src/subcommands/chat/react/Chat.tsx:8-11](), [src/subcommands/chat/index.tsx:128-134]()

---

## Chat Command and Model Selection

The entry point for the chat experience is the `lms chat` command. It handles the transition from a standard CLI argument environment to an interactive TUI or a piped non-interactive output.

Key responsibilities include:
*   **Model Selection**: If a model is not provided as an argument, `maybeGetLLM` searches for loaded models or prompts the user to select one from the catalog [src/subcommands/chat/index.tsx:219-230]().
*   **Context Setup**: Initializing the `Chat` object and applying system prompts [src/subcommands/chat/index.tsx:238-243]().
*   **Reasoning Modes**: Support for different reasoning configurations (e.g., `auto`, `think`, `no_think`) via the `--reasoning` flag [src/subcommands/chat/index.tsx:196-200]().
*   **Non-Interactive Mode**: If a `--prompt` is provided or data is piped via `stdin`, the CLI executes a single prediction via `handleNonInteractiveChat` and exits [src/subcommands/chat/index.tsx:120-149]().

For details, see [Chat Command and Model Selection](#8.1).

**Model Selection Flow**
```mermaid
flowchart TD
  START["lms chat [model]"] --> CHECK_ARG{Model Arg?}
  CHECK_ARG -- Yes --> LOAD["maybeGetLLM (getLLM.ts)"]
  CHECK_ARG -- No --> CHECK_LOADED{Any Loaded?}
  CHECK_LOADED -- Yes --> USE_LOADED["client.llm.get()"]
  CHECK_LOADED -- No --> FETCH_CATALOG["getCachedModelCatalogOrFetch"]
  FETCH_CATALOG --> SELECT["createModelDisplayOptions"]
  SELECT --> DOWNLOAD["useDownloadCommand"]
  DOWNLOAD --> LOAD
  LOAD --> READY["startInteractiveChat"]
  USE_LOADED --> READY
```
Sources: [src/subcommands/chat/index.tsx:45-75](), [src/subcommands/chat/index.tsx:77-114](), [src/subcommands/chat/index.tsx:219-230]()

---

## Chat TUI Components

The interactive interface is built using `ink`, which allows React components to render as terminal frames. This architecture enables complex UI patterns like:
*   **Real-time Streaming**: Assistant responses are processed in fragments. The system uses `STREAMING_ASSISTANT_STATIC_BOUNDARIES` to freeze content into static chunks at natural breaks (like newlines or periods) to reduce re-render overhead [src/subcommands/chat/react/Chat.tsx:32-35]().
*   **Slash Commands**: A `SlashCommandHandler` manages internal commands like `/load`, `/unload`, and `/exit`. These are registered via `createSlashCommands` [src/subcommands/chat/react/Chat.tsx:161-189]().
*   **Input Management**: The `ChatUserInputState` manages segments, cursor offsets, and handles large pastes by substituting them with placeholders [src/subcommands/chat/react/Chat.tsx:49-53](), [src/subcommands/chat/react/Chat.tsx:22-24]().
*   **Layout Monitoring**: The `useLayoutOverflowMonitor` hook detects when the rendered content exceeds terminal height, allowing the UI to react to flicker or overflow conditions [src/subcommands/chat/react/Chat.tsx:127-134]().

For details, see [Chat TUI Components](#8.2).

### Component Breakdown

| Component | File | Responsibility |
| :--- | :--- | :--- |
| `ChatComponent` | `Chat.tsx` | Main state orchestrator, manages prediction lifecycle and signal aborts [src/subcommands/chat/react/Chat.tsx:55-66](). |
| `ChatInput` | `ChatInput.tsx` | Handles keyboard events, text entry, and command suggestions [src/subcommands/chat/react/Chat.tsx:8](). |
| `ChatMessagesList` | `ChatMessagesList.tsx` | Renders the history of user, assistant, log, and error messages [src/subcommands/chat/react/Chat.tsx:9](). |
| `ChatSuggestions` | `ChatSuggestions.tsx` | Displays the autocomplete menu for slash commands and model names [src/subcommands/chat/react/Chat.tsx:10](). |
| `SlashCommandHandler` | `SlashCommandHandler.ts` | Logic for parsing and executing terminal-specific commands [src/subcommands/chat/react/Chat.tsx:11](). |

Sources: [src/subcommands/chat/react/Chat.tsx:7-24](), [src/subcommands/chat/react/Chat.tsx:161-189]()

---

# Page: Chat Command and Model Selection

# Chat Command and Model Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/chat/catalogHelpers.ts](src/subcommands/chat/catalogHelpers.ts)
- [src/subcommands/chat/downloadHelpers.ts](src/subcommands/chat/downloadHelpers.ts)
- [src/subcommands/chat/getLLM.ts](src/subcommands/chat/getLLM.ts)
- [src/subcommands/chat/index.tsx](src/subcommands/chat/index.tsx)
- [src/subcommands/chat/react/ChatMessagesList.tsx](src/subcommands/chat/react/ChatMessagesList.tsx)

</details>



The `lms chat` command is the primary entry point for interactive terminal-based communication with Large Language Models (LLMs) via LM Studio. It provides a robust interface that supports both one-off prompt execution and a persistent, stateful terminal user interface (TUI) built with React and Ink.

## Command Entry Point

The `chat` command is registered using `Commander.js` and supports several configuration options, including system prompts, prediction statistics, reasoning modes, and Time-To-Live (TTL) settings for loaded models.

### Execution Flow
1.  **Client Initialization**: Establishes a connection to the LM Studio daemon using `createClient` [[src/subcommands/chat/index.tsx:209]]().
2.  **Input Resolution**: Checks if input is provided via the `--prompt` flag or piped through `stdin` [[src/subcommands/chat/index.tsx:213-220]]().
3.  **Model Acquisition**: Invokes `maybeGetLLM` to resolve which model to use for the session [[src/subcommands/chat/index.tsx:243]]().
4.  **Mode Selection**: 
    *   If a prompt is provided, it executes `handleNonInteractiveChat` [[src/subcommands/chat/index.tsx:120-149]]().
    *   Otherwise, it enters the interactive TUI via `startInteractiveChat` [[src/subcommands/chat/index.tsx:154-182]]().

### Configuration Options
| Option | Description | Default |
| :--- | :--- | :--- |
| `[model]` | Positional argument for the model identifier. | None |
| `-p, --prompt` | Single prompt execution. Quits after response. | None |
| `-s, --system-prompt` | Overrides the default assistant persona. | "You are an AI assistant..." [[src/subcommands/chat/index.tsx:39-40]]() |
| `--ttl` | Seconds to keep model in memory after session ends. | 3600 [[src/subcommands/chat/index.tsx:194]]() |
| `--reasoning` | Reasoning mode for the session (`auto`, `none`, etc.). | `auto` [[src/subcommands/chat/index.tsx:199]]() |
| `--stats` | Display tokens/sec and timing data. | False |

**Sources:** `[src/subcommands/chat/index.tsx:184-202]()`, `[src/subcommands/chat/index.tsx:39-40]()`

---

## Model Selection Flow

The selection logic in `maybeGetLLM` is designed to be "smart," attempting to minimize user friction by automatically loading existing models, attempting downloads for missing models, or offering a searchable catalog.

### Selection Hierarchy
1.  **Direct Request**: If a `modelName` is passed as an argument, the CLI attempts to load it immediately using `loadModelWithProgress` [[src/subcommands/chat/getLLM.ts:31]]().
2.  **Automatic Detection**: If no name is provided, the CLI queries the SDK for any currently loaded model via `client.llm.model()` [[src/subcommands/chat/getLLM.ts:34]]().
3.  **Automatic Download**: If a requested model is not found but follows the `owner/name` format, it attempts an automatic download via `downloadArtifact` [[src/subcommands/chat/getLLM.ts:52]]().
4.  **Fallback to Interactive Search**: If no model is active and the session is a TTY, the CLI presents an interactive search list containing downloaded models and entries from the remote model catalog [[src/subcommands/chat/getLLM.ts:132-150]]().

### Logic Diagram: Model Resolution
This diagram maps the natural language intent of "selecting a model" to the internal logic within `maybeGetLLM`.

```mermaid
graph TD
    START["lms chat [model]"] --> CHECK_ARG{"Is [model] provided?"}
    
    CHECK_ARG -- "Yes" --> LOAD_REQ["loadModelWithProgress(client, modelName, ...)"]
    LOAD_REQ -- "Success" --> RETURN_LLM["Return LLM Object"]
    LOAD_REQ -- "Fail (Not Found)" --> TTY_CHECK{"Is TTY?"}
    
    TTY_CHECK -- "No" --> EXIT_ERR["process.exit(1)"]
    TTY_CHECK -- "Yes" --> PARSE_KEY["getOwnerNameFromModelName(modelName)"]
    PARSE_KEY -- "Valid owner/name" --> ATTEMPT_DL["downloadArtifact(...)"]
    ATTEMPT_DL -- "Success" --> LOAD_REQ
    ATTEMPT_DL -- "Fail" --> INTERACTIVE_SEARCH["search (inquirer)"]
    
    CHECK_ARG -- "No" --> SDK_ACTIVE["client.llm.model()"]
    SDK_ACTIVE -- "Found" --> RETURN_LLM
    SDK_ACTIVE -- "Not Found" --> INTERACTIVE_SEARCH
    
    INTERACTIVE_SEARCH --> SELECT_MAP["createModelDisplayOptions(modelsMap)"]
    SELECT_MAP --> FINAL_LOAD["loadModelWithProgress(...)"]
    FINAL_LOAD --> RETURN_LLM
```
**Sources:** `[src/subcommands/chat/getLLM.ts:16-175]()`, `[src/subcommands/chat/index.tsx:77-114]()`

---

## Catalog Fetching and Preferences

The CLI can optionally fetch the LM Studio Hub model catalog to suggest models that are not yet downloaded.

*   **Preference Management**: The CLI stores the user's preference for fetching the catalog in `cliPref`. If unset, it prompts the user on first run [[src/subcommands/chat/index.tsx:50-64]]().
*   **Catalog Integration**: When `shouldFetchModelCatalog` is true, `maybeGetLLM` merges local results from `client.system.listDownloadedModels()` with remote results from `getCachedModelCatalogOrFetch()` [[src/subcommands/chat/getLLM.ts:91-127]]().
*   **UI Formatting**: Models in the selection list are formatted using `columnify`, showing the download status and minimum memory requirements via `formatSizeBytes1000` [[src/subcommands/chat/index.tsx:81-105]]().

**Sources:** `[src/subcommands/chat/index.tsx:45-75]()`, `[src/subcommands/chat/getLLM.ts:88-130]()`, `[src/subcommands/chat/catalogHelpers.ts:10-30]()`

---

## Model Loading and TTL

Loading a model is an asynchronous process tracked via a terminal progress indicator.

### Implementation Details
*   **Progress Tracking**: The `loadModelWithProgress` utility (called by `maybeGetLLM`) manages the visual feedback during the loading phase [[src/subcommands/chat/getLLM.ts:172]]().
*   **TTL (Time-To-Live)**: The `ttl` parameter (defaulting to 3600s) is passed to the loading function. This tells the LM Studio backend how long to keep the model in VRAM/RAM after the CLI client disconnects [[src/subcommands/chat/index.tsx:194]]().
*   **Reasoning Mode**: The `reasoningMode` (auto/none) is passed into the interactive `ChatComponent` or the non-interactive execution to handle specific model behaviors like thought blocks [[src/subcommands/chat/index.tsx:133-171]]().

### Entity Mapping: Chat Subsystem
This diagram associates the CLI entry points with the React/Ink UI and the underlying SDK client.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CMD["'lms chat' command"]
        TUI["Interactive Terminal UI"]
    end

    subgraph "Code Entity Space"
        CLI_ACT["chatCommand.action"]
        MGL["maybeGetLLM"]
        SIC["startInteractiveChat"]
        CC["ChatComponent (React/Ink)"]
        SDK_C["LMStudioClient"]
    end

    CMD --> CLI_ACT
    CLI_ACT --> MGL
    CLI_ACT --> SIC
    SIC --> CC
    MGL --> SDK_C
    CC --> SDK_C
```
**Sources:** `[src/subcommands/chat/index.tsx:154-182]()`, `[src/subcommands/chat/index.tsx:207-248]()`, `[src/subcommands/chat/getLLM.ts:16-23]()`

---

## Non-Interactive Prediction

When the `--prompt` flag is used, the CLI bypasses the TUI for a single-shot execution.

1.  **Prediction Management**: The `handleNonInteractiveChat` function calls `executePrediction` [[src/subcommands/chat/index.tsx:128]]().
2.  **Streaming**: Response fragments are streamed to `stdout` in real-time.
3.  **Statistics**: If the `--stats` flag is present, `displayVerboseStats` is called to print performance metrics (tokens per second, etc.) after the response completes [[src/subcommands/chat/index.tsx:136-138]]().

**Sources:** `[src/subcommands/chat/index.tsx:120-149]()`, `[src/subcommands/chat/util.ts:13-13]()`

---

# Page: Chat TUI Components

# Chat TUI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ProgressBar.ts](src/ProgressBar.ts)
- [src/Spinner.ts](src/Spinner.ts)
- [src/deviceNameLookup.ts](src/deviceNameLookup.ts)
- [src/subcommands/chat/react/Chat.tsx](src/subcommands/chat/react/Chat.tsx)
- [src/subcommands/chat/react/ChatInput.tsx](src/subcommands/chat/react/ChatInput.tsx)
- [src/subcommands/chat/react/ChatMessages.tsx](src/subcommands/chat/react/ChatMessages.tsx)
- [src/subcommands/chat/react/ChatSuggestions.tsx](src/subcommands/chat/react/ChatSuggestions.tsx)
- [src/subcommands/chat/react/InputPlaceholder.tsx](src/subcommands/chat/react/InputPlaceholder.tsx)
- [src/subcommands/chat/react/SlashCommandHandler.ts](src/subcommands/chat/react/SlashCommandHandler.ts)
- [src/subcommands/chat/react/Spinner.tsx](src/subcommands/chat/react/Spinner.tsx)
- [src/subcommands/chat/react/hooks.tsx](src/subcommands/chat/react/hooks.tsx)
- [src/subcommands/chat/react/inputReducer.ts](src/subcommands/chat/react/inputReducer.ts)
- [src/subcommands/chat/react/inputRenderer.tsx](src/subcommands/chat/react/inputRenderer.tsx)
- [src/subcommands/chat/react/slashCommands.ts](src/subcommands/chat/react/slashCommands.ts)
- [src/subcommands/chat/react/types.ts](src/subcommands/chat/react/types.ts)
- [src/subcommands/chat/reasoning.ts](src/subcommands/chat/reasoning.ts)

</details>



The `lms chat` interface is built using **React** and **Ink**, providing a terminal-based interactive UI that mimics a modern chat application. It supports real-time streaming, complex input handling (including large pastes), slash commands with autocomplete, and visual progress indicators for model loading and downloads.

## Architecture Overview

The UI follows a unidirectional data flow pattern. The `ChatComponent` serves as the central orchestrator, managing conversation state, input state, and coordinating with the `LMStudioClient` for inference and model management [src/subcommands/chat/react/Chat.tsx:55-66]().

### Data Flow and Component Hierarchy

The following diagram maps the high-level TUI concepts to their implementing classes and components.

**TUI Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Chat Interface"
        "Input Bar"
        "Command Autocomplete"
        "Progress Tracking"
        "Reasoning Display"
    end

    subgraph "Code Entity Space"
        "Chat Interface" --> "ChatComponent [src/subcommands/chat/react/Chat.tsx]"
        "Input Bar" --> "ChatInput [src/subcommands/chat/react/ChatInput.tsx]"
        "Command Autocomplete" --> "SlashCommandHandler [src/subcommands/chat/react/SlashCommandHandler.ts]"
        "Progress Tracking" --> "ProgressBar [src/ProgressBar.ts]"
        "Reasoning Display" --> "ChatMessage [src/subcommands/chat/react/ChatMessages.tsx]"
        
        "ChatComponent [src/subcommands/chat/react/Chat.tsx]" -- "manages" --> "InkChatMessage [src/subcommands/chat/react/types.ts]"
        "ChatInput [src/subcommands/chat/react/ChatInput.tsx]" -- "updates" --> "ChatUserInputState [src/subcommands/chat/react/types.ts]"
    end
```

**Sources:** [src/subcommands/chat/react/Chat.tsx:8-13](), [src/subcommands/chat/react/types.ts:6-76](), [src/ProgressBar.ts:4-12](), [src/subcommands/chat/react/ChatMessages.tsx:54-74]()

---

## Message Rendering and List Management

Messages are rendered using `ChatMessagesList`, which optimizes terminal performance by using Ink's `<Static>` component for completed messages [src/subcommands/chat/react/ChatMessagesList.tsx:12-37](). This prevents the terminal from re-rendering the entire chat history when new tokens are streamed.

### Message Types
The `InkChatMessage` type defines several variants:
- **`user`**: Displays user input, highlighting "large paste" segments in blue [src/subcommands/chat/react/ChatMessages.tsx:15-52]().
- **`assistant`**: Displays model responses, including reasoning tokens (rendered in gray) and standard response tokens [src/subcommands/chat/react/ChatMessages.tsx:54-74]().
- **`welcome`**: The initial splash screen showing available commands like `/model`, `/download`, and `/help` [src/subcommands/chat/react/ChatMessages.tsx:94-116]().
- **`log` / `error` / `help`**: Utility messages for system feedback and command descriptions [src/subcommands/chat/react/ChatMessages.tsx:75-93]().

### Streaming Optimization
To reduce reconciliation overhead during high-speed streaming, the `ChatComponent` freezes streaming content into static chunks at natural boundaries like newlines (min 200 chars) or periods (min 1000 chars) [src/subcommands/chat/react/Chat.tsx:32-35]().

**Sources:** [src/subcommands/chat/react/ChatMessagesList.tsx:12-37](), [src/subcommands/chat/react/ChatMessages.tsx:12-122](), [src/subcommands/chat/react/types.ts:6-37](), [src/subcommands/chat/react/Chat.tsx:31-35]()

---

## Input Handling and State

The `ChatInput` component handles raw terminal input via Ink's `useInput` hook [src/subcommands/chat/react/ChatInput.tsx:76](). It manages a complex `ChatUserInputState` that supports multi-segment buffers to handle large text efficiently.

### Input Segments
Input is stored as an array of `ChatInputSegment` objects [src/subcommands/chat/react/types.ts:61-69]():
1. **`text`**: Standard editable text.
2. **`largePaste`**: A read-only "chip" representing content larger than `LARGE_PASTE_THRESHOLD` (1000 characters). This prevents terminal lag by treating massive blocks as single navigable units [src/subcommands/chat/react/inputReducer.ts:8-31]().

### Reducer Logic
State updates (insertion, deletion, navigation) are handled by reducers in `inputReducer.ts`. These use **Immer** for immutability and include a `sanitizeChatUserInputState` function that:
- Merges consecutive text segments [src/subcommands/chat/react/inputReducer.ts:130-149]().
- Clamps cursor indices to valid bounds [src/subcommands/chat/react/inputReducer.ts:152-166]().
- Ensures a trailing text segment exists after a paste to allow continued typing [src/subcommands/chat/react/inputReducer.ts:17-18]().

**Sources:** [src/subcommands/chat/react/ChatInput.tsx:76-198](), [src/subcommands/chat/react/inputReducer.ts:33-175](), [src/subcommands/chat/react/inputRenderer.tsx:17-59]()

---

## Slash Commands and Suggestions

The TUI implements a command system managed by the `SlashCommandHandler` class [src/subcommands/chat/react/SlashCommandHandler.ts:35]().

### Command Execution Flow
```mermaid
sequenceDiagram
    participant UI as ChatInput [src/subcommands/chat/react/ChatInput.tsx]
    participant SH as SlashCommandHandler [src/subcommands/chat/react/SlashCommandHandler.ts]
    participant SC as SlashCommand [src/subcommands/chat/react/slashCommands.ts]
    participant SDK as LMStudioClient

    UI->>SH: execute(commandName, args)
    SH->>SC: handler(commandArguments, context)
    SC->>SDK: client.llm.model(modelKey, ...)
    SDK-->>SC: onProgress(progress)
    SC-->>UI: setModelLoadingProgress(progress)
```

### Autocomplete System
When a user types `/`, the `ChatInput` triggers suggestion logic:
1. `SlashCommandHandler.getSuggestions` filters registered commands [src/subcommands/chat/react/SlashCommandHandler.ts:86-120]().
2. **Contextual Suggestions**: Commands like `/model` provide custom builders that list downloaded models [src/subcommands/chat/react/slashCommands.ts:136-151]().
3. **Navigation**: Users use arrow keys to navigate the `ChatSuggestions` list and `Tab` or `Enter` to accept [src/subcommands/chat/react/ChatInput.tsx:98-119]().

**Sources:** [src/subcommands/chat/react/SlashCommandHandler.ts:34-150](), [src/subcommands/chat/react/slashCommands.ts:62-163](), [src/subcommands/chat/react/ChatInput.tsx:141-168]()

---

## Progress and Feedback

The TUI provides visual feedback for long-running operations using spinners and progress bars.

| Component | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| **`Spinner`** | General wait states | Uses `SPINNER_FRAMES` ("⠋", "⠙", etc.) and `setInterval` [src/Spinner.ts:1-13](). |
| **`ProgressBar`** | Quantitative progress | Renders block-based bars (`█`, `▉`, `▏`) for model loading and downloads [src/ProgressBar.ts:79-91](). |
| **`ChatInput` Overlays** | Contextual progress | Displays `modelLoadingProgress` and `promptProcessingProgress` directly in the input UI [src/subcommands/chat/react/ChatInput.tsx:47-50](). |

**Sources:** [src/Spinner.ts:1-68](), [src/ProgressBar.ts:4-93](), [src/subcommands/chat/react/ChatInput.tsx:42-66]()

---

# Page: Remote Instances and Daemon

# Remote Instances and Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/daemon/down.ts](src/subcommands/daemon/down.ts)
- [src/subcommands/daemon/index.ts](src/subcommands/daemon/index.ts)
- [src/subcommands/daemon/status.ts](src/subcommands/daemon/status.ts)
- [src/subcommands/link/enable.ts](src/subcommands/link/enable.ts)
- [src/subcommands/link/status.ts](src/subcommands/link/status.ts)

</details>



This section covers the management of the background processes that power LM Studio and the networking capabilities used to connect multiple instances across different devices. These operations are handled primarily through the `lms link` and `lms daemon` command groups.

The `lms` CLI interacts with a background process that can be either the full LM Studio graphical application or a headless background process known as `llmster` [src/subcommands/daemon/status.ts:37-38]().

### System Architecture Overview

The following diagram illustrates the relationship between the CLI commands, the `LmsClient`, and the background processes (`llmster` or LM Studio).

**Process and Connection Architecture**
```mermaid
graph TD
    subgraph "CLI Space"
        A["lms daemon [up/down]"] -- "Spawns/Kills" --> D["llmster Process"]
        B["lms link [enable/status]"] -- "RPC via LmsClient" --> C["LmsClient"]
    end

    subgraph "Background Space"
        D -- "Exposes" --> E["Local API Server"]
        F["LM Studio App"] -- "Exposes" --> E
        C -- "connects to" --> E["tryFindLocalAPIServer"]
    end

    subgraph "Remote Space"
        G["Remote Device A"] <.. "LM Link Protocol" ..> E
        H["Remote Device B"] <.. "LM Link Protocol" ..> E
    end

    style D stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [src/subcommands/daemon/status.ts:22-40](), [src/subcommands/link/enable.ts:20-23]()

---

## LM Link

LM Link is a networking feature that allows local LM Studio instances to discover and communicate with other instances on different devices. This enables remote model resolution and distributed inference across a peer-to-peer network.

The `lms link` command group manages the lifecycle and configuration of this connection:
- **Enable/Disable**: Toggles the LM Link service on the local device using `client.repository.lmLink.setDisabled` [src/subcommands/link/enable.ts:22]().
- **Status Monitoring**: Displays whether the device is `online`, `offline`, or encountering blocking issues like `notLoggedIn`, `noAccess`, or `badVersion` [src/subcommands/link/status.ts:8-13](), [src/subcommands/link/status.ts:79-106]().
- **Peer Discovery**: Lists other available devices (peers) and the specific model instances currently loaded on them by checking `deviceIdentifier` metadata [src/subcommands/link/status.ts:157-178]().

For details, see [LM Link](#9.1).

**Sources:** [src/subcommands/link/index.ts:8-16](), [src/subcommands/link/enable.ts:10-12](), [src/subcommands/link/status.ts:15-17](), [src/subcommands/link/status.ts:34-60]()

---

## Daemon Management

The `llmster` daemon is the headless version of the LM Studio backend. It allows users to run LLM services in the background without keeping the GUI application open.

The `lms daemon` command group provides administrative control over this process:
- **Lifecycle**: Commands to start (`up`) and stop (`down`) the background process. Stopping the daemon involves calling `client.system.requestShutdown()` if the process is identified as `isDaemon` [src/subcommands/daemon/down.ts:25-27]().
- **Updates**: A dedicated `update` command that handles upgrading the `llmster` binary [src/subcommands/daemon/update.ts:5]().
- **Inspection**: The `status` command uses `tryFindLocalAPIServer` to detect the backend and `client.system.getInfo()` to retrieve the PID and version [src/subcommands/daemon/status.ts:22-39]().

For details, see [Daemon Management](#9.2).

**Sources:** [src/subcommands/daemon/index.ts:7-13](), [src/subcommands/daemon/status.ts:11-14](), [src/subcommands/daemon/down.ts:8-10]()

---

### Entity Mapping: Command to Code

This diagram maps the natural language commands to the specific TypeScript files and the `LmsClient` repositories responsible for their execution.

**Command Entity Mapping**
```mermaid
classDiagram
    class lms_link {
        +enable.ts
        +status.ts
        +shared.ts
    }
    class lms_daemon {
        +up.ts
        +down.ts
        +status.ts
        +update.ts
    }
    class LmsClient {
        +repository.lmLink
        +system.getInfo()
        +system.requestShutdown()
        +llm.listLoaded()
    }

    lms_link ..> LmsClient : "calls lmLink.status()"
    lms_link ..> LmsClient : "calls lmLink.setDisabled()"
    lms_daemon ..> LmsClient : "calls system.getInfo()"
    lms_daemon ..> LmsClient : "calls system.requestShutdown()"
```
**Sources:** [src/subcommands/link/enable.ts:22-23](), [src/subcommands/link/status.ts:34-41](), [src/subcommands/daemon/status.ts:30-31](), [src/subcommands/daemon/down.ts:24-27]()

---

# Page: LM Link

# LM Link

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/link/disable.ts](src/subcommands/link/disable.ts)
- [src/subcommands/link/enable.ts](src/subcommands/link/enable.ts)
- [src/subcommands/link/index.ts](src/subcommands/link/index.ts)
- [src/subcommands/link/setDeviceName.ts](src/subcommands/link/setDeviceName.ts)
- [src/subcommands/link/setPreferredDevice.ts](src/subcommands/link/setPreferredDevice.ts)
- [src/subcommands/link/shared.ts](src/subcommands/link/shared.ts)
- [src/subcommands/link/status.ts](src/subcommands/link/status.ts)

</details>



The `lms link` command group allows users to manage **LM Link**, a feature that exposes a local LM Studio instance to remote clients and other devices within the same account. This enables cross-device model discovery and inference.

## Overview

LM Link functions by establishing a secure connection between the local `llmster` daemon (or LM Studio application) and the LM Studio cloud infrastructure. Once linked, devices can see each other's loaded models and route requests to specific peers.

The CLI provides commands to:
- Enable or disable the linking service.
- Monitor connection status and peer availability.
- Configure device-specific metadata like names.
- Define a "preferred device" for model resolution.

Sources: [src/subcommands/link/index.ts:8-15](), [src/subcommands/link/enable.ts:10-12]()

## Command Architecture

The `link` command group is structured as a sub-command of the main `lms` CLI, registered in the primary command hierarchy.

### Command Hierarchy

| Command | Description | File |
| :--- | :--- | :--- |
| `lms link enable` | Activates LM Link and attempts to connect to the network. | [src/subcommands/link/enable.ts:10-12]() |
| `lms link disable` | Deactivates LM Link and disconnects from the network. | [src/subcommands/link/disable.ts:7-9]() |
| `lms link status` | Displays connection state, device info, and connected peers. | [src/subcommands/link/status.ts:15-17]() |
| `lms link set-device-name` | Updates the human-readable name for the current device. | [src/subcommands/link/setDeviceName.ts:7-10]() |
| `lms link set-preferred-device` | Selects a specific device to prioritize for model loading. | [src/subcommands/link/setPreferredDevice.ts:18-21]() |

Sources: [src/subcommands/link/index.ts:1-16]()

## Connection Lifecycle and Logic

When enabling LM Link, the CLI interacts with the `client.repository.lmLink` namespace. The process involves checking for authentication, access permissions, and protocol version compatibility.

### Connection Data Flow

The following diagram illustrates the interaction between the CLI, the local repository, and the remote state via the LM Link status object.

**LM Link Connection Logic**
```mermaid
graph TD
    subgraph "CLI_Space_subcommands/link/enable.ts"
        ["enable.action()"]
        ["Polling_Loop_MAX_CONNECTION_WAIT_MS"]
        ["startLinkLoader()"]
    end

    subgraph "SDK_Code_Entity_Space"
        ["LmsClient"]
        ["client.repository.lmLink"]
        ["LmLinkStatus"]
    end

    ["enable.action()"] -->|1. setDisabled(false)| ["client.repository.lmLink"]
    ["enable.action()"] -->|2. status()| ["client.repository.lmLink"]
    ["client.repository.lmLink"] -.->|Returns| ["LmLinkStatus"]
    
    ["LmLinkStatus"] -->|Check_issues| AuthCheck{"is_notLoggedIn?"}
    AuthCheck -- "Yes" --> ExitAuth["Log: lms login"]
    AuthCheck -- "No" --> VerCheck{"is_badVersion?"}
    
    VerCheck -- "Yes" --> ExitVer["Log: Update llmster"]
    VerCheck -- "No" --> OnlineCheck{"is_online?"}
    
    OnlineCheck -- "No" --> ["startLinkLoader()"]
    ["startLinkLoader()"] --> ["Polling_Loop_MAX_CONNECTION_WAIT_MS"]
    ["Polling_Loop_MAX_CONNECTION_WAIT_MS"] -->|3. status()| ["client.repository.lmLink"]
    ["Polling_Loop_MAX_CONNECTION_WAIT_MS"] -->|Success| Online["Log: LM Link is now online"]
```
Sources: [src/subcommands/link/enable.ts:17-119](), [src/subcommands/link/shared.ts:24-38]()

### Connection Status States
The status of LM Link is tracked via the `client.repository.lmLink.status()` call. Key states include:
- `online`: Connected and ready.
- `offline`: Disconnected (often accompanied by a `reconnectInSeconds` value).
- `starting`: In the process of establishing a connection.
- `stopping`: Tearing down the connection.

Sources: [src/subcommands/link/status.ts:8-13](), [src/subcommands/link/status.ts:109-123]()

## Status and Peer Discovery

The `status` command provides a detailed view of the local device and its "peers" (other devices linked to the same account).

### Technical Implementation
The CLI fetches peer information and then correlates it with loaded models by comparing `deviceIdentifier` strings.

1.  **Peer Fetching**: Calls `client.repository.lmLink.status()` to get a list of `peers`. [src/subcommands/link/status.ts:34]()
2.  **Model Fetching**: Calls `client.llm.listLoaded()` and `client.embedding.listLoaded()`. [src/subcommands/link/status.ts:142-145]()
3.  **Correlation**: For each model, `model.getModelInfo()` is called to retrieve the `deviceIdentifier`. If it matches a peer's identifier, that model is listed under that peer. [src/subcommands/link/status.ts:147-165]()

### JSON Output Structure
When the `--json` flag is used, the CLI outputs a serialized version of the status including a `peers` array where each peer object is augmented with a `loadedModels` array containing model identifiers.

Sources: [src/subcommands/link/status.ts:32-68]()

## Device Configuration

### Device Naming
The local device name is updated using `client.repository.lmLink.updateDeviceName(name)`. This name is what other peers see in their `lms link status` output.

Sources: [src/subcommands/link/setDeviceName.ts:15-21]()

### Preferred Device Selection
The `set-preferred-device` command allows users to pin model resolution to a specific device. This is useful in multi-device setups where one machine (e.g., a powerful desktop) should handle inference requested from another machine (e.g., a laptop).

**Preferred Device Resolution**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ["User_selects_device_via_TUI"]
        ["Device_Identifier_e.g._macbook-pro-1"]
    end

    subgraph "Code_Entity_Space"
        ["promptForDeviceIdentifier()"]
        ["client.repository.lmLink"]
        ["setPreferredDevice(deviceIdentifier)"]
    end

    ["User_selects_device_via_TUI"] --> ["promptForDeviceIdentifier()"]
    ["promptForDeviceIdentifier()"] -->|Returns| ["Device_Identifier_e.g._macbook-pro-1"]
    ["Device_Identifier_e.g._macbook-pro-1"] --> ["setPreferredDevice(deviceIdentifier)"]
    ["setPreferredDevice(deviceIdentifier)"] -->|Executes_RPC| ["client.repository.lmLink"]
```
Sources: [src/subcommands/link/setPreferredDevice.ts:26-111](), [src/subcommands/link/setPreferredDevice.ts:118-163]()

## Handling Errors and Issues

The LM Link system reports specific "issues" that prevent connection. The CLI handles these in a priority order:

| Issue Key | Meaning | Resolution Path |
| :--- | :--- | :--- |
| `deviceDisabled` | Link is explicitly turned off. | Run `lms link enable`. |
| `notLoggedIn` | No active session with LM Studio Hub. | Run `lms login`. |
| `noAccess` | Account does not have Link permissions. | Visit the LM Link access URL. |
| `badVersion` | Protocol mismatch between client and server. | Update `llmster` or LM Studio. |

Sources: [src/subcommands/link/status.ts:71-106](), [src/subcommands/link/enable.ts:26-55]()

---

# Page: Daemon Management

# Daemon Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/daemon/down.ts](src/subcommands/daemon/down.ts)
- [src/subcommands/daemon/index.ts](src/subcommands/daemon/index.ts)
- [src/subcommands/daemon/shared.ts](src/subcommands/daemon/shared.ts)
- [src/subcommands/daemon/status.ts](src/subcommands/daemon/status.ts)
- [src/subcommands/daemon/up.ts](src/subcommands/daemon/up.ts)
- [src/subcommands/daemon/update.ts](src/subcommands/daemon/update.ts)

</details>



The `lms daemon` command group provides utilities for managing the lifecycle of the `llmster` background process. This process acts as the core service for LM Studio, handling model management, inference, and server operations when the graphical user interface is not active.

### Overview of Commands

The daemon subcommands are registered in [src/subcommands/daemon/index.ts:7-13]().

| Command | Description | File |
| :--- | :--- | :--- |
| `up` | Starts the daemon if it is not already running. | [src/subcommands/daemon/up.ts]() |
| `down` | Shuts down the running `llmster` daemon. | [src/subcommands/daemon/down.ts]() |
| `status` | Reports whether the daemon or LM Studio is running. | [src/subcommands/daemon/status.ts]() |
| `update` | Triggers a self-upgrade of the `llmster` binary. | [src/subcommands/daemon/update.ts]() |

---

### Daemon Status and Discovery

The CLI determines the daemon's state by attempting to locate a local API server. This is primarily handled via the `tryFindLocalAPIServer` function [src/subcommands/daemon/status.ts:22]().

**Status Logic Flow**
1. The CLI calls `tryFindLocalAPIServer` [src/subcommands/daemon/status.ts:22]().
2. If no server is found, it reports "not-running" [src/subcommands/daemon/status.ts:23-28]().
3. If a server is found, it initializes an `LmsClient` via `createClient` [src/subcommands/daemon/status.ts:30]().
4. It queries the system info using `client.system.getInfo()` [src/subcommands/daemon/status.ts:31]().
5. It distinguishes between a standalone `llmster` daemon and the full `LM Studio` application based on the `isDaemon` flag returned in the `daemonInfo` object [src/subcommands/daemon/status.ts:37-38]().

**Code Entity Mapping: Status Check**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Check if daemon is running"]
    B["Identify process type"]
  end

  subgraph "Code Entity Space"
    C["status.action"] -- "calls" --> D["tryFindLocalAPIServer"]
    D -- "returns null" --> E["'not-running'"]
    D -- "returns address" --> F["createClient"]
    F -- "calls" --> G["client.system.getInfo"]
    G -- "returns" --> H["DaemonInfo"]
    H -- "check" --> I["daemonInfo.isDaemon"]
  end

  A --> C
  B --> I
```
Sources: [src/subcommands/daemon/status.ts:18-41](), [src/subcommands/daemon/up.ts:22-24]()

---

### Lifecycle Management: Up and Down

#### Starting the Daemon (`up`)
The `up` command ensures the service is active. If the service is already running (either as `llmster` or `LM Studio`), it simply reports the existing PID and version [src/subcommands/daemon/up.ts:36-50](). If not running, the underlying client connection system automatically handles the bootstrapping of the daemon process when `createClient` is invoked [src/subcommands/daemon/up.ts:23]().

#### Stopping the Daemon (`down`)
The `down` command safely terminates the background process. It first checks if the process is running as a standalone daemon. If the process is detected as the full `LM Studio` GUI application (`isDaemon` is false), the CLI refuses to shut it down and instructs the user to exit the GUI manually [src/subcommands/daemon/down.ts:29-34]().

If it is a daemon, it calls `client.system.requestShutdown()` [src/subcommands/daemon/down.ts:27]().

Sources: [src/subcommands/daemon/up.ts:18-52](), [src/subcommands/daemon/down.ts:14-36]()

---

### Daemon Update Mechanism

The `update` command facilitates binary upgrades for the `llmster` daemon. It relies on a local configuration file to locate the current installation.

#### Installation Discovery
The CLI reads the `llmster-install-location.json` file located at `llmsterInstallLocationFilePath` [src/subcommands/daemon/shared.ts:18-20](). This file is parsed into `InstallLocationData` [src/subcommands/daemon/shared.ts:12-16](), providing the `executablePath` and the `workingDirectory` required to spawn the update process [src/subcommands/daemon/shared.ts:66-71]().

#### Platform-Specific Implementation
The update process differs significantly by platform:

*   **Linux Dependencies**: Before updating on Linux, the CLI executes `ldconfig -p` via `checkLinuxLibatomic` to verify the presence of `libatomic.so.1` [src/subcommands/daemon/update.ts:18-40](). If missing, it prompts the user to install `libatomic` via the system package manager (e.g., `apt-get` or `dnf`) [src/subcommands/daemon/update.ts:74-89]().
*   **Windows**: To avoid file-locking issues where `lms.exe` might be in use, the CLI prompts the user via `readline` [src/subcommands/daemon/update.ts:98-108]() and then spawns the updater in a new terminal window using `cmd.exe /c start` with the `detached: true` option [src/subcommands/daemon/update.ts:111-118]().
*   **macOS/Other**: The CLI spawns the executable directly using `child_process.spawn` with `stdio: "inherit"` to stream output to the current terminal [src/subcommands/daemon/update.ts:124-127]().

**Code Entity Mapping: Update Execution**
```mermaid
graph TD
  subgraph "Natural Language Space"
    U["Update Daemon"]
    L["Check Linux Libs"]
    W["Handle Windows Lock"]
  end

  subgraph "Code Entity Space"
    UC["updateDaemon.action"] -- "calls" --> RI["readInstallLocationOrExit"]
    RI -- "reads" --> Path["llmsterInstallLocationFilePath"]
    UC -- "calls" --> CL["checkLinuxLibatomic"]
    CL -- "runs" --> LD["spawnSync('ldconfig')"]
    UC -- "platform == win32" --> Win["spawn('cmd.exe', ['/c', 'start', ...])"]
    UC -- "else" --> Nix["spawn(executablePath, ['upgrade'])"]
  end

  U --> UC
  L --> CL
  W --> Win
```
Sources: [src/subcommands/daemon/update.ts:47-136](), [src/subcommands/daemon/shared.ts:18-71]()

### Update Options
The `update` command supports specific channels and verbosity:
- `--beta`: Appends `--beta` to the upgrade arguments [src/subcommands/daemon/update.ts:53-54]().
- `--channel <name>`: Appends `--channel=<name>` to the upgrade arguments [src/subcommands/daemon/update.ts:55-57]().
- `--verbose` / `--logLevel debug`: Appends `--verbose` to the upgrade arguments [src/subcommands/daemon/update.ts:58-60]().

Sources: [src/subcommands/daemon/update.ts:42-60]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/createClient.ts](src/createClient.ts)
- [src/index.ts](src/index.ts)
- [src/logLevel.ts](src/logLevel.ts)
- [src/subcommands/chat/react/types.ts](src/subcommands/chat/react/types.ts)
- [src/subcommands/chat/reasoning.ts](src/subcommands/chat/reasoning.ts)
- [src/subcommands/get.ts](src/subcommands/get.ts)
- [src/subcommands/list.ts](src/subcommands/list.ts)
- [src/subcommands/load.ts](src/subcommands/load.ts)
- [src/subcommands/log.ts](src/subcommands/log.ts)
- [src/subcommands/version.ts](src/subcommands/version.ts)
- [src/types/UserInputError.ts](src/types/UserInputError.ts)
- [src/types/refinedNumber.ts](src/types/refinedNumber.ts)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the `lms` CLI project.

## Core Concepts

### llmster
The background daemon process that manages the LM Studio local server lifecycle. The CLI interacts with `llmster` via `findOrStartLlmster` to ensure the local API is available before attempting to establish a client connection [src/createClient.ts:148-148](). It acts as the primary service orchestrator for local operations.

### LM Studio Client (LMStudioClient)
The primary class from the `@lmstudio/sdk` used to communicate with the LM Studio backend [src/createClient.ts:4-4](). The CLI initializes this client using either a privileged local passkey (`clientPasskey`) or a remote identifier [src/createClient.ts:109-145]().

### Model Key
A unique string identifier used to refer to a specific model artifact (e.g., `publisher/model-name`). It is the primary argument for commands like `lms load` [src/subcommands/load.ts:119-124]() and `lms get` [src/subcommands/get.ts:76-84]().

### Model Identifier
A user-defined or system-generated alias assigned to a *loaded* model instance in memory. While a `model-key` identifies the files on disk, the `identifier` identifies the active session/instance of that model in the runtime [src/subcommands/load.ts:62-62]().

### GPU Offload Ratio
A numeric value between `0` and `1` (or "off"/"max") that determines how much of the model's layers are processed on the GPU versus the CPU. This is parsed by the `gpuOptionParser` [src/subcommands/load.ts:30-45]().

---

## Technical Terms & Implementation

### Artifact Download Plan
A structured object generated by the `ArtifactDownloadPlanner` that describes the steps required to download a model, including specific file nodes and compatibility estimations [src/subcommands/get.ts:6-18]().

### Speculative Decoding
A performance optimization where a smaller "draft" model (or Draft MTP) predicts tokens that are then verified by the larger target model. Configuration options include `--speculative-draft-model` and `--speculative-draft-mtp` [src/subcommands/load.ts:164-193]().

### Privileged Client
A client connection established with a `clientPasskey`. This passkey is constructed by combining `lmsKey` (injected at build) and `lmsKey2` (read from `lmsKey2Path`) [src/createClient.ts:130-135](). Remote connections are restricted to non-privileged identifiers with random strings [src/createClient.ts:112-114]().

---

## Data Flow Diagrams

### Client Connection Flow
This diagram shows how the CLI transitions from a command-line invocation to an authenticated session with the backend.

**Diagram: CLI to Backend Connection Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs 'lms load'"]
    end

    subgraph "Code Entity Space"
        CMD["loadCommand (src/subcommands/load.ts)"]
        CC["createClient (src/createClient.ts)"]
        FSL["findOrStartLlmster (src/createClient.ts)"]
        LMSK["lmsKey2Path (src/lmstudioPaths.ts)"]
        SDK["LMStudioClient (@lmstudio/sdk)"]
    end

    User --> CMD
    CMD --> CC
    CC --> FSL
    FSL -- "If Local" --> LMSK
    LMSK -- "Read Passkey" --> SDK
    CC -- "Returns" --> SDK
```
**Sources:** [src/createClient.ts:146-164](), [src/subcommands/load.ts:116-116](), [src/createClient.ts:9-9]()

### Model Loading & Resource Estimation
This diagram maps the user's intent to load a model to the internal resource estimation and loading logic.

**Diagram: Intent to Model Loading Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LoadIntent["'Load this model with 50% GPU'"]
    end

    subgraph "Code Entity Space"
        LCO["LoadCommandOptions (src/subcommands/load.ts)"]
        GOP["gpuOptionParser (src/subcommands/load.ts)"]
        LLC["LLMLoadModelConfig (@lmstudio/sdk)"]
        LCMD["loadCommand.action (src/subcommands/load.ts)"]
        SDK_LLM["client.llm.load (src/subcommands/load.ts)"]
    end

    LoadIntent --> LCO
    LCO --> GOP
    GOP --> LLC
    LLC --> LCMD
    LCMD --> SDK_LLM
```
**Sources:** [src/subcommands/load.ts:30-65](), [src/subcommands/load.ts:116-153](), [src/subcommands/load.ts:246-260]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **TTL** | Time-To-Live: Seconds of inactivity before a model is automatically unloaded. | [src/subcommands/load.ts:156-161]() |
| **Context Length** | The number of tokens the model considers during text generation. | [src/subcommands/load.ts:137-143]() |
| **Variant** | A specific quantization or version of a base model (e.g., Q4_K_M vs Q8_0). | [src/subcommands/list.ts:34-41]() |
| **Reasoning Mode** | Configuration for "thinking" models, supporting `auto`, `on`, or `off`. | [src/subcommands/chat/reasoning.ts:1-7]() |
| **Refined Number** | A utility for parsing CLI arguments with specific constraints (integer, min, max). | [src/types/refinedNumber.ts:15-37]() |
| **SimpleLogger** | A standardized logging utility used across the CLI for consistent output. | [src/logLevel.ts:85-105]() |

**Sources:** [src/subcommands/load.ts:137-161](), [src/subcommands/list.ts:34-41](), [src/subcommands/chat/reasoning.ts:1-7](), [src/types/refinedNumber.ts:15-37](), [src/logLevel.ts:85-105]()