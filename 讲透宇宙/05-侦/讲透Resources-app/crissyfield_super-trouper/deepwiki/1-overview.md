<!-- source: DeepWiki mcp.deepwiki.com · repo crissyfield/super-trouper · page 1 Overview · fetched 2026-11-16 -->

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

