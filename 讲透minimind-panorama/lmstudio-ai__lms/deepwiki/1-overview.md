<!-- source: DeepWiki mcp.deepwiki.com · repo lmstudio-ai/lms · page 1 Overview · fetched 2026-11-26 -->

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

