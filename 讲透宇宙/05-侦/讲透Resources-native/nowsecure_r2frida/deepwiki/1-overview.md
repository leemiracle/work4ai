<!-- source: DeepWiki mcp.deepwiki.com · repo nowsecure/r2frida · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [r2frida.png](r2frida.png)
- [src/io_frida.c](src/io_frida.c)

</details>



r2frida is a self-contained plugin for radare2 that integrates Frida's dynamic instrumentation capabilities with r2's reverse engineering toolkit. It allows users to analyze and manipulate running processes on local or remote systems using r2 commands while leveraging Frida's process instrumentation features.

This document provides a high-level overview of r2frida, explaining its architecture and core components. For specific details about the IO plugin implementation, see [IO Plugin](#3). For information about the agent system, see [Agent System](#4).

## Core Architecture

r2frida follows a layered architecture that bridges radare2 with target processes through Frida.

**Diagram: r2frida Architecture**

```mermaid
graph TD
    subgraph "Host System"
        r2["radare2"]
        plugin["io_frida Plugin"]
        frida["Frida API"]
    end
    
    subgraph "Target Process"
        agent["Frida Agent (_agent.js)"]
        memory["Memory Access"]
        functions["Function Hooking"]
        modules["Module Enumeration"]
    end
    
    r2 <--> plugin
    plugin <--> frida
    frida <--> agent
    agent <--> memory
    agent <--> functions
    agent <--> modules
```

Sources: [src/io_frida.c:1-5](), [README.md:11-22]()

The architecture consists of:

1. **radare2**: The host reverse engineering framework that provides the user interface
2. **io_frida Plugin**: A C module implementing the r2 IO plugin interface, acting as a bridge
3. **Frida API**: The native Frida API used by the plugin to communicate with the agent
4. **Frida Agent**: JavaScript code injected into and running inside the target process

## Communication Flow

r2frida uses a command-based communication system where user commands in r2 are processed, translated, and executed in the target process.

**Diagram: Command and Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant r2 as "radare2"
    participant plugin as "io_frida Plugin"
    participant agent as "Frida Agent"
    participant target as "Target Process"
    
    User->>r2: Input command (e.g., ":dm")
    r2->>plugin: __system() with command
    plugin->>plugin: build_request()
    plugin->>agent: frida_script_post()
    agent->>agent: Process command
    agent->>target: Interact with process
    target->>agent: Return result
    agent->>plugin: Send JSON response
    plugin->>r2: Format and display results
    r2->>User: Show output
```

Sources: [src/io_frida.c:73-80](), [src/io_frida.c:1411-1499]()

1. User enters a command in r2
2. The command is passed to the plugin's `__system()` function
3. The plugin builds a JSON request with `build_request()`
4. The request is sent to the agent via `frida_script_post()`
5. The agent processes the command and interacts with the target process
6. Results are sent back through the same channel in JSON format
7. The plugin formats the results for display in r2

## Key Components

### RIOFrida Structure

The core data structure in the io_frida plugin is the `RIOFrida` structure, which maintains the state of the connection.

```mermaid
classDiagram
    class RIOFrida {
        FridaDevice *device
        FridaSession *session
        FridaScript *script
        GCancellable *cancellable
        guint pid
        GMutex lock
        GCond cond
        bool suspended
        bool detached
        RCore *r2core
        RSocket *s
    }
```

Sources: [src/io_frida.c:16-58]()

### URI Handler

r2frida uses a specialized URI scheme to specify the connection parameters:

```
frida://[action]/[link]/[device]/[target]
```

**Diagram: URI Processing**

```mermaid
graph LR
    uri["frida://spawn/usb//Weather"] --> parser["resolve_target()"]
    parser --> action["R2FridaAction (spawn)"]
    parser --> link["R2FridaLink (usb)"]
    parser --> device["Device ID (first)"]
    parser --> target["Process (Weather)"]
    
    action --> connect["resolve_device()"]
    connect --> session["frida_device_attach_sync()"]
    session --> inject["frida_session_create_script_sync()"]
```

Sources: [src/io_frida.c:1056-1343](), [src/io_frida.c:99-131]()

The URI handling logic:
1. `__open()` receives the URI and creates an `RIOFrida` instance
2. `resolve_target()` parses the URI components
3. The appropriate handlers connect to the device and target process
4. The agent script is injected into the target process

## Features and Capabilities

r2frida provides a wide range of features through its command system:

| Category | Prefix | Examples | Description |
|----------|--------|----------|-------------|
| Information | `:i` | `:i`, `:iE`, `:ic` | Process info, exports, classes |
| Memory | `:dm` | `:dm`, `:dma`, `:dmp` | Memory maps, allocation, protection |
| Tracing | `:dt` | `:dt`, `:dt-`, `:dtr` | Function tracing |
| Search | `:/` | `:/x`, `:/w`, `:/v8` | Memory searching |
| Breakpoints | `:db` | `:db`, `:db-` | Set/remove breakpoints |
| Scripts | `:.` | `:. script.js` | Load and run scripts |
| Debug | `:d` | `:dc`, `:dk` | Continue, kill process |
| Environment | `:e` | `:e patch.code=true` | Configuration settings |

Sources: [src/io_frida.c:894-967](), [README.md:169-186]()

## Plugin System

r2frida can be extended with plugins that run in the agent side.

**Diagram: Plugin System**

```mermaid
graph TD
    subgraph "Agent"
        register["r2frida.pluginRegister()"]
        unregister["r2frida.pluginUnregister()"]
        registry["Plugin Registry"]
    end
    
    subgraph "Commands"
        load[":. plugin.js"] --> register
        unload[":-plugin"] --> unregister
        listCmd[":."] --> registry
    end
    
    subgraph "Plugin Examples"
        echo["echo Plugin"]
        libc["libc Plugin"]
        gb["gnuboy Plugin"]
    end
    
    registry --> echo
    registry --> libc
    registry --> gb
```

Sources: [src/io_frida.c:577-648](), [README.md:184-209]()

## Platform Support

r2frida supports various platforms and architectures:

- Operating Systems: Linux, macOS, Windows, iOS, Android
- Architectures: x86, x86_64, ARM, ARM64
- Runtime environments: Dalvik, Java, Objective-C, Swift, C/C++

Sources: [README.md:22-43]()

## Environment Variables

r2frida's behavior can be customized through environment variables:

| Variable | Purpose |
|----------|---------|
| `R2FRIDA_SAFE_IO` | Work around Frida bugs on Android/thumb |
| `R2FRIDA_DEBUG` | Enable debugging of r2frida behavior |
| `R2FRIDA_RUNTIME` | Select JavaScript engine (qjs/v8) |
| `R2FRIDA_AGENT_SCRIPT` | Specify custom agent script path |
| `FRIDA_HOST`, `FRIDA_DEVICE` | Override host/device in URI |

Sources: [src/io_frida.c:127-131](), [src/io_frida.c:147-158]()

## Example Workflow

Here's a typical r2frida session flow:

1. Connect to a process: `r2 frida://0`
2. Get information about the process: `:i`
3. List memory maps: `:dm`
4. Find the program base address and seek to it: `:dmm`
5. List exports from the current module: `:iE`
6. Set a breakpoint: `:db sym.main`
7. Continue execution: `:dc`
8. Trace a function: `:dt fread`

Sources: [README.md:134-151](), [README.md:169-186]()

---

