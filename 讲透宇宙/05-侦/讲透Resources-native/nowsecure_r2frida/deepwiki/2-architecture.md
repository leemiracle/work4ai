<!-- source: DeepWiki mcp.deepwiki.com · repo nowsecure/r2frida · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [r2frida.png](r2frida.png)
- [src/io_frida.c](src/io_frida.c)

</details>



This page provides a technical overview of r2frida's architecture, explaining how the main components interact with each other to bridge radare2 and Frida functionality. For information about how commands flow between components, see [Communication Flow](#2.1).

## High-Level Architecture

R2frida consists of three primary components that work together to provide dynamic instrumentation capabilities within the radare2 framework:

```mermaid
graph TD
    subgraph "User Interface"
        r2["radare2 CLI"]
    end
    
    subgraph "Core Components"
        plugin["io_frida Plugin"]
        agent["Frida Agent"]
    end
    
    subgraph "Target Environment"
        target["Target Process"]
        memory["Process Memory"]
        funcs["Functions"]
        libs["Libraries"]
        classes["Classes"]
    end
    
    r2 <--> plugin
    plugin <--> agent
    agent <--> memory
    agent <--> funcs
    agent <--> libs
    agent <--> classes
```

Sources: [src/io_frida.c:1-12](), [README.md:226-243]()

### Component Descriptions

1. **radare2 CLI** - The user interface through which commands are initiated.

2. **io_frida Plugin** - A radare2 IO plugin written in C that bridges radare2 and Frida:
   - Implements radare2's IO plugin interface
   - Communicates with Frida's API
   - Manages the target process
   - Translates r2 commands to operations in the target process

3. **Frida Agent** - JavaScript/TypeScript code injected into the target process:
   - Executes commands inside the target process
   - Provides access to memory, functions, and runtime information
   - Supports various platforms (iOS, Android, Windows, Linux, macOS)
   - Implements the r2frida command set

## Key Structures

The main structure of the IO plugin is `RIOFrida`, which maintains the state of the connection to the target process:

```mermaid
classDiagram
    class RIOFrida {
        FridaDevice *device
        FridaSession *session
        FridaScript *script
        guint pid
        GMutex lock
        GCond cond
        bool suspended
        volatile bool detached
        JsonObject *reply_stanza
        GBytes *reply_bytes
        RCore *r2core
        RFPendingCmd *pending_cmd
        RIO *io
        FridaDeviceManager *device_manager
    }
```

Sources: [src/io_frida.c:16-58]()

### Command Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant r2 as "radare2"
    participant plugin as "io_frida Plugin"
    participant agent as "Frida Agent"
    participant target as "Target Process"
    
    User->>r2: "frida://" URI
    r2->>plugin: __open()
    plugin->>plugin: Parse URI
    plugin->>plugin: Load agent
    plugin->>target: Inject agent
    
    User->>r2: ":command args"
    r2->>plugin: __system()
    plugin->>agent: build_request() & perform_request()
    agent->>agent: Process command
    agent->>target: Interact with process
    target->>agent: Return data
    agent->>plugin: Send response (on_message)
    plugin->>r2: Format response
    r2->>User: Display result
```

Sources: [src/io_frida.c:447-705](), [src/io_frida.c:1428-1499](), [src/io_frida.c:1712-1751]()

## IO Plugin Implementation

The IO plugin implements the radare2 IO plugin interface with these key functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `__check` | Validate whether a URI is supported | Checks for "frida://" prefix |
| `__open` | Open connection to target process | Parses URI, connects to device, attaches to/spawns process, injects agent |
| `__close` | Close connection | Detaches from target process, frees resources |
| `__read` | Read memory from target | Sends "read" command to agent |
| `__write` | Write to target memory | Sends "write" command to agent |
| `__lseek` | Change memory offset | Updates internal offset value |
| `__system` | Process r2frida commands | Routes command to appropriate handler |

Sources: [src/io_frida.c:297-299](), [src/io_frida.c:729-1012](), [src/io_frida.c:321-335](), [src/io_frida.c:337-369](), [src/io_frida.c:423-441](), [src/io_frida.c:407-421](), [src/io_frida.c:1050-1053]()

### Communication Protocol

Communication between the IO plugin and agent uses a JSON-based protocol:

```mermaid
graph TD
    subgraph "IO Plugin"
        build_request["build_request()"] --> perform_request["perform_request()"]
        on_message["on_message()"] --> message_handler["on_message_send()"]
    end
    
    subgraph "Frida API"
        perform_request --> frida_script_post["frida_script_post()"]
        frida_script_post --> agent_message_handler["Agent Message Handler"]
        agent_reply["Agent Reply"] --> script_message["script:message Signal"]
        script_message --> on_message
    end
    
    subgraph "Frida Agent"
        agent_message_handler --> process_message["Process Message"]
        process_message --> command_handlers["Command Handlers"]
        command_handlers --> agent_reply
    end
```

Sources: [src/io_frida.c:1411-1419](), [src/io_frida.c:1428-1499](), [src/io_frida.c:1604-1710](), [src/io_frida.c:1712-1751]()

## URI Parsing System

r2frida uses a sophisticated URI parsing system to connect to target processes:

```mermaid
graph TD
    uri["frida:// URI"] --> resolver["resolve_target()"]
    
    resolver --> r1["resolve1() (1 component)"]
    resolver --> r2["resolve2() (2 components)"]
    resolver --> r3["resolve3() (3 components)"]
    resolver --> r4["resolve4() (4 components)"]
    
    r1 --> device_resolver["resolve_device()"]
    r2 --> device_resolver
    r3 --> device_resolver
    r4 --> device_resolver
    
    device_resolver --> process_resolver["resolve_process()"]
    
    subgraph "URI Format"
        format["frida://[action]/[link]/[device]/[target]"]
    end
    
    subgraph "Actions"
        actions["list, apps, attach, spawn, launch"]
    end
    
    subgraph "Links"
        links["local, usb, remote host:port"]
    end
```

The URI scheme supports several formats:
- `frida://pid` - Attach to local process by PID
- `frida:///path/to/binary` - Spawn local binary
- `frida://spawn/usb//appname` - Spawn app on USB device
- `frida://attach/remote/ip:port/pid` - Attach to remote process

Sources: [src/io_frida.c:1276-1343](), [src/io_frida.c:1103-1272](), [src/io_frida.c:1345-1359](), [src/io_frida.c:1361-1409]()

## Agent Subsystems

The Frida agent injected into the target process contains multiple subsystems:

```mermaid
graph TD
    agent["Agent Entry Point"] --> subsystems["Subsystems"]
    
    subsystems --> cmd_system["Command System"]
    subsystems --> memory_system["Memory System"]
    subsystems --> debug_system["Debug System"]
    subsystems --> info_system["Information System"]
    subsystems --> search_system["Search System"]
    subsystems --> fs_system["File System"]
    subsystems --> platform_system["Platform Support"]
    subsystems --> plugin_system["Plugin System"]
    
    platform_system --> darwin["Darwin/iOS"]
    platform_system --> android["Android/Java"]
    platform_system --> linux["Linux"]
    platform_system --> windows["Windows"]
    
    cmd_system --> command_router["Command Router"]
    command_router --> cmd_handlers["Command Handlers"]
    
    plugin_system --> plugin_registry["Plugin Registry"]
    plugin_system --> plugin_loader["Plugin Loader"]
```

The agent provides the following key functionalities:
- Memory operations (read, write, search, allocate)
- Debugging features (breakpoints, tracing, watchpoints)
- Information gathering (symbols, modules, exports)
- Platform-specific operations (ObjC, Java, etc.)
- Plugin support for extending functionality

Sources: [README.md:24-51]()

## Plugin System Architecture

r2frida can be extended through a plugin system:

```mermaid
graph TD
    agent["Frida Agent"] --> plugin_system["Plugin System"]
    
    plugin_system --> registry["Plugin Registry"]
    plugin_system --> loader["Plugin Loader (`:. plugin.js`)"]
    
    registry --> plugins["Registered Plugins"]
    
    loader --> load["Load Plugin"]
    load --> compile["Compile (if TypeScript)"]
    compile --> evaluate["Evaluate Script"]
    evaluate --> register["Register Plugin"]
    
    register --> registry
    
    subgraph "Plugin Commands"
        dot_cmd[":.      # list plugins"]
        load_cmd[":. file.js  # load plugin"]
        unload_cmd[":-plugin   # unload plugin"]
        eternal_cmd[":.. file.js # eternalize script"]
    end
```

Plugins are JavaScript/TypeScript scripts that register handlers for custom commands using the `r2frida.pluginRegister()` API.

Sources: [README.md:183-210]()

## Cross-Platform Support

r2frida is designed to work across multiple platforms:

| Platform | Agent Capabilities |
|----------|-------------------|
| iOS      | Objective-C runtime, Swift support, module enumeration |
| Android  | Java/Dalvik runtime, APK inspection |
| Linux    | Native memory, syscall interception |
| Windows  | PE parsing, COM objects |
| macOS    | Objective-C runtime, MachO parsing |

Each platform has specific implementations within the agent to handle platform-specific features.

## Environment Configuration

r2frida's behavior can be customized through several environment variables:

| Variable | Purpose |
|----------|---------|
| `R2FRIDA_SAFE_IO` | Enable workaround for Frida bug on Android/thumb |
| `R2FRIDA_DEBUG` | Enable debugging output |
| `R2FRIDA_RUNTIME` | Select JavaScript engine (qjs/v8) |
| `R2FRIDA_AGENT_SCRIPT` | Custom agent script path |
| `R2FRIDA_COMPILER_DISABLE` | Disable TypeScript compilation |
| `FRIDA_HOST`/`FRIDA_DEVICE` | Override host/device in URI |

Sources: [src/io_frida.c:99-131](), [src/io_frida.c:139-158]()

## Summary

r2frida's architecture bridges two powerful tools - radare2 and Frida - to provide a comprehensive dynamic analysis framework. The IO plugin serves as the communication layer between radare2 and the Frida agent, while the agent provides access to the target process's memory and runtime environment. This design allows users to leverage radare2's analysis capabilities with Frida's instrumentation power through a unified command interface.

Sources: [README.md:9-14]()

---

