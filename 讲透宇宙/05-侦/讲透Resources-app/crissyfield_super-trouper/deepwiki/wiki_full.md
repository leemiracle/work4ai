# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [internal/mcpserver/server.go](internal/mcpserver/server.go)

</details>



Super Trouper is an MCP (Model Context Protocol) server that exposes the capabilities of the Frida reverse engineering toolkit to coding agents. It acts as a bridge, allowing agents to interact with devices, processes, and applications, and to execute Frida instrumentation scripts. The server manages connections to local, USB, and remote devices, handles process sessions, and facilitates the loading, evaluation, and messaging with JavaScript instrumentation scripts. It also integrates with Frida CodeShare, enabling agents to discover and utilize community-contributed scripts.

This page provides a high-level overview of Super Trouper's architecture and its core components. For detailed information on specific aspects, refer to the linked child pages.

## High-Level Architecture

Super Trouper is structured into several layers, each responsible for a distinct set of functionalities. At its core, it leverages the Frida Core DevKit through CGO bindings to interact with target systems. This functionality is then exposed as MCP tools via an internal MCP server implementation.

The primary layers are:

*   **MCP Server Layer**: This layer (`internal/mcpserver`) manages the state of connected devices, active sessions, and loaded scripts. It registers and exposes various Frida functionalities as MCP tools, allowing coding agents to interact with them.
*   **Frida Binding Layer**: This layer (`internal/frida`) provides a Go wrapper around the Frida Core DevKit. It handles the low-level interactions with Frida, including device management, session creation, script compilation and execution, and memory operations.

The server is designed as a single Go binary, statically linked against Frida Core DevKit, eliminating external dependencies like Python or Node.js for its operation [README.md:27-28]().

### Architecture Diagram

```mermaid
graph TD
    subgraph "Coding Agent"
        A[MCP Client]
    end

    subgraph "Super Trouper"
        subgraph "MCP Server Layer (internal/mcpserver)"
            MCPServer[MCPServer]
            MCPServer -- "Manages state" --> DeviceState(Device State)
            MCPServer -- "Manages state" --> SessionState(Session State)
            MCPServer -- "Manages state" --> ScriptState(Script State)
            MCPServer -- "Manages state" --> PatternState(Pattern Project State)
            MCPServer -- "Exposes tools" --> ToolGroups(Tool Groups)
        end

        subgraph "Frida Binding Layer (internal/frida)"
            Manager[frida.Manager]
            Manager -- "Manages" --> DeviceWrapper(frida.Device)
            Manager -- "Manages" --> SessionWrapper(frida.Session)
            Manager -- "Manages" --> ScriptWrapper(frida.Script)
            Manager -- "Manages" --> Compiler(frida.Compiler)
            Manager -- "Manages" --> PatternCompiler(frida.PatternCompiler)
            Manager -- "Manages" --> Evaluator(frida.Evaluator)
            Manager -- "Uses" --> CGO_Utils(CGO Utilities)
        end

        subgraph "External Services"
            CodeShare[CodeShare.frida.re]
        end
    end

    A -- "MCP Commands" --> MCPServer
    MCPServer -- "Calls" --> Manager
    MCPServer -- "Calls" --> CodeShareClient(internal/codeshare.CodeShare)
    CodeShareClient -- "Queries" --> CodeShare
    Manager -- "Interacts with" --> FridaCoreDevKit(Frida Core DevKit)
    FridaCoreDevKit -- "Targets" --> TargetDevice(Target Device/Process)
```
Sources: [README.md:13-15](), [internal/mcpserver/server.go:18-29](), [internal/mcpserver/server.go:67-78](), [AGENTS.md:20-21]()

## MCP Server Layer

The `internal/mcpserver` package implements the core MCP server functionality. The central component is the `MCPServer` struct, which encapsulates the server's state, including connected devices, active sessions, and loaded scripts [internal/mcpserver/server.go:18-29](). It uses a `sync.Mutex` to guard access to these state maps, ensuring thread safety [internal/mcpserver/server.go:22]().

The `MCPServer` registers various tool groups, each exposing specific Frida capabilities as MCP tools. These tools allow coding agents to perform actions such as listing devices, connecting to them, attaching to processes, creating and managing Frida scripts, and interacting with Frida CodeShare.

For details on the server's internal state management, handle mechanisms, and the specific tool groups it exposes, see [MCP Server Layer](#2).

Sources: [internal/mcpserver/server.go:18-29](), [internal/mcpserver/server.go:67-78]()

## Frida Binding Layer

The `internal/frida` package provides the Go bindings to the Frida Core DevKit. This layer is responsible for all interactions with the underlying Frida library. The `frida.Manager` struct is the entry point for most Frida operations, managing device enumeration, remote device connections, and the lifecycle of Frida's subsystems [AGENTS.md:23]().

This layer includes wrappers for Frida concepts like `Device`, `Session`, and `Script`, providing a Go-idiomatic interface to Frida's C API. It also handles script compilation, evaluation, and package management within a shared workspace.

For a deeper dive into the Frida bindings, including the `Manager` lifecycle, device and session management, script handling, and CGO utilities, see [Frida Binding Layer](#3).

Sources: [AGENTS.md:23](), [internal/mcpserver/server.go:20]()

## Getting Started & Configuration

Super Trouper can be installed via Homebrew, npm, by downloading a release binary, or by building from source. It supports various deployment methods, including direct execution and running within Docker. Configuration options include setting logging levels and specifying the location of configuration files.

For detailed installation instructions, CLI flags, environment variables, and configuration file specifics, see [Getting Started & Configuration](#1.1).

Sources: [README.md:34-75](), [AGENTS.md:29-32]()

## Process Lifecycle & Entrypoint

The application's entry point is `main.go`, which sets up the Cobra command-line interface, handles operating system signals for graceful shutdown, and orchestrates the creation and shutdown of the `mcpserver.MCPServer` and `frida.Manager` instances. The shutdown process ensures that all resources, such as devices, sessions, and scripts, are properly closed in a defined order.

For a comprehensive understanding of the application's startup, signal handling, and shutdown sequence, see [Process Lifecycle & Entrypoint](#1.2).

Sources: [AGENTS.md:20-21](), [AGENTS.md:23-24]()

## MCP Tools Overview

Super Trouper exposes a comprehensive set of MCP tools, categorized by their functionality. These tools allow coding agents to interact with Frida's capabilities in a structured manner.

### MCP Tools to Code Entity Mapping

```mermaid
graph TD
    subgraph "MCP Tools (README.md)"
        A[app_list]
        B[app_find]
        C[app_frontmost]
        D[codeshare_search]
        E[codeshare_popular]
        F[codeshare_project]
        G[device_list]
        H[device_connect]
        I[device_disconnect]
        J[device_params]
        K[device_spawn]
        L[device_resume]
        M[device_kill]
        N[process_list]
        O[session_attach]
        P[session_detach]
        Q[session_eval]
        R[memory_read]
        S[memory_write]
        T[module_list]
        U[thread_list]
        V[script_create]
        W[script_load]
        X[script_unload]
        Y[script_close]
        Z[script_post]
        AA[script_messages]
        BB[package_install]
        CC[package_list]
        DD[pattern_create]
        EE[pattern_read]
        FF[pattern_list]
        GG[pattern_delete]
        HH[pattern_describe]
        II[pattern_decode]
        JJ[frida_version]
        KK[frida_documentation]
    end

    subgraph "Super Trouper Code Entities (internal/mcpserver)"
        MCPServer[MCPServer]
        addApplicationsTools[addApplicationsTools()]
        addCodeShareTools[addCodeShareTools()]
        addDevicesTools[addDevicesTools()]
        addMemoryTools[addMemoryTools()]
        addModulesTools[addModulesTools()]
        addPackagesTools[addPackagesTools()]
        addPatternsTools[addPatternsTools()]
        addProcessesTools[addProcessesTools()]
        addScriptsTools[addScriptsTools()]
        addSessionsTools[addSessionsTools()]
        addStatusTools[addStatusTools()]
        addThreadsTools[addThreadsTools()]
    end

    MCPServer -- "Registers" --> addApplicationsTools
    MCPServer -- "Registers" --> addCodeShareTools
    MCPServer -- "Registers" --> addDevicesTools
    MCPServer -- "Registers" --> addMemoryTools
    MCPServer -- "Registers" --> addModulesTools
    MCPServer -- "Registers" --> addPackagesTools
    MCPServer -- "Registers" --> addPatternsTools
    MCPServer -- "Registers" --> addProcessesTools
    MCPServer -- "Registers" --> addScriptsTools
    MCPServer -- "Registers" --> addSessionsTools
    MCPServer -- "Registers" --> addStatusTools
    MCPServer -- "Registers" --> addThreadsTools

    addApplicationsTools --> A
    addApplicationsTools --> B
    addApplicationsTools --> C

    addCodeShareTools --> D
    addCodeShareTools --> E
    addCodeShareTools --> F

    addDevicesTools --> G
    addDevicesTools --> H
    addDevicesTools --> I
    addDevicesTools --> J
    addDevicesTools --> K
    addDevicesTools --> L
    addDevicesTools --> M

    addProcessesTools --> N

    addSessionsTools --> O
    addSessionsTools --> P
    addSessionsTools --> Q

    addMemoryTools --> R
    addMemoryTools --> S

    addModulesTools --> T

    addThreadsTools --> U

    addScriptsTools --> V
    addScriptsTools --> W
    addScriptsTools --> X
    addScriptsTools --> Y
    addScriptsTools --> Z
    addScriptsTools --> AA

    addPackagesTools --> BB
    addPackagesTools --> CC

    addPatternsTools --> DD
    addPatternsTools --> EE
    addPatternsTools --> FF
    addPatternsTools --> GG
    addPatternsTools --> HH
    addPatternsTools --> II

    addStatusTools --> JJ
    addStatusTools --> KK
```
Sources: [README.md:132-144](), [internal/mcpserver/server.go:67-78]()

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [internal/mcpserver/packages.go](internal/mcpserver/packages.go)
- [main.go](main.go)

</details>



## Purpose and Scope
This section covers the installation methods, configuration mechanisms, environment variable bindings, and logging infrastructure for Super Trouper. It details how the application boots, how configuration is layered using [Viper](https://github.com/spf13/viper) and [Cobra](https://github.com/spf13/cobra), how CGO interacts with the underlying Frida Core DevKit, and how the standard library's `slog` package is initialized.

---

## 1. Installation Channels
Super Trouper can be installed via several distribution channels or built directly from source. Because it relies on Frida Core, native C interop (`CGO`) is required for builds from source.

### Homebrew
On macOS, Super Trouper can be installed via the project's Homebrew tap [README.md:37-43]():
```sh
brew install --cask crissyfield/tap/super-trouper
```

### npm Launcher Package
The npm package acts as a lightweight launcher that resolves platform-specific binaries through optional dependencies [README.md:46-52]():
```sh
npm install -g @crissyfield/super-trouper
```

### Release Binaries
Prebuilt static binaries for supported architectures can be downloaded directly from the GitHub Releases page [README.md:55-58]().

### Building from Source (CGO Setup)
Building Super Trouper from source requires Go 1.27.0 or later and a host-compatible Frida Core DevKit (releases target version 17.23.3) [AGENTS.md:5-5](). Because the binary links directly against Frida Core via CGO, `CGO_ENABLED` must be set to `1`, along with explicit include and library paths if the devkit is not located in a standard system directory [AGENTS.md:6-14]():

```sh
export CGO_ENABLED=1
export CGO_CFLAGS="-I/path/to/frida-core-devkit/include"
export CGO_LDFLAGS="-L/path/to/frida-core-devkit/lib"
go install github.com/crissyfield/super-trouper@latest
```

Sources: [README.md:35-74](), [AGENTS.md:3-17]()

---

## 2. CLI Flags & Configuration Resolution
Super Trouper uses [Cobra](https://github.com/spf13/cobra) for command-line parsing and [Viper](https://github.com/spf13/viper) for unified configuration management. Configuration is resolved following a strict precedence hierarchy: **Explicit CLI Flags** override **Environment Variables**, which in turn override **Configuration Files** [AGENTS.md:30-30]().

### Command Line Flags
The root command `cmdMain` defines two persistent flags during initialization [main.go:26-43]():
- `--log-level` (`-l`): Controls the verbosity of logging output (`info` by default) [main.go:41-41]().
- `--log-as-json` (`-j`): Toggles JSON structured logging output on standard error [main.go:42-42]().

### Configuration File Paths
During the `setup` pre-run phase, Viper searches for a configuration file named `config` (supporting extensions like `.yaml`, `.json`, etc.) across three standard search directories in order [main.go:58-89]():
1. `/etc/super-trouper` [main.go:77-77]()
2. `~/.config/super-trouper` [main.go:79-81]()
3. Current working directory (`.`) [main.go:83-83]()

If a configuration file is missing, Viper safely ignores `viper.ConfigFileNotFoundError` [main.go:85-89]().

```mermaid
title "Configuration Resolution and Precedence Pipeline"
graph TD
    CLI["CLI Flags (--log-level, --log-as-json)"] --> Bind["viper.BindPFlags()"]
    Env["Environment Variables (SUPER_TROUPER_*)"] --> Auto["viper.AutomaticEnv()"]
    File["Config Files (/etc, ~/.config, .)"] --> Read["viper.ReadInConfig()"]
    
    Bind --> Setup["setup() [main.go:58-111]"]
    Auto --> Setup
    Read --> Setup
    
    Setup --> Slog["slog.SetDefault() [main.go:107-107]"]

    subCode["Code Entities: main.go setup()"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [AGENTS.md:28-32](), [main.go:26-111]()

---

## 3. Environment Variable Integration
Viper is configured to automatically pull environment variables using the `SUPER_TROUPER` prefix [main.go:70-73]():
- **Prefix**: `SUPER_TROUPER_` [main.go:71-71]()
- **Key Replacer**: Replaces dots (`.`) and hyphens (`-`) with underscores (`_`) [main.go:72-72]()

For example, the configuration key `log-level` can be set via the environment variable `SUPER_TROUPER_LOG_LEVEL`, and `log-as-json` via `SUPER_TROUPER_LOG_AS_JSON` [AGENTS.md:30-30]().

Sources: [AGENTS.md:28-32](), [main.go:70-73]()

---

## 4. Logging Setup & Initialization
Super Trouper writes all operational logs exclusively to `os.Stderr` via the standard library's `log/slog` package, preserving `os.Stdout` strictly for the MCP JSON-RPC transport stream [AGENTS.md:21-21]().

The logging initialization routine parses the configured log level and selects between a plain text handler or a JSON handler [main.go:91-110]():
- When `log-as-json` is `true`, `slog.NewJSONHandler` is initialized [main.go:101-102]().
- Otherwise, `slog.NewTextHandler` is used [main.go:103-104]().
- The default logger and internal logger levels are configured via `slog.SetDefault` and `slog.SetLogLoggerLevel` [main.go:107-108]().

```mermaid
title "Application Initialization and Execution Architecture"
graph TD
    Main["main() [main.go:46-56]"] --> Sig["signal.NotifyContext() [main.go:48-48]"]
    Sig --> Exec["cmdMain.ExecuteContext(ctx) [main.go:52-52]"]
    Exec --> Setup["setup() [main.go:58-111]"]
    Setup --> Run["runMCP() [main.go:114-159]"]
    
    Run --> Mgr["frida.NewManager() [main.go:116-119]"]
    Run --> CS["codeshare.New() [main.go:131-131]"]
    Run --> MCP["mcpserver.New() [main.go:134-137]"]
    
    MCP --> RunServer["server.Run() [main.go:151-151]"]

    subCode["Code Entities: main.go main(), setup(), runMCP()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [AGENTS.md:20-21](), [main.go:46-159]()

---

## Sources
- [README.md]()
- [AGENTS.md]()
- [main.go]()

---

# Page: Process Lifecycle & Entrypoint

# Process Lifecycle & Entrypoint

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/mcpserver/packages.go](internal/mcpserver/packages.go)
- [internal/mcpserver/server.go](internal/mcpserver/server.go)
- [main.go](main.go)

</details>



## Purpose & Scope

This section covers the entrypoint and process lifecycle management of Super Trouper, implemented primarily in `main.go` and `internal/mcpserver/server.go`. It details how the application boots up, parses command-line flags via Cobra, loads configuration from files and environment variables via Viper, initializes structured logging (`slog`), handles OS interrupt signals, constructs core subsystems (Frida Manager, CodeShare client, and MCPServer), runs the stdio MCP transport loop, and executes a clean shutdown ordering with strict timeout constraints.

Sources: [`main.go:1-160](), [`internal/mcpserver/server.go:1-152]()

---

## CLI & Configuration Layer (`main.go`)

Super Trouper uses `github.com/spf13/cobra` to define its root CLI command and `github.com/spf13/viper` for cascading configuration options. The command definition (`cmdMain`) specifies zero positional arguments, disables default completion commands, and hooks into `setup` via `PersistentPreRunE` [main.go:27-37].

Two persistent flags are registered globally:
- `--log-level` / `-l`: Sets the logging verbosity (default `"info"`).
- `--log-as-json` / `-j`: Emits logs in JSON format to standard error instead of text format.

```
┌────────────────────────────────────────────────────────┐
│                   CLI Command Line                     │
│               flags, env, config files                 │
└──────────────────────────┬─────────────────────────────┘
                           │ cobra.PersistentPreRunE
                           ▼
┌────────────────────────────────────────────────────────┐
│                   setup(command)                       │
│  - viper.BindPFlags()                                  │
│  - viper.SetEnvPrefix("SUPER_TROUPER")                 │
│  - viper.ReadInConfig() [/etc, ~/.config, .]           │
│  - slog configuration (text/json handler)              │
└────────────────────────────────────────────────────────┘
```

The configuration resolution order follows standard precedence:
1. Command-line flags (highest priority)
2. Environment variables prefixed with `SUPER_TROUPER_` (with dots and hyphens normalized to underscores via `strings.NewReplacer(".", "_", "-", "_")`) [main.go:71-73].
3. Configuration files named `config.yaml` located in `/etc/super-trouper`, `~/.config/super-trouper`, or the current working directory (`.`) [main.go:76-83].

Logging is initialized through Go's standard `log/slog` package. Based on `log-level` and `log-as-json`, either `slog.NewJSONHandler` or `slog.NewTextHandler` is configured targeting `os.Stderr` [main.go:99-105].

Sources: [`main.go:27-111]()

---

## Startup Architecture & Initialization Flow

The diagram below maps the natural language concepts of configuration, command execution, and service construction to their exact code entities in `main.go` and `internal/mcpserver/server.go`.

```mermaid
graph TD
    subgraph Natural Language Space
        A["CLI Entrypoint"] --> B["Config & Logging Setup"]
        B --> C["Frida Manager Init"]
        C --> D["MCP Server Construction"]
        D --> E["Stdio Transport Execution"]
    end

    subgraph Code Entity Space
        F["main.main()"] --> G["cmdMain.ExecuteContext(ctx)"]
        G --> H["setup(command, _)"/.viper & slog.]
        H --> I["runMCP(command, _)"]
        I --> J["frida.NewManager()"]
        I --> K["codeshare.New()"]
        I --> L["mcpserver.New(manager, codeshare, version)"]
        L --> M["frida.WorkspaceRoot()"]
        L --> N["loadPatternProjects()"]
        L --> O["mcp.NewServer()"]
        L --> P["add...Tools()"]
        I --> Q["server.Run(ctx)"]
    end

    A -.-> F
    B -.-> H
    C -.-> J
    D -.-> L
    E -.-> Q

    style A stroke:#333,stroke-width:2px
    style F stroke:#333,stroke-width:2px
```

Sources: [`main.go:45-159](), [`internal/mcpserver/server.go:32-86]()

---

## Signal Handling & Execution Lifecycle

The process lifecycle is bound to an interrupt-aware context created in `main()` using `signal.NotifyContext` [main.go:48]. This listens for `os.Interrupt` (SIGINT) and `syscall.SIGTERM`.

```
┌─────────────────────────────────────────────────────────> os.Interrupt / SIGTERM
│
│ signal.NotifyContext(context.Background(), ...)
│
├──> cmdMain.ExecuteContext(ctx)
│     └──> runMCP()
│           ├──> frida.NewManager(...)
│           ├──> codeshare.New()
│           ├──> mcpserver.New(...)
│           └──> server.Run(ctx) <────────────────────────── blocking stdio MCP loop
│
└─────────────────────────────────────────────────────────> Context Canceled / Shutdown
```

Once `runMCP` executes, it instantiates the Frida manager via `frida.NewManager`, creates the CodeShare client via `codeshare.New`, builds the MCP server via `mcpserver.New`, and finally starts serving requests over the stdio transport via `server.Run(command.Context())` [main.go:116-151]. The function blocks until the context is canceled or an unexpected error occurs.

Sources: [`main.go:46-56](), [`main.go:114-159]()

---

## Shutdown Ordering & Resource Teardown

When the MCP server terminates (either via normal EOF on stdio or upon receiving an OS signal), deferred cleanup functions execute in reverse order of creation. Both `manager` and `server` are protected by bounded 10-second context timeouts during teardown [main.go:122, 140].

The diagram below maps the shutdown lifecycle to the code entities responsible for releasing resources.

```mermaid
graph TD
    subgraph Natural Language Space
        A["Context Cancellation / Interrupt"] --> B["MCP Server Teardown"]
        B --> C["Close Active Scripts"]
        C --> D["Close Pattern Modules"]
        D --> E["Close Sessions & Evaluators"]
        E --> F["Close Devices"]
        F --> G["Frida Manager Teardown"]
    end

    subgraph Code Entity Space
        H["main.main() / Context Done"] --> I["runMCP() defer blocks"]
        I --> J["server.Close(ctx)"]
        J --> K["scrp.script.Close(ctx)"]
        J --> L["module.Close()"]
        J --> M["sess.evaluator.Close(ctx) & sess.session.Close(ctx)"]
        J --> N["state.device.Close(ctx)"]
        I --> O["manager.Close(ctx)"]
    end

    A -.-> H
    B -.-> J
    C -.-> K
    D -.-> L
    E -.-> M
    F -.-> N
    G -.-> O

    style A stroke:#333,stroke-width:2px
    style H stroke:#333,stroke-width:2px
```

### `MCPServer.Close` Teardown Order

The `MCPServer.Close` method acquires `slog` and mutex locks (`s.mu.Lock()`) to prevent concurrent state mutation during shutdown [internal/mcpserver/server.go:89-92]. It executes the following strict teardown sequence:

1. **Scripts**: Iterates over `s.scripts` and invokes `script.Close(ctx)` on each active Frida script [internal/mcpserver/server.go:104-109].
2. **Pattern Modules**: Iterates over managed projects in `s.patterns` and closes underlying pattern compilation modules via `module.Close()` [internal/mcpserver/server.go:112-117].
3. **Sessions & Evaluators**: Iterates over `s.sessions`, closing any active TypeScript/JavaScript evaluators (`sess.evaluator.Close(ctx)`) before closing the Frida session itself (`sess.session.Close(ctx)`) [internal/mcpserver/server.go:120-134].
4. **Devices**: Iterates over `s.devices` and terminates active device handles via `state.device.Close(ctx)` [internal/mcpserver/server.go:136-142].
5. **State Reset**: Re-initializes all internal maps (`keys`, `devices`, `sessions`, `patterns`, `scripts`) to empty allocations [internal/mcpserver/server.go:144-150].

Sources: [`main.go:121-128](), [`main.go:139-146](), [`internal/mcpserver/server.go:88-152]()

---

# Page: MCP Server Layer

# MCP Server Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/mcpserver/server.go](internal/mcpserver/server.go)
- [internal/mcpserver/status.go](internal/mcpserver/status.go)

</details>



The `internal/mcpserver` package implements a stateful Model Context Protocol (MCP) server that exposes Frida dynamic instrumentation capabilities [internal/mcpserver/server.go:17-30]() as interactive tools for coding agents. It wraps a `frida.Manager` [internal/mcpserver/server.go:20]() and a `codeshare.CodeShare` client [internal/mcpserver/server.go:21](), registering dozens of tools across device management, process inspection, session evaluation, pattern matching, and script execution [internal/mcpserver/server.go:67-78]().

This parent page provides a high-level overview of the server layout, state handling, and tool groups. For detailed information on specific tool implementations, refer to the child sections below.

---

### Diagram 1: MCP Tool-Group Registration & Dispatch Architecture

```mermaid
graph TD
  subgraph "Natural Language Space"
    A1["Connect Device Request"]
    A2["Version Status Request"]
    A3["Evaluate TypeScript Request"]
  end

  subgraph "Code Entity Space"
    B1["addDevicesTools() internal/mcpserver/server.go"]
    B2["addStatusTools() internal/mcpserver/status.go"]
    B3["addSessionsTools() internal/mcpserver/server.go"]
    C1["MCPServer.fridaVersion() internal/mcpserver/status.go"]
  end

  A1 --> B1
  A2 --> B2
  A3 --> B3
  B2 --> C1
```
*Sources: [internal/mcpserver/server.go:67-78](), [internal/mcpserver/status.go:20-33]()*

---

## 2.1 Server State & Handle Management

The core of the server is the `MCPServer` struct, which maintains thread-safe state maps for active devices, sessions, scripts, and managed pattern projects [internal/mcpserver/server.go:17-30](). Access to these maps is guarded by a `sync.Mutex` [internal/mcpserver/server.go:22](). When the server shuts down via `Close`, it systematically tears down all running scripts, pattern modules, evaluation engines, sessions, and connected devices in reverse dependency order [internal/mcpserver/server.go:88-152]().

For details, see [Server State & Handle Management](#2.1).

---

### Diagram 2: MCPServer State & Teardown Flow

```mermaid
graph TD
  subgraph "Code Entity Space"
    S["MCPServer internal/mcpserver/server.go"]
    M["frida.Manager internal/frida/manager.go"]
    D["deviceState internal/mcpserver/server.go"]
    Ses["sessionState internal/mcpserver/server.go"]
    Scrp["scriptState internal/mcpserver/server.go"]
    Cls["MCPServer.Close() internal/mcpserver/server.go"]
  end

  S -->|holds| M
  S -->|guards| D
  S -->|guards| Ses
  S -->|guards| Scrp
  Cls -->|teardown| Scrp
  Cls -->|teardown| Ses
  Cls -->|teardown| D
```
*Sources: [internal/mcpserver/server.go:17-30](), [internal/mcpserver/server.go:88-152]()*

---
*Sources: [internal/mcpserver/server.go:17-152]()*

---

## 2.2 Device, Process & Application Tools

This group exposes functionality for discovering physical, local, or remote Frida devices, establishing persistent connections via idempotency keys, and inspecting targets. Tools include `device_list`, `device_connect`, `device_disconnect`, `device_params`, `device_spawn`, `device_resume`, `device_kill`, `process_list`, `app_list`, `app_find`, and `app_frontmost` [internal/mcpserver/server.go:69-74]().

For details, see [Device, Process & Application Tools](#2.2).

*Sources: [internal/mcpserver/server.go:67-78]()*

---

## 2.3 Session, Memory, Module & Thread Tools

Once a process or application target is selected, these tools allow agents to interact with the target runtime. Tools cover session management (`session_attach`, `session_detach`, `session_eval`), low-level memory operations (`memory_read`, `memory_write`), binary analysis (`module_list`), and execution context tracking (`thread_list`) [internal/mcpserver/server.go:70-71,76-78]().

For details, see [Session, Memory, Module & Thread Tools](#2.3).

*Sources: [internal/mcpserver/server.go:67-78]()*

---

## 2.4 Script & Package Tools

Agents can deploy custom instrumentation logic using script management tools (`script_create`, `script_load`, `script_unload`, `script_close`, `script_post`, `script_messages`, bridge listing) and manage workspace dependencies via package tools (`package_install`, `package_list`) [internal/mcpserver/server.go:72,75]().

For details, see [Script & Package Tools](#2.4).

*Sources: [internal/mcpserver/server.go:67-78]()*

---

## 2.5 Pattern Project Tools

Pattern projects allow structural memory pattern matching and binary analysis. Tools in this group (`pattern_create`, `pattern_read`, `pattern_list`, `pattern_delete`, `pattern_describe`, `pattern_decode`) manage persistent project structures stored under the workspace path [internal/mcpserver/server.go:35-44,73]().

For details, see [Pattern Project Tools](#2.5).

*Sources: [internal/mcpserver/server.go:33-44,73]()*

---

## 2.6 CodeShare & Status Tools

CodeShare tools (`codeshare_search`, `codeshare_popular`, `codeshare_project`) allow agents to query and retrieve community scripts from Frida CodeShare. Status tools (`frida_version`, `frida_documentation`) inspect the underlying linked Frida Core library version and provide references to the GumJS documentation [internal/mcpserver/server.go:68,77](), [internal/mcpserver/status.go:20-63]().

For details, see [CodeShare & Status Tools](#2.6).

*Sources: [internal/mcpserver/server.go:68,77](), [internal/mcpserver/status.go:20-63]()*

---

# Page: Server State & Handle Management

# Server State & Handle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [internal/mcpserver/server.go](internal/mcpserver/server.go)

</details>



## Purpose and Scope

This page details the implementation of the `MCPServer` struct in `internal/mcpserver/server.go`, its concurrency model, mutex discipline, state handle mappings, and the resource teardown sequence executed during server shutdown. `MCPServer` acts as the stateful bridge between the Model Context Protocol (MCP) transport layer and underlying Frida subsystems managed by `frida.Manager`.

Sources: `internal/mcpserver/server.go:1-30`, `AGENTS.md:18-24`

---

## The `MCPServer` Struct & State Maps

The `MCPServer` struct holds references to the underlying MCP protocol server, the `frida.Manager`, the `codeshare.CodeShare` client, and maps tracking active instrumented entities using opaque string handles.

```go
type MCPServer struct {
	server    *mcp.Server              // Underlying MCP server.
	manager   *frida.Manager           // Frida manager providing the device bindings.
	codeshare *codeshare.CodeShare     // CodeShare client providing the CodeShare bindings.
	mu        sync.Mutex               // Guards all state maps below.
	closed    bool                     // Whether server resources were released.
	keys      map[string]string        // Device handles, keyed by idempotency connect key.
	devices   map[string]*deviceState  // Connected devices, keyed by opaque handle.
	sessions  map[string]*sessionState // Attached sessions, keyed by opaque handle.
	patterns  map[string]*patternState // Managed Pattern projects, keyed by opaque handle.
	scripts   map[string]*scriptState  // Created scripts, keyed by opaque handle.
	workspace string                   // Shared Frida workspace containing managed Pattern projects.
}
```

State maps use opaque handles as keys to isolate external clients from internal pointer values while maintaining state across tool invocations.

Sources: `internal/mcpserver/server.go:17-30`

---

## Mutex Discipline & 'Locked' Helpers

All concurrent reads and writes to the state maps (`keys`, `devices`, `sessions`, `patterns`, and `scripts`) and the `closed` flag are guarded by `s.mu` (`sync.Mutex`). 

* **Mutex Requirements**: Any method interacting with state maps must acquire `s.mu.Lock()` and defer `s.mu.Unlock()`.
* **'Locked' Helpers**: Internal helper functions or methods suffixed with `Locked` assume that the caller already holds `s.mu`.
* **Nested Locking Rules**: When interacting with state components like `patternModule`, the mutex lock must be maintained for the entire duration of native module usage.

Sources: `AGENTS.md:22`

---

## Server Initialization (`New` and `Run`)

The server is constructed via `New`, which resolves the shared pattern workspace, loads persisted pattern projects, initializes the MCP protocol implementation via `mcp.NewServer`, allocates internal maps, and registers all tool groups.

```go
func New(manager *frida.Manager, codeShare *codeshare.CodeShare, version string) (*MCPServer, error)
```

During initialization, 12 tool groups are registered against the underlying `mcp.Server`:
1. Applications (`server.addApplicationsTools()`)
2. CodeShare (`server.addCodeShareTools()`)
3. Devices (`server.addDevicesTools()`)
4. Memory (`server.addMemoryTools()`)
5. Modules (`server.addModulesTools()`)
6. Packages (`server.addPackagesTools()`)
7. Patterns (`server.addPatternsTools()`)
8. Processes (`server.addProcessesTools()`)
9. Scripts (`server.addScriptsTools()`)
10. Sessions (`server.addSessionsTools()`)
11. Status (`server.addStatusTools()`)
12. Threads (`server.addThreadsTools()`)

The server runs over the standard I/O transport using `Run(ctx)`.

Sources: `internal/mcpserver/server.go:33-86`

---

## Diagram: Server State and Handle Mapping

The following diagram bridges the natural language concept of server state management to the concrete code entities defined in `internal/mcpserver/server.go`.

```mermaid
graph TD
    subgraph "MCP Server Layer"
        MCPServer["MCPServer struct\n(internal/mcpserver/server.go)"]
        Mutex["sync.Mutex (mu)"]
        Workspace["Shared Workspace Path"]
    end

    subgraph "State Maps & Handles"
        KeysMap["keys map[string]string\n(Connect Idempotency Keys)"]
        DevMap["devices map[string]*deviceState"]
        SessMap["sessions map[string]*sessionState"]
        ScriptMap["scripts map[string]*scriptState"]
        PattMap["patterns map[string]*patternState"]
    end

    subgraph "External Bindings"
        FridaMgr["frida.Manager\n(internal/frida)"]
        CSClient["codeshare.CodeShare\n(internal/codeshare)"]
    end

    MCPServer --> Mutex
    MCPServer --> Workspace
    MCPServer --> KeysMap
    MCPServer --> DevMap
    MCPServer --> SessMap
    MCPServer --> ScriptMap
    MCPServer --> PattMap
    MCPServer --> FridaMgr
    MCPServer --> CSClient
```

Sources: `internal/mcpserver/server.go:17-30`, `internal/mcpserver/server.go:54-64`

---

## Teardown Order (`Close`)

When the server shuts down, `MCPServer.Close(ctx)` ensures resource cleanup in a strict, dependency-safe order. It is idempotent via the `s.closed` flag.

### Shutdown Sequence

1. **Lock Acquisition**: Acquires `s.mu.Lock()` and defers `s.mu.Unlock()`. If `s.closed` is `true`, it exits immediately.
2. **Script Teardown**: Iterates over `s.scripts` and invokes `scrp.script.Close(ctx)`. Errors are aggregated using `errors.Join`.
3. **Pattern Module Teardown**: Iterates over `s.patterns` and closes individual loaded native modules (`module.Close()`).
4. **Session & Evaluator Teardown**: Iterates over `s.sessions`. If an embedded TypeScript evaluator (`sess.evaluator`) is present, it calls `sess.evaluator.Close(ctx)`, followed by `sess.session.Close(ctx)`.
5. **Device Teardown**: Iterates over `s.devices` and calls `state.device.Close(ctx)`.
6. **State Reset**: Re-initializes all state maps to empty allocations and marks `s.closed = true`.

Sources: `internal/mcpserver/server.go:88-152`, `AGENTS.md:23`

---

## Diagram: Teardown and Cleanup Sequence

The following diagram illustrates the strict resource cleanup order executed by `MCPServer.Close`.

```mermaid
sequenceDiagram
    participant Caller as "Caller / Main Signal Handler"
    participant Server as "MCPServer.Close"
    participant Mutex as "MCPServer.mu"
    participant Scripts as "scriptState (scripts)"
    participant Patterns as "patternState (modules)"
    participant Sessions as "sessionState & Evaluator"
    participant Devices as "deviceState (devices)"

    Caller->>Server: "Close(ctx)"
    Server->>Mutex: "Lock()"
    Note over Server,Mutex: "Check s.closed; set s.closed = true"
    
    loop For each script
        Server->>Scripts: "script.Close(ctx)"
    end

    loop For each pattern module
        Server->>Patterns: "module.Close()"
    end

    loop For each session
        alt Evaluator present
            Server->>Sessions: "evaluator.Close(ctx)"
        end
        Server->>Sessions: "session.Close(ctx)"
    end

    loop For each device
        Server->>Devices: "device.Close(ctx)"
    end

    Server->>Mutex: "Reset Maps & Unlock()"
    Server-->>Caller: "Return aggregated error"
```

Sources: `internal/mcpserver/server.go:88-152`, `AGENTS.md:23`

---

# Page: Device, Process & Application Tools

# Device, Process & Application Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/application.go](internal/frida/application.go)
- [internal/mcpserver/applications.go](internal/mcpserver/applications.go)
- [internal/mcpserver/devices.go](internal/mcpserver/devices.go)
- [internal/mcpserver/processes.go](internal/mcpserver/processes.go)

</details>



This page details the Super Trouper tools related to managing Frida devices, processes, and applications. These tools expose core Frida functionalities through the MCP server, allowing agents to interact with target systems. The tools covered are `device_list`, `device_connect`, `device_disconnect`, `device_params`, `device_spawn`, `device_resume`, `device_kill`, `process_list`, `app_list`, `app_find`, and `app_frontmost`.

## Device Management Tools

The `internal/mcpserver/devices.go` package implements the MCP tools for managing Frida devices. These tools allow listing available devices, connecting to them, querying their parameters, and controlling processes on them.

### `device_list`

The `device_list` tool enumerates all Frida devices detected by the host.

**Input:** `deviceListInput` (empty) [internal/mcpserver/devices.go:103]()
**Output:** `deviceListOutput` containing a list of `deviceInfo` structs [internal/mcpserver/devices.go:106-108]()
  - `ID`: Unique identifier of the device.
  - `Name`: Human-readable name of the device.
  - `Type`: Type of the device (e.g., "local", "usb", "remote").

**Implementation:**
1. The `deviceList` function [internal/mcpserver/devices.go:111-133]() calls `s.manager.EnumerateDevices(ctx)` [internal/mcpserver/devices.go:113]() to get a list of `*frida.Device` objects.
2. It then iterates through these devices, extracting their ID, Name, and Type to populate the `deviceInfo` structs [internal/mcpserver/devices.go:119-127]().
3. Finally, it calls `closeFridaDevices` [internal/mcpserver/devices.go:130]() to release the underlying Frida device wrappers.

Sources:
- [internal/mcpserver/devices.go:23-29]()
- [internal/mcpserver/devices.go:95-133]()

### `device_connect`

The `device_connect` tool establishes a connection to a Frida device. It supports connecting by device ID, remote address, or device type. Subsequent calls to connect to the same device will return the existing handle.

**Input:** `deviceConnectInput` [internal/mcpserver/devices.go:136-140]()
  - `ID` (optional): ID of the device from `device_list`.
  - `Address` (optional): Host:port of a remote Frida server.
  - `Type` (optional): Type of local device ("local" or "usb").
**Output:** `deviceConnectOutput` [internal/mcpserver/devices.go:143-148]()
  - `Device`: A unique handle string for the connected device.
  - `ID`, `Name`, `Type`: Details of the connected device.

**Implementation:**
1. The `deviceConnect` function [internal/mcpserver/devices.go:151-211]() first validates the input, ensuring exactly one of `ID`, `Address`, or `Type` is provided [internal/mcpserver/devices.go:153-170](). It constructs a `key` based on the connection parameters to ensure idempotency [internal/mcpserver/devices.go:157-167]().
2. It acquires a mutex (`s.mu`) to synchronize access to the server's device state [internal/mcpserver/devices.go:174-175]().
3. It checks if a device with the generated `key` is already connected. If so, it returns the existing device handle and information [internal/mcpserver/devices.go:178-186]().
4. If not already connected, it calls the appropriate `frida.Manager` method:
    - `s.manager.GetDeviceByID(ctx, in.ID)` [internal/mcpserver/devices.go:195]()
    - `s.manager.AddRemoteDevice(ctx, in.Address)` [internal/mcpserver/devices.go:198]()
    - `s.manager.GetDeviceByType(ctx, frida.DeviceType(in.Type))` [internal/mcpserver/devices.go:201]()
5. Upon successful connection, a new UUID is generated as the `handle` [internal/mcpserver/devices.go:209](). A `deviceState` struct is created and stored in `s.devices` map, and the `key` is mapped to the `handle` in `s.keys` [internal/mcpserver/devices.go:210-211]().

Sources:
- [internal/mcpserver/devices.go:30-37]()
- [internal/mcpserver/devices.go:135-211]()

### `device_disconnect`

The `device_disconnect` tool closes the connection to a Frida device. It will fail if there are still active sessions attached to the device.

**Input:** `deviceDisconnectInput` [internal/mcpserver/devices.go:229-231]()
  - `Device`: Handle of the device to disconnect.
**Output:** `deviceDisconnectOutput` (empty) [internal/mcpserver/devices.go:234]()

**Implementation:**
1. The `deviceDisconnect` function [internal/mcpserver/devices.go:237-269]() acquires a mutex [internal/mcpserver/devices.go:240-241]().
2. It looks up the `deviceState` using `s.lookupDeviceState(in.Device)` [internal/mcpserver/devices.go:244]().
3. It checks if there are any active sessions associated with the device using `s.hasSessions(in.Device)` [internal/mcpserver/devices.go:248](). If so, it returns an error.
4. It removes the device from the `s.devices` and `s.keys` maps [internal/mcpserver/devices.go:253-257]().
5. Finally, it calls `state.device.Close(ctx)` [internal/mcpserver/devices.go:260]() to close the underlying Frida device.

Sources:
- [internal/mcpserver/devices.go:38-42]()
- [internal/mcpserver/devices.go:228-269]()

### `device_params`

The `device_params` tool retrieves various parameters of a connected Frida device.

**Input:** `deviceParamsInput` [internal/mcpserver/devices.go:271-273]()
  - `Device`: Handle of the device to query.
**Output:** `deviceParamsOutput` [internal/mcpserver/devices.go:276-283]()
  - `ID`, `Name`, `Type`: Basic device information.
  - `Icon`: Base64 encoded icon data.
  - `Features`: List of supported features.
  - `Architecture`: Device CPU architecture.
  - `Platform`: Device operating system platform.
  - `Build`: Device build string.

**Implementation:**
1. The `deviceParams` function [internal/mcpserver/devices.go:286-318]() acquires a mutex [internal/mcpserver/devices.go:289-290]().
2. It looks up the `deviceState` [internal/mcpserver/devices.go:293]().
3. It then calls various methods on the `state.device` object to retrieve parameters: `ID()`, `Name()`, `Type()`, `Icon()`, `Features()`, `Architecture()`, `Platform()`, `Build()` [internal/mcpserver/devices.go:298-310]().
4. The `Icon` is base64 encoded if present [internal/mcpserver/devices.go:301-305]().

Sources:
- [internal/mcpserver/devices.go:43-49]()
- [internal/mcpserver/devices.go:270-318]()

### `device_spawn`, `device_resume`, `device_kill`

These tools provide basic process control functionalities on a Frida device.

#### `device_spawn`

Spawns a new process on the device in a suspended state.

**Input:** `deviceSpawnInput` [internal/mcpserver/devices.go:320-324]()
  - `Device`: Handle of the device.
  - `Program`: Path to the executable or bundle identifier.
  - `Args` (optional): Command-line arguments.
  - `Env` (optional): Environment variables.
  - `Cwd` (optional): Current working directory.
  - `Stdio` (optional): Stdio redirection.
**Output:** `deviceSpawnOutput` [internal/mcpserver/devices.go:327-329]()
  - `PID`: Process ID of the spawned process.

**Implementation:**
1. The `deviceSpawn` function [internal/mcpserver/devices.go:332-368]() acquires a mutex [internal/mcpserver/devices.go:335-336]().
2. It looks up the `deviceState` [internal/mcpserver/devices.go:339]().
3. It constructs `frida.SpawnOption`s from the input [internal/mcpserver/devices.go:344-356]().
4. It calls `state.device.Spawn(ctx, in.Program, opts...)` [internal/mcpserver/devices.go:359]() to spawn the process.

Sources:
- [internal/mcpserver/devices.go:50-55]()
- [internal/mcpserver/devices.go:319-368]()

#### `device_resume`

Resumes a previously suspended process.

**Input:** `deviceResumeInput` [internal/mcpserver/devices.go:370-373]()
  - `Device`: Handle of the device.
  - `PID`: Process ID to resume.
**Output:** `deviceResumeOutput` (empty) [internal/mcpserver/devices.go:376]()

**Implementation:**
1. The `deviceResume` function [internal/mcpserver/devices.go:379-396]() acquires a mutex [internal/mcpserver/devices.go:382-383]().
2. It looks up the `deviceState` [internal/mcpserver/devices.go:386]().
3. It calls `state.device.Resume(ctx, in.PID)` [internal/mcpserver/devices.go:389]() to resume the process.

Sources:
- [internal/mcpserver/devices.go:56-60]()
- [internal/mcpserver/devices.go:369-396]()

#### `device_kill`

Terminates a process on the device.

**Input:** `deviceKillInput` [internal/mcpserver/devices.go:398-401]()
  - `Device`: Handle of the device.
  - `PID`: Process ID to kill.
**Output:** `deviceKillOutput` (empty) [internal/mcpserver/devices.go:404]()

**Implementation:**
1. The `deviceKill` function [internal/mcpserver/devices.go:407]() (truncated in provided content, but follows the pattern of other device tools) would acquire a mutex, look up device state, and call `state.device.Kill(ctx, in.PID)`.

Sources:
- [internal/mcpserver/devices.go:61-65]()
- [internal/mcpserver/devices.go:397-407]()

### Device Tool Data Flow

The following diagram illustrates the data flow and interactions for device management tools.

```mermaid
graph TD
    A[MCP Client] -->|CallTool: device_list| B(MCPServer.deviceList)
    A -->|CallTool: device_connect| C(MCPServer.deviceConnect)
    A -->|CallTool: device_disconnect| D(MCPServer.deviceDisconnect)
    A -->|CallTool: device_params| E(MCPServer.deviceParams)
    A -->|CallTool: device_spawn| F(MCPServer.deviceSpawn)
    A -->|CallTool: device_resume| G(MCPServer.deviceResume)
    A -->|CallTool: device_kill| H(MCPServer.deviceKill)

    B -->|EnumerateDevices()| I(frida.Manager)
    C -->|GetDeviceByID() / AddRemoteDevice() / GetDeviceByType()| I
    D -->|Close()| J(frida.Device)
    E -->|ID(), Name(), Type(), etc.| J
    F -->|Spawn()| J
    G -->|Resume()| J
    H -->|Kill()| J

    I -->|Returns *frida.Device| J
    C -->|Stores deviceState {device: J, ...}| K{MCPServer.devices map}
    D -->|Removes from K| K
    E -->|Retrieves from K| K
    F -->|Retrieves from K| K
    G -->|Retrieves from K| K
    H -->|Retrieves from K| K

    J -->|Returns device info| B
    J -->|Returns device handle & info| C
    J -->|Returns success/error| D, E, F, G, H

    subgraph MCPServer
        B
        C
        D
        E
        F
        G
        H
        K
    end

    subgraph Frida Binding Layer
        I
        J
    end
```
**Diagram: Device Tool Interaction Flow**

Sources:
- [internal/mcpserver/devices.go]()
- [internal/frida/device.go]() (conceptual, not provided)
- [internal/frida/manager.go]() (conceptual, not provided)

## Process Management Tools

The `internal/mcpserver/processes.go` package implements the MCP tools for listing processes on a Frida device.

### `process_list`

The `process_list` tool enumerates all processes currently running on a specified Frida device.

**Input:** `processListInput` [internal/mcpserver/processes.go:26-28]()
  - `Device`: Handle of the device to query.
**Output:** `processListOutput` [internal/mcpserver/processes.go:31-33]()
  - `Processes`: A list of `processInfo` structs.
    - `PID`: Process ID.
    - `Name`: Process name.

**Implementation:**
1. The `processList` function [internal/mcpserver/processes.go:36-64]() acquires a mutex [internal/mcpserver/processes.go:38-39]().
2. It looks up the `deviceState` using `s.lookupDeviceState(in.Device)` [internal/mcpserver/processes.go:42]().
3. It calls `state.device.ListProcesses(ctx)` [internal/mcpserver/processes.go:47]() to get the list of processes from the Frida device.
4. It then iterates through the returned `frida.Process` objects and converts them into `processInfo` structs [internal/mcpserver/processes.go:53-60]().

Sources:
- [internal/mcpserver/processes.go:17-22]()
- [internal/mcpserver/processes.go:36-64]()

## Application Management Tools

The `internal/mcpserver/applications.go` package implements the MCP tools for managing applications on a Frida device. These tools allow listing installed applications, finding specific applications, and querying the frontmost application.

### `app_list`

The `app_list` tool lists applications installed on a Frida device, with optional filtering by identifiers, names, and scope.

**Input:** `appListInput` [internal/mcpserver/applications.go:43-48]()
  - `Device`: Handle of the device.
  - `Identifiers` (optional): Filter by bundle identifiers.
  - `Names` (optional): Filter by application names.
  - `Scope` (optional): Detail level ("minimal", "metadata", "full").
**Output:** `appListOutput` [internal/mcpserver/applications.go:51-53]()
  - `Applications`: A list of `appInfo` structs.
    - `Identifier`: Application bundle identifier.
    - `Name`: Application name.
    - `PID`: Running process ID (0 if not running).
    - `Running`: Boolean indicating if the app is running.

**Implementation:**
1. The `appList` function [internal/mcpserver/applications.go:56-106]() first validates the `Scope` parameter [internal/mcpserver/applications.go:58-60]().
2. It acquires a mutex [internal/mcpserver/applications.go:63-64]().
3. It looks up the `deviceState` [internal/mcpserver/applications.go:67]().
4. It constructs `frida.ListApplicationOption`s based on the input `Identifiers`, `Names`, and `Scope` [internal/mcpserver/applications.go:73-85]().
5. It calls `state.device.ListApplications(ctx, opts...)` [internal/mcpserver/applications.go:88]() to retrieve the applications.
6. The `frida.Application` objects are then converted into `appInfo` structs [internal/mcpserver/applications.go:94-103]().

Sources:
- [internal/mcpserver/applications.go:23-27]()
- [internal/mcpserver/applications.go:56-106]()
- [internal/frida/application.go:49-144]()

### `app_find`

The `app_find` tool finds a specific application on a Frida device by its identifier or name.

**Input:** `appFindInput` [internal/mcpserver/applications.go:109-114]()
  - `Device`: Handle of the device.
  - `Identifier` (optional): Bundle identifier of the application.
  - `Name` (optional): Name of the application.
  - `Scope` (optional): Detail level ("minimal", "metadata", "full").
**Output:** `appFindOutput` [internal/mcpserver/applications.go:117-119]()
  - `Application`: The `appInfo` struct of the found application.

**Implementation:**
1. The `appFind` function [internal/mcpserver/applications.go:122-182]() validates that either `Identifier` or `Name` (but not both) is provided [internal/mcpserver/applications.go:124-126](), and validates `Scope` [internal/mcpserver/applications.go:129-131]().
2. It acquires a mutex [internal/mcpserver/applications.go:134-135]().
3. It looks up the `deviceState` [internal/mcpserver/applications.go:138]().
4. It constructs `frida.FindApplicationOption`s for the `Scope` [internal/mcpserver/applications.go:147-149]().
5. Depending on whether `Identifier` or `Name` is provided, it calls either `state.device.FindApplicationByIdentifier(ctx, in.Identifier, opts...)` [internal/mcpserver/applications.go:154]() or `state.device.FindApplicationByName(ctx, in.Name, opts...)` [internal/mcpserver/applications.go:165]().
6. If the application is not found, an error is returned [internal/mcpserver/applications.go:159, 170]().
7. The found `frida.Application` is converted to an `appInfo` struct [internal/mcpserver/applications.go:176-181]().

Sources:
- [internal/mcpserver/applications.go:29-33]()
- [internal/mcpserver/applications.go:122-182]()
- [internal/frida/application.go:161-221]()

### `app_frontmost`

The `app_frontmost` tool returns the currently frontmost application on a Frida device.

**Input:** `appFrontmostInput` [internal/mcpserver/applications.go:185-188]()
  - `Device`: Handle of the device.
  - `Scope` (optional): Detail level ("minimal", "metadata", "full").
**Output:** `appFrontmostOutput` [internal/mcpserver/applications.go:191-193]()
  - `Application`: The `appInfo` struct of the frontmost application.

**Implementation:**
1. The `appFrontmost` function (truncated in provided content, but follows the pattern of other application tools) would validate `Scope`, acquire a mutex, look up device state, and then call `state.device.GetFrontmostApplication(ctx, opts...)`. The result would be converted to an `appInfo` struct.

Sources:
- [internal/mcpserver/applications.go:35-39]()
- [internal/mcpserver/applications.go:184-195]()

### Application Tool Data Flow

The following diagram illustrates the data flow and interactions for application management tools.

```mermaid
graph TD
    A[MCP Client] -->|CallTool: app_list| B(MCPServer.appList)
    A -->|CallTool: app_find| C(MCPServer.appFind)
    A -->|CallTool: app_frontmost| D(MCPServer.appFrontmost)

    B -->|ListApplications(ctx, opts...)| E(frida.Device)
    C -->|FindApplicationByIdentifier(ctx, id, opts...) / FindApplicationByName(ctx, name, opts...)| E
    D -->|GetFrontmostApplication(ctx, opts...)| E

    B -->|Retrieves deviceState from K| K{MCPServer.devices map}
    C -->|Retrieves deviceState from K| K
    D -->|Retrieves deviceState from K| K

    E -->|Returns []frida.Application| B
    E -->|Returns *frida.Application| C
    E -->|Returns *frida.Application| D

    B -->|Converts to []appInfo| F[appListOutput]
    C -->|Converts to appInfo| G[appFindOutput]
    D -->|Converts to appInfo| H[appFrontmostOutput]

    subgraph MCPServer
        B
        C
        D
        K
        F
        G
        H
    end

    subgraph Frida Binding Layer
        E
    end
```
**Diagram: Application Tool Interaction Flow**

Sources:
- [internal/mcpserver/applications.go]()
- [internal/frida/application.go]()

---

# Page: Session, Memory, Module & Thread Tools

# Session, Memory, Module & Thread Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/mcpserver/memory.go](internal/mcpserver/memory.go)
- [internal/mcpserver/modules.go](internal/mcpserver/modules.go)
- [internal/mcpserver/sessions.go](internal/mcpserver/sessions.go)
- [internal/mcpserver/threads.go](internal/mcpserver/threads.go)

</details>



This page documents the implementation and state handling for session management (`session_attach`, `session_detach`, `session_eval`), memory operations (`memory_read`, `memory_write`), module enumeration (`module_list`), and thread inspection (`thread_list`) within the `super-trouper` MCP server layer.

---

## 1. Session State Handling & Tool Lifecycle

Sessions bridge an MCP client connection to a target process running on a Frida device. The server tracks active sessions in memory using the `sessionState` struct, which stores the owning device handle, the underlying `frida.Session` pointer, the process ID (`PID`), and a lazily-initialized persistent `frida.Evaluator`.

### Session State Data Structure

A session's internal state is represented by `sessionState` [internal/mcpserver/sessions.go:17-22]():

```go
type sessionState struct {
	deviceHandle string           // Handle of the owning device.
	session      *frida.Session   // Underlying Frida session.
	pid          uint             // PID of the attached process.
	evaluator    *frida.Evaluator // Persistent evaluator, created lazily by the 'session_eval' tool.
}
```

Sessions are managed within `MCPServer` via an internal map guarded by a mutex. State lookups are performed using `lookupSessionState` [internal/mcpserver/sessions.go:48-55](). If a session handle cannot be found, an error is returned.

### Lazy Evaluator Initialization

To support JavaScript evaluation, memory inspection, module listing, and thread enumeration without bootstrapping a new script engine for every call, the server maintains a persistent evaluator inside the `sessionState`. The evaluator is instantiated lazily via `sessionEvaluator` or `sessionEvaluatorLocked` [internal/mcpserver/sessions.go:57-86]() on the first invocation that requires JavaScript execution:

```go
func (s *MCPServer) sessionEvaluatorLocked(ctx context.Context, handle string) (*frida.Evaluator, error) {
	state, err := s.lookupSessionState(handle)
	if err != nil {
		return nil, err
	}

	if state.evaluator == nil {
		evaluator, err := s.manager.NewEvaluator(ctx, state.session, allBridgePackages())
		if err != nil {
			return nil, fmt.Errorf("create evaluator: %w", err)
		}
		state.evaluator = evaluator
	}

	return state.evaluator, nil
}
```

### Session Tools Implementation

- **`session_attach`**: Attaches to a process by either `PID` or case-insensitive `Name`. When matching by name, an optional `wait_ms` timeout can be provided [internal/mcpserver/sessions.go:102-172](). Upon successful attachment via `state.device.Attach`, a UUID handle is generated and registered in `s.sessions`.
- **`session_detach`**: Detaches from an active session, iterates through active scripts associated with the session handle to clean them up, deletes the session from `s.sessions`, and tears down the underlying Frida session [internal/mcpserver/sessions.go:182-206]().

### Diagram: Session Lifecycle Mapping

Title: "Session Lifecycle - Natural Language Space to Code Entity Space"

```mermaid
graph TD
    NL_Attach[""Natural Language: session_attach""] --> Code_Attach[""MCPServer.sessionAttach""]
    NL_Detach[""Natural Language: session_detach""] --> Code_Detach[""MCPServer.sessionDetach""]
    NL_Eval[""Natural Language: session_eval""] --> Code_Eval[""MCPServer.sessionEvaluatorLocked""]

    Code_Attach --> State_Reg[""MCPServer.sessions map (sessionState)""]
    Code_Detach --> State_Del[""sessionState.session.Close & delete(s.sessions)""]
    Code_Eval --> Evaluator_Init[""frida.Manager.NewEvaluator""]

    State_Reg --> Frida_Session[""frida.Session""]
    Evaluator_Init --> Frida_Eval[""frida.Evaluator""]

    subschain[""Code Entity Space""]
    Code_Attach
    Code_Detach
    Code_Eval
    State_Reg
    State_Del
    Evaluator_Init
    Frida_Session
    Frida_Eval
end
```

Sources: `internal/mcpserver/sessions.go`

---

## 2. Memory Tools (`memory_read`, `memory_write`)

Memory inspection and modification tools permit direct interaction with the virtual address space of the attached process.

### Address Parsing and Input Validation

Hexadecimal addresses are normalized and parsed via `parseHexAddress`, which strips optional `0x` prefixes and parses strings as base-16 unsigned 64-bit integers [internal/mcpserver/memory.go:43-55]().

### `memory_read` Implementation

The `memoryRead` handler validates formatting constraints, enforces a maximum count of `4096` bytes (defaulting to `256` bytes if unspecified), and retrieves memory using the session's persistent evaluator [internal/mcpserver/memory.go:72-141]():

1. **Format Validation**: Accepts `hex` (default), `base64`, `utf8`, or `cstring` [internal/mcpserver/memory.go:73-78]().
2. **Evaluator Read**: Calls `evaluator.ReadMemory(ctx, address, int(count))` [internal/mcpserver/memory.go:103-106]().
3. **Post-processing**: Converts raw bytes based on the selected output format:
   - `hex`: Encodes via `hex.EncodeToString` [internal/mcpserver/memory.go:109]().
   - `base64`: Encodes via `base64.StdEncoding.EncodeToString` [internal/mcpserver/memory.go:114]().
   - `utf8`: Decodes valid UTF-8 runes up to the first invalid byte sequence [internal/mcpserver/memory.go:116-129]().
   - `cstring`: Truncates at the first `NUL` byte (`0x00`) and validates UTF-8 [internal/mcpserver/memory.go:131-137]().

### `memory_write` Implementation

The `memoryWrite` handler decodes input bytes given in either hex (default) or base64 encoding [internal/mcpserver/memory.go:156-214](). 
- Input payloads are restricted to a maximum of `4096` decoded bytes (or `8192` hex characters).
- Memory patching on write-protected code pages will fail via underlying OS segment protections exposed through `evaluator.WriteMemory(ctx, address, raw)` [internal/mcpserver/memory.go:35-40, 213-216]().

### Diagram: Memory Tool Execution Flow

Title: "Memory Read and Write Execution Flow"

```mermaid
graph TD
    MCPServer_Read[""MCPServer.memoryRead""] --> Parse_Addr[""parseHexAddress""]
    MCPServer_Write[""MCPServer.memoryWrite""] --> Parse_Addr

    Parse_Addr --> Get_Eval[""MCPServer.sessionEvaluator""]

    Get_Eval --> Eval_Read[""frida.Evaluator.ReadMemory""]
    Get_Eval --> Eval_Write[""frida.Evaluator.WriteMemory""]

    Eval_Read --> Format_Bytes[""Format output: hex, base64, utf8, cstring""]
    Eval_Write --> Return_Written[""Return written byte count""]
    Format_Bytes --> Return_Read[""Return memoryReadOutput""]

    subsmem[""Code Entity Space""]
    MCPServer_Read
    MCPServer_Write
    Parse_Addr
    Get_Eval
    Eval_Read
    Eval_Write
    Format_Bytes
end
```

Sources: `internal/mcpserver/memory.go`

---

## 3. Module Listing Tool (`module_list`)

The `module_list` tool enumerates, filters, and paginates loaded dynamic libraries and binaries within the target process [internal/mcpserver/modules.go:22-30]().

### Template-Driven JavaScript Generation

Instead of raw string concatenations, module filtering is performed directly within the target process context using a precompiled `fasttemplate` template named `moduleListTemplate` [internal/mcpserver/modules.go:33-65](). 

The template evaluates `Process.enumerateModules()`, applies case-insensitive substring matching on module `name` or `path`, handles pagination through `offset` and `limit`, and projects either `summary` or `full` metadata structs [internal/mcpserver/modules.go:36-61]().

### Pagination and Detail Parameters

- **Limits**: Bypassing default limits (`64` items) is constrained by a maximum bound of `500` items (`maxModuleListLimit`) [internal/mcpserver/modules.go:15-17]().
- **Detail Levels**:
  - `summary`: Returns canonical `name` and base address (`base`) [internal/mcpserver/modules.go:56-59]().
  - `full`: Includes module `size` and filesystem `path` (`moduleDetailFull`) [internal/mcpserver/modules.go:51-55]().

Sources: `internal/mcpserver/modules.go`

---

## 4. Thread Listing Tool (`thread_list`)

The `thread_list` tool enumerates OS threads running in the attached process, extracting thread state and instruction pointers [internal/mcpserver/threads.go:10-17]().

### Implementation Details

`threadList` obtains the persistent evaluator via `s.sessionEvaluator(ctx, in.Session)` and executes a JavaScript snippet evaluating `Process.enumerateThreads()` [internal/mcpserver/threads.go:37-53]():

```javascript
Process.enumerateThreads().map(thread => ({
    id: thread.id,
    state: thread.state,
    pc: thread.context.pc.toString()
}))
```

The resulting JSON payload is unmarshaled directly into a slice of `threadInfo` structures containing the OS-specific thread ID (`ID`), execution `State`, and program counter (`PC`) [internal/mcpserver/threads.go:19-24]().

Sources: `internal/mcpserver/threads.go`

---

# Page: Script & Package Tools

# Script & Package Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/mcpserver/bridges.go](internal/mcpserver/bridges.go)
- [internal/mcpserver/packages.go](internal/mcpserver/packages.go)
- [internal/mcpserver/scripts.go](internal/mcpserver/scripts.go)
- [main.go](main.go)

</details>



## Purpose and Scope

This page documents the script management, messaging, language bridge, and package management tools exposed by the MCP server (`internal/mcpserver`). These tools allow coding agents to create, load, unload, interact with, and close Frida scripts within target sessions, inspect available language bridges (`objc`, `java`, `swift`), and manage npm packages in Super Trouper's shared Frida workspace.

Sources: [internal/mcpserver/scripts.go:1-70](), [internal/mcpserver/packages.go:1-26]()

---

## Script Lifecycle & Management Tools

The script tool group (`addScriptsTools`) registers seven core MCP tools that map incoming agent requests to underlying Frida script operations and server-side state tracking [internal/mcpserver/scripts.go:25-70](). 

### Key Functions and Data Structures

* `scriptState`: Tracks the owning `sessionHandle` and the pointer to the underlying `frida.Script` [internal/mcpserver/scripts.go:19-22]().
* `lookupScriptState`: Retrieves a `scriptState` entry by its handle while holding the server mutex [internal/mcpserver/scripts.go:72-81]().
* `script_create`: Validates the optional runtime (`default`, `qjs`, `v8`), validates requested language bridges, invokes workspace script bundling, creates the script via the session, and registers it under a new UUID handle [internal/mcpserver/scripts.go:111-165]().
* `script_load`: Loads an existing unloaded script into the target process [internal/mcpserver/scripts.go:176-193]().

### Natural Language Space to Code Entity Space: Script Lifecycle

The following diagram maps the high-level tool requests from coding agents to their concrete Go functions and data structures inside `internal/mcpserver`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Create[""CreateScriptTool (script_create)""]
        NL_Load[""LoadScriptTool (script_load)""]
        NL_Unload[""UnloadScriptTool (script_unload)""]
        NL_Close[""CloseScriptTool (script_close)""]
    end

    subgraph "CodeEntitySpace"
        S_Create["mcpserver.scriptCreate()"]
        S_Load["mcpserver.scriptLoad()"]
        S_Unload["mcpserver.scriptUnload()"]
        S_Close["mcpserver.scriptClose()"]
        State["mcpserver.scriptState"]
        Lookup["mcpserver.lookupScriptState()"]
    end

    NL_Create --> S_Create
    NL_Load --> S_Load
    NL_Unload --> S_Unload
    NL_Close --> S_Close

    S_Create --> State
    S_Load --> Lookup
    S_Unload --> Lookup
    S_Close --> Lookup
```

Sources: [internal/mcpserver/scripts.go:19-193]()

---

## Language Bridges & Script Compilation

Scripts can expose runtime language bridges by specifying them during creation. The server validates these bridges against a static registry of supported environments before passing package requirements to the Frida build pipeline [internal/mcpserver/bridges.go:18-58]().

### Supported Bridges

| Bridge Name | Package Name | Exposed Global | Target Environment |
| :--- | :--- | :--- | :--- |
| `objc` | `frida-objc-bridge` | `ObjC` | iOS and macOS targets [internal/mcpserver/bridges.go:19-21]() |
| `java` | `frida-java-bridge` | `Java` | Android and JVM targets [internal/mcpserver/bridges.go:22-26]() |
| `swift` | `frida-swift-bridge` | `Swift` | Swift runtime targets [internal/mcpserver/bridges.go:27-31]() |

### Bridge Validation and Listing

* `validateBridges`: Iterates through requested bridge names, checks for duplicates, verifies existence in `supportedBridges`, and returns a slice of `frida.PackageInfo` structures [internal/mcpserver/bridges.go:35-58]().
* `script_bridge_list`: Exposes `allBridgePackages`, returning all supported language bridge metadata to coding agents [internal/mcpserver/scripts.go:64-70](), [internal/mcpserver/bridges.go:60-70]().

### Natural Language Space to Code Entity Space: Bridge & Script Creation Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent[""CodingAgent""]
        ReqBridge[""ListBridges (script_bridge_list)""]
        ReqCreate[""CreateScript (script_create)""]
    end

    subgraph "CodeEntitySpace"
        BridgeMap["mcpserver.supportedBridges"]
        Validate["mcpserver.validateBridges()"]
        BuildScript["frida.Manager.BuildScript()"]
        CreateScript["frida.Session.CreateScript()"]
    end

    Agent --> ReqBridge
    Agent --> ReqCreate
    ReqBridge --> BridgeMap
    ReqCreate --> Validate
    Validate --> BuildScript
    BuildScript --> CreateScript
```

Sources: [internal/mcpserver/bridges.go:1-70](), [internal/mcpserver/scripts.go:64-165]()

---

## Shared Workspace Package Tools

Super Trouper maintains a shared Frida workspace where npm packages can be installed and resolved during script bundling [internal/mcpserver/packages.go:12-26]().

### Tool Implementation

* `package_install`: Fetches the package manager instance via `s.manager.PackageManager()` and installs packages using `frida.WithInstallPackageWithNameAndVersion` [internal/mcpserver/packages.go:38-52]().
* `package_list`: Retrieves direct npm packages declared or resolved in the shared workspace through `pm.ListPackages()`, mapping them into `packageEntry` objects containing package names and resolved versions [internal/mcpserver/packages.go:69-93]().

Sources: [internal/mcpserver/packages.go:1-93]()

---

# Page: Pattern Project Tools

# Pattern Project Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/pattern_compiler.go](internal/frida/pattern_compiler.go)
- [internal/mcpserver/patterns.go](internal/mcpserver/patterns.go)

</details>



## Purpose and Scope

Section 2.5 covers the pattern project subsystem within the `super-trouper` MCP server (`internal/mcpserver/patterns.go`) and its corresponding lower-level Frida bindings (`internal/frida/pattern_compiler.go`). This subsystem allows coding agents to manage, persist, compile, and decode structural binary patterns (written in `.hexpat` or `.pat` Pattern Language / ImHex format) against active process memory snapshots. 

Managed pattern projects reside under the shared workspace directory `patterns/<handle>/`, containing a `manifest.json` file and relative source files `[internal/mcpserver/patterns.go:22-35]()`.

Sources: `[internal/mcpserver/patterns.go:22-35](), [internal/frida/pattern_compiler.go:38-43]()`

---

## Pattern Project Architecture & Lifecycle

The pattern tooling bridges high-level Model Context Protocol (MCP) tool requests with native Frida pattern compiler facilities. Projects are uniquely identified by a UUID handle and maintain compiled bytecode modules cached per target architecture and platform.

Title: "Pattern Project Tool to Code Entity Architecture"
```mermaid
graph TD
    UserReq["User MCP Request"] --> MCPLayer["mcpserver.addPatternsTools()"]
    MCPLayer --> CreateTool["patternCreate() / pattern_create"]
    MCPLayer --> DescribeTool["patternDescribe() / pattern_describe"]
    MCPLayer --> DecodeTool["patternDecode() / pattern_decode"]
    
    CreateTool --> ProjPersist["Project Persistence (patterns/<handle>/manifest.json)"]
    ProjPersist --> StateMap["MCPServer.patterns map[string]*patternState"]
    
    DescribeTool --> Compiler["frida.PatternCompiler.Compile()"]
    DecodeTool --> Compiler
    
    Compiler --> CGOBridge["C.frida_pattern_compiler_compile_sync()"]
    CGOBridge --> FridaDevKit["Frida Core DevKit FridaPatternCompiler"]
    FridaDevKit --> Mod["frida.PatternModule"]
```
Sources: `[internal/mcpserver/patterns.go:44-78](), [internal/frida/pattern_compiler.go:107-213]()`

---

## Project Persistence & State Model

Each managed pattern project is tracked via two core Go types: `patternProject` (representing serialized metadata stored on disk) and `patternState` (representing active runtime state, including cached compiled modules) `[internal/mcpserver/patterns.go:28-41]()`.

### Data Structures

*   `patternProject`: Holds the unique `Handle`, human-readable `Name`, relative `Entrypoint`, and a list of relative `Files` `[internal/mcpserver/patterns.go:28-34]()`.
*   `patternState`: Embeds the `patternProject` and maps target specifications to compiled `frida.PatternModule` instances (`map[string]*frida.PatternModule`) `[internal/mcpserver/patterns.go:38-41]()`.
*   `MCPServer.patterns`: A thread-safe map protected by the server mutex `s.mu`, mapping handles to `patternState` pointers.

Sources: `[internal/mcpserver/patterns.go:28-41]()`

---

## MCP Tool Implementations

The MCP server registers six pattern tools via `addPatternsTools` `[internal/mcpserver/patterns.go:44-78]()`:

| Tool Name | Handler Function | Description |
| :--- | :--- | :--- |
| `pattern_create` | `s.patternCreate` | Creates a managed project from `.hexpat` or `.pat` sources, writing them to disk `[internal/mcpserver/patterns.go:45-49]()`. |
| `pattern_delete` | `s.patternDelete` | Removes a managed project directory and releases compiled modules `[internal/mcpserver/patterns.go:51-54]()`. |
| `pattern_list` | `s.patternList` | Enumerates all active managed pattern projects `[internal/mcpserver/patterns.go:56-59]()`. |
| `pattern_read` | `s.patternRead` | Retrieves the text content of a single source file from a project `[internal/mcpserver/patterns.go:61-64]()`. |
| `pattern_describe` | `s.patternDescribe` | Compiles a pattern project for an attached target, yielding types and diagnostics `[internal/mcpserver/patterns.go:66-70]()`. |
| `pattern_decode` | `s.patternDecode` | Reads up to 1 MiB from target memory and decodes it against the compiled pattern `[internal/mcpserver/patterns.go:72-77]()`. |

Sources: `[internal/mcpserver/patterns.go:44-78]()`

---

## Compilation Pipeline & Native CGO Integration

Lower-level compilation is managed by `frida.PatternCompiler`, which wraps the native `FridaPatternCompiler` object provided by the Frida Core DevKit `[internal/frida/pattern_compiler.go:38-43]()`.

Title: "Pattern Compilation and Decoding Flow"
```mermaid
graph TD
    Client["patternDescribe() or patternDecode()"] --> LockState["MCPServer.mu & PatternCompiler.mu Lock"]
    LockState --> CheckClosed["Check Closed Status"]
    CheckClosed --> WorkspaceLock["workspaceMu.RLock()"]
    WorkspaceLock --> BuildOpts["Construct C.FridaPatternCompileOptions"]
    BuildOpts --> CallSync["C.frida_pattern_compiler_compile_sync()"]
    CallSync --> CheckErr["consumeGError()"]
    CheckErr --> ReturnModule["NewPatternModule(handle)"]
```
Sources: `[internal/frida/pattern_compiler.go:107-213]()`

### Key Compilation Functions

*   `newPatternCompiler(workspaceMu *sync.RWMutex)`: Instantiates a native pattern compiler via `C.frida_pattern_compiler_new()` `[internal/frida/pattern_compiler.go:45-55]()`.
*   `PatternCompiler.Compile(ctx context.Context, entrypoint string, opts ...PatternCompileOption)`: Compiles an entrypoint file with optional project roots, target platform, CPU architecture, and preprocessor definitions (`WithPatternCompileDefines`) `[internal/frida/pattern_compiler.go:107-213]()`.
*   `PatternCompiler.close()`: Safely releases native references (`C.frida_unref`) under mutex protection `[internal/frida/pattern_compiler.go:57-73]()`.

Sources: `[internal/frida/pattern_compiler.go:38-73](), [internal/frida/pattern_compiler.go:107-213]()`

---

# Page: CodeShare & Status Tools

# CodeShare & Status Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/codeshare/codeshare.go](internal/codeshare/codeshare.go)
- [internal/codeshare/project.go](internal/codeshare/project.go)
- [internal/mcpserver/codeshare.go](internal/mcpserver/codeshare.go)
- [internal/mcpserver/status.go](internal/mcpserver/status.go)

</details>



## Purpose and Scope

This page documents the implementation of the Frida CodeShare API client and the Frida metadata status tools exposed by the Super Trouper Model Context Protocol (MCP) server. These components reside primarily in the `internal/codeshare` package [internal/codeshare/codeshare.go:1-198]() and are exposed through tool registrations in `internal/mcpserver` [internal/mcpserver/codeshare.go:1-115](), [internal/mcpserver/status.go:1-63](). They enable coding agents to search, query, and fetch scripts from Frida CodeShare (`https://codeshare.frida.re`), inspect the runtime version of the linked Frida Core binary, and retrieve documentation references.

---

## CodeShare Client Architecture

The `codeshare.CodeShare` client handles HTTP requests against the Frida CodeShare REST API. It supports customizable HTTP clients via functional options and handles response decoding and error propagation.

### Core Structures and Options

The `CodeShare` struct manages an underlying HTTP client [internal/codeshare/codeshare.go:25-28](). Clients are instantiated using `codeshare.New()`, which accepts functional options like `codeshare.WithHTTPClient()` [internal/codeshare/codeshare.go:30-54](). 

Projects returned from the API are represented by the `codeshare.Project` struct, which captures project metadata such as identifier, name, description, owner, slug, Frida version, likes, and optional JavaScript source code [internal/codeshare/project.go:4-13]().

```mermaid
graph TD
    sub5["Natural Language: Search or Fetch CodeShare Script"] -->|Invokes Tool| sub6["MCPServer.codeShareSearch"]
    sub6 -->|Calls Client Method| sub7["CodeShare.Search"]
    sub7 -->|HTTP GET Request| sub8["http.Client.Do"]
    sub8 -->|Decodes JSON| sub9["codeshare.Project"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Title: CodeShare Query Data Flow*

Sources: [internal/codeshare/codeshare.go:25-54](), [internal/codeshare/project.go:4-13](), [internal/codeshare/codeshare.go:167-198]()

### API Methods

The `CodeShare` client provides three primary remote query operations:
1. `Search(ctx context.Context, query string, opts ...SearchOption) ([]Project, error)`: Performs a GET request against `https://codeshare.frida.re/api/projects/search?%s` matching the query against project names, descriptions, and source code [internal/codeshare/codeshare.go:17](), [internal/codeshare/codeshare.go:69-100]().
2. `Popular(ctx context.Context, opts ...PopularOption) ([]Project, error)`: Fetches top projects from `https://codeshare.frida.re/api/projects/popular?%s` [internal/codeshare/codeshare.go:18](), [internal/codeshare/codeshare.go:115-145]().
3. `Project(ctx context.Context, owner string, slug string) (Project, error)`: Fetches a specific project including its JavaScript source code from `https://codeshare.frida.re/api/project/%s/%s/` [internal/codeshare/codeshare.go:19](), [internal/codeshare/codeshare.go:147-164]().

If a project cannot be found, `fetch()` returns `codeshare.ErrNotFound` [internal/codeshare/codeshare.go:12-13](), [internal/codeshare/codeshare.go:183-185]().

Sources: [internal/codeshare/codeshare.go:12-20](), [internal/codeshare/codeshare.go:69-164](), [internal/codeshare/codeshare.go:167-198]()

---

## CodeShare MCP Tool Registrations

The `MCPServer` registers CodeShare tools in `addCodeShareTools()` [internal/mcpserver/codeshare.go:13-33](). These tools bridge natural language execution requests from LLM agents to the `codeshare.CodeShare` client instance.

```mermaid
graph TD
    sub1["Natural Language Space"] -->|User Prompt| sub2["MCPServer.addCodeShareTools"]
    sub2 -->|Registers Tools| sub3["codeshare_search"]
    sub2 -->|Registers Tools| sub4["codeshare_popular"]
    sub2 -->|Registers Tools| sub5["codeshare_project"]
    sub3 -->|Executes Handler| sub6["MCPServer.codeShareSearch"]
    sub4 -->|Executes Handler| sub7["MCPServer.codeSharePopular"]
    sub5 -->|Executes Handler| sub8["MCPServer.codeShareProject"]
    sub6 -->|Calls API| sub9["codeshare.CodeShare.Search"]
    sub7 -->|Calls API| sub10["codeshare.CodeShare.Popular"]
    sub8 -->|Calls API| sub11["codeshare.CodeShare.Project"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Title: CodeShare Tools Architecture and Routing*

Sources: [internal/mcpserver/codeshare.go:13-33](), [internal/mcpserver/codeshare.go:47-62](), [internal/mcpserver/codeshare.go:75-90](), [internal/mcpserver/codeshare.go:104-115]()

### Tool Definitions

- **`codeshare_search`**: Searches CodeShare for entries matching the input query string [internal/mcpserver/codeshare.go:16-19](). Accepts `codeShareSearchInput` containing `query` and an optional `limit` [internal/mcpserver/codeshare.go:35-39](), returning `codeShareSearchOutput` [internal/mcpserver/codeshare.go:41-44]().
- **`codeshare_popular`**: Lists the most popular projects on CodeShare [internal/mcpserver/codeshare.go:21-25](). Accepts `codeSharePopularInput` with an optional `limit` [internal/mcpserver/codeshare.go:64-67](), returning `codeSharePopularOutput` [internal/mcpserver/codeshare.go:69-72]().
- **`codeshare_project`**: Retrieves the detailed project representation, including the JavaScript source code [internal/mcpserver/codeshare.go:27-32](). Accepts `codeShareProjectInput` with `owner` and `slug` [internal/mcpserver/codeshare.go:92-96](), returning `codeShareProjectOutput` [internal/mcpserver/codeshare.go:98-101](). Translates `codeshare.ErrNotFound` into a clear error response [internal/mcpserver/codeshare.go:107-109]().

Sources: [internal/mcpserver/codeshare.go:13-115]()

---

## Frida Status & Documentation Metadata Tools

The metadata and status tools expose information about the underlying Frida Core binary linked via CGO and provide pointers to documentation and version-matched source code repositories [internal/mcpserver/status.go:1-63]().

### Registered Status Tools

The `MCPServer` registers these tools in `addStatusTools()` [internal/mcpserver/status.go:20-33]():
- **`frida_version`**: Returns the version string of the linked Frida Core library by querying `frida.Version()` [internal/mcpserver/status.go:23-26](), [internal/mcpserver/status.go:43-46]().
- **`frida_documentation`**: Returns URLs for the Frida JavaScript API documentation and the version-matched GumJS source tree corresponding to `frida.Version()` [internal/mcpserver/status.go:28-32](), [internal/mcpserver/status.go:57-63]().

```mermaid
graph TD
    sub1["Natural Language Space"] -->|Query Frida Version| sub2["MCPServer.addStatusTools"]
    sub2 -->|Registers| sub3["frida_version"]
    sub2 -->|Registers| sub4["frida_documentation"]
    sub3 -->|Invokes Handler| sub5["MCPServer.fridaVersion"]
    sub4 -->|Invokes Handler| sub6["MCPServer.fridaDocumentation"]
    sub5 -->|Reads Version| sub7["frida.Version"]
    sub6 -->|Formats URLs| sub8["fridaDocumentationURL"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Title: Status Tools Mapping and Execution*

Sources: [internal/mcpserver/status.go:20-63]()

### Constants and Data Structures

- `fridaDocumentationURL`: Points to `https://frida.re/docs/javascript-api/` [internal/mcpserver/status.go:13-14]().
- `fridaVersionedAPISourceURL`: Template pointing to `https://github.com/frida/frida-gum/tree/%s/bindings/gumjs` populated with the active Frida runtime version [internal/mcpserver/status.go:16-17](), [internal/mcpserver/status.go:61]().

Sources: [internal/mcpserver/status.go:12-18](), [internal/mcpserver/status.go:35-63]()

---

# Page: Frida Binding Layer

# Frida Binding Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/device_type.go](internal/frida/device_type.go)
- [internal/frida/export.go](internal/frida/export.go)
- [internal/frida/library.go](internal/frida/library.go)
- [internal/frida/manager.go](internal/frida/manager.go)

</details>



The `internal/frida` package provides a CGO wrapper around the Frida Core DevKit, enabling Super Trouper to interact with Frida's powerful dynamic instrumentation capabilities. This layer is responsible for managing the lifecycle of Frida resources, from device enumeration and process attachment to script compilation and execution. It bridges the Go application logic with the underlying C-based Frida library.

This page offers a high-level overview of the `internal/frida` package's structure and its key components. For detailed information on each sub-topic, refer to the linked child pages.

## Manager & Library Lifecycle

The `Manager` struct [internal/frida/manager.go:28-38]() is the central entry point for interacting with the Frida binding layer. It owns a native Frida device manager (`*C.FridaDeviceManager`) and manages the lifecycle of various Frida-related subsystems, such as the package manager, compiler, and pattern compiler. The `Manager` handles the initialization and deinitialization of the underlying Frida library, ensuring that resources are properly acquired and released. It also tracks active `Device` instances created through it.

For details on how the `Manager` is initialized, how it enumerates devices, handles remote devices, resolves the workspace root, and manages lazy subsystems and reference-counted library initialization, see [Manager & Library Lifecycle](#3.1).

Sources:
- [internal/frida/manager.go:28-38]()
- [internal/frida/manager.go:49-81]()
- [internal/frida/manager.go:83-141]()
- [internal/frida/library.go:23-35]()
- [internal/frida/library.go:37-48]()

## Devices, Processes & Applications

The Frida binding layer provides abstractions for interacting with Frida devices, processes, and applications. A `Device` wrapper encapsulates a native Frida device, allowing Super Trouper to query its parameters, attach to processes, and spawn, resume, or kill applications. It also supports enumerating processes and querying application details.

For a comprehensive understanding of the `Device` wrapper, including its parameters, methods for attaching to processes, spawning/resuming/killing applications, and how it handles process enumeration and application queries, see [Devices, Processes & Applications](#3.2).

Sources:
- [internal/frida/device_type.go:8-24]()
- [internal/frida/device_type.go:27-38]()
- [internal/frida/device_type.go:41-55]()

## Sessions, Scripts & Messaging

This section covers the core interaction with Frida's instrumentation capabilities: sessions and scripts. A `Session` wrapper represents an active Frida session on a target process, allowing scripts to be loaded and executed. The binding layer manages the lifecycle of these scripts, including message buffering and snapshot transport. It also defines how messages are exchanged between the injected script and the Go application.

For an in-depth look at the `Session` wrapper, the script lifecycle, message buffering, snapshot transport mechanisms, and the various script runtimes supported, see [Sessions, Scripts & Messaging](#3.3).

Sources:
- [internal/frida/export.go:18-34]()

## Persistent Evaluator

The `Persistent Evaluator` provides a Go API for executing JavaScript code within a Frida session. It leverages an embedded `evaluator.ts` script to handle requests and responses, enabling dynamic evaluation and memory manipulation (read/write operations). This component is crucial for agents that need to interact with the target process's memory or execute arbitrary JavaScript logic.

For details on the `Evaluator` Go API, the wire format for requests and responses, and how `eval`, memory read, and memory write operations are performed, see [Persistent Evaluator](#3.4).

## Compiler, Builds & Package Manager

The Frida binding layer integrates with `frida-compile` to build and manage Frida scripts. It includes a `Compiler` struct [internal/frida/manager.go:36]() responsible for compiling JavaScript and TypeScript sources into Frida-compatible scripts. The `PackageManager` [internal/frida/manager.go:35]() handles workspace npm package management and synchronization, ensuring that all necessary dependencies are available for script compilation.

For more information on `frida-compile` integration, the `BuildScript` process, and how workspace npm packages are managed and synchronized, see [Compiler, Builds & Package Manager](#3.5).

Sources:
- [internal/frida/manager.go:35]()
- [internal/frida/manager.go:36]()
- [internal/frida/manager.go:174-194]()
- [internal/frida/manager.go:197-219]()

## Pattern Compiler & Modules

This component focuses on the compilation and management of Hexpat/pat patterns, which are used for memory scanning and pattern matching. The `PatternCompiler` [internal/frida/manager.go:37]() handles the compilation of these patterns, and the binding layer manages the lifecycle and locking rules for pattern modules, including target ABI selection.

For a detailed explanation of Hexpat/pat compilation, target ABI selection, and the lifecycle and locking rules for pattern modules, see [Pattern Compiler & Modules](#3.6).

Sources:
- [internal/frida/manager.go:37]()
- [internal/frida/manager.go:221-238]()

## CGO Utilities & Conventions

The `internal/frida` package relies heavily on CGO for interoperability with the Frida Core library. This section outlines common utilities and conventions used for CGO interactions, such as `newCancellable` for context cancellation, `consumeGError` for error handling, and `GVariant` conversion for data exchange. It also details memory management and ownership rules crucial for safe C interop.

For a deeper dive into `newCancellable`, `consumeGError`, `GVariant` conversion, and the memory/ownership rules for C interop, see [CGO Utilities & Conventions](#3.7).

Sources:
- [internal/frida/manager.go:123]()
- [internal/frida/manager.go:128]()

## Frida Binding Layer Architecture

The following diagram illustrates the high-level architecture of the Frida Binding Layer and its key components.

```mermaid
graph TD
    subgraph "Super Trouper Application"
        A[Go Application Logic] --> B(internal/frida.Manager)
    end

    subgraph "internal/frida Package"
        B --> C{Frida Core DevKit}
        B --> D(internal/frida.Device)
        B --> E(internal/frida.PackageManager)
        B --> F(internal/frida.Compiler)
        B --> G(internal/frida.PatternCompiler)
        D --> H(internal/frida.Session)
        H --> I(internal/frida.Script)
        I --> J(internal/frida.Evaluator)
    end

    subgraph "Frida Core DevKit (C Library)"
        C --> K[frida_device_manager_new]
        C --> L[frida_device_manager_close_sync]
        C --> M[frida_init]
        C --> N[frida_deinit]
        C --> O[frida_version_string]
        C --> P[frida_device_type_local]
        C --> Q[frida_script_message_handler]
    end

    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [internal/frida/manager.go:28-38]()
- [internal/frida/manager.go:49-81]()
- [internal/frida/manager.go:83-141]()
- [internal/frida/library.go:19-20]()
- [internal/frida/library.go:29-32]()
- [internal/frida/library.go:44-47]()
- [internal/frida/device_type.go:28-30]()
- [internal/frida/export.go:18-34]()

## Manager Subsystem Initialization

This diagram illustrates how the `Manager` lazily initializes its various subsystems (PackageManager, Compiler, PatternCompiler) upon their first request.

```mermaid
graph TD
    A[NewManager()] --> B{Manager.manager initialized}
    B --> C{Manager.closed = false}

    subgraph "Lazy Initialization"
        C --> D{Manager.PackageManager() called}
        D -- "if Manager.packageManager == nil" --> E[newPackageManager()]
        E --> F[Manager.packageManager = packages]

        C --> G{Manager.Compiler() called}
        G -- "if Manager.compiler == nil" --> H[newCompiler()]
        H --> I[Manager.compiler = compiler]

        C --> J{Manager.PatternCompiler() called}
        J -- "if Manager.patternCompiler == nil" --> K[newPatternCompiler()]
        K --> L[Manager.patternCompiler = compiler]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [internal/frida/manager.go:174-194]()
- [internal/frida/manager.go:197-219]()
- [internal/frida/manager.go:221-238]()
- [internal/frida/manager.go:29-30]()
- [internal/frida/manager.go:51-53]()

---

# Page: Manager & Library Lifecycle

# Manager & Library Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/device_type.go](internal/frida/device_type.go)
- [internal/frida/export.go](internal/frida/export.go)
- [internal/frida/library.go](internal/frida/library.go)
- [internal/frida/manager.go](internal/frida/manager.go)

</details>



## Purpose and Scope

This page details the implementation of the Frida binding layer's core orchestration components located in `internal/frida`. It covers the reference-counted lifecycle of the underlying Frida native library, the construction and teardown of the `Manager` struct, workspace path resolution, lazy subsystem instantiation (`PackageManager`, `Compiler`, `PatternCompiler`), and device type abstractions [internal/frida/manager.go:27-238](), [internal/frida/library.go:1-48](), [internal/frida/device_type.go:1-55]().

Sources: [internal/frida/manager.go:27-238](), [internal/frida/library.go:1-48](), [internal/frida/device_type.go:1-55]()

---

## Reference-Counted Library Initialization

The Frida Core C library requires explicit global initialization and deinitialization (`C.frida_init()` and `C.frida_deinit()`). To safely manage this across multiple concurrent manager instances or test cycles, Super Trouper implements a reference-counted scheme using `libManagerCount` and `libManagerCountMu` [internal/frida/library.go:10-16]().

When a new manager calls `acquireLibrary()`, the reference count is incremented under mutex protection [internal/frida/library.go:24-35](). If the count transitions from `0`, `C.frida_init()` is invoked [internal/frida/library.go:29-32](). Conversely, when `releaseLibrary()` is called during manager closure, the count decrements, triggering `C.frida_deinit()` when it drops back to `0` [internal/frida/library.go:38-48]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    A["acquireLibrary()"] --> B{"libManagerCount == 0?"}
    B -- Yes --> C["C.frida_init()"]
    B -- No --> D["libManagerCount++"]
    C --> D
    
    E["releaseLibrary()"] --> F["libManagerCount--"]
    F --> G{"libManagerCount == 0?"}
    G -- Yes --> H["C.frida_deinit()"]
    G -- No --> I["Done"]
    end
```
*Diagram 1: Reference-Counted Library Initialization Flow*

Sources: [internal/frida/library.go:10-48]()

---

## The `Manager` Struct and Lifecycle

The `Manager` struct owns a native `*C.FridaDeviceManager` instance, tracks active devices spawned or connected through it, and coordinates access to shared workspace paths and compilers [internal/frida/manager.go:27-38]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    NM["NewManager()"] --> AC["acquireLibrary()"]
    AC --> FDM["C.frida_device_manager_new()"]
    FDM --> MStruct["Manager"]
    
    MStruct --> CL["Close(ctx)"]
    CL --> CC["newCancellable(ctx)"]
    CC --> FDC["C.frida_device_manager_close_sync()"]
    FDC --> UF["C.frida_unref()"]
    UF --> RL["releaseLibrary()"]
    end
```
*Diagram 2: Manager Construction and Teardown Flow*

### Construction and Options
`NewManager()` accepts functional options like `WithManagerLogger()` to inject custom `*slog.Logger` instances [internal/frida/manager.go:40-81](). It ensures the native library is initialized via `acquireLibrary()` before allocating the underlying `C.FridaDeviceManager` [internal/frida/manager.go:64-68]().

### Teardown and Active Devices
`Close(ctx)` safely releases native resources [internal/frida/manager.go:84-142](). It checks for leaked active devices (`m.devices`), logging an error if any remain [internal/frida/manager.go:99-102](). It then tears down any lazily initialized subsystems (`packageManager`, `compiler`, `patternCompiler`) [internal/frida/manager.go:104-120](), executes a synchronous close on the native device manager using a cancellable context [internal/frida/manager.go:122-131](), unreferences the pointer [internal/frida/manager.go:136](), and releases the library reference [internal/frida/manager.go:139]().

Sources: [internal/frida/manager.go:27-142]()

---

## Workspace Root Resolution

Workspace and build operations utilize a shared directory structure resolved by `WorkspaceRoot(projectRoot string)` [internal/frida/manager.go:153-171](). 

If `projectRoot` is empty, it falls back to the user cache directory retrieved via `os.UserCacheDir()`, appending `super-trouper/frida/<Version>()` [internal/frida/manager.go:155-163](). It ensures the directory tree exists with `0700` permissions by calling `os.MkdirAll()` [internal/frida/manager.go:166]().

Sources: [internal/frida/manager.go:153-171]()

---

## Lazy Subsystems

To optimize startup performance and resource usage, components such as package management, script compilation, and pattern compilation are initialized lazily on first access [internal/frida/manager.go:174-238]().

All lazy initializations are guarded by `m.mu` and share a common `m.workspaceMu` read-write mutex to prevent race conditions across build tasks [internal/frida/manager.go:34]().

- **`PackageManager()`**: Instantiates `newPackageManager()` [internal/frida/manager.go:174-195]().
- **`Compiler()`**: Instantiates `newCompiler()` using the native device manager reference [internal/frida/manager.go:197-219]().
- **`PatternCompiler()`**: Instantiates `newPatternCompiler()` [internal/frida/manager.go:221-238]().

Sources: [internal/frida/manager.go:34-38], [internal/frida/manager.go:174-238]()

---

## Device Enumeration & Remote Devices

Frida discovers devices across multiple scopes, mapped to the Go `DeviceType` type (`DeviceTypeLocal`, `DeviceTypeRemote`, `DeviceTypeUSB`, `DeviceTypeUnknown`) [internal/frida/device_type.go:8-24]().

The helper functions `deviceTypeFromFrida()` and `deviceTypeToFrida()` translate between native `C.FridaDeviceType` values and the Go type definitions [internal/frida/device_type.go:26-55](). Active devices created by a manager are tracked in its `m.devices` map and unregistered when closed via `releaseDevice()` [internal/frida/manager.go:33](), [internal/frida/manager.go:145-150]().

Sources: [internal/frida/manager.go:33](), [internal/frida/manager.go:145-150](), [internal/frida/device_type.go:1-55]()

---

# Page: Devices, Processes & Applications

# Devices, Processes & Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/application.go](internal/frida/application.go)
- [internal/frida/application_scope.go](internal/frida/application_scope.go)
- [internal/frida/device.go](internal/frida/device.go)
- [internal/frida/process.go](internal/frida/process.go)
- [internal/frida/script_runtime.go](internal/frida/script_runtime.go)
- [internal/mcpserver/applications.go](internal/mcpserver/applications.go)

</details>



This page details the implementation of the `Device` wrapper within the Frida binding layer (`internal/frida`), covering device connection management, system parameter queries, process enumeration and matching, application queries with granular scopes, and process attachment semantics.

---

## 1. Device Wrapper Architecture & Lifecycle

The `Device` type encapsulates a native `*C.FridaDevice` handle, maintaining thread safety via a `sync.Mutex` and tracking active process sessions in a map keyed by process ID (`PID`) [internal/frida/device.go:20-31](). 

Instances are constructed via `newDevice`, which extracts metadata (`id`, `name`, and transport `dtype`) from the underlying native handle [internal/frida/device.go:34-45](). The `Close` method releases the native handle via `C.frida_unref`, deregisters the device from its parent `Manager`, and enforces that all active child sessions have terminated [internal/frida/device.go:47-76]().

```mermaid
graph TD
  A["Manager"] -->|"newDevice()"*| B["Device"]
  B -->|"sync.Mutex mu"| C["Closed Flag & State"]
  B -->|"C.FridaDevice handle"| D["Frida Core DevKit"]
  B -->|"sessions map[uint]*Session"| E["Active Sessions"]
  B -->|"Close()"*| F["C.frida_unref() & manager.releaseDevice()"]

  subclass B DeviceNode
```
*Figure 1: Natural Language to Code Entity Space - Device struct initialization and teardown architecture.*

Sources: `internal/frida/device.go`

---

## 2. Device Parameters & Connection State

The `Device` wrapper provides methods to inspect system properties and connection health:

* **System Parameters (`Params`)**: Queries operating system details, platform configuration, and access levels by invoking `C.frida_device_query_system_parameters_sync` under a cancellable context [internal/frida/device.go:103-123](). The returned GLib hash table (`GHashTable`) is iterated to extract key-value pairs into a native Go `map[string]any` via `valueFromVariant` [internal/frida/device.go:133-144]().
* **Connection Status (`IsLost`)**: Checks whether the underlying transport connection to the device has dropped by calling `C.frida_device_is_lost` [internal/frida/device.go:149-161]().

Sources: `internal/frida/device.go`

---

## 3. Process Enumeration & Matching

Running processes are modeled using the `Process` struct containing a `PID` and a `Name` [internal/frida/process.go:15-19](). 

Process operations include:
1. **`ListProcesses`**: Enumerates all active processes on the remote device via `C.frida_device_enumerate_processes_sync` [internal/frida/process.go:36-53](). It iterates through the resulting `FridaProcessList` and constructs Go `Process` structs, unreferencing native elements upon completion [internal/frida/process.go:65-83]().
2. **`FindProcessByName` & `FindProcessByPID`**: Look up specific processes [internal/frida/process.go:90-191](). `FindProcessByName` supports optional timeout configuration via `ProcessMatchOption` and `WithProcessMatchTimeout` [internal/frida/process.go:21-33]() before calling `C.frida_device_find_process_by_name_sync` [internal/frida/process.go:132]().

```mermaid
graph TD
  NL_List["List Running Processes"] --> Code_List["Device.ListProcesses()"]
  Code_List --> CGO_Enum["C.frida_device_enumerate_processes_sync()"]
  CGO_Enum --> Loop["C.frida_process_list_get()"]
  Loop --> Go_Struct["[]Process{PID, Name}"]

  NL_Find["Find Process by Name"] --> Code_Find["Device.FindProcessByName()"]
  Code_Find --> Opts["WithProcessMatchTimeout()"]
  Opts --> CGO_Find["C.frida_device_find_process_by_name_sync()"]
  CGO_Find --> Go_Ptr["*Process"]

  subclass Code_List,Code_Find,CGO_Enum,CGO_Find codeEntity
```
*Figure 2: Natural Language to Code Entity Space mapping for process enumeration and lookup functions.*

Sources: `internal/frida/process.go`

---

## 4. Application Queries & Scopes

Applications installed on a device are represented by the `Application` struct (`Identifier`, `Name`, `PID`, `Running`) [internal/frida/application.go:17-22](). Detail levels are controlled by `ApplicationScope` constants (`minimal`, `metadata`, `full`) [internal/frida/application_scope.go:9-21]().

### Query Options & Execution
* **`ListApplications`**: Accepts `ListApplicationOption` functional options (`WithApplicationIdentifiers`, `WithApplicationNames`, and `WithApplicationScope`) [internal/frida/application.go:24-47](). If identifiers or scope constraints are provided, a native `FridaApplicationQueryOptions` instance is allocated and populated [internal/frida/application.go:69-90](). Enumeration executes through `C.frida_device_enumerate_applications_sync` [internal/frida/application.go:100]().
* **Lookups (`FindApplicationByIdentifier`, `FindApplicationByName`)**: Delegate to `ListApplications` with targeted filter parameters [internal/frida/application.go:159-221]().

Sources: `internal/frida/application.go`, `internal/frida/application_scope.go`

---

## 5. Process Attachment (`Attach`)

To instrument a target process, the `Device.Attach` method establishes a debugging session [internal/frida/device.go:179-237]().

```go
// Conceptual invocation flow inside Device.Attach
session, err := device.Attach(ctx, pid, frida.WithSessionPersistTimeout(5))
```

* **Validation & Deduplication**: Validates that `pid != 0` and checks the device's `sessions` map to ensure a session is not already attached to the given `pid` [internal/frida/device.go:180-197]().
* **Options Configuration**: Supports `AttachOption` parameters such as `WithSessionPersistTimeout` to configure session persistence across dropped transport connections [internal/frida/device.go:163-214]().
* **Native Binding**: Calls `C.frida_device_attach_sync` [internal/frida/device.go:223]() and wraps the resulting `*C.FridaSession` into a Go `Session` instance, storing it in `d.sessions[pid]` [internal/frida/device.go:233-234]().

Sources: `internal/frida/device.go`

---

# Page: Sessions, Scripts & Messaging

# Sessions, Scripts & Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/application_scope.go](internal/frida/application_scope.go)
- [internal/frida/script.go](internal/frida/script.go)
- [internal/frida/script_runtime.go](internal/frida/script_runtime.go)
- [internal/frida/session.go](internal/frida/session.go)
- [internal/frida/snapshot_transport.go](internal/frida/snapshot_transport.go)

</details>



## Purpose and Scope
This page details the implementation of Frida sessions, script lifecycles, and asynchronous messaging within the `internal/frida` package. It covers session attachment management, script options (including JavaScript runtimes and snapshot transports), thread-safe script state management (`Load`, `Unload`, `Close`), and the CGO-based signal bridge that buffers and delivers script messages from Frida Core into Go.

Sources: [internal/frida/session.go:1-41](), [internal/frida/script.go:1-95]()

---

## 1. Session Management and Configuration

The `Session` struct represents an active attachment to a target process on a Frida device. It maintains a reference to its parent `Device`, a native `*C.FridaSession` handle, the attached process PID, and a registry of active loaded or created `Script` instances.

### Session Lifecycle and Options
Sessions are created via device attachment and torn down using `Session.Close`, which detaches from the target process and validates that no active scripts remain unreleased.

Script creation on a session is parameterized using functional options (`ScriptOption`) defined in [internal/frida/session.go:99-130](). These options populate a `scriptOptions` structure which configures:
- Script name via `WithScriptName`
- JavaScript runtime selection via `WithScriptRuntime`
- QuickJS memory snapshot seeding via `WithScriptSnapshot`
- Snapshot delivery transport via `WithScriptSnapshotTransport`

```mermaid
graph TD
    UserCode["User Code"] -->|Calls| CreateScript["Session.CreateScript"]
    CreateScript -->|Reads| Opts["scriptOptions struct"]
    Opts -->|Applies Name| SetName["WithScriptName"]
    Opts -->|Applies Runtime| SetRuntime["WithScriptRuntime"]
    Opts -->|Applies Snapshot| SetSnapshot["WithScriptSnapshot"]
    Opts -->|Applies Transport| SetTransport["WithScriptSnapshotTransport"]
    CreateScript -->|Invokes C API| FridaAPI["C.frida_session_create_script_sync"]
    FridaAPI -->|Returns Handle| WrapScript["newScript"]
    WrapScript -->|Tracks in| ActiveScripts["Session.scripts map"]

    sub-graph CodeEntitySpace
        CreateScript
        Opts
        WrapScript
        ActiveScripts
    end

    Sources: [internal/frida/session.go:99-232]()
```

Sources: [internal/frida/session.go:20-84](), [internal/frida/session.go:99-232]()

---

## 2. Script Lifecycle & State Machine

The `Script` struct manages the lifecycle of a user script injected into an attached process. It coordinates state transitions between created, loaded, unloaded, and closed states using a `sync.Mutex` and an `atomic.Bool` closed flag.

### Core Script Operations
- **`newScript`**: Instantiates a `Script` struct, allocates a `cgo.Handle` to keep the Go object reachable from C callbacks, and hooks up Frida's native message signal using `C.connect_script_message` [internal/frida/script.go:75-95]().
- **`Script.Load`**: Synchronously loads the script into the target process via `C.frida_script_load_sync` [internal/frida/script.go:144-174]().
- **`Script.Unload`**: Unloads the script from the target process while maintaining the script handle and message stream channel for draining [internal/frida/script.go:178-208]().
- **`Script.Close`**: Tears down the script, unloads it if active, disconnects the C message handler, deletes the `cgo.Handle`, unreferences the native `*C.FridaScript` handle, and removes itself from the parent session [internal/frida/script.go:98-141]().

```mermaid
graph TD
    New["newScript"] -->|State: Created| UnloadedState["Unloaded / Registered"]
    UnloadedState -->|Calls Script.Load| LoadedState["Loaded in Target Process"]
    LoadedState -->|Calls Script.Unload| UnloadedState
    LoadedState -->|Calls Script.Close| ClosedState["Resources Released & Unreferenced"]
    UnloadedState -->|Calls Script.Close| ClosedState

    sub-graph CodeEntitySpace
        New
        UnloadedState
        LoadedState
        ClosedState
    end

    Sources: [internal/frida/script.go:75-208]()
```

Sources: [internal/frida/script.go:60-236]()

---

## 3. Messaging and CGO Signal Bridge

Frida scripts communicate with their host via messages. Super Trouper implements a robust CGO bridge to capture these asynchronous messages from Frida Core's GLib signal emitter and route them into Go channels.

### Message Buffering and Routing Data Flow
1. Frida Core emits a `"message"` signal on the `FridaScript` instance.
2. The static C callback `on_script_message` extracts the JSON payload string and optional binary `GBytes` attachment [internal/frida/script.go:12-23]().
3. It delegates to the exported Go function `goFridaScriptMessage` using the `cgo.Handle` stored in `user_data` [internal/frida/script.go:22]().
4. Messages are wrapped into a `ScriptMessage` struct and pushed onto a buffered Go channel (`scriptMessagesBuffer = 256`) [internal/frida/script.go:48-58]().
5. To send data back to the script, `Script.Post` serializes JSON strings and wraps binary payloads into `GBytes` before invoking `C.frida_script_post` [internal/frida/script.go:211-236]().

```mermaid
graph TD
    FridaCore["Frida Core C API"] -->|Emits message signal| CCallback["on_script_message"]
    CCallback -->|Forwards via cgo.Handle| GoCallback["goFridaScriptMessage"]
    GoCallback -->|Packages into| MsgStruct["ScriptMessage struct"]
    MsgStruct -->|Pushes to channel size 256| ChanBuffer["Script.messages chan"]
    UserSender["User Code"] -->|Calls Script.Post| PostAPI["C.frida_script_post"]
    PostAPI -->|Delivers to| FridaCore

    sub-graph CodeEntitySpace
        CCallback
        GoCallback
        MsgStruct
        ChanBuffer
        PostAPI
    end

    Sources: [internal/frida/script.go:12-58](), [internal/frida/script.go:211-236]()
```

Sources: [internal/frida/script.go:1-58](), [internal/frida/script.go:211-236]()

---

## 4. Script Runtimes & Snapshot Transports

Frida supports multiple JavaScript execution engines and initialization snapshot strategies, which are mapped cleanly from Go types to Frida C enums.

### Supported Runtimes
The `ScriptRuntime` type supports [internal/frida/script_runtime.go:8-21]():
- `ScriptRuntimeDefault`: Let Frida choose the default runtime [internal/frida/script_runtime.go:13-14]()
- `ScriptRuntimeQJS`: QuickJS lightweight runtime [internal/frida/script_runtime.go:16-17]()
- `ScriptRuntimeV8`: Google V8 full-featured runtime [internal/frida/script_runtime.go:19-20]()

These map via `scriptRuntimeToFrida` to `C.FRIDA_SCRIPT_RUNTIME_DEFAULT`, `C.FRIDA_SCRIPT_RUNTIME_QJS`, and `C.FRIDA_SCRIPT_RUNTIME_V8` [internal/frida/script_runtime.go:23-40]().

### Snapshot Transports
The `SnapshotTransport` type configures how QuickJS memory snapshots are delivered to the target process [internal/frida/snapshot_transport.go:8-18]():
- `SnapshotTransportInline`: Delivered inline with the script creation request (`C.FRIDA_SNAPSHOT_TRANSPORT_INLINE`) [internal/frida/snapshot_transport.go:13-14]()
- `SnapshotTransportSharedMemory`: Delivered through shared memory (`C.FRIDA_SNAPSHOT_TRANSPORT_SHARED_MEMORY`) [internal/frida/snapshot_transport.go:16-17]()

Sources: [internal/frida/script_runtime.go:1-40](), [internal/frida/snapshot_transport.go:1-36]()

---

# Page: Persistent Evaluator

# Persistent Evaluator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/assets/evaluator-env.d.ts](internal/frida/assets/evaluator-env.d.ts)
- [internal/frida/assets/evaluator.ts](internal/frida/assets/evaluator.ts)
- [internal/frida/evaluator.go](internal/frida/evaluator.go)

</details>



## Purpose and Scope
This page documents the Persistent Evaluator subsystem (`internal/frida/evaluator.go` and its companion TypeScript bundle `internal/frida/assets/evaluator.ts`). The persistent evaluator establishes a long-running JavaScript execution context inside a target Frida session. It enables coding agents and MCP tools to evaluate arbitrary JavaScript snippets, read memory blocks, and write memory arrays asynchronously through a structured JSON and binary wire protocol.

---

## Architecture & Data Flow

The `Evaluator` type bridges Go-space callers and the target process's JavaScript runtime. When `Manager.NewEvaluator` is called, it compiles the embedded TypeScript evaluator source code along with any requested dependencies into a single bundle via `BuildScript`, then loads it into the target session.

```mermaid
graph TD
    subgraph "Go Space"
        A["Manager.NewEvaluator"] --> B["Evaluator.Evaluate"]
        A --> C["Evaluator.ReadMemory"]
        A --> D["Evaluator.WriteMemory"]
        B --> E["script.Post"]
        C --> E
        D --> E
        F["Evaluator.waitForResponse"] <-- "e.script.messages" -- G["Frida Script Message Channel"]
    end

    subgraph "Target Process Space (JavaScript Runtime)"
        G --> H["evaluator.ts receiveEvaluation"]
        G --> I["evaluator.ts receiveMemoryRead"]
        G --> J["evaluator.ts receiveMemoryWrite"]
        H --> K["eval() / send()"]
        I --> L["ptr().readByteArray() / send()"]
        J --> M["ptr().writeByteArray() / send()"]
    end

    classDef default stroke:#000,fill:#fff;
```

**Sources:**
- `internal/frida/evaluator.go:51-76`()
- `internal/frida/assets/evaluator.ts:1-84`()

---

## Go API and Structs

The Go implementation controls the lifecycle of the evaluator script and exposes strongly typed Go methods for evaluation and memory operations.

### Key Types
- **`Evaluator`**: Manages thread-safe access (`sync.Mutex`), tracking request identifiers, closure state, and the backing `Script` instance [internal/frida/evaluator.go:51-57]().
- **`evaluationRequest` & `evaluationRequestPayload`**: Defines the JSON wire structure sent to the script [internal/frida/evaluator.go:22-32]().
- **`evaluationResponse` & `evaluationResponsePayload`**: Defines the incoming response structure containing IDs, raw JSON results, binary data payloads, or error structures [internal/frida/evaluator.go:34-49]().

### Core Methods
- **`NewEvaluator`**: Compiles `evaluatorScript` with packages and instantiates the script inside the session [internal/frida/evaluator.go:59-76]().
- **`Evaluate[T any]`**: Marshals an `'evaluate'` request, posts it to the script, blocks on `waitForResponse`, and unmarshals the resulting JSON into type `T` [internal/frida/evaluator.go:99-148]().
- **`ReadMemory`**: Sends a `'memory_read'` request specifying target address and byte count, returning the binary payload response [internal/frida/evaluator.go:151-194]().
- **`WriteMemory`**: Sends a `'memory_write'` request carrying binary data payload and returns the number of bytes written [internal/frida/evaluator.go:198-242]().

**Sources:**
- `internal/frida/evaluator.go:22-242`()

---

## Embedded TypeScript Evaluator Protocol

The script embedded at `internal/frida/assets/evaluator.ts` runs continuously inside the target process, listening for specific message types (`'evaluate'`, `'memory_read'`, `'memory_write'`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["Manager.NewEvaluator"] --> S2["Script.CreateAndLoadScript"]
        S2 --> S3["evaluator.ts receiveEvaluation"]
        S2 --> S4["evaluator.ts receiveMemoryRead"]
        S2 --> S5["evaluator.ts receiveMemoryWrite"]
        S3 --> S6["eval() Execution"]
        S4 --> S7["NativePointer.readByteArray()"]
        S5 --> S8["NativePointer.writeByteArray()"]
    end

    subgraph "Natural Language Space"
        N1["Session Attachment & Script Loading"] --> N2["JavaScript Statement Execution"]
        N1 --> N3["Target Memory Inspection"]
        N1 --> N4["Target Memory Modification"]
    end

    classDef default stroke:#000,fill:#fff;
```

### Protocol Handlers in `evaluator.ts`
1. **`receiveEvaluation()`**: Listens for type `'evaluate'`, extracts `source`, executes it via `(0, eval)(source)`, and sends back the result or caught JavaScript exception stack/message [internal/frida/assets/evaluator.ts:2-23]().
2. **`receiveMemoryRead()`**: Listens for type `'memory_read'`, parses `address` and `count`, calls `ptr(address).readByteArray(count)`, and transmits the result as an accompanying binary payload (`ArrayBuffer`) [internal/frida/assets/evaluator.ts:26-47]().
3. **`receiveMemoryWrite()`**: Listens for type `'memory_write'`, validates the accompanying binary `data` payload, converts it to a `Uint8Array`, invokes `ptr(address).writeByteArray()`, and replies with the number of bytes written [internal/frida/assets/evaluator.ts:50-78]().

**Sources:**
- `internal/frida/assets/evaluator.ts:1-84`()
- `internal/frida/assets/evaluator-env.d.ts:1-13`()

---

## Request/Response Wire Format and Error Propagation

Communication between Go and the TypeScript evaluator relies on asynchronous message passing over Frida's messaging system.

- **Request Envelope**:
  ```json
  {
    "type": "evaluate" | "memory_read" | "memory_write",
    "payload": {
      "id": 1,
      "source": "...",
      "address": "0x...",
      "count": 1024
    }
  }
  ```
- **Response Handling**: The Go method `waitForResponse` loops over `e.script.messages`, matching incoming messages by `requestID` [internal/frida/evaluator.go:245-252](). If the script encounters an uncaught exception, it populates the `error` field with `name`, `message`, and `stack`, which Go surfaces as a runtime error [internal/frida/evaluator.go:45-49](), [internal/frida/assets/evaluator.ts:9-18]().

**Sources:**
- `internal/frida/evaluator.go:22-49`(), [internal/frida/evaluator.go:245-278]()
- `internal/frida/assets/evaluator.ts:1-78`()

---

# Page: Compiler, Builds & Package Manager

# Compiler, Builds & Package Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/build.go](internal/frida/build.go)
- [internal/frida/compiler.go](internal/frida/compiler.go)
- [internal/frida/package_manager.go](internal/frida/package_manager.go)

</details>



## Purpose and Scope
This section details the compilation, packaging, and build orchestration layer implemented in `internal/frida/compiler.go`, `internal/frida/package_manager.go`, and `internal/frida/build.go`. It covers the CGO integration with Frida's native compiler and package manager components, project root resolution, workspace-level thread safety, temporary build staging, and npm dependency synchronization.

Sources: [internal/frida/compiler.go:1-153](), [internal/frida/build.go:1-142](), [internal/frida/package_manager.go:1-239]()

---

## 1. Compiler Integration (`Compiler`)
The `Compiler` struct wraps Frida's native `FridaCompiler` handle to bundle TypeScript/JavaScript entrypoints into self-contained Immediately Invoked Function Expressions (IIFEs).

```go
type Compiler struct {
	mu          sync.Mutex       // Guards compiler state.
	workspaceMu *sync.RWMutex    // Shared workspace lock guarding package project access.
	closed      bool             // Whether native resources were released.
	logger      *slog.Logger     // Logger for library events.
	handle      *C.FridaCompiler // Native Frida compiler.
}
```
*Defined at [internal/frida/compiler.go:21-28]()*

### Key Functions and Methods
* `newCompiler(workspaceMu *sync.RWMutex, manager *C.FridaDeviceManager, logger *slog.Logger)`: Instantiates a new compiler using `C.frida_compiler_new` [internal/frida/compiler.go:43-53]().
* `(*Compiler).close()`: Releases native references via `C.frida_unref` under `c.mu` synchronization [internal/frida/compiler.go:55-71]().
* `(*Compiler).Compile(ctx context.Context, entrypoint string, opts ...CompileOption)`: Configures build flags (`FridaCompilerOptions`), sets output format to unescaped IIFE, applies project root paths, creates a cancellable context, and invokes `C.frida_compiler_build_sync` [internal/frida/compiler.go:74-153]().

```mermaid
graph TD
    A["Compile"] --> B["newCancellable"]
    B --> C["frida_build_options_new"]
    C --> D["frida_compiler_options_set_output_format"]
    D --> E["frida_compiler_build_sync"]
    E --> F["consumeGError"]
    F --> G["GoString"]
```
*Title: Compiler Build Data Flow*

Sources: [internal/frida/compiler.go:1-153]()

---

## 2. Package Manager Integration (`PackageManager`)
The `PackageManager` struct wraps Frida's native `FridaPackageManager` to install and resolve npm packages within workspace directories.

```go
type PackageManager struct {
	mu          sync.Mutex             // Guards package manager state.
	workspaceMu *sync.RWMutex          // Shared workspace lock guarding package project access.
	closed      bool                   // Whether native resources were released.
	logger      *slog.Logger           // Logger for library events.
	handle      *C.FridaPackageManager // Native Frida package manager.
}
```
*Defined at [internal/frida/package_manager.go:27-33]*

### Key Types and Methods
* `Package`: Represents a package name and version specification [internal/frida/package_manager.go:35-39]().
* `newPackageManager(workspaceMu *sync.RWMutex, logger *slog.Logger)`: Allocates a native package manager handle via `C.frida_package_manager_new` [internal/frida/package_manager.go:98-108]().
* `(*PackageManager).InstallPackages(ctx context.Context, opts ...InstallOption)`: Validates package specifications, resolves project roots via `WorkspaceRoot`, acquires `workspaceMu` (writer lock) and `p.mu`, and calls `C.frida_package_manager_install_sync` [internal/frida/package_manager.go:129-233]().

```mermaid
graph TD
    sub5["PackageManager.InstallPackages"]
    sub5 -->|validate specs| A["WorkspaceRoot"]
    A -->|acquire locks| B["frida_package_install_options_new"]
    B --> C["frida_package_install_options_add_spec"]
    C --> D["frida_package_manager_install_sync"]
    D --> E["consumeGError"]
```
*Title: Package Installation Pipeline*

Sources: [internal/frida/package_manager.go:1-239]()

---

## 3. Unified Script Building (`BuildScript`)
`Manager.BuildScript` coordinates package installation, staging files in temporary directories, and compiling entrypoints into executable script bundles.

### Implementation Workflow
1. Resolves the target project root using `WorkspaceRoot(config.projectRoot)` [internal/frida/build.go:39-43]().
2. Installs required npm packages via `PackageManager.InstallPackages` if `packages` list is non-empty [internal/frida/build.go:51-65]().
3. Creates a temporary build directory with `os.MkdirTemp` [internal/frida/build.go:67-71]().
4. Writes source code to `source.ts`, generates module imports in `imports.ts`, and creates an `entry.ts` aggregator [internal/frida/build.go:75-122]().
5. Invokes `Compiler.Compile` to produce the final IIFE bundle [internal/frida/build.go:124-141]().

```mermaid
graph TD
    A["Manager.BuildScript"] -->|WorkspaceRoot| B["PackageManager.InstallPackages"]
    B --> C["os.MkdirTemp"]
    C --> D["os.WriteFile source.ts"]
    C --> E["os.WriteFile imports.ts"]
    C --> F["os.WriteFile entry.ts"]
    D --> G["Compiler.Compile"]
    E --> G
    F --> G
    G --> H["IIFE Bundle Output"]
```
*Title: BuildScript Orchestration and Staging*

Sources: [internal/frida/build.go:1-142](), [internal/frida/compiler.go:74-153](), [internal/frida/package_manager.go:129-233]()

---

# Page: Pattern Compiler & Modules

# Pattern Compiler & Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/pattern_compiler.go](internal/frida/pattern_compiler.go)
- [internal/frida/pattern_module.go](internal/frida/pattern_module.go)

</details>



## Purpose and Scope
This leaf page documents the pattern compilation and module management subsystem within the Frida binding layer (`internal/frida`). It details how Hexpat/pat source files are compiled using `PatternCompiler`, how target ABI selection (platform, architecture, project roots, and preprocessor definitions) is configured, and how compiled `PatternModule` instances handle lifecycle management, concurrency, and lazy metadata loading.

---

## 1. Pattern Compilation Architecture & `PatternCompiler`

The `PatternCompiler` type wraps the native `FridaPatternCompiler` handle provided by the Frida Core DevKit `[internal/frida/pattern_compiler.go:38-43]()`. It is responsible for compiling pattern definition sources into binary modules that can be used for parsing or decoding binary data streams against structured layouts.

A compiler instance is instantiated via `newPatternCompiler()`, which acquires a reference to the shared workspace read-write mutex to ensure safe access to package dependencies and project files `[internal/frida/pattern_compiler.go:46-55]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["AgentCompileRequest"] --> B["PatternCompiler.Compile()"]
    end
    subgraph CodeEntitySpace
        B -->|Acquires| C["PatternCompiler.mu"]
        B -->|Acquires RLock| D["PatternCompiler.workspaceMu"]
        B -->|Builds Options| E["C.FridaPatternCompileOptions"]
        E -->|Executes C Call| F["frida_pattern_compiler_compile_sync"]
        F -->|Produces Handle| G["*C.FridaPatternModule"]
        G -->|Wrapped By| H["newPatternModule()"]
    end
```
*Sources: [internal/frida/pattern_compiler.go:38-213]()*

### Compilation Lifecycle
The compilation process is managed by `PatternCompiler.Compile()`, which accepts an entrypoint path and zero or more functional options `[internal/frida/pattern_compiler.go:107-108]`. 

1. **Validation & Synchronization**: Ensures the compiler is not closed by checking `c.closed` under `c.mu`, and secures workspace concurrency with `c.workspaceMu.RLock()` `[internal/frida/pattern_compiler.go:113-124]`.
2. **Option Assembly**: Translates Go-level configuration options into native `FridaPatternCompileOptions` `[internal/frida/pattern_compiler.go:127-184]`.
3. **Native Execution**: Invokes `frida_pattern_compiler_compile_sync` using a cancellable context derived via `newCancellable(ctx)` `[internal/frida/pattern_compiler.go:187-203]`.
4. **Error Handling**: Consumes any returned `GError` pointers using `consumeGError()` `[internal/frida/pattern_compiler.go:204-206]`.
5. **Module Wrapping**: Returns a newly allocated `PatternModule` wrapper `[internal/frida/pattern_compiler.go:211-212]`.

*Sources: [internal/frida/pattern_compiler.go:38-213]()*

---

## 2. Target ABI Selection & Options

Compilation behavior can be customized using `PatternCompileOption` closures `[internal/frida/pattern_compiler.go:75-104]`. These options configure target ABI parameters, search roots, and preprocessor definitions:

* **Project Root**: `WithPatternCompileProjectRoot(path string)` sets the root directory used for resolving imports (`frida_pattern_compile_options_set_project_root`) `[internal/frida/pattern_compiler.go:87-90, 144-149]`.
* **Platform**: `WithPatternCompilePlatform(platform string)` targets a specific `Process.platform` value (`frida_pattern_compile_options_set_platform`) `[internal/frida/pattern_compiler.go:91-94, 151-157]`.
* **Architecture**: `WithPatternCompileArch(arch string)` targets a specific `Process.arch` value (`frida_pattern_compile_options_set_arch`) `[internal/frida/pattern_compiler.go:95-98, 159-165]`.
* **Defines**: `WithPatternCompileDefines(defines map[string]string)` populates preprocessor macros into a GLib hash table (`pattern_defines_new` and `pattern_defines_insert`) `[internal/frida/pattern_compiler.go:99-104, 168-183]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["CompileOptions"] --> B["WithPatternCompileProjectRoot"]
        A --> C["WithPatternCompilePlatform"]
        A --> D["WithPatternCompileArch"]
        A --> E["WithPatternCompileDefines"]
    end
    subgraph CodeEntitySpace
        B --> F["C.frida_pattern_compile_options_set_project_root"]
        C --> G["C.frida_pattern_compile_options_set_platform"]
        D --> H["C.frida_pattern_compile_options_set_arch"]
        E --> I["C.pattern_defines_insert"]
    end
```
*Sources: [internal/frida/pattern_compiler.go:75-184]()*

---

## 3. Pattern Module Lifecycle & Metadata (`PatternModule`)

A `PatternModule` encapsulates a compiled pattern binary (`*C.FridaPatternModule`) and provides lazy-loaded accessors for types, root types, inputs, and compiler diagnostics `[internal/frida/pattern_module.go:45-58]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["RequestModuleTypes"] --> B["PatternModule.Types()"]
    end
    subgraph CodeEntitySpace
        B -->|Acquires| C["PatternModule.mu"]
        C --> D{"typesLoaded?"}
        D -->|False| E["C.frida_pattern_module_get_types"]
        E --> F["C.frida_pattern_type_list_size"]
        F --> G["C.frida_pattern_type_list_get"]
        G --> H["patternTypeKindFromNative"]
        H --> I["m.types = items"]
        I --> J["m.typesLoaded = true"]
        D -->|True| K["Return cached m.types"]
    end
```
*Sources: [internal/frida/pattern_module.go:45-155]()*

### Lazy Loading and Accessors
To avoid expensive foreign function interface (FFI) roundtrips during initial compilation, metadata fields on `PatternModule` are populated lazily upon first access:
* `Types()`: Retrieves declared types (`struct`, `union`, `enum`, `bitfield`, `alias`) from the native module, parsing sizes, alignments, fields, and values into Go structs (`PatternType`) `[internal/frida/pattern_module.go:102-155]`.
* `RootType()`: Fetches the root type name string associated with the module `[internal/frida/pattern_module.go:158-176]`.

### Teardown and Cleanup
Releasing native resources associated with a compiled pattern module is handled via `Close()` `[internal/frida/pattern_module.go:66-82]`:
* It acquires `m.mu` and checks `m.closed` to prevent double-free scenarios `[internal/frida/pattern_module.go:68-76]`.
* It invokes `C.frida_unref()` on the underlying native pointer and clears the handle `[internal/frida/pattern_module.go:80-81]`.

*Sources: [internal/frida/pattern_module.go:45-176]()*

---

## 4. Concurrency & Locking Discipline

The subsystem enforces strict locking rules to ensure safety across concurrent agent requests:
1. **`PatternCompiler` Mutex (`mu`)**: Guards native compiler state and lifecycle flags (`closed`) against concurrent compilation calls `[internal/frida/pattern_compiler.go:39, 60, 114]`.
2. **Workspace Read Lock (`workspaceMu`)**: `Compile()` acquires a read lock (`workspaceMu.RLock()`) to prevent workspace package modifications while compiling pattern dependencies `[internal/frida/pattern_compiler.go:40, 123]`.
3. **`PatternModule` Mutex (`mu`)**: Guards individual module states, closed flags, and lazy-loading evaluation markers (`typesLoaded`, `rootTypeLoaded`, etc.) `[internal/frida/pattern_module.go:47, 69, 104, 159]`.

*Sources: [internal/frida/pattern_compiler.go:38-124](), [internal/frida/pattern_module.go:46-176]()*

---

# Page: CGO Utilities & Conventions

# CGO Utilities & Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/device_type.go](internal/frida/device_type.go)
- [internal/frida/export.go](internal/frida/export.go)
- [internal/frida/library.go](internal/frida/library.go)
- [internal/frida/utils.go](internal/frida/utils.go)

</details>



The purpose and scope of this page is to document the CGO implementation details, conventions, and utilities used within `internal/frida` to bridge Go code with the native Frida Core DevKit (`frida-core.h`). This includes context cancellation mapping, GLib error consumption, GVariant-to-Go type conversions, C-to-Go asynchronous script message routing, and reference-counted library initialization.

---

## 1. Context Cancellation (`newCancellable`)

The `newCancellable` function bridges Go's `context.Context` lifecycle with GLib's `GCancellable` mechanism [internal/frida/utils.go:15-40](). It instantiates a new `*C.GCancellable` object via `C.g_cancellable_new()` and binds it to the provided `context.Context` using `context.AfterFunc()` [internal/frida/utils.go:17-20](). 

When the Go context is cancelled or times out, the callback triggers `C.g_cancellable_cancel()` on the GLib side and signals a completion channel [internal/frida/utils.go:20-25](). The returned release function ensures that the cancellation listener is properly stopped, waits for synchronization completion, and decreases the reference count of the `GCancellable` using `C.g_object_unref()` [internal/frida/utils.go:28-37]().

```mermaid
graph TD
    sub5["Go Context Space"]
    sub6["GLib C Space"]
    
    sub5 --> ctx["context.Context"]
    ctx -->|context.AfterFunc| af["Trigger Cancel"]
    af -->|C.g_cancellable_cancel| cb["GCancellable"]
    cb -->|C.g_object_unref| ref["Release Object"]
    
    sub5 -.->|newCancellable| sub6
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Context cancellation bridging from Go `context.Context` to GLib `GCancellable`.*

Sources: `internal/frida/utils.go:15-40`

---

## 2. GLib Error Handling (`consumeGError`)

Frida Core and GLib routines communicate failure conditions via pointer references to `C.GError` structs. The `consumeGError` utility inspects a `*C.GError` pointer, and if non-nil, extracts the error message using `C.GoString()` on the underlying `gErr.message` buffer [internal/frida/utils.go:42-53](). 

It guarantees safe memory deallocation by deferring a call to `C.g_error_free(gErr)` and returns a standard Go `error` value via `errors.New()` [internal/frida/utils.go:49-52]().

Sources: `internal/frida/utils.go:42-53`

---

## 3. GVariant Type Conversion (`valueFromVariant`)

Frida RPC responses and metadata often arrive wrapped in GLib `GVariant` containers. The `valueFromVariant` function inspects the type string of a `*C.GVariant` pointer using `C.g_variant_get_type_string()` and unwraps the payload into the closest native Go representation [internal/frida/utils.go:55-102]().

The supported type signatures include:
- `s`: Strings (`C.GoString`) [internal/frida/utils.go:65-67]()
- `b`: Booleans (`bool`) [internal/frida/utils.go:68-70]()
- `y`: Bytes (`uint8`) [internal/frida/utils.go:71-73]()
- `n`, `q`, `i`, `u`, `x`, `t`: Signed and unsigned integers of various bit widths [internal/frida/utils.go:74-91]()
- `d`: Double-precision floats (`float64`) [internal/frida/utils.go:92-94]()

For unhandled complex types, it falls back to printing the variant via `C.g_variant_print()`, copying the string into Go, and cleaning up the temporary C allocation using `C.g_free()` [internal/frida/utils.go:95-101]().

```mermaid
graph TD
    v["*C.GVariant"] -->|C.g_variant_get_type_string| sw{Type String}
    sw -->|"s"| str["C.GoString"]
    sw -->|"b"| bol["Boolean"]
    sw -->|"i / u / x / t"| num["Integer Types"]
    sw -->|"d"| dbl["Float64"]
    sw -->|Default| prt["C.g_variant_print & C.g_free"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: `valueFromVariant` conversion paths for GLib GVariant types.*

Sources: `internal/frida/utils.go:55-102`

---

## 4. C-to-Go Callbacks and `cgo.Handle`

Asynchronous notifications, such as script-to-host messaging, cross the CGO boundary via exported C function entrypoints. The function `goFridaScriptMessage` is exported to C using the `//export` directive [internal/frida/export.go:17-18]().

```mermaid
graph TD
    sub1["Frida Core C Runtime"]
    sub2["Go CGO Export Layer"]
    sub3["Internal Script Instance"]

    sub1 -->|"goFridaScriptMessage(message, data, dataSize, handle)"| sub2
    sub2 -->|"cgo.Handle(handle).Value()"| sub3
    sub3 -->|"C.GoBytes(data)"| sub3
    sub3 -->|"script.handleMessage(msg, payload)"| sub3

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: C-to-Go callback routing sequence for script messages via `cgo.Handle`.*

When invoked by native code, it recovers the target Go object reference from an opaque integer handle via `cgo.Handle(handle).Value()` [internal/frida/export.go:18-20](). Binary attachments are marshaled into a Go byte slice using `C.GoBytes()`, and the resulting message and payload are forwarded to the `Script` instance method `handleMessage()` [internal/frida/export.go:25-33]().

Sources: `internal/frida/export.go:1-35`

---

## 5. Library Lifecycle & Reference Counting

To ensure proper initialization and teardown of the underlying Frida Core engine, `internal/frida` implements a reference-counted library management scheme [internal/frida/library.go:10-48](). 

The functions `acquireLibrary()` and `releaseLibrary()` protect access to an active manager counter (`libManagerCount`) using a package-level mutex (`libManagerCountMu`) [internal/frida/library.go:10-16](). When the first manager or resource is initialized (`libManagerCount == 0`), `C.frida_init()` is invoked [internal/frida/library.go:24-34](). Conversely, when the count reaches zero during teardown, `C.frida_deinit()` is executed [internal/frida/library.go:38-47]().

Sources: `internal/frida/library.go:1-49`

---

# Page: Build, Release & Distribution

# Build, Release & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [etc/docker/Dockerfile](etc/docker/Dockerfile)
- [etc/homebrew/generate-cask.sh](etc/homebrew/generate-cask.sh)
- [etc/mcp-registry/server.json](etc/mcp-registry/server.json)

</details>



This page provides a high-level overview of how Super Trouper is built, released, and distributed. It covers the continuous integration (CI) pipeline, the packaging of release artifacts, and the various channels through which users can obtain the software. Detailed information for each topic is provided in the linked child pages.

## Release Pipeline & Cross-Compilation

The release pipeline for Super Trouper is managed through GitHub Actions, triggered on version tags [`.github/workflows/release.yml:4-6`](). This workflow handles the compilation of the `super-trouper` binary for various operating systems and architectures. A key aspect of this process is cross-compilation, which involves fetching Frida DevKits for different targets and utilizing tools like GoReleaser-cross and the Zig toolchain. The macOS arm64 build is handled on a dedicated `macos-15` runner due to specific linker requirements [`.github/workflows/release.yml:14-16`](), while other targets are built using GoReleaser within a Docker container on an `ubuntu-24.04` runner [`.github/workflows/release.yml:56-58`](). The process also includes building and publishing a multi-architecture Docker image [`.goreleaser.yaml:135-141`]().

For details, see [Release Pipeline & Cross-Compilation](#4.1).

### Release Pipeline Overview

```mermaid
graph TD
    A[Push Tag v*] --> B{GitHub Actions Workflow};
    B --> C{Build macOS ARM64};
    C --> D[Upload macOS ARM64 Artifact];
    B --> E{Build with GoReleaser};
    E --> F[Download macOS ARM64 Artifact];
    E --> G[Download Frida DevKits];
    E --> H[Download Zig Toolchain];
    E --> I[Run GoReleaser-cross in Docker];
    I --> J[Build Binaries for Linux/macOS x86_64/ARM64];
    I --> K[Generate Checksums];
    I --> L[Build Docker Images];
    J --> M[Create GitHub Release];
    K --> M;
    L --> M;
    D --> F;

    subgraph "GitHub Actions - release.yml"
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
        L
        M
    end
```
Sources: [`.github/workflows/release.yml:1-266`](), [`.goreleaser.yaml:1-141`]()

### Frida DevKit and Toolchain Integration

The build process dynamically fetches Frida Core DevKits for each target platform [`.github/workflows/release.yml:95-122`](). These devkits provide the necessary headers and static libraries for CGO compilation. The Zig toolchain is used to provide cross-compilers for `x86` and `musl` targets that are not natively available in the GoReleaser-cross base image [`.github/workflows/release.yml:125-135`](), [`.goreleaser.yaml:30-32`]().

```mermaid
graph TD
    A[GoReleaser Build Target] --> B{Environment Variables};
    B -- CGO_ENABLED=1 --> C[Go Compiler];
    B -- CC=cross-compiler --> C;
    B -- CGO_CFLAGS=-I${DEVKIT_INCLUDE} --> C;
    B -- CGO_LDFLAGS=-L${DEVKIT_LIB} --> C;
    C --> D[super-trouper Binary];

    subgraph "Frida DevKit & Toolchain"
        G[Frida DevKit]
        H[Zig Toolchain]
        G -- frida-core.h --> B;
        G -- libfrida-core.a --> B;
        H -- zig cc --> B;
    end

    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [`.github/workflows/release.yml:95-135`](), [`.goreleaser.yaml:15-90`]()

## Distribution Channels

Super Trouper is distributed through several channels to maximize accessibility. An npm launcher package `@crissyfield/super-trouper` is published to npm [etc/mcp-registry/server.json:12-17](), providing a convenient way for JavaScript/TypeScript developers to install and run the server. For macOS users, a Homebrew cask is generated [etc/homebrew/generate-cask.sh:38-62]() to allow installation via `brew install --cask super-trouper`. Additionally, the server is listed in the MCP Registry via `server.json` [etc/mcp-registry/server.json:1-20](), making it discoverable by MCP clients.

For details, see [Distribution Channels](#4.2).

### Distribution Channel Overview

```mermaid
graph TD
    A[GitHub Release] --> B[npm Registry];
    A --> C[Homebrew Tap];
    A --> D[MCP Registry];
    B --> E[npm install @crissyfield/super-trouper];
    C --> F[brew install --cask super-trouper];
    D --> G[MCP Client Discovery];
```
Sources: [etc/mcp-registry/server.json:1-20](), [etc/homebrew/generate-cask.sh:1-63]()

## Developer Tooling & Conventions

This section outlines the tools and conventions used during development to ensure code quality, consistency, and maintainability. It covers the management of Go module dependencies, the configuration for `golangci-lint` for static analysis, the `.gitignore` file for version control hygiene, and the `AGENTS.md` document which specifies contributor rules and guidelines. Adhering to these conventions helps streamline development and collaboration.

For details, see [Developer Tooling & Conventions](#4.3).

---

# Page: Release Pipeline & Cross-Compilation

# Release Pipeline & Cross-Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [etc/docker/Dockerfile](etc/docker/Dockerfile)
- [etc/homebrew/generate-cask.sh](etc/homebrew/generate-cask.sh)
- [etc/mcp-registry/server.json](etc/mcp-registry/server.json)

</details>



This page details the release pipeline, cross-compilation strategies, and artifact packaging for `super-trouper`. Because `super-trouper` embeds Frida via its CGO bindings, standard Go cross-compilation is insufficient. The build system must coordinate native C compilers, target-specific Frida Core DevKits, the Zig toolchain for musl/x86 targets, Apple's proprietary linker for macOS arm64, and GoReleaser running inside a specialized container environment.

---

## 1. GitHub Actions Release Workflow

The release pipeline is entirely automated via GitHub Actions and triggers upon pushing any version tag matching `v*` `[.github/workflows/release.yml:1-7]`. The workflow is split into two primary jobs to accommodate platform-specific linker requirements:

1. **`build-macos-arm64-only`**: Executes natively on a macOS runner (`macos-15`) because Frida's macOS arm64 static library (`libfrida-core.a`) requires Apple's native linker and toolchain `[.github/workflows/release.yml:14-16]`.
2. **`build-with-goreleaser`**: Executes on an Ubuntu runner (`ubuntu-24.04`) `[.github/workflows/release.yml:56-57]`, pulling in the pre-built macOS arm64 artifact `[.github/workflows/release.yml:67-70]`, downloading all remaining target DevKits and the Zig toolchain `[.github/workflows/release.yml:95-135]`, and invoking GoReleaser inside `ghcr.io/goreleaser/goreleaser-cross:v1.27.0` `[.github/workflows/release.yml:137-170]`.

```mermaid
graph TD
    Tag["Tag push v*"] --> MacJob["build-macos-arm64-only (macos-15)"]
    MacJob --> FetchMac["Download Frida DevKit macOS arm64"]
    FetchMac --> BuildMac["go build (CGO_ENABLED=1)"]
    BuildMac --> UploadArt["Upload macos-arm64-release artifact"]
    
    Tag --> UbuntuJob["build-with-goreleaser (ubuntu-24.04)"]
    UploadArt --> UbuntuJob
    UbuntuJob --> FetchDevKits["Download Frida DevKits (Linux/macOS x86_64)"]
    UbuntuJob --> FetchZig["Download Zig 0.14.1"]
    UbuntuJob --> RunGoReleaser["docker run goreleaser-cross"]
    RunGoReleaser --> CreateRelease["GitHub Release & GHCR Images"]

    subgraph "Code Entities"
        MacJob
        UbuntuJob
        FetchDevKits
        FetchZig
        RunGoReleaser
    end
```

**Sources:** [.github/workflows/release.yml:1-170]()

---

## 2. Frida DevKit Fetching & CGO Integration

Since `super-trouper` links against Frida Core via CGO (`CGO_ENABLED=1`), each target architecture requires its corresponding **Frida Core DevKit** (`frida-core-devkit`), which bundles `frida-core.h` and `libfrida-core.a`.

In the release workflow, target DevKits are fetched via `curl` from the official Frida GitHub releases matching the pinned `FRIDA_VERSION` (e.g., `17.23.3`) `[.github/workflows/release.yml:31, 96-122]`. The fetched archives are structured into a shared dependencies directory (`RELEASE_DEPS`) that is mounted read-only into the GoReleaser container `[.github/workflows/release.yml:94-98, 151-152]`.

The following table summarizes the target matrix and their respective compilation dependencies:

| Build ID / Target | Operating System | Architecture | C Compiler / Toolchain | Frida DevKit Target |
| :--- | :--- | :--- | :--- | :--- |
| `macos-arm64` | macOS (`darwin`) | `arm64` | Apple clang (`macos-15`) | `macos-arm64` |
| `linux-amd64` | Linux (`linux`) | `amd64` | `x86_64-linux-gnu-gcc` | `linux-x86_64` |
| `linux-amd64-musl` | Linux (`linux`) | `amd64` | Zig cc (`-target x86_64-linux-musl`) | `linux-x86_64-musl` |
| `linux-arm64` | Linux (`linux`) | `arm64` | `aarch64-linux-gnu-gcc` | `linux-arm64` |
| `linux-arm64-musl` | Linux (`linux`) | `arm64` | Zig cc (`-target aarch64-linux-musl`) | `linux-arm64-musl` |
| `linux-x86` | Linux (`linux`) | `386` | Zig cc (`-target x86-linux-gnu`) | `linux-x86` |
| `macos-amd64` | macOS (`darwin`) | `amd64` | `o64-clang` (osxcross) | `macos-x86_64` |

**Sources:** [.github/workflows/release.yml:31-42, 95-122](), [.goreleaser.yaml:8-93]()

---

## 3. GoReleaser & Zig Toolchain Configuration

GoReleaser coordinates the multi-target cross-compilation process via `.goreleaser.yaml`. Because standard glibc cross-compilers or musl environments are difficult to provision natively across disparate platforms, `super-trouper` leverages **Zig** as a C compiler (`CC=zig cc`) for musl and 32-bit x86 targets [.goreleaser.yaml:29-77].

### Zig Toolchain Integration
For musl targets (such as `linux-amd64-musl`), Zig provides a drop-in C compiler that targets arbitrary libc implementations without host system header pollution. GoReleaser configures the build environment as follows [.goreleaser.yaml:29-35]:

```yaml
  - id: linux-amd64-musl
    main: .
    binary: super-trouper
    goos: [linux]
    goarch: [amd64]
    env:
      - CGO_ENABLED=1
      - "CC={{ .Env.RELEASE_DEPS }}/tools/zig/zig cc -target x86_64-linux-musl"
      - "CGO_CFLAGS=-I{{ .Env.RELEASE_DEPS }}/frida-devkits/linux-x86_64-musl/include"
      - "CGO_LDFLAGS=-L{{ .Env.RELEASE_DEPS }}/frida-devkits/linux-x86_64-musl/lib -lunwind"
    flags: [-trimpath]
    ldflags: ["-s -w -X main.Version={{ .Version }}"]
```

Additionally, `-lunwind` is explicitly linked for musl and 386 targets to satisfy unwinding symbols required by Frida Core's static libraries [.goreleaser.yaml:33, 61, 75].

```mermaid
graph TD
    GoReleaserYaml[".goreleaser.yaml"] --> BuildConfigs["builds: entry definitions"]
    BuildConfigs --> LinuxMusl["linux-amd64-musl / linux-arm64-musl"]
    LinuxMusl --> ZigCC["Zig CC wrapper (zig cc -target)"]
    LinuxMusl --> DevKitMusl["RELEASE_DEPS/frida-devkits/...-musl"]
    ZigCC --> FinalBin["Static Go Binary (CGO_ENABLED=1)"]
    DevKitMusl --> FinalBin

    subgraph "Code Entities"
        LinuxMusl
        ZigCC
        DevKitMusl
    end
```

**Sources:** [.github/workflows/release.yml:125-135](), [.goreleaser.yaml:1-93]()

---

## 4. Docker Image & Multi-Architecture Packaging

GoReleaser builds multi-architecture OCI container images using its `dockers_v2` engine, leveraging the musl-compiled binaries (`linux-amd64-musl` and `linux-arm64-musl`) to produce a lightweight, fully static-linked runtime image [.goreleaser.yaml:135-142].

### Container Structure
The production container uses **Alpine Linux 3.22** as a minimal base [etc/docker/Dockerfile:1]. To ensure security, the image creates an unprivileged system user (`super-trouper`, UID `65532`) [etc/docker/Dockerfile:6-7], copies the target-specific binary into `/usr/local/bin/super-trouper` [etc/docker/Dockerfile:10], and sets it as the container's `ENTRYPOINT` [etc/docker/Dockerfile:16].

```dockerfile
FROM alpine:3.22

ARG TARGETPLATFORM

RUN adduser -D -S -u 65532 super-trouper

COPY ${TARGETPLATFORM}/super-trouper /usr/local/bin/super-trouper

USER super-trouper

ENTRYPOINT ["/usr/local/bin/super-trouper"]
```

### Manifest Publishing
During the GitHub Actions release workflow, Docker Buildx and QEMU are initialized to build and push multi-platform image manifests (`linux/amd64`, `linux/arm64`) to the GitHub Container Registry (`ghcr.io/crissyfield/super-trouper`) tagged with both the git tag and `latest` [.github/workflows/release.yml:81-93, .goreleaser.yaml:135-142].

```mermaid
graph TD
    MuslBinaries["Musl Binaries (linux-amd64-musl, linux-arm64-musl)"] --> GoReleaserDocker["dockers_v2 engine (.goreleaser.yaml)"]
    GoReleaserDocker --> Buildx["Docker Buildx & QEMU"]
    Buildx --> Dockerfile["etc/docker/Dockerfile (Alpine 3.22)"]
    Dockerfile --> UnprivilegedUser["User: super-trouper (UID 65532)"]
    UnprivilegedUser --> GHCR["ghcr.io/crissyfield/super-trouper"]

    subgraph "Code Entities"
        GoReleaserDocker
        Dockerfile
    end
```

**Sources:** [.github/workflows/release.yml:81-93](), [etc/docker/Dockerfile:1-16](), [.goreleaser.yaml:135-141]()

---

# Page: Distribution Channels

# Distribution Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [LICENSE](LICENSE)
- [etc/mcp-registry/server.json](etc/mcp-registry/server.json)
- [etc/npm/launcher/bin/super-trouper.cjs](etc/npm/launcher/bin/super-trouper.cjs)
- [etc/npm/launcher/package.json](etc/npm/launcher/package.json)
- [etc/npm/publish.sh](etc/npm/publish.sh)

</details>



## Purpose and Scope
This document details the distribution channels and packaging configuration for Super Trouper. It covers the npm launcher package implementation, the publishing automation script (`publish.sh`), platform-specific optional dependencies, and the Model Context Protocol (MCP) Registry metadata schema (`server.json`).

---

## 1. npm Architecture & Launcher Package
Super Trouper uses a platform-split distribution strategy on npm. A lightweight launcher package (`@crissyfield/super-trouper`) depends on optional platform-specific architecture packages (e.g., `@crissyfield/super-trouper-darwin-arm64`, `@crissyfield/super-trouper-linux-x64-gnu`) [etc/npm/launcher/package.json:35-43](). 

When executed via the CLI, the launcher script `super-trouper.cjs` detects the host environment, resolves the correct optional dependency via Node's module resolution, and spawns the compiled native binary with inherited stdio and signal forwarding [etc/npm/launcher/bin/super-trouper.cjs:1-105]().

### Runtime Launcher Execution Flow

```mermaid
graph TD
    CLI["User Invocation: super-trouper"] --> Entry["super-trouper.cjs: [etc/npm/launcher/bin/super-trouper.cjs:1-1]"]
    Entry --> Detect["detectLibc(): [etc/npm/launcher/bin/super-trouper.cjs:12-32]"]
    Detect --> Suffixes["packageSuffixes(): [etc/npm/launcher/bin/super-trouper.cjs:35-43]"]
    Suffixes --> Resolve["packageDirectory(): [etc/npm/launcher/bin/super-trouper.cjs:46-60]"]
    Resolve --> Locate["Locate binaryPath: [etc/npm/launcher/bin/super-trouper.cjs:63-76]"]
    Locate -->|Exists| Spawn["spawn(): [etc/npm/launcher/bin/super-trouper.cjs:86-86]"]
    Locate -->|Missing| Fail["Exit with Error: [etc/npm/launcher/bin/super-trouper.cjs:78-83]"]
    Spawn --> Signals["Forward Signals (SIGHUP/SIGINT/SIGTERM): [etc/npm/launcher/bin/super-trouper.cjs:88-92]"]
```
*Sources: [etc/npm/launcher/bin/super-trouper.cjs:1-105](), [etc/npm/launcher/package.json:1-44]()*

### Libc and Platform Resolution
On Linux hosts, `detectLibc()` inspects runtime process reports or checks for `/etc/alpine-release` to differentiate between `gnu` (glibc) and `musl` variants [etc/npm/launcher/bin/super-trouper.cjs:12-32](). The helper `packageSuffixes()` constructs an ordered array of fallback suffixes, prioritizing the detected libc and falling back to the alternative variant if necessary [etc/npm/launcher/bin/super-trouper.cjs:35-43](). 

`packageDirectory()` uses `require.resolve()` to locate the `package.json` of the platform-specific sub-package within node modules or relative working directories [etc/npm/launcher/bin/super-trouper.cjs:46-60]().

Sources: [etc/npm/launcher/bin/super-trouper.cjs:1-105]()

---

## 2. Publishing Automation (`publish.sh`)
The `publish.sh` script automates the staging, checksum verification, validation, and publishing of all platform sub-packages and the main launcher package to the npm registry [etc/npm/publish.sh:1-211]().

### Publishing Pipeline Data Flow

```mermaid
graph TD
    ArgCheck["Parse Version & Assets Directory: [etc/npm/publish.sh:5-21]"] --> ReadChecksums["Read checksums.txt: [etc/npm/publish.sh:62-68]"]
    ReadChecksums --> LoopPlatforms["Iterate Platforms Array: [etc/npm/publish.sh:71-137]"]
    LoopPlatforms --> ValidateChecksum["Verify SHA-256 Checksum: [etc/npm/publish.sh:80-87]"]
    ValidateChecksum --> ExtractTar["Extract Native Binary: [etc/npm/publish.sh:93-97]"]
    ExtractTar --> GenPackageJson["Generate package.json with os/cpu/libc: [etc/npm/publish.sh:107-127]"]
    GenPackageJson --> ValidateJSON["Validate package.json via Node: [etc/npm/publish.sh:130-136]"]
    ValidateJSON --> PubPlatform["npm publish platform package: [etc/npm/publish.sh:185-189]"]
    PubPlatform --> WaitVis["wait_for_visibility(): [etc/npm/publish.sh:24-36]"]
    WaitVis --> PubLauncher["Publish @crissyfield/super-trouper Launcher: [etc/npm/publish.sh:202-211]"]
```
*Sources: [etc/npm/publish.sh:1-212]*

### Script Execution Steps
1. **Validation & Checksums**: The script validates that 2 or 3 arguments are passed, reads the `checksums.txt` file from the assets directory, and computes SHA-256 digests using either `sha256sum` or `shasum -a 256` to confirm archive integrity [etc/npm/publish.sh:5-87]().
2. **Platform Matrix**: It iterates over supported targets (darwin-x64, darwin-arm64, linux-x64-gnu, linux-x64-musl, linux-arm64-gnu, linux-arm64-musl, and linux-ia32) [etc/npm/publish.sh:52-60]().
3. **Staging & Dynamic Metadata**: For each platform, it extracts `super-trouper`, copies `README.md` and `LICENSE`, and generates a customized `package.json` containing specific `os`, `cpu`, and optional `libc` fields [etc/npm/publish.sh:89-127]().
4. **Registry Visibility & Provenance**: Packages are published with `--access public` and optional `--provenance` (if running in GitHub Actions) [etc/npm/publish.sh:164-169](). `wait_for_visibility()` polls `npm view` for up to five minutes to confirm package publication before proceeding to dependent packages [etc/npm/publish.sh:24-36]().

Sources: [etc/npm/publish.sh:1-211]()

---

## 3. MCP Registry Metadata (`server.json`)
Super Trouper publishes its MCP Registry definition under `etc/mcp-registry/server.json` to allow automated discovery by MCP clients and registries [etc/mcp-registry/server.json:1-20]().

```json
{
  "$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
  "name": "io.github.crissyfield/super-trouper",
  "description": "MCP server for the Frida reverse engineering toolkit.",
  "repository": {
    "url": "https://github.com/crissyfield/super-trouper",
    "source": "github"
  },
  "version": "0.3.0",
  "packages": [
    {
      "registryType": "npm",
      "identifier": "@crissyfield/super-trouper",
      "version": "0.3.0",
      "transport": {
        "type": "stdio"
      }
    }
  ]
}
```

Sources: [etc/mcp-registry/server.json:1-20]()

---

## 4. Release Integration & CI Workflow
Cross-compilation and release automation are managed via GitHub Actions in `.github/workflows/release.yml` [[.github/workflows/release.yml:1-170]()]. 

- **macOS arm64 Job (`build-macos-arm64-only`)**: Runs on `macos-15` to utilize Apple's native linker against the static Frida Core DevKit [market/github/workflows/release.yml:14-54]().
- **GoReleaser Cross-Compilation (`build-with-goreleaser`)**: Runs on `ubuntu-24.04`, downloading Frida DevKits for Linux and macOS targets, setting up Zig for C cross-compilation, and invoking GoReleaser inside the `ghcr.io/goreleaser/goreleaser-cross` container [market/github/workflows/release.yml:56-170]().

Sources: [.github/workflows/release.yml:1-170]()

---

# Page: Developer Tooling & Conventions

# Developer Tooling & Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.golangci.yml](.golangci.yml)
- [AGENTS.md](AGENTS.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/mcpserver/modules.go](internal/mcpserver/modules.go)
- [internal/mcpserver/threads.go](internal/mcpserver/threads.go)

</details>



This page documents the engineering standards, Go module dependencies, static analysis configurations, repository ignore patterns, and contributor rules for the `super-trouper` codebase. It governs how developers build, lint, and contribute to the MCP server.

---

## 1. Go Module Dependencies & CGO Environment

The project relies on Go 1.27.0 and uses CGO bindings to interface with the Frida Core DevKit. The core module configuration is defined in `go.mod` and locked in `go.sum`.

### Module Dependencies
The primary external packages imported by the project include:
- `github.com/modelcontextprotocol/go-sdk`: The official Go SDK for Model Context Protocol servers `[go.mod:6]()`.
- `github.com/spf13/cobra`: CLI command parsing and execution framework `[go.mod:7]()`.
- `github.com/spf13/viper`: Configuration management and environment variable bindings `[go.mod:8]()`.
- `github.com/valyala/fasttemplate`: High-performance string templating used for embedded JavaScript generation `[go.mod:9]()`.

### CGO and DevKit Setup
Because Frida Core is written in C, CGO must be explicitly enabled, and compiler/linker flags must point to a host-compatible Frida Core DevKit `[AGENTS.md:5-12]()`:

```sh
export CGO_ENABLED=1
export CGO_CFLAGS="-I/path/to/frida-core-devkit/include"
export CGO_LDFLAGS="-L/path/to/frida-core-devkit/lib"
```

Raw Frida release archives place `frida-core.h` and `libfrida-core.a` at their root; paths must point directly to these locations unless rearranged `[AGENTS.md:14]()`.

```mermaid
graph TD
    A["GoModuleDependencies"] --> B["github.com/modelcontextprotocol/go-sdk"]
    A --> C["github.com/spf13/cobra"]
    A --> D["github.com/spf13/viper"]
    A --> E["github.com/valyala/fasttemplate"]
    F["CGOEnvironment"] --> G["CGO_ENABLED=1"]
    F --> H["CGO_CFLAGS"]
    F --> I["CGO_LDFLAGS"]
    H --> J["frida-core.h"]
    I --> K["libfrida-core.a"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Go module dependencies and CGO environment configuration mapping.*

Sources: `go.mod`, `go.sum`, `AGENTS.md`

---

## 2. Linter Configuration & Static Analysis

Static code analysis is enforced via `golangci-lint` using a version 2 configuration file located at `.golangci.yml` `[.golangci.yml:1]()`.

### Enabled Linters
The linter suite includes checks for HTTP body closure, error wrapping, complexity limits, and code formatting:
- `bodyclose`: Ensures HTTP response bodies are closed successfully `[.golangci.yml:7]()`.
- `errorlint`: Validates error wrapping practices with `%w` `[.golangci.yml:9]()`.
- `gocyclo`: Computes and restricts cyclomatic complexity (configured with `min-complexity: 30`) `[.golangci.yml:12,41]()`.
- `nestif`: Reports deeply nested `if` statements (configured with `min-complexity: 12`) `[.golangci.yml:15,44]()`.
- `revive`: A configurable linter enforcing style and structural rules `[.golangci.yml:19]()`.

### Revive Rules
The `revive` linter enforces specific architecture and coding guidelines, such as `deep-exit` (restricting program exits to `main()` or `init()`), `context-as-argument`, and `struct-tag` validation `[.golangci.yml:49-83]`.

```mermaid
graph TD
    A[".golangci.yml"] --> B["errorlint"]
    A --> C["gocyclo"]
    A --> D["nestif"]
    A --> E["revive"]
    E --> F["name: deep-exit"]
    E --> G["name: context-as-argument"]
    E --> H["name: struct-tag"]
    B --> I["errorf: true"]
    C --> J["min-complexity: 30"]
    D --> K["min-complexity: 12"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Static analysis linter rules mapped to `.golangci.yml` configurations.*

Sources: `.golangci.yml`, `AGENTS.md`

---

## 3. Contributor Rules & Code Style Conventions

Contributions to `super-trouper` must adhere to strict code style, architectural boundaries, and verification procedures outlined in `AGENTS.md`.

### Post-Edit Verification Workflow
After editing Go files, developers must execute the following local verification sequence `[AGENTS.md:15]()`:
1. `gofmt -w <changed Go files>`
2. `go vet ./...`
3. `go build ./...`
4. `golangci-lint run ./...`

### Error Wrapping & Initialisms
- **Error Wrapping**: All returned errors must be wrapped using `%w` to satisfy `errorlint` `[AGENTS.md:40]()`.
- **Initialisms**: Project-owned prose and identifier segments must use uppercase initialisms (`URL`, `HTTP`, `JSON`, `MCP`, `API`, `CLI`), while required external lowercase names remain unchanged `[AGENTS.md:41]()`.
- **Conditionals**: Enclose every comparison operand in an `if` condition joined by `&&` or `||` in parentheses `[AGENTS.md:42]()`.

Sources: `AGENTS.md`, `.golangci.yml`

---

## 4. Repository Ignore Patterns

The root `.gitignore` file specifies local artifacts and working files that must be excluded from version control `[.gitignore:1-2]()`.

- `/opencode.json`: Local development editor configurations `[.gitignore:1]()`.
- `/TODO.md`: Temporary task tracking files `[.gitignore:2]()`.

Sources: `.gitignore`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [internal/frida/manager.go](internal/frida/manager.go)

</details>



## Purpose and Scope

This page provides formal technical definitions for core concepts, domain entities, architectural abstractions, and CGO interop primitives used across the `super-trouper` codebase. Each entry details its role, operational semantics, and relevant code pointers.

Sources: [README.md:1-175](), [AGENTS.md:1-42]()

---

## Core Concepts & System Architecture Definitions

### Model Context Protocol (MCP)
An open protocol enabling coding agents to securely interact with local tools and data sources. In Super Trouper, the MCP server operates exclusively over standard input/output (`STDIO`) transport [README.md:15] and registers tool groups initialized via `internal/mcpserver/server.go` [AGENTS.md:20].

Sources: [README.md:15](), [AGENTS.md:20]()

### Frida
A dynamic code instrumentation toolkit for native apps [README.md:13]. Super Trouper embeds Frida Core through static linking [README.md:28], interfacing with its event loops, device managers, and script engines via CGO.

Sources: [README.md:13](), [README.md:28]()

### Frida Core DevKit
The precompiled native library distribution (e.g., version 17.23.3) providing `frida-core.h` and `libfrida-core.a` [AGENTS.md:5,14]. It is linked at build time using `CGO_CFLAGS` and `CGO_LDFLAGS` [README.md:67-69].

Sources: [README.md:28](), [AGENTS.md:5-14]()

### Opaque Handles
String identifiers used by MCP tools to reference active runtime entities (such as devices, sessions, scripts, and pattern projects) without exposing native memory pointers [README.md:19, AGENTS.md:22]. State maps guarded by `MCPServer.mu` map these handles to their respective underlying structs [AGENTS.md:22].

Sources: [README.md:19](), [AGENTS.md:22]()

### Evaluator
A persistent per-session runtime environment built from an embedded TypeScript template (`internal/frida/assets/evaluator.ts`) and compiled via `Manager.BuildScript` [AGENTS.md:24]. It manages wire-format requests and responses for dynamic script execution and memory manipulation [AGENTS.md:24].

Sources: [AGENTS.md:24]()

### CodeShare
The Frida CodeShare catalog integration (`codeshare_search`, `codeshare_popular`, `codeshare_project`) allowing coding agents to discover, browse, and fetch community instrumentation scripts [README.md:17-18,141-143].

Sources: [README.md:17-18,141-143]()

```mermaid
graph TD
    "CodingAgent" -->|"MCP Tools STDIO"| "MCPServer[internal/mcpserver/server.go]"
    "MCPServer" -->|"Opaque Handles"| "Device[internal/frida/device.go]"
    "Device" -->|"Session Attach"| "Evaluator[internal/frida/evaluator.ts]"
    "MCPServer" -->|"Catalog Queries"| "CodeShareClient"
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Core Concepts.*

Sources: [README.md:15](), [AGENTS.md:20-22](), [internal/frida/manager.go:1-570]()

---

## CGO & Native Interoperability Definitions

### `newCancellable`
A CGO helper function defined in `internal/frida/utils.go` [AGENTS.md:23] that bridges a Go `context.Context` to a native GLib `GCancellable` instance, enabling proper operation cancellation across the C boundary.

Sources: [AGENTS.md:23]()

### `consumeGError`
A CGO utility function defined in `internal/frida/utils.go` [AGENTS.md:23] that inspects a native `GError` pointer returned by Frida/GLib C APIs, extracts the error message, frees the native structure, and wraps it into a standard Go error using `%w` formatting.

Sources: [AGENTS.md:23]()

### Library Initialization & Reference Counting
Library lifecycle management (`acquireLibrary` and `releaseLibrary`) implemented in `internal/frida/library.go` [AGENTS.md:23]. It ensures that the underlying Frida core library is initialized exactly once and reference-counted across manager instances.

Sources: [AGENTS.md:23]()

```mermaid
graph TD
    "GoContext" -->|"newCancellable"| "GCancellable[internal/frida/utils.go]"
    "C_API_Call" -->|"Returns GError*"| "consumeGError[internal/frida/utils.go]"
    "ManagerLifecycle" -->|"acquireLibrary / releaseLibrary"| "LibraryRefCnt[internal/frida/library.go]"
```
*Figure 2: CGO and Native Interoperability Entity Space.*

Sources: [AGENTS.md:23]()

---

## Workspace & Storage Definitions

### Workspace Root
The shared package project root resolved by `WorkspaceRoot` (`internal/frida/manager.go:153-171`), defaulting to `os.UserCacheDir()/super-trouper/frida/<Frida version>/` [AGENTS.md:25]. It houses temporary script builds, installed npm packages, and persistent pattern projects.

Sources: [AGENTS.md:25](), [internal/frida/manager.go:153-171]()

### Pattern Projects
Persistent Hexpat/pat analysis projects stored under `patterns/<handle>/` inside the workspace root [AGENTS.md:25]. They support compilation against specific target ABIs (`Process.platform` and `Process.arch`) and module caching [AGENTS.md:26].

Sources: [AGENTS.md:25-26]()

### PackageManager & Compiler
Lazy subsystems managed by `Manager` (`internal/frida/manager.go:35-37`) that coordinate npm package installation and script compilation (`frida-compile`) using `workspaceMu` for concurrency safety [AGENTS.md:25-26].

Sources: [AGENTS.md:25-26](), [internal/frida/manager.go:28-38]()